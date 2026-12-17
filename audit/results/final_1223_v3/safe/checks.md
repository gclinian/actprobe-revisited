# Checks of v3 item S (SAFE-LSTM vs STAC-Single by split and task): exploratory

Specification: `docs/plan/PLAN_1223_V3.md` section 4. Every value is taken from the file named in the row (this
directory unless stated otherwise). Splits are SAFE seeds 0, 1, 2. The configuration is `lstm_encoded_mean`.
Δ = SAFE-LSTM − STAC-Single, on the 0–1 scale (points = × 100).

| # | Check | Required | Measured | Source | Result |
|---|---|---|---|---|---|
| 1 | Reproduce the stored G4 numbers (pooled and same-task AUROC of both methods, pair counts, both Δ) per split x set | equal up to rounding | 66 comparisons, max abs diff 1.3e-16; SAFE's own metric function and the logged W&B-style value agree as well | `repro_check.csv` | pass |
| 2 | Identity Δpool = w·Δsame + (1 − w)·Δcross per split x set | residual < 1e-9 | max abs residual 1.3e-16 (6 split x set rows; the mean rows are 2.8e-17) | `safe_decomposition.csv` | pass |
| 3 | Seen: pooled +8.97, same-task +1.05 | reproduce | +8.97 (0.089677), +1.05 (0.010452) | `safe_decomposition.csv`, split = mean | pass |
| 4 | Unseen: pooled +6.19, same-task −14.09; splits −4.52, −37.74, 0 | reproduce | +6.19 (0.061858); −14.09 (−0.140868); −4.52, −37.74, 0.00 | same | pass |
| 5 | Unseen cross-task Δ "about +10.51" | confirm or correct | +10.51 (0.105119) | same | confirmed |
| 6 | Unseen cross-task pair share "about 80.5 %" on average | confirm or correct | 80.53 % (0.805294); per split 71.96 / 88.03 / 81.60 % | same | confirmed |
| 7 | Split 1: one task holds 624 of 673 same-task pairs | confirm or correct | task 5 has 624 of 673 pairs (92.72 %); task 7 has 49; task 8 has only failures (0 pairs) | `../safe_by_task.csv` | confirmed |
| 8 | Unseen same-task Δ without split 1 "−2.26" | confirm | −2.26 (−0.022595) | `safe_decomposition.csv`, split = mean_without_split1 | confirmed |
| 9 | Existing task bootstrap [−24.81, +6.42] | cite source row | `audit/results/safe_own/g4_lstm/g4_bootstrap_diff.csv`, row `lstm_encoded_mean,val_unseen,task,within`: [−0.248085, +0.064183] | that file | confirmed |
| 10 | Task 5 (SAFE task id 5, "pick up the book and place it in the back compartment of the caddy"): STAC-Single identical in splits 0 and 1 | identical | 50 rollouts in both (val_unseen in both splits). STAC-Single is identical **by construction**: it needs no training and the task window (task_min_step) is computed over all 500 rollouts, so the split does not enter; the two STAC columns of `task5_check.csv` are the same computation repeated (diff 0), not an independent check. SAFE-LSTM differs (different models): split 0 − split 1 mean +0.098, range −0.183 to +0.377 | `task5_check.csv`, `run_info.json` (`task5_stac_note`) | identical by construction (not a test) |
| 11 | Split 2 unseen same-task Δ = 0 exactly | explain | not identical scores: task 6 Δ = −2/429 (−0.47 points), task 9 Δ = +2/525 (+0.38 points); both methods win 740 of 954 pairs | `../safe_by_task.csv` | explained |
| 12 | Ties | report | 0 exact ties and 0 near ties (≤ 1e-6) among failure-success pairs, for both methods, every split x set | `ties.csv` | pass |
| 13 | Per-call series available for both methods (condition of step 4) | needed for (a)-(d) | yes: SAFE-LSTM per-call scores in `scores_seed{s}.npz`, STAC-Single per call from stored actions; all rollouts have ≥ 29 calls, minimum task window = 29 (task 5) | `run_info.json` | sensitivity done |
| 14 | Bootstrap | 2,000 resamples, default_rng(20261118), ids resampled within task x outcome, same weight in every split | 2,000 valid draws in all 90 rows; 19 cells (task 8 has no successes). For the val_seen task-equal macro, "valid" refers to a task set that changes from draw to draw: in 75.6 % of the draws at least one seen task loses a class in at least one split (per split 42.3 / 53.3 / 10.8 %); for val_unseen 0 % | `bootstrap.csv`, `run_info.json` (`macro_task_set_by_draw`) | pass, with this note |
| 15 | Small slice first | time it | 100 resamples: bootstrap 0.15 s, whole run 47 s wall (reading files); full 2,000: bootstrap 4.1 s, 27 s wall | `manifest.json` | pass |
| 16 | Determinism | rerun gives identical files | all CSVs identical on rerun (md5); figure PDF and PNG identical on two runs; no CreationDate / ModDate / Producer in the PDF. Rerun of 2026-12-17 17:07–17:09 after the verification fixes: every CSV byte-identical (sha256) to the first run; the new figure identical on two runs | server log | pass |
| 17 | Figure | PDF and PNG < 500 KB, colour-blind safe, two-column width | PDF 23 KB, PNG 209 KB (300 dpi); 7.0 x 3.0 in (re-laid out after the verification: vertical value labels in (a) and (b), narrow task segment labelled beside the bar and pair totals in the row labels of (c), footer 6.5 pt in two lines; values unchanged); Okabe-Ito blue / vermillion plus hatching, task 5 black, other tasks grey with labels | `../figures/` | pass |
| 18 | Unseen results not used to choose anything | – | the window (29 = minimum task window over all rollouts), the bootstrap and the leave-one-out are fixed by the specification; nothing was tuned | – | pass |
| 19 | STAC gap to the paper (77.49 vs 81.16) | find cause or write "unresolved" | cause found: SAFE's table reports the running-mean variant (`stac_single_rmean`); it reproduces 85.46 / 81.16 | `stac_check.md`, `stac_variants.csv` | resolved |
| 20 | Read-only inputs, no training, no GPU | – | only reads under the audit root; outputs only in `work/v3/safe`, `work/out/final_1223_v3/{safe,figures}`, `work/logs/v3_safe_*`; CPU only | – | pass |
| 21 | No private identifiers in tracked files | – | no host names or absolute paths in the outputs (grep) and leak check of `tools/sync.sh` | – | pass |

Start 2026-12-17 15:57:55, end 2026-12-17 16:13 (Asia/Taipei). Fixes after the first verification (`docs/experiments/05_audit/v3_safe.md`: rows 10, 14, 16, 17, `stac_check.md` and the figure): rerun 2026-12-17 17:07–17:09, all CSVs unchanged.
