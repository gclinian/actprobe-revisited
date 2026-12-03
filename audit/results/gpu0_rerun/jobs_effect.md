**Complete: all jobs re-run.**

# GPU-1 re-runs of the trainings that ran on GPU 0: effect, job by job

[exp-G0J], built 2026-11-20 23:04 by scripts/g0j_effect_md.py from results/gpu0_rerun/jobs_effect.csv (scripts/g0j_compare.py). Bit-identical = every array of every saved score file (np.array_equal). The re-runs use the same script, seed, configuration and inputs, on physical GPU 1 (CUDA_VISIBLE_DEVICES=1, 4 slots). Outputs: results/gpu0_rerun/jobs/<group>/; provenance gpu0_rerun_meta.json in every re-run directory.

| Group | jobs to re-run | re-run complete | bit-identical | different | max abs score diff | largest metric change | weights max abs diff |
|---|---|---|---|---|---|---|---|
| J2 | 336 | 336 | 336 | 0 | 0 | 0 | 0 |
| J1 | 58 | 58 | 58 | 0 | 0 | 0 | 0 |
| J5 | 137 | 137 | 137 | 0 | 0 | 0 | 0 |
| J4 | 91 | 91 | 91 | 0 | 0 | 0 | 0 |
| J3 | 28 | 28 | 28 | 0 | 0 | 0 | 0 |
| J6 | 498 | 498 | 498 | 0 | 0 | 0 | 0 |

Metric per group: J2 `auc_official_testfold_q25` (test fold, released code's q = 0.25 AUROC), J1 `auc_taskmax_q25`, J5 `best_val_auc` (SAFE's own selection metric), J4 `best_val_auc` (+ the embedding: validation cosine), J3 per-run test AUROC of run_1..3, J6 `test_official_q25_sigmoid_f`. Pooled paper and same-task AUROC per setting: `results/gpu0_rerun/audit_CV_headline_valid.md` (J2).

## Jobs whose re-run differs from the original

None among the completed re-runs.

## Wall time and GPU-1 rate (pool logs)

Both pools of a group (pool.log + pool_rev.log); 'trainings' excludes no-op launches (< 20 s) on jobs the other pool had done.

| Group | first event | last event | trainings | failed | summed job time (process-h) | jobs/h | peak MiB per job | finished |
|---|---|---|---|---|---|---|---|---|
| J2 | 11-19 23:52 | 11-20 05:29 | 335 | 0 | 38.0 | 59.6 | 496 | True |
| J1 | 11-20 05:30 | 11-20 06:24 | 58 | 0 | 6.1 | 65.1 | 494 | True |
| J5 | 11-20 06:24 | 11-20 07:47 | 137 | 0 | 7.9 | 98.6 | 1256 | True |
| J4 | 11-20 07:46 | 11-20 07:46 | 1 | 0 | 0.0 | 102.9 | 4230 | True |
| J4train | 11-20 07:46 | 11-20 08:31 | 4 | 0 | 2.9 | 5.3 | 0 | True |
| J3 | 11-20 08:31 | 11-20 10:11 | 28 | 0 | 6.3 | 16.9 | 512 | True |
| J6 | 11-20 10:11 | 11-20 23:03 | 481 | 0 | 51.4 | 37.4 | 512 | False |
