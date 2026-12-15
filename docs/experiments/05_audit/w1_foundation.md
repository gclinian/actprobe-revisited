# 獨立查核：W0 foundation（comp.data / comp.pairs 與 Reproduction 檢查）

## 結論

**通過，沒有 blocker 或 major 問題。** 我用自己寫的程式，不經過 `comp.pairs`，直接從 `episodes.csv`、`calls.npz` 與 `scores_*.npz` 重算 c = 13 與 c = 25 的 Same-scene 表。配對數、場景數、AUROC、兩種 bootstrap 區間端點、與 STAC-Single 的差值，和發表的表（`audit/results/rep_probes/matched_pairs.csv`、`paired_diff.csv`），以及 worker 的表（`complementarity/results/00_foundation/table_c13_c25.csv`）都一致。最大絕對差是 9.7e-17，只有浮點捨入誤差。預先約定第 6 節的 Reproduction 檢查確實通過。

查核程式（不納入版控）放在 server 上的 `$COMP_WORK/audit_tmp/foundation/`（`indep.py`、`pv.py`）。整個查核只用 CPU，沒有用 GPU。

## 獨立重算（不經 comp.pairs）

做法：場景 = `episodes.csv` 中所有 (task, init)，依字串排序。配對 = 集合 E（`in_E == 1`）中同一場景的每一組（失敗，成功），成功那次 `n_calls ≥ c` 才納入。STAC-Single = 每次呼叫 `tce` 的累積和。Episode 分數 = 第 0 到 c−1 次呼叫的最大值。同分規則：STAC-Single 用完全相等，學習式模型用 `|差| ≤ 1e-6`。學習式模型先在每一對上取三個 seed 配對值的平均，再做 bootstrap。bootstrap 權重由我自己依 `default_rng(20261118)` 產生。

| cutoff | 監控器 | AUROC | [init] | [task] | 與發表值的最大 \|差\| | 與 worker 值的最大 \|差\| |
|---|---|---|---|---|---|---|
| c = 13 | STAC-Single | 0.6067 | [0.5613, 0.6500] | [0.5407, 0.6861] | 0 | 0 |
| c = 13 | SAFE-LSTM（seed 平均） | 0.5780 | [0.5396, 0.6154] | [0.5218, 0.6469] | 0 | 0 |
| c = 13 | SAFE-LSTM − STAC-Single | −0.0287 | [−0.0757, 0.0153] | [−0.0575, −0.0031] | 9.7e-17 | 9.7e-17 |
| c = 13 | ActProbe full | 0.5919 | [0.5531, 0.6299] | [0.5180, 0.6715] | 0 | 0 |
| c = 13 | SAFE-MLP | 0.5725 | [0.5373, 0.6086] | [0.5113, 0.6450] | 0 | 0 |
| c = 13 | ActProbe feat_only | 0.5835 | [0.5402, 0.6235] | [0.5215, 0.6487] | 0 | 0 |
| c = 25 | STAC-Single | 0.7546 | [0.7075, 0.8005] | [0.6804, 0.8329] | 0 | 0 |
| c = 25 | SAFE-LSTM（seed 平均） | 0.6937 | [0.6488, 0.7353] | [0.6211, 0.7614] | 0 | 0 |
| c = 25 | SAFE-LSTM − STAC-Single | −0.0609 | [−0.1058, −0.0171] | [−0.0937, −0.0321] | 8.3e-17 | 8.3e-17 |
| c = 25 | ActProbe full | 0.7399 | [0.7008, 0.7773] | [0.6669, 0.8113] | 0 | 0 |
| c = 25 | SAFE-MLP | 0.7074 | [0.6645, 0.7495] | [0.6029, 0.8092] | 0 | 0 |
| c = 25 | ActProbe feat_only | 0.7481 | [0.7036, 0.7909] | [0.6816, 0.8179] | 0 | 0 |

ActProbe full、SAFE-MLP、feat_only 與它們對 STAC-Single 的差值也一起重算，最大差同樣不超過 9.7e-17。

計數（我自己的程式）：c = 13 為 1,190 對 / 188 個場景 / 10 個任務，c = 25 為 815 對 / 151 個場景 / 10 個任務，和預先約定的數字相同。

SAFE-LSTM 各 seed 的 AUROC：c = 13 為 0.5761 / 0.5689 / 0.5891（sd 0.0102），c = 25 為 0.7018 / 0.6798 / 0.6994（sd 0.0121），與發表的 ± 0.010、± 0.012 相符。

## 其他查核

| 項目 | 結果 |
|---|---|
| bootstrap 的 [init] 是否在各任務內重抽場景 | 是：2,000 次重抽中，每次每個任務的權重總和都等於 50（該任務的場景數） |
| bootstrap 的 [task] 是否以任務為單位重抽 | 是：同一任務內的權重都相同，每次任務重數總和為 10 |
| 我產生的權重與 `rep_common.boot_weights` | 逐位相同（[init] 與 [task] 都是） |
| 差值是否用同一組重抽樣本 | 是：`bootstrap_distribution(A − B)` 與 `bootstrap_distribution(A) − bootstrap_distribution(B)` 最大差 2.4e-16 |
| seed 平均的區間是否逐次重算 | 是：逐次重抽的 seed 平均，等於三個 seed 各自重抽值的平均（最大差 2.2e-16） |
| 97.5% 區間 | STAC-Single c = 13 [init] 為 [0.5552, 0.6576]，與我直接取 1.25 / 98.75 百分位的結果相同；文件中的 97.5% 表與 `table_c13_c25.csv` 一致 |
| 配對清單 `pairs_c13.csv`、`pairs_c25.csv` | 與我自己建立的配對集合完全相同（1,190、815 對） |
| 配對值 `pair_values_c*.csv` | STAC-Single 與各 seed 欄位完全相同；`__mean` 欄用 `float_precision="round_trip"` 讀取時完全相同（pandas 預設讀法在 1/3 一類的值上會差 1 ulp，無實質影響） |
| 配對中失敗 episode 短於 cutoff 的數目 | c = 13、c = 25 都是 0，所以「不足 c 次時取全部呼叫」的處理沒有作用 |
| `n_calls` 與 `calls.npz` 的 offset 是否一致 | 3,000 筆全部一致 |
| 同一場景的 E episode 是否落在不同測試折 | 0 個場景跨折 |
| 通用入口 `evaluate_new`：STAC-Single 取負號 | c = 13：0.39328 = 1 − 0.60672；[init] 區間 [0.3500, 0.4387] = 1 − STAC 區間的兩端（對調）；與 STAC-Single 的差 = −0.21345 = 1 − 2 × 0.60672。c = 25：0.24540 = 1 − 0.75460，同樣成立。STAC-Single 在這些配對上沒有同分，所以結果與 tol 無關 |
| 通用入口：三個 seed 的隨機分數 | c = 13 為 0.476 [0.449, 0.501]，c = 25 為 0.470 [0.439, 0.501]，接近 0.5 |
| 通用入口：缺少 episode、或分數為 NaN | 分別報 KeyError、ValueError，不會默默略過 |
| 自我測試 `test_pairs.py --data` | 10 / 10 個合成測試通過，真實資料檢查通過 |
| 是否寫入第一到三部分的 run 目錄 | 程式只讀；`results/rep`、`results/rep_probes`、`results/own` 中沒有 2026-12-14 之後修改的檔案 |
| 版控檔案中的私人識別資訊 | 以私人 pattern 檢查 worker 的程式、文件與結果檔，沒有命中 |
| 檔案大小 | 最大的是 `pair_values_c13.csv`，0.83 MB，低於 3 MB |
| 磁碟用量 | `$COMP_WORK/out/00_foundation` 2.8 MB；我的查核目錄 12 KB |
| GPU | 這個工作不需要 GPU，worker 與我都沒有用 |

## 發現的小問題（minor）

1. `evaluate_new` 的 `tol` 預設是 1e-6。對 RQ2 的融合分數（百分位平均）或其他非學習式分數，預先約定沒有明定同分規則，呼叫端應自行決定並寫明。這是文件層面的提醒，不影響目前的結果。
2. `pairs_c13_and_c25.csv` 與 `pairs_c25.csv` 內容相同（成功 episode 在 c = 25 仍在執行，必然在 c = 13 也在執行）。worker 已在報告中說明。
3. `pair_values_c*.csv` 的 `__mean` 欄用 pandas 預設方式讀回時，有 1 ulp 的差異。若後續要做完全相等的比對，請用 `float_precision="round_trip"`，或從各 seed 欄位重算。

## 偏離

我沒有發現未申報的偏離。定義（配對、cutoff、同分、seed 平均、bootstrap）都與預先約定第 1、2 節及第二部分的程式一致。
