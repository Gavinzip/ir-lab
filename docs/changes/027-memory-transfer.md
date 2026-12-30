# 027 用歷史策略檢查記憶選擇
2026-12-26。[作業 §4.2、講義 19–24、論文 06/08](../../study/PLAN.md)。從 final/results/memory.json 唯讀取得三筆策略，先以 study/data/transfer.tsv 標註適用條件，固定資料指紋。原先只認完整關鍵字，正確命中 7/23。code/study/matching.py 共用比較路由並將數量問句正規化，限制單獨 exact，達 19/23。memory.py 與 agent.py 採用第三種方法，記錄命中詞。詳見 [逐題原始紀錄](../../study/records/v8.json) 與 [V8 經過](../../study/DEVLOG.md)。B37 已避免誤觸但仍漏接，開發標註是 AI 判讀，不能當新模型成績。
