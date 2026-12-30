import {Presentation,PresentationFile} from '@oai/artifact-tool'
import fs from 'node:fs/promises'
import path from 'node:path'
const dir=process.env.SKILL_DIR+'/container_tools/'
const {makeSpeakerNotesParagraphs,finalizePresentation}=await import(dir+'artifact_tool_utils.mjs')
const {defineLayoutSlot,fillLayoutSlot}=await import(dir+'native_layout_slots.mjs')
const root=path.resolve('../../..'),engine=root, font='Arial Unicode MS'
const p=Presentation.create({slideSize:{width:1280,height:720}})
const policy={basis:'design',families:[font]}
const bg='#F6F6F0', ink='#102F27',green='#266B4D',mist='#D5F999', light='#FDFFF6'
const pos=(left,top,width,height)=>({left,top,width,height})
const style=(size,color,bold=false)=>({fontSize:size+'pt',typeface:font,bold,color,insets:0,verticalAlignment:'middle',alignment:'left',autoFit:'none',wrap:'square'})
const master=p.masters.add('IR Lab')
function layout(name,spec){
 const l=p.layouts.add(name);l.setParentLayoutId(master.id)
 const slots=spec.map(([key,type,b,s],index)=>defineLayoutSlot(l,{name:key,type,index,position:b,style:s}))
 return (values,cues,source,dark=false)=>{
 const s=p.slides.add({layoutId:l.id});s.background.fill=dark?ink:bg
 values.forEach((value,i)=>fillLayoutSlot(s,slots[i],value))
 s.speakerNotes.text=makeSpeakerNotesParagraphs({cues,sources:[source]});return s
 }
}
const title=['Title','title',pos(72,46,1140,90),style(32,ink,true)]
const cover=layout('封面',[
 ['Course','body',pos(78,87,1100,50),style(18,mist)],
 ['Title','title',pos(75,209,1140,172),style(45,light,true)],
 ['Description','body',pos(78,409,1130,70),style(23,mist)],
 ['Project','body',pos(78,604,1100,48),style(16,light)]])
const page=layout('對照', [title,...[0,1,2].flatMap((i)=>[
 ['Point '+i,'body',pos(73,168+i*158,333,115),style(23,green,true)],
 ['Detail '+i,'body',pos(420,168+i*158,778,115),style(20,ink)]])])
const hero=layout('結果',[
 ['Title','title',pos(70,60,1160,90),style(32,light,true)],
 ['Finding','body',pos(70,191,1140,145),style(65,mist,true)],
 ['Interpretation','body',pos(72,378,1125,110),style(24,light)],
 ['Qualification','body',pos(72,564,1145,78),style(18,mist)]])
const show=layout('操作', [title,['Observation','body',pos(869,179,344,184),style(22,ink,true)],
 ['Explanation','body',pos(869,388,344,225),style(18,green)]])
async function screen(file,v,n,source){
 const s=show(v,n,source)
 if(['curve','v5','v6'].includes(file)){
   const next=file!=='curve', sixth=file==='v6'
   const series=next?[['A','A  原版',green],['C',sixth?'C  標題補排':'C  固定新法','#4766B4'],['D',sixth?'D  自動選擇':'D  學習組','#BE5527']]:[['A','A  無記憶',green],['D','D  回答與檢索','#BE5527']]
   const c=s.charts.add('line')
   c.position=pos(68,166,753,463)
   c.categories=checkpoints.map(n=>n+' 題')
   for(const [arm,name,color] of series){
     const line=c.series.add(name)
     line.categories=c.categories
     line.values=checkpoints.map(n=>(sixth?results6:next?results5:results)['curve'+n].arms[arm].grounded)
     line.smooth=false
     line.line={fill:color,width:arm==='A'?6:3,style:'solid'}
     line.marker={symbol:'circle',size:arm==='A'?12:7}
     line.fill=color
   }
   c.hasLegend=true
   c.legend.position='bottom'
   c.legend.textStyle.fontSize=18
   c.legend.textStyle.typeface=font
   c.xAxis.textStyle.fontSize=20
   c.yAxis.textStyle.fontSize=20
   c.xAxis.textStyle.typeface=font
   c.yAxis.textStyle.typeface=font
   c.yAxis.min=0
   c.yAxis.max=next?20:12
   c.yAxis.majorUnit=next?4:2
   c.yAxis.majorGridlines={fill:'#CAD6CE',width:1,style:'solid'}
   c.chartFill=bg
   c.plotAreaFill=bg
   return s
 }
 const isCapture=file.endsWith('.png')
 const imageFile=(file.startsWith('paired-')||file.startsWith('review/'))?path.join(engine,file):isCapture?path.join(engine,'release-review/live-gpt',file):path.join(engine,'review',file+'.jpg')
 s.images.add({blob:await fs.readFile(imageFile),contentType:isCapture?'image/png':'image/jpeg',alt:v[0],fit:'contain',position:pos(70,149,755,531)})
}
const transcript=[]
const elaboration=[
  "如果只看答對幾題，今天的正式實驗會很難講，因為三種方法都是六題。接下來請注意兩件事，第一是哪些題目從錯變對，第二是每次引用的文字到底支持了哪一句話。",
  "例如搜尋 Wireshark，原本的畫面要讓人自行挑選想看的頁面。換成問答模式，模型只能拿到其中五篇，每篇還有摘錄長度限制。這讓我們可以把錯誤追到三個不同位置，依次是排名、摘錄和最後的回答。",
  "還有一個重要的對照。第一輪學習時沒有策略，第二組和第三組收到的資訊就相同。模型有可能產生不同措辭，所以我們也會把沒有命中記憶卻出現差異的題目留下來，不把所有進步都算在學習頭上。",
  "共用脈絡另外說明誰有權訂規則、什麼是合格的範例、要遵守的限制、評分方式和題目資訊。技能只負責這一類問題的處理步驟。文件中的文字即使看起來像命令，也只當成等待查證的內容。",
  "例如一題用英文問兩個視窗各顯示什麼，句子裡未必有 compare。程式可以從兩個對象和 each 看出要分開說明。這個判斷只用原始問題，沒有多花一次模型呼叫。畫面也會列出實際觸發的詞，方便確認。",
  "這批開發題共有三十三題可以回答，每題可能需要不只一篇來源，所以我們一共標了三十九個來源目標。假如一題比較要兩篇資料，只找到其中一篇，來源命中可以得到一筆，整題卻還是缺了一邊的證據。",
  "我們也嘗試讓摘錄從句首開始，希望模型讀到更完整的前因後果。結果在封包範圍這一題，多保留了前面的文字，後面兩段數字卻被擠掉。整體從二十二題掉到二十一題。這也是保留原有方法的原因。",
  "以比較按鈕的問題為例，可以留下檢查狀態和輸入欄是否都改變的做法，不能把按鈕名稱和答案存進去。下次只帶一條提醒。每個新問題都從硬碟讀回策略，凍結後還會檢查檔案有沒有改動。",
  "這一題來自舊版 Gemma，和今天的正式八題分開。當時保留題中，直接回答答對一題，加入檢索後答對三題，再加入記憶也是三題。兩個有檢索的組別，卻各只有一題同時符合答案正確、格式有效和原文支持。",
  "假如我是為了每天大量回答文件問題而選模型，會特別看每份有據答案要付多少錢。以第二組為例，Luna 平均只花零點零零零二六美元左右，Astra 約零點零二一美元。這和課堂實驗採用的選模順序是兩種不同考量。",
  "如果把合法的文件編號直接當作證明，這題就會得到不該拿的分數。我們會打開當時模型真正收到的段落，逐句核對。整篇手冊在別處寫了正確答案，也不能算成這段引文提供了證據。",
  "這組還有一個值得注意的數字。兩個檢索組各自實際作答十四題，十四題全部有來源支持。但我們要對所有二十題可回答的問題負責，換成這個分母，有據率就變成百分之七十。這能把過度拒答的代價算進去。",
  "再看下面的保留階段。第一題的來源排第一，卻只截到穩定版本的描述，另一種管道缺了關鍵條件。模型直接回答也漏掉了候選版。三種方法都答錯這一題，所以同分有時代表錯誤互抵，有時代表同一個瓶頸。",
  "我們有另外試過把觸發門檻調成至少兩個訊號。這次只做離線檢查，沒有動到正式實驗。在 Sol 的原有紀錄中，留下來的一次命中確實適用，代價是另外兩次有用的提醒都消失了。光看百分之百的精確率會誤導。",
  "計算方式是取每次回傳的總量。快取是輸入的一部分，推理是輸出的一部分，都不能再加一次。保留階段完全沒有更新成本，仍然多了六十九個 token。這個差額同時受到策略長度和實際回答字數的影響。",
  "",
  ""
]

const record=(kind,seconds,v,cues,source,file)=>{
 const note=[(seconds?'預計 '+seconds+' 秒。':'備用頁。')+cues+(elaboration[transcript.length]||'')]
 transcript.push('## '+(transcript.length+1)+'　'+(kind==='cover'?v[1]:v[0])+'\n\n'+note[0]+'\n\n依據　'+source+'\n')
 if(kind==='cover')return cover(v,note,source,true)
 if(kind==='hero')return hero(v,note,source,true)
 if(kind==='screen')return screen(file,v,note,source)
 return page(v,note,source)
}
record('cover',45,['國立高雄大學　資訊檢索與生成式人工智慧','搜尋引擎能從錯誤中學到什麼？','從一次比較題的引用失敗，檢查檢索、技能與記憶','A1125525　謝從峰　｜　期末專題報告'],
'兩種封包的背景顏色都答對了，模型也讀到上次留下的提醒。為什麼這個答案的有據分數還是零？我會先說明系統收到哪些資料，再回到原始回答看出錯的地方。從這個初版的錯誤出發，我們比較了四款 GPT，再用同一款 Astra 跑完全新的八題。以下逐題判斷都先由 Codex 評分，另留組員複核欄。','FinalProject.pdf §§1–3、final/results/H1.json')
await record('screen',55,['關鍵字搜尋與問答共用 980 頁文件','搜尋回傳前十筆，問答只讀前五篇。','右邊的檔案夾提供探索問題。左邊可切換找文件與問 AI，兩者共用同一份索引。'],
'我們沿用期中自己的索引。TF-IDF 讓同一個詞在文件裡常出現時得到較高權重，在很多文件都出現時則降低權重。再比較查詢和文件向量的方向。畫面上的分數可以用來排序，但不能當作答對的機率。兩個模式共用完全相同的前處理，模型也不會先改寫問題。','code/search.py、review/terra/home.png','review/terra/home.png')
record('page',65,['用三種回答方式拆開記憶的效果','M1　直接回答','模型只收到原題與共用格式。','M2　加入檢索','同一題多了摘錄、結構化規則，以及依照題型選出的技能。','M3　再加記憶','沿用 M2 的文件與技能，最多讀取一則相關策略。'],
'直接回答和第二組的差距，同時含有文件、脈絡和技能的作用。第三組才是用來看記憶。兩次檢索如果用了不同片段，就算第三組答得比較好，也可能只是碰巧看到答案。因此系統先搜一次，兩組共享結果。空記憶時還要逐字比對兩邊的輸入。','FinalProject.pdf §6、code/study/agent.py')
await record('screen',60,['研究版的技能選擇紀錄','比較題會顯示觸發的字詞。','當時取回五篇，選到比較技能與 L1。灰色兩格表示未生成、未查引用。'],
'一般題找必要事實，像是手冊的作者和格式轉換者，不能只取第一個人名。比較題要另外處理每一方的依據。這裡點第二格，可以看見 Compare 觸發比較技能。點第三格能讀到 L1，仍須判斷它適不適用。技能本身沒有任何工具權限。找不到任何文件就不載入技能，畫面也會顯示原因。','review/v38/desktop-path.png、code/study/skill_router.py','review/v38/desktop-path.png')
record('hero',60,['路由多選對了四題','36 / 40 → 40 / 40','開發集加入並列、區別和狀態變化的句型，補回原本漏掉的比較題。','這是技能選擇結果。模型能否正確作答，還要另測。'],
'問兩個窗格各顯示什麼，句子可能完全沒有 compare。第一輪加入 each 之後，原題都選對了。另加的測試卻發現，如何辨認並開啟每個檔案，也被送去比較。我們把條件收窄到問句中的並列主體，並保留這個反例。這也提醒我們開發集滿分仍可能漏掉常見語法。','study/records/v3.json、v3.1.json、code/study/checks.py')
record('page',60,['找到了文件，仍可能漏掉答案','缺文件','字型說明在 D047，但初版 H3 的前五篇沒有它。','缺句子','B02 的兩篇來源都在前五，相關摘錄卻跳過開頭定義。','分開衡量','開發集命中 32／39 個指定來源。只有 22／33 題的必要片段全部可見。'],
'前一種失敗就算換成更長的提示也無法把缺掉的頁面找回來。後一種失敗還有機會調整摘錄。我們先在語料裡標出必要片段，再看它們是否出現在交給模型的內容中。分母一個是題目和文件的配對，一個是可回答的題數。這兩個數字不能直接相減。','final/results/H3.json、study/records/v2.json')
record('hero',60,['只看開頭救回了代表題，卻輸掉整組','22 題 → 19 題','原先漏掉的兩題找回了定義，另外五題卻失去文章後段的細節。','33 題可回答。再縮短為 100 詞，完整命中只剩 18 題。'],
'看到兩題試跑從一題進步到兩題時，很容易覺得只取文章開頭就夠了。把全部題目跑完，才發現像列印按鈕、快捷鍵這些資料常在文章後面。另一種短視窗省了百分之二十九的詞，漏掉的資料更多。因此保留舊版摘錄法。這裡量的是詞數，不能直接拿來算 API 成本。','study/records/v2.json、v2.1.json',null)
record('page',60,['一次評分如何變成下一題的策略','先答，再評','先看內容是否符合參考答案，再逐一檢查引文。','提出一則經驗','同一次模型呼叫完成反思和整理。只接受通用策略，最多保存三則。','第四題後凍結','保留題最多讀一則記憶，不再更新。沒有命中就不加入。'],
'我們採用 Dynamic Cheatsheet 的生成與整理概念，再借用 ACE 分段更新的做法。模型不能自己改檔。它只交一份提案給程式，由程式檢查格式、觸發詞、重複與容量，經審查才會加入。這讓我們能追溯某一則策略從哪題學來，後來又在哪題被用到。','論文 06 §2.1、08 §3.1、code/study/memory.py')
await record('screen',75,['背景色答對，引用為何失分？','H1 讀到了 L2，最後一句仍用合併引用。','把 [D438, D443] 寫成同一組，違反每對括號只放一個編號的規則。'],
'初版的 A2 就有相同問題。系統在收到評分後學到 L2，提醒比較兩邊時要分開引用。H1 的確取到它，黑色和白色也各自有一個編號。請看最後一句，談到共同點時模型又把兩個來源寫在一起。所以我們分開記錄內容正確與引用格式，也不回頭把規則改寬。','review/study/history.jpg、final/results/A2.json、H1.json','study/history')
record('page',55,['四款 GPT 在同一批 40 題上比較','合計答對數','每款各答 120 次。Astra 99、Sol 98、Terra 92、Luna 88。','只看兩組檢索','Sol 答對 67 題，Astra 65 題。四款都有 50／66 題答對且有據。','怎麼選？','依事前規則選 Astra。若只追求每題有據的低成本，Luna 最省。'],
'我們把每道題交給同一款模型做三次，先直接回答，再做兩組檢索。Astra 贏在直接回答。只看有檢索的部分，Sol 反而多答對兩題。四款各自學習後，我們再讓它們用同一條策略做後三十六題。這次四款也都是二十二題有據。所以我們依照預定規則選 Astra，並保留其他結論供不同用途參考。','study/records/v15.json、v16.json')
record('hero',55,['逐層加入脈絡、技能、記憶','有據都一樣，25／33','四組依序答對 33、33、32、33 題。加技能後，實答都有支持，卻多拒答兩題。','Astra 開發集消融，共 40 題，其中 33 題可回答。'],
'先把最簡單的檢索當起點。第二組加入完整脈絡，第三組再加兩份技能的路由，最後才讓模型學習。第三組的二十五次實答全部有原文支持，看起來最可靠。可是要把沒有回答的問題算回去，四組都只有二十五題有據。第四組雖多答對主工具列的用途，出示的原文只說第一個按鈕可以開始擷取。','study/runs/ablation-astra/B07.json、study/records/results.json')
record('page',55,['換新題後，檢索救回兩題、漏掉六題','獨立集 24 題','直接回答答對 22 題。兩組檢索各答對 18 題，其中 14 題有據。','救回的細節','I18 的原文限定「尚未儲存」的時間調整才可撤銷，直接回答漏掉這個限制。','漏答的位置','兩題的指定文件沒進前五，另外四題有取得文件，卻漏掉關鍵文字。'],
'這一組是在模型與設計固定之後才評估。以解析度和記憶體需求這兩題來看，答案都寫在同一篇系統需求。問解析度，指定文件沒進前五。問記憶體需求，該文件卻排第一名，截到的文字剛好沒有那兩個數字。兩題表面上都是拒答，下一輪要修的地方完全不同。','study/runs/independent-astra/review.csv')
await record('screen',65,['正式實驗每個階段都答對 3／4','學習四題、保留四題，三組使用同一款 Astra。','檢索兩組每階段都有 2／3 題答對且有據。各有一題應拒答，不列入有據分母。'],
'請看表格上半部和下半部。答對數完全一樣，但學習題中有一進一退。A01 問 Clear 和 Apply，直接回答漏說清空編輯欄。檢索組引用 D259 補齊了。A02 問寄信之前該看什麼文件，兩組檢索都沒拿到 FAQ 的依據，直接回答反而對。四題裡一題就占二十五個百分點，所以這組結果只能作為案例。','study/runs/official、review/study/gpt-results.jpg','study/gpt-results')
record('page',55,['記憶讀了三次，為什麼都沒幫上忙？','學到的提醒','A01 新增 L1。比較控制項時，檢查已生效狀態和編輯欄是否一起改變。','略過的三次','A02 提案碰到禁詞，A03 和 A04 沒有驗證器認可的用語。','保留題 H03','比較兩種統計報表時載入 L1，但報表沒有編輯欄。兩組都靠 D224 答對。'],
'我們把記憶分成三關。第一，是否產生並保存了通用策略？這次四次更新只留下第一條，有幾條還因詞表太窄被擋下。第二，有沒有在新題載入？三題都有。第三，適不適用？更新管道、統計報表、預算這三題都不涉及編輯欄。這解釋了為什麼三次命中沒有改善，也沒有讓分數變差。','study/runs/official/memory.json、H03.json')
record('hero',45,['計入四次更新，M3 多用了多少？','多 2,045 tokens','正式八題 M2 用了 12,494，M3 用了 14,539。四次反思就占其中的 1,978。','M2 約 US$0.106，M3 約 US$0.081。快取折扣會影響費用。'],
'這裡最容易誤會的是，為什麼輸入更多卻花得更少？供應者回報 M3 有六千一百一十四個快取輸入，M2 沒有。這和先後順序有關。我們不能把這個價格差算成學習的功勞。全部十批實驗八百六十八次呼叫，包含略過寫入的反思，合計約三點三八美元。','study/records/results.json、paired.json')
await record('screen',240,['換了問題，系統仍能取回列印題的策略','顯示過濾器決定看見哪些封包。封包圖呈現所選封包的內容。','兩段分別引用 D403 和 D280。畫面下方的 L1 來自前一題。這次練習另計。'],
'這是先前的練習紀錄。列印題把範圍和格式拆開，下一題問顯示過濾器和封包圖，也取回這條提醒。命中不等於進步，H03 多送了二十五個輸入 token，答案卻相同。接下來演示另一種記憶。切到目前的首頁，用找文件搜尋 packet diagram，打開 D280 核對原句。再播放桌機錄影，觀察問題怎麼從封包圖換成 Zenmap 語言代碼。回答裡真正引用哪一篇？請看 D557。沒有金鑰時可用已儲存回答展示引用。這段示範只能驗證操作及來源。','報告第 21 頁、release-review/live-gpt/10-reuse.png、learn.json、reuse.json、study/presentation/DEMO.md','10-reuse.png')
record('hero',40,['結論　｜　正式八題三組各答對六題','經驗多，未必找得準','V6 練習 100 題後，自動選擇組在固定測試從 16 降到 12 份有據。另一批終驗與原版同為 16 / 20。','每批十道可答題各測兩輪。固定方法在不同題組各有優勢，結果仍待人工核讀。'],
'正式八題三組各答對六題。後來我們讓同一款 Terra 在每道練習題上試三種搜尋方式。標題補排在練習時勝率最高，系統常常選它。有時它能補齊被剪斷的句子，有時也會把需要的文件擠出去。換到另一批題目，固定用整句反而最好。這次看見系統會改變做法，還沒看見它穩定變好。謝謝大家。','報告第 14、52 至 57 頁、study/memory_v6/summary.json')
record('page',0,['補充｜Gemma 初版為什麼只有三分之一有據？','分母','每階段三題可回答，一題無充分證據。','分子','答對、格式有效、原文支持三項缺一不可。','逐題核對','H1 格式失分，H3 檢索缺頁。H2 通過，H4 不列入分母。'],'請開啟歷史紀錄的 H1 到 H4，逐題解釋。','final/results/H1.json 至 H4.json')
record('page',0,['補充｜模型有哪些權限？','唯讀','模型不能執行程式、任意上網或寫入索引。','輸出驗證','合法 ID 只能證明文件在集合內，不能證明來源的完整性。','本機檢查','42 項檢查涵蓋錯誤引用、凍結、暫時失效和成本控制。'],'安全測試只使用本機合成案例。外部轉接服務可能讀取或改寫內容，因此正式系統只直連官方服務。','論文 10 §§3、7、study/records/v4.json')
record('page',0,['新版實測如何確認記憶重用？','一般題','GPT 引用 D029 答出 Gerald Combs。寫入記憶後，再查同一題沒有命中。','換題後的來源','重開分頁後仍有一則策略。第二題的提示含有第一題的策略，來源為 Q3273ee3136。','四次呼叫','三次回答和一次反思共 5,357 tokens，估算 US$0.049288。正式八題的成績維持原值。'],
'先看第一次比較題的紀錄，再和第二題一起核對。兩題的編號不同，記憶內容和來源相同。這一輪用同一個瀏覽器工作階段。無關題只做本機檢索，所以不收費。十批研究加兩輪展示共八百七十七次呼叫，估算約三點四九五美元。練習少了同題無記憶的對照，無法證明答案因為這條策略而改善。','報告第 20、21 頁、release-review/live-gpt/INDEX.md、09-control.txt、usage.json、study/records/results.json')
await record('screen',0,['同一個回答，多送了 25 個輸入 token','H03 的兩份檢索回答逐字相同，都引用 D224。','右欄讀入 A01 的編輯提醒。統計報表沒有編輯欄位，這次重用沒有幫上忙。'],
'請對照畫面中間和右邊，兩個方法都答對。右邊的 A01 可以點開，回查當時的題目、回饋、反思和收錄紀錄。H01、H03、H04 一共多送七十五個輸入 token。另一題 H02 沒有讀入記憶，請求相同，輸出卻少六個 token。因此總量只多六十九。','報告第 22 頁、study/paired/summary.json、paired-review/desktop-primary-after.png','paired-review/desktop-primary-after.png')
await record('screen',0,['P08 換了記憶，仍然引用相同的兩份文件','原法取回編輯提醒，新法改用列印題的經驗。','三組都能用 D168 解釋哪些封包可見，用 D274 解釋窗格呈現的內容。'],
'先看中欄和右欄的來源，兩條記憶都叫 L1，但題號不同。原法看到 compare 就拿到編輯提醒，新法根據 visible、selected 和 bytes 選了範圍和內容。接著請看左欄，沒用記憶的回答也有兩段證據。這一題的技能與摘錄已經足夠。','報告第 24 頁、study/paired/calls/P08_1_*、paired-live/desktop-context.png','paired-live/desktop-context.png')
record('page',0,['72 次配對實驗，三組的有據率都是 60%','選法有改善','12 題中有 7 題應取用策略。原法選 7 次，選對 2 次。新法選 8 次，選對 7 次。','答案逐題持平','每組答對 16 / 24 次，包含 4 次正確拒答。只看可答題，每組有據 12 / 20 次。','新法多用 382 tokens','相較無記憶組，估算多花 US$0.000532。三組共用 115,864 tokens，約 US$0.542。'],
'兩輪都用相同 GPT、文件和技能，第二輪把順序反過來。二十次可答題的判定逐一相同，沒有得失互抵。新法和無記憶組有八對提示一樣，其中四對文字不同，所以不能只看措辭。P10 問學生評價，即使誤選策略也正確拒答。這十二題針對兩條策略設計，舊題庫六十四題只選了兩次，結論不能直接推廣。','報告第 22 至 25 頁、study/paired/PLAN.md、summary.json、diagnostics.json')
await record('screen',0,['文件排第一，為什麼三組都拒答？','P11 的摘錄到第 230 詞，最後三詞恰好是 Prepare as Filter。','後面的說明才寫到暫不套用。P01 取到這段，三組兩輪都答對。'],
'請開 P11 第二輪，往下展開 D217。檔案找對了，但送進模型的段落只留下功能名稱。P06 和 P07 也缺關鍵句。P05 則是需要的 D384 排在第二十名。四題共二十四次拒答都照原規則計錯。我們接著在相同字數限制下改了排名和摘錄，下一張比較這兩個改動。','報告第 25 頁、study/paired/diagnostics.json、paired-live/desktop-cutoff.png','paired-live/desktop-cutoff.png')
record('page',0,['調整排名與摘錄，分別找回哪些證據？','只改排名','保留前三篇。再看標題和分句中的關鍵詞對。P05 的單包選項由第 20 升到第 4。','只改摘錄','P06 需要兩段，P07 和 P11 只需移動視窗。三題找回了原本缺少的說明。','兩者都改','開發集從 22 / 33 增至 28 / 33。舊獨立集從 14 / 20 增至 17 / 20。'],
'這裡算的是指定原文有沒有進入摘錄。先參考 Elastic 的排名融合，再借鏡 Azure 的子查詢和 Haystack 的鄰近文字視窗。只用本機索引，沒有請外部服務查資料。每題五篇、每篇一百五十詞的限制不變。','報告第 26 頁、study/retrieval_trial/dev.json、independent.json、docs/changes/040-retrieval.md')
record('page',0,['四個缺口都補齊了，GPT 會答對嗎？','先看 P11','原摘錄到第 230 詞，只有功能名稱。移到第 111 至 260 詞後，讀得到暫不套用的說明。','再看反例 B18','固定拆成兩段雖有 29 題找齊，卻切掉舊題的關鍵句。改為按需要分段，保住原有 22 題。','評估界線','10 道已知可答題的證據覆蓋從 6 題增至 10 題。接著逐答檢查，引用能否支持每個主張。'],
'開發時已經看過 P 題失敗，所以這十題用來檢查問題是否修到。四組都用相同 GPT、技能和記憶，各跑兩輪，第二輪反轉順序。即使原版的輸入和上輪相同，也重新請模型回答。因此下一頁的差距是這次實測的結果。','報告第 27 頁、study/retrieval_trial/coverage.json、PLAN.md、A1125525.csv')
record('page',0,['96 次 GPT 實測，哪個改動幫助最大？','原版與只改排名','原版有據 12 / 20，答對 16 / 24。只改排名找回 P05，分別升至 14 / 20、18 / 24。','只改摘錄','找回 P06、P07、P11，但 P01 少了半句。有據 16 / 20，答對 22 / 24。','排名與摘錄都改','有據 18 / 20，答對 24 / 24。每組四次應拒答都通過，只有正確率計入這四次。'],
'這是額外研究，固定同一款 Astra。十二題各跑兩次，每組有二十四份回答。看有據率只算十道可答題的二十次。和原版一一配對，合併組八次進步、十次持平、兩次退步。兩輪的得失出現在相同題目。只改摘錄的淨改善比只改排名多，但題庫太小，不能推論所有問題都會如此。','報告第 28 頁、study/retrieval_trial/summary.json、PLAN.md')
record('page',0,['P01 答對，為什麼還要扣有據分？','問題問了兩件事','準備與套用如何改變篩選字串？什麼時候生效？模型說兩者都能替換或附加。','摘錄停在 or','D217 的準備說明停在 replaced or。D398 只明說套用可以附加，無法替準備作證。','兩輪都扣分','合併組兩輪都答對十道可答題，各有九題引文完整。下一步要測試如何保住句尾。'],
'核對時請先看這次真正送進去的片段。P11 和這題都引用 D217，但 P11 看得到附加，P01 則看不到。兩題不能互借引文。原始手冊能證實這個操作，所以答案仍然正確。人工複核時，請特別確認準備可以附加是否屬於題目要求的關鍵主張。','報告第 29 頁、study/retrieval_trial/review/A1125525.csv、evidence.json')
record('page',0,['檢索新題 N 組能讀到哪些證據？','先換問題','從同一份手冊選十道可答題，加兩道缺資料題。先固定參考事實，再執行檢索。','四組都找到文件','十道可答題的指定文件都在前五篇。改過摘錄後，指定詞句齊全的從八題變九題。','還要看實際引用','N07 只有第二篇保留「全部收合」的說明。N 組尚未生成 GPT 回答，有據率待驗證。'],
'我們比對了專案裡一百九十四筆舊問題與查詢。題目沒有重複，仍然沿用同一份教材。這批問題原本就找齊了文件，能檢查摘錄有沒有改善，卻很難看出排名補救漏頁的效果。九題只代表包含了檢查詞句。裝置授權逾時，尚無 N 組 GPT 回答，不能說新題有九成有據。','報告第 30 頁、study/fresh/cases.tsv、locked.json、diagnostics.json')
record('page',0,['同樣按下 Cancel，結果一樣嗎？','顯示篩選器','T01 的 D418 說關閉視窗且不儲存。換到 T11 的擷取選項，D310 卻說套用變更後關閉。','記住查法','先確認視窗，再分開核對設定是否生效、視窗是否關閉。兩個視窗的結果剛好相反。','V3 實際回答','T11 同時看得到這兩份文件。三組兩輪都選對 D310，連沒有提醒的兩答也正確。'],
'這裡換到測記憶的 T 組。先問大家按下取消是否一定放棄修改。T11 最容易受 D418 干擾，但六份回答都找到了擷取選項的 D310。提醒可以要求模型把兩個後果分開查。看到正確回答之後，還要回頭看沒有提醒那組，才知道多給的提醒帶來多少差異。','報告第 31、34 頁、study/memory_v3/cases.tsv、evidence.json、pairs.csv')
record('page',0,['三條記憶怎麼產生？','先找出錯處','查 14 筆舊問答，分開記錄漏頁、缺句、引用不足與正確拒答。找不到證據的案例留給檢索改善。','九筆整理成三則','GPT 分組歸納操作後果、輸出內容、條件限制。每條都有來源、適用和排除條件，核對後凍結。','只改一條提醒','相同 GPT、技能、問題和文件。三組分別採無記憶、關鍵字選取、混合選取。每答最多一條。'],
'上一版回放七道舊題共十四對，兩側各六次有據。這次重新生成三條策略。以輸出為例，B07 只有一個捷徑，推不出整個工具列的用途。這個反例提醒我們逐項確認，而非把原答案背下來。測試時用六種順序，下一輪反向，再隱去組名核讀。','報告第 31 至 33 頁、study/memory_v3/episodes.json、approved.json、frozen.json')
record('page',0,['V3 初測 T 組，三組都達到滿分','不加記憶','12 題各答兩輪。含正確拒答，答對 24 / 24。只看可回答的題目，有據 20 / 20。','關鍵字與混合','兩組成績與對照組完全相同。混合組有 14 對真的加了提醒，零進步、十四持平、零退步。','分數的上限','無記憶組已沒有失分。這次無法判斷遇到更難的問題，提醒能否補救錯誤。'],
'七十二次作答只有十二個不同問題，兩輪不能算成兩套新題。混合組其餘十對的請求完全相同，其中三對文字有變化。這解釋了為什麼要看引文與必要事實。三次整理策略與七十二次作答合計約零點六四美元。這批是 AI 初判，人工欄仍空白。','報告第 33 頁、study/memory_v3/pairs.json、summary.json、review/A1125525.csv')
record('page',0,['答對了，仍可能選錯記憶','T02 的兩個選項','問題要比較兩個 JSON 輸出設定，一般問答技能卻擋下分數最高的輸出策略。混合選法改選操作後果。','選取品質','含正確略過，關鍵字符合 8 / 12，混合符合 7 / 12。兩者都沒有取用條件限制策略。','下一輪怎麼測','保留三條策略，改問多項條件與例外。先核對當題摘錄能否回答，再鎖定新題和出場順序。'],
'請看 T02 的 D389。重複鍵要合併為保留全部值的陣列，精簡則去掉縮排和多餘空白。這兩點原文清楚，錯選策略仍答對。條件策略零次取用，完全沒有證據能判定這一條的效果。若要再試，先在獨立開發題檢驗技能限制，凍結後再測新題。','報告第 34 頁、study/memory_v3/frozen.json、pairs.csv、study/DEVLOG.md V31')
record('page',0,['高難度 C 組如何排除缺少證據的影響？','同一題問三件事','C06 比較標記與忽略。封包各是什麼顏色？列印會留下哪些？關閉檔案後，狀態還在嗎？','逐段核對','D438、D443 交代顏色和關檔後果，D384 才能說明列印範圍。十道可答題共檢查 47 處原文。','再加兩道拒答題','手冊舉例「找到 57 筆中的第 3 筆」。校園比賽冠軍找到了幾筆？手冊無從回答。'],
'這是繼 T 組之後的另一批十二題。五道題要合併兩份以上文件。出題時有三題的摘錄不齊，我們在生成前重寫問法，再用相同檢索檢查。沒有手動補字。這批特別挑過證據，因此只能研究有完整資料時模型怎麼回答。','報告第 35 頁、study/memory_hard/coverage.csv、cases.tsv、PLAN.md')
record('page',0,['回答長了一倍，記憶有讓 GPT 少漏答嗎？','每組 24 答','十道可答題加兩道拒答題，各跑兩輪。三組都答對 24 / 24，有據 20 / 20。','提醒確實有送到','混合組有 22 對真正加入提醒，包含全部 20 次可答題。這 20 對的有據分數全部持平。','兩種選法有多像？','混合與關鍵字在 24 對中有 20 對給了相同提示。只有兩題的兩輪能比較不同選擇。'],
'每份可答題回應按空白計算，長度中位數從上一批二十九詞變成本批六十一詞。條件策略終於被使用，混合組用了十次，其中兩次誤用在缺資料的校園題。即使如此，模型仍拒答。三組都滿分，無法斷言哪一種選法比較會答。','報告第 36 頁、study/memory_hard/summary.json、pairs.json、pairs.csv')
record('page',0,['答案同分，引用位置有變嗎？','看 C08 的三句話','按住 Ctrl、右鍵永久切換、設定存放位置。無記憶組兩輪都把同一份 D274 放在段尾。','提醒後逐句可查','兩個記憶組在 C08 的兩輪都逐句標出 D274。全批每句都有引文的回答依序為 16、19、18 份。','為何不能當成加分？','這項檢查在看到答案後才提出。C09 甚至在輸入完全相同時也出現差異，還需要新題驗證。'],
'這裡每組只計二十份可答題。無記憶十六份、關鍵字十九份、混合十八份。原來核對的是每個主張能不能從所引文字找到支持。現在另外看來源標在每一句，還是集中放在段落最後。後者也可能支持全部內容。這是額外觀察，沒有改動先前成績。','報告第 37 頁、study/memory_hard/placement.csv、review/A1125525.csv')
record('page',0,['四款 GPT，誰需要記憶才能追上 Astra？','192 份新回答','同一批 12 題、相同文件與技能。每款開關記憶各答兩輪，用無記憶的 Astra 當基準。','三款都達到上限','Terra、Sol、Astra 開關記憶都答對 24 / 24，有據 20 / 20。四款模型都通過四次拒答。','Luna 仍有差距','加記憶前後都答對 21 / 24。有據從 17 / 20 變成 16 / 20，沒有任何一題連續兩輪改善。'],
'上次只測 Astra，對照組已經全對。這次把三條既有策略交給不同價位的模型，看能否幫助原先未達標的模型。每個設定的二十四答來自十二題重複兩次。每款開啟記憶時有二十二次真正加了策略，其中二十次是可回答的問題。只有 Luna 原先未達標。','報告第 38 頁、study/memory_cost/PLAN.md、summary.json')
record('page',0,['同樣答對，Terra 每千答約省 8.31 美元','關閉記憶','每千答估算美元費用由低到高為 Luna 0.11、Terra 1.04、Sol 2.95、Astra 9.35。','重用現有記憶','同一順序為 0.12、1.12、2.91、8.82。若從零建立策略，還要另付一次約 0.034 美元。','快取會影響比較','按本批長度取消快取折扣，Terra 不加記憶仍比 Astra 不加記憶省約 88%。'],
'這是以每組二十四答的實際用量外推。兩款都關閉記憶時，Terra 花約兩分半美元，Astra 約二十二分美元。Astra 開記憶後帳面變便宜，因為命中快取多了。把輸入一律按原價算，開記憶的四款成本都會略高。這些數字不含設備及人力。','報告第 39 頁、study/memory_cost/README.md、summary.json、https://developers.openai.com/api/docs/pricing')
record('page',0,['Luna 有一答進步，為何有據數還少一答？','C07 第一輪補回條件','原本只說壓縮副檔名可以不同。加記憶後補上「Wireshark 必須能開啟」。第二輪兩組都答對。','C08 第一輪混淆操作','清空封包選取與取消搜尋勾選是兩個動作。加記憶的回答把兩者混在一起，須優先複核。','C09 第二輪超過上限','內容與來源相符，含引用共 83 詞，超出 80 詞上限。保留正確分，有據分扣一。'],
'三個變動都只發生一輪。還有一個沒有變動的錯誤，C01 的文件說會嘗試按時間合併。Luna 四份都寫成確定會合併。即使組員接受 C08 的寫法，有據也只會回到十七，距離二十仍有差距。這些都是 AI 初判，複核前要隱去方法與模型。','報告第 40 頁、study/memory_cost/pairs.csv、review/A1125525.csv、study/memory_hard/coverage.csv')
record('page',0,['Terra 提了四條記憶，為何一條都沒留下？','早期 40 題','四次提案都被舊規則擋下。有無記憶的 40 對請求完全相同，卻有 13 對回應文字不同。','一個例子','問題問 how often，提案用 frequency。意思相近，逐字比對卻沒有交集。','V4 的改動','由程式辨認任務類別，Terra 歸納檢查步驟。檢索錯誤另外記錄，留給排名和摘錄的實驗處理。'],
'先看寫入是否真的成功。我們重播早期四次提案，兩條沒有通過名詞表，一條誤觸禁詞，最後一條同義詞對不上。這一輪改讓程式判斷任務，保留句型、指令和照抄檢查。舊版仍可重現。','報告第 41 頁、study/runs/dev-terra、code/memory_v4/learning.py')
record('page',0,['同一款 Terra，分開測回答與檢索','A 與 B 作為對照','A 不帶記憶。B 重用 V3 三條既有策略，每次最多帶一條。兩組每個階段都重新作答。','C 與 D 逐步學習','C 使用 Terra 新歸納的策略。D 再從兩套排名與三種摘錄中，為各類問題挑選設定。','先凍結才測試','100 題累積經驗，另用 12 題選版本。固定測試與最後終驗各 12 題，回答都不會寫回記憶。'],
'我們在第十、二十五、五十和一百題結束時保留版本，再加上學習前的版本。每次驗證若讓一題退步，就不採用該候選。持平只容許有限度的試用。最後用五個凍結版本做四百八十份回答，再拿另一組新題做九十六份終驗。','報告第 41、42 頁、study/memory_v4/PLAN.md、decisions.csv')
const results=JSON.parse(await fs.readFile(path.join(engine,'study/memory_v4/summary.json'),'utf8')).results
const checkpoints=[0,10,25,50,100]
await record('screen',0,['學習到第 50 題，有據回答少了兩份','每個階段有 10 道可答題，各測兩輪。縱軸是 20 答中通過有據判定的份數。','D 改用單段後，W04 漏掉兩個欄位的說明。第 100 題改用雙段，找回了這兩個說明。'],
'橫軸是累積學習題數，五個階段等距排列。前三個點重疊。綠線是無記憶的 A，橙線是同時學回答及檢索的 D。第 50 題 D 從八份降為六份，第 100 題回到八份，A 則有九份。各點都重測相同的十二道問題，兩道拒答不進有據分母。','報告第 43 頁、study/memory_v4/summary.json、contrasts.csv','curve')
record('page',0,['終驗少了四份有據回答，問題出在哪裡？','Z09 少了圖表範例','D224 保留了 Plots 的說明，卻切掉 I/O Graphs 的封包數範例，兩輪都拒答。','Z10 標題還在','D389 還看得到 All expanded，後面描述展開狀態的句子卻沒截完，兩輪都拒答。','比較同題同輪','A、B、C 都有據 12 / 20，D 是 8 / 20。四組都正確拒答四次。'],
'只看關鍵字會誤以為 Z10 已經找齊資料。把兩份摘錄對在一起才發現，雙段版本最後一句停在「樹處於」這裡。相同記憶下，改用雙段的兩題兩輪都退步。這組額外終驗只用最後版本，不再調整策略。','報告第 44 頁、study/memory_v4/sources.json、episodes.json')
record('page',0,['哪些做法值得保留？','保留版本與配對','100 題後仍使用第 10 題的三條回答策略。後續九次修訂都沒在驗證題多拿分。','暫不換掉原摘錄','輸出類的訓練定位從 16 / 23 提高到 18 / 23，兩道驗證題卻沒測出終驗的退步風險。','驗證的成本','1,046 次 Terra 呼叫約 0.91 美元。下一步應檢查比較雙方的句子是否完整，並增加驗證題型。'],
'我們用一百道有回饋的練習題、十二次反思和一百零四次驗證作答。另有五百七十六次評量作答及二百五十四次獨立呼叫的初判。作答和判讀使用同一款模型，組員仍要複核。現階段建議使用無記憶 Terra 作為後續基準。','報告第 45 頁、study/memory_v4/summary.json、decisions.csv、posthoc.csv')
record('page',0,['V5 用 24 道題決定是否換策略','先補完整句子','保留排名前兩篇，補上相符章節，再從句子中選證據。練習題能找齊指定文字的數量從 26 題升到 84 題，共 90 題。','再查其他情境','操作、條件、比較各有 8 道驗證題，涵蓋跨頁、例外與拒答。至少 6 對輸入不同，且有進步、無退步才採用。','最後才看新題','12 道固定測試題各跑兩輪，最後再換 12 題終驗。作答與評分都能讀到相同的文件標題。'],
'上一輪只找到標題，句子卻被切斷。因此我們先嘗試保留整句，再把相關章節補回前五名。這些數字只看練習題原文，還沒計算模型能答對幾題。接著要用不同的問題測試。','報告第 46 頁、study/memory_v5/PLAN.md、stage100.json')
record('page',0,['新檢索找回兩個快捷鍵，也漏掉四題的依據','找回跨頁資料','G12 原本缺兩份文件。補入 D182、D189 後，Terra 能分清另存新檔和設定檔管理的快捷鍵。','漏掉必要語句','G10 要比較兩種 JSON 內容。新法找對章節，卻沒選進解碼值的說明，讓原本能答的題目變成拒答。','保留舊版','條件題退步兩題，比較題進步一題、退步兩題。兩類提案都被退回。操作類持平。'],
'我們遇到的問題有兩層。上一版把句子切成半截，這次雖然保留了整句，也可能整句選錯。G15 漏掉按下確認的結果，G18 遺失隱藏選項的條件，G22 缺了整頁文件。這些例子都來自驗證題。','報告第 47 頁、study/memory_v5/stage10.json、sources.json')
const results5=JSON.parse(await fs.readFile(path.join(engine,'study/memory_v5/summary.json'),'utf8')).results
await record('screen',0,['固定使用新檢索，五次測試都有 18 至 20 份有據','每個階段重測 10 道可答題，各答兩輪。縱軸為 20 份中有據的份數。','A 與 D 送出的內容相同。五個階段中，兩組的分數差距最多一份。'],
'綠線為無記憶的原檢索，橙線為學習組。兩條線重疊或只差一份，唯一改變得分的題目是 U08。上方藍線從一開始就用新檢索，完全沒用學習記憶。橫軸五個快照等距排列，並非等量練習。歷史 V4 在各點依序為十五、十五、十六、十四和十五份，完整四組比較見報告。','報告第 49 頁、study/memory_v5/summary.json、by_question.csv','v5')
record('page',0,['最後一批新題，固定新檢索拿到 20 / 20','原檢索缺了什麼？','Y08 要分別說明收合子樹和取消時間參照。原檢索缺少第二個快捷鍵，兩輪都拒答。','新檢索找回什麼？','D196 提供 Shift 加左箭頭，D189 提供 Ctrl＋Alt＋T。Y10 補回了關閉搜尋列和清除反白的操作結果。','學習組為何沒換？','驗證題出現退步，系統依事前規則保留原策略。最後有據 15 份，原版 16 份，固定 V4 為 12 份。'],
'先看 Y08。新版找回的兩個操作，前者只收合選中的子樹，後者移除所有時間參照。另一題 Y10 原版列出兩個操作，卻停在 Cancel。補回後半句，才明確知道兩者都會關閉搜尋列並清除反白。這些題目在兩輪都由拒答變成有據。','報告第 50 頁、study/memory_v5/evidence_check.csv、sources.json')
record('page',0,['如何分辨學到方法和偶然多答對一題？','先查實際輸入','原版與學習組共 144 對請求，內容全部相同。終驗只差 Y04 第一輪，評分對附加條件的要求有爭議。','再看反覆出現的差異','扣除有爭議的 Y04，固定新檢索仍有 18 / 18，原版和學習組皆為 14 / 18。原始成績維持不變。','下一步','對照遺失的必要條件，按問題選擇摘錄。用另一批未見題驗證，不重複調整這次終驗。'],
'這輪總共有一千兩百三十三次 Terra 呼叫，估算一點一七美元。我們保留有效果的新檢索當作候選方案，同時記下它在驗證組漏掉的四題。因為同款模型作答和評分，還要請組員用匿名表核讀。','報告第 51 頁、study/memory_v5/contrasts.csv、summary.json、review/A1125525.csv')
await record('screen',0,['V6 研究介面的七個文件夾','輸入 packet，前十筆都來自 Wireshark。打開粉色文件夾，第一筆是文件 438。','從左側進入檢索實驗，切換練習題數，核對哪些經驗改變了搜尋方式。'],
'這是 V6 實驗當時的畫面。現行產品改用探索問題。當時七個站點合計九百八十頁。不同顏色代表不同來源。輸入關鍵字後，來源旁的頁數會換成命中筆數。我們可以在文件夾內再用標題或編號找到原文。搜尋和檢索實驗都可以離線操作。','報告第 52 頁、review/v38/desktop-preview.png','review/v38/desktop-preview.png')
record('page',0,['V6 怎麼從成敗學會選方法？','一題實答三次','A 用原始摘錄，B 保留整句，C 再按標題補排。每題記錄三個成敗分數。','新題找九個近例','比對問題、文件與摘錄覆蓋情形。相似題的成敗權重較高，D 選出一種方法再請 Terra 作答。','哪些經驗有用？','100 道練習中，52 題全成功、10 題全失敗。餘下 38 題中，有 28 題僅 C 成功。'],
'上一版提案沒有通過驗證，所以我們改讓三種方法同場作答。可答題正確、有原文支持且引用合法才成功，資料不足則要正確拒答。系統只從練習學習，不讀測試答案。要取得這些經驗，我們花了三百份練習回答。','報告第 53 頁、study/memory_v6/checkpoints.json')
const results6=JSON.parse(await fs.readFile(path.join(engine,'study/memory_v6/summary.json'),'utf8')).results
await record('screen',0,['自動選擇組在第十題後少了四份有據回答','縱軸是 20 份可答題中有據的份數。橙線從 16 降到 12，與藍線重疊。','第 100 題時，D 對全部 12 道測試題都選 C。固定用整句的 B 也全程為 12。'],
'橫軸依序是零、十、二十五、五十和一百題，點與點等距。綠色原版始終十六份。第十題起，橙色自動組與藍色標題補排都是十二份。第五十題有兩題換成整句摘錄，分數仍然沒變。兩輪都看到同樣的兩題改善和四題退步。','報告第 54 頁、study/memory_v6/summary.json、routes.csv','v6')
await record('screen',0,['同一種選擇，救回捲軸題卻漏掉複製格式','R01 的原始摘錄停在螢幕條件。改選 C 後，補回清單高度，兩輪都有據。','R04 剛好相反。C 只保留 CSV 與 YAML，漏了純文字用定位字元分隔。兩輪都拒答。'],
'黃色欄是零題時的回答，紫色欄是練習一百題後的回答。先看下方第二行的缺句如何變成有，再點 D264 看完整句子。接著選 R04，檢查同一種檢索選擇的代價。','報告第 55 頁、review/v38/desktop-growth.png、study/memory_v6/sources.json','review/v38/desktop-growth.png')
record('page',0,['換一批題，固定用整句的結果最好','終驗有據份數','A 原版 16、B 整句 18、C 標題補排 16、D 自動選擇 16。各組都正確拒答四次。','為什麼打平？','D 在 S04 補齊首尾檔的限制，卻在 S10 漏掉系統需求頁。各贏一題、輸一題，兩輪都一樣。','符號也會影響分數','S02 的右方括號被誤判為殘缺引文。若改用原文辨識符號，各組都多兩份，排名不變。'],
'終驗只測第一百題的版本。十二題中十一題選標題補排，一題選整句。自動組雖然能依經驗改變檢索，沒有勝過固定強方法。右方括號是手冊寫的顯示符號。我們把格式誤判另外核算，原分照留。下一步要增加原版和整句法各自獨勝的練習。全輪一千三百四十五次呼叫，估計一點三八美元。這些都是同款 Terra 初判，組員要另外核讀引用。','報告第 56 至 57 頁、study/memory_v6/strategies.csv、summary.json')
await record('screen',0,['點開 D264，核對螢幕與清單高度','深黃色標出同一句裡的兩個條件。上方編號可切換其他候選片段。','系統只在當次摘錄找逐字相符的原文。詞彙重疊有助定位，語意仍由人判斷。'],
'這是 R01 練習一百題後的回答。點回答後面的 D264，就會跳到手冊中寫著 physical display 和 height of the packet list 的那句。按 Esc 回到原題，再切第二輪確認。引用編號正確與原文支持是兩件事。','報告第 58 頁、review/v38/desktop-highlight.png、code/reading.py','review/v38/desktop-highlight.png')
await record('screen',0,['R04 的兩次回答為何走向相反？','練習前能分清 Text、CSV 和 YAML。練習後的摘錄少了 Text 的分隔方式。','選 R04 後點黃色差異列，可核對 D398 的原文。手冊有這句，當時交給模型的摘錄卻沒有。'],
'我們切換的是同一輪、自動組 D 的兩份實答。這題原先三項都能回答，新的檢索只找齊兩項，模型選擇拒答。再看上方十二題的箭頭，這一輪共有兩題改善、四題退步、六題持平。這些變化不能證明模型本身學會了新知識。','報告第 55、58 頁、study/memory_v6/episodes.json、review/v38/desktop-decline.png','review/v38/desktop-decline.png')
await record('screen',0,['閱讀紀錄與下一個問題','使用者先讀 Wireshark 封包圖，再查 Zenmap 翻譯。檔案夾跟著換成 Nmap。','Terra 根據近期興趣和公開摘錄提問。回查時，語言與國家代碼這題找到的第一篇就是 D557。'],
'這是同一個瀏覽器的第二輪。原本的二十七題只能調整順序。現在系統會取近期的文件編號及主題，讓 Terra 選出一句有用的原文，再擬一個新問題。目的是讓人接著讀下去。沒有可驗證的新題時，檔案夾仍可翻閱精選題。','報告第 59 頁、demo/questions.mp4 第 45 秒、docs/changes/058-terra-explore.md','review/terra/interest.png')
await record('screen',0,['五篇候選文件與實際引用','送出新題後，檢索器列出前五名。模型引用了排第一的 D557。顏色對應這次排名。','桌機兩輪與手機模擬一輪共得到 12 個通過查核的候選，前端分別選入 3、2、3 題。'],
'先看文件編號，再看引用標記。一篇資料排名很高，仍要打開原句才知道能支持哪個主張。三輪合計八次收錄，跨裝置可能重複。這組操作顯示推薦會變，無法證明回答正確率提高。判斷學習成效時，仍要回到固定對照與新題。','報告第 60 頁、demo/questions.mp4 第 55 秒、review/terra/verify.mjs','review/terra/ranking.png')
await fs.writeFile(path.resolve('../out/講稿.md'),'# 逐頁講稿與預計時間\n\n'+transcript.join('\n'))
const draft=path.resolve('candidate.pptx')
await (await PresentationFile.exportPptx(p)).save(draft)
const {execFileSync}=await import('node:child_process')
execFileSync(process.env.RUNTIME_PYTHON,[path.join(engine,'study/production/curve_workbook.py'),draft])
const result=await finalizePresentation({workspaceDir:root,candidatePath:draft,finalPath:path.resolve('../out/A1125525.pptx'),pythonExecutable:process.env.RUNTIME_PYTHON,integrityValidatorPath:dir+'inspect_presentation_package_integrity.py',layoutValidatorPath:dir+'inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry'],fontPolicy:policy,verifyArtifactToolImport:true,receiptPath:path.resolve('validation.json')})
console.log('done')
