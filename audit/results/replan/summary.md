# Campaign 5: SmolVLA re-planning every 5 env steps vs every 10 (LIBERO-10)

Built 2026-11-21 14:03:26 by scripts/replan_analysis.py (n_boot 2000). Complete campaign: 1500 of 1500 planned episodes used.

r10 side: results/rep (episodes.csv built 2026-11-20 07:31; campaigns 1 + 2, complete). Scenes: 500 LIBERO-10 cells; r5 noise seeds [0, 2, 3].


## S0. Status and per-episode checks

Campaign: data/smolvla_nominal/campaign5 (preset replan5_l10, re-plan 5). Finished without error per noise seed: seed 0 500/500, seed 2 500/500, seed 3 500/500; with error: 0. Episodes used: 1500 (seeds [0, 2, 3]; 500 scenes).


- Scene identical to the campaign-1 seed-0 episode of the cell (sim state after set_init_state and after the settle steps, fixture pos / quat, model body pos / quat, first proprio state; exact equality): 1500 / 1500. Largest |difference| over episodes: sim_state_after_init 0, sim_state_settled 0, fixture_pos 0, fixture_quat 0, model_body_pos 0, model_body_quat 0, call_state0 0.
- Call schedule (call_t = 0, 5, 10, ...; n_calls = ceil(T / 5); meta replan = 5): 1500 / 1500.
- First-call chunk (6 rows, normalised fp16) equal to the r10 episode with the same cell and noise seed: 1498 / 1500 bit-identical; largest |difference| 0.0166 (first-call VLM embedding: 0.25).
- r5 episodes without a matching r10 exact replicate of the same seed: 0.


## S1. Failure rate, re-plan 5 vs re-plan 10 (same scenes)

Mean over scenes of the scene's failure fraction (scene weight 1; equals the episode rate when every scene has the same number of rollouts). r10 matched = the same cells and noise seeds as the r5 rollouts; r10 exact = all exact r10 replicates of the same scenes. Differences are paired per scene. [init] = 95 % bootstrap over scenes within task; [task] = over tasks (pooled / group rows).

| scope | scenes | r5 episodes | fail % r5 | [init] | fail % r10 matched | [init] | r5 - r10 matched (points) | [init] | [task] | fail % r10 exact | [init] | r5 - r10 exact (points) | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pooled | 500 | 1500 | 32.7 | [29.7, 35.7] | 30.9 | [28.0, 33.7] | +1.7 | [-0.8, 4.1] | [-2.3, 6.0] | 31.9 | [29.1, 34.6] | +0.8 | [-1.6, 3.1] | [-3.0, 4.7] |
| KITCHEN/STUDY (5 tasks) | 250 | 750 | 23.6 | [20.0, 27.1] | 21.5 | [17.9, 25.2] | +2.1 | [-0.7, 4.8] | [-5.6, 10.5] | 21.8 | [18.4, 25.4] | +1.8 | [-1.0, 4.6] | [-5.6, 9.4] |
| LIVING_ROOM (5 tasks) | 250 | 750 | 41.7 | [37.2, 46.5] | 40.4 | [35.7, 44.9] | +1.3 | [-2.8, 5.5] | [-2.7, 4.5] | 42.0 | [37.8, 46.1] | -0.3 | [-4.0, 3.5] | [-2.7, 2.0] |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 150 | 6.7 | [2.0, 12.7] | 8.7 | [3.3, 15.3] | -2.0 | [-6.7, 2.7] | - | 8.0 | [2.4, 14.8] | -1.3 | [-5.7, 2.9] | - |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 150 | 4.0 | [0.7, 8.7] | 3.3 | [0.7, 7.3] | +0.7 | [-2.0, 4.0] | - | 3.2 | [0.4, 7.2] | +0.8 | [-1.6, 4.3] | - |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 150 | 23.3 | [14.0, 32.7] | 33.3 | [23.3, 44.7] | -10.0 | [-18.0, -2.7] | - | 34.0 | [24.0, 44.4] | -10.7 | [-19.2, -2.9] | - |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 150 | 68.7 | [58.0, 78.0] | 52.0 | [42.0, 62.0] | +16.7 | [7.3, 25.3] | - | 54.0 | [44.0, 63.6] | +14.7 | [5.9, 23.6] | - |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 150 | 38.7 | [27.3, 50.0] | 36.0 | [26.0, 46.7] | +2.7 | [-7.3, 12.7] | - | 35.0 | [25.3, 45.7] | +3.7 | [-5.7, 12.7] | - |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 150 | 58.0 | [47.3, 68.0] | 60.7 | [49.3, 72.0] | -2.7 | [-10.7, 4.7] | - | 62.0 | [50.7, 72.3] | -4.0 | [-11.0, 2.3] | - |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 150 | 12.7 | [6.0, 20.7] | 15.3 | [7.3, 24.0] | -2.7 | [-11.3, 6.7] | - | 14.3 | [7.3, 22.7] | -1.7 | [-9.7, 6.3] | - |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 150 | 44.7 | [34.0, 54.7] | 40.7 | [30.7, 51.3] | +4.0 | [-4.7, 13.3] | - | 44.3 | [35.3, 53.7] | +0.3 | [-7.7, 8.7] | - |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 150 | 54.7 | [43.3, 66.0] | 49.3 | [39.3, 60.7] | +5.3 | [-6.0, 16.0] | - | 54.3 | [45.3, 63.7] | +0.3 | [-10.0, 9.7] | - |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 150 | 15.3 | [6.7, 24.7] | 10.0 | [4.0, 16.7] | +5.3 | [1.3, 10.0] | - | 9.6 | [3.2, 16.8] | +5.7 | [1.5, 10.3] | - |


## S2. Within-task outcome correlation among the rollouts of a scene (pooled pairwise ICC)

rep_analysis A1 pairwise ICC (sum over within-scene pairs c_j c_k / sum over pairs (c_j^2 + c_k^2) / 2, c = outcome - task failure rate of the same set, recomputed in every resample), on the scenes with >= 2 r5 rollouts; r10 matched / exact on the SAME scenes. Differences use the same resamples. Reference row: r10 exact on all 500 scenes (= results/rep A1 pooled, asserted).

| scope | scenes | r5 episodes | r5 pairs | ICC r5 | [init] | [task] | ICC r10 matched | [init] | r5 - r10 matched | [init] | [task] | ICC r10 exact | [init] | r5 - r10 exact | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pooled | 500 | 1500 | 1500 | 0.474 | [0.393, 0.535] | [0.420, 0.539] | 0.448 | [0.369, 0.510] | +0.026 | [-0.063, 0.113] | [-0.064, 0.107] | 0.479 | [0.414, 0.529] | -0.005 | [-0.084, 0.066] | [-0.089, 0.060] |
| KITCHEN/STUDY (5 tasks) | 250 | 750 | 750 | 0.509 | [0.373, 0.619] | [0.418, 0.619] | 0.455 | [0.336, 0.560] | +0.054 | [-0.084, 0.190] | [-0.029, 0.136] | 0.521 | [0.416, 0.604] | -0.012 | [-0.140, 0.110] | [-0.090, 0.038] |
| LIVING_ROOM (5 tasks) | 250 | 750 | 750 | 0.454 | [0.358, 0.530] | [0.386, 0.533] | 0.443 | [0.343, 0.527] | +0.010 | [-0.109, 0.130] | [-0.135, 0.138] | 0.462 | [0.387, 0.525] | -0.008 | [-0.104, 0.084] | [-0.132, 0.081] |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 150 | 150 | 0.464 | [-0.020, 0.791] | - | 0.495 | [-0.034, 0.804] | -0.030 | [-0.601, 0.724] | - | 0.592 | [0.118, 0.850] | -0.128 | [-0.663, 0.569] | - |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 150 | 150 | 0.306 | [-0.020, 0.493] | - | 0.172 | [-0.034, 0.486] | +0.133 | [0.000, 0.410] | - | 0.354 | [-0.029, 0.654] | -0.049 | [-0.261, 0.490] | - |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 150 | 150 | 0.516 | [0.254, 0.723] | - | 0.550 | [0.354, 0.735] | -0.034 | [-0.280, 0.199] | - | 0.572 | [0.419, 0.714] | -0.057 | [-0.312, 0.174] | - |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 150 | 150 | 0.442 | [0.212, 0.640] | - | 0.359 | [0.170, 0.541] | +0.083 | [-0.153, 0.304] | - | 0.428 | [0.274, 0.565] | +0.014 | [-0.196, 0.202] | - |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 150 | 150 | 0.550 | [0.361, 0.726] | - | 0.450 | [0.235, 0.635] | +0.100 | [-0.122, 0.326] | - | 0.511 | [0.345, 0.656] | +0.040 | [-0.155, 0.233] | - |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 150 | 150 | 0.398 | [0.212, 0.566] | - | 0.609 | [0.411, 0.774] | -0.211 | [-0.430, 0.010] | - | 0.604 | [0.455, 0.730] | -0.206 | [-0.370, -0.048] | - |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 150 | 150 | 0.518 | [0.133, 0.787] | - | 0.538 | [0.270, 0.762] | -0.020 | [-0.438, 0.335] | - | 0.528 | [0.289, 0.723] | -0.010 | [-0.398, 0.295] | - |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 150 | 150 | 0.353 | [0.155, 0.533] | - | 0.365 | [0.161, 0.545] | -0.012 | [-0.290, 0.256] | - | 0.338 | [0.204, 0.468] | +0.014 | [-0.201, 0.213] | - |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 150 | 150 | 0.489 | [0.300, 0.653] | - | 0.307 | [0.116, 0.489] | +0.182 | [-0.068, 0.432] | - | 0.374 | [0.229, 0.511] | +0.115 | [-0.096, 0.315] | - |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 150 | 150 | 0.692 | [0.391, 0.889] | - | 0.556 | [0.207, 0.827] | +0.136 | [-0.167, 0.457] | - | 0.654 | [0.351, 0.873] | +0.038 | [-0.240, 0.311] | - |


Reference: r10 exact replicates, all 500 scenes: 0.479 [0.414, 0.529] [task] [0.413, 0.556] (results/rep/A1_icc.csv pooled: 0.479294).


## S3. Replicate reference: an episode scored by the failure fraction of other rollouts of its scene

Same-task AUROC % (failure vs success of the same task, any scene; ties 0.5; pair-weighted over tasks), score = failure fraction of m rollouts from the pool (exact average over all m-subsets, hypergeometric; rep_analysis A2). Only episodes whose pool has >= m members. 'all' = the whole pool. [init] / [task] 95 % bootstrap. Rows with r10 matched episodes are the re-plan-10 analogue of the r5 rows above them.

| episodes scored | pool | m | episodes | scenes | same-task pairs | AUROC % | [init] | [task] |
|---|---|---|---|---|---|---|---|---|
| r5 episodes | other r5 rollouts of the scene | 1 | 1500 | 500 | 38494 | 73.7 | [69.7, 76.7] | [69.9, 78.4] |
| r5 episodes | other r5 rollouts of the scene | 2 | 1500 | 500 | 38494 | 79.8 | [75.3, 82.7] | [75.8, 84.0] |
| r10 matched episodes | other r10 matched rollouts (same seeds as r5) | 1 | 1500 | 500 | 39674 | 72.4 | [68.4, 75.5] | [67.7, 77.6] |
| r10 matched episodes | other r10 matched rollouts (same seeds as r5) | 2 | 1500 | 500 | 39674 | 78.5 | [74.0, 81.6] | [73.4, 84.3] |
| r5 episodes | r10 rollouts with noise seeds [4, 5] | 1 | 1500 | 500 | 38494 | 70.0 | [66.4, 73.2] | [66.6, 73.4] |
| r5 episodes | r10 rollouts with noise seeds [4, 5] | 2 | 1500 | 500 | 38494 | 75.2 | [71.2, 78.6] | [71.1, 80.4] |
| r5 episodes | r10 rollouts with noise seeds [4, 5] | all | 1500 | 500 | 38494 | 75.2 | [71.2, 78.6] | [71.1, 80.4] |
| r10 matched episodes | r10 rollouts with noise seeds [4, 5] | 1 | 1500 | 500 | 39674 | 74.1 | [70.7, 77.0] | [69.3, 78.6] |
| r10 matched episodes | r10 rollouts with noise seeds [4, 5] | 2 | 1500 | 500 | 39674 | 79.9 | [76.3, 83.1] | [74.6, 85.5] |
| r10 matched episodes | r10 rollouts with noise seeds [4, 5] | all | 1500 | 500 | 39674 | 79.9 | [76.3, 83.1] | [74.6, 85.5] |
| r5 episodes | r10 exact replicates except the same noise seed | 1 | 1500 | 500 | 38494 | 70.3 | [67.5, 73.0] | [67.2, 74.1] |
| r5 episodes | r10 exact replicates except the same noise seed | 2 | 1500 | 500 | 38494 | 75.7 | [72.5, 78.6] | [72.2, 80.0] |
| r5 episodes | r10 exact replicates except the same noise seed | all | 1500 | 500 | 38494 | 80.2 | [76.6, 83.5] | [77.0, 84.9] |
| r10 matched episodes | r10 exact replicates except itself | 1 | 1500 | 500 | 39674 | 73.6 | [70.4, 76.3] | [69.2, 78.4] |
| r10 matched episodes | r10 exact replicates except itself | 2 | 1500 | 500 | 39674 | 79.6 | [76.1, 82.3] | [74.9, 84.7] |
| r10 matched episodes | r10 exact replicates except itself | all | 1500 | 500 | 39674 | 84.6 | [80.8, 86.9] | [79.6, 89.6] |


Reference: r10 exact replicates scored by m = 1 other exact replicate, all 500 scenes: 74.0 [70.8, 76.5] (= results/rep_pi0 P3 SmolVLA 73.99, asserted).


## S4. Cross-setting: r5 outcome against r10 outcomes of the same scene

Pooled pairwise ICC (A1 definition) of the pairs (r5 rollout, r10 rollout) of one scene: (i) same noise seed (one pair per r5 rollout), (ii) different noise seed (r5 rollout x every r10 exact replicate with another seed). Task rate = over the episodes entering the pairs (r5 rollouts + those r10 rollouts), recomputed per resample. Reference: ICC among the r10 exact replicates of the same scenes (different noise by construction). If re-planning every 5 steps changed nothing about how the scene determines success, (ii) would equal the reference. Disagreement: share of (scene, seed) with r5 outcome != r10 outcome of the same noise seed; of (r5, r10 other-seed) pairs; and of pairs of r10 exact replicates (mean over scenes). Differences paired per scene.

| scope | scenes | same-noise pairs | ICC (i) same noise | [init] | diff-noise pairs | ICC (ii) different noise | [init] | ICC among r10 exact | [init] | (i) - among | [init] | (ii) - among | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pooled | 500 | 1500 | 0.405 | [0.338, 0.461] | 6750 | 0.393 | [0.332, 0.444] | 0.479 | [0.414, 0.529] | -0.074 | [-0.134, -0.016] | -0.086 | [-0.136, -0.039] | [-0.127, -0.052] |
| KITCHEN/STUDY (5 tasks) | 250 | 750 | 0.464 | [0.356, 0.552] | 3000 | 0.422 | [0.317, 0.510] | 0.521 | [0.416, 0.604] | -0.057 | [-0.160, 0.043] | -0.100 | [-0.193, -0.016] | [-0.133, -0.045] |
| LIVING_ROOM (5 tasks) | 250 | 750 | 0.370 | [0.284, 0.444] | 3750 | 0.380 | [0.305, 0.443] | 0.462 | [0.387, 0.525] | -0.092 | [-0.163, -0.024] | -0.083 | [-0.142, -0.023] | [-0.148, -0.040] |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 150 | 0.482 | [0.250, 0.649] | 600 | 0.492 | [0.319, 0.637] | 0.592 | [0.118, 0.850] | -0.110 | [-0.356, 0.249] | -0.100 | [-0.327, 0.303] | - |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 150 | 0.339 | [-0.027, 0.743] | 600 | 0.349 | [-0.025, 0.648] | 0.354 | [-0.029, 0.654] | -0.015 | [-0.349, 0.683] | -0.006 | [-0.187, 0.195] | - |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 150 | 0.425 | [0.212, 0.617] | 600 | 0.427 | [0.254, 0.588] | 0.572 | [0.419, 0.714] | -0.147 | [-0.374, 0.061] | -0.145 | [-0.345, 0.023] | - |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 150 | 0.401 | [0.236, 0.550] | 600 | 0.321 | [0.158, 0.474] | 0.428 | [0.274, 0.565] | -0.027 | [-0.194, 0.126] | -0.107 | [-0.251, 0.029] | - |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 150 | 0.459 | [0.265, 0.619] | 750 | 0.406 | [0.228, 0.567] | 0.511 | [0.345, 0.656] | -0.052 | [-0.206, 0.098] | -0.104 | [-0.224, 0.007] | - |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 150 | 0.503 | [0.318, 0.652] | 750 | 0.511 | [0.370, 0.637] | 0.604 | [0.455, 0.730] | -0.101 | [-0.233, 0.024] | -0.093 | [-0.196, 0.005] | - |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 150 | 0.225 | [-0.067, 0.473] | 750 | 0.293 | [0.020, 0.528] | 0.528 | [0.289, 0.723] | -0.303 | [-0.550, -0.078] | -0.234 | [-0.489, -0.008] | - |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 150 | 0.400 | [0.249, 0.535] | 750 | 0.318 | [0.192, 0.436] | 0.338 | [0.204, 0.468] | +0.062 | [-0.077, 0.203] | -0.020 | [-0.112, 0.070] | - |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 150 | 0.199 | [-0.013, 0.383] | 750 | 0.329 | [0.184, 0.467] | 0.374 | [0.229, 0.511] | -0.175 | [-0.346, -0.021] | -0.045 | [-0.193, 0.079] | - |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 150 | 0.699 | [0.495, 0.856] | 600 | 0.609 | [0.322, 0.808] | 0.654 | [0.351, 0.873] | +0.044 | [-0.150, 0.281] | -0.045 | [-0.225, 0.107] | - |


Disagreement (% of pairs with different outcomes, mean over scenes):


| scope | scenes | r5 vs r10 same noise % | [init] | r5 vs r10 other noise % | [init] | r10 vs r10 (exact replicates) % | [init] | same noise - r10 among (points) | [init] | [task] | other noise - r10 among (points) | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pooled | 500 | 20.8 | [18.5, 23.1] | 21.0 | [18.9, 23.0] | 18.0 | [16.0, 19.9] | +2.8 | [0.8, 4.9] | [0.8, 4.8] | +3.0 | [1.4, 4.8] | [2.0, 4.1] |
| KITCHEN/STUDY (5 tasks) | 250 | 14.1 | [11.3, 17.1] | 15.1 | [12.4, 17.9] | 12.7 | [10.2, 15.2] | +1.4 | [-1.1, 4.1] | [0.5, 2.9] | +2.4 | [0.2, 4.7] | [1.0, 3.8] |
| LIVING_ROOM (5 tasks) | 250 | 27.5 | [23.9, 30.9] | 26.9 | [23.9, 29.9] | 23.3 | [20.3, 26.3] | +4.2 | [1.2, 7.4] | [0.1, 7.6] | +3.6 | [1.0, 6.4] | [2.0, 5.1] |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 7.3 | [2.7, 12.7] | 6.8 | [2.7, 12.0] | 6.0 | [2.0, 10.8] | +1.3 | [-1.7, 5.1] | - | +0.8 | [-2.0, 4.5] | - |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 4.7 | [0.7, 9.3] | 4.5 | [1.3, 8.5] | 4.0 | [0.8, 8.0] | +0.7 | [-2.8, 4.8] | - | +0.5 | [-1.8, 3.9] | - |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 23.3 | [14.7, 32.7] | 23.5 | [15.7, 31.5] | 19.2 | [12.0, 26.0] | +4.1 | [-3.3, 12.7] | - | +4.3 | [-1.9, 12.0] | - |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 28.7 | [21.3, 36.0] | 32.2 | [24.5, 40.2] | 28.4 | [21.6, 35.6] | +0.3 | [-7.1, 8.1] | - | +3.8 | [-2.7, 10.7] | - |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 25.3 | [18.0, 33.3] | 27.6 | [20.3, 34.9] | 22.3 | [15.6, 29.2] | +3.1 | [-4.0, 10.5] | - | +5.3 | [-0.4, 11.5] | - |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 24.0 | [16.7, 32.7] | 23.5 | [16.9, 30.0] | 18.7 | [12.5, 25.1] | +5.3 | [-0.7, 11.7] | - | +4.8 | [0.0, 9.9] | - |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 18.7 | [11.3, 26.7] | 16.4 | [9.6, 24.0] | 11.6 | [5.9, 17.6] | +7.1 | [1.3, 13.7] | - | +4.8 | [-0.8, 11.3] | - |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 29.3 | [22.7, 36.0] | 33.7 | [27.3, 40.0] | 32.7 | [26.0, 39.2] | -3.3 | [-10.3, 3.6] | - | +1.1 | [-3.3, 5.6] | - |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 40.0 | [30.7, 50.0] | 33.2 | [26.0, 40.3] | 31.1 | [24.3, 38.0] | +8.9 | [1.3, 17.5] | - | +2.1 | [-4.0, 9.6] | - |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 6.7 | [2.7, 11.3] | 8.5 | [3.3, 14.0] | 6.0 | [1.6, 10.8] | +0.7 | [-2.9, 4.7] | - | +2.5 | [-0.5, 6.2] | - |


## S5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on matched pairs

Score = running max up to the cutoff of the cumulative chunk-overlap error (r5: overlap of chunk k-1 steps 5-49 with chunk k steps 0-44, rep_features.chunk_scores(r = 5); r10: r = 10, = results/rep calls.npz). Same-task AUROC: all (failure, success still running at the cutoff) pairs of a task, pair-weighted over tasks (rep_pi0_analysis P3 definition). Matched pairs: every (failed, successful) pair of rollouts of ONE scene within the set (rep_analysis A4; share of pairs in which the failing rollout's score is higher, ties 0.5; the successful one still running at the cutoff). Cutoff q = ceil(q x 500 / r) calls. [init] 95 % bootstrap over scenes within task.

| rollout set | statistic | cutoff | episodes | scenes | pairs | AUROC / share % | [init] |
|---|---|---|---|---|---|---|---|
| r5 | same-task | q=0.25 (25 calls = 125 steps) | 1500 | 500 | 38494 | 71.9 | [67.6, 76.2] |
| r5 | same-task | 130 steps (26 calls = 130 steps) | 1500 | 500 | 38494 | 72.6 | [68.5, 76.7] |
| r5 | matched pairs | q=0.25 (25 calls = 125 steps) | - | 135 | 270 | 61.5 | [55.0, 68.4] |
| r5 | matched pairs | q=0.50 (50 calls = 250 steps) | - | 98 | 186 | 75.3 | [68.5, 82.0] |
| r10 matched (same cells and seeds) | same-task | q=0.25 (13 calls = 130 steps) | 1500 | 500 | 39674 | 69.7 | [65.4, 74.0] |
| r10 matched (same cells and seeds) | matched pairs | q=0.25 (13 calls = 130 steps) | - | 146 | 292 | 58.2 | [51.6, 64.6] |
| r10 matched (same cells and seeds) | matched pairs | q=0.50 (25 calls = 250 steps) | - | 109 | 209 | 70.8 | [63.5, 77.5] |
| r10 exact (same scenes) | same-task | q=0.25 (13 calls = 130 steps) | 2750 | 500 | 138782 | 70.9 | [66.9, 74.4] |
| r10 exact (same scenes) | matched pairs | q=0.25 (13 calls = 130 steps) | - | 188 | 1190 | 60.7 | [56.1, 65.0] |
| r10 exact (same scenes) | matched pairs | q=0.50 (25 calls = 250 steps) | - | 151 | 815 | 75.5 | [70.8, 80.0] |
| r10 exact (all 500 scenes; reference) | same-task | q=0.25 (13 calls = 130 steps) | 2750 | 500 | 138782 | 70.9 | [66.9, 74.4] |
| r10 exact (all 500 scenes; reference) | matched pairs | q=0.25 (13 calls = 130 steps) | - | 188 | 1190 | 60.7 | [56.1, 65.0] |
| r10 exact (all 500 scenes; reference) | matched pairs | q=0.50 (25 calls = 250 steps) | - | 151 | 815 | 75.5 | [70.8, 80.0] |


Reference rows (r10 exact, all 500 scenes) reproduce results/rep_pi0 P3 SmolVLA STAC-Single same-task q = 0.25 and results/rep A4 matched STAC-Single q = 0.25 (asserted).


Files: results/replan/S0_status.csv, results/replan/S1_failure_rate.csv, results/replan/S2_icc.csv, results/replan/S3_reference_auroc.csv, results/replan/S4_cross_setting.csv, results/replan/S5_stac_single.csv; per-episode cache <AUDIT_ROOT>/scratch/g0b/out/real_S-F/root/results/replan/cache. Cache step 0 s, total 13 s.
