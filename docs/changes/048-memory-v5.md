# 048　完整證據與多樣化驗證

對照[期末作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§4.2、4.3、6–7、10 及[教材](https://elearningv4.nuk.edu.tw/mod/resource/view.php?id=127256)第 12–24、29–35 頁。這是研究延伸，保留網站、正式八題、兩個技能和 [V4 實驗](047-memory-curve.md)。

## 問題與方法

Z09 失去例子，Z10 失去句尾，兩道驗證題未能攔下這次退步。V5 以 [事前計畫](../../study/memory_v5/PLAN.md) 鎖定 148 道問題和判準。code/memory_v5 的 bank.py 核對原文與分割，retrieval.py 選整句、保留後文及補入標題相符章節。protocol.py 讓評分與作答看到相同的標題和摘錄。trial.py 將 G 組分成三類各八題，依真實新舊配對決定是否採用。report.py、audit.py、test_v5.py、study/production/v5_evidence.py 分開處理計分、回放、七項檢查和事後診斷。既有 V4 共用函式維持原狀。

## 證據與限制

- 90 道可答練習題，完整定位 26、43、84 題。G12 找回 D182、D189。G10、G15 遺失語句，G18、G22 遺失條件或整頁，兩類被退回。所有提示都沒晉級。
- 同批 Y 終驗 20 份可答回答，A 原版有據 16、B 固定 V4 有據 12、C 固定新法有據 20、D 學習組有據 15。Y08、Y10 各兩輪支持固定新法有改善。A 與 D 的 144 對輸入相同。不能主張穩定學習。U08、Y04 待人評。詳見[歷程及敏感度分析](../../study/DEVLOG.md) V35。
- 報告第 46–51 頁、簡報第 17、45–49 張。study/production/deck.mjs、curve_workbook.py 同步曲線資料、講稿及備忘稿。核對原始回應與匿名表、逐題對照和費用。在解壓根目錄執行 zsh study/production/check.sh，末行應為 MEMORY_V5_CURVE_AUDITED。核讀及操作方式見 [V5](../../study/memory_v5/README.md)。仍需組員核讀、分工及試講。
