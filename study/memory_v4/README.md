# V4 研究版　只用 Terra 的持續學習實驗

先讀 PLAN.md，再看報告第 41–45 頁或 study/DEVLOG.md 的 V34。這是獨立的批次研究與可回放命令列，沒有改動正式網站、既有技能或八題成績。正式站的記憶仍由原方案管理。所有新生成、反思與 AI 初判都只用 gpt-6.1-terra。B 組的 V3 文字是歷史固定材料。

## 組員如何重現

依 study/README.md 建立環境。在解壓根目錄使用下列命令。預設不連線、不讀 API 金鑰、也不重新付費。W 可選 0、10、25、50、100，Z 限最後一版。

```sh
zsh study/production/check.sh
export PYTHONPATH=code
uv run --offline --with-requirements requirements.txt python -B -m memory_v4.audit --stage 50 --pair W04 --turn 1
uv run --offline --with-requirements requirements.txt python -B -m memory_v4.audit --stage 100 --pair W04 --turn 1
uv run --offline --with-requirements requirements.txt python -B -m memory_v4.audit --stage 100 --pair Z09 --turn 2
uv run --offline --with-requirements requirements.txt python -B -m memory_v4.audit --stage 25 --question "How often is a new version usually released?"
```

第一個命令最後應顯示 MEMORY_V4_CURVE_AUDITED。第二類命令回放四組實答，依序顯示方法、策略代碼、檢索設定、正確、有據及原因。第三類輸入新問題只會用該快照在本機選記憶、排名及摘錄，不會生成新回答。指定早期階段即可回到舊狀態，不會覆蓋其他快照。研究程式在 code/memory_v4。trial.run 接受已授權的專案用戶端，無參數時只驗證本地回應。請保留原始鎖定資料和組員另存的核讀副本。

## 從回答回查依據

| 檔案 | 用途 |
|---|---|
| locked.json、new.tsv | 設定指紋、順序與新題。舊題來源見 bank.py。來源代碼的原文可查 data/index-v8.1.json.gz 對應位置及 sources.json。 |
| stage10、25、50、100 的 JSON | 每批練習經驗、提案、被拒原因、每種檢索設定的完整命中數、驗證配對及新狀態。 |
| checkpoints.json | 五個時間點使用的記憶和檢索策略。bank 內的 candidate 是生成時通過初篩的紀錄，最後採用、試用、保留或撤回依 decisions.csv 及當期 state 判斷。 |
| decisions.csv | 每個階段的策略變動，tested 只計輸入不同的驗證題。keep 沿用舊版，trial 試用，promote 晉級，rollback 拒絕新版。沒有可測差異不算進步。 |
| review/A1125525.csv | 打亂組別的核讀表。先另存，核對所有必答項、引文、格式及拒答，填 human_correct、human_grounded、human_note、reviewer。缺資料題有據留白。不要先看組別結果。 |
| pairs.csv、contrasts.csv | 以 code 連回原答。key 對應 calls 下的作答。AD 表示 D 減 A，changed 為請求是否不同。原始引用和摘要指紋見 episodes.json，再以 evidence 查 sources.json。 |
| calls、requests.json | 原始回答、反思、評分及用量。judge 欄空白代表直接按拒答規則處理。相同題、相同證據及完全相同答覆共用一次評語。 |
| summary.json、posthoc.csv | 按階段重算計分。事後診斷比較六種設定的文字定位，不提供給模型，不選擇最佳測試版本。 |

每次有據分數必須同時通過內容、支持及格式。自動評分者看原題、原答與摘錄，未附網頁標題與參考答案。這可能低估靠標題辨認的回答，亦可能接受不完整答案。組員應獨立核對。完整定位指事先指定的字串都在摘錄內，T 組只檢查文件。近義句或替代來源可能給出相同資訊。代碼和定位命中都不能單獨證明有據。

費用以 [OpenAI 標準短上下文費率](https://developers.openai.com/api/docs/pricing) 與 usage 估算。每百萬 token 一般輸入 US$1，快取輸入 US$0.05，輸出 US$5。一般輸入數已扣除快取。nanousd 除以十億得到美元。每組只列作答費，總成本另計學習、反思、驗證及判讀。不包含人力、設備及歷史材料的既有成本。
