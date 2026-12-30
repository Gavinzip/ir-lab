# 060　從本題回答追到下一題的記憶

[組員入口](../../README.md) · [錄影時間軸](../../demo/README.md) · [現行報告](../../study/report/A1125525.md) · [操作卡](../../study/presentation/DEMO.md)

依 [FinalProject 第 5–9 節](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) 核對兩個技能、記憶、兩例引用測試和包含現場操作的 15–20 分鐘報告。指定論文與方法的對應見 [PLAN](../../study/PLAN.md) 以及主報告第 5 頁。

## 1　Reviewer 確認需要補足的證據

原本從回答看不出哪一個技能被選到、記憶是作答前讀取還是評分後新增。首頁推薦也可能讓人誤認已改善回答品質。原簡報把各批實驗與現場報告放在一起，切換問題要找很多頁。先固定同一個期中索引、兩個技能、Astra 八題與三組原始計數，以能否從一次實際操作回查結論為驗證標準。

## 2　Design 排定說明順序

先看答案與引用，再展開技能、觸發詞和提醒。從 A01 追蹤 L1 到 H03，才開同題無記憶的 M2。比較題命中同一線索，提醒可能不適用。推薦另由使用者主動觸發，沒有合格候選時仍可讀 27 題精選，避免把精選題誤認為即時生成。

## 3　Builder 修改與遇到的問題

- [原站問答](../../code/study/web.py) 從正式紀錄讀出對照，將使用者自己的練習留在獨立狀態。[回答依據](../../code/templates/trace.html) 區分未取用、已取用與回饋後寫入。起初沿用 trail 類名，會觸發閱讀元件的腳本。改成 strategy-path 後重測開關、Esc 和行動寬度。
- [首頁](../../code/static/catalog.js) 將付費產題改為按鈕。搜尋與回首頁不再發出產題請求。真實提問、產生建議及明確請求推薦才會使用額度。
- 一般題 A04 可回查 D354。A01 前五篇中 D403 排首位，答案引用第二名 D259。離線測試讓使用者看到 D285 接受與 D999 拒絕，原合成測試 D005 仍保留。
- [主報告](../../study/report/A1125525.pdf) 縮成 12 頁。原 60 頁保留為[歷史附錄](../../study/report/appendix/A1125525.pdf)。[簡報](../../study/presentation/A1125525.pptx) 由 58 頁改成主講 12 頁與備用 3 頁。第一次轉檔中文字形缺失，指定可用中文字型後重轉並檢查全套。Canva 重新匯入並讀回 15 頁、講者備註與表格，透過公開唯讀網址逐頁翻閱。原始實驗未重跑。

## 4　Auditor 核對結果與限制

- Chromium 1360×850 和 WebKit 390×844 從首頁操作。packet diagram 列十筆，無匹配字串列零筆。兩種尺寸均可回查原文、回到 H03、切到 A04 及驗證引文，沒有頁面例外或 POST。可用 Node.js 與已安裝 Chromium、WebKit 的 Playwright 執行 `node review/defense/test.cjs`，預設連接本機 5098，設定 CAPTURE_DIR 才存新截圖。另跑離線重算至 MEMORY_V6_CURVE_AUDITED、推薦排序與歷史候選驗證。
- 獨立的 Terra 練習從空白開始。比較 Clear 和 Apply，送評分與短評、確認 ADD，重新載入後再比較兩種統計報表並取用 L1。三次模型呼叫新增約 US$0.0044。錄製腳本沒有掛上請求事件，不能把空白請求欄當成零呼叫。改以用量帳本、重讀狀態及[實拍](../../review/defense/live-reuse.png)交叉核對，未發佈瀏覽器資料與本機帳本。
- 正式 H03 的兩組答案相同，使用記憶多 25 個輸入 token。M1、M2、M3 正確各 6/8，M2、M3 有據各 4/6。這是 AI 初判。正式 24 答待人工核讀，組員貢獻與個人心得亦待確認。
- 全程影片依逐頁講稿配合 macOS 中文合成語音。網站段落是實際連續操作，其他段落使用簡報輸出畫面。15:49 符合時間範圍，真人語速與模型等待時間仍需全組另測。

## 素材與版本

[截圖目錄](../../review/defense/) 來自本次原站。desktop-home、desktop-answer、desktop-memory、desktop-quote 分別用在第 15、3、9、11 頁，cover 是首頁資料夾的封面裁切。desktop-checks、mobile-memory 和 live-reuse 供核對。網站本身未新增外部圖片。原始錄影留於本機 review/defense/demonstration.webm。交接只放[操作片與完整演練](../../demo/)，避免混用舊版流程。上版影片與簡報可從[上次交接版本](https://github.com/Gavinzip/ir-lab/tree/d5e2b34dac4166b960568db95c9534728e9ea177)查找。
