# IR Lab｜資安文件問答與外部記憶

GPT 實驗核讀版。請先讀 study/report/A1125525.pdf。可編輯文字在同目錄的 Markdown，逐輪問題、假設、改動、失敗、數據與決策見 study/DEVLOG.md。study/presentation 內有簡報、逐頁講稿、技術附錄及展示腳本。study/reflection 是個人心得草稿，需作者自行確認。評分對照與來源在 study/PLAN.md。歷史模型實測為 Gemma 4。四款 GPT 已完成初期十批實驗與後續研究。正式八題使用 gpt-6.3-astra。先核對 study/runs/official/review.csv 的 24 答。組員人工複核、實際分工、個人心得與現場演練仍需確認。

現行流程見主報告第 11 頁與簡報第 11 頁。歷史版頁碼請對照[研究附錄](report/appendix/A1125525.pdf)及[舊簡報](https://github.com/Gavinzip/ir-lab/blob/d5e2b34dac4166b960568db95c9534728e9ea177/study/presentation/A1125525.pdf)。上台請用[現行操作卡](presentation/DEMO.md)。早期實測見研究附錄第 21 頁。解壓後從 release-review/live-gpt/INDEX.md 開啟 12 張實拍與原始紀錄。組員核對事項集中在 study/確認清單.md。

## 目前使用方式

[組員首頁](../README.md) 收錄 Canva、報告、錄影、啟動方式與離線重現。現行首頁只保留「問 AI」「找文件」及個人化探索。請看[操作卡](presentation/DEMO.md)和[逐次變更](../docs/ITERATIONS.md)。下文的舊選單、實驗指令、模型選擇與費用屬於當時的研究環境。避免將歷史批次指令當成啟動方式。

## 歷史研究環境與舊頁碼

歷史版頁碼請對照[研究附錄](report/appendix/A1125525.pdf)及[舊簡報](https://github.com/Gavinzip/ir-lab/blob/d5e2b34dac4166b960568db95c9534728e9ea177/study/presentation/A1125525.pdf)。上台請用[現行操作卡](presentation/DEMO.md)。

## V38　核對同一題的兩份回答

在首頁點「學習前後對照」，可選 12 題、4 個練習後階段和 2 輪。先選 R01 點 D264，再選 R04 點黃色差異列，按 Esc 回到原題。記錄和引用皆可離線核對。選「文件問答」的比較題、M3 和「只看檢索」，逐格查看本次技能與記憶。見[操作卡](presentation/DEMO.md)、[修改與驗證](../docs/changes/051-reading.md)。

## V36　檢索方法能靠經驗選得更準嗎？

從首頁「檢索實驗」進入 V6。請看[重播與核讀](memory_v6/README.md)、[歷程](DEVLOG.md)、報告第 52–58 頁與簡報第 17、50–56 張。Terra 共 1,345 次。固定測試自動組由 16 / 20 降至 12 / 20。另批終驗 16 / 20 與原版相同。格式誤判見敏感度分析。解壓根目錄執行 zsh study/production/check.sh，末行應為 MEMORY_V6_CURVE_AUDITED。另存 study/memory_v6/review/A1125525.csv 核讀。

## V35　同一款 Terra 能靠使用經驗持續改善嗎？

[研究版說明](memory_v5/README.md)、[實驗歷程](DEVLOG.md) V35。報告第 46–51 頁及簡報第 17、45–49 張。148 道新題，1,233 次 Terra 呼叫。終驗中原版 16/20、固定 V4 12/20、固定新檢索 20/20、學習組 15/20。學習組沒採納新提案，不能將分數波動視為學習。先另存 study/memory_v5/review/A1125525.csv，進行獨立人工確認。解壓根目錄執行 zsh study/production/check.sh，此階段檢查顯示 MEMORY_V5_CURVE_AUDITED。

## V34　練習一百題後，回答有進步嗎？

報告第 41–45 頁、簡報第 40–44 張。[V4 回放與核讀方式](memory_v4/README.md)及[實驗歷程](DEVLOG.md)。本次僅用 Terra，正式八題與兩個技能完整保留。學習回答與檢索的 D 組有據率從 40% 降到 30% 後回到 40%，另批終驗落後無記憶組 20 個百分點。這是 AI 初判。先另存 study/memory_v4/review/A1125525.csv 進行獨立核讀。在解壓根目錄執行 zsh study/production/check.sh，本階段顯示 MEMORY_V4_CURVE_AUDITED。

## V33　四款 GPT 的記憶效果與費用

報告第 38–40 頁及簡報第 37–39 張。新增 192 答。Terra、Sol 不加記憶就與 Astra 同分，Luna 加記憶未追平。詳見 study/memory_cost/README.md。先另存 study/memory_cost/review/A1125525.csv 獨立評閱，再按 id 查 pairs.csv。解壓根目錄執行 zsh study/production/check.sh，此階段標記為 MEMORY_COST_AUDITED。離線複算不會產生 API 費用。

## V32　高難度新題與記憶配對

前批結果在報告第 35–37 頁及簡報第 34–36 張。十道可答題先查 47 處依據，再加入兩道拒答題。三組各 24/24 正確、20/20 有據，混合組實際加入 22 次提醒，未觀察到分數增益。逐句標記是事後觀察。先看 study/memory_hard/README.md，複製 review/A1125525.csv 進行獨立評閱。此階段檢查標記為 MEMORY_HARD_AUDITED。

## V31　外部記憶 V3 已完成 72 答

報告第 31 至 34 頁、簡報第 30 至 33 張。T 題固定相同檢索與技能，三組各 24/24 正確、20/20 有據。無記憶組已達上限，混合選法實際加提醒的 14 對均持平。三次歸納和 72 答估算共 US$0.635616。正式八題未變。V29 的 N 題檢索研究另列。

先讀 study/memory_v3/README.md。組員請另存 study/memory_v3/review/A1125525.csv 進行盲評，再看 pairs.csv 和 summary.json。study/memory_v3/A1125525.csv 是 V30 舊題回放，切勿混用。解壓後在根目錄執行 zsh study/production/check.sh，T 組階段應顯示 MEMORY_V3_PAIRED_AUDITED。不會呼叫付費服務。

## V29　新題的檢索檢查

報告第 30 頁及簡報第 29 張說明新題進度。study/fresh/cases.tsv 保存 12 個新問題，study/fresh/A1125525.csv 保存鎖定的 96 個輸入位置。指定詞句齊備由 8/10 變為 9/10。裝置授權逾時，尚無本批 GPT 回答與評分。離線檢查不會發出付費請求。

## V28　排名與摘錄配對實測

見報告第 26–29 頁與簡報第 17、25–28 張。額外研究共 12 道已知題、四組各重測兩輪。AI 初判由原版有據 12/20、正確 16/24 升至合併組有據 18/20、正確 24/24。P01 兩輪都答對，但引文未完整支持準備可附加字串。正式八題與網站的 V26 回放不變。

在 study/retrieval_trial 下，A1125525.csv 是 96 份輸入。review/A1125525.csv 才是含回答、實際引用、AI 理由和空白人工欄的複核表，請另存副本填寫。calls 保存逐次紀錄，grades.json 和 summary.json 保存初判與結果。開發集、舊獨立集及定位檢查見 dev.json、independent.json、anchors.json。前次 72 答在 study/paired/A1125525.csv，同一題庫的兩批資料分開統計。

依賴安裝完成後在專案根目錄執行 zsh study/production/check.sh，離線重建 28 種組合與 96 份輸入，核對回傳紀錄並重算評分表。無需金鑰。細節見 docs/changes/041-retrieval-results.md。

## 現行版與凍結版的核算

執行方式請見[根目錄](../README.md)。安裝套件後使用 `zsh study/production/check.sh` 在無金鑰環境驗證現行程式，再於暫存目錄核算原始實驗。程式逐一比對原始協議內的檔案雜湊。正式實驗後改寫的 web.py 使用 V38 所存的原始檔案，排除當時還不存在的 explore.py。不要直接在新網站下執行下面舊版的整批命令。

## 研究期命令存檔


```sh
export PYTHONPATH=code
ir_python() { uv run --with-requirements requirements.txt python -B "$@"; }
shasum -a 256 -c final/protocol.sha256
ir_python code/test_final.py -v
ir_python code/audit_final.py | cmp - final/audit.json
ir_python -m study.test_protocol -v
ir_python -m study.preflight | cmp - study/records/splits.json
ir_python -m study.coverage | cmp - study/records/v2.json
ir_python -m study.coverage --lead | cmp - study/records/v2.1.json
ir_python -m study.routing_eval | cmp - study/records/v3.1.json
ir_python -m study.checks | cmp - study/records/v4.json
ir_python -m study.budget
```

code/qa 與 final 保留 V1 的原始提示、評分、設定、兩份舊技能和實驗資料，只用於離線回放。研究版入口是 code/study，僅讀取該目錄的 context.md、skill_router.py 及 skills 下兩份 SKILL.md。兩組不可混用。data/pages.json 是爬蟲輸出，data/index-v8.1.json.gz 是問答索引，其他題組或索引僅支援原站。V1 舊版安裝與投影片請參考獨立的初版 ZIP。

## 實驗指令與固定順序

下方僅供另外付費重跑，請勿覆寫已凍結的 study/runs。先讀 study/SCORING.md。使用上述 ir_python 函式。init 不會呼叫模型。next 會產生當題尚未記錄的答案。執行前先確認額度。grade 儲存評分，學習期會再呼叫一次反思。每一步都讀回同一資料夾，失敗先看帳本，不會自動切換模型。

```sh
RUN=study/repeat/dev-sol
ir_python -m study.runner "$RUN" init --name dev --model gpt-6.2-sol
ir_python -m study.runner "$RUN" next
```

核讀 RUN 下當題 JSON 的答案與摘錄，另對照 study/data/dev.tsv。grade 使用 --qid 題號、--labels 字串、--feedback 簡短回饋與 --reviewer AI 或 human。按方法順序每組四個 0/1，代表答對、拒答、證據支持、記憶適用，各組用空格分隔。M1 支持欄填 0，未命中記憶時適用欄填 0。學習題讀回 update 後，以同題號執行 approve 或 skip。只有通過程式檢查才會寫入。重複 next 到完成。逐題評分不可共用固定答案。

- pilot 只執行開發前四題。dev 為 40 題，第一至四題學習。四款 GPT 用不同新目錄。選定後另開 ablation 目錄執行 E1–E4。fixed 加 --seed 已凍結的開發目錄，在後 36 題測固定記憶的 M3。
- independent 加 --seed 選定模型的開發目錄，只評估一次 24 題。official 使用獨立新目錄，例如 study/repeat/official，未帶入開發記憶。四題後凍結，保留題不更新。計畫 24 次回答及 4 次反思。
- 完成後以 `ir_python -m study.metrics "$RUN" "$RUN/review.csv"` 從原始紀錄核算並匯出複核欄。省略 CSV 路徑可重算而不覆蓋原表。付費呼叫含錯誤以 study.budget 分組帳本為準。

## 開發與檢核

Reviewer 依老師七項評分逐條核對，找到合併引用、缺頁與策略過度命中。Design 固定檢索結果，分離路由、證據、評分和記憶狀態。Builder 實作研究模組、四個資料分組及本機介面。Auditor 用原始紀錄獨立重算，對照舊雜湊與輸出，執行離線合成案例，並從正常導覽檢查結果。此為開發檢查，人工語意複核另列。

## 後續驗證與複核

- `ir_python -m study.transfer | cmp - study/records/v8.json` 重現三種記憶挑選方法。只讀初版已生成的策略及 40 道開發題，不修改正式 M3。
- `ir_python -m study.test_recovery -v` 驗證中斷、重送、未審先准、預填記憶及替換摘錄。每個題號與方法的呼叫明細存於該實驗的 calls/。若程序意外終止且無法判定是否扣款，保留預留金，不會自動重送。
- `ir_python -m study.baseline_review | cmp - study/records/v10.json` 複核歷史成績。study/review/A1125525.csv 為供組員使用的 24 列核讀表。請在獨立副本中保留人工判定、理由和複核者，避免覆蓋 AI 初判。這與正式 GPT 八題的核讀分開進行。
- `ir_python -m study.test_comparison -v` 檢查配對條件、分母、版本漂移及重用。以上測試的合成輸出只存在隔離的測試環境。

## 比較報表

由下列指令比對所有十批原始實驗與複核表，無需 API。

```sh
ir_python study/production/selection.py | cmp - study/records/v15.json
ir_python study/production/cues.py | cmp - study/records/v16-cues.json
ir_python study/production/results.py | cmp - study/records/results.json
ir_python study/production/results.py --paired | cmp - study/records/paired.json
ir_python -m study.reconcile study/runs/official/review.csv --run study/runs/official
```

也可只傳入一份完整的正式實驗目錄重算 RQ1–3。請勿使用 python -O。匯出時另存 JSON，保留 sources、summary 與 paired_differences 三個欄位。

表格以「前面的方法減後面的方法」顯示，overall 為全組，by_kind 依題型，items 可查單題。net.rate 取值為 −1 到 1，乘 100 為百分點。增減費用 nanousd 除以十億轉為美元。M1 沒有檢索，有據差不適用。固定策略的資料夾至少要同時提供策略來源及受測模型的開發批次。若策略與本模型的凍結內容相同，直接重用後段的 M3，sources 標記 reuse。固定與自學表不得相加計費。實際付費以帳本為準。設計、剩餘工作及分工見 [核對表](STATUS.md)。

## 追加檢查

```sh
ir_python -m study.test_diagnostics -v
ir_python -m study.ceiling --pilot
ir_python -m study.ceiling | cmp - study/records/v12.json
ir_python -m study.overlap | cmp - study/records/v13.json
```

ceiling 只用開發題的既有標註，診斷缺頁、長度和起點。overlap 只輸出不同題組間的配對統計。兩者不產生回答、不更新記憶。逐字片段的可見率與回答正確率請分開報告。

## 集中複核後如何核算

以 UTF-8 匯入 CSV，原始欄位請一律指定文字格式，另存副本。每份回答填人工正確、人工有據、人工理由、複核者四欄，GPT 版對應 human_correct、human_grounded、human_note、human_reviewer。正確與有據用 0 或 1，M1 或語料不可回答的題目須將人工有據留空。未複核的列四欄均留空。請用成員代號，不在理由加入個人資料。人工核讀必須對照實際來源。當內容正確且引用有效、所有重要主張都能從該引用獲得支持，才標示有據。

```sh
ir_python -m study.test_reconcile -v
ir_python -m study.reconcile study/review/A1125525.csv | cmp - study/records/v14.json
```

首版核讀副本改用 `ir_python -m study.reconcile "$REVIEW"`。核對正式表請依[複核程序](review/README.md)使用隔離腳本。以下為原研究環境的指令。GPT 各批使用 `ir_python -m study.reconcile "$REVIEW" --run "$RUN"`，REVIEW 是另存的 CSV 路徑，RUN 是產生該表的實驗目錄。程式只讀取檔案，依題號、階段與方法核對每個原始欄。可調整列序，不能刪減或更改原始資料。輸出列出待核數量、分歧題號及各階段結果。人工分數只在該方法與階段完整填寫後才顯示。

### 完整離線核對
已有 uv 套件快取時在根目錄執行 `zsh study/production/check.sh`。成功時最後一行為 MEMORY_V6_CURVE_AUDITED。此程序只查閱隨附紀錄，不必設定金鑰。十份核讀表的原始欄位會與逐題證據逐一核對。人工填寫請使用個別副本，詳見 study/review/README.md。

### 按題型與技能重新核對
在根目錄使用 `ir_python study/production/diagnostics.py | cmp - study/records/v21.json`。此步驟也包含於完整離線檢查。附錄診斷只檢視已有開發答覆。一般回答至少一次合法引用、比較回答至少兩次，分母排除拒答。次數僅供檢查標註位置，不改動原有判定。正式人工核讀另有不列 AI 分數的 study/review/official/A1125525.pdf，共八頁。若要重製該 PDF，使用 Python、ReportLab 及支援繁體中文的 TrueType 字型，透過 IR_FONT 指定路徑，執行 `python3 -B study/production/review_pages.py`。預設字型為 macOS 的 Arial Unicode。

### 網站即時練習的離線核對
請在根目錄執行 `ir_python study/production/replay_demo.py`。核對本機資料與 2026-12-27 實測的呼叫紀錄，全程不需金鑰。第一輪展示 5 次，詳見報告第 20 頁。再用 `ir_python release-review/live-gpt/replay.py` 核對第二輪 4 次呼叫、同一則記憶的來源和正式檔案摘要。練習記憶依瀏覽器工作階段隔離。請在同一服務與瀏覽器內做完兩題，必要時先記錄第一題結果，換題會更新最近一次回答。重新啟動服務會建立新的工作階段。

## 同題三答與策略歷程

進「實驗中心」開「同題三答與記憶歷程」。正式 A、H 題提供原成績與引用。P01 至 P12 各有兩輪，合計 72 份 GPT 回答。P08 可查兩條策略來源，P11 可查 D217 被截斷的位置。三組均答對 16/24 次，有據 12/20 次。詳見報告第 22–25 頁與簡報第 17、21–24 張。paired-live 存放生成後的實拍，paired-review 保留較早的選法測試。

study/paired 內含事前規則、原答、AI 初判、逐筆核讀表 A1125525.csv 和診斷。人工欄位尚未填寫。額外配對研究與正式 24 答分列。下列檢查已納入 study/production/check.sh，全程不需金鑰，請在根目錄按前文設定 ir_python。統計與逐筆核讀表可從原始紀錄重新計算。

```sh
ir_python -m paired.test_paired -q
ir_python -m paired.analysis | cmp - study/paired/summary.json
ir_python -m paired.review | cmp - study/paired/diagnostics.json
ir_python -m paired.review --csv | cmp - study/paired/A1125525.csv
```

## 交接版的額外檢查

若本機已有 Node.js 22.12 以上、Playwright 與 Chromium，可在無金鑰的展示機啟動網站，另一個終端機執行以下實際瀏覽器測試。僅使用新的測試瀏覽器資料。

```sh
ORIGIN=http://127.0.0.1:5098/ node review/terra/offline.cjs
ORIGIN=http://127.0.0.1:5098/ node review/papers/check.cjs
```

組員 ZIP 包含講稿與兩支現行錄影，和課程繳交容量限制分開。要重建組員版，在根目錄指向全新的輸出路徑，例如 `python3 -B study/production/package.py ../team/A1125525.zip`。歷史期中專屬的報告連結指向當時 GitHub 版本，期中網頁評估輸出保留在原庫。期末原始評分和實驗協議不變。
