# Q62b: design review of direction D16 (campaign 9) on campaign 1 — post hoc, privileged ([exp-Q62])

Written 2026-11-21 15:54 by `scripts/q62_report.py` from `scratch/q62/q62_result.pkl` (`scripts/q62_run.py`, run 2026-11-21 15:54, 535 s) and `scratch/q62/scene_vary.json`. Prediction Q62b registered at fc4f7e4 (Q62 closed as not evaluable). Code commit f7e0357; results commit: pending. Data: campaign1_valid (every record gpu = 1; 40 tasks × 50 scenes × 2 noise seeds), the seen folds of the round-7 evaluation (token 928f258) and its saved per-call scores; test folds read before (post hoc). No rollout, no baseline trained. **A design analysis with a privileged prior (the outcome of another rollout of the same scene), not a method result.**

## 0. Definitions and checks

- Twin k(u) = outcome of the other noise seed of the same (task, init). EXACT tasks: identical fixture and object poses in the two seeds' recorded scene arrays (`repset.exact_twin`); DISPLACED: identical objects, fixtures displaced. Constant within every task (asserted). Both seeds of every scene lie on the same side of all five seen splits (asserted).
- Composition = `src/method_own/rim.py` (m = 1, κ from KAPPAS by log-likelihood, s_t = logit p_g + a logit r + b e_t + c, e_t = log1p(STAC / q), q = median STAC of the fit calls), fitted per seen fold on that fold's TRAIN episodes, separately for EXACT and DISPLACED tasks (one parameter set per twin error, as the frozen configuration), applied to the fold's val and test episodes. Rehearsal free (no charge).
- Same-task AUROC: e3_eval conventions (pairs inside a fold; ActProbe / SAFE-LSTM windows tie-snapped over the fold's test set); intervals [scenes] [tasks] with INDEPENDENT draws per suite (`boot_run.py` 'perm' scheme, as eval_r9). Group value (i) = mean of the suite-group values, per draw (the registered reading for (b) and (c)); (ii) = pooled over the group's tasks (pair sums).
- Frontier: `e3_eval.frontier_cell` with one column per episode (registered task / scene draws, seed BOOT_SEED + 7 + suite index), gate + timer + alarm; parameters chosen on the WHOLE suite's validation part, evaluation restricted to the test episodes of the subgroup's tasks (parameters unchanged). Group (i) = mean of the suite-groups' curves per draw; (ii) = pooled over the group's tasks (lost / saved sums of the suite-groups, each with its suite's parameters). The registered 'frontier_pooled' (all suites in one setting) is not computed.
- Checks before any new row: this code reproduces the registered same-task AUROC (eval_r9 RESULT.json panel_ind), the pooled metric and the frontier (eval RESULT.json) of STAC-Single, ActProbe and all_gbt: max |diff| 1.3e-15 / 1.3e-15. Lock-denied count 0 (lock off: post hoc on test folds, as registered).

## 1. Scene effect per suite (two noise seeds per scene)

Estimator = `rep_analysis.icc_all` (the estimator of `results/rep/A1_icc.csv`): pooled pairwise ICC = Σ over within-scene pairs of c_j c_k / Σ over pairs of (c_j² + c_k²)/2, c = y − task failure rate, pooled over the tasks of the group (one pair per scene with two seeds); intervals: scenes resampled within task [scenes], tasks resampled [tasks] (2,000 draws, independent per group). LIBERO-10 from its exact replicates (rounds 4–8, up to 6 per scene): 0.479 [0.414, 0.529] [scenes] [0.413, 0.556] [tasks].

| group | scenes | failure rate % | scenes with 0 / 1 / 2 failures | pairwise ICC [scenes] [tasks] | ANOVA ICC |
|---|---|---|---|---|---|
| libero_object (EXACT) | 500 | 7.0 | 453 / 24 / 23 | 0.618 [+0.459, +0.738] [+0.429, +0.743] | 0.624 |
| LIBERO-10 exact 5 (EXACT) | 250 | 42.6 | 116 / 55 / 79 | 0.505 [+0.372, +0.607] [+0.438, +0.571] | 0.512 |
| LIBERO-10 displaced 5 (DISPLACED) | 250 | 19.8 | 178 / 45 / 27 | 0.302 [+0.134, +0.458] [+0.159, +0.444] | 0.311 |
| libero_spatial (DISPLACED) | 500 | 21.4 | 358 / 70 / 72 | 0.283 [+0.157, +0.389] [+0.155, +0.370] | 0.293 |
| libero_goal (DISPLACED) | 500 | 12.6 | 408 / 58 / 34 | 0.412 [+0.273, +0.526] [+0.238, +0.545] | 0.420 |
| LIBERO-10 (10 tasks) | 500 | 31.2 | 294 / 100 / 106 | 0.430 [+0.330, +0.518] [+0.335, +0.516] | 0.439 |
| EXACT (15 tasks: object + L10 exact) | 750 | 18.9 | 569 / 79 / 102 | 0.546 [+0.444, +0.626] [+0.469, +0.632] | 0.553 |
| DISPLACED (25 tasks: spatial + goal + L10 displaced) | 1250 | 17.6 | 944 / 173 / 133 | 0.337 [+0.253, +0.406] [+0.256, +0.407] | 0.346 |
| forty-task mixture (4 suites) | 2000 | 18.1 | 1513 / 252 / 235 | 0.420 [+0.355, +0.467] [+0.354, +0.483] | 0.429 |

Per task (fixture displacement between the two seeds of a scene: median / max over the 50 scenes):

| task | twin | fixture displacement mm (median / max) | fail % | scenes 0 / 1 / 2 | pairwise ICC [scenes] |
|---|---|---|---|---|---|
| nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | DISPLACED | 9.9 / 19.2 | 7 | 43 / 7 / 0 | -0.075 [-0.14, -0.03] |
| nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_it | DISPLACED | 12.9 / 19.7 | 5 | 46 / 3 / 1 | 0.368 [-0.06, +1.00] |
| nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | DISPLACED | 10.2 / 18.0 | 26 | 31 / 12 / 7 | 0.376 [+0.07, +0.65] |
| nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | DISPLACED | 10.0 / 18.7 | 51 | 15 / 19 / 16 | 0.240 [-0.05, +0.49] |
| nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_the_basket | EXACT | 0.0 / 0.0 | 39 | 24 / 13 / 13 | 0.454 [+0.18, +0.68] |
| nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_basket | EXACT | 0.0 / 0.0 | 58 | 16 / 10 / 24 | 0.589 [+0.35, +0.80] |
| nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | EXACT | 0.0 / 0.0 | 16 | 39 / 6 / 5 | 0.554 [+0.17, +0.84] |
| nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_and_white_mug_on_the_right_plate | EXACT | 0.0 / 0.0 | 45 | 20 / 15 / 15 | 0.394 [+0.13, +0.64] |
| nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudding_to_the_right_of_the_plate | EXACT | 0.0 / 0.0 | 55 | 17 / 11 / 22 | 0.556 [+0.30, +0.76] |
| nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_caddy | DISPLACED | 9.0 / 18.1 | 10 | 43 / 4 / 3 | 0.556 [-0.04, +0.90] |
| nom_spatial/pick_up_the_black_bowl_between_the_plate_and_the_ramekin_and_place_it_on_the_plate | DISPLACED | 12.4 / 18.5 | 6 | 45 / 4 / 1 | 0.291 [-0.08, +0.79] |
| nom_spatial/pick_up_the_black_bowl_from_table_center_and_place_it_on_the_plate | DISPLACED | 13.0 / 19.7 | 3 | 47 / 3 / 0 | -0.031 [-0.08, -0.01] |
| nom_spatial/pick_up_the_black_bowl_in_the_top_drawer_of_the_wooden_cabinet_and_place_it_on_the_plate | DISPLACED | 12.3 / 18.5 | 38 | 24 / 14 / 12 | 0.406 [+0.13, +0.64] |
| nom_spatial/pick_up_the_black_bowl_next_to_the_cookie_box_and_place_it_on_the_plate | DISPLACED | 13.5 / 19.0 | 5 | 45 / 5 / 0 | -0.053 [-0.10, -0.02] |
| nom_spatial/pick_up_the_black_bowl_next_to_the_plate_and_place_it_on_the_plate | DISPLACED | 12.4 / 18.9 | 21 | 35 / 9 / 6 | 0.458 [+0.10, +0.73] |
| nom_spatial/pick_up_the_black_bowl_next_to_the_ramekin_and_place_it_on_the_plate | DISPLACED | 12.0 / 19.2 | 7 | 44 / 5 / 1 | 0.232 [-0.09, +0.67] |
| nom_spatial/pick_up_the_black_bowl_on_the_cookie_box_and_place_it_on_the_plate | DISPLACED | 12.7 / 18.7 | 5 | 46 / 3 / 1 | 0.368 [-0.06, +0.96] |
| nom_spatial/pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_plate | DISPLACED | 13.0 / 19.5 | 95 | 0 / 5 / 45 | -0.053 [-0.11, -0.02] |
| nom_spatial/pick_up_the_black_bowl_on_the_stove_and_place_it_on_the_plate | DISPLACED | 12.3 / 18.9 | 17 | 36 / 11 / 3 | 0.220 [-0.14, +0.54] |
| nom_spatial/pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on_the_plate | DISPLACED | 11.2 / 19.3 | 17 | 36 / 11 / 3 | 0.220 [-0.13, +0.55] |
| nom_goal/open_the_middle_drawer_of_the_cabinet | DISPLACED | 13.0 / 18.8 | 4 | 48 / 0 / 2 | 1.000 [+1.00, +1.00] |
| nom_goal/open_the_top_drawer_and_put_the_bowl_inside | DISPLACED | 13.1 / 18.2 | 22 | 35 / 8 / 7 | 0.534 [+0.20, +0.79] |
| nom_goal/push_the_plate_to_the_front_of_the_stove | DISPLACED | 12.4 / 18.8 | 3 | 47 / 3 / 0 | -0.031 [-0.08, -0.01] |
| nom_goal/put_the_bowl_on_the_plate | DISPLACED | 13.7 / 18.0 | 6 | 44 / 6 / 0 | -0.064 [-0.12, -0.02] |
| nom_goal/put_the_bowl_on_the_stove | DISPLACED | 13.2 / 18.6 | 3 | 47 / 3 / 0 | -0.031 [-0.08, -0.01] |
| nom_goal/put_the_bowl_on_top_of_the_cabinet | DISPLACED | 13.5 / 19.7 | 7 | 44 / 5 / 1 | 0.232 [-0.09, +0.66] |
| nom_goal/put_the_cream_cheese_in_the_bowl | DISPLACED | 14.1 / 19.6 | 35 | 27 / 11 / 12 | 0.516 [+0.24, +0.75] |
| nom_goal/put_the_wine_bottle_on_the_rack | DISPLACED | 12.8 / 18.9 | 23 | 34 / 9 / 7 | 0.492 [+0.17, +0.77] |
| nom_goal/put_the_wine_bottle_on_top_of_the_cabinet | DISPLACED | 14.0 / 18.5 | 19 | 34 / 13 / 3 | 0.155 [-0.17, +0.46] |
| nom_goal/turn_on_the_stove | DISPLACED | 12.7 / 19.4 | 4 | 48 / 0 / 2 | 1.000 [+1.00, +1.00] |
| nom_object/pick_up_the_alphabet_soup_and_place_it_in_the_basket | EXACT | 0.0 / 0.0 | 8 | 44 / 4 / 2 | 0.457 [-0.06, +0.88] |
| nom_object/pick_up_the_bbq_sauce_and_place_it_in_the_basket | EXACT | 0.0 / 0.0 | 3 | 48 / 1 / 1 | 0.656 [-0.03, +1.00] |
| nom_object/pick_up_the_butter_and_place_it_in_the_basket | EXACT | 0.0 / 0.0 | 0 | 50 / 0 / 0 | – [–] |
| nom_object/pick_up_the_chocolate_pudding_and_place_it_in_the_basket | EXACT | 0.0 / 0.0 | 14 | 42 / 2 / 6 | 0.834 [+0.54, +1.00] |
| nom_object/pick_up_the_cream_cheese_and_place_it_in_the_basket | EXACT | 0.0 / 0.0 | 0 | 50 / 0 / 0 | – [–] |
| nom_object/pick_up_the_ketchup_and_place_it_in_the_basket | EXACT | 0.0 / 0.0 | 7 | 45 / 3 / 2 | 0.539 [-0.05, +1.00] |
| nom_object/pick_up_the_milk_and_place_it_in_the_basket | EXACT | 0.0 / 0.0 | 6 | 45 / 4 / 1 | 0.291 [-0.08, +0.78] |
| nom_object/pick_up_the_orange_juice_and_place_it_in_the_basket | EXACT | 0.0 / 0.0 | 7 | 44 / 5 / 1 | 0.232 [-0.09, +0.66] |
| nom_object/pick_up_the_salad_dressing_and_place_it_in_the_basket | EXACT | 0.0 / 0.0 | 13 | 42 / 3 / 5 | 0.735 [+0.33, +1.00] |
| nom_object/pick_up_the_tomato_sauce_and_place_it_in_the_basket | EXACT | 0.0 / 0.0 | 12 | 43 / 2 / 5 | 0.811 [+0.46, +1.00] |

LIBERO-10 exact tasks: LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_the_basket; LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_basket; LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket; LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_and_white_mug_on_the_right_plate; LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudding_to_the_right_of_the_plate.

LIBERO-10 displaced tasks: KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it; KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_it; KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it; KITCHEN_SCENE8_put_both_moka_pots_on_the_stove; STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_caddy.

## 2. Privileged upper bound: one rehearsal (the other seed) composed with STAC-Single, seen test folds

### Same-task still-running AUROC (levels; group value (i) mean of suite-groups / (ii) pooled over tasks)

**q = 0.25**

| row | EXACT (15 tasks: object + L10 exact) | DISPLACED (25 tasks: spatial + goal + L10 displaced) | forty-task mixture (4 suites) | LIBERO-10 (10 tasks) | libero_object (EXACT) | LIBERO-10 exact 5 (EXACT) | LIBERO-10 displaced 5 (DISPLACED) | libero_spatial (DISPLACED) | libero_goal (DISPLACED) |
|---|---|---|---|---|---|---|---|---|---|
| stac_single | 75.5 / 74.8 | 68.9 / 69.4 | 72.5 / 71.5 | 69.9 / 69.9 | 78.1 / 78.1 | 72.9 / 72.9 | 64.7 / 64.7 | 62.2 / 62.2 | 79.7 / 79.7 |
| actprobe | 74.3 / 73.8 | 68.1 / 68.3 | 71.1 / 70.5 | 70.3 / 70.3 | 76.0 / 76.0 | 72.6 / 72.6 | 66.5 / 66.5 | 58.0 / 58.0 | 79.9 / 79.9 |
| all_gbt | 75.8 / 74.1 | 69.4 / 69.7 | 73.0 / 71.5 | 68.5 / 68.5 | 82.0 / 82.0 | 69.7 / 69.7 | 66.5 / 66.5 | 62.1 / 62.1 | 79.5 / 79.5 |
| safe_lstm | 66.7 / 67.4 | 64.2 / 63.8 | 64.5 / 65.3 | 68.5 / 68.5 | 64.2 / 64.2 | 69.2 / 69.2 | 67.4 / 67.4 | 58.2 / 58.2 | 67.1 / 67.1 |
| twin | 77.9 / 77.1 | 66.2 / 66.4 | 71.5 / 70.7 | 71.3 / 71.3 | 80.6 / 80.6 | 75.1 / 75.1 | 64.8 / 64.8 | 63.8 / 63.8 | 70.0 / 70.0 |
| twin + STAC-Single | 85.6 / 84.9 | 73.8 / 74.4 | 79.7 / 78.6 | 77.7 / 77.7 | 88.4 / 88.4 | 82.9 / 82.9 | 68.7 / 68.7 | 68.0 / 68.0 | 84.6 / 84.6 |

**q = 0.50**

| row | EXACT (15 tasks: object + L10 exact) | DISPLACED (25 tasks: spatial + goal + L10 displaced) | forty-task mixture (4 suites) | LIBERO-10 (10 tasks) | libero_object (EXACT) | LIBERO-10 exact 5 (EXACT) | LIBERO-10 displaced 5 (DISPLACED) | libero_spatial (DISPLACED) | libero_goal (DISPLACED) |
|---|---|---|---|---|---|---|---|---|---|
| stac_single | 92.5 / 91.2 | 80.4 / 79.7 | 86.3 / 84.3 | 82.1 / 82.1 | 97.7 / 97.7 | 87.3 / 87.3 | 75.8 / 75.8 | 80.7 / 80.7 | 84.6 / 84.6 |
| actprobe | 89.8 / 88.9 | 80.2 / 80.1 | 84.4 / 83.6 | 83.3 / 83.3 | 93.2 / 93.2 | 86.3 / 86.3 | 79.8 / 79.8 | 80.0 / 80.0 | 80.9 / 80.9 |
| all_gbt | 91.0 / 90.0 | 80.4 / 79.8 | 85.4 / 83.8 | 82.5 / 82.5 | 94.8 / 94.8 | 87.1 / 87.1 | 76.9 / 76.9 | 80.3 / 80.3 | 83.9 / 83.9 |
| safe_lstm | 81.7 / 80.6 | 74.1 / 75.1 | 77.4 / 77.3 | 76.4 / 76.4 | 86.3 / 86.3 | 77.2 / 77.2 | 75.3 / 75.3 | 76.6 / 76.6 | 70.4 / 70.4 |
| twin | 77.0 / 75.9 | 65.9 / 64.3 | 71.1 / 68.9 | 68.5 / 68.5 | 81.7 / 81.7 | 72.4 / 72.4 | 63.7 / 63.7 | 61.8 / 61.8 | 72.3 / 72.3 |
| twin + STAC-Single | 92.0 / 90.9 | 82.6 / 81.7 | 87.4 / 85.4 | 83.0 / 83.0 | 96.2 / 96.2 | 87.7 / 87.7 | 77.2 / 77.2 | 82.7 / 82.7 | 87.9 / 87.9 |

Twin alone and the composed prior before the first action (q = 0, all same-task pairs):

| row | EXACT (15 tasks: object + L10 exact) | DISPLACED (25 tasks: spatial + goal + L10 displaced) | forty-task mixture (4 suites) | LIBERO-10 (10 tasks) | libero_object (EXACT) | LIBERO-10 exact 5 (EXACT) | LIBERO-10 displaced 5 (DISPLACED) | libero_spatial (DISPLACED) | libero_goal (DISPLACED) |
|---|---|---|---|---|---|---|---|---|---|
| twin (pre-execution) | 77.9 / 77.1 | 66.3 / 66.5 | 71.5 / 70.7 | 71.3 / 71.3 | 80.6 / 80.6 | 75.1 / 75.1 | 64.8 / 64.8 | 63.8 / 63.8 | 70.2 / 70.2 |
| composed prior only | 77.9 / 77.1 | 66.3 / 66.5 | 71.5 / 70.7 | 71.3 / 71.3 | 80.6 / 80.6 | 75.1 / 75.1 | 64.8 / 64.8 | 63.8 / 63.8 | 70.2 / 70.2 |

### Differences, same-task AUROC (value [scenes] [tasks]; (i) mean of suite-groups, (ii) pooled)

| difference | q | group | (i) | (ii) pooled |
|---|---|---|---|---|
| twin + STAC − stac_single | 0.25 | EXACT (15 tasks: object + L10 exact) | +10.14 [+5.48, +15.40] [+4.30, +18.02] | +10.11 [+5.79, +14.81] [+4.03, +17.31] |
| twin + STAC − stac_single | 0.25 | DISPLACED (25 tasks: spatial + goal + L10 displaced) | +4.89 [+2.08, +7.88] [+2.34, +8.75] | +5.01 [+2.16, +8.01] [+2.45, +8.38] |
| twin + STAC − stac_single | 0.25 | forty-task mixture (4 suites) | +7.19 [+4.39, +10.14] [+4.11, +11.28] | +7.06 [+4.50, +9.64] [+4.13, +10.34] |
| twin + STAC − stac_single | 0.25 | LIBERO-10 (10 tasks) | +7.82 [+3.94, +11.85] [+2.64, +13.80] | +7.82 [+3.94, +11.85] [+2.64, +13.80] |
| twin + STAC − stac_single | 0.25 | libero_object (EXACT) | +10.24 [+2.84, +19.16] [+1.98, +22.57] | +10.24 [+2.84, +19.16] [+1.98, +22.57] |
| twin + STAC − stac_single | 0.25 | LIBERO-10 exact 5 (EXACT) | +10.04 [+4.82, +15.41] [+1.65, +19.24] | +10.04 [+4.82, +15.41] [+1.65, +19.24] |
| twin + STAC − stac_single | 0.25 | LIBERO-10 displaced 5 (DISPLACED) | +3.99 [-0.73, +9.97] [-1.46, +9.51] | +3.99 [-0.73, +9.97] [-1.46, +9.51] |
| twin + STAC − stac_single | 0.25 | libero_spatial (DISPLACED) | +5.79 [+1.11, +11.08] [+1.53, +10.17] | +5.79 [+1.11, +11.08] [+1.53, +10.17] |
| twin + STAC − stac_single | 0.25 | libero_goal (DISPLACED) | +4.91 [+0.92, +9.83] [+0.52, +13.41] | +4.91 [+0.92, +9.83] [+0.52, +13.41] |
| twin + STAC − stac_single | 0.50 | EXACT (15 tasks: object + L10 exact) | -0.56 [-2.54, +1.44] [-1.89, +2.45] | -0.32 [-2.72, +2.25] [-1.78, +1.88] |
| twin + STAC − stac_single | 0.50 | DISPLACED (25 tasks: spatial + goal + L10 displaced) | +2.23 [-0.16, +4.83] [-0.68, +4.74] | +2.02 [-0.19, +4.54] [-0.39, +4.81] |
| twin + STAC − stac_single | 0.50 | forty-task mixture (4 suites) | +1.15 [-0.66, +3.06] [-0.79, +3.07] | +1.09 [-0.56, +2.85] [-0.55, +2.91] |
| twin + STAC − stac_single | 0.50 | LIBERO-10 (10 tasks) | +0.87 [-1.54, +3.46] [-1.11, +3.28] | +0.87 [-1.54, +3.46] [-1.11, +3.28] |
| twin + STAC − stac_single | 0.50 | libero_object (EXACT) | -1.55 [-2.69, -0.76] [-3.05, -0.95] | -1.55 [-2.69, -0.76] [-3.05, -0.95] |
| twin + STAC − stac_single | 0.50 | LIBERO-10 exact 5 (EXACT) | +0.42 [-3.49, +4.39] [-1.88, +6.81] | +0.42 [-3.49, +4.39] [-1.88, +6.81] |
| twin + STAC − stac_single | 0.50 | LIBERO-10 displaced 5 (DISPLACED) | +1.42 [-1.39, +4.29] [-2.90, +3.36] | +1.42 [-1.39, +4.29] [-2.90, +3.36] |
| twin + STAC − stac_single | 0.50 | libero_spatial (DISPLACED) | +1.97 [-1.34, +6.20] [-1.48, +7.69] | +1.97 [-1.34, +6.20] [-1.48, +7.69] |
| twin + STAC − stac_single | 0.50 | libero_goal (DISPLACED) | +3.31 [-1.92, +10.31] [-3.97, +9.09] | +3.31 [-1.92, +10.31] [-3.97, +9.09] |
| twin + STAC − actprobe | 0.25 | EXACT (15 tasks: object + L10 exact) | +11.33 [+6.76, +16.40] [+6.58, +16.87] | +11.04 [+6.47, +15.85] [+6.34, +16.29] |
| twin + STAC − actprobe | 0.25 | DISPLACED (25 tasks: spatial + goal + L10 displaced) | +5.65 [+1.65, +9.43] [+2.62, +10.33] | +6.08 [+2.17, +9.82] [+2.78, +10.08] |
| twin + STAC − actprobe | 0.25 | forty-task mixture (4 suites) | +8.59 [+5.42, +11.64] [+5.67, +11.97] | +8.07 [+4.99, +11.15] [+5.21, +11.14] |
| twin + STAC − actprobe | 0.25 | LIBERO-10 (10 tasks) | +7.36 [+2.51, +12.22] [+2.02, +12.85] | +7.36 [+2.51, +12.22] [+2.02, +12.85] |
| twin + STAC − actprobe | 0.25 | libero_object (EXACT) | +12.34 [+5.38, +20.53] [+5.85, +20.74] | +12.34 [+5.38, +20.53] [+5.85, +20.74] |
| twin + STAC − actprobe | 0.25 | LIBERO-10 exact 5 (EXACT) | +10.31 [+4.67, +16.56] [+3.27, +16.88] | +10.31 [+4.67, +16.56] [+3.27, +16.88] |
| twin + STAC − actprobe | 0.25 | LIBERO-10 displaced 5 (DISPLACED) | +2.27 [-5.55, +9.88] [-1.88, +12.61] | +2.27 [-5.55, +9.88] [-1.88, +12.61] |
| twin + STAC − actprobe | 0.25 | libero_spatial (DISPLACED) | +9.97 [+3.41, +16.13] [+4.13, +15.03] | +9.97 [+3.41, +16.13] [+4.13, +15.03] |
| twin + STAC − actprobe | 0.25 | libero_goal (DISPLACED) | +4.71 [-1.12, +10.96] [-0.80, +12.07] | +4.71 [-1.12, +10.96] [-0.80, +12.07] |
| twin + STAC − actprobe | 0.50 | EXACT (15 tasks: object + L10 exact) | +2.19 [-0.80, +5.78] [-0.81, +6.74] | +2.00 [-1.08, +5.30] [-0.32, +5.82] |
| twin + STAC − actprobe | 0.50 | DISPLACED (25 tasks: spatial + goal + L10 displaced) | +2.36 [-1.76, +6.56] [+0.54, +6.18] | +1.64 [-2.46, +5.65] [-0.48, +4.67] |
| twin + STAC − actprobe | 0.50 | forty-task mixture (4 suites) | +3.05 [+0.09, +6.33] [+0.92, +6.53] | +1.78 [-0.99, +4.57] [+0.06, +3.71] |
| twin + STAC − actprobe | 0.50 | LIBERO-10 (10 tasks) | -0.37 [-4.47, +3.63] [-1.91, +1.72] | -0.37 [-4.47, +3.63] [-1.91, +1.72] |
| twin + STAC − actprobe | 0.50 | libero_object (EXACT) | +2.96 [-1.48, +9.27] [-2.47, +11.36] | +2.96 [-1.48, +9.27] [-2.47, +11.36] |
| twin + STAC − actprobe | 0.50 | LIBERO-10 exact 5 (EXACT) | +1.43 [-2.48, +5.51] [+0.00, +4.89] | +1.43 [-2.48, +5.51] [+0.00, +4.89] |
| twin + STAC − actprobe | 0.50 | LIBERO-10 displaced 5 (DISPLACED) | -2.54 [-10.02, +4.74] [-4.55, -1.10] | -2.54 [-10.02, +4.74] [-4.55, -1.10] |
| twin + STAC − actprobe | 0.50 | libero_spatial (DISPLACED) | +2.62 [-2.77, +8.71] [-0.22, +6.62] | +2.62 [-2.77, +8.71] [-0.22, +6.62] |
| twin + STAC − actprobe | 0.50 | libero_goal (DISPLACED) | +7.00 [-0.52, +16.41] [+2.60, +17.22] | +7.00 [-0.52, +16.41] [+2.60, +17.22] |
| twin + STAC − all_gbt | 0.25 | EXACT (15 tasks: object + L10 exact) | +9.83 [+4.92, +14.99] [+4.71, +15.97] | +10.79 [+5.87, +15.92] [+4.76, +16.85] |
| twin + STAC − all_gbt | 0.25 | DISPLACED (25 tasks: spatial + goal + L10 displaced) | +4.40 [+0.91, +7.87] [+1.65, +8.16] | +4.67 [+1.20, +8.35] [+2.06, +8.16] |
| twin + STAC − all_gbt | 0.25 | forty-task mixture (4 suites) | +6.64 [+3.56, +9.69] [+3.98, +10.17] | +7.13 [+4.08, +10.17] [+3.99, +10.69] |
| twin + STAC − all_gbt | 0.25 | LIBERO-10 (10 tasks) | +9.23 [+4.36, +14.12] [+3.06, +15.49] | +9.23 [+4.36, +14.12] [+3.06, +15.49] |
| twin + STAC − all_gbt | 0.25 | libero_object (EXACT) | +6.41 [-0.49, +14.18] [+1.37, +13.60] | +6.41 [-0.49, +14.18] [+1.37, +13.60] |
| twin + STAC − all_gbt | 0.25 | LIBERO-10 exact 5 (EXACT) | +13.25 [+6.64, +19.99] [+3.43, +22.98] | +13.25 [+6.64, +19.99] [+3.43, +22.98] |
| twin + STAC − all_gbt | 0.25 | LIBERO-10 displaced 5 (DISPLACED) | +2.27 [-3.74, +8.12] [-2.66, +3.92] | +2.27 [-3.74, +8.12] [-2.66, +3.92] |
| twin + STAC − all_gbt | 0.25 | libero_spatial (DISPLACED) | +5.86 [-0.45, +12.13] [+2.10, +11.08] | +5.86 [-0.45, +12.13] [+2.10, +11.08] |
| twin + STAC − all_gbt | 0.25 | libero_goal (DISPLACED) | +5.07 [-0.68, +11.11] [-0.49, +14.97] | +5.07 [-0.68, +11.11] [-0.49, +14.97] |
| twin + STAC − all_gbt | 0.50 | EXACT (15 tasks: object + L10 exact) | +1.00 [-2.16, +4.65] [-1.56, +4.68] | +0.89 [-2.47, +4.57] [-1.40, +4.43] |
| twin + STAC − all_gbt | 0.50 | DISPLACED (25 tasks: spatial + goal + L10 displaced) | +2.25 [-1.22, +5.66] [-1.16, +5.15] | +1.97 [-1.54, +5.54] [-1.04, +5.44] |
| twin + STAC − all_gbt | 0.50 | forty-task mixture (4 suites) | +2.08 [-0.56, +4.82] [-0.51, +4.72] | +1.54 [-0.92, +4.11] [-0.48, +3.78] |
| twin + STAC − all_gbt | 0.50 | LIBERO-10 (10 tasks) | +0.46 [-3.50, +4.13] [-1.53, +2.75] | +0.46 [-3.50, +4.13] [-1.53, +2.75] |
| twin + STAC − all_gbt | 0.50 | libero_object (EXACT) | +1.41 [-2.17, +7.28] [-2.63, +7.08] | +1.41 [-2.17, +7.28] [-2.63, +7.08] |
| twin + STAC − all_gbt | 0.50 | LIBERO-10 exact 5 (EXACT) | +0.59 [-4.26, +5.66] [-2.07, +6.02] | +0.59 [-4.26, +5.66] [-2.07, +6.02] |
| twin + STAC − all_gbt | 0.50 | LIBERO-10 displaced 5 (DISPLACED) | +0.30 [-5.37, +6.11] [-5.26, +2.26] | +0.30 [-5.37, +6.11] [-5.26, +2.26] |
| twin + STAC − all_gbt | 0.50 | libero_spatial (DISPLACED) | +2.37 [-2.75, +8.15] [-3.13, +9.80] | +2.37 [-2.75, +8.15] [-3.13, +9.80] |
| twin + STAC − all_gbt | 0.50 | libero_goal (DISPLACED) | +4.09 [-2.34, +11.39] [-2.96, +8.53] | +4.09 [-2.34, +11.39] [-2.96, +8.53] |
| twin + STAC − safe_lstm | 0.25 | EXACT (15 tasks: object + L10 exact) | +18.98 [+11.38, +26.15] [+9.72, +27.55] | +17.50 [+10.49, +24.03] [+9.70, +26.44] |
| twin + STAC − safe_lstm | 0.25 | DISPLACED (25 tasks: spatial + goal + L10 displaced) | +9.52 [+3.76, +15.24] [+5.32, +14.39] | +10.57 [+4.78, +16.26] [+6.81, +15.05] |
| twin + STAC − safe_lstm | 0.25 | forty-task mixture (4 suites) | +15.16 [+10.41, +19.83] [+10.23, +20.26] | +13.35 [+8.91, +17.71] [+9.21, +17.39] |
| twin + STAC − safe_lstm | 0.25 | LIBERO-10 (10 tasks) | +9.18 [+2.64, +15.35] [+2.20, +15.37] | +9.18 [+2.64, +15.35] [+2.20, +15.37] |
| twin + STAC − safe_lstm | 0.25 | libero_object (EXACT) | +24.23 [+11.39, +37.01] [+6.97, +38.73] | +24.23 [+11.39, +37.01] [+6.97, +38.73] |
| twin + STAC − safe_lstm | 0.25 | LIBERO-10 exact 5 (EXACT) | +13.73 [+5.98, +21.75] [+6.23, +21.13] | +13.73 [+5.98, +21.75] [+6.23, +21.13] |
| twin + STAC − safe_lstm | 0.25 | LIBERO-10 displaced 5 (DISPLACED) | +1.33 [-8.89, +12.40] [-8.56, +10.39] | +1.33 [-8.89, +12.40] [-8.56, +10.39] |
| twin + STAC − safe_lstm | 0.25 | libero_spatial (DISPLACED) | +9.76 [-1.20, +20.29] [+4.63, +16.47] | +9.76 [-1.20, +20.29] [+4.63, +16.47] |
| twin + STAC − safe_lstm | 0.25 | libero_goal (DISPLACED) | +17.48 [+9.40, +26.11] [+11.61, +27.65] | +17.48 [+9.40, +26.11] [+11.61, +27.65] |
| twin + STAC − safe_lstm | 0.50 | EXACT (15 tasks: object + L10 exact) | +10.22 [+4.40, +16.89] [+3.79, +19.07] | +10.29 [+4.53, +16.77] [+4.11, +18.97] |
| twin + STAC − safe_lstm | 0.50 | DISPLACED (25 tasks: spatial + goal + L10 displaced) | +8.50 [+1.27, +15.84] [+0.20, +15.32] | +6.69 [-0.00, +13.07] [+0.75, +13.88] |
| twin + STAC − safe_lstm | 0.50 | forty-task mixture (4 suites) | +10.03 [+4.54, +15.75] [+4.03, +14.78] | +8.12 [+3.59, +12.54] [+3.68, +13.29] |
| twin + STAC − safe_lstm | 0.50 | LIBERO-10 (10 tasks) | +6.62 [+0.92, +12.54] [+1.26, +15.22] | +6.62 [+0.92, +12.54] [+1.26, +15.22] |
| twin + STAC − safe_lstm | 0.50 | libero_object (EXACT) | +9.93 [+0.85, +20.85] [-0.26, +23.48] | +9.93 [+0.85, +20.85] [-0.26, +23.48] |
| twin + STAC − safe_lstm | 0.50 | LIBERO-10 exact 5 (EXACT) | +10.50 [+3.32, +18.17] [+3.10, +19.28] | +10.50 [+3.32, +18.17] [+3.10, +19.28] |
| twin + STAC − safe_lstm | 0.50 | LIBERO-10 displaced 5 (DISPLACED) | +1.93 [-7.40, +11.23] [-5.30, +21.50] | +1.93 [-7.40, +11.23] [-5.30, +21.50] |
| twin + STAC − safe_lstm | 0.50 | libero_spatial (DISPLACED) | +6.05 [-3.92, +16.08] [-3.87, +17.95] | +6.05 [-3.92, +16.08] [-3.87, +17.95] |
| twin + STAC − safe_lstm | 0.50 | libero_goal (DISPLACED) | +17.51 [+1.75, +35.05] [-4.04, +19.55] | +17.51 [+1.75, +35.05] [-4.04, +19.55] |
| all_gbt − actprobe | 0.25 | EXACT (15 tasks: object + L10 exact) | +1.49 [-2.78, +5.55] [-1.91, +4.64] | +0.25 [-3.71, +4.06] [-3.12, +4.27] |
| all_gbt − actprobe | 0.25 | DISPLACED (25 tasks: spatial + goal + L10 displaced) | +1.25 [-2.26, +4.83] [-1.64, +6.03] | +1.41 [-2.05, +4.97] [-1.43, +4.70] |
| all_gbt − actprobe | 0.25 | forty-task mixture (4 suites) | +1.95 [-0.89, +4.67] [-0.17, +4.00] | +0.94 [-1.68, +3.47] [-1.23, +3.39] |
| all_gbt − actprobe | 0.25 | LIBERO-10 (10 tasks) | -1.86 [-5.83, +1.93] [-5.14, +2.49] | -1.86 [-5.83, +1.93] [-5.14, +2.49] |
| all_gbt − actprobe | 0.25 | libero_object (EXACT) | +5.93 [-1.17, +12.59] [+2.05, +9.57] | +5.93 [-1.17, +12.59] [+2.05, +9.57] |
| all_gbt − actprobe | 0.25 | LIBERO-10 exact 5 (EXACT) | -2.94 [-7.86, +1.59] [-8.52, +1.84] | -2.94 [-7.86, +1.59] [-8.52, +1.84] |
| all_gbt − actprobe | 0.25 | LIBERO-10 displaced 5 (DISPLACED) | +0.00 [-6.86, +6.43] [-4.95, +14.05] | +0.00 [-6.86, +6.43] [-4.95, +14.05] |
| all_gbt − actprobe | 0.25 | libero_spatial (DISPLACED) | +4.11 [-2.92, +11.10] [-1.74, +9.61] | +4.11 [-2.92, +11.10] [-1.74, +9.61] |
| all_gbt − actprobe | 0.25 | libero_goal (DISPLACED) | -0.36 [-5.15, +4.13] [-3.97, +1.51] | -0.36 [-5.15, +4.13] [-3.97, +1.51] |
| all_gbt − actprobe | 0.50 | EXACT (15 tasks: object + L10 exact) | +1.19 [-1.39, +4.44] [-0.69, +2.91] | +1.11 [-1.84, +4.45] [-0.61, +2.63] |
| all_gbt − actprobe | 0.50 | DISPLACED (25 tasks: spatial + goal + L10 displaced) | +0.11 [-3.41, +3.79] [-1.75, +3.77] | -0.33 [-3.91, +3.37] [-2.61, +2.38] |
| all_gbt − actprobe | 0.50 | forty-task mixture (4 suites) | +0.97 [-1.37, +3.74] [-0.56, +3.28] | +0.24 [-2.35, +2.97] [-1.55, +1.87] |
| all_gbt − actprobe | 0.50 | LIBERO-10 (10 tasks) | -0.83 [-5.12, +3.07] [-3.50, +1.76] | -0.83 [-5.12, +3.07] [-3.50, +1.76] |
| all_gbt − actprobe | 0.50 | libero_object (EXACT) | +1.55 [-1.00, +6.32] [+0.00, +4.38] | +1.55 [-1.00, +6.32] [+0.00, +4.38] |
| all_gbt − actprobe | 0.50 | LIBERO-10 exact 5 (EXACT) | +0.84 [-3.53, +5.51] [-2.21, +2.54] | +0.84 [-3.53, +5.51] [-2.21, +2.54] |
| all_gbt − actprobe | 0.50 | LIBERO-10 displaced 5 (DISPLACED) | -2.85 [-10.35, +3.78] [-5.52, +3.62] | -2.85 [-10.35, +3.78] [-5.52, +3.62] |
| all_gbt − actprobe | 0.50 | libero_spatial (DISPLACED) | +0.26 [-5.07, +5.55] [-3.81, +3.64] | +0.26 [-5.07, +5.55] [-3.81, +3.64] |
| all_gbt − actprobe | 0.50 | libero_goal (DISPLACED) | +2.92 [-2.86, +10.64] [+0.25, +10.14] | +2.92 [-2.86, +10.64] [+0.25, +10.14] |
| stac_single − actprobe | 0.25 | EXACT (15 tasks: object + L10 exact) | +1.18 [-2.61, +4.77] [-2.15, +4.04] | +0.93 [-2.82, +4.39] [-2.07, +3.78] |
| stac_single − actprobe | 0.25 | DISPLACED (25 tasks: spatial + goal + L10 displaced) | +0.75 [-2.67, +4.16] [-1.34, +3.60] | +1.07 [-2.22, +4.27] [-1.03, +3.40] |
| stac_single − actprobe | 0.25 | forty-task mixture (4 suites) | +1.40 [-1.37, +3.88] [-0.60, +3.17] | +1.01 [-1.55, +3.50] [-0.64, +2.68] |
| stac_single − actprobe | 0.25 | LIBERO-10 (10 tasks) | -0.46 [-4.26, +3.19] [-3.13, +2.50] | -0.46 [-4.26, +3.19] [-3.13, +2.50] |
| stac_single − actprobe | 0.25 | libero_object (EXACT) | +2.10 [-4.30, +7.61] [-3.62, +6.59] | +2.10 [-4.30, +7.61] [-3.62, +6.59] |
| stac_single − actprobe | 0.25 | LIBERO-10 exact 5 (EXACT) | +0.27 [-4.40, +4.74] [-3.73, +3.88] | +0.27 [-4.40, +4.74] [-3.73, +3.88] |
| stac_single − actprobe | 0.25 | LIBERO-10 displaced 5 (DISPLACED) | -1.72 [-8.82, +4.86] [-4.65, +6.03] | -1.72 [-8.82, +4.86] [-4.65, +6.03] |
| stac_single − actprobe | 0.25 | libero_spatial (DISPLACED) | +4.18 [-1.74, +10.00] [+1.10, +8.12] | +4.18 [-1.74, +10.00] [+1.10, +8.12] |
| stac_single − actprobe | 0.25 | libero_goal (DISPLACED) | -0.21 [-4.56, +4.46] [-4.10, +2.47] | -0.21 [-4.56, +4.46] [-4.10, +2.47] |
| stac_single − actprobe | 0.50 | EXACT (15 tasks: object + L10 exact) | +2.76 [+0.05, +6.26] [-0.48, +7.19] | +2.32 [-0.27, +5.41] [-0.45, +5.90] |
| stac_single − actprobe | 0.50 | DISPLACED (25 tasks: spatial + goal + L10 displaced) | +0.13 [-3.31, +3.76] [-1.79, +3.91] | -0.38 [-3.74, +2.95] [-2.92, +2.57] |
| stac_single − actprobe | 0.50 | forty-task mixture (4 suites) | +1.90 [-0.55, +4.80] [-0.21, +5.13] | +0.69 [-1.63, +3.06] [-1.47, +2.82] |
| stac_single − actprobe | 0.50 | LIBERO-10 (10 tasks) | -1.24 [-4.88, +2.24] [-4.17, +1.64] | -1.24 [-4.88, +2.24] [-4.17, +1.64] |
| stac_single − actprobe | 0.50 | libero_object (EXACT) | +4.51 [+0.17, +11.22] [+0.00, +13.01] | +4.51 [+0.17, +11.22] [+0.00, +13.01] |
| stac_single − actprobe | 0.50 | LIBERO-10 exact 5 (EXACT) | +1.01 [-2.08, +4.25] [-2.81, +2.51] | +1.01 [-2.08, +4.25] [-2.81, +2.51] |
| stac_single − actprobe | 0.50 | LIBERO-10 displaced 5 (DISPLACED) | -3.96 [-10.95, +2.62] [-6.62, +1.23] | -3.96 [-10.95, +2.62] [-6.62, +1.23] |
| stac_single − actprobe | 0.50 | libero_spatial (DISPLACED) | +0.66 [-3.47, +5.09] [-3.19, +4.50] | +0.66 [-3.47, +5.09] [-3.19, +4.50] |
| stac_single − actprobe | 0.50 | libero_goal (DISPLACED) | +3.70 [-2.72, +11.49] [+0.80, +11.90] | +3.70 [-2.72, +11.49] [+0.80, +11.90] |

Pooled paper metric (q .25), per suite: stac_single: 10 75.4, spatial 80.2, goal 83.0, object 76.3; actprobe: 10 83.3, spatial 85.9, goal 88.5, object 78.1; all_gbt: 10 81.0, spatial 82.5, goal 88.2, object 82.4; rim: 10 86.3, spatial 88.5, goal 88.1, object 87.6.

### DR-M5 frontier (3–12 %): gate + timer + X alarm minus gate + timer + reference alarm

| X | reference | group | (i) mean of suite-groups [tasks] / [scenes] | (ii) pooled over tasks [tasks] / [scenes] | X level (i) | at 5 % / 10 % (i) |
|---|---|---|---|---|---|---|
| twin + STAC-Single | actprobe | EXACT (15 tasks: object + L10 exact) | +0.14 [-3.27, +5.34] / [-4.36, +5.67] | -1.60 [-6.58, +5.22] / [-6.65, +4.25] | 56.6 | +0.4 / +1.7 |
| twin + STAC-Single | actprobe | DISPLACED (25 tasks: spatial + goal + L10 displaced) | -4.13 [-10.06, +0.01] / [-6.78, -0.75] | -4.59 [-8.40, +0.53] / [-6.94, -0.95] | 57.0 | -8.8 / -1.7 |
| twin + STAC-Single | actprobe | forty-task mixture (4 suites) | -1.76 [-3.11, +1.48] / [-3.52, +0.87] | -2.92 [-5.42, +1.48] / [-5.87, +1.08] | 62.8 | -5.0 / -0.1 |
| twin + STAC-Single | actprobe | LIBERO-10 (10 tasks) | -2.77 [-9.21, +2.24] / [-8.19, +1.18] | -2.77 [-9.21, +2.24] / [-8.19, +1.18] | 46.7 | -3.9 / -4.2 |
| twin + STAC-Single | actprobe | libero_object (EXACT) | +3.73 [-0.21, +10.38] / [-0.24, +8.18] | +3.73 [-0.21, +10.38] / [-0.24, +8.18] | 70.1 | +1.1 / +7.1 |
| twin + STAC-Single | actprobe | LIBERO-10 exact 5 (EXACT) | -3.44 [-9.67, +3.99] / [-11.92, +6.02] | -3.44 [-9.67, +3.99] / [-11.92, +6.02] | 43.2 | -0.2 / -3.8 |
| twin + STAC-Single | actprobe | LIBERO-10 displaced 5 (DISPLACED) | -4.38 [-25.74, +3.23] / [-12.67, +1.12] | -4.38 [-25.74, +3.23] / [-12.67, +1.12] | 36.6 | -9.3 / -1.8 |
| twin + STAC-Single | actprobe | libero_spatial (DISPLACED) | -2.25 [-5.97, +0.40] / [-4.09, +0.10] | -2.25 [-5.97, +0.40] / [-4.09, +0.10] | 72.6 | -2.7 / -1.3 |
| twin + STAC-Single | actprobe | libero_goal (DISPLACED) | -5.75 [-6.60, +1.72] / [-8.92, +0.91] | -5.75 [-6.60, +1.72] / [-8.92, +0.91] | 61.9 | -14.5 / -1.9 |
| stac_single | actprobe | EXACT (15 tasks: object + L10 exact) | -4.62 [-7.87, -0.45] / [-8.71, +0.04] | -7.00 [-13.21, -1.07] / [-10.85, -1.96] | 51.9 | -3.8 / -6.1 |
| stac_single | actprobe | DISPLACED (25 tasks: spatial + goal + L10 displaced) | -1.82 [-6.34, +0.90] / [-7.22, -0.29] | -4.56 [-8.18, +0.05] / [-8.13, -1.48] | 59.3 | -3.6 / +1.2 |
| stac_single | actprobe | forty-task mixture (4 suites) | -3.54 [-5.60, -1.70] / [-6.22, -2.10] | -5.29 [-9.00, -1.37] / [-8.33, -2.47] | 61.0 | -4.5 / -2.9 |
| stac_single | actprobe | LIBERO-10 (10 tasks) | -5.01 [-10.63, -0.64] / [-10.52, -1.83] | -5.01 [-10.63, -0.64] / [-10.52, -1.83] | 44.5 | -7.8 / -5.2 |
| stac_single | actprobe | libero_object (EXACT) | -6.06 [-9.35, -2.07] / [-9.20, -2.53] | -6.06 [-9.35, -2.07] / [-9.20, -2.53] | 60.3 | -5.3 / -5.3 |
| stac_single | actprobe | LIBERO-10 exact 5 (EXACT) | -3.17 [-9.27, +3.25] / [-10.86, +5.57] | -3.17 [-9.27, +3.25] / [-10.86, +5.57] | 43.5 | -2.3 / -7.0 |
| stac_single | actprobe | LIBERO-10 displaced 5 (DISPLACED) | -2.36 [-15.02, +4.88] / [-16.60, +1.22] | -2.36 [-15.02, +4.88] / [-16.60, +1.22] | 38.6 | -6.0 / +4.9 |
| stac_single | actprobe | libero_spatial (DISPLACED) | -0.33 [-3.75, +2.21] / [-2.33, +1.41] | -0.33 [-3.75, +2.21] / [-2.33, +1.41] | 74.6 | +0.0 / +0.0 |
| stac_single | actprobe | libero_goal (DISPLACED) | -2.77 [-7.20, +1.08] / [-10.41, +1.04] | -2.77 [-7.20, +1.08] / [-10.41, +1.04] | 64.9 | -4.7 / -1.3 |
| all_gbt | actprobe | EXACT (15 tasks: object + L10 exact) | -1.68 [-4.26, +1.35] / [-5.50, +3.21] | -3.12 [-7.03, +1.55] / [-6.65, +1.98] | 54.8 | +0.0 / -2.7 |
| all_gbt | actprobe | DISPLACED (25 tasks: spatial + goal + L10 displaced) | +1.41 [-2.46, +3.71] / [-3.10, +3.10] | -0.42 [-2.66, +3.34] / [-3.03, +2.55] | 62.6 | +0.4 / +3.8 |
| all_gbt | actprobe | forty-task mixture (4 suites) | -0.51 [-2.14, +1.37] / [-2.70, +1.12] | -1.30 [-3.93, +1.84] / [-3.79, +1.70] | 64.1 | -0.4 / -0.7 |
| all_gbt | actprobe | LIBERO-10 (10 tasks) | -0.21 [-4.03, +4.47] / [-4.31, +3.63] | -0.21 [-4.03, +4.47] / [-4.31, +3.63] | 49.3 | -1.1 / -0.4 |
| all_gbt | actprobe | libero_object (EXACT) | -2.60 [-5.45, +0.62] / [-5.61, +0.78] | -2.60 [-5.45, +0.62] / [-5.61, +0.78] | 63.7 | -1.2 / -3.5 |
| all_gbt | actprobe | LIBERO-10 exact 5 (EXACT) | -0.76 [-5.24, +4.03] / [-7.34, +8.94] | -0.76 [-5.24, +4.03] / [-7.34, +8.94] | 45.9 | +1.2 / -1.9 |
| all_gbt | actprobe | LIBERO-10 displaced 5 (DISPLACED) | +3.46 [-6.96, +9.11] / [-7.57, +7.38] | +3.46 [-6.96, +9.11] / [-7.57, +7.38] | 44.4 | +0.6 / +10.3 |
| all_gbt | actprobe | libero_spatial (DISPLACED) | +0.91 [-1.53, +3.87] / [-1.02, +2.75] | +0.91 [-1.53, +3.87] / [-1.02, +2.75] | 75.8 | +1.4 / +0.5 |
| all_gbt | actprobe | libero_goal (DISPLACED) | -0.13 [-4.04, +2.82] / [-6.54, +3.56] | -0.13 [-4.04, +2.82] / [-6.54, +3.56] | 67.5 | -0.9 / +0.6 |
| twin + STAC-Single | stac_single | EXACT (15 tasks: object + L10 exact) | +4.76 [+0.80, +9.99] / [+0.77, +9.55] | +5.39 [-0.91, +13.21] / [+0.28, +10.21] | 56.6 | +4.2 / +7.8 |
| twin + STAC-Single | stac_single | DISPLACED (25 tasks: spatial + goal + L10 displaced) | -2.31 [-8.57, +3.33] / [-3.15, +3.75] | -0.04 [-4.74, +5.42] / [-2.44, +4.31] | 57.0 | -5.2 / -2.9 |
| twin + STAC-Single | stac_single | forty-task mixture (4 suites) | +1.78 [+0.38, +5.48] / [+0.67, +4.85] | +2.37 [-0.73, +7.31] / [-0.15, +6.43] | 62.8 | -0.5 / +2.9 |
| twin + STAC-Single | stac_single | LIBERO-10 (10 tasks) | +2.24 [-3.27, +8.32] / [-2.09, +7.58] | +2.24 [-3.27, +8.32] / [-2.09, +7.58] | 46.7 | +4.0 / +1.0 |
| twin + STAC-Single | stac_single | libero_object (EXACT) | +9.79 [+3.91, +17.79] / [+5.45, +14.01] | +9.79 [+3.91, +17.79] / [+5.45, +14.01] | 70.1 | +6.4 / +12.4 |
| twin + STAC-Single | stac_single | LIBERO-10 exact 5 (EXACT) | -0.27 [-5.01, +6.96] / [-7.26, +7.96] | -0.27 [-5.01, +6.96] / [-7.26, +7.96] | 43.2 | +2.1 / +3.2 |
| twin + STAC-Single | stac_single | LIBERO-10 displaced 5 (DISPLACED) | -2.02 [-23.65, +10.34] / [-6.72, +11.61] | -2.02 [-23.65, +10.34] / [-6.72, +11.61] | 36.6 | -3.3 / -6.7 |
| twin + STAC-Single | stac_single | libero_spatial (DISPLACED) | -1.92 [-6.05, +0.55] / [-3.73, +0.68] | -1.92 [-6.05, +0.55] / [-3.73, +0.68] | 72.6 | -2.7 / -1.4 |
| twin + STAC-Single | stac_single | libero_goal (DISPLACED) | -2.98 [-3.06, +4.03] / [-4.72, +4.99] | -2.98 [-3.06, +4.03] / [-4.72, +4.99] | 61.9 | -9.7 / -0.6 |
| twin + STAC-Single | all_gbt | EXACT (15 tasks: object + L10 exact) | +1.82 [-2.14, +6.90] / [-2.51, +6.20] | +1.52 [-3.58, +8.07] / [-3.57, +5.99] | 56.6 | +0.4 / +4.4 |
| twin + STAC-Single | all_gbt | DISPLACED (25 tasks: spatial + goal + L10 displaced) | -5.54 [-11.31, -0.28] / [-6.78, -0.73] | -4.17 [-7.98, +0.52] / [-6.44, -0.49] | 57.0 | -9.2 / -5.5 |
| twin + STAC-Single | all_gbt | forty-task mixture (4 suites) | -1.25 [-2.88, +2.11] / [-2.53, +1.42] | -1.62 [-4.24, +2.29] / [-4.22, +1.86] | 62.8 | -4.5 / +0.6 |
| twin + STAC-Single | all_gbt | LIBERO-10 (10 tasks) | -2.55 [-8.16, +1.48] / [-7.36, +1.09] | -2.55 [-8.16, +1.48] / [-7.36, +1.09] | 46.7 | -2.8 / -3.8 |
| twin + STAC-Single | all_gbt | libero_object (EXACT) | +6.33 [+0.45, +14.67] / [+2.06, +11.09] | +6.33 [+0.45, +14.67] / [+2.06, +11.09] | 70.1 | +2.3 / +10.6 |
| twin + STAC-Single | all_gbt | LIBERO-10 exact 5 (EXACT) | -2.69 [-7.77, +3.07] / [-9.96, +4.64] | -2.69 [-7.77, +3.07] / [-9.96, +4.64] | 43.2 | -1.5 / -1.9 |
| twin + STAC-Single | all_gbt | LIBERO-10 displaced 5 (DISPLACED) | -7.83 [-27.97, +2.49] / [-13.15, +2.25] | -7.83 [-27.97, +2.49] / [-13.15, +2.25] | 36.6 | -9.9 / -12.1 |
| twin + STAC-Single | all_gbt | libero_spatial (DISPLACED) | -3.16 [-8.02, +0.38] / [-5.37, -0.49] | -3.16 [-8.02, +0.38] / [-5.37, -0.49] | 72.6 | -4.0 / -1.9 |
| twin + STAC-Single | all_gbt | libero_goal (DISPLACED) | -5.62 [-5.43, +1.45] / [-7.63, +1.46] | -5.62 [-5.43, +1.45] / [-7.63, +1.46] | 61.9 | -13.6 / -2.5 |
| safe_lstm | actprobe | EXACT (15 tasks: object + L10 exact) | -4.18 [-12.93, +2.23] / [-10.54, +1.69] | -0.89 [-6.76, +5.70] / [-6.21, +6.31] | 52.3 | -1.2 / -8.2 |
| safe_lstm | actprobe | DISPLACED (25 tasks: spatial + goal + L10 displaced) | -3.19 [-10.07, +1.14] / [-6.90, +0.38] | -4.29 [-7.32, +3.00] / [-6.71, +0.57] | 58.0 | -4.4 / -1.2 |
| safe_lstm | actprobe | forty-task mixture (4 suites) | -6.14 [-8.35, -1.97] / [-8.05, -2.69] | -2.73 [-5.30, +3.25] / [-5.76, +2.48] | 58.4 | -7.3 / -6.3 |
| safe_lstm | actprobe | LIBERO-10 (10 tasks) | +1.65 [-5.01, +7.56] / [-3.99, +6.49] | +1.65 [-5.01, +7.56] / [-3.99, +6.49] | 51.1 | -0.8 / -1.2 |
| safe_lstm | actprobe | libero_object (EXACT) | -11.01 [-18.49, -1.85] / [-17.73, -3.16] | -11.01 [-18.49, -1.85] / [-17.73, -3.16] | 55.3 | -10.8 / -13.5 |
| safe_lstm | actprobe | LIBERO-10 exact 5 (EXACT) | +2.66 [-14.86, +10.86] / [-9.21, +11.48] | +2.66 [-14.86, +10.86] / [-9.21, +11.48] | 49.3 | +8.4 / -3.0 |
| safe_lstm | actprobe | LIBERO-10 displaced 5 (DISPLACED) | +5.60 [-15.40, +12.67] / [-6.38, +11.91] | +5.60 [-15.40, +12.67] / [-6.38, +11.91] | 46.6 | +4.3 / +6.7 |
| safe_lstm | actprobe | libero_spatial (DISPLACED) | -2.95 [-9.79, +0.35] / [-6.02, +0.27] | -2.95 [-9.79, +0.35] / [-6.02, +0.27] | 71.9 | -5.0 / -0.9 |
| safe_lstm | actprobe | libero_goal (DISPLACED) | -12.23 [-13.07, -0.92] / [-14.99, -3.95] | -12.23 [-13.07, -0.92] / [-14.99, -3.95] | 55.4 | -12.6 / -9.5 |
| START GATE (fixed) + STAC | actprobe | EXACT (15 tasks: object + L10 exact) | -15.09 [-20.21, +8.22] / [-19.57, +6.97] | -42.27 [-50.00, -15.24] / [-48.56, -26.78] | 41.4 | -10.5 / -19.0 |
| START GATE (fixed) + STAC | actprobe | DISPLACED (25 tasks: spatial + goal + L10 displaced) | -21.90 [-29.55, -0.15] / [-27.26, -2.03] | -17.95 [-30.95, -4.15] / [-24.19, -9.17] | 39.3 | -33.6 / -10.4 |
| START GATE (fixed) + STAC | actprobe | forty-task mixture (4 suites) | -14.43 [-19.93, +2.55] / [-18.13, -0.45] | -31.19 [-39.99, -12.84] / [-36.07, -19.35] | 50.2 | -21.6 / -8.0 |
| START GATE (fixed) + STAC | actprobe | LIBERO-10 (10 tasks) | -49.48 [-53.80, -1.48] / [-54.38, -3.75] | -49.48 [-53.80, -1.48] / [-54.38, -3.75] | 0.0 | -45.7 / -56.9 |
| START GATE (fixed) + STAC | actprobe | libero_object (EXACT) | +16.50 [+7.17, +23.49] / [+9.04, +23.27] | +16.50 [+7.17, +23.49] / [+9.04, +23.27] | 82.8 | +16.8 / +15.2 |
| START GATE (fixed) + STAC | actprobe | LIBERO-10 exact 5 (EXACT) | -46.68 [-53.99, -0.92] / [-53.93, -4.37] | -46.68 [-53.99, -0.92] / [-53.93, -4.37] | 0.0 | -37.9 / -53.3 |
| START GATE (fixed) + STAC | actprobe | LIBERO-10 displaced 5 (DISPLACED) | -40.96 [-51.04, +10.41] / [-48.81, +9.21] | -40.96 [-51.04, +10.41] / [-48.81, +9.21] | 0.0 | -43.2 / -40.8 |
| START GATE (fixed) + STAC | actprobe | libero_spatial (DISPLACED) | -16.95 [-32.09, -1.74] / [-27.71, -5.68] | -16.95 [-32.09, -1.74] / [-27.71, -5.68] | 57.9 | -33.2 / +0.6 |
| START GATE (fixed) + STAC | actprobe | libero_goal (DISPLACED) | -7.79 [-28.83, +14.70] / [-19.95, +7.01] | -7.79 [-28.83, +14.70] / [-19.95, +7.01] | 59.9 | -24.3 / +9.1 |
| START GATE (optional) + STAC | actprobe | EXACT (15 tasks: object + L10 exact) | +6.66 [+0.53, +11.37] / [+1.01, +12.01] | -2.93 [-10.16, +4.90] / [-7.56, +2.98] | 63.2 | +7.2 / +4.1 |
| START GATE (optional) + STAC | actprobe | DISPLACED (25 tasks: spatial + goal + L10 displaced) | -0.46 [-4.98, +5.23] / [-5.87, +4.01] | -3.41 [-6.44, +3.18] / [-6.67, +1.11] | 60.7 | -3.6 / +5.3 |
| START GATE (optional) + STAC | actprobe | forty-task mixture (4 suites) | +3.12 [-0.19, +7.41] / [-0.51, +5.86] | -3.04 [-6.59, +1.85] / [-5.91, +0.71] | 67.7 | +1.1 / +5.2 |
| START GATE (optional) + STAC | actprobe | LIBERO-10 (10 tasks) | -5.01 [-9.85, +0.33] / [-10.31, -1.07] | -5.01 [-9.85, +0.33] / [-10.31, -1.07] | 44.5 | -7.8 / -5.2 |
| START GATE (optional) + STAC | actprobe | libero_object (EXACT) | +16.50 [+5.13, +23.51] / [+8.83, +23.22] | +16.50 [+5.13, +23.51] / [+8.83, +23.22] | 82.8 | +16.8 / +15.2 |
| START GATE (optional) + STAC | actprobe | LIBERO-10 exact 5 (EXACT) | -3.17 [-9.25, +4.45] / [-10.87, +5.73] | -3.17 [-9.25, +4.45] / [-10.87, +5.73] | 43.5 | -2.3 / -7.0 |
| START GATE (optional) + STAC | actprobe | LIBERO-10 displaced 5 (DISPLACED) | -2.36 [-13.88, +7.89] / [-14.59, +8.60] | -2.36 [-13.88, +7.89] / [-14.59, +8.60] | 38.6 | -6.0 / +4.9 |
| START GATE (optional) + STAC | actprobe | libero_spatial (DISPLACED) | +0.14 [-2.24, +4.53] / [-1.99, +3.65] | +0.14 [-2.24, +4.53] / [-1.99, +3.65] | 75.0 | +0.0 / +1.8 |
| START GATE (optional) + STAC | actprobe | libero_goal (DISPLACED) | +0.85 [-6.39, +14.63] / [-9.43, +8.59] | +0.85 [-6.39, +14.63] / [-9.43, +8.59] | 68.5 | -4.7 / +9.1 |
| START GATE (fixed) + STAC | stac_single | EXACT (15 tasks: object + L10 exact) | -10.47 [-16.43, +12.20] / [-14.40, +11.60] | -35.27 [-42.32, -8.53] / [-41.71, -20.38] | 41.4 | -6.7 / -12.9 |
| START GATE (fixed) + STAC | stac_single | DISPLACED (25 tasks: spatial + goal + L10 displaced) | -20.08 [-27.10, +3.06] / [-24.03, +2.08] | -13.40 [-28.31, -0.39] / [-19.31, -4.23] | 39.3 | -30.0 / -11.6 |
| START GATE (fixed) + STAC | stac_single | forty-task mixture (4 suites) | -10.89 [-16.61, +6.54] / [-14.32, +3.69] | -25.90 [-34.36, -7.45] / [-30.60, -14.13] | 50.2 | -17.1 / -5.1 |
| START GATE (fixed) + STAC | stac_single | LIBERO-10 (10 tasks) | -44.47 [-47.92, +6.11] / [-48.32, +2.79] | -44.47 [-47.92, +6.11] / [-48.32, +2.79] | 0.0 | -37.9 / -51.7 |
| START GATE (fixed) + STAC | stac_single | libero_object (EXACT) | +22.56 [+11.97, +28.77] / [+14.76, +29.07] | +22.56 [+11.97, +28.77] / [+14.76, +29.07] | 82.8 | +22.1 / +20.5 |
| START GATE (fixed) + STAC | stac_single | LIBERO-10 exact 5 (EXACT) | -43.51 [-51.30, +1.33] / [-49.25, -1.07] | -43.51 [-51.30, +1.33] / [-49.25, -1.07] | 0.0 | -35.6 / -46.3 |
| START GATE (fixed) + STAC | stac_single | LIBERO-10 displaced 5 (DISPLACED) | -38.61 [-49.36, +15.30] / [-43.64, +18.22] | -38.61 [-49.36, +15.30] / [-43.64, +18.22] | 0.0 | -37.2 / -45.7 |
| START GATE (fixed) + STAC | stac_single | libero_spatial (DISPLACED) | -16.62 [-31.53, -0.27] / [-27.42, -4.92] | -16.62 [-31.53, -0.27] / [-27.42, -4.92] | 57.9 | -33.2 / +0.5 |
| START GATE (fixed) + STAC | stac_single | libero_goal (DISPLACED) | -5.01 [-26.65, +16.70] / [-16.38, +10.99] | -5.01 [-26.65, +16.70] / [-16.38, +10.99] | 59.9 | -19.6 / +10.4 |
| START GATE (optional) + STAC | stac_single | EXACT (15 tasks: object + L10 exact) | +11.28 [+4.83, +14.59] / [+7.34, +14.54] | +4.07 [+0.62, +9.82] / [+0.99, +7.30] | 63.2 | +11.1 / +10.2 |
| START GATE (optional) + STAC | stac_single | DISPLACED (25 tasks: spatial + goal + L10 displaced) | +1.36 [-0.73, +7.81] / [-0.20, +7.64] | +1.15 [-0.07, +6.25] / [-0.17, +4.89] | 60.7 | +0.0 / +4.1 |
| START GATE (optional) + STAC | stac_single | forty-task mixture (4 suites) | +6.66 [+3.67, +10.52] / [+4.22, +9.23] | +2.25 [+0.84, +6.06] / [+0.92, +4.64] | 67.7 | +5.5 / +8.2 |
| START GATE (optional) + STAC | stac_single | LIBERO-10 (10 tasks) | +0.00 [-0.00, +5.75] / [-0.00, +2.87] | +0.00 [-0.00, +5.75] / [-0.00, +2.87] | 44.5 | +0.0 / +0.0 |
| START GATE (optional) + STAC | stac_single | libero_object (EXACT) | +22.56 [+9.54, +28.77] / [+14.65, +29.00] | +22.56 [+9.54, +28.77] / [+14.65, +29.00] | 82.8 | +22.1 / +20.5 |
| START GATE (optional) + STAC | stac_single | LIBERO-10 exact 5 (EXACT) | +0.00 [-0.02, +3.33] / [+0.00, +0.34] | +0.00 [-0.02, +3.33] / [+0.00, +0.34] | 43.5 | +0.0 / +0.0 |
| START GATE (optional) + STAC | stac_single | LIBERO-10 displaced 5 (DISPLACED) | +0.00 [-4.38, +12.94] / [+0.00, +16.43] | +0.00 [-4.38, +12.94] / [+0.00, +16.43] | 38.6 | +0.0 / +0.0 |
| START GATE (optional) + STAC | stac_single | libero_spatial (DISPLACED) | +0.47 [+0.00, +4.73] / [-0.16, +3.70] | +0.47 [+0.00, +4.73] / [-0.16, +3.70] | 75.0 | +0.0 / +1.8 |
| START GATE (optional) + STAC | stac_single | libero_goal (DISPLACED) | +3.62 [-1.15, +16.24] / [-1.82, +10.47] | +3.62 [-1.15, +16.24] / [-1.82, +10.47] | 68.5 | +0.0 / +10.4 |

START GATE rows (labelled; 'hard gate unusable' was round 7's note): 'do not start the attempt when the twin failed' (e3_twin_displaced._gate_ab) + gate + timer + STAC-Single alarm; 'fixed' = always on, 'optional' = on / off chosen with the other parameters on the validation part. Refusal rates on the test episodes: EXACT (15 tasks: object + L10 exact): 6.5 % of successes, 72.1 % of failures; DISPLACED (25 tasks: spatial + goal + L10 displaced): 8.4 % of successes, 60.6 % of failures; forty-task mixture (4 suites): 7.7 % of successes, 65.1 % of failures; LIBERO-10 (10 tasks): 14.5 % of successes, 67.9 % of failures.

## 3. Q62b as numbers (mechanical reading)

| part | quantity | value | registered range | inside / outside |
|---|---|---|---|---|
| (a) | two-seed ICC, EXACT libero_object | 0.618 [+0.429, +0.743] | 0.25 to 0.60 | outside |
| (a) | two-seed ICC, EXACT LIBERO-10 tasks | 0.505 [+0.438, +0.571] | 0.35 to 0.60 | inside |
| (a) | two-seed ICC, DISPLACED spatial | 0.283 [+0.155, +0.370] | 0.00 to 0.30 | inside |
| (a) | two-seed ICC, DISPLACED goal | 0.412 [+0.238, +0.545] | 0.00 to 0.30 | outside |
| (a) | two-seed ICC, DISPLACED L10_disp | 0.302 [+0.159, +0.444] | 0.00 to 0.30 | outside |
| (a) | DISPLACED LIBERO-10 below EXACT LIBERO-10 | 0.302 vs 0.505 | below | inside |
| (b) | same-task q.25, twin + STAC − STAC, EXACT (i) [tasks] | +10.14 [+4.30, +18.02] | +5 to +12, interval excluding 0 | inside |
| (b) | same-task q.25, twin + STAC − STAC, DISPLACED (i) [tasks] | +4.89 [+2.34, +8.75] | −2 to +4, interval including 0 | outside |
| (c) | frontier, twin + STAC alarm − ActProbe alarm, EXACT (i) mean of the two suite-groups [tasks] | +0.14 [-3.27, +5.34] | +2 to +10, interval excluding 0 | outside |
| (d) | frontier, same, five EXACT LIBERO-10 tasks [tasks] | -3.44 [-9.67, +3.99] | interval includes 0 | inside |

(c) (ii), pooled over the 15 EXACT tasks (not the registered reading): -1.60 [-6.58, +5.22] [tasks]. (b) (ii) pooled: EXACT +10.11 [+4.03, +17.31], DISPLACED +5.01 [+2.45, +8.38]. Forty-task mixture (no prediction): same-task +7.19 [+4.11, +11.28]; frontier vs ActProbe alarm -1.76 [-3.11, +1.48].

Summary (mechanical): (a) 3 of 6 inside; (b) 1 of 2 inside; (c) outside; (d) inside.

## 4. SIMULATION — synthetic degradation, not data: how strong must a prior be?

**SIMULATION, not data.** A: the twin's outcome flipped with probability ε per (fold, twin group), ε = (1 − (T − 50) / (A0 − 50)) / 2 with A0 the twin's pre-execution same-task AUROC on the fold's training episodes (ε = 0 where A0 ≤ T: the target is not reachable by degrading this twin, flagged). B: the episode's OWN outcome flipped with ε = (100 − T)/100 (expected pre-execution AUROC = T on every task; independent of the run's evidence given the outcome, so optimistic). Both composed with STAC-Single by the same per-fold RIM fit. 20 replicates per target. DR-A1 mapped per design: frontier vs gate + timer + ActProbe alarm with task lower end > 0, AND same-task q.25 minus ActProbe and minus SAFE-LSTM (stored seed-ensemble scores) with task lower ends > 0, AND pooled q.25 metric ≥ ActProbe's. Designs: LIBERO-10 alone (10 tasks, its suite cell) and the four-suite mean (40 tasks), both on the seen test folds.

**SIMULATION A** (twin flip) — mean (sd) over 20 replicates

| target T | design | realised pre-exec AUROC (test) | Δ STAC q.25 | Δ ActProbe q.25 | Δ SAFE-LSTM q.25 | frontier vs ActProbe alarm | mean task CI of frontier | fraction meeting DR-A1 (frontier / same-task / pooled / all) |
|---|---|---|---|---|---|---|---|---|
| 58 | L10 | 57.5 (1.9) | -0.15 (0.17) | -0.61 (0.17) | +1.21 (0.17) | -3.77 (0.06) | [-9.5, +0.8] | 0.00 / 0.00 / 0.00 / **0.00** |
| 58 | ALL40 | 58.1 (1.1) | -0.28 (0.17) | +1.13 (0.17) | +7.70 (0.17) | -3.76 (0.05) | [-4.8, -0.9] | 0.00 / 0.00 / 1.00 / **0.00** |
| 62 | L10 | 60.8 (1.6) | -0.23 (0.22) | -0.69 (0.22) | +1.13 (0.22) | -4.01 (0.24) | [-9.9, +0.8] | 0.00 / 0.00 / 0.20 / **0.00** |
| 62 | ALL40 | 61.7 (0.9) | -0.27 (0.23) | +1.14 (0.23) | +7.71 (0.23) | -3.83 (0.08) | [-5.0, -1.0] | 0.00 / 0.00 / 1.00 / **0.00** |
| 66 | L10 | 64.6 (0.8) | +1.31 (0.43) | +0.85 (0.43) | +2.67 (0.43) | -4.18 (0.32) | [-10.1, +1.4] | 0.00 / 0.00 / 1.00 / **0.00** | (A0 ≤ T in 1 (fold, group) cells: ε = 0)
| 66 | ALL40 | 66.0 (0.5) | +2.11 (0.48) | +3.51 (0.48) | +10.08 (0.48) | -3.83 (0.14) | [-4.9, -0.8] | 0.00 / 1.00 / 1.00 / **0.00** |
| 70 | L10 | 66.8 (1.1) | +3.22 (0.95) | +2.77 (0.95) | +4.59 (0.95) | -4.19 (0.25) | [-10.0, +1.5] | 0.00 / 0.15 / 1.00 / **0.00** | (A0 ≤ T in 5 (fold, group) cells: ε = 0)
| 70 | ALL40 | 67.9 (0.6) | +4.15 (0.47) | +5.55 (0.47) | +12.12 (0.47) | -3.64 (0.12) | [-4.7, -0.5] | 0.00 / 1.00 / 1.00 / **0.00** |

**SIMULATION B** (own-outcome flip) — mean (sd) over 20 replicates

| target T | design | realised pre-exec AUROC (test) | Δ STAC q.25 | Δ ActProbe q.25 | Δ SAFE-LSTM q.25 | frontier vs ActProbe alarm | mean task CI of frontier | fraction meeting DR-A1 (frontier / same-task / pooled / all) |
|---|---|---|---|---|---|---|---|---|
| 58 | L10 | 58.0 (1.9) | -0.16 (0.13) | -0.62 (0.13) | +1.20 (0.13) | -3.75 (0.11) | [-9.5, +0.9] | 0.00 / 0.00 / 0.00 / **0.00** |
| 58 | ALL40 | 58.2 (1.2) | -0.34 (0.10) | +1.07 (0.10) | +7.64 (0.10) | -3.74 (0.06) | [-4.8, -0.9] | 0.00 / 0.00 / 1.00 / **0.00** |
| 62 | L10 | 61.9 (1.8) | -0.15 (0.11) | -0.61 (0.11) | +1.21 (0.11) | -3.76 (0.21) | [-9.6, +0.9] | 0.00 / 0.00 / 0.10 / **0.00** |
| 62 | ALL40 | 62.2 (1.1) | -0.43 (0.19) | +0.98 (0.19) | +7.55 (0.19) | -3.82 (0.09) | [-4.9, -1.0] | 0.00 / 0.00 / 1.00 / **0.00** |
| 66 | L10 | 66.2 (1.9) | +0.34 (0.37) | -0.11 (0.37) | +1.70 (0.37) | -3.90 (0.28) | [-10.0, +1.2] | 0.00 / 0.00 / 1.00 / **0.00** |
| 66 | ALL40 | 66.3 (0.9) | +0.70 (0.57) | +2.10 (0.57) | +8.67 (0.57) | -3.89 (0.13) | [-5.1, -0.9] | 0.00 / 0.65 / 1.00 / **0.00** |
| 70 | L10 | 70.2 (1.6) | +2.30 (1.12) | +1.84 (1.12) | +3.66 (1.12) | -3.66 (0.53) | [-10.0, +1.8] | 0.00 / 0.00 / 1.00 / **0.00** |
| 70 | ALL40 | 70.0 (1.1) | +3.08 (0.99) | +4.48 (0.99) | +11.05 (0.99) | -3.67 (0.31) | [-4.9, -0.7] | 0.00 / 1.00 / 1.00 / **0.00** |

Undegraded twin, training-episode pre-execution AUROC A0 per (fold, group): seen_0|DISPLACED 68.0, seen_0|EXACT 77.8, seen_1|DISPLACED 67.7, seen_1|EXACT 77.6, seen_2|DISPLACED 67.4, seen_2|EXACT 77.8, seen_3|DISPLACED 67.0, seen_3|EXACT 76.8, seen_4|DISPLACED 65.2, seen_4|EXACT 76.4.

## 5. Variance components and predicted task-level 95 % half-widths

From the bootstrap variances of the group's pooled-over-tasks difference (twin + STAC-Single − ActProbe) at S0 = 50 test scenes × 2 seeds per task: V_task (tasks resampled), V_scene (scenes within task), V_seed (the two seeds resampled within each scene). σ²_task = T0 (V_task − V_scene), v_scene = T0 (V_scene − V_seed), v_seed = T0 V_seed; predicted variance of a T-task design with S test scenes × 2 seeds = (σ²_task + (v_scene + v_seed) S0 / S) / T, half-width = 1.96 √. The prediction assumes the design's tasks are drawn from the same population of tasks and the prior has the same strength.

| quantity | estimated from | T0 | σ²_task | v_scene | v_seed | observed half-width | 10 × 100 (campaign 9) | 40 × 25 | 40 × 50 | 10 × 50 |
|---|---|---|---|---|---|---|---|---|---|---|
| same-task q.25 | EXACT (15 tasks: object + L10 exact) | 15 | 6.03 | 73.60 | 11.84 | 4.84 | 4.33 | 4.12 | 2.96 | 5.93 |
| frontier 3–12 % | EXACT (15 tasks: object + L10 exact) | 15 | 13.79 | 65.82 | 59.30 | 5.96 | 5.42 | 5.04 | 3.65 | 7.31 |
| same-task q.25 | DISPLACED (25 tasks: spatial + goal + L10 displaced) | 25 | 0.00 | 76.03 | 21.17 | 3.57 | 4.32 | 4.32 | 3.06 | 6.11 |
| frontier 3–12 % | DISPLACED (25 tasks: spatial + goal + L10 displaced) | 25 | 63.26 | 35.04 | 24.42 | 4.34 | 5.98 | 4.18 | 3.43 | 6.87 |
| same-task q.25 | forty-task mixture (4 suites) | 40 | 1.11 | 76.11 | 17.38 | 3.01 | 4.29 | 4.25 | 3.01 | 6.03 |
| frontier 3–12 % | forty-task mixture (4 suites) | 40 | 0.00 | 67.12 | 63.11 | 3.45 | 5.00 | 5.00 | 3.54 | 7.07 |
| same-task q.25 | LIBERO-10 (10 tasks) | 10 | 17.04 | 50.48 | 9.65 | 5.44 | 4.25 | 3.63 | 2.72 | 5.44 |
| frontier 3–12 % | LIBERO-10 (10 tasks) | 10 | 26.01 | 35.01 | 23.91 | 5.71 | 4.62 | 3.72 | 2.86 | 5.71 |

Extrapolation from fifteen tasks of two suites to forty: σ²_task estimated from 15 tasks has roughly ±37 % relative standard error (χ² with 14 df), it carries no between-suite heterogeneity beyond the two suites present, and the EXACT prior's strength does not hold where the scene's fixtures move; the forty-task row of the table uses the mixture as it is (exact and displaced twins).

## 6. Cost of the designs (GPU 1) and what a forty-task campaign requires

Campaign 10's measured rate (read-only from `data/smolvla_nominal/campaign10/episodes.jsonl`; 20261121-135434 start workers=7 (GPU 1) module=aprollout.c10_branch (scripts/c10_launch.sh)): 453 finished episodes in 1.81 h = 251 episodes/h, 97483 env steps/h (mean 389 steps per episode). campaign-10 episodes re-run their base rollout from step 0 to the branch call (replayed prefix) and continue with a new noise stream; campaign-9 episodes have no replay; the costs below use the env-step rate with campaign-1 mean steps per episode of each suite (10 331, spatial 130, goal 134, object 147).

| design | episodes | env steps | GPU-1 hours (env-step rate) | hours at campaign 10's episode rate |
|---|---|---|---|---|
| prepared campaign 9: LIBERO-10, 500 train × 1 + 100 test × 2 per task | 7,000 | 2,320,031 | 23.8 | 27.9 |
| forty tasks: 100 train × 1 + 25 test × 2 per task | 6,000 | 1,113,440 | 11.4 | 23.9 |
| forty tasks: 100 train × 1 + 50 test × 2 per task | 8,000 | 1,484,586 | 15.2 | 31.9 |
| forty tasks: 150 train × 1 + 25 test × 2 per task | 8,000 | 1,484,586 | 15.2 | 31.9 |
| forty tasks: 150 train × 1 + 50 test × 2 per task | 10,000 | 1,855,732 | 19.0 | 39.9 |
| forty tasks: 200 train × 1 + 25 test × 2 per task | 10,000 | 1,855,732 | 19.0 | 39.9 |
| forty tasks: 200 train × 1 + 50 test × 2 per task | 12,000 | 2,226,879 | 22.8 | 47.8 |

What the benchmark's initial scenes vary (per suite: maximum over the suite's tasks; objects from the 50 benchmark init states, fixtures from the campaign-1 rollouts' recorded scene arrays, noise seed 0, over the 50 inits):

| suite | object xy sd over the 50 inits, mm (max over objects; min–max over tasks) | fixture position sd over inits, mm | seed-0 vs seed-1 fixture displacement, mm (max) | sampler dry check (5 scenes, first task): ran / object xy sd mm / fixture sd mm |
|---|---|---|---|---|
| libero_10 | 20.1–22.2 | 5.8–6.2 | 19.7 | True / 23.7 / – |
| libero_spatial | 12.6–27.9 | 5.8–6.6 | 19.7 | True / 14.2 / 5.5 |
| libero_goal | 14.9–17.2 | 5.7–6.3 | 19.7 | True / 13.9 / 7.4 |
| libero_object | 11.1–12.8 | no fixtures | 0.0 | True / 10.6 / – |

What would have to change for a forty-task campaign 9 (read from the code, nothing changed): `scripts/c9_sample_scenes.py` `_specs()` returns `nominal_specs("libero_10")` (hard-coded suite) — the scene definition (`src/aprollout/c9_scene.py`: one seeded hard reset with default robot noise, fixture poses recorded, fresh env for tasks with property samplers) is suite-independent and ran on the first task of every suite in the dry check above; `src/aprollout/c9_rollout.py` has `BENCH = "libero_10"` (plan, paths, max steps) and the plan sizes come from `c9_scene.SPLITS` (train 500 / test 100 / reserve 500 per task); the distribution check (`scripts/c9_compare_dist.py`) and its acceptance tables exist for LIBERO-10 only (c9_prepare.md notes that libero_spatial's `.pruned_init` skips some `.init` rows: a filter the sampler does not reproduce, to be checked per suite); `scripts/c9_launch.sh` / LOCK / plan files and the registered rule DR-A1 (LIBERO-10, 100 test scenes per task) would be amended before any rollout.

