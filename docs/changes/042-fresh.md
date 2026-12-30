# 042　檢查新題能否維持已知題的成績

[課程作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§1–2、4.1、6–7 和教材第 2–8、29–35 頁。額外研究沿用 [040 的四組方法](040-retrieval.md) 和 [041 的判定原則](041-retrieval-results.md)。舊 P 題曾用於診斷，不能直接推論其他問題。

## 先固定問題，再提供文件

[題目與參考來源](../../study/fresh/cases.tsv) 取自本機同一索引，N01、N09 用 D189，N02 用 D264 與 D269，N03 用 D369，N04 用 D264，N05 用 D418 和 D423，N06 用 D413，N07 用 D196，N08 用 D428，N11 用 D269。N10 和 N12 無對應問卷或活動資料。D398 可以提供 N07 的替代證據。每篇有完整來源網址，見 [證據檔](../../study/fresh/evidence.json)。

新增 code/retrieval_trial/fresh.py 讀取舊鎖定清單、兩階段核對 [題庫雜湊](../../study/fresh/questions.sha256) 和 [輸入指紋](../../study/fresh/locked.json)。results.py 的兩個函式新增可選的題庫參數，舊批不傳參數，仍以原題重播。fresh_inputs.py 重建 96 個輸入位置，fresh_diagnostics.py 獨立檢查事後標記的原文字串。這些標記不傳入模型或參與排序。test_fresh.py 檢查反序、欄位隔離、文件、舊題重複與記憶狀態。

## 檢索結果與限制

四組的十道可答題都找到指定文件，每組以每題一次計。原版、只改排名、只改摘錄和兩者都改的指定詞句完整數是 8、8、9、9。僅有四題重排後輸入改變，沒有觸發記憶的問題。N06 改善了比較值的說明，卻失去關係名稱。完整詞句計數不能取代逐答判斷。[實驗歷程](../../study/DEVLOG.md) 與 [重現計畫](../../study/fresh/PLAN.md) 分列。執行 zsh study/production/check.sh 可離線核算。課程原成績與網站不變。

## 中斷及恢復

裝置授權逾時，本批 0/96 次 GPT。金鑰僅限已核准的唯讀來源，研究檔及 ZIP 不含金鑰。完成授權後，原工作區以同一專案帳本執行 retrieval_trial.fresh 的 generate，先審核 N01，依指紋續跑。評閱者讀回各次回答及引文，按事前規則逐筆填入 grades.json 後，以 retrieval_trial.fresh 的 --summary 和 --csv 核算。報告第 30 頁和簡報第 29 張僅呈現檢索診斷。
