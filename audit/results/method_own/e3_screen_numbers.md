# Screening numbers for DR-E1, Q38 and Q41 ([exp-E3], scripts/e3_report_numbers.py)

Source: results/method_own/rows/*.json (complete valid sets, development data). All differences to STAC-Single computed on the same episodes; intervals: task bootstrap (and scene bootstrap where marked). No verdicts here.

## DR-E1 (4): promotion test of the deployable variants

Criterion: the task-level interval of the difference to STAC-Single excludes zero on the seen or unseen four-suite mean of same-task AUROC q = .25, or of the decision value at the 10 % budget at matched loss (variant's realised loss <= reference's + 0.5 point; reference = gate + timer + STAC-Single alarm).

| variant | seen d run25 [task] | unseen d run25 [task] | seen d dec10 [task] (lost / ref lost) | unseen d dec10 [task] (lost / ref lost) | meets |
|---|---|---|---|---|---|
| all_gbt | +0.2 [-3.5, +3.3] | +0.2 [-1.1, +2.1] | +3.0 [+1.7, +4.3] (9.8 / 9.4) | +0.2 [-0.1, +0.7] (17.6 / 17.4) | seen dec10 + |
| all_stack | +0.6 [-2.7, +3.0] | +0.0 [-0.0, +0.0] | +2.3 [+1.6, +3.1] (9.8 / 9.4) | +0.0 [+0.0, +0.0] (17.3 / 17.4) | seen dec10 + |
| disp_cum | -9.9 [-16.4, -3.2] | -9.9 [-16.5, -3.4] | -12.3 [-16.2, -8.9] (9.1 / 9.4) | -13.2 [-16.1, -9.7] (16.4 / 17.4) | seen run25 -, seen dec10 -, unseen run25 -, unseen dec10 - |
| disp_dyn | -0.8 [-2.4, +2.2] | -0.2 [-1.5, +2.4] | +1.6 [+0.6, +2.4] (9.1 / 9.4) | +0.2 [-0.1, +0.6] (17.7 / 17.4) | seen dec10 + |
| ev_plus_stac | -0.7 [-2.9, +1.3] | -1.4 [-4.0, +0.5] | +0.9 [-0.1, +2.3] (9.7 / 9.4) | -1.3 [-3.2, +0.1] (15.2 / 17.4) | no |
| ev_proprio_count | -16.7 [-21.2, -12.3] | -16.7 [-21.0, -12.3] | -11.0 [-17.6, -5.7] (6.7 / 9.4) | -8.9 [-14.8, -2.3] (16.4 / 17.4) | seen run25 -, seen dec10 -, unseen run25 -, unseen dec10 - |
| ev_proprio_hazard | -16.7 [-21.2, -12.3] | -16.7 [-21.0, -12.3] | -11.0 [-17.6, -5.7] (6.7 / 9.4) | -8.9 [-14.8, -2.3] (16.4 / 17.4) | seen run25 -, seen dec10 -, unseen run25 -, unseen dec10 - |
| hs_dyn_gbt | -1.4 [-4.0, +1.7] | +0.8 [-0.4, +2.4] | +2.3 [+1.1, +3.1] (9.3 / 9.4) | -2.3 [-4.7, +0.1] (13.4 / 17.4) | seen dec10 + |
| hs_dyn_lr | +1.0 [-2.5, +4.3] | -0.6 [-4.9, +4.7] | +0.7 [-3.4, +4.4] (9.9 / 9.4, NOT matched) | -3.4 [-7.1, +2.7] (19.3 / 17.4, NOT matched) | no |
| rec_predictor | +0.2 [-0.1, +0.8] | +0.2 [-0.1, +0.7] | +0.8 [+0.2, +1.5] (9.6 / 9.4) | +0.2 [-0.9, +1.1] (18.0 / 17.4, NOT matched) | seen dec10 + |
| stack2_own | -1.5 [-2.8, -0.3] | -0.0 [-0.9, +0.5] | +0.6 [-0.1, +1.0] (9.6 / 9.4) | +0.1 [+0.0, +0.4] (16.6 / 17.4) | seen run25 -, unseen dec10 + |

Variants with an interval excluding zero in the POSITIVE direction: all_gbt (seen dec10 +); all_stack (seen dec10 +); disp_dyn (seen dec10 +); hs_dyn_gbt (seen dec10 +); rec_predictor (seen dec10 +); stack2_own (unseen dec10 +).

## Q38 (numbers per part)

- (a) all_gbt same-task q .25, seen mean: d = +0.2 [-3.5, +3.3] (scene interval [-2.7, +3.1]).
- (b) all_gbt decision value at 10 %, seen mean, vs gate + timer + STAC-Single: fixed budget d = +3.0 [+1.7, +4.3] (realised loss 9.8 vs 9.4); DR-M5 frontier at 10 % d = +3.6 [+0.8, +5.6], mean over 3-12 % d = +3.2 [+1.4, +5.2].
- (c) same-task seen mean d: ev_plus_stac -0.7 [-2.9, +1.3]; rec_predictor +0.2 [-0.1, +0.8].
- (d) hs_dyn_gbt same-task seen mean d = -1.4 [-4.0, +1.7]; decision value at 10 % fixed budget d = +2.3 [+1.1, +3.1] (loss 9.3 vs 9.4); frontier at 10 % d = +2.4 [-0.1, +4.1].
- (e) PRIVILEGED, LIBERO-10, same-task seen d: replicate_twin_m1_stac +8.8 [+3.5, +14.9]; replicate_twin_m2_stac +12.7 [+5.8, +19.6]; replicate_twin_m4_stac +14.8 [+6.3, +23.9]; replicate_twin_m1 +3.4 [-6.7, +14.0]; replicate_twin_m2 +8.9 [-1.4, +19.2]; replicate_twin_m4 +12.8 [+2.2, +24.5].
- (f) matched pairs inside a scene (LIBERO-10, q .25), d to STAC-Single [scene interval]: all_gbt -0.1 [-4.2, +4.1]; all_stack +0.0 [-3.0, +3.1]; disp_cum -7.6 [-14.8, -0.6]; disp_dyn +2.9 [-2.7, +8.0]; ev_plus_stac -2.4 [-5.6, +0.8]; ev_proprio_count -5.8 [-11.1, -0.5]; ev_proprio_hazard -5.8 [-11.1, -0.5]; hs_dyn_gbt -1.0 [-4.3, +2.4]; hs_dyn_lr -1.1 [-6.9, +4.7]; rec_predictor -0.6 [-1.6, +0.4]; stack2_own -0.4 [-2.8, +2.1].
- (g) unseen same-task mean d [task interval]: all_gbt +0.2 [-1.1, +2.1]; all_stack +0.0 [-0.0, +0.0]; disp_cum -9.9 [-16.5, -3.4]; disp_dyn -0.2 [-1.5, +2.4]; ev_plus_stac -1.4 [-4.0, +0.5]; ev_proprio_count -16.7 [-21.0, -12.3]; ev_proprio_hazard -16.7 [-21.0, -12.3]; hs_dyn_gbt +0.8 [-0.4, +2.4]; hs_dyn_lr -0.6 [-4.9, +4.7]; rec_predictor +0.2 [-0.1, +0.7]; stack2_own -0.0 [-0.9, +0.5].

## Q41 (numbers per part)

- (a) stack2_own same-task q .25 seen mean d = -1.5 [-2.8, -0.3].
- (b) all_stack seen mean d = +0.6 [-2.7, +3.0]; all_stack - stack2_own = +2.1 (point difference of the two seen means).
- (c) stack2_own: matched pairs d = -0.4 [-2.8, +2.1]; within-scene part d = -0.4 vs all-pairs d = -0.5 [-1.7, +0.6] and between-scene d = -0.5 (LIBERO-10 replicate set, q .25).
- (c) all_stack: matched pairs d = +0.0 [-3.0, +3.1]; within-scene part d = +0.0 vs all-pairs d = +0.3 [-2.1, +2.6] and between-scene d = +0.3 (LIBERO-10 replicate set, q .25).
- (d) all_stack DR-M5 frontier at 10 %, seen mean, vs gate + timer + STAC-Single: d = +1.9 [+0.2, +4.0]; mean over 3-12 % d = +2.1 [+0.7, +3.3]; fixed budget d = +2.3 [+1.6, +3.1].

## Matched pairs and the within-scene part (LIBERO-10 exact replicates, seen-protocol parts)

| row | matched pairs q .25 [scene] | d [scene] | q .50 | all same-task pairs q .25 | d | between scenes | d | within - between [scene] | pairs (within / all) |
|---|---|---|---|---|---|---|---|---|---|
| all_gbt | 58.3 [52.9, 63.4] | -0.1 [-4.2, +4.1] | 71.1 | 70.9 | +0.7 | 71.2 | +0.7 | -12.9 [-19.6, -6.2] | 830 / 38293 |
| all_stack | 58.4 [53.0, 63.7] | +0.0 [-3.0, +3.1] | 71.3 | 70.5 | +0.3 | 70.8 | +0.3 | -12.3 [-19.2, -5.6] | 830 / 38293 |
| disp_cum | 50.8 [45.5, 55.8] | -7.6 [-14.8, -0.6] | 64.1 | 62.9 | -7.2 | 63.2 | -7.2 | -12.4 [-18.3, -7.0] | 830 / 38293 |
| disp_dyn | 61.3 [56.0, 66.5] | +2.9 [-2.7, +8.0] | 72.2 | 69.2 | -1.0 | 69.3 | -1.1 | -8.0 [-13.9, -2.1] | 830 / 38293 |
| ev_plus_stac | 56.0 [50.7, 61.2] | -2.4 [-5.6, +0.8] | 69.9 | 70.3 | +0.1 | 70.6 | +0.1 | -14.6 [-20.9, -8.4] | 830 / 38293 |
| ev_proprio_count | 52.6 [50.5, 55.0] | -5.8 [-11.1, -0.5] | 58.9 | 56.9 | -13.2 | 57.0 | -13.4 | -4.4 [-7.2, -1.7] | 830 / 38293 |
| ev_proprio_hazard | 52.6 [50.5, 55.0] | -5.8 [-11.1, -0.5] | 58.9 | 56.9 | -13.2 | 57.0 | -13.4 | -4.4 [-7.2, -1.7] | 830 / 38293 |
| hs_dyn_gbt | 57.4 [51.9, 62.6] | -1.0 [-4.3, +2.4] | 69.9 | 70.0 | -0.1 | 70.3 | -0.1 | -12.9 [-19.3, -6.5] | 830 / 38293 |
| hs_dyn_lr | 57.3 [52.9, 61.9] | -1.1 [-6.9, +4.7] | 70.4 | 71.8 | +1.7 | 72.1 | +1.7 | -14.8 [-20.9, -8.9] | 830 / 38293 |
| lookup | 50.0 [50.0, 50.0] | -8.4 [-14.0, -2.7] | 50.0 | 50.0 | -20.2 | 50.0 | -20.4 | +0.0 [+0.0, +0.0] | 830 / 38293 |
| priv_events_upper (privileged) | 57.8 [52.4, 63.2] | -0.6 [-1.8, +0.4] | 72.1 | 69.7 | -0.5 | 69.9 | -0.5 | -12.1 [-18.7, -5.6] | 830 / 38293 |
| rec_predictor | 57.8 [52.2, 63.4] | -0.6 [-1.6, +0.4] | 73.3 | 70.0 | -0.2 | 70.3 | -0.1 | -12.5 [-18.9, -5.9] | 830 / 38293 |
| replicate_twin_m1 (privileged) | not defined | not defined | not defined | 74.3 | +4.1 | 75.0 | +4.6 | not defined | – / 38293 |
| replicate_twin_m1_stac (privileged) | not defined | not defined | not defined | 80.6 | +10.4 | 81.3 | +10.9 | not defined | – / 38293 |
| replicate_twin_m2 (privileged) | not defined | not defined | not defined | 79.2 | +9.1 | 80.3 | +9.9 | not defined | – / 38293 |
| replicate_twin_m2_stac (privileged) | not defined | not defined | not defined | 83.3 | +13.1 | 84.3 | +13.9 | not defined | – / 38293 |
| replicate_twin_m4 (privileged) | not defined | not defined | not defined | 83.2 | +13.0 | 84.8 | +14.4 | not defined | – / 38293 |
| replicate_twin_m4_stac (privileged) | not defined | not defined | not defined | 85.5 | +15.4 | 87.0 | +16.6 | not defined | – / 38293 |
| stac_energy | 59.6 [54.0, 64.9] | +1.2 [-2.9, +5.2] | 75.7 | 69.9 | -0.2 | 70.2 | -0.3 | -10.5 [-16.9, -4.4] | 830 / 38293 |
| stac_single | 58.4 [52.7, 64.0] | +0.0 [+0.0, +0.0] | 72.6 | 70.2 | +0.0 | 70.4 | +0.0 | -12.0 [-18.5, -5.6] | 830 / 38293 |
| stack2_own | 58.1 [52.4, 63.5] | -0.4 [-2.8, +2.1] | 71.0 | 69.7 | -0.5 | 70.0 | -0.5 | -11.9 [-18.5, -5.5] | 830 / 38293 |

## CPU seconds per row

| row | status | CPU s | wall s |
|---|---|---|---|
| all_gbt | ok | 304.4 | 305.2 |
| all_stack | ok | 868.1 | 869.7 |
| disp_cum | ok | 9.7 | 9.7 |
| disp_dyn | ok | 101.7 | 101.7 |
| ev_plus_stac | ok | 39.8 | 39.9 |
| ev_proprio_count | ok | 9.3 | 9.3 |
| ev_proprio_hazard | ok | 9.8 | 9.8 |
| gate_timer | ok | 7.5 | 7.5 |
| hs_dyn_gbt | ok | 186.8 | 186.8 |
| hs_dyn_lr | ok | 20.0 | 25.3 |
| lookup | ok | 9.2 | 9.2 |
| priv_events_upper | ok | 36.9 | 38.6 |
| rec_predictor | ok | 9.8 | 9.8 |
| replicate_twin_m1 | ok | 4.0 | 4.0 |
| replicate_twin_m1_stac | ok | 2.5 | 2.5 |
| replicate_twin_m2 | ok | 2.5 | 2.5 |
| replicate_twin_m2_stac | ok | 2.8 | 2.8 |
| replicate_twin_m4 | ok | 2.4 | 2.4 |
| replicate_twin_m4_stac | ok | 2.5 | 2.5 |
| stac_energy | ok | 9.5 | 9.5 |
| stac_single | ok | 9.4 | 9.4 |
| stack2_own | ok | 240.3 | 240.3 |
