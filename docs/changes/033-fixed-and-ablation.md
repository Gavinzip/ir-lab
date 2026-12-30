# 033｜選模與共用記憶

2026-12-27。V15 統計用 study/production/selection.py 先驗證每組 124 筆，以及四次更新。由四款合計答對數選出 Astra。V16 把 dev-sol 的 memory.json 透過固定流程複製至三個獨立實驗資料夾，指紋分別記入 protocol.json。共用策略讓四款模型的輸入差異減少，但仍無法消除生成波動。V17 用相同的 Astra 在開發集從空記憶開始另跑四個條件。所有原始回應、使用量、逐題評分與策略判定留在 study/runs。紀錄與失敗例見 study/DEVLOG.md。

重算方式見 study/README.md。results.py 匯出時僅計算實際資料夾，Sol 的對照組只出現在 paired.json 的比較表，不另外加總。審查表已存在就保留。
