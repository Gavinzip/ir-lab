# 040　將排名與摘錄拆開測試

## 問題與依據
依 [期末作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§1–2、4.1、6–7 和教材第 2–8、29–35 頁，保留正式八題、原 TF-IDF 搜尋及原始文件編號。另以 V26 的 P05、P06、P07、P11 失敗案例檢查改動。實驗只在本機重排候選，模型每題最多讀五篇。沒有重建索引、下載外部文件或寫回正式記憶。

| 設計來源 | 實作與界線 |
|---|---|
| [Elasticsearch RRF](https://www.elastic.co/docs/reference/elasticsearch/rest-apis/reciprocal-rank-fusion) | 依排名倒數相加，常數 20。兩路為既有 TF-IDF 和 BM25，沒有向量模型。最終只在標題匹配同分時採用融合順序。 |
| [Azure AI Search 查詢規劃](https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-overview) | 把多個需求拆開找候選。用本機連接詞與相鄰詞對找子題，不呼叫規劃模型。 |
| [Elastic 短語查詢](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-dsl-match-query-phrase) | 在處理後的章節標題和段落檢查連續詞對。和原產品的分析器、評分不同。 |
| [Azure 文件切分](https://learn.microsoft.com/en-us/azure/search/vector-search-how-to-chunk-documents) | 讓候選視窗重疊，檢查界線是否切斷支撐句。保留原有 150 詞及 1,500 字元預算。 |
| [Haystack SentenceWindowRetriever](https://docs.haystack.deepset.ai/docs/sentencewindowretriever) | 參考命中後補相鄰內容的概念，依查詢詞與右側說明長度計分。在現有純文字索引中使用詞窗，沒有使用 Haystack 套件或保證完整句界。 |

## 實作和重現
- code/retrieval_trial/methods.py 僅依照問題與索引選取內容。screen.py 讀開發與舊獨立集的定位標記，只做評估。run.py 使用 V26 的 context 選法、兩個既有技能和相同 GPT，產生平衡排列。PLAN.md、程式、原索引、輸入摘錄與題庫在生成前鎖定，見 [locked.json](../../study/retrieval_trial/locked.json)。
- [開發 28 種設定](../../study/retrieval_trial/dev.json) 完整定位由 22/33 到 28/33。[舊獨立集](../../study/retrieval_trial/independent.json) 由 14/20 到 17/20。強制雙段在開發集多找到一題，卻失去 B18，故保留自適應選擇。檢索候選多於五篇，送入模型維持五篇。
- [原文對照](../../study/retrieval_trial/evidence.json)、[指定線索](../../study/retrieval_trial/anchors.json)、[先前四個失敗原因](../../study/retrieval_trial/coverage.json) 可由 check.sh 重建確認。P05 的 D384 從第 20 到第 4。P06、P07 的 D259 及 P11 的 D217 原本都是第一名，新增摘錄補回後方的關鍵說明。
- checks.py 的十題檢查為事後診斷，只表示指定詞句出現在對應文件的摘錄中。定位成功未必能支持模型的每個主張。P 題為已知案例，不能推廣為新題效果。選法仍屬獨立研究，網站既有兩輪回答為 V26。手動複核、正式採用與現場驗收另計。
