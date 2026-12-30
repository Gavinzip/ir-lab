# V32　高難度記憶配對實驗

本研究使用已凍結的 V3 記憶。正式版、先前的 P、N、T 各題庫與本目錄分開。請在解壓根目錄依 study/README.md 安裝相同依賴，執行 `zsh study/production/check.sh`。完成新舊核算後應顯示 MEMORY_HARD_AUDITED。這是依已保存的 GPT 回應重算，不會重送請求，也不需要金鑰。

## 如何讀取證據

| 檔案 | 用途 |
|---|---|
| PLAN.md、cases.tsv | 事前評分限制、十二題、必要事實、參考來源及策略適用標記。 |
| evidence.json、anchors.json、coverage.csv | 模型實際收到的片段、要求檢查的詞句與其出處。rank 從 1 起。start 是片段內從 0 起算的字元索引，end_exclusive 為不含的結尾。distractor 是干擾數字，不能拿來回答校園題。 |
| locked.json | 題庫、來源、程式與策略庫的指紋及三組兩輪的選擇明細。只有原題、當題文件及可能出現的一條 lesson 傳入回答資料。 |
| novelty.json | 另以舊版 194 筆查詢庫檢查詞集重疊。與鎖定時對 108 筆既有問句的正規化檢查部分重疊，兩數不可相加。 |
| calls | 逐筆 GPT 回應及用量。resolved-model.json 僅記錄模型版本。 |
| review/A1125525.csv | 亂序作答和原文，沒有組別與策略，供組員另存後填寫。 |
| grades.json、pairs.csv | 先按代碼記錄 AI 判定，再還原各題各輪及三組結果。正確與有據以 1、0 記錄，兩題拒答的有據留空。 |
| summary.json、pairs.json | 各策略得失與方法配對。比較名稱前者相對於後者。same 是相同請求，different 是有變動的請求。兩個變因同時存在時不可單獨歸功於選法。費用 nanousd 除以十億為美元。沒有發生的事件計數可能省略。 |

## 核讀順序

先複製 review/A1125525.csv。不要先看分組與 AI 判定。依 study/SCORING.md 和本目錄 PLAN.md 核對每個必要事實，包括前提、版本、例外及比較雙方。每列填 human_correct、human_note、reviewer。可答題再填 human_grounded。引用格式不合法可保留內容正確分，但無法得有據分。核讀結束後，才用 id 對照 pairs.csv。原 CSV 的人工欄保持空白。不要拿本表取代課程正式八題的 24 份回答。

## 事後的引用位置檢查

placement.csv 只含六十份可答題。each_has_id 為逐句有無文件代碼，needs_review 列出未直接標代碼的句子。以英文句末標點與下一句開頭分隔，文件代碼也計入按空白分隔的長度。另以 `python -B -m memory_v3.citation_placement` 核對中位數，需依主說明設定 PYTHONPATH=code。事後檢查不回寫 grades.json，不能取代語意評閱。
