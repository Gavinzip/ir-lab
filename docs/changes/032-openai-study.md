# 032　OpenAI 開發集與反思實測

2026-12-26 至 27。依 [規格 §§4.1–4.3、6–7，教材 pp.15–24、29–35](../../study/PLAN.md)、[事前計分](../../study/SCORING.md) 與 [V15 記錄](../../study/DEVLOG.md)。先前只有本機 Gemma 和離線結構測試，無法判斷 GPT 對摘錄、記憶與引用規則的反應。使用已鎖定的 code/study/runner.py，保留每題原始請求摘要、實際回應、判分與更新。四款型號前四題均實測成功，共 64 次呼叫，US$0.150764。新增 study/production/frozen.py 僅供驗證凍結後的研究輸入，不能用於正式組。首批仍使用原程序。詳細計費與判定以各批資料為準。

實驗紀錄頁於 code/app.py 註冊 code/research_view.py，在 code/templates/history.html 和 research_summary.html 分組顯示進度。四組各完成 20 題時從首頁進入回放，四列均顯示 20/40 和已知金額，尚未列出結果排名，1440 像素畫面無水平溢出。使用者尚未驗收。study/production/selection.py 僅在四批齊全後計算排名。選型依據與預先計分限制見 DEVLOG。
