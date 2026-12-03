# Failure taxonomy v3 (own SmolVLA nominal campaign)

Built 2026-11-20 10:55 by scripts/own_label_failures.py from 4000 finished episodes (722 failures). Labels: results/own/labels_v3.jsonl; timelines: results/own/timeline_v3/. Counts grow with the campaign; deadlines (t_fail of no_engage / grasp_fail / articulation_fail / slow / other) are recomputed from the slowest successful episode of each task on every run.

## Predicate verification (replayed logged states vs logged `cond`)

| suite | outcome | episodes | steps | steps where AND(predicates) != cond | episodes with any mismatch | predicate eval errors | mean touch agreement | min touch agreement |
|---|---|---|---|---|---|---|---|---|
| libero_10 | success | 688 | 175433 | 33 | 33 | 0 | 0.9985 | 0.9865 |
| libero_10 | failure | 312 | 156000 | 1 | 1 | 0 | 0.9978 | 0.9830 |
| libero_spatial | success | 786 | 82785 | 359 | 318 | 0 | 0.9992 | 0.9919 |
| libero_spatial | failure | 214 | 47080 | 0 | 0 | 0 | 0.9982 | 0.9900 |
| libero_goal | success | 874 | 96450 | 167 | 138 | 0 | 0.9992 | 0.9863 |
| libero_goal | failure | 126 | 37800 | 3 | 2 | 0 | 0.9990 | 0.9933 |
| libero_object | success | 930 | 127145 | 35 | 35 | 0 | 0.9996 | 0.9931 |
| libero_object | failure | 70 | 19600 | 0 | 0 | 0 | 0.9992 | 0.9908 |


Touch agreement = fraction of (step, object) cells where the replayed gripper contact (mj_forward on the logged state) equals the campaign's logged contact flag (taken right after env.step).


## Goal predicates per task

| task | eps | succ | #pred | predicates (BDDL order P1..) | typical order | slowest-success first-hold step per pred |
|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | 100 | 93 | 2 | turnon flat_stove_1; on moka_pot_1 flat_stove_1_cook_region | P1,P2 | 128/397 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_ | 100 | 95 | 2 | close white_cabinet_1_bottom_region; in akita_black_bowl_1 white_cabinet_1_bottom_region | P2,P1 | 411/200 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close | 100 | 74 | 2 | in white_yellow_mug_1 microwave_1_heating_region; close microwave_1 | P1,P2 | 341/455 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 100 | 49 | 3 | on moka_pot_1 flat_stove_1_cook_region; on moka_pot_2 flat_stove_1_cook_region; turnon flat_stove_1 [holds at start in 100/100 eps] | P3,P2,P1 | 481/243/0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box | 100 | 61 | 2 | in alphabet_soup_1 basket_1_contain_region; in cream_cheese_1 basket_1_contain_region | P1,P2 | 280/433 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_ | 100 | 42 | 2 | in alphabet_soup_1 basket_1_contain_region; in tomato_sauce_1 basket_1_contain_region | P1,P2 | 251/482 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the | 100 | 84 | 2 | in cream_cheese_1 basket_1_contain_region; in butter_1 basket_1_contain_region | P1,P2 | 247/418 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yel | 100 | 55 | 2 | on porcelain_mug_1 plate_1; on white_yellow_mug_1 plate_2 | P1,P2 | 173/479 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolat | 100 | 45 | 2 | on porcelain_mug_1 plate_1; on chocolate_pudding_1 living_room_table_plate_right_region | P1,P2 | 310/340 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_ | 100 | 90 | 1 | in black_book_1 desk_caddy_1_back_contain_region | P1 | 366 |
| pick_up_the_black_bowl_between_the_plate_and_the_ramekin_and_place_it_ | 100 | 94 | 1 | on akita_black_bowl_1 plate_1 | P1 | 175 |
| pick_up_the_black_bowl_from_table_center_and_place_it_on_the_plate | 100 | 97 | 1 | on akita_black_bowl_1 plate_1 | P1 | 159 |
| pick_up_the_black_bowl_in_the_top_drawer_of_the_wooden_cabinet_and_pla | 100 | 62 | 1 | on akita_black_bowl_1 plate_1 | P1 | 155 |
| pick_up_the_black_bowl_next_to_the_cookie_box_and_place_it_on_the_plat | 100 | 95 | 1 | on akita_black_bowl_1 plate_1 | P1 | 120 |
| pick_up_the_black_bowl_next_to_the_plate_and_place_it_on_the_plate | 100 | 79 | 1 | on akita_black_bowl_1 plate_1 | P1 | 205 |
| pick_up_the_black_bowl_next_to_the_ramekin_and_place_it_on_the_plate | 100 | 93 | 1 | on akita_black_bowl_1 plate_1 | P1 | 153 |
| pick_up_the_black_bowl_on_the_cookie_box_and_place_it_on_the_plate | 100 | 95 | 1 | on akita_black_bowl_1 plate_1 | P1 | 139 |
| pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_plate | 100 | 5 | 1 | on akita_black_bowl_1 plate_1 | P1 | 218 |
| pick_up_the_black_bowl_on_the_stove_and_place_it_on_the_plate | 100 | 83 | 1 | on akita_black_bowl_1 plate_1 | P1 | 197 |
| pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on_the_plate | 100 | 83 | 1 | on akita_black_bowl_1 plate_1 | P1 | 204 |
| open_the_middle_drawer_of_the_cabinet | 100 | 96 | 1 | open wooden_cabinet_1_middle_region | P1 | 256 |
| open_the_top_drawer_and_put_the_bowl_inside | 100 | 78 | 1 | in akita_black_bowl_1 wooden_cabinet_1_top_region | P1 | 289 |
| push_the_plate_to_the_front_of_the_stove | 100 | 97 | 1 | on plate_1 main_table_stove_front_region | P1 | 228 |
| put_the_bowl_on_the_plate | 100 | 94 | 1 | on akita_black_bowl_1 plate_1 | P1 | 216 |
| put_the_bowl_on_the_stove | 100 | 97 | 1 | on akita_black_bowl_1 flat_stove_1_cook_region | P1 | 127 |
| put_the_bowl_on_top_of_the_cabinet | 100 | 93 | 1 | on akita_black_bowl_1 wooden_cabinet_1_top_side | P1 | 158 |
| put_the_cream_cheese_in_the_bowl | 100 | 65 | 1 | on cream_cheese_1 akita_black_bowl_1 | P1 | 289 |
| put_the_wine_bottle_on_the_rack | 100 | 77 | 1 | on wine_bottle_1 wine_rack_1_top_region | P1 | 293 |
| put_the_wine_bottle_on_top_of_the_cabinet | 100 | 81 | 1 | on wine_bottle_1 wooden_cabinet_1_top_side | P1 | 97 |
| turn_on_the_stove | 100 | 96 | 1 | turnon flat_stove_1 | P1 | 185 |
| pick_up_the_alphabet_soup_and_place_it_in_the_basket | 100 | 92 | 1 | in alphabet_soup_1 basket_1_contain_region | P1 | 271 |
| pick_up_the_bbq_sauce_and_place_it_in_the_basket | 100 | 97 | 1 | in bbq_sauce_1 basket_1_contain_region | P1 | 225 |
| pick_up_the_butter_and_place_it_in_the_basket | 100 | 100 | 1 | in butter_1 basket_1_contain_region | P1 | 194 |
| pick_up_the_chocolate_pudding_and_place_it_in_the_basket | 100 | 86 | 1 | in chocolate_pudding_1 basket_1_contain_region | P1 | 183 |
| pick_up_the_cream_cheese_and_place_it_in_the_basket | 100 | 100 | 1 | in cream_cheese_1 basket_1_contain_region | P1 | 205 |
| pick_up_the_ketchup_and_place_it_in_the_basket | 100 | 93 | 1 | in ketchup_1 basket_1_contain_region | P1 | 193 |
| pick_up_the_milk_and_place_it_in_the_basket | 100 | 94 | 1 | in milk_1 basket_1_contain_region | P1 | 179 |
| pick_up_the_orange_juice_and_place_it_in_the_basket | 100 | 93 | 1 | in orange_juice_1 basket_1_contain_region | P1 | 229 |
| pick_up_the_salad_dressing_and_place_it_in_the_basket | 100 | 87 | 1 | in salad_dressing_1 basket_1_contain_region | P1 | 157 |
| pick_up_the_tomato_sauce_and_place_it_in_the_basket | 100 | 88 | 1 | in tomato_sauce_1 basket_1_contain_region | P1 | 231 |


## Failure type x task (failed episodes; last col = successes)

| task | eps | fail | no_engage | wrong_object | fixture_collision | grasp_fail | lost_object | misplace | undone | articulation_fail | carry_no_place | stall | slow | other | succ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | 100 | 7 |  |  |  | 6 |  |  | 1 |  |  |  |  |  | 93 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_th | 100 | 5 |  |  |  |  |  |  |  | 5 |  |  |  |  | 95 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave | 100 | 26 |  |  |  | 11 | 9 | 2 | 1 | 2 |  |  |  | 1 | 74 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 100 | 51 |  |  |  | 38 | 1 | 2 | 1 |  | 3 |  | 6 |  | 49 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 100 | 39 |  |  |  | 31 | 3 | 1 |  |  | 2 |  | 2 |  | 61 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato | 100 | 58 |  | 9 |  | 43 | 5 |  |  |  |  |  | 1 |  | 42 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_but | 100 | 16 |  | 3 |  | 5 | 5 | 1 |  |  |  |  |  | 2 | 84 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_p | 100 | 45 |  |  |  | 13 | 1 | 18 | 1 |  | 7 | 4 |  | 1 | 55 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 100 | 55 |  |  |  | 26 |  | 18 | 4 |  |  | 5 |  | 2 | 45 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 100 | 10 |  |  |  | 6 | 2 |  |  |  | 2 |  |  |  | 90 |
| pick_up_the_black_bowl_between_the_plate_and_the_ramekin_and | 100 | 6 |  |  |  | 3 |  | 2 |  |  |  |  | 1 |  | 94 |
| pick_up_the_black_bowl_from_table_center_and_place_it_on_the | 100 | 3 |  |  |  | 2 | 1 |  |  |  |  |  |  |  | 97 |
| pick_up_the_black_bowl_in_the_top_drawer_of_the_wooden_cabin | 100 | 38 |  | 3 | 14 | 17 |  | 3 |  |  | 1 |  |  |  | 62 |
| pick_up_the_black_bowl_next_to_the_cookie_box_and_place_it_o | 100 | 5 |  | 1 |  | 1 |  | 3 |  |  |  |  |  |  | 95 |
| pick_up_the_black_bowl_next_to_the_plate_and_place_it_on_the | 100 | 21 |  |  |  | 8 |  | 11 |  |  |  |  | 2 |  | 79 |
| pick_up_the_black_bowl_next_to_the_ramekin_and_place_it_on_t | 100 | 7 |  |  |  | 3 |  | 4 |  |  |  |  |  |  | 93 |
| pick_up_the_black_bowl_on_the_cookie_box_and_place_it_on_the | 100 | 5 |  |  |  | 2 |  | 3 |  |  |  |  |  |  | 95 |
| pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_pl | 100 | 95 |  | 26 |  | 50 | 3 | 13 |  |  |  |  | 3 |  | 5 |
| pick_up_the_black_bowl_on_the_stove_and_place_it_on_the_plat | 100 | 17 | 2 |  |  | 10 | 1 | 4 |  |  |  |  |  |  | 83 |
| pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on | 100 | 17 |  |  |  | 2 | 2 | 11 |  |  | 2 |  |  |  | 83 |
| open_the_middle_drawer_of_the_cabinet | 100 | 4 | 2 |  |  |  |  |  |  | 2 |  |  |  |  | 96 |
| open_the_top_drawer_and_put_the_bowl_inside | 100 | 22 | 2 | 1 |  | 2 | 2 |  |  | 12 | 2 |  | 1 |  | 78 |
| push_the_plate_to_the_front_of_the_stove | 100 | 3 |  |  |  |  |  | 3 |  |  |  |  |  |  | 97 |
| put_the_bowl_on_the_plate | 100 | 6 |  |  |  | 2 |  | 4 |  |  |  |  |  |  | 94 |
| put_the_bowl_on_the_stove | 100 | 3 |  |  |  | 2 | 1 |  |  |  |  |  |  |  | 97 |
| put_the_bowl_on_top_of_the_cabinet | 100 | 7 |  |  |  | 2 | 1 | 4 |  |  |  |  |  |  | 93 |
| put_the_cream_cheese_in_the_bowl | 100 | 35 |  |  |  | 16 | 11 | 5 |  |  | 3 |  |  |  | 65 |
| put_the_wine_bottle_on_the_rack | 100 | 23 |  |  |  | 11 |  | 10 |  |  | 1 | 1 |  |  | 77 |
| put_the_wine_bottle_on_top_of_the_cabinet | 100 | 19 | 5 | 2 |  | 12 |  |  |  |  |  |  |  |  | 81 |
| turn_on_the_stove | 100 | 4 |  |  |  |  |  |  |  | 4 |  |  |  |  | 96 |
| pick_up_the_alphabet_soup_and_place_it_in_the_basket | 100 | 8 |  |  |  | 4 | 1 |  |  |  | 2 |  | 1 |  | 92 |
| pick_up_the_bbq_sauce_and_place_it_in_the_basket | 100 | 3 |  |  |  | 2 | 1 |  |  |  |  |  |  |  | 97 |
| pick_up_the_butter_and_place_it_in_the_basket | 100 | 0 |  |  |  |  |  |  |  |  |  |  |  |  | 100 |
| pick_up_the_chocolate_pudding_and_place_it_in_the_basket | 100 | 14 |  |  |  | 14 |  |  |  |  |  |  |  |  | 86 |
| pick_up_the_cream_cheese_and_place_it_in_the_basket | 100 | 0 |  |  |  |  |  |  |  |  |  |  |  |  | 100 |
| pick_up_the_ketchup_and_place_it_in_the_basket | 100 | 7 |  |  |  | 7 |  |  |  |  |  |  |  |  | 93 |
| pick_up_the_milk_and_place_it_in_the_basket | 100 | 6 |  |  |  | 4 | 2 |  |  |  |  |  |  |  | 94 |
| pick_up_the_orange_juice_and_place_it_in_the_basket | 100 | 7 |  |  |  | 7 |  |  |  |  |  |  |  |  | 93 |
| pick_up_the_salad_dressing_and_place_it_in_the_basket | 100 | 13 |  |  |  | 12 | 1 |  |  |  |  |  |  |  | 87 |
| pick_up_the_tomato_sauce_and_place_it_in_the_basket | 100 | 12 |  | 1 |  | 10 | 1 |  |  |  |  |  |  |  | 88 |
| **total** | 4000 | 722 | 11 | 46 | 14 | 384 | 54 | 122 | 8 | 25 | 25 | 10 | 17 | 6 | 3278 |


**other: 6 / 722 failures (0.8 %).**


## Sub-types and flags

| type | sub-type | n |
|---|---|---|
| articulation_fail | implicit_open_no_part_contact | 4 |
| articulation_fail | implicit_open_partial | 8 |
| articulation_fail | partial_motion | 9 |
| articulation_fail | touched_no_motion | 4 |
| carry_no_place | - | 25 |
| fixture_collision | joint_moved | 14 |
| grasp_fail | failed_attempt | 312 |
| grasp_fail | no_attempt | 33 |
| grasp_fail | slip | 39 |
| lost_object | - | 54 |
| misplace | far | 39 |
| misplace | near_miss | 80 |
| misplace | pushed_not_in_region | 3 |
| no_engage | - | 11 |
| other | lifted_but_unclassified | 3 |
| other | subject_never_touched | 3 |
| slow | carrying_at_end | 13 |
| slow | subject_never_touched | 4 |
| stall | holding_object | 10 |
| undone | - | 8 |
| wrong_object | after_progress | 3 |
| wrong_object | first_lift | 29 |
| wrong_object | non_goal_fixture | 2 |
| wrong_object | non_goal_only | 12 |


| type | n | ends in stall (>=100 steps) | slow flag (milestone in last 10 % of limit) | median gripper switches |
|---|---|---|---|---|
| no_engage | 11 | 4 | 0 | 10 |
| wrong_object | 46 | 3 | 1 | 10 |
| fixture_collision | 14 | 0 | 0 | 10 |
| grasp_fail | 384 | 43 | 6 | 14 |
| lost_object | 54 | 7 | 4 | 10 |
| misplace | 122 | 15 | 6 | 5 |
| undone | 8 | 4 | 1 | 12 |
| articulation_fail | 25 | 9 | 2 | 4 |
| carry_no_place | 25 | 0 | 0 | 3 |
| stall | 10 | 10 | 0 | 3 |
| slow | 17 | 0 | 17 | 11 |
| other | 6 | 2 | 0 | 19 |
| success | 3278 | 3 |  | 1 |


## Stage (number of goal predicates holding at the end) of failures

| task | #pred | stage 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | 2 |  | 7 |  | - |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_th | 2 |  | 5 |  | - |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave | 2 | 21 | 5 |  | - |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 3 |  | 11 | 40 |  |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 2 | 21 | 18 |  | - |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato | 2 | 47 | 11 |  | - |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_but | 2 | 7 | 9 |  | - |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_p | 2 | 10 | 35 |  | - |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 2 | 22 | 33 |  | - |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 1 | 10 |  | - | - |
| pick_up_the_black_bowl_between_the_plate_and_the_ramekin_and | 1 | 6 |  | - | - |
| pick_up_the_black_bowl_from_table_center_and_place_it_on_the | 1 | 3 |  | - | - |
| pick_up_the_black_bowl_in_the_top_drawer_of_the_wooden_cabin | 1 | 38 |  | - | - |
| pick_up_the_black_bowl_next_to_the_cookie_box_and_place_it_o | 1 | 5 |  | - | - |
| pick_up_the_black_bowl_next_to_the_plate_and_place_it_on_the | 1 | 21 |  | - | - |
| pick_up_the_black_bowl_next_to_the_ramekin_and_place_it_on_t | 1 | 7 |  | - | - |
| pick_up_the_black_bowl_on_the_cookie_box_and_place_it_on_the | 1 | 5 |  | - | - |
| pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_pl | 1 | 95 |  | - | - |
| pick_up_the_black_bowl_on_the_stove_and_place_it_on_the_plat | 1 | 17 |  | - | - |
| pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on | 1 | 17 |  | - | - |
| open_the_middle_drawer_of_the_cabinet | 1 | 4 |  | - | - |
| open_the_top_drawer_and_put_the_bowl_inside | 1 | 22 |  | - | - |
| push_the_plate_to_the_front_of_the_stove | 1 | 3 |  | - | - |
| put_the_bowl_on_the_plate | 1 | 6 |  | - | - |
| put_the_bowl_on_the_stove | 1 | 3 |  | - | - |
| put_the_bowl_on_top_of_the_cabinet | 1 | 7 |  | - | - |
| put_the_cream_cheese_in_the_bowl | 1 | 35 |  | - | - |
| put_the_wine_bottle_on_the_rack | 1 | 23 |  | - | - |
| put_the_wine_bottle_on_top_of_the_cabinet | 1 | 19 |  | - | - |
| turn_on_the_stove | 1 | 4 |  | - | - |
| pick_up_the_alphabet_soup_and_place_it_in_the_basket | 1 | 8 |  | - | - |
| pick_up_the_bbq_sauce_and_place_it_in_the_basket | 1 | 3 |  | - | - |
| pick_up_the_chocolate_pudding_and_place_it_in_the_basket | 1 | 14 |  | - | - |
| pick_up_the_ketchup_and_place_it_in_the_basket | 1 | 7 |  | - | - |
| pick_up_the_milk_and_place_it_in_the_basket | 1 | 6 |  | - | - |
| pick_up_the_orange_juice_and_place_it_in_the_basket | 1 | 7 |  | - | - |
| pick_up_the_salad_dressing_and_place_it_in_the_basket | 1 | 13 |  | - | - |
| pick_up_the_tomato_sauce_and_place_it_in_the_basket | 1 | 12 |  | - | - |


Type x stage: articulation_fail/s0: 18, articulation_fail/s1: 7, carry_no_place/s0: 16, carry_no_place/s1: 7, carry_no_place/s2: 2, fixture_collision/s0: 14, grasp_fail/s0: 283, grasp_fail/s1: 70, grasp_fail/s2: 31, lost_object/s0: 44, lost_object/s1: 10, misplace/s0: 99, misplace/s1: 23, no_engage/s0: 11, other/s0: 2, other/s1: 4, slow/s0: 8, slow/s1: 3, slow/s2: 6, stall/s0: 5, stall/s1: 5, undone/s0: 5, undone/s1: 2, undone/s2: 1, wrong_object/s0: 43, wrong_object/s1: 3


## t_fail relative to the step limit (t_fail / max_steps)

| type | n | min / q25 / median / q75 / max | histogram, 10 bins of 0.1 | t_fail basis |
|---|---|---|---|---|
| no_engage | 11 | 0.15 / 0.15 / 0.17 / 0.47 / 0.48 | 0 7 0 0 4 0 0 0 0 0 | slowest success (11) |
| wrong_object | 46 | 0.09 / 0.20 / 0.42 / 0.49 / 0.88 | 3 9 3 5 15 3 4 3 1 0 | first lift of a non-goal object (29); first engagement of a non-goal object (12); first non-goal engagement after the last progress event (3); first contact with an engaged non-goal fixture (2) |
| fixture_collision | 14 | 0.17 / 0.18 / 0.18 / 0.20 / 0.21 | 0 11 3 0 0 0 0 0 0 0 | first contact with the fixture that supports / contains the goal object (14) |
| grasp_fail | 384 | 0.17 / 0.35 / 0.52 / 0.82 / 0.98 | 0 21 12 126 18 38 33 34 98 4 | slowest success (345); first grasp slip (release after a carry < 10 steps or < 5 cm) (39) |
| lost_object | 54 | 0.17 / 0.29 / 0.37 / 0.55 / 0.97 | 0 3 16 10 7 8 3 5 1 1 | first drop (release mid-air + fall) after a transport (54) |
| misplace | 122 | 0.20 / 0.34 / 0.49 / 0.59 / 0.99 | 0 0 27 13 22 31 8 11 4 6 | last release of the focus subject (119); slowest success (3) |
| undone | 8 | 0.26 / 0.33 / 0.42 / 0.50 / 0.87 | 0 0 2 1 3 1 0 0 1 0 | step after the focus predicate last held (stably) (8) |
| articulation_fail | 25 | 0.62 / 0.82 / 0.91 / 0.96 / 0.96 | 0 0 0 0 0 0 4 0 7 14 | slowest success (25) |
| carry_no_place | 25 | 0.35 / 0.73 / 0.96 / 0.96 / 0.98 | 0 0 0 1 1 2 0 3 0 18 | slowest success (25) |
| stall | 10 | 0.24 / 0.27 / 0.43 / 0.55 / 0.69 | 0 0 4 0 3 1 2 0 0 0 | start of the final stall (10) |
| slow | 17 | 0.80 / 0.93 / 0.96 / 0.96 / 0.99 | 0 0 0 0 0 0 0 1 2 14 | slowest success (17) |
| other | 6 | 0.35 / 0.64 / 0.68 / 0.80 / 0.84 | 0 0 0 1 0 0 3 0 2 0 | slowest success (6) |
| ALL | 722 | 0.09 / 0.35 / 0.50 / 0.77 / 0.99 | 3 51 67 157 73 84 57 57 116 57 | slowest success (432); last release of the focus subject (119); first drop (release mid-air + fall) after a transport (54); first grasp slip (release after a carry < 10 steps or < 5 cm) (39); first lift of a non-goal object (29); first contact with the fixture that supports / contains the goal object (14); first engagement of a non-goal object (12); start of the final stall (10); step after the focus predicate last held (stably) (8); first non-goal engagement after the last progress event (3); first contact with an engaged non-goal fixture (2) |


## misplace: final xy distance subject -> target reference (cm)

KITCHEN_SCENE8_put_both_m/init4: 8.9, KITCHEN_SCENE8_put_both_m/init23: 8.3, LIVING_ROOM_SCENE1_put_bo/init11: 3.3, LIVING_ROOM_SCENE5_put_th/init6: 3.7, LIVING_ROOM_SCENE5_put_th/init7: 3.4, LIVING_ROOM_SCENE5_put_th/init11: 4.0, LIVING_ROOM_SCENE5_put_th/init12: 3.4, LIVING_ROOM_SCENE5_put_th/init18: 4.2, LIVING_ROOM_SCENE5_put_th/init24: 3.5, LIVING_ROOM_SCENE5_put_th/init26: 4.3, LIVING_ROOM_SCENE5_put_th/init32: 3.4, LIVING_ROOM_SCENE5_put_th/init47: 3.1, LIVING_ROOM_SCENE5_put_th/init49: 3.4, LIVING_ROOM_SCENE6_put_th/init3: 3.8, LIVING_ROOM_SCENE6_put_th/init10: 5.0, LIVING_ROOM_SCENE6_put_th/init11: 4.0, LIVING_ROOM_SCENE6_put_th/init12: 3.8, LIVING_ROOM_SCENE6_put_th/init24: 3.1, LIVING_ROOM_SCENE6_put_th/init25: 3.3, LIVING_ROOM_SCENE6_put_th/init45: 3.1, KITCHEN_SCENE6_put_the_ye/init39: 22.1, KITCHEN_SCENE6_put_the_ye/init46: 22.9, LIVING_ROOM_SCENE2_put_bo/init18: 41.9, LIVING_ROOM_SCENE5_put_th/init0: 3.2, LIVING_ROOM_SCENE5_put_th/init1: 4.5, LIVING_ROOM_SCENE5_put_th/init11: 4.2, LIVING_ROOM_SCENE5_put_th/init12: 3.2, LIVING_ROOM_SCENE5_put_th/init13: 3.2, LIVING_ROOM_SCENE5_put_th/init18: 5.2, LIVING_ROOM_SCENE5_put_th/init26: 5.0, LIVING_ROOM_SCENE5_put_th/init32: 3.8, LIVING_ROOM_SCENE6_put_th/init10: 5.3, LIVING_ROOM_SCENE6_put_th/init11: 3.1, LIVING_ROOM_SCENE6_put_th/init12: 3.9, LIVING_ROOM_SCENE6_put_th/init13: 5.2, LIVING_ROOM_SCENE6_put_th/init22: 3.5, LIVING_ROOM_SCENE6_put_th/init24: 3.3, LIVING_ROOM_SCENE6_put_th/init27: 4.8, LIVING_ROOM_SCENE6_put_th/init29: 3.3, LIVING_ROOM_SCENE6_put_th/init37: 3.1, LIVING_ROOM_SCENE6_put_th/init40: 3.4, LIVING_ROOM_SCENE6_put_th/init43: 3.3, pick_up_the_black_bowl_be/init2: 3.4, pick_up_the_black_bowl_be/init22: 3.3, pick_up_the_black_bowl_in/init6: 3.1, pick_up_the_black_bowl_ne/init25: 3.2, pick_up_the_black_bowl_ne/init43: 3.0, pick_up_the_black_bowl_ne/init12: 3.7, pick_up_the_black_bowl_ne/init23: 4.8, pick_up_the_black_bowl_ne/init29: 5.0, pick_up_the_black_bowl_ne/init34: 3.5, pick_up_the_black_bowl_ne/init23: 3.1, pick_up_the_black_bowl_ne/init26: 3.8, pick_up_the_black_bowl_on/init13: 3.1, pick_up_the_black_bowl_on/init42: 3.2, pick_up_the_black_bowl_on/init0: 10.5, pick_up_the_black_bowl_on/init5: 4.9, pick_up_the_black_bowl_on/init9: 5.1, pick_up_the_black_bowl_on/init19: 4.1, pick_up_the_black_bowl_on/init25: 4.8, pick_up_the_black_bowl_on/init27: 7.3, pick_up_the_black_bowl_on/init5: 5.3, pick_up_the_black_bowl_on/init5: 3.5, pick_up_the_black_bowl_on/init18: 4.2, pick_up_the_black_bowl_on/init25: 3.1, pick_up_the_black_bowl_on/init28: 4.8, pick_up_the_black_bowl_on/init42: 3.5, pick_up_the_black_bowl_on/init43: 5.1, pick_up_the_black_bowl_in/init17: 3.6, pick_up_the_black_bowl_in/init44: 4.4, pick_up_the_black_bowl_ne/init28: 3.6, pick_up_the_black_bowl_ne/init8: 3.0, pick_up_the_black_bowl_ne/init12: 4.6, pick_up_the_black_bowl_ne/init15: 3.2, pick_up_the_black_bowl_ne/init23: 3.4, pick_up_the_black_bowl_ne/init28: 3.4, pick_up_the_black_bowl_ne/init43: 3.4, pick_up_the_black_bowl_ne/init44: 4.2, pick_up_the_black_bowl_ne/init26: 4.4, pick_up_the_black_bowl_ne/init47: 3.4, pick_up_the_black_bowl_on/init34: 3.4, pick_up_the_black_bowl_on/init1: 6.6, pick_up_the_black_bowl_on/init8: 5.5, pick_up_the_black_bowl_on/init22: 4.8, pick_up_the_black_bowl_on/init33: 4.6, pick_up_the_black_bowl_on/init38: 6.5, pick_up_the_black_bowl_on/init39: 5.6, pick_up_the_black_bowl_on/init43: 5.5, pick_up_the_black_bowl_on/init24: 3.3, pick_up_the_black_bowl_on/init32: 3.7, pick_up_the_black_bowl_on/init37: 3.7, pick_up_the_black_bowl_on/init5: 4.8, pick_up_the_black_bowl_on/init13: 3.7, pick_up_the_black_bowl_on/init18: 3.6, pick_up_the_black_bowl_on/init22: 3.8, pick_up_the_black_bowl_on/init34: 3.9, put_the_bowl_on_the_plate/init7: 3.3, put_the_bowl_on_the_plate/init9: 3.1, put_the_bowl_on_top_of_th/init23: 10.5, put_the_bowl_on_top_of_th/init40: 10.7, put_the_bowl_on_top_of_th/init47: 9.8, put_the_cream_cheese_in_t/init4: 5.9, put_the_cream_cheese_in_t/init23: 5.6, put_the_wine_bottle_on_th/init16: 10.8, put_the_wine_bottle_on_th/init27: 1.6, put_the_wine_bottle_on_th/init44: 9.2, put_the_wine_bottle_on_th/init49: 5.8, push_the_plate_to_the_fro/init1: 13.6, push_the_plate_to_the_fro/init17: 4.8, push_the_plate_to_the_fro/init35: 25.2, put_the_bowl_on_the_plate/init8: 3.0, put_the_bowl_on_the_plate/init30: 3.1, put_the_bowl_on_top_of_th/init47: 12.2, put_the_cream_cheese_in_t/init4: 6.0, put_the_cream_cheese_in_t/init5: 10.2, put_the_cream_cheese_in_t/init40: 8.9, put_the_wine_bottle_on_th/init16: 13.3, put_the_wine_bottle_on_th/init19: 7.2, put_the_wine_bottle_on_th/init21: 7.3, put_the_wine_bottle_on_th/init29: 6.4, put_the_wine_bottle_on_th/init41: 5.4, put_the_wine_bottle_on_th/init44: 10.3


## Task stats from successes (deadlines = slowest successful episode)

| task | succ | D_engage | D_lift per subject | lift rate in successes |
|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | 93 | 64 | moka_pot_1 370 | moka_pot_1 1.0 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_th | 95 | 93 | akita_black_bowl_1 151 | akita_black_bowl_1 1.0 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave | 74 | 107 | white_yellow_mug_1 300 | white_yellow_mug_1 1.0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 49 | 131 | moka_pot_1 426; moka_pot_2 209 | moka_pot_1 1.0; moka_pot_2 1.0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 61 | 90 | alphabet_soup_1 173; cream_cheese_1 387 | alphabet_soup_1 1.0; cream_cheese_1 1.0 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato | 42 | 67 | alphabet_soup_1 180; tomato_sauce_1 440 | alphabet_soup_1 1.0; tomato_sauce_1 1.0 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_but | 84 | 66 | butter_1 369; cream_cheese_1 177 | butter_1 1.0; cream_cheese_1 1.0 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_p | 55 | 55 | porcelain_mug_1 120; white_yellow_mug_1 367 | porcelain_mug_1 1.0; white_yellow_mug_1 1.0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 45 | 57 | chocolate_pudding_1 332; porcelain_mug_1 111 | chocolate_pudding_1 0.96; porcelain_mug_1 1.0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 90 | 70 | black_book_1 86 | black_book_1 1.0 |
| pick_up_the_black_bowl_between_the_plate_and_the_ramekin_and | 94 | 49 | akita_black_bowl_1 114 | akita_black_bowl_1 1.0 |
| pick_up_the_black_bowl_from_table_center_and_place_it_on_the | 97 | 49 | akita_black_bowl_1 106 | akita_black_bowl_1 1.0 |
| pick_up_the_black_bowl_in_the_top_drawer_of_the_wooden_cabin | 62 | 64 | akita_black_bowl_1 76 | akita_black_bowl_1 1.0 |
| pick_up_the_black_bowl_next_to_the_cookie_box_and_place_it_o | 95 | 63 | akita_black_bowl_1 73 | akita_black_bowl_1 1.0 |
| pick_up_the_black_bowl_next_to_the_plate_and_place_it_on_the | 79 | 55 | akita_black_bowl_1 158 | akita_black_bowl_1 1.0 |
| pick_up_the_black_bowl_next_to_the_ramekin_and_place_it_on_t | 93 | 63 | akita_black_bowl_1 105 | akita_black_bowl_1 1.0 |
| pick_up_the_black_bowl_on_the_cookie_box_and_place_it_on_the | 95 | 54 | akita_black_bowl_1 113 | akita_black_bowl_1 1.0 |
| pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_pl | 5 | 39 | akita_black_bowl_1 181 | akita_black_bowl_1 1.0 |
| pick_up_the_black_bowl_on_the_stove_and_place_it_on_the_plat | 83 | 38 | akita_black_bowl_1 83 | akita_black_bowl_1 1.0 |
| pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on | 83 | 53 | akita_black_bowl_1 129 | akita_black_bowl_1 1.0 |
| open_the_middle_drawer_of_the_cabinet | 96 | 140 |  |  |
| open_the_top_drawer_and_put_the_bowl_inside | 78 | 143 | akita_black_bowl_1 238 | akita_black_bowl_1 1.0 |
| push_the_plate_to_the_front_of_the_stove | 97 | 63 | plate_1 None | plate_1 0.0 |
| put_the_bowl_on_the_plate | 94 | 49 | akita_black_bowl_1 190 | akita_black_bowl_1 1.0 |
| put_the_bowl_on_the_stove | 97 | 53 | akita_black_bowl_1 90 | akita_black_bowl_1 1.0 |
| put_the_bowl_on_top_of_the_cabinet | 93 | 36 | akita_black_bowl_1 156 | akita_black_bowl_1 1.0 |
| put_the_cream_cheese_in_the_bowl | 65 | 52 | cream_cheese_1 251 | cream_cheese_1 1.0 |
| put_the_wine_bottle_on_the_rack | 77 | 86 | wine_bottle_1 113 | wine_bottle_1 1.0 |
| put_the_wine_bottle_on_top_of_the_cabinet | 81 | 46 | wine_bottle_1 58 | wine_bottle_1 1.0 |
| turn_on_the_stove | 96 | 56 |  |  |
| pick_up_the_alphabet_soup_and_place_it_in_the_basket | 92 | 55 | alphabet_soup_1 158 | alphabet_soup_1 1.0 |
| pick_up_the_bbq_sauce_and_place_it_in_the_basket | 97 | 114 | bbq_sauce_1 174 | bbq_sauce_1 1.0 |
| pick_up_the_butter_and_place_it_in_the_basket | 100 | 62 | butter_1 111 | butter_1 1.0 |
| pick_up_the_chocolate_pudding_and_place_it_in_the_basket | 86 | 64 | chocolate_pudding_1 98 | chocolate_pudding_1 1.0 |
| pick_up_the_cream_cheese_and_place_it_in_the_basket | 100 | 99 | cream_cheese_1 138 | cream_cheese_1 1.0 |
| pick_up_the_ketchup_and_place_it_in_the_basket | 93 | 52 | ketchup_1 114 | ketchup_1 1.0 |
| pick_up_the_milk_and_place_it_in_the_basket | 94 | 50 | milk_1 107 | milk_1 1.0 |
| pick_up_the_orange_juice_and_place_it_in_the_basket | 93 | 54 | orange_juice_1 167 | orange_juice_1 1.0 |
| pick_up_the_salad_dressing_and_place_it_in_the_basket | 87 | 54 | salad_dressing_1 99 | salad_dressing_1 1.0 |
| pick_up_the_tomato_sauce_and_place_it_in_the_basket | 88 | 59 | tomato_sauce_1 141 | tomato_sauce_1 1.0 |


## Rules

 
  contact          gripper body (name contains gripper/finger/hand) touches the object (campaign `touch`)
  two-finger       left AND right finger touch it (touch_l & touch_r)
  held             contact with gaps of <= GAP steps closed
  lifted           held and object height > LIFT above its height at t = 0;  carry = maximal run of lifted steps
  release          end of a carry run before T-1; classified over the next DROP_WIN steps as
                     placed   - a goal predicate with this subject holds at some step of the window
                     dropped  - (else) object falls > DROP_DZ below its height at release  (= LOSS event)
                     set_down - otherwise
  pushed           xy displacement from t = 0 > PUSH at a step before its first lift (or never lifted)
  stall            run of >= STALL_MIN steps with eef speed (10-step centred moving mean of |d eef|) < STALL_V;
                   ends_in_stall = the last run reaches T-1 and lasts >= STALL_END steps
  gripper switches sign changes of the gripper command action[:, 6]
  engaged          contact with any SUBJECT of a goal predicate, or with a moving part of a goal articulated fixture
                   (drawer / door / knob subtree of the goal joint; replayed contacts)

Primary failure type + t_fail (+ basis) + [v2] t_event of one episode given its task stats. First match wins:
    1  no contact with any goal subject / goal part (incl. [v2] the part of an implicit container): wrong_object
       (sub non_goal_only) if some non-goal object was engaged (two-finger contact, push > 5 cm or lift), [v2] else
       wrong_object (sub non_goal_fixture) if a non-goal fixture was engaged (>= FIX_MIN steps of gripper contact, or
       one of its joints moved after being touched), else no_engage. [v3] If that fixture supports / contains a goal
       subject at t = 0 (subject-fixture contact on the first state, e.g. the drawer the bowl lies in, the stove the
       bowl stands on): fixture_collision (the robot heads for the goal object and pushes / closes its support)
    2  the first lifted object is a non-goal object: wrong_object (sub first_lift)
    focus predicate p = first predicate not holding at the end, in the typical order of successes (median first hold)
    3  p held stably (>= 10 steps, gaps <= 3 closed) at some point but not at the end: undone
    3b [v2] p is a placement INTO a region of an articulated object (drawer) that was closed at t = 0 and never
       became open: articulation_fail (sub implicit_open_no_part_contact / implicit_open_partial)
    4  p articulated (open / close / turnon / turnoff): articulation_fail (sub no_part_contact / touched_no_motion
       (< 10 % of the way to the threshold) / partial_motion)
    5  p placement with subject s, s touched:
       never lifted: grasp_fail (push task: misplace sub pushed_not_in_region)
       [v3] releases away from the target after a carry of < 10 steps (lift-off -> release) or < 5 cm (xy) from
       the lift-off point are grasp SLIPS; the others are transports:
       lifted, some drop after a transport: lost_object
       lifted, still lifted & held at the end: stall if ends_in_stall, slow if slow_flag, else carry_no_place
       lifted, released (set down) after a transport and p false: misplace ([v2] sub near_miss if final xy < 5 cm)
       lifted, only slips: grasp_fail (sub slip), t_event = t_fail = the first slip release
    6  s never touched: wrong_object (sub after_progress) if a non-goal object ([v2] or fixture) was engaged after
       the last progress event, else stall if ends_in_stall, slow if slow_flag, else other
    slow_flag = some milestone (subject contact / two-finger / lift, predicate becoming true) within the last
    max(20, 10 % of the step limit) steps; ends_in_stall = final stall >= 100 steps.

    [v2] t_event (policy step; None = no_event) = a physical event, never a deadline:
       lost_object  the first drop (gripper lets go mid-air, object falls > 3 cm)
       misplace     the first release of the focus subject away from the target (set down / dropped, no goal
                    predicate within 30 steps); push-task misplace: no_event
       grasp_fail   the first failed grasp attempt on the focus subject: a close command run that starts with the eef
                    within R_near of the object (or touches it) and starts no carry; t_event = when the fingers stop
                    closing (t_closed); no such attempt: no_event
       wrong_object the first gripper contact with the wrong object / fixture
       fixture_collision  the first gripper contact with the supporting / containing fixture
       grasp_fail/slip    the first slip release
       undone       the step after the focus predicate last held (stably)
       stall        the start of the final stall
       articulation_fail, carry_no_place, slow, other, no_engage: no_event
label_core (below) + [v3] t_first_anomaly for failures: the first slip / drop of any goal subject (release away
    from the target after a carry < 10 steps or < 5 cm, or a release followed by a fall) or the first contact with a
    wrong object / engaged non-goal fixture, whichever comes first (None if none).

Constants: LIFT=0.03, GAP=5, DROP_WIN=30, DROP_DZ=0.03, PUSH=0.05, STALL_V=0.001, STALL_MIN=30, STALL_END=100, SMOOTH=10, PRED_GAP=3, PRED_MIN=10 (metres / steps; STALL_V in m per step).

t_fail: no_engage = slowest success's first engagement; wrong_object = the first non-goal engagement (or lift); undone = step after the focus predicate last held; articulation_fail / slow / other = slowest success's first hold of the focus predicate; grasp_fail = slowest success's first lift of the subject; lost_object = first drop; misplace = last release; stall = start of the final stall. Deadlines are clipped to T-1; without any success in the task the step limit is used.
