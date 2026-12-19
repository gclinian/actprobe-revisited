# 查核紀錄：E1 計時那 12 次訓練用的是哪一張 GPU

- 時間：2026-12-19 16:52（台北時間）。執行者：主流程（沒有另一個 agent 覆核）。
- 性質：只做逐位元比較，不產生任何新的結果數字；沒有任何結果檔被更動。

## 為什麼要查

E1 的 Hybrid 欄有 180 次訓練，其中 12 次（M4、M6、M7，fold 0、seed 0，四格設定）是 14:50:03–14:50:38 的計時試跑留下來的，全量訓練時沒有重跑。計時的 log 沒有記錄 `CUDA_VISIBLE_DEVICES`，也沒有 `nvidia-smi` 的放置紀錄。server B 有兩張 RTX 3090，index 0 是已知故障的那張（會無聲地給出錯誤的數字，永遠不用）。兩位查核者都把這一點列為 minor（見 [`exp1_ranking.md`](../11_final_v4/exp1_ranking.md) 第 12 節 (d)）。

## 做法

派工前列出四台 server 的 GPU 使用情況（`complementarity/tools/gpu_status.sh 3000`，2026-12-19 16:48:57）：

| server | GPU | 型號 | 記憶體（已用 / 全部，MiB） | 使用率 | 狀態 |
|---|---|---|---|---|---|
| A | 0 | RTX 5090 | 16,731 / 32,607 | 100% | ok（E2 使用中） |
| B | 0 | RTX 3090 | 0 / 24,576 | 0% | EXCLUDED（故障，不用） |
| B | 1 | RTX 3090 | 0 / 24,576 | 0% | ok，**選這一張** |
| C | 0 | RTX 4090 | 15,013 / 24,564 | 100% | ok |
| D | 0 | RTX 4090 | 4,739 / 24,564 | 99% | ok |

在 server B 的 tmux 中以 `CUDA_VISIBLE_DEVICES=1` 執行（16:49:24–16:50:47）：

```
$COMP_PY -B complementarity/scripts/v4_run.py train --root <暫存>/root --out <暫存>/out \
    --arms hybrid --labels true --groups M4,M6,M7 --folds 0 --seeds 0 --workers 1
```

輸出寫到 `$COMP_WORK/audit_tmp/v4_e1_timingcheck/`，不覆寫 `$COMP_WORK/v4/e1/models/` 的原檔。執行第 14 秒時 `nvidia-smi` 顯示：index 0 是 0 MiB，index 1 是 984 MiB，程序在 index 1。

## 結果

把重訓的 12 個 `.npz` 與原本存檔逐一比較（`percall` 陣列 3,000 × 25，以 uint32 位元樣式比較）：

| 項目 | 結果 |
|---|---|
| 比較的模型數 | 12 |
| 逐位元相同 | 12 / 12 |
| 最大絕對差 | 0.0 |
| NaN 的位置、`part`、`keys_sha` | 全部相同 |
| meta：validation loss、最佳 epoch、epoch 數、`y_fit_sha`、`sched_sha1` | 全部相同 |

紀錄檔：[`audit/results/final_1223_v4/e1/timing_gpu_check.json`](../../../audit/results/final_1223_v4/e1/timing_gpu_check.json)。

## 結論

計時的 12 個模型與在正常那張 GPU（index 1）上重訓的結果逐位元相同。連同其他證據（888 次以只看得到 index 1 的方式啟動；C1 (ii) 的 8 次與既有儲存的分數逐位元相同；查核者在 index 1 重訓的 8 個模型逐位元相同），E1 的 908 次訓練都有證據不是出自故障的 GPU。E1 的數字不變。

限制：這是事後的核對。它證明存檔的模型等於正常 GPU 的結果，不能直接證明計時當時用的是哪一張。
