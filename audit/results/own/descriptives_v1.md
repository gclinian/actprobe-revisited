# Descriptives v1 (own SmolVLA nominal campaign)

Built 2026-11-20 10:55 by scripts/own_descriptives.py from results/own/dataset_v1 (4000 episodes, libero_10: 1000, libero_spatial: 1000, libero_goal: 1000, libero_object: 1000) and results/own/labels_v1.jsonl. The campaign is still running: all numbers are interim. `*` = fewer than 100 within-task failure/success pairs.

## Success rate per task (Wilson 95 % CI) and episode length in policy calls
| suite | task | n | succ | rate | 95 % CI | calls success: median [q25, q75] | calls failure: median | step limit |
|---|---|---|---|---|---|---|---|---|
| libero_10 | LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato | 100 | 42 | 0.42 | [0.33, 0.52] | 27 [27, 32] | 50.0 | 500 |
| libero_10 | LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_but | 100 | 84 | 0.84 | [0.76, 0.90] | 25 [24, 26] | 50.0 | 500 |
| libero_10 | KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | 100 | 93 | 0.93 | [0.86, 0.97] | 25 [24, 25] | 50.0 | 500 |
| libero_10 | KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_th | 100 | 95 | 0.95 | [0.89, 0.98] | 22 [22, 24] | 50.0 | 500 |
| libero_10 | LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_p | 100 | 55 | 0.55 | [0.45, 0.64] | 23 [23, 24] | 50.0 | 500 |
| libero_10 | STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 100 | 90 | 0.90 | [0.83, 0.94] | 18 [17, 19] | 50.0 | 500 |
| libero_10 | LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 100 | 45 | 0.45 | [0.36, 0.55] | 22 [22, 24] | 50.0 | 500 |
| libero_10 | LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 100 | 61 | 0.61 | [0.51, 0.70] | 25 [24, 30] | 50.0 | 500 |
| libero_10 | KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 100 | 49 | 0.49 | [0.39, 0.59] | 39 [38, 41] | 50.0 | 500 |
| libero_10 | KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave | 100 | 74 | 0.74 | [0.65, 0.82] | 26 [26, 29] | 50.0 | 500 |
| libero_spatial | pick_up_the_black_bowl_between_the_plate_and_the_ramekin_and | 100 | 94 | 0.94 | [0.88, 0.97] | 8 [8, 8] | 22.0 | 220 |
| libero_spatial | pick_up_the_black_bowl_next_to_the_ramekin_and_place_it_on_t | 100 | 93 | 0.93 | [0.86, 0.97] | 11 [11, 12] | 22.0 | 220 |
| libero_spatial | pick_up_the_black_bowl_from_table_center_and_place_it_on_the | 100 | 97 | 0.97 | [0.92, 0.99] | 10 [10, 10] | 22.0 | 220 |
| libero_spatial | pick_up_the_black_bowl_on_the_cookie_box_and_place_it_on_the | 100 | 95 | 0.95 | [0.89, 0.98] | 9 [9, 9] | 22.0 | 220 |
| libero_spatial | pick_up_the_black_bowl_in_the_top_drawer_of_the_wooden_cabin | 100 | 62 | 0.62 | [0.52, 0.71] | 14 [13, 14] | 22.0 | 220 |
| libero_spatial | pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_pl | 100 | 5 | 0.05 | [0.02, 0.11] | 18 [15, 20] | 22.0 | 220 |
| libero_spatial | pick_up_the_black_bowl_next_to_the_cookie_box_and_place_it_o | 100 | 95 | 0.95 | [0.89, 0.98] | 11 [11, 11] | 22.0 | 220 |
| libero_spatial | pick_up_the_black_bowl_on_the_stove_and_place_it_on_the_plat | 100 | 83 | 0.83 | [0.74, 0.89] | 13 [12, 13] | 22.0 | 220 |
| libero_spatial | pick_up_the_black_bowl_next_to_the_plate_and_place_it_on_the | 100 | 79 | 0.79 | [0.70, 0.86] | 10 [10, 10] | 22.0 | 220 |
| libero_spatial | pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on | 100 | 83 | 0.83 | [0.74, 0.89] | 12 [12, 13] | 22.0 | 220 |
| libero_goal | open_the_middle_drawer_of_the_cabinet | 100 | 96 | 0.96 | [0.90, 0.98] | 13 [12, 13] | 30.0 | 300 |
| libero_goal | put_the_bowl_on_the_stove | 100 | 97 | 0.97 | [0.92, 0.99] | 9 [9, 10] | 30.0 | 300 |
| libero_goal | put_the_wine_bottle_on_top_of_the_cabinet | 100 | 81 | 0.81 | [0.72, 0.87] | 9 [9, 10] | 30.0 | 300 |
| libero_goal | open_the_top_drawer_and_put_the_bowl_inside | 100 | 78 | 0.78 | [0.69, 0.85] | 19 [18, 19] | 30.0 | 300 |
| libero_goal | put_the_bowl_on_top_of_the_cabinet | 100 | 93 | 0.93 | [0.86, 0.97] | 9 [9, 9] | 30.0 | 300 |
| libero_goal | push_the_plate_to_the_front_of_the_stove | 100 | 97 | 0.97 | [0.92, 0.99] | 14 [13, 14] | 30.0 | 300 |
| libero_goal | put_the_cream_cheese_in_the_bowl | 100 | 65 | 0.65 | [0.55, 0.74] | 9 [9, 10] | 30.0 | 300 |
| libero_goal | turn_on_the_stove | 100 | 96 | 0.96 | [0.90, 0.98] | 8 [8, 8] | 30.0 | 300 |
| libero_goal | put_the_bowl_on_the_plate | 100 | 94 | 0.94 | [0.88, 0.97] | 8 [8, 9] | 30.0 | 300 |
| libero_goal | put_the_wine_bottle_on_the_rack | 100 | 77 | 0.77 | [0.68, 0.84] | 14 [13, 15] | 30.0 | 300 |
| libero_object | pick_up_the_alphabet_soup_and_place_it_in_the_basket | 100 | 92 | 0.92 | [0.85, 0.96] | 14 [14, 15] | 28.0 | 280 |
| libero_object | pick_up_the_cream_cheese_and_place_it_in_the_basket | 100 | 100 | 1.00 | [0.96, 1.00] | 13 [13, 16] | - | 280 |
| libero_object | pick_up_the_salad_dressing_and_place_it_in_the_basket | 100 | 87 | 0.87 | [0.79, 0.92] | 12 [12, 12] | 28.0 | 280 |
| libero_object | pick_up_the_bbq_sauce_and_place_it_in_the_basket | 100 | 97 | 0.97 | [0.92, 0.99] | 13 [13, 14] | 28.0 | 280 |
| libero_object | pick_up_the_ketchup_and_place_it_in_the_basket | 100 | 93 | 0.93 | [0.86, 0.97] | 14 [14, 15] | 28.0 | 280 |
| libero_object | pick_up_the_tomato_sauce_and_place_it_in_the_basket | 100 | 88 | 0.88 | [0.80, 0.93] | 14 [13, 16] | 28.0 | 280 |
| libero_object | pick_up_the_butter_and_place_it_in_the_basket | 100 | 100 | 1.00 | [0.96, 1.00] | 15 [15, 15] | - | 280 |
| libero_object | pick_up_the_milk_and_place_it_in_the_basket | 100 | 94 | 0.94 | [0.88, 0.97] | 13 [13, 14] | 28.0 | 280 |
| libero_object | pick_up_the_chocolate_pudding_and_place_it_in_the_basket | 100 | 86 | 0.86 | [0.78, 0.91] | 15 [15, 15] | 28.0 | 280 |
| libero_object | pick_up_the_orange_juice_and_place_it_in_the_basket | 100 | 93 | 0.93 | [0.86, 0.97] | 13 [12, 13] | 28.0 | 280 |
| libero_10 | **all tasks** | 1000 | 688 | 0.69 | [0.66, 0.72] | 25 | 50.0 | |
| libero_goal | **all tasks** | 1000 | 874 | 0.87 | [0.85, 0.89] | 10 | 30.0 | |
| libero_object | **all tasks** | 1000 | 930 | 0.93 | [0.91, 0.94] | 14 | 28.0 | |
| libero_spatial | **all tasks** | 1000 | 786 | 0.79 | [0.76, 0.81] | 11 | 22.0 | |

Failures always run to the step limit (episodes end only at success or the limit), so failure length = limit / 10 calls.

## AUROC of the running max over the first K calls (normalised chunks, `_n`), failure positive
Cell = pooled / within-task. Episodes: those with n_calls >= K.

| feature | K=1 | K=3 | K=5 | K=10 | K=20 |
|---|---|---|---|---|---|
| tce | 0.500 / 0.500 | 0.602 / 0.521 | 0.620 / 0.585 | 0.793 / 0.764 | 0.791 / 0.723 |
| cumtce | 0.500 / 0.500 | 0.603 / 0.522 | 0.623 / 0.582 | 0.792 / 0.765 | 0.822 / 0.773 |
| acm_exec | 0.444 / 0.513 | 0.489 / 0.468 | 0.495 / 0.464 | 0.475 / 0.405 | 0.375 / 0.366 |
| disp_exec | 0.458 / 0.507 | 0.459 / 0.501 | 0.480 / 0.496 | 0.665 / 0.636 | 0.725 / 0.590 |
| disp_chunk | 0.506 / 0.516 | 0.518 / 0.530 | 0.544 / 0.538 | 0.713 / 0.704 | 0.742 / 0.663 |
| contrast_exec | 0.422 / 0.469 | 0.397 / 0.473 | 0.408 / 0.463 | 0.570 / 0.549 | 0.615 / 0.518 |
| contrast_chunk | 0.409 / 0.508 | 0.417 / 0.525 | 0.448 / 0.513 | 0.529 / 0.555 | 0.659 / 0.534 |

Counts: K=1: n=4000 (722 fail), pooled pairs 2366716, within pairs 43476 in 38 tasks; K=3: n=4000 (722 fail), pooled pairs 2366716, within pairs 43476 in 38 tasks; K=5: n=4000 (722 fail), pooled pairs 2366716, within pairs 43476 in 38 tasks; K=10: n=3378 (722 fail), pooled pairs 1917632, within pairs 38194 in 38 tasks; K=20: n=1388 (722 fail), pooled pairs 480852, within pairs 17771 in 25 tasks

## AUROC of the running max over the first K calls (real action units, `_e`), failure positive
Cell = pooled / within-task. Episodes: those with n_calls >= K.

| feature | K=1 | K=3 | K=5 | K=10 | K=20 |
|---|---|---|---|---|---|
| tce | 0.500 / 0.500 | 0.559 / 0.520 | 0.611 / 0.578 | 0.819 / 0.770 | 0.827 / 0.731 |
| cumtce | 0.500 / 0.500 | 0.559 / 0.512 | 0.608 / 0.563 | 0.821 / 0.761 | 0.858 / 0.770 |
| acm_exec | 0.443 / 0.516 | 0.436 / 0.480 | 0.437 / 0.478 | 0.435 / 0.392 | 0.537 / 0.294 |
| disp_exec | 0.444 / 0.522 | 0.445 / 0.521 | 0.470 / 0.507 | 0.648 / 0.614 | 0.719 / 0.596 |
| disp_chunk | 0.512 / 0.526 | 0.514 / 0.527 | 0.535 / 0.528 | 0.751 / 0.703 | 0.793 / 0.700 |
| contrast_exec | 0.359 / 0.482 | 0.352 / 0.499 | 0.450 / 0.487 | 0.622 / 0.618 | 0.640 / 0.552 |
| contrast_chunk | 0.433 / 0.507 | 0.396 / 0.498 | 0.415 / 0.488 | 0.516 / 0.552 | 0.735 / 0.587 |

Counts: K=1: n=4000 (722 fail), pooled pairs 2366716, within pairs 43476 in 38 tasks; K=3: n=4000 (722 fail), pooled pairs 2366716, within pairs 43476 in 38 tasks; K=5: n=4000 (722 fail), pooled pairs 2366716, within pairs 43476 in 38 tasks; K=10: n=3378 (722 fail), pooled pairs 1917632, within pairs 38194 in 38 tasks; K=20: n=1388 (722 fail), pooled pairs 480852, within pairs 17771 in 25 tasks

## Within-task AUROC by failure type (failures of the type vs successes of the same task; `_n`)

### no_engage (32 failures in 5 tasks)

| feature | K=1 | K=3 | K=5 | K=10 | K=20 |
|---|---|---|---|---|---|
| tce | 0.500 | 0.605 | 0.658 | 0.987 | 0.712 |
| cumtce | 0.500 | 0.617 | 0.668 | 0.991 | 0.983 |
| acm_exec | 0.454 | 0.347 | 0.398 | 0.310 | 0.051 |
| disp_exec | 0.553 | 0.552 | 0.536 | 0.636 | 0.161 |
| disp_chunk | 0.570 | 0.581 | 0.578 | 0.870 | 0.907 |
| contrast_exec | 0.481 | 0.457 | 0.415 | 0.582 | 0.381 |
| contrast_chunk | 0.507 | 0.509 | 0.478 | 0.710 | 0.534 |

Within-task pairs: K=1: 2339 pairs (32 fail); K=3: 2339 pairs (32 fail); K=5: 2339 pairs (32 fail); K=10: 1975 pairs (32 fail); K=20: 118 pairs (32 fail)

### wrong_object (44 failures in 7 tasks)

| feature | K=1 | K=3 | K=5 | K=10 | K=20 |
|---|---|---|---|---|---|
| tce | 0.500 | 0.495 | 0.572 | 0.795 | 0.829 |
| cumtce | 0.500 | 0.483 | 0.549 | 0.833 | 0.883 |
| acm_exec | 0.623 | 0.616 | 0.587 | 0.350 | 0.283 |
| disp_exec | 0.607 | 0.606 | 0.616 | 0.738 | 0.660 |
| disp_chunk | 0.609 | 0.548 | 0.507 | 0.712 | 0.804 |
| contrast_exec | 0.578 | 0.634 | 0.595 | 0.570 | 0.802 |
| contrast_chunk | 0.611 | 0.699 | 0.661 | 0.574 | 0.552 |

Within-task pairs: K=1: 1207 pairs (44 fail); K=3: 1207 pairs (44 fail); K=5: 1207 pairs (44 fail); K=10: 1207 pairs (44 fail); K=20: 703 pairs (44 fail)

### grasp_fail (347 failures in 33 tasks)

| feature | K=1 | K=3 | K=5 | K=10 | K=20 |
|---|---|---|---|---|---|
| tce | 0.500 | 0.531 | 0.585 | 0.848 | 0.743 |
| cumtce | 0.500 | 0.526 | 0.584 | 0.851 | 0.794 |
| acm_exec | 0.496 | 0.468 | 0.467 | 0.369 | 0.322 |
| disp_exec | 0.484 | 0.480 | 0.479 | 0.703 | 0.597 |
| disp_chunk | 0.513 | 0.526 | 0.543 | 0.776 | 0.710 |
| contrast_exec | 0.468 | 0.461 | 0.479 | 0.596 | 0.517 |
| contrast_chunk | 0.493 | 0.522 | 0.508 | 0.544 | 0.552 |

Within-task pairs: K=1: 20308 pairs (347 fail); K=3: 20308 pairs (347 fail); K=5: 20308 pairs (347 fail); K=10: 18295 pairs (347 fail); K=20: 8503 pairs (347 fail)

### lost_object (130 failures in 25 tasks)

| feature | K=1 | K=3 | K=5 | K=10 | K=20 |
|---|---|---|---|---|---|
| tce | 0.500 | 0.478 | 0.552 | 0.679 | 0.722 |
| cumtce | 0.500 | 0.476 | 0.536 | 0.667 | 0.771 |
| acm_exec | 0.495 | 0.487 | 0.491 | 0.496 | 0.399 |
| disp_exec | 0.502 | 0.500 | 0.477 | 0.598 | 0.603 |
| disp_chunk | 0.499 | 0.561 | 0.547 | 0.636 | 0.575 |
| contrast_exec | 0.457 | 0.471 | 0.455 | 0.517 | 0.596 |
| contrast_chunk | 0.490 | 0.471 | 0.487 | 0.536 | 0.620 |

Within-task pairs: K=1: 8314 pairs (130 fail); K=3: 8314 pairs (130 fail); K=5: 8314 pairs (130 fail); K=10: 7077 pairs (130 fail); K=20: 2740 pairs (130 fail)

### misplace (108 failures in 15 tasks)

| feature | K=1 | K=3 | K=5 | K=10 | K=20 |
|---|---|---|---|---|---|
| tce | 0.500 | 0.525 | 0.550 | 0.588 | 0.649 |
| cumtce | 0.500 | 0.542 | 0.561 | 0.603 | 0.682 |
| acm_exec | 0.542 | 0.439 | 0.451 | 0.486 | 0.478 |
| disp_exec | 0.515 | 0.494 | 0.501 | 0.496 | 0.567 |
| disp_chunk | 0.500 | 0.473 | 0.485 | 0.549 | 0.613 |
| contrast_exec | 0.429 | 0.456 | 0.416 | 0.499 | 0.513 |
| contrast_chunk | 0.498 | 0.554 | 0.534 | 0.567 | 0.526 |

Within-task pairs: K=1: 7196 pairs (108 fail); K=3: 7196 pairs (108 fail); K=5: 7196 pairs (108 fail); K=10: 6002 pairs (108 fail); K=20: 3329 pairs (108 fail)

### undone (8 failures in 5 tasks)

| feature | K=1 | K=3 | K=5 | K=10 | K=20 |
|---|---|---|---|---|---|
| tce | 0.500 | 0.410 | 0.585 | 0.803 | 0.681 |
| cumtce | 0.500 | 0.401 | 0.463 | 0.743 | 0.769 |
| acm_exec | 0.455 | 0.315 | 0.390 | 0.293 | 0.401 |
| disp_exec | 0.539 | 0.559 | 0.457 | 0.426 | 0.703 |
| disp_chunk | 0.701 | 0.621 | 0.641 | 0.776 | 0.685 |
| contrast_exec | 0.752 | 0.639 | 0.486 | 0.302 | 0.304 |
| contrast_chunk | 0.738 | 0.705 | 0.667 | 0.530 | 0.392 |

Within-task pairs: K=1: 451 pairs (8 fail); K=3: 451 pairs (8 fail); K=5: 451 pairs (8 fail); K=10: 451 pairs (8 fail); K=20: 451 pairs (8 fail)

### articulation_fail (13 failures in 4 tasks)

| feature | K=1 | K=3 | K=5 | K=10 | K=20 |
|---|---|---|---|---|---|
| tce | 0.500 | 0.514 | 0.706 | 0.573 | 0.762 |
| cumtce | 0.500 | 0.519 | 0.688 | 0.460 | 0.825 |
| acm_exec | 0.449 | 0.531 | 0.391 | 0.361 | 0.378 |
| disp_exec | 0.565 | 0.562 | 0.547 | 0.602 | 0.533 |
| disp_chunk | 0.595 | 0.672 | 0.574 | 0.658 | 0.729 |
| contrast_exec | 0.409 | 0.601 | 0.451 | 0.483 | 0.388 |
| contrast_chunk | 0.591 | 0.560 | 0.549 | 0.623 | 0.437 |

Within-task pairs: K=1: 1199 pairs (13 fail); K=3: 1199 pairs (13 fail); K=5: 1199 pairs (13 fail); K=10: 831 pairs (13 fail); K=20: 627 pairs (13 fail)

### carry_no_place (15 failures in 7 tasks)

| feature | K=1 | K=3 | K=5 | K=10 | K=20 |
|---|---|---|---|---|---|
| tce | 0.500 | 0.550 | 0.611 | 0.651 | 0.669 |
| cumtce | 0.500 | 0.581 | 0.638 | 0.646 | 0.650 |
| acm_exec | 0.681 | 0.544 | 0.460 | 0.368 | 0.221 |
| disp_exec | 0.516 | 0.518 | 0.520 | 0.634 | 0.631 |
| disp_chunk | 0.493 | 0.520 | 0.515 | 0.627 | 0.481 |
| contrast_exec | 0.520 | 0.412 | 0.432 | 0.455 | 0.459 |
| contrast_chunk | 0.502 | 0.527 | 0.532 | 0.582 | 0.519 |

Within-task pairs: K=1: 1074 pairs (15 fail); K=3: 1074 pairs (15 fail); K=5: 1074 pairs (15 fail); K=10: 1000 pairs (15 fail); K=20: 366 pairs (15 fail)

### stall (1 failures in 1 tasks)

| feature | K=1 | K=3 | K=5 | K=10 | K=20 |
|---|---|---|---|---|---|
| tce | 0.500* | 0.026* | 0.675* | 0.364* | 0.000* |
| cumtce | 0.500* | 0.039* | 0.429* | 0.143* | 0.000* |
| acm_exec | 0.870* | 0.935* | 0.935* | 0.935* | 0.000* |
| disp_exec | 0.844* | 0.844* | 0.844* | 0.831* | 1.000* |
| disp_chunk | 0.779* | 0.779* | 0.766* | 0.753* | 0.000* |
| contrast_exec | 0.909* | 0.104* | 0.104* | 0.104* | 0.000* |
| contrast_chunk | 0.766* | 0.766* | 0.766* | 0.766* | 1.000* |

Within-task pairs: K=1: 77 pairs (1 fail); K=3: 77 pairs (1 fail); K=5: 77 pairs (1 fail); K=10: 77 pairs (1 fail); K=20: 1 pairs (1 fail)

### slow (17 failures in 7 tasks)

| feature | K=1 | K=3 | K=5 | K=10 | K=20 |
|---|---|---|---|---|---|
| tce | 0.500 | 0.465 | 0.683 | 0.754 | 0.735 |
| cumtce | 0.500 | 0.441 | 0.647 | 0.783 | 0.834 |
| acm_exec | 0.672 | 0.505 | 0.421 | 0.293 | 0.220 |
| disp_exec | 0.666 | 0.656 | 0.671 | 0.606 | 0.507 |
| disp_chunk | 0.569 | 0.469 | 0.560 | 0.521 | 0.519 |
| contrast_exec | 0.477 | 0.506 | 0.502 | 0.434 | 0.273 |
| contrast_chunk | 0.581 | 0.421 | 0.431 | 0.420 | 0.263 |

Within-task pairs: K=1: 879 pairs (17 fail); K=3: 879 pairs (17 fail); K=5: 879 pairs (17 fail); K=10: 847 pairs (17 fail); K=20: 501 pairs (17 fail)

### other (7 failures in 4 tasks)

| feature | K=1 | K=3 | K=5 | K=10 | K=20 |
|---|---|---|---|---|---|
| tce | 0.500 | 0.674 | 0.868 | 0.630 | 0.748 |
| cumtce | 0.500 | 0.683 | 0.889 | 0.736 | 0.819 |
| acm_exec | 0.685 | 0.410 | 0.306 | 0.301 | 0.623 |
| disp_exec | 0.428 | 0.403 | 0.417 | 0.421 | 0.595 |
| disp_chunk | 0.245 | 0.373 | 0.604 | 0.734 | 0.590 |
| contrast_exec | 0.637 | 0.660 | 0.565 | 0.530 | 0.412 |
| contrast_chunk | 0.764 | 0.655 | 0.532 | 0.470 | 0.278 |

Within-task pairs: K=1: 432 pairs (7 fail); K=3: 432 pairs (7 fail); K=5: 432 pairs (7 fail); K=10: 432 pairs (7 fail); K=20: 432 pairs (7 fail)

Label counts used: {'grasp_fail': 347, 'success': 3278, 'slow': 17, 'wrong_object': 44, 'lost_object': 130, 'other': 7, 'undone': 8, 'articulation_fail': 13, 'misplace': 108, 'carry_no_place': 15, 'no_engage': 32, 'stall': 1}

Notes: K counts policy calls (call k covers steps 10k..10k+9); the tce of call 0 is 0 by definition, so tce / cumtce at K=1 carry no information (0.5). Successes shorter than K calls drop out at K (selection: at large K the remaining successes are the slow ones). Within-task AUROC = sum over tasks of concordant pairs / sum of pairs (cv_lib.fold_stats). Runtime 3.5s.
