# Q61: false-alarm rates with a pooled vs a per-suite threshold (own SmolVLA rollouts, no new fit)

[exp-P2F], 2026-11-21 14:55, HEAD 3ed9bf6. Prediction Q61 (`predictions.tsv`, 94de98e). Script `scripts/q61_far_definition.py` (functions of `scripts/e3_eval.py` / `src/method_own/metrics.alarms`, unchanged); scores: `results/method_own/eval/scores` (token 928f258) and `results/method_own/q58/scores` (Q58, c29f1a9).

**Definition (from the code).** `e3_eval.panel` (lines 512-518): for suite s and each fold f one pair (calibration = all validation episodes of fold f, i.e. the four suites; target = fold f's test episodes of suite s); `metrics.alarms` (lines 169-193): tau = split-conformal (alpha .15) on the q = .25 window maxima of the calibration successes, alarm iff the target episode's window maximum >= tau, rate = alarms / target successes pooled over the five folds' pairs, per-task sd / max over tasks with >= 5 target successes. **Four-suite mean** (`e3_eval.panel` lines 546-553): the arithmetic mean of the four suites' values (not pooled over episodes); the same mean is used for the per-suite threshold. The per-suite threshold differs only in the calibration set (fold f's validation episodes of suite s). The window is per suite (ceil(.25 x the suite's step limit)), so under the pooled threshold the validation successes of short-horizon suites and of LIBERO-10 (50 calls) share one tau.

**Reproduction.** The pooled-threshold numbers (fpr, tpr, far_sd, far_max, n_tasks_far per suite; mean4) of `RESULT.json` (unseen and seen R; six detectors) and of `RESULT_q58.json` (unseen C, T) are reproduced: 432 numbers, max |diff| 0 (unseen R: ActProbe 37.5, all_gbt 20.3, STAC-Single 16.1).

## unseen, R (registered protocol): realised false-alarm rate on test successes at the 15 % target (%)

| detector | threshold | four-suite mean | LIBERO-10 | spatial | goal | object | per-task sd (mean4) | per fold, mean4 (0-4) |
|---|---|---|---|---|---|---|---|---|
| ActProbe (ens) | pooled (registered) | 37.5 | 63.1 | 41.5 | 14.3 | 31.3 | 42.0 | 27.3 / 37.5 / 48.6 / 52.5 / 20.3 |
| ActProbe (ens) | per suite | 30.3 | 19.8 | 44.8 | 19.9 | 36.9 | 40.2 | 23.1 / 18.9 / 42.7 / 38.6 / 27.2 |
| all_gbt | pooled (registered) | 20.3 | 38.4 | 14.4 | 19.2 | 9.0 | 26.0 | 17.1 / 13.9 / 16.4 / 29.3 / 23.8 |
| all_gbt | per suite | 20.9 | 10.0 | 26.0 | 24.9 | 22.7 | 25.3 | 11.6 / 26.1 / 10.8 / 23.1 / 32.0 |
| STAC-Single | pooled (registered) | 16.1 | 40.6 | 1.1 | 11.0 | 11.7 | 21.7 | 24.3 / 9.2 / 17.3 / 14.4 / 20.3 |
| STAC-Single | per suite | 16.0 | 16.1 | 18.2 | 16.5 | 13.3 | 19.9 | 16.2 / 10.4 / 17.1 / 10.9 / 29.7 |
| all_stack | pooled (registered) | 17.6 | 40.1 | 7.6 | 12.6 | 10.1 | 22.5 | 20.9 / 7.9 / 16.0 / 21.2 / 24.0 |
| all_stack | per suite | 17.8 | 12.9 | 20.7 | 24.6 | 13.1 | 23.2 | 14.7 / 10.5 / 11.1 / 22.2 / 31.8 |
| SAFE-MLP (ens) | pooled (registered) | 32.7 | 65.4 | 35.2 | 25.5 | 4.5 | 27.0 | 14.6 / 30.9 / 28.1 / 44.3 / 37.4 |
| SAFE-MLP (ens) | per suite | 30.2 | 1.0 | 47.7 | 39.0 | 33.2 | 25.8 | 3.8 / 38.1 / 21.9 / 36.9 / 43.7 |
| SAFE-LSTM (ens) | pooled (registered) | 30.8 | 47.1 | 49.4 | 24.5 | 2.2 | 26.3 | 28.1 / 28.3 / 18.2 / 51.7 / 24.5 |
| SAFE-LSTM (ens) | per suite | 28.4 | 2.8 | 55.6 | 35.9 | 19.2 | 26.3 | 16.8 / 36.8 / 18.4 / 40.5 / 27.6 |

Per suite and fold (per-suite threshold): ActProbe (ens) LIBERO-10 83.0/4.4/20.0/14.4/0.6, spatial 5.7/53.7/0.0/60.9/84.3, goal 0.0/7.6/50.8/31.1/2.5, object 3.9/10.0/100.0/47.9/21.4; all_gbt LIBERO-10 13.0/4.4/25.5/4.8/8.0, spatial 15.9/19.5/0.0/24.4/64.6, goal 12.0/15.8/4.2/61.1/28.6, object 5.6/64.7/13.4/2.1/26.9; STAC-Single LIBERO-10 39.0/4.4/30.9/10.2/8.6, spatial 10.2/1.6/16.7/30.8/30.3, goal 9.5/18.7/6.3/0.0/52.8, object 6.1/16.8/14.5/2.6/26.9.

## unseen, C (Q58): realised false-alarm rate on test successes at the 15 % target (%)

| detector | threshold | four-suite mean | LIBERO-10 | spatial | goal | object | per-task sd (mean4) | per fold, mean4 (0-4) |
|---|---|---|---|---|---|---|---|---|
| ActProbe (ens) | pooled (registered) | 35.4 | 65.1 | 35.2 | 24.4 | 16.8 | 41.9 | 27.0 / 47.5 / 32.2 / 53.8 / 17.0 |
| ActProbe (ens) | per suite | 26.0 | 11.8 | 35.2 | 27.2 | 29.6 | 35.1 | 8.4 / 32.9 / 20.7 / 43.4 / 21.6 |
| all_gbt | pooled (registered) | 19.7 | 32.1 | 25.2 | 10.9 | 10.5 | 23.9 | 14.5 / 24.9 / 22.5 / 16.6 / 18.7 |
| all_gbt | per suite | 28.2 | 8.7 | 46.4 | 31.7 | 26.0 | 26.8 | 39.7 / 31.7 / 17.8 / 20.6 / 35.5 |
| STAC-Single | pooled (registered) | 16.3 | 41.3 | 1.3 | 10.8 | 11.7 | 21.7 | 24.0 / 8.7 / 20.1 / 14.1 / 19.9 |
| STAC-Single | per suite | 15.3 | 13.2 | 18.2 | 15.3 | 14.4 | 19.7 | 12.5 / 10.1 / 18.9 / 9.5 / 29.1 |

Per suite and fold (per-suite threshold): ActProbe (ens) LIBERO-10 25.0/9.5/16.4/14.4/0.6, spatial 5.7/48.9/0.0/60.9/47.2, goal 0.0/57.9/8.4/50.3/16.1, object 2.8/15.3/58.1/47.9/22.5; all_gbt LIBERO-10 3.0/4.4/26.4/5.4/7.5, spatial 53.4/57.4/2.9/58.3/63.5, goal 95.6/18.1/3.7/15.5/36.0, object 6.7/46.8/38.2/3.1/35.2; STAC-Single LIBERO-10 25.0/4.4/36.4/3.6/8.0, spatial 9.1/0.5/17.8/31.4/30.3, goal 7.0/17.5/5.8/0.0/50.9, object 8.9/17.9/15.6/3.1/26.9.

## unseen, T (Q58): realised false-alarm rate on test successes at the 15 % target (%)

| detector | threshold | four-suite mean | LIBERO-10 | spatial | goal | object | per-task sd (mean4) | per fold, mean4 (0-4) |
|---|---|---|---|---|---|---|---|---|
| ActProbe (ens) | pooled (registered) | 24.4 | 56.8 | 31.6 | 4.9 | 4.3 | 25.3 | 25.8 / 39.3 / 8.4 / 43.6 / 3.5 |
| ActProbe (ens) | per suite | 21.9 | 22.8 | 42.7 | 6.2 | 15.8 | 30.9 | 23.7 / 21.8 / 37.5 / 22.0 / 4.8 |
| all_gbt | pooled (registered) | 19.4 | 34.6 | 22.3 | 12.7 | 8.0 | 23.5 | 20.1 / 27.9 / 10.2 / 24.3 / 11.5 |
| all_gbt | per suite | 20.8 | 19.3 | 32.2 | 15.1 | 16.7 | 27.6 | 40.0 / 23.4 / 18.3 / 16.5 / 13.1 |
| STAC-Single | pooled (registered) | 16.8 | 41.4 | 1.3 | 12.9 | 11.7 | 22.4 | 29.5 / 10.0 / 14.6 / 13.7 / 21.9 |
| STAC-Single | per suite | 20.9 | 23.1 | 14.2 | 34.1 | 12.2 | 26.5 | 40.6 / 10.1 / 13.0 / 12.0 / 35.8 |

Per suite and fold (per-suite threshold): ActProbe (ens) LIBERO-10 87.0/3.6/18.2/24.0/2.9, spatial 5.7/68.4/52.9/60.3/8.4, goal 0.0/5.8/20.4/0.5/2.5, object 2.2/9.5/58.6/3.1/5.5; all_gbt LIBERO-10 12.0/4.4/17.3/49.7/7.5, spatial 100.0/59.5/9.2/12.2/9.6, goal 43.0/15.2/3.7/3.1/15.5, object 5.0/14.7/43.0/1.0/19.8; STAC-Single LIBERO-10 64.0/3.6/22.7/24.0/14.4, spatial 12.5/1.6/5.7/23.1/29.2, goal 81.0/18.7/5.8/0.0/78.9, object 5.0/16.3/17.7/1.0/20.9.

## seen, R (registered protocol): realised false-alarm rate on test successes at the 15 % target (%)

| detector | threshold | four-suite mean | LIBERO-10 | spatial | goal | object | per-task sd (mean4) | per fold, mean4 (0-4) |
|---|---|---|---|---|---|---|---|---|
| ActProbe (ens) | pooled (registered) | 16.0 | 40.4 | 9.3 | 10.4 | 3.8 | 28.6 | 15.4 / 14.7 / 15.6 / 15.5 / 18.9 |
| ActProbe (ens) | per suite | 14.8 | 15.8 | 13.2 | 14.3 | 15.9 | 28.1 | 15.5 / 14.8 / 12.0 / 15.5 / 16.3 |
| all_gbt | pooled (registered) | 16.6 | 43.9 | 5.6 | 7.8 | 9.1 | 20.9 | 15.6 / 16.1 / 15.7 / 16.1 / 19.7 |
| all_gbt | per suite | 14.8 | 15.0 | 13.6 | 13.6 | 17.1 | 17.9 | 15.4 / 14.5 / 11.6 / 14.8 / 17.9 |
| STAC-Single | pooled (registered) | 16.1 | 41.1 | 1.1 | 10.6 | 11.4 | 21.6 | 15.6 / 15.4 / 14.3 / 16.1 / 19.0 |
| STAC-Single | per suite | 14.5 | 15.3 | 12.7 | 14.2 | 15.7 | 16.9 | 12.9 / 14.6 / 13.3 / 14.8 / 16.8 |
| all_stack | pooled (registered) | 15.8 | 41.1 | 2.7 | 8.7 | 10.6 | 21.1 | 14.5 / 15.3 / 13.9 / 16.1 / 19.3 |
| all_stack | per suite | 14.3 | 15.1 | 12.7 | 12.9 | 16.3 | 16.5 | 13.6 / 13.2 / 11.8 / 14.8 / 18.1 |
| SAFE-MLP (ens) | pooled (registered) | 16.5 | 41.3 | 10.9 | 8.6 | 5.1 | 22.3 | 18.3 / 17.0 / 14.8 / 14.6 / 17.6 |
| SAFE-MLP (ens) | per suite | 15.1 | 13.1 | 15.6 | 15.2 | 16.5 | 21.7 | 15.1 / 16.6 / 14.3 / 13.1 / 16.5 |
| SAFE-LSTM (ens) | pooled (registered) | 16.4 | 42.3 | 10.4 | 9.0 | 3.7 | 23.8 | 16.8 / 19.4 / 14.6 / 14.2 / 16.6 |
| SAFE-LSTM (ens) | per suite | 14.4 | 13.5 | 14.9 | 16.2 | 12.8 | 24.0 | 14.8 / 14.2 / 12.1 / 13.8 / 16.9 |

Per suite and fold (per-suite threshold): ActProbe (ens) LIBERO-10 20.4/13.8/6.6/21.9/16.3, spatial 14.1/13.2/13.4/11.6/13.8, goal 12.8/17.3/11.4/12.7/17.4, object 14.8/14.7/16.5/15.8/17.8; all_gbt LIBERO-10 14.1/17.4/5.1/19.7/18.5, spatial 17.8/13.8/6.4/14.2/15.8, goal 10.6/15.1/14.8/12.1/15.6, object 19.0/11.6/20.2/13.1/21.7; STAC-Single LIBERO-10 13.4/18.8/5.1/19.7/19.3, spatial 6.1/15.7/15.3/14.2/12.5, goal 15.6/14.5/14.2/12.1/14.4, object 16.4/9.5/18.6/13.1/21.1.

## Q61 as numbers (inside / outside computed mechanically)

| part | quantity | value | registered range | inside |
|---|---|---|---|---|
| (a) | ActProbe (ens), unseen R, per-suite threshold, four-suite mean FAR | 30.3 | [15, 28] | OUTSIDE |
| (b) | all_gbt, same | 20.9 | [8, 20] | OUTSIDE |
| (c) | STAC-Single, same | 16.0 | [10, 20] | inside |
| (d) | ActProbe - STAC-Single, same (21.4 under the pooled threshold) | 14.3 | < 10 | OUTSIDE |
| (e) | seen R: per-suite minus pooled four-suite mean FAR, every detector | ActProbe (ens) -1.1; all_gbt -1.8; STAC-Single -1.6; all_stack -1.5; SAFE-MLP (ens) -1.4; SAFE-LSTM (ens) -2.0 | |move| < 5 for every detector | inside (ActProbe, all_gbt, STAC-Single); inside (all six detectors with saved scores) |

## Where thresholds and rule parameters come from (read from the code)

| quantity (where reported) | code | calibration / parameter source |
|---|---|---|
| false-alarm rate fpr / tpr, per-task far_sd / far_max at alpha .15 — round-7 test evaluation (§5.11), Q57 (`r9_eval.py` calls `E.panel`, lines 102 / 106), Q58 (`q58_eval.evaluate_protocol` calls `E.panel`, line 184) | `scripts/e3_eval.py: panel` lines 512-518 -> `metrics.alarms` | **pooled over the four suites**: tau from all validation episodes of the fold (`folds[f]['val']`); target = one suite's test episodes; mean4 = mean of suite values |
| the same quantities in Q49 and Q56 | `scripts/q49_lib.py: panel_metrics` lines 248-281 (Q49 `q49_run.py` lines 102-103; Q56 `q56_run.py` line 102) | **pooled over the four suites** (`folds_red[f]['val']` unrestricted), same as e3_eval.panel |
| pooled metric with task prior ('paper_prior', 'pooled: all_gbt with prior') — §5.11, Q57, Q58 | `scripts/e3_eval.py: with_prior` lines 313-330 (called by `panel`, line 470) | **pooled**: Platt coefficients fitted on all validation episodes of the fold (four suites); task prior from the training part per task, unseen tasks fall back to the training failure rate of all four suites (line 320) |
| DR-M5 frontier (levels, differences, 'at 5 % / 10 % realised loss', 'max realised loss', points) — §5.11, Q49, Q56, Q57, Q58, Q58b, Q59 | `scripts/e3_eval.py: frontier_cell` line 735 (units' train / val / test restricted to suite s) -> `decision._setting` (lines 86-110) -> `opv_analysis2.det_global` (lines 234-252); `q49_lib.frontier_suite` lines 186-195 (same restriction) | **per suite in every respect**: tau = split-conformal on the unit's (= the suite's) validation successes; timer from the suite's training-part successes (per task seen; pooled over the suite's tasks unseen, `TrainPooledTimerSetting`); gate rates per task from the suite's training part (seen; gate off unseen); rule parameters chosen on the suite's validation part (`frontier.frontier_points`); task / scene draws per suite (seed BOOT_SEED + 7 + suite index + 50 unseen); mean4 = mean of the suites' curves per draw |
| frontier pooled over 40 tasks ('pooled over 40 tasks: +0.5' in §5.11; `frontier_pooled` in RESULT.json) | `scripts/e3_eval.py: frontier_pooled` lines 887-912 (units line 898 = whole folds) | **pooled over the four suites**: one setting of 40 tasks; tau, timer and rule parameters from all suites' validation / training episodes |
| fixed-budget decision value dec10 / lost10 / dec5 / lost5 and 'decision value at the 10 % fixed budget' (development screen, rounds 7-9; `screen.tsv`; Q57's screen reproduction) | `scripts/e3_screen.py: panel` lines 138-185 (ids of one suite, line 143; `DC.decision(prot, halves, ...)` line 173) -> `decision.decision` / `_setting` | **per suite**: halves of the suite's development episodes; tau, timer, gate and rule parameters from the suite's half; no test-fold evaluation computes dec10 (`e3_eval.py` has no `decision.decision` call) |
| development-screen false alarms far_sd / far_max | `scripts/e3_screen.py: panel` lines 165-170 -> `metrics.alarms` | **per suite** (halves of the suite's episodes, both directions) |
| round-8 rehearsal monitor (R1, Q46) false-alarm spread | `scripts/e3_eval_rim.py` lines 494-503 | LIBERO-10 only: a single suite |
| Q59 (π0 and SmolVLA LIBERO-10 anchor): false alarms, frontier | `scripts/q59_eval.py: evaluate_cell` (e3_eval.panel / frontier_cell on LIBERO-10 episodes only) | within the one suite |
| released-data harness (`scripts/m_eval.py`, `src/method/`): alarms (global and per-task tau), decision rule, timer | `m_eval.alarms` lines 221-255, `m_eval.decision` lines 258-300 (`M.build_setting(b, units, ...)`, units from `R[f]` of setting b; folds `D.read_fold(b, fold)`, `roles` lines 126-135) | **per setting** (pi0_libero, openvla_libero, groot_robocasa, pi05_robocasa, pi05_robocasa_multistage): calibration on the setting's own validation split, pooled over that setting's tasks only; no pooling over settings. The two LIBERO settings hold 10 tasks each (one suite); the RoboCasa settings 22 / 24 / 5 tasks of one benchmark |

**Item 4 (fixed-budget decision values with per-suite thresholds):** not applicable — the only fixed-budget decision values (`dec10`, `lost10`, `dec5`, `lost5`) are those of the development screen, and they are computed per suite already (row above); the test-fold evaluation reports the DR-M5 frontier only, which is per suite.

## Notes (facts of this run)

- **The pooled threshold redistributes alarms between suites.** For every detector it puts most false alarms into
  LIBERO-10, the suite with the longest windows, at 38–65 %, and few into the short suites. With a per-suite
  threshold the suite values move toward the target. STAC-Single, unseen R:

  | | LIBERO-10 | spatial | goal | object | four-suite mean |
  |---|---|---|---|---|---|
  | pooled | 40.6 | 1.1 | 11.0 | 11.7 | 16.1 |
  | per suite | 16.1 | 18.2 | 16.5 | 13.3 | 16.0 |

- **ActProbe's four-suite mean moves less.** On unseen R it goes 37.5 → 30.3 (LIBERO-10 63.1 → 19.8; spatial
  41.5 → 44.8, goal 14.3 → 19.9, object 31.3 → 36.9). Its per-task sd barely changes (42.0 → 40.2). The excess over
  the target remains in three of the four suites.
- **On seen folds,** the per-suite threshold brings every suite to 12.7–17.1 % for every detector. The four-suite
  means move by −1.1 to −2.0 points.
- **Under C and T (Q58) with per-suite thresholds:**

  | | ActProbe | all_gbt | STAC-Single |
  |---|---|---|---|
  | C | 26.0 | 28.2 | 15.3 |
  | T | 21.9 | 20.8 | 20.9 |

- No fit; one run (14:55); the pooled numbers equal the registered ones exactly.
