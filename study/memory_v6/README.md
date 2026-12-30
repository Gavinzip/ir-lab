# V6　依過去成敗選檢索方法

本機重播與正式八題分開。先看 PLAN.md 的事前判準、locked.json 的題序與檔案雜湊。歷程在 ../DEVLOG.md V36。沿用 980 頁索引及兩技能。不同版本的英文字母代表不同做法，請勿合併計算。

## 在解壓根目錄執行

使用專案既有 uv 環境，離線執行需已安裝依賴。下列檢查不呼叫模型，不需要 API 金鑰。完整核對執行 zsh study/production/check.sh。

```sh
export PYTHONPATH=code
uv run --offline --with-requirements requirements.txt python -B -m memory_v6.audit --pair R01 --stage 100 --turn 1
uv run --offline --with-requirements requirements.txt python -B -m memory_v6.audit --pair R04 --stage 100 --turn 2 --evidence
uv run --offline --with-requirements requirements.txt python -B -m memory_v6.audit --question "What is the Packet List pane?" --stage 50
```

## 對照索引

- topics.txt 與 challenges.txt 經 bank.py 組成 136 題。E100、K12、R12、S12。前者經驗由 stage10 至 stage100 累加，checkpoints.json 保留全部狀態。每題成功定義見 PLAN.md。
- calls/ 為 912 答與 433 次匿名判讀，另存模型識別。requests.json 可回查指紋。episodes.json 依 key 連到題目、回答、決策、引用、判讀與 evidence。以 evidence 查 sources.json，看到當次摘錄。pairs.csv 逐答的 tokens、nanousd 僅計作答，判讀另計。summary.json 含兩輪差值、逐組結果和總費用。
- routes.csv 有 60 次 K 查表與 144 次 R、S 實測。chosen 是 D 所選方法，rank 為排序分數，neighbors 是近例 ID。strategies.csv 的 use 欄以題為單位，A/B/C/D 以通過份數計，含正確拒答。global_score 是以全練習勝率最佳法查表，lookup 是用所選方法查表，upper 是事後各取最高。disagree 比較獨立生成的 D 與查表通過結果。K 沒有獨立生成 D，該欄不適用。
- 人工複核前另存 review/A1125525.csv。先核對題意和各項條件，再核對引用頁是否支持主張。填 human_correct、human_grounded（1 或 0，應拒答留空）、reviewer、human_note。先遮住版本結果，填完再用 code 連回 pairs.csv。資料含相同題目的重複作答，請勿當作獨立樣本。
- sensitivity.csv 是事後診斷。S02 的手冊符號與引文共用括號，舊格式檢查誤判。v6_citations.py 保留非法文件、裸括號及偽造引文的拒絕，只檢驗引用摘錄內確有相同帶引號符號的版本。全部重算只有 S02 八答改變。保留原始判準，獨立供人工核實。

## 結果與範圍

固定 R 的有據份數為 A 全程 16、B 及 C 全程 12、D 依序 16、12、12、12、12。終驗 S 依 A 至 D 為 16、18、16、16，皆以 20 為分母。終驗敏感度結果為 18、20、18、18。沒有穩定學習證據。可由首頁點選 V6 檢索實驗重播。自由輸入不寫入記憶，不會產生 GPT 回答。
