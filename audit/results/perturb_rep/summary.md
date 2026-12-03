# Campaign 8: replicates of the 3 mm displaced scenes (SmolVLA, LIBERO-10)

Built 2026-11-21 14:04:08 by scripts/perturb_rep_analysis.py (n_boot 2000). Complete campaign 8: 1000 of 1000 episodes used (plus 500 campaign-4 3 mm).

Original side: results/rep (campaigns 1 + 2, complete). No interpretation in this file.


## D0. Data status

**Episodes with any non-finite recorded float array (must be 0): campaign 8 0 of 1000; campaign-4 3 mm 0 of 500**.

Campaign 8: data/smolvla_nominal/campaign8 (preset perturb_rep_l10). Planned 1000; finished without error (last record) per seed: seed 2 500/500, seed 3 500/500; last record with error: 0. Campaign-4 3 mm episodes used: 500. **Displaced rollouts used: 1500** (1000 from campaign 8). Scenes by number of displaced rollouts: 3: 500. Displacement equality with campaign 4 asserted per campaign-8 record (dxdy_equal_c4): 1000 / 1000.


## D1. Within-scene outcome correlation among the rollouts of a displaced scene

Pooled pairwise ICC among the displaced rollouts of a scene (campaign 4 seed 0 + campaign 8 seeds 2, 3; scenes with >= 2), next to the ORIGINAL scene's rollouts on the same seeds and on all exact replicates, same scenes, same resamples. Reference: original, all 500 scenes (= results/rep A1, asserted).

| scope | scenes | displaced episodes | displaced pairs | ICC displaced | [init] | [task] | ICC original, same seeds | [init] | displaced - original same seeds | [init] | [task] | ICC original, all exact | [init] | displaced - original exact | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pooled | 500 | 1500 | 1500 | 0.490 | [0.413, 0.558] | [0.406, 0.593] | 0.448 | [0.369, 0.510] | +0.042 | [-0.049, 0.132] | [0.011, 0.093] | 0.479 | [0.414, 0.529] | +0.011 | [-0.079, 0.095] | [-0.026, 0.057] |
| KITCHEN/STUDY (5 tasks) | 250 | 750 | 750 | 0.529 | [0.394, 0.636] | [0.397, 0.726] | 0.455 | [0.336, 0.560] | +0.074 | [-0.070, 0.210] | [0.004, 0.235] | 0.521 | [0.416, 0.604] | +0.008 | [-0.127, 0.133] | [-0.066, 0.139] |
| LIVING_ROOM (5 tasks) | 250 | 750 | 750 | 0.468 | [0.374, 0.551] | [0.358, 0.597] | 0.443 | [0.343, 0.527] | +0.024 | [-0.093, 0.145] | [0.002, 0.049] | 0.462 | [0.387, 0.525] | +0.006 | [-0.103, 0.111] | [-0.024, 0.031] |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 150 | 150 | 0.440 | [0.036, 0.735] | - | 0.495 | [-0.034, 0.804] | -0.054 | [-0.480, 0.445] | - | 0.592 | [0.118, 0.850] | -0.152 | [-0.553, 0.317] | - |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 150 | 150 | 0.493 | [0.472, 0.493] | - | 0.172 | [-0.034, 0.486] | +0.321 | [0.000, 0.418] | - | 0.354 | [-0.029, 0.654] | +0.139 | [-0.196, 0.254] | - |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 150 | 150 | 0.593 | [0.322, 0.799] | - | 0.550 | [0.354, 0.735] | +0.043 | [-0.258, 0.297] | - | 0.572 | [0.419, 0.714] | +0.021 | [-0.258, 0.258] | - |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 150 | 150 | 0.389 | [0.194, 0.566] | - | 0.359 | [0.170, 0.541] | +0.030 | [-0.206, 0.254] | - | 0.428 | [0.274, 0.565] | -0.039 | [-0.243, 0.164] | - |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 150 | 150 | 0.512 | [0.310, 0.697] | - | 0.450 | [0.235, 0.635] | +0.062 | [-0.206, 0.337] | - | 0.511 | [0.345, 0.656] | +0.001 | [-0.245, 0.252] | - |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 150 | 150 | 0.626 | [0.445, 0.784] | - | 0.609 | [0.411, 0.774] | +0.018 | [-0.232, 0.283] | - | 0.604 | [0.455, 0.730] | +0.023 | [-0.194, 0.231] | - |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 150 | 150 | 0.578 | [0.242, 0.819] | - | 0.538 | [0.270, 0.762] | +0.040 | [-0.247, 0.302] | - | 0.528 | [0.289, 0.723] | +0.050 | [-0.285, 0.352] | - |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 150 | 150 | 0.358 | [0.168, 0.540] | - | 0.365 | [0.161, 0.545] | -0.006 | [-0.215, 0.202] | - | 0.338 | [0.204, 0.468] | +0.020 | [-0.165, 0.199] | - |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 150 | 150 | 0.327 | [0.146, 0.504] | - | 0.307 | [0.116, 0.489] | +0.021 | [-0.241, 0.299] | - | 0.374 | [0.229, 0.511] | -0.046 | [-0.283, 0.204] | - |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 150 | 150 | 0.819 | [0.495, 1.000] | - | 0.556 | [0.207, 0.827] | +0.264 | [-0.086, 0.633] | - | 0.654 | [0.351, 0.873] | +0.165 | [-0.158, 0.493] | - |


Reference: original exact replicates, all 500 scenes: 0.479 [0.414, 0.529] (results/rep A1 pooled 0.479294).


## D2. Displaced rollout against original rollouts of the same cell

Pooled pairwise ICC of pairs (displaced rollout, original rollout): (ii) DIFFERENT noise seed = every displaced rollout x every original exact replicate with another seed; (i) same noise seed (seeds 0, 2, 3 where both exist). Task rate over the episodes entering the pairs, per resample. Reference: ICC among the original exact replicates of the same scenes. Disagreement = share of pairs with different outcomes, mean over scenes.

| scope | scenes | diff-seed pairs | ICC (ii) different seed | [init] | [task] | same-seed pairs | ICC (i) same seed | [init] | ICC among original | [init] | (ii) - among | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pooled | 500 | 6750 | 0.246 | [0.175, 0.305] | [0.216, 0.279] | 1500 | 0.257 | [0.176, 0.322] | 0.479 | [0.414, 0.529] | -0.233 | [-0.302, -0.169] | [-0.291, -0.184] |
| KITCHEN/STUDY (5 tasks) | 250 | 3000 | 0.266 | [0.136, 0.374] | [0.212, 0.337] | 750 | 0.261 | [0.125, 0.377] | 0.521 | [0.416, 0.604] | -0.255 | [-0.372, -0.149] | [-0.366, -0.145] |
| LIVING_ROOM (5 tasks) | 250 | 3750 | 0.236 | [0.153, 0.309] | [0.197, 0.282] | 750 | 0.254 | [0.159, 0.333] | 0.462 | [0.387, 0.525] | -0.226 | [-0.308, -0.146] | [-0.295, -0.168] |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 600 | 0.136 | [-0.113, 0.467] | - | 150 | 0.122 | [-0.119, 0.450] | 0.592 | [0.118, 0.850] | -0.456 | [-0.810, -0.125] | - |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 600 | 0.508 | [-0.012, 0.716] | - | 150 | 0.269 | [-0.017, 0.486] | 0.354 | [-0.029, 0.654] | +0.153 | [0.003, 0.180] | - |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 600 | 0.243 | [0.002, 0.460] | - | 150 | 0.239 | [-0.007, 0.463] | 0.572 | [0.419, 0.714] | -0.329 | [-0.583, -0.101] | - |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 600 | 0.268 | [0.105, 0.413] | - | 150 | 0.297 | [0.111, 0.480] | 0.428 | [0.274, 0.565] | -0.160 | [-0.330, -0.011] | - |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 750 | 0.257 | [0.083, 0.420] | - | 150 | 0.323 | [0.139, 0.493] | 0.511 | [0.345, 0.656] | -0.254 | [-0.444, -0.077] | - |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 750 | 0.283 | [0.097, 0.453] | - | 150 | 0.301 | [0.101, 0.477] | 0.604 | [0.455, 0.730] | -0.320 | [-0.508, -0.145] | - |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 750 | 0.282 | [-0.019, 0.526] | - | 150 | 0.336 | [0.005, 0.609] | 0.528 | [0.289, 0.723] | -0.246 | [-0.545, -0.027] | - |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 750 | 0.204 | [0.060, 0.344] | - | 150 | 0.242 | [0.050, 0.432] | 0.338 | [0.204, 0.468] | -0.135 | [-0.283, -0.009] | - |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 750 | 0.182 | [0.042, 0.310] | - | 150 | 0.117 | [-0.061, 0.279] | 0.374 | [0.229, 0.511] | -0.192 | [-0.369, -0.029] | - |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 600 | 0.366 | [-0.065, 0.673] | - | 150 | 0.337 | [-0.071, 0.644] | 0.654 | [0.351, 0.873] | -0.288 | [-0.582, -0.038] | - |


Disagreement (%):

| scope | scenes | displaced vs original, diff. seed % | [init] | same seed % | [init] | original vs original % | [init] | diff. seed - among (points) | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|
| pooled | 500 | 26.2 | [23.8, 28.5] | 26.0 | [23.3, 28.6] | 18.0 | [16.0, 19.9] | +8.2 | [5.7, 10.6] | [5.4, 11.0] |
| KITCHEN/STUDY (5 tasks) | 250 | 19.0 | [16.0, 22.4] | 19.3 | [15.9, 22.8] | 12.7 | [10.2, 15.2] | +6.3 | [3.3, 9.6] | [2.0, 9.7] |
| LIVING_ROOM (5 tasks) | 250 | 33.4 | [29.7, 36.7] | 32.7 | [28.8, 36.5] | 23.3 | [20.3, 26.3] | +10.1 | [6.6, 13.8] | [6.4, 14.3] |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 14.5 | [7.8, 21.5] | 15.3 | [8.7, 22.7] | 6.0 | [2.0, 10.8] | +8.5 | [2.0, 15.7] | - |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 2.2 | [0.5, 4.3] | 3.3 | [0.7, 7.3] | 4.0 | [0.8, 8.0] | -1.8 | [-3.6, -0.4] | - |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 30.2 | [21.8, 38.8] | 30.0 | [20.7, 39.3] | 19.2 | [12.0, 26.0] | +11.0 | [2.1, 20.8] | - |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 35.8 | [28.3, 43.7] | 34.7 | [25.3, 44.0] | 28.4 | [21.6, 35.6] | +7.4 | [0.5, 15.8] | - |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 34.1 | [26.4, 41.7] | 31.3 | [22.7, 40.0] | 22.3 | [15.6, 29.2] | +11.9 | [3.7, 20.7] | - |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 35.5 | [26.7, 44.4] | 34.7 | [26.0, 43.3] | 18.7 | [12.5, 25.1] | +16.8 | [8.0, 26.4] | - |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 16.7 | [9.7, 24.5] | 16.0 | [8.7, 24.7] | 11.6 | [5.9, 17.6] | +5.1 | [-1.2, 12.9] | - |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 39.6 | [32.3, 46.5] | 37.3 | [28.0, 46.7] | 32.7 | [26.0, 39.2] | +6.9 | [0.7, 14.3] | - |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 40.9 | [34.1, 47.6] | 44.0 | [36.0, 52.7] | 31.1 | [24.3, 38.0] | +9.9 | [1.9, 18.8] | - |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 12.5 | [5.7, 20.3] | 13.3 | [6.7, 21.3] | 6.0 | [1.6, 10.8] | +6.5 | [0.7, 13.8] | - |


Reproduction: the campaign-4 3 mm episodes against seeds 2-5 with the results/perturb S3 definition give 0.213 (= results/perturb S3 3 mm pooled ICC cross 0.213, asserted unless PREP_TEST).


## D3. Latent correlation of the two scene failure probabilities

rho = ICC_cross (different seed, D2 (ii)) / sqrt(ICC_within displaced (D1) x ICC_within original); main: original within = all exact replicates; variant: original on the same seeds as the displaced rollouts. Scenes with >= 2 displaced rollouts. All three ICCs (own task-rate centring each) are recomputed in every resample and the ratio is formed per resample; resamples with a non-positive product are excluded from the interval and counted.

| scope | original within | scenes | ICC cross (diff. seed) | ICC within displaced | ICC within original | rho | [init] | [task] | resamples dropped init / task |
|---|---|---|---|---|---|---|---|---|---|
| pooled | original all exact | 500 | 0.246 | 0.490 | 0.479 | 0.507 | [0.380, 0.618] | [0.461, 0.563] | 0 / 0 |
| pooled | original same seeds | 500 | 0.246 | 0.490 | 0.448 | 0.525 | [0.391, 0.642] | [0.473, 0.594] | 0 / 0 |
| KITCHEN/STUDY (5 tasks) | original all exact | 250 | 0.266 | 0.529 | 0.521 | 0.507 | [0.289, 0.681] | [0.384, 0.676] | 0 / 1 |
| KITCHEN/STUDY (5 tasks) | original same seeds | 250 | 0.266 | 0.529 | 0.455 | 0.543 | [0.307, 0.740] | [0.406, 0.755] | 0 / 1 |
| LIVING_ROOM (5 tasks) | original all exact | 250 | 0.236 | 0.468 | 0.462 | 0.508 | [0.342, 0.649] | [0.474, 0.553] | 0 / 4 |
| LIVING_ROOM (5 tasks) | original same seeds | 250 | 0.236 | 0.468 | 0.443 | 0.519 | [0.350, 0.673] | [0.477, 0.564] | 0 / 4 |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | original all exact | 50 | 0.136 | 0.440 | 0.592 | 0.267 | [-0.471, 0.785] | - | 51 / - |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | original same seeds | 50 | 0.136 | 0.440 | 0.495 | 0.292 | [-0.570, 0.861] | - | 131 / - |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | original all exact | 50 | 0.508 | 0.493 | 0.354 | 1.214 | [1.117, 1.304] | - | 721 / - |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | original same seeds | 50 | 0.508 | 0.493 | 0.172 | 1.741 | [1.246, 2.347] | - | 721 / - |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | original all exact | 50 | 0.243 | 0.593 | 0.572 | 0.417 | [0.003, 0.736] | - | 0 / - |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | original same seeds | 50 | 0.243 | 0.593 | 0.550 | 0.425 | [0.003, 0.778] | - | 0 / - |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | original all exact | 50 | 0.268 | 0.389 | 0.428 | 0.657 | [0.296, 0.999] | - | 0 / - |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | original same seeds | 50 | 0.268 | 0.389 | 0.359 | 0.718 | [0.316, 1.208] | - | 0 / - |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | original all exact | 50 | 0.257 | 0.512 | 0.511 | 0.502 | [0.170, 0.780] | - | 0 / - |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | original same seeds | 50 | 0.257 | 0.512 | 0.450 | 0.535 | [0.199, 0.850] | - | 1 / - |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | original all exact | 50 | 0.283 | 0.626 | 0.604 | 0.461 | [0.171, 0.701] | - | 0 / - |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | original same seeds | 50 | 0.283 | 0.626 | 0.609 | 0.459 | [0.172, 0.710] | - | 0 / - |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | original all exact | 50 | 0.282 | 0.578 | 0.528 | 0.511 | [-0.054, 0.893] | - | 4 / - |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | original same seeds | 50 | 0.282 | 0.578 | 0.538 | 0.506 | [-0.060, 0.968] | - | 5 / - |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | original all exact | 50 | 0.204 | 0.358 | 0.338 | 0.585 | [0.189, 0.980] | - | 0 / - |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | original same seeds | 50 | 0.204 | 0.358 | 0.365 | 0.564 | [0.179, 1.031] | - | 0 / - |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | original all exact | 50 | 0.182 | 0.327 | 0.374 | 0.519 | [0.131, 0.921] | - | 1 / - |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | original same seeds | 50 | 0.182 | 0.327 | 0.307 | 0.573 | [0.142, 1.182] | - | 2 / - |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | original all exact | 50 | 0.366 | 0.819 | 0.654 | 0.500 | [-0.129, 0.840] | - | 10 / - |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | original same seeds | 50 | 0.366 | 0.819 | 0.556 | 0.542 | [-0.156, 0.894] | - | 14 / - |


## D4. Replicate reference both ways

Same-task AUROC % of an episode scored by the failure fraction of m rollouts of the OTHER scene version with other noise seeds (exact average over m-subsets, rep_analysis A2; ties 0.5; pair-weighted over tasks). Only episodes whose pool has >= m members. Within-version rows for reference.

| episodes scored | pool | m | episodes | scenes | same-task pairs | AUROC % | [init] | [task] |
|---|---|---|---|---|---|---|---|---|
| displaced episodes | original exact replicates, other seeds | 1 | 1500 | 500 | 38538 | 62.9 | [59.8, 66.1] | [60.4, 65.7] |
| displaced episodes | original exact replicates, other seeds | 2 | 1500 | 500 | 38538 | 65.9 | [62.0, 69.6] | [62.5, 68.7] |
| displaced episodes | original exact replicates, other seeds | 4 | 1500 | 500 | 38538 | 67.8 | [63.4, 71.9] | [63.3, 70.5] |
| original episodes (exact replicates) | displaced rollouts, other seeds | 1 | 2750 | 500 | 138782 | 62.6 | [59.4, 65.7] | [60.5, 65.1] |
| original episodes (exact replicates) | displaced rollouts, other seeds | 2 | 2750 | 500 | 138782 | 65.2 | [61.4, 69.0] | [62.8, 67.8] |
| original episodes (exact replicates) | original exact replicates, other seeds | 1 | 2750 | 500 | 138782 | 74.0 | [70.8, 76.5] | [69.4, 78.7] |
| original episodes (exact replicates) | original exact replicates, other seeds | 2 | 2750 | 500 | 138782 | 80.2 | [76.7, 82.5] | [75.3, 85.1] |
| original episodes (exact replicates) | original exact replicates, other seeds | 4 | 2750 | 500 | 138782 | 84.6 | [81.1, 86.7] | [79.8, 89.4] |
| displaced episodes | displaced rollouts, other seeds | 1 | 1500 | 500 | 38538 | 74.5 | [70.6, 77.9] | [69.1, 81.2] |
| displaced episodes | displaced rollouts, other seeds | 2 | 1500 | 500 | 38538 | 80.3 | [76.0, 83.5] | [75.0, 86.5] |


Reproduction: campaign-4 3 mm episodes scored by m = 1 of the seed 2-5 replicates: 61.3 (= results/perturb S4 3 mm m = 1 61.3, asserted).


Files: results/perturb_rep/D0_status.csv, results/perturb_rep/D1_within.csv, results/perturb_rep/D2_cross.csv, results/perturb_rep/D3_latent.csv, results/perturb_rep/D4_replicate_reference.csv. Total 34 s.
