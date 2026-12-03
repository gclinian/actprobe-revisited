# Q55 screen: D18 margin objective with maxima over the at-risk prefix — development scenes only ([exp-R9S])

Written 2026-11-21 10:01 by `scripts/r9b_report.py` from `scratch/r9/panel_b.pkl`. Prediction Q55 registered at fc82dc2 before any fit; code committed at 35993ad before the first fit (results commit: the commit after 35993ad tagged '[exp-R9S] Q55 results'). Same protocol, harness, panel and intervals as `r9_screen.md` (DR-E1 development protocol, lock guard on, lock-denied 0 in every job; no evaluation entry point). Rows appended to `results/method_own/r9_screen.tsv`; full numbers in `results/method_own/rows/r9_<row>.json`. Reference rows (STAC-Single, `all_gbt`) are those of the same screen (reproduced exactly, `r9_screen.md` §2).

## 1. Definitions and choices (fixed before the first fit; JOURNAL `[exp-R9S]` line of 09:5x, commit 35993ad)

- Loss: for every (failure f, success s) pair of the batch with the same key, a call index c drawn uniformly from {13, 25, 38} (fresh draw per pair and batch); if both are still running at c (n_calls > c), hinge(1.0 − max over calls 0..c of s_t(f) + max over calls 0..c of s_t(s)); otherwise nothing; loss = mean over the surviving pairs (a batch without surviving pairs makes no step). No intra-trajectory term. Everything else as `d18_gru_task` (all_gbt's 58 per-call features standardised + clipped ±10, GRU 64, Adam 1e-3, 60 epochs, batches of 8 tasks, epoch count by the harness scene-holdout same-task AUROC q = .25, refit on the whole fit part, seeds 0–2, z-scored ensemble, seed mean per bootstrap draw).
- **The set {13, 25, 38} is the same for every suite, as registered** (the parenthetical 'q = .25, .50, .75 of the step limit' holds only for LIBERO-10, limit 50). With limits 22 (spatial), 30 (goal), 28 (object), spatial pairs can survive only at c = 13 and goal / object pairs only at c = 13 and 25 (counts in §4).
- `d18b_gru_task_rep` and `d18b_gru_scene`: fitted on campaign 1 + the campaign-2 LIBERO-10 replicates of the fit-part scenes (the episodes of `d18_gru_scene`); scene = exact-replicate set E; E-episodes of a scene with both outcomes in the fitting data pair only inside that scene, all others inside their task.
- `d18b_stack`: `all_stack`'s Stack code with members STAC-Single and the 3-seed `d18b_gru_task` ensemble.
- Control: `d18b_gru_task` with the fitting labels permuted WITHIN each task (tasks in sorted order, one `numpy.random.default_rng(777 + 100·part (+7 unseen) + 1000·seed)` per job, `np.random.Generator.permutation` of the task's labels); the early-stopping holdout uses the permuted labels; seeds 0, 1, 2 (one permutation each).
- Pair counts = mean per epoch over the refit run (whole fit part, chosen number of epochs).

## 2. Panel, seen protocol (four-suite mean)

Intervals: same-task = independent draws per suite (scenes within task / tasks); decision value and frontier = task bootstrap per suite (harness). CPU s of seed-mean / ensemble rows = the three seed jobs summed.

| row | CPU s | same-task q.25 | Δ STAC [scenes] [tasks] | Δ all_gbt [scenes] [tasks] | q.50 | Δ STAC q.50 [tasks] | dec10 (lost10) | Δ dec10 STAC [tasks] | frontier Δ vs STAC alarm [tasks] | frontier Δ vs all_gbt alarm [tasks] | far sd / max |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stac_single | 0.0 | 73.2 | +0.0 [+0.0, +0.0] [+0.0, +0.0] | -0.2 [-3.4, +2.7] [-3.5, +3.3] | 88.2 | +0.0 [+0.0, +0.0] | 66.0 (9.4) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -3.2 [-5.2, -1.4] | 12.0 / 32.9 |
| all_gbt | 214.1 | 73.5 | +0.2 [-2.7, +3.4] [-3.3, +3.5] | +0.0 [+0.0, +0.0] [+0.0, +0.0] | 86.7 | -1.5 [-2.8, +0.5] | 69.0 (9.8) | +3.0 [+1.7, +4.3] | +3.2 [+1.4, +5.2] | +0.0 [+0.0, +0.0] | 17.1 / 49.8 |
| d18_gru_task (Q54, whole-trajectory max) | 239.8 | 66.9 | -6.4 [-10.2, -2.5] [-8.6, -3.8] | -6.6 [-10.6, -2.6] [-10.1, -2.7] | 86.1 | -2.2 [-4.4, +2.0] | 64.8 (9.2) | -1.2 [-2.5, +0.5] | -1.5 [-3.5, +1.1] | -4.7 [-7.2, -2.0] | 16.0 / 46.2 |
| d18_gru_task_ens (Q54, whole-trajectory max) | 239.8 | 68.2 | -5.1 [-9.6, -0.7] [-7.8, -2.0] | -5.3 [-9.9, -0.7] [-8.4, -1.7] | 85.0 | -3.2 [-6.9, +1.8] | 66.5 (8.9) | +0.5 [-0.6, +2.1] | +0.5 [-1.8, +3.4] | -2.7 [-4.8, +0.1] | 14.9 / 42.1 |
| d18b_gru_task | 271.6 | 66.2 | -7.0 [-10.7, -3.4] [-9.5, -4.2] | -7.3 [-11.2, -3.5] [-10.9, -3.2] | 85.4 | -2.8 [-6.9, +0.4] | 63.5 (9.6) | -2.5 [-4.2, -0.6] | -3.0 [-5.4, -1.3] | -6.2 [-9.1, -4.2] | 13.5 / 38.3 |
| d18b_gru_task_ens | 271.6 | 68.7 | -4.5 [-8.9, +0.0] [-6.9, -2.1] | -4.8 [-9.5, -0.1] [-8.2, -1.2] | 85.1 | -3.1 [-7.3, +0.2] | 65.8 (9.5) | -0.1 [-1.2, +1.5] | -0.6 [-3.5, +2.2] | -3.7 [-6.8, -1.0] | 14.7 / 43.3 |
| d18b_gru_task_rep | 351.8 | 64.5 | -8.8 [-12.2, -5.1] [-11.5, -6.0] | -9.0 [-12.7, -5.2] [-12.3, -5.2] | 85.0 | -3.2 [-6.4, +0.0] | 63.3 (9.1) | -2.7 [-4.2, -1.2] | -2.4 [-4.6, -0.5] | -5.6 [-8.0, -3.6] | 13.5 / 39.1 |
| d18b_gru_task_rep_ens | 351.8 | 63.9 | -9.3 [-13.8, -4.7] [-14.9, -6.0] | -9.6 [-14.2, -5.0] [-15.4, -5.4] | 85.1 | -3.1 [-8.1, +2.1] | 65.3 (8.7) | -0.7 [-1.9, +0.9] | +0.0 [-2.7, +2.2] | -3.2 [-6.1, -0.9] | 10.3 / 31.4 |
| d18b_gru_scene | 377.8 | 63.8 | -9.5 [-13.0, -5.8] [-12.8, -6.4] | -9.7 [-13.6, -5.8] [-13.6, -5.8] | 86.0 | -2.2 [-6.2, +1.2] | 62.0 (9.0) | -4.0 [-5.9, -2.3] | -4.2 [-6.5, -2.1] | -7.4 [-10.1, -5.0] | 13.1 / 40.3 |
| d18b_gru_scene_ens | 377.8 | 63.8 | -9.4 [-14.2, -4.6] [-13.3, -5.2] | -9.7 [-14.5, -5.2] [-14.5, -4.7] | 85.7 | -2.5 [-7.3, +1.4] | 64.8 (9.2) | -1.2 [-2.7, +0.6] | -1.1 [-3.7, +1.1] | -4.3 [-7.2, -2.2] | 14.1 / 42.4 |
| d18b_stack | 479.2 | 74.4 | +1.2 [-0.3, +2.7] [-0.5, +2.9] | +0.9 [-2.3, +3.9] [-2.9, +4.9] | 88.6 | +0.4 [+0.2, +1.5] | 66.7 (9.6) | +0.7 [+0.3, +1.4] | +0.8 [+0.0, +1.5] | -2.4 [-4.4, -0.8] | 13.6 / 38.0 |
| d18b_gru_task_seed0 | 88.5 | 69.9 | -3.4 [-8.1, +1.5] [-6.9, +0.5] | -3.6 [-8.6, +1.3] [-9.4, +2.8] | 86.3 | -2.0 [-4.9, +1.2] | 63.1 (9.0) | -2.9 [-5.9, +0.1] | -2.9 [-6.5, +0.2] | -6.1 [-10.3, -2.7] | 14.1 / 39.3 |
| d18b_gru_task_seed1 | 99.8 | 66.2 | -7.1 [-11.2, -2.8] [-10.2, -3.3] | -7.3 [-11.8, -2.8] [-10.2, -4.1] | 85.3 | -3.0 [-7.8, +0.1] | 64.7 (9.8) | -1.3 [-3.1, +0.6] | -2.5 [-5.4, -0.8] | -5.7 [-8.6, -3.8] | 12.2 / 35.2 |
| d18b_gru_task_seed2 | 83.3 | 62.6 | -10.7 [-15.6, -5.6] [-14.5, -6.4] | -10.9 [-16.3, -5.8] [-15.2, -6.6] | 84.8 | -3.4 [-9.7, +1.4] | 62.6 (9.9) | -3.4 [-5.3, -1.4] | -3.6 [-6.5, -1.5] | -6.8 [-9.9, -4.5] | 14.3 / 40.5 |
| d18b_gru_task_rep_seed0 | 98.6 | 70.5 | -2.8 [-6.7, +1.3] [-5.5, -0.0] | -3.0 [-7.0, +1.1] [-6.8, +0.8] | 87.0 | -1.2 [-3.6, +0.6] | 66.1 (9.3) | +0.1 [-1.1, +1.6] | -0.4 [-3.0, +1.6] | -3.6 [-6.2, -1.6] | 16.5 / 46.5 |
| d18b_gru_task_rep_seed1 | 140.2 | 62.6 | -10.6 [-15.2, -5.7] [-14.3, -6.9] | -10.8 [-16.0, -5.7] [-14.9, -6.6] | 85.3 | -2.9 [-7.7, +0.3] | 63.8 (9.0) | -2.2 [-3.8, -0.7] | -2.4 [-5.4, -0.8] | -5.6 [-8.6, -3.8] | 11.8 / 35.1 |
| d18b_gru_task_rep_seed2 | 112.9 | 60.4 | -12.9 [-18.2, -7.4] [-16.2, -9.1] | -13.1 [-18.4, -7.7] [-17.0, -8.5] | 82.7 | -5.5 [-10.5, -0.4] | 60.0 (8.9) | -6.0 [-9.5, -3.0] | -4.4 [-7.5, -0.4] | -7.6 [-11.0, -3.5] | 12.1 / 35.6 |
| d18b_gru_scene_seed0 | 133.2 | 64.2 | -9.1 [-13.5, -4.7] [-12.5, -6.4] | -9.3 [-14.0, -4.9] [-13.9, -5.0] | 87.0 | -1.2 [-4.4, +1.7] | 61.8 (9.0) | -4.2 [-6.5, -2.2] | -4.2 [-7.1, -1.5] | -7.4 [-10.3, -4.6] | 16.1 / 50.4 |
| d18b_gru_scene_seed1 | 128.2 | 62.4 | -10.9 [-15.7, -5.9] [-14.8, -6.7] | -11.1 [-16.4, -5.7] [-15.7, -6.3] | 84.9 | -3.3 [-10.5, +0.5] | 61.9 (8.8) | -4.0 [-6.1, -2.1] | -4.4 [-7.5, -2.3] | -7.6 [-10.8, -5.3] | 10.5 / 33.3 |
| d18b_gru_scene_seed2 | 116.3 | 64.7 | -8.5 [-13.1, -4.0] [-14.0, -3.9] | -8.7 [-13.3, -4.4] [-14.1, -4.2] | 86.1 | -2.1 [-6.0, +3.5] | 62.2 (9.3) | -3.8 [-5.9, -1.7] | -3.9 [-6.4, -1.0] | -7.1 [-10.2, -3.8] | 12.7 / 37.0 |

## 3. Panel, unseen protocol (four-suite mean)

| row | CPU s | same-task q.25 | Δ STAC [scenes] [tasks] | Δ all_gbt [scenes] [tasks] | q.50 | Δ STAC q.50 [tasks] | dec10 (lost10) | Δ dec10 STAC [tasks] | frontier Δ vs STAC alarm [tasks] | frontier Δ vs all_gbt alarm [tasks] | far sd / max |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stac_single | 0.0 | 73.3 | +0.0 [+0.0, +0.0] [+0.0, +0.0] | -0.2 [-1.8, +1.3] [-1.9, +1.0] | 88.3 | +0.0 [+0.0, +0.0] | 64.1 (17.4) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -2.4 [-7.7, +1.9] | 18.5 / 46.4 |
| all_gbt | 214.1 | 73.5 | +0.2 [-1.3, +1.8] [-1.0, +1.9] | +0.0 [+0.0, +0.0] [+0.0, +0.0] | 89.0 | +0.7 [-0.1, +1.4] | 64.3 (17.6) | +0.2 [-0.1, +0.7] | +2.4 [-1.9, +7.7] | +0.0 [+0.0, +0.0] | 19.5 / 50.8 |
| d18_gru_task (Q54, whole-trajectory max) | 239.8 | 65.9 | -7.4 [-10.9, -4.0] [-10.5, -3.9] | -7.6 [-11.3, -3.9] [-10.7, -4.4] | 86.0 | -2.4 [-6.4, +1.8] | 61.9 (15.3) | -2.2 [-4.7, +1.2] | +0.2 [-5.9, +8.2] | -2.2 [-7.3, +4.7] | 25.1 / 67.1 |
| d18_gru_task_ens (Q54, whole-trajectory max) | 239.8 | 67.8 | -5.4 [-9.6, -1.4] [-8.7, -2.1] | -5.7 [-10.0, -1.4] [-8.8, -2.9] | 85.9 | -2.4 [-6.4, +1.8] | 62.7 (17.7) | -1.4 [-4.7, +2.1] | +2.8 [-6.7, +10.5] | +0.4 [-8.2, +6.7] | 26.0 / 65.1 |
| d18b_gru_task | 271.6 | 68.6 | -4.7 [-7.9, -1.3] [-7.5, -2.3] | -4.9 [-8.4, -1.6] [-7.9, -2.5] | 86.0 | -2.3 [-5.1, +1.7] | 60.7 (16.0) | -3.4 [-5.2, -0.6] | -0.2 [-8.3, +6.6] | -2.6 [-9.9, +3.1] | 26.9 / 68.8 |
| d18b_gru_task_ens | 271.6 | 70.6 | -2.7 [-6.6, +1.2] [-5.8, -0.2] | -2.9 [-7.1, +1.0] [-6.4, -0.5] | 86.8 | -1.5 [-4.8, +2.5] | 61.5 (13.8) | -2.6 [-4.7, +0.6] | +4.2 [-4.7, +10.7] | +1.8 [-7.7, +7.8] | 30.0 / 76.3 |
| d18b_gru_task_rep | 351.8 | 66.5 | -6.7 [-10.3, -3.1] [-9.7, -3.7] | -6.9 [-10.6, -3.3] [-9.9, -4.1] | 85.9 | -2.4 [-5.3, +1.4] | 62.0 (15.8) | -2.1 [-4.2, +0.4] | +1.4 [-4.7, +7.9] | -1.0 [-6.5, +4.4] | 25.2 / 70.6 |
| d18b_gru_task_rep_ens | 351.8 | 70.6 | -2.7 [-6.7, +1.4] [-6.4, +1.1] | -2.9 [-7.2, +1.2] [-6.7, +0.6] | 86.4 | -1.9 [-4.9, +1.5] | 62.1 (11.8) | -2.0 [-4.6, +1.1] | +6.4 [-2.4, +12.8] | +4.0 [-3.5, +9.1] | 23.3 / 69.8 |
| d18b_gru_scene | 377.8 | 68.2 | -5.1 [-8.4, -1.5] [-8.1, -1.4] | -5.3 [-8.9, -1.6] [-8.4, -2.0] | 85.9 | -2.4 [-6.2, +0.5] | 62.9 (15.4) | -1.2 [-3.1, +1.4] | +0.6 [-5.8, +8.5] | -1.8 [-7.6, +4.2] | 24.5 / 64.8 |
| d18b_gru_scene_ens | 377.8 | 70.1 | -3.1 [-7.1, +1.0] [-7.2, +0.5] | -3.3 [-7.6, +1.0] [-7.5, -0.1] | 86.4 | -1.9 [-5.2, +1.2] | 63.3 (12.1) | -0.8 [-3.2, +2.0] | +4.4 [-4.0, +11.9] | +2.0 [-5.1, +7.9] | 26.0 / 73.0 |
| d18b_stack | 479.2 | 73.4 | +0.1 [-1.1, +1.3] [-0.9, +1.1] | -0.1 [-2.1, +1.8] [-2.1, +1.3] | 88.5 | +0.2 [-0.1, +0.7] | 64.4 (17.0) | +0.2 [+0.1, +0.6] | +0.2 [-1.6, +3.4] | -2.2 [-7.5, +3.3] | 20.4 / 53.7 |
| d18b_gru_task_seed0 | 88.5 | 66.4 | -6.8 [-11.5, -2.2] [-10.2, -2.9] | -7.0 [-12.0, -2.3] [-10.5, -3.4] | 87.3 | -1.1 [-3.9, +1.9] | 62.0 (17.5) | -2.1 [-4.1, +2.3] | -2.3 [-10.1, +6.3] | -4.7 [-13.3, +3.6] | 28.9 / 71.2 |
| d18b_gru_task_seed1 | 99.8 | 68.1 | -5.2 [-9.2, -1.2] [-9.3, -2.4] | -5.4 [-9.5, -1.6] [-10.0, -2.3] | 86.6 | -1.7 [-4.3, +3.0] | 61.4 (16.7) | -2.7 [-4.4, +0.3] | +2.8 [-8.2, +11.2] | +0.4 [-9.3, +8.1] | 23.8 / 64.6 |
| d18b_gru_task_seed2 | 83.3 | 71.2 | -2.1 [-5.8, +1.7] [-5.6, +1.2] | -2.3 [-6.4, +1.6] [-6.0, +0.8] | 84.1 | -4.2 [-8.8, +0.9] | 58.7 (13.7) | -5.5 [-9.8, -1.5] | -1.2 [-10.8, +6.2] | -3.6 [-13.1, +1.8] | 27.9 / 70.6 |
| d18b_gru_task_rep_seed0 | 98.6 | 67.7 | -5.5 [-10.2, -1.0] [-9.6, -1.6] | -5.8 [-10.4, -1.0] [-9.6, -2.1] | 86.3 | -2.0 [-4.6, +0.3] | 62.6 (14.5) | -1.5 [-3.9, +1.2] | +4.3 [-4.3, +8.8] | +1.9 [-6.2, +5.8] | 24.3 / 66.4 |
| d18b_gru_task_rep_seed1 | 140.2 | 62.3 | -10.9 [-15.9, -5.7] [-14.1, -6.9] | -11.1 [-16.0, -6.3] [-14.3, -7.4] | 86.3 | -2.0 [-5.2, +3.8] | 62.9 (15.8) | -1.2 [-3.0, +1.6] | +2.5 [-3.5, +10.4] | +0.2 [-5.0, +7.1] | 26.8 / 77.1 |
| d18b_gru_task_rep_seed2 | 112.9 | 69.6 | -3.7 [-7.8, +0.3] [-7.3, -0.8] | -3.9 [-8.2, +0.4] [-7.8, -1.0] | 85.1 | -3.3 [-7.6, +1.0] | 60.4 (17.0) | -3.7 [-7.8, +0.1] | -2.7 [-9.1, +6.9] | -5.1 [-12.0, +2.8] | 24.5 / 68.2 |
| d18b_gru_scene_seed0 | 133.2 | 69.3 | -4.0 [-8.0, -0.1] [-6.9, -1.1] | -4.2 [-8.4, +0.0] [-7.2, -1.8] | 85.7 | -2.6 [-6.0, -0.1] | 63.0 (14.1) | -1.1 [-3.0, +1.5] | +2.4 [-5.0, +8.7] | -0.0 [-7.2, +5.5] | 23.2 / 64.8 |
| d18b_gru_scene_seed1 | 128.2 | 65.1 | -8.2 [-13.4, -3.0] [-12.2, -1.3] | -8.4 [-13.7, -3.2] [-12.5, -1.9] | 87.0 | -1.3 [-5.5, +1.6] | 64.7 (15.2) | +0.6 [-1.2, +3.2] | +3.3 [-5.5, +11.6] | +0.9 [-7.0, +7.9] | 23.8 / 64.6 |
| d18b_gru_scene_seed2 | 116.3 | 70.2 | -3.0 [-7.2, +1.1] [-6.6, +0.4] | -3.2 [-7.7, +1.1] [-6.9, -0.2] | 85.2 | -3.1 [-7.8, +1.2] | 61.1 (17.0) | -3.0 [-6.3, +0.6] | -4.0 [-9.8, +7.6] | -6.4 [-12.2, +3.3] | 26.4 / 65.0 |

Per suite, same-task q.25 / q.50 (Δ STAC q.25):

**seen**

| row | L10 | spatial | goal | object |
|---|---|---|---|---|
| stac_single | 67.5 / 83.2 (+0.0) | 64.2 / 85.3 (+0.0) | 79.7 / 88.7 (+0.0) | 81.6 / 95.7 (+0.0) |
| all_gbt | 68.1 / 80.4 (+0.6) | 63.4 / 82.7 (-0.8) | 78.8 / 87.3 (-0.8) | 83.6 / 96.5 (+2.0) |
| d18b_gru_task | 66.3 / 80.8 (-1.2) | 57.9 / 83.5 (-6.3) | 77.4 / 86.2 (-2.3) | 63.2 / 91.4 (-18.4) |
| d18b_gru_task_ens | 67.0 / 81.6 (-0.6) | 53.8 / 83.2 (-10.5) | 80.9 / 84.7 (+1.2) | 73.3 / 90.9 (-8.3) |
| d18b_gru_task_rep | 67.4 / 80.4 (-0.2) | 54.5 / 81.3 (-9.7) | 74.9 / 85.3 (-4.8) | 61.2 / 93.0 (-20.4) |
| d18b_gru_task_rep_ens | 66.5 / 82.8 (-1.0) | 49.9 / 81.6 (-14.3) | 76.6 / 87.4 (-3.1) | 62.6 / 88.7 (-19.0) |
| d18b_gru_scene | 69.0 / 82.1 (+1.5) | 55.4 / 83.8 (-8.8) | 73.4 / 88.9 (-6.3) | 57.3 / 89.3 (-24.3) |
| d18b_gru_scene_ens | 70.5 / 83.2 (+3.0) | 52.8 / 82.3 (-11.4) | 74.3 / 89.8 (-5.4) | 57.7 / 87.7 (-23.9) |
| d18b_stack | 67.5 / 83.5 (-0.1) | 67.1 / 87.0 (+2.9) | 79.4 / 87.8 (-0.2) | 83.6 / 96.1 (+2.1) |
| control_d18b_gru_task_shuffled | 48.5 / 48.4 (-19.0) | 53.5 / 51.5 (-10.8) | 51.9 / 48.3 (-27.8) | 51.5 / 50.9 (-30.1) |

**unseen**

| row | L10 | spatial | goal | object |
|---|---|---|---|---|
| stac_single | 68.0 / 83.3 (+0.0) | 64.6 / 85.5 (+0.0) | 79.4 / 88.3 (+0.0) | 81.0 / 96.1 (+0.0) |
| all_gbt | 68.0 / 83.5 (-0.1) | 65.9 / 87.6 (+1.3) | 78.6 / 88.6 (-0.8) | 81.5 / 96.2 (+0.5) |
| d18b_gru_task | 69.3 / 80.7 (+1.2) | 56.4 / 83.2 (-8.2) | 77.0 / 87.1 (-2.4) | 71.6 / 93.0 (-9.4) |
| d18b_gru_task_ens | 69.1 / 82.7 (+1.0) | 57.8 / 83.7 (-6.7) | 78.5 / 88.9 (-0.9) | 76.7 / 92.2 (-4.2) |
| d18b_gru_task_rep | 67.8 / 80.4 (-0.2) | 56.4 / 84.0 (-8.2) | 76.4 / 86.9 (-3.0) | 65.6 / 92.2 (-15.4) |
| d18b_gru_task_rep_ens | 66.4 / 83.5 (-1.6) | 56.2 / 83.8 (-8.4) | 80.5 / 85.9 (+1.1) | 79.3 / 92.4 (-1.7) |
| d18b_gru_scene | 67.5 / 82.7 (-0.5) | 58.4 / 83.3 (-6.1) | 78.1 / 87.1 (-1.3) | 68.8 / 90.7 (-12.2) |
| d18b_gru_scene_ens | 65.3 / 83.9 (-2.8) | 56.7 / 82.9 (-7.9) | 80.5 / 87.1 (+1.1) | 78.1 / 91.8 (-2.8) |
| d18b_stack | 67.6 / 83.8 (-0.4) | 65.5 / 85.2 (+0.9) | 78.0 / 88.6 (-1.4) | 82.3 / 96.3 (+1.3) |
| control_d18b_gru_task_shuffled | 42.0 / 40.5 (-26.1) | 46.5 / 52.6 (-18.1) | 54.1 / 37.1 (-25.3) | 60.0 / 73.1 (-21.0) |

Row-vs-row differences (same draws):

| A − B | protocol | same-task q.25 [scenes] [tasks] | q.50 [tasks] | frontier 3–12 % [tasks] | dec10 [tasks] | matched pairs q.25 [scenes] |
|---|---|---|---|---|---|---|
| d18b_gru_task_rep − d18b_gru_task | seen | -1.71 [-4.28, +0.76] [-3.53, -0.26] | -0.45 [-2.19, +1.52] | +0.57 [-0.41, +2.28] | -0.19 [-1.30, +0.78] | +0.00 [-2.73, +2.83] |
| d18b_gru_task_rep − d18b_gru_task | unseen | -2.01 [-3.96, -0.20] [-3.37, -0.37] | -0.13 [-1.16, +0.90] | +1.61 [-2.26, +6.31] | +1.26 [-0.69, +2.87] | – |
| d18b_gru_task_rep_ens − d18b_gru_task_ens | seen | -4.81 [-8.75, -0.56] [-10.06, -1.44] | +0.05 [-1.66, +2.79] | +0.56 [-1.50, +2.20] | -0.53 [-1.71, +0.49] | -1.45 [-6.48, +3.72] |
| d18b_gru_task_rep_ens − d18b_gru_task_ens | unseen | +0.04 [-2.49, +2.56] [-2.13, +3.42] | -0.45 [-1.75, +0.44] | +2.18 [-2.99, +10.47] | +0.61 [-1.04, +1.99] | – |
| d18b_gru_scene − d18b_gru_task_rep | seen | -0.71 [-2.86, +1.50] [-2.67, +0.88] | +1.02 [-1.17, +3.39] | -1.76 [-3.19, -0.35] | -1.29 [-2.52, -0.25] | -0.40 [-3.17, +2.37] |
| d18b_gru_scene − d18b_gru_task_rep | unseen | +1.65 [+0.02, +3.30] [-0.00, +3.45] | +0.08 [-1.76, +0.99] | -0.83 [-3.93, +2.97] | +0.97 [+0.32, +1.83] | – |
| d18b_gru_scene_ens − d18b_gru_task_rep_ens | seen | -0.08 [-4.19, +3.87] [-3.51, +4.84] | +0.59 [-4.31, +3.59] | -1.07 [-2.92, +0.67] | -0.54 [-1.34, +0.17] | +0.60 [-4.55, +5.77] |
| d18b_gru_scene_ens − d18b_gru_task_rep_ens | unseen | -0.45 [-2.02, +1.21] [-1.70, +0.47] | +0.02 [-0.90, +0.77] | -1.92 [-5.60, +2.16] | +1.17 [+0.12, +2.57] | – |

## 4. Chosen epochs and pair counts per epoch (refit run)

| row | protocol_part | seed | epochs | holdout AUROC best (ep 1 / last) | pairs formed | surviving | surviving same-scene / same-task | surviving by suite, c = 13 / 25 / 38 |
|---|---|---|---|---|---|---|---|---|
| d18b_gru_task | seen_0 | 0 | 1 | 63.598 (63.598 / 57.224) | 5374.0 | 1810.0 | 0.0 / 1810.0 | goal 159.0/6.0/0; long 839.0/413.0/141.0; object 134.0/0/0; spatial 118.0/0/0 |
| d18b_gru_task | seen_1 | 0 | 21 | 70.579 (65.379 / 58.841) | 5195.0 | 1697.0 | 0.0 / 1697.0 | goal 139.5/8.6/0; long 787.0/449.6/78.1; object 134.5/2.1/0; spatial 97.7/0/0 |
| d18b_gru_task | unseen_0 | 0 | 60 | 65.214 (58.714 / 65.214) | 11520.0 | 3547.1 | 0.0 / 3547.1 | goal 229.0/0.5/0; long 1711.9/735.0/334.3; object 399.3/2.3/0; spatial 134.9/0/0 |
| d18b_gru_task | unseen_1 | 0 | 2 | 74.767 (68.046 / 72.492) | 9631.0 | 3476.5 | 0.0 / 3476.5 | goal 390.0/25.5/0; long 1493.0/1047.5/86.0; object 119.5/0/0; spatial 315.0/0/0 |
| d18b_gru_task | seen_0 | 1 | 24 | 63.598 (60.482 / 58.924) | 5374.0 | 1824.0 | 0.0 / 1824.0 | goal 163.8/5.2/0; long 820.4/439.4/134.4; object 131.7/0/0; spatial 129.0/0/0 |
| d18b_gru_task | seen_1 | 1 | 3 | 63.001 (51.709 / 51.857) | 5195.0 | 1693.7 | 0.0 / 1693.7 | goal 146.0/10.3/0; long 784.7/436.3/83.7; object 129.0/1.3/0; spatial 102.3/0/0 |
| d18b_gru_task | unseen_0 | 1 | 56 | 61.429 (48.571 / 59.357) | 11520.0 | 3544.0 | 0.0 / 3544.0 | goal 223.8/0.7/0; long 1709.2/741.1/329.5; object 403.7/2.2/0; spatial 133.9/0/0 |
| d18b_gru_task | unseen_1 | 1 | 60 | 74.457 (65.874 / 74.457) | 9631.0 | 3487.1 | 0.0 / 3487.1 | goal 385.4/29.1/0; long 1499.4/1043.5/91.2; object 127.7/0/0; spatial 310.8/0/0 |
| d18b_gru_task | seen_0 | 2 | 52 | 63.598 (56.799 / 59.773) | 5374.0 | 1814.8 | 0.0 / 1814.8 | goal 161.5/5.3/0; long 820.5/437.7/133.4; object 127.7/0/0; spatial 128.7/0/0 |
| d18b_gru_task | seen_1 | 2 | 5 | 62.556 (51.857 / 52.452) | 5195.0 | 1707.8 | 0.0 / 1707.8 | goal 136.8/7.8/0; long 780.0/465.2/79.4; object 134.6/1.6/0; spatial 102.4/0/0 |
| d18b_gru_task | unseen_0 | 2 | 5 | 71.071 (54.857 / 59.071) | 11520.0 | 3521.6 | 0.0 / 3521.6 | goal 225.6/1.0/0; long 1699.2/728.8/331.6; object 399.2/2.4/0; spatial 133.8/0/0 |
| d18b_gru_task | unseen_1 | 2 | 1 | 79.938 (79.938 / 73.63) | 9631.0 | 3472.0 | 0.0 / 3472.0 | goal 378.0/32.0/0; long 1508.0/1033.0/95.0; object 121.0/0/0; spatial 305.0/0/0 |
| d18b_gru_task_rep | seen_0 | 0 | 4 | 63.314 (56.799 / 61.756) | 24075.0 | 12520.8 | 0.0 / 12520.8 | goal 156.0/5.8/0; long 7058.2/3879.5/1156.5; object 131.0/0/0; spatial 133.8/0/0 |
| d18b_gru_task_rep | seen_1 | 0 | 2 | 71.471 (66.419 / 61.813) | 24882.0 | 12730.0 | 0.0 / 12730.0 | goal 140.5/10.0/0; long 7381.5/3985.5/980.5; object 145.5/1.0/0; spatial 85.5/0/0 |
| d18b_gru_task_rep | unseen_0 | 0 | 12 | 65.714 (51.643 / 58.143) | 52748.0 | 25951.1 | 0.0 / 25951.1 | goal 231.3/0.3/0; long 15453.4/6630.8/3092.4; object 400.8/2.2/0; spatial 139.8/0/0 |
| d18b_gru_task_rep | unseen_1 | 0 | 5 | 72.802 (67.735 / 68.149) | 45671.0 | 24718.6 | 0.0 / 24718.6 | goal 391.6/27.4/0; long 13504.6/9224.8/1125.6; object 131.0/0/0; spatial 313.6/0/0 |
| d18b_gru_task_rep | seen_0 | 1 | 28 | 63.881 (55.241 / 57.79) | 24075.0 | 12499.5 | 0.0 / 12499.5 | goal 163.9/6.2/0; long 7025.9/3884.6/1154.9; object 133.0/0/0; spatial 131.0/0/0 |
| d18b_gru_task_rep | seen_1 | 1 | 3 | 64.785 (49.48 / 57.801) | 24882.0 | 12785.7 | 0.0 / 12785.7 | goal 139.3/10.7/0; long 7414.3/4005.3/973.0; object 131.7/1.3/0; spatial 110.0/0/0 |
| d18b_gru_task_rep | unseen_0 | 1 | 50 | 59.857 (51.214 / 57.071) | 52748.0 | 25966.4 | 0.0 / 25966.4 | goal 224.0/0.6/0; long 15454.6/6644.2/3099.7; object 406.6/1.9/0; spatial 134.8/0/0 |
| d18b_gru_task_rep | unseen_1 | 1 | 60 | 69.7 (62.565 / 69.7) | 45671.0 | 24736.7 | 0.0 / 24736.7 | goal 388.0/28.4/0; long 13518.2/9241.5/1124.7; object 125.9/0/0; spatial 310.1/0/0 |
| d18b_gru_task_rep | seen_0 | 2 | 2 | 66.856 (55.099 / 58.782) | 24075.0 | 12491.5 | 0.0 / 12491.5 | goal 171.5/6.5/0; long 7052.0/3865.5/1137.0; object 131.0/0/0; spatial 128.0/0/0 |
| d18b_gru_task_rep | seen_1 | 2 | 59 | 63.447 (55.869 / 62.407) | 24882.0 | 12739.3 | 0.0 / 12739.3 | goal 144.9/8.7/0; long 7348.8/4027.3/983.2; object 129.2/1.6/0; spatial 95.6/0/0 |
| d18b_gru_task_rep | unseen_0 | 2 | 4 | 65.143 (50.357 / 63.071) | 52748.0 | 25969.2 | 0.0 / 25969.2 | goal 224.5/0.2/0; long 15480.8/6628.2/3098.2; object 397.5/2.0/0; spatial 137.8/0/0 |
| d18b_gru_task_rep | unseen_1 | 2 | 1 | 77.87 (77.87 / 69.286) | 45671.0 | 24662.0 | 0.0 / 24662.0 | goal 378.0/29.0/0; long 13435.0/9258.0/1126.0; object 130.0/0/0; spatial 306.0/0/0 |
| d18b_gru_scene | seen_0 | 0 | 42 | 64.731 (58.499 / 63.456) | 9816.0 | 4289.2 | 217.6 / 4071.6 | goal 166.0/4.9/0; long 2300.5/1335.5/220.5; object 131.8/0/0; spatial 130.0/0/0 |
| d18b_gru_scene | seen_1 | 0 | 60 | 70.579 (68.796 / 70.579) | 7920.0 | 3274.4 | 287.2 / 2987.2 | goal 140.9/8.8/0; long 1697.8/1002.0/195.3; object 131.6/1.9/0; spatial 96.2/0/0 |
| d18b_gru_scene | unseen_0 | 0 | 19 | 66.857 (51.786 / 64.714) | 15242.0 | 5951.7 | 274.4 / 5677.4 | goal 230.9/0.8/0; long 2955.2/1529.5/694.6; object 404.1/2.2/0; spatial 134.6/0/0 |
| d18b_gru_scene | unseen_1 | 0 | 6 | 74.147 (67.735 / 68.666) | 19250.0 | 8535.0 | 223.3 / 8311.7 | goal 397.8/27.8/0; long 4727.2/2885.2/71.5; object 126.7/0/0; spatial 298.8/0/0 |
| d18b_gru_scene | seen_0 | 1 | 38 | 64.589 (57.224 / 59.632) | 9816.0 | 4272.6 | 216.1 / 4056.5 | goal 158.9/5.4/0; long 2295.1/1333.8/220.2; object 130.6/0/0; spatial 128.5/0/0 |
| d18b_gru_scene | seen_1 | 1 | 3 | 64.487 (49.331 / 61.813) | 7920.0 | 3298.3 | 291.3 / 3007.0 | goal 137.0/7.7/0; long 1719.7/1015.7/192.7; object 132.7/2.3/0; spatial 90.7/0/0 |
| d18b_gru_scene | unseen_0 | 1 | 15 | 65.0 (52.286 / 56.214) | 15242.0 | 5942.0 | 275.6 / 5666.4 | goal 224.7/0.5/0; long 2937.9/1556.4/688.2; object 396.8/2.5/0; spatial 134.9/0/0 |
| d18b_gru_scene | unseen_1 | 1 | 49 | 69.39 (62.565 / 69.286) | 19250.0 | 8547.1 | 229.4 / 8317.7 | goal 382.3/28.7/0; long 4703.0/2920.2/72.5; object 129.3/0/0; spatial 311.1/0/0 |
| d18b_gru_scene | seen_0 | 2 | 2 | 65.864 (52.833 / 62.89) | 9816.0 | 4214.5 | 204.0 / 4010.5 | goal 166.0/4.0/0; long 2252.5/1329.0/217.0; object 127.0/0/0; spatial 119.0/0/0 |
| d18b_gru_scene | seen_1 | 2 | 58 | 60.624 (55.869 / 59.287) | 7920.0 | 3271.6 | 288.3 / 2983.4 | goal 142.3/9.2/0; long 1688.1/1011.0/194.8; object 129.6/1.7/0; spatial 94.9/0/0 |
| d18b_gru_scene | unseen_0 | 2 | 11 | 66.786 (52.0 / 63.643) | 15242.0 | 5944.3 | 276.7 / 5667.5 | goal 218.5/0.7/0; long 2964.6/1532.0/688.2; object 401.6/2.2/0; spatial 136.5/0/0 |
| d18b_gru_scene | unseen_1 | 2 | 1 | 77.973 (77.973 / 71.458) | 19250.0 | 8523.0 | 234.0 / 8289.0 | goal 387.0/32.0/0; long 4670.0/2951.0/77.0; object 108.0/0/0; spatial 298.0/0/0 |
| control_d18b_gru_task_shuffled | seen_0 | 0 | 20 | 63.022 (61.151 / 56.259) | 5374.0 | 1939.7 | 0.0 / 1939.7 | goal 151.7/5.2/0; long 812.0/474.4/254.8; object 124.9/1.6/0; spatial 115.2/0/0 |
| control_d18b_gru_task_shuffled | seen_1 | 0 | 27 | 52.317 (46.487 / 49.028) | 5195.0 | 1856.1 | 0.0 / 1856.1 | goal 124.2/16.6/0; long 784.5/492.7/219.7; object 131.6/5.1/0; spatial 81.7/0/0 |
| control_d18b_gru_task_shuffled | unseen_0 | 0 | 10 | 51.56 (51.189 / 48.366) | 11520.0 | 3877.1 | 0.0 / 3877.1 | goal 180.7/10.8/0; long 1695.4/895.9/612.8; object 357.3/3.8/0; spatial 120.4/0/0 |
| control_d18b_gru_task_shuffled | unseen_1 | 0 | 18 | 62.5 (59.091 / 55.332) | 9631.0 | 3574.2 | 0.0 / 3574.2 | goal 360.3/24.5/0; long 1508.5/980.5/287.6; object 120.5/1.1/0; spatial 291.2/0/0 |
| control_d18b_gru_task_shuffled | seen_0 | 1 | 50 | 56.599 (51.429 / 53.741) | 5374.0 | 1958.2 | 0.0 / 1958.2 | goal 154.4/9.4/0; long 814.0/473.7/258.5; object 125.0/3.2/0; spatial 120.1/0/0 |
| control_d18b_gru_task_shuffled | seen_1 | 1 | 42 | 60.514 (52.042 / 57.337) | 5195.0 | 1827.3 | 0.0 / 1827.3 | goal 130.6/16.3/0; long 791.5/472.6/206.7; object 127.4/2.4/0; spatial 79.9/0/0 |
| control_d18b_gru_task_shuffled | unseen_0 | 1 | 41 | 53.576 (48.597 / 48.738) | 11520.0 | 3903.7 | 0.0 / 3903.7 | goal 156.9/31.4/0; long 1707.6/899.0/609.3; object 379.4/8.3/0; spatial 111.8/0/0 |
| control_d18b_gru_task_shuffled | unseen_1 | 1 | 56 | 51.832 (45.308 / 50.67) | 9631.0 | 3650.0 | 0.0 / 3650.0 | goal 382.8/35.7/0; long 1500.3/992.4/329.5; object 120.8/0/0; spatial 288.5/0/0 |
| control_d18b_gru_task_shuffled | seen_0 | 2 | 3 | 59.51 (59.222 / 49.712) | 5374.0 | 1940.7 | 0.0 / 1940.7 | goal 161.0/13.7/0; long 802.7/471.0/259.3; object 118.3/2.0/0; spatial 112.7/0/0 |
| control_d18b_gru_task_shuffled | seen_1 | 2 | 5 | 58.1 (48.754 / 57.632) | 5195.0 | 1838.6 | 0.0 / 1838.6 | goal 109.4/16.8/0; long 780.0/511.4/207.6; object 121.4/3.2/0; spatial 88.8/0/0 |
| control_d18b_gru_task_shuffled | unseen_0 | 2 | 29 | 54.792 (47.774 / 50.491) | 11520.0 | 3942.3 | 0.0 / 3942.3 | goal 169.9/25.4/0; long 1711.0/917.3/622.6; object 373.8/7.9/0; spatial 114.6/0/0 |
| control_d18b_gru_task_shuffled | unseen_1 | 2 | 60 | 54.775 (51.873 / 54.775) | 9631.0 | 3576.9 | 0.0 / 3576.9 | goal 373.6/24.0/0; long 1500.4/965.3/311.7; object 120.9/0/0; spatial 281.1/0/0 |

`d18b_stack` weights (STAC, GRU) and λ per protocol_part: seen_0: w [3.9025, 0.2587], λ 100.0; seen_1: w [3.8182, 0.2924], λ 100.0; unseen_0: w [2.8239, 0.0037], λ 10000.0; unseen_1: w [5.2518, 0.3005], λ 100.0.

## 5. Matched pairs inside a scene (LIBERO-10 development replicates, set E, seen parts, q = .25)

| row | within-scene AUROC [scenes] | Δ STAC [scenes] | Δ all_gbt [scenes] | within − between [scenes] |
|---|---|---|---|---|
| stac_single | 58.4 [52.7, 64.0] | +0.0 [+0.0, +0.0] | +0.1 [-4.1, +4.2] | -12.0 [-18.5, -5.6] |
| all_gbt | 58.3 [52.9, 63.4] | -0.1 [-4.2, +4.1] | +0.0 [+0.0, +0.0] | -12.9 [-19.6, -6.2] |
| d18b_gru_task | 56.0 [51.7, 60.1] | -2.4 [-7.2, +2.1] | -2.3 [-7.2, +2.6] | -13.6 [-18.4, -8.8] |
| d18b_gru_task_ens | 57.1 [51.7, 62.3] | -1.3 [-6.8, +3.8] | -1.2 [-7.0, +4.6] | -13.3 [-19.4, -7.4] |
| d18b_gru_task_rep | 56.0 [51.9, 59.8] | -2.4 [-7.5, +2.5] | -2.3 [-7.5, +2.8] | -13.2 [-18.1, -8.4] |
| d18b_gru_task_rep_ens | 55.7 [49.7, 61.3] | -2.8 [-9.0, +3.4] | -2.7 [-8.8, +3.7] | -14.8 [-21.2, -8.8] |
| d18b_gru_scene | 55.6 [51.1, 59.8] | -2.9 [-7.9, +2.2] | -2.7 [-8.3, +2.8] | -16.2 [-20.9, -11.6] |
| d18b_gru_scene_ens | 56.3 [50.3, 61.6] | -2.2 [-7.5, +3.2] | -2.0 [-8.4, +4.4] | -16.7 [-22.8, -11.0] |
| d18b_stack | 58.4 [53.0, 63.9] | +0.0 [-2.1, +2.0] | +0.1 [-4.4, +4.4] | -12.3 [-18.6, -6.1] |
| control_d18b_gru_task_shuffled | 50.9 [47.7, 54.1] | -7.6 [-14.0, -1.0] | -7.4 [-14.1, -0.8] | +1.3 [-2.4, +5.1] |
| d18b_gru_task_seed0 | 56.4 [51.0, 61.6] | -2.0 [-8.0, +4.0] | -1.9 [-7.7, +4.4] | -14.6 [-20.3, -8.3] |
| d18b_gru_task_seed1 | 54.2 [48.5, 59.7] | -4.2 [-9.7, +1.1] | -4.1 [-9.9, +2.1] | -13.2 [-19.2, -7.1] |
| d18b_gru_task_seed2 | 57.3 [51.7, 62.2] | -1.1 [-6.7, +4.4] | -1.0 [-6.9, +5.0] | -13.0 [-18.9, -7.6] |
| d18b_gru_task_rep_seed0 | 54.9 [49.5, 60.3] | -3.5 [-9.8, +2.6] | -3.4 [-9.6, +3.0] | -13.7 [-20.3, -7.3] |
| d18b_gru_task_rep_seed1 | 54.6 [49.1, 59.8] | -3.9 [-9.8, +1.8] | -3.7 [-9.7, +2.1] | -14.5 [-20.9, -8.1] |
| d18b_gru_task_rep_seed2 | 58.4 [53.3, 63.4] | +0.0 [-6.7, +6.7] | +0.1 [-6.6, +7.0] | -11.4 [-17.2, -5.7] |
| d18b_gru_scene_seed0 | 54.2 [48.6, 59.5] | -4.2 [-9.7, +1.4] | -4.1 [-10.4, +2.6] | -18.1 [-24.3, -12.0] |
| d18b_gru_scene_seed1 | 54.0 [48.3, 59.7] | -4.5 [-10.6, +2.0] | -4.3 [-10.9, +2.1] | -14.9 [-21.1, -8.8] |
| d18b_gru_scene_seed2 | 58.6 [53.4, 63.5] | +0.1 [-6.1, +6.3] | +0.2 [-6.2, +6.5] | -15.7 [-21.0, -10.5] |

## 6. Control: `d18b_gru_task` on labels permuted within task (three seeds)

| row | seen q.25 [tasks] | seen q.50 [tasks] | unseen q.25 [tasks] | unseen q.50 [tasks] | matched pairs q.25 |
|---|---|---|---|---|---|
| control_d18b_gru_task_shuffled | 51.34 [47.32, 54.95] | 49.78 [46.16, 52.13] | 50.61 [45.79, 55.61] | 50.82 [42.78, 63.05] | 50.88 |
| control_d18b_gru_task_shuffled_seed0 | 53.20 [46.69, 60.67] | 59.92 [52.14, 65.80] | 42.61 [34.17, 51.04] | 39.71 [22.70, 61.22] | 52.65 |
| control_d18b_gru_task_shuffled_seed1 | 53.21 [48.47, 57.31] | 46.16 [38.82, 53.61] | 53.29 [44.52, 61.62] | 51.09 [41.92, 66.50] | 53.25 |
| control_d18b_gru_task_shuffled_seed2 | 47.62 [41.53, 52.37] | 43.27 [34.56, 50.27] | 55.95 [51.61, 61.10] | 61.67 [55.27, 71.76] | 46.75 |

## 7. Q55 as numbers (seen four-suite mean; mechanical reading)

| part | row | quantity | value [tasks] | registered range | inside / outside |
|---|---|---|---|---|---|
| (a) | control_d18b_gru_task_shuffled (seed mean) | same-task q.25 | 51.34 [47.32, 54.95] | 45 to 55 | inside |
| (a) | control_d18b_gru_task_shuffled (seed mean) | same-task q.50 | 49.78 [46.16, 52.13] | 45 to 55 | inside |
| (b) | d18b_gru_task (seed mean) | Δ STAC q.25 | -7.05 [-9.54, -4.15] | −4 to +2, task interval including zero or below zero (lower end ≤ 0) | outside |
| (b) (not the registered row) | d18b_gru_task_ens | Δ STAC q.25 | -4.54 [-6.92, -2.09] | same | outside |
| (c) | d18b_gru_scene − d18b_gru_task_rep (seed means) | same-task q.25 | -0.71 [-2.67, +0.88] | −2 to +2 | inside |
| (c) (not the registered row) | ensembles | same-task q.25 | -0.08 [-3.51, +4.84] | −2 to +2 | inside |
| (d) | d18b_stack | Δ STAC same-task q.25 | +1.16 [-0.46, +2.89] | −1.5 to +1.5 | inside |
| (d) | d18b_stack | frontier Δ vs gate+timer+all_gbt alarm, 3–12 % | -2.39 [-4.43, -0.81] | below +2 | inside |
| (e) | the four Q55 variants | meeting DR-E1 (4) with a decision value above all_gbt's +3.0 (all_gbt here: +2.99) | meeting the test: d18b_stack; of them with Δ dec10 > +3.0: none | none | inside |

Summary (mechanical): (a) inside; (b) outside; (c) inside; (d) inside; (e) inside.

**DR-E1 (4), quoted:** "promotion of a DEPLOYABLE variant (no simulator state, no outcome of other rollouts) to the full evaluation: the task-level interval of its difference to STAC-Single excludes zero on the seen or unseen four-suite mean of the same-task AUROC at q = .25, or of the decision value at the 10 % budget at matched loss (realised loss not above the reference's by more than 0.5 point); at most two per batch" (read as lower end > 0; same-task intervals with independent draws per suite).

| row | criteria met |
|---|---|
| d18b_gru_task | none |
| d18b_gru_task_rep | none |
| d18b_gru_scene | none |
| d18b_stack | seen dec10 +0.74 [+0.30, +1.37] (lost10 9.58 vs 9.36); unseen dec10 +0.25 [+0.10, +0.58] (lost10 16.96 vs 17.36) |
| d18b_gru_task_ens | none |
| d18b_gru_task_rep_ens | none |
| d18b_gru_scene_ens | none |

Nothing is promoted by this report.

## 8. Diagnostic, NOT part of Q55: is the harness's same-task metric coupled to episode length?

Trivial label-free scores through `metrics.pair_sums` / `stat` on the development parts (`scripts/r9b_length_diag.py`): 'number of calls elapsed' (s_k = k) and 'episode still running at call c' (s_k = 1 at every call the episode has), q = .25 / .50, seen and unseen, four suites: all 32 same-task AUROCs equal 50.0: **True** (min 50.000000, max 50.000000). Reason: the window is calls 0..min(L, c)−1, failures run to the step limit and every at-risk success has L ≥ c, so every compared window ends at the same call. For contrast, the POOLED q = .25 AUROC of 'calls elapsed' (no at-risk restriction) per cell: seen|10 50.0, seen|spatial 50.0, seen|goal 50.0, seen|object 50.0, unseen|10 50.0, unseen|spatial 50.0, unseen|goal 50.0, unseen|object 50.0. The pooled value is 50 here only because no development success ends before the q = .25 cut (10|q25: 0 of 412 successes shorter than the cut, shortest 20 calls, spatial|q25: 0 of 491 successes shorter than the cut, shortest 7 calls, goal|q25: 0 of 578 successes shorter than the cut, shortest 8 calls, object|q25: 0 of 604 successes shorter than the cut, shortest 11 calls); at q = .50 the still-running rule excludes 10 177 of 412, spatial 210 of 491, goal 464 of 578, object 253 of 604 successes, and the same-task values stay at 50.0 (`scratch/r9/length_diag_atrisk.json`).

