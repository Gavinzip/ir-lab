# V5　Terra 持續學習研究

從 [事前計畫](PLAN.md)、[完整歷程](../DEVLOG.md) V35 及[逐題配對](by_question.csv)開始。V4、V5 都是獨立的命令列研究，正式版八題與網站不受影響。V5 的 B 直接讀取歷史 V4 第 100 題快照，四組都以相同 Terra 重新作答。V4 與 V5 的題目難度不同，不要直接相減兩份報告的百分比。

## 組員可以這樣重播

先依 study/README.md 安裝依賴。解壓根目錄執行下列命令。這些命令只讀本機檔案，無須金鑰或重新付費。

```sh
zsh study/production/check.sh
export PYTHONPATH=code
uv run --offline --with-requirements requirements.txt python -B -m memory_v5.audit --stage 10 --gate G12 --evidence
uv run --offline --with-requirements requirements.txt python -B -m memory_v5.audit --stage 10 --gate G10 --evidence
uv run --offline --with-requirements requirements.txt python -B -m memory_v5.audit --stage 100 --pair U02 --turn 1
uv run --offline --with-requirements requirements.txt python -B -m memory_v5.audit --stage 100 --pair Y05 --turn 2
uv run --offline --with-requirements requirements.txt python -B -m memory_v5.audit --stage 25 --question "What does the Print dialog show in its preview area?"
```

完整檢查的最後一行應為 MEMORY_V5_CURVE_AUDITED。G 為前版及候選的配對，預設查檢索，改加 --kind answer 看回答提示。只有輸入不同且實際驗證的配對會出現。U 選 0、10、25、50、100 的任一階段，Y 限 100。加 --evidence 列出送給模型的全文摘錄。--question 只顯示當時快照會採用的檢索與記憶，不會生成新答案。

## 對照組與檔案

A 為無記憶原版，B 為固定 V4，C 固定使用整句及標題補排，D 由 A 出發，累積經驗後按驗證表現選擇。B、C、D 的定義與上一份實驗不同。以可答題為有據率分母，必須拒答題另計，正確率包括兩者。兩輪是同題重測，無法視為兩位獨立評審。

| 檔案 | 使用方法 |
|---|---|
| units.txt、challenges.txt、questions.csv | 練習素材、驗證與測試題、所有問題和來源定位。最接近的舊題按英文單字集合交集除聯集估計，僅供人工檢查。 |
| locked.json、stage*.json、checkpoints.json | 事前鎖定內容、四個階段的經驗與提案、五份狀態。 |
| decisions.csv | 先看 tested 和 test_ids，再看得失。keep 沿用、rollback 拒絕有害提案、promote 採用、too_few 案例不足、invalid_form 格式不合。already tested 代表未重抽。 |
| calls、requests.json、episodes.json、sources.json | 原始作答、反思、判讀、請求指紋及實際傳遞的五份文件。無 judge 表示由拒答規則直接計分。 |
| review/A1125525.csv | 852 份回答，不標組別。先另存，再核讀各項主張及原文。填 human_correct、human_grounded、human_note、reviewer，應拒答題的有據欄留白。 |
| pairs.csv、contrasts.csv、by_question.csv | 先以 code 連回作答，再看單輪配對與兩輪合計。AD、BD、CD 均以 D 減前一組。 |
| evidence_check.csv、punctuation.csv | 事後檢查指定字串與評分差異、提案撇號。alternate_text 可能有替代證據，inspect_context 提醒檢查關鍵字之外的語意，inspect_grade 檢查失分的實答。均未改判或回流。 |
| summary.json | 各組正確、有據、拒答、輸入變化、成本與判準。stable 為 D 對 A，beats_static 為 D 對 C 的配對要求，learning_supported 另要求在兩批都有改變輸入且連續進步的同題。 |

所有費用計入同一專案。以研究開始時專案記錄的 Terra 每百萬 token 輸入 1、快取 0.05、輸出 5 美元計算。一般輸入扣除快取，輸出包含推理。nanousd 除以十億得到美元。這是用量估算，不含人力、設備和其他專案。以供應商帳單為準。
