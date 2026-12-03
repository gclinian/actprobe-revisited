# Campaign 7 (Gaussian image noise, sd 2): validation before launch ([exp-T7], written 2026-11-21 05:34 by scripts/t7_validation_md.py)

Code: src/aprollout/rollout_sensor.py (+ src/aprollout/retry_queue.py). Raw outputs: data/smolvla_nominal/_validate_sensor/{a_sd0, bcd_sd2, c_sd0, d_rerun}; numbers: data/smolvla_nominal/_validate_sensor/checks.json (scripts/sensor_validate.py).

**Verdict: ALL CHECKS PASS** (criteria in the docstring of scripts/t7_validation_md.py, fixed before any validation episode finished except the amendment of (f) by the lead after the first evaluation, see (f)).

## (a) sd = 0 through the new code path vs the campaign-2 recording: PASS (6 of 6 identical)

| episode | outcome c2 / new | T c2 / new | arrays compared | arrays differing | arrays added | image diff (max over calls) |
|---|---|---|---|---|---|---|
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_but | True / True | 312 / 312 | 32 | none | flow_eps_md5, image_noise_sd, image_noise_seed, img_noise_corr, img_noise_stats | 0 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_p | True / True | 211 / 211 | 32 | model_xml_zlib: text differs; equal after removing content_type attributes: True | flow_eps_md5, image_noise_sd, image_noise_seed, img_noise_corr, img_noise_stats | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | True / True | 216 / 216 | 32 | model_xml_zlib: text differs; equal after removing content_type attributes: True | flow_eps_md5, image_noise_sd, image_noise_seed, img_noise_corr, img_noise_stats | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | True / True | 367 / 367 | 32 | none | flow_eps_md5, image_noise_sd, image_noise_seed, img_noise_corr, img_noise_stats | 0 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_p | False / False | 500 / 500 | 32 | none | flow_eps_md5, image_noise_sd, image_noise_seed, img_noise_corr, img_noise_stats | 0 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato | False / False | 500 / 500 | 32 | none | flow_eps_md5, image_noise_sd, image_noise_seed, img_noise_corr, img_noise_stats | 0 |

## (b) scene identity vs the campaign-1 seed-0 episode of the cell: PASS (20 of 20; 10 cells with fixtures, task ids [0, 1, 2, 3, 4, 5, 6, 7, 8, 9])

Largest |difference| over the episodes: sim_state_after_reset 0, sim_state_after_init 0, sim_state_settled 0, fixture_pos 0, fixture_quat 0, model_body_pos 0, model_body_quat 0, sim_state_after_reset_excl_time 0, call_state0 0. Reset index reached by dummy resets in 13, by env re-creation in 7. Clean call-0 images vs campaign 4's level-0 first-call images of the same scene (reported only): agent view max |diff| 0, wrist 0 (20 of 20 identical).


## (c) the noise: PASS

Realised difference noisy - clean (int, after rounding and clipping), every call of the 20 noisy validation episodes (572 calls): mean agent view +0.0090, wrist +0.0059; sd 2.0070 / 2.0153 (range over calls 1.985-2.025 / 1.927-2.030); fraction of values clipped 0.0102 / 0.0036. Expected without clipping: rounding N(0, 4) to integers gives sd sqrt(4 + 1/12) = 2.021 (rounding adds variance); clipping at 0 / 255 removes some. Max |corr| of the noise fields of consecutive calls: agent view 0.0095, wrist 0.0124; between the two cameras of a call 0.0075 (196,608 values per field: sampling sd of r about 0.0023). Call 0 against the exact expectation under the specified rule given the clean call-0 image: expected mean -0.0026 to +0.0693, expected sd 1.9669 to 2.0207; largest |z| of the realised mean 3.30, of the realised sd 2.66.

Independent recomputation from the stored fields of the first 3 calls (episode LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_): sd [[2.0088212415964635, 2.022691699033456], [2.0112988737494137, 2.0240769007891917], [2.0027413248654957, 2.0136856883724077]], corr call0-call1 [0.0045, -0.0019], call1-call2 [0.0033, 0.0025], agent-wrist -0.0029, between colour channels [0.0055, 0.0057, 0.0031], neighbouring pixels 0.0033; stored vs recomputed sd [0.0, 0.0].

First-call action chunk of the noisy episode vs the clean recording with the same cell and noise seed (normalised policy units, stored fp16 `chunks`, executed row 0, 50 x 7): max |diff| min / median / max 0.019 / 0.046 / 0.146; mean |diff| 0.0049 / 0.0086 / 0.0151; bit-identical in 0 of 20. For scale: in the clean episode the 4 noise-sample rows differ from the executed row by mean |diff| 0.0547 (median over episodes). First 10 executed actions, env units, max |diff| 0.0027 / 0.0071 / 0.0157. Outcome equal to the clean episode in 18 of 20 (not an analysis).


| episode | seed | first chunk row 0 max / mean abs diff vs clean | realised sd agent / wrist | outcome clean / noisy |
|---|---|---|---|---|
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_t | 0 | 0.055 / 0.0104 | 2.005 / 2.014 | False / False |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_t | 0 | 0.047 / 0.0095 | 2.009 / 2.015 | False / True |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_th | 2 | 0.042 / 0.0084 | 2.009 / 2.019 | True / True |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_th | 2 | 0.066 / 0.0106 | 2.009 / 2.021 | True / True |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_o | 3 | 0.042 / 0.0068 | 2.006 / 2.020 | True / True |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_o | 3 | 0.028 / 0.0068 | 2.007 / 2.019 | True / True |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_ | 0 | 0.064 / 0.0118 | 2.005 / 2.019 | True / True |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_ | 0 | 0.091 / 0.0118 | 2.005 / 2.019 | True / True |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_ | 2 | 0.064 / 0.0076 | 2.009 / 2.021 | True / True |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_ | 2 | 0.032 / 0.0088 | 2.009 / 2.022 | True / True |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_ | 3 | 0.030 / 0.0081 | 2.006 / 1.979 | True / True |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_ | 3 | 0.057 / 0.0085 | 2.005 / 1.981 | True / True |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_p | 0 | 0.045 / 0.0078 | 2.009 / 2.019 | True / True |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_p | 0 | 0.019 / 0.0049 | 2.010 / 2.019 | True / True |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_c | 2 | 0.055 / 0.0117 | 2.010 / 2.021 | True / True |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_c | 2 | 0.044 / 0.0095 | 2.011 / 2.021 | False / True |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|in | 3 | 0.037 / 0.0072 | 2.005 / 2.018 | True / True |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|in | 3 | 0.033 / 0.0065 | 2.008 / 2.019 | False / False |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_micr | 0 | 0.066 / 0.0105 | 2.001 / 2.020 | True / True |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_micr | 0 | 0.146 / 0.0151 | 2.004 / 2.020 | False / False |

Flow-noise identity (sd-0 run of the same cell and seed, separate process):

| episode | sd-0 image diff | flow md5 equal (common calls) | call-0 md5 sd 0 / sd 2 | sd-0 first chunk == clean | sd-0 first emb == clean | sd-0 whole episode == clean | sd-2 vs sd-0 first chunk max diff |
|---|---|---|---|---|---|---|---|
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_t | 0 | 50 / 50 | 4bd2dae1 / 4bd2dae1 | True | True | True | 0.0548 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_th | 0 | 25 / 25 | f9011ef4 / f9011ef4 | True | True | True | 0.042 |
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_o | 0 | 24 / 24 | 26a967cb / 26a967cb | True | True | True | 0.042 |

## (d) re-run of 2 noisy episodes (separate process): PASS

| episode | outcome first / re-run | T | bit-identical (all arrays) | arrays differing | first differing action step |
|---|---|---|---|---|---|
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_t | False / False | 500 / 500 | True (except XML text: True) | none | None |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|in | True / True | 401 / 401 | True (except XML text: True) | none | None |

## (f) recorded values finite and inside campaign 2's range: PASS (amended rule; original rule: PASS)

**Criterion (f) amended by the lead after the first evaluation (gates of 2026-11-19 16:37)**: the original rule (every value inside the per-dimension min / max over campaign 2) was replaced by: no non-finite recorded value and no value outside campaign 2's 0.01-99.99 percentile span per action dimension widened to 1.5 x (the rule of results/gpu_check/scan.md; bounds from all values of all 2,000 campaign-2 episodes, results/sensor/c2_ranges.json key 'pct', scripts/t7_c2_pct.py). Reason (lead): 'A bit-identical reproduction of an existing, valid episode cannot be evidence of a fault; a strict min / max over 2,000 other episodes is simply exceeded now and then by a healthy episode (campaign 2 has no seed-0 episodes and no displaced scenes).' Results under both rules below; the verdict uses the amended rule. First version of this file: validation_v1_20261119-1637.md.

31 validation episodes; episodes with any non-finite recorded float array: 0.

| rule | array | episodes out of range | values out of range | largest exceedance |
|---|---|---|---|---|
| original: campaign-2 min / max | action | 0 | 0 | 0 |
| original: campaign-2 min / max | chunks_env | 0 | 0 | 0 |
| original: campaign-2 min / max | chunks | 0 | 0 | 0 |
| amended: 0.01-99.99 % span x 1.5 | action | 0 | 0 | 0 |
| amended: 0.01-99.99 % span x 1.5 | chunks_env | 0 | 0 | 0 |
| amended: 0.01-99.99 % span x 1.5 | chunks | 0 | 0 | 0 |

## (e) memory and speed per worker (reported only)

31 validation episodes, one worker process at a time: GPU memory per worker median - MiB, max - MiB (0 samples of logs/sensor/gpu_log.csv); wall per episode mean 57.3 s, median 51.1 s (= 63 episodes / h for one worker); median inference 1188 ms per call; 5.43 env steps / s; crashed records 0.

