# Q60: what sets the early window of the paper metric, and what a clock scores under it

[exp-Q60], written 2026-11-21 14:48:48 CST. Script scripts/q60_window_clock.py (one run); every number in results/audit/q60_window_clock.json. Stored scores of results/audit_CV (runs, baselines, folds); no training; CPU.

## 1. The window rule in the released code

Released repository copy: third_party/actprobe, commit bcdd52d201527100e0c337addfbc7d8be4a38e38 (working tree clean: True).

- `benchmarks/<B>/code/lib/metrics.py` (all five shims, e.g. pi0_libero lines 15-17, groot_robocasa lines 15-17,
  pi05_robocasa lines 18-19): `return _q_auc(test_results, mode="taskmax", ...)` - every benchmark uses mode
  "taskmax"; the `task_min_steps` argument is passed through but not used in that mode.
- `lib_shared/metrics.py` lines 106-115 (inside `q_auc`): "For taskmax mode: compute task_max from test_results (max ep
  length per task ≈ timeout)": `_tmax[tid] = max length over the episodes passed in`, i.e. over the evaluation (test)
  set given to q_auc, per task.
- `lib_shared/metrics.py` lines 61-65: `cutoff = max(1, int(math.ceil(q * task_max)))`; `return min(cutoff, T_ep)` -
  rounding up, and clipped to the episode's own length.
- `lib_shared/metrics.py` lines 40-43 (`quantile_max`): `cutoff = max(1, min(cutoff, length))`; `scores[:cutoff].max()`
  - episode score = maximum of the first cutoff per-call scores.
- `benchmarks/<B>/code/eval/eval_main_table.py`: `qauc = M.q_auc(test_r, ...)` at line 177 (pi0_libero, groot_robocasa,
  pi05_robocasa), 178 (pi05_robocasa_multistage), 208 (openvla_libero), with `test_r` = scores of `sp["test"]` (e.g.
  pi0_libero line 57, openvla_libero line 60); pi0_libero line 174: "task_min from TEST split (paper protocol; train
  would miss unseen tasks)".
- `scripts/_table1_core.py` lines 66-80 (`score`, used by the one-command Table 1 reproduction): "caps are computed
  within this evaluation set": `maxima[task] = max(length)` over the predictions of the test partition;
  `cut = min(p["length"], math.ceil(.25 * maxima[p["task_id"]]))`; `values = scores[:cut].max()`;
  `scripts/reproduce_table1.py` line 128 asserts it equals `metrics.q_auc(predictions, mode="taskmax", q=.25)`.
- Note: the module docstring of `lib_shared/metrics.py` (lines 3-5) still says only "perep" and "taskmin" are
  supported; the code and every benchmark shim use "taskmax". An environment variable ACTPROBE_Q_AUC_MODE
  (lines 24-26, 94-95) would override the mode; nothing in the repository sets it.

Rule: window r = ceil(0.25 x the longest episode of the task among the episodes of the TEST set being evaluated),
at least 1; each episode is scored on its first min(L_i, r) calls (an episode shorter than r is scored on its whole
length). This is "25 % of the longest test-fold episode of the task", with rounding up and clipping to the episode's
own length; the draft's phrase "the same number of calls for every episode of a task" (paper/A/draft.md §3, fact (i))
holds only for episodes at least r calls long. On the cross-validated folds the test set is the fold's test part, so
the window is set per (fold, task) by the test episodes' lengths - and a failure that runs to the step limit makes the
task's longest test episode the step limit. The audit implements this as window `official_q25` in
scripts/cv_lib.cut_for (lines 82-97); Table A uses `q025` with the cohort T_g instead.

## Definitions used here (fixed before any number)

- W_test: r = max(1, ceil(0.25 x longest test-fold episode of the task)) (released rule; asserted equal to cv_lib 'official_q25' cut per episode). W_cohort: r = max(1, ceil(0.25 x T_g)), T_g = longest episode of the task in the cohort (folds_meta.json; asserted equal to cv_lib 'q025', Table A). W_train: r from the longest episode of the task in the fold's TRAIN split (validation split not included); tasks without training episodes in the fold (the test tasks of unseen folds) use the longest episode of the fold's train split. W_fix: r from the longest episode of the fold's train split, for every task. Cut c_i = min(L_i, r) in every window.
- Step index: s_t = t (1-based); its running maximum inside the window = c_i. Window length alone: score = r of the episode's task (constant; ties counted 1/2 by the audit's rank-sum U with average ranks, cv_lib.u_pairs). ActProbe full: seed ensemble (per-call mean of seeds 0-2) and seed mean ± sd (ddof 1) of per-seed AUROCs. Task prior: results/audit_CV/baselines task_prior (seen folds; Table A shows no unseen row).
- Pooled AUROC: all failure-success pairs inside one test fold, folds aggregated by pair counts (cv_metrics.py); same-task at-risk AUROC: within-task pairs of episodes with L_i >= r. Window statistics are over (fold, task) units of the test folds: mean window of units with at least one test failure against units with none, and the Spearman correlation between a unit's window and its test failure rate.

## Reproduction

- Table A, ActProbe (full) row (W_cohort, seed mean ± sd, rounded to 0.1): equal in all ten cells: True (pi0 seen 83.3 ± 0.6; pi0 unseen 72.2 ± 1.5; OpenVLA seen 75.1 ± 1.9; OpenVLA unseen 62.8 ± 3.7; GR00T seen 83.4 ± 0.2; GR00T unseen 64.5 ± 2.5; pi0.5-S seen 76.6 ± 0.3; pi0.5-S unseen 66.0 ± 1.7; pi0.5-L seen 76.8 ± 0.1; pi0.5-L unseen 69.8 ± 2.2).
- Against results/audit_CV/metrics_summary.csv (ActProbe seed mean and ensemble, step_index and task_prior, pooled under official_q25 = W_test and q025 = W_cohort, and step_index at-risk within): 100 values, max |difference| 1.4e-14.
- Note: the audit's baseline `step_index` (results/audit_CV/baselines, cv_baselines.py line 129, s_t = t - 1) and its rows under q025 and official_q25 already existed in metrics_summary.csv before Q60 was registered; the W_train / W_fix numbers and the window-length-alone score are new here.

## 2. Pooled AUROC x 100, seen folds

| score | window | mean of 5 | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L |
|---|---|---|---|---|---|---|---|
| step index | W_test | 57.0 | 65.6 | 50.0 | 58.9 | 59.5 | 51.1 |
| step index | W_cohort | 54.0 | 56.8 | 50.0 | 58.9 | 56.0 | 48.3 |
| step index | W_train | 54.5 | 59.0 | 50.0 | 58.9 | 56.6 | 48.1 |
| step index | W_fix | 63.6 | 50.0 | 50.0 | 58.9 | 82.0 | 77.0 |
| window length alone | W_test | 55.1 | 65.6 | 50.0 | 50.0 | 58.8 | 51.1 |
| window length alone | W_cohort | 51.9 | 56.8 | 50.0 | 50.0 | 54.6 | 48.2 |
| window length alone | W_train | 52.5 | 59.0 | 50.0 | 50.0 | 55.4 | 48.1 |
| window length alone | W_fix | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |
| ActProbe full (ens) | W_test | 79.4 | 83.7 | 76.6 | 83.6 | 75.8 | 77.0 |
| ActProbe full (ens) | W_cohort | 79.8 | 83.7 | 76.6 | 83.6 | 77.5 | 77.8 |
| ActProbe full (ens) | W_train | 79.6 | 83.7 | 76.6 | 83.6 | 77.1 | 76.9 |
| ActProbe full (ens) | W_fix | 83.0 | 83.6 | 76.6 | 83.6 | 90.0 | 81.5 |
| ActProbe full (seed mean) | W_test | 78.7 | 83.5 | 75.1 | 83.4 | 75.3 | 76.4 |
| ActProbe full (seed mean) | W_cohort | 79.0 | 83.3 | 75.1 | 83.4 | 76.6 | 76.8 |
| ActProbe full (seed mean) | W_train | 78.9 | 83.3 | 75.1 | 83.4 | 76.4 | 76.1 |
| ActProbe full (seed mean) | W_fix | 82.2 | 83.1 | 75.1 | 83.4 | 88.8 | 80.3 |
| task prior (lookup) | W_test | 76.2 | 83.4 | 69.4 | 80.2 | 75.0 | 73.2 |
| task prior (lookup) | W_cohort | 76.2 | 83.4 | 69.4 | 80.2 | 75.0 | 73.2 |
| task prior (lookup) | W_train | 76.2 | 83.4 | 69.4 | 80.2 | 75.0 | 73.2 |
| task prior (lookup) | W_fix | 76.2 | 83.4 | 69.4 | 80.2 | 75.0 | 73.2 |

Same-task (at-risk) AUROC of the step index (information): W_test 50.0 (pi0 50.0, OpenVLA 50.0, GR00T 50.0, pi0.5-S 50.0, pi0.5-L 50.0); W_cohort 50.0 (pi0 50.0, OpenVLA 50.0, GR00T 50.0, pi0.5-S 50.0, pi0.5-L 50.0); W_train 50.0 (pi0 50.0, OpenVLA 50.0, GR00T 50.0, pi0.5-S 50.0, pi0.5-L 50.0); W_fix 50.0 (pi0 50.0, OpenVLA 50.0, GR00T 50.0, pi0.5-S 50.0, pi0.5-L 50.0).

Windows (calls) per (fold, task) unit, seen: mean (min-max); mean for units with >= 1 test failure / with none (n units without failure); Spearman(window, test failure rate):

| setting | W_test | W_cohort | W_train | W_fix |
|---|---|---|---|---|
| pi0 | 23.9 (14-26); 25.7 / 17.7 (n 11/50); rho +0.73 | 25.9 (25-26); 26.0 / 25.5 (n 11/50); rho +0.46 | 25.6 (19-26); 25.8 / 24.9 (n 11/50); rho +0.51 | 26.0 (26-26); 26.0 / 26.0 (n 11/50); rho +nan |
| OpenVLA | 130.0 (130-130); 130.0 / nan (n 0/50); rho +nan | 130.0 (130-130); 130.0 / nan (n 0/50); rho +nan | 130.0 (130-130); 130.0 / nan (n 0/50); rho +nan | 130.0 (130-130); 130.0 / nan (n 0/50); rho +nan |
| GR00T | 23.0 (23-23); 23.0 / nan (n 0/110); rho +nan | 23.0 (23-23); 23.0 / nan (n 0/110); rho +nan | 23.0 (23-23); 23.0 / nan (n 0/110); rho +nan | 23.0 (23-23); 23.0 / nan (n 0/110); rho +nan |
| pi0.5-S | 7.2 (2-18); 7.6 / 5.7 (n 23/120); rho +0.34 | 8.7 (3-18); 8.7 / 8.5 (n 23/120); rho +0.18 | 8.3 (3-18); 8.5 / 7.9 (n 23/120); rho +0.21 | 16.0 (13-18); 16.2 / 15.2 (n 23/120); rho +0.12 |
| pi0.5-L | 23.0 (15-36); 23.0 / nan (n 0/25); rho +0.11 | 26.4 (21-36); 26.4 / nan (n 0/25); rho -0.03 | 26.0 (18-36); 26.0 / nan (n 0/25); rho -0.04 | 35.6 (34-36); 35.6 / nan (n 0/25); rho -0.02 |

## 2. Pooled AUROC x 100, unseen folds

| score | window | mean of 5 | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L |
|---|---|---|---|---|---|---|---|
| step index | W_test | 56.5 | 63.1 | 50.0 | 59.7 | 59.5 | 50.3 |
| step index | W_cohort | 56.5 | 63.1 | 50.0 | 59.7 | 59.5 | 50.3 |
| step index | W_train | 63.1 | 50.0 | 50.0 | 59.7 | 85.3 | 70.6 |
| step index | W_fix | 63.1 | 50.0 | 50.0 | 59.7 | 85.3 | 70.6 |
| window length alone | W_test | 54.2 | 63.1 | 50.0 | 50.0 | 58.1 | 50.0 |
| window length alone | W_cohort | 54.2 | 63.1 | 50.0 | 50.0 | 58.1 | 50.0 |
| window length alone | W_train | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |
| window length alone | W_fix | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |
| ActProbe full (ens) | W_test | 67.6 | 73.1 | 64.8 | 64.9 | 65.4 | 69.8 |
| ActProbe full (ens) | W_cohort | 67.6 | 73.1 | 64.8 | 64.9 | 65.4 | 69.8 |
| ActProbe full (ens) | W_train | 72.3 | 73.1 | 64.8 | 64.9 | 83.4 | 75.3 |
| ActProbe full (ens) | W_fix | 72.3 | 73.1 | 64.8 | 64.9 | 83.4 | 75.3 |
| ActProbe full (seed mean) | W_test | 67.1 | 72.2 | 62.8 | 64.5 | 66.0 | 69.8 |
| ActProbe full (seed mean) | W_cohort | 67.1 | 72.2 | 62.8 | 64.5 | 66.0 | 69.8 |
| ActProbe full (seed mean) | W_train | 71.4 | 72.2 | 62.8 | 64.5 | 82.6 | 74.8 |
| ActProbe full (seed mean) | W_fix | 71.4 | 72.2 | 62.8 | 64.5 | 82.6 | 74.8 |
| task prior (lookup) | W_test | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |
| task prior (lookup) | W_cohort | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |
| task prior (lookup) | W_train | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |
| task prior (lookup) | W_fix | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |

Same-task (at-risk) AUROC of the step index (information): W_test 50.0 (pi0 50.0, OpenVLA 50.0, GR00T 50.0, pi0.5-S 50.0, pi0.5-L 50.0); W_cohort 50.0 (pi0 50.0, OpenVLA 50.0, GR00T 50.0, pi0.5-S 50.0, pi0.5-L 50.0); W_train 50.0 (pi0 50.0, OpenVLA 50.0, GR00T 50.0, pi0.5-S 50.0, pi0.5-L 50.0); W_fix 50.0 (pi0 50.0, OpenVLA 50.0, GR00T 50.0, pi0.5-S 50.0, pi0.5-L 50.0).

Windows (calls) per (fold, task) unit, unseen: mean (min-max); mean for units with >= 1 test failure / with none (n units without failure); Spearman(window, test failure rate):

| setting | W_test | W_cohort | W_train | W_fix |
|---|---|---|---|---|
| pi0 | 25.9 (25-26); 26.0 / 25.0 (n 1/10); rho +0.52 | 25.9 (25-26); 26.0 / 25.0 (n 1/10); rho +0.52 | 26.0 (26-26); 26.0 / 26.0 (n 1/10); rho +nan | 26.0 (26-26); 26.0 / 26.0 (n 1/10); rho +nan |
| OpenVLA | 130.0 (130-130); 130.0 / nan (n 0/10); rho +nan | 130.0 (130-130); 130.0 / nan (n 0/10); rho +nan | 130.0 (130-130); 130.0 / nan (n 0/10); rho +nan | 130.0 (130-130); 130.0 / nan (n 0/10); rho +nan |
| GR00T | 23.0 (23-23); 23.0 / nan (n 0/22); rho +nan | 23.0 (23-23); 23.0 / nan (n 0/22); rho +nan | 23.0 (23-23); 23.0 / nan (n 0/22); rho +nan | 23.0 (23-23); 23.0 / nan (n 0/22); rho +nan |
| pi0.5-S | 8.7 (3-18); 8.5 / 10.5 (n 2/24); rho +0.20 | 8.7 (3-18); 8.5 / 10.5 (n 2/24); rho +0.20 | 16.2 (12-18); 16.3 / 15.0 (n 2/24); rho +0.02 | 16.2 (12-18); 16.3 / 15.0 (n 2/24); rho +0.02 |
| pi0.5-L | 26.4 (21-36); 26.4 / nan (n 0/5); rho -0.15 | 26.4 (21-36); 26.4 / nan (n 0/5); rho -0.15 | 33.4 (29-36); 33.4 / nan (n 0/5); rho -0.22 | 33.4 (29-36); 33.4 / nan (n 0/5); rho -0.22 |

## Q60 as numbers (seen folds, five-setting means; inside / outside mechanically)

| part | value | registered | inside / outside |
|---|---|---|---|
| (a) | +57.0 (1 settings >= 65: pi0 65.6, OpenVLA 50.0, GR00T 58.9, pi0.5-S 59.5, pi0.5-L 51.1) | seen mean >= 60 and >= 65 in two or more settings | outside |
| (b) | +2.5 (W_test 57.0, W_train 54.5) | W_train seen mean at least 5 points lower than W_test | outside |
| (c) | +55.1 | seen mean >= 58 | outside |
| (d) | -0.2 (W_test 79.4, W_train 79.6); seed mean difference -0.1 | |W_test - W_train| < 3 (seed ensemble) | inside |
| (e) | +54.0 | seen mean >= 55 | outside |

## 5. Table A under W_train (ActProbe full, seed mean as published style)

Change of each Table A cell from W_cohort to W_train: pi0 seen 83.3 -> 83.3 (+0.0); pi0 unseen 72.2 -> 72.2 (+0.0); OpenVLA seen 75.1 -> 75.1 (+0.0); OpenVLA unseen 62.8 -> 62.8 (+0.0); GR00T seen 83.4 -> 83.4 (+0.0); GR00T unseen 64.5 -> 64.5 (+0.0); pi0.5-S seen 76.6 -> 76.4 (-0.2); pi0.5-S unseen 66.0 -> 82.6 (+16.6); pi0.5-L seen 76.8 -> 76.1 (-0.7); pi0.5-L unseen 69.8 -> 74.8 (+4.9). (fold, task) units of the test folds without any test failure (where W_test, W_cohort and W_train can differ most): pi0 seen 11/50; pi0 unseen 1/10; OpenVLA seen 0/50; OpenVLA unseen 0/10; GR00T seen 0/110; GR00T unseen 0/22; pi0.5-S seen 23/120; pi0.5-S unseen 2/24; pi0.5-L seen 0/25; pi0.5-L unseen 0/5.


## Notes (added by hand after the single run, 2026-11-21 14:49:16 CST; no number recomputed)

- Same-task at-risk AUROC of the step index is 50.0 in every cell and window: inside a task every at-risk episode has
  c_i = r, so all its scores tie (the draft's "50 by construction" holds).
- OpenVLA and GR00T: every (fold, task) unit has the same window under all four rules (130 and 23 calls; every task's
  longest episode is the step limit), so the step index and the window alone carry no task information there (OpenVLA
  50.0; GR00T step index 58.9 comes only from successes shorter than 23 calls, window alone 50.0).
- The outcome dependence of W_test is visible where tasks have no test failure: pi0 seen (11 of 50 units without a
  failure: mean window 17.7 against 25.7 calls, Spearman +0.73 with the test failure rate) and pi0.5-S seen (23 of 120:
  5.7 against 7.6, +0.34). Under W_cohort / W_train these gaps shrink (pi0 25.5 / 26.0 and 24.9 / 25.8).
- The label-free windows are not neutral on pi0.5: W_fix (all folds) and W_train on unseen folds give each task 25 % of
  the benchmark's longest training episode (pi0.5-S 12-18 calls against a cohort window of 3-18; pi0.5-L 29-36 against
  21-36), longer than many episodes of short tasks, so the window covers whole episodes and the score reads episode
  length: step index 82.0 / 77.0 (seen W_fix, pi0.5-S / pi0.5-L) and 85.3 / 70.6 (unseen W_train = W_fix), and
  ActProbe rises with it (pi0.5-S unseen 65.4 -> 83.4 ensemble). These are not early-window numbers any more.
