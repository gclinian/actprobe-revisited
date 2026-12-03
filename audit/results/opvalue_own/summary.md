# Experiment H3: operational value on our own SmolVLA + LIBERO rollouts (seen protocol) + replicate start gate

Root `results/own/audit` (4,000 episodes, 722 failures; folds `seen_*`, 5 folds, twins share fold and part); script `scripts/opv_own.py`, which imports `scripts/opv_analysis2.py` (v2) unchanged: same rules, grids, leave-one-out val evaluation, selection and metrics (definitions in the docstrings of opv_analysis2.py / opv_analysis.py and in `results/opvalue/summary.md`). Timer fallback **off** (task with < 5 train+val successes: no timer). Test numbers in %, sums over the 5 test folds (every episode is a test episode once); parameters chosen on val (LOO for calibration successes) at budget B. `stac_cumsum` = STAC-Single (own `stac_single`, cumsum of TCE); `_tasknorm` = v2 task normalisation. Detectors loaded: acm, hs0_logreg, init_knn, instr_gap, samp_var, samp_var_cum, stac_energy, stac_multi, stac_cumsum, step_index, task_prior, tce, full, feat_only, lang_only, safe_mlp, safe_lstm, stac_cumsum_tasknorm, stac_energy_tasknorm; fitted on the train split, hence fold-dependent (loaded per fold, no task normalisation): hs0_logreg, init_knn, task_prior. `never*`: no parameter meets the budget on val; `off°`: val-selected point is 'all components off'. AUC20 = mean over loss levels 0-20 % of the best TEST failure time saved at test loss <= x over the family's whole grid (test-selected envelope: OPTIMISTIC, comparison of families only).

Trained probes included (complete = 5 folds x 3 seeds with result.json of the current fold md5): all40: full, feat_only, lang_only, safe_mlp, safe_lstm; libero_10: full (all40-trained), feat_only (all40-trained), lang_only (all40-trained), safe_mlp (all40-trained), safe_lstm (all40-trained); libero_spatial: full (all40-trained), feat_only (all40-trained), lang_only (all40-trained), safe_mlp (all40-trained), safe_lstm (all40-trained); libero_goal: full (all40-trained), feat_only (all40-trained), lang_only (all40-trained), safe_mlp (all40-trained), safe_lstm (all40-trained); libero_object: full (all40-trained), feat_only (all40-trained), lang_only (all40-trained), safe_mlp (all40-trained), safe_lstm (all40-trained). Probes are rules on their seed-wise scores: every probe row is the mean ± sd over the 3 training seeds of the per-seed val-selected test points (AUC20: envelope of the seed-mean test points per parameter tuple). Suites have no probe runs of their own: they use the all40-trained probe of the same fold (all40 fold k restricted to a suite = the suite's fold k, train / val / test parts identical, asserted), i.e. the all40 model's test and val score files restricted to the suite's episodes; thresholds are then calibrated exactly like every other detector of the suite setting (on the suite's val successes), NOT on the pooled all40 val successes. Best probe (by validation) = highest seed-mean val (LOO) failure time saved of the probe alone at the 10 % budget: all40: full (full 70.6, safe_lstm 69.5, feat_only 67.0, safe_mlp 62.3, lang_only 46.2); libero_10: full (full 56.7, feat_only 56.3, safe_lstm 55.4, safe_mlp 39.4, lang_only 33.0); libero_spatial: full (full 74.0, safe_lstm 73.2, feat_only 65.7, safe_mlp 63.0, lang_only 61.1); libero_goal: full (full 68.8, feat_only 67.9, safe_lstm 65.2, safe_mlp 61.7, lang_only 50.5); libero_object: full (full 68.5, feat_only 68.0, safe_mlp 59.4, safe_lstm 56.8, lang_only 40.7).

Replicate start gate (`rep_gate`, new): refuse to start an episode whose twin (same task and LIBERO initial state, other noise seed; same part of the fold) failed; refused episode = a 0 (whole length saved, a refused success is lost). Combinations `rep+...`: the v2 family on the episodes that start; the gate's loss counts against the budget (the grids contain the gate alone). Detector tau in `rep+` rules calibrated on the val successes that start (`--rep-cal started`); timer unchanged. CAVEAT: both twins are gated with the other's outcome, i.e. one earlier attempt is granted to every episode and its cost is not charged: an upper reference for 'one earlier attempt from the same initial state', not a deployable rule as is.

Bootstrap (2,000 paired resamples, selected parameters fixed): `group` = twin groups (initial states) resampled within outcome pattern SS / FS / FF (replaces v2's episode-level resampling); `task` = task-cluster (v2).

## Counts

| setting | episodes | failures | tasks | mean len success | mean len failure | failure share of robot time | gate cuts | exact-twin episodes |
|---|---|---|---|---|---|---|---|---|
| all40 | 4000 | 722 (18.1 %) | 40 | 15.1 | 36.1 | 34.4 % | 52 | 1500 |
| libero_10 | 1000 | 312 (31.2 %) | 10 | 26.0 | 50.0 | 46.6 % | 28 | 500 |
| libero_spatial | 1000 | 214 (21.4 %) | 10 | 11.0 | 22.0 | 35.3 % | 17 | 0 |
| libero_goal | 1000 | 126 (12.6 %) | 10 | 11.5 | 30.0 | 27.3 % | 18 | 0 |
| libero_object | 1000 | 70 (7.0 %) | 10 | 14.1 | 28.0 | 13.0 % | 18 | 1000 |

## Main rows, 10% budget: test failure time saved % (realised test successes lost %)

| row | rule | all40 | libero_10 | libero_spatial | libero_goal | libero_object |
|---|---|---|---|---|---|---|
| (1) task gate | `task_gate` | 58.1 (9.4) | 25.0 (9.0) | 62.1 (8.5) | 27.8 (7.4) | 14.3 (7.5) |
| (2) timer | `timer` | 35.1 (10.3) | 20.1 (5.5) | 22.2 (9.8) | 52.3 (8.5) | 42.2 (10.9) |
| (3) gate + timer | `gate+timer` | 63.1 (9.9) | 30.5 (8.7) | 72.4 (10.7) | 52.8 (9.6) | 42.2 (10.9) |
| (4) (3) + STAC-Single task-norm | `gate+stac_cumsum_tasknorm_global OR timer` | 72.5 (9.3) | 46.6 (7.8) | 78.2 (12.1) | 65.2 (8.7) | 66.8 (11.5) |
| (5) STAC-Single global tau alone | `stac_cumsum_global` | 61.6 (10.1) | 50.1 (8.1) | 62.7 (11.6) | 67.1 (8.7) | 65.5 (10.5) |
| (6) gate + STAC-Single OR timer | `gate+stac_cumsum_global OR timer` | 73.0 (9.1) | 50.1 (8.1) | 77.9 (10.8) | 67.5 (7.4) | 65.5 (10.5) |
| (4e) (3) + stac_energy task-norm | `gate+stac_energy_tasknorm_global OR timer` | 71.6 (9.1) | 45.6 (8.1) | 77.2 (11.3) | 62.4 (8.9) | 65.4 (12.4) |
| (5e) stac_energy global tau alone | `stac_energy_global` | 57.9 (10.0) | 47.6 (7.8) | 61.0 (10.2) | 65.1 (8.2) | 63.8 (11.7) |
| (6e) gate + stac_energy OR timer | `gate+stac_energy_global OR timer` | 70.9 (9.0) | 47.6 (7.8) | 77.0 (11.2) | 65.1 (8.2) | 63.8 (11.7) |
| (5v) samp_var_cum global tau alone | `samp_var_cum_global` | 48.0 (10.2) | 44.5 (8.9) | 49.1 (10.2) | 50.3 (9.4) | 51.1 (11.0) |
| (6v) gate + samp_var_cum OR timer | `gate+samp_var_cum_global OR timer` | 67.5 (8.8) | 45.5 (8.7) | 72.8 (9.9) | 52.8 (9.6) | 51.1 (11.0) |
| (R0) replicate start gate alone | `rep_gate` | 65.6 (7.7) | never* | 67.3 (8.9) | 54.0 (6.6) | 65.7 (2.6) |
| (R3) replicate gate, then gate + timer | `rep+gate+timer` | 72.9 (9.7) | never* | 69.6 (8.9) | 68.9 (10.5) | 80.4 (12.0) |
| (R6) replicate gate, then gate + STAC-Single OR timer | `rep+gate+stac_cumsum_global OR timer` | 78.0 (9.0) | never* | 69.6 (8.9) | 71.2 (7.7) | 85.9 (11.8) |
| (R6e) replicate gate, then gate + stac_energy OR timer | `rep+gate+stac_energy_global OR timer` | 77.4 (9.3) | never* | 69.6 (8.9) | 68.9 (10.5) | 85.8 (11.6) |
| (P) full global tau alone | `full_global` | 69.6 ± 0.3 (9.4 ± 0.5) | 55.7 ± 0.7 (9.9 ± 0.2) | 73.4 ± 2.4 (10.0 ± 1.3) | 69.8 ± 0.6 (10.3 ± 0.7) | 69.3 ± 0.6 (9.9 ± 0.3) |
| (P) gate + full OR timer | `gate+full_global OR timer` | 75.6 ± 0.1 (9.1 ± 0.1) | 55.7 ± 0.7 (9.9 ± 0.2) | 78.2 ± 0.5 (10.8 ± 0.6) | 69.8 ± 0.6 (10.3 ± 0.7) | 69.3 ± 0.6 (9.9 ± 0.3) |
| (RP) replicate gate, then gate + full OR timer | `rep+gate+full_global OR timer` | 79.8 ± 0.3 (9.3 ± 0.1) | never* | 69.6 ± 0.0 (8.9 ± 0.0) | 79.8 ± 0.7 (9.0 ± 0.2) | 86.8 ± 0.1 (10.3 ± 0.3) |
| (P) feat_only global tau alone | `feat_only_global` | 66.3 ± 1.0 (9.8 ± 0.2) | 55.1 ± 0.5 (9.2 ± 0.2) | 64.5 ± 0.5 (8.9 ± 0.1) | 70.0 ± 0.6 (8.3 ± 0.1) | 68.7 ± 0.5 (11.3 ± 0.4) |
| (P) gate + feat_only OR timer | `gate+feat_only_global OR timer` | 75.2 ± 0.3 (9.1 ± 0.2) | 55.1 ± 0.5 (9.2 ± 0.2) | 78.6 ± 0.5 (10.0 ± 0.5) | 70.0 ± 0.6 (8.3 ± 0.1) | 68.7 ± 0.5 (11.3 ± 0.4) |
| (RP) replicate gate, then gate + feat_only OR timer | `rep+gate+feat_only_global OR timer` | 78.3 ± 0.6 (9.2 ± 0.1) | never* | 69.6 ± 0.0 (8.9 ± 0.0) | 71.7 ± 5.0 (9.1 ± 1.4) | 86.2 ± 0.9 (10.1 ± 1.5) |
| (P) lang_only global tau alone | `lang_only_global` | 45.9 ± 5.4 (8.0 ± 3.0) | 33.0 ± 0.3 (8.0 ± 0.2) | 61.9 ± 0.9 (6.0 ± 0.3) | 48.7 ± 7.1 (7.3 ± 3.3) | 40.9 ± 2.8 (8.1 ± 3.4) |
| (P) gate + lang_only OR timer | `gate+lang_only_global OR timer` | 65.1 ± 1.0 (9.0 ± 0.4) | 34.0 ± 0.6 (8.2 ± 0.2) | 72.4 ± 0.0 (10.7 ± 0.0) | 53.2 ± 0.7 (9.5 ± 0.3) | 43.0 ± 0.1 (10.1 ± 0.2) |
| (RP) replicate gate, then gate + lang_only OR timer | `rep+gate+lang_only_global OR timer` | 74.4 ± 0.1 (9.1 ± 0.1) | never* | 69.6 ± 0.0 (8.9 ± 0.0) | 71.3 ± 2.1 (9.3 ± 1.1) | 80.4 ± 0.0 (12.0 ± 0.0) |
| (P) safe_mlp global tau alone | `safe_mlp_global` | 62.4 ± 1.2 (9.5 ± 0.1) | 40.0 ± 2.5 (10.0 ± 0.1) | 63.2 ± 0.6 (9.6 ± 0.3) | 59.8 ± 1.2 (7.9 ± 0.4) | 60.4 ± 2.5 (10.8 ± 1.3) |
| (P) gate + safe_mlp OR timer | `gate+safe_mlp_global OR timer` | 68.1 ± 1.4 (8.8 ± 0.4) | 40.0 ± 2.5 (10.0 ± 0.1) | 73.3 ± 1.2 (11.2 ± 0.5) | 59.8 ± 1.2 (7.9 ± 0.4) | 60.4 ± 2.5 (10.8 ± 1.3) |
| (RP) replicate gate, then gate + safe_mlp OR timer | `rep+gate+safe_mlp_global OR timer` | 74.8 ± 0.2 (9.4 ± 0.0) | never* | 69.6 ± 0.0 (8.9 ± 0.0) | 68.5 ± 0.9 (7.9 ± 0.2) | 82.1 ± 1.3 (9.3 ± 0.4) |
| (P) safe_lstm global tau alone | `safe_lstm_global` | 70.3 ± 2.5 (9.2 ± 0.1) | 54.8 ± 1.9 (9.4 ± 0.5) | 73.0 ± 0.5 (11.0 ± 0.7) | 61.4 ± 2.9 (10.1 ± 0.4) | 57.1 ± 1.0 (8.7 ± 0.4) |
| (P) gate + safe_lstm OR timer | `gate+safe_lstm_global OR timer` | 74.0 ± 0.3 (9.7 ± 0.3) | 54.8 ± 1.9 (9.4 ± 0.5) | 76.0 ± 1.1 (12.0 ± 0.4) | 62.7 ± 1.8 (10.1 ± 0.3) | 57.1 ± 1.0 (8.7 ± 0.4) |
| (RP) replicate gate, then gate + safe_lstm OR timer | `rep+gate+safe_lstm_global OR timer` | 79.7 ± 0.5 (9.5 ± 0.1) | never* | 69.6 ± 0.0 (8.9 ± 0.0) | 73.0 ± 1.6 (7.9 ± 0.1) | 83.6 ± 0.2 (9.1 ± 0.9) |

## Main rows, 5% budget: test failure time saved % (realised test successes lost %)

| row | rule | all40 | libero_10 | libero_spatial | libero_goal | libero_object |
|---|---|---|---|---|---|---|
| (1) task gate | `task_gate` | 39.5 (4.3) | 3.2 (1.5) | 44.4 (0.6) | 15.9 (4.6) | 5.7 (3.9) |
| (2) timer | `timer` | 23.0 (4.3) | 12.0 (2.8) | 21.2 (5.6) | 35.3 (3.9) | 34.9 (3.9) |
| (3) gate + timer | `gate+timer` | 42.4 (4.6) | 15.2 (4.2) | 65.6 (6.2) | 35.3 (3.9) | 34.9 (3.9) |
| (4) (3) + STAC-Single task-norm | `gate+stac_cumsum_tasknorm_global OR timer` | 51.2 (4.3) | 32.8 (3.6) | 71.6 (5.5) | 57.2 (4.3) | 60.3 (4.3) |
| (5) STAC-Single global tau alone | `stac_cumsum_global` | 52.4 (4.4) | 36.0 (3.6) | 61.7 (5.7) | 56.9 (3.8) | 59.0 (5.1) |
| (6) gate + STAC-Single OR timer | `gate+stac_cumsum_global OR timer` | 55.2 (4.3) | 36.0 (3.6) | 72.4 (4.8) | 56.9 (3.8) | 59.0 (5.1) |
| (4e) (3) + stac_energy task-norm | `gate+stac_energy_tasknorm_global OR timer` | 49.4 (4.2) | 34.4 (3.6) | 70.4 (4.6) | 51.7 (3.5) | 55.6 (3.7) |
| (5e) stac_energy global tau alone | `stac_energy_global` | 48.1 (4.1) | 34.5 (4.2) | 58.7 (5.9) | 51.9 (3.2) | 56.5 (5.1) |
| (6e) gate + stac_energy OR timer | `gate+stac_energy_global OR timer` | 53.3 (4.4) | 34.5 (4.2) | 70.6 (4.7) | 51.9 (3.2) | 56.5 (5.1) |
| (5v) samp_var_cum global tau alone | `samp_var_cum_global` | 40.9 (5.1) | 36.2 (3.9) | 44.1 (5.1) | 36.4 (3.4) | 35.9 (5.7) |
| (6v) gate + samp_var_cum OR timer | `gate+samp_var_cum_global OR timer` | 48.5 (4.2) | 36.2 (3.9) | 65.6 (6.2) | 35.3 (3.9) | 35.9 (5.7) |
| (R0) replicate start gate alone | `rep_gate` | never* | never* | never* | never* | 65.7 (2.6) |
| (R3) replicate gate, then gate + timer | `rep+gate+timer` | never* | never* | never* | never* | 74.6 (3.9) |
| (R6) replicate gate, then gate + STAC-Single OR timer | `rep+gate+stac_cumsum_global OR timer` | never* | never* | never* | never* | 78.5 (4.1) |
| (R6e) replicate gate, then gate + stac_energy OR timer | `rep+gate+stac_energy_global OR timer` | never* | never* | never* | never* | 77.4 (4.1) |
| (P) full global tau alone | `full_global` | 59.6 ± 1.2 (4.5 ± 0.2) | 40.4 ± 4.8 (4.0 ± 1.1) | 68.8 ± 3.5 (5.6 ± 0.7) | 62.3 ± 0.8 (3.5 ± 0.2) | 62.8 ± 0.6 (4.4 ± 0.3) |
| (P) gate + full OR timer | `gate+full_global OR timer` | 59.9 ± 0.7 (4.6 ± 0.2) | 40.4 ± 4.8 (4.0 ± 1.1) | 72.2 ± 0.6 (4.9 ± 0.5) | 62.3 ± 0.8 (3.5 ± 0.2) | 62.8 ± 0.6 (4.4 ± 0.3) |
| (RP) replicate gate, then gate + full OR timer | `rep+gate+full_global OR timer` | never* | never* | never* | never* | 79.1 ± 1.2 (3.5 ± 0.2) |
| (P) feat_only global tau alone | `feat_only_global` | 58.0 ± 0.3 (4.9 ± 0.0) | 42.4 ± 2.8 (4.6 ± 0.6) | 61.5 ± 0.8 (5.3 ± 0.1) | 60.1 ± 0.9 (3.2 ± 0.2) | 61.1 ± 0.6 (4.3 ± 0.3) |
| (P) gate + feat_only OR timer | `gate+feat_only_global OR timer` | 59.0 ± 1.9 (5.0 ± 0.1) | 42.4 ± 2.8 (4.6 ± 0.6) | 70.3 ± 0.2 (4.4 ± 0.1) | 60.1 ± 0.9 (3.2 ± 0.2) | 61.1 ± 0.6 (4.3 ± 0.3) |
| (RP) replicate gate, then gate + feat_only OR timer | `rep+gate+feat_only_global OR timer` | never* | never* | never* | never* | 77.8 ± 0.6 (4.2 ± 0.2) |
| (P) lang_only global tau alone | `lang_only_global` | 39.7 ± 0.4 (4.4 ± 0.1) | 20.9 ± 0.8 (3.1 ± 0.2) | 61.9 ± 0.9 (6.0 ± 0.3) | 39.8 ± 1.1 (3.4 ± 0.1) | 37.6 ± 0.4 (4.3 ± 0.1) |
| (P) gate + lang_only OR timer | `gate+lang_only_global OR timer` | 44.6 ± 0.7 (4.4 ± 0.0) | 20.9 ± 0.8 (3.1 ± 0.2) | 65.6 ± 0.0 (6.2 ± 0.0) | 39.8 ± 1.1 (3.4 ± 0.1) | 37.6 ± 0.4 (4.3 ± 0.1) |
| (RP) replicate gate, then gate + lang_only OR timer | `rep+gate+lang_only_global OR timer` | never* | never* | never* | never* | 75.7 ± 1.2 (4.2 ± 0.3) |
| (P) safe_mlp global tau alone | `safe_mlp_global` | 39.3 ± 2.2 (3.9 ± 0.4) | 21.3 ± 7.2 (4.4 ± 0.2) | 51.2 ± 3.3 (4.7 ± 0.6) | 49.9 ± 2.0 (3.6 ± 0.1) | 49.1 ± 3.7 (4.5 ± 0.5) |
| (P) gate + safe_mlp OR timer | `gate+safe_mlp_global OR timer` | 46.2 ± 2.4 (4.8 ± 0.1) | 21.5 ± 7.0 (4.0 ± 0.5) | 65.6 ± 0.0 (6.2 ± 0.0) | 49.9 ± 2.0 (3.6 ± 0.1) | 49.1 ± 3.7 (4.5 ± 0.5) |
| (RP) replicate gate, then gate + safe_mlp OR timer | `rep+gate+safe_mlp_global OR timer` | never* | never* | never* | never* | 75.4 ± 0.5 (3.8 ± 0.3) |
| (P) safe_lstm global tau alone | `safe_lstm_global` | 58.9 ± 1.8 (4.8 ± 0.2) | 46.1 ± 1.1 (5.2 ± 1.4) | 68.8 ± 1.0 (5.9 ± 0.7) | 54.4 ± 4.3 (5.1 ± 0.7) | 51.9 ± 2.4 (4.0 ± 0.7) |
| (P) gate + safe_lstm OR timer | `gate+safe_lstm_global OR timer` | 60.1 ± 1.5 (4.7 ± 0.2) | 46.1 ± 1.1 (5.2 ± 1.4) | 71.8 ± 0.4 (5.9 ± 0.3) | 54.4 ± 4.3 (5.1 ± 0.7) | 51.9 ± 2.4 (4.0 ± 0.7) |
| (RP) replicate gate, then gate + safe_lstm OR timer | `rep+gate+safe_lstm_global OR timer` | never* | never* | never* | never* | 79.0 ± 0.5 (4.4 ± 0.3) |

## Main rows, AUC20 (optimistic, test envelope up to 20 % lost successes)

| row | all40 | libero_10 | libero_spatial | libero_goal | libero_object |
|---|---|---|---|---|---|
| (1) task gate | 52.0 | 24.3 | 57.1 | 24.9 | 12.7 |
| (2) timer | 28.4 | 23.1 | 18.7 | 43.8 | 37.0 |
| (3) gate + timer | 57.3 | 29.7 | 66.2 | 47.4 | 39.7 |
| (4) (3) + STAC-Single task-norm | 65.5 | 43.3 | 71.3 | 60.6 | 60.9 |
| (5) STAC-Single global tau alone | 52.4 | 43.6 | 53.4 | 56.2 | 58.0 |
| (6) gate + STAC-Single OR timer | 67.3 | 45.9 | 72.2 | 61.4 | 59.9 |
| (4e) (3) + stac_energy task-norm | 64.7 | 42.7 | 71.5 | 57.5 | 58.3 |
| (5e) stac_energy global tau alone | 49.1 | 41.7 | 51.9 | 55.2 | 54.8 |
| (6e) gate + stac_energy OR timer | 66.3 | 44.7 | 71.7 | 59.9 | 57.0 |
| (5v) samp_var_cum global tau alone | 41.1 | 38.1 | 41.5 | 41.5 | 38.4 |
| (6v) gate + samp_var_cum OR timer | 62.4 | 42.4 | 68.6 | 51.3 | 42.9 |
| (R0) replicate start gate alone | 40.4 | 18.6 | 37.3 | 36.1 | 57.3 |
| (R3) replicate gate, then gate + timer | 49.6 | 19.8 | 44.3 | 49.9 | 68.6 |
| (R6) replicate gate, then gate + STAC-Single OR timer | 52.0 | 21.1 | 46.1 | 54.0 | 72.7 |
| (R6e) replicate gate, then gate + stac_energy OR timer | 51.7 | 20.8 | 45.4 | 53.4 | 72.2 |
| (P) full global tau alone | 61.4 | 45.9 | 63.0 | 60.4 | 61.9 |
| (P) gate + full OR timer | 69.7 | 47.9 | 72.7 | 63.5 | 63.4 |
| (RP) replicate gate, then gate + full OR timer | 52.6 | 20.8 | 45.7 | 54.6 | 74.1 |
| (P) feat_only global tau alone | 56.7 | 46.6 | 55.8 | 60.3 | 59.4 |
| (P) gate + feat_only OR timer | 68.5 | 48.5 | 73.1 | 62.9 | 60.8 |
| (RP) replicate gate, then gate + feat_only OR timer | 52.3 | 20.8 | 46.1 | 54.3 | 73.3 |
| (P) lang_only global tau alone | 43.6 | 28.1 | 54.3 | 43.2 | 36.1 |
| (P) gate + lang_only OR timer | 59.9 | 34.3 | 66.5 | 50.0 | 41.2 |
| (RP) replicate gate, then gate + lang_only OR timer | 50.5 | 20.2 | 44.5 | 50.9 | 68.8 |
| (P) safe_mlp global tau alone | 49.2 | 31.6 | 52.2 | 53.7 | 51.4 |
| (P) gate + safe_mlp OR timer | 62.1 | 34.8 | 67.5 | 56.6 | 53.4 |
| (RP) replicate gate, then gate + safe_mlp OR timer | 50.6 | 20.2 | 44.4 | 51.4 | 70.8 |
| (P) safe_lstm global tau alone | 61.1 | 48.5 | 65.0 | 53.3 | 52.7 |
| (P) gate + safe_lstm OR timer | 67.8 | 49.3 | 71.1 | 57.6 | 55.4 |
| (RP) replicate gate, then gate + safe_lstm OR timer | 51.9 | 21.0 | 44.8 | 52.0 | 71.7 |

## all40: detail (test %, val-selected; val = LOO val values at the chosen point)

| row | B=10 %: saved | lost | val saved | val lost | params 10 % | B=5 %: saved | lost | params 5 % | AUC20 |
|---|---|---|---|---|---|---|---|---|---|
| (1) task gate | 58.1 | 9.4 | 57.9 | 9.5 | gate c=0.375 (k=6.8) | 39.5 | 4.3 | gate c=0.5 (k=4.0) | 52.0 |
| (2) timer | 35.1 | 10.3 | 35.2 | 9.6 | timer a=0.15 | 23.0 | 4.3 | timer a=0.05 | 28.4 |
| (3) gate + timer | 63.1 | 9.9 | 63.6 | 9.8 | gate c=0.390625 (k=6.4) + timer a=0.01 | 42.4 | 4.6 | gate c=0.515152 (k=3.4) + timer a=0.01 | 57.3 |
| (4) (3) + STAC-Single task-norm | 72.5 | 9.3 | 72.3 | 9.4 | gate c=0.453125 (k=5.0) + det a=0.025 + timer a=0.025 | 51.2 | 4.3 | gate c=0.546875 (k=3.0) + det a=0.02 | 65.5 |
| (5) STAC-Single global tau alone | 61.6 | 10.1 | 61.5 | 9.9 | det a=0.1 | 52.4 | 4.4 | det a=0.05 | 52.4 |
| (6) gate + STAC-Single OR timer | 73.0 | 9.1 | 73.0 | 9.1 | gate c=0.5 (k=4.0) + det a=0.05 | 55.2 | 4.3 | gate c=0.546875 (k=3.0) + det a=0.02 | 67.3 |
| (4e) (3) + stac_energy task-norm | 71.6 | 9.1 | 71.3 | 9.4 | gate c=0.453125 (k=5.0) + det a=0.025 + timer a=0.025 | 49.4 | 4.2 | gate c=0.546875 (k=3.0) + det a=0.02 | 64.7 |
| (5e) stac_energy global tau alone | 57.9 | 10.0 | 57.6 | 9.8 | det a=0.1 | 48.1 | 4.1 | det a=0.05 | 49.1 |
| (6e) gate + stac_energy OR timer | 70.9 | 9.0 | 70.8 | 9.7 | gate c=0.453125 (k=5.0) + det a=0.025 + timer a=0.025 | 53.3 | 4.4 | gate c=0.546875 (k=3.0) + det a=0.02 | 66.3 |
| (5v) samp_var_cum global tau alone | 48.0 | 10.2 | 47.1 | 9.9 | det a=0.1 | 40.9 | 5.1 | det a=0.05 | 41.1 |
| (6v) gate + samp_var_cum OR timer | 67.5 | 8.8 | 67.7 | 9.7 | gate c=0.454545 (k=4.8) + det a=0.025 + timer a=0.025 | 48.5 | 4.2 | gate c=0.546875 (k=3.0) + det a=0.02 | 62.4 |
| (R0) replicate start gate alone | 65.6 | 7.7 | 64.4 | 7.9 | replicate gate | never* | never* | none feasible | 40.4 |
| (R3) replicate gate, then gate + timer | 72.9 | 9.7 | 72.5 | 9.9 | replicate gate + gate c=0.575758 (k=2.0) + timer a=0.01 | never* | never* | none feasible | 49.6 |
| (R6) replicate gate, then gate + STAC-Single OR timer | 78.0 | 9.0 | 77.4 | 9.7 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 | never* | never* | none feasible | 52.0 |
| (R6e) replicate gate, then gate + stac_energy OR timer | 77.4 | 9.3 | 76.9 | 9.7 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 | never* | never* | none feasible | 51.7 |
| (P) full global tau alone | 69.6 ± 0.3 | 9.4 ± 0.5 | 70.6 ± 1.1 | 9.9 ± 0.0 | det a=0.1; det a=0.1; det a=0.1 | 59.6 ± 1.2 | 4.5 ± 0.2 | det a=0.05; det a=0.05; det a=0.05 | 61.4 |
| (P) gate + full OR timer | 75.6 ± 0.1 | 9.1 ± 0.1 | 75.4 ± 0.5 | 9.5 ± 0.3 | gate c=0.5 (k=4.0) + det a=0.05; gate c=0.453125 (k=5.0) + det a=0.025 + timer a=0.025; gate c=0.453125 (k=5.0) + det a=0.025 + timer a=0.025 | 59.9 ± 0.7 | 4.6 ± 0.2 | det a=0.05; gate c=0.546875 (k=3.0) + det a=0.02; det a=0.05 | 69.7 |
| (RP) replicate gate, then gate + full OR timer | 79.8 ± 0.3 | 9.3 ± 0.1 | 78.8 ± 0.7 | 9.7 ± 0.0 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02; replicate gate + gate c=0.59375 (k=1.2) + det a=0.02; replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 | never* | never* | none feasible | 52.6 |
| (P) feat_only global tau alone | 66.3 ± 1.0 | 9.8 ± 0.2 | 67.0 ± 0.7 | 9.9 ± 0.0 | det a=0.1; det a=0.1; det a=0.1 | 58.0 ± 0.3 | 4.9 ± 0.0 | det a=0.05; det a=0.05; det a=0.05 | 56.7 |
| (P) gate + feat_only OR timer | 75.2 ± 0.3 | 9.1 ± 0.2 | 75.6 ± 0.3 | 9.2 ± 0.0 | gate c=0.5 (k=4.0) + det a=0.05; gate c=0.5 (k=4.0) + det a=0.05; gate c=0.5 (k=4.0) + det a=0.05 | 59.0 ± 1.9 | 5.0 ± 0.1 | det a=0.05; det a=0.05; gate c=0.953125 (k=1.0) + det a=0.05 | 68.5 |
| (RP) replicate gate, then gate + feat_only OR timer | 78.3 ± 0.6 | 9.2 ± 0.1 | 77.7 ± 0.8 | 9.7 ± 0.0 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02; replicate gate + gate c=0.59375 (k=1.2) + det a=0.02; replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 | never* | never* | none feasible | 52.3 |
| (P) lang_only global tau alone | 45.9 ± 5.4 | 8.0 ± 3.0 | 46.2 ± 5.4 | 8.2 ± 2.9 | det a=0.1; det a=0.1; det a=0.05 | 39.7 ± 0.4 | 4.4 ± 0.1 | det a=0.05; det a=0.05; det a=0.05 | 43.6 |
| (P) gate + lang_only OR timer | 65.1 ± 1.0 | 9.0 ± 0.4 | 65.4 ± 1.1 | 9.6 ± 0.3 | gate c=0.453125 (k=5.0) + det a=0.025 + timer a=0.025; gate c=0.40625 (k=5.4) + det a=0.025 + timer a=0.025; gate c=0.453125 (k=5.0) + det a=0.025 + timer a=0.025 | 44.6 ± 0.7 | 4.4 ± 0.0 | gate c=0.546875 (k=3.0) + det a=0.02; gate c=0.546875 (k=3.0) + det a=0.02; gate c=0.546875 (k=3.0) + det a=0.02 | 59.9 |
| (RP) replicate gate, then gate + lang_only OR timer | 74.4 ± 0.1 | 9.1 ± 0.1 | 73.7 ± 0.1 | 9.7 ± 0.0 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02; replicate gate + gate c=0.59375 (k=1.2) + det a=0.02; replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 | never* | never* | none feasible | 50.5 |
| (P) safe_mlp global tau alone | 62.4 ± 1.2 | 9.5 ± 0.1 | 62.3 ± 0.8 | 9.9 ± 0.0 | det a=0.1; det a=0.1; det a=0.1 | 39.3 ± 2.2 | 3.9 ± 0.4 | det a=0.05; det a=0.05; det a=0.05 | 49.2 |
| (P) gate + safe_mlp OR timer | 68.1 ± 1.4 | 8.8 ± 0.4 | 68.2 ± 1.1 | 9.7 ± 0.5 | gate c=0.454545 (k=4.8) + det a=0.025 + timer a=0.025; gate c=0.5 (k=4.0) + det a=0.05; gate c=0.454545 (k=4.8) + det a=0.025 + timer a=0.025 | 46.2 ± 2.4 | 4.8 ± 0.1 | gate c=0.546875 (k=3.0) + det a=0.02; gate c=0.546875 (k=3.0) + det a=0.02; gate c=0.546875 (k=3.0) + det a=0.02 | 62.1 |
| (RP) replicate gate, then gate + safe_mlp OR timer | 74.8 ± 0.2 | 9.4 ± 0.0 | 74.3 ± 0.7 | 9.7 ± 0.0 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02; replicate gate + gate c=0.59375 (k=1.2) + det a=0.02; replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 | never* | never* | none feasible | 50.6 |
| (P) safe_lstm global tau alone | 70.3 ± 2.5 | 9.2 ± 0.1 | 69.5 ± 2.4 | 9.9 ± 0.0 | det a=0.1; det a=0.1; det a=0.1 | 58.9 ± 1.8 | 4.8 ± 0.2 | det a=0.05; det a=0.05; det a=0.05 | 61.1 |
| (P) gate + safe_lstm OR timer | 74.0 ± 0.3 | 9.7 ± 0.3 | 73.6 ± 0.5 | 9.9 ± 0.1 | gate c=0.454545 (k=4.8) + det a=0.025 + timer a=0.025; gate c=0.454545 (k=4.8) + det a=0.025 + timer a=0.025; gate c=0.454545 (k=4.8) + det a=0.025 + timer a=0.025 | 60.1 ± 1.5 | 4.7 ± 0.2 | gate c=0.546875 (k=3.0) + det a=0.02; gate c=0.546875 (k=3.0) + det a=0.02; gate c=0.546875 (k=3.0) + det a=0.02 | 67.8 |
| (RP) replicate gate, then gate + safe_lstm OR timer | 79.7 ± 0.5 | 9.5 ± 0.1 | 79.5 ± 0.8 | 9.7 ± 0.0 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02; replicate gate + gate c=0.59375 (k=1.2) + det a=0.02; replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 | never* | never* | none feasible | 51.9 |

## libero_10: detail (test %, val-selected; val = LOO val values at the chosen point)

| row | B=10 %: saved | lost | val saved | val lost | params 10 % | B=5 %: saved | lost | params 5 % | AUC20 |
|---|---|---|---|---|---|---|---|---|---|
| (1) task gate | 25.0 | 9.0 | 27.3 | 9.4 | gate c=0.564516 (k=1.4) | 3.2 | 1.5 | gate c=0.59375 (k=0.2) | 24.3 |
| (2) timer | 20.1 | 5.5 | 20.1 | 6.5 | timer a=0.05 | 12.0 | 2.8 | timer a=0.02 | 23.1 |
| (3) gate + timer | 30.5 | 8.7 | 31.5 | 10.0 | gate c=0.575758 (k=1.0) + timer a=0.02 | 15.2 | 4.2 | gate c=0.59375 (k=0.2) + timer a=0.02 | 29.7 |
| (4) (3) + STAC-Single task-norm | 46.6 | 7.8 | 47.5 | 9.8 | det a=0.1 | 32.8 | 3.6 | det a=0.05 | 43.3 |
| (5) STAC-Single global tau alone | 50.1 | 8.1 | 50.4 | 9.8 | det a=0.1 | 36.0 | 3.6 | det a=0.05 | 43.6 |
| (6) gate + STAC-Single OR timer | 50.1 | 8.1 | 50.4 | 9.8 | det a=0.1 | 36.0 | 3.6 | det a=0.05 | 45.9 |
| (4e) (3) + stac_energy task-norm | 45.6 | 8.1 | 46.7 | 9.6 | det a=0.1 | 34.4 | 3.6 | det a=0.05 | 42.7 |
| (5e) stac_energy global tau alone | 47.6 | 7.8 | 48.5 | 9.6 | det a=0.1 | 34.5 | 4.2 | det a=0.05 | 41.7 |
| (6e) gate + stac_energy OR timer | 47.6 | 7.8 | 48.5 | 9.6 | det a=0.1 | 34.5 | 4.2 | det a=0.05 | 44.7 |
| (5v) samp_var_cum global tau alone | 44.5 | 8.9 | 43.8 | 9.8 | det a=0.1 | 36.2 | 3.9 | det a=0.05 | 38.1 |
| (6v) gate + samp_var_cum OR timer | 45.5 | 8.7 | 46.5 | 10.0 | gate c=0.580645 (k=0.8) + det a=0.05 | 36.2 | 3.9 | det a=0.05 | 42.4 |
| (R0) replicate start gate alone | never* | never* | – | – | none feasible | never* | never* | none feasible | 18.6 |
| (R3) replicate gate, then gate + timer | never* | never* | – | – | none feasible | never* | never* | none feasible | 19.8 |
| (R6) replicate gate, then gate + STAC-Single OR timer | never* | never* | – | – | none feasible | never* | never* | none feasible | 21.1 |
| (R6e) replicate gate, then gate + stac_energy OR timer | never* | never* | – | – | none feasible | never* | never* | none feasible | 20.8 |
| (P) full global tau alone | 55.7 ± 0.7 | 9.9 ± 0.2 | 56.7 ± 0.7 | 9.6 ± 0.2 | det a=0.1; det a=0.1; det a=0.1 | 40.4 ± 4.8 | 4.0 ± 1.1 | det a=0.05; det a=0.05; det a=0.05 | 45.9 |
| (P) gate + full OR timer | 55.7 ± 0.7 | 9.9 ± 0.2 | 56.7 ± 0.7 | 9.6 ± 0.2 | det a=0.1; det a=0.1; det a=0.1 | 40.4 ± 4.8 | 4.0 ± 1.1 | det a=0.05; det a=0.05; det a=0.05 | 47.9 |
| (RP) replicate gate, then gate + full OR timer | never* | never* | – | – | none feasible | never* | never* | none feasible | 20.8 |
| (P) feat_only global tau alone | 55.1 ± 0.5 | 9.2 ± 0.2 | 56.3 ± 0.5 | 9.8 ± 0.0 | det a=0.1; det a=0.1; det a=0.1 | 42.4 ± 2.8 | 4.6 ± 0.6 | det a=0.05; det a=0.05; det a=0.05 | 46.6 |
| (P) gate + feat_only OR timer | 55.1 ± 0.5 | 9.2 ± 0.2 | 56.3 ± 0.5 | 9.8 ± 0.0 | det a=0.1; det a=0.1; det a=0.1 | 42.4 ± 2.8 | 4.6 ± 0.6 | det a=0.05; det a=0.05; det a=0.05 | 48.5 |
| (RP) replicate gate, then gate + feat_only OR timer | never* | never* | – | – | none feasible | never* | never* | none feasible | 20.8 |
| (P) lang_only global tau alone | 33.0 ± 0.3 | 8.0 ± 0.2 | 33.0 ± 0.4 | 9.7 ± 0.1 | det a=0.1; det a=0.1; det a=0.1 | 20.9 ± 0.8 | 3.1 ± 0.2 | det a=0.05; det a=0.05; det a=0.05 | 28.1 |
| (P) gate + lang_only OR timer | 34.0 ± 0.6 | 8.2 ± 0.2 | 34.8 ± 0.5 | 9.9 ± 0.1 | gate c=0.580645 (k=0.8) + det a=0.05; gate c=0.580645 (k=0.8) + det a=0.05; gate c=0.580645 (k=0.8) + det a=0.05 | 20.9 ± 0.8 | 3.1 ± 0.2 | det a=0.05; det a=0.05; det a=0.05 | 34.3 |
| (RP) replicate gate, then gate + lang_only OR timer | never* | never* | – | – | none feasible | never* | never* | none feasible | 20.2 |
| (P) safe_mlp global tau alone | 40.0 ± 2.5 | 10.0 ± 0.1 | 39.4 ± 1.9 | 9.8 ± 0.0 | det a=0.1; det a=0.1; det a=0.1 | 21.3 ± 7.2 | 4.4 ± 0.2 | det a=0.05; det a=0.05; det a=0.05 | 31.6 |
| (P) gate + safe_mlp OR timer | 40.0 ± 2.5 | 10.0 ± 0.1 | 39.4 ± 1.9 | 9.8 ± 0.0 | det a=0.1; det a=0.1; det a=0.1 | 21.5 ± 7.0 | 4.0 ± 0.5 | gate c=0.59375 (k=0.2) + det a=0.005 + timer a=0.005; det a=0.05; gate c=0.59375 (k=0.2) + det a=0.005 + timer a=0.005 | 34.8 |
| (RP) replicate gate, then gate + safe_mlp OR timer | never* | never* | – | – | none feasible | never* | never* | none feasible | 20.2 |
| (P) safe_lstm global tau alone | 54.8 ± 1.9 | 9.4 ± 0.5 | 55.4 ± 1.5 | 9.8 ± 0.0 | det a=0.1; det a=0.1; det a=0.1 | 46.1 ± 1.1 | 5.2 ± 1.4 | det a=0.05; det a=0.05; det a=0.05 | 48.5 |
| (P) gate + safe_lstm OR timer | 54.8 ± 1.9 | 9.4 ± 0.5 | 55.4 ± 1.5 | 9.8 ± 0.0 | det a=0.1; det a=0.1; det a=0.1 | 46.1 ± 1.1 | 5.2 ± 1.4 | det a=0.05; det a=0.05; det a=0.05 | 49.3 |
| (RP) replicate gate, then gate + safe_lstm OR timer | never* | never* | – | – | none feasible | never* | never* | none feasible | 21.0 |

## libero_spatial: detail (test %, val-selected; val = LOO val values at the chosen point)

| row | B=10 %: saved | lost | val saved | val lost | params 10 % | B=5 %: saved | lost | params 5 % | AUC20 |
|---|---|---|---|---|---|---|---|---|---|
| (1) task gate | 62.1 | 8.5 | 60.7 | 8.8 | gate c=0.359375 (k=2.0) | 44.4 | 0.6 | gate c=0.953125 (k=1.0) | 57.1 |
| (2) timer | 22.2 | 9.8 | 22.7 | 7.3 | timer a=0.2 | 21.2 | 5.6 | timer a=0.1 | 18.7 |
| (3) gate + timer | 72.4 | 10.7 | 72.3 | 8.5 | gate c=0.390625 (k=1.6) + timer a=0.1 | 65.6 | 6.2 | gate c=0.953125 (k=1.0) + timer a=0.1 | 66.2 |
| (4) (3) + STAC-Single task-norm | 78.2 | 12.1 | 78.7 | 9.9 | gate c=0.390625 (k=1.6) + det a=0.05 | 71.6 | 5.5 | gate c=0.953125 (k=1.0) + det a=0.025 + timer a=0.025 | 71.3 |
| (5) STAC-Single global tau alone | 62.7 | 11.6 | 63.3 | 9.4 | det a=0.1 | 61.7 | 5.7 | det a=0.05 | 53.4 |
| (6) gate + STAC-Single OR timer | 77.9 | 10.8 | 78.2 | 9.9 | gate c=0.390625 (k=1.6) + det a=0.05 | 72.4 | 4.8 | gate c=0.953125 (k=1.0) + det a=0.025 + timer a=0.025 | 72.2 |
| (4e) (3) + stac_energy task-norm | 77.2 | 11.3 | 77.5 | 9.7 | gate c=0.390625 (k=1.6) + det a=0.05 | 70.4 | 4.6 | gate c=0.953125 (k=1.0) + det a=0.025 + timer a=0.025 | 71.5 |
| (5e) stac_energy global tau alone | 61.0 | 10.2 | 61.3 | 9.4 | det a=0.1 | 58.7 | 5.9 | det a=0.05 | 51.9 |
| (6e) gate + stac_energy OR timer | 77.0 | 11.2 | 77.4 | 9.9 | gate c=0.390625 (k=1.6) + det a=0.05 | 70.6 | 4.7 | gate c=0.953125 (k=1.0) + det a=0.025 + timer a=0.025 | 71.7 |
| (5v) samp_var_cum global tau alone | 49.1 | 10.2 | 50.4 | 9.4 | det a=0.1 | 44.1 | 5.1 | det a=0.05 | 41.5 |
| (6v) gate + samp_var_cum OR timer | 72.8 | 9.9 | 72.5 | 9.4 | gate c=0.375 (k=1.8) + det a=0.025 + timer a=0.025 | 65.6 | 6.2 | gate c=0.953125 (k=1.0) + timer a=0.1 | 68.6 |
| (R0) replicate start gate alone | 67.3 | 8.9 | 65.9 | 9.4 | replicate gate | never* | never* | none feasible | 37.3 |
| (R3) replicate gate, then gate + timer | 69.6 | 8.9 | 68.8 | 9.4 | replicate gate + gate c=0.953125 (k=1.0) | never* | never* | none feasible | 44.3 |
| (R6) replicate gate, then gate + STAC-Single OR timer | 69.6 | 8.9 | 68.8 | 9.4 | replicate gate + gate c=0.953125 (k=1.0) | never* | never* | none feasible | 46.1 |
| (R6e) replicate gate, then gate + stac_energy OR timer | 69.6 | 8.9 | 68.8 | 9.4 | replicate gate + gate c=0.953125 (k=1.0) | never* | never* | none feasible | 45.4 |
| (P) full global tau alone | 73.4 ± 2.4 | 10.0 ± 1.3 | 74.0 ± 2.1 | 9.4 ± 0.0 | det a=0.1; det a=0.1; det a=0.1 | 68.8 ± 3.5 | 5.6 ± 0.7 | det a=0.05; det a=0.05; det a=0.05 | 63.0 |
| (P) gate + full OR timer | 78.2 ± 0.5 | 10.8 ± 0.6 | 78.5 ± 0.4 | 9.9 ± 0.0 | gate c=0.390625 (k=1.6) + det a=0.05; gate c=0.390625 (k=1.6) + det a=0.05; gate c=0.390625 (k=1.6) + det a=0.05 | 72.2 ± 0.6 | 4.9 ± 0.5 | gate c=0.953125 (k=1.0) + det a=0.025 + timer a=0.025; gate c=0.953125 (k=1.0) + det a=0.025 + timer a=0.025; gate c=0.953125 (k=1.0) + det a=0.025 + timer a=0.025 | 72.7 |
| (RP) replicate gate, then gate + full OR timer | 69.6 ± 0.0 | 8.9 ± 0.0 | 68.8 ± 0.0 | 9.4 ± 0.0 | replicate gate + gate c=0.953125 (k=1.0); replicate gate + gate c=0.953125 (k=1.0); replicate gate + gate c=0.953125 (k=1.0) | never* | never* | none feasible | 45.7 |
| (P) feat_only global tau alone | 64.5 ± 0.5 | 8.9 ± 0.1 | 65.7 ± 0.6 | 9.5 ± 0.2 | det a=0.1; det a=0.1; det a=0.1 | 61.5 ± 0.8 | 5.3 ± 0.1 | det a=0.05; det a=0.05; det a=0.05 | 55.8 |
| (P) gate + feat_only OR timer | 78.6 ± 0.5 | 10.0 ± 0.5 | 79.5 ± 0.1 | 9.9 ± 0.0 | gate c=0.390625 (k=1.6) + det a=0.05; gate c=0.390625 (k=1.6) + det a=0.05; gate c=0.390625 (k=1.6) + det a=0.05 | 70.3 ± 0.2 | 4.4 ± 0.1 | gate c=0.953125 (k=1.0) + det a=0.025 + timer a=0.025; gate c=0.953125 (k=1.0) + det a=0.025 + timer a=0.025; gate c=0.953125 (k=1.0) + det a=0.025 + timer a=0.025 | 73.1 |
| (RP) replicate gate, then gate + feat_only OR timer | 69.6 ± 0.0 | 8.9 ± 0.0 | 68.8 ± 0.0 | 9.4 ± 0.0 | replicate gate + gate c=0.953125 (k=1.0); replicate gate + gate c=0.953125 (k=1.0); replicate gate + gate c=0.953125 (k=1.0) | never* | never* | none feasible | 46.1 |
| (P) lang_only global tau alone | 61.9 ± 0.9 | 6.0 ± 0.3 | 61.1 ± 0.9 | 4.9 ± 0.1 | det a=0.05; det a=0.05; det a=0.05 | 61.9 ± 0.9 | 6.0 ± 0.3 | det a=0.05; det a=0.05; det a=0.05 | 54.3 |
| (P) gate + lang_only OR timer | 72.4 ± 0.0 | 10.7 ± 0.0 | 72.3 ± 0.0 | 8.5 ± 0.0 | gate c=0.390625 (k=1.6) + timer a=0.1; gate c=0.390625 (k=1.6) + timer a=0.1; gate c=0.390625 (k=1.6) + timer a=0.1 | 65.6 ± 0.0 | 6.2 ± 0.0 | gate c=0.953125 (k=1.0) + timer a=0.1; gate c=0.953125 (k=1.0) + timer a=0.1; gate c=0.953125 (k=1.0) + timer a=0.1 | 66.5 |
| (RP) replicate gate, then gate + lang_only OR timer | 69.6 ± 0.0 | 8.9 ± 0.0 | 68.8 ± 0.0 | 9.4 ± 0.0 | replicate gate + gate c=0.953125 (k=1.0); replicate gate + gate c=0.953125 (k=1.0); replicate gate + gate c=0.953125 (k=1.0) | never* | never* | none feasible | 44.5 |
| (P) safe_mlp global tau alone | 63.2 ± 0.6 | 9.6 ± 0.3 | 63.0 ± 1.2 | 9.5 ± 0.1 | det a=0.1; det a=0.1; det a=0.1 | 51.2 ± 3.3 | 4.7 ± 0.6 | det a=0.05; det a=0.05; det a=0.05 | 52.2 |
| (P) gate + safe_mlp OR timer | 73.3 ± 1.2 | 11.2 ± 0.5 | 72.8 ± 0.5 | 9.4 ± 0.8 | gate c=0.390625 (k=1.6) + det a=0.05; gate c=0.390625 (k=1.6) + timer a=0.1; gate c=0.953125 (k=1.0) + det a=0.075 + timer a=0.075 | 65.6 ± 0.0 | 6.2 ± 0.0 | gate c=0.953125 (k=1.0) + timer a=0.1; gate c=0.953125 (k=1.0) + timer a=0.1; gate c=0.953125 (k=1.0) + timer a=0.1 | 67.5 |
| (RP) replicate gate, then gate + safe_mlp OR timer | 69.6 ± 0.0 | 8.9 ± 0.0 | 68.8 ± 0.0 | 9.4 ± 0.0 | replicate gate + gate c=0.953125 (k=1.0); replicate gate + gate c=0.953125 (k=1.0); replicate gate + gate c=0.953125 (k=1.0) | never* | never* | none feasible | 44.4 |
| (P) safe_lstm global tau alone | 73.0 ± 0.5 | 11.0 ± 0.7 | 73.2 ± 0.6 | 9.5 ± 0.1 | det a=0.1; det a=0.1; det a=0.1 | 68.8 ± 1.0 | 5.9 ± 0.7 | det a=0.05; det a=0.05; det a=0.05 | 65.0 |
| (P) gate + safe_lstm OR timer | 76.0 ± 1.1 | 12.0 ± 0.4 | 77.1 ± 1.4 | 9.9 ± 0.0 | gate c=0.390625 (k=1.6) + det a=0.05; gate c=0.375 (k=1.8) + det a=0.025 + timer a=0.025; gate c=0.390625 (k=1.6) + det a=0.05 | 71.8 ± 0.4 | 5.9 ± 0.3 | gate c=0.953125 (k=1.0) + det a=0.025 + timer a=0.025; gate c=0.953125 (k=1.0) + det a=0.025 + timer a=0.025; gate c=0.953125 (k=1.0) + det a=0.025 + timer a=0.025 | 71.1 |
| (RP) replicate gate, then gate + safe_lstm OR timer | 69.6 ± 0.0 | 8.9 ± 0.0 | 68.8 ± 0.0 | 9.4 ± 0.0 | replicate gate + gate c=0.953125 (k=1.0); replicate gate + gate c=0.953125 (k=1.0); replicate gate + gate c=0.953125 (k=1.0) | never* | never* | none feasible | 44.8 |

## libero_goal: detail (test %, val-selected; val = LOO val values at the chosen point)

| row | B=10 %: saved | lost | val saved | val lost | params 10 % | B=5 %: saved | lost | params 5 % | AUC20 |
|---|---|---|---|---|---|---|---|---|---|
| (1) task gate | 27.8 | 7.4 | 28.9 | 7.1 | gate c=0.328125 (k=1.0) | 15.9 | 4.6 | gate c=0.348485 (k=0.6) | 24.9 |
| (2) timer | 52.3 | 8.5 | 53.6 | 9.4 | timer a=0.15 | 35.3 | 3.9 | timer a=0.05 | 43.8 |
| (3) gate + timer | 52.8 | 9.6 | 55.7 | 9.2 | gate c=0.359375 (k=0.4) + timer a=0.1 | 35.3 | 3.9 | timer a=0.05 | 47.4 |
| (4) (3) + STAC-Single task-norm | 65.2 | 8.7 | 64.4 | 8.8 | gate c=0.359375 (k=0.4) + det a=0.05 + timer a=0.05 | 57.2 | 4.3 | det a=0.05 | 60.6 |
| (5) STAC-Single global tau alone | 67.1 | 8.7 | 63.1 | 9.4 | det a=0.1 | 56.9 | 3.8 | det a=0.05 | 56.2 |
| (6) gate + STAC-Single OR timer | 67.5 | 7.4 | 64.9 | 8.5 | det a=0.075 + timer a=0.075 | 56.9 | 3.8 | det a=0.05 | 61.4 |
| (4e) (3) + stac_energy task-norm | 62.4 | 8.9 | 61.3 | 9.8 | gate c=0.348485 (k=0.6) + det a=0.05 + timer a=0.05 | 51.7 | 3.5 | det a=0.05 | 57.5 |
| (5e) stac_energy global tau alone | 65.1 | 8.2 | 61.5 | 9.4 | det a=0.1 | 51.9 | 3.2 | det a=0.05 | 55.2 |
| (6e) gate + stac_energy OR timer | 65.1 | 8.2 | 61.5 | 9.4 | det a=0.1 | 51.9 | 3.2 | det a=0.05 | 59.9 |
| (5v) samp_var_cum global tau alone | 50.3 | 9.4 | 41.5 | 9.7 | det a=0.1 | 36.4 | 3.4 | det a=0.05 | 41.5 |
| (6v) gate + samp_var_cum OR timer | 52.8 | 9.6 | 55.7 | 9.2 | gate c=0.359375 (k=0.4) + timer a=0.1 | 35.3 | 3.9 | timer a=0.05 | 51.3 |
| (R0) replicate start gate alone | 54.0 | 6.6 | 51.5 | 6.7 | replicate gate | never* | never* | none feasible | 36.1 |
| (R3) replicate gate, then gate + timer | 68.9 | 10.5 | 68.2 | 9.7 | replicate gate + gate c=0.359375 (k=0.4) + timer a=0.01 | never* | never* | none feasible | 49.9 |
| (R6) replicate gate, then gate + STAC-Single OR timer | 71.2 | 7.7 | 68.6 | 8.1 | replicate gate + det a=0.02 | never* | never* | none feasible | 54.0 |
| (R6e) replicate gate, then gate + stac_energy OR timer | 68.9 | 10.5 | 68.2 | 9.7 | replicate gate + gate c=0.359375 (k=0.4) + timer a=0.01 | never* | never* | none feasible | 53.4 |
| (P) full global tau alone | 69.8 ± 0.6 | 10.3 ± 0.7 | 68.8 ± 0.4 | 9.6 ± 0.2 | det a=0.1; det a=0.1; det a=0.1 | 62.3 ± 0.8 | 3.5 ± 0.2 | det a=0.05; det a=0.05; det a=0.05 | 60.4 |
| (P) gate + full OR timer | 69.8 ± 0.6 | 10.3 ± 0.7 | 68.8 ± 0.4 | 9.6 ± 0.2 | det a=0.1; det a=0.1; det a=0.1 | 62.3 ± 0.8 | 3.5 ± 0.2 | det a=0.05; det a=0.05; det a=0.05 | 63.5 |
| (RP) replicate gate, then gate + full OR timer | 79.8 ± 0.7 | 9.0 ± 0.2 | 78.4 ± 0.5 | 9.9 ± 0.1 | replicate gate + det a=0.025 + timer a=0.025; replicate gate + det a=0.025 + timer a=0.025; replicate gate + det a=0.025 + timer a=0.025 | never* | never* | none feasible | 54.6 |
| (P) feat_only global tau alone | 70.0 ± 0.6 | 8.3 ± 0.1 | 67.9 ± 0.2 | 9.6 ± 0.1 | det a=0.1; det a=0.1; det a=0.1 | 60.1 ± 0.9 | 3.2 ± 0.2 | det a=0.05; det a=0.05; det a=0.05 | 60.3 |
| (P) gate + feat_only OR timer | 70.0 ± 0.6 | 8.3 ± 0.1 | 67.9 ± 0.2 | 9.6 ± 0.1 | det a=0.1; det a=0.1; det a=0.1 | 60.1 ± 0.9 | 3.2 ± 0.2 | det a=0.05; det a=0.05; det a=0.05 | 62.9 |
| (RP) replicate gate, then gate + feat_only OR timer | 71.7 ± 5.0 | 9.1 ± 1.4 | 71.0 ± 4.3 | 9.2 ± 1.0 | replicate gate + gate c=0.359375 (k=0.4) + timer a=0.01; replicate gate + det a=0.025 + timer a=0.025; replicate gate + det a=0.02 | never* | never* | none feasible | 54.3 |
| (P) lang_only global tau alone | 48.7 ± 7.1 | 7.3 ± 3.3 | 50.5 ± 6.7 | 8.1 ± 2.9 | det a=0.05; det a=0.1; det a=0.1 | 39.8 ± 1.1 | 3.4 ± 0.1 | det a=0.05; det a=0.05; det a=0.05 | 43.2 |
| (P) gate + lang_only OR timer | 53.2 ± 0.7 | 9.5 ± 0.3 | 55.7 ± 0.0 | 9.4 ± 0.3 | gate c=0.348485 (k=0.6) + det a=0.05 + timer a=0.05; gate c=0.359375 (k=0.4) + timer a=0.1; gate c=0.359375 (k=0.4) + timer a=0.1 | 39.8 ± 1.1 | 3.4 ± 0.1 | det a=0.05; det a=0.05; det a=0.05 | 50.0 |
| (RP) replicate gate, then gate + lang_only OR timer | 71.3 ± 2.1 | 9.3 ± 1.1 | 70.2 ± 1.8 | 9.8 ± 0.1 | replicate gate + det a=0.025 + timer a=0.025; replicate gate + det a=0.025 + timer a=0.025; replicate gate + gate c=0.359375 (k=0.4) + timer a=0.01 | never* | never* | none feasible | 50.9 |
| (P) safe_mlp global tau alone | 59.8 ± 1.2 | 7.9 ± 0.4 | 61.7 ± 1.6 | 9.6 ± 0.1 | det a=0.1; det a=0.1; det a=0.1 | 49.9 ± 2.0 | 3.6 ± 0.1 | det a=0.05; det a=0.05; det a=0.05 | 53.7 |
| (P) gate + safe_mlp OR timer | 59.8 ± 1.2 | 7.9 ± 0.4 | 61.7 ± 1.6 | 9.6 ± 0.1 | det a=0.1; det a=0.1; det a=0.1 | 49.9 ± 2.0 | 3.6 ± 0.1 | det a=0.05; det a=0.05; det a=0.05 | 56.6 |
| (RP) replicate gate, then gate + safe_mlp OR timer | 68.5 ± 0.9 | 7.9 ± 0.2 | 69.2 ± 0.7 | 8.1 ± 0.0 | replicate gate + det a=0.02; replicate gate + det a=0.02; replicate gate + det a=0.02 | never* | never* | none feasible | 51.4 |
| (P) safe_lstm global tau alone | 61.4 ± 2.9 | 10.1 ± 0.4 | 65.2 ± 2.5 | 9.7 ± 0.0 | det a=0.1; det a=0.1; det a=0.1 | 54.4 ± 4.3 | 5.1 ± 0.7 | det a=0.05; det a=0.05; det a=0.05 | 53.3 |
| (P) gate + safe_lstm OR timer | 62.7 ± 1.8 | 10.1 ± 0.3 | 65.9 ± 2.1 | 9.8 ± 0.2 | gate c=0.34375 (k=0.8) + det a=0.05; gate c=0.34375 (k=0.8) + det a=0.05; det a=0.1 | 54.4 ± 4.3 | 5.1 ± 0.7 | det a=0.05; det a=0.05; det a=0.05 | 57.6 |
| (RP) replicate gate, then gate + safe_lstm OR timer | 73.0 ± 1.6 | 7.9 ± 0.1 | 73.9 ± 1.0 | 8.1 ± 0.0 | replicate gate + det a=0.02; replicate gate + det a=0.02; replicate gate + det a=0.02 | never* | never* | none feasible | 52.0 |

## libero_object: detail (test %, val-selected; val = LOO val values at the chosen point)

| row | B=10 %: saved | lost | val saved | val lost | params 10 % | B=5 %: saved | lost | params 5 % | AUC20 |
|---|---|---|---|---|---|---|---|---|---|
| (1) task gate | 14.3 | 7.5 | 14.8 | 7.2 | gate c=0.140625 (k=0.8) | 5.7 | 3.9 | gate c=0.151515 (k=0.4) | 12.7 |
| (2) timer | 42.2 | 10.9 | 42.3 | 8.4 | timer a=0.15 | 34.9 | 3.9 | timer a=0.05 | 37.0 |
| (3) gate + timer | 42.2 | 10.9 | 42.3 | 8.4 | timer a=0.15 | 34.9 | 3.9 | timer a=0.05 | 39.7 |
| (4) (3) + STAC-Single task-norm | 66.8 | 11.5 | 66.6 | 9.5 | det a=0.1 | 60.3 | 4.3 | det a=0.05 | 60.9 |
| (5) STAC-Single global tau alone | 65.5 | 10.5 | 65.2 | 9.7 | det a=0.1 | 59.0 | 5.1 | det a=0.05 | 58.0 |
| (6) gate + STAC-Single OR timer | 65.5 | 10.5 | 65.2 | 9.7 | det a=0.1 | 59.0 | 5.1 | det a=0.05 | 59.9 |
| (4e) (3) + stac_energy task-norm | 65.4 | 12.4 | 64.9 | 9.5 | det a=0.1 | 55.6 | 3.7 | det a=0.05 | 58.3 |
| (5e) stac_energy global tau alone | 63.8 | 11.7 | 64.0 | 9.7 | det a=0.1 | 56.5 | 5.1 | det a=0.05 | 54.8 |
| (6e) gate + stac_energy OR timer | 63.8 | 11.7 | 64.0 | 9.7 | det a=0.1 | 56.5 | 5.1 | det a=0.05 | 57.0 |
| (5v) samp_var_cum global tau alone | 51.1 | 11.0 | 51.6 | 9.4 | det a=0.1 | 35.9 | 5.7 | det a=0.05 | 38.4 |
| (6v) gate + samp_var_cum OR timer | 51.1 | 11.0 | 51.6 | 9.4 | det a=0.1 | 35.9 | 5.7 | det a=0.05 | 42.9 |
| (R0) replicate start gate alone | 65.7 | 2.6 | 66.7 | 2.4 | replicate gate | 65.7 | 2.6 | replicate gate | 57.3 |
| (R3) replicate gate, then gate + timer | 80.4 | 12.0 | 81.1 | 9.4 | replicate gate + timer a=0.15 | 74.6 | 3.9 | replicate gate + timer a=0.02 | 68.6 |
| (R6) replicate gate, then gate + STAC-Single OR timer | 85.9 | 11.8 | 85.7 | 9.5 | replicate gate + det a=0.075 + timer a=0.075 | 78.5 | 4.1 | replicate gate + det a=0.005 + timer a=0.005 | 72.7 |
| (R6e) replicate gate, then gate + stac_energy OR timer | 85.8 | 11.6 | 85.5 | 9.7 | replicate gate + det a=0.075 + timer a=0.075 | 77.4 | 4.1 | replicate gate + det a=0.005 + timer a=0.005 | 72.2 |
| (P) full global tau alone | 69.3 ± 0.6 | 9.9 ± 0.3 | 68.5 ± 0.4 | 9.6 ± 0.1 | det a=0.1; det a=0.1; det a=0.1 | 62.8 ± 0.6 | 4.4 ± 0.3 | det a=0.05; det a=0.05; det a=0.05 | 61.9 |
| (P) gate + full OR timer | 69.3 ± 0.6 | 9.9 ± 0.3 | 68.5 ± 0.4 | 9.6 ± 0.1 | det a=0.1; det a=0.1; det a=0.1 | 62.8 ± 0.6 | 4.4 ± 0.3 | det a=0.05; det a=0.05; det a=0.05 | 63.4 |
| (RP) replicate gate, then gate + full OR timer | 86.8 ± 0.1 | 10.3 ± 0.3 | 85.9 ± 0.2 | 9.8 ± 0.2 | replicate gate + det a=0.075 + timer a=0.075; replicate gate + det a=0.075 + timer a=0.075; replicate gate + det a=0.075 + timer a=0.075 | 79.1 ± 1.2 | 3.5 ± 0.2 | replicate gate + det a=0.02; replicate gate + det a=0.005 + timer a=0.005; replicate gate + det a=0.02 | 74.1 |
| (P) feat_only global tau alone | 68.7 ± 0.5 | 11.3 ± 0.4 | 68.0 ± 0.3 | 9.6 ± 0.1 | det a=0.1; det a=0.1; det a=0.1 | 61.1 ± 0.6 | 4.3 ± 0.3 | det a=0.05; det a=0.05; det a=0.05 | 59.4 |
| (P) gate + feat_only OR timer | 68.7 ± 0.5 | 11.3 ± 0.4 | 68.0 ± 0.3 | 9.6 ± 0.1 | det a=0.1; det a=0.1; det a=0.1 | 61.1 ± 0.6 | 4.3 ± 0.3 | det a=0.05; det a=0.05; det a=0.05 | 60.8 |
| (RP) replicate gate, then gate + feat_only OR timer | 86.2 ± 0.9 | 10.1 ± 1.5 | 86.4 ± 1.0 | 9.2 ± 1.0 | replicate gate + det a=0.075 + timer a=0.075; replicate gate + det a=0.05 + timer a=0.05; replicate gate + det a=0.075 + timer a=0.075 | 77.8 ± 0.6 | 4.2 ± 0.2 | replicate gate + det a=0.005 + timer a=0.005; replicate gate + det a=0.02; replicate gate + det a=0.005 + timer a=0.005 | 73.3 |
| (P) lang_only global tau alone | 40.9 ± 2.8 | 8.1 ± 3.4 | 40.7 ± 2.9 | 7.8 ± 2.8 | det a=0.1; det a=0.1; det a=0.05 | 37.6 ± 0.4 | 4.3 ± 0.1 | det a=0.05; det a=0.05; det a=0.05 | 36.1 |
| (P) gate + lang_only OR timer | 43.0 ± 0.1 | 10.1 ± 0.2 | 43.4 ± 0.0 | 9.5 ± 0.1 | gate c=0.15625 (k=0.2) + det a=0.075 + timer a=0.075; gate c=0.15625 (k=0.2) + det a=0.075 + timer a=0.075; gate c=0.15625 (k=0.2) + det a=0.075 + timer a=0.075 | 37.6 ± 0.4 | 4.3 ± 0.1 | det a=0.05; det a=0.05; det a=0.05 | 41.2 |
| (RP) replicate gate, then gate + lang_only OR timer | 80.4 ± 0.0 | 12.0 ± 0.0 | 81.1 ± 0.0 | 9.4 ± 0.0 | replicate gate + timer a=0.15; replicate gate + timer a=0.15; replicate gate + timer a=0.15 | 75.7 ± 1.2 | 4.2 ± 0.3 | replicate gate + det a=0.025 + timer a=0.025; replicate gate + det a=0.005 + timer a=0.005; replicate gate + det a=0.025 + timer a=0.025 | 68.8 |
| (P) safe_mlp global tau alone | 60.4 ± 2.5 | 10.8 ± 1.3 | 59.4 ± 0.8 | 9.6 ± 0.1 | det a=0.1; det a=0.1; det a=0.1 | 49.1 ± 3.7 | 4.5 ± 0.5 | det a=0.05; det a=0.05; det a=0.05 | 51.4 |
| (P) gate + safe_mlp OR timer | 60.4 ± 2.5 | 10.8 ± 1.3 | 59.4 ± 0.8 | 9.6 ± 0.1 | det a=0.1; det a=0.1; det a=0.1 | 49.1 ± 3.7 | 4.5 ± 0.5 | det a=0.05; det a=0.05; det a=0.05 | 53.4 |
| (RP) replicate gate, then gate + safe_mlp OR timer | 82.1 ± 1.3 | 9.3 ± 0.4 | 83.0 ± 0.5 | 9.2 ± 0.3 | replicate gate + det a=0.05 + timer a=0.05; replicate gate + det a=0.05 + timer a=0.05; replicate gate + det a=0.05 + timer a=0.05 | 75.4 ± 0.5 | 3.8 ± 0.3 | replicate gate + det a=0.005 + timer a=0.005; replicate gate + det a=0.005 + timer a=0.005; replicate gate + det a=0.005 + timer a=0.005 | 70.8 |
| (P) safe_lstm global tau alone | 57.1 ± 1.0 | 8.7 ± 0.4 | 56.8 ± 2.4 | 9.5 ± 0.1 | det a=0.1; det a=0.1; det a=0.1 | 51.9 ± 2.4 | 4.0 ± 0.7 | det a=0.05; det a=0.05; det a=0.05 | 52.7 |
| (P) gate + safe_lstm OR timer | 57.1 ± 1.0 | 8.7 ± 0.4 | 56.8 ± 2.4 | 9.5 ± 0.1 | det a=0.1; det a=0.1; det a=0.1 | 51.9 ± 2.4 | 4.0 ± 0.7 | det a=0.05; det a=0.05; det a=0.05 | 55.4 |
| (RP) replicate gate, then gate + safe_lstm OR timer | 83.6 ± 0.2 | 9.1 ± 0.9 | 84.1 ± 1.2 | 9.5 ± 0.1 | replicate gate + det a=0.05 + timer a=0.05; replicate gate + det a=0.05 + timer a=0.05; replicate gate + det a=0.05 + timer a=0.05 | 79.0 ± 0.5 | 4.4 ± 0.3 | replicate gate + det a=0.005 + timer a=0.005; replicate gate + det a=0.005 + timer a=0.005; replicate gate + det a=0.02 | 71.7 |

## Paired bootstrap of differences (rule 1 - rule 2; selected parameters fixed)

Δ saved / Δ lost in percentage points; the two rules are NOT at the same realised loss, read Δ saved with Δ lost. 95 % percentile intervals; `group` = twin-group (initial state) resampling within outcome pattern, `task` = task-cluster. An infeasible rule (never*) counts as 0 / 0.

### Budget 10%

| setting | pair | rules | Δ saved | group | task | Δ lost | group | task |
|---|---|---|---|---|---|---|---|---|
| all40 | (6)-(3) | gate+stac_cumsum_global OR timer - gate+timer | +9.9 | [+6.6, +13.1] | [-3.1, +25.4] | -0.7 | [-1.8, +0.4] | [-5.8, +3.3] |
| all40 | (4)-(3) | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +9.4 | [+6.9, +11.8] | [+1.2, +20.7] | -0.6 | [-1.5, +0.3] | [-5.1, +2.4] |
| all40 | (5)-(3) | stac_cumsum_global - gate+timer | -1.5 | [-6.2, +2.7] | [-18.6, +23.0] | +0.3 | [-1.2, +1.9] | [-6.3, +5.8] |
| all40 | (6e)-(3) | gate+stac_energy_global OR timer - gate+timer | +7.8 | [+5.7, +9.9] | [+1.1, +17.5] | -0.9 | [-1.7, -0.1] | [-4.8, +1.7] |
| all40 | (4e)-(3) | gate+stac_energy_tasknorm_global OR timer - gate+timer | +8.4 | [+6.0, +10.8] | [+0.1, +19.4] | -0.8 | [-1.7, +0.1] | [-5.3, +2.1] |
| all40 | (5e)-(3) | stac_energy_global - gate+timer | -5.2 | [-9.6, -1.1] | [-21.5, +18.6] | +0.2 | [-1.2, +1.5] | [-5.7, +5.2] |
| all40 | (R0)-(3) | rep_gate - gate+timer | +2.5 | [-1.6, +6.6] | [-10.6, +21.2] | -2.2 | [-3.5, -0.9] | [-8.1, +2.6] |
| all40 | (R3)-(3) | rep+gate+timer - gate+timer | +9.8 | [+5.9, +13.7] | [-4.3, +28.5] | -0.2 | [-1.4, +0.9] | [-6.0, +4.2] |
| all40 | (R6)-(6) | rep+gate+stac_cumsum_global OR timer - gate+stac_cumsum_global OR timer | +5.0 | [+2.6, +7.6] | [-4.1, +15.5] | -0.1 | [-1.1, +1.0] | [-4.2, +3.2] |
| all40 | (R6)-(R3) | rep+gate+stac_cumsum_global OR timer - rep+gate+timer | +5.1 | [+3.7, +6.6] | [+0.8, +9.1] | -0.7 | [-1.3, +0.0] | [-2.4, +0.6] |
| all40 | (g+full|T)-(6) | gate+full_global OR timer - gate+stac_cumsum_global OR timer | +2.6 | [+1.1, +4.2] | [-2.5, +9.5] | +0.0 | [-0.7, +0.7] | [-2.1, +2.6] |
| all40 | (full)-(5) | full_global - stac_cumsum_global | +8.0 | [+6.6, +9.4] | [+3.2, +12.0] | -0.7 | [-1.7, +0.3] | [-3.4, +2.1] |
| all40 | (R+full)-(R6) | rep+gate+full_global OR timer - rep+gate+stac_cumsum_global OR timer | +1.8 | [+0.9, +2.6] | [+0.3, +3.8] | +0.3 | [-0.1, +0.8] | [-0.2, +0.9] |
| all40 | (g+feat_only|T)-(6) | gate+feat_only_global OR timer - gate+stac_cumsum_global OR timer | +2.2 | [+1.3, +3.1] | [+0.2, +4.6] | -0.1 | [-0.7, +0.5] | [-1.3, +0.9] |
| all40 | (feat_only)-(5) | feat_only_global - stac_cumsum_global | +4.8 | [+3.7, +5.9] | [+1.6, +7.5] | -0.4 | [-1.2, +0.5] | [-2.5, +1.8] |
| all40 | (R+feat_only)-(R6) | rep+gate+feat_only_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.3 | [-0.6, +1.1] | [-0.9, +1.8] | +0.2 | [-0.2, +0.5] | [-0.4, +0.7] |
| all40 | (g+lang_only|T)-(6) | gate+lang_only_global OR timer - gate+stac_cumsum_global OR timer | -7.9 | [-10.7, -5.0] | [-20.6, +4.7] | -0.1 | [-1.0, +0.7] | [-2.8, +3.5] |
| all40 | (lang_only)-(5) | lang_only_global - stac_cumsum_global | -15.6 | [-17.8, -13.3] | [-24.3, -5.7] | -2.2 | [-3.2, -1.1] | [-5.1, +0.8] |
| all40 | (R+lang_only)-(R6) | rep+gate+lang_only_global OR timer - rep+gate+stac_cumsum_global OR timer | -3.6 | [-4.7, -2.5] | [-6.0, -1.3] | +0.1 | [-0.3, +0.5] | [-0.5, +0.6] |
| all40 | (g+safe_mlp|T)-(6) | gate+safe_mlp_global OR timer - gate+stac_cumsum_global OR timer | -4.9 | [-6.9, -2.8] | [-12.6, +2.6] | -0.3 | [-1.0, +0.5] | [-2.4, +2.5] |
| all40 | (safe_mlp)-(5) | safe_mlp_global - stac_cumsum_global | +0.8 | [-1.6, +3.3] | [-9.6, +9.6] | -0.7 | [-2.0, +0.7] | [-4.4, +3.4] |
| all40 | (R+safe_mlp)-(R6) | rep+gate+safe_mlp_global OR timer - rep+gate+stac_cumsum_global OR timer | -3.2 | [-4.5, -1.9] | [-7.4, -0.0] | +0.4 | [-0.2, +0.9] | [-0.8, +2.1] |
| all40 | (g+safe_lstm|T)-(6) | gate+safe_lstm_global OR timer - gate+stac_cumsum_global OR timer | +1.0 | [-1.0, +3.2] | [-5.0, +8.7] | +0.6 | [-0.4, +1.5] | [-2.0, +3.6] |
| all40 | (safe_lstm)-(5) | safe_lstm_global - stac_cumsum_global | +8.8 | [+6.2, +11.4] | [-2.6, +17.4] | -0.9 | [-2.3, +0.5] | [-4.5, +3.1] |
| all40 | (R+safe_lstm)-(R6) | rep+gate+safe_lstm_global OR timer - rep+gate+stac_cumsum_global OR timer | +1.6 | [+0.5, +2.8] | [-0.5, +3.8] | +0.5 | [+0.0, +1.0] | [-0.3, +1.5] |
| all40 | (full)-(feat_only) | full_global - feat_only_global | +3.2 | [+2.2, +4.3] | [-0.1, +6.3] | -0.3 | [-1.0, +0.4] | [-1.6, +1.0] |
| libero_10 | (6)-(3) | gate+stac_cumsum_global OR timer - gate+timer | +19.5 | [+14.6, +24.4] | [-3.5, +38.9] | -0.6 | [-3.9, +2.5] | [-15.3, +9.0] |
| libero_10 | (4)-(3) | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +16.1 | [+11.1, +20.8] | [-7.0, +36.0] | -0.9 | [-4.1, +2.2] | [-15.9, +8.0] |
| libero_10 | (5)-(3) | stac_cumsum_global - gate+timer | +19.5 | [+14.6, +24.4] | [-3.5, +38.9] | -0.6 | [-3.9, +2.5] | [-15.3, +9.0] |
| libero_10 | (6e)-(3) | gate+stac_energy_global OR timer - gate+timer | +17.0 | [+12.1, +21.6] | [-6.6, +36.7] | -0.9 | [-3.9, +2.0] | [-14.4, +7.7] |
| libero_10 | (4e)-(3) | gate+stac_energy_tasknorm_global OR timer - gate+timer | +15.0 | [+10.1, +19.8] | [-8.5, +35.2] | -0.6 | [-3.5, +2.5] | [-15.4, +8.0] |
| libero_10 | (5e)-(3) | stac_energy_global - gate+timer | +17.0 | [+12.1, +21.6] | [-6.6, +36.7] | -0.9 | [-3.9, +2.0] | [-14.4, +7.7] |
| libero_10 | (R0)-(3) (1 never*) | rep_gate - gate+timer | -30.5 | [-35.9, -25.3] | [-59.9, -8.0] | -8.7 | [-11.3, -6.2] | [-23.6, -2.5] |
| libero_10 | (R3)-(3) (1 never*) | rep+gate+timer - gate+timer | -30.5 | [-35.9, -25.3] | [-59.9, -8.0] | -8.7 | [-11.3, -6.2] | [-23.6, -2.5] |
| libero_10 | (R6)-(6) (1 never*) | rep+gate+stac_cumsum_global OR timer - gate+stac_cumsum_global OR timer | -50.1 | [-53.1, -47.2] | [-60.2, -39.8] | -8.1 | [-10.3, -6.2] | [-12.3, -4.6] |
| libero_10 | (R6)-(R3) (1 never*) (2 never*) | rep+gate+stac_cumsum_global OR timer - rep+gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_10 | (g+full|T)-(6) | gate+full_global OR timer - gate+stac_cumsum_global OR timer | +5.6 | [+3.8, +7.6] | [+1.4, +8.4] | +1.8 | [-0.1, +3.9] | [-1.8, +6.1] |
| libero_10 | (full)-(5) | full_global - stac_cumsum_global | +5.6 | [+3.8, +7.6] | [+1.4, +8.4] | +1.8 | [-0.1, +3.9] | [-1.8, +6.1] |
| libero_10 | (R+full)-(R6) (1 never*) (2 never*) | rep+gate+full_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_10 | (g+feat_only|T)-(6) | gate+feat_only_global OR timer - gate+stac_cumsum_global OR timer | +5.0 | [+3.1, +6.9] | [+0.8, +8.0] | +1.1 | [-0.6, +2.8] | [-1.5, +3.9] |
| libero_10 | (feat_only)-(5) | feat_only_global - stac_cumsum_global | +5.0 | [+3.1, +6.9] | [+0.8, +8.0] | +1.1 | [-0.6, +2.8] | [-1.5, +3.9] |
| libero_10 | (R+feat_only)-(R6) (1 never*) (2 never*) | rep+gate+feat_only_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_10 | (g+lang_only|T)-(6) | gate+lang_only_global OR timer - gate+stac_cumsum_global OR timer | -16.1 | [-20.5, -11.8] | [-31.8, -1.3] | +0.0 | [-2.8, +3.1] | [-7.4, +12.2] |
| libero_10 | (lang_only)-(5) | lang_only_global - stac_cumsum_global | -17.1 | [-20.2, -14.0] | [-27.5, -7.4] | -0.1 | [-2.1, +1.9] | [-3.8, +4.1] |
| libero_10 | (R+lang_only)-(R6) (1 never*) (2 never*) | rep+gate+lang_only_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_10 | (g+safe_mlp|T)-(6) | gate+safe_mlp_global OR timer - gate+stac_cumsum_global OR timer | -10.1 | [-13.8, -6.6] | [-23.5, +1.2] | +1.8 | [-1.0, +4.7] | [-6.4, +15.1] |
| libero_10 | (safe_mlp)-(5) | safe_mlp_global - stac_cumsum_global | -10.1 | [-13.8, -6.6] | [-23.5, +1.2] | +1.8 | [-1.0, +4.7] | [-6.4, +15.1] |
| libero_10 | (R+safe_mlp)-(R6) (1 never*) (2 never*) | rep+gate+safe_mlp_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_10 | (g+safe_lstm|T)-(6) | gate+safe_lstm_global OR timer - gate+stac_cumsum_global OR timer | +4.7 | [+1.5, +7.8] | [-4.6, +11.1] | +1.2 | [-1.5, +3.8] | [-4.1, +8.7] |
| libero_10 | (safe_lstm)-(5) | safe_lstm_global - stac_cumsum_global | +4.7 | [+1.5, +7.8] | [-4.6, +11.1] | +1.2 | [-1.5, +3.8] | [-4.1, +8.7] |
| libero_10 | (R+safe_lstm)-(R6) (1 never*) (2 never*) | rep+gate+safe_lstm_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_10 | (full)-(feat_only) | full_global - feat_only_global | +0.7 | [-0.8, +2.0] | [-1.4, +2.8] | +0.7 | [-0.6, +2.2] | [-1.1, +2.7] |
| libero_spatial | (6)-(3) | gate+stac_cumsum_global OR timer - gate+timer | +5.5 | [+3.1, +8.0] | [+1.1, +13.8] | +0.1 | [-1.4, +1.7] | [-2.4, +2.0] |
| libero_spatial | (4)-(3) | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +5.8 | [+3.4, +8.3] | [+1.1, +14.8] | +1.4 | [-0.3, +3.1] | [-1.7, +3.6] |
| libero_spatial | (5)-(3) | stac_cumsum_global - gate+timer | -9.7 | [-13.7, -5.2] | [-19.9, +12.2] | +0.9 | [-1.9, +3.6] | [-6.7, +6.2] |
| libero_spatial | (6e)-(3) | gate+stac_energy_global OR timer - gate+timer | +4.6 | [+2.4, +6.9] | [+0.6, +12.2] | +0.5 | [-1.0, +2.0] | [-2.4, +2.9] |
| libero_spatial | (4e)-(3) | gate+stac_energy_tasknorm_global OR timer - gate+timer | +4.8 | [+2.6, +7.1] | [+0.9, +12.4] | +0.6 | [-1.0, +2.3] | [-1.9, +2.6] |
| libero_spatial | (5e)-(3) | stac_energy_global - gate+timer | -11.4 | [-15.4, -7.1] | [-21.9, +10.9] | -0.5 | [-3.3, +2.2] | [-11.7, +5.8] |
| libero_spatial | (R0)-(3) | rep_gate - gate+timer | -5.1 | [-9.7, -0.3] | [-11.7, -0.6] | -1.8 | [-4.5, +0.6] | [-10.6, +3.3] |
| libero_spatial | (R3)-(3) | rep+gate+timer - gate+timer | -2.8 | [-7.4, +1.8] | [-11.5, +0.6] | -1.8 | [-4.5, +0.6] | [-10.6, +3.3] |
| libero_spatial | (R6)-(6) | rep+gate+stac_cumsum_global OR timer - gate+stac_cumsum_global OR timer | -8.3 | [-12.1, -4.1] | [-22.3, -2.1] | -1.9 | [-4.6, +0.5] | [-11.6, +4.3] |
| libero_spatial | (R6)-(R3) | rep+gate+stac_cumsum_global OR timer - rep+gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_spatial | (g+full|T)-(6) | gate+full_global OR timer - gate+stac_cumsum_global OR timer | +0.3 | [-0.8, +1.3] | [-1.7, +1.7] | +0.0 | [-1.2, +1.3] | [-1.6, +2.0] |
| libero_spatial | (full)-(5) | full_global - stac_cumsum_global | +10.6 | [+8.7, +12.4] | [-0.4, +15.8] | -1.6 | [-3.6, +0.3] | [-5.1, +2.8] |
| libero_spatial | (R+full)-(R6) | rep+gate+full_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [-0.0, +0.0] | +0.0 | [+0.0, +0.0] | [-0.0, +0.0] |
| libero_spatial | (g+feat_only|T)-(6) | gate+feat_only_global OR timer - gate+stac_cumsum_global OR timer | +0.7 | [-0.1, +1.7] | [+0.1, +2.4] | -0.8 | [-2.0, +0.2] | [-1.9, +0.3] |
| libero_spatial | (feat_only)-(5) | feat_only_global - stac_cumsum_global | +1.7 | [+0.6, +3.1] | [+0.7, +3.2] | -2.7 | [-4.2, -1.2] | [-5.1, -0.4] |
| libero_spatial | (R+feat_only)-(R6) | rep+gate+feat_only_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [-0.0, +0.0] | +0.0 | [+0.0, +0.0] | [-0.0, +0.0] |
| libero_spatial | (g+lang_only|T)-(6) | gate+lang_only_global OR timer - gate+stac_cumsum_global OR timer | -5.5 | [-8.0, -3.1] | [-13.8, -1.1] | -0.1 | [-1.7, +1.4] | [-2.0, +2.4] |
| libero_spatial | (lang_only)-(5) | lang_only_global - stac_cumsum_global | -0.8 | [-4.9, +3.0] | [-23.0, +13.6] | -5.6 | [-7.8, -3.4] | [-8.3, -2.8] |
| libero_spatial | (R+lang_only)-(R6) | rep+gate+lang_only_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [-0.0, +0.0] | +0.0 | [+0.0, +0.0] | [-0.0, +0.0] |
| libero_spatial | (g+safe_mlp|T)-(6) | gate+safe_mlp_global OR timer - gate+stac_cumsum_global OR timer | -4.6 | [-6.5, -2.9] | [-10.3, -1.4] | +0.4 | [-1.4, +2.2] | [-3.0, +3.7] |
| libero_spatial | (safe_mlp)-(5) | safe_mlp_global - stac_cumsum_global | +0.5 | [-2.1, +2.9] | [-12.0, +4.8] | -2.0 | [-5.1, +1.0] | [-5.9, +2.5] |
| libero_spatial | (R+safe_mlp)-(R6) | rep+gate+safe_mlp_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [-0.0, +0.0] | +0.0 | [+0.0, +0.0] | [-0.0, +0.0] |
| libero_spatial | (g+safe_lstm|T)-(6) | gate+safe_lstm_global OR timer - gate+stac_cumsum_global OR timer | -1.9 | [-4.4, +0.5] | [-9.9, +1.0] | +1.2 | [-0.8, +3.3] | [-2.2, +5.4] |
| libero_spatial | (safe_lstm)-(5) | safe_lstm_global - stac_cumsum_global | +10.2 | [+6.7, +13.6] | [-12.3, +18.1] | -0.6 | [-3.7, +2.5] | [-6.6, +7.3] |
| libero_spatial | (R+safe_lstm)-(R6) | rep+gate+safe_lstm_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [-0.0, +0.0] | +0.0 | [+0.0, +0.0] | [-0.0, +0.0] |
| libero_spatial | (full)-(feat_only) | full_global - feat_only_global | +8.9 | [+6.9, +10.6] | [-2.3, +14.2] | +1.1 | [-0.5, +2.7] | [-1.2, +4.1] |
| libero_goal | (6)-(3) | gate+stac_cumsum_global OR timer - gate+timer | +14.7 | [+9.8, +19.7] | [+3.3, +30.9] | -2.2 | [-4.2, -0.2] | [-9.3, +2.2] |
| libero_goal | (4)-(3) | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +12.4 | [+8.8, +16.3] | [+4.7, +24.5] | -0.9 | [-2.1, +0.2] | [-2.5, +0.6] |
| libero_goal | (5)-(3) | stac_cumsum_global - gate+timer | +14.3 | [+9.2, +19.5] | [+2.6, +31.4] | -0.9 | [-3.2, +1.4] | [-8.9, +5.0] |
| libero_goal | (6e)-(3) | gate+stac_energy_global OR timer - gate+timer | +12.3 | [+7.2, +17.5] | [-0.1, +30.7] | -1.4 | [-3.8, +0.9] | [-9.7, +6.1] |
| libero_goal | (4e)-(3) | gate+stac_energy_tasknorm_global OR timer - gate+timer | +9.6 | [+6.0, +13.5] | [+1.9, +18.1] | -0.7 | [-2.2, +0.8] | [-3.0, +2.4] |
| libero_goal | (5e)-(3) | stac_energy_global - gate+timer | +12.3 | [+7.2, +17.5] | [-0.1, +30.7] | -1.4 | [-3.8, +0.9] | [-9.7, +6.1] |
| libero_goal | (R0)-(3) | rep_gate - gate+timer | +1.2 | [-3.7, +5.9] | [-24.0, +22.4] | -3.0 | [-5.4, -0.7] | [-9.8, +2.9] |
| libero_goal | (R3)-(3) | rep+gate+timer - gate+timer | +16.1 | [+11.5, +20.8] | [+1.7, +29.9] | +0.9 | [-0.7, +2.5] | [-2.8, +5.1] |
| libero_goal | (R6)-(6) | rep+gate+stac_cumsum_global OR timer - gate+stac_cumsum_global OR timer | +3.7 | [+0.8, +6.9] | [-7.8, +11.4] | +0.2 | [-1.6, +1.9] | [-3.6, +4.7] |
| libero_goal | (R6)-(R3) | rep+gate+stac_cumsum_global OR timer - rep+gate+timer | +2.2 | [-1.3, +5.7] | [-2.4, +7.6] | -2.9 | [-4.8, -1.1] | [-8.8, +0.7] |
| libero_goal | (g+full|T)-(6) | gate+full_global OR timer - gate+stac_cumsum_global OR timer | +2.2 | [-0.5, +4.6] | [-4.9, +5.9] | +2.8 | [+1.0, +4.6] | [-2.1, +9.0] |
| libero_goal | (full)-(5) | full_global - stac_cumsum_global | +2.6 | [-0.4, +5.4] | [-4.1, +6.5] | +1.6 | [-0.1, +3.2] | [-3.2, +7.3] |
| libero_goal | (R+full)-(R6) | rep+gate+full_global OR timer - rep+gate+stac_cumsum_global OR timer | +8.6 | [+6.8, +10.6] | [+5.3, +13.3] | +1.4 | [+0.6, +2.3] | [+0.6, +2.0] |
| libero_goal | (g+feat_only|T)-(6) | gate+feat_only_global OR timer - gate+stac_cumsum_global OR timer | +2.5 | [+0.5, +4.4] | [-2.6, +4.5] | +0.8 | [-0.8, +2.4] | [-1.7, +3.7] |
| libero_goal | (feat_only)-(5) | feat_only_global - stac_cumsum_global | +2.9 | [+0.5, +5.4] | [-1.4, +4.8] | -0.4 | [-1.8, +0.9] | [-2.3, +1.4] |
| libero_goal | (R+feat_only)-(R6) | rep+gate+feat_only_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.5 | [-1.5, +2.5] | [-2.0, +4.0] | +1.4 | [+0.7, +2.3] | [+0.1, +3.5] |
| libero_goal | (g+lang_only|T)-(6) | gate+lang_only_global OR timer - gate+stac_cumsum_global OR timer | -14.3 | [-19.3, -9.2] | [-31.7, -1.8] | +2.0 | [+0.1, +4.0] | [-2.7, +10.0] |
| libero_goal | (lang_only)-(5) | lang_only_global - stac_cumsum_global | -18.5 | [-22.6, -14.3] | [-31.4, -10.2] | -1.4 | [-3.1, +0.2] | [-4.7, +1.8] |
| libero_goal | (R+lang_only)-(R6) | rep+gate+lang_only_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.1 | [-2.5, +2.8] | [-5.0, +5.4] | +1.6 | [+0.7, +2.6] | [+0.1, +3.6] |
| libero_goal | (g+safe_mlp|T)-(6) | gate+safe_mlp_global OR timer - gate+stac_cumsum_global OR timer | -7.7 | [-11.7, -4.0] | [-16.9, -2.8] | +0.4 | [-1.9, +2.9] | [-4.8, +6.2] |
| libero_goal | (safe_mlp)-(5) | safe_mlp_global - stac_cumsum_global | -7.3 | [-11.5, -3.2] | [-16.0, -2.3] | -0.8 | [-3.2, +1.6] | [-5.9, +4.3] |
| libero_goal | (R+safe_mlp)-(R6) | rep+gate+safe_mlp_global OR timer - rep+gate+stac_cumsum_global OR timer | -2.7 | [-5.2, -0.2] | [-7.4, +0.6] | +0.3 | [-0.6, +1.1] | [-0.6, +1.4] |
| libero_goal | (g+safe_lstm|T)-(6) | gate+safe_lstm_global OR timer - gate+stac_cumsum_global OR timer | -4.8 | [-9.7, -0.5] | [-17.8, +5.5] | +2.7 | [-0.2, +5.5] | [-4.9, +14.6] |
| libero_goal | (safe_lstm)-(5) | safe_lstm_global - stac_cumsum_global | -5.8 | [-10.3, -1.1] | [-14.1, -1.5] | +1.4 | [-1.3, +4.1] | [-4.1, +8.3] |
| libero_goal | (R+safe_lstm)-(R6) | rep+gate+safe_lstm_global OR timer - rep+gate+stac_cumsum_global OR timer | +1.8 | [-0.8, +4.4] | [-0.9, +4.6] | +0.2 | [-0.5, +1.0] | [-0.6, +1.1] |
| libero_goal | (full)-(feat_only) | full_global - feat_only_global | -0.2 | [-2.7, +1.9] | [-4.2, +2.5] | +2.0 | [+0.6, +3.4] | [-1.4, +6.5] |
| libero_object | (6)-(3) | gate+stac_cumsum_global OR timer - gate+timer | +23.2 | [+19.8, +26.0] | [+17.9, +28.0] | -0.3 | [-2.4, +1.6] | [-4.8, +4.6] |
| libero_object | (4)-(3) | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +24.5 | [+21.2, +27.2] | [+19.4, +28.9] | +0.6 | [-1.5, +2.7] | [-3.6, +5.0] |
| libero_object | (5)-(3) | stac_cumsum_global - gate+timer | +23.2 | [+19.8, +26.0] | [+17.9, +28.0] | -0.3 | [-2.4, +1.6] | [-4.8, +4.6] |
| libero_object | (6e)-(3) | gate+stac_energy_global OR timer - gate+timer | +21.6 | [+18.4, +24.3] | [+16.3, +26.4] | +0.9 | [-1.2, +2.9] | [-3.9, +6.2] |
| libero_object | (4e)-(3) | gate+stac_energy_tasknorm_global OR timer - gate+timer | +23.2 | [+20.2, +25.7] | [+18.2, +27.4] | +1.5 | [-0.5, +3.7] | [-2.1, +5.5] |
| libero_object | (5e)-(3) | stac_energy_global - gate+timer | +21.6 | [+18.4, +24.3] | [+16.3, +26.4] | +0.9 | [-1.2, +2.9] | [-3.9, +6.2] |
| libero_object | (R0)-(3) | rep_gate - gate+timer | +23.5 | [+21.5, +25.3] | [+4.7, +37.4] | -8.3 | [-10.8, -5.9] | [-10.6, -5.6] |
| libero_object | (R3)-(3) | rep+gate+timer - gate+timer | +38.2 | [+36.4, +39.8] | [+27.5, +46.7] | +1.2 | [+0.6, +1.7] | [+0.4, +1.9] |
| libero_object | (R6)-(6) | rep+gate+stac_cumsum_global OR timer - gate+stac_cumsum_global OR timer | +20.5 | [+18.9, +22.6] | [+14.6, +24.3] | +1.3 | [+0.3, +2.3] | [+0.1, +2.4] |
| libero_object | (R6)-(R3) | rep+gate+stac_cumsum_global OR timer - rep+gate+timer | +5.5 | [+3.9, +7.0] | [+2.8, +9.4] | -0.2 | [-2.2, +1.7] | [-4.3, +4.3] |
| libero_object | (g+full|T)-(6) | gate+full_global OR timer - gate+stac_cumsum_global OR timer | +3.9 | [+1.7, +5.9] | [-0.1, +6.7] | -0.6 | [-2.5, +1.1] | [-4.7, +2.7] |
| libero_object | (full)-(5) | full_global - stac_cumsum_global | +3.9 | [+1.7, +5.9] | [-0.1, +6.7] | -0.6 | [-2.5, +1.1] | [-4.7, +2.7] |
| libero_object | (R+full)-(R6) | rep+gate+full_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.8 | [+0.2, +1.5] | [+0.2, +1.4] | -1.5 | [-3.1, -0.0] | [-4.7, +1.0] |
| libero_object | (g+feat_only|T)-(6) | gate+feat_only_global OR timer - gate+stac_cumsum_global OR timer | +3.2 | [+1.9, +4.8] | [+2.2, +4.0] | +0.8 | [-0.8, +2.3] | [-1.2, +3.0] |
| libero_object | (feat_only)-(5) | feat_only_global - stac_cumsum_global | +3.2 | [+1.9, +4.8] | [+2.2, +4.0] | +0.8 | [-0.8, +2.3] | [-1.2, +3.0] |
| libero_object | (R+feat_only)-(R6) | rep+gate+feat_only_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.3 | [-0.3, +0.9] | [-0.4, +0.9] | -1.7 | [-3.2, -0.4] | [-3.8, -0.0] |
| libero_object | (g+lang_only|T)-(6) | gate+lang_only_global OR timer - gate+stac_cumsum_global OR timer | -22.5 | [-26.2, -17.6] | [-27.0, -18.9] | -0.5 | [-2.8, +1.9] | [-6.7, +6.9] |
| libero_object | (lang_only)-(5) | lang_only_global - stac_cumsum_global | -24.6 | [-27.3, -21.3] | [-28.1, -20.2] | -2.4 | [-4.4, -0.4] | [-7.6, +2.5] |
| libero_object | (R+lang_only)-(R6) | rep+gate+lang_only_global OR timer - rep+gate+stac_cumsum_global OR timer | -5.5 | [-7.0, -3.9] | [-9.4, -2.8] | +0.2 | [-1.7, +2.2] | [-4.3, +4.3] |
| libero_object | (g+safe_mlp|T)-(6) | gate+safe_mlp_global OR timer - gate+stac_cumsum_global OR timer | -5.0 | [-12.3, +2.0] | [-14.3, +2.7] | +0.3 | [-2.5, +3.2] | [-5.8, +6.6] |
| libero_object | (safe_mlp)-(5) | safe_mlp_global - stac_cumsum_global | -5.0 | [-12.3, +2.0] | [-14.3, +2.7] | +0.3 | [-2.5, +3.2] | [-5.8, +6.6] |
| libero_object | (R+safe_mlp)-(R6) | rep+gate+safe_mlp_global OR timer - rep+gate+stac_cumsum_global OR timer | -3.9 | [-5.6, -1.8] | [-7.1, -1.6] | -2.5 | [-4.9, -0.3] | [-7.0, +2.3] |
| libero_object | (g+safe_lstm|T)-(6) | gate+safe_lstm_global OR timer - gate+stac_cumsum_global OR timer | -8.3 | [-17.5, +0.1] | [-19.0, +2.8] | -1.8 | [-5.1, +1.3] | [-9.3, +6.4] |
| libero_object | (safe_lstm)-(5) | safe_lstm_global - stac_cumsum_global | -8.3 | [-17.5, +0.1] | [-19.0, +2.8] | -1.8 | [-5.1, +1.3] | [-9.3, +6.4] |
| libero_object | (R+safe_lstm)-(R6) | rep+gate+safe_lstm_global OR timer - rep+gate+stac_cumsum_global OR timer | -2.3 | [-4.7, +0.6] | [-5.8, +0.1] | -2.7 | [-5.3, -0.3] | [-7.8, +2.4] |
| libero_object | (full)-(feat_only) | full_global - feat_only_global | +0.6 | [-1.4, +2.4] | [-2.9, +3.2] | -1.4 | [-3.2, +0.2] | [-5.8, +2.5] |

### Budget 5%

| setting | pair | rules | Δ saved | group | task | Δ lost | group | task |
|---|---|---|---|---|---|---|---|---|
| all40 | (6)-(3) | gate+stac_cumsum_global OR timer - gate+timer | +12.8 | [+9.6, +16.0] | [+2.8, +24.5] | -0.4 | [-1.0, +0.3] | [-2.0, +0.9] |
| all40 | (4)-(3) | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +8.8 | [+5.8, +11.8] | [-1.9, +19.8] | -0.3 | [-0.9, +0.2] | [-2.0, +0.8] |
| all40 | (5)-(3) | stac_cumsum_global - gate+timer | +10.0 | [+5.3, +14.7] | [-10.2, +32.7] | -0.2 | [-1.3, +0.8] | [-4.4, +2.8] |
| all40 | (6e)-(3) | gate+stac_energy_global OR timer - gate+timer | +10.9 | [+7.8, +13.9] | [+1.3, +22.1] | -0.2 | [-0.9, +0.3] | [-1.6, +1.0] |
| all40 | (4e)-(3) | gate+stac_energy_tasknorm_global OR timer - gate+timer | +7.0 | [+4.1, +9.7] | [-3.4, +16.8] | -0.4 | [-1.0, +0.2] | [-2.0, +0.7] |
| all40 | (5e)-(3) | stac_energy_global - gate+timer | +5.7 | [+1.2, +10.3] | [-14.4, +28.5] | -0.6 | [-1.6, +0.5] | [-4.6, +2.3] |
| all40 | (R0)-(3) (1 never*) | rep_gate - gate+timer | -42.4 | [-46.7, -37.9] | [-62.8, -18.2] | -4.6 | [-5.6, -3.8] | [-9.4, -1.5] |
| all40 | (R3)-(3) (1 never*) | rep+gate+timer - gate+timer | -42.4 | [-46.7, -37.9] | [-62.8, -18.2] | -4.6 | [-5.6, -3.8] | [-9.4, -1.5] |
| all40 | (R6)-(6) (1 never*) | rep+gate+stac_cumsum_global OR timer - gate+stac_cumsum_global OR timer | -55.2 | [-58.4, -51.9] | [-70.9, -36.2] | -4.3 | [-5.1, -3.4] | [-8.8, -1.2] |
| all40 | (R6)-(R3) (1 never*) (2 never*) | rep+gate+stac_cumsum_global OR timer - rep+gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| all40 | (g+full|T)-(6) | gate+full_global OR timer - gate+stac_cumsum_global OR timer | +4.7 | [+2.7, +6.9] | [-4.4, +14.9] | +0.3 | [-0.4, +1.0] | [-2.2, +2.1] |
| all40 | (full)-(5) | full_global - stac_cumsum_global | +7.2 | [+5.7, +8.7] | [+2.5, +13.2] | +0.1 | [-0.5, +0.7] | [-0.9, +1.0] |
| all40 | (R+full)-(R6) (1 never*) (2 never*) | rep+gate+full_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| all40 | (g+feat_only|T)-(6) | gate+feat_only_global OR timer - gate+stac_cumsum_global OR timer | +3.8 | [+1.3, +6.6] | [-8.8, +18.4] | +0.7 | [-0.2, +1.6] | [-2.9, +3.3] |
| all40 | (feat_only)-(5) | feat_only_global - stac_cumsum_global | +5.6 | [+4.3, +7.0] | [+2.1, +9.5] | +0.5 | [-0.0, +1.1] | [-0.5, +1.4] |
| all40 | (R+feat_only)-(R6) (1 never*) (2 never*) | rep+gate+feat_only_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| all40 | (g+lang_only|T)-(6) | gate+lang_only_global OR timer - gate+stac_cumsum_global OR timer | -10.6 | [-12.6, -8.6] | [-17.6, -4.7] | +0.2 | [-0.3, +0.6] | [-0.6, +0.8] |
| all40 | (lang_only)-(5) | lang_only_global - stac_cumsum_global | -12.7 | [-15.0, -10.1] | [-22.7, -0.3] | +0.0 | [-0.6, +0.7] | [-1.2, +1.2] |
| all40 | (R+lang_only)-(R6) (1 never*) (2 never*) | rep+gate+lang_only_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| all40 | (g+safe_mlp|T)-(6) | gate+safe_mlp_global OR timer - gate+stac_cumsum_global OR timer | -9.0 | [-11.2, -6.9] | [-18.5, -1.4] | +0.5 | [-0.1, +1.1] | [-1.2, +3.5] |
| all40 | (safe_mlp)-(5) | safe_mlp_global - stac_cumsum_global | -13.1 | [-15.5, -10.5] | [-23.7, -3.4] | -0.5 | [-1.3, +0.4] | [-2.8, +2.7] |
| all40 | (R+safe_mlp)-(R6) (1 never*) (2 never*) | rep+gate+safe_mlp_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| all40 | (g+safe_lstm|T)-(6) | gate+safe_lstm_global OR timer - gate+stac_cumsum_global OR timer | +4.8 | [+3.0, +6.8] | [-0.4, +11.2] | +0.5 | [-0.1, +1.0] | [-0.6, +1.8] |
| all40 | (safe_lstm)-(5) | safe_lstm_global - stac_cumsum_global | +6.5 | [+4.2, +9.0] | [-2.6, +14.0] | +0.4 | [-0.5, +1.2] | [-1.4, +2.5] |
| all40 | (R+safe_lstm)-(R6) (1 never*) (2 never*) | rep+gate+safe_lstm_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| all40 | (full)-(feat_only) | full_global - feat_only_global | +1.5 | [+0.6, +2.5] | [-1.2, +4.7] | -0.4 | [-0.9, +0.1] | [-1.1, +0.3] |
| libero_10 | (6)-(3) | gate+stac_cumsum_global OR timer - gate+timer | +20.8 | [+16.7, +24.7] | [+8.8, +31.5] | -0.6 | [-2.8, +1.5] | [-3.9, +2.0] |
| libero_10 | (4)-(3) | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +17.5 | [+13.5, +21.4] | [+7.3, +27.5] | -0.6 | [-2.6, +1.3] | [-4.3, +2.5] |
| libero_10 | (5)-(3) | stac_cumsum_global - gate+timer | +20.8 | [+16.7, +24.7] | [+8.8, +31.5] | -0.6 | [-2.8, +1.5] | [-3.9, +2.0] |
| libero_10 | (6e)-(3) | gate+stac_energy_global OR timer - gate+timer | +19.2 | [+15.4, +22.9] | [+8.0, +29.1] | +0.0 | [-2.2, +2.0] | [-3.0, +2.7] |
| libero_10 | (4e)-(3) | gate+stac_energy_tasknorm_global OR timer - gate+timer | +19.2 | [+15.5, +22.6] | [+10.4, +27.6] | -0.6 | [-2.5, +1.3] | [-4.3, +2.3] |
| libero_10 | (5e)-(3) | stac_energy_global - gate+timer | +19.2 | [+15.4, +22.9] | [+8.0, +29.1] | +0.0 | [-2.2, +2.0] | [-3.0, +2.7] |
| libero_10 | (R0)-(3) (1 never*) | rep_gate - gate+timer | -15.2 | [-18.3, -12.3] | [-23.7, -7.6] | -4.2 | [-6.1, -2.5] | [-7.8, -2.5] |
| libero_10 | (R3)-(3) (1 never*) | rep+gate+timer - gate+timer | -15.2 | [-18.3, -12.3] | [-23.7, -7.6] | -4.2 | [-6.1, -2.5] | [-7.8, -2.5] |
| libero_10 | (R6)-(6) (1 never*) | rep+gate+stac_cumsum_global OR timer - gate+stac_cumsum_global OR timer | -36.0 | [-39.2, -33.0] | [-47.0, -24.4] | -3.6 | [-5.1, -2.3] | [-5.3, -2.1] |
| libero_10 | (R6)-(R3) (1 never*) (2 never*) | rep+gate+stac_cumsum_global OR timer - rep+gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_10 | (g+full|T)-(6) | gate+full_global OR timer - gate+stac_cumsum_global OR timer | +4.4 | [+2.2, +6.7] | [+0.3, +8.4] | +0.3 | [-1.1, +1.8] | [-1.1, +2.1] |
| libero_10 | (full)-(5) | full_global - stac_cumsum_global | +4.4 | [+2.2, +6.7] | [+0.3, +8.4] | +0.3 | [-1.1, +1.8] | [-1.1, +2.1] |
| libero_10 | (R+full)-(R6) (1 never*) (2 never*) | rep+gate+full_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_10 | (g+feat_only|T)-(6) | gate+feat_only_global OR timer - gate+stac_cumsum_global OR timer | +6.4 | [+4.4, +8.4] | [+2.8, +9.3] | +1.0 | [-0.3, +2.3] | [-0.4, +2.7] |
| libero_10 | (feat_only)-(5) | feat_only_global - stac_cumsum_global | +6.4 | [+4.4, +8.4] | [+2.8, +9.3] | +1.0 | [-0.3, +2.3] | [-0.4, +2.7] |
| libero_10 | (R+feat_only)-(R6) (1 never*) (2 never*) | rep+gate+feat_only_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_10 | (g+lang_only|T)-(6) | gate+lang_only_global OR timer - gate+stac_cumsum_global OR timer | -15.1 | [-18.4, -11.9] | [-26.0, -4.8] | -0.5 | [-1.9, +0.8] | [-1.8, +0.9] |
| libero_10 | (lang_only)-(5) | lang_only_global - stac_cumsum_global | -15.1 | [-18.4, -11.9] | [-26.0, -4.8] | -0.5 | [-1.9, +0.8] | [-1.8, +0.9] |
| libero_10 | (R+lang_only)-(R6) (1 never*) (2 never*) | rep+gate+lang_only_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_10 | (g+safe_mlp|T)-(6) | gate+safe_mlp_global OR timer - gate+stac_cumsum_global OR timer | -14.5 | [-18.0, -11.0] | [-25.2, -5.3] | +0.3 | [-1.2, +1.9] | [-1.7, +3.4] |
| libero_10 | (safe_mlp)-(5) | safe_mlp_global - stac_cumsum_global | -14.7 | [-18.1, -11.5] | [-26.8, -3.9] | +0.8 | [-1.0, +2.6] | [-2.9, +7.5] |
| libero_10 | (R+safe_mlp)-(R6) (1 never*) (2 never*) | rep+gate+safe_mlp_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_10 | (g+safe_lstm|T)-(6) | gate+safe_lstm_global OR timer - gate+stac_cumsum_global OR timer | +10.1 | [+7.1, +13.1] | [+1.4, +15.8] | +1.6 | [-0.2, +3.5] | [-1.5, +6.2] |
| libero_10 | (safe_lstm)-(5) | safe_lstm_global - stac_cumsum_global | +10.1 | [+7.1, +13.1] | [+1.4, +15.8] | +1.6 | [-0.2, +3.5] | [-1.5, +6.2] |
| libero_10 | (R+safe_lstm)-(R6) (1 never*) (2 never*) | rep+gate+safe_lstm_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_10 | (full)-(feat_only) | full_global - feat_only_global | -1.9 | [-3.5, -0.4] | [-3.9, +0.2] | -0.6 | [-1.4, +0.1] | [-1.4, -0.0] |
| libero_spatial | (6)-(3) | gate+stac_cumsum_global OR timer - gate+timer | +6.9 | [+4.3, +9.6] | [+0.2, +19.6] | -1.4 | [-2.7, -0.3] | [-3.2, +0.1] |
| libero_spatial | (4)-(3) | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +6.1 | [+3.5, +8.7] | [-0.1, +17.5] | -0.8 | [-2.2, +0.5] | [-3.2, +1.3] |
| libero_spatial | (5)-(3) | stac_cumsum_global - gate+timer | -3.9 | [-8.1, +0.4] | [-19.6, +21.2] | -0.5 | [-2.0, +1.0] | [-2.8, +1.0] |
| libero_spatial | (6e)-(3) | gate+stac_energy_global OR timer - gate+timer | +5.0 | [+2.7, +7.4] | [-1.1, +15.9] | -1.5 | [-2.8, -0.4] | [-3.6, +0.1] |
| libero_spatial | (4e)-(3) | gate+stac_energy_tasknorm_global OR timer - gate+timer | +4.8 | [+2.5, +7.3] | [-1.5, +15.4] | -1.7 | [-2.9, -0.4] | [-3.5, -0.1] |
| libero_spatial | (5e)-(3) | stac_energy_global - gate+timer | -6.9 | [-11.1, -2.4] | [-23.3, +18.9] | -0.4 | [-1.9, +1.1] | [-3.3, +1.7] |
| libero_spatial | (R0)-(3) (1 never*) | rep_gate - gate+timer | -65.6 | [-70.3, -60.4] | [-87.9, -34.4] | -6.2 | [-8.1, -4.5] | [-8.9, -4.1] |
| libero_spatial | (R3)-(3) (1 never*) | rep+gate+timer - gate+timer | -65.6 | [-70.3, -60.4] | [-87.9, -34.4] | -6.2 | [-8.1, -4.5] | [-8.9, -4.1] |
| libero_spatial | (R6)-(6) (1 never*) | rep+gate+stac_cumsum_global OR timer - gate+stac_cumsum_global OR timer | -72.4 | [-76.1, -68.4] | [-89.3, -44.1] | -4.8 | [-6.4, -3.4] | [-7.0, -3.4] |
| libero_spatial | (R6)-(R3) (1 never*) (2 never*) | rep+gate+stac_cumsum_global OR timer - rep+gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_spatial | (g+full|T)-(6) | gate+full_global OR timer - gate+stac_cumsum_global OR timer | -0.2 | [-1.4, +0.9] | [-3.0, +1.2] | +0.0 | [-0.8, +0.8] | [-0.9, +1.2] |
| libero_spatial | (full)-(5) | full_global - stac_cumsum_global | +7.2 | [+5.3, +9.0] | [-3.2, +13.3] | -0.1 | [-1.5, +1.4] | [-1.7, +2.0] |
| libero_spatial | (R+full)-(R6) (1 never*) (2 never*) | rep+gate+full_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_spatial | (g+feat_only|T)-(6) | gate+feat_only_global OR timer - gate+stac_cumsum_global OR timer | -2.1 | [-3.1, -1.2] | [-5.5, -0.2] | -0.4 | [-1.0, +0.1] | [-1.0, +0.0] |
| libero_spatial | (feat_only)-(5) | feat_only_global - stac_cumsum_global | -0.1 | [-0.8, +0.6] | [-1.4, +1.0] | -0.5 | [-1.5, +0.6] | [-1.4, +0.5] |
| libero_spatial | (R+feat_only)-(R6) (1 never*) (2 never*) | rep+gate+feat_only_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_spatial | (g+lang_only|T)-(6) | gate+lang_only_global OR timer - gate+stac_cumsum_global OR timer | -6.9 | [-9.6, -4.3] | [-19.6, -0.2] | +1.4 | [+0.3, +2.7] | [-0.1, +3.2] |
| libero_spatial | (lang_only)-(5) | lang_only_global - stac_cumsum_global | +0.2 | [-3.8, +4.1] | [-22.0, +14.3] | +0.3 | [-1.4, +2.0] | [-2.2, +4.2] |
| libero_spatial | (R+lang_only)-(R6) (1 never*) (2 never*) | rep+gate+lang_only_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_spatial | (g+safe_mlp|T)-(6) | gate+safe_mlp_global OR timer - gate+stac_cumsum_global OR timer | -6.9 | [-9.6, -4.3] | [-19.6, -0.2] | +1.4 | [+0.3, +2.7] | [-0.1, +3.2] |
| libero_spatial | (safe_mlp)-(5) | safe_mlp_global - stac_cumsum_global | -10.5 | [-13.0, -8.2] | [-21.4, -6.9] | -1.0 | [-3.1, +1.1] | [-3.1, +1.6] |
| libero_spatial | (R+safe_mlp)-(R6) (1 never*) (2 never*) | rep+gate+safe_mlp_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_spatial | (g+safe_lstm|T)-(6) | gate+safe_lstm_global OR timer - gate+stac_cumsum_global OR timer | -0.6 | [-2.6, +1.5] | [-7.4, +3.6] | +1.1 | [-0.2, +2.6] | [-1.5, +5.4] |
| libero_spatial | (safe_lstm)-(5) | safe_lstm_global - stac_cumsum_global | +7.2 | [+3.9, +10.4] | [-15.2, +15.6] | +0.2 | [-2.0, +2.5] | [-3.2, +5.8] |
| libero_spatial | (R+safe_lstm)-(R6) (1 never*) (2 never*) | rep+gate+safe_lstm_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_spatial | (full)-(feat_only) | full_global - feat_only_global | +7.3 | [+5.5, +9.0] | [-3.2, +13.3] | +0.3 | [-0.9, +1.5] | [-1.0, +2.0] |
| libero_goal | (6)-(3) | gate+stac_cumsum_global OR timer - gate+timer | +21.5 | [+14.7, +28.1] | [-3.9, +38.8] | -0.1 | [-1.5, +1.3] | [-2.4, +2.7] |
| libero_goal | (4)-(3) | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +21.9 | [+15.6, +27.8] | [-0.8, +38.2] | +0.5 | [-0.8, +1.7] | [-1.7, +2.7] |
| libero_goal | (5)-(3) | stac_cumsum_global - gate+timer | +21.5 | [+14.7, +28.1] | [-3.9, +38.8] | -0.1 | [-1.5, +1.3] | [-2.4, +2.7] |
| libero_goal | (6e)-(3) | gate+stac_energy_global OR timer - gate+timer | +16.6 | [+10.4, +22.5] | [-7.3, +32.8] | -0.7 | [-2.2, +0.7] | [-2.7, +1.9] |
| libero_goal | (4e)-(3) | gate+stac_energy_tasknorm_global OR timer - gate+timer | +16.4 | [+10.8, +21.6] | [-4.2, +31.1] | -0.3 | [-1.6, +0.8] | [-1.8, +1.3] |
| libero_goal | (5e)-(3) | stac_energy_global - gate+timer | +16.6 | [+10.4, +22.5] | [-7.3, +32.8] | -0.7 | [-2.2, +0.7] | [-2.7, +1.9] |
| libero_goal | (R0)-(3) (1 never*) | rep_gate - gate+timer | -35.3 | [-39.7, -31.1] | [-56.7, -21.9] | -3.9 | [-5.4, -2.5] | [-4.6, -2.9] |
| libero_goal | (R3)-(3) (1 never*) | rep+gate+timer - gate+timer | -35.3 | [-39.7, -31.1] | [-56.7, -21.9] | -3.9 | [-5.4, -2.5] | [-4.6, -2.9] |
| libero_goal | (R6)-(6) (1 never*) | rep+gate+stac_cumsum_global OR timer - gate+stac_cumsum_global OR timer | -56.9 | [-61.5, -51.9] | [-65.6, -44.2] | -3.8 | [-5.1, -2.5] | [-6.9, -1.3] |
| libero_goal | (R6)-(R3) (1 never*) (2 never*) | rep+gate+stac_cumsum_global OR timer - rep+gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_goal | (g+full|T)-(6) | gate+full_global OR timer - gate+stac_cumsum_global OR timer | +5.5 | [+2.3, +8.4] | [-0.8, +10.3] | -0.3 | [-1.3, +0.6] | [-2.1, +1.2] |
| libero_goal | (full)-(5) | full_global - stac_cumsum_global | +5.5 | [+2.3, +8.4] | [-0.8, +10.3] | -0.3 | [-1.3, +0.6] | [-2.1, +1.2] |
| libero_goal | (R+full)-(R6) (1 never*) (2 never*) | rep+gate+full_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_goal | (g+feat_only|T)-(6) | gate+feat_only_global OR timer - gate+stac_cumsum_global OR timer | +3.2 | [+0.9, +5.7] | [-1.1, +5.8] | -0.5 | [-1.3, +0.2] | [-1.5, +0.3] |
| libero_goal | (feat_only)-(5) | feat_only_global - stac_cumsum_global | +3.2 | [+0.9, +5.7] | [-1.1, +5.8] | -0.5 | [-1.3, +0.2] | [-1.5, +0.3] |
| libero_goal | (R+feat_only)-(R6) (1 never*) (2 never*) | rep+gate+feat_only_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_goal | (g+lang_only|T)-(6) | gate+lang_only_global OR timer - gate+stac_cumsum_global OR timer | -17.1 | [-22.2, -11.7] | [-31.7, -4.8] | -0.4 | [-1.3, +0.5] | [-1.9, +1.0] |
| libero_goal | (lang_only)-(5) | lang_only_global - stac_cumsum_global | -17.1 | [-22.2, -11.7] | [-31.7, -4.8] | -0.4 | [-1.3, +0.5] | [-1.9, +1.0] |
| libero_goal | (R+lang_only)-(R6) (1 never*) (2 never*) | rep+gate+lang_only_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_goal | (g+safe_mlp|T)-(6) | gate+safe_mlp_global OR timer - gate+stac_cumsum_global OR timer | -7.0 | [-11.1, -2.8] | [-14.8, -1.3] | -0.2 | [-1.6, +1.3] | [-3.3, +3.0] |
| libero_goal | (safe_mlp)-(5) | safe_mlp_global - stac_cumsum_global | -7.0 | [-11.1, -2.8] | [-14.8, -1.3] | -0.2 | [-1.6, +1.3] | [-3.3, +3.0] |
| libero_goal | (R+safe_mlp)-(R6) (1 never*) (2 never*) | rep+gate+safe_mlp_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_goal | (g+safe_lstm|T)-(6) | gate+safe_lstm_global OR timer - gate+stac_cumsum_global OR timer | -2.5 | [-6.8, +2.0] | [-8.4, +4.0] | +1.3 | [-0.4, +3.2] | [-2.2, +5.0] |
| libero_goal | (safe_lstm)-(5) | safe_lstm_global - stac_cumsum_global | -2.5 | [-6.8, +2.0] | [-8.4, +4.0] | +1.3 | [-0.4, +3.2] | [-2.2, +5.0] |
| libero_goal | (R+safe_lstm)-(R6) (1 never*) (2 never*) | rep+gate+safe_lstm_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| libero_goal | (full)-(feat_only) | full_global - feat_only_global | +2.3 | [-0.0, +4.3] | [-1.0, +6.0] | +0.2 | [-0.4, +0.9] | [-0.8, +1.2] |
| libero_object | (6)-(3) | gate+stac_cumsum_global OR timer - gate+timer | +24.1 | [+20.4, +27.8] | [+18.3, +31.0] | +1.2 | [-0.5, +3.0] | [-1.1, +3.4] |
| libero_object | (4)-(3) | gate+stac_cumsum_tasknorm_global OR timer - gate+timer | +25.4 | [+21.7, +28.6] | [+20.6, +31.0] | +0.4 | [-1.2, +2.0] | [-1.6, +2.7] |
| libero_object | (5)-(3) | stac_cumsum_global - gate+timer | +24.1 | [+20.4, +27.8] | [+18.3, +31.0] | +1.2 | [-0.5, +3.0] | [-1.1, +3.4] |
| libero_object | (6e)-(3) | gate+stac_energy_global OR timer - gate+timer | +21.6 | [+18.0, +24.8] | [+16.6, +27.9] | +1.2 | [-0.4, +2.9] | [-1.1, +3.4] |
| libero_object | (4e)-(3) | gate+stac_energy_tasknorm_global OR timer - gate+timer | +20.7 | [+17.0, +24.3] | [+16.5, +26.3] | -0.2 | [-1.6, +1.2] | [-1.7, +1.4] |
| libero_object | (5e)-(3) | stac_energy_global - gate+timer | +21.6 | [+18.0, +24.8] | [+16.6, +27.9] | +1.2 | [-0.4, +2.9] | [-1.1, +3.4] |
| libero_object | (R0)-(3) | rep_gate - gate+timer | +30.8 | [+28.6, +33.0] | [+15.9, +42.9] | -1.3 | [-2.8, +0.0] | [-2.5, -0.2] |
| libero_object | (R3)-(3) | rep+gate+timer - gate+timer | +39.7 | [+37.4, +41.9] | [+27.3, +49.3] | +0.0 | [-1.1, +1.0] | [-1.0, +1.1] |
| libero_object | (R6)-(6) | rep+gate+stac_cumsum_global OR timer - gate+stac_cumsum_global OR timer | +19.4 | [+17.2, +22.0] | [+9.8, +25.8] | -1.0 | [-2.7, +0.5] | [-3.4, +1.3] |
| libero_object | (R6)-(R3) | rep+gate+stac_cumsum_global OR timer - rep+gate+timer | +3.8 | [+1.7, +6.1] | [+1.1, +8.9] | +0.2 | [-0.3, +0.9] | [-0.3, +0.9] |
| libero_object | (g+full|T)-(6) | gate+full_global OR timer - gate+stac_cumsum_global OR timer | +3.8 | [+0.6, +6.7] | [-2.3, +7.6] | -0.6 | [-2.1, +0.8] | [-3.1, +1.7] |
| libero_object | (full)-(5) | full_global - stac_cumsum_global | +3.8 | [+0.6, +6.7] | [-2.3, +7.6] | -0.6 | [-2.1, +0.8] | [-3.1, +1.7] |
| libero_object | (R+full)-(R6) | rep+gate+full_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.7 | [-0.6, +1.9] | [-0.4, +1.4] | -0.6 | [-1.4, +0.0] | [-1.3, +0.1] |
| libero_object | (g+feat_only|T)-(6) | gate+feat_only_global OR timer - gate+stac_cumsum_global OR timer | +2.1 | [+0.2, +4.1] | [-1.0, +4.3] | -0.7 | [-2.1, +0.7] | [-1.7, +0.2] |
| libero_object | (feat_only)-(5) | feat_only_global - stac_cumsum_global | +2.1 | [+0.2, +4.1] | [-1.0, +4.3] | -0.7 | [-2.1, +0.7] | [-1.7, +0.2] |
| libero_object | (R+feat_only)-(R6) | rep+gate+feat_only_global OR timer - rep+gate+stac_cumsum_global OR timer | -0.7 | [-1.6, +0.2] | [-1.5, +0.2] | +0.1 | [-0.4, +0.6] | [-0.3, +0.5] |
| libero_object | (g+lang_only|T)-(6) | gate+lang_only_global OR timer - gate+stac_cumsum_global OR timer | -21.5 | [-24.2, -18.3] | [-25.8, -17.0] | -0.8 | [-2.3, +0.8] | [-3.5, +1.9] |
| libero_object | (lang_only)-(5) | lang_only_global - stac_cumsum_global | -21.5 | [-24.2, -18.3] | [-25.8, -17.0] | -0.8 | [-2.3, +0.8] | [-3.5, +1.9] |
| libero_object | (R+lang_only)-(R6) | rep+gate+lang_only_global OR timer - rep+gate+stac_cumsum_global OR timer | -2.7 | [-4.5, -1.0] | [-6.2, -0.6] | +0.1 | [-0.6, +0.8] | [-0.6, +0.8] |
| libero_object | (g+safe_mlp|T)-(6) | gate+safe_mlp_global OR timer - gate+stac_cumsum_global OR timer | -10.0 | [-16.6, -3.3] | [-20.2, -0.8] | -0.6 | [-2.9, +1.6] | [-4.0, +3.4] |
| libero_object | (safe_mlp)-(5) | safe_mlp_global - stac_cumsum_global | -10.0 | [-16.6, -3.3] | [-20.2, -0.8] | -0.6 | [-2.9, +1.6] | [-4.0, +3.4] |
| libero_object | (R+safe_mlp)-(R6) | rep+gate+safe_mlp_global OR timer - rep+gate+stac_cumsum_global OR timer | -3.0 | [-5.1, -1.1] | [-5.8, -1.2] | -0.3 | [-1.0, +0.4] | [-0.7, +0.1] |
| libero_object | (g+safe_lstm|T)-(6) | gate+safe_lstm_global OR timer - gate+stac_cumsum_global OR timer | -7.1 | [-15.9, +1.3] | [-19.2, +4.7] | -1.0 | [-3.4, +1.2] | [-4.7, +3.1] |
| libero_object | (safe_lstm)-(5) | safe_lstm_global - stac_cumsum_global | -7.1 | [-15.9, +1.3] | [-19.2, +4.7] | -1.0 | [-3.4, +1.2] | [-4.7, +3.1] |
| libero_object | (R+safe_lstm)-(R6) | rep+gate+safe_lstm_global OR timer - rep+gate+stac_cumsum_global OR timer | +0.5 | [-2.5, +3.6] | [-0.3, +1.0] | +0.3 | [-0.8, +1.4] | [-0.7, +1.3] |
| libero_object | (full)-(feat_only) | full_global - feat_only_global | +1.7 | [-0.6, +3.9] | [-2.5, +4.2] | +0.1 | [-1.1, +1.4] | [-2.0, +2.1] |

## Replicate start gate

Operating point alone (no parameter; test = all episodes over the 5 folds). Exact twins = identical fixtures and first-step object positions (750 pairs: all of libero_object + 5 LIVING_ROOM libero_10 tasks); shifted = fixture placement differs (1,250 pairs). The split is BETWEEN TASKS (scene-confounded), not a controlled comparison.

| setting | subset | pairs | tasks | successes | failures | successes lost % | failure time saved % |
|---|---|---|---|---|---|---|---|
| all40 | exact | 750 | 15 | 1217 | 283 | 6.5 | 72.9 |
| all40 | shifted | 1250 | 25 | 2061 | 439 | 8.4 | 58.8 |
| all40 | pooled | 2000 | 40 | 3278 | 722 | 7.7 | 65.6 |
| libero_10 | exact | 250 | 5 | 287 | 213 | 19.2 | 74.2 |
| libero_10 | shifted | 250 | 5 | 401 | 99 | 11.2 | 54.5 |
| libero_10 | pooled | 500 | 10 | 688 | 312 | 14.5 | 67.9 |
| libero_spatial | shifted | 500 | 10 | 786 | 214 | 8.9 | 67.3 |
| libero_spatial | pooled | 500 | 10 | 786 | 214 | 8.9 | 67.3 |
| libero_goal | shifted | 500 | 10 | 874 | 126 | 6.6 | 54.0 |
| libero_goal | pooled | 500 | 10 | 874 | 126 | 6.6 | 54.0 |
| libero_object | exact | 500 | 10 | 930 | 70 | 2.6 | 65.7 |
| libero_object | pooled | 500 | 10 | 930 | 70 | 2.6 | 65.7 |

Val loss of the replicate gate alone per fold (the budget check of the combinations is made on val):

| setting | val successes lost % (pooled over folds) | test % | fits 5 % | fits 10 % |
|---|---|---|---|---|
| all40 | 7.9 | 7.7 | NO | yes |
| libero_10 | 15.1 | 14.5 | NO | NO |
| libero_spatial | 9.4 | 8.9 | NO | yes |
| libero_goal | 6.7 | 6.6 | NO | yes |
| libero_object | 2.4 | 2.6 | yes | yes |

Combinations on the exact / shifted subsets (parameters selected on the whole setting; test %; budget/rule cells that are never* on the whole setting are omitted, see the val table above):

| setting | budget | rule | subset | saved | lost | params |
|---|---|---|---|---|---|---|
| all40 | 5% | `gate+stac_cumsum_global OR timer` | exact | 70.5 | 9.1 | gate c=0.546875 (k=3.0) + det a=0.02 |
| all40 | 5% | `gate+stac_cumsum_global OR timer` | shifted | 40.9 | 1.4 | gate c=0.546875 (k=3.0) + det a=0.02 |
| all40 | 5% | `gate+stac_energy_global OR timer` | exact | 69.0 | 9.0 | gate c=0.546875 (k=3.0) + det a=0.02 |
| all40 | 5% | `gate+stac_energy_global OR timer` | shifted | 38.6 | 1.6 | gate c=0.546875 (k=3.0) + det a=0.02 |
| all40 | 5% | `gate+timer` | exact | 51.6 | 8.5 | gate c=0.515152 (k=3.4) + timer a=0.01 |
| all40 | 5% | `gate+timer` | shifted | 33.7 | 2.4 | gate c=0.515152 (k=3.4) + timer a=0.01 |
| all40 | 10% | `gate+stac_cumsum_global OR timer` | exact | 78.6 | 13.7 | gate c=0.5 (k=4.0) + det a=0.05 |
| all40 | 10% | `gate+stac_cumsum_global OR timer` | shifted | 67.8 | 6.4 | gate c=0.5 (k=4.0) + det a=0.05 |
| all40 | 10% | `gate+stac_energy_global OR timer` | exact | 81.9 | 14.6 | gate c=0.453125 (k=5.0) + det a=0.025 + timer a=0.025 |
| all40 | 10% | `gate+stac_energy_global OR timer` | shifted | 60.6 | 5.6 | gate c=0.453125 (k=5.0) + det a=0.025 + timer a=0.025 |
| all40 | 10% | `gate+timer` | exact | 79.5 | 16.8 | gate c=0.390625 (k=6.4) + timer a=0.01 |
| all40 | 10% | `gate+timer` | shifted | 47.7 | 5.7 | gate c=0.390625 (k=6.4) + timer a=0.01 |
| all40 | 10% | `rep+gate+feat_only_global OR timer` | exact | 83.9 | 8.2 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+feat_only_global OR timer` | exact | 84.2 | 8.3 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+feat_only_global OR timer` | exact | 85.0 | 8.2 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+feat_only_global OR timer` | shifted | 71.6 | 9.6 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+feat_only_global OR timer` | shifted | 73.2 | 9.6 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+feat_only_global OR timer` | shifted | 73.0 | 9.9 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+full_global OR timer` | exact | 84.9 | 8.1 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+full_global OR timer` | exact | 85.1 | 8.5 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+full_global OR timer` | exact | 84.1 | 8.4 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+full_global OR timer` | shifted | 75.4 | 9.9 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+full_global OR timer` | shifted | 75.3 | 10.0 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+full_global OR timer` | shifted | 75.0 | 9.9 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+lang_only_global OR timer` | exact | 81.1 | 8.0 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+lang_only_global OR timer` | exact | 80.9 | 8.1 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+lang_only_global OR timer` | exact | 80.9 | 8.1 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+lang_only_global OR timer` | shifted | 68.5 | 9.7 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+lang_only_global OR timer` | shifted | 68.1 | 9.8 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+lang_only_global OR timer` | shifted | 68.3 | 9.7 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+safe_lstm_global OR timer` | exact | 85.1 | 9.4 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+safe_lstm_global OR timer` | exact | 84.4 | 9.0 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+safe_lstm_global OR timer` | exact | 85.5 | 9.4 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+safe_lstm_global OR timer` | shifted | 74.9 | 9.5 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+safe_lstm_global OR timer` | shifted | 74.1 | 10.0 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+safe_lstm_global OR timer` | shifted | 75.0 | 9.5 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+safe_mlp_global OR timer` | exact | 82.0 | 8.7 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+safe_mlp_global OR timer` | exact | 84.3 | 9.8 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+safe_mlp_global OR timer` | exact | 82.3 | 8.6 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+safe_mlp_global OR timer` | shifted | 67.8 | 9.7 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+safe_mlp_global OR timer` | shifted | 66.5 | 9.2 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+safe_mlp_global OR timer` | shifted | 67.6 | 9.8 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+stac_cumsum_global OR timer` | exact | 85.2 | 8.4 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+stac_cumsum_global OR timer` | shifted | 71.3 | 9.4 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+stac_energy_global OR timer` | exact | 84.8 | 8.5 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+stac_energy_global OR timer` | shifted | 70.5 | 9.7 | replicate gate + gate c=0.59375 (k=1.2) + det a=0.02 |
| all40 | 10% | `rep+gate+timer` | exact | 80.4 | 9.9 | replicate gate + gate c=0.575758 (k=2.0) + timer a=0.01 |
| all40 | 10% | `rep+gate+timer` | shifted | 66.0 | 9.6 | replicate gate + gate c=0.575758 (k=2.0) + timer a=0.01 |
| all40 | 10% | `rep_gate` | exact | 72.9 | 6.5 | replicate gate |
| all40 | 10% | `rep_gate` | shifted | 58.8 | 8.4 | replicate gate |
| libero_10 | 5% | `gate+stac_cumsum_global OR timer` | exact | 43.2 | 5.9 | det a=0.05 |
| libero_10 | 5% | `gate+stac_cumsum_global OR timer` | shifted | 20.5 | 2.0 | det a=0.05 |
| libero_10 | 5% | `gate+stac_energy_global OR timer` | exact | 40.8 | 7.3 | det a=0.05 |
| libero_10 | 5% | `gate+stac_energy_global OR timer` | shifted | 20.8 | 2.0 | det a=0.05 |
| libero_10 | 5% | `gate+timer` | exact | 16.0 | 5.9 | gate c=0.59375 (k=0.2) + timer a=0.02 |
| libero_10 | 5% | `gate+timer` | shifted | 13.7 | 3.0 | gate c=0.59375 (k=0.2) + timer a=0.02 |
| libero_10 | 10% | `gate+stac_cumsum_global OR timer` | exact | 55.5 | 12.2 | det a=0.1 |
| libero_10 | 10% | `gate+stac_cumsum_global OR timer` | shifted | 38.5 | 5.2 | det a=0.1 |
| libero_10 | 10% | `gate+stac_energy_global OR timer` | exact | 52.2 | 11.5 | det a=0.1 |
| libero_10 | 10% | `gate+stac_energy_global OR timer` | shifted | 37.5 | 5.2 | det a=0.1 |
| libero_10 | 10% | `gate+timer` | exact | 38.4 | 16.7 | gate c=0.575758 (k=1.0) + timer a=0.02 |
| libero_10 | 10% | `gate+timer` | shifted | 13.7 | 3.0 | gate c=0.575758 (k=1.0) + timer a=0.02 |
| libero_spatial | 5% | `gate+stac_cumsum_global OR timer` | shifted | 72.4 | 4.8 | gate c=0.953125 (k=1.0) + det a=0.025 + timer a=0.025 |
| libero_spatial | 5% | `gate+stac_energy_global OR timer` | shifted | 70.6 | 4.7 | gate c=0.953125 (k=1.0) + det a=0.025 + timer a=0.025 |
| libero_spatial | 5% | `gate+timer` | shifted | 65.6 | 6.2 | gate c=0.953125 (k=1.0) + timer a=0.1 |
| libero_spatial | 10% | `gate+stac_cumsum_global OR timer` | shifted | 77.9 | 10.8 | gate c=0.390625 (k=1.6) + det a=0.05 |
| libero_spatial | 10% | `gate+stac_energy_global OR timer` | shifted | 77.0 | 11.2 | gate c=0.390625 (k=1.6) + det a=0.05 |
| libero_spatial | 10% | `gate+timer` | shifted | 72.4 | 10.7 | gate c=0.390625 (k=1.6) + timer a=0.1 |
| libero_spatial | 10% | `rep+gate+feat_only_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+feat_only_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+feat_only_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+full_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+full_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+full_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+lang_only_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+lang_only_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+lang_only_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+safe_lstm_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+safe_lstm_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+safe_lstm_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+safe_mlp_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+safe_mlp_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+safe_mlp_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+stac_cumsum_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+stac_energy_global OR timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep+gate+timer` | shifted | 69.6 | 8.9 | replicate gate + gate c=0.953125 (k=1.0) |
| libero_spatial | 10% | `rep_gate` | shifted | 67.3 | 8.9 | replicate gate |
| libero_goal | 5% | `gate+stac_cumsum_global OR timer` | shifted | 56.9 | 3.8 | det a=0.05 |
| libero_goal | 5% | `gate+stac_energy_global OR timer` | shifted | 51.9 | 3.2 | det a=0.05 |
| libero_goal | 5% | `gate+timer` | shifted | 35.3 | 3.9 | timer a=0.05 |
| libero_goal | 10% | `gate+stac_cumsum_global OR timer` | shifted | 67.5 | 7.4 | det a=0.075 + timer a=0.075 |
| libero_goal | 10% | `gate+stac_energy_global OR timer` | shifted | 65.1 | 8.2 | det a=0.1 |
| libero_goal | 10% | `gate+timer` | shifted | 52.8 | 9.6 | gate c=0.359375 (k=0.4) + timer a=0.1 |
| libero_goal | 10% | `rep+gate+feat_only_global OR timer` | shifted | 68.9 | 10.5 | replicate gate + gate c=0.359375 (k=0.4) + timer a=0.01 |
| libero_goal | 10% | `rep+gate+feat_only_global OR timer` | shifted | 77.5 | 9.0 | replicate gate + det a=0.025 + timer a=0.025 |
| libero_goal | 10% | `rep+gate+feat_only_global OR timer` | shifted | 68.6 | 7.8 | replicate gate + det a=0.02 |
| libero_goal | 10% | `rep+gate+full_global OR timer` | shifted | 79.4 | 9.2 | replicate gate + det a=0.025 + timer a=0.025 |
| libero_goal | 10% | `rep+gate+full_global OR timer` | shifted | 79.4 | 9.2 | replicate gate + det a=0.025 + timer a=0.025 |
| libero_goal | 10% | `rep+gate+full_global OR timer` | shifted | 80.6 | 8.8 | replicate gate + det a=0.025 + timer a=0.025 |
| libero_goal | 10% | `rep+gate+lang_only_global OR timer` | shifted | 72.7 | 8.7 | replicate gate + det a=0.025 + timer a=0.025 |
| libero_goal | 10% | `rep+gate+lang_only_global OR timer` | shifted | 72.3 | 8.6 | replicate gate + det a=0.025 + timer a=0.025 |
| libero_goal | 10% | `rep+gate+lang_only_global OR timer` | shifted | 68.9 | 10.5 | replicate gate + gate c=0.359375 (k=0.4) + timer a=0.01 |
| libero_goal | 10% | `rep+gate+safe_lstm_global OR timer` | shifted | 72.2 | 7.8 | replicate gate + det a=0.02 |
| libero_goal | 10% | `rep+gate+safe_lstm_global OR timer` | shifted | 71.9 | 7.9 | replicate gate + det a=0.02 |
| libero_goal | 10% | `rep+gate+safe_lstm_global OR timer` | shifted | 74.8 | 8.0 | replicate gate + det a=0.02 |
| libero_goal | 10% | `rep+gate+safe_mlp_global OR timer` | shifted | 68.1 | 7.7 | replicate gate + det a=0.02 |
| libero_goal | 10% | `rep+gate+safe_mlp_global OR timer` | shifted | 67.7 | 8.0 | replicate gate + det a=0.02 |
| libero_goal | 10% | `rep+gate+safe_mlp_global OR timer` | shifted | 69.5 | 8.1 | replicate gate + det a=0.02 |
| libero_goal | 10% | `rep+gate+stac_cumsum_global OR timer` | shifted | 71.2 | 7.7 | replicate gate + det a=0.02 |
| libero_goal | 10% | `rep+gate+stac_energy_global OR timer` | shifted | 68.9 | 10.5 | replicate gate + gate c=0.359375 (k=0.4) + timer a=0.01 |
| libero_goal | 10% | `rep+gate+timer` | shifted | 68.9 | 10.5 | replicate gate + gate c=0.359375 (k=0.4) + timer a=0.01 |
| libero_goal | 10% | `rep_gate` | shifted | 54.0 | 6.6 | replicate gate |
| libero_object | 5% | `gate+stac_cumsum_global OR timer` | exact | 59.0 | 5.1 | det a=0.05 |
| libero_object | 5% | `gate+stac_energy_global OR timer` | exact | 56.5 | 5.1 | det a=0.05 |
| libero_object | 5% | `gate+timer` | exact | 34.9 | 3.9 | timer a=0.05 |
| libero_object | 5% | `rep+gate+feat_only_global OR timer` | exact | 77.5 | 4.4 | replicate gate + det a=0.005 + timer a=0.005 |
| libero_object | 5% | `rep+gate+feat_only_global OR timer` | exact | 77.3 | 4.0 | replicate gate + det a=0.02 |
| libero_object | 5% | `rep+gate+feat_only_global OR timer` | exact | 78.5 | 4.1 | replicate gate + det a=0.005 + timer a=0.005 |
| libero_object | 5% | `rep+gate+full_global OR timer` | exact | 79.9 | 3.3 | replicate gate + det a=0.02 |
| libero_object | 5% | `rep+gate+full_global OR timer` | exact | 77.7 | 3.8 | replicate gate + det a=0.005 + timer a=0.005 |
| libero_object | 5% | `rep+gate+full_global OR timer` | exact | 79.7 | 3.3 | replicate gate + det a=0.02 |
| libero_object | 5% | `rep+gate+lang_only_global OR timer` | exact | 76.4 | 4.3 | replicate gate + det a=0.025 + timer a=0.025 |
| libero_object | 5% | `rep+gate+lang_only_global OR timer` | exact | 74.3 | 3.9 | replicate gate + det a=0.005 + timer a=0.005 |
| libero_object | 5% | `rep+gate+lang_only_global OR timer` | exact | 76.5 | 4.4 | replicate gate + det a=0.025 + timer a=0.025 |
| libero_object | 5% | `rep+gate+safe_lstm_global OR timer` | exact | 78.4 | 4.3 | replicate gate + det a=0.005 + timer a=0.005 |
| libero_object | 5% | `rep+gate+safe_lstm_global OR timer` | exact | 79.1 | 4.7 | replicate gate + det a=0.005 + timer a=0.005 |
| libero_object | 5% | `rep+gate+safe_lstm_global OR timer` | exact | 79.3 | 4.1 | replicate gate + det a=0.02 |
| libero_object | 5% | `rep+gate+safe_mlp_global OR timer` | exact | 75.4 | 3.7 | replicate gate + det a=0.005 + timer a=0.005 |
| libero_object | 5% | `rep+gate+safe_mlp_global OR timer` | exact | 75.9 | 3.5 | replicate gate + det a=0.005 + timer a=0.005 |
| libero_object | 5% | `rep+gate+safe_mlp_global OR timer` | exact | 75.0 | 4.2 | replicate gate + det a=0.005 + timer a=0.005 |
| libero_object | 5% | `rep+gate+stac_cumsum_global OR timer` | exact | 78.5 | 4.1 | replicate gate + det a=0.005 + timer a=0.005 |
| libero_object | 5% | `rep+gate+stac_energy_global OR timer` | exact | 77.4 | 4.1 | replicate gate + det a=0.005 + timer a=0.005 |
| libero_object | 5% | `rep+gate+timer` | exact | 74.6 | 3.9 | replicate gate + timer a=0.02 |
| libero_object | 5% | `rep_gate` | exact | 65.7 | 2.6 | replicate gate |
| libero_object | 10% | `gate+stac_cumsum_global OR timer` | exact | 65.5 | 10.5 | det a=0.1 |
| libero_object | 10% | `gate+stac_energy_global OR timer` | exact | 63.8 | 11.7 | det a=0.1 |
| libero_object | 10% | `gate+timer` | exact | 42.2 | 10.9 | timer a=0.15 |
| libero_object | 10% | `rep+gate+feat_only_global OR timer` | exact | 86.6 | 10.1 | replicate gate + det a=0.075 + timer a=0.075 |
| libero_object | 10% | `rep+gate+feat_only_global OR timer` | exact | 85.2 | 8.6 | replicate gate + det a=0.05 + timer a=0.05 |
| libero_object | 10% | `rep+gate+feat_only_global OR timer` | exact | 86.9 | 11.6 | replicate gate + det a=0.075 + timer a=0.075 |
| libero_object | 10% | `rep+gate+full_global OR timer` | exact | 86.8 | 10.6 | replicate gate + det a=0.075 + timer a=0.075 |
| libero_object | 10% | `rep+gate+full_global OR timer` | exact | 86.8 | 10.1 | replicate gate + det a=0.075 + timer a=0.075 |
| libero_object | 10% | `rep+gate+full_global OR timer` | exact | 86.6 | 10.2 | replicate gate + det a=0.075 + timer a=0.075 |
| libero_object | 10% | `rep+gate+lang_only_global OR timer` | exact | 80.4 | 12.0 | replicate gate + timer a=0.15 |
| libero_object | 10% | `rep+gate+lang_only_global OR timer` | exact | 80.4 | 12.0 | replicate gate + timer a=0.15 |
| libero_object | 10% | `rep+gate+lang_only_global OR timer` | exact | 80.4 | 12.0 | replicate gate + timer a=0.15 |
| libero_object | 10% | `rep+gate+safe_lstm_global OR timer` | exact | 83.4 | 9.5 | replicate gate + det a=0.05 + timer a=0.05 |
| libero_object | 10% | `rep+gate+safe_lstm_global OR timer` | exact | 83.6 | 9.8 | replicate gate + det a=0.05 + timer a=0.05 |
| libero_object | 10% | `rep+gate+safe_lstm_global OR timer` | exact | 83.8 | 8.1 | replicate gate + det a=0.05 + timer a=0.05 |
| libero_object | 10% | `rep+gate+safe_mlp_global OR timer` | exact | 82.9 | 9.1 | replicate gate + det a=0.05 + timer a=0.05 |
| libero_object | 10% | `rep+gate+safe_mlp_global OR timer` | exact | 82.8 | 9.8 | replicate gate + det a=0.05 + timer a=0.05 |
| libero_object | 10% | `rep+gate+safe_mlp_global OR timer` | exact | 80.5 | 9.0 | replicate gate + det a=0.05 + timer a=0.05 |
| libero_object | 10% | `rep+gate+stac_cumsum_global OR timer` | exact | 85.9 | 11.8 | replicate gate + det a=0.075 + timer a=0.075 |
| libero_object | 10% | `rep+gate+stac_energy_global OR timer` | exact | 85.8 | 11.6 | replicate gate + det a=0.075 + timer a=0.075 |
| libero_object | 10% | `rep+gate+timer` | exact | 80.4 | 12.0 | replicate gate + timer a=0.15 |
| libero_object | 10% | `rep_gate` | exact | 65.7 | 2.6 | replicate gate |

## All rule families, 10% budget (test saved (lost))

| rule | all40 | libero_10 | libero_spatial | libero_goal | libero_object |
|---|---|---|---|---|---|
| timer | 35.1 (10.3) | 20.1 (5.5) | 22.2 (9.8) | 52.3 (8.5) | 42.2 (10.9) |
| task_gate | 58.1 (9.4) | 25.0 (9.0) | 62.1 (8.5) | 27.8 (7.4) | 14.3 (7.5) |
| gate+timer | 63.1 (9.9) | 30.5 (8.7) | 72.4 (10.7) | 52.8 (9.6) | 42.2 (10.9) |
| acm_global | 27.9 (9.5) | 15.0 (9.3) | 5.9 (10.7) | 28.3 (8.9) | 0.0 (0.8) |
| gate+acm_global | 58.1 (9.4) | 25.0 (9.0) | 62.4 (10.1) | 39.9 (9.4) | 14.3 (7.5) |
| acm_global OR timer | 35.1 (10.3) | 20.1 (5.5) | 22.2 (9.8) | 52.3 (8.5) | 42.2 (10.9) |
| gate+acm_global OR timer | 63.1 (9.9) | 31.1 (8.4) | 72.4 (10.7) | 52.8 (9.6) | 42.2 (10.9) |
| acm_pertask | 16.3 (8.1) | 16.3 (9.3) | 5.5 (8.0) | 26.8 (7.8) | 5.6 (9.4) |
| hs0_logreg_global | 34.3 (9.6) | 14.1 (6.7) | 50.4 (11.3) | 18.4 (7.6) | 31.7 (9.6) |
| gate+hs0_logreg_global | 58.1 (9.4) | 25.0 (9.0) | 63.5 (9.3) | 30.1 (7.8) | 31.7 (9.6) |
| hs0_logreg_global OR timer | 39.6 (8.3) | 26.0 (7.4) | 60.8 (8.9) | 52.3 (8.5) | 42.2 (10.9) |
| gate+hs0_logreg_global OR timer | 63.1 (9.9) | 29.8 (8.0) | 72.4 (10.7) | 52.8 (9.6) | 42.2 (10.9) |
| hs0_logreg_pertask | 18.7 (9.2) | never* | 47.7 (10.6) | 8.4 (7.2) | never* |
| init_knn_global | 35.0 (5.9) | 13.5 (4.8) | 52.6 (4.6) | 16.1 (5.4) | 11.0 (4.9) |
| gate+init_knn_global | 58.1 (9.4) | 25.0 (9.0) | 62.1 (8.5) | 33.9 (11.3) | 17.0 (8.8) |
| init_knn_global OR timer | 38.1 (5.5) | 20.1 (5.5) | 67.6 (8.5) | 52.3 (8.5) | 41.7 (8.6) |
| gate+init_knn_global OR timer | 63.1 (9.9) | 30.5 (8.7) | 72.4 (10.7) | 52.8 (9.6) | 41.7 (8.6) |
| init_knn_pertask | never* | never* | never* | never* | never* |
| instr_gap_global | 25.4 (9.9) | 3.5 (12.1) | 35.0 (11.1) | 17.8 (9.3) | 43.2 (9.8) |
| gate+instr_gap_global | 57.5 (9.5) | 25.0 (9.0) | 65.8 (9.2) | 33.7 (8.8) | 43.2 (9.8) |
| instr_gap_global OR timer | 35.1 (10.3) | 20.4 (10.2) | 39.7 (10.7) | 52.3 (8.5) | 47.9 (7.7) |
| gate+instr_gap_global OR timer | 63.1 (9.9) | 30.5 (8.7) | 72.4 (10.7) | 49.4 (9.3) | 48.4 (9.5) |
| instr_gap_pertask | 31.1 (8.7) | 7.7 (9.4) | 35.2 (8.9) | 19.9 (6.1) | 38.5 (7.4) |
| samp_var_global | 52.6 (10.9) | 38.6 (9.3) | 55.9 (11.3) | 52.5 (9.7) | 43.8 (10.1) |
| gate+samp_var_global | 60.1 (9.3) | 38.6 (9.3) | 74.7 (11.3) | 52.5 (9.7) | 43.8 (10.1) |
| samp_var_global OR timer | 52.6 (10.9) | 38.6 (9.3) | 57.8 (10.1) | 52.3 (8.5) | 43.8 (10.1) |
| gate+samp_var_global OR timer | 63.1 (9.9) | 38.6 (9.3) | 74.7 (11.3) | 52.8 (9.6) | 43.8 (10.1) |
| samp_var_pertask | 37.8 (8.8) | 33.4 (10.2) | 50.8 (9.3) | 43.7 (8.0) | 37.1 (8.3) |
| samp_var_cum_global | 48.0 (10.2) | 44.5 (8.9) | 49.1 (10.2) | 50.3 (9.4) | 51.1 (11.0) |
| gate+samp_var_cum_global | 64.6 (8.9) | 45.5 (8.7) | 72.0 (10.6) | 47.9 (9.3) | 51.1 (11.0) |
| samp_var_cum_global OR timer | 48.0 (10.2) | 44.5 (8.9) | 49.1 (10.2) | 52.3 (8.5) | 51.1 (11.0) |
| gate+samp_var_cum_global OR timer | 67.5 (8.8) | 45.5 (8.7) | 72.8 (9.9) | 52.8 (9.6) | 51.1 (11.0) |
| samp_var_cum_pertask | 37.4 (7.3) | 36.0 (7.7) | 44.4 (7.5) | 41.1 (6.6) | 45.7 (7.5) |
| stac_energy_global | 57.9 (10.0) | 47.6 (7.8) | 61.0 (10.2) | 65.1 (8.2) | 63.8 (11.7) |
| gate+stac_energy_global | 70.3 (8.3) | 47.6 (7.8) | 77.0 (11.2) | 65.1 (8.2) | 63.8 (11.7) |
| stac_energy_global OR timer | 57.7 (9.7) | 47.6 (7.8) | 61.0 (10.2) | 65.1 (8.2) | 63.8 (11.7) |
| gate+stac_energy_global OR timer | 70.9 (9.0) | 47.6 (7.8) | 77.0 (11.2) | 65.1 (8.2) | 63.8 (11.7) |
| stac_energy_pertask | 43.9 (7.8) | 39.3 (8.0) | 58.5 (7.9) | 45.7 (6.8) | 57.5 (8.6) |
| stac_multi_global | 61.5 (9.9) | 50.3 (8.4) | 62.7 (10.2) | 68.3 (8.7) | 65.6 (10.9) |
| gate+stac_multi_global | 73.0 (9.0) | 50.3 (8.4) | 78.0 (11.1) | 68.3 (8.7) | 65.6 (10.9) |
| stac_multi_global OR timer | 61.5 (9.9) | 50.3 (8.4) | 63.9 (9.0) | 67.4 (7.3) | 65.6 (10.9) |
| gate+stac_multi_global OR timer | 73.0 (9.0) | 50.3 (8.4) | 78.0 (11.1) | 67.4 (7.3) | 65.6 (10.9) |
| stac_multi_pertask | 47.4 (7.8) | 42.3 (8.1) | 60.7 (9.8) | 48.6 (5.6) | 60.8 (8.0) |
| stac_cumsum_global | 61.6 (10.1) | 50.1 (8.1) | 62.7 (11.6) | 67.1 (8.7) | 65.5 (10.5) |
| gate+stac_cumsum_global | 73.0 (9.1) | 50.1 (8.1) | 77.9 (10.8) | 67.1 (8.7) | 65.5 (10.5) |
| stac_cumsum_global OR timer | 61.6 (10.1) | 50.1 (8.1) | 63.7 (9.4) | 67.5 (7.4) | 65.5 (10.5) |
| gate+stac_cumsum_global OR timer | 73.0 (9.1) | 50.1 (8.1) | 77.9 (10.8) | 67.5 (7.4) | 65.5 (10.5) |
| stac_cumsum_pertask | 47.0 (7.5) | 41.8 (7.7) | 60.6 (9.2) | 48.4 (5.8) | 60.2 (7.4) |
| step_index_global | 27.0 (5.0) | 17.6 (4.1) | 33.6 (6.5) | 30.9 (3.9) | 34.9 (5.5) |
| gate+step_index_global | 60.0 (9.3) | 30.1 (8.7) | 64.7 (9.5) | 42.3 (8.7) | 38.6 (9.4) |
| step_index_global OR timer | 37.2 (8.2) | 24.6 (7.8) | 35.2 (7.6) | 52.3 (8.5) | 42.2 (10.9) |
| gate+step_index_global OR timer | 64.2 (10.0) | 30.5 (8.7) | 72.4 (10.7) | 52.8 (9.6) | 42.2 (10.9) |
| step_index_pertask | never* | never* | never* | never* | never* |
| task_prior_global | 47.0 (6.0) | 18.2 (6.1) | 59.3 (8.5) | 26.9 (7.4) | never* |
| gate+task_prior_global | 58.1 (9.4) | 25.0 (9.0) | 62.1 (8.5) | 27.8 (7.4) | 14.3 (7.5) |
| task_prior_global OR timer | 47.0 (6.0) | 28.2 (7.7) | 59.3 (8.5) | 51.3 (9.3) | 42.2 (10.9) |
| gate+task_prior_global OR timer | 64.0 (9.8) | 30.4 (9.0) | 72.4 (10.7) | 52.8 (9.6) | 42.2 (10.9) |
| task_prior_pertask | never* | never* | never* | never* | never* |
| tce_global | 62.0 (10.3) | 41.0 (9.0) | 63.2 (11.7) | 66.2 (9.0) | 64.6 (11.7) |
| gate+tce_global | 66.5 (9.6) | 41.0 (9.0) | 77.9 (11.2) | 66.2 (9.0) | 64.6 (11.7) |
| tce_global OR timer | 62.0 (10.3) | 41.0 (9.0) | 65.1 (13.0) | 67.4 (8.7) | 63.3 (10.2) |
| gate+tce_global OR timer | 69.6 (9.6) | 41.0 (9.0) | 77.9 (11.2) | 67.2 (9.0) | 63.3 (10.2) |
| tce_pertask | 40.6 (8.3) | 33.6 (10.6) | 59.5 (8.0) | 40.7 (5.7) | 51.1 (9.4) |
| full_global | 69.6 ± 0.3 (9.4 ± 0.5) | 55.7 ± 0.7 (9.9 ± 0.2) | 73.4 ± 2.4 (10.0 ± 1.3) | 69.8 ± 0.6 (10.3 ± 0.7) | 69.3 ± 0.6 (9.9 ± 0.3) |
| gate+full_global | 75.1 ± 0.5 (8.7 ± 0.5) | 55.7 ± 0.7 (9.9 ± 0.2) | 78.2 ± 0.5 (10.8 ± 0.6) | 69.8 ± 0.6 (10.3 ± 0.7) | 69.3 ± 0.6 (9.9 ± 0.3) |
| full_global OR timer | 69.6 ± 0.3 (9.4 ± 0.5) | 55.7 ± 0.7 (9.9 ± 0.2) | 74.0 ± 2.9 (11.2 ± 0.6) | 69.8 ± 0.6 (10.3 ± 0.7) | 69.3 ± 0.6 (9.9 ± 0.3) |
| gate+full_global OR timer | 75.6 ± 0.1 (9.1 ± 0.1) | 55.7 ± 0.7 (9.9 ± 0.2) | 78.2 ± 0.5 (10.8 ± 0.6) | 69.8 ± 0.6 (10.3 ± 0.7) | 69.3 ± 0.6 (9.9 ± 0.3) |
| full_pertask | 50.4 ± 1.0 (7.6 ± 0.3) | 42.6 ± 1.8 (8.4 ± 0.4) | 69.2 ± 1.6 (8.7 ± 0.1) | 53.4 ± 0.7 (6.0 ± 0.8) | 62.3 ± 1.0 (7.5 ± 0.8) |
| feat_only_global | 66.3 ± 1.0 (9.8 ± 0.2) | 55.1 ± 0.5 (9.2 ± 0.2) | 64.5 ± 0.5 (8.9 ± 0.1) | 70.0 ± 0.6 (8.3 ± 0.1) | 68.7 ± 0.5 (11.3 ± 0.4) |
| gate+feat_only_global | 75.2 ± 0.3 (9.1 ± 0.2) | 55.1 ± 0.5 (9.2 ± 0.2) | 78.6 ± 0.5 (10.0 ± 0.5) | 70.0 ± 0.6 (8.3 ± 0.1) | 68.7 ± 0.5 (11.3 ± 0.4) |
| feat_only_global OR timer | 66.3 ± 1.0 (9.8 ± 0.2) | 55.1 ± 0.5 (9.2 ± 0.2) | 64.8 ± 0.8 (9.3 ± 1.0) | 70.0 ± 0.6 (8.3 ± 0.1) | 68.7 ± 0.5 (11.3 ± 0.4) |
| gate+feat_only_global OR timer | 75.2 ± 0.3 (9.1 ± 0.2) | 55.1 ± 0.5 (9.2 ± 0.2) | 78.6 ± 0.5 (10.0 ± 0.5) | 70.0 ± 0.6 (8.3 ± 0.1) | 68.7 ± 0.5 (11.3 ± 0.4) |
| feat_only_pertask | 49.4 ± 0.2 (7.4 ± 0.2) | 44.4 ± 0.6 (8.0 ± 0.9) | 61.0 ± 0.8 (8.7 ± 0.5) | 50.0 ± 0.7 (6.3 ± 0.6) | 61.6 ± 1.1 (7.0 ± 0.9) |
| lang_only_global | 45.9 ± 5.4 (8.0 ± 3.0) | 33.0 ± 0.3 (8.0 ± 0.2) | 61.9 ± 0.9 (6.0 ± 0.3) | 48.7 ± 7.1 (7.3 ± 3.3) | 40.9 ± 2.8 (8.1 ± 3.4) |
| gate+lang_only_global | 63.4 ± 0.5 (8.7 ± 0.2) | 34.0 ± 0.6 (8.2 ± 0.2) | 68.4 ± 0.5 (9.8 ± 0.3) | 52.9 ± 0.4 (8.8 ± 0.1) | 42.0 ± 1.0 (9.3 ± 1.3) |
| lang_only_global OR timer | 48.1 ± 2.0 (9.4 ± 0.6) | 33.0 ± 0.3 (8.0 ± 0.2) | 64.6 ± 0.3 (10.4 ± 0.6) | 52.6 ± 0.3 (9.0 ± 0.5) | 42.3 ± 0.2 (10.6 ± 0.5) |
| gate+lang_only_global OR timer | 65.1 ± 1.0 (9.0 ± 0.4) | 34.0 ± 0.6 (8.2 ± 0.2) | 72.4 ± 0.0 (10.7 ± 0.0) | 53.2 ± 0.7 (9.5 ± 0.3) | 43.0 ± 0.1 (10.1 ± 0.2) |
| lang_only_pertask | never* | never* | never* | never* | never* |
| safe_mlp_global | 62.4 ± 1.2 (9.5 ± 0.1) | 40.0 ± 2.5 (10.0 ± 0.1) | 63.2 ± 0.6 (9.6 ± 0.3) | 59.8 ± 1.2 (7.9 ± 0.4) | 60.4 ± 2.5 (10.8 ± 1.3) |
| gate+safe_mlp_global | 67.5 ± 1.2 (8.7 ± 0.3) | 40.0 ± 2.5 (10.0 ± 0.1) | 72.3 ± 1.4 (11.2 ± 0.2) | 59.8 ± 1.2 (7.9 ± 0.4) | 60.4 ± 2.5 (10.8 ± 1.3) |
| safe_mlp_global OR timer | 62.4 ± 1.2 (9.5 ± 0.1) | 40.0 ± 2.5 (10.0 ± 0.1) | 63.6 ± 0.2 (10.3 ± 1.0) | 59.8 ± 1.2 (7.9 ± 0.4) | 60.4 ± 2.5 (10.8 ± 1.3) |
| gate+safe_mlp_global OR timer | 68.1 ± 1.4 (8.8 ± 0.4) | 40.0 ± 2.5 (10.0 ± 0.1) | 73.3 ± 1.2 (11.2 ± 0.5) | 59.8 ± 1.2 (7.9 ± 0.4) | 60.4 ± 2.5 (10.8 ± 1.3) |
| safe_mlp_pertask | 39.6 ± 0.4 (8.3 ± 0.3) | 34.7 ± 0.7 (8.1 ± 1.0) | 55.9 ± 1.4 (8.2 ± 1.6) | 43.5 ± 3.5 (8.2 ± 1.8) | 47.8 ± 4.5 (9.7 ± 1.0) |
| safe_lstm_global | 70.3 ± 2.5 (9.2 ± 0.1) | 54.8 ± 1.9 (9.4 ± 0.5) | 73.0 ± 0.5 (11.0 ± 0.7) | 61.4 ± 2.9 (10.1 ± 0.4) | 57.1 ± 1.0 (8.7 ± 0.4) |
| gate+safe_lstm_global | 72.8 ± 0.5 (8.6 ± 0.3) | 54.8 ± 1.9 (9.4 ± 0.5) | 75.1 ± 0.8 (11.7 ± 0.3) | 62.7 ± 1.8 (10.1 ± 0.3) | 57.1 ± 1.0 (8.7 ± 0.4) |
| safe_lstm_global OR timer | 70.3 ± 2.5 (9.2 ± 0.1) | 54.8 ± 1.9 (9.4 ± 0.5) | 76.1 ± 0.6 (12.5 ± 0.3) | 61.4 ± 2.9 (10.1 ± 0.4) | 57.1 ± 1.0 (8.7 ± 0.4) |
| gate+safe_lstm_global OR timer | 74.0 ± 0.3 (9.7 ± 0.3) | 54.8 ± 1.9 (9.4 ± 0.5) | 76.0 ± 1.1 (12.0 ± 0.4) | 62.7 ± 1.8 (10.1 ± 0.3) | 57.1 ± 1.0 (8.7 ± 0.4) |
| safe_lstm_pertask | 52.3 ± 1.2 (9.0 ± 0.3) | 48.9 ± 1.2 (7.7 ± 0.7) | 67.9 ± 0.8 (9.2 ± 0.6) | 46.3 ± 2.1 (7.9 ± 1.3) | never* |
| stac_cumsum_tasknorm_global | 58.6 (10.5) | 46.6 (7.8) | 63.0 (8.9) | 65.1 (8.9) | 66.8 (11.5) |
| gate+stac_cumsum_tasknorm_global | 69.8 (9.4) | 46.6 (7.8) | 78.2 (12.1) | 63.9 (9.3) | 66.8 (11.5) |
| stac_cumsum_tasknorm_global OR timer | 58.6 (10.5) | 46.6 (7.8) | 64.5 (10.4) | 66.7 (8.0) | 66.8 (11.5) |
| gate+stac_cumsum_tasknorm_global OR timer | 72.5 (9.3) | 46.6 (7.8) | 78.2 (12.1) | 65.2 (8.7) | 66.8 (11.5) |
| stac_energy_tasknorm_global | 57.2 (11.1) | 45.6 (8.1) | 61.2 (10.9) | 63.3 (10.5) | 65.4 (12.4) |
| gate+stac_energy_tasknorm_global | 69.3 (9.1) | 45.6 (8.1) | 77.2 (11.3) | 63.3 (10.5) | 65.4 (12.4) |
| stac_energy_tasknorm_global OR timer | 57.2 (11.1) | 45.6 (8.1) | 61.2 (10.9) | 63.3 (10.5) | 65.4 (12.4) |
| gate+stac_energy_tasknorm_global OR timer | 71.6 (9.1) | 45.6 (8.1) | 77.2 (11.3) | 62.4 (8.9) | 65.4 (12.4) |
| rep_gate | 65.6 (7.7) | never* | 67.3 (8.9) | 54.0 (6.6) | 65.7 (2.6) |
| rep+gate+timer | 72.9 (9.7) | never* | 69.6 (8.9) | 68.9 (10.5) | 80.4 (12.0) |
| rep+gate+stac_cumsum_global OR timer | 78.0 (9.0) | never* | 69.6 (8.9) | 71.2 (7.7) | 85.9 (11.8) |
| rep+gate+stac_energy_global OR timer | 77.4 (9.3) | never* | 69.6 (8.9) | 68.9 (10.5) | 85.8 (11.6) |
| rep+gate+full_global OR timer | 79.8 ± 0.3 (9.3 ± 0.1) | never* | 69.6 ± 0.0 (8.9 ± 0.0) | 79.8 ± 0.7 (9.0 ± 0.2) | 86.8 ± 0.1 (10.3 ± 0.3) |
| rep+gate+feat_only_global OR timer | 78.3 ± 0.6 (9.2 ± 0.1) | never* | 69.6 ± 0.0 (8.9 ± 0.0) | 71.7 ± 5.0 (9.1 ± 1.4) | 86.2 ± 0.9 (10.1 ± 1.5) |
| rep+gate+lang_only_global OR timer | 74.4 ± 0.1 (9.1 ± 0.1) | never* | 69.6 ± 0.0 (8.9 ± 0.0) | 71.3 ± 2.1 (9.3 ± 1.1) | 80.4 ± 0.0 (12.0 ± 0.0) |
| rep+gate+safe_mlp_global OR timer | 74.8 ± 0.2 (9.4 ± 0.0) | never* | 69.6 ± 0.0 (8.9 ± 0.0) | 68.5 ± 0.9 (7.9 ± 0.2) | 82.1 ± 1.3 (9.3 ± 0.4) |
| rep+gate+safe_lstm_global OR timer | 79.7 ± 0.5 (9.5 ± 0.1) | never* | 69.6 ± 0.0 (8.9 ± 0.0) | 73.0 ± 1.6 (7.9 ± 0.1) | 83.6 ± 0.2 (9.1 ± 0.9) |

## All rule families, 5% budget (test saved (lost))

| rule | all40 | libero_10 | libero_spatial | libero_goal | libero_object |
|---|---|---|---|---|---|
| timer | 23.0 (4.3) | 12.0 (2.8) | 21.2 (5.6) | 35.3 (3.9) | 34.9 (3.9) |
| task_gate | 39.5 (4.3) | 3.2 (1.5) | 44.4 (0.6) | 15.9 (4.6) | 5.7 (3.9) |
| gate+timer | 42.4 (4.6) | 15.2 (4.2) | 65.6 (6.2) | 35.3 (3.9) | 34.9 (3.9) |
| acm_global | 18.2 (4.9) | 9.8 (4.8) | 2.4 (7.0) | 22.9 (4.3) | 0.0 (0.8) |
| gate+acm_global | 39.5 (4.3) | 10.2 (4.1) | 44.6 (2.2) | 21.6 (4.6) | 5.7 (3.9) |
| acm_global OR timer | 23.0 (4.3) | 12.6 (2.5) | 21.2 (5.6) | 35.3 (3.9) | 34.9 (3.9) |
| gate+acm_global OR timer | 42.4 (4.6) | 15.8 (3.9) | 65.6 (6.2) | 35.3 (3.9) | 34.9 (3.9) |
| acm_pertask | never* | never* | never* | never* | never* |
| hs0_logreg_global | 19.1 (4.3) | 6.6 (2.2) | 45.1 (5.0) | 9.2 (4.0) | 16.5 (3.4) |
| gate+hs0_logreg_global | 39.5 (4.3) | 7.3 (2.8) | 46.6 (1.7) | 15.9 (4.6) | 5.7 (3.9) |
| hs0_logreg_global OR timer | 26.4 (4.2) | 11.9 (2.2) | 45.1 (5.0) | 35.3 (3.9) | 34.9 (3.9) |
| gate+hs0_logreg_global OR timer | 42.4 (4.6) | 14.8 (3.5) | 65.6 (6.2) | 35.3 (3.9) | 34.9 (3.9) |
| hs0_logreg_pertask | never* | never* | never* | never* | never* |
| init_knn_global | 18.9 (1.9) | 5.0 (1.7) | 42.4 (0.9) | 6.1 (1.8) | 2.8 (1.9) |
| gate+init_knn_global | 39.5 (4.3) | 9.2 (3.9) | 47.5 (2.0) | 16.4 (6.1) | 5.6 (3.2) |
| init_knn_global OR timer | 24.8 (2.3) | 13.2 (2.8) | 57.3 (4.5) | 35.3 (3.9) | 34.9 (3.9) |
| gate+init_knn_global OR timer | 42.4 (4.6) | 15.2 (4.2) | 65.6 (6.2) | 35.3 (3.9) | 34.9 (3.9) |
| init_knn_pertask | never* | never* | never* | never* | never* |
| instr_gap_global | 13.8 (4.6) | 1.2 (4.9) | 27.9 (4.1) | 12.8 (5.1) | 34.2 (4.9) |
| gate+instr_gap_global | 39.5 (4.3) | 3.4 (2.3) | 55.4 (1.9) | 21.9 (5.1) | 34.2 (4.9) |
| instr_gap_global OR timer | 23.0 (4.3) | 12.0 (2.8) | 27.9 (4.1) | 35.3 (3.9) | 34.2 (4.9) |
| gate+instr_gap_global OR timer | 42.4 (4.6) | 15.2 (4.2) | 65.6 (6.2) | 33.5 (5.1) | 34.2 (4.9) |
| instr_gap_pertask | never* | never* | never* | never* | never* |
| samp_var_global | 31.8 (5.0) | 22.4 (4.2) | 52.3 (5.7) | 24.1 (3.9) | 21.1 (4.3) |
| gate+samp_var_global | 39.5 (4.3) | 22.4 (4.2) | 58.3 (2.8) | 16.9 (5.1) | 21.1 (4.3) |
| samp_var_global OR timer | 31.8 (5.0) | 22.4 (4.2) | 52.3 (5.7) | 35.3 (3.9) | 34.9 (3.9) |
| gate+samp_var_global OR timer | 42.4 (4.6) | 22.4 (4.2) | 68.0 (5.3) | 35.3 (3.9) | 34.9 (3.9) |
| samp_var_pertask | never* | never* | never* | never* | never* |
| samp_var_cum_global | 40.9 (5.1) | 36.2 (3.9) | 44.1 (5.1) | 36.4 (3.4) | 35.9 (5.7) |
| gate+samp_var_cum_global | 48.5 (4.2) | 36.2 (3.9) | 59.3 (2.0) | 36.4 (3.4) | 35.9 (5.7) |
| samp_var_cum_global OR timer | 40.9 (5.1) | 36.2 (3.9) | 44.1 (5.1) | 35.3 (3.9) | 35.9 (5.7) |
| gate+samp_var_cum_global OR timer | 48.5 (4.2) | 36.2 (3.9) | 65.6 (6.2) | 35.3 (3.9) | 35.9 (5.7) |
| samp_var_cum_pertask | never* | never* | never* | never* | never* |
| stac_energy_global | 48.1 (4.1) | 34.5 (4.2) | 58.7 (5.9) | 51.9 (3.2) | 56.5 (5.1) |
| gate+stac_energy_global | 53.3 (4.4) | 34.5 (4.2) | 64.1 (2.3) | 51.9 (3.2) | 56.5 (5.1) |
| stac_energy_global OR timer | 48.1 (4.1) | 34.5 (4.2) | 58.7 (5.9) | 51.9 (3.2) | 56.5 (5.1) |
| gate+stac_energy_global OR timer | 53.3 (4.4) | 34.5 (4.2) | 70.6 (4.7) | 51.9 (3.2) | 56.5 (5.1) |
| stac_energy_pertask | never* | never* | never* | never* | never* |
| stac_multi_global | 52.5 (4.4) | 36.1 (3.5) | 61.8 (5.6) | 56.7 (3.7) | 59.2 (5.3) |
| gate+stac_multi_global | 55.3 (4.2) | 36.1 (3.5) | 65.7 (2.7) | 56.7 (3.7) | 59.2 (5.3) |
| stac_multi_global OR timer | 52.5 (4.4) | 36.1 (3.5) | 61.8 (5.6) | 56.7 (3.7) | 59.2 (5.3) |
| gate+stac_multi_global OR timer | 55.3 (4.2) | 36.1 (3.5) | 72.3 (4.5) | 56.7 (3.7) | 59.2 (5.3) |
| stac_multi_pertask | never* | never* | never* | never* | never* |
| stac_cumsum_global | 52.4 (4.4) | 36.0 (3.6) | 61.7 (5.7) | 56.9 (3.8) | 59.0 (5.1) |
| gate+stac_cumsum_global | 55.2 (4.3) | 36.0 (3.6) | 65.0 (2.7) | 56.9 (3.8) | 59.0 (5.1) |
| stac_cumsum_global OR timer | 52.4 (4.4) | 36.0 (3.6) | 61.7 (5.7) | 56.9 (3.8) | 59.0 (5.1) |
| gate+stac_cumsum_global OR timer | 55.2 (4.3) | 36.0 (3.6) | 72.4 (4.8) | 56.9 (3.8) | 59.0 (5.1) |
| stac_cumsum_pertask | never* | never* | never* | never* | never* |
| step_index_global | 13.9 (1.7) | 17.6 (4.1) | 16.8 (1.3) | 30.9 (3.9) | 20.4 (0.8) |
| gate+step_index_global | 41.0 (4.1) | 17.6 (4.1) | 56.7 (2.4) | 30.9 (3.9) | 24.3 (4.6) |
| step_index_global OR timer | 25.5 (4.2) | 17.6 (4.1) | 26.2 (3.3) | 35.3 (3.9) | 34.9 (3.9) |
| gate+step_index_global OR timer | 42.7 (4.6) | 17.6 (4.1) | 65.6 (6.2) | 32.0 (5.0) | 34.9 (3.9) |
| step_index_pertask | never* | never* | never* | never* | never* |
| task_prior_global | 22.5 (2.0) | never* | 42.4 (0.6) | never* | never* |
| gate+task_prior_global | 41.0 (4.6) | 3.2 (1.5) | 44.4 (0.6) | 15.9 (4.6) | 5.7 (3.9) |
| task_prior_global OR timer | 30.3 (2.7) | 12.0 (2.8) | 49.8 (1.8) | 35.3 (3.9) | 34.9 (3.9) |
| gate+task_prior_global OR timer | 42.2 (4.6) | 15.2 (4.2) | 65.6 (6.2) | 35.3 (3.9) | 34.9 (3.9) |
| task_prior_pertask | never* | never* | never* | never* | never* |
| tce_global | 42.1 (5.4) | 22.9 (4.5) | 62.1 (5.9) | 55.5 (3.7) | 44.6 (4.9) |
| gate+tce_global | 43.7 (4.6) | 22.9 (4.5) | 63.8 (3.6) | 55.5 (3.7) | 44.6 (4.9) |
| tce_global OR timer | 42.1 (5.4) | 22.9 (4.5) | 63.6 (6.7) | 55.5 (3.7) | 44.6 (4.9) |
| gate+tce_global OR timer | 43.6 (4.9) | 22.9 (4.5) | 72.9 (5.2) | 55.5 (3.7) | 44.6 (4.9) |
| tce_pertask | never* | never* | never* | never* | never* |
| full_global | 59.6 ± 1.2 (4.5 ± 0.2) | 40.4 ± 4.8 (4.0 ± 1.1) | 68.8 ± 3.5 (5.6 ± 0.7) | 62.3 ± 0.8 (3.5 ± 0.2) | 62.8 ± 0.6 (4.4 ± 0.3) |
| gate+full_global | 59.9 ± 0.7 (4.6 ± 0.2) | 40.4 ± 4.8 (4.0 ± 1.1) | 70.1 ± 1.5 (5.0 ± 1.6) | 62.3 ± 0.8 (3.5 ± 0.2) | 62.8 ± 0.6 (4.4 ± 0.3) |
| full_global OR timer | 59.6 ± 1.2 (4.5 ± 0.2) | 40.4 ± 4.8 (4.0 ± 1.1) | 69.2 ± 3.7 (5.9 ± 0.7) | 62.3 ± 0.8 (3.5 ± 0.2) | 62.8 ± 0.6 (4.4 ± 0.3) |
| gate+full_global OR timer | 59.9 ± 0.7 (4.6 ± 0.2) | 40.4 ± 4.8 (4.0 ± 1.1) | 72.2 ± 0.6 (4.9 ± 0.5) | 62.3 ± 0.8 (3.5 ± 0.2) | 62.8 ± 0.6 (4.4 ± 0.3) |
| full_pertask | never* | never* | never* | never* | never* |
| feat_only_global | 58.0 ± 0.3 (4.9 ± 0.0) | 42.4 ± 2.8 (4.6 ± 0.6) | 61.5 ± 0.8 (5.3 ± 0.1) | 60.1 ± 0.9 (3.2 ± 0.2) | 61.1 ± 0.6 (4.3 ± 0.3) |
| gate+feat_only_global | 59.0 ± 1.9 (5.0 ± 0.1) | 42.4 ± 2.8 (4.6 ± 0.6) | 65.6 ± 0.7 (2.5 ± 0.3) | 60.1 ± 0.9 (3.2 ± 0.2) | 61.1 ± 0.6 (4.3 ± 0.3) |
| feat_only_global OR timer | 58.0 ± 0.3 (4.9 ± 0.0) | 42.4 ± 2.8 (4.6 ± 0.6) | 61.8 ± 1.2 (5.5 ± 0.5) | 60.1 ± 0.9 (3.2 ± 0.2) | 61.1 ± 0.6 (4.3 ± 0.3) |
| gate+feat_only_global OR timer | 59.0 ± 1.9 (5.0 ± 0.1) | 42.4 ± 2.8 (4.6 ± 0.6) | 70.3 ± 0.2 (4.4 ± 0.1) | 60.1 ± 0.9 (3.2 ± 0.2) | 61.1 ± 0.6 (4.3 ± 0.3) |
| feat_only_pertask | never* | never* | never* | never* | never* |
| lang_only_global | 39.7 ± 0.4 (4.4 ± 0.1) | 20.9 ± 0.8 (3.1 ± 0.2) | 61.9 ± 0.9 (6.0 ± 0.3) | 39.8 ± 1.1 (3.4 ± 0.1) | 37.6 ± 0.4 (4.3 ± 0.1) |
| gate+lang_only_global | 44.6 ± 0.7 (4.4 ± 0.0) | 20.9 ± 0.8 (3.1 ± 0.2) | 61.9 ± 0.9 (6.0 ± 0.3) | 39.8 ± 1.1 (3.4 ± 0.1) | 37.6 ± 0.4 (4.3 ± 0.1) |
| lang_only_global OR timer | 39.7 ± 0.4 (4.4 ± 0.1) | 20.9 ± 0.8 (3.1 ± 0.2) | 61.9 ± 0.9 (6.0 ± 0.3) | 39.8 ± 1.1 (3.4 ± 0.1) | 37.6 ± 0.4 (4.3 ± 0.1) |
| gate+lang_only_global OR timer | 44.6 ± 0.7 (4.4 ± 0.0) | 20.9 ± 0.8 (3.1 ± 0.2) | 65.6 ± 0.0 (6.2 ± 0.0) | 39.8 ± 1.1 (3.4 ± 0.1) | 37.6 ± 0.4 (4.3 ± 0.1) |
| lang_only_pertask | never* | never* | never* | never* | never* |
| safe_mlp_global | 39.3 ± 2.2 (3.9 ± 0.4) | 21.3 ± 7.2 (4.4 ± 0.2) | 51.2 ± 3.3 (4.7 ± 0.6) | 49.9 ± 2.0 (3.6 ± 0.1) | 49.1 ± 3.7 (4.5 ± 0.5) |
| gate+safe_mlp_global | 46.2 ± 2.4 (4.8 ± 0.1) | 21.3 ± 7.2 (4.4 ± 0.2) | 57.2 ± 2.2 (2.4 ± 0.9) | 49.9 ± 2.0 (3.6 ± 0.1) | 49.1 ± 3.7 (4.5 ± 0.5) |
| safe_mlp_global OR timer | 39.3 ± 2.2 (3.9 ± 0.4) | 21.3 ± 7.2 (4.4 ± 0.2) | 51.2 ± 3.3 (4.7 ± 0.6) | 49.9 ± 2.0 (3.6 ± 0.1) | 49.1 ± 3.7 (4.5 ± 0.5) |
| gate+safe_mlp_global OR timer | 46.2 ± 2.4 (4.8 ± 0.1) | 21.5 ± 7.0 (4.0 ± 0.5) | 65.6 ± 0.0 (6.2 ± 0.0) | 49.9 ± 2.0 (3.6 ± 0.1) | 49.1 ± 3.7 (4.5 ± 0.5) |
| safe_mlp_pertask | never* | never* | never* | never* | never* |
| safe_lstm_global | 58.9 ± 1.8 (4.8 ± 0.2) | 46.1 ± 1.1 (5.2 ± 1.4) | 68.8 ± 1.0 (5.9 ± 0.7) | 54.4 ± 4.3 (5.1 ± 0.7) | 51.9 ± 2.4 (4.0 ± 0.7) |
| gate+safe_lstm_global | 60.1 ± 1.5 (4.7 ± 0.2) | 46.1 ± 1.1 (5.2 ± 1.4) | 68.8 ± 1.0 (5.9 ± 0.7) | 54.4 ± 4.3 (5.1 ± 0.7) | 51.9 ± 2.4 (4.0 ± 0.7) |
| safe_lstm_global OR timer | 58.9 ± 1.8 (4.8 ± 0.2) | 46.1 ± 1.1 (5.2 ± 1.4) | 68.8 ± 1.0 (5.9 ± 0.7) | 54.4 ± 4.3 (5.1 ± 0.7) | 51.9 ± 2.4 (4.0 ± 0.7) |
| gate+safe_lstm_global OR timer | 60.1 ± 1.5 (4.7 ± 0.2) | 46.1 ± 1.1 (5.2 ± 1.4) | 71.8 ± 0.4 (5.9 ± 0.3) | 54.4 ± 4.3 (5.1 ± 0.7) | 51.9 ± 2.4 (4.0 ± 0.7) |
| safe_lstm_pertask | never* | never* | never* | never* | never* |
| stac_cumsum_tasknorm_global | 46.9 (5.3) | 32.8 (3.6) | 62.2 (6.7) | 57.2 (4.3) | 60.3 (4.3) |
| gate+stac_cumsum_tasknorm_global | 51.2 (4.3) | 32.8 (3.6) | 64.9 (3.1) | 57.2 (4.3) | 60.3 (4.3) |
| stac_cumsum_tasknorm_global OR timer | 46.9 (5.3) | 32.8 (3.6) | 62.2 (6.7) | 57.2 (4.3) | 60.3 (4.3) |
| gate+stac_cumsum_tasknorm_global OR timer | 51.2 (4.3) | 32.8 (3.6) | 71.6 (5.5) | 57.2 (4.3) | 60.3 (4.3) |
| stac_energy_tasknorm_global | 45.4 (4.9) | 34.4 (3.6) | 59.1 (6.2) | 51.7 (3.5) | 55.6 (3.7) |
| gate+stac_energy_tasknorm_global | 49.4 (4.2) | 34.4 (3.6) | 64.1 (2.7) | 51.7 (3.5) | 55.6 (3.7) |
| stac_energy_tasknorm_global OR timer | 45.4 (4.9) | 34.4 (3.6) | 59.1 (6.2) | 51.7 (3.5) | 55.6 (3.7) |
| gate+stac_energy_tasknorm_global OR timer | 49.4 (4.2) | 34.4 (3.6) | 70.4 (4.6) | 51.7 (3.5) | 55.6 (3.7) |
| rep_gate | never* | never* | never* | never* | 65.7 (2.6) |
| rep+gate+timer | never* | never* | never* | never* | 74.6 (3.9) |
| rep+gate+stac_cumsum_global OR timer | never* | never* | never* | never* | 78.5 (4.1) |
| rep+gate+stac_energy_global OR timer | never* | never* | never* | never* | 77.4 (4.1) |
| rep+gate+full_global OR timer | never* | never* | never* | never* | 79.1 ± 1.2 (3.5 ± 0.2) |
| rep+gate+feat_only_global OR timer | never* | never* | never* | never* | 77.8 ± 0.6 (4.2 ± 0.2) |
| rep+gate+lang_only_global OR timer | never* | never* | never* | never* | 75.7 ± 1.2 (4.2 ± 0.3) |
| rep+gate+safe_mlp_global OR timer | never* | never* | never* | never* | 75.4 ± 0.5 (3.8 ± 0.3) |
| rep+gate+safe_lstm_global OR timer | never* | never* | never* | never* | 79.0 ± 0.5 (4.4 ± 0.3) |

## AUC20 of all rule families (optimistic)

| rule | all40 | libero_10 | libero_spatial | libero_goal | libero_object |
|---|---|---|---|---|---|
| timer | 28.4 | 23.1 | 18.7 | 43.8 | 37.0 |
| task_gate | 52.0 | 24.3 | 57.1 | 24.9 | 12.7 |
| gate+timer | 57.3 | 29.7 | 66.2 | 47.4 | 39.7 |
| acm_global | 23.3 | 12.7 | 3.6 | 24.4 | 0.7 |
| gate+acm_global | 52.9 | 26.7 | 57.2 | 34.3 | 12.7 |
| acm_global OR timer | 31.9 | 23.7 | 19.1 | 44.3 | 37.0 |
| gate+acm_global OR timer | 57.4 | 30.4 | 66.2 | 48.0 | 39.7 |
| acm_pertask | 10.6 | 9.1 | 4.0 | 19.1 | 4.5 |
| hs0_logreg_global | 27.3 | 15.4 | 43.0 | 16.4 | 24.1 |
| gate+hs0_logreg_global | 52.4 | 26.4 | 58.5 | 28.0 | 25.7 |
| hs0_logreg_global OR timer | 37.5 | 27.1 | 51.7 | 44.5 | 43.3 |
| gate+hs0_logreg_global OR timer | 57.4 | 31.1 | 66.5 | 47.7 | 44.0 |
| hs0_logreg_pertask | 11.5 | 8.9 | 23.7 | 6.8 | 9.5 |
| init_knn_global | 38.1 | 17.5 | 54.3 | 19.8 | 15.9 |
| gate+init_knn_global | 52.5 | 26.6 | 60.4 | 27.7 | 20.0 |
| init_knn_global OR timer | 44.9 | 25.2 | 61.1 | 44.4 | 39.4 |
| gate+init_knn_global OR timer | 57.4 | 30.8 | 66.9 | 47.7 | 40.7 |
| init_knn_pertask | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| instr_gap_global | 18.5 | 1.9 | 28.8 | 15.1 | 35.3 |
| gate+instr_gap_global | 52.6 | 24.4 | 63.3 | 30.1 | 35.6 |
| instr_gap_global OR timer | 30.1 | 23.2 | 32.9 | 44.1 | 44.4 |
| gate+instr_gap_global OR timer | 57.3 | 29.7 | 66.9 | 47.7 | 44.7 |
| instr_gap_pertask | 18.9 | 4.3 | 21.7 | 15.0 | 25.5 |
| samp_var_global | 36.6 | 31.1 | 44.5 | 36.3 | 31.2 |
| gate+samp_var_global | 55.4 | 33.3 | 66.9 | 38.8 | 32.4 |
| samp_var_global OR timer | 39.6 | 32.0 | 47.4 | 47.2 | 42.4 |
| gate+samp_var_global OR timer | 57.5 | 34.0 | 68.6 | 48.3 | 42.8 |
| samp_var_pertask | 22.8 | 17.0 | 30.0 | 28.1 | 26.6 |
| samp_var_cum_global | 41.1 | 38.1 | 41.5 | 41.5 | 38.4 |
| gate+samp_var_cum_global | 61.2 | 42.3 | 67.2 | 44.4 | 39.4 |
| samp_var_cum_global OR timer | 43.0 | 38.5 | 44.1 | 48.5 | 42.4 |
| gate+samp_var_cum_global OR timer | 62.4 | 42.4 | 68.6 | 51.3 | 42.9 |
| samp_var_cum_pertask | 25.7 | 23.3 | 29.9 | 30.4 | 30.7 |
| stac_energy_global | 49.1 | 41.7 | 51.9 | 55.2 | 54.8 |
| gate+stac_energy_global | 66.2 | 44.3 | 70.5 | 58.1 | 55.8 |
| stac_energy_global OR timer | 50.4 | 42.6 | 53.9 | 57.7 | 56.5 |
| gate+stac_energy_global OR timer | 66.3 | 44.7 | 71.7 | 59.9 | 57.0 |
| stac_energy_pertask | 28.8 | 25.7 | 37.2 | 34.5 | 34.3 |
| stac_multi_global | 52.5 | 43.9 | 53.7 | 56.6 | 57.5 |
| gate+stac_multi_global | 67.1 | 45.6 | 71.1 | 59.1 | 58.5 |
| stac_multi_global OR timer | 54.0 | 44.7 | 55.7 | 59.7 | 58.9 |
| gate+stac_multi_global OR timer | 67.3 | 45.9 | 72.5 | 61.6 | 59.6 |
| stac_multi_pertask | 30.6 | 26.8 | 32.3 | 39.3 | 38.0 |
| stac_cumsum_global | 52.4 | 43.6 | 53.4 | 56.2 | 58.0 |
| gate+stac_cumsum_global | 67.1 | 45.6 | 71.0 | 58.5 | 58.8 |
| stac_cumsum_global OR timer | 53.9 | 44.5 | 55.3 | 59.5 | 59.3 |
| gate+stac_cumsum_global OR timer | 67.3 | 45.9 | 72.2 | 61.4 | 59.9 |
| stac_cumsum_pertask | 31.2 | 27.2 | 34.2 | 39.0 | 39.5 |
| step_index_global | 26.4 | 22.1 | 28.2 | 32.3 | 32.6 |
| gate+step_index_global | 54.9 | 30.3 | 62.7 | 38.1 | 35.4 |
| step_index_global OR timer | 32.3 | 24.8 | 31.2 | 44.6 | 37.9 |
| gate+step_index_global OR timer | 58.2 | 31.6 | 66.5 | 48.2 | 40.5 |
| step_index_pertask | 5.6 | 14.8 | 0.0 | 12.7 | 5.2 |
| task_prior_global | 45.2 | 20.6 | 51.4 | 18.9 | 11.4 |
| gate+task_prior_global | 52.9 | 25.4 | 57.2 | 26.7 | 16.0 |
| task_prior_global OR timer | 51.5 | 27.9 | 59.9 | 45.3 | 39.2 |
| gate+task_prior_global OR timer | 57.6 | 30.3 | 66.2 | 47.8 | 40.2 |
| task_prior_pertask | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| tce_global | 45.3 | 33.7 | 49.4 | 53.3 | 49.2 |
| gate+tce_global | 59.6 | 35.1 | 69.3 | 55.5 | 49.9 |
| tce_global OR timer | 48.5 | 34.8 | 52.4 | 58.3 | 54.7 |
| gate+tce_global OR timer | 60.9 | 36.3 | 71.2 | 59.7 | 55.1 |
| tce_pertask | 25.7 | 16.9 | 38.4 | 37.0 | 29.1 |
| full_global | 61.4 | 45.9 | 63.0 | 60.4 | 61.9 |
| gate+full_global | 69.6 | 47.6 | 71.8 | 62.6 | 62.5 |
| full_global OR timer | 62.2 | 46.6 | 64.9 | 62.0 | 63.0 |
| gate+full_global OR timer | 69.7 | 47.9 | 72.7 | 63.5 | 63.4 |
| full_pertask | 33.3 | 26.8 | 41.3 | 41.0 | 40.9 |
| feat_only_global | 56.7 | 46.6 | 55.8 | 60.3 | 59.4 |
| gate+feat_only_global | 68.5 | 48.0 | 72.2 | 62.3 | 60.1 |
| feat_only_global OR timer | 57.7 | 47.3 | 57.2 | 61.5 | 60.5 |
| gate+feat_only_global OR timer | 68.5 | 48.5 | 73.1 | 62.9 | 60.8 |
| feat_only_pertask | 33.2 | 28.3 | 37.0 | 38.9 | 41.8 |
| lang_only_global | 43.6 | 28.1 | 54.3 | 43.2 | 36.1 |
| gate+lang_only_global | 59.6 | 34.2 | 64.9 | 47.3 | 39.1 |
| lang_only_global OR timer | 45.1 | 28.7 | 56.7 | 46.5 | 38.4 |
| gate+lang_only_global OR timer | 59.9 | 34.3 | 66.5 | 50.0 | 41.2 |
| lang_only_pertask | 6.0 | 15.2 | 0.0 | 14.2 | 0.0 |
| safe_mlp_global | 49.2 | 31.6 | 52.2 | 53.7 | 51.4 |
| gate+safe_mlp_global | 61.9 | 33.9 | 66.2 | 55.7 | 52.1 |
| safe_mlp_global OR timer | 50.2 | 32.6 | 53.3 | 55.1 | 53.0 |
| gate+safe_mlp_global OR timer | 62.1 | 34.8 | 67.5 | 56.6 | 53.4 |
| safe_mlp_pertask | 25.9 | 21.9 | 37.0 | 31.9 | 28.1 |
| safe_lstm_global | 61.1 | 48.5 | 65.0 | 53.3 | 52.7 |
| gate+safe_lstm_global | 67.6 | 49.2 | 69.9 | 56.2 | 53.1 |
| safe_lstm_global OR timer | 61.5 | 48.6 | 66.5 | 55.3 | 54.9 |
| gate+safe_lstm_global OR timer | 67.8 | 49.3 | 71.1 | 57.6 | 55.4 |
| safe_lstm_pertask | 29.7 | 31.3 | 38.6 | 30.6 | 24.6 |
| stac_cumsum_tasknorm_global | 47.6 | 41.2 | 51.3 | 54.0 | 59.2 |
| gate+stac_cumsum_tasknorm_global | 64.9 | 43.2 | 69.9 | 56.8 | 59.9 |
| stac_cumsum_tasknorm_global OR timer | 50.1 | 41.9 | 54.3 | 58.5 | 60.5 |
| gate+stac_cumsum_tasknorm_global OR timer | 65.5 | 43.3 | 71.3 | 60.6 | 60.9 |
| stac_energy_tasknorm_global | 45.7 | 40.2 | 50.7 | 51.6 | 56.1 |
| gate+stac_energy_tasknorm_global | 64.2 | 42.6 | 70.2 | 54.6 | 57.3 |
| stac_energy_tasknorm_global OR timer | 48.3 | 40.7 | 53.1 | 55.5 | 57.8 |
| gate+stac_energy_tasknorm_global OR timer | 64.7 | 42.7 | 71.5 | 57.5 | 58.3 |
| rep_gate | 40.4 | 18.6 | 37.3 | 36.1 | 57.3 |
| rep+gate+timer | 49.6 | 19.8 | 44.3 | 49.9 | 68.6 |
| rep+gate+stac_cumsum_global OR timer | 52.0 | 21.1 | 46.1 | 54.0 | 72.7 |
| rep+gate+stac_energy_global OR timer | 51.7 | 20.8 | 45.4 | 53.4 | 72.2 |
| rep+gate+full_global OR timer | 52.6 | 20.8 | 45.7 | 54.6 | 74.1 |
| rep+gate+feat_only_global OR timer | 52.3 | 20.8 | 46.1 | 54.3 | 73.3 |
| rep+gate+lang_only_global OR timer | 50.5 | 20.2 | 44.5 | 50.9 | 68.8 |
| rep+gate+safe_mlp_global OR timer | 50.6 | 20.2 | 44.4 | 51.4 | 70.8 |
| rep+gate+safe_lstm_global OR timer | 51.9 | 21.0 | 44.8 | 52.0 | 71.7 |

## Realised test loss far above budget (> 1.5 x B) at chosen points (main rows)

none

## Sanity checks

- all40: never 0.0 / 0.0, oracle_start 0.0 / 100.0. (D1) nesting: 0 violations in 596 (combination, contained family) checks, both budgets. (D2) timer, 14 alphas x 5 folds: 11613 test aborts (2907 successes); aborted at or before the task's quantile Q: 0; aborted with L <= Q: 0; abort call != floor(Q)+1: 0; at or before the task's shortest train+val success: 0; timer off (< 5 successes) for 5 task x folds (pick_up_the_black_bowl_on_the_ramekin_an). (D3) failure time 26048 calls = 722 failures x step limit (libero_10: 312 x 50, libero_goal: 126 x 30, libero_object: 70 x 28, libero_spatial: 214 x 22) = 26048; analysis denominator 26048; failures not at the limit: 0 -> OK. (D4) replicate gate from twin_pairs.csv: 252 discordant / 3278 successes = 7.69 % vs analysis 7.69 %; failure time saved 65.63 % vs 65.63 % -> OK. STAC task-norm pooled fallback: 10 of 400 task x folds (both tasknorm detectors).
- libero_10: never 0.0 / 0.0, oracle_start 0.0 / 100.0. (D1) nesting: 0 violations in 596 (combination, contained family) checks, both budgets. (D2) timer, 14 alphas x 5 folds: 5199 test aborts (831 successes); aborted at or before the task's quantile Q: 0; aborted with L <= Q: 0; abort call != floor(Q)+1: 0; at or before the task's shortest train+val success: 0; timer off (< 5 successes) for 0 task x folds (none). (D3) failure time 15600 calls = 312 failures x step limit (libero_10: 312 x 50) = 15600; analysis denominator 15600; failures not at the limit: 0 -> OK. (D4) replicate gate from twin_pairs.csv: 100 discordant / 688 successes = 14.53 % vs analysis 14.53 %; failure time saved 67.95 % vs 67.95 % -> OK. STAC task-norm pooled fallback: 0 of 100 task x folds (both tasknorm detectors).
- libero_spatial: never 0.0 / 0.0, oracle_start 0.0 / 100.0. (D1) nesting: 0 violations in 596 (combination, contained family) checks, both budgets. (D2) timer, 14 alphas x 5 folds: 2242 test aborts (576 successes); aborted at or before the task's quantile Q: 0; aborted with L <= Q: 0; abort call != floor(Q)+1: 0; at or before the task's shortest train+val success: 0; timer off (< 5 successes) for 5 task x folds (pick_up_the_black_bowl_on_the_ramekin_an). (D3) failure time 4708 calls = 214 failures x step limit (libero_spatial: 214 x 22) = 4708; analysis denominator 4708; failures not at the limit: 0 -> OK. (D4) replicate gate from twin_pairs.csv: 70 discordant / 786 successes = 8.91 % vs analysis 8.91 %; failure time saved 67.29 % vs 67.29 % -> OK. STAC task-norm pooled fallback: 10 of 100 task x folds (both tasknorm detectors).
- libero_goal: never 0.0 / 0.0, oracle_start 0.0 / 100.0. (D1) nesting: 0 violations in 596 (combination, contained family) checks, both budgets. (D2) timer, 14 alphas x 5 folds: 2397 test aborts (684 successes); aborted at or before the task's quantile Q: 0; aborted with L <= Q: 0; abort call != floor(Q)+1: 0; at or before the task's shortest train+val success: 0; timer off (< 5 successes) for 0 task x folds (none). (D3) failure time 3780 calls = 126 failures x step limit (libero_goal: 126 x 30) = 3780; analysis denominator 3780; failures not at the limit: 0 -> OK. (D4) replicate gate from twin_pairs.csv: 58 discordant / 874 successes = 6.64 % vs analysis 6.64 %; failure time saved 53.97 % vs 53.97 % -> OK. STAC task-norm pooled fallback: 0 of 100 task x folds (both tasknorm detectors).
- libero_object: never 0.0 / 0.0, oracle_start 0.0 / 100.0. (D1) nesting: 0 violations in 596 (combination, contained family) checks, both budgets. (D2) timer, 14 alphas x 5 folds: 1775 test aborts (816 successes); aborted at or before the task's quantile Q: 0; aborted with L <= Q: 0; abort call != floor(Q)+1: 0; at or before the task's shortest train+val success: 0; timer off (< 5 successes) for 0 task x folds (none). (D3) failure time 1960 calls = 70 failures x step limit (libero_object: 70 x 28) = 1960; analysis denominator 1960; failures not at the limit: 0 -> OK. (D4) replicate gate from twin_pairs.csv: 24 discordant / 930 successes = 2.58 % vs analysis 2.58 %; failure time saved 65.71 % vs 65.71 % -> OK. STAC task-norm pooled fallback: 0 of 100 task x folds (both tasknorm detectors).
- Independent recomputation (`scripts/opv_check.py`) of `all40:stac_single:0.10` (global tau, no gate): 332 successes lost, 16039 failure calls saved; analysis 332, 16039; match = True.
- Leave-one-out conformal thresholds: v2's fast implementation checked against brute force at start-up.

## Files

`results/opvalue_own/`: `frontier.csv` (every grid point; rep = 1 for replicate-gate rules), `selected.csv` (val-selected points, both budgets, val_loo and val_in), `bootstrap.csv`, `replicate_gate_subsets.csv`, `sanity.json`, `fig/frontier_own.{png,pdf}` (`scripts/opv_own_plot.py`).

