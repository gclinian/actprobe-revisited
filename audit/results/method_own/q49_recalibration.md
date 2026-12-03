# Q49: per-task standardisation of detector scores from k successes (re-analysis of the saved test scores, token 928f258)

[exp-Q49], written 2026-11-21 02:34:48 CST. Scripts: scripts/q49_lib.py, scripts/q49_repro.py, scripts/q49_run.py, scripts/q49_aggregate.py. Every number: results/method_own/q49_recalibration.json. Post hoc, few-shot protocol (see caveats); promotes nothing.

## Choices fixed before any standardised number

- C1 calibration cell = (fold, role, task), role in {val, test}; in seen folds a task's validation and test episodes are standardised separately, each from successes of its own role (the fold's model scores both).
- C2 draw: numpy default_rng(seed), cells in sorted order, k successes without replacement from the sorted success ids; the same draw for all detectors and for the control; draws for different k are independent (seeds 0-19 each).
- C3 a cell with fewer than k + 5 successes uses all but 5 (listed); a cell with 5 or fewer successes has no per-task calibration: it is standardised with the pooled calls of the calibration episodes of the other tasks of the same (fold, role, suite), nothing of it is removed (listed). This concerns one task only, nom_spatial/pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_plate (1 success per seen cell, 2 per unseen validation cell, 5 in its unseen test cell).
- C4 mean and sd (ddof 0) over all per-call scores of the calibration episodes; sd floored at 1e-6 x the sd of all per-call scores of the detector over val + test of all ten folds.
- C5 frontier: view 'all', task draws, column structure and bootstrap draws from the full episode sets (identical draws to the evaluation); removed episodes just leave their columns. Gate rates and timer come from train episodes (unchanged).
- Reported: mean over the 20 draws, range = min to max over draws; task-level intervals were computed for EVERY draw (full bootstrap, 2,000 draws each); tables show the interval of draw seed 0 and the mean of the bounds over draws. Q49 'inside/outside' is applied mechanically to the mean over draws; the number of draws inside is given too.

## Reproduction (no standardisation, no removal)

Max |difference| to RESULT.json over frontier levels, differences (primary, 5 %, 10 %, task-interval bounds), fpr, far_sd, paper, run25: 1.4e-14 (results/method_own/q49_repro.json).

| protocol | level all_gbt / ActProbe / STAC / SAFE-LSTM | all_gbt - ActProbe | STAC - ActProbe | all_gbt - STAC | all_gbt - SAFE-LSTM | fpr all_gbt / ActProbe / STAC / SAFE-LSTM |
|---|---|---|---|---|---|---|
| unseen | 57.2 / 49.9 / 55.5 / 40.1 | +7.3 [+0.8, +13.2] | +5.6 [-0.2, +11.3] | +1.7 [-1.9, +4.4] | +17.1 [+10.3, +23.8] | 20.3 / 37.5 / 16.1 / 30.8 |
| seen | 64.1 / 64.6 / 61.0 / 58.4 | -0.5 [-2.1, +1.4] | -3.5 [-5.6, -1.7] | +3.0 [+1.7, +4.6] | +5.6 [+1.5, +8.2] | 16.6 / 16.0 / 16.1 / 16.4 |

## unseen folds

Frontier levels (3-12 % mean, points of failing-attempt time saved), mean over draws (min to max):

| k | condition | removed eps (val+test) | all_gbt | ActProbe (ens) | STAC-Single | SAFE-LSTM (ens) | gate + timer |
|---|---|---|---|---|---|---|---|
| – | registered | 0 | 57.2 | 49.9 | 55.5 | 40.1 | 29.7 |
| 5 | control | 975 | 57.0 (55.6-57.9) | 49.4 (45.9-51.5) | 55.5 (54.6-56.3) | 39.5 (35.3-41.8) | 29.8 (29.6-30.1) |
| 5 | standardised | 975 | 48.1 (44.6-52.2) | 40.1 (34.0-45.3) | 48.4 (44.8-51.5) | 37.5 (32.6-42.2) | 29.8 (29.6-30.1) |
| 10 | control | 1942 | 56.7 (55.6-57.9) | 48.9 (46.3-51.5) | 55.0 (53.9-55.7) | 39.5 (36.4-42.6) | 30.1 (29.7-30.5) |
| 10 | standardised | 1942 | 48.6 (44.3-52.8) | 40.7 (34.9-46.8) | 48.7 (45.5-52.2) | 36.3 (32.2-39.1) | 30.1 (29.7-30.5) |
| 20 | control | 3696 | 54.7 (47.4-57.6) | 48.3 (43.4-52.3) | 54.1 (52.5-55.9) | 40.0 (35.3-44.8) | 30.4 (30.1-31.0) |
| 20 | standardised | 3696 | 48.2 (40.9-54.8) | 40.3 (33.3-45.5) | 48.5 (43.4-54.0) | 35.5 (30.0-38.8) | 30.4 (30.1-31.0) |

Frontier differences, 3-12 % mean: mean over draws (min to max) [task interval of draw 0] {mean interval bounds over draws; draws whose interval includes 0}:

| k | condition | all_gbt - ActProbe | STAC - ActProbe | all_gbt - STAC | all_gbt - SAFE-LSTM |
|---|---|---|---|---|---|
| – | registered | +7.3 [+0.8, +13.2] | +5.6 [-0.2, +11.3] | +1.7 [-1.9, +4.4] | +17.1 [+10.3, +23.8] |
| 5 | control | +7.6 (+5.0 to +11.6) [+0.7, +13.3] {+0.9, +13.4; 4/20} | +6.1 (+3.7 to +9.5) [-0.6, +11.2] {-0.1, +11.5; 10/20} | +1.5 (+0.1 to +2.5) [-1.7, +5.1] {-2.1, +4.5; 20/20} | +17.5 (+14.7 to +21.8) [+11.4, +24.7] {+10.6, +24.3; 0/20} |
| 5 | standardised | +8.0 (+3.0 to +14.6) [-0.5, +12.1] {+1.0, +14.2; 6/20} | +8.2 (+2.9 to +13.0) [-1.1, +11.5] {+1.3, +13.6; 5/20} | -0.3 (-2.9 to +1.6) [-2.7, +4.1] {-3.8, +4.1; 20/20} | +10.6 (+6.7 to +14.4) [+4.2, +19.5] {+3.0, +18.1; 1/20} |
| 10 | control | +7.7 (+5.9 to +9.5) [+0.3, +15.2] {+1.3, +13.5; 4/20} | +6.0 (+2.7 to +8.9) [-0.1, +13.5] {+0.2, +11.7; 9/20} | +1.7 (+0.3 to +3.2) [-3.2, +4.8] {-2.2, +5.0; 20/20} | +17.1 (+14.2 to +20.5) [+9.1, +25.0] {+10.3, +24.8; 0/20} |
| 10 | standardised | +7.9 (+2.6 to +12.1) [-1.4, +10.9] {+1.7, +13.8; 6/20} | +8.0 (+3.3 to +12.7) [-0.1, +10.2] {+1.5, +13.1; 4/20} | -0.1 (-2.4 to +2.1) [-4.8, +3.8] {-3.3, +4.2; 20/20} | +12.3 (+7.6 to +19.1) [+5.6, +19.6] {+5.1, +20.2; 0/20} |
| 20 | control | +6.4 (+2.1 to +13.2) [-2.1, +9.9] {-0.6, +13.0; 12/20} | +5.7 (+1.5 to +11.5) [-2.1, +8.4] {-0.5, +11.4; 13/20} | +0.7 (-5.9 to +4.3) [-4.0, +5.1] {-4.1, +5.1; 20/20} | +14.8 (+10.3 to +18.0) [+4.5, +19.5] {+8.1, +22.5; 0/20} |
| 20 | standardised | +7.9 (-0.4 to +12.6) [+3.0, +16.6] {+1.3, +13.8; 5/20} | +8.2 (+0.8 to +14.0) [+3.3, +15.9] {+1.0, +13.3; 5/20} | -0.3 (-3.8 to +2.8) [-4.4, +4.0] {-3.6, +4.7; 20/20} | +12.7 (+4.4 to +19.4) [+3.4, +21.1] {+4.2, +19.7; 3/20} |

At 5 % / at 10 % realised loss (mean over draws):

| k | condition | all_gbt - ActProbe at 5 % / 10 % | STAC - ActProbe at 5 % / 10 % | all_gbt - STAC at 5 % / 10 % | all_gbt - SAFE-LSTM at 5 % / 10 % |
|---|---|---|---|---|---|
| – | registered | +9.6 / +7.6 | +6.3 / +6.6 | +3.3 / +1.0 | +18.1 / +18.3 |
| 5 | control | +9.8 / +6.9 | +7.3 / +6.0 | +2.5 / +1.0 | +19.0 / +18.0 |
| 5 | standardised | +8.6 / +7.0 | +9.3 / +7.2 | -0.8 / -0.2 | +11.4 / +10.1 |
| 10 | control | +9.7 / +7.0 | +6.8 / +5.5 | +3.0 / +1.5 | +18.8 / +16.9 |
| 10 | standardised | +8.5 / +7.0 | +8.9 / +6.8 | -0.4 / +0.3 | +13.0 / +12.3 |
| 20 | control | +7.4 / +5.4 | +6.2 / +5.0 | +1.2 / +0.4 | +14.9 / +14.7 |
| 20 | standardised | +9.5 / +5.4 | +10.3 / +5.6 | -0.8 / -0.2 | +13.3 / +11.6 |

Realised false-alarm rate on successes at the 15 % target (fpr, %) / per-task sd of the false-alarm rate (far_sd) / pooled paper metric q .25, four-suite means, mean over draws (fpr range):

| k | condition | all_gbt fpr / far_sd / paper | ActProbe (ens) fpr / far_sd / paper | STAC-Single fpr / far_sd / paper | SAFE-LSTM (ens) fpr / far_sd / paper |
|---|---|---|---|---|---|
| – | registered | 20.3 / 26.0 / 75.1 | 37.5 / 42.0 / 70.4 | 16.1 / 21.7 / 74.5 | 30.8 / 26.3 / 58.8 |
| 5 | control | 21.8 (20.7-22.5) / 27.1 / 75.1 | 40.3 (39.2-41.2) / 43.6 / 70.4 | 16.5 (15.9-17.0) / 21.9 / 74.5 | 33.7 (32.6-34.5) / 28.0 / 58.8 |
| 5 | standardised | 18.7 (11.3-24.2) / 20.6 / 73.1 | 12.1 (10.1-17.3) / 18.3 / 68.7 | 15.1 (11.7-18.1) / 20.2 / 71.8 | 9.2 (4.7-12.1) / 11.4 / 59.6 |
| 10 | control | 24.4 (22.4-25.9) / 28.8 / 75.1 | 43.8 (42.5-44.5) / 44.9 / 70.4 | 17.4 (16.4-18.7) / 22.3 / 74.6 | 37.9 (37.2-38.6) / 28.5 / 58.9 |
| 10 | standardised | 19.6 (16.2-24.2) / 21.6 / 73.1 | 13.9 (10.5-20.9) / 19.8 / 68.2 | 15.3 (13.0-18.1) / 20.2 / 71.7 | 8.4 (5.4-11.8) / 11.0 / 58.9 |
| 20 | control | 19.8 (15.7-23.2) / 26.2 / 75.3 | 37.4 (35.4-39.1) / 42.3 / 70.4 | 15.5 (14.1-16.8) / 22.0 / 74.7 | 31.3 (27.5-33.5) / 26.7 / 59.1 |
| 20 | standardised | 18.0 (12.1-24.1) / 20.7 / 72.9 | 13.9 (10.4-18.5) / 20.6 / 67.9 | 13.0 (9.7-16.8) / 18.5 / 71.0 | 7.7 (6.1-9.6) / 9.8 / 57.8 |

Check (same-task AUROC q .25 must be unchanged by a per-task affine map; standardised vs control on the same episodes, max |difference| over draws, detectors, suites):

- k = 5: run25 (probes tie-snapped at 1e-6 as in the evaluation) 3.27e-02; run25_exact (no snapping) 0.00e+00; cells with fewer than k + 5 successes: 5 (of which with no per-task calibration, rule C3: 5); same-task AUROC of all_gbt / ActProbe in the control: 73.1 / 70.4
- k = 10: run25 (probes tie-snapped at 1e-6 as in the evaluation) 2.91e-02; run25_exact (no snapping) 0.00e+00; cells with fewer than k + 5 successes: 9 (of which with no per-task calibration, rule C3: 5); same-task AUROC of all_gbt / ActProbe in the control: 73.0 / 70.5
- k = 20: run25 (probes tie-snapped at 1e-6 as in the evaluation) 5.41e-02; run25_exact (no snapping) 0.00e+00; cells with fewer than k + 5 successes: 37 (of which with no per-task calibration, rule C3: 5); same-task AUROC of all_gbt / ActProbe in the control: 73.1 / 70.5

## seen folds

Frontier levels (3-12 % mean, points of failing-attempt time saved), mean over draws (min to max):

| k | condition | removed eps (val+test) | all_gbt | ActProbe (ens) | STAC-Single | SAFE-LSTM (ens) | gate + timer |
|---|---|---|---|---|---|---|---|
| – | registered | 0 | 64.1 | 64.6 | 61.0 | 58.4 | 43.4 |
| 5 | control | 1890 | 63.5 (62.0-65.4) | 64.0 (62.7-66.5) | 59.9 (58.6-61.1) | 59.5 (58.2-60.6) | 43.8 (42.8-44.5) |
| 5 | standardised | 1890 | 54.9 (53.7-56.3) | 47.1 (45.6-49.6) | 53.9 (52.6-55.7) | 44.9 (41.9-46.9) | 43.8 (42.8-44.5) |
| 10 | control | 3412 | 61.0 (58.4-63.2) | 62.0 (58.7-64.0) | 58.0 (55.9-60.0) | 57.8 (56.0-59.7) | 43.2 (41.5-45.8) |
| 10 | standardised | 3412 | 54.5 (50.4-56.5) | 47.1 (44.1-50.4) | 53.7 (50.6-56.4) | 44.0 (41.9-46.4) | 43.2 (41.5-45.8) |
| 20 | control | 3945 | 59.0 (54.9-62.3) | 59.3 (54.8-62.3) | 56.2 (52.8-59.4) | 54.6 (51.8-56.8) | 41.4 (37.9-44.9) |
| 20 | standardised | 3945 | 52.6 (49.7-56.0) | 46.9 (42.6-50.7) | 52.4 (49.0-55.3) | 42.8 (39.5-45.9) | 41.4 (37.9-44.9) |

Frontier differences, 3-12 % mean: mean over draws (min to max) [task interval of draw 0] {mean interval bounds over draws; draws whose interval includes 0}:

| k | condition | all_gbt - ActProbe | STAC - ActProbe | all_gbt - STAC | all_gbt - SAFE-LSTM |
|---|---|---|---|---|---|
| – | registered | -0.5 [-2.1, +1.4] | -3.5 [-5.6, -1.7] | +3.0 [+1.7, +4.6] | +5.6 [+1.5, +8.2] |
| 5 | control | -0.5 (-1.7 to +1.1) [-3.5, +1.9] {-2.5, +2.3; 20/20} | -4.1 (-5.6 to -2.4) [-6.6, -0.9] {-6.3, -0.8; 4/20} | +3.6 (+2.5 to +4.6) [+1.0, +4.9] {+1.5, +5.2; 0/20} | +4.1 (+2.8 to +6.1) [-0.3, +7.7] {+0.2, +8.1; 9/20} |
| 5 | standardised | +7.9 (+5.4 to +10.6) [+3.4, +11.6] {+3.0, +11.6; 0/20} | +6.9 (+4.6 to +8.8) [+2.4, +10.7] {+1.9, +10.4; 2/20} | +1.0 (-0.7 to +2.2) [-2.1, +3.9] {-1.4, +3.8; 20/20} | +10.0 (+7.0 to +13.2) [+5.1, +16.5] {+4.7, +16.0; 0/20} |
| 10 | control | -0.9 (-2.4 to -0.0) [-3.1, +3.2] {-3.5, +2.5; 20/20} | -3.9 (-5.9 to -2.2) [-6.3, +0.1] {-6.6, -0.2; 10/20} | +3.0 (+1.6 to +4.6) [+0.0, +5.6] {+0.5, +5.4; 5/20} | +3.2 (+1.1 to +4.9) [+0.3, +9.7] {-0.8, +7.9; 15/20} |
| 10 | standardised | +7.4 (+4.1 to +9.4) [+1.5, +8.7] {+2.5, +11.5; 1/20} | +6.7 (+4.4 to +9.0) [+1.8, +8.8] {+1.5, +10.4; 3/20} | +0.7 (-1.0 to +2.6) [-3.5, +2.9] {-2.2, +4.2; 19/20} | +10.5 (+6.1 to +13.9) [+4.9, +15.5] {+4.5, +16.2; 0/20} |
| 20 | control | -0.3 (-2.0 to +1.2) [-2.5, +4.3] {-3.1, +3.1; 20/20} | -3.1 (-5.3 to -1.4) [-6.2, +1.2] {-6.3, +0.3; 9/20} | +2.8 (+1.3 to +4.1) [+0.7, +6.2] {+0.5, +5.4; 3/20} | +4.4 (+2.1 to +7.7) [+0.6, +9.6] {+0.1, +8.9; 11/20} |
| 20 | standardised | +5.8 (+3.6 to +8.5) [+0.5, +10.5] {+0.7, +10.0; 4/20} | +5.5 (+3.2 to +10.9) [-0.1, +9.8] {+0.1, +9.1; 10/20} | +0.2 (-2.4 to +1.5) [-3.2, +4.1] {-2.5, +4.0; 20/20} | +9.8 (+6.5 to +13.0) [+4.1, +15.9] {+4.0, +15.7; 0/20} |

At 5 % / at 10 % realised loss (mean over draws):

| k | condition | all_gbt - ActProbe at 5 % / 10 % | STAC - ActProbe at 5 % / 10 % | all_gbt - STAC at 5 % / 10 % | all_gbt - SAFE-LSTM at 5 % / 10 % |
|---|---|---|---|---|---|
| – | registered | -0.4 / -0.7 | -4.5 / -2.9 | +4.0 / +2.3 | +6.9 / +5.6 |
| 5 | control | -0.3 / -1.1 | -5.2 / -3.9 | +4.9 / +2.9 | +3.8 / +4.1 |
| 5 | standardised | +9.8 / +6.7 | +8.5 / +5.7 | +1.2 / +1.0 | +10.6 / +9.6 |
| 10 | control | -1.7 / -0.1 | -5.0 / -2.9 | +3.3 / +2.8 | +1.6 / +4.2 |
| 10 | standardised | +8.1 / +6.9 | +7.7 / +5.6 | +0.3 / +1.3 | +10.4 / +11.2 |
| 20 | control | -1.3 / +0.6 | -4.0 / -1.9 | +2.6 / +2.5 | +3.2 / +6.0 |
| 20 | standardised | +6.1 / +5.9 | +6.8 / +4.5 | -0.7 / +1.4 | +8.3 / +11.9 |

Realised false-alarm rate on successes at the 15 % target (fpr, %) / per-task sd of the false-alarm rate (far_sd) / pooled paper metric q .25, four-suite means, mean over draws (fpr range):

| k | condition | all_gbt fpr / far_sd / paper | ActProbe (ens) fpr / far_sd / paper | STAC-Single fpr / far_sd / paper | SAFE-LSTM (ens) fpr / far_sd / paper |
|---|---|---|---|---|---|
| – | registered | 16.6 / 20.9 / 83.6 | 16.0 / 28.6 / 83.9 | 16.1 / 21.6 / 78.7 | 16.4 / 23.8 / 79.4 |
| 5 | control | 16.0 (14.7-16.8) / 21.0 / 84.0 | 15.5 (14.8-16.1) / 29.9 / 84.7 | 16.1 (14.0-17.2) / 21.9 / 79.0 | 16.2 (15.0-17.5) / 24.8 / 80.2 |
| 5 | standardised | 14.6 (11.8-17.6) / 14.8 / 73.7 | 16.0 (12.6-18.3) / 15.8 / 72.6 | 15.0 (11.6-17.4) / 15.9 / 72.2 | 15.2 (11.1-18.4) / 13.5 / 55.7 |
| 10 | control | 13.7 (12.6-14.7) / 20.7 / 83.5 | 12.0 (11.4-12.8) / 22.6 / 84.2 | 13.6 (12.8-14.8) / 20.4 / 78.8 | 11.2 (10.1-12.7) / 20.0 / 79.9 |
| 10 | standardised | 14.0 (11.4-16.0) / 15.0 / 74.3 | 15.4 (12.5-17.5) / 15.7 / 73.6 | 14.2 (11.6-16.7) / 16.2 / 72.5 | 16.4 (12.7-20.6) / 16.3 / 56.1 |
| 20 | control | 14.9 (12.5-16.3) / 20.6 / 82.2 | 14.3 (13.3-15.7) / 22.1 / 81.7 | 14.4 (11.6-16.1) / 20.3 / 77.9 | 13.8 (12.9-15.5) / 19.6 / 76.9 |
| 20 | standardised | 12.7 (10.1-15.0) / 14.9 / 74.7 | 14.1 (10.8-18.4) / 15.6 / 73.8 | 12.6 (10.4-14.6) / 16.2 / 72.7 | 13.4 (11.5-15.8) / 16.7 / 58.6 |

Check (same-task AUROC q .25 must be unchanged by a per-task affine map; standardised vs control on the same episodes, max |difference| over draws, detectors, suites):

- k = 5: run25 (probes tie-snapped at 1e-6 as in the evaluation) 0.00e+00; run25_exact (no snapping) 0.00e+00; cells with fewer than k + 5 successes: 38 (of which with no per-task calibration, rule C3: 10); same-task AUROC of all_gbt / ActProbe in the control: 73.1 / 71.1
- k = 10: run25 (probes tie-snapped at 1e-6 as in the evaluation) 0.00e+00; run25_exact (no snapping) 0.00e+00; cells with fewer than k + 5 successes: 146 (of which with no per-task calibration, rule C3: 10); same-task AUROC of all_gbt / ActProbe in the control: 72.2 / 70.4
- k = 20: run25 (probes tie-snapped at 1e-6 as in the evaluation) 0.00e+00; run25_exact (no snapping) 0.00e+00; cells with fewer than k + 5 successes: 400 (of which with no per-task calibration, rule C3: 10); same-task AUROC of all_gbt / ActProbe in the control: 72.2 / 70.0

## Q49 at k = 10 (values, registered range, inside/outside mechanically on the mean over draws)

| part | value (mean over 20 draws) | min to max | registered range | inside | draws inside | reference |
|---|---|---|---|---|---|---|
| a: ActProbe fpr at 15 % target, unseen (std) | +13.9 | +10.5 to +20.9 | [10, 22] | inside | 20/20 | registered +37.5; control_mean +43.8 |
| b: all_gbt - ActProbe 3-12 %, unseen (std) | +7.9 | +2.6 to +12.1 | [-2, 4] | outside | 1/20 | registered +7.3; control_mean +7.7; task interval draw 0 [-1.4, +10.9] (includes 0: True; draws with interval including 0: 6/20) |
| c: STAC-Single - ActProbe 3-12 %, unseen (std) | +8.0 | +3.3 to +12.7 | [-4, 2] | outside | 0/20 | registered +5.6; control_mean +6.0; task interval draw 0 [-0.1, +10.2] |
| d: change of all_gbt level, unseen (std - registered 57.2) | -8.6 | -12.9 to -4.4 | [-3, 3] | outside | 0/20 | registered_level +57.2; std_level_mean +48.6; change vs control of the same draw -8.1 |
| e: change of all_gbt - ActProbe, seen (std - registered -0.5) | +7.9 | +4.6 to +9.9 | [-2, 2] | outside | 0/20 | registered -0.5; std_mean +7.4; task interval draw 0 [+1.5, +8.7]; change vs control of the same draw +8.3 |

Part (b) also requires a task-level interval including zero; the interval of draw 0 and the count over draws are given in the row.

## Caveats

- Few-shot protocol, not the registered zero-shot one: the calibration successes of a test task come from that task's TEST episodes (and, of a validation task, from its validation episodes); the k episodes are removed from evaluation, but the deployment it models needs k known successes of every new task before monitoring starts.
- Calibration uses outcome labels (it picks successes), so the standardised detectors are not label-free at test time.
- Seen folds have only 14-20 episodes per task and role (median 14 successes in val, 18 in test): with k = 10 about half of the seen cells, with k = 20 all of them, fall under 'all but 5', so the seen rows remove most successes of every task and the remaining evaluation is small (counts in the json, n_removed / n_eval).
- Removing successes changes the denominators of realised loss and the composition of the frontier; compare standardised rows with the control row of the same k, not only with the registered row.
- One task (black bowl on the ramekin, almost always failing) has no spare successes; it is standardised with the other tasks' calibration statistics (rule C3), i.e. it is NOT per-task calibrated.
- Per-suite frontiers do not always cover the 3-12 % range (curves held flat beyond the last point as in the evaluation); coverage per suite and condition for draw 0 is in the json.
- Post hoc analysis of test folds already evaluated once (Q49 registered after the evaluation, before any standardised number).
- 'removed eps (val+test)' is summed over the five folds of a protocol; a campaign-1 episode is a validation episode of several folds, so it can be counted more than once (test parts are disjoint: unseen test removals 195 / 390 / 780 of 4,000 for k = 5 / 10 / 20; seen test removals 961 / 1,801 / 2,298 of 4,000, see n_removed_test in the json).
- Same-task check: with the evaluation's tie snapping at 1e-6 (probes), rescaling changes a few tie groups, so run25 moves by up to 0.05 points on unseen folds; without snapping (run25_exact) it is identical (0.0) everywhere.
- Run history: the first launch crashed in its first job (column count bug, fixed by a copy of candidates_cols taking n; reproduction re-checked exact); the second launch ran with multi-threaded BLAS and was stopped at the coordinator's request after 3 jobs; the final run used one thread per worker (3 workers, nice 15); the 3 multi-threaded jobs, kept in scratch/q49/jobs_multithread/, are identical to the final ones where compared (max difference 0).
