# Q56: first-call-referenced scores (s_t - s_t0) in the unchanged DR-M5 rule (saved test scores, token 928f258)

[exp-Q49], computed 2026-11-21 10:45:19 CST. Scripts: scripts/q56_run.py (uses scripts/q49_lib.py = the evaluation's functions), scripts/q56_report.py. Every number: results/method_own/q56_firstcall_reference.json. Post hoc on test folds evaluated once; promotes nothing.

## Choices fixed before any first-call-referenced number

- D1 t0 = call index 0 for every detector. All four detectors have a finite score at call 0 in all 16,408 val/test episodes of the ten folds (no NaN anywhere; every score array has n_calls entries); no detector lacks a first-call score. STAC-Single's score at call 0 is exactly 0 in all of them (max |s'-s| = 0.0), so referencing is the identity for STAC-Single.
- D2 referencing applied to every fold's val and test episodes (each scored by that fold's model); nothing removed; no label used. Campaign-2 replicates are not used here.
- D3 registered and referenced rows are computed in the same cells with the registered frontier's task draws (per-suite seeds), so every difference is paired per draw.
- D4 same-task AUROC: probes tie-snapped at 1e-6 over the fold's test set as in the evaluation (unsnapped also given); pooled paper metric on raw windows, q .25.
- D5 Q56 parts judged mechanically on the point estimates; (d) means change <= -3; (e) |change| < 2 for all_gbt, change exactly 0 for STAC-Single.

## What in the rule reads the score's level

- Gate: task failure rates of the TRAIN episodes (seen protocol; unseen: no gate). Timer: per task (seen) or pooled (unseen) quantile of TRAIN success lengths (src/method_own/decision.py TrainTimerSetting / TrainPooledTimerSetting; validation lengths are not used by the timer in this harness). Neither reads any score.
- Alarm (det_global, scripts/opv_analysis2.py): the first call at which the running maximum of the per-call score reaches one global tau = conformal quantile of the whole-episode maxima of the validation successes (non-gated tasks). There is no separate first-call component, but the running maximum starts at s_0, so the absolute first-call level enters every episode's running max and every validation maximum. After referencing s'_0 = 0: running maxima are >= 0, tau >= 0, and an alarm at call 1 can happen only if tau = 0 exactly (then every episode alarms at call 1). Diagnostic below: share of validation successes whose referenced maximum is exactly 0.

| protocol | all_gbt | ActProbe (ens) | STAC-Single | SAFE-LSTM (ens) |
|---|---|---|---|---|
| unseen | 20.2 % of 4156 | 24.9 % of 4156 | 0.0 % of 4156 | 81.7 % of 4156 |
| seen | 23.9 % of 2627 | 29.3 % of 2627 | 0.0 % of 2627 | 79.6 % of 2627 |

## Reproduction

Registered rows recomputed in the same cells: max |difference| to RESULT.json 1.4e-14 over 390 checks (four-suite and per-suite levels; differences primary / 5 % / 10 % with task-interval bounds; per-suite primary differences with intervals; fpr, far_sd, paper, run25 four-suite and per suite).

## unseen folds

Frontier level (3-12 % mean), four-suite mean and per suite (registered -> referenced):

| row | mean4 | libero_10 | libero_spatial | libero_goal | libero_object |
|---|---|---|---|---|---|
| all_gbt | 57.2 -> 58.5 | 45.1 -> 47.2 | 62.1 -> 61.8 | 56.3 -> 59.9 | 65.3 -> 65.2 |
| ActProbe (ens) | 49.9 -> 48.2 | 40.5 -> 20.5 | 42.6 -> 57.7 | 56.9 -> 60.2 | 59.6 -> 54.5 |
| STAC-Single | 55.5 -> 55.5 | 41.1 -> 41.1 | 60.3 -> 60.3 | 59.0 -> 59.0 | 61.6 -> 61.6 |
| SAFE-LSTM (ens) | 40.1 -> 38.2 | 36.7 -> 15.1 | 30.8 -> 39.5 | 38.5 -> 43.2 | 54.5 -> 54.9 |
| gate + timer | 29.7 | 19.0 | 32.2 | 31.3 | 36.3 |

Frontier differences, task-level intervals (four-suite mean):

| difference | 3-12 % | at 5 % | at 10 % | libero_10 3-12 % | libero_spatial 3-12 % | libero_goal 3-12 % | libero_object 3-12 % |
|---|---|---|---|---|---|---|---|
| all_gbt - ActProbe (both registered) | +7.3 [+0.8, +13.2] | +9.6 [+0.0, +16.4] | +7.6 [+0.1, +11.9] | +4.6 [+0.8, +15.6] | +19.5 [+2.3, +28.0] | -0.7 [-12.3, +12.2] | +5.7 [-1.5, +19.0] |
| all_gbt (registered) - ActProbe (referenced) | +9.0 [+3.4, +13.3] | +11.3 [+3.1, +16.0] | +8.9 [+1.7, +13.3] | +24.6 [+9.7, +33.9] | +4.4 [+0.1, +8.5] | -3.9 [-14.3, +5.5] | +10.9 [-0.2, +20.3] |
| all_gbt (referenced) - ActProbe (referenced) | +10.3 [+5.1, +13.8] | +13.3 [+5.7, +17.0] | +8.3 [+2.9, +13.8] | +26.7 [+11.0, +33.7] | +4.1 [-0.1, +8.1] | -0.4 [-4.9, +6.9] | +10.7 [+0.0, +20.2] |
| STAC - ActProbe (registered) | +5.6 [-0.2, +11.3] | +6.3 [-0.9, +14.1] | +6.6 [-0.7, +10.4] | +0.5 [-2.5, +12.3] | +17.7 [-2.0, +26.6] | +2.1 [-6.2, +11.4] | +1.9 [-3.8, +15.5] |
| STAC - ActProbe (referenced) | +7.3 [+2.1, +11.1] | +8.0 [+1.7, +13.6] | +8.0 [+0.8, +11.5] | +20.6 [+6.0, +31.2] | +2.7 [-3.1, +6.7] | -1.2 [-9.5, +5.6] | +7.1 [-1.8, +15.6] |
| all_gbt - STAC (registered) | +1.7 [-1.9, +4.4] | +3.3 [-3.2, +5.8] | +1.0 [-2.8, +4.7] | +4.1 [-2.0, +8.0] | +1.7 [-1.3, +7.6] | -2.8 [-15.2, +4.9] | +3.8 [+0.9, +5.3] |
| all_gbt - SAFE-LSTM (registered) | +17.1 [+10.3, +23.8] | +18.1 [+9.2, +24.2] | +18.3 [+10.3, +24.7] | +8.4 [+2.4, +17.5] | +31.3 [+11.2, +46.8] | +17.8 [+6.8, +33.8] | +10.9 [+1.5, +21.8] |
| ActProbe referenced - registered | -1.7 [-7.5, +4.8] | -1.7 [-9.4, +7.3] | -1.3 [-7.7, +4.7] | -20.0 [-24.4, -5.7] | +15.1 [-1.4, +24.6] | +3.3 [-0.9, +9.1] | -5.1 [-17.2, +13.2] |
| all_gbt referenced - registered | +1.3 [-0.6, +3.5] | +2.0 [-1.7, +5.0] | -0.6 [-1.8, +3.8] | +2.1 [-3.2, +6.2] | -0.3 [-4.0, +2.5] | +3.6 [-1.0, +11.5] | -0.1 [-0.7, +1.0] |
| STAC referenced - registered | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| SAFE-LSTM referenced - registered | -1.9 [-10.0, +5.2] | -3.7 [-11.8, +4.8] | -0.7 [-8.6, +6.9] | -21.6 [-37.2, -3.0] | +8.7 [-19.0, +27.3] | +4.7 [-3.8, +16.4] | +0.5 [-3.4, +3.3] |

Panel quantities (four-suite mean; per suite in the json): realised false-alarm rate on successes at the 15 % target (fpr), its per-task sd (far_sd), same-task still-running AUROC q .25 (run25, snapped / exact), pooled paper metric q .25 (registered -> referenced):

| row | fpr | far_sd | run25 | run25 exact | paper |
|---|---|---|---|---|---|
| all_gbt | 20.3 -> 19.4 | 26.0 -> 24.2 | 73.1 -> 73.0 | 73.1 -> 73.0 | 75.1 -> 76.4 |
| ActProbe (ens) | 37.5 -> 23.3 | 42.0 -> 24.7 | 70.5 -> 70.4 | 70.5 -> 70.4 | 70.4 -> 70.2 |
| STAC-Single | 16.1 -> 16.1 | 21.7 -> 21.7 | 72.6 -> 72.6 | 72.6 -> 72.6 | 74.5 -> 74.5 |
| SAFE-LSTM (ens) | 30.8 -> 67.8 | 26.3 -> 37.4 | 61.1 -> 62.9 | 61.1 -> 62.9 | 58.8 -> 63.0 |

fpr per suite (registered -> referenced): all_gbt: libero_10 38.4 -> 22.7, libero_spatial 14.4 -> 15.8, libero_goal 19.2 -> 23.2, libero_object 9.0 -> 15.8; ActProbe (ens): libero_10 63.1 -> 37.4, libero_spatial 41.5 -> 33.7, libero_goal 14.3 -> 9.4, libero_object 31.3 -> 12.8; STAC-Single: libero_10 40.6 -> 40.6, libero_spatial 1.1 -> 1.1, libero_goal 11.0 -> 11.0, libero_object 11.7 -> 11.7; SAFE-LSTM (ens): libero_10 47.1 -> 70.9, libero_spatial 49.4 -> 75.4, libero_goal 24.5 -> 79.2, libero_object 2.2 -> 45.8

Max realised loss reached per suite (coverage; frontier held flat beyond it): all_gbt 16.4/24.3/28.5/12.9 -> 18.8/22.8/24.9/13.2; ActProbe (ens) 26.7/40.2/13.6/40.0 -> 22.4/31.0/13.5/16.5; STAC-Single 15.3/13.2/16.1/14.0 -> 15.3/13.2/16.1/14.0; SAFE-LSTM (ens) 11.9/55.1/39.4/19.7 -> 69.0/50.5/46.3/6.5 (order libero_10, libero_spatial, libero_goal, libero_object).

## seen folds

Frontier level (3-12 % mean), four-suite mean and per suite (registered -> referenced):

| row | mean4 | libero_10 | libero_spatial | libero_goal | libero_object |
|---|---|---|---|---|---|
| all_gbt | 64.1 -> 63.1 | 49.3 -> 48.6 | 75.8 -> 75.8 | 67.5 -> 65.0 | 63.7 -> 63.1 |
| ActProbe (ens) | 64.6 -> 59.0 | 49.5 -> 29.4 | 74.9 -> 73.7 | 67.6 -> 67.3 | 66.3 -> 65.8 |
| STAC-Single | 61.0 -> 61.0 | 44.5 -> 44.5 | 74.6 -> 74.6 | 64.9 -> 64.9 | 60.3 -> 60.3 |
| SAFE-LSTM (ens) | 58.4 -> 56.0 | 51.1 -> 35.7 | 71.9 -> 72.3 | 55.4 -> 58.0 | 55.3 -> 58.2 |
| gate + timer | 43.4 | 25.1 | 65.3 | 43.1 | 40.1 |

Frontier differences, task-level intervals (four-suite mean):

| difference | 3-12 % | at 5 % | at 10 % | libero_10 3-12 % | libero_spatial 3-12 % | libero_goal 3-12 % | libero_object 3-12 % |
|---|---|---|---|---|---|---|---|
| all_gbt - ActProbe (both registered) | -0.5 [-2.1, +1.4] | -0.4 [-4.9, +3.1] | -0.7 [-2.1, +2.0] | -0.2 [-4.0, +4.5] | +0.9 [-1.5, +3.9] | -0.1 [-4.0, +2.8] | -2.6 [-5.4, +0.6] |
| all_gbt (registered) - ActProbe (referenced) | +5.0 [+2.0, +7.8] | +7.4 [+1.1, +12.0] | +3.9 [-0.1, +6.9] | +19.9 [+9.7, +28.7] | +2.1 [-1.4, +6.9] | +0.2 [-2.9, +4.0] | -2.1 [-4.3, +0.7] |
| all_gbt (referenced) - ActProbe (referenced) | +4.1 [+1.8, +7.5] | +6.8 [+1.1, +11.8] | +3.7 [-0.3, +6.8] | +19.2 [+9.4, +27.7] | +2.1 [-1.2, +7.8] | -2.3 [-5.1, +2.9] | -2.7 [-4.6, +1.0] |
| STAC - ActProbe (registered) | -3.5 [-5.6, -1.7] | -4.5 [-8.9, -0.6] | -2.9 [-5.1, -0.5] | -5.0 [-10.6, -0.6] | -0.3 [-3.8, +2.2] | -2.8 [-7.2, +1.1] | -6.1 [-9.4, -2.1] |
| STAC - ActProbe (referenced) | +2.0 [-1.1, +4.6] | +3.4 [-2.4, +8.6] | +1.6 [-2.6, +4.6] | +15.1 [+4.9, +22.9] | +0.9 [-3.5, +5.3] | -2.4 [-6.2, +2.1] | -5.6 [-8.3, -2.1] |
| all_gbt - STAC (registered) | +3.0 [+1.7, +4.6] | +4.0 [+0.1, +7.3] | +2.3 [+0.7, +4.4] | +4.8 [+1.7, +9.2] | +1.2 [-0.9, +4.4] | +2.6 [-0.3, +5.4] | +3.5 [+1.3, +5.3] |
| all_gbt - SAFE-LSTM (registered) | +5.6 [+1.5, +8.2] | +6.9 [-0.8, +10.3] | +5.6 [+1.1, +7.9] | -1.9 [-5.5, +3.0] | +3.9 [+0.7, +11.0] | +12.1 [+0.5, +13.5] | +8.4 [-1.5, +17.7] |
| ActProbe referenced - registered | -5.5 [-8.2, -2.5] | -7.9 [-12.9, -2.6] | -4.6 [-7.3, -0.3] | -20.1 [-29.8, -9.8] | -1.2 [-4.8, +2.1] | -0.3 [-4.7, +2.0] | -0.5 [-1.9, +1.2] |
| all_gbt referenced - registered | -0.9 [-1.4, +0.9] | -0.6 [-3.0, +3.0] | -0.2 [-1.7, +1.2] | -0.6 [-3.0, +1.7] | +0.0 [-0.6, +1.8] | -2.5 [-4.4, +1.5] | -0.6 [-1.1, +1.2] |
| STAC referenced - registered | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| SAFE-LSTM referenced - registered | -2.4 [-6.6, +0.8] | -1.4 [-10.9, +1.5] | -0.7 [-5.4, +1.8] | -15.4 [-28.6, -2.4] | +0.4 [-9.2, +3.2] | +2.5 [-2.4, +8.3] | +2.9 [-0.3, +4.6] |

Panel quantities (four-suite mean; per suite in the json): realised false-alarm rate on successes at the 15 % target (fpr), its per-task sd (far_sd), same-task still-running AUROC q .25 (run25, snapped / exact), pooled paper metric q .25 (registered -> referenced):

| row | fpr | far_sd | run25 | run25 exact | paper |
|---|---|---|---|---|---|
| all_gbt | 16.6 -> 15.3 | 20.9 -> 20.1 | 73.0 -> 72.1 | 73.0 -> 72.1 | 83.6 -> 81.5 |
| ActProbe (ens) | 16.0 -> 15.0 | 28.6 -> 20.7 | 71.1 -> 71.5 | 71.1 -> 71.5 | 83.9 -> 81.2 |
| STAC-Single | 16.1 -> 16.1 | 21.6 -> 21.6 | 72.5 -> 72.5 | 72.5 -> 72.5 | 78.7 -> 78.7 |
| SAFE-LSTM (ens) | 16.4 -> 15.0 | 23.8 -> 21.0 | 64.5 -> 66.7 | 64.5 -> 66.7 | 79.4 -> 75.5 |

fpr per suite (registered -> referenced): all_gbt: libero_10 43.9 -> 24.7, libero_spatial 5.6 -> 6.6, libero_goal 7.8 -> 16.4, libero_object 9.1 -> 13.5; ActProbe (ens): libero_10 40.4 -> 19.8, libero_spatial 9.3 -> 14.8, libero_goal 10.4 -> 17.0, libero_object 3.8 -> 8.6; STAC-Single: libero_10 41.1 -> 41.1, libero_spatial 1.1 -> 1.1, libero_goal 10.6 -> 10.6, libero_object 11.4 -> 11.4; SAFE-LSTM (ens): libero_10 42.3 -> 32.4, libero_spatial 10.4 -> 11.6, libero_goal 9.0 -> 11.3, libero_object 3.7 -> 4.7

Max realised loss reached per suite (coverage; frontier held flat beyond it): all_gbt 15.6/14.9/15.2/16.8 -> 13.1/14.5/15.0/16.6; ActProbe (ens) 14.0/16.2/15.1/15.2 -> 13.2/14.5/15.2/16.9; STAC-Single 14.1/14.6/14.6/17.7 -> 14.1/14.6/14.6/17.7; SAFE-LSTM (ens) 15.1/16.2/14.8/14.1 -> 12.9/15.4/14.1/15.2 (order libero_10, libero_spatial, libero_goal, libero_object).

## Q56 as numbers (mechanical, point estimates)

| part | value | registered range | inside | reference |
|---|---|---|---|---|
| a: ActProbe (referenced) false-alarm rate, unseen, 15 % target | +23.31 | [12, 25] | inside | registered 37.5 |
| b: change of ActProbe's unseen frontier level (referenced - registered) | -1.70 | [1, 6] | outside | registered 49.9; referenced 48.2; task_ci [-7.5, +4.8] |
| c: all_gbt (registered) - ActProbe (referenced), unseen, 3-12 % | +8.99 | [1, 6] | outside | task_ci [+3.4, +13.3]; registered 7.3 |
| d: change of ActProbe's seen frontier level (referenced - registered) | -5.54 | <= -3 | inside | registered 64.6; referenced 59.0; task_ci [-8.2, -2.5] |
| e1: change of all_gbt's unseen frontier level (referenced - registered) | +1.31 | |change| < 2 | inside | registered 57.2; referenced 58.5 |
| e2: change of STAC-Single's unseen frontier level (must be exactly 0) | +0.00 | exactly 0 | inside | registered 55.5; referenced 55.5 |

## Caveats

- Post hoc on test folds already evaluated once; Q56 registered at 8c66663 before any referenced number.
- Referencing is applied to every detector, including our rows; STAC-Single is unchanged by construction (its first-call error is 0). Rows with suffix 'referenced' use referenced scores in both validation (tau, parameter choice) and test.
- Point estimates decide the parts; intervals are task-level percentile intervals of the registered draws.
