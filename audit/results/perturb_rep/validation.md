# Campaign 8 (replicates of the 3 mm displaced scenes): validation before launch ([exp-T7], written 2026-11-21 05:34 by scripts/t7_validation_md.py)

Code: src/aprollout/rollout_perturb_rep.py (+ retry_queue.py). Raw outputs: data/smolvla_nominal/_validate_perturb_rep/{rep, reg0}; numbers: data/smolvla_nominal/_validate_perturb_rep/checks.json (scripts/perturb_rep_validate.py).

**Verdict: FAIL: 4** (criteria in the docstring of scripts/t7_validation_md.py, fixed before any validation episode finished except the amendment of (f) by the lead after the first evaluation, see (f)).

## (1) scene after displacement and settling vs the campaign-4 3 mm episode of the cell: PASS (20 of 20)

Largest |difference| over the episodes (first-call images reported only): sim_state_after_reset 0, sim_state_after_init 0, sim_state_settled 0, sim_state_init_file 0, fixture_pos 0, fixture_quat 0, fixture_names 0, body_names 0, model_body_pos 0, model_body_quat 0, perturb_dxdy 0, perturb_theta 0, perturb_redraws 0, perturb_obj_names 0, perturb_obj_index 0, perturb_pos_before 0, perturb_pos_after 0, perturb_pos_first_obs 0, perturb_quat_after 0, perturb_quat_first_obs 0, first_img_agentview 0, first_img_wrist 0, call_state0 0. Objects per scene [2, 4, 5, 8]; redraws 0; cells with fixtures 10; env re-created for the reset index in 7; normalised XML equal in 20 of 20.


## (2) displacement reproduced from the seed (plan time, all scenes): PASS

500 scenes, 2000 objects, exactly equal (float64) 2000, max |diff| 0.0 m (redraws in campaign 4: 3). At run time the hook's dx, dy, redraws and object names are asserted equal to campaign 4's record before the first policy call (an inequality aborts the episode).


## (3) first-call chunk: PASS

Minimum over the 20 episodes of the max |difference| (normalised, 6 rows) of the first-call chunk vs: c4_3000um_seed0 0.344, c4_0um_seed0 0.604, c4_100um_seed0 0.608, c4_1000um_seed0 0.498, c4_10000um_seed0 0.584, c2_clean_same_seed 0.330, other campaign-8 validation episodes 0.811. Differs from all in 20 of 20; noise seed equal to campaign 2's in 20; differs from campaign 4's (seed 0) in 20. Executed row vs campaign 4 3 mm, mean |diff| median 0.0543.


## (4) recording format vs campaign 4: FAIL

npz arrays only in campaign 4: []; only in campaign 8: []; record fields only in campaign 4: ['rerun_of_gpu0', 'source_dir']; only in campaign 8: ['c4_file', 'c4_key', 'dxdy_equal_c4', 'expected_dxdy', 'expected_obj_index', 'expected_obj_names', 'expected_redraws']; meta_json fields only in campaign 8: ['c4_key', 'campaign_variant', 'dxdy_equal_c4'].


## (5) regression: noise seed 0 through the new module vs the campaign-4 3 mm episode: PASS

- LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the: outcome True / True, T 276 / 276, 54 arrays compared, differing: none -> bit-identical True
- LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolat: outcome False / False, T 500 / 500, 54 arrays compared, differing: model_xml_zlib: text differs; equal normalised: True -> bit-identical False

## (6) = (f) recorded values finite and inside campaign 2's range: PASS (amended rule; original rule: FAIL)

**Criterion (f) amended by the lead after the first evaluation (gates of 2026-11-19 16:37)**: the original rule (every value inside the per-dimension min / max over campaign 2) was replaced by: no non-finite recorded value and no value outside campaign 2's 0.01-99.99 percentile span per action dimension widened to 1.5 x (the rule of results/gpu_check/scan.md; bounds from all values of all 2,000 campaign-2 episodes, results/sensor/c2_ranges.json key 'pct', scripts/t7_c2_pct.py). Reason (lead): 'A bit-identical reproduction of an existing, valid episode cannot be evidence of a fault; a strict min / max over 2,000 other episodes is simply exceeded now and then by a healthy episode (campaign 2 has no seed-0 episodes and no displaced scenes).' Results under both rules below; the verdict uses the amended rule. First version of this file: validation_v1_20261119-1637.md.

22 validation episodes; episodes with any non-finite recorded float array: 0.

| rule | array | episodes out of range | values out of range | largest exceedance |
|---|---|---|---|---|
| original: campaign-2 min / max | action | 1 | 2 | 0.02799 |
| original: campaign-2 min / max | chunks_env | 1 | 4 | 0.02734 |
| original: campaign-2 min / max | chunks | 1 | 4 | 0.0625 |
| amended: 0.01-99.99 % span x 1.5 | action | 0 | 0 | 0 |
| amended: 0.01-99.99 % span x 1.5 | chunks_env | 0 | 0 | 0 |
| amended: 0.01-99.99 % span x 1.5 | chunks | 0 | 0 | 0 |

Episodes outside either rule:

- reg0 LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the: non-finite []; original rule action 2 values dims [2] (max 0.028), chunks_env 4 values dims [2] (max 0.0273), chunks 4 values dims [2] (max 0.0625); amended rule action 0, chunks_env 0, chunks 0
