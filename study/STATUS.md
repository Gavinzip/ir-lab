# 研究結果與評分對照　2026-12-30

[現行介面與交接](../README.md) 見報告、簡報第 11 頁。歷史版頁碼請對照[研究附錄](report/appendix/A1125525.pdf)及[舊簡報](https://github.com/Gavinzip/ir-lab/blob/d5e2b34dac4166b960568db95c9534728e9ea177/study/presentation/A1125525.pdf)。上台請用[現行操作卡](presentation/DEMO.md)。下方列示研究當時的各批計數，新增的推薦測試未併入正式八題。

[事前研究計畫](PLAN.md) 與 [評分原則](SCORING.md) 保持原樣。正式八題、歷史八題分開，正文以 GPT 實驗為主。AI 初判和核算已完成。驗收與組員確認尚未完成，不自估課程分數。

| 配分與方向 | 實作與核對證據 | 驗收時應看什麼 |
|---|---|---|
| 25 搜尋整合 | [搜尋](../code/search.py)、[摘錄](../code/study/evidence.py)、[比較題](../review/defense/desktop-answer.png)。980 頁、十筆與五篇 | 原站兩模式及無匹配。即時問答已測，重啟須重新載入金鑰 |
| 15 脈絡 | [共用規則](../code/study/context.md)、[組裝](../code/study/agent.py)、[開發歷程](DEVLOG.md) | E1、E2 都答對 33/40，E2 用量增加 |
| 20 記憶 | [寫入與凍結](../code/study/memory.py)、[正式策略](runs/official/memory.json) | 1 新增、3 略過。保留命中 3 次皆不適用。練習目錄獨立 |
| 10 技能 | [一般](../code/study/skills/evidence-based-answering/SKILL.md)、[比較](../code/study/skills/evidence-based-comparison/SKILL.md)、[路由](../code/study/skill_router.py) | 開發 36 → 40，獨立 24/24、正式 8/8。例 H02、A01 |
| 10 安全 | [本機合成](records/v4.json)、[中斷測試](../code/study/test_recovery.py) | 42 項，D005 通過、D999 拒絕。語意另核對 |
| 15 實驗 | [配對結果](records/paired.json)、[用量](records/results.json)、[正式複核表](runs/official/review.csv) | 868 次成功。正式三組各 6/8，檢索各 4/6 有據。24 答待人工確認 |
| 5 報告與展示 | [12 頁報告](report/A1125525.pdf)、[12＋3 頁簡報](presentation/A1125525.pptx)、[講稿](presentation/講稿.md)、[展示](presentation/DEMO.md)、[心得](reflection/A1125525.md)、[分工](reflection/分工.md) | 真人演練、組員姓名與實際分工、個人心得確認 |

## 正式成績如何核讀

可以先用[逐題核讀 PDF](review/official/A1125525.pdf) 遮住 AI 判定，獨立完成後填正式 CSV 副本。從網站「實驗中心」打開 A01、H02、H03，對照 [正式六列](../review/study/gpt-results.jpg) 與 [窄螢幕逐題紀錄](../review/study/gpt-trace.jpg)。每題會保留原問題、三份回答、當時摘錄和 AI 評分。對照正式複核表的 reference、response、evidence 與 cited。優先檢查 A01 是否必須提到清空欄位、A04 是否必須註明編譯選項，以及 H03 的分層表達是否等同階層樹。初判與人工確認不得混算。

## 報告中的失敗例子

| 現象 | 如何定位 | 處理與下一個檢查 |
|---|---|---|
| H3 沒答出字型 | 目標 D047 未進前五 | 原排名保留，將來源失落與生成錯誤分列 |
| B20 移到句首後少了兩段範圍 | 第 41 詞改從第 15 詞開始，後段遭截斷 | [新方法](records/v12.json) 只剩 21/33，沿用原法。固定前五最多救回四題 |
| B02 文件都在，定義卻缺一段 | 改取開頭能補回，整組完整命中由 22/33 降到 19/33 | 放棄只截開頭，保留 [第一輪](records/v2.json) 與 [第二輪](records/v2.1.json) 共七種結果 |
| H1 讀到策略仍合併引用 | 比對可支持的原文和最後一句的括號 | 格式與語意分欄，維持原成績。再用新題驗證技能 |
| A4 的 after 是否含當版 | 對照兩個回答及版本原文 | 保留 AI 初判，交人工確認邊界語意 |
| B37 看到單字就挑策略 | 舊方法誤選，修正後仍有四題漏選 | 同時列精確率與覆蓋率，不用單一指標代替答題效果 |
| 支付兩次只算一次 | 合成測試中逐題 130、總帳 260 tokens | 依請求歷史重算後兩者均為 260 |
| 固定組的命中效果分母為零 | 單獨 M3 沒有同題 M2 可比 | 按模型與題號接回開發保留段。合成案例由無分母回到 0/2 |

## 成本與邊界

初期十批實驗 844 答、24 次更新，用量推算 US$3.38279822，合計上限 US$30。四款 GPT 均經官方 API 實測，無重試或未結算項目。Gemma 歷史實驗分開。未傳資料給其他廠商。模型費率與執行紀錄見 DEVLOG 及 code/study/provider.py。正式 24 答的人工核讀步驟見 [說明](review/README.md)。展示若另有新呼叫，請用 study.budget 讀取本機總帳。金鑰不隨包提供。

## V22 網站實測
原站已經從首頁完成即時 M2 一般題、M3 比較題、獨立練習評分、一次反思、收錄與跨題重用。[第一題](records/v22-learn.json) 與 [第二題](records/v22-reuse.json) 可對照同一來源。展示 5 次另計 US$0.062888，含研究累計 US$3.44568622，餘 US$26.55431378。服務已關閉，啟動新的即時問答需由本機憑證管理工具提供金鑰。研究數據不變。仍待組員複核 24 答、確認實際分工與心得、真人全程演練。

## V23 五頁操作核對

[本輪介面紀錄](../docs/changes/037-lab-ui.md) 整理桌機、觸控尺寸和鍵盤操作。技能可獨立試跑，記憶日誌可展開正式題目。正式八題和先前付費練習的檔案保持原樣。上方 V22 是舊版即時生成的歷史證據。

## V24 新版 GPT 實測與交付

[新版實拍與用量](../release-review/live-gpt/INDEX.md) 記錄一般回答、寫入 L1、重開、無關題未命中及第二題重用。四次呼叫 5,357 tokens，估計 US$0.049288。含兩次展示與研究共 877 次，估計 US$3.49497422。報告第 20、21 頁分別對照兩輪，簡報第 16 頁搭配現場演示，第 20 頁備查。正式組與練習區各自保存 L1。請依[確認清單](確認清單.md)完成核讀、個人資料及彩排。

## V25　同題對照與記憶選法
[事前規則](paired/PLAN.md)　[選取資料與回放](paired/summary.json)　[實作與驗證](../docs/changes/039-paired.md)

報告第 22、23 頁及簡報第 21–23 張。正式組 H01、H03、H04 的檢索回答兩兩相同，讀入記憶共多送 75 個輸入 token。額外十二題中，含正確略過的符合數從 4 到 11。回看舊題 64 題，新法只取用 2 次，不能認定適用於其他任務。新生成 0/72，等待授權。已完成桌機和觸控離線操作，尚待使用者和組員驗收。

## V26　配對回答已完成

[72 份回答](paired/calls/)　[逐筆核讀](paired/A1125525.csv)　[逐題配對](paired/summary.json)　[失敗定位](paired/diagnostics.json)

報告第 24、25 頁與簡報第 17、22–24 張。三組各答對 16/24 次，有據 12/20 次。四題失分有一題缺頁、三題缺句。已核對每筆結算，連同本輪 US$0.54175680 共 949 次 GPT 呼叫，估算 US$4.03673102。正式八題結果保持原樣。桌面和手機均已逐筆比對費用、AI 評語與回答。人工複核、組員資料和真人彩排仍待確認。

## V27　證據摘錄與檢索排名
[原則與順序](retrieval_trial/PLAN.md)　[輸入對照](retrieval_trial/A1125525.csv)　[資料來源與設計](../docs/changes/040-retrieval.md)

開發集的指定證據由 22/33 到 28/33，舊獨立集由 14/20 到 17/20，P 題由 6/10 到 10/10。當時裝置確認逾時，停在生成前。第 26、27 頁說明方法。網站保留正式組與 V26 的 GPT 回放。

## V28　完成 96 次 GPT 配對生成

[四組結果](retrieval_trial/summary.json)　[逐答複核表](retrieval_trial/review/A1125525.csv)　[進度與問題](DEVLOG.md)　[驗證說明](../docs/changes/041-retrieval-results.md)

報告第 28、29 頁與簡報第 17、26–28 張。原版及合併組的正確率為 16/24 與 24/24，有據率為 12/20 與 18/20。兩輪各四題改善，P01 兩輪皆少了支持準備可以附加的引文。合計 96 次，估算 US$0.84557640，歷次累計 1,045 次 US$4.88230742。這是已知案例的 AI 初判。待人工確認與真人彩排，未更新正式八題。

## V29　新題檢索與生成進度

[十二題規則](fresh/PLAN.md)　[輸入清單](fresh/A1125525.csv)　[逐句比對](fresh/diagnostics.json)　[重現說明](../docs/changes/042-fresh.md)

報告第 30 頁與簡報第 29 張。指定文件都在前五篇。原版找齊 8/10 題指定詞句，合併組 9/10。裝置授權逾時，GPT 生成 0/96，尚無這批新題的回答與評分。前一輪 P 題成績和正式八題未變。

## V30–31　外部記憶 V3

先做[歷史回放](memory_v3/A1125525.csv)，再用 T 題生成 72 答。三組各 24/24 正確、20/20 有據。混合組相對無記憶組，14 對加了提醒，10 對輸入相同，全數持平。條件策略無人取用。75 次共估 US$0.635616，累計 1,120 次 US$5.51792342。另增八項 V3 測試。正式八題與原網站未改。

[盲評表](memory_v3/review/A1125525.csv)　[逐答比較](memory_v3/pairs.csv)　[兩兩對照](memory_v3/pairs.json)　[逐條成績](memory_v3/summary.json)　[實驗歷程](DEVLOG.md)　[變更紀錄](../docs/changes/044-memory-results.md)

## V32　完整證據的壓力測試

[核讀表](memory_hard/review/A1125525.csv)　[原文](memory_hard/coverage.csv)　[逐答結果](memory_hard/pairs.csv)　[事後分析](memory_hard/placement.csv)　[更新記錄](../docs/changes/045-memory-hard.md)

C 組 72 答全部生成，三組各 24/24 正確、20/20 有據。原始對照已滿分。上輪未觸發的條件策略本輪在混合組出現十次。新費用約 US$0.77，累計 US$6.29。另加五個離線測試。組員人工評閱未完成。

## V33　四款 GPT 配對與成本

[匿名核讀](memory_cost/review/A1125525.csv)　[逐答得失](memory_cost/pairs.csv)　[結果](memory_cost/summary.json)　[計價](memory_cost/README.md)　[更新紀錄](../docs/changes/046-memory-cost.md)

本批 192 答已結算，估算 US$0.63379114。累計 1,384 次約 US$6.92547416，未結算為零。第 17 張結論與 37–39 張備用頁對應報告第 38–40 頁。Terra 關閉記憶與 Astra 同分，作答費低 88.9%。Luna 的內容正確數未提高，有據少一答。既有八題維持原模型及分數。AI 初判仍待組員複核。

## V34　持續學習曲線

[研究版與回放](memory_v4/README.md)和[配對紀錄](memory_v4/contrasts.csv)。Terra 累積練習 0、10、25、50、100 題後，D 組有據數依序為 8、8、8、6、8，分母各 20。另批終驗 A、B、C 各 12/20，D 為 8/20。沒有觀察到穩定增益。保留原版。人工核讀、新版講稿試講及爭議檢查見[確認清單](確認清單.md)。

## V35　完整證據與驗證題

[V5](memory_v5/README.md)、[事前判準](memory_v5/PLAN.md)、[選擇與退回](memory_v5/decisions.csv)。終驗四組有據數為 16、12、20、15，各 20 答。固定新檢索找回 Y08 與 Y10。學習組未改用新策略，未觀察到穩定進步。人工複核、彩排待確認。

## V36　逐題檢索

見[說明](memory_v6/README.md)、[結果](memory_v6/summary.json)、[文件夾](../review/v37/desktop-home.png)、[快照操作](../review/v37/desktop-route.png)。報告 52–57 頁，簡報 17、50–56 張。136 新題，1,345 次 Terra 呼叫，估 US$1.384226。專題累計 5,008 次，估 US$10.38134376。D 固定組 16 降至 12，終驗 16 / 20，不能證明穩定進步。S02 格式誤判另計。主站保留原搜尋、兩技能與正式八題，V6 只供研究重播。

## V37　文件搜尋介面

[操作與測試](../docs/changes/050-library.md)記錄新版文件夾、目錄、模式選單與驗證範圍。V6 的研究結果不變，畫面待本人確認。


## V38　證據定位與前後對照

見[檢查結果](../docs/changes/051-reading.md)和[操作卡](presentation/DEMO.md)。報告第 58 頁、簡報第 2、4、50、53、55、56 張。現有 V6 紀錄可切換 96 組前後對照。此版未新增模型費用，待本人確認畫面及組員核讀。
