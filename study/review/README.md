# 正式八題人工複核

先看 [正式 24 答](../runs/official/review.csv)。本目錄的 A1125525.csv 是 Gemma 初版，題目不同。其餘九批 GPT 各自有 review.csv，合計 820 答，作延伸研究使用。

1. 將原表另存工作副本，保留 UTF-8 與所有原始欄位。[核讀 PDF](official/A1125525.pdf) 和同題 JSON 可查看當時的原文。先看 question 和 reference，再把 response 拆成幾個可以獨立核對的敘述。
2. 每筆填 human_correct、human_grounded、human_note、human_reviewer。正確填 1，錯誤填 0。M1 或不可回答的題目，有據欄留空。每個引文都要屬於該題檢索集合，並核對 evidence 中實際傳給模型的摘錄。
3. 對所有必要主張有原文支持、回答正確且引用有效，才填有據 1。可回答但拒答，填兩個 0。確認理由由複核人自己記錄原文位置及是否支持。複核者填組員代號。
4. 從交付包根目錄執行下方指令。輸出 checked 應為 24、pending 應為 0。分歧保留對照，於報告說明。勿重跑模型或覆寫原評分。

```sh
PYTHONPATH=code uv run --with-requirements requirements.txt python -B study/production/replay_frozen.py "$REVIEW"
```

REVIEW 為工作副本完整路徑。12 列需要填有據欄，包含學習 A01、A02、A04 和保留 H01、H02、H03 各自的 M2、M3。A03、H04 兩道不足題的三種方法均要確認有無臆測。A01 清空輸入區、A04 編譯限制、H03 分層描述請列為優先核對。AI 初判可被組員推翻，不能用已知評分推認原文支持。

## 先遮住 AI 分數核讀
[正式八題列印版](official/A1125525.pdf) 每頁列出事前參考、三份原答、前五篇編號、所引摘錄及空白判定欄。先獨立核對，分別圈選 0 或 1，再將判定、理由與代號填至正式 24 答 CSV 副本。沒有引用時若需查閱未引用的片段，請開啟 study/runs/official 下同題號 JSON 的 docs。PDF 是紙本核讀輔助，不會自動回填 CSV。
