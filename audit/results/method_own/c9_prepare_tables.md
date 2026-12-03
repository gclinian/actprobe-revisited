### Per-task summary (c9_dist)

| task | objects | coords tested | worst KS p (coord) | coords below Bonferroni | LR AUROC [perm 95 %] p | GBT AUROC [perm 95 %] p | robot-joint LR AUROC p | in the air: bench / sampled | penetration > 5 mm: bench / sampled | drift > 2 cm: bench / sampled | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| K3_turn_on_the_stove_and_put_the_moka_pot_on_it | 2 | 13 | 0.055 (robot0_joint6) | 0 (+0 const) | 0.489 [0.381, 0.624] 0.58 | 0.539 [0.404, 0.616] 0.22 | 0.537 0.3 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | indistinguishable |
| K4_put_the_black_bowl_in_the_bottom_drawer_of_th | 2 | 16 | 0.15 (robot0_joint3) | 0 (+0 const) | 0.449 [0.380, 0.596] 0.83 | 0.557 [0.385, 0.598] 0.2 | 0.491 0.49 | 0.00 / 0.01 | 0.00 / 0.01 | 0.00 / 0.02 | indistinguishable |
| K6_put_the_yellow_and_white_mug_in_the_microwave | 2 | 14 | 0.27 (robot0_joint2) | 0 (+0 const) | 0.401 [0.376, 0.599] 0.96 | 0.459 [0.423, 0.601] 0.79 | 0.388 0.95 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | indistinguishable |
| K8_put_both_moka_pots_on_the_stove | 2 | 14 | 0.081 (moka_pot_2.x) | 0 (+0 const) | 0.535 [0.379, 0.588] 0.27 | 0.591 [0.407, 0.588] 0.03 | 0.493 0.54 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | different in: object-pose classifier GBT |
| LR1_put_both_the_alphabet_soup_and_the_cream_che | 5 | 17 | 0.049 (ketchup_1.y) | 0 (+0 const) | 0.462 [0.374, 0.610] 0.69 | 0.464 [0.385, 0.596] 0.78 | 0.553 0.14 | 1.00 / 1.00 | 1.00 / 1.00 | 0.02 / 0.00 | indistinguishable |
| LR2_put_both_the_alphabet_soup_and_the_tomato_sa | 8 | 23 | 0.0057 (robot0_joint4) | 0 (+0 const) | 0.393 [0.394, 0.584] 0.98 | 0.468 [0.402, 0.596] 0.77 | 0.587 0.05 | 1.00 / 1.00 | 1.00 / 1.00 | 0.06 / 0.03 | indistinguishable |
| LR2_put_both_the_cream_cheese_box_and_the_butter | 8 | 23 | 0.079 (tomato_sauce_1.x) | 0 (+0 const) | 0.597 [0.387, 0.598] 0.035 | 0.495 [0.387, 0.607] 0.52 | 0.449 0.76 | 1.00 / 1.00 | 1.00 / 1.00 | 0.00 / 0.02 | different in: object-pose classifier LR |
| LR5_put_the_white_mug_on_the_left_plate_and_put_ | 5 | 17 | 0.13 (plate_2.x) | 0 (+0 const) | 0.455 [0.386, 0.603] 0.81 | 0.475 [0.400, 0.605] 0.7 | 0.447 0.81 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | indistinguishable |
| LR6_put_the_white_mug_on_the_plate_and_put_the_c | 4 | 15 | 0.0038 (robot0_joint5) | 0 (+0 const) | 0.464 [0.367, 0.605] 0.7 | 0.534 [0.407, 0.613] 0.27 | 0.595 0.04 | 0.00 / 0.00 | 0.00 / 0.00 | 0.04 / 0.02 | indistinguishable |
| S1_pick_up_the_book_and_place_it_in_the_back_com | 2 | 14 | 8.8e-04 (desk_caddy_1.x) | 1 (+0 const) | 0.496 [0.366, 0.579] 0.47 | 0.420 [0.392, 0.580] 0.9 | 0.442 0.81 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | different in: desk_caddy_1.x |

In the air = some object > 1 cm above its rest height at the first policy observation (env step 10 vs 50, dummy actions); penetration = deepest contact penetration of an object at the state; drift = an object ends > 2 cm (horizontal) from its state position at env step 50. Fractions of states (50 benchmark, 1,000 sampled).

### Coordinates with KS p < 0.01 or a constant that differs

| task | coord | bench mean (sd) [min, max] | sampled mean (sd) [min, max] | KS D | p |
|---|---|---|---|---|---|
| LR2_put_both_the_alphabet_soup_and_the_tomato_sa | robot0_joint4 | -2.4368 (0.0195) [-2.4810, -2.3873] | -2.4444 (0.0208) [-2.5164, -2.3812] | 0.244 | 0.0057 |
| LR6_put_the_white_mug_on_the_plate_and_put_the_c | robot0_joint3 | -0.0061 (0.0173) [-0.0408, 0.0421] | -0.0001 (0.0198) [-0.0600, 0.0676] | 0.241 | 0.0065 |
| LR6_put_the_white_mug_on_the_plate_and_put_the_c | robot0_joint5 | -0.0083 (0.0205) [-0.0510, 0.0393] | 0.0011 (0.0190) [-0.0585, 0.0612] | 0.252 | 0.0038 |
| S1_pick_up_the_book_and_place_it_in_the_back_com | desk_caddy_1.x | -0.4016 (0.0052) [-0.4096, -0.3903] | -0.3999 (0.0057) [-0.4099, -0.3900] | 0.204 | 8.8e-04 |

### Objects in the air / penetrating at the state (any task where the benchmark or the sampler shows it)

| task | object | in the air: bench / sampled | dz0 median m: bench / sampled | z(state) - z(rest) median m: bench / sampled | penetration median m: bench / sampled |
|---|---|---|---|---|---|
| K4_put_the_black_bowl_in_the_bottom_drawer_of_th | wine_bottle_1 | 0.00 / 0.01 | -0.000 / -0.000 | 0.0711 / 0.0711 | 0.0000 / 0.0000 |
| LR1_put_both_the_alphabet_soup_and_the_cream_che | alphabet_soup_1 | 0.00 / 0.00 | -0.000 / -0.000 | -0.0152 / -0.0152 | 0.0154 / 0.0154 |
| LR1_put_both_the_alphabet_soup_and_the_cream_che | ketchup_1 | 1.00 / 1.00 | 0.542 / 0.542 | -0.0292 / -0.0292 | 0.0292 / 0.0292 |
| LR2_put_both_the_alphabet_soup_and_the_tomato_sa | alphabet_soup_1 | 0.00 / 0.00 | -0.000 / -0.000 | -0.0152 / -0.0152 | 0.0154 / 0.0154 |
| LR2_put_both_the_alphabet_soup_and_the_tomato_sa | butter_1 | 0.00 / 0.00 | -0.000 / -0.000 | -0.0055 / -0.0055 | 0.0055 / 0.0055 |
| LR2_put_both_the_alphabet_soup_and_the_tomato_sa | cream_cheese_1 | 0.02 / 0.02 | -0.000 / -0.000 | -0.0007 / -0.0007 | 0.0007 / 0.0007 |
| LR2_put_both_the_alphabet_soup_and_the_tomato_sa | ketchup_1 | 1.00 / 1.00 | 0.542 / 0.542 | -0.0292 / -0.0292 | 0.0292 / 0.0292 |
| LR2_put_both_the_alphabet_soup_and_the_tomato_sa | milk_1 | 1.00 / 1.00 | 0.382 / 0.382 | -0.0265 / -0.0265 | 0.0265 / 0.0265 |
| LR2_put_both_the_alphabet_soup_and_the_tomato_sa | orange_juice_1 | 1.00 / 1.00 | 0.382 / 0.382 | -0.0265 / -0.0265 | 0.0265 / 0.0265 |
| LR2_put_both_the_cream_cheese_box_and_the_butter | alphabet_soup_1 | 0.00 / 0.00 | -0.000 / -0.000 | -0.0152 / -0.0152 | 0.0154 / 0.0154 |
| LR2_put_both_the_cream_cheese_box_and_the_butter | butter_1 | 0.00 / 0.00 | -0.000 / -0.000 | -0.0055 / -0.0055 | 0.0055 / 0.0055 |
| LR2_put_both_the_cream_cheese_box_and_the_butter | cream_cheese_1 | 0.00 / 0.01 | -0.000 / -0.000 | -0.0007 / -0.0007 | 0.0007 / 0.0007 |
| LR2_put_both_the_cream_cheese_box_and_the_butter | ketchup_1 | 1.00 / 1.00 | 0.542 / 0.542 | -0.0292 / -0.0292 | 0.0292 / 0.0292 |
| LR2_put_both_the_cream_cheese_box_and_the_butter | milk_1 | 1.00 / 1.00 | 0.382 / 0.382 | -0.0265 / -0.0265 | 0.0265 / 0.0265 |
| LR2_put_both_the_cream_cheese_box_and_the_butter | orange_juice_1 | 1.00 / 1.00 | 0.382 / 0.382 | -0.0265 / -0.0265 | 0.0265 / 0.0265 |

### Constant coordinates (identical in every state of both samples)

- K3_turn_on_the_stove_and_put_the_moka_pot_on_it: chefmate_8_frypan_1.z=0.97, chefmate_8_frypan_1.yaw=0, moka_pot_1.z=0.97, moka_pot_1.yaw=0, flat_stove_1_button=0, flat_stove_1.z=0.905, flat_stove_1.yaw=0
- K4_put_the_black_bowl_in_the_bottom_drawer_of_th: akita_black_bowl_1.z=0.97, akita_black_bowl_1.yaw=0, wine_bottle_1.z=0.97, wine_bottle_1.yaw=0, white_cabinet_1_top_level=0, white_cabinet_1_middle_level=0, white_cabinet_1.z=0.905, white_cabinet_1.yaw=0, wine_rack_1.z=0.92, wine_rack_1.yaw=0
- K6_put_the_yellow_and_white_mug_in_the_microwave: porcelain_mug_1.z=0.97, porcelain_mug_1.yaw=0, white_yellow_mug_1.z=0.97, white_yellow_mug_1.yaw=0, microwave_1.z=0.92, microwave_1.yaw=0
- K8_put_both_moka_pots_on_the_stove: moka_pot_1.z=0.97, moka_pot_1.yaw=0, moka_pot_2.z=0.97, moka_pot_2.yaw=0, flat_stove_1.z=0.905, flat_stove_1.yaw=0
- LR1_put_both_the_alphabet_soup_and_the_cream_che: alphabet_soup_1.z=0.46, alphabet_soup_1.yaw=0, basket_1.z=0.48, basket_1.yaw=0, cream_cheese_1.z=0.445, cream_cheese_1.yaw=0, ketchup_1.z=0.48, ketchup_1.yaw=0, tomato_sauce_1.z=0.48, tomato_sauce_1.yaw=0
- LR2_put_both_the_alphabet_soup_and_the_tomato_sa: alphabet_soup_1.z=0.46, alphabet_soup_1.yaw=0, basket_1.z=0.48, basket_1.yaw=0, butter_1.z=0.44, butter_1.yaw=0, cream_cheese_1.z=0.445, cream_cheese_1.yaw=0, ketchup_1.z=0.48, ketchup_1.yaw=0, milk_1.z=0.48, milk_1.yaw=0, orange_juice_1.z=0.48, orange_juice_1.yaw=0, tomato_sauce_1.z=0.48, tomato_sauce_1.yaw=0
- LR2_put_both_the_cream_cheese_box_and_the_butter: alphabet_soup_1.z=0.46, alphabet_soup_1.yaw=0, basket_1.z=0.48, basket_1.yaw=0, butter_1.z=0.44, butter_1.yaw=0, cream_cheese_1.z=0.445, cream_cheese_1.yaw=0, ketchup_1.z=0.48, ketchup_1.yaw=0, milk_1.z=0.48, milk_1.yaw=0, orange_juice_1.z=0.48, orange_juice_1.yaw=0, tomato_sauce_1.z=0.48, tomato_sauce_1.yaw=0
- LR5_put_the_white_mug_on_the_left_plate_and_put_: plate_1.z=0.48, plate_1.yaw=0, plate_2.z=0.48, plate_2.yaw=0, porcelain_mug_1.z=0.48, porcelain_mug_1.yaw=0, red_coffee_mug_1.z=0.48, red_coffee_mug_1.yaw=0, white_yellow_mug_1.z=0.48, white_yellow_mug_1.yaw=0
- LR6_put_the_white_mug_on_the_plate_and_put_the_c: chocolate_pudding_1.z=0.48, chocolate_pudding_1.yaw=0, plate_1.z=0.48, plate_1.yaw=0, porcelain_mug_1.z=0.48, porcelain_mug_1.yaw=0, red_coffee_mug_1.z=0.48, red_coffee_mug_1.yaw=0
- S1_pick_up_the_book_and_place_it_in_the_back_com: black_book_1.z=0.937, white_yellow_mug_1.z=0.937, white_yellow_mug_1.yaw=0, desk_caddy_1.z=0.887, desk_caddy_1.yaw=0
