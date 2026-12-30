# 045　完整證據與多條件問題的記憶測試

依[期末作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§4.2、4.3、6–7、10 及[教材](https://elearningv4.nuk.edu.tw/mod/resource/view.php?id=127256)第 12–24、29–35 頁。上一批的[實驗](044-memory-results.md)顯示無記憶組已滿分，難以觀察增益。這次改變問題要求的條件數及跨頁判斷，不改原版服務、正式八題、已鎖定的 V3 記憶、兩個技能、權重或模型。

- [題目和來源](../../study/memory_hard/cases.tsv)及[原文定位](../../study/memory_hard/coverage.csv)保留快照內的手冊網址和字元位置。C01 用 D359，C02 用 D354，C03 用 D384、D389，C04 用 D453，C05 用 D073，C06 用 D438、D443、D384，C07 用 D369，C08 用 D428、D274，C09 用 D269、D203，C11 用 D325、D369。C10、C12 的 D073 與 D428 只支持一般說明或範例。
- code/memory_v3/hard.py 讀取凍結策略，核對七份題庫、參考和原始檢索，鎖定 72 個位置。hard_review.py 核算逐對結果，重用原 V3 的選取與評分函數。test_hard.py 加入五個離線檢查，study/production/check.sh 在完整解壓版本中逐項重算。方法、限制、當初缺句後如何修改問法等見[計畫](../../study/memory_hard/PLAN.md)及[實驗歷程](../../study/DEVLOG.md)。
- [隱去實驗組別的評閱表](../../study/memory_hard/review/A1125525.csv)與[揭盲後逐答追溯](../../study/memory_hard/pairs.csv)分開。沒有人工填答，所有成績均為 AI 初判。只比較本批同題同輪，其他題庫作背景資料。

## 同題同輪的得失

[組別成績](../../study/memory_hard/summary.json)與[兩兩比較](../../study/memory_hard/pairs.json)顯示三組各 24/24 正確、20/20 有據。混合組相對對照的 22 個變更輸入，正確全平，當中可答的 20 對有據全平。兩法直接比較，僅四對提示不同。C08 和 C10 混合取用不符合預標，C09 關鍵字漏選。原文支持與逐句標記分列，新增 citation_placement.py 及[事後診斷](../../study/memory_hard/placement.csv)。以回答為單位逐句有標記的數量為 16、19、18。這是探索性觀察，無法宣稱記憶造成改善。

報告第 35–37 頁、簡報第 17、34–36 張、操作卡、講稿及核對清單已同步。實驗計費估算新增 US$0.77375960，僅用同一個 GPT。保留未解的分數上限、評分者與事後分析限制。
