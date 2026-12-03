# Q57: the one test-fold evaluation of d18b_stack and d9_gbt_hsmean32 ([exp-R9S])

Run token `79d9d88`, 2026-11-21 12:11 (1140 s). `RESULT.json` md5 `0e49691dd1bfbcc2e168094570e3ce27`. Prediction Q57 registered at 3270588 before any test-fold number of these variants. Test folds of the own-rollout protocol INCLUDING the locked episodes (all40 folds, 5 seen + 5 unseen); variants fitted on the training folds as `all_gbt` was (`e3_eval.our_scores`); references = saved scores of the evaluation of token 928f258, paired on the same episodes. Panel intervals: independent draws per suite (boot_run 'perm'); frontier intervals as registered. View 'all', four-suite means unless stated. All tables: `eval_r9.md`.

## Checks

- Reference loader vs registered `results/method_own/eval/RESULT.json` (computed in the run BEFORE any variant was fitted): panel 30960 numbers max |diff| 0; replicate 3440 numbers max |diff| 0; frontier 24090 numbers max |diff| 2.84e-14.
- Guards: run token 79d9d88 = HEAD 79d9d88aeb928c0c19bc19711e5215394bd71bff; valid sets complete; protocol keys md5 ca9bbe983bac35b0b531d956a2aa1bbd; lock 2160 episodes; J7_COMPLETE present; results/rep_probes rebuilt from valid data: True (baseline matched pairs on); folds rebuilt = results/own/audit/folds/all40 (10 folds); test episodes per fold: {'seen_0': 800, 'seen_1': 800, 'seen_2': 800, 'seen_3': 800, 'seen_4': 800, 'unseen_0': 800, 'unseen_1': 800, 'unseen_2': 800, 'unseen_3': 800, 'unseen_4': 800}; locked among them: {'seen_0': 160, 'seen_1': 160, 'seen_2': 160, 'seen_3': 160, 'seen_4': 800, 'unseen_0': 160, 'unseen_1': 160, 'unseen_2': 160, 'unseen_3': 160, 'unseen_4': 800}
- Fit CPU-s: d18b_stack 2618, d9_gbt_hsmean32 2350

## Headline (view all, four-suite mean)

| row | protocol | same-task q.25 | Δ STAC [scenes] [tasks] | Δ all_gbt [scenes] [tasks] | Δ ActProbe [scenes] [tasks] | q.50 | paper | paper + prior | frontier level | frontier vs +ActProbe [tasks] | vs +all_gbt [tasks] | vs +STAC [tasks] | vs +SAFE-LSTM [tasks] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| d18b_stack | seen | 72.5 | +0.1 [-1.0, +1.1] [-0.9, +1.0] | -0.5 [-3.1, +2.1] [-2.8, +1.4] | +1.5 [-1.2, +4.1] [-0.9, +3.5] | 86.1 | 77.9 | 84.0 | 61.9 | -2.7 [-4.8, -0.8] | -2.2 [-3.7, -0.9] | +0.9 [+0.2, +1.5] | +3.5 [-1.1, +6.2] |
| d18b_stack | unseen | 72.2 | -0.3 [-0.9, +0.2] [-1.0, +0.2] | -0.8 [-2.9, +1.3] [-4.0, +1.9] | +1.8 [-1.0, +4.5] [-1.3, +4.5] | 86.1 | 74.3 | 74.3 | 56.0 | +6.1 [+0.3, +11.6] | -1.2 [-3.9, +2.1] | +0.5 [-0.3, +1.1] | +15.9 [+8.5, +22.4] |
| d9_gbt_hsmean32 | seen | 72.9 | +0.4 [-2.0, +2.7] [-1.7, +2.8] | -0.1 [-2.8, +2.5] [-2.3, +2.0] | +1.8 [-0.9, +4.6] [-0.3, +3.9] | 85.4 | 82.9 | 84.9 | 63.5 | -1.1 [-2.8, +0.6] | -0.6 [-2.1, +0.6] | +2.5 [+1.2, +3.9] | +5.0 [+0.8, +7.7] |
| d9_gbt_hsmean32 | unseen | 71.7 | -0.8 [-3.0, +1.3] [-2.5, +1.1] | -1.3 [-3.5, +0.7] [-3.6, +0.7] | +1.3 [-1.6, +4.0] [-1.6, +3.9] | 85.6 | 74.6 | 74.6 | 57.5 | +7.6 [+2.0, +12.8] | +0.3 [-3.0, +3.7] | +2.0 [-0.4, +4.0] | +17.4 [+10.6, +23.6] |
| all_gbt | seen | 73.0 | +0.5 [-1.9, +3.0] [-1.2, +2.4] | – | +2.0 [-0.9, +4.7] [-0.2, +4.0] | 85.4 | 83.6 | 85.4 | 64.1 | -0.5 [-2.1, +1.4] | – | +3.0 [+1.7, +4.6] | +5.6 [+1.5, +8.2] |
| all_gbt | unseen | 73.1 | +0.5 [-1.5, +2.5] [-2.1, +3.5] | – | +2.6 [-0.4, +5.5] [-0.6, +5.6] | 85.7 | 75.1 | 75.1 | 57.2 | +7.3 [+0.8, +13.2] | – | +1.7 [-1.9, +4.4] | +17.1 [+10.3, +23.8] |
| all_stack | seen | 72.7 | +0.2 [-1.6, +2.1] [-1.2, +1.7] | -0.3 [-1.8, +1.1] [-1.3, +0.5] | +1.6 [-1.0, +4.2] [-0.3, +3.4] | 87.0 | 82.4 | 84.9 | 62.8 | -1.8 [-3.6, +0.1] | -1.2 [-2.4, -0.2] | +1.8 [+1.1, +2.7] | +4.4 [+0.1, +7.1] |
| all_stack | unseen | 72.9 | +0.3 [-1.2, +1.8] [-1.3, +2.1] | -0.2 [-1.4, +1.0] [-1.7, +1.1] | +2.4 [-0.4, +5.1] [-0.5, +5.1] | 85.9 | 75.0 | 75.0 | 57.0 | +7.1 [+1.3, +12.6] | -0.2 [-2.6, +2.9] | +1.5 [+0.2, +2.8] | +16.9 [+9.8, +23.4] |
| stac_single | seen | 72.5 | – | -0.5 [-3.0, +1.9] [-2.4, +1.2] | +1.4 [-1.4, +3.9] [-0.6, +3.2] | 86.3 | 78.7 | 83.6 | 61.0 | -3.5 [-5.6, -1.7] | -3.0 [-4.6, -1.7] | – | +2.6 [-1.9, +5.2] |
| stac_single | unseen | 72.6 | – | -0.5 [-2.5, +1.5] [-3.5, +2.1] | +2.1 [-0.6, +4.8] [-0.8, +4.6] | 86.1 | 74.5 | 74.5 | 55.5 | +5.6 [-0.2, +11.3] | -1.7 [-4.4, +1.9] | – | +15.4 [+8.2, +22.0] |
| actprobe | seen | 71.1 | -1.4 [-3.9, +1.4] [-3.2, +0.6] | -2.0 [-4.7, +0.9] [-4.0, +0.2] | – | 84.4 | 83.9 | 83.8 | 64.6 | – | +0.5 [-1.4, +2.1] | +3.5 [+1.7, +5.6] | +6.1 [+2.0, +8.4] |
| actprobe | unseen | 70.5 | -2.1 [-4.8, +0.6] [-4.6, +0.8] | -2.6 [-5.5, +0.4] [-5.6, +0.6] | – | 83.5 | 70.4 | 70.4 | 49.9 | – | -7.3 [-13.2, -0.8] | -5.6 [-11.3, +0.2] | +9.8 [+2.9, +17.6] |
| safe_lstm | seen | 64.5 | -8.0 [-12.7, -2.9] [-13.7, -1.7] | -8.5 [-13.1, -3.8] [-13.9, -2.6] | -6.6 [-11.5, -1.6] [-12.5, -0.1] | 77.4 | 79.4 | 79.7 | 58.4 | -6.1 [-8.4, -2.0] | -5.6 [-8.2, -1.5] | -2.6 [-5.2, +1.9] | – |
| safe_lstm | unseen | 61.1 | -11.4 [-15.6, -7.6] [-16.9, -5.6] | -11.9 [-16.1, -7.8] [-17.5, -6.3] | -9.3 [-13.5, -5.4] [-15.4, -3.5] | 78.8 | 58.8 | 58.8 | 40.1 | -9.8 [-17.6, -2.9] | -17.1 [-23.8, -10.3] | -15.4 [-22.0, -8.2] | – |
| lookup | seen | 50.0 | -22.5 [-26.1, -18.7] [-27.7, -16.0] | -23.0 [-26.5, -19.5] [-28.0, -17.0] | -21.1 [-24.6, -17.4] [-25.9, -15.0] | 50.0 | 76.2 | 76.2 | 43.4 | -21.2 [-25.7, -15.3] | -20.7 [-25.0, -15.1] | -17.6 [-21.6, -12.2] | -15.1 [-20.6, -9.8] |
| lookup | unseen | 50.0 | -22.6 [-25.7, -19.4] [-27.7, -16.2] | -23.1 [-25.9, -20.0] [-28.0, -17.0] | -20.5 [-23.6, -17.2] [-25.5, -14.4] | 50.0 | 50.0 | 50.0 | 30.0 | -19.9 [-26.7, -12.8] | -27.2 [-32.7, -19.7] | -25.5 [-30.1, -19.4] | -10.1 [-16.3, -1.9] |

Matched pairs inside a scene (LIBERO-10 exact replicates, seen folds, q = .25):

| row | within-scene | Δ STAC [scenes] [tasks] | Δ all_gbt [scenes] [tasks] | Δ ActProbe [scenes] [tasks] |
|---|---|---|---|---|
| d18b_stack | 59.5 | -1.2 [-3.3, +0.7] [-2.4, +0.2] | -0.5 [-3.5, +2.5] [-3.1, +2.0] | -0.2 [-3.6, +3.1] [-4.1, +4.1] |
| d9_gbt_hsmean32 | 60.2 | -0.5 [-3.8, +2.7] [-3.5, +2.1] | +0.2 [-3.3, +3.5] [-3.3, +3.0] | +0.5 [-3.1, +4.2] [-3.8, +4.6] |
| all_gbt | 60.0 | -0.7 [-3.6, +2.3] [-2.8, +1.4] | – | +0.3 [-3.2, +3.9] [-3.1, +3.6] |
| all_stack | 60.5 | -0.2 [-2.1, +1.8] [-1.3, +1.4] | – | +0.8 [-2.7, +4.1] [-2.6, +4.3] |
| stac_single | 60.7 | – | – | +1.0 [-2.4, +4.4] [-2.9, +5.0] |
| actprobe | 59.7 | -1.0 [-4.4, +2.4] [-5.0, +2.9] | – | – |
| safe_lstm | 59.4 | -1.3 [-6.1, +3.4] [-3.8, +0.7] | – | -0.3 [-4.8, +4.2] [-5.7, +4.8] |
| lookup | 50.0 | -10.7 [-15.0, -6.1] [-18.6, -4.1] | – | -9.7 [-13.9, -5.3] [-18.3, -1.7] |

## Registered-style (coupled) intervals for the six Q57 quantities, next to the independent ones

| quantity | point | coupled [tasks] | independent [tasks] |
|---|---|---|---|
| d18b_stack − stac_single, same-task q.25, seen | +0.05 |  [-1.03, +1.08] |  [-0.86, +1.02] |
| d9_gbt_hsmean32 − all_gbt, same-task q.25, seen | -0.14 |  [-3.01, +2.64] |  [-2.26, +1.97] |
| d9_gbt_hsmean32 − all_gbt, same-task q.25, unseen | -1.30 |  [-4.10, +1.14] |  [-3.63, +0.70] |
| d18b_stack − all_gbt, same-task q.25, seen | -0.49 |  [-3.08, +1.56] |  [-2.77, +1.40] |
| d18b_stack − stac_single, same-task q.25, unseen | -0.34 |  [-1.06, +0.48] |  [-0.98, +0.23] |
| d9_gbt_hsmean32 − stac_single, same-task q.25, seen | +0.41 |  [-2.01, +3.04] |  [-1.74, +2.82] |

(The frontier quantities of Q57 have one set of intervals: the registered frontier draws, which were already per suite.)

## Q57 as numbers (mechanical reading)

| part | row | quantity | value [tasks] | registered range | inside / outside |
|---|---|---|---|---|---|
| (a) | d18b_stack | same-task q.25 - STAC-Single, seen | +0.05 [-0.86, +1.02] | -1.5 to +2.5, task interval includes 0 | inside |
| (b) | d18b_stack | frontier 3-12 % vs gate+timer+all_gbt alarm, seen | -2.17 [-3.68, -0.92] | -5 to 0 | inside |
| (c) | d9_gbt_hsmean32 | same-task q.25 - all_gbt, seen | -0.14 [-2.26, +1.97] | |d| <= 1.5 | inside |
| (c) | d9_gbt_hsmean32 | frontier vs gate+timer+all_gbt alarm, seen | -0.58 [-2.11, +0.62] | -3.5 to +1 | inside |
| (c) | d9_gbt_hsmean32 | same-task q.25 - all_gbt, unseen | -1.30 [-3.63, +0.70] | |d| <= 1.5 | inside |
| (c) | d9_gbt_hsmean32 | frontier vs gate+timer+all_gbt alarm, unseen | +0.33 [-3.00, +3.67] | -3.5 to +1 | inside |
| (d) | d18b_stack | frontier vs gate+timer+ActProbe alarm, seen | -2.68 [-4.79, -0.78] | not above with task interval excluding 0 | inside |
| (d) | d9_gbt_hsmean32 | frontier vs gate+timer+ActProbe alarm, seen | -1.09 [-2.85, +0.59] | not above with task interval excluding 0 | inside |
| (e) | d18b_stack | frontier vs gate+timer+ActProbe alarm, unseen | +6.06 [+0.34, +11.62] | >= +3 | inside |
| (e) | d9_gbt_hsmean32 | frontier vs gate+timer+ActProbe alarm, unseen | +7.62 [+1.96, +12.85] | >= +3 | inside |
| (f) | both | quantities with d all_gbt > 0 and task lower end > 0 (of 40 scanned) | 2 | none | outside |

Summary (mechanical): (a) inside; (b) inside; (c) inside; (d) inside; (e) inside; (f) outside.

Part (f) scan (40 quantities, d all_gbt with task-level interval):

| row | quantity | d all_gbt | [tasks] |
|---|---|---|---|
| d18b_stack | seen run25 | -0.49 |  [-2.77, +1.40] |
| d18b_stack | seen run50 | +0.75 |  [-0.72, +2.70] |
| d18b_stack | seen paper | -5.69 |  [-8.87, -3.37] |
| d18b_stack | seen paper_prior | -1.42 |  [-2.71, -0.05] |
| d18b_stack | seen frontier primary | -2.17 |  [-3.68, -0.92] |
| d18b_stack | seen frontier at5 | -3.02 |  [-6.15, +0.83] |
| d18b_stack | seen frontier at10 | -1.90 |  [-3.63, +0.01] |
| d18b_stack | unseen run25 | -0.81 |  [-4.04, +1.89] |
| d18b_stack | unseen run50 | +0.47 |  [-0.07, +1.28] |
| d18b_stack | unseen paper | -0.75 |  [-5.27, +3.98] |
| d18b_stack | unseen paper_prior | -0.75 |  [-5.27, +3.98] |
| d18b_stack | unseen frontier primary | -1.22 |  [-3.90, +2.09] |
| d18b_stack | unseen frontier at5 | -2.32 |  [-5.55, +3.59] |
| d18b_stack | unseen frontier at10 | -0.34 |  [-4.05, +3.02] |
| d18b_stack | matched-pair panel within25 | -0.50 |  [-3.05, +2.04] |
| d18b_stack | matched-pair panel within50 | +0.12 |  [-1.85, +2.19] |
| d18b_stack | matched-pair panel all25 | +0.65 |  [-0.78, +2.38] |
| d18b_stack | matched-pair panel all50 | +0.88 |  [+0.12, +1.74] |
| d18b_stack | matched-pair panel between25 | +0.71 |  [-0.79, +2.47] |
| d18b_stack | matched-pair panel between50 | +0.92 |  [+0.17, +1.75] |
| d9_gbt_hsmean32 | seen run25 | -0.14 |  [-2.26, +1.97] |
| d9_gbt_hsmean32 | seen run50 | +0.03 |  [-1.69, +1.72] |
| d9_gbt_hsmean32 | seen paper | -0.70 |  [-2.14, +0.81] |
| d9_gbt_hsmean32 | seen paper_prior | -0.46 |  [-1.20, +0.25] |
| d9_gbt_hsmean32 | seen frontier primary | -0.58 |  [-2.11, +0.62] |
| d9_gbt_hsmean32 | seen frontier at5 | -1.87 |  [-4.73, +2.73] |
| d9_gbt_hsmean32 | seen frontier at10 | -0.44 |  [-1.94, +1.45] |
| d9_gbt_hsmean32 | unseen run25 | -1.30 |  [-3.63, +0.70] |
| d9_gbt_hsmean32 | unseen run50 | -0.06 |  [-1.91, +2.31] |
| d9_gbt_hsmean32 | unseen paper | -0.46 |  [-3.47, +3.84] |
| d9_gbt_hsmean32 | unseen paper_prior | -0.46 |  [-3.47, +3.84] |
| d9_gbt_hsmean32 | unseen frontier primary | +0.33 |  [-3.00, +3.67] |
| d9_gbt_hsmean32 | unseen frontier at5 | -0.91 |  [-5.33, +5.04] |
| d9_gbt_hsmean32 | unseen frontier at10 | +1.23 |  [-2.82, +4.42] |
| d9_gbt_hsmean32 | matched-pair panel within25 | +0.17 |  [-3.31, +3.05] |
| d9_gbt_hsmean32 | matched-pair panel within50 | -0.49 |  [-5.41, +3.45] |
| d9_gbt_hsmean32 | matched-pair panel all25 | +0.13 |  [-1.42, +1.51] |
| d9_gbt_hsmean32 | matched-pair panel all50 | +0.27 |  [-0.95, +1.96] |
| d9_gbt_hsmean32 | matched-pair panel between25 | +0.13 |  [-1.47, +1.60] |
| d9_gbt_hsmean32 | matched-pair panel between50 | +0.31 |  [-0.79, +1.99] |

Variants scored on these test folds so far: two before this run (all_gbt, all_stack; token 928f258), four after it (+ d18b_stack, d9_gbt_hsmean32).

Nothing is promoted or decided by this report.


## Development finding, NOT part of Q57: sensitivity to the order of the training episodes

**Development data only** (pseudo-folds = the screen's parts; lock guard on; no test episode). The Q57 run fits every test fold with the training episodes in sorted-id order (`e3_eval.our_scores`, as for `all_gbt`), the frozen procedure; the screens fed them in `dev.json` order. The variants' row sub-sampling, PCA sample, GRU batch composition and per-pair c draws depend on that order.

Selftest before the run (`scratch/r9/eval_selftest/selftest.json`): the evaluation's fit function in the screen's order reproduces the screen exactly; in sorted order the development numbers are:

| variant | order | seen q.25 | Δ STAC seen | Δ all_gbt seen | frontier vs all_gbt alarm, seen | unseen q.25 | scores max |diff| vs screen |
|---|---|---|---|---|---|---|---|
| d18b_stack | screen order | 74.40 | +1.16 | +0.92 | -2.39 | 73.36 | 0 |
| d18b_stack | sorted order | 70.18 | -3.06 | -3.30 | -2.44 | 72.84 | 11.1 |
| d9_gbt_hsmean32 | screen order | 73.31 | +0.06 | -0.17 | -1.17 | 74.48 | 0 |
| d9_gbt_hsmean32 | sorted order | 73.65 | +0.40 | +0.17 | -1.86 | 73.14 | 2.6 |

Three orders, after the run (`scripts/r9_order_diag.py`, `scratch/r9/order_diag.json`; shuffle = sorted uids permuted by default_rng(20261121)); intervals over tasks with independent draws per suite:

| variant | order | protocol | same-task q.25 | Δ STAC-Single q.25 [tasks] | frontier vs all_gbt alarm [tasks] | frontier vs STAC alarm |
|---|---|---|---|---|---|---|
| d18b_stack | dev_json (screen) | seen | 74.40 | +1.16 [-0.46, +2.89] | -2.39 [-4.43, -0.81] | +0.81 |
| d18b_stack | dev_json (screen) | unseen | 73.36 | +0.11 [-0.93, +1.07] | -2.17 [-7.51, +3.26] | +0.22 |
| d18b_stack | sorted (the Q57 run's) | seen | 70.18 | -3.06 [-7.31, +0.09] | -2.44 [-4.34, -1.01] | +0.75 |
| d18b_stack | sorted (the Q57 run's) | unseen | 72.84 | -0.41 [-2.54, +1.85] | +3.09 [-2.32, +7.35] | +5.49 |
| d18b_stack | shuffle | seen | 74.61 | +1.36 [-0.23, +3.23] | -2.39 [-4.43, -0.87] | +0.81 |
| d18b_stack | shuffle | unseen | 73.43 | +0.18 [-0.86, +1.09] | -2.08 [-7.47, +3.17] | +0.31 |
| d9_gbt_hsmean32 | dev_json (screen) | seen | 73.31 | +0.06 [-2.67, +3.15] | -1.17 [-3.13, +0.01] | +2.03 |
| d9_gbt_hsmean32 | dev_json (screen) | unseen | 74.48 | +1.23 [-0.85, +3.66] | +0.64 [-3.76, +6.51] | +3.03 |
| d9_gbt_hsmean32 | sorted (the Q57 run's) | seen | 73.65 | +0.40 [-2.08, +3.66] | -1.86 [-3.79, -0.74] | +1.33 |
| d9_gbt_hsmean32 | sorted (the Q57 run's) | unseen | 73.14 | -0.11 [-2.10, +2.24] | +3.69 [-3.34, +7.11] | +6.08 |
| d9_gbt_hsmean32 | shuffle | seen | 73.56 | +0.31 [-3.49, +5.25] | +1.73 [+0.07, +3.04] | +4.92 |
| d9_gbt_hsmean32 | shuffle | unseen | 73.72 | +0.47 [-1.38, +2.55] | +0.80 [-3.93, +5.85] | +3.19 |

Spread (max − min) over the three orders, and over the three seeds of `d18b_gru_task` (Q55 screen, `dev.json` order; `d9_gbt_hsmean32` has no seed: trees and PCA use fixed random states):

| quantity | protocol | d18b_stack over orders | d9_gbt_hsmean32 over orders | d18b_gru_task over seeds |
|---|---|---|---|---|
| Δ STAC-Single q.25 | seen | 4.43 | 0.34 | 7.29 (-3.40, -7.06, -10.69) |
| Δ STAC-Single q.25 | unseen | 0.58 | 1.34 | 4.72 (-6.81, -5.19, -2.08) |
| frontier vs all_gbt alarm | seen | 0.06 | 3.59 | 1.10 (-6.05, -5.68, -6.78) |
| frontier vs all_gbt alarm | unseen | 5.27 | 3.05 | 5.14 (-4.71, +0.43, -3.57) |


## Order sensitivity of the current best (all_gbt, all_stack) — development data, diagnostic, not part of any registered prediction

`scripts/r9_order_allgbt.py`, 2026-11-21 12:41; `scratch/r9/order_diag_allgbt.json`. Fits exactly as the first screen (`e3_screen.run_variant` path; fit = campaign-1 episodes of the other inner part), training episodes in five orders: `dev_json` (the screen's), `sorted` (uids), `shuf1/2/3` = sorted uids permuted by `numpy.random.default_rng(s)` (PCG64), s = 1, 2, 3. Development panel of the screen; same-task intervals over tasks with independent draws per suite; decision value and frontier intervals = the harness's per-suite task draws.

- STAC-Single (training-free) identical in all five orders: **True**.
- Policy calls per fit part (MAX_ROWS = 40,000 in `_rng_rows`): {'seen_0': 24860, 'seen_1': 24708, 'unseen_0': 25388, 'unseen_1': 24180}.
- `dev_json` order reproduces the screen rows (harness panel vs `results/method_own/rows/<name>.json`): all_gbt 702 numbers, max |diff| 0; all_stack 702 numbers, max |diff| 0.

**seen (four-suite mean)**

| row | order | q.25 | Δ STAC q.25 [tasks] | q.50 | Δ STAC q.50 [tasks] | dec10 (lost10) | Δ dec10 vs STAC alarm [tasks] | frontier Δ vs gate+timer+STAC alarm [tasks] |
|---|---|---|---|---|---|---|---|---|
| all_gbt | dev_json | 73.48 | +0.23 [-3.33, +3.47] | 86.72 | -1.50 [-2.82, +0.50] | 68.97 (9.76) | +2.99 [+1.74, +4.33] | +3.20 [+1.40, +5.18] |
| all_gbt | sorted | 73.24 | -0.01 [-2.72, +1.84] | 87.74 | -0.48 [-1.45, +1.33] | 68.50 (9.77) | +2.52 [+1.72, +3.74] | +2.21 [+0.72, +3.38] |
| all_gbt | shuf1 | 73.73 | +0.48 [-2.30, +2.67] | 85.92 | -2.31 [-6.01, +1.22] | 70.76 (9.68) | +4.78 [+2.98, +6.60] | +5.01 [+2.61, +7.34] |
| all_gbt | shuf2 | 75.05 | +1.80 [-0.68, +3.87] | 87.76 | -0.46 [-5.71, +2.17] | 69.58 (9.45) | +3.60 [+2.13, +5.21] | +3.61 [+1.77, +5.71] |
| all_gbt | shuf3 | 73.36 | +0.11 [-3.41, +2.94] | 86.53 | -1.69 [-4.55, +1.78] | 70.52 (9.27) | +4.54 [+2.89, +6.54] | +4.61 [+2.14, +6.93] |
| all_stack | dev_json | 73.84 | +0.59 [-2.36, +3.03] | 87.75 | -0.47 [-1.44, +1.06] | 68.25 (9.76) | +2.27 [+1.63, +3.05] | +2.07 [+0.69, +3.29] |
| all_stack | sorted | 73.28 | +0.03 [-2.73, +1.83] | 87.98 | -0.24 [-1.03, +1.63] | 68.31 (9.74) | +2.32 [+1.61, +3.29] | +1.84 [+0.86, +3.24] |
| all_stack | shuf1 | 74.02 | +0.77 [-2.17, +3.13] | 88.19 | -0.03 [-0.91, +1.43] | 68.59 (9.37) | +2.61 [+1.71, +3.62] | +2.15 [+1.15, +3.93] |
| all_stack | shuf2 | 75.14 | +1.89 [-0.68, +4.03] | 88.03 | -0.19 [-5.78, +1.64] | 69.43 (9.80) | +3.45 [+2.26, +4.85] | +3.26 [+1.73, +5.35] |
| all_stack | shuf3 | 73.72 | +0.47 [-3.06, +3.25] | 86.52 | -1.70 [-4.56, +1.61] | 70.33 (8.98) | +4.34 [+2.96, +6.18] | +4.25 [+2.33, +6.75] |

**unseen (four-suite mean)**

| row | order | q.25 | Δ STAC q.25 [tasks] | q.50 | Δ STAC q.50 [tasks] | dec10 (lost10) | Δ dec10 vs STAC alarm [tasks] | frontier Δ vs gate+timer+STAC alarm [tasks] |
|---|---|---|---|---|---|---|---|---|
| all_gbt | dev_json | 73.48 | +0.23 [-0.96, +1.86] | 88.98 | +0.68 [-0.09, +1.38] | 64.31 (17.61) | +0.19 [-0.08, +0.65] | +2.39 [-1.95, +7.74] |
| all_gbt | sorted | 71.86 | -1.39 [-3.53, +0.99] | 88.66 | +0.35 [-0.05, +0.75] | 64.53 (17.57) | +0.41 [+0.05, +0.89] | +6.38 [-1.03, +10.37] |
| all_gbt | shuf1 | 72.39 | -0.86 [-4.35, +3.30] | 87.74 | -0.57 [-3.40, +1.26] | 65.22 (15.91) | +1.10 [-0.11, +3.65] | +8.12 [-2.09, +12.11] |
| all_gbt | shuf2 | 72.90 | -0.35 [-2.39, +1.96] | 88.59 | +0.28 [-0.91, +0.62] | 64.28 (16.14) | +0.16 [-0.09, +0.64] | +1.47 [-0.45, +5.92] |
| all_gbt | shuf3 | 72.82 | -0.43 [-2.31, +1.89] | 88.68 | +0.37 [-0.24, +0.72] | 64.36 (16.43) | +0.24 [+0.00, +0.70] | +5.37 [-0.25, +7.82] |
| all_stack | dev_json | 73.26 | +0.01 [-0.02, +0.06] | 88.32 | +0.01 [-0.01, +0.03] | 64.12 (17.31) | +0.00 [+0.00, +0.00] | +0.01 [+0.00, +0.19] |
| all_stack | sorted | 72.06 | -1.19 [-3.14, +0.99] | 88.69 | +0.38 [+0.01, +0.64] | 64.39 (15.66) | +0.27 [+0.10, +0.62] | +6.35 [-0.16, +10.58] |
| all_stack | shuf1 | 73.48 | +0.23 [+0.04, +0.42] | 88.42 | +0.11 [+0.01, +0.30] | 64.20 (17.25) | +0.08 [+0.00, +0.37] | +0.09 [-1.20, +3.27] |
| all_stack | shuf2 | 73.51 | +0.26 [-0.33, +1.08] | 88.34 | +0.03 [-0.32, +0.13] | 64.17 (17.23) | +0.05 [-0.01, +0.13] | +0.40 [-1.85, +2.63] |
| all_stack | shuf3 | 73.66 | +0.41 [-0.23, +1.43] | 88.40 | +0.10 [+0.00, +0.17] | 64.20 (17.45) | +0.08 [-0.00, +0.19] | +0.69 [-1.73, +3.43] |

Spread (max − min of the point estimate) over the orders, next to the mean width of the task-level interval:

| row | orders | protocol | Δ STAC q.25: spread / CI width | Δ STAC q.50: spread / width | Δ dec10: spread / width | frontier vs STAC alarm: spread / width |
|---|---|---|---|---|---|---|
| all_gbt | 5 | seen | 1.81 / 5.44 | 1.84 / 5.51 | 2.26 / 2.99 | 2.80 / 3.98 |
| all_gbt | 5 | unseen | 1.62 / 4.71 | 1.24 / 1.88 | 0.93 / 1.35 | 6.66 / 9.95 |
| all_stack | 5 | seen | 1.86 / 5.25 | 1.67 / 4.22 | 2.07 / 2.17 | 2.42 / 3.16 |
| all_stack | 5 | unseen | 1.60 / 1.53 | 0.37 / 0.31 | 0.27 / 0.24 | 6.34 / 5.01 |
| d18b_stack | 3 (earlier diagnostic) | seen | 4.43 / 4.73 | – | – | 0.06 / – |
| d18b_stack | 3 (earlier diagnostic) | unseen | 0.58 / 2.78 | – | – | 5.27 / – |
| d9_gbt_hsmean32 | 3 (earlier diagnostic) | seen | 0.34 / 6.76 | – | – | 3.59 / – |
| d9_gbt_hsmean32 | 3 (earlier diagnostic) | unseen | 1.34 / 4.26 | – | – | 3.05 / – |

**all_gbt's development decision gain over the training-free alarm, by order:**

- seen: frontier gain over the gate + timer + STAC alarm positive in every order: True; task-level interval excludes zero in every order: True (values dev_json +3.20 [+1.40, +5.18], sorted +2.21 [+0.72, +3.38], shuf1 +5.01 [+2.61, +7.34], shuf2 +3.61 [+1.77, +5.71], shuf3 +4.61 [+2.14, +6.93]); fixed-budget dec10 gain positive in every order: True; interval excludes zero in every order: True (dev_json +2.99 [+1.74, +4.33], sorted +2.52 [+1.72, +3.74], shuf1 +4.78 [+2.98, +6.60], shuf2 +3.60 [+2.13, +5.21], shuf3 +4.54 [+2.89, +6.54]).
- unseen: frontier gain over the gate + timer + STAC alarm positive in every order: True; task-level interval excludes zero in every order: False (values dev_json +2.39 [-1.95, +7.74], sorted +6.38 [-1.03, +10.37], shuf1 +8.12 [-2.09, +12.11], shuf2 +1.47 [-0.45, +5.92], shuf3 +5.37 [-0.25, +7.82]); fixed-budget dec10 gain positive in every order: True; interval excludes zero in every order: False (dev_json +0.19 [-0.08, +0.65], sorted +0.41 [+0.05, +0.89], shuf1 +1.10 [-0.11, +3.65], shuf2 +0.16 [-0.09, +0.64], shuf3 +0.24 [+0.00, +0.70]).

Where the order enters (`src/method_own/variants.py`, unchanged):

- `_rng_rows` (lines 43–50): when the fit part has more than MAX_ROWS = 40,000 policy calls, a random subset of 40,000 row indices of the calls CONCATENATED IN EPISODE ORDER is drawn with a fixed seed: the same indices select different calls when the episode order changes (used for the boosting rows of all_gbt, the refit, and the logit / D9 variants).
- `HsBase._pca_fit` (lines 330–339): 15,000 random rows of the concatenated hidden states (same mechanism) for the 8-component PCA of all_gbt; the randomized SVD itself (random_state fixed) also sees the rows in that order.
- `rank_pairs` (lines 469–501, used by `Stack._fitw` / `Stack.fit`, lines 556–600): the at-risk pairs are drawn from per-task failure / success index lists built in episode order, and the (task, call) cells in order of first appearance, so the same rng draws pick different pairs.
- `OffsetBooster` trees (line 104, `DecisionTreeRegressor(random_state=seed + m)`): no feature or row sampling; the row order of X follows the episode order (ties between equal-gain splits can depend on it).
- Order-free: `scene_holdout` (lines 53–57: scenes sorted before the draw), `Stack._folds` (lines 532–554: sorted tasks / scenes), the tree count selection (monitor on the holdout), the StacOffset fit.

A canonical order inside the fit functions (e.g. `fit_eps = sorted(fit_eps, key=uid)` at the top of every fit) would make the fitted model a deterministic function of the SET of training episodes, i.e. remove the dependence on the caller's order; it would not remove the variability itself — it fixes one draw of the row / PCA / pair sub-samples, whose spread over orders above is effectively their sampling spread (as would changing the seeds). Not changed here (harness untouched).

**Correction to the list above (where the order enters; development data, diagnostic, not part of any registered prediction).** On the development panel every fit part has 24,180–25,388 policy calls, BELOW `MAX_ROWS = 40,000`, so the `_rng_rows` subsample (`variants.py` lines 47–49) is NOT active in these fits: all calls are used, in episode order. The order therefore enters the development fits of `all_gbt` through (i) the 15,000-row hidden-state sample of `HsBase._pca_fit` (lines 334–336; active: about 25,000 calls), which changes the 8 PCA components every tree sees, (ii) the row order of X passed to the trees (line 105; no row or feature sub-sampling, so only floating-point accumulation and equal-gain ties depend on it), and, for `all_stack`, (iii) `rank_pairs` (lines 469–501) and the member `all_gbt` fits inside the stack's cross-fitting. In the TEST-fold fits (`e3_eval.our_scores`, training folds) the `_rng_rows` subsample IS active for the refit on the whole training fold: training-fold calls seen 48,137–48,725, unseen 39,166–41,794 (active in 3 of 5 unseen folds; `scratch/r9/testfold_train_calls.json`); the inner selection subset (2/3 of the fold) stays below 40,000.
