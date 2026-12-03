# Rehearsal in an imperfect twin (Q45; [exp-E3], scripts/e3_twin_displaced.py) — ALL ROWS PRIVILEGED

Commit 6930c17, 2026-11-20 11:52. Every row needs a simulator copy of the scene (DR-E1 (5): upper bound, not a method). Campaign-4 GPU-1 records used per level (mm): {10.0: 248, 1.0: 500, 3.0: 500}; campaign-8 seeds: {2: 367} (no seed-3 episode yet, so the 3 mm block has m = 2, not 3). Development scenes of the DR-E1 protocol, LIBERO-10, original-scene episodes = exact-replicate set E with noise seeds 1-5 (block B: without seed 2). Same-task still-running AUROC q = .25, pairs inside one part; d = difference to STAC-Single on the same episodes; [scene] / [task] = bootstrap intervals.

| block | row | episodes (failures) | scenes / tasks | twin failure rate | STAC-Single | alone | d alone [scene] [task] | + STAC | d + STAC [scene] [task] | pairs |
|---|---|---|---|---|---|---|---|---|---|---|
| A | twin_exact_same_set | 1440 (566) | 320 / 8 | 34.9 % | 70.5 | 73.1 | +2.6 [-3.0, +8.2] [-7.4, +12.8] | 80.3 | +9.8 [+5.8, +14.0] [+4.1, +16.3] | 25956 |
| A | twin_disp_1mm | 1440 (566) | 320 / 8 | 33.2 % | 70.5 | 69.1 | -1.4 [-6.8, +4.1] [-13.6, +11.4] | 77.4 | +6.9 [+3.2, +10.9] [+0.6, +13.5] | 25956 |
| A | twin_disp_3mm | 1440 (566) | 320 / 8 | 33.8 % | 70.5 | 61.1 | -9.4 [-16.0, -2.9] [-21.3, +3.3] | 74.5 | +4.0 [-0.0, +8.0] [+1.1, +7.3] | 25956 |
| B | twin_disp_3mm_m2 | 796 (316) | 227 / 8 | 35.0 % | 68.8 | 65.5 | -3.3 [-12.0, +5.3] [-16.4, +8.7] | 76.1 | +7.3 [+0.7, +13.9] [+0.6, +13.2] | 7768 |
| B | twin_disp_3mm_m1_same_set | 796 (316) | 227 / 8 | 35.3 % | 68.8 | 62.0 | -6.8 [-15.5, +2.1] [-20.3, +7.1] | 74.0 | +5.2 [-0.3, +11.0] [+1.8, +9.6] | 7768 |
| B | twin_exact_m1_same_set | 796 (316) | 227 / 8 | 35.4 % | 68.8 | 72.5 | +3.7 [-3.5, +11.4] [-10.4, +17.7] | 80.1 | +11.3 [+5.9, +17.1] [+3.1, +20.4] | 7768 |
| C | twin_disp_10mm_gpu1_subset | 763 (300) | 170 / 8 | 43.6 % | 67.4 | 58.7 | -8.7 [-17.8, +0.3] [-25.4, +7.3] | 70.5 | +3.1 [-2.7, +8.6] [-4.2, +8.9] | 7889 |
| C | twin_disp_3mm_same_subset | 763 (300) | 170 / 8 | 32.1 % | 67.4 | 56.4 | -11.0 [-21.9, -0.2] [-23.1, +0.3] | 69.4 | +2.0 [-5.4, +9.3] [+0.4, +3.3] | 7889 |
| C | twin_exact_same_subset | 763 (300) | 170 / 8 | 35.8 % | 67.4 | 75.6 | +8.2 [+0.6, +15.9] [-1.9, +19.0] | 80.1 | +12.7 [+7.5, +19.0] [+5.9, +20.3] | 7889 |

Blocks: A = scenes with the exact twin (campaign 1 seed 0), the 1 mm and the 3 mm rollout (all three rows on the same episodes); B = scenes that also have the campaign-8 3 mm rollout (seed 2), m = 2 = failure fraction of the two displaced rollouts; C = the 10 mm level's GPU-1 records only (a SUBSET of scenes), with 3 mm and exact on the same subset.

## Decision value: start gate 'do not attempt if the rehearsal failed' + gate + timer + STAC-Single alarm vs the monitor alone (gate + timer + STAC-Single alarm); DR-M5 frontier, rehearsal free

| row | refused successes | refused failures | monitor alone, mean saved 3-12 % | fixed gate: d 3-12 % [task] | d at 5 % | d at 10 % | optional gate: d 3-12 % [task] | d at 10 % |
|---|---|---|---|---|---|---|---|---|
| twin_exact_same_set | 13.7 % | 67.7 % | 36.3 | -1.1 [-41.0, +14.7] | -10.5 | +1.0 | +0.0 [-0.3, +9.8] | +0.0 |
| twin_disp_1mm | 15.0 % | 61.3 % | 36.3 | -8.8 [-41.2, +9.9] | -12.6 | -13.3 | +0.0 [-0.0, +4.9] | +0.0 |
| twin_disp_3mm | 20.1 % | 54.8 % | 36.3 | -36.3 [-43.9, -0.5] | -33.9 | -46.0 | +0.0 [-0.3, +0.8] | +0.0 |
| twin_disp_3mm_m2 (both failed) | 11.5 % | 41.1 % | 29.0 | +3.1 [-32.3, +10.7] | -4.4 | +13.7 | +0.0 [-0.8, +6.3] | +0.0 |
| twin_disp_3mm_m1_same_set | 20.2 % | 58.2 % | 29.0 | -29.0 [-40.8, +2.3] | -26.4 | -28.6 | +0.0 [+0.0, +0.5] | +0.0 |
| twin_exact_m1_same_set | 13.3 % | 69.0 % | 29.0 | +1.5 [-31.5, +16.2] | -4.0 | +9.8 | +0.0 [-1.9, +9.8] | +0.0 |

The start gate alone stops 13-20 % of the successes (m = 1), more than every budget of the 3-12 % range: below its own loss the fixed-gate rule has no feasible operating point (frontier point at 0), and the optional gate is never chosen there (its d is the monitor's own frontier, 0). Soft use instead: the twin fraction added to the alarm score (the '+ STAC' score above) as the monitor of gate + timer + alarm, frontier against gate + timer + STAC-Single alarm:

| row | d 3-12 % [task] | d at 5 % | d at 10 % [task] |
|---|---|---|---|
| twin_exact_same_set | +5.3 [-2.9, +9.0] | +5.0 | +3.0 [-4.2, +12.4] |
| twin_disp_1mm | +0.9 [-4.4, +4.6] | -7.4 | -1.9 [-6.3, +7.8] |
| twin_disp_3mm | +3.9 [-3.4, +7.6] | +2.8 | -0.0 [-4.4, +10.0] |
| twin_disp_3mm_m2 | +7.2 [-7.7, +11.4] | +12.8 | +4.0 [-10.3, +17.6] |
| twin_disp_3mm_m1_same_set | +7.6 [-5.0, +12.5] | +14.2 | +4.3 [-9.6, +18.2] |
| twin_exact_m1_same_set | +3.2 [-8.5, +8.3] | +1.0 | +7.5 [-13.0, +15.5] |

(26.3 s)
