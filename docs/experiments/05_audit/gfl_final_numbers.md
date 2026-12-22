# 訓練輪次與資料量實驗（gf_learning_v1）：寫出的數字與編譯的獨立查核

- 查核者：gflexamnum（獨立查核；沒有參與產生這些檔案，沒有修改任何 producer 的檔案）
- 時間：2026-12-22 18:12（台北時間）
- 對象：`main` 在 `3aeb886` 的狀態。結果資料夾 `complementarity/results/gf_learning_v1/`、`summary_zh.md`、結果資料夾 `README.md`、`docs/experiments/14_gf_learning/README.md`、`docs/experiments/README.md` 的新節、`docs/report/gfl_numbers.tex`（與 `docs/poster/` 的複本）、`docs/report/main_rq4.tex`（建出的 PDF）、`docs/poster/poster_content.json`、`poster_v5.tex`、`poster_v5.pptx`、`docs/研究報告整理_更新版.md`。
- 地位：這是追加的探索性訓練診斷（在所有先前結果之後才提出）的數字查核。本查核沒有讀任何 test 分數檔，沒有執行評估程式；只讀已提交的 csv / json 與文件。

## 結論

**未通過（not_pass）：2 項 major、3 項 minor、4 項 nit。**

所有數字都對：8 項判讀比較、所有水準、差值、置換重複、訓練紀錄與計數，在每一份文件裡都與我從未四捨五入的表四捨五入一次的值相同，判讀與「對照不穩定」也與我依計畫第 5 節的條件自己重算的相同。編譯、巨集與海報的檢查都通過。兩項 major 都是**數字以外的事實句子在 10dda23 / cb69e12 之後變成錯的**（文件寫的檔案狀態已經不成立），各一句即可修正。

## 1. 自己重算的 8 項判讀比較（×100，一位小數，四捨五入一次）

依計畫第 5 節：對照只用置換第 0 組（水準條件：比較用到的每個置換模型組區間下界 ≤ 50；差值條件：置換之下同一比較的區間含 0），讀法用未四捨五入的區間；五組置換中 ≥ 2 組不符合加註「對照不穩定」。我用自己的程式（標準函式庫）從 `perm_replicates.csv` 的水準列與差值列重算。

| 代號 | 估計 [95% 區間] | 第 0 組對照 | 不符合的組數 | 讀法 |
|---|---|---|---|---|
| A-D10 | −3.3 [−7.3, +0.6] | 成立 | 3 / 5（對照不穩定） | 無法區分 |
| A-D100 | −2.8 [−6.8, +1.0] | 成立 | 3 / 5（對照不穩定） | 無法區分 |
| A-DD | +0.4 [−0.4, +1.3] | 成立 | 3 / 5（對照不穩定） | 無法區分 |
| A-OWN7 | 0.0 [0.0, 0.0] | 成立 | 2 / 5（對照不穩定） | 無法區分 |
| A-OWN4 | −0.4 [−1.3, +0.4] | 成立 | 3 / 5（對照不穩定） | 無法區分 |
| B-D25 | −2.9 [−7.5, +1.7] | 成立 | 0 / 5 | 無法區分 |
| B-D100 | −2.8 [−6.8, +1.0] | 成立 | 3 / 5（對照不穩定） | 無法區分 |
| B-DD | +0.0 [−4.8, +4.9] | 成立 | 3 / 5（對照不穩定） | 無法區分 |

全部與 `contrasts.csv` 的 `control_pass`、`n_reps_violating`、`control_unstable`、`reading_zh` 相同。A-OWN7 的區間是 [0, 0]，下界不大於 0，所以讀法是無法區分，規則套用正確。差值條件只有第 4 組的 A-DD 不成立（−3.2 [−6.1, −0.4]），與文件所寫相同。

## 2. 數字對照（a）

做法：自己的程式把 `metrics.csv`、`contrasts.csv`、`perm_replicates.csv` 的每一列四捨五入一次（`Decimal(repr(x·100))`，ROUND_HALF_UP），再：

1. **`gfl_numbers.tex` 的每個巨集**：解析全部 2,467 個巨集。水準（v、lo、hi、np、ns、nt、S0–S2）、判讀比較、描述比較、置換第 0–4 組、參考列、每個置換模型組的 † 旗標：2,030 個，0 差異。另外 392 個：每項比較每組置換的 †、`NVIOL`、`PERM0-MAXLO`、`N-UNSTABLE`、41 個條件的過度擬合比例與 A10 停止輪次中位數（`training_summary.csv`）、`SELEP` 的中位數 / 最小 / 最大（我從 `selected.csv` 自己算）、`SAMEW`（我從 `selected.csv` 比較 A10 與 A100 選到的格與輪次）：0 差異。其餘 45 個計數逐一核對 `fits.csv`（2,460 列；K1 540、K2 240、K3 720、K4 960；A10 都觸發；`train_time_s` 合計 32,974.7 s = 9.2 h）、`checks.json`（回歸 180 / 180、45 / 45、最大差 0；自我測試 56）、`unit_tests.json`（16 項）、`precheck.json`（12 項）、`splits.csv`（每折 80 / 160 / 240 / 320 場景、480 / 960 / 1,440 / 1,920 筆）：全部相符。檔頭列的 11 個來源 sha256 都等於現在的檔案。`docs/poster/gfl_numbers.tex` 與 `docs/report/` 的位元相同。
2. **每一個「估計 [下界, 上界]」**：`summary_zh.md` 287 個、結果 `README.md` 8 個、`14_gf_learning/README.md` 313 個、`tables_zh.md`（更正後）290 個，都對得上某一列，0 個對不上。`docs/experiments/README.md` 與更新版整理稿裡對不上的，全部是先前的結果（gf25_v1 的 C3、π₀.₅ 的 M4 / M7、前期畫面替換、時間曲線 50.9），我另外對過 `v3_numbers.tex`、`qa_numbers.tex` 的巨集，都相符。
3. **表格逐列（含位置）**：自己產生預期的 Markdown 列再比對：14 README 的 A1 表、B 的四種規則表、子集表、各 seed 表（12 列）、五組置換的差值表與 16 列水準表（含 *）、41 列訓練摘要、兩張入選輪次表全部逐字相符；`summary_zh.md` 中出現的表也全部相符。
4. **其他數字**：A10 = A100 的 (fold, seed) 數 GF7 15、GF6 15、GF4 13；各批時間與 `train_time_s` 合計（9,749.4 / 3,062.4 / 7,535.3 / 12,627.7）；每次 3.0 / 12.4 / 30.5 秒；`checks.json` 的 7,380 次 validation AUROC 重算、5 個差異都在置換標籤的 fit、標籤 300 組；`eval_log.txt` 兩行（17:12，`a71fd74`）；評估程式 sha256 `7f4b901d…`；fit 記錄的三個 commit 等於 `manifest.json`；`plan.json` 的計畫檔雜湊 `3de2ffcc…` 就是 `f838656` 的版本，`git diff 6e9746a` 只有第 13 節的新增、0 行刪除。都相符。
5. **報告 PDF**：結果段、圖說、摘要、Sec. 7、狀態表、時間表與附錄 O 的數字都由巨集印出（上面已核對）；pdftotext 讀出的附錄 O 表 48–54 逐格對過。
6. **海報**：`poster_content.json` 新增的 `rq4_gfl_a_d100`、`rq4_gfl_b_d25` 的值、區間與出處（`contrasts.csv` 的 A-D100 / B-D25 真實標籤列）逐位等於表；PDF 上是 −2.8 [−6.8, +1.0] 與 −2.9 [−7.5, +1.7]。
7. **`tables_zh.md` 的更正**：`diff` 只有第 58、61、63、102 行；新值等於真實標籤列；`superseded_tables/tables_zh.md` 的 sha256 `b13b1d0d…` 等於 `manifest.json`；其餘 manifest 檔案（含兩個大檔由分段合併）sha256 都相符，`oof_scores_perm_reps.csv.gz` 依設計不在 repo。

## 3. 報告草稿的編譯（b）

- 在 scratch 以 tectonic 重新編譯 `main_rq4.tex`：return code 0；49 頁；0 個 overfull；log 沒有 undefined 參照、引用或巨集（未知巨集 id 會是錯誤，編譯成功表示沒有）；PDF 沒有「??」，沒有 missing figure。BibTeX 只有既有的 `dinov3` 沒有年份的警告。
- 正文在第 8 頁結束，References 從第 8 頁右欄開始；附錄 A 從第 9 頁開始。
- 巨集呼叫多重集合：`a046e45` 的 1,787 次呼叫全部還在（遺失 0）；新增 727 次（GL 600 次等）。被刪掉的原句（設計段、Sec. 7、附錄總覽、狀態表那一列）都在新版以更新後的形式保留；佔位註解與佔位句「Results of these two experiments are added after their formal evaluation」已移除。全文搜尋 placeholder、TODO、TBD、to be inserted、added after their formal evaluation：0 筆。
- 八支產生器的 `--check` 全部通過：`gf_learning_report_numbers`、`gf_report_numbers`、`rqa_report_numbers`、`rqb_report_numbers`、`v3_report_numbers`、`v3_progress_numbers`、`v4d_report_numbers`、`v4_report_numbers`。
- 看過第 6、7 頁（結果段、圖 4、圖 5）與第 44–49 頁（附錄 O）的 PNG：圖在列印尺寸下可讀，表沒有超出欄寬，沒有截字。

## 4. 圖（c）

- `gf_learning_report_figs.py`：只讀 `history.csv.gz`、`selected.csv`、`fits.csv`、`metrics.csv`、`contrasts.csv`、`manifest.json`（讀前核對 sha256）；圖 A 用每組 15 個 A100 入選 fit 的全部 100 輪，不依結果挑曲線；圖 B 畫 A100 的四個比例與子集 2、3。
- 抽樣：我把 `history.csv.gz` 的分段在本機合併，自己算 15 個 A100 入選 fit 的中位數（例如第 100 輪 validation BCE：GF4 0.866、GF6 1.117、GF7 1.336；train BCE GF4 0.160、GF7 0.096；validation AUROC GF4 58.9），與圖 4 讀出的位置一致。圖 5 的實心點（64.3、65.9、68.3、71.4；61.4、65.3、65.0、68.6）與差值（−2.9、−0.6、−3.3、−2.8）、子集 2 的 50% 差值 −6.7 都與表相符。
- 附錄的 `fig_gfl_A_full.pdf`、`fig_gfl_B_full.pdf` 與結果資料夾的 `fig_A.pdf`、`fig_B.pdf` 位元相同。

## 5. 海報（d）

- `make_poster.py --check` 通過（body words 215，最小字級 26 pt，246 個基本圖形）。重新產生的 `poster_v5.tex`、`poster_v5.pptx` 與已提交的檔案位元相同。
- LaTeX 版編譯：一頁，2383.94 × 3370.39 pt（A0），0 overfull，0 個缺字，0 undefined。看過整頁與第 4 題、結論帶的放大圖：沒有重疊或截字（第 2 列的第二行列註與第 3 列的列名很近，但沒有碰到）。
- 第 4 題的四列：M7 − M4（−3.1，先前結果）、GF7 − GF4（−3.3，gf25_v1）、A-D100（−2.8 [−6.8, +1.0]，列註 control unstable）、B-D25（−2.9 [−7.5, +1.7]，沒有 control unstable）。新加的兩列都是判讀比較，數字與註記正確。
- PowerPoint：自己解壓讀 `ppt/presentation.xml` 與 `slide1.xml`：投影片尺寸 30,276,000 × 42,804,000 EMU；133 段文字中的 122 個數字與 LaTeX PDF 的 122 個數字多重集合完全相同，文字只差 PDF 的 ffi 連字；新列的列名、列註與答案句相同。`--check` 的結構檢查通過。沒有用 PowerPoint 開啟（本機沒有）。

## 6. 繁中更新版（e）

- `docs/研究報告整理.md` 與 `6e9746a` 的版本位元相同。
- 自己 `diff` 兩份檔案：22 個差異段，全部對應到差異表的 32 列（第 16 行對 #2–5，第 196 行對 #18–20，第 207 行對 #21–24，第 213 行對 #25–26，第 243 行對 #29–30，其餘一對一）。逐字比對差異表的「原稿」欄：除 #4（見 minor 3）與 #12（只描述加粗）外都逐字出現在原稿。
- 新增的數字（+0.4 [−0.4, +1.3]、+0.0 [−4.8, +4.9]、0.0 [0.0, 0.0]、−0.4 [−1.3, +0.4]、+7.2 [+3.4, +10.9]、+7.2 [+3.6, +10.9]、93% / 100% / 100%、180 次、8 / 2 / 3）都與表相符；原稿已確認的數字沒有被改動。
- 連結與圖檔：見下節。

## 7. 文件與連結（f）

- 10 份新增或修改的 Markdown（結果 README、summary、tables_zh、14 README、experiments README、更新版、poster README、report_map、README.md、complementarity/README.md）共 376 個相對連結與圖檔路徑，0 個斷掉。
- 結果資料夾 README 的檔案表列出資料夾裡每一個檔案（含 8 個分段、`superseded_tables/`、`tables_fix.json`、`timing_runs.json`）。
- 指令裡只有 `$COMP_PY`、`$COMP_WORK` 與 repo 相對路徑，沒有私有路徑。

## 8. 沒有改動既有檔案；隱私（g）

- `6e9746a` 之後，所有 .py / .sh / .tex / .json / .csv 的變更都是新增的檔案，沒有任何 `6e9746a` 已存在的程式被修改；`audit/results/` 沒有變更；`complementarity/results/` 只有 `gf_learning_v1/` 有變更。`a046e45` 之後 `docs/report/main.tex`、`docs/poster/poster.tex`、`docs/report.pdf`、`docs/poster.pdf`、`docs/研究報告整理.md` 都沒有變更。
- 隱私：`a046e45` 之後新增或修改的每個檔案（文字檔、PDF 的文字與字串、PPTX 的 XML）對 server 名稱、儲存主機、鏡像路徑、本機主機名與使用者名、`/home/`、`/Users/`、`/mnt/`、e-mail、GPU UUID、IPv4 掃描：唯一的命中是公開 repo 網址 `github.com/…/actprobe-revisited` 中的帳號字串（早已存在、是公開網址）；程式裡的命中是掃描器本身的樣式。0 個私有識別。

## 9. 發現

### Major

1. **報告附錄 O 的一句已不成立。** `main_rq4.tex` 附錄 O（PDF 第 46 頁）寫：「history.csv.gz and oof_scores.csv.gz exceed the size limit of the repository and stay on the server; their hashes are in manifest.json.」自 `10dda23` 起這兩個檔以分段提交在 repo 中（我合併後的 sha256 等於 `manifest.json`）。這是給讀者的錯誤事實句。應改為：以不超過 2,500,000 bytes 的分段提交，用 `gf_learning_bigfiles.sh join` 合併、`verify` 比對；只有置換第 1–4 組的逐筆分數留在 server。（`gf_learning_report_figs.py` 的說明字串有同樣的舊句，見 nit 1。）
2. **`docs/experiments/README.md` 第 469 行已不成立。** 新節寫「其中 `tables_zh.md` 表 3、表 4 有 4 列寫錯，印成置換第 0 組的值，正確值在 `contrasts.csv`」。`cb69e12` 已用 `--tables-only` 更正，現在的 `tables_zh.md` 這 4 格與 `contrasts.csv` 相同（我核對過）。這句會讓讀者以為現在的表仍然錯。應改成與其他三份文件一致的寫法（已更正；原檔在 `superseded_tables/`）。修正者的回報已把它列為待辦。

### Minor

1. **開工前資料檢查的項數不一致。** 結果 `README.md`（第 65、173 行）與 `14_gf_learning/README.md`（第 409 行）寫「13 項」；報告巨集 `GL-N-PRECHECK` = 12。`precheck.json` 的 `checks` 有 12 項；13 是 `checks.json` → `precheck.n_flags`，把整體的 `passed` 也算成一項。三份文件應寫同一個數（12 項，或註明 13 是通過旗標數）。
2. **`docs/experiments/README.md` 的新節寫「全部在 server D 的同一張 RTX 4090 上完成」。** 結果檔只記錄 GPU 型號（`gpu_name`），能支持的是「同一種型號」；結果 README 寫「一張」並註明 5 個 worker 共用，但出處欄列的 `fits.csv` / `manifest.json` / `checks.json` 都只證明型號。若要寫「同一張」，請附 driver log 的 GPU index 作為出處，否則改成「同一種型號」。
3. **更新版差異表 #4 的「原稿」欄不是原文。** 原稿是「影像能幫助辨認物體是否**已經**抬高。**但**當偵測器已知……」，表中寫成「影像能幫助辨認物體是否抬高。」，而且刪掉的「但」沒有列出。文件聲明「沒有列出的文字與原稿逐字相同」，所以應補上。

### Nit

1. `gf_learning_report_figs.py` 的說明字串仍寫 history.csv.gz「stays on the server」（程式說明，不影響圖）。
2. 附錄 O「its gate checked … that the plan file and its hash matched」：閘門檢查的是 `plan.json` 的 config_sha；計畫文件（.md）的雜湊只記錄不檢查（結果 README 第 121 行）。建議寫「plan.json」以免誤讀。
3. 更新版開頭的時間仍是 17:25，但第 327 行之後在 18:01 前後改過（`3aeb886`）；可補一個更新時間。
4. 摘要「the gated image comparison changes by +0.4 [−0.4, +1.3] points」：後面有「neither of which can be distinguished from zero」，數字沒錯；用詞是否算效果動詞請文字查核判斷。

## 10. 沒有做或無法做的事

- PPTX 沒有用 PowerPoint 或 LibreOffice 開啟（本機沒有，也不安裝）。
- 沒有從 fit 檔重算任何數字（那是 `gfl_results.md` 的範圍）；`perm_replicates.csv` 的置換第 1–4 組只能在 server 上重算，本次沒有做。
- 本機 scratch 曾誤把一個中間檔 `rows.json` 寫到 repo 根目錄（未追蹤），發現後立即移到 scratch，沒有提交。
