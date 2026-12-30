# V3　記憶研究重現指南（V31）

本目錄與課程正式八題分離。全部程式在 code/memory_v3，原站沒有換用 V3。先讀 PLAN.md、cases.tsv 及 questions.sha256。locked.json 指向本次方法、歷史學習題、證據與三次反思請求。執行環境及依賴沿用 study/README.md。

## 不花費 API 的核對

在解壓根目錄執行 `zsh study/production/check.sh`。原始歷史檢查完成時列印 GPT_AUDITED。最後一行另標示本研究的狀態。MEMORY_V3_OFFLINE_ONLY 代表沒有完成新一批生成及核讀，只有 MEMORY_V3_PAIRED_AUDITED 才表明 T 題有完整成績。

| 路徑 | 應該如何解讀 |
|---|---|
| episodes.json | 14 次真實問答的原因分類與處理建議。判斷文件及摘錄缺漏用指定標記，已判定有據的替代文件優先。 |
| evidence.json | T 題固定證據。空白欄位是隱去的站外文件，仍占原來名次，未補位。 |
| extractive_initial.json、extractive.json | 另做的本機整理試驗。以舊 GPT 的 A01、B02（Sol）、A04 提案為策略本文，各組其他有據案例提供選擇詞。前版採詞幹及回饋，後版取原題完整單詞。資料不注入新 GPT 實驗。 |
| archive.json、retrospective.json、A1125525.csv | 舊 P 題回放。只比較請求完全相符的兩個歷史回答，策略為 A01 與練習 Q3273ee3136，適用與排除條件另行標註。不是 T 題的人工評分表。 |
| proposals.json、approved.json、frozen.json | 依序由實際 GPT 歸納、核讀及確認後建立。凍結後保存每次的策略、選擇分數與請求指紋。 |
| calls、review/A1125525.csv、grades.json、summary.json | 新生成的回應、亂序核讀、逐答判定及逐策略結果。未生成的項目不預填。 |

## 如何複核這一批新回答

1. 將 review/A1125525.csv 複製到工作目錄。隱去組別與輪次的代碼是 id。先核對問題、參考與回答，再逐項比對 excerpts 實際引用的片段。完整五個位置見 evidence.json。
2. 每一列填 human_correct、human_note 與 reviewer。十道可答題另填 human_grounded。無答案的兩題填是否正確拒答，有據欄留空。原始人工欄保留空白。此表與上一層 A1125525.csv 的歷史對照用途不同。
3. 完成後再用 id 對照 pairs.csv 的方法、策略、輸入指紋、判定和成本。grades.json 是 Codex 初判，summary.json 為分組與逐條成績。pairs.json 另列三組兩兩比較，名稱前者相對後者，same 表示請求相同，different 表示提醒內容有別。零次的計數鍵可能省略。費用 nanousd 除以十億為美元。只計一次三條策略的歸納成本。
4. 核對舊回放時，上一層 A1125525.csv 的 matched 代表是否選對策略。P06 兩列 False，請求仍能查到，對照 archive.json 的 treated 和 request。

## 原實驗的執行順序

本版已生成，檢查只需離線重算，請保留原始紀錄。

以下步驟適用於已授權的研究工作區。另解壓的版本只需離線檢查。不得把金鑰放進命令、文件或交付包。不要再次使用 --lock。以本機安全提供的官方 OpenAI 金鑰呼叫 memory_v3.trial.execute，與所有歷史研究共用同一預算帳本。歸納呼叫完成後，程序最多等 600 秒讓評閱者核對來源、啟用及排除條件。只允許從最多三條驗證通過的候選中選取，禁止自行補寫。未核准就不生成。再次啟動先比對指紋並讀取已完成的回答。任何未結算狀態要先核帳。

在安裝依賴、設定 PYTHONPATH=code 的環境執行 `python -B -m memory_v3.approve` 查看候選與摘要。逐條核對後用同一命令加 --accept、--reviewer、--note、--digest 保存核准項目、評閱者類別、理由與相符摘要。候選不夠安全時停止。沒有人工簽名就明示為 AI 核讀。每次僅把通過的一條 lesson 交給回答模型，其他分類、題號來源、關鍵字、排序分數均不作為證據。

完成後用 `python -B -m memory_v3.score --sheet` 匯出到 review/A1125525.csv。表內隱去方法和輪次，按回答代碼排序。人工欄另存副本。AI 先按同一份文件獨立評閱，將代碼對應的 correct、grounded、note 存入 grades.json，無答案題的 grounded 用 null。最後以 `python -B -m memory_v3.score` 核算 summary.json。按同題、同輪比較，以請求內容相同的分數翻轉估計作答波動。不得把一次取樣當成穩定改善。
