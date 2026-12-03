**PARTIAL STAGE: S-A part 1 only (steps A01-A06, A08, A09; A07 run-level evidence models NOT run: valid tree J6 has 498 jobs missing). results/runlevel is not rebuilt and was hidden from the overlay.**

[exp-G0C] 2026-11-20 22:58. Real run `bash scripts/g0b_rebuild.sh S-A --only A01,A02,A03,A04,A05,A06,A08,A09` (checkpoint commit a093e8f, 0 failed steps, no GPU-0 assertion, log logs/gpu0_rerun/g0b_rebuild_S-A.log). Section A: byte-level check of every analysis file (scripts/g0c_filecheck.py; input links skipped). Section B: the master's numeric comparison (scripts/g0b_compare.py, unchanged; interval listings compare_S-A_part1_intervals_<d>.csv).

## A. Byte-level check against results_before_gpu0_rerun/

```
results/accounting: identical 4, DIFFER 0, only in new 0, only in snapshot 0
results/opvalue: identical 36, DIFFER 3, only in new 0, only in snapshot 0
  DIFFER: fig/frontier_all.pdf
  DIFFER: fig/frontier_all_v1.pdf
  DIFFER: fig/decomposition_10pct.pdf
results/review_tables: identical 15, DIFFER 0, only in new 0, only in snapshot 3
  only in snapshot: T2_clusters.csv
  only in snapshot: T2_intervals.csv
  only in snapshot: summary.md
results/gpu0_rerun/g0b_assembled/audit_CV: identical 11, DIFFER 1, only in new 0, only in snapshot 0
  DIFFER: summary.md
results/gpu0_rerun/g0b_assembled/audit_HS: identical 4, DIFFER 1, only in new 0, only in snapshot 0
  DIFFER: summary.md
results/gpu0_rerun/g0b_assembled/audit_P: identical 8, DIFFER 0, only in new 0, only in snapshot 0
results/gpu0_rerun/g0b_assembled/expB: identical 22, DIFFER 3, only in new 0, only in snapshot 0
  DIFFER: raw_scores.md
  DIFFER: train_summary.json
  DIFFER: probe_scores.md
installed top-level files of results/audit_CV equal to the assembled root's: yes
installed top-level files of results/audit_HS equal to the assembled root's: yes
installed top-level files of results/audit_P equal to the assembled root's: yes
installed top-level files of results/expB equal to the assembled root's: yes
results/table1_repro.json: byte-identical
results/table1_repro_table.md: byte-identical
results/table1_repro.md: generated part byte-identical; the hand-written "## Notes / findings" section (not produced by make_table1.py) re-appended by scripts/g0c_table1_notes.py with a provenance line
```

Every differing file, explained (no number of a table or draft is among them):
- `audit_CV/summary.md` line 3 (provenance line): devices `{'cuda:0': 336, 'cuda:1': 288}` and train time 56.6 vs 38.9 GPU-process-h. The 336 re-runs record the LOGICAL device `cuda:0` (run with CUDA_VISIBLE_DEVICES=1; `gpu0_rerun_meta.json` says physical_gpu 1); they ran slower on a shared GPU 1. Misleading label, not a GPU-0 run.
- `audit_HS/summary.md`: (i) the "(exp C) ActProbe `full`" row of each of the 4 cells is now filled (e.g. π0.5-S seen 76.6 ± 0.3 / 77.5); the snapshot shows "—" because the original hs_summary.py ran at 03:59 on 11-18, before audit_CV/metrics_summary.csv was completed (05:14). The values are copies of audit_CV numbers (byte-identical file). (ii) the training wall-time column.
- `expB/raw_scores.md`, `probe_scores.md`, `train_summary.json`: wall times only (identical after masking the wall-time column / `wall_s` keys).
- `opvalue/fig/*.pdf`: PDF creation timestamps; the PNGs are byte-identical.
- `review_tables/T2_*.csv`, `summary.md`: written by step C37 (stage S-C2), not by S-A.

Fixes in the machinery that this run needed (originals in scratch/g0c/orig/): `--only` limited to the selected steps' outputs and noted in every marker; incomplete valid tree J6 hidden from real overlays; J3 trees as link farms (Path.rglob in Python 3.11 does not enter symlinked directories: audit_sanity.py found 5 of 32 cells in the dry run); expB outputs of A05 not linked from valid/J4 (the step wrote through the link into the real results/expB; stopped by the guard in the dry run); A08 re-creates the `*_v1.*` copies of the v1 decision analysis (all reproduced exactly, which also confirms the reconstructed v1 flags).

## B. Numeric comparison by the master (scripts/g0b_compare.py)

Built 2026-11-20 22:55:48 by scripts/g0b_rebuild.sh; commit a093e8f; failed steps 0; steps: A01 A02 A03 A04 A05 A06 A08 A09

## `<AUDIT_ROOT>/results/accounting` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/accounting`

Directory summary: 4 files on both sides, 493 numeric cells compared, 0 different in 0 files, largest absolute difference 0; only after: 0, only before: 0.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| alarms_thirds.md | 176 | 0 | 0 | 0 / 0 |
| model.csv | 125 | 0 | 0 | 0 / 0 |
| model.md | 118 | 0 | 0 | 0 / 0 |
| prior_sample_size.md | 74 | 0 | 0 | 0 / 0 |

## `<AUDIT_ROOT>/results/gpu0_rerun/g0b_assembled/audit_CV` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/audit_CV`

Directory summary: 12 files on both sides, 1140619 numeric cells compared, 0 different in 0 files, largest absolute difference 0; only after: 0, only before: 0.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| alarms.md | 3466 | 0 | 0 | 0 / 0 |
| alarms_agg.csv | 1860 | 0 | 0 | 0 / 0 |
| alarms_fold.csv | 8736 | 0 | 0 | 0 / 0 |
| alarms_sweep.csv | 87360 | 0 | 0 | 0 / 0 |
| alarms_task.csv | 30672 | 0 | 0 | 0 / 0 |
| bootstrap.csv | 11600 | 0 | 0 | 0 / 0 |
| bootstrap.md | 5800 | 0 | 0 | 0 / 0 |
| metrics_long.csv | 900240 | 0 | 0 | 0 / 0 |
| metrics_summary.csv | 84000 | 0 | 0 | 0 / 0 |
| sanity.json | 136 | 0 | 0 | 0 / 0 |
| sanity.md | 194 | 0 | 0 | 0 / 0 |
| summary.md | 6555 | 0 | 0 | 0 / 0 |

## `<AUDIT_ROOT>/results/gpu0_rerun/g0b_assembled/audit_HS` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/audit_HS`

Directory summary: 5 files on both sides, 577139 numeric cells compared, 14 different in 1 files, largest absolute difference 194; only after: 0, only before: 4.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| summary.md | 2243 | 14 | 194 | 75 / 3 |
| bootstrap.csv | 1984 | 0 | 0 | 0 / 0 |
| metrics_long.csv | 520000 | 0 | 0 | 0 / 0 |
| metrics_summary.csv | 52800 | 0 | 0 | 0 / 0 |
| sanity.json | 112 | 0 | 0 | 0 / 0 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| summary.md | Training runs / table 1 / safe_mlp | train s mean [max] #2 | 145 | 339 | 194 |
| summary.md | Training runs / table 1 / safe_lstm | train s mean [max] #2 | 270 | 461 | 191 |
| summary.md | Training runs / table 1 / safe_lstm #2 | train s mean [max] #2 | 164 | 323 | 159 |
| summary.md | Training runs / table 1 / safe_lstm | train s mean [max] #1 | 200 | 328 | 128 |
| summary.md | Training runs / table 1 / safe_mlp #2 | train s mean [max] #2 | 84 | 204 | 120 |
| summary.md | Training runs / table 1 / safe_mlp | train s mean [max] #1 | 105 | 207 | 102 |
| summary.md | Training runs / table 1 / safe_mlp #2 | train s mean [max] #1 | 60 | 139 | 79 |
| summary.md | Training runs / table 1 / safe_lstm #2 | train s mean [max] #1 | 139 | 214 | 75 |
| summary.md | Training runs / table 1 / safe_mlp_tdqc | train s mean [max] #2 | 100 | 162 | 62 |
| summary.md | Training runs / table 1 / safe_mlp_tdqc #2 | train s mean [max] #2 | 38 | 68 | 30 |
| summary.md | Training runs / table 1 / safe_lstm_tdqc | train s mean [max] #2 | 141 | 165 | 24 |
| summary.md | Training runs / table 1 / safe_mlp_tdqc | train s mean [max] #1 | 68 | 92 | 24 |
| summary.md | Training runs / table 1 / safe_mlp_tdqc #2 | train s mean [max] #1 | 23 | 36 | 13 |
| summary.md | Training runs / table 1 / safe_lstm_tdqc | train s mean [max] #1 | 121 | 125 | 4 |

Files only before: `alignment_pi05_robocasa.json`, `alignment_pi05_robocasa_multistage.json`, `taskid_pi05_robocasa.json`, `taskid_pi05_robocasa_multistage.json`

## `<AUDIT_ROOT>/results/gpu0_rerun/g0b_assembled/audit_P` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/audit_P`

Directory summary: 8 files on both sides, 93444 numeric cells compared, 0 different in 0 files, largest absolute difference 0; only after: 0, only before: 1612.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| bootstrap.csv | 1728 | 0 | 0 | 0 / 0 |
| bootstrap.md | 1296 | 0 | 0 | 0 / 0 |
| metrics_long.csv | 85050 | 0 | 0 | 0 / 0 |
| pair_fractions.csv | 810 | 0 | 0 | 0 / 0 |
| sanity_gate.csv | 318 | 0 | 0 | 0 / 0 |
| snap_log.csv | 1890 | 0 | 0 | 0 / 0 |
| summary.md | 2352 | 0 | 0 | 0 / 0 |
| unseen_overlap.md | 0 | 0 | 0 | 0 / 0 |

Files only before: `_sanity/cpu/pi0_libero/allseen_run_1/full/episodes.json`, `_sanity/cpu/pi0_libero/allseen_run_1/full/history.json`, `_sanity/cpu/pi0_libero/allseen_run_1/full/result.json`, `_sanity/cpu/pi0_libero/allseen_run_1/full/val_episodes.json`, `_sanity/cpu/pi0_libero/allseen_run_1/full/val_meta.json`, `_sanity/gpu/pi0_libero/allseen_run_1/full/episodes.json`, `_sanity/gpu/pi0_libero/allseen_run_1/full/history.json`, `_sanity/gpu/pi0_libero/allseen_run_1/full/result.json`, `_sanity/gpu0/pi0_libero/allseen_run_1/full/episodes.json`, `_sanity/gpu0/pi0_libero/allseen_run_1/full/history.json`, `_sanity/gpu0/pi0_libero/allseen_run_1/full/result.json`, `_sanity/gpu0/pi0_libero/allseen_run_1/full/val_episodes.json`, `_sanity/gpu0/pi0_libero/allseen_run_1/full/val_meta.json`, `_timing/cpu_n1/job1/pi05_robocasa/allseen_run_1/full/episodes.json`, `_timing/cpu_n1/job1/pi05_robocasa/allseen_run_1/full/history.json`, `_timing/cpu_n1/job1/pi05_robocasa/allseen_run_1/full/result.json`, `_timing/cpu_n4/job1/pi05_robocasa/allseen_run_1/full/episodes.json`, `_timing/cpu_n4/job1/pi05_robocasa/allseen_run_1/full/history.json`, `_timing/cpu_n4/job1/pi05_robocasa/allseen_run_1/full/result.json`, `_timing/cpu_n4/job2/pi05_robocasa/allseen_run_1/full/episodes.json`, `_timing/cpu_n4/job2/pi05_robocasa/allseen_run_1/full/history.json`, `_timing/cpu_n4/job2/pi05_robocasa/allseen_run_1/full/result.json`, `_timing/cpu_n4/job3/pi05_robocasa/allseen_run_1/full/episodes.json`, `_timing/cpu_n4/job3/pi05_robocasa/allseen_run_1/full/history.json`, `_timing/cpu_n4/job3/pi05_robocasa/allseen_run_1/full/result.json`, `_timing/cpu_n4/job4/pi05_robocasa/allseen_run_1/full/episodes.json`, `_timing/cpu_n4/job4/pi05_robocasa/allseen_run_1/full/history.json`, `_timing/cpu_n4/job4/pi05_robocasa/allseen_run_1/full/result.json`, `_timing/cpu_n8/job1/pi05_robocasa/allseen_run_1/full/episodes.json`, `_timing/cpu_n8/job1/pi05_robocasa/allseen_run_1/full/history.json`, `_timing/cpu_n8/job1/pi05_robocasa/allseen_run_1/full/result.json`, `_timing/cpu_n8/job2/pi05_robocasa/allseen_run_1/full/episodes.json`, `_timing/cpu_n8/job2/pi05_robocasa/allseen_run_1/full/history.json`, `_timing/cpu_n8/job2/pi05_robocasa/allseen_run_1/full/result.json`, `_timing/cpu_n8/job3/pi05_robocasa/allseen_run_1/full/episodes.json`, `_timing/cpu_n8/job3/pi05_robocasa/allseen_run_1/full/history.json`, `_timing/cpu_n8/job3/pi05_robocasa/allseen_run_1/full/result.json`, `_timing/cpu_n8/job4/pi05_robocasa/allseen_run_1/full/episodes.json`, `_timing/cpu_n8/job4/pi05_robocasa/allseen_run_1/full/history.json`, `_timing/cpu_n8/job4/pi05_robocasa/allseen_run_1/full/result.json`, `_timing/cpu_n8/job5/pi05_robocasa/allseen_run_1/full/episodes.json`, `_timing/cpu_n8/job5/pi05_robocasa/allseen_run_1/full/history.json`, `_timing/cpu_n8/job5/pi05_robocasa/allseen_run_1/full/result.json`, `_timing/cpu_n8/job6/pi05_robocasa/allseen_run_1/full/episodes.json`, `_timing/cpu_n8/job6/pi05_robocasa/allseen_run_1/full/history.json`, `_timing/cpu_n8/job6/pi05_robocasa/allseen_run_1/full/result.json`, `_timing/cpu_n8/job7/pi05_robocasa/allseen_run_1/full/episodes.json`, `_timing/cpu_n8/job7/pi05_robocasa/allseen_run_1/full/history.json`, `_timing/cpu_n8/job7/pi05_robocasa/allseen_run_1/full/result.json`, `_timing/cpu_n8/job8/pi05_robocasa/allseen_run_1/full/episodes.json`, `_timing/cpu_n8/job8/pi05_robocasa/allseen_run_1/full/history.json`, `_timing/cpu_n8/job8/pi05_robocasa/allseen_run_1/full/result.json`, `_timing/gpu_groot_n1/job1/groot_robocasa/allseen_run_1/full/episodes.json`, `_timing/gpu_groot_n1/job1/groot_robocasa/allseen_run_1/full/history.json`, `_timing/gpu_groot_n1/job1/groot_robocasa/allseen_run_1/full/result.json`, `_timing/gpu_groot_n4/job1/groot_robocasa/allseen_run_1/full/episodes.json`, `_timing/gpu_groot_n4/job1/groot_robocasa/allseen_run_1/full/history.json`, `_timing/gpu_groot_n4/job1/groot_robocasa/allseen_run_1/full/result.json`, `_timing/gpu_groot_n4/job2/groot_robocasa/allseen_run_1/full/episodes.json`, `_timing/gpu_groot_n4/job2/groot_robocasa/allseen_run_1/full/history.json` ... (1612 in total)

## `<AUDIT_ROOT>/results/gpu0_rerun/g0b_assembled/expB` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/expB`

Directory summary: 6 files on both sides, 60243 numeric cells compared, 108 different in 2 files, largest absolute difference 476; only after: 0, only before: 2.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| train_summary.json | 1950 | 90 | 242.678 | 0 / 0 |
| probe_scores.md | 10083 | 18 | 476 | 0 / 0 |
| descriptives.md | 582 | 0 | 0 | 0 / 0 |
| probe_scores_long.csv | 31752 | 0 | 0 | 0 / 0 |
| raw_scores.md | 5292 | 0 | 0 | 0 / 0 |
| raw_scores_long.csv | 10584 | 0 | 0 | 0 / 0 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / full #2 | wall s (sum) | 988 | 1464 | 476 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / full | wall s (sum) | 668 | 1123 | 455 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / lang_only #2 | wall s (sum) | 451 | 906 | 455 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / feat_only #2 | wall s (sum) | 347 | 728 | 381 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / lang_time #2 | wall s (sum) | 313 | 629 | 316 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / no_lang | wall s (sum) | 569 | 885 | 316 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / no_lang #2 | wall s (sum) | 404 | 696 | 292 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / time_only #2 | wall s (sum) | 245 | 458 | 213 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / time_only | wall s (sum) | 281 | 471 | 190 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / time_only #3 | wall s (sum) | 152 | 317 | 165 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / lang_only #3 | wall s (sum) | 144 | 302 | 158 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / feat_only | wall s (sum) | 599 | 740 | 141 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / lang_time #3 | wall s (sum) | 171 | 307 | 136 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / lang_only | wall s (sum) | 349 | 468 | 119 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / lang_time | wall s (sum) | 271 | 388 | 117 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / full #3 | wall s (sum) | 122 | 233 | 111 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / no_lang #3 | wall s (sum) | 102 | 192 | 90 |
| probe_scores.md | Training splits (summed over the 5 folds) and early stopping / table 1 / feat_only #3 | wall s (sum) | 109 | 195 | 86 |
| train_summary.json | T1-unseen_lang_only[2] | wall_s | 131.41 | 374.088 | 242.678 |
| train_summary.json | T1-seen_full[1] | wall_s | 205.511 | 410.28 | 204.769 |
| train_summary.json | T1-unseen_full[2] | wall_s | 75.2452 | 239.909 | 164.664 |
| train_summary.json | T1-seen_no_lang[0] | wall_s | 146.545 | 272.069 | 125.524 |
| train_summary.json | T1-unseen_feat_only[0] | wall_s | 52.259 | 175.19 | 122.931 |
| train_summary.json | T1-unseen_no_lang[2] | wall_s | 46.2795 | 159.724 | 113.445 |
| train_summary.json | T1-unseen_lang_time[3] | wall_s | 42.8242 | 146.392 | 103.567 |
| train_summary.json | T1-seen_full[0] | wall_s | 113.663 | 212.784 | 99.1217 |
| train_summary.json | T1-unseen_feat_only[4] | wall_s | 34.5769 | 126.959 | 92.3825 |
| train_summary.json | T1-unseen_lang_only[3] | wall_s | 44.6631 | 133.939 | 89.2763 |
| train_summary.json | T1-unseen_full[4] | wall_s | 284.157 | 372.91 | 88.7527 |
| train_summary.json | T1-seen_no_lang[4] | wall_s | 108.023 | 196.715 | 88.6914 |
| train_summary.json | T1-seen_feat_only[3] | wall_s | 82.4333 | 169.199 | 86.7656 |
| train_summary.json | T1-seen_full[4] | wall_s | 101.079 | 187.523 | 86.4431 |
| train_summary.json | T1-unseen_lang_only[0] | wall_s | 155.382 | 236.976 | 81.5937 |
| train_summary.json | T1-unseen_feat_only[1] | wall_s | 32.2577 | 113.847 | 81.5896 |
| train_summary.json | T1-seen_no_lang[3] | wall_s | 87.3439 | 168.806 | 81.4622 |
| train_summary.json | T1-unseen_full[1] | wall_s | 299.263 | 377.992 | 78.7289 |
| train_summary.json | T1-unseen_lang_time[0] | wall_s | 32.2237 | 109.513 | 77.2894 |
| train_summary.json | T1-unseen_full[0] | wall_s | 302.375 | 377.66 | 75.2854 |
| train_summary.json | T1-unseen_no_lang[1] | wall_s | 27.6342 | 100.607 | 72.9732 |
| train_summary.json | T1-seen_time_only[0] | wall_s | 27.1572 | 97.9779 | 70.8208 |
| train_summary.json | T1-unseen_full[3] | wall_s | 27.1635 | 95.5835 | 68.42 |
| train_summary.json | T1-unseen_time_only[1] | wall_s | 39.0361 | 105.09 | 66.0536 |
| train_summary.json | T1-seen_lang_time[2] | wall_s | 31.4935 | 95.987 | 64.4935 |
| train_summary.json | T1-unseen_lang_time[2] | wall_s | 166.996 | 231.257 | 64.2612 |
| train_summary.json | T1-unseen_time_only[2] | wall_s | 35.1875 | 94.8223 | 59.6348 |
| train_summary.json | T1-seen_time_only[3] | wall_s | 50.6732 | 105.89 | 55.2172 |
| train_summary.json | T1-unseen_lang_time[4] | wall_s | 25.0011 | 74.8714 | 49.8704 |
| train_summary.json | T2-generic_time_only[4] | wall_s | 30.5708 | 77.1414 | 46.5705 |
| train_summary.json | T1-unseen_no_lang[4] | wall_s | 133.704 | 179.092 | 45.3883 |
| train_summary.json | T1-seen_time_only[4] | wall_s | 18.5656 | 63.6236 | 45.058 |
| train_summary.json | T1-seen_lang_only[1] | wall_s | 18.4116 | 63.1784 | 44.7668 |
| train_summary.json | T2-generic_time_only[0] | wall_s | 29.4299 | 73.9769 | 44.547 |
| train_summary.json | T1-seen_feat_only[2] | wall_s | 54.2034 | 98.6613 | 44.4579 |
| train_summary.json | T1-seen_full[3] | wall_s | 180.019 | 223.796 | 43.7778 |
| train_summary.json | T2-generic_lang_time[2] | wall_s | 27.788 | 71.0276 | 43.2395 |
| train_summary.json | T1-unseen_feat_only[2] | wall_s | 114.115 | 156.577 | 42.4621 |
| train_summary.json | T1-unseen_feat_only[3] | wall_s | 113.713 | 155.641 | 41.9274 |
| train_summary.json | T2-generic_lang_only[4] | wall_s | 24.7592 | 66.0753 | 41.3161 |
| train_summary.json | ... 50 more | | | | |

Interval statements that changed: 5184; 3888 of them are differences (the zero test applies to these only, --zero-diff-only); **0 move between excluding and including zero** (DR1):

| file | row | column | before | after | before vs 0 | after vs 0 |
|---|---|---|---|---|---|---|
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=a_wrong_v | ci | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=a_wrong_v | ci2 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=a_wrong_v | ci3 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=a_wrong_v | ci | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=a_wrong_v | ci2 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=a_wrong_v | ci3 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=b_other_v | ci | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=b_other_v | ci2 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=b_other_v | ci3 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=b_other_v | ci | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=b_other_v | ci2 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=b_other_v | ci3 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=c_anyfail | ci | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=c_anyfail | ci2 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=c_anyfail | ci3 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=c_anyfail | ci | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=c_anyfail | ci2 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=all | contrast=c_anyfail | ci3 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=a_wrong_vs | ci | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=a_wrong_vs | ci2 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=a_wrong_vs | ci3 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=a_wrong_vs | ci | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=a_wrong_vs | ci2 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=a_wrong_vs | ci3 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=b_other_vs | ci | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=b_other_vs | ci2 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=b_other_vs | ci3 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=b_other_vs | ci | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=b_other_vs | ci2 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=b_other_vs | ci3 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=c_anyfail_ | ci | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=c_anyfail_ | ci2 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=c_anyfail_ | ci3 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=c_anyfail_ | ci | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=c_anyfail_ | ci2 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=cf | contrast=c_anyfail_ | ci3 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=nominal+para | contrast= | ci | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=nominal+para | contrast= | ci2 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=nominal+para | contrast= | ci3 | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |
| probe_scores_long.csv | protocol=T1-seen | detector=feat_only | window=K1 | set=nominal+para | contrast= | ci | [nan, nan] | [nan, nan] | excludes 0 | excludes 0 |

Files only before: `dataset.json`, `embedding_validation.json`

## `<AUDIT_ROOT>/results/opvalue` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/opvalue`

Directory summary: 28 files on both sides, 1711472 numeric cells compared, 0 different in 0 files, largest absolute difference 0; only after: 0, only before: 0.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| best_combo.json | 0 | 0 | 0 | 0 / 0 |
| bootstrap.csv | 2100 | 0 | 0 | 0 / 0 |
| decomposition.csv | 280 | 0 | 0 | 0 / 0 |
| fallback.csv | 10500 | 0 | 0 | 0 / 0 |
| fallback_v1.csv | 10500 | 0 | 0 | 0 / 0 |
| frontier.csv | 1064320 | 0 | 0 | 0 / 0 |
| frontier_v1.csv | 159432 | 0 | 0 | 0 / 0 |
| hs_bootstrap.csv | 1400 | 0 | 0 | 0 / 0 |
| hs_frontier.csv | 314640 | 0 | 0 | 0 / 0 |
| hs_info.json | 42 | 0 | 0 | 0 / 0 |
| hs_selected.csv | 2088 | 0 | 0 | 0 / 0 |
| sanity.json | 224 | 0 | 0 | 0 / 0 |
| sanity_v1.json | 585 | 0 | 0 | 0 / 0 |
| selected.csv | 9000 | 0 | 0 | 0 / 0 |
| selected_v1.csv | 7040 | 0 | 0 | 0 / 0 |
| summary.md | 3637 | 0 | 0 | 0 / 0 |
| summary_hs.md | 604 | 0 | 0 | 0 / 0 |
| summary_unseen.md | 1008 | 0 | 0 | 0 / 0 |
| summary_unseen2.md | 1040 | 0 | 0 | 0 / 0 |
| summary_v1.md | 2313 | 0 | 0 | 0 / 0 |
| unseen2_alarmtiming.csv | 210 | 0 | 0 | 0 / 0 |
| unseen2_bootstrap.csv | 2800 | 0 | 0 | 0 / 0 |
| unseen2_frontier.csv | 101000 | 0 | 0 | 0 / 0 |
| unseen2_selected.csv | 2880 | 0 | 0 | 0 / 0 |
| unseen_bootstrap.csv | 700 | 0 | 0 | 0 / 0 |
| unseen_frontier.csv | 11400 | 0 | 0 | 0 / 0 |
| unseen_info.json | 109 | 0 | 0 | 0 / 0 |
| unseen_selected.csv | 1620 | 0 | 0 | 0 / 0 |

## `<AUDIT_ROOT>/results/review_tables` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/review_tables`

Directory summary: 15 files on both sides, 10700 numeric cells compared, 0 different in 0 files, largest absolute difference 0; only after: 0, only before: 3.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| T1_cells.csv | 1080 | 0 | 0 | 0 / 0 |
| T1_means.csv | 1116 | 0 | 0 | 0 / 0 |
| T3_decision10.csv | 540 | 0 | 0 | 0 / 0 |
| T3_matched.csv | 600 | 0 | 0 | 0 / 0 |
| T3_matched_diffs.csv | 500 | 0 | 0 | 0 / 0 |
| T4a_original_partitions.csv | 108 | 0 | 0 | 0 / 0 |
| T4b_actprobe_pi05.csv | 192 | 0 | 0 | 0 / 0 |
| T4c_safe_own.csv | 238 | 0 | 0 | 0 / 0 |
| T5_success_rates.csv | 48 | 0 | 0 | 0 / 0 |
| T6_loo.csv | 2812 | 0 | 0 | 0 / 0 |
| T6_summary.csv | 220 | 0 | 0 | 0 / 0 |
| T7_unseen_far.csv | 300 | 0 | 0 | 0 / 0 |
| T8_hard_tasks.csv | 396 | 0 | 0 | 0 / 0 |
| T8_hard_third.csv | 150 | 0 | 0 | 0 / 0 |
| boot_official_q25.csv | 2400 | 0 | 0 | 0 / 0 |

Files only before: `T2_clusters.csv`, `T2_intervals.csv`, `summary.md`

## `<AUDIT_ROOT>/results/table1_repro.json` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/table1_repro.json`

Directory summary: 1 files on both sides, 220 numeric cells compared, 0 different in 0 files, largest absolute difference 0; only after: 0, only before: 0.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| table1_repro.json | 220 | 0 | 0 | 0 / 0 |

## `<AUDIT_ROOT>/results/table1_repro.md` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/table1_repro.md`

Directory summary: 1 files on both sides, 338 numeric cells compared, 0 different in 0 files, largest absolute difference 0; only after: 0, only before: 0.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| table1_repro.md | 338 | 0 | 0 | 0 / 0 |

## `<AUDIT_ROOT>/results/table1_repro_table.md` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/table1_repro_table.md`

Directory summary: 1 files on both sides, 338 numeric cells compared, 0 different in 0 files, largest absolute difference 0; only after: 0, only before: 0.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| table1_repro_table.md | 338 | 0 | 0 | 0 / 0 |

