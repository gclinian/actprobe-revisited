# `comp` 共用程式介面（W0）

給 RQ2、RQ3 與稽核的 agent 使用。程式在 `complementarity/src/comp/`，`complementarity/env.sh` 已把它放進 `PYTHONPATH`。所有路徑都經由 `ACTPROBE_AUDIT_ROOT`，只讀不寫。已用第二部分的表驗證過（見 [`reproduction.md`](reproduction.md)），配對與 bootstrap 和 RQ1 完全相同。

```bash
source <mirror>/complementarity/env.sh
$COMP_PY -B -c "from comp import pairs as CP; print(CP.evaluate('stac_single', 13).row())"
```

## 最常用：評估一個新的監控器

```python
from comp import data as CD, pairs as CP

# my_scores: {episode key: 該 episode 在 cutoff c 的分數}；三個 seed 就給 list of dict
df = CP.evaluate_new([seed0, seed1, seed2], c=13, tol=1e-6, baseline="stac_single")
#   row          point   init_lo init_hi task_lo task_hi init_lo_975 ... n_pairs n_cells n_tasks seed0 seed1 seed2 sd_seeds
#   detector     0.6..   ...
#   minus_stac_single  (同一配對、同一重抽樣本上的差值)
```

注意：

- 分數必須已經是「cutoff 時的分數」，也就是第 0 到 c−1 次呼叫的最大值。逐次分數可以自己取 `max(per_call[:c])`。
- key 是 `episodes.csv` 的 `key`（格式 `<task>|seed<s>|init<i>`）。c 時點所有配對用到的 episode 都必須有分數，否則 `KeyError`。
- `tol`：學習式分數用 1e-6，完全相等才算同分的分數用 0。給 dict 時必填。
- 回傳的欄位：`point` 是 Same-scene AUROC（配對值平均）；`init_*` 是在任務內重抽場景的區間（主要），`task_*` 是重抽任務的區間；沒有後綴是 95%，`_975` 是 97.5%（Holm 用）。

## `comp.data`

| 函式 / 常數 | 說明 | 例子 |
|---|---|---|
| `DETECTORS` | `stac_single, tce, actprobe_full, actprobe_feat_only, actprobe_lang_only, safe_mlp, safe_lstm, safe_lstm_fp32`。`safe_lstm` 是 RQ1 主列用的 TF32 模擬分數；`safe_lstm_fp32` 是敏感度列 | `CD.DETECTORS` |
| `DETERMINISTIC`, `LEARNED`, `SEEDS = (0, 1, 2)` | 免訓練 / 學習式監控器，training seed | |
| `CUTOFF_MAIN = 13`, `CUTOFF_SECOND = 25`, `cutoff_of_fraction(q)` | 主、次要時點；`ceil(q × 500 / 10)` | `CD.cutoff_of_fraction(0.25) == 13` |
| `episodes() -> DataFrame` | 3,000 筆 episode（`episodes.csv` 的欄位 + `cell = (task, init)`）。有快取，請勿原地修改 | `CD.episodes().query("in_E == 1")` |
| `episodes_E() -> DataFrame` | 集合 E 的 2,750 筆 | `len(CD.episodes_E()) == 2750` |
| `per_call(det, seed=None) -> {key: ndarray}` | 每次 Policy Call 的分數。`stac_single`、`tce` 用 `seed=None`；學習式用 0、1、2 或 `"ens"`（三個 seed 逐次平均） | `CD.per_call("safe_lstm", 0)[key][:13]` |
| `score_at(det, c, seed=None) -> {key: float}` | Cutoff c 的 episode 分數 = 第 0 到 c−1 次呼叫的最大值（episode 較短時取全部） | `CD.score_at("stac_single", 13)` |
| `scores_at(det, c)` | 免訓練：一個 dict；學習式：三個 seed 的 list | `CD.scores_at("actprobe_full", 25)` |
| `folds() -> {key: "seen_k"}` | 每個 episode 所在的測試折（該 episode 的學習式分數來自這一折的模型） | `CD.folds()[key]` |
| `tie_tol(det)` | 0（stac_single、tce）或 1e-6（學習式） | `CD.tie_tol("safe_lstm") == 1e-6` |
| `episode_scores_table(c)` | 寬表：每個 episode 一列，每個監控器 / seed 一欄的 cutoff 分數，加上 fold、fail、n_calls | `CD.episode_scores_table(13)` |
| `audit_root()` | `ACTPROBE_AUDIT_ROOT` 的 `Path` | |

## `comp.pairs`

| 函式 / 類別 | 說明 | 例子 |
|---|---|---|
| `build_pairs(c) -> PairSet` | c 時點的配對（E 中同場景的每組失敗 × 成功，成功那次 `n_calls ≥ c`）。有快取 | `P = CP.build_pairs(13); P.n_pairs, P.n_cells, P.n_tasks  # 1190, 188, 10` |
| `PairSet` | 欄位 `c, f_key, s_key, gi（場景編號）, task, init, Lf, Ls`；`subset(mask)`、`table()`（DataFrame，含 `pair_id`） | `P.subset(P.task == t)` |
| `common_pairs(*cutoffs)` | 各時點都有的配對 | `CP.common_pairs(13, 25).n_pairs  # 815` |
| `all_pairs()` | 未套用 cutoff 前的全部配對 | |
| `cells() -> (cells, g_task, tasks)` | 500 個場景（排序後）、各場景的任務編號、任務名 | |
| `pair_values(scores, P, tol) -> ndarray` | 一個分數 dict 的配對值（1 / 0.5 / 0） | `v = CP.pair_values(CD.score_at("tce", 13), P, 0.0)` |
| `pair_value_matrix(scores, P, tol)` | (seed 數, 配對數)；`scores` 可為 dict 或 list of dict | `M = CP.pair_value_matrix(CD.scores_at("safe_lstm", 13), P, 1e-6)` |
| `compare_scores(a, b, tol)` | 逐元素比較，回傳 1 / 0.5 / 0 | `CP.compare_scores([1, 0], [0, 0], 0.0)  # [1, 0.5]` |
| `evaluate(scores, c_or_P, tol=None, levels=(0.95, 0.975)) -> Stat` | Same-scene AUROC 與兩種 bootstrap 區間。`scores` 可為監控器名稱（自動載入、自動選 tol）、dict、或 list of dict（seed 平均，區間在每次重抽重新計算 seed 平均） | `st = CP.evaluate("safe_lstm", 13); st.point, st.lo("init"), st.hi("init", 0.975)` |
| `difference(a, b, c_or_P, tol_a=None, tol_b=None) -> Stat` | AUROC(a) − AUROC(b)，同一配對、同一重抽樣本。a 有多個 seed 時 `per_seed` 為各 seed 減 b | `d = CP.difference("safe_lstm", "stac_single", 13); 100 * d.point  # -2.9` |
| `bootstrap(values, P) -> Stat` | 任何逐對數值（例如「兩個監控器只有一個答對」的指標）的配對加權平均與區間 | `CP.bootstrap((va != vb).astype(float), P)` |
| `bootstrap_distribution(values, P, scheme="init") -> ndarray` | 2,000 次重抽的完整分布（`values` 為 (K, n) 時回傳 (K, 2000)），可自行組合統計量 | `bt = CP.bootstrap_distribution(v, P, "task")` |
| `percentile_ci(bt, level)` | 去掉 NaN 後的百分位區間 | `CP.percentile_ci(bt, 0.975)` |
| `per_task(values, P) -> DataFrame` | 各任務的配對數、場景數、配對平均 | `CP.per_task(v, P)` |
| `boot_weights()` | `{"init": (2000, 500), "task": (2000, 500)}`，與第二部分逐位相同 | |
| `Stat` | `point, ci[(scheme, level)], n_pairs, n_cells, n_tasks, per_seed, sd_seeds, n_ties, values`；`lo()`、`hi()`、`row(prefix)`（平坦 dict） | `pd.DataFrame([st.row()])` |
| 常數 | `BOOT_SEED = 20261118`, `N_BOOT = 2000`, `LEVELS = (0.95, 0.975)`, `SCHEMES = ("init", "task")` | |

## 範例

RQ2 的錯誤重疊（同一組配對上兩個監控器的判斷）：

```python
P = CP.build_pairs(13)
va = CP.pair_values(CD.score_at("stac_single", 13), P, 0.0)
vb = CP.pair_value_matrix(CD.scores_at("safe_lstm", 13), P, 1e-6)[0]     # SAFE-LSTM seed 0
disagree = ((va == 1) != (vb == 1)).astype(float)                         # 自行定義同分的處理
CP.bootstrap(disagree, P).row()
```

兩個分布相減的差值區間（例如「不同監控器的分歧率 − 跨 seed 分歧率」）：先算兩個逐對指標，再對它們的差呼叫 `bootstrap`，重抽樣本自動相同。

Score fusion 的結果：做好每個 episode 的融合分數 dict 後，`CP.evaluate_new(fused, 13, tol=1e-6)`。

已算好的逐對數值（不必重算）：`complementarity/results/00_foundation/pair_values_c13.csv`、`pair_values_c25.csv`。

## 測試

```bash
$COMP_PY -B complementarity/scripts/test_pairs.py           # 合成資料，約 1 秒
$COMP_PY -B complementarity/scripts/test_pairs.py --data    # 另外檢查真實資料的配對數與 RQ1 數值
```
