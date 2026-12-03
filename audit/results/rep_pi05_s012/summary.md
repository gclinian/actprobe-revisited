# Replicate rollouts of a third policy (pi0.5) on LIBERO-10 and the SmolVLA / pi0 / pi0.5 comparisons

Built 2026-11-21 14:01 by `bash scripts/rep_pi05_pipeline.sh` (rep_pi05_dataset.py, rep_pi05_labels.py, rep_pi05_analysis.py; 2000 bootstrap resamples). **Complete data: 1500 pi0.5 episodes (500 scenes x 3 noise seeds).** Main group 'campaign' = data/pi05_nominal/campaign6 (lean recording) + campaign6_rerun_b* (re-runs of lost episodes); the validation batch ('validation') is never pooled. Policy lerobot/pi05_libero_finetuned_v044 (bf16, re-plan 5, chunk 50, 10 flow steps), every episode on the scene of the SmolVLA campaign-1 seed-0 episode of its cell.

## Data status

- pi0.5 c6 (data/pi05_nominal/campaign6, group campaign): 1500 finished of 1500 planned, crashed 0, per noise seed {'0': 500, '1': 500, '2': 500}.
- pi0.5 val (data/pi05_nominal/_validate, group validation): 20 finished of 20 planned, crashed 0, per noise seed {'0': 20}.
- pi0.5 valrerun (data/pi05_nominal/_validate_rerun, group validation): 2 finished of 2 planned, crashed 0, per noise seed {'0': 2}.
- pi0.5 replicates per cell (cells x number of finished episodes), per group: {'campaign': {'3': 500}, 'validation': {'1': 18, '2': 2}}.
- Recording per source: {'c6': {'lean/2 rows': 1500}, 'val': {'lean/2 rows': 20}, 'valrerun': {'lean/2 rows': 2}}; main-group keys finished more than once: 0; campaign6 lost (crashed) episodes: crashed_keys.txt not present.
- SmolVLA side = results/rep/ as built 2026-11-20 07:31:05: 3000 LIBERO-10 episodes; exact replicates per cell {5: 250, 6: 250}.
- pi0 side = results/rep_pi0/ as built 2026-11-21 13:59:42 (group 'campaign', read only): 1500 episodes, replicates per cell {3: 500}.

Checks passed (rep_pi05_dataset.py / rep_pi05_labels.py): all 1522 pi0.5 episodes have meta policy pi05, replan 5, call_t every 5 steps, n_calls = ceil(T / 5) and 100 calls for every failure; init-state md5 and fixture positions equal the SmolVLA campaign-1 seed-0 episode of the same cell in 1522 of 1522. Labeller (unchanged v3): 1522 episodes, label success = record success in all, 49 replay step(s) where predicates disagree with the logged flag, 0 predicate errors, min touch agreement 0.972. Deadlines from pi0.5's own successes per group ({'campaign': {'KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok': 139, 'KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_': 148, 'KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t': 143, 'KITCHEN_SCENE8_put_both_moka_pots_on_the_stove': 82, 'LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an': 137, 'LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an': 144, 'LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box': 144, 'LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left': 149, 'LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat': 131, 'STUDY_SCENE1_pick_up_the_book_and_place_it_in_th': 142}, 'validation': {'KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok': 2, 'KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_': 3, 'KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t': 1, 'KITCHEN_SCENE8_put_both_moka_pots_on_the_stove': 2, 'LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an': 2, 'LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an': 2, 'LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box': 2, 'LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left': 2, 'LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat': 2, 'STUDY_SCENE1_pick_up_the_book_and_place_it_in_th': 2}}); with the SmolVLA campaign-1 deadlines instead 0 of 1522 types change ({}). Call-rate check: doubling n_calls changes only ['n_calls', 'timeline.n_calls'].

Scores for pi0.5 as for pi0 (scripts/rep_features.py, r = 5, lean recording: tce, stac_single, acm, instr_gap; sample-based scores n/a). pi0.5 makes 100 calls per 500 steps (SmolVLA 50); every detector statistic compares rollouts of the same policy. In the reused A-section texts 'pi0.5 calls' = calls at re-plan 5.

Code check: the generalised cross-policy section run on (SmolVLA, pi0) reproduces results/rep_pi0/campaign_P2_correlation / cross_reference / type_agreement.csv (max abs diff 8.3e-17).


# Group 'campaign' (1500 pi0.5 episodes)

pi0.5 replicates per cell: {3: 500} (cells x finished episodes); failures 141 / 1500; seeds {0: 500, 1: 500, 2: 500}; sources {'c6': 1500}; recording {'lean': 1500}; scores available for every episode: stac_single, tce.


## F. Failure counts (pi0.5, group campaign)

| task | cells | episodes | failures | fail % | cells with >= 1 failure | cells with >= 2 failures |
|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 150 | 11 | 7.3 | 5 | 4 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 150 | 2 | 1.3 | 2 | 0 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 150 | 7 | 4.7 | 7 | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 150 | 68 | 45.3 | 36 | 23 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 150 | 13 | 8.7 | 12 | 1 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 150 | 6 | 4.0 | 4 | 2 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 150 | 6 | 4.0 | 6 | 0 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 150 | 1 | 0.7 | 1 | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 150 | 19 | 12.7 | 13 | 4 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 150 | 8 | 5.3 | 6 | 2 |
| **all** | 500 | 1500 | 141 | 9.4 | 92 | 36 |


Scenes (cells) by the number k of failures among their n finished replicates, observed / expected under a binomial with the cell's task failure rate (no scene effect):

| replicates | cells | k = 0 | k = 1 | k = 2 | k = 3 |
|---|---|---|---|---|---|
| n = 3 | 500 | 408 / 390.6 | 56 / 82.6 | 23 / 21.9 | 13 / 4.8 |


Tasks without any failure so far (within-task statistics undefined there): 0.


## P1. Replicate statistics for pi0.5 (campaign)

## A1. Outcome repeatability among exact replicates (pi0.5)

Initial states with >= 2 finished exact replicates only; task rate = failure rate over those episodes. Pairwise ICC = sum over all within-init pairs of c_j c_k / sum over pairs of (c_j^2 + c_k^2)/2, c = y - task rate (= ownaudit_repeat.py / lead_check_twins.py for 2 replicates; inits with more replicates carry more pairs). ANOVA ICC = one-way random effects (MSB - MSW) / (MSB + (n0 - 1) MSW) per task; pooled = sums of squares and df pooled over tasks with task means removed (tasks with rate 0 or 1 left out). CI: 95 % bootstrap over initial states within task [init]; pooled also over tasks [task].

| task | fixtures | inits (n>=2) | episodes | failures | fail % | pairwise ICC | [init] | [task] | ANOVA ICC | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | shifted | 50 | 150 | 11 | 7.3 | 0.706 | [0.306, 1.000] |  | 0.710 | [0.313, 1.000] |  |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | shifted | 50 | 150 | 2 | 1.3 | -0.014 | [-0.034, -0.007] |  | -0.007 | [-0.028, 0.000] |  |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | shifted | 50 | 150 | 7 | 4.7 | -0.049 | [-0.087, -0.020] |  | -0.043 | [-0.081, -0.014] |  |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | shifted | 50 | 150 | 68 | 45.3 | 0.274 | [0.092, 0.457] |  | 0.281 | [0.099, 0.464] |  |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | exact | 50 | 150 | 13 | 8.7 | -0.011 | [-0.119, 0.133] |  | -0.004 | [-0.113, 0.141] |  |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | exact | 50 | 150 | 6 | 4.0 | 0.306 | [-0.020, 0.493] |  | 0.313 | [-0.014, 0.500] |  |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | exact | 50 | 150 | 6 | 4.0 | -0.042 | [-0.079, -0.014] |  | -0.035 | [-0.073, -0.007] |  |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | exact | 50 | 150 | 1 | 0.7 | -0.007 | [-0.027, -0.007] |  | -0.000 | [-0.021, 0.000] |  |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | exact | 50 | 150 | 19 | 12.7 | 0.337 | [-0.024, 0.612] |  | 0.345 | [-0.018, 0.618] |  |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | shifted | 50 | 150 | 8 | 5.3 | 0.208 | [-0.042, 0.401] |  | 0.215 | [-0.035, 0.408] |  |
| **pooled within task** | - | 500 | 1500 | 141 | 9.4 | 0.245 | [0.136, 0.339] | [0.092, 0.368] | 0.252 | [0.143, 0.347] | [0.096, 0.372] |


By task group (exact = 5 LIVING_ROOM tasks without movable fixtures; shifted = 4 KITCHEN + STUDY_SCENE1, which have fixtures; for pi0.5 every replicate of a cell has the same scene in both groups):

| group | inits | episodes | pairwise ICC | [init] | ANOVA ICC | [init] |
|---|---|---|---|---|---|---|
| exact | 250 | 750 | 0.170 | [0.011, 0.317] | 0.178 | [0.018, 0.325] |
| shifted | 250 | 750 | 0.292 | [0.147, 0.419] | 0.300 | [0.154, 0.427] |


### k = failures among the available exact replicates of an initial state

Observed number of initial states with k = 0 / 1 / ... / n failures, against the expectation (summed over the same initial states) under (i) independence = Binomial(n, task rate), (ii) beta-binomial fitted per task (MLE of mean and ICC rho), (iii) beta-binomial with one common rho and a mean per task (joint MLE). Tasks without any failure or without any success among these episodes are degenerate: their expectation is the binomial one under every model.

| scope | n replicates | inits | observed k=0/1/.. | binomial | beta-binomial per task | beta-binomial common rho |
|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 3 | 50 | 45 / 1 / 2 / 2 | 39.8 / 9.4 / 0.7 / 0.0 | 45.0 / 1.6 / 1.2 / 2.2 | 44.4 / 4.2 / 1.2 / 0.3 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 3 | 50 | 48 / 2 / 0 / 0 | 48.0 / 1.9 / 0.0 / 0.0 | 48.0 / 2.0 / 0.0 / 0.0 | 48.0 / 1.5 / 0.4 / 0.1 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 3 | 50 | 43 / 7 / 0 / 0 | 43.3 / 6.4 / 0.3 / 0.0 | 43.3 / 6.4 / 0.3 / 0.0 | 43.4 / 4.8 / 1.4 / 0.3 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 3 | 50 | 14 / 13 / 14 / 9 | 8.2 / 20.3 / 16.9 / 4.7 | 13.7 / 14.2 / 12.7 / 9.4 | 12.9 / 15.0 / 13.3 / 8.7 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 3 | 50 | 38 / 11 / 1 / 0 | 38.1 / 10.8 / 1.0 / 0.0 | 38.2 / 10.8 / 1.0 / 0.0 | 38.9 / 7.8 / 2.6 / 0.7 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 3 | 50 | 46 / 2 / 2 / 0 | 44.2 / 5.5 / 0.2 / 0.0 | 46.0 / 2.6 / 1.0 / 0.4 | 45.9 / 3.1 / 0.8 / 0.2 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 3 | 50 | 44 / 6 / 0 / 0 | 44.2 / 5.5 / 0.2 / 0.0 | 44.2 / 5.5 / 0.2 / 0.0 | 44.3 / 4.2 / 1.2 / 0.3 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 3 | 50 | 49 / 1 / 0 / 0 | 49.0 / 1.0 / 0.0 / 0.0 | 49.0 / 1.0 / 0.0 / 0.0 | 49.0 / 0.8 / 0.2 / 0.0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 3 | 50 | 37 / 9 / 2 / 2 | 33.3 / 14.5 / 2.1 / 0.1 | 37.1 / 7.9 / 3.5 / 1.4 | 36.8 / 9.0 / 3.3 / 0.9 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 3 | 50 | 44 / 4 / 2 / 0 | 42.4 / 7.2 / 0.4 / 0.0 | 44.0 / 4.5 / 1.3 / 0.3 | 44.0 / 4.4 / 1.3 / 0.3 |
| **pooled** | 3 | 500 | 408 / 56 / 23 / 13 | 390.6 / 82.6 / 21.9 / 4.8 | 408.5 / 56.4 / 21.4 / 13.7 | 407.5 / 54.8 / 25.8 / 11.8 |


Beta-binomial fits: common rho = 0.237 (10 non-degenerate tasks). Log-likelihood over the 500 initial states with n >= 2 (non-degenerate tasks; degenerate tasks contribute 0 to all): binomial -283.6 (10 parameters), beta-binomial per task -254.4 (20), common rho -264.8 (11); AIC binomial 587.2, per task 548.8, common 551.5.

| task | task rate | BB mu (per task) | BB rho (per task) | BB mu (common rho) |
|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 0.073 | 0.070 | 0.710 | 0.049 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 0.013 | 0.013 | 0.000 | 0.017 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 0.047 | 0.047 | 0.000 | 0.058 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 0.453 | 0.452 | 0.274 | 0.452 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 0.087 | 0.086 | 0.000 | 0.101 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 0.040 | 0.039 | 0.346 | 0.035 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 0.040 | 0.040 | 0.000 | 0.050 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 0.007 | 0.006 | 0.000 | 0.008 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 0.127 | 0.128 | 0.320 | 0.122 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 0.053 | 0.053 | 0.234 | 0.053 |


## A2. Replicate reference as a pre-execution predictor (pi0.5)

Score of an episode of E = failure fraction of m OTHER exact replicates of its initial state. For m below the number of available others the AUROC is the exact average over all m-subsets (subset drawn independently per episode; computed from the hypergeometric distribution of the score, no sampling). Only episodes whose initial state has >= m + 1 finished exact replicates enter the m row. Same-task AUROC (failure vs success of the same task, any initial state, ties 0.5), pair-weighted over tasks; 95 % bootstrap over initial states within task [init] and over tasks [task]. Identity for 2 replicates: AUROC(m = 1) = 0.5 + ICC/2.

| score | episodes | inits | tasks with pairs | same-task pairs | AUROC % | [init] | [task] |
|---|---|---|---|---|---|---|---|
| E, m = 1 | 1500 | 500 | 10 | 15685 | 62.2 | [56.8, 67.0] | [52.2, 73.1] |
| E, m = 2 | 1500 | 500 | 10 | 15685 | 66.8 | [59.6, 72.5] | [52.7, 80.2] |


Check: 0.5 + pooled pairwise ICC / 2 = 62.2 % (equals the m = 1 row only for a balanced design with 2 replicates per initial state).


**Oracle ceiling** = same-task AUROC of the TRUE per-init failure probability p_i if p_i ~ Beta (fitted beta-binomial of A1), pair-weighted over tasks with the observed failure x success counts (as lead_level1_ceiling.py; no CI):

- per-task beta-binomial: 77.5 % (weight 15685 pairs; per task: KITCHEN_SCENE3_turn_on 99.1, KITCHEN_SCENE4_put_the 50.0, KITCHEN_SCENE6_put_the 50.0, KITCHEN_SCENE8_put_bot 80.3, LIVING_ROOM_SCENE1_put 50.0, LIVING_ROOM_SCENE2_put 96.3, LIVING_ROOM_SCENE2_put 50.0, LIVING_ROOM_SCENE5_put 50.0, LIVING_ROOM_SCENE6_put 89.7, STUDY_SCENE1_pick_up_t 92.0)
- common-rho beta-binomial: 86.0 % (weight 15685 pairs; per task: KITCHEN_SCENE3_turn_on 92.5, KITCHEN_SCENE4_put_the 97.0, KITCHEN_SCENE6_put_the 91.5, KITCHEN_SCENE8_put_bot 78.1, LIVING_ROOM_SCENE1_put 87.7, LIVING_ROOM_SCENE2_put 94.2, LIVING_ROOM_SCENE2_put 92.4, LIVING_ROOM_SCENE5_put 98.4, LIVING_ROOM_SCENE6_put 86.2, STUDY_SCENE1_pick_up_t 92.1)
- moments (task rate, pooled pairwise ICC): 86.3 % (weight 15685 pairs; per task: KITCHEN_SCENE3_turn_on 90.3, KITCHEN_SCENE4_put_the 97.6, KITCHEN_SCENE6_put_the 93.1, KITCHEN_SCENE8_put_bot 78.6, LIVING_ROOM_SCENE1_put 89.2, LIVING_ROOM_SCENE2_put 93.8, LIVING_ROOM_SCENE2_put 93.8, LIVING_ROOM_SCENE5_put 98.8, LIVING_ROOM_SCENE6_put 86.4, STUDY_SCENE1_pick_up_t 92.3)

(numerical integration vs Monte Carlo, 200,000 draws, largest difference over all tasks and models: 0.8765 vs 0.8751)


Per task (AUROC % [init bootstrap] (failures / successes)):

| task | m = 1 | m = 2 |
|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 85.3 [65.3, 100.0] (11F/139S) | 94.1 [75.0, 100.0] (11F/139S) |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 49.3 [48.3, 49.7] (2F/148S) | 48.6 [46.6, 49.3] (2F/148S) |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 47.6 [45.7, 49.0] (7F/143S) | 45.1 [41.3, 48.0] (7F/143S) |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 63.7 [54.6, 72.9] (68F/82S) | 68.8 [56.6, 79.2] (68F/82S) |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 49.5 [44.1, 56.7] (13F/137S) | 49.2 [38.5, 64.0] (13F/137S) |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 65.3 [49.0, 74.7] (6F/144S) | 80.8 [48.0, 99.3] (6F/144S) |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 47.9 [46.0, 49.3] (6F/144S) | 45.8 [42.1, 48.6] (6F/144S) |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 49.7 [48.6, 49.7] (1F/149S) | 49.3 [47.3, 49.3] (1F/149S) |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 66.9 [48.8, 80.6] (19F/131S) | 70.7 [47.9, 85.8] (19F/131S) |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 60.4 [47.9, 70.0] (8F/142S) | 71.1 [45.8, 90.2] (8F/142S) |


## A4. Matched pairs inside one initial state (pi0.5)

Pairs = every (failed, successful) pair of replicates of one initial state (158 pairs in 79 initial states, 10 tasks). Share of pairs in which the failing rollout's running-max score up to the cutoff is higher (ties 0.5), successful rollout still running at the cutoff (length >= cutoff calls). pi0.5 re-plans every 5 env steps (step limit 500 steps = 100 calls). Cutoff q = ceil(q x 500 / 5) calls; 'S steps' = ceil(S / 5) calls (50 / 100 / 200 steps = K = 5 / 10 / 20 SmolVLA calls = 10 / 20 / 40 pi0.5 calls); the score covers the first calls x replan env steps (column 'steps'). Pair-weighted; 95 % bootstrap over initial states within task [init] and over tasks [task].



Not available for these pi0.5 episodes (n/a, not computed): stac_energy, samp_var, samp_var_cum -- they need the noise-sample rows, which the lean recording does not store.


**stac_single**

| cutoff | calls | steps | share fail higher | [init] | [task] | pairs / inits / tasks |
|---|---|---|---|---|---|---|
| q=0.05 | 5 | 25 | 0.519 | [0.431, 0.606] | [0.427, 0.586] | 158 / 79 / 10 |
| q=0.10 | 10 | 50 | 0.487 | [0.399, 0.576] | [0.354, 0.586] | 158 / 79 / 10 |
| q=0.15 | 15 | 75 | 0.513 | [0.427, 0.597] | [0.432, 0.565] | 158 / 79 / 10 |
| q=0.25 | 25 | 125 | 0.557 | [0.462, 0.647] | [0.490, 0.634] | 158 / 79 / 10 |
| q=0.35 | 35 | 175 | 0.614 | [0.519, 0.703] | [0.504, 0.766] | 158 / 79 / 10 |
| q=0.50 | 50 | 250 | 0.622 | [0.519, 0.721] | [0.507, 0.816] | 127 / 69 / 9 |
| 50 steps | 10 | 50 | 0.487 | [0.399, 0.576] | [0.354, 0.586] | 158 / 79 / 10 |
| 100 steps | 20 | 100 | 0.570 | [0.477, 0.662] | [0.479, 0.639] | 158 / 79 / 10 |
| 200 steps | 40 | 200 | 0.626 | [0.524, 0.722] | [0.500, 0.800] | 155 / 78 / 10 |


**tce**

| cutoff | calls | steps | share fail higher | [init] | [task] | pairs / inits / tasks |
|---|---|---|---|---|---|---|
| q=0.05 | 5 | 25 | 0.532 | [0.437, 0.623] | [0.432, 0.595] | 158 / 79 / 10 |
| q=0.10 | 10 | 50 | 0.570 | [0.482, 0.662] | [0.420, 0.663] | 158 / 79 / 10 |
| q=0.15 | 15 | 75 | 0.557 | [0.471, 0.647] | [0.482, 0.610] | 158 / 79 / 10 |
| q=0.25 | 25 | 125 | 0.532 | [0.446, 0.615] | [0.453, 0.634] | 158 / 79 / 10 |
| q=0.35 | 35 | 175 | 0.627 | [0.549, 0.701] | [0.529, 0.702] | 158 / 79 / 10 |
| q=0.50 | 50 | 250 | 0.591 | [0.483, 0.695] | [0.512, 0.722] | 127 / 69 / 9 |
| 50 steps | 10 | 50 | 0.570 | [0.482, 0.662] | [0.420, 0.663] | 158 / 79 / 10 |
| 100 steps | 20 | 100 | 0.538 | [0.447, 0.625] | [0.477, 0.643] | 158 / 79 / 10 |
| 200 steps | 40 | 200 | 0.594 | [0.504, 0.679] | [0.500, 0.685] | 155 / 78 / 10 |


**stac_energy**: n/a


**samp_var**: n/a


**samp_var_cum**: n/a


By failure type of the failing rollout (cell = share [init bootstrap] n pairs / inits; all windows in A4_matched_pairs.csv):

| detector | cutoff | grasp_fail | slow | lost_object | misplace | undone | carry_no_place | articulation_fail | stall | other | wrong_object |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stac_single | q=0.25 | 0.57 [0.39, 0.74] n42/25 | 0.57 [0.33, 0.78] n30/19 | 0.45 [0.19, 0.71] n22/13 | 0.70 [0.40, 0.91] n20/12 | 0.56 [0.29, 0.82] n18/10 | 0.57 [0.29, 1.00] n7/5 | 0.50 [0.50, 0.50] n6/3 | 0.33 [0.00, 0.50] n6/3 | 0.80 [0.00, 1.00] n5/4 | 0.00 [0.00, 0.00] n2/1 |
| stac_single | q=0.50 | 0.62 [0.45, 0.78] n34/22 | 0.69 [0.47, 0.86] n29/19 | 0.60 [0.30, 0.90] n15/10 | 0.65 [0.40, 0.86] n17/12 | 0.50 [0.17, 0.83] n14/9 | 0.50 [0.00, 1.00] n6/5 | 0.80 [0.00, 1.00] n5/3 | - | 0.60 [0.00, 1.00] n5/4 | 0.50 [0.50, 0.50] n2/1 |
| stac_single | 100 steps | 0.52 [0.35, 0.69] n42/25 | 0.67 [0.43, 0.87] n30/19 | 0.41 [0.18, 0.62] n22/13 | 0.80 [0.57, 0.95] n20/12 | 0.50 [0.21, 0.75] n18/10 | 0.57 [0.20, 1.00] n7/5 | 0.67 [0.50, 1.00] n6/3 | 0.33 [0.00, 0.50] n6/3 | 0.80 [0.00, 1.00] n5/4 | 0.00 [0.00, 0.00] n2/1 |
| stac_single | 200 steps | 0.69 [0.51, 0.86] n42/25 | 0.60 [0.39, 0.78] n30/19 | 0.60 [0.30, 0.85] n20/12 | 0.75 [0.50, 0.92] n20/12 | 0.56 [0.29, 0.82] n18/10 | 0.57 [0.00, 1.00] n7/5 | 0.67 [0.00, 1.00] n6/3 | 0.40 [0.00, 1.00] n5/3 | 0.60 [0.00, 1.00] n5/4 | 0.00 [0.00, 0.00] n2/1 |
| tce | q=0.25 | 0.57 [0.41, 0.73] n42/25 | 0.47 [0.25, 0.68] n30/19 | 0.68 [0.44, 0.88] n22/13 | 0.45 [0.24, 0.65] n20/12 | 0.50 [0.31, 0.69] n18/10 | 0.57 [0.00, 1.00] n7/5 | 0.50 [0.50, 0.50] n6/3 | 0.50 [0.00, 1.00] n6/3 | 0.60 [0.00, 1.00] n5/4 | 0.00 [0.00, 0.00] n2/1 |
| tce | q=0.50 | 0.44 [0.25, 0.64] n34/22 | 0.66 [0.44, 0.82] n29/19 | 0.67 [0.36, 0.93] n15/10 | 0.76 [0.50, 0.94] n17/12 | 0.64 [0.29, 0.94] n14/9 | 0.33 [0.00, 0.80] n6/5 | 0.60 [0.00, 1.00] n5/3 | - | 0.60 [0.00, 1.00] n5/4 | 0.50 [0.50, 0.50] n2/1 |
| tce | 100 steps | 0.48 [0.33, 0.65] n42/25 | 0.53 [0.32, 0.75] n30/19 | 0.82 [0.63, 0.96] n22/13 | 0.60 [0.33, 0.82] n20/12 | 0.33 [0.10, 0.57] n18/10 | 0.43 [0.00, 1.00] n7/5 | 0.67 [0.50, 1.00] n6/3 | 0.50 [0.00, 1.00] n6/3 | 0.60 [0.00, 1.00] n5/4 | 0.00 [0.00, 0.00] n2/1 |
| tce | 200 steps | 0.57 [0.38, 0.74] n42/25 | 0.60 [0.41, 0.78] n30/19 | 0.65 [0.40, 0.88] n20/12 | 0.70 [0.43, 0.90] n20/12 | 0.56 [0.43, 0.71] n18/10 | 0.43 [0.00, 0.80] n7/5 | 0.33 [0.00, 1.00] n6/3 | 0.60 [0.00, 1.00] n5/3 | 0.60 [0.00, 1.00] n5/4 | 1.00 [1.00, 1.00] n2/1 |
| stac_energy | q=0.25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| stac_energy | q=0.50 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| stac_energy | 100 steps | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| stac_energy | 200 steps | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| samp_var | q=0.25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| samp_var | q=0.50 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| samp_var | 100 steps | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| samp_var | 200 steps | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| samp_var_cum | q=0.25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| samp_var_cum | q=0.50 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| samp_var_cum | 100 steps | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| samp_var_cum | 200 steps | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |


**Event-aligned** (failing rollouts with a v3 t_event, an env step): share of matched pairs in which the failing rollout's value of the call executing at env step t_event + d (call floor((t_event + d) / 5)) is the higher one (ties 0.5), successful rollout still running at that call; d in env steps (10 steps = 1 SmolVLA call = 2 pi0.5 calls); all failure types pooled; by type in A4_event_aligned.csv with init bootstrap CIs.

| pairs | series | pairs with t_event | d=-50 | d=-40 | d=-30 | d=-20 | d=-10 | d=+0 | d=+10 | d=+20 | d=+30 | d=+40 | d=+50 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pi0.5 | tce (per call) | 97 | 0.56 n64 | 0.65 n62 | 0.62 n60 | 0.68 n56 | 0.59 n51 | 0.71 n49 | 0.81 n48 | 0.56 n45 | 0.63 n43 | 0.65 n40 | 0.59 n37 |
| pi0.5 | stac_single (cumulative) | 97 | 0.58 n64 | 0.60 n62 | 0.63 n60 | 0.57 n56 | 0.57 n51 | 0.53 n49 | 0.65 n48 | 0.69 n45 | 0.70 n43 | 0.70 n40 | 0.73 n37 |


## A5. Failure types among exact replicates (pi0.5)

Initial states with >= 2 failures among E: 36 (62 failure pairs inside an init, 6 tasks). Observed type agreement p_o = 0.355 [0.213, 0.490], expected from the task's type distribution (all E failures of the task) p_e = 0.313, kappa = 0.061 [-0.122, 0.242] (95 % bootstrap over initial states within task; as owntypes_twins.py B1 with pairs of failures inside one init).

Type pairs (count): grasp_fail/grasp_fail: 13, grasp_fail/slow: 10, grasp_fail/lost_object: 6, misplace/slow: 3, lost_object/misplace: 3, misplace/undone: 3, undone/undone: 3, stall/stall: 3, other/slow: 2, grasp_fail/undone: 2, lost_object/slow: 1, misplace/misplace: 1, carry_no_place/misplace: 1, grasp_fail/misplace: 1, misplace/other: 1, carry_no_place/undone: 1, carry_no_place/slow: 1, slow/undone: 1, carry_no_place/grasp_fail: 1, carry_no_place/other: 1, lost_object/other: 1, lost_object/undone: 1, carry_no_place/carry_no_place: 1, lost_object/lost_object: 1


|t_event difference| in env steps (10 steps = 1 SmolVLA call = 2 pi0.5 calls), median [q25, q75]: same init, any types 12.0 [3.5, 103.5] (n=27); same init, same type 7.0 [1.5, 16.0] (n=15); reference = same task and same type, different initial states 47.0 [13.0, 160.0] (n=193).


Type distribution of the failures by (n replicates, k failures of their init) (counts):

| n | k | failures | articulation_fail | carry_no_place | grasp_fail | lost_object | misplace | other | slow | stall | undone | wrong_object |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 1 | 56 | 3 | 1 | 12 | 8 | 8 | 1 | 11 | 3 | 8 | 1 |
| 3 | 2 | 46 |  | 5 | 18 | 6 | 4 | 3 | 8 |  | 2 |  |
| 3 | 3 | 39 |  | 1 | 14 | 4 | 5 | 1 | 5 | 3 | 6 |  |


k = 1 (isolated failures): 56 failures; k >= 4: 0 failures -- none yet (needs initial states with >= 4 finished exact replicates). Shares % (k=1 / k>=4): articulation_fail 5 / 0, carry_no_place 2 / 0, grasp_fail 21 / 0, lost_object 14 / 0, misplace 14 / 0, other 2 / 0, slow 20 / 0, stall 5 / 0, undone 14 / 0, wrong_object 2 / 0


## P2. Cross-policy comparison per (task, init) cell: SmolVLA / pi0.5 (campaign pi0.5 episodes)

Cells with >= 1 replicate of both policies: 500 in 10 tasks; SmolVLA replicates per cell {5: 250, 6: 250}, pi0.5 replicates per cell {3: 500}. x = SmolVLA failure fraction, y = pi0.5 failure fraction.

| task | cells | mean x | mean y | Pearson [cell bootstrap] | Spearman [cell bootstrap] | hard both / SmolVLA only / pi0.5 only / neither |
|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 0.08 | 0.07 | -0.01 [-0.12, 0.23] | 0.18 [-0.12, 0.54] | 0 / 3 / 4 / 43 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 0.03 | 0.01 | -0.05 [-0.11, -0.03] | -0.07 [-0.13, -0.03] | 0 / 1 / 0 / 49 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 0.34 | 0.05 | -0.27 [-0.42, -0.10] | -0.25 [-0.43, -0.05] | 0 / 18 / 0 / 32 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 0.54 | 0.45 | 0.19 [-0.11, 0.48] | 0.22 [-0.09, 0.51] | 15 / 14 / 8 / 13 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 0.35 | 0.09 | 0.09 [-0.17, 0.38] | 0.13 [-0.13, 0.39] | 0 / 19 / 1 / 30 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 0.62 | 0.04 | -0.01 [-0.28, 0.23] | -0.00 [-0.30, 0.28] | 1 / 33 / 1 / 15 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 0.14 | 0.04 | 0.22 [-0.07, 0.55] | 0.30 [-0.02, 0.58] | 0 / 8 / 0 / 42 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 0.44 | 0.01 | -0.19 [-0.36, -0.16] | -0.20 [-0.36, -0.17] | 0 / 25 / 0 / 25 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 0.54 | 0.13 | -0.01 [-0.35, 0.32] | -0.03 [-0.36, 0.32] | 3 / 28 / 1 / 18 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 0.10 | 0.05 | 0.01 [-0.14, 0.32] | 0.14 [-0.14, 0.51] | 0 / 5 / 2 / 43 |
| **pooled within task** | 500 | 0.32 | 0.09 | Fisher -0.00 [-0.08, 0.10] (10 tasks); centred 0.03 [-0.06, 0.13] | Fisher 0.04 [-0.04, 0.16] (10 tasks) | 19 / 154 / 17 / 310 |


Within-task coefficients undefined (fewer than 3 cells, or x or y constant inside the task, e.g. a task without any pi0.5 failure): Pearson 0, Spearman 0 of 10 tasks; the Fisher pool uses only tasks with >= 4 cells and a defined coefficient. The task-centred Pearson uses all cells (a task with constant y contributes zeros).


Mantel-Haenszel odds ratio (hard for SmolVLA x hard for pi0.5, strata = tasks, hard = failure fraction >= 0.5): 1.23 [0.52, 3.45] (cell bootstrap within task; 2000 of 2000 resamples defined).


**Cross-policy replicate reference** (same-task AUROC %, [init bootstrap], pairs inside task, ties 0.5):

- pi0.5 episodes scored by the SmolVLA failure fraction of their cell: 54.6 [47.8, 61.5] (15685 pairs, 1500 eps, 500 inits)
- SmolVLA exact-replicate episodes scored by the pi0.5 failure fraction of their cell: 50.7 [47.7, 53.8] (138782 pairs, 2750 eps, 500 inits)

**Failure-type agreement between the policies** (cells where both fail: 62; 339 (SmolVLA failure, pi0.5 failure) pairs): observed 0.322 [0.229, 0.418], expected from the two task type distributions 0.253, kappa 0.091 [-0.024, 0.206] (init bootstrap). Pairs (SmolVLA type / pi0.5 type): grasp_fail/grasp_fail: 84, grasp_fail/slow: 56, grasp_fail/lost_object: 22, grasp_fail/undone: 21, misplace/misplace: 18, grasp_fail/misplace: 18, grasp_fail/other: 13, stall/grasp_fail: 12, misplace/grasp_fail: 9, grasp_fail/carry_no_place: 7, misplace/undone: 6, stall/undone: 6, stall/misplace: 6, misplace/lost_object: 5, slow/slow: 4, carry_no_place/slow: 4, grasp_fail/stall: 4, misplace/slow: 3, slow/other: 3, slow/lost_object: 3, lost_object/grasp_fail: 3, lost_object/stall: 3, lost_object/slow: 2, lost_object/lost_object: 2, carry_no_place/grasp_fail: 2, slow/grasp_fail: 2, undone/lost_object: 2, slow/carry_no_place: 2, wrong_object/slow: 2, lost_object/undone: 1, lost_object/misplace: 1, other/grasp_fail: 1, other/slow: 1, undone/misplace: 1, stall/slow: 1, carry_no_place/misplace: 1, carry_no_place/undone: 1, misplace/carry_no_place: 1, misplace/other: 1, carry_no_place/carry_no_place: 1, wrong_object/other: 1, undone/slow: 1, slow/wrong_object: 1, misplace/stall: 1


## P3. Level table, LIBERO-10, one row per policy (same definitions)

Cells: AUROC or share % [95 % init bootstrap] (pairs; for matched pairs: pairs / inits). Task prior = in-sample task failure rate, pooled over tasks. STAC-Single same-task = running max of the cumulative chunk-overlap error up to the cutoff, all same-task (failure, success still running) pairs. Replicate reference m = 1 = A2. Matched pairs = A4 (pairs inside one initial state). Cutoffs: q x 500 steps rounded up to whole calls (SmolVLA q = 0.25: 13 calls = 130 steps, q = 0.50: 25 calls = 250 steps; pi0: 25 calls = 125 steps, 50 calls = 250 steps).

| policy | episodes used | episodes | failures | tasks | task prior pooled | STAC-Single same-task q=0.25 | replicate reference m=1 | matched STAC-Single q=0.25 | matched STAC-Single q=0.50 |
|---|---|---|---|---|---|---|---|---|---|
| SmolVLA | E (campaigns 1+2) | 2750 | 902 | 10 | 76.3 [73.3, 79.5] (1666896) | 70.9 [66.9, 74.4] (138782) | 74.0 [70.8, 76.5] (138782) | 60.7 [56.1, 65.0] (1190 / 188 inits) | 75.5 [70.8, 80.0] (815 / 151 inits) |
| pi0 | campaign | 1500 | 868 | 10 | 75.0 [72.2, 77.6] (548576) | 64.5 [61.1, 67.7] (44182) | 55.5 [52.3, 58.1] (44182) | 59.5 [54.4, 64.2] (524 / 262 inits) | 70.7 [65.0, 76.2] (351 / 185 inits) |
| pi0.5 | campaign | 1500 | 141 | 10 | 80.3 [75.6, 84.6] (191619) | 59.9 [53.9, 65.1] (15685) | 62.2 [56.8, 67.0] (15685) | 55.7 [46.2, 64.7] (158 / 79 inits) | 62.2 [51.9, 72.1] (127 / 69 inits) |


## P4. pi0 / pi0.5 comparison


## P4a. Cross-policy comparison per (task, init) cell: pi0 / pi0.5 (campaign pi0.5 episodes)

Cells with >= 1 replicate of both policies: 500 in 10 tasks; pi0 replicates per cell {3: 500}, pi0.5 replicates per cell {3: 500}. x = pi0 failure fraction, y = pi0.5 failure fraction.

| task | cells | mean x | mean y | Pearson [cell bootstrap] | Spearman [cell bootstrap] | hard both / pi0 only / pi0.5 only / neither |
|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 0.21 | 0.07 | 0.44 [0.21, 0.65] | 0.46 [0.24, 0.64] | 3 / 6 / 1 / 40 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 0.27 | 0.01 | 0.16 [0.01, 0.37] | 0.18 [0.03, 0.36] | 0 / 11 / 0 / 39 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 0.46 | 0.05 | 0.24 [0.01, 0.44] | 0.24 [0.01, 0.44] | 0 / 23 / 0 / 27 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 0.71 | 0.45 | 0.03 [-0.28, 0.33] | 0.05 [-0.26, 0.36] | 16 / 23 / 7 / 4 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 0.75 | 0.09 | 0.13 [-0.14, 0.35] | 0.11 [-0.17, 0.37] | 1 / 40 / 0 / 9 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 0.77 | 0.04 | 0.00 [-0.29, 0.22] | -0.02 [-0.31, 0.24] | 2 / 40 / 0 / 8 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 0.57 | 0.04 | 0.25 [0.07, 0.43] | 0.26 [0.06, 0.44] | 0 / 33 / 0 / 17 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 0.79 | 0.01 | -0.07 [-0.18, -0.03] | -0.10 [-0.23, -0.05] | 0 / 44 / 0 / 6 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 0.85 | 0.13 | 0.23 [0.06, 0.36] | 0.20 [-0.04, 0.40] | 4 / 41 / 0 / 5 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 0.40 | 0.05 | -0.22 [-0.39, -0.03] | -0.22 [-0.41, -0.01] | 0 / 15 / 2 / 33 |
| **pooled within task** | 500 | 0.58 | 0.09 | Fisher 0.12 [0.05, 0.21] (10 tasks); centred 0.11 [0.02, 0.19] | Fisher 0.12 [0.05, 0.21] (10 tasks) | 26 / 276 / 10 / 188 |


Within-task coefficients undefined (fewer than 3 cells, or x or y constant inside the task, e.g. a task without any pi0.5 failure): Pearson 0, Spearman 0 of 10 tasks; the Fisher pool uses only tasks with >= 4 cells and a defined coefficient. The task-centred Pearson uses all cells (a task with constant y contributes zeros).


Mantel-Haenszel odds ratio (hard for pi0 x hard for pi0.5, strata = tasks, hard = failure fraction >= 0.5): 1.16 [0.38, 3.11] (cell bootstrap within task; 2000 of 2000 resamples defined).


**Cross-policy replicate reference** (same-task AUROC %, [init bootstrap], pairs inside task, ties 0.5):

- pi0.5 episodes scored by the pi0 failure fraction of their cell: 58.3 [51.9, 64.2] (15685 pairs, 1500 eps, 500 inits)
- pi0 episodes scored by the pi0.5 failure fraction of their cell: 53.0 [50.8, 55.1] (44182 pairs, 1500 eps, 500 inits)

**Failure-type agreement between the policies** (cells where both fail: 89; 304 (pi0 failure, pi0.5 failure) pairs): observed 0.266 [0.191, 0.345], expected from the two task type distributions 0.262, kappa 0.006 [-0.084, 0.102] (init bootstrap). Pairs (pi0 type / pi0.5 type): grasp_fail/grasp_fail: 66, grasp_fail/slow: 40, grasp_fail/lost_object: 28, grasp_fail/undone: 23, grasp_fail/misplace: 22, grasp_fail/stall: 13, misplace/undone: 11, misplace/grasp_fail: 10, grasp_fail/carry_no_place: 8, other/grasp_fail: 7, lost_object/grasp_fail: 7, misplace/misplace: 6, grasp_fail/other: 6, undone/grasp_fail: 5, lost_object/lost_object: 3, lost_object/misplace: 3, lost_object/undone: 3, misplace/slow: 3, slow/slow: 3, grasp_fail/wrong_object: 3, lost_object/articulation_fail: 2, articulation_fail/articulation_fail: 2, misplace/lost_object: 2, undone/misplace: 2, slow/lost_object: 2, slow/misplace: 2, lost_object/slow: 2, lost_object/other: 2, other/slow: 2, other/undone: 2, undone/carry_no_place: 2, grasp_fail/articulation_fail: 1, misplace/articulation_fail: 1, articulation_fail/misplace: 1, undone/undone: 1, carry_no_place/slow: 1, slow/grasp_fail: 1, slow/other: 1, slow/carry_no_place: 1, other/carry_no_place: 1, wrong_object/other: 1, wrong_object/slow: 1, no_engage/lost_object: 1


### P4b. Three policies on the same 500 scenes (LIBERO-10)

| policy | episodes (replicates used) | failures | fail % | cells by replicates | pooled pairwise ICC [init] | replicate reference m=1, AUROC % [init] | source |
|---|---|---|---|---|---|---|---|
| SmolVLA | 2750 | 902 | 32.8 | {5: 250, 6: 250} | 0.479 [0.414, 0.529] | 74.0 [70.8, 76.5] (138782 pairs) | results/rep (A1, A2) |
| pi0 | 1500 | 868 | 57.9 | {3: 500} | 0.110 [0.047, 0.162] | 55.5 [52.3, 58.1] (44182 pairs) | results/rep_pi0 (campaign) |
| pi0.5 | 1500 | 141 | 9.4 | {3: 500} | 0.245 [0.136, 0.339] | 62.2 [56.8, 67.0] (15685 pairs) | this run |


SmolVLA replicates = its exact replicates E (campaigns 1 + 2, up to 5-6 per cell); pi0 and pi0.5 = every finished episode of the cell (up to 3). The ICC and the m = 1 reference are not corrected for the different numbers of replicates (both are per-pair statistics, so the number of replicates changes only their precision).


Pairwise per-cell correlations of the scene failure fractions (task-centred Pearson and Fisher-pooled Spearman within task, cell bootstrap within task):

| x policy | y policy | cells | task-centred Pearson | Spearman (Fisher, within task) | y eps scored by x fraction, AUROC % | x eps scored by y fraction, AUROC % | source |
|---|---|---|---|---|---|---|---|
| SmolVLA | pi0 | 500 | 0.14 [0.06, 0.22] | 0.19 [0.11, 0.27] | 55.7 [52.7, 58.6] (44182 pairs, 1500 eps, 500 inits) | 58.0 [53.9, 62.0] (138782 pairs, 2750 eps, 500 inits) | = results/rep_pi0 P2 (recomputed here, identical) |
| SmolVLA | pi0.5 | 500 | 0.03 [-0.06, 0.13] | 0.04 [-0.04, 0.16] | 54.6 [47.8, 61.5] (15685 pairs, 1500 eps, 500 inits) | 50.7 [47.7, 53.8] (138782 pairs, 2750 eps, 500 inits) | this run (P2) |
| pi0 | pi0.5 | 500 | 0.11 [0.02, 0.19] | 0.12 [0.05, 0.21] | 58.3 [51.9, 64.2] (15685 pairs, 1500 eps, 500 inits) | 53.0 [50.8, 55.1] (44182 pairs, 1500 eps, 500 inits) | this run (P4a) |


## Problems

Sections that could not be computed on the current data: none.


Files: results/rep_pi05_s012/summary.md; csv: results/rep_pi05_s012/campaign_F_failures_per_task.csv, results/rep_pi05_s012/campaign_F_k_vs_binomial.csv, results/rep_pi05_s012/campaign_A1_icc.csv, results/rep_pi05_s012/campaign_A1_k_distribution.csv, results/rep_pi05_s012/campaign_A1_betabinom_fits.csv, results/rep_pi05_s012/campaign_A2_reference_auroc.csv, results/rep_pi05_s012/campaign_A2_oracle_ceiling.csv, results/rep_pi05_s012/campaign_A4_matched_pairs.csv, results/rep_pi05_s012/campaign_A4_event_aligned.csv, results/rep_pi05_s012/campaign_A5_types.csv, results/rep_pi05_s012/campaign_P2_cells.csv, results/rep_pi05_s012/campaign_P2_correlation.csv, results/rep_pi05_s012/campaign_P2_cross_reference.csv, results/rep_pi05_s012/campaign_P2_type_agreement.csv, results/rep_pi05_s012/campaign_P3_level_table.csv, results/rep_pi05_s012/campaign_P4_cells.csv, results/rep_pi05_s012/campaign_P4_correlation.csv, results/rep_pi05_s012/campaign_P4_cross_reference.csv, results/rep_pi05_s012/campaign_P4_type_agreement.csv, results/rep_pi05_s012/campaign_P4_three_policies.csv; results/rep_pi05_s012/fig/k_distribution_<group>.png/.pdf (when >= 2 replicates exist); episodes.csv, calls.npz, labels.jsonl, dataset_checks.json, labels_checks.json. Analysis time 16 s.
