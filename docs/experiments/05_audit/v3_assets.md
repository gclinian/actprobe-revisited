# 稽核：v3 報告素材（v3_assets：數字 macro 與精簡版主圖）

稽核時間：2026-12-17 19:05–19:20（台北時間，`TZ=Asia/Taipei date`）。受稽核的 commit：`6f10d2a`、`95ae644`、`de67f4f`。

結論：**通過**。沒有 blocker，沒有 major；有 6 個 minor（見第 4 節），都可以在圖說或使用 macro 時處理。

## 1. 數字 macro（`docs/report/v3_numbers.tex`、`docs/poster/v3_numbers.tex`）

全部比對都用我自己另寫的程式（只用 Python 標準函式庫），不呼叫受稽核的程式碼：

- **逐行比對**：我的程式用 regex 解析 `.tex` 的每一行 `\VthreeDef`，再從兩張表（`main_table.csv` 482 列、`official_table.csv` 260 列）依 unit 欄重新格式化（AUROC 用 `'%.1f' % (100*x)`；差值帶號、數學模式；比例是百分比一位小數加 `\%`；計數整數、千分位 `{,}`；標準化距離三位小數、不乘 100；殘差用科學記號；第二階段的 log loss／Brier／BCE 三位小數、ms 一位小數、epoch 與 count of 15 整數）。結果：預期 3,319 個 macro，檔案中 3,319 個；缺少 0、多出 0、內容不同 0。沒有區間或沒有單一整數計數的列只定義存在的欄位（缺少／多出都是 0 即證明這點）。
- **兩份相同**：`cmp` 確認報告與海報兩份逐位元相同；在乾淨 clone 中刪掉兩份後重跑 `python3 -B complementarity/scripts/v3_report_numbers.py`，輸出與 tracked 檔逐位元相同；`--check` 回傳 0。
- **進位**：我列出兩張表所有 AUROC／比例欄位在一位小數點數時「十進位字串 half-even」、「十進位字串 half-up」與「double 的 `%.1f`」三種規則不一致的值，只有一個：`S-SEEN-POOL-S2` 的 value = 0.1645（half-even 與 double 都給 16.4，half-up 給 16.5）。macro 是 `$+16.4$`，與 `summary_values.json` 的規則一致。
- **與 `summary_values.json` 比對**：全部 482 個 id 的 `pts`（與 `pct`）字串：一位小數的 845 個值逐字相同；兩位小數的 175 個值（S 區塊的點數、比例的百分比）四捨五入到一位後差距都 ≤ 0.05，正負號一致。不符 0。
- **與 `summary.md` 比對**：從表格列解析出 30 個 id、90 個點數值（值與區間兩端），全部相同；另抽查內文中的 `B-c25-LOWMIS-D` +9.3 [−3.5, +20.5]、`A-c13-R-M4` +3.4、`A-c25-R-M4` +7.5、`B-c25-D-NPAIRS-POS/ZERO/NEG` 296／90／124、`B-c25-LOWMIS-QUADS` 706、`B-c25-LOWMIS-LOST-PAIRS` 183，都相同。
- **N 區塊**：35 列 `N-*` 依 `source_selector` 找到 `official_table.csv` 的列，值、區間、pairs、scenes、tasks 全部相等。
- **符號與格式**：四捨五入為 0 的差值保留原始符號（例如 `A-c25-K` 上界 `$+0.0$`），剛好為 0 的值是 `$0.0$`（`B-c25-M6-D`、`S-UNS-SAME-S2`）；`P2:D-B7-ii` 是 `$0$`；計數有千分位（`26{,}062`）；距離沒有乘 100（`B-c25-MIS-A-REV` 0.577）。
- **LaTeX 測試**：把 `\input{v3_numbers}` 加在真實的 `main.tex` 與 `poster.tex` 導言區之後（兩者各自的 `\ci`、字型、hyperref／unicode-math 設定都保留），用 tectonic 編譯一份印出 68 個 id（依格式分組隨機抽樣，再加關鍵 id）、共 167 個 macro 輸出的測試文件，另在 `\caption` 中用 `\Vci`。兩份都編譯成功；pdftotext 的結果與我從 CSV 推出的文字逐行相同（167/167，兩份都是）。報告版 `\ci` 的 `\scriptsize` 區間在 600 dpi 圖上檢視正常。
- **錯誤 id 會停止編譯**：在兩種導言區各做 6 個負面測試（`\Vci{A-c13-KK}`、`\V{A-c13-OWN-M44}`、沒有區間的 `\Vci{B-c25-D-NPAIRS-POS}`、沒有單一計數的 `\Vnp{S-SEEN-POOL-MEAN}`、沒有區間的 `\Vlo{P2:C-25-M4-le2}`、大小寫錯誤的 `\V{A-c13-k}`），12 個全部以 exit code 1 結束，訊息是 `Package v3numbers Error`。

## 2. 精簡版主圖

- **在 server 的乾淨 clone 重跑**：在 `$COMP_WORK/audit_tmp/v3_assets/` 從 mirror clone（`de67f4f`），執行 `v3_report_figs.py` 兩次。兩次輸出 7 個檔案彼此逐位元相同，也與 tracked 的 `audit/results/final_1223_v3/report_figs/` 逐位元相同；三個 PDF 與 `docs/report/fig/`、`docs/poster/fig/` 的副本逐位元相同（本機與 mirror 兩邊都比過，sha256 一致）。mirror 沒有被改動。
- **尺寸與字型**：PDF 頁面 495 pt 寬（6.875 in），高 158.4／180／187.2 pt（2.2／2.5／2.6 in）；PNG 1375 × 440／500／520 px（200 dpi，同尺寸）。PDF 沒有日期欄位，字型都內嵌（DejaVu，CID TrueType）。我另寫了一個傾印程式，把受稽核程式的 `save()` 換掉，讀出每個 artist：所有文字的字級最小 6.5 pt、最大 7.5 pt；文字之間的外框重疊 0 處；超出畫布的只有 fig_v3_safe 的 y 軸標籤（外框左緣 −0.013 in，600 dpi 檢視字形沒有被切到，見 minor 5）。
- **values.json 與表**：83 個項目中有 table_id 的 72 個，對 `main_table.csv` 比 value、lo95、hi95、n_pairs 共 199 個數字，全部相等。其餘 11 個：panel (c) 的 5 個比例我用 `safe_by_task.csv` 重算（336/1549、589/1549、49/673、429/954、525/954），全部相同；worked example 的 10 個 M4 分數與 `example_two_scenes.csv` 相同；我自己由 comparison 列重算 Peer：in_peer 的 16 對中 h = 1 的有 12 對，Peer = 12/16 = 0.75，Own = 1，R = 0.25，與圖相同。
- **畫出的值（不是 values.json，而是從圖的 artist 直接讀出）**：fig_v3_safe 16 列（每列柱高與誤差線兩端）32 項全部等於表；fig_v3_replacement 12 列（Own／Peer 的點與區間）24 項全部相等，印出的 R 與 K 文字 8 個與表四捨五入後相同；fig_v3_visual 26 列（N-A、B 的四種條件、錯配距離、D）52 項全部相等。每張圖比對都超過 15 個值。
- **畫出的列的狀態**：都是 exploratory（v3 規格或第二階段 addendum 事先固定）；沒有畫任何 not pre-specified 的列。
- **內容與措辭**：fig_v3_visual (b) 的三種人為條件都標 †，底部有「† built with true outcomes; not deployable」；(d) 在 c = 25 低錯配那一列寫了「mechanism not judged」，而且程式斷言 `B-c25-LOWMIS-D` 的區間包含 0（−3.5 到 +20.5）。圖中沒有「visual gain」、「sees the failure」、因果或 overturned 之類的字；K 只寫成 `K = R(M7) − R(M4)`。S 圖只畫 rollout 重抽、任務固定的區間，沒有混入任務層級的區間。A 與 B 不在同一張圖中相加或比較。顏色是 Okabe–Ito，與 `figures/` 的三張圖一致；c = 13／25 同時用形狀（方塊／圓點）區分。
- **樣本數**：fig_v3_replacement (b)(c) 標題有 26,062 pairs / 480 scenes 與 15,466 / 340（與 `A-c13-K`、`A-c25-K` 相同）；fig_v3_visual (a) 1,190 / 188 與 815 / 151、(b) 816 / 106 與 510 / 73、(d) 低錯配 542 / 87 與 327 / 56，全部與表相同。

## 3. 其他

- 新檔案（兩個 script、`.tex`、`values.json`、`report_assets.md`）沒有主機名、絕對路徑、使用者名稱或 e-mail。`v3_numbers.tex` 的註解中有「RTX 3090」，是 `official_table.csv` 與 `main.tex` 中已公開的 GPU 型號，不是個別硬體的識別碼。
- `report_assets.md` 的描述與實際相符（字級 6.5–7.5 pt、進位規則、檢查項目、各圖的 id）。

## 4. Minor

1. fig_v3_safe 的 (a)(b) 沒有樣本數；Seen 與 Unseen 的 pooled／same-task 配對數（例如 split 0：4,644／270 與 5,525／1,549）只能放在圖說（可用 `\Vnp{S-SEEN-POOL-S0}` 等）。
2. fig_v3_visual (d) 的標題只寫了低錯配一半的配對／場景數；「all B pairs」與 (b) 相同（816 / 106、510 / 73），但 (d) 本身沒寫，圖說要交代。
3. fig_v3_replacement (a) 沒有標示 × = 失敗、○ = 成功、灰色 = excluded（不在 E 中）；k 是同一起點中其他可用的執行（在本例中都是成功），圖說需要說明。
4. fig_v3_visual (a) 的列標籤只有 M6 − M4、M7 − M6、M7 − M4，沒有 first image／continued vision／total vision 的名稱；圖說要定義。
5. fig_v3_safe 的 y 軸標籤貼齊畫布左緣（外框 −0.013 in），目前沒有字形被切掉，但沒有留白。
6. `\Vci` 用在第二階段的 epoch 列（`P2:C-25-*-bestepoch`）會把 min／max 印成區間樣式；`S-UNS-W-*`、`A-c1-*-STAC`、`A-c1-R-SAFE`、`B-c{13,25}-M6-D` 的區間在表中就是退化的（上下界等於值）。這些列應該用 `\V`。另外 `S-SEEN-POOL-S2` 是唯一的進位 tie：表中兩位小數的 `value_pts` 是 16.45，macro 是 16.4（half-even，與規則一致），讀者可能會以為應該是 16.5。
