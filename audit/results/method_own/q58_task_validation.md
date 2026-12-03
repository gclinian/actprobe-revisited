# Q58: thresholds on held-out validation tasks, unseen protocol, own SmolVLA rollouts

[exp-P2F]. Prediction Q58 (`predictions.tsv`, registered at ffe6529; `rounds/09/REPORT.md` §1i). Valid set
`data/smolvla_nominal/campaign1_valid` through the guarded store `cache/e3`; every record gpu = '1' (asserted).

## Fixed before any fit (written 2026-11-21 13:07, before the first ActProbe or all_gbt fit of this protocol)

**Validation-task rule (rule 1, as given by the coordinator).**
- For unseen fold f and suite g, take the training tasks of g in fold f: the suite's 10 tasks minus the fold's 2
  test tasks. Sort them by name; the task-id prefix is constant within a suite, so this is the sort order of the ids.
- The validation tasks are those at positions (2f) mod 8 and (2f + 1) mod 8.
- Every suite has 8 training tasks in every fold (asserted), so the fallback "a quarter of n, rounded" is never used.
  Each fold therefore has 8 validation tasks and 24 remaining training tasks.
- In folds 0 and 4 the positions are both 0 and 1, and they select the same tasks, because the first two training
  tasks by name are the same in both folds.
- No outcome is used by the rule.

| fold | LIBERO-10 | LIBERO-spatial | LIBERO-goal | LIBERO-object |
|---|---|---|---|---|
| unseen_0 (pos 0, 1) | KITCHEN_SCENE3 (stove + moka pot); KITCHEN_SCENE4 (bowl in drawer) | bowl between plate and ramekin; bowl from table center | open the middle drawer; open the top drawer and put the bowl inside | alphabet soup; bbq sauce |
| unseen_1 (pos 2, 3) | KITCHEN_SCENE8 (both moka pots); LIVING_ROOM_SCENE1 (soup + cream cheese) | bowl next to the cookie box; bowl next to the plate | put the bowl on the plate; put the bowl on the stove | chocolate pudding; cream cheese |
| unseen_2 (pos 4, 5) | LIVING_ROOM_SCENE2 (cream cheese + butter); LIVING_ROOM_SCENE5 (two mugs on plates) | bowl on the cookie box; bowl on the ramekin | put the cream cheese in the bowl; put the wine bottle on the rack | milk; orange juice |
| unseen_3 (pos 6, 7) | LIVING_ROOM_SCENE6 (mug + pudding); STUDY_SCENE1 (book in caddy) | bowl on the stove; bowl on the wooden cabinet | put the wine bottle on top of the cabinet; turn on the stove | salad dressing; tomato sauce |
| unseen_4 (pos 0, 1) | KITCHEN_SCENE3; KITCHEN_SCENE4 | bowl between plate and ramekin; bowl from table center | open the middle drawer; open the top drawer and put the bowl inside | alphabet soup; bbq sauce |

Full task ids: `results/method_own/q58/rule.json`.

**Protocols.** All three use the same unseen test parts, those of `results/own/audit/folds/all40/unseen_k`.

| | training episodes | validation episodes | not used |
|---|---|---|---|
| **R** (registered) | 70 % of the scenes of the 32 training tasks | the other 30 % of those scenes | – |
| **C** (control) | R's training part restricted to the 24 remaining tasks | R's validation part restricted to the same 24 tasks | the 8 validation tasks |
| **T** (task validation) | **the same episodes as C** | all campaign-1 episodes of the 8 validation tasks | the 30 % validation scenes of the 24 tasks |

- **R** is the registered fold file. Its scene split within tasks: per (task, scene-outcome pattern), scenes are
  shuffled with `random.Random(fold)` and int(0.70 n) go to training.
- **C** is exactly that registered within-task scene split, restricted to the 24 tasks.
- **T vs C:** they share their training episodes, so T − C isolates the change of the validation set (scenes of the
  training tasks → held-out tasks). The prediction text ("retrained on the remaining 6 training tasks per suite")
  would also allow training on all scenes of those tasks. That option is not taken, for this isolation. It is fixed
  here, before any fit.
- Episode counts (n / failures / tasks) per fold: `rule.json` → `counts`. Under T, the validation sets of folds 0
  and 4 contain 58 failures among 800 episodes.

**What each quantity uses under C and T.** The code is unchanged; only the parts it is handed change.
- **ActProbe** (`full`, seeds 0–2, CPU) is trained on the training part. Its early stopping / model selection (best
  validation AUROC every 5 epochs, stop after 50 stale epochs) uses the validation part, exactly as the training code
  uses its validation split.
  - Trainer: `scripts/q58_actprobe_train.py`, a copy of `ownaudit_train.py`. Changes: the fold source; the partition
    check (disjoint parts instead of "union = all episodes"); the output directory; CPU only, with no trim guard or
    GPU slot.
  - The ensemble is the mean per-call score of the three seeds.
  - R's ActProbe runs are the J7 runs, trained on GPU 1. C's and T's are trained on CPU, so C − R also contains a
    CPU-vs-GPU numerical difference.
- **all_gbt** is fitted by `scripts/e3_eval.our_scores`, unchanged: training episodes in sorted-id order,
  `Ctx('unseen', k)`.
  - None of its internal choices uses validation data. Its number of trees is chosen on an internal holdout of 1/3 of
    the scenes of its own training episodes (`variants.scene_holdout`, seed 100k + 7). The PCA, the STAC offset and
    the boosting rows also come from its training episodes only.
  - So under C and T its fit is identical: same training episodes, same seeds. That gives a determinism check, and
    the C / T difference for all_gbt comes only from the validation-based decision parameters.
- **STAC-Single** is unchanged: training-free.
- **Gate, timer, thresholds and rule parameters** follow `decision.py` / `opv_analysis2`, unchanged.
  - Unseen protocol: the gate grid is {off}, because `S.cuts = [inf]`. Per-task failure rates are computed from the
    training part but cannot be used for validation or test tasks, so no gate acts.
  - The timer is pooled over tasks: quantiles of the success lengths of the training part. Under T these are the
    successes of the 70 % training scenes of the 24 training tasks.
  - The detector threshold tau is calibrated on the validation successes (whole-episode maximum of the running max,
    split-conformal, leave-one-out on validation).
  - The rule parameters (budget-feasible choice of alpha) are chosen on validation, so under T on the 8 validation
    tasks.
- **Panel metrics** (`e3_eval.panel`, view 'all'). The false-alarm rate at the 15 % target: tau from the q = .25
  window maxima of the validation successes, rate on the test successes. The pooled metric with prior: task prior
  from the training part, Platt fit on validation.

**Reproduction of R before any fit.** `scripts/q58_eval.py reproduce` (13:06) loads the saved per-call scores of
the round-7 evaluation (token 928f258, `results/method_own/eval/scores/`). It recomputes the unseen panel and frontier
of view 'all' with the functions of `scripts/e3_eval.py`: 1,065 panel numbers and 1,231 frontier numbers, all equal
to `RESULT.json` (max |diff| 0). STAC-Single recomputed by the variant equals the saved scores (max |diff| 0).
Levels for all_gbt / ActProbe ens / STAC-Single / gate + timer: 57.2 / 49.9 / 55.5 / 29.7. all_gbt − ActProbe is
+7.3 [+0.8, +13.2] (task interval); STAC-Single − ActProbe +5.6 [−0.2, +11.3]. ActProbe's false-alarm rate is
37.5 % (per-task sd 42.0).

## Results (run token c29f1a9, evaluated 2026-11-21 13:16, HEAD c29f1a9)

Checks: C_stac_test_eq_saved_max_abs_diff = 0; T_stac_test_eq_saved_max_abs_diff = 0; all_gbt_C_vs_T_same_training_test_max_abs_diff = 0.

### Frontier levels (DR-M5, mean over realised loss 3-12 %, points of failing time saved), unseen, view all

| row | protocol | four-suite mean | LIBERO-10 | spatial | goal | object |
|---|---|---|---|---|---|---|
| all_gbt | R | 57.2 | 45.1 | 62.1 | 56.3 | 65.3 |
| all_gbt | C | 57.4 | 42.4 | 60.8 | 61.8 | 64.5 |
| all_gbt | T | 54.9 | 45.9 | 58.4 | 52.6 | 62.9 |
| ActProbe (ens) | R | 49.9 | 40.5 | 42.6 | 56.9 | 59.6 |
| ActProbe (ens) | C | 50.1 | 40.3 | 47.8 | 48.5 | 63.8 |
| ActProbe (ens) | T | 54.4 | 43.2 | 50.5 | 62.3 | 61.7 |
| STAC-Single | R | 55.5 | 41.1 | 60.3 | 59.0 | 61.6 |
| STAC-Single | C | 53.2 | 35.7 | 58.5 | 57.3 | 61.3 |
| STAC-Single | T | 55.3 | 45.2 | 57.6 | 57.1 | 61.2 |
| gate + timer | R | 29.7 | 19.0 | 32.2 | 31.3 | 36.3 |
| gate + timer | C | 30.0 | 16.1 | 29.1 | 38.2 | 36.6 |
| gate + timer | T | 28.4 | 16.1 | 30.1 | 31.0 | 36.2 |

### Frontier difference all_gbt − ActProbe [task-level interval, registered frontier draws]

| protocol | measure | four-suite mean | LIBERO-10 | spatial | goal | object |
|---|---|---|---|---|---|---|
| R | 3-12 % | +7.3 [+0.8, +13.2] | +4.6 [+0.8, +15.6] | +19.5 [+2.3, +28.0] | -0.7 [-12.3, +12.2] | +5.7 [-1.5, +19.0] |
| R | at 5 % | +9.6 [+0.0, +16.4] | +7.3 [-4.0, +19.0] | +24.1 [+0.5, +31.5] | -0.7 [-15.1, +17.8] | +7.7 [-2.5, +27.4] |
| R | at 10 % | +7.6 [+0.1, +11.9] | +13.4 [-3.5, +16.2] | +15.8 [+2.2, +28.0] | -2.2 [-11.0, +13.3] | +3.3 [-1.1, +12.0] |
| C | 3-12 % | +7.3 [+2.5, +13.5] | +2.1 [-3.6, +8.4] | +13.0 [+2.2, +28.1] | +13.3 [-1.3, +33.9] | +0.7 [-2.2, +4.7] |
| C | at 5 % | +5.9 [+2.1, +15.0] | +1.2 [-4.1, +12.3] | +14.5 [+1.8, +30.7] | +7.2 [-2.9, +36.3] | +0.8 [-3.7, +6.7] |
| C | at 10 % | +11.1 [+1.4, +13.2] | +16.9 [-9.6, +11.4] | +11.3 [+1.1, +26.8] | +15.7 [-2.2, +34.5] | +0.5 [-1.8, +5.0] |
| T | 3-12 % | +0.5 [-3.0, +6.1] | +2.7 [-5.5, +10.3] | +8.0 [-2.3, +21.2] | -9.8 [-15.9, +4.7] | +1.2 [-6.2, +5.1] |
| T | at 5 % | -1.7 [-5.5, +7.3] | +8.2 [-2.1, +16.9] | +4.2 [-7.6, +21.6] | -17.0 [-21.4, +5.3] | -2.3 [-14.4, +12.7] |
| T | at 10 % | +1.8 [-2.7, +7.0] | -2.2 [-9.8, +7.4] | +11.1 [+0.4, +22.4] | -3.9 [-14.5, +8.0] | +2.4 [-1.6, +6.6] |

### Frontier difference STAC-Single − ActProbe [task-level interval, registered frontier draws]

| protocol | measure | four-suite mean | LIBERO-10 | spatial | goal | object |
|---|---|---|---|---|---|---|
| R | 3-12 % | +5.6 [-0.2, +11.3] | +0.5 [-2.5, +12.3] | +17.7 [-2.0, +26.6] | +2.1 [-6.2, +11.4] | +1.9 [-3.8, +15.5] |
| R | at 5 % | +6.3 [-0.9, +14.1] | -0.3 [-3.6, +15.5] | +21.6 [-4.2, +29.4] | -0.5 [-11.6, +14.6] | +4.4 [-4.8, +25.2] |
| R | at 10 % | +6.6 [-0.7, +10.4] | +7.8 [-6.7, +12.6] | +15.8 [-2.3, +27.1] | +4.1 [-3.9, +13.2] | -1.0 [-4.5, +7.6] |
| C | 3-12 % | +3.1 [-0.8, +10.7] | -4.7 [-8.2, +6.4] | +10.8 [-1.1, +26.5] | +8.8 [-2.5, +31.8] | -2.5 [-6.1, +1.6] |
| C | at 5 % | +3.5 [-1.3, +12.0] | -3.9 [-8.6, +10.5] | +12.3 [-2.5, +29.3] | +6.8 [-6.3, +34.0] | -1.1 [-6.8, +4.3] |
| C | at 10 % | +3.9 [-1.8, +10.1] | -0.5 [-13.9, +8.2] | +9.5 [-2.7, +25.7] | +10.1 [-3.1, +31.9] | -3.4 [-6.5, +1.7] |
| T | 3-12 % | +0.9 [-3.0, +4.6] | +2.1 [-4.0, +6.5] | +7.1 [-5.5, +15.1] | -5.3 [-11.2, +4.7] | -0.5 [-4.1, +3.1] |
| T | at 5 % | -1.4 [-4.4, +5.9] | +5.9 [-2.6, +12.2] | +4.7 [-8.9, +16.6] | -11.8 [-16.2, +4.6] | -4.6 [-6.1, +9.3] |
| T | at 10 % | +1.4 [-3.3, +5.5] | -1.2 [-12.4, +4.1] | +9.4 [-3.2, +17.7] | -0.5 [-9.7, +7.9] | -1.9 [-4.3, +5.2] |

### Frontier difference all_gbt − STAC-Single [task-level interval, registered frontier draws]

| protocol | measure | four-suite mean | LIBERO-10 | spatial | goal | object |
|---|---|---|---|---|---|---|
| R | 3-12 % | +1.7 [-1.9, +4.4] | +4.1 [-2.0, +8.0] | +1.7 [-1.3, +7.6] | -2.8 [-15.2, +4.9] | +3.8 [+0.9, +5.3] |
| R | at 5 % | +3.3 [-3.2, +5.8] | +7.5 [-11.1, +10.7] | +2.5 [-5.3, +11.2] | -0.1 [-17.3, +6.8] | +3.2 [-0.7, +6.2] |
| R | at 10 % | +1.0 [-2.8, +4.7] | +5.6 [-7.7, +10.6] | +0.1 [-0.6, +8.0] | -6.2 [-15.2, +5.1] | +4.4 [-0.3, +6.1] |
| C | 3-12 % | +4.2 [+0.4, +6.1] | +6.8 [-3.6, +11.4] | +2.3 [-1.8, +11.5] | +4.5 [-3.2, +8.1] | +3.2 [+1.1, +5.2] |
| C | at 5 % | +2.4 [-1.0, +7.1] | +5.1 [-4.7, +13.2] | +2.1 [-4.6, +13.8] | +0.4 [-8.1, +10.2] | +2.0 [-1.0, +6.1] |
| C | at 10 % | +7.2 [-0.4, +7.3] | +17.4 [-9.2, +16.1] | +1.8 [-1.5, +11.9] | +5.6 [-4.2, +12.3] | +3.9 [+1.9, +6.4] |
| T | 3-12 % | -0.3 [-2.8, +4.4] | +0.6 [-4.0, +8.5] | +0.8 [-6.6, +15.5] | -4.5 [-9.0, +3.2] | +1.7 [-3.1, +4.4] |
| T | at 5 % | -0.3 [-4.8, +5.8] | +2.3 [-4.2, +11.4] | -0.6 [-13.5, +19.0] | -5.2 [-10.7, +6.4] | +2.3 [-10.0, +6.5] |
| T | at 10 % | +0.4 [-2.3, +5.5] | -1.0 [-6.8, +12.7] | +1.7 [-4.4, +17.7] | -3.4 [-8.8, +3.6] | +4.3 [-0.7, +5.4] |

### False alarms and loss

Realised false-alarm rate on test successes at the 15 % target (tau from the validation successes, q = .25 windows; e3_eval panel 'fpr') and its per-task sd (tasks with >= 5 test successes); realised loss of successes (%) of the gate + timer + X rule chosen at the 10 % budget (frontier point, draw 0).

| row | protocol | FAR four-suite mean | FAR LIBERO-10 | FAR spatial | FAR goal | FAR object | FAR sd (mean4) | loss@10 % (mean4) | loss@10 % LIBERO-10 | loss@10 % spatial | loss@10 % goal | loss@10 % object |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all_gbt | R | 20.3 | 38.4 | 14.4 | 19.2 | 9.0 | 26.0 | 13.8 | 9.3 | 13.6 | 22.5 | 9.8 |
| all_gbt | C | 19.7 | 32.1 | 25.2 | 10.9 | 10.5 | 23.9 | 16.1 | 10.0 | 23.0 | 18.6 | 12.7 |
| all_gbt | T | 19.4 | 34.6 | 22.3 | 12.7 | 8.0 | 23.5 | 16.1 | 13.5 | 29.8 | 12.6 | 8.6 |
| ActProbe (ens) | R | 37.5 | 63.1 | 41.5 | 14.3 | 31.3 | 42.0 | 20.9 | 17.4 | 31.4 | 6.4 | 28.2 |
| ActProbe (ens) | C | 35.4 | 65.1 | 35.2 | 24.4 | 16.8 | 41.9 | 26.9 | 12.6 | 35.8 | 28.1 | 30.9 |
| ActProbe (ens) | T | 24.4 | 56.8 | 31.6 | 4.9 | 4.3 | 25.3 | 12.4 | 10.9 | 29.4 | 4.1 | 5.2 |
| STAC-Single | R | 16.1 | 40.6 | 1.1 | 11.0 | 11.7 | 21.7 | 9.6 | 8.4 | 9.9 | 10.2 | 9.8 |
| STAC-Single | C | 16.3 | 41.3 | 1.3 | 10.8 | 11.7 | 21.7 | 14.4 | 15.1 | 13.4 | 17.7 | 11.3 |
| STAC-Single | T | 16.8 | 41.4 | 1.3 | 12.9 | 11.7 | 22.4 | 10.6 | 12.5 | 10.2 | 12.4 | 7.3 |
| gate + timer | R | – | – | – | – | – | – | 9.0 | 11.8 | 8.5 | 11.0 | 4.6 |
| gate + timer | C | – | – | – | – | – | – | 12.6 | 13.2 | 12.0 | 15.9 | 9.1 |
| gate + timer | T | – | – | – | – | – | – | 5.9 | 11.5 | 1.8 | 1.4 | 9.1 |

### Detector metrics (information): same-task still-running AUROC at q = .25 / pooled metric at q = .25

| row | protocol | four-suite mean | LIBERO-10 | spatial | goal | object |
|---|---|---|---|---|---|---|
| all_gbt | R | 73.1 / 75.1 | 68.4 / 69.1 | 59.6 / 65.4 | 79.9 / 82.7 | 84.3 / 83.2 |
| all_gbt | C | 73.1 / 74.0 | 68.4 / 67.9 | 61.4 / 63.5 | 80.0 / 82.9 | 82.6 / 81.8 |
| all_gbt | T | 73.1 / 74.0 | 68.4 / 67.9 | 61.4 / 63.5 | 80.0 / 82.9 | 82.6 / 81.8 |
| ActProbe (ens) | R | 70.5 / 70.4 | 70.2 / 67.6 | 59.0 / 67.7 | 79.2 / 71.4 | 73.5 / 74.8 |
| ActProbe (ens) | C | 68.7 / 67.8 | 69.8 / 66.9 | 56.3 / 65.5 | 77.5 / 63.7 | 71.1 / 74.9 |
| ActProbe (ens) | T | 68.6 / 68.0 | 70.9 / 68.0 | 59.3 / 65.6 | 79.7 / 67.2 | 64.4 / 71.1 |
| STAC-Single | R | 72.6 / 74.5 | 69.7 / 70.4 | 62.6 / 72.0 | 79.7 / 80.5 | 78.2 / 75.2 |
| STAC-Single | C | 72.6 / 74.5 | 69.7 / 70.4 | 62.6 / 72.0 | 79.7 / 80.5 | 78.2 / 75.2 |
| STAC-Single | T | 72.6 / 74.5 | 69.7 / 70.4 | 62.6 / 72.0 | 79.7 / 80.5 | 78.2 / 75.2 |

### Q58 as numbers (registered ranges; inside / outside computed mechanically; C row next to each)

| part | quantity | T value | C value | R (registered) | registered range | T inside | C inside |
|---|---|---|---|---|---|---|---|
| (a) | ActProbe realised false-alarm rate on unseen test successes at the 15 % target (four-suite mean) | 24.4 | 35.4 | 37.5 | [10, 25] | inside | outside |
| (b) | frontier all_gbt - ActProbe (3-12 %), four-suite mean, task CI includes 0 | +0.5 [-3.0, +6.1] | +7.3 [+2.5, +13.5] | +7.3 | [0, +5] and task CI includes 0 | inside | outside |
| (c) | frontier all_gbt - ActProbe, LIBERO-spatial | +8.0 [-2.3, +21.2] | +13.0 [+2.2, +28.1] | +19.5 | [+2, +12] | inside | outside |
| (d) | frontier STAC-Single - ActProbe, four-suite mean | +0.9 [-3.0, +4.6] | +3.1 [-0.8, +10.7] | +5.6 | [-2, +4] | inside | inside |
| (e1) | all_gbt frontier level change vs R (57.2) | -2.3 | +0.2 | +0.0 | |change| < 4 | inside | inside |
| (e2) | ActProbe frontier level change vs R (49.9) | +4.5 | +0.2 | +0.0 | >= +3 | inside | outside |

### ActProbe fits (CPU; epochs run / selected epoch per fold and seed)

| protocol | unseen_0 | unseen_1 | unseen_2 | unseen_3 | unseen_4 |
|---|---|---|---|---|---|
| C | 70/20, 75/25, 110/60 | 215/165, 115/65, 235/185 | 150/100, 110/60, 105/55 | 165/115, 225/175, 155/105 | 85/35, 85/35, 190/140 |
| T | 85/35, 115/65, 285/235 | 65/15, 65/15, 75/25 | 60/10, 65/15, 55/5 | 70/20, 60/10, 80/30 | 70/20, 85/35, 75/25 |

### Notes (facts of this run)

- **One run.** Token c29f1a9; all 40 fits (30 ActProbe on CPU, 10 all_gbt) ran once, nothing crashed, and nothing
  was refitted. Per-call scores: `results/method_own/q58/scores/` (all_gbt per protocol and fold; ActProbe ensemble;
  STAC-Single). Per-seed ActProbe runs: `results/method_own/q58/runs/{C,T}/`. Full panel and frontier output:
  `results/method_own/q58/RESULT_q58.json`. Logs: `logs/q58/`.
- **all_gbt test scores are bit-identical under C and T**: same training episodes and seeds; max |diff| 0. Its C / T
  differences (level 57.4 vs 54.9) come only from the validation set used for the threshold and the rule parameters.
- **STAC-Single's scores are identical in R, C and T**, yet its four-suite level moves (55.5 / 53.2 / 55.3;
  LIBERO-10 41.1 / 35.7 / 45.2). The decision calibration — validation set and the training part's timer — alone
  moves a fixed score by about 2 points on the mean and up to 9 points in one suite. This is the scale of
  protocol-level variation against which the differences above can be read.
- **ActProbe under T stops early.** The selected epoch is 5–35 in folds 1–4 (C: 25–185). The validation AUROC on
  held-out tasks peaks early.
- **ActProbe's false-alarm rate under T is 24.4 % on the four-suite mean.** By suite: LIBERO-10 56.8 %, spatial
  31.6 %, goal 4.9 %, object 4.3 %; per-task sd 25.3. R: 37.5 % (sd 42.0); C: 35.4 % (sd 41.9).
- **Points outside their own intervals.** Some point values at 5 % / 10 % lie outside their own task-level
  percentile intervals, e.g. C, LIBERO-10, all_gbt − ActProbe at 10 %: +16.9 [−9.6, +11.4]. The registered
  procedure re-chooses the parameters in every draw, and draw 0 is not the centre of the draws. The same happens for
  R in the registered output (e.g. LIBERO-10 at 10 %: +13.4 [−3.5, +16.2] is inside, but similar cases exist).
- **R's ActProbe was trained on GPU 1 (J7); C's and T's on CPU.** C − R therefore mixes "24 instead of 32 training
  tasks" with a CPU / GPU numerical difference. T − C does not: both are on CPU.
