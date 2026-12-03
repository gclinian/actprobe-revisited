# Failure types x LEARNED probes (F-types round 4, B3)

Built 2026-11-20 23:16 by scripts/owntypes_probes.py. Episodes: 4000 (722 failures, labels_v3); probe scores of the F-audit all40 SEEN folds (5 folds x 3 seeds per variant; each episode is a test episode exactly once per seed; twins share a fold). Probe cells = mean over the 3 seeds, (in brackets) = the seed-ensemble score. Reference set everywhere = same task AND same test fold (200 groups). stac_single recomputed on the same episodes and groups. `*` = < 100 pairs. Merged types as in failure_types.md.


mapping check: 4000 of 4000 episodes found in every one of the 15 (variant, seed) score sets, each exactly once per seed; label (1 = failure) == not success, length == number of policy calls == len(scores), task_id == task: all equal (assert).


## Answers (computed from the tables below)

(1) misplace / lost_object visibility: misplace: AUROC at K=10 / 25 % stac_single 0.60 / 0.57, safe_lstm 0.54 / 0.53, safe_mlp 0.56 / 0.54, full 0.56 / 0.58; not before the clock: stac_single 72 %, safe_lstm 80 %, safe_mlp 85 %, full 77 % | lost_object: AUROC at K=10 / 25 % stac_single 0.63 / 0.64, safe_lstm 0.51 / 0.51, safe_mlp 0.55 / 0.56, full 0.65 / 0.62; not before the clock: stac_single 54 %, safe_lstm 67 %, safe_mlp 72 %, full 64 %.

(2) pre-event excess over chance (all failures with a t_event, alarm >= 1 call / >= 2 s before the event, pp): stac_single +11.8 / +6.9; full +7.0 / +3.7; feat_only +6.9 / +4.2; lang_only -0.2 / -0.0; safe_mlp -1.3 / -2.1; safe_lstm +3.1 / +0.2.

(3) discordant twins, share with the failing twin higher at K = 10 / 25 % (all failure types): stac_single 0.71 / 0.62; full 0.69 / 0.61; feat_only 0.68 / 0.61; lang_only 0.50 / 0.50; safe_mlp 0.65 / 0.59; safe_lstm 0.65 / 0.59.


## P-T4: same-task, same-fold AUROC per failure type

| type | K | stac_single | full | feat_only | lang_only | safe_mlp | safe_lstm | pairs / (task, fold) groups / failures of the type |
|---|---|---|---|---|---|---|---|---|
| grasp_fail | 5 | 0.55 | 0.53 (0.54) | 0.53 (0.53) | 0.50 (0.50) | 0.58 (0.60) | 0.58 (0.59) | 4508 / 124 / 384 |
| grasp_fail | 10 | 0.84 | 0.84 (0.85) | 0.83 (0.83) | 0.50 (0.50) | 0.75 (0.75) | 0.73 (0.75) | 4068 / 121 / 384 |
| grasp_fail | 20 | 0.78 | 0.79 (0.79) | 0.77 (0.78) | 0.50 (0.50) | 0.72 (0.75) | 0.77 (0.78) | 1937 / 55 / 384 |
| grasp_fail | 25% | 0.75 | 0.73 (0.74) | 0.72 (0.73) | 0.50 (0.50) | 0.68 (0.69) | 0.67 (0.68) | 4508 / 124 / 384 |
| misplace | 5 | 0.55 | 0.53 (0.57) | 0.49 (0.48) | 0.50 (0.50) | 0.51 (0.51) | 0.51 (0.50) | 1548 / 63 / 122 |
| misplace | 10 | 0.60 | 0.56 (0.59) | 0.51 (0.51) | 0.50 (0.50) | 0.56 (0.58) | 0.54 (0.54) | 1251 / 60 / 122 |
| misplace | 20 | 0.61 | 0.62 (0.63) | 0.66 (0.67) | 0.50 (0.50) | 0.69 (0.72) | 0.69 (0.71) | 459 / 28 / 122 |
| misplace | 25% | 0.57 | 0.58 (0.59) | 0.53 (0.53) | 0.50 (0.50) | 0.54 (0.54) | 0.53 (0.53) | 1548 / 63 / 122 |
| lost_object | 5 | 0.55 | 0.49 (0.51) | 0.44 (0.45) | 0.50 (0.50) | 0.48 (0.48) | 0.44 (0.45) | 740 / 38 / 54 |
| lost_object | 10 | 0.63 | 0.65 (0.65) | 0.60 (0.61) | 0.50 (0.50) | 0.55 (0.57) | 0.51 (0.52) | 619 / 38 / 54 |
| lost_object | 20 | 0.77 | 0.77 (0.73) | 0.71 (0.72) | 0.50 (0.50) | 0.68 (0.71) | 0.62 (0.66) | 336 / 25 / 54 |
| lost_object | 25% | 0.64 | 0.62 (0.63) | 0.58 (0.59) | 0.50 (0.50) | 0.56 (0.57) | 0.51 (0.53) | 740 / 38 / 54 |
| wrong_object | 5 | 0.55 | 0.50 (0.51) | 0.37 (0.38) | 0.50 (0.50) | 0.52 (0.54) | 0.56 (0.59) | 272 / 18 / 46 |
| wrong_object | 10 | 0.86 | 0.82 (0.85) | 0.78 (0.78) | 0.50 (0.50) | 0.73 (0.72) | 0.78 (0.79) | 252 / 18 / 46 |
| wrong_object | 20 | 0.85 | 0.87 (0.85) | 0.84 (0.84) | 0.50 (0.50) | 0.94 (0.95) | 0.85 (0.85) | 143 / 9 / 46 |
| wrong_object | 25% | 0.71 | 0.70 (0.71) | 0.64 (0.63) | 0.50 (0.50) | 0.64 (0.66) | 0.67 (0.69) | 272 / 18 / 46 |
| articulation_fail | 5 | 0.74 | 0.67 (0.69) | 0.73 (0.74) | 0.50 (0.50) | 0.59 (0.60) | 0.62 (0.64) | 416 / 13 / 25 |
| articulation_fail | 10 | 0.72 | 0.72 (0.70) | 0.80 (0.82) | 0.50 (0.50) | 0.84 (0.84) | 0.87 (0.92) | 348 / 12 / 25 |
| articulation_fail | 20 | 0.89 | 0.86 (0.86) | 0.81 (0.82) | 0.50 (0.50) | 0.88 (0.87) | 0.89 (0.91) | 163 / 10 / 25 |
| articulation_fail | 25% | 0.82 | 0.77 (0.76) | 0.80 (0.80) | 0.50 (0.50) | 0.82 (0.82) | 0.76 (0.83) | 416 / 13 / 25 |
| carry_no_place | 5 | 0.53 | 0.36 (0.30) | 0.48 (0.49) | 0.50 (0.50) | 0.60 (0.61) | 0.59 (0.58) | 334 / 22 / 25 |
| carry_no_place | 10 | 0.60 | 0.52 (0.48) | 0.58 (0.58) | 0.50 (0.50) | 0.66 (0.69) | 0.60 (0.59) | 310 / 22 / 25 |
| carry_no_place | 20 | 0.61 | 0.60 (0.58) | 0.57 (0.55) | 0.50 (0.50) | 0.58 (0.59) | 0.61 (0.60) | 152 / 16 / 25 |
| carry_no_place | 25% | 0.63 | 0.53 (0.48) | 0.58 (0.58) | 0.50 (0.50) | 0.63 (0.65) | 0.62 (0.62) | 334 / 22 / 25 |
| slow | 5 | 0.52 | 0.47 (0.53) | 0.55 (0.56) | 0.50 (0.50) | 0.64 (0.61) | 0.55 (0.56) | 179 / 14 / 17 |
| slow | 10 | 0.77 | 0.71 (0.68) | 0.66 (0.68) | 0.50 (0.50) | 0.68 (0.66) | 0.70 (0.69) | 158 / 13 / 17 |
| slow | 20 | 0.80 | 0.86 (0.83) | 0.82 (0.85) | 0.50 (0.50) | 0.63 (0.66) | 0.77 (0.74) | 98 / 11 / 17 * |
| slow | 25% | 0.73 | 0.66 (0.64) | 0.64 (0.67) | 0.50 (0.50) | 0.65 (0.65) | 0.66 (0.65) | 179 / 14 / 17 |
| other | 5 | 0.64 | 0.62 (0.64) | 0.61 (0.60) | 0.50 (0.50) | 0.60 (0.59) | 0.49 (0.49) | 615 / 26 / 49 |
| other | 10 | 0.83 | 0.82 (0.84) | 0.77 (0.78) | 0.50 (0.50) | 0.70 (0.70) | 0.65 (0.64) | 563 / 26 / 49 |
| other | 20 | 0.78 | 0.79 (0.80) | 0.69 (0.69) | 0.50 (0.50) | 0.67 (0.68) | 0.60 (0.59) | 256 / 15 / 49 |
| other | 25% | 0.70 | 0.69 (0.70) | 0.67 (0.67) | 0.50 (0.50) | 0.62 (0.60) | 0.53 (0.53) | 615 / 26 / 49 |
| ALL_FAILURES | 5 | 0.56 | 0.53 (0.55) | 0.53 (0.52) | 0.50 (0.50) | 0.56 (0.57) | 0.55 (0.56) | 8612 / 173 / 722 |
| ALL_FAILURES | 10 | 0.76 | 0.76 (0.76) | 0.74 (0.74) | 0.50 (0.50) | 0.69 (0.70) | 0.68 (0.69) | 7569 / 166 / 722 |
| ALL_FAILURES | 20 | 0.76 | 0.77 (0.76) | 0.74 (0.75) | 0.50 (0.50) | 0.72 (0.74) | 0.74 (0.74) | 3544 / 75 / 722 |
| ALL_FAILURES | 25% | 0.70 | 0.68 (0.69) | 0.67 (0.67) | 0.50 (0.50) | 0.64 (0.65) | 0.62 (0.63) | 8612 / 173 / 722 |


Fold restriction for stac_single (task-only pairs as in failure_types.md vs task-and-fold pairs here): mean change -0.002, range -0.046 .. +0.026 over 36 cells.


| type | K | stac_single AUROC task pairs | pairs | task+fold pairs | pairs |
|---|---|---|---|---|---|
| grasp_fail | 5 | 0.552 | 22699 | 0.547 | 4508 |
| grasp_fail | 10 | 0.835 | 20415 | 0.836 | 4068 |
| grasp_fail | 20 | 0.790 | 9687 | 0.783 | 1937 |
| grasp_fail | 25% | 0.741 | 22699 | 0.747 | 4508 |
| misplace | 5 | 0.536 | 7820 | 0.547 | 1548 |
| misplace | 10 | 0.571 | 6359 | 0.597 | 1251 |
| misplace | 20 | 0.639 | 2292 | 0.610 | 459 |
| misplace | 25% | 0.566 | 7820 | 0.572 | 1548 |
| lost_object | 5 | 0.540 | 3737 | 0.546 | 740 |
| lost_object | 10 | 0.663 | 3165 | 0.635 | 619 |
| lost_object | 20 | 0.793 | 1721 | 0.774 | 336 |
| lost_object | 25% | 0.655 | 3737 | 0.638 | 740 |
| wrong_object | 5 | 0.536 | 1369 | 0.548 | 272 |
| wrong_object | 10 | 0.847 | 1265 | 0.857 | 252 |
| wrong_object | 20 | 0.899 | 703 | 0.853 | 143 |
| wrong_object | 25% | 0.717 | 1369 | 0.710 | 272 |
| articulation_fail | 5 | 0.783 | 2135 | 0.744 | 416 |
| articulation_fail | 10 | 0.739 | 1767 | 0.721 | 348 |
| articulation_fail | 20 | 0.878 | 819 | 0.890 | 163 |
| articulation_fail | 25% | 0.816 | 2135 | 0.820 | 416 |
| carry_no_place | 5 | 0.528 | 1674 | 0.527 | 334 |
| carry_no_place | 10 | 0.603 | 1563 | 0.603 | 310 |
| carry_no_place | 20 | 0.613 | 742 | 0.612 | 152 |
| carry_no_place | 25% | 0.609 | 1674 | 0.629 | 334 |
| slow | 5 | 0.545 | 895 | 0.520 | 179 |
| slow | 10 | 0.752 | 773 | 0.766 | 158 |
| slow | 20 | 0.810 | 485 | 0.796 | 98 |
| slow | 25% | 0.726 | 895 | 0.726 | 179 |
| other | 5 | 0.622 | 3147 | 0.642 | 615 |
| other | 10 | 0.826 | 2887 | 0.831 | 563 |
| other | 20 | 0.757 | 1322 | 0.781 | 256 |
| other | 25% | 0.691 | 3147 | 0.704 | 615 |
| ALL_FAILURES | 5 | 0.563 | 43476 | 0.562 | 8612 |
| ALL_FAILURES | 10 | 0.761 | 38194 | 0.764 | 7569 |
| ALL_FAILURES | 20 | 0.770 | 17771 | 0.760 | 3544 |
| ALL_FAILURES | 25% | 0.696 | 43476 | 0.700 | 8612 |


## P-T6: studentised band per (task, fold) group

Groups with < 10 successes left out: 13 of 200 groups, 189 failures (carry_no_place 1, grasp_fail 106, lost_object 8, misplace 26, other 11, slow 5, wrong_object 32). Clock reference per task as in failure_types.md.

### Realised false-alarm rate (% of successes ever alarmed; seed mean)

| detector | libero_10 | libero_spatial | libero_goal | libero_object | ALL | ALL (ensemble) | successes evaluated |
|---|---|---|---|---|---|---|---|
| stac_single | 14.0 | 15.5 | 15.0 | 15.2 | 15.0 | - | 3207 |
| full | 15.4 | 14.6 | 15.1 | 14.7 | 14.9 | 14.7 | 3207 |
| feat_only | 15.4 | 15.3 | 15.0 | 14.8 | 15.1 | 15.0 | 3207 |
| lang_only | 1.6 | 2.1 | 0.7 | 0.6 | 1.2 | 4.0 | 3207 |
| safe_mlp | 15.0 | 13.9 | 13.3 | 13.2 | 13.7 | 13.9 | 3207 |
| safe_lstm | 15.6 | 15.5 | 15.1 | 14.0 | 15.0 | 15.3 | 3207 |


### Share of alarms raised at call 0 or 1 (seed mean)

| detector | failures: % of alarms at call 0/1 | alarmed failures | successes: % of alarms at call 0/1 | alarmed successes |
|---|---|---|---|---|
| stac_single | 7 | 329 | 34 | 480 |
| full | 9 | 282 | 41 | 479 |
| feat_only | 9 | 295 | 51 | 484 |
| lang_only | 14 | 7 | 6 | 38 |
| safe_mlp | 16 | 175 | 67 | 440 |
| safe_lstm | 28 | 210 | 85 | 481 |


### Alarm before the event / between event and clock / not before the clock (failures with a t_event)

| detector | type | n fail | % before event | % event..clock | % not before clock | median alarm - event (s) |
|---|---|---|---|---|---|---|
| stac_single | grasp_fail | 251 | 25 | 49 | 25 | +0.5 |
| stac_single | misplace | 93 | 26 | 2 | 72 | -4.0 |
| stac_single | lost_object | 46 | 28 | 17 | 54 | -2.5 |
| stac_single | wrong_object | 14 | 43 | 50 | 7 | +1.0 |
| stac_single | other | 23 | 4 | 61 | 35 | +1.5 |
| stac_single | ALL_FAILURES | 427 | 25 | 36 | 39 | +0.0 |
| full | grasp_fail | 251 | 24 | 40 | 36 | +0.0 |
| full | misplace | 93 | 20 | 4 | 77 | -3.7 |
| full | lost_object | 46 | 20 | 15 | 64 | -1.6 |
| full | wrong_object | 14 | 24 | 40 | 36 | +1.0 |
| full | other | 23 | 13 | 36 | 51 | +1.5 |
| full | ALL_FAILURES | 427 | 22 | 29 | 49 | +0.0 |
| feat_only | grasp_fail | 251 | 23 | 46 | 31 | +0.0 |
| feat_only | misplace | 93 | 19 | 4 | 76 | -3.3 |
| feat_only | lost_object | 46 | 17 | 18 | 64 | -0.2 |
| feat_only | wrong_object | 14 | 31 | 38 | 31 | +0.3 |
| feat_only | other | 23 | 9 | 55 | 36 | +1.5 |
| feat_only | ALL_FAILURES | 427 | 21 | 34 | 45 | +0.0 |
| lang_only | grasp_fail | 251 | 0 | 2 | 98 | +5.5 |
| lang_only | misplace | 93 | 1 | 0 | 99 | -3.1 |
| lang_only | lost_object | 46 | 0 | 0 | 100 | - |
| lang_only | wrong_object | 14 | 0 | 0 | 100 | - |
| lang_only | other | 23 | 0 | 0 | 100 | - |
| lang_only | ALL_FAILURES | 427 | 0 | 1 | 99 | +3.1 |
| safe_mlp | grasp_fail | 251 | 12 | 26 | 63 | +1.0 |
| safe_mlp | misplace | 93 | 11 | 4 | 85 | -3.5 |
| safe_mlp | lost_object | 46 | 12 | 15 | 72 | -1.2 |
| safe_mlp | wrong_object | 14 | 33 | 17 | 50 | -2.0 |
| safe_mlp | other | 23 | 7 | 51 | 42 | +3.2 |
| safe_mlp | ALL_FAILURES | 427 | 12 | 21 | 67 | +0.7 |
| safe_lstm | grasp_fail | 251 | 19 | 29 | 52 | +0.3 |
| safe_lstm | misplace | 93 | 18 | 3 | 80 | -5.7 |
| safe_lstm | lost_object | 46 | 14 | 19 | 67 | +0.2 |
| safe_lstm | wrong_object | 14 | 31 | 29 | 40 | -0.9 |
| safe_lstm | other | 23 | 10 | 14 | 75 | +0.8 |
| safe_lstm | ALL_FAILURES | 427 | 18 | 21 | 60 | +0.0 |


### T6c: pre-event alarms against chance (same-group successes, same thresholds; bootstrap over failures)

| detector | type | calls before event | n fail | observed % | chance % | observed - chance (pp) [95 % CI, seed mean of the bounds] |
|---|---|---|---|---|---|---|
| stac_single | grasp_fail | >= 1 | 251 | 25.5 | 12.9 | +12.6 [+7.5, +18.1] |
| stac_single | grasp_fail | >= 2 | 251 | 21.9 | 11.6 | +10.3 [+5.6, +15.3] |
| stac_single | grasp_fail | >= 4 | 251 | 14.3 | 9.5 | +4.9 [+0.8, +9.2] |
| stac_single | misplace | >= 1 | 93 | 25.8 | 15.0 | +10.8 [+2.3, +19.5] |
| stac_single | misplace | >= 2 | 93 | 23.7 | 14.3 | +9.4 [+0.7, +18.6] |
| stac_single | misplace | >= 4 | 93 | 21.5 | 13.0 | +8.6 [+0.9, +16.6] |
| stac_single | lost_object | >= 1 | 46 | 28.3 | 13.6 | +14.7 [+2.2, +28.1] |
| stac_single | lost_object | >= 2 | 46 | 26.1 | 13.0 | +13.1 [+0.3, +26.2] |
| stac_single | lost_object | >= 4 | 46 | 23.9 | 10.9 | +13.0 [+1.2, +25.0] |
| stac_single | wrong_object | >= 1 | 14 | 42.9 | 9.5 | +33.3 [+11.8, +58.8] |
| stac_single | wrong_object | >= 2 | 14 | 35.7 | 9.5 | +26.2 [+5.1, +50.4] |
| stac_single | wrong_object | >= 4 | 14 | 35.7 | 8.6 | +27.1 [+6.6, +49.8] |
| stac_single | other | >= 1 | 23 | 4.3 | 15.4 | -11.0 [-16.4, -1.7] |
| stac_single | ALL_FAILURES | >= 1 | 427 | 25.3 | 13.5 | +11.8 [+8.0, +15.9] |
| stac_single | ALL_FAILURES | >= 2 | 427 | 22.2 | 12.4 | +9.8 [+6.0, +13.7] |
| stac_single | ALL_FAILURES | >= 4 | 427 | 17.1 | 10.2 | +6.9 [+3.3, +10.4] |
| full | grasp_fail | >= 1 | 251 | 23.6 | 14.2 | +9.4 [+4.5, +14.7] |
| full | grasp_fail | >= 2 | 251 | 20.1 | 13.3 | +6.8 [+1.9, +11.6] |
| full | grasp_fail | >= 4 | 251 | 14.5 | 11.3 | +3.2 [-0.9, +7.7] |
| full | misplace | >= 1 | 93 | 19.7 | 15.3 | +4.4 [-3.4, +12.6] |
| full | misplace | >= 2 | 93 | 18.3 | 14.7 | +3.5 [-4.2, +11.8] |
| full | misplace | >= 4 | 93 | 17.9 | 13.4 | +4.5 [-2.6, +12.4] |
| full | lost_object | >= 1 | 46 | 20.3 | 16.1 | +4.2 [-7.1, +16.3] |
| full | lost_object | >= 2 | 46 | 18.8 | 15.7 | +3.1 [-7.6, +14.6] |
| full | lost_object | >= 4 | 46 | 17.4 | 13.5 | +3.9 [-6.1, +15.0] |
| full | wrong_object | >= 1 | 14 | 23.8 | 14.5 | +9.3 [-11.7, +33.4] |
| full | wrong_object | >= 2 | 14 | 21.4 | 14.5 | +6.9 [-14.0, +29.2] |
| full | wrong_object | >= 4 | 14 | 21.4 | 12.9 | +8.6 [-11.4, +31.7] |
| full | other | >= 1 | 23 | 13.0 | 18.4 | -5.3 [-17.6, +10.1] |
| full | ALL_FAILURES | >= 1 | 427 | 21.9 | 14.9 | +7.0 [+3.2, +11.2] |
| full | ALL_FAILURES | >= 2 | 427 | 19.2 | 14.2 | +5.0 [+1.3, +8.7] |
| full | ALL_FAILURES | >= 4 | 427 | 15.7 | 12.0 | +3.7 [+0.4, +7.2] |
| feat_only | grasp_fail | >= 1 | 251 | 23.2 | 13.6 | +9.7 [+4.7, +14.9] |
| feat_only | grasp_fail | >= 2 | 251 | 19.1 | 12.7 | +6.4 [+1.9, +11.2] |
| feat_only | grasp_fail | >= 4 | 251 | 15.1 | 10.9 | +4.3 [+0.3, +8.6] |
| feat_only | misplace | >= 1 | 93 | 19.4 | 16.1 | +3.2 [-4.7, +11.3] |
| feat_only | misplace | >= 2 | 93 | 19.0 | 15.6 | +3.4 [-4.4, +11.6] |
| feat_only | misplace | >= 4 | 93 | 18.6 | 14.7 | +3.9 [-3.4, +12.0] |
| feat_only | lost_object | >= 1 | 46 | 17.4 | 14.8 | +2.6 [-7.7, +13.4] |
| feat_only | lost_object | >= 2 | 46 | 15.2 | 14.5 | +0.8 [-8.9, +11.1] |
| feat_only | lost_object | >= 4 | 46 | 15.2 | 12.6 | +2.6 [-6.4, +12.6] |
| feat_only | wrong_object | >= 1 | 14 | 31.0 | 13.4 | +17.5 [-2.1, +40.6] |
| feat_only | wrong_object | >= 2 | 14 | 28.6 | 13.4 | +15.1 [-4.5, +38.5] |
| feat_only | wrong_object | >= 4 | 14 | 26.2 | 9.3 | +16.9 [-2.4, +39.1] |
| feat_only | other | >= 1 | 23 | 8.7 | 15.0 | -6.3 [-15.7, +6.0] |
| feat_only | ALL_FAILURES | >= 1 | 427 | 21.2 | 14.3 | +6.9 [+3.2, +10.8] |
| feat_only | ALL_FAILURES | >= 2 | 427 | 18.4 | 13.7 | +4.8 [+1.2, +8.5] |
| feat_only | ALL_FAILURES | >= 4 | 427 | 15.9 | 11.7 | +4.2 [+1.0, +7.9] |
| lang_only | grasp_fail | >= 1 | 251 | 0.0 | 0.2 | -0.2 [-0.5, -0.0] |
| lang_only | grasp_fail | >= 2 | 251 | 0.0 | 0.2 | -0.2 [-0.4, -0.0] |
| lang_only | grasp_fail | >= 4 | 251 | 0.0 | 0.1 | -0.1 [-0.4, -0.0] |
| lang_only | misplace | >= 1 | 93 | 1.1 | 1.1 | +0.0 [-1.6, +2.5] |
| lang_only | misplace | >= 2 | 93 | 0.7 | 0.5 | +0.2 [-0.9, +1.9] |
| lang_only | misplace | >= 4 | 93 | 0.7 | 0.3 | +0.4 [-0.6, +1.9] |
| lang_only | lost_object | >= 1 | 46 | 0.0 | 0.4 | -0.4 [-1.0, -0.0] |
| lang_only | lost_object | >= 2 | 46 | 0.0 | 0.4 | -0.4 [-1.0, -0.0] |
| lang_only | lost_object | >= 4 | 46 | 0.0 | 0.3 | -0.3 [-0.9, +0.0] |
| lang_only | wrong_object | >= 1 | 14 | 0.0 | 0.0 | +0.0 [+0.0, +0.0] |
| lang_only | wrong_object | >= 2 | 14 | 0.0 | 0.0 | +0.0 [+0.0, +0.0] |
| lang_only | wrong_object | >= 4 | 14 | 0.0 | 0.0 | +0.0 [+0.0, +0.0] |
| lang_only | other | >= 1 | 23 | 0.0 | 0.2 | -0.2 [-0.5, +0.0] |
| lang_only | ALL_FAILURES | >= 1 | 427 | 0.2 | 0.4 | -0.2 [-0.6, +0.4] |
| lang_only | ALL_FAILURES | >= 2 | 427 | 0.2 | 0.3 | -0.1 [-0.4, +0.3] |
| lang_only | ALL_FAILURES | >= 4 | 427 | 0.2 | 0.2 | -0.0 [-0.3, +0.4] |
| safe_mlp | grasp_fail | >= 1 | 251 | 11.8 | 13.3 | -1.5 [-5.4, +2.7] |
| safe_mlp | grasp_fail | >= 2 | 251 | 10.1 | 12.8 | -2.7 [-6.2, +1.2] |
| safe_mlp | grasp_fail | >= 4 | 251 | 8.6 | 11.2 | -2.6 [-5.9, +1.1] |
| safe_mlp | misplace | >= 1 | 93 | 10.8 | 13.6 | -2.9 [-8.8, +3.9] |
| safe_mlp | misplace | >= 2 | 93 | 10.8 | 13.4 | -2.7 [-8.6, +3.9] |
| safe_mlp | misplace | >= 4 | 93 | 10.0 | 12.5 | -2.5 [-8.0, +4.0] |
| safe_mlp | lost_object | >= 1 | 46 | 12.3 | 15.0 | -2.7 [-11.1, +7.3] |
| safe_mlp | lost_object | >= 2 | 46 | 12.3 | 14.3 | -2.0 [-10.6, +8.1] |
| safe_mlp | lost_object | >= 4 | 46 | 10.1 | 13.6 | -3.4 [-11.5, +5.8] |
| safe_mlp | wrong_object | >= 1 | 14 | 33.3 | 11.3 | +22.0 [-0.2, +44.8] |
| safe_mlp | wrong_object | >= 2 | 14 | 33.3 | 11.0 | +22.3 [+0.1, +47.1] |
| safe_mlp | wrong_object | >= 4 | 14 | 26.2 | 9.4 | +16.8 [-3.6, +39.3] |
| safe_mlp | other | >= 1 | 23 | 7.2 | 12.1 | -4.8 [-12.9, +4.8] |
| safe_mlp | ALL_FAILURES | >= 1 | 427 | 12.1 | 13.4 | -1.3 [-4.4, +1.8] |
| safe_mlp | ALL_FAILURES | >= 2 | 427 | 11.1 | 13.0 | -1.9 [-4.8, +1.2] |
| safe_mlp | ALL_FAILURES | >= 4 | 427 | 9.5 | 11.6 | -2.1 [-4.8, +0.9] |
| safe_lstm | grasp_fail | >= 1 | 251 | 19.3 | 14.9 | +4.3 [-0.3, +9.3] |
| safe_lstm | grasp_fail | >= 2 | 251 | 17.5 | 14.7 | +2.8 [-1.8, +7.6] |
| safe_lstm | grasp_fail | >= 4 | 251 | 13.7 | 14.2 | -0.5 [-4.5, +3.8] |
| safe_lstm | misplace | >= 1 | 93 | 17.9 | 15.4 | +2.5 [-4.7, +10.8] |
| safe_lstm | misplace | >= 2 | 93 | 17.6 | 15.0 | +2.5 [-4.8, +10.4] |
| safe_lstm | misplace | >= 4 | 93 | 17.6 | 14.8 | +2.8 [-4.3, +10.6] |
| safe_lstm | lost_object | >= 1 | 46 | 13.8 | 14.8 | -1.1 [-10.5, +9.4] |
| safe_lstm | lost_object | >= 2 | 46 | 10.9 | 14.6 | -3.8 [-12.0, +5.8] |
| safe_lstm | lost_object | >= 4 | 46 | 10.1 | 14.3 | -4.1 [-12.0, +5.2] |
| safe_lstm | wrong_object | >= 1 | 14 | 31.0 | 17.8 | +13.1 [-8.8, +35.8] |
| safe_lstm | wrong_object | >= 2 | 14 | 28.6 | 17.5 | +11.1 [-10.6, +35.1] |
| safe_lstm | wrong_object | >= 4 | 14 | 26.2 | 12.4 | +13.8 [-6.8, +36.3] |
| safe_lstm | other | >= 1 | 23 | 10.1 | 15.6 | -5.5 [-15.7, +8.7] |
| safe_lstm | ALL_FAILURES | >= 1 | 427 | 18.3 | 15.1 | +3.1 [-0.5, +6.8] |
| safe_lstm | ALL_FAILURES | >= 2 | 427 | 16.8 | 14.9 | +1.9 [-1.6, +5.5] |
| safe_lstm | ALL_FAILURES | >= 4 | 427 | 14.4 | 14.1 | +0.2 [-3.0, +3.7] |


## P-T5: event-aligned percentile among same-task, same-fold successes still running

Cell = median [q25, q75] (seed means for probes); n = failures with a defined rank (stac_single; the same episodes for every detector). Full grid -10..+10 in failure_types_probes_t5_event_aligned.csv; figure failure_types_fig/event_aligned_probes.{png,pdf}.


| detector | type | d=-5 | d=-3 | d=-1 | d=+0 | d=+1 | d=+3 | d=+5 |
|---|---|---|---|---|---|---|---|---|
| stac_single | grasp_fail | 50 [38,77] n264 | 62 [33,88] n282 | 75 [43,100] n278 | 90 [65,100] n273 | 100 [85,100] n269 | 100 [94,100] n250 | 100 [100,100] n188 |
| stac_single | misplace | 62 [33,90] n97 | 60 [36,81] n92 | 67 [38,85] n75 | 69 [40,90] n55 | 58 [36,90] n36 | 70 [36,89] n31 | 45 [27,78] n29 |
| stac_single | lost_object | 76 [47,95] n45 | 67 [50,94] n43 | 74 [54,93] n42 | 75 [55,94] n41 | 92 [67,100] n33 | 100 [89,100] n27 | 100 [94,100] n17 |
| stac_single | wrong_object | 88 [73,100] n9 | 50 [34,84] n19 | 88 [38,100] n17 | 82 [62,88] n17 | 88 [73,100] n17 | 100 [91,100] n15 | 100 [100,100] n15 |
| stac_single | articulation_fail | - | - | - | - | - | - | - |
| stac_single | carry_no_place | - | - | - | - | - | - | - |
| stac_single | slow | - | - | - | - | - | - | - |
| stac_single | other | 70 [47,93] n14 | 50 [38,79] n28 | 55 [29,76] n28 | 62 [23,80] n27 | 82 [50,92] n25 | 100 [81,100] n22 | 100 [100,100] n22 |
| full | grasp_fail | 60 [25,86] n264 | 62 [27,89] n282 | 71 [31,94] n278 | 88 [52,100] n273 | 100 [84,100] n269 | 100 [93,100] n250 | 100 [100,100] n188 |
| full | misplace | 63 [31,85] n97 | 62 [35,82] n92 | 59 [36,81] n75 | 61 [37,89] n55 | 65 [40,87] n36 | 58 [40,84] n31 | 52 [34,78] n29 |
| full | lost_object | 68 [37,95] n45 | 63 [36,97] n43 | 70 [47,99] n42 | 74 [55,100] n41 | 92 [64,100] n33 | 98 [85,100] n27 | 100 [94,100] n17 |
| full | wrong_object | 77 [64,100] n9 | 62 [30,98] n19 | 69 [40,98] n17 | 71 [36,96] n17 | 77 [41,98] n17 | 100 [100,100] n15 | 100 [100,100] n15 |
| full | articulation_fail | - | - | - | - | - | - | - |
| full | carry_no_place | - | - | - | - | - | - | - |
| full | slow | - | - | - | - | - | - | - |
| full | other | 80 [52,97] n14 | 59 [36,87] n28 | 65 [40,81] n28 | 65 [44,83] n27 | 70 [56,91] n25 | 95 [67,100] n22 | 100 [91,100] n22 |
| safe_lstm | grasp_fail | 63 [33,88] n264 | 63 [33,90] n282 | 69 [35,100] n278 | 74 [39,100] n273 | 88 [47,100] n269 | 100 [63,100] n250 | 100 [87,100] n188 |
| safe_lstm | misplace | 55 [29,83] n97 | 54 [29,85] n92 | 57 [30,85] n75 | 62 [35,88] n55 | 69 [47,91] n36 | 70 [51,90] n31 | 75 [54,90] n29 |
| safe_lstm | lost_object | 40 [20,72] n45 | 42 [20,73] n43 | 48 [23,84] n42 | 48 [24,85] n41 | 59 [28,91] n33 | 72 [39,97] n27 | 90 [70,100] n17 |
| safe_lstm | wrong_object | 84 [41,97] n9 | 67 [30,97] n19 | 51 [35,88] n17 | 58 [35,90] n17 | 81 [57,96] n17 | 96 [64,100] n15 | 100 [90,100] n15 |
| safe_lstm | articulation_fail | - | - | - | - | - | - | - |
| safe_lstm | carry_no_place | - | - | - | - | - | - | - |
| safe_lstm | slow | - | - | - | - | - | - | - |
| safe_lstm | other | 57 [31,90] n14 | 56 [34,86] n28 | 62 [31,90] n28 | 59 [32,88] n27 | 69 [37,92] n25 | 90 [54,100] n22 | 97 [73,100] n22 |
| safe_mlp | grasp_fail | 56 [32,88] n264 | 61 [34,88] n282 | 71 [45,92] n278 | 80 [52,98] n273 | 87 [63,100] n269 | 92 [77,100] n250 | 100 [82,100] n188 |
| safe_mlp | misplace | 56 [33,79] n97 | 61 [35,83] n92 | 60 [37,82] n75 | 67 [44,84] n55 | 72 [50,92] n36 | 71 [48,89] n31 | 72 [50,88] n29 |
| safe_mlp | lost_object | 51 [29,79] n45 | 55 [31,77] n43 | 61 [33,81] n42 | 66 [35,86] n41 | 78 [59,93] n33 | 86 [65,99] n27 | 86 [70,100] n17 |
| safe_mlp | wrong_object | 61 [22,98] n9 | 65 [43,96] n19 | 64 [50,96] n17 | 69 [46,96] n17 | 78 [58,98] n17 | 90 [74,100] n15 | 93 [85,100] n15 |
| safe_mlp | articulation_fail | - | - | - | - | - | - | - |
| safe_mlp | carry_no_place | - | - | - | - | - | - | - |
| safe_mlp | slow | - | - | - | - | - | - | - |
| safe_mlp | other | 76 [48,89] n14 | 73 [38,90] n28 | 71 [39,89] n28 | 72 [44,89] n27 | 81 [46,92] n25 | 87 [62,100] n22 | 95 [78,100] n22 |
| feat_only | grasp_fail | 57 [19,82] n264 | 60 [25,88] n282 | 71 [37,94] n278 | 88 [52,100] n273 | 100 [85,100] n269 | 100 [93,100] n250 | 100 [100,100] n188 |
| feat_only | misplace | 57 [29,85] n97 | 56 [31,79] n92 | 56 [30,83] n75 | 74 [28,90] n55 | 81 [44,93] n36 | 77 [38,90] n31 | 67 [36,86] n29 |
| feat_only | lost_object | 66 [33,91] n45 | 58 [31,89] n43 | 63 [35,95] n42 | 67 [37,96] n41 | 90 [57,100] n33 | 100 [77,100] n27 | 100 [91,100] n17 |
| feat_only | wrong_object | 73 [35,100] n9 | 60 [21,88] n19 | 46 [9,77] n17 | 46 [9,74] n17 | 54 [18,90] n17 | 100 [87,100] n15 | 100 [96,100] n15 |
| feat_only | articulation_fail | - | - | - | - | - | - | - |
| feat_only | carry_no_place | - | - | - | - | - | - | - |
| feat_only | slow | - | - | - | - | - | - | - |
| feat_only | other | 81 [56,92] n14 | 72 [34,88] n28 | 67 [46,88] n28 | 73 [50,88] n27 | 85 [50,96] n25 | 100 [89,100] n22 | 100 [100,100] n22 |
| lang_only | grasp_fail | 50 [50,50] n264 | 50 [50,50] n282 | 50 [50,50] n278 | 50 [50,50] n273 | 50 [50,50] n269 | 50 [50,50] n250 | 50 [50,50] n188 |
| lang_only | misplace | 50 [50,50] n97 | 50 [50,50] n92 | 50 [50,50] n75 | 50 [50,50] n55 | 50 [50,50] n36 | 50 [50,50] n31 | 50 [50,50] n29 |
| lang_only | lost_object | 50 [50,50] n45 | 50 [50,50] n43 | 50 [50,50] n42 | 50 [50,50] n41 | 50 [50,50] n33 | 50 [50,50] n27 | 50 [50,50] n17 |
| lang_only | wrong_object | 50 [50,50] n9 | 50 [50,50] n19 | 50 [50,50] n17 | 50 [50,50] n17 | 50 [50,50] n17 | 50 [50,50] n15 | 50 [50,50] n15 |
| lang_only | articulation_fail | - | - | - | - | - | - | - |
| lang_only | carry_no_place | - | - | - | - | - | - | - |
| lang_only | slow | - | - | - | - | - | - | - |
| lang_only | other | 50 [50,50] n14 | 50 [50,50] n28 | 50 [50,50] n28 | 50 [50,50] n27 | 50 [50,50] n25 | 50 [50,50] n22 | 50 [50,50] n22 |


## P-T7: discordant twins

| failing twin's type | K | pairs at risk / discordant pairs | stac_single | full | feat_only | lang_only | safe_mlp | safe_lstm |
|---|---|---|---|---|---|---|---|---|
| grasp_fail | 10 | 106/117 | 0.75 | 0.78 | 0.76 | 0.50 | 0.74 | 0.73 |
| grasp_fail | 25% | 117/117 | 0.62 | 0.64 | 0.62 | 0.50 | 0.65 | 0.62 |
| misplace | 10 | 47/57 | 0.66 | 0.52 | 0.50 | 0.50 | 0.56 | 0.58 |
| misplace | 25% | 57/57 | 0.54 | 0.51 | 0.53 | 0.50 | 0.52 | 0.56 |
| lost_object | 10 | 23/27 | 0.61 | 0.65 | 0.57 | 0.50 | 0.49 | 0.46 |
| lost_object | 25% | 27/27 | 0.56 | 0.64 | 0.60 | 0.50 | 0.46 | 0.49 |
| wrong_object | 10 | 4/6 | 0.75 | 0.58 | 0.75 | 0.50 | 0.75 | 0.79 |
| wrong_object | 25% | 6/6 | 0.67 | 0.61 | 0.67 | 0.50 | 0.83 | 0.42 |
| articulation_fail | 10 | 7/7 | 0.86 | 0.81 | 0.95 | 0.50 | 0.83 | 0.76 |
| articulation_fail | 25% | 7/7 | 0.86 | 0.86 | 0.95 | 0.50 | 0.93 | 0.86 |
| carry_no_place | 10 | 16/17 | 0.69 | 0.60 | 0.65 | 0.50 | 0.50 | 0.47 |
| carry_no_place | 25% | 17/17 | 0.71 | 0.59 | 0.69 | 0.50 | 0.41 | 0.52 |
| slow | 10 | 8/8 | 0.62 | 0.58 | 0.58 | 0.50 | 0.35 | 0.46 |
| slow | 25% | 8/8 | 0.50 | 0.46 | 0.42 | 0.50 | 0.33 | 0.50 |
| other | 10 | 13/13 | 0.69 | 0.72 | 0.85 | 0.50 | 0.74 | 0.78 |
| other | 25% | 13/13 | 0.85 | 0.62 | 0.59 | 0.50 | 0.59 | 0.63 |
| ALL_FAILURES | 10 | 224/252 | 0.71 | 0.69 | 0.68 | 0.50 | 0.65 | 0.65 |
| ALL_FAILURES | 25% | 252/252 | 0.62 | 0.61 | 0.61 | 0.50 | 0.59 | 0.59 |


Event-aligned twin comparison: share of pairs with failing - successful > 0 of the INSTANTANEOUS score (stac_single: per-call tce) at offsets around the failing twin's event (n = pairs with both running).


| detector | failing twin's type | d=-5 | d=-3 | d=-1 | d=+0 | d=+1 | d=+3 | d=+5 |
|---|---|---|---|---|---|---|---|---|
| stac_single | grasp_fail | 0.42 n92 | 0.54 n108 | 0.59 n107 | 0.62 n106 | 0.83 n106 | 0.88 n95 | 0.84 n74 |
| stac_single | misplace | 0.54 n52 | 0.56 n50 | 0.54 n37 | 0.58 n24 | 0.31 n16 | 0.33 n12 | 0.20 n10 |
| stac_single | lost_object | 0.60 n25 | 0.33 n24 | 0.50 n22 | 0.57 n21 | 0.89 n18 | 0.86 n14 | 0.90 n10 |
| stac_single | ALL_FAILURES | 0.49 n176 | 0.50 n195 | 0.55 n179 | 0.60 n164 | 0.76 n151 | 0.83 n132 | 0.78 n105 |
| full (seed mean) | grasp_fail | 0.47 n92 | 0.55 n108 | 0.62 n107 | 0.61 n106 | 0.81 n106 | 0.91 n95 | 0.91 n74 |
| full (seed mean) | misplace | 0.60 n52 | 0.63 n50 | 0.50 n37 | 0.54 n24 | 0.50 n16 | 0.42 n12 | 0.37 n10 |
| full (seed mean) | lost_object | 0.64 n25 | 0.60 n24 | 0.50 n22 | 0.52 n21 | 0.78 n18 | 0.86 n14 | 0.80 n10 |
| full (seed mean) | ALL_FAILURES | 0.54 n176 | 0.56 n195 | 0.55 n179 | 0.58 n164 | 0.75 n151 | 0.84 n132 | 0.84 n105 |
| safe_lstm (seed mean) | grasp_fail | 0.54 n92 | 0.60 n108 | 0.65 n107 | 0.75 n106 | 0.84 n106 | 0.88 n95 | 0.92 n74 |
| safe_lstm (seed mean) | misplace | 0.58 n52 | 0.62 n50 | 0.66 n37 | 0.74 n24 | 0.73 n16 | 0.64 n12 | 0.70 n10 |
| safe_lstm (seed mean) | lost_object | 0.44 n25 | 0.42 n24 | 0.42 n22 | 0.52 n21 | 0.65 n18 | 0.90 n14 | 0.90 n10 |
| safe_lstm (seed mean) | ALL_FAILURES | 0.54 n176 | 0.58 n195 | 0.61 n179 | 0.71 n164 | 0.78 n151 | 0.85 n132 | 0.90 n105 |
