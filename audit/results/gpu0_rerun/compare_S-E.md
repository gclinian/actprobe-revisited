# Comparison after stage S-E (real) with the snapshot results_before_gpu0_rerun/

Built 2026-11-21 05:46:18 by scripts/g0b_rebuild.sh; commit 8f2b362; failed steps 0; steps: E01 E02

## `<AUDIT_ROOT>/results/rep_decomp` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/rep_decomp`

Directory summary: 8 files on both sides, 33245 numeric cells compared, 15615 different in 4 files, largest absolute difference 227; only after: 0, only before: 2.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| decomp_smolvla.csv | 21560 | 11195 | 227 | 0 / 0 |
| decomp_smolvla_per_task.csv | 7560 | 2487 | 73 | 0 / 0 |
| summary.md | 2810 | 1924 | 227 | 0 / 262 |
| reproduction.json | 15 | 9 | 21 | 0 / 4 |
| audit_first_call.csv | 1300 | 0 | 0 | 0 / 0 |
| decomp_pi0.csv | 0 | 0 | 0 | 0 / 640 |
| decomp_pi0_per_task.csv | 0 | 0 | 0 | 0 / 720 |
| reviewer_compare.csv | 0 | 0 | 0 | 104 / 104 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble | contrast=g_low | label=(g) S mi | n_pairs | 2500 | 2273 | -227 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=g_low | label=(g) S mixed  | n_pairs | 2500 | 2273 | -227 |
| decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_ensemble | contrast=g_low | label=(g) S mixed l | n_pairs | 2500 | 2273 | -227 |
| decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_mean | contrast=g_low | label=(g) S mixed low ( | n_pairs | 2500 | 2273 | -227 |
| decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_ensemble | contrast=g_low | label=(g) S mi | n_pairs | 2500 | 2273 | -227 |
| decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_mean | contrast=g_low | label=(g) S mixed  | n_pairs | 2500 | 2273 | -227 |
| decomp_smolvla.csv | policy=smolvla | detector=safe_lstm | stat=seed_ensemble | contrast=g_low | label=(g) S mi | n_pairs | 2500 | 2273 | -227 |
| decomp_smolvla.csv | policy=smolvla | detector=safe_lstm | stat=seed_mean | contrast=g_low | label=(g) S mixed  | n_pairs | 2500 | 2273 | -227 |
| decomp_smolvla.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_ensemble | contrast=g_low | label=(g) | n_pairs | 2500 | 2273 | -227 |
| decomp_smolvla.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_mean | contrast=g_low | label=(g) S m | n_pairs | 2500 | 2273 | -227 |
| decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_ensemble | contrast=g_low | label=(g) S mix | n_pairs | 2500 | 2273 | -227 |
| decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_mean | contrast=g_low | label=(g) S mixed l | n_pairs | 2500 | 2273 | -227 |
| decomp_smolvla.csv | policy=smolvla | detector=stac_single | stat=deterministic_probe_fold_pairs | contrast=g_l | n_pairs | 2500 | 2273 | -227 |
| decomp_smolvla.csv | policy=smolvla | detector=tce | stat=deterministic_probe_fold_pairs | contrast=g_low | lab | n_pairs | 2500 | 2273 | -227 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble | contrast=g_low | label=(g) S mi | n_pairs | 6511 | 6354 | -157 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=g_low | label=(g) S mixed  | n_pairs | 6511 | 6354 | -157 |
| decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_ensemble | contrast=g_low | label=(g) S mixed l | n_pairs | 6511 | 6354 | -157 |
| decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_mean | contrast=g_low | label=(g) S mixed low ( | n_pairs | 6511 | 6354 | -157 |
| decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_ensemble | contrast=g_low | label=(g) S mi | n_pairs | 6511 | 6354 | -157 |
| decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_mean | contrast=g_low | label=(g) S mixed  | n_pairs | 6511 | 6354 | -157 |
| decomp_smolvla.csv | policy=smolvla | detector=safe_lstm | stat=seed_ensemble | contrast=g_low | label=(g) S mi | n_pairs | 6511 | 6354 | -157 |
| decomp_smolvla.csv | policy=smolvla | detector=safe_lstm | stat=seed_mean | contrast=g_low | label=(g) S mixed  | n_pairs | 6511 | 6354 | -157 |
| decomp_smolvla.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_ensemble | contrast=g_low | label=(g) | n_pairs | 6511 | 6354 | -157 |
| decomp_smolvla.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_mean | contrast=g_low | label=(g) S m | n_pairs | 6511 | 6354 | -157 |
| decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_ensemble | contrast=g_low | label=(g) S mix | n_pairs | 6511 | 6354 | -157 |
| decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_mean | contrast=g_low | label=(g) S mixed l | n_pairs | 6511 | 6354 | -157 |
| decomp_smolvla.csv | policy=smolvla | detector=stac_single | stat=deterministic_probe_fold_pairs | contrast=g_l | n_pairs | 6511 | 6354 | -157 |
| decomp_smolvla.csv | policy=smolvla | detector=tce | stat=deterministic_probe_fold_pairs | contrast=g_low | lab | n_pairs | 6511 | 6354 | -157 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble | contrast=a | label=(a) all same | n_pairs | 16372 | 16528 | 156 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble | contrast=c | label=(c) between  | n_pairs | 15557 | 15713 | 156 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=a | label=(a) all same-tas | n_pairs | 16372 | 16528 | 156 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=c | label=(c) between scen | n_pairs | 15557 | 15713 | 156 |
| decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_ensemble | contrast=a | label=(a) all same-task | n_pairs | 16372 | 16528 | 156 |
| decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_ensemble | contrast=c | label=(c) between scene | n_pairs | 15557 | 15713 | 156 |
| decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_mean | contrast=a | label=(a) all same-task pai | n_pairs | 16372 | 16528 | 156 |
| decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_mean | contrast=c | label=(c) between scenes #2 | n_pairs | 15557 | 15713 | 156 |
| decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_ensemble | contrast=a | label=(a) all same | n_pairs | 16372 | 16528 | 156 |
| decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_ensemble | contrast=c | label=(c) between  | n_pairs | 15557 | 15713 | 156 |
| decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_mean | contrast=a | label=(a) all same-tas | n_pairs | 16372 | 16528 | 156 |
| decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_mean | contrast=c | label=(c) between scen | n_pairs | 15557 | 15713 | 156 |
| decomp_smolvla.csv | ... 11155 more | | | | |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=a | task=nom_long/KITCHEN_ | n_pairs | 2994 | 3067 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=a | task=nom_long/KITCHEN_ | n_pairs | 2994 | 3067 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=c | task=nom_long/KITCHEN_ | n_pairs | 2852 | 2925 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=c | task=nom_long/KITCHEN_ | n_pairs | 2852 | 2925 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=full | stat=seed_mean | contrast=a | task=nom_long/KITCHEN_SCENE | n_pairs | 2994 | 3067 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=full | stat=seed_mean | contrast=a | task=nom_long/KITCHEN_SCENE | n_pairs | 2994 | 3067 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=full | stat=seed_mean | contrast=c | task=nom_long/KITCHEN_SCENE | n_pairs | 2852 | 2925 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=full | stat=seed_mean | contrast=c | task=nom_long/KITCHEN_SCENE | n_pairs | 2852 | 2925 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=lang_only | stat=seed_mean | contrast=a | task=nom_long/KITCHEN_ | n_pairs | 2994 | 3067 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=lang_only | stat=seed_mean | contrast=a | task=nom_long/KITCHEN_ | n_pairs | 2994 | 3067 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=lang_only | stat=seed_mean | contrast=c | task=nom_long/KITCHEN_ | n_pairs | 2852 | 2925 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=lang_only | stat=seed_mean | contrast=c | task=nom_long/KITCHEN_ | n_pairs | 2852 | 2925 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=safe_lstm | stat=seed_mean | contrast=a | task=nom_long/KITCHEN_ | n_pairs | 2994 | 3067 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=safe_lstm | stat=seed_mean | contrast=a | task=nom_long/KITCHEN_ | n_pairs | 2994 | 3067 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=safe_lstm | stat=seed_mean | contrast=c | task=nom_long/KITCHEN_ | n_pairs | 2852 | 2925 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=safe_lstm | stat=seed_mean | contrast=c | task=nom_long/KITCHEN_ | n_pairs | 2852 | 2925 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_mean | contrast=a | task=nom_long/KIT | n_pairs | 2994 | 3067 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_mean | contrast=a | task=nom_long/KIT | n_pairs | 2994 | 3067 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_mean | contrast=c | task=nom_long/KIT | n_pairs | 2852 | 2925 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_mean | contrast=c | task=nom_long/KIT | n_pairs | 2852 | 2925 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=safe_mlp | stat=seed_mean | contrast=a | task=nom_long/KITCHEN_S | n_pairs | 2994 | 3067 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=safe_mlp | stat=seed_mean | contrast=a | task=nom_long/KITCHEN_S | n_pairs | 2994 | 3067 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=safe_mlp | stat=seed_mean | contrast=c | task=nom_long/KITCHEN_S | n_pairs | 2852 | 2925 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=safe_mlp | stat=seed_mean | contrast=c | task=nom_long/KITCHEN_S | n_pairs | 2852 | 2925 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=stac_single | stat=deterministic_probe_fold_pairs | contrast=a | | n_pairs | 2994 | 3067 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=stac_single | stat=deterministic_probe_fold_pairs | contrast=a | | n_pairs | 2994 | 3067 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=stac_single | stat=deterministic_probe_fold_pairs | contrast=c | | n_pairs | 2852 | 2925 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=stac_single | stat=deterministic_probe_fold_pairs | contrast=c | | n_pairs | 2852 | 2925 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=tce | stat=deterministic_probe_fold_pairs | contrast=a | task=no | n_pairs | 2994 | 3067 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=tce | stat=deterministic_probe_fold_pairs | contrast=a | task=no | n_pairs | 2994 | 3067 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=tce | stat=deterministic_probe_fold_pairs | contrast=c | task=no | n_pairs | 2852 | 2925 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=tce | stat=deterministic_probe_fold_pairs | contrast=c | task=no | n_pairs | 2852 | 2925 | 73 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=a | task=nom_long/LIVING_R | n_pairs | 4118 | 4186 | 68 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=a | task=nom_long/LIVING_R | n_pairs | 4118 | 4186 | 68 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=c | task=nom_long/LIVING_R | n_pairs | 3978 | 4046 | 68 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=c | task=nom_long/LIVING_R | n_pairs | 3978 | 4046 | 68 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=full | stat=seed_mean | contrast=a | task=nom_long/LIVING_ROOM_S | n_pairs | 4118 | 4186 | 68 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=full | stat=seed_mean | contrast=a | task=nom_long/LIVING_ROOM_S | n_pairs | 4118 | 4186 | 68 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=full | stat=seed_mean | contrast=c | task=nom_long/LIVING_ROOM_S | n_pairs | 3978 | 4046 | 68 |
| decomp_smolvla_per_task.csv | policy=smolvla | detector=full | stat=seed_mean | contrast=c | task=nom_long/LIVING_ROOM_S | n_pairs | 3978 | 4046 | 68 |
| decomp_smolvla_per_task.csv | ... 2447 more | | | | |
| reproduction.json | a_smolvla_q025 | mine_pairs | 138761 | 138782 | 21 |
| reproduction.json | a_smolvla_q025 | ref_pairs | 138761 | 138782 | 21 |
| reproduction.json | a_smolvla_q025 | mine_ci[1] | 0.746269 | 0.744089 | -0.00218043 |
| reproduction.json | a_smolvla_q025 | ref_ci[1] | 0.746269 | 0.744089 | -0.00218043 |
| reproduction.json | a_smolvla_q025 | mine | 0.710935 | 0.708759 | -0.00217557 |
| reproduction.json | a_smolvla_q025 | ref | 0.710935 | 0.708759 | -0.00217557 |
| reproduction.json | a_smolvla_q025 | mine_ci[0] | 0.670693 | 0.668544 | -0.00214878 |
| reproduction.json | a_smolvla_q025 | ref_ci[0] | 0.670693 | 0.668544 | -0.00214878 |
| reproduction.json | b_rep_probes | max_abs_diff | 2.22045e-16 | 4.44089e-16 | 2.22045e-16 |
| summary.md | STAC-Single (cumulative tce) on the probes' pair set (same fold model) / table 1 / (g) S m | pairs / scenes #1 | 2500 | 2273 | -227 |
| summary.md | tce (per call, running max) on the probes' pair set (same fold model) / table 1 / (g) S mi | pairs / scenes #1 | 2500 | 2273 | -227 |
| summary.md | ActProbe action-only (feat_only) / table 1 / (g) S mixed low (k/n<0.5) vs S never-fail | pairs / scenes #1 | 2500 | 2273 | -227 |
| summary.md | ActProbe full / table 1 / (g) S mixed low (k/n<0.5) vs S never-fail | pairs / scenes #1 | 2500 | 2273 | -227 |
| summary.md | SAFE-LSTM (TF32-emulated, main) / table 1 / (g) S mixed low (k/n<0.5) vs S never-fail | pairs / scenes #1 | 2500 | 2273 | -227 |
| summary.md | SAFE-MLP / table 1 / (g) S mixed low (k/n<0.5) vs S never-fail | pairs / scenes #1 | 2500 | 2273 | -227 |
| summary.md | STAC-Single (cumulative tce) on the probes' pair set (same fold model) / table 1 / (a) all | pairs / scenes #1 | 16372 | 16528 | 156 |
| summary.md | STAC-Single (cumulative tce) on the probes' pair set (same fold model) / table 1 / (c) bet | pairs / scenes #1 | 15557 | 15713 | 156 |
| summary.md | tce (per call, running max) on the probes' pair set (same fold model) / table 1 / (a) all  | pairs / scenes #1 | 16372 | 16528 | 156 |
| summary.md | tce (per call, running max) on the probes' pair set (same fold model) / table 1 / (c) betw | pairs / scenes #1 | 15557 | 15713 | 156 |
| summary.md | ActProbe action-only (feat_only) / table 1 / (a) all same-task pairs | pairs / scenes #1 | 16372 | 16528 | 156 |
| summary.md | ActProbe action-only (feat_only) / table 1 / (c) between scenes | pairs / scenes #1 | 15557 | 15713 | 156 |
| summary.md | ActProbe full / table 1 / (a) all same-task pairs | pairs / scenes #1 | 16372 | 16528 | 156 |
| summary.md | ActProbe full / table 1 / (c) between scenes | pairs / scenes #1 | 15557 | 15713 | 156 |
| summary.md | SAFE-LSTM (TF32-emulated, main) / table 1 / (a) all same-task pairs | pairs / scenes #1 | 16372 | 16528 | 156 |
| summary.md | SAFE-LSTM (TF32-emulated, main) / table 1 / (c) between scenes | pairs / scenes #1 | 15557 | 15713 | 156 |
| summary.md | SAFE-MLP / table 1 / (a) all same-task pairs | pairs / scenes #1 | 16372 | 16528 | 156 |
| summary.md | SAFE-MLP / table 1 / (c) between scenes | pairs / scenes #1 | 15557 | 15713 | 156 |
| summary.md | STAC-Single (cumulative tce) on the probes' pair set (same fold model) / table 1 / (e) F a | pairs / scenes #1 | 7360 | 7500 | 140 |
| summary.md | STAC-Single (cumulative tce) on the probes' pair set (same fold model) / table 1 / (g) S m | pairs / scenes #1 | 1432 | 1572 | 140 |
| summary.md | tce (per call, running max) on the probes' pair set (same fold model) / table 1 / (e) F al | pairs / scenes #1 | 7360 | 7500 | 140 |
| summary.md | tce (per call, running max) on the probes' pair set (same fold model) / table 1 / (g) S mi | pairs / scenes #1 | 1432 | 1572 | 140 |
| summary.md | ActProbe action-only (feat_only) / table 1 / (e) F always-fail x S other scenes | pairs / scenes #1 | 7360 | 7500 | 140 |
| summary.md | ActProbe action-only (feat_only) / table 1 / (g) S mixed high (k/n>=0.5) vs S never-fail | pairs / scenes #1 | 1432 | 1572 | 140 |
| summary.md | ActProbe full / table 1 / (e) F always-fail x S other scenes | pairs / scenes #1 | 7360 | 7500 | 140 |
| summary.md | ActProbe full / table 1 / (g) S mixed high (k/n>=0.5) vs S never-fail | pairs / scenes #1 | 1432 | 1572 | 140 |
| summary.md | SAFE-LSTM (TF32-emulated, main) / table 1 / (e) F always-fail x S other scenes | pairs / scenes #1 | 7360 | 7500 | 140 |
| summary.md | SAFE-LSTM (TF32-emulated, main) / table 1 / (g) S mixed high (k/n>=0.5) vs S never-fail | pairs / scenes #1 | 1432 | 1572 | 140 |
| summary.md | SAFE-MLP / table 1 / (e) F always-fail x S other scenes | pairs / scenes #1 | 7360 | 7500 | 140 |
| summary.md | SAFE-MLP / table 1 / (g) S mixed high (k/n>=0.5) vs S never-fail | pairs / scenes #1 | 1432 | 1572 | 140 |
| summary.md | STAC energy distance (cumulative) / table 1 / (g) S mixed high (k/n>=0.5) vs S never-fail | pairs / scenes #1 | 7520 | 7655 | 135 |
| summary.md | STAC-Single (cumulative tce) / table 1 / (g) S mixed high (k/n>=0.5) vs S never-fail | pairs / scenes #1 | 7520 | 7655 | 135 |
| summary.md | sample variance (cumulative) / table 1 / (g) S mixed high (k/n>=0.5) vs S never-fail | pairs / scenes #1 | 7520 | 7655 | 135 |
| summary.md | sample variance (running max) / table 1 / (g) S mixed high (k/n>=0.5) vs S never-fail | pairs / scenes #1 | 7520 | 7655 | 135 |
| summary.md | tce (per call, running max) / table 1 / (g) S mixed high (k/n>=0.5) vs S never-fail | pairs / scenes #1 | 7520 | 7655 | 135 |
| summary.md | STAC energy distance (cumulative) / table 1 / (g) S mixed low (k/n<0.5) vs S never-fail | pairs / scenes #1 | 13554 | 13464 | -90 |
| summary.md | STAC-Single (cumulative tce) / table 1 / (g) S mixed low (k/n<0.5) vs S never-fail | pairs / scenes #1 | 13554 | 13464 | -90 |
| summary.md | sample variance (cumulative) / table 1 / (g) S mixed low (k/n<0.5) vs S never-fail | pairs / scenes #1 | 13554 | 13464 | -90 |
| summary.md | sample variance (running max) / table 1 / (g) S mixed low (k/n<0.5) vs S never-fail | pairs / scenes #1 | 13554 | 13464 | -90 |
| summary.md | tce (per call, running max) / table 1 / (g) S mixed low (k/n<0.5) vs S never-fail | pairs / scenes #1 | 13554 | 13464 | -90 |
| summary.md | ... 1884 more | | | | |

Interval statements that changed: 5285; 321 of them are differences (the zero test applies to these only, --zero-diff-only); **20 move between excluding and including zero** (DR1):

| file | row | column | before | after | before vs 0 | after vs 0 |
|---|---|---|---|---|---|---|
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean_allfolds | contrast=b-c | l | task | [-11.469259184621599, -0.7614110391245257] | [-13.02156184578197, 1.4504456209564467] | excludes 0 | **includes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_ensemble_allfolds | contrast=b-c | task | [1.6207722746357982, 6.428764830018382] | [-2.2871593780878974, 1.3486695363340702] | excludes 0 | **includes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=lang_only | stat=seed_mean_allfolds | contrast=b-c | l | task | [1.0910089606124904, 5.453252220927086] | [-1.2860838238996706, 1.972451690881387] | excludes 0 | **includes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=pre_a_M2 | stat=fold_seed_mean | contrast=b-c | label= | init | [-11.00902326141548, -0.3400970046851933] | [-10.753401257695652, 0.2259492788732291] | excludes 0 | **includes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=pre_a_M5-plan | stat=fold_seed_mean | contrast=b-c | l | task | [-4.717177150291863, -0.4359912175999488] | [-3.9820701815799655, 0.3644692943075058] | excludes 0 | **includes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=pre_a_M6 | stat=fold_seed_mean | contrast=b-c | label= | init | [-7.926025524704084, -0.5667209975550284] | [-7.249025850086236, 0.2107429050189639] | excludes 0 | **includes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=pre_a_M6 | stat=fold_seed_mean | contrast=b-c | label= | task | [-7.860168105549409, -0.6357028797291807] | [-7.165385504228183, 0.2435787819683127] | excludes 0 | **includes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=pre_b_M1 | stat=fold_seed_mean | contrast=b-c | label= | task | [-11.709380580488471, -0.7158882397765096] | [-11.685290397566028, 0.2239890477519479] | excludes 0 | **includes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=pre_b_M1 | stat=fold_seed_mean | contrast=b-c | label= | task | [-12.183375992885107, -0.49169969969405863] | [-11.87013945595989, 0.3358821717524004] | excludes 0 | **includes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=pre_b_SH_M5-plan | stat=fold_seed_mean | contrast=b-c  | task | [-2.5922213233729714, 0.7042801414402167] | [-2.891896869679615, -0.6569738530168139] | includes 0 | **excludes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=safe_lstm | stat=seed_ensemble | contrast=b-c | label= | task | [-13.471841665427126, 0.7981256739158366] | [-12.5428480217049, -0.26330462437946917] | includes 0 | **excludes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=safe_lstm_fp32 | stat=seed_ensemble | contrast=b-c | l | task | [-13.471841665427126, 0.7981256739158366] | [-12.643975955672836, -0.34260286997908745] | includes 0 | **excludes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_ensemble | contrast=b-c | label=( | init | [-10.882441530735045, 1.0764855887419453] | [-12.109462961876808, -0.3792060968084626] | includes 0 | **excludes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_ensemble | contrast=b-c | label=( | task | [-12.612900183200438, -1.8108256808579273] | [-16.762620915686878, 1.0502305238264231] | excludes 0 | **includes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_ensemble_allfolds | contrast=b-c  | init | [-10.679463785378097, 1.6998460609112116] | [-13.798248984419251, -2.321332012609268] | includes 0 | **excludes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_mean | contrast=b-c | label=(b)-( | task | [-10.736586605487876, -2.2792240477552372] | [-13.827338883677065, 1.7370122410453603] | excludes 0 | **includes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=safe_mlp | stat=seed_mean_allfolds | contrast=b-c | la | init | [-7.890632133190359, 2.303588933365183] | [-10.253854796097968, -0.5468117385291692] | includes 0 | **excludes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=stac_energy | stat=deterministic | contrast=b-c | labe | task | [-11.220926066214613, -1.3033705167505427] | [-11.003059886791965, 0.16285474895365973] | excludes 0 | **includes 0** |
| summary.md | Probes: same-fold-model pairs vs all pairs (seed mean; [init]) / table 1 / SAFE- | (b)-(c) all folds | -2.7 [-7.9, +2.3] | -5.5 [-10.3, -0.5] | includes 0 | **excludes 0** |
| summary.md | Reproduction check / table 1 / (d) - within #2 | this script [init] (pairs) | 6.2 [1.4, 11.1] | 5.0 [-0.0, 9.9] | excludes 0 | **includes 0** |
| decomp_smolvla.csv | policy=smolvla | detector=acm | stat=deterministic | contrast=b-c | label=(b)-(c | init | [2.3546058434909636, 13.933458811027895] | [2.0384492091838715, 13.645920240029255] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=acm | stat=deterministic | contrast=b-c | label=(b)-(c | task | [1.3643525867479227, 12.906470455191965] | [0.8013022507007738, 12.870429759435453] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=acm | stat=deterministic | contrast=b-c | label=(b)-(c | init | [3.9587348533613396, 15.585487137367757] | [3.8208498276489555, 15.465152574191796] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=acm | stat=deterministic | contrast=b-c | label=(b)-(c | task | [1.6253643677123433, 17.867069531118705] | [1.280260058677455, 17.834292037051146] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble | contrast=b-c | label= | init | [-15.109678867146576, -3.8155889959723175] | [-15.46332989836085, -3.913136169367506] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble | contrast=b-c | label= | task | [-14.932103077705468, -2.0910253038838653] | [-15.613517247242159, -1.9619022884328394] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble | contrast=b-c | label= | init | [-19.8797642258354, -8.277203446236408] | [-18.00880730384085, -6.225967804801031] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble | contrast=b-c | label= | task | [-20.307017859692237, -6.804490327908226] | [-18.69301639030502, -5.084689345676247] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble_allfolds | contrast=b-c | init | [-13.186172024400793, -3.072885258685367] | [-13.395409974695646, -2.549301839364488] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble_allfolds | contrast=b-c | task | [-13.456242499678106, -0.4871031719147146] | [-13.834555838638337, -0.3318508879169032] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble_allfolds | contrast=b-c | init | [-19.0756076458666, -8.886882134095693] | [-16.624982504847143, -6.015320105770153] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_ensemble_allfolds | contrast=b-c | task | [-19.68455966409895, -7.028664685213737] | [-17.510139323287515, -4.645375374831416] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=b-c | label=(b)- | init | [-14.135054649992288, -4.202098687814461] | [-13.31289450020822, -3.161899206720907] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=b-c | label=(b)- | task | [-12.986788614985677, -3.2127723772260413] | [-14.896259939402034, -0.20920416301956715] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=b-c | label=(b)- | init | [-19.20163540110787, -8.184376823371982] | [-18.093176035288476, -6.812034259550723] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean | contrast=b-c | label=(b)- | task | [-19.55791164713839, -6.861283843365866] | [-18.422785033146575, -5.3303275691948375] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean_allfolds | contrast=b-c | l | init | [-11.758729514579565, -2.705007349243169] | [-11.10920141370013, -1.8596417751741539] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean_allfolds | contrast=b-c | l | init | [-18.380287570224286, -8.737478760772039] | [-16.33230629688934, -6.445337998327511] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=feat_only | stat=seed_mean_allfolds | contrast=b-c | l | task | [-18.943848820195697, -6.793531539971889] | [-17.229128876550888, -4.858194192869986] | excludes 0 | excludes 0 |
| decomp_smolvla.csv | policy=smolvla | detector=full | stat=seed_ensemble | contrast=b-c | label=(b)-( | init | [-12.744688850782627, -1.8852708163224656] | [-14.358834186281713, -3.274772290108277] | excludes 0 | excludes 0 |

Files only before: `decomp_pi05.csv`, `decomp_pi05_per_task.csv`

## `<AUDIT_ROOT>/results/rep_pi05` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/rep_pi05`

Directory summary: 20 files on both sides, 27423 numeric cells compared, 5261 different in 19 files, largest absolute difference 357885; only after: 1, only before: 24.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| episodes.csv | 17340 | 1501 | 340 | 924 / 924 |
| campaign_A4_matched_pairs.csv | 1980 | 1298 | 11 | 0 / 0 |
| summary.md | 1423 | 952 | 357885 | 118 / 367 |
| campaign_A4_event_aligned.csv | 1078 | 832 | 19 | 0 / 0 |
| campaign_A1_k_distribution.csv | 308 | 154 | 5.57873 | 0 / 0 |
| campaign_P2_cells.csv | 4500 | 120 | 3 | 0 / 0 |
| campaign_P2_correlation.csv | 231 | 101 | 3 | 0 / 0 |
| campaign_A1_icc.csv | 143 | 78 | 10 | 0 / 0 |
| campaign_A1_betabinom_fits.csv | 50 | 47 | 0.544342 | 0 / 0 |
| campaign_A5_types.csv | 126 | 38 | 48 | 0 / 0 |
| campaign_A2_oracle_ceiling.csv | 36 | 35 | 686 | 0 / 0 |
| campaign_F_failures_per_task.csv | 60 | 31 | 6 | 0 / 0 |
| labels_checks.json | 43 | 18 | 11 | 0 / 0 |
| campaign_P4_three_policies.csv | 18 | 16 | 10 | 9 / 9 |
| campaign_A2_reference_auroc.csv | 20 | 12 | 686 | 0 / 0 |
| campaign_F_k_vs_binomial.csv | 20 | 8 | 5.57873 | 0 / 0 |
| campaign_P2_cross_reference.csv | 12 | 8 | 686 | 0 / 0 |
| campaign_P2_type_agreement.csv | 7 | 7 | 19 | 0 / 0 |
| dataset_checks.json | 28 | 5 | 422 | 3 / 7 |
| campaign_P3_level_table.csv | 0 | 0 | 0 | 105 / 105 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | rho_task | 0.544342 | 0 | -0.544342 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | rho_task | 0.28345 | 0.71006 | 0.42661 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | rho_task | 0.119265 | 0.31991 | 0.200645 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | rho_task | 0.182657 | 0 | -0.182657 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | rho_task | 0.144791 | 0 | -0.144791 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | rho_task | 0.257095 | 0.345753 | 0.0886578 |
| campaign_A1_betabinom_fits.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | rho_task | 0.159278 | 0.233959 | 0.0746807 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | rho_task | 0.322479 | 0.27448 | -0.0479991 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | mu_task | 0.0872346 | 0.128437 | 0.0412023 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | task_rate | 0.0866667 | 0.126667 | 0.04 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | mu_task | 0.413525 | 0.452246 | 0.0387215 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | mu_common | 0.414047 | 0.451883 | 0.0378357 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | task_rate | 0.42 | 0.453333 | 0.0333333 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | mu_common | 0.0924438 | 0.122412 | 0.0299683 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | task_rate | 0.0466667 | 0.0733333 | 0.0266667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | mu_task | 0.0457829 | 0.070438 | 0.0246551 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | mu_common | 0.0323764 | 0.00838552 | -0.0239909 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | task_rate | 0.106667 | 0.0866667 | -0.02 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | task_rate | 0.0266667 | 0.00666667 | -0.02 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | mu_task | 0.0264058 | 0.00644145 | -0.0199644 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | mu_task | 0.105933 | 0.0860138 | -0.0199188 |
| campaign_A1_betabinom_fits.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | mu_common | 0.0684003 | 0.0528424 | -0.0155579 |
| campaign_A1_betabinom_fits.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | mu_task | 0.0664011 | 0.0527436 | -0.0136575 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | task_rate | 0.0266667 | 0.04 | 0.0133333 |
| campaign_A1_betabinom_fits.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | task_rate | 0.0666667 | 0.0533333 | -0.0133333 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | mu_task | 0.0263139 | 0.0386497 | 0.0123358 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | mu_common | 0.0251922 | 0.0354765 | 0.0102843 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | mu_common | 0.0484127 | 0.0580609 | 0.00964825 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | mu_common | 0.00844232 | 0.016741 | 0.00829864 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | mu_common | 0.0417656 | 0.0498596 | 0.00809396 |
| campaign_A1_betabinom_fits.csv | ... 7 more | | | | |
| campaign_A1_icc.csv | task=pooled | category=- | n_fail | 131 | 141 | 10 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | n_fail | 13 | 19 | 6 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | category=shifted | n_fail | 63 | 68 | 5 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shift | n_fail | 7 | 11 | 4 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | n_fail | 16 | 13 | -3 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | n_fail | 4 | 1 | -3 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | n_fail | 4 | 6 | 2 |
| campaign_A1_icc.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | n_fail | 10 | 8 | -2 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it |  | n_fail | 6 | 7 | 1 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shift | icc_pair_init_hi | 0.479167 | 1 | 0.520833 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shift | icc_anova_init_hi | 0.486014 | 1 | 0.513986 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | icc_anova | 0.5 | -0.00684932 | -0.506849 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | icc_pair | 0.493243 | -0.0135135 | -0.506757 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | icc_anova_init_lo | 0.478723 | -0.027972 | -0.506695 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | icc_pair_init_lo | 0.471831 | -0.0344828 | -0.506314 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | icc_anova_init_hi | 0.5 | 8.67362e-17 | -0.5 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | icc_pair_init_hi | 0.493243 | -0.00671141 | -0.499955 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shift | icc_pair | 0.250749 | 0.70569 | 0.454941 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shift | icc_anova | 0.258325 | 0.71044 | 0.452115 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | icc_anova_init_hi | 0.386648 | -0.00684932 | -0.393497 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | icc_pair_init_hi | 0.37931 | -0.0135135 | -0.392824 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shift | icc_anova_init_lo | -0.0208333 | 0.313084 | 0.333917 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shift | icc_pair_init_lo | -0.0273973 | 0.305556 | 0.332953 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | icc_pair | 0.157777 | 0.337083 | 0.179307 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | icc_anova | 0.165247 | 0.344548 | 0.179301 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | icc_anova | 0.139344 | -0.0352113 | -0.174556 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | icc_pair | 0.131944 | -0.0416667 | -0.173611 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | icc_anova_init_hi | 0.313084 | 0.140808 | -0.172276 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | icc_pair_init_hi | 0.305556 | 0.133403 | -0.172152 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | icc_anova | 0.167925 | -0.00398406 | -0.171909 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | icc_pair | 0.160448 | -0.0106682 | -0.171116 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | icc_pair_init_hi | 0.510261 | 0.612475 | 0.102214 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | icc_anova_init_hi | 0.516901 | 0.618253 | 0.101352 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | icc_anova_init_lo | -0.0179865 | -0.112833 | -0.0948469 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | icc_pair_init_lo | -0.0245713 | -0.118608 | -0.0940367 |
| campaign_A1_icc.csv | task=pooled | category=- | icc_anova_task_hi | 0.278176 | 0.372191 | 0.0940149 |
| campaign_A1_icc.csv | task=pooled | category=- | icc_pair_task_hi | 0.273821 | 0.367816 | 0.093995 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | icc_anova_init_lo | -0.105263 | -0.0175719 | 0.0876913 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | icc_pair_init_lo | -0.111111 | -0.0241597 | 0.0869514 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | icc_pair | 0.229452 | 0.305556 | 0.0761035 |
| campaign_A1_icc.csv | ... 38 more | | | | |
| campaign_A1_k_distribution.csv | scope=pooled | binomial | 396.181 | 390.602 | -5.57873 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #2 | observed | 8 | 13 | 5 |
| campaign_A1_k_distribution.csv | scope=pooled #2 | observed | 51 | 56 | 5 |
| campaign_A1_k_distribution.csv | scope=pooled #3 | observed | 28 | 23 | -5 |
| campaign_A1_k_distribution.csv | scope=pooled #4 | observed | 8 | 13 | 5 |
| campaign_A1_k_distribution.csv | scope=pooled | observed | 413 | 408 | -5 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pud | binomial | 38.0941 | 33.3051 | -4.78907 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | observed | 18 | 14 | -4 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pud | binomial | 10.8443 | 14.4915 | 3.6472 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | binomial | 43.3216 | 39.7869 | -3.53464 |
| campaign_A1_k_distribution.csv | scope=pooled | betabinom_task | 411.987 | 408.521 | -3.46587 |
| campaign_A1_k_distribution.csv | scope=pooled #4 | betabinom_task | 10.5556 | 13.7054 | 3.14984 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #2 | binomial | 6.36191 | 9.44582 | 3.08391 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #3 | observed | 17 | 14 | -3 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_t | observed | 8 | 11 | 3 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_t | observed | 4 | 1 | -3 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_a | observed | 4 | 1 | -3 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_a | observed | 46 | 49 | 3 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | betabinom_task | 16.6363 | 13.664 | -2.97227 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_a | binomial | 46.1057 | 49.0067 | 2.90093 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_a | betabinom_task | 46.1428 | 49.04 | 2.8972 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_a | betabinom_common_icc | 46.1271 | 49.0082 | 2.88116 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_a | binomial | 3.78951 | 0.986711 | -2.8028 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_a | betabinom_task | 3.75445 | 0.95381 | -2.80064 |
| campaign_A1_k_distribution.csv | scope=pooled #4 | betabinom_common_icc | 9.12304 | 11.8404 | 2.71735 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pud | betabinom_common_icc | 39.4737 | 36.772 | -2.70167 |
| campaign_A1_k_distribution.csv | scope=pooled | betabinom_common_icc | 410.023 | 407.549 | -2.47422 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_t | binomial | 35.646 | 38.0941 | 2.44813 |
| campaign_A1_k_distribution.csv | scope=pooled #3 | binomial | 19.5288 | 21.9393 | 2.41049 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_a | betabinom_common_icc | 3.02387 | 0.76518 | -2.25869 |
| campaign_A1_k_distribution.csv | scope=pooled #2 | binomial | 80.4645 | 82.6273 | 2.16284 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pud | betabinom_task | 39.2398 | 37.1397 | -2.1001 |
| campaign_A1_k_distribution.csv | scope=pooled #2 | betabinom_common_icc | 56.8661 | 54.846 | -2.02008 |
| campaign_A1_k_distribution.csv | scope=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_c | betabinom_task | 41.9517 | 43.961 | 2.00937 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #2 | observed | 3 | 1 | -2 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #4 | observed | 0 | 2 | 2 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_c | observed | 0 | 2 | 2 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #4 | observed | 7 | 9 | 2 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_bask | observed | 4 | 6 | 2 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pud | observed | 0 | 2 | 2 |
| campaign_A1_k_distribution.csv | ... 114 more | | | | |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | pair_weight | 14999 | 15685 | 686 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | pair_weight | 14999 | 15685 | 686 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | pair_weight | 14999 | 15685 | 686 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task1 | 0.995536 | 0.5 | -0.495536 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task6 | 0.893763 | 0.5 | -0.393763 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task4 | 0.841011 | 0.5 | -0.341011 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task8 | 0.806504 | 0.897297 | 0.0907928 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task9 | 0.863724 | 0.919682 | 0.0559581 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task7 | 0.935917 | 0.984023 | 0.0481057 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task0 | 0.943256 | 0.990855 | 0.0475997 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | auroc | 0.821163 | 0.774578 | -0.0465848 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task7 | 0.947006 | 0.987751 | 0.0407448 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task4 | 0.857714 | 0.891611 | 0.0338974 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task9 | 0.888854 | 0.920565 | 0.0317113 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task9 | 0.893544 | 0.923021 | 0.0294767 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task3 | 0.830806 | 0.803145 | -0.0276611 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task4 | 0.854089 | 0.87653 | 0.0224415 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task2 | 0.521829 | 0.5 | -0.0218291 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task3 | 0.766178 | 0.78583 | 0.0196519 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task3 | 0.763022 | 0.781104 | 0.0180819 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task0 | 0.917362 | 0.9031 | -0.0142614 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | auroc | 0.846437 | 0.859614 | 0.0131767 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | auroc | 0.850641 | 0.863123 | 0.0124827 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task6 | 0.926499 | 0.93849 | 0.0119915 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task1 | 0.980455 | 0.969628 | -0.0108266 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task8 | 0.874006 | 0.863642 | -0.0103644 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task5 | 0.947006 | 0.93849 | -0.00851601 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task5 | 0.947869 | 0.941874 | -0.00599514 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task1 | 0.971151 | 0.97642 | 0.00526937 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task0 | 0.919748 | 0.924668 | 0.00492024 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task2 | 0.926499 | 0.93051 | 0.00401073 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task8 | 0.865842 | 0.861978 | -0.00386393 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task5 | 0.959412 | 0.963273 | 0.00386083 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task6 | 0.921779 | 0.92397 | 0.00219125 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task2 | 0.912655 | 0.914835 | 0.0021799 |
| campaign_A2_reference_auroc.csv | score=E_m1 | n_pairs | 14999 | 15685 | 686 |
| campaign_A2_reference_auroc.csv | score=E_m2 | n_pairs | 14999 | 15685 | 686 |
| campaign_A2_reference_auroc.csv | score=E_m1 | task_hi | 0.647286 | 0.73088 | 0.0835938 |
| campaign_A2_reference_auroc.csv | score=E_m2 | task_hi | 0.729281 | 0.801946 | 0.0726648 |
| campaign_A2_reference_auroc.csv | score=E_m2 | task_lo | 0.566288 | 0.527405 | -0.0388832 |
| campaign_A2_reference_auroc.csv | score=E_m1 | init_hi | 0.646784 | 0.669709 | 0.0229249 |
| campaign_A2_reference_auroc.csv | score=E_m1 | task_lo | 0.54194 | 0.521523 | -0.0204174 |
| campaign_A2_reference_auroc.csv | score=E_m1 | auroc | 0.604974 | 0.622251 | 0.0172769 |
| campaign_A2_reference_auroc.csv | score=E_m1 | init_lo | 0.55737 | 0.567997 | 0.0106275 |
| campaign_A2_reference_auroc.csv | score=E_m2 | init_hi | 0.720422 | 0.725257 | 0.00483467 |
| campaign_A2_reference_auroc.csv | score=E_m2 | auroc | 0.666844 | 0.668473 | 0.00162861 |
| campaign_A2_reference_auroc.csv | score=E_m2 | init_lo | 0.597003 | 0.595879 | -0.0011239 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #11 | n_pairs | 56 | 37 | -19 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #11 | n_pairs | 56 | 37 | -19 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #10 | n_pairs | 57 | 40 | -17 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #10 | n_pairs | 57 | 40 | -17 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #6 | n_pairs | 65 | 49 | -16 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #8 | n_pairs | 61 | 45 | -16 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #6 | n_pairs | 65 | 49 | -16 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #8 | n_pairs | 61 | 45 | -16 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #5 | n_pairs | 66 | 51 | -15 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #9 | n_pairs | 58 | 43 | -15 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #5 | n_pairs | 66 | 51 | -15 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #9 | n_pairs | 58 | 43 | -15 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #4 | n_pairs | 70 | 56 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #11 | n_pairs | 24 | 10 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #2 | n_pairs | 31 | 17 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #4 | n_pairs | 29 | 15 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #5 | n_pairs | 28 | 14 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #6 | n_pairs | 28 | 14 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #7 | n_pairs | 28 | 14 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #8 | n_pairs | 28 | 14 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E | n_pairs | 31 | 17 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #4 | n_pairs | 70 | 56 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #11 | n_pairs | 24 | 10 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #2 | n_pairs | 31 | 17 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #4 | n_pairs | 29 | 15 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #5 | n_pairs | 28 | 14 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #6 | n_pairs | 28 | 14 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #7 | n_pairs | 28 | 14 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #8 | n_pairs | 28 | 14 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E | n_pairs | 31 | 17 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #7 | n_pairs | 61 | 48 | -13 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #10 | n_pairs | 25 | 12 | -13 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #3 | n_pairs | 29 | 16 | -13 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #9 | n_pairs | 26 | 13 | -13 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #7 | n_pairs | 61 | 48 | -13 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #10 | n_pairs | 25 | 12 | -13 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #3 | n_pairs | 29 | 16 | -13 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #9 | n_pairs | 26 | 13 | -13 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #2 | n_pairs | 74 | 62 | -12 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #2 | n_pairs | 74 | 62 | -12 |
| campaign_A4_event_aligned.csv | ... 792 more | | | | |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=tce | window=50 steps | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=tce | window=q=0.10 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=lost_object | pairs=E | n_pairs | 11 | 20 | 9 |
| campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=lost_object | pairs=E | n_pairs | 11 | 20 | 9 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=misplace | pairs=E | n_pairs | 12 | 20 | 8 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=misplace | pairs=E | n_pairs | 9 | 17 | 8 |
| campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=misplace | pairs=E | n_pairs | 12 | 20 | 8 |
| campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=misplace | pairs=E | n_pairs | 9 | 17 | 8 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=lost_object | pairs=E | n_inits | 6 | 13 | 7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=lost_object | pairs=E | n_inits | 6 | 13 | 7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=lost_object | pairs=E | n_inits | 6 | 13 | 7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=lost_object | pairs=E | n_inits | 6 | 13 | 7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=lost_object | pairs=E | n_inits | 6 | 13 | 7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=lost_object | pairs=E | n_inits | 6 | 13 | 7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=lost_object | pairs=E | n_inits | 6 | 13 | 7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=misplace | pairs=E | n_pairs | 13 | 20 | 7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=grasp_fail | pairs=E | n_pairs | 41 | 34 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=lost_object | pairs=E | n_pairs | 8 | 15 | 7 |
| campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=lost_object | pairs=E | n_inits | 6 | 13 | 7 |
| campaign_A4_matched_pairs.csv | ... 1258 more | | | | |
| campaign_A5_types.csv | stat=dt_event_diff_init_same_type | n_pairs | 145 | 193 | 48 |
| campaign_A5_types.csv | stat=types_n3_k3 | n_pairs | 24 | 39 | 15 |
| campaign_A5_types.csv | stat=dt_event_same_init_any | n_pairs | 16 | 27 | 11 |
| campaign_A5_types.csv | stat=type_agreement | n_pairs | 52 | 62 | 10 |
| campaign_A5_types.csv | stat=types_n3_k2 | n_pairs | 56 | 46 | -10 |
| campaign_A5_types.csv | stat=types_n3_k1 | n_pairs | 51 | 56 | 5 |
| campaign_A5_types.csv | stat=dt_event_same_init_same_type | n_pairs | 11 | 15 | 4 |
| campaign_A5_types.csv | stat=types_n3_k1 | lost_object | 4 | 8 | 4 |
| campaign_A5_types.csv | stat=types_n3_k3 | grasp_fail | 10 | 14 | 4 |
| campaign_A5_types.csv | stat=types_n3_k3 | lost_object | 0 | 4 | 4 |
| campaign_A5_types.csv | stat=types_n3_k3 | undone | 2 | 6 | 4 |
| campaign_A5_types.csv | stat=types_n3_k1 | carry_no_place | 4 | 1 | -3 |
| campaign_A5_types.csv | stat=types_n3_k1 | grasp_fail | 15 | 12 | -3 |
| campaign_A5_types.csv | stat=types_n3_k1 | misplace | 5 | 8 | 3 |
| campaign_A5_types.csv | stat=types_n3_k1 | slow | 8 | 11 | 3 |
| campaign_A5_types.csv | stat=types_n3_k2 | lost_object | 3 | 6 | 3 |
| campaign_A5_types.csv | stat=types_n3_k2 | slow | 11 | 8 | -3 |
| campaign_A5_types.csv | stat=types_n3_k2 | stall | 3 | 0 | -3 |
| campaign_A5_types.csv | stat=dt_event_diff_init_same_type | median | 45 | 47 | 2 |
| campaign_A5_types.csv | stat=dt_event_same_init_same_type | median | 5 | 7 | 2 |
| campaign_A5_types.csv | stat=types_n3_k1 | articulation_fail | 1 | 3 | 2 |
| campaign_A5_types.csv | stat=types_n3_k1 | wrong_object | 3 | 1 | -2 |
| campaign_A5_types.csv | stat=types_n3_k2 | articulation_fail | 2 | 0 | -2 |
| campaign_A5_types.csv | stat=types_n3_k2 | undone | 4 | 2 | -2 |
| campaign_A5_types.csv | stat=types_n3_k3 | slow | 3 | 5 | 2 |
| campaign_A5_types.csv | stat=dt_event_same_init_any | median | 13 | 12 | -1 |
| campaign_A5_types.csv | stat=types_n3_k1 | undone | 7 | 8 | 1 |
| campaign_A5_types.csv | stat=types_n3_k2 | grasp_fail | 19 | 18 | -1 |
| campaign_A5_types.csv | stat=types_n3_k2 | other | 4 | 3 | -1 |
| campaign_A5_types.csv | stat=types_n3_k2 | wrong_object | 1 | 0 | -1 |
| campaign_A5_types.csv | stat=types_n3_k3 | carry_no_place | 2 | 1 | -1 |
| campaign_A5_types.csv | stat=types_n3_k3 | misplace | 4 | 5 | 1 |
| campaign_A5_types.csv | stat=types_n3_k3 | other | 0 | 1 | 1 |
| campaign_A5_types.csv | stat=type_agreement | kappa_lo | -0.0779984 | -0.121799 | -0.0438002 |
| campaign_A5_types.csv | stat=type_agreement | pe | 0.288245 | 0.312843 | 0.024598 |
| campaign_A5_types.csv | stat=type_agreement | kappa | 0.0813611 | 0.0611156 | -0.0202455 |
| campaign_A5_types.csv | stat=type_agreement | kappa_hi | 0.256887 | 0.242244 | -0.0146435 |
| campaign_A5_types.csv | stat=type_agreement | po | 0.346154 | 0.354839 | 0.00868486 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | failures | 13 | 19 | 6 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | failures | 63 | 68 | 5 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | failures | 7 | 11 | 4 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | cells_with_failure | 32 | 36 | 4 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | cells_with_2plus | 4 | 1 | -3 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | failures | 16 | 13 | -3 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | cells_with_failure | 4 | 1 | -3 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | failures | 4 | 1 | -3 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | cells_with_2plus | 1 | 4 | 3 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | cells_with_2plus | 2 | 4 | 2 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | failures | 4 | 6 | 2 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | cells_with_failure | 11 | 13 | 2 |
| campaign_F_failures_per_task.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | cells_with_failure | 8 | 6 | -2 |
| campaign_F_failures_per_task.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | failures | 10 | 8 | -2 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | cells_with_2plus | 1 | 0 | -1 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | cells_with_failure | 1 | 2 | 1 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | cells_with_failure | 6 | 7 | 1 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | failures | 6 | 7 | 1 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | cells_with_2plus | 24 | 23 | -1 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | cells_with_2plus | 1 | 2 | 1 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | cells_with_failure | 3 | 4 | 1 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | cells_with_2plus | 1 | 0 | -1 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | cells_with_failure | 5 | 6 | 1 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | fail_rate | 0.0866667 | 0.126667 | 0.04 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_rate | 0.42 | 0.453333 | 0.0333333 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | fail_rate | 0.0466667 | 0.0733333 | 0.0266667 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | fail_rate | 0.106667 | 0.0866667 | -0.02 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | fail_rate | 0.0266667 | 0.00666667 | -0.02 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | fail_rate | 0.0266667 | 0.04 | 0.0133333 |
| campaign_F_failures_per_task.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | fail_rate | 0.0666667 | 0.0533333 | -0.0133333 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | fail_rate | 0.04 | 0.0466667 | 0.00666667 |
| campaign_F_k_vs_binomial.csv | row 1 | expected_binomial | 396.181 | 390.602 | -5.57873 |
| campaign_F_k_vs_binomial.csv | row 1 | observed | 413 | 408 | -5 |
| campaign_F_k_vs_binomial.csv | row 2 | observed | 51 | 56 | 5 |
| campaign_F_k_vs_binomial.csv | row 3 | observed | 28 | 23 | -5 |
| campaign_F_k_vs_binomial.csv | row 4 | observed | 8 | 13 | 5 |
| campaign_F_k_vs_binomial.csv | row 3 | expected_binomial | 19.5288 | 21.9393 | 2.41049 |
| campaign_F_k_vs_binomial.csv | row 2 | expected_binomial | 80.4645 | 82.6273 | 2.16284 |
| campaign_F_k_vs_binomial.csv | row 4 | expected_binomial | 3.82594 | 4.83133 | 1.00539 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #40 | k_pi05 | 0 | 3 | 3 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #37 | k_smolvla | 1 | 3 | 2 |
| campaign_P2_cells.csv | task_name=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_t | k_pi05 | 0 | 2 | 2 |
| campaign_P2_cells.csv | task_name=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate | k_pi05 | 0 | 2 | 2 |
| campaign_P2_cells.csv | task_name=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate | k_pi05 | 1 | 3 | 2 |
| campaign_P2_cells.csv | task_name=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_t | k_pi05 | 2 | 0 | -2 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #20 | k_pi05 | 1 | 0 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #34 | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #40 | y | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #41 | k_pi05 | 1 | 2 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #47 | k_pi05 | 1 | 0 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #48 | k_pi05 | 2 | 3 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_a | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_a | k_pi05 | 2 | 1 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_ | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_ | k_pi05 | 1 | 0 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_ | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #11 | k_pi05 | 3 | 2 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #12 | k_pi05 | 1 | 2 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #13 | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #18 | k_pi05 | 2 | 1 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #2 | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #24 | k_pi05 | 2 | 1 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #25 | k_pi05 | 2 | 3 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #26 | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #28 | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #28 | k_smolvla | 2 | 1 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #33 | k_smolvla | 2 | 1 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #35 | k_pi05 | 2 | 1 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #36 | k_pi05 | 2 | 3 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #40 | k_pi05 | 3 | 2 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #41 | k_pi05 | 1 | 2 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #45 | k_pi05 | 2 | 3 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #49 | k_pi05 | 1 | 0 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #5 | k_pi05 | 2 | 3 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #6 | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #9 | k_smolvla | 4 | 3 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_ | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_ | k_pi05 | 2 | 1 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_ | k_pi05 | 2 | 1 | -1 |
| campaign_P2_cells.csv | ... 80 more | | | | |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | hard_both | 0 | 3 | 3 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | hard_smolvla_only | 31 | 28 | -3 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | hard_neither | 45 | 43 | -2 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | hard_pi05_only | 2 | 4 | 2 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | hard_smolvla_only | 12 | 14 | 2 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | hard_neither | 28 | 30 | 2 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | hard_pi05_only | 3 | 1 | -2 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | hard_neither | 48 | 49 | 1 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | hard_pi05_only | 1 | 0 | -1 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | hard_both | 16 | 15 | -1 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | hard_neither | 14 | 13 | -1 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | hard_both | 1 | 0 | -1 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | hard_smolvla_only | 18 | 19 | 1 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | hard_neither | 16 | 15 | -1 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | hard_pi05_only | 0 | 1 | 1 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | hard_neither | 41 | 42 | 1 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | hard_pi05_only | 1 | 0 | -1 |
| campaign_P2_correlation.csv | task=pooled | hard_both | 18 | 19 | 1 |
| campaign_P2_correlation.csv | task=pooled | hard_pi05_only | 18 | 17 | -1 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | spearman_hi | -0.0665411 | 0.54142 | 0.607961 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | spearman_hi | 0.322067 | -0.167913 | -0.489979 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | pearson_hi | 0.313944 | -0.156983 | -0.470927 |
| campaign_P2_correlation.csv | task=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | pearson_hi | -0.0133868 | 0.31866 | 0.332047 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | spearman | -0.144615 | 0.177468 | 0.322083 |
| campaign_P2_correlation.csv | task=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | spearman_hi | 0.202699 | 0.509035 | 0.306336 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | pearson_hi | -0.055695 | 0.227828 | 0.283523 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | spearman | 0.0517535 | -0.195562 | -0.247316 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | pearson_hi | 0.140398 | -0.101448 | -0.241846 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | pearson | 0.0502283 | -0.190372 | -0.2406 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | spearman_hi | 0.168892 | -0.0484786 | -0.217371 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | pearson_lo | -0.0694105 | -0.284439 | -0.215028 |
| campaign_P2_correlation.csv | task=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | spearman | -0.0642685 | 0.14089 | 0.205159 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | pearson | -0.214318 | -0.0122023 | 0.202116 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | spearman_lo | -0.111049 | -0.300723 | -0.189675 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | pearson_hi | 0.150822 | 0.322927 | 0.172105 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | spearman | -0.0794142 | -0.250744 | -0.17133 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | pearson | -0.102526 | -0.267051 | -0.164524 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | pearson | 0.152355 | -0.0062324 | -0.158587 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | spearman_hi | 0.169147 | 0.321012 | 0.151865 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | spearman | 0.145019 | -0.00042421 | -0.145444 |
| campaign_P2_correlation.csv | ... 61 more | | | | |
| campaign_P2_cross_reference.csv | scored=pi05 | score=smolvla_failure_fraction | n_pairs | 14999 | 15685 | 686 |
| campaign_P2_cross_reference.csv | scored=smolvla | score=pi05_failure_fraction | n_pairs | 138761 | 138782 | 21 |
| campaign_P2_cross_reference.csv | scored=smolvla | score=pi05_failure_fraction | init_lo | 0.485156 | 0.47688 | -0.00827536 |
| campaign_P2_cross_reference.csv | scored=smolvla | score=pi05_failure_fraction | auroc | 0.514475 | 0.507321 | -0.00715369 |
| campaign_P2_cross_reference.csv | scored=pi05 | score=smolvla_failure_fraction | init_lo | 0.484633 | 0.478133 | -0.00649985 |
| campaign_P2_cross_reference.csv | scored=smolvla | score=pi05_failure_fraction | init_hi | 0.544129 | 0.537776 | -0.0063529 |
| campaign_P2_cross_reference.csv | scored=pi05 | score=smolvla_failure_fraction | init_hi | 0.609101 | 0.615045 | 0.00594411 |
| campaign_P2_cross_reference.csv | scored=pi05 | score=smolvla_failure_fraction | auroc | 0.546703 | 0.546095 | -0.000608118 |
| campaign_P2_type_agreement.csv | row 1 | pairs | 320 | 339 | 19 |
| campaign_P2_type_agreement.csv | row 1 | cells | 55 | 62 | 7 |
| campaign_P2_type_agreement.csv | row 1 | kappa_lo | -0.0738451 | -0.023959 | 0.0498861 |
| campaign_P2_type_agreement.csv | row 1 | kappa | 0.0427835 | 0.0913185 | 0.048535 |
| campaign_P2_type_agreement.csv | row 1 | kappa_hi | 0.168116 | 0.206315 | 0.0381988 |
| campaign_P2_type_agreement.csv | row 1 | pe | 0.281772 | 0.253351 | -0.0284206 |
| campaign_P2_type_agreement.csv | row 1 | po | 0.3125 | 0.321534 | 0.00903392 |
| campaign_P4_three_policies.csv | policy=pi0.5 | source=this run | failures | 131 | 141 | 10 |
| campaign_P4_three_policies.csv | policy=SmolVLA | source=results/rep (A1, A2) | failures | 903 | 902 | -1 |
| campaign_P4_three_policies.csv | policy=pi0.5 | source=this run | icc_hi | 0.293568 | 0.339418 | 0.0458497 |
| campaign_P4_three_policies.csv | policy=pi0.5 | source=this run | icc_pair | 0.209947 | 0.244501 | 0.0345538 |
| campaign_P4_three_policies.csv | policy=pi0.5 | source=this run | ref_hi | 0.646784 | 0.669709 | 0.0229249 |
| campaign_P4_three_policies.csv | policy=pi0.5 | source=this run | icc_lo | 0.11474 | 0.135994 | 0.0212549 |
| campaign_P4_three_policies.csv | policy=pi0.5 | source=this run | ref_m1 | 0.604974 | 0.622251 | 0.0172769 |
| campaign_P4_three_policies.csv | policy=pi0.5 | source=this run | ref_lo | 0.55737 | 0.567997 | 0.0106275 |
| campaign_P4_three_policies.csv | policy=pi0.5 | source=this run | fail_rate | 0.0873333 | 0.094 | 0.00666667 |
| campaign_P4_three_policies.csv | policy=SmolVLA | source=results/rep (A1, A2) | icc_lo | 0.414643 | 0.414252 | -0.000390209 |
| campaign_P4_three_policies.csv | policy=SmolVLA | source=results/rep (A1, A2) | fail_rate | 0.328364 | 0.328 | -0.000363636 |
| campaign_P4_three_policies.csv | policy=SmolVLA | source=results/rep (A1, A2) | ref_lo | 0.707693 | 0.70756 | -0.000133111 |
| campaign_P4_three_policies.csv | policy=SmolVLA | source=results/rep (A1, A2) | icc_pair | 0.479218 | 0.479294 | 7.65669e-05 |
| campaign_P4_three_policies.csv | policy=SmolVLA | source=results/rep (A1, A2) | icc_hi | 0.529178 | 0.529254 | 7.64058e-05 |
| campaign_P4_three_policies.csv | policy=SmolVLA | source=results/rep (A1, A2) | ref_hi | 0.76487 | 0.764811 | -5.90359e-05 |
| campaign_P4_three_policies.csv | policy=SmolVLA | source=results/rep (A1, A2) | ref_m1 | 0.739858 | 0.739898 | 3.93637e-05 |
| dataset_checks.json | calls | calls_total | 84953 | 85375 | 422 |
| dataset_checks.json | row_layout_per_source.c6 | lean/2 rows | 1499 | 1500 | 1 |
| dataset_checks.json | status.c6 | crashed | 1 | 0 | -1 |
| dataset_checks.json | status.c6 | finished | 1499 | 1500 | 1 |
| dataset_checks.json | status.c6.per_seed | 1 | 499 | 500 | 1 |
| episodes.csv | uid=c6:nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ | T_steps | 156 | 496 | 340 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_ | T_steps | 497 | 254 | -243 |
| episodes.csv | uid=c6:nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ | T_steps | 413 | 186 | -227 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_ | T_steps | 498 | 284 | -214 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 234 | 448 | 214 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 265 | 471 | 206 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_ | T_steps | 249 | 437 | 188 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 475 | 289 | -186 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_ | T_steps | 462 | 279 | -183 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 403 | 221 | -182 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_bas | T_steps | 324 | 487 | 163 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_bas | T_steps | 482 | 323 | -159 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it| | T_steps | 309 | 458 | 149 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_ | T_steps | 406 | 262 | -144 |
| episodes.csv | uid=c6:nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ | T_steps | 199 | 342 | 143 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 381 | 239 | -142 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init31 | key=nom_long | T_steps | 487 | 353 | -134 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_ | T_steps | 353 | 226 | -127 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 342 | 215 | -127 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 205 | 329 | 124 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 305 | 195 | -110 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 220 | 322 | 102 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 467 | 366 | -101 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 212 | 312 | 100 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_ | T_steps | 317 | 416 | 99 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_bas | T_steps | 322 | 227 | -95 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init46 | key=nom_long | T_steps | 367 | 458 | 91 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_ | T_steps | 348 | 257 | -91 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it| | T_steps | 249 | 336 | 87 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it| | T_steps | 285 | 368 | 83 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 441 | 358 | -83 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init30 | | T_steps | 315 | 233 | -82 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it| | T_steps | 375 | 457 | 82 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 252 | 334 | 82 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 230 | 311 | 81 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init49 | key=nom_long | T_steps | 396 | 471 | 75 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 220 | 295 | 75 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 336 | 263 | -73 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ | T_steps | 248 | 318 | 70 |
| episodes.csv | uid=c6:nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ | T_steps | 206 | 276 | 70 |
| episodes.csv | ... 1461 more | | | | |
| labels_checks.json | per_group.campaign | lost_object | 7 | 18 | 11 |
| labels_checks.json | per_group.campaign | success | 1369 | 1359 | -10 |
| labels_checks.json | (top) | replay_cond_mismatch_steps | 42 | 49 | 7 |
| labels_checks.json | (top) | replay_episodes_with_cond_mismatch | 42 | 48 | 6 |
| labels_checks.json | successes_per_task_for_deadlines.campaign | LIVING_ROOM_SCENE6_put_the_white_mug_on_ | 137 | 131 | -6 |
| labels_checks.json | successes_per_task_for_deadlines.campaign | KITCHEN_SCENE8_put_both_moka_pots_on_the | 87 | 82 | -5 |
| labels_checks.json | per_group.campaign | carry_no_place | 11 | 7 | -4 |
| labels_checks.json | per_group.campaign | misplace | 13 | 17 | 4 |
| labels_checks.json | successes_per_task_for_deadlines.campaign | KITCHEN_SCENE3_turn_on_the_stove_and_put | 143 | 139 | -4 |
| labels_checks.json | per_group.campaign | stall | 9 | 6 | -3 |
| labels_checks.json | per_group.campaign | undone | 13 | 16 | 3 |
| labels_checks.json | per_group.campaign | wrong_object | 4 | 1 | -3 |
| labels_checks.json | successes_per_task_for_deadlines.campaign | LIVING_ROOM_SCENE1_put_both_the_alphabet | 134 | 137 | 3 |
| labels_checks.json | successes_per_task_for_deadlines.campaign | LIVING_ROOM_SCENE5_put_the_white_mug_on_ | 146 | 149 | 3 |
| labels_checks.json | per_group.campaign | slow | 22 | 24 | 2 |
| labels_checks.json | successes_per_task_for_deadlines.campaign | LIVING_ROOM_SCENE2_put_both_the_alphabet | 146 | 144 | -2 |
| labels_checks.json | successes_per_task_for_deadlines.campaign | STUDY_SCENE1_pick_up_the_book_and_place_ | 140 | 142 | 2 |
| labels_checks.json | successes_per_task_for_deadlines.campaign | KITCHEN_SCENE6_put_the_yellow_and_white_ | 144 | 143 | -1 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / campaign | task prior pooled #4 | 549504 | 191619 | -357885 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / campaign | STAC-Single same-task q=0.25 #4 | 44538 | 15685 | -28853 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / campaign | replicate reference m=1 #4 | 44538 | 15685 | -28853 |
| summary.md | P4b. Three policies on the same 500 scenes (LIBERO-10) / table 2 / SmolVLA | y eps scored by x fraction, AUROC % #4 | 44538 | 15685 | -28853 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / SmolVLA | task prior pooled #4 | 1.66784e+06 | 1.6669e+06 | -945 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / campaign | failures | 864 | 141 | -723 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 1 / E, m = 1 | same-task pairs | 14999 | 15685 | 686 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 1 / E, m = 2 | same-task pairs | 14999 | 15685 | 686 |
| summary.md | P4b. Three policies on the same 500 scenes (LIBERO-10) / table 1 / this run | replicate reference m=1, AUROC % [init]  | 14999 | 15685 | 686 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / campaign | matched STAC-Single q=0.25 #4 | 520 | 158 | -362 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / campaign | matched STAC-Single q=0.50 #4 | 346 | 127 | -219 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / campaign | matched STAC-Single q=0.25 #5 | 260 | 79 | -181 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / campaign | matched STAC-Single q=0.50 #5 | 184 | 69 | -115 |
| summary.md | A4. Matched pairs inside one initial state (pi0.5) / table 3 / stac_single #3 | cutoff | 100 | 200 | 100 |
| summary.md | A4. Matched pairs inside one initial state (pi0.5) / table 3 / tce #3 | cutoff | 100 | 200 | 100 |
| summary.md | A4. Matched pairs inside one initial state (pi0.5) / table 3 / stac_single #2 | cutoff | 0.5 | 100 | 99.5 |
| summary.md | A4. Matched pairs inside one initial state (pi0.5) / table 3 / tce #2 | cutoff | 0.5 | 100 | 99.5 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE4_pu | m = 2 #1 | 99.3 | 48.6 | -50.7 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE4_pu | m = 2 #2 | 97.2 | 46.6 | -50.6 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE4_pu | m = 2 #3 | 99.3 | 49.3 | -50 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / LIVING_ROOM_SCENE | m = 2 #3 | 88.1 | 48.6 | -39.5 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE3_tu | m = 2 #2 | 47.3 | 75 | 27.7 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE3_tu | m = 1 #3 | 74 | 100 | 26 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE4_pu | m = 1 #1 | 74.7 | 49.3 | -25.4 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE4_pu | m = 1 #2 | 73.6 | 48.3 | -25.3 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE4_pu | m = 1 #3 | 74.7 | 49.7 | -25 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE3_tu | m = 1 #1 | 62.5 | 85.3 | 22.8 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / SmolVLA | STAC-Single same-task q=0.25 #4 | 138761 | 138782 | 21 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / SmolVLA | replicate reference m=1 #4 | 138761 | 138782 | 21 |
| summary.md | P4b. Three policies on the same 500 scenes (LIBERO-10) / table 1 / SmolVLA | replicate reference m=1, AUROC % [init]  | 138761 | 138782 | 21 |
| summary.md | P4b. Three policies on the same 500 scenes (LIBERO-10) / table 2 / SmolVLA | x eps scored by y fraction, AUROC % #4 | 138761 | 138782 | 21 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / LIVING_ROOM_SCENE | m = 1 #3 | 69 | 49.3 | -19.7 |
| summary.md | A4. Matched pairs inside one initial state (pi0.5) / table 4 / stac_single (cumulative) | d=+50 #2 | 56 | 37 | -19 |
| summary.md | A4. Matched pairs inside one initial state (pi0.5) / table 4 / tce (per call) | d=+50 #2 | 56 | 37 | -19 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE3_tu | m = 2 #1 | 75.4 | 94.1 | 18.7 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / LIVING_ROOM_SCENE | m = 2 #1 | 63.4 | 45.8 | -17.6 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / LIVING_ROOM_SCENE | m = 2 #1 | 66.8 | 49.2 | -17.6 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / LIVING_ROOM_SCENE | m = 2 #3 | 81.1 | 64 | -17.1 |
| summary.md | A4. Matched pairs inside one initial state (pi0.5) / table 4 / stac_single (cumulative) | d=+40 #2 | 57 | 40 | -17 |
| summary.md | A4. Matched pairs inside one initial state (pi0.5) / table 4 / tce (per call) | d=+40 #2 | 57 | 40 | -17 |
| summary.md | ... 912 more | | | | |

Interval statements that changed: 734; 0 of them are differences (the zero test applies to these only, --zero-diff-only); **0 move between excluding and including zero** (DR1):

| file | row | column | before | after | before vs 0 | after vs 0 |
|---|---|---|---|---|---|---|

Files only after: `campaign_P4_status.csv`

Files only before: `campaign_P4_cells.csv`, `campaign_P4_correlation.csv`, `campaign_P4_cross_reference.csv`, `campaign_P4_type_agreement.csv`, `validation.md`, `validation_A1_betabinom_fits.csv`, `validation_A1_icc.csv`, `validation_A1_k_distribution.csv`, `validation_A2_oracle_ceiling.csv`, `validation_A2_reference_auroc.csv`, `validation_A4_event_aligned.csv`, `validation_A4_matched_pairs.csv`, `validation_A5_types.csv`, `validation_F_failures_per_task.csv`, `validation_F_k_vs_binomial.csv`, `validation_P2_cells.csv`, `validation_P2_correlation.csv`, `validation_P2_cross_reference.csv`, `validation_P3_level_table.csv`, `validation_P4_cells.csv`, `validation_P4_correlation.csv`, `validation_P4_cross_reference.csv`, `validation_P4_three_policies.csv`, `validation_P4_type_agreement.csv`

## `<AUDIT_ROOT>/results/rep_pi05_s012` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/rep_pi05_s012`

Directory summary: 20 files on both sides, 27423 numeric cells compared, 5261 different in 19 files, largest absolute difference 357885; only after: 1, only before: 24.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| episodes.csv | 17340 | 1501 | 340 | 924 / 924 |
| campaign_A4_matched_pairs.csv | 1980 | 1298 | 11 | 0 / 0 |
| summary.md | 1423 | 952 | 357885 | 118 / 367 |
| campaign_A4_event_aligned.csv | 1078 | 832 | 19 | 0 / 0 |
| campaign_A1_k_distribution.csv | 308 | 154 | 5.57873 | 0 / 0 |
| campaign_P2_cells.csv | 4500 | 120 | 3 | 0 / 0 |
| campaign_P2_correlation.csv | 231 | 101 | 3 | 0 / 0 |
| campaign_A1_icc.csv | 143 | 78 | 10 | 0 / 0 |
| campaign_A1_betabinom_fits.csv | 50 | 47 | 0.544342 | 0 / 0 |
| campaign_A5_types.csv | 126 | 38 | 48 | 0 / 0 |
| campaign_A2_oracle_ceiling.csv | 36 | 35 | 686 | 0 / 0 |
| campaign_F_failures_per_task.csv | 60 | 31 | 6 | 0 / 0 |
| labels_checks.json | 43 | 18 | 11 | 0 / 0 |
| campaign_P4_three_policies.csv | 18 | 16 | 10 | 9 / 9 |
| campaign_A2_reference_auroc.csv | 20 | 12 | 686 | 0 / 0 |
| campaign_F_k_vs_binomial.csv | 20 | 8 | 5.57873 | 0 / 0 |
| campaign_P2_cross_reference.csv | 12 | 8 | 686 | 0 / 0 |
| campaign_P2_type_agreement.csv | 7 | 7 | 19 | 0 / 0 |
| dataset_checks.json | 28 | 5 | 422 | 3 / 7 |
| campaign_P3_level_table.csv | 0 | 0 | 0 | 105 / 105 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | rho_task | 0.544342 | 0 | -0.544342 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | rho_task | 0.28345 | 0.71006 | 0.42661 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | rho_task | 0.119265 | 0.31991 | 0.200645 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | rho_task | 0.182657 | 0 | -0.182657 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | rho_task | 0.144791 | 0 | -0.144791 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | rho_task | 0.257095 | 0.345753 | 0.0886578 |
| campaign_A1_betabinom_fits.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | rho_task | 0.159278 | 0.233959 | 0.0746807 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | rho_task | 0.322479 | 0.27448 | -0.0479991 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | mu_task | 0.0872346 | 0.128437 | 0.0412023 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | task_rate | 0.0866667 | 0.126667 | 0.04 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | mu_task | 0.413525 | 0.452246 | 0.0387215 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | mu_common | 0.414047 | 0.451883 | 0.0378357 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | task_rate | 0.42 | 0.453333 | 0.0333333 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | rho_common | 0.204462 | 0.236528 | 0.0320667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | mu_common | 0.0924438 | 0.122412 | 0.0299683 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | task_rate | 0.0466667 | 0.0733333 | 0.0266667 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | mu_task | 0.0457829 | 0.070438 | 0.0246551 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | mu_common | 0.0323764 | 0.00838552 | -0.0239909 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | task_rate | 0.106667 | 0.0866667 | -0.02 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | task_rate | 0.0266667 | 0.00666667 | -0.02 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | mu_task | 0.0264058 | 0.00644145 | -0.0199644 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | mu_task | 0.105933 | 0.0860138 | -0.0199188 |
| campaign_A1_betabinom_fits.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | mu_common | 0.0684003 | 0.0528424 | -0.0155579 |
| campaign_A1_betabinom_fits.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | mu_task | 0.0664011 | 0.0527436 | -0.0136575 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | task_rate | 0.0266667 | 0.04 | 0.0133333 |
| campaign_A1_betabinom_fits.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | task_rate | 0.0666667 | 0.0533333 | -0.0133333 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | mu_task | 0.0263139 | 0.0386497 | 0.0123358 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | mu_common | 0.0251922 | 0.0354765 | 0.0102843 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | mu_common | 0.0484127 | 0.0580609 | 0.00964825 |
| campaign_A1_betabinom_fits.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | mu_common | 0.00844232 | 0.016741 | 0.00829864 |
| campaign_A1_betabinom_fits.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | mu_common | 0.0417656 | 0.0498596 | 0.00809396 |
| campaign_A1_betabinom_fits.csv | ... 7 more | | | | |
| campaign_A1_icc.csv | task=pooled | category=- | n_fail | 131 | 141 | 10 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | n_fail | 13 | 19 | 6 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | category=shifted | n_fail | 63 | 68 | 5 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shift | n_fail | 7 | 11 | 4 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | n_fail | 16 | 13 | -3 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | n_fail | 4 | 1 | -3 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | n_fail | 4 | 6 | 2 |
| campaign_A1_icc.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | n_fail | 10 | 8 | -2 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it |  | n_fail | 6 | 7 | 1 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shift | icc_pair_init_hi | 0.479167 | 1 | 0.520833 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shift | icc_anova_init_hi | 0.486014 | 1 | 0.513986 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | icc_anova | 0.5 | -0.00684932 | -0.506849 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | icc_pair | 0.493243 | -0.0135135 | -0.506757 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | icc_anova_init_lo | 0.478723 | -0.027972 | -0.506695 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | icc_pair_init_lo | 0.471831 | -0.0344828 | -0.506314 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | icc_anova_init_hi | 0.5 | 8.67362e-17 | -0.5 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | icc_pair_init_hi | 0.493243 | -0.00671141 | -0.499955 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shift | icc_pair | 0.250749 | 0.70569 | 0.454941 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shift | icc_anova | 0.258325 | 0.71044 | 0.452115 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | icc_anova_init_hi | 0.386648 | -0.00684932 | -0.393497 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | icc_pair_init_hi | 0.37931 | -0.0135135 | -0.392824 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shift | icc_anova_init_lo | -0.0208333 | 0.313084 | 0.333917 |
| campaign_A1_icc.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | category=shift | icc_pair_init_lo | -0.0273973 | 0.305556 | 0.332953 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | icc_pair | 0.157777 | 0.337083 | 0.179307 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | icc_anova | 0.165247 | 0.344548 | 0.179301 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | icc_anova | 0.139344 | -0.0352113 | -0.174556 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | icc_pair | 0.131944 | -0.0416667 | -0.173611 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | icc_anova_init_hi | 0.313084 | 0.140808 | -0.172276 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | icc_pair_init_hi | 0.305556 | 0.133403 | -0.172152 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | icc_anova | 0.167925 | -0.00398406 | -0.171909 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | icc_pair | 0.160448 | -0.0106682 | -0.171116 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | icc_pair_init_hi | 0.510261 | 0.612475 | 0.102214 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | icc_anova_init_hi | 0.516901 | 0.618253 | 0.101352 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | icc_anova_init_lo | -0.0179865 | -0.112833 | -0.0948469 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | icc_pair_init_lo | -0.0245713 | -0.118608 | -0.0940367 |
| campaign_A1_icc.csv | task=pooled | category=- | icc_anova_task_hi | 0.278176 | 0.372191 | 0.0940149 |
| campaign_A1_icc.csv | task=pooled | category=- | icc_pair_task_hi | 0.273821 | 0.367816 | 0.093995 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | icc_anova_init_lo | -0.105263 | -0.0175719 | 0.0876913 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | icc_pair_init_lo | -0.111111 | -0.0241597 | 0.0869514 |
| campaign_A1_icc.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | icc_pair | 0.229452 | 0.305556 | 0.0761035 |
| campaign_A1_icc.csv | ... 38 more | | | | |
| campaign_A1_k_distribution.csv | scope=pooled | binomial | 396.181 | 390.602 | -5.57873 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #2 | observed | 8 | 13 | 5 |
| campaign_A1_k_distribution.csv | scope=pooled #2 | observed | 51 | 56 | 5 |
| campaign_A1_k_distribution.csv | scope=pooled #3 | observed | 28 | 23 | -5 |
| campaign_A1_k_distribution.csv | scope=pooled #4 | observed | 8 | 13 | 5 |
| campaign_A1_k_distribution.csv | scope=pooled | observed | 413 | 408 | -5 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pud | binomial | 38.0941 | 33.3051 | -4.78907 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | observed | 18 | 14 | -4 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pud | binomial | 10.8443 | 14.4915 | 3.6472 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | binomial | 43.3216 | 39.7869 | -3.53464 |
| campaign_A1_k_distribution.csv | scope=pooled | betabinom_task | 411.987 | 408.521 | -3.46587 |
| campaign_A1_k_distribution.csv | scope=pooled #4 | betabinom_task | 10.5556 | 13.7054 | 3.14984 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #2 | binomial | 6.36191 | 9.44582 | 3.08391 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #3 | observed | 17 | 14 | -3 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_t | observed | 8 | 11 | 3 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_t | observed | 4 | 1 | -3 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_a | observed | 4 | 1 | -3 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_a | observed | 46 | 49 | 3 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | betabinom_task | 16.6363 | 13.664 | -2.97227 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_a | binomial | 46.1057 | 49.0067 | 2.90093 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_a | betabinom_task | 46.1428 | 49.04 | 2.8972 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_a | betabinom_common_icc | 46.1271 | 49.0082 | 2.88116 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_a | binomial | 3.78951 | 0.986711 | -2.8028 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_a | betabinom_task | 3.75445 | 0.95381 | -2.80064 |
| campaign_A1_k_distribution.csv | scope=pooled #4 | betabinom_common_icc | 9.12304 | 11.8404 | 2.71735 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pud | betabinom_common_icc | 39.4737 | 36.772 | -2.70167 |
| campaign_A1_k_distribution.csv | scope=pooled | betabinom_common_icc | 410.023 | 407.549 | -2.47422 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_t | binomial | 35.646 | 38.0941 | 2.44813 |
| campaign_A1_k_distribution.csv | scope=pooled #3 | binomial | 19.5288 | 21.9393 | 2.41049 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_a | betabinom_common_icc | 3.02387 | 0.76518 | -2.25869 |
| campaign_A1_k_distribution.csv | scope=pooled #2 | binomial | 80.4645 | 82.6273 | 2.16284 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pud | betabinom_task | 39.2398 | 37.1397 | -2.1001 |
| campaign_A1_k_distribution.csv | scope=pooled #2 | betabinom_common_icc | 56.8661 | 54.846 | -2.02008 |
| campaign_A1_k_distribution.csv | scope=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_c | betabinom_task | 41.9517 | 43.961 | 2.00937 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #2 | observed | 3 | 1 | -2 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #4 | observed | 0 | 2 | 2 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_c | observed | 0 | 2 | 2 |
| campaign_A1_k_distribution.csv | scope=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #4 | observed | 7 | 9 | 2 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_bask | observed | 4 | 6 | 2 |
| campaign_A1_k_distribution.csv | scope=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pud | observed | 0 | 2 | 2 |
| campaign_A1_k_distribution.csv | ... 114 more | | | | |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | pair_weight | 14999 | 15685 | 686 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | pair_weight | 14999 | 15685 | 686 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | pair_weight | 14999 | 15685 | 686 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task1 | 0.995536 | 0.5 | -0.495536 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task6 | 0.893763 | 0.5 | -0.393763 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task4 | 0.841011 | 0.5 | -0.341011 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task8 | 0.806504 | 0.897297 | 0.0907928 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task9 | 0.863724 | 0.919682 | 0.0559581 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task7 | 0.935917 | 0.984023 | 0.0481057 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task0 | 0.943256 | 0.990855 | 0.0475997 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | auroc | 0.821163 | 0.774578 | -0.0465848 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task7 | 0.947006 | 0.987751 | 0.0407448 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task4 | 0.857714 | 0.891611 | 0.0338974 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task9 | 0.888854 | 0.920565 | 0.0317113 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task9 | 0.893544 | 0.923021 | 0.0294767 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task3 | 0.830806 | 0.803145 | -0.0276611 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task4 | 0.854089 | 0.87653 | 0.0224415 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task2 | 0.521829 | 0.5 | -0.0218291 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task3 | 0.766178 | 0.78583 | 0.0196519 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task3 | 0.763022 | 0.781104 | 0.0180819 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task0 | 0.917362 | 0.9031 | -0.0142614 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | auroc | 0.846437 | 0.859614 | 0.0131767 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | auroc | 0.850641 | 0.863123 | 0.0124827 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task6 | 0.926499 | 0.93849 | 0.0119915 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task1 | 0.980455 | 0.969628 | -0.0108266 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task8 | 0.874006 | 0.863642 | -0.0103644 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task5 | 0.947006 | 0.93849 | -0.00851601 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task5 | 0.947869 | 0.941874 | -0.00599514 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task1 | 0.971151 | 0.97642 | 0.00526937 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task0 | 0.919748 | 0.924668 | 0.00492024 |
| campaign_A2_oracle_ceiling.csv | model=moments (task rate, pooled pairwise ICC) | task2 | 0.926499 | 0.93051 | 0.00401073 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task8 | 0.865842 | 0.861978 | -0.00386393 |
| campaign_A2_oracle_ceiling.csv | model=per-task beta-binomial | task5 | 0.959412 | 0.963273 | 0.00386083 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task6 | 0.921779 | 0.92397 | 0.00219125 |
| campaign_A2_oracle_ceiling.csv | model=common-rho beta-binomial | task2 | 0.912655 | 0.914835 | 0.0021799 |
| campaign_A2_reference_auroc.csv | score=E_m1 | n_pairs | 14999 | 15685 | 686 |
| campaign_A2_reference_auroc.csv | score=E_m2 | n_pairs | 14999 | 15685 | 686 |
| campaign_A2_reference_auroc.csv | score=E_m1 | task_hi | 0.647286 | 0.73088 | 0.0835938 |
| campaign_A2_reference_auroc.csv | score=E_m2 | task_hi | 0.729281 | 0.801946 | 0.0726648 |
| campaign_A2_reference_auroc.csv | score=E_m2 | task_lo | 0.566288 | 0.527405 | -0.0388832 |
| campaign_A2_reference_auroc.csv | score=E_m1 | init_hi | 0.646784 | 0.669709 | 0.0229249 |
| campaign_A2_reference_auroc.csv | score=E_m1 | task_lo | 0.54194 | 0.521523 | -0.0204174 |
| campaign_A2_reference_auroc.csv | score=E_m1 | auroc | 0.604974 | 0.622251 | 0.0172769 |
| campaign_A2_reference_auroc.csv | score=E_m1 | init_lo | 0.55737 | 0.567997 | 0.0106275 |
| campaign_A2_reference_auroc.csv | score=E_m2 | init_hi | 0.720422 | 0.725257 | 0.00483467 |
| campaign_A2_reference_auroc.csv | score=E_m2 | auroc | 0.666844 | 0.668473 | 0.00162861 |
| campaign_A2_reference_auroc.csv | score=E_m2 | init_lo | 0.597003 | 0.595879 | -0.0011239 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #11 | n_pairs | 56 | 37 | -19 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #11 | n_pairs | 56 | 37 | -19 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #10 | n_pairs | 57 | 40 | -17 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #10 | n_pairs | 57 | 40 | -17 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #6 | n_pairs | 65 | 49 | -16 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #8 | n_pairs | 61 | 45 | -16 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #6 | n_pairs | 65 | 49 | -16 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #8 | n_pairs | 61 | 45 | -16 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #5 | n_pairs | 66 | 51 | -15 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #9 | n_pairs | 58 | 43 | -15 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #5 | n_pairs | 66 | 51 | -15 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #9 | n_pairs | 58 | 43 | -15 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #4 | n_pairs | 70 | 56 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #11 | n_pairs | 24 | 10 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #2 | n_pairs | 31 | 17 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #4 | n_pairs | 29 | 15 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #5 | n_pairs | 28 | 14 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #6 | n_pairs | 28 | 14 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #7 | n_pairs | 28 | 14 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #8 | n_pairs | 28 | 14 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E | n_pairs | 31 | 17 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #4 | n_pairs | 70 | 56 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #11 | n_pairs | 24 | 10 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #2 | n_pairs | 31 | 17 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #4 | n_pairs | 29 | 15 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #5 | n_pairs | 28 | 14 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #6 | n_pairs | 28 | 14 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #7 | n_pairs | 28 | 14 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #8 | n_pairs | 28 | 14 | -14 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E | n_pairs | 31 | 17 | -14 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #7 | n_pairs | 61 | 48 | -13 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #10 | n_pairs | 25 | 12 | -13 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #3 | n_pairs | 29 | 16 | -13 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=grasp_fail | pairs=E #9 | n_pairs | 26 | 13 | -13 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #7 | n_pairs | 61 | 48 | -13 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #10 | n_pairs | 25 | 12 | -13 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #3 | n_pairs | 29 | 16 | -13 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=grasp_fail | pairs=E #9 | n_pairs | 26 | 13 | -13 |
| campaign_A4_event_aligned.csv | series=stac_single (cumulative) | fail_type=ALL | pairs=E #2 | n_pairs | 74 | 62 | -12 |
| campaign_A4_event_aligned.csv | series=tce (per call) | fail_type=ALL | pairs=E #2 | n_pairs | 74 | 62 | -12 |
| campaign_A4_event_aligned.csv | ... 792 more | | | | |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=tce | window=50 steps | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=tce | window=q=0.05 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=tce | window=q=0.10 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=tce | window=q=0.15 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=tce | window=q=0.25 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=tce | window=q=0.35 | fail_type=lost_object | pairs=E | n_pairs | 11 | 22 | 11 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=lost_object | pairs=E | n_pairs | 11 | 20 | 9 |
| campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=lost_object | pairs=E | n_pairs | 11 | 20 | 9 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=misplace | pairs=E | n_pairs | 12 | 20 | 8 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=misplace | pairs=E | n_pairs | 9 | 17 | 8 |
| campaign_A4_matched_pairs.csv | detector=tce | window=200 steps | fail_type=misplace | pairs=E | n_pairs | 12 | 20 | 8 |
| campaign_A4_matched_pairs.csv | detector=tce | window=q=0.50 | fail_type=misplace | pairs=E | n_pairs | 9 | 17 | 8 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=100 steps | fail_type=lost_object | pairs=E | n_inits | 6 | 13 | 7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=200 steps | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=50 steps | fail_type=lost_object | pairs=E | n_inits | 6 | 13 | 7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.05 | fail_type=lost_object | pairs=E | n_inits | 6 | 13 | 7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.10 | fail_type=lost_object | pairs=E | n_inits | 6 | 13 | 7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.15 | fail_type=lost_object | pairs=E | n_inits | 6 | 13 | 7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.25 | fail_type=lost_object | pairs=E | n_inits | 6 | 13 | 7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=lost_object | pairs=E | n_inits | 6 | 13 | 7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.35 | fail_type=misplace | pairs=E | n_pairs | 13 | 20 | 7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=grasp_fail | pairs=E | n_pairs | 41 | 34 | -7 |
| campaign_A4_matched_pairs.csv | detector=stac_single | window=q=0.50 | fail_type=lost_object | pairs=E | n_pairs | 8 | 15 | 7 |
| campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=grasp_fail | pairs=E | n_pairs | 49 | 42 | -7 |
| campaign_A4_matched_pairs.csv | detector=tce | window=100 steps | fail_type=lost_object | pairs=E | n_inits | 6 | 13 | 7 |
| campaign_A4_matched_pairs.csv | ... 1258 more | | | | |
| campaign_A5_types.csv | stat=dt_event_diff_init_same_type | n_pairs | 145 | 193 | 48 |
| campaign_A5_types.csv | stat=types_n3_k3 | n_pairs | 24 | 39 | 15 |
| campaign_A5_types.csv | stat=dt_event_same_init_any | n_pairs | 16 | 27 | 11 |
| campaign_A5_types.csv | stat=type_agreement | n_pairs | 52 | 62 | 10 |
| campaign_A5_types.csv | stat=types_n3_k2 | n_pairs | 56 | 46 | -10 |
| campaign_A5_types.csv | stat=types_n3_k1 | n_pairs | 51 | 56 | 5 |
| campaign_A5_types.csv | stat=dt_event_same_init_same_type | n_pairs | 11 | 15 | 4 |
| campaign_A5_types.csv | stat=types_n3_k1 | lost_object | 4 | 8 | 4 |
| campaign_A5_types.csv | stat=types_n3_k3 | grasp_fail | 10 | 14 | 4 |
| campaign_A5_types.csv | stat=types_n3_k3 | lost_object | 0 | 4 | 4 |
| campaign_A5_types.csv | stat=types_n3_k3 | undone | 2 | 6 | 4 |
| campaign_A5_types.csv | stat=types_n3_k1 | carry_no_place | 4 | 1 | -3 |
| campaign_A5_types.csv | stat=types_n3_k1 | grasp_fail | 15 | 12 | -3 |
| campaign_A5_types.csv | stat=types_n3_k1 | misplace | 5 | 8 | 3 |
| campaign_A5_types.csv | stat=types_n3_k1 | slow | 8 | 11 | 3 |
| campaign_A5_types.csv | stat=types_n3_k2 | lost_object | 3 | 6 | 3 |
| campaign_A5_types.csv | stat=types_n3_k2 | slow | 11 | 8 | -3 |
| campaign_A5_types.csv | stat=types_n3_k2 | stall | 3 | 0 | -3 |
| campaign_A5_types.csv | stat=dt_event_diff_init_same_type | median | 45 | 47 | 2 |
| campaign_A5_types.csv | stat=dt_event_same_init_same_type | median | 5 | 7 | 2 |
| campaign_A5_types.csv | stat=types_n3_k1 | articulation_fail | 1 | 3 | 2 |
| campaign_A5_types.csv | stat=types_n3_k1 | wrong_object | 3 | 1 | -2 |
| campaign_A5_types.csv | stat=types_n3_k2 | articulation_fail | 2 | 0 | -2 |
| campaign_A5_types.csv | stat=types_n3_k2 | undone | 4 | 2 | -2 |
| campaign_A5_types.csv | stat=types_n3_k3 | slow | 3 | 5 | 2 |
| campaign_A5_types.csv | stat=dt_event_same_init_any | median | 13 | 12 | -1 |
| campaign_A5_types.csv | stat=types_n3_k1 | undone | 7 | 8 | 1 |
| campaign_A5_types.csv | stat=types_n3_k2 | grasp_fail | 19 | 18 | -1 |
| campaign_A5_types.csv | stat=types_n3_k2 | other | 4 | 3 | -1 |
| campaign_A5_types.csv | stat=types_n3_k2 | wrong_object | 1 | 0 | -1 |
| campaign_A5_types.csv | stat=types_n3_k3 | carry_no_place | 2 | 1 | -1 |
| campaign_A5_types.csv | stat=types_n3_k3 | misplace | 4 | 5 | 1 |
| campaign_A5_types.csv | stat=types_n3_k3 | other | 0 | 1 | 1 |
| campaign_A5_types.csv | stat=type_agreement | kappa_lo | -0.0779984 | -0.121799 | -0.0438002 |
| campaign_A5_types.csv | stat=type_agreement | pe | 0.288245 | 0.312843 | 0.024598 |
| campaign_A5_types.csv | stat=type_agreement | kappa | 0.0813611 | 0.0611156 | -0.0202455 |
| campaign_A5_types.csv | stat=type_agreement | kappa_hi | 0.256887 | 0.242244 | -0.0146435 |
| campaign_A5_types.csv | stat=type_agreement | po | 0.346154 | 0.354839 | 0.00868486 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | failures | 13 | 19 | 6 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | failures | 63 | 68 | 5 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | failures | 7 | 11 | 4 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | cells_with_failure | 32 | 36 | 4 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | cells_with_2plus | 4 | 1 | -3 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | failures | 16 | 13 | -3 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | cells_with_failure | 4 | 1 | -3 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | failures | 4 | 1 | -3 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | cells_with_2plus | 1 | 4 | 3 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | cells_with_2plus | 2 | 4 | 2 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | failures | 4 | 6 | 2 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | cells_with_failure | 11 | 13 | 2 |
| campaign_F_failures_per_task.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | cells_with_failure | 8 | 6 | -2 |
| campaign_F_failures_per_task.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | failures | 10 | 8 | -2 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | cells_with_2plus | 1 | 0 | -1 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_cl | cells_with_failure | 1 | 2 | 1 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | cells_with_failure | 6 | 7 | 1 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | failures | 6 | 7 | 1 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | cells_with_2plus | 24 | 23 | -1 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | cells_with_2plus | 1 | 2 | 1 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | cells_with_failure | 3 | 4 | 1 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | cells_with_2plus | 1 | 0 | -1 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_baske | cells_with_failure | 5 | 6 | 1 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudd | fail_rate | 0.0866667 | 0.126667 | 0.04 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | fail_rate | 0.42 | 0.453333 | 0.0333333 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | fail_rate | 0.0466667 | 0.0733333 | 0.0266667 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_th | fail_rate | 0.106667 | 0.0866667 | -0.02 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_an | fail_rate | 0.0266667 | 0.00666667 | -0.02 |
| campaign_F_failures_per_task.csv | task=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ba | fail_rate | 0.0266667 | 0.04 | 0.0133333 |
| campaign_F_failures_per_task.csv | task=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ca | fail_rate | 0.0666667 | 0.0533333 | -0.0133333 |
| campaign_F_failures_per_task.csv | task=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it | fail_rate | 0.04 | 0.0466667 | 0.00666667 |
| campaign_F_k_vs_binomial.csv | row 1 | expected_binomial | 396.181 | 390.602 | -5.57873 |
| campaign_F_k_vs_binomial.csv | row 1 | observed | 413 | 408 | -5 |
| campaign_F_k_vs_binomial.csv | row 2 | observed | 51 | 56 | 5 |
| campaign_F_k_vs_binomial.csv | row 3 | observed | 28 | 23 | -5 |
| campaign_F_k_vs_binomial.csv | row 4 | observed | 8 | 13 | 5 |
| campaign_F_k_vs_binomial.csv | row 3 | expected_binomial | 19.5288 | 21.9393 | 2.41049 |
| campaign_F_k_vs_binomial.csv | row 2 | expected_binomial | 80.4645 | 82.6273 | 2.16284 |
| campaign_F_k_vs_binomial.csv | row 4 | expected_binomial | 3.82594 | 4.83133 | 1.00539 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #40 | k_pi05 | 0 | 3 | 3 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #37 | k_smolvla | 1 | 3 | 2 |
| campaign_P2_cells.csv | task_name=nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_t | k_pi05 | 0 | 2 | 2 |
| campaign_P2_cells.csv | task_name=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate | k_pi05 | 0 | 2 | 2 |
| campaign_P2_cells.csv | task_name=nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate | k_pi05 | 1 | 3 | 2 |
| campaign_P2_cells.csv | task_name=nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_t | k_pi05 | 2 | 0 | -2 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #20 | k_pi05 | 1 | 0 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #34 | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #40 | y | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #41 | k_pi05 | 1 | 2 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #47 | k_pi05 | 1 | 0 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it #48 | k_pi05 | 2 | 3 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_a | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_a | k_pi05 | 2 | 1 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_ | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_ | k_pi05 | 1 | 0 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_ | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #11 | k_pi05 | 3 | 2 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #12 | k_pi05 | 1 | 2 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #13 | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #18 | k_pi05 | 2 | 1 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #2 | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #24 | k_pi05 | 2 | 1 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #25 | k_pi05 | 2 | 3 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #26 | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #28 | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #28 | k_smolvla | 2 | 1 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #33 | k_smolvla | 2 | 1 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #35 | k_pi05 | 2 | 1 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #36 | k_pi05 | 2 | 3 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #40 | k_pi05 | 3 | 2 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #41 | k_pi05 | 1 | 2 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #45 | k_pi05 | 2 | 3 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #49 | k_pi05 | 1 | 0 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #5 | k_pi05 | 2 | 3 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #6 | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove #9 | k_smolvla | 4 | 3 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_ | k_pi05 | 0 | 1 | 1 |
| campaign_P2_cells.csv | task_name=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_ | k_pi05 | 2 | 1 | -1 |
| campaign_P2_cells.csv | task_name=nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_ | k_pi05 | 2 | 1 | -1 |
| campaign_P2_cells.csv | ... 80 more | | | | |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | hard_both | 0 | 3 | 3 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | hard_smolvla_only | 31 | 28 | -3 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | hard_neither | 45 | 43 | -2 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | hard_pi05_only | 2 | 4 | 2 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | hard_smolvla_only | 12 | 14 | 2 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | hard_neither | 28 | 30 | 2 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | hard_pi05_only | 3 | 1 | -2 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | hard_neither | 48 | 49 | 1 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_ | hard_pi05_only | 1 | 0 | -1 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | hard_both | 16 | 15 | -1 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | hard_neither | 14 | 13 | -1 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | hard_both | 1 | 0 | -1 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an | hard_smolvla_only | 18 | 19 | 1 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | hard_neither | 16 | 15 | -1 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | hard_pi05_only | 0 | 1 | 1 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | hard_neither | 41 | 42 | 1 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box | hard_pi05_only | 1 | 0 | -1 |
| campaign_P2_correlation.csv | task=pooled | hard_both | 18 | 19 | 1 |
| campaign_P2_correlation.csv | task=pooled | hard_pi05_only | 18 | 17 | -1 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | spearman_hi | -0.0665411 | 0.54142 | 0.607961 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | spearman_hi | 0.322067 | -0.167913 | -0.489979 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | pearson_hi | 0.313944 | -0.156983 | -0.470927 |
| campaign_P2_correlation.csv | task=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | pearson_hi | -0.0133868 | 0.31866 | 0.332047 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | spearman | -0.144615 | 0.177468 | 0.322083 |
| campaign_P2_correlation.csv | task=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | spearman_hi | 0.202699 | 0.509035 | 0.306336 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE3_turn_on_the_stove_and_put_the_mok | pearson_hi | -0.055695 | 0.227828 | 0.283523 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | spearman | 0.0517535 | -0.195562 | -0.247316 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | pearson_hi | 0.140398 | -0.101448 | -0.241846 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left | pearson | 0.0502283 | -0.190372 | -0.2406 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | spearman_hi | 0.168892 | -0.0484786 | -0.217371 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | pearson_lo | -0.0694105 | -0.284439 | -0.215028 |
| campaign_P2_correlation.csv | task=STUDY_SCENE1_pick_up_the_book_and_place_it_in_th | spearman | -0.0642685 | 0.14089 | 0.205159 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | pearson | -0.214318 | -0.0122023 | 0.202116 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | spearman_lo | -0.111049 | -0.300723 | -0.189675 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | pearson_hi | 0.150822 | 0.322927 | 0.172105 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | spearman | -0.0794142 | -0.250744 | -0.17133 |
| campaign_P2_correlation.csv | task=KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_t | pearson | -0.102526 | -0.267051 | -0.164524 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | pearson | 0.152355 | -0.0062324 | -0.158587 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plat | spearman_hi | 0.169147 | 0.321012 | 0.151865 |
| campaign_P2_correlation.csv | task=LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an | spearman | 0.145019 | -0.00042421 | -0.145444 |
| campaign_P2_correlation.csv | ... 61 more | | | | |
| campaign_P2_cross_reference.csv | scored=pi05 | score=smolvla_failure_fraction | n_pairs | 14999 | 15685 | 686 |
| campaign_P2_cross_reference.csv | scored=smolvla | score=pi05_failure_fraction | n_pairs | 138761 | 138782 | 21 |
| campaign_P2_cross_reference.csv | scored=smolvla | score=pi05_failure_fraction | init_lo | 0.485156 | 0.47688 | -0.00827536 |
| campaign_P2_cross_reference.csv | scored=smolvla | score=pi05_failure_fraction | auroc | 0.514475 | 0.507321 | -0.00715369 |
| campaign_P2_cross_reference.csv | scored=pi05 | score=smolvla_failure_fraction | init_lo | 0.484633 | 0.478133 | -0.00649985 |
| campaign_P2_cross_reference.csv | scored=smolvla | score=pi05_failure_fraction | init_hi | 0.544129 | 0.537776 | -0.0063529 |
| campaign_P2_cross_reference.csv | scored=pi05 | score=smolvla_failure_fraction | init_hi | 0.609101 | 0.615045 | 0.00594411 |
| campaign_P2_cross_reference.csv | scored=pi05 | score=smolvla_failure_fraction | auroc | 0.546703 | 0.546095 | -0.000608118 |
| campaign_P2_type_agreement.csv | row 1 | pairs | 320 | 339 | 19 |
| campaign_P2_type_agreement.csv | row 1 | cells | 55 | 62 | 7 |
| campaign_P2_type_agreement.csv | row 1 | kappa_lo | -0.0738451 | -0.023959 | 0.0498861 |
| campaign_P2_type_agreement.csv | row 1 | kappa | 0.0427835 | 0.0913185 | 0.048535 |
| campaign_P2_type_agreement.csv | row 1 | kappa_hi | 0.168116 | 0.206315 | 0.0381988 |
| campaign_P2_type_agreement.csv | row 1 | pe | 0.281772 | 0.253351 | -0.0284206 |
| campaign_P2_type_agreement.csv | row 1 | po | 0.3125 | 0.321534 | 0.00903392 |
| campaign_P4_three_policies.csv | policy=pi0.5 | source=this run | failures | 131 | 141 | 10 |
| campaign_P4_three_policies.csv | policy=SmolVLA | source=results/rep (A1, A2) | failures | 903 | 902 | -1 |
| campaign_P4_three_policies.csv | policy=pi0.5 | source=this run | icc_hi | 0.293568 | 0.339418 | 0.0458497 |
| campaign_P4_three_policies.csv | policy=pi0.5 | source=this run | icc_pair | 0.209947 | 0.244501 | 0.0345538 |
| campaign_P4_three_policies.csv | policy=pi0.5 | source=this run | ref_hi | 0.646784 | 0.669709 | 0.0229249 |
| campaign_P4_three_policies.csv | policy=pi0.5 | source=this run | icc_lo | 0.11474 | 0.135994 | 0.0212549 |
| campaign_P4_three_policies.csv | policy=pi0.5 | source=this run | ref_m1 | 0.604974 | 0.622251 | 0.0172769 |
| campaign_P4_three_policies.csv | policy=pi0.5 | source=this run | ref_lo | 0.55737 | 0.567997 | 0.0106275 |
| campaign_P4_three_policies.csv | policy=pi0.5 | source=this run | fail_rate | 0.0873333 | 0.094 | 0.00666667 |
| campaign_P4_three_policies.csv | policy=SmolVLA | source=results/rep (A1, A2) | icc_lo | 0.414643 | 0.414252 | -0.000390209 |
| campaign_P4_three_policies.csv | policy=SmolVLA | source=results/rep (A1, A2) | fail_rate | 0.328364 | 0.328 | -0.000363636 |
| campaign_P4_three_policies.csv | policy=SmolVLA | source=results/rep (A1, A2) | ref_lo | 0.707693 | 0.70756 | -0.000133111 |
| campaign_P4_three_policies.csv | policy=SmolVLA | source=results/rep (A1, A2) | icc_pair | 0.479218 | 0.479294 | 7.65669e-05 |
| campaign_P4_three_policies.csv | policy=SmolVLA | source=results/rep (A1, A2) | icc_hi | 0.529178 | 0.529254 | 7.64058e-05 |
| campaign_P4_three_policies.csv | policy=SmolVLA | source=results/rep (A1, A2) | ref_hi | 0.76487 | 0.764811 | -5.90359e-05 |
| campaign_P4_three_policies.csv | policy=SmolVLA | source=results/rep (A1, A2) | ref_m1 | 0.739858 | 0.739898 | 3.93637e-05 |
| dataset_checks.json | calls | calls_total | 84953 | 85375 | 422 |
| dataset_checks.json | row_layout_per_source.c6 | lean/2 rows | 1499 | 1500 | 1 |
| dataset_checks.json | status.c6 | crashed | 1 | 0 | -1 |
| dataset_checks.json | status.c6 | finished | 1499 | 1500 | 1 |
| dataset_checks.json | status.c6.per_seed | 1 | 499 | 500 | 1 |
| episodes.csv | uid=c6:nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ | T_steps | 156 | 496 | 340 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_ | T_steps | 497 | 254 | -243 |
| episodes.csv | uid=c6:nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ | T_steps | 413 | 186 | -227 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_ | T_steps | 498 | 284 | -214 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 234 | 448 | 214 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 265 | 471 | 206 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_ | T_steps | 249 | 437 | 188 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 475 | 289 | -186 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_ | T_steps | 462 | 279 | -183 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 403 | 221 | -182 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_bas | T_steps | 324 | 487 | 163 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_bas | T_steps | 482 | 323 | -159 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it| | T_steps | 309 | 458 | 149 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_ | T_steps | 406 | 262 | -144 |
| episodes.csv | uid=c6:nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ | T_steps | 199 | 342 | 143 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 381 | 239 | -142 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed1|init31 | key=nom_long | T_steps | 487 | 353 | -134 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_ | T_steps | 353 | 226 | -127 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 342 | 215 | -127 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 205 | 329 | 124 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 305 | 195 | -110 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 220 | 322 | 102 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 467 | 366 | -101 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 212 | 312 | 100 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_ | T_steps | 317 | 416 | 99 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_bas | T_steps | 322 | 227 | -95 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init46 | key=nom_long | T_steps | 367 | 458 | 91 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_cheese_box_in_ | T_steps | 348 | 257 | -91 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it| | T_steps | 249 | 336 | 87 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it| | T_steps | 285 | 368 | 83 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 441 | 358 | -83 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it|seed0|init30 | | T_steps | 315 | 233 | -82 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it| | T_steps | 375 | 457 | 82 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 252 | 334 | 82 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 230 | 311 | 81 |
| episodes.csv | uid=c6:nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove|seed0|init49 | key=nom_long | T_steps | 396 | 471 | 75 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 220 | 295 | 75 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pu | T_steps | 336 | 263 | -73 |
| episodes.csv | uid=c6:nom_long/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_ | T_steps | 248 | 318 | 70 |
| episodes.csv | uid=c6:nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_ | T_steps | 206 | 276 | 70 |
| episodes.csv | ... 1461 more | | | | |
| labels_checks.json | per_group.campaign | lost_object | 7 | 18 | 11 |
| labels_checks.json | per_group.campaign | success | 1369 | 1359 | -10 |
| labels_checks.json | (top) | replay_cond_mismatch_steps | 42 | 49 | 7 |
| labels_checks.json | (top) | replay_episodes_with_cond_mismatch | 42 | 48 | 6 |
| labels_checks.json | successes_per_task_for_deadlines.campaign | LIVING_ROOM_SCENE6_put_the_white_mug_on_ | 137 | 131 | -6 |
| labels_checks.json | successes_per_task_for_deadlines.campaign | KITCHEN_SCENE8_put_both_moka_pots_on_the | 87 | 82 | -5 |
| labels_checks.json | per_group.campaign | carry_no_place | 11 | 7 | -4 |
| labels_checks.json | per_group.campaign | misplace | 13 | 17 | 4 |
| labels_checks.json | successes_per_task_for_deadlines.campaign | KITCHEN_SCENE3_turn_on_the_stove_and_put | 143 | 139 | -4 |
| labels_checks.json | per_group.campaign | stall | 9 | 6 | -3 |
| labels_checks.json | per_group.campaign | undone | 13 | 16 | 3 |
| labels_checks.json | per_group.campaign | wrong_object | 4 | 1 | -3 |
| labels_checks.json | successes_per_task_for_deadlines.campaign | LIVING_ROOM_SCENE1_put_both_the_alphabet | 134 | 137 | 3 |
| labels_checks.json | successes_per_task_for_deadlines.campaign | LIVING_ROOM_SCENE5_put_the_white_mug_on_ | 146 | 149 | 3 |
| labels_checks.json | per_group.campaign | slow | 22 | 24 | 2 |
| labels_checks.json | successes_per_task_for_deadlines.campaign | LIVING_ROOM_SCENE2_put_both_the_alphabet | 146 | 144 | -2 |
| labels_checks.json | successes_per_task_for_deadlines.campaign | STUDY_SCENE1_pick_up_the_book_and_place_ | 140 | 142 | 2 |
| labels_checks.json | successes_per_task_for_deadlines.campaign | KITCHEN_SCENE6_put_the_yellow_and_white_ | 144 | 143 | -1 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / campaign | task prior pooled #4 | 549504 | 191619 | -357885 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / campaign | STAC-Single same-task q=0.25 #4 | 44538 | 15685 | -28853 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / campaign | replicate reference m=1 #4 | 44538 | 15685 | -28853 |
| summary.md | P4b. Three policies on the same 500 scenes (LIBERO-10) / table 2 / SmolVLA | y eps scored by x fraction, AUROC % #4 | 44538 | 15685 | -28853 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / SmolVLA | task prior pooled #4 | 1.66784e+06 | 1.6669e+06 | -945 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / campaign | failures | 864 | 141 | -723 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 1 / E, m = 1 | same-task pairs | 14999 | 15685 | 686 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 1 / E, m = 2 | same-task pairs | 14999 | 15685 | 686 |
| summary.md | P4b. Three policies on the same 500 scenes (LIBERO-10) / table 1 / this run | replicate reference m=1, AUROC % [init]  | 14999 | 15685 | 686 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / campaign | matched STAC-Single q=0.25 #4 | 520 | 158 | -362 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / campaign | matched STAC-Single q=0.50 #4 | 346 | 127 | -219 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / campaign | matched STAC-Single q=0.25 #5 | 260 | 79 | -181 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / campaign | matched STAC-Single q=0.50 #5 | 184 | 69 | -115 |
| summary.md | A4. Matched pairs inside one initial state (pi0.5) / table 3 / stac_single #3 | cutoff | 100 | 200 | 100 |
| summary.md | A4. Matched pairs inside one initial state (pi0.5) / table 3 / tce #3 | cutoff | 100 | 200 | 100 |
| summary.md | A4. Matched pairs inside one initial state (pi0.5) / table 3 / stac_single #2 | cutoff | 0.5 | 100 | 99.5 |
| summary.md | A4. Matched pairs inside one initial state (pi0.5) / table 3 / tce #2 | cutoff | 0.5 | 100 | 99.5 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE4_pu | m = 2 #1 | 99.3 | 48.6 | -50.7 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE4_pu | m = 2 #2 | 97.2 | 46.6 | -50.6 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE4_pu | m = 2 #3 | 99.3 | 49.3 | -50 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / LIVING_ROOM_SCENE | m = 2 #3 | 88.1 | 48.6 | -39.5 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE3_tu | m = 2 #2 | 47.3 | 75 | 27.7 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE3_tu | m = 1 #3 | 74 | 100 | 26 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE4_pu | m = 1 #1 | 74.7 | 49.3 | -25.4 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE4_pu | m = 1 #2 | 73.6 | 48.3 | -25.3 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE4_pu | m = 1 #3 | 74.7 | 49.7 | -25 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE3_tu | m = 1 #1 | 62.5 | 85.3 | 22.8 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / SmolVLA | STAC-Single same-task q=0.25 #4 | 138761 | 138782 | 21 |
| summary.md | P3. Level table, LIBERO-10, one row per policy (same definitions) / table 1 / SmolVLA | replicate reference m=1 #4 | 138761 | 138782 | 21 |
| summary.md | P4b. Three policies on the same 500 scenes (LIBERO-10) / table 1 / SmolVLA | replicate reference m=1, AUROC % [init]  | 138761 | 138782 | 21 |
| summary.md | P4b. Three policies on the same 500 scenes (LIBERO-10) / table 2 / SmolVLA | x eps scored by y fraction, AUROC % #4 | 138761 | 138782 | 21 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / LIVING_ROOM_SCENE | m = 1 #3 | 69 | 49.3 | -19.7 |
| summary.md | A4. Matched pairs inside one initial state (pi0.5) / table 4 / stac_single (cumulative) | d=+50 #2 | 56 | 37 | -19 |
| summary.md | A4. Matched pairs inside one initial state (pi0.5) / table 4 / tce (per call) | d=+50 #2 | 56 | 37 | -19 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / KITCHEN_SCENE3_tu | m = 2 #1 | 75.4 | 94.1 | 18.7 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / LIVING_ROOM_SCENE | m = 2 #1 | 63.4 | 45.8 | -17.6 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / LIVING_ROOM_SCENE | m = 2 #1 | 66.8 | 49.2 | -17.6 |
| summary.md | A2. Replicate reference as a pre-execution predictor (pi0.5) / table 2 / LIVING_ROOM_SCENE | m = 2 #3 | 81.1 | 64 | -17.1 |
| summary.md | A4. Matched pairs inside one initial state (pi0.5) / table 4 / stac_single (cumulative) | d=+40 #2 | 57 | 40 | -17 |
| summary.md | A4. Matched pairs inside one initial state (pi0.5) / table 4 / tce (per call) | d=+40 #2 | 57 | 40 | -17 |
| summary.md | ... 912 more | | | | |

Interval statements that changed: 734; 0 of them are differences (the zero test applies to these only, --zero-diff-only); **0 move between excluding and including zero** (DR1):

| file | row | column | before | after | before vs 0 | after vs 0 |
|---|---|---|---|---|---|---|

Files only after: `campaign_P4_status.csv`

Files only before: `campaign_P4_cells.csv`, `campaign_P4_correlation.csv`, `campaign_P4_cross_reference.csv`, `campaign_P4_type_agreement.csv`, `validation.md`, `validation_A1_betabinom_fits.csv`, `validation_A1_icc.csv`, `validation_A1_k_distribution.csv`, `validation_A2_oracle_ceiling.csv`, `validation_A2_reference_auroc.csv`, `validation_A4_event_aligned.csv`, `validation_A4_matched_pairs.csv`, `validation_A5_types.csv`, `validation_F_failures_per_task.csv`, `validation_F_k_vs_binomial.csv`, `validation_P2_cells.csv`, `validation_P2_correlation.csv`, `validation_P2_cross_reference.csv`, `validation_P3_level_table.csv`, `validation_P4_cells.csv`, `validation_P4_correlation.csv`, `validation_P4_cross_reference.csv`, `validation_P4_three_policies.csv`, `validation_P4_type_agreement.csv`

