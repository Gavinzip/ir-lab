# IR Lab｜資安文件 AI 搜尋與外部記憶

**[期末報告 PDF](study/report/A1125525.pdf) · [給 AI 讀的報告全文](study/report/A1125525.md) · [Canva 簡報](https://www.canva.com/d/EBu3wN8VP0iw6WJ) · [簡報 PDF](study/presentation/A1125525.pdf) · [可編輯簡報](study/presentation/A1125525.pptx)**

期中完成了 980 頁資安技術手冊的搜尋引擎。期末讓使用者用英文提問，從回答點回引用的原句，並研究一件事：把上一題的回饋寫成策略，下一題能不能答得更好？

## 組員第一次打開

| 想做什麼 | 直接開這裡 | 建議先看 |
|---|---|---|
| 看實際操作 | [桌機 63 秒](demo/questions.mp4) · [手機模擬 24 秒](demo/questions-mobile.mp4) | 桌機 00:17 封包圖，00:44 Zenmap，00:55 核對 D557 |
| 理解研究 | [60 頁報告](study/report/A1125525.pdf) | 第 1 頁結論，14–17 頁正式實驗，52–58 頁 V6，59–60 頁目前產品 |
| 準備上台 | [逐頁講稿](study/presentation/講稿.md) · [現場操作卡](study/presentation/DEMO.md) | 主講 1–17，16 示範，57–58 補充個人化探索。其餘供答辯 |
| 了解每次修改 | [逐次索引](docs/ITERATIONS.md) · [研究日誌](study/DEVLOG.md) | 從最近的 052–059 看起。保留失敗實驗、修正與限制 |
| 分工與核讀 | [小組確認單](study/確認清單.md) · [分工](study/reflection/分工.md) · [八題證據](study/review/official/A1125525.pdf) | 先看原文，另存[正式 24 答](study/runs/official/review.csv)再填。每人確認自己的心得 |

這是 **2026-12-30 組內核讀版**。GitHub 與 Canva 有各自的存取權限。ZIP 解壓後即可讀報告、看錄影和簡報，不需要金鑰。若 GitHub 無法直接預覽影片，請下載後播放。

## 研究結論與展示界線

- **正式實驗**用 GPT-6.3 Astra。M1 直接回答、M2 檢索加技能、M3 再加記憶，三組各答對 6/8。M2、M3 在六道可答題各有 4/6 同時答對、引用合法且獲原文支持。這是 AI 初判，人工複核進度見[核算結果](study/records/official-review.json)。
- **兩個技能**由[路由](code/study/skill_router.py)依題意選擇。[一般題](code/study/skills/evidence-based-answering/SKILL.md)核對必要事實，[比較題](code/study/skills/evidence-based-comparison/SKILL.md)分別查雙方條件。策略由[記憶模組](code/study/memory.py)保存。歷史 Gemma 初版和後續 V3–V6 均有獨立資料。
- **Terra 研究版 V6**記錄不同檢索方法的成敗。終驗 20 份可答回答中，固定整句摘錄有 18 份有據，自動選法與原版各 16 份。個別題會改善，也會退步。詳見[原始摘要](study/memory_v6/summary.json)。
- **目前的探索推薦**記住同一瀏覽器最近 30 筆興趣線索。具備授權與合適來源時，Terra 根據去識別化摘要和公開摘錄產題，本機重新檢索核對。三輪實測有 12 個通過後端查核的候選，前端收錄 3、2、3 次。此結果只證明推薦隨內容改變，無法推論模型愈用愈準。[查核細節](docs/changes/058-terra-explore.md)

## 從解壓目錄或私人庫啟動

使用 Python 3.13、uv 與 macOS 或 Linux。先切換到有 `code` 和 `study` 的根目錄。第一次安裝套件需連網。macOS 可用 `zsh A1125525.command`，或在終端機執行下列指令。

```sh
PYTHONPATH=code uv run --python 3.13 --with-requirements requirements.txt python -B -m study.launch
```

打開 <http://127.0.0.1:5098/>，按 Ctrl+C 停止。選「找文件」搜尋 `packet diagram`，開第一篇、回首頁，再搜 `Zenmap translations`。在「探索記憶」檢視或清除紀錄。選「問 AI」可查來源，展開已儲存回答看 Clear 和 Apply 的比較，點五色排名和引用核對原文。顏色對應這次排名，相似度用於排序。

預設不啟用付費功能。無金鑰、額度不足或證據未通過時，推薦使用 27 題精選，無法即時生成新題。現場使用的型號是 `gpt-6.1-terra`。僅限有獨立授權者透過本機憑證管理器提供 `OPENAI_API_KEY`、`IR_MODEL` 與 `IR_USD_LIMIT`。啟用後搜尋也可能觸發付費產題。不同電腦不共用帳本，專題原先的總額不會自動同步。請勿把金鑰寫入檔案或貼給組員。

## 給接手的 AI

先讀 [報告原文](study/report/A1125525.md) 和 [最新迭代](docs/ITERATIONS.md)。要核對正式數字，讀 [評分定義](study/SCORING.md)、[正式題與逐答紀錄](study/runs/official/) 和 [研究狀態](study/STATUS.md)。核對產品則讀 [Flask](code/app.py)、[問答](code/study/web.py)、[推薦](code/study/explore.py) 和 [前端排序](code/static/interests.js)。`final/` 是初版稽核資料。過往介面只供查證當時研究。檔名相同時以目錄區分。

可直接交給組員的 AI：

> 請先讀 README.md、study/report/A1125525.md、docs/ITERATIONS.md 與 study/確認清單.md。用繁體中文整理期中到期末的差異、兩個技能、三種記憶用途與實驗限制。每個數字附檔案路徑及題號或頁碼。分開列出 AI 初判、人工複核與尚缺資料。不要改寫凍結結果、代填人工判定或呼叫付費服務。

## 離線重現

套件安裝後用下列指令。第一行跑現行網站測試，再以原始鎖定模組重算歷史紀錄，完整執行需要數分鐘。後兩行需要 Node.js 22.12 以上。全部只讀現有紀錄。進一步說明見[實驗手冊](study/README.md)。

```sh
zsh study/production/check.sh
node review/interests/order.mjs
node review/terra/verify.mjs
```

來源為[期中專案](https://github.com/AnnaHung306/search_engine/tree/a6f3b76b85965f1785b09abac0e1af3a8fe8c17a)及後續本機研究。依[作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789)與[教材](https://elearningv4.nuk.edu.tw/mod/resource/view.php?id=127256)整理，課程連結需要校內帳號。保留核讀所需文件快照與原始網址，請限組內使用。
