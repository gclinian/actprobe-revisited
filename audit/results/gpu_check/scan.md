# GPU-0 fault check A: scan of recorded values

Built 2026-11-19 22:22 by `nice -n 15 python scripts/gpu_check_scan.py` (CPU, 3 processes; 13000 files, 64 s). Snapshot of the campaigns at scan time (campaign 6 and campaign 5 are still running). Fault onset used for 'after': 2026-11-19 10:24 (t_start of the episode).

Rules: (1) non-finite = NaN / inf in any stored float array (actions, chunks, chunks_env, emb, attn, states, eef / grip / object poses, sim states, fixture / body poses, timings); NaN columns of obj_quat / obj_pos_f32 that are NaN at every step mark an object without a resolvable body (written on purpose by the recorder) and are listed separately as expected. (2) range: per campaign x suite and action dimension, for `action`, `chunks_env` and `chunks`, flag a file if any value is outside the campaign's 0.01-99.99 percentile span widened to 1.5 x (0.25 span on each side). Reference values: results/gpu_check/scan_range_reference.csv.

| policy | campaign | GPU | files | read errors | files with unexpected non-finite | unexpected non-finite values | files with missing-object NaN (expected) | range-flagged files | failures | crash records |
|---|---|---|---|---|---|---|---|---|---|---|
| smolvla | c1 | all | 4000 | 0 | 0 | 0 | 0 | 1 | 722 | 0 |
| smolvla | c1 | 0 | 1900 | 0 | 0 | 0 | 0 | 0 | 369 |  |
| smolvla | c1 | 1 | 2100 | 0 | 0 | 0 | 0 | 1 | 353 |  |
| smolvla | c2 | all | 2000 | 0 | 0 | 0 | 0 | 0 | 644 | 0 |
| smolvla | c2 | 0 | 1030 | 0 | 0 | 0 | 0 | 0 | 310 |  |
| smolvla | c2 | 1 | 970 | 0 | 0 | 0 | 0 | 0 | 334 |  |
| smolvla | c4 | all | 2500 | 0 | 0 | 0 | 0 | 1 | 741 | 0 |
| smolvla | c4 | 0 | 1252 | 0 | 0 | 0 | 0 | 0 | 360 |  |
| smolvla | c4 | 1 | 1248 | 0 | 0 | 0 | 0 | 1 | 381 |  |
| smolvla | c5 | all | 1500 | 0 | 0 | 0 | 0 | 0 | 490 | 0 |
| smolvla | c5 | 1 | 1500 | 0 | 0 | 0 | 0 | 0 | 490 |  |
| pi0 | c3b | all | 1499 | 0 | 0 | 0 | 0 | 0 | 863 | 1 |
| pi0 | c3b | 0 | 1073 | 0 | 0 | 0 | 0 | 0 | 616 |  |
| pi0 | c3b | 1 | 426 | 0 | 0 | 0 | 0 | 0 | 247 |  |
| pi0 | c3bb1 | all | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| pi0 | c3bb1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 |  |
| pi05 | c6 | all | 1499 | 0 | 0 | 0 | 0 | 0 | 131 | 1 |
| pi05 | c6 | 0 | 1069 | 0 | 0 | 0 | 0 | 0 | 83 |  |
| pi05 | c6 | 1 | 430 | 0 | 0 | 0 | 0 | 0 | 48 |  |
| pi05 | c6b1 | all | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pi05 | c6b1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |  |

## Flagged files (2)

| policy | campaign | key | GPU | worker | start | after 10:24 | success | T | non-finite | range flag |
|---|---|---|---|---|---|---|---|---|---|---|
| smolvla | c1 | pick_up_the_milk_and_place_it_in_the_basket|seed0|init11 | 1 | w3 | 11-18 05:38:30 | False | False | 280 | 0 | chunks_env dims [5] (beyond bound by up to 0.03 spans); chunks dims [5] (beyond bound by up to 0.03 spans) |
| smolvla | c4 | LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolat | 1 | w2 | 11-19 00:45:03 | False | True | 280 | 0 | action dims [4] (beyond bound by up to 0.02 spans); chunks_env dims [4] (beyond bound by up to 0.05 spans); chunks dims [4] (beyond bound by up to 0.05 spans) |

## Campaign 6 (pi0.5) episodes by GPU and period (context; failure rate is NOT a fault test: tasks and seeds differ between GPUs and periods)

| GPU | period | files | failures | fail % [Wilson 95 %] | unexpected non-finite files | range-flagged |
|---|---|---|---|---|---|---|
| 0 | before 10:24 | 502 | 31 | 6.2 [4.4, 8.6] | 0 | 0 |
| 0 | from 10:24 | 567 | 52 | 9.2 [7.1, 11.8] | 0 | 0 |
| 1 | before 10:24 | 207 | 18 | 8.7 [5.6, 13.3] | 0 | 0 |
| 1 | from 10:24 | 224 | 30 | 13.4 [9.5, 18.5] | 0 | 0 |

Files: results/gpu_check/scan.md, scan_summary.csv, scan_files.csv, scan_flagged.csv, scan_range_reference.csv.

