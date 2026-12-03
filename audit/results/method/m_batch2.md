# Screening batch 2 (exp-M0) — development protocol v2 (DR-M3)

Batch commit (`git_checkpoint.sh` before the batch): **9dbb5f9 (main list), ca88902 (sub-batch 2b)**. Registered prediction: **Q36** (`predictions.tsv`, commit 8c984dd, lead's). Decision rule: **DR-M3**. No test-fold read at all in this batch (lock below). Variants: 20 (+ 7 reference / time-term rows). Values x100 / %.

## Summary (written after reading the results; development data under protocol v2 only)

- **Screened:** 22 variants (12 batch-1 variants re-screened unchanged, 10 new: sel_nested, gbt_offset_stac,
  gbt_offset_stac_b, stack_shrunk, hier_pool, d6_cross_gbt2, d6_cross_gbt2_ft, tmpl_grip and the two shrinkage
  rows) + 4 reference rows + 3 time-term rows. Commits: batch 2 **9dbb5f9** (main list), sub-batch 2b **ca88902**
  (stack_shrunk re-run after its error, gbt_offset_stac_b). A first start of batch 2 (commit cbbd6e7) was stopped
  after five rows because of a metric flaw (below); its rows are archived in `screen_v2_aborted.tsv` and not used.
- **DR-M3: no variant qualifies.** Not one variant has a task-level interval of its difference to STAC-Single
  above zero on the seen or on the unseen mean of the development same-task AUROC (q .25). STAC-Single: seen 68.5,
  unseen 69.2. Closest: stack_shrunk −0.2 [−2.5, +1.4] seen and −0.4 [−1.1, +0.3] unseen (it shrinks to STAC by
  construction: lambda = 10,000, i.e. STAC-only, in 44 of 87 units); d2_ph_task −0.8 [−4.3, +1.1] seen. Every other
  learned variant is below STAC-Single, most with intervals excluding zero on the unseen mean.
- **Shrinkage towards the training-free score (Q36 a–b) did not produce a gain:** sel_nested kept STAC-Single in
  62 of 87 units, and the units where it switched to a learned member cost it: −2.2 [−4.1, −0.9] seen,
  −2.2 [−3.6, −0.8] unseen; per setting it is 4.1 below STAC on OpenVLA seen and 6.8 below on π0.5 multi-stage seen.
  gbt_offset_stac (as registered) exceeded the budget (3,881 CPU-s; OpenVLA and GR00T workers stopped); the
  budget-motivated gbt_offset_stac_b (15,000 rows, ≤ 120 trees) ran in 2,879 s: −1.8 [−5.6, +1.3] seen,
  −3.6 [−6.6, −0.7] unseen; π0 seen 57.4 vs 65.5, π0.5-L 74.8 vs 76.5, OpenVLA 63.0 vs 66.7. Early stopping chose
  0 trees in 39 of 87 units — but even then it is below STAC: the offset is a·Φ⁻¹(ECDF_fit(STAC)) with a > 0
  (checked: 0.58–0.98 on π0), and the empirical CDF of a small fit part has coarse steps and saturates at its maximum,
  so distinct STAC values (above all the high ones of failures) become ties. A design flaw of the offset, not of
  the trees; an interpolated or log transform would keep the STAC order exactly.
- **Cross-setting (D6, Q36 c):** on π0 seen none is above STAC-Single (d6_cross_rank 63.5, hier_pool 62.8,
  d6_cross_gbt2 49.3, d6_cross_gbt2_ft 40.9 vs 65.5).
- **Time term (D4-lite, Q36 d):** with β and the rule parameters chosen on one half, the seen-mean decision value
  rises by +2.8 (STAC-Single 48.7 → 51.5), +3.3 (d1_gbt_all_tstd 49.1 → 52.4) and +3.7 (sel_nested 47.8 → 51.5),
  but not at matched loss: realised loss goes 9.8 → 12.1 (STAC) and 8.9 → 12.3 (sel_nested); only for
  d1_gbt_all_tstd it stays at the budget (8.2 → 9.4). The gain concentrates on π0 (+3.9 to +5.2) and π0.5-L
  (STAC +7.4 at 16.7 % realised loss; sel_nested +10.4 at 21.4 %): with 45–60 development episodes per half, the
  extra parameter overfits the budget. STAC + time term against STAC without: interval [+1.0, +6.4].
- **Templates (D9-lite, Q36 e):** tmpl_grip 60.9 vs d1_gbt_all_tstd 62.0 seen (−1.1). Columns used: gripper opening,
  eef height, vertical velocity, eef speed on π0, GR00T, π0.5-S/-L; eef height only on OpenVLA (the release has no
  gripper / velocity columns there).
- **Batch-1 signs under v2 (Q36 f):** d1_gbt_all_tstd vs STAC-Single, seen: GR00T +4.8 (67.9 vs 63.1), OpenVLA +0.8
  (67.5 vs 66.7), π0 −20.6 (44.9 vs 65.5). The signs are those of batch 1, but OpenVLA's margin is gone: on the
  unlocked OpenVLA tasks STAC-Single is not weak (66.7 here, 53.6 on the v1 development parts).
- **Where learned models do win: GR00T, the only setting with many development pairs (15,034 seen).** Seen,
  interval above zero: stack_shrunk +6.6 [+3.7, +9.3], d13_stack_gbt +6.6 [+3.5, +9.5], tmpl_grip +5.3
  [+1.0, +8.8], gbt_offset_stac_b +4.9 [+2.1, +7.6], d1_gbt_all_tstd +4.8 [+1.0, +8.1], d13_stack_lin +3.2
  [+0.0, +6.2]. Everywhere else they tie or lose; the means are pulled down mostly by π0 seen (148 pairs; e.g.
  d13_stack_gbt −23.3, d1_gbt_all_tstd −20.6) and by every unseen cell. No learned variant has an interval above
  zero on any unseen cell.
- **hier_pool pools completely:** the empirical-Bayes shrinkage factor v / (τ² + v) is ≈ 1.00 for every coefficient
  (the between-setting spread of the coefficients is no larger than their sampling variance at these fit sizes),
  so each setting uses the cross-setting mean coefficients: 63.8 seen, 62.2 unseen.
- **Decision value at 10 %:** no variant is above STAC-Single's rule (gate + timer + STAC alarm, 48.7 seen) with an
  interval excluding zero; d1_gbt_all_tstd +0.4 [−8.1, +7.8], stack_shrunk +0.3 [−1.1, +1.5]. gate + timer alone:
  38.9.

## Why the learned models lose under v2 (and what this does and does not show)

1. **Much less training data per fit.** The lock removes 59–64 % of the episodes; an inner fit part holds about
   two thirds of the unlocked training part of one outer fold — roughly 16–18 % of a setting's episodes (π0: about 80
   episodes, 6 tasks; π0.5-L unseen: 1 task, 30 episodes). In batch 1 a fit part held about 68 %. Low-capacity
   statistics (STAC, Page–Hinkley, CUSUM) are hardly affected; boosted trees and the GRU collapse where the data are
   smallest (π0 seen: d1_gbt_all_tstd 44.9, tmpl_grip 40.9, d6_cross_gbt2_ft 40.9).
2. **The unlocked tasks are not the batch-1 tasks.** Locking unseen groups 3 and 4 removes 4 of 10 LIBERO tasks,
   7 of 22 GR00T, 8 of 24 π0.5-S and 2 of 5 π0.5-L tasks from every development set, seen protocol included. STAC's
   weakness on OpenVLA (batch 1) came from tasks that are now locked.
3. **The unseen protocol is starved.** Inner folds are task-disjoint over the 2–3 unlocked groups of an outer fold:
   π0 / OpenVLA fits have 2–3 tasks, π0.5-L fits 1 task (2 inner folds). Per-task references (CUSUM, Page–Hinkley)
   fall back to pooled references of 1–3 tasks and lose 7 points there; STAC needs no reference.
4. **The test-fold comparison with ActProbe is unaffected** — it uses all training data of a fold. A variant that
   loses to STAC under v2 may still beat it with five times the data; the v2 screen cannot show that, only that
   nothing beats STAC-Single at this data size.

## Flaws found and fixed during the batch (all before any v2 result was used)
- **Pooled out-of-fold scores (first start, stopped).** The lookup table (constant per task) scored 44.2 instead of
  50 on the seen same-task AUROC when the out-of-fold scores of the three inner models of an outer fold were pooled:
  an inner model's task offset depends on the other inner folds' outcomes of the same task and is anti-correlated
  with the held-out episode's outcome. This biases every fitted score against STAC (which fits nothing). Fixed:
  pairs only inside one inner held-out part; evidence centred / scaled per part (label-free) before alarms and the
  decision rule; stacking pairs only inside one cross-fitting fold (stack_shrunk; the re-screened d13 stacks are
  unchanged and keep that bias in their weight fit, as in batch 1). Check after the fix: lookup 50.00 / 50.00.
- Edge cases of the small v2 fit parts (crashes, no change where batch 1 ran): kernel prior with only the own task,
  task-balanced weights without a two-outcome task, GRU epoch choice with undefined inner AUROC, per-task
  standardisation without a fit success, sel_nested members that cannot be fitted on a nested part (scored as
  missing), stack_shrunk with one fit task (episode-level folds, λ = max).


## Protocol v2 facts

### Lock (test episodes of seen folds 3, 4 and unseen folds 3, 4; every setting has >= 5 unseen folds, so the named folds are locked, no fallback)

| setting | episodes | locked | unlocked | seen_3 / seen_4 / unseen_3 / unseen_4 test sizes | unseen folds | tasks with unlocked episodes |
|---|---|---|---|---|---|---|
| pi0_libero | 500 | 320 (64 %) | 180 | 100 / 100 / 100 / 100 | 5 | 6 of 10 |
| openvla_libero | 500 | 320 (64 %) | 180 | 100 / 100 / 100 / 100 | 5 | 6 of 10 |
| groot_robocasa | 4390 | 2591 (59 %) | 1799 | 878 / 878 / 800 / 592 | 6 | 15 of 22 |
| pi05_robocasa | 1197 | 717 (60 %) | 480 | 239 / 239 / 200 / 199 | 6 | 16 of 24 |
| pi05_robocasa_multistage | 250 | 160 (64 %) | 90 | 50 / 50 / 50 / 50 | 5 | 3 of 5 |

### The guard firing (`python -B scripts/m_screen_v2.py --guard-demo`, logs/method/m_v2_guard_demo.log)

```
guard demo (2026-11-20 02:17:44): requesting locked ids ['task_0/loader_row_0', 'task_0/loader_row_1'] of pi0_libero
raised LockedEpisodeError: pi0_libero: 2 locked episode(s) requested, e.g. ['task_0/loader_row_0', 'task_0/loader_row_1']
full-cache access raised RuntimeError: screening v2: the full data cache (data.cache) is disabled; use data_v2
locked ids in the loaded v2 cache: 0
```

### Development data under v2 (outer folds 0-2; inner cross-fitting)

| setting | protocol | inner folds per outer fold | development episode-scores (sum over outer folds) | of which failures | same-task pairs RUN.25 | v1 pairs |
|---|---|---|---|---|---|---|
| pi0_libero | seen | 3, 3, 3 | 360 | 84 | 148 | (seen dev v1: π0 208, OpenVLA 371, GR00T 9545, π0.5-S 483, π0.5-L 190) |
| pi0_libero | unseen | 3, 3, 3 | 360 | 84 | 676 |  |
| openvla_libero | seen | 3, 3, 3 | 360 | 144 | 492 |  |
| openvla_libero | unseen | 3, 3, 3 | 360 | 144 | 2228 |  |
| groot_robocasa | seen | 3, 3, 3 | 3598 | 1328 | 15034 |  |
| groot_robocasa | unseen | 3, 3, 3 | 3958 | 1490 | 73288 |  |
| pi05_robocasa | seen | 3, 3, 3 | 960 | 158 | 737 |  |
| pi05_robocasa | unseen | 3, 3, 3 | 1080 | 165 | 3533 |  |
| pi05_robocasa_multistage | seen | 3, 3, 3 | 180 | 96 | 238 |  |
| pi05_robocasa_multistage | unseen | 2, 2, 2 | 180 | 96 | 1076 |  |

Every development episode of an outer fold appears in several outer folds (the training parts of folds 0-2 overlap), so pairs are not independent across outer folds; the task-level bootstrap resamples tasks.

## Leaderboard (copy of screen_v2.md)


20 variants (28 rows in screen_v2.tsv, latest per name). Development data: out-of-fold scores of inner 3-fold cross-fitting over the UNLOCKED training episodes of outer folds 0-2 (test episodes of seen / unseen folds 3 and 4 locked). Values x100 / %. Δ STAC = variant − STAC-Single with the paired task-level bootstrap interval (2,000 draws, tasks resampled within setting, same draws for all variants). No ActProbe row on development data (DR-M3 (5)).

STAC-Single: seen mean RUN.25 68.5, unseen 69.2; decision value (gate + timer + STAC alarm) seen 48.7, unseen 36.3; gate + timer seen 38.9, unseen 23.3.

**DR-M3 promotion**: lower bound of the interval of Δ STAC on the seen (or unseen) mean RUN.25 above 0 AND within 0.5 of the best variant on that mean; at most one per mean.

| # | variant | D | seen RUN.25 | Δ STAC [task 95 %] | unseen RUN.25 | Δ STAC [task 95 %] | seen dec10 (lost) | Δ STAC dec10 | unseen dec10 (lost) | Δ STAC dec10 | seen RUN.50 | seen paper | seen FA sd | DR-M3 seen / unseen | promoted | CPU s | status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | stack_shrunk | D13 | 68.3 | -0.2 [-2.5, +1.4] | 68.9 | -0.4 [-1.1, +0.3] | 49.1 (9.5) | +0.3 [-1.1, +1.5] | 36.3 (10.9) | +0.0 [-0.5, +0.4] | 69.3 | 82.2 | 15.0 | – / – | – | 391.2 | ok |
| 2 | d2_ph_task | D2 | 67.7 | -0.8 [-4.3, +1.1] | 62.0 | -7.2 [-10.6, -4.8] | 48.9 (10.5) | +0.1 [-2.0, +2.2] | 32.5 (10.6) | -3.8 [-7.4, -1.4] | 69.7 | 81.3 | 10.5 | – / – | – | 1.9 | ok |
| 3 | d2_cusum_task | D2 | 67.2 | -1.3 [-4.1, +0.6] | 62.0 | -7.3 [-10.8, -4.7] | 48.1 (9.5) | -0.6 [-2.9, +1.7] | 31.1 (10.5) | -5.2 [-9.3, -2.7] | 68.2 | 80.9 | 10.0 | – / – | – | 2.0 | ok |
| 4 | gbt_offset_stac_b | D1 | 66.7 | -1.8 [-5.6, +1.3] | 65.6 | -3.6 [-6.6, -0.7] | 45.6 (8.7) | -3.2 [-6.1, -0.7] | 33.7 (11.4) | -2.6 [-4.8, -1.0] | 69.9 | 78.9 | 13.2 | – / – | – | 2878.7 | ok |
| 5 | sel_nested | D13 | 66.3 | -2.2 [-4.1, -0.9] | 67.1 | -2.2 [-3.6, -0.8] | 47.8 (8.9) | -0.9 [-3.5, +1.0] | 34.5 (11.2) | -1.8 [-3.0, -0.7] | 69.5 | 73.4 | 12.6 | – / – | – | 607.5 | ok |
| 6 | d2_ewma_task | D2 | 66.2 | -2.3 [-9.0, +0.1] | 60.6 | -8.7 [-12.7, -4.8] | 46.9 (8.1) | -1.9 [-4.6, +1.3] | 29.8 (11.2) | -6.5 [-12.1, -4.2] | 69.6 | 80.6 | 10.8 | – / – | – | 1.8 | ok |
| 7 | d1_gbt2_tstd | D1 | 65.4 | -3.1 [-7.5, +0.2] | 63.4 | -5.8 [-10.4, -2.4] | 49.0 (8.2) | +0.2 [-7.5, +6.8] | 30.3 (9.2) | -6.0 [-9.8, -3.3] | 65.2 | 81.4 | 13.4 | – / – | – | 169.0 | ok |
| 8 | d13_stack_lin | D13 | 64.6 | -3.8 [-8.0, +0.5] | 62.4 | -6.8 [-11.4, -1.9] | 46.8 (10.0) | -2.0 [-5.5, +1.2] | 33.9 (9.4) | -2.4 [-5.5, -0.2] | 68.7 | 81.6 | 9.7 | – / – | – | 96.9 | ok |
| 9 | d13_stack_gbt | D13 | 64.6 | -3.9 [-9.5, +0.8] | 63.4 | -5.8 [-10.4, -0.7] | 45.8 (9.6) | -3.0 [-7.6, +0.6] | 34.5 (10.8) | -1.8 [-5.4, +0.3] | 67.1 | 82.4 | 11.3 | – / – | – | 331.2 | ok |
| 10 | d1_bal_all_tstd | D1 | 64.2 | -4.3 [-9.0, -0.3] | 61.7 | -7.5 [-12.7, -2.2] | 47.7 (8.9) | -1.0 [-4.2, +1.4] | 31.6 (8.9) | -4.7 [-8.9, -2.1] | 67.6 | 80.5 | 9.6 | – / – | – | 71.2 | ok |
| 11 | hier_pool | D6 | 63.8 | -4.6 [-8.4, -1.6] | 62.2 | -7.0 [-10.3, -4.1] | 46.5 (8.7) | -2.3 [-4.8, +0.4] | 31.9 (10.4) | -4.3 [-7.4, -2.2] | 68.0 | 79.6 | 13.2 | – / – | – | 70.1 | ok |
| 12 | d6_cross_rank | D6 | 63.2 | -5.3 [-8.3, -2.5] | 59.4 | -9.8 [-13.7, -5.8] | 44.0 (9.1) | -4.7 [-7.6, -2.0] | 28.3 (9.9) | -8.0 [-12.6, -4.0] | 70.5 | 77.2 | 14.2 | – / – | – | 365.8 | ok |
| 13 | d6_cross_gbt2 | D6 | 62.6 | -5.9 [-11.9, -2.3] | 62.8 | -6.4 [-10.3, -2.1] | 47.8 (10.1) | -0.9 [-3.2, +2.0] | 30.9 (12.0) | -5.4 [-8.1, -3.4] | 69.7 | 80.0 | 13.5 | – / – | – | 241.0 | ok |
| 14 | d1_gbt_all_tstd | D1 | 62.0 | -6.4 [-13.3, -1.2] | 60.3 | -8.9 [-14.9, -3.0] | 49.1 (8.2) | +0.4 [-8.1, +7.8] | 32.2 (10.8) | -4.1 [-7.0, -1.3] | 66.2 | 80.8 | 12.4 | – / – | – | 228.5 | ok |
| 15 | tmpl_grip | D9 | 60.9 | -7.6 [-13.7, -2.7] | 61.5 | -7.7 [-13.6, -0.8] | 47.9 (9.1) | -0.8 [-7.9, +5.2] | 30.9 (10.7) | -5.4 [-9.0, -2.8] | 67.3 | 80.5 | 12.6 | – / – | – | 204.2 | ok |
| 16 | d7_self_tce | D7 | 60.9 | -7.6 [-12.4, -2.4] | 60.2 | -9.1 [-13.1, -4.1] | 42.8 (8.8) | -5.9 [-10.4, -3.2] | 28.5 (9.0) | -7.8 [-10.7, -5.7] | 63.8 | 78.4 | 12.0 | – / – | – | 2.1 | ok |
| 17 | d6_cross_gbt2_ft | D6 | 60.3 | -8.2 [-14.0, -4.5] | 63.0 | -6.2 [-9.3, -2.6] | 48.3 (10.0) | -0.4 [-5.7, +4.6] | 30.9 (9.5) | -5.4 [-9.2, -3.3] | 69.4 | 78.9 | 12.2 | – / – | – | 435.4 | ok |
| 18 | d5_bandall_rms | D5 | 60.0 | -8.5 [-14.7, -3.0] | 52.7 | -16.5 [-22.5, -10.2] | 42.7 (7.8) | -6.0 [-11.7, -0.6] | 29.8 (9.7) | -6.5 [-15.3, +0.2] | 58.8 | 77.6 | 15.0 | – / – | – | 4.7 | ok |
| 19 | d1_gru2_tstd | D1 | 57.5 | -11.0 [-17.2, -6.0] | 61.1 | -8.2 [-12.7, -3.7] | 44.0 (9.2) | -4.7 [-8.5, -2.6] | 30.3 (9.9) | -6.0 [-9.2, -3.4] | 63.1 | 78.2 | 9.6 | – / – | – | 229.6 | ok |
| 20 | gbt_offset_stac | D1 |  |   |  |   |  () |   |  () |   |  |  |  | – / – | – | 3881.4 | over_budget |

## Reference rows (select nothing)

| variant | seen RUN.25 | unseen RUN.25 | seen dec10 (lost) | unseen dec10 (lost) | seen dec5 (lost) | seen paper | seen FA sd |
|---|---|---|---|---|---|---|---|
| ref_stac | 68.5 | 69.2 | 48.7 (9.8) | 36.3 (11.2) | 30.8 (3.7) | 69.4 | 17.1 |
| ref_stac_tasknorm | 68.5 | 69.2 | 49.5 (10.1) | 36.3 (11.2) | 32.1 (3.6) | 64.5 | 13.3 |
| ref_lookup | 50.0 | 50.0 | 42.5 (8.5) | 23.3 (7.6) | 25.5 (2.9) | 78.0 | 39.5 |
| gate_timer |  |  | 38.9 (6.0) | 23.3 (7.6) | 23.5 (1.8) |  |  |
| tt:ref_stac | 68.5 | 69.2 | 48.7 (9.8) | 36.3 (11.2) | 30.8 (3.7) | 69.4 | 17.1 |
| tt:d1_gbt_all_tstd | 62.0 | 60.3 | 49.1 (8.2) | 32.2 (10.8) | 32.4 (2.6) | 80.8 | 12.4 |
| tt:sel_nested | 66.3 | 67.1 | 47.8 (8.9) | 34.5 (11.2) | 29.1 (3.4) | 73.4 | 12.6 |

## Time term in the score (D4-lite): decision value at 10 % with vs without the term (same OOF scores)

| row | seen without | seen with (lost) | Δ seen | unseen without | unseen with (lost) | Δ unseen | Δ STAC (with term) seen [task 95 %] |
|---|---|---|---|---|---|---|---|
| tt:ref_stac | 48.7 | 51.5 (12.1) | +2.8 | 36.3 | 37.6 (12.2) | +1.3 | [+1.0, +6.4] |
| tt:d1_gbt_all_tstd | 49.1 | 52.4 (9.4) | +3.3 | 32.2 | 35.7 (11.7) | +3.5 | [-4.0, +11.6] |
| tt:sel_nested | 47.8 | 51.5 (12.3) | +3.7 | 34.5 | 36.0 (12.2) | +1.6 | [-0.7, +7.8] |

## seen: same-task RUN q .25 per setting (Δ STAC interval in brackets for RUN.25 / dec10)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| ref_stac | 65.5 | 66.7 | 63.1 | 70.7 | 76.5 | 68.5 |
| ref_stac_tasknorm | 65.5 [+0.0, +0.0] | 66.7 [+0.0, +0.0] | 63.1 [+0.0, +0.0] | 70.7 [+0.0, +0.0] | 76.5 [+0.0, +0.0] | 68.5 |
| ref_lookup | 50.0 [-35.6, -2.4] | 50.0 [-24.0, -8.4] | 50.0 [-19.3, -8.2] | 50.0 [-28.0, -10.7] | 50.0 [-42.7, -6.6] | 50.0 |
| tt:ref_stac | 65.5 [+0.0, +0.0] | 66.7 [+0.0, +0.0] | 63.1 [+0.0, +0.0] | 70.7 [+0.0, +0.0] | 76.5 [+0.0, +0.0] | 68.5 |
| tt:d1_gbt_all_tstd | 44.9 [-37.9, -8.9] | 67.5 [-16.4, +15.7] | 67.9 [+1.0, +8.1] | 62.7 [-16.5, +0.8] | 67.2 [-23.6, +6.1] | 62.0 |
| tt:sel_nested | 66.2 [+0.0, +2.0] | 62.6 [-12.8, +0.6] | 65.0 [-0.4, +4.2] | 68.1 [-5.4, +0.1] | 69.7 [-7.3, -6.0] | 66.3 |
| stack_shrunk | 59.5 [-16.7, -2.9] | 66.3 [-6.2, +4.9] | 69.6 [+3.7, +9.3] | 70.1 [-3.5, +1.9] | 76.0 [-3.6, +2.0] | 68.3 |
| d2_ph_task | 58.8 [-22.2, -3.2] | 67.5 [-9.0, +8.4] | 64.3 [-1.4, +4.4] | 71.2 [-3.4, +4.0] | 76.5 [-1.8, +1.0] | 67.7 |
| d2_cusum_task | 60.1 [-19.4, -2.8] | 66.3 [-8.6, +6.0] | 63.6 [-1.8, +3.4] | 69.1 [-5.6, +2.1] | 76.9 [-1.2, +2.0] | 67.2 |
| gbt_offset_stac_b | 57.4 [-22.2, +0.0] | 63.0 [-15.2, +7.1] | 68.0 [+2.1, +7.6] | 70.2 [-3.5, +2.3] | 74.8 [-10.9, +4.0] | 66.7 |
| sel_nested | 66.2 [+0.0, +2.0] | 62.6 [-12.8, +0.6] | 65.0 [-0.4, +4.2] | 68.1 [-5.4, +0.1] | 69.7 [-7.3, -6.0] | 66.3 |
| d2_ewma_task | 56.8 [-41.7, -0.4] | 64.6 [-9.2, +3.6] | 64.5 [-1.1, +4.2] | 69.1 [-5.8, +2.5] | 76.0 [-5.5, +2.4] | 66.2 |
| d1_gbt2_tstd | 60.5 [-22.2, -1.2] | 70.3 [-9.9, +15.8] | 65.2 [-1.3, +5.4] | 64.4 [-12.3, -0.1] | 66.8 [-18.2, +0.0] | 65.4 |
| d13_stack_lin | 48.6 [-24.1, -2.8] | 66.5 [-13.6, +12.8] | 66.2 [+0.0, +6.2] | 69.6 [-6.2, +4.5] | 72.3 [-17.9, +6.1] | 64.6 |
| d13_stack_gbt | 42.2 [-39.3, -10.5] | 66.7 [-17.1, +14.0] | 69.6 [+3.5, +9.5] | 66.6 [-10.7, +1.4] | 77.7 [-8.3, +12.1] | 64.6 |
| d1_bal_all_tstd | 56.1 [-22.9, -1.0] | 63.0 [-18.3, +11.0] | 65.5 [-1.6, +6.2] | 68.8 [-6.9, +4.1] | 67.6 [-19.0, -2.0] | 64.2 |
| hier_pool | 62.8 [-16.7, +1.2] | 55.8 [-21.3, +0.6] | 59.1 [-12.3, +2.5] | 70.0 [-4.9, +3.9] | 71.4 [-7.1, -1.8] | 63.8 |
| d6_cross_rank | 63.5 [-3.6, +0.0] | 56.7 [-19.6, +0.6] | 58.6 [-9.4, -0.1] | 65.8 [-11.1, +1.4] | 71.4 [-14.5, +1.2] | 63.2 |
| d6_cross_gbt2 | 49.3 [-44.4, -7.1] | 67.9 [-9.8, +12.6] | 59.5 [-6.9, -0.3] | 63.6 [-13.3, +0.2] | 72.7 [-14.5, +0.0] | 62.6 |
| d1_gbt_all_tstd | 44.9 [-37.9, -8.9] | 67.5 [-16.4, +15.7] | 67.9 [+1.0, +8.1] | 62.7 [-16.5, +0.8] | 67.2 [-23.6, +6.1] | 62.0 |
| tmpl_grip | 40.9 [-38.9, -18.5] | 68.7 [-14.5, +17.1] | 68.4 [+1.0, +8.8] | 62.0 [-15.9, -0.2] | 64.7 [-27.3, +5.1] | 60.9 |
| d7_self_tce | 50.0 [-30.0, +0.0] | 61.4 [-14.6, +3.9] | 58.4 [-8.2, -1.0] | 63.9 [-15.3, -0.3] | 71.0 [-17.9, +10.1] | 60.9 |
| d6_cross_gbt2_ft | 40.9 [-50.0, -18.8] | 69.7 [-9.2, +15.8] | 60.6 [-6.0, +0.9] | 61.5 [-15.6, -1.5] | 68.9 [-14.3, +1.0] | 60.3 |
| d5_bandall_rms | 52.0 [-26.0, -5.4] | 66.5 [-19.2, +19.2] | 63.0 [-5.3, +4.7] | 56.6 [-20.4, -7.0] | 61.8 [-29.8, +1.0] | 60.0 |
| d1_gru2_tstd | 46.6 [-40.4, -5.4] | 51.4 [-26.5, -2.0] | 62.1 [-4.0, +1.7] | 67.7 [-7.3, +2.0] | 59.7 [-29.1, -3.0] | 57.5 |

## seen: decision value at 10 % per setting (Δ STAC interval in brackets for RUN.25 / dec10)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| ref_stac | 77.6 | 29.5 | 53.6 | 41.4 | 41.6 | 48.7 |
| ref_stac_tasknorm | 80.6 [+0.0, +16.1] | 26.8 [-10.3, +4.9] | 51.7 [-9.5, +3.8] | 44.3 [-5.8, +11.6] | 44.1 [-4.6, +13.7] | 49.5 |
| ref_lookup | 77.3 [-17.1, +7.4] | 29.2 [-6.7, +6.2] | 52.6 [-4.9, +2.5] | 30.6 [-18.7, -3.1] | 23.1 [-37.5, +2.8] | 42.5 |
| gate_timer | 73.5 [-17.1, +0.0] | 29.2 [-6.7, +6.2] | 51.5 [-9.7, +3.5] | 26.8 [-21.5, -6.5] | 13.4 [-37.5, -20.0] | 38.9 |
| tt:ref_stac | 77.6 [+0.0, +0.0] | 29.5 [+0.0, +0.0] | 53.6 [+0.0, +0.0] | 41.4 [+0.0, +0.0] | 41.6 [+0.0, +0.0] | 48.7 |
| tt:d1_gbt_all_tstd | 75.0 [-10.3, +0.0] | 36.0 [-30.8, +38.0] | 56.4 [-6.9, +11.1] | 42.0 [-6.6, +7.0] | 36.2 [-12.0, +3.0] | 49.1 |
| tt:sel_nested | 75.5 [-8.7, +0.0] | 32.3 [-5.5, +10.3] | 54.8 [+0.2, +2.5] | 40.1 [-4.4, +1.6] | 36.5 [-6.4, -3.6] | 47.8 |
| stack_shrunk | 77.4 [-1.3, +0.0] | 29.7 [-0.1, +0.6] | 54.4 [-2.3, +3.6] | 42.3 [-5.4, +6.0] | 41.6 [-1.3, +0.3] | 49.1 |
| d2_ph_task | 77.6 [-2.7, +5.1] | 31.0 [-7.6, +8.8] | 54.5 [-0.7, +2.7] | 38.3 [-6.3, -0.4] | 42.9 [-2.1, +4.6] | 48.9 |
| d2_cusum_task | 77.6 [-2.9, +5.6] | 31.7 [-7.1, +10.4] | 53.5 [-2.0, +1.5] | 39.9 [-6.0, +2.5] | 37.9 [-8.2, -0.7] | 48.1 |
| gbt_offset_stac_b | 75.4 [-8.8, +0.0] | 28.0 [-9.0, +5.5] | 54.4 [-5.9, +6.1] | 38.4 [-7.9, +1.1] | 31.8 [-14.1, -5.8] | 45.6 |
| sel_nested | 75.5 [-8.7, +0.0] | 32.3 [-5.5, +10.3] | 54.8 [+0.2, +2.5] | 40.1 [-4.4, +1.6] | 36.5 [-6.4, -3.6] | 47.8 |
| d2_ewma_task | 77.2 [-5.9, +7.1] | 31.4 [+1.1, +2.9] | 52.7 [-8.7, +4.8] | 40.0 [-7.5, +4.7] | 33.0 [-18.3, +3.6] | 46.9 |
| d1_gbt2_tstd | 75.1 [-11.0, +0.0] | 38.7 [-23.1, +36.8] | 53.0 [-3.8, +2.2] | 40.0 [-6.1, +3.0] | 37.9 [-14.6, +10.6] | 49.0 |
| d13_stack_lin | 75.0 [-10.4, +0.0] | 28.2 [-9.0, +5.0] | 55.5 [-4.5, +7.5] | 40.0 [-8.7, +6.7] | 35.2 [-14.0, +2.2] | 46.8 |
| d13_stack_gbt | 73.7 [-17.1, +0.0] | 30.3 [-6.8, +7.2] | 54.0 [-2.9, +3.3] | 38.3 [-10.7, +4.3] | 32.6 [-21.3, +2.5] | 45.8 |
| d1_bal_all_tstd | 75.6 [-9.3, +0.0] | 30.1 [+0.1, +1.6] | 56.6 [-1.1, +7.3] | 39.9 [-7.8, +3.7] | 36.3 [-13.8, +5.4] | 47.7 |
| hier_pool | 78.7 [+0.0, +5.3] | 29.2 [-6.7, +6.2] | 54.3 [-5.6, +5.5] | 33.5 [-13.3, -2.6] | 36.7 [-11.2, +2.4] | 46.5 |
| d6_cross_rank | 77.8 [+0.0, +2.2] | 29.2 [-6.7, +6.2] | 52.4 [-5.0, +1.7] | 31.8 [-21.3, +1.1] | 29.0 [-14.7, -11.9] | 44.0 |
| d6_cross_gbt2 | 79.5 [+0.0, +9.3] | 29.8 [-8.0, +7.3] | 54.0 [-5.7, +5.0] | 31.8 [-14.6, -5.3] | 44.2 [-2.6, +5.0] | 47.8 |
| d1_gbt_all_tstd | 75.0 [-10.3, +0.0] | 36.0 [-30.8, +38.0] | 56.4 [-6.9, +11.1] | 42.0 [-6.6, +7.0] | 36.2 [-12.0, +3.0] | 49.1 |
| tmpl_grip | 73.5 [-17.1, +0.0] | 35.1 [-18.8, +26.5] | 57.7 [-5.8, +13.0] | 41.5 [-8.2, +7.1] | 31.5 [-21.9, +1.0] | 47.9 |
| d7_self_tce | 73.5 [-17.1, +0.0] | 29.2 [-6.7, +6.2] | 53.0 [-3.0, +1.4] | 29.1 [-19.3, -5.1] | 29.3 [-20.0, -3.9] | 42.8 |
| d6_cross_gbt2_ft | 78.6 [+0.0, +4.9] | 30.1 [-23.2, +20.0] | 54.3 [-0.9, +2.3] | 32.9 [-14.0, -2.5] | 45.6 [-8.5, +12.0] | 48.3 |
| d5_bandall_rms | 75.5 [-12.8, +1.1] | 28.8 [-3.1, +2.6] | 51.5 [-9.7, +3.5] | 32.1 [-16.9, -1.2] | 25.7 [-37.5, +8.9] | 42.7 |
| d1_gru2_tstd | 73.7 [-16.8, +0.0] | 29.2 [-6.7, +6.2] | 53.9 [-2.1, +2.8] | 37.0 [-9.9, +1.3] | 26.4 [-18.1, -11.4] | 44.0 |

## seen: paper metric per setting (Δ STAC interval in brackets for RUN.25 / dec10)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| ref_stac | 68.9 | 58.7 | 71.6 | 64.0 | 83.6 | 69.4 |
| ref_stac_tasknorm | 62.3 | 57.5 | 58.5 | 69.2 | 75.2 | 64.5 |
| ref_lookup | 94.0 | 71.1 | 80.4 | 70.7 | 73.7 | 78.0 |
| tt:ref_stac | 68.9 | 58.7 | 71.6 | 64.0 | 83.6 | 69.4 |
| tt:d1_gbt_all_tstd | 92.9 | 79.6 | 84.3 | 68.6 | 78.5 | 80.8 |
| tt:sel_nested | 72.5 | 67.7 | 79.8 | 66.5 | 80.4 | 73.4 |
| stack_shrunk | 94.1 | 77.6 | 84.5 | 71.5 | 83.3 | 82.2 |
| d2_ph_task | 94.3 | 74.8 | 83.5 | 70.3 | 83.4 | 81.3 |
| d2_cusum_task | 94.4 | 73.5 | 83.3 | 69.3 | 83.9 | 80.9 |
| gbt_offset_stac_b | 93.1 | 69.7 | 83.8 | 67.2 | 80.8 | 78.9 |
| sel_nested | 72.5 | 67.7 | 79.8 | 66.5 | 80.4 | 73.4 |
| d2_ewma_task | 93.8 | 71.6 | 83.4 | 71.4 | 82.7 | 80.6 |
| d1_gbt2_tstd | 94.4 | 81.5 | 83.3 | 70.1 | 77.5 | 81.4 |
| d13_stack_lin | 93.8 | 76.5 | 83.7 | 72.9 | 81.3 | 81.6 |
| d13_stack_gbt | 93.1 | 79.9 | 84.7 | 70.9 | 83.2 | 82.4 |
| d1_bal_all_tstd | 94.1 | 74.7 | 83.5 | 72.5 | 78.0 | 80.5 |
| hier_pool | 94.4 | 72.7 | 81.5 | 69.7 | 79.9 | 79.6 |
| d6_cross_rank | 94.7 | 67.9 | 80.3 | 65.2 | 77.9 | 77.2 |
| d6_cross_gbt2 | 93.5 | 73.8 | 81.7 | 68.9 | 82.0 | 80.0 |
| d1_gbt_all_tstd | 92.9 | 79.6 | 84.3 | 68.6 | 78.5 | 80.8 |
| tmpl_grip | 93.0 | 79.3 | 84.2 | 67.4 | 78.5 | 80.5 |
| d7_self_tce | 93.8 | 71.4 | 81.6 | 64.3 | 80.6 | 78.4 |
| d6_cross_gbt2_ft | 92.0 | 72.0 | 82.0 | 69.0 | 79.5 | 78.9 |
| d5_bandall_rms | 91.2 | 74.9 | 82.0 | 64.0 | 75.7 | 77.6 |
| d1_gru2_tstd | 93.6 | 71.4 | 81.7 | 67.9 | 76.3 | 78.2 |

## unseen: same-task RUN q .25 per setting (Δ STAC interval in brackets for RUN.25 / dec10)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| ref_stac | 66.9 | 66.6 | 63.5 | 71.1 | 78.1 | 69.2 |
| ref_stac_tasknorm | 66.9 [+0.0, +0.0] | 66.6 [+0.0, +0.0] | 63.5 [+0.0, +0.0] | 71.1 [+0.0, +0.0] | 78.1 [+0.0, +0.0] | 69.2 |
| ref_lookup | 50.0 [-36.9, -0.6] | 50.0 [-23.2, -8.0] | 50.0 [-19.1, -8.5] | 50.0 [-28.7, -11.6] | 50.0 [-42.6, -8.5] | 50.0 |
| tt:ref_stac | 66.9 [+0.0, +0.0] | 66.6 [+0.0, +0.0] | 63.5 [+0.0, +0.0] | 71.1 [+0.0, +0.0] | 78.1 [+0.0, +0.0] | 69.2 |
| tt:d1_gbt_all_tstd | 58.4 [-20.7, +6.9] | 63.8 [-21.8, +17.3] | 61.0 [-8.6, +3.6] | 55.1 [-22.0, -8.8] | 63.1 [-31.1, +1.3] | 60.3 |
| tt:sel_nested | 67.3 [+0.0, +3.4] | 60.0 [-12.2, -1.4] | 62.8 [-2.6, +0.8] | 67.1 [-7.9, -0.7] | 78.1 [+0.0, +0.0] | 67.1 |
| stack_shrunk | 66.6 [-0.5, +0.0] | 64.7 [-5.0, +0.0] | 63.7 [-2.1, +2.8] | 71.0 [-0.4, +0.1] | 78.3 [+0.0, +0.8] | 68.9 |
| d2_ph_task | 53.9 [-28.2, -5.9] | 64.8 [-10.4, +6.0] | 64.1 [-2.3, +3.4] | 66.1 [-9.6, -0.5] | 61.0 [-22.4, -15.4] | 62.0 |
| d2_cusum_task | 54.9 [-27.6, -5.1] | 66.0 [-10.2, +8.6] | 63.2 [-2.7, +1.9] | 65.2 [-10.6, -1.1] | 60.4 [-22.0, -15.8] | 62.0 |
| gbt_offset_stac_b | 64.2 [-4.5, +0.0] | 66.7 [-10.3, +9.5] | 63.8 [-3.6, +4.5] | 64.5 [-11.6, -2.0] | 68.7 [-16.8, -0.2] | 65.6 |
| sel_nested | 67.3 [+0.0, +3.4] | 60.0 [-12.2, -1.4] | 62.8 [-2.6, +0.8] | 67.1 [-7.9, -0.7] | 78.1 [+0.0, +0.0] | 67.1 |
| d2_ewma_task | 52.7 [-21.5, -0.4] | 64.6 [-7.9, +3.1] | 63.5 [-2.3, +2.3] | 65.8 [-10.3, -0.2] | 56.2 [-42.0, -15.0] | 60.6 |
| d1_gbt2_tstd | 61.8 [-23.9, -0.2] | 60.9 [-16.5, +3.9] | 61.2 [-6.5, +1.6] | 64.4 [-12.1, -0.7] | 68.5 [-22.6, -2.3] | 63.4 |
| d13_stack_lin | 55.9 [-17.3, +2.3] | 57.2 [-20.0, +1.9] | 63.6 [-3.0, +3.3] | 71.0 [-4.6, +5.2] | 64.4 [-31.5, +4.9] | 62.4 |
| d13_stack_gbt | 55.9 [-17.3, +2.3] | 65.2 [-18.2, +16.3] | 63.2 [-5.2, +4.8] | 64.5 [-10.7, -1.6] | 68.3 [-22.4, +4.0] | 63.4 |
| d1_bal_all_tstd | 60.4 [-14.5, +4.0] | 57.0 [-21.0, +2.7] | 62.6 [-4.9, +2.9] | 69.4 [-8.1, +5.6] | 59.2 [-37.6, +2.9] | 61.7 |
| hier_pool | 66.0 [-2.1, +1.1] | 56.2 [-19.8, -2.2] | 55.7 [-14.8, -2.3] | 68.5 [-8.8, +4.4] | 64.6 [-22.0, -4.0] | 62.2 |
| d6_cross_rank | 64.8 [-4.4, +8.6] | 52.0 [-25.9, -1.4] | 57.1 [-11.3, -2.2] | 66.0 [-10.7, +1.0] | 57.3 [-33.2, -9.2] | 59.4 |
| d6_cross_gbt2 | 58.8 [-24.3, +11.5] | 61.0 [-11.7, +3.1] | 58.4 [-8.9, -1.5] | 64.2 [-10.3, -3.2] | 71.6 [-14.0, -2.8] | 62.8 |
| d1_gbt_all_tstd | 58.4 [-20.7, +6.9] | 63.8 [-21.8, +17.3] | 61.0 [-8.6, +3.6] | 55.1 [-22.0, -8.8] | 63.1 [-31.1, +1.3] | 60.3 |
| tmpl_grip | 60.1 [-16.9, +19.5] | 65.0 [-19.1, +17.3] | 62.2 [-7.5, +4.7] | 56.5 [-22.1, -5.8] | 63.8 [-31.1, +3.6] | 61.5 |
| d7_self_tce | 51.5 [-24.5, +4.6] | 57.9 [-17.7, -0.3] | 58.2 [-9.2, -1.1] | 63.3 [-16.3, -0.9] | 70.0 [-20.0, +2.5] | 60.2 |
| d6_cross_gbt2_ft | 61.5 [-15.7, +6.9] | 60.8 [-13.6, +3.9] | 59.1 [-8.4, -0.9] | 64.2 [-10.1, -2.7] | 69.7 [-16.4, -2.6] | 63.0 |
| d5_bandall_rms | 44.4 [-39.0, -0.6] | 61.8 [-26.6, +15.9] | 52.1 [-16.7, -5.6] | 50.7 [-27.6, -11.6] | 54.7 [-36.8, -15.8] | 52.7 |
| d1_gru2_tstd | 59.8 [-8.3, -2.9] | 56.2 [-23.4, +3.6] | 59.8 [-7.1, -0.4] | 61.3 [-17.4, -3.4] | 68.3 [-26.8, +6.5] | 61.1 |

## unseen: decision value at 10 % per setting (Δ STAC interval in brackets for RUN.25 / dec10)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| ref_stac | 38.5 | 23.5 | 38.7 | 40.1 | 40.7 | 36.3 |
| ref_stac_tasknorm | 38.5 [+0.0, +0.0] | 23.5 [+0.0, +0.0] | 38.7 [+0.0, +0.0] | 40.1 [+0.0, +0.0] | 40.7 [+0.0, +0.0] | 36.3 |
| ref_lookup | 35.3 [-10.9, -0.8] | 14.3 [-13.4, -5.2] | 36.8 [-3.4, -0.1] | 11.2 [-38.8, -16.4] | 19.0 [-43.9, -11.8] | 23.3 |
| gate_timer | 35.3 [-10.9, -0.8] | 14.3 [-13.4, -5.2] | 36.8 [-3.4, -0.1] | 11.2 [-38.8, -16.4] | 19.0 [-43.9, -11.8] | 23.3 |
| tt:ref_stac | 38.5 [+0.0, +0.0] | 23.5 [+0.0, +0.0] | 38.7 [+0.0, +0.0] | 40.1 [+0.0, +0.0] | 40.7 [+0.0, +0.0] | 36.3 |
| tt:d1_gbt_all_tstd | 37.8 [-10.2, +7.5] | 23.4 [-6.1, +9.3] | 41.0 [+1.2, +3.1] | 35.4 [-10.6, +2.3] | 23.4 [-27.9, -15.1] | 32.2 |
| tt:sel_nested | 37.9 [-0.6, +0.0] | 19.6 [-5.4, -2.2] | 38.7 [+0.0, +0.0] | 35.3 [-10.2, +0.5] | 40.7 [+0.0, +0.0] | 34.5 |
| stack_shrunk | 38.3 [-0.3, +0.0] | 23.7 [-0.3, +0.6] | 38.9 [-2.2, +2.1] | 39.9 [-0.3, +0.0] | 40.8 [+0.0, +0.1] | 36.3 |
| d2_ph_task | 36.6 [-9.2, +2.1] | 26.0 [-5.9, +7.8] | 38.9 [-1.8, +2.5] | 26.1 [-23.0, -4.3] | 34.6 [-19.4, -3.1] | 32.5 |
| d2_cusum_task | 35.5 [-10.7, -0.6] | 24.7 [-5.9, +5.5] | 38.7 [-1.8, +1.6] | 21.6 [-28.4, -6.5] | 34.9 [-21.7, -2.5] | 31.1 |
| gbt_offset_stac_b | 38.4 [-0.5, +0.0] | 25.3 [-3.1, +7.0] | 40.2 [+0.2, +2.6] | 24.8 [-21.0, -9.7] | 40.0 [-11.2, +3.0] | 33.7 |
| sel_nested | 37.9 [-0.6, +0.0] | 19.6 [-5.4, -2.2] | 38.7 [+0.0, +0.0] | 35.3 [-10.2, +0.5] | 40.7 [+0.0, +0.0] | 34.5 |
| d2_ewma_task | 36.7 [-6.4, -0.6] | 18.4 [-13.2, +3.3] | 38.4 [-2.1, +1.5] | 31.5 [-12.7, -4.5] | 23.8 [-45.0, -10.6] | 29.8 |
| d1_gbt2_tstd | 35.3 [-10.6, -0.8] | 20.0 [-13.4, +5.7] | 40.2 [+0.6, +2.4] | 35.7 [-9.5, +3.3] | 20.5 [-30.5, -11.8] | 30.3 |
| d13_stack_lin | 37.3 [-4.2, +1.3] | 28.6 [-0.4, +11.9] | 40.9 [+1.4, +3.1] | 35.9 [-10.2, +1.6] | 26.8 [-30.8, -7.1] | 33.9 |
| d13_stack_gbt | 37.7 [-5.7, +9.2] | 19.3 [-8.6, -0.4] | 40.9 [+1.5, +3.0] | 35.9 [-7.9, -0.9] | 38.7 [-20.5, +2.7] | 34.5 |
| d1_bal_all_tstd | 37.7 [-15.4, +6.6] | 23.8 [-5.3, +7.8] | 41.0 [+1.2, +3.5] | 32.1 [-14.9, -0.9] | 23.5 [-35.2, -12.2] | 31.6 |
| hier_pool | 38.4 [-0.8, +5.8] | 22.2 [-5.2, +2.3] | 41.4 [+0.7, +4.4] | 32.4 [-13.1, -3.3] | 25.4 [-32.5, -7.9] | 31.9 |
| d6_cross_rank | 36.6 [-2.6, +3.8] | 17.0 [-13.4, -1.0] | 37.8 [-2.1, +0.4] | 29.6 [-17.3, -3.5] | 20.8 [-42.4, -2.4] | 28.3 |
| d6_cross_gbt2 | 35.6 [-10.4, -0.6] | 24.1 [-3.5, +5.8] | 39.5 [-1.5, +3.0] | 30.3 [-15.8, -2.8] | 25.2 [-20.5, -10.2] | 30.9 |
| d1_gbt_all_tstd | 37.8 [-10.2, +7.5] | 23.4 [-6.1, +9.3] | 41.0 [+1.2, +3.1] | 35.4 [-10.6, +2.3] | 23.4 [-27.9, -15.1] | 32.2 |
| tmpl_grip | 37.6 [-10.2, +7.2] | 18.3 [-8.2, -3.0] | 41.6 [+1.5, +4.1] | 29.7 [-18.1, -2.2] | 27.4 [-29.2, -3.7] | 30.9 |
| d7_self_tce | 35.3 [-10.9, -0.8] | 15.5 [-11.8, -4.5] | 37.6 [-2.5, +0.8] | 23.6 [-25.0, -7.8] | 30.3 [-13.5, -7.0] | 28.5 |
| d6_cross_gbt2_ft | 35.3 [-10.9, -0.8] | 22.7 [-5.0, +4.1] | 39.8 [-0.7, +2.9] | 30.7 [-15.1, -2.6] | 26.0 [-32.1, -9.9] | 30.9 |
| d5_bandall_rms | 34.7 [-11.7, -1.5] | 24.7 [-3.8, +8.5] | 36.8 [-3.4, -0.1] | 15.0 [-35.7, -14.8] | 37.9 [-45.6, +33.0] | 29.8 |
| d1_gru2_tstd | 35.3 [-10.9, -0.8] | 27.7 [-2.3, +13.2] | 38.7 [-1.0, +1.6] | 26.3 [-23.8, -5.4] | 23.6 [-25.7, -14.1] | 30.3 |

## unseen: paper metric per setting (Δ STAC interval in brackets for RUN.25 / dec10)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| ref_stac | 74.0 | 67.9 | 69.7 | 67.2 | 78.1 | 71.4 |
| ref_stac_tasknorm | 74.0 | 67.9 | 69.7 | 67.2 | 78.1 | 71.4 |
| ref_lookup | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |
| tt:ref_stac | 74.0 | 67.9 | 69.7 | 67.2 | 78.1 | 71.4 |
| tt:d1_gbt_all_tstd | 72.6 | 55.3 | 69.9 | 57.9 | 63.1 | 63.8 |
| tt:sel_nested | 74.2 | 63.0 | 68.7 | 64.3 | 78.1 | 69.6 |
| stack_shrunk | 77.5 | 66.5 | 73.8 | 64.0 | 78.3 | 72.0 |
| d2_ph_task | 69.9 | 64.3 | 74.1 | 62.6 | 61.0 | 66.4 |
| d2_cusum_task | 70.4 | 66.9 | 73.5 | 62.7 | 60.4 | 66.8 |
| gbt_offset_stac_b | 74.3 | 63.2 | 72.1 | 60.5 | 68.7 | 67.8 |
| sel_nested | 74.2 | 63.0 | 68.7 | 64.3 | 78.1 | 69.6 |
| d2_ewma_task | 69.8 | 47.9 | 73.2 | 64.1 | 56.2 | 62.2 |
| d1_gbt2_tstd | 70.6 | 57.7 | 71.5 | 63.4 | 68.5 | 66.3 |
| d13_stack_lin | 63.4 | 61.8 | 72.2 | 65.8 | 64.4 | 65.5 |
| d13_stack_gbt | 63.4 | 58.4 | 71.9 | 61.4 | 68.3 | 64.7 |
| d1_bal_all_tstd | 76.9 | 61.4 | 71.5 | 67.4 | 59.2 | 67.3 |
| hier_pool | 78.1 | 56.1 | 64.6 | 61.8 | 64.6 | 65.0 |
| d6_cross_rank | 72.6 | 52.2 | 65.6 | 61.0 | 59.4 | 62.2 |
| d6_cross_gbt2 | 70.0 | 59.0 | 71.8 | 61.8 | 71.6 | 66.8 |
| d1_gbt_all_tstd | 72.6 | 55.3 | 69.9 | 57.9 | 63.1 | 63.8 |
| tmpl_grip | 74.1 | 57.0 | 68.2 | 58.6 | 63.8 | 64.3 |
| d7_self_tce | 57.5 | 59.9 | 68.4 | 50.3 | 70.0 | 61.2 |
| d6_cross_gbt2_ft | 71.7 | 58.0 | 71.9 | 62.5 | 69.7 | 66.8 |
| d5_bandall_rms | 50.2 | 64.5 | 47.7 | 54.2 | 51.9 | 53.7 |
| d1_gru2_tstd | 71.0 | 61.8 | 68.9 | 58.1 | 68.3 | 65.6 |

Pairs per setting (RUN.25, development): see the `<setting>_<protocol>_n_pairs_run25` columns and results/method/m_batch2.md.


## Wins and losses against STAC-Single per setting (RUN.25; Δ and task-level 95 % interval; W = interval above 0, L = below 0, · = includes 0)

**seen**

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | W / L |
|---|---|---|---|---|---|---|
| stack_shrunk | -6.1 [-16.7, -2.9] L | -0.4 [-6.2, +4.9] · | +6.6 [+3.7, +9.3] W | -0.5 [-3.5, +1.9] · | -0.4 [-3.6, +2.0] · | 1 / 1 |
| d2_ph_task | -6.8 [-22.2, -3.2] L | +0.8 [-9.0, +8.4] · | +1.3 [-1.4, +4.4] · | +0.5 [-3.4, +4.0] · | +0.0 [-1.8, +1.0] · | 0 / 1 |
| d2_cusum_task | -5.4 [-19.4, -2.8] L | -0.4 [-8.6, +6.0] · | +0.5 [-1.8, +3.4] · | -1.6 [-5.6, +2.1] · | +0.4 [-1.2, +2.0] · | 0 / 1 |
| gbt_offset_stac_b | -8.1 [-22.2, +0.0] · | -3.7 [-15.2, +7.1] · | +4.9 [+2.1, +7.6] W | -0.5 [-3.5, +2.3] · | -1.7 [-10.9, +4.0] · | 1 / 0 |
| sel_nested | +0.7 [+0.0, +2.0] · | -4.1 [-12.8, +0.6] · | +1.9 [-0.4, +4.2] · | -2.6 [-5.4, +0.1] · | -6.7 [-7.3, -6.0] L | 0 / 1 |
| d2_ewma_task | -8.8 [-41.7, -0.4] L | -2.0 [-9.2, +3.6] · | +1.5 [-1.1, +4.2] · | -1.6 [-5.8, +2.5] · | -0.4 [-5.5, +2.4] · | 0 / 1 |
| d1_gbt2_tstd | -5.1 [-22.2, -1.2] L | +3.7 [-9.9, +15.8] · | +2.1 [-1.3, +5.4] · | -6.3 [-12.3, -0.1] L | -9.7 [-18.2, +0.0] · | 0 / 2 |
| d13_stack_lin | -16.9 [-24.1, -2.8] L | -0.2 [-13.6, +12.8] · | +3.2 [+0.0, +6.2] W | -1.1 [-6.2, +4.5] · | -4.2 [-17.9, +6.1] · | 1 / 1 |
| d13_stack_gbt | -23.3 [-39.3, -10.5] L | +0.0 [-17.1, +14.0] · | +6.6 [+3.5, +9.5] W | -4.1 [-10.7, +1.4] · | +1.3 [-8.3, +12.1] · | 1 / 1 |
| d1_bal_all_tstd | -9.5 [-22.9, -1.0] L | -3.7 [-18.3, +11.0] · | +2.4 [-1.6, +6.2] · | -1.9 [-6.9, +4.1] · | -8.8 [-19.0, -2.0] L | 0 / 2 |
| hier_pool | -2.7 [-16.7, +1.2] · | -10.9 [-21.3, +0.6] · | -3.9 [-12.3, +2.5] · | -0.7 [-4.9, +3.9] · | -5.0 [-7.1, -1.8] L | 0 / 1 |
| d6_cross_rank | -2.0 [-3.6, +0.0] · | -10.0 [-19.6, +0.6] · | -4.5 [-9.4, -0.1] L | -4.9 [-11.1, +1.4] · | -5.0 [-14.5, +1.2] · | 0 / 1 |
| d6_cross_gbt2 | -16.2 [-44.4, -7.1] L | +1.2 [-9.8, +12.6] · | -3.5 [-6.9, -0.3] L | -7.1 [-13.3, +0.2] · | -3.8 [-14.5, +0.0] · | 0 / 2 |
| d1_gbt_all_tstd | -20.6 [-37.9, -8.9] L | +0.8 [-16.4, +15.7] · | +4.8 [+1.0, +8.1] W | -8.0 [-16.5, +0.8] · | -9.2 [-23.6, +6.1] · | 1 / 1 |
| tmpl_grip | -24.7 [-38.9, -18.5] L | +2.0 [-14.5, +17.1] · | +5.3 [+1.0, +8.8] W | -8.7 [-15.9, -0.2] L | -11.8 [-27.3, +5.1] · | 1 / 2 |
| d7_self_tce | -15.5 [-30.0, +0.0] · | -5.3 [-14.6, +3.9] · | -4.7 [-8.2, -1.0] L | -6.8 [-15.3, -0.3] L | -5.5 [-17.9, +10.1] · | 0 / 2 |
| d6_cross_gbt2_ft | -24.7 [-50.0, -18.8] L | +3.0 [-9.2, +15.8] · | -2.5 [-6.0, +0.9] · | -9.2 [-15.6, -1.5] L | -7.6 [-14.3, +1.0] · | 0 / 2 |
| d5_bandall_rms | -13.5 [-26.0, -5.4] L | -0.2 [-19.2, +19.2] · | -0.1 [-5.3, +4.7] · | -14.1 [-20.4, -7.0] L | -14.7 [-29.8, +1.0] · | 0 / 2 |
| d1_gru2_tstd | -18.9 [-40.4, -5.4] L | -15.2 [-26.5, -2.0] L | -1.0 [-4.0, +1.7] · | -3.0 [-7.3, +2.0] · | -16.8 [-29.1, -3.0] L | 0 / 3 |
| gbt_offset_stac |  |  |  |  |  | 0 / 0 |

**unseen**

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | W / L |
|---|---|---|---|---|---|---|
| stack_shrunk | -0.3 [-0.5, +0.0] · | -1.9 [-5.0, +0.0] · | +0.3 [-2.1, +2.8] · | -0.1 [-0.4, +0.1] · | +0.3 [+0.0, +0.8] · | 0 / 0 |
| sel_nested | +0.4 [+0.0, +3.4] · | -6.6 [-12.2, -1.4] L | -0.7 [-2.6, +0.8] · | -4.0 [-7.9, -0.7] L | +0.0 [+0.0, +0.0] · | 0 / 2 |
| gbt_offset_stac_b | -2.7 [-4.5, +0.0] · | +0.1 [-10.3, +9.5] · | +0.4 [-3.6, +4.5] · | -6.7 [-11.6, -2.0] L | -9.3 [-16.8, -0.2] L | 0 / 2 |
| d13_stack_gbt | -10.9 [-17.3, +2.3] · | -1.4 [-18.2, +16.3] · | -0.3 [-5.2, +4.8] · | -6.6 [-10.7, -1.6] L | -9.8 [-22.4, +4.0] · | 0 / 1 |
| d1_gbt2_tstd | -5.0 [-23.9, -0.2] L | -5.7 [-16.5, +3.9] · | -2.2 [-6.5, +1.6] · | -6.7 [-12.1, -0.7] L | -9.6 [-22.6, -2.3] L | 0 / 3 |
| d6_cross_gbt2_ft | -5.4 [-15.7, +6.9] · | -5.8 [-13.6, +3.9] · | -4.4 [-8.4, -0.9] L | -6.9 [-10.1, -2.7] L | -8.4 [-16.4, -2.6] L | 0 / 3 |
| d6_cross_gbt2 | -8.1 [-24.3, +11.5] · | -5.6 [-11.7, +3.1] · | -5.0 [-8.9, -1.5] L | -7.0 [-10.3, -3.2] L | -6.5 [-14.0, -2.8] L | 0 / 3 |
| d13_stack_lin | -10.9 [-17.3, +2.3] · | -9.4 [-20.0, +1.9] · | +0.2 [-3.0, +3.3] · | -0.1 [-4.6, +5.2] · | -13.7 [-31.5, +4.9] · | 0 / 0 |
| hier_pool | -0.9 [-2.1, +1.1] · | -10.4 [-19.8, -2.2] L | -7.8 [-14.8, -2.3] L | -2.7 [-8.8, +4.4] · | -13.5 [-22.0, -4.0] L | 0 / 3 |
| d2_ph_task | -12.9 [-28.2, -5.9] L | -1.8 [-10.4, +6.0] · | +0.7 [-2.3, +3.4] · | -5.0 [-9.6, -0.5] L | -17.1 [-22.4, -15.4] L | 0 / 3 |
| d2_cusum_task | -12.0 [-27.6, -5.1] L | -0.6 [-10.2, +8.6] · | -0.2 [-2.7, +1.9] · | -5.9 [-10.6, -1.1] L | -17.7 [-22.0, -15.8] L | 0 / 3 |
| d1_bal_all_tstd | -6.5 [-14.5, +4.0] · | -9.6 [-21.0, +2.7] · | -0.9 [-4.9, +2.9] · | -1.8 [-8.1, +5.6] · | -18.9 [-37.6, +2.9] · | 0 / 0 |
| tmpl_grip | -6.7 [-16.9, +19.5] · | -1.6 [-19.1, +17.3] · | -1.3 [-7.5, +4.7] · | -14.6 [-22.1, -5.8] L | -14.2 [-31.1, +3.6] · | 0 / 1 |
| d1_gru2_tstd | -7.1 [-8.3, -2.9] L | -10.4 [-23.4, +3.6] · | -3.6 [-7.1, -0.4] L | -9.9 [-17.4, -3.4] L | -9.8 [-26.8, +6.5] · | 0 / 3 |
| d2_ewma_task | -14.2 [-21.5, -0.4] L | -2.0 [-7.9, +3.1] · | +0.1 [-2.3, +2.3] · | -5.3 [-10.3, -0.2] L | -21.8 [-42.0, -15.0] L | 0 / 3 |
| d1_gbt_all_tstd | -8.5 [-20.7, +6.9] · | -2.8 [-21.8, +17.3] · | -2.5 [-8.6, +3.6] · | -16.0 [-22.0, -8.8] L | -15.0 [-31.1, +1.3] · | 0 / 1 |
| d7_self_tce | -15.4 [-24.5, +4.6] · | -8.8 [-17.7, -0.3] L | -5.2 [-9.2, -1.1] L | -7.8 [-16.3, -0.9] L | -8.1 [-20.0, +2.5] · | 0 / 3 |
| d6_cross_rank | -2.1 [-4.4, +8.6] · | -14.6 [-25.9, -1.4] L | -6.4 [-11.3, -2.2] L | -5.2 [-10.7, +1.0] · | -20.7 [-33.2, -9.2] L | 0 / 3 |
| d5_bandall_rms | -22.5 [-39.0, -0.6] L | -4.8 [-26.6, +15.9] · | -11.4 [-16.7, -5.6] L | -20.4 [-27.6, -11.6] L | -23.3 [-36.8, -15.8] L | 0 / 4 |
| gbt_offset_stac |  |  |  |  |  | 0 / 0 |

## What the nested choices did

**sel_nested — chosen**

- pi0_libero: ref_stac 16, d1_gbt2_tstd 1, d1_bal_all_tstd 1 (of 18 units)
- openvla_libero: ref_stac 11, d1_gbt_all_tstd 4, d1_bal_all_tstd 1, d1_gbt2_tstd 1, d2_ewma_task 1 (of 18 units)
- groot_robocasa: ref_stac 10, d13_stack_lin 3, d1_gbt2_tstd 2, d1_bal_all_tstd 1, d1_gbt_all_tstd 1, d2_ewma_task 1 (of 18 units)
- pi05_robocasa: ref_stac 13, d1_gbt_all_tstd 2, d13_stack_lin 2, d2_ewma_task 1 (of 18 units)
- pi05_robocasa_multistage: ref_stac 12, d1_gbt2_tstd 2, d1_bal_all_tstd 1 (of 15 units)

**gbt_offset_stac_b — n_trees**

- pi0_libero: 0: 11, 10: 4, 20: 1, 60: 1, 80: 1
- openvla_libero: 0: 7, 10: 2, 30: 1, 40: 2, 50: 2, 60: 1, 90: 1, 100: 2
- groot_robocasa: 0: 1, 10: 2, 20: 3, 30: 2, 40: 3, 50: 1, 60: 2, 70: 1, 80: 2, 120: 1
- pi05_robocasa: 0: 10, 10: 1, 20: 1, 30: 2, 40: 1, 60: 1, 100: 2
- pi05_robocasa_multistage: 0: 10, 10: 2, 30: 1, 50: 1, 110: 1

**stack_shrunk — lam**

- pi0_libero: 0.0: 1, 100.0: 1, 1000.0: 2, 10000.0: 14
- openvla_libero: 0.0: 3, 10.0: 5, 100.0: 2, 1000.0: 1, 10000.0: 7
- groot_robocasa: 0.0: 3, 10.0: 8, 100.0: 5, 1000.0: 2
- pi05_robocasa: 0.0: 2, 10.0: 2, 1000.0: 3, 10000.0: 11
- pi05_robocasa_multistage: 10.0: 2, 100.0: 1, 10000.0: 12

**hier_pool — shrink**

- pi0_libero: mean 1.00, 0.99, 1.00, 1.00, 1.00, 0.99, 1.00, 1.00, 1.00, 1.00, 0.99, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00
- openvla_libero: mean 1.00, 0.99, 1.00, 1.00, 1.00, 0.98, 1.00, 1.00, 1.00, 1.00, 0.99, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00
- groot_robocasa: mean 1.00, 0.98, 1.00, 1.00, 1.00, 0.98, 1.00, 1.00, 1.00, 1.00, 0.99, 1.00, 0.98, 1.00, 1.00, 0.99, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00
- pi05_robocasa: mean 1.00, 0.99, 1.00, 1.00, 1.00, 0.99, 1.00, 1.00, 1.00, 1.00, 0.99, 1.00, 0.99, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00
- pi05_robocasa_multistage: mean 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 0.99, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00

**d13_stack_gbt — weights**

- pi0_libero: mean 0.53, 0.34, 0.75
- openvla_libero: mean 0.61, 0.74, 0.06
- groot_robocasa: mean 0.38, 1.16, 0.33
- pi05_robocasa: mean 1.62, 0.37, 0.56
- pi05_robocasa_multistage: mean 0.74, 0.41, 0.69

**stack_shrunk — weights**

- pi0_libero: mean 0.91, 0.01, 0.00
- openvla_libero: mean 1.00, 0.23, 0.03
- groot_robocasa: mean 1.24, 0.65, 0.19
- pi05_robocasa: mean 2.35, 0.08, 0.03
- pi05_robocasa_multistage: mean 1.14, 0.06, 0.03

## Seconds per variant (CPU, fit + score, all settings and both protocols; budget 3,600)

| variant | CPU s | wall s | status |
|---|---|---|---|
| gbt_offset_stac | 3881.4 | 1666.9 | over_budget [OVER BUDGET: 3881 CPU-s > 3600; stopped, no panel] |
| gbt_offset_stac_b | 2878.7 | 1726.2 | ok  |
| sel_nested | 607.5 | 357.1 | ok  |
| d6_cross_gbt2_ft | 435.4 | 166.6 | ok  |
| stack_shrunk | 391.2 | 190.2 | ok  |
| d6_cross_rank | 365.8 | 82.3 | ok  |
| d13_stack_gbt | 331.2 | 176.3 | ok  |
| d6_cross_gbt2 | 241.0 | 88.6 | ok  |
| d1_gru2_tstd | 229.6 | 91.1 | ok  |
| d1_gbt_all_tstd | 228.5 | 123.1 | ok  |
| tmpl_grip | 204.2 | 117.3 | ok  |
| d1_gbt2_tstd | 169.0 | 106.9 | ok  |
| d13_stack_lin | 96.9 | 69.5 | ok  |
| d1_bal_all_tstd | 71.2 | 61.1 | ok  |
| hier_pool | 70.1 | 24.5 | ok  |
| d5_bandall_rms | 4.7 | 12.4 | ok  |
| d7_self_tce | 2.1 | 7.2 | ok  |
| d2_cusum_task | 2.0 | 5.3 | ok  |
| d2_ph_task | 1.9 | 9.7 | ok  |
| d2_ewma_task | 1.8 | 4.8 | ok  |
| ref_stac_tasknorm | 0.1 | 6.5 | ok  |
| ref_stac | 0.0 | 5.2 | ok  |
| ref_lookup | 0.0 | 5.5 | ok  |
| gate_timer | 0.0 | 3.7 | ok  |
| tt:ref_stac | 0.0 | 51.1 | ok  |
| tt:d1_gbt_all_tstd | 0.0 | 18.6 | ok  |
| tt:sel_nested | 0.0 | 35.5 | ok  |
