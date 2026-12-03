# Stage S-B: headline numbers made final (SmolVLA LIBERO-10 replicates, results/rep)

before = `<AUDIT_ROOT>/results_before_gpu0_rerun`, after = `<AUDIT_ROOT>/results` (stage S-B, 2026-11-20 07:33, `scripts/g0b_headline_SB.py`). AUROC / share x100; [init] = bootstrap over scenes within task, [task] = over tasks. 'changed (DR1)' = differs at the precision printed in the draft (ICC 2 decimals, replicate reference integers, matched pairs 1 decimal, counts exact).

| quantity | before | after | changed (DR1) |
|---|---|---|---|
| B3 within-scene outcome correlation (pooled pairwise ICC, exact replicates E) [init] [task] | 0.479 [0.415, 0.529] [task [0.412, 0.556]] (500 scenes, 2750 eps, 903 fail) | 0.479 [0.414, 0.529] [task [0.413, 0.556]] (500 scenes, 2750 eps, 902 fail) | no |
| B3 replicate reference, m = 1 other rollouts, AUROC % | 74.0 [70.8, 76.5] [task [69.4, 78.7]] (138761 pairs) | 74.0 [70.8, 76.5] [task [69.4, 78.7]] (138782 pairs) | no |
| B3 replicate reference, m = 2 other rollouts, AUROC % | 80.2 [76.7, 82.5] [task [75.3, 85.1]] (138761 pairs) | 80.2 [76.7, 82.5] [task [75.3, 85.1]] (138782 pairs) | no |
| B3 replicate reference, m = 3 other rollouts, AUROC % | 83.0 [79.6, 85.3] [task [78.1, 87.9]] (138761 pairs) | 83.1 [79.6, 85.3] [task [78.1, 87.9]] (138782 pairs) | no |
| B3 replicate reference, m = 4 other rollouts, AUROC % | 84.6 [81.1, 86.7] [task [79.8, 89.4]] (138761 pairs) | 84.6 [81.1, 86.7] [task [79.8, 89.4]] (138782 pairs) | no |
| B2 matched pairs, STAC-Single, q = 0.25, share % | 60.5 [56.0, 64.8] [task [53.8, 68.5]] (1190 pairs / 188 scenes) | 60.7 [56.1, 65.0] [task [54.1, 68.6]] (1190 pairs / 188 scenes) | **yes** |
| B2 matched pairs, STAC-Single, q = 0.50, share % | 74.7 [70.0, 79.3] [task [66.4, 83.2]] (815 pairs / 151 scenes) | 75.5 [70.8, 80.0] [task [68.0, 83.3]] (815 pairs / 151 scenes) | **yes** |
| set size: episodes in E (exact replicates) | 2750 | 2750 | no |
| set size: failures in E | 903 | 902 | **yes** |
| set size: scenes | 500 | 500 | no |
| set size: scenes never failing | 244 | 244 | no |
| set size: scenes mixed | 188 | 188 | no |
| set size: scenes always failing | 68 | 68 | no |
| set size: campaign-1 LIBERO-10 episodes (seeds 0, 1) | 1000 | 1000 | no |
| set size: campaign-1 LIBERO-10 failures | 313 | 312 | **yes** |
| set size: campaign-2 episodes (seeds 2-5) | 2000 | 2000 | no |
| set size: campaign-2 failures | 644 | 644 | no |

## Registered prediction G3 (parts readable after S-B)

- within-scene ICC in 0.45-0.51: after 0.479 -> holds
- STAC-Single matched pairs q = .25 in 58.5-62.5: after 60.7 -> holds
- same-task minus within-scene AUROC of STAC-Single (rep_decomp) and the verdicts Q4-Q21, Q23, Q25, Q26: not readable before stage S-C2 (rep_decomp) and the verdict re-examination.

## Other DR1 checks on results/rep

- Order of the detectors on matched pairs, q = 0.25 (by share): before stac_energy 62.1, stac_single 60.5, tce 56.5, samp_var 54.6, samp_var_cum 51.9; after stac_energy 61.8, stac_single 60.7, tce 56.7, samp_var 54.1, samp_var_cum 51.8; reversed pairs: none.
- Order of the detectors on matched pairs, q = 0.50 (by share): before stac_energy 77.8, stac_single 74.7, tce 67.1, samp_var_cum 65.8, samp_var 65.0; after stac_energy 78.2, stac_single 75.5, tce 67.6, samp_var_cum 66.0, samp_var 64.4; reversed pairs: none.
