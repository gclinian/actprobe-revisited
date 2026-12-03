# Campaign 7: SmolVLA with Gaussian image noise (sd 2.0 grey levels) vs clean (LIBERO-10)

Built 2026-11-21 14:03:56 by scripts/sensor_analysis.py (n_boot 2000). Complete campaign: 1500 of 1500 planned episodes used.

Clean side: results/rep (episodes.csv built 2026-11-20 07:31; campaigns 1 + 2, complete). No interpretation in this file.

Check: 0 noisy episodes have executed actions bit-identical to the clean episode with the same seed; their STAC series equal the clean series exactly (0 differ).


## N0. Status and per-episode checks

Campaign: data/smolvla_nominal/campaign7 (preset sensor_l10, image noise sd 2.0). Finished without error (last record of the key) per noise seed: seed 0 500/500, seed 2 500/500, seed 3 500/500; last record with error: 0. **Episodes used: 1500** (seeds [0, 2, 3]; 500 scenes).


- **Episodes with any non-finite recorded float array (must be 0): 0 of 1500** (img_noise_corr exempt: NaN by definition at call 0; scripts/t7_finite.py).


- Scene identical to the campaign-1 seed-0 episode of the cell (sim state after set_init_state and after the settle steps, fixture pos / quat, model body pos / quat, first proprio state; exact): 1500 / 1500. Largest |difference|: sim_state_after_init 0, sim_state_settled 0, fixture_pos 0, fixture_quat 0, model_body_pos 0, model_body_quat 0, call_state0 0.
- Clean episode with the same cell and noise seed found: 1500 / 1500 (noise seed equal: 1500). First-call chunk (6 rows, normalised) bit-identical to it: 0; max |difference| median 0.0605, range [0.0254, 2.08]; whole-episode executed actions bit-identical: 0.
- Realised image noise (noisy - clean, per call, mean over calls): episodes with noise statistics 1500; sd agent view 2.0065, wrist 2.0154; mean +0.0084 / +0.0056.
- Noisy episodes without a matching clean exact replicate of the same seed: 0.


## N1. Failure rate, noisy vs clean (same scenes)

Mean over scenes of the scene's failure fraction (scene weight 1). clean matched = the same cells and noise seeds as the noisy rollouts; clean exact = all exact replicates of the same scenes. Differences paired per scene. [init] = 95 % bootstrap over scenes within task; [task] = over tasks.

| scope | scenes | noisy episodes | fail % noisy | [init] | fail % clean matched | [init] | noisy - clean matched (points) | [init] | [task] | fail % clean exact | [init] | noisy - clean exact (points) | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pooled | 500 | 1500 | 30.9 | [28.0, 33.7] | 30.9 | [28.0, 33.7] | -0.1 | [-2.1, 2.0] | [-1.9, 1.7] | 31.9 | [29.1, 34.6] | -1.0 | [-2.9, 0.8] | [-3.0, 0.8] |
| KITCHEN/STUDY (5 tasks) | 250 | 750 | 21.3 | [17.7, 25.1] | 21.5 | [17.9, 25.2] | -0.1 | [-2.7, 2.3] | [-3.2, 2.7] | 21.8 | [18.4, 25.4] | -0.4 | [-2.8, 1.9] | [-3.8, 2.1] |
| LIVING_ROOM (5 tasks) | 250 | 750 | 40.4 | [35.9, 45.1] | 40.4 | [35.7, 44.9] | +0.0 | [-3.2, 3.3] | [-2.0, 2.8] | 42.0 | [37.8, 46.1] | -1.6 | [-4.6, 1.3] | [-4.6, 1.0] |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 150 | 7.3 | [2.7, 14.0] | 8.7 | [3.3, 15.3] | -1.3 | [-4.0, 1.3] | - | 8.0 | [2.4, 14.8] | -0.7 | [-3.3, 2.1] | - |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 150 | 6.7 | [2.7, 11.3] | 3.3 | [0.7, 7.3] | +3.3 | [0.7, 6.7] | - | 3.2 | [0.4, 7.2] | +3.5 | [0.9, 6.7] | - |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 150 | 28.0 | [18.7, 38.0] | 33.3 | [23.3, 44.7] | -5.3 | [-14.0, 4.0] | - | 34.0 | [24.0, 44.4] | -6.0 | [-14.7, 2.3] | - |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 150 | 54.7 | [44.0, 64.7] | 52.0 | [42.0, 62.0] | +2.7 | [-4.7, 9.3] | - | 54.0 | [44.0, 63.6] | +0.7 | [-6.3, 6.8] | - |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 150 | 34.0 | [24.0, 44.7] | 36.0 | [26.0, 46.7] | -2.0 | [-8.7, 4.7] | - | 35.0 | [25.3, 45.7] | -1.0 | [-6.7, 4.7] | - |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 150 | 59.3 | [47.3, 71.3] | 60.7 | [49.3, 72.0] | -1.3 | [-9.3, 5.3] | - | 62.0 | [50.7, 72.3] | -2.7 | [-9.0, 3.0] | - |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 150 | 15.3 | [7.3, 24.7] | 15.3 | [7.3, 24.0] | +0.0 | [-5.3, 5.3] | - | 14.3 | [7.3, 22.7] | +1.0 | [-3.0, 5.0] | - |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 150 | 46.0 | [36.0, 56.7] | 40.7 | [30.7, 51.3] | +5.3 | [-2.7, 12.7] | - | 44.3 | [35.3, 53.7] | +1.7 | [-5.0, 8.3] | - |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 150 | 47.3 | [37.3, 58.0] | 49.3 | [39.3, 60.7] | -2.0 | [-10.7, 6.0] | - | 54.3 | [45.3, 63.7] | -7.0 | [-16.0, 1.7] | - |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 150 | 10.0 | [3.3, 18.0] | 10.0 | [4.0, 16.7] | +0.0 | [-3.3, 2.7] | - | 9.6 | [3.2, 16.8] | +0.4 | [-2.8, 3.2] | - |


## N2. Same noise seed: noisy outcome against the clean outcome with the same noise seed

Per scene: disagreement = mean over its noisy rollouts of [noisy outcome != clean outcome of the same cell and noise seed]; fresh noise = mean over its noisy rollouts of the mean over the clean exact replicates with OTHER seeds of [clean outcome of the rollout's seed != replicate outcome] (what a fresh noise seed does on the same scenes); paired difference = disagreement - fresh noise (points). 'perturb definition' = clean seed 0 vs clean seeds 2-5 (results/perturb S2 'fresh noise', 18.5 % on all 500 scenes) on the same scenes. Flips: S->F = clean success, noisy failure. Scene type over the clean exact replicates. Stored references (all 500 scenes, noise seed 0, from results/perturb csv): clean re-run floor 0.0 % [0.0, 0.0]; 0.1 mm displacement 15.8 % [12.8, 18.8]; fresh noise seed (perturb definition) 18.7 % [16.4, 21.1].

| scope | scenes | (cell, seed) pairs | disagree noisy vs clean same seed % | [init] | [task] | flips S->F / F->S | S->F % of clean succ. / F->S % of clean fail. | fresh noise (same scenes) % | [init] | disagree - fresh (points) | [init] | [task] | perturb definition (s0 vs s2-5) % | [init] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pooled | 500 | 1500 | 16.9 | [14.7, 19.2] | [11.0, 22.7] | 126 / 127 | 12.2 / 27.4 | 18.5 | [16.4, 20.5] | -1.6 | [-3.4, 0.2] | [-2.7, -0.5] | 18.7 | [16.4, 21.1] |
| KITCHEN/STUDY (5 tasks) | 250 | 750 | 12.7 | [10.0, 15.3] | [4.0, 23.0] | 47 / 48 | 8.0 / 29.8 | 13.3 | [10.5, 15.9] | -0.6 | [-2.9, 1.7] | [-2.5, 0.8] | 13.9 | [10.8, 17.1] |
| LIVING_ROOM (5 tasks) | 250 | 750 | 21.1 | [17.6, 24.7] | [14.5, 27.7] | 79 / 79 | 17.7 / 26.1 | 23.6 | [20.5, 26.7] | -2.6 | [-5.5, 0.3] | [-4.1, -1.2] | 23.5 | [19.8, 27.3] |
| scene type: never-fail | 244 | 732 | 2.9 | [1.6, 4.2] | [1.3, 5.6] | 21 / 0 | 2.9 / - | 0.0 | [0.0, 0.0] | +2.9 | [1.6, 4.2] | [1.3, 5.6] | 0.0 | [0.0, 0.0] |
| scene type: mixed | 188 | 564 | 38.3 | [34.3, 42.5] | [35.9, 40.6] | 105 / 111 | 34.5 / 42.7 | 49.1 | [47.1, 50.9] | -10.8 | [-14.8, -6.9] | [-14.1, -8.5] | 49.7 | [46.1, 53.8] |
| scene type: always-fail | 68 | 204 | 7.8 | [3.8, 12.0] | [3.2, 15.6] | 0 / 16 | - / 7.8 | 0.0 | [0.0, 0.0] | +7.8 | [3.8, 12.0] | [3.2, 15.6] | 0.0 | [0.0, 0.0] |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 150 | 4.0 | [0.7, 8.0] | - | 2 / 4 | 1.5 / 30.8 | 6.5 | [2.2, 11.7] | -2.5 | [-6.3, 0.8] | - | 7.0 | [2.0, 13.5] |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 150 | 6.0 | [2.0, 11.3] | - | 7 / 2 | 4.8 / 40.0 | 4.5 | [1.0, 8.5] | +1.5 | [-1.8, 4.8] | - | 4.0 | [0.5, 9.0] |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 150 | 20.0 | [12.7, 27.3] | - | 11 / 19 | 11.0 / 38.0 | 19.5 | [12.3, 26.5] | +0.5 | [-7.7, 8.5] | - | 20.5 | [12.0, 29.0] |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 150 | 29.3 | [20.7, 38.0] | - | 24 / 20 | 33.3 / 25.6 | 29.5 | [22.2, 37.2] | -0.2 | [-6.8, 6.0] | - | 31.0 | [22.0, 40.5] |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 150 | 20.7 | [12.7, 28.7] | - | 14 / 17 | 14.6 / 31.5 | 23.3 | [16.3, 30.9] | -2.7 | [-9.6, 4.5] | - | 24.0 | [15.5, 33.5] |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 150 | 17.3 | [10.0, 25.3] | - | 12 / 14 | 20.3 / 15.4 | 18.1 | [11.7, 24.7] | -0.8 | [-7.1, 5.6] | - | 18.0 | [11.0, 26.0] |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 150 | 10.7 | [4.7, 17.3] | - | 8 / 8 | 6.3 / 34.8 | 11.9 | [6.0, 18.1] | -1.2 | [-4.3, 2.1] | - | 9.5 | [4.5, 15.0] |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 150 | 26.7 | [19.3, 34.7] | - | 24 / 16 | 27.0 / 26.2 | 31.9 | [25.1, 38.7] | -5.2 | [-12.1, 1.7] | - | 34.0 | [25.5, 43.0] |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 150 | 30.0 | [21.3, 38.0] | - | 21 / 24 | 27.6 / 32.4 | 32.9 | [25.6, 40.7] | -2.9 | [-10.7, 4.9] | - | 32.0 | [23.5, 40.5] |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 150 | 4.0 | [0.7, 8.0] | - | 3 / 3 | 2.2 / 20.0 | 6.5 | [2.0, 11.7] | -2.5 | [-6.2, 0.3] | - | 7.0 | [1.5, 13.5] |


References (stored, all 500 scenes): re-run floor 0.0 %, 0.1 mm displacement 15.8 %, fresh noise seed 18.7 %.


First policy call (0-based; call c executes env steps 10c..10c+9) at which the executed actions differ from the clean rollout with the same noise seed by more than thr (max over the call's steps and the 7 action dimensions, env action units, common length), median (quartiles) over the pairs that diverge; never = no call of the common length exceeds thr. Last column: difference of the first call's 10 executed actions.


| subset | pairs | div. call thr 0.05 | never | at call 0 | div. call thr 0.2 | never | at call 0 | first-call executed difference |
|---|---|---|---|---|---|---|---|---|
| all | 1500 | 8 (6, 11) | 25 | 0 | 10 (7, 14) | 187 | 0 | 0.006 (0.005, 0.010) |
| scene type: never-fail | 732 | 8 (6, 12) | 25 | 0 | 10 (7, 15) | 159 | 0 | 0.006 (0.005, 0.010) |
| scene type: mixed | 564 | 8 (6, 11) | 0 | 0 | 10 (7, 13) | 18 | 0 | 0.007 (0.005, 0.009) |
| scene type: always-fail | 204 | 8 (6, 11) | 0 | 0 | 11 (7, 14) | 10 | 0 | 0.006 (0.005, 0.010) |
| outcome same | 1247 | 8 (6, 11) | 25 | 0 | 10 (7, 14) | 183 | 0 | 0.006 (0.005, 0.010) |
| outcome flipped | 253 | 7 (5, 11) | 0 | 0 | 10 (7, 13) | 4 | 0 | 0.006 (0.004, 0.009) |


## N3. Within-scene outcome correlation among the noisy rollouts of a scene (pooled pairwise ICC)

rep_analysis A1 pairwise ICC (task rate of the same set, recomputed per resample) on the scenes with >= 2 noisy rollouts; clean matched (same seeds) / clean exact on the SAME scenes; differences use the same resamples. Reference: clean exact on all 500 scenes (= results/rep A1 pooled, asserted).

| scope | scenes | noisy episodes | noisy pairs | ICC noisy | [init] | [task] | ICC clean matched (same seeds) | [init] | noisy - clean matched | [init] | [task] | ICC clean exact | [init] | noisy - clean exact | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pooled | 500 | 1500 | 1500 | 0.452 | [0.378, 0.516] | [0.373, 0.552] | 0.448 | [0.369, 0.510] | +0.004 | [-0.069, 0.081] | [-0.049, 0.051] | 0.479 | [0.414, 0.529] | -0.028 | [-0.092, 0.036] | [-0.083, 0.023] |
| KITCHEN/STUDY (5 tasks) | 250 | 750 | 750 | 0.442 | [0.326, 0.544] | [0.325, 0.620] | 0.455 | [0.336, 0.560] | -0.013 | [-0.134, 0.103] | [-0.123, 0.096] | 0.521 | [0.416, 0.604] | -0.079 | [-0.189, 0.025] | [-0.199, 0.020] |
| LIVING_ROOM (5 tasks) | 250 | 750 | 750 | 0.457 | [0.366, 0.540] | [0.340, 0.641] | 0.443 | [0.343, 0.527] | +0.014 | [-0.079, 0.113] | [-0.030, 0.069] | 0.462 | [0.387, 0.525] | -0.005 | [-0.080, 0.073] | [-0.071, 0.072] |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 150 | 150 | 0.411 | [-0.027, 0.735] | - | 0.495 | [-0.034, 0.804] | -0.083 | [-0.375, 0.236] | - | 0.592 | [0.118, 0.850] | -0.181 | [-0.448, 0.105] | - |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 150 | 150 | 0.143 | [-0.056, 0.340] | - | 0.172 | [-0.034, 0.486] | -0.030 | [-0.288, 0.264] | - | 0.354 | [-0.029, 0.654] | -0.211 | [-0.466, 0.242] | - |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 150 | 150 | 0.438 | [0.245, 0.621] | - | 0.550 | [0.354, 0.735] | -0.112 | [-0.349, 0.130] | - | 0.572 | [0.419, 0.714] | -0.134 | [-0.360, 0.093] | - |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 150 | 150 | 0.408 | [0.223, 0.581] | - | 0.359 | [0.170, 0.541] | +0.049 | [-0.133, 0.236] | - | 0.428 | [0.274, 0.565] | -0.020 | [-0.200, 0.161] | - |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 150 | 150 | 0.406 | [0.206, 0.593] | - | 0.450 | [0.235, 0.635] | -0.044 | [-0.228, 0.138] | - | 0.511 | [0.345, 0.656] | -0.105 | [-0.250, 0.033] | - |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 150 | 150 | 0.668 | [0.494, 0.818] | - | 0.609 | [0.411, 0.774] | +0.060 | [-0.135, 0.269] | - | 0.604 | [0.455, 0.730] | +0.065 | [-0.116, 0.249] | - |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 150 | 150 | 0.641 | [0.369, 0.848] | - | 0.538 | [0.270, 0.762] | +0.103 | [-0.180, 0.392] | - | 0.528 | [0.289, 0.723] | +0.113 | [-0.056, 0.291] | - |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 150 | 150 | 0.329 | [0.145, 0.515] | - | 0.365 | [0.161, 0.545] | -0.035 | [-0.245, 0.186] | - | 0.338 | [0.204, 0.468] | -0.009 | [-0.176, 0.156] | - |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 150 | 150 | 0.331 | [0.141, 0.517] | - | 0.307 | [0.116, 0.489] | +0.025 | [-0.184, 0.238] | - | 0.374 | [0.229, 0.511] | -0.043 | [-0.226, 0.139] | - |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 150 | 150 | 0.778 | [0.340, 1.000] | - | 0.556 | [0.207, 0.827] | +0.222 | [0.000, 0.465] | - | 0.654 | [0.351, 0.873] | +0.123 | [-0.120, 0.342] | - |


Reference: clean exact replicates, all 500 scenes: 0.479 [0.414, 0.529] [task] [0.413, 0.556] (results/rep/A1_icc.csv pooled: 0.479294).


## N4. Noisy outcome against clean outcomes of the same scene

Pooled pairwise ICC (A1 definition) of the pairs (noisy rollout, clean rollout of one scene): (i) same noise seed, (ii) OTHER noise seeds (noisy rollout x every clean exact replicate with another seed); task rate over the episodes entering the pairs, recomputed per resample. Reference: ICC among the clean exact replicates of the same scenes (clean vs clean, different noise by construction). If the image noise changed nothing about how the scene determines success, (ii) would equal the reference.

| scope | scenes | same-noise pairs | ICC (i) same noise | [init] | other-noise pairs | ICC (ii) other noise | [init] | ICC clean vs clean | [init] | (i) - clean | [init] | (ii) - clean | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pooled | 500 | 1500 | 0.522 | [0.453, 0.577] | 6750 | 0.459 | [0.399, 0.509] | 0.479 | [0.414, 0.529] | +0.043 | [-0.008, 0.096] | -0.020 | [-0.055, 0.013] | [-0.075, 0.023] |
| KITCHEN/STUDY (5 tasks) | 250 | 750 | 0.529 | [0.420, 0.616] | 3000 | 0.467 | [0.368, 0.548] | 0.521 | [0.416, 0.604] | +0.008 | [-0.084, 0.102] | -0.055 | [-0.117, 0.004] | [-0.168, 0.034] |
| LIVING_ROOM (5 tasks) | 250 | 750 | 0.518 | [0.431, 0.592] | 3750 | 0.456 | [0.383, 0.519] | 0.462 | [0.387, 0.525] | +0.056 | [-0.008, 0.124] | -0.006 | [-0.047, 0.032] | [-0.057, 0.044] |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 150 | 0.728 | [0.437, 0.912] | 600 | 0.536 | [0.166, 0.790] | 0.592 | [0.118, 0.850] | +0.136 | [-0.097, 0.556] | -0.056 | [-0.178, 0.091] | - |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 150 | 0.368 | [-0.020, 0.653] | 600 | 0.305 | [0.027, 0.557] | 0.354 | [-0.029, 0.654] | +0.014 | [-0.369, 0.614] | -0.049 | [-0.222, 0.210] | - |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 150 | 0.530 | [0.349, 0.679] | 600 | 0.382 | [0.220, 0.539] | 0.572 | [0.419, 0.714] | -0.043 | [-0.231, 0.141] | -0.191 | [-0.335, -0.063] | - |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 150 | 0.411 | [0.225, 0.577] | 600 | 0.466 | [0.338, 0.580] | 0.428 | [0.274, 0.565] | -0.018 | [-0.154, 0.131] | +0.037 | [-0.060, 0.126] | - |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 150 | 0.546 | [0.357, 0.711] | 750 | 0.486 | [0.330, 0.629] | 0.511 | [0.345, 0.656] | +0.035 | [-0.127, 0.194] | -0.025 | [-0.130, 0.067] | - |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 150 | 0.639 | [0.478, 0.781] | 750 | 0.614 | [0.488, 0.727] | 0.604 | [0.455, 0.730] | +0.035 | [-0.082, 0.157] | +0.010 | [-0.069, 0.089] | - |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 150 | 0.589 | [0.313, 0.773] | 750 | 0.602 | [0.346, 0.777] | 0.528 | [0.289, 0.723] | +0.062 | [-0.076, 0.204] | +0.074 | [-0.027, 0.159] | - |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 150 | 0.457 | [0.293, 0.604] | 750 | 0.374 | [0.248, 0.495] | 0.338 | [0.204, 0.468] | +0.119 | [-0.017, 0.258] | +0.036 | [-0.033, 0.100] | - |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 150 | 0.399 | [0.234, 0.560] | 750 | 0.285 | [0.141, 0.421] | 0.374 | [0.229, 0.511] | +0.025 | [-0.129, 0.177] | -0.089 | [-0.192, 0.012] | - |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 150 | 0.778 | [0.479, 0.957] | 600 | 0.706 | [0.330, 0.911] | 0.654 | [0.351, 0.873] | +0.123 | [-0.056, 0.395] | +0.052 | [-0.072, 0.165] | - |


Disagreement (% of pairs with different outcomes, mean over scenes):


| scope | scenes | noisy vs clean same noise % | [init] | noisy vs clean other noise % | [init] | clean vs clean % | [init] | other noise - clean (points) | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|
| pooled | 500 | 16.9 | [14.7, 19.2] | 19.0 | [17.0, 20.8] | 18.0 | [16.0, 19.9] | +1.0 | [-0.2, 2.2] | [-0.6, 2.8] |
| KITCHEN/STUDY (5 tasks) | 250 | 12.7 | [10.0, 15.3] | 14.2 | [11.8, 16.8] | 12.7 | [10.2, 15.2] | +1.5 | [-0.0, 3.2] | [-1.1, 4.9] |
| LIVING_ROOM (5 tasks) | 250 | 21.1 | [17.6, 24.7] | 23.7 | [20.9, 26.4] | 23.3 | [20.3, 26.3] | +0.4 | [-1.3, 2.2] | [-1.6, 2.8] |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 4.0 | [0.7, 8.0] | 6.5 | [2.3, 11.5] | 6.0 | [2.0, 10.8] | +0.5 | [-1.4, 2.6] | - |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 6.0 | [2.0, 11.3] | 6.5 | [2.7, 11.2] | 4.0 | [0.8, 8.0] | +2.5 | [0.4, 5.1] | - |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 20.0 | [12.7, 27.3] | 26.5 | [18.7, 33.8] | 19.2 | [12.0, 26.0] | +7.3 | [1.7, 13.4] | - |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 29.3 | [20.7, 38.0] | 26.5 | [20.5, 32.7] | 28.4 | [21.6, 35.6] | -1.9 | [-6.2, 2.9] | - |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 20.7 | [12.7, 28.7] | 23.2 | [16.1, 29.9] | 22.3 | [15.6, 29.2] | +0.9 | [-3.2, 5.6] | - |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 17.3 | [10.0, 25.3] | 18.4 | [12.7, 24.5] | 18.7 | [12.5, 25.1] | -0.3 | [-3.7, 3.6] | - |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 10.7 | [4.7, 17.3] | 10.0 | [5.1, 15.3] | 11.6 | [5.9, 17.6] | -1.6 | [-4.1, 1.1] | - |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 26.7 | [19.3, 34.7] | 31.1 | [24.9, 37.1] | 32.7 | [26.0, 39.2] | -1.6 | [-4.7, 1.7] | - |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 30.0 | [21.3, 38.0] | 35.7 | [28.7, 42.7] | 31.1 | [24.3, 38.0] | +4.7 | [-0.4, 10.1] | - |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 4.0 | [0.7, 8.0] | 5.2 | [1.3, 9.5] | 6.0 | [1.6, 10.8] | -0.8 | [-2.2, 0.3] | - |


Replicate reference: same-task AUROC % (ties 0.5, pair-weighted over tasks) of an episode scored by the failure fraction of m clean rollouts of its scene with OTHER noise seeds (clean exact replicates; exact average over m-subsets, rep_analysis A2); clean matched episodes scored by the identical pool for comparison (stored clean values on all 500 scenes: m = 1 73.7-74.0, m = 4 84.1-84.6).


| episodes scored | pool | m | episodes | scenes | same-task pairs | AUROC % | [init] | [task] |
|---|---|---|---|---|---|---|---|---|
| noisy episodes | clean exact replicates, other seeds | 1 | 1500 | 500 | 39663 | 73.0 | [70.0, 75.6] | [68.0, 78.3] |
| noisy episodes | clean exact replicates, other seeds | 2 | 1500 | 500 | 39663 | 78.8 | [75.7, 81.5] | [73.1, 84.5] |
| noisy episodes | clean exact replicates, other seeds | 4 | 1500 | 500 | 39663 | 83.2 | [79.9, 85.8] | [77.3, 89.0] |
| noisy episodes | clean exact replicates, other seeds | all | 1500 | 500 | 39663 | 83.8 | [80.5, 86.4] | [78.0, 89.6] |
| clean matched episodes | clean exact replicates, other seeds | 1 | 1500 | 500 | 39674 | 73.6 | [70.4, 76.3] | [69.2, 78.4] |
| clean matched episodes | clean exact replicates, other seeds | 2 | 1500 | 500 | 39674 | 79.6 | [76.1, 82.3] | [74.9, 84.7] |
| clean matched episodes | clean exact replicates, other seeds | 4 | 1500 | 500 | 39674 | 83.9 | [80.1, 86.3] | [78.8, 89.0] |
| clean matched episodes | clean exact replicates, other seeds | all | 1500 | 500 | 39674 | 84.6 | [80.8, 86.9] | [79.6, 89.6] |


Reference, clean exact replicates on all 500 scenes scored by other exact replicates: m = 1 74.0 [70.8, 76.5] (= results/rep_pi0 P3 73.99, asserted); m = 4 84.6 [81.1, 86.7].


## N5. STAC-Single (cumulative chunk-overlap error) among same-task rollouts and on matched pairs

Score = running max up to the cutoff of the cumulative chunk-overlap error (ownaudit_extra.feats tce, = results/rep calls.npz). Same-task AUROC: all (failure, success still running at the cutoff) pairs of a task, pair-weighted over tasks (rep_pi0_analysis P3). Matched pairs: every (failed, successful) pair of rollouts of ONE scene within the set (rep_analysis A4, ties 0.5). q = 0.25 -> 13 calls = 130 steps; q = 0.50 -> 25 calls. [init] 95 % bootstrap. Stored clean values (all 500 scenes): same-task 71.1, matched pairs 60.5 (q = 0.25).

| rollout set | statistic | cutoff | episodes | scenes | pairs | AUROC / share % | [init] |
|---|---|---|---|---|---|---|---|
| noisy | same-task | q=0.25 (13 calls) | 1500 | 500 | 39663 | 69.8 | [65.4, 73.8] |
| noisy | matched pairs | q=0.25 (13 calls) | - | 145 | 290 | 57.2 | [50.0, 63.8] |
| noisy | matched pairs | q=0.50 (25 calls) | - | 108 | 203 | 74.4 | [66.8, 81.3] |
| clean matched (same cells and seeds) | same-task | q=0.25 (13 calls) | 1500 | 500 | 39674 | 69.7 | [65.4, 74.0] |
| clean matched (same cells and seeds) | matched pairs | q=0.25 (13 calls) | - | 146 | 292 | 58.2 | [51.6, 64.6] |
| clean matched (same cells and seeds) | matched pairs | q=0.50 (25 calls) | - | 109 | 209 | 70.8 | [63.5, 77.5] |
| clean exact (same scenes) | same-task | q=0.25 (13 calls) | 2750 | 500 | 138782 | 70.9 | [66.9, 74.4] |
| clean exact (same scenes) | matched pairs | q=0.25 (13 calls) | - | 188 | 1190 | 60.7 | [56.1, 65.0] |
| clean exact (same scenes) | matched pairs | q=0.50 (25 calls) | - | 151 | 815 | 75.5 | [70.8, 80.0] |
| clean exact (all 500 scenes; reference) | same-task | q=0.25 (13 calls) | 2750 | 500 | 138782 | 70.9 | [66.9, 74.4] |
| clean exact (all 500 scenes; reference) | matched pairs | q=0.25 (13 calls) | - | 188 | 1190 | 60.7 | [56.1, 65.0] |
| clean exact (all 500 scenes; reference) | matched pairs | q=0.50 (25 calls) | - | 151 | 815 | 75.5 | [70.8, 80.0] |


Reference rows reproduce results/rep_pi0 P3 and results/rep A4 (asserted).


Files: results/sensor/N0_status.csv, results/sensor/N1_failure_rate.csv, results/sensor/N2_same_noise.csv, results/sensor/N2_divergence.csv, results/sensor/N2_per_episode.csv, results/sensor/N3_icc.csv, results/sensor/N4_cross.csv, results/sensor/N4_replicate_reference.csv, results/sensor/N5_stac_single.csv; per-episode cache <AUDIT_ROOT>/scratch/g0b/out/real_S-F/root/results/sensor/cache. Cache step 15 s, total 27 s.
