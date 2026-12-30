# V38　原文定位、同題實答及搜尋紀錄

[課程作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§4.2、4.3、6–7、10 和[教材](https://elearningv4.nuk.edu.tw/mod/resource/view.php?id=127256)第 12–24、29–35 頁。沿用 [V37](050-library.md) 的介面及 V6 封存結果。此批次只改閱讀與查核方法。

## 為什麼要分開看三件事

- 先前引用只展開文件或一段摘要。code/reading.py 將摘錄按省略號與句界拆開，回查同一 URL 與編號的索引頁。對逐字可定位的候選按與主張重疊的英文字詞加權排序，去除重疊區間，最多六處。讀者仍要判讀語意。無可定位區段時保留全文與說明，避免錯指相近句。參考條件則以事前指定的文件與字串另行定位。
- 比較前後原本要來回切換階段。code/templates/growth.html 用自動組 D 同題同輪，將零題和 10、25、50 或 100 題並列。從 study/memory_v6/episodes.json 取答案，用 evidence 對照 sources.json 並驗摘要。challenges.txt 提供事前指定字句。只有固定測試具備五階段實答，不把終驗、自訂查詢混進去。
- 首頁預覽沿用 code/atlas.py 的同一筆搜尋。code/app.py、reader.html、reading.js 和 reading.css 讓使用者查看實際查詢結果、排序、技能、記憶、生成與引用狀態。複用既有表單與本機紀錄。展開步驟屬於結果檢視，並非模型內部推理或逐秒進度。無腳本時可展開摘要和開啟直接定位的原文。

## 核對結果

1. 首頁 packet 仍是十筆 Wireshark，第一筆 D438。從文件夾和搜尋結果都能定位原句。問答選 Compare 與 M3，命中比較技能及 L1，生成和引用檢查跳過。無結果另測。
2. R01 第一輪零題缺完整條件，百題後 D264 同句提到螢幕與清單高度。R04 第一輪相反，D398 的 as tab-separated text 後來缺失。題組整體仍有退步。未改評分或模型。
3. Chromium 1440、910、390 與 WebKit 1280、320 通過導覽、鍵盤、觸控、定位、切題切輪、返回及未命中。另查無腳本連結與短視窗。全量核對 96 組、跨頁去重 63 個引用網址、6 個無效請求。原專案離線重播含 81 項測試通過。這些測試驗功能和文字定位，不證明閱讀速度提升或回答都有據。
4. 報告第 52、58 頁，簡報第 2、4、50、53、55、56 張及逐頁講稿同步。實機與本人視覺確認、原引用的組員語意複核待辦。本輪沒有付費問答、評分或新記憶寫入。

## 素材

網站沿用 V37 圖示。新增色帶與高亮由程式繪製，沒有外部圖檔、字型或候選圖。review/v38/desktop-search.png、desktop-path.png、desktop-preview.png、desktop-growth.png、desktop-highlight.png、desktop-decline.png 依序是上述六張簡報使用的本機實拍。mobile-growth.png 及 mobile-highlight.png 隨附供窄版查核。其餘首屏、失敗時狀態及各尺寸操作留在本機 review/v38，均不進公開靜態目錄。歷史版原件保留。
