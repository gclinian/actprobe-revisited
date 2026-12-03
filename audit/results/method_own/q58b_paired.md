# Q58b: paired frontier bootstrap of Q58's protocols C and T (no new fit)

[exp-P2F], 2026-11-21 14:14, HEAD 0332848. Prediction Q58b (`predictions.tsv`, 13abd13). Scores: `results/method_own/q58/scores` (Q58 run c29f1a9). Procedure: `e3_eval.frontier_cell` as in `scripts/q58_eval.py` (DR-M5, task draws, parameters re-chosen in every draw, 2,000 draws); four-suite mean = mean of the suites' curves per draw. Script `scripts/q58b_paired.py`.

**Random streams.** Task weights per scene identical between protocols (per suite): {'C_T': {'libero_10': True, 'libero_spatial': True, 'libero_goal': True, 'libero_object': True}, 'R_C': {'libero_10': True, 'libero_spatial': True, 'libero_goal': True, 'libero_object': True}, 'R_T': {'libero_10': True, 'libero_spatial': True, 'libero_goal': True, 'libero_object': True}}. The registered procedure therefore draws C and T with the same stream (the scenes of the columns are all scenes of the suite in every protocol, and the seed depends on the suite only); the paired version uses these draws as they are.

**Marginal reproduction.** 2490 numbers (levels, differences and their scene / task intervals of R, C, T) against `results/method_own/q58/RESULT_q58.json`: max |diff| 7.11e-15.

## Paired quantities, 3-12 % mean (point [paired 95 % task-level interval])

| quantity | four-suite mean | LIBERO-10 | spatial | goal | object |
|---|---|---|---|---|---|
| (a) D = (all_gbt − ActProbe | T) − (… | C) | -6.7 [-11.8, +0.0] | +0.6 [-7.9, +9.9] | -5.1 [-19.7, +7.9] | -23.0 [-37.6, -1.6] | +0.5 [-7.0, +4.3] |
| (b) ActProbe level T − C | +4.3 [-2.0, +9.3] | +2.8 [-9.1, +6.5] | +2.7 [-12.9, +18.1] | +13.8 [+1.7, +31.6] | -2.1 [-6.2, +1.9] |
| (c) all_gbt level T − C | -2.4 [-6.4, +1.4] | +3.4 [-8.6, +8.6] | -2.3 [-9.3, +5.8] | -9.2 [-15.0, +4.8] | -1.6 [-8.1, +1.7] |
| (d) STAC-Single level T − C | +2.1 [-4.6, +3.9] | +9.6 [-7.4, +11.1] | -0.9 [-19.0, +8.7] | -0.2 [-6.1, +5.2] | -0.1 [-3.0, +2.2] |
| gate + timer level T − C (information) | -1.7 [-7.6, +0.5] | +0.0 [-6.9, +4.0] | +1.0 [-15.7, +1.6] | -7.2 [-21.8, +0.3] | -0.4 [-1.4, +0.5] |
| (STAC − ActProbe | T) − (… | C) (information) | -2.2 [-9.1, +1.4] | +6.8 [-7.0, +11.6] | -3.6 [-17.3, +6.4] | -14.0 [-31.9, -1.1] | +2.0 [-2.1, +5.0] |
| (all_gbt − ActProbe | T) − (… | R) (information) | -6.8 [-12.7, +1.6] | -1.9 [-15.8, +6.7] | -11.5 [-19.9, +5.8] | -9.1 [-24.2, +13.1] | -4.5 [-17.7, +2.5] |
| (all_gbt − ActProbe | C) − (… | R) (information) | -0.0 [-6.8, +9.3] | -2.5 [-11.3, +2.3] | -6.5 [-13.7, +12.7] | +13.9 [-5.7, +42.8] | -5.0 [-19.9, +3.5] |
| ActProbe level T − R (information) | +4.5 [-2.2, +8.2] | +2.6 [-11.3, +10.9] | +7.9 [-10.3, +14.2] | +5.4 [-3.1, +13.4] | +2.1 [-3.0, +14.8] |
| ActProbe level C − R (information) | +0.2 [-7.0, +5.8] | -0.2 [-3.8, +8.3] | +5.2 [-14.1, +12.7] | -8.4 [-29.2, +4.3] | +4.2 [-2.5, +19.1] |

## The same at 5 % (information)

| quantity | four-suite mean | LIBERO-10 | spatial | goal | object |
|---|---|---|---|---|---|
| (a) D = (all_gbt − ActProbe | T) − (… | C) | -7.6 [-14.9, +0.8] | +7.0 [-7.7, +15.6] | -10.3 [-26.9, +6.7] | -24.1 [-41.5, +0.9] | -3.1 [-15.3, +8.9] |
| (b) ActProbe level T − C | +3.8 [-3.0, +10.5] | -3.4 [-14.4, +6.7] | +2.6 [-13.6, +19.4] | +13.6 [+1.4, +36.4] | +2.4 [-9.3, +5.0] |
| (c) all_gbt level T − C | -3.8 [-9.0, +2.3] | +3.6 [-7.6, +8.0] | -7.7 [-15.1, +6.9] | -10.5 [-18.4, +10.1] | -0.7 [-14.8, +4.8] |
| (d) STAC-Single level T − C | -1.1 [-6.2, +4.5] | +6.5 [-10.2, +11.9] | -5.0 [-22.7, +9.2] | -4.9 [-9.5, +10.5] | -1.1 [-4.2, +3.3] |

## The same at 10 % (information)

| quantity | four-suite mean | LIBERO-10 | spatial | goal | object |
|---|---|---|---|---|---|
| (a) D = (all_gbt − ActProbe | T) − (… | C) | -9.3 [-11.1, +1.5] | -19.1 [-15.2, +12.2] | -0.2 [-15.2, +11.3] | -19.6 [-34.4, +1.3] | +1.9 [-3.4, +6.1] |
| (b) ActProbe level T − C | +6.4 [-2.7, +9.2] | +13.8 [-7.9, +14.2] | +2.3 [-14.2, +16.7] | +11.3 [-2.1, +29.6] | -1.8 [-8.3, +1.9] |
| (c) all_gbt level T − C | -2.8 [-6.6, +2.6] | -5.3 [-11.7, +12.3] | +2.1 [-6.8, +6.5] | -8.3 [-18.6, +4.1] | +0.1 [-4.9, +2.6] |
| (d) STAC-Single level T − C | +3.9 [-5.1, +5.5] | +13.1 [-9.3, +14.9] | +2.2 [-21.2, +11.0] | +0.7 [-10.6, +7.4] | -0.3 [-2.7, +3.6] |

## Q58b as numbers (four-suite mean, 3-12 %; inside / outside computed mechanically)

| part | quantity | value [paired interval] | registered range | inside |
|---|---|---|---|---|
| (a) | D = (all_gbt - ActProbe | T) - (same | C), four-suite mean, 3-12 % | -6.7 [-11.8, +0.0] | point in [-9, -4] and interval excludes 0 | OUTSIDE |
| (b) | ActProbe level T - C | +4.3 [-2.0, +9.3] | positive, interval excludes 0 | OUTSIDE |
| (c) | all_gbt level T - C (identical scores) | -2.4 [-6.4, +1.4] | point in [-5, 0] and interval includes 0 | inside |
| (d) | STAC-Single level T - C (identical scores) | +2.1 [-4.6, +3.9] | interval includes 0 | inside |

Per-draw arrays (levels at 3-12 % / 5 % / 10 % per row, suite and protocol; draw 0 = point): `results/method_own/q58/paired/per_draw_{R,C,T}.npz`.
