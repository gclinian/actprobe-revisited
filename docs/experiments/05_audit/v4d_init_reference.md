# 查核紀錄：V4 診斷第 4.7 節，未訓練模型的參考值（initexam）

- 查核時間：2026-12-20 16:48（台北時間）。
- 對象：commit `5186daf`（`complementarity/scripts/v4_diag_init.py`）、`89a85e2`（`audit/results/final_1223_v4/diagnostics/init_reference.csv` 與 `init_reference/`）、`11e588f`（`docs/experiments/12_v4_diagnostics/init_reference.md`）。
- 地位：被查核的內容是事後（post hoc）的探索性分析，只作描述。本查核不改 V4 的判定：G(Hybrid)、I、Δ7 仍是「暫不判定」。
- 我不是產出者。以下的數字都是我用自己的程式在 server D 的 CPU 上重算（暫存在 `$COMP_WORK/audit_tmp/initexam/`，不 commit），再與 commit 的檔案逐項比較。我沒有碰正在執行的置換 replicate 與 ReAP 工作，也沒有讀任何 r ≥ 1 或新 ReAP 折的模型或分數。我沒有使用 GPU。

## 1. 程式與 `fit_v4` 的對照（閱讀）

- `build_untrained` 的步驟與 `comp.v4_train.fit_v4` 第 315–319 行相同，順序也相同：`torch.manual_seed(seed_int(seed, fold, c))`、`MonitorLSTM(slot_dims(group), n_tasks).to(device)`、`set_stats(slot_stats(dd, slots, sp.train, c))`。`fit_v4` 在這之後才算 `init_sha`、建 optimizer、讀 `y_fit`。所以重建停在第一個 optimizer step 之前。
- 這段沒有讀任何標籤：`slot_stats` 只用輸入（A、P、V）與有效呼叫遮罩；`score_lstm` 也只用輸入。`seed_int` 只看 seed、fold、c。
- 計分前先核對全部 30 個模型的 `state_sha1`，不通過就停（`sys.exit`），不計分。
- `weight_distance` 只從 E1 的 `.pt` 讀權重，沒有計分。

結論：符合計畫第 4.7 節的做法。

## 2. `init_sha1` 的獨立核對（CPU 重建）

我寫了自己的程式：自己的 sha1（與 `state_sha1` 同樣的定義：依 `state_dict` 順序，鍵名加上位元組），在 CPU 上建立全部 30 個模型（M4、M7 × 5 折 × 3 個 seed，多於任務要求的 12 個），輸入統計量也在 CPU 上算。

| 項目 | 結果 |
|---|---|
| E1 中 M4、M7 的模型檔 | 848 個，30 組 (組別, fold, seed)；每組 28 個，fold 0、seed 0 是 32 個（多了 4 個 `bce0.true`）；每組只有一個 `init_sha1` |
| CPU 重建的 sha1 與 E1 meta 的 `init_sha1` | 848 / 848 一致 |
| `seed_int`（自己寫公式，也與 `RT.seed_int` 比對） | 848 個 meta 全部一致 |
| E1 的 `.pt` 之間的 `mu_`、`sd_` | 每組內全部逐位元一致；與 CPU 算的輸入統計量的最大差為 0 |
| CPU 計分與產出者 GPU 計分的逐次風險 | 30 個模型、3,000 筆 episode 的最大絕對差 1.19 × 10⁻⁷；NaN 的位置相同；`part` 與 `make_split` 相同 |

產出者的 `checks.json`：`n_comparisons` 848、`init_sha1_reproduced` true、`nvidia_smi_index` 1、`CUDA_VISIBLE_DEVICES` 1、commit `5186daf`。commit 時間 16:40:58，早於執行（16:41）。

## 3. 重算 `init_reference.csv` 的 12 列

自己的程式：配對直接由 `episodes.csv` 建（同一場景、集合 E、失敗 × 成功、成功端 n_calls ≥ 25），結果 815 對、151 個場景、10 個任務，與 `by_pair.csv.gz` 的 `pair_id` 順序完全相同；兩端的有效呼叫數最少都是 25。重抽自己寫：500 個場景依任務內多項分布抽 2,000 次（seed 20261118），以配對數加權，2.5 / 97.5 百分位；標準誤用 ddof = 1。

- 用產出者的 GPU 逐次風險：12 列的 value、lo95、hi95、重抽標準誤、三個 seed 的值、五折的值，與 `init_reference.csv` 與 `estimates_detail.csv` 的最大差 1.1 × 10⁻¹⁶；points 欄全部一致；`by_pair.csv.gz` 的 24 欄配對值逐一相同。
- 用我自己的 CPU 逐次風險：12 列的全部數字與 GPU 版的差為 0（1.19 × 10⁻⁷ 的差沒有改變任何配對值）。
- `variation.csv` 與文件第 3.1 節：標準差、max − mean、峰值平均 / 中位數、峰值在 call 0 與 ≥ 20 的比例、失敗端標準差較大的比例與區間（M4 0.424 [0.391, 0.460]，M7 0.472 [0.434, 0.508]）與三個 seed 的值，全部重現。
- `weight_distance.csv`：60 個模型的相對距離最大差 2.2 × 10⁻¹⁶；最佳 epoch 相同；每個 epoch 30 步；文件第 4 節表中各 arm、組別的最小 / 中位數 / 最大與執行的 epoch 數都重現；60 個合計中位數 7、最佳 epoch 為 0 的 2 個、為 1 的 4 個、相對距離中位數 0.966（0.14–1.00，最大未進位 1.0018）。

## 4. 文件逐項核對

- 第 3 節的未訓練列、seed 值、未進位值（−0.06、0.499994）、標準誤：全部與我的重算一致。
- 置換標籤的列（Hybrid、λ = 0 的 M4、M7、G，四種聚合，含三個 seed）：與 `aggregation.csv` 的 `VD-AGG-PERM-*` 全部一致（last5 的 G(λ = 0) seed 2 未進位就是 0）。
- 「置換標籤訓練的四個模型在 last、mean、last5 下是 53.6–58.0」、「0.028–0.056」（`aggregation/variation.csv` 的 perm 列）：一致。
- 計畫第 4.7 節的 commit `01e3b3c`、16:35：一致。
- 有寫明事後分析、只作描述；有寫「這個參考值不能說明 I」；沒有拿任何數字去減真實或置換標籤的 I；沒有以其他聚合取代 max；G(Hybrid)、I、Δ7 沒有加讀法。

## 5. 既有檔案與隱私

- 三個 commit 都只新增檔案（`git show --name-status` 全為 `A`），沒有改既有的結果檔、程式或文件。
- 以 `hosts.env` 的值、使用者名稱、絕對路徑、e-mail、PCI 編號搜尋 8 個檔案與 `by_pair.csv.gz`：沒有命中。`checks.json` 只有 GPU 型號名稱與 nvidia-smi 的 index。

## 6. 發現

### Major

1. **同分配對的數目寫錯。** 文件第 2 節表「max 與 mean 下 M4 各有 1 對（0.12%）兩端的差 ≤ 1e-6」。實際上 `checks.json` 的 `share_tied_pairs_*` 是 3 × 815 = 2,445 個 (配對, seed) 值中的比例：max 下 M4 有 3 個同分值（seed 1 兩個、seed 2 一個），分屬 3 對；mean 下 M4 也是 3 個（都在 seed 0），分屬 3 對。0.12% = 3 / 2,445，不是 1 / 815。應改為「3 個 (配對, seed) 值（2,445 個中的 0.12%），分屬 3 對」。這不影響任何 AUROC 或區間（我的重算已包含這些同分）。
2. **選裝置的理由不成立。** 文件開頭第 3 點寫「輸入統計量要在同型號的 GPU 上重算才能逐位元比對」。我在 CPU 上重建的 30 個模型（含 CPU 上算的輸入統計量）與 848 個 E1 `init_sha1` 全部逐位元一致，所以這個必要性的說法不對。應刪去或改寫（例如只寫「與 E1 用同一張卡」）。結果數字不受影響。

### Minor

1. 計畫第 8 節（執行紀錄，依時間附加）沒有這次執行的日期行（產出者自己列為未完成事項）。應補一行：16:41 在 server B index 1 執行 `score`、同分鐘執行 `analyze`、程式 `5186daf`、848 / 848 核對通過。
2. 常設規則要求執行中用 nvidia-smi 確認裝置；因為只跑約 11 秒而沒有看到。文件已寫明，並以程式內的 PCI 匯流排比對（`--require-index 1`、`checks.json` 的 `nvidia_smi_index` 1）代替。證據足夠，但與規則字面不同，記錄於此。

### Nit

1. 第 5 節「兩個區間的上界都低於 50」對只作描述的量用了「低於」。這是區間端點的事實描述，不是 V4 暫不判定的量，可以保留；若要更中性，可寫「兩個區間的上界都小於 50」。

## 7. 結論

數字、區間、seed 值、`init_sha1` 核對、與 `fit_v4` 的一致性、計畫規則（事後、只作描述、不能說明 I、不改判定、不改既有檔案、無私人資訊）都已獨立確認。但有 2 項 major（同分配對的數目、選裝置的理由），都是文件文字，不影響任何數字或結論。

**判定：不通過（not pass）**，修正上述 2 項 major 後可以通過，不需要重跑。

查核完成時間：2026-12-20 16:49（台北時間）。

## 第二輪：修正後複查（事後的探索性分析）

查核對象：commit `44c82fa`（只改 `docs/experiments/12_v4_diagnostics/init_reference.md` 與 `docs/plan/PLAN_1223_V4_DIAG.md` 第 8 節）。

做法與結果：

- Major 1（同分的數目）：第 2 節改為 M4 在 max 下 3 個 (配對, seed) 值（seed 1 兩個、seed 2 一個）、在 mean 下 3 個（都在 seed 0），各是 2,445 個中的 0.12%，各分屬 3 對。我以 Python 標準函式庫重新讀 `by_pair.csv.gz` 的 24 個欄位，值為 0.5 的只有：`max.init.M4.s1` 的 pair_index 193、214，`max.init.M4.s2` 的 809，`mean.init.M4.s0` 的 160、332、809。與修訂文字及第 8 節列出的 pair_index 完全相符；M7、last、last5 沒有。已修正。
- Major 2（裝置理由）：「要在同型號 GPU 上重算才能逐位元比對」的說法已刪除，改為只說用的是 E1 的那張卡，並引用 CPU 重建 848/848 一致的結果。與第一輪的發現相符。已修正。
- Minor 1：計畫第 8 節新增 16:41 的紀錄行，標明是 16:50 依查核補記。所列 commit `5186daf`、`89a85e2`（16:42:18）、`11e588f`（16:43:42）都存在，內容與第一輪查到的一致。只附加一行，沒有改動其他行。已修正。
- Minor 2：第 7 節說明與 nvidia-smi 規則字面的差異及不重跑的理由；所引「CPU 與 GPU 逐次風險最大差 1.2e-7，沒有改變任何配對值」與我第一輪的結果（1.19e-7）相符。已處理。
- Nit：「上界都低於 50」改為「小於 50」，「略低於 0.5」改為「略小於 0.5」。已處理。
- 新增的第 8 節修訂紀錄：說明只改文字、沒有重跑、沒有數字改變、V4 判定不變，與 diff 相符。
- 既有檔案：`44c82fa` 之後沒有 commit 再動到 `init_reference*`、`v4_diag_init.py` 或這兩份文件；`audit/results/`、`complementarity/` 沒有變動。G(Hybrid)、I、Delta7 仍是暫不判定，沒有減法校正，max 仍是原本的指標。
- 私人資訊：以 hosts.env 的主機名、mirror 路徑、使用者名稱、e-mail、GPU 識別碼搜尋 `44c82fa` 的內容，沒有命中（唯一命中是 git 的 author 欄位，不是檔案內容）。
- 沒有動到正在執行的工作，也沒有讀任何 r ≥ 1 或 ReAP 新折的模型與分數。

**第二輪判定：通過（pass）**，0 項 major、0 項未處理的 minor。

複查完成時間：2026-12-20 16:52（台北時間）。
