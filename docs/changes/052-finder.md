# 資安文件 AI 搜尋

[作業說明](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§1–4、6–8，[課堂教材](https://elearningv4.nuk.edu.tw/mod/resource/view.php?id=127256) 第 12–24、29–35 頁。固定期中 980 頁索引。操作例使用 Wireshark D259 和 D154，查文件測試使用 D438。

## 決定

使用者要先知道能問什麼、為什麼可信。研究用的流程圖、版本比較、整份目錄和參數選擇都搶在問題之前。現在從首頁直接提問，保留指定的關鍵字模式。查原文留在同一題。只在使用者想回饋或檢查依據時展開細節。研究數據保留於專案，不在產品上並列版本。

- code/app.py、code/study/web.py、code/lab_views.py 控制主入口和路由。舊比較網址導回首頁。問答使用一般或比較技能，按題意自動選擇。沒有金鑰時只查來源或顯示明標為已存的正式 A01、A04 實答，避免冒充新生成。無匹配時不呼叫模型。
- code/templates/base.html、finder.html、feedback.html、code/static/finder.js 和 finder.css 負責單一搜尋框、回饋、鍵盤送出、切換時保留文字與手機排列。沿用 code/static/icon.svg 與 reading.js、reading.css。首頁紙張為 finder.css 繪製，無外部圖片。回答原文片段需由讀者核對語意。
- code/paired/test_paired.py 隔離歷史比較測試，產品不載入該頁。正式實驗、評分和封存記憶不變。

## 本機驗證

review/final-ui/test.cjs 使用 Chromium 1440、900、390 與 WebKit 320，從原產品開啟已存回答、點引用、返回、切換找文件及開啟排名結果。檢查無水平溢出、無舊實驗入口，另在離線模式檢查空結果。code/test_final.py、study.test_protocol 及 paired.test_paired 合計 16 項。沒有計時使用者測試。

review/final-ui/capture/record.cjs 從首頁送出新問題，Terra 約四秒返回 Clear 與 Apply 差別。D259 對應原句，關閉後問題不變。capture/AI-search.webm 是原錄影，AI-search.json 是操作時間，專案根目錄 output/final-project/ai-search/AI-search.mp4 是給使用者檢視的單一流程。真實瀏覽器錄影只加游標與點擊圈，無剪接。桌機、手機及平板 PNG 供內部核對，均未放入網站或認定為使用者驗收。

review/final-ui/live.cjs 和 mobile.log 記錄獨立瀏覽器實測。評分與回饋來自自動測試，沒有取代組員複核。提問比較兩個控制項後，核准「區分欄位與已套用狀態」的方法。重新載入，再比較兩個工具列，D154、D259 出現在回答中，技術欄核對同一條提醒，見 mobile-reuse.png。觸發靠比較線索，可能把僅適用於按鈕的提醒帶到工具列，尚無證據證明第二題因此更正確。記憶限同一瀏覽器工作階段。三次答題與一次整理回饋均由 gpt-6.1-terra 完成，依專案帳本估計 US$0.006880，累計 US$10.38822376。未修改 1Password、正式實驗或繳交封裝。
