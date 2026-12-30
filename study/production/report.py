"""Typeset the editable Markdown sources; the same vector diagrams are also standalone."""
from pathlib import Path
import os
import re
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
ROOT=Path(__file__).resolve().parents[1]
fm.registerFont(TTFont("TC",os.environ.get("IR_FONT","/Library/Fonts/Arial Unicode.ttf")))
W,H=A4
ink="#211F2E"; muted="#625F71"; green="#5142BC"; hair="#DDD9F3"
def write(c,x,y,s,z=11,color=ink):
    c.setFillColor(HexColor(color))
    c.setFont("TC",z)
    c.drawString(x,y,s)
def wrap(t,width,size):
    buf=""
    for ch in re.findall(r"[A-Za-z0-9_]+(?:[-./,][A-Za-z0-9_]+)*|.",t):
        if fm.stringWidth(buf+ch,"TC",size)>width and ch not in "，。？！、）』」":
            yield buf.rstrip()
            buf=""
        if buf or not ch.isspace():
            buf+=ch
    if buf:yield buf

DIAGRAMS={
 "architecture":[("原始查詢","共用前處理"),("980 頁索引","TF-IDF 餘弦排序"),("關鍵字搜尋","最多 10 篇文件"),("問答模式","最多 5 篇摘錄")],
 "agent":[("原問題和摘錄","只用唯讀索引"),("規則路由","一般、比較或無"),("組合模型輸入","限制、技能、策略"),("驗證與呈現","引用或明確拒答")],
 "memory":[("先答題並評分","留下簡短回饋"),("反思與整理","只呼叫一次模型"),("檢查與儲存","新增一則或略過"),("下題最多取一則","第四題後凍結")]}
def diagram(c,name):
    c.saveState()
    c.setLineWidth(1.5)
    c.setStrokeColor(HexColor(green))
    arch=name=="architecture"
    coords=[(0,29),(164,29),(352,60),(352,0)] if arch else [(0,29),(130,29),(260,29),(390,29)]
    width=143 if arch else 113
    for i,((x,y),(a,b)) in enumerate(zip(coords,DIAGRAMS[name])):
        c.setFillColor(HexColor(ink if i==0 else "#E3F2D5"))
        c.roundRect(x,y,width,51,6,fill=1,stroke=0)
        col="#FFFFFF" if i==0 else ink
        for j,s in enumerate((a,b)):
            z=10.8 if j==0 else 9.4
            write(c,x+(width-fm.stringWidth(s,"TC",z))/2,y+30-j*17,s,z,col)
        if i:
            start=coords[1 if arch and i==3 else i-1]
            xx=start[0]+width
            ym=start[1]+25
            mid=x-20 if arch and i>=2 else x-10
            c.line(xx,ym,mid,ym)
            c.line(mid,ym,mid,y+25)
            c.line(mid,y+25,x-3,y+25)
            for dy in (-3,3):c.line(x-7,y+25+dy,x-3,y+25)
    c.restoreState()
def render(kind):
    base=ROOT/kind/"A1125525"
    c=Canvas(str(base.with_suffix(".pdf")),pagesize=A4)
    c.setTitle("IR Lab | 文件問答研究")
    c.setAuthor("IR Lab")
    pages=base.with_suffix(".md").read_text().split("\n---\n")
    for n,src in enumerate(pages,1):
        y=H-39
        write(c,44,y,"IR LAB    /    資訊檢索與生成式人工智慧",10,green)
        write(c,437,y,"期末研究    2026.12.30",9,muted)
        c.setStrokeColor(HexColor(hair))
        c.line(44,y-12,W-44,y-12)
        y-=51
        table=False
        for line in src.strip().splitlines():
            if not line:continue
            if line=="[table]":
                table=True
                row=0
                continue
            if line=="[/table]":
                table=False
                y-=12
                continue
            if table:
                cells=line.split("|")
                widths={3:[139,173,195],4:[164,133,88,122],6:[69,62,65,74,120,117]}[len(cells)]
                x=44
                height=29
                c.setFillColor(HexColor(ink if row==0 else ("#F1EEFF" if row%2 else "#FBFCF9")))
                c.rect(x,y-height+7,sum(widths),height,stroke=0,fill=1)
                for cell,width in zip(cells,widths):
                    size=min(10.6,10*(width-12)/max(1,fm.stringWidth(cell,"TC",10)))
                    assert size>=8,(cell,size)
                    write(c,x+7,y-12,cell,size,"#FFFFFF" if row==0 else ink)
                    x+=width
                y-=height
                row+=1
            elif line.startswith("# "):
                write(c,44,y,line[2:],23)
                y-=27
            elif line.startswith("## "):
                write(c,44,y,line[3:],12,green)
                y-=34
            elif line.startswith("### "):
                y-=9
                write(c,44,y,line[4:],14,green)
                y-=23
            elif line.startswith("[figure]"):
                c.saveState()
                c.translate(44,y-109)
                diagram(c,line[8:])
                c.restoreState()
                y-=136
            elif line.startswith("! "):
                assert y>80,(n,y)
                write(c,44,70,line[2:],9,muted)
            elif line.startswith("[quote]"):
                for s in wrap(line[7:],486,11):
                    write(c,54,y,s,11,green)
                    y-=19
                y-=14
            else:
                for s in wrap(line,503,11.6):
                    write(c,44,y,s,11.6)
                    y-=20
                y-=9
        print(kind,n,round(y))
        assert y>=57,(n,y)
        c.line(44,54,W-44,54)
        write(c,44,33,"國立高雄大學     /     A1125525",9,muted)
        write(c,W-83,33,f"{n:02d}   /   {len(pages):02d}",9,muted)
        c.showPage()
    c.save()
if __name__ == "__main__":
    import sys
    if "--only-report" not in sys.argv:
        for name in DIAGRAMS:
            c=Canvas(str(ROOT/"figures"/(name+".pdf")),pagesize=(527,136))
            c.translate(12,12)
            diagram(c,name)
            c.showPage()
            c.save()
        render("reflection")
    render("report")
