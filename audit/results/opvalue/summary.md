# Experiment H v2: operational value, global-threshold combinations (seen protocol)

Root `results/audit_CV`; folds `seen_*`; detectors full, feat_only, stac_cumsum, stac_cumsum_tasknorm; timer fallback **off** (task with < 5 train+val successes: timer off). Script `scripts/opv_analysis2.py` (definitions in its docstring); v1 results in `summary_v1.md`. Test numbers in %, sums over the 5 folds; parameters chosen on val (leave-one-out for calibration successes) at budget B, then evaluated on test. Probes: mean ± sd over 3 seeds. Combined families contain their parts (each component can be off; in `X OR timer` the alpha is split evenly when both are on, otherwise the active component gets the whole alpha). `gate+<det>_global`: tau calibrated on the val successes of the non-gated tasks. `never*`: no parameter meets the budget on val; `†k`: k seeds infeasible (counted as 0 / 0); `off°`: the val-selected point of a combined family is 'all components off' (every active setting exceeds the budget on val).

## Counts

| setting | episodes | failures | tasks | mean len success | mean len failure | failure share of robot time | gate cuts |
|---|---|---|---|---|---|---|---|
| pi0_libero | 500 | 134 (26.8 %) | 10 | 51.2 | 91.8 | 39.6 % | 17 |
| openvla_libero | 500 | 212 (42.4 %) | 10 | 286.6 | 520.0 | 57.2 % | 12 |
| groot_robocasa | 4390 | 1592 (36.3 %) | 22 | 36.4 | 90.0 | 58.5 % | 33 |
| pi05_robocasa | 1197 | 214 (17.9 %) | 24 | 14.0 | 26.2 | 28.9 % | 17 |
| pi05_robocasa_multistage | 250 | 128 (51.2 %) | 5 | 39.7 | 76.1 | 66.8 % | 9 |

## H4: decomposition at the 10 % budget (test failure time saved %, realised test successes lost % in parentheses)

AUC20 = mean over loss levels 0-20 % of the best test failure time saved at test loss <= x, over the family's whole grid (test-selected envelope: OPTIMISTIC, for comparison of families only).

| row | rule | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|---|
| (1) task gate only | `task_gate` | 52.3 (8.7) | 17.5 (4.5) | 43.3 (9.7) | 31.3 (9.1) | 33.9 (10.7) |
| (2) timer only | `timer` | 16.3 (5.2) | 21.0 (10.8) | 33.1 (9.5) | 36.2 (8.0) | 28.5 (9.0) |
| (3) gate + timer | `gate+timer` | 61.2 (10.7) | 26.2 (6.9) | 49.6 (10.3) | 44.9 (10.4) | 38.9 (10.7) |
| (4) + STAC task-norm (no training) | `gate+stac_cumsum_tasknorm_global OR timer` | 63.9 (10.9) | 35.3 (8.7) | 49.6 (10.3) | 44.9 (10.4) | 53.7 (22.1) |
| (5) + learned action evidence | `gate+feat_only_global OR timer` | 63.3 ± 2.1 (11.4 ± 1.5) | 39.3 ± 4.2 (10.0 ± 0.5) | 55.2 ± 1.0 (9.8 ± 0.3) | 47.8 ± 2.6 (9.9 ± 1.3) | 40.6 ± 1.5 (11.7 ± 0.9) |
| (6) ActProbe as published | `full_global` | 49.9 ± 3.7 (9.0 ± 0.5) | 39.2 ± 2.0 (10.5 ± 1.1) | 56.0 ± 0.7 (10.5 ± 0.1) | 42.9 ± 1.5 (8.3 ± 0.1) | 45.8 ± 8.6 (13.7 ± 5.9) |
| (7) gate + ActProbe OR timer | `gate+full_global OR timer` | 61.2 ± 0.0 (10.7 ± 0.0) | 45.0 ± 2.7 (12.8 ± 1.5) | 57.6 ± 0.8 (10.3 ± 0.3) | 45.9 ± 1.7 (9.7 ± 1.2) | 47.0 ± 8.4 (15.0 ± 5.0) |

Same rows, 5 % budget:

| row | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| (1) task gate only | 39.3 (0.8) | 17.5 (4.5) | 29.4 (4.7) | 18.7 (4.3) | off° (0 / 0) |
| (2) timer only | 9.6 (2.2) | 9.1 (2.8) | 24.8 (5.0) | 21.9 (2.4) | never* |
| (3) gate + timer | 48.9 (3.0) | 17.5 (4.5) | 33.2 (4.9) | 28.6 (4.5) | off° (0 / 0) |
| (4) + STAC task-norm (no training) | 56.9 (4.1) | 19.3 (4.5) | 33.2 (4.9) | 28.6 (4.5) | off° (0 / 0) |
| (5) + learned action evidence | 56.3 ± 2.2 (4.1 ± 0.5) | 19.0 ± 2.4 (4.2 ± 0.7) | 38.6 ± 1.5 (4.5 ± 0.2) | 34.9 ± 0.6 (5.1 ± 0.2) | off° (0 / 0) |
| (6) ActProbe as published | 39.3 ± 3.0 (6.7 ± 0.6) | 20.1 ± 2.7 (4.5 ± 0.3) | 40.0 ± 0.7 (5.0 ± 0.3) | 34.2 ± 1.2 (3.9 ± 0.6) | never* |
| (7) gate + ActProbe OR timer | 56.6 ± 0.4 (6.8 ± 0.5) | 25.5 ± 3.9 (6.7 ± 1.1) | 40.5 ± 0.3 (4.6 ± 0.0) | 34.2 ± 1.2 (3.9 ± 0.6) | off° (0 / 0) |

Same rows, AUC20 (optimistic):

| row | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| (1) task gate only | 47.5 | 15.6 | 38.6 | 23.5 | 21.7 |
| (2) timer only | 15.5 | 15.5 | 27.7 | 31.0 | 21.3 |
| (3) gate + timer | 55.1 | 24.5 | 44.0 | 38.9 | 30.9 |
| (4) + STAC task-norm (no training) | 58.1 | 29.2 | 44.6 | 43.3 | 38.7 |
| (5) + learned action evidence | 58.3 | 32.5 | 49.3 | 44.4 | 34.2 |
| (6) ActProbe as published | 39.5 | 26.5 | 44.6 | 38.5 | 22.6 |
| (7) gate + ActProbe OR timer | 57.3 | 31.7 | 51.1 | 44.5 | 32.0 |

## H3: paired bootstrap of differences (selected parameters fixed; 2,000 resamples)

Δ saved / Δ lost = rule 1 minus rule 2, percentage points of test failure time saved / test successes lost (the two rules are NOT at the same realised loss: read Δ saved together with Δ lost). Point = mean over seeds of per-seed values; intervals: 95 % percentile, `strat` = episodes resampled within outcome, `task` = task-cluster; `mean` = mean over seeds of per-seed statistics on common resamples, `s0` = seed 0 only.

### Budget 5%

| setting | pair | Δ saved | strat mean | task mean | strat s0 | task s0 | Δ lost | strat mean | task mean |
|---|---|---|---|---|---|---|---|---|---|
| pi0_libero | gate+timer - full_global | +9.6 | [+3.3, +15.5] | [-18.5, +31.4] | [+3.3, +15.6] | [-19.1, +32.1] | -3.7 | [-5.6, -1.9] | [-8.1, -0.5] |
| pi0_libero | gate+full_global OR timer - gate+timer | +7.8 | [+4.5, +11.3] | [+0.1, +18.5] | [+5.0, +11.7] | [+0.4, +19.1] | +3.8 | [+2.1, +5.6] | [+0.7, +8.1] |
| pi0_libero | gate+feat_only_global OR timer - gate+timer | +7.4 | [+4.4, +10.6] | [+1.1, +16.2] | [+1.5, +8.8] | [-1.6, +13.8] | +1.1 | [-0.1, +2.2] | [-0.5, +3.2] |
| pi0_libero | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +8.0 | [+5.4, +10.6] | [+3.0, +15.6] | [+5.4, +10.6] | [+3.0, +15.6] | +1.1 | [+0.3, +2.5] | [+0.3, +1.9] |
| pi0_libero | full_global - feat_only_global | +4.4 | [+1.4, +7.2] | [+0.8, +6.6] | [+2.5, +12.2] | [+1.4, +10.6] | +2.9 | [+1.3, +4.7] | [+0.5, +6.5] |
| pi0_libero | gate+feat_only_global - full_global | +15.8 | [+10.7, +20.6] | [-4.5, +32.8] | [+8.9, +19.9] | [-9.0, +33.0] | -2.4 | [-4.1, -0.8] | [-5.5, -0.2] |
| openvla_libero | gate+timer - full_global | -2.6 | [-7.9, +2.5] | [-20.9, +26.2] | [-5.4, +5.5] | [-17.8, +28.9] | +0.0 | [-2.4, +2.5] | [-4.7, +8.7] |
| openvla_libero | gate+full_global OR timer - gate+timer | +8.1 | [+3.6, +12.7] | [-15.2, +23.2] | [-0.8, +10.1] | [-25.8, +23.8] | +2.2 | [-0.5, +4.7] | [-4.4, +6.2] |
| openvla_libero | gate+feat_only_global OR timer - gate+timer | +1.5 | [-3.1, +5.9] | [-19.1, +15.7] | [-4.0, +5.7] | [-19.2, +14.7] | -0.3 | [-2.7, +2.0] | [-6.9, +3.3] |
| openvla_libero | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +1.8 | [-3.6, +7.2] | [-21.7, +20.6] | [-3.6, +7.2] | [-21.7, +20.6] | +0.0 | [-2.4, +2.4] | [-6.9, +4.1] |
| openvla_libero | full_global - feat_only_global | +6.9 | [+5.2, +8.7] | [+4.9, +8.8] | [+2.0, +6.4] | [+2.5, +5.7] | +2.2 | [+0.7, +3.9] | [+0.1, +5.3] |
| openvla_libero | gate+feat_only_global - full_global | -1.1 | [-4.2, +1.9] | [-7.0, +7.0] | [-2.0, +4.2] | [-5.2, +9.8] | -0.3 | [-2.3, +1.6] | [-2.5, +2.4] |
| groot_robocasa | gate+timer - full_global | -6.8 | [-8.5, -5.1] | [-22.9, +11.5] | [-9.0, -5.5] | [-23.1, +10.7] | -0.2 | [-1.0, +0.6] | [-3.1, +3.5] |
| groot_robocasa | gate+full_global OR timer - gate+timer | +7.3 | [+6.2, +8.3] | [-1.9, +15.7] | [+6.1, +8.1] | [+1.1, +13.1] | -0.2 | [-0.8, +0.4] | [-1.7, +1.4] |
| groot_robocasa | gate+feat_only_global OR timer - gate+timer | +5.4 | [+4.4, +6.4] | [-0.1, +10.9] | [+5.6, +7.7] | [+0.5, +12.9] | -0.3 | [-0.9, +0.3] | [-1.3, +1.0] |
| groot_robocasa | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| groot_robocasa | full_global - feat_only_global | +2.8 | [+2.2, +3.5] | [-0.2, +5.6] | [+3.6, +5.2] | [+0.6, +7.8] | +0.1 | [-0.4, +0.6] | [-0.8, +1.1] |
| groot_robocasa | gate+feat_only_global - full_global | -1.4 | [-2.7, +0.0] | [-14.6, +13.7] | [-2.0, +0.8] | [-13.2, +13.6] | -0.5 | [-1.2, +0.2] | [-2.9, +2.9] |
| pi05_robocasa | gate+timer - full_global | -5.6 | [-9.9, -1.1] | [-17.0, +8.6] | [-9.8, -0.9] | [-17.1, +8.7] | +0.5 | [-0.8, +1.9] | [-2.0, +4.5] |
| pi05_robocasa | gate+full_global OR timer - gate+timer | +5.6 | [+1.1, +9.9] | [-8.6, +17.0] | [+0.9, +9.8] | [-8.7, +17.1] | -0.5 | [-1.9, +0.8] | [-4.5, +2.0] |
| pi05_robocasa | gate+feat_only_global OR timer - gate+timer | +6.3 | [+4.6, +8.2] | [+3.6, +9.1] | [+4.1, +8.2] | [+3.2, +8.8] | +0.6 | [+0.2, +1.1] | [+0.2, +1.1] |
| pi05_robocasa | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa | full_global - feat_only_global | +4.6 | [+2.0, +7.4] | [-0.6, +9.5] | [+2.7, +9.4] | [-0.6, +12.7] | +0.2 | [-0.9, +1.3] | [-1.7, +2.1] |
| pi05_robocasa | gate+feat_only_global - full_global | -4.3 | [-9.0, +0.7] | [-19.8, +13.1] | [-10.6, -0.1] | [-21.4, +12.3] | +1.4 | [+0.0, +2.9] | [-2.8, +7.9] |
| pi05_robocasa_multistage | gate+timer - full_global | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | gate+full_global OR timer - gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | gate+feat_only_global OR timer - gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | full_global - feat_only_global | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | gate+feat_only_global - full_global | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |

### Budget 10%

| setting | pair | Δ saved | strat mean | task mean | strat s0 | task s0 | Δ lost | strat mean | task mean |
|---|---|---|---|---|---|---|---|---|---|
| pi0_libero | gate+timer - full_global | +11.3 | [+5.2, +17.3] | [-21.7, +31.9] | [+5.6, +18.1] | [-22.1, +33.2] | +1.6 | [-1.4, +4.8] | [-7.1, +16.4] |
| pi0_libero | gate+full_global OR timer - gate+timer | +0.0 | [+0.0, +0.0] | [-0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [-0.0, +0.0] | [-0.0, +0.0] |
| pi0_libero | gate+feat_only_global OR timer - gate+timer | +2.0 | [-0.4, +4.6] | [-7.2, +11.8] | [+0.0, +0.0] | [+0.0, +0.0] | +0.7 | [-0.8, +2.3] | [-5.5, +4.7] |
| pi0_libero | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +2.7 | [-0.4, +5.9] | [-1.8, +8.9] | [-0.4, +5.9] | [-1.8, +8.9] | +0.3 | [-1.1, +1.6] | [-1.0, +1.4] |
| pi0_libero | full_global - feat_only_global | +3.2 | [-0.3, +6.5] | [-0.9, +5.3] | [-1.0, +8.4] | [-3.5, +7.8] | +1.2 | [-0.7, +3.3] | [-1.5, +5.3] |
| pi0_libero | gate+feat_only_global - full_global | +11.4 | [+6.9, +16.1] | [-13.2, +25.1] | [+2.7, +16.0] | [-26.6, +30.8] | +0.7 | [-1.5, +3.0] | [-3.8, +9.4] |
| openvla_libero | gate+timer - full_global | -12.9 | [-18.2, -8.1] | [-31.9, +11.8] | [-18.3, -8.4] | [-31.1, +10.8] | -3.6 | [-6.7, -0.5] | [-8.4, +3.4] |
| openvla_libero | gate+full_global OR timer - gate+timer | +18.8 | [+14.4, +23.6] | [-0.7, +35.0] | [+16.8, +26.5] | [+1.4, +37.9] | +5.9 | [+2.7, +9.1] | [-0.2, +10.8] |
| openvla_libero | gate+feat_only_global OR timer - gate+timer | +13.0 | [+8.3, +17.9] | [-7.3, +29.7] | [+9.9, +20.2] | [-6.2, +32.8] | +3.0 | [+0.0, +6.1] | [-3.4, +8.2] |
| openvla_libero | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +9.1 | [+6.6, +11.7] | [+3.4, +16.8] | [+6.6, +11.7] | [+3.4, +16.8] | +1.7 | [+0.3, +3.5] | [+0.4, +3.3] |
| openvla_libero | full_global - feat_only_global | +5.4 | [+3.5, +7.4] | [+2.1, +8.4] | [-0.3, +5.6] | [-2.8, +7.4] | +2.1 | [-0.3, +4.5] | [-0.1, +5.0] |
| openvla_libero | gate+feat_only_global - full_global | +0.1 | [-2.8, +2.9] | [-4.0, +5.2] | [-1.5, +5.2] | [-2.4, +6.1] | -0.6 | [-2.9, +1.7] | [-2.2, +1.3] |
| groot_robocasa | gate+timer - full_global | -6.4 | [-7.9, -5.0] | [-18.9, +6.6] | [-8.7, -5.7] | [-19.1, +5.4] | -0.2 | [-1.3, +0.8] | [-4.3, +4.1] |
| groot_robocasa | gate+full_global OR timer - gate+timer | +8.0 | [+6.9, +9.2] | [+0.3, +15.3] | [+5.7, +8.7] | [-5.4, +19.1] | +0.0 | [-0.9, +0.9] | [-2.2, +2.8] |
| groot_robocasa | gate+feat_only_global OR timer - gate+timer | +5.6 | [+4.7, +6.6] | [+1.0, +10.3] | [+4.4, +5.9] | [+1.2, +9.6] | -0.5 | [-1.2, +0.3] | [-1.9, +1.4] |
| groot_robocasa | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| groot_robocasa | full_global - feat_only_global | +7.1 | [+6.3, +7.9] | [+0.6, +13.8] | [+8.5, +10.6] | [+2.1, +17.2] | +0.7 | [-0.0, +1.4] | [-1.6, +3.6] |
| groot_robocasa | gate+feat_only_global - full_global | -0.9 | [-1.9, +0.1] | [-10.5, +8.3] | [-3.5, -1.2] | [-11.7, +6.7] | -0.9 | [-1.6, -0.1] | [-3.8, +3.2] |
| pi05_robocasa | gate+timer - full_global | +2.0 | [-2.9, +7.2] | [-16.4, +20.1] | [-2.3, +8.4] | [-16.1, +21.3] | +2.1 | [+0.2, +4.1] | [-4.4, +11.0] |
| pi05_robocasa | gate+full_global OR timer - gate+timer | +1.0 | [-0.4, +2.3] | [-4.1, +5.7] | [+0.0, +0.0] | [+0.0, +0.0] | -0.7 | [-1.3, -0.1] | [-3.6, +1.3] |
| pi05_robocasa | gate+feat_only_global OR timer - gate+timer | +2.9 | [+1.1, +4.7] | [-3.0, +8.7] | [+0.0, +0.0] | [+0.0, +0.0] | -0.4 | [-1.1, +0.2] | [-3.5, +1.6] |
| pi05_robocasa | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa | full_global - feat_only_global | +2.5 | [-0.3, +5.4] | [-3.2, +8.2] | [-1.3, +5.6] | [-4.8, +8.7] | +0.2 | [-1.2, +1.5] | [-2.2, +2.6] |
| pi05_robocasa | gate+feat_only_global - full_global | -0.1 | [-4.9, +5.3] | [-20.0, +17.9] | [-5.2, +5.8] | [-20.5, +18.5] | +1.7 | [-0.2, +3.7] | [-4.8, +10.6] |
| pi05_robocasa_multistage | gate+timer - full_global | -6.9 | [-12.0, -1.8] | [-25.6, +12.1] | [-8.5, +3.6] | [-17.8, +15.6] | -3.0 | [-8.7, +2.5] | [-14.1, +11.0] |
| pi05_robocasa_multistage | gate+full_global OR timer - gate+timer | +8.1 | [+4.9, +11.4] | [-4.1, +21.0] | [+0.0, +0.0] | [+0.0, +0.0] | +4.4 | [+0.8, +7.7] | [-3.0, +11.9] |
| pi05_robocasa_multistage | gate+feat_only_global OR timer - gate+timer | +1.7 | [-2.9, +6.1] | [-17.7, +16.7] | [-4.6, +9.0] | [-26.3, +25.4] | +1.1 | [-3.6, +5.2] | [-16.2, +6.5] |
| pi05_robocasa_multistage | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +14.8 | [+7.9, +21.6] | [-12.5, +38.3] | [+7.9, +21.6] | [-12.5, +38.3] | +11.5 | [+2.5, +19.7] | [-20.5, +21.5] |
| pi05_robocasa_multistage | full_global - feat_only_global | +13.8 | [+9.9, +17.6] | [+1.4, +22.6] | [+4.4, +15.1] | [+0.4, +19.1] | +7.9 | [+4.1, +12.0] | [+0.8, +23.7] |
| pi05_robocasa_multistage | gate+feat_only_global - full_global | -12.0 | [-18.4, -5.3] | [-35.7, +16.6] | [-14.9, +0.4] | [-34.7, +22.4] | -3.0 | [-7.9, +1.9] | [-13.3, +11.0] |

## Best combination per setting

Among the combined families (gate+timer and the H1 global combinations): highest honest test failure time saved at the 10 % budget (seed mean), and highest AUC20 (optimistic).

| setting | best at 10 % (saved / lost) | runner-up | best AUC20 | runner-up |
|---|---|---|---|---|
| pi0_libero | gate+stac_cumsum_tasknorm_global OR timer (63.9 / 10.9) | gate+stac_cumsum_tasknorm_global (63.9 / 10.9) | gate+feat_only_global OR timer (58.3) | gate+stac_cumsum_tasknorm_global OR timer (58.1) |
| openvla_libero | gate+full_global OR timer (45.0 / 12.8) | gate+full_global (45.0 / 12.8) | gate+feat_only_global OR timer (32.5) | gate+feat_only_global (32.1) |
| groot_robocasa | gate+full_global OR timer (57.6 / 10.3) | gate+full_global (57.6 / 10.3) | gate+full_global OR timer (51.1) | gate+full_global (51.0) |
| pi05_robocasa | gate+stac_cumsum_global OR timer (48.3 / 10.7) | gate+feat_only_global OR timer (47.8 / 9.9) | gate+stac_cumsum_global OR timer (45.2) | gate+full_global OR timer (44.5) |
| pi05_robocasa_multistage | stac_cumsum_tasknorm_global OR timer (53.7 / 22.1) | gate+stac_cumsum_tasknorm_global OR timer (53.7 / 22.1) | gate+stac_cumsum_tasknorm_global OR timer (38.7) | gate+stac_cumsum_tasknorm_global (36.3) |

## Cross-setting tables (all rules)

### 10 % budget

| rule | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| timer | 16.3 (5.2) | 21.0 (10.8) | 33.1 (9.5) | 36.2 (8.0) | 28.5 (9.0) |
| task_gate | 52.3 (8.7) | 17.5 (4.5) | 43.3 (9.7) | 31.3 (9.1) | 33.9 (10.7) |
| gate+timer | 61.2 (10.7) | 26.2 (6.9) | 49.6 (10.3) | 44.9 (10.4) | 38.9 (10.7) |
| full_global | 49.9 ± 3.7 (9.0 ± 0.5) | 39.2 ± 2.0 (10.5 ± 1.1) | 56.0 ± 0.7 (10.5 ± 0.1) | 42.9 ± 1.5 (8.3 ± 0.1) | 45.8 ± 8.6 (13.7 ± 5.9) |
| gate+full_global | 59.9 ± 0.6 (10.6 ± 1.0) | 45.0 ± 2.7 (12.8 ± 1.5) | 57.6 ± 0.8 (10.3 ± 0.3) | 44.9 ± 0.7 (9.7 ± 0.2) | 45.8 ± 8.6 (13.7 ± 5.9) |
| full_global OR timer | 49.9 ± 3.7 (9.0 ± 0.5) | 39.2 ± 2.0 (10.5 ± 1.1) | 56.0 ± 0.7 (10.5 ± 0.1) | 42.9 ± 1.5 (8.3 ± 0.1) | 47.9 ± 7.3 (15.0 ± 5.0) |
| gate+full_global OR timer | 61.2 ± 0.0 (10.7 ± 0.0) | 45.0 ± 2.7 (12.8 ± 1.5) | 57.6 ± 0.8 (10.3 ± 0.3) | 45.9 ± 1.7 (9.7 ± 1.2) | 47.0 ± 8.4 (15.0 ± 5.0) |
| feat_only_global | 46.8 ± 3.9 (7.8 ± 0.7) | 33.8 ± 6.5 (8.4 ± 0.7) | 48.9 ± 1.5 (9.9 ± 0.3) | 40.4 ± 2.0 (8.1 ± 0.9) | 32.0 ± 1.3 (5.7 ± 2.2) |
| gate+feat_only_global | 61.4 ± 2.5 (9.7 ± 0.9) | 39.3 ± 4.2 (10.0 ± 0.5) | 55.1 ± 1.1 (9.6 ± 0.3) | 42.8 ± 1.2 (9.9 ± 0.1) | 33.9 ± 0.0 (10.7 ± 0.0) |
| feat_only_global OR timer | 47.6 ± 5.3 (9.3 ± 3.1) | 33.8 ± 6.5 (8.4 ± 0.7) | 48.9 ± 1.5 (9.9 ± 0.3) | 41.8 ± 0.8 (7.1 ± 1.8) | 40.3 ± 2.0 (10.1 ± 3.8) |
| gate+feat_only_global OR timer | 63.3 ± 2.1 (11.4 ± 1.5) | 39.3 ± 4.2 (10.0 ± 0.5) | 55.2 ± 1.0 (9.8 ± 0.3) | 47.8 ± 2.6 (9.9 ± 1.3) | 40.6 ± 1.5 (11.7 ± 0.9) |
| stac_cumsum_global | 34.6 (9.8) | 12.3 (4.9) | 37.5 (8.7) | 39.5 (7.1) | 31.8 (6.6) |
| gate+stac_cumsum_global | 63.3 (11.5) | 25.7 (8.0) | 49.2 (9.5) | 43.4 (9.7) | 33.9 (10.7) |
| stac_cumsum_global OR timer | 35.9 (11.7) | 19.0 (8.3) | 37.5 (8.7) | 41.1 (5.6) | 40.2 (11.5) |
| gate+stac_cumsum_global OR timer | 63.3 (11.5) | 32.7 (10.1) | 50.9 (9.5) | 48.3 (10.7) | 38.9 (10.7) |
| stac_cumsum_tasknorm_global | 35.5 (10.7) | 17.8 (7.3) | 33.6 (9.1) | 40.7 (8.0) | 53.7 (22.1) |
| gate+stac_cumsum_tasknorm_global | 63.9 (10.9) | 30.0 (6.9) | 46.5 (9.8) | 44.7 (10.4) | 53.7 (22.1) |
| stac_cumsum_tasknorm_global OR timer | 36.6 (12.6) | 21.4 (6.9) | 33.6 (9.1) | 40.7 (8.0) | 53.7 (22.1) |
| gate+stac_cumsum_tasknorm_global OR timer | 63.9 (10.9) | 35.3 (8.7) | 49.6 (10.3) | 44.9 (10.4) | 53.7 (22.1) |
| full_pertask (v1) | never* | never* | 36.2 ± 0.1 (6.2 ± 0.6) | never* | 45.8 ± 8.6 (13.7 ± 5.9) |
| feat_only_pertask (v1) | never* | never* | 37.1 ± 1.0 (9.1 ± 0.3) | never* | 32.0 ± 1.3 (5.7 ± 2.2) |
| gate+feat_only_pertask (v1) | 52.3 ± 0.0 (8.7 ± 0.0) | 17.5 ± 0.0 (4.5 ± 0.0) | 44.8 ± 0.9 (8.1 ± 0.5) | 31.3 ± 0.0 (9.1 ± 0.0) | 33.9 ± 0.0 (10.7 ± 0.0) |
| feat_only_pertask OR timer (v1) | 16.3 ± 0.0 (5.2 ± 0.0) | 21.0 ± 0.0 (10.8 ± 0.0) | 38.0 ± 1.0 (8.1 ± 0.5) | 36.2 ± 0.0 (8.0 ± 0.0) | 40.3 ± 2.0 (10.1 ± 3.8) |
| stac_cumsum_pertask (v1) | never* | never* | 32.0 (7.5) | never* | 31.8 (6.6) |
| gate+stac_cumsum_pertask (v1) | 52.3 (8.7) | 17.5 (4.5) | 43.3 (9.7) | 31.3 (9.1) | 33.9 (10.7) |
| stac_cumsum_pertask OR timer (v1) | 16.3 (5.2) | 21.0 (10.8) | 35.1 (7.1) | 36.2 (8.0) | 40.2 (11.5) |

### 5 % budget

| rule | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| timer | 9.6 (2.2) | 9.1 (2.8) | 24.8 (5.0) | 21.9 (2.4) | never* |
| task_gate | 39.3 (0.8) | 17.5 (4.5) | 29.4 (4.7) | 18.7 (4.3) | off° (0 / 0) |
| gate+timer | 48.9 (3.0) | 17.5 (4.5) | 33.2 (4.9) | 28.6 (4.5) | off° (0 / 0) |
| full_global | 39.3 ± 3.0 (6.7 ± 0.6) | 20.1 ± 2.7 (4.5 ± 0.3) | 40.0 ± 0.7 (5.0 ± 0.3) | 34.2 ± 1.2 (3.9 ± 0.6) | never* |
| gate+full_global | 56.6 ± 0.4 (6.8 ± 0.5) | 25.4 ± 4.1 (6.4 ± 1.4) | 40.5 ± 0.3 (4.6 ± 0.0) | 34.2 ± 1.2 (3.9 ± 0.6) | off° (0 / 0) |
| full_global OR timer | 39.3 ± 3.0 (6.7 ± 0.6) | 22.8 ± 1.1 (5.9 ± 0.9) | 40.0 ± 0.7 (5.0 ± 0.3) | 34.2 ± 1.2 (3.9 ± 0.6) | off° (0 / 0) |
| gate+full_global OR timer | 56.6 ± 0.4 (6.8 ± 0.5) | 25.5 ± 3.9 (6.7 ± 1.1) | 40.5 ± 0.3 (4.6 ± 0.0) | 34.2 ± 1.2 (3.9 ± 0.6) | off° (0 / 0) |
| feat_only_global | 34.8 ± 4.7 (3.8 ± 0.7) | 13.1 ± 2.7 (2.3 ± 0.7) | 37.2 ± 1.3 (4.9 ± 0.4) | 29.6 ± 1.4 (3.7 ± 0.8) | never* |
| gate+feat_only_global | 55.0 ± 1.5 (4.4 ± 1.0) | 19.0 ± 2.4 (4.2 ± 0.7) | 38.6 ± 1.5 (4.5 ± 0.2) | 29.9 ± 1.8 (5.4 ± 0.2) | off° (0 / 0) |
| feat_only_global OR timer | 34.8 ± 4.7 (3.8 ± 0.7) | 15.2 ± 4.5 (3.0 ± 1.9) | 37.2 ± 1.3 (4.9 ± 0.4) | 32.1 ± 0.3 (3.7 ± 0.3) | off° (0 / 0) |
| gate+feat_only_global OR timer | 56.3 ± 2.2 (4.1 ± 0.5) | 19.0 ± 2.4 (4.2 ± 0.7) | 38.6 ± 1.5 (4.5 ± 0.2) | 34.9 ± 0.6 (5.1 ± 0.2) | off° (0 / 0) |
| stac_cumsum_global | 27.4 (4.9) | 9.3 (3.5) | 28.7 (4.9) | 29.9 (3.4) | never* |
| gate+stac_cumsum_global | 54.8 (5.7) | 15.1 (5.6) | 32.3 (4.3) | 26.5 (5.1) | off° (0 / 0) |
| stac_cumsum_global OR timer | 27.4 (4.9) | 9.3 (3.5) | 28.7 (4.9) | 30.3 (3.1) | off° (0 / 0) |
| gate+stac_cumsum_global OR timer | 57.0 (4.9) | 15.1 (5.6) | 34.9 (4.3) | 32.2 (4.8) | off° (0 / 0) |
| stac_cumsum_tasknorm_global | 29.0 (6.3) | 13.4 (2.4) | 22.0 (5.1) | 28.1 (3.9) | never* |
| gate+stac_cumsum_tasknorm_global | 56.6 (7.1) | 19.3 (4.5) | 29.4 (4.7) | 28.1 (3.9) | off° (0 / 0) |
| stac_cumsum_tasknorm_global OR timer | 29.0 (6.3) | 13.4 (2.4) | 24.8 (5.0) | 29.3 (3.7) | off° (0 / 0) |
| gate+stac_cumsum_tasknorm_global OR timer | 56.9 (4.1) | 19.3 (4.5) | 33.2 (4.9) | 28.6 (4.5) | off° (0 / 0) |
| full_pertask (v1) | never* | never* | never* | never* | never* |
| feat_only_pertask (v1) | never* | never* | never* | never* | never* |
| gate+feat_only_pertask (v1) | 39.3 ± 0.0 (0.8 ± 0.0) | 17.5 ± 0.0 (4.5 ± 0.0) | 29.4 ± 0.0 (4.7 ± 0.0) | 18.7 ± 0.0 (4.3 ± 0.0) | off° (0 / 0) |
| feat_only_pertask OR timer (v1) | 9.6 ± 0.0 (2.2 ± 0.0) | 9.1 ± 0.0 (2.8 ± 0.0) | 24.8 ± 0.0 (5.0 ± 0.0) | 21.9 ± 0.0 (2.4 ± 0.0) | off° (0 / 0) |
| stac_cumsum_pertask (v1) | never* | never* | never* | never* | never* |
| gate+stac_cumsum_pertask (v1) | 39.3 (0.8) | 17.5 (4.5) | 29.4 (4.7) | 18.7 (4.3) | off° (0 / 0) |
| stac_cumsum_pertask OR timer (v1) | 9.6 (2.2) | 9.1 (2.8) | 24.8 (5.0) | 21.9 (2.4) | off° (0 / 0) |

### Sensitivity: in-sample val selection, 10 % budget

| rule | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| timer | 18.7 (11.2) | 26.1 (14.6) | 33.1 (9.5) | 39.2 (10.9) | 28.5 (9.0) |
| task_gate | 52.3 (8.7) | 17.5 (4.5) | 43.3 (9.7) | 31.3 (9.1) | 33.9 (10.7) |
| gate+timer | 65.2 (13.4) | 29.5 (10.1) | 50.5 (10.9) | 49.8 (11.7) | 45.1 (13.1) |
| full_global | 49.9 ± 3.7 (9.0 ± 0.5) | 39.2 ± 2.0 (10.5 ± 1.1) | 56.0 ± 0.7 (10.5 ± 0.1) | 42.9 ± 1.5 (8.3 ± 0.1) | 46.0 ± 2.4 (14.5 ± 2.6) |
| gate+full_global | 66.9 ± 0.2 (13.5 ± 0.4) | 52.2 ± 2.7 (15.2 ± 1.2) | 60.0 ± 1.2 (11.2 ± 0.6) | 45.4 ± 0.6 (10.5 ± 0.2) | 46.0 ± 2.4 (14.5 ± 2.6) |
| full_global OR timer | 52.3 ± 3.8 (14.8 ± 0.5) | 39.2 ± 2.0 (10.5 ± 1.1) | 56.0 ± 0.7 (10.5 ± 0.1) | 45.4 ± 0.8 (10.3 ± 0.4) | 46.4 ± 1.5 (14.5 ± 0.9) |
| gate+full_global OR timer | 66.9 ± 0.2 (13.5 ± 0.4) | 52.2 ± 2.7 (15.2 ± 1.2) | 60.0 ± 1.2 (11.2 ± 0.6) | 52.0 ± 0.4 (12.1 ± 0.2) | 46.5 ± 1.2 (13.7 ± 0.5) |
| feat_only_global | 46.8 ± 3.9 (7.8 ± 0.7) | 33.8 ± 6.5 (8.4 ± 0.7) | 48.9 ± 1.5 (9.9 ± 0.3) | 40.4 ± 2.0 (8.1 ± 0.9) | 45.5 ± 3.3 (12.6 ± 2.9) |
| gate+feat_only_global | 64.9 ± 1.3 (12.1 ± 0.6) | 48.0 ± 5.6 (13.4 ± 1.6) | 57.2 ± 0.9 (10.6 ± 0.1) | 43.7 ± 1.2 (10.7 ± 0.1) | 45.5 ± 3.3 (12.6 ± 2.9) |
| feat_only_global OR timer | 48.9 ± 5.7 (11.7 ± 3.8) | 33.8 ± 6.5 (8.4 ± 0.7) | 48.9 ± 1.5 (9.9 ± 0.3) | 46.4 ± 0.2 (10.4 ± 0.8) | 46.4 ± 2.0 (12.8 ± 2.5) |
| gate+feat_only_global OR timer | 66.1 ± 2.1 (11.8 ± 0.2) | 48.0 ± 5.6 (13.4 ± 1.6) | 57.9 ± 0.9 (11.4 ± 0.3) | 51.9 ± 0.6 (12.2 ± 0.1) | 46.2 ± 2.0 (13.9 ± 1.4) |
| stac_cumsum_global | 34.6 (9.8) | 12.3 (4.9) | 37.5 (8.7) | 39.5 (7.1) | 47.9 (13.9) |
| gate+stac_cumsum_global | 64.9 (13.4) | 30.7 (11.1) | 50.9 (10.4) | 44.2 (10.5) | 47.9 (13.9) |
| stac_cumsum_global OR timer | 39.8 (14.8) | 24.2 (10.8) | 37.5 (8.7) | 46.0 (9.8) | 47.9 (13.9) |
| gate+stac_cumsum_global OR timer | 67.3 (12.3) | 35.1 (12.5) | 54.0 (10.7) | 52.1 (11.9) | 47.9 (13.9) |
| stac_cumsum_tasknorm_global | 35.5 (10.7) | 17.8 (7.3) | 33.6 (9.1) | 40.7 (8.0) | 47.6 (16.4) |
| gate+stac_cumsum_tasknorm_global | 66.9 (14.5) | 34.5 (11.8) | 48.6 (10.8) | 44.7 (10.4) | 47.6 (16.4) |
| stac_cumsum_tasknorm_global OR timer | 39.8 (15.3) | 29.2 (14.6) | 38.2 (10.9) | 44.5 (9.9) | 47.6 (16.4) |
| gate+stac_cumsum_tasknorm_global OR timer | 67.5 (11.7) | 41.6 (13.5) | 51.7 (10.7) | 50.4 (12.0) | 47.6 (16.4) |

### AUC20 (optimistic)

| rule | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| timer | 15.5 | 15.5 | 27.7 | 31.0 | 21.3 |
| task_gate | 47.5 | 15.6 | 38.6 | 23.5 | 21.7 |
| gate+timer | 55.1 | 24.5 | 44.0 | 38.9 | 30.9 |
| full_global | 39.5 | 26.5 | 44.6 | 38.5 | 22.6 |
| gate+full_global | 56.3 | 31.1 | 51.0 | 43.2 | 27.9 |
| full_global OR timer | 40.2 | 28.3 | 45.5 | 40.1 | 28.7 |
| gate+full_global OR timer | 57.3 | 31.7 | 51.1 | 44.5 | 32.0 |
| feat_only_global | 41.6 | 27.0 | 39.7 | 35.0 | 27.9 |
| gate+feat_only_global | 57.6 | 32.1 | 49.1 | 41.3 | 30.4 |
| feat_only_global OR timer | 41.9 | 28.4 | 40.4 | 39.0 | 30.9 |
| gate+feat_only_global OR timer | 58.3 | 32.5 | 49.3 | 44.4 | 34.2 |
| stac_cumsum_global | 27.4 | 14.2 | 32.3 | 35.3 | 26.2 |
| gate+stac_cumsum_global | 54.8 | 23.4 | 44.4 | 42.5 | 28.6 |
| stac_cumsum_global OR timer | 29.3 | 18.1 | 34.1 | 39.0 | 30.3 |
| gate+stac_cumsum_global OR timer | 57.7 | 26.0 | 46.4 | 45.2 | 33.0 |
| stac_cumsum_tasknorm_global | 28.7 | 17.2 | 26.1 | 35.1 | 26.1 |
| gate+stac_cumsum_tasknorm_global | 56.2 | 26.6 | 41.8 | 42.0 | 36.3 |
| stac_cumsum_tasknorm_global OR timer | 29.9 | 21.0 | 30.5 | 37.8 | 32.1 |
| gate+stac_cumsum_tasknorm_global OR timer | 58.1 | 29.2 | 44.6 | 43.3 | 38.7 |
| full_pertask | 16.8 | 10.5 | 31.5 | 13.8 | 22.6 |
| feat_only_pertask | 18.7 | 10.3 | 27.5 | 15.2 | 27.9 |
| gate+feat_only_pertask | 48.8 | 19.4 | 43.6 | 29.0 | 31.1 |
| feat_only_pertask OR timer | 25.7 | 17.4 | 33.1 | 33.2 | 30.9 |
| stac_cumsum_pertask | 15.0 | 6.3 | 26.8 | 17.0 | 26.2 |
| gate+stac_cumsum_pertask | 48.8 | 17.0 | 43.1 | 30.2 | 28.6 |
| stac_cumsum_pertask OR timer | 22.4 | 15.5 | 32.1 | 33.4 | 30.3 |

## pi0_libero: per-rule detail (test %, val-selected)

| rule | B=5%: lost | saved | caught | total | B=10%: lost | saved | caught | total | params 5% / 10% (per seed) |
|---|---|---|---|---|---|---|---|---|---|
| timer | 2.2 | 9.6 | 36.6 | 4.1 | 5.2 | 16.3 | 43.3 | 7.1 | timer a=0.01 / timer a=0.05 |
| task_gate | 0.8 | 39.3 | 35.1 | 16.4 | 8.7 | 52.3 | 50.7 | 26.4 | gate c=0.911765 (k=1.0) / gate c=0.411765 (k=2.0) |
| gate+timer | 3.0 | 48.9 | 71.6 | 20.5 | 10.7 | 61.2 | 85.8 | 30.1 | gate c=0.911765 (k=1.0) + timer a=0.01 / gate c=0.411765 (k=2.0) + timer a=0.01 |
| full_global | 6.7 ± 0.6 | 39.3 ± 3.0 | 74.9 ± 3.5 | 16.9 ± 1.1 | 9.0 ± 0.5 | 49.9 ± 3.7 | 81.1 ± 1.6 | 21.9 ± 1.5 | det a=0.05; det a=0.05; det a=0.05 / det a=0.1; det a=0.1; det a=0.1 |
| gate+full_global | 6.8 ± 0.5 | 56.6 ± 0.4 | 76.1 ± 1.5 | 24.3 ± 0.2 | 10.6 ± 1.0 | 59.9 ± 0.6 | 80.6 ± 2.0 | 29.7 ± 0.3 | gate c=0.911765 (k=1.0) + det a=0.05; gate c=0.911765 (k=1.0) + det a=0.05; gate c=0.911765 (k=1.0) + det a=0.05 / gate c=0.411765 (k=2.0) + det a=0.01; gate c=0.411765 (k=2.0) + det a=0.01; gate c=0.411765 (k=2.0) + det a=0.01 |
| full_global OR timer | 6.7 ± 0.6 | 39.3 ± 3.0 | 74.9 ± 3.5 | 16.9 ± 1.1 | 9.0 ± 0.5 | 49.9 ± 3.7 | 81.1 ± 1.6 | 21.9 ± 1.5 | det a=0.05; det a=0.05; det a=0.05 / det a=0.1; det a=0.1; det a=0.1 |
| gate+full_global OR timer | 6.8 ± 0.5 | 56.6 ± 0.4 | 76.1 ± 1.5 | 24.3 ± 0.2 | 10.7 ± 0.0 | 61.2 ± 0.0 | 85.8 ± 0.0 | 30.1 ± 0.0 | gate c=0.911765 (k=1.0) + det a=0.05; gate c=0.911765 (k=1.0) + det a=0.05; gate c=0.911765 (k=1.0) + det a=0.05 / gate c=0.411765 (k=2.0) + timer a=0.01; gate c=0.411765 (k=2.0) + timer a=0.01; gate c=0.411765 (k=2.0) + timer a=0.01 |
| feat_only_global | 3.8 ± 0.7 | 34.8 ± 4.7 | 60.7 ± 4.6 | 15.3 ± 1.8 | 7.8 ± 0.7 | 46.8 ± 3.9 | 69.9 ± 3.5 | 21.6 ± 1.8 | det a=0.05; det a=0.05; det a=0.05 / det a=0.1; det a=0.1; det a=0.1 |
| gate+feat_only_global | 4.4 ± 1.0 | 55.0 ± 1.5 | 66.7 ± 1.9 | 24.0 ± 0.6 | 9.7 ± 0.9 | 61.4 ± 2.5 | 71.4 ± 3.7 | 29.8 ± 1.5 | gate c=0.911765 (k=1.0) + det a=0.05; gate c=0.911765 (k=1.0) + det a=0.05; gate c=0.911765 (k=1.0) + det a=0.05 / gate c=0.411765 (k=2.0) + det a=0.01; gate c=0.911765 (k=1.0) + det a=0.1; gate c=0.411765 (k=2.0) + det a=0.01 |
| feat_only_global OR timer | 3.8 ± 0.7 | 34.8 ± 4.7 | 60.7 ± 4.6 | 15.3 ± 1.8 | 9.3 ± 3.1 | 47.6 ± 5.3 | 71.9 ± 6.9 | 21.9 ± 2.4 | det a=0.05; det a=0.05; det a=0.05 / det a=0.1; det a=0.075 + timer a=0.075; det a=0.1 |
| gate+feat_only_global OR timer | 4.1 ± 0.5 | 56.3 ± 2.2 | 70.9 ± 5.9 | 24.3 ± 0.8 | 11.4 ± 1.5 | 63.3 ± 2.1 | 79.9 ± 6.4 | 30.4 ± 0.9 | gate c=0.911765 (k=1.0) + det a=0.05; gate c=0.911765 (k=1.0) + det a=0.05; gate c=0.911765 (k=1.0) + det a=0.005 + timer a=0.005 / gate c=0.411765 (k=2.0) + timer a=0.01; gate c=0.911765 (k=1.0) + det a=0.075 + timer a=0.075; gate c=0.411765 (k=2.0) + det a=0.01 |
| stac_cumsum_global | 4.9 | 27.4 | 57.5 | 12.3 | 9.8 | 34.6 | 65.7 | 16.3 | det a=0.05 / det a=0.1 |
| gate+stac_cumsum_global | 5.7 | 54.8 | 65.7 | 23.9 | 11.5 | 63.3 | 74.6 | 31.5 | gate c=0.911765 (k=1.0) + det a=0.05 / gate c=0.411765 (k=2.0) + det a=0.01 |
| stac_cumsum_global OR timer | 4.9 | 27.4 | 57.5 | 12.3 | 11.7 | 35.9 | 73.1 | 16.5 | det a=0.05 / det a=0.075 + timer a=0.075 |
| gate+stac_cumsum_global OR timer | 4.9 | 57.0 | 77.6 | 24.4 | 11.5 | 63.3 | 74.6 | 31.5 | gate c=0.911765 (k=1.0) + det a=0.005 + timer a=0.005 / gate c=0.411765 (k=2.0) + det a=0.01 |
| stac_cumsum_tasknorm_global | 6.3 | 29.0 | 61.2 | 13.2 | 10.7 | 35.5 | 65.7 | 16.7 | det a=0.05 / det a=0.1 |
| gate+stac_cumsum_tasknorm_global | 7.1 | 56.6 | 68.7 | 24.9 | 10.9 | 63.9 | 76.1 | 31.6 | gate c=0.911765 (k=1.0) + det a=0.05 / gate c=0.411765 (k=2.0) + det a=0.01 |
| stac_cumsum_tasknorm_global OR timer | 6.3 | 29.0 | 61.2 | 13.2 | 12.6 | 36.6 | 73.1 | 17.0 | det a=0.05 / det a=0.075 + timer a=0.075 |
| gate+stac_cumsum_tasknorm_global OR timer | 4.1 | 56.9 | 77.6 | 24.2 | 10.9 | 63.9 | 76.1 | 31.6 | gate c=0.911765 (k=1.0) + det a=0.005 + timer a=0.005 / gate c=0.411765 (k=2.0) + det a=0.01 |
| full_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| feat_only_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| gate+feat_only_pertask | 0.8 ± 0.0 | 39.3 ± 0.0 | 35.1 ± 0.0 | 16.4 ± 0.0 | 8.7 ± 0.0 | 52.3 ± 0.0 | 50.7 ± 0.0 | 26.4 ± 0.0 | gate c=0.911765 (k=1.0); gate c=0.911765 (k=1.0); gate c=0.911765 (k=1.0) / gate c=0.411765 (k=2.0); gate c=0.411765 (k=2.0); gate c=0.411765 (k=2.0) |
| feat_only_pertask OR timer | 2.2 ± 0.0 | 9.6 ± 0.0 | 36.6 ± 0.0 | 4.1 ± 0.0 | 5.2 ± 0.0 | 16.3 ± 0.0 | 43.3 ± 0.0 | 7.1 ± 0.0 | timer a=0.01; timer a=0.01; timer a=0.01 / timer a=0.05; timer a=0.05; timer a=0.05 |
| stac_cumsum_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible / none feasible |
| gate+stac_cumsum_pertask | 0.8 | 39.3 | 35.1 | 16.4 | 8.7 | 52.3 | 50.7 | 26.4 | gate c=0.911765 (k=1.0) / gate c=0.411765 (k=2.0) |
| stac_cumsum_pertask OR timer | 2.2 | 9.6 | 36.6 | 4.1 | 5.2 | 16.3 | 43.3 | 7.1 | timer a=0.01 / timer a=0.05 |

## openvla_libero: per-rule detail (test %, val-selected)

| rule | B=5%: lost | saved | caught | total | B=10%: lost | saved | caught | total | params 5% / 10% (per seed) |
|---|---|---|---|---|---|---|---|---|---|
| timer | 2.8 | 9.1 | 100.0 | 5.5 | 10.8 | 21.0 | 100.0 | 13.1 | timer a=0.01 / timer a=0.1 |
| task_gate | 4.5 | 17.5 | 17.5 | 12.9 | 4.5 | 17.5 | 17.5 | 12.9 | gate c=0.735294 (k=1.0) / gate c=0.735294 (k=1.0) |
| gate+timer | 4.5 | 17.5 | 17.5 | 12.9 | 6.9 | 26.2 | 100.0 | 18.2 | gate c=0.735294 (k=1.0) / gate c=0.735294 (k=1.0) + timer a=0.01 |
| full_global | 4.5 ± 0.3 | 20.1 ± 2.7 | 81.0 ± 9.1 | 12.3 ± 1.5 | 10.5 ± 1.1 | 39.2 ± 2.0 | 93.1 ± 2.6 | 24.7 ± 1.7 | det a=0.01; det a=0.01; det a=0.01 / det a=0.1; det a=0.1; det a=0.1 |
| gate+full_global | 6.4 ± 1.4 | 25.4 ± 4.1 | 81.9 ± 9.7 | 16.7 ± 2.5 | 12.8 ± 1.5 | 45.0 ± 2.7 | 93.2 ± 2.3 | 29.4 ± 2.0 | gate c=0.742857 (k=0.4) + det a=0.01; gate c=0.742857 (k=0.4) + det a=0.01; gate c=0.742857 (k=0.4) + det a=0.01 / gate c=0.742857 (k=0.4) + det a=0.1; gate c=0.742857 (k=0.4) + det a=0.1; gate c=0.742857 (k=0.4) + det a=0.1 |
| full_global OR timer | 5.9 ± 0.9 | 22.8 ± 1.1 | 96.4 ± 6.3 | 14.0 ± 0.6 | 10.5 ± 1.1 | 39.2 ± 2.0 | 93.1 ± 2.6 | 24.7 ± 1.7 | det a=0.005 + timer a=0.005; det a=0.01; det a=0.005 + timer a=0.005 / det a=0.1; det a=0.1; det a=0.1 |
| gate+full_global OR timer | 6.7 ± 1.1 | 25.5 ± 3.9 | 91.4 ± 8.5 | 16.4 ± 2.8 | 12.8 ± 1.5 | 45.0 ± 2.7 | 93.2 ± 2.3 | 29.4 ± 2.0 | det a=0.005 + timer a=0.005; gate c=0.742857 (k=0.4) + det a=0.01; gate c=0.742857 (k=0.4) + det a=0.01 / gate c=0.742857 (k=0.4) + det a=0.1; gate c=0.742857 (k=0.4) + det a=0.1; gate c=0.742857 (k=0.4) + det a=0.1 |
| feat_only_global | 2.3 ± 0.7 | 13.1 ± 2.7 | 38.5 ± 6.4 | 7.9 ± 1.7 | 8.4 ± 0.7 | 33.8 ± 6.5 | 75.9 ± 14.1 | 21.0 ± 3.8 | det a=0.01; det a=0.01; det a=0.01 / det a=0.1; det a=0.1; det a=0.1 |
| gate+feat_only_global | 4.2 ± 0.7 | 19.0 ± 2.4 | 42.6 ± 5.0 | 12.6 ± 1.4 | 10.0 ± 0.5 | 39.3 ± 4.2 | 78.8 ± 9.7 | 25.4 ± 2.5 | gate c=0.742857 (k=0.4) + det a=0.01; gate c=0.742857 (k=0.4) + det a=0.01; gate c=0.742857 (k=0.4) + det a=0.01 / gate c=0.742857 (k=0.4) + det a=0.1; gate c=0.742857 (k=0.4) + det a=0.1; gate c=0.742857 (k=0.4) + det a=0.1 |
| feat_only_global OR timer | 3.0 ± 1.9 | 15.2 ± 4.5 | 59.0 ± 36.1 | 9.2 ± 2.8 | 8.4 ± 0.7 | 33.8 ± 6.5 | 75.9 ± 14.1 | 21.0 ± 3.8 | det a=0.005 + timer a=0.005; det a=0.01; det a=0.01 / det a=0.1; det a=0.1; det a=0.1 |
| gate+feat_only_global OR timer | 4.2 ± 0.7 | 19.0 ± 2.4 | 42.6 ± 5.0 | 12.6 ± 1.4 | 10.0 ± 0.5 | 39.3 ± 4.2 | 78.8 ± 9.7 | 25.4 ± 2.5 | gate c=0.742857 (k=0.4) + det a=0.01; gate c=0.742857 (k=0.4) + det a=0.01; gate c=0.742857 (k=0.4) + det a=0.01 / gate c=0.742857 (k=0.4) + det a=0.1; gate c=0.742857 (k=0.4) + det a=0.1; gate c=0.742857 (k=0.4) + det a=0.1 |
| stac_cumsum_global | 3.5 | 9.3 | 32.1 | 5.7 | 4.9 | 12.3 | 38.7 | 7.7 | det a=0.01 / det a=0.1 |
| gate+stac_cumsum_global | 5.6 | 15.1 | 35.4 | 10.4 | 8.0 | 25.7 | 44.8 | 18.1 | gate c=0.742857 (k=0.4) + det a=0.01 / gate c=0.735294 (k=1.0) + det a=0.01 |
| stac_cumsum_global OR timer | 3.5 | 9.3 | 32.1 | 5.7 | 8.3 | 19.0 | 100.0 | 11.7 | det a=0.01 / det a=0.05 + timer a=0.05 |
| gate+stac_cumsum_global OR timer | 5.6 | 15.1 | 35.4 | 10.4 | 10.1 | 32.7 | 100.0 | 22.3 | gate c=0.742857 (k=0.4) + det a=0.01 / gate c=0.735294 (k=1.0) + det a=0.005 + timer a=0.005 |
| stac_cumsum_tasknorm_global | 2.4 | 13.4 | 36.8 | 7.8 | 7.3 | 17.8 | 46.2 | 11.0 | det a=0.01 / det a=0.1 |
| gate+stac_cumsum_tasknorm_global | 4.5 | 19.3 | 40.1 | 12.6 | 6.9 | 30.0 | 50.5 | 20.3 | gate c=0.742857 (k=0.4) + det a=0.01 / gate c=0.735294 (k=1.0) + det a=0.01 |
| stac_cumsum_tasknorm_global OR timer | 2.4 | 13.4 | 36.8 | 7.8 | 6.9 | 21.4 | 100.0 | 12.9 | det a=0.01 / det a=0.05 + timer a=0.05 |
| gate+stac_cumsum_tasknorm_global OR timer | 4.5 | 19.3 | 40.1 | 12.6 | 8.7 | 35.3 | 100.0 | 23.6 | gate c=0.742857 (k=0.4) + det a=0.01 / gate c=0.735294 (k=1.0) + det a=0.005 + timer a=0.005 |
| full_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| feat_only_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| gate+feat_only_pertask | 4.5 ± 0.0 | 17.5 ± 0.0 | 17.5 ± 0.0 | 12.9 ± 0.0 | 4.5 ± 0.0 | 17.5 ± 0.0 | 17.5 ± 0.0 | 12.9 ± 0.0 | gate c=0.735294 (k=1.0); gate c=0.735294 (k=1.0); gate c=0.735294 (k=1.0) / gate c=0.735294 (k=1.0); gate c=0.735294 (k=1.0); gate c=0.735294 (k=1.0) |
| feat_only_pertask OR timer | 2.8 ± 0.0 | 9.1 ± 0.0 | 100.0 ± 0.0 | 5.5 ± 0.0 | 10.8 ± 0.0 | 21.0 ± 0.0 | 100.0 ± 0.0 | 13.1 ± 0.0 | timer a=0.01; timer a=0.01; timer a=0.01 / timer a=0.1; timer a=0.1; timer a=0.1 |
| stac_cumsum_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible / none feasible |
| gate+stac_cumsum_pertask | 4.5 | 17.5 | 17.5 | 12.9 | 4.5 | 17.5 | 17.5 | 12.9 | gate c=0.735294 (k=1.0) / gate c=0.735294 (k=1.0) |
| stac_cumsum_pertask OR timer | 2.8 | 9.1 | 100.0 | 5.5 | 10.8 | 21.0 | 100.0 | 13.1 | timer a=0.01 / timer a=0.1 |

## groot_robocasa: per-rule detail (test %, val-selected)

| rule | B=5%: lost | saved | caught | total | B=10%: lost | saved | caught | total | params 5% / 10% (per seed) |
|---|---|---|---|---|---|---|---|---|---|
| timer | 5.0 | 24.8 | 93.0 | 15.1 | 9.5 | 33.1 | 93.0 | 20.5 | timer a=0.05 / timer a=0.1 |
| task_gate | 4.7 | 29.4 | 29.4 | 19.6 | 9.7 | 43.3 | 43.3 | 31.2 | gate c=0.683824 (k=3.0) / gate c=0.558824 (k=4.8) |
| gate+timer | 4.9 | 33.2 | 93.0 | 21.1 | 10.3 | 49.6 | 93.0 | 32.4 | gate c=0.816176 (k=2.0) + timer a=0.02 / gate c=0.669118 (k=3.4) + timer a=0.05 |
| full_global | 5.0 ± 0.3 | 40.0 ± 0.7 | 92.1 ± 1.1 | 24.4 ± 0.4 | 10.5 ± 0.1 | 56.0 ± 0.7 | 96.9 ± 0.2 | 35.5 ± 0.6 | det a=0.05; det a=0.05; det a=0.05 / det a=0.1; det a=0.1; det a=0.1 |
| gate+full_global | 4.6 ± 0.0 | 40.5 ± 0.3 | 86.8 ± 5.6 | 25.1 ± 0.6 | 10.3 ± 0.3 | 57.6 ± 0.8 | 95.8 ± 0.9 | 37.0 ± 0.8 | gate c=0.816176 (k=2.0) + det a=0.02; det a=0.05; gate c=0.816176 (k=2.0) + det a=0.02 / det a=0.1; gate c=0.683824 (k=3.0) + det a=0.05; gate c=0.683824 (k=3.0) + det a=0.05 |
| full_global OR timer | 5.0 ± 0.3 | 40.0 ± 0.7 | 92.1 ± 1.1 | 24.4 ± 0.4 | 10.5 ± 0.1 | 56.0 ± 0.7 | 96.9 ± 0.2 | 35.5 ± 0.6 | det a=0.05; det a=0.05; det a=0.05 / det a=0.1; det a=0.1; det a=0.1 |
| gate+full_global OR timer | 4.6 ± 0.0 | 40.5 ± 0.3 | 86.8 ± 5.6 | 25.1 ± 0.6 | 10.3 ± 0.3 | 57.6 ± 0.8 | 95.8 ± 0.9 | 37.0 ± 0.8 | gate c=0.816176 (k=2.0) + det a=0.02; det a=0.05; gate c=0.816176 (k=2.0) + det a=0.02 / det a=0.1; gate c=0.683824 (k=3.0) + det a=0.05; gate c=0.683824 (k=3.0) + det a=0.05 |
| feat_only_global | 4.9 ± 0.4 | 37.2 ± 1.3 | 89.7 ± 0.5 | 22.7 ± 0.8 | 9.9 ± 0.3 | 48.9 ± 1.5 | 95.6 ± 0.3 | 30.6 ± 1.0 | det a=0.05; det a=0.05; det a=0.05 / det a=0.1; det a=0.1; det a=0.1 |
| gate+feat_only_global | 4.5 ± 0.2 | 38.6 ± 1.5 | 76.3 ± 4.3 | 24.3 ± 0.9 | 9.6 ± 0.3 | 55.1 ± 1.1 | 91.4 ± 0.7 | 35.6 ± 0.7 | gate c=0.816176 (k=2.0) + det a=0.02; gate c=0.816176 (k=2.0) + det a=0.02; gate c=0.816176 (k=2.0) + det a=0.02 / gate c=0.683824 (k=3.0) + det a=0.05; gate c=0.683824 (k=3.0) + det a=0.05; gate c=0.683824 (k=3.0) + det a=0.05 |
| feat_only_global OR timer | 4.9 ± 0.4 | 37.2 ± 1.3 | 89.7 ± 0.5 | 22.7 ± 0.8 | 9.9 ± 0.3 | 48.9 ± 1.5 | 95.6 ± 0.3 | 30.6 ± 1.0 | det a=0.05; det a=0.05; det a=0.05 / det a=0.1; det a=0.1; det a=0.1 |
| gate+feat_only_global OR timer | 4.5 ± 0.2 | 38.6 ± 1.5 | 76.3 ± 4.3 | 24.3 ± 0.9 | 9.8 ± 0.3 | 55.2 ± 1.0 | 92.9 ± 2.3 | 35.7 ± 0.6 | gate c=0.816176 (k=2.0) + det a=0.02; gate c=0.816176 (k=2.0) + det a=0.02; gate c=0.816176 (k=2.0) + det a=0.02 / gate c=0.669118 (k=3.4) + det a=0.025 + timer a=0.025; gate c=0.683824 (k=3.0) + det a=0.05; gate c=0.683824 (k=3.0) + det a=0.05 |
| stac_cumsum_global | 4.9 | 28.7 | 73.3 | 17.6 | 8.7 | 37.5 | 84.2 | 23.4 | det a=0.05 / det a=0.1 |
| gate+stac_cumsum_global | 4.3 | 32.3 | 56.9 | 20.6 | 9.5 | 49.2 | 79.1 | 32.0 | gate c=0.816176 (k=2.0) + det a=0.02 / gate c=0.683824 (k=3.0) + det a=0.05 |
| stac_cumsum_global OR timer | 4.9 | 28.7 | 73.3 | 17.6 | 8.7 | 37.5 | 84.2 | 23.4 | det a=0.05 / det a=0.1 |
| gate+stac_cumsum_global OR timer | 4.3 | 34.9 | 90.4 | 22.1 | 9.5 | 50.9 | 94.2 | 33.2 | gate c=0.816176 (k=2.0) + det a=0.01 + timer a=0.01 / gate c=0.669118 (k=3.4) + det a=0.025 + timer a=0.025 |
| stac_cumsum_tasknorm_global | 5.1 | 22.0 | 61.0 | 13.7 | 9.1 | 33.6 | 77.6 | 21.2 | det a=0.05 / det a=0.1 |
| gate+stac_cumsum_tasknorm_global | 4.7 | 29.4 | 29.4 | 19.6 | 9.8 | 46.5 | 71.7 | 30.5 | gate c=0.683824 (k=3.0) / gate c=0.683824 (k=3.0) + det a=0.05 |
| stac_cumsum_tasknorm_global OR timer | 5.0 | 24.8 | 93.0 | 15.1 | 9.1 | 33.6 | 77.6 | 21.2 | timer a=0.05 / det a=0.1 |
| gate+stac_cumsum_tasknorm_global OR timer | 4.9 | 33.2 | 93.0 | 21.1 | 10.3 | 49.6 | 93.0 | 32.4 | gate c=0.816176 (k=2.0) + timer a=0.02 / gate c=0.669118 (k=3.4) + timer a=0.05 |
| full_pertask | never* | never* | never* | never* | 6.2 ± 0.6 | 36.2 ± 0.1 | 83.9 ± 0.8 | 22.4 ± 0.1 | none feasible; none feasible; none feasible / det a=0.05; det a=0.05; det a=0.05 |
| feat_only_pertask | never* | never* | never* | never* | 9.1 ± 0.3 | 37.1 ± 1.0 | 81.9 ± 1.4 | 23.2 ± 0.7 | none feasible; none feasible; none feasible / det a=0.1; det a=0.1; det a=0.1 |
| gate+feat_only_pertask | 4.7 ± 0.0 | 29.4 ± 0.0 | 29.4 ± 0.0 | 19.6 ± 0.0 | 8.1 ± 0.5 | 44.8 ± 0.9 | 81.0 ± 1.7 | 28.6 ± 0.7 | gate c=0.683824 (k=3.0); gate c=0.683824 (k=3.0); gate c=0.683824 (k=3.0) / gate c=0.816176 (k=2.0) + det a=0.01; gate c=0.816176 (k=2.0) + det a=0.01; gate c=0.816176 (k=2.0) + det a=0.01 |
| feat_only_pertask OR timer | 5.0 ± 0.0 | 24.8 ± 0.0 | 93.0 ± 0.0 | 15.1 ± 0.0 | 8.1 ± 0.5 | 38.0 ± 1.0 | 95.5 ± 0.3 | 23.5 ± 0.7 | timer a=0.05; timer a=0.05; timer a=0.05 / det a=0.05 + timer a=0.05; det a=0.05 + timer a=0.05; det a=0.05 + timer a=0.05 |
| stac_cumsum_pertask | never* | never* | never* | never* | 7.5 | 32.0 | 75.8 | 19.9 | none feasible / det a=0.1 |
| gate+stac_cumsum_pertask | 4.7 | 29.4 | 29.4 | 19.6 | 9.7 | 43.3 | 43.3 | 31.2 | gate c=0.683824 (k=3.0) / gate c=0.558824 (k=4.8) |
| stac_cumsum_pertask OR timer | 5.0 | 24.8 | 93.0 | 15.1 | 7.1 | 35.1 | 94.8 | 21.6 | timer a=0.05 / det a=0.05 + timer a=0.05 |

## pi05_robocasa: per-rule detail (test %, val-selected)

| rule | B=5%: lost | saved | caught | total | B=10%: lost | saved | caught | total | params 5% / 10% (per seed) |
|---|---|---|---|---|---|---|---|---|---|
| timer | 2.4 | 21.9 | 71.5 | 6.7 | 8.0 | 36.2 | 94.9 | 11.6 | timer a=0.01 / timer a=0.1 |
| task_gate | 4.3 | 18.7 | 17.8 | 8.5 | 9.1 | 31.3 | 33.2 | 14.6 | gate c=0.441176 (k=1.6) / gate c=0.294118 (k=3.2) |
| gate+timer | 4.5 | 28.6 | 72.0 | 10.0 | 10.4 | 44.9 | 81.3 | 18.4 | gate c=0.529412 (k=0.8) + timer a=0.01 / gate c=0.411765 (k=3.0) + timer a=0.01 |
| full_global | 3.9 ± 0.6 | 34.2 ± 1.2 | 77.1 ± 2.0 | 10.9 ± 0.3 | 8.3 ± 0.1 | 42.9 ± 1.5 | 84.9 ± 3.8 | 14.7 ± 0.4 | det a=0.05; det a=0.05; det a=0.05 / det a=0.1; det a=0.1; det a=0.1 |
| gate+full_global | 3.9 ± 0.6 | 34.2 ± 1.2 | 77.1 ± 2.0 | 10.9 ± 0.3 | 9.7 ± 0.2 | 44.9 ± 0.7 | 68.1 ± 3.3 | 18.7 ± 0.2 | det a=0.05; det a=0.05; det a=0.05 / gate c=0.411765 (k=3.0) + det a=0.02; gate c=0.411765 (k=3.0) + det a=0.02; gate c=0.411765 (k=3.0) + det a=0.02 |
| full_global OR timer | 3.9 ± 0.6 | 34.2 ± 1.2 | 77.1 ± 2.0 | 10.9 ± 0.3 | 8.3 ± 0.1 | 42.9 ± 1.5 | 84.9 ± 3.8 | 14.7 ± 0.4 | det a=0.05; det a=0.05; det a=0.05 / det a=0.1; det a=0.1; det a=0.1 |
| gate+full_global OR timer | 3.9 ± 0.6 | 34.2 ± 1.2 | 77.1 ± 2.0 | 10.9 ± 0.3 | 9.7 ± 1.2 | 45.9 ± 1.7 | 86.1 ± 8.4 | 17.9 ± 0.9 | det a=0.05; det a=0.05; det a=0.05 / gate c=0.411765 (k=3.0) + timer a=0.01; gate c=0.5 (k=1.0) + det a=0.05 + timer a=0.05; gate c=0.411765 (k=3.0) + timer a=0.01 |
| feat_only_global | 3.7 ± 0.8 | 29.6 ± 1.4 | 61.1 ± 3.8 | 10.2 ± 0.7 | 8.1 ± 0.9 | 40.4 ± 2.0 | 74.8 ± 1.2 | 14.7 ± 1.1 | det a=0.05; det a=0.05; det a=0.05 / det a=0.1; det a=0.1; det a=0.1 |
| gate+feat_only_global | 5.4 ± 0.2 | 29.9 ± 1.8 | 43.6 ± 3.7 | 12.3 ± 0.5 | 9.9 ± 0.1 | 42.8 ± 1.2 | 59.3 ± 2.6 | 18.4 ± 0.3 | gate c=0.441176 (k=1.6) + det a=0.01; gate c=0.441176 (k=1.6) + det a=0.01; gate c=0.441176 (k=1.6) + det a=0.01 / gate c=0.411765 (k=3.0) + det a=0.02; gate c=0.411765 (k=3.0) + det a=0.02; gate c=0.411765 (k=3.0) + det a=0.02 |
| feat_only_global OR timer | 3.7 ± 0.3 | 32.1 ± 0.3 | 82.9 ± 1.0 | 10.3 ± 0.2 | 7.1 ± 1.8 | 41.8 ± 0.8 | 88.2 ± 10.8 | 14.5 ± 1.3 | det a=0.025 + timer a=0.025; det a=0.025 + timer a=0.025; det a=0.025 + timer a=0.025 / det a=0.05 + timer a=0.05; det a=0.1; det a=0.05 + timer a=0.05 |
| gate+feat_only_global OR timer | 5.1 ± 0.2 | 34.9 ± 0.6 | 79.3 ± 1.0 | 12.2 ± 0.1 | 9.9 ± 1.3 | 47.8 ± 2.6 | 87.7 ± 6.8 | 18.7 ± 1.4 | gate c=0.529412 (k=0.8) + det a=0.005 + timer a=0.005; gate c=0.529412 (k=0.8) + det a=0.005 + timer a=0.005; gate c=0.529412 (k=0.8) + det a=0.005 + timer a=0.005 / gate c=0.411765 (k=3.0) + timer a=0.01; gate c=0.411765 (k=3.0) + det a=0.005 + timer a=0.005; gate c=0.5 (k=1.0) + det a=0.05 + timer a=0.05 |
| stac_cumsum_global | 3.4 | 29.9 | 65.0 | 10.1 | 7.1 | 39.5 | 76.6 | 14.0 | det a=0.05 / det a=0.1 |
| gate+stac_cumsum_global | 5.1 | 26.5 | 38.3 | 11.1 | 9.7 | 43.4 | 64.0 | 18.4 | gate c=0.441176 (k=1.6) + det a=0.01 / gate c=0.411765 (k=3.0) + det a=0.02 |
| stac_cumsum_global OR timer | 3.1 | 30.3 | 82.2 | 9.6 | 5.6 | 41.1 | 94.9 | 13.5 | det a=0.025 + timer a=0.025 / det a=0.05 + timer a=0.05 |
| gate+stac_cumsum_global OR timer | 4.8 | 32.2 | 75.7 | 11.2 | 10.7 | 48.3 | 85.0 | 19.6 | gate c=0.529412 (k=0.8) + det a=0.005 + timer a=0.005 / gate c=0.411765 (k=3.0) + det a=0.005 + timer a=0.005 |
| stac_cumsum_tasknorm_global | 3.9 | 28.1 | 66.4 | 9.1 | 8.0 | 40.7 | 85.0 | 13.9 | det a=0.05 / det a=0.1 |
| gate+stac_cumsum_tasknorm_global | 3.9 | 28.1 | 66.4 | 9.1 | 10.4 | 44.7 | 67.3 | 19.1 | det a=0.05 / gate c=0.294118 (k=3.2) + det a=0.02 |
| stac_cumsum_tasknorm_global OR timer | 3.7 | 29.3 | 78.5 | 9.3 | 8.0 | 40.7 | 85.0 | 13.9 | det a=0.025 + timer a=0.025 / det a=0.1 |
| gate+stac_cumsum_tasknorm_global OR timer | 4.5 | 28.6 | 72.0 | 10.0 | 10.4 | 44.9 | 81.3 | 18.4 | gate c=0.529412 (k=0.8) + timer a=0.01 / gate c=0.411765 (k=3.0) + timer a=0.01 |
| full_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| feat_only_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| gate+feat_only_pertask | 4.3 ± 0.0 | 18.7 ± 0.0 | 17.8 ± 0.0 | 8.5 ± 0.0 | 9.1 ± 0.0 | 31.3 ± 0.0 | 33.2 ± 0.0 | 14.6 ± 0.0 | gate c=0.441176 (k=1.6); gate c=0.441176 (k=1.6); gate c=0.441176 (k=1.6) / gate c=0.294118 (k=3.2); gate c=0.294118 (k=3.2); gate c=0.294118 (k=3.2) |
| feat_only_pertask OR timer | 2.4 ± 0.0 | 21.9 ± 0.0 | 71.5 ± 0.0 | 6.7 ± 0.0 | 8.0 ± 0.0 | 36.2 ± 0.0 | 94.9 ± 0.0 | 11.6 ± 0.0 | timer a=0.01; timer a=0.01; timer a=0.01 / timer a=0.1; timer a=0.1; timer a=0.1 |
| stac_cumsum_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible / none feasible |
| gate+stac_cumsum_pertask | 4.3 | 18.7 | 17.8 | 8.5 | 9.1 | 31.3 | 33.2 | 14.6 | gate c=0.441176 (k=1.6) / gate c=0.294118 (k=3.2) |
| stac_cumsum_pertask OR timer | 2.4 | 21.9 | 71.5 | 6.7 | 8.0 | 36.2 | 94.9 | 11.6 | timer a=0.01 / timer a=0.1 |

## pi05_robocasa_multistage: per-rule detail (test %, val-selected)

| rule | B=5%: lost | saved | caught | total | B=10%: lost | saved | caught | total | params 5% / 10% (per seed) |
|---|---|---|---|---|---|---|---|---|---|
| timer | never* | never* | never* | never* | 9.0 | 28.5 | 93.0 | 20.2 | none feasible / timer a=0.1 |
| task_gate | 0.0 | 0.0 | 0.0 | 0.0 | 10.7 | 33.9 | 36.7 | 25.9 | nothing (never) / gate c=0.705882 (k=1.2) |
| gate+timer | 0.0 | 0.0 | 0.0 | 0.0 | 10.7 | 38.9 | 82.0 | 28.2 | nothing (never) / gate c=0.823529 (k=0.8) + timer a=0.01 |
| full_global | never* | never* | never* | never* | 13.7 ± 5.9 | 45.8 ± 8.6 | 74.7 ± 1.6 | 33.6 ± 7.5 | none feasible; none feasible; none feasible / det a=0.01; det a=0.01; det a=0.2 |
| gate+full_global | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 13.7 ± 5.9 | 45.8 ± 8.6 | 74.7 ± 1.6 | 33.6 ± 7.5 | nothing (never); nothing (never); nothing (never) / det a=0.01; det a=0.01; det a=0.2 |
| full_global OR timer | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 15.0 ± 5.0 | 47.9 ± 7.3 | 81.8 ± 11.8 | 35.1 ± 6.5 | nothing (never); nothing (never); nothing (never) / det a=0.01; det a=0.075 + timer a=0.075; det a=0.2 |
| gate+full_global OR timer | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 15.0 ± 5.0 | 47.0 ± 8.4 | 84.6 ± 9.6 | 34.6 ± 7.1 | nothing (never); nothing (never); nothing (never) / gate c=0.823529 (k=0.8) + timer a=0.01; det a=0.075 + timer a=0.075; det a=0.2 |
| feat_only_global | never* | never* | never* | never* | 5.7 ± 2.2 | 32.0 ± 1.3 | 60.7 ± 4.7 | 22.4 ± 1.1 | none feasible; none feasible; none feasible / det a=0.01; det a=0.01; det a=0.01 |
| gate+feat_only_global | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 10.7 ± 0.0 | 33.9 ± 0.0 | 36.7 ± 0.0 | 25.9 ± 0.0 | nothing (never); nothing (never); nothing (never) / gate c=0.705882 (k=1.2); gate c=0.705882 (k=1.2); gate c=0.705882 (k=1.2) |
| feat_only_global OR timer | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 10.1 ± 3.8 | 40.3 ± 2.0 | 91.1 ± 3.9 | 28.4 ± 1.7 | nothing (never); nothing (never); nothing (never) / det a=0.075 + timer a=0.075; det a=0.075 + timer a=0.075; det a=0.005 + timer a=0.005 |
| gate+feat_only_global OR timer | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 11.7 ± 0.9 | 40.6 ± 1.5 | 89.6 ± 6.6 | 29.0 ± 0.7 | nothing (never); nothing (never); nothing (never) / det a=0.075 + timer a=0.075; det a=0.075 + timer a=0.075; gate c=0.823529 (k=0.8) + timer a=0.01 |
| stac_cumsum_global | never* | never* | never* | never* | 6.6 | 31.8 | 68.0 | 22.3 | none feasible / det a=0.01 |
| gate+stac_cumsum_global | 0.0 | 0.0 | 0.0 | 0.0 | 10.7 | 33.9 | 36.7 | 25.9 | nothing (never) / gate c=0.705882 (k=1.2) |
| stac_cumsum_global OR timer | 0.0 | 0.0 | 0.0 | 0.0 | 11.5 | 40.2 | 93.8 | 28.5 | nothing (never) / det a=0.075 + timer a=0.075 |
| gate+stac_cumsum_global OR timer | 0.0 | 0.0 | 0.0 | 0.0 | 10.7 | 38.9 | 82.0 | 28.2 | nothing (never) / gate c=0.823529 (k=0.8) + timer a=0.01 |
| stac_cumsum_tasknorm_global | never* | never* | never* | never* | 22.1 | 53.7 | 91.4 | 39.0 | none feasible / det a=0.2 |
| gate+stac_cumsum_tasknorm_global | 0.0 | 0.0 | 0.0 | 0.0 | 22.1 | 53.7 | 91.4 | 39.0 | nothing (never) / det a=0.2 |
| stac_cumsum_tasknorm_global OR timer | 0.0 | 0.0 | 0.0 | 0.0 | 22.1 | 53.7 | 91.4 | 39.0 | nothing (never) / det a=0.2 |
| gate+stac_cumsum_tasknorm_global OR timer | 0.0 | 0.0 | 0.0 | 0.0 | 22.1 | 53.7 | 91.4 | 39.0 | nothing (never) / det a=0.2 |
| full_pertask | never* | never* | never* | never* | 13.7 ± 5.9 | 45.8 ± 8.6 | 74.7 ± 1.6 | 33.6 ± 7.5 | none feasible; none feasible; none feasible / det a=0.01; det a=0.01; det a=0.2 |
| feat_only_pertask | never* | never* | never* | never* | 5.7 ± 2.2 | 32.0 ± 1.3 | 60.7 ± 4.7 | 22.4 ± 1.1 | none feasible; none feasible; none feasible / det a=0.01; det a=0.01; det a=0.01 |
| gate+feat_only_pertask | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 10.7 ± 0.0 | 33.9 ± 0.0 | 36.7 ± 0.0 | 25.9 ± 0.0 | nothing (never); nothing (never); nothing (never) / gate c=0.705882 (k=1.2); gate c=0.705882 (k=1.2); gate c=0.705882 (k=1.2) |
| feat_only_pertask OR timer | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 10.1 ± 3.8 | 40.3 ± 2.0 | 91.1 ± 3.9 | 28.4 ± 1.7 | nothing (never); nothing (never); nothing (never) / det a=0.075 + timer a=0.075; det a=0.075 + timer a=0.075; det a=0.005 + timer a=0.005 |
| stac_cumsum_pertask | never* | never* | never* | never* | 6.6 | 31.8 | 68.0 | 22.3 | none feasible / det a=0.01 |
| gate+stac_cumsum_pertask | 0.0 | 0.0 | 0.0 | 0.0 | 10.7 | 33.9 | 36.7 | 25.9 | nothing (never) / gate c=0.705882 (k=1.2) |
| stac_cumsum_pertask OR timer | 0.0 | 0.0 | 0.0 | 0.0 | 11.5 | 40.2 | 93.8 | 28.5 | nothing (never) / det a=0.075 + timer a=0.075 |

## Realised test loss far above budget (> 1.5 x B) at chosen points

- openvla_libero / gate+full_global / seed1 / B=5%: test 8.0 % (val 3.9 %), gate c=0.742857 (k=0.4) + det a=0.01
- openvla_libero / gate+full_global OR timer / seed1 / B=5%: test 8.0 % (val 3.9 %), gate c=0.742857 (k=0.4) + det a=0.01
- pi05_robocasa_multistage / full_global / seed2 / B=10%: test 20.5 % (val 10.0 %), det a=0.2
- pi05_robocasa_multistage / gate+full_global / seed2 / B=10%: test 20.5 % (val 10.0 %), det a=0.2
- pi05_robocasa_multistage / full_global OR timer / seed2 / B=10%: test 20.5 % (val 10.0 %), det a=0.2
- pi05_robocasa_multistage / gate+full_global OR timer / seed2 / B=10%: test 20.5 % (val 10.0 %), det a=0.2
- pi05_robocasa_multistage / full_pertask / seed2 / B=10%: test 20.5 % (val 10.0 %), det a=0.2
- pi05_robocasa_multistage / stac_cumsum_tasknorm_global / det / B=10%: test 22.1 % (val 10.0 %), det a=0.2
- pi05_robocasa_multistage / gate+stac_cumsum_tasknorm_global / det / B=10%: test 22.1 % (val 10.0 %), det a=0.2
- pi05_robocasa_multistage / stac_cumsum_tasknorm_global OR timer / det / B=10%: test 22.1 % (val 10.0 %), det a=0.2
- pi05_robocasa_multistage / gate+stac_cumsum_tasknorm_global OR timer / det / B=10%: test 22.1 % (val 10.0 %), det a=0.2

## Sanity checks

- pi0_libero: (i) never 0.0 / 0.0, oracle_start 0.0 / 100.0. (ii) task_gate at c = 0 (k = 10.0): 100.0 / 100.0. (iv) timer aborts at or before the task's shortest train+val success: 0 of 1292 timer aborts (14 alphas incl. halves, 5 folds); timer off for 5 task x folds (task_8). Nesting (combination never worse on val than its parts): 0 violations. STAC task-norm: pooled-median fallback for 5 of 50 task x folds; STAC scores identical across folds for all 500 episodes.
- openvla_libero: (i) never 0.0 / 0.0, oracle_start 0.0 / 100.0. (ii) task_gate at c = 0.205882 (k = 10.0): 100.0 / 100.0. (iv) timer aborts at or before the task's shortest train+val success: 0 of 3360 timer aborts (14 alphas incl. halves, 5 folds); timer off for 0 task x folds (none). Nesting (combination never worse on val than its parts): 0 violations. STAC task-norm: pooled-median fallback for 0 of 50 task x folds; STAC scores identical across folds for all 500 episodes.
- groot_robocasa: (i) never 0.0 / 0.0, oracle_start 0.0 / 100.0. (ii) task_gate at c = 0.045455 (k = 22.0): 100.0 / 100.0. (iv) timer aborts at or before the task's shortest train+val success: 0 of 24365 timer aborts (14 alphas incl. halves, 5 folds); timer off for 0 task x folds (none). Nesting (combination never worse on val than its parts): 0 violations. STAC task-norm: pooled-median fallback for 0 of 110 task x folds; STAC scores identical across folds for all 4390 episodes.
- pi05_robocasa: (i) never 0.0 / 0.0, oracle_start 0.0 / 100.0. (ii) task_gate at c = 0 (k = 24.0): 100.0 / 100.0. (iv) timer aborts at or before the task's shortest train+val success: 0 of 3629 timer aborts (14 alphas incl. halves, 5 folds); timer off for 0 task x folds (none). Nesting (combination never worse on val than its parts): 0 violations. STAC task-norm: pooled-median fallback for 0 of 120 task x folds; STAC scores identical across folds for all 1197 episodes.
- pi05_robocasa_multistage: (i) never 0.0 / 0.0, oracle_start 0.0 / 100.0. (ii) task_gate at c = 0.264706 (k = 5.0): 100.0 / 100.0. (iv) timer aborts at or before the task's shortest train+val success: 0 of 1780 timer aborts (14 alphas incl. halves, 5 folds); timer off for 0 task x folds (none). Nesting (combination never worse on val than its parts): 0 violations. STAC task-norm: pooled-median fallback for 0 of 25 task x folds; STAC scores identical across folds for all 250 episodes.
- (iii) `pi0_libero:stac_cumsum:0.15` independent: 53 successes lost, 4768 failure calls saved; analysis 53, 4768; match = True.
- Leave-one-out conformal thresholds: fast exact implementation checked against brute force (300 random arrays x 7 alphas, exact equality) at start-up.

## Files

`frontier.csv` (every grid point; det_alpha / timer_alpha empty = component off; c = off: no gate), `selected.csv`, `bootstrap.csv`, `decomposition.csv`, `best_combo.json`, `sanity.json`, figures in `fig/` (`scripts/opv_plot2.py`). v1 files: `*_v1.*`.

