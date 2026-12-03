# Comparison after stage S-C3 (real) with the snapshot results_before_gpu0_rerun/

Built 2026-11-21 07:14:57 by scripts/g0b_rebuild.sh; commit ce085f4; failed steps 0; steps: C40

## `<AUDIT_ROOT>/results/rep_probes_sweep` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/rep_probes_sweep`

Directory summary: 9 files on both sides, 2207 numeric cells compared, 1358 different in 6 files, largest absolute difference 188; only after: 0, only before: 0.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| validation_metrics.csv | 780 | 557 | 188 | 0 / 0 |
| summary.md | 795 | 484 | 156 | 4 / 4 |
| transparency_test_all_configs.csv | 264 | 225 | 136 | 0 / 0 |
| selection.json | 78 | 61 | 2 | 0 / 0 |
| repro.csv | 36 | 24 | 0.0391779 | 0 / 0 |
| selection.csv | 14 | 7 | 0.0356326 | 22 / 22 |
| jobs_sweep.json | 180 | 0 | 0 | 0 / 0 |
| jobs_test.json | 60 | 0 | 0 | 0 / 0 |
| test_results.csv | 0 | 0 | 0 | 434 / 434 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| repro.csv | window=q=0.25 | detector=safe_mlp | task_lo | 0.550507 | 0.511329 | -0.0391779 |
| repro.csv | window=q=0.50 | detector=safe_mlp | task_hi | 0.847338 | 0.809201 | -0.0381376 |
| repro.csv | window=q=0.25 | detector=safe_mlp | init_hi | 0.639338 | 0.60858 | -0.0307584 |
| repro.csv | window=q=0.50 | detector=safe_mlp | share_mine | 0.733947 | 0.707362 | -0.0265849 |
| repro.csv | window=q=0.50 | detector=safe_mlp | share_ref | 0.733947 | 0.707362 | -0.0265849 |
| repro.csv | window=q=0.50 | detector=safe_mlp | init_hi | 0.775958 | 0.749504 | -0.0264542 |
| repro.csv | window=q=0.25 | detector=safe_mlp | share_mine | 0.59888 | 0.572549 | -0.0263305 |
| repro.csv | window=q=0.25 | detector=safe_mlp | share_ref | 0.59888 | 0.572549 | -0.0263305 |
| repro.csv | window=q=0.50 | detector=safe_mlp | init_lo | 0.689082 | 0.664463 | -0.0246191 |
| repro.csv | window=q=0.25 | detector=safe_mlp | init_lo | 0.561386 | 0.537327 | -0.0240593 |
| repro.csv | window=q=0.50 | detector=safe_mlp | task_lo | 0.625843 | 0.602853 | -0.0229903 |
| repro.csv | window=q=0.50 | detector=stac_single | task_lo | 0.664187 | 0.680412 | 0.0162254 |
| repro.csv | window=q=0.25 | detector=safe_mlp | task_hi | 0.659297 | 0.645046 | -0.0142507 |
| repro.csv | window=q=0.50 | detector=stac_single | init_lo | 0.699881 | 0.707504 | 0.00762327 |
| repro.csv | window=q=0.50 | detector=stac_single | share_mine | 0.747239 | 0.754601 | 0.00736196 |
| repro.csv | window=q=0.50 | detector=stac_single | share_ref | 0.747239 | 0.754601 | 0.00736196 |
| repro.csv | window=q=0.50 | detector=stac_single | init_hi | 0.793238 | 0.800493 | 0.00725456 |
| repro.csv | window=q=0.25 | detector=stac_single | task_lo | 0.537704 | 0.540718 | 0.00301415 |
| repro.csv | window=q=0.25 | detector=stac_single | share_mine | 0.605042 | 0.606723 | 0.00168067 |
| repro.csv | window=q=0.25 | detector=stac_single | share_ref | 0.605042 | 0.606723 | 0.00168067 |
| repro.csv | window=q=0.25 | detector=stac_single | init_hi | 0.648399 | 0.649957 | 0.00155735 |
| repro.csv | window=q=0.25 | detector=stac_single | init_lo | 0.559778 | 0.561329 | 0.00155133 |
| repro.csv | window=q=0.50 | detector=stac_single | task_hi | 0.831743 | 0.832922 | 0.00117914 |
| repro.csv | window=q=0.25 | detector=stac_single | task_hi | 0.685474 | 0.686063 | 0.000588611 |
| selection.csv | rule=S2 | level=per_fold | fold=seen_1 | config=lr1e-3_reg1e-2 | value | 0.650538 | 0.68617 | 0.0356326 |
| selection.csv | rule=S3 | level=per_fold | fold=seen_3 | config=lr1e-4_reg1e-3 | value | 0.901698 | 0.877718 | -0.0239794 |
| selection.csv | rule=S1 | level=per_fold | fold=seen_1 | config=lr1e-5_reg1e-1 | value | 0.717355 | 0.73594 | 0.0185846 |
| selection.csv | rule=S3 | level=per_fold | fold=seen_0 | config=lr1e-5_reg1e-3 | value | 0.849663 | 0.861033 | 0.0113694 |
| selection.csv | rule=S1 | level=global | fold=all | config=lr1e-5_reg1e-1 | value | 0.682515 | 0.68661 | 0.00409441 |
| selection.csv | rule=S3 | level=global | fold=all | config=lr1e-5_reg1e-3 | value | 0.881717 | 0.879797 | -0.00192032 |
| selection.csv | rule=S3 | level=per_fold | fold=seen_1 | config=lr1e-5_reg1e-3 | value | 0.879904 | 0.878782 | -0.00112179 |
| selection.json | selection.S2.per_fold.seen_2 | n_tied | 1 | 3 | 2 |
| selection.json | selection.S2.per_fold.seen_3 | n_tied | 3 | 1 | -2 |
| selection.json | selection.S2.per_fold.seen_2 | value | 0.670854 | 0.582474 | -0.08838 |
| selection.json | selection.S2.per_fold.seen_0 | value | 0.742718 | 0.658537 | -0.0841819 |
| selection.json | selection.S1.per_fold.seen_0 | value | 0.707846 | 0.760488 | 0.0526411 |
| selection.json | selection.S1.per_fold.seen_3 | value | 0.72996 | 0.687534 | -0.0424265 |
| selection.json | selection.S2.per_fold.seen_1 | value | 0.650538 | 0.68617 | 0.0356326 |
| selection.json | selection.S2.fold_means | lr1e-3_reg1e-1 | 0.620801 | 0.58612 | -0.0346813 |
| selection.json | selection.S1.fold_means | lr3e-4_reg1e-3 | 0.675134 | 0.640765 | -0.034369 |
| selection.json | selection.S1.fold_means | lr1e-4_reg1e-3 | 0.676861 | 0.643181 | -0.0336795 |
| selection.json | selection.S2.fold_means | lr1e-5_reg1e-3 | 0.627071 | 0.595343 | -0.0317279 |
| selection.json | selection.S2.fold_means | lr3e-4_reg1e-3 | 0.575793 | 0.547168 | -0.0286247 |
| selection.json | selection.S1.fold_means | lr3e-4_reg1e-2 | 0.674258 | 0.645782 | -0.0284759 |
| selection.json | selection.S3.per_fold.seen_3 | value | 0.901698 | 0.877718 | -0.0239794 |
| selection.json | selection.S2.fold_means | lr1e-3_reg1e-3 | 0.583885 | 0.560511 | -0.0233744 |
| selection.json | selection.S2.fold_means | lr1e-4_reg1e-2 | 0.595881 | 0.573494 | -0.022387 |
| selection.json | selection.S2.fold_means | lr1e-4_reg1e-1 | 0.607735 | 0.585952 | -0.0217827 |
| selection.json | selection.S1.fold_means | lr1e-4_reg1e-2 | 0.661432 | 0.640252 | -0.02118 |
| selection.json | selection.S2.fold_means | lr3e-4_reg1e-1 | 0.605562 | 0.584518 | -0.021044 |
| selection.json | selection.S2.fold_means | lr1e-3_reg1e-2 | 0.613507 | 0.593028 | -0.0204789 |
| selection.json | selection.S1.per_fold.seen_1 | value | 0.717355 | 0.73594 | 0.0185846 |
| selection.json | selection.S2 | global_value | 0.627071 | 0.608627 | -0.0184438 |
| selection.json | selection.S2.fold_means | lr1e-5_reg1e-2 | 0.625411 | 0.607441 | -0.0179698 |
| selection.json | selection.S1.per_fold.seen_4 | value | 0.724209 | 0.741451 | 0.0172425 |
| selection.json | selection.S2.per_fold.seen_4 | value | 0.631313 | 0.614583 | -0.0167298 |
| selection.json | selection.S2.fold_means | lr1e-5_reg1e-1 | 0.624083 | 0.608627 | -0.0154562 |
| selection.json | selection.S2.fold_means | lr1e-4_reg1e-3 | 0.589668 | 0.575229 | -0.0144384 |
| selection.json | selection.S1.fold_means | lr1e-3_reg1e-1 | 0.663912 | 0.649977 | -0.0139355 |
| selection.json | selection.S1.fold_means | lr1e-4_reg1e-1 | 0.637721 | 0.651485 | 0.0137638 |
| selection.json | selection.S1.fold_means | lr1e-5_reg1e-3 | 0.661069 | 0.67462 | 0.0135518 |
| selection.json | selection.S2.fold_means | lr3e-4_reg1e-2 | 0.614609 | 0.601721 | -0.0128885 |
| selection.json | selection.S1.fold_means | lr1e-3_reg1e-2 | 0.650421 | 0.638564 | -0.0118568 |
| selection.json | selection.S1.fold_means | lr1e-5_reg1e-2 | 0.66361 | 0.675054 | 0.011444 |
| selection.json | selection.S3.per_fold.seen_0 | value | 0.849663 | 0.861033 | 0.0113694 |
| selection.json | selection.S1.per_fold.seen_2 | value | 0.684636 | 0.673876 | -0.0107597 |
| selection.json | selection.S1.fold_means | lr1e-3_reg1e-3 | 0.655671 | 0.644981 | -0.0106897 |
| selection.json | selection.S3.per_fold.seen_2 | value | 0.900186 | 0.8912 | -0.00898645 |
| selection.json | step_index_S3 | seen_1 | 0.665465 | 0.657115 | -0.00834936 |
| selection.json | selection.S2.per_fold.seen_3 | value | 0.597156 | 0.591133 | -0.00602339 |
| selection.json | step_index_S3 | seen_4 | 0.704237 | 0.698541 | -0.00569556 |
| selection.json | ... 21 more | | | | |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / glob | AUROC pairs | 16372 | 16528 | 156 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / glob | AUROC pairs | 16372 | 16528 | 156 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / glob | AUROC pairs | 16372 | 16528 | 156 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / per_ | AUROC pairs | 16372 | 16528 | 156 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / per_ | AUROC pairs | 16372 | 16528 | 156 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / per_ | AUROC pairs | 16372 | 16528 | 156 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / refe | AUROC pairs | 16372 | 16528 | 156 |
| summary.md | Transparency (NOT a selection): test matched-pair share of every configuration,  / table 1 | tied pairs q=0.25 | 171 | 35 | -136 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / glob | AUROC pairs | 27153 | 27252 | 99 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / glob | AUROC pairs | 27153 | 27252 | 99 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / glob | AUROC pairs | 27153 | 27252 | 99 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / per_ | AUROC pairs | 27153 | 27252 | 99 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / per_ | AUROC pairs | 27153 | 27252 | 99 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / per_ | AUROC pairs | 27153 | 27252 | 99 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / refe | AUROC pairs | 27153 | 27252 | 99 |
| summary.md | Transparency (NOT a selection): test matched-pair share of every configuration,  / table 1 | tied pairs q=0.25 | 103 | 27 | -76 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / per_ | AUROC minus STAC [init] [task] #4 | -14.5 | -8.9 | 5.6 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / refe | AUROC minus STAC [init] [task] #4 | -10.3 | -15.1 | -4.8 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / glob | minus STAC, pts [init] [task] #4 | -1.8 | -6.4 | -4.6 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / per_ | minus STAC, pts [init] [task] #5 | -0.3 | 4.3 | 4.6 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / glob | [init] [task] #3 | 67.5 | 63 | -4.5 |
| summary.md | Transparency (NOT a selection): test matched-pair share of every configuration,  / table 1 | AUROC q=0.25 | 65.8 | 61.5 | -4.3 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / refe | minus STAC, pts [init] [task] #4 | -5.4 | -9.6 | -4.2 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / per_ | AUROC minus STAC [init] [task] #4 | -12 | -7.9 | 4.1 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / per_ | AUROC minus STAC [init] [task] #2 | -12.5 | -8.5 | 4 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / refe | minus STAC, pts [init] [task] #2 | -5.5 | -9.5 | -4 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / refe | [init] [task] #3 | 55.1 | 51.1 | -4 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / per_ | minus STAC, pts [init] [task] #5 | 4.4 | 0.6 | -3.8 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / per_ | AUROC minus STAC [init] [task] #1 | -7.8 | -4 | 3.8 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / refe | [init] [task] #4 | 84.7 | 80.9 | -3.8 |
| summary.md | Transparency (NOT a selection): test matched-pair share of every configuration,  / table 1 | AUROC q=0.25 | 67.7 | 64.1 | -3.6 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / glob | minus STAC, pts [init] [task] #4 | -2.8 | -6.4 | -3.6 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / glob | AUROC minus STAC [init] [task] #1 | -5.6 | -2 | 3.6 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / per_ | same-task AUROC [init] #2 | 71.7 | 75.3 | 3.6 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / glob | AUROC minus STAC [init] [task] #2 | -10.8 | -7.4 | 3.4 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / glob | AUROC minus STAC [init] [task] #5 | -1.3 | 2.1 | 3.4 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / glob | minus STAC, pts [init] [task] #4 | -2.8 | -6.2 | -3.4 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / refe | minus STAC, pts [init] [task] #1 | -1.3 | -4.7 | -3.4 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / per_ | [init] [task] #1 | 51.9 | 55.2 | 3.3 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / table 1 / per_ | [init] [task] #3 | 50.3 | 53.6 | 3.3 |
| summary.md | ... 444 more | | | | |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-3 | window=q=0.25 | n_ties | 171 | 35 | -136 |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-3 | window=q=0.50 | n_ties | 143 | 10 | -133 |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-2 | window=q=0.25 | n_ties | 103 | 27 | -76 |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-2 | window=q=0.50 | n_ties | 82 | 26 | -56 |
| transparency_test_all_configs.csv | config=lr3e-4_reg1e-1 | window=q=0.25 | n_ties | 0 | 2 | 2 |
| transparency_test_all_configs.csv | config=lr1e-4_reg1e-2 | window=q=0.25 | n_ties | 1 | 0 | -1 |
| transparency_test_all_configs.csv | config=lr1e-5_reg1e-2 | window=q=0.25 | n_ties | 1 | 0 | -1 |
| transparency_test_all_configs.csv | config=lr1e-5_reg1e-2 | window=q=0.50 | n_ties | 1 | 0 | -1 |
| transparency_test_all_configs.csv | config=lr3e-4_reg1e-3 | window=q=0.25 | n_ties | 8 | 7 | -1 |
| transparency_test_all_configs.csv | config=lr1e-4_reg1e-2 | window=q=0.25 | auc | 0.657883 | 0.615056 | -0.0428273 |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-1 | window=q=0.50 | share_init_lo | 0.681607 | 0.718326 | 0.0367184 |
| transparency_test_all_configs.csv | config=lr3e-4_reg1e-3 | window=q=0.25 | auc | 0.677328 | 0.64076 | -0.0365682 |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-3 | window=q=0.25 | share_init_hi | 0.599628 | 0.635392 | 0.0357639 |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-1 | window=q=0.25 | val_S2_mean | 0.620801 | 0.58612 | -0.0346813 |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-1 | window=q=0.50 | val_S2_mean | 0.620801 | 0.58612 | -0.0346813 |
| transparency_test_all_configs.csv | config=lr3e-4_reg1e-3 | window=q=0.25 | val_S1_mean | 0.675134 | 0.640765 | -0.034369 |
| transparency_test_all_configs.csv | config=lr3e-4_reg1e-3 | window=q=0.50 | val_S1_mean | 0.675134 | 0.640765 | -0.034369 |
| transparency_test_all_configs.csv | config=lr1e-4_reg1e-3 | window=q=0.25 | val_S1_mean | 0.676861 | 0.643181 | -0.0336795 |
| transparency_test_all_configs.csv | config=lr1e-4_reg1e-3 | window=q=0.50 | val_S1_mean | 0.676861 | 0.643181 | -0.0336795 |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-3 | window=q=0.25 | share | 0.555882 | 0.589496 | 0.0336134 |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-2 | window=q=0.25 | share_init_lo | 0.530929 | 0.564444 | 0.0335146 |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-2 | window=q=0.25 | share_init_hi | 0.620329 | 0.653669 | 0.03334 |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-2 | window=q=0.25 | share | 0.577731 | 0.610504 | 0.0327731 |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-3 | window=q=0.25 | diff | -0.0491597 | -0.0172269 | 0.0319328 |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-3 | window=q=0.25 | share_init_lo | 0.512073 | 0.543945 | 0.0318724 |
| transparency_test_all_configs.csv | config=lr1e-5_reg1e-3 | window=q=0.25 | val_S2_mean | 0.627071 | 0.595343 | -0.0317279 |
| transparency_test_all_configs.csv | config=lr1e-5_reg1e-3 | window=q=0.50 | val_S2_mean | 0.627071 | 0.595343 | -0.0317279 |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-2 | window=q=0.25 | diff | -0.0273109 | 0.00378151 | 0.0310924 |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-1 | window=q=0.50 | share | 0.733742 | 0.764417 | 0.0306748 |
| transparency_test_all_configs.csv | config=lr1e-3_reg1e-1 | window=q=0.50 | share_init_hi | 0.780315 | 0.809751 | 0.0294355 |
| transparency_test_all_configs.csv | config=lr3e-4_reg1e-3 | window=q=0.25 | val_S2_mean | 0.575793 | 0.547168 | -0.0286247 |
| transparency_test_all_configs.csv | config=lr3e-4_reg1e-3 | window=q=0.50 | val_S2_mean | 0.575793 | 0.547168 | -0.0286247 |
| transparency_test_all_configs.csv | config=lr3e-4_reg1e-2 | window=q=0.25 | share | 0.585294 | 0.613866 | 0.0285714 |
| transparency_test_all_configs.csv | config=lr3e-4_reg1e-2 | window=q=0.25 | val_S1_mean | 0.674258 | 0.645782 | -0.0284759 |
| transparency_test_all_configs.csv | config=lr3e-4_reg1e-2 | window=q=0.50 | val_S1_mean | 0.674258 | 0.645782 | -0.0284759 |
| transparency_test_all_configs.csv | config=lr3e-4_reg1e-2 | window=q=0.25 | share_init_lo | 0.538121 | 0.566584 | 0.0284627 |
| transparency_test_all_configs.csv | config=lr3e-4_reg1e-2 | window=q=0.25 | share_init_hi | 0.631164 | 0.658718 | 0.0275542 |
| transparency_test_all_configs.csv | config=lr3e-4_reg1e-3 | window=q=0.25 | share_init_hi | 0.623787 | 0.596655 | -0.0271322 |
| transparency_test_all_configs.csv | config=lr3e-4_reg1e-2 | window=q=0.25 | diff | -0.0197479 | 0.00714286 | 0.0268908 |
| transparency_test_all_configs.csv | config=lr1e-4_reg1e-1 | window=q=0.50 | diff | 0.00981595 | -0.0159509 | -0.0257669 |
| transparency_test_all_configs.csv | ... 185 more | | | | |
| validation_metrics.csv | fold=seen_3 | config=lr1e-3_reg1e-1 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3518 | 3706 | 188 |
| validation_metrics.csv | fold=seen_3 | config=lr1e-3_reg1e-2 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3518 | 3706 | 188 |
| validation_metrics.csv | fold=seen_3 | config=lr1e-3_reg1e-3 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3518 | 3706 | 188 |
| validation_metrics.csv | fold=seen_3 | config=lr1e-4_reg1e-1 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3518 | 3706 | 188 |
| validation_metrics.csv | fold=seen_3 | config=lr1e-4_reg1e-2 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3518 | 3706 | 188 |
| validation_metrics.csv | fold=seen_3 | config=lr1e-4_reg1e-3 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3518 | 3706 | 188 |
| validation_metrics.csv | fold=seen_3 | config=lr1e-5_reg1e-1 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3518 | 3706 | 188 |
| validation_metrics.csv | fold=seen_3 | config=lr1e-5_reg1e-2 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3518 | 3706 | 188 |
| validation_metrics.csv | fold=seen_3 | config=lr1e-5_reg1e-3 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3518 | 3706 | 188 |
| validation_metrics.csv | fold=seen_3 | config=lr3e-4_reg1e-1 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3518 | 3706 | 188 |
| validation_metrics.csv | fold=seen_3 | config=lr3e-4_reg1e-2 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3518 | 3706 | 188 |
| validation_metrics.csv | fold=seen_3 | config=lr3e-4_reg1e-3 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3518 | 3706 | 188 |
| validation_metrics.csv | fold=seen_4 | config=lr1e-3_reg1e-1 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3412 | 3597 | 185 |
| validation_metrics.csv | fold=seen_4 | config=lr1e-3_reg1e-2 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3412 | 3597 | 185 |
| validation_metrics.csv | fold=seen_4 | config=lr1e-3_reg1e-3 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3412 | 3597 | 185 |
| validation_metrics.csv | fold=seen_4 | config=lr1e-4_reg1e-1 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3412 | 3597 | 185 |
| validation_metrics.csv | fold=seen_4 | config=lr1e-4_reg1e-2 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3412 | 3597 | 185 |
| validation_metrics.csv | fold=seen_4 | config=lr1e-4_reg1e-3 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3412 | 3597 | 185 |
| validation_metrics.csv | fold=seen_4 | config=lr1e-5_reg1e-1 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3412 | 3597 | 185 |
| validation_metrics.csv | fold=seen_4 | config=lr1e-5_reg1e-2 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3412 | 3597 | 185 |
| validation_metrics.csv | fold=seen_4 | config=lr1e-5_reg1e-3 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3412 | 3597 | 185 |
| validation_metrics.csv | fold=seen_4 | config=lr3e-4_reg1e-1 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3412 | 3597 | 185 |
| validation_metrics.csv | fold=seen_4 | config=lr3e-4_reg1e-2 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3412 | 3597 | 185 |
| validation_metrics.csv | fold=seen_4 | config=lr3e-4_reg1e-3 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3412 | 3597 | 185 |
| validation_metrics.csv | fold=seen_2 | config=lr1e-3_reg1e-1 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3710 | 3560 | -150 |
| validation_metrics.csv | fold=seen_2 | config=lr1e-3_reg1e-2 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3710 | 3560 | -150 |
| validation_metrics.csv | fold=seen_2 | config=lr1e-3_reg1e-3 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3710 | 3560 | -150 |
| validation_metrics.csv | fold=seen_2 | config=lr1e-4_reg1e-1 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3710 | 3560 | -150 |
| validation_metrics.csv | fold=seen_2 | config=lr1e-4_reg1e-2 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3710 | 3560 | -150 |
| validation_metrics.csv | fold=seen_2 | config=lr1e-4_reg1e-3 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3710 | 3560 | -150 |
| validation_metrics.csv | fold=seen_2 | config=lr1e-5_reg1e-1 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3710 | 3560 | -150 |
| validation_metrics.csv | fold=seen_2 | config=lr1e-5_reg1e-2 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3710 | 3560 | -150 |
| validation_metrics.csv | fold=seen_2 | config=lr1e-5_reg1e-3 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3710 | 3560 | -150 |
| validation_metrics.csv | fold=seen_2 | config=lr3e-4_reg1e-1 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3710 | 3560 | -150 |
| validation_metrics.csv | fold=seen_2 | config=lr3e-4_reg1e-2 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3710 | 3560 | -150 |
| validation_metrics.csv | fold=seen_2 | config=lr3e-4_reg1e-3 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3710 | 3560 | -150 |
| validation_metrics.csv | fold=seen_1 | config=lr1e-3_reg1e-1 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3630 | 3734 | 104 |
| validation_metrics.csv | fold=seen_1 | config=lr1e-3_reg1e-2 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3630 | 3734 | 104 |
| validation_metrics.csv | fold=seen_1 | config=lr1e-3_reg1e-3 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3630 | 3734 | 104 |
| validation_metrics.csv | fold=seen_1 | config=lr1e-4_reg1e-1 | collapsed_high=False | collapsed_low=False | S3_equa | n_S1_pairs | 3630 | 3734 | 104 |
| validation_metrics.csv | ... 517 more | | | | |

Interval statements that changed: 91; 28 of them are differences (the zero test applies to these only, --zero-diff-only); **5 move between excluding and including zero** (DR1):

| file | row | column | before | after | before vs 0 | after vs 0 |
|---|---|---|---|---|---|---|
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | AUROC minus STAC [init] [task] | -7.8 [-12.5, -2.4] [-14.5, -1.2] | -4.0 [-8.5, 0.5] [-8.9, 0.3] | excludes 0 | **includes 0** |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | AUROC minus STAC [init] [task] | -4.7 [-8.9, -0.1] [-9.7, -0.7] | -4.0 [-8.4, 0.8] [-8.5, 0.1] | excludes 0 | **includes 0** |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | AUROC minus STAC [init] [task] | -6.6 [-12.0, -0.7] [-12.7, -0.9] | -5.3 [-11.1, 0.5] [-11.7, -0.4] | excludes 0 | **includes 0** |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | AUROC minus STAC [init] [task] | -7.1 [-11.5, -1.9] [-12.0, -1.6] | -4.5 [-9.0, 0.0] [-7.9, -1.5] | excludes 0 | **includes 0** |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | minus STAC, pts [init] [task] | -1.3 [-5.5, 2.9] [-5.4, 3.4] | -4.7 [-9.5, -0.1] [-9.6, 0.4] | includes 0 | **excludes 0** |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | AUROC minus STAC [init] [task] | -2.2 [-5.8, 1.8] [-6.3, 1.8] | -2.2 [-5.8, 1.5] [-5.4, 1.0] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | minus STAC, pts [init] [task] | +2.0 [-2.9, 6.8] [-1.8, 6.8] | -0.0 [-4.9, 4.7] [-6.4, 6.6] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | AUROC minus STAC [init] [task] | -5.6 [-10.8, 0.2] [-9.9, -1.3] | -2.0 [-7.4, 3.2] [-6.6, 2.1] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | minus STAC, pts [init] [task] | -1.6 [-6.9, 3.6] [-6.2, 2.5] | -2.0 [-6.9, 2.9] [-5.2, 0.5] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | AUROC minus STAC [init] [task] | -3.5 [-7.3, 0.5] [-7.1, -0.1] | -2.2 [-5.8, 1.5] [-5.4, 1.0] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | minus STAC, pts [init] [task] | +0.8 [-3.9, 5.6] [-2.8, 5.4] | -0.0 [-4.9, 4.7] [-6.4, 6.6] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | AUROC minus STAC [init] [task] | -5.6 [-10.8, 0.2] [-9.9, -1.3] | -3.6 [-9.2, 1.8] [-8.7, 0.7] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | minus STAC, pts [init] [task] | -1.6 [-6.9, 3.6] [-6.2, 2.5] | -3.1 [-8.2, 1.9] [-7.4, 0.7] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | AUROC minus STAC [init] [task] | -3.5 [-7.3, 0.5] [-7.1, -0.1] | -3.8 [-7.6, 0.1] [-6.9, -0.8] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | minus STAC, pts [init] [task] | +0.8 [-3.9, 5.6] [-2.8, 5.4] | -0.5 [-5.4, 4.4] [-6.2, 5.9] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | AUROC minus STAC [init] [task] | -3.2 [-8.5, 2.4] [-7.6, 1.2] | -2.0 [-7.4, 3.2] [-6.6, 2.1] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | minus STAC, pts [init] [task] | -1.0 [-5.8, 4.0] [-4.7, 2.3] | -2.0 [-6.9, 2.9] [-5.2, 0.5] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | minus STAC, pts [init] [task] | -1.4 [-6.4, 3.5] [-5.4, 3.1] | -1.6 [-6.7, 3.2] [-6.2, 3.6] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | AUROC minus STAC [init] [task] | -3.3 [-8.2, 2.1] [-9.4, 1.8] | -4.9 [-10.2, 0.8] [-12.6, 1.2] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | minus STAC, pts [init] [task] | -0.1 [-4.9, 4.7] [-3.4, 2.3] | -1.7 [-6.9, 3.7] [-5.4, 2.1] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | minus STAC, pts [init] [task] | +0.9 [-4.1, 5.8] [-3.6, 6.0] | -0.2 [-5.5, 4.9] [-4.9, 5.9] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | minus STAC, pts [init] [task] | -1.3 [-6.2, 3.5] [-5.9, 4.4] | -2.2 [-7.6, 3.1] [-5.3, 0.6] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | minus STAC, pts [init] [task] | -0.2 [-5.2, 4.6] [-4.6, 4.7] | -0.5 [-5.8, 4.7] [-5.0, 5.6] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | AUROC minus STAC [init] [task] | -5.6 [-11.3, 0.3] [-12.3, 1.3] | -6.0 [-11.8, 0.2] [-14.2, 0.1] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | minus STAC, pts [init] [task] | -3.6 [-8.5, 1.1] [-7.5, -0.3] | -1.0 [-5.8, 3.8] [-6.0, 4.3] | includes 0 | includes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | AUROC minus STAC [init] [task] | -6.5 [-10.5, -2.3] [-11.2, -1.4] | -8.2 [-12.3, -3.8] [-12.2, -4.0] | excludes 0 | excludes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | AUROC minus STAC [init] [task] | -5.0 [-9.3, -0.1] [-10.3, -0.0] | -6.9 [-12.1, -1.3] [-15.1, -0.5] | excludes 0 | excludes 0 |
| summary.md | Test: E matched pairs (held-out scenes), selected configurations, 3 seeds / tabl | minus STAC, pts [init] [task] | -0.6 [-4.9, 4.0] [-4.4, 3.0] | -3.4 [-7.9, 1.1] [-5.9, -0.1] | includes 0 | includes 0 |

