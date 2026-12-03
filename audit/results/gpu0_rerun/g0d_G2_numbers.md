# Numbers for prediction G2 (and the campaign-4 valid-set check)

Written by scripts/g0d_c4_g2.py ([exp-G0D]) at 2026-11-21 01:28 (CPU). No verdict is given here; each condition is stated as number against threshold. Last record per key; failure = success flag false; 'before' = original campaign directory, 'after' = <campaign>_valid.

## 1. campaign4_valid, checked from the files

- valid_set.json: built 2026-11-21 01:24:49, planned 2500, present 2500, from original GPU-1 1248, from GPU-1 re-runs 1252, missing 0, complete True, re-run COMPLETE file True.
- episodes.jsonl: 2500 records, 2500 distinct keys; plan keys 2500; keys in plan but not in the valid set: 0.
- by symlink target directory and rerun_of_gpu0 flag: campaign4 / rerun=False: 1248, campaign4_gpu1 / rerun=True: 1252
- gpu field of the valid record: {'1': 2500}; gpu field of the source record the symlink points to: {'1': 2500}; cuda_visible_devices recorded: {'1': 2500}
- GPU-0 keys in the original campaign 4: 1252; valid-set episodes whose file or record is from GPU 0 (or from any other directory): **0**

### Per displacement level (all 500 keys of a level; before = original campaign 4, after = campaign4_valid)

| level | n | GPU-0 keys re-run | failure before | failure after | after - before (points) | outcomes differ |
|---|---|---|---|---|---|---|
| 0 mm | 500 | 500 | 29.20 % (146/500) | 29.20 % (146/500) | +0.00 | 2 |
| 0.1 mm | 500 | 500 | 28.80 % (144/500) | 28.60 % (143/500) | -0.20 | 3 |
| 1 mm | 500 | 0 | 29.20 % (146/500) | 29.20 % (146/500) | +0.00 | 0 |
| 3 mm | 500 | 0 | 28.60 % (143/500) | 28.60 % (143/500) | +0.00 | 0 |
| 10 mm | 500 | 252 | 32.40 % (162/500) | 32.40 % (162/500) | +0.00 | 0 |
| **all** | 2500 | 1252 | 29.64 % (741/2500) | 29.60 % (740/2500) | -0.04 | 5 |

Outcomes that differ (GPU-0 original vs GPU-1 re-run; 5 of 1252 re-run keys):

| level | task | seed | init | original | re-run | T orig -> re-run | first differing call |
|---|---|---|---|---|---|---|---|
| 0 mm | KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_th | 0 | 2 | S | F | 329 -> 500 | 6 |
| 0 mm | KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 0 | 27 | F | S | 500 -> 441 | 5 |
| 0.1 mm | KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_th | 0 | 32 | S | F | 311 -> 500 | 6 |
| 0.1 mm | KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 0 | 13 | F | S | 500 -> 489 | 9 |
| 0.1 mm | KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 0 | 27 | F | S | 500 -> 386 | 5 |

## 2. G2 condition (a): outcome differs between GPU-0 original and GPU-1 re-run

| campaign | GPU-0 keys in the original (last record gpu 0) | re-run pairs checked (compare.csv) | gpu_orig 0 / gpu_rerun 1 | scene identical | outcome differs | share |
|---|---|---|---|---|---|---|
| campaign1 | 1900 | 1900 | 1900 | 1900 | 8 | 0.42 % |
| campaign2 | 1030 | 1030 | 1030 | 1030 | 4 | 0.39 % |
| campaign4 | 1252 | 1252 | 1252 | 1252 | 5 | 0.40 % |
| **1 + 2 + 4** | 4182 | 4182 | | | **17** | **0.41 %** [Wilson 95 % 0.25 %, 0.65 %] |

- Denominator found: **4182** re-run keys (G2 text: 4,182). Threshold: at most 3 %. Value: **17 / 4182 = 0.41 %**.

## 3. G2 condition (b): yardstick, two GPU-1 runs of the same key

- campaign1_valid, LIBERO-10, seed 0: 500 episodes; campaign4_valid, 0 mm level: 500 episodes; matched by key (campaign-4 key without '|pert0um'): 500; unmatched 0; matched but not both GPU 1: 0.
- Source of the two episodes of each pair (valid-set source dirs): data/smolvla_nominal/campaign1 x data/smolvla_nominal/campaign4_gpu1: 250, data/smolvla_nominal/campaign1_gpu1 x data/smolvla_nominal/campaign4_gpu1: 250
- Same key apart from the campaign, checked in the npz meta (task, task_id, bench, seed, init, init_file, reset_index, reset_seed, noise_seed, policy, replan, max_steps, settle_steps, n_samples, camera): 500 of 500 equal. The campaign-1 npz meta has no reset_index field (it predates it); campaign 1's reset index was taken from: {'rerun_extra': 250, 'reconstructed init%10+1': 250} and compared with campaign 4's recorded reset_index.
- Initial scene (sim_state_after_reset / after_init / settled, fixture and body poses, names) exactly equal: 500 of 500; compiled XML equal (mod content_type): 500 of 500.
- **Valid pairs (meta equal and scene identical): 500** (G2 text: 500).
- Outcome differs: **0 of 500 = 0.00 %** [Wilson 95 % 0.00 %, 0.76 %] (over all 500 matched GPU-1 pairs: 0).
- Bit-identity (traces exist for all pairs: chunks, actions in the npz): first chunk executed row equal 500 of 500; all chunks identical 472; executed actions identical 472; length equal 489; first differing call where they differ (n = 28) min/median/max: 5 / 13 / 49.
- Context (not part of G2): the GPU-0 originals of the same pairs (250 pairs with both originals on GPU 0): outcome differs in 0.

- Condition (b) as numbers: GPU-0 vs GPU-1 share 0.41 % (all three campaigns) minus GPU-1 vs GPU-1 share 0.00 % = **+0.41 points**; threshold: not more than +2 points.

  Per campaign, the same difference: campaign1 +0.42; campaign2 +0.39; campaign4 +0.40 points.

## 4. G2 condition (c): failure rate per campaign, original set vs valid set

| campaign | n before (original, non-error) | failure before | n after (valid) | failure after | after - before (points) | |difference| < 1 point? (number vs threshold) |
|---|---|---|---|---|---|---|
| campaign1 | 4000 of 4000 | 18.05 % | 4000 of 4000 | 18.05 % | +0.00 | 0.00 vs < 1 |
| campaign2 | 2000 of 2000 | 32.20 % | 2000 of 2000 | 32.20 % | +0.00 | 0.00 vs < 1 |
| campaign4 | 2500 of 2500 | 29.64 % | 2500 of 2500 | 29.60 % | -0.04 | 0.04 vs < 1 |

The last column restates the number against the threshold; no verdict is drawn here.

Scope: G2 names campaigns 1, 2 and 4 (SmolVLA). Other SmolVLA GPU-0 episodes (validate: 4 keys, re-run complete with 0 outcome differences; _validate_perturb: 19 keys, stage 5 of the chain) are not in these counts.
Run time 43 s.
