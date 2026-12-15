# 獨立查核：W1 校準分數（每個 fold 模型對全部 LIBERO-10 episode 的分數）

## 結論

**通過，沒有 blocker 或 major 問題。** 我寫了自己的程式，不 import `comp.rescore`，直接從 fold 檔、模型 checkpoint 與 parts 1-3 的快取重算。查核涵蓋四件事，worker 的說法都成立：

- train / val / test 的歸屬正確。
- 測試折分數與快取一致，在容許值內。
- 驗證部分的分數確實由該 fold 自己的模型算出，不是測試分數的複製。
- 校準集的計數正確。

我只找到三個 minor 問題（見最後一節）。

查核程式（不納入版控）放在 server 上的 `$COMP_WORK/audit_tmp/calibration/`（`indep_calib.py`、`mlp_eq.py`），結果寫在同一目錄的 `result.json`，共使用 24 KB。整個查核只用 CPU（`CUDA_VISIBLE_DEVICES=""`），沒有用 GPU。

## 1. 切分（自己解析 fold 檔）

做法：從 run 目錄的 `results/own/audit/folds/all40/seen_<k>.json` 讀出每個 id，用 `<task>|seed<s>|init<i>` 解析出場景（task, init），自己建立 `part[k, i]`。

| 檢查 | 結果 |
|---|---|
| 同一 fold 內有沒有 id 重複出現（同一部分內或跨部分） | 5 個 fold 都是 0 |
| 有沒有場景同時出現在兩個部分（例如 test 與 val，或 test 與 train） | 5 個 fold 都是 0（以 all40 全部 4,000 筆 campaign 1 id 檢查） |
| 每個場景的 seed 數 | 500 個場景都正好 6 個 seed |
| 同一場景的 6 個 seed 是否在同一部分 | 5 個 fold 都是 |
| 每筆 episode 落在幾個 fold 的 test 部分 | 3,000 筆都正好 1 個 |
| `episodes.csv` 的 `group` 是否等於 `task|init<k>` | 3,000 筆都是 |
| 我的 `part` 與 `test_fold` 和 worker 四個 `scores_<det>_allfolds.npz` 中的是否相同 | 四個檔案都完全相同 |
| 測試折是否與快取的 `fold` 欄一致 | 隨機抽 300 筆、3 個 seed，0 筆不符 |

## 2. 測試折分數與快取（隨機抽樣 300 筆）

做法：用 `default_rng(777)` 隨機抽 300 筆 episode，涵蓋 3 個 seed 與所有呼叫。取 worker 檔中測試折模型的分數，與 `results/rep_probes/cache/scores_<name>.npz` 比對，計算最大絕對差。

| 偵測器 | 對照快取 | 容許值 | 我量到的最大差 | worker 報告的全體最大差 |
|---|---|---|---|---|
| ActProbe full | `scores_full.npz` | 1e-5 | 4.8e-7 | 1.9e-6 |
| ActProbe feat_only | `scores_feat_only.npz` | 1e-5 | 8.3e-7 | 9.7e-6 |
| SAFE-MLP | `scores_safe_mlp.npz` | 5e-5 | 0 | 0 |
| SAFE-LSTM | `scores_safe_lstm_tf32emu.npz` | 5e-5 | 0 | 0 |

我的抽樣最大差都不超過 worker 報告的全體最大差，兩者一致。

## 3. 非測試部分的分數：用我自己的前向計算重算

光看測試折和快取一致，無法證明驗證部分的分數是對的模型算的。所以我另外寫了前向計算：

- SAFE：用 `torch.nn.Linear` / `torch.nn.LSTM` 直接載入 state dict。
- ActProbe：用官方 `ActProbeNet` 逐筆計算，不經 worker 用的 batch loader。

做法：每個 fold 抽 30 筆 val 與 10 筆 train episode（含 campaign 1 與 2），用該 fold 3 個 seed 的模型重算，再和 worker 檔中同一 (fold, seed) 的分數比對。

- SAFE 的輸入：campaign 1 取自 audit shard；campaign 2 取自 `campaign2_valid` 的原始檔，並確認 `gpu == "1"`。
- 標準化：用 checkpoint 存的 norm 統計量。
- SAFE-LSTM：用 CPU 的一般 fp32，不做 TF32 模擬，所以預期會有 TF32 等級的差距。

表中「episode×模型」是 episode 與模型組合的數量。

| 偵測器 | 部分 | episode×模型 | 最大差 | 判讀 |
|---|---|---|---|---|
| ActProbe full | val | 450 | 2.2e-6 | 一致（batch 組成不同造成的 fp32 捨入） |
| ActProbe full | train | 150 | 4.5e-7 | 一致 |
| ActProbe feat_only | val | 450 | 5.2e-6 | 一致 |
| ActProbe feat_only | train | 150 | 6.0e-7 | 一致 |
| SAFE-MLP | val | 450 | 3.8e-6 | 一致 |
| SAFE-MLP | train | 150 | 3.8e-6 | 一致 |
| SAFE-LSTM | val | 450 | 7.7e-4 | 符合 plain fp32 對 TF32 模擬的預期差距（任務規定的容許值為 2e-3） |
| SAFE-LSTM | train | 150 | 3.4e-4 | 同上 |

結論：驗證部分的分數確實來自該 fold 自己的模型，而且數值路徑與測試部分相同。worker 的 `check_val_vs_stored.csv` 與訓練時存的 `val_scores.npz` 也一致，最大差 2.5e-5。

## 4. 驗證分數是不是測試分數的複製

做法：對每筆 episode，拿它的測試折模型分數（seed 0）和其他 4 個 fold 模型的分數逐一比較，共 12,000 組。

| 偵測器 | 與測試折完全相同的組數 | 兩個 fold 的整個分數陣列完全相同的組數 | seed 0 與 seed 1 完全相同的 fold 數 | fold 0 對 fold 1 的中位數絕對差 |
|---|---|---|---|---|
| ActProbe full | 0 / 12,000 | 0 | 0 | 0.018 |
| ActProbe feat_only | 0 / 12,000 | 0 | 0 | 0.033 |
| SAFE-MLP | 370 / 12,000 | 0 | 0 | 0.448 |
| SAFE-LSTM | 0 / 12,000 | 0 | 0 | 0.018 |

SAFE-MLP 有 370 組完全相同，原因是 sigmoid 飽和：這 370 組的分數序列都正好是 1, 2, …, T（每次呼叫的輸出都是 1.0，累加和就是整數）。這是模型本身的行為，不是複製。其中 292 組在 train 部分，78 組在 val 部分。

## 5. 重新計數

我用自己的程式，從自己建立的 `part` 與 `episodes.csv` 重算每個 fold 每個部分的計數，項目包括：場景數、episode 數、失敗數、c = 13 與 c = 25 仍在執行的 episode 數（含其中的失敗數）、c = 25 仍在執行且屬於 E 的數量。和 worker 的 `counts.csv` 逐格比對，**0 格不同**。

校準集（val 部分仍在執行的 episode）的大小：

| fold | val episode | 執行中 @13 | 執行中 @25 | 執行中 @25 且屬於 E |
|---|---|---|---|---|
| seen_0 | 480 | 480 | 331 | 300 |
| seen_1 | 480 | 480 | 315 | 289 |
| seen_2 | 480 | 480 | 331 | 308 |
| seen_3 | 480 | 480 | 318 | 291 |
| seen_4 | 480 | 480 | 309 | 285 |

最小值 309 遠高於 50，所以不需要預先約定 4.4 的替代作法。

另外確認了文件中的兩個敘述：

- 956 筆失敗 episode 全部是 50 次呼叫。
- L10 每筆 episode 最少有 15 次呼叫。文件說「至少 13 次」，敘述正確。

## 6. 其他檢查

- **寫入範圍**：worker 的程式只寫 `$COMP_WORK/calib/` 與 `$COMP_WORK/out/00_foundation_calib/`。run 目錄中只有 `logs/sensor/gpu_log.csv` 在 worker 執行之後有變動。這是既有的 GPU 感測紀錄器在寫，worker 的程式沒有寫這個檔。
- **私人資訊**：worker 的追蹤檔案中沒有主機名稱、絕對路徑、使用者名稱或 e-mail。
- **GPU**：worker 報告沒有使用 GPU；程式開頭就設定 `CUDA_VISIBLE_DEVICES=""`，與報告相符。
- **磁碟**：`$COMP_WORK/calib` 實測 21 MB，與報告相同。
- **與預先約定的關係**：4.4 要求校準分布取自「不在測試折內」的驗證部分。worker 的作法符合這項要求。

## 發現的問題（全部是 minor）

1. **有一項檢查在某種情況下無法失敗。** `rescore.fold_parts` 用 `{i: p for p in PART_NAMES for i in fx[p]}` 建立對照表。如果同一個 id 同時列在兩個部分，後面的會覆蓋前面的，所以「場景只在一個部分」這項檢查發現不了這種錯誤。我另外確認過，fold 檔中沒有任何重複的 id，所以結果不受影響。
2. **驗證部分中的 campaign 1 episode 不是完全沒看過的資料。** 每個 fold 的 160 筆 campaign 1 驗證 episode 在訓練時用於 early stopping 與模型挑選；另外 320 筆 campaign 2 episode 則完全沒用過。worker 在文件與 open issues 中已寫明這一點。這不違反 4.4，但 W3 最好以「只用 campaign 2」作為敏感度檢查。
3. **留下一個空目錄。** `$COMP_WORK/calib/parts/` 是空的。這只是外觀問題。
