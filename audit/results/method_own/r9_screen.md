# Round-9 screen of three directions from the reading digest (Q54) — development scenes only ([exp-R9S])

Written 2026-11-21 09:45 by `scripts/r9_report.py` from `scratch/r9/panel.pkl` (`scripts/r9_screen.py --panel`). Code commit of the fits: `9dc96f2` (results commit: the commit following 9dc96f2 tagged '[exp-R9S] results'). Rule DR-E1 development protocol (`cache/e3/protocol/`, lock guard on; 2,160 locked episodes never requested: lock-denied count 0 in every job). No evaluation entry point was run. Table rows: `results/method_own/r9_screen.tsv` (columns of `screen.tsv`; their intervals = independent draws per suite); full numbers `results/method_own/rows/r9_<row>.json`.

## 1. Definitions read from the harness, and the choices fixed before the first fit

- **STAC-Single** (`featx.stac`, `ownaudit_extra.feats`): score at call k = Σ_{j≤k} tce_j, tce_j = mean over the 40 overlap steps i and the 7 action dims d of (a_{j−1}[10+i, d] − a_j[i, d])², a_j = executed chunk (row 0 of `chunks_env`, env action units, float32), tce_0 = 0. Squared error, all dims, cumulative sum; the harness takes the running maximum.
- **Chunk geometry**: H = 50 steps, R = 10 steps executed per call, D = 7 = [dx, dy, dz, 3 rotation (axis-angle delta), gripper] (LIBERO delta end-effector pose + gripper; the harness treats dims 0–5 as arm, 6 as gripper). Position dims = 0–2. Executed-chunk value ranges over the development episodes: min [-1.03, -0.99, -1.13, -0.19, -0.24, -0.35, -1.12], max [1.08, 1.0, 1.07, 0.29, 0.33, 0.4, 1.1].
- **`all_gbt` features** (58 per call): `stac` (log1p STAC, TCE, running-max TCE, last-3 mean TCE, ACM, exec jerk, exec jump, cumulative exec jump, instruction gap), `disp` (10 sampled-chunk dispersion features), `prop` (8 proprioceptive), `ev` (18 proprioceptive grasp events), `time` (k / step limit), hidden state (8 PCA components fitted on the fit part + ‖Δh‖, cos(h_k, h_{k−1}), cumulative ‖Δh‖, ‖h_k − h_0‖); boosted trees (Newton, ≤ 150 trees, tree count by a scene-held-out third) from the exact STAC offset log1p(STAC/q) + c.
- **LightGBM / XGBoost**: neither is installed in `env/` (import fails) → `d18_gbt_pairrank` is **skipped** (no install).
- Choices (fixed at 09:23 before any fit; JOURNAL `[exp-R9S]` line, commit 9dc96f2):
  - D19: v_min_d = 5th percentile of the chunk-prefix range (steps 0..39 of the current chunk) over all calls (incl. call 0) of the fit part, per dim; ŝ_0 = 0; EMA s_{−1} = 0; rank-OR = mid-rank ECDF against the fit-part episodes still running at call k (the last call index of the longest fit episode is used beyond it); every D19 variant is fitted on label-stripped fit episodes.
  - D18 GRU: max_t over the whole trajectory; features = `all_gbt`'s per-call vector, standardised on the fit part and clipped to ±10; epoch count chosen on the harness's scene-held-out third of the fit part (same-task AUROC q = .25 on its campaign-1 episodes after every epoch, gain > 1e-4, ≥ 1 epoch), then refit on the whole fit part for that many epochs; torch seed 1000·s + 100·part (+7 unseen), s ∈ {0, 1, 2}; ensemble = mean over seeds of the seed score z-scored on its fit-part calls; seed mean = every statistic and bootstrap replicate averaged over the three seed panels.
  - `d18_gru_scene`: fit part = the harness's (campaign 1, part ≠ j) **plus the campaign-2 LIBERO-10 replicates of the fit-part scenes** (campaign 1 alone has only seed 0 / seed 1 per scene); scene = exact-replicate set E (`repset.in_E`); the E-episodes of a scene with both outcomes in the fit part pair only inside that scene, all other episodes pair inside their task. This variant therefore also sees more LIBERO-10 training episodes than `d18_gru_task`.
  - `d18_stack`: member = the 3-seed `d18_gru_task` ensemble; `all_stack`'s Stack code unchanged.
  - D9: PCA (32) of the running mean of the 2,880-d hidden state, fitted on running-mean vectors of fit-part calls k < ceil(0.50 T_g) (≤ 15,000 rows, standardised by their mean / sd); `d9_logit_hsmean32` features = log1p STAC, TCE, running-max TCE, last-3 mean TCE + 32 components; logistic C = 1, call weight 1/n_calls × class balance, ≤ 40,000 rows.
  - Intervals: four-suite task- and scene-level intervals of same-task AUROC with independent draws per suite (`rep_common.boot_weights(gt, 2000, 20761121 + suite index)`, = `boot_run.py`'s fresh run 0); decision-value and frontier draws were already per suite in the harness (unchanged); matched pairs = one suite (harness draws).
  - Readings: 'within 2 points' = |Δ| ≤ 2; 'interval excluding zero' for promotion = lower end > 0; Q54 (b)–(d) read on the seen four-suite mean; D18 GRU rows by their seed mean (ensemble shown next to it).

## 2. Reproduction of the reference rows (before any new variant was fitted)

- `stac_single`: harness `e3_screen.run_variant` + `e3_screen.panel` vs `results/method_own/rows/stac_single.json` (commit 0b97224, same protocol keys md5 True): 702 numbers, max |difference| = 0; fit infos max |diff| 0; this driver's scores identical to the harness's: True; this driver's panel (coupled draws) vs the json: max |diff| 0 over 50 numbers.
- `all_gbt`: harness `e3_screen.run_variant` + `e3_screen.panel` vs `results/method_own/rows/all_gbt.json` (commit 0b97224, same protocol keys md5 True): 702 numbers, max |difference| = 0; fit infos max |diff| 0; this driver's scores identical to the harness's: True; this driver's panel (coupled draws) vs the json: max |diff| 0 over 50 numbers.

Reference rows, four-suite mean, registered-style (coupled) against independent-draw intervals:

| row | protocol | same-task q.25 level [tasks] coupled | independent | Δ STAC q.25 [scenes] [tasks] coupled | independent |
|---|---|---|---|---|---|
| stac_single | seen | 73.2 [67.4, 78.7] | [66.0, 79.4] | +0.0 [+0.0, +0.0] [+0.0, +0.0] | [+0.0, +0.0] [+0.0, +0.0] |
| stac_single | unseen | 73.3 [67.4, 78.8] | [66.1, 79.3] | +0.0 [+0.0, +0.0] [+0.0, +0.0] | [+0.0, +0.0] [+0.0, +0.0] |
| all_gbt | seen | 73.5 [65.2, 80.4] | [65.6, 80.1] | +0.2 [-2.7, +3.1] [-3.5, +3.3] | [-2.7, +3.4] [-3.3, +3.5] |
| all_gbt | unseen | 73.5 [67.5, 79.0] | [66.6, 79.7] | +0.2 [-1.3, +1.7] [-1.1, +2.1] | [-1.3, +1.8] [-1.0, +1.9] |

## 3. Panel, seen protocol (four-suite mean; development scenes)

Δ = variant − reference on the same episodes; same-task intervals with independent draws per suite (scenes within task / tasks); decision value and frontier intervals = task bootstrap (per suite, as the harness). dec10 = failing-attempt time saved at a 10 % lost-success budget (gate + timer + alarm), lost10 = realised lost successes. Frontier = DR-M5 mean over realised loss 3–12 %. CPU s = fit + scoring of the variant (seeds summed; seed-mean and ensemble rows carry the same total).

| variant | status | CPU s | same-task q.25 | Δ STAC [scenes] [tasks] | Δ all_gbt [scenes] [tasks] | q.50 | Δ STAC q.50 [tasks] | frontier Δ vs gate+timer+STAC alarm [tasks] | frontier Δ vs gate+timer+all_gbt alarm [tasks] | dec10 (lost10) | Δ dec10 STAC [tasks] | Δ dec10 all_gbt [tasks] | far sd / max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| stac_single | ok | 0.0 | 73.2 | +0.0 [+0.0, +0.0] [+0.0, +0.0] | -0.2 [-3.4, +2.7] [-3.5, +3.3] | 88.2 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -3.2 [-5.2, -1.4] | 66.0 (9.4) | +0.0 [+0.0, +0.0] | -3.0 [-4.3, -1.7] | 12.0 / 32.9 |
| all_gbt | ok | 214.1 | 73.5 | +0.2 [-2.7, +3.4] [-3.3, +3.5] | +0.0 [+0.0, +0.0] [+0.0, +0.0] | 86.7 | -1.5 [-2.8, +0.5] | +3.2 [+1.4, +5.2] | +0.0 [+0.0, +0.0] | 69.0 (9.8) | +3.0 [+1.7, +4.3] | +0.0 [+0.0, +0.0] | 17.1 / 49.8 |
| d19_rangenorm_cum | ok | 0.2 | 72.6 | -0.7 [-3.9, +2.4] [-3.1, +1.6] | -0.9 [-5.0, +2.8] [-5.6, +4.0] | 85.5 | -2.7 [-5.8, +2.7] | -8.9 [-11.8, -5.8] | -12.1 [-15.3, -8.3] | 56.5 (9.6) | -9.5 [-12.3, -6.8] | -12.5 [-15.5, -9.5] | 16.3 / 45.4 |
| d19_rangenorm_ema | ok | 0.2 | 72.7 | -0.6 [-3.8, +2.5] [-2.9, +1.6] | -0.8 [-5.0, +2.8] [-5.4, +4.0] | 84.8 | -3.5 [-6.4, +3.6] | -8.7 [-11.6, -5.0] | -11.9 [-15.1, -7.6] | 59.7 (10.4) | -6.3 [-8.7, -3.8] | -9.3 [-11.9, -6.5] | 16.7 / 47.0 |
| d19_pos_cum | ok | 0.1 | 74.5 | +1.2 [-0.9, +3.5] [-0.9, +3.1] | +1.0 [-2.7, +4.7] [-3.4, +5.6] | 87.3 | -0.9 [-2.8, +2.3] | -2.2 [-5.0, -0.5] | -5.4 [-8.7, -3.3] | 63.4 (9.3) | -2.6 [-5.0, -0.1] | -5.6 [-8.3, -2.7] | 14.1 / 42.0 |
| d19_or_rank | ok | 1.3 | 66.7 | -6.6 [-9.8, -3.1] [-10.3, -2.9] | -6.8 [-11.0, -2.5] [-11.8, -1.7] | 73.8 | -14.5 [-20.7, -8.9] | -16.8 [-21.6, -11.8] | -20.0 [-25.0, -14.6] | 47.5 (9.3) | -18.5 [-24.4, -13.7] | -21.4 [-27.4, -16.2] | 9.9 / 31.9 |
| d18_gru_task | ok | 239.8 | 66.9 | -6.4 [-10.2, -2.5] [-8.6, -3.8] | -6.6 [-10.6, -2.6] [-10.1, -2.7] | 86.1 | -2.2 [-4.4, +2.0] | -1.5 [-3.5, +1.1] | -4.7 [-7.2, -2.0] | 64.8 (9.2) | -1.2 [-2.5, +0.5] | -4.2 [-5.7, -2.2] | 16.0 / 46.2 |
| d18_gru_task_ens | ok | 239.8 | 68.2 | -5.1 [-9.6, -0.7] [-7.8, -2.0] | -5.3 [-9.9, -0.7] [-8.4, -1.7] | 85.0 | -3.2 [-6.9, +1.8] | +0.5 [-1.8, +3.4] | -2.7 [-4.8, +0.1] | 66.5 (8.9) | +0.5 [-0.6, +2.1] | -2.5 [-3.7, -0.8] | 14.9 / 42.1 |
| d18_gru_scene | ok | 282.7 | 64.6 | -8.6 [-12.3, -4.8] [-11.2, -5.7] | -8.9 [-12.5, -5.1] [-12.4, -5.0] | 86.0 | -2.2 [-5.3, +1.8] | -0.9 [-3.2, +1.5] | -4.1 [-6.7, -1.7] | 65.6 (9.5) | -0.4 [-1.6, +1.3] | -3.4 [-4.6, -1.7] | 14.4 / 40.9 |
| d18_gru_scene_ens | ok | 282.7 | 66.3 | -7.0 [-11.2, -2.6] [-11.9, -3.4] | -7.2 [-11.6, -3.0] [-11.8, -3.7] | 86.6 | -1.7 [-4.9, +2.1] | +0.6 [-1.8, +3.3] | -2.6 [-5.1, +0.1] | 66.6 (9.7) | +0.6 [-0.6, +2.3] | -2.4 [-3.6, -0.7] | 13.0 / 37.2 |
| d18_stack | ok | 396.0 | 69.0 | -4.3 [-7.9, -0.9] [-7.1, -1.2] | -4.5 [-8.7, -0.7] [-8.5, -0.5] | 87.9 | -0.4 [-2.3, +3.3] | +0.9 [-0.4, +2.1] | -2.3 [-4.2, -0.6] | 66.8 (9.3) | +0.9 [+0.2, +1.9] | -2.1 [-3.2, -0.7] | 10.6 / 31.1 |
| d9_gbt_hsmean32 | ok | 498.7 | 73.3 | +0.1 [-2.7, +2.8] [-2.7, +3.1] | -0.2 [-3.4, +3.1] [-2.1, +3.4] | 87.7 | -0.5 [-1.6, +2.0] | +2.0 [+0.4, +3.2] | -1.2 [-3.1, +0.0] | 67.2 (9.8) | +1.3 [+0.2, +1.9] | -1.7 [-2.9, -1.0] | 16.0 / 45.4 |
| d9_logit_hsmean32 | ok | 24.5 | 67.7 | -5.6 [-9.8, -1.4] [-8.9, -1.7] | -5.8 [-9.9, -1.8] [-9.7, -1.4] | 85.1 | -3.1 [-6.8, +2.1] | +1.8 [-1.4, +3.9] | -1.4 [-4.5, +0.4] | 66.7 (9.2) | +0.7 [-2.7, +3.1] | -2.3 [-5.5, -0.5] | 21.9 / 58.0 |
| d18_gru_task_seed0 | ok | 81.5 | 71.7 | -1.5 [-5.6, +3.1] [-4.2, +1.6] | -1.7 [-6.3, +2.8] [-6.4, +3.7] | 87.0 | -1.2 [-3.7, +2.3] | -3.5 [-6.7, +0.5] | -6.7 [-10.4, -2.4] | 63.9 (9.4) | -2.1 [-4.3, +0.5] | -5.1 [-7.4, -2.2] | 17.7 / 49.4 |
| d18_gru_task_seed1 | ok | 86.6 | 65.5 | -7.7 [-12.3, -3.0] [-11.6, -3.1] | -7.9 [-12.7, -3.1] [-12.0, -3.5] | 84.1 | -4.1 [-8.9, +2.9] | +0.4 [-2.1, +3.5] | -2.8 [-5.7, +0.3] | 65.6 (9.2) | -0.4 [-2.0, +1.3] | -3.4 [-5.1, -1.6] | 16.1 / 46.5 |
| d18_gru_task_seed2 | ok | 71.6 | 63.3 | -9.9 [-14.9, -5.1] [-14.1, -5.5] | -10.2 [-15.3, -5.3] [-15.1, -5.3] | 87.1 | -1.2 [-2.8, +2.2] | -1.5 [-3.9, +1.2] | -4.7 [-7.2, -2.1] | 64.9 (9.0) | -1.0 [-2.3, +0.9] | -4.0 [-5.5, -2.2] | 14.1 / 42.9 |
| d18_gru_scene_seed0 | ok | 90.9 | 70.1 | -3.2 [-7.5, +1.4] [-6.8, +0.6] | -3.4 [-7.8, +1.2] [-8.4, +2.2] | 87.5 | -0.7 [-3.7, +1.5] | -1.2 [-4.7, +1.0] | -4.4 [-8.0, -2.2] | 65.2 (9.5) | -0.8 [-2.3, +1.0] | -3.8 [-5.3, -1.9] | 15.9 / 44.2 |
| d18_gru_scene_seed1 | ok | 115.6 | 64.4 | -8.8 [-13.6, -4.0] [-13.5, -3.6] | -9.1 [-14.1, -4.1] [-14.5, -3.5] | 85.0 | -3.2 [-8.3, +3.0] | -0.1 [-2.0, +2.8] | -3.3 [-5.5, -0.3] | 66.4 (9.8) | +0.4 [-0.9, +2.0] | -2.6 [-3.8, -1.1] | 15.8 / 46.3 |
| d18_gru_scene_seed2 | ok | 76.1 | 59.4 | -13.9 [-19.1, -8.7] [-17.1, -9.7] | -14.1 [-19.3, -9.1] [-17.1, -10.4] | 85.5 | -2.7 [-6.7, +2.7] | -1.4 [-4.0, +1.6] | -4.6 [-7.5, -1.7] | 65.3 (9.3) | -0.7 [-2.1, +1.2] | -3.7 [-5.3, -1.7] | 11.5 / 32.3 |
| sanity_lookup | ok | 0.1 | 50.0 | -23.2 [-27.2, -19.1] [-29.4, -16.0] | -23.5 [-27.6, -19.5] [-30.1, -15.6] | 50.0 | -38.2 [-41.8, -27.7] | -18.5 [-25.2, -12.6] | -21.7 [-29.2, -15.0] | 45.3 (9.0) | -20.7 [-27.0, -15.2] | -23.7 [-30.3, -17.6] | 46.9 / 100.0 |
| sanity_d18_gru_task_shuffled | ok | 57.1 | 40.5 | -32.8 [-40.0, -25.6] [-42.5, -20.8] | -33.0 [-40.1, -26.0] [-42.8, -20.8] | 27.1 | -61.1 [-67.6, -44.0] | -19.6 [-26.6, -13.9] | -22.8 [-30.6, -16.3] | 45.3 (9.0) | -20.7 [-27.0, -15.2] | -23.7 [-30.3, -17.6] | 15.6 / 42.1 |

## 4. Panel, unseen protocol (four-suite mean; two tasks per half, realised loss above budget for every row as in round 7)

| variant | status | CPU s | same-task q.25 | Δ STAC [scenes] [tasks] | Δ all_gbt [scenes] [tasks] | q.50 | Δ STAC q.50 [tasks] | frontier Δ vs gate+timer+STAC alarm [tasks] | frontier Δ vs gate+timer+all_gbt alarm [tasks] | dec10 (lost10) | Δ dec10 STAC [tasks] | Δ dec10 all_gbt [tasks] | far sd / max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| stac_single | ok | 0.0 | 73.3 | +0.0 [+0.0, +0.0] [+0.0, +0.0] | -0.2 [-1.8, +1.3] [-1.9, +1.0] | 88.3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -2.4 [-7.7, +1.9] | 64.1 (17.4) | +0.0 [+0.0, +0.0] | -0.2 [-0.7, +0.1] | 18.5 / 46.4 |
| all_gbt | ok | 214.1 | 73.5 | +0.2 [-1.3, +1.8] [-1.0, +1.9] | +0.0 [+0.0, +0.0] [+0.0, +0.0] | 89.0 | +0.7 [-0.1, +1.4] | +2.4 [-1.9, +7.7] | +0.0 [+0.0, +0.0] | 64.3 (17.6) | +0.2 [-0.1, +0.7] | +0.0 [+0.0, +0.0] | 19.5 / 50.8 |
| d19_rangenorm_cum | ok | 0.2 | 72.5 | -0.7 [-3.4, +2.0] [-3.1, +1.6] | -1.0 [-4.0, +2.1] [-4.0, +1.9] | 85.4 | -2.9 [-5.4, +2.1] | -4.0 [-15.8, +3.2] | -6.4 [-16.9, -0.2] | 53.0 (12.8) | -11.1 [-13.2, -7.7] | -11.3 [-13.5, -7.9] | 21.8 / 59.4 |
| d19_rangenorm_ema | ok | 0.2 | 72.8 | -0.5 [-3.2, +2.4] [-2.8, +1.7] | -0.7 [-3.8, +2.4] [-3.7, +2.1] | 84.9 | -3.4 [-6.0, +1.3] | -6.8 [-14.4, +4.8] | -9.2 [-17.1, +0.9] | 56.1 (16.5) | -8.0 [-10.5, -4.6] | -8.2 [-10.9, -4.8] | 21.3 / 58.5 |
| d19_pos_cum | ok | 0.1 | 74.4 | +1.2 [-0.6, +3.2] [-0.9, +3.0] | +1.0 [-1.6, +3.6] [-1.8, +3.2] | 87.2 | -1.1 [-2.8, +1.6] | -0.2 [-7.3, +9.2] | -2.6 [-9.7, +5.7] | 62.3 (15.2) | -1.8 [-4.6, +0.8] | -2.0 [-4.9, +0.6] | 24.5 / 65.8 |
| d19_or_rank | ok | 1.3 | 65.5 | -7.8 [-10.7, -4.7] [-11.5, -3.7] | -8.0 [-11.1, -4.8] [-12.1, -3.9] | 74.2 | -14.1 [-20.2, -8.6] | -20.1 [-24.3, -7.4] | -22.5 [-27.8, -9.9] | 42.2 (14.1) | -21.9 [-25.1, -17.1] | -22.1 [-25.4, -17.3] | 14.3 / 44.8 |
| d18_gru_task | ok | 239.8 | 65.9 | -7.4 [-10.9, -4.0] [-10.5, -3.9] | -7.6 [-11.3, -3.9] [-10.7, -4.4] | 86.0 | -2.4 [-6.4, +1.8] | +0.2 [-5.9, +8.2] | -2.2 [-7.3, +4.7] | 61.9 (15.3) | -2.2 [-4.7, +1.2] | -2.4 [-5.3, +1.0] | 25.1 / 67.1 |
| d18_gru_task_ens | ok | 239.8 | 67.8 | -5.4 [-9.6, -1.4] [-8.7, -2.1] | -5.7 [-10.0, -1.4] [-8.8, -2.9] | 85.9 | -2.4 [-6.4, +1.8] | +2.8 [-6.7, +10.5] | +0.4 [-8.2, +6.7] | 62.7 (17.7) | -1.4 [-4.7, +2.1] | -1.6 [-5.3, +2.0] | 26.0 / 65.1 |
| d18_gru_scene | ok | 282.7 | 64.8 | -8.4 [-12.2, -4.5] [-11.0, -5.1] | -8.7 [-12.7, -4.7] [-11.0, -5.8] | 86.9 | -1.4 [-3.4, +1.3] | +0.1 [-5.9, +7.6] | -2.2 [-7.9, +4.5] | 60.5 (15.0) | -3.7 [-6.2, -0.6] | -3.9 [-6.8, -0.7] | 28.6 / 76.1 |
| d18_gru_scene_ens | ok | 282.7 | 65.8 | -7.4 [-12.0, -3.0] [-10.7, -3.4] | -7.7 [-12.3, -3.1] [-11.1, -3.9] | 88.1 | -0.2 [-1.9, +2.9] | +1.8 [-7.6, +9.6] | -0.6 [-9.2, +6.1] | 62.2 (12.4) | -1.9 [-4.9, +1.1] | -2.1 [-5.6, +1.1] | 22.6 / 62.6 |
| d18_stack | ok | 396.0 | 72.8 | -0.4 [-1.6, +0.7] [-1.3, +0.4] | -0.6 [-2.5, +1.2] [-2.5, +0.8] | 88.3 | -0.0 [-0.9, +1.1] | +0.5 [-2.1, +3.9] | -1.9 [-7.4, +3.2] | 64.5 (16.8) | +0.4 [+0.2, +0.8] | +0.2 [-0.3, +0.7] | 21.9 / 56.8 |
| d9_gbt_hsmean32 | ok | 498.7 | 74.5 | +1.2 [-0.6, +3.2] [-0.9, +3.7] | +1.0 [-0.8, +3.0] [-0.3, +2.5] | 87.9 | -0.4 [-0.8, +1.5] | +3.0 [-1.5, +9.1] | +0.6 [-3.8, +6.5] | 63.9 (16.7) | -0.2 [-1.2, +0.5] | -0.4 [-1.8, +0.4] | 25.3 / 70.7 |
| d9_logit_hsmean32 | ok | 24.5 | 67.7 | -5.6 [-9.9, -0.7] [-11.4, -0.0] | -5.8 [-10.3, -0.9] [-11.9, -0.1] | 87.7 | -0.6 [-2.6, +3.9] | +2.8 [-7.4, +9.6] | +0.4 [-9.1, +6.7] | 61.2 (15.2) | -3.0 [-6.8, +1.4] | -3.2 [-7.0, +1.2] | 34.8 / 88.7 |
| d18_gru_task_seed0 | ok | 81.5 | 66.5 | -6.7 [-11.0, -2.5] [-10.1, -2.6] | -7.0 [-11.5, -2.5] [-10.1, -3.4] | 87.0 | -1.3 [-4.6, +2.8] | +3.8 [-4.1, +10.7] | +1.4 [-5.6, +7.7] | 64.4 (14.8) | +0.3 [-2.2, +4.7] | +0.1 [-2.7, +4.4] | 28.5 / 78.0 |
| d18_gru_task_seed1 | ok | 86.6 | 64.6 | -8.7 [-13.2, -4.2] [-12.0, -4.7] | -8.9 [-13.5, -4.2] [-12.5, -5.1] | 86.9 | -1.4 [-4.3, +1.5] | +6.2 [-4.1, +12.2] | +3.8 [-5.3, +8.7] | 63.1 (14.8) | -1.0 [-3.3, +2.3] | -1.2 [-3.9, +2.2] | 17.9 / 50.7 |
| d18_gru_task_seed2 | ok | 71.6 | 66.4 | -6.8 [-11.0, -2.5] [-11.3, -2.7] | -7.0 [-11.2, -2.8] [-11.5, -3.2] | 84.0 | -4.3 [-10.5, +1.7] | -9.5 [-13.0, +4.5] | -11.9 [-15.4, +0.9] | 58.2 (16.2) | -5.9 [-10.0, -2.0] | -6.1 [-10.4, -2.2] | 28.9 / 72.8 |
| d18_gru_scene_seed0 | ok | 90.9 | 62.2 | -11.1 [-16.1, -6.0] [-15.3, -4.8] | -11.3 [-16.5, -5.9] [-15.3, -5.6] | 86.3 | -2.0 [-4.8, +0.4] | +1.2 [-8.0, +6.8] | -1.2 [-10.1, +3.5] | 58.5 (15.1) | -5.6 [-9.1, -1.8] | -5.8 [-9.5, -1.8] | 31.2 / 78.2 |
| d18_gru_scene_seed1 | ok | 115.6 | 63.7 | -9.6 [-14.5, -4.8] [-12.7, -6.0] | -9.8 [-14.7, -5.0] [-13.0, -6.5] | 87.6 | -0.7 [-3.4, +2.2] | +1.1 [-5.1, +11.2] | -1.2 [-7.0, +7.7] | 63.4 (15.6) | -0.7 [-3.3, +3.3] | -0.9 [-3.8, +3.2] | 24.8 / 63.8 |
| d18_gru_scene_seed2 | ok | 76.1 | 68.6 | -4.7 [-9.0, -0.3] [-7.0, -1.8] | -4.9 [-9.6, -0.4] [-7.1, -2.2] | 86.8 | -1.6 [-3.8, +1.8] | -1.9 [-8.5, +7.5] | -4.3 [-11.4, +4.6] | 59.4 (14.2) | -4.7 [-8.3, -1.0] | -4.9 [-8.9, -1.2] | 29.7 / 86.4 |
| sanity_lookup | ok | 0.1 | 50.0 | -23.3 [-27.0, -19.2] [-29.3, -16.1] | -23.5 [-27.3, -19.5] [-29.7, -16.6] | 50.0 | -38.3 [-41.8, -26.8] | -24.4 [-27.8, -10.6] | -26.8 [-30.9, -13.0] | 37.9 (13.9) | -26.2 [-30.4, -19.8] | -26.4 [-30.7, -19.9] | 0.0 / 100.0 |
| sanity_d18_gru_task_shuffled | ok | 57.1 | 47.4 | -25.8 [-31.4, -19.9] [-34.2, -16.1] | -26.1 [-31.8, -19.9] [-34.2, -16.5] | 55.1 | -33.2 [-48.7, -14.6] | -17.7 [-25.2, -7.9] | -20.1 [-29.8, -9.1] | 47.1 (16.8) | -17.1 [-21.8, -11.9] | -17.3 [-22.1, -12.1] | 36.2 / 85.8 |

## 5. Per suite (same-task AUROC q = .25 / q = .50; Δ STAC q = .25)

**seen**

| variant | L10 q.25 / q.50 (Δ STAC) | spatial q.25 / q.50 (Δ STAC) | goal q.25 / q.50 (Δ STAC) | object q.25 / q.50 (Δ STAC) |
|---|---|---|---|---|
| stac_single | 67.5 / 83.2 (+0.0) | 64.2 / 85.3 (+0.0) | 79.7 / 88.7 (+0.0) | 81.6 / 95.7 (+0.0) |
| all_gbt | 68.1 / 80.4 (+0.6) | 63.4 / 82.7 (-0.8) | 78.8 / 87.3 (-0.8) | 83.6 / 96.5 (+2.0) |
| d19_rangenorm_cum | 70.7 / 83.1 (+3.2) | 62.5 / 82.2 (-1.7) | 82.3 / 85.9 (+2.6) | 74.7 / 90.8 (-6.9) |
| d19_rangenorm_ema | 70.4 / 82.0 (+2.9) | 62.9 / 81.4 (-1.3) | 81.3 / 86.2 (+1.6) | 76.0 / 89.5 (-5.6) |
| d19_pos_cum | 67.4 / 83.2 (-0.1) | 67.5 / 84.9 (+3.2) | 81.0 / 86.1 (+1.3) | 82.0 / 95.1 (+0.5) |
| d19_or_rank | 57.5 / 59.8 (-10.0) | 59.2 / 74.3 (-5.0) | 81.4 / 81.5 (+1.7) | 68.6 / 79.5 (-12.9) |
| d18_gru_task | 66.7 / 81.2 (-0.8) | 54.7 / 82.6 (-9.5) | 78.4 / 87.3 (-1.3) | 67.7 / 93.1 (-13.9) |
| d18_gru_task_ens | 68.3 / 82.3 (+0.8) | 53.2 / 79.2 (-11.0) | 79.9 / 88.0 (+0.2) | 71.4 / 90.8 (-10.2) |
| d18_gru_scene | 66.7 / 82.1 (-0.9) | 53.3 / 83.0 (-10.9) | 76.8 / 87.7 (-2.9) | 61.7 / 91.2 (-19.9) |
| d18_gru_scene_ens | 66.3 / 83.7 (-1.2) | 51.5 / 81.0 (-12.7) | 76.8 / 90.0 (-2.9) | 70.5 / 91.5 (-11.1) |
| d18_stack | 65.9 / 83.8 (-1.6) | 58.0 / 84.3 (-6.2) | 78.8 / 86.9 (-0.9) | 73.2 / 96.5 (-8.4) |
| d9_gbt_hsmean32 | 65.8 / 80.5 (-1.7) | 63.1 / 86.6 (-1.1) | 81.2 / 88.1 (+1.5) | 83.1 / 95.6 (+1.6) |
| d9_logit_hsmean32 | 67.3 / 81.5 (-0.2) | 60.7 / 80.4 (-3.5) | 79.2 / 89.2 (-0.5) | 63.4 / 89.3 (-18.2) |
| d18_gru_task_seed0 | 66.3 / 80.6 (-1.2) | 58.0 / 84.4 (-6.2) | 79.4 / 88.1 (-0.2) | 83.2 / 94.9 (+1.6) |
| d18_gru_task_seed1 | 67.4 / 81.1 (-0.1) | 53.6 / 81.7 (-10.6) | 77.6 / 85.4 (-2.1) | 63.5 / 88.4 (-18.0) |
| d18_gru_task_seed2 | 66.4 / 82.0 (-1.1) | 52.4 / 81.6 (-11.8) | 78.2 / 88.5 (-1.5) | 56.3 / 96.1 (-25.3) |
| d18_gru_scene_seed0 | 65.5 / 80.2 (-2.0) | 54.9 / 85.0 (-9.3) | 77.5 / 88.4 (-2.2) | 82.3 / 96.5 (+0.7) |
| d18_gru_scene_seed1 | 67.6 / 83.4 (+0.1) | 54.8 / 82.4 (-9.4) | 78.3 / 86.6 (-1.4) | 56.9 / 87.6 (-24.7) |
| d18_gru_scene_seed2 | 66.8 / 82.8 (-0.7) | 50.2 / 81.6 (-14.0) | 74.6 / 88.1 (-5.1) | 45.9 / 89.5 (-35.7) |
| sanity_lookup | 50.0 / 50.0 (-17.5) | 50.0 / 50.0 (-14.2) | 50.0 / 50.0 (-29.7) | 50.0 / 50.0 (-31.6) |
| sanity_d18_gru_task_shuffled | 35.1 / 25.0 (-32.4) | 54.4 / 29.9 (-9.8) | 36.4 / 25.0 (-43.3) | 35.9 / 28.5 (-45.7) |

**unseen**

| variant | L10 q.25 / q.50 (Δ STAC) | spatial q.25 / q.50 (Δ STAC) | goal q.25 / q.50 (Δ STAC) | object q.25 / q.50 (Δ STAC) |
|---|---|---|---|---|
| stac_single | 68.0 / 83.3 (+0.0) | 64.6 / 85.5 (+0.0) | 79.4 / 88.3 (+0.0) | 81.0 / 96.1 (+0.0) |
| all_gbt | 68.0 / 83.5 (-0.1) | 65.9 / 87.6 (+1.3) | 78.6 / 88.6 (-0.8) | 81.5 / 96.2 (+0.5) |
| d19_rangenorm_cum | 70.6 / 82.7 (+2.5) | 62.8 / 81.8 (-1.7) | 82.7 / 86.0 (+3.3) | 73.9 / 91.2 (-7.0) |
| d19_rangenorm_ema | 70.7 / 81.8 (+2.6) | 63.2 / 81.0 (-1.3) | 81.9 / 86.3 (+2.5) | 75.2 / 90.7 (-5.8) |
| d19_pos_cum | 67.2 / 83.5 (-0.8) | 67.4 / 84.2 (+2.8) | 80.8 / 85.8 (+1.4) | 82.4 / 95.5 (+1.4) |
| d19_or_rank | 55.9 / 60.9 (-12.2) | 57.7 / 73.1 (-6.9) | 80.6 / 81.2 (+1.2) | 67.8 / 81.7 (-13.1) |
| d18_gru_task | 66.6 / 81.1 (-1.5) | 53.6 / 84.1 (-10.9) | 77.7 / 88.4 (-1.8) | 65.5 / 90.3 (-15.4) |
| d18_gru_task_ens | 69.0 / 81.4 (+0.9) | 52.8 / 83.4 (-11.7) | 82.4 / 88.1 (+3.0) | 67.0 / 90.7 (-14.0) |
| d18_gru_scene | 66.5 / 82.2 (-1.5) | 55.8 / 82.6 (-8.8) | 76.4 / 87.9 (-3.0) | 60.5 / 94.8 (-20.5) |
| d18_gru_scene_ens | 66.9 / 84.7 (-1.2) | 54.8 / 83.1 (-9.8) | 78.4 / 88.7 (-1.0) | 63.2 / 95.7 (-17.8) |
| d18_stack | 67.3 / 83.5 (-0.8) | 64.0 / 84.2 (-0.6) | 78.3 / 89.0 (-1.1) | 81.8 / 96.5 (+0.8) |
| d9_gbt_hsmean32 | 67.9 / 82.8 (-0.1) | 67.5 / 84.7 (+2.9) | 78.9 / 87.9 (-0.5) | 83.6 / 96.1 (+2.7) |
| d9_logit_hsmean32 | 68.5 / 83.9 (+0.4) | 57.6 / 83.4 (-7.0) | 81.9 / 89.6 (+2.5) | 62.7 / 93.8 (-18.3) |
| d18_gru_task_seed0 | 66.7 / 82.6 (-1.3) | 56.6 / 85.1 (-8.0) | 77.2 / 88.6 (-2.2) | 65.5 / 91.5 (-15.4) |
| d18_gru_task_seed1 | 67.2 / 82.9 (-0.9) | 51.4 / 83.6 (-13.1) | 75.7 / 89.0 (-3.7) | 64.0 / 92.0 (-16.9) |
| d18_gru_task_seed2 | 65.9 / 77.7 (-2.2) | 52.8 / 83.6 (-11.7) | 80.1 / 87.5 (+0.7) | 67.1 / 87.3 (-13.9) |
| d18_gru_scene_seed0 | 67.0 / 81.4 (-1.0) | 57.0 / 82.0 (-7.6) | 72.5 / 87.8 (-6.9) | 52.2 / 93.9 (-28.8) |
| d18_gru_scene_seed1 | 65.9 / 84.3 (-2.2) | 52.5 / 83.4 (-12.1) | 76.4 / 89.2 (-3.0) | 59.9 / 93.4 (-21.1) |
| d18_gru_scene_seed2 | 66.6 / 81.0 (-1.4) | 57.8 / 82.3 (-6.7) | 80.3 / 86.6 (+0.9) | 69.4 / 97.0 (-11.5) |
| sanity_lookup | 50.0 / 50.0 (-18.0) | 50.0 / 50.0 (-14.6) | 50.0 / 50.0 (-29.4) | 50.0 / 50.0 (-31.0) |
| sanity_d18_gru_task_shuffled | 38.4 / 46.6 (-29.6) | 53.1 / 45.8 (-11.5) | 53.3 / 58.7 (-26.1) | 44.9 / 69.4 (-36.1) |

## 6. Matched pairs inside a scene (LIBERO-10 development replicates, exact-replicate set E, seen parts, q = .25)

| variant | within-scene AUROC [scenes] | Δ STAC [scenes] | Δ all_gbt [scenes] | within q.50 | between q.25 | all q.25 | within − between [scenes] |
|---|---|---|---|---|---|---|---|
| stac_single | 58.4 [52.7, 64.0] | +0.0 [+0.0, +0.0] | +0.1 [-4.1, +4.2] | 72.6 | 70.4 | 70.2 | -12.0 [-18.5, -5.6] |
| all_gbt | 58.3 [52.9, 63.4] | -0.1 [-4.2, +4.1] | +0.0 [+0.0, +0.0] | 71.1 | 71.2 | 70.9 | -12.9 [-19.6, -6.2] |
| d19_rangenorm_cum | 60.8 [55.8, 65.6] | +2.4 [-2.3, +7.3] | +2.5 [-2.2, +7.6] | 71.7 | 71.7 | 71.4 | -10.8 [-16.7, -5.1] |
| d19_rangenorm_ema | 60.5 [55.1, 65.4] | +2.0 [-2.9, +6.9] | +2.2 [-2.9, +7.3] | 68.2 | 71.3 | 71.1 | -10.8 [-17.1, -5.0] |
| d19_pos_cum | 59.5 [54.2, 64.7] | +1.1 [-2.7, +4.6] | +1.2 [-3.5, +6.3] | 71.1 | 70.0 | 69.7 | -10.4 [-16.9, -4.4] |
| d19_or_rank | 52.7 [47.8, 57.9] | -5.7 [-11.6, +0.6] | -5.6 [-11.1, +0.4] | 54.2 | 57.8 | 57.7 | -5.1 [-11.2, +1.1] |
| d18_gru_task | 57.8 [53.5, 62.1] | -0.6 [-6.3, +5.0] | -0.5 [-6.1, +4.9] | 70.9 | 69.4 | 69.1 | -11.5 [-16.9, -6.4] |
| d18_gru_task_ens | 58.2 [52.5, 63.4] | -0.2 [-6.4, +5.6] | -0.1 [-6.4, +6.5] | 71.3 | 70.1 | 69.8 | -11.9 [-18.3, -5.4] |
| d18_gru_scene | 56.4 [52.1, 60.4] | -2.0 [-7.8, +3.5] | -1.9 [-7.6, +3.7] | 72.1 | 69.0 | 68.8 | -12.7 [-17.8, -7.8] |
| d18_gru_scene_ens | 56.6 [50.9, 62.0] | -1.8 [-8.5, +4.9] | -1.7 [-8.3, +5.0] | 73.1 | 70.2 | 69.9 | -13.6 [-19.7, -7.6] |
| d18_stack | 58.4 [53.2, 63.7] | +0.0 [-4.1, +4.2] | +0.1 [-4.7, +5.2] | 72.2 | 70.6 | 70.3 | -12.1 [-18.4, -6.1] |
| d9_gbt_hsmean32 | 56.4 [50.8, 61.7] | -2.0 [-5.1, +0.9] | -1.9 [-5.8, +1.8] | 71.7 | 70.8 | 70.4 | -14.4 [-21.1, -7.5] |
| d9_logit_hsmean32 | 57.7 [52.3, 62.8] | -0.7 [-4.9, +3.5] | -0.6 [-5.0, +3.9] | 72.2 | 68.5 | 68.3 | -10.8 [-17.8, -4.0] |
| d18_gru_task_seed0 | 56.9 [51.4, 62.3] | -1.6 [-7.7, +4.4] | -1.4 [-7.7, +5.3] | 67.9 | 68.3 | 68.1 | -11.5 [-17.9, -4.9] |
| d18_gru_task_seed1 | 58.3 [52.6, 63.8] | -0.1 [-7.1, +6.9] | +0.0 [-7.0, +6.9] | 73.1 | 69.1 | 68.9 | -10.8 [-17.5, -4.2] |
| d18_gru_task_seed2 | 58.3 [52.8, 63.5] | -0.1 [-6.5, +6.5] | +0.0 [-6.3, +6.2] | 71.7 | 70.6 | 70.3 | -12.3 [-18.3, -6.3] |
| d18_gru_scene_seed0 | 54.1 [48.8, 59.1] | -4.3 [-10.4, +1.7] | -4.2 [-10.5, +2.1] | 69.9 | 66.9 | 66.6 | -12.8 [-19.5, -6.3] |
| d18_gru_scene_seed1 | 56.7 [51.2, 61.8] | -1.7 [-8.2, +5.1] | -1.6 [-8.1, +4.9] | 73.7 | 70.6 | 70.3 | -13.9 [-20.0, -8.4] |
| d18_gru_scene_seed2 | 58.3 [53.0, 63.3] | -0.1 [-6.7, +6.2] | +0.0 [-6.2, +6.4] | 72.6 | 69.6 | 69.4 | -11.3 [-17.8, -5.4] |
| sanity_lookup | 50.0 [50.0, 50.0] | -8.4 [-14.0, -2.7] | -8.3 [-13.4, -2.9] | 50.0 | 50.0 | 50.0 | +0.0 [+0.0, +0.0] |
| sanity_d18_gru_task_shuffled | 47.1 [41.9, 52.6] | -11.3 [-19.4, -3.0] | -11.2 [-18.9, -3.2] | 41.2 | 35.5 | 35.8 | +11.6 [+5.0, +18.2] |

(1760 episodes in E, 320 scenes, 830 within-scene pairs at q = .25.)

## 7. Fit details

- `d19_rangenorm_cum`: status ok, CPU 0.2 s, wall 0.2 s; fitted on label-stripped episodes: [True]; infos: `{"d19_rangenorm_cum": {"seen_0": {"vmin": [0.13792, 0.09826, 0.1947, 0.01005, 0.02431, 0.01839, 0.021]}, "seen_1": {"vmin": [0.13416, 0.08974, 0.18808, 0.00942, 0.02346, 0.01782, 0.021]}, "unseen_0": {"vmin": [0.11547, 0.07812, 0.16481, 0.00748, 0.01869, 0.0169, 0.02051]}, "unseen_1": {"vmin": [0.16647, 0.12871, 0.23631, 0.01451, 0.0378, 0.01956, 0.021]}}}`
- `d19_rangenorm_ema`: status ok, CPU 0.2 s, wall 0.2 s; fitted on label-stripped episodes: [True]; infos: `{"d19_rangenorm_ema": {"seen_0": {"vmin": [0.13792, 0.09826, 0.1947, 0.01005, 0.02431, 0.01839, 0.021]}, "seen_1": {"vmin": [0.13416, 0.08974, 0.18808, 0.00942, 0.02346, 0.01782, 0.021]}, "unseen_0": {"vmin": [0.11547, 0.07812, 0.16481, 0.00748, 0.01869, 0.0169, 0.02051]}, "unseen_1": {"vmin": [0.16647, 0.12871, 0.23631, 0.01451, 0.0378, 0.01956, 0.021]}}}`
- `d19_pos_cum`: status ok, CPU 0.1 s, wall 0.1 s; fitted on label-stripped episodes: [True]; infos: `{"d19_pos_cum": {"seen_0": null, "seen_1": null, "unseen_0": null, "unseen_1": null}}`
- `d19_or_rank`: status ok, CPU 1.3 s, wall 1.3 s; fitted on label-stripped episodes: [True]; infos: `{"d19_or_rank": {"seen_0": {"vmin": [0.13792, 0.09826, 0.1947, 0.01005, 0.02431, 0.01839, 0.021], "kmax": 50, "n_ref_last": 115}, "seen_1": {"vmin": [0.13416, 0.08974, 0.18808, 0.00942, 0.02346, 0.01782, 0.021], "kmax": 50, "n_ref_last": 113}, "unseen_0": {"vmin": [0.11547, 0.07812, 0.16481, 0.00748, 0.01869, 0.0169, 0.02051], "kmax": 50, "n_ref_last": 126}, "unseen_1": {"vmin": [0.16647, 0.12871, 0.23631, 0.01451, 0.0378, 0.01956, 0.021], "kmax": 50, "n_ref_last": 102}}}`
- `d18_gru_task`: status ok, CPU 239.8 s, wall 242.3 s; fitted on label-stripped episodes: [False, False, False]; infos: `{"d18_gru_task_seed0": {"seen_0": {"seeds": {"0": {"best_epochs": 1, "holdout_auc_best": 64.023, "holdout_auc_ep1": 64.023, "holdout_auc_last": 58.357, "z": [0.027877865253617254, 0.325248566751189]}}, "mixed_scenes_train": 0, "mixed_scenes_all": 0, "n_fit": 1280, "shuffled": false}, "seen_1": {"seeds": {"0": {"best_epochs": 2, "holdout_auc_best": 69.242, "holdout_auc_ep1": 64.785, "holdout_auc_last": 65.527, "z": [-0.15646367354809415, 0.6844390843824707]}}, "mixed_scenes_train": 0, "mixed_scenes_all": 0, "n_fit": 1280, "shuffled": false}, "unseen_0": {"seeds": {"0": {"best_epochs": 5, "holdout_auc_best": 65.143, "holdout_auc_ep1": 58.643, "holdout_auc_last": 57.643, "z": [-0.18169727923246712, 0.674609097355664]}}, "mixed_scenes_train": 0, "mixed_scenes_all": 0, "n_fit": 1280, "shuffled": false}, "unseen_1": {"seeds": {"0": {"best_epochs": 56, "holdout_auc_best": 75.181, "holdout_auc_e`
- `d18_gru_scene`: status ok, CPU 282.7 s, wall 285.9 s; fitted on label-stripped episodes: [False, False, False]; infos: `{"d18_gru_scene_seed0": {"seen_0": {"seeds": {"0": {"best_epochs": 2, "holdout_auc_best": 61.898, "holdout_auc_ep1": 60.057, "holdout_auc_last": 60.765, "z": [-0.009916217883407597, 0.5785992075595245]}}, "mixed_scenes_train": 36, "mixed_scenes_all": 59, "n_fit": 1920, "shuffled": false}, "seen_1": {"seeds": {"0": {"best_epochs": 1, "holdout_auc_best": 69.837, "holdout_auc_ep1": 69.837, "holdout_auc_last": 64.636, "z": [-0.11045983139328003, 0.4002225012378441]}}, "mixed_scenes_train": 44, "mixed_scenes_all": 73, "n_fit": 1920, "shuffled": false}, "unseen_0": {"seeds": {"0": {"best_epochs": 3, "holdout_auc_best": 65.571, "holdout_auc_ep1": 54.714, "holdout_auc_last": 58.286, "z": [-0.11864087502983137, 0.46566811537757014]}}, "mixed_scenes_train": 51, "mixed_scenes_all": 81, "n_fit": 1920, "shuffled": false}, "unseen_1": {"seeds": {"0": {"best_epochs": 3, "holdout_auc_best": 71.975, "hol`
- `d18_stack`: status ok, CPU 396.0 s, wall 397.3 s; fitted on label-stripped episodes: [False]; infos: `{"d18_stack": {"seen_0": {"w": [3.9126, 0.2431], "w0": [3.9281, 0.0], "lam": 100.0, "lam_auc": {"0.0": 64.94, "10.0": 68.71, "100.0": 71.72, "1000.0": 70.84, "10000.0": 70.78}, "members": [null, {"seeds": {"0": {"best_epochs": 1, "holdout_auc_best": 64.023, "holdout_auc_ep1": 64.023, "holdout_auc_last": 58.357, "z": [0.027877865253617254, 0.325248566751189]}, "1": {"best_epochs": 23, "holdout_auc_best": 58.074, "holdout_auc_ep1": 57.082, "holdout_auc_last": 56.799, "z": [-0.3683960362075291, 1.263449417489731]}, "2": {"best_epochs": 2, "holdout_auc_best": 60.623, "holdout_auc_ep1": 54.391, "holdout_auc_last": 56.799, "z": [-0.05416364340525202, 0.6130274627177332]}}, "mixed_scenes_train": 0, "mixed_scenes_all": 0, "n_fit": 1280, "shuffled": false}]}, "seen_1": {"w": [1.3127, 1.7212], "w0": [3.8419, 0.0], "lam": 0.0, "lam_auc": {"0.0": 68.19, "10.0": 65.69, "100.0": 68.07, "1000.0": 67.63`
- `d9_gbt_hsmean32`: status ok, CPU 498.7 s, wall 499.3 s; fitted on label-stripped episodes: [False]; infos: `{"d9_gbt_hsmean32": {"seen_0": {"n_trees": 0, "holdout_auc_0": 68.55524079320114, "holdout_auc_best": 68.55524079320114, "rm_evr": 0.7223}, "seen_1": {"n_trees": 80, "holdout_auc_0": 58.54383358098068, "holdout_auc_best": 69.46508172362556, "rm_evr": 0.7222}, "unseen_0": {"n_trees": 150, "holdout_auc_0": 66.14285714285714, "holdout_auc_best": 70.57142857142857, "rm_evr": 0.7658}, "unseen_1": {"n_trees": 0, "holdout_auc_0": 85.31540847983455, "holdout_auc_best": 85.31540847983455, "rm_evr": 0.7614}}}`
- `d9_logit_hsmean32`: status ok, CPU 24.5 s, wall 25.2 s; fitted on label-stripped episodes: [False]; infos: `{"d9_logit_hsmean32": {"seen_0": {"rm_evr": 0.7223, "coef_stac": [1.608, 0.268, -0.039, 0.684]}, "seen_1": {"rm_evr": 0.7222, "coef_stac": [1.538, 0.339, 0.006, 0.641]}, "unseen_0": {"rm_evr": 0.7658, "coef_stac": [1.583, 0.277, -0.196, 0.666]}, "unseen_1": {"rm_evr": 0.7614, "coef_stac": [1.208, 0.262, 0.197, 0.53]}}}`
- `sanity_d18_gru_task_shuffled`: status ok, CPU 57.1 s, wall 58.0 s; fitted on label-stripped episodes: [False]; infos: `{"sanity_d18_gru_task_shuffled": {"seen_0": {"seeds": {"0": {"best_epochs": 7, "holdout_auc_best": 57.773, "holdout_auc_ep1": 54.756, "holdout_auc_last": 57.077, "z": [0.06678965950530091, 0.4101618419966211]}}, "mixed_scenes_train": 0, "mixed_scenes_all": 0, "n_fit": 1280, "shuffled": true}, "seen_1": {"seeds": {"0": {"best_epochs": 3, "holdout_auc_best": 46.076, "holdout_auc_ep1": 45.674, "holdout_auc_last": 41.65, "z": [-0.04004297760859981, 0.5402072530559628]}}, "mixed_scenes_train": 0, "mixed_scenes_all": 0, "n_fit": 1280, "shuffled": true}, "unseen_0": {"seeds": {"0": {"best_epochs": 3, "holdout_auc_best": 54.58, "holdout_auc_ep1": 52.705, "holdout_auc_last": 49.116, "z": [-0.10291478848467783, 0.3103447875451394]}}, "mixed_scenes_train": 0, "mixed_scenes_all": 0, "n_fit": 1280, "shuffled": true}, "unseen_1": {"seeds": {"0": {"best_epochs": 2, "holdout_auc_best": 53.941, "holdout_`

## 8. Q54 as numbers (seen four-suite mean; mechanical reading)

| part | row | quantity | value [tasks] | registered range | inside / outside |
|---|---|---|---|---|---|
| (a) | stac_single | same-task q.25 level on these scenes (Q54 says 73.2) | 73.25 | – | – |
| (a) | d19_rangenorm_cum | Δ STAC q.25 | -0.69 [-3.10, +1.64] | −2 ≤ Δ ≤ +2 and not (Δ > 0 with lower end > 0) | inside |
| (a) | d19_rangenorm_ema | Δ STAC q.25 | -0.60 [-2.93, +1.59] | −2 ≤ Δ ≤ +2 and not (Δ > 0 with lower end > 0) | inside |
| (a) | d19_pos_cum | Δ STAC q.25 | +1.22 [-0.89, +3.10] | −2 ≤ Δ ≤ +2 and not (Δ > 0 with lower end > 0) | inside |
| (a) | d19_or_rank | Δ STAC q.25 | -6.58 [-10.32, -2.89] | −2 ≤ Δ ≤ +2 and not (Δ > 0 with lower end > 0) | outside |
| (b) | d18_gru_task | Δ STAC q.25 | -6.39 [-8.61, -3.84] | −3 ≤ Δ ≤ +2, interval includes 0 | outside |
| (b) | d18_gru_scene | Δ STAC q.25 | -8.63 [-11.18, -5.74] | −3 ≤ Δ ≤ +2, interval includes 0 | outside |
| (b) (not the registered row) | d18_gru_task_ens | Δ STAC q.25 | -5.07 [-7.77, -1.99] | −3 ≤ Δ ≤ +2, interval includes 0 | outside |
| (b) (not the registered row) | d18_gru_scene_ens | Δ STAC q.25 | -6.97 [-11.89, -3.36] | −3 ≤ Δ ≤ +2, interval includes 0 | outside |
| (b) (not the registered row) | d18_stack | Δ STAC q.25 | -4.29 [-7.09, -1.23] | −3 ≤ Δ ≤ +2, interval includes 0 | outside |
| (c) | d9_gbt_hsmean32 | Δ all_gbt same-task q.25 | -0.17 [-2.10, +3.43] | |Δ| < 1.5 | inside |
| (c) | d9_gbt_hsmean32 | frontier Δ vs gate+timer+all_gbt alarm, 3–12 % | -1.17 [-3.13, +0.01] | |Δ| < 2 | inside |
| (d) | d19_rangenorm_cum | frontier Δ vs gate+timer+all_gbt alarm, 3–12 % | -12.10 [-15.33, -8.34] | not (Δ ≥ +2 with lower end > 0) | inside |
| (d) | d19_rangenorm_ema | frontier Δ vs gate+timer+all_gbt alarm, 3–12 % | -11.86 [-15.13, -7.58] | not (Δ ≥ +2 with lower end > 0) | inside |
| (d) | d19_pos_cum | frontier Δ vs gate+timer+all_gbt alarm, 3–12 % | -5.36 [-8.68, -3.33] | not (Δ ≥ +2 with lower end > 0) | inside |
| (d) | d19_or_rank | frontier Δ vs gate+timer+all_gbt alarm, 3–12 % | -19.99 [-25.00, -14.60] | not (Δ ≥ +2 with lower end > 0) | inside |
| (d) | d18_gru_task | frontier Δ vs gate+timer+all_gbt alarm, 3–12 % | -4.72 [-7.22, -1.98] | not (Δ ≥ +2 with lower end > 0) | inside |
| (d) | d18_gru_scene | frontier Δ vs gate+timer+all_gbt alarm, 3–12 % | -4.09 [-6.67, -1.75] | not (Δ ≥ +2 with lower end > 0) | inside |
| (d) | d18_stack | frontier Δ vs gate+timer+all_gbt alarm, 3–12 % | -2.31 [-4.24, -0.57] | not (Δ ≥ +2 with lower end > 0) | inside |
| (d) | d9_gbt_hsmean32 | frontier Δ vs gate+timer+all_gbt alarm, 3–12 % | -1.17 [-3.13, +0.01] | not (Δ ≥ +2 with lower end > 0) | inside |
| (d) | d9_logit_hsmean32 | frontier Δ vs gate+timer+all_gbt alarm, 3–12 % | -1.43 [-4.46, +0.43] | not (Δ ≥ +2 with lower end > 0) | inside |
| (d) | d18_gru_task_ens | frontier Δ vs gate+timer+all_gbt alarm, 3–12 % | -2.68 [-4.79, +0.06] | not (Δ ≥ +2 with lower end > 0) | inside |
| (d) | d18_gru_scene_ens | frontier Δ vs gate+timer+all_gbt alarm, 3–12 % | -2.61 [-5.06, +0.14] | not (Δ ≥ +2 with lower end > 0) | inside |
| (e) | all nine fitted variants | number meeting the DR-E1 (4) test (seed-mean rows for the GRUs) | 2 (d18_stack, d9_gbt_hsmean32); DR-E2 would promote min(2, n) = 2 | at most one promoted | outside |

Summary of parts (mechanical): (a) inside for 3 of 4; (b) inside for 0 of 2 registered rows; (c) inside; (d) inside for 9 of 9; (e) outside.

**DR-E1 (4), quoted:** "promotion of a DEPLOYABLE variant (no simulator state, no outcome of other rollouts) to the full evaluation: the task-level interval of its difference to STAC-Single excludes zero on the seen or unseen four-suite mean of the same-task AUROC at q = .25, or of the decision value at the 10 % budget at matched loss (realised loss not above the reference's by more than 0.5 point); at most two per batch". All nine variants are deployable (no simulator state; d19_or_rank uses scores, not outcomes, of the fit-part episodes). Intervals used: same-task = independent draws per suite; decision value = the harness's per-suite task draws.

| row | criteria met (task-level interval of Δ STAC with lower end > 0) |
|---|---|
| d19_rangenorm_cum | none |
| d19_rangenorm_ema | none |
| d19_pos_cum | none |
| d19_or_rank | none |
| d18_gru_task | none |
| d18_gru_scene | none |
| d18_stack | seen dec10 +0.86 [+0.21, +1.87] (lost10 9.31 vs 9.36); unseen dec10 +0.40 [+0.16, +0.81] (lost10 16.78 vs 17.36) |
| d9_gbt_hsmean32 | seen dec10 +1.25 [+0.23, +1.95] (lost10 9.76 vs 9.36) |
| d9_logit_hsmean32 | none |
| d18_gru_task_ens | none |
| d18_gru_scene_ens | none |

Nothing is promoted by this report.

## 9. Sanity checks

- Lookup table (task failure rate of the fit part): same-task AUROC = 50.0 in every suite / protocol / window: True.
- `d18_gru_task` with permuted fit-part labels (seed 0), seen: same-task q.25 40.46 [36.14, 46.68] [tasks], q.50 27.09 [23.57, 35.02]; per suite q.25 L10 35.1, spatial 54.4, goal 36.4, object 35.9.
- `d18_gru_task` with permuted fit-part labels (seed 0), unseen: same-task q.25 47.41 [42.62, 53.36] [tasks], q.50 55.14 [39.16, 68.45]; per suite q.25 L10 38.4, spatial 53.1, goal 53.3, object 44.9.
  - **The shuffled-label fit is NOT at chance on the seen protocol: it is below 50 with a task interval excluding 50.** Diagnostic (not a variant; `scratch/r9/diag_shuffled_nointra.py`): the same shuffled fit with the intra-trajectory term switched off gives seen q.25 39.61 / q.50 27.02, unseen 50.43 / 57.64, so L_intra is not the cause. Probable mechanism (not proven): with random roles the hinge on WHOLE-TRAJECTORY maxima is active mostly when a high-maximum episode plays 'success', so it pushes down episodes whose maxima are high; failing episodes run to the step limit (longer trajectories, higher maxima), so the score learns to be low in failure-like states. The same length coupling may act on the real-label GRU rows (choice 'max over the whole trajectory', fixed before the fit).
- D19 uses no label: fitted on label-stripped fit episodes in the screen (no KeyError); refitted with permuted labels: max |score difference| d19_rangenorm_cum 0, d19_rangenorm_ema 0, d19_pos_cum 0, d19_or_rank 0
- D19 uses no test episode: chunk statistics exist only for the 3840 development uids (read after the guard; lock-denied 0; TCE recomputed from the raw chunks equals the store's: max |diff| 0.0); every D19 fit sees only fit-part episodes of the protocol; every screening job asserted lock-denied = 0 (panel: 0).
- Variant count: 9 fitted (four D19, three D18, two D9) + `d18_gbt_pairrank` skipped = 10 listed (limit 10); per-seed rows, ensemble rows and the two sanity rows are not variants.

