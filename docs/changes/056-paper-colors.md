# 五篇文件的配色與引用核對

延續 [055](055-discovery.md)，依使用者指定的「五篇文件的五種顏色」調整顯示。[作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§4.2–4.3 與[教材](https://elearningv4.nuk.edu.tw/mod/resource/view.php?id=127256) 第 12–24 頁為問答與來源核對背景，配色由專案自行設計。仍使用 980 頁固定語料、TF-IDF、前五篇、v1 摘錄、gpt-6.1-terra。未調整模型、技能、記憶或評分。

先前僅引用列呈紫色，讀取原文時標頭固定紫色、選取句固定黃色。這讓跨文件核對時難以追蹤。code/static/archive.css 的既有五色依本次順位分配為紫、橘、黃、薄荷綠、藍。code/templates/finder.html、ranking.html、reader.html 依候選中的文件 ID 回查位置。回答先引用第 2 名、重複引用或略過某篇，均不重新配色。code/static/ranking.css 利用同一色票處理等待動畫、編號、分數條、引用、索引標題與片段。保留勾號與文字表示引用，色彩不代表可信度、分類或引用是否正確。

code/static/reading.js 隨當前連結設定或清除閱讀器色號。code/templates/document.html 用 1 到 5 的有效色號支援原文獨立頁。首次用 Python 的 int 作為模板參數導致 HTTP 500，改為 Jinja 的整數過濾器並檢查範圍。已驗證無色號、超界、另開與對話框。外部原網站維持原樣。

## 同題實測

- 桌機 Clear / Apply 的五篇仍依序為 D403、D259、D428、D300、D433。D259 得分仍是 0.2264，兩次引用皆為橘色。從正文進入 D259 並切換段落，從排名另開其他四篇。五次原文核對均與搜尋中的文件色一致。
- 390 × 844 觸控模擬的 Packet Diagram / Packet Bytes 題，前兩名 D280、D274 仍為 0.3780、0.2528，引用分別呈紫、橘。兩段影片均以真實 inspect、ask 和伺服器讀回完成，驗證五筆數字與顏色未改變。
- review/papers/check.cjs 與 colors.cjs 以已存回答測試 1440、900、390、320 四種寬度，檢查五篇、逐一切換片段、返回、前進、重載、另開、已引用與未引用色值。review/discovery/check.cjs 的四組回歸和 16 項 Python 測試通過。未量測真機更新率，未聲稱改善答案品質，待使用者確認手感。
- review/papers/capture/record.cjs 加上滑鼠指標或觸控圈。首次桌機腳本在第二次開啟原文時漏傳 ID，瀏覽器正確呈紫色但比對失敗。修正腳本後完整重錄。papers.webm、papers.json 保留這次付費請求的查核依據。含重錄共三次請求，依本機使用紀錄合計 US$0.005573。
- review/papers/capture/ 下 five-papers、five-papers-mobile 的 WebM 與 JSON 是兩次完整操作來源。專案根目錄 output/final-project/papers/ 下對應 MP4 為交付預覽。兩支 25 fps、無加速，已完整解碼、抽幀檢視。測試與來源均保留在網站靜態資源以外，無新增網站圖檔。
