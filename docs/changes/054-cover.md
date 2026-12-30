# 搜尋首頁與手冊封面

延續 [053](053-archive.md) 的期中 980 頁索引，對應[作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§4.2–4.3 與[教材](https://elearningv4.nuk.edu.tw/mod/resource/view.php?id=127256)第 12–24 頁。範圍為輸入、首頁選讀與進入查詢的銜接。保留兩技能、模型、檢索、結果和原文頁。

## 發現與設計決定

重現 How do Clear and Apply differ? 每字 55 ms。聚焦與輸入最多每 340 ms 將 11 份檔案向上移動，單次動畫 480 ms 外加延遲。重疊時觀察到 24 個紙張動畫，第一份位置變動約 16.8 px。code/static/finder.js 移除波浪與重複的狀態文字寫入，按送出後才把左方輸入框移到查詢位置。保留輸入法組字事件，手冊翻頁鍵限定在手冊範圍。

code/templates/base.html、finder.html、catalog.html 與 code/static/archive.css、cover.css 用左右分欄，窄版先搜尋再閱讀。code/templates/portfolio.html 是專案手繪 SVG 紙夾、印刷曲線與圖章，圖案僅作裝飾。code/static/catalog.js 控制 11 篇目錄、圖案與連結，點開後讀本機索引。章節短名沿用 D053、154、175、254、259、264、269、280、285、384、448。既有 icon.svg 保留。未下載外部圖檔。

## 驗證與界線

review/cover/typing.cjs 驗證 1440、390、320 寬度正常動態下輸入英文、游標、刪字、換行及中文文字，量測六個元素的位置及尺寸，最大位移 0 px。所有章節連結已逐一檢查，實開首、中、末，返回後草稿不變。快速翻頁時若切到減少動態，舊曲線動畫尚在執行，已改為取消整個紙頁子樹動畫並重測。無命中只查本機。16 項程式測試通過。四尺寸回歸涵蓋兩種範例、鍵盤切換、文件排名、來源及退出。

桌機真實提問記錄在 review/cover/capture/index.json。先閱讀 D175 再提交，實際五篇候選與結果相符，D259 引用可回查。首次錄影發現首頁範例仍在等待畫面，已限定封面樣式作用範圍、加入退場斷言並重錄。兩次 Terra 合計估算 US$0.003479。手機以觸控視窗驗證首頁及手冊，未測實機。完整錄影與腳本留於 review/cover/capture，工作區 output/final-project/cover/index.mp4、cover-mobile.mp4 供檢視。尚待使用者確認。

重跑 review/archive-ui/test.cjs 時舊腳本使用固定輸出檔名，覆寫上輪桌機與手機各四張、小螢幕三張內部測試 PNG。新截圖已核對雜湊並移到 review/cover/flows。找不到原 PNG 的可還原副本，上一輪兩段 WebM、時間紀錄、MP4 和其餘證據仍在。測試改為獨立目錄與排他寫入，剩餘測試輸出在 review/cover/checks。沒有更新繳交包。
