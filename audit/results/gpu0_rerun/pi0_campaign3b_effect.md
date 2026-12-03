# π0 checkpoint campaign 3b: GPU-0 episodes re-run on GPU 1 — effect (COMPLETE)

Built 2026-11-21 13:54 by `python scripts/g0f_pi0_effect.py` (CPU).

GPU 0 is broken (DECISIONS.md 2026-11-19); every campaign-3b episode recorded on GPU 0 is re-run on GPU 1 with the same key, noise seed, reset path, preset and code (scripts/rr_pi0_prepare.py, scripts/rr_pi0_chain.sh).

GPU-0 keys: 1,074 = 1,073 keys whose campaign-3b record is a finished GPU-0 episode + 1 key whose campaign-3b record is a crash (no outcome, gpu field None) and whose original outcome is its GPU-0 re-run in campaign3b_rerun_b1 (gpu '0', success False). So every one of the 1,074 keys has a GPU-0 outcome (as in scripts/rr_pi0_check.py); the crash record itself has none.

**COMPLETE: 1074 of 1074 GPU-0 keys have a GPU-1 re-run that passed the check** ({'new': 1074}). Check rows not passing: 0; keys without a re-run yet: 0; scene identical in 1074 of 1074 used re-runs (simulator state after reset / init / settle, fixtures, bodies, XML, first state: difference exactly 0). Every used re-run record has gpu '1': True. Bit-identical trajectories: 32 of 1074. The chain's check (results/gpu0_rerun/pi0_scene_check.csv) passes the same 1074 keys: yes.

First policy call, max |difference| of the action chunk to the original: median 0.00781, max 2.04, zero in 274 of 1074 (same observation, same noise seed, different card).

Coverage of the paired keys: per task {0: 110, 1: 101, 2: 120, 3: 110, 4: 90, 5: 130, 6: 110, 7: 90, 8: 120, 9: 93}; per noise seed {0: 270, 1: 304, 2: 500}.

## 1. Outcomes of the GPU-0 keys

Original (GPU 0) x re-run (GPU 1), 1074 keys

| original (GPU 0) \ re-run (GPU 1) | success | failure | total |
|---|---|---|---|
| success | 402 | 55 | 457 |
| failure | 51 | 566 | 617 |
| total | 453 | 621 | 1074 |

Outcome differs: 106 / 1074 = 9.9 % [8.2, 11.8]; original successes that fail on GPU 1: 55 / 457 = 12.0 % [9.4, 15.3]; original failures that succeed on GPU 1: 51 / 617 = 8.3 % [6.3, 10.7].

Comparison (other policies, complete re-runs): SmolVLA 17 / 4,182 = 0.41 % differ (results/gpu0_rerun/g0d_G2_numbers.md); π0.5 76 / 1,069 = 7.1 % (results/gpu0_rerun/pi05_campaign6_effect.md).

## 2. Reference on a healthy card (GPU-1 x GPU-1, same key)

_validate_gpu1 x _validate_rerun_gpu1: 2 of 2 keys present; outcome differs in 0 of 2. **Tiny (2 keys): no rate can be read from it.** GPU-0 x GPU-0 of the same two keys (_validate x _validate_rerun): differs in 0 of 2. π0.5's healthy-card reference (results/gpu_check, GPU-1 x GPU-1, 96 keys): 2 of 96 differ.

## 3. Failure rate of the GPU-0 keys before (GPU 0) and after (GPU-1 re-run), paired

Difference = after - before (points); 95 % bootstrap over scenes within task.

| task | keys | before | after | difference [bootstrap] |
|---|---|---|---|---|
| t0 LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 110 | 86 / 110 = 78.2 % [69.6, 84.9] | 86 / 110 = 78.2 % [69.6, 84.9] | +0.0 [-6.2, +6.4] |
| t1 LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 101 | 51 / 101 = 50.5 % [40.9, 60.0] | 54 / 101 = 53.5 % [43.8, 62.9] | +3.0 [-2.0, +7.8] |
| t2 KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 120 | 25 / 120 = 20.8 % [14.5, 28.9] | 26 / 120 = 21.7 % [15.2, 29.9] | +0.8 [-5.9, +7.3] |
| t3 KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 110 | 34 / 110 = 30.9 % [23.0, 40.1] | 33 / 110 = 30.0 % [22.2, 39.1] | -0.9 [-7.3, +5.5] |
| t4 LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 90 | 74 / 90 = 82.2 % [73.1, 88.8] | 73 / 90 = 81.1 % [71.8, 87.9] | -1.1 [-4.7, +2.3] |
| t5 STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 130 | 55 / 130 = 42.3 % [34.2, 50.9] | 53 / 130 = 40.8 % [32.7, 49.4] | -1.5 [-6.1, +2.3] |
| t6 LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 110 | 90 / 110 = 81.8 % [73.6, 87.9] | 95 / 110 = 86.4 % [78.7, 91.6] | +4.5 [-1.0, +11.0] |
| t7 LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 90 | 68 / 90 = 75.6 % [65.8, 83.3] | 69 / 90 = 76.7 % [66.9, 84.2] | +1.1 [-3.3, +6.1] |
| t8 KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 120 | 89 / 120 = 74.2 % [65.7, 81.2] | 86 / 120 = 71.7 % [63.0, 79.0] | -2.5 [-8.0, +3.3] |
| t9 KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 93 | 45 / 93 = 48.4 % [38.5, 58.4] | 46 / 93 = 49.5 % [39.5, 59.4] | +1.1 [-6.5, +8.7] |
| **all** | 1074 | 617 / 1074 = 57.4 % [54.5, 60.4] | 621 / 1074 = 57.8 % [54.8, 60.7] | +0.4 [-1.6, +2.3] |

## 4. Whole campaign 3b

- As recorded (GPU 0 + GPU 1; crash key from campaign3b_rerun_b1, as the pipeline did): 864 / 1500 = 57.6 % [55.1, 60.1] failures (pipeline before: 864 / 1,500).
- GPU-1 originals only: 247 / 426 = 58.0 % [53.2, 62.6].
- Valid set (data/pi0_nominal/campaign3b_valid, built 2026-11-21 13:54:09, COMPLETE): 868 / 1500 = 57.9 % [55.4, 60.3] failures; 0 of 1500 keys missing; records with gpu != '1': 0.

## 5. Diagnosis batches and validation sets: before (GPU 0) / after (GPU 1)

| batch | keys | before: successes | after: successes (re-runs present) | paired: outcome differs |
|---|---|---|---|---|
| _diag_replan10 | 100 | 51 / 100 | 51 / 100 | 10 / 100 = 10.0 % [5.5, 17.4] |
| _diag_replan50 | 100 | 41 / 100 | 38 / 100 | 5 / 100 = 5.0 % [2.2, 11.2] |
| _diag_fp32 | 51 | 19 / 51 | 19 / 51 | 0 / 51 = 0.0 % [0.0, 7.0] |
| _validate | 20 | 8 / 20 | 8 / 20 | 2 / 20 = 10.0 % [2.8, 30.1] |
| _validate_rerun | 2 | 1 / 2 | 0 / 2 | 1 / 2 = 50.0 % [9.5, 90.5] |

## 6. LeRobot's own evaluation of the checkpoint (lerobot-eval, LIBERO-10, 10 tasks x 10 episodes)

| setting | before (GPU 0) | after (GPU 1) | per task before -> after |
|---|---|---|---|
| l10_nas50 | 36 / 100 = 36.0 % [27.3, 45.8] successes | 36 / 100 = 36.0 % [27.3, 45.8] successes | t0:2->2 t1:7->7 t2:3->3 t3:7->7 t4:1->1 t5:4->4 t6:6->6 t7:0->0 t8:3->3 t9:3->3 |
| l10_nas10 | 45 / 100 = 45.0 % [35.6, 54.8] successes | 44 / 100 = 44.0 % [34.7, 53.8] successes | t0:3->3 t1:6->6 t2:7->7 t3:9->9 t4:0->0 t5:8->8 t6:3->3 t7:2->2 t8:3->2 t9:4->4 |

Files: results/gpu0_rerun/pi0_campaign3b_effect.md, results/gpu0_rerun/pi0_campaign3b_effect_pairs.csv, results/gpu0_rerun/pi0_campaign3b_effect_tasks.csv.

