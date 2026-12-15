# W0：RQ1 Same-scene 表的重現

## 結果

**Reproduction 檢查通過。** 新寫的共用程式（`complementarity/src/comp/`）重算第二部分（part 2）的 Same-scene 表，在主時點（c = 13）與次要時點（c = 25）：

- 配對數、場景數、任務數與發表的表完全相同：c = 13 為 1,190 對 / 188 個場景 / 10 個任務，c = 25 為 815 對 / 151 個場景 / 10 個任務。
- 所有 AUROC、seed 標準差、各 seed 數值、兩種 bootstrap 區間端點，以及對 STAC-Single 的差值與其區間，和發表的 CSV（全精度）比較，最大絕對差為 9.7e-17，也就是只有浮點捨入誤差。通過標準是 0.001。
- 共比對 318 個數值與 162 個計數，全部在 `complementarity/results/00_foundation/reproduction.csv`；判定與各項檢查在 `gate.json`。

因此 RQ2、RQ3 可以直接使用 `comp.pairs` 的配對與 bootstrap，得到的區間和 RQ1 使用同一組重抽樣本。

## 比較表

數字的來源：「發表」= `audit/results/rep_probes/summary.md` 主表（`matched_pairs.csv`、`paired_diff.csv`）；「重算」= `complementarity/results/00_foundation/table_c13_c25.csv`。兩者在三位小數下完全相同，所以只列一次。學習式模型是三個 training seed 的平均（± seed 間標準差），區間是 seed 平均的區間。

標籤定義：

- **[init]**：在各任務內以場景（初始狀態）為單位重抽的 95% 區間（主要區間）。
- **[task]**：以任務為單位重抽的 95% 區間。
- **差值**：該監控器減 STAC-Single，單位是百分點（AUROC × 100），在相同配對、相同重抽樣本上計算。

| cutoff | 監控器 | Same-scene AUROC | [init] | [task] | 差值（點）[init] | 配對 / 場景 / 任務 | 重算 − 發表，最大 \|差\| |
|---|---|---|---|---|---|---|---|
| c = 13 | STAC-Single | 0.607 | [0.561, 0.650] | [0.541, 0.686] | — | 1190 / 188 / 10 | < 1e-16 |
| c = 13 | tce | 0.567 | [0.521, 0.612] | [0.503, 0.638] | −3.9 [−7.6, −0.2] | 1190 / 188 / 10 | < 1e-16 |
| c = 13 | ActProbe full | 0.592 ± 0.002 | [0.553, 0.630] | [0.518, 0.672] | −1.5 [−4.6, 1.7] | 1190 / 188 / 10 | < 1e-16 |
| c = 13 | ActProbe feat_only | 0.583 ± 0.002 | [0.540, 0.623] | [0.521, 0.649] | −2.3 [−5.7, 1.4] | 1190 / 188 / 10 | < 1e-16 |
| c = 13 | SAFE-MLP | 0.573 ± 0.013 | [0.537, 0.609] | [0.511, 0.645] | −3.4 [−7.9, 1.1] | 1190 / 188 / 10 | < 1e-16 |
| c = 13 | SAFE-LSTM | 0.578 ± 0.010 | [0.540, 0.615] | [0.522, 0.647] | −2.9 [−7.6, 1.5] | 1190 / 188 / 10 | < 1e-16 |
| c = 25 | STAC-Single | 0.755 | [0.708, 0.800] | [0.680, 0.833] | — | 815 / 151 / 10 | < 1e-16 |
| c = 25 | tce | 0.676 | [0.620, 0.727] | [0.593, 0.753] | −7.9 [−13.3, −2.7] | 815 / 151 / 10 | < 1e-16 |
| c = 25 | ActProbe full | 0.740 ± 0.011 | [0.701, 0.777] | [0.667, 0.811] | −1.5 [−4.9, 1.9] | 815 / 151 / 10 | < 1e-16 |
| c = 25 | ActProbe feat_only | 0.748 ± 0.013 | [0.704, 0.791] | [0.682, 0.818] | −0.7 [−4.0, 2.5] | 815 / 151 / 10 | < 1e-16 |
| c = 25 | SAFE-MLP | 0.707 ± 0.014 | [0.664, 0.750] | [0.603, 0.809] | −4.7 [−9.5, −0.1] | 815 / 151 / 10 | < 1e-16 |
| c = 25 | SAFE-LSTM | 0.694 ± 0.012 | [0.649, 0.735] | [0.621, 0.761] | −6.1 [−10.6, −1.7] | 815 / 151 / 10 | < 1e-16 |

另外也重現了發表表格中的 seed ensemble 列（三個 seed 逐次分數平均後再算）、SAFE-LSTM（CPU fp32，敏感度列）與 ActProbe lang_only（sanity，恆為 0.500），同樣全部一致（`reproduction.csv`）。

### 97.5% 區間（Holm 校正用）

預先約定第 7 節要求主要比較同時報 97.5% 區間。程式對每一列都輸出 97.5% 區間（`table_c13_c25.csv` 的 `*_975` 欄）。各監控器本身的 97.5% [init] 區間：

| 監控器 | c = 13 | c = 25 |
|---|---|---|
| STAC-Single | [0.555, 0.658] | [0.700, 0.808] |
| tce | [0.515, 0.616] | [0.610, 0.733] |
| ActProbe full | [0.547, 0.635] | [0.696, 0.784] |
| ActProbe feat_only | [0.535, 0.632] | [0.696, 0.797] |
| SAFE-MLP | [0.533, 0.614] | [0.657, 0.756] |
| SAFE-LSTM | [0.532, 0.620] | [0.642, 0.739] |

這些是新的數字，第二部分沒有發表過，所以沒有可比對的對象。

## 定義（從第二部分的程式確認，不是猜的）

| 項目 | 定義 | 依據 |
|---|---|---|
| STAC-Single | 每次 Policy Call 的 `tce` 的累積和（`np.cumsum(tce)`） | `audit/scripts/rep_analysis.py`，`Data.series` |
| Episode 在 cutoff c 的分數 | 第 0 到 c−1 次呼叫的最大值；episode 不足 c 次時取全部呼叫 | `rep_probes.py` 的 `rmax_at`。實際上在 c = 13、25，沒有任何配對的失敗 episode 短於 c（`gate.json`） |
| 配對 | 同一場景內、集合 E 中的每一組（失敗，成功）；成功那次 `n_calls ≥ c` 才納入 | `rep_analysis.build_pairs(D, "E")` 與 `rep_probes.analyze` |
| 同分 | STAC-Single、tce 用完全相等；學習式模型 `|差| ≤ 1e-6` | `rep_probes.py` 的 `TOL` 與 A4 規則 |
| SAFE-LSTM 主列 | TF32 模擬分數（`scores_safe_lstm_tf32emu.npz`），CPU fp32 只作敏感度列 | `rep_probes.py` 的 `CACHE_NAME` |
| 場景順序與 bootstrap | 500 個 (task, init) 依字串排序；`numpy.random.default_rng(20261118)`，先在各任務內多項分配重抽場景，再重抽任務 | `rep_common.boot_weights`；本程式的權重與它逐位相同（`gate.json`：`boot_weights_equal_rep_common`） |
| 區間 | 2,000 次重抽，每次的值 = Σ(權重 × 場景內配對值總和) / Σ(權重 × 場景內配對數)，取 2.5 與 97.5 百分位 | `rep_analysis.pair_stats`、`rep_common.ci` |

## 其他檢查（`gate.json` 的 `checks`）

| 檢查 | 結果 |
|---|---|
| bootstrap 權重與 `rep_common.boot_weights` 逐位相同 | 是 |
| 500 個場景與第二部分使用的 twin table 相同 | 是 |
| 每個 episode 都有測試折；E 中各折 episode 數 | 3,000 筆都有；E 中 5 折各 550 筆 |
| 所有學習式模型快取的折別一致 | 是 |
| run 目錄中的發表 CSV 與 repository 中的副本相同 | 是 |
| 兩個時點都有的配對 | 815 對。成功 episode 在 c = 25 仍在執行，必然在 c = 13 也在執行，所以這個集合等於 c = 25 的配對 |

## 產出檔案（`complementarity/results/00_foundation/`）

| 檔案 | 內容 |
|---|---|
| `gate.json` | 通過與否、最大差、計數、各項檢查 |
| `reproduction.csv` | 每個比對的數值：重算值、發表值、絕對差 |
| `table_c13_c25.csv` | 重算的整張表（含 seed ensemble、與 STAC-Single 的差值、95% 與 97.5% 區間） |
| `pairs_c13.csv`、`pairs_c25.csv`、`pairs_c13_and_c25.csv` | 可重現的配對清單：pair_id、task、init、失敗與成功 episode 的 key、兩者的呼叫次數 |
| `pair_values_c13.csv`、`pair_values_c25.csv` | 每一對在每個監控器、每個 seed 的配對值（1 / 0.5 / 0），另有 seed 平均（`__mean`）與 ensemble（`__ens`）；給 RQ2 用 |
| `per_task_c13.csv`、`per_task_c25.csv` | 各任務的配對數、場景數與各監控器的配對平均（不含區間） |

Episode key 的格式是 `<task>|seed<s>|init<i>`，和 `episodes.csv` 相同。

## 如何重跑

在任一台 server 上（只用 CPU，約 1 秒）：

```bash
source <mirror>/complementarity/env.sh
$COMP_PY -B complementarity/scripts/test_pairs.py --data        # 10 個合成資料測試 + 真實資料檢查
$COMP_PY -B complementarity/scripts/rq1_reproduce.py            # 輸出到 $COMP_WORK/out/00_foundation
```

本機再執行 `bash complementarity/tools/fetch_results.sh 00_foundation` 取回結果。程式只讀第一到三部分的 run 目錄，只寫 `$COMP_WORK`。

`test_pairs.py` 的合成測試涵蓋：可手算的配對與 AUROC、手算的 bootstrap 值、兩種同分規則、完美與隨機的監控器、恆定分數（全部同分）、配對差的對稱性與「同一重抽樣本上差的分布 = 兩個分布相減」、分數單調轉換不變、seed 平均的區間、95% 與 97.5% 百分位、缺 episode 時報錯。

## 偏離

無。沒有改動任何定義。
