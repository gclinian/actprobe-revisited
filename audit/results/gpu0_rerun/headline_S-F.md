# Stage S-F: headline numbers (π0 checkpoint from campaign3b_valid; cross-policy parts re-run)

before = `<AUDIT_ROOT>/results_before_gpu0_rerun`, after = `<AUDIT_ROOT>/results` (2026-11-21 14:07, `scripts/g0f_headline_SF.py`). Before = the snapshot (campaign 3b as recorded: 1,073 + 1 of 1,500 keys on GPU 0; diagnosis batches and LeRobot's evaluation all on GPU 0); after = campaign3b_valid (1500 episodes, all GPU 1; COMPLETE), diagnosis / validation sets = their *_gpu1 re-runs, LeRobot = results/gpu0_rerun/pi0_official_gpu1. [init] = bootstrap over scenes within task, [task] = over tasks. 'changed' = differs at the printed precision.

**Counts:** section 1 (draft components in rep_pi0, pi0_diag, rep_pi05_s012, rep_pi05, rep_decomp, replan, sensor, perturb_rep): 34 compared, 24 changed; section 2: 28 rows, 23 changed; P3 π0 rows: 15, 15 changed; 32 interval flips across zero on difference rows (+ 11 in summary.md), 476 on other interval statements, 3 sign reversals of a difference.

## 1. Headline components of the drafts (spec locators)

'changed' = snapshot -> after; 'changed by S-F' = results just before S-F (--pre) -> after: the non-π0 components (SmolVLA, π0.5) were rebuilt in earlier stages and should not change in S-F.

| id | component | draft | before | after | changed | changed by S-F | file |
|---|---|---|---|---|---|---|---|
| A10 | STAC same-task AUROC, all same-task pairs, q=.25 | 71.1 | 71.1 | 70.9 | **yes** | no | `rep_decomp/decomp_smolvla.csv` |
| A10 | STAC, inside one scene (matched pairs), q=.25 | 60.5 | 60.5 | 60.7 | **yes** | no | `rep_decomp/decomp_smolvla.csv` |
| A10 | STAC, all pairs, q=.50 | 84.6 | 84.6 | 84.3 | **yes** | no | `rep_decomp/decomp_smolvla.csv` |
| A10 | STAC, inside one scene, q=.50 | 74.7 | 74.7 | 75.5 | **yes** | no | `rep_decomp/decomp_smolvla.csv` |
| A10 | share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.25: min | 38 (of 38–65 % / 17–29 %) | 38 | 46 | **yes** | no | `rep_decomp/decomp_smolvla.csv` |
| A10 | share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.25: max | 65 (of 38–65 % / 17–29 %) | 65 | 59 | **yes** | no | `rep_decomp/decomp_smolvla.csv` |
| A10 | share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.5: min | 17 (of 38–65 % / 17–29 %) | 17 | 19 | **yes** | no | `rep_decomp/decomp_smolvla.csv` |
| A10 | share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.5: max | 29 (of 38–65 % / 17–29 %) | 29 | 26 | **yes** | no | `rep_decomp/decomp_smolvla.csv` |
| B1 | STAC (e) failures of always-fail scenes vs successes of other scenes, q=.25 | 80 | 80 | 80 | no | no | `rep_decomp/decomp_smolvla.csv` |
| B1 | STAC (d) failures of mixed scenes vs successes of other scenes, q=.25 | 65 | 65 | 65 | no | no | `rep_decomp/decomp_smolvla.csv` |
| B1 | STAC (g) successes of risky vs safe scenes, q=.25 (lower end) | 58 | 58 | 58 | no | no | `rep_decomp/decomp_smolvla.csv` |
| B1 | STAC (g) same, q=.50 (upper end) | 68 | 68 | 68 | no | no | `rep_decomp/decomp_smolvla.csv` |
| B1 | (as A10) STAC same-task AUROC, all same-task pairs, q=.25 | 71.1 | 71.1 | 70.9 | **yes** | no | `rep_decomp/decomp_smolvla.csv` |
| B1 | (as A10) STAC, inside one scene (matched pairs), q=.25 | 60.5 | 60.5 | 60.7 | **yes** | no | `rep_decomp/decomp_smolvla.csv` |
| B1 | (as A10) STAC, all pairs, q=.50 | 84.6 | 84.6 | 84.3 | **yes** | no | `rep_decomp/decomp_smolvla.csv` |
| B1 | (as A10) STAC, inside one scene, q=.50 | 74.7 | 74.7 | 75.5 | **yes** | no | `rep_decomp/decomp_smolvla.csv` |
| B1 | (as A10) share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.25: min | 38 (of 38–65 % / 17–29 %) | 38 | 46 | **yes** | no | `rep_decomp/decomp_smolvla.csv` |
| B1 | (as A10) share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.25: max | 65 (of 38–65 % / 17–29 %) | 65 | 59 | **yes** | no | `rep_decomp/decomp_smolvla.csv` |
| B1 | (as A10) share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.5: min | 17 (of 38–65 % / 17–29 %) | 17 | 19 | **yes** | no | `rep_decomp/decomp_smolvla.csv` |
| B1 | (as A10) share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.5: max | 29 (of 38–65 % / 17–29 %) | 29 | 26 | **yes** | no | `rep_decomp/decomp_smolvla.csv` |
| B5 | same-noise outcome flips with image noise | 17 % | 17 | 17 | no | no | `sensor/N2_same_noise.csv` |
| B5 | new noise seed flips (sensor experiment's scenes/seeds) | 18.4 (of 18.4–18.5 %) | 18.4 | 18.5 | **yes** | no | `sensor/N2_same_noise.csv` |
| B6 | image noise: failure-rate difference (noisy - clean, matched cells/seeds), points | -0.2 | -0.2 | -0.1 | **yes** | no | `sensor/N1_failure_rate.csv` |
| B6 | image noise: within-scene correlation among noisy rollouts | 0.45 | 0.45 | 0.45 | no | no | `sensor/N3_icc.csv` |
| B7 | within-scene correlation, pi0.5 | 0.21 | 0.21 | 0.24 | **yes** | no | `rep_pi05/campaign_A1_icc.csv` |
| B7 | within-scene correlation, pi0 checkpoint | 0.12 | 0.12 | 0.11 | **yes** | ? | `rep_pi0/campaign_A1_icc.csv` |
| B7 | SmolVLA x pi0.5 scene difficulty (Spearman of scene failure fractions within task) | 0.04 | 0.04 | 0.04 | no | no | `rep_pi05/campaign_P2_correlation.csv` |
| B8 | re-plan every 5 steps: failure-rate difference vs 10-step (matched), points | +1.6 | 1.6 | 1.7 | **yes** | no | `replan/S1_failure_rate.csv` |
| B8 | re-plan every 5 steps: within-scene correlation | 0.47 | 0.47 | 0.47 | no | no | `replan/S2_icc.csv` |
| B9 | pi0.5 success rate, campaign 6 | 91.3 % | 91.3 | 90.6 | **yes** | no | `rep_pi05/episodes.csv` |
| B9 | pi0 checkpoint success rate, campaign 3b | 42 % | 42 | 42 | no | ? | `rep_pi0/episodes.csv` |
| B9 | LeRobot's own evaluation, 50 executed actions per chunk: successes of 100 | 36 / 100 | 36 | 36 | no | ? | `pi0_diag/part2_official.csv` |
| B9 | same, 10 executed actions | 45 / 100 | 45 | 44 | **yes** | ? | `pi0_diag/part2_official.csv` |
| B12 | displaced-scene replicates (Q27): campaign-8 episodes used | pending (campaign 8 running) | 0 | 1000 | **yes** | no | `perturb_rep/D0_status.csv` |

## 2. Rows with intervals

| quantity | before | after | changed | claim-level change | file |
|---|---|---|---|---|---|
| π0: within-scene correlation (pooled pairwise ICC) | 0.124 [init 0.064, 0.176] [task 0.080, 0.172] | 0.110 [init 0.047, 0.162] [task 0.080, 0.152] | **yes** |  | `rep_pi0/campaign_A1_icc.csv` |
| π0: within-scene correlation (ANOVA ICC) | 0.132 [init 0.071, 0.183] [task 0.084, 0.176] | 0.118 [init 0.054, 0.169] [task 0.084, 0.156] | **yes** |  | `rep_pi0/campaign_A1_icc.csv` |
| π0: replicate reference m = 1, AUROC % | 56.2 [init 53.2, 58.8] [task 53.0, 59.9] (n_pairs 44538) | 55.5 [init 52.3, 58.1] [task 53.8, 58.9] (n_pairs 44182) | **yes** |  | `rep_pi0/campaign_A2_reference_auroc.csv` |
| π0: replicate reference m = 2, AUROC % | 59.4 [init 54.7, 62.9] [task 55.1, 64.4] (n_pairs 44538) | 58.4 [init 53.5, 61.9] [task 55.4, 62.9] (n_pairs 44182) | **yes** |  | `rep_pi0/campaign_A2_reference_auroc.csv` |
| π0: matched pairs STAC-Single q = 0.25, share % | 60.0 [init 55.0, 64.7] [task 53.4, 67.0] (n_pairs 520) | 59.5 [init 54.4, 64.2] [task 51.7, 67.2] (n_pairs 524) | **yes** |  | `rep_pi0/campaign_A4_matched_pairs.csv` |
| π0: matched pairs STAC-Single q = 0.50, share % | 68.2 [init 62.8, 73.6] [task 57.1, 76.5] (n_pairs 346) | 70.7 [init 65.0, 76.2] [task 61.4, 77.9] (n_pairs 351) | **yes** |  | `rep_pi0/campaign_A4_matched_pairs.csv` |
| SmolVLA x π0 scene failure fractions, task-centred Pearson | 0.172 | 0.141 | **yes** |  | `rep_pi0/campaign_P2_correlation.csv` |
| SmolVLA x π0 scene failure fractions, Spearman (Fisher, within task) | 0.208 [ci 0.127, 0.287] | 0.187 [ci 0.110, 0.266] | **yes** |  | `rep_pi0/campaign_P2_correlation.csv` |
| SmolVLA x π0 scene failure fractions, Mantel-Haenszel odds ratio of 'hard' cells | 2.14 | 1.73 | **yes** |  | `rep_pi0/campaign_P2_correlation.csv` |
| rep_pi05_s012: π0 x π0.5 scene failure fractions, task-centred Pearson | 0.064 [ci -0.021, 0.141] | 0.112 [ci 0.023, 0.192] | **yes** |  | `rep_pi05_s012/campaign_P4_correlation.csv` |
| rep_pi05_s012: π0 x π0.5 scene failure fractions, Spearman (Fisher, within task) | 0.078 [ci -0.009, 0.150] | 0.122 [ci 0.047, 0.211] | **yes** |  | `rep_pi05_s012/campaign_P4_correlation.csv` |
| rep_pi05: π0 x π0.5 scene failure fractions, task-centred Pearson | 0.064 [ci -0.021, 0.141] | 0.112 [ci 0.023, 0.192] | **yes** |  | `rep_pi05/campaign_P4_correlation.csv` |
| rep_pi05: π0 x π0.5 scene failure fractions, Spearman (Fisher, within task) | 0.078 [ci -0.009, 0.150] | 0.122 [ci 0.047, 0.211] | **yes** |  | `rep_pi05/campaign_P4_correlation.csv` |
| rep_decomp π0: STAC-Single all same-task pairs, q = 0.25, AUROC | 64.1 [init 61.1, 67.4] [task 55.2, 72.1] (n_pairs 44538) | 64.5 [init 61.2, 67.8] [task 55.9, 72.8] (n_pairs 44182) | **yes** |  | `rep_decomp/decomp_pi0.csv` |
| rep_decomp π0: STAC-Single all same-task pairs, q = 0.5, AUROC | 74.0 [init 70.9, 77.1] [task 63.8, 81.1] (n_pairs 28733) | 74.1 [init 70.9, 77.4] [task 64.4, 81.2] (n_pairs 28505) | **yes** |  | `rep_decomp/decomp_pi0.csv` |
| rep_decomp π0: STAC-Single inside one scene (matched pairs), q = 0.25, AUROC | 60.0 [init 55.0, 64.7] [task 53.4, 67.0] (n_pairs 520) | 59.5 [init 54.4, 64.2] [task 51.7, 67.2] (n_pairs 524) | **yes** |  | `rep_decomp/decomp_pi0.csv` |
| rep_decomp π0: STAC-Single inside one scene (matched pairs), q = 0.5, AUROC | 68.2 [init 62.8, 73.6] [task 57.1, 76.5] (n_pairs 346) | 70.7 [init 65.0, 76.2] [task 61.4, 77.9] (n_pairs 351) | **yes** |  | `rep_decomp/decomp_pi0.csv` |
| rep_decomp π0: STAC-Single (b)-(c) inside minus between scenes, q = 0.25, points | -4.2 [init -8.2, -0.5] [task -8.0, -0.1] | -5.0 [init -8.7, -1.2] [task -7.7, -2.3] | **yes** |  | `rep_decomp/decomp_pi0.csv` |
| rep_decomp π0: STAC-Single (g) successes of mixed vs never-fail scenes, q = 0.25, AUROC | 52.0 [init 46.7, 57.1] [task 49.4, 55.6] (n_pairs 11241) | 49.3 [init 43.7, 54.9] [task 45.2, 53.0] (n_pairs 10866) | **yes** |  | `rep_decomp/decomp_pi0.csv` |
| rep_decomp π0: STAC-Single (b)-(c) inside minus between scenes, q = 0.5, points | -5.9 [init -10.6, -1.4] [task -9.6, -2.6] | -3.5 [init -7.9, +0.8] [task -6.8, -0.8] | **yes** | **init excl0- -> incl0** | `rep_decomp/decomp_pi0.csv` |
| rep_decomp π0: STAC-Single (g) successes of mixed vs never-fail scenes, q = 0.5, AUROC | 59.9 [init 52.4, 67.1] [task 58.9, 62.8] (n_pairs 4334) | 51.6 [init 44.5, 58.6] [task 48.2, 56.3] (n_pairs 4072) | **yes** |  | `rep_decomp/decomp_pi0.csv` |
| pi0_diag: baseline (campaign3b, seeds 0-2), success rate % | 40.0 | 40.0 | no |  | `pi0_diag/part3_variants.csv` |
| pi0_diag: replan10, success rate % | 51.0 | 51.0 | no |  | `pi0_diag/part3_variants.csv` |
| pi0_diag: replan50, success rate % | 41.0 | 38.0 | **yes** |  | `pi0_diag/part3_variants.csv` |
| pi0_diag: fp32, success rate % | 37.3 | 37.3 | no |  | `pi0_diag/part3_variants.csv` |
| pi0_diag: replan10 minus baseline, points | +11.0 | +11.0 | no |  | `pi0_diag/part3_variants.csv` |
| pi0_diag: replan50 minus baseline, points | +1.0 | -2.0 | **yes** | **SIGN reverses** | `pi0_diag/part3_variants.csv` |
| pi0_diag: fp32 minus baseline, points | -11.8 | -11.8 | no |  | `pi0_diag/part3_variants.csv` |

## 3. π0 rows of the level table P3 (rep_pi0; and as carried into rep_pi05*)

| quantity | before | after | changed |
|---|---|---|---|
| rep_pi0: π0 STAC-Single same-task q = 0.25, AUROC % | 64.1 [61.0, 67.4] (44538 pairs / 500 inits) | 64.5 [61.1, 67.7] (44182 pairs / 500 inits) | **yes** |
| rep_pi0: π0 replicate reference m = 1 (P3), AUROC % | 56.2 [53.2, 58.8] (44538 pairs / 500 inits) | 55.5 [52.3, 58.1] (44182 pairs / 500 inits) | **yes** |
| rep_pi0: π0 matched pairs STAC-Single q = 0.25 (P3), % | 60.0 [55.0, 64.7] (520 pairs / 260 inits) | 59.5 [54.4, 64.2] (524 pairs / 262 inits) | **yes** |
| rep_pi0: π0 matched pairs STAC-Single q = 0.50 (P3), % | 68.2 [62.8, 73.6] (346 pairs / 184 inits) | 70.7 [65.0, 76.2] (351 pairs / 185 inits) | **yes** |
| rep_pi0: π0 task prior, pooled AUROC % | 74.4 [71.7, 77.1] (549504 pairs / 500 inits) | 75.0 [72.2, 77.6] (548576 pairs / 500 inits) | **yes** |
| rep_pi05_s012: π0 STAC-Single same-task q = 0.25, AUROC % | 64.1 [61.0, 67.4] (44538 pairs / 500 inits) | 64.5 [61.1, 67.7] (44182 pairs / 500 inits) | **yes** |
| rep_pi05_s012: π0 replicate reference m = 1 (P3), AUROC % | 56.2 [53.2, 58.8] (44538 pairs / 500 inits) | 55.5 [52.3, 58.1] (44182 pairs / 500 inits) | **yes** |
| rep_pi05_s012: π0 matched pairs STAC-Single q = 0.25 (P3), % | 60.0 [55.0, 64.7] (520 pairs / 260 inits) | 59.5 [54.4, 64.2] (524 pairs / 262 inits) | **yes** |
| rep_pi05_s012: π0 matched pairs STAC-Single q = 0.50 (P3), % | 68.2 [62.8, 73.6] (346 pairs / 184 inits) | 70.7 [65.0, 76.2] (351 pairs / 185 inits) | **yes** |
| rep_pi05_s012: π0 task prior, pooled AUROC % | 74.4 [71.7, 77.1] (549504 pairs / 500 inits) | 75.0 [72.2, 77.6] (548576 pairs / 500 inits) | **yes** |
| rep_pi05: π0 STAC-Single same-task q = 0.25, AUROC % | 64.1 [61.0, 67.4] (44538 pairs / 500 inits) | 64.5 [61.1, 67.7] (44182 pairs / 500 inits) | **yes** |
| rep_pi05: π0 replicate reference m = 1 (P3), AUROC % | 56.2 [53.2, 58.8] (44538 pairs / 500 inits) | 55.5 [52.3, 58.1] (44182 pairs / 500 inits) | **yes** |
| rep_pi05: π0 matched pairs STAC-Single q = 0.25 (P3), % | 60.0 [55.0, 64.7] (520 pairs / 260 inits) | 59.5 [54.4, 64.2] (524 pairs / 262 inits) | **yes** |
| rep_pi05: π0 matched pairs STAC-Single q = 0.50 (P3), % | 68.2 [62.8, 73.6] (346 pairs / 184 inits) | 70.7 [65.0, 76.2] (351 pairs / 185 inits) | **yes** |
| rep_pi05: π0 task prior, pooled AUROC % | 74.4 [71.7, 77.1] (549504 pairs / 500 inits) | 75.0 [72.2, 77.6] (548576 pairs / 500 inits) | **yes** |

## 4. Registered predictions G5, Q15, Q22 (value, registered range, inside / outside)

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

G3's condition (Q15 among Q4-Q21): Q15 (a) before outside, after outside: same; Q15 (b) before inside, after inside: same.

## 5. Claim-level changes (mechanical part)

Caution: the scan compares the snapshot with the state after S-F, so entries for SmolVLA rows (decomp_smolvla, replan, sensor, perturb_rep) and π0.5 rows are changes of the earlier stages S-C2 / S-D / S-E, not of S-F (in the partial test of 2026-11-21 every non-π0 csv written by F03 was byte-identical to results/). Only entries in rep_pi0, pi0_diag, decomp_pi0*, the π0 rows of P3 and the P4 / three-policy tables belong to S-F.

### 5a. Interval of a difference moving between excluding and including zero (43)

| dir | file | row | column | before | after |
|---|---|---|---|---|---|
| rep_decomp | decomp_pi0.csv | policy=pi0 | detector=stac_single | stat=deterministic | contrast=b-c | label=(b)-(c) #2 | init | [-10.61220849668452, -1.4194530887412429] | [-7.949772579398, 0.8023107434439283] |
| rep_decomp | decomp_pi0.csv | policy=pi0 | detector=tce | stat=deterministic | contrast=b-c | label=(b)-(c) #2 | task | [-6.310156644630337, -1.0267010457902572] | [-3.7818611173472902, 3.7071328917599318] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean_allfolds | contrast=b-c | label=(b)-(c) #2 | task | [-11.469259184621599, -0.7614110391245257] | [-13.02156184578197, 1.4504456209564467] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_ensemble_allfolds | contrast=b-c | label=(b)-(c) | task | [1.6207722746357982, 6.428764830018382] | [-2.2871593780878974, 1.3486695363340702] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_mean_allfolds | contrast=b-c | label=(b)-(c) | task | [1.0910089606124904, 5.453252220927086] | [-1.2860838238996706, 1.972451690881387] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_a_M2 | stat=fold_seed_mean | contrast=b-c | label=(b)-(c) #2 | init | [-11.00902326141548, -0.3400970046851933] | [-10.753401257695652, 0.2259492788732291] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_a_M5-plan | stat=fold_seed_mean | contrast=b-c | label=(b)-(c) | task | [-4.717177150291863, -0.4359912175999488] | [-3.9820701815799655, 0.3644692943075058] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_a_M6 | stat=fold_seed_mean | contrast=b-c | label=(b)-(c) | init | [-7.926025524704084, -0.5667209975550284] | [-7.249025850086236, 0.2107429050189639] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_a_M6 | stat=fold_seed_mean | contrast=b-c | label=(b)-(c) | task | [-7.860168105549409, -0.6357028797291807] | [-7.165385504228183, 0.2435787819683127] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_M1 | stat=fold_seed_mean | contrast=b-c | label=(b)-(c) #2 | task | [-11.709380580488471, -0.7158882397765096] | [-11.685290397566028, 0.2239890477519479] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_M1 | stat=fold_seed_mean | contrast=b-c | label=(b)-(c) | task | [-12.183375992885107, -0.49169969969405863] | [-11.87013945595989, 0.3358821717524004] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_SH_M5-plan | stat=fold_seed_mean | contrast=b-c | label=(b)-(c) #2 | task | [-2.5922213233729714, 0.7042801414402167] | [-2.891896869679615, -0.6569738530168139] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_lstm | stat=seed_ensemble | contrast=b-c | label=(b)-(c) #2 | task | [-13.471841665427126, 0.7981256739158366] | [-12.5428480217049, -0.26330462437946917] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_ensemble | contrast=b-c | label=(b)-(c) #2 | task | [-13.471841665427126, 0.7981256739158366] | [-12.643975955672836, -0.34260286997908745] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_ensemble | contrast=b-c | label=(b)-(c) #2 | init | [-10.882441530735045, 1.0764855887419453] | [-12.109462961876808, -0.3792060968084626] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_ensemble | contrast=b-c | label=(b)-(c) | task | [-12.612900183200438, -1.8108256808579273] | [-16.762620915686878, 1.0502305238264231] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_ensemble_allfolds | contrast=b-c | label=(b)-(c) | init | [-10.679463785378097, 1.6998460609112116] | [-13.798248984419251, -2.321332012609268] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_mean | contrast=b-c | label=(b)-(c) | task | [-10.736586605487876, -2.2792240477552372] | [-13.827338883677065, 1.7370122410453603] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_mean_allfolds | contrast=b-c | label=(b)-(c) | init | [-7.890632133190359, 2.303588933365183] | [-10.253854796097968, -0.5468117385291692] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=stac_energy | stat=deterministic | contrast=b-c | label=(b)-(c) #2 | task | [-11.220926066214613, -1.3033705167505427] | [-11.003059886791965, 0.16285474895365973] |
| rep_decomp | summary.md | Probes: same-fold-model pairs vs all pairs (seed mean; [init]) / table 1 / SAFE-MLP | (b)-(c) all folds | -2.7 [-7.9, +2.3] | -5.5 [-10.3, -0.5] |
| rep_decomp | summary.md | Reproduction check / table 1 / (d) - within #2 | this script [init] (pairs) | 6.2 [1.4, 11.1] | 5.0 [-0.0, 9.9] |
| rep_decomp | summary.md | STAC-Single (cumulative tce) / table 1 / (b)-(c) |  |  #2 | q=0.50 (50 calls) AUROC [init] | -5.9 [-10.6, -1.4] | -3.5 [-7.9, +0.8] |
| replan | S4_cross_setting.csv | scope=KITCHEN/STUDY (5 tasks) | disagree_same_minus_among_task | [-0.0024000000000000093, 0.028799999999999992] | [0.004666666666666661, 0.029113888888888866] |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | disagree_diff_seed_minus_among_init | [-0.03300000000000001, 0.013999999999999999] | [-0.03566666666666667, -0.004333333333333335] |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_diff_seed_minus_among_init | [-0.662864067027794, 0.03774805867126835] | [0.002764499801458653, 0.18000725487230634] |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | disagree_diff_seed_minus_among_init | [-0.003024999999999999, 0.198] | [0.02130833333333334, 0.2080166666666666] |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_diff_seed_minus_among_init | [-0.05502500000000002, 0.11802499999999985] | [0.00464166666666666, 0.15767499999999995] |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | icc_diff_seed_minus_among_init | [-0.2580407677904957, 0.10009323960532387] | [-0.330232898919981, -0.010990540067913572] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | icc_cross_diff_seed_init | [-0.10556436798230488, 0.3352940568949463] | [0.08270301941635225, 0.4199344102250074] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | disagree_diff_seed_minus_among_init | [-0.013333333333333303, 0.17733333333333334] | [0.00666666666666667, 0.14269999999999985] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | icc_cross_diff_seed_init | [-0.0017025805414155753, 0.3642302477631077] | [0.05997149137930674, 0.3441111440685499] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | icc_diff_seed_minus_among_init | [-0.34876778312681117, 0.022120130565845858] | [-0.2833938137700965, -0.009365508693854675] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | icc_cross_diff_seed_init | [-0.06573594332244422, 0.3274383423696446] | [0.042374009433196066, 0.30953572212006125] |
| perturb_rep | D2_cross.csv | scope=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | disagree_diff_seed_minus_among_init | [-0.0009999999999999987, 0.11802499999999987] | [0.006999999999999998, 0.13767499999999996] |
| perturb_rep | summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #2 | [init] | [-0.663, 0.038] | [0.003, 0.180] |
| perturb_rep | summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #4 | [init] | [-0.258, 0.100] | [-0.330, -0.011] |
| perturb_rep | summary.md | D2. Displaced rollout against original rollouts of the same cell / table 1 / - | - #8 | [init] | [-0.349, 0.022] | [-0.283, -0.009] |
| perturb_rep | summary.md | D2. Displaced rollout against original rollouts of the same cell / table 2 / - #10 | [init] | [-0.1, 11.8] | [0.7, 13.8] |
| perturb_rep | summary.md | D2. Displaced rollout against original rollouts of the same cell / table 2 / - #2 | [init] | [-3.3, 1.4] | [-3.6, -0.4] |
| perturb_rep | summary.md | D2. Displaced rollout against original rollouts of the same cell / table 2 / - #3 | [init] | [-0.3, 19.8] | [2.1, 20.8] |
| perturb_rep | summary.md | D2. Displaced rollout against original rollouts of the same cell / table 2 / - #4 | [init] | [-5.5, 11.8] | [0.5, 15.8] |
| perturb_rep | summary.md | D2. Displaced rollout against original rollouts of the same cell / table 2 / - #8 | [init] | [-1.3, 17.7] | [0.7, 14.3] |

### 5a'. Other interval statements (correlations, rates) moving across zero (476)

| dir | file | row | column | before | after |
|---|---|---|---|---|---|
| rep_pi0 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=undone | pairs=E #10 | init | [0.0, 0.6666666666666666] | [0.1, 0.8196969696969684] |
| rep_pi0 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=undone | pairs=E #9 | init | [0.0, 0.8333333333333334] | [0.15329670329670333, 0.8571428571428571] |
| rep_pi0 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #7 | init | [0.39125000000000015, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #8 | init | [0.39125000000000015, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #9 | init | [0.39125000000000015, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #10 | init | [0.0, 0.7142857142857143] | [0.1111111111111111, 0.7] |
| rep_pi0 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #11 | init | [0.0, 1.0] | [0.16666666666666666, 1.0] |
| rep_pi0 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #4 | init | [0.16666666666666666, 0.7692307692307693] | [0.0, 0.3333333333333333] |
| rep_pi0 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #5 | init | [0.27248803827751195, 0.9166666666666666] | [0.0, 0.6666666666666666] |
| rep_pi0 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #6 | init | [0.19968750000000002, 0.875] | [0.0, 0.0] |
| rep_pi0 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #7 | init | [0.36363636363636365, 1.0] | [0.0, 0.4444444444444444] |
| rep_pi0 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #9 | init | [0.0, 0.7142857142857143] | [0.1111111111111111, 0.6480392156862737] |
| rep_pi0 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #7 | init | [0.39125000000000015, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #9 | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=carry_no_place | pairs=E | init | [0.3157072368421053, 0.8422064777327929] | [0.0, 0.75] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=carry_no_place | pairs=E | task | [0.4, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=carry_no_place | pairs=E | init | [0.45, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=undone | pairs=E | init | [0.2725757575757576, 0.8181818181818182] | [0.0, 0.45454545454545453] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=undone | pairs=E | task | [0.4374320652173913, 0.7272727272727273] | [0.0, 0.4449494949494945] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.6666666666666666, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=carry_no_place | pairs=E | init | [0.27263986013986014, 0.8181818181818182] | [0.0, 0.71875] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=carry_no_place | pairs=E | task | [0.45454545454545453, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=slow | pairs=E | init | [0.0, 0.5883021390374328] | [0.2727272727272727, 0.8666666666666667] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.3333333333333333, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.5, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=carry_no_place | pairs=E | init | [0.27263986013986014, 0.8181818181818182] | [0.0, 0.71875] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=carry_no_place | pairs=E | task | [0.45454545454545453, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=carry_no_place | pairs=E | init | [0.2857142857142857, 0.8621839080459763] | [0.0, 0.7805555555555556] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=carry_no_place | pairs=E | task | [0.4, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=wrong_object | pairs=E | init | [0.39125000000000015, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.5, 0.6666666666666666] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=carry_no_place | pairs=E | init | [0.29411764705882354, 0.8825163398692801] | [0.0, 0.75] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=carry_no_place | pairs=E | task | [0.4, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=undone | pairs=E | task | [0.2222222222222222, 0.75] | [0.0, 0.625] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=undone | pairs=E | task | [0.4, 0.7894736842105263] | [0.0, 0.6] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.6666666666666666, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=undone | pairs=E | task | [0.25, 0.8333333333333334] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.6666666666666666, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=carry_no_place | pairs=E | init | [0.19230769230769232, 0.6666666666666666] | [0.0, 0.75] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=carry_no_place | pairs=E | task | [0.36363636363636365, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.3333333333333333, 0.5] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=articulation_fail | pairs=E | task | [0.4444444444444444, 1.0] | [0.0, 0.75] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=carry_no_place | pairs=E | init | [0.16634615384615387, 0.8888888888888888] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=carry_no_place | pairs=E | task | [0.3333333333333333, 0.6] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.5, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=50 steps | fail_type=carry_no_place | pairs=E | init | [0.2, 0.7857142857142857] | [0.0, 0.71875] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=50 steps | fail_type=carry_no_place | pairs=E | task | [0.36363636363636365, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=slow | pairs=E | init | [0.0, 0.5625] | [0.18181818181818182, 0.7503676470588215] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.10 | fail_type=carry_no_place | pairs=E | init | [0.2, 0.7857142857142857] | [0.0, 0.71875] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.10 | fail_type=carry_no_place | pairs=E | task | [0.36363636363636365, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=carry_no_place | pairs=E | init | [0.22714646464646465, 0.7647058823529411] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.3333333333333333, 0.5] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=carry_no_place | pairs=E | init | [0.2, 0.7779761904761894] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.3333333333333333, 0.5] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=articulation_fail | pairs=E | task | [0.4444444444444444, 1.0] | [0.0, 0.75] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=carry_no_place | pairs=E | init | [0.07692307692307693, 0.75] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=carry_no_place | pairs=E | task | [0.3333333333333333, 0.42857142857142855] | [0.0, 0.6] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.5, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=carry_no_place | pairs=E | init | [0.14285714285714285, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=carry_no_place | pairs=E | task | [0.6, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi0 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi0 | campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | pearson | [4.987710864867907e-18, 0.4783694962871945] | [-0.12330849643741693, 0.42291497015853347] |
| rep_pi0 | campaign_plus_extra_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | category=exact | icc_anova_init | [0.001703222613496261, 0.3717673492826849] | [-0.08734237471634179, 0.2647149844284717] |
| rep_pi0 | campaign_plus_extra_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | category=exact | icc_pair_init | [0.009649739590605671, 0.39337827676332254] | [-0.09158709536084367, 0.2640437634063796] |
| rep_pi0 | campaign_plus_extra_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=undone | pairs=E #10 | init | [0.0, 0.6666666666666666] | [0.1, 0.8196969696969684] |
| rep_pi0 | campaign_plus_extra_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=undone | pairs=E #9 | init | [0.0, 0.8333333333333334] | [0.15329670329670333, 0.8571428571428571] |
| rep_pi0 | campaign_plus_extra_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #7 | init | [0.39125000000000015, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #8 | init | [0.39125000000000015, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #9 | init | [0.39125000000000015, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #10 | init | [0.0, 0.7142857142857143] | [0.1111111111111111, 0.7] |
| rep_pi0 | campaign_plus_extra_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #11 | init | [0.0, 1.0] | [0.16666666666666666, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #4 | init | [0.16666666666666666, 0.7692307692307693] | [0.0, 0.3333333333333333] |
| rep_pi0 | campaign_plus_extra_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #5 | init | [0.27248803827751195, 0.9166666666666666] | [0.0, 0.6666666666666666] |
| rep_pi0 | campaign_plus_extra_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #6 | init | [0.19968750000000002, 0.875] | [0.0, 0.0] |
| rep_pi0 | campaign_plus_extra_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #7 | init | [0.36363636363636365, 1.0] | [0.0, 0.4444444444444444] |
| rep_pi0 | campaign_plus_extra_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #9 | init | [0.0, 0.7142857142857143] | [0.1111111111111111, 0.6480392156862737] |
| rep_pi0 | campaign_plus_extra_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #7 | init | [0.39125000000000015, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #9 | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=carry_no_place | pairs=E | init | [0.36363636363636365, 0.875] | [0.0, 0.7534722222222222] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=carry_no_place | pairs=E | init | [0.34778428093645486, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=undone | pairs=E | task | [0.42857142857142855, 0.6666666666666666] | [0.0, 0.5] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.6666666666666666, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=carry_no_place | pairs=E | init | [0.3333333333333333, 0.8461538461538461] | [0.0, 0.8] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=slow | pairs=E | init | [0.0, 0.5883021390374328] | [0.2727272727272727, 0.8666666666666667] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.3333333333333333, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.5, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=carry_no_place | pairs=E | init | [0.3333333333333333, 0.8461538461538461] | [0.0, 0.8] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=stall | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=wrong_object | pairs=E | init | [0.39125000000000015, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.5, 0.6666666666666666] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=carry_no_place | pairs=E | init | [0.35714285714285715, 0.9090909090909091] | [0.0, 0.7534722222222222] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=stall | pairs=E | task | [0.5, 0.5] | [0.0, 0.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=undone | pairs=E | task | [0.4, 0.7647058823529411] | [0.0, 0.6363636363636364] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.6666666666666666, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=carry_no_place | pairs=E | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=undone | pairs=E | task | [0.25, 0.8333333333333334] | [0.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.6666666666666666, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=carry_no_place | pairs=E | init | [0.21052631578947367, 0.7142857142857143] | [0.0, 0.7534722222222222] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=stall | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.3333333333333333, 0.5] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=articulation_fail | pairs=E | task | [0.4444444444444444, 1.0] | [0.0, 0.75] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=carry_no_place | pairs=E | init | [0.1332608695652174, 0.8] | [0.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=carry_no_place | pairs=E | task | [0.14285714285714285, 0.5789473684210527] | [0.0, 0.75] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.5, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=50 steps | fail_type=carry_no_place | pairs=E | init | [0.2222222222222222, 0.8125578703703701] | [0.0, 0.8] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=50 steps | fail_type=stall | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=slow | pairs=E | init | [0.0, 0.5625] | [0.18181818181818182, 0.7503676470588215] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=q=0.10 | fail_type=carry_no_place | pairs=E | init | [0.2222222222222222, 0.8125578703703701] | [0.0, 0.8] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=q=0.10 | fail_type=stall | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=stall | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.3333333333333333, 0.5] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=stall | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.3333333333333333, 0.5] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=articulation_fail | pairs=E | task | [0.4444444444444444, 1.0] | [0.0, 0.75] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=carry_no_place | pairs=E | init | [0.14982142857142858, 0.8] | [0.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=carry_no_place | pairs=E | task | [0.36363636363636365, 0.7142857142857143] | [0.0, 0.75] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [0.5, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=carry_no_place | pairs=E | init | [0.2857142857142857, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=carry_no_place | pairs=E | task | [0.6, 1.0] | [0.0, 1.0] |
| rep_pi0 | campaign_plus_extra_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=wrong_object | pairs=E | task | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi0 | campaign_plus_extra_P2_correlation.csv | task=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | pearson | [0.0034709653249279525, 0.4808687957280877] | [-0.11803649076429212, 0.4257029505711103] |
| rep_pi0 | campaign_plus_extra_P2_correlation.csv | task=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | spearman | [0.0020652619767065135, 0.5150836937884441] | [-0.09979382119359247, 0.4571680556011017] |
| rep_pi0 | campaign_plus_extra_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | spearman | [-0.000674649338497543, 0.5034220077271634] | [0.07398165422140891, 0.5547838158824137] |
| rep_pi05_s012 | campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shifted | icc_anova_init | [-0.020833333333333495, 0.48601398601398577] | [0.3130841121495324, 1.0] |
| rep_pi05_s012 | campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shifted | icc_pair_init | [-0.027397260273972622, 0.4791666666666667] | [0.3055555555555554, 0.9999999999999999] |
| rep_pi05_s012 | campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_it | category=sh | icc_anova_init | [0.478723404255319, 0.5000000000000001] | [-0.027972027972027934, 8.673617379884034e-17] |
| rep_pi05_s012 | campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | category=exact | icc_anova_init | [-0.042553191489361854, 0.38664812239221136] | [-0.07299270072992697, -0.006849315068493116] |
| rep_pi05_s012 | campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | category=exact | icc_pair_init | [-0.04895104895104898, 0.3793103448275863] | [-0.07913669064748195, -0.013513513513513573] |
| rep_pi05_s012 | campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_and_white_mug_on_the_r | icc_anova_init | [-0.05000000000000012, -4.336808689942018e-17] | [-0.020833333333333363, 4.336808689942017e-17] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #2 | init | [0.0, 1.0] | [0.1, 0.7777777777777778] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #3 | init | [0.0, 1.0] | [0.2727272727272727, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.1, 0.7777777777777778] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #10 | init | [0.16666666666666666, 1.0] | [0.0, 0.8] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #11 | init | [0.16666666666666666, 1.0] | [0.0, 0.8] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #7 | init | [0.25, 1.0] | [0.0, 0.8] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #8 | init | [0.25, 1.0] | [0.0, 0.8] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #9 | init | [0.14285714285714285, 1.0] | [0.0, 0.8] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=stall | pairs=E #6 | init | [0.5, 1.0] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=stall | pairs=E #7 | init | [1.0, 1.0] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #10 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #11 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #2 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #3 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #6 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #7 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #8 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #9 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E | init | [0.0, 0.5] | [1.0, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #8 | init | [0.5, 0.9] | [0.0, 0.8333333333333334] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #11 | init | [1.0, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #3 | init | [0.0, 0.5] | [0.16666666666666666, 0.8888888888888888] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #5 | init | [0.0, 1.0] | [0.1111111111111111, 0.8339285714285682] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #8 | init | [0.0, 1.0] | [0.16666666666666666, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #9 | init | [1.0, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=misplace | pairs=E #9 | init | [0.0, 0.75] | [0.25, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E #2 | init | [0.0, 1.0] | [0.5, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E #4 | init | [1.0, 1.0] | [0.0, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E #6 | init | [1.0, 1.0] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E #7 | init | [1.0, 1.0] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #11 | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #9 | init | [0.0, 0.6671874999999972] | [0.27702020202020206, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #11 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #6 | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #7 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #8 | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=carry_no_place | pairs=E | task | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=lost_object | pairs=E | init | [0.0, 0.8] | [0.181737012987013, 0.625] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=lost_object | pairs=E | task | [0.0, 0.8333333333333334] | [0.1851010101010101, 0.6363636363636364] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=other | pairs=E | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=other | pairs=E | task | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=stall | pairs=E | task | [0.0, 1.0] | [0.25, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=wrong_object | pairs=E | task | [0.6, 1.0] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=articulation_fail | pairs=E | init | [0.5, 0.5] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=articulation_fail | pairs=E | task | [0.5, 0.5] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=carry_no_place | pairs=E | init | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=carry_no_place | pairs=E | task | [0.6666666666666666, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=wrong_object | pairs=E | task | [0.8, 1.0] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=misplace | pairs=E | task | [0.3328125, 0.8] | [0.0, 0.7333333333333333] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=lost_object | pairs=E | init | [0.0, 0.4166666666666667] | [0.08333333333333333, 0.5789473684210527] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=lost_object | pairs=E | task | [0.0, 0.36363636363636365] | [0.10526315789473684, 0.5333333333333333] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=stall | pairs=E | task | [0.0, 1.0] | [0.25, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=misplace | pairs=E | task | [0.3328125, 0.8] | [0.0, 0.7333333333333333] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=carry_no_place | pairs=E | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=carry_no_place | pairs=E | task | [0.5, 0.8333333333333334] | [0.0, 0.6666666666666666] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=lost_object | pairs=E | init | [0.0, 0.8571428571428571] | [0.125, 0.6] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=other | pairs=E | task | [0.5, 0.5] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=wrong_object | pairs=E | task | [0.2, 1.0] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=other | pairs=E | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=other | pairs=E | task | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=stall | pairs=E | task | [0.0, 0.8333333333333334] | [0.25, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=wrong_object | pairs=E | task | [0.2, 1.0] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=carry_no_place | pairs=E | init | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=undone | pairs=E | task | [0.5384615384615384, 1.0] | [0.0, 0.5454545454545454] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=articulation_fail | pairs=E | init | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=carry_no_place | pairs=E | init | [0.6666666666666666, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=carry_no_place | pairs=E | task | [0.8333333333333334, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=other | pairs=E | task | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=carry_no_place | pairs=E | init | [0.2, 0.8333333333333334] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=carry_no_place | pairs=E | task | [0.5, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=stall | pairs=E | task | [0.0, 1.0] | [0.25, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=undone | pairs=E | task | [0.39285714285714285, 0.875] | [0.0, 0.47619047619047616] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=carry_no_place | pairs=E | init | [0.16666666666666666, 0.6666666666666666] | [0.0, 0.8] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=carry_no_place | pairs=E | task | [0.3333333333333333, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.4, 0.875] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=50 steps | fail_type=carry_no_place | pairs=E | init | [0.3076923076923077, 0.9230769230769231] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=50 steps | fail_type=carry_no_place | pairs=E | task | [0.25, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=carry_no_place | pairs=E | init | [0.12465277777777779, 0.8825163398692801] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=stall | pairs=E | init | [0.0, 1.0] | [0.5, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=stall | pairs=E | task | [0.0, 1.0] | [0.75, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.10 | fail_type=carry_no_place | pairs=E | init | [0.3076923076923077, 0.9230769230769231] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.10 | fail_type=carry_no_place | pairs=E | task | [0.25, 1.0] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=carry_no_place | pairs=E | init | [0.45454545454545453, 0.9230769230769231] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=carry_no_place | pairs=E | task | [0.5, 0.8333333333333334] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=carry_no_place | pairs=E | init | [0.17622549019607844, 0.7272727272727273] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.4443333333333333, 0.875] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=wrong_object | pairs=E | task | [0.5, 0.6] | [0.0, 0.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=carry_no_place | pairs=E | init | [0.2, 0.7334210526315784] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.5184865900383141, 0.9285714285714286] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=articulation_fail | pairs=E | task | [0.0, 1.0] | [0.3333333333333333, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=carry_no_place | pairs=E | init | [0.07692307692307693, 0.637121212121208] | [0.0, 0.8] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.35714285714285715, 0.9333333333333333] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=other | pairs=E | task | [0.5, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi05_s012 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05_s012 | campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | pearson | [-0.1774176110513782, -0.055694961220763575] | [-0.12201892204699094, 0.22782790212405193] |
| rep_pi05_s012 | campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | spearman | [-0.22350015508242124, -0.06654108591169239] | [-0.12281732283541322, 0.5414204115062898] |
| rep_pi05_s012 | campaign_P2_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | pearson | [-0.29682015094361575, 0.14039777094029382] | [-0.41991846779411285, -0.10144794009563025] |
| rep_pi05_s012 | campaign_P2_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | spearman | [-0.29064203985625603, 0.16889229574284323] | [-0.42519487474741846, -0.04847858335582083] |
| rep_pi05_s012 | campaign_P2_correlation.csv | task=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | spearman | [0.010262318117069931, 0.5476010242200632] | [-0.08623609237526926, 0.5117375574862758] |
| rep_pi05_s012 | campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | pearson | [-0.24424612766456263, 0.3139437647263627] | [-0.3598304541831236, -0.15698291813518547] |
| rep_pi05_s012 | campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | spearman | [-0.25613347172471695, 0.3220665177330785] | [-0.36478371403614823, -0.16791252361607342] |
| rep_pi05_s012 | campaign_P2_correlation.csv | task=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | pearson | [-0.21123208888878361, -0.013386837322296284] | [-0.13645201074164792, 0.31866017617140535] |
| rep_pi05_s012 | campaign_P4_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | pearson | [-0.21614339358473283, 0.43696786290953304] | [0.21153282137037066, 0.6537424564321763] |
| rep_pi05_s012 | campaign_P4_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | spearman | [-0.2155382404557255, 0.37041135274069714] | [0.23832727302357962, 0.6382389336356624] |
| rep_pi05_s012 | campaign_P4_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | pearson | [-0.10241136561810334, 0.3182339982427882] | [0.0074294791437902385, 0.44328663954416897] |
| rep_pi05_s012 | campaign_P4_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | spearman | [-0.12364453747423727, 0.31740667010384377] | [0.006625494751981183, 0.44226430934044025] |
| rep_pi05_s012 | campaign_P4_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | pearson | [0.11090976634572662, 0.3249298409507079] | [-0.2864371214845973, 0.2154562472058231] |
| rep_pi05_s012 | campaign_P4_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | spearman | [0.11727700941559524, 0.348947325811821] | [-0.3105444964796734, 0.24068714421598703] |
| rep_pi05_s012 | campaign_P4_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | pearson | [-0.14859296469325503, 0.23560101873334258] | [-0.1806500487186182, -0.02907237779448107] |
| rep_pi05_s012 | campaign_P4_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | spearman | [-0.20236218768597955, 0.2511689124498022] | [-0.23108786379235283, -0.053148829719654817] |
| rep_pi05_s012 | campaign_P4_correlation.csv | task=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | pearson | [-0.058152483057634534, 0.31794047000579645] | [0.0627493091808142, 0.36334223248036257] |
| rep_pi05_s012 | campaign_P4_correlation.csv | task=pooled | pearson_centred | [-0.021461642211017873, 0.1409340274066017] | [0.023231045306140004, 0.19176945320759858] |
| rep_pi05_s012 | campaign_P4_correlation.csv | task=pooled | spearman | [-0.008715590377915493, 0.1497462780992814] | [0.046886690458719, 0.21074502067417775] |
| rep_pi05 | campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shifted | icc_anova_init | [-0.020833333333333495, 0.48601398601398577] | [0.3130841121495324, 1.0] |
| rep_pi05 | campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shifted | icc_pair_init | [-0.027397260273972622, 0.4791666666666667] | [0.3055555555555554, 0.9999999999999999] |
| rep_pi05 | campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_it | category=sh | icc_anova_init | [0.478723404255319, 0.5000000000000001] | [-0.027972027972027934, 8.673617379884034e-17] |
| rep_pi05 | campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | category=exact | icc_anova_init | [-0.042553191489361854, 0.38664812239221136] | [-0.07299270072992697, -0.006849315068493116] |
| rep_pi05 | campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket | category=exact | icc_pair_init | [-0.04895104895104898, 0.3793103448275863] | [-0.07913669064748195, -0.013513513513513573] |
| rep_pi05 | campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_and_white_mug_on_the_r | icc_anova_init | [-0.05000000000000012, -4.336808689942018e-17] | [-0.020833333333333363, 4.336808689942017e-17] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #2 | init | [0.0, 1.0] | [0.1, 0.7777777777777778] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E #3 | init | [0.0, 1.0] | [0.2727272727272727, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.1, 0.7777777777777778] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #10 | init | [0.16666666666666666, 1.0] | [0.0, 0.8] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #11 | init | [0.16666666666666666, 1.0] | [0.0, 0.8] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #7 | init | [0.25, 1.0] | [0.0, 0.8] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #8 | init | [0.25, 1.0] | [0.0, 0.8] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=misplace | pairs=E #9 | init | [0.14285714285714285, 1.0] | [0.0, 0.8] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=stall | pairs=E #6 | init | [0.5, 1.0] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=stall | pairs=E #7 | init | [1.0, 1.0] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #10 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #11 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #2 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #3 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #6 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #7 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #8 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E #9 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=wrong_object | pairs=E | init | [0.0, 0.5] | [1.0, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #8 | init | [0.5, 0.9] | [0.0, 0.8333333333333334] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #11 | init | [1.0, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #3 | init | [0.0, 0.5] | [0.16666666666666666, 0.8888888888888888] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #5 | init | [0.0, 1.0] | [0.1111111111111111, 0.8339285714285682] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #8 | init | [0.0, 1.0] | [0.16666666666666666, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=lost_object | pairs=E #9 | init | [1.0, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=misplace | pairs=E #9 | init | [0.0, 0.75] | [0.25, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E #2 | init | [0.0, 1.0] | [0.5, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E #4 | init | [1.0, 1.0] | [0.0, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E #6 | init | [1.0, 1.0] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E #7 | init | [1.0, 1.0] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=stall | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #11 | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=undone | pairs=E #9 | init | [0.0, 0.6671874999999972] | [0.27702020202020206, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #11 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #6 | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #7 | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=wrong_object | pairs=E #8 | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=carry_no_place | pairs=E | task | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=lost_object | pairs=E | init | [0.0, 0.8] | [0.181737012987013, 0.625] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=lost_object | pairs=E | task | [0.0, 0.8333333333333334] | [0.1851010101010101, 0.6363636363636364] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=other | pairs=E | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=other | pairs=E | task | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=stall | pairs=E | task | [0.0, 1.0] | [0.25, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=wrong_object | pairs=E | task | [0.6, 1.0] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=articulation_fail | pairs=E | init | [0.5, 0.5] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=articulation_fail | pairs=E | task | [0.5, 0.5] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=carry_no_place | pairs=E | init | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=carry_no_place | pairs=E | task | [0.6666666666666666, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=wrong_object | pairs=E | task | [0.8, 1.0] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=misplace | pairs=E | task | [0.3328125, 0.8] | [0.0, 0.7333333333333333] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=lost_object | pairs=E | init | [0.0, 0.4166666666666667] | [0.08333333333333333, 0.5789473684210527] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=lost_object | pairs=E | task | [0.0, 0.36363636363636365] | [0.10526315789473684, 0.5333333333333333] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=stall | pairs=E | task | [0.0, 1.0] | [0.25, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=misplace | pairs=E | task | [0.3328125, 0.8] | [0.0, 0.7333333333333333] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=carry_no_place | pairs=E | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=carry_no_place | pairs=E | task | [0.5, 0.8333333333333334] | [0.0, 0.6666666666666666] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=lost_object | pairs=E | init | [0.0, 0.8571428571428571] | [0.125, 0.6] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=other | pairs=E | task | [0.5, 0.5] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=wrong_object | pairs=E | task | [0.2, 1.0] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=other | pairs=E | init | [0.3333333333333333, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=other | pairs=E | task | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=stall | pairs=E | task | [0.0, 0.8333333333333334] | [0.25, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=wrong_object | pairs=E | task | [0.2, 1.0] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=carry_no_place | pairs=E | init | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=undone | pairs=E | task | [0.5384615384615384, 1.0] | [0.0, 0.5454545454545454] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=articulation_fail | pairs=E | init | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=carry_no_place | pairs=E | init | [0.6666666666666666, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=carry_no_place | pairs=E | task | [0.8333333333333334, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=other | pairs=E | task | [0.5, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=carry_no_place | pairs=E | init | [0.2, 0.8333333333333334] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=carry_no_place | pairs=E | task | [0.5, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=stall | pairs=E | task | [0.0, 1.0] | [0.25, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=undone | pairs=E | task | [0.39285714285714285, 0.875] | [0.0, 0.47619047619047616] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=carry_no_place | pairs=E | init | [0.16666666666666666, 0.6666666666666666] | [0.0, 0.8] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=carry_no_place | pairs=E | task | [0.3333333333333333, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.4, 0.875] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [1.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=50 steps | fail_type=carry_no_place | pairs=E | init | [0.3076923076923077, 0.9230769230769231] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=50 steps | fail_type=carry_no_place | pairs=E | task | [0.25, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=carry_no_place | pairs=E | init | [0.12465277777777779, 0.8825163398692801] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=stall | pairs=E | init | [0.0, 1.0] | [0.5, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=stall | pairs=E | task | [0.0, 1.0] | [0.75, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.10 | fail_type=carry_no_place | pairs=E | init | [0.3076923076923077, 0.9230769230769231] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.10 | fail_type=carry_no_place | pairs=E | task | [0.25, 1.0] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=carry_no_place | pairs=E | init | [0.45454545454545453, 0.9230769230769231] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=carry_no_place | pairs=E | task | [0.5, 0.8333333333333334] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=carry_no_place | pairs=E | init | [0.17622549019607844, 0.7272727272727273] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.4443333333333333, 0.875] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=wrong_object | pairs=E | task | [0.5, 0.6] | [0.0, 0.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=articulation_fail | pairs=E | init | [0.0, 0.5] | [0.5, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=articulation_fail | pairs=E | task | [0.0, 0.5] | [0.5, 0.75] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=carry_no_place | pairs=E | init | [0.2, 0.7334210526315784] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.5184865900383141, 0.9285714285714286] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=other | pairs=E | task | [0.5, 0.75] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=articulation_fail | pairs=E | task | [0.0, 1.0] | [0.3333333333333333, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=carry_no_place | pairs=E | init | [0.07692307692307693, 0.637121212121208] | [0.0, 0.8] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=lost_object | pairs=E | init | [0.0, 1.0] | [0.35714285714285715, 0.9333333333333333] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=other | pairs=E | task | [0.5, 0.6666666666666666] | [0.0, 1.0] |
| rep_pi05 | campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=wrong_object | pairs=E | init | [0.0, 1.0] | [0.5, 0.5] |
| rep_pi05 | campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | pearson | [-0.1774176110513782, -0.055694961220763575] | [-0.12201892204699094, 0.22782790212405193] |
| rep_pi05 | campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | spearman | [-0.22350015508242124, -0.06654108591169239] | [-0.12281732283541322, 0.5414204115062898] |
| rep_pi05 | campaign_P2_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | pearson | [-0.29682015094361575, 0.14039777094029382] | [-0.41991846779411285, -0.10144794009563025] |
| rep_pi05 | campaign_P2_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | spearman | [-0.29064203985625603, 0.16889229574284323] | [-0.42519487474741846, -0.04847858335582083] |
| rep_pi05 | campaign_P2_correlation.csv | task=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | spearman | [0.010262318117069931, 0.5476010242200632] | [-0.08623609237526926, 0.5117375574862758] |
| rep_pi05 | campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | pearson | [-0.24424612766456263, 0.3139437647263627] | [-0.3598304541831236, -0.15698291813518547] |
| rep_pi05 | campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | spearman | [-0.25613347172471695, 0.3220665177330785] | [-0.36478371403614823, -0.16791252361607342] |
| rep_pi05 | campaign_P2_correlation.csv | task=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | pearson | [-0.21123208888878361, -0.013386837322296284] | [-0.13645201074164792, 0.31866017617140535] |
| rep_pi05 | campaign_P4_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | pearson | [-0.21614339358473283, 0.43696786290953304] | [0.21153282137037066, 0.6537424564321763] |
| rep_pi05 | campaign_P4_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | spearman | [-0.2155382404557255, 0.37041135274069714] | [0.23832727302357962, 0.6382389336356624] |
| rep_pi05 | campaign_P4_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | pearson | [-0.10241136561810334, 0.3182339982427882] | [0.0074294791437902385, 0.44328663954416897] |
| rep_pi05 | campaign_P4_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | spearman | [-0.12364453747423727, 0.31740667010384377] | [0.006625494751981183, 0.44226430934044025] |
| rep_pi05 | campaign_P4_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | pearson | [0.11090976634572662, 0.3249298409507079] | [-0.2864371214845973, 0.2154562472058231] |
| rep_pi05 | campaign_P4_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | spearman | [0.11727700941559524, 0.348947325811821] | [-0.3105444964796734, 0.24068714421598703] |
| rep_pi05 | campaign_P4_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | pearson | [-0.14859296469325503, 0.23560101873334258] | [-0.1806500487186182, -0.02907237779448107] |
| rep_pi05 | campaign_P4_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | spearman | [-0.20236218768597955, 0.2511689124498022] | [-0.23108786379235283, -0.053148829719654817] |
| rep_pi05 | campaign_P4_correlation.csv | task=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | pearson | [-0.058152483057634534, 0.31794047000579645] | [0.0627493091808142, 0.36334223248036257] |
| rep_pi05 | campaign_P4_correlation.csv | task=pooled | pearson_centred | [-0.021461642211017873, 0.1409340274066017] | [0.023231045306140004, 0.19176945320759858] |
| rep_pi05 | campaign_P4_correlation.csv | task=pooled | spearman | [-0.008715590377915493, 0.1497462780992814] | [0.046886690458719, 0.21074502067417775] |
| rep_decomp | decomp_pi0.csv | policy=pi0 | detector=stac_single | stat=deterministic | contrast=e-d | label=(e)-(d) #2 | init | [-0.8182978017238842, 9.721260695936127] | [0.5229791106244284, 10.733878612667239] |
| rep_decomp | decomp_pi0.csv | policy=pi0 | detector=tce | stat=deterministic | contrast=e-d | label=(e)-(d) #2 | init | [0.1585652270415747, 10.773953921766102] | [-0.8434063737246342, 9.678573572042513] |
| rep_decomp | decomp_pi0_per_task.csv | policy=pi0 | detector=stac_single | stat=deterministic | contrast=b | task=nom_long/KITCHEN_SCENE4_put_the_bla | init | [0.0, 30.76923076923077] | [11.11111111111111, 85.84821428571436] |
| rep_decomp | decomp_pi0_per_task.csv | policy=pi0 | detector=tce | stat=deterministic | contrast=b | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_ | init | [0.0, 71.42857142857143] | [46.10139860139861, 100.0] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble | contrast=e-d | label=(e)-(d) #2 | task | [-0.8992897649826137, 16.021744342811672] | [4.20465708258918, 17.485005014750392] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble_allfolds | contrast=e-d | label=(e)-(d) | task | [1.0724622595549496, 22.776525680797725] | [-1.2317798870080006, 22.80815258546317] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble_allfolds | contrast=f-b | label=(f)-(b) #2 | init | [-10.783113178475773, 0.06623476406925052] | [-11.549043004487451, -0.4461483508890409] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble_allfolds | contrast=f-b | label=(f)-(b) #2 | task | [-9.283284300764013, 0.17646369196018075] | [-9.348114449308813, -0.9571408941107664] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=e-d | label=(e)-(d) #2 | task | [-0.048683070257405564, 16.30380436773353] | [3.122564779744307, 16.74818176556286] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=f-b | label=(f)-(b) #2 | task | [-9.190761067842418, -0.7018857849279561] | [-7.878615770127029, 1.407467293396871] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean_allfolds | contrast=e-d | label=(e)-(d) | task | [0.4417019552494861, 22.484195105217356] | [-0.7599816958663418, 22.614633819051964] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_ensemble | contrast=e-d | label=(e)-(d) | task | [-0.6879233067104383, 23.48431769715648] | [0.613071384029707, 26.51517576538488] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_ensemble | contrast=f-b | label=(f)-(b) #2 | task | [-11.106475289092907, -0.9448154065240713] | [-11.556270700810108, 3.450434059396332] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_ensemble_allfolds | contrast=e-d | label=(e)-(d) | task | [-0.5818778119013469, 25.29390980903378] | [0.11356033415873723, 26.118259403156564] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_ensemble_allfolds | contrast=f-b | label=(f)-(b) #2 | task | [-9.664978060608314, -1.8928257685383136] | [-10.53853694071959, 0.13141186615917394] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_mean | contrast=e-d | label=(e)-(d) | task | [-1.0462325364746692, 22.753481838907707] | [2.52181430792175, 25.986861309515934] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_mean | contrast=f-b | label=(f)-(b) #2 | task | [-11.615227432681026, -0.204940357856321] | [-9.474309398601998, 2.2170507639640107] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_mean_allfolds | contrast=e-d | label=(e)-(d) #2 | task | [-0.6753198793108179, 18.57218833452774] | [0.2756911051128251, 18.4632823119022] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_mean_allfolds | contrast=e-d | label=(e)-(d) | task | [-1.4066479505644602, 24.185787996526784] | [0.3153560524749424, 24.335564109710997] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_ensemble_allfolds | contrast=e-d | label=(e)-(d) | task | [-13.245475136571388, -5.0247310500899065] | [-7.483012661640644, 6.138220807038418] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_ensemble_allfolds | contrast=f-b | label=(f)-(b) #2 | task | [-8.936468218978295, 2.8899990494562138] | [-8.694113377374123, -0.230006191523896] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_ensemble_allfolds | contrast=f-b | label=(f)-(b) | task | [0.46098983675558897, 4.646363471797373] | [-2.7116715488530714, 6.408343819831341] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_mean_allfolds | contrast=e-d | label=(e)-(d) | task | [-8.722623954921492, -2.1141767111423313] | [-7.1344113641336095, 1.4747587734803993] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_mean_allfolds | contrast=f-b | label=(f)-(b) | task | [0.02453308067265017, 2.378291541524058] | [-0.9731498360357727, 6.0867842285921165] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_a_M5-plan | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) | task | [0.45311498290507324, 5.82732878088581] | [-1.0160640503724414, 5.253423917775633] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_a_SH_M4w | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) | task | [-3.8799961637665916, -0.7804027363047544] | [-4.2156852539834535, 0.18759345708722736] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_M1+plan | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) | init | [0.08948817742271055, 8.46387036921455] | [-0.15071326893152426, 8.284030248982365] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_M2 | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) | init | [0.4353380564045015, 8.935406553255019] | [-0.6738523943297342, 8.150752538655096] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_M2 | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) | task | [0.4659096116183337, 6.30696855310236] | [-1.1010407721574487, 5.556476023706165] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_M5 | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) #2 | init | [-0.17319597589709912, 8.13312660972171] | [0.1017315780489095, 9.121965250225543] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_M5-plan | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) #2 | task | [-0.8879042559602525, 8.377298727953814] | [0.2568527822366418, 7.960703528114464] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_M5-plan | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) | task | [-0.6959083435091419, 6.037039297265614] | [0.04094633950205068, 5.479442474927842] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_SH_M4w | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) #2 | task | [-2.399198893814553, 0.3094512740540488] | [-2.1886003040535322, -0.13146181474807767] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=pre_b_SH_M5-plan | stat=fold_seed_mean | contrast=f-b | label=(f)-(b) | task | [-4.28423575149795, -0.6556986577665279] | [-3.697906255249777, 0.05517555204693073] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_lstm | stat=seed_ensemble_allfolds | contrast=e-d | label=(e)-(d) | task | [-2.738505736387756, 21.902853274065524] | [4.996354137287962, 24.29463803721525] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_lstm | stat=seed_mean_allfolds | contrast=e-d | label=(e)-(d) | task | [-1.297908634173166, 20.82424965083326] | [4.025969229961065, 23.219360449385725] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_lstm | stat=seed_mean_allfolds | contrast=f-b | label=(f)-(b) #2 | task | [-11.800550153993411, -2.039877479197827] | [-9.951121809573477, 0.04050613966202265] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_ensemble_allfolds | contrast=e-d | label=(e)-(d) | task | [-2.7434123664539976, 21.89813995215272] | [4.99515033244191, 24.29463803721525] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_mean_allfolds | contrast=e-d | label=(e)-(d) | task | [-1.3021247958588964, 20.823300010890637] | [4.031997823057368, 23.22525769370283] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_mean_allfolds | contrast=f-b | label=(f)-(b) #2 | task | [-11.803890799656626, -2.0856822734904155] | [-9.951121809573477, 0.061506099997837155] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_mean | contrast=f-b | label=(f)-(b) | task | [-7.478708974476921, -0.5873839979370107] | [-8.685025619687707, 3.4751015766669697] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_mean_allfolds | contrast=f-b | label=(f)-(b) | task | [-9.170498412243344, -1.5170781652502356] | [-7.920012739935572, 2.919087659746875] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=stac_energy | stat=deterministic | contrast=e-d | label=(e)-(d) #2 | task | [-0.0381775558645944, 12.99344297033221] | [0.19788024565087106, 13.726890383685994] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=stac_single | stat=deterministic_probe_fold_pairs | contrast=e-d | label=(e)-(d) #2 | init | [0.1559626984580571, 14.338061493772337] | [-0.10890681854595961, 14.803309328434603] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=tce | stat=deterministic | contrast=e-d | label=(e)-(d) #2 | init | [-0.1430644000466113, 12.181309120514303] | [0.24949938577348865, 12.42081621246146] |
| rep_decomp | decomp_smolvla.csv | policy=smolvla | detector=tce | stat=deterministic_probe_fold_pairs | contrast=e-d | label=(e)-(d) | task | [0.17129088186137675, 21.27236028493357] | [-1.036151367464947, 22.36755754583202] |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | disagree_same_seed_init | [0.0, 0.1] | [0.006666666666666666, 0.07333333333333333] |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_cross_same_seed_init | [-0.05263157894736843, -0.0101010101010101] | [-0.01694915254237289, 0.48630136986301364] |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | icc_cross_same_seed_init | [0.025341130604288494, 0.6326314616755779] | [-0.0069366748713358736, 0.4630369310095956] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | icc_cross_same_seed_init | [-0.03951984548999477, 0.5164835164835165] | [0.13896014377209076, 0.4925714285714285] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | icc_cross_same_seed_init | [-0.1363636363636364, 0.4057724957555179] | [0.10064896240106704, 0.47718843558693413] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | icc_cross_same_seed_init | [-0.11111111111111106, 0.6677740863787375] | [0.004865103936311346, 0.6090614994609823] |
| perturb_rep | D2_cross.csv | scope=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | icc_cross_same_seed_init | [-0.1284722222222222, 0.4486549742847952] | [0.04990953859232609, 0.4318253959093217] |
| perturb_rep | D2_cross.csv | scope=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | disagree_same_seed_init | [0.0, 0.14] | [0.06666666666666667, 0.21333333333333332] |

### 5b. Sign of a difference reverses (3)

| dir | file | row | column | before | after |
|---|---|---|---|---|---|
| replan | S4_cross_setting.csv | scope=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | disagree_same_minus_among | -0.01067 | +0.002667 |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_cross_diff_seed | -0.005961 | +0.5076 |
| perturb_rep | D2_cross.csv | scope=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | icc_diff_seed_minus_among | -0.3603 | +0.1532 |

## 6. How S-F was run

- `logs/gpu0_rerun/g0b_rebuild_S-F.log`:
  - [2026-11-21 13:55:15] g0b_rebuild S-F mode=real overlay=<AUDIT_ROOT>/scratch/g0b/out/real_S-F/root
  - git checkpoint: 214d7a5
  - [2026-11-21 13:56:24] F01 rc=1 (42 s) log <AUDIT_ROOT>/logs/gpu0_rerun/g0b_step_S-F_F01.log
  - [2026-11-21 13:56:26] g0b_rebuild S-F done: failed steps 1; comparison <AUDIT_ROOT>/results/gpu0_rerun/compare_S-F.md
  - [2026-11-21 13:59:16] g0b_rebuild S-F mode=real overlay=<AUDIT_ROOT>/scratch/g0b/out/real_S-F/root
  - git checkpoint: 548d6e3
  - [2026-11-21 14:01:04] F01 rc=0 (82 s) log <AUDIT_ROOT>/logs/gpu0_rerun/g0b_step_S-F_F01.log
  - [2026-11-21 14:01:04] F02 rc=0 (0 s) log <AUDIT_ROOT>/logs/gpu0_rerun/g0b_step_S-F_F02.log
  - [2026-11-21 14:04:37] F03 rc=0 (213 s) log <AUDIT_ROOT>/logs/gpu0_rerun/g0b_step_S-F_F03.log
  - [2026-11-21 14:04:41] g0b_rebuild S-F done: failed steps 0; comparison <AUDIT_ROOT>/results/gpu0_rerun/compare_S-F.md
