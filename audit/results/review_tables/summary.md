# Review tables T1–T8 (exp-V4, round 5)

Generated 2026-11-20 23:25 by `scripts/review_tables_summary.py` from the fragments of `scripts/review_tables_t1.py` … `t8.py` (and `review_tables_boot_official.py` for the official-window intervals). CPU only; all numbers are read from, or recomputed from, existing files under `results/` (each table names file and row/column keys; every csv here has a `source` column or per-column source keys). AUROC × 100; differences in points. Nothing was trained.

**Conventions.** *ens* = per-step mean of the three training seeds' scores; *seed mean ± sd* = over the three trained models (ddof 1). *Episode* interval = outcome-stratified episode bootstrap inside folds; *task* interval = task-cluster bootstrap (all tasks of the setting resampled); 2,000 resamples, 95 % percentile. *Cohort* window = first ceil(0.25 T_g) calls with T_g = longest episode of the task in the release; *official* window = T_g from the test fold (the released `score()`).

**Web values.** Values marked [web] were copied from: ActProbe arXiv 2606.08508v1, Table 1 / Table 10 / Sec. 3.2 / App. A (local copy of the arXiv HTML text `papers/actprobe/actprobe_v1.txt`, already in the run directory; no new download), and SAFE arXiv 2506.09937, Table 1 (π0-FAST and OpenVLA columns) and App. B.5 (policy success rates), read on 2026-11-19 with WebFetch from https://arxiv.org/html/2506.09937.

**Draft version.** Line numbers in T2 refer to `paper/draft.md` as read at the start (≈08:10, 1370 lines); the draft was edited at 08:27 (1436 lines). `T2_intervals.csv` column `current_line` maps each quoted interval to the current file (all found); line numbers quoted in T1, T7, T8 text are those of the 08:27 version.

**Contents.** T1 ActProbe − STAC-Single per cell · T2 both interval types for every quoted interval · T3 decision table with row (7) and matched-loss comparison · T4 published vs ours · T5 policy success rates · T6 leave-one-task-out · T7 the two unseen false-alarm rows · T8 hard-task alarm claim with counts · Not computed · Files.

## T1. ActProbe (full) minus STAC-Single, cell by cell

Sources: `results/audit_CV/metrics_summary.csv` (detector `full` columns seed0/seed1/seed2/mean/sd/ens; detector `stac_cumsum` column value; PAPER = window, subset `all`, pooling `pooled`; same-task at-risk = subset `atrisk`, pooling `within`); intervals: `results/audit_CV/bootstrap.csv` (rows kind=diff, detector `full - stac_cumsum`, metric PAPER / RUN, seedset ens / 0; cohort window only) and, for the `official_q25` window, `results/review_tables/boot_official_q25.csv` (new, same resamples: its q025 rows are identical to bootstrap.csv, 120 rows asserted; `scripts/review_tables_boot_official.py`). Per-cell values: `results/review_tables/T1_cells.csv` (one row per cell × metric × window, every column with its source key); means: `T1_means.csv`. AUROC × 100; Δ = full − STAC-Single.

**Windows.** *cohort* (`q025`): first ceil(0.25·T_g) calls, T_g = longest episode of the task in the whole released cohort (`folds_meta.json: cohort_T_g`; the draft's tables A/B use this). *official* (`official_q25`): T_g = longest episode of the task in the test fold, as the released `score()` does (checked against `auc_official_testfold_q25` in every `result.json`, `scripts/cv_metrics.py`). The same-task at-risk subset uses the same T_g as its window.

**Which nine cells.** The draft's "nine cells" (Sec. 5.2, lines 332–335 of the 08:27 draft) are the nine cells of the published Table 1: all five settings seen + four unseen. π0.5 multi-stage (π0.5-L) unseen is left out because the published table has no unseen protocol for it (ActProbe paper, Table 10: RoboCasaL "only the seen-task protocol is applicable"); our π0.5-L unseen cell is a leave-one-task-out construction of ours over its five tasks (draft Sec. 5, Protocol). `scratch/review_r5/nine_cell.py` uses the same definition.

**OpenVLA: what "STAC-Single" is there.** Evidence:
- Released feature code `third_party/actprobe/benchmarks/openvla_libero/scripts/collect/extract_features.py` lines 3–5: *"OpenVLA is a token-based (autoregressive) VLA with execution horizon 1, so the 'chunk' is a single 7-D action and TCE reduces to the MSE between consecutive actions"*; lines 145–146: `# TCE: consecutive-action MSE (exec_horizon = 1)` / `chunk_mse = float(np.mean((action - prev_action) ** 2))`.
- Released evaluation `.../openvla_libero/code/eval/eval_main_table.py` line 37: *"7 methods in paper Table 1 — NO Mahalanobis, NO STAC-Single (OpenVLA 不支持 [= not supported])"*; the OpenVLA package has no `lib/methods/stac.py` (π0 has one).
- Published Table 1 caption (ActProbe arXiv 2606.08508v1, local copy `papers/actprobe/actprobe_v1.txt` line 233): *"STAC-Single is omitted on OpenVLA, which commits to a single action per inference"*; the OpenVLA cells of the STAC-Single row are "—".
- Our baseline (`scripts/cv_baselines.py` lines 10, 104–105) is `cumsum(chunk_mse)` = cumsum of column 1 of the released features in every setting, i.e. on OpenVLA a cumulative consecutive-action error, not a chunk-overlap disagreement.
- Draft: Sec. 8.2 line 1259 says it correctly (*"the chunk error is a consecutive-action error on OpenVLA"*); Sec. 3 lines 241–242 define STAC-Single as *"the cumulative sum of the temporal chunk error"* and Sec. 5.2 line 336 says *"On OpenVLA, where the chunk error carries no signal and STAC-Single is near chance"* — neither says that the OpenVLA row is not the published baseline. Recommendation: label the OpenVLA cells "cumulative consecutive-action error (STAC-Single not defined for OpenVLA)" and report means without OpenVLA next to the means with it.

### T1.1 paper metric (pooled, all episodes), cohort window (`q025`)

| cell | full (ens) / STAC | Δ ens [episode] [task-cluster] | Δ seed mean ± sd | Δ seed 0 / 1 / 2 | Δ seed 0 intervals [episode] [task] |
|---|---|---|---|---|---|
| π0 seen | 83.7 / 65.9 | **+17.8** [+12.0, +23.5] [-2.5, +35.2] | +17.3 ± 0.6 | +16.6 / +17.8 / +17.6 | seed 0: [+10.7, +22.8] [-3.9, +34.0] |
| π0 unseen | 73.1 / 59.2 | **+14.0** [+7.4, +20.1] [-17.2, +46.7] | +13.0 ± 1.5 | +11.5 / +14.5 / +13.0 | seed 0: [+6.0, +16.9] [-9.5, +30.3] |
| OpenVLA seen | 76.6 / 50.2 | **+26.4** [+19.1, +33.3] [+14.5, +35.8] | +25.0 ± 1.9 | +26.1 / +22.8 / +26.0 | seed 0: [+18.6, +33.5] [+13.5, +36.1] |
| OpenVLA unseen | 64.8 / 50.3 | **+14.6** [+6.6, +22.0] [-8.5, +29.3] | +12.5 ± 3.7 | +8.7 / +12.9 / +16.1 | seed 0: [+0.8, +16.0] [-10.7, +22.9] |
| GR00T seen | 83.6 / 73.1 | **+10.6** [+9.1, +12.0] [+5.3, +15.4] | +10.3 ± 0.2 | +10.3 / +10.2 / +10.5 | seed 0: [+8.8, +11.7] [+4.8, +15.1] |
| GR00T unseen | 64.9 / 69.6 | **-4.8** [-6.5, -2.8] [-15.5, +5.3] | -5.2 ± 2.5 | -2.6 / -7.5 / -5.5 | seed 0: [-4.1, -1.0] [-11.8, +5.6] |
| π0.5-S seen | 77.5 / 68.6 | **+8.9** [+5.0, +12.8] [+1.9, +16.0] | +8.0 ± 0.3 | +7.9 / +7.8 / +8.4 | seed 0: [+3.9, +12.0] [+0.7, +15.4] |
| π0.5-S unseen | 65.4 / 70.3 | **-4.9** [-9.4, -0.2] [-18.2, +8.1] | -4.3 ± 1.7 | -6.2 / -3.7 / -3.0 | seed 0: [-11.0, -1.5] [-17.6, +4.6] |
| π0.5-L seen | 77.8 / 77.3 | **+0.5** [-4.1, +5.5] [-7.2, +5.8] | -0.4 ± 0.1 | -0.4 / -0.5 / -0.4 | seed 0: [-5.2, +4.8] [-9.0, +3.9] |
| π0.5-L unseen (not in nine) | 69.8 / 71.9 | **-2.1** [-6.0, +1.5] [-4.9, +0.2] | -2.0 ± 2.2 | -1.1 / -4.5 / -0.4 | seed 0: [-4.9, +2.8] [-4.1, +1.3] |

### T1.2 same-task at-risk AUROC, cohort window (`q025`)

| cell | full (ens) / STAC | Δ ens [episode] [task-cluster] | Δ seed mean ± sd | Δ seed 0 / 1 / 2 | Δ seed 0 intervals [episode] [task] |
|---|---|---|---|---|---|
| π0 seen | 56.9 / 65.6 | **-8.7** [-19.0, +1.4] [-15.9, -1.9] | -7.1 ± 2.4 | -4.4 / -8.7 / -8.3 | seed 0: [-14.4, +5.8] [-7.7, +1.6] |
| π0 unseen | 59.0 / 65.1 | **-6.1** [-15.5, +3.2] [-19.3, +4.4] | -5.1 ± 3.7 | -1.8 / -4.5 / -9.0 | seed 0: [-10.0, +6.5] [-7.9, +4.6] |
| OpenVLA seen | 68.6 / 54.0 | **+14.6** [+4.3, +24.2] [+1.7, +27.7] | +12.7 ± 1.5 | +13.0 / +11.1 / +14.0 | seed 0: [+2.9, +22.9] [-2.4, +27.8] |
| OpenVLA unseen | 64.6 / 53.9 | **+10.6** [+1.8, +19.3] [-7.1, +27.2] | +9.2 ± 1.4 | +8.0 / +8.9 / +10.8 | seed 0: [-0.5, +16.2] [-7.8, +22.5] |
| GR00T seen | 65.3 / 64.4 | **+0.9** [-1.2, +3.0] [-1.5, +3.3] | +0.5 ± 0.5 | -0.1 / +0.9 / +0.6 | seed 0: [-2.3, +2.0] [-2.4, +2.2] |
| GR00T unseen | 64.1 / 64.2 | **-0.1** [-2.1, +1.9] [-3.7, +2.8] | -1.1 ± 0.8 | -0.9 / -0.5 / -2.0 | seed 0: [-2.9, +1.1] [-4.2, +2.1] |
| π0.5-S seen | 66.6 / 71.5 | **-4.9** [-9.8, +0.1] [-9.7, -0.9] | -5.5 ± 2.0 | -6.5 / -6.9 / -3.2 | seed 0: [-12.1, -1.1] [-11.4, -2.0] |
| π0.5-S unseen | 65.0 / 70.8 | **-5.8** [-10.3, -1.5] [-11.2, -0.8] | -5.0 ± 0.2 | -5.1 / -5.1 / -4.8 | seed 0: [-9.4, -0.9] [-10.7, -0.2] |
| π0.5-L seen | 69.3 / 70.1 | **-0.8** [-7.5, +6.0] [-10.7, +5.0] | -4.0 ± 2.9 | -4.9 / -6.3 / -0.8 | seed 0: [-12.1, +2.5] [-15.5, +1.6] |
| π0.5-L unseen (not in nine) | 69.6 / 71.7 | **-2.1** [-5.9, +1.4] [-4.3, -0.3] | -2.0 ± 2.2 | -1.1 / -4.5 / -0.4 | seed 0: [-4.9, +2.8] [-3.5, +0.9] |

### T1.3 paper metric (pooled, all episodes), official window (`official_q25`)

| cell | full (ens) / STAC | Δ ens [episode] [task-cluster] | Δ seed mean ± sd | Δ seed 0 / 1 / 2 | Δ seed 0 intervals [episode] [task] |
|---|---|---|---|---|---|
| π0 seen | 83.7 / 69.9 | **+13.8** [+8.7, +19.1] [-3.7, +28.2] | +13.6 ± 0.5 | +13.1 / +13.9 / +13.8 | seed 0: [+7.5, +18.7] [-5.1, +28.2] |
| π0 unseen | 73.1 / 59.2 | **+14.0** [+7.4, +20.1] [-17.2, +46.7] | +13.0 ± 1.5 | +11.5 / +14.5 / +13.0 | seed 0: [+6.0, +16.9] [-9.5, +30.3] |
| OpenVLA seen | 76.6 / 50.2 | **+26.4** [+19.1, +33.3] [+14.5, +35.8] | +25.0 ± 1.9 | +26.1 / +22.8 / +26.0 | seed 0: [+18.6, +33.5] [+13.5, +36.1] |
| OpenVLA unseen | 64.8 / 50.3 | **+14.6** [+6.6, +22.0] [-8.5, +29.3] | +12.5 ± 3.7 | +8.7 / +12.9 / +16.1 | seed 0: [+0.8, +16.0] [-10.7, +22.9] |
| GR00T seen | 83.6 / 73.1 | **+10.6** [+9.1, +12.0] [+5.3, +15.4] | +10.3 ± 0.2 | +10.3 / +10.2 / +10.5 | seed 0: [+8.8, +11.7] [+4.8, +15.1] |
| GR00T unseen | 64.9 / 69.6 | **-4.8** [-6.5, -2.8] [-15.5, +5.3] | -5.2 ± 2.5 | -2.6 / -7.5 / -5.5 | seed 0: [-4.1, -1.0] [-11.8, +5.6] |
| π0.5-S seen | 75.8 / 69.4 | **+6.4** [+2.6, +10.3] [+0.5, +13.1] | +5.8 ± 0.4 | +5.5 / +5.8 / +6.2 | seed 0: [+1.5, +9.5] [-0.6, +12.1] |
| π0.5-S unseen | 65.4 / 70.3 | **-4.9** [-9.4, -0.2] [-18.2, +8.1] | -4.3 ± 1.7 | -6.2 / -3.7 / -3.0 | seed 0: [-11.0, -1.5] [-17.6, +4.6] |
| π0.5-L seen | 77.0 / 76.1 | **+1.0** [-4.0, +6.3] [-7.4, +5.3] | +0.4 ± 0.3 | +0.3 / +0.1 / +0.7 | seed 0: [-4.7, +5.7] [-8.7, +4.0] |
| π0.5-L unseen (not in nine) | 69.8 / 71.9 | **-2.1** [-6.0, +1.5] [-4.9, +0.2] | -2.0 ± 2.2 | -1.1 / -4.5 / -0.4 | seed 0: [-4.9, +2.8] [-4.1, +1.3] |

### T1.4 same-task at-risk AUROC, official window (`official_q25`)

| cell | full (ens) / STAC | Δ ens [episode] [task-cluster] | Δ seed mean ± sd | Δ seed 0 / 1 / 2 | Δ seed 0 intervals [episode] [task] |
|---|---|---|---|---|---|
| π0 seen | 57.1 / 65.8 | **-8.7** [-18.9, +1.4] [-15.9, -1.9] | -7.3 ± 2.1 | -4.9 / -8.8 / -8.3 | seed 0: [-14.7, +5.0] [-7.9, +0.0] |
| π0 unseen | 59.0 / 65.1 | **-6.1** [-15.5, +3.2] [-19.3, +4.4] | -5.1 ± 3.7 | -1.8 / -4.5 / -9.0 | seed 0: [-10.0, +6.5] [-7.9, +4.6] |
| OpenVLA seen | 68.6 / 54.0 | **+14.6** [+4.3, +24.2] [+1.7, +27.7] | +12.7 ± 1.5 | +13.0 / +11.1 / +14.0 | seed 0: [+2.9, +22.9] [-2.4, +27.8] |
| OpenVLA unseen | 64.6 / 53.9 | **+10.6** [+1.8, +19.3] [-7.1, +27.2] | +9.2 ± 1.4 | +8.0 / +8.9 / +10.8 | seed 0: [-0.5, +16.2] [-7.8, +22.5] |
| GR00T seen | 65.3 / 64.4 | **+0.9** [-1.2, +3.0] [-1.5, +3.3] | +0.5 ± 0.5 | -0.1 / +0.9 / +0.6 | seed 0: [-2.3, +2.0] [-2.4, +2.2] |
| GR00T unseen | 64.1 / 64.2 | **-0.1** [-2.1, +1.9] [-3.7, +2.8] | -1.1 ± 0.8 | -0.9 / -0.5 / -2.0 | seed 0: [-2.9, +1.1] [-4.2, +2.1] |
| π0.5-S seen | 63.3 / 67.8 | **-4.6** [-10.3, +1.1] [-8.9, -0.3] | -5.3 ± 1.5 | -6.4 / -6.0 / -3.6 | seed 0: [-12.3, -0.8] [-11.0, -2.1] |
| π0.5-S unseen | 65.0 / 70.8 | **-5.8** [-10.3, -1.5] [-11.2, -0.8] | -5.0 ± 0.2 | -5.1 / -5.1 / -4.8 | seed 0: [-9.4, -0.9] [-10.7, -0.2] |
| π0.5-L seen | 66.1 / 69.6 | **-3.5** [-10.9, +3.4] [-12.9, +2.8] | -5.9 ± 2.3 | -7.6 / -6.7 / -3.3 | seed 0: [-15.7, +0.1] [-16.6, -1.4] |
| π0.5-L unseen (not in nine) | 69.6 / 71.7 | **-2.1** [-5.9, +1.4] [-4.3, -0.3] | -2.0 ± 2.2 | -1.1 / -4.5 / -0.4 | seed 0: [-4.9, +2.8] [-3.5, +0.9] |

### T1.5 Means of Δ (full − STAC-Single) over cell groups

Mean over cells of the per-cell Δ (unweighted). `ahead` = number of cells with Δ > 0 (ActProbe ahead) / Δ < 0 (STAC-Single ahead) for the ensemble; `excl. 0` = cells whose ensemble interval excludes zero in ActProbe's / STAC-Single's favour (episode | task-cluster).

| group | metric | window | mean full (ens) | mean STAC | Δ ens | Δ seed mean | Δ seed 0 / 1 / 2 (sd) | ahead ens: full / STAC | ahead seed mean | excl. 0 ens, episode: full / STAC | excl. 0 ens, task: full / STAC |
|---|---|---|---|---|---|---|---|---|---|---|---|
| nine (original table: all but pi0.5-L unseen) | PAPER | cohort | 74.2 | 64.9 | **+9.2** | +8.5 | +8.0 / +8.3 / +9.2 (0.6) | 7 / 2 | 6 / 3 | 6 / 2 | 3 / 0 |
| nine (original table: all but pi0.5-L unseen) | PAPER | official | 73.9 | 65.3 | **+8.6** | +7.9 | +7.4 / +7.7 / +8.7 (0.7) | 7 / 2 | 7 / 2 | 6 / 2 | 3 / 0 |
| nine (original table: all but pi0.5-L unseen) | RUN | cohort | 64.4 | 64.4 | **-0.0** | -0.6 | -0.3 / -1.2 / -0.3 (0.5) | 3 / 6 | 3 / 6 | 2 / 1 | 1 / 3 |
| nine (original table: all but pi0.5-L unseen) | RUN | official | 63.7 | 64.0 | **-0.3** | -0.8 | -0.7 / -1.2 / -0.6 (0.3) | 3 / 6 | 3 / 6 | 2 / 1 | 1 / 3 |
| ten | PAPER | cohort | 73.7 | 65.6 | **+8.1** | +7.4 | +7.1 / +7.0 / +8.2 (0.7) | 7 / 3 | 6 / 4 | 6 / 2 | 3 / 0 |
| ten | PAPER | official | 73.5 | 66.0 | **+7.5** | +6.9 | +6.6 / +6.5 / +7.7 (0.7) | 7 / 3 | 7 / 3 | 6 / 2 | 3 / 0 |
| ten | RUN | cohort | 64.9 | 65.1 | **-0.2** | -0.8 | -0.4 / -1.6 / -0.3 (0.7) | 3 / 7 | 3 / 7 | 2 / 1 | 1 / 4 |
| ten | RUN | official | 64.3 | 64.7 | **-0.5** | -0.9 | -0.7 / -1.5 / -0.6 (0.5) | 3 / 7 | 3 / 7 | 2 / 1 | 1 / 4 |
| seen (5) | PAPER | cohort | 79.8 | 67.0 | **+12.8** | +12.1 | +12.1 / +11.6 / +12.4 (0.4) | 5 / 0 | 4 / 1 | 4 / 0 | 3 / 0 |
| seen (5) | PAPER | official | 79.4 | 67.7 | **+11.6** | +11.0 | +11.0 / +10.6 / +11.4 (0.4) | 5 / 0 | 5 / 0 | 4 / 0 | 3 / 0 |
| seen (5) | RUN | cohort | 65.3 | 65.1 | **+0.2** | -0.7 | -0.6 / -2.0 / +0.5 (1.2) | 2 / 3 | 2 / 3 | 1 / 0 | 1 / 2 |
| seen (5) | RUN | official | 64.1 | 64.3 | **-0.3** | -1.1 | -1.2 / -1.9 / -0.1 (0.9) | 2 / 3 | 2 / 3 | 1 / 0 | 1 / 2 |
| unseen (5, incl. pi0.5-L leave-one-task-out) | PAPER | cohort | 67.6 | 64.2 | **+3.4** | +2.8 | +2.1 / +2.3 / +4.0 (1.1) | 2 / 3 | 2 / 3 | 2 / 2 | 0 / 0 |
| unseen (5, incl. pi0.5-L leave-one-task-out) | PAPER | official | 67.6 | 64.2 | **+3.4** | +2.8 | +2.1 / +2.3 / +4.0 (1.1) | 2 / 3 | 2 / 3 | 2 / 2 | 0 / 0 |
| unseen (5, incl. pi0.5-L leave-one-task-out) | RUN | cohort | 64.5 | 65.2 | **-0.7** | -0.8 | -0.2 / -1.2 / -1.1 (0.5) | 1 / 4 | 1 / 4 | 1 / 1 | 0 / 2 |
| unseen (5, incl. pi0.5-L leave-one-task-out) | RUN | official | 64.5 | 65.2 | **-0.7** | -0.8 | -0.2 / -1.2 / -1.1 (0.5) | 1 / 4 | 1 / 4 | 1 / 1 | 0 / 2 |
| unseen (4, original) | PAPER | cohort | 67.1 | 62.3 | **+4.7** | +4.0 | +2.8 / +4.0 / +5.2 (1.2) | 2 / 2 | 2 / 2 | 2 / 2 | 0 / 0 |
| unseen (4, original) | PAPER | official | 67.1 | 62.3 | **+4.7** | +4.0 | +2.8 / +4.0 / +5.2 (1.2) | 2 / 2 | 2 / 2 | 2 / 2 | 0 / 0 |
| unseen (4, original) | RUN | cohort | 63.2 | 63.5 | **-0.3** | -0.5 | +0.0 / -0.3 / -1.3 (0.7) | 1 / 3 | 1 / 3 | 1 / 1 | 0 / 1 |
| unseen (4, original) | RUN | official | 63.2 | 63.5 | **-0.3** | -0.5 | +0.0 / -0.3 / -1.3 (0.7) | 1 / 3 | 1 / 3 | 1 / 1 | 0 / 1 |
| nine without OpenVLA (7) | PAPER | cohort | 75.1 | 69.1 | **+6.0** | +5.5 | +5.3 / +5.5 / +5.8 (0.3) | 5 / 2 | 4 / 3 | 4 / 2 | 2 / 0 |
| nine without OpenVLA (7) | PAPER | official | 74.8 | 69.6 | **+5.2** | +4.8 | +4.5 / +4.8 / +5.1 (0.3) | 5 / 2 | 5 / 2 | 4 / 2 | 2 / 0 |
| nine without OpenVLA (7) | RUN | cohort | 63.8 | 67.4 | **-3.6** | -3.9 | -3.4 / -4.4 / -3.9 (0.5) | 1 / 6 | 1 / 6 | 0 / 1 | 0 / 3 |
| nine without OpenVLA (7) | RUN | official | 62.8 | 66.8 | **-4.0** | -4.2 | -3.8 / -4.4 / -4.3 (0.3) | 1 / 6 | 1 / 6 | 0 / 1 | 0 / 3 |
| ten without OpenVLA (8) | PAPER | cohort | 74.5 | 69.5 | **+5.0** | +4.6 | +4.5 / +4.3 / +5.0 (0.4) | 5 / 3 | 4 / 4 | 4 / 2 | 2 / 0 |
| ten without OpenVLA (8) | PAPER | official | 74.2 | 69.9 | **+4.3** | +4.0 | +3.8 / +3.6 / +4.4 (0.4) | 5 / 3 | 5 / 3 | 4 / 2 | 2 / 0 |
| ten without OpenVLA (8) | RUN | cohort | 64.5 | 67.9 | **-3.5** | -3.7 | -3.1 / -4.5 / -3.5 (0.7) | 1 / 7 | 1 / 7 | 0 / 1 | 0 / 4 |
| ten without OpenVLA (8) | RUN | official | 63.7 | 67.4 | **-3.8** | -3.9 | -3.5 / -4.4 / -3.9 (0.5) | 1 / 7 | 1 / 7 | 0 / 1 | 0 / 4 |
| seen without OpenVLA (4) | PAPER | cohort | 80.6 | 71.2 | **+9.4** | +8.8 | +8.6 / +8.8 / +9.0 (0.2) | 4 / 0 | 3 / 1 | 3 / 0 | 2 / 0 |
| seen without OpenVLA (4) | PAPER | official | 80.0 | 72.1 | **+7.9** | +7.5 | +7.3 / +7.5 / +7.8 (0.3) | 4 / 0 | 4 / 0 | 3 / 0 | 2 / 0 |
| seen without OpenVLA (4) | RUN | cohort | 64.5 | 67.9 | **-3.4** | -4.0 | -4.0 / -5.2 / -2.9 (1.2) | 1 / 3 | 1 / 3 | 0 / 0 | 0 / 2 |
| seen without OpenVLA (4) | RUN | official | 62.9 | 66.9 | **-4.0** | -4.5 | -4.8 / -5.1 / -3.6 (0.8) | 1 / 3 | 1 / 3 | 0 / 0 | 0 / 2 |
| unseen without OpenVLA (4) | PAPER | cohort | 68.3 | 67.7 | **+0.6** | +0.4 | +0.4 / -0.3 / +1.0 (0.7) | 1 / 3 | 1 / 3 | 1 / 2 | 0 / 0 |
| unseen without OpenVLA (4) | PAPER | official | 68.3 | 67.7 | **+0.6** | +0.4 | +0.4 / -0.3 / +1.0 (0.7) | 1 / 3 | 1 / 3 | 1 / 2 | 0 / 0 |
| unseen without OpenVLA (4) | RUN | cohort | 64.4 | 68.0 | **-3.5** | -3.3 | -2.2 / -3.7 / -4.1 (1.0) | 0 / 4 | 0 / 4 | 0 / 1 | 0 / 2 |
| unseen without OpenVLA (4) | RUN | official | 64.4 | 68.0 | **-3.5** | -3.3 | -2.2 / -3.7 / -4.1 (1.0) | 0 / 4 | 0 / 4 | 0 / 1 | 0 / 2 |

**Reproduction check (draft Sec. 5.2, lines 334–335):** "ActProbe minus STAC-Single is +9.2 points on the pooled metric and −0.0 at run level (mean of the nine cells, ensembled scores; −0.3 with single models)". Recomputed: PAPER cohort, nine, ens = +9.23; RUN cohort, nine, ens = -0.03 → both reproduced. "−0.3 with single models": seed mean = -0.62, seed 0 / 1 / 2 = -0.31 / -1.24 / -0.29: the draft's −0.3 is the seed-0 value; the mean over the three single models is −0.6 (seed 1 alone −1.2) → the draft should say "seed 0" or give −0.6 (range −0.3 to −1.2 over seeds).

Note: for unseen cells the two windows coincide (a held-out task's test fold contains all its episodes, so test-fold T_g = cohort T_g); they differ only on seen cells.


## T2. Both interval types for every interval quoted in Sections 5.1–5.3, 6, 8.1

Extraction: every `[a, b]` in draft lines 276–387, 431–521, 970–1139 (Sec. 5.3 quotes no interval: its ± values are seed sd). Mapping to csv rows: `scripts/review_tables_t2.py` (list `E`); every row of `results/review_tables/T2_intervals.csv` names its source file and row key. *unit* = the non-cluster bootstrap of that analysis (episode, outcome-stratified, for the released data; rollout for SAFE's data; twin group for own rollouts; scene for the replicated scenes); *task* = task-cluster bootstrap. `matches` = which csv interval the quoted one equals (to ±0.05). Line numbers refer to `paper/draft.md` as read at the start of this task (1370 lines); the draft was edited at 08:27 (now longer), so `T2_intervals.csv` column `current_line` gives the line(s) where the same interval string occurs in the current file (empty = no longer present or no interval). Differences × 100 (AUROC points or percentage points of failing time saved).

| line | sec | quantity | quoted | quoted type | matches | point | unit interval | task interval | flag |
|---|---|---|---|---|---|---|---|---|---|
| 293 | 5.1 | full − task prior, PAPER, π0 seen | +0.3 [-2.3, +4.2] | task | task | +0.3 | [-1.9, +2.5] (episode) | [-2.3, +4.2] |  |
| 293 | 5.1 | full − task prior, PAPER, GR00T seen | +3.4 [+2.3, +6.0] | task | task | +3.4 | [+2.6, +4.2] (episode) | [+2.3, +6.0] |  |
| 293 | 5.1 | full − task prior, PAPER, π0.5-S seen | +2.5 [-0.6, +6.6] | task | task | +2.5 | [-0.3, +5.3] (episode) | [-0.6, +6.6] |  |
| 294 | 5.1 | full − task prior, PAPER, π0.5-L seen | +4.5 [+2.8, +16.8] | task | task | +4.5 | [-0.1, +9.3] (episode) | [+2.8, +16.8] | **DISAGREE: task interval excludes 0, unit does not** |
| 294 | 5.1 | full − task prior, PAPER, OpenVLA seen | +7.2 [+3.0, +16.5] | task | task | +7.2 | [+3.6, +10.7] (episode) | [+3.0, +16.5] |  |
| 305 | 5.1 | full − action-only, PAPER, GR00T unseen | -8.0 [-9.6, -6.3] | both | unit | -8.0 | [-9.6, -6.3] (episode) | [-19.9, +2.8] | **DISAGREE: unit interval excludes 0, task does not** |
| 329 | 5.2 | full − STAC, same-task, OpenVLA seen | +14.6 [+1.7, +27.7] | task | task | +14.6 | [+4.3, +24.2] (episode) | [+1.7, +27.7] |  |
| 329 | 5.2 | full − STAC, same-task, OpenVLA unseen | +10.6 [-7.1, +27.2] | task | task | +10.6 | [+1.8, +19.3] (episode) | [-7.1, +27.2] | **DISAGREE: unit interval excludes 0, task does not** |
| 330 | 5.2 | full − STAC, same-task, π0 seen | -8.7 [-15.9, -1.9] | task | task | -8.7 | [-19.0, +1.4] (episode) | [-15.9, -1.9] | **DISAGREE: task interval excludes 0, unit does not** |
| 330 | 5.2 | full − STAC, same-task, π0 unseen | -6.1 [-19.3, +4.4] | task | task | -6.1 | [-15.5, +3.2] (episode) | [-19.3, +4.4] |  |
| 330 | 5.2 | full − STAC, same-task, π0.5-S seen | -4.9 [-9.7, -0.9] | task | task | -4.9 | [-9.8, +0.1] (episode) | [-9.7, -0.9] | **DISAGREE: task interval excludes 0, unit does not** |
| 331 | 5.2 | full − STAC, same-task, π0.5-S unseen | -5.8 [-11.2, -0.8] | task | task | -5.8 | [-10.3, -1.5] (episode) | [-11.2, -0.8] |  |
| 333 | 5.2 | full − action-only, same-task, π0 seen (claim: 'every interval includes zero') |   | unspecified |  | -2.2 | [-9.8, +5.3] (episode) | [-9.8, +5.0] |  |
| 333 | 5.2 | full − action-only, same-task, π0 unseen (claim: 'every interval includes zero') |   | unspecified |  | -0.3 | [-7.5, +7.3] (episode) | [-14.1, +9.0] |  |
| 333 | 5.2 | full − action-only, same-task, OpenVLA seen (claim: 'every interval includes zero') |   | unspecified |  | +0.1 | [-4.9, +5.0] (episode) | [-3.3, +4.4] |  |
| 333 | 5.2 | full − action-only, same-task, OpenVLA unseen (claim: 'every interval includes zero') |   | unspecified |  | -1.9 | [-5.6, +1.5] (episode) | [-6.0, +2.5] |  |
| 333 | 5.2 | full − action-only, same-task, GR00T seen (claim: 'every interval includes zero') |   | unspecified |  | +0.5 | [-1.1, +2.0] (episode) | [-0.8, +2.0] |  |
| 333 | 5.2 | full − action-only, same-task, GR00T unseen (claim: 'every interval includes zero') |   | unspecified |  | +1.3 | [-0.2, +2.8] (episode) | [-1.3, +3.9] |  |
| 333 | 5.2 | full − action-only, same-task, π0.5-S seen (claim: 'every interval includes zero') |   | unspecified |  | +1.8 | [-4.5, +8.5] (episode) | [-5.0, +8.5] |  |
| 333 | 5.2 | full − action-only, same-task, π0.5-S unseen (claim: 'every interval includes zero') |   | unspecified |  | +0.3 | [-4.3, +5.0] (episode) | [-5.6, +5.7] |  |
| 333 | 5.2 | full − action-only, same-task, π0.5-L seen (claim: 'every interval includes zero') |   | unspecified |  | -0.8 | [-7.8, +5.7] (episode) | [-9.7, +3.3] |  |
| 333 | 5.2 | full − action-only, same-task, π0.5-L unseen (claim: 'every interval includes zero') |   | unspecified |  | -1.8 | [-6.9, +3.0] (episode) | [-4.4, +0.4] |  |
| 450 | 6 | SAFE-MLP − STAC, PAPER, π0.5-S seen | +13.1 [+5.0, +21.3] | task | task | +13.1 | [+8.9, +17.1] (episode) | [+5.0, +21.3] |  |
| 451 | 6 | SAFE-MLP − STAC, same-task, π0.5-S seen | -0.1 [-6.6, +5.9] | task | task | -0.1 | [-6.6, +6.8] (episode) | [-6.6, +5.9] |  |
| 492 | 6.1 | Mahalanobis − STAC, SAFE metric, seen (SAFE data) | +9.9 [+5.7, +14.2] | unit | unit | +9.9 | [+5.7, +14.2] (rollout) | [+4.2, +16.8] |  |
| 493 | 6.1 | Mahalanobis − STAC, same-task, seen (SAFE data) | +3.3 [-4.8, +11.2] | unit | unit | +3.3 | [-4.8, +11.2] (rollout) | [-3.8, +11.9] |  |
| 499 | 6.1 | SAFE-LSTM − STAC, SAFE metric, seen | +9.0 [+4.7, +13.5] | both | unit | +9.0 | [+4.7, +13.5] (rollout) | [+0.7, +16.2] |  |
| 500 | 6.1 | SAFE-LSTM − STAC, same-task, seen | +1.0 [-8.1, +10.5] | unit | unit | +1.0 | [-8.1, +10.5] (rollout) | [-9.6, +13.2] |  |
| 501 | 6.1 | SAFE-LSTM − STAC, same-task, unseen | -14.1 [-23.9, -4.6] | both | unit | -14.1 | [-23.9, -4.6] (rollout) | [-24.8, +6.4] | **DISAGREE: unit interval excludes 0, task does not** |
| 508 | 6.1 | SAFE-MLP − STAC, SAFE metric, seen | +6.4 [+2.2, +11.1] | both | unit | +6.4 | [+2.2, +11.1] (rollout) | [-2.0, +14.5] | **DISAGREE: unit interval excludes 0, task does not** |
| 509 | 6.1 | SAFE-MLP − STAC, same-task, seen | -9.4 [-20.1, +1.0] | unit | unit | -9.4 | [-20.1, +1.0] (rollout) | [-19.1, +3.9] |  |
| 509 | 6.1 | SAFE-MLP − STAC, same-task, unseen | -18.9 [-30.5, -7.8] | both | unit | -18.9 | [-30.5, -7.8] (rollout) | [-29.2, -0.6] |  |
| 992 | 8.1 | gate+timer − ActProbe (10 %), π0 | +11.3 [+5.2, +17.3] | unit | unit | +11.3 | [+5.2, +17.3] (episode) | [-21.7, +31.9] | **DISAGREE: unit interval excludes 0, task does not** |
| 992 | 8.1 | gate+timer − ActProbe (10 %), π0.5-S | +2.0 [-2.9, +7.2] | unit | unit | +2.0 | [-2.9, +7.2] (episode) | [-16.4, +20.1] |  |
| 993 | 8.1 | gate+timer − ActProbe (10 %), GR00T (no interval quoted) | -6.4  | none |  | -6.4 | [-7.9, -5.0] (episode) | [-18.9, +6.6] | **DISAGREE: unit interval excludes 0, task does not** |
| 993 | 8.1 | gate+timer − ActProbe (10 %), π0.5-L (no interval quoted) | -6.9  | none |  | -6.9 | [-12.0, -1.8] (episode) | [-25.6, +12.1] | **DISAGREE: unit interval excludes 0, task does not** |
| 993 | 8.1 | gate+timer − ActProbe (10 %), OpenVLA | -12.9 [-18.2, -8.1] | unit | unit | -12.9 | [-18.2, -8.1] (episode) | [-31.9, +11.8] | **DISAGREE: unit interval excludes 0, task does not** |
| 994 | 8.1 | (5) − (3) (10 %), OpenVLA | +13.0 [+8.3, +17.9] | unit | unit | +13.0 | [+8.3, +17.9] (episode) | [-7.3, +29.7] | **DISAGREE: unit interval excludes 0, task does not** |
| 995 | 8.1 | (5) − (3) (10 %), GR00T | +5.6 [+4.7, +6.6] | unit | unit | +5.6 | [+4.7, +6.6] (episode) | [+1.0, +10.3] |  |
| 1005 | 8.1 | gate + SAFE-LSTM OR timer − gate+timer (10 %), π0.5-S | +9.5 [+6.2, +12.5] | unit | unit | +9.5 | [+6.2, +12.5] (episode) | [-0.7, +19.5] | **DISAGREE: unit interval excludes 0, task does not** |
| 1005 | 8.1 | gate + SAFE-LSTM OR timer − gate+timer (10 %), π0.5-L | +9.1 [+3.0, +15.3] | unit | unit | +9.1 | [+3.0, +15.3] (episode) | [-13.2, +29.5] | **DISAGREE: unit interval excludes 0, task does not** |
| 1035 | 8.1 | unseen: action-only − STAC (10 %), π0 | +17.6 [+7.7, +23.6] | task | task | +17.6 | [+14.3, +20.9] (episode) | [+7.7, +23.6] |  |
| 1036 | 8.1 | unseen: action-only − STAC (10 %), OpenVLA | +21.0 [+16.2, +26.6] | task | task | +21.0 | [+17.7, +24.3] (episode) | [+16.2, +26.6] |  |
| 1036 | 8.1 | unseen: action-only − STAC (10 %), GR00T | +9.2 [+4.4, +13.9] | task | task | +9.2 | [+8.2, +10.2] (episode) | [+4.4, +13.9] |  |
| 1036 | 8.1 | unseen: action-only − STAC (10 %), π0.5-L | -11.5 [-16.1, -5.8] | task | task | -11.5 | [-14.2, -9.0] (episode) | [-16.1, -5.8] |  |
| 1084 | 8.1 | own: gate + STAC OR timer − gate+timer (10 %), all 40 | +9.1 [+6.8, +11.4] | both | NO MATCH | +9.9 | [+6.6, +13.1] (twin) | [-3.1, +25.4] | **DISAGREE: unit interval excludes 0, task does not** |
| 1107 | 8.1 | D5 level: refuse-if-both-failed then STAC OR timer (R3), 10 % | +67.5 [+62.4, +72.6] | unit | NO MATCH | 68.3 | [63.2, 73.2] (scene) | [59.5, 78.7] |  |
| 1108 | 8.1 | D5 level: per-count STAC thresholds OR timer (R4), 10 % | +72.7 [+68.2, +77.1] | unit | NO MATCH | 71.8 | [67.4, 76.3] (scene) | [63.9, 80.1] |  |
| 1113 | 8.1 | D5: R3 − R1b (10 %) | +17.2 [+12.0, +22.2] | both | NO MATCH | +20.1 | [+15.5, +24.7] (scene) | [+13.5, +28.1] |  |
| 1114 | 8.1 | D5: R4 − R1b (10 %) | +22.4 [+17.6, +26.9] | unit | NO MATCH | +23.6 | [+19.3, +28.0] (scene) | [+15.3, +32.5] |  |
| 1126 | 8.1 | own: ActProbe alone − STAC alone (10 %), all 40 | +9.0 [+7.5, +10.5] | both | NO MATCH | +8.0 | [+6.6, +9.4] (twin) | [+3.2, +12.0] |  |
| 1127 | 8.1 | own: gate+ActProbe OR timer − gate+STAC OR timer (10 %), all 40 | +2.8 [+1.8, +3.7] | both | NO MATCH | +2.6 | [+1.1, +4.2] (twin) | [-2.5, +9.5] | **DISAGREE: unit interval excludes 0, task does not** |
| 1128 | 8.1 | own: same at 5 %, all 40 | +7.8 [+3.2, +13.6] | task | NO MATCH | +4.7 | [+2.7, +6.9] (twin) | [-4.4, +14.9] | **DISAGREE: unit interval excludes 0, task does not** |
| 1138 | 8.1 | own: STAC alone, systematic − chance failures, time saved | +9.2 [+5.7, +13.2] | unit | NO MATCH | +8.8 | [+5.1, +12.7] (twin) | n/a | task-cluster interval not available |

**Flagged (17 differences where one interval type excludes zero and the other does not):**

- line 294 (full − task prior, PAPER, π0.5-L seen): point +4.5, unit [-0.1, +9.3], task [+2.8, +16.8]; draft gives only the task-cluster interval.
- line 305 (full − action-only, PAPER, GR00T unseen): point -8.0, unit [-9.6, -6.3], task [-19.9, +2.8]; draft gives both intervals.
- line 329 (full − STAC, same-task, OpenVLA unseen): point +10.6, unit [+1.8, +19.3], task [-7.1, +27.2]; draft gives only the task-cluster interval.
- line 330 (full − STAC, same-task, π0 seen): point -8.7, unit [-19.0, +1.4], task [-15.9, -1.9]; draft gives only the task-cluster interval.
- line 330 (full − STAC, same-task, π0.5-S seen): point -4.9, unit [-9.8, +0.1], task [-9.7, -0.9]; draft gives only the task-cluster interval.
- line 501 (SAFE-LSTM − STAC, same-task, unseen): point -14.1, unit [-23.9, -4.6], task [-24.8, +6.4]; draft gives both intervals.
- line 508 (SAFE-MLP − STAC, SAFE metric, seen): point +6.4, unit [+2.2, +11.1], task [-2.0, +14.5]; draft gives both intervals.
- line 992 (gate+timer − ActProbe (10 %), π0): point +11.3, unit [+5.2, +17.3], task [-21.7, +31.9]; draft gives only the unit interval.
- line 993 (gate+timer − ActProbe (10 %), GR00T (no interval quoted)): point -6.4, unit [-7.9, -5.0], task [-18.9, +6.6]; draft gives no interval.
- line 993 (gate+timer − ActProbe (10 %), π0.5-L (no interval quoted)): point -6.9, unit [-12.0, -1.8], task [-25.6, +12.1]; draft gives no interval.
- line 993 (gate+timer − ActProbe (10 %), OpenVLA): point -12.9, unit [-18.2, -8.1], task [-31.9, +11.8]; draft gives only the unit interval.
- line 994 ((5) − (3) (10 %), OpenVLA): point +13.0, unit [+8.3, +17.9], task [-7.3, +29.7]; draft gives only the unit interval.
- line 1005 (gate + SAFE-LSTM OR timer − gate+timer (10 %), π0.5-S): point +9.5, unit [+6.2, +12.5], task [-0.7, +19.5]; draft gives only the unit interval.
- line 1005 (gate + SAFE-LSTM OR timer − gate+timer (10 %), π0.5-L): point +9.1, unit [+3.0, +15.3], task [-13.2, +29.5]; draft gives only the unit interval.
- line 1084 (own: gate + STAC OR timer − gate+timer (10 %), all 40): point +9.9, unit [+6.6, +13.1], task [-3.1, +25.4]; draft gives both intervals.
- line 1127 (own: gate+ActProbe OR timer − gate+STAC OR timer (10 %), all 40): point +2.6, unit [+1.1, +4.2], task [-2.5, +9.5]; draft gives both intervals.
- line 1128 (own: same at 5 %, all 40): point +4.7, unit [+2.7, +6.9], task [-4.4, +14.9]; draft gives only the task-cluster interval.

**Quoted intervals that match neither csv interval:** 9: line 1084 own: gate + STAC OR timer − gate+timer (10 %), all 40; line 1107 D5 level: refuse-if-both-failed then STAC OR timer (R3), 10 %; line 1108 D5 level: per-count STAC thresholds OR timer (R4), 10 %; line 1113 D5: R3 − R1b (10 %); line 1114 D5: R4 − R1b (10 %); line 1126 own: ActProbe alone − STAC alone (10 %), all 40; line 1127 own: gate+ActProbe OR timer − gate+STAC OR timer (10 %), all 40; line 1128 own: same at 5 %, all 40; line 1138 own: STAC alone, systematic − chance failures, time saved

**Line 333–334 claim** ("Full minus action-only is between −2.2 and +1.8 in all ten cells and every interval includes zero"): ensemble points range -2.2 to +1.8; cells whose unit interval excludes 0: 0; task interval excludes 0: 0.

**Clusters (tasks) per setting** (`T2_clusters.csv`): the task-cluster bootstrap resamples all tasks of the setting (n below); the same-task metric only has pairs in tasks with both outcomes.

| setting | protocol | tasks resampled | tasks contributing same-task pairs (RUN, q025) |
|---|---|---|---|
| π0 | seen | 10 | 9 |
| π0 | unseen | 10 | 9 |
| OpenVLA | seen | 10 | 10 |
| OpenVLA | unseen | 10 | 10 |
| GR00T | seen | 22 | 22 |
| GR00T | unseen | 22 | 22 |
| π0.5-S | seen | 24 | 22 |
| π0.5-S | unseen | 24 | 22 |
| π0.5-L | seen | 5 | 5 |
| π0.5-L | unseen | 5 | 5 |
| SAFE pi0-FAST LIBERO-10 (SAFE splits) | seen / unseen | 7 / 3 per seed split | see g4 files |
| own rollouts (SmolVLA) | all40 / libero_10 | 40 / 10 |  |
| replicated scenes (rep_decision) | LIBERO-10 | 10 tasks (500 scenes) |  |

**Reproduction check:** line 329, OpenVLA seen same-task full − STAC +14.6 [+1.7, +27.7] = +14.55 [+1.69, +27.74] (task-cluster row of bootstrap.csv) — reproduced.


## T3. Decision table with row (7), and matched-loss comparison

### T3.1 Seen tasks, 10 % budget (failing-attempt time saved %, realised test successes lost % in parentheses; ± = sd over the 3 probe seeds)

Source: `results/opvalue/decomposition.csv` (columns saved_mean, saved_sd, lost_mean, lost_sd, auc20; one row per rule × setting) = `results/opvalue/summary.md` §H4. AUC20 = mean over loss levels 0–20 % of the best test time saved at test loss ≤ x over the family's whole grid (test envelope: optimistic). `AUC20 (recomp.)` = recomputed here from `frontier.csv` (check).

| row | rule | π0 | OpenVLA | GR00T | π0.5-S | π0.5-L | AUC20 π0 / OpenVLA / GR00T / π0.5-S / π0.5-L |
|---|---|---|---|---|---|---|---|
| (1) task gate only | `task_gate` | 52.3 (8.7) | 17.5 (4.5) | 43.3 (9.7) | 31.3 (9.1) | 33.9 (10.7) | 47.5 / 15.6 / 38.6 / 23.5 / 21.7 |
| (2) timer only | `timer` | 16.3 (5.2) | 21.0 (10.8) | 33.1 (9.5) | 36.2 (8.0) | 28.5 (9.0) | 15.5 / 15.5 / 27.7 / 31.0 / 21.3 |
| (3) gate + timer | `gate+timer` | 61.2 (10.7) | 26.2 (6.9) | 49.6 (10.3) | 44.9 (10.4) | 38.9 (10.7) | 55.1 / 24.5 / 44.0 / 38.9 / 30.9 |
| (4) + STAC task-norm (no training) | `gate+stac_cumsum_tasknorm_global OR timer` | 63.9 (10.9) | 35.3 (8.7) | 49.6 (10.3) | 44.9 (10.4) | 53.7 (22.1) | 58.1 / 29.2 / 44.6 / 43.3 / 38.7 |
| (5) + learned action evidence | `gate+feat_only_global OR timer` | 63.3 ± 2.1 (11.4 ± 1.5) | 39.3 ± 4.2 (10.0 ± 0.5) | 55.2 ± 1.0 (9.8 ± 0.3) | 47.8 ± 2.6 (9.9 ± 1.3) | 40.6 ± 1.5 (11.7 ± 0.9) | 58.3 / 32.5 / 49.3 / 44.4 / 34.2 |
| (6) ActProbe as published | `full_global` | 49.9 ± 3.7 (9.0 ± 0.5) | 39.2 ± 2.0 (10.5 ± 1.1) | 56.0 ± 0.7 (10.5 ± 0.1) | 42.9 ± 1.5 (8.3 ± 0.1) | 45.8 ± 8.6 (13.7 ± 5.9) | 39.5 / 26.5 / 44.6 / 38.5 / 22.6 |
| (7) gate + ActProbe OR timer | `gate+full_global OR timer` | 61.2 ± 0.0 (10.7 ± 0.0) | 45.0 ± 2.7 (12.8 ± 1.5) | 57.6 ± 0.8 (10.3 ± 0.3) | 45.9 ± 1.7 (9.7 ± 1.2) | 47.0 ± 8.4 (15.0 ± 5.0) | 57.3 / 31.7 / 51.1 / 44.5 / 32.0 |

Best of the seven rows by time saved at 10 % (realised loss): π0: (4) + STAC task-norm (no training) 63.9 (loss 10.9); OpenVLA: (7) gate + ActProbe OR timer 45.0 (loss 12.8); GR00T: (7) gate + ActProbe OR timer 57.6 (loss 10.3); π0.5-S: (5) + learned action evidence 47.8 (loss 9.9); π0.5-L: (4) + STAC task-norm (no training) 53.7 (loss 22.1).

AUC20 recomputed from frontier.csv: max |difference| to decomposition.csv = 0.0000 points.
Our val selection re-implemented from `frontier.csv` reproduces `selected.csv` (val_loo, 5 % and 10 %) in 500 / 500 (setting, rule, seed, budget) cases (seen) and `unseen2_selected.csv` in 160 / 160 (unseen).

Note (π0, row 7 = row 3 exactly, 61.2 (10.7), sd 0): at 10 % validation selects the gate + timer point with the detector off in all three seeds (H3: Δ = +0.0).

### T3.2 Unseen tasks, 10 % budget (no task history: no gate, no per-task timer; pooled timer)

Source: `results/opvalue/unseen2_selected.csv` (val_loo, budget 0.1; mean ± sd over seeds of test_fail_saved / test_succ_lost) = `summary_unseen2.md`; AUC20 recomputed from `unseen2_frontier.csv` (equals the summary_unseen2.md AUC20 table to rounding).

| rule | π0 | OpenVLA | GR00T | π0.5-S | π0.5-L | AUC20 π0 / OpenVLA / GR00T / π0.5-S / π0.5-L |
|---|---|---|---|---|---|---|
| pooled timer (`timer_pooled`) | 36.2 (9.6) | 11.0 (6.6) | 34.9 (9.3) | 20.4 (11.6) | 21.8 (14.8) | 28.6 / 15.5 / 24.3 / 12.4 / 13.4 |
| STAC-Single OR pooled timer (`stac_cumsum_global OR timer_pooled`) | 36.7 (9.6) | 19.0 (10.1) | 39.3 (10.0) | 43.0 (9.0) | 36.8 (8.2) | 35.3 / 20.0 / 34.0 / 36.8 / 30.0 |
| action-only probe OR pooled timer (`feat_only_global OR timer_pooled`) | 51.1 ± 0.9 (13.6 ± 1.1) | 38.7 ± 2.1 (11.3 ± 1.0) | 48.6 ± 1.1 (12.0 ± 0.5) | 42.5 ± 1.6 (13.2 ± 1.4) | 29.6 ± 1.3 (10.9 ± 4.2) | 40.0 / 28.1 / 37.9 / 32.1 / 27.8 |
| ActProbe as published (`full_global`) | 47.0 ± 6.7 (11.7 ± 2.5) | 35.5 ± 2.6 (13.4 ± 2.2) | 53.8 ± 1.8 (18.7 ± 3.2) | 40.7 ± 1.9 (14.9 ± 1.4) | 23.8 ± 3.7 (6.8 ± 1.7) | 33.5 / 20.2 / 31.6 / 28.3 / 20.4 |
| ActProbe OR pooled timer (`full_global OR timer_pooled`) | 48.9 ± 6.0 (12.3 ± 2.6) | 35.8 ± 2.5 (13.7 ± 2.3) | 53.8 ± 1.8 (18.7 ± 3.2) | 40.8 ± 2.0 (15.8 ± 0.4) | 25.4 ± 3.4 (7.7 ± 1.7) | 37.8 / 22.6 / 34.0 / 29.0 / 21.6 |

### T3.3 Matched realised loss: failing-attempt time saved % at a realised test loss of 5 % and 10 %

Method: **validation-selected frontier** (it exists, so it is the primary column): for budgets B = 0, 0.001, …, 0.400 the point is chosen on validation exactly as in `opv_analysis2.py::select2` (seen) / `opv_unseen2.py` (unseen) and evaluated on test; time saved at realised loss x is linearly interpolated between the last selected point with test loss < x and the first with test loss ≥ x (first crossing in B order; the realised loss is not monotone in B, so this is a definition, not the only possible one). Probes: per seed, then mean ± sd. In parentheses, optimistic test envelopes over the whole grid: *hull* = upper concave hull of the test points at loss x (best randomised mix of two grid points — comparable to the interpolated value), *step* = best single grid point with test loss ≤ x (`opv_analysis.py::best_at`, the AUC20 envelope). The interpolated val-selected value can exceed *step* because interpolation mixes two operating points. File: `results/review_tables/T3_matched.csv` (per-seed values and the budget at which the crossing happened).

| protocol | rule | x | π0 | OpenVLA | GR00T | π0.5-S | π0.5-L |
|---|---|---|---|---|---|---|---|
| seen | (3) gate + timer | 5 % | 53.3 (hull 53.3, step 48.9) | 19.2 (hull 19.2, step 17.5) | 33.7 (hull 33.8, step 33.2) | 31.1 (hull 32.7, step 30.5) | 17.9 (hull 21.0, step 17.6) |
| seen | (3) gate + timer | 10 % | 60.4 (hull 60.8, step 55.5) | 29.5 (hull 31.5, step 26.2) | 49.1 (hull 49.7, step 48.0) | 44.4 (hull 46.0, step 42.4) | 37.1 (hull 39.8, step 30.0) |
| seen | (4) gate + STAC task-norm OR timer | 5 % | 57.6 (hull 58.1, step 56.9) | 21.4 (hull 22.8, step 19.3) | 33.7 (hull 34.3, step 33.2) | 32.2 (hull 34.7, step 30.5) | 17.9 (hull 33.2, step 25.1) |
| seen | (4) gate + STAC task-norm OR timer | 10 % | 61.7 (hull 65.1, step 56.9) | 36.7 (hull 37.1, step 35.3) | 49.1 (hull 49.8, step 48.2) | 44.7 (hull 49.8, step 49.2) | 37.4 (hull 48.7, step 48.5) |
| seen | gate + STAC-Single OR timer | 5 % | 57.0 (hull 57.1, step 57.0) | 13.6 (hull 19.2, step 17.5) | 36.0 (hull 37.5, step 34.9) | 36.7 (hull 38.6, step 36.0) | 17.9 (hull 24.2, step 17.6) |
| seen | gate + STAC-Single OR timer | 10 % | 62.2 (hull 64.1, step 61.2) | 32.5 (hull 32.6, step 26.2) | 50.9 (hull 52.4, step 50.9) | 45.5 (hull 52.8, step 51.9) | 38.2 (hull 40.7, step 37.1) |
| seen | (5) gate + action-only probe OR timer | 5 % | 57.7 ± 1.0 (hull 57.8, step 56.3) | 21.6 ± 3.1 (hull 23.3, step 19.1) | 39.6 ± 1.0 (hull 40.4, step 38.7) | 34.9 ± 1.2 (hull 37.3, step 35.5) | 17.9 ± 0.0 (hull 27.6, step 22.1) |
| seen | (5) gate + action-only probe OR timer | 10 % | 61.8 ± 0.7 (hull 64.8, step 61.8) | 39.4 ± 2.8 (hull 39.8, step 36.5) | 55.5 ± 0.8 (hull 55.9, step 54.7) | 48.1 ± 2.2 (hull 52.1, step 49.9) | 38.0 ± 0.8 (hull 42.7, step 40.2) |
| seen | (6) ActProbe as published | 5 % | 32.9 ± 3.5 (hull 33.6, step 22.6) | 21.6 ± 1.7 (hull 21.6, step 20.1) | 39.7 ± 1.6 (hull 39.7, step 29.9) | 36.3 ± 2.0 (hull 36.3, step 34.2) | n/a (hull 19.4, step 0.0) † |
| seen | (6) ActProbe as published | 10 % | 51.8 ± 4.7 (hull 51.8, step 49.9) | 37.1 ± 1.8 (hull 37.1, step 24.8) | 54.4 ± 0.5 (hull 54.4, step 40.0) | 45.7 ± 0.8 (hull 45.8, step 42.9) | 36.2 ± 6.1 (hull 37.1, step 21.5) † |
| seen | (7) gate + ActProbe OR timer | 5 % | 54.0 ± 0.9 (hull 54.3, step 51.7) | 21.8 ± 1.3 (hull 22.8, step 20.1) | 41.4 ± 0.1 (hull 42.1, step 40.5) | 35.0 ± 0.4 (hull 38.5, step 36.2) | 17.9 ± 0.0 (hull 21.1, step 17.6) |
| seen | (7) gate + ActProbe OR timer | 10 % | 61.0 ± 0.5 (hull 63.0, step 61.7) | 38.1 ± 0.6 (hull 39.4, step 37.5) | 56.9 ± 0.8 (hull 57.6, step 55.2) | 46.1 ± 1.3 (hull 51.3, step 50.9) | 38.1 ± 2.8 (hull 40.2, step 34.7) |
| seen | STAC-Single OR timer | 5 % | 27.5 (hull 28.9, step 27.4) | 13.9 (hull 14.5, step 12.3) | 29.1 (hull 29.4, step 28.7) | 36.7 (hull 38.6, step 30.3) | 22.8 (hull 24.2, step 17.6) |
| seen | STAC-Single OR timer | 10 % | 34.7 (hull 35.7, step 34.6) | 22.6 (hull 23.1, step 19.0) | 39.7 (hull 39.9, step 37.5) | 46.3 (hull 46.3, step 46.0) | 38.4 (hull 39.3, step 37.1) |
| unseen | pooled timer | 5 % | 27.7 (hull 27.7, step 27.0) | 8.7 (hull 11.0, step 3.9) | 17.7 (hull 18.9, step 16.5) | n/a (hull 8.9, step 0.0) † | 14.6 (hull 15.4, step 13.3) |
| unseen | pooled timer | 10 % | 36.4 (hull 36.4, step 36.2) | 21.3 (hull 21.9, step 11.0) | 35.7 (hull 35.7, step 34.9) | 16.2 (hull 17.8, step 6.4) | 18.3 (hull 21.3, step 13.3) |
| unseen | STAC-Single OR pooled timer | 5 % | 30.5 (hull 30.6, step 30.2) | 10.8 (hull 13.8, step 10.1) | 20.6 (hull 29.7, step 29.0) | 13.4 (hull 36.5, step 35.5) | 21.0 (hull 25.6, step 20.6) |
| unseen | STAC-Single OR pooled timer | 10 % | 39.7 (hull 41.1, step 39.5) | 18.9 (hull 24.8, step 17.7) | 39.1 (hull 39.7, step 39.0) | 43.0 (hull 43.8, step 43.0) | 23.5 (hull 39.8, step 36.8) |
| unseen | action-only probe OR pooled timer | 5 % | 39.4 ± 0.6 (hull 39.4, step 38.2) | 19.7 ± 4.0 (hull 21.5, step 18.5) | 25.6 ± 1.0 (hull 33.3, step 25.4) | 10.7 ± 1.6 (hull 30.4, step 20.4) | 20.4 ± 2.7 (hull 22.1, step 18.3) |
| unseen | action-only probe OR pooled timer | 10 % | 46.5 ± 0.6 (hull 46.9, step 43.0) | 34.8 ± 2.2 (hull 36.1, step 22.7) | 43.2 ± 1.5 (hull 44.7, step 40.4) | 35.6 ± 0.3 (hull 38.8, step 35.0) | 24.6 ± 1.8 (hull 33.8, step 30.0) |
| unseen | ActProbe as published | 5 % | 28.0 ± 6.3 (hull 29.7, step 23.4) | 16.3 ± 0.5 (hull 16.4, step 10.9) | 30.2 ± 1.9 (hull 30.2, step 26.3) | 26.4 ± 2.4 (hull 26.4, step 20.9) | 19.6 ± 0.3 (hull 19.7, step 19.4) |
| unseen | ActProbe as published | 10 % | 39.1 ± 5.1 (hull 43.4, step 27.3) | 28.2 ± 1.2 (hull 28.7, step 17.1) | 40.9 ± 3.3 (hull 40.9, step 35.8) | 34.9 ± 2.6 (hull 34.9, step 31.5) | 27.0 ± 1.7 (hull 28.1, step 24.9) |
| unseen | ActProbe OR pooled timer | 5 % | 29.9 ± 5.0 (hull 31.8, step 30.4) | 16.0 ± 0.6 (hull 16.4, step 11.8) | 26.7 ± 1.0 (hull 30.2, step 26.3) | 10.2 ± 1.0 (hull 26.4, step 20.9) | 19.6 ± 0.4 (hull 20.1, step 19.4) |
| unseen | ActProbe OR pooled timer | 10 % | 41.0 ± 4.5 (hull 45.3, step 39.7) | 25.9 ± 2.0 (hull 28.7, step 19.5) | 39.8 ± 4.5 (hull 41.1, step 39.5) | 32.2 ± 1.0 (hull 35.1, step 32.2) | 23.7 ± 0.6 (hull 29.1, step 26.4) |

† = see note column of T3_matched.csv (frontier does not bracket x for at least one seed; value n/a or averaged over the seeds where it is defined).

### T3.4 Differences at matched realised loss (percentage points; mean ± sd over seeds of per-seed differences; hull = difference of the optimistic hull envelopes)

| protocol | difference | x | π0 | OpenVLA | GR00T | π0.5-S | π0.5-L |
|---|---|---|---|---|---|---|---|
| seen | (5) − (3) | 5 % | +4.4 ± 1.0 (hull +4.5) | +2.4 ± 3.1 (hull +4.1) | +5.9 ± 1.0 (hull +6.6) | +3.9 ± 1.2 (hull +4.6) | +0.0 ± 0.0 (hull +6.5) |
| seen | (5) − (3) | 10 % | +1.4 ± 0.7 (hull +4.1) | +9.9 ± 2.8 (hull +8.3) | +6.4 ± 0.8 (hull +6.2) | +3.7 ± 2.2 (hull +6.1) | +0.9 ± 0.8 (hull +2.9) |
| seen | (7) − (3) | 5 % | +0.7 ± 0.9 (hull +1.0) | +2.6 ± 1.3 (hull +3.6) | +7.7 ± 0.1 (hull +8.3) | +3.9 ± 0.4 (hull +5.7) | +0.0 ± 0.0 (hull +0.1) |
| seen | (7) − (3) | 10 % | +0.5 ± 0.5 (hull +2.3) | +8.7 ± 0.6 (hull +8.0) | +7.8 ± 0.8 (hull +7.8) | +1.7 ± 1.3 (hull +5.3) | +1.0 ± 2.8 (hull +0.3) |
| seen | (7) − (5) | 5 % | -3.7 ± 1.8 (hull -3.5) | +0.2 ± 1.9 (hull -0.5) | +1.8 ± 1.1 (hull +1.7) | +0.0 ± 0.8 (hull +1.2) | +0.0 ± 0.0 (hull -6.5) |
| seen | (7) − (5) | 10 % | -0.9 ± 0.7 (hull -1.8) | -1.2 ± 3.4 (hull -0.4) | +1.3 ± 1.0 (hull +1.6) | -2.0 ± 1.9 (hull -0.8) | +0.1 ± 2.0 (hull -2.5) |
| seen | (6) − (3) | 5 % | -20.4 ± 3.5 (hull -19.7) | +2.4 ± 1.7 (hull +2.4) | +6.0 ± 1.6 (hull +5.8) | +5.2 ± 2.0 (hull +3.5) | n/a (hull -1.6) |
| seen | (6) − (3) | 10 % | -8.6 ± 4.7 (hull -9.0) | +7.7 ± 1.8 (hull +5.7) | +5.3 ± 0.5 (hull +4.7) | +1.3 ± 0.8 (hull -0.3) | -0.9 ± 6.1 (hull -2.7) |
| seen | (4) − (3) | 5 % | +4.3 (hull +4.8) | +2.2 (hull +3.6) | -0.0 (hull +0.5) | +1.2 (hull +1.9) | +0.0 (hull +12.2) |
| seen | (4) − (3) | 10 % | +1.3 (hull +4.3) | +7.2 (hull +5.7) | -0.0 (hull +0.1) | +0.3 (hull +3.8) | +0.2 (hull +8.9) |
| seen | (5) − (STAC OR timer) | 5 % | +30.2 ± 1.0 (hull +28.9) | +7.7 ± 3.1 (hull +8.8) | +10.4 ± 1.0 (hull +11.0) | -1.7 ± 1.2 (hull -1.3) | -4.9 ± 0.0 (hull +3.3) |
| seen | (5) − (STAC OR timer) | 10 % | +27.2 ± 0.7 (hull +29.2) | +16.8 ± 2.8 (hull +16.7) | +15.9 ± 0.8 (hull +16.0) | +1.8 ± 2.2 (hull +5.9) | -0.4 ± 0.8 (hull +3.4) |
| unseen | action-only OR timer − STAC OR timer | 5 % | +8.9 ± 0.6 (hull +8.8) | +8.9 ± 4.0 (hull +7.7) | +5.0 ± 1.0 (hull +3.6) | -2.6 ± 1.6 (hull -6.1) | -0.6 ± 2.7 (hull -3.5) |
| unseen | action-only OR timer − STAC OR timer | 10 % | +6.8 ± 0.6 (hull +5.9) | +15.9 ± 2.2 (hull +11.3) | +4.1 ± 1.5 (hull +5.1) | -7.4 ± 0.3 (hull -5.0) | +1.1 ± 1.8 (hull -6.0) |
| unseen | ActProbe OR timer − STAC OR timer | 5 % | -0.6 ± 5.0 (hull +1.2) | +5.3 ± 0.6 (hull +2.6) | +6.1 ± 1.0 (hull +0.6) | -3.2 ± 1.0 (hull -10.1) | -1.5 ± 0.4 (hull -5.4) |
| unseen | ActProbe OR timer − STAC OR timer | 10 % | +1.3 ± 4.5 (hull +4.2) | +7.0 ± 2.0 (hull +4.0) | +0.7 ± 4.5 (hull +1.4) | -10.8 ± 1.0 (hull -8.7) | +0.2 ± 0.6 (hull -10.8) |
| unseen | ActProbe OR timer − action-only OR timer | 5 % | -9.5 ± 4.5 (hull -7.6) | -3.6 ± 4.6 (hull -5.1) | +1.0 ± 1.9 (hull -3.1) | -0.5 ± 1.8 (hull -4.0) | -0.8 ± 2.4 (hull -2.0) |
| unseen | ActProbe OR timer − action-only OR timer | 10 % | -5.5 ± 4.2 (hull -1.6) | -8.9 ± 1.9 (hull -7.3) | -3.5 ± 3.3 (hull -3.6) | -3.4 ± 1.2 (hull -3.7) | -0.9 ± 1.8 (hull -4.8) |
| unseen | action-only OR timer − pooled timer | 5 % | +11.7 ± 0.6 (hull +11.7) | +11.0 ± 4.0 (hull +10.5) | +8.0 ± 1.0 (hull +14.4) | n/a (hull +21.5) | +5.8 ± 2.7 (hull +6.7) |
| unseen | action-only OR timer − pooled timer | 10 % | +10.1 ± 0.6 (hull +10.5) | +13.5 ± 2.2 (hull +14.1) | +7.6 ± 1.5 (hull +9.1) | +19.5 ± 0.3 (hull +21.0) | +6.3 ± 1.8 (hull +12.5) |

**Intervals for the matched-loss differences: not available.** `results/opvalue/bootstrap.csv` (H3) holds paired episode and task-cluster intervals only for differences at the *selected* 5 % / 10 % budget points (where the two rules have different realised losses), for six fixed pairs; the (7) − (5) pair is not among them, and no file holds resampled frontiers. Matched-loss intervals need per-episode abort times of every selected point (recomputable with `opv_analysis2.Setting`) and a bootstrap that re-interpolates on each resample — not run here.

**What a probe adds over gate + timer (seen tasks, range over the five settings):**
- at the 10 % budget (selected points, realised losses differ): action-only (5) − (3) +1.7 to +13.0; full (7) − (3) +0.0 to +18.8 (decomposition.csv, seed means).
- at matched realised loss 5 %: action-only +0.0 to +5.9, full +0.0 to +7.7; at 10 %: action-only +0.9 to +9.9, full +0.5 to +8.7 (validation-selected frontier).
- test hull envelope (optimistic): 5 %: action-only +4.1 to +6.6, full +0.1 to +8.3; 10 %: action-only +2.9 to +8.3, full +0.3 to +8.0.
- (7) − (5) at matched loss (val-selected): 5 % -3.7 to +1.8, 10 % -2.0 to +1.3: the instruction-conditioned probe adds nothing over the action-only probe once gate and timer are explicit.

**Reproduction check:** draft Table D row "ActProbe as published", GR00T: 56.0 ± 0.7 (10.5) → decomposition.csv 56.0 ± 0.7 (10.5) — reproduced. Row (7) GR00T (omitted from Table D): 57.6 ± 0.8 (10.3).


## T4. Published against ours, every baseline and probe row

### T4a. Original released partitions (3 fixed partitions, repo metric: max over the first ceil(0.25 × per-task max TEST length) calls; mean ± ddof-0 std over the 3 partitions as in the repo)

Source: `results/table1_repro_table.md` (columns named in `T4a_original_partitions.csv`); published = ActProbe Table 1 as recorded in that file (identical to the local copy of the arXiv text, lines 233–357).

| setting | ActProbe pub. / released ckpts (Δ) / retrained GPU, seed mean (Δ) | STAC-Single pub. / ours (Δ) [per partition] | cosine k-NN pub. / ours (Δ) [per partition] |
|---|---|---|---|
| pi0+LIBERO seen | 80.1 / 79.24 (-0.86) / 78.80 (-1.30) | 65.3 / 64.61 ± 2.75 [68.5/62.4/62.9] (-0.69) | 68.9 / n/a (no hidden states) |
| pi0+LIBERO unseen | 71.4 / 71.39 (-0.01) / 70.55 (-0.85) | 65.2 / 64.95 ± 8.34 [59.1/76.7/59.1] (-0.25) | 57.2 / n/a (no hidden states) |
| OpenVLA+LIBERO seen | 76.3 / 76.33 (+0.03) / 74.78 (-1.52) | — (omitted) / 49.36 ± 4.38 [50.6/43.5/54.0] | 72.1 / n/a (no hidden states) |
| OpenVLA+LIBERO unseen | 73.8 / 73.80 (+0.00) / 74.21 (+0.41) | — (omitted) / 61.91 ± 8.90 [68.2/68.2/49.3] | 42.0 / n/a (no hidden states) |
| GR00T+RoboCasa seen | 77.4 / 77.35 (-0.05) / 82.02 (+4.62) | 73.6 / 73.58 ± 0.86 [74.8/73.0/73.0] (-0.02) | 65.5 / n/a (no hidden states) |
| GR00T+RoboCasa unseen | 76.3 / 76.28 (-0.02) / 63.25 (-13.05) | 73.8 / 73.80 ± 7.80 [65.1/72.3/84.0] (+0.00) | 70.3 / n/a (no hidden states) |
| pi0.5+RoboCasaS seen | 70.0 / 70.00 (+0.00) / 69.72 (-0.28) | 62.3 / 62.88 ± 2.05 [60.0/64.6/64.1] (+0.58) | 56.3 / 58.17 ± 1.90 [55.9/58.1/60.5] (+1.87) |
| pi0.5+RoboCasaS unseen | 73.8 / 73.76 (-0.04) / 76.18 (+2.38) | 66.0 / 69.06 ± 5.41 [62.3/75.5/69.3] (+3.06) | 44.4 / 43.23 ± 7.06 [34.8/42.8/52.1] (-1.17) |
| pi0.5+RoboCasaL seen | 82.7 / 82.95 (+0.25) / 81.04 (-1.66) | 77.7 / 81.00 ± 1.30 [79.2/81.8/82.0] (+3.30) | 71.1 / 70.14 ± 7.78 [77.1/74.1/59.3] (-0.96) |

STAC-Single on OpenVLA: no published value (paper omits it; our number is the cumulative consecutive-action error, see T1). Cosine k-NN needs hidden states: released only for π0.5.

### T4b. Hidden-state baselines on ActProbe's π0.5 data: ours vs ActProbe's Table 1

Ours: `results/audit_HS/metrics_summary.csv` (PAPER = subset all, pooling pooled; probes seed mean ± sd (ddof 1) over 3 training seeds, ensemble in braces), STAC-Single from `results/audit_CV/metrics_summary.csv`. Published: ActProbe Table 1 [web: ActProbe arXiv 2606.08508v1, Table 1; local copy `papers/actprobe/actprobe_v1.txt` lines 233–357].

| detector | cell | published [web] | ours, official window: mean ± sd {ens} | Δ (official mean − pub.) | ours, cohort window (draft Table C uses the ensemble) |
|---|---|---|---|---|---|
| SAFE-LSTM | π0.5-S seen | 74.9 | 80.7 ± 0.1 {80.7} | +5.8 | 82.2 ± 0.1 {82.2} |
| SAFE-LSTM | π0.5-S unseen | 73.1 | 70.7 ± 0.3 {70.8} | -2.4 | 70.7 ± 0.3 {70.8} |
| SAFE-LSTM | π0.5-L seen | 80.9 | 77.5 ± 0.8 {77.5} | -3.4 | 79.2 ± 0.8 {79.1} |
| SAFE-LSTM | π0.5-L unseen | – (no unseen protocol) | 76.1 ± 1.3 {76.9} | n/a | 76.1 ± 1.3 {76.9} |
| SAFE-MLP | π0.5-S seen | 73.7 | 79.8 ± 0.3 {79.8} | +6.1 | 81.6 ± 0.3 {81.7} |
| SAFE-MLP | π0.5-S unseen | 71.0 | 70.1 ± 0.4 {70.5} | -0.9 | 70.1 ± 0.4 {70.5} |
| SAFE-MLP | π0.5-L seen | 74.7 | 75.4 ± 0.6 {75.5} | +0.7 | 76.2 ± 0.7 {76.1} |
| SAFE-MLP | π0.5-L unseen | – (no unseen protocol) | 69.0 ± 0.8 {69.1} | n/a | 69.0 ± 0.8 {69.1} |
| SAFE-LSTM-TDQC | π0.5-S seen | 73.9 | 76.4 ± 0.5 {77.2} | +2.5 | 78.7 ± 0.4 {79.5} |
| SAFE-LSTM-TDQC | π0.5-S unseen | 62.4 | 67.0 ± 1.4 {66.9} | +4.6 | 67.0 ± 1.4 {66.9} |
| SAFE-LSTM-TDQC | π0.5-L seen | 76.1 | 66.7 ± 2.0 {72.8} | -9.4 | 69.4 ± 2.5 {74.2} |
| SAFE-LSTM-TDQC | π0.5-L unseen | – (no unseen protocol) | 70.8 ± 2.3 {71.5} | n/a | 70.8 ± 2.3 {71.5} |
| SAFE-MLP-TDQC | π0.5-S seen | 74.8 | 77.6 ± 0.1 {77.7} | +2.8 | 79.1 ± 0.2 {79.3} |
| SAFE-MLP-TDQC | π0.5-S unseen | 70.4 | 71.9 ± 0.6 {72.0} | +1.5 | 71.9 ± 0.6 {72.0} |
| SAFE-MLP-TDQC | π0.5-L seen | 73.7 | 72.2 ± 1.4 {73.4} | -1.5 | 70.9 ± 1.4 {71.9} |
| SAFE-MLP-TDQC | π0.5-L unseen | – (no unseen protocol) | 72.4 ± 1.5 {74.5} | n/a | 72.4 ± 1.5 {74.5} |
| cosine k-NN | π0.5-S seen | 56.3 | 57.7 | +1.4 | 59.1 |
| cosine k-NN | π0.5-S unseen | 44.4 | 54.6 | +10.2 | 54.6 |
| cosine k-NN | π0.5-L seen | 71.1 | 67.5 | -3.6 | 69.2 |
| cosine k-NN | π0.5-L unseen | – (no unseen protocol) | 70.3 | n/a | 70.3 |
| STAC-Single | π0.5-S seen | 62.3 | 69.4 | +7.1 | 68.6 |
| STAC-Single | π0.5-S unseen | 66.0 | 70.3 | +4.3 | 70.3 |
| STAC-Single | π0.5-L seen | 77.7 | 76.1 | -1.6 | 77.3 |
| STAC-Single | π0.5-L unseen | – (no unseen protocol) | 71.9 | n/a | 71.9 |

Protocol differences (ours vs published): (1) partitions — published: three fixed released partitions (seen: 70/15/15 per task; unseen: 30 % of tasks held out, 7 of 24 on RoboCasa single-stage) with one model seed; ours: 5-fold stratified CV over episodes (seen) / task-grouped folds in which every task is held out once (unseen; multi-stage = leave-one-task-out), every episode tested once, 3 training seeds; (2) score — published: one model; ours: seed mean ± sd and seed ensemble (per-step mean of the 3 seeds); (3) window — published: first ceil(0.25 × longest TEST episode of the task) calls (= our `official_q25`); draft Table C uses the cohort window (longest episode of the task in the whole release; equal for unseen cells); (4) training — ours: ActProbe's released `code/train/train_<method>.py` (SAFE-MLP / LSTM / TDQC) exec'd verbatim on our folds (`scripts/hs_train.py` docstring), repo defaults, no sweep; published: "released SAFE codebase … default hyperparameters" (ActProbe App. E), split and selection unknown beyond that; (5) cosine k-NN is deterministic (no seeds).
Not computable: SAFE rows for π0, OpenVLA, GR00T (published SAFE-LSTM / SAFE-MLP: π0 78.2 / 77.3 seen, 59.2 / 58.9 unseen; OpenVLA 75.7 / 80.9, 55.9 / 67.9; GR00T 70.9 / 74.2, 61.3 / 61.5 [web: ActProbe Table 1]) — hidden states are released only for π0.5.

### T4c. SAFE's own π0-FAST LIBERO-10 rollouts (draft Table C2) with mean ± sd over SAFE's three task splits

Ours: per-seed values from `results/safe_own/g4_*/g4_per_seed.csv` and `composed_pi0fast.json` (sd ddof 1; identical to the `_std` columns of `g4_summary.csv`). SAFE's 'seed' = one random 7 seen / 3 unseen task split + train/val split of the seen tasks + model seed. Published: [web: SAFE arXiv 2506.09937 Table 1, π0-FAST columns, read 2026-11-19] — SAFE's Table 1 reports seed means only (no sd in the table).

| row | SAFE metric seen | SAFE metric unseen | published [web] seen / unseen | same-task seen | same-task unseen | first call pooled (seen) | first call same-task (seen) |
|---|---|---|---|---|---|---|---|
| Lookup table of train-split failure rates | 84.6 ± 4.8 (90.1 / 83.0 / 80.8) | – | – | 50.0 ± 0.0 (50.0 / 50.0 / 50.0) | – | 84.6 ± 4.8 (90.1 / 83.0 / 80.8) | 50.0 ± 0.0 (50.0 / 50.0 / 50.0) |
| STAC-Single (training-free) | 83.7 ± 9.0 (92.9 / 83.3 / 75.0) | 77.5 ± 13.6 (63.3 / 78.8 / 90.4) | 85.46 / 81.16 | 81.6 ± 0.6 (81.9 / 80.9 / 82.0) | 74.5 ± 4.9 (68.8 / 77.0 / 77.6) | 50.0 ± 0.0 (50.0 / 50.0 / 50.0) | 50.0 ± 0.0 (50.0 / 50.0 / 50.0) |
| Mahalanobis distance on hidden states | 93.6 ± 2.8 (96.2 / 94.0 / 90.6) | 83.9 ± 8.8 (76.0 / 82.3 / 93.3) | 93.56 / 83.79 | 84.9 ± 5.2 (86.3 / 89.3 / 79.2) | 66.6 ± 13.4 (64.3 / 54.5 / 81.0) | 84.4 ± 6.8 (92.0 / 82.2 / 79.0) | 59.2 ± 3.6 (63.3 / 56.3 / 58.1) |
| Lookup table + STAC-Single (composed) | 91.3 ± 3.5 (95.1 / 90.3 / 88.3) | 77.5 ± 13.6 (63.3 / 78.8 / 90.4) | – | 81.6 ± 0.6 (81.9 / 80.9 / 82.0) | 74.5 ± 4.9 (68.8 / 77.0 / 77.6) | – | – |
| SAFE-LSTM (SAFE's script, centre of its sweep) | 92.7 ± 1.5 (94.4 / 92.2 / 91.4) | 83.7 ± 8.1 (76.6 / 81.9 / 92.5) | 92.98 / 84.48 | 82.6 ± 2.7 (80.0 / 85.4 / 82.6) | 60.4 ± 19.5 (64.3 / 39.2 / 77.6) | 78.8 ± 1.7 (77.1 / 80.5 / 78.7) | 51.9 ± 8.9 (41.9 / 59.1 / 54.7) |
| SAFE-MLP (sweep of 72 configurations, SAFE's selection rule) | 90.1 ± 3.4 (94.1 / 88.5 / 87.9) | 80.2 ± 7.1 (75.8 / 76.4 / 88.4) | 90.06 / 80.44 | 72.2 ± 5.0 (67.4 / 77.4 / 71.9) | 55.5 ± 10.7 (66.8 / 45.5 / 54.3) | 80.0 ± 4.8 (84.8 / 79.9 / 75.1) | 43.3 ± 5.6 (37.4 / 48.6 / 43.8) |

STAC-Single: ours 83.7 / 77.5 vs published 85.46 / 81.16 (Δ -1.8 / -3.7); the split-to-split sd of our value is 9.0 / 13.6, but the splits are SAFE's own (seeds 0–2, verified against its split code, `results/safe_own/inventory.md` G1) and STAC-Single is deterministic, so split variation does not explain the gap. Our STAC-Single uses SAFE's own function `compute_stac_metrics_single` on the stored actions (exec_horizon = replan_steps = 5; `scripts/safeown_g4_analyze.py` lines 9, 32–36) and SAFE's `falert_early_roc_auc` metric, the same pipeline under which Mahalanobis / SAFE-MLP / SAFE-LSTM reproduce within 0.3 / 0.2 / 0.8 points; the remaining −1.8 / −3.7 gap is not explained by the files here.
Other SAFE Table 1 rows on π0-FAST (token uncertainty, other embedding distances, sample consistency, STAC with resampling) were not run.

**Reproduction check:** draft Table C2, SAFE-MLP seen 90.1 → 90.14 (g4_mlp_selected per-seed mean); draft Table C SAFE-MLP π0.5-S seen 81.7 (ensemble, cohort) → 81.69; draft Sec. 4 'released checkpoints 79.2' (π0 seen) → 79.24. All reproduced.


## T5. Policy level in every audited data set

Ours from the released rollouts (sources in `T5_success_rates.csv`); published: only SAFE states policy success rates (App. B.5, [web: SAFE arXiv 2506.09937]); ActProbe states none (local copy of its arXiv text searched). A published value for a policy family on the same suite is not necessarily the same checkpoint or the same rollouts.

| data set | suite | tasks | episodes | successes / failures | success rate % | per-task range % | published success rate % |
|---|---|---|---|---|---|---|---|
| ActProbe release: pi0_libero | LIBERO-10 | 10 | 500 | 366 / 134 | 73.2 | 6–100 | 85.2 (π0, LIBERO-10) [web: SAFE App. B.5; whether these are the rollouts ActProbe released is not known] |
| ActProbe release: openvla_libero | LIBERO-10 | 10 | 500 | 288 / 212 | 57.6 | 26–80 | 53.7 (OpenVLA, LIBERO-10) [web: SAFE App. B.5] |
| ActProbe release: groot_robocasa | RoboCasa single-stage (22 tasks) | 22 | 4390 | 2798 / 1592 | 63.7 | 16–95 | none given in ActProbe or SAFE |
| ActProbe release: pi05_robocasa | RoboCasa single-stage (24 tasks) | 24 | 1197 | 983 / 214 | 82.1 | 48–100 | none given in ActProbe or SAFE |
| ActProbe release: pi05_robocasa_multistage | RoboCasa multi-stage (5 tasks) | 5 | 250 | 122 / 128 | 48.8 | 18–72 | none given in ActProbe or SAFE |
| SAFE release: pi0-FAST LIBERO-10 | LIBERO-10 | 10 | 500 | 298 / 202 | 59.6 | 0–98 | 60.2 (π0-FAST, LIBERO-10) [web: SAFE App. B.5] |

OpenVLA: released raw set before the paper's 50-per-task subsample: 1998 episodes, 848 failures, success 57.6 %; the released feature extractor expects rollouts 'produced by the SAFE / vla-safe OpenVLA stack' (extract_features.py line 16), i.e. possibly SAFE's OpenVLA rollouts — not verified.

Reading: the π0 rollouts released by ActProbe succeed in 73.2 % of LIBERO-10 episodes, against 85.2 % that SAFE reports for π0 on LIBERO-10 (whether the same checkpoint and rollouts is not documented); OpenVLA 57.6 % (released subsample) vs 53.7 % in SAFE; π0-FAST in SAFE's release 59.6 % vs 60.2 % published. GR00T and π0.5 on RoboCasa: no published rate in either paper.

**Reproduction check:** draft Table D 'Counts' / opvalue summary: π0 134 failures of 500 (26.8 %) → 134 / 500; draft Sec. 6.1 'per-task failure rates 2–100 %' (SAFE data) → 2–100 %. Reproduced.


## T6. Leave-one-task-out robustness (seen tasks)

Recomputed from per-episode scores (`results/audit_CV/runs/<setting>/seen_*/full/seed*/scores.npz`, `results/audit_CV/baselines/<setting>/seen_*/{task_prior,stac_cumsum}/scores.npz`; windows and pairing as `scripts/cv_metrics.py`; all-task values asserted equal to `metrics_summary.csv`). A removed task is dropped from evaluation only (models and train-split rates unchanged). *Oracle prior*: in-sample failure rate of the task over the whole release as score, all pairs of the setting (as `scratch/review_r5/prior_loo.py`); *lookup prior*: `task_prior` (train-split rate, cross-validated). Hardest task = highest failure rate. Files: `T6_loo.csv` (every removal), `T6_summary.csv`.

### T6.1 Task prior

| setting | tasks | hardest task (failures; share of all failures) | oracle prior: all / LOO min–max / without hardest | lookup prior: all / LOO min–max / without hardest |
|---|---|---|---|---|
| π0 | 10 | task_8 (47/50; 35 %) | 83.5 / 75.5–85.6 / 75.5 | 83.4 / 75.3–85.6 (min without task_8) / 75.3 |
| OpenVLA | 10 | task_8 (37/50; 17 %) | 69.5 / 66.5–70.5 / 66.5 | 69.4 / 66.4–70.4 (min without task_8) / 66.4 |
| GR00T | 22 | PnPMicrowaveToCounter (167/200; 10 %) | 80.2 / 78.9–80.9 / 78.9 | 80.2 / 78.9–80.9 (min without PnPMicrowaveToCounter) / 78.9 |
| π0.5-S | 24 | CoffeeSetupMug (26/50; 12 %) | 75.5 / 74.1–76.2 / 74.1 | 75.0 / 73.5–75.8 (min without CoffeeSetupMug) / 73.5 |
| π0.5-L | 5 | MicrowaveThawing (41/50; 32 %) | 73.4 / 67.5–75.0 / 67.5 | 73.2 / 67.3–74.8 (min without MicrowaveThawing) / 67.3 |
| SAFE π0-FAST (whole release, 50 per task; `results/safe_own/g3_pi0fast.json`) | 10 | task 8 (50/50; 25 %) | 86.7 / 82.3–88.3 / 82.3 | (SAFE splits: see T4c, lookup 84.6 ± 4.8 over splits) |

### T6.2 Main contrasts with the hardest task removed (ensemble; seed mean ± sd in parentheses)

| setting | ActProbe − lookup, PAPER: all → without hardest [LOO range] | ActProbe − STAC, PAPER: all → without hardest [LOO range] | ActProbe − STAC, same-task: all → without hardest [LOO range] |
|---|---|---|---|
| π0 | +0.3 (-0.2 ± 0.6) → **+0.2** (-0.1 ± 1.3) [-0.6, +0.7] | +17.8 (+17.3 ± 0.6) → **+7.0** (+6.6 ± 1.3) [+7.0, +21.1] | -8.7 (-7.1 ± 2.4) → **-9.2** (-7.6 ± 2.2) [-11.1, -6.6] |
| OpenVLA | +7.2 (+5.8 ± 1.9) → **+8.8** (+7.4 ± 1.9) [+5.3, +8.8] | +26.4 (+25.0 ± 1.9) → **+22.9** (+21.5 ± 1.9) [+22.9, +30.8] | +14.6 (+12.7 ± 1.5) → **+16.4** (+14.3 ± 2.1) [+11.1, +19.1] |
| GR00T | +3.4 (+3.2 ± 0.2) → **+3.8** (+3.5 ± 0.2) [+3.1, +3.8] | +10.6 (+10.3 ± 0.2) → **+11.4** (+11.1 ± 0.2) [+9.0, +11.4] | +0.9 (+0.5 ± 0.5) → **+0.9** (+0.5 ± 0.6) [+0.0, +1.4] |
| π0.5-S | +2.5 (+1.6 ± 0.3) → **+2.9** (+2.0 ± 0.4) [+1.7, +3.1] | +8.9 (+8.0 ± 0.3) → **+7.9** (+7.0 ± 0.4) [+6.5, +9.9] | -4.9 (-5.5 ± 2.0) → **-5.6** (-6.1 ± 2.3) [-5.9, -4.0] |
| π0.5-L | +4.5 (+3.6 ± 0.1) → **+6.6** (+5.5 ± 0.4) [+3.6, +6.6] | +0.5 (-0.4 ± 0.1) → **+2.8** (+1.7 ± 0.4) [-1.4, +2.8] | -0.8 (-4.0 ± 2.9) → **+3.0** (+0.2 ± 3.0) [-2.6, +3.0] |

**Reproduction check:** draft Sec. 5.1 (Table A) task prior π0 83.4 → lookup all-task 83.42; draft '+0.3' (π0, full − prior, ensemble) → +0.27. Reproduced. Reviewer's oracle numbers (`scratch/review_r5/prior_loo.py`) use the same in-sample definition as column 'oracle prior'.


## T7. Unseen-task false-alarm rates at nominal α = 0.15

Both draft rows are found, and recomputed here from per-episode test and validation scores with the repo's `fcp_tau` (`T7_unseen_far.csv`, columns `check_A` / `check_B` = recomputation equals the file value: A 15/15, B 15/15).

**Definitions** (all: unseen protocol = task-grouped folds, test tasks never in train/val; threshold τ = `fcp_tau(scores of the fold's validation successes, α)` = the ⌈(n+1)(1−α)⌉/n quantile; validation successes are from the *other* tasks; probes: per seed, then mean ± sd over 3 seeds):
- **A — draft Sec. 5.3** (`results/audit_CV/alarms_agg.csv` col `fpr015_mean/sd`, `scripts/cv_alarms.py`): score = max over the first ceil(0.25·T_g) calls (cohort T_g); τ calibrated on the validation successes' window maxima; false alarm = test success whose window max ≥ τ; rate per fold, **averaged over folds**.
- **B — draft Table D2** (`results/opvalue/unseen_frontier.csv` rule `<det>_global`, α = 0.15, col `test_succ_lost`; `scripts/opv_extra.py --part unseen`): score = running max over the **whole episode**; τ calibrated on the validation successes' whole-episode maxima; false alarm = test success stopped at any call (abort time ≤ its length); **pooled** over folds (ratio of sums).
- **R — released evaluation code** (`benchmarks/*/code/eval/eval_alpha_sweep.py::alpha_sweep_for_run`, used for the paper's F1 / T-det curves): window = first round((task_min−1)·0.25)+1 calls, task_min = shortest TEST episode of the task (`splits.compute_task_min(test_r)`; validation episodes of other tasks fall back to their own length); τ on validation-success window maxima; false alarm = test-success window max ≥ τ. **R-deployed**: the same τ applied to the running max over the whole test episode (how the monitor is described as deployed; the repo's T-det uses this crossing).

**Which one is the paper's procedure.** The paper's text (Sec. 3.2 and App. A, local copy lines 205 and 1110–1116) calibrates τ on "the maximum probe scores of held-out successful rollouts" and alarms when the running maximum exceeds τ — i.e. whole-episode maxima on both sides = definition **B** (Table D2). The repo's evaluation code for the alarm curves instead calibrates and evaluates on early-window maxima (definition **R**, close to A but with a task-min window); a monitor deployed with R's threshold behaves as **R-deployed**. Definition A is ours (cohort window, fold mean); it is the window version, not the paper's stated procedure.

| setting | detector | A: Sec. 5.3 (file) | A recomputed: fold mean / pooled | B: Table D2 (file) | B recomputed: pooled / fold mean | R (repo code): fold mean / pooled | R-deployed: fold mean / pooled |
|---|---|---|---|---|---|---|---|
| π0 | full | 25.3 ± 3.9 | 25.3 ± 3.9 / 24.7 ± 4.3 | 14.7 ± 1.9 | 14.7 ± 1.9 / 15.7 ± 1.8 | 17.5 ± 5.0 / 17.9 ± 4.9 | 51.5 ± 19.1 / 52.3 ± 20.8 |
| π0 | feat_only | 17.7 ± 1.9 | 17.7 ± 1.9 / 16.9 ± 2.2 | 17.8 ± 1.4 | 17.8 ± 1.4 / 18.3 ± 1.4 | 9.6 ± 3.7 / 8.1 ± 3.5 | 61.6 ± 10.7 / 59.4 ± 10.0 |
| π0 | stac_cumsum | 16.9 | 16.9 / 14.8 | 13.7 | 13.7 / 14.4 | 12.1 / 9.3 | 90.0 / 87.7 |
| OpenVLA | full | 15.4 ± 8.3 | 15.4 ± 8.3 / 14.9 ± 8.6 | 18.9 ± 4.6 | 18.9 ± 4.6 / 20.8 ± 5.1 | 11.8 ± 4.1 / 11.8 ± 5.2 | 47.3 ± 4.8 / 44.8 ± 4.2 |
| OpenVLA | feat_only | 13.9 ± 2.9 | 13.9 ± 2.9 / 12.0 ± 2.5 | 15.2 ± 1.7 | 15.2 ± 1.7 / 16.7 ± 1.8 | 3.0 ± 0.4 / 2.7 ± 0.2 | 63.7 ± 6.3 / 59.1 ± 6.7 |
| OpenVLA | stac_cumsum | 16.1 | 16.1 / 14.2 | 16.7 | 16.7 / 17.9 | 4.6 / 4.5 | 93.2 / 91.0 |
| GR00T | full | 31.9 ± 9.1 | 31.9 ± 9.1 / 33.2 ± 9.5 | 28.0 ± 6.2 | 28.0 ± 6.2 / 27.7 ± 5.4 | 30.0 ± 7.2 / 32.9 ± 7.9 | 56.1 ± 7.4 / 58.5 ± 7.3 |
| GR00T | feat_only | 18.6 ± 1.1 | 18.6 ± 1.1 / 17.3 ± 0.8 | 18.4 ± 0.6 | 18.4 ± 0.6 / 18.6 ± 1.0 | 12.1 ± 1.2 / 11.4 ± 1.1 | 54.0 ± 5.2 / 53.2 ± 5.0 |
| GR00T | stac_cumsum | 18.5 | 18.5 / 16.0 | 14.6 | 14.6 / 14.8 | 8.2 / 7.4 | 83.2 / 83.0 |
| π0.5-S | full | 19.1 ± 2.1 | 19.1 ± 2.1 / 19.4 ± 2.0 | 21.0 ± 1.9 | 21.0 ± 1.9 / 20.6 ± 1.8 | 14.8 ± 1.3 / 15.1 ± 1.0 | 34.8 ± 4.0 / 34.8 ± 4.0 |
| π0.5-S | feat_only | 14.2 ± 0.7 | 14.2 ± 0.7 / 14.3 ± 0.9 | 17.8 ± 1.1 | 17.8 ± 1.1 / 17.6 ± 1.0 | 13.1 ± 0.1 / 12.4 ± 0.2 | 47.0 ± 2.9 / 46.7 ± 3.4 |
| π0.5-S | stac_cumsum | 14.3 | 14.3 / 14.5 | 13.3 | 13.3 / 13.1 | 5.5 / 5.6 | 72.6 / 72.8 |
| π0.5-L | full | 5.8 ± 5.7 | 5.8 ± 5.7 / 7.4 ± 8.5 | 13.9 ± 7.0 | 13.9 ± 7.0 / 12.7 ± 6.0 | 10.1 ± 9.5 / 14.5 ± 13.6 | 53.0 ± 4.7 / 56.3 ± 0.9 |
| π0.5-L | feat_only | 6.2 ± 1.5 | 6.2 ± 1.5 / 7.1 ± 1.7 | 9.6 ± 1.7 | 9.6 ± 1.7 / 8.9 ± 2.2 | 2.8 ± 1.8 / 3.8 ± 2.5 | 56.1 ± 20.7 / 60.7 ± 27.0 |
| π0.5-L | stac_cumsum | 9.9 | 9.9 / 10.7 | 13.9 | 13.9 / 13.2 | 2.5 / 3.3 | 89.3 / 85.2 |

**Reproduction check:** draft Sec. 5.3 full probe 25.3 / 15.4 / 31.9 / 19.1 / 5.8 → file A 25.3 / 15.4 / 31.9 / 19.1 / 5.8; draft Table D2 14.7 / 18.9 / 28.0 / 21.0 / 13.9 → file B 14.7 / 18.9 / 28.0 / 21.0 / 13.9. Both reproduced.
Why they differ: different score (window max vs whole-episode max), different aggregation (fold mean vs pooled; unseen folds hold 1–6 tasks, so fold means weight small folds up) — the two rows are not the same quantity and the draft's parenthesis in Sec. 8.1 (lines 1086–1087 of the 08:27 draft) names both differences correctly.


## T8. "One conformal threshold stops 40–100 % of the successes of the hardest tasks" — with counts

Seen tasks, α = 0.15, global threshold per fold calibrated on all validation successes, 25 % cohort window (Table B3 definition). Hardest third = ⌊n/3⌋ hardest positions by failure rate (ties share positions; weight w). Successes = per seed (each episode is tested once per seed) = the task's successes in the release; stopped = mean over the 3 seeds (min–max). Source `results/audit_CV/alarms_task.csv`; the shares reproduce `results/accounting/alarms_thirds.md` exactly (asserted). Per-task detail: `T8_hard_tasks.csv`.

| setting | tasks / hardest-third size | hardest-third tasks (failure rate; successes; ActProbe stops) | successes in hard third | ActProbe stops: count (seed min–max) | share % (seed min–max) | STAC-Single share % | action-only share % |
|---|---|---|---|---|---|---|---|
| π0 | 10 / 3 | task_6: 36 %, 32 succ, 7.7 stopped (24 %); task_2: 42 %, 29 succ, 20.3 stopped (70 %); task_8: 94 %, 3 succ, 3.0 stopped (100 %) | 64.0 | 31.0 (28.0–36.0) | 48.4 (43.8–56.2) | 12.5 | 8.3 |
| OpenVLA | 10 / 3 | task_4: 58 %, 21 succ, 8.7 stopped (41 %); task_6: 58 %, 21 succ, 4.3 stopped (21 %); task_8: 74 %, 13 succ, 12.0 stopped (92 %) | 55.0 | 25.0 (21.0–30.0) | 45.5 (38.2–54.5) | 7.3 | 13.3 |
| GR00T | 22 / 7 | PnPCabToCounter: 51 %, 98 succ, 33.0 stopped (34 %); PnPCounterToSink: 54 %, 93 succ, 26.3 stopped (28 %); OpenDoubleDoor: 56 %, 89 succ, 48.3 stopped (54 %); TurnOffStove: 66 %, 67 succ, 53.7 stopped (80 %); CoffeeSetupMug: 68 %, 63 succ, 63.0 stopped (100 %); PnPCounterToMicrowave: 82 %, 36 succ, 36.0 stopped (100 %); PnPMicrowaveToCounter: 84 %, 33 succ, 33.0 stopped (100 %) | 479.0 | 293.3 (287.0–297.0) | 61.2 (59.9–62.0) | 18.8 | 29.9 |
| π0.5-S | 24 / 8 | CloseDoubleDoor: 24 %, 38 succ, 5.3 stopped (14 %); PnPCounterToMicrowave: 24 %, 38 succ, 9.7 stopped (25 %); PnPSinkToCounter: 26 %, 37 succ, 11.3 stopped (31 %); TurnOnStove: 26 %, 37 succ, 19.3 stopped (52 %); TurnOffMicrowave: 28 %, 36 succ, 2.0 stopped (6 %); TurnOffStove: 42 %, 29 succ, 19.7 stopped (68 %); PnPMicrowaveToCounter: 44 %, 28 succ, 16.7 stopped (60 %); CoffeeSetupMug: 52 %, 24 succ, 22.0 stopped (92 %) | 267.0 | 106.0 (104.0–107.0) | 39.7 (39.0–40.1) | 14.6 | 26.2 |
| π0.5-L | 5 / 1 | MicrowaveThawing: 82 %, 9 succ, 9.0 stopped (100 %) | 9.0 | 9.0 (9.0–9.0) | 100.0 (100.0–100.0) | 0.0 | 59.3 |

**Single hardest task** (highest failure rate), ActProbe stops: π0 task_8 3.0/3 (100 %); OpenVLA task_8 12.0/13 (92 %); GR00T PnPMicrowaveToCounter 33.0/33 (100 %); π0.5-S CoffeeSetupMug 22.0/24 (92 %); π0.5-L MicrowaveThawing 9.0/9 (100 %).

**Range with counts:** the claim's range is 39.7 % (π0.5-S: 106.0 of 267 successes in 8 tasks) to 100.0 % (π0.5-L: 9.0 of 9 successes, 1 task). The upper end rests on a single task with 9 successes; without π0.5-L the range is 39.7–61.2 %. Successes in the hardest third per setting: π0 64, OpenVLA 55, GR00T 479, π0.5-S 267, π0.5-L 9.

**Reproduction check:** draft Table B3 hard third ActProbe 48.4 / 45.5 / 61.2 / 39.7 / 100 → 48.4 / 45.5 / 61.2 / 39.7 / 100.0. Reproduced.


## Not computed / limits

- T1/T2: bootstrap intervals exist only for the ensemble and seed 0 (not for seeds 1, 2 or the seed mean); the official-window intervals were newly computed with the identical resamples (`boot_official_q25.csv`).
- T3: no intervals for matched-loss differences (needs per-episode abort times of every selected point and a bootstrap that re-interpolates the frontier on each resample; not in any file). The (7) − (5) pair has no interval of any kind in `results/opvalue/bootstrap.csv`. The matched-loss values depend on the stated interpolation rule (first crossing in budget order); the hull/step envelopes are given as optimistic bounds.
- T2: `results/opvalue_own/types_bootstrap.csv` has only the twin-group interval (no task-cluster) for line 1138 (now 1200).
- T4b: SAFE rows for π0, OpenVLA, GR00T cannot be reproduced (no released hidden states). T4c: SAFE's other Table 1 rows were not run; the STAC-Single gap on SAFE's data (−1.8 / −3.7) is unexplained.
- T5: ActProbe gives no policy success rates; SAFE's are for its own rollouts — identity with ActProbe's released rollouts is not established.
- T6: tasks are removed from evaluation only (no retraining without the task).

## Files

Scripts: `scripts/review_tables_common.py`, `review_tables_boot_official.py`, `review_tables_t1.py` … `review_tables_t8.py`, `review_tables_summary.py`. Outputs in `results/review_tables/`:

- `T1_cells.csv`
- `T1_means.csv`
- `T2_clusters.csv`
- `T2_intervals.csv`
- `T3_decision10.csv`
- `T3_matched.csv`
- `T3_matched_diffs.csv`
- `T4a_original_partitions.csv`
- `T4b_actprobe_pi05.csv`
- `T4c_safe_own.csv`
- `T5_success_rates.csv`
- `T6_loo.csv`
- `T6_summary.csv`
- `T7_unseen_far.csv`
- `T8_hard_tasks.csv`
- `T8_hard_third.csv`
- `boot_official_q25.csv`
