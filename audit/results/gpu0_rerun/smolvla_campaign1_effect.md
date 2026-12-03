# Effect of the GPU-1 re-run: SmolVLA campaign1

Written by scripts/g0s_effect.py ([exp-G0S]) at 2026-11-20 10:47. All 1900 GPU-0 keys re-run and checked.

Scenes not identical (initial simulator state / fixture / body poses differ from the original): **0** of 1900; they are excluded from the per-task table below.

## Original (GPU 0) against re-run (GPU 1)

- **campaign1: GPU-0 original vs GPU-1 re-run (all checked pairs)** (n = 1900): outcome orig S/re-run S 1527, S/F 4, F/S 4, F/F 365; differing outcomes 8 = 0.4 % [0.2, 0.8] (Wilson 95 %)
  - length: identical 1853 of 1900; mean (re-run - orig) +0.2, median +0; |diff| median / 75 % / 90 % / max 0 / 0 / 0 / 202; mean |diff| when both succeed 0.3
  - first chunk (executed row, env space, fp16): zero in 1899 of 1900 (all six rows zero in 1899); max-abs-diff quantiles 50/75/90/99/100 %: 0 / 0 / 0 / 0 / 0.00403
  - all chunks of the episode identical: 1799 of 1900; first differing call (where they differ) min/25/50/75/max: 0 / 5 / 7 / 10 / 49
  - scenes not identical: 0

## Failure rate before / after, per task (scene-identical pairs; paired difference after - before, bootstrap 95 % over scenes = (task, init) within task)

| task | n | scenes | failure before | failure after | difference | 95 % interval |
|---|---|---|---|---|---|---|
| open_the_middle_drawer_of_the_cabinet | 30 | 20 | 0.0 % | 0.0 % | +0.0 | [+0.0, +0.0] |
| open_the_top_drawer_and_put_the_bowl_inside | 70 | 40 | 24.3 % | 24.3 % | +0.0 | [+0.0, +0.0] |
| push_the_plate_to_the_front_of_the_stove | 50 | 40 | 4.0 % | 4.0 % | +0.0 | [+0.0, +0.0] |
| put_the_bowl_on_the_plate | 30 | 30 | 3.3 % | 3.3 % | +0.0 | [+0.0, +0.0] |
| put_the_bowl_on_the_stove | 60 | 40 | 3.3 % | 3.3 % | +0.0 | [+0.0, +0.0] |
| put_the_bowl_on_top_of_the_cabinet | 20 | 10 | 5.0 % | 5.0 % | +0.0 | [+0.0, +0.0] |
| put_the_cream_cheese_in_the_bowl | 50 | 40 | 40.0 % | 42.0 % | +2.0 | [+0.0, +6.1] |
| put_the_wine_bottle_on_the_rack | 60 | 50 | 23.3 % | 25.0 % | +1.7 | [-5.5, +9.4] |
| put_the_wine_bottle_on_top_of_the_cabinet | 50 | 40 | 14.0 % | 14.0 % | +0.0 | [+0.0, +0.0] |
| turn_on_the_stove | 30 | 20 | 6.7 % | 6.7 % | +0.0 | [+0.0, +0.0] |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | 40 | 30 | 7.5 % | 7.5 % | +0.0 | [+0.0, +0.0] |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_ | 60 | 40 | 3.3 % | 3.3 % | +0.0 | [+0.0, +0.0] |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close | 40 | 40 | 17.5 % | 17.5 % | +0.0 | [+0.0, +0.0] |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 60 | 50 | 48.3 % | 46.7 % | -1.7 | [-5.3, +0.0] |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box | 60 | 40 | 46.7 % | 46.7 % | +0.0 | [+0.0, +0.0] |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_ | 40 | 40 | 60.0 % | 60.0 % | +0.0 | [+0.0, +0.0] |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the | 60 | 40 | 21.7 % | 21.7 % | +0.0 | [+0.0, +0.0] |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yel | 40 | 40 | 40.0 % | 40.0 % | +0.0 | [+0.0, +0.0] |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolat | 40 | 40 | 57.5 % | 57.5 % | +0.0 | [+0.0, +0.0] |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_ | 60 | 50 | 8.3 % | 8.3 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_alphabet_soup_and_place_it_in_the_basket | 30 | 30 | 10.0 % | 10.0 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_bbq_sauce_and_place_it_in_the_basket | 60 | 50 | 3.3 % | 3.3 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_butter_and_place_it_in_the_basket | 30 | 30 | 0.0 % | 0.0 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_chocolate_pudding_and_place_it_in_the_basket | 70 | 50 | 14.3 % | 14.3 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_cream_cheese_and_place_it_in_the_basket | 50 | 50 | 0.0 % | 0.0 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_ketchup_and_place_it_in_the_basket | 60 | 40 | 6.7 % | 6.7 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_milk_and_place_it_in_the_basket | 50 | 50 | 6.0 % | 6.0 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_orange_juice_and_place_it_in_the_basket | 50 | 30 | 8.0 % | 8.0 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_salad_dressing_and_place_it_in_the_basket | 30 | 30 | 10.0 % | 10.0 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_tomato_sauce_and_place_it_in_the_basket | 50 | 40 | 16.0 % | 16.0 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_black_bowl_between_the_plate_and_the_ramekin_and_place_it_ | 50 | 50 | 10.0 % | 10.0 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_black_bowl_from_table_center_and_place_it_on_the_plate | 50 | 50 | 4.0 % | 4.0 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_black_bowl_in_the_top_drawer_of_the_wooden_cabinet_and_pla | 50 | 40 | 42.0 % | 42.0 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_black_bowl_next_to_the_cookie_box_and_place_it_on_the_plat | 60 | 50 | 6.7 % | 6.7 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_black_bowl_next_to_the_plate_and_place_it_on_the_plate | 40 | 30 | 25.0 % | 25.0 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_black_bowl_next_to_the_ramekin_and_place_it_on_the_plate | 30 | 20 | 10.0 % | 10.0 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_black_bowl_on_the_cookie_box_and_place_it_on_the_plate | 30 | 30 | 6.7 % | 6.7 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_plate | 50 | 40 | 96.0 % | 96.0 % | +0.0 | [+0.0, +0.0] |
| pick_up_the_black_bowl_on_the_stove_and_place_it_on_the_plate | 40 | 30 | 17.5 % | 15.0 % | -2.5 | [-7.9, +0.0] |
| pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on_the_plate | 70 | 50 | 20.0 % | 20.0 % | +0.0 | [+0.0, +0.0] |
| **all** | 1900 | 1530 | 19.4 % | 19.4 % | +0.0 | [-0.3, +0.3] (stratified by task) |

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
