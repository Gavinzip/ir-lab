# 046　四款 GPT 重用同一套策略的成本與得失

對應[期末作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§4.2、4.3、6–7、10 及[教材](https://elearningv4.nuk.edu.tw/mod/resource/view.php?id=127256)第 12–24、29–35 頁。這是獨立延伸研究。正式八題、網站、檢索、兩個技能、原始評分和 [V32 壓力測試](045-memory-hard.md) 保留。

## 為何重跑

V32 只測 Astra，對照組已有據 20/20。這次沿用[原始文件定位](../../study/memory_hard/coverage.csv)與三條既有策略，只切換模型及有無記憶。先鎖定[比較規則](../../study/memory_cost/PLAN.md)，四款均重新生成。沿用既有 OpenAI 客戶端及總帳。每款分開記錄避免版本互相覆蓋，先確認八答才擴大。每款 12 題、兩輪、兩組，無失敗。模型和費率對照見[說明](../../study/memory_cost/README.md)與 [OpenAI 標準費率](https://developers.openai.com/api/docs/pricing)。

## 變動與驗證

- code/memory_v3/cost_trial.py 檢查每題的輸入、策略、用量、版本、指紋與唯一代碼。cost_review.py 讀取 AI 初判核算逐對得失、分輪結果、無快取估算與首次建立策略成本。test_cost.py 及 study/production/check.sh 新增五項測試並核對[隱去組別的原答](../../study/memory_cost/review/A1125525.csv)、[逐答結果](../../study/memory_cost/pairs.csv)與[彙總](../../study/memory_cost/summary.json)。
- 比較基準為本批 Astra 關閉記憶。Terra 與 Sol 本來就達標。Luna 加記憶前後皆答對 21/24，有據 17/20 變 16/20。差異集中於 C07 D369、C08 D428、C09 D269 及 D203。C01 D359 兩組同錯。三次變化均未連續兩輪出現。判定理由、爭議及校正費用的方法見[歷程](../../study/DEVLOG.md) V33。
- study/report/A1125525.md 及 PDF 更新導讀並補三頁，study/production/deck.mjs 同步第 17 張與三張備查頁，重製 study/presentation 的 PPTX、PDF 和講稿。README、STATUS、確認清單與 DEMO 更新頁碼及核讀方法。
- 解壓後在根目錄執行 zsh study/production/check.sh，最後檢查 MEMORY_COST_AUDITED。只需本機既有依賴。人工複核及真人試講另列。這批沒有測量未曝光題、跨領域效果或不同模型自行建立策略的能力。
