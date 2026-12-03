# pi0.5 campaign 6: GPU-0 episodes re-run on GPU 1 — effect

Built 2026-11-21 03:18 by `python scripts/rr_pi05_effect.py` (CPU). GPU 0 is broken (DECISIONS.md 2026-11-19); every campaign-6 episode recorded on GPU 0 is re-run on GPU 1 with the same key, noise seed, reset path, preset and code (code differs only by the GPU guard, --keys-file and an additive preset; scratch/rr_pi05/rollout_pi0{,5}.diff_vs_campaign6.txt).

**COMPLETE: 1070 of 1070 GPU-0 keys have a GPU-1 re-run that passed the check** ({'new': 903, 'linked': 167}; 'linked' = re-runs from the GPU check of 2026-11-19 and the crash re-run, 'new' = data/pi05_nominal/campaign6_gpu1). Check rows not passing: 0; scene identical in 1070 of 1070 used re-runs (simulator state after reset / init / settle, fixtures, bodies, XML, first state: difference exactly 0; data/pi05_nominal/campaign6_gpu1/scene_check.csv). Bit-identical trajectories: 0 of 1069 with an original file.

## Outcomes of the GPU-0 keys: original (GPU 0) x re-run (GPU 1), 1069 keys

| original \ re-run | success | failure | total |
|---|---|---|---|
| success | 943 | 43 | 986 |
| failure | 33 | 50 | 83 |
| total | 976 | 93 | 1069 |

Outcome differs: 76 / 1069 = 7.1 % [5.7, 8.8]; original successes that fail on GPU 1: 43 / 986 = 4.4 % [3.3, 5.8]; original failures that succeed on GPU 1: 33 / 83 = 39.8 % [29.9, 50.5].

Reference on a healthy GPU (results/gpu_check: GPU-1 episodes re-run on GPU 1, selected the same way): successes that fail 1 / 48 = 2.1 % [0.4, 10.9]; failures that succeed 1 / 48 = 2.1 % [0.4, 10.9].

## Failure rate of the GPU-0 keys before (GPU 0) and after (GPU-1 re-run), paired

Difference = after - before (points); 95 % bootstrap over scenes within task.

| task | keys | before | after | difference [bootstrap] |
|---|---|---|---|---|
| t0 LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 90 | 3 / 90 = 3.3 % [1.1, 9.3] | 5 / 90 = 5.6 % [2.4, 12.4] | +2.2 [-2.4, +8.3] |
| t1 LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 130 | 4 / 130 = 3.1 % [1.2, 7.6] | 4 / 130 = 3.1 % [1.2, 7.6] | +0.0 [-2.3, +2.3] |
| t2 KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 130 | 6 / 130 = 4.6 % [2.1, 9.7] | 10 / 130 = 7.7 % [4.2, 13.6] | +3.1 [-1.6, +9.1] |
| t3 KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 90 | 2 / 90 = 2.2 % [0.6, 7.7] | 2 / 90 = 2.2 % [0.6, 7.7] | +0.0 [-3.3, +3.4] |
| t4 LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 90 | 3 / 90 = 3.3 % [1.1, 9.3] | 0 / 90 = 0.0 % [0.0, 4.1] | -3.3 [-7.5, +0.0] |
| t5 STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 110 | 8 / 110 = 7.3 % [3.7, 13.7] | 6 / 110 = 5.5 % [2.5, 11.4] | -1.8 [-7.6, +2.8] |
| t6 LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 120 | 8 / 120 = 6.7 % [3.4, 12.6] | 14 / 120 = 11.7 % [7.1, 18.6] | +5.0 [-0.8, +11.5] |
| t7 LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 100 | 11 / 100 = 11.0 % [6.3, 18.6] | 8 / 100 = 8.0 % [4.1, 15.0] | -3.0 [-7.4, +1.0] |
| t8 KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 79 | 33 / 79 = 41.8 % [31.5, 52.8] | 38 / 79 = 48.1 % [37.4, 58.9] | +6.3 [-3.7, +16.0] |
| t9 KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 130 | 5 / 130 = 3.8 % [1.7, 8.7] | 6 / 130 = 4.6 % [2.1, 9.7] | +0.8 [-1.6, +3.7] |
| **all** | 1069 | 83 / 1069 = 7.8 % [6.3, 9.5] | 93 / 1069 = 8.7 % [7.2, 10.5] | +0.9 [-0.6, +2.5] |

## Whole campaign 6

- As recorded (GPU 0 + GPU 1): 131 / 1499 = 8.7 % [7.4, 10.3] failures.
- GPU-1 originals only: 48 / 430 = 11.2 % [8.5, 14.5].
- Merged valid set (data/pi05_nominal/campaign6_valid, built 2026-11-21 03:14:32): 141 / 1500 = 9.4 % [8.0, 11.0] failures; 0 keys still missing.

## Headline values before / after

Before = results/rep_pi05_s012 (three-seed build of 2026-11-19 15:24, campaign 6 as recorded). After = results/gpu0_rerun/rep_pi05_valid (NOT YET BUILT: built by the chain when all GPU-0 keys are re-run; `bash scripts/rep_pi05_pipeline.sh --campaign campaign6_valid --seeds 0,1,2 --out results/gpu0_rerun/rep_pi05_valid`). The SmolVLA side of the cross-policy rows is results/rep in both, which itself still contains GPU-0 episodes until the SmolVLA re-runs are merged.

| value | before | after |
|---|---|---|
| episodes | 1500 | pending |
| failure rate % | 8.7 (131 / 1500) | pending |
| within-scene correlation (pooled pairwise ICC) | 0.210 [0.115, 0.294] | pending |
| replicate reference m = 1, AUROC % | 60.5 [55.7, 64.7] (14999 pairs) | pending |
| replicate reference m = 2, AUROC % | 66.7 [59.7, 72.0] (14999 pairs) | pending |
| matched pairs STAC-Single q = 0.25, % | 58.2 [49.3, 67.9] (158 pairs / 79 inits) | pending |
| matched pairs STAC-Single q = 0.50, % | 75.6 [66.4, 85.2] (123 pairs / 67 inits) | pending |
| STAC-Single same-task q = 0.25, AUROC % | 61.8 [55.7, 67.2] (14999 pairs / 500 inits) | pending |
| cross-policy SmolVLA / pi0.5: task-centred Pearson | 0.054 [-0.039, 0.151] (500 cells) | pending |
| cross-policy SmolVLA / pi0.5: Spearman (Fisher, within task) | 0.039 [-0.042, 0.130] | pending |

Files: results/gpu0_rerun/pi05_campaign6_effect.md, pi05_campaign6_effect_pairs.csv, pi05_campaign6_effect_tasks.csv, pi05_campaign6_effect_headline.csv; scene check results/gpu0_rerun/pi05_scene_check.csv.

