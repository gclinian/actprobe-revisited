# Harness verification of the own-rollout screening harness ([exp-E3], scripts/e3_verify.py)

Reference: <AUDIT_ROOT> = the run directory after the G0B rebuild (results/own: stage: S-C1   mode: real   finished: 2026-11-20 11:22:21   failed steps: 0; results/rep: stage: S-B   mode: real   finished: 2026-11-20 07:31:52   failed steps: 0), in which the real own-audit / replicate pipelines ran on the valid sets. Store: cache/e3 (scripts/e3_features.py). Tolerance for 'equal': |diff| <= 1e-9 (points of AUROC x 100).

**V1 features.** Campaign 1: 4000 episodes vs REF audit_calls.npz, max |diff| tce 0.0e+00, stac_energy 0.0e+00, samp_var 0.0e+00, stac_multi 0.0e+00, acm 0.0e+00, instr_gap 0.0e+00. Campaign 2: 2000 episodes vs REF results/rep/calls.npz, max |diff| tce 0.0e+00, stac_energy 0.0e+00, samp_var 0.0e+00, stac_multi 0.0e+00, acm 0.0e+00, instr_gap 0.0e+00.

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
| libero_spatial | seen | stac_single | q025 | same-task at-risk | 62.1901 | 62.1901 | 1936 | 1936.0 | yes |
| libero_spatial | seen | stac_single | q025 | pooled (paper) | 80.1888 | 80.1888 | 33572 | 33572 | yes |
| libero_spatial | seen | stac_single | q050 | same-task at-risk | 80.6851 | 80.6851 | 1372 | 1372.0 | yes |
| libero_spatial | seen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 1936 | 1936.0 | yes |
| libero_spatial | seen | task_prior | q025 | pooled (paper) | 84.8505 | 84.8505 | 33572 | 33572 | yes |
| libero_spatial | seen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 1372 | 1372.0 | yes |
| libero_spatial | unseen | stac_single | q025 | same-task at-risk | 62.6331 | 62.6331 | 9768 | 9768.0 | yes |
| libero_spatial | unseen | stac_single | q025 | pooled (paper) | 72.0251 | 72.0251 | 27060 | 27060 | yes |
| libero_spatial | unseen | stac_single | q050 | same-task at-risk | 80.2082 | 80.2082 | 6917 | 6917.0 | yes |
| libero_spatial | unseen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 9768 | 9768.0 | yes |
| libero_spatial | unseen | task_prior | q025 | pooled (paper) | 50.0000 | 50.0000 | 27060 | 27060 | yes |
| libero_spatial | unseen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 6917 | 6917.0 | yes |
| libero_goal | seen | stac_single | q025 | same-task at-risk | 79.6794 | 79.6794 | 1934 | 1934.0 | yes |
| libero_goal | seen | stac_single | q025 | pooled (paper) | 83.0460 | 83.0460 | 21924 | 21924 | yes |
| libero_goal | seen | stac_single | q050 | same-task at-risk | 84.6304 | 84.6304 | 514 | 514.0 | yes |
| libero_goal | seen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 1934 | 1934.0 | yes |
| libero_goal | seen | task_prior | q025 | pooled (paper) | 74.8586 | 74.8586 | 21924 | 21924 | yes |
| libero_goal | seen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 514 | 514.0 | yes |
| libero_goal | unseen | stac_single | q025 | same-task at-risk | 79.7413 | 79.7413 | 9818 | 9818.0 | yes |
| libero_goal | unseen | stac_single | q025 | pooled (paper) | 80.5004 | 80.5004 | 20944 | 20944 | yes |
| libero_goal | unseen | stac_single | q050 | same-task at-risk | 84.1147 | 84.1147 | 2581 | 2581.0 | yes |
| libero_goal | unseen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 9818 | 9818.0 | yes |
| libero_goal | unseen | task_prior | q025 | pooled (paper) | 50.0000 | 50.0000 | 20944 | 20944 | yes |
| libero_goal | unseen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 2581 | 2581.0 | yes |
| libero_object | seen | stac_single | q025 | same-task at-risk | 78.1452 | 78.1452 | 1240 | 1240.0 | yes |
| libero_object | seen | stac_single | q025 | pooled (paper) | 76.3247 | 76.3247 | 12946 | 12946 | yes |
| libero_object | seen | stac_single | q050 | same-task at-risk | 97.7465 | 97.7465 | 710 | 710.0 | yes |
| libero_object | seen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 1240 | 1240.0 | yes |
| libero_object | seen | task_prior | q025 | pooled (paper) | 68.9248 | 68.9248 | 12946 | 12946 | yes |
| libero_object | seen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 710 | 710.0 | yes |
| libero_object | unseen | stac_single | q025 | same-task at-risk | 78.2463 | 78.2463 | 6284 | 6284.0 | yes |
| libero_object | unseen | stac_single | q025 | pooled (paper) | 75.1548 | 75.1548 | 12916 | 12916 | yes |
| libero_object | unseen | stac_single | q050 | same-task at-risk | 97.1315 | 97.1315 | 3521 | 3521.0 | yes |
| libero_object | unseen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 6284 | 6284.0 | yes |
| libero_object | unseen | task_prior | q025 | pooled (paper) | 50.0000 | 50.0000 | 12916 | 12916 | yes |
| libero_object | unseen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 3521 | 3521.0 | yes |
| all40 | seen | stac_single | q025 | same-task at-risk | 71.5465 | 71.5465 | 8600 | 8600.0 | yes |
| all40 | seen | stac_single | q025 | pooled (paper) | 80.4465 | 80.4465 | 472406 | 472406 | yes |
| all40 | seen | stac_single | q050 | same-task at-risk | 84.2977 | 84.2977 | 4770 | 4770.0 | yes |
| all40 | seen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 8600 | 8600.0 | yes |
| all40 | seen | task_prior | q025 | pooled (paper) | 82.0889 | 82.0889 | 472406 | 472406 | yes |
| all40 | seen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 4770 | 4770.0 | yes |
| all40 | unseen | stac_single | q025 | same-task at-risk | 71.6220 | 71.6220 | 43428 | 43428.0 | yes |
| all40 | unseen | stac_single | q025 | pooled (paper) | 79.4811 | 79.4811 | 451170 | 451170 | yes |
| all40 | unseen | stac_single | q050 | same-task at-risk | 84.3798 | 84.3798 | 23905 | 23905.0 | yes |
| all40 | unseen | task_prior | q025 | same-task at-risk | 50.0000 | 50.0000 | 43428 | 43428.0 | yes |
| all40 | unseen | task_prior | q025 | pooled (paper) | 50.0000 | 50.0000 | 451170 | 451170 | yes |
| all40 | unseen | task_prior | q050 | same-task at-risk | 50.0000 | 50.0000 | 23905 | 23905.0 | yes |

**V4 replicate set and matched pairs.** REF episode table 3000 LIBERO-10 episodes (store has 3000 of them); in_E disagreements: 0.

| window | harness share | pairs | scene interval | task interval | REF A4 csv share | pairs | scene interval | task interval | rep_analysis.pair_stats direct | pairs | equal (all) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| q=0.25 | 60.6723 | 1190 | [56.133, 64.996] | [54.072, 68.606] | 60.6723 | 1190 | [56.133, 64.996] | [54.072, 68.606] | 60.6723 | 1190 | yes |
| q=0.50 | 75.4601 | 815 | [70.750, 80.049] | [68.041, 83.292] | 75.4601 | 815 | [70.750, 80.049] | [68.041, 83.292] | 75.4601 | 815 | yes |

**V5 scene decomposition (STAC-Single; all current store data: 3000 LIBERO-10 episodes, 2750 in E, 250 of 500 scenes with an exact seed-1 twin) — harness vs rep_decomp.Decomp called on the same data.**

| q | contrast | harness | rep_decomp | pairs harness | pairs rep_decomp | scene interval harness | rep_decomp | task interval harness | rep_decomp | equal |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.25 | a | 70.8759 | 70.8759 | 138782 | 138782 | [66.939, 74.481] | [66.939, 74.481] | [61.879, 80.565] | [61.879, 80.565] | yes |
| 0.25 | b | 60.6723 | 60.6723 | 1190 | 1190 | [56.133, 64.996] | [56.133, 64.996] | [54.072, 68.606] | [54.072, 68.606] | yes |
| 0.25 | c | 70.9642 | 70.9642 | 137592 | 137592 | [67.017, 74.583] | [67.017, 74.583] | [61.932, 80.649] | [61.932, 80.649] | yes |
| 0.50 | a | 84.2569 | 84.2569 | 83446 | 83446 | [81.230, 87.110] | [81.230, 87.110] | [72.452, 93.010] | [72.452, 93.010] | yes |
| 0.50 | b | 75.4601 | 75.4601 | 815 | 815 | [70.750, 80.049] | [70.750, 80.049] | [68.041, 83.292] | [68.041, 83.292] | yes |
| 0.50 | c | 84.3436 | 84.3436 | 82631 | 82631 | [81.305, 87.209] | [81.305, 87.209] | [72.487, 93.099] | [72.487, 93.099] | yes |

(45 s)
