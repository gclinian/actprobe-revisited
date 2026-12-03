# Q50 / Q50b: per-task standardisation from k successes on ActProbe's released data (evaluation of commit ec64ef7)

[exp-Q50], written 2026-11-21 03:59:23 CST. Scripts: scripts/q50_lib.py, q50_repro.py, q50_feasibility.py, q50_run.py, q50_aggregate.py, q50_report.py. Every number: results/method/q50_task_standardised.json (aggregate of scratch/q50/jobs/; also q50_repro.json, q50_feasibility.json, q50_agg.json). Post hoc on test folds evaluated once; promotes nothing.

## Status

02:47: stopped before any standardised number (seen calibration cells too small; first version, commit 0cbe16f). The coordinator then registered (predictions.tsv commit c8eb8b1): Q50 as written on the UNSEEN protocol of all settings (k = 5, 10, 20) and on GR00T seen (k = 10; information); Q50 (a), (c)-(f) 'not evaluable as written'; Q50b = seen protocol with a pooled (setting, fold, task) cell, k = 5 primary (3 and 10 too), and (g) leave-one-out standardisation without removal. This version reports those runs (started 02:51, run log logs/method/q50_run.log).

## Choices fixed before any standardised number

C1-C7 were written at 02:46 (first version of this report, commit 0cbe16f); C8-C10 were fixed in code (scripts/q50_lib.py, q50_run.py) before the run of 02:51, i.e. before any standardised number; the coordinator's decision (predictions.tsv commit c8eb8b1, rows Q50 / Q50b) fixed the rest.

- C1 Q50 as written: calibration cell = (setting, fold, role, task), role in {val (selection), test}; one numpy default_rng(seed) per (k, seed) iterates over ALL Q50 cells of all settings and both protocols in sorted key order; k successes without replacement from the sorted success ids (success = label 0); the same draw for every detector, every seed of a detector and the control; different k independent (seeds 0-19 each).
- C2 fewer than k + 5 successes: all but 5; <= 5 successes: pooled calibration calls of the other tasks of the same (setting, fold, role), nothing removed.
- C3 mean / sd (ddof 0) over all per-call scores of the calibration episodes; sd floored at 1e-6 x the sd of all per-call scores of that detector and seed over val + test of all folds of both protocols of the setting.
- C4 ActProbe = retrained ActProbe 'full', three seeds, each standardised separately, frontier = mean of the three seeds' curves per bootstrap draw (m_frontier.py --mode test: seed mean, not the ensemble); stack evidence likewise; STAC-Single one score.
- C5 unchanged m_frontier test procedure on the reduced role lists: per-fold median / IQR normalisation of the alarm score from the fold's remaining validation calls (positive affine per fold, no effect on any abort); task list and bootstrap draws (2,000) from the FULL test folds; full bootstrap for every draw.
- C6 gate rates = per-task failure rates of the fold's TRAIN episodes (labels only; untouched by standardisation or removal; the gate does not use the detector's score level); seen timer = per-task quantile of train + val success lengths (val loses the removed successes, identically in control and standardised); unseen: no gate, pooled timer from train successes. The alarm threshold is fcp_tau of the remaining validation successes of non-gated tasks, on the standardised scale.
- C7 false-alarm rate: m_eval.alarms 'global' (tau from the fold's validation successes, window max q .25, alpha .15), seed mean; far_sd over tasks with >= 5 test successes; same-task check: run25 (snapped for ActProbe as m_eval) and exact, standardised against the control on the same episodes.
- C8 Q50b: cell = (setting, fold, task) pooling validation and test roles; one default_rng(seed) per (k, seed) over ALL Q50b cells (seen folds of all five settings) in sorted key order; draws from the pooled sorted success ids, each removed from the role it sits in; pooled rule over the other tasks of the same (setting, fold) (both roles' calibration calls).
- C9 leave-one-out: an episode's statistics are the calls of all successes of its cell except itself (a failing episode: all successes of the cell); fewer than 2 -> all successes of the other cells of the group (seen: same setting and fold, both roles; unseen information run: cell (setting, fold, role, task), group (setting, fold, role)); floor as C3; nothing removed; compared with the registered run (control = raw scores, full sets).
- C10 gate + timer alone uses no score: computed once per draw on the reduced sets and shared by control and standardised. Q50 / Q50b 'inside' is applied mechanically to the mean over draws; draws inside are counted per draw.

## Step 1: saved scores

- Stack (stack_shrunk), 3 seeds, per call, val and test of every fold of both protocols, all five settings: scratch/m0/eval_scores/test_ec64ef7/stack_shrunk/<B>/<fold>_s<seed>.pkl, scores[role][id] = (composed score with prior, EVIDENCE without prior); the evidence (index 1) is what m_frontier.py's 'stack evidence' alarm uses.
- STAC-Single: training-free 'stac_cumsum', per call, val_ and test files of results/audit_CV/baselines/<B>/<fold>/.
- Retrained ActProbe 'full', seeds 0-2, per call, val_ and test files of the audit runs (src/method/data.load_saved; all provenance records valid). The existing frontier analysis uses the SEED MEAN of the three seeds' frontier curves.
- results/method/eval/results.pkl holds metrics, not per-call scores.

## Step 2: reproduction (no standardisation, no removal)

Curves against scratch/m0/frontier_test_results.pkl: max |difference| 0.0e+00; against results/method/frontier_test_posthoc.csv (192 values): 1.1e-14; fpr / far_sd / same-task AUROC against results/method/eval/results.pkl: 0.0e+00. gate + timer alone computed with the same building blocks (not a row of the test mode).

### seen (registered)

| row | mean of 5 | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L |
|---|---|---|---|---|---|---|
| gate + timer | 37.5 | 56.9 | 24.6 | 41.2 | 37.3 | 27.7 |
| stack evidence | 42.5 | 58.9 | 37.9 | 45.9 | 42.2 | 27.3 |
| STAC-Single | 39.3 | 58.9 | 22.8 | 43.7 | 42.2 | 29.0 |
| ActProbe (seed mean) | 41.0 | 57.3 | 29.4 | 48.6 | 42.2 | 27.6 |

| difference | 3-12 % mean [task 95 %] | at 5 % | at 10 % | per setting (3-12 %) |
|---|---|---|---|---|
| stack-ActProbe | +1.5 [-0.8, +4.4] | +1.4 [-1.3, +5.0] | +1.5 [-1.6, +4.5] | pi0 +1.7 [-2.6, +4.7]; OpenVLA +8.6 [+0.2, +12.3]; GR00T -2.6 [-6.0, +0.2]; pi0.5-S +0.0 [-4.7, +4.8]; pi0.5-L -0.3 [-4.0, +14.1] |
| STAC-ActProbe | -1.6 [-4.5, +1.4] | -1.8 [-4.3, +2.3] | -1.4 [-5.7, +1.6] | pi0 +1.6 [-3.0, +5.3]; OpenVLA -6.6 [-15.1, +1.9]; GR00T -4.8 [-9.9, -2.4]; pi0.5-S +0.1 [-4.6, +4.8]; pi0.5-L +1.4 [-6.7, +11.5] |
| stack-STAC | +3.1 [+0.5, +6.1] | +3.2 [-0.4, +6.4] | +2.9 [+0.3, +6.3] | pi0 +0.0 [-1.2, +1.5]; OpenVLA +15.2 [+1.8, +23.0]; GR00T +2.2 [+0.5, +5.8]; pi0.5-S -0.0 [-0.2, +0.3]; pi0.5-L -1.8 [-6.7, +11.5] |

fpr at 15 % target / far_sd / same-task AUROC q .25 (seed mean), mean of 5: stack 14.2 / 11.8 / 70.7; STAC 12.1 / 13.6 / 65.1; ActProbe 14.9 / 31.3 / 64.4

### unseen (registered)

| row | mean of 5 | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L |
|---|---|---|---|---|---|---|
| gate + timer | 19.1 | 30.6 | 14.0 | 26.0 | 10.2 | 14.8 |
| stack evidence | 31.3 | 35.8 | 22.0 | 35.4 | 34.2 | 29.1 |
| STAC-Single | 29.5 | 34.8 | 16.3 | 33.8 | 34.5 | 27.9 |
| ActProbe (seed mean) | 28.3 | 34.6 | 21.2 | 35.5 | 28.4 | 21.7 |

| difference | 3-12 % mean [task 95 %] | at 5 % | at 10 % | per setting (3-12 %) |
|---|---|---|---|---|
| stack-ActProbe | +3.0 [-0.6, +7.5] | +2.8 [-1.4, +7.7] | +3.3 [-1.6, +8.4] | pi0 +1.2 [-14.4, +6.9]; OpenVLA +0.8 [-6.0, +9.4]; GR00T -0.1 [-5.8, +6.2]; pi0.5-S +5.8 [-0.9, +12.6]; pi0.5-L +7.4 [+1.1, +23.1] |
| STAC-ActProbe | +1.2 [-2.2, +7.0] | +1.0 [-2.8, +7.7] | +1.3 [-3.2, +7.9] | pi0 +0.2 [-16.4, +6.3]; OpenVLA -4.9 [-11.1, +3.2]; GR00T -1.7 [-7.3, +5.4]; pi0.5-S +6.1 [-0.3, +13.4]; pi0.5-L +6.2 [-0.2, +32.0] |
| stack-STAC | +1.8 [-0.7, +2.8] | +1.8 [-1.1, +3.2] | +2.0 [-1.5, +3.5] | pi0 +0.9 [-0.5, +3.0]; OpenVLA +5.7 [+1.0, +10.0]; GR00T +1.6 [-0.8, +3.0]; pi0.5-S -0.4 [-2.4, +0.4]; pi0.5-L +1.3 [-9.6, +3.6] |

fpr at 15 % target / far_sd / same-task AUROC q .25 (seed mean), mean of 5: stack 16.9 / 17.3 / 68.1; STAC 14.0 / 16.2 / 65.2; ActProbe 19.9 / 29.6 / 64.4

## Feasibility of the calibration cells (counts; computed before any standardised number)

| setting | protocol | role | folds | cells | episodes / cell | successes / cell |
|---|---|---|---|---|---|---|
| pi0 | seen | val | 5 | 50 | 6 [5-7] | 5 [0-6] |
| pi0 | seen | test | 5 | 50 | 10 [10-10] | 8 [0-10] |
| pi0 | unseen | val | 5 | 40 | 16 [15-16] | 12 [1-15] |
| pi0 | unseen | test | 5 | 10 | 50 [50-50] | 39 [3-50] |
| OpenVLA | seen | val | 5 | 50 | 6 [5-7] | 4 [1-5] |
| OpenVLA | seen | test | 5 | 50 | 10 [10-10] | 6 [2-8] |
| OpenVLA | unseen | val | 5 | 40 | 16 [15-16] | 9 [4-12] |
| OpenVLA | unseen | test | 5 | 10 | 50 [50-50] | 30 [13-40] |
| GR00T | seen | val | 5 | 110 | 24 [23-24] | 15 [4-22] |
| GR00T | seen | test | 5 | 110 | 40 [38-41] | 25 [6-37] |
| GR00T | unseen | val | 6 | 110 | 61 [59-61] | 38 [10-56] |
| GR00T | unseen | test | 6 | 22 | 200 [193-201] | 124 [33-185] |
| pi0.5-S | seen | val | 5 | 120 | 6 [6-6] | 5 [3-6] |
| pi0.5-S | seen | test | 5 | 120 | 10 [9-10] | 8 [4-10] |
| pi0.5-S | unseen | val | 6 | 120 | 16 [15-16] | 13 [8-15] |
| pi0.5-S | unseen | test | 6 | 24 | 50 [48-50] | 42 [24-50] |
| pi0.5-L | seen | val | 5 | 25 | 6 [6-6] | 3 [1-4] |
| pi0.5-L | seen | test | 5 | 25 | 10 [10-10] | 5 [1-8] |
| pi0.5-L | unseen | val | 5 | 20 | 16 [16-16] | 8 [3-11] |
| pi0.5-L | unseen | test | 5 | 5 | 50 [50-50] | 26 [9-36] |

Q50 cells (per role) by rule; UNDEFINED = pooled cell whose (setting, fold, role) has no calibrated task:

| setting | protocol | role | k | cells | full k | all-but-5 | pooled | UNDEFINED | mean n_cal | removed |
|---|---|---|---|---|---|---|---|---|---|---|
| pi0 | seen | val | 5 | 50 | 0 | 15 | 35 | 0 | 0.3 | 15 |
| pi0 | seen | test | 5 | 50 | 11 | 33 | 6 | 0 | 2.8 | 138 |
| pi0 | seen | val | 10 | 50 | 0 | 15 | 35 | 0 | 0.3 | 15 |
| pi0 | seen | test | 10 | 50 | 0 | 44 | 6 | 0 | 2.8 | 138 |
| pi0 | seen | val | 20 | 50 | 0 | 15 | 35 | 0 | 0.3 | 15 |
| pi0 | seen | test | 20 | 50 | 0 | 44 | 6 | 0 | 2.8 | 138 |
| pi0 | unseen | val | 5 | 40 | 32 | 4 | 4 | 0 | 4.4 | 176 |
| pi0 | unseen | test | 5 | 10 | 9 | 0 | 1 | 0 | 4.5 | 45 |
| pi0 | unseen | val | 10 | 40 | 12 | 24 | 4 | 0 | 6.7 | 268 |
| pi0 | unseen | test | 10 | 10 | 9 | 0 | 1 | 0 | 9.0 | 90 |
| pi0 | unseen | val | 20 | 40 | 0 | 36 | 4 | 0 | 6.7 | 268 |
| pi0 | unseen | test | 20 | 10 | 9 | 0 | 1 | 0 | 18.0 | 180 |
| OpenVLA | seen | val | 5 | 50 | 0 | 0 | 50 | 50 | 0.0 | 0 |
| OpenVLA | seen | test | 5 | 50 | 0 | 29 | 21 | 0 | 1.2 | 58 |
| OpenVLA | seen | val | 10 | 50 | 0 | 0 | 50 | 50 | 0.0 | 0 |
| OpenVLA | seen | test | 10 | 50 | 0 | 29 | 21 | 0 | 1.2 | 58 |
| OpenVLA | seen | val | 20 | 50 | 0 | 0 | 50 | 50 | 0.0 | 0 |
| OpenVLA | seen | test | 20 | 50 | 0 | 29 | 21 | 0 | 1.2 | 58 |
| OpenVLA | unseen | val | 5 | 40 | 16 | 20 | 4 | 0 | 3.5 | 140 |
| OpenVLA | unseen | test | 5 | 10 | 10 | 0 | 0 | 0 | 5.0 | 50 |
| OpenVLA | unseen | val | 10 | 40 | 0 | 36 | 4 | 0 | 4.1 | 164 |
| OpenVLA | unseen | test | 10 | 10 | 9 | 1 | 0 | 0 | 9.8 | 98 |
| OpenVLA | unseen | val | 20 | 40 | 0 | 36 | 4 | 0 | 4.1 | 164 |
| OpenVLA | unseen | test | 20 | 10 | 7 | 3 | 0 | 0 | 18.0 | 180 |
| GR00T | seen | val | 5 | 110 | 90 | 10 | 10 | 0 | 4.3 | 477 |
| GR00T | seen | test | 5 | 110 | 100 | 10 | 0 | 0 | 4.7 | 519 |
| GR00T | seen | val | 10 | 110 | 60 | 40 | 10 | 0 | 7.6 | 837 |
| GR00T | seen | test | 10 | 110 | 90 | 20 | 0 | 0 | 9.1 | 999 |
| GR00T | seen | val | 20 | 110 | 0 | 100 | 10 | 0 | 10.4 | 1146 |
| GR00T | seen | test | 20 | 110 | 57 | 53 | 0 | 0 | 15.8 | 1743 |
| GR00T | unseen | val | 5 | 110 | 110 | 0 | 0 | 0 | 5.0 | 550 |
| GR00T | unseen | test | 5 | 22 | 22 | 0 | 0 | 0 | 5.0 | 110 |
| GR00T | unseen | val | 10 | 110 | 100 | 10 | 0 | 0 | 9.6 | 1055 |
| GR00T | unseen | test | 10 | 22 | 22 | 0 | 0 | 0 | 10.0 | 220 |
| GR00T | unseen | val | 20 | 110 | 90 | 20 | 0 | 0 | 18.2 | 2005 |
| GR00T | unseen | test | 20 | 22 | 22 | 0 | 0 | 0 | 20.0 | 440 |
| pi0.5-S | seen | val | 5 | 120 | 0 | 34 | 86 | 0 | 0.3 | 34 |
| pi0.5-S | seen | test | 5 | 120 | 20 | 92 | 8 | 0 | 3.2 | 384 |
| pi0.5-S | seen | val | 10 | 120 | 0 | 34 | 86 | 0 | 0.3 | 34 |
| pi0.5-S | seen | test | 10 | 120 | 0 | 112 | 8 | 0 | 3.2 | 384 |
| pi0.5-S | seen | val | 20 | 120 | 0 | 34 | 86 | 0 | 0.3 | 34 |
| pi0.5-S | seen | test | 20 | 120 | 0 | 112 | 8 | 0 | 3.2 | 384 |
| pi0.5-S | unseen | val | 5 | 120 | 105 | 15 | 0 | 0 | 4.8 | 580 |
| pi0.5-S | unseen | test | 5 | 24 | 24 | 0 | 0 | 0 | 5.0 | 120 |
| pi0.5-S | unseen | val | 10 | 120 | 30 | 90 | 0 | 0 | 7.8 | 935 |
| pi0.5-S | unseen | test | 10 | 24 | 24 | 0 | 0 | 0 | 10.0 | 240 |
| pi0.5-S | unseen | val | 20 | 120 | 0 | 120 | 0 | 0 | 7.8 | 935 |
| pi0.5-S | unseen | test | 20 | 24 | 23 | 1 | 0 | 0 | 20.0 | 479 |
| pi0.5-L | seen | val | 5 | 25 | 0 | 0 | 25 | 25 | 0.0 | 0 |
| pi0.5-L | seen | test | 5 | 25 | 0 | 11 | 14 | 0 | 0.9 | 22 |
| pi0.5-L | seen | val | 10 | 25 | 0 | 0 | 25 | 25 | 0.0 | 0 |
| pi0.5-L | seen | test | 10 | 25 | 0 | 11 | 14 | 0 | 0.9 | 22 |
| pi0.5-L | seen | val | 20 | 25 | 0 | 0 | 25 | 25 | 0.0 | 0 |
| pi0.5-L | seen | test | 20 | 25 | 0 | 11 | 14 | 0 | 0.9 | 22 |
| pi0.5-L | unseen | val | 5 | 20 | 8 | 4 | 8 | 0 | 2.6 | 52 |
| pi0.5-L | unseen | test | 5 | 5 | 4 | 1 | 0 | 0 | 4.8 | 24 |
| pi0.5-L | unseen | val | 10 | 20 | 0 | 12 | 8 | 0 | 3.0 | 60 |
| pi0.5-L | unseen | test | 10 | 5 | 4 | 1 | 0 | 0 | 8.8 | 44 |
| pi0.5-L | unseen | val | 20 | 20 | 0 | 12 | 8 | 0 | 3.0 | 60 |
| pi0.5-L | unseen | test | 20 | 5 | 3 | 2 | 0 | 0 | 15.0 | 75 |

On seen folds the Q50 rule is undefined for every validation cell of OpenVLA and pi0.5-L (<= 5 successes in every task and fold) and k = 10 is reached nowhere outside GR00T; hence Q50 seen parts are 'not evaluable as written' and the seen protocol was re-registered as Q50b (pooled cell) before any standardised number.

## Q50 at k = 10 (as written; value = mean over 20 draws, inside / outside mechanically)

| part | value | min to max | registered range | inside | draws inside | reference |
|---|---|---|---|---|---|---|
| (b) unseen mean of 5 settings, stack - ActProbe 3-12 % (std, k = 10) | +4.4 | +1.3 to +8.2 | >= +2 on the mean over draws; positive in >= 15 / 20 draws | mean: inside; positive 20/20: inside | >= +2: 17/20 | control +2.5; draw-0 interval [+0.0, +11.6]; intervals including 0: 10/20 |
| (a) | – | – | as registered | not evaluable as written | – | GR00T seen only (information): -0.4 (-2.2 to +1.4), positive 8/20, intervals including 0 20/20 |
| (c) | – | – | as registered | not evaluable as written | – | GR00T seen only (information): -0.3 (-2.0 to +1.7), positive 7/20, intervals including 0 20/20 |
| (d) | – | – | as registered | not evaluable as written | – | GR00T seen only (information): +5.0 (+2.7 to +8.0) |
| (e) | – | – | as registered | not evaluable as written | – | GR00T seen only (information): -0.1 (-2.5 to +2.5), positive 9/20, intervals including 0 20/20 |
| (f) | – | – | as registered | not evaluable as written | – | GR00T seen only (information): stack - ActProbe -0.4 (one setting) |

## Q50b at k = 5 (value = mean over 20 draws, inside / outside mechanically; (g) one deterministic run)

| part | value | min to max | registered range | inside | draws inside |
|---|---|---|---|---|---|
| (a) stack - ActProbe, mean of 5 | +1.4 | +0.3 to +2.6 | >= +3 on the mean over draws; positive in >= 18 / 20; interval excluding 0 in >= 12 / 20 | mean: outside; positive 20/20: inside; interval excluding 0 8/20: outside | >= +3: 0/20 (draw-0 interval [-0.7, +4.3]) |
| (c) STAC - ActProbe | +0.9 | -0.0 to +2.0 | > 0 on the mean over draws | inside | 19/20 |
| (d) drop of ActProbe's level - drop of stack's (vs control) | +0.9 | -1.6 to +2.8 | >= 3 | outside | 0/20 |
| (e) stack - STAC | +0.5 | -0.2 to +1.6 | -1 to +5 | inside | 20/20 |
| (f) settings with positive stack - ActProbe | 5 of 5 (pi0 +0.1, OpenVLA +4.1, GR00T +0.7, pi0.5-S +1.4, pi0.5-L +0.5) | – | >= 4 of 5 settings positive | inside | draws with >= 4 positive: 14/20 |
| (g) leave-one-out, stack - ActProbe, mean of 5 | +1.5 [+0.9, +6.6] | – | >= +3 on the mean of the five settings (one deterministic run) | outside | – (registered unstandardised +1.5) |

## Q50b: seen protocol, pooled cell (setting, fold, task), all five settings

Settings: pi0, OpenVLA, GR00T, pi0.5-S, pi0.5-L. Frontier levels (3-12 % mean), mean over draws (min-max):

| k | condition | removed val / test (mean over draws) | gate + timer | stack evidence | STAC-Single | ActProbe (seed mean) |
|---|---|---|---|---|---|---|
| – | registered | 0 / 0 | 37.5 | 42.5 | 39.3 | 41.0 |
| 5 | control | 600 / 994 | 35.6 (34.0-37.0) | 39.8 (37.7-42.3) | 37.3 (35.0-40.2) | 39.4 (37.4-40.7) |
| 5 | standardised | 600 / 994 | 35.6 (34.0-37.0) | 36.5 (34.6-37.9) | 36.0 (34.2-37.3) | 35.1 (33.2-36.2) |
| 3 | control | 380 / 615 | 36.6 (35.2-37.5) | 41.4 (39.3-42.9) | 38.7 (37.4-40.5) | 40.6 (38.5-41.9) |
| 3 | standardised | 380 / 615 | 36.6 (35.2-37.5) | 37.8 (36.7-38.8) | 37.3 (35.3-38.2) | 36.1 (34.7-37.0) |
| 10 | control | 1003 / 1665 | 34.5 (32.8-35.9) | 39.1 (37.0-40.4) | 36.7 (34.9-38.2) | 38.3 (36.6-39.8) |
| 10 | standardised | 1003 / 1665 | 34.5 (32.8-35.9) | 36.2 (33.7-38.4) | 35.7 (33.6-38.0) | 34.5 (32.7-35.9) |

Differences, 3-12 % mean: mean over draws (min to max) [task interval of draw 0] {mean interval bounds; draws whose interval includes 0; draws positive}:

| k | condition | stack-ActProbe | STAC-ActProbe | stack-STAC |
|---|---|---|---|---|
| – | registered | +1.5 [-0.8, +4.4] | -1.6 [-4.5, +1.4] | +3.1 [+0.5, +6.1] |
| 5 | control | +0.4 (-1.0 to +1.9) [-2.3, +3.2] {-2.0, +3.6; 20/20; pos 12} | -2.1 (-3.2 to +0.0) [-5.1, +3.5] {-4.8, +2.8; 20/20; pos 1} | +2.5 (+0.5 to +4.2) [-1.7, +4.3] {-1.0, +4.9; 16/20; pos 20} |
| 5 | standardised | +1.4 (+0.3 to +2.6) [-0.7, +4.3] {-0.0, +5.1; 12/20; pos 20} | +0.9 (-0.0 to +2.0) [-0.8, +4.8] {-0.7, +5.7; 18/20; pos 19} | +0.5 (-0.2 to +1.6) [-2.1, +2.1] {-2.2, +2.5; 20/20; pos 17} |
| 3 | control | +0.8 (-0.5 to +1.9) [-0.7, +6.1] {-1.5, +4.4; 20/20; pos 18} | -1.8 (-3.7 to +0.5) [-4.6, +1.2] {-4.7, +2.6; 20/20; pos 1} | +2.6 (+1.0 to +4.2) [+1.6, +6.6] {-0.5, +5.4; 14/20; pos 20} |
| 3 | standardised | +1.7 (+0.7 to +3.0) [+0.7, +5.2] {+0.5, +5.3; 4/20; pos 20} | +1.2 (-0.6 to +2.5) [-0.1, +4.0] {-0.2, +5.7; 12/20; pos 18} | +0.5 (-0.8 to +2.0) [-0.1, +2.4] {-2.0, +2.2; 20/20; pos 15} |
| 10 | control | +0.7 (-0.1 to +1.9) [-0.3, +5.1] {-1.6, +4.1; 20/20; pos 19} | -1.6 (-2.8 to -0.0) [-2.9, +4.8] {-4.4, +3.4; 20/20; pos 0} | +2.4 (+0.3 to +3.7) [-1.2, +4.7] {-1.3, +4.8; 15/20; pos 20} |
| 10 | standardised | +1.8 (+0.0 to +4.6) [+0.4, +6.3] {-0.1, +5.1; 9/20; pos 20} | +1.2 (-0.3 to +3.1) [+0.0, +7.4] {-0.6, +6.1; 17/20; pos 18} | +0.6 (-0.5 to +2.6) [-2.7, +1.8] {-2.5, +2.3; 20/20; pos 18} |

At 5 % / at 10 % realised loss (mean over draws; draw-0 interval):

| k | condition | stack-ActProbe | STAC-ActProbe | stack-STAC |
|---|---|---|---|---|
| 5 | control | +0.5 [-3.1, +3.5] / +0.6 [-2.9, +4.4] | -1.5 [-5.8, +3.3] / -2.7 [-5.6, +4.2] | +2.0 [-1.9, +4.7] / +3.4 [-1.9, +4.9] |
| 5 | standardised | +1.3 [-1.5, +3.8] / +1.4 [-0.8, +5.5] | +0.9 [-1.5, +4.7] / +0.7 [-1.2, +6.1] | +0.4 [-2.7, +2.0] / +0.8 [-2.5, +3.2] |
| 3 | control | +0.3 [-1.7, +5.9] / +1.1 [-1.4, +7.1] | -1.6 [-5.4, +1.1] / -2.7 [-5.3, +2.2] | +1.9 [+0.9, +7.5] / +3.7 [+1.3, +7.0] |
| 3 | standardised | +1.8 [+0.0, +5.0] / +1.7 [+0.7, +6.1] | +1.6 [-0.7, +4.0] / +1.0 [-0.4, +4.6] | +0.2 [-0.6, +2.7] / +0.7 [-0.3, +3.1] |
| 10 | control | +0.7 [-1.0, +5.1] / +0.7 [-0.8, +6.0] | -1.0 [-3.1, +5.5] / -2.5 [-3.6, +4.6] | +1.6 [-2.3, +5.3] / +3.2 [-1.0, +5.2] |
| 10 | standardised | +1.4 [-0.5, +6.8] / +2.2 [+0.4, +6.9] | +0.9 [-1.0, +8.1] / +1.6 [+0.1, +8.4] | +0.5 [-3.1, +2.0] / +0.6 [-3.4, +2.9] |

Per setting, stack - ActProbe 3-12 % (mean over draws (min to max); draws positive) and levels stack / ActProbe:

- k = 5, control: pi0 -0.3 (-2.3 to +2.0; 9/20) 56.4 / 56.7; OpenVLA +3.8 (-0.1 to +8.1; 19/20) 29.4 / 25.5; GR00T -2.8 (-3.5 to -2.0; 0/20) 49.5 / 52.4; pi0.5-S -0.3 (-3.3 to +1.8; 7/20) 41.6 / 41.9; pi0.5-L +1.7 (-0.2 to +12.2; 14/20) 22.1 / 20.4
- k = 5, standardised: pi0 +0.1 (-3.4 to +2.8; 12/20) 55.4 / 55.3; OpenVLA +4.1 (-0.1 to +8.3; 19/20) 21.7 / 17.6; GR00T +0.7 (+0.1 to +1.5; 20/20) 45.8 / 45.0; pi0.5-S +1.4 (-0.2 to +3.2; 18/20) 39.2 / 37.8; pi0.5-L +0.5 (-0.1 to +3.0; 10/20) 20.4 / 19.9
- k = 3, control: pi0 +0.4 (-3.0 to +3.2; 13/20) 57.6 / 57.2; OpenVLA +5.0 (+0.9 to +7.5; 20/20) 33.0 / 28.0; GR00T -2.9 (-3.7 to -2.2; 0/20) 48.2 / 51.1; pi0.5-S +0.1 (-1.6 to +1.6; 9/20) 43.5 / 43.4; pi0.5-L +1.4 (-1.1 to +7.0; 15/20) 24.7 / 23.3
- k = 3, standardised: pi0 +0.7 (-1.5 to +3.2; 14/20) 57.2 / 56.4; OpenVLA +4.6 (-0.2 to +7.8; 19/20) 24.4 / 19.9; GR00T +0.5 (-0.0 to +1.8; 19/20) 44.0 / 43.5; pi0.5-S +2.0 (+0.4 to +4.2; 20/20) 40.5 / 38.5; pi0.5-L +0.7 (-1.3 to +5.5; 10/20) 22.8 / 22.2
- k = 10, control: pi0 +0.7 (-1.7 to +1.8; 17/20) 55.2 / 54.4; OpenVLA +4.1 (+0.2 to +8.2; 20/20) 27.1 / 23.0; GR00T -3.3 (-4.0 to -2.2; 0/20) 51.4 / 54.7; pi0.5-S +1.5 (-2.1 to +3.7; 15/20) 40.1 / 38.6; pi0.5-L +0.7 (-0.0 to +3.2; 16/20) 21.6 / 20.9
- k = 10, standardised: pi0 +1.2 (-0.3 to +3.5; 17/20) 54.5 / 53.3; OpenVLA +3.3 (-0.8 to +7.6; 18/20) 19.9 / 16.6; GR00T +0.5 (-0.2 to +1.3; 17/20) 48.3 / 47.8; pi0.5-S +2.9 (+0.0 to +7.6; 20/20) 37.2 / 34.3; pi0.5-L +0.9 (-0.4 to +7.6; 12/20) 21.2 / 20.3
- registered: pi0 +1.7 58.9 / 57.3; OpenVLA +8.6 37.9 / 29.4; GR00T -2.6 45.9 / 48.6; pi0.5-S +0.0 42.2 / 42.2; pi0.5-L -0.3 27.3 / 27.6

False-alarm rate on successes at the 15 % target (fpr) / per-task sd (far_sd), mean of settings, mean over draws (fpr range); same-task check = max |run25 standardised - control| over draws, settings, detectors:

| k | condition | stack fpr / far_sd | STAC fpr / far_sd | ActProbe fpr / far_sd | same-task check snapped / exact | cells full k / all-but-5 / pooled | floor hits |
|---|---|---|---|---|---|---|---|
| – | registered | 14.2 / 11.8 | 12.1 / 13.6 | 14.9 / 31.3 | – | – | – |
| 5 | control | 13.0 (11.2-16.4) / 11.5 | 12.0 (10.5-15.2) / 13.9 | 14.3 (12.9-16.1) / 28.6 | – | 290 / 46 / 19 | – |
| 5 | standardised | 12.7 (10.1-14.5) / 10.1 | 12.1 (8.8-14.1) / 10.5 | 14.0 (12.7-15.4) / 16.6 | 4.93e-02 / 0.00e+00 | 290 / 46 / 19 | 0 |
| 3 | control | 12.8 (11.5-14.8) / 11.2 | 12.1 (10.5-13.4) / 13.9 | 14.5 (13.6-15.4) / 29.2 | – | 324 / 12 / 19 | – |
| 3 | standardised | 12.8 (11.2-15.6) / 10.0 | 12.0 (10.4-14.7) / 10.4 | 13.7 (12.6-15.0) / 14.9 | 4.32e-02 / 0.00e+00 | 324 / 12 / 19 | 0 |
| 10 | control | 12.8 (11.6-17.2) / 11.5 | 11.7 (9.5-15.0) / 14.1 | 14.3 (12.8-15.6) / 26.3 | – | 150 / 186 / 19 | – |
| 10 | standardised | 12.3 (10.2-16.1) / 10.7 | 11.8 (9.1-14.9) / 11.2 | 13.9 (12.4-15.3) / 16.4 | 5.77e-02 / 0.00e+00 | 150 / 186 / 19 | 0 |

Cells by rule per setting (and role), removed episodes val / test, evaluated episodes val / test (summed over folds; draw 0; under the pooled cell the val / test split of the removals varies by draw, the total removed is the same in every draw: k = 5: True, k = 3: True, k = 10: True):

- k = 5: pi0 all-but-5 5, full k 40, pooled 5 (of 50; calibrated per task 90 %); removed 71 / 149; evaluated 229 / 351; OpenVLA all-but-5 20, full k 25, pooled 5 (of 50; calibrated per task 90 %); removed 72 / 108; evaluated 228 / 392; GR00T full k 110 (of 110; calibrated per task 100 %); removed 208 / 342; evaluated 2427 / 4048; pi0.5-S all-but-5 15, full k 105 (of 120; calibrated per task 100 %); removed 227 / 350; evaluated 493 / 847; pi0.5-L all-but-5 6, full k 10, pooled 9 (of 25; calibrated per task 64 %); removed 24 / 43; evaluated 126 / 207
- k = 3: pi0 full k 45, pooled 5 (of 50; calibrated per task 90 %); removed 53 / 82; evaluated 247 / 418; OpenVLA all-but-5 10, full k 35, pooled 5 (of 50; calibrated per task 90 %); removed 44 / 81; evaluated 256 / 419; GR00T full k 110 (of 110; calibrated per task 100 %); removed 128 / 202; evaluated 2507 / 4188; pi0.5-S all-but-5 1, full k 119 (of 120; calibrated per task 100 %); removed 141 / 218; evaluated 579 / 979; pi0.5-L all-but-5 1, full k 15, pooled 9 (of 25; calibrated per task 64 %); removed 15 / 31; evaluated 135 / 219
- k = 10: pi0 all-but-5 30, full k 15, pooled 5 (of 50; calibrated per task 90 %); removed 136 / 211; evaluated 164 / 289; OpenVLA all-but-5 45, pooled 5 (of 50; calibrated per task 90 %); removed 91 / 133; evaluated 209 / 367; GR00T all-but-5 10, full k 100 (of 110; calibrated per task 100 %); removed 406 / 653; evaluated 2229 / 3737; pi0.5-S all-but-5 85, full k 35 (of 120; calibrated per task 100 %); removed 353 / 607; evaluated 367 / 590; pi0.5-L all-but-5 16, pooled 9 (of 25; calibrated per task 64 %); removed 19 / 59; evaluated 131 / 191

Cells under the pooled rule (k = 5; the same at every k of this table where listed in the json): pi0: seen_0|task_8, seen_1|task_8, seen_2|task_8, seen_3|task_8, seen_4|task_8; OpenVLA: seen_0|task_8, seen_1|task_8, seen_2|task_8, seen_3|task_8, seen_4|task_8; pi0.5-L: seen_0|MicrowaveThawing, seen_1|MicrowaveThawing, seen_1|PrepareCoffee, seen_2|MicrowaveThawing, seen_2|PrepareCoffee, seen_3|MicrowaveThawing, seen_3|PrepareCoffee, seen_4|MicrowaveThawing, seen_4|PrepareCoffee

Level change against the control of the same draw (standardised - control), mean over draws (min-max): k = 5: stack evidence -3.3 (-6.8 to -1.7), STAC-Single -1.3 (-4.6 to -0.2), ActProbe (seed mean) -4.2 (-5.3 to -3.2); k = 3: stack evidence -3.6 (-4.7 to -1.6), STAC-Single -1.4 (-3.7 to -0.0), ActProbe (seed mean) -4.5 (-5.9 to -3.8); k = 10: stack evidence -2.8 (-4.4 to -0.6), STAC-Single -1.1 (-3.7 to +0.3), ActProbe (seed mean) -3.9 (-5.3 to -2.8)

## Q50 as written: unseen protocol, cell (setting, fold, role, task), all five settings

Settings: pi0, OpenVLA, GR00T, pi0.5-S, pi0.5-L. Frontier levels (3-12 % mean), mean over draws (min-max):

| k | condition | removed val / test (mean over draws) | gate + timer | stack evidence | STAC-Single | ActProbe (seed mean) |
|---|---|---|---|---|---|---|
| – | registered | 0 / 0 | 19.1 | 31.3 | 29.5 | 28.3 |
| 10 | control | 2482 / 692 | 19.1 (17.9-19.9) | 30.6 (27.8-32.5) | 28.7 (26.1-30.3) | 28.1 (27.4-28.9) |
| 10 | standardised | 2482 / 692 | 19.1 (17.9-19.9) | 25.7 (22.4-27.4) | 25.5 (23.2-28.0) | 21.3 (19.2-23.9) |
| 5 | control | 1498 / 349 | 19.0 (18.3-20.0) | 30.5 (27.6-34.0) | 28.8 (25.6-32.1) | 27.9 (26.7-29.3) |
| 5 | standardised | 1498 / 349 | 19.0 (18.3-20.0) | 26.3 (21.7-30.7) | 25.9 (22.4-29.4) | 23.0 (20.6-24.6) |
| 20 | control | 3432 / 1354 | 19.3 (17.8-21.2) | 29.9 (26.1-33.4) | 28.2 (24.1-32.2) | 28.0 (25.9-30.0) |
| 20 | standardised | 3432 / 1354 | 19.3 (17.8-21.2) | 26.5 (23.9-29.5) | 26.3 (24.1-29.5) | 22.0 (19.6-23.6) |

Differences, 3-12 % mean: mean over draws (min to max) [task interval of draw 0] {mean interval bounds; draws whose interval includes 0; draws positive}:

| k | condition | stack-ActProbe | STAC-ActProbe | stack-STAC |
|---|---|---|---|---|
| – | registered | +3.0 [-0.6, +7.5] | +1.2 [-2.2, +7.0] | +1.8 [-0.7, +2.8] |
| 10 | control | +2.5 (+0.2 to +4.0) [-1.1, +7.8] {-1.6, +7.3; 20/20; pos 20} | +0.6 (-1.4 to +2.2) [-3.5, +7.3] {-3.6, +6.1; 20/20; pos 16} | +1.9 (+0.9 to +3.1) [-1.9, +4.3] {-0.5, +3.6; 16/20; pos 20} |
| 10 | standardised | +4.4 (+1.3 to +8.2) [+0.0, +11.6] {-0.3, +9.6; 10/20; pos 20} | +4.3 (+1.5 to +8.8) [-0.2, +10.6] {-0.5, +9.7; 13/20; pos 20} | +0.1 (-1.3 to +2.3) [-1.8, +3.6] {-2.6, +2.7; 20/20; pos 10} |
| 5 | control | +2.7 (+0.6 to +4.7) [-3.2, +7.1] {-1.4, +7.7; 20/20; pos 20} | +0.9 (-1.5 to +2.8) [-4.8, +6.0] {-3.0, +6.5; 20/20; pos 16} | +1.7 (+1.2 to +2.5) [-0.1, +2.8] {-0.2, +3.2; 10/20; pos 20} |
| 5 | standardised | +3.3 (-2.7 to +6.6) [-1.0, +9.1] {-1.0, +9.8; 15/20; pos 18} | +3.0 (-2.1 to +5.9) [-2.2, +7.8] {-1.4, +9.6; 17/20; pos 18} | +0.3 (-2.1 to +3.1) [-0.8, +3.5] {-2.2, +2.9; 20/20; pos 11} |
| 20 | control | +1.9 (-0.6 to +4.8) [-1.3, +7.5] {-1.8, +7.3; 20/20; pos 19} | +0.2 (-3.9 to +4.3) [-2.3, +6.8] {-3.5, +6.4; 20/20; pos 12} | +1.7 (+0.4 to +3.3) [-0.6, +2.4] {-0.9, +3.4; 17/20; pos 20} |
| 20 | standardised | +4.4 (+0.8 to +7.9) [+0.3, +9.1] {+0.1, +9.6; 9/20; pos 20} | +4.2 (+1.1 to +8.0) [+0.1, +9.8] {-0.1, +9.5; 9/20; pos 20} | +0.2 (-1.9 to +1.6) [-3.1, +1.8] {-2.3, +2.5; 20/20; pos 12} |

At 5 % / at 10 % realised loss (mean over draws; draw-0 interval):

| k | condition | stack-ActProbe | STAC-ActProbe | stack-STAC |
|---|---|---|---|---|
| 10 | control | +2.4 [-1.8, +8.5] / +2.5 [-2.0, +8.7] | +1.0 [-3.0, +8.5] / +0.3 [-4.8, +8.5] | +1.4 [-2.3, +3.5] / +2.2 [-2.0, +5.7] |
| 10 | standardised | +5.5 [-0.7, +13.2] / +3.2 [-0.8, +11.6] | +4.7 [-1.2, +12.4] / +3.6 [-1.4, +11.1] | +0.8 [-2.7, +3.8] / -0.4 [-2.8, +4.5] |
| 5 | control | +2.0 [-4.0, +6.9] / +2.8 [-4.2, +8.3] | +0.3 [-5.4, +6.2] / +1.2 [-6.2, +7.1] | +1.7 [-1.1, +2.9] / +1.6 [-0.2, +3.6] |
| 5 | standardised | +4.5 [-2.7, +9.6] / +2.1 [-1.9, +9.9] | +3.7 [-3.9, +8.5] / +2.3 [-3.6, +8.8] | +0.8 [-1.4, +3.7] / -0.2 [-1.4, +4.1] |
| 20 | control | +2.3 [-1.5, +8.8] / +1.4 [-2.9, +7.9] | +1.5 [-2.6, +8.0] / -0.4 [-4.0, +7.7] | +0.8 [-1.3, +3.0] / +1.8 [-1.6, +3.0] |
| 20 | standardised | +4.7 [-0.3, +11.1] / +3.4 [-1.7, +9.8] | +4.3 [-1.1, +11.3] / +3.7 [-1.9, +10.8] | +0.5 [-2.9, +2.9] / -0.2 [-4.1, +2.4] |

Per setting, stack - ActProbe 3-12 % (mean over draws (min to max); draws positive) and levels stack / ActProbe:

- k = 10, control: pi0 -0.8 (-4.2 to +1.6; 5/20) 34.3 / 35.0; OpenVLA +0.8 (-3.0 to +4.7; 14/20) 25.2 / 24.5; GR00T +0.5 (-1.2 to +2.2; 14/20) 35.0 / 34.4; pi0.5-S +5.6 (+2.6 to +7.7; 20/20) 31.7 / 26.1; pi0.5-L +6.3 (-4.1 to +10.8; 19/20) 26.9 / 20.6
- k = 10, standardised: pi0 -1.0 (-10.4 to +5.6; 11/20) 32.0 / 33.0; OpenVLA +5.5 (+0.3 to +12.9; 20/20) 17.1 / 11.7; GR00T +2.7 (-2.0 to +7.1; 17/20) 28.8 / 26.1; pi0.5-S +7.7 (+3.6 to +11.9; 20/20) 28.1 / 20.5; pi0.5-L +7.2 (-2.7 to +25.9; 17/20) 22.2 / 15.0
- k = 5, control: pi0 +0.9 (-2.0 to +2.8; 17/20) 34.8 / 33.9; OpenVLA +0.9 (-1.2 to +4.1; 12/20) 23.6 / 22.7; GR00T +0.4 (-0.5 to +1.6; 14/20) 35.4 / 35.0; pi0.5-S +5.6 (+3.0 to +8.2; 20/20) 32.0 / 26.4; pi0.5-L +5.6 (-8.3 to +16.9; 18/20) 26.9 / 21.3
- k = 5, standardised: pi0 -4.9 (-13.4 to +5.9; 4/20) 32.6 / 37.5; OpenVLA +2.4 (-3.3 to +9.0; 17/20) 17.0 / 14.6; GR00T +0.9 (-7.6 to +8.7; 12/20) 27.3 / 26.5; pi0.5-S +10.0 (+6.5 to +16.4; 20/20) 30.1 / 20.1; pi0.5-L +8.2 (-9.8 to +19.0; 15/20) 24.3 / 16.1
- k = 20, control: pi0 -2.2 (-5.8 to +0.4; 1/20) 34.1 / 36.3; OpenVLA +1.4 (-4.2 to +6.1; 13/20) 23.3 / 21.9; GR00T -0.7 (-2.3 to +1.2; 2/20) 33.9 / 34.6; pi0.5-S +5.9 (+2.4 to +9.3; 20/20) 31.9 / 26.0; pi0.5-L +5.1 (-10.0 to +14.6; 19/20) 26.3 / 21.3
- k = 20, standardised: pi0 -0.2 (-9.4 to +6.5; 11/20) 32.3 / 32.5; OpenVLA +4.9 (-3.8 to +12.7; 17/20) 17.0 / 12.1; GR00T +2.2 (-0.4 to +4.8; 19/20) 29.9 / 27.7; pi0.5-S +8.0 (+4.6 to +11.9; 20/20) 28.5 / 20.5; pi0.5-L +7.3 (-0.9 to +24.3; 19/20) 24.7 / 17.4
- registered: pi0 +1.2 35.8 / 34.6; OpenVLA +0.8 22.0 / 21.2; GR00T -0.1 35.4 / 35.5; pi0.5-S +5.8 34.2 / 28.4; pi0.5-L +7.4 29.1 / 21.7

False-alarm rate on successes at the 15 % target (fpr) / per-task sd (far_sd), mean of settings, mean over draws (fpr range); same-task check = max |run25 standardised - control| over draws, settings, detectors:

| k | condition | stack fpr / far_sd | STAC fpr / far_sd | ActProbe fpr / far_sd | same-task check snapped / exact | cells full k / all-but-5 / pooled | floor hits |
|---|---|---|---|---|---|---|---|
| – | registered | 16.9 / 17.3 | 14.0 / 16.2 | 19.9 / 29.6 | – | – | – |
| 10 | control | 16.1 (15.0-17.4) / 17.9 | 13.4 (11.9-14.9) / 16.6 | 15.0 (14.4-16.0) / 23.2 | – | 210 / 174 / 17 | – |
| 10 | standardised | 12.1 (9.5-15.9) / 14.8 | 13.6 (10.2-18.4) / 15.3 | 11.7 (9.0-15.2) / 17.9 | 1.14e-01 / 0.00e+00 | 210 / 174 / 17 | 0 |
| 5 | control | 16.6 (14.9-17.9) / 17.3 | 13.8 (12.3-15.9) / 16.3 | 18.8 (18.1-19.5) / 28.2 | – | 340 / 44 / 17 | – |
| 5 | standardised | 14.8 (9.2-19.3) / 16.7 | 16.4 (11.8-22.2) / 17.1 | 12.2 (7.1-15.8) / 18.1 | 7.80e-02 / 0.00e+00 | 340 / 44 / 17 | 0 |
| 20 | control | 15.9 (14.7-17.3) / 19.4 | 12.8 (11.4-14.8) / 17.8 | 16.4 (15.7-17.2) / 23.9 | – | 154 / 230 / 17 | – |
| 20 | standardised | 10.4 (7.7-13.2) / 13.4 | 11.9 (8.8-17.5) / 14.0 | 9.9 (6.8-13.0) / 13.9 | 1.36e-01 / 0.00e+00 | 154 / 230 / 17 | 0 |

Cells by rule per setting (and role), removed episodes val / test, evaluated episodes val / test (summed over folds; draw 0; the total removed is the same in every draw: k = 10: True, k = 5: True, k = 20: True):

- k = 10: pi0 test|full k 9, test|pooled 1, val|all-but-5 24, val|full k 12, val|pooled 4 (of 50; calibrated per task 90 %); removed 268 / 90; evaluated 364 / 410; OpenVLA test|all-but-5 1, test|full k 9, val|all-but-5 36, val|pooled 4 (of 50; calibrated per task 92 %); removed 164 / 98; evaluated 468 / 402; GR00T test|full k 22, val|all-but-5 10, val|full k 100 (of 132; calibrated per task 100 %); removed 1055 / 220; evaluated 5640 / 4170; pi0.5-S test|full k 24, val|all-but-5 90, val|full k 30 (of 144; calibrated per task 100 %); removed 935 / 240; evaluated 970 / 957; pi0.5-L test|all-but-5 1, test|full k 4, val|all-but-5 12, val|pooled 8 (of 25; calibrated per task 68 %); removed 60 / 44; evaluated 260 / 206
- k = 5: pi0 test|full k 9, test|pooled 1, val|all-but-5 4, val|full k 32, val|pooled 4 (of 50; calibrated per task 90 %); removed 176 / 45; evaluated 456 / 455; OpenVLA test|full k 10, val|all-but-5 20, val|full k 16, val|pooled 4 (of 50; calibrated per task 92 %); removed 140 / 50; evaluated 492 / 450; GR00T test|full k 22, val|full k 110 (of 132; calibrated per task 100 %); removed 550 / 110; evaluated 6145 / 4280; pi0.5-S test|full k 24, val|all-but-5 15, val|full k 105 (of 144; calibrated per task 100 %); removed 580 / 120; evaluated 1325 / 1077; pi0.5-L test|all-but-5 1, test|full k 4, val|all-but-5 4, val|full k 8, val|pooled 8 (of 25; calibrated per task 68 %); removed 52 / 24; evaluated 268 / 226
- k = 20: pi0 test|full k 9, test|pooled 1, val|all-but-5 36, val|pooled 4 (of 50; calibrated per task 90 %); removed 268 / 180; evaluated 364 / 320; OpenVLA test|all-but-5 3, test|full k 7, val|all-but-5 36, val|pooled 4 (of 50; calibrated per task 92 %); removed 164 / 180; evaluated 468 / 320; GR00T test|full k 22, val|all-but-5 20, val|full k 90 (of 132; calibrated per task 100 %); removed 2005 / 440; evaluated 4690 / 3950; pi0.5-S test|all-but-5 1, test|full k 23, val|all-but-5 120 (of 144; calibrated per task 100 %); removed 935 / 479; evaluated 970 / 718; pi0.5-L test|all-but-5 2, test|full k 3, val|all-but-5 12, val|pooled 8 (of 25; calibrated per task 68 %); removed 60 / 75; evaluated 260 / 175

Cells under the pooled rule (k = 10; the same at every k of this table where listed in the json): pi0: unseen_0|test|task_8, unseen_1|val|task_8, unseen_2|val|task_8, unseen_3|val|task_8, unseen_4|val|task_8; OpenVLA: unseen_1|val|task_8, unseen_2|val|task_8, unseen_3|val|task_8, unseen_4|val|task_8; pi0.5-L: unseen_0|val|MicrowaveThawing, unseen_0|val|PrepareCoffee, unseen_1|val|PrepareCoffee, unseen_2|val|MicrowaveThawing, unseen_2|val|PrepareCoffee, unseen_3|val|MicrowaveThawing, unseen_3|val|PrepareCoffee, unseen_4|val|MicrowaveThawing

Level change against the control of the same draw (standardised - control), mean over draws (min-max): k = 10: stack evidence -4.9 (-8.9 to -2.8), STAC-Single -3.2 (-6.0 to -0.2), ActProbe (seed mean) -6.9 (-9.7 to -3.6); k = 5: stack evidence -4.3 (-9.2 to +0.1), STAC-Single -2.9 (-6.9 to -0.0), ActProbe (seed mean) -4.9 (-7.5 to -2.7); k = 20: stack evidence -3.4 (-5.9 to +1.2), STAC-Single -2.0 (-4.5 to +3.5), ActProbe (seed mean) -6.0 (-8.5 to -2.2)

## Q50 as written: seen protocol, GR00T only (information)

Settings: GR00T. Frontier levels (3-12 % mean), mean over draws (min-max):

| k | condition | removed val / test (mean over draws) | gate + timer | stack evidence | STAC-Single | ActProbe (seed mean) |
|---|---|---|---|---|---|---|
| – | registered | 0 / 0 | 41.2 | 45.9 | 43.7 | 48.6 |
| 10 | control | 837 / 999 | 42.4 (40.3-44.3) | 45.1 (41.9-47.2) | 42.9 (38.4-44.9) | 50.5 (49.1-52.9) |
| 10 | standardised | 837 / 999 | 42.4 (40.3-44.3) | 41.8 (39.0-43.4) | 41.8 (38.3-44.0) | 42.1 (40.2-44.3) |

Differences, 3-12 % mean: mean over draws (min to max) [task interval of draw 0] {mean interval bounds; draws whose interval includes 0; draws positive}:

| k | condition | stack-ActProbe | STAC-ActProbe | stack-STAC |
|---|---|---|---|---|
| – | registered | -2.6 [-6.0, +0.2] | -4.8 [-9.9, -2.4] | +2.2 [+0.5, +5.8] |
| 10 | control | -5.4 (-7.4 to -3.9) [-9.4, +0.0] {-8.9, -0.3; 9/20; pos 0} | -7.6 (-10.8 to -5.2) [-13.2, -3.4] {-12.7, -3.1; 0/20; pos 0} | +2.2 (-0.3 to +4.3) [-0.1, +6.9] {-0.5, +7.1; 20/20; pos 19} |
| 10 | standardised | -0.4 (-2.2 to +1.4) [-1.6, +4.4] {-2.6, +4.7; 20/20; pos 8} | -0.3 (-2.0 to +1.7) [-2.0, +3.3] {-2.9, +2.9; 20/20; pos 7} | -0.1 (-2.5 to +2.5) [-1.8, +2.9] {-2.3, +4.0; 20/20; pos 9} |

At 5 % / at 10 % realised loss (mean over draws; draw-0 interval):

| k | condition | stack-ActProbe | STAC-ActProbe | stack-STAC |
|---|---|---|---|---|
| 10 | control | -5.1 [-11.1, +1.2] / -6.5 [-10.4, +1.2] | -8.1 [-16.3, -1.8] / -8.0 [-15.1, -1.1] | +2.9 [-1.8, +10.0] / +1.6 [-3.7, +10.1] |
| 10 | standardised | +0.1 [-2.7, +8.0] / -1.3 [-6.4, +9.3] | +0.5 [-3.3, +6.9] / -0.1 [-8.8, +7.8] | -0.3 [-4.0, +5.7] / -1.2 [-6.2, +9.0] |

False-alarm rate on successes at the 15 % target (fpr) / per-task sd (far_sd), mean of settings, mean over draws (fpr range); same-task check = max |run25 standardised - control| over draws, settings, detectors:

| k | condition | stack fpr / far_sd | STAC fpr / far_sd | ActProbe fpr / far_sd | same-task check snapped / exact | cells full k / all-but-5 / pooled | floor hits |
|---|---|---|---|---|---|---|---|
| – | registered | 14.8 / 12.4 | 14.5 / 21.7 | 15.8 / 36.0 | – | – | – |
| 10 | control | 13.4 (12.1-15.1) / 12.9 | 13.5 (12.0-14.7) / 22.5 | 10.6 (9.4-11.4) / 35.2 | – | 150 / 60 / 10 | – |
| 10 | standardised | 15.1 (9.3-19.7) / 12.7 | 14.6 (11.9-18.7) / 12.4 | 11.2 (7.7-14.0) / 10.8 | 2.21e-03 / 0.00e+00 | 150 / 60 / 10 | 0 |

Cells by rule per setting (and role), removed episodes val / test, evaluated episodes val / test (summed over folds; draw 0; the total removed is the same in every draw: k = 10: True):

- k = 10: GR00T test|all-but-5 20, test|full k 90, val|all-but-5 40, val|full k 60, val|pooled 10 (of 220; calibrated per task 95 %); removed 837 / 999; evaluated 1798 / 3391

Cells under the pooled rule (k = 10; the same at every k of this table where listed in the json): GR00T: seen_0|val|PnPCounterToMicrowave, seen_0|val|PnPMicrowaveToCounter, seen_1|val|PnPCounterToMicrowave, seen_1|val|PnPMicrowaveToCounter, seen_2|val|PnPCounterToMicrowave, seen_2|val|PnPMicrowaveToCounter, seen_3|val|PnPCounterToMicrowave, seen_3|val|PnPMicrowaveToCounter, seen_4|val|PnPCounterToMicrowave, seen_4|val|PnPMicrowaveToCounter

Level change against the control of the same draw (standardised - control), mean over draws (min-max): k = 10: stack evidence -3.3 (-6.5 to -1.0), STAC-Single -1.1 (-2.9 to +0.8), ActProbe (seed mean) -8.3 (-10.7 to -6.2)

## Leave-one-out standardisation (Q50b (g) on seen folds; unseen = information only), nothing removed

### seen (cell = setting, fold, task (val + test))

| row | registered | leave-one-out | pi0 reg / loo | OpenVLA reg / loo | GR00T reg / loo | pi0.5-S reg / loo | pi0.5-L reg / loo |
|---|---|---|---|---|---|---|---|
| gate + timer | 37.5 | 37.5 | 56.9 / 56.9 | 24.6 / 24.6 | 41.2 / 41.2 | 37.3 / 37.3 | 27.7 / 27.7 |
| stack evidence | 42.5 | 38.6 | 58.9 / 55.0 | 37.9 / 27.9 | 45.9 / 43.3 | 42.2 / 39.2 | 27.3 / 27.8 |
| STAC-Single | 39.3 | 38.0 | 58.9 / 55.0 | 22.8 / 25.8 | 43.7 / 42.2 | 42.2 / 39.0 | 29.0 / 27.9 |
| ActProbe (seed mean) | 41.0 | 37.2 | 57.3 / 55.4 | 29.4 / 24.4 | 48.6 / 41.3 | 42.2 / 37.0 | 27.6 / 27.7 |

| difference | registered 3-12 % | leave-one-out 3-12 % | at 5 % / 10 % (loo) | per setting (loo) |
|---|---|---|---|---|
| stack-ActProbe | +1.5 [-0.8, +4.4] | +1.5 [+0.9, +6.6] | +0.9 [-0.0, +6.5] / +2.1 [+0.5, +7.2] | pi0 -0.4 [-2.9, +7.9]; OpenVLA +3.5 [-0.7, +15.1]; GR00T +1.9 [+0.4, +6.5]; pi0.5-S +2.3 [+0.1, +9.0]; pi0.5-L +0.0 [-1.2, +14.8] |
| STAC-ActProbe | -1.6 [-4.5, +1.4] | +0.8 [+0.6, +8.1] | +0.4 [-0.1, +8.6] / +1.6 [+0.1, +8.3] | pi0 -0.4 [-2.7, +9.2]; OpenVLA +1.4 [-1.9, +12.2]; GR00T +0.9 [-0.0, +3.8]; pi0.5-S +2.1 [-0.0, +9.0]; pi0.5-L +0.2 [-0.0, +26.8] |
| stack-STAC | +3.1 [+0.5, +6.1] | +0.6 [-2.4, +2.0] | +0.5 [-3.1, +2.2] / +0.5 [-2.4, +2.5] | pi0 -0.0 [-2.5, +0.9]; OpenVLA +2.1 [-4.9, +8.5]; GR00T +1.0 [-0.1, +4.1]; pi0.5-S +0.2 [-0.9, +1.1]; pi0.5-L -0.2 [-13.5, +1.7] |

fpr / far_sd (mean of settings), registered -> leave-one-out: stack 14.2 / 11.8 -> 13.5 / 8.1; STAC 12.1 / 13.6 -> 12.5 / 8.9; ActProbe 14.9 / 31.3 -> 13.9 / 12.8. Same-task AUROC change (max |loo - registered|; leave-one-out is not one affine map per task, so it can move): snapped 4.13, exact 4.15; run25 registered -> loo (mean of settings): stack 70.7 -> 70.9; STAC 65.1 -> 65.7; ActProbe 64.4 -> 65.4. Episodes on the fallback (fewer than 2 other successes in the cell): pi0 79, OpenVLA 0, GR00T 0, pi0.5-S 0, pi0.5-L 2; floor hits 0.

### unseen (cell = setting, fold, role, task)

| row | registered | leave-one-out | pi0 reg / loo | OpenVLA reg / loo | GR00T reg / loo | pi0.5-S reg / loo | pi0.5-L reg / loo |
|---|---|---|---|---|---|---|---|
| gate + timer | 19.1 | 19.1 | 30.6 / 30.6 | 14.0 / 14.0 | 26.0 / 26.0 | 10.2 / 10.2 | 14.8 / 14.8 |
| stack evidence | 31.3 | 29.8 | 35.8 / 34.7 | 22.0 / 19.2 | 35.4 / 34.8 | 34.2 / 30.6 | 29.1 / 29.8 |
| STAC-Single | 29.5 | 29.4 | 34.8 / 34.7 | 16.3 / 19.0 | 33.8 / 33.2 | 34.5 / 30.2 | 27.9 / 30.1 |
| ActProbe (seed mean) | 28.3 | 21.8 | 34.6 / 31.6 | 21.2 / 13.3 | 35.5 / 25.8 | 28.4 / 23.2 | 21.7 / 14.8 |

| difference | registered 3-12 % | leave-one-out 3-12 % | at 5 % / 10 % (loo) | per setting (loo) |
|---|---|---|---|---|
| stack-ActProbe | +3.0 [-0.6, +7.5] | +8.1 [+4.1, +13.5] | +8.7 [+2.9, +15.3] / +6.4 [+3.1, +15.0] | pi0 +3.1 [-0.3, +9.4]; OpenVLA +5.9 [-0.9, +11.6]; GR00T +8.9 [+1.1, +21.0]; pi0.5-S +7.4 [+0.9, +21.0]; pi0.5-L +15.0 [+0.0, +37.3] |
| STAC-ActProbe | +1.2 [-2.2, +7.0] | +7.7 [+3.4, +13.0] | +8.5 [+2.2, +14.9] / +6.1 [+2.5, +14.8] | pi0 +3.1 [-0.9, +9.0]; OpenVLA +5.6 [-0.3, +12.7]; GR00T +7.4 [-0.1, +19.1]; pi0.5-S +7.1 [+0.4, +20.8]; pi0.5-L +15.2 [-0.4, +36.1] |
| stack-STAC | +1.8 [-0.7, +2.8] | +0.4 [-1.3, +2.9] | +0.2 [-2.1, +3.6] / +0.3 [-2.1, +3.5] | pi0 +0.0 [-0.6, +1.8]; OpenVLA +0.3 [-6.3, +5.1]; GR00T +1.5 [-0.4, +3.6]; pi0.5-S +0.4 [-2.5, +3.1]; pi0.5-L -0.2 [-6.2, +13.1] |

fpr / far_sd (mean of settings), registered -> leave-one-out: stack 16.9 / 17.3 -> 10.8 / 10.2; STAC 14.0 / 16.2 -> 11.2 / 10.1; ActProbe 19.9 / 29.6 -> 10.7 / 12.2. Same-task AUROC change (max |loo - registered|; leave-one-out is not one affine map per task, so it can move): snapped 2.88, exact 2.87; run25 registered -> loo (mean of settings): stack 68.1 -> 68.1; STAC 65.2 -> 65.2; ActProbe 64.4 -> 65.3. Episodes on the fallback (fewer than 2 other successes in the cell): pi0 64, OpenVLA 0, GR00T 0, pi0.5-S 0, pi0.5-L 0; floor hits 0.

## Caveats

- Few-shot protocol using outcome labels: the calibration successes of a task come from that task's own validation / test episodes of the fold (k known successes of every task are needed before monitoring).
- Post hoc on test folds evaluated once (Q50 registered 02:37, Q50b 02:47, both before any standardised number).
- Episodes per task and role: seen val 5-7 (GR00T 23-24), seen test 9-10 (GR00T 38-41), unseen val 15-16 (GR00T 59-61), unseen test 48-50 (GR00T 193-201). Too few successes per task for k = 10 or 20 under the per-role cell: every seen setting except GR00T (and GR00T at k = 20); unseen validation cells at k = 10 below k + 5 successes: pi0 28 / 40, OpenVLA 40 / 40, GR00T 10 / 110, pi0.5-S 90 / 120, pi0.5-L 20 / 20. Under the pooled Q50b cell the shares are in the Q50b section.
- Removal: on seen folds the removed calibration successes come out of the small validation part (where the threshold and the rule parameters are chosen) and of the test part; compare standardised rows with the control of the same draw.
- Frontiers do not always cover 3-12 % in small settings (held flat beyond the largest realised loss); draw-0 coverage per setting, row and condition is in the json.
- Task-level intervals of the frontier differences are percentile intervals of the whole procedure re-run per bootstrap draw (selection repeated); they need not be centred on the point estimate (e.g. leave-one-out seen, stack - ActProbe +1.5 with [+0.9, +6.6]).
- One pi0 / OpenVLA task (task_8; 0-1 successes per fold and role) and two pi0.5-L tasks are never calibrated per task (pooled rule; listed in each section); on leave-one-out seen 79 pi0 episodes use the fallback.
- Draws: the Q50 stream runs over all Q50 cells of both protocols, so the unseen draws of Q50 do not depend on the seen rule; Q50b has its own stream.
- The planned-analysis note of Q50 quoted the Table-1 frontier (Q43) as the unstandardised reference; the coordinator corrected it in the outcome column (commit c8eb8b1); the registered reference used here is the ec64ef7 run (Step 2).
