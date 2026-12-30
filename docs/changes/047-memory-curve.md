# 047　固定 Terra，持續練習能改善文件問答嗎？

對應[期末作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§4.2、4.3、6–7、10 及[教材](https://elearningv4.nuk.edu.tw/mod/resource/view.php?id=127256)第 12–24、29–35 頁。這是獨立研究。正式八題、網站、兩個技能與[前次模型比較](046-memory-cost.md)保留。

## 問題與方法

在完整證據的題組，Terra 無記憶已全對。早期練習的四條提案又都未通過寫入，原有的有無記憶比較無法回答累積經驗是否有用。依[計畫](../../study/memory_v4/PLAN.md)凍結順序、分組和判準。來源、各階段假設、錯誤、取捨與處理見[歷程](../../study/DEVLOG.md) V34。

- code/memory_v4 的 bank.py 和 protocol.py 分開題庫及證據輸入，trial.py 保留經驗、請求和每階段快照。learning.py 及 retrieval.py 處理錯因、策略修訂和計分、排名與摘錄選擇、獨立驗證與退回。report.py 和 audit.py 供離線重算與逐題回放。test_v4.py 涵蓋退步情境，實驗中沒有一次實際觸發撤回。
- A 不加記憶，B 固定使用三條歷史策略，C 學回答，D 加學檢索。D 的有據率為 40%、40%、40%、30%、40%。另批終驗 C 為 12/20，D 為 8/20。Z09 遺失例子，Z10 遺失句尾。W05 同輸入仍有生成差異。X04 評分未讀標題，保留原判待複核。檢索定位改善未轉成穩定的答題增益。
- study/production 下的 curve_diagnostics.py、curve_workbook.py、deck.mjs 及 check.sh 分別處理事後診斷、原生圖表資料、展示和重現。報告第 41–45 頁，簡報第 17、40–44 張。同步 PDF、可編輯檔、逐頁備忘稿、操作卡及組員清單。
- 解壓後執行 zsh study/production/check.sh，最後應出現 MEMORY_V4_CURVE_AUDITED。[核讀說明](../../study/memory_v4/README.md)列明用量與組別。780 答仍需人工核讀，兩輪重答不可當成獨立新題。沒有調整正式版，也沒有重訓模型權重。
