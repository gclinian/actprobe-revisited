# Campaign 4: scene sensitivity (SmolVLA, LIBERO-10) -- built 2026-11-21 05:31

Campaign 4 status at build time: 2500 of 2500 planned episodes finished (0 with an error). Levels complete: 0 (re-run), 0.1 mm, 10 mm, 1 mm, 3 mm. In progress: none. Not started: none. Reported here (>= 50 finished scenes): 0 (re-run), 0.1 mm, 10 mm, 1 mm, 3 mm.

Built by scripts/perturb_pipeline.sh -> scripts/perturb_analysis.py. Scenes = LIBERO-10 initial states (10 tasks x 50). Every campaign-4 episode replicates the campaign-1 noise-seed-0 episode of its scene except for the displacement delta of every movable object (results/perturb/validation.md). Bootstrap 2000 resamples, rep_analysis weights; [init] = initial states within task, [task] = tasks. No interpretation in this file.

Check: in all 472 level-0 episodes with bit-identical actions the per-call STAC series equals the campaign-1 series exactly.


## S0. Data status

Failure rate = mean over finished scenes [init] [task] (each scene weight 1). Paired difference = failure of the level's episode minus failure of the level-0 re-run, on scenes finished at both, percentage points. Flagged = penetration rule not satisfiable after 20 redraws. Levels with fewer than 50 finished scenes: counts only.

| level | planned | finished | errors | scenes ok | flagged | redraws | failure % | [init] | [task] | common scenes with level 0 | failure - level 0 (points) | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 (re-run) | 500 | 500 | 0 | 500 | 0 | 0 | 29.2 | [25.6, 32.8] | [17.8, 41.4] | - | - | - | - |
| 0.1 mm | 500 | 500 | 0 | 500 | 0 | 2 | 28.6 | [25.2, 32.0] | [15.6, 42.4] | 500 | -0.6 | [-4.0, 2.8] | [-4.2, 3.4] |
| 10 mm | 500 | 500 | 0 | 500 | 0 | 7 | 32.4 | [28.6, 36.0] | [20.0, 45.4] | 500 | +3.2 | [-1.4, 8.0] | [-0.6, 7.6] |
| 1 mm | 500 | 500 | 0 | 500 | 0 | 5 | 29.2 | [25.4, 32.6] | [18.0, 41.0] | 500 | +0.0 | [-3.8, 3.8] | [-4.8, 5.4] |
| 3 mm | 500 | 500 | 0 | 500 | 0 | 3 | 28.6 | [25.2, 32.0] | [16.4, 40.8] | 500 | -0.6 | [-5.0, 3.6] | [-5.4, 4.6] |
| ref: campaign 1 seed 0 (original recording) | - | - | - | 500 | - | - | 29.2 | [25.6, 32.8] | [17.8, 41.4] | - | - | - | - |
| ref: campaign 2 seeds 2-5 (per scene mean) | - | - | - | 500 | - | - | 32.2 | [29.4, 35.0] | [19.4, 45.3] | - | - | - | - |


## S1. Re-run floor: level 0 against the campaign-1 seed-0 recording of the same scene

500 scenes. Simulator state after init AND at the first policy observation identical to campaign 1 in 500 of 500 scenes. Shares with [init] [task] intervals.

| statistic | scenes | count | share % | [init] | [task] |
|---|---|---|---|---|---|
| (a) same outcome | 500 | 500 | 100.0 | [100.0, 100.0] | [100.0, 100.0] |
| (b) same outcome and same length | 500 | 489 | 97.8 | [96.4, 99.0] | [95.4, 99.6] |
| (c) bit-identical executed actions (whole episode) | 500 | 472 | 94.4 | [92.4, 96.2] | [89.4, 98.4] |
| outcome flips: campaign-1 success -> re-run failure | 500 | 0 | - | - | - |
| outcome flips: campaign-1 failure -> re-run success | 500 | 0 | - | - | - |


Not bit-identical: 28 episodes. First policy call whose executed chunk differs (from the first differing executed action; call index 0-based): median 13, quartiles 10 / 36, min 5, max 49. Counts: 0-0: 0, 1-4: 0, 5-9: 7, 10-19: 9, 20-29: 4, 30-39: 4, 40-49: 4.

At that call: proprio state identical in 28, simulator state identical in 28, VLM embedding identical in 0, stored chunk identical in 0 of 28; identical up to the shorter episode's end (lengths differ only): 0.


Breakdown of (c), bit-identical executed actions:

| by | value | scenes | identical | identical % |
|---|---|---|---|---|
| original GPU | 1 | 500 | 472 | 94.4 |
| original worker | w0 | 40 | 40 | 100.0 |
| original worker | w1 | 180 | 167 | 92.8 |
| original worker | w2 | 40 | 39 | 97.5 |
| original worker | w3 | 160 | 152 | 95.0 |
| original worker | w4 | 40 | 35 | 87.5 |
| original worker | w5 | 40 | 39 | 97.5 |
| original GPU/worker | 1/w0 | 40 | 40 | 100.0 |
| original GPU/worker | 1/w1 | 180 | 167 | 92.8 |
| original GPU/worker | 1/w2 | 40 | 39 | 97.5 |
| original GPU/worker | 1/w3 | 160 | 152 | 95.0 |
| original GPU/worker | 1/w4 | 40 | 35 | 87.5 |
| original GPU/worker | 1/w5 | 40 | 39 | 97.5 |
| re-run GPU | 1 | 500 | 472 | 94.4 |
| re-run worker | w0 | 445 | 419 | 94.2 |
| re-run worker | w1 | 50 | 48 | 96.0 |
| re-run worker | w2 | 5 | 5 | 100.0 |
| task | KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 50 | 40 | 80.0 |
| task | KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 50 | 45 | 90.0 |
| task | KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 50 | 45 | 90.0 |
| task | KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 50 | 42 | 84.0 |
| task | LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 50 | 50 | 100.0 |
| task | LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 50 | 50 | 100.0 |
| task | LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 50 | 50 | 100.0 |
| task | LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 50 | 50 | 100.0 |
| task | LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 50 | 50 | 100.0 |
| task | STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 50 | 50 | 100.0 |


## S2. Same-noise curve: perturbed episode against the level-0 re-run (same noise seed 0)

Scenes finished at the level AND at level 0. Disagreement = share of scenes whose outcome differs, %, [init] [task]. Flips relative to level 0 (S->F: level-0 success, perturbed failure). |dT| = mean absolute length difference (env steps) over same-outcome pairs (both-success pairs in brackets). Reference rows on the same scenes: floor = level 0 vs the campaign-1 recording; fresh noise = mean over seeds 2-5 replicates of [level-0 outcome != replicate outcome]. Paired difference = per-scene disagreement minus the fresh-noise value, mean over scenes (points).

| level | scenes | disagree vs level 0 % | [init] | [task] | flips S->F / F->S | |dT| same outcome (both succ) | disagree vs c1 recording % | [init] | flips vs c1 S->F / F->S | floor: level 0 vs c1 % | [init] | fresh noise: level 0 vs s2-5 % | [init] | level - fresh (points) | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.1 mm | 500 | 15.8 | [12.8, 18.8] | [9.8, 22.4] | 38 / 41 | 8.9 (11.9) | 15.8 | [12.8, 18.8] | 38 / 41 | 0.0 | [0.0, 0.0] | 18.7 | [16.4, 21.1] | -2.9 | [-6.0, 0.1] | [-6.6, 0.8] |
| 10 mm | 500 | 27.2 | [23.6, 30.8] | [18.6, 35.6] | 76 / 60 | 20.2 (26.4) | 27.2 | [23.6, 30.8] | 76 / 60 | 0.0 | [0.0, 0.0] | 18.7 | [16.4, 21.1] | +8.5 | [4.5, 12.4] | [4.0, 14.2] |
| 1 mm | 500 | 20.4 | [17.0, 23.8] | [15.0, 25.6] | 51 / 51 | 14.4 (18.9) | 20.4 | [17.0, 23.8] | 51 / 51 | 0.0 | [0.0, 0.0] | 18.7 | [16.4, 21.1] | +1.7 | [-1.7, 5.1] | [-3.1, 6.2] |
| 3 mm | 500 | 25.0 | [21.4, 28.6] | [16.2, 33.0] | 61 / 64 | 16.4 (21.0) | 25.0 | [21.4, 28.6] | 61 / 64 | 0.0 | [0.0, 0.0] | 18.7 | [16.4, 21.1] | +6.3 | [2.3, 10.2] | [2.5, 10.9] |


## S3. Different-noise curve: level episode against the exact replicates of seeds 2-5

Per scene: D = mean over seeds 2-5 replicates of [level episode outcome != replicate outcome]; DE = mean over pairs of seeds 2-5 replicates (pairs not involving seed 0) of [outcomes differ]; d = D - DE, mean over scenes, points [init] [task]. If the level episode were one more exact replicate, E[D] = E[DE]. Correlation form: pooled pairwise ICC (A1 definition: sum over pairs c_j c_k / sum over pairs (c_j^2 + c_k^2)/2, c = outcome - task failure rate) for the pairs (level episode, seed 2-5 replicate) and for the pairs among seeds 2-5; ONE task rate per task over all episodes used (level episodes + seeds 2-5 of the same scenes), recomputed in every resample; difference = cross - among. Reference rows: the campaign-1 seed-0 recording treated as a level, and the fixture-shift result of results/rep/A3 (seed 1 against the exact replicates seeds 0, 2-5; its DE includes seed 0, so it is not on exactly the same footing).

| level | task group | scenes | D % | DE % | d = D - DE (points) | [init] | [task] | ICC cross | ICC among s2-5 | cross - among | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 (re-run) | pooled | 500 | 18.7 | 17.5 | +1.2 | [-0.9, 3.4] | [-0.3, 2.7] | 0.459 | 0.494 | -0.035 | [-0.096, 0.021] | [-0.075, 0.010] |
| 0 (re-run) | KITCHEN/STUDY (5 tasks) | 250 | 13.9 | 11.9 | +2.0 | [-0.6, 4.9] | [0.8, 3.3] | 0.472 | 0.553 | -0.081 | [-0.192, 0.017] | [-0.121, -0.049] |
| 0 (re-run) | LIVING_ROOM (5 tasks) | 250 | 23.5 | 23.1 | +0.4 | [-2.5, 3.7] | [-2.1, 3.1] | 0.450 | 0.456 | -0.006 | [-0.083, 0.059] | [-0.066, 0.062] |
| 0.1 mm | pooled | 500 | 18.5 | 17.5 | +1.0 | [-1.1, 3.3] | [-2.2, 4.8] | 0.439 | 0.494 | -0.054 | [-0.122, 0.009] | [-0.183, 0.050] |
| 0.1 mm | KITCHEN/STUDY (5 tasks) | 250 | 14.7 | 11.9 | +2.8 | [-0.2, 6.0] | [0.3, 7.7] | 0.408 | 0.553 | -0.145 | [-0.275, -0.031] | [-0.289, -0.019] |
| 0.1 mm | LIVING_ROOM (5 tasks) | 250 | 22.3 | 23.1 | -0.8 | [-3.6, 2.3] | [-4.5, 6.1] | 0.458 | 0.456 | +0.002 | [-0.075, 0.070] | [-0.173, 0.092] |
| 10 mm | pooled | 500 | 28.9 | 17.5 | +11.4 | [8.3, 14.7] | [7.0, 16.9] | 0.175 | 0.493 | -0.319 | [-0.406, -0.238] | [-0.464, -0.204] |
| 10 mm | KITCHEN/STUDY (5 tasks) | 250 | 23.9 | 11.9 | +12.0 | [8.0, 16.1] | [4.3, 22.0] | 0.113 | 0.553 | -0.440 | [-0.583, -0.307] | [-0.655, -0.228] |
| 10 mm | LIVING_ROOM (5 tasks) | 250 | 33.9 | 23.1 | +10.8 | [5.9, 15.9] | [4.2, 16.6] | 0.213 | 0.456 | -0.243 | [-0.357, -0.135] | [-0.368, -0.124] |
| 1 mm | pooled | 500 | 22.4 | 17.5 | +4.9 | [2.4, 7.5] | [2.4, 7.9] | 0.355 | 0.494 | -0.139 | [-0.212, -0.071] | [-0.244, -0.063] |
| 1 mm | KITCHEN/STUDY (5 tasks) | 250 | 17.9 | 11.9 | +6.0 | [2.7, 9.7] | [2.2, 11.9] | 0.346 | 0.553 | -0.207 | [-0.334, -0.094] | [-0.367, -0.087] |
| 1 mm | LIVING_ROOM (5 tasks) | 250 | 26.9 | 23.1 | +3.8 | [0.3, 7.6] | [0.9, 6.9] | 0.361 | 0.457 | -0.096 | [-0.184, -0.014] | [-0.216, -0.019] |
| 3 mm | pooled | 500 | 26.8 | 17.5 | +9.3 | [6.2, 12.4] | [5.5, 13.4] | 0.213 | 0.494 | -0.281 | [-0.368, -0.196] | [-0.364, -0.208] |
| 3 mm | KITCHEN/STUDY (5 tasks) | 250 | 18.1 | 11.9 | +6.2 | [2.6, 9.9] | [2.2, 9.6] | 0.294 | 0.553 | -0.260 | [-0.396, -0.137] | [-0.431, -0.138] |
| 3 mm | LIVING_ROOM (5 tasks) | 250 | 35.5 | 23.1 | +12.4 | [7.6, 17.4] | [5.7, 19.8] | 0.165 | 0.457 | -0.292 | [-0.405, -0.181] | [-0.404, -0.192] |
| ref: c1 seed 0 recording | pooled | 500 | 18.7 | 17.5 | +1.2 | [-0.9, 3.4] | [-0.3, 2.7] | 0.459 | 0.494 | -0.035 | [-0.096, 0.021] | [-0.075, 0.010] |
| ref: c1 seed 0 recording | KITCHEN/STUDY (5 tasks) | 250 | 13.9 | 11.9 | +2.0 | [-0.6, 4.9] | [0.8, 3.3] | 0.472 | 0.553 | -0.081 | [-0.192, 0.017] | [-0.121, -0.049] |
| ref: c1 seed 0 recording | LIVING_ROOM (5 tasks) | 250 | 23.5 | 23.1 | +0.4 | [-2.5, 3.7] | [-2.1, 3.1] | 0.450 | 0.456 | -0.006 | [-0.083, 0.059] | [-0.066, 0.062] |
| ref: fixture shift (A3, seed 1, shifted) | - | 250 | 18.7 | 12.7 | +6.0 | [2.9, 9.5] | [2.7, 9.2] | - | - | - | - | - |
| ref: fixture shift (A3, seed 1, control (exact)) | - | 250 | 23.2 | 23.3 | -0.1 | [-2.7, 3.0] | [-2.8, 2.8] | - | - | - | - | - |


([task] intervals only where the group has more than one task.)


## S4. Replicate reference: episodes scored by the failure fraction of m exact replicates (seeds 2-5)

Score of an episode = failure fraction of m of the seeds 2-5 replicates of its scene (exact average over all m-subsets, hypergeometric; definition of A2's seed-1 rows, with the replicate pool = seeds 2-5 only). Same-task AUROC %, pair-weighted over tasks, [init] [task].

| episodes scored | m | scenes | same-task pairs | AUROC % | [init] | [task] |
|---|---|---|---|---|---|---|
| 0 (re-run) | 1 | 500 | 4254 | 73.5 | [69.8, 76.9] | [68.7, 78.6] |
| 0 (re-run) | 2 | 500 | 4254 | 79.2 | [75.1, 83.1] | [74.2, 85.1] |
| 0 (re-run) | 3 | 500 | 4254 | 82.0 | [77.8, 86.0] | [76.9, 88.2] |
| 0 (re-run) | 4 | 500 | 4254 | 83.8 | [79.4, 87.8] | [78.6, 90.3] |
| 0.1 mm | 1 | 500 | 3867 | 73.6 | [69.8, 77.3] | [68.2, 81.1] |
| 0.1 mm | 2 | 500 | 3867 | 79.2 | [74.8, 83.4] | [72.1, 87.3] |
| 0.1 mm | 3 | 500 | 3867 | 81.7 | [77.1, 86.0] | [73.9, 90.0] |
| 0.1 mm | 4 | 500 | 3867 | 83.0 | [78.2, 87.6] | [74.9, 91.2] |
| 10 mm | 1 | 500 | 4390 | 58.8 | [54.7, 62.8] | [51.6, 63.2] |
| 10 mm | 2 | 500 | 4390 | 61.0 | [55.8, 65.8] | [52.0, 66.7] |
| 10 mm | 3 | 500 | 4390 | 62.1 | [56.3, 67.2] | [52.0, 68.8] |
| 10 mm | 4 | 500 | 4390 | 62.9 | [56.9, 68.4] | [52.3, 70.6] |
| 1 mm | 1 | 500 | 4256 | 68.4 | [64.6, 72.2] | [62.7, 72.9] |
| 1 mm | 2 | 500 | 4256 | 72.8 | [68.5, 77.2] | [66.4, 77.1] |
| 1 mm | 3 | 500 | 4256 | 75.1 | [70.3, 79.7] | [68.4, 79.3] |
| 1 mm | 4 | 500 | 4256 | 76.5 | [71.4, 81.3] | [69.3, 80.9] |
| 3 mm | 1 | 500 | 4099 | 61.3 | [57.4, 65.5] | [57.6, 66.5] |
| 3 mm | 2 | 500 | 4099 | 63.8 | [59.0, 68.9] | [59.0, 70.0] |
| 3 mm | 3 | 500 | 4099 | 64.9 | [59.6, 70.5] | [59.5, 71.8] |
| 3 mm | 4 | 500 | 4099 | 65.5 | [59.8, 71.3] | [59.7, 72.8] |
| ref: c1 seed 0 recording | 1 | 500 | 4254 | 73.5 | [69.8, 76.9] | [68.7, 78.6] |
| ref: c1 seed 0 recording | 2 | 500 | 4254 | 79.2 | [75.1, 83.1] | [74.2, 85.1] |
| ref: c1 seed 0 recording | 3 | 500 | 4254 | 82.0 | [77.8, 86.0] | [76.9, 88.2] |
| ref: c1 seed 0 recording | 4 | 500 | 4254 | 83.8 | [79.4, 87.8] | [78.6, 90.3] |


## S5. Per task

Per level: failure % / S2 disagreement with the level-0 re-run % / S3 d = D - DE points (scenes). No intervals here (see S2 / S3 for pooled intervals).

| task | 0 (re-run) | 0.1 mm | 10 mm | 1 mm | 3 mm |
|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | 8.0 / - / +1.7 (50) | 6.0 / 6.0 / +0.7 (50) | 8.0 / 8.0 / +4.7 (50) | 6.0 / 6.0 / +0.7 (50) | 12.0 / 16.0 / +10.7 (50) |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | 4.0 / - / +0.0 (50) | 4.0 / 4.0 / +0.0 (50) | 6.0 / 6.0 / +1.0 (50) | 6.0 / 10.0 / +4.0 (50) | 0.0 / 4.0 / -1.0 (50) |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | 28.0 / - / +2.2 (50) | 20.0 / 24.0 / +11.2 (50) | 24.0 / 36.0 / +29.2 (50) | 26.0 / 30.0 / +16.2 (50) | 20.0 / 24.0 / +10.2 (50) |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | 42.0 / - / +4.3 (50) | 56.0 / 38.0 / +1.3 (50) | 62.0 / 28.0 / +14.3 (50) | 62.0 / 36.0 / +3.3 (50) | 60.0 / 30.0 / +5.3 (50) |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | 36.0 / - / +5.3 (50) | 28.0 / 20.0 / +12.3 (50) | 32.0 / 36.0 / +15.3 (50) | 30.0 / 18.0 / +3.3 (50) | 34.0 / 34.0 / +19.3 (50) |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | 64.0 / - / -1.3 (50) | 66.0 / 14.0 / -4.3 (50) | 62.0 / 46.0 / +18.7 (50) | 54.0 / 26.0 / +8.7 (50) | 50.0 / 42.0 / +20.7 (50) |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | 14.0 / - / -2.8 (50) | 8.0 / 10.0 / -3.8 (50) | 16.0 / 18.0 / +4.2 (50) | 8.0 / 18.0 / +5.2 (50) | 8.0 / 14.0 / +3.2 (50) |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | 40.0 / - / +2.0 (50) | 40.0 / 20.0 / -5.0 (50) | 50.0 / 38.0 / +4.0 (50) | 44.0 / 20.0 / +2.0 (50) | 44.0 / 40.0 / +8.0 (50) |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | 48.0 / - / -1.3 (50) | 52.0 / 20.0 / -3.3 (50) | 50.0 / 42.0 / +11.7 (50) | 38.0 / 26.0 / -0.3 (50) | 48.0 / 40.0 / +10.7 (50) |
| STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | 8.0 / - / +1.7 (50) | 6.0 / 2.0 / +0.7 (50) | 14.0 / 14.0 / +10.7 (50) | 18.0 / 14.0 / +5.7 (50) | 10.0 / 6.0 / +5.7 (50) |


## S6. Run-level check: STAC-Single same-task AUROC at q = 0.25

Definition of P3: episode score = running max of the cumulative chunk-overlap error over the first 13 calls (130 env steps); failures and successes still running at the cutoff; all same-task pairs, pair-weighted over tasks. AUROC % [init] [task].

| episodes | scenes | episodes used | same-task pairs | AUROC % | [init] | [task] |
|---|---|---|---|---|---|---|
| 0 (re-run) | 500 | 500 | 4254 | 72.4 | [66.6, 77.9] | [59.8, 84.3] |
| 0.1 mm | 500 | 500 | 3867 | 68.2 | [61.9, 74.3] | [57.7, 83.4] |
| 10 mm | 500 | 500 | 4390 | 72.5 | [66.9, 77.7] | [58.8, 86.7] |
| 1 mm | 500 | 500 | 4256 | 72.0 | [66.4, 77.7] | [57.9, 85.3] |
| 3 mm | 500 | 500 | 4099 | 75.8 | [70.2, 81.0] | [60.9, 89.0] |
| ref: c1 seed 0 recording (all scenes) | 500 | 500 | 4254 | 72.4 | [66.6, 77.9] | [59.7, 84.3] |
| ref: seeds 2-5 (all scenes) | 500 | 2000 | 69194 | 70.1 | [65.7, 74.1] | [59.7, 82.1] |


Files: results/perturb/S0_status.csv, results/perturb/S1_first_diff.csv, results/perturb/S1_rerun_floor.csv, results/perturb/S2_same_noise.csv, results/perturb/S3_different_noise.csv, results/perturb/S4_replicate_reference.csv, results/perturb/S5_per_task.csv, results/perturb/S6_stac_single_q025.csv. Run time 20 s (load 7 s, campaign-4 cache 8 s).
