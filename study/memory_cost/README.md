# V33　四款 GPT 的配對與成本

同一份 C 題庫上比較四款模型的無記憶與混合選取。只讀重現不需要 OpenAI 金鑰。依 study/README.md 的環境設定，在解壓根目錄執行 `zsh study/production/check.sh`，最後應顯示 MEMORY_COST_AUDITED。程式會查驗模型版本、同一題的提示與憑據、先前鎖定的題目、文件和技能，再重算結果。它無法取代人工語意判讀。

| 項目 | 內容 |
|---|---|
| PLAN.md、locked.json | 事前判定、192 個預定位置、模型、計價與請求指紋。 |
| ../memory_hard/cases.tsv、coverage.csv、evidence.json | 已有題目、必要主張與實際送出的五個文件位置。 |
| ../memory_v3/frozen.json | 三條凍結策略和當時的 T 題輸入。C 題用哪一條看本目錄的 locked.json。 |
| runs | 以模型隔離呼叫紀錄，每個子目錄的 resolved-model.json 是版本識別，並非作答。 |
| review/A1125525.csv | 不顯示模型或方法的 192 列。以參考、實答及引用片段獨立核讀，另存工作副本。 |
| grades.json | 按回答代碼保存的 AI 初判，無資料的兩題有據欄為空值。 |
| pairs.csv | 依 id 還原模型、回合、組別、策略、分數、引用、用量及成本。each_id 是逐句有文件代碼的額外指標，包含拒答在可答題的失分。 |
| summary.json | arms 為各組兩輪及合計，comparisons 為同模型增減及與 Astra 關閉記憶比較。stable_catchup 依事前定義。未出現的事件計數可省略。 |

## 計價與核讀

依 [OpenAI API 定價](https://developers.openai.com/api/docs/pricing) 2026-12-28 標準短上下文，以下每百萬 token 美元。帳本用十億分之一美元運算，nanousd 除以十億為美元。輸入已包含快取命中，輸出已包含推理，不重複加計。無快取情境保留當次回答及長度，僅將命中改按原價估算。

| API 名稱 | 輸入 | 快取輸入 | 輸出 |
|---|---:|---:|---:|
| gpt-6-luna | 0.10 | 0.01 | 0.50 |
| gpt-6.1-terra | 1 | 0.05 | 5 |
| gpt-6.2-sol | 2 | 0.10 | 10 |
| gpt-6.3-astra | 8 | 0.40 | 40 |

first_24_usd 為各方案獨自從零起步，記憶組另加上 V31 已支付的三次歸納 US$0.034336。不可把各方案的假設費用總加當作本輪支出。每千答用本批平均用量和命中比例外推，並非額外生成。usd_per_grounded 是可答題作答費除以有據題數，排除校園拒答題。分母為零則空白。

組員複核前不要開啟分組結果。每列填 human_correct、human_grounded、human_note、reviewer。有資料題若拒答，正確和有據都記零。兩題缺乏校園紀錄，明確拒答才得正確分，有據留空。引文與事實檢查見上層 SCORING.md 及 memory_hard/PLAN.md。完成後再以 id 連到 pairs.csv。勿覆蓋原始 AI 評分或課程正式八題的人工欄位。
