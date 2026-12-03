# G5 / Q15 / Q22: numbers for the π0-checkpoint predictions (COMPLETE)

[exp-G0F] 2026-11-21 14:07, `scripts/g0f_G5_numbers.py`. Values, registered ranges, inside / outside only. after = `<AUDIT_ROOT>/results`, before = `<AUDIT_ROOT>/results_before_gpu0_rerun`, valid set = `<AUDIT_ROOT>/data/pi0_nominal/campaign3b_valid` (COMPLETE), LeRobot after = `<AUDIT_ROOT>/results/gpu0_rerun/pi0_official_gpu1`.

Registered texts (predictions.tsv): **G5** "Valid set of campaign 3b: failure rate 55-61 % (57.6 % before); within-scene correlation 0.07-0.19 (0.124 before); LeRobot's own evaluation on GPU 1 gives 30-52 successes of 100 in both settings (36 and 45 before). Refuted if outside." **Q15** "Within-scene outcome correlation at least 0.25; scene difficulty of the two policies correlates above 0.15 inside tasks" (Spearman, rounds/04 §4). **Q22** "LeRobot's official path gives the checkpoint less than 65 % on LIBERO-10; no single factor changes my harness's rate by more than 10 points".

| row | quantity | registered range / threshold | before | after | after inside? (before) |
|---|---|---|---|---|---|
| G5 | failure rate of the valid set, % | 55-61 | 57.6 (864 / 1500) | 57.9 (868 / 1500) [Wilson 55.4, 60.3] | inside (inside) |
| G5 | within-scene correlation (pooled pairwise ICC) [init] [task] | 0.07-0.19 | 0.124 [0.064, 0.176] [task 0.080, 0.172] | 0.110 [0.047, 0.162] [task 0.080, 0.152] | inside (inside) |
| Q15 (a) | within-scene correlation (same row) | >= 0.25 | 0.124 | 0.110 | outside (outside) |
| G5 (cross-check) | failure rate counted from campaign3b_valid/episodes.jsonl | 55-61 | 57.6 (864 / 1500) | 57.9 (868 / 1500) | inside |
| G5 | LeRobot's own evaluation, 50 executed actions (l10_nas50), successes of 100 | 30-52 | 36 / 100 | 36 / 100 [Wilson 27.3, 45.8] | inside (inside) |
| Q22 (a) | same, success rate % | < 65 | 36.0 | 36.0 | inside (inside) |
| G5 | LeRobot's own evaluation, 10 executed actions (l10_nas10), successes of 100 | 30-52 | 45 / 100 | 44 / 100 [Wilson 34.7, 53.8] | inside (inside) |
| Q22 (a) | same, success rate % | < 65 | 45.0 | 44.0 | inside (inside) |
| Q15 (b) | SmolVLA x π0 scene failure fractions, Spearman (Fisher, within task) | > 0.15 | 0.208 [0.127, 0.287] | 0.187 [0.110, 0.266] (500 cells) | inside (inside) |
| Q15 (b), other form | task-centred Pearson | (> 0.15) | 0.172 | 0.141 | outside (inside) |
| Q22 (b) | ten executed actions (replan 10): success rate minus harness baseline, points [Newcombe] | abs <= 10 | +11.0 [-0.2, +22.0] (51 / 100 vs 120/300) | +11.0 [-0.2, +22.0] (51 / 100 vs 120/300) | outside (outside) |
| Q22 (b) | fifty executed actions (replan 50): success rate minus harness baseline, points [Newcombe] | abs <= 10 | +1.0 [-9.7, +12.2] (41 / 100 vs 120/300) | -2.0 [-12.5, +9.2] (38 / 100 vs 120/300) | inside (inside) |
| Q22 (b) | float32 inference (51 cells): success rate minus harness baseline, points [Newcombe] | abs <= 10 | -11.8 [-26.0, +4.0] (19 / 51 vs 75/153) | -11.8 [-26.0, +4.0] (19 / 51 vs 75/153) | outside (outside) |
| Q22 (ref.) | harness baseline, 100 cells x 3 seeds (campaign 3b inits 0-9) | - | 120 / 300 | 120 / 300 | - |

## G3's condition (Q15 is among Q4-Q21): inside / outside of each Q15 part before and after

- Q15 (a): before outside, after outside: same.
- Q15 (b): before inside, after inside: same.

Inside / outside is mechanical on the printed point estimate (ICC rounded to 3 decimals for G5's range); intervals are shown, not used. Q22 (b) 'more than 10 points' is read as |difference| > 10 = outside.

