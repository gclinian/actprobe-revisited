# Experiment H, unseen-task protocol (U)

Script `scripts/opv_extra.py --part unseen`. Folds `unseen_*` of results/audit_CV: every task is a test task exactly once and never appears in that fold's train or val split. No task history -> no gate, no per-task timer. `<det>_global`: tau = fcp_tau(whole-episode max of the fold's VAL successes, from OTHER tasks, alpha); `timer_pooled`: one threshold for all tasks = (1-alpha) quantile ('higher') of the train+val success lengths of the other tasks, abort at call Q+1. Test numbers in %, summed over the folds; probes mean ± sd over 3 seeds. Val-selected points: leave-one-out for calibration successes, as v2. `never` = 0 / 0.

## Counts and task lengths

| setting | folds | test episodes (unique) | failures | tasks | val successes per fold | median success length per task (min / median / max) | pooled 90 % success length | median failure length |
|---|---|---|---|---|---|---|---|---|
| pi0_libero | 5 | 500 (500) | 134 | 10 | 97, 85, 87, 92, 91 | 36 / 50 / 82 | 60 | 104 |
| openvla_libero | 5 | 500 (500) | 212 | 10 | 77, 66, 73, 69, 75 | 186 / 271 / 431 | 402 | 520 |
| groot_robocasa | 6 | 4390 (4390) | 1592 | 22 | 667, 672, 739, 719, 708, 750 | 16 / 34 / 85 | 57 | 90 |
| pi05_robocasa | 6 | 1197 (1197) | 214 | 24 | 261, 255, 254, 263, 254, 248 | 6 / 12 / 37 | 21 | 25 |
| pi05_robocasa_multistage | 5 | 250 (250) | 128 | 5 | 30, 35, 27, 27, 33 | 26 / 34 / 57 | 60 | 71 |

## Calibration transfer: nominal alpha vs realised TEST successes lost (%) (val LOO loss in parentheses)

| setting | rule | a=0.05 | a=0.1 | a=0.15 | a=0.2 |
|---|---|---|---|---|---|
| pi0_libero | full_global | 6.5 ± 4.4 (4.3) | 11.7 ± 2.5 (9.4) | 14.7 ± 1.9 (14.3) | 21.6 ± 5.5 (19.5) |
| pi0_libero | feat_only_global | 4.2 ± 0.8 (4.4) | 13.4 ± 1.4 (9.4) | 17.8 ± 1.4 (14.1) | 21.5 ± 1.3 (19.5) |
| pi0_libero | stac_cumsum_global | 4.1 (4.4) | 7.7 (9.5) | 13.7 (14.2) | 18.3 (19.7) |
| pi0_libero | timer_pooled | 4.6 (4.4) | 9.6 (9.5) | 14.8 (14.4) | 20.2 (19.9) |
| openvla_libero | full_global | 5.2 ± 0.3 (4.1) | 13.4 ± 2.2 (9.0) | 18.9 ± 4.6 (13.9) | 23.5 ± 3.0 (19.4) |
| openvla_libero | feat_only_global | 3.6 ± 1.2 (3.9) | 10.9 ± 1.1 (9.0) | 15.2 ± 1.7 (13.9) | 20.1 ± 1.6 (19.4) |
| openvla_libero | stac_cumsum_global | 4.5 (4.2) | 9.0 (9.2) | 16.7 (13.9) | 18.4 (19.4) |
| openvla_libero | timer_pooled | 6.6 (5.8) | 10.8 (10.6) | 15.3 (15.0) | 20.8 (18.9) |
| groot_robocasa | full_global | 9.7 ± 2.8 (4.9) | 18.7 ± 3.2 (9.9) | 28.0 ± 6.2 (14.9) | 38.1 ± 8.0 (19.9) |
| groot_robocasa | feat_only_global | 6.4 ± 0.5 (4.9) | 12.0 ± 0.5 (9.9) | 18.4 ± 0.6 (14.9) | 24.5 ± 0.6 (19.9) |
| groot_robocasa | stac_cumsum_global | 4.6 (4.9) | 10.0 (9.9) | 14.6 (14.9) | 19.9 (19.9) |
| groot_robocasa | timer_pooled | 4.7 (5.0) | 9.3 (9.7) | 15.8 (14.4) | 21.3 (19.2) |
| pi05_robocasa | full_global | 7.3 ± 0.8 (4.8) | 14.9 ± 1.4 (9.8) | 21.0 ± 1.9 (14.8) | 26.6 ± 2.8 (19.7) |
| pi05_robocasa | feat_only_global | 6.5 ± 1.3 (4.8) | 13.2 ± 1.4 (9.8) | 17.8 ± 1.1 (14.9) | 21.9 ± 1.1 (19.7) |
| pi05_robocasa | stac_cumsum_global | 4.4 (4.8) | 9.0 (9.8) | 13.3 (14.9) | 18.5 (19.7) |
| pi05_robocasa | timer_pooled | 6.3 (4.2) | 11.6 (9.1) | 14.4 (13.5) | 18.4 (18.4) |
| pi05_robocasa_multistage | full_global | 3.6 ± 2.4 (3.3) | 6.8 ± 1.7 (8.6) | 13.9 ± 7.0 (13.4) | 20.8 ± 8.4 (18.6) |
| pi05_robocasa_multistage | feat_only_global | 3.0 ± 2.9 (3.3) | 6.8 ± 1.9 (8.3) | 9.6 ± 1.7 (13.8) | 13.9 ± 1.4 (18.4) |
| pi05_robocasa_multistage | stac_cumsum_global | 3.3 (3.3) | 7.4 (8.6) | 13.9 (13.2) | 18.9 (17.8) |
| pi05_robocasa_multistage | timer_pooled | 14.8 (5.3) | 23.0 (11.8) | 23.0 (17.1) | 24.6 (22.4) |

## Test failure time saved (%) at nominal alpha

| setting | rule | a=0.05 | a=0.1 | a=0.15 | a=0.2 |
|---|---|---|---|---|---|
| pi0_libero | full_global | 31.8 ± 4.7 | 47.0 ± 6.7 | 55.2 ± 10.8 | 60.0 ± 12.2 |
| pi0_libero | feat_only_global | 36.4 ± 1.1 | 50.2 ± 1.6 | 56.8 ± 0.8 | 59.3 ± 1.1 |
| pi0_libero | stac_cumsum_global | 25.4 | 32.6 | 38.0 | 42.1 |
| pi0_libero | timer_pooled | 27.0 | 36.2 | 38.5 | 39.9 |
| openvla_libero | full_global | 17.1 ± 1.3 | 35.5 ± 2.6 | 42.9 ± 3.6 | 47.6 ± 3.3 |
| openvla_libero | feat_only_global | 17.0 ± 5.7 | 38.3 ± 2.3 | 45.1 ± 3.8 | 49.1 ± 3.9 |
| openvla_libero | stac_cumsum_global | 10.1 | 17.3 | 25.6 | 28.0 |
| openvla_libero | timer_pooled | 11.0 | 23.6 | 29.5 | 34.7 |
| groot_robocasa | full_global | 40.7 ± 1.6 | 53.8 ± 1.8 | 61.3 ± 1.1 | 67.7 ± 1.6 |
| groot_robocasa | feat_only_global | 37.9 ± 1.5 | 48.6 ± 1.1 | 55.0 ± 0.8 | 59.9 ± 1.0 |
| groot_robocasa | stac_cumsum_global | 29.0 | 39.3 | 45.9 | 51.3 |
| groot_robocasa | timer_pooled | 16.5 | 34.9 | 41.4 | 45.4 |
| pi05_robocasa | full_global | 31.5 ± 1.1 | 40.7 ± 1.9 | 45.6 ± 1.2 | 50.6 ± 1.4 |
| pi05_robocasa | feat_only_global | 34.6 ± 0.6 | 42.5 ± 1.6 | 47.2 ± 1.2 | 50.9 ± 1.0 |
| pi05_robocasa | stac_cumsum_global | 35.5 | 43.0 | 46.4 | 49.7 |
| pi05_robocasa | timer_pooled | 6.4 | 20.4 | 25.7 | 30.3 |
| pi05_robocasa_multistage | full_global | 17.2 ± 3.6 | 23.8 ± 3.7 | 29.9 ± 6.2 | 36.4 ± 8.4 |
| pi05_robocasa_multistage | feat_only_global | 16.3 ± 3.6 | 24.1 ± 2.9 | 30.1 ± 1.5 | 38.8 ± 3.9 |
| pi05_robocasa_multistage | stac_cumsum_global | 18.3 | 35.6 | 43.9 | 51.4 |
| pi05_robocasa_multistage | timer_pooled | 21.8 | 26.1 | 29.2 | 32.6 |

## Test failures caught (%) at nominal alpha

| setting | rule | a=0.05 | a=0.1 | a=0.15 | a=0.2 |
|---|---|---|---|---|---|
| pi0_libero | full_global | 75.9 ± 2.3 | 82.3 ± 4.1 | 83.3 ± 3.7 | 86.3 ± 3.4 |
| pi0_libero | feat_only_global | 68.2 ± 2.6 | 77.4 ± 3.7 | 81.6 ± 2.6 | 82.8 ± 2.2 |
| pi0_libero | stac_cumsum_global | 58.2 | 64.9 | 67.2 | 70.9 |
| pi0_libero | timer_pooled | 78.4 | 80.6 | 81.3 | 81.3 |
| openvla_libero | full_global | 84.9 ± 0.9 | 93.9 ± 1.4 | 95.9 ± 1.4 | 97.2 ± 1.2 |
| openvla_libero | feat_only_global | 50.5 ± 15.1 | 85.7 ± 6.4 | 89.0 ± 6.1 | 90.1 ± 5.3 |
| openvla_libero | stac_cumsum_global | 35.8 | 49.1 | 62.7 | 64.2 |
| openvla_libero | timer_pooled | 100.0 | 100.0 | 100.0 | 100.0 |
| groot_robocasa | full_global | 94.6 ± 1.7 | 97.9 ± 0.9 | 98.5 ± 0.4 | 98.8 ± 0.2 |
| groot_robocasa | feat_only_global | 90.0 ± 1.6 | 95.2 ± 0.5 | 96.5 ± 0.6 | 97.2 ± 0.7 |
| groot_robocasa | stac_cumsum_global | 73.8 | 85.2 | 91.2 | 94.5 |
| groot_robocasa | timer_pooled | 100.0 | 100.0 | 100.0 | 100.0 |
| pi05_robocasa | full_global | 67.9 ± 3.6 | 79.9 ± 2.0 | 82.9 ± 1.8 | 84.9 ± 1.6 |
| pi05_robocasa | feat_only_global | 71.3 ± 1.6 | 77.9 ± 1.5 | 81.0 ± 2.3 | 83.6 ± 1.9 |
| pi05_robocasa | stac_cumsum_global | 71.5 | 79.4 | 81.8 | 84.1 |
| pi05_robocasa | timer_pooled | 18.7 | 62.6 | 71.5 | 79.9 |
| pi05_robocasa_multistage | full_global | 33.3 ± 3.7 | 47.1 ± 8.4 | 60.2 ± 13.0 | 75.0 ± 18.3 |
| pi05_robocasa_multistage | feat_only_global | 33.3 ± 4.0 | 48.4 ± 7.2 | 59.4 ± 3.9 | 71.9 ± 4.3 |
| pi05_robocasa_multistage | stac_cumsum_global | 36.7 | 71.9 | 82.0 | 89.1 |
| pi05_robocasa_multistage | timer_pooled | 68.0 | 70.3 | 76.6 | 86.7 |

## Val-selected operating points: test failure time saved % (realised test successes lost %)

### Budget 5%

| rule | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| full_global | 31.8 ± 4.7 (6.5 ± 4.4) | 17.1 ± 1.3 (5.2 ± 0.3) | 40.7 ± 1.6 (9.7 ± 2.8) | 31.5 ± 1.1 (7.3 ± 0.8) | 17.2 ± 3.6 (3.6 ± 2.4) |
| feat_only_global | 36.4 ± 1.1 (4.2 ± 0.8) | 17.0 ± 5.7 (3.6 ± 1.2) | 37.9 ± 1.5 (6.4 ± 0.5) | 34.6 ± 0.6 (6.5 ± 1.3) | 16.3 ± 3.6 (3.0 ± 2.9) |
| stac_cumsum_global | 25.4 (4.1) | 10.1 (4.5) | 29.0 (4.6) | 35.5 (4.4) | 18.3 (3.3) |
| timer_pooled | 27.0 (4.6) | 3.9 (1.7) | 6.2 (3.5) | 6.4 (6.3) | 13.3 (3.3) |

Realised test loss minus budget (percentage points; mean over seeds):

| rule | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| full_global | +1.5 (seeds -0.1, -2.0, +6.5) | +0.2 (seeds -0.1, +0.6, +0.2) | +4.7 (seeds +3.3, +7.9, +2.9) | +2.3 (seeds +2.4, +3.0, +1.5) | -1.4 (seeds -4.2, -0.1, -0.1) |
| feat_only_global | -0.8 (seeds -0.1, -1.7, -0.6) | -1.4 (seeds -2.6, -0.1, -1.5) | +1.4 (seeds +1.1, +1.9, +1.0) | +1.5 (seeds +2.9, +0.4, +1.1) | -2.0 (seeds -1.7, +0.7, -5.0) |
| stac_cumsum_global | -0.9 | -0.5 | -0.4 | -0.6 | -1.7 |
| timer_pooled | -0.4 | -3.3 | -1.5 | +1.3 | -1.7 |

### Budget 10%

| rule | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| full_global | 47.0 ± 6.7 (11.7 ± 2.5) | 35.5 ± 2.6 (13.4 ± 2.2) | 53.8 ± 1.8 (18.7 ± 3.2) | 40.7 ± 1.9 (14.9 ± 1.4) | 23.8 ± 3.7 (6.8 ± 1.7) |
| feat_only_global | 50.2 ± 1.6 (13.4 ± 1.4) | 38.3 ± 2.3 (10.9 ± 1.1) | 48.6 ± 1.1 (12.0 ± 0.5) | 42.5 ± 1.6 (13.2 ± 1.4) | 24.1 ± 2.9 (6.8 ± 1.9) |
| stac_cumsum_global | 32.6 (7.7) | 17.3 (9.0) | 39.3 (10.0) | 43.0 (9.0) | 35.6 (7.4) |
| timer_pooled | 36.2 (9.6) | 11.0 (6.6) | 34.9 (9.3) | 20.4 (11.6) | 21.8 (14.8) |

Realised test loss minus budget (percentage points; mean over seeds):

| rule | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| full_global | +1.7 (seeds -1.3, +3.1, +3.1) | +3.4 (seeds +1.8, +2.5, +6.0) | +8.7 (seeds +5.5, +11.9, +8.8) | +4.9 (seeds +5.4, +6.0, +3.2) | -3.2 (seeds -5.1, -2.6, -1.8) |
| feat_only_global | +3.4 (seeds +1.7, +3.9, +4.5) | +0.9 (seeds +0.1, +2.2, +0.4) | +2.0 (seeds +1.6, +2.6, +1.8) | +3.2 (seeds +3.7, +1.6, +4.1) | -3.2 (seeds -4.3, -1.0, -4.3) |
| stac_cumsum_global | -2.3 | -1.0 | +0.0 | -1.0 | -2.6 |
| timer_pooled | -0.4 | -3.4 | -0.7 | +1.6 | +4.8 |

## Paired bootstrap

Δ = rule 1 minus rule 2 in percentage points; selected parameters held fixed; 2,000 paired resamples of the pooled test episodes; `strat` = resampled within outcome, `task` = task-cluster; `mean` = mean over seeds of per-seed statistics on common resamples, `s0` = seed 0. The two rules are NOT at the same realised loss: read Δ saved together with Δ lost.

### Budget 5%

| setting | pair | Δ saved | strat (mean) | task (mean) | strat (s0) | task (s0) | Δ lost | strat (mean) | task (mean) |
|---|---|---|---|---|---|---|---|---|---|
| pi0_libero | feat_only_global - full_global | +4.7 | [+1.9, +7.5] | [-4.2, +10.1] | [+5.5, +14.2] | [-4.6, +16.4] | -2.3 | [-3.7, -0.9] | [-8.6, +1.6] |
| pi0_libero | feat_only_global - stac_cumsum_global | +11.0 | [+7.9, +14.1] | [-1.4, +17.3] | [+8.0, +16.4] | [-5.0, +21.5] | +0.1 | [-1.7, +1.9] | [-3.8, +3.5] |
| openvla_libero | feat_only_global - full_global | -0.1 | [-2.4, +2.5] | [-6.6, +7.0] | [-2.5, +3.4] | [-6.8, +7.7] | -1.6 | [-3.2, -0.2] | [-4.7, +0.7] |
| openvla_libero | feat_only_global - stac_cumsum_global | +6.9 | [+4.5, +9.2] | [+2.6, +10.4] | [+2.9, +8.6] | [+0.2, +11.3] | -0.9 | [-3.7, +1.7] | [-4.6, +2.4] |
| groot_robocasa | feat_only_global - full_global | -2.8 | [-3.5, -2.1] | [-7.1, +1.8] | [-3.5, -1.7] | [-6.8, +1.9] | -3.3 | [-4.1, -2.6] | [-7.8, +0.4] |
| groot_robocasa | feat_only_global - stac_cumsum_global | +8.9 | [+8.0, +9.8] | [+4.0, +13.7] | [+7.5, +9.6] | [+3.8, +13.3] | +1.7 | [+1.0, +2.4] | [-0.6, +4.6] |
| pi05_robocasa | feat_only_global - full_global | +3.1 | [+0.8, +5.4] | [-2.2, +8.5] | [+1.3, +7.0] | [-1.6, +9.7] | -0.8 | [-2.0, +0.3] | [-3.7, +1.5] |
| pi05_robocasa | feat_only_global - stac_cumsum_global | -0.9 | [-2.6, +0.7] | [-3.6, +1.2] | [-2.8, +0.9] | [-4.7, +2.0] | +2.1 | [+1.1, +3.1] | [-0.8, +6.2] |
| pi05_robocasa_multistage | feat_only_global - full_global | -0.9 | [-3.0, +1.5] | [-7.5, +5.2] | [-0.8, +6.8] | [-7.5, +8.2] | -0.5 | [-2.2, +0.8] | [-3.3, +1.2] |
| pi05_robocasa_multistage | feat_only_global - stac_cumsum_global | -1.9 | [-4.5, +0.8] | [-10.5, +7.4] | [-5.2, +0.5] | [-11.9, +3.7] | -0.3 | [-1.6, +1.1] | [-2.5, +1.2] |

### Budget 10%

| setting | pair | Δ saved | strat (mean) | task (mean) | strat (s0) | task (s0) | Δ lost | strat (mean) | task (mean) |
|---|---|---|---|---|---|---|---|---|---|
| pi0_libero | feat_only_global - full_global | +3.2 | [-0.4, +6.8] | [-13.2, +13.8] | [+4.7, +12.9] | [-4.8, +15.9] | +1.7 | [-1.3, +4.9] | [-13.1, +16.2] |
| pi0_libero | feat_only_global - stac_cumsum_global | +17.6 | [+14.3, +20.9] | [+7.7, +23.6] | [+11.7, +20.0] | [+0.9, +24.7] | +5.7 | [+2.5, +9.1] | [-3.1, +18.6] |
| openvla_libero | feat_only_global - full_global | +2.8 | [+1.0, +4.5] | [-0.1, +6.5] | [+0.9, +5.9] | [-2.1, +9.4] | -2.5 | [-4.4, -0.7] | [-6.0, -0.2] |
| openvla_libero | feat_only_global - stac_cumsum_global | +21.0 | [+17.7, +24.3] | [+16.2, +26.6] | [+17.0, +24.0] | [+14.4, +27.9] | +1.9 | [-1.9, +5.3] | [-3.2, +7.2] |
| groot_robocasa | feat_only_global - full_global | -5.2 | [-6.1, -4.2] | [-13.9, +2.5] | [-8.2, -5.9] | [-17.6, +2.0] | -6.7 | [-7.7, -5.7] | [-15.2, +0.6] |
| groot_robocasa | feat_only_global - stac_cumsum_global | +9.2 | [+8.2, +10.2] | [+4.4, +13.9] | [+7.6, +9.6] | [+3.5, +13.5] | +2.0 | [+1.0, +3.0] | [-1.8, +6.8] |
| pi05_robocasa | feat_only_global - full_global | +1.9 | [-1.0, +4.7] | [-5.6, +8.7] | [-1.2, +5.8] | [-6.1, +9.7] | -1.7 | [-3.4, +0.0] | [-8.2, +4.2] |
| pi05_robocasa | feat_only_global - stac_cumsum_global | -0.4 | [-2.1, +1.2] | [-4.0, +2.4] | [-3.2, +0.5] | [-5.3, +1.9] | +4.2 | [+2.9, +5.6] | [+0.1, +9.3] |
| pi05_robocasa_multistage | feat_only_global - full_global | +0.2 | [-1.9, +2.5] | [-7.4, +6.4] | [-2.0, +4.3] | [-10.3, +12.4] | +0.0 | [-3.0, +2.7] | [-3.3, +2.6] |
| pi05_robocasa_multistage | feat_only_global - stac_cumsum_global | -11.5 | [-14.2, -9.0] | [-16.1, -5.8] | [-18.8, -11.2] | [-24.3, -5.6] | -0.5 | [-2.7, +1.4] | [-3.0, +0.7] |

## AUC20 of the test frontier (optimistic)

| rule | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| full_global | 33.5 | 20.2 | 31.6 | 28.3 | 20.4 |
| feat_only_global | 36.1 | 26.1 | 36.5 | 31.9 | 26.1 |
| stac_cumsum_global | 29.3 | 14.2 | 32.2 | 36.7 | 29.2 |
| timer_pooled | 28.6 | 15.5 | 24.3 | 12.4 | 13.4 |

Files: `unseen_frontier.csv`, `unseen_selected.csv`, `unseen_bootstrap.csv`.

