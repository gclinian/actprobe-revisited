# GPU-0 fault check C: campaign-6 episodes re-run on GPU 1

Built 2026-11-19 22:03 by `bash scripts/pi05_gpu_check.sh` (scripts/gpu_check_rerun.py). Re-runs: <AUDIT_ROOT>/data/pi05_nominal/campaign6_gpucheck (one pi0.5 worker on GPU 1, subset plan of campaign 6: same key, noise seed, reset seed and reset index). Selection: <AUDIT_ROOT>/results/gpu_check/selection/selection.csv (scripts/gpu_check_select.py, seed 20261119). Selected 262, re-run finished 262.

Bit-identical = action, chunks, chunks_env, emb, sim_state and call_state all equal. Reference from the validation (results/rep_pi05/validation.md (e)): pi0.5 here is mostly, not always, bit-reproducible on a healthy GPU (a GPU-1 re-run diverged at call 52 with identical inputs), so the GPU-1 control rows give the baseline rate of non-identical re-runs and outcome flips.

## By original GPU x original outcome x period

| original GPU | original outcome | period | re-runs | outcome agrees [Wilson 95 %] | bit-identical [Wilson 95 %] | scene identical | median first differing call (non-identical) | inputs identical at first difference |
|---|---|---|---|---|---|---|---|---|
| 0 | failure | before 10:24 | 31 | 17 / 31 = 54.8 % [37.8, 70.8] | 0 / 31 = 0.0 % [0.0, 11.0] | 31 / 31 | 0 | 31 / 31 |
| 0 | failure | from 10:24 | 52 | 33 / 52 = 63.5 % [49.9, 75.2] | 0 / 52 = 0.0 % [0.0, 6.9] | 52 / 52 | 0 | 52 / 52 |
| 0 | success | before 10:24 | 44 | 37 / 44 = 84.1 % [70.6, 92.1] | 0 / 44 = 0.0 % [0.0, 8.0] | 44 / 44 | 0 | 44 / 44 |
| 0 | success | from 10:24 | 39 | 36 / 39 = 92.3 % [79.7, 97.3] | 0 / 39 = 0.0 % [0.0, 9.0] | 39 / 39 | 0 | 39 / 39 |
| 1 | failure | before 10:24 | 18 | 18 / 18 = 100.0 % [82.4, 100.0] | 11 / 18 = 61.1 % [38.6, 79.7] | 18 / 18 | 70 | 7 / 7 |
| 1 | failure | from 10:24 | 30 | 29 / 30 = 96.7 % [83.3, 99.4] | 29 / 30 = 96.7 % [83.3, 99.4] | 30 / 30 | 44 | 1 / 1 |
| 1 | success | before 10:24 | 27 | 27 / 27 = 100.0 % [87.5, 100.0] | 20 / 27 = 74.1 % [55.3, 86.8] | 27 / 27 | 68 | 7 / 7 |
| 1 | success | from 10:24 | 21 | 20 / 21 = 95.2 % [77.3, 99.2] | 14 / 21 = 66.7 % [45.4, 82.8] | 21 / 21 | 70 | 7 / 7 |

## Key contrasts

**Share of original FAILURES that SUCCEED in the re-run:** GPU 0 33 / 83 = 39.8 % [29.9, 50.5] (before 10:24 14 / 31 = 45.2 % [29.2, 62.2]; from 10:24 19 / 52 = 36.5 % [24.8, 50.1]); GPU 1 1 / 48 = 2.1 % [0.4, 10.9].
- difference GPU 0 - GPU 1: +37.7 points [+24.5, +48.6] (Newcombe 95 %)
- difference GPU 0 before 10:24 - GPU 1: +43.1 points [+24.8, +60.2] (Newcombe 95 %)
- difference GPU 0 from 10:24 - GPU 1: +34.5 points [+19.8, +48.2] (Newcombe 95 %)

**Share of original SUCCESSES that FAIL in the re-run:** GPU 0 10 / 83 = 12.0 % [6.7, 20.8] (before 10:24 7 / 44 = 15.9 % [7.9, 29.4]; from 10:24 3 / 39 = 7.7 % [2.7, 20.3]); GPU 1 1 / 48 = 2.1 % [0.4, 10.9].
- difference GPU 0 - GPU 1: +10.0 points [-0.4, +18.9] (Newcombe 95 %)
- difference GPU 0 before 10:24 - GPU 1: +13.8 points [+1.9, +27.4] (Newcombe 95 %)
- difference GPU 0 from 10:24 - GPU 1: +5.6 points [-4.5, +18.4] (Newcombe 95 %)


## Re-runs that are not bit-identical (188 of 262)

| key | orig GPU | period | orig -> re-run outcome | first differing call | max diff env / normalised | inputs identical | first differing env step |
|---|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it| | 0 | before 10:24 | F -> S | 0 | 0.0034 / 0.0098 | True | 0 |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it| | 0 | before 10:24 | S -> S | 0 | 0.0039 / 0.0146 | True | 0 |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it| | 0 | before 10:24 | S -> S | 0 | 0.0045 / 0.0118 | True | 0 |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it| | 0 | before 10:24 | F -> S | 0 | 0.0029 / 0.0090 | True | 0 |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it| | 0 | before 10:24 | S -> S | 0 | 0.0034 / 0.0142 | True | 0 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_th | 0 | before 10:24 | F -> F | 0 | 0.0029 / 0.0098 | True | 0 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_th | 0 | before 10:24 | S -> S | 0 | 0.0024 / 0.0178 | True | 0 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave | 0 | before 10:24 | S -> S | 0 | 0.0021 / 0.0215 | True | 0 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave | 0 | before 10:24 | S -> S | 0 | 0.0029 / 0.0146 | True | 0 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave | 0 | before 10:24 | S -> S | 0 | 0.0029 / 0.0146 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init0 | 0 | before 10:24 | S -> S | 0 | 0.0024 / 0.0078 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init1 | 0 | before 10:24 | S -> S | 0 | 0.0039 / 0.0107 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init2 | 0 | before 10:24 | F -> F | 0 | 0.0029 / 0.0146 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init3 | 0 | before 10:24 | S -> S | 0 | 0.0039 / 0.0176 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init4 | 0 | before 10:24 | S -> F | 0 | 0.0027 / 0.0176 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init41 | 0 | before 10:24 | S -> S | 0 | 0.0029 / 0.0078 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init42 | 0 | before 10:24 | F -> F | 0 | 0.0021 / 0.0112 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init43 | 0 | before 10:24 | S -> S | 0 | 0.0024 / 0.0127 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init44 | 0 | before 10:24 | S -> F | 0 | 0.0027 / 0.0293 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init45 | 0 | before 10:24 | S -> S | 0 | 0.0020 / 0.0073 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init46 | 0 | before 10:24 | S -> S | 0 | 0.0029 / 0.0107 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init47 | 0 | before 10:24 | F -> F | 0 | 0.0029 / 0.0117 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init48 | 0 | before 10:24 | F -> S | 0 | 0.0024 / 0.0129 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init49 | 0 | before 10:24 | S -> S | 0 | 0.0032 / 0.0146 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init5 | 0 | before 10:24 | S -> S | 0 | 0.0027 / 0.0156 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init6 | 0 | before 10:24 | F -> F | 0 | 0.0029 / 0.0144 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init7 | 0 | before 10:24 | F -> F | 0 | 0.0020 / 0.0122 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init8 | 0 | before 10:24 | S -> F | 0 | 0.0020 / 0.0127 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init9 | 0 | before 10:24 | F -> F | 0 | 0.0020 / 0.0100 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init10 | 0 | before 10:24 | F -> S | 0 | 0.0022 / 0.0068 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init11 | 0 | before 10:24 | S -> F | 0 | 0.0029 / 0.0062 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init12 | 0 | before 10:24 | S -> F | 0 | 0.0037 / 0.0349 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init13 | 0 | before 10:24 | F -> F | 0 | 0.0039 / 0.0132 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init14 | 0 | before 10:24 | F -> F | 0 | 0.0029 / 0.0059 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init15 | 0 | before 10:24 | F -> F | 0 | 0.0038 / 0.0227 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init16 | 0 | before 10:24 | S -> S | 0 | 0.0021 / 0.0078 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init17 | 0 | before 10:24 | F -> S | 0 | 0.0034 / 0.0127 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init18 | 0 | before 10:24 | S -> S | 0 | 0.0034 / 0.0205 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init19 | 0 | before 10:24 | S -> S | 0 | 0.0029 / 0.0098 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | before 10:24 | S -> S | 0 | 0.0044 / 0.0176 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | before 10:24 | F -> F | 0 | 0.0026 / 0.0068 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | before 10:24 | S -> S | 0 | 0.0059 / 0.0178 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | before 10:24 | S -> S | 0 | 0.0029 / 0.0149 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | before 10:24 | F -> F | 0 | 0.0029 / 0.0117 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | before 10:24 | S -> S | 0 | 0.0029 / 0.0198 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | before 10:24 | F -> S | 0 | 0.0039 / 0.0107 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | before 10:24 | S -> S | 0 | 0.0034 / 0.0203 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | before 10:24 | F -> S | 0 | 0.0020 / 0.0143 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | before 10:24 | F -> F | 0 | 0.0046 / 0.0142 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | before 10:24 | S -> S | 0 | 0.0038 / 0.0144 | True | 0 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato | 0 | before 10:24 | S -> S | 0 | 0.0029 / 0.0166 | True | 0 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato | 0 | before 10:24 | S -> S | 0 | 0.0034 / 0.0150 | True | 0 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato | 0 | before 10:24 | F -> F | 0 | 0.0024 / 0.0075 | True | 0 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_but | 0 | before 10:24 | S -> S | 0 | 0.0029 / 0.0100 | True | 0 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_but | 0 | before 10:24 | S -> F | 0 | 0.0039 / 0.0134 | True | 0 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_but | 0 | before 10:24 | F -> S | 0 | 0.0059 / 0.0195 | True | 0 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_p | 0 | before 10:24 | S -> S | 0 | 0.0024 / 0.0090 | True | 0 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_p | 0 | before 10:24 | S -> S | 0 | 0.0029 / 0.0181 | True | 0 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_p | 0 | before 10:24 | F -> S | 0 | 0.0029 / 0.0067 | True | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 0 | before 10:24 | F -> S | 0 | 0.0034 / 0.0327 | True | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 0 | before 10:24 | S -> S | 0 | 0.0034 / 0.0076 | True | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 0 | before 10:24 | F -> F | 0 | 0.0029 / 0.0059 | True | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 0 | before 10:24 | S -> F | 0 | 0.0033 / 0.0205 | True | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 0 | before 10:24 | S -> S | 0 | 0.0027 / 0.0103 | True | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 0 | before 10:24 | S -> S | 0 | 0.0023 / 0.0063 | True | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 0 | before 10:24 | F -> F | 0 | 0.0044 / 0.0153 | True | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 0 | before 10:24 | F -> S | 0 | 0.0029 / 0.0068 | True | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 0 | before 10:24 | F -> S | 0 | 0.0032 / 0.0083 | True | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 0 | before 10:24 | S -> S | 0 | 0.0024 / 0.0065 | True | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 0 | before 10:24 | F -> F | 0 | 0.0032 / 0.0117 | True | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 0 | before 10:24 | S -> S | 0 | 0.0033 / 0.0088 | True | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 0 | before 10:24 | S -> S | 0 | 0.0049 / 0.0142 | True | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 0 | before 10:24 | F -> S | 0 | 0.0039 / 0.0088 | True | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 0 | before 10:24 | S -> S | 0 | 0.0032 / 0.0098 | True | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 0 | before 10:24 | F -> S | 0 | 0.0022 / 0.0068 | True | 0 |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it| | 0 | from 10:24 | S -> S | 0 | 0.0024 / 0.0069 | True | 0 |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it| | 0 | from 10:24 | F -> F | 0 | 0.0049 / 0.0132 | True | 0 |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it| | 0 | from 10:24 | F -> F | 0 | 0.0032 / 0.0093 | True | 0 |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it| | 0 | from 10:24 | S -> S | 0 | 0.0039 / 0.0107 | True | 0 |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it| | 0 | from 10:24 | F -> F | 0 | 0.0029 / 0.0081 | True | 0 |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it| | 0 | from 10:24 | F -> F | 0 | 0.0034 / 0.0194 | True | 0 |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it| | 0 | from 10:24 | S -> S | 0 | 0.0034 / 0.0166 | True | 0 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_th | 0 | from 10:24 | S -> S | 0 | 0.0055 / 0.0161 | True | 0 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_th | 0 | from 10:24 | F -> S | 0 | 0.0034 / 0.0127 | True | 0 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave | 0 | from 10:24 | S -> S | 0 | 0.0059 / 0.0098 | True | 0 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave | 0 | from 10:24 | S -> S | 0 | 0.0049 / 0.0166 | True | 0 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave | 0 | from 10:24 | F -> F | 0 | 0.0026 / 0.0127 | True | 0 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave | 0 | from 10:24 | F -> S | 0 | 0.0024 / 0.0156 | True | 0 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave | 0 | from 10:24 | F -> F | 0 | 0.0034 / 0.0332 | True | 0 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave | 0 | from 10:24 | F -> F | 0 | 0.0038 / 0.0225 | True | 0 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave | 0 | from 10:24 | F -> F | 0 | 0.0044 / 0.0205 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init20 | 0 | from 10:24 | S -> S | 0 | 0.0029 / 0.0161 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init21 | 0 | from 10:24 | F -> F | 0 | 0.0020 / 0.0073 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init22 | 0 | from 10:24 | F -> F | 0 | 0.0020 / 0.0044 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init23 | 0 | from 10:24 | F -> S | 0 | 0.0029 / 0.0098 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init24 | 0 | from 10:24 | S -> F | 0 | 0.0020 / 0.0098 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init26 | 0 | from 10:24 | F -> F | 0 | 0.0020 / 0.0059 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init29 | 0 | from 10:24 | F -> F | 0 | 0.0021 / 0.0093 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init30 | 0 | from 10:24 | F -> F | 0 | 0.0033 / 0.0166 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init31 | 0 | from 10:24 | S -> S | 0 | 0.0029 / 0.0166 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init32 | 0 | from 10:24 | S -> S | 0 | 0.0044 / 0.0234 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init34 | 0 | from 10:24 | S -> S | 0 | 0.0029 / 0.0078 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init37 | 0 | from 10:24 | S -> S | 0 | 0.0034 / 0.0112 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init38 | 0 | from 10:24 | F -> F | 0 | 0.0039 / 0.0273 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init39 | 0 | from 10:24 | F -> S | 0 | 0.0027 / 0.0117 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init0 | 0 | from 10:24 | S -> S | 0 | 0.0031 / 0.0107 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init2 | 0 | from 10:24 | F -> F | 0 | 0.0024 / 0.0127 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init20 | 0 | from 10:24 | S -> S | 0 | 0.0029 / 0.0088 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init21 | 0 | from 10:24 | F -> F | 0 | 0.0024 / 0.0098 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init22 | 0 | from 10:24 | F -> F | 0 | 0.0029 / 0.0312 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init24 | 0 | from 10:24 | F -> F | 0 | 0.0054 / 0.0059 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init26 | 0 | from 10:24 | S -> S | 0 | 0.0020 / 0.0156 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init28 | 0 | from 10:24 | S -> S | 0 | 0.0027 / 0.0127 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init30 | 0 | from 10:24 | F -> F | 0 | 0.0029 / 0.0254 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init31 | 0 | from 10:24 | S -> S | 0 | 0.0040 / 0.0171 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init32 | 0 | from 10:24 | S -> S | 0 | 0.0027 / 0.0132 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init33 | 0 | from 10:24 | S -> S | 0 | 0.0026 / 0.0133 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init34 | 0 | from 10:24 | F -> S | 0 | 0.0029 / 0.0127 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init35 | 0 | from 10:24 | F -> F | 0 | 0.0039 / 0.0264 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init36 | 0 | from 10:24 | S -> S | 0 | 0.0029 / 0.0088 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init37 | 0 | from 10:24 | S -> S | 0 | 0.0042 / 0.0186 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init38 | 0 | from 10:24 | F -> F | 0 | 0.0027 / 0.0195 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init39 | 0 | from 10:24 | F -> F | 0 | 0.0022 / 0.0112 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init4 | 0 | from 10:24 | F -> F | 0 | 0.0026 / 0.0176 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init5 | 0 | from 10:24 | S -> F | 0 | 0.0029 / 0.0098 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init6 | 0 | from 10:24 | F -> F | 0 | 0.0029 / 0.0068 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init8 | 0 | from 10:24 | F -> S | 0 | 0.0029 / 0.0137 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init9 | 0 | from 10:24 | F -> F | 0 | 0.0029 / 0.0063 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | from 10:24 | S -> S | 0 | 0.0037 / 0.0156 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | from 10:24 | S -> S | 0 | 0.0042 / 0.0212 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | from 10:24 | F -> S | 0 | 0.0038 / 0.0112 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | from 10:24 | S -> S | 0 | 0.0027 / 0.0095 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | from 10:24 | F -> S | 0 | 0.0044 / 0.0127 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | from 10:24 | F -> S | 0 | 0.0032 / 0.0103 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | from 10:24 | F -> S | 0 | 0.0059 / 0.0173 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | from 10:24 | F -> F | 0 | 0.0038 / 0.0149 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | from 10:24 | S -> S | 0 | 0.0024 / 0.0068 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | from 10:24 | S -> S | 0 | 0.0028 / 0.0195 | True | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | 0 | from 10:24 | F -> F | 0 | 0.0038 / 0.0112 | True | 0 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato | 0 | from 10:24 | F -> S | 0 | 0.0024 / 0.0170 | True | 0 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato | 0 | from 10:24 | F -> F | 0 | 0.0026 / 0.0076 | True | 0 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato | 0 | from 10:24 | S -> S | 0 | 0.0031 / 0.0193 | True | 0 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_but | 0 | from 10:24 | F -> F | 0 | 0.0033 / 0.0100 | True | 0 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_but | 0 | from 10:24 | S -> S | 0 | 0.0045 / 0.0151 | True | 0 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_but | 0 | from 10:24 | F -> S | 0 | 0.0039 / 0.0178 | True | 0 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_but | 0 | from 10:24 | F -> S | 0 | 0.0038 / 0.0231 | True | 0 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_but | 0 | from 10:24 | S -> S | 0 | 0.0045 / 0.0171 | True | 0 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_p | 0 | from 10:24 | F -> S | 0 | 0.0040 / 0.0178 | True | 0 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_p | 0 | from 10:24 | F -> S | 0 | 0.0024 / 0.0068 | True | 0 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_p | 0 | from 10:24 | S -> S | 0 | 0.0042 / 0.0134 | True | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 0 | from 10:24 | F -> F | 0 | 0.0031 / 0.0078 | True | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 0 | from 10:24 | F -> S | 0 | 0.0044 / 0.0083 | True | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 0 | from 10:24 | S -> S | 0 | 0.0034 / 0.0098 | True | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 0 | from 10:24 | F -> S | 0 | 0.0024 / 0.0149 | True | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 0 | from 10:24 | S -> S | 0 | 0.0029 / 0.0105 | True | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 0 | from 10:24 | F -> F | 0 | 0.0029 / 0.0085 | True | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 0 | from 10:24 | S -> S | 0 | 0.0026 / 0.0107 | True | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 0 | from 10:24 | S -> S | 0 | 0.0020 / 0.0079 | True | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 0 | from 10:24 | F -> S | 0 | 0.0029 / 0.0078 | True | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | 0 | from 10:24 | F -> F | 0 | 0.0034 / 0.0100 | True | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 0 | from 10:24 | S -> S | 0 | 0.0052 / 0.0142 | True | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 0 | from 10:24 | F -> F | 0 | 0.0035 / 0.0105 | True | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 0 | from 10:24 | S -> F | 0 | 0.0020 / 0.0049 | True | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 0 | from 10:24 | S -> S | 0 | 0.0028 / 0.0101 | True | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 0 | from 10:24 | S -> S | 0 | 0.0030 / 0.0122 | True | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | 0 | from 10:24 | F -> S | 0 | 0.0030 / 0.0080 | True | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init12 | 1 | before 10:24 | S -> S | 78 | 0.0020 / 0.0107 | True | 390 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init14 | 1 | before 10:24 | S -> S | 28 | 0.0033 / 0.0181 | True | 140 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init15 | 1 | before 10:24 | S -> S | 68 | 0.0020 / 0.0078 | True | 340 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init19 | 1 | before 10:24 | S -> S | 77 | 0.0020 / 0.0073 | True | 385 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init29 | 1 | before 10:24 | F -> F | 70 | 0.0029 / 0.0117 | True | 350 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init31 | 1 | before 10:24 | F -> F | 35 | 0.0024 / 0.0117 | True | 175 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init32 | 1 | before 10:24 | S -> S | 33 | 0.0081 / 0.0220 | True | 165 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init34 | 1 | before 10:24 | F -> F | 81 | 0.0029 / 0.0063 | True | 405 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init35 | 1 | before 10:24 | F -> F | 95 | 0.0029 / 0.0066 | True | 475 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init39 | 1 | before 10:24 | F -> F | 13 | 0.0029 / 0.0073 | True | 65 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init0 | 1 | before 10:24 | S -> S | 10 | 0.0020 / 0.0083 | True | 50 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init1 | 1 | before 10:24 | S -> S | 73 | 0.0020 / 0.0059 | True | 365 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init4 | 1 | before 10:24 | F -> F | 76 | 0.0029 / 0.0068 | True | 380 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init9 | 1 | before 10:24 | F -> F | 10 | 0.0029 / 0.0078 | True | 50 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init40 | 1 | from 10:24 | S -> S | 10 | 0.0021 / 0.0134 | True | 50 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init43 | 1 | from 10:24 | S -> S | 70 | 0.0024 / 0.0049 | True | 350 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init47 | 1 | from 10:24 | S -> S | 74 | 0.0029 / 0.0070 | True | 370 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init49 | 1 | from 10:24 | S -> S | 70 | 0.0020 / 0.0068 | True | 350 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init12 | 1 | from 10:24 | S -> F | 6 | 0.0024 / 0.0103 | True | 30 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init16 | 1 | from 10:24 | S -> S | 72 | 0.0033 / 0.0129 | True | 360 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init41 | 1 | from 10:24 | F -> S | 44 | 0.0029 / 0.0068 | True | 220 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed2|init43 | 1 | from 10:24 | S -> S | 70 | 0.0063 / 0.0186 | True | 350 |

## Campaign 6 failure rate by GPU within task x noise seed (1500 finished episodes at build time)

Mantel-Haenszel odds ratio of failure, GPU 0 vs GPU 1, strata = task x noise seed; 95 % percentile bootstrap over scenes (task, init) resampled within task (2000 resamples). Units were assigned to the workers by the queue, so the GPUs saw different scenes; the strata remove the task and seed mix only.

| contrast | GPU-0 failures | GPU-1 failures | strata with both GPUs | MH OR [bootstrap 95 %] |
|---|---|---|---|---|
| GPU 0 (all) vs GPU 1 | 83 / 1069 = 7.8 % [6.3, 9.5] | 48 / 431 = 11.1 % [8.5, 14.5] | 25 | 0.93 [0.60, 1.41] (2000 defined) |
| GPU 0 before 10:24 vs GPU 1 | 31 / 502 = 6.2 % [4.4, 8.6] | 48 / 431 = 11.1 % [8.5, 14.5] | 18 | 1.33 [0.71, 2.50] (2000 defined) |
| GPU 0 from 10:24 vs GPU 1 | 52 / 567 = 9.2 % [7.1, 11.8] | 48 / 431 = 11.1 % [8.5, 14.5] | 16 | 0.85 [0.46, 1.47] (2000 defined) |

Files: <AUDIT_ROOT>/results/gpu_check/rerun.md, rerun_episodes.csv, rerun_tables.csv, rerun_contrasts.csv, rerun_mh.csv. 6 s.

