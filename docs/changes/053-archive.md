# 彩色檔案館與查詢回饋

[課程作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§4.2–4.3、6–7，[課堂教材](https://elearningv4.nuk.edu.tw/mod/resource/view.php?id=127256) 第 12–24、29–35 頁。沿用期中 980 頁索引與正式兩技能，沿用同一套模型和問答流程。

## 決定及限制

僅顯示等待文字，讀者無法知道系統查到哪些文件。維持一個搜尋框與兩種用途，以可翻閱的紙張連結已收錄的 Wireshark 手冊。封面與文件索引由 code/templates/catalog.html、code/static/archive.css 實作，首頁 D053、154、175、254、259、264、269、280、285、384、448 是選讀清單，並非查詢排名。標籤取自 data/index-v8.1.json.gz，每個檔案直接連上原文。沿用 code/static/icon.svg。紙張及底紋以 CSS 繪製，無下載圖片。版面取用 code/templates/base.html、finder.html 與 code/static/finder.css。

code/static/finder.js 先呼叫既有 inspect 取得真實文件，再沿用 ask 並讀取已保存回答。這多一次本機檢索和回讀，沒有額外的生成請求。兩次檢索都使用相同問題與固定索引。畫面列出候選，不把每篇當成引用。確認收到答案後依實際 cited IDs 收合，回答中對應的標籤沿用文件顏色。等待動畫不代表逐一閱讀進度。沒有命中時結束，不送出付費請求。關鍵字走原有 GET，排名結果依序進場。原文沿用 reading.js、reading.css 的逐字定位。

## 測試及修正

1. 首次試錄 POST 路徑錯誤。action 按鈕蓋過 form.action 屬性，改讀表單的網址屬性。鍵盤查無結果與錄影確認送到 /ask/learn。
2. 瀏覽器跨頁轉場在短時間跳轉時發生 Transition was skipped。原生送出進入導覽後也讓等待畫面的互動測試被阻塞。改用 fetch 取得同一 POST 與讀取回應，只在收到回應才收紙，成功後導向原讀取網址。保留失敗狀態，禁止自動重送。
3. 歷史比較測試的獨立 Flask 沒有註冊館藏數量函式。將數字移入搜尋模板專用區塊。重跑 test_final、study.test_protocol、paired.test_paired 共 16 項通過。舊研究介面維持不對外展示。
4. review/archive-ui/test.cjs 檢查 1440、900、390 寬 Chromium 與 320 寬 WebKit。edges.cjs 驗證空白、未命中、連按、鍵盤、觸控、低動態及 D053、D259、D448。桌機及手機錄影都在 5106 的原站輸入相同的 Clear / Apply 問題，候選 D403、259、428、300、433 依序吻合回讀，實際引用 D259。收費僅計生成，含中斷的試錄共三次，專案帳本估計 US$0.005214。本輪驗證呈現及操作，沒有重新估計正確率。

## 保留證據

review/archive-ui/ 下各尺寸 PNG 與 capture/ 下的查詢畫面、兩段完整 WebM、時間 JSON、record.cjs 是本機測試證據。工作區 output/final-project/archive/library.mp4 與 library-mobile.mp4 是轉碼後的使用者預覽，均未進入網站或繳交包。錄影使用 Playwright 瀏覽器視窗與指標標記，手機為觸控尺寸模擬，未測實機。兩段中斷試錄與對應的時間 JSON 已清理，工作區可用空間增加 4,698,112 bytes，淨值受其他寫入影響。保留完整證據供使用者檢視，尚未由使用者驗收。
