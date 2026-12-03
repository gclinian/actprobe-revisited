# Panel bootstrap of the round-7 test evaluation with independent draws per suite ([exp-Boot])

Written 2026-11-21 08:08 by `scripts/boot_report.py` from `scratch/boot/runs.pkl` (`scripts/boot_run.py`, run 2026-11-21 07:59:07). Source of the registered numbers: `results/method_own/eval/RESULT.json` (token 928f258), view 'all', four-suite means unless stated. No model was scored or fitted; the scores are the saved ones (`results/method_own/eval/scores/`, the J7 seed score files the evaluation loads, the rep_probes cache). The only fit is the registered 2-parameter Platt + task-prior calibration (`e3_eval.with_prior`) on the saved val scores, which the prior quantities need (prior scores are not saved); it reproduces the file exactly (below).

**Method.** `scripts/boot_run.py` calls the library function `e3_eval.panel()` (import only; `main()` not run) with `metrics.Boot` replaced by a subclass that changes only the draws of a single-suite cell:

- *coupled* = registered: `rep_common.boot_weights(gt, 2000, 20261118)` in every suite cell. Every suite cell has 10 tasks x 50 scenes, so the four suites get identical task draws and identical scene draws (fingerprints: task draws identical across suites = True, scene draws identical = True).
- *independent (2,000 draws)* = the column used below: suite i > 0 takes the registered 2,000 draws in an independent random order (permutation seed 20261121 + i; LIBERO-10 keeps the identity). Each suite's own draws, and so every per-suite interval, are exactly the registered ones; the four-suite mean now combines draws of different indices, i.e. tasks (scenes) resampled within each suite independently. Within a suite all rows share the draw (paired differences); seed-mean rows average the three seeds' statistic inside each draw (the registered code path). Fingerprints: identical across suites = False (task), False (scene).
- *independent, 20 x 2,000 fresh draws*: `boot_weights(gt, 2000, 20761121 + 1000 r + i)` for run r and suite i; reported as mean of the 20 runs' ends and the sd of one run's end (= Monte-Carlo sd of a 2,000-draw end, applies to the 2,000-draw column too).
- The all40 cell (not used by any four-suite mean) and the frontier are untouched. Frontier intervals already draw per suite (seed BOOT_SEED + 7 + suite index) and are copied from the file unchanged.

## Zero inclusion: where it differs between the registered and the independent-draw interval

Over all 1744 four-suite intervals (levels and differences of every row, seen and unseen): 53 change zero inclusion under the 2,000-draw independent interval (8 of them tabulated in e3c_report.md), 59 under the 20 x 2,000 mean (12 tabulated).

Column 'end at 0 / sd': the independent end nearest to zero (20-run mean) divided by its Monte-Carlo sd; |value| < 2 means a single 2,000-draw run can land on either side of zero.

**Tabulated in e3c_report.md (§5.11 rows marked)**

| protocol | quantity | level | point | registered | independent 2,000 | 20 x 2,000 mean (MC sd) | changes (2,000 / 20-run mean) | end at 0 / sd |
|---|---|---|---|---|---|---|---|---|
| seen | same-task q.25: all_gbt − SAFE-MLP (ens) | task | +4.76 | [+0.49, +8.49] | [-0.24, +8.88] | [-0.22 (0.15), +9.04 (0.15)] | yes / yes | -1.5 |
| seen | pooled row with prior vs ref raw: all_stack − ActProbe (ens) | scene | +0.97 | [+0.02, +2.00] | [-0.06, +2.08] | [-0.05 (0.04), +2.02 (0.03)] | yes / yes | -1.4 |
| seen | pooled row with prior vs ref raw: all_stack − ActProbe (ens) | task | +0.97 | [+0.14, +2.23] | [-0.05, +2.50] | [-0.06 (0.03), +2.39 (0.06)] | yes / yes | -1.8 |
| seen | pooled row with prior vs ref raw: all_stack − SAFE-MLP (ens) | task | +3.69 | [-0.20, +6.90] | [+0.16, +7.16] | [+0.10 (0.07), +7.23 (0.08)] | yes / yes | +1.3 |
| seen | same-task q.50: ActProbe (seed mean) − STAC-Single | task | -2.16 | [-5.95, +0.05] | [-5.30, -0.24] | [-5.37 (0.12), -0.18 (0.06)] | yes / yes | -3.1 |
| unseen | same-task q.50: all_gbt − SAFE-LSTM (ens) | task | +6.90 | [+0.69, +10.11] | [-0.13, +10.03] | [-0.20 (0.40), +10.03 (0.09)] | yes / yes | -0.5 |
| unseen | same-task q.25: all_stack − ActProbe (ens) | task | +2.37 | [+0.02, +5.03] | [-0.54, +5.09] | [-0.54 (0.11), +5.16 (0.11)] | yes / yes | -5.0 |
| unseen | same-task q.50: all_stack − ActProbe (seed mean) | task | +2.54 | [-0.04, +7.10] | [+0.24, +6.39] | [+0.20 (0.06), +6.34 (0.15)] | yes / yes | +3.5 |
| seen | same-task q.50: all_gbt − SAFE-MLP (ens) | task | +5.16 | [+0.46, +11.02] | [+0.38, +10.51] | [-0.23 (0.20), +10.72 (0.18)] | no / yes | -1.1 |
| seen | same-task q.25: ActProbe (seed mean) − STAC-Single | task | -2.13 | [-3.81, -0.64] | [-3.98, -0.09] | [-3.92 (0.06), +0.03 (0.06)] | no / yes | +0.5 |
| unseen | same-task q.50: all_stack − ActProbe (ens) | scene | +2.40 | [-0.00, +5.21] | [-0.00, +5.33] | [+0.06 (0.06), +5.21 (0.13)] | no / yes | +0.9 |
| unseen | same-task q.50: all_stack − SAFE-LSTM (ens) | task | +7.12 | [+1.00, +10.30] | [+0.03, +10.30] | [-0.12 (0.44), +10.27 (0.08)] | no / yes | -0.3 |

**Not tabulated in e3c_report.md (single seeds, lookup table, baseline against baseline, reversed pairs)**

| protocol | quantity | level | point | registered | independent 2,000 | 20 x 2,000 mean (MC sd) | changes (2,000 / 20-run mean) | end at 0 / sd |
|---|---|---|---|---|---|---|---|---|
| seen | same-task q.50: STAC-Single − ActProbe (seed mean) | task | +2.16 | [-0.05, +5.95] | [+0.24, +5.30] | [+0.18 (0.06), +5.37 (0.12)] | yes / yes | +3.1 |
| seen | pooled raw: lookup table − SAFE-LSTM (seed mean) | scene | -2.43 | [-4.64, -0.06] | [-4.67, +0.06] | [-4.73 (0.06), -0.09 (0.07)] | yes / no | -1.3 |
| seen | pooled raw: lookup table − SAFE-LSTM (seed mean) | task | -2.43 | [-4.55, -0.14] | [-4.81, +0.16] | [-4.82 (0.07), +0.22 (0.09)] | yes / yes | +2.6 |
| seen | pooled row with prior vs ref raw: lookup table − SAFE-LSTM (seed mean) | scene | -2.43 | [-4.64, -0.06] | [-4.67, +0.06] | [-4.73 (0.06), -0.09 (0.07)] | yes / no | -1.3 |
| seen | pooled row with prior vs ref raw: lookup table − SAFE-LSTM (seed mean) | task | -2.43 | [-4.55, -0.14] | [-4.81, +0.16] | [-4.82 (0.07), +0.22 (0.09)] | yes / yes | +2.6 |
| seen | pooled raw: ActProbe (ens) − SAFE-MLP (ens) | scene | +2.72 | [+0.01, +5.60] | [-0.04, +5.53] | [+0.01 (0.06), +5.46 (0.09)] | yes / no | +0.2 |
| seen | pooled raw: ActProbe (ens) − SAFE-MLP (seed mean) | task | +3.58 | [-0.70, +7.08] | [+0.08, +6.68] | [+0.15 (0.11), +6.80 (0.10)] | yes / yes | +1.4 |
| seen | pooled row with prior vs ref raw: ActProbe (ens) − SAFE-MLP (seed mean) | task | +3.48 | [-0.64, +6.76] | [+0.12, +6.67] | [-0.01 (0.13), +6.75 (0.10)] | yes / no | -0.0 |
| seen | same-task q.50: ActProbe (ens) − SAFE-LSTM (ens) | task | +6.97 | [+0.14, +12.13] | [-0.12, +11.66] | [-0.23 (0.32), +11.77 (0.14)] | yes / yes | -0.7 |
| seen | same-task q.50: actprobe_seed0 − STAC-Single | task | -2.57 | [-6.79, +0.11] | [-6.00, -0.21] | [-5.98 (0.11), -0.29 (0.09)] | yes / yes | -3.2 |
| seen | pooled raw: SAFE-MLP (ens) − ActProbe (ens) | scene | -2.72 | [-5.60, -0.01] | [-5.53, +0.04] | [-5.46 (0.09), -0.01 (0.06)] | yes / no | -0.2 |
| seen | same-task q.25: SAFE-MLP (ens) − SAFE-LSTM (ens) | scene | +3.77 | [+0.24, +7.68] | [-0.02, +7.70] | [+0.07 (0.13), +7.59 (0.08)] | yes / no | +0.5 |
| seen | same-task q.25: safe_mlp_seed0 − STAC-Single | task | -4.49 | [-7.81, -0.12] | [-8.58, +0.28] | [-8.65 (0.14), +0.12 (0.13)] | yes / yes | +0.9 |
| seen | same-task q.50: SAFE-LSTM (ens) − ActProbe (ens) | task | -6.97 | [-12.13, -0.14] | [-11.66, +0.12] | [-11.77 (0.14), +0.23 (0.32)] | yes / yes | +0.7 |
| seen | same-task q.25: SAFE-LSTM (ens) − SAFE-MLP (ens) | scene | -3.77 | [-7.68, -0.24] | [-7.70, +0.02] | [-7.59 (0.08), -0.07 (0.13)] | yes / no | -0.5 |
| seen | same-task q.25: SAFE-LSTM (ens) − SAFE-MLP (seed mean) | task | -2.74 | [-5.21, -0.67] | [-6.24, +0.13] | [-6.25 (0.09), +0.19 (0.07)] | yes / yes | +2.6 |
| seen | same-task q.50: SAFE-LSTM (ens) − SAFE-LSTM (seed mean) | task | +1.09 | [+0.08, +2.80] | [-0.37, +3.15] | [-0.35 (0.04), +3.15 (0.13)] | yes / yes | -8.8 |
| seen | pooled raw: SAFE-MLP (seed mean) − ActProbe (ens) | task | -3.58 | [-7.08, +0.70] | [-6.68, -0.08] | [-6.80 (0.10), -0.15 (0.11)] | yes / yes | -1.4 |
| seen | same-task q.25: SAFE-MLP (seed mean) − SAFE-LSTM (ens) | task | +2.74 | [+0.67, +5.21] | [-0.13, +6.24] | [-0.19 (0.07), +6.25 (0.09)] | yes / yes | -2.6 |
| seen | same-task q.50: SAFE-LSTM (seed mean) − SAFE-LSTM (ens) | task | -1.09 | [-2.80, -0.08] | [-3.15, +0.37] | [-3.15 (0.13), +0.35 (0.04)] | yes / yes | +8.8 |
| unseen | pooled raw: ActProbe (ens) − SAFE-MLP (seed mean) | task | +5.84 | [+0.94, +12.73] | [-1.79, +13.24] | [-1.59 (0.18), +13.58 (0.20)] | yes / yes | -8.6 |
| unseen | pooled both with prior: ActProbe (ens) − SAFE-MLP (seed mean) | task | +5.84 | [+0.94, +12.73] | [-1.78, +13.24] | [-1.58 (0.18), +13.58 (0.21)] | yes / yes | -8.6 |
| unseen | pooled row with prior vs ref raw: ActProbe (ens) − SAFE-MLP (seed mean) | task | +5.84 | [+0.94, +12.73] | [-1.79, +13.24] | [-1.59 (0.18), +13.58 (0.20)] | yes / yes | -8.6 |
| unseen | same-task q.25: actprobe_seed0 − STAC-Single | task | -2.75 | [-6.09, -0.12] | [-5.53, +0.16] | [-5.67 (0.10), +0.16 (0.11)] | yes / yes | +1.5 |
| unseen | same-task q.50: actprobe_seed1 − STAC-Single | scene | -2.40 | [-5.39, +0.12] | [-5.33, -0.00] | [-5.24 (0.10), +0.02 (0.06)] | yes / no | +0.4 |
| unseen | same-task q.50: actprobe_seed1 − STAC-Single | task | -2.40 | [-6.53, -0.05] | [-5.80, +0.15] | [-5.77 (0.16), +0.10 (0.06)] | yes / yes | +1.5 |
| unseen | same-task q.50: actprobe_seed2 − STAC-Single | task | -2.98 | [-6.66, -0.36] | [-6.22, +0.08] | [-6.45 (0.15), +0.31 (0.15)] | yes / yes | +2.1 |
| unseen | pooled raw: SAFE-MLP (ens) − SAFE-MLP (seed mean) | task | +1.91 | [-0.23, +3.50] | [+0.38, +3.04] | [+0.48 (0.03), +3.08 (0.04)] | yes / yes | +14.9 |
| unseen | pooled both with prior: SAFE-MLP (ens) − SAFE-MLP (seed mean) | task | +1.91 | [-0.23, +3.50] | [+0.39, +3.05] | [+0.48 (0.03), +3.08 (0.04)] | yes / yes | +14.5 |
| unseen | pooled row with prior vs ref raw: SAFE-MLP (ens) − SAFE-MLP (seed mean) | task | +1.91 | [-0.23, +3.50] | [+0.38, +3.04] | [+0.48 (0.03), +3.08 (0.04)] | yes / yes | +14.9 |
| unseen | same-task q.50: safe_lstm_seed0 − STAC-Single | task | -7.90 | [-11.03, -0.25] | [-11.31, +0.84] | [-11.22 (0.09), +0.42 (0.58)] | yes / yes | +0.7 |
| unseen | pooled raw: ActProbe (seed mean) − SAFE-MLP (seed mean) | task | +5.80 | [+1.35, +11.81] | [-1.26, +13.05] | [-1.30 (0.20), +13.26 (0.20)] | yes / yes | -6.7 |
| unseen | pooled both with prior: ActProbe (seed mean) − SAFE-MLP (seed mean) | task | +5.80 | [+1.36, +11.82] | [-1.26, +13.05] | [-1.30 (0.20), +13.26 (0.20)] | yes / yes | -6.6 |
| unseen | pooled row with prior vs ref raw: ActProbe (seed mean) − SAFE-MLP (seed mean) | task | +5.80 | [+1.35, +11.81] | [-1.26, +13.05] | [-1.30 (0.20), +13.26 (0.20)] | yes / yes | -6.7 |
| unseen | pooled raw: SAFE-MLP (seed mean) − ActProbe (ens) | task | -5.84 | [-12.73, -0.94] | [-13.24, +1.79] | [-13.58 (0.20), +1.59 (0.18)] | yes / yes | +8.6 |
| unseen | pooled both with prior: SAFE-MLP (seed mean) − ActProbe (ens) | task | -5.84 | [-12.73, -0.94] | [-13.24, +1.78] | [-13.58 (0.21), +1.58 (0.18)] | yes / yes | +8.6 |
| unseen | pooled row with prior vs ref raw: SAFE-MLP (seed mean) − ActProbe (ens) | task | -5.84 | [-12.73, -0.94] | [-13.24, +1.78] | [-13.58 (0.21), +1.58 (0.18)] | yes / yes | +8.6 |
| unseen | pooled raw: SAFE-MLP (seed mean) − ActProbe (seed mean) | task | -5.80 | [-11.81, -1.35] | [-13.05, +1.26] | [-13.26 (0.20), +1.30 (0.20)] | yes / yes | +6.7 |
| unseen | pooled both with prior: SAFE-MLP (seed mean) − ActProbe (seed mean) | task | -5.80 | [-11.82, -1.36] | [-13.05, +1.26] | [-13.26 (0.20), +1.30 (0.20)] | yes / yes | +6.6 |
| unseen | pooled row with prior vs ref raw: SAFE-MLP (seed mean) − ActProbe (seed mean) | task | -5.80 | [-11.82, -1.36] | [-13.05, +1.26] | [-13.26 (0.20), +1.30 (0.20)] | yes / yes | +6.6 |
| unseen | pooled raw: SAFE-MLP (seed mean) − SAFE-MLP (ens) | task | -1.91 | [-3.50, +0.23] | [-3.04, -0.38] | [-3.08 (0.04), -0.48 (0.03)] | yes / yes | -14.9 |
| unseen | pooled both with prior: SAFE-MLP (seed mean) − SAFE-MLP (ens) | task | -1.91 | [-3.50, +0.23] | [-3.05, -0.39] | [-3.08 (0.04), -0.48 (0.03)] | yes / yes | -14.5 |
| unseen | pooled row with prior vs ref raw: SAFE-MLP (seed mean) − SAFE-MLP (ens) | task | -1.91 | [-3.50, +0.23] | [-3.05, -0.39] | [-3.08 (0.04), -0.48 (0.03)] | yes / yes | -14.5 |
| unseen | same-task q.25: SAFE-MLP (seed mean) − SAFE-LSTM (seed mean) | task | +3.66 | [-0.08, +6.73] | [+0.08, +6.90] | [+0.02 (0.11), +6.91 (0.12)] | yes / yes | +0.2 |
| unseen | same-task q.25: SAFE-LSTM (seed mean) − SAFE-MLP (seed mean) | task | -3.66 | [-6.73, +0.08] | [-6.90, -0.08] | [-6.91 (0.12), -0.02 (0.11)] | yes / yes | -0.2 |
| seen | same-task q.25: STAC-Single − ActProbe (seed mean) | task | +2.13 | [+0.64, +3.81] | [+0.09, +3.98] | [-0.03 (0.06), +3.92 (0.06)] | no / yes | -0.5 |
| seen | pooled raw: all_gbt − SAFE-LSTM (seed mean) | task | +4.95 | [-0.31, +9.03] | [-0.07, +9.25] | [+0.12 (0.18), +9.22 (0.11)] | no / yes | +0.7 |
| unseen | pooled raw: STAC-Single − SAFE-MLP (ens) | task | +8.09 | [-0.30, +13.96] | [-0.15, +15.69] | [+0.07 (0.14), +15.64 (0.26)] | no / yes | +0.5 |
| unseen | pooled both with prior: STAC-Single − SAFE-MLP (ens) | task | +8.09 | [-0.30, +13.96] | [-0.15, +15.69] | [+0.07 (0.14), +15.64 (0.26)] | no / yes | +0.5 |
| unseen | pooled row with prior vs ref raw: STAC-Single − SAFE-MLP (ens) | task | +8.09 | [-0.30, +13.96] | [-0.15, +15.69] | [+0.07 (0.14), +15.64 (0.26)] | no / yes | +0.5 |
| unseen | pooled raw: SAFE-MLP (ens) − STAC-Single | task | -8.09 | [-13.96, +0.30] | [-15.69, +0.15] | [-15.64 (0.26), -0.07 (0.14)] | no / yes | -0.5 |
| unseen | pooled both with prior: SAFE-MLP (ens) − STAC-Single | task | -8.09 | [-13.96, +0.30] | [-15.69, +0.15] | [-15.64 (0.26), -0.07 (0.14)] | no / yes | -0.5 |
| unseen | pooled row with prior vs ref raw: SAFE-MLP (ens) − STAC-Single | task | -8.09 | [-13.96, +0.30] | [-15.69, +0.15] | [-15.64 (0.26), -0.07 (0.14)] | no / yes | -0.5 |
| unseen | same-task q.25: SAFE-LSTM (ens) − SAFE-MLP (seed mean) | scene | -2.92 | [-5.84, +0.03] | [-6.02, +0.05] | [-5.84 (0.05), -0.01 (0.09)] | no / yes | -0.1 |
| unseen | same-task q.25: SAFE-MLP (seed mean) − SAFE-LSTM (ens) | scene | +2.92 | [-0.03, +5.84] | [-0.05, +6.02] | [+0.01 (0.09), +5.84 (0.05)] | no / yes | +0.1 |

## 1. Reproduction of the registered intervals (coupled scheme)

- Panel, view all, every number of RESULT.json `panel[row][prot]['all']` (19 rows incl. single seeds and seed means, 4 suites + all40 + mean4): 26578 numbers, 0 missing; max |difference| = 0 (points 0; intervals 0, of which four-suite means 0; quantities with prior 0).
- Matched-pair panel (`replicate[row]['all']`): 2352 numbers, max |difference| = 0.
- Exact equality: registered seed 20261118 and 2,000 draws through the registered code path. This covers same-task q .25 and q .50, the pooled metric with and without prior, the official-window pooled metric, the per-task false-alarm figures (sd / worst / FPR / TPR; they carry no interval) and the matched pairs.
- Input check: actprobe_ens: saved npz vs mean of the J7 seed files: {'max_abs_diff': 0.0, 'same_keys': True}
- Input check: safe_mlp_ens: saved npz vs mean of the J7 seed files: {'max_abs_diff': 0.0, 'same_keys': True}
- Input check: safe_lstm_ens: saved npz vs mean of the J7 seed files: {'max_abs_diff': 0.0, 'same_keys': True}
- Input check: replicate ens: saved npz vs rep_probes cache (max abs diff): {'actprobe': 0.0, 'safe_mlp': 0.0, 'safe_lstm': 0.0}
- Input check: rep_ok_marker: True
- Independent scheme, per suite: 13952 per-suite interval ends, max |difference| to the file = 0 (unchanged by construction, verified); points 0. Matched pairs: max |difference| = 0.
- Fresh independent draws, per suite: 13952 ends; mean of 20 runs minus registered: max |diff| 5.48 points, median |z| 0.81, share |z| > 3 1.3 %, max |z| 7.0 (z relative to the sd of one 2,000-draw run; per-suite intervals do not depend on the scheme, so this is Monte-Carlo noise only). The largest absolute deviations sit in very wide per-suite task intervals (MC sd up to 6 points, |z| < 1.5); the largest |z| in ends whose MC distribution over runs is far from normal (10-task percentile ends jump between a few values).
- Exchangeability check (diagnostic, 60 fresh runs = these 20 + 40 from `scratch/boot/boot_extra.py`): the registered per-suite end lies outside the range of the 60 runs in 5.4 % of 13846 ends (expected 3.3 % if the registered draws are one more independent draw set); by (protocol, suite, level) cell 2.1 to 17.7 %. All ends of one cell share one draw set, so they are strongly correlated and the excess is about one draw set per cell, not per end.
- Cell shapes (suite cells of the panel and the replicate panel): libero_10: 10 tasks x 500 scenes; libero_10+libero_goal+libero_object+libero_spatial: 40 tasks x 2000 scenes; libero_goal: 10 tasks x 500 scenes; libero_object: 10 tasks x 500 scenes; libero_spatial: 10 tasks x 500 scenes
- **Matched-pair panel:** one suite (LIBERO-10 replicates), no mean over suites, so the coupling cannot act there; its intervals are identical under the independent scheme (LIBERO-10 keeps its draws) and within MC error under fresh draws (section 5).

## 2. Cross-check with the auditor's independent-draw intervals (results/audit/round-07b.md §5; task level)

| protocol | difference | registered | auditor 20 x 2,000 (sd) | mine 20 x 2,000 (sd) | z (lo / hi) | mine 2,000 |
|---|---|---|---|---|---|---|
| seen | same-task q.25: all_gbt − ActProbe (ens) | [-0.24, +4.39] | [-0.23 (0.06), +3.99 (0.04)] | [-0.26 (0.07), +3.98 (0.07)] | -1.5 / -1.0 | [-0.17, +4.00] |
| seen | pooled row with prior vs ref raw: all_gbt − ActProbe (ens) | [+0.39, +2.61] | [+0.17 (0.04), +2.93 (0.04)] | [+0.16 (0.05), +2.92 (0.06)] | -0.1 / -1.1 | [+0.21, +2.92] |
| seen | same-task q.25: all_gbt − STAC-Single | [-1.06, +2.63] | [-1.25 (0.05), +2.40 (0.06)] | [-1.26 (0.07), +2.44 (0.09)] | -0.2 / +1.4 | [-1.18, +2.43] |
| seen | same-task q.25: all_gbt − SAFE-LSTM (ens) | [+3.67, +13.21] | [+2.77 (0.17), +13.97 (0.14)] | [+2.84 (0.16), +13.90 (0.19)] | +1.4 / -1.4 | [+2.59, +13.88] |
| seen | same-task q.25: all_gbt − ActProbe (seed mean) | [+0.35, +4.91] | [+0.40 (0.08), +4.73 (0.07)] | [+0.37 (0.06), +4.71 (0.05)] | -1.3 / -0.8 | [+0.40, +4.73] |
| seen | same-task q.25: ActProbe (ens) − STAC-Single | [-3.04, +0.07] | [-3.20 (0.04), +0.64 (0.06)] | [-3.18 (0.05), +0.65 (0.07)] | +1.2 / +0.7 | [-3.17, +0.60] |
| seen | same-task q.25: ActProbe (seed mean) − STAC-Single | [-3.81, -0.64] | [-3.93 (0.06), -0.01 (0.07)] | [-3.92 (0.06), +0.03 (0.06)] | +0.2 / +1.6 | [-3.98, -0.09] |
| unseen | same-task q.25: all_gbt − ActProbe (ens) | [-0.64, +6.06] | [-0.43 (0.12), +5.79 (0.07)] | [-0.43 (0.11), +5.73 (0.14)] | -0.0 / -1.8 | [-0.62, +5.61] |
| unseen | same-task q.25: all_gbt − ActProbe (seed mean) (auditor, not in §5) | [-0.90, +5.15] | [-0.67 (0.10), +4.73 (0.07)] | [-0.64 (0.08), +4.69 (0.12)] | +1.1 / -1.2 | [-0.78, +4.52] |
| unseen | same-task q.25: ActProbe (ens) − STAC-Single (auditor, not in §5) | [-4.23, +0.18] | [-4.66 (0.09), +0.78 (0.09)] | [-4.66 (0.09), +0.81 (0.12)] | +0.1 / +0.9 | [-4.60, +0.75] |
| unseen | same-task q.25: ActProbe (seed mean) − STAC-Single (auditor, not in §5) | [-3.29, +0.38] | [-3.67 (0.07), +1.07 (0.08)] | [-3.66 (0.08), +1.12 (0.11)] | +0.0 / +1.6 | [-3.61, +1.12] |

z = difference of the two 20-run means over its standard error (sqrt((sd_a^2 + sd_b^2) / 20)). The auditor's pooled-with-prior row used its own Platt refit (≤ 3e-3 off the file); mine uses the registered one.

## 3. Tables in the layout of rounds/07/REPORT.md §5.11, independent-draw intervals

Intervals: [scenes] [tasks], independent draws per suite (2,000-draw column). Frontier cells are not affected by the coupling and keep the registered values / intervals.

| Four-suite mean | same-task AUROC q = .25, seen | unseen | pooled metric, seen (with task prior) | unseen | decision frontier 3–12 %, seen (level) | unseen |
|---|---|---|---|---|---|---|
| `all_gbt` (ours) | 73.0 [+69.5, +76.5] [+67.0, +78.0] | 73.1 [+70.0, +75.9] [+67.0, +78.0] | 83.6 [+81.3, +85.9] [+77.0, +87.6] (85.4 [+83.1, +87.7] [+79.8, +89.0]) | 75.1 [+72.4, +77.7] [+64.7, +82.8] | 64.1 | 57.2 |
| `all_stack` (ours) | 72.7 [+69.3, +76.2] [+66.2, +77.7] | 72.9 [+69.5, +75.9] [+66.6, +77.8] | 82.4 [+80.1, +84.7] [+75.6, +86.7] (84.9 [+82.5, +87.2] [+79.6, +88.5]) | 75.0 [+72.0, +77.8] [+64.9, +82.2] | 62.8 | 57.0 |
| STAC-Single (training-free) | 72.5 [+68.7, +76.1] [+66.0, +77.7] | 72.6 [+69.4, +75.7] [+66.2, +77.7] | 78.7 [+75.9, +81.6] [+70.5, +84.2] (83.6 [+81.0, +86.1] [+78.1, +87.6]) | 74.5 [+71.6, +77.4] [+64.5, +81.5] | 61.0 | 55.5 |
| ActProbe, retrained (ens) | 71.1 [+67.4, +74.6] [+65.0, +75.9] | 70.5 [+67.2, +73.6] [+64.4, +75.5] | 83.9 [+81.4, +86.4] [+78.0, +87.9] without a prior (83.8 [+81.3, +86.3] [+78.0, +87.8] with its own) | 70.4 [+67.5, +73.3] [+59.4, +79.3] | 64.6 | 49.9 (single seeds 39.9 / 54.3 / 44.1) |
| ActProbe, retrained (seed mean) | 70.3 [+66.9, +73.7] [+64.4, +75.4] | 71.1 [+68.2, +73.9] [+65.7, +75.7] | 83.6 [+81.1, +86.1] [+77.7, +87.6] (83.6 [+81.1, +86.1] [+77.8, +87.6]) | 70.3 [+67.5, +73.1] [+59.8, +79.1] | 63.2 | 46.1 |
| SAFE-MLP, retrained (ens) | 68.3 [+64.6, +71.8] [+63.3, +72.9] | 66.3 [+63.1, +69.3] [+61.1, +70.8] | 81.2 [+78.9, +83.5] [+75.2, +85.5] (80.1 [+77.6, +82.6] [+74.5, +84.4]) | 66.4 [+63.6, +68.9] [+57.8, +73.6] | 52.1 | 33.0 |
| SAFE-LSTM, retrained (ens) | 64.5 [+60.2, +68.6] [+59.6, +68.9] | 61.1 [+57.4, +64.6] [+55.8, +66.7] | 79.4 [+76.8, +82.0] [+72.9, +84.0] (79.7 [+77.1, +82.3] [+73.7, +84.1]) | 58.8 [+55.4, +62.1] [+51.5, +67.3] | 58.4 | 40.1 |
| lookup table | 50.0 [+50.0, +50.0] [+50.0, +50.0] | 50.0 [+50.0, +50.0] [+50.0, +50.0] | 76.2 [+73.6, +78.8] [+69.8, +80.8] | 50.0 [+50.0, +50.0] [+50.0, +50.0] | 43.4 | 30.0 |
| gate + timer, no alarm | – | – | – | – | 43.4 | 29.7 |

| Difference | seen | unseen |
|---|---|---|
| same-task: `all_gbt` − ActProbe (ens) | +2.0 [−0.9, +4.7] [−0.2, +4.0] | +2.6 [−0.4, +5.5] [−0.6, +5.6] |
| same-task: `all_gbt` − ActProbe (seed mean) | +2.7 [−0.1, +5.3] [+0.4, +4.7] | +1.9 [−0.7, +4.5] [−0.8, +4.5] |
| same-task: `all_gbt` − SAFE-LSTM (ens) | +8.5 [+3.8, +13.1] [+2.6, +13.9] | +11.9 [+7.8, +16.1] [+6.3, +17.5] |
| same-task: `all_gbt` − STAC-Single | +0.5 [−1.9, +3.0] [−1.2, +2.4] | +0.5 [−1.5, +2.5] [−2.1, +3.5] |
| same-task: `all_stack` − STAC-Single | +0.2 [−1.6, +2.1] [−1.2, +1.7] | +0.3 [−1.2, +1.8] [−1.3, +2.1] |
| same-task: ActProbe (ens) − STAC-Single | −1.4 [−3.9, +1.4] [−3.2, +0.6] | −2.1 [−4.8, +0.6] [−4.6, +0.8] |
| same-task: SAFE-LSTM (ens) − STAC-Single | −8.0 [−12.7, −2.9] [−13.7, −1.7] | −11.4 [−15.6, −7.6] [−16.9, −5.6] |
| pooled: `all_gbt` with prior − ActProbe (ens, without prior; +1.6 [+0.3, +2.9] [+0.2, +3.0] with its own) | +1.5 [+0.2, +2.9] [+0.2, +2.9] | +4.7 [+2.1, +7.4] [−3.7, +9.8] (no prior for unseen tasks) |
| pooled: `all_gbt` without prior − ActProbe (ens) | −0.4 [−2.2, +1.5] [−3.2, +1.5] | as above |
| frontier: `all_gbt` alarm − ActProbe alarm | −0.5 [−2.7, +1.1] [−2.1, +1.4] | +7.3 [+5.7, +9.9] [+0.8, +13.2] |
| frontier: `all_gbt` alarm − STAC-Single alarm | +3.0 [+1.9, +4.9] [+1.7, +4.6] | +1.7 [+0.0, +3.1] [−1.9, +4.4] |
| frontier: `all_gbt` alarm − SAFE-LSTM alarm | +5.6 [+1.6, +7.6] [+1.5, +8.2] (pooled over 40 tasks: as registered) | +17.1 [+14.3, +20.1] [+10.3, +23.8] |
| frontier: `all_stack` alarm − ActProbe alarm | −1.8 [−4.2, −0.2] [−3.6, +0.1] | +7.1 [+5.6, +9.7] [+1.3, +12.6] |
| frontier: ActProbe alarm − STAC-Single alarm | +3.5 [+2.1, +6.2] [+1.7, +5.6] | −5.6 [−8.3, −4.2] [−11.3, +0.2] |

Same two tables with registered → independent intervals side by side (two decimals) are in section 4 (rows marked §5.11).

## Q47 parts (a), (c), (d), (f) under the independent-draw intervals (mechanical, as e3c_report.md)

Ranges copied from predictions.tsv (commit 9033e75). 'inside' = the point is in the range and, where the part states one, the task-level interval condition holds. (c), (d), (f) state no interval condition, so their flag cannot change; (d) is the one-suite matched-pair panel and its intervals do not change either.

| part | quantity | value | registered [scene] [task] | independent [scene] [task] (2,000) | task, 20 x 2,000 mean | registered range | mechanical, registered | mechanical, independent (2,000 / 20-run mean) |
|---|---|---|---|---|---|---|---|---|
| (a) | same-task q.25: all_gbt − ActProbe (ens) | +1.95 | [-0.98, +4.69] [-0.24, +4.39] | [-0.89, +4.67] [-0.17, +4.00] | [-0.26, +3.98] | −1 to +5, task CI incl. 0 | inside | inside / inside |
| (a) | same-task q.25: all_gbt − SAFE-LSTM (ens) | +8.52 | [+3.86, +13.07] [+3.67, +13.21] | [+3.85, +13.11] [+2.59, +13.88] | [+2.84, +13.90] | −2 to +5, task CI incl. 0 | OUTSIDE | OUTSIDE / OUTSIDE |
| (a) seed mean | same-task q.25: all_gbt − ActProbe (seed mean) | +2.68 | [-0.14, +5.32] [+0.35, +4.91] | [-0.14, +5.34] [+0.40, +4.73] | [+0.37, +4.71] | (as above, seed-mean reference) | OUTSIDE | OUTSIDE / OUTSIDE |
| (a) seed mean | same-task q.25: all_gbt − SAFE-LSTM (seed mean) | +9.65 | [+5.31, +14.03] [+5.12, +14.19] | [+5.33, +13.89] [+4.14, +14.86] | [+4.18, +14.90] | (as above, seed-mean reference) | OUTSIDE | OUTSIDE / OUTSIDE |
| (c) | pooled row with prior vs ref raw: all_gbt − ActProbe (ens) | +1.46 | [+0.17, +2.85] [+0.39, +2.61] | [+0.23, +2.87] [+0.21, +2.92] | [+0.16, +2.92] | within ±2 | inside | inside / inside |
| (c) alt | pooled both with prior: all_gbt − ActProbe (ens) | +1.56 | [+0.27, +2.95] [+0.28, +2.84] | [+0.32, +2.94] [+0.17, +2.98] | [+0.12, +2.99] | (alternative reading) | inside | inside / inside |
| (d) | matched pairs q.25, all_gbt − STAC-Single | -0.67 | [-3.65, +2.34] [-2.83, +1.43] | [-3.65, +2.34] [-2.83, +1.43] (one suite: unchanged) | [-2.89, +1.47] | within ±3 | inside | inside / inside |
| (d) | matched pairs q.25, all_stack − STAC-Single | -0.17 | [-2.09, +1.77] [-1.31, +1.40] | [-2.09, +1.77] [-1.31, +1.40] (one suite: unchanged) | [-1.36, +1.36] | within ±3 | inside | inside / inside |
| (d) | matched pairs q.25, ActProbe (ens) − STAC-Single | -1.01 | [-4.42, +2.41] [-4.95, +2.91] | [-4.42, +2.41] [-4.95, +2.91] (one suite: unchanged) | [-5.08, +2.81] | within ±3 | inside | inside / inside |
| (d) | matched pairs q.25, SAFE-LSTM (ens) − STAC-Single | -1.30 | [-6.05, +3.43] [-3.84, +0.67] | [-6.05, +3.43] [-3.84, +0.67] (one suite: unchanged) | [-3.87, +0.71] | within ±3 | inside | inside / inside |
| (f) | same-task q.25: ActProbe (ens) − STAC-Single | -1.40 | [-3.81, +1.16] [-3.04, +0.07] | [-3.88, +1.37] [-3.17, +0.60] | [-3.18, +0.65] | below 0 | inside | inside / inside |
| (f) seed mean | same-task q.25: ActProbe (seed mean) − STAC-Single | -2.13 | [-4.43, +0.36] [-3.81, -0.64] | [-4.47, +0.54] [-3.98, -0.09] | [-3.92, +0.03] | below 0 | inside | inside / inside |

## 4. Every four-suite interval in e3c_report.md: registered vs independent

Columns per level (scene, task): registered; independent 2,000 draws; change of each end (independent − registered); 20 x 2,000 mean with the MC sd of one run's end; Z = zero inclusion changes (2,000 / 20-run mean). Two decimals. '§5.11' marks the rows quoted in the two tables of rounds/07/REPORT.md §5.11. The JSON has every row of the panel (single seeds and the remaining reference pairs included).

### seen, levels

| quantity | point | scene: registered | independent | change | 20 x 2,000 (sd) | Z | task: registered | independent | change | 20 x 2,000 (sd) | Z |
|---|---|---|---|---|---|---|---|---|---|---|---|
| same-task q.25: all_gbt | +73.02 | [+69.29, +76.41] | [+69.54, +76.50] | +0.25 / +0.09 | [+69.40 (0.10), +76.43 (0.10)] | no / no | [+67.95, +76.90] | [+66.97, +77.98] | -0.98 / +1.08 | [+67.11 (0.21), +78.11 (0.14)] | no / no |
| same-task q.25: all_stack | +72.69 | [+69.15, +76.09] | [+69.25, +76.19] | +0.11 / +0.10 | [+69.09 (0.11), +76.10 (0.10)] | no / no | [+67.69, +76.59] | [+66.24, +77.75] | -1.44 / +1.16 | [+66.61 (0.18), +77.86 (0.14)] | no / no |
| same-task q.25: STAC-Single | +72.48 | [+68.70, +75.96] | [+68.73, +76.13] | +0.02 / +0.17 | [+68.79 (0.10), +75.99 (0.12)] | no / no | [+67.69, +76.71] | [+65.99, +77.68] | -1.70 / +0.97 | [+66.29 (0.19), +77.76 (0.20)] | no / no |
| same-task q.25: lookup table | +50.00 | [+50.00, +50.00] | [+50.00, +50.00] | +0.00 / +0.00 | [+50.00 (0.00), +50.00 (0.00)] | no / no | [+50.00, +50.00] | [+50.00, +50.00] | +0.00 / +0.00 | [+50.00 (0.00), +50.00 (0.00)] | no / no |
| same-task q.25: ActProbe (ens) | +71.07 | [+67.42, +74.81] | [+67.44, +74.60] | +0.03 / -0.21 | [+67.39 (0.10), +74.53 (0.11)] | no / no | [+65.12, +76.30] | [+65.01, +75.91] | -0.11 / -0.39 | [+65.25 (0.14), +76.18 (0.18)] | no / no |
| same-task q.25: ActProbe (seed mean) | +70.34 | [+66.94, +73.80] | [+66.90, +73.72] | -0.04 / -0.07 | [+66.84 (0.10), +73.65 (0.11)] | no / no | [+64.60, +75.44] | [+64.40, +75.36] | -0.20 / -0.08 | [+64.51 (0.11), +75.49 (0.15)] | no / no |
| same-task q.25: SAFE-MLP (ens) | +68.27 | [+64.60, +71.94] | [+64.60, +71.84] | +0.00 / -0.11 | [+64.48 (0.10), +71.92 (0.14)] | no / no | [+63.19, +72.29] | [+63.26, +72.88] | +0.07 / +0.59 | [+63.24 (0.20), +72.84 (0.11)] | no / no |
| same-task q.25: SAFE-MLP (seed mean) | +67.24 | [+63.76, +70.57] | [+63.93, +70.46] | +0.17 / -0.12 | [+63.78 (0.10), +70.59 (0.11)] | no / no | [+62.58, +70.87] | [+62.54, +71.46] | -0.03 / +0.59 | [+62.52 (0.17), +71.45 (0.10)] | no / no |
| same-task q.25: SAFE-LSTM (ens) | +64.50 | [+60.34, +68.70] | [+60.16, +68.60] | -0.17 / -0.11 | [+60.07 (0.13), +68.72 (0.12)] | no / no | [+59.84, +68.28] | [+59.57, +68.85] | -0.26 / +0.57 | [+59.71 (0.14), +68.69 (0.14)] | no / no |
| same-task q.25: SAFE-LSTM (seed mean) | +63.37 | [+59.55, +67.29] | [+59.38, +67.10] | -0.17 / -0.18 | [+59.28 (0.13), +67.24 (0.11)] | no / no | [+58.99, +66.77] | [+58.51, +67.63] | -0.48 / +0.86 | [+58.59 (0.13), +67.52 (0.15)] | no / no |
| same-task q.50: all_gbt | +85.36 | [+81.56, +88.76] | [+81.63, +88.71] | +0.07 / -0.05 | [+81.63 (0.13), +88.74 (0.10)] | no / no | [+76.17, +89.70] | [+75.23, +89.94] | -0.93 / +0.24 | [+75.04 (0.44), +89.92 (0.14)] | no / no |
| same-task q.50: all_stack | +86.99 | [+83.62, +90.00] | [+83.67, +89.96] | +0.05 / -0.04 | [+83.73 (0.10), +89.98 (0.08)] | no / no | [+78.80, +90.99] | [+77.42, +91.12] | -1.38 / +0.13 | [+77.34 (0.37), +91.21 (0.14)] | no / no |
| same-task q.50: STAC-Single | +86.29 | [+82.71, +89.49] | [+82.77, +89.37] | +0.06 / -0.11 | [+82.94 (0.08), +89.37 (0.08)] | no / no | [+78.11, +90.31] | [+76.86, +90.43] | -1.25 / +0.12 | [+76.69 (0.33), +90.52 (0.13)] | no / no |
| same-task q.50: lookup table | +50.00 | [+50.00, +50.00] | [+50.00, +50.00] | +0.00 / +0.00 | [+50.00 (0.00), +50.00 (0.00)] | no / no | [+50.00, +50.00] | [+50.00, +50.00] | +0.00 / +0.00 | [+50.00 (0.00), +50.00 (0.00)] | no / no |
| same-task q.50: ActProbe (ens) | +84.39 | [+80.43, +87.93] | [+80.43, +87.85] | -0.00 / -0.08 | [+80.41 (0.15), +87.97 (0.13)] | no / no | [+74.61, +88.69] | [+73.60, +88.67] | -1.00 / -0.02 | [+73.57 (0.35), +88.70 (0.13)] | no / no |
| same-task q.50: ActProbe (seed mean) | +84.13 | [+80.49, +87.52] | [+80.33, +87.31] | -0.16 / -0.22 | [+80.38 (0.14), +87.47 (0.10)] | no / no | [+74.81, +88.14] | [+73.87, +88.00] | -0.94 / -0.14 | [+73.78 (0.31), +88.10 (0.14)] | no / no |
| same-task q.50: SAFE-MLP (ens) | +80.20 | [+75.40, +84.60] | [+75.35, +84.45] | -0.05 / -0.14 | [+75.27 (0.15), +84.44 (0.14)] | no / no | [+71.21, +85.27] | [+71.11, +85.03] | -0.11 / -0.24 | [+71.30 (0.27), +85.02 (0.11)] | no / no |
| same-task q.50: SAFE-MLP (seed mean) | +79.24 | [+74.68, +83.29] | [+74.63, +83.04] | -0.05 / -0.25 | [+74.68 (0.14), +83.19 (0.14)] | no / no | [+70.74, +84.03] | [+70.70, +84.10] | -0.04 / +0.07 | [+70.79 (0.20), +84.11 (0.13)] | no / no |
| same-task q.50: SAFE-LSTM (ens) | +77.41 | [+71.55, +82.76] | [+71.68, +82.69] | +0.12 / -0.07 | [+71.46 (0.24), +82.70 (0.13)] | no / no | [+68.63, +82.81] | [+68.55, +82.55] | -0.09 / -0.26 | [+68.48 (0.24), +82.56 (0.19)] | no / no |
| same-task q.50: SAFE-LSTM (seed mean) | +76.33 | [+70.59, +81.33] | [+70.81, +81.30] | +0.22 / -0.03 | [+70.63 (0.19), +81.43 (0.13)] | no / no | [+67.39, +81.82] | [+67.08, +81.49] | -0.30 / -0.32 | [+67.17 (0.25), +81.51 (0.16)] | no / no |
| pooled (no prior): all_gbt | +83.56 | [+81.19, +85.85] | [+81.32, +85.91] | +0.13 / +0.07 | [+81.19 (0.07), +85.80 (0.06)] | no / no | [+77.70, +86.29] | [+76.97, +87.63] | -0.72 / +1.35 | [+77.04 (0.16), +87.73 (0.10)] | no / no |
| pooled (no prior): all_stack | +82.38 | [+80.05, +84.76] | [+80.13, +84.71] | +0.08 / -0.04 | [+80.00 (0.05), +84.66 (0.05)] | no / no | [+76.34, +85.26] | [+75.58, +86.67] | -0.76 / +1.42 | [+75.65 (0.15), +86.76 (0.11)] | no / no |
| pooled (no prior): STAC-Single | +78.74 | [+75.86, +81.51] | [+75.87, +81.55] | +0.01 / +0.05 | [+75.89 (0.08), +81.47 (0.10)] | no / no | [+71.16, +82.57] | [+70.54, +84.19] | -0.62 / +1.61 | [+70.71 (0.20), +84.21 (0.16)] | no / no |
| pooled (no prior): lookup table | +76.17 | [+73.35, +78.83] | [+73.59, +78.79] | +0.24 / -0.04 | [+73.65 (0.07), +78.69 (0.08)] | no / no | [+70.63, +79.26] | [+69.81, +80.82] | -0.81 / +1.57 | [+69.79 (0.19), +80.80 (0.12)] | no / no |
| pooled (no prior): ActProbe (ens) | +83.93 | [+81.24, +86.49] | [+81.40, +86.40] | +0.16 / -0.09 | [+81.37 (0.09), +86.35 (0.08)] | no / no | [+78.87, +86.31] | [+78.05, +87.90] | -0.83 / +1.60 | [+78.13 (0.17), +87.82 (0.12)] | no / no |
| pooled (no prior): ActProbe (seed mean) | +83.62 | [+80.94, +86.13] | [+81.10, +86.05] | +0.16 / -0.07 | [+81.10 (0.08), +85.99 (0.08)] | no / no | [+78.60, +85.98] | [+77.71, +87.63] | -0.88 / +1.65 | [+77.75 (0.15), +87.56 (0.12)] | no / no |
| pooled (no prior): SAFE-MLP (ens) | +81.21 | [+78.86, +83.52] | [+78.94, +83.48] | +0.09 / -0.04 | [+78.83 (0.09), +83.51 (0.07)] | no / no | [+77.44, +83.42] | [+75.21, +85.54] | -2.22 / +2.12 | [+75.12 (0.15), +85.47 (0.10)] | no / no |
| pooled (no prior): SAFE-MLP (seed mean) | +80.36 | [+78.18, +82.58] | [+78.17, +82.56] | -0.02 / -0.02 | [+78.09 (0.07), +82.56 (0.06)] | no / no | [+76.33, +82.61] | [+74.32, +84.77] | -2.01 / +2.16 | [+74.22 (0.19), +84.69 (0.12)] | no / no |
| pooled (no prior): SAFE-LSTM (ens) | +79.39 | [+76.69, +81.93] | [+76.75, +81.98] | +0.06 / +0.04 | [+76.75 (0.09), +81.94 (0.08)] | no / no | [+74.60, +81.75] | [+72.94, +84.00] | -1.66 / +2.25 | [+72.87 (0.18), +83.95 (0.12)] | no / no |
| pooled (no prior): SAFE-LSTM (seed mean) | +78.61 | [+75.97, +81.17] | [+76.06, +81.18] | +0.09 / +0.00 | [+76.01 (0.08), +81.13 (0.08)] | no / no | [+73.68, +80.88] | [+71.92, +83.37] | -1.77 / +2.49 | [+71.88 (0.16), +83.22 (0.12)] | no / no |
| pooled + prior: all_gbt | +85.39 | [+82.97, +87.69] | [+83.07, +87.66] | +0.10 / -0.03 | [+83.06 (0.07), +87.58 (0.07)] | no / no | [+81.14, +87.31] | [+79.77, +88.99] | -1.37 / +1.67 | [+79.86 (0.16), +89.03 (0.10)] | no / no |
| pooled + prior: all_stack | +84.90 | [+82.26, +87.31] | [+82.46, +87.21] | +0.21 / -0.10 | [+82.50 (0.09), +87.16 (0.07)] | no / no | [+80.67, +86.90] | [+79.59, +88.53] | -1.08 / +1.63 | [+79.63 (0.12), +88.57 (0.08)] | no / no |
| pooled + prior: STAC-Single | +83.64 | [+80.84, +86.25] | [+81.02, +86.11] | +0.17 / -0.14 | [+81.05 (0.10), +86.08 (0.09)] | no / no | [+78.80, +86.06] | [+78.07, +87.59] | -0.73 / +1.53 | [+78.03 (0.15), +87.60 (0.10)] | no / no |
| pooled + prior: lookup table | +76.17 | [+73.35, +78.83] | [+73.59, +78.79] | +0.24 / -0.04 | [+73.65 (0.07), +78.69 (0.08)] | no / no | [+70.63, +79.26] | [+69.81, +80.82] | -0.81 / +1.57 | [+69.79 (0.19), +80.80 (0.12)] | no / no |
| pooled + prior: ActProbe (ens) | +83.84 | [+80.96, +86.45] | [+81.29, +86.30] | +0.32 / -0.15 | [+81.26 (0.09), +86.26 (0.09)] | no / no | [+78.95, +86.12] | [+78.04, +87.76] | -0.91 / +1.64 | [+78.22 (0.15), +87.70 (0.10)] | no / no |
| pooled + prior: ActProbe (seed mean) | +83.63 | [+80.88, +86.20] | [+81.10, +86.05] | +0.22 / -0.15 | [+81.11 (0.09), +86.01 (0.09)] | no / no | [+78.87, +85.90] | [+77.80, +87.61] | -1.07 / +1.71 | [+77.98 (0.12), +87.53 (0.11)] | no / no |
| pooled + prior: SAFE-MLP (ens) | +80.14 | [+77.44, +82.67] | [+77.61, +82.55] | +0.17 / -0.11 | [+77.66 (0.08), +82.53 (0.08)] | no / no | [+75.96, +82.62] | [+74.48, +84.41] | -1.48 / +1.80 | [+74.44 (0.17), +84.33 (0.09)] | no / no |
| pooled + prior: SAFE-MLP (seed mean) | +79.69 | [+77.03, +82.23] | [+77.19, +82.08] | +0.17 / -0.14 | [+77.22 (0.07), +82.07 (0.08)] | no / no | [+75.47, +82.25] | [+73.98, +84.04] | -1.49 / +1.78 | [+73.94 (0.17), +83.98 (0.10)] | no / no |
| pooled + prior: SAFE-LSTM (ens) | +79.71 | [+76.84, +82.36] | [+77.09, +82.26] | +0.25 / -0.11 | [+77.09 (0.09), +82.23 (0.09)] | no / no | [+75.79, +82.05] | [+73.68, +84.08] | -2.11 / +2.03 | [+73.76 (0.17), +84.12 (0.11)] | no / no |
| pooled + prior: SAFE-LSTM (seed mean) | +79.51 | [+76.69, +82.15] | [+76.96, +81.99] | +0.27 / -0.16 | [+76.96 (0.09), +81.99 (0.09)] | no / no | [+75.29, +81.82] | [+73.41, +83.83] | -1.88 / +2.01 | [+73.51 (0.19), +83.88 (0.11)] | no / no |

### seen, differences

| quantity | point | scene: registered | independent | change | 20 x 2,000 (sd) | Z | task: registered | independent | change | 20 x 2,000 (sd) | Z |
|---|---|---|---|---|---|---|---|---|---|---|---|
| same-task q.25: all_gbt − STAC-Single (§5.11) | +0.55 | [-1.85, +3.02] | [-1.86, +3.04] | -0.01 / +0.02 | [-1.88 (0.07), +2.94 (0.06)] | no / no | [-1.06, +2.63] | [-1.18, +2.43] | -0.12 / -0.21 | [-1.26 (0.07), +2.44 (0.09)] | no / no |
| same-task q.25: all_gbt − ActProbe (ens) (§5.11) | +1.95 | [-0.98, +4.69] | [-0.89, +4.67] | +0.09 / -0.02 | [-0.97 (0.09), +4.82 (0.08)] | no / no | [-0.24, +4.39] | [-0.17, +4.00] | +0.08 / -0.39 | [-0.26 (0.07), +3.98 (0.07)] | no / no |
| same-task q.25: all_gbt − ActProbe (seed mean) (§5.11) | +2.68 | [-0.14, +5.32] | [-0.14, +5.34] | -0.00 / +0.03 | [-0.12 (0.11), +5.43 (0.07)] | no / no | [+0.35, +4.91] | [+0.40, +4.73] | +0.05 / -0.18 | [+0.37 (0.06), +4.71 (0.05)] | no / no |
| same-task q.25: all_gbt − SAFE-MLP (ens) | +4.76 | [+0.65, +9.38] | [+0.43, +8.89] | -0.23 / -0.49 | [+0.40 (0.14), +9.13 (0.11)] | no / no | [+0.49, +8.49] | [-0.24, +8.88] | -0.73 / +0.40 | [-0.22 (0.15), +9.04 (0.15)] | **yes** / **yes** |
| same-task q.25: all_gbt − SAFE-LSTM (ens) (§5.11) | +8.52 | [+3.86, +13.07] | [+3.85, +13.11] | -0.01 / +0.04 | [+3.77 (0.13), +13.39 (0.12)] | no / no | [+3.67, +13.21] | [+2.59, +13.88] | -1.07 / +0.67 | [+2.84 (0.16), +13.90 (0.19)] | no / no |
| same-task q.25: all_gbt − SAFE-LSTM (seed mean) | +9.65 | [+5.31, +14.03] | [+5.33, +13.89] | +0.02 / -0.14 | [+5.27 (0.13), +14.13 (0.11)] | no / no | [+5.12, +14.19] | [+4.14, +14.86] | -0.98 / +0.67 | [+4.18 (0.13), +14.90 (0.17)] | no / no |
| same-task q.25: all_stack − STAC-Single (§5.11) | +0.21 | [-1.59, +2.22] | [-1.60, +2.10] | -0.01 / -0.12 | [-1.65 (0.05), +2.12 (0.05)] | no / no | [-1.00, +1.83] | [-1.22, +1.73] | -0.22 / -0.11 | [-1.23 (0.06), +1.70 (0.06)] | no / no |
| same-task q.25: all_stack − ActProbe (ens) | +1.62 | [-1.14, +4.27] | [-1.04, +4.19] | +0.10 / -0.08 | [-1.13 (0.08), +4.33 (0.07)] | no / no | [-0.41, +3.72] | [-0.28, +3.41] | +0.13 / -0.31 | [-0.32 (0.05), +3.35 (0.05)] | no / no |
| same-task q.25: all_stack − ActProbe (seed mean) | +2.35 | [-0.33, +4.83] | [-0.20, +4.87] | +0.14 / +0.04 | [-0.32 (0.08), +4.94 (0.09)] | no / no | [+0.24, +4.31] | [+0.27, +4.16] | +0.03 / -0.15 | [+0.23 (0.07), +4.14 (0.05)] | no / no |
| same-task q.25: all_stack − SAFE-MLP (ens) | +4.42 | [+0.24, +8.85] | [+0.09, +8.68] | -0.16 / -0.18 | [+0.07 (0.14), +8.78 (0.13)] | no / no | [-0.16, +8.21] | [-0.84, +8.82] | -0.67 / +0.60 | [-0.80 (0.14), +8.82 (0.15)] | no / no |
| same-task q.25: all_stack − SAFE-LSTM (ens) | +8.19 | [+3.51, +12.78] | [+3.58, +12.84] | +0.07 / +0.06 | [+3.45 (0.10), +13.06 (0.11)] | no / no | [+3.07, +12.98] | [+2.16, +13.76] | -0.91 / +0.78 | [+2.34 (0.12), +13.70 (0.20)] | no / no |
| same-task q.25: all_stack − SAFE-LSTM (seed mean) | +9.31 | [+5.01, +13.77] | [+5.03, +13.52] | +0.02 / -0.26 | [+4.93 (0.11), +13.79 (0.11)] | no / no | [+4.63, +13.89] | [+3.54, +14.69] | -1.09 / +0.80 | [+3.68 (0.16), +14.69 (0.21)] | no / no |
| same-task q.25: ActProbe (ens) − STAC-Single (§5.11) | -1.40 | [-3.81, +1.16] | [-3.88, +1.37] | -0.06 / +0.21 | [-3.94 (0.09), +1.15 (0.07)] | no / no | [-3.04, +0.07] | [-3.17, +0.60] | -0.13 / +0.53 | [-3.18 (0.05), +0.65 (0.07)] | no / no |
| same-task q.25: ActProbe (seed mean) − STAC-Single | -2.13 | [-4.43, +0.36] | [-4.47, +0.54] | -0.04 / +0.18 | [-4.55 (0.08), +0.30 (0.05)] | no / no | [-3.81, -0.64] | [-3.98, -0.09] | -0.17 / +0.55 | [-3.92 (0.06), +0.03 (0.06)] | no / **yes** |
| same-task q.25: SAFE-LSTM (ens) − STAC-Single (§5.11) | -7.97 | [-12.77, -2.98] | [-12.74, -2.90] | +0.03 / +0.08 | [-12.99 (0.15), -3.00 (0.15)] | no / no | [-12.99, -2.11] | [-13.69, -1.66] | -0.70 / +0.46 | [-13.64 (0.20), -1.88 (0.18)] | no / no |
| same-task q.25: SAFE-MLP (ens) − STAC-Single | -4.21 | [-8.68, +0.23] | [-8.56, +0.24] | +0.11 / +0.00 | [-8.72 (0.15), +0.26 (0.16)] | no / no | [-8.32, +1.09] | [-8.76, +1.46] | -0.44 / +0.37 | [-8.85 (0.14), +1.36 (0.15)] | no / no |
| same-task q.50: all_gbt − STAC-Single | -0.93 | [-2.97, +1.12] | [-3.05, +1.01] | -0.08 / -0.11 | [-3.14 (0.09), +1.08 (0.06)] | no / no | [-2.96, +0.72] | [-2.97, +0.65] | -0.01 / -0.07 | [-3.00 (0.06), +0.70 (0.06)] | no / no |
| same-task q.50: all_gbt − ActProbe (ens) | +0.97 | [-1.47, +3.64] | [-1.37, +3.74] | +0.11 / +0.10 | [-1.43 (0.06), +3.61 (0.07)] | no / no | [-0.59, +3.49] | [-0.56, +3.28] | +0.03 / -0.21 | [-0.57 (0.06), +3.37 (0.06)] | no / no |
| same-task q.50: all_gbt − ActProbe (seed mean) | +1.23 | [-1.38, +4.05] | [-1.34, +4.14] | +0.05 / +0.09 | [-1.32 (0.08), +3.98 (0.06)] | no / no | [-0.66, +4.18] | [-0.49, +4.26] | +0.17 / +0.08 | [-0.47 (0.07), +4.16 (0.09)] | no / no |
| same-task q.50: all_gbt − SAFE-MLP (ens) | +5.16 | [+0.88, +9.72] | [+0.69, +9.55] | -0.18 / -0.17 | [+0.89 (0.14), +9.58 (0.14)] | no / no | [+0.46, +11.02] | [+0.38, +10.51] | -0.08 / -0.52 | [-0.23 (0.20), +10.72 (0.18)] | no / **yes** |
| same-task q.50: all_gbt − SAFE-LSTM (ens) | +7.95 | [+2.97, +13.23] | [+2.79, +12.96] | -0.18 / -0.27 | [+3.04 (0.12), +13.13 (0.18)] | no / no | [+2.44, +12.68] | [+2.13, +12.31] | -0.31 / -0.37 | [+1.93 (0.40), +12.42 (0.13)] | no / no |
| same-task q.50: all_gbt − SAFE-LSTM (seed mean) | +9.03 | [+4.25, +14.33] | [+4.17, +14.02] | -0.08 / -0.31 | [+4.29 (0.14), +14.04 (0.16)] | no / no | [+3.97, +15.06] | [+3.62, +14.55] | -0.35 / -0.50 | [+3.39 (0.22), +14.67 (0.15)] | no / no |
| same-task q.50: all_stack − STAC-Single | +0.70 | [-0.37, +1.82] | [-0.40, +1.82] | -0.02 / +0.00 | [-0.38 (0.05), +1.82 (0.04)] | no / no | [-0.71, +1.98] | [-0.39, +1.92] | +0.33 / -0.06 | [-0.46 (0.05), +1.97 (0.05)] | no / no |
| same-task q.50: all_stack − ActProbe (ens) | +2.61 | [+0.04, +5.53] | [+0.02, +5.65] | -0.02 / +0.12 | [+0.07 (0.07), +5.49 (0.09)] | no / no | [+0.40, +6.36] | [+0.40, +6.01] | +0.00 / -0.34 | [+0.35 (0.05), +6.20 (0.11)] | no / no |
| same-task q.50: all_stack − ActProbe (seed mean) | +2.87 | [+0.38, +5.61] | [+0.41, +5.64] | +0.02 / +0.03 | [+0.43 (0.09), +5.57 (0.13)] | no / no | [+0.57, +6.93] | [+0.85, +6.34] | +0.29 / -0.60 | [+0.78 (0.06), +6.38 (0.13)] | no / no |
| same-task q.50: all_stack − SAFE-MLP (ens) | +6.80 | [+2.71, +11.18] | [+2.50, +11.28] | -0.20 / +0.09 | [+2.67 (0.15), +11.11 (0.14)] | no / no | [+2.84, +12.54] | [+2.37, +12.16] | -0.47 / -0.38 | [+2.01 (0.11), +12.34 (0.21)] | no / no |
| same-task q.50: all_stack − SAFE-LSTM (ens) | +9.58 | [+4.69, +14.98] | [+4.65, +14.75] | -0.03 / -0.23 | [+4.76 (0.10), +14.78 (0.20)] | no / no | [+4.25, +14.04] | [+4.21, +13.90] | -0.04 / -0.14 | [+3.64 (0.52), +13.95 (0.07)] | no / no |
| same-task q.50: all_stack − SAFE-LSTM (seed mean) | +10.67 | [+5.97, +15.83] | [+5.84, +15.62] | -0.13 / -0.21 | [+6.03 (0.09), +15.63 (0.15)] | no / no | [+5.87, +16.15] | [+5.57, +15.94] | -0.30 / -0.21 | [+5.35 (0.24), +16.05 (0.10)] | no / no |
| same-task q.50: ActProbe (ens) − STAC-Single | -1.90 | [-4.78, +0.56] | [-4.80, +0.55] | -0.02 / -0.00 | [-4.68 (0.12), +0.54 (0.05)] | no / no | [-5.71, +0.25] | [-5.13, +0.21] | +0.58 / -0.04 | [-5.29 (0.09), +0.27 (0.05)] | no / no |
| same-task q.50: ActProbe (seed mean) − STAC-Single | -2.16 | [-4.78, +0.26] | [-4.92, +0.22] | -0.14 / -0.04 | [-4.78 (0.12), +0.21 (0.07)] | no / no | [-5.95, +0.05] | [-5.30, -0.24] | +0.65 / -0.28 | [-5.37 (0.12), -0.18 (0.06)] | **yes** / **yes** |
| same-task q.50: SAFE-LSTM (ens) − STAC-Single | -8.88 | [-14.19, -3.98] | [-13.90, -3.96] | +0.29 / +0.02 | [-14.12 (0.15), -3.94 (0.09)] | no / no | [-13.55, -2.31] | [-13.32, -2.62] | +0.23 / -0.31 | [-13.46 (0.12), -2.38 (0.59)] | no / no |
| same-task q.50: SAFE-MLP (ens) − STAC-Single | -6.09 | [-10.49, -2.04] | [-10.46, -1.68] | +0.03 / +0.36 | [-10.47 (0.12), -1.89 (0.12)] | no / no | [-11.16, -2.05] | [-11.31, -1.32] | -0.15 / +0.73 | [-11.29 (0.15), -1.05 (0.15)] | no / no |
| pooled raw: all_gbt − ActProbe (ens) (§5.11) | -0.38 | [-2.30, +1.62] | [-2.25, +1.53] | +0.05 / -0.08 | [-2.26 (0.06), +1.53 (0.06)] | no / no | [-3.48, +2.28] | [-3.23, +1.53] | +0.25 / -0.75 | [-3.05 (0.06), +1.65 (0.08)] | no / no |
| pooled raw: all_gbt − ActProbe (seed mean) | -0.06 | [-1.91, +1.92] | [-1.90, +1.77] | +0.01 / -0.15 | [-1.90 (0.06), +1.81 (0.06)] | no / no | [-3.22, +2.51] | [-2.87, +1.80] | +0.35 / -0.71 | [-2.70 (0.08), +1.93 (0.08)] | no / no |
| pooled raw: all_gbt − SAFE-LSTM (ens) | +4.17 | [+1.68, +6.86] | [+1.60, +6.95] | -0.08 / +0.09 | [+1.58 (0.07), +6.84 (0.08)] | no / no | [-1.43, +8.38] | [-1.11, +8.42] | +0.32 / +0.05 | [-0.80 (0.18), +8.47 (0.14)] | no / no |
| pooled raw: all_gbt − SAFE-MLP (ens) | +2.35 | [-0.22, +5.12] | [-0.25, +5.06] | -0.03 / -0.06 | [-0.28 (0.09), +4.99 (0.10)] | no / no | [-2.98, +5.87] | [-2.45, +5.78] | +0.52 / -0.09 | [-2.29 (0.12), +5.90 (0.11)] | no / no |
| pooled raw: all_gbt − STAC-Single | +4.81 | [+3.13, +6.66] | [+3.03, +6.72] | -0.10 / +0.06 | [+3.07 (0.06), +6.65 (0.07)] | no / no | [+2.77, +7.67] | [+2.44, +7.91] | -0.33 / +0.24 | [+2.48 (0.06), +7.81 (0.10)] | no / no |
| pooled raw: all_stack − ActProbe (ens) | -1.56 | [-3.49, +0.57] | [-3.46, +0.48] | +0.03 / -0.10 | [-3.47 (0.04), +0.39 (0.06)] | no / no | [-4.94, +1.20] | [-4.62, +0.57] | +0.32 / -0.63 | [-4.57 (0.08), +0.74 (0.07)] | no / no |
| pooled raw: all_stack − ActProbe (seed mean) | -1.24 | [-3.13, +0.88] | [-3.10, +0.72] | +0.04 / -0.15 | [-3.13 (0.05), +0.67 (0.06)] | no / no | [-4.71, +1.45] | [-4.29, +0.85] | +0.42 / -0.60 | [-4.22 (0.08), +1.01 (0.08)] | no / no |
| pooled raw: all_stack − SAFE-LSTM (ens) | +2.99 | [+0.42, +5.82] | [+0.35, +5.88] | -0.07 / +0.06 | [+0.31 (0.07), +5.73 (0.07)] | no / no | [-2.79, +7.35] | [-2.57, +7.48] | +0.22 / +0.13 | [-2.28 (0.21), +7.47 (0.12)] | no / no |
| pooled raw: all_stack − SAFE-MLP (ens) | +1.16 | [-1.46, +4.03] | [-1.43, +3.94] | +0.02 / -0.10 | [-1.54 (0.08), +3.90 (0.09)] | no / no | [-4.43, +5.04] | [-3.87, +4.80] | +0.56 / -0.24 | [-3.69 (0.17), +4.89 (0.10)] | no / no |
| pooled raw: all_stack − STAC-Single | +3.63 | [+2.29, +5.16] | [+2.20, +5.20] | -0.08 / +0.04 | [+2.21 (0.04), +5.16 (0.05)] | no / no | [+1.78, +6.12] | [+1.75, +6.25] | -0.03 / +0.13 | [+1.73 (0.05), +6.18 (0.09)] | no / no |
| pooled both with prior: all_gbt − ActProbe (ens) (§5.11) | +1.56 | [+0.27, +2.95] | [+0.32, +2.94] | +0.04 / -0.01 | [+0.32 (0.02), +2.91 (0.05)] | no / no | [+0.28, +2.84] | [+0.17, +2.98] | -0.11 / +0.14 | [+0.12 (0.05), +2.99 (0.05)] | no / no |
| pooled both with prior: all_gbt − ActProbe (seed mean) | +1.76 | [+0.51, +3.10] | [+0.58, +3.10] | +0.08 / -0.01 | [+0.56 (0.03), +3.06 (0.05)] | no / no | [+0.46, +2.98] | [+0.30, +3.20] | -0.15 / +0.22 | [+0.24 (0.06), +3.22 (0.05)] | no / no |
| pooled both with prior: all_gbt − SAFE-LSTM (ens) | +5.69 | [+3.71, +7.85] | [+3.66, +7.90] | -0.05 / +0.05 | [+3.57 (0.04), +7.88 (0.06)] | no / no | [+2.26, +8.44] | [+1.71, +9.34] | -0.55 / +0.89 | [+1.83 (0.10), +9.29 (0.09)] | no / no |
| pooled both with prior: all_gbt − SAFE-MLP (ens) | +5.26 | [+3.38, +7.34] | [+3.32, +7.38] | -0.06 / +0.03 | [+3.26 (0.04), +7.35 (0.07)] | no / no | [+2.05, +7.54] | [+1.59, +8.35] | -0.46 / +0.81 | [+1.77 (0.13), +8.35 (0.08)] | no / no |
| pooled both with prior: all_gbt − STAC-Single | +1.76 | [+0.55, +3.08] | [+0.57, +3.09] | +0.02 / +0.01 | [+0.54 (0.03), +3.06 (0.04)] | no / no | [+0.47, +3.20] | [+0.23, +3.30] | -0.25 / +0.10 | [+0.25 (0.04), +3.29 (0.05)] | no / no |
| pooled both with prior: all_stack − ActProbe (ens) | +1.07 | [+0.17, +2.03] | [+0.17, +2.07] | +0.00 / +0.03 | [+0.15 (0.03), +2.04 (0.03)] | no / no | [+0.20, +2.13] | [+0.09, +2.35] | -0.11 / +0.22 | [+0.07 (0.04), +2.30 (0.05)] | no / no |
| pooled both with prior: all_stack − ActProbe (seed mean) | +1.27 | [+0.41, +2.18] | [+0.40, +2.20] | -0.01 / +0.02 | [+0.40 (0.03), +2.19 (0.02)] | no / no | [+0.46, +2.23] | [+0.30, +2.53] | -0.16 / +0.30 | [+0.25 (0.03), +2.49 (0.04)] | no / no |
| pooled both with prior: all_stack − SAFE-LSTM (ens) | +5.20 | [+3.35, +7.27] | [+3.21, +7.30] | -0.14 / +0.03 | [+3.20 (0.05), +7.27 (0.06)] | no / no | [+2.16, +7.92] | [+1.62, +8.59] | -0.53 / +0.67 | [+1.77 (0.09), +8.63 (0.11)] | no / no |
| pooled both with prior: all_stack − SAFE-MLP (ens) | +4.77 | [+3.01, +6.67] | [+2.95, +6.70] | -0.06 / +0.03 | [+2.91 (0.04), +6.68 (0.07)] | no / no | [+1.96, +7.00] | [+1.58, +7.64] | -0.38 / +0.64 | [+1.70 (0.08), +7.75 (0.09)] | no / no |
| pooled both with prior: all_stack − STAC-Single | +1.27 | [+0.53, +2.06] | [+0.53, +2.11] | -0.00 / +0.05 | [+0.50 (0.02), +2.09 (0.02)] | no / no | [+0.41, +2.42] | [+0.37, +2.44] | -0.04 / +0.02 | [+0.38 (0.03), +2.42 (0.04)] | no / no |
| pooled row with prior vs ref raw: all_gbt − ActProbe (ens) (§5.11) | +1.46 | [+0.17, +2.85] | [+0.23, +2.87] | +0.06 / +0.03 | [+0.20 (0.03), +2.84 (0.04)] | no / no | [+0.39, +2.61] | [+0.21, +2.92] | -0.17 / +0.31 | [+0.16 (0.05), +2.92 (0.06)] | no / no |
| pooled row with prior vs ref raw: all_gbt − ActProbe (seed mean) | +1.77 | [+0.52, +3.08] | [+0.59, +3.09] | +0.06 / +0.01 | [+0.56 (0.02), +3.09 (0.05)] | no / no | [+0.73, +2.96] | [+0.50, +3.24] | -0.23 / +0.28 | [+0.47 (0.04), +3.23 (0.05)] | no / no |
| pooled row with prior vs ref raw: all_gbt − SAFE-LSTM (ens) | +6.01 | [+3.60, +8.51] | [+3.58, +8.49] | -0.03 / -0.02 | [+3.59 (0.08), +8.47 (0.08)] | no / no | [+2.25, +9.43] | [+1.90, +10.04] | -0.35 / +0.61 | [+2.06 (0.12), +10.00 (0.13)] | no / no |
| pooled row with prior vs ref raw: all_gbt − SAFE-MLP (ens) | +4.18 | [+1.72, +6.79] | [+1.64, +6.79] | -0.07 / -0.00 | [+1.61 (0.07), +6.79 (0.09)] | no / no | [+0.28, +7.39] | [+0.30, +7.62] | +0.02 / +0.23 | [+0.34 (0.11), +7.68 (0.06)] | no / no |
| pooled row with prior vs ref raw: all_gbt − STAC-Single | +6.65 | [+4.85, +8.50] | [+4.85, +8.46] | -0.00 / -0.04 | [+4.89 (0.05), +8.43 (0.06)] | no / no | [+3.67, +11.34] | [+3.63, +11.19] | -0.04 / -0.15 | [+3.50 (0.07), +11.22 (0.17)] | no / no |
| pooled row with prior vs ref raw: all_stack − ActProbe (ens) | +0.97 | [+0.02, +2.00] | [-0.06, +2.08] | -0.07 / +0.08 | [-0.05 (0.04), +2.02 (0.03)] | **yes** / **yes** | [+0.14, +2.23] | [-0.05, +2.50] | -0.18 / +0.27 | [-0.06 (0.03), +2.39 (0.06)] | **yes** / **yes** |
| pooled row with prior vs ref raw: all_stack − ActProbe (seed mean) | +1.28 | [+0.39, +2.23] | [+0.32, +2.27] | -0.06 / +0.04 | [+0.31 (0.03), +2.26 (0.03)] | no / no | [+0.51, +2.49] | [+0.31, +2.76] | -0.20 / +0.27 | [+0.29 (0.03), +2.70 (0.04)] | no / no |
| pooled row with prior vs ref raw: all_stack − SAFE-LSTM (ens) | +5.52 | [+3.09, +8.07] | [+2.99, +8.06] | -0.10 / -0.01 | [+3.01 (0.08), +8.05 (0.07)] | no / no | [+1.97, +8.82] | [+1.81, +9.39] | -0.15 / +0.56 | [+1.91 (0.13), +9.43 (0.13)] | no / no |
| pooled row with prior vs ref raw: all_stack − SAFE-MLP (ens) | +3.69 | [+1.07, +6.43] | [+0.84, +6.39] | -0.23 / -0.04 | [+1.01 (0.10), +6.39 (0.10)] | no / no | [-0.20, +6.90] | [+0.16, +7.16] | +0.35 / +0.25 | [+0.10 (0.07), +7.23 (0.08)] | **yes** / **yes** |
| pooled row with prior vs ref raw: all_stack − STAC-Single | +6.16 | [+4.31, +8.07] | [+4.22, +7.98] | -0.09 / -0.08 | [+4.31 (0.05), +8.02 (0.05)] | no / no | [+2.80, +11.38] | [+3.05, +11.12] | +0.24 / -0.26 | [+2.82 (0.08), +11.06 (0.19)] | no / no |

### unseen, levels

| quantity | point | scene: registered | independent | change | 20 x 2,000 (sd) | Z | task: registered | independent | change | 20 x 2,000 (sd) | Z |
|---|---|---|---|---|---|---|---|---|---|---|---|
| same-task q.25: all_gbt | +73.05 | [+70.04, +75.85] | [+69.96, +75.91] | -0.08 / +0.06 | [+70.15 (0.10), +75.88 (0.08)] | no / no | [+67.87, +77.57] | [+67.02, +78.03] | -0.85 / +0.45 | [+67.30 (0.15), +78.49 (0.16)] | no / no |
| same-task q.25: all_stack | +72.85 | [+69.67, +75.90] | [+69.51, +75.86] | -0.16 / -0.04 | [+69.77 (0.07), +75.84 (0.09)] | no / no | [+68.12, +76.94] | [+66.65, +77.77] | -1.48 / +0.83 | [+66.86 (0.14), +78.21 (0.14)] | no / no |
| same-task q.25: STAC-Single | +72.58 | [+69.44, +75.61] | [+69.36, +75.70] | -0.08 / +0.09 | [+69.46 (0.08), +75.62 (0.11)] | no / no | [+67.83, +76.77] | [+66.15, +77.69] | -1.68 / +0.92 | [+66.42 (0.17), +77.80 (0.18)] | no / no |
| same-task q.25: lookup table | +50.00 | [+50.00, +50.00] | [+50.00, +50.00] | +0.00 / +0.00 | [+50.00 (0.00), +50.00 (0.00)] | no / no | [+50.00, +50.00] | [+50.00, +50.00] | +0.00 / +0.00 | [+50.00 (0.00), +50.00 (0.00)] | no / no |
| same-task q.25: ActProbe (ens) | +70.49 | [+67.34, +73.65] | [+67.21, +73.65] | -0.13 / -0.00 | [+67.26 (0.11), +73.59 (0.06)] | no / no | [+65.41, +75.79] | [+64.42, +75.49] | -0.98 / -0.31 | [+64.66 (0.15), +75.68 (0.13)] | no / no |
| same-task q.25: ActProbe (seed mean) | +71.13 | [+68.21, +73.91] | [+68.24, +73.88] | +0.03 / -0.03 | [+68.20 (0.11), +73.95 (0.07)] | no / no | [+66.64, +75.95] | [+65.68, +75.70] | -0.96 / -0.24 | [+65.77 (0.14), +75.94 (0.16)] | no / no |
| same-task q.25: SAFE-MLP (ens) | +66.32 | [+63.35, +69.28] | [+63.14, +69.26] | -0.21 / -0.03 | [+63.23 (0.08), +69.33 (0.10)] | no / no | [+60.37, +71.29] | [+61.10, +70.79] | +0.74 / -0.50 | [+61.25 (0.13), +71.06 (0.17)] | no / no |
| same-task q.25: SAFE-MLP (seed mean) | +64.06 | [+61.35, +66.77] | [+61.23, +66.74] | -0.11 / -0.04 | [+61.24 (0.07), +66.83 (0.06)] | no / no | [+59.08, +68.38] | [+59.65, +68.37] | +0.57 / -0.01 | [+59.65 (0.15), +68.44 (0.19)] | no / no |
| same-task q.25: SAFE-LSTM (ens) | +61.14 | [+57.41, +64.57] | [+57.37, +64.65] | -0.04 / +0.07 | [+57.66 (0.11), +64.63 (0.12)] | no / no | [+56.42, +66.04] | [+55.76, +66.68] | -0.66 / +0.64 | [+55.68 (0.13), +66.79 (0.17)] | no / no |
| same-task q.25: SAFE-LSTM (seed mean) | +60.40 | [+57.11, +63.47] | [+56.95, +63.53] | -0.16 / +0.06 | [+57.25 (0.11), +63.54 (0.12)] | no / no | [+56.50, +64.80] | [+56.29, +64.52] | -0.21 / -0.28 | [+56.26 (0.12), +64.74 (0.14)] | no / no |
| same-task q.50: all_gbt | +85.68 | [+82.76, +88.39] | [+82.90, +88.27] | +0.14 / -0.12 | [+82.96 (0.10), +88.20 (0.08)] | no / no | [+76.48, +89.92] | [+74.89, +89.91] | -1.60 / -0.01 | [+74.68 (0.33), +90.17 (0.14)] | no / no |
| same-task q.50: all_stack | +85.90 | [+82.91, +88.64] | [+83.10, +88.46] | +0.19 / -0.18 | [+83.14 (0.09), +88.47 (0.06)] | no / no | [+76.92, +90.01] | [+75.09, +90.16] | -1.84 / +0.15 | [+74.93 (0.39), +90.34 (0.15)] | no / no |
| same-task q.50: STAC-Single | +86.11 | [+83.34, +88.84] | [+83.32, +88.69] | -0.02 / -0.15 | [+83.32 (0.08), +88.66 (0.05)] | no / no | [+77.09, +90.04] | [+75.37, +90.19] | -1.72 / +0.15 | [+75.26 (0.34), +90.35 (0.14)] | no / no |
| same-task q.50: lookup table | +50.00 | [+50.00, +50.00] | [+50.00, +50.00] | +0.00 / +0.00 | [+50.00 (0.00), +50.00 (0.00)] | no / no | [+50.00, +50.00] | [+50.00, +50.00] | +0.00 / +0.00 | [+50.00 (0.00), +50.00 (0.00)] | no / no |
| same-task q.50: ActProbe (ens) | +83.50 | [+79.50, +87.09] | [+79.71, +86.85] | +0.21 / -0.24 | [+79.66 (0.11), +86.89 (0.09)] | no / no | [+74.62, +87.63] | [+72.99, +87.68] | -1.63 / +0.05 | [+72.74 (0.39), +87.78 (0.12)] | no / no |
| same-task q.50: ActProbe (seed mean) | +83.36 | [+79.99, +86.56] | [+80.20, +86.26] | +0.21 / -0.30 | [+80.05 (0.09), +86.38 (0.09)] | no / no | [+73.54, +87.65] | [+71.67, +87.65] | -1.88 / -0.00 | [+71.56 (0.40), +87.80 (0.14)] | no / no |
| same-task q.50: SAFE-MLP (ens) | +79.09 | [+75.66, +82.34] | [+75.74, +82.23] | +0.08 / -0.12 | [+75.76 (0.10), +82.27 (0.08)] | no / no | [+73.27, +81.95] | [+71.25, +83.39] | -2.01 / +1.43 | [+71.30 (0.23), +83.47 (0.10)] | no / no |
| same-task q.50: SAFE-MLP (seed mean) | +76.90 | [+73.65, +79.94] | [+73.84, +79.97] | +0.18 / +0.03 | [+73.79 (0.13), +79.91 (0.06)] | no / no | [+71.82, +79.81] | [+70.50, +80.94] | -1.32 / +1.13 | [+70.40 (0.20), +81.16 (0.10)] | no / no |
| same-task q.50: SAFE-LSTM (ens) | +78.78 | [+74.80, +82.26] | [+75.04, +82.24] | +0.25 / -0.02 | [+74.97 (0.12), +82.30 (0.12)] | no / no | [+73.38, +81.46] | [+71.17, +83.43] | -2.21 / +1.97 | [+71.23 (0.25), +83.44 (0.13)] | no / no |
| same-task q.50: SAFE-LSTM (seed mean) | +78.30 | [+74.65, +81.55] | [+74.75, +81.62] | +0.11 / +0.07 | [+74.79 (0.09), +81.60 (0.12)] | no / no | [+72.82, +81.19] | [+71.03, +82.87] | -1.79 / +1.68 | [+70.85 (0.28), +82.94 (0.14)] | no / no |
| pooled (no prior): all_gbt | +75.08 | [+72.62, +77.47] | [+72.40, +77.70] | -0.22 / +0.23 | [+72.42 (0.09), +77.73 (0.08)] | no / no | [+63.99, +81.03] | [+64.67, +82.78] | +0.68 / +1.75 | [+65.01 (0.30), +83.36 (0.24)] | no / no |
| pooled (no prior): all_stack | +74.97 | [+72.13, +77.48] | [+71.98, +77.84] | -0.15 / +0.36 | [+72.08 (0.10), +77.81 (0.09)] | no / no | [+65.43, +80.61] | [+64.90, +82.24] | -0.53 / +1.64 | [+64.89 (0.30), +82.70 (0.20)] | no / no |
| pooled (no prior): STAC-Single | +74.53 | [+71.63, +77.31] | [+71.63, +77.41] | -0.00 / +0.10 | [+71.66 (0.07), +77.37 (0.12)] | no / no | [+65.71, +79.80] | [+64.47, +81.53] | -1.24 / +1.73 | [+64.68 (0.26), +82.03 (0.22)] | no / no |
| pooled (no prior): lookup table | +50.00 | [+50.00, +50.00] | [+50.00, +50.00] | +0.00 / +0.00 | [+50.00 (0.00), +50.00 (0.00)] | no / no | [+50.00, +50.00] | [+50.00, +50.00] | +0.00 / +0.00 | [+50.00 (0.00), +50.00 (0.00)] | no / no |
| pooled (no prior): ActProbe (ens) | +70.37 | [+67.45, +73.29] | [+67.45, +73.30] | -0.00 / +0.01 | [+67.34 (0.08), +73.33 (0.10)] | no / no | [+62.39, +74.86] | [+59.37, +79.27] | -3.02 / +4.41 | [+59.32 (0.32), +79.57 (0.24)] | no / no |
| pooled (no prior): ActProbe (seed mean) | +70.33 | [+67.45, +73.13] | [+67.48, +73.13] | +0.02 / +0.01 | [+67.40 (0.07), +73.19 (0.10)] | no / no | [+62.84, +74.91] | [+59.78, +79.09] | -3.06 / +4.18 | [+59.60 (0.28), +79.49 (0.26)] | no / no |
| pooled (no prior): SAFE-MLP (ens) | +66.44 | [+63.69, +69.15] | [+63.63, +68.95] | -0.06 / -0.21 | [+63.67 (0.07), +69.16 (0.08)] | no / no | [+58.91, +71.57] | [+57.85, +73.63] | -1.06 / +2.06 | [+58.05 (0.19), +74.08 (0.15)] | no / no |
| pooled (no prior): SAFE-MLP (seed mean) | +64.53 | [+62.01, +67.06] | [+61.88, +66.93] | -0.13 / -0.13 | [+61.95 (0.06), +67.08 (0.08)] | no / no | [+57.54, +69.35] | [+56.47, +71.66] | -1.08 / +2.31 | [+56.42 (0.18), +72.10 (0.18)] | no / no |
| pooled (no prior): SAFE-LSTM (ens) | +58.83 | [+55.28, +62.32] | [+55.43, +62.06] | +0.15 / -0.26 | [+55.53 (0.10), +62.08 (0.08)] | no / no | [+53.17, +67.28] | [+51.46, +67.28] | -1.71 / +0.00 | [+51.51 (0.21), +67.28 (0.20)] | no / no |
| pooled (no prior): SAFE-LSTM (seed mean) | +57.56 | [+54.33, +60.70] | [+54.48, +60.42] | +0.15 / -0.28 | [+54.58 (0.07), +60.45 (0.08)] | no / no | [+51.83, +66.85] | [+51.77, +65.51] | -0.06 / -1.33 | [+51.64 (0.16), +65.57 (0.19)] | no / no |
| pooled + prior: all_gbt | +75.08 | [+72.62, +77.47] | [+72.40, +77.70] | -0.22 / +0.23 | [+72.42 (0.09), +77.73 (0.08)] | no / no | [+63.99, +81.03] | [+64.67, +82.78] | +0.68 / +1.75 | [+65.01 (0.30), +83.36 (0.24)] | no / no |
| pooled + prior: all_stack | +74.97 | [+72.13, +77.48] | [+71.98, +77.84] | -0.15 / +0.36 | [+72.08 (0.10), +77.81 (0.09)] | no / no | [+65.43, +80.61] | [+64.90, +82.24] | -0.53 / +1.64 | [+64.89 (0.30), +82.70 (0.20)] | no / no |
| pooled + prior: STAC-Single | +74.53 | [+71.63, +77.31] | [+71.63, +77.41] | -0.00 / +0.10 | [+71.66 (0.07), +77.37 (0.12)] | no / no | [+65.71, +79.80] | [+64.47, +81.53] | -1.24 / +1.73 | [+64.68 (0.26), +82.03 (0.22)] | no / no |
| pooled + prior: lookup table | +50.00 | [+50.00, +50.00] | [+50.00, +50.00] | +0.00 / +0.00 | [+50.00 (0.00), +50.00 (0.00)] | no / no | [+50.00, +50.00] | [+50.00, +50.00] | +0.00 / +0.00 | [+50.00 (0.00), +50.00 (0.00)] | no / no |
| pooled + prior: ActProbe (ens) | +70.37 | [+67.45, +73.29] | [+67.45, +73.30] | -0.00 / +0.01 | [+67.34 (0.08), +73.33 (0.10)] | no / no | [+62.39, +74.86] | [+59.37, +79.27] | -3.02 / +4.41 | [+59.32 (0.32), +79.57 (0.24)] | no / no |
| pooled + prior: ActProbe (seed mean) | +70.33 | [+67.45, +73.13] | [+67.48, +73.13] | +0.02 / +0.01 | [+67.40 (0.07), +73.19 (0.10)] | no / no | [+62.84, +74.91] | [+59.78, +79.09] | -3.06 / +4.18 | [+59.60 (0.28), +79.49 (0.26)] | no / no |
| pooled + prior: SAFE-MLP (ens) | +66.44 | [+63.69, +69.15] | [+63.63, +68.95] | -0.06 / -0.21 | [+63.67 (0.07), +69.16 (0.08)] | no / no | [+58.91, +71.57] | [+57.85, +73.63] | -1.06 / +2.06 | [+58.05 (0.19), +74.08 (0.15)] | no / no |
| pooled + prior: SAFE-MLP (seed mean) | +64.53 | [+62.01, +67.05] | [+61.87, +66.92] | -0.13 / -0.13 | [+61.95 (0.06), +67.08 (0.08)] | no / no | [+57.54, +69.34] | [+56.47, +71.65] | -1.08 / +2.30 | [+56.41 (0.18), +72.10 (0.18)] | no / no |
| pooled + prior: SAFE-LSTM (ens) | +58.83 | [+55.28, +62.32] | [+55.43, +62.06] | +0.15 / -0.26 | [+55.53 (0.10), +62.08 (0.08)] | no / no | [+53.17, +67.28] | [+51.46, +67.28] | -1.71 / +0.00 | [+51.51 (0.21), +67.28 (0.20)] | no / no |
| pooled + prior: SAFE-LSTM (seed mean) | +57.56 | [+54.33, +60.70] | [+54.48, +60.42] | +0.15 / -0.28 | [+54.58 (0.07), +60.45 (0.08)] | no / no | [+51.83, +66.85] | [+51.77, +65.51] | -0.06 / -1.33 | [+51.64 (0.16), +65.57 (0.19)] | no / no |

### unseen, differences

| quantity | point | scene: registered | independent | change | 20 x 2,000 (sd) | Z | task: registered | independent | change | 20 x 2,000 (sd) | Z |
|---|---|---|---|---|---|---|---|---|---|---|---|
| same-task q.25: all_gbt − STAC-Single (§5.11) | +0.47 | [-1.60, +2.50] | [-1.53, +2.54] | +0.07 / +0.04 | [-1.56 (0.06), +2.48 (0.06)] | no / no | [-2.39, +4.06] | [-2.06, +3.48] | +0.33 / -0.58 | [-2.01 (0.05), +3.41 (0.09)] | no / no |
| same-task q.25: all_gbt − ActProbe (ens) (§5.11) | +2.57 | [-0.20, +5.43] | [-0.41, +5.46] | -0.21 / +0.03 | [-0.24 (0.09), +5.44 (0.11)] | no / no | [-0.64, +6.06] | [-0.62, +5.61] | +0.02 / -0.45 | [-0.43 (0.11), +5.73 (0.14)] | no / no |
| same-task q.25: all_gbt − ActProbe (seed mean) (§5.11) | +1.93 | [-0.57, +4.44] | [-0.70, +4.46] | -0.12 / +0.02 | [-0.55 (0.08), +4.44 (0.10)] | no / no | [-0.90, +5.15] | [-0.78, +4.52] | +0.12 / -0.63 | [-0.64 (0.08), +4.69 (0.12)] | no / no |
| same-task q.25: all_gbt − SAFE-MLP (ens) | +6.74 | [+3.07, +10.29] | [+3.22, +10.17] | +0.14 / -0.12 | [+3.29 (0.13), +10.18 (0.08)] | no / no | [+2.57, +10.97] | [+2.71, +11.02] | +0.14 / +0.06 | [+2.73 (0.09), +11.13 (0.12)] | no / no |
| same-task q.25: all_gbt − SAFE-LSTM (ens) (§5.11) | +11.91 | [+7.56, +16.17] | [+7.84, +16.10] | +0.28 / -0.06 | [+7.81 (0.10), +15.98 (0.12)] | no / no | [+5.92, +16.84] | [+6.32, +17.53] | +0.40 / +0.69 | [+6.47 (0.12), +17.50 (0.14)] | no / no |
| same-task q.25: all_gbt − SAFE-LSTM (seed mean) | +12.65 | [+8.74, +16.60] | [+8.80, +16.47] | +0.06 / -0.13 | [+8.78 (0.11), +16.47 (0.14)] | no / no | [+6.73, +17.35] | [+7.57, +17.09] | +0.84 / -0.26 | [+7.76 (0.14), +17.38 (0.11)] | no / no |
| same-task q.25: all_stack − STAC-Single (§5.11) | +0.27 | [-1.45, +1.85] | [-1.25, +1.76] | +0.20 / -0.09 | [-1.30 (0.05), +1.84 (0.05)] | no / no | [-1.29, +2.16] | [-1.32, +2.07] | -0.03 / -0.09 | [-1.30 (0.03), +2.14 (0.05)] | no / no |
| same-task q.25: all_stack − ActProbe (ens) | +2.37 | [-0.31, +5.06] | [-0.38, +5.07] | -0.06 / +0.01 | [-0.32 (0.08), +5.14 (0.09)] | no / no | [+0.02, +5.03] | [-0.54, +5.09] | -0.55 / +0.06 | [-0.54 (0.11), +5.16 (0.11)] | **yes** / **yes** |
| same-task q.25: all_stack − ActProbe (seed mean) | +1.73 | [-0.69, +4.04] | [-0.73, +4.22] | -0.04 / +0.17 | [-0.59 (0.06), +4.09 (0.07)] | no / no | [-0.21, +3.98] | [-0.82, +3.93] | -0.60 / -0.06 | [-0.76 (0.08), +4.12 (0.10)] | no / no |
| same-task q.25: all_stack − SAFE-MLP (ens) | +6.54 | [+2.88, +10.01] | [+3.08, +9.96] | +0.20 / -0.05 | [+3.08 (0.11), +10.03 (0.09)] | no / no | [+3.13, +9.56] | [+2.43, +10.40] | -0.70 / +0.84 | [+2.43 (0.13), +10.50 (0.09)] | no / no |
| same-task q.25: all_stack − SAFE-LSTM (ens) | +11.71 | [+7.34, +15.90] | [+7.66, +15.87] | +0.32 / -0.03 | [+7.61 (0.12), +15.79 (0.13)] | no / no | [+6.65, +15.90] | [+6.27, +17.06] | -0.39 / +1.16 | [+6.31 (0.13), +17.09 (0.14)] | no / no |
| same-task q.25: all_stack − SAFE-LSTM (seed mean) | +12.45 | [+8.48, +16.33] | [+8.54, +16.37] | +0.06 / +0.04 | [+8.56 (0.12), +16.30 (0.16)] | no / no | [+7.35, +16.64] | [+7.26, +16.72] | -0.08 / +0.08 | [+7.49 (0.15), +16.96 (0.15)] | no / no |
| same-task q.25: ActProbe (ens) − STAC-Single (§5.11) | -2.10 | [-4.68, +0.39] | [-4.85, +0.55] | -0.17 / +0.16 | [-4.73 (0.09), +0.45 (0.07)] | no / no | [-4.23, +0.18] | [-4.60, +0.75] | -0.37 / +0.57 | [-4.66 (0.09), +0.81 (0.12)] | no / no |
| same-task q.25: ActProbe (seed mean) − STAC-Single | -1.46 | [-3.63, +0.76] | [-3.73, +0.78] | -0.11 / +0.02 | [-3.69 (0.07), +0.73 (0.04)] | no / no | [-3.29, +0.38] | [-3.61, +1.12] | -0.33 / +0.74 | [-3.66 (0.08), +1.12 (0.11)] | no / no |
| same-task q.25: SAFE-LSTM (ens) − STAC-Single (§5.11) | -11.44 | [-15.56, -7.33] | [-15.62, -7.63] | -0.06 / -0.31 | [-15.52 (0.09), -7.33 (0.12)] | no / no | [-15.49, -6.96] | [-16.88, -5.59] | -1.39 / +1.37 | [-17.02 (0.13), -5.82 (0.14)] | no / no |
| same-task q.25: SAFE-MLP (ens) − STAC-Single | -6.27 | [-10.01, -2.55] | [-9.79, -2.70] | +0.22 / -0.15 | [-9.92 (0.11), -2.67 (0.11)] | no / no | [-9.68, -2.62] | [-10.43, -1.56] | -0.75 / +1.06 | [-10.47 (0.08), -1.61 (0.12)] | no / no |
| same-task q.50: all_gbt − STAC-Single | -0.43 | [-1.61, +0.75] | [-1.65, +0.80] | -0.04 / +0.06 | [-1.62 (0.03), +0.81 (0.05)] | no / no | [-1.31, +0.37] | [-1.12, +0.29] | +0.19 / -0.08 | [-1.14 (0.02), +0.35 (0.03)] | no / no |
| same-task q.50: all_gbt − ActProbe (ens) | +2.18 | [-0.31, +5.00] | [-0.34, +5.02] | -0.04 / +0.01 | [-0.24 (0.07), +5.01 (0.12)] | no / no | [-0.48, +6.12] | [-0.45, +5.50] | +0.03 / -0.62 | [-0.55 (0.10), +5.62 (0.17)] | no / no |
| same-task q.50: all_gbt − ActProbe (seed mean) | +2.32 | [+0.31, +4.55] | [+0.25, +4.57] | -0.06 / +0.02 | [+0.30 (0.06), +4.54 (0.11)] | no / no | [-0.31, +6.70] | [-0.07, +6.34] | +0.24 / -0.36 | [-0.17 (0.06), +6.28 (0.21)] | no / no |
| same-task q.50: all_gbt − SAFE-MLP (ens) | +6.59 | [+3.93, +9.48] | [+3.90, +9.23] | -0.03 / -0.24 | [+3.87 (0.09), +9.40 (0.09)] | no / no | [+1.45, +9.55] | [+0.65, +9.63] | -0.80 / +0.08 | [+0.45 (0.43), +9.60 (0.10)] | no / no |
| same-task q.50: all_gbt − SAFE-LSTM (ens) | +6.90 | [+3.98, +10.11] | [+3.78, +10.18] | -0.19 / +0.08 | [+3.84 (0.09), +10.09 (0.10)] | no / no | [+0.69, +10.11] | [-0.13, +10.03] | -0.82 / -0.08 | [-0.20 (0.40), +10.03 (0.09)] | **yes** / **yes** |
| same-task q.50: all_gbt − SAFE-LSTM (seed mean) | +7.38 | [+4.60, +10.30] | [+4.42, +10.36] | -0.18 / +0.06 | [+4.51 (0.11), +10.34 (0.09)] | no / no | [+1.18, +10.41] | [+0.28, +10.39] | -0.90 / -0.02 | [+0.28 (0.40), +10.36 (0.10)] | no / no |
| same-task q.50: all_stack − STAC-Single | -0.20 | [-1.14, +0.67] | [-1.12, +0.71] | +0.02 / +0.04 | [-1.10 (0.02), +0.72 (0.04)] | no / no | [-0.94, +0.45] | [-0.85, +0.34] | +0.09 / -0.11 | [-0.86 (0.03), +0.36 (0.02)] | no / no |
| same-task q.50: all_stack − ActProbe (ens) | +2.40 | [-0.00, +5.21] | [-0.00, +5.33] | -0.00 / +0.12 | [+0.06 (0.06), +5.21 (0.13)] | no / **yes** | [-0.21, +6.52] | [-0.13, +5.60] | +0.08 / -0.92 | [-0.17 (0.06), +5.72 (0.16)] | no / no |
| same-task q.50: all_stack − ActProbe (seed mean) | +2.54 | [+0.61, +4.71] | [+0.57, +4.73] | -0.04 / +0.01 | [+0.65 (0.05), +4.64 (0.08)] | no / no | [-0.04, +7.10] | [+0.24, +6.39] | +0.29 / -0.72 | [+0.20 (0.06), +6.34 (0.15)] | **yes** / **yes** |
| same-task q.50: all_stack − SAFE-MLP (ens) | +6.81 | [+4.25, +9.56] | [+4.25, +9.56] | +0.00 / +0.00 | [+4.15 (0.07), +9.59 (0.10)] | no / no | [+1.70, +9.79] | [+0.56, +9.79] | -1.13 / -0.00 | [+0.51 (0.47), +9.75 (0.09)] | no / no |
| same-task q.50: all_stack − SAFE-LSTM (ens) | +7.12 | [+4.32, +10.24] | [+4.19, +10.31] | -0.13 / +0.07 | [+4.15 (0.10), +10.24 (0.09)] | no / no | [+1.00, +10.30] | [+0.03, +10.30] | -0.97 / +0.00 | [-0.12 (0.44), +10.27 (0.08)] | no / **yes** |
| same-task q.50: all_stack − SAFE-LSTM (seed mean) | +7.60 | [+4.99, +10.47] | [+4.80, +10.57] | -0.19 / +0.10 | [+4.80 (0.12), +10.48 (0.07)] | no / no | [+1.44, +10.62] | [+0.45, +10.66] | -1.00 / +0.04 | [+0.35 (0.45), +10.62 (0.08)] | no / no |
| same-task q.50: ActProbe (ens) − STAC-Single | -2.60 | [-5.35, -0.17] | [-5.45, -0.21] | -0.10 / -0.04 | [-5.40 (0.12), -0.25 (0.07)] | no / no | [-6.24, -0.50] | [-5.70, -0.24] | +0.54 / +0.26 | [-5.74 (0.13), -0.18 (0.09)] | no / no |
| same-task q.50: ActProbe (seed mean) − STAC-Single | -2.75 | [-4.93, -0.79] | [-4.95, -0.77] | -0.02 / +0.02 | [-4.88 (0.08), -0.82 (0.04)] | no / no | [-6.88, -0.65] | [-6.39, -0.63] | +0.49 / +0.03 | [-6.39 (0.18), -0.63 (0.05)] | no / no |
| same-task q.50: SAFE-LSTM (ens) − STAC-Single | -7.33 | [-10.44, -4.40] | [-10.62, -4.42] | -0.18 / -0.02 | [-10.44 (0.08), -4.35 (0.09)] | no / no | [-10.40, -1.12] | [-10.61, -0.09] | -0.22 / +1.03 | [-10.49 (0.09), -0.05 (0.45)] | no / no |
| same-task q.50: SAFE-MLP (ens) − STAC-Single | -7.02 | [-9.75, -4.46] | [-9.77, -4.42] | -0.02 / +0.04 | [-9.77 (0.10), -4.34 (0.08)] | no / no | [-9.87, -2.14] | [-10.02, -0.89] | -0.15 / +1.25 | [-9.89 (0.10), -0.80 (0.44)] | no / no |
| pooled raw: all_gbt − ActProbe (ens) (§5.11) | +4.71 | [+2.16, +7.28] | [+2.08, +7.36] | -0.09 / +0.08 | [+2.21 (0.06), +7.33 (0.08)] | no / no | [-3.68, +7.05] | [-3.67, +9.75] | +0.01 / +2.70 | [-3.51 (0.25), +9.90 (0.17)] | no / no |
| pooled raw: all_gbt − ActProbe (seed mean) | +4.75 | [+2.32, +7.18] | [+2.39, +7.20] | +0.07 / +0.02 | [+2.40 (0.06), +7.19 (0.06)] | no / no | [-3.63, +7.24] | [-3.53, +9.62] | +0.10 / +2.38 | [-3.37 (0.25), +9.71 (0.16)] | no / no |
| pooled raw: all_gbt − SAFE-LSTM (ens) | +16.25 | [+12.42, +20.28] | [+12.68, +20.15] | +0.26 / -0.13 | [+12.55 (0.11), +20.05 (0.12)] | no / no | [+4.79, +24.94] | [+5.48, +24.42] | +0.68 / -0.52 | [+5.36 (0.31), +25.01 (0.27)] | no / no |
| pooled raw: all_gbt − SAFE-MLP (ens) | +8.64 | [+5.51, +11.81] | [+5.80, +11.81] | +0.30 / +0.01 | [+5.63 (0.08), +11.69 (0.08)] | no / no | [+1.10, +15.14] | [+2.17, +13.95] | +1.07 / -1.19 | [+2.15 (0.21), +14.29 (0.25)] | no / no |
| pooled raw: all_gbt − STAC-Single | +0.55 | [-1.22, +2.27] | [-1.15, +2.37] | +0.07 / +0.09 | [-1.19 (0.05), +2.32 (0.05)] | no / no | [-3.39, +3.92] | [-4.05, +4.74] | -0.65 / +0.82 | [-3.96 (0.11), +4.79 (0.10)] | no / no |
| pooled raw: all_stack − ActProbe (ens) | +4.61 | [+2.16, +7.18] | [+2.12, +7.15] | -0.04 / -0.04 | [+2.16 (0.09), +7.19 (0.10)] | no / no | [-4.26, +7.27] | [-4.27, +10.77] | -0.01 / +3.49 | [-4.05 (0.22), +11.03 (0.23)] | no / no |
| pooled raw: all_stack − ActProbe (seed mean) | +4.64 | [+2.32, +7.05] | [+2.37, +7.03] | +0.05 / -0.01 | [+2.33 (0.07), +7.07 (0.07)] | no / no | [-4.12, +7.51] | [-4.29, +10.62] | -0.17 / +3.10 | [-3.94 (0.23), +10.87 (0.20)] | no / no |
| pooled raw: all_stack − SAFE-LSTM (ens) | +16.14 | [+12.06, +20.33] | [+12.39, +20.21] | +0.33 / -0.12 | [+12.27 (0.11), +20.12 (0.11)] | no / no | [+3.61, +24.89] | [+5.12, +24.43] | +1.52 / -0.46 | [+5.14 (0.29), +24.93 (0.32)] | no / no |
| pooled raw: all_stack − SAFE-MLP (ens) | +8.54 | [+5.16, +11.93] | [+5.42, +11.91] | +0.26 / -0.02 | [+5.31 (0.09), +11.80 (0.09)] | no / no | [+0.10, +15.07] | [+1.37, +14.74] | +1.27 / -0.33 | [+1.40 (0.24), +14.73 (0.24)] | no / no |
| pooled raw: all_stack − STAC-Single | +0.44 | [-0.90, +1.70] | [-0.86, +1.70] | +0.04 / +0.00 | [-0.88 (0.05), +1.81 (0.04)] | no / no | [-1.16, +2.38] | [-2.45, +3.62] | -1.29 / +1.24 | [-2.27 (0.07), +3.54 (0.08)] | no / no |
| pooled both with prior: all_gbt − ActProbe (ens) (§5.11) | +4.71 | [+2.16, +7.28] | [+2.08, +7.36] | -0.09 / +0.08 | [+2.21 (0.06), +7.33 (0.08)] | no / no | [-3.68, +7.05] | [-3.67, +9.75] | +0.01 / +2.70 | [-3.51 (0.25), +9.90 (0.17)] | no / no |
| pooled both with prior: all_gbt − ActProbe (seed mean) | +4.75 | [+2.32, +7.18] | [+2.39, +7.20] | +0.07 / +0.02 | [+2.40 (0.06), +7.19 (0.06)] | no / no | [-3.63, +7.24] | [-3.53, +9.62] | +0.10 / +2.38 | [-3.37 (0.25), +9.71 (0.16)] | no / no |
| pooled both with prior: all_gbt − SAFE-LSTM (ens) | +16.25 | [+12.42, +20.28] | [+12.68, +20.15] | +0.26 / -0.13 | [+12.55 (0.11), +20.05 (0.12)] | no / no | [+4.79, +24.94] | [+5.48, +24.42] | +0.68 / -0.52 | [+5.36 (0.31), +25.01 (0.27)] | no / no |
| pooled both with prior: all_gbt − SAFE-MLP (ens) | +8.64 | [+5.51, +11.81] | [+5.80, +11.81] | +0.30 / +0.01 | [+5.63 (0.08), +11.69 (0.08)] | no / no | [+1.10, +15.14] | [+2.17, +13.95] | +1.07 / -1.19 | [+2.15 (0.21), +14.29 (0.25)] | no / no |
| pooled both with prior: all_gbt − STAC-Single | +0.55 | [-1.22, +2.27] | [-1.15, +2.37] | +0.07 / +0.09 | [-1.19 (0.05), +2.32 (0.05)] | no / no | [-3.39, +3.92] | [-4.05, +4.74] | -0.65 / +0.82 | [-3.96 (0.11), +4.79 (0.10)] | no / no |
| pooled both with prior: all_stack − ActProbe (ens) | +4.61 | [+2.16, +7.18] | [+2.12, +7.15] | -0.04 / -0.04 | [+2.16 (0.09), +7.19 (0.10)] | no / no | [-4.26, +7.27] | [-4.27, +10.77] | -0.01 / +3.49 | [-4.05 (0.22), +11.03 (0.23)] | no / no |
| pooled both with prior: all_stack − ActProbe (seed mean) | +4.64 | [+2.32, +7.05] | [+2.37, +7.03] | +0.05 / -0.01 | [+2.33 (0.07), +7.07 (0.07)] | no / no | [-4.12, +7.51] | [-4.29, +10.62] | -0.17 / +3.10 | [-3.94 (0.23), +10.87 (0.20)] | no / no |
| pooled both with prior: all_stack − SAFE-LSTM (ens) | +16.14 | [+12.06, +20.33] | [+12.39, +20.21] | +0.33 / -0.12 | [+12.27 (0.11), +20.12 (0.11)] | no / no | [+3.61, +24.89] | [+5.12, +24.43] | +1.52 / -0.46 | [+5.14 (0.29), +24.93 (0.32)] | no / no |
| pooled both with prior: all_stack − SAFE-MLP (ens) | +8.54 | [+5.16, +11.93] | [+5.42, +11.91] | +0.26 / -0.02 | [+5.31 (0.09), +11.80 (0.09)] | no / no | [+0.10, +15.07] | [+1.37, +14.74] | +1.27 / -0.33 | [+1.40 (0.24), +14.73 (0.24)] | no / no |
| pooled both with prior: all_stack − STAC-Single | +0.44 | [-0.90, +1.70] | [-0.86, +1.70] | +0.04 / +0.00 | [-0.88 (0.05), +1.81 (0.04)] | no / no | [-1.16, +2.38] | [-2.45, +3.62] | -1.29 / +1.24 | [-2.27 (0.07), +3.54 (0.08)] | no / no |
| pooled row with prior vs ref raw: all_gbt − ActProbe (ens) (§5.11) | +4.71 | [+2.16, +7.28] | [+2.08, +7.36] | -0.09 / +0.08 | [+2.21 (0.06), +7.33 (0.08)] | no / no | [-3.68, +7.05] | [-3.67, +9.75] | +0.01 / +2.70 | [-3.51 (0.25), +9.90 (0.17)] | no / no |
| pooled row with prior vs ref raw: all_gbt − ActProbe (seed mean) | +4.75 | [+2.32, +7.18] | [+2.39, +7.20] | +0.07 / +0.02 | [+2.40 (0.06), +7.19 (0.06)] | no / no | [-3.63, +7.24] | [-3.53, +9.62] | +0.10 / +2.38 | [-3.37 (0.25), +9.71 (0.16)] | no / no |
| pooled row with prior vs ref raw: all_gbt − SAFE-LSTM (ens) | +16.25 | [+12.42, +20.28] | [+12.68, +20.15] | +0.26 / -0.13 | [+12.55 (0.11), +20.05 (0.12)] | no / no | [+4.79, +24.94] | [+5.48, +24.42] | +0.68 / -0.52 | [+5.36 (0.31), +25.01 (0.27)] | no / no |
| pooled row with prior vs ref raw: all_gbt − SAFE-MLP (ens) | +8.64 | [+5.51, +11.81] | [+5.80, +11.81] | +0.30 / +0.01 | [+5.63 (0.08), +11.69 (0.08)] | no / no | [+1.10, +15.14] | [+2.17, +13.95] | +1.07 / -1.19 | [+2.15 (0.21), +14.29 (0.25)] | no / no |
| pooled row with prior vs ref raw: all_gbt − STAC-Single | +0.55 | [-1.22, +2.27] | [-1.15, +2.37] | +0.07 / +0.09 | [-1.19 (0.05), +2.32 (0.05)] | no / no | [-3.39, +3.92] | [-4.05, +4.74] | -0.65 / +0.82 | [-3.96 (0.11), +4.79 (0.10)] | no / no |
| pooled row with prior vs ref raw: all_stack − ActProbe (ens) | +4.61 | [+2.16, +7.18] | [+2.12, +7.15] | -0.04 / -0.04 | [+2.16 (0.09), +7.19 (0.10)] | no / no | [-4.26, +7.27] | [-4.27, +10.77] | -0.01 / +3.49 | [-4.05 (0.22), +11.03 (0.23)] | no / no |
| pooled row with prior vs ref raw: all_stack − ActProbe (seed mean) | +4.64 | [+2.32, +7.05] | [+2.37, +7.03] | +0.05 / -0.01 | [+2.33 (0.07), +7.07 (0.07)] | no / no | [-4.12, +7.51] | [-4.29, +10.62] | -0.17 / +3.10 | [-3.94 (0.23), +10.87 (0.20)] | no / no |
| pooled row with prior vs ref raw: all_stack − SAFE-LSTM (ens) | +16.14 | [+12.06, +20.33] | [+12.39, +20.21] | +0.33 / -0.12 | [+12.27 (0.11), +20.12 (0.11)] | no / no | [+3.61, +24.89] | [+5.12, +24.43] | +1.52 / -0.46 | [+5.14 (0.29), +24.93 (0.32)] | no / no |
| pooled row with prior vs ref raw: all_stack − SAFE-MLP (ens) | +8.54 | [+5.16, +11.93] | [+5.42, +11.91] | +0.26 / -0.02 | [+5.31 (0.09), +11.80 (0.09)] | no / no | [+0.10, +15.07] | [+1.37, +14.74] | +1.27 / -0.33 | [+1.40 (0.24), +14.73 (0.24)] | no / no |
| pooled row with prior vs ref raw: all_stack − STAC-Single | +0.44 | [-0.90, +1.70] | [-0.86, +1.70] | +0.04 / +0.00 | [-0.88 (0.05), +1.81 (0.04)] | no / no | [-1.16, +2.38] | [-2.45, +3.62] | -1.29 / +1.24 | [-2.27 (0.07), +3.54 (0.08)] | no / no |

### Size of the change (tabulated quantities)

- scene, levels: 80 intervals; largest end change 0.36 (2,000 draws) / 0.33 (20-run mean); median 0.15 / 0.11.
- scene, diffs: 124 intervals; largest end change 0.49 (2,000 draws) / 0.32 (20-run mean); median 0.10 / 0.09.
- task, levels: 80 intervals; largest end change 4.41 (2,000 draws) / 4.71 (20-run mean); median 1.60 / 1.54.
- task, diffs: 124 intervals; largest end change 3.49 (2,000 draws) / 3.75 (20-run mean); median 0.63 / 0.63.
- Ten largest end changes (2,000-draw column): unseen pooled (no prior): ActProbe (ens) [task] 4.41; unseen pooled + prior: ActProbe (ens) [task] 4.41; unseen pooled (no prior): ActProbe (seed mean) [task] 4.18; unseen pooled + prior: ActProbe (seed mean) [task] 4.18; unseen pooled raw: all_stack − ActProbe (ens) [task] 3.49; unseen pooled both with prior: all_stack − ActProbe (ens) [task] 3.49; unseen pooled row with prior vs ref raw: all_stack − ActProbe (ens) [task] 3.49; unseen pooled raw: all_stack − ActProbe (seed mean) [task] 3.10; unseen pooled both with prior: all_stack − ActProbe (seed mean) [task] 3.10; unseen pooled row with prior vs ref raw: all_stack − ActProbe (seed mean) [task] 3.10.

## 5. Matched pairs inside a scene (one suite: coupling does not apply)

| row − STAC-Single, within q .25 | point | scene: registered | independent | fresh 20 x 2,000 (sd) | task: registered | independent | fresh 20 x 2,000 (sd) |
|---|---|---|---|---|---|---|---|
| all_gbt | -0.67 | [-3.65, +2.34] | [-3.65, +2.34] | [-3.71 (0.07), +2.36 (0.09)] | [-2.83, +1.43] | [-2.83, +1.43] | [-2.89 (0.07), +1.47 (0.08)] |
| all_stack | -0.17 | [-2.09, +1.77] | [-2.09, +1.77] | [-2.11 (0.07), +1.72 (0.05)] | [-1.31, +1.40] | [-1.31, +1.40] | [-1.36 (0.02), +1.36 (0.04)] |
| ActProbe (ens) | -1.01 | [-4.42, +2.41] | [-4.42, +2.41] | [-4.48 (0.13), +2.45 (0.09)] | [-4.95, +2.91] | [-4.95, +2.91] | [-5.08 (0.10), +2.81 (0.08)] |
| SAFE-LSTM (ens) | -1.30 | [-6.05, +3.43] | [-6.05, +3.43] | [-6.10 (0.15), +3.42 (0.13)] | [-3.84, +0.67] | [-3.84, +0.67] | [-3.87 (0.09), +0.71 (0.05)] |
| SAFE-MLP (ens) | -4.33 | [-9.44, +0.73] | [-9.44, +0.73] | [-9.29 (0.15), +0.69 (0.13)] | [-7.47, +0.68] | [-7.47, +0.68] | [-7.54 (0.10), +0.26 (0.13)] |
| ActProbe (seed mean) | -1.48 | [-4.56, +1.71] | [-4.56, +1.71] | [-4.65 (0.12), +1.76 (0.07)] | [-3.85, +0.77] | [-3.85, +0.77] | [-3.94 (0.07), +0.75 (0.04)] |
| SAFE-MLP (seed mean) | -3.38 | [-7.76, +1.13] | [-7.76, +1.13] | [-7.87 (0.11), +1.12 (0.14)] | [-5.77, -0.10] | [-5.77, -0.10] | [-5.82 (0.08), -0.27 (0.11)] |
| SAFE-LSTM (seed mean) | -2.87 | [-7.57, +1.53] | [-7.57, +1.53] | [-7.43 (0.16), +1.64 (0.10)] | [-5.75, -0.31] | [-5.75, -0.31] | [-5.77 (0.10), -0.21 (0.06)] |

## 6. Same coupling elsewhere (code read, nothing changed or run)

- **Coupled (fixed seed per suite cell, cells of one shape, then averaged over suites):**
- `scripts/e3_eval.py` L486 `bt = MO.Boot(scene_task)` (default seed 20261118 in every (protocol, suite) cell; `src/method_own/metrics.py` L123 `RC.boot_weights(gt, n_boot, seed)`) -> four-suite mean of the draws at L554-558 (levels) and L578-581 (differences). This evaluation; 10 x 50 per suite.
- `scripts/e3_screen.py` L151 `bt = MO.Boot(scene_task)` (development screen, per suite, default seed) -> mean over suites of `_boot_run25` / `_boot_run25_scene` at L241-244. Dev suites: libero_10 8 tasks x [40] scenes, libero_spatial 8 tasks x [40] scenes, libero_goal 8 tasks x [40] scenes, libero_object 8 tasks x [40] scenes; metrics.Boot draws for the four suites: task draws identical = True, scene draws identical = True (scratch/boot/boot_screen_check.py). So the screen's four-suite d_run25 [task] and [scene] intervals (results rows mean_*_d_run25_lo/hi, *_scene_lo/hi) have the same coupling. Its decision-value draws (L176-177, seed + suite index) and DR-M5 frontier (FR.cell seed + suite index) are per suite: not coupled.
- **Fixed seed, but nothing averaged across strata (one suite or one set): not affected:**
- `scripts/e3_eval.py` L637 (replicate / matched-pair panel: LIBERO-10 only; differences inside one draw set).
- `scripts/e3_screen.py` L207 (development replicate panel, LIBERO-10 only).
- `scripts/e3_eval_rim.py` L457 (`scene_weights`) and L468 (`evaluate`): every call is one LIBERO-10 episode set; intervals are per set, row differences (L717-726) are between rows on the SAME set and draw; the seed mean (L440, seedmean_stat L429) averages seeds inside one draw. No mean over strata, so the coupling does not arise (its own docstring L918-919 says the same). Frontier draws `FR.draws_matrix(len(tasks), seed)` per set.
- `scripts/e3_rim_dev.py` L218 (one LIBERO-10 development set), `scripts/e3_twin_displaced.py` L111 (LIBERO-10, L195/L198), `scripts/e3_verify.py` L218 and L237 (LIBERO-10).
- `scripts/c10_analyze.py` L320, L344, L352 and `scripts/c10_regress.py` L212 (LIBERO-10 episodes only, c10_analyze L403; one set per call; q .25 and q .50 reported separately, not averaged).
- `scripts/rep_analysis.py` L131 `RC.boot_weights(self.g_task, n_boot, 20261118)` (500 LIBERO-10 scenes, one setting); reused as D.W by rep_decomp, rep_probes, rep_probes_sweep_analyze, rep_decision, perturb_analysis, replan_analysis, review_controls_* (`review_controls_common.py` L92 on a subset of the same scenes). One suite.
- **Not rep_common.boot_weights, listed for completeness (no same-index coupling):**
- `scripts/pre_eval.py` L229 / `scripts/pre_curve.py` L210 / `scripts/review_controls_tables.py` L119: local copy `pre_eval.boot_weights` (L46) over ALL units of the setting at once (c1: 40 tasks in one multinomial); per-suite subsets are restrictions of one joint draw, the subset 'all' is pooled over tasks, not a mean of suite statistics.
- `scripts/m_eval.py` L437 and `scripts/q52_run.py` L78: own Boot with seed BOOT_SEED + 1000 x setting + 100 x unseen + 10 x fold: different per stratum.
- `scripts/q49_lib.py` L209 and `scripts/e3_eval.py` L745 (frontier): seed BOOT_SEED + 7 + suite index (+ 50 unseen): different per suite.
- `scripts/own_event_conditioned.py` L341: own Boot class (L212) over all episodes from one generator, tasks drawn one after another from the same stream: not identical across strata.
- `scripts/audit7b_l2.py` L545: the auditor's diagnostic that reproduces the coupling on purpose.

