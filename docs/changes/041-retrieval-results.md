# 041　從證據定位到 96 次實際回答

依 [期末作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§1–2、4.1、6–7、教材第 2–8、29–35 頁及 [040 排名與摘錄的技術來源](040-retrieval.md)，在正式八題之外進行配對實驗。原檢索漏掉 D384 或截斷 D259、D217。V27 已找回指定線索，但缺少 GPT 實答。重新授權後沿用 [生成前計畫](../../study/retrieval_trial/PLAN.md) 和原鎖定檔，新生成四組各 24 份，沒有改題、換模型或更改評分規則。

[AI 初判](../../study/retrieval_trial/grades.json) 依當題實際引用。原版、只改排名、只改摘錄、兩者都改的有據次數依序為 12、14、16、18，分母各 20。答對次數為 16、18、22、24，分母各 24。D384 讓 P05 找回範圍，D259 和 D217 讓 P06、P07、P11 找回功能說明。P01 的準備選項句尾被截掉，兩組各失去兩次有據。見 [逐答引文](../../study/retrieval_trial/review/A1125525.csv) 和 [V28 歷程](../../study/DEVLOG.md)。

在解壓根目錄安裝固定依賴後執行 `zsh study/production/check.sh`。新增 code/retrieval_trial/test_results.py 驗證逐輪得失、舊請求與新紀錄、使用量和人工欄，並測試缺答與不可能成立的分數會被拒絕。check.sh 從 calls 和 grades 重算 summary.json 及核讀 CSV 並逐位元比對。重播不花費 API 額度，無法代替人工語意複核。

study/report/A1125525.md 第 1、27–29 頁和 study/production/deck.mjs 第 17、26–28 張同步更新，講稿與展示說明可對照。網站仍呈現 V26 的真實回放。尚待確認 P01 主張範圍、組員複核及新題泛化，未把研究改版套入正式系統。
