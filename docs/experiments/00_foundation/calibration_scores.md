# W1 校準分數：每個 fold 模型對全部 LIBERO-10 episode 的逐筆分數

## 結果

- **通過。** 5 個 fold × 3 個 training seed 的模型，都已對 L10 的 3,000 筆 episode 重新計分。計分涵蓋每一次 Policy Call，偵測器有 ActProbe full、ActProbe feat_only、SAFE-MLP、SAFE-LSTM 四種。每一組（fold, episode）也都標好它屬於該 fold 的 train、val 還是 test。
- **與既有快取的比對（通過條件）**：每筆 episode 都拿「測試折含有它的那個模型」的分數，和 RQ1 的快取比對。四種偵測器的最大差都在容許範圍內：SAFE-MLP 和 SAFE-LSTM 逐位元相同；ActProbe full 最大差 1.9e-6，feat_only 最大差 9.7e-6，容許值都是 1e-5。主時點與次要時點的成敗配對中，沒有任何一對的判定因此改變。
- **校準集夠大**：每個 fold 的驗證部分都有 80 個場景、480 筆 episode。c = 13 時 480 筆全部仍在執行；c = 25 時仍在執行的最少也有 309 筆（seen_4）。所有 fold 都遠高於 50 筆的下限，不需要啟用預先約定 4.4 的替代作法。
- 數值路徑：每個偵測器在 train、val、test 三個部分都用同一條路徑計算，所以校準分數和測試分數可以直接比較（見「數值路徑」一節）。

## 比對表（通過條件）

`max |diff|` 的定義：拿 `scores_<det>_allfolds.npz` 中 `part == test` 那個 fold 的分數，和 RQ1 快取的分數逐次呼叫相減，取所有 episode 與所有呼叫的最大絕對差。RQ1 快取的檔名是 `results/rep_probes/cache/scores_<name>.npz`，位於 parts 1-3 的 run 目錄。來源：[`check_test_vs_cache.csv`](../../../complementarity/results/00_foundation_calib/check_test_vs_cache.csv)。

| 偵測器 | 對照快取 | 容許值 | seed 0 / 1 / 2 的最大差（campaign 1, 1,000 筆） | seed 0 / 1 / 2 的最大差（campaign 2, 2,000 筆） | 全部最大差 | 結果 |
|---|---|---|---|---|---|---|
| ActProbe full | `scores_full.npz` | 1e-5 | 2.4e-7 / 1.9e-6 / 3.0e-7 | 6.0e-7 / 6.0e-7 / 1.3e-6 | 1.9e-6 | 通過 |
| ActProbe feat_only | `scores_feat_only.npz` | 1e-5 | 2.7e-7 / 2.4e-7 / 4.2e-7 | 1.1e-6 / 3.0e-7 / 9.7e-6 | 9.7e-6 | 通過 |
| SAFE-MLP | `scores_safe_mlp.npz` | 5e-5 | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 通過 |
| SAFE-LSTM | `scores_safe_lstm_tf32emu.npz` | 5e-5（TF32 模擬） | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 通過 |

這些差異會不會改變 Same-scene 配對的判定？我們沿用預先約定第 1、2 節的規則：每對取 running max，`|差| ≤ 1e-6` 記為同分。分別用快取分數和新檔的測試折分數各算一次，再比較兩次的判定。結果是 4 種偵測器 × 3 個 seed × 2 個時點都一樣：c = 13 有 1,190 對，c = 25 有 815 對，**判定改變的配對數都是 0**，兩邊的比例也完全相同。來源：[`check_pairs_vs_cache.csv`](../../../complementarity/results/00_foundation_calib/check_pairs_vs_cache.csv)。舉例來說，ActProbe full 在 c = 13 的三個 seed 比例是 0.5933 / 0.5891 / 0.5933，平均 0.592，和 RQ1 表一致。

ActProbe 會留下約 1e-6 的差，原因是 batch 組成不同。官方 loader 一個 batch 放 64 筆，並 pad 到 batch 內最長的長度。RQ1 每次只把一個 fold 的測試 episode 放進 loader，這裡則是把 3,000 筆一起放進去，所以 float32 的捨入不同。SAFE 兩種模型都逐筆計算，沒有這個問題。

### 輔助比對：驗證部分的分數

訓練時曾把 campaign 1 驗證 episode 的分數存進 `val_scores.npz`，每個模型 160 筆 L10 episode。拿新算的驗證部分分數和它們比較，最大差如下：ActProbe full 1.6e-6、feat_only 1.2e-6、SAFE-MLP 1.1e-5、SAFE-LSTM 2.5e-5。這些存檔是在訓練所用的 GPU 上算的，所以比較結果只作參考，不列入通過條件。差異的大小與 RQ1 摘要中測試折的重現誤差同一量級，表示驗證部分沒有因為其他原因出現偏差。來源：[`check_val_vs_stored.csv`](../../../complementarity/results/00_foundation_calib/check_val_vs_stored.csv)。

## 各 fold 的樣本數

場景（scene）指一個（任務, 初始狀態）組合。「執行中 @c」指 `n_calls ≥ c` 的 episode 數，也就是在 cutoff c 時仍在執行的 episode。驗證部分中執行中的 episode 就是校準集。E 是預先約定中的完全重複試驗集合。來源：[`counts.csv`](../../../complementarity/results/00_foundation_calib/counts.csv)。

| fold | 部分 | 場景 | episode（campaign 1 / 2） | 其中屬於 E | 失敗 | 執行中 @13（失敗 / 成功） | 執行中 @25（失敗 / 成功） | 執行中 @25 且屬於 E | 執行中 @25 的場景 |
|---|---|---|---|---|---|---|---|---|---|
| seen_0 | train | 320 | 1,920（640 / 1,280） | 1,761 | 612 | 1,920（612 / 1,308） | 1,265（612 / 653） | 1,171 | 253 |
| seen_0 | **val** | 80 | 480（160 / 320） | 439 | 144 | **480**（144 / 336） | **331**（144 / 187） | 300 | 69 |
| seen_0 | test | 100 | 600（200 / 400） | 550 | 200 | 600（200 / 400） | 380（200 / 180） | 351 | 76 |
| seen_1 | train | 320 | 1,920（640 / 1,280） | 1,760 | 618 | 1,920（618 / 1,302） | 1,274（618 / 656） | 1,176 | 253 |
| seen_1 | **val** | 80 | 480（160 / 320） | 440 | 147 | **480**（147 / 333） | **315**（147 / 168） | 289 | 68 |
| seen_1 | test | 100 | 600（200 / 400） | 550 | 191 | 600（191 / 409） | 387（191 / 196） | 357 | 77 |
| seen_2 | train | 320 | 1,920（640 / 1,280） | 1,759 | 618 | 1,920（618 / 1,302） | 1,263（618 / 645） | 1,165 | 256 |
| seen_2 | **val** | 80 | 480（160 / 320） | 441 | 160 | **480**（160 / 320） | **331**（160 / 171） | 308 | 66 |
| seen_2 | test | 100 | 600（200 / 400） | 550 | 178 | 600（178 / 422） | 382（178 / 204） | 349 | 76 |
| seen_3 | train | 320 | 1,920（640 / 1,280） | 1,759 | 614 | 1,920（614 / 1,306） | 1,244（614 / 630） | 1,148 | 248 |
| seen_3 | **val** | 80 | 480（160 / 320） | 441 | 148 | **480**（148 / 332） | **318**（148 / 170） | 291 | 65 |
| seen_3 | test | 100 | 600（200 / 400） | 550 | 194 | 600（194 / 406） | 414（194 / 220） | 383 | 85 |
| seen_4 | train | 320 | 1,920（640 / 1,280） | 1,760 | 613 | 1,920（613 / 1,307） | 1,254（613 / 641） | 1,155 | 248 |
| seen_4 | **val** | 80 | 480（160 / 320） | 440 | 150 | **480**（150 / 330） | **309**（150 / 159） | 285 | 66 |
| seen_4 | test | 100 | 600（200 / 400） | 550 | 193 | 600（193 / 407） | 413（193 / 220） | 382 | 84 |

- L10 的每一筆 episode 都至少有 13 次 Policy Call，所以 c = 13 時整個驗證部分都在校準集內。
- 失敗的 episode 一律執行到步數上限（50 次呼叫），所以「執行中 @25」減少的部分全是提早成功的 episode。
- 每個場景恰好落在一個 fold 的測試部分：500 個場景平均分到 5 個 fold，每個 fold 100 個場景、600 筆 episode。
- 要注意驗證部分的來源。這些模型只用 campaign 1 訓練，所以驗證部分中 campaign 1 的 160 筆 episode，曾在訓練時用於 early stopping 與模型挑選；campaign 2 的 320 筆 episode，模型則完全沒看過。兩者都不在測試折內，符合預先約定 4.4 的要求。

## 切分的來源與檢查

- fold 定義來自 run 目錄的 `results/own/audit/folds/all40/seen_<k>.json`，也就是 RQ1 Same-scene 表所用的 all40 SEEN-fold 模型集。每個 fold 檔列出 all40 四個 suite、共 4,000 筆 campaign 1 episode 的 train / val / test 歸屬，比例是 2,560 / 640 / 800。
- L10 中 campaign 1 的 1,000 筆 episode 都在 fold 檔裡明列。campaign 2 的 2,000 筆都沒有列出，因此依它所屬的（task, init）場景，繼承 campaign 1 該場景的歸屬。
- 檢查結果（[`parts.json`](../../../complementarity/results/00_foundation_calib/parts.json)）：
  - 在每個 fold 中，同一場景明列的所有 seed（campaign 1 的 seed 0、1）都落在同一部分。
  - 繼承之後，同一場景的 6 個 seed 也都在同一部分。
  - 每筆 episode 恰好屬於一個 fold 的 test 部分。
  - 這樣得到的測試 fold，和 RQ1 快取的 `fold` 欄完全一致，3,000 筆中 0 筆不符。

## 數值路徑

每個偵測器在三個部分都用同一條路徑。這些路徑與 RQ1 的計分程式相同（`audit/scripts/rep_probes.py`、`audit/scripts/rep_probes_tf32check.py`）：

| 偵測器 | 輸入 | 數值路徑 |
|---|---|---|
| ActProbe full / feat_only | 每次呼叫的 [ACM, TCE]（`results/rep/calls.npz`），以模型存的 train 部分統計量做 z-score（加 1e-7，與官方 `CachedDataset` 相同），加上 t/100 欄與依任務查得的 instruction embedding。feat_only 會把時間欄與 embedding 歸零（`ownaudit_train.py` 的 mask） | CPU fp32，使用官方 `_table1_core.loader` / `predict`，batch 64；每個模型一次對 3,000 筆計分 |
| SAFE-MLP | 第 0 列的 [agent-view, wrist, language] pooled prefix 向量，共 2,880 維，以存檔時的 float16 讀入；用模型存的 train 部分統計量做 z-score，不做 PCA | CPU fp32，使用 repo 的 `safe_mlp.score_episodes`，逐筆計算；分數是 sigmoid 輸出的累加和 |
| SAFE-LSTM | 同 SAFE-MLP | CPU 上模擬 TF32：把 LSTM 輸入 GEMM 的兩個運算元捨入到 TF32（round to nearest, ties away），其餘運算維持 fp32。這和 RQ1 主表所用的 `scores_safe_lstm_tf32emu` 是同一條路徑，可以重現訓練時 GPU 上 cuDNN 的計算結果 |

另外做了三項輸入檢查（`summary.json` 中的 `info_actprobe.json`、`info_safe.json`）：
- 模型存的 norm 統計量，等於重新對該 fold 的 train 部分（all40）做 `fit_norm` 的結果，30 個 ActProbe 模型與 30 個 SAFE 模型全部逐位元相等。
- campaign 1 的 [ACM, TCE] 與 audit 資料集的輸入逐位元相等（1,000 筆）。
- campaign 1 的 hidden state 從原始 campaign 檔讀出時，與 audit shard 逐位元相等（抽查 100 筆）。
- campaign 2 的 hidden state 讀自 valid 版本的 campaign 檔（`data/smolvla_nominal/campaign2_valid`，紀錄中每筆的 GPU 欄都是 1）。原始的 `campaign2` 目錄有部分 episode 是在故障 GPU 上產生的，而且呼叫次數與 `results/rep` 不同，不能使用。

## STAC-Single

STAC-Single 不需要模型，也就沒有 fold 的分別。每次呼叫的分數是 `cumsum(tce)`，`tce` 取自 run 目錄 `results/rep/calls.npz`，鍵為 `keys`、`off`、`tce`，3,000 筆 episode 都有，與 RQ1 的 `rep_analysis.py` 相同。

建立 STAC-Single 的校準分布時，要用和學習式模型同一批 episode：取 `scores_<det>_allfolds.npz` 裡的 `part[k] == 1`（fold k 的驗證部分），再限定 `n_calls ≥ c`，然後在這些 episode 上取 `cumsum(tce)[:c].max()`。

## 檔案格式

檔案位於 server 上的 `$COMP_WORK/calib/`（不進 git），每個 6 MB 以下，四個檔案合計 21 MB：

```
scores_actprobe_full_allfolds.npz
scores_actprobe_feat_only_allfolds.npz
scores_safe_mlp_allfolds.npz
scores_safe_lstm_allfolds.npz          # TF32 模擬版，對應 RQ1 主表的 SAFE-LSTM
```

| 鍵 | 形狀 / 型別 | 內容 |
|---|---|---|
| `keys` | (3000,) str | episode key，順序與 `results/rep/episodes.csv` 的列相同 |
| `off` | (3001,) int64 | episode i 的呼叫落在 `off[i]:off[i+1]`，共 100,744 次呼叫 |
| `campaign`, `seed`, `label`, `n_calls`, `in_E` | (3000,) | label 1 = 失敗 |
| `group` | (3000,) str | 場景 `<task>|init<k>` |
| `part` | (5, 3000) int8 | `part[k, i]`：episode i 在 fold `seen_k` 的部分，0 = train、1 = val、2 = test |
| `test_fold` | (3000,) int8 | 測試部分含有 episode i 的那個 fold |
| `scores` | (5, 3, 100744) float64 | `scores[k, s, off[i]:off[i+1]]`：fold `seen_k`、training seed s 的模型對 episode i 每次呼叫的分數 |
| `meta_json` | str | 偵測器、部分名稱、數值路徑 |

讀取範例：

```python
z = np.load(f"{COMP_WORK}/calib/scores_safe_lstm_allfolds.npz")
k, s, c = 0, 0, 13
cal = [z["scores"][k, s, z["off"][i]:z["off"][i] + c].max()
       for i in range(3000) if z["part"][k, i] == 1 and z["n_calls"][i] >= c]      # 校準分布
test = [z["scores"][z["test_fold"][i], s, z["off"][i]:z["off"][i] + c].max() for i in range(3000)]
```

## 重跑方式

程式在 [`complementarity/src/comp/rescore.py`](../../../complementarity/src/comp/rescore.py)（函式庫）與 [`complementarity/scripts/rescore_folds.py`](../../../complementarity/scripts/rescore_folds.py)（入口）。全程只用 CPU，總計約 2 分鐘。這次在 server A 上執行，ActProbe 用 1 個 process，SAFE 用 5 個 worker。

```bash
source complementarity/env.sh
export CUDA_VISIBLE_DEVICES=
nice -n 10 $COMP_PY -B complementarity/scripts/rescore_folds.py score --family actprobe   # 約 10 秒
nice -n 10 $COMP_PY -B complementarity/scripts/rescore_folds.py score --family safe --workers 5   # 約 1.5 分鐘
nice -n 10 $COMP_PY -B complementarity/scripts/rescore_folds.py check   # 比對與計數，寫入 $COMP_WORK/out/00_foundation_calib/
```

已完成的偵測器檔案會被跳過，要重算請加 `--force`。執行中若出現 `$COMP_WORK/calib/STOP`，程式會在模型之間停下。這次使用的磁碟空間：`$COMP_WORK/calib` 21 MB、`out/00_foundation_calib` 24 KB。
