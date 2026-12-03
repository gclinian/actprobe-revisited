PARTIAL DATA — 4032 of 6000 keys

# Harness verification of the own-rollout screening harness ([exp-E3], scripts/e3_verify.py)

Reference: <AUDIT_ROOT>/scratch/g0b/out/dry4/root = G0B overlay root in which the real own-audit / replicate pipelines ran on the valid sets (overlay info: 2026-11-20 03:02:02, mode dry). Store: cache/e3 (scripts/e3_features.py). Tolerance for 'equal': |diff| <= 1e-9 (points of AUROC x 100).

**V1 features.** Campaign 1: 2600 episodes vs REF audit_calls.npz, max |diff| tce 0.0e+00, stac_energy 0.0e+00, samp_var 0.0e+00, stac_multi 0.0e+00, acm 0.0e+00, instr_gap 0.0e+00. Campaign 2: 1024 episodes vs REF results/rep/calls.npz, max |diff| tce 0.0e+00, stac_energy 0.0e+00, samp_var 0.0e+00, stac_multi 0.0e+00, acm 0.0e+00, instr_gap 0.0e+00.

**V2 folds.** 40 of 40 own-audit fold files equal (train / val / test id lists) to REF's ownaudit_folds.py output.

**V3 same-task / pooled AUROC (cv_metrics.bench_rows on REF's ownaudit_baselines scores vs this harness).** 60 of 60 numbers equal (value and pair count).

| setting | protocol | detector | window | metric | harness | cv_metrics (REF) | pairs harness | pairs REF | equal |
|---|---|---|---|---|---|---|---|---|---|
| libero_10 | seen | stac_single | q025 | same-task at-risk | 69.8854 | 69.8854 | 3490 | 3490.0 | yes |
| libero_10 | seen | stac_single | q025 | pooled (paper) | 75.4114 | 75.4114 | 42902 | 42902 | yes |
| libero_10 | seen | stac_single | q050 | same-task at-risk | 82.1067 | 82.1067 | 2174 | 2174.0 | yes |
| libero_10 | seen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 3490 | 3490.0 | yes |
| libero_10 | seen | task_prior | q025 | pooled (paper) | 76.0594 | 76.0594 | 42902 | 42902 | yes |
| libero_10 | seen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 2174 | 2174.0 | yes |
| libero_10 | unseen | stac_single | q025 | same-task at-risk | 69.7118 | 69.7118 | 17558 | 17558.0 | yes |
| libero_10 | unseen | stac_single | q025 | pooled (paper) | 70.4325 | 70.4325 | 38566 | 38566 | yes |
| libero_10 | unseen | stac_single | q050 | same-task at-risk | 82.9690 | 82.9690 | 10886 | 10886.0 | yes |
| libero_10 | unseen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 17558 | 17558.0 | yes |
| libero_10 | unseen | task_prior | q025 | pooled (paper) | 50.0000 | 50.0000 | 38566 | 38566 | yes |
| libero_10 | unseen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 10886 | 10886.0 | yes |
| libero_spatial | seen | stac_single | q025 | same-task at-risk | 59.8272 | 59.8272 | 463 | 463.0 | yes |
| libero_spatial | seen | stac_single | q025 | pooled (paper) | 81.4440 | 81.4440 | 8407 | 8407 | yes |
| libero_spatial | seen | stac_single | q050 | same-task at-risk | 81.8750 | 81.8750 | 320 | 320.0 | yes |
| libero_spatial | seen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 463 | 463.0 | yes |
| libero_spatial | seen | task_prior | q025 | pooled (paper) | 87.3141 | 87.3141 | 8407 | 8407 | yes |
| libero_spatial | seen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 320 | 320.0 | yes |
| libero_spatial | unseen | stac_single | q025 | same-task at-risk | 58.7495 | 58.7495 | 2463 | 2463.0 | yes |
| libero_spatial | unseen | stac_single | q025 | pooled (paper) | 71.6016 | 71.6016 | 6687 | 6687 | yes |
| libero_spatial | unseen | stac_single | q050 | same-task at-risk | 82.1196 | 82.1196 | 1689 | 1689.0 | yes |
| libero_spatial | unseen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 2463 | 2463.0 | yes |
| libero_spatial | unseen | task_prior | q025 | pooled (paper) | 50.0000 | 50.0000 | 6687 | 6687 | yes |
| libero_spatial | unseen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 1689 | 1689.0 | yes |
| libero_goal | seen | stac_single | q025 | same-task at-risk | 75.1004 | 75.1004 | 498 | 498.0 | yes |
| libero_goal | seen | stac_single | q025 | pooled (paper) | 83.3809 | 83.3809 | 5602 | 5602 | yes |
| libero_goal | seen | stac_single | q050 | same-task at-risk | 73.5294 | 73.5294 | 68 | 68.0 | yes |
| libero_goal | seen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 498 | 498.0 | yes |
| libero_goal | seen | task_prior | q025 | pooled (paper) | 71.8672 | 71.8672 | 5602 | 5602 | yes |
| libero_goal | seen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 68 | 68.0 | yes |
| libero_goal | unseen | stac_single | q025 | same-task at-risk | 76.3566 | 76.3566 | 2580 | 2580.0 | yes |
| libero_goal | unseen | stac_single | q025 | pooled (paper) | 80.4746 | 80.4746 | 5352 | 5352 | yes |
| libero_goal | unseen | stac_single | q050 | same-task at-risk | 73.0245 | 73.0245 | 367 | 367.0 | yes |
| libero_goal | unseen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 2580 | 2580.0 | yes |
| libero_goal | unseen | task_prior | q025 | pooled (paper) | 50.0000 | 50.0000 | 5352 | 5352 | yes |
| libero_goal | unseen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 367 | 367.0 | yes |
| libero_object | seen | stac_single | q025 | same-task at-risk | 81.1075 | 81.1075 | 307 | 307.0 | yes |
| libero_object | seen | stac_single | q025 | pooled (paper) | 78.9507 | 78.9507 | 3145 | 3145 | yes |
| libero_object | seen | stac_single | q050 | same-task at-risk | 100.0000 | 100.0000 | 130 | 130.0 | yes |
| libero_object | seen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 307 | 307.0 | yes |
| libero_object | seen | task_prior | q025 | pooled (paper) | 65.2941 | 65.2941 | 3145 | 3145 | yes |
| libero_object | seen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 130 | 130.0 | yes |
| libero_object | unseen | stac_single | q025 | same-task at-risk | 81.5198 | 81.5198 | 1645 | 1645.0 | yes |
| libero_object | unseen | stac_single | q025 | pooled (paper) | 79.8496 | 79.8496 | 3325 | 3325 | yes |
| libero_object | unseen | stac_single | q050 | same-task at-risk | 99.0463 | 99.0463 | 734 | 734.0 | yes |
| libero_object | unseen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 1645 | 1645.0 | yes |
| libero_object | unseen | task_prior | q025 | pooled (paper) | 50.0000 | 50.0000 | 3325 | 3325 | yes |
| libero_object | unseen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 734 | 734.0 | yes |
| all40 | seen | stac_single | q025 | same-task at-risk | 70.1765 | 70.1765 | 4758 | 4758.0 | yes |
| all40 | seen | stac_single | q025 | pooled (paper) | 81.6716 | 81.6716 | 209478 | 209478 | yes |
| all40 | seen | stac_single | q050 | same-task at-risk | 82.7266 | 82.7266 | 2692 | 2692.0 | yes |
| all40 | seen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 4758 | 4758.0 | yes |
| all40 | seen | task_prior | q025 | pooled (paper) | 82.4187 | 82.4187 | 209478 | 209478 | yes |
| all40 | seen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 2692 | 2692.0 | yes |
| all40 | unseen | stac_single | q025 | same-task at-risk | 70.1064 | 70.1064 | 24246 | 24246.0 | yes |
| all40 | unseen | stac_single | q025 | pooled (paper) | 80.0112 | 80.0112 | 196630 | 196630 | yes |
| all40 | unseen | stac_single | q050 | same-task at-risk | 83.4601 | 83.4601 | 13676 | 13676.0 | yes |
| all40 | unseen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 24246 | 24246.0 | yes |
| all40 | unseen | task_prior | q025 | pooled (paper) | 50.0000 | 50.0000 | 196630 | 196630 | yes |
| all40 | unseen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 13676 | 13676.0 | yes |

**V4 replicate set and matched pairs.** REF episode table 2024 LIBERO-10 episodes (store has 2024 of them); in_E disagreements: 0.

| window | harness share | pairs | scene interval | task interval | REF A4 csv share | pairs | scene interval | task interval | rep_analysis.pair_stats direct | pairs | equal (all) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| q=0.25 | 62.5668 | 561 | [56.673, 68.537] | [56.307, 70.869] | 62.5668 | 561 | [56.673, 68.537] | [56.307, 70.869] | 62.5668 | 561 | yes |
| q=0.50 | 74.0642 | 374 | [68.079, 79.715] | [66.664, 81.959] | 74.0642 | 374 | [68.079, 79.715] | [66.664, 81.959] | 74.0642 | 374 | yes |

**V5 scene decomposition (STAC-Single; all current store data: 2432 LIBERO-10 episodes, 2182 in E, 250 of 500 scenes with an exact seed-1 twin) — harness vs rep_decomp.Decomp called on the same data.**

| q | contrast | harness | rep_decomp | pairs harness | pairs rep_decomp | scene interval harness | rep_decomp | task interval harness | rep_decomp | equal |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.25 | a | 69.8024 | 69.8024 | 93865 | 93865 | [65.853, 73.653] | [65.853, 73.653] | [61.045, 80.391] | [61.045, 80.391] | yes |
| 0.25 | b | 60.7399 | 60.7399 | 838 | 838 | [55.652, 65.870] | [55.652, 65.870] | [53.929, 69.605] | [53.929, 69.605] | yes |
| 0.25 | c | 69.8840 | 69.8840 | 93027 | 93027 | [65.915, 73.752] | [65.915, 73.752] | [61.117, 80.488] | [61.117, 80.488] | yes |
| 0.50 | a | 84.0381 | 84.0381 | 54436 | 54436 | [81.103, 86.926] | [81.103, 86.926] | [71.691, 92.542] | [71.691, 92.542] | yes |
| 0.50 | b | 72.9730 | 72.9730 | 555 | 555 | [67.187, 78.329] | [67.187, 78.329] | [66.102, 80.706] | [66.102, 80.706] | yes |
| 0.50 | c | 84.1521 | 84.1521 | 53881 | 53881 | [81.206, 87.028] | [81.206, 87.028] | [71.702, 92.653] | [71.702, 92.653] | yes |

(30 s)
