# 044　V3 跨題歸納和 72 次 GPT 配對實測

參照[課程作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§4.2、4.3、6–7、10、[完整教材](https://elearningv4.nuk.edu.tw/mod/resource/view.php?id=127256)第 12–24、29–35 頁及 [043 設計來源](043-memory-v3.md)。沿用[事前計畫](../../study/memory_v3/PLAN.md)、[題目與參考](../../study/memory_v3/cases.tsv)、[計分規則](../../study/SCORING.md)。V30 尚無新回答，V31 新增同一份鎖定設計的實測資料。

- 原核讀程式過早讀取進行中的回應。code/memory_v3/approve.py 先檢查彙整及回應是否齊全，test_v3.py 加入兩種未完成狀態。策略、題目及方法仍由 [locked.json](../../study/memory_v3/locked.json) 驗證。
- [來源](../../study/memory_v3/episodes.json)中九筆用於三次提案。核准後[凍結](../../study/memory_v3/frozen.json)，題目、證據、技能、模型相同。詳見 [T01 至 T12 逐題來源](../../study/memory_v3/evidence.json)。新增 paired_review.py 核對同題同輪只差提醒，輸出[逐答表](../../study/memory_v3/pairs.csv)和[兩兩比較](../../study/memory_v3/pairs.json)。check.sh 會從原始回應重建結果及[盲評表](../../study/memory_v3/review/A1125525.csv)，缺檔不通過。
- [三組實測](../../study/memory_v3/summary.json)均 24/24 正確、20/20 有據。混合組實際重用 14 次，多 370 輸入 tokens，兩項評分皆 14 平。相同輸入的另外 10 對仍有三對文字不同。關鍵字與混合含正確棄選分別為 8/12 與 7/12。T02 技能限制錯過正確策略。條件策略未取用，無法評估效果。不可將這批成績歸因於記憶提升或套用到正式八題。
- 報告第 31–34 頁、簡報第 17、30–33 張與備忘稿、組員確認單已同步。75 次用量與成本、錯誤與修復、研究限制和下一步詳見 [V31](../../study/DEVLOG.md)。尚待人工判讀與現場演練。
