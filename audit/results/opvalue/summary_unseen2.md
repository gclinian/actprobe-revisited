# Experiment H2, unseen-task protocol: detector OR pooled timer

Script `scripts/opv_unseen2.py` (reuses `opv_extra.py` / `opv_analysis2.py`: loaders, fcp_tau thresholds, leave-one-out val selection, time-saved accounting, paired bootstrap). Folds `unseen_*` of results/audit_CV. `<det>_global OR timer_pooled`: abort at the earlier of the detector alarm (tau = fcp_tau of the whole-episode max of the fold's val successes, alpha da) and the pooled timer (one threshold for all tasks = (1-ta) quantile of the other tasks' train+val success lengths, abort at call Q+1). Grid: da and ta each in {off, 0.01, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3} (64 points, singles nested). Selection on val (LOO for calibration successes): val loss <= B, max val failure time saved (ties: lower val loss, smaller da+ta, fewer components). Test numbers in %, summed over folds; probes mean ± sd over 3 seeds. Existing four rows recomputed with the same code path and asserted identical to `unseen_selected.csv`.

## Budget 10%: test failure time saved % (realised test successes lost %)

| rule | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| full_global | 47.0 ± 6.7 (11.7 ± 2.5) | 35.5 ± 2.6 (13.4 ± 2.2) | 53.8 ± 1.8 (18.7 ± 3.2) | 40.7 ± 1.9 (14.9 ± 1.4) | 23.8 ± 3.7 (6.8 ± 1.7) |
| feat_only_global | 50.2 ± 1.6 (13.4 ± 1.4) | 38.3 ± 2.3 (10.9 ± 1.1) | 48.6 ± 1.1 (12.0 ± 0.5) | 42.5 ± 1.6 (13.2 ± 1.4) | 24.1 ± 2.9 (6.8 ± 1.9) |
| stac_cumsum_global | 32.6 (7.7) | 17.3 (9.0) | 39.3 (10.0) | 43.0 (9.0) | 35.6 (7.4) |
| timer_pooled | 36.2 (9.6) | 11.0 (6.6) | 34.9 (9.3) | 20.4 (11.6) | 21.8 (14.8) |
| stac_cumsum_global OR timer_pooled | 36.7 (9.6) | 19.0 (10.1) | 39.3 (10.0) | 43.0 (9.0) | 36.8 (8.2) |
| feat_only_global OR timer_pooled | 51.1 ± 0.9 (13.6 ± 1.1) | 38.7 ± 2.1 (11.3 ± 1.0) | 48.6 ± 1.1 (12.0 ± 0.5) | 42.5 ± 1.6 (13.2 ± 1.4) | 29.6 ± 1.3 (10.9 ± 4.2) |
| full_global OR timer_pooled | 48.9 ± 6.0 (12.3 ± 2.6) | 35.8 ± 2.5 (13.7 ± 2.3) | 53.8 ± 1.8 (18.7 ± 3.2) | 40.8 ± 2.0 (15.8 ± 0.4) | 25.4 ± 3.4 (7.7 ± 1.7) |

Chosen parameters at 10% (per seed):

- `full_global`: pi0_libero: det a=0.1; det a=0.1; det a=0.1 | openvla_libero: det a=0.1; det a=0.1; det a=0.1 | groot_robocasa: det a=0.1; det a=0.1; det a=0.1 | pi05_robocasa: det a=0.1; det a=0.1; det a=0.1 | pi05_robocasa_multistage: det a=0.1; det a=0.1; det a=0.1
- `feat_only_global`: pi0_libero: det a=0.1; det a=0.1; det a=0.1 | openvla_libero: det a=0.1; det a=0.1; det a=0.1 | groot_robocasa: det a=0.1; det a=0.1; det a=0.1 | pi05_robocasa: det a=0.1; det a=0.1; det a=0.1 | pi05_robocasa_multistage: det a=0.1; det a=0.1; det a=0.1
- `stac_cumsum_global`: pi0_libero: det a=0.1 | openvla_libero: det a=0.1 | groot_robocasa: det a=0.1 | pi05_robocasa: det a=0.1 | pi05_robocasa_multistage: det a=0.1
- `timer_pooled`: pi0_libero: timer a=0.1 | openvla_libero: timer a=0.05 | groot_robocasa: timer a=0.1 | pi05_robocasa: timer a=0.1 | pi05_robocasa_multistage: timer a=0.05
- `stac_cumsum_global OR timer_pooled`: pi0_libero: det a=0.01 + timer a=0.1 | openvla_libero: det a=0.1 + timer a=0.01 | groot_robocasa: det a=0.1 | pi05_robocasa: det a=0.1 | pi05_robocasa_multistage: det a=0.1 + timer a=0.02
- `feat_only_global OR timer_pooled`: pi0_libero: det a=0.1 + timer a=0.02; det a=0.1 + timer a=0.02; det a=0.1 + timer a=0.02 | openvla_libero: det a=0.1 + timer a=0.01; det a=0.1 + timer a=0.01; det a=0.1 + timer a=0.01 | groot_robocasa: det a=0.1; det a=0.1; det a=0.1 | pi05_robocasa: det a=0.1; det a=0.1; det a=0.1 | pi05_robocasa_multistage: det a=0.1 + timer a=0.05; det a=0.1 + timer a=0.02; det a=0.1 + timer a=0.02
- `full_global OR timer_pooled`: pi0_libero: det a=0.1 + timer a=0.05; det a=0.1 + timer a=0.05; det a=0.1 + timer a=0.05 | openvla_libero: det a=0.1 + timer a=0.02; det a=0.1 + timer a=0.02; det a=0.1 + timer a=0.02 | groot_robocasa: det a=0.1; det a=0.1; det a=0.1 | pi05_robocasa: det a=0.1; det a=0.1; det a=0.1 + timer a=0.01 | pi05_robocasa_multistage: det a=0.1 + timer a=0.02; det a=0.1 + timer a=0.02; det a=0.1 + timer a=0.02

## Budget 5%: test failure time saved % (realised test successes lost %)

| rule | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| full_global | 31.8 ± 4.7 (6.5 ± 4.4) | 17.1 ± 1.3 (5.2 ± 0.3) | 40.7 ± 1.6 (9.7 ± 2.8) | 31.5 ± 1.1 (7.3 ± 0.8) | 17.2 ± 3.6 (3.6 ± 2.4) |
| feat_only_global | 36.4 ± 1.1 (4.2 ± 0.8) | 17.0 ± 5.7 (3.6 ± 1.2) | 37.9 ± 1.5 (6.4 ± 0.5) | 34.6 ± 0.6 (6.5 ± 1.3) | 16.3 ± 3.6 (3.0 ± 2.9) |
| stac_cumsum_global | 25.4 (4.1) | 10.1 (4.5) | 29.0 (4.6) | 35.5 (4.4) | 18.3 (3.3) |
| timer_pooled | 27.0 (4.6) | 3.9 (1.7) | 6.2 (3.5) | 6.4 (6.3) | 13.3 (3.3) |
| stac_cumsum_global OR timer_pooled | 30.2 (4.9) | 10.1 (4.5) | 29.0 (4.6) | 35.8 (8.7) | 20.6 (4.1) |
| feat_only_global OR timer_pooled | 38.2 ± 0.6 (4.4 ± 0.7) | 18.7 ± 5.2 (4.2 ± 1.0) | 37.9 ± 1.5 (6.4 ± 0.5) | 34.6 ± 0.6 (6.5 ± 1.3) | 21.5 ± 2.0 (4.6 ± 1.7) |
| full_global OR timer_pooled | 33.4 ± 4.9 (6.6 ± 4.4) | 17.8 ± 1.4 (5.7 ± 0.2) | 40.7 ± 1.6 (9.7 ± 2.8) | 31.5 ± 1.1 (7.3 ± 0.8) | 18.0 ± 4.5 (3.8 ± 2.6) |

Chosen parameters at 5% (per seed):

- `full_global`: pi0_libero: det a=0.05; det a=0.05; det a=0.05 | openvla_libero: det a=0.05; det a=0.05; det a=0.05 | groot_robocasa: det a=0.05; det a=0.05; det a=0.05 | pi05_robocasa: det a=0.05; det a=0.05; det a=0.05 | pi05_robocasa_multistage: det a=0.01; det a=0.01; det a=0.01
- `feat_only_global`: pi0_libero: det a=0.05; det a=0.05; det a=0.05 | openvla_libero: det a=0.05; det a=0.05; det a=0.05 | groot_robocasa: det a=0.05; det a=0.05; det a=0.05 | pi05_robocasa: det a=0.05; det a=0.05; det a=0.05 | pi05_robocasa_multistage: det a=0.01; det a=0.01; det a=0.01
- `stac_cumsum_global`: pi0_libero: det a=0.05 | openvla_libero: det a=0.05 | groot_robocasa: det a=0.05 | pi05_robocasa: det a=0.05 | pi05_robocasa_multistage: det a=0.01
- `timer_pooled`: pi0_libero: timer a=0.05 | openvla_libero: timer a=0.02 | groot_robocasa: timer a=0.02 | pi05_robocasa: timer a=0.05 | pi05_robocasa_multistage: timer a=0.02
- `stac_cumsum_global OR timer_pooled`: pi0_libero: det a=0.05 + timer a=0.02 | openvla_libero: det a=0.05 | groot_robocasa: det a=0.05 | pi05_robocasa: det a=0.05 + timer a=0.01 | pi05_robocasa_multistage: det a=0.01 + timer a=0.02
- `feat_only_global OR timer_pooled`: pi0_libero: det a=0.05 + timer a=0.01; det a=0.05 + timer a=0.02; det a=0.05 + timer a=0.02 | openvla_libero: det a=0.05 + timer a=0.01; det a=0.05 + timer a=0.01; det a=0.05 + timer a=0.01 | groot_robocasa: det a=0.05; det a=0.05; det a=0.05 | pi05_robocasa: det a=0.05; det a=0.05; det a=0.05 | pi05_robocasa_multistage: det a=0.01 + timer a=0.02; det a=0.01 + timer a=0.02; det a=0.01 + timer a=0.02
- `full_global OR timer_pooled`: pi0_libero: det a=0.05 + timer a=0.02; det a=0.05 + timer a=0.02; det a=0.05 + timer a=0.02 | openvla_libero: det a=0.05 + timer a=0.02; det a=0.05 + timer a=0.01; det a=0.05 + timer a=0.01 | groot_robocasa: det a=0.05; det a=0.05; det a=0.05 | pi05_robocasa: det a=0.05; det a=0.05; det a=0.05 | pi05_robocasa_multistage: det a=0.01; det a=0.01; det a=0.01 + timer a=0.02

## AUC20 of the test frontier (optimistic: test-selected envelope over each family's whole grid)

| rule | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| full_global | 33.5 | 20.2 | 31.6 | 28.3 | 20.4 |
| feat_only_global | 36.1 | 26.1 | 36.5 | 31.9 | 26.1 |
| stac_cumsum_global | 29.3 | 14.2 | 32.2 | 36.7 | 29.2 |
| timer_pooled | 28.6 | 15.5 | 24.3 | 12.4 | 13.4 |
| stac_cumsum_global OR timer_pooled | 35.3 | 20.0 | 34.0 | 36.8 | 30.0 |
| feat_only_global OR timer_pooled | 40.0 | 28.1 | 37.9 | 32.1 | 27.8 |
| full_global OR timer_pooled | 37.8 | 22.6 | 34.0 | 29.0 | 21.6 |

## Paired bootstrap

Δ = rule 1 minus rule 2 in percentage points; selected parameters held fixed; 2,000 paired resamples of the pooled test episodes; `strat` = resampled within outcome, `task` = task-cluster; `mean` = mean over seeds of per-seed statistics on common resamples, `s0` = seed 0. The two rules are NOT at the same realised loss: read Δ saved together with Δ lost.

### Budget 10%

| setting | pair | Δ saved | strat (mean) | task (mean) | strat (s0) | task (s0) | Δ lost | strat (mean) | task (mean) |
|---|---|---|---|---|---|---|---|---|---|
| pi0_libero | feat_only_global OR timer_pooled - stac_cumsum_global OR timer_pooled | +14.4 | [+11.6, +17.2] | [+6.6, +18.4] | [+9.9, +16.8] | [+1.3, +19.7] | +4.0 | [+0.7, +7.3] | [-4.1, +15.4] |
| pi0_libero | full_global OR timer_pooled - stac_cumsum_global OR timer_pooled | +12.2 | [+9.1, +15.4] | [-2.4, +24.0] | [+3.2, +7.8] | [+1.2, +7.8] | +2.7 | [+0.1, +5.3] | [-5.0, +16.7] |
| pi0_libero | stac_cumsum_global OR timer_pooled - timer_pooled | +0.5 | [+0.2, +1.0] | [+0.0, +1.2] | [+0.2, +1.0] | [+0.0, +1.2] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi0_libero | stac_cumsum_global OR timer_pooled - stac_cumsum_global | +4.2 | [+0.5, +7.8] | [-1.0, +8.0] | [+0.5, +7.8] | [-1.0, +8.0] | +1.9 | [-0.5, +4.4] | [-0.5, +5.3] |
| pi0_libero | feat_only_global - stac_cumsum_global OR timer_pooled | +13.4 | [+10.3, +16.5] | [+4.1, +17.9] | [+7.3, +15.7] | [-4.1, +19.2] | +3.8 | [+0.5, +7.1] | [-4.3, +15.1] |
| pi0_libero | feat_only_global OR timer_pooled - feat_only_global | +1.0 | [+0.5, +1.5] | [+0.4, +2.6] | [+0.8, +2.9] | [+0.3, +5.5] | +0.2 | [+0.0, +0.5] | [+0.0, +0.6] |
| openvla_libero | feat_only_global OR timer_pooled - stac_cumsum_global OR timer_pooled | +19.7 | [+16.6, +22.9] | [+15.2, +25.0] | [+15.8, +22.4] | [+13.2, +26.5] | +1.3 | [-2.2, +4.7] | [-4.0, +7.1] |
| openvla_libero | full_global OR timer_pooled - stac_cumsum_global OR timer_pooled | +16.8 | [+13.6, +19.9] | [+13.2, +20.7] | [+12.5, +19.0] | [+11.9, +20.4] | +3.6 | [+0.1, +6.9] | [-3.0, +11.7] |
| openvla_libero | stac_cumsum_global OR timer_pooled - timer_pooled | +8.0 | [+5.2, +11.0] | [+4.2, +11.9] | [+5.2, +11.0] | [+4.2, +11.9] | +3.5 | [+0.0, +6.9] | [-2.7, +8.5] |
| openvla_libero | stac_cumsum_global OR timer_pooled - stac_cumsum_global | +1.7 | [+1.5, +1.9] | [+1.4, +2.0] | [+1.5, +1.9] | [+1.4, +2.0] | +1.0 | [+0.0, +2.4] | [+0.0, +2.6] |
| openvla_libero | feat_only_global - stac_cumsum_global OR timer_pooled | +19.3 | [+16.1, +22.5] | [+14.6, +24.6] | [+15.5, +22.2] | [+12.8, +26.1] | +0.8 | [-2.8, +4.3] | [-4.2, +6.3] |
| openvla_libero | feat_only_global OR timer_pooled - feat_only_global | +0.4 | [+0.3, +0.6] | [+0.2, +0.7] | [+0.2, +0.4] | [+0.2, +0.5] | +0.5 | [+0.0, +1.4] | [+0.0, +1.3] |
| groot_robocasa | feat_only_global OR timer_pooled - stac_cumsum_global OR timer_pooled | +9.2 | [+8.2, +10.2] | [+4.4, +13.9] | [+7.6, +9.6] | [+3.5, +13.5] | +2.0 | [+1.0, +3.0] | [-1.8, +6.8] |
| groot_robocasa | full_global OR timer_pooled - stac_cumsum_global OR timer_pooled | +14.4 | [+13.2, +15.8] | [+5.3, +25.9] | [+14.3, +17.1] | [+5.3, +29.5] | +8.7 | [+7.5, +9.9] | [+1.5, +17.7] |
| groot_robocasa | stac_cumsum_global OR timer_pooled - timer_pooled | +4.4 | [+3.2, +5.7] | [-3.8, +12.5] | [+3.2, +5.7] | [-3.8, +12.5] | +0.8 | [-0.5, +2.0] | [-7.4, +6.4] |
| groot_robocasa | stac_cumsum_global OR timer_pooled - stac_cumsum_global | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| groot_robocasa | feat_only_global - stac_cumsum_global OR timer_pooled | +9.2 | [+8.2, +10.2] | [+4.4, +13.9] | [+7.6, +9.6] | [+3.5, +13.5] | +2.0 | [+1.0, +3.0] | [-1.8, +6.8] |
| groot_robocasa | feat_only_global OR timer_pooled - feat_only_global | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa | feat_only_global OR timer_pooled - stac_cumsum_global OR timer_pooled | -0.4 | [-2.1, +1.2] | [-4.0, +2.4] | [-3.2, +0.5] | [-5.3, +1.9] | +4.2 | [+2.9, +5.6] | [+0.1, +9.3] |
| pi05_robocasa | full_global OR timer_pooled - stac_cumsum_global OR timer_pooled | -2.2 | [-5.7, +1.3] | [-11.3, +6.3] | [-7.3, +0.3] | [-13.0, +5.4] | +6.8 | [+4.9, +8.7] | [-0.0, +14.9] |
| pi05_robocasa | stac_cumsum_global OR timer_pooled - timer_pooled | +22.6 | [+19.0, +25.8] | [+15.5, +29.2] | [+19.0, +25.8] | [+15.5, +29.2] | -2.6 | [-5.0, -0.5] | [-12.6, +5.5] |
| pi05_robocasa | stac_cumsum_global OR timer_pooled - stac_cumsum_global | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa | feat_only_global - stac_cumsum_global OR timer_pooled | -0.4 | [-2.1, +1.2] | [-4.0, +2.4] | [-3.2, +0.5] | [-5.3, +1.9] | +4.2 | [+2.9, +5.6] | [+0.1, +9.3] |
| pi05_robocasa | feat_only_global OR timer_pooled - feat_only_global | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | feat_only_global OR timer_pooled - stac_cumsum_global OR timer_pooled | -7.2 | [-9.5, -5.0] | [-12.5, -1.9] | [-10.8, -4.2] | [-14.6, +0.4] | +2.7 | [+0.0, +5.7] | [-2.0, +8.7] |
| pi05_robocasa_multistage | full_global OR timer_pooled - stac_cumsum_global OR timer_pooled | -11.4 | [-14.5, -8.5] | [-19.9, -1.4] | [-19.1, -11.8] | [-26.1, -2.8] | -0.5 | [-3.8, +2.5] | [-3.5, +2.9] |
| pi05_robocasa_multistage | stac_cumsum_global OR timer_pooled - timer_pooled | +15.0 | [+10.9, +19.0] | [+3.3, +25.7] | [+10.9, +19.0] | [+3.3, +25.7] | -6.6 | [-13.1, +0.0] | [-23.8, +5.0] |
| pi05_robocasa_multistage | stac_cumsum_global OR timer_pooled - stac_cumsum_global | +1.2 | [+0.2, +2.7] | [+0.1, +2.8] | [+0.2, +2.7] | [+0.1, +2.8] | +0.8 | [+0.0, +2.5] | [+0.0, +2.5] |
| pi05_robocasa_multistage | feat_only_global - stac_cumsum_global OR timer_pooled | -12.7 | [-15.6, -9.8] | [-16.8, -6.0] | [-20.1, -12.2] | [-24.4, -7.8] | -1.4 | [-4.4, +1.1] | [-4.0, +0.6] |
| pi05_robocasa_multistage | feat_only_global OR timer_pooled - feat_only_global | +5.6 | [+3.8, +7.8] | [+1.8, +9.8] | [+6.4, +11.2] | [+5.0, +11.1] | +4.1 | [+1.9, +6.6] | [+0.3, +11.2] |

### Budget 5%

| setting | pair | Δ saved | strat (mean) | task (mean) | strat (s0) | task (s0) | Δ lost | strat (mean) | task (mean) |
|---|---|---|---|---|---|---|---|---|---|
| pi0_libero | feat_only_global OR timer_pooled - stac_cumsum_global OR timer_pooled | +8.0 | [+5.5, +10.7] | [-1.5, +12.9] | [+4.7, +12.2] | [-7.0, +16.3] | -0.5 | [-2.3, +1.0] | [-4.3, +2.3] |
| pi0_libero | full_global OR timer_pooled - stac_cumsum_global OR timer_pooled | +3.2 | [+0.7, +5.7] | [-9.3, +10.0] | [-3.4, +1.3] | [-9.5, +3.7] | +1.6 | [-0.2, +3.4] | [-3.5, +8.8] |
| pi0_libero | stac_cumsum_global OR timer_pooled - timer_pooled | +3.2 | [+0.8, +5.7] | [+0.7, +8.0] | [+0.8, +5.7] | [+0.7, +8.0] | +0.3 | [-1.4, +2.2] | [-2.5, +3.4] |
| pi0_libero | stac_cumsum_global OR timer_pooled - stac_cumsum_global | +4.8 | [+3.4, +6.2] | [+2.2, +6.7] | [+3.4, +6.2] | [+2.2, +6.7] | +0.8 | [+0.0, +1.9] | [+0.0, +2.6] |
| pi0_libero | feat_only_global - stac_cumsum_global OR timer_pooled | +6.2 | [+3.3, +9.1] | [-5.0, +11.5] | [+3.4, +11.5] | [-9.6, +15.9] | -0.7 | [-2.6, +0.8] | [-4.5, +2.1] |
| pi0_libero | feat_only_global OR timer_pooled - feat_only_global | +1.8 | [+1.2, +2.4] | [+1.0, +3.7] | [+0.6, +1.4] | [+0.3, +2.6] | +0.2 | [+0.0, +0.5] | [+0.0, +0.7] |
| openvla_libero | feat_only_global OR timer_pooled - stac_cumsum_global OR timer_pooled | +8.6 | [+6.2, +10.9] | [+4.7, +11.8] | [+4.8, +10.2] | [+2.4, +12.5] | -0.3 | [-3.2, +2.7] | [-4.3, +3.1] |
| openvla_libero | full_global OR timer_pooled - stac_cumsum_global OR timer_pooled | +7.6 | [+5.0, +10.1] | [+2.5, +11.7] | [+3.3, +8.8] | [+1.1, +10.8] | +1.2 | [-1.9, +4.3] | [-3.6, +5.9] |
| openvla_libero | stac_cumsum_global OR timer_pooled - timer_pooled | +6.2 | [+3.9, +8.7] | [+3.4, +9.5] | [+3.9, +8.7] | [+3.4, +9.5] | +2.8 | [+0.0, +5.6] | [-0.6, +6.8] |
| openvla_libero | stac_cumsum_global OR timer_pooled - stac_cumsum_global | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| openvla_libero | feat_only_global - stac_cumsum_global OR timer_pooled | +6.9 | [+4.5, +9.2] | [+2.6, +10.4] | [+2.9, +8.6] | [+0.2, +11.3] | -0.9 | [-3.7, +1.7] | [-4.6, +2.4] |
| openvla_libero | feat_only_global OR timer_pooled - feat_only_global | +1.7 | [+1.5, +1.8] | [+1.3, +2.2] | [+1.4, +1.9] | [+1.1, +2.3] | +0.6 | [+0.0, +1.5] | [+0.0, +1.5] |
| groot_robocasa | feat_only_global OR timer_pooled - stac_cumsum_global OR timer_pooled | +8.9 | [+8.0, +9.8] | [+4.0, +13.7] | [+7.5, +9.6] | [+3.8, +13.3] | +1.7 | [+1.0, +2.4] | [-0.6, +4.6] |
| groot_robocasa | full_global OR timer_pooled - stac_cumsum_global OR timer_pooled | +11.7 | [+10.7, +12.7] | [+5.3, +17.5] | [+10.2, +12.2] | [+5.3, +16.5] | +5.0 | [+4.1, +5.9] | [+1.3, +9.9] |
| groot_robocasa | stac_cumsum_global OR timer_pooled - timer_pooled | +22.8 | [+21.6, +24.0] | [+14.4, +31.3] | [+21.6, +24.0] | [+14.4, +31.3] | +1.1 | [+0.1, +2.1] | [-6.8, +5.6] |
| groot_robocasa | stac_cumsum_global OR timer_pooled - stac_cumsum_global | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| groot_robocasa | feat_only_global - stac_cumsum_global OR timer_pooled | +8.9 | [+8.0, +9.8] | [+4.0, +13.7] | [+7.5, +9.6] | [+3.8, +13.3] | +1.7 | [+1.0, +2.4] | [-0.6, +4.6] |
| groot_robocasa | feat_only_global OR timer_pooled - feat_only_global | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa | feat_only_global OR timer_pooled - stac_cumsum_global OR timer_pooled | -1.2 | [-2.8, +0.3] | [-3.7, +0.8] | [-3.1, +0.6] | [-4.9, +1.7] | -2.3 | [-3.5, -1.1] | [-8.9, +1.8] |
| pi05_robocasa | full_global OR timer_pooled - stac_cumsum_global OR timer_pooled | -4.3 | [-7.1, -1.5] | [-11.5, +2.4] | [-8.2, -2.2] | [-12.6, +1.3] | -1.4 | [-3.0, +0.1] | [-8.3, +3.9] |
| pi05_robocasa | stac_cumsum_global OR timer_pooled - timer_pooled | +29.4 | [+25.8, +33.1] | [+20.3, +37.2] | [+25.8, +33.1] | [+20.3, +37.2] | +2.4 | [+1.2, +3.8] | [-0.5, +4.8] |
| pi05_robocasa | stac_cumsum_global OR timer_pooled - stac_cumsum_global | +0.3 | [+0.0, +0.6] | [+0.0, +0.6] | [+0.0, +0.6] | [+0.0, +0.6] | +4.4 | [+3.2, +5.7] | [+0.0, +13.4] |
| pi05_robocasa | feat_only_global - stac_cumsum_global OR timer_pooled | -1.2 | [-2.8, +0.3] | [-3.7, +0.8] | [-3.1, +0.6] | [-4.9, +1.7] | -2.3 | [-3.5, -1.1] | [-8.9, +1.8] |
| pi05_robocasa | feat_only_global OR timer_pooled - feat_only_global | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | feat_only_global OR timer_pooled - stac_cumsum_global OR timer_pooled | +0.9 | [-1.0, +2.9] | [-3.9, +7.2] | [-3.8, +1.0] | [-10.4, +4.5] | +0.5 | [-0.5, +1.6] | [+0.0, +1.2] |
| pi05_robocasa_multistage | full_global OR timer_pooled - stac_cumsum_global OR timer_pooled | -2.6 | [-4.7, -0.7] | [-6.0, +1.6] | [-11.5, -4.0] | [-15.4, -0.1] | -0.3 | [-2.2, +1.6] | [-0.8, +0.0] |
| pi05_robocasa_multistage | stac_cumsum_global OR timer_pooled - timer_pooled | +7.3 | [+5.0, +9.7] | [+3.2, +13.8] | [+5.0, +9.7] | [+3.2, +13.8] | +0.8 | [+0.0, +2.5] | [+0.0, +2.5] |
| pi05_robocasa_multistage | stac_cumsum_global OR timer_pooled - stac_cumsum_global | +2.3 | [+0.8, +4.3] | [+0.4, +4.7] | [+0.8, +4.3] | [+0.4, +4.7] | +0.8 | [+0.0, +2.5] | [+0.0, +2.5] |
| pi05_robocasa_multistage | feat_only_global - stac_cumsum_global OR timer_pooled | -4.3 | [-7.4, -1.3] | [-14.6, +6.2] | [-7.9, -1.6] | [-13.3, +1.9] | -1.1 | [-3.6, +0.8] | [-4.9, +1.2] |
| pi05_robocasa_multistage | feat_only_global OR timer_pooled - feat_only_global | +5.2 | [+3.1, +7.4] | [+0.6, +12.1] | [+1.5, +5.5] | [+0.7, +6.8] | +1.6 | [+0.3, +3.8] | [+0.0, +4.9] |

## Alarm timing of the single detector rules at their selected 10 % points (test failures caught)

`median a/L` = median over caught test failures (alarm a < L) of alarm call / failure length; `before timer` = share of those caught failures whose alarm comes strictly before the abort call of `timer_pooled` at its own selected 10 % point (timer not firing on the episode counts as 'before'). Probes: mean ± sd over seeds (per-seed values in unseen2_alarmtiming.csv).

| setting | timer_pooled 10 % point | rule | caught / failures | median a/L | before timer (%) | timer fires on caught (%) |
|---|---|---|---|---|---|---|
| pi0_libero | timer a=0.1 | stac_cumsum_global | 87 of 134 | 0.51 | 70.1 | 100.0 |
| pi0_libero | timer a=0.1 | feat_only_global | 98/107/106 of 134 | 0.37 ± 0.02 | 82.0 ± 2.3 | 98.1 ± 0.1 |
| pi0_libero | timer a=0.1 | full_global | 104/113/114 of 134 | 0.48 ± 0.07 | 72.0 ± 4.9 | 93.5 ± 4.8 |
| openvla_libero | timer a=0.05 | stac_cumsum_global | 104 of 212 | 0.69 | 85.6 | 100.0 |
| openvla_libero | timer a=0.05 | feat_only_global | 191/188/166 of 212 | 0.53 ± 0.05 | 94.0 ± 1.1 | 100.0 ± 0.0 |
| openvla_libero | timer a=0.05 | full_global | 199/196/202 of 212 | 0.65 ± 0.03 | 93.3 ± 1.2 | 100.0 ± 0.0 |
| groot_robocasa | timer a=0.1 | stac_cumsum_global | 1356 of 1592 | 0.52 | 70.9 | 100.0 |
| groot_robocasa | timer a=0.1 | feat_only_global | 1514/1523/1508 of 1592 | 0.49 ± 0.01 | 81.0 ± 2.2 | 100.0 ± 0.0 |
| groot_robocasa | timer a=0.1 | full_global | 1575/1556/1546 of 1592 | 0.47 ± 0.01 | 80.8 ± 1.4 | 100.0 ± 0.0 |
| pi05_robocasa | timer a=0.1 | stac_cumsum_global | 170 of 214 | 0.48 | 95.3 | 75.3 |
| pi05_robocasa | timer a=0.1 | feat_only_global | 163/169/168 of 214 | 0.47 ± 0.01 | 94.6 ± 2.7 | 74.0 ± 0.5 |
| pi05_robocasa | timer a=0.1 | full_global | 166/173/174 of 214 | 0.50 ± 0.02 | 94.7 ± 2.0 | 69.4 ± 1.9 |
| pi05_robocasa_multistage | timer a=0.05 | stac_cumsum_global | 92 of 128 | 0.53 | 79.3 | 69.6 |
| pi05_robocasa_multistage | timer a=0.05 | feat_only_global | 52/64/70 of 128 | 0.55 ± 0.00 | 74.3 ± 4.7 | 60.5 ± 3.4 |
| pi05_robocasa_multistage | timer a=0.05 | full_global | 48/66/67 of 128 | 0.54 ± 0.01 | 72.8 ± 5.4 | 66.3 ± 9.3 |

Median a/L of the timer itself on the failures it catches: pi0_libero 0.59; openvla_libero 0.91; groot_robocasa 0.66; pi05_robocasa 0.77; pi05_robocasa_multistage 0.83

## Sanity checks

- Reproduction: 180 selected rows of never / full_global, feat_only_global, stac_cumsum_global, timer_pooled (both budgets, val_loo and val_in, all seeds) compared field by field with `unseen_selected.csv` (180 rows there): all identical.
- Bootstrap reproduction: the 20 rows of the existing unseen pairs recomputed here are identical to `unseen_bootstrap.csv` (same resampling stream).
- Nesting: 280 comparisons (3 combinations x seeds x 2 parts x 2 budgets x val_loo/val_in): combination's selected val failure time saved below a part's in 0 cases.
- Selected combined points (val_loo, all settings, budgets, seeds; n = 70): both components active 41, detector only 29, timer only 0.

Files: `unseen2_frontier.csv`, `unseen2_selected.csv`, `unseen2_bootstrap.csv` (six new pairs + the two existing pairs), `unseen2_alarmtiming.csv`.

