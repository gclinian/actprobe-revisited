# Effect of the GPU-1 re-run: SmolVLA campaign2

Written by scripts/g0s_effect.py ([exp-G0S]) at 2026-11-20 07:06. All 1030 GPU-0 keys re-run and checked.

Scenes not identical (initial simulator state / fixture / body poses differ from the original): **0** of 1030; they are excluded from the per-task table below.

## Original (GPU 0) against re-run (GPU 1)

- **campaign2: GPU-0 original vs GPU-1 re-run (all checked pairs)** (n = 1030): outcome orig S/re-run S 718, S/F 2, F/S 2, F/F 308; differing outcomes 4 = 0.4 % [0.2, 1.0] (Wilson 95 %)
  - length: identical 1010 of 1030; mean (re-run - orig) -0.1, median +0; |diff| median / 75 % / 90 % / max 0 / 0 / 0 / 121; mean |diff| when both succeed 0.2
  - first chunk (executed row, env space, fp16): zero in 1029 of 1030 (all six rows zero in 1029); max-abs-diff quantiles 50/75/90/99/100 %: 0 / 0 / 0 / 0 / 0.00409
  - all chunks of the episode identical: 971 of 1030; first differing call (where they differ) min/25/50/75/max: 0 / 7 / 17 / 37 / 49
  - scenes not identical: 0

## Failure rate before / after, per task (scene-identical pairs; paired difference after - before, bootstrap 95 % over scenes = (task, init) within task)

| task | n | scenes | failure before | failure after | difference | 95 % interval |
|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | 90 | 50 | 6.7 % | 6.7 % | +0.0 | [+0.0, +0.0] |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_ | 100 | 50 | 3.0 % | 3.0 % | +0.0 | [+0.0, +0.0] |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close | 80 | 40 | 31.2 % | 31.2 % | +0.0 | [+0.0, +0.0] |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 120 | 50 | 57.5 % | 57.5 % | +0.0 | [-3.5, +4.2] |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box | 120 | 50 | 29.2 % | 29.2 % | +0.0 | [+0.0, +0.0] |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_ | 110 | 50 | 60.9 % | 60.9 % | +0.0 | [+0.0, +0.0] |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the | 110 | 50 | 12.7 % | 12.7 % | +0.0 | [+0.0, +0.0] |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yel | 70 | 40 | 42.9 % | 42.9 % | +0.0 | [+0.0, +0.0] |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolat | 90 | 50 | 56.7 % | 56.7 % | +0.0 | [+0.0, +0.0] |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_ | 140 | 50 | 7.1 % | 7.1 % | +0.0 | [+0.0, +0.0] |
| **all** | 1030 | 480 | 30.1 % | 30.1 % | +0.0 | [-0.4, +0.5] (stratified by task) |

## Yardstick: GPU 1 -> GPU 1 plain re-runs (same statistics)

- (b) this agent's repeat test (_rr_validate, GPU 1 re-run vs GPU 1 re-run): 2 pairs
- (c) earlier GPU-1 validation re-runs of GPU-1 campaign keys: 9 pairs
- (a) campaign 4 delta 0 vs campaign 1 seed 0, both GPU 1: 0 pairs

- **(b) this agent's repeat test (_rr_validate, GPU 1 re-run vs GPU 1 re-run)** (n = 2): outcome orig S/re-run S 2, S/F 0, F/S 0, F/F 0; differing outcomes 0 = 0.0 % [0.0, 65.8] (Wilson 95 %)
  - length: identical 1 of 2; mean (re-run - orig) -3.0, median -3; |diff| median / 75 % / 90 % / max 3 / 4 / 5 / 6; mean |diff| when both succeed 3.0
  - first chunk (executed row, env space, fp16): zero in 2 of 2 (all six rows zero in 2); max-abs-diff quantiles 50/75/90/99/100 %: 0 / 0 / 0 / 0 / 0
  - all chunks of the episode identical: 1 of 2; first differing call (where they differ) min/25/50/75/max: 16 / 16 / 16 / 16 / 16
  - scenes not identical: 0
- **(c) earlier GPU-1 validation re-runs of GPU-1 campaign keys** (n = 9): outcome orig S/re-run S 8, S/F 0, F/S 0, F/F 1; differing outcomes 0 = 0.0 % [0.0, 29.9] (Wilson 95 %)
  - length: identical 9 of 9; mean (re-run - orig) +0.0, median +0; |diff| median / 75 % / 90 % / max 0 / 0 / 0 / 0; mean |diff| when both succeed 0.0
  - first chunk (executed row, env space, fp16): zero in 9 of 9 (all six rows zero in 9); max-abs-diff quantiles 50/75/90/99/100 %: 0 / 0 / 0 / 0 / 0
  - all chunks of the episode identical: 9 of 9; first differing call (where they differ) min/25/50/75/max: -
  - scenes not identical: 0

Notes: chunks are stored as float16, so first-chunk differences below float16 resolution are invisible. 'Differing outcome' compares the success flag (requested goal reached). The Wilson interval treats episodes as independent; outcomes from one scene are correlated, so it is somewhat too narrow.
