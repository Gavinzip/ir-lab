import {Presentation,PresentationFile} from '@oai/artifact-tool'
import fs from 'node:fs/promises'
import path from 'node:path'
const dir=process.env.SKILL_DIR+'/container_tools/'
const {makeSpeakerNotesParagraphs,finalizePresentation}=await import(dir+'artifact_tool_utils.mjs')
const {defineLayoutSlot,fillLayoutSlot}=await import(dir+'native_layout_slots.mjs')
const root=process.cwd(),build='work/defense/build/',out='work/defense/export/',font='Arial Unicode MS'
const p=Presentation.create({slideSize:{width:1280,height:720}}),master=p.masters.add('IR Lab')
const bg='#FCF9F2',ink='#221F31',iris='#5141CC',rust='#B64315',teal='#0C7069',white='#FFFFFF'
const read=async file=>(await fs.readFile('study/production/'+file,'utf8')).trim().split('\n')
const talk=await read('talk.txt'),cue=await read('demo-cues.txt')
const bounds=(left,top,width,height)=>({left,top,width,height})
const style=(n,color,bold=false)=>({fontSize:n+'pt',typeface:font,bold,color,insets:0,verticalAlignment:'middle',alignment:'left',wrap:'square',autoFit:'none'})
const pages=[],sources=[],layouts=new Map()
function page(name,source,kind='paper'){
 const key=kind,cover=kind==='cover',dark=kind==='night'
 if(!layouts.has(key)){
 const l=p.layouts.add(key);l.setParentLayoutId(master.id)
 const t=defineLayoutSlot(l,{name:'Title',index:0,type:'title',position:cover?bounds(66,190,565,210):bounds(68,46,1155,90),style:style(cover?43:33,dark?white:ink,true)})
 layouts.set(key,[l,t])}
 const [l,t]=layouts.get(key),s=p.slides.add({layoutId:l.id})
 s.background.fill=dark?ink:bg;fillLayoutSlot(s,t,name)
 pages.push(name.replaceAll('\n',' '));sources.push(source)
 s.speakerNotes.text=makeSpeakerNotesParagraphs({cues:pages.length===11?cue.map(x=>x.replace(/^([0-9.]+) /,'$1 秒　')):[talk[pages.length-1]],sources:[source]})
 return s
}
function txt(s,name,v,x,y,w,h,n=20,c=ink,b=false){
 const t=s.shapes.add({geometry:'textbox',name,position:bounds(x,y,w,h),fill:'none',line:{style:'solid',fill:'none',width:0}});t.text=v;t.text.style=style(n,c,b)
}
function pair(s,y,head,body,x=70,w=1100){
 txt(s,'Panel heading',head,x,y,w,48,24,iris,true)
 txt(s,'Explanation',body,x,y+56,w,83,19)
}
async function photo(s,file,x,y,w,h){
 const blob=await fs.readFile(file)
 s.images.add({blob,contentType:'image/png',alt:file,fit:'contain',position:bounds(x,y,w,h)})
}
function table(s,values,widths,y=190,h=78){
 const t=s.tables.add({rows:values.length,columns:widths.length,left:70,top:y,width:widths.reduce((a,b)=>a+b),height:h*values.length,columnWidths:widths,values})
 t.borders.assign({style:'solid',fill:bg,width:2})
 values.forEach((row,i)=>{t.rows[i].height=h;row.forEach((v,j)=>{let c=t.getCell(i,j);c.fill=i===0?ink:i%2?'#EDE9FF':'#F4F2EB';c.text.style={...style(i?19:17,i?ink:white,i===0||j===0),alignment:j?'right':'left',insets:{left:15,right:15,top:3,bottom:3}}})})
}
let s=page('資安文件問答\n與外部記憶','資訊檢索與生成式人工智慧，期末報告第 1 頁。封面取自 IR Lab 本機首頁。','cover')
txt(s,'Course','IR Lab     資訊檢索與生成式人工智慧',68,87,555,53,18,iris,true)
txt(s,'Description','從一次回饋追到下一題的回答',68,417,555,70,20)
txt(s,'Author','國立高雄大學　謝從峰　A1125525',68,596,555,56,16)
await photo(s,'review/defense/cover.png',640,0,640,720)
s=page('期中搜尋與期末問答的共同索引','報告第 2 頁，code/search.py 與 code/study/evidence.py')
txt(s,'Corpus','980 頁',65,187,540,165,80,iris,true)
txt(s,'Description','七個來源共用同一份文件快照',72,358,535,76,19)
pair(s,180,'找文件','依 TF-IDF 餘弦相似度排序，\n最多列出十篇，供使用者查閱。',626,585)
pair(s,392,'問 AI','選出前五篇的摘錄，交給模型回答。\n每個主張都要能回到文件原文。',626,585)
txt(s,'Explanation','相似度衡量用詞有多接近。要判斷答案是否正確，仍須回到原文。',72,593,1140,60,18,teal,true)
s=page('一般問答與比較分析的分工','報告第 3 頁，A01、A04，code/study/skill_router.py，圖為正式比較題回放')
await photo(s,'review/defense/desktop-answer.png',30,157,795,497)
pair(s,174,'一般問答','回答壓縮格式時，也要交代\n編譯時需要哪些函式庫。',844,408)
pair(s,384,'比較分析','分別查證 Clear 和 Apply\n如何改變篩選器和編輯欄。',844,410)
txt(s,'Evidence','本題引用排名第二的 D259。',844,568,415,60,17,rust,true)
s=page('模型收到的五類資訊','報告第 3、5 頁，code/study/context.md，study/README.md 四階段紀錄')
for(const [i,[label,body]] of [['權限　Authority','系統規則優先，文件和記憶只能提供資料。'],['範例　Exemplar','用虛構例句示範如何在主張旁標上文件編號。'],['限制　Constraint','只能依取回的摘錄作答，證據不足時要說明。'],['準則　Rubric','逐項檢查必要條件，確認引文能支持主張。'],['識別　Metadata','用題號連結問題、證據和作答紀錄。']].entries()){
txt(s,'Role '+i,label,70,164+80*i,380,65,21,iris,true);txt(s,'Meaning '+i,body,456,164+80*i,758,65,19)}
txt(s,'Development','開發流程依序為需求檢閱、脈絡設計、程式實作與獨立重算。',70,598,1140,60,18,teal,true)
s=page('一次回饋如何成為可重用的策略','報告第 4、8 頁，study/runs/official/A01.json、memory.json','night')
txt(s,'Example','「比較兩個操作時，除了已生效的設定，\n　還要檢查編輯欄有沒有改變。」',69,179,1150,167,32,'#FFBF72',true)
for(const [i,[h,d]] of [['01　評分','回答後給短評，模型\n整理一條建議。'],['02　審查','檢查內容、重複與關聯，\n最多保存三條。'],['03　重用','下一題比對觸發詞，\n最多取用一條。']].entries()){
txt(s,'Panel heading',h,74+i*391,405,350,65,22,'#C2B9FF',true);txt(s,'Body',d,74+i*391,481,365,109,19,white)}
s=page('引用編號的本機檢查','報告第 5、10、11 頁，code/qa/web.py、code/qa/engine.py')
txt(s,'Setup','假設這次只取回 D285。兩個測試都在本機執行。',70,148,1120,68,21)
table(s,[['回答中的引用','取回的文件','預期結果','實際結果'],['[D285]','D285','接受','接受'],['[D999]','D285','拒絕','拒絕']],[357,276,248,259],263,77)
txt(s,'Constraint','編號通過檢查後，還要核對原句能否支持答案。',70,555,1140,79,24,iris,true)
s=page('同一批八題的三種回答方式','報告第 6 頁，study/runs/official/protocol.json')
txt(s,'Setup','GPT-6.3 Astra 在前四題學習，固定記憶後再做四題保留測試。',70,150,1140,72,20)
for(const [i,[name,body]] of [['直接回答','只給原問題與共同格式要求。'],['固定檢索','加入五篇以內的文件摘錄與自動選出的技能。'],['外部記憶','沿用 M2 的摘錄和技能，最多增加一條策略。']].entries()){
txt(s,'Method','M'+(i+1),69,255+100*i,135,78,33,iris,true);txt(s,'Label',name,238,255+100*i,240,78,22,ink,true);txt(s,'Detail',body,478,255+100*i,746,78,19)}
txt(s,'Calls','共 24 次作答、4 次整理記憶。每個階段各有一題應該拒答。',70,590,1140,65,18,teal,true)
s=page('正式八題的正確率、有據率與用量','報告第 7 至 9 頁，study/runs/official/review.csv，AI 初判，待人工複核')
table(s,[['方法','答對題數','有據題數','總用量（tokens）'],['M1　直接回答','6 / 8','不計','952'],['M2　固定檢索','6 / 8','4 / 6','12,494'],['M3　外部記憶','6 / 8','4 / 6','14,539']],[335,222,222,361],169,78)
txt(s,'Observation','M3 多用 2,045 個 token，其中 1,978 個用於整理記憶。',70,521,1150,65,21,iris,true)
txt(s,'Method note','有據率只計六道可答題。表中是 AI 初判，尚待組員核讀原文。',70,606,1140,52,17)
s=page('當操作經驗遇上統計報表','報告第 8 頁，H03.json 的 M2 和 M3，畫面為正式實驗回放')
await photo(s,'review/defense/desktop-memory.png',35,155,812,508)
txt(s,'Delta','+25',862,169,335,108,58,iris,true)
txt(s,'Units','個輸入 token',869,279,340,56,20)
txt(s,'Explanation','比較題觸發了 L1，\n但報表沒有編輯欄。\n\n兩份回答逐字相同，\n都引用 D224。',869,358,366,243,20)
s=page('檢索救回一題，也漏掉一題','報告第 7 至 8 頁，A01、A02 與 D259、D094')
for(const [i,[label,head,detail]] of [['A01','篩選工具列','直接作答漏了清空編輯欄。\nD259 補上這個操作的第二個效果。'],['A02','寄信前的準備','常見問題頁 D094 沒進前五。\n兩個檢索組都因證據不足而拒答。']].entries()){
const x=68+i*590;txt(s,'Case',label,x,190,510,90,45,i?rust:teal,true);txt(s,'Panel heading',head,x,295,510,76,25,ink,true);txt(s,'Finding',detail,x,376,550,126,19)}
txt(s,'Conclusion','兩題的得失互相抵銷。只看總分，會漏掉檢索造成的差別。',68,563,1140,82,21,iris,true)
s=page('現場操作與原文核對','報告第 11 頁，demo/walkthrough.mp4，左圖為本機實拍')
await photo(s,'review/defense/desktop-quote.png',28,153,803,502)
for(const [i,v] of ['找文件與零筆結果','一般題與比較題','回饋與跨題重用','查驗不合法的引用'].entries()){
txt(s,'Step','0'+(i+1),855,193+i*102,70,63,18,iris,true);txt(s,'Detail',v,922,193+i*102,340,63,19)}
s=page('記憶的適用條件與研究限制','報告第 7 至 10 頁，study/records/official-review.json','night')
txt(s,'Finding','三次取用記憶，沒有多答對一題。',66,180,1160,122,36,'#FFBE71',true)
txt(s,'Details','策略能跨題保存與取用。八題的結果還不足以證明持續進步。',69,342,1160,82,22,white)
txt(s,'Next','下一步要確認兩件事',69,490,1110,59,21,'#C6BCFF',true)
txt(s,'Body','原文是否包含必要條件，以及舊策略是否適用於這次的問題。',69,557,1170,65,20,white)
s=page('備用一　排名與摘錄的配對實驗','研究附錄第 28 頁，study/retrieval_trial/summary.json')
table(s,[['設定','有據次數','正確次數','相對原版勝／平／負'],['原版','12 / 20','16 / 24','0 / 20 / 0'],['只調排名','14 / 20','18 / 24','2 / 18 / 0'],['只改摘錄','16 / 20','22 / 24','6 / 12 / 2'],['兩者合併','18 / 20','24 / 24','8 / 10 / 2']],[282,230,230,398],165,78)
txt(s,'Scope','Astra 共作答 96 次。十二題各跑兩輪，兩題應拒答。此表為延伸實驗初判。',70,594,1150,64,17)
s=page('備用二　V6 自動檢索的終驗','研究附錄第 56 至 57 頁，study/memory_v6/summary.json')
for(const [i,[name,n]] of [['固定取完整句子','18 / 20'],['依過去經驗選方法','16 / 20']].entries()){
txt(s,'Panel heading',name,70+i*600,187,530,74,24,ink,true);txt(s,'Measure',n,68+i*600,280,534,156,58,i?rust:teal,true)}
txt(s,'Scope','Terra 新題終驗的有據次數。自動組在十二題中有十一題選了標題補排。',70,490,1140,78,19)
txt(s,'Note','此處使用事前評分規則，未混入正式八題。',70,591,1140,54,17,iris,true)
s=page('備用三　個人化探索與回答策略','報告第 11 頁，code/static/catalog.js，圖為本機首頁')
await photo(s,'review/defense/desktop-home.png',32,150,799,500)
pair(s,169,'探索記憶','記下近期主題，按需請 Terra\n根據公開摘錄設計新問題。',850,392)
pair(s,407,'回答策略','從評分與短評整理經驗，\n用來協助下一題作答。',850,390)
const draft=build+'candidate.pptx'
await (await PresentationFile.exportPptx(p)).save(draft)
await fs.writeFile(build+'index.json',JSON.stringify({pages,sources}))
const owners=[6,8,13]
await finalizePresentation({workspaceDir:root,candidatePath:path.resolve(draft),finalPath:path.resolve(out+'A1125525.pptx'),explicitTotalSlideCount:15,requiredNativeTableOwnerSlides:owners,pythonExecutable:process.env.RUNTIME_PYTHON,integrityValidatorPath:dir+'inspect_presentation_package_integrity.py',layoutValidatorPath:dir+'inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry',...owners.flatMap(n=>['--require-native-table-slide',String(n)])],fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,receiptPath:path.resolve(build+'validation.json')})
