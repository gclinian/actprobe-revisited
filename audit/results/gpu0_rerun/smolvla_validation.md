# SmolVLA GPU-0 re-run: validation before the campaign

[exp-G0S], 2026-11-19 23:55. Episodes: data/smolvla_nominal/_rr_validate/ (c1, c2, c4: six GPU-0 keys re-run on GPU 1; c1_rep, c2_rep: a second GPU-1 run of two of them). Runs: scripts/gpu0_rr_validate.sh (one worker on GPU 1 next to the six campaign-8 workers; module aprollout.rollout_rerun = the source campaign's unchanged worker code; both files were renamed afterwards to scripts/g0s_validate.sh and src/aprollout/g0s_rollout_rerun.py, code unchanged except names in comments). Checks: scripts/g0s_scene_check.py (per directory: results/gpu0_rerun/smolvla__rr_validate__<d>/).

## Check 1 (same scene) and check 2 (same noise), original (GPU 0) vs re-run (GPU 1)

| set | key | reset index (dummy resets) | scene identical | max abs diff | XML equal (w/o content_type) | noise seed equal | first chunk, executed row: max abs diff | all 6 rows | first differing call | all chunks identical | outcome orig -> re-run | T orig -> re-run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c1 | `pick_up_the_black_bowl_between_the_plate_and_the_ramekin_and_place_it_on_the_plate|seed0|init9` | 10 (9) | yes | 0 | True | True (1378000903) | 0 | 0 | -1 | True | True -> True | 82 -> 82 |
| c1 | `put_the_cream_cheese_in_the_bowl|seed0|init5` | 6 (5) | yes | 0 | True | True (453439391) | 0 | 0 | -1 | True | False -> False | 300 -> 300 |
| c1 | `KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed1|init5` | 6 (5) | yes | 0 | True | True (1362138568) | 0 | 0 | 16 | False | True -> True | 236 -> 242 |
| c2 | `KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed3|init2` | 3 (2) | yes | 0 | True | True (128267612) | 0 | 0 | -1 | True | False -> False | 500 -> 500 |
| c2 | `LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket|seed5|init9` | 10 (9) | yes | 0 | True | True (1200025632) | 0 | 0 | -1 | True | True -> True | 228 -> 228 |
| c4 | `KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init7|pert100um` | 8 (7) | yes | 0 | True | True (1308079754) | 0 | 0 | -1 | True | True -> True | 230 -> 230 |

**Scenes: all identical** (exact equality of sim_state_after_reset, sim_state_after_init, sim_state_settled, fixture_pos/quat, model_body_pos/quat, body and fixture names; for campaign 4 also the init-file state, the displacement draws dxdy/theta and the object poses after displacement).

## Repeat test: GPU-1 re-run vs a second GPU-1 re-run

| key | scene identical | first chunk max abs diff | first differing call | all chunks identical | actions identical | outcome run 1 / run 2 | T run 1 / run 2 |
|---|---|---|---|---|---|---|---|
| `KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed1|init5` | yes | 0 | 16 | False | False | True / True | 242 / 236 |
| `LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket|seed5|init9` | yes | 0 | -1 | True | True | True / True | 228 / 228 |

Second GPU-1 run vs the GPU-0 original for `KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed1|init5`: scene yes, all chunks identical True, actions identical True, T 236 -> 236. So this key's first GPU-1 run diverged from the original at call 16 while the second GPU-1 run reproduced the GPU-0 original bit for bit: GPU-1 inference is itself not always bit-reproducible run to run, and the one GPU-0 vs GPU-1 divergence seen in validation is of the same kind.

first differing call = index of the first policy call whose stored chunks (float16) differ; -1 = none.
