**S-A part 2: step A07 only (run-level evidence models E on the valid tree J6); A01-A06, A08, A09 are in compare_S-A_part1.md. rc of the stage: 0.**

# Comparison after stage S-A (real) with the snapshot results_before_gpu0_rerun/

Built 2026-11-20 23:57:09 by scripts/g0b_rebuild.sh; commit 4f62632; failed steps 0; steps: A07

## `<AUDIT_ROOT>/results/accounting` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/accounting`

Directory summary: 4 files on both sides, 493 numeric cells compared, 0 different in 0 files, largest absolute difference 0; only after: 0, only before: 0.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| alarms_thirds.md | 176 | 0 | 0 | 0 / 0 |
| model.csv | 125 | 0 | 0 | 0 / 0 |
| model.md | 118 | 0 | 0 | 0 / 0 |
| prior_sample_size.md | 74 | 0 | 0 | 0 / 0 |

## `<AUDIT_ROOT>/results/gpu0_rerun/g0b_assembled/runlevel` vs `<AUDIT_ROOT>/results_before_gpu0_rerun/runlevel`

Directory summary: 8 files on both sides, 508050 numeric cells compared, 5 different in 1 files, largest absolute difference 52; only after: 0, only before: 46.

| file | cells compared | different | largest abs diff | cells only after / before |
|---|---|---|---|---|
| summary.md | 7948 | 5 | 52 | 0 / 0 |
| acct_q7.csv | 910 | 0 | 0 | 0 / 0 |
| alarms_agg.csv | 4465 | 0 | 0 | 0 / 0 |
| alarms_fold.csv | 50625 | 0 | 0 | 0 / 0 |
| alarms_task.csv | 193830 | 0 | 0 | 0 / 0 |
| bootstrap.csv | 44400 | 0 | 0 | 0 / 0 |
| feature_attribution.csv | 1472 | 0 | 0 | 0 / 0 |
| metrics_summary.csv | 204400 | 0 | 0 | 0 / 0 |

Differing cells (at most 40 per file, largest first):

| file | row | column | before | after | difference |
|---|---|---|---|---|---|
| summary.md | Training records (trained evidence models) / table 1 / ev_res2 | train s median | 46 | 98 | 52 |
| summary.md | Training records (trained evidence models) / table 1 / ev_res10 | train s median | 41 | 85 | 44 |
| summary.md | Training records (trained evidence models) / table 1 / ev_pool10 | train s median | 56 | 99 | 43 |
| summary.md | Training records (trained evidence models) / table 1 / ev_bal2 | train s median | 36 | 77 | 41 |
| summary.md | Training records (trained evidence models) / table 1 / ev_bal10 | train s median | 38 | 71 | 33 |

Files only before: `feature_definitions.json`, `smoke/alarms_agg.csv`, `smoke/alarms_fold.csv`, `smoke/alarms_task.csv`, `smoke/bootstrap.csv`, `smoke/metrics_long.csv`, `smoke/metrics_summary.csv`, `smoke/summary.md`, `smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal10/seed0/episodes.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal10/seed0/meta.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal10/seed0/result.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal10/seed0/val_episodes.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal2/seed0/episodes.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal2/seed0/meta.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal2/seed0/result.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal2/seed0/val_episodes.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_res10/seed0/episodes.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_res10/seed0/meta.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_res10/seed0/result.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_res10/seed0/val_episodes.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_res2/seed0/episodes.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_res2/seed0/meta.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_res2/seed0/result.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_res2/seed0/val_episodes.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/stac_tasknorm/episodes.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/stac_tasknorm/meta.json`, `smoke_derived/pi05_robocasa_multistage/seen_0/stac_tasknorm/val_episodes.json`, `smoke_derived/pi0_libero/seen_0/comp_ev_bal10/seed0/episodes.json`, `smoke_derived/pi0_libero/seen_0/comp_ev_bal10/seed0/meta.json`, `smoke_derived/pi0_libero/seen_0/comp_ev_bal10/seed0/result.json`, `smoke_derived/pi0_libero/seen_0/comp_ev_bal10/seed0/val_episodes.json`, `smoke_derived/pi0_libero/seen_0/comp_ev_bal2/seed0/episodes.json`, `smoke_derived/pi0_libero/seen_0/comp_ev_bal2/seed0/meta.json`, `smoke_derived/pi0_libero/seen_0/comp_ev_bal2/seed0/result.json`, `smoke_derived/pi0_libero/seen_0/comp_ev_bal2/seed0/val_episodes.json`, `smoke_derived/pi0_libero/seen_0/comp_ev_res10/seed0/episodes.json`, `smoke_derived/pi0_libero/seen_0/comp_ev_res10/seed0/meta.json`, `smoke_derived/pi0_libero/seen_0/comp_ev_res10/seed0/result.json`, `smoke_derived/pi0_libero/seen_0/comp_ev_res10/seed0/val_episodes.json`, `smoke_derived/pi0_libero/seen_0/comp_ev_res2/seed0/episodes.json`, `smoke_derived/pi0_libero/seen_0/comp_ev_res2/seed0/meta.json`, `smoke_derived/pi0_libero/seen_0/comp_ev_res2/seed0/result.json`, `smoke_derived/pi0_libero/seen_0/comp_ev_res2/seed0/val_episodes.json`, `smoke_derived/pi0_libero/seen_0/stac_tasknorm/episodes.json`, `smoke_derived/pi0_libero/seen_0/stac_tasknorm/meta.json`, `smoke_derived/pi0_libero/seen_0/stac_tasknorm/val_episodes.json`

## Byte-level check

```
results/gpu0_rerun/g0b_assembled/runlevel: identical 5822, DIFFER 1, only in new 0, only in snapshot 66
  DIFFER: summary.md
  only in snapshot: smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal10/seed0/episodes.json
  only in snapshot: smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal10/seed0/meta.json
  only in snapshot: smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal10/seed0/result.json
  only in snapshot: smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal10/seed0/scores.npz
  only in snapshot: smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal10/seed0/val_episodes.json
  only in snapshot: smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal10/seed0/val_scores.npz
  only in snapshot: smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal2/seed0/episodes.json
  only in snapshot: smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal2/seed0/meta.json
  only in snapshot: smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal2/seed0/result.json
  only in snapshot: smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal2/seed0/scores.npz
  only in snapshot: smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal2/seed0/val_episodes.json
  only in snapshot: smoke_derived/pi05_robocasa_multistage/seen_0/comp_ev_bal2/seed0/val_scores.npz
```

The one differing file, runlevel/summary.md, differs only in the column "train s median" of its training-records table (wall time of the GPU-1 re-runs; checked by masking that column). Files only in the snapshot: smoke/ and smoke_derived/ (smoke runs of 11-18, not part of A07, cited nowhere).
