"""Print-friendly review copy with no AI grades, including full cited snippets."""
import csv
import json
from report import ROOT, Canvas, A4, HexColor, W, H, write, ink, green, hair, muted, fm


def paragraph(canvas, y, text, size=10, color=ink, leading=13, left=42, width=511):
    for part in text.splitlines():
        line=""
        for word in part.split():
            candidate=f"{line} {word}".strip()
            if fm.stringWidth(candidate, "TC", size)>width:
                write(canvas,left,y,line,size,color)
                y-=leading
                line=word
            else:
                line=candidate
        if line:
            assert fm.stringWidth(line,"TC",size)<=width
            write(canvas,left,y,line,size,color)
            y-=leading
    return y


def page(c,record,source,i):
    key=source["id"]
    assert record["id"]==key and record["question"]==source["question"]
    c.setStrokeColor(HexColor(hair))
    c.setLineWidth(.6)
    c.line(42,H-46,W-42,H-46)
    write(c,42,H-34,"IR LAB    /    正式實驗   ·   人工核讀",10,green)
    write(c,W-193,H-34,"複核者代號    __________________",9,muted)
    write(c,42,H-80,key,21,ink)
    write(c,106,H-78,"學習題" if key.startswith("A") else "保留題",12,green)
    y=paragraph(c,H-107,source["question"],13,leading=17)
    write(c,42,y-7,"事前參考答案",9,green)
    y=paragraph(c,y-23,source["reference"],10,muted)-8
    answers=record["answers"]
    assert list(answers)==["M1","M2","M3"]
    citations=set()
    for method,answer in answers.items():
        c.setFillColor(HexColor("#E6F1EA"))
        c.rect(42,y-15,W-84,20,stroke=0,fill=1)
        write(c,50,y-9,method,10,green)
        write(c,280,y-9,"正確    0   /   1",9)
        eligible=method!="M1" and source["kind"]!="missing"
        write(c,420,y-9,"有據    0   /   1" if eligible else "有據    不適用",9)
        y=paragraph(c,y-30,answer["text"],11,ink,14)-12
        citations.update(answer["cited"])
    docs=record["docs"]
    assert citations.issubset({d["id"] for d in docs})
    assert all(answers[m]["documents"]==[d["id"] for d in docs] for m in ["M2","M3"])
    write(c,42,y-2,"當時檢索前五篇    "+"    ".join(d["id"] for d in docs),10,green)
    y-=23
    for d in docs:
        if d["id"] not in citations:
            continue
        y=paragraph(c,y,d["id"]+"    "+d["title"],9,green,12)
        y=paragraph(c,y-3,d["excerpt"],10,ink,12.75)
    if not citations:
        write(c,42,y,"這題沒有引用。核對事前標註及各答是否符合拒答條件。",10,ink)
        y-=17
    assert y>134,(key,y)
    write(c,42,y-12,"逐答理由    請標示 M1、M2、M3 及判定所依據的原文或缺漏。",10,green)
    for line in range(1,4):
        level=y-14-line*min(33,(y-74)/3)
        write(c,42,level+4,"M"+str(line),9,muted)
        c.line(68,level,W-42,level)
    write(c,42,42,"核讀後請將判定、理由與代號填入正式 review.csv 副本。完整摘錄見 runs/official/"+key+".json。",8,muted)
    write(c,W-72,42,str(i)+" / 8",8,green)
    c.showPage()
    print(key,round(y))


def main():
    target=ROOT/"review"/"official"/"A1125525.pdf"
    target.parent.mkdir(parents=True,exist_ok=True)
    c=Canvas(str(target),pagesize=A4,invariant=1)
    c.setTitle("正式八題｜人工核讀")
    c.setAuthor("IR Lab")
    items=[]
    for split in ("adapt","held"):
        with (ROOT/"data"/(split+".tsv")).open(encoding="utf8") as f:
            items.extend(csv.DictReader(f,delimiter="\t"))
    assert len(items)==8
    for i,item in enumerate(items,1):
        path=ROOT/"runs"/"official"/(item["id"]+".json")
        page(c,json.loads(path.read_text()),item,i)
    c.save()


if __name__=="__main__":
    main()
