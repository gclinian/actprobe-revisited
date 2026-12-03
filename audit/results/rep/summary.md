# Replicate rollouts on LIBERO-10 (exact replicates of one scene), A1-A6

Built 2026-11-20 23:24 by `bash scripts/rep_pipeline.sh` (scripts/rep_dataset.py, rep_labels.py, rep_analysis.py; 2000 bootstrap resamples). Complete data: all six noise seeds of every (task, initial state) cell.

## Data status

- Episodes used: 3000 LIBERO-10 episodes (campaign 1 seed 0: 500, campaign 1 seed 1: 500, campaign 2 seed 2: 500, campaign 2 seed 3: 500, campaign 2 seed 4: 500, campaign 2 seed 5: 500); campaign 2 = 2000 of the planned 2,000.
- Seeds complete (500 episodes): [0, 1, 2, 3, 4, 5]; incomplete: [].
- Exact replicates per initial state (n = finished episodes in E): all 500 inits {5: 250, 6: 250}; LIVING_ROOM (exact seed 1) {6: 250}; fixture-shifted tasks {5: 250}.
- Exact-replicate episodes: 2750 (902 failures); seed-1 fixture-shifted episodes: 250.
- Campaign-2 failure rate so far: 644/2000 = 32.2 %; campaign-1 seed 0 on the same (task, init): 584/2000.

Checks passed: features of all 1000 campaign-1 LIBERO-10 episodes equal results/own/audit/dataset/audit_calls.npz bit for bit (tce, samp_var, stac_energy, stac_multi, acm, instr_gap) and types_v2/features.npz within 0.001 relative; 2000 campaign-2 episodes have the init-state md5, first-step object positions and fixture positions of campaign-1 seed 0 (0 mismatches); re-labelling 80 campaign-1 episodes (40 failures; types articulation_fail, carry_no_place, grasp_fail, lost_object, misplace, other, slow, success, undone, wrong_object) with the unchanged v3 rules reproduces labels_v3.jsonl exactly; campaign-2 labels use the frozen campaign-1 deadlines (task_stats_v3.json); campaign-2 replay: 64 steps with predicate != logged success flag, 0 predicate errors.


### Thin or not yet computable with the current data

- Largest exact-replicate set: n = 6 (LIVING_ROOM max 6, fixture-shifted tasks max 5); full design = 6 (LIVING_ROOM) / 5 (others). A2 rows exist for m <= 5.
- A5: initial states with k >= 4 failures: 129.
- Fixture-shifted tasks: 250 initial states with >= 2 exact replicates, 272 failures among them; their per-task ICC / beta-binomial fits / A3 tertiles rest on few failures (per-task rho at the optimiser bound = 0 or ~1 is a small-sample artefact).
- Campaign 2 runs seed by seed in units of 10 initial states per task, so the covered initial states are the first ones of every task (not a random subset).

## A1. Outcome repeatability among exact replicates (SmolVLA)

Initial states with >= 2 finished exact replicates only; task rate = failure rate over those episodes. Pairwise ICC = sum over all within-init pairs of c_j c_k / sum over pairs of (c_j^2 + c_k^2)/2, c = y - task rate (= ownaudit_repeat.py / lead_check_twins.py for 2 replicates; inits with more replicates carry more pairs). ANOVA ICC = one-way random effects (MSB - MSW) / (MSB + (n0 - 1) MSW) per task; pooled = sums of squares and df pooled over tasks with task means removed (tasks with rate 0 or 1 left out). CI: 95 % bootstrap over initial states within task [init]; pooled also over tasks [task].

| task | fixtures | inits (n>=2) | episodes | failures | fail % | pairwise ICC | [init] | [task] | ANOVA ICC | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | shifted | 50 | 250 | 20 | 8.0 | 0.592 | [0.118, 0.850] |  | 0.598 | [0.123, 0.853] |  |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | shifted | 50 | 250 | 8 | 3.2 | 0.354 | [-0.029, 0.654] |  | 0.361 | [-0.025, 0.659] |  |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | shifted | 50 | 250 | 85 | 34.0 | 0.572 | [0.419, 0.714] |  | 0.578 | [0.425, 0.719] |  |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | shifted | 50 | 250 | 135 | 54.0 | 0.428 | [0.274, 0.565] |  | 0.435 | [0.280, 0.570] |  |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | exact | 50 | 300 | 105 | 35.0 | 0.511 | [0.345, 0.656] |  | 0.516 | [0.351, 0.661] |  |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | exact | 50 | 300 | 186 | 62.0 | 0.604 | [0.455, 0.730] |  | 0.609 | [0.461, 0.734] |  |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | exact | 50 | 300 | 43 | 14.3 | 0.528 | [0.289, 0.723] |  | 0.533 | [0.295, 0.728] |  |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | exact | 50 | 300 | 133 | 44.3 | 0.338 | [0.204, 0.468] |  | 0.344 | [0.210, 0.474] |  |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | exact | 50 | 300 | 163 | 54.3 | 0.374 | [0.229, 0.511] |  | 0.380 | [0.235, 0.516] |  |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | shifted | 50 | 250 | 24 | 9.6 | 0.654 | [0.351, 0.873] |  | 0.659 | [0.357, 0.875] |  |
| **pooled within task** | - | 500 | 2750 | 902 | 32.8 | 0.479 | [0.414, 0.529] | [0.413, 0.556] | 0.485 | [0.421, 0.536] | [0.416, 0.558] |


By task group (exact = 5 LIVING_ROOM tasks, replicates incl. seed 1; shifted = 4 KITCHEN + STUDY_SCENE1, replicates = seeds 0, 2-5 only):

| group | inits | episodes | pairwise ICC | [init] | ANOVA ICC | [init] |
|---|---|---|---|---|---|---|
| exact | 250 | 1500 | 0.462 | [0.387, 0.525] | 0.468 | [0.393, 0.531] |
| shifted | 250 | 1250 | 0.521 | [0.416, 0.604] | 0.527 | [0.423, 0.610] |


### k = failures among the available exact replicates of an initial state

Observed number of initial states with k = 0 / 1 / ... / n failures, against the expectation (summed over the same initial states) under (i) independence = Binomial(n, task rate), (ii) beta-binomial fitted per task (MLE of mean and ICC rho), (iii) beta-binomial with one common rho and a mean per task (joint MLE). Tasks without any failure or without any success among these episodes are degenerate: their expectation is the binomial one under every model.

| scope | n replicates | inits | observed k=0/1/.. | binomial | beta-binomial per task | beta-binomial common rho |
|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 5 | 50 | 42 / 3 / 2 / 1 / 0 / 2 | 33.0 / 14.3 / 2.5 / 0.2 / 0.0 / 0.0 | 42.0 / 2.6 / 1.5 / 1.2 / 1.1 / 1.5 | 41.9 / 3.3 / 1.8 / 1.3 / 1.0 / 0.8 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 5 | 50 | 45 / 4 / 0 / 0 / 1 / 0 | 42.5 / 7.0 / 0.5 / 0.0 / 0.0 / 0.0 | 45.1 / 2.9 / 1.2 / 0.6 / 0.3 / 0.1 | 45.1 / 2.1 / 1.1 / 0.7 / 0.6 / 0.4 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 5 | 50 | 24 / 4 / 4 / 6 / 5 / 7 | 6.3 / 16.1 / 16.6 / 8.6 / 2.2 / 0.2 | 23.5 / 6.2 / 4.4 / 4.0 / 4.3 / 7.6 | 21.7 / 7.7 / 5.5 / 4.8 / 4.6 / 5.6 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 5 | 50 | 9 / 8 / 4 / 9 / 8 / 12 | 1.0 / 6.0 / 14.2 / 16.7 / 9.8 / 2.3 | 9.0 / 7.1 / 6.7 / 7.0 / 8.0 / 12.2 | 10.5 / 6.6 / 5.9 / 6.1 / 7.3 / 13.7 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 6 | 50 | 19 / 6 / 6 / 7 / 2 / 2 / 8 | 3.8 / 12.2 / 16.4 / 11.8 / 4.8 / 1.0 / 0.1 | 19.2 / 6.6 / 4.8 / 4.1 / 4.0 / 4.4 / 6.9 | 18.4 / 7.2 / 5.3 / 4.5 / 4.3 / 4.5 / 5.9 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 6 | 50 | 9 / 5 / 2 / 5 / 3 / 6 / 20 | 0.2 / 1.5 / 6.0 / 13.1 / 16.0 / 10.4 / 2.8 | 9.1 / 4.3 / 3.5 / 3.5 / 4.0 / 5.6 / 20.0 | 6.3 / 4.7 / 4.4 / 4.6 / 5.3 / 7.2 / 17.5 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 6 | 50 | 36 / 3 / 3 / 3 / 2 / 1 / 2 | 19.8 / 19.8 / 8.3 / 1.9 / 0.2 / 0.0 / 0.0 | 35.9 / 4.3 / 2.6 / 2.0 / 1.7 / 1.6 / 2.0 | 35.5 / 5.0 / 2.9 / 2.1 / 1.7 / 1.5 / 1.4 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 6 | 50 | 11 / 5 / 9 / 6 / 8 / 6 / 5 | 1.5 / 7.1 / 14.2 / 15.0 / 9.0 / 2.9 / 0.4 | 9.9 / 8.1 / 7.3 / 6.8 / 6.4 / 6.0 / 5.5 | 13.5 / 6.8 / 5.4 / 5.0 / 5.0 / 5.6 / 8.8 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 6 | 50 | 7 / 6 / 6 / 5 / 10 / 6 / 10 | 0.5 / 3.2 / 9.6 / 15.3 / 13.6 / 6.5 / 1.3 | 6.7 / 6.3 / 6.3 / 6.4 / 6.8 / 7.6 / 9.9 | 9.5 / 5.8 / 5.1 / 5.0 / 5.4 / 6.6 / 12.6 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 5 | 50 | 42 / 2 / 1 / 2 / 1 / 2 | 30.2 / 16.0 / 3.4 / 0.4 / 0.0 / 0.0 | 42.0 / 2.3 / 1.4 / 1.1 / 1.2 / 2.1 | 41.6 / 3.4 / 1.8 / 1.3 / 1.0 / 0.9 |
| **pooled** | 5 | 250 | 162 / 21 / 11 / 18 / 15 / 23 | 112.9 / 59.6 / 37.2 / 25.8 / 12.0 / 2.5 | 161.6 / 21.0 / 15.2 / 13.9 / 14.9 / 23.4 | 160.8 / 23.0 / 16.2 / 14.1 / 14.5 / 21.4 |
| **pooled** | 6 | 250 | 82 / 25 / 26 / 26 / 25 / 21 / 45 | 25.6 / 43.8 / 54.5 / 57.0 / 43.6 / 20.8 / 4.6 | 80.8 / 29.6 / 24.5 / 22.8 / 22.9 / 25.2 / 44.2 | 83.2 / 29.4 / 23.1 / 21.2 / 21.7 / 25.3 / 46.1 |


Beta-binomial fits: common rho = 0.488 (10 non-degenerate tasks). Log-likelihood over the 500 initial states with n >= 2 (non-degenerate tasks; degenerate tasks contribute 0 to all): binomial -1023.3 (10 parameters), beta-binomial per task -675.9 (20), common rho -683.9 (11); AIC binomial 2066.7, per task 1391.7, common 1389.8.

| task | task rate | BB mu (per task) | BB rho (per task) | BB mu (common rho) |
|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 0.080 | 0.085 | 0.599 | 0.075 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 0.032 | 0.033 | 0.288 | 0.043 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 0.340 | 0.329 | 0.582 | 0.320 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 0.540 | 0.538 | 0.425 | 0.536 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 0.350 | 0.359 | 0.529 | 0.354 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 0.620 | 0.620 | 0.601 | 0.632 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 0.143 | 0.140 | 0.550 | 0.132 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 0.443 | 0.439 | 0.346 | 0.443 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 0.543 | 0.542 | 0.377 | 0.537 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 0.096 | 0.094 | 0.661 | 0.077 |


## A2. Replicate reference as a pre-execution predictor (SmolVLA)

Score of an episode of E = failure fraction of m OTHER exact replicates of its initial state. For m below the number of available others the AUROC is the exact average over all m-subsets (subset drawn independently per episode; computed from the hypergeometric distribution of the score, no sampling). Only episodes whose initial state has >= m + 1 finished exact replicates enter the m row. Same-task AUROC (failure vs success of the same task, any initial state, ties 0.5), pair-weighted over tasks; 95 % bootstrap over initial states within task [init] and over tasks [task]. Identity for 2 replicates: AUROC(m = 1) = 0.5 + ICC/2.

| score | episodes | inits | tasks with pairs | same-task pairs | AUROC % | [init] | [task] |
|---|---|---|---|---|---|---|---|
| E, m = 1 | 2750 | 500 | 10 | 138782 | 74.0 | [70.8, 76.5] | [69.4, 78.7] |
| E, m = 2 | 2750 | 500 | 10 | 138782 | 80.2 | [76.7, 82.5] | [75.3, 85.1] |
| E, m = 3 | 2750 | 500 | 10 | 138782 | 83.1 | [79.6, 85.3] | [78.1, 87.9] |
| E, m = 4 | 2750 | 500 | 10 | 138782 | 84.6 | [81.1, 86.7] | [79.8, 89.4] |
| E, m = 5 | 1500 | 250 | 5 | 97272 | 84.8 | [80.5, 87.3] | [79.4, 90.8] |


Check: 0.5 + pooled pairwise ICC / 2 = 74.0 % (equals the m = 1 row only for a balanced design with 2 replicates per initial state).


**Fixture-shifted scene (4 KITCHEN tasks + STUDY_SCENE1):** seed-1 episode scored by the failure fraction of m exact replicates of its initial state (seed 1 is not in E there), next to the E episodes of the same tasks scored by m OTHER exact replicates.


| episodes scored | m | episodes | inits | same-task pairs | AUROC % | [init] | [task] |
|---|---|---|---|---|---|---|---|
| seed-1 (shifted scene) episodes | 1 | 250 | 250 | 1602 | 65.0 | [58.4, 71.3] | [54.3, 73.6] |
| E episodes, same tasks | 1 | 1250 | 250 | 41510 | 76.1 | [70.8, 80.2] | [71.2, 81.5] |
| seed-1 (shifted scene) episodes | 2 | 250 | 250 | 1602 | 68.7 | [60.8, 76.0] | [54.9, 79.3] |
| E episodes, same tasks | 2 | 1250 | 250 | 41510 | 82.4 | [77.1, 86.2] | [77.3, 88.4] |
| seed-1 (shifted scene) episodes | 3 | 250 | 250 | 1602 | 70.6 | [62.0, 78.4] | [55.2, 82.3] |
| E episodes, same tasks | 3 | 1250 | 250 | 41510 | 85.2 | [80.1, 88.6] | [79.5, 91.4] |
| seed-1 (shifted scene) episodes | 4 | 250 | 250 | 1602 | 71.8 | [63.0, 79.9] | [55.4, 84.0] |
| E episodes, same tasks | 4 | 1250 | 250 | 41510 | 86.6 | [81.3, 89.8] | [80.4, 92.5] |
| seed-1 (shifted scene) episodes | 5 | 250 | 250 | 1602 | 73.0 | [63.6, 81.5] | [55.5, 85.4] |


**Oracle ceiling** = same-task AUROC of the TRUE per-init failure probability p_i if p_i ~ Beta (fitted beta-binomial of A1), pair-weighted over tasks with the observed failure x success counts (as lead_level1_ceiling.py; no CI):

- per-task beta-binomial: 90.6 % (weight 138782 pairs; per task: KITCHEN_SCENE3_turn_on 97.9, KITCHEN_SCENE4_put_the 95.8, KITCHEN_SCENE6_put_the 94.0, KITCHEN_SCENE8_put_bot 87.6, LIVING_ROOM_SCENE1_put 92.1, LIVING_ROOM_SCENE2_put 94.2, LIVING_ROOM_SCENE2_put 95.9, LIVING_ROOM_SCENE5_put 84.1, LIVING_ROOM_SCENE6_put 85.5, STUDY_SCENE1_pick_up_t 98.4)
- common-rho beta-binomial: 91.3 % (weight 138782 pairs; per task: KITCHEN_SCENE3_turn_on 96.6, KITCHEN_SCENE4_put_the 97.9, KITCHEN_SCENE6_put_the 91.1, KITCHEN_SCENE8_put_bot 90.1, LIVING_ROOM_SCENE1_put 90.7, LIVING_ROOM_SCENE2_put 90.6, LIVING_ROOM_SCENE2_put 94.7, LIVING_ROOM_SCENE5_put 90.2, LIVING_ROOM_SCENE6_put 90.1, STUDY_SCENE1_pick_up_t 96.5)
- moments (task rate, pooled pairwise ICC): 91.0 % (weight 138782 pairs; per task: KITCHEN_SCENE3_turn_on 96.3, KITCHEN_SCENE4_put_the 98.4, KITCHEN_SCENE6_put_the 90.5, KITCHEN_SCENE8_put_bot 89.8, LIVING_ROOM_SCENE1_put 90.4, LIVING_ROOM_SCENE2_put 90.2, LIVING_ROOM_SCENE2_put 94.2, LIVING_ROOM_SCENE5_put 89.8, LIVING_ROOM_SCENE6_put 89.8, STUDY_SCENE1_pick_up_t 95.7)

(numerical integration vs Monte Carlo, 200,000 draws, largest difference over all tasks and models: 0.9055 vs 0.9043)


Per task (AUROC % [init bootstrap] (failures / successes)):

| task | m = 1 | m = 2 | m = 3 | m = 4 | m = 5 |
|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 79.6 [55.9, 92.5] (20F/230S) | 84.6 [61.7, 94.6] (20F/230S) | 88.0 [66.8, 96.8] (20F/230S) | 90.3 [70.0, 98.6] (20F/230S) | - |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 67.7 [48.6, 82.7] (8F/242S) | 73.5 [47.1, 93.6] (8F/242S) | 73.5 [45.7, 93.7] (8F/242S) | 73.0 [44.2, 93.6] (8F/242S) | - |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 78.6 [71.0, 85.7] (85F/165S) | 85.5 [78.2, 91.3] (85F/165S) | 88.4 [81.3, 93.6] (85F/165S) | 89.8 [82.9, 94.6] (85F/165S) | - |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 71.4 [63.7, 78.2] (135F/115S) | 77.5 [68.6, 84.4] (135F/115S) | 80.3 [71.1, 86.8] (135F/115S) | 81.8 [72.8, 88.0] (135F/115S) | - |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 75.5 [67.2, 82.8] (105F/195S) | 81.5 [72.9, 88.2] (105F/195S) | 84.5 [75.6, 90.6] (105F/195S) | 86.2 [77.2, 91.9] (105F/195S) | 87.0 [77.9, 92.6] (105F/195S) |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 80.2 [72.7, 86.5] (186F/114S) | 86.2 [79.3, 91.5] (186F/114S) | 88.7 [82.2, 93.2] (186F/114S) | 90.1 [83.6, 94.2] (186F/114S) | 90.8 [84.4, 94.7] (186F/114S) |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 76.4 [64.4, 86.2] (43F/257S) | 84.1 [73.2, 92.2] (43F/257S) | 88.1 [78.1, 94.7] (43F/257S) | 90.3 [81.2, 95.8] (43F/257S) | 91.6 [83.0, 96.7] (43F/257S) |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 66.9 [60.2, 73.4] (133F/167S) | 72.7 [64.5, 79.7] (133F/167S) | 75.5 [66.7, 82.5] (133F/167S) | 77.2 [68.1, 84.1] (133F/167S) | 78.3 [69.0, 85.1] (133F/167S) |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 68.7 [61.4, 75.5] (163F/137S) | 74.5 [65.9, 81.8] (163F/137S) | 77.4 [68.2, 84.4] (163F/137S) | 79.0 [69.4, 85.9] (163F/137S) | 80.1 [70.1, 86.7] (163F/137S) |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 82.7 [67.5, 93.7] (24F/226S) | 89.9 [76.1, 97.1] (24F/226S) | 92.9 [80.4, 99.0] (24F/226S) | 94.1 [81.9, 99.2] (24F/226S) | - |


## A3. Fixture shift within task: seed 1 vs the exact replicates

Per initial state: D1 = share of exact replicates whose outcome differs from the seed-1 episode, DE = share of pairs of exact replicates with different outcomes (needs >= 2 exact replicates); paired difference d = D1 - DE, mean over initial states (each init weight 1); 95 % bootstrap over initial states within task [init] and over tasks [task]. If seed 1 were one more exact replicate, E[D1] = E[DE] = E[2 p_i (1 - p_i)]. Fixture-shifted tasks: reference = E (seeds 0, 2-5). Control = LIVING_ROOM tasks, where seed 1 IS an exact replicate: reference = E without seed 1.

| group | subset | inits | tasks | D1 seed 1 vs replicates % | DE among replicates % | d = D1 - DE (points) | [init] | [task] |
|---|---|---|---|---|---|---|---|---|
| shifted | all | 250 | 5 | 18.7 | 12.7 | +6.0 | [2.9, 9.5] | [2.7, 9.2] |
| shifted | fixture shift tertile 1 (1.2-8.1 mm) | 84 | 5 | 18.3 | 11.0 | +7.4 | [1.8, 13.6] | [1.8, 13.6] |
| shifted | fixture shift tertile 2 (8.2-12.9 mm) | 83 | 5 | 22.4 | 13.7 | +8.7 | [2.7, 15.4] | [0.3, 20.4] |
| shifted | fixture shift tertile 3 (12.9-19.7 mm) | 83 | 5 | 15.4 | 13.5 | +1.9 | [-2.6, 7.6] | [-5.5, 10.8] |
| shifted | KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 1 | 14.0 | 6.0 | +8.0 | [0.0, 16.8] | - |
| shifted | KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 1 | 5.2 | 4.0 | +1.2 | [-2.4, 6.4] | - |
| shifted | KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 1 | 28.4 | 19.2 | +9.2 | [1.2, 18.4] | - |
| shifted | KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 1 | 38.0 | 28.4 | +9.6 | [0.8, 20.0] | - |
| shifted | STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 1 | 8.0 | 6.0 | +2.0 | [-2.0, 6.8] | - |
| control (exact) | all | 250 | 5 | 23.2 | 23.3 | -0.1 | [-2.7, 3.0] | [-2.8, 2.8] |
| control (exact) | LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 1 | 25.2 | 20.8 | +4.4 | [-2.4, 12.8] | - |
| control (exact) | LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 1 | 18.4 | 18.8 | -0.4 | [-6.0, 6.8] | - |
| control (exact) | LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 1 | 12.4 | 11.2 | +1.2 | [-2.8, 6.4] | - |
| control (exact) | LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 1 | 32.4 | 32.8 | -0.4 | [-7.6, 7.2] | - |
| control (exact) | LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 1 | 27.6 | 32.8 | -5.2 | [-10.0, 0.0] | - |


Reference replicates per init: {5: 500} (inits x group: {'shifted': 250, 'control (exact)': 250}).


## A4. Matched pairs inside one initial state (SmolVLA)

Pairs = every (failed, successful) pair of replicates of one initial state (1190 pairs in 188 initial states, 10 tasks). Share of pairs in which the failing rollout's running-max score up to the cutoff is higher (ties 0.5), successful rollout still running at the cutoff (length >= cutoff calls). SmolVLA re-plans every 10 env steps (step limit 500 steps = 50 calls). Cutoff q = ceil(q x 500 / 10) calls; 'S steps' = ceil(S / 10) calls (50 / 100 / 200 steps = K = 5 / 10 / 20 SmolVLA calls = 10 / 20 / 40 pi0 calls); the score covers the first calls x replan env steps (column 'steps'). Pair-weighted; 95 % bootstrap over initial states within task [init] and over tasks [task].
 In the LIVING_ROOM tasks E contains seeds 0 and 1, so the E pairs include the campaign-1 seed-0 / seed-1 pairs; 'E-new' = only the E pairs with at least one campaign-2 member. Campaign 1 = the 500 seed-0 / seed-1 pairs of LIBERO-10 (incl. the fixture-shifted ones, as in ownaudit_twins.py T1_atrisk) computed with the same code; reproduces results/own/twins.csv T1_atrisk for 30 detector x window cells (max |diff| 0.0e+00, same pair counts).



**stac_single**

| cutoff | calls | steps | share fail higher | [init] | [task] | pairs / inits / tasks | E-new: share [init] pairs/inits | c1 s0/s1: share | [init] | c1: pairs / inits / tasks |
|---|---|---|---|---|---|---|---|---|---|---|
| q=0.05 | 3 | 30 | 0.484 | [0.443, 0.526] | [0.438, 0.529] | 1190 / 188 / 10 | 0.484 [0.441, 0.525] 1135/188 | 0.460 | [0.362, 0.561] | 100 / 100 / 10 |
| q=0.10 | 5 | 50 | 0.509 | [0.470, 0.549] | [0.489, 0.541] | 1190 / 188 / 10 | 0.509 [0.469, 0.549] 1135/188 | 0.510 | [0.415, 0.606] | 100 / 100 / 10 |
| q=0.15 | 8 | 80 | 0.546 | [0.502, 0.589] | [0.498, 0.602] | 1190 / 188 / 10 | 0.543 [0.498, 0.586] 1135/188 | 0.560 | [0.459, 0.659] | 100 / 100 / 10 |
| q=0.25 | 13 | 130 | 0.607 | [0.561, 0.650] | [0.541, 0.686] | 1190 / 188 / 10 | 0.605 [0.561, 0.648] 1135/188 | 0.590 | [0.490, 0.684] | 100 / 100 / 10 |
| q=0.35 | 18 | 180 | 0.661 | [0.618, 0.703] | [0.587, 0.748] | 1178 / 187 / 10 | 0.662 [0.618, 0.703] 1123/187 | 0.667 | [0.577, 0.756] | 99 / 99 / 10 |
| q=0.50 | 25 | 250 | 0.755 | [0.708, 0.800] | [0.680, 0.833] | 815 / 151 / 10 | 0.758 [0.711, 0.803] 776/151 | 0.718 | [0.623, 0.813] | 78 / 78 / 10 |
| 50 steps | 5 | 50 | 0.509 | [0.470, 0.549] | [0.489, 0.541] | 1190 / 188 / 10 | 0.509 [0.469, 0.549] 1135/188 | 0.510 | [0.415, 0.606] | 100 / 100 / 10 |
| 100 steps | 10 | 100 | 0.584 | [0.537, 0.628] | [0.531, 0.653] | 1190 / 188 / 10 | 0.582 [0.535, 0.627] 1135/188 | 0.600 | [0.500, 0.695] | 100 / 100 / 10 |
| 200 steps | 20 | 200 | 0.730 | [0.690, 0.770] | [0.678, 0.796] | 1171 / 185 / 10 | 0.733 [0.692, 0.774] 1116/185 | 0.670 | [0.574, 0.766] | 97 / 97 / 10 |


**tce**

| cutoff | calls | steps | share fail higher | [init] | [task] | pairs / inits / tasks | E-new: share [init] pairs/inits | c1 s0/s1: share | [init] | c1: pairs / inits / tasks |
|---|---|---|---|---|---|---|---|---|---|---|
| q=0.05 | 3 | 30 | 0.500 | [0.458, 0.541] | [0.482, 0.518] | 1190 / 188 / 10 | 0.500 [0.458, 0.541] 1135/188 | 0.480 | [0.381, 0.579] | 100 / 100 / 10 |
| q=0.10 | 5 | 50 | 0.516 | [0.477, 0.554] | [0.488, 0.548] | 1190 / 188 / 10 | 0.516 [0.476, 0.556] 1135/188 | 0.530 | [0.432, 0.626] | 100 / 100 / 10 |
| q=0.15 | 8 | 80 | 0.553 | [0.508, 0.598] | [0.490, 0.589] | 1190 / 188 / 10 | 0.546 [0.500, 0.591] 1135/188 | 0.630 | [0.535, 0.720] | 100 / 100 / 10 |
| q=0.25 | 13 | 130 | 0.567 | [0.521, 0.612] | [0.503, 0.638] | 1190 / 188 / 10 | 0.563 [0.516, 0.608] 1135/188 | 0.610 | [0.511, 0.706] | 100 / 100 / 10 |
| q=0.35 | 18 | 180 | 0.605 | [0.560, 0.649] | [0.542, 0.676] | 1178 / 187 / 10 | 0.600 [0.556, 0.643] 1123/187 | 0.667 | [0.570, 0.757] | 99 / 99 / 10 |
| q=0.50 | 25 | 250 | 0.676 | [0.620, 0.727] | [0.593, 0.753] | 815 / 151 / 10 | 0.673 [0.615, 0.726] 776/151 | 0.705 | [0.598, 0.802] | 78 / 78 / 10 |
| 50 steps | 5 | 50 | 0.516 | [0.477, 0.554] | [0.488, 0.548] | 1190 / 188 / 10 | 0.516 [0.476, 0.556] 1135/188 | 0.530 | [0.432, 0.626] | 100 / 100 / 10 |
| 100 steps | 10 | 100 | 0.602 | [0.558, 0.647] | [0.541, 0.658] | 1190 / 188 / 10 | 0.600 [0.557, 0.645] 1135/188 | 0.630 | [0.533, 0.720] | 100 / 100 / 10 |
| 200 steps | 20 | 200 | 0.652 | [0.606, 0.696] | [0.588, 0.721] | 1171 / 185 / 10 | 0.650 [0.603, 0.694] 1116/185 | 0.670 | [0.581, 0.764] | 97 / 97 / 10 |


**stac_energy**

| cutoff | calls | steps | share fail higher | [init] | [task] | pairs / inits / tasks | E-new: share [init] pairs/inits | c1 s0/s1: share | [init] | c1: pairs / inits / tasks |
|---|---|---|---|---|---|---|---|---|---|---|
| q=0.05 | 3 | 30 | 0.521 | [0.481, 0.563] | [0.481, 0.563] | 1190 / 188 / 10 | 0.520 [0.480, 0.561] 1135/188 | 0.490 | [0.394, 0.591] | 100 / 100 / 10 |
| q=0.10 | 5 | 50 | 0.529 | [0.486, 0.571] | [0.476, 0.571] | 1190 / 188 / 10 | 0.529 [0.485, 0.572] 1135/188 | 0.510 | [0.407, 0.606] | 100 / 100 / 10 |
| q=0.15 | 8 | 80 | 0.578 | [0.535, 0.622] | [0.517, 0.619] | 1190 / 188 / 10 | 0.574 [0.530, 0.618] 1135/188 | 0.540 | [0.440, 0.635] | 100 / 100 / 10 |
| q=0.25 | 13 | 130 | 0.618 | [0.573, 0.660] | [0.568, 0.683] | 1190 / 188 / 10 | 0.618 [0.574, 0.659] 1135/188 | 0.580 | [0.487, 0.675] | 100 / 100 / 10 |
| q=0.35 | 18 | 180 | 0.669 | [0.625, 0.710] | [0.612, 0.754] | 1178 / 187 / 10 | 0.669 [0.625, 0.710] 1123/187 | 0.646 | [0.554, 0.739] | 99 / 99 / 10 |
| q=0.50 | 25 | 250 | 0.782 | [0.740, 0.823] | [0.709, 0.857] | 815 / 151 / 10 | 0.786 [0.744, 0.828] 776/151 | 0.692 | [0.590, 0.792] | 78 / 78 / 10 |
| 50 steps | 5 | 50 | 0.529 | [0.486, 0.571] | [0.476, 0.571] | 1190 / 188 / 10 | 0.529 [0.485, 0.572] 1135/188 | 0.510 | [0.407, 0.606] | 100 / 100 / 10 |
| 100 steps | 10 | 100 | 0.594 | [0.548, 0.640] | [0.534, 0.656] | 1190 / 188 / 10 | 0.592 [0.545, 0.639] 1135/188 | 0.570 | [0.469, 0.670] | 100 / 100 / 10 |
| 200 steps | 20 | 200 | 0.731 | [0.691, 0.771] | [0.686, 0.790] | 1171 / 185 / 10 | 0.735 [0.693, 0.775] 1116/185 | 0.649 | [0.553, 0.739] | 97 / 97 / 10 |


**samp_var**

| cutoff | calls | steps | share fail higher | [init] | [task] | pairs / inits / tasks | E-new: share [init] pairs/inits | c1 s0/s1: share | [init] | c1: pairs / inits / tasks |
|---|---|---|---|---|---|---|---|---|---|---|
| q=0.05 | 3 | 30 | 0.465 | [0.421, 0.506] | [0.431, 0.518] | 1190 / 188 / 10 | 0.462 [0.418, 0.503] 1135/188 | 0.570 | [0.475, 0.667] | 100 / 100 / 10 |
| q=0.10 | 5 | 50 | 0.487 | [0.444, 0.530] | [0.446, 0.542] | 1190 / 188 / 10 | 0.490 [0.446, 0.535] 1135/188 | 0.520 | [0.426, 0.620] | 100 / 100 / 10 |
| q=0.15 | 8 | 80 | 0.510 | [0.470, 0.554] | [0.460, 0.578] | 1190 / 188 / 10 | 0.511 [0.470, 0.555] 1135/188 | 0.540 | [0.446, 0.636] | 100 / 100 / 10 |
| q=0.25 | 13 | 130 | 0.541 | [0.500, 0.581] | [0.449, 0.635] | 1190 / 188 / 10 | 0.543 [0.501, 0.584] 1135/188 | 0.550 | [0.452, 0.648] | 100 / 100 / 10 |
| q=0.35 | 18 | 180 | 0.588 | [0.545, 0.629] | [0.516, 0.674] | 1178 / 187 / 10 | 0.593 [0.548, 0.636] 1123/187 | 0.525 | [0.430, 0.624] | 99 / 99 / 10 |
| q=0.50 | 25 | 250 | 0.644 | [0.592, 0.695] | [0.551, 0.745] | 815 / 151 / 10 | 0.649 [0.599, 0.701] 776/151 | 0.526 | [0.413, 0.625] | 78 / 78 / 10 |
| 50 steps | 5 | 50 | 0.487 | [0.444, 0.530] | [0.446, 0.542] | 1190 / 188 / 10 | 0.490 [0.446, 0.535] 1135/188 | 0.520 | [0.426, 0.620] | 100 / 100 / 10 |
| 100 steps | 10 | 100 | 0.540 | [0.496, 0.583] | [0.466, 0.621] | 1190 / 188 / 10 | 0.540 [0.495, 0.583] 1135/188 | 0.590 | [0.494, 0.684] | 100 / 100 / 10 |
| 200 steps | 20 | 200 | 0.586 | [0.542, 0.626] | [0.499, 0.671] | 1171 / 185 / 10 | 0.589 [0.545, 0.630] 1116/185 | 0.526 | [0.433, 0.623] | 97 / 97 / 10 |


**samp_var_cum**

| cutoff | calls | steps | share fail higher | [init] | [task] | pairs / inits / tasks | E-new: share [init] pairs/inits | c1 s0/s1: share | [init] | c1: pairs / inits / tasks |
|---|---|---|---|---|---|---|---|---|---|---|
| q=0.05 | 3 | 30 | 0.477 | [0.435, 0.517] | [0.445, 0.528] | 1190 / 188 / 10 | 0.478 [0.435, 0.519] 1135/188 | 0.450 | [0.356, 0.548] | 100 / 100 / 10 |
| q=0.10 | 5 | 50 | 0.462 | [0.417, 0.506] | [0.426, 0.518] | 1190 / 188 / 10 | 0.463 [0.418, 0.506] 1135/188 | 0.470 | [0.374, 0.568] | 100 / 100 / 10 |
| q=0.15 | 8 | 80 | 0.467 | [0.423, 0.509] | [0.427, 0.526] | 1190 / 188 / 10 | 0.467 [0.422, 0.510] 1135/188 | 0.520 | [0.423, 0.612] | 100 / 100 / 10 |
| q=0.25 | 13 | 130 | 0.518 | [0.475, 0.562] | [0.445, 0.603] | 1190 / 188 / 10 | 0.516 [0.472, 0.559] 1135/188 | 0.510 | [0.411, 0.604] | 100 / 100 / 10 |
| q=0.35 | 18 | 180 | 0.549 | [0.505, 0.592] | [0.465, 0.648] | 1178 / 187 / 10 | 0.554 [0.510, 0.595] 1123/187 | 0.495 | [0.400, 0.592] | 99 / 99 / 10 |
| q=0.50 | 25 | 250 | 0.660 | [0.606, 0.713] | [0.569, 0.749] | 815 / 151 / 10 | 0.664 [0.610, 0.715] 776/151 | 0.628 | [0.514, 0.736] | 78 / 78 / 10 |
| 50 steps | 5 | 50 | 0.462 | [0.417, 0.506] | [0.426, 0.518] | 1190 / 188 / 10 | 0.463 [0.418, 0.506] 1135/188 | 0.470 | [0.374, 0.568] | 100 / 100 / 10 |
| 100 steps | 10 | 100 | 0.500 | [0.458, 0.541] | [0.447, 0.570] | 1190 / 188 / 10 | 0.499 [0.457, 0.541] 1135/188 | 0.590 | [0.495, 0.679] | 100 / 100 / 10 |
| 200 steps | 20 | 200 | 0.569 | [0.522, 0.614] | [0.486, 0.658] | 1171 / 185 / 10 | 0.573 [0.525, 0.617] 1116/185 | 0.526 | [0.433, 0.624] | 97 / 97 / 10 |


By failure type of the failing rollout (cell = share [init bootstrap] n pairs / inits; all windows in A4_matched_pairs.csv):

| detector | cutoff | grasp_fail | misplace | lost_object | carry_no_place | stall | undone | slow | articulation_fail | wrong_object | other |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stac_single | q=0.25 | 0.58 [0.53, 0.64] n617/127 | 0.60 [0.49, 0.70] n171/41 | 0.75 [0.62, 0.86] n124/36 | 0.60 [0.44, 0.77] n78/26 | 0.48 [0.31, 0.65] n62/20 | 0.64 [0.38, 0.81] n45/13 | 0.57 [0.32, 0.86] n35/11 | 0.84 [0.68, 1.00] n32/10 | 0.71 [0.54, 1.00] n17/6 | 0.22 [0.00, 1.00] n9/4 |
| stac_single | q=0.50 | 0.78 [0.71, 0.84] n444/102 | 0.57 [0.43, 0.68] n76/27 | 0.84 [0.73, 0.94] n90/32 | 0.74 [0.58, 0.88] n57/23 | 0.73 [0.56, 0.88] n44/16 | 0.81 [0.60, 0.96] n26/12 | 0.68 [0.42, 0.91] n31/11 | 0.69 [0.54, 0.88] n29/10 | 0.93 [0.69, 1.00] n15/5 | 0.00 [0.00, 0.00] n3/2 |
| stac_single | 100 steps | 0.58 [0.53, 0.64] n617/127 | 0.60 [0.47, 0.72] n171/41 | 0.72 [0.59, 0.83] n124/36 | 0.56 [0.41, 0.72] n78/26 | 0.40 [0.26, 0.55] n62/20 | 0.40 [0.22, 0.64] n45/13 | 0.49 [0.22, 0.75] n35/11 | 0.81 [0.60, 1.00] n32/10 | 0.59 [0.33, 1.00] n17/6 | 0.44 [0.00, 1.00] n9/4 |
| stac_single | 200 steps | 0.75 [0.69, 0.80] n611/126 | 0.66 [0.55, 0.77] n171/41 | 0.84 [0.74, 0.93] n115/35 | 0.65 [0.50, 0.79] n74/25 | 0.69 [0.54, 0.83] n62/20 | 0.80 [0.54, 0.96] n45/13 | 0.60 [0.29, 0.88] n35/11 | 0.75 [0.56, 0.95] n32/10 | 0.88 [0.75, 1.00] n17/6 | 0.22 [0.00, 1.00] n9/4 |
| tce | q=0.25 | 0.55 [0.49, 0.60] n617/127 | 0.58 [0.47, 0.70] n171/41 | 0.69 [0.56, 0.81] n124/36 | 0.47 [0.33, 0.62] n78/26 | 0.60 [0.43, 0.76] n62/20 | 0.51 [0.29, 0.73] n45/13 | 0.69 [0.43, 0.93] n35/11 | 0.69 [0.41, 0.92] n32/10 | 0.53 [0.18, 1.00] n17/6 | 0.22 [0.00, 1.00] n9/4 |
| tce | q=0.50 | 0.71 [0.64, 0.77] n444/102 | 0.61 [0.43, 0.77] n76/27 | 0.77 [0.61, 0.90] n90/32 | 0.65 [0.52, 0.78] n57/23 | 0.66 [0.45, 0.84] n44/16 | 0.50 [0.22, 0.79] n26/12 | 0.52 [0.32, 0.70] n31/11 | 0.48 [0.26, 0.71] n29/10 | 0.73 [0.00, 1.00] n15/5 | 0.67 [0.00, 1.00] n3/2 |
| tce | 100 steps | 0.61 [0.56, 0.67] n617/127 | 0.65 [0.53, 0.76] n171/41 | 0.69 [0.53, 0.83] n124/36 | 0.54 [0.36, 0.71] n78/26 | 0.52 [0.35, 0.67] n62/20 | 0.38 [0.20, 0.67] n45/13 | 0.54 [0.33, 0.79] n35/11 | 0.53 [0.32, 0.78] n32/10 | 0.53 [0.18, 1.00] n17/6 | 0.56 [0.00, 1.00] n9/4 |
| tce | 200 steps | 0.65 [0.59, 0.71] n611/126 | 0.65 [0.53, 0.77] n171/41 | 0.79 [0.67, 0.90] n115/35 | 0.53 [0.35, 0.71] n74/25 | 0.69 [0.52, 0.86] n62/20 | 0.62 [0.38, 0.83] n45/13 | 0.60 [0.44, 0.78] n35/11 | 0.53 [0.29, 0.76] n32/10 | 0.71 [0.25, 1.00] n17/6 | 0.22 [0.00, 1.00] n9/4 |
| stac_energy | q=0.25 | 0.60 [0.55, 0.66] n617/127 | 0.61 [0.50, 0.71] n171/41 | 0.74 [0.61, 0.85] n124/36 | 0.60 [0.44, 0.76] n78/26 | 0.50 [0.32, 0.67] n62/20 | 0.60 [0.43, 0.71] n45/13 | 0.66 [0.45, 0.88] n35/11 | 0.72 [0.45, 0.94] n32/10 | 0.76 [0.58, 0.92] n17/6 | 0.33 [0.00, 1.00] n9/4 |
| stac_energy | q=0.50 | 0.79 [0.74, 0.85] n444/102 | 0.63 [0.49, 0.76] n76/27 | 0.87 [0.77, 0.95] n90/32 | 0.79 [0.63, 0.91] n57/23 | 0.73 [0.55, 0.88] n44/16 | 0.81 [0.60, 0.93] n26/12 | 0.81 [0.61, 0.97] n31/11 | 0.76 [0.54, 1.00] n29/10 | 0.93 [0.86, 1.00] n15/5 | 0.00 [0.00, 0.00] n3/2 |
| stac_energy | 100 steps | 0.60 [0.54, 0.65] n617/127 | 0.60 [0.47, 0.71] n171/41 | 0.71 [0.57, 0.82] n124/36 | 0.53 [0.35, 0.69] n78/26 | 0.44 [0.27, 0.60] n62/20 | 0.58 [0.28, 0.90] n45/13 | 0.60 [0.39, 0.80] n35/11 | 0.62 [0.32, 0.88] n32/10 | 0.65 [0.23, 1.00] n17/6 | 0.33 [0.00, 1.00] n9/4 |
| stac_energy | 200 steps | 0.75 [0.69, 0.81] n611/126 | 0.66 [0.56, 0.76] n171/41 | 0.83 [0.72, 0.91] n115/35 | 0.65 [0.49, 0.80] n74/25 | 0.66 [0.50, 0.83] n62/20 | 0.80 [0.56, 0.94] n45/13 | 0.69 [0.40, 0.93] n35/11 | 0.75 [0.48, 0.96] n32/10 | 0.88 [0.75, 1.00] n17/6 | 0.22 [0.00, 1.00] n9/4 |
| samp_var | q=0.25 | 0.55 [0.49, 0.61] n617/127 | 0.46 [0.35, 0.57] n171/41 | 0.62 [0.50, 0.74] n124/36 | 0.41 [0.28, 0.55] n78/26 | 0.60 [0.44, 0.75] n62/20 | 0.49 [0.24, 0.74] n45/13 | 0.54 [0.35, 0.71] n35/11 | 0.66 [0.41, 0.89] n32/10 | 0.71 [0.57, 0.89] n17/6 | 0.78 [0.00, 1.00] n9/4 |
| samp_var | q=0.50 | 0.68 [0.62, 0.74] n444/102 | 0.50 [0.31, 0.67] n76/27 | 0.71 [0.60, 0.82] n90/32 | 0.54 [0.38, 0.70] n57/23 | 0.57 [0.36, 0.77] n44/16 | 0.69 [0.40, 0.92] n26/12 | 0.48 [0.18, 0.79] n31/11 | 0.59 [0.43, 0.79] n29/10 | 0.87 [0.39, 1.00] n15/5 | 1.00 [1.00, 1.00] n3/2 |
| samp_var | 100 steps | 0.55 [0.50, 0.61] n617/127 | 0.49 [0.38, 0.60] n171/41 | 0.63 [0.50, 0.75] n124/36 | 0.40 [0.26, 0.54] n78/26 | 0.56 [0.39, 0.72] n62/20 | 0.40 [0.17, 0.65] n45/13 | 0.69 [0.46, 0.85] n35/11 | 0.47 [0.29, 0.63] n32/10 | 0.65 [0.35, 0.88] n17/6 | 0.67 [0.33, 1.00] n9/4 |
| samp_var | 200 steps | 0.60 [0.54, 0.66] n611/126 | 0.49 [0.37, 0.60] n171/41 | 0.70 [0.59, 0.81] n115/35 | 0.54 [0.41, 0.68] n74/25 | 0.65 [0.46, 0.81] n62/20 | 0.69 [0.44, 0.85] n45/13 | 0.43 [0.28, 0.60] n35/11 | 0.56 [0.35, 0.79] n32/10 | 0.47 [0.17, 0.83] n17/6 | 0.67 [0.00, 1.00] n9/4 |
| samp_var_cum | q=0.25 | 0.51 [0.46, 0.57] n617/127 | 0.53 [0.41, 0.64] n171/41 | 0.59 [0.46, 0.73] n124/36 | 0.46 [0.32, 0.62] n78/26 | 0.48 [0.32, 0.64] n62/20 | 0.47 [0.23, 0.68] n45/13 | 0.51 [0.29, 0.80] n35/11 | 0.50 [0.24, 0.78] n32/10 | 0.65 [0.43, 1.00] n17/6 | 0.56 [0.00, 1.00] n9/4 |
| samp_var_cum | q=0.50 | 0.68 [0.61, 0.74] n444/102 | 0.53 [0.35, 0.69] n76/27 | 0.73 [0.59, 0.86] n90/32 | 0.54 [0.36, 0.73] n57/23 | 0.66 [0.44, 0.88] n44/16 | 0.73 [0.45, 0.96] n26/12 | 0.55 [0.24, 0.83] n31/11 | 0.72 [0.50, 0.94] n29/10 | 0.80 [0.62, 1.00] n15/5 | 1.00 [1.00, 1.00] n3/2 |
| samp_var_cum | 100 steps | 0.49 [0.43, 0.54] n617/127 | 0.52 [0.40, 0.63] n171/41 | 0.57 [0.45, 0.68] n124/36 | 0.44 [0.30, 0.59] n78/26 | 0.55 [0.42, 0.68] n62/20 | 0.36 [0.15, 0.55] n45/13 | 0.63 [0.30, 0.93] n35/11 | 0.44 [0.21, 0.67] n32/10 | 0.65 [0.46, 1.00] n17/6 | 0.44 [0.00, 1.00] n9/4 |
| samp_var_cum | 200 steps | 0.58 [0.52, 0.63] n611/126 | 0.49 [0.37, 0.62] n171/41 | 0.66 [0.52, 0.78] n115/35 | 0.51 [0.37, 0.68] n74/25 | 0.58 [0.39, 0.78] n62/20 | 0.62 [0.28, 0.85] n45/13 | 0.51 [0.22, 0.79] n35/11 | 0.50 [0.33, 0.72] n32/10 | 0.65 [0.41, 1.00] n17/6 | 0.78 [0.50, 1.00] n9/4 |


**Event-aligned** (failing rollouts with a v3 t_event, an env step): share of matched pairs in which the failing rollout's value of the call executing at env step t_event + d (call floor((t_event + d) / 10)) is the higher one (ties 0.5), successful rollout still running at that call; d in env steps (10 steps = 1 SmolVLA call = 2 pi0 calls); all failure types pooled; by type in A4_event_aligned.csv with init bootstrap CIs.

| pairs | series | pairs with t_event | d=-50 | d=-40 | d=-30 | d=-20 | d=-10 | d=+0 | d=+10 | d=+20 | d=+30 | d=+40 | d=+50 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E | tce (per call) | 973 | 0.51 n861 | 0.54 n852 | 0.57 n840 | 0.61 n826 | 0.61 n808 | 0.69 n790 | 0.78 n772 | 0.72 n735 | 0.70 n672 | 0.76 n624 | 0.73 n592 |
| E | stac_single (cumulative) | 973 | 0.57 n861 | 0.56 n852 | 0.57 n840 | 0.62 n826 | 0.60 n808 | 0.66 n790 | 0.76 n772 | 0.79 n735 | 0.80 n672 | 0.80 n624 | 0.79 n592 |
| c1 s0/s1 | tce (per call) | 73 | 0.53 n69 | 0.66 n69 | 0.52 n69 | 0.56 n68 | 0.59 n66 | 0.64 n64 | 0.76 n62 | 0.68 n59 | 0.72 n54 | 0.76 n49 | 0.68 n47 |
| c1 s0/s1 | stac_single (cumulative) | 73 | 0.60 n69 | 0.59 n69 | 0.54 n69 | 0.57 n68 | 0.53 n66 | 0.61 n64 | 0.69 n62 | 0.71 n59 | 0.69 n54 | 0.73 n49 | 0.74 n47 |


## A5. Failure types among exact replicates (SmolVLA)

Initial states with >= 2 failures among E: 210 (1524 failure pairs inside an init, 10 tasks). Observed type agreement p_o = 0.719 [0.671, 0.765], expected from the task's type distribution (all E failures of the task) p_e = 0.484, kappa = 0.454 [0.361, 0.543] (95 % bootstrap over initial states within task; as owntypes_twins.py B1 with pairs of failures inside one init).

Type pairs (count): grasp_fail/grasp_fail: 792, misplace/misplace: 152, grasp_fail/misplace: 77, wrong_object/wrong_object: 62, grasp_fail/lost_object: 61, grasp_fail/wrong_object: 55, stall/stall: 41, carry_no_place/grasp_fail: 33, grasp_fail/slow: 28, lost_object/misplace: 20, carry_no_place/misplace: 20, lost_object/lost_object: 15, carry_no_place/carry_no_place: 15, grasp_fail/undone: 14, grasp_fail/other: 11, misplace/stall: 10, articulation_fail/stall: 10, articulation_fail/articulation_fail: 9, carry_no_place/stall: 9, lost_object/stall: 8, articulation_fail/lost_object: 7, misplace/undone: 7, grasp_fail/stall: 7, lost_object/undone: 5, lost_object/slow: 5, other/wrong_object: 5, carry_no_place/undone: 5, stall/undone: 4, carry_no_place/slow: 4, slow/slow: 4, misplace/slow: 4, undone/undone: 4, articulation_fail/undone: 3, carry_no_place/lost_object: 3, lost_object/wrong_object: 3, misplace/other: 3, other/slow: 2, articulation_fail/misplace: 1, articulation_fail/grasp_fail: 1, slow/undone: 1, other/other: 1, misplace/wrong_object: 1, other/undone: 1, other/stall: 1


|t_event difference| in env steps (10 steps = 1 SmolVLA call = 2 pi0 calls), median [q25, q75]: same init, any types 12.0 [2.0, 50.0] (n=1149); same init, same type 7.0 [1.0, 23.0] (n=895); reference = same task and same type, different initial states 41.0 [11.0, 134.0] (n=21151).


Type distribution of the failures by (n replicates, k failures of their init) (counts):

| n | k | failures | articulation_fail | carry_no_place | grasp_fail | lost_object | misplace | other | slow | stall | undone | wrong_object |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 1 | 21 | 4 | 1 | 9 | 5 |  |  |  | 1 | 1 |  |
| 5 | 2 | 22 |  | 2 | 12 | 2 | 3 |  |  | 3 |  |  |
| 5 | 3 | 54 | 5 | 6 | 30 | 6 | 1 |  | 2 | 3 | 1 |  |
| 5 | 4 | 60 | 6 | 3 | 32 | 5 | 4 |  | 1 | 7 | 2 |  |
| 5 | 5 | 115 | 3 | 1 | 74 | 11 | 14 | 1 | 5 | 3 | 3 |  |
| 6 | 1 | 25 |  | 1 | 13 | 1 | 5 |  | 2 | 2 | 1 |  |
| 6 | 2 | 52 |  | 3 | 25 | 9 | 8 |  | 1 | 2 | 4 |  |
| 6 | 3 | 78 |  | 6 | 32 | 8 | 18 | 1 | 3 | 4 | 3 | 3 |
| 6 | 4 | 100 |  | 7 | 59 | 7 | 15 | 2 | 3 | 1 | 3 | 3 |
| 6 | 5 | 105 |  | 4 | 74 | 2 | 15 | 2 | 1 | 4 | 1 | 2 |
| 6 | 6 | 270 |  | 5 | 169 | 3 | 45 | 1 | 1 | 12 | 1 | 33 |


k = 1 (isolated failures): 46 failures; k >= 4: 650 failures. Shares % (k=1 / k>=4): articulation_fail 9 / 1, carry_no_place 4 / 3, grasp_fail 48 / 63, lost_object 13 / 4, misplace 11 / 14, other 0 / 1, slow 4 / 2, stall 7 / 4, undone 4 / 2, wrong_object 0 / 6


## A6. Replicate start gate, honestly charged

Exact replicates of an init ordered as seeds 0, 2, 3, 4, 5 (seed 1 not used). History = the first h; the rule 'refuse if >= j of the h failed' is applied to the remaining seeds of the list that have finished. An init enters (h, j) only if all h history seeds have finished and >= 1 later seed has. Saved failing time: a refused failure saves its whole length (= step limit, 50 calls, every failure runs to the limit), so failing time avoided % = refused failures / failures. 'evaluated' = denominators over the evaluated (non-history) attempts; 'charged' = the h history attempts count as executed: their failing time is in the denominator and not saved, their successes count as not refused. 95 % bootstrap over initial states within task.

| h | j | inits | evaluated succ / fail | refused succ / fail | successes refused % (evaluated) | failing time avoided % (evaluated) | history succ / fail | successes refused % (charged) | failing time avoided % (charged) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 500 | 1356 / 644 | 157 / 427 | 11.6 [8.9, 14.4] | 66.3 [60.0, 72.4] | 354 / 146 | 9.2 [7.0, 11.4] | 54.1 [49.6, 58.1] |
| 2 | 1 | 500 | 1012 / 488 | 192 / 411 | 19.0 [15.7, 22.5] | 84.2 [79.5, 88.8] | 698 / 302 | 11.2 [9.2, 13.4] | 52.0 [49.6, 54.2] |
| 2 | 2 | 500 | 1012 / 488 | 47 / 256 | 4.6 [2.9, 6.5] | 52.5 [45.5, 59.7] | 698 / 302 | 2.7 [1.7, 3.9] | 32.4 [28.6, 36.3] |
| 3 | 1 | 500 | 674 / 326 | 157 / 305 | 23.3 [19.4, 27.1] | 93.6 [90.8, 96.1] | 1036 / 464 | 9.2 [7.6, 10.8] | 38.6 [36.9, 40.2] |
| 3 | 2 | 500 | 674 / 326 | 62 / 234 | 9.2 [6.6, 12.0] | 71.8 [65.1, 77.9] | 1036 / 464 | 3.6 [2.6, 4.8] | 29.6 [27.3, 31.7] |
| 3 | 3 | 500 | 674 / 326 | 19 / 151 | 2.8 [1.4, 4.5] | 46.3 [39.1, 53.7] | 1036 / 464 | 1.1 [0.5, 1.8] | 19.1 [16.4, 21.8] |
| 4 | 1 | 500 | 334 / 166 | 86 / 153 | 25.7 [21.4, 30.1] | 92.2 [88.0, 96.0] | 1376 / 624 | 5.0 [4.1, 6.0] | 19.4 [18.2, 20.6] |
| 4 | 2 | 500 | 334 / 166 | 46 / 141 | 13.8 [10.3, 17.6] | 84.9 [79.9, 90.0] | 1376 / 624 | 2.7 [2.0, 3.5] | 17.8 [16.6, 19.0] |
| 4 | 3 | 500 | 334 / 166 | 17 / 105 | 5.1 [2.9, 7.4] | 63.3 [55.6, 70.4] | 1376 / 624 | 1.0 [0.6, 1.5] | 13.3 [11.9, 14.5] |
| 4 | 4 | 500 | 334 / 166 | 4 / 72 | 1.2 [0.3, 2.4] | 43.4 [35.7, 51.2] | 1376 / 624 | 0.2 [0.1, 0.5] | 9.1 [7.7, 10.4] |


For comparison, from results/opvalue_own/summary.md (campaign 1, all 1,000 LIBERO-10 episodes, seen protocol, val-selected operating points; cell = test failure time saved % (realised successes lost %); the detectors there save only the time after the alarm):

- Main rows, 10% budget: test failure time saved % (realised test successes lost %): (3) gate + timer: libero_10 = 30.5 (8.7)
- Main rows, 10% budget: test failure time saved % (realised test successes lost %): (5) STAC-Single global tau alone: libero_10 = 50.1 (8.1)
- Main rows, 10% budget: test failure time saved % (realised test successes lost %): (R0) replicate start gate alone: libero_10 = never*
- Main rows, 5% budget: test failure time saved % (realised test successes lost %): (3) gate + timer: libero_10 = 15.2 (4.2)
- Main rows, 5% budget: test failure time saved % (realised test successes lost %): (5) STAC-Single global tau alone: libero_10 = 36.0 (3.6)
- Main rows, 5% budget: test failure time saved % (realised test successes lost %): (R0) replicate start gate alone: libero_10 = never*
- Main rows, AUC20 (optimistic, test envelope up to 20 % lost successes): (3) gate + timer: libero_10 = 29.7
- Main rows, AUC20 (optimistic, test envelope up to 20 % lost successes): (5) STAC-Single global tau alone: libero_10 = 43.6
- Main rows, AUC20 (optimistic, test envelope up to 20 % lost successes): (R0) replicate start gate alone: libero_10 = 18.6
- Replicate start gate: `| libero_10 | exact | 250 | 5 | 287 | 213 | 19.2 | 74.2 |` (columns: setting, subset, pairs, tasks, successes, failures, successes lost %, failure time saved %)
- Replicate start gate: `| libero_10 | shifted | 250 | 5 | 401 | 99 | 11.2 | 54.5 |` (columns: setting, subset, pairs, tasks, successes, failures, successes lost %, failure time saved %)
- Replicate start gate: `| libero_10 | pooled | 500 | 10 | 688 | 312 | 14.5 | 67.9 |` (columns: setting, subset, pairs, tasks, successes, failures, successes lost %, failure time saved %)


Files: results/rep/summary.md, results/rep/A1_icc.csv, results/rep/A1_k_distribution.csv, results/rep/A1_betabinom_fits.csv, results/rep/A2_reference_auroc.csv, results/rep/A2_oracle_ceiling.csv, results/rep/A3_fixture_shift.csv, results/rep/A3_fixture_shift_per_init.csv, results/rep/A4_matched_pairs.csv, results/rep/A4_event_aligned.csv, results/rep/A5_types.csv, results/rep/A6_gate.csv, results/rep/fig/k_distribution.png/.pdf, results/rep/episodes.csv, results/rep/calls.npz, results/rep/labels_c2.jsonl. Analysis time 14 s.
