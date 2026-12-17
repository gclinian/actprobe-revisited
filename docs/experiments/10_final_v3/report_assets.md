# v3 報告與海報的素材：數字 macro 與精簡版主圖（Y6）

**地位：探索性（exploratory）。** 本頁說明報告（`docs/report/main.tex`）與海報（`docs/poster/poster.tex`）改寫時用的兩樣素材。素材只從兩張已驗證的結果表讀數字，不新增任何分析；圖中與 macro 中的每個數字都能回推到表中的一列。本頁刻意不寫任何結果數字，數字一律用 id 查表。

## 1. 數字 macro：`docs/report/v3_numbers.tex`（與 `docs/poster/v3_numbers.tex` 逐位元相同）

- **產生方式**：`python3 -B complementarity/scripts/v3_report_numbers.py`（只用 Python 標準函式庫，本機即可執行，輸出固定）。來源是 `audit/results/final_1223_v3/main_table.csv` 的每一列（id 照原樣）與 `complementarity/results/09_phase2_summary/official_table.csv` 的每一列（id 加前綴 `P2:`）。檔頭記錄兩個來源檔的 sha256；每個 id 的第一行附上 quantity、unit 與 status 的註解。
- **用法**：在導言區 `\input{v3_numbers}`（`\ci` 必須先定義；報告與海報各自的 `\ci` 都已測過）。
  - `\V{id}`：值；`\Vlo{id}`、`\Vhi{id}`：95% 區間的兩端；`\Vci{id}`：值後接 `\ci{lo}{hi}`，與報告現有寫法相同。
  - `\Vnp{id}`、`\Vns{id}`、`\Vnt{id}`：配對數、場景數、任務數（只在該格是一個整數時才有）。
  - 未知的 id、或該列沒有的欄位（例如沒有區間的列用 `\Vci`）會以 `\PackageError` 讓編譯失敗，打錯字不會默默印出空白。
- **格式**（依 unit 欄決定；第二階段表另看 quantity 欄）：AUROC 水準是點數（× 100、一位小數、不帶正負號）；AUROC 差值是帶正負號的點數（數學模式，`$+x.x$`、`$-x.x$`；四捨五入成 0 的值保留原始值的符號，剛好為 0 才不帶號）；比例是百分比、一位小數（帶 `\%`）；計數是整數，千分位寫成 `{,}`；標準化距離與其差值是三位小數、不乘 100（差值帶號）；恆等式殘差等極小的驗收值用科學記號；第二階段的 Brier／log loss 是三位小數、延遲（ms）一位小數。
- **進位規則**：每個數字只進位一次，從 CSV 的原始字串讀成 double、乘上倍數後，以 `decimal` 模組做 half-to-even。這就是 `v3_summary.py` 寫出 `summary_values.json` 的規則（Python 的 `'%.nf'`）。注意：直接對十進位字串進位，在剛好的 tie 會不同，所以不採用。
- **程式內的檢查**（任何一項不符就停止）：`summary_values.json` 每個 id 的 points、0–1 文字與百分比字串都與本程式的進位逐字相同；main_table 的 N 區塊每一列都與 `source_selector` 指名的 official_table 列逐字相同，產生的 macro 也相同；official_table 預先格式化的 `*_pts` 欄都與本程式的進位相同。
- **自我測試**：`--check` 用第二條獨立的路徑（`csv.reader` 依欄位位置讀取、`'%.nf'` 格式化、另寫的 unit 對照表）重新推出每一個 macro 並逐一比對，同時確認兩份檔案相同而且不是過期的。另在暫存目錄用 tectonic 編譯兩份測試文件（分別用報告與海報的 `\ci` 與字型設定），印出 37 個 id、涵蓋每一種格式的 macro；pdftotext 的結果與直接從兩張 CSV 重讀的值逐行相同。未知的 id（`\V`、`\Vci`）與沒有區間的 `\Vci` 三個測試都讓編譯失敗。

## 2. 精簡版主圖：`audit/results/final_1223_v3/report_figs/`

- **產生方式**：在 server 的 mirror 執行 `$COMP_PY -B complementarity/scripts/v3_report_figs.py $COMP_WORK/out/final_1223_v3/report_figs`，再以 `bash complementarity/tools/fetch_v3.sh report_figs` 取回。只讀 tracked 檔案。PDF 不含建立日期；連跑兩次的輸出逐位元相同。三個 PDF 另複製到 `docs/report/fig/` 與 `docs/poster/fig/`（逐位元相同）。
- **版面**：寬度固定 6.875 in（報告的全文寬），字級 6.5 到 7.5 pt（程式內檢查沒有小於 6.5 pt 的字），色盤與 `figures/` 的三張圖相同（Okabe–Ito）。圖中沒有標題與註腳，政策、輸入、cutoff、配對與狀態由 LaTeX 圖說交代。
- **檢查**：每個畫出的數字都記在 `values.json`（main_table 的 id，或來源檔與選取條件）；程式內斷言畫出的值等於表中那一列，印在圖上的點數字串等於 `v3_numbers.tex` 的同一個 macro。
- **`fig_v3_safe`（RQ1，6.875 × 2.2 in）**：(a) Seen、(b) Unseen 任務，三個 split 與平均的 Δ = SAFE-LSTM − STAC-Single（點數），Pooled 配對與同任務配對並排，誤差線是表中的 95% 區間（rollout 重抽、任務固定）：`S-{SEEN,UNS}-{POOL,SAME}-{S0,S1,S2,MEAN}`。(c) 每個 split 的 Unseen 同任務配對由哪些任務組成（比例與配對數，來自 `safe_by_task.csv`；SAFE task 5 以深色標出並對照 `S-UNS-T5-SHARE-S0`、`S-UNS-T5-SHARE-S1`），右欄印出該 split 的同任務 Δ（`S-UNS-SAME-S0..S2`）。
- **`fig_v3_replacement`（RQ2，6.875 × 2.5 in）**：(a) 分析 A 的真實示例（`A/example_two_scenes.csv`：KITCHEN_SCENE3 的兩個起點、M4 training seed 0 的分數、Own 的箭頭與 16 組 donor pair 的細線）；(b) c = 13、(c) c = 25：M4、M6、M7 的 Own 與 Peer（`A-c{13,25}-{OWN,PEER}-{M4,M6,M7}`），每個監控器下印 R（`A-c{13,25}-R-*`），面板下印 K（`A-c13-K`、`A-c25-K`）。
- **`fig_v3_visual`（RQ3，6.875 × 2.6 in，四個面板一列）**：(a) 自然輸入、場景內的 M6 − M4、M7 − M6、M7 − M4（`N-A-{13,25}-wi-*`）；(b) 分析 B 的 M7 四種條件（`B-c{13,25}-{ORIG,MATCH,REV,SHARED}`），用真實結局建立的三種條件標 †；(c) 錯配檢查（`B-c{13,25}-MIS-{A,P}-{MATCH,REV}`）；(d) D 的全部配對與低錯配一半（`B-c{13,25}-D`、`B-c{13,25}-LOWMIS-D`），c = 25 註明 mechanism not judged。
- 這三張圖與 `audit/results/final_1223_v3/figures/` 的三張主圖畫的是同一批已驗證的數字，只是改成點數、去掉長標題與註腳，並縮成報告的版面大小。
