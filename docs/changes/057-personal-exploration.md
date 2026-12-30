# 個人化探索與七種封面

沿用 [056 的五色證據](056-paper-colors.md)、[期末作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§4.2–4.3 和[教材](https://elearningv4.nuk.edu.tw/mod/resource/view.php?id=127256) 第 12–24 頁的問答、檢索及記憶背景。探索推薦為本次使用者要求的延伸功能。未變動正式兩技能、回饋審核、凍結實驗、索引、API 提示詞或 GPT 權重。

## 發現與修正

首頁原先的四道題和封面書名都固定為 Wireshark。模板改用 code/static/questions.js 的 27 題，題庫包含中文標題、英文問題、文件模式關鍵字和參考頁。先對照索引標題與本文，再由 review/interests/check_bank.py 分別跑問答與關鍵字檢索。初稿中部分問題太廣，例如 Kali 文件概述未能取回 D007。補上 WSL、ARM 等館藏關鍵詞後重測。現在 27 題的參考頁全在各題前五篇，且各題的關鍵字前五篇至少一篇屬於指定來源。逐題編號及兩種排序保存在 review/interests/anchors.json。這項檢查並未核准每題的 AI 回答。

## 推薦過程與邊界

1. code/static/finder.js、reading.js 通知成功取得實答及明確開啟的索引原文。code/templates/finder.html、ranking.html 提供文件網址供辨識站別。code/static/catalog.js 在確認主動提交並命中時記錄搜尋。打字、翻頁、帶入、無命中、重載、瀏覽器前進與返回都不另算。直接閱讀代表點開內建原文對話框，無法推斷是否確實讀完。
2. code/static/interests.js 以 27 題的英文問題及關鍵詞建立 TF-IDF 向量，查詢和標題投影到同一詞彙表。每筆權重為 0.62 的活動間距次方，閱讀再乘 0.85。同來源加 0.68，另加 1.1 倍餘弦相似度，乘權重後累加。參數是設計選擇，尚未用使用者滿意度調整。即時排序不使用 GPT。只有實際送出 AI 問題才會走原本的付費問答流程。
3. 初訪每個來源一題。有記錄時各來源先取一題，最高分來源最多再選一題插在第三位。已提交的題庫原題和對應關鍵詞經大小寫、標點正規化後排除，語意相近的改寫仍可能顯示。某來源選完後其他來源接續。七個來源都問完時可以清除後再探索。一次獨立測試發現只出現 Zenmap 的兩題離開檢索結果便缺來源。改以題庫精確對應優先，再看產品名稱與檢索來源。錄影後完成此調整，畫面與錄製案例結果不變。review/interests/order.mjs 核對來源、反向順序、同站不同主題、保留七站與去重。
4. 同一瀏覽器同源的 localStorage 鍵 ir:interests:v1 只留最近 30 筆活動的類型、來源、題庫詞彙及匹配的題目名稱，不保存原始全文或 URL。這些主題線索仍可能透露興趣，同裝置共用瀏覽器者可能看見。探索記憶可獨立清除，分頁同步。瀏覽器禁止本機儲存時僅提供館藏精選並說明原因。這不清除瀏覽器瀏覽歷程、既有 Flask 實答、回饋與策略記憶。切換瀏覽器或主機位址不會跨裝置同步。

## 素材與操作

code/templates/base.html 載入同源模組。code/templates/catalog.html、portfolio.html、prints.html 及 code/static/cover.css 保留原紙張與橘色夾套，新增原創向量版畫。Wireshark 波形、Kali Linux 山稜、Nmap 軌道、mitmproxy 交織線、Frida 螺旋、Metasploit 立方體、GTFOBins 括號與條碼，印章呼應主色。七種構圖在同一紙窗內裁切。沒有新增下載或 AI 點陣素材。保留鍵盤、手勢、減少動態、先帶入再送出。既有五篇識別色仍只用於當次文件。

- 桌機 1440 × 900 從空記錄翻閱七站，搜尋 Kali Docs WSL 後推薦 Kali 文件。搜尋 Zenmap translations 並讀 D557 後第一題改為 Nmap 的語言設定。搜尋 packet diagram 並讀 D280 後推薦 Wireshark 的兩個視窗。送出推薦題，Terra 引用 D280 和 D274，回首頁改推 Clear 與 Apply。6 筆活動為 Wireshark 3、Nmap 2、Kali 1，清除後回到 7 題。單次 GPT US$0.002107，推薦無額外模型請求。
- 390 × 844 觸控模擬從 mitmproxy 介面切換到 Wireshark 狀態列，兩者各兩次活動，近期的狀態列優先。無模型請求。
- review/interests/check.cjs 在 1440、1024、390、320 寬度跑完整流程。limit.cjs 在真實網站輸入 31 次，最早一筆退出，餘下兩站各 15 筆，另一頁清除後同步。曾在模組載入前過早讀取空白計數，調整等待使用者可見題目呈現後連跑兩次通過。原有 16 項 Python 測試與 review/papers/check.cjs 五色核對通過。上述只能支持順序隨興趣改變，無法推論回答準確率提升。
- review/interests/capture/record.cjs 是瀏覽器操作腳本，目錄中的 interests 與 interests-mobile 的 JSON、WebM 為實際操作記錄及原始錄影。專案根目錄 output/final-project/interests/ 下兩支 MP4 是 H.264 預覽，僅加指標或觸控圈，未加速。影片已解碼與抽幀。錄影、參考證據和腳本均在網站公開素材之外。手機為 Chromium 觸控模擬，未在實機檢查，待使用者驗收。
