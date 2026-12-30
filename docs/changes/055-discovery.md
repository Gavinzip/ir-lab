# 探索問題與前五篇引用核對

沿用 [054](054-cover.md) 的首頁、[期末作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§4.2–4.3 與[課堂教材](https://elearningv4.nuk.edu.tw/mod/resource/view.php?id=127256) 第 12–24 頁。本次範圍是提問到原文的連續操作。以 code/study/evidence.py 的 retrieve 為準，使用固定 980 頁、TF-IDF 餘弦相似度、最多五篇、v1 摘錄與 gpt-6.1-terra。未變更技能、記憶、評分或實驗資料。

## 問題與處理

原本右側翻閱 11 篇手冊，無法從封面直接試問。搜尋後文件疊在一起並跳頁，回答上的三色造型也無法解釋證據來源。現在按封面或帶入問題只填字，可自行修改。四題以用途分類，操作說明是例題類別，正式技能仍有一般問答和比較分析。已儲存的回答另列，使用者能區分範例與新請求。

- code/templates/catalog.html、portfolio.html、code/static/catalog.js、cover.css 沿用專案原創 SVG 紙夾，改成探索問題。按鈕、左右鍵與觸控滑動均能換題。找文件模式帶入關鍵字。未下載外部圖像。
- code/templates/base.html、finder.html、ranking.html 和 code/static/ranking.css、archive.css 共用一份排名表。載入時顯示候選，回答後標明已引用或未引用，逐列保留原文連結。分數以四位小數呈現，代表用詞相近程度。引文是否真的支持主張仍需人工閱讀。
- code/static/finder.js 先 inspect，再 ask，伺服器儲存結果後由 303 轉往 GET 讀回。保留同頁輸入框，根據排名表實際位置差移動，答案與引用一起展開。支援減少動態效果。初錄發現引用標記晚於正文、頂列輕微偏移及長問題換行，已同步時序、固定頂列並增加窄版文字高度。錄影後另校正找文件模式的無障礙標籤，重測四種寬度。

## 同一查詢交叉核對

桌機 1440×900 的 Clear / Apply 題，候選依序 D403 0.2281、D259 0.2264、D428 0.1738、D300 0.1724、D433 0.1634。只有第 2 名 D259 被引用。手機 390×844 觸控模擬的 Packet Diagram / Packet Bytes 題，第 1 名 D280 0.3780 和第 2 名 D274 0.2528 被引用。初錄與最終錄影的同題名次及原始分數相同。每次提問也逐列核對查詢中與回答後的完整精度分數、ID、內文引用去重及點開原文後的返回狀態。

第一次手機實測比較兩個工具列，雖有五篇候選，模型判定證據不足。錄影顯示引用 0 篇，原驗收腳本等候已引用列而逾時。補上零引用檢查，保留該次原始記錄。另選兩篇各自說明視窗用途的題目錄製多引用流程。未修改任何模型答案。這些展示例題不能當成整體準確率的估計。

review/discovery/check.cjs 在 1440、900、390、320 寬 Chromium 減少動態模式檢查四道例題、鍵盤編輯、兩類已存實答、已引用與未引用原文、查文件十筆、無結果只做 inspect、橫向溢位。test_final、study.test_protocol、paired.test_paired 共 16 項通過。五次真實問答依本機使用帳紀錄合計 US$0.009567。

## 檔案與限制

review/discovery/capture/record.cjs 以瀏覽器操作正常 Flask 入口，僅錄製時加指標與點擊圈。目錄內同名 JSON 是請求和結果的時間記錄，WebM 為原始操作證據。explore 與 questions-mobile 是修正前的實測，explore-mobile 是零引用案例，三者僅供內部複核。discovery、discovery-mobile 是最終操作。專案根目錄 output/final-project/discovery/ 中的兩支同名 MP4 為 H.264 轉檔，無剪接或加速。未置於網站靜態素材。兩段均已解碼核對，25 fps 錄影無法證明真機更新率。尚待使用者確認視覺與手感。
