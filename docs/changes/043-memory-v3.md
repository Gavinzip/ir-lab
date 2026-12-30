# 043　外部記憶 V3 與課程版隔離

依據[期末作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§4.2、4.3、6–7、10 與[完整教材](https://elearningv4.nuk.edu.tw/mod/resource/view.php?id=127256)第 12 至 24、29 至 35 頁。兩個技能與正式流程見 [PLAN](../../study/PLAN.md)。V3 另行研究跨案例策略，未改正式評分條件。

設計參考 [AWS 的 episodic memory](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html) 整理經驗與反思、[Google Memory Bank](https://docs.cloud.google.com/gemini/platform/scale/memory-bank) 的記憶整合，以及 [LangChain 的長期記憶分類](https://docs.langchain.com/oss/python/concepts/memory) 對事件與程序的區分。此處只借用概念，混合選法與閾值由本研究自行設定，沒有將題目傳給這些廠商。

## 問題和改動

舊實驗即使多選對七題，仍沒有提高有據率。詳見 [V26 的分組數據](../../study/paired/summary.json)。先分清哪個步驟出錯，再測試同一份證據下提示能否幫助作答。

| 位置 | 方法與查核 |
|---|---|
| code/memory_v3/learn.py | 讀歷史 A、B 實際紀錄，標記可歸納案例。檢查策略來源、適用和排除條件、技能、複製與重複。 |
| selectors.py | 相同策略庫比關鍵字與混合選法。記錄命中、BM25、正反文件相似度、技能和略過原因。 |
| trial.py、approve.py | 鎖定 [12 題及來源](../../study/memory_v3/cases.tsv)、證據和請求，審查後才凍結。單題三組、跨輪反序。T01、T11 可對照 [D418 和 D310](../../study/memory_v3/evidence.json)。 |
| score.py | 亂序評閱，按同題同輪輸出正確、有據與逐條策略得失，分開統計相同輸入的自然波動。 |
| archive.py、retrospective.py、extractive.py | 額外診斷，從原始請求指紋找歷史配對，另用舊策略測試抽詞，不補寫新批回答。 |
| test_v3.py、study/production/check.sh | 先驗通過與應拒絕的例子，再從交付包離線重建並逐檔比較。詳見[重現說明](../../study/memory_v3/README.md)。 |

## 能核實的效果

舊 P 題使用同兩條策略，按事前標記含棄選的命中數為原法 4、規則 11、混合 10，分母 12。混合選法另標註排除線索，已看過舊問題。[14 對歷史結果](../../study/memory_v3/A1125525.csv) 兩側均 6 次有據、6 次正確，多用 346 個輸入 token。T 題獨立抽詞診斷兩組分別從 9、8 降至 7 題符合。比較混合選法和關鍵字時，技能及排除條件也是差異的一部分。不能單獨歸因於向量。報告第 31、32 頁及簡報第 30、31 張補充研究。其餘限制、評閱和本批進度見 [V30 實驗紀錄](../../study/DEVLOG.md)。
