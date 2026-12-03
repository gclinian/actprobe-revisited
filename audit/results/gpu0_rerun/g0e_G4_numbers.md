# G4: numbers for the π0.5 campaign-6 prediction (valid set campaign6_valid)

[exp-G0E], 2026-11-21 05:50. Numbers only; values, registered ranges and inside / outside, no verdict. Registered text
(predictions.tsv, row G4): "Valid set (430 GPU-1 originals + re-runs of the 1,070 GPU-0 keys): outcomes of 5-15 % of
the GPU-0 keys differ from the original; failure rate 7.5-11.5 % (8.7 % before); within-scene correlation 0.14-0.30
(0.210 before); scene-difficulty correlation with SmolVLA below 0.15 (0.04 before); verdicts of Q24 unchanged ((a) holds,
(b) fails, (c) holds, (d) fails). Refuted if any value is outside its range or a verdict changes."

Sources: stage S-E (`bash scripts/g0b_rebuild.sh S-E`, real, 2026-11-21 05:42-05:46, checkpoint 8f2b362, E01 / E02 rc 0)
-> `results/rep_pi05_s012/` (three-seed build on campaign6_valid; `results/rep_pi05` is the same build, step E02);
before = `results_before_gpu0_rerun/rep_pi05_s012/` (build of 2026-11-19 15:24, campaign 6 as recorded). Outcome
comparison: `results/gpu0_rerun/pi05_campaign6_effect_pairs.csv` (scripts/rr_pi05_effect.py, 03:18), recomputed by me
from the episode records (same result). Wilson 95 % intervals; correlation intervals = bootstrap over scenes within task
([init]) and over tasks ([task]), 2,000 draws, as in the pipeline.

## 1. Share of GPU-0 keys whose outcome differs from the original

76 of 1,069 = 7.1 % [Wilson 5.7, 8.8]. Original success -> re-run failure 43 (of 986 original successes, 4.4 %);
original failure -> re-run success 33 (of 83 original failures, 39.8 %); unchanged 943 successes, 50 failures.
Registered range 5-15 %: inside.

Why 1,069 and not 1,070: 1,070 keys of campaign 6 have a GPU-0 record, but one of them,
`nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init27`, has no GPU-0 episode at all: its only GPU-0
record (launch 20261119-061520) is a crash (CUDA error, `crash_kind` exception, `success` None), so there is no original
outcome to compare. That key's valid episode is the GPU-1 crash re-run (campaign6_rerun_b1). This is also why campaign 6
"as recorded" has 1,499 finished episodes (131 / 1,499 = 8.7 %). No GPU-0 key has a GPU-1 record inside campaign 6 itself.

## 2. Failure rate of the valid set

141 / 1,500 = 9.4 % [Wilson 8.0, 11.0] (all 1,500 records GPU 1, no error; 430 GPU-1 originals + 1,070 re-runs).
Before: 131 / 1,500 = 8.7 % (the pipeline's count over 1,500 cells; 131 / 1,499 finished episodes in the effect report).
Registered range 7.5-11.5 %: inside.

## 3. Within-scene outcome correlation of the valid set

Pooled pairwise ICC 0.245 [init 0.136, 0.339] [task 0.092, 0.368] (500 scenes, 1,500 episodes; ANOVA ICC 0.252
[init 0.143, 0.347]). Before 0.210 [init 0.115, 0.294] [task 0.110, 0.274].
Registered range 0.14-0.30: inside (point estimate).

## 4. Scene-difficulty correlation with SmolVLA (500 cells; SmolVLA side = results/rep rebuilt from the valid SmolVLA sets)

The SmolVLA side is `results/rep` (rebuilt in S-B / S-C2 from campaign1_valid LIBERO-10 seeds 0-1 and campaign2_valid,
3,000 episodes, 5-6 exact replicates per cell; REBUILT_FROM_VALID.txt present); the S-E overlay links only rebuilt
result directories, so no GPU-0-derived SmolVLA file could be read.

| statistic | before | after | registered: below 0.15 |
|---|---|---|---|
| task-centred Pearson of the scene failure fractions | 0.054 [-0.039, 0.151] | 0.033 [-0.063, 0.127] | inside |
| Spearman, Fisher-averaged within task (the Q24 (d) statistic) | 0.039 [-0.042, 0.130] | 0.043 [-0.045, 0.162] | inside |

(Other forms in the same table, after: raw pooled Pearson -0.004 [-0.075, 0.099]; 'hard' cells both 19, SmolVLA only 154,
π0.5 only 17, neither 310; Mantel-Haenszel odds ratio 1.23 [0.52, 3.45]; before 18 / 154 / 18 / 310, 1.30 [0.54, 3.41].)
The upper end of the Spearman interval after (0.162) lies above 0.15.

## 5. Inputs of the four parts of Q24 (old value, new value, threshold)

| part | quantity | threshold | old (snapshot) | new (valid set) | new inside? |
|---|---|---|---|---|---|
| (a) | failure rate | 4-12 % | 8.7 % (131 / 1,500) | 9.4 % (141 / 1,500) [8.0, 11.0] | inside (old: inside) |
| (b) | within-scene correlation (pooled pairwise ICC) | >= 0.25 | 0.210 [0.115, 0.294] | 0.245 [0.136, 0.339] | outside (old: outside) |
| (c) | share of failures in scenes where another of the three rollouts fails too (k >= 2) | >= 1/3 | 61.1 % (80 / 131) | 60.3 % (85 / 141) | inside (old: inside) |
| (d) | scene failure fractions vs SmolVLA, Spearman within task | >= 0.15 | 0.039 [-0.042, 0.130] | 0.043 [-0.045, 0.162] | outside (old: outside) |

(c) from `campaign_F_k_vs_binomial.csv` (scenes by failures among 3 rollouts): after k = 1: 56 scenes, k = 2: 23,
k = 3: 13 (408 with none); before 51 / 28 / 8 (413 with none). Inside / outside of each part is the same old and new.
(b) after: the interval [0.136, 0.339] contains 0.25 ([task 0.092, 0.368]); the point estimate (0.2445) is 0.0055 below it.

## 6. What else changed in the π0.5 tables (for reference; full list in headline_S-E.md)

Replicate reference m = 1: 60.5 -> 62.2 AUROC %; STAC-Single same-task q = 0.25: 61.8 -> 59.9; matched pairs STAC-Single
q = 0.25: 58.2 -> 55.7 (158 pairs both), q = 0.50: 75.6 [66.4, 85.2] -> 62.2 [51.9, 72.1] (123 -> 127 pairs); task prior
pooled 78.9 -> 80.3; success rate (B9) 91.3 -> 90.6 %. π0 rows (P3 π0 row, P4): NOT YET RE-RUN.
