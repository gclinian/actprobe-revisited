# Replicate rollouts of a second policy (pi0) on LIBERO-10 and the SmolVLA / pi0 comparison

Built 2026-11-21 14:00 by `bash scripts/rep_pi0_pipeline.sh` (rep_pi0_dataset.py, rep_pi0_labels.py, rep_pi0_analysis.py; 2000 bootstrap resamples). **Complete data: 1,500 pi0 episodes (500 scenes x 3 noise seeds).** Main group 'campaign' = data/pi0_nominal/campaign3b (lean recording) + campaign3b_rerun_b* (re-runs of lost episodes). The earlier six-row campaign3 ('campaign3_sixrow') and the validation batches ('validation') are never pooled into the main numbers; they enter only the side table at the end as extra replicates (pi0 is not bit-reproducible and the lean mode draws different noise after the first call).

## Data status

- pi0 c3b (data/pi0_nominal/campaign3b, group campaign): 1500 finished of 1500 planned, crashed 0, per noise seed {'0': 500, '1': 500, '2': 500}.
- pi0 val (data/pi0_nominal/_validate, group validation): 20 finished of 20 planned, crashed 0, per noise seed {'0': 20}.
- pi0 valrerun (data/pi0_nominal/_validate_rerun, group validation): 2 finished of 2 planned, crashed 0, per noise seed {'0': 2}.
- pi0 replicates per cell (cells x number of finished episodes), per group: {'campaign': {'3': 500}, 'validation': {'1': 18, '2': 2}}.
- Recording per source: {'c3b': {'lean/2 rows': 1500}, 'val': {'full/6 rows': 20}, 'valrerun': {'full/6 rows': 2}}; main-group keys finished more than once: 0; campaign3b lost episodes: crashed_keys.txt not present.
- SmolVLA side = results/rep/ as built 2026-11-20 07:31:05: 3000 LIBERO-10 episodes (seed 0: 500, seed 1: 500, seed 2: 500, seed 3: 500, seed 4: 500, seed 5: 500); exact replicates per cell {5: 250, 6: 250}. Re-run `bash scripts/rep_pipeline.sh` first to refresh it (or `bash scripts/rep_pi0_pipeline.sh --with-smolvla`).

Checks passed: scripts/rep_features.py chunk_scores with r = 10 is bit-identical to ownaudit_extra.feats on 20 SmolVLA episodes; all 1522 pi0 episodes have meta replan 5, call_t every 5 steps, n_calls = ceil(T / 5) and 100 calls for every failure; init-state md5 and fixture positions equal the SmolVLA campaign-1 seed-0 episode of the same cell in 1522 of 1522 (object positions after the first env step: max diff 0 m). Labeller (unchanged v3, replay of the logged simulator states): 1522 episodes, label success = record success in all, 23 step(s) in 22 episode(s) where the replayed goal predicates disagree with the logged success flag, 0 predicate errors, min touch agreement 0.971. Deadlines from the policy's own successes per group ({'campaign': {'KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok': 118, 'KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_': 109, 'KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t': 81, 'KITCHEN_SCENE8_put_both_moka_pots_on_the_stove': 43, 'LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an': 37, 'LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an': 34, 'LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box': 65, 'LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left': 32, 'LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat': 23, 'STUDY_SCENE1_pick_up_the_book_and_place_it_in_th': 90}, 'validation': {'KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok': 2, 'KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_': 1, 'KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t': 0, 'KITCHEN_SCENE8_put_both_moka_pots_on_the_stove': 1, 'LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an': 0, 'LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an': 0, 'LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box': 0, 'LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left': 1, 'LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat': 1, 'STUDY_SCENE1_pick_up_the_book_and_place_it_in_th': 2}}); labelling with the SmolVLA campaign-1 deadlines instead changes 0 of 1522 types ({}).

**Call-rate dependence of the labeller.** It works on env steps only (replayed simulator states, per-step object positions / contacts / gripper command). Recomputing every pi0 timeline and label with the record's n_calls doubled changes only ['n_calls', 'timeline.n_calls'] (counts {'n_calls': 1522, 'timeline.n_calls': 1522}), i.e. the pass-through call count. t_event, t_fail, t_success, t_first_anomaly and all timeline steps are env steps (0..T-1) for both policies; the event CALL is policy-specific: t_event_call = floor(t_event / 5) for pi0 (stored in labels.jsonl), floor(t_event / 10) for SmolVLA. Indirectly policy-dependent (not call-rate): deadlines of deadline-based t_fail and the grasp radius R_near come from the policy's own successful episodes.

**Scores for pi0** (scripts/rep_features.py, r = 5, chunk H = 50, real action units): tce_k = mean over 45 x 7 of (C_{k-1}[0, 5:50] - C_k[0, 0:45])^2 (SmolVLA: 40 x 7, steps 10:50 vs 0:40); stac_single = cumulative sum of tce over calls (STAC-Single); stac_energy = cumulative energy distance between the 5 same-instruction samples of call k-1 (steps 5:50) and of call k (steps 0:45); samp_var = sample variance over the 5 same-instruction rows averaged over the 50 x 7 chunk; samp_var_cum = its cumulative sum. LEAN recording (campaign3b): only rows 0 (requested instruction, executed) and 1 (empty instruction) are stored, so only tce, stac_single, acm and instr_gap are computable; stac_energy, stac_multi, samp_var and samp_var_cum are n/a for pi0 (shown as n/a, never as zeros). pi0 makes 100 calls per 500 steps (SmolVLA 50), so cumulative scores are not on a common scale between policies; every statistic compares rollouts of the same policy. Windows: fractions q of the step limit (SmolVLA ceil(50 q) calls, pi0 ceil(100 q) calls) and fixed env-step windows 50 / 100 / 200 steps (= K = 5 / 10 / 20 SmolVLA calls = 10 / 20 / 40 pi0 calls); tables give both calls and steps.


# Group 'campaign' (1500 pi0 episodes)

pi0 replicates per cell: {3: 500} (cells x finished episodes); failures 868 / 1500; seeds {0: 500, 1: 500, 2: 500}; sources {'c3b': 1500}; recording {'lean': 1500}; scores available for every episode: stac_single, tce.


## P1. Replicate statistics for pi0 (campaign)

## A1. Outcome repeatability among exact replicates (pi0)

Initial states with >= 2 finished exact replicates only; task rate = failure rate over those episodes. Pairwise ICC = sum over all within-init pairs of c_j c_k / sum over pairs of (c_j^2 + c_k^2)/2, c = y - task rate (= ownaudit_repeat.py / lead_check_twins.py for 2 replicates; inits with more replicates carry more pairs). ANOVA ICC = one-way random effects (MSB - MSW) / (MSB + (n0 - 1) MSW) per task; pooled = sums of squares and df pooled over tasks with task means removed (tasks with rate 0 or 1 left out). CI: 95 % bootstrap over initial states within task [init]; pooled also over tasks [task].

| task | fixtures | inits (n>=2) | episodes | failures | fail % | pairwise ICC | [init] | [task] | ANOVA ICC | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | shifted | 50 | 150 | 32 | 21.3 | 0.086 | [-0.052, 0.206] |  | 0.094 | [-0.046, 0.214] |  |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | shifted | 50 | 150 | 41 | 27.3 | 0.127 | [-0.058, 0.309] |  | 0.135 | [-0.052, 0.316] |  |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | shifted | 50 | 150 | 69 | 46.0 | 0.249 | [0.066, 0.426] |  | 0.256 | [0.073, 0.433] |  |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | shifted | 50 | 150 | 107 | 71.3 | 0.087 | [-0.091, 0.262] |  | 0.094 | [-0.085, 0.269] |  |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | exact | 50 | 150 | 113 | 75.3 | 0.139 | [-0.054, 0.342] |  | 0.146 | [-0.048, 0.350] |  |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | exact | 50 | 150 | 116 | 77.3 | 0.087 | [-0.084, 0.255] |  | 0.094 | [-0.078, 0.262] |  |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | exact | 50 | 150 | 85 | 56.7 | 0.077 | [-0.104, 0.250] |  | 0.084 | [-0.098, 0.258] |  |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | exact | 50 | 150 | 118 | 78.7 | 0.047 | [-0.133, 0.228] |  | 0.054 | [-0.127, 0.236] |  |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | exact | 50 | 150 | 127 | 84.7 | 0.076 | [-0.069, 0.206] |  | 0.083 | [-0.062, 0.214] |  |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | shifted | 50 | 150 | 60 | 40.0 | 0.083 | [-0.111, 0.274] |  | 0.091 | [-0.105, 0.281] |  |
| **pooled within task** | - | 500 | 1500 | 868 | 57.9 | 0.110 | [0.047, 0.162] | [0.080, 0.152] | 0.118 | [0.054, 0.169] | [0.084, 0.156] |


By task group (exact = 5 LIVING_ROOM tasks without movable fixtures; shifted = 4 KITCHEN + STUDY_SCENE1, which have fixtures; for pi0 every replicate of a cell has the same scene in both groups):

| group | inits | episodes | pairwise ICC | [init] | ANOVA ICC | [init] |
|---|---|---|---|---|---|---|
| exact | 250 | 750 | 0.086 | [-0.002, 0.160] | 0.093 | [0.005, 0.167] |
| shifted | 250 | 750 | 0.132 | [0.042, 0.204] | 0.139 | [0.049, 0.211] |


### k = failures among the available exact replicates of an initial state

Observed number of initial states with k = 0 / 1 / ... / n failures, against the expectation (summed over the same initial states) under (i) independence = Binomial(n, task rate), (ii) beta-binomial fitted per task (MLE of mean and ICC rho), (iii) beta-binomial with one common rho and a mean per task (joint MLE). Tasks without any failure or without any success among these episodes are degenerate: their expectation is the binomial one under every model.

| scope | n replicates | inits | observed k=0/1/.. | binomial | beta-binomial per task | beta-binomial common rho |
|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 3 | 50 | 27 / 14 / 9 / 0 | 24.3 / 19.8 / 5.4 / 0.5 | 26.3 / 16.6 / 6.0 / 1.1 | 26.4 / 16.4 / 6.0 / 1.2 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 3 | 50 | 22 / 17 / 9 / 2 | 19.2 / 21.6 / 8.1 / 1.0 | 21.9 / 17.5 / 8.4 / 2.2 | 21.5 / 18.1 / 8.4 / 2.0 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 3 | 50 | 13 / 14 / 14 / 9 | 7.9 / 20.1 / 17.1 / 4.9 | 12.8 / 14.7 / 13.3 / 9.2 | 10.1 / 17.7 / 15.5 / 6.7 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 3 | 50 | 2 / 9 / 19 / 20 | 1.2 / 8.8 / 21.9 / 18.1 | 2.0 / 9.0 / 19.0 / 20.0 | 2.2 / 9.0 / 18.4 / 20.4 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 3 | 50 | 2 / 7 / 17 / 24 | 0.8 / 6.9 / 21.0 / 21.4 | 1.9 / 7.4 / 16.6 / 24.1 | 1.6 / 7.3 / 17.4 / 23.7 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 3 | 50 | 1 / 7 / 17 / 25 | 0.6 / 6.0 / 20.3 / 23.1 | 1.2 / 6.5 / 17.4 / 24.9 | 1.3 / 6.6 / 16.9 / 25.2 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 3 | 50 | 7 / 10 / 24 / 9 | 4.1 / 16.0 / 20.9 / 9.1 | 5.3 / 15.1 / 19.0 / 10.6 | 5.9 / 14.7 / 18.1 / 11.3 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 3 | 50 | 1 / 5 / 19 / 25 | 0.5 / 5.4 / 19.8 / 24.3 | 0.7 / 5.7 / 18.3 / 25.2 | 1.2 / 6.2 / 16.5 / 26.1 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 3 | 50 | 0 / 5 / 13 / 32 | 0.2 / 3.0 / 16.5 / 30.3 | 0.5 / 3.7 / 14.1 / 31.7 | 0.6 / 3.9 / 13.5 / 32.0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 3 | 50 | 11 / 24 / 9 / 6 | 10.8 / 21.6 / 14.4 / 3.2 | 12.5 / 19.4 / 13.8 / 4.4 | 13.0 / 18.6 / 13.5 / 4.9 |
| **pooled** | 3 | 500 | 86 / 112 / 150 / 152 | 69.4 / 129.1 / 165.4 / 136.0 | 85.0 / 115.6 / 146.0 / 153.4 | 84.0 / 118.4 / 144.3 / 153.4 |


Beta-binomial fits: common rho = 0.109 (10 non-degenerate tasks). Log-likelihood over the 500 initial states with n >= 2 (non-degenerate tasks; degenerate tasks contribute 0 to all): binomial -580.9 (10 parameters), beta-binomial per task -571.3 (20), common rho -573.1 (11); AIC binomial 1181.9, per task 1182.7, common 1168.1.

| task | task rate | BB mu (per task) | BB rho (per task) | BB mu (common rho) |
|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 0.213 | 0.213 | 0.101 | 0.213 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 0.273 | 0.273 | 0.129 | 0.272 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 0.460 | 0.459 | 0.249 | 0.459 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 0.713 | 0.713 | 0.087 | 0.713 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 0.753 | 0.753 | 0.137 | 0.754 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 0.773 | 0.773 | 0.089 | 0.773 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 0.567 | 0.566 | 0.074 | 0.565 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 0.787 | 0.787 | 0.044 | 0.784 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 0.847 | 0.847 | 0.086 | 0.846 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 0.400 | 0.400 | 0.079 | 0.401 |


## A2. Replicate reference as a pre-execution predictor (pi0)

Score of an episode of E = failure fraction of m OTHER exact replicates of its initial state. For m below the number of available others the AUROC is the exact average over all m-subsets (subset drawn independently per episode; computed from the hypergeometric distribution of the score, no sampling). Only episodes whose initial state has >= m + 1 finished exact replicates enter the m row. Same-task AUROC (failure vs success of the same task, any initial state, ties 0.5), pair-weighted over tasks; 95 % bootstrap over initial states within task [init] and over tasks [task]. Identity for 2 replicates: AUROC(m = 1) = 0.5 + ICC/2.

| score | episodes | inits | tasks with pairs | same-task pairs | AUROC % | [init] | [task] |
|---|---|---|---|---|---|---|---|
| E, m = 1 | 1500 | 500 | 10 | 44182 | 55.5 | [52.3, 58.1] | [53.8, 58.9] |
| E, m = 2 | 1500 | 500 | 10 | 44182 | 58.4 | [53.5, 61.9] | [55.4, 62.9] |


Check: 0.5 + pooled pairwise ICC / 2 = 55.5 % (equals the m = 1 row only for a balanced design with 2 replicates per initial state).


**Oracle ceiling** = same-task AUROC of the TRUE per-init failure probability p_i if p_i ~ Beta (fitted beta-binomial of A1), pair-weighted over tasks with the observed failure x success counts (as lead_level1_ceiling.py; no CI):

- per-task beta-binomial: 70.4 % (weight 44182 pairs; per task: KITCHEN_SCENE3_turn_on 71.6, KITCHEN_SCENE4_put_the 72.6, KITCHEN_SCENE6_put_the 78.8, KITCHEN_SCENE8_put_bot 68.4, LIVING_ROOM_SCENE1_put 73.9, LIVING_ROOM_SCENE2_put 69.9, LIVING_ROOM_SCENE2_put 65.6, LIVING_ROOM_SCENE5_put 64.4, LIVING_ROOM_SCENE6_put 72.3, STUDY_SCENE1_pick_up_t 66.3)
- common-rho beta-binomial: 70.8 % (weight 44182 pairs; per task: KITCHEN_SCENE3_turn_on 72.4, KITCHEN_SCENE4_put_the 70.9, KITCHEN_SCENE6_put_the 68.9, KITCHEN_SCENE8_put_bot 70.6, LIVING_ROOM_SCENE1_put 71.5, LIVING_ROOM_SCENE2_put 71.9, LIVING_ROOM_SCENE2_put 69.0, LIVING_ROOM_SCENE5_put 72.3, LIVING_ROOM_SCENE6_put 74.8, STUDY_SCENE1_pick_up_t 69.2)
- moments (task rate, pooled pairwise ICC): 70.9 % (weight 44182 pairs; per task: KITCHEN_SCENE3_turn_on 72.5, KITCHEN_SCENE4_put_the 71.0, KITCHEN_SCENE6_put_the 69.0, KITCHEN_SCENE8_put_bot 70.7, LIVING_ROOM_SCENE1_put 71.6, LIVING_ROOM_SCENE2_put 72.1, LIVING_ROOM_SCENE2_put 69.1, LIVING_ROOM_SCENE5_put 72.5, LIVING_ROOM_SCENE6_put 74.9, STUDY_SCENE1_pick_up_t 69.3)

(numerical integration vs Monte Carlo, 200,000 draws, largest difference over all tasks and models: 0.6913 vs 0.6888)


Per task (AUROC % [init bootstrap] (failures / successes)):

| task | m = 1 | m = 2 |
|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 54.3 [47.4, 60.3] (32F/118S) | 60.3 [46.6, 71.7] (32F/118S) |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 56.4 [47.1, 65.4] (41F/109S) | 60.0 [45.7, 72.1] (41F/109S) |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 62.4 [53.3, 71.3] (69F/81S) | 67.2 [54.9, 77.8] (69F/81S) |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 54.4 [45.4, 63.1] (107F/43S) | 56.7 [42.7, 68.8] (107F/43S) |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 56.9 [47.3, 67.1] (113F/37S) | 60.2 [45.4, 73.0] (113F/37S) |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 54.4 [45.8, 62.7] (116F/34S) | 57.4 [42.5, 69.6] (116F/34S) |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 53.8 [44.8, 62.5] (85F/65S) | 54.7 [40.8, 66.6] (85F/65S) |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 52.3 [43.3, 61.4] (118F/32S) | 52.9 [37.4, 66.6] (118F/32S) |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 53.8 [46.6, 60.3] (127F/23S) | 58.7 [44.1, 71.7] (127F/23S) |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 54.2 [44.4, 63.7] (60F/90S) | 54.8 [39.8, 68.0] (60F/90S) |


## A4. Matched pairs inside one initial state (pi0)

Pairs = every (failed, successful) pair of replicates of one initial state (524 pairs in 262 initial states, 10 tasks). Share of pairs in which the failing rollout's running-max score up to the cutoff is higher (ties 0.5), successful rollout still running at the cutoff (length >= cutoff calls). pi0 re-plans every 5 env steps (step limit 500 steps = 100 calls). Cutoff q = ceil(q x 500 / 5) calls; 'S steps' = ceil(S / 5) calls (50 / 100 / 200 steps = K = 5 / 10 / 20 SmolVLA calls = 10 / 20 / 40 pi0 calls); the score covers the first calls x replan env steps (column 'steps'). Pair-weighted; 95 % bootstrap over initial states within task [init] and over tasks [task].



Not available for these pi0 episodes (n/a, not computed): stac_energy, samp_var, samp_var_cum -- they need the noise-sample rows, which the lean recording does not store.


**stac_single**

| cutoff | calls | steps | share fail higher | [init] | [task] | pairs / inits / tasks |
|---|---|---|---|---|---|---|
| q=0.05 | 5 | 25 | 0.502 | [0.455, 0.549] | [0.477, 0.528] | 524 / 262 / 10 |
| q=0.10 | 10 | 50 | 0.492 | [0.442, 0.544] | [0.458, 0.532] | 524 / 262 / 10 |
| q=0.15 | 15 | 75 | 0.538 | [0.490, 0.585] | [0.504, 0.569] | 524 / 262 / 10 |
| q=0.25 | 25 | 125 | 0.595 | [0.544, 0.642] | [0.517, 0.672] | 524 / 262 / 10 |
| q=0.35 | 35 | 175 | 0.659 | [0.609, 0.704] | [0.590, 0.723] | 513 / 259 / 10 |
| q=0.50 | 50 | 250 | 0.707 | [0.650, 0.762] | [0.614, 0.779] | 351 / 185 / 10 |
| 50 steps | 10 | 50 | 0.492 | [0.442, 0.544] | [0.458, 0.532] | 524 / 262 / 10 |
| 100 steps | 20 | 100 | 0.574 | [0.528, 0.622] | [0.500, 0.640] | 524 / 262 / 10 |
| 200 steps | 40 | 200 | 0.648 | [0.597, 0.695] | [0.573, 0.724] | 486 / 250 / 10 |


**tce**

| cutoff | calls | steps | share fail higher | [init] | [task] | pairs / inits / tasks |
|---|---|---|---|---|---|---|
| q=0.05 | 5 | 25 | 0.504 | [0.456, 0.551] | [0.480, 0.530] | 524 / 262 / 10 |
| q=0.10 | 10 | 50 | 0.506 | [0.458, 0.556] | [0.467, 0.549] | 524 / 262 / 10 |
| q=0.15 | 15 | 75 | 0.534 | [0.487, 0.581] | [0.506, 0.561] | 524 / 262 / 10 |
| q=0.25 | 25 | 125 | 0.597 | [0.551, 0.645] | [0.550, 0.646] | 524 / 262 / 10 |
| q=0.35 | 35 | 175 | 0.618 | [0.568, 0.667] | [0.565, 0.672] | 513 / 259 / 10 |
| q=0.50 | 50 | 250 | 0.704 | [0.649, 0.758] | [0.596, 0.792] | 351 / 185 / 10 |
| 50 steps | 10 | 50 | 0.506 | [0.458, 0.556] | [0.467, 0.549] | 524 / 262 / 10 |
| 100 steps | 20 | 100 | 0.546 | [0.498, 0.596] | [0.490, 0.600] | 524 / 262 / 10 |
| 200 steps | 40 | 200 | 0.623 | [0.576, 0.673] | [0.547, 0.694] | 486 / 250 / 10 |


**stac_energy**: n/a


**samp_var**: n/a


**samp_var_cum**: n/a


By failure type of the failing rollout (cell = share [init bootstrap] n pairs / inits; all windows in A4_matched_pairs.csv):

| detector | cutoff | grasp_fail | misplace | lost_object | articulation_fail | other | undone | slow | carry_no_place | wrong_object | no_engage | stall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| stac_single | q=0.25 | 0.69 [0.62, 0.75] n301/182 | 0.34 [0.23, 0.46] n58/39 | 0.55 [0.40, 0.69] n51/36 | 0.49 [0.30, 0.66] n39/21 | 0.59 [0.43, 0.77] n27/17 | 0.29 [0.06, 0.50] n14/11 | 0.57 [0.29, 0.91] n14/12 | 0.22 [0.00, 0.75] n9/6 | 0.80 [0.33, 1.00] n5/5 | 0.67 [0.00, 1.00] n3/3 | 0.67 [0.00, 1.00] n3/2 |
| stac_single | q=0.50 | 0.79 [0.72, 0.85] n200/126 | 0.45 [0.27, 0.63] n33/23 | 0.79 [0.64, 0.92] n38/31 | 0.53 [0.29, 0.81] n17/11 | 0.40 [0.21, 0.61] n25/16 | 0.50 [0.26, 0.77] n14/11 | 0.77 [0.50, 1.00] n13/12 | 1.00 [1.00, 1.00] n2/2 | 0.80 [0.33, 1.00] n5/5 | 0.67 [0.00, 1.00] n3/3 | 1.00 [1.00, 1.00] n1/1 |
| stac_single | 100 steps | 0.64 [0.58, 0.69] n301/182 | 0.38 [0.26, 0.50] n58/39 | 0.51 [0.36, 0.65] n51/36 | 0.54 [0.35, 0.71] n39/21 | 0.59 [0.40, 0.80] n27/17 | 0.50 [0.20, 0.78] n14/11 | 0.50 [0.22, 0.83] n14/12 | 0.22 [0.00, 0.75] n9/6 | 0.80 [0.33, 1.00] n5/5 | 0.67 [0.00, 1.00] n3/3 | 0.67 [0.00, 1.00] n3/2 |
| stac_single | 200 steps | 0.69 [0.63, 0.75] n275/172 | 0.54 [0.38, 0.68] n56/39 | 0.77 [0.62, 0.89] n47/35 | 0.54 [0.35, 0.72] n39/21 | 0.52 [0.34, 0.72] n27/17 | 0.21 [0.00, 0.45] n14/11 | 0.71 [0.41, 1.00] n14/12 | 0.60 [0.00, 1.00] n5/4 | 0.80 [0.33, 1.00] n5/5 | 0.67 [0.00, 1.00] n3/3 | 1.00 [1.00, 1.00] n1/1 |
| tce | q=0.25 | 0.65 [0.59, 0.71] n301/182 | 0.52 [0.38, 0.66] n58/39 | 0.47 [0.33, 0.60] n51/36 | 0.51 [0.31, 0.69] n39/21 | 0.56 [0.35, 0.77] n27/17 | 0.43 [0.18, 0.67] n14/11 | 0.71 [0.46, 1.00] n14/12 | 0.33 [0.00, 1.00] n9/6 | 0.40 [0.00, 1.00] n5/5 | 1.00 [1.00, 1.00] n3/3 | 1.00 [1.00, 1.00] n3/2 |
| tce | q=0.50 | 0.76 [0.69, 0.83] n200/126 | 0.45 [0.27, 0.63] n33/23 | 0.79 [0.66, 0.92] n38/31 | 0.71 [0.50, 0.91] n17/11 | 0.48 [0.28, 0.69] n25/16 | 0.50 [0.21, 0.83] n14/11 | 0.77 [0.50, 1.00] n13/12 | 0.50 [0.00, 1.00] n2/2 | 1.00 [1.00, 1.00] n5/5 | 0.67 [0.00, 1.00] n3/3 | 1.00 [1.00, 1.00] n1/1 |
| tce | 100 steps | 0.60 [0.54, 0.66] n301/182 | 0.43 [0.31, 0.57] n58/39 | 0.41 [0.26, 0.55] n51/36 | 0.51 [0.32, 0.69] n39/21 | 0.59 [0.38, 0.80] n27/17 | 0.50 [0.20, 0.78] n14/11 | 0.50 [0.25, 0.77] n14/12 | 0.22 [0.00, 0.75] n9/6 | 0.40 [0.00, 1.00] n5/5 | 1.00 [1.00, 1.00] n3/3 | 1.00 [1.00, 1.00] n3/2 |
| tce | 200 steps | 0.64 [0.58, 0.71] n275/172 | 0.54 [0.40, 0.68] n56/39 | 0.77 [0.64, 0.88] n47/35 | 0.59 [0.41, 0.76] n39/21 | 0.52 [0.33, 0.72] n27/17 | 0.29 [0.06, 0.55] n14/11 | 0.71 [0.46, 1.00] n14/12 | 0.40 [0.00, 1.00] n5/4 | 0.80 [0.33, 1.00] n5/5 | 0.67 [0.00, 1.00] n3/3 | 1.00 [1.00, 1.00] n1/1 |
| stac_energy | q=0.25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| stac_energy | q=0.50 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| stac_energy | 100 steps | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| stac_energy | 200 steps | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| samp_var | q=0.25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| samp_var | q=0.50 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| samp_var | 100 steps | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| samp_var | 200 steps | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| samp_var_cum | q=0.25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| samp_var_cum | q=0.50 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| samp_var_cum | 100 steps | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| samp_var_cum | 200 steps | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |


**Event-aligned** (failing rollouts with a v3 t_event, an env step): share of matched pairs in which the failing rollout's value of the call executing at env step t_event + d (call floor((t_event + d) / 5)) is the higher one (ties 0.5), successful rollout still running at that call; d in env steps (10 steps = 1 SmolVLA call = 2 pi0 calls); all failure types pooled; by type in A4_event_aligned.csv with init bootstrap CIs.

| pairs | series | pairs with t_event | d=-50 | d=-40 | d=-30 | d=-20 | d=-10 | d=+0 | d=+10 | d=+20 | d=+30 | d=+40 | d=+50 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pi0 | tce (per call) | 423 | 0.55 n374 | 0.59 n378 | 0.57 n372 | 0.55 n371 | 0.54 n366 | 0.63 n361 | 0.54 n355 | 0.57 n350 | 0.61 n337 | 0.59 n327 | 0.56 n318 |
| pi0 | stac_single (cumulative) | 423 | 0.53 n374 | 0.59 n378 | 0.59 n372 | 0.56 n371 | 0.56 n366 | 0.60 n361 | 0.65 n355 | 0.68 n350 | 0.71 n337 | 0.72 n327 | 0.73 n318 |


## A5. Failure types among exact replicates (pi0)

Initial states with >= 2 failures among E: 302 (606 failure pairs inside an init, 10 tasks). Observed type agreement p_o = 0.622 [0.574, 0.668], expected from the task's type distribution (all E failures of the task) p_e = 0.513, kappa = 0.224 [0.129, 0.312] (95 % bootstrap over initial states within task; as owntypes_twins.py B1 with pairs of failures inside one init).

Type pairs (count): grasp_fail/grasp_fail: 299, grasp_fail/misplace: 75, misplace/misplace: 57, grasp_fail/other: 37, grasp_fail/lost_object: 31, grasp_fail/slow: 16, grasp_fail/undone: 11, carry_no_place/grasp_fail: 7, other/other: 7, grasp_fail/wrong_object: 7, articulation_fail/articulation_fail: 6, lost_object/lost_object: 6, lost_object/misplace: 6, misplace/other: 5, lost_object/other: 5, articulation_fail/grasp_fail: 4, grasp_fail/stall: 4, misplace/slow: 3, grasp_fail/no_engage: 3, lost_object/wrong_object: 2, misplace/undone: 2, articulation_fail/lost_object: 1, articulation_fail/misplace: 1, carry_no_place/misplace: 1, articulation_fail/carry_no_place: 1, carry_no_place/other: 1, carry_no_place/slow: 1, other/undone: 1, undone/undone: 1, lost_object/stall: 1, carry_no_place/lost_object: 1, carry_no_place/stall: 1, misplace/stall: 1, carry_no_place/carry_no_place: 1


|t_event difference| in env steps (10 steps = 1 SmolVLA call = 2 pi0 calls), median [q25, q75]: same init, any types 50.5 [12.2, 128.2] (n=490); same init, same type 26.0 [8.0, 96.0] (n=353); reference = same task and same type, different initial states 52.0 [14.0, 139.0] (n=19996).


Type distribution of the failures by (n replicates, k failures of their init) (counts):

| n | k | failures | articulation_fail | carry_no_place | grasp_fail | lost_object | misplace | no_engage | other | slow | stall | undone | wrong_object |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 1 | 112 | 12 | 3 | 58 | 14 | 11 |  | 8 | 2 | 1 | 3 |  |
| 3 | 2 | 300 | 15 | 3 | 185 | 23 | 36 | 3 | 11 | 10 | 1 | 8 | 5 |
| 3 | 3 | 456 | 2 | 6 | 304 | 18 | 86 |  | 26 | 5 | 3 | 4 | 2 |


k = 1 (isolated failures): 112 failures; k >= 4: 0 failures -- none yet (needs initial states with >= 4 finished exact replicates). Shares % (k=1 / k>=4): articulation_fail 11 / 0, carry_no_place 3 / 0, grasp_fail 52 / 0, lost_object 12 / 0, misplace 10 / 0, no_engage 0 / 0, other 7 / 0, slow 2 / 0, stall 1 / 0, undone 3 / 0, wrong_object 0 / 0


## P2. Cross-policy comparison per (task, init) cell (campaign pi0 episodes)

Cells with >= 1 replicate of both policies: 500 in 10 tasks; SmolVLA replicates per cell {5: 250, 6: 250}, pi0 replicates per cell {3: 500}. x = SmolVLA failure fraction, y = pi0 failure fraction.

| task | cells | mean x | mean y | Pearson [cell bootstrap] | Spearman [cell bootstrap] | hard both / SmolVLA only / pi0 only / neither |
|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 0.08 | 0.21 | 0.14 [-0.00, 0.30] | 0.22 [-0.02, 0.46] | 0 / 3 / 9 / 38 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 0.03 | 0.27 | 0.13 [0.02, 0.39] | 0.26 [0.07, 0.44] | 0 / 1 / 11 / 38 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 0.34 | 0.46 | -0.18 [-0.43, 0.08] | -0.15 [-0.41, 0.13] | 7 / 11 / 16 / 16 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 0.54 | 0.71 | 0.19 [-0.09, 0.47] | 0.16 [-0.13, 0.45] | 26 / 3 / 13 / 8 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 0.35 | 0.75 | 0.17 [-0.12, 0.42] | 0.18 [-0.12, 0.44] | 16 / 3 / 25 / 6 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 0.62 | 0.77 | 0.29 [0.03, 0.54] | 0.31 [0.03, 0.55] | 30 / 4 / 12 / 4 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 0.14 | 0.57 | 0.30 [0.12, 0.49] | 0.34 [0.11, 0.55] | 7 / 1 / 26 / 16 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 0.44 | 0.79 | 0.34 [0.11, 0.54] | 0.33 [0.08, 0.56] | 24 / 1 / 20 / 5 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 0.54 | 0.85 | 0.07 [-0.21, 0.35] | 0.08 [-0.20, 0.36] | 28 / 3 / 17 / 2 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 0.10 | 0.40 | 0.14 [-0.10, 0.40] | 0.11 [-0.11, 0.32] | 2 / 3 / 13 / 32 |
| **pooled within task** | 500 | 0.32 | 0.58 | Fisher 0.16 [0.09, 0.24] (10 tasks); centred 0.14 [0.06, 0.22] | Fisher 0.19 [0.11, 0.27] (10 tasks) | 140 / 33 / 162 / 165 |


Mantel-Haenszel odds ratio (hard for SmolVLA x hard for pi0, strata = tasks, hard = failure fraction >= 0.5): 1.73 [1.02, 2.96] (cell bootstrap within task; 2000 of 2000 resamples defined).


**Cross-policy replicate reference** (same-task AUROC %, [init bootstrap], pairs inside task, ties 0.5):

- pi0 episodes scored by the SmolVLA failure fraction of their cell: 55.7 [52.7, 58.6] (44182 pairs, 1500 eps, 500 inits)
- SmolVLA exact-replicate episodes scored by the pi0 failure fraction of their cell: 58.0 [53.9, 62.0] (138782 pairs, 2750 eps, 500 inits)

**Failure-type agreement between the policies** (cells where both fail: 242; 2035 (SmolVLA failure, pi0 failure) pairs): observed 0.512 [0.460, 0.563], expected from the two task type distributions 0.467, kappa 0.084 [-0.004, 0.174] (init bootstrap). Pairs (SmolVLA type / pi0 type): grasp_fail/grasp_fail: 874, misplace/grasp_fail: 149, grasp_fail/misplace: 146, misplace/misplace: 132, grasp_fail/other: 89, lost_object/grasp_fail: 60, wrong_object/grasp_fail: 54, carry_no_place/grasp_fail: 53, stall/grasp_fail: 49, slow/grasp_fail: 40, grasp_fail/lost_object: 33, stall/misplace: 32, undone/grasp_fail: 27, grasp_fail/slow: 27, carry_no_place/misplace: 26, grasp_fail/undone: 25, lost_object/misplace: 19, wrong_object/other: 15, misplace/undone: 13, wrong_object/wrong_object: 11, lost_object/lost_object: 10, other/grasp_fail: 9, undone/misplace: 9, articulation_fail/articulation_fail: 8, misplace/lost_object: 8, grasp_fail/wrong_object: 8, stall/lost_object: 7, grasp_fail/carry_no_place: 7, wrong_object/lost_object: 7, other/misplace: 7, wrong_object/no_engage: 6, misplace/slow: 6, carry_no_place/other: 5, articulation_fail/grasp_fail: 4, lost_object/undone: 4, wrong_object/slow: 4, other/other: 4, lost_object/articulation_fail: 3, grasp_fail/articulation_fail: 3, undone/lost_object: 3, lost_object/slow: 3, lost_object/other: 3, slow/slow: 3, misplace/other: 3, grasp_fail/stall: 3, misplace/articulation_fail: 2, articulation_fail/lost_object: 2, articulation_fail/misplace: 2, wrong_object/misplace: 2, stall/articulation_fail: 1, undone/articulation_fail: 1, stall/undone: 1, carry_no_place/articulation_fail: 1, slow/articulation_fail: 1, carry_no_place/lost_object: 1, lost_object/carry_no_place: 1, undone/carry_no_place: 1, stall/carry_no_place: 1, articulation_fail/carry_no_place: 1, misplace/carry_no_place: 1, slow/misplace: 1, carry_no_place/slow: 1, undone/slow: 1, grasp_fail/no_engage: 1, carry_no_place/undone: 1


## P3. Level table, LIBERO-10, one row per policy (same definitions)

Cells: AUROC or share % [95 % init bootstrap] (pairs; for matched pairs: pairs / inits). Task prior = in-sample task failure rate, pooled over tasks. STAC-Single same-task = running max of the cumulative chunk-overlap error up to the cutoff, all same-task (failure, success still running) pairs. Replicate reference m = 1 = A2. Matched pairs = A4 (pairs inside one initial state). Cutoffs: q x 500 steps rounded up to whole calls (SmolVLA q = 0.25: 13 calls = 130 steps, q = 0.50: 25 calls = 250 steps; pi0: 25 calls = 125 steps, 50 calls = 250 steps).

| policy | episodes used | episodes | failures | tasks | task prior pooled | STAC-Single same-task q=0.25 | replicate reference m=1 | matched STAC-Single q=0.25 | matched STAC-Single q=0.50 |
|---|---|---|---|---|---|---|---|---|---|
| SmolVLA | E (campaigns 1+2) | 2750 | 902 | 10 | 76.3 [73.3, 79.5] (1666896) | 70.9 [66.9, 74.4] (138782) | 74.0 [70.8, 76.5] (138782) | 60.7 [56.1, 65.0] (1190 / 188 inits) | 75.5 [70.8, 80.0] (815 / 151 inits) |
| pi0 | campaign | 1500 | 868 | 10 | 75.0 [72.2, 77.6] (548576) | 64.5 [61.1, 67.7] (44182) | 55.5 [52.3, 58.1] (44182) | 59.5 [54.4, 64.2] (524 / 262 inits) | 70.7 [65.0, 76.2] (351 / 185 inits) |


# Side table: main statistics with the separate groups added as extra replicates

Main = 'campaign' (1500 episodes); + extra = all pi0 episodes (1522: {'campaign': 1500, 'validation': 22}), every finished episode of a cell counted as one replicate; labels use each group's own deadline statistics. Full tables of the pooled variant: results/rep_pi0/campaign_plus_extra_*.csv. Not a main result.

| statistic | main (campaign3b) | main + extra replicates |
|---|---|---|
| pooled pairwise ICC [init] | 0.110 [0.047, 0.162] (500 inits, 1500 eps) | 0.111 [0.049, 0.161] (500 inits, 1522 eps) |
| replicate reference m=1, AUROC % | 55.5 [52.3, 58.1] (44182 pairs) | 55.6 [52.5, 58.1] (45595 pairs) |
| P2 cells | 500 | 500 |
| P2 Pearson, Fisher-pooled within task | 0.16 [0.09, 0.24] | 0.16 [0.09, 0.24] |
| P2 Spearman, Fisher-pooled within task | 0.19 [0.11, 0.27] | 0.18 [0.10, 0.26] |
| P2 Pearson, task-centred | 0.14 | 0.14 |
| P2 MH odds ratio hard x hard | 1.73 [1.02, 2.96] | 1.75 [1.04, 2.99] |
| P2 hard both / SmolVLA only / pi0 only / neither | 140 / 33 / 162 / 165 | 141 / 32 / 163 / 164 |
| P2 pi0 eps scored by SmolVLA failure fraction, AUROC % | 55.7 [52.7, 58.6] (44182 pairs) | 55.4 [52.4, 58.2] (45595 pairs) |
| P2 SmolVLA eps scored by pi0 failure fraction, AUROC % | 58.0 [53.9, 62.0] (138782 pairs) | 57.9 [53.7, 61.9] (138782 pairs) |
| P3 pi0 task_prior_pooled | 75.0 [72.2, 77.6] (548576 pairs) | 74.8 [72.0, 77.4] (564480 pairs) |
| P3 pi0 stac_single_q025_same_task | 64.5 [61.1, 67.7] (44182 pairs) | 64.3 [61.0, 67.6] (45595 pairs) |
| P3 pi0 replicate_reference_m1 | 55.5 [52.3, 58.1] (44182 pairs) | 55.6 [52.5, 58.1] (45595 pairs) |
| P3 pi0 matched_stac_single_q025 | 59.5 [54.4, 64.2] (524 pairs) | 59.4 [54.4, 63.9] (549 pairs) |
| P3 pi0 matched_stac_single_q050 | 70.7 [65.0, 76.2] (351 pairs) | 69.7 [63.9, 75.3] (360 pairs) |


Files: results/rep_pi0/summary.md; csv: results/rep_pi0/campaign_A1_icc.csv, results/rep_pi0/campaign_A1_k_distribution.csv, results/rep_pi0/campaign_A1_betabinom_fits.csv, results/rep_pi0/campaign_A2_reference_auroc.csv, results/rep_pi0/campaign_A2_oracle_ceiling.csv, results/rep_pi0/campaign_A4_matched_pairs.csv, results/rep_pi0/campaign_A4_event_aligned.csv, results/rep_pi0/campaign_A5_types.csv, results/rep_pi0/campaign_P2_cells.csv, results/rep_pi0/campaign_P2_correlation.csv, results/rep_pi0/campaign_P2_cross_reference.csv, results/rep_pi0/campaign_P2_type_agreement.csv, results/rep_pi0/campaign_P3_level_table.csv, results/rep_pi0/campaign_plus_extra_A1_icc.csv, results/rep_pi0/campaign_plus_extra_A1_k_distribution.csv, results/rep_pi0/campaign_plus_extra_A1_betabinom_fits.csv, results/rep_pi0/campaign_plus_extra_A2_reference_auroc.csv, results/rep_pi0/campaign_plus_extra_A2_oracle_ceiling.csv, results/rep_pi0/campaign_plus_extra_A4_matched_pairs.csv, results/rep_pi0/campaign_plus_extra_A4_event_aligned.csv, results/rep_pi0/campaign_plus_extra_A5_types.csv, results/rep_pi0/campaign_plus_extra_P2_cells.csv, results/rep_pi0/campaign_plus_extra_P2_correlation.csv, results/rep_pi0/campaign_plus_extra_P2_cross_reference.csv, results/rep_pi0/campaign_plus_extra_P2_type_agreement.csv, results/rep_pi0/campaign_plus_extra_P3_level_table.csv; results/rep_pi0/fig/k_distribution_<group>.png/.pdf (when >= 2 replicates exist); episodes.csv, calls.npz, labels.jsonl, dataset_checks.json, labels_checks.json. Analysis time 23 s.
