# Screening batch 1 (exp-M0) — dev data only

Commit(s) of the `git_checkpoint.sh` call(s) before the batch: **42ae693, fa57710**. Prediction for this batch: Q35 in `predictions.tsv` (lead's, commit 25810c0). Variants screened in this batch: **30** (+ 10 reference rows). No test fold was read by any screening run. All numbers x100 / %. † = provisional reference cell (GPU-0 originals / re-run incomplete).

## Summary (written after reading the results; dev data only)

- **Screened:** 30 variants in 7 directions — D1 10, D2 6, D3 4, D5 3, D6 2, D7 3, D13 2 — plus 10 reference rows.
  Every variant ran on all five settings and both protocols, all within the 20 CPU-minute budget (largest:
  d1_rank_all_tstd 565 s, d1_gru2_tstd 479 s, d13_stack_gbt 328 s); no errors, nothing over budget.
  Batch 1 = commit 42ae693 (references + D1–D7); the D13 sub-batch = commit fa57710 (registered after the D1
  results, because its D1 member is the best D1 variant of the dev screen).
- **Promotion rule (§4b):** (A) no variant is above ActProbe† on the seen-mean dev same-task AUROC (q .25); the
  closest is d13_stack_gbt 67.3 vs 67.6† (−0.3; +4.0 over STAC-Single 63.3) and d1_gbt_all_tstd 66.3 (−1.3).
  (B) one variant is formally above gate + timer + ActProbe† on the seen-mean decision value: d1_gbt_all_tstd 47.8
  vs 47.7† (+0.1, realised loss 10.7 vs 10.7) — a margin far inside the noise of these dev sets; d13_stack_gbt
  47.4 (−0.3). Both comparisons are against PROVISIONAL references (all five J2 benchmarks incomplete).
- **Unseen protocol (task-disjoint dev; no ActProbe row):** best d1_gru2_tstd 67.4 and d13_stack_lin 67.2 vs
  STAC-Single 65.2 (+2.2 / +2.0); most learned variants are at or below STAC-Single there.
- **Pattern of the losses (per setting):** the learned variants win against STAC-Single where STAC is weak
  (OpenVLA seen: STAC 53.6, d13_stack_gbt 78.7, d1_gbt_all_tstd 76.8, ActProbe† 74.0; GR00T seen: 69.9 / 69.8 vs
  STAC 65.2, ActProbe† 65.9) and lose where data are few or STAC is strong (π0 seen: STAC 67.3, best learned
  60–66; π0.5 multi-stage seen: STAC 67.9, ActProbe† 71.6, d1_gbt_all_tstd 60.5, d13_stack_gbt 64.2). The
  training-free sequential statistics (D2) are within ±2 of STAC-Single on the seen mean (CUSUM per task 64.9,
  Page–Hinkley 64.3); the per-task-referenced ones have the lowest false-alarm spreads of all rows (CUSUM / EWMA / Page–Hinkley / e-process 8–12, pooled-reference CUSUM 16.8, ActProbe† 29.0), but add nothing to decision
  value (43–45 vs gate + timer 43.5). D3 as formulated fails: the cumulative success hazard ranks the wrong way
  (37.9; a still-running episode with a high success hazard is about to succeed), and neither its negation (49.7,
  added after the π0 smoke run) nor the frozen-covariate remaining-failure probability (55.6) recovers the
  signal. D5 bands with instruction neighbours are worse than with pooled shrinkage (58.6 vs 60.3). D7
  self-referencing loses 1.5–3.4 against STAC-Single: the first calls already carry part of the evidence.
- **Decision value:** gate + timer alone saves 43.5 % of failing time at the 10 % budget (seen mean); the best
  detectors add 3–4 points (ActProbe† 47.7, d1_gbt_all_tstd 47.8, d13_stack_gbt 47.4); on π0.5 multi-stage
  every rule ends at 38.0 with 17.1 % realised loss (the detector component is never selected and the dev set
  of 150 episode-folds overshoots the budget); on π0 gate + timer (63.6) is not beaten by any detector rule.

## Caveats that affect how these numbers can be read

1. **The dev part favours the saved references.** ActProbe, the action-only probe and the round-3 models chose
   their checkpoints on exactly this validation part (round-3's ev_bal10 by the same-task AUROC itself). For
   orientation only (numbers already in `results/audit_CV/summary.md` and `results/runlevel/summary.md`, no new
   test read): seen-mean RUN q .25 moves from test folds to dev by +3.2 for ActProbe (64.4 → 67.6†), +2.9 for
   action-only (65.6 → 68.5†), +5.3 for ev_bal10 (66.5 → 71.8†), and by −1.8 for STAC-Single, which selects
   nothing (65.1 → 63.3). A variant screened here would be expected to move like STAC-Single. The dev gap to
   ActProbe is therefore probably overstated by a few points; a fair reference row needs ActProbe retrained with a
   selection split separate from dev (not done; it needs the GPU).
2. **The dev sets are small.** Same-task pairs on the seen dev parts: π0 208, OpenVLA 371, GR00T 9,545,
   π0.5-S 483, π0.5-L 190; ActProbe's own seed spread on them is up to 4 points per cell (π0 57.9–61.5,
   OpenVLA 71.4–75.5). Seen-mean differences of 1–2 points are not distinguishable from noise; only GR00T has
   enough pairs for a per-setting statement.
3. **Selection over all folds.** Every dev episode is a test episode of another fold (seen: 46–48 % of all
   episodes are dev somewhere; unseen: 100 %). Choosing variants by dev means uses outcomes that the final
   cross-validated test also scores (README).
4. **Smoke test.** Each variant was run once on π0 dev before batch 1 (`--no-record`, not in screen.tsv); it
   motivated one added variant (d3_negcumhaz2) and nothing else was changed.


## Leaderboard


30 variants screened (40 rows in screen.tsv; the latest row per name is shown). Dev = validation part of each seen training fold / task-disjoint held-out training group of each unseen fold (src/method/data.py). All values x100 / %. Sorted by the mean dev same-task AUROC (RUN, q = 0.25) over the five SEEN settings (the only cells with an ActProbe reference).

**† = PROVISIONAL**: a reference cell computed (partly) from GPU-0 original runs, or of a benchmark whose re-run is not complete (results/gpu0_rerun/valid/<group>/STATUS.json). Every Δ / promotion against a † reference is provisional too. Means over settings are given over all settings (with †) and over the settings whose reference is valid (ActProbe: 0 of 5 seen settings valid: that mean is not available yet).

**Promotion rule (§4b)**: (A) seen-mean RUN q.25 above ActProbe (67.6†) AND above STAC-Single (63.3); or (B) seen-mean decision value (gate + timer + alarm, 10 % budget) above gate + timer + ActProbe (47.7†). Unseen mean RUN q.25 of STAC-Single: 65.2 (ActProbe has no score on the task-disjoint unseen dev).

| # | variant | D | seen RUN.25 | Δ ActProbe† | Δ STAC | seen RUN.50 | seen paper | seen dec10 (lost) | Δ dec10 vs gate+timer+ActProbe† | seen FA sd / worst | unseen RUN.25 | Δ STAC (unseen) | unseen paper | A | B | CPU s | status / coverage | commit |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | d13_stack_gbt | D13 | 67.3 | -0.3 | +4.0 | 68.5 | 82.4 | 47.4 (10.5) | -0.3 | 16.7 / 49.3 | 64.6 | -0.6 | 68.3 | – | – | 328.4 | ok / 5/5 settings; protocols seen+unseen | fa57710 |
| 2 | d13_stack_lin | D13 | 66.5 | -1.1 | +3.2 | 68.5 | 81.2 | 45.7 (11.6) | -2.0 | 12.1 / 37.7 | 67.2 | +2.0 | 71.2 | – | – | 163.7 | ok / 5/5 settings; protocols seen+unseen | fa57710 |
| 3 | d1_gbt_all_tstd | D1 | 66.3 | -1.3 | +3.0 | 66.5 | 81.5 | 47.8 (10.7) | +0.1 | 16.3 / 50.2 | 60.7 | -4.4 | 65.8 | – | yes† | 263.7 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 4 | d6_cross_rank | D6 | 65.5 | -2.0 | +2.3 | 69.5 | 79.4 | 43.9 (10.5) | -3.8 | 18.3 / 56.0 | 65.3 | +0.1 | 69.0 | – | – | 258.3 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 5 | d1_gru2_tstd | D1 | 64.9 | -2.6 | +1.7 | 68.9 | 79.6 | 45.1 (10.4) | -2.6 | 13.2 / 40.2 | 67.4 | +2.3 | 71.3 | – | – | 479.1 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 6 | d2_cusum_task | D2 | 64.9 | -2.7 | +1.6 | 62.6 | 80.3 | 43.8 (11.6) | -3.9 | 11.1 / 34.0 | 63.9 | -1.3 | 67.2 | – | – | 5.4 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 7 | d1_bal_all_tstd | D1 | 64.7 | -2.9 | +1.4 | 66.2 | 80.5 | 45.7 (11.0) | -2.0 | 10.1 / 30.0 | 64.6 | -0.5 | 70.0 | – | – | 105.6 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 8 | d1_gbt2_tstd | D1 | 64.5 | -3.1 | +1.2 | 62.7 | 81.7 | 46.6 (11.1) | -1.1 | 13.6 / 40.3 | 64.5 | -0.7 | 69.9 | – | – | 152.5 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 9 | d2_ph_task | D2 | 64.3 | -3.2 | +1.0 | 64.0 | 80.4 | 43.6 (11.3) | -4.1 | 12.4 / 38.3 | 64.7 | -0.5 | 67.5 | – | – | 4.6 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 10 | d5_bandall_rms | D5 | 63.8 | -3.8 | +0.5 | 58.8 | 78.6 | 44.0 (11.5) | -3.7 | 16.7 / 51.3 | 56.7 | -8.4 | 58.3 | – | – | 5.1 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 11 | d2_ewma_task | D2 | 63.6 | -3.9 | +0.4 | 60.8 | 79.8 | 44.6 (11.1) | -3.1 | 10.1 / 32.7 | 63.7 | -1.5 | 67.6 | – | – | 3.4 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 12 | d2_cusum_tce_acm | D2 | 63.4 | -4.2 | +0.1 | 67.2 | 80.0 | 44.5 (11.4) | -3.2 | 16.5 / 48.9 | 61.9 | -3.2 | 66.8 | – | – | 7.6 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 13 | d2_cusum_pooled | D2 | 63.3 | -4.3 | +0.0 | 59.1 | 79.9 | 42.9 (10.7) | -4.8 | 16.8 / 49.5 | 63.9 | -1.3 | 67.2 | – | – | 3.7 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 14 | d1_bal2_tstd | D1 | 63.0 | -4.6 | -0.3 | 68.6 | 80.5 | 45.7 (10.8) | -2.0 | 10.9 / 31.6 | 64.2 | -0.9 | 68.1 | – | – | 39.2 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 15 | d1_res2_tstd | D1 | 62.2 | -5.4 | -1.1 | 68.1 | 80.3 | 46.3 (11.0) | -1.4 | 11.3 / 34.7 | 62.9 | -2.3 | 66.6 | – | – | 31.6 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 16 | d7_self_tce | D7 | 61.8 | -5.8 | -1.5 | 63.4 | 78.5 | 43.3 (10.7) | -4.4 | 13.9 / 47.1 | 59.5 | -5.7 | 60.9 | – | – | 3.6 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 17 | d1_lr2_raw | D1 | 61.7 | -5.9 | -1.6 | 67.7 | 79.7 | 45.8 (10.6) | -1.9 | 19.6 / 58.1 | 63.3 | -1.9 | 67.2 | – | – | 36.5 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 18 | d1_lr2_tstd | D1 | 61.1 | -6.4 | -2.1 | 67.4 | 79.9 | 47.2 (11.0) | -0.5 | 17.4 / 52.2 | 63.1 | -2.0 | 67.0 | – | – | 58.1 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 19 | d1_rank_all_tstd | D1 | 60.9 | -6.7 | -2.4 | 64.3 | 79.1 | 45.1 (11.4) | -2.6 | 18.0 / 55.2 | 62.9 | -2.3 | 66.7 | – | – | 565.4 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 20 | d7_self_tce_k5 | D7 | 60.5 | -7.1 | -2.8 | 63.7 | 78.6 | 43.5 (10.8) | -4.2 | 16.8 / 53.9 | 58.9 | -6.3 | 59.8 | – | – | 4.2 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 21 | d5_band2_pooled | D5 | 60.3 | -7.3 | -3.0 | 58.4 | 76.5 | 44.7 (10.9) | -3.0 | 9.8 / 32.7 | 58.1 | -7.1 | 64.9 | – | – | 3.5 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 22 | d7_self_rank_all | D7 | 59.9 | -7.7 | -3.4 | 64.2 | 78.0 | 44.0 (10.8) | -3.7 | 14.1 / 50.5 | 58.6 | -6.6 | 61.8 | – | – | 205.7 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 23 | d6_cross_bal | D6 | 59.9 | -7.7 | -3.4 | 66.5 | 79.2 | 43.3 (10.6) | -4.4 | 11.0 / 40.4 | 61.1 | -4.1 | 63.1 | – | – | 132.7 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 24 | d2_eproc_task | D2 | 59.8 | -7.8 | -3.5 | 59.1 | 79.8 | 44.1 (10.8) | -3.6 | 8.2 / 29.2 | 61.1 | -4.1 | 65.8 | – | – | 18.3 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 25 | d1_rank2_tstd | D1 | 59.7 | -7.9 | -3.6 | 62.1 | 78.5 | 44.6 (11.2) | -3.1 | 17.9 / 52.8 | 63.9 | -1.2 | 68.4 | – | – | 198.7 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 26 | d5_band2_nn | D5 | 58.6 | -9.0 | -4.7 | 53.1 | 77.0 | 44.5 (10.7) | -3.2 | 15.2 / 48.3 | 55.8 | -9.4 | 61.8 | – | – | 3.7 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 27 | d3_remfail2 | D3 | 55.6 | -12.0 | -7.7 | 50.5 | 77.3 | 43.6 (11.4) | -4.0 | 10.3 / 31.0 | 51.9 | -13.3 | 60.0 | – | – | 60.0 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 28 | d3_negcumhaz2 | D3 | 49.7 | -17.9 | -13.6 | 47.5 | 74.5 | 43.5 (10.8) | -4.2 | 12.4 / 37.1 | 47.8 | -17.4 | 50.7 | – | – | 32.3 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 29 | d3_cumhaz_all | D3 | 40.1 | -27.5 | -23.2 | 37.2 | 75.1 | 43.7 (10.9) | -4.0 | 15.3 / 45.6 | 39.7 | -25.5 | 51.6 | – | – | 67.3 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| 30 | d3_cumhaz2 | D3 | 37.9 | -29.7 | -25.4 | 36.8 | 74.5 | 43.6 (10.8) | -4.1 | 16.2 / 53.1 | 37.4 | -27.7 | 50.7 | – | – | 43.5 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |

## Reference rows (same dev data)

Saved-score references: seed mean of the per-seed panels of the three training seeds. Means over valid settings only:

- r3_ev_bal10: PROVISIONAL in 5 of 5 seen cells; valid seen cells 0; seen mean over valid cells: RUN.25 n/a, paper n/a, dec10 n/a
- action_only: PROVISIONAL in 5 of 5 seen cells; valid seen cells 0; seen mean over valid cells: RUN.25 n/a, paper n/a, dec10 n/a
- r3_comp_res10: PROVISIONAL in 5 of 5 seen cells; valid seen cells 0; seen mean over valid cells: RUN.25 n/a, paper n/a, dec10 n/a
- actprobe: PROVISIONAL in 5 of 5 seen cells; valid seen cells 0; seen mean over valid cells: RUN.25 n/a, paper n/a, dec10 n/a
- instr_only: PROVISIONAL in 5 of 5 seen cells; valid seen cells 0; seen mean over valid cells: RUN.25 n/a, paper n/a, dec10 n/a

| | variant | kind | seen RUN.25 | | | seen RUN.50 | seen paper | seen dec10 (lost) | | seen FA sd / worst | unseen RUN.25 | | unseen paper | | | CPU s | status / coverage | commit |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ref | r3_ev_bal10† | saved_ref | 71.8† |  |  | 70.7† | 73.5† | 46.6† (11.0) |  | 16.5 / 53.9 |  |  |  |  |  | 0.0 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| ref | action_only† | saved_ref | 68.5† |  |  | 71.8† | 76.4† | 45.9† (11.1) |  | 21.8 / 62.9 |  |  |  |  |  | 0.0 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| ref | r3_comp_res10† | saved_ref | 68.3† |  |  | 70.4† | 82.7† | 46.1† (11.2) |  | 15.9 / 49.1 |  |  |  |  |  | 0.0 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| ref | actprobe† | saved_ref | 67.6† |  |  | 73.3† | 82.2† | 47.7† (10.7) |  | 29.0 / 84.4 |  |  |  |  |  | 0.0 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| ref | ref_stac | harness_ref | 63.3 |  |  | 64.1 | 65.4 | 43.7 (10.6) |  | 14.7 / 46.6 | 65.2 |  | 64.2 |  |  | 0.0 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| ref | ref_stac_tasknorm | harness_ref | 63.3 |  |  | 64.1 | 60.5 | 43.8 (10.6) |  | 11.2 / 34.4 | 65.2 |  | 64.2 |  |  | 0.2 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| ref | instr_only† | saved_ref | 52.2† |  |  | 51.7† | 76.1† | 44.3† (10.9) |  | 34.7 / 93.7 |  |  |  |  |  | 0.0 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| ref | ref_knnprior | harness_ref | 51.0 |  |  | 51.6 | 76.0 | 43.6 (10.9) |  | 37.4 / 97.3 | 50.1 |  | 58.2 |  |  | 0.0 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| ref | ref_lookup | harness_ref | 50.0 |  |  | 50.0 | 77.0 | 43.8 (11.1) |  | 41.0 / 100.0 | 50.0 |  | 50.0 |  |  | 0.0 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |
| ref | gate_timer | harness_ref |  |  |  |  |  | 43.5 (10.8) |  |  /  |  |  |  |  |  | 0.0 | ok / 5/5 settings; protocols seen+unseen | 42ae693 |

## Seen protocol: same-task RUN q.25 per setting (cell † = provisional reference)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean (all) | mean (valid cells) |
|---|---|---|---|---|---|---|---|
| r3_ev_bal10 (ref) | 65.9† | 80.2† | 69.8† | 68.5† | 74.6† | 71.8† | n/a |
| action_only (ref) | 61.1† | 75.7† | 66.1† | 64.6† | 74.9† | 68.5† | n/a |
| r3_comp_res10 (ref) | 59.0† | 72.5† | 67.9† | 68.2† | 74.0† | 68.3† | n/a |
| actprobe (ref) | 60.2† | 74.0† | 65.9† | 66.3† | 71.6† | 67.6† | n/a |
| ref_stac (ref) | 67.3 | 53.6 | 65.2 | 62.3 | 67.9 | 63.3 | 63.3 |
| ref_stac_tasknorm (ref) | 67.3 | 53.6 | 65.2 | 62.3 | 67.9 | 63.3 | 63.3 |
| instr_only (ref) | 50.0† | 50.0† | 50.0† | 58.2† | 52.5† | 52.2† | n/a |
| ref_knnprior (ref) | 50.0 | 50.0 | 50.0 | 54.9 | 50.3 | 51.0 | 51.0 |
| ref_lookup (ref) | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |
| d13_stack_gbt | 60.1 | 78.7 | 69.9 | 63.4 | 64.2 | 67.3 | 67.3 |
| d13_stack_lin | 60.1 | 70.9 | 64.2 | 66.3 | 71.1 | 66.5 | 66.5 |
| d1_gbt_all_tstd | 60.6 | 76.8 | 69.8 | 63.6 | 60.5 | 66.3 | 66.3 |
| d6_cross_rank | 65.9 | 69.8 | 63.0 | 63.8 | 65.3 | 65.5 | 65.5 |
| d1_gru2_tstd | 62.5 | 73.3 | 61.8 | 62.3 | 64.7 | 64.9 | 64.9 |
| d2_cusum_task | 62.0 | 63.1 | 64.7 | 64.5 | 70.0 | 64.9 | 64.9 |
| d1_bal_all_tstd | 59.1 | 67.9 | 63.4 | 62.9 | 70.0 | 64.7 | 64.7 |
| d1_gbt2_tstd | 61.1 | 79.2 | 65.8 | 58.0 | 58.4 | 64.5 | 64.5 |
| d2_ph_task | 58.7 | 59.8 | 65.4 | 65.6 | 72.1 | 64.3 | 64.3 |
| d5_bandall_rms | 56.2 | 71.2 | 62.5 | 57.8 | 71.1 | 63.8 | 63.8 |
| d2_ewma_task | 58.2 | 59.8 | 65.1 | 61.4 | 73.7 | 63.6 | 63.6 |
| d2_cusum_tce_acm | 49.5 | 66.3 | 65.6 | 62.7 | 72.6 | 63.4 | 63.4 |
| d2_cusum_pooled | 65.4 | 59.6 | 64.5 | 59.2 | 67.9 | 63.3 | 63.3 |
| d1_bal2_tstd | 62.5 | 61.2 | 63.0 | 61.3 | 66.8 | 63.0 | 63.0 |
| d1_res2_tstd | 57.2 | 62.5 | 62.6 | 61.3 | 67.4 | 62.2 | 62.2 |
| d7_self_tce | 61.5 | 63.3 | 59.8 | 65.3 | 58.9 | 61.8 | 61.8 |
| d1_lr2_raw | 57.7 | 60.6 | 62.4 | 58.2 | 69.5 | 61.7 | 61.7 |
| d1_lr2_tstd | 50.0 | 66.8 | 62.7 | 58.8 | 67.4 | 61.1 | 61.1 |
| d1_rank_all_tstd | 55.3 | 54.4 | 62.3 | 63.4 | 68.9 | 60.9 | 60.9 |
| d7_self_tce_k5 | 60.6 | 64.7 | 59.5 | 64.5 | 53.2 | 60.5 | 60.5 |
| d5_band2_pooled | 53.4 | 60.9 | 61.7 | 57.4 | 67.9 | 60.3 | 60.3 |
| d7_self_rank_all | 55.8 | 59.8 | 58.9 | 62.3 | 62.6 | 59.9 | 59.9 |
| d6_cross_bal | 60.6 | 56.5 | 54.5 | 64.6 | 63.2 | 59.9 | 59.9 |
| d2_eproc_task | 63.5 | 42.9 | 64.9 | 61.0 | 66.8 | 59.8 | 59.8 |
| d1_rank2_tstd | 59.1 | 49.1 | 61.4 | 60.9 | 67.9 | 59.7 | 59.7 |
| d5_band2_nn | 48.1 | 60.9 | 61.9 | 55.3 | 66.8 | 58.6 | 58.6 |
| d3_remfail2 | 57.2 | 57.0 | 42.9 | 58.6 | 62.1 | 55.6 | 55.6 |
| d3_negcumhaz2 | 53.8 | 55.8 | 42.6 | 53.6 | 42.6 | 49.7 | 49.7 |
| d3_cumhaz_all | 42.8 | 37.5 | 45.9 | 36.0 | 38.4 | 40.1 | 40.1 |
| d3_cumhaz2 | 35.1 | 34.2 | 43.3 | 36.2 | 40.5 | 37.9 | 37.9 |

## Seen protocol: same-task RUN q.50 per setting (cell † = provisional reference)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean (all) | mean (valid cells) |
|---|---|---|---|---|---|---|---|
| r3_ev_bal10 (ref) | 68.0† | 83.9† | 71.8† | 63.2† | 66.7† | 70.7† | n/a |
| action_only (ref) | 68.0† | 78.2† | 68.0† | 72.7† | 72.2† | 71.8† | n/a |
| r3_comp_res10 (ref) | 66.7† | 81.7† | 70.8† | 66.2† | 66.7† | 70.4† | n/a |
| actprobe (ref) | 73.4† | 82.6† | 70.2† | 65.4† | 75.0† | 73.3† | n/a |
| ref_stac (ref) | 75.7 | 45.5 | 66.2 | 66.7 | 66.7 | 64.1 | 64.1 |
| ref_stac_tasknorm (ref) | 75.7 | 45.5 | 66.2 | 66.7 | 66.7 | 64.1 | 64.1 |
| instr_only (ref) | 50.0† | 50.0† | 50.0† | 70.9† | 37.5† | 51.7† | n/a |
| ref_knnprior (ref) | 50.0 | 50.0 | 50.0 | 53.8 | 54.2 | 51.6 | 51.6 |
| ref_lookup (ref) | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |
| d13_stack_gbt | 62.2 | 85.8 | 75.3 | 69.2 | 50.0 | 68.5 | 68.5 |
| d13_stack_lin | 68.9 | 80.6 | 70.3 | 64.1 | 58.3 | 68.5 | 68.5 |
| d1_gbt_all_tstd | 59.5 | 86.3 | 75.5 | 61.5 | 50.0 | 66.5 | 66.5 |
| d6_cross_rank | 79.7 | 74.9 | 68.1 | 66.7 | 58.3 | 69.5 | 69.5 |
| d1_gru2_tstd | 74.3 | 84.4 | 64.1 | 71.8 | 50.0 | 68.9 | 68.9 |
| d2_cusum_task | 70.3 | 59.7 | 63.1 | 61.5 | 58.3 | 62.6 | 62.6 |
| d1_bal_all_tstd | 73.0 | 76.8 | 69.9 | 61.5 | 50.0 | 66.2 | 66.2 |
| d1_gbt2_tstd | 63.5 | 82.0 | 69.9 | 56.4 | 41.7 | 62.7 | 62.7 |
| d2_ph_task | 73.0 | 55.0 | 64.1 | 61.5 | 66.7 | 64.0 | 64.1 |
| d5_bandall_rms | 59.5 | 77.7 | 58.3 | 48.7 | 50.0 | 58.8 | 58.8 |
| d2_ewma_task | 71.6 | 48.3 | 63.1 | 62.8 | 58.3 | 60.8 | 60.8 |
| d2_cusum_tce_acm | 62.2 | 76.8 | 65.5 | 56.4 | 75.0 | 67.2 | 67.2 |
| d2_cusum_pooled | 71.6 | 50.7 | 62.2 | 52.6 | 58.3 | 59.1 | 59.1 |
| d1_bal2_tstd | 75.7 | 82.0 | 67.9 | 59.0 | 58.3 | 68.6 | 68.6 |
| d1_res2_tstd | 77.0 | 82.0 | 69.2 | 53.8 | 58.3 | 68.1 | 68.1 |
| d7_self_tce | 60.8 | 61.1 | 61.9 | 66.7 | 66.7 | 63.4 | 63.4 |
| d1_lr2_raw | 74.3 | 76.3 | 67.4 | 53.8 | 66.7 | 67.7 | 67.7 |
| d1_lr2_tstd | 77.0 | 79.6 | 68.0 | 53.8 | 58.3 | 67.4 | 67.4 |
| d1_rank_all_tstd | 64.9 | 63.5 | 64.9 | 61.5 | 66.7 | 64.3 | 64.3 |
| d7_self_tce_k5 | 66.2 | 56.9 | 61.4 | 59.0 | 75.0 | 63.7 | 63.7 |
| d5_band2_pooled | 58.1 | 68.2 | 57.9 | 41.0 | 66.7 | 58.4 | 58.4 |
| d7_self_rank_all | 59.5 | 63.5 | 62.7 | 76.9 | 58.3 | 64.2 | 64.2 |
| d6_cross_bal | 78.4 | 59.7 | 66.4 | 61.5 | 66.7 | 66.5 | 66.5 |
| d2_eproc_task | 70.9 | 41.9 | 64.6 | 51.3 | 66.7 | 59.1 | 59.1 |
| d1_rank2_tstd | 74.3 | 54.3 | 61.2 | 53.8 | 66.7 | 62.1 | 62.1 |
| d5_band2_nn | 59.5 | 73.5 | 58.3 | 41.0 | 33.3 | 53.1 | 53.1 |
| d3_remfail2 | 64.9 | 55.9 | 44.1 | 46.2 | 41.7 | 50.5 | 50.5 |
| d3_negcumhaz2 | 55.4 | 56.4 | 46.3 | 46.2 | 33.3 | 47.5 | 47.5 |
| d3_cumhaz_all | 28.4 | 28.9 | 41.3 | 53.8 | 33.3 | 37.2 | 37.2 |
| d3_cumhaz2 | 24.3 | 25.6 | 40.5 | 43.6 | 50.0 | 36.8 | 36.8 |

## Seen protocol: paper metric per setting (cell † = provisional reference)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean (all) | mean (valid cells) |
|---|---|---|---|---|---|---|---|
| r3_ev_bal10 (ref) | 71.7† | 73.7† | 75.6† | 71.4† | 75.0† | 73.5† | n/a |
| action_only (ref) | 79.8† | 77.9† | 78.3† | 71.4† | 74.8† | 76.4† | n/a |
| r3_comp_res10 (ref) | 88.0† | 80.1† | 85.4† | 81.0† | 78.8† | 82.7† | n/a |
| actprobe (ref) | 87.1† | 81.0† | 84.2† | 80.6† | 78.2† | 82.2† | n/a |
| ref_stac (ref) | 68.2 | 49.3 | 73.6 | 64.8 | 71.2 | 65.4 | 65.4 |
| ref_stac_tasknorm (ref) | 63.2 | 46.3 | 59.3 | 65.5 | 68.4 | 60.5 | 60.5 |
| instr_only (ref) | 85.3† | 64.0† | 80.9† | 78.5† | 71.7† | 76.1† | n/a |
| ref_knnprior (ref) | 85.8 | 70.3 | 77.5 | 75.8 | 70.7 | 76.0 | 76.0 |
| ref_lookup (ref) | 85.8 | 70.5 | 80.6 | 76.5 | 71.4 | 77.0 | 77.0 |
| d13_stack_gbt | 86.9 | 83.4 | 85.3 | 78.9 | 77.2 | 82.4 | 82.4 |
| d13_stack_lin | 87.9 | 77.8 | 83.6 | 78.7 | 77.9 | 81.2 | 81.2 |
| d1_gbt_all_tstd | 86.6 | 82.7 | 85.2 | 78.5 | 74.5 | 81.5 | 81.5 |
| d6_cross_rank | 88.6 | 74.9 | 82.2 | 77.7 | 73.8 | 79.4 | 79.4 |
| d1_gru2_tstd | 88.1 | 79.4 | 80.9 | 72.6 | 76.8 | 79.6 | 79.6 |
| d2_cusum_task | 87.9 | 74.0 | 83.4 | 78.0 | 78.2 | 80.3 | 80.3 |
| d1_bal_all_tstd | 87.6 | 76.5 | 83.4 | 77.9 | 77.1 | 80.5 | 80.5 |
| d1_gbt2_tstd | 88.3 | 82.8 | 83.9 | 78.6 | 74.8 | 81.7 | 81.7 |
| d2_ph_task | 88.2 | 73.6 | 83.6 | 78.0 | 78.7 | 80.4 | 80.4 |
| d5_bandall_rms | 85.6 | 75.2 | 82.3 | 74.6 | 75.4 | 78.6 | 78.6 |
| d2_ewma_task | 87.9 | 72.5 | 83.7 | 76.7 | 78.3 | 79.8 | 79.8 |
| d2_cusum_tce_acm | 86.8 | 74.0 | 83.8 | 77.1 | 78.6 | 80.0 | 80.0 |
| d2_cusum_pooled | 88.4 | 73.6 | 82.8 | 76.2 | 78.6 | 79.9 | 79.9 |
| d1_bal2_tstd | 88.3 | 76.3 | 83.1 | 78.2 | 76.9 | 80.5 | 80.5 |
| d1_res2_tstd | 87.7 | 76.1 | 83.0 | 77.9 | 77.0 | 80.3 | 80.3 |
| d7_self_tce | 86.5 | 73.5 | 82.0 | 76.5 | 74.0 | 78.5 | 78.5 |
| d1_lr2_raw | 86.4 | 74.6 | 82.3 | 77.0 | 78.2 | 79.7 | 79.7 |
| d1_lr2_tstd | 85.8 | 77.3 | 82.4 | 77.0 | 77.0 | 79.9 | 79.9 |
| d1_rank_all_tstd | 86.3 | 72.5 | 82.2 | 79.1 | 75.5 | 79.1 | 79.1 |
| d7_self_tce_k5 | 86.6 | 74.1 | 82.0 | 76.9 | 73.5 | 78.6 | 78.6 |
| d5_band2_pooled | 85.4 | 69.5 | 81.8 | 73.4 | 72.3 | 76.5 | 76.5 |
| d7_self_rank_all | 85.5 | 71.4 | 82.1 | 76.3 | 74.4 | 78.0 | 78.0 |
| d6_cross_bal | 88.6 | 71.4 | 80.8 | 78.6 | 76.4 | 79.2 | 79.2 |
| d2_eproc_task | 87.7 | 74.5 | 83.4 | 77.5 | 76.1 | 79.8 | 79.9 |
| d1_rank2_tstd | 87.7 | 70.5 | 81.9 | 77.0 | 75.4 | 78.5 | 78.5 |
| d5_band2_nn | 84.8 | 70.1 | 82.1 | 73.7 | 74.5 | 77.0 | 77.0 |
| d3_remfail2 | 86.4 | 69.6 | 80.2 | 76.9 | 73.3 | 77.3 | 77.3 |
| d3_negcumhaz2 | 84.2 | 65.9 | 80.2 | 74.0 | 68.2 | 74.5 | 74.5 |
| d3_cumhaz_all | 85.0 | 67.2 | 80.3 | 74.4 | 68.3 | 75.1 | 75.1 |
| d3_cumhaz2 | 84.2 | 65.9 | 80.2 | 74.0 | 68.2 | 74.5 | 74.5 |

## Seen protocol: decision value at 10 % (failing time saved %) per setting (cell † = provisional reference)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean (all) | mean (valid cells) |
|---|---|---|---|---|---|---|---|
| r3_ev_bal10 (ref) | 62.2† | 41.8† | 57.1† | 33.8† | 38.0† | 46.6† | n/a |
| action_only (ref) | 61.5† | 39.2† | 56.3† | 34.8† | 38.0† | 45.9† | n/a |
| r3_comp_res10 (ref) | 60.9† | 40.4† | 58.0† | 33.3† | 38.0† | 46.1† | n/a |
| actprobe (ref) | 63.0† | 43.2† | 58.3† | 35.9† | 38.0† | 47.7† | n/a |
| ref_stac (ref) | 61.5 | 31.4 | 50.9 | 36.7 | 38.0 | 43.7 | 43.7 |
| ref_stac_tasknorm (ref) | 61.4 | 33.0 | 49.5 | 37.2 | 38.0 | 43.8 | 43.8 |
| instr_only (ref) | 63.6† | 29.2† | 53.4† | 37.1† | 38.0† | 44.3† | n/a |
| ref_knnprior (ref) | 63.6 | 29.9 | 49.5 | 37.2 | 38.0 | 43.6 | 43.6 |
| ref_lookup (ref) | 63.6 | 30.4 | 50.1 | 37.2 | 38.0 | 43.8 | 43.8 |
| gate_timer (ref) | 63.6 | 29.2 | 49.5 | 37.2 | 38.0 | 43.5 | 43.5 |
| d13_stack_gbt | 63.6 | 44.7 | 56.4 | 34.2 | 38.0 | 47.4 | 47.4 |
| d13_stack_lin | 63.6 | 40.5 | 54.3 | 32.1 | 38.0 | 45.7 | 45.7 |
| d1_gbt_all_tstd | 63.6 | 47.6 | 56.9 | 33.0 | 38.0 | 47.8 | 47.8 |
| d6_cross_rank | 63.6 | 31.3 | 49.5 | 37.2 | 38.0 | 43.9 | 43.9 |
| d1_gru2_tstd | 61.5 | 39.2 | 49.5 | 37.2 | 38.0 | 45.1 | 45.1 |
| d2_cusum_task | 61.1 | 30.9 | 52.3 | 36.7 | 38.0 | 43.8 | 43.8 |
| d1_bal_all_tstd | 61.1 | 41.5 | 55.5 | 32.5 | 38.0 | 45.7 | 45.7 |
| d1_gbt2_tstd | 63.6 | 41.9 | 52.5 | 36.8 | 38.0 | 46.6 | 46.6 |
| d2_ph_task | 61.2 | 32.0 | 52.5 | 34.2 | 38.0 | 43.6 | 43.6 |
| d5_bandall_rms | 60.6 | 34.7 | 49.5 | 37.2 | 38.0 | 44.0 | 44.0 |
| d2_ewma_task | 63.6 | 33.0 | 51.5 | 36.8 | 38.0 | 44.6 | 44.6 |
| d2_cusum_tce_acm | 60.8 | 35.9 | 53.4 | 34.1 | 38.0 | 44.5 | 44.5 |
| d2_cusum_pooled | 61.7 | 31.8 | 50.5 | 32.3 | 38.0 | 42.9 | 42.9 |
| d1_bal2_tstd | 60.8 | 41.7 | 51.3 | 36.7 | 38.0 | 45.7 | 45.7 |
| d1_res2_tstd | 62.6 | 42.3 | 51.8 | 36.8 | 38.0 | 46.3 | 46.3 |
| d7_self_tce | 63.6 | 28.2 | 49.5 | 37.2 | 38.0 | 43.3 | 43.3 |
| d1_lr2_raw | 61.1 | 42.3 | 52.9 | 34.5 | 38.0 | 45.8 | 45.8 |
| d1_lr2_tstd | 63.6 | 44.4 | 53.2 | 36.8 | 38.0 | 47.2 | 47.2 |
| d1_rank_all_tstd | 63.6 | 37.9 | 52.0 | 34.1 | 38.0 | 45.1 | 45.1 |
| d7_self_tce_k5 | 63.6 | 29.3 | 49.5 | 37.2 | 38.0 | 43.5 | 43.5 |
| d5_band2_pooled | 63.6 | 34.1 | 50.7 | 37.2 | 38.0 | 44.7 | 44.7 |
| d7_self_rank_all | 63.6 | 31.6 | 49.5 | 37.2 | 38.0 | 44.0 | 44.0 |
| d6_cross_bal | 61.4 | 30.1 | 49.8 | 37.2 | 38.0 | 43.3 | 43.3 |
| d2_eproc_task | 61.0 | 30.1 | 53.9 | 37.2 | 38.0 | 44.1 | 44.1 |
| d1_rank2_tstd | 62.1 | 36.7 | 49.5 | 36.7 | 38.0 | 44.6 | 44.6 |
| d5_band2_nn | 63.6 | 34.3 | 49.5 | 37.2 | 38.0 | 44.5 | 44.5 |
| d3_remfail2 | 63.6 | 29.9 | 49.5 | 37.2 | 38.0 | 43.6 | 43.6 |
| d3_negcumhaz2 | 63.6 | 29.2 | 49.5 | 37.2 | 38.0 | 43.5 | 43.5 |
| d3_cumhaz_all | 63.6 | 30.0 | 49.5 | 37.2 | 38.0 | 43.7 | 43.7 |
| d3_cumhaz2 | 63.6 | 29.6 | 49.5 | 37.2 | 38.0 | 43.6 | 43.6 |

## Seen protocol: per-task false-alarm sd at alpha 0.15 per setting (cell † = provisional reference)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean (all) | mean (valid cells) |
|---|---|---|---|---|---|---|---|
| r3_ev_bal10 (ref) | 30.5† | 9.6† | 15.6† | 15.4† | 11.6† | 16.5† | n/a |
| action_only (ref) | 21.1† | 14.2† | 24.4† | 16.0† | 33.3† | 21.8† | n/a |
| r3_comp_res10 (ref) | 27.2† | 9.6† | 13.8† | 15.1† | 13.9† | 15.9† | n/a |
| actprobe (ref) | 25.1† | 22.2† | 35.8† | 24.1† | 37.8† | 29.0† | n/a |
| ref_stac (ref) | 13.9 | 9.4 | 22.0 | 17.2 | 10.9 | 14.7 | 14.7 |
| ref_stac_tasknorm (ref) | 14.3 | 8.7 | 13.8 | 10.6 | 8.7 | 11.2 | 11.2 |
| instr_only (ref) | 33.2† | 28.3† | 43.1† | 30.3† | 38.8† | 34.7† | n/a |
| ref_knnprior (ref) | 34.3 | 34.6 | 45.6 | 27.8 | 44.7 | 37.4 | 37.4 |
| ref_lookup (ref) | 34.3 | 37.3 | 45.4 | 43.1 | 44.7 | 41.0 | 41.0 |
| d13_stack_gbt | 11.2 | 10.4 | 12.9 | 15.9 | 33.3 | 16.7 | 16.7 |
| d13_stack_lin | 12.5 | 11.4 | 9.3 | 14.9 | 12.3 | 12.1 | 12.1 |
| d1_gbt_all_tstd | 8.5 | 10.5 | 12.2 | 11.7 | 38.4 | 16.3 | 16.3 |
| d6_cross_rank | 12.0 | 16.2 | 14.0 | 25.3 | 23.9 | 18.3 | 18.3 |
| d1_gru2_tstd | 11.8 | 9.5 | 16.1 | 14.3 | 14.5 | 13.2 | 13.2 |
| d2_cusum_task | 7.8 | 7.5 | 10.4 | 12.4 | 17.2 | 11.1 | 11.1 |
| d1_bal_all_tstd | 9.9 | 11.4 | 9.0 | 11.2 | 9.1 | 10.1 | 10.1 |
| d1_gbt2_tstd | 8.4 | 7.1 | 10.9 | 12.1 | 29.5 | 13.6 | 13.6 |
| d2_ph_task | 12.1 | 9.4 | 12.3 | 11.1 | 17.2 | 12.4 | 12.4 |
| d5_bandall_rms | 11.9 | 12.3 | 6.2 | 12.1 | 41.2 | 16.7 | 16.7 |
| d2_ewma_task | 7.9 | 9.9 | 10.5 | 11.2 | 10.9 | 10.1 | 10.1 |
| d2_cusum_tce_acm | 11.6 | 12.2 | 13.7 | 11.4 | 33.5 | 16.5 | 16.5 |
| d2_cusum_pooled | 13.9 | 10.9 | 22.7 | 18.4 | 18.1 | 16.8 | 16.8 |
| d1_bal2_tstd | 9.7 | 8.1 | 11.5 | 13.7 | 11.5 | 10.9 | 10.9 |
| d1_res2_tstd | 12.2 | 8.5 | 12.1 | 12.3 | 11.5 | 11.3 | 11.3 |
| d7_self_tce | 15.0 | 10.4 | 12.5 | 22.7 | 8.9 | 13.9 | 13.9 |
| d1_lr2_raw | 11.1 | 11.1 | 20.9 | 22.4 | 32.7 | 19.6 | 19.6 |
| d1_lr2_tstd | 11.8 | 9.3 | 23.1 | 17.8 | 24.9 | 17.4 | 17.4 |
| d1_rank_all_tstd | 6.3 | 21.6 | 15.6 | 14.6 | 32.0 | 18.0 | 18.0 |
| d7_self_tce_k5 | 23.3 | 12.0 | 12.9 | 24.0 | 11.6 | 16.8 | 16.8 |
| d5_band2_pooled | 9.4 | 12.0 | 6.0 | 11.4 | 10.1 | 9.8 | 9.8 |
| d7_self_rank_all | 10.1 | 7.6 | 17.8 | 21.1 | 13.9 | 14.1 | 14.1 |
| d6_cross_bal | 8.5 | 9.7 | 10.9 | 18.8 | 7.2 | 11.0 | 11.0 |
| d2_eproc_task | 7.2 | 8.4 | 7.2 | 10.0 | 8.4 | 8.2 | 8.2 |
| d1_rank2_tstd | 11.5 | 17.4 | 27.4 | 15.7 | 17.6 | 17.9 | 17.9 |
| d5_band2_nn | 10.8 | 12.8 | 6.6 | 12.5 | 33.2 | 15.2 | 15.2 |
| d3_remfail2 | 10.9 | 6.0 | 13.4 | 13.6 | 7.7 | 10.3 | 10.3 |
| d3_negcumhaz2 | 12.4 | 9.5 | 12.7 | 14.0 | 13.4 | 12.4 | 12.4 |
| d3_cumhaz_all | 14.8 | 17.0 | 12.9 | 15.1 | 16.8 | 15.3 | 15.3 |
| d3_cumhaz2 | 19.1 | 14.8 | 13.5 | 24.3 | 9.1 | 16.2 | 16.2 |

## Unseen protocol (task-disjoint dev): same-task RUN q.25 per setting (cell † = provisional reference)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean (all) | mean (valid cells) |
|---|---|---|---|---|---|---|---|
| ref_stac (ref) | 65.1 | 53.9 | 64.2 | 70.8 | 71.7 | 65.2 | 65.2 |
| ref_stac_tasknorm (ref) | 65.1 | 53.9 | 64.2 | 70.8 | 71.7 | 65.2 | 65.2 |
| ref_knnprior (ref) | 50.0 | 50.0 | 50.0 | 51.0 | 49.5 | 50.1 | 50.1 |
| ref_lookup (ref) | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |
| d13_stack_gbt | 54.5 | 69.0 | 66.4 | 64.4 | 68.5 | 64.6 | 64.6 |
| d13_stack_lin | 66.4 | 63.6 | 64.0 | 70.8 | 71.0 | 67.2 | 67.2 |
| d1_gbt_all_tstd | 45.8 | 68.0 | 66.0 | 58.5 | 65.3 | 60.7 | 60.7 |
| d6_cross_rank | 66.7 | 64.6 | 61.4 | 62.8 | 70.8 | 65.3 | 65.3 |
| d1_gru2_tstd | 63.4 | 68.7 | 63.3 | 70.5 | 71.2 | 67.4 | 67.4 |
| d2_cusum_task | 64.6 | 55.5 | 62.5 | 66.0 | 70.7 | 63.9 | 63.9 |
| d1_bal_all_tstd | 61.8 | 62.2 | 63.2 | 67.2 | 68.7 | 64.6 | 64.6 |
| d1_gbt2_tstd | 58.8 | 69.0 | 63.6 | 64.9 | 66.2 | 64.5 | 64.5 |
| d2_ph_task | 63.8 | 57.0 | 64.1 | 67.0 | 71.4 | 64.7 | 64.7 |
| d5_bandall_rms | 51.1 | 65.7 | 55.9 | 54.7 | 56.3 | 56.7 | 56.7 |
| d2_ewma_task | 64.6 | 55.3 | 62.9 | 66.5 | 69.0 | 63.7 | 63.7 |
| d2_cusum_tce_acm | 56.6 | 62.2 | 62.4 | 60.0 | 68.5 | 61.9 | 61.9 |
| d2_cusum_pooled | 64.6 | 55.5 | 62.5 | 66.0 | 70.7 | 63.9 | 63.9 |
| d1_bal2_tstd | 59.2 | 61.2 | 63.5 | 66.2 | 71.1 | 64.2 | 64.2 |
| d1_res2_tstd | 56.3 | 61.9 | 63.0 | 65.3 | 67.8 | 62.9 | 62.9 |
| d7_self_tce | 59.7 | 52.9 | 58.0 | 64.6 | 62.3 | 59.5 | 59.5 |
| d1_lr2_raw | 54.5 | 58.5 | 62.0 | 69.0 | 72.3 | 63.3 | 63.3 |
| d1_lr2_tstd | 56.9 | 62.0 | 62.5 | 64.5 | 69.9 | 63.1 | 63.1 |
| d1_rank_all_tstd | 61.0 | 58.3 | 63.4 | 63.1 | 68.7 | 62.9 | 62.9 |
| d7_self_tce_k5 | 58.1 | 54.6 | 57.4 | 68.2 | 56.3 | 58.9 | 58.9 |
| d5_band2_pooled | 57.5 | 61.9 | 57.7 | 50.7 | 62.6 | 58.1 | 58.1 |
| d7_self_rank_all | 57.9 | 52.1 | 59.3 | 62.7 | 60.9 | 58.6 | 58.6 |
| d6_cross_bal | 58.6 | 49.9 | 57.0 | 68.4 | 71.4 | 61.1 | 61.1 |
| d2_eproc_task | 61.9 | 50.2 | 64.4 | 64.2 | 64.7 | 61.1 | 61.1 |
| d1_rank2_tstd | 63.9 | 58.0 | 60.8 | 67.4 | 69.7 | 63.9 | 63.9 |
| d5_band2_nn | 49.7 | 61.1 | 57.1 | 49.9 | 61.2 | 55.8 | 55.8 |
| d3_remfail2 | 50.7 | 49.5 | 43.3 | 50.0 | 65.8 | 51.9 | 51.9 |
| d3_negcumhaz2 | 50.1 | 49.6 | 42.5 | 49.2 | 47.7 | 47.8 | 47.8 |
| d3_cumhaz_all | 39.0 | 43.3 | 43.0 | 40.3 | 33.0 | 39.7 | 39.7 |
| d3_cumhaz2 | 34.2 | 39.6 | 44.4 | 35.4 | 33.6 | 37.4 | 37.4 |

## Unseen protocol (task-disjoint dev): same-task RUN q.50 per setting (cell † = provisional reference)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean (all) | mean (valid cells) |
|---|---|---|---|---|---|---|---|
| ref_stac (ref) | 77.8 | 48.5 | 63.3 | 72.7 | 66.5 | 65.8 | 65.8 |
| ref_stac_tasknorm (ref) | 77.8 | 48.5 | 63.3 | 72.7 | 66.5 | 65.8 | 65.8 |
| ref_knnprior (ref) | 50.0 | 50.0 | 50.0 | 48.3 | 45.8 | 48.8 | 48.8 |
| ref_lookup (ref) | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |
| d13_stack_gbt | 72.5 | 75.7 | 71.5 | 72.3 | 64.9 | 71.4 | 71.4 |
| d13_stack_lin | 78.8 | 68.7 | 69.4 | 74.1 | 67.0 | 71.6 | 71.6 |
| d1_gbt_all_tstd | 66.6 | 76.4 | 71.7 | 72.9 | 51.3 | 67.8 | 67.8 |
| d6_cross_rank | 78.9 | 74.0 | 63.4 | 68.2 | 58.1 | 68.5 | 68.5 |
| d1_gru2_tstd | 78.0 | 74.4 | 67.1 | 71.3 | 68.6 | 71.9 | 71.9 |
| d2_cusum_task | 73.0 | 53.6 | 60.9 | 70.8 | 64.9 | 64.7 | 64.7 |
| d1_bal_all_tstd | 77.5 | 69.2 | 69.4 | 75.6 | 61.8 | 70.7 | 70.7 |
| d1_gbt2_tstd | 73.7 | 74.4 | 67.2 | 71.7 | 57.1 | 68.8 | 68.8 |
| d2_ph_task | 74.8 | 52.0 | 62.1 | 72.7 | 64.9 | 65.3 | 65.3 |
| d5_bandall_rms | 63.7 | 73.0 | 54.5 | 61.4 | 50.8 | 60.7 | 60.7 |
| d2_ewma_task | 73.8 | 51.3 | 61.4 | 73.1 | 66.0 | 65.1 | 65.1 |
| d2_cusum_tce_acm | 74.5 | 67.6 | 62.7 | 66.9 | 62.3 | 66.8 | 66.8 |
| d2_cusum_pooled | 73.0 | 53.6 | 60.9 | 70.8 | 64.9 | 64.7 | 64.7 |
| d1_bal2_tstd | 80.3 | 70.9 | 65.4 | 74.7 | 62.8 | 70.8 | 70.8 |
| d1_res2_tstd | 78.9 | 74.9 | 65.7 | 72.9 | 60.7 | 70.6 | 70.6 |
| d7_self_tce | 68.9 | 48.9 | 60.5 | 61.6 | 68.1 | 61.6 | 61.6 |
| d1_lr2_raw | 82.6 | 73.2 | 66.4 | 70.0 | 61.3 | 70.7 | 70.7 |
| d1_lr2_tstd | 78.1 | 73.5 | 65.4 | 72.7 | 62.8 | 70.5 | 70.5 |
| d1_rank_all_tstd | 73.7 | 65.0 | 61.3 | 73.9 | 67.0 | 68.2 | 68.2 |
| d7_self_tce_k5 | 72.1 | 52.4 | 59.6 | 60.2 | 77.5 | 64.3 | 64.3 |
| d5_band2_pooled | 68.0 | 66.6 | 55.2 | 61.8 | 46.6 | 59.7 | 59.7 |
| d7_self_rank_all | 65.8 | 54.9 | 62.6 | 65.3 | 70.7 | 63.9 | 63.9 |
| d6_cross_bal | 80.6 | 54.8 | 64.4 | 73.1 | 64.4 | 67.5 | 67.5 |
| d2_eproc_task | 74.2 | 51.1 | 62.1 | 66.1 | 60.7 | 62.9 | 62.9 |
| d1_rank2_tstd | 80.4 | 67.2 | 58.5 | 74.9 | 64.9 | 69.2 | 69.2 |
| d5_band2_nn | 66.3 | 64.9 | 56.1 | 51.3 | 50.3 | 57.8 | 57.8 |
| d3_remfail2 | 54.1 | 49.6 | 45.8 | 66.5 | 46.1 | 52.4 | 52.4 |
| d3_negcumhaz2 | 46.1 | 49.1 | 45.2 | 58.3 | 51.8 | 50.1 | 50.1 |
| d3_cumhaz_all | 22.9 | 30.8 | 43.2 | 40.5 | 45.0 | 36.5 | 36.5 |
| d3_cumhaz2 | 22.4 | 27.4 | 40.2 | 29.4 | 48.7 | 33.6 | 33.6 |

## Unseen protocol (task-disjoint dev): paper metric per setting (cell † = provisional reference)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean (all) | mean (valid cells) |
|---|---|---|---|---|---|---|---|
| ref_stac (ref) | 59.2 | 50.3 | 69.6 | 70.3 | 71.9 | 64.2 | 64.2 |
| ref_stac_tasknorm (ref) | 59.2 | 50.3 | 69.6 | 70.3 | 71.9 | 64.2 | 64.2 |
| ref_knnprior (ref) | 69.5 | 47.8 | 62.4 | 61.9 | 49.5 | 58.2 | 58.2 |
| ref_lookup (ref) | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |
| d13_stack_gbt | 65.0 | 67.7 | 71.0 | 69.9 | 68.1 | 68.3 | 68.3 |
| d13_stack_lin | 75.1 | 66.1 | 70.9 | 72.8 | 70.9 | 71.2 | 71.2 |
| d1_gbt_all_tstd | 59.7 | 67.7 | 70.9 | 66.8 | 64.0 | 65.8 | 65.8 |
| d6_cross_rank | 74.6 | 61.1 | 71.7 | 67.6 | 70.1 | 69.0 | 69.0 |
| d1_gru2_tstd | 74.6 | 68.5 | 71.3 | 71.7 | 70.3 | 71.3 | 71.3 |
| d2_cusum_task | 72.6 | 52.3 | 70.7 | 69.6 | 70.8 | 67.2 | 67.2 |
| d1_bal_all_tstd | 74.4 | 65.3 | 70.6 | 70.5 | 69.0 | 70.0 | 70.0 |
| d1_gbt2_tstd | 71.6 | 68.0 | 73.3 | 71.1 | 65.5 | 69.9 | 69.9 |
| d2_ph_task | 72.7 | 51.7 | 71.7 | 69.8 | 71.4 | 67.5 | 67.5 |
| d5_bandall_rms | 65.3 | 60.2 | 53.5 | 56.7 | 55.5 | 58.3 | 58.3 |
| d2_ewma_task | 71.5 | 56.3 | 70.6 | 70.1 | 69.4 | 67.6 | 67.6 |
| d2_cusum_tce_acm | 68.9 | 56.6 | 73.7 | 66.1 | 68.6 | 66.8 | 66.8 |
| d2_cusum_pooled | 72.6 | 52.3 | 70.7 | 69.6 | 70.8 | 67.2 | 67.2 |
| d1_bal2_tstd | 65.8 | 60.5 | 72.8 | 70.3 | 71.0 | 68.1 | 68.1 |
| d1_res2_tstd | 62.1 | 61.3 | 72.8 | 69.0 | 67.8 | 66.6 | 66.6 |
| d7_self_tce | 66.6 | 50.9 | 62.6 | 63.6 | 60.9 | 60.9 | 60.9 |
| d1_lr2_raw | 63.8 | 56.7 | 72.5 | 70.9 | 72.3 | 67.2 | 67.2 |
| d1_lr2_tstd | 62.4 | 61.6 | 72.9 | 68.4 | 69.9 | 67.0 | 67.0 |
| d1_rank_all_tstd | 68.8 | 55.6 | 72.3 | 68.3 | 68.6 | 66.7 | 66.7 |
| d7_self_tce_k5 | 65.0 | 54.2 | 62.0 | 63.9 | 53.8 | 59.8 | 59.8 |
| d5_band2_pooled | 67.2 | 64.3 | 69.7 | 61.0 | 62.3 | 64.9 | 64.9 |
| d7_self_rank_all | 67.7 | 48.6 | 65.9 | 67.3 | 59.3 | 61.8 | 61.8 |
| d6_cross_bal | 68.5 | 48.0 | 60.0 | 67.7 | 71.2 | 63.1 | 63.1 |
| d2_eproc_task | 66.0 | 58.4 | 71.8 | 69.5 | 63.2 | 65.8 | 65.8 |
| d1_rank2_tstd | 73.7 | 59.7 | 68.9 | 70.3 | 69.6 | 68.4 | 68.4 |
| d5_band2_nn | 63.8 | 63.2 | 65.9 | 55.0 | 61.0 | 61.8 | 61.8 |
| d3_remfail2 | 69.8 | 45.9 | 60.6 | 61.6 | 61.8 | 60.0 | 60.0 |
| d3_negcumhaz2 | 59.4 | 42.4 | 62.0 | 56.4 | 33.4 | 50.7 | 50.7 |
| d3_cumhaz_all | 64.0 | 43.3 | 61.5 | 56.1 | 32.9 | 51.6 | 51.6 |
| d3_cumhaz2 | 59.4 | 42.4 | 62.0 | 56.4 | 33.4 | 50.7 | 50.7 |

## Unseen protocol (task-disjoint dev): decision value at 10 % (failing time saved %) per setting (cell † = provisional reference)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean (all) | mean (valid cells) |
|---|---|---|---|---|---|---|---|
| ref_stac (ref) | 39.9 | 16.8 | 40.8 | 44.3 | 44.9 | 37.4 | 37.4 |
| ref_stac_tasknorm (ref) | 39.9 | 16.8 | 40.8 | 44.3 | 44.9 | 37.4 | 37.4 |
| ref_knnprior (ref) | 32.0 | 8.3 | 34.5 | 8.2 | 22.4 | 21.1 | 21.1 |
| ref_lookup (ref) | 32.0 | 8.3 | 34.5 | 8.4 | 22.4 | 21.1 | 21.1 |
| gate_timer (ref) | 32.0 | 8.3 | 34.5 | 8.4 | 22.4 | 21.1 | 21.1 |
| d13_stack_gbt | 39.8 | 26.2 | 44.4 | 43.5 | 43.2 | 39.4 | 39.4 |
| d13_stack_lin | 44.8 | 26.7 | 45.0 | 43.7 | 41.9 | 40.4 | 40.4 |
| d1_gbt_all_tstd | 36.3 | 29.2 | 45.6 | 43.9 | 36.0 | 38.2 | 38.2 |
| d6_cross_rank | 37.7 | 24.9 | 38.1 | 35.9 | 34.5 | 34.2 | 34.2 |
| d1_gru2_tstd | 42.3 | 30.1 | 45.1 | 45.9 | 41.3 | 40.9 | 40.9 |
| d2_cusum_task | 45.0 | 16.8 | 35.4 | 37.1 | 39.9 | 34.9 | 34.9 |
| d1_bal_all_tstd | 44.8 | 28.0 | 46.1 | 43.1 | 35.5 | 39.5 | 39.5 |
| d1_gbt2_tstd | 43.5 | 25.9 | 39.3 | 43.2 | 38.7 | 38.1 | 38.1 |
| d2_ph_task | 45.2 | 16.9 | 36.9 | 38.6 | 40.1 | 35.5 | 35.5 |
| d5_bandall_rms | 31.8 | 21.1 | 34.5 | 14.0 | 32.8 | 26.8 | 26.8 |
| d2_ewma_task | 35.9 | 11.9 | 33.7 | 37.4 | 25.8 | 28.9 | 28.9 |
| d2_cusum_tce_acm | 43.9 | 20.5 | 43.4 | 29.0 | 31.0 | 33.6 | 33.6 |
| d2_cusum_pooled | 45.0 | 16.8 | 35.4 | 37.1 | 39.9 | 34.9 | 34.9 |
| d1_bal2_tstd | 40.1 | 30.0 | 40.5 | 41.6 | 40.8 | 38.6 | 38.6 |
| d1_res2_tstd | 37.5 | 32.7 | 41.6 | 41.2 | 39.0 | 38.4 | 38.4 |
| d7_self_tce | 38.3 | 12.2 | 34.5 | 28.6 | 27.9 | 28.3 | 28.3 |
| d1_lr2_raw | 39.6 | 31.0 | 43.8 | 41.0 | 41.5 | 39.4 | 39.4 |
| d1_lr2_tstd | 37.6 | 33.7 | 41.3 | 41.8 | 41.9 | 39.3 | 39.3 |
| d1_rank_all_tstd | 43.8 | 20.9 | 34.5 | 37.7 | 33.6 | 34.1 | 34.1 |
| d7_self_tce_k5 | 38.9 | 12.7 | 34.5 | 26.0 | 23.5 | 27.1 | 27.1 |
| d5_band2_pooled | 35.1 | 22.1 | 34.5 | 15.5 | 35.0 | 28.5 | 28.5 |
| d7_self_rank_all | 38.6 | 13.2 | 34.5 | 34.0 | 24.0 | 28.9 | 28.9 |
| d6_cross_bal | 39.6 | 24.1 | 40.4 | 38.4 | 39.1 | 36.3 | 36.3 |
| d2_eproc_task | 40.8 | 11.8 | 40.4 | 36.3 | 36.1 | 33.1 | 33.1 |
| d1_rank2_tstd | 35.7 | 28.6 | 34.4 | 41.3 | 37.9 | 35.6 | 35.6 |
| d5_band2_nn | 33.3 | 19.4 | 34.5 | 8.0 | 30.7 | 25.2 | 25.2 |
| d3_remfail2 | 32.5 | 16.8 | 34.5 | 18.0 | 29.7 | 26.3 | 26.3 |
| d3_negcumhaz2 | 33.3 | 10.4 | 34.5 | 11.8 | 19.9 | 22.0 | 22.0 |
| d3_cumhaz_all | 32.3 | 14.2 | 34.5 | 8.4 | 21.7 | 22.2 | 22.2 |
| d3_cumhaz2 | 35.4 | 14.5 | 34.5 | 8.6 | 22.4 | 23.1 | 23.1 |

## Unseen protocol (task-disjoint dev): per-task false-alarm sd at alpha 0.15 per setting (cell † = provisional reference)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean (all) | mean (valid cells) |
|---|---|---|---|---|---|---|---|
| ref_stac (ref) | 9.3 | 9.7 | 14.8 | 15.1 | 6.3 | 11.1 | 11.1 |
| ref_stac_tasknorm (ref) | 9.3 | 9.7 | 14.8 | 15.1 | 6.3 | 11.1 | 11.1 |
| ref_knnprior (ref) | 52.7 | 52.7 | 49.2 | 34.5 | 34.8 | 44.8 | 44.8 |
| ref_lookup (ref) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| d13_stack_gbt | 6.5 | 5.7 | 14.0 | 15.7 | 3.5 | 9.1 | 9.1 |
| d13_stack_lin | 11.2 | 12.3 | 11.5 | 15.6 | 6.6 | 11.4 | 11.4 |
| d1_gbt_all_tstd | 5.3 | 6.5 | 14.1 | 15.1 | 6.3 | 9.5 | 9.5 |
| d6_cross_rank | 9.8 | 6.9 | 14.0 | 25.8 | 2.8 | 11.9 | 11.9 |
| d1_gru2_tstd | 10.8 | 14.9 | 13.1 | 15.1 | 3.5 | 11.5 | 11.5 |
| d2_cusum_task | 8.7 | 9.6 | 14.8 | 14.7 | 6.5 | 10.9 | 10.9 |
| d1_bal_all_tstd | 11.2 | 12.3 | 11.9 | 15.7 | 6.6 | 11.5 | 11.5 |
| d1_gbt2_tstd | 8.6 | 8.7 | 12.0 | 16.4 | 8.6 | 10.9 | 10.9 |
| d2_ph_task | 9.9 | 8.2 | 14.7 | 15.2 | 6.7 | 10.9 | 10.9 |
| d5_bandall_rms | 13.8 | 12.5 | 18.2 | 14.8 | 6.4 | 13.1 | 13.1 |
| d2_ewma_task | 10.6 | 9.2 | 14.7 | 16.8 | 3.5 | 11.0 | 11.0 |
| d2_cusum_tce_acm | 13.3 | 12.9 | 16.6 | 18.9 | 2.3 | 12.8 | 12.8 |
| d2_cusum_pooled | 8.7 | 9.6 | 14.8 | 14.7 | 6.5 | 10.9 | 10.9 |
| d1_bal2_tstd | 10.1 | 13.8 | 10.3 | 16.8 | 3.4 | 10.9 | 10.9 |
| d1_res2_tstd | 6.1 | 14.5 | 16.5 | 19.8 | 5.5 | 12.5 | 12.5 |
| d7_self_tce | 9.6 | 10.6 | 10.7 | 17.7 | 6.9 | 11.1 | 11.1 |
| d1_lr2_raw | 6.9 | 7.8 | 17.4 | 18.0 | 4.3 | 10.9 | 10.9 |
| d1_lr2_tstd | 7.5 | 13.9 | 18.0 | 18.1 | 4.0 | 12.3 | 12.3 |
| d1_rank_all_tstd | 12.5 | 12.4 | 17.9 | 20.2 | 1.8 | 13.0 | 13.0 |
| d7_self_tce_k5 | 9.1 | 8.9 | 10.4 | 19.8 | 2.8 | 10.2 | 10.2 |
| d5_band2_pooled | 8.1 | 15.1 | 12.1 | 16.4 | 3.0 | 10.9 | 10.9 |
| d7_self_rank_all | 4.9 | 8.2 | 12.1 | 16.1 | 5.4 | 9.3 | 9.3 |
| d6_cross_bal | 6.4 | 11.1 | 11.0 | 17.6 | 6.8 | 10.6 | 10.6 |
| d2_eproc_task | 11.5 | 10.2 | 16.2 | 19.1 | 2.2 | 11.8 | 11.8 |
| d1_rank2_tstd | 6.0 | 11.4 | 21.4 | 17.1 | 4.0 | 12.0 | 12.0 |
| d5_band2_nn | 12.0 | 15.6 | 14.6 | 15.7 | 4.9 | 12.6 | 12.6 |
| d3_remfail2 | 12.8 | 4.1 | 14.1 | 15.4 | 6.9 | 10.7 | 10.7 |
| d3_negcumhaz2 | 6.7 | 6.5 | 14.8 | 19.9 | 4.1 | 10.4 | 10.4 |
| d3_cumhaz_all | 11.0 | 8.9 | 14.5 | 18.2 | 6.3 | 11.8 | 11.8 |
| d3_cumhaz2 | 10.5 | 10.6 | 17.8 | 19.1 | 6.6 | 12.9 | 12.9 |


## Best variant of each direction against the reference rows, per setting

Best = highest seen-mean dev RUN q .25 within the direction (the leaderboard's sort key).

### D1: `d1_gbt_all_tstd` (10 variants screened in D1) — gradient-boosted trees (monotone + on chunk-error integrals), task-balanced, ALL features integrated (cum/mean/max/last) + standardised

**seen**

| row | pi0 run25 | OpenVLA run25 | GR00T run25 | pi0.5-S run25 | pi0.5-L run25 | pi0 run50 | OpenVLA run50 | GR00T run50 | pi0.5-S run50 | pi0.5-L run50 | pi0 paper | OpenVLA paper | GR00T paper | pi0.5-S paper | pi0.5-L paper | pi0 dec10 | OpenVLA dec10 | GR00T dec10 | pi0.5-S dec10 | pi0.5-L dec10 | pi0 far_sd | OpenVLA far_sd | GR00T far_sd | pi0.5-S far_sd | pi0.5-L far_sd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| d1_gbt_all_tstd | 60.6 | 76.8 | 69.8 | 63.6 | 60.5 | 59.5 | 86.3 | 75.5 | 61.5 | 50.0 | 86.6 | 82.7 | 85.2 | 78.5 | 74.5 | 63.6 | 47.6 | 56.9 | 33.0 | 38.0 | 8.5 | 10.5 | 12.2 | 11.7 | 38.4 |
| actprobe | 60.2† | 74.0† | 65.9† | 66.3† | 71.6† | 73.4† | 82.6† | 70.2† | 65.4† | 75.0† | 87.1† | 81.0† | 84.2† | 80.6† | 78.2† | 63.0† | 43.2† | 58.3† | 35.9† | 38.0† | 25.1† | 22.2† | 35.8† | 24.1† | 37.8† |
| action_only | 61.1† | 75.7† | 66.1† | 64.6† | 74.9† | 68.0† | 78.2† | 68.0† | 72.7† | 72.2† | 79.8† | 77.9† | 78.3† | 71.4† | 74.8† | 61.5† | 39.2† | 56.3† | 34.8† | 38.0† | 21.1† | 14.2† | 24.4† | 16.0† | 33.3† |
| r3_ev_bal10 | 65.9† | 80.2† | 69.8† | 68.5† | 74.6† | 68.0† | 83.9† | 71.8† | 63.2† | 66.7† | 71.7† | 73.7† | 75.6† | 71.4† | 75.0† | 62.2† | 41.8† | 57.1† | 33.8† | 38.0† | 30.5† | 9.6† | 15.6† | 15.4† | 11.6† |
| ref_stac | 67.3 | 53.6 | 65.2 | 62.3 | 67.9 | 75.7 | 45.5 | 66.2 | 66.7 | 66.7 | 68.2 | 49.3 | 73.6 | 64.8 | 71.2 | 61.5 | 31.4 | 50.9 | 36.7 | 38.0 | 13.9 | 9.4 | 22.0 | 17.2 | 10.9 |
| ref_lookup | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 85.8 | 70.5 | 80.6 | 76.5 | 71.4 | 63.6 | 30.4 | 50.1 | 37.2 | 38.0 | 34.3 | 37.3 | 45.4 | 43.1 | 44.7 |
| gate_timer |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 63.6 | 29.2 | 49.5 | 37.2 | 38.0 |  |  |  |  |  |

**unseen**

| row | pi0 run25 | OpenVLA run25 | GR00T run25 | pi0.5-S run25 | pi0.5-L run25 | pi0 paper | OpenVLA paper | GR00T paper | pi0.5-S paper | pi0.5-L paper | pi0 dec10 | OpenVLA dec10 | GR00T dec10 | pi0.5-S dec10 | pi0.5-L dec10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| d1_gbt_all_tstd | 45.8 | 68.0 | 66.0 | 58.5 | 65.3 | 59.7 | 67.7 | 70.9 | 66.8 | 64.0 | 36.3 | 29.2 | 45.6 | 43.9 | 36.0 |
| ref_stac | 65.1 | 53.9 | 64.2 | 70.8 | 71.7 | 59.2 | 50.3 | 69.6 | 70.3 | 71.9 | 39.9 | 16.8 | 40.8 | 44.3 | 44.9 |
| ref_lookup | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 32.0 | 8.3 | 34.5 | 8.4 | 22.4 |
| gate_timer |  |  |  |  |  |  |  |  |  |  | 32.0 | 8.3 | 34.5 | 8.4 | 22.4 |


### D13: `d13_stack_gbt` (2 variants screened in D13) — non-negative stacking (ranking loss, cross-fitted K=3 inside fit) of STAC-Single, d1_gbt_all_tstd and d7_self_tce

**seen**

| row | pi0 run25 | OpenVLA run25 | GR00T run25 | pi0.5-S run25 | pi0.5-L run25 | pi0 run50 | OpenVLA run50 | GR00T run50 | pi0.5-S run50 | pi0.5-L run50 | pi0 paper | OpenVLA paper | GR00T paper | pi0.5-S paper | pi0.5-L paper | pi0 dec10 | OpenVLA dec10 | GR00T dec10 | pi0.5-S dec10 | pi0.5-L dec10 | pi0 far_sd | OpenVLA far_sd | GR00T far_sd | pi0.5-S far_sd | pi0.5-L far_sd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| d13_stack_gbt | 60.1 | 78.7 | 69.9 | 63.4 | 64.2 | 62.2 | 85.8 | 75.3 | 69.2 | 50.0 | 86.9 | 83.4 | 85.3 | 78.9 | 77.2 | 63.6 | 44.7 | 56.4 | 34.2 | 38.0 | 11.2 | 10.4 | 12.9 | 15.9 | 33.3 |
| actprobe | 60.2† | 74.0† | 65.9† | 66.3† | 71.6† | 73.4† | 82.6† | 70.2† | 65.4† | 75.0† | 87.1† | 81.0† | 84.2† | 80.6† | 78.2† | 63.0† | 43.2† | 58.3† | 35.9† | 38.0† | 25.1† | 22.2† | 35.8† | 24.1† | 37.8† |
| action_only | 61.1† | 75.7† | 66.1† | 64.6† | 74.9† | 68.0† | 78.2† | 68.0† | 72.7† | 72.2† | 79.8† | 77.9† | 78.3† | 71.4† | 74.8† | 61.5† | 39.2† | 56.3† | 34.8† | 38.0† | 21.1† | 14.2† | 24.4† | 16.0† | 33.3† |
| r3_ev_bal10 | 65.9† | 80.2† | 69.8† | 68.5† | 74.6† | 68.0† | 83.9† | 71.8† | 63.2† | 66.7† | 71.7† | 73.7† | 75.6† | 71.4† | 75.0† | 62.2† | 41.8† | 57.1† | 33.8† | 38.0† | 30.5† | 9.6† | 15.6† | 15.4† | 11.6† |
| ref_stac | 67.3 | 53.6 | 65.2 | 62.3 | 67.9 | 75.7 | 45.5 | 66.2 | 66.7 | 66.7 | 68.2 | 49.3 | 73.6 | 64.8 | 71.2 | 61.5 | 31.4 | 50.9 | 36.7 | 38.0 | 13.9 | 9.4 | 22.0 | 17.2 | 10.9 |
| ref_lookup | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 85.8 | 70.5 | 80.6 | 76.5 | 71.4 | 63.6 | 30.4 | 50.1 | 37.2 | 38.0 | 34.3 | 37.3 | 45.4 | 43.1 | 44.7 |
| gate_timer |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 63.6 | 29.2 | 49.5 | 37.2 | 38.0 |  |  |  |  |  |

**unseen**

| row | pi0 run25 | OpenVLA run25 | GR00T run25 | pi0.5-S run25 | pi0.5-L run25 | pi0 paper | OpenVLA paper | GR00T paper | pi0.5-S paper | pi0.5-L paper | pi0 dec10 | OpenVLA dec10 | GR00T dec10 | pi0.5-S dec10 | pi0.5-L dec10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| d13_stack_gbt | 54.5 | 69.0 | 66.4 | 64.4 | 68.5 | 65.0 | 67.7 | 71.0 | 69.9 | 68.1 | 39.8 | 26.2 | 44.4 | 43.5 | 43.2 |
| ref_stac | 65.1 | 53.9 | 64.2 | 70.8 | 71.7 | 59.2 | 50.3 | 69.6 | 70.3 | 71.9 | 39.9 | 16.8 | 40.8 | 44.3 | 44.9 |
| ref_lookup | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 32.0 | 8.3 | 34.5 | 8.4 | 22.4 |
| gate_timer |  |  |  |  |  |  |  |  |  |  | 32.0 | 8.3 | 34.5 | 8.4 | 22.4 |


### D2: `d2_cusum_task` (6 variants screened in D2) — CUSUM (kappa 0.5) of the chunk error standardised per task and call index against fit successes

**seen**

| row | pi0 run25 | OpenVLA run25 | GR00T run25 | pi0.5-S run25 | pi0.5-L run25 | pi0 run50 | OpenVLA run50 | GR00T run50 | pi0.5-S run50 | pi0.5-L run50 | pi0 paper | OpenVLA paper | GR00T paper | pi0.5-S paper | pi0.5-L paper | pi0 dec10 | OpenVLA dec10 | GR00T dec10 | pi0.5-S dec10 | pi0.5-L dec10 | pi0 far_sd | OpenVLA far_sd | GR00T far_sd | pi0.5-S far_sd | pi0.5-L far_sd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| d2_cusum_task | 62.0 | 63.1 | 64.7 | 64.5 | 70.0 | 70.3 | 59.7 | 63.1 | 61.5 | 58.3 | 87.9 | 74.0 | 83.4 | 78.0 | 78.2 | 61.1 | 30.9 | 52.3 | 36.7 | 38.0 | 7.8 | 7.5 | 10.4 | 12.4 | 17.2 |
| actprobe | 60.2† | 74.0† | 65.9† | 66.3† | 71.6† | 73.4† | 82.6† | 70.2† | 65.4† | 75.0† | 87.1† | 81.0† | 84.2† | 80.6† | 78.2† | 63.0† | 43.2† | 58.3† | 35.9† | 38.0† | 25.1† | 22.2† | 35.8† | 24.1† | 37.8† |
| action_only | 61.1† | 75.7† | 66.1† | 64.6† | 74.9† | 68.0† | 78.2† | 68.0† | 72.7† | 72.2† | 79.8† | 77.9† | 78.3† | 71.4† | 74.8† | 61.5† | 39.2† | 56.3† | 34.8† | 38.0† | 21.1† | 14.2† | 24.4† | 16.0† | 33.3† |
| r3_ev_bal10 | 65.9† | 80.2† | 69.8† | 68.5† | 74.6† | 68.0† | 83.9† | 71.8† | 63.2† | 66.7† | 71.7† | 73.7† | 75.6† | 71.4† | 75.0† | 62.2† | 41.8† | 57.1† | 33.8† | 38.0† | 30.5† | 9.6† | 15.6† | 15.4† | 11.6† |
| ref_stac | 67.3 | 53.6 | 65.2 | 62.3 | 67.9 | 75.7 | 45.5 | 66.2 | 66.7 | 66.7 | 68.2 | 49.3 | 73.6 | 64.8 | 71.2 | 61.5 | 31.4 | 50.9 | 36.7 | 38.0 | 13.9 | 9.4 | 22.0 | 17.2 | 10.9 |
| ref_lookup | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 85.8 | 70.5 | 80.6 | 76.5 | 71.4 | 63.6 | 30.4 | 50.1 | 37.2 | 38.0 | 34.3 | 37.3 | 45.4 | 43.1 | 44.7 |
| gate_timer |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 63.6 | 29.2 | 49.5 | 37.2 | 38.0 |  |  |  |  |  |

**unseen**

| row | pi0 run25 | OpenVLA run25 | GR00T run25 | pi0.5-S run25 | pi0.5-L run25 | pi0 paper | OpenVLA paper | GR00T paper | pi0.5-S paper | pi0.5-L paper | pi0 dec10 | OpenVLA dec10 | GR00T dec10 | pi0.5-S dec10 | pi0.5-L dec10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| d2_cusum_task | 64.6 | 55.5 | 62.5 | 66.0 | 70.7 | 72.6 | 52.3 | 70.7 | 69.6 | 70.8 | 45.0 | 16.8 | 35.4 | 37.1 | 39.9 |
| ref_stac | 65.1 | 53.9 | 64.2 | 70.8 | 71.7 | 59.2 | 50.3 | 69.6 | 70.3 | 71.9 | 39.9 | 16.8 | 40.8 | 44.3 | 44.9 |
| ref_lookup | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 32.0 | 8.3 | 34.5 | 8.4 | 22.4 |
| gate_timer |  |  |  |  |  |  |  |  |  |  | 32.0 | 8.3 | 34.5 | 8.4 | 22.4 |


### D3: `d3_remfail2` (4 variants screened in D3) — same hazard; evidence = log P(no success until the step limit | covariates frozen at t)

**seen**

| row | pi0 run25 | OpenVLA run25 | GR00T run25 | pi0.5-S run25 | pi0.5-L run25 | pi0 run50 | OpenVLA run50 | GR00T run50 | pi0.5-S run50 | pi0.5-L run50 | pi0 paper | OpenVLA paper | GR00T paper | pi0.5-S paper | pi0.5-L paper | pi0 dec10 | OpenVLA dec10 | GR00T dec10 | pi0.5-S dec10 | pi0.5-L dec10 | pi0 far_sd | OpenVLA far_sd | GR00T far_sd | pi0.5-S far_sd | pi0.5-L far_sd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| d3_remfail2 | 57.2 | 57.0 | 42.9 | 58.6 | 62.1 | 64.9 | 55.9 | 44.1 | 46.2 | 41.7 | 86.4 | 69.6 | 80.2 | 76.9 | 73.3 | 63.6 | 29.9 | 49.5 | 37.2 | 38.0 | 10.9 | 6.0 | 13.4 | 13.6 | 7.7 |
| actprobe | 60.2† | 74.0† | 65.9† | 66.3† | 71.6† | 73.4† | 82.6† | 70.2† | 65.4† | 75.0† | 87.1† | 81.0† | 84.2† | 80.6† | 78.2† | 63.0† | 43.2† | 58.3† | 35.9† | 38.0† | 25.1† | 22.2† | 35.8† | 24.1† | 37.8† |
| action_only | 61.1† | 75.7† | 66.1† | 64.6† | 74.9† | 68.0† | 78.2† | 68.0† | 72.7† | 72.2† | 79.8† | 77.9† | 78.3† | 71.4† | 74.8† | 61.5† | 39.2† | 56.3† | 34.8† | 38.0† | 21.1† | 14.2† | 24.4† | 16.0† | 33.3† |
| r3_ev_bal10 | 65.9† | 80.2† | 69.8† | 68.5† | 74.6† | 68.0† | 83.9† | 71.8† | 63.2† | 66.7† | 71.7† | 73.7† | 75.6† | 71.4† | 75.0† | 62.2† | 41.8† | 57.1† | 33.8† | 38.0† | 30.5† | 9.6† | 15.6† | 15.4† | 11.6† |
| ref_stac | 67.3 | 53.6 | 65.2 | 62.3 | 67.9 | 75.7 | 45.5 | 66.2 | 66.7 | 66.7 | 68.2 | 49.3 | 73.6 | 64.8 | 71.2 | 61.5 | 31.4 | 50.9 | 36.7 | 38.0 | 13.9 | 9.4 | 22.0 | 17.2 | 10.9 |
| ref_lookup | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 85.8 | 70.5 | 80.6 | 76.5 | 71.4 | 63.6 | 30.4 | 50.1 | 37.2 | 38.0 | 34.3 | 37.3 | 45.4 | 43.1 | 44.7 |
| gate_timer |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 63.6 | 29.2 | 49.5 | 37.2 | 38.0 |  |  |  |  |  |

**unseen**

| row | pi0 run25 | OpenVLA run25 | GR00T run25 | pi0.5-S run25 | pi0.5-L run25 | pi0 paper | OpenVLA paper | GR00T paper | pi0.5-S paper | pi0.5-L paper | pi0 dec10 | OpenVLA dec10 | GR00T dec10 | pi0.5-S dec10 | pi0.5-L dec10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| d3_remfail2 | 50.7 | 49.5 | 43.3 | 50.0 | 65.8 | 69.8 | 45.9 | 60.6 | 61.6 | 61.8 | 32.5 | 16.8 | 34.5 | 18.0 | 29.7 |
| ref_stac | 65.1 | 53.9 | 64.2 | 70.8 | 71.7 | 59.2 | 50.3 | 69.6 | 70.3 | 71.9 | 39.9 | 16.8 | 40.8 | 44.3 | 44.9 |
| ref_lookup | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 32.0 | 8.3 | 34.5 | 8.4 | 22.4 |
| gate_timer |  |  |  |  |  |  |  |  |  |  | 32.0 | 8.3 | 34.5 | 8.4 | 22.4 |


### D5: `d5_bandall_rms` (3 variants screened in D5) — band of the running mean of ALL features, instruction neighbours, rms deviation

**seen**

| row | pi0 run25 | OpenVLA run25 | GR00T run25 | pi0.5-S run25 | pi0.5-L run25 | pi0 run50 | OpenVLA run50 | GR00T run50 | pi0.5-S run50 | pi0.5-L run50 | pi0 paper | OpenVLA paper | GR00T paper | pi0.5-S paper | pi0.5-L paper | pi0 dec10 | OpenVLA dec10 | GR00T dec10 | pi0.5-S dec10 | pi0.5-L dec10 | pi0 far_sd | OpenVLA far_sd | GR00T far_sd | pi0.5-S far_sd | pi0.5-L far_sd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| d5_bandall_rms | 56.2 | 71.2 | 62.5 | 57.8 | 71.1 | 59.5 | 77.7 | 58.3 | 48.7 | 50.0 | 85.6 | 75.2 | 82.3 | 74.6 | 75.4 | 60.6 | 34.7 | 49.5 | 37.2 | 38.0 | 11.9 | 12.3 | 6.2 | 12.1 | 41.2 |
| actprobe | 60.2† | 74.0† | 65.9† | 66.3† | 71.6† | 73.4† | 82.6† | 70.2† | 65.4† | 75.0† | 87.1† | 81.0† | 84.2† | 80.6† | 78.2† | 63.0† | 43.2† | 58.3† | 35.9† | 38.0† | 25.1† | 22.2† | 35.8† | 24.1† | 37.8† |
| action_only | 61.1† | 75.7† | 66.1† | 64.6† | 74.9† | 68.0† | 78.2† | 68.0† | 72.7† | 72.2† | 79.8† | 77.9† | 78.3† | 71.4† | 74.8† | 61.5† | 39.2† | 56.3† | 34.8† | 38.0† | 21.1† | 14.2† | 24.4† | 16.0† | 33.3† |
| r3_ev_bal10 | 65.9† | 80.2† | 69.8† | 68.5† | 74.6† | 68.0† | 83.9† | 71.8† | 63.2† | 66.7† | 71.7† | 73.7† | 75.6† | 71.4† | 75.0† | 62.2† | 41.8† | 57.1† | 33.8† | 38.0† | 30.5† | 9.6† | 15.6† | 15.4† | 11.6† |
| ref_stac | 67.3 | 53.6 | 65.2 | 62.3 | 67.9 | 75.7 | 45.5 | 66.2 | 66.7 | 66.7 | 68.2 | 49.3 | 73.6 | 64.8 | 71.2 | 61.5 | 31.4 | 50.9 | 36.7 | 38.0 | 13.9 | 9.4 | 22.0 | 17.2 | 10.9 |
| ref_lookup | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 85.8 | 70.5 | 80.6 | 76.5 | 71.4 | 63.6 | 30.4 | 50.1 | 37.2 | 38.0 | 34.3 | 37.3 | 45.4 | 43.1 | 44.7 |
| gate_timer |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 63.6 | 29.2 | 49.5 | 37.2 | 38.0 |  |  |  |  |  |

**unseen**

| row | pi0 run25 | OpenVLA run25 | GR00T run25 | pi0.5-S run25 | pi0.5-L run25 | pi0 paper | OpenVLA paper | GR00T paper | pi0.5-S paper | pi0.5-L paper | pi0 dec10 | OpenVLA dec10 | GR00T dec10 | pi0.5-S dec10 | pi0.5-L dec10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| d5_bandall_rms | 51.1 | 65.7 | 55.9 | 54.7 | 56.3 | 65.3 | 60.2 | 53.5 | 56.7 | 55.5 | 31.8 | 21.1 | 34.5 | 14.0 | 32.8 |
| ref_stac | 65.1 | 53.9 | 64.2 | 70.8 | 71.7 | 59.2 | 50.3 | 69.6 | 70.3 | 71.9 | 39.9 | 16.8 | 40.8 | 44.3 | 44.9 |
| ref_lookup | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 32.0 | 8.3 | 34.5 | 8.4 | 22.4 |
| gate_timer |  |  |  |  |  |  |  |  |  |  | 32.0 | 8.3 | 34.5 | 8.4 | 22.4 |


### D6: `d6_cross_rank` (2 variants screened in D6) — one ranking-loss evidence model over the 5 settings' fit parts (pairs within setting and task)

**seen**

| row | pi0 run25 | OpenVLA run25 | GR00T run25 | pi0.5-S run25 | pi0.5-L run25 | pi0 run50 | OpenVLA run50 | GR00T run50 | pi0.5-S run50 | pi0.5-L run50 | pi0 paper | OpenVLA paper | GR00T paper | pi0.5-S paper | pi0.5-L paper | pi0 dec10 | OpenVLA dec10 | GR00T dec10 | pi0.5-S dec10 | pi0.5-L dec10 | pi0 far_sd | OpenVLA far_sd | GR00T far_sd | pi0.5-S far_sd | pi0.5-L far_sd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| d6_cross_rank | 65.9 | 69.8 | 63.0 | 63.8 | 65.3 | 79.7 | 74.9 | 68.1 | 66.7 | 58.3 | 88.6 | 74.9 | 82.2 | 77.7 | 73.8 | 63.6 | 31.3 | 49.5 | 37.2 | 38.0 | 12.0 | 16.2 | 14.0 | 25.3 | 23.9 |
| actprobe | 60.2† | 74.0† | 65.9† | 66.3† | 71.6† | 73.4† | 82.6† | 70.2† | 65.4† | 75.0† | 87.1† | 81.0† | 84.2† | 80.6† | 78.2† | 63.0† | 43.2† | 58.3† | 35.9† | 38.0† | 25.1† | 22.2† | 35.8† | 24.1† | 37.8† |
| action_only | 61.1† | 75.7† | 66.1† | 64.6† | 74.9† | 68.0† | 78.2† | 68.0† | 72.7† | 72.2† | 79.8† | 77.9† | 78.3† | 71.4† | 74.8† | 61.5† | 39.2† | 56.3† | 34.8† | 38.0† | 21.1† | 14.2† | 24.4† | 16.0† | 33.3† |
| r3_ev_bal10 | 65.9† | 80.2† | 69.8† | 68.5† | 74.6† | 68.0† | 83.9† | 71.8† | 63.2† | 66.7† | 71.7† | 73.7† | 75.6† | 71.4† | 75.0† | 62.2† | 41.8† | 57.1† | 33.8† | 38.0† | 30.5† | 9.6† | 15.6† | 15.4† | 11.6† |
| ref_stac | 67.3 | 53.6 | 65.2 | 62.3 | 67.9 | 75.7 | 45.5 | 66.2 | 66.7 | 66.7 | 68.2 | 49.3 | 73.6 | 64.8 | 71.2 | 61.5 | 31.4 | 50.9 | 36.7 | 38.0 | 13.9 | 9.4 | 22.0 | 17.2 | 10.9 |
| ref_lookup | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 85.8 | 70.5 | 80.6 | 76.5 | 71.4 | 63.6 | 30.4 | 50.1 | 37.2 | 38.0 | 34.3 | 37.3 | 45.4 | 43.1 | 44.7 |
| gate_timer |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 63.6 | 29.2 | 49.5 | 37.2 | 38.0 |  |  |  |  |  |

**unseen**

| row | pi0 run25 | OpenVLA run25 | GR00T run25 | pi0.5-S run25 | pi0.5-L run25 | pi0 paper | OpenVLA paper | GR00T paper | pi0.5-S paper | pi0.5-L paper | pi0 dec10 | OpenVLA dec10 | GR00T dec10 | pi0.5-S dec10 | pi0.5-L dec10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| d6_cross_rank | 66.7 | 64.6 | 61.4 | 62.8 | 70.8 | 74.6 | 61.1 | 71.7 | 67.6 | 70.1 | 37.7 | 24.9 | 38.1 | 35.9 | 34.5 |
| ref_stac | 65.1 | 53.9 | 64.2 | 70.8 | 71.7 | 59.2 | 50.3 | 69.6 | 70.3 | 71.9 | 39.9 | 16.8 | 40.8 | 44.3 | 44.9 |
| ref_lookup | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 32.0 | 8.3 | 34.5 | 8.4 | 22.4 |
| gate_timer |  |  |  |  |  |  |  |  |  |  | 32.0 | 8.3 | 34.5 | 8.4 | 22.4 |


### D7: `d7_self_tce` (3 variants screened in D7) — chunk error standardised by the episode's own first 3 calls; cumulative positive deviation

**seen**

| row | pi0 run25 | OpenVLA run25 | GR00T run25 | pi0.5-S run25 | pi0.5-L run25 | pi0 run50 | OpenVLA run50 | GR00T run50 | pi0.5-S run50 | pi0.5-L run50 | pi0 paper | OpenVLA paper | GR00T paper | pi0.5-S paper | pi0.5-L paper | pi0 dec10 | OpenVLA dec10 | GR00T dec10 | pi0.5-S dec10 | pi0.5-L dec10 | pi0 far_sd | OpenVLA far_sd | GR00T far_sd | pi0.5-S far_sd | pi0.5-L far_sd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| d7_self_tce | 61.5 | 63.3 | 59.8 | 65.3 | 58.9 | 60.8 | 61.1 | 61.9 | 66.7 | 66.7 | 86.5 | 73.5 | 82.0 | 76.5 | 74.0 | 63.6 | 28.2 | 49.5 | 37.2 | 38.0 | 15.0 | 10.4 | 12.5 | 22.7 | 8.9 |
| actprobe | 60.2† | 74.0† | 65.9† | 66.3† | 71.6† | 73.4† | 82.6† | 70.2† | 65.4† | 75.0† | 87.1† | 81.0† | 84.2† | 80.6† | 78.2† | 63.0† | 43.2† | 58.3† | 35.9† | 38.0† | 25.1† | 22.2† | 35.8† | 24.1† | 37.8† |
| action_only | 61.1† | 75.7† | 66.1† | 64.6† | 74.9† | 68.0† | 78.2† | 68.0† | 72.7† | 72.2† | 79.8† | 77.9† | 78.3† | 71.4† | 74.8† | 61.5† | 39.2† | 56.3† | 34.8† | 38.0† | 21.1† | 14.2† | 24.4† | 16.0† | 33.3† |
| r3_ev_bal10 | 65.9† | 80.2† | 69.8† | 68.5† | 74.6† | 68.0† | 83.9† | 71.8† | 63.2† | 66.7† | 71.7† | 73.7† | 75.6† | 71.4† | 75.0† | 62.2† | 41.8† | 57.1† | 33.8† | 38.0† | 30.5† | 9.6† | 15.6† | 15.4† | 11.6† |
| ref_stac | 67.3 | 53.6 | 65.2 | 62.3 | 67.9 | 75.7 | 45.5 | 66.2 | 66.7 | 66.7 | 68.2 | 49.3 | 73.6 | 64.8 | 71.2 | 61.5 | 31.4 | 50.9 | 36.7 | 38.0 | 13.9 | 9.4 | 22.0 | 17.2 | 10.9 |
| ref_lookup | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 85.8 | 70.5 | 80.6 | 76.5 | 71.4 | 63.6 | 30.4 | 50.1 | 37.2 | 38.0 | 34.3 | 37.3 | 45.4 | 43.1 | 44.7 |
| gate_timer |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 63.6 | 29.2 | 49.5 | 37.2 | 38.0 |  |  |  |  |  |

**unseen**

| row | pi0 run25 | OpenVLA run25 | GR00T run25 | pi0.5-S run25 | pi0.5-L run25 | pi0 paper | OpenVLA paper | GR00T paper | pi0.5-S paper | pi0.5-L paper | pi0 dec10 | OpenVLA dec10 | GR00T dec10 | pi0.5-S dec10 | pi0.5-L dec10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| d7_self_tce | 59.7 | 52.9 | 58.0 | 64.6 | 62.3 | 66.6 | 50.9 | 62.6 | 63.6 | 60.9 | 38.3 | 12.2 | 34.5 | 28.6 | 27.9 |
| ref_stac | 65.1 | 53.9 | 64.2 | 70.8 | 71.7 | 59.2 | 50.3 | 69.6 | 70.3 | 71.9 | 39.9 | 16.8 | 40.8 | 44.3 | 44.9 |
| ref_lookup | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 32.0 | 8.3 | 34.5 | 8.4 | 22.4 |
| gate_timer |  |  |  |  |  |  |  |  |  |  | 32.0 | 8.3 | 34.5 | 8.4 | 22.4 |

## Promotion rule (§4b) per variant

(A) seen-mean RUN q .25 > ActProbe 67.6† and > STAC-Single 63.3; (B) seen-mean dec10 > gate + timer + ActProbe 47.7†. Both references are provisional (all five J2 benchmarks incomplete).

| variant | D | seen RUN.25 | A | seen dec10 (lost) | B | meets rule |
|---|---|---|---|---|---|---|
| d13_stack_gbt | D13 | 67.3 | no | 47.4 (10.5) | no | no |
| d13_stack_lin | D13 | 66.5 | no | 45.7 (11.6) | no | no |
| d1_gbt_all_tstd | D1 | 66.3 | no | 47.8 (10.7) | yes | **yes (provisional reference)** |
| d6_cross_rank | D6 | 65.5 | no | 43.9 (10.5) | no | no |
| d1_gru2_tstd | D1 | 64.9 | no | 45.1 (10.4) | no | no |
| d2_cusum_task | D2 | 64.9 | no | 43.8 (11.6) | no | no |
| d1_bal_all_tstd | D1 | 64.7 | no | 45.7 (11.0) | no | no |
| d1_gbt2_tstd | D1 | 64.5 | no | 46.6 (11.1) | no | no |
| d2_ph_task | D2 | 64.3 | no | 43.6 (11.3) | no | no |
| d5_bandall_rms | D5 | 63.8 | no | 44.0 (11.5) | no | no |
| d2_ewma_task | D2 | 63.6 | no | 44.6 (11.1) | no | no |
| d2_cusum_tce_acm | D2 | 63.4 | no | 44.5 (11.4) | no | no |
| d2_cusum_pooled | D2 | 63.3 | no | 42.9 (10.7) | no | no |
| d1_bal2_tstd | D1 | 63.0 | no | 45.7 (10.8) | no | no |
| d1_res2_tstd | D1 | 62.2 | no | 46.3 (11.0) | no | no |
| d7_self_tce | D7 | 61.8 | no | 43.3 (10.7) | no | no |
| d1_lr2_raw | D1 | 61.7 | no | 45.8 (10.6) | no | no |
| d1_lr2_tstd | D1 | 61.1 | no | 47.2 (11.0) | no | no |
| d1_rank_all_tstd | D1 | 60.9 | no | 45.1 (11.4) | no | no |
| d7_self_tce_k5 | D7 | 60.5 | no | 43.5 (10.8) | no | no |
| d5_band2_pooled | D5 | 60.3 | no | 44.7 (10.9) | no | no |
| d7_self_rank_all | D7 | 59.9 | no | 44.0 (10.8) | no | no |
| d6_cross_bal | D6 | 59.9 | no | 43.3 (10.6) | no | no |
| d2_eproc_task | D2 | 59.8 | no | 44.1 (10.8) | no | no |
| d1_rank2_tstd | D1 | 59.7 | no | 44.6 (11.2) | no | no |
| d5_band2_nn | D5 | 58.6 | no | 44.5 (10.7) | no | no |
| d3_remfail2 | D3 | 55.6 | no | 43.6 (11.4) | no | no |
| d3_negcumhaz2 | D3 | 49.7 | no | 43.5 (10.8) | no | no |
| d3_cumhaz_all | D3 | 40.1 | no | 43.7 (10.9) | no | no |
| d3_cumhaz2 | D3 | 37.9 | no | 43.6 (10.8) | no | no |

Variants meeting the rule: d1_gbt_all_tstd.

## Where variants lose: Δ dev RUN q .25 vs ref_stac (seen), per setting

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean | settings below |
|---|---|---|---|---|---|---|---|
| d13_stack_gbt | -7.2 | +25.1 | +4.7 | +1.0 | -3.7 | +4.0 | 2 |
| d13_stack_lin | -7.2 | +17.2 | -1.1 | +3.9 | +3.2 | +3.2 | 2 |
| d1_gbt_all_tstd | -6.7 | +23.2 | +4.6 | +1.2 | -7.4 | +3.0 | 2 |
| d6_cross_rank | -1.4 | +16.2 | -2.3 | +1.4 | -2.6 | +2.3 | 3 |
| d1_gru2_tstd | -4.8 | +19.7 | -3.4 | +0.0 | -3.2 | +1.7 | 3 |
| d2_cusum_task | -5.3 | +9.4 | -0.5 | +2.2 | +2.1 | +1.6 | 2 |
| d1_bal_all_tstd | -8.2 | +14.3 | -1.8 | +0.6 | +2.1 | +1.4 | 2 |
| d1_gbt2_tstd | -6.3 | +25.6 | +0.5 | -4.3 | -9.5 | +1.2 | 3 |
| d2_ph_task | -8.7 | +6.2 | +0.2 | +3.3 | +4.2 | +1.0 | 1 |
| d5_bandall_rms | -11.1 | +17.5 | -2.7 | -4.6 | +3.2 | +0.5 | 3 |
| d2_ewma_task | -9.1 | +6.2 | -0.2 | -0.9 | +5.8 | +0.3 | 3 |
| d2_cusum_tce_acm | -17.8 | +12.7 | +0.3 | +0.4 | +4.7 | +0.1 | 1 |
| d2_cusum_pooled | -1.9 | +5.9 | -0.8 | -3.1 | +0.0 | +0.0 | 3 |
| d1_bal2_tstd | -4.8 | +7.5 | -2.2 | -1.0 | -1.1 | -0.3 | 4 |
| d1_res2_tstd | -10.1 | +8.9 | -2.7 | -1.0 | -0.5 | -1.1 | 4 |
| d7_self_tce | -5.8 | +9.7 | -5.4 | +3.0 | -8.9 | -1.5 | 3 |
| d1_lr2_raw | -9.6 | +7.0 | -2.8 | -4.1 | +1.6 | -1.6 | 3 |
| d1_lr2_tstd | -17.3 | +13.2 | -2.6 | -3.5 | -0.5 | -2.1 | 4 |
| d1_rank_all_tstd | -12.0 | +0.8 | -3.0 | +1.0 | +1.1 | -2.4 | 2 |
| d7_self_tce_k5 | -6.7 | +11.1 | -5.7 | +2.2 | -14.7 | -2.8 | 3 |
| d5_band2_pooled | -13.9 | +7.3 | -3.5 | -5.0 | +0.0 | -3.0 | 3 |
| d7_self_rank_all | -11.5 | +6.2 | -6.3 | +0.0 | -5.3 | -3.4 | 3 |
| d6_cross_bal | -6.7 | +2.8 | -10.7 | +2.3 | -4.7 | -3.4 | 3 |
| d2_eproc_task | -3.8 | -10.8 | -0.3 | -1.3 | -1.1 | -3.5 | 5 |
| d1_rank2_tstd | -8.2 | -4.6 | -3.8 | -1.4 | +0.0 | -3.6 | 4 |
| d5_band2_nn | -19.2 | +7.3 | -3.3 | -7.0 | -1.1 | -4.7 | 4 |
| d3_remfail2 | -10.1 | +3.4 | -22.3 | -3.7 | -5.8 | -7.7 | 4 |
| d3_negcumhaz2 | -13.5 | +2.2 | -22.6 | -8.7 | -25.3 | -13.6 | 4 |
| d3_cumhaz_all | -24.5 | -16.2 | -19.4 | -26.3 | -29.5 | -23.2 | 5 |
| d3_cumhaz2 | -32.2 | -19.4 | -21.9 | -26.1 | -27.4 | -25.4 | 5 |

## Where variants lose: Δ dev RUN q .25 vs actprobe (seen), per setting

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean | settings below |
|---|---|---|---|---|---|---|---|
| d13_stack_gbt | -0.1† | +4.7† | +4.0† | -2.9† | -7.4† | -0.3† | 3 |
| d13_stack_lin | -0.1† | -3.1† | -1.7† | +0.0† | -0.5† | -1.1† | 4 |
| d1_gbt_all_tstd | +0.4† | +2.8† | +4.0† | -2.7† | -11.1† | -1.3† | 2 |
| d6_cross_rank | +5.7† | -4.2† | -2.9† | -2.5† | -6.3† | -2.0† | 4 |
| d1_gru2_tstd | +2.3† | -0.7† | -4.0† | -3.9† | -6.8† | -2.6† | 4 |
| d2_cusum_task | +1.8† | -10.9† | -1.1† | -1.8† | -1.6† | -2.7† | 4 |
| d1_bal_all_tstd | -1.0† | -6.1† | -2.5† | -3.3† | -1.6† | -2.9† | 5 |
| d1_gbt2_tstd | +0.9† | +5.3† | -0.1† | -8.3† | -13.2† | -3.1† | 3 |
| d2_ph_task | -1.5† | -14.2† | -0.4† | -0.6† | +0.5† | -3.2† | 4 |
| d5_bandall_rms | -3.9† | -2.8† | -3.3† | -8.5† | -0.5† | -3.8† | 5 |
| d2_ewma_task | -2.0† | -14.2† | -0.8† | -4.9† | +2.1† | -3.9† | 4 |
| d2_cusum_tce_acm | -10.7† | -7.7† | -0.3† | -3.5† | +1.1† | -4.2† | 4 |
| d2_cusum_pooled | +5.2† | -14.4† | -1.4† | -7.0† | -3.7† | -4.3† | 4 |
| d1_bal2_tstd | +2.3† | -12.8† | -2.8† | -5.0† | -4.7† | -4.6† | 4 |
| d1_res2_tstd | -3.0† | -11.5† | -3.3† | -5.0† | -4.2† | -5.4† | 5 |
| d7_self_tce | +1.4† | -10.6† | -6.0† | -0.9† | -12.6† | -5.8† | 4 |
| d1_lr2_raw | -2.5† | -13.3† | -3.4† | -8.1† | -2.1† | -5.9† | 5 |
| d1_lr2_tstd | -10.2† | -7.1† | -3.2† | -7.5† | -4.2† | -6.4† | 5 |
| d1_rank_all_tstd | -4.9† | -19.5† | -3.6† | -2.9† | -2.6† | -6.7† | 5 |
| d7_self_tce_k5 | +0.4† | -9.3† | -6.4† | -1.8† | -18.4† | -7.1† | 4 |
| d5_band2_pooled | -6.8† | -13.1† | -4.1† | -8.9† | -3.7† | -7.3† | 5 |
| d7_self_rank_all | -4.4† | -14.2† | -7.0† | -3.9† | -8.9† | -7.7† | 5 |
| d6_cross_bal | +0.4† | -17.5† | -11.3† | -1.7† | -8.4† | -7.7† | 4 |
| d2_eproc_task | +3.3† | -31.1† | -0.9† | -5.3† | -4.7† | -7.8† | 4 |
| d1_rank2_tstd | -1.0† | -24.9† | -4.4† | -5.4† | -3.7† | -7.9† | 5 |
| d5_band2_nn | -12.1† | -13.1† | -3.9† | -11.0† | -4.7† | -9.0† | 5 |
| d3_remfail2 | -3.0† | -17.0† | -23.0† | -7.7† | -9.5† | -12.0† | 5 |
| d3_negcumhaz2 | -6.3† | -18.2† | -23.2† | -12.6† | -28.9† | -17.9† | 5 |
| d3_cumhaz_all | -17.4† | -36.5† | -20.0† | -30.2† | -33.2† | -27.5† | 5 |
| d3_cumhaz2 | -25.1† | -39.8† | -22.6† | -30.0† | -31.1† | -29.7† | 5 |

## Where variants lose: Δ dev RUN q .25 vs ref_stac (unseen), per setting

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean | settings below |
|---|---|---|---|---|---|---|---|
| d1_gru2_tstd | -1.7 | +14.8 | -0.9 | -0.3 | -0.5 | +2.3 | 4 |
| d13_stack_lin | +1.2 | +9.7 | -0.2 | -0.1 | -0.7 | +2.0 | 3 |
| d6_cross_rank | +1.6 | +10.7 | -2.8 | -8.0 | -0.9 | +0.1 | 3 |
| d2_ph_task | -1.3 | +3.1 | -0.2 | -3.8 | -0.3 | -0.5 | 4 |
| d1_bal_all_tstd | -3.3 | +8.3 | -1.0 | -3.7 | -3.0 | -0.5 | 4 |
| d13_stack_gbt | -10.6 | +15.1 | +2.2 | -6.4 | -3.3 | -0.6 | 3 |
| d1_gbt2_tstd | -6.3 | +15.1 | -0.6 | -5.9 | -5.6 | -0.7 | 4 |
| d1_bal2_tstd | -6.0 | +7.3 | -0.7 | -4.7 | -0.6 | -0.9 | 4 |
| d1_rank2_tstd | -1.3 | +4.0 | -3.4 | -3.4 | -2.0 | -1.2 | 4 |
| d2_cusum_task | -0.5 | +1.6 | -1.7 | -4.8 | -1.1 | -1.3 | 4 |
| d2_cusum_pooled | -0.5 | +1.6 | -1.7 | -4.8 | -1.1 | -1.3 | 4 |
| d2_ewma_task | -0.5 | +1.4 | -1.3 | -4.4 | -2.7 | -1.5 | 4 |
| d1_lr2_raw | -10.7 | +4.6 | -2.2 | -1.8 | +0.5 | -1.9 | 3 |
| d1_lr2_tstd | -8.3 | +8.1 | -1.8 | -6.3 | -1.9 | -2.0 | 4 |
| d1_rank_all_tstd | -4.1 | +4.4 | -0.8 | -7.7 | -3.1 | -2.3 | 4 |
| d1_res2_tstd | -8.8 | +8.0 | -1.2 | -5.5 | -4.0 | -2.3 | 4 |
| d2_cusum_tce_acm | -8.6 | +8.2 | -1.8 | -10.8 | -3.2 | -3.2 | 4 |
| d2_eproc_task | -3.3 | -3.7 | +0.2 | -6.6 | -7.1 | -4.1 | 4 |
| d6_cross_bal | -6.5 | -4.0 | -7.2 | -2.4 | -0.4 | -4.1 | 5 |
| d1_gbt_all_tstd | -19.4 | +14.1 | +1.8 | -12.3 | -6.4 | -4.4 | 3 |
| d7_self_tce | -5.4 | -1.1 | -6.2 | -6.2 | -9.4 | -5.7 | 5 |
| d7_self_tce_k5 | -7.0 | +0.6 | -6.8 | -2.7 | -15.4 | -6.3 | 4 |
| d7_self_rank_all | -7.2 | -1.9 | -4.9 | -8.2 | -10.8 | -6.6 | 5 |
| d5_band2_pooled | -7.6 | +8.0 | -6.5 | -20.1 | -9.2 | -7.1 | 4 |
| d5_bandall_rms | -14.0 | +11.8 | -8.3 | -16.2 | -15.4 | -8.4 | 4 |
| d5_band2_nn | -15.4 | +7.2 | -7.1 | -20.9 | -10.5 | -9.4 | 4 |
| d3_remfail2 | -14.4 | -4.4 | -20.9 | -20.8 | -6.0 | -13.3 | 5 |
| d3_negcumhaz2 | -15.0 | -4.3 | -21.7 | -21.7 | -24.1 | -17.4 | 5 |
| d3_cumhaz_all | -26.1 | -10.6 | -21.2 | -30.6 | -38.8 | -25.5 | 5 |
| d3_cumhaz2 | -31.0 | -14.4 | -19.8 | -35.5 | -38.1 | -27.7 | 5 |

## Decision value (seen, 10 % budget): Δ failing time saved vs gate + timer + ActProbe† and vs gate + timer

| variant | pi0 vs AP / vs GT (lost) | OpenVLA vs AP / vs GT (lost) | GR00T vs AP / vs GT (lost) | pi0.5-S vs AP / vs GT (lost) | pi0.5-L vs AP / vs GT (lost) |
|---|---|---|---|---|---|
| d1_gbt_all_tstd | +0.6† / +0.0 (9.5) | +4.4† / +18.5 (7.2) | -1.4† / +7.4 (9.1) | -2.9† / -4.2 (10.6) | +0.0† / +0.0 (17.1) |
| d13_stack_gbt | +0.6† / +0.0 (9.5) | +1.5† / +15.6 (7.7) | -1.9† / +6.9 (9.1) | -1.7† / -3.0 (8.9) | +0.0† / +0.0 (17.1) |
| d1_lr2_tstd | +0.6† / +0.0 (9.5) | +1.1† / +15.2 (8.3) | -5.1† / +3.6 (10.0) | +0.9† / -0.4 (9.9) | +0.0† / +0.0 (17.1) |
| d1_gbt2_tstd | +0.6† / +0.0 (9.5) | -1.3† / +12.8 (8.8) | -5.8† / +3.0 (10.6) | +0.9† / -0.4 (9.2) | +0.0† / +0.0 (17.1) |
| d1_res2_tstd | -0.4† / -1.0 (10.0) | -1.0† / +13.1 (8.3) | -6.5† / +2.3 (10.4) | +0.9† / -0.4 (9.2) | +0.0† / +0.0 (17.1) |
| d1_lr2_raw | -1.9† / -2.5 (9.1) | -1.0† / +13.1 (7.2) | -5.4† / +3.4 (9.7) | -1.4† / -2.7 (9.7) | +0.0† / +0.0 (17.1) |
| d1_bal_all_tstd | -1.9† / -2.5 (9.1) | -1.7† / +12.4 (9.4) | -2.8† / +6.0 (9.5) | -3.4† / -4.7 (9.7) | +0.0† / +0.0 (17.1) |
| d13_stack_lin | +0.6† / +0.0 (9.5) | -2.7† / +11.4 (11.6) | -4.0† / +4.8 (9.3) | -3.8† / -5.1 (10.2) | +0.0† / +0.0 (17.1) |
| d1_bal2_tstd | -2.1† / -2.7 (9.1) | -1.6† / +12.5 (8.3) | -7.0† / +1.7 (10.4) | +0.8† / -0.5 (9.1) | +0.0† / +0.0 (17.1) |
| d1_rank_all_tstd | +0.6† / +0.0 (9.5) | -5.3† / +8.8 (10.5) | -6.3† / +2.4 (10.2) | -1.8† / -3.1 (9.4) | +0.0† / +0.0 (17.1) |
| d1_gru2_tstd | -1.5† / -2.1 (9.1) | -4.1† / +10.0 (7.2) | -8.8† / +0.0 (9.5) | +1.3† / +0.0 (9.1) | +0.0† / +0.0 (17.1) |
| d5_band2_pooled | +0.6† / +0.0 (9.5) | -9.1† / +4.9 (8.3) | -7.6† / +1.2 (10.5) | +1.3† / +0.0 (9.1) | +0.0† / +0.0 (17.1) |
| d1_rank2_tstd | -0.9† / -1.5 (9.5) | -6.6† / +7.5 (10.5) | -8.8† / +0.0 (9.5) | +0.8† / -0.5 (9.2) | +0.0† / +0.0 (17.1) |
| d2_ewma_task | +0.6† / +0.0 (9.5) | -10.2† / +3.9 (8.8) | -6.8† / +2.0 (10.4) | +0.9† / -0.4 (9.6) | +0.0† / +0.0 (17.1) |
| d5_band2_nn | +0.6† / +0.0 (9.5) | -8.9† / +5.1 (8.3) | -8.8† / +0.0 (9.5) | +1.3† / +0.0 (9.1) | +0.0† / +0.0 (17.1) |
| d2_cusum_tce_acm | -2.2† / -2.8 (9.1) | -7.3† / +6.7 (10.5) | -4.9† / +3.9 (10.6) | -1.8† / -3.1 (9.6) | +0.0† / +0.0 (17.1) |
| d2_eproc_task | -1.9† / -2.5 (10.0) | -13.1† / +1.0 (8.3) | -4.4† / +4.4 (9.6) | +1.3† / +0.0 (9.1) | +0.0† / +0.0 (17.1) |
| d5_bandall_rms | -2.4† / -2.9 (10.0) | -8.6† / +5.5 (11.6) | -8.8† / +0.0 (9.5) | +1.3† / +0.0 (9.1) | +0.0† / +0.0 (17.1) |
| d7_self_rank_all | +0.6† / +0.0 (9.5) | -11.6† / +2.5 (8.8) | -8.8† / +0.0 (9.5) | +1.3† / +0.0 (9.1) | +0.0† / +0.0 (17.1) |
| d6_cross_rank | +0.6† / +0.0 (9.5) | -11.9† / +2.2 (7.2) | -8.8† / +0.0 (9.7) | +1.3† / +0.0 (9.1) | +0.0† / +0.0 (17.1) |
| d2_cusum_task | -1.9† / -2.4 (9.1) | -12.3† / +1.7 (11.6) | -6.0† / +2.8 (10.3) | +0.8† / -0.5 (9.7) | +0.0† / +0.0 (17.1) |
| d3_cumhaz_all | +0.6† / +0.0 (9.5) | -13.3† / +0.8 (9.4) | -8.8† / +0.0 (9.5) | +1.3† / +0.0 (9.1) | +0.0† / +0.0 (17.1) |
| d3_remfail2 | +0.6† / +0.0 (9.5) | -13.4† / +0.7 (11.6) | -8.8† / +0.0 (9.5) | +1.3† / +0.0 (9.1) | +0.0† / +0.0 (17.1) |
| d3_cumhaz2 | +0.6† / +0.0 (9.5) | -13.6† / +0.4 (8.8) | -8.8† / +0.0 (9.5) | +1.3† / +0.0 (9.1) | +0.0† / +0.0 (17.1) |
| d2_ph_task | -1.8† / -2.4 (8.6) | -11.3† / +2.8 (11.1) | -5.8† / +3.0 (9.8) | -1.7† / -3.0 (9.9) | +0.0† / +0.0 (17.1) |
| d7_self_tce_k5 | +0.6† / +0.0 (9.5) | -13.9† / +0.2 (8.8) | -8.8† / +0.0 (9.5) | +1.3† / +0.0 (9.1) | +0.0† / +0.0 (17.1) |
| d3_negcumhaz2 | +0.6† / +0.0 (9.5) | -14.1† / +0.0 (8.8) | -8.8† / +0.0 (9.5) | +1.3† / +0.0 (9.1) | +0.0† / +0.0 (17.1) |
| d7_self_tce | +0.6† / +0.0 (9.5) | -15.0† / -0.9 (8.3) | -8.8† / +0.0 (9.5) | +1.3† / +0.0 (9.1) | +0.0† / +0.0 (17.1) |
| d6_cross_bal | -1.6† / -2.2 (9.5) | -13.1† / +0.9 (7.2) | -8.5† / +0.2 (10.1) | +1.3† / +0.0 (9.1) | +0.0† / +0.0 (17.1) |
| d2_cusum_pooled | -1.3† / -1.9 (10.0) | -11.4† / +2.7 (8.3) | -7.8† / +1.0 (9.8) | -3.6† / -4.9 (8.4) | +0.0† / +0.0 (17.1) |

## Provisional reference numbers

- `actprobe` (saved_ref): PROVISIONAL in 5 of 5 seen cells — pi0/seen: PROVISIONAL, pi0/unseen: missing, OpenVLA/seen: PROVISIONAL, OpenVLA/unseen: missing, GR00T/seen: PROVISIONAL, GR00T/unseen: missing, pi0.5-S/seen: PROVISIONAL, pi0.5-S/unseen: missing, pi0.5-L/seen: PROVISIONAL, pi0.5-L/unseen: missing
- `action_only` (saved_ref): PROVISIONAL in 5 of 5 seen cells — pi0/seen: PROVISIONAL, pi0/unseen: missing, OpenVLA/seen: PROVISIONAL, OpenVLA/unseen: missing, GR00T/seen: PROVISIONAL, GR00T/unseen: missing, pi0.5-S/seen: PROVISIONAL, pi0.5-S/unseen: missing, pi0.5-L/seen: PROVISIONAL, pi0.5-L/unseen: missing
- `instr_only` (saved_ref): PROVISIONAL in 5 of 5 seen cells — pi0/seen: PROVISIONAL, pi0/unseen: missing, OpenVLA/seen: PROVISIONAL, OpenVLA/unseen: missing, GR00T/seen: PROVISIONAL, GR00T/unseen: missing, pi0.5-S/seen: PROVISIONAL, pi0.5-S/unseen: missing, pi0.5-L/seen: PROVISIONAL, pi0.5-L/unseen: missing
- `r3_ev_bal10` (saved_ref): PROVISIONAL in 5 of 5 seen cells — pi0/seen: PROVISIONAL, pi0/unseen: missing, OpenVLA/seen: PROVISIONAL, OpenVLA/unseen: missing, GR00T/seen: PROVISIONAL, GR00T/unseen: missing, pi0.5-S/seen: PROVISIONAL, pi0.5-S/unseen: missing, pi0.5-L/seen: PROVISIONAL, pi0.5-L/unseen: missing
- `r3_comp_res10` (saved_ref): PROVISIONAL in 5 of 5 seen cells — pi0/seen: PROVISIONAL, pi0/unseen: missing, OpenVLA/seen: PROVISIONAL, OpenVLA/unseen: missing, GR00T/seen: PROVISIONAL, GR00T/unseen: missing, pi0.5-S/seen: PROVISIONAL, pi0.5-S/unseen: missing, pi0.5-L/seen: PROVISIONAL, pi0.5-L/unseen: missing
- `ref_stac` (harness_ref): n/a (computed on CPU from the released data) — pi0/seen: valid, pi0/unseen: valid, OpenVLA/seen: valid, OpenVLA/unseen: valid, GR00T/seen: valid, GR00T/unseen: valid, pi0.5-S/seen: valid, pi0.5-S/unseen: valid, pi0.5-L/seen: valid, pi0.5-L/unseen: valid
- `ref_stac_tasknorm` (harness_ref): n/a (computed on CPU from the released data) — pi0/seen: valid, pi0/unseen: valid, OpenVLA/seen: valid, OpenVLA/unseen: valid, GR00T/seen: valid, GR00T/unseen: valid, pi0.5-S/seen: valid, pi0.5-S/unseen: valid, pi0.5-L/seen: valid, pi0.5-L/unseen: valid
- `ref_lookup` (harness_ref): n/a (computed on CPU from the released data) — pi0/seen: valid, pi0/unseen: valid, OpenVLA/seen: valid, OpenVLA/unseen: valid, GR00T/seen: valid, GR00T/unseen: valid, pi0.5-S/seen: valid, pi0.5-S/unseen: valid, pi0.5-L/seen: valid, pi0.5-L/unseen: valid
- `ref_knnprior` (harness_ref): n/a (computed on CPU from the released data) — pi0/seen: valid, pi0/unseen: valid, OpenVLA/seen: valid, OpenVLA/unseen: valid, GR00T/seen: valid, GR00T/unseen: valid, pi0.5-S/seen: valid, pi0.5-S/unseen: valid, pi0.5-L/seen: valid, pi0.5-L/unseen: valid
- `gate_timer` (harness_ref): n/a (computed on CPU from the released data) — pi0/seen: valid, pi0/unseen: valid, OpenVLA/seen: valid, OpenVLA/unseen: valid, GR00T/seen: valid, GR00T/unseen: valid, pi0.5-S/seen: valid, pi0.5-S/unseen: valid, pi0.5-L/seen: valid, pi0.5-L/unseen: valid

Recompute the saved-score reference rows when the J2 re-run is complete (results/method/README.md).

