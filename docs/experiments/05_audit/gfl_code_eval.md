# 訓練輪次與資料量補充實驗：評估端程式的獨立查核（gfl_code_eval）

- 查核者：gflexameval（獨立查核，沒有參與實作）
- 時間：2026-12-22 14:48（台北時間）
- 對象：`complementarity/scripts/gf_learning_eval.py`（最後一次修改 `aeba9b4`，sha256 `99e76da4…bde29b`，與 server 上 `eval_selftest.json` 記錄的 sha256 相同）、`complementarity/scripts/gf_learning_figs.py`（`ecb0f9a`）、`complementarity/tools/fetch_gf_learning.sh`（`67b00ef`）。server 輸出：`$COMP_WORK/gated_fusion/gf_learning_selftest/`（2,460 個合成的訓練結果檔）與 `$COMP_WORK/out/gf_learning/gf_learning_selftest/`（`eval_selftest.json`：51 項全部通過；`formal/` 下的合成結果表與圖）。
- 依據：[`PLAN_GF_LEARNING.md`](../../plan/PLAN_GF_LEARNING.md) 第 2、3、5、6、7 節；[`PLAN_GATED_FUSION.md`](../../plan/PLAN_GATED_FUSION.md) 第 7 節；協調者寫定的共用檔案格式。
- 做法：全部是 CPU 工作，在 server A（當時負載最低），`CUDA_VISIBLE_DEVICES=""`，`nice -n 10`；沒有用 GPU。scratch 只在 `$COMP_WORK/audit_tmp/gflexameval/` 與本機 scratch。**沒有讀 `gf_learning_v1` 或 `gf_learning_smoke` 的任何訓練結果檔，也沒有對它們執行正式評估。** 讀到的分數只有合成資料（人工分數）與既有的 `gf25_v1`、第一階段結果（早已公開的數字，用來重算參考列）。變異測試在各自獨立的 `COMP_WORK`（以 symlink 指向唯讀的 `rq3` 與 `gf25_v1`）裡執行，沒有覆寫製作者的 `eval_selftest.json`。

## 結論

**未通過（not_pass）：1 項重大、3 項次要、4 項細節。**

統計與判讀的程式都是對的。我用自己的程式從 2,460 個合成結果檔重算選模、折外分數、配對得分、每一列水準、每一項判讀比較與對照、五組置換與描述列，與程式的輸出最大差距都在 1e-15 以內，判讀用詞全部一致（第 2 節）。28 個變異全部被自我測試抓到（第 3 節）。

重大問題在「正式評估只執行一次」的防護：

1. **`--allow-incomplete` 不受單次執行的防護。** `evaluate()`（第 1467–1475 行）只在 `mode == "formal"` 且紀錄中已有 formal 時拒絕；`--allow-incomplete` 只在「已有 formal」或「K1、K2 檔案都在」時拒絕。所以 (a) 訓練還在進行、K1 或 K2 尚有缺檔時，可以不限次數地執行 `--allow-incomplete`，每次都計算 test 指標；(b) 之後 K1、K2 補齊，`--formal` 不需要 `--rerun-reason` 就能再跑一次。這違反計畫第 0 節第 4 點（test 分數只在全部預定的訓練完成或到截止時間之後計算，正式評估只執行一次）與第 6 節第 7 步。我在合成資料上實際跑過（未修改的程式，獨立的 scratch 目錄）：缺 1 個 K1 檔時連跑兩次 `--allow-incomplete` 都完成；補回檔案後 `--formal` 也完成；只有第二次 `--formal` 被拒絕（`eval_log.txt` 記錄見第 4 節）。自我測試的 `rerun_guard` 只測 formal 之後再 formal，沒有測這條路徑。修正方向：任何一次通過 gate 的評估（不論 formal 或 incomplete）之後，第二次評估都必須給 `--rerun-reason`；並補一項測試（incomplete → incomplete、incomplete → formal 都要被拒絕）。

## 1. 逐行閱讀（對照計畫第 2、5、7 節與共用格式）

| 項目 | 程式位置 | 判定 |
|---|---|---|
| Gate 先於任何分數 | `gate()` 只讀 meta、part、hist、ucheck 與 npz 標頭；逐次分數只在 `read_percall()` 讀（有計數），gate 失敗時計數為 0（自我測試 `gate_*` 檢查） | 一致 |
| Gate 內容 | plan.json 的鍵、`config_sha` 重算、settings 逐項對照自己的常數與資料雜湊；批次清單等於計畫的批次表；每個檔：成員、形狀、dtype、meta 全部鍵、子集 sha、標籤 sha、part 陣列、hist 與 ucheck 的結構（每輪更新數 = ceil(n_train/64)、累積、ucheck 輪次）、四個候選由 hist / ucheck 重算後與 meta 對照、`overfit_sign` 重算；同一 (標籤, 比例, 子集, fold, seed) 的 `y_fit_sha` 唯一；置換與真實、置換彼此不同；100% 第 0 組置換等於 `gf25_v1` 的置換標籤 | 一致 |
| 批次以整批納入 | K1、K2 任一問題 → formal 停止；K3、K4 有任何問題（缺檔、缺 DONE、檢查失敗、GPU / 程式 / torch 與 K1+K2 不一致、分數結構）→ 整批排除並列出原因 | 一致 |
| 標籤與子集 | `Truth.subset`：每任務依 cell_id 排序、`default_rng([subset_seed, fold, task])`、前 8/16/24/32；`Truth.labels`：置換第 0 組 `default_rng([PERM_SEED, fold, seed])`、第 r 組 `[…, r]`，先 train 子集再 val、任務內；未用的 train 與 test 為 NaN | 與計畫第 3 節、`fit_labels_v4` 一致 |
| Validation 配對 | 該折 val、`in_E == 1`、同場景、依「訓練用的標籤」一敗一成、成功端 `n_calls ≥ 25` | 一致 |
| 候選 | A10：嚴格新低、連續 10 輪沒有新低就停，取此前最低；A100：最低、同值取最早（`argmin`）；ARANK：AUROC 最高 → BCE 較低 → 輪次較早，沒有有限值時為 None；U700：14 個檢查點最低、同值取最早 | 一致 |
| 選模 | A10 / A100 / U700：該候選的 val BCE 最低、同值取設定名稱最小；ARANK：AUROC 最高 → BCE 較低 → 輪次較早 → 名稱最小；沒有 ARANK 的格不能被選 | 一致 |
| 規則用的候選切片 | `oof_scores` 以 `CANDS.index(rule)` 取該規則自己的切片 | 一致 |
| 折外分數 | 只取 `part == 2`（test）的列，並 assert 這些列的 `d.fold` 等於該 fold；每個 seed、每筆 episode 恰好一個分數 | 一致 |
| 風險分數 | 前 25 次有效呼叫的最大值（`nanmax`，NaN 位置在讀分數時檢查等於 `L` 之後的位置） | 一致 |
| 配對得分 | `comp.pairs.pair_value_matrix`，tol 1e-6（差 > tol 記 1、\|差\| ≤ tol 記 0.5） | 一致 |
| 先逐對平均 seed | `V` 是 (3, 815) 逐 seed 得分，`M = V.mean(0)` 再平均配對 | 一致 |
| 重抽 | `bootstrap_distribution(…, "init")`，固定種子 20261118、2,000 次，所有列共用同一組權重；`percentile_ci(0.95)` | 一致 |
| 差值與差中之差 | 先以係數組成逐對向量（`comb`），再用同一組權重重抽；不相減取整的數字或區間端點 | 一致 |
| 判讀比較 | A-D10、A-D100（GF7 − GF4，100%）、A-DD = A-D100 − A-D10、A-OWN7 / A-OWN4 = A100 − A10、B-D25（子集 1）、B-D100、B-DD = B-D100 − B-D25；方向都是「前者 − 後者」 | 與第 5 節表一致 |
| 對照規則 | 水準：該比較用到的每一個置換第 0 組模型組 `ci_lo ≤ 0.5`；差值：置換第 0 組之下的同一個比較區間含 0；任一不成立或置換缺資料 → 暫不判定 | 一致 |
| 讀法 | 未四捨五入的 `ci_lo > 0` 高於、`ci_hi < 0` 低於、其餘無法區分 | 一致 |
| 對照不穩定 | K4 納入時，第 0–4 組中不符合條件的組數 ≥ 2 → 加註；判讀不變 | 一致 |
| 描述列 | A-DRANK、A-DU700、A-OWN6、GF7 − GF6（三規則）、A-rank − A100（三組與差值）、B-D50 / B-D75、各組 100% − 25%、A10 與 U700 的資料量曲線與 DD、K3 每組子集與三組平均、REG（與 `gf25_v1`）、REF-M（與第一階段 M7 − M4） | 大致一致，見次要 2 |
| 同機回歸 | 180 格 A10 的逐次分數與 `gf25_v1` 逐位元比對、45 個選模比對、A10 的 val 值 / 輪次 / 停止輪次比對 | 一致 |
| 單次執行 | formal 之後再 formal 需要 `--rerun-reason`，舊輸出移到 `superseded_*` | **incomplete 模式不受防護（重大 1）** |
| 不完整模式的讀法 | 對照完整的比較與 formal 用同一個 `judge()`；只有缺置換第 0 組的比較記「control not complete」 | 一致（第 4 節） |

## 2. 自己的程式重算（合成資料）

我的程式不 import `gf_learning_eval.py`；只用 `comp.rq3_data`（資料與切分）、`comp.pairs.build_pairs(25)` 與 `boot_weights()`（重抽權重）、`comp.v3.oof`（第一階段參考列）。候選、選模、折外組裝（以 `make_split` 的 test 列，而不是結果檔的 part 陣列）、配對得分、統計量、全部判讀比較、對照、讀法、五組置換與 40 個描述列都是自己寫的。

| 檔案 | 比對內容 | 結果 |
|---|---|---|
| `selected.csv` | 2,460 個 (標籤, 組別, 比例, 子集, fold, seed, 規則) 的選模 | 0 個不同 |
| `oof_scores.csv.gz` + `oof_scores_perm_reps.csv.gz` | 164 個模型組 × 3 seed × 3,000 筆 | 最大差 0；前者只有 true 與 perm0，後者只有 perm1–4 |
| `by_pair.csv.gz` | 130 欄（true、perm0、參考列）× 815 對；配對的列號 | 最大差 1.1e-16；欄位集合相同 |
| `metrics.csv` | 194 列的估計值、區間、三個 seed、seed 標準差 | 最大差 5.0e-16 |
| `contrasts.csv` 判讀列與對照列 | 8 項判讀比較（true）與 8 項對照（perm0）的估計值與區間；水準條件、差值條件、讀法、不符合的置換組數、對照不穩定 | 最大差 1.1e-16；全部一致 |
| `contrasts.csv` 描述列 | 自己定義的 40 項 | 最大差 7.8e-16；沒有多出或缺少 |
| `perm_replicates.csv` | 40 列比較、80 列水準，含各自的條件 | 最大差 4.4e-16；條件全部一致 |

合成資料的讀法：A-D10 無法區分、A-D100 高於、A-DD 高於、A-OWN7 高於、A-OWN4 低於、B-D25 與 B-DD 暫不判定（置換第 0 組的差值條件不成立）、B-D100 高於；不符合的置換組數 A-D10 0、A-D100 1、A-DD 1、A-OWN7 1、A-OWN4 0、B-D25 2、B-D100 1、B-DD 3。與我自己的計算相同。

## 3. 變異測試

每個變異只改 scratch 複本的一處（或一組相關的幾處），在獨立的 `COMP_WORK` 執行 `--selftest`。未修改的複本（對照）51 項全部通過。

| 變異 | 自我測試 | 抓到的測試 |
|---|---|---|
| m01 A100 讀 A10 的切片 | 抓到 | `oof_assembly`、`auroc_planted_1_0_05`、`metrics_contrasts_second_implementation` 等 7 項 |
| m02a ARANK 選模的同分順序顛倒（輪次先於 BCE） | 抓到 | `unit_selection`、`selection_planted`、`selection_second_implementation` 等 |
| m02b ARANK 候選的同分順序顛倒 | 抓到 | `unit_candidates`、`formal_completes`（gate 發現 meta 不符） |
| m03 折外分數取 validation 的列 | 抓到 | `formal_completes`（assert） |
| m04 先平均三個 seed 的分數再算配對得分 | 抓到 | `seed_mean_before_pair_mean`、`contrast_with_itself_zero`、第二實作比對 |
| m05 A-DD、B-DD 兩個差值各自重抽再相減 | 抓到 | `metrics_contrasts_second_implementation` |
| m06 水準條件只看一個模型組 | 抓到 | `contrast_level_failure_each_arm` |
| m07 差值條件用真實標籤的區間 | 抓到 | `end_to_end_readings`、第二實作比對 |
| m08 讀法用四捨五入後的值 | 抓到 | `unit_control_and_reading_rule` |
| m09 K3 缺檔仍納入 | 抓到 | `batch_K3_missing_one_fit` |
| m10 B-DD 正負號反轉 | 抓到 | `metrics_contrasts_second_implementation` |
| m11 B-D25 用子集 2（真實與置換都改） | 抓到 | `uncaught_exception`（KeyError） |
| m11b B-D25 只在真實標籤用子集 2 | 抓到 | `contrast_level_failure_each_arm`、`uncaught_exception` |
| m12 置換模型用真實標籤訓練的 validation 值選模 | 抓到 | `selection_planted`、`oof_assembly`、`end_to_end_readings` 等 7 項 |
| m13 tol 改為 0 | 抓到 | `unit_validation_auroc`、`auroc_planted_1_0_05` 等 7 項 |
| x14 水準條件改為 `< 0.5` | 抓到 | `unit_control_and_reading_rule` 等 |
| x15 對照不穩定的門檻改為 3 | 抓到 | `unstable_note_2_of_5` |
| x16 拿掉 formal 的重跑防護 | 抓到 | `rerun_guard` |
| x17 對照改用置換第 1 組 | 抓到 | 6 項 |
| x18 A10 改為「不大於」即算新低 | 抓到 | `unit_candidates`、`formal_completes` |
| x19 重抽方式改為 task | 抓到 | 第二實作比對、`reference_rows_reproduced` |
| x20 A-OWN4 正負號反轉 | 抓到 | `end_to_end_readings`、第二實作比對 |
| x21 選模同分取名稱最大 | 抓到 | `unit_selection` 等 8 項 |
| x22 U700 同分取最晚 | 抓到 | `unit_candidates`、`formal_completes` |
| x23 不完整模式一律記暫不判定 | 抓到 | `allow_incomplete_K2_missing` |
| x24 三組子集平均改成取最大 | 抓到 | `pooled_subsets`、第二實作比對 |
| x27 validation 配對改用真實標籤 | 抓到 | `unit_validation_pairs`、`unit_validation_auroc` |
| x28 K4 有問題仍納入 | 抓到 | `batch_K4_fit_on_other_gpu` |
| x29 水準條件看真實標籤的模型組 | 抓到 | `contrast_level_failure_each_arm` 等 4 項 |

28 個變異全部被抓到。m11、m11b 是因為例外而失敗，不是被專門的比對抓到，但結果同樣是自我測試不通過、正式評估不能開始。

## 4. 不完整模式（`--allow-incomplete`）

- 讀法：比較 `incomplete_K2/`（缺 1 個置換第 0 組的檔）與 `formal/` 的 `contrasts.csv`。除了 B-D25、B-DD（置換第 0 組缺資料，記「control not complete」與暫不判定）之外，所有真實標籤與置換第 0 組的列，估計值、區間、水準條件、差值條件、對照、讀法、不符合的組數都完全相同。對照完整時用的是同一條讀法（`gf_learning` 之前的 gated-fusion 程式在這裡有錯，這次沒有）。
- 防護（重大 1 的證據）：未修改的程式、合成資料、獨立 scratch，2026-12-22 14:42–14:43 的 `eval_log.txt`：`mode=incomplete … completed`、`mode=incomplete … completed`（第二次，沒有理由）、`mode=formal … completed`（沒有理由）、`mode=formal … refused`。

## 5. 圖

- `gf_learning_figs.py` 只讀 `fits.csv`、`history.csv.gz`、`metrics.csv`、`contrasts.csv`（另外檢查 `training_summary.csv` 存在），不重算分數。
- 用 hook 攔下畫圖的資料（在合成輸出的複本上執行）：圖 B 的 GF4、GF7 兩條線、Δ 線與它們的誤差棒，與 `metrics.csv`、`contrasts.csv` 的值 ×100 最大差 1.4e-14；18 個淡色記號（子集 2、3）都對得上表中的值；機率線 50 與零線都在。圖 A 的 36 條中位數線與我從 `history.csv.gz` 自己算的中位數完全相同（橫軸 1–100、每點 15 次訓練）；最下列的點數（A10 停止 60、A100 選中 15、A-rank 選中 15）正確；validation AUROC 一列有 50 的虛線。
- 看過兩張 PNG：字都看得清楚，圖例與註記沒有重疊或被裁切。

## 6. fetch_gf_learning.sh

- 目的地固定為 `complementarity/results/gf_learning_v1/`；`rsync` 沒有 `--delete`，不會刪除任何一邊的檔案，也只寫入該資料夾。
- `oof_scores_perm_reps.csv.gz` 在 include 規則之前排除（子資料夾也一樣），複製後再檢查一次，出現就以 1 結束。
- 大小上限 25 MB（`--max-size=25m` 與 `find -size +26214400c` 一致），超過的會列出。

## 7. 隱私與規則

- 三個檔案與這條線的 7 個 commit 訊息：沒有主機名稱、server 絕對路徑、使用者名稱、e-mail、IP、GPU UUID。`/home/` 只出現在隱私掃描的比對字串裡。
- 合成輸出（含 `.gz` 解壓後）沒有主機名稱、使用者名稱或絕對路徑；`eval_log.txt` 的參數經過 `sanitize`。
- 這條線的 commit 只新增這三個檔案，沒有改動 `6e9746a` 已存在的程式或任何既有結果檔。

## 8. 問題清單

### 重大

1. `gf_learning_eval.py` 第 1467–1475 行（與 `evaluated_modes`，第 1426 行）：`--allow-incomplete` 可以重複執行，之後 `--formal` 也不需要理由就能執行；每一次都計算 test 指標。證據見第 4 節。自我測試沒有涵蓋這條路徑。

### 次要

1. `gf_learning_eval.py` 第 997–1009 行：從候選分數重算的 validation AUROC 與 hist 記錄值的差距只記在 `checks.json`（標為 informational），不擋評估。ARANK 的選模完全依賴這個紀錄值；差距超過合理的容許值時應該停止或至少在 `tables_zh.md` 標出。不改變現有結果（訓練端查核已確認置換訓練的配對與 AUROC 正確）。
2. `gf_learning_eval.py` 第 1151–1190 行：計畫第 5 節的描述列寫「A-rank 與 U700 之下的各項」。U700 有資料量曲線與 BU-DD，A-rank 只有 100% 的 A-DRANK 與 A-RKD，沒有 25% 的差值與 DD（水準列與 `by_pair.csv.gz` 有，可以由它們算出）。
3. `gf_learning_figs.py` 第 88–90 行：計畫第 7 節要求圖 A「標出 A10 停止輪次與各規則最佳輪次的分布」；圖上只有 A10 停止輪次、A100 與 A-rank 的選中輪次，沒有 A10 的最佳輪次與 U700。

### 細節

1. `gf_learning_figs.py` 第 100 行：橫軸從 0 開始，刻度顯示 0；資料本身從第 1 輪起（計畫寫「輪次從 1 標示」）。
2. `gf_learning_figs.py` 第 198 行：要求 `training_summary.csv` 存在但沒有使用。
3. `fetch_gf_learning.sh` 第 40–42 行：必有檔案的清單沒有 `splits.csv`、`timing.json`（計畫第 7 節的交付項目；存在時會複製，但缺少時不會報錯）。
4. `gf_learning_figs.py` 圖 B 右格的註記只說明機率線，沒有說明零線（零線本身有畫）。

## 9. 判定

**未通過（not_pass）**，1 項重大（不完整模式不受單次執行的防護，且沒有測試）。統計、選模、對照與讀法的程式本身正確，修正只需要改 `evaluate()` 的防護並補一項測試，再重跑 `--selftest`。修正之後需要再查一次這一項。
