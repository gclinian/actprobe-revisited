# 查核：P2-index（結果索引、三份 README、最後的 minor 修正）

**結論（第二輪，2026-12-17，見第 6 節）：工作項目本身的內容正確，第一輪的 minor 1、2、4 已修正；但 major 仍未解決：`05_audit/p2_fixes.md` 第 27 行仍有被要求移除的 8 碼 GPU UUID 前綴（`origin/main` 也一樣）。** 這一行不在工作者可以修改的檔案範圍內，需要另外指派（只改一個 token）。在它修正之前，這個工作項目不算通過。

第 1 到 5 節是第一輪查核的紀錄。

查核對象：commit `06573d1`（`p2_summary.py`）與 `19217fc`（索引、README、重新產生的表、五份文件的小修正）。我沒有修改這兩個 commit 的任何檔案，只寫了這份筆記。

## 1. 數字、措辭與狀態標示（A 部分）

- `docs/experiments/README.md` 第二階段一節的 14 列結果表，以及表下的說明與檢查表：每個 0–1 數字、配對數 / 場景數都與 `official_table.csv` 同一 `id` 的列相同（`A-13-wi-M6mM4`、`A-25-wi-M6mM4`、`A-25-cr-M6mM4`、`A-13-D`、`A-25-D`、`A-25-wi-M7mM6`、`A-25-cr-M7mM6`、`A-25-st-M7mM6`、`A-25-wi-M7mM4`、`A-25-cr-M7mM4`、`B-log-3m2`、`D-main`、`D-B7-iii-uF`、`D-B7-iii-uR`、`D-B7-iii-diff`、`F-26-M6mM4`、`F-50-M6mM4`、`F-50-M7mM6`）。判讀欄與表的 `reading` 一致（A-25-D 上界 0.021 < 0.03）。新一節中以反引號引用的每個 `id`（含萬用字元）都在表中找得到。
- `README.md` 的 points 數字（+0.1 [−3.2, +3.3]、−6.4 [−10.6, −2.1]、+5.3 [+1.8, +9.4]、+3.3 [−1.1, +7.5]、+0.3 [−1.3, +2.0]、−18.8 [−26.8, −10.5]）都與 `_pts` 欄相同，沒有再進位。127 到 158 對、1.6 到 2.4 倍、六個差值中五個重現，分別與 F 列、更動紀錄 5、`F-sbs-26-*`、`F-sbs-50-*` 相符。
- 「初始影像在任何配對下都沒有改善」：六個 SmolVLA LSTM 的 M6 − M4 列沒有一列是 improves，正確。
- 措辭規則：改善只用在下界大於 0 的列；ΔUpdate 每次都先寫「暫不判定（一項對照未通過）」，事後補記的第二種讀法只在一處以附帶說明出現並標明是事後，且寫出兩種讀法都不支持改善；沒有單獨寫「排除 3 點以上的增益」；π0.5 的「重現」寫明定義與低檢定力，並寫「不能說兩個 Policy 的結果相同」；沒有「影像沒有用 / 有用」或「定位失誤時間」的說法；診斷、動作分數與 C 區塊都標為未預先約定或描述。
- 第一階段的文字：`docs/experiments/README.md` 只改了標題並在開頭加一段說明；`README.md` 與 `complementarity/README.md` 只有新增。第一階段的數字沒有改變。

## 2. 連結、重跑指令、交付項目、執行時的決定

- 我自己的程式檢查了 7 個被修改檔案中的 131 個相對連結（含嵌入的 `fig_p2_pairing.png`），全部指向存在的檔案。
- `complementarity/README.md` 的每個子指令與選項，我逐一對照各腳本的 argparse（`b1_pairing.py`、`ou_selftest.py`、`ou_run.py`、`ou_eval.py`、`ou_lr.py`、`ou_diag.py`、`p5_selftest.py`、`p5_build_dataset.py`、`p5_run.py`、`rq3_run.py`、`rq3_eval.py`、`p5_labels.py`、`p5_eval.py`、`p2_summary.py` 等）：全部存在；`--label-mode` 的兩個值在 `one_update.LABEL_MODES` 中；`--override-p1-gate`、`--b7 pass|fail`、`--fig-out` 都存在。它指向的重跑章節（06 第 9 節、07 alignment 第 8 節與 results 第 10 節、diagnosis 第 11 節、08 data 第 9 節與 results 第 9 節、09 summary (g)）都存在。沒有實際執行訓練。
- 交付項目表列出的每個檔案（`vision_by_pairing.csv`、`paired_contrasts.csv`、`coverage_by_task.csv`、`reproduction_checks.md`、`gate.json`、`fig_pairing*`、`one_update_scores.csv`、`one_update_paired_ci.csv`、`one_update_cost.*`、`predictions.json`、`fig_label_schemes`、`inventory.json`、`checks.json`、`label_controls.csv` 等）都存在；引用的章節號（06 第 1、2、3、4、6、9 節；07 results 第 2、3、7 節；alignment 第 2、12 節；08 results 第 1 節 (iii)）內容相符。
- 追加約定的檢查表與 A5、B7 的表、更動紀錄 2、3、4 的文字一致：A5 通過；B7 (i)(ii)(iv) 通過、(iii) 未通過（差值條件成立，水準條件不成立）；更動紀錄 2 通過；更動紀錄 4 的任務內打亂通過，另兩種對照沒有訂通過標準。
- 執行時的決定（主要損失與 U-last、c′ = 2c 對齊、預測先提交的排查、B7 未通過後仍做 π0.5、p5_eval.py 的操作定義、動作分數的覆寫、對照的範圍）都與 B3、更動紀錄 2、3、4、5 的補充 1–3 相符，標的時間點也正確。

## 3. B 部分的六項修正

1. summary.md (a) 改指 `inventory.json` 的 `n_success`、`n_fail`；該檔確實是 1,359 與 141。做到。
2. `p2_summary.py`：四個 D 列與兩個限定 D 列的 note 寫出 within 與（限定）cross 的配對數，並 assert 相加等於 `n_pairs`；我核對 1,190 + 26,062 = 27,252、815 + 15,713 = 16,528、1,190 + 6,638 = 7,828、815 + 3,501 = 4,316。24 列標籤做法診斷的 `n_tasks` 改從 D-main 的來源列讀，並 assert 配對數與場景數相同。我用 git 取出修改前的 `official_table.csv` 逐欄比較：260 列、欄名相同，只有 28 列（4 個 D 列與 24 個 `D-diag-*` 列）的 `note` 欄不同，其他欄完全相同。`run_info.json` 只改了 `script_sha256`，而它等於目前腳本的 sha256。`headline.md`、`tables.md`、三個 values 檔與圖都沒有在這次 commit 中改變；note 不出現在 `tables.md`，所以 summary.md 貼上的表不需更新（summary.md 中來自產生檔的 303 列表格列都與產生檔逐字相同，其他表格列是手寫的說明表）。本機沒有 matplotlib，我沒有重跑腳本。
3. summary.md：「只」已改成「跨場景（以及包含它們的 same-task）」並加上 `A-25-st-M7mM6` 的數字（+0.052 [+0.018, +0.091]，與表相同）；Visual Swap 列改用第一階段的說法；「沒有訂通過標準」；「最佳 epoch 的中位數是 1」（表中 M6、M7 的中位數都是 1，M4 是 7）。做到。
4. 08 results.md 加上日期註記：`gpu_uuid` 欄在 2026-12-17 清空（commit `54b83fc` 的時間相符，欄位現在是空的），放置位置在清空前由模型 meta 確認（`p2_x3_run.md` 有記錄 360 個 meta 的 UUID 查核）。做到。
5. alignment_and_controls.md 那一句已與 diagnosis.md 開頭結果清單第 1 點一致（不需真實標籤；假說「未確立」），附連結。做到。
6. p2_x2c_diagnosis.md 的 GPU UUID 前綴已刪，改成「訓練 log 開頭記錄的 uuid」。做到。

## 4. 私人資訊

我在所有追蹤檔案中搜尋 `GPU-` 加 hex、`hosts.env` 中的主機名稱與路徑、使用者名稱、`/home/`、e-mail。

- **major**：`docs/experiments/05_audit/p2_fixes.md` 第 27 行（前一份查核筆記）原樣引用了同一個 8 碼 GPU UUID 前綴，也就是修正 6 要求從 `p2_x2c_diagnosis.md` 刪掉的那一個。所以這個硬體識別碼仍在公開 repo 的現行檔案中。這個檔案不在工作者的範圍內，工作者回報「洩漏檢查通過」時也沒有提到它。修法：把該處的前綴換成「8 碼前綴」之類的文字。
- 其他命中都不是問題：`audit/` 中的 `GPU-0000…`、`GPU-1111…` 是占位字串；`README.md` 的 GitHub 帳號是 repo 本身的網址；`p2_fixes.md`、`p2_sheet.md` 中的 `/home/` 只是在描述搜尋的關鍵字。
- 完整的 UUID 仍在 git 歷史中（工作者已列為未解決，需要改寫歷史，不在這項工作內）。

## 5. minor

1. 索引第二階段一節的「單位」寫「同場景 AUROC 的差值」，但表中也有 cross-scene、D、log loss（`B-log-3m2`）與 uᶠ、uᴿ 的水準。各列都寫了是什麼，不會讀錯，但單位這句不完整。
2. `complementarity/README.md` 的重跑順序是摘要版，少了幾個指令（`negctl_extra` 的訓練與評分、`ou_eval.py negdiag`、`atyp`、`p5_labels.py selftest`）。它寫明完整指令在各文件中，而且沒有寫出不存在的選項。
3. `p2_summary.py` 寫的 PDF 帶 `/CreationDate`，重跑無法逐位元重現（工作者已提出）。
4. 索引的查核紀錄表不含這份 `p2_index.md`（它寫在之後）。

## 6. 第二輪查核（commit `2fb371e` 之後）

查核對象：工作者的修正 commit `2fb371e`，並以自己的程式重新做第 1 到 4 節的主要檢查。我沒有修改工作者的任何檔案，也沒有執行訓練。

- **修正內容**：`docs/experiments/README.md` 的「單位」一句改為列出表中各種列（同場景差值為主，另有跨場景差值、D、uᶠ、uᴿ 的 AUROC 水準、`B-log-3m2` 的 log loss 差值），與表中各列相符；查核紀錄表加上本檔。`complementarity/README.md` 的重跑順序註明是摘要版，並補上 `ou_run.py train --run negctl_extra ... --shuffle-labels`、`ou_eval.py scores` / `negctl --run negctl_extra`、`negdiag`、`atyp`、`p5_labels.py selftest`。這些子指令與選項都在 `ou_run.py`、`ou_eval.py`（`cmd` 的 choices 含 `negdiag`、`atyp`、`m4check`）、`p5_labels.py`（choices 含 `selftest`）的 argparse 中，也與 `07_one_update/results.md` 第 10 節的指令一致（seed 3–12）。第一輪的 minor 1、2、4 已解決；minor 3（PDF 的 `/CreationDate`）照工作者所說留到之後。
- **數字**：我用程式讀 `official_table.csv`（260 列），重新核對索引表 14 列與說明中引用的 21 個 `id`（含 `A-25-st-M7mM6`、`A-25-cr-M7mM4`、`A-13-Dr`、`A-25-Dr`、`D-25-last`、`D-B7-iii-diff`）：0–1 數字由 `point`、`lo95`、`hi95` 取三位小數後全部相同，配對數 / 場景數相同，判讀欄與 `reading` 一致。`README.md` 的 points 數字與 `_pts` 欄相同；六個 SmolVLA LSTM 的 M6 − M4 列沒有一列是 improves；aligned 時點（26、50）的 `F-sbs-*` 六列中五列 replicates，與「five of six」相符。
- **措辭**：ΔUpdate 每次先寫暫不判定；事後補記的讀法只在一處說明內容並標為事後，且寫出兩種讀法都不支持改善；沒有單獨寫排除 3 點以上增益；π0.5 寫明重現的定義、低檢定力與「不能說兩個 Policy 的結果相同」；沒有「影像有用 / 沒有用」或定位失誤時間的說法；未預先約定的項目都有標示。
- **連結**：我的程式檢查了七個相關檔案（三份 README、summary.md、08 results.md、07 alignment_and_controls.md、p2_x2c_diagnosis.md）中的 132 個相對連結，全部存在；交付項目表中以反引號寫出的 40 多個檔案與目錄也都存在。
- **B 部分**：以 git 取出 `c39e80c`（修改前）與目前的 `official_table.csv` 逐欄比較：260 列、欄名與 `id` 順序相同，只有 `note` 欄在 28 列不同（`A-13-D`、`A-25-D`、`A-13-Dr`、`A-25-Dr` 與 24 個 `D-diag-*` 列）。四個 D 列的 note 寫出的配對數相加等於 `n_pairs`（1,190 + 26,062、815 + 15,713、1,190 + 6,638、815 + 3,501）。`run_info.json` 只改了 `script_sha256`，等於目前 `p2_summary.py` 的 sha256。`headline.md`、`tables.md`、values 檔與 `complementarity/figures/09_phase2_summary/` 自 `c39e80c` 起沒有任何改變。summary.md 中 303 列表格與產生的表逐字相同，其餘是手寫說明表。六項修正（`inventory.json` 的 `n_success` 1,359、`n_fail` 141；「以及包含它們的 same-task」；Visual Swap 改用第一階段說法；「沒有訂通過標準」；「最佳 epoch 的中位數是 1」，`C-25-M6/M7-bestepoch` 為 1、M4 為 7；08 的日期註記；07 的一句與 diagnosis.md 一致；p2_x2c_diagnosis.md 的前綴已刪）都在。
- **執行時的決定**：與追加約定 B3（主要損失與 U-last）、更動紀錄 2（c′ = 2c、2c − 1 為敏感度）、更動紀錄 3（排查、預測先提交、B7 未通過後仍做 π0.5，標為結果已知之後）、更動紀錄 4 與 5 補充 1–3 的文字一致。
- **私人資訊**：我對所有追蹤檔案搜尋 `GPU-` 加 4 個以上 hex、完整 UUID 格式、私有的 `leak_patterns.txt`、`/home/`、`/mnt/`、e-mail。
  - **major（仍在）**：`05_audit/p2_fixes.md` 第 27 行的 8 碼 GPU UUID 前綴，`git fetch` 之後的 `origin/main` 也還在。需要該檔的負責人把前綴換成中性文字（例如「8 碼前綴」）後 sync。本檔沒有引用該值。
  - 其他命中：`audit/` 中的 `GPU-0000…`、`GPU-1111…` 是占位字串。`leak_patterns.txt` 的一條通用樣式在 `wam/` 的五個舊檔案命中（第四部分既有的檔案，不屬於這個工作項目，也不是主機名稱或使用者名稱），只記錄不處理。
  - 三個總結圖 PDF 的 metadata 只有 Matplotlib 的 Creator / Producer；工作者的檔案都小於 3 MB。完整 UUID 仍在 git 歷史中（需要改寫歷史，不在這項工作內）。

## 7. 第三輪查核（工作者本輪沒有修改）

工作者回報本輪沒有修改任何檔案，理由是剩下的 major 在不屬於它的檔案中。我核對了這個說法：

- `git fetch` 之後，`origin/main`（`844ad0e`）自第二輪查核（`a163d40`）以來只改了 `docs/report/` 與 `docs/report.pdf`（P2-report 的工作），工作者的檔案沒有變動，所以第 6 節的數字、措辭、B 部分與執行時決定的結論仍然成立。
- 我重新檢查三份 README 的相對連結，全部存在；工作者的檔案（三份 README、`09_phase2_summary/`、`08_second_policy/`、`07_one_update/`、`p2_summary.py`、`complementarity/results/09_phase2_summary/`）中沒有 `GPU-` 加 hex 的字串；`p2_x2c_diagnosis.md` 中已沒有 `GPU-`。
- **major（仍在，不是工作者能修的）**：`05_audit/p2_fixes.md` 第 27 行仍有 8 碼 GPU UUID 前綴，`origin/main` 也還在。這個檔案不在工作者的檔案清單中，工作者照規則沒有修改它，這個說法屬實。需要由協調者交給該檔的負責人，把前綴換成中性文字後 sync。在那之前，這個工作項目所在的 repo 狀態仍不符合「公開檔案中沒有硬體識別碼」的規則。
- 其他命中（`audit/` 的占位字串、`paperB.csv` 與 `auditB_B_build.py` 中的論文審查文字、本檔第 39 與 61 行只寫 `GPU-0000…`、`GPU-1111…` 占位字串）都不是識別碼。
- minor（照舊）：PDF 的 `/CreationDate`、git 歷史中的完整 UUID，與工作者的說明一致，留到之後。
