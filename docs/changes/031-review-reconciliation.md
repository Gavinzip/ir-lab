# 031　人工核讀的核算與分歧清單
2026-12-26。[規格 §§4.1、7、8 及教材 pp.31–35](../../study/PLAN.md)，[V14 經過](../../study/DEVLOG.md)。原核讀表沒有防止列序錯置的檢查，自動加總也容易把空白當零。code/study/metrics.py 共用匯出規則並補 GPT 複核者欄，reconcile.py 比對原始紀錄，獨立彙總人工資料。test_reconcile.py 三組合成檢查皆過，初版 24 列與原結果相符，[人工確認欄](../../study/records/v14.json) 仍為空。沒有從 AI 初判代填人工結果。

封裝程式 study/production/package.py 原只納入 020～029，會漏掉新增的 030 及 031，已擴大對應範圍並檢查這些文字檔。報告第十頁標題改為截掉兩段範圍，與原始 B20 一致。
