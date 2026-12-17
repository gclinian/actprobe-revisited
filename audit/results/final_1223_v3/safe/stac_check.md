# STAC-Single implementation check (v3 item S, step 5): exploratory

Status: **resolved**. The gap between this project's STAC-Single (seen / unseen pooled 83.71 / 77.49) and the SAFE
paper's Table 1 (85.46 / 81.16) comes from the **time aggregation of the per-call score**. SAFE's code also stores the
running mean of every hand-crafted metric (`stac_single_rmean`). Its table script matches metric names by substring, so
`stac_single_rmean` counts as "stac_single". It then keeps the variant with the best seed-mean val_seen. With the running
mean, the same stored actions, splits and metric give **85.46 / 81.16** (raw values 0.854640 / 0.811594; differences
from the paper +0.004 / −0.001 points, which is rounding). The project's earlier STAC-Single (`raw`, no running mean)
is a faithful use of `compute_stac_metrics_single`. It is simply not the variant that SAFE's table reports.

- Time spent: start 2026-12-17 16:04:32, cause confirmed 16:05:57, paper text compared and table written by
  about 16:12 (Asia/Taipei): under 10 minutes, well inside the two-hour limit.
- Source of every number: `stac_variants.csv` (this directory), written by `audit/scripts/v3_safe_stac_check.py`. Metric
  values come from SAFE's own `eval_scores_roc_prc` (`falert_early_roc_auc`: max of the score over the task's first
  `task_min_step` calls, pooled over the tasks of one split, `sklearn` ROC-AUC), averaged over SAFE splits 0, 1, 2.
- SAFE source: `third_party/SAFE` at commit b8e31df (read-only, on the servers). Line numbers below refer to that commit.

## Line-by-line comparison

| Item | SAFE code (b8e31df) | SAFE paper (arXiv 2506.09937v2) | This project (`safeown_g4_analyze.py`, `v3_safe_by_task.py`) | Same? |
|---|---|---|---|---|
| Function | `compute_stac_metrics_single` (`failure_prob/utils/failure_metrics.py:91-117`) | "a real-time version of STAC" that "computes action inconsistency using only one sample from each inference timestep" | Imports and calls the same function (`safeown_safeimport.py`) | yes |
| replan steps (exec_horizon) | `exec_horizon = rollout replan_steps` (`data/pizero_fast.py:59`); stored `replan_steps` = 5 for all 500 rollouts | not stated numerically | `m["replan_steps"]` (= 5; asserted in `v3_safe_stac_check.py`) | yes |
| Overlap of consecutive chunks | `old = a[:-1, h:]`, `new = a[1:, :-h]`; the 5 overlapping actions of a 10-step chunk | "overlapping segment of two consecutive predicted action chunks" | same function | yes |
| Distance and accumulation within a call | L2 norm over the 7 action dimensions, mean over the overlapping steps | not detailed | same function | yes |
| First step | 0 is prepended for call 0 (`:115`) | not stated | same; since the score is ≥ 0, the prepended 0 never changes a running max (variant `raw_no_first0` gives the same AUROC to 4 decimals) | yes |
| Action precision | `torch.tensor(record["actions"])`, float64 | – | actions stored float32 by the reduction script, then the same function; no exact or near (≤ 1e-6) ties among failure-success pairs (`ties.csv`), so the precision cannot change a ranking here | equivalent |
| **Time aggregation over calls** | the loader stores `stac_single` and **`stac_single_rmean` = cumsum(v) / (1..t)** (`data/pizero_fast.py:83-85`); the cumulative sum is commented out there ("not proper to use"). `scripts/get_wandb_metrics.py:322-329` assigns a run to "stac_single" when its metric name *contains* `stac_single`, and `:340-341` keeps the best seed-mean `val_seen` | baselines are ablated with "the current-timestep score" and with "the cumulative sum (cumsum) of the failure scores over time"; running mean is not mentioned | **raw per-call value** (no running mean) | **no: this is the cause** |
| Running max | `s[:task_min_step].max()` (`utils/metrics.py`, falert_early) | "max-so-far" score | same cut (`max(s[:task_min_step])`) | yes |
| Per-task minimal window | `task_min_step` = minimum number of calls over all rollouts of the task, train and evaluation together (`data/utils.py:257-270`) | "the minimum rollout length for each task ... as T for that task" | same (SAFE's `set_task_min_step`); values 29 to 104 calls, task 5 = 29 | yes |
| Score direction | higher = failure | – | higher = failure | yes |
| Splits | `seed_everything(seed)` + `split_rollouts`, seeds 0, 1, 2 | 3 seeds | SAFE's own split function, membership asserted against the stored score files | yes |

## Variants (mean over the three splits; source `stac_variants.csv`, rows `split = mean`)

| Variant | val_seen | val_unseen | minus paper (points), seen / unseen |
|---|---:|---:|---:|
| `raw` (this project's STAC-Single) | 0.8371 (83.71) | 0.7749 (77.49) | −1.75 / −3.67 |
| **`rmean`** (running mean; picked by SAFE's rule: it has the higher seed-mean val_seen) | **0.8546 (85.46)** | **0.8116 (81.16)** | +0.004 / −0.001 |
| `neg_raw` (reversed direction) | 0.5000 | 0.5000 | degenerate, **not a test of the direction**: raw ≥ 0 and call 0 is a prepended 0, so max(−raw) = 0 for every rollout and the score is constant |
| `raw_end` (max over the full rollout) | 0.9466 | 0.9592 | +9.20 / +14.76 |
| `raw_tq1` (value at call T−1, no max) | 0.8734 | 0.8400 | +1.88 / +2.84 |
| `raw_h1` (exec_horizon 1) | 0.7647 | 0.7096 | −8.99 / −10.20 |
| `raw_h4` | 0.8299 | 0.7478 | −2.47 / −6.38 |
| `raw_h6` | 0.8142 | 0.7759 | −4.04 / −3.57 |
| `raw_no_first0` | 0.8371 | 0.7749 | −1.75 / −3.67 |

Per split, `rmean`: val_seen 0.9171 / 0.8826 / 0.7643, val_unseen 0.7106 / 0.8027 / 0.9215. `raw`: val_seen
0.9289 / 0.8326 / 0.7498, val_unseen 0.6331 / 0.7879 / 0.9037.

## Ruled out

The following were checked and ruled out: split composition (SAFE's own split code, same membership), the per-task
window (SAFE's own function), the first-step zero, exec_horizon ≠ 5, the full-rollout window, and the
single-index window. The score direction was not ruled out by a test: the `neg_raw` variant is degenerate (constant score,
see above). It rests on reading SAFE's code (higher = failure, table above) and on the fact that `rmean` with that
direction reproduces both published numbers. The rollout set was not ruled out by a test, but it is unlikely to matter: the running-mean variant
reproduces both published numbers to rounding on these 500 rollouts.

## Consequence for v3 (not pre-specified)

The specification defines STAC-Single as the project's stored reproduction (`raw`). All v3 results use `raw`. As a
**not pre-specified** side table, `stac_rmean/` repeats the whole by-task analysis with `rmean`, so a reader can see what
SAFE's own STAC-Single row would give. Mean over splits, Δ = SAFE-LSTM − STAC-Single(rmean): val_seen pooled +7.21,
same-task −1.55; val_unseen pooled +2.52, same-task −17.77, cross-task +6.93 points
(`stac_rmean/safe_decomposition.csv`). These numbers are not used for any conclusion. Note also that the paper's text
mentions only "current-timestep" and "cumsum" variants, while the code computes a running mean; the description in the
paper and the code differ.
