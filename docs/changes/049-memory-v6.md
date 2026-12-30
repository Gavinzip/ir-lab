# V36　逐題檢索與互動搜尋

[課程作業](https://elearningv4.nuk.edu.tw/mod/assign/view.php?id=126789) §§4.2、4.3、6–7、10 與[教材](https://elearningv4.nuk.edu.tw/mod/resource/view.php?id=127256)第 12–24、29–35 頁。正式版本與 [V5](048-memory-v5.md) 保留。V6 是延伸研究。題序、五階段與判準見 [PLAN](../../study/memory_v6/PLAN.md)，問題與修正見 [DEVLOG](../../study/DEVLOG.md) V36。

- code/memory_v6 依序分開題庫、遮蔽、選擇、生成評分、凍結、統計、稽核與測試。study/production/v6_citations.py 僅作事後診斷。解壓後 zsh study/production/check.sh 應至 MEMORY_V6_CURVE_AUDITED。
- code/app.py 串接 code/atlas.py。原搜尋和排序表單仍在，新增本機前十筆預覽與 V6 唯讀比較。新首頁基於既有 base、search 模板，sphere.html、orbit.html、static/atlas.css 及 atlas.js 為自製。七個站點與文件點由現有 data/index-v8.1.json.gz 計算。星軌為本機繪製，沿用原 icon.svg，沒有外部視覺素材。停用動態後保留站點連結。即時預覽失敗會顯示提醒，完整搜尋仍能獨立送出。
- review/v36/desktop-home.png、mobile-home.png 及 desktop-route.png 為正常站點實拍，記錄首頁及 R01，桌面圖用於簡報第 50、53 張。其餘本機 review/v36 下首稿、查詢命中、站點和路徑檢查圖保留為驗收依據，不進網站靜態目錄。新設計待本人驗收。未改動歷史實拍。
- Chromium 桌面 1366×800、短視窗 1024×640、觸控 390×844、減少動態 320×650，從首頁測查詢、原文回程、切換階段、改方法、重播與原搜尋。無實機或獨立審查結論。
