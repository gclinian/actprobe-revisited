# Experiment H: operational value of failure detectors (seen protocol)

Root: `results/audit_CV`; settings: pi0_libero, openvla_libero, groot_robocasa, pi05_robocasa, pi05_robocasa_multistage; folds `seen_*` (every episode tested once); detectors: full, feat_only, stac_cumsum. Script: `scripts/opv_analysis.py` (definitions in its docstring). All ratios are sums over the 5 test folds. Probes: mean ± sd over seeds (each seed selects its own parameters); training-free rules are deterministic.

**Operating points.** Parameters (alpha, gate cut c) are chosen per rule on the VAL split (val successes lost <= budget B, maximal val failure time saved, summed over folds), then evaluated on TEST. Val numbers of calibrated rules are leave-one-out for the calibration successes (decision of experiment H: with the rule's `>=` comparison, in-sample, every calibration maximum alarms on itself, so a per-task threshold from n val successes loses >= 1/n of them on val by construction; the in-sample selection is given as a sensitivity below). Timer quantile: numpy `method='higher'` (an observed length), abort at call Q+1. Gate cuts c: union over folds of the train-split failure rates (+ inf); a gated task's episodes are not started (a = 0). Successes aborted at their last call count as lost; a failure counts as caught only if aborted before its last call.

## Counts

| setting | episodes | failures | tasks | mean length success | mean length failure | failure share of robot time | test episodes (sum over folds) | gate cuts |
|---|---|---|---|---|---|---|---|---|
| pi0_libero | 500 | 134 (26.8 %) | 10 | 51.2 | 91.8 | 39.6 % | 500 (500 unique) | 17 |
| openvla_libero | 500 | 212 (42.4 %) | 10 | 286.6 | 520.0 | 57.2 % | 500 (500 unique) | 12 |
| groot_robocasa | 4390 | 1592 (36.3 %) | 22 | 36.4 | 90.0 | 58.5 % | 4390 (4390 unique) | 33 |
| pi05_robocasa | 1197 | 214 (17.9 %) | 24 | 14.0 | 26.2 | 28.9 % | 1197 (1197 unique) | 17 |
| pi05_robocasa_multistage | 250 | 128 (51.2 %) | 5 | 39.7 | 76.1 | 66.8 % | 250 (250 unique) | 9 |

## pi0_libero

Test numbers (%) at the val-selected operating point. lost = successes lost, saved = failure time saved, caught = failures caught, total = total robot time saved.

| rule | B=5%: lost | saved | caught | total | B=10%: lost | saved | caught | total | params at 5% / 10% (per seed) |
|---|---|---|---|---|---|---|---|---|---|
| timer | 2.5 | 16.3 | 70.9 | 6.8 | 6.0 | 27.0 | 78.4 | 11.5 | a=0.02 / a=0.05 |
| task_gate | 0.8 | 39.3 | 35.1 | 16.4 | 8.7 | 52.3 | 50.7 | 26.4 | c=0.911765 (k=1.0) / c=0.411765 (k=2.0) |
| full_global | 6.7 ± 0.6 | 39.3 ± 3.0 | 74.9 ± 3.5 | 16.9 ± 1.1 | 9.0 ± 0.5 | 49.9 ± 3.7 | 81.1 ± 1.6 | 21.9 ± 1.5 | a=0.05; a=0.05; a=0.05 / a=0.1; a=0.1; a=0.1 |
| full_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| feat_only_global | 3.8 ± 0.7 | 34.8 ± 4.7 | 60.7 ± 4.6 | 15.3 ± 1.8 | 7.8 ± 0.7 | 46.8 ± 3.9 | 69.9 ± 3.5 | 21.6 ± 1.8 | a=0.05; a=0.05; a=0.05 / a=0.1; a=0.1; a=0.1 |
| feat_only_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| stac_cumsum_global | 4.9 | 27.4 | 57.5 | 12.3 | 9.8 | 34.6 | 65.7 | 16.3 | a=0.05 / a=0.1 |
| stac_cumsum_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible / none feasible |
| gate+stac_cumsum_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible / none feasible |
| gate+feat_only_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| gate+timer | 3.0 | 48.9 | 71.6 | 20.5 | 10.7 | 61.2 | 85.8 | 30.1 | a=0.01, c=0.911765 (k=1.0) / a=0.01, c=0.411765 (k=2.0) |
| stac_cumsum_pertask OR timer | never* | never* | never* | never* | never* | never* | never* | never* | none feasible / none feasible |
| feat_only_pertask OR timer | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| full_pertaskV (extra) | 6.7 ± 0.6 | 39.3 ± 3.0 | 74.9 ± 3.5 | 16.9 ± 1.1 | 9.0 ± 0.5 | 49.9 ± 3.7 | 81.1 ± 1.6 | 21.9 ± 1.5 | a=0.05; a=0.05; a=0.05 / a=0.1; a=0.1; a=0.1 |
| feat_only_pertaskV (extra) | 3.8 ± 0.7 | 34.8 ± 4.7 | 60.7 ± 4.6 | 15.3 ± 1.8 | 7.8 ± 0.7 | 46.8 ± 3.9 | 69.9 ± 3.5 | 21.6 ± 1.8 | a=0.05; a=0.05; a=0.05 / a=0.1; a=0.1; a=0.1 |
| stac_cumsum_pertaskV (extra) | 4.9 | 27.4 | 57.5 | 12.3 | 9.8 | 34.6 | 65.7 | 16.3 | a=0.05 / a=0.1 |

`never*` = no parameter meets the budget on val (LOO) for any seed; the rule then does nothing (0 / 0). `†k` = k seeds had no feasible parameter and contribute 0 / 0 to the mean. `_pertaskV` (extra, not in the spec) = per-task threshold only where the task's split-conformal quantile is not capped at the maximum (ceil((n+1)(1-alpha)) <= n), else the global one. References: `never` = 0 / 0, `oracle_start` = 0 lost / 100 saved (see sanity checks).

## openvla_libero

Test numbers (%) at the val-selected operating point. lost = successes lost, saved = failure time saved, caught = failures caught, total = total robot time saved.

| rule | B=5%: lost | saved | caught | total | B=10%: lost | saved | caught | total | params at 5% / 10% (per seed) |
|---|---|---|---|---|---|---|---|---|---|
| timer | 2.8 | 9.1 | 100.0 | 5.5 | 10.8 | 21.0 | 100.0 | 13.1 | a=0.01 / a=0.1 |
| task_gate | 4.5 | 17.5 | 17.5 | 12.9 | 4.5 | 17.5 | 17.5 | 12.9 | c=0.735294 (k=1.0) / c=0.735294 (k=1.0) |
| full_global | 4.5 ± 0.3 | 20.1 ± 2.7 | 81.0 ± 9.1 | 12.3 ± 1.5 | 10.5 ± 1.1 | 39.2 ± 2.0 | 93.1 ± 2.6 | 24.7 ± 1.7 | a=0.01; a=0.01; a=0.01 / a=0.1; a=0.1; a=0.1 |
| full_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| feat_only_global | 2.3 ± 0.7 | 13.1 ± 2.7 | 38.5 ± 6.4 | 7.9 ± 1.7 | 8.4 ± 0.7 | 33.8 ± 6.5 | 75.9 ± 14.1 | 21.0 ± 3.8 | a=0.01; a=0.01; a=0.01 / a=0.1; a=0.1; a=0.1 |
| feat_only_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| stac_cumsum_global | 3.5 | 9.3 | 32.1 | 5.7 | 4.9 | 12.3 | 38.7 | 7.7 | a=0.01 / a=0.1 |
| stac_cumsum_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible / none feasible |
| gate+stac_cumsum_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible / none feasible |
| gate+feat_only_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| gate+timer | 4.9 | 15.6 | 100.0 | 10.6 | 6.9 | 26.2 | 100.0 | 18.2 | a=0.01, c=0.742857 (k=0.4) / a=0.01, c=0.735294 (k=1.0) |
| stac_cumsum_pertask OR timer | never* | never* | never* | never* | never* | never* | never* | never* | none feasible / none feasible |
| feat_only_pertask OR timer | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| full_pertaskV (extra) | 4.5 ± 0.3 | 20.1 ± 2.7 | 81.0 ± 9.1 | 12.3 ± 1.5 | 10.5 ± 1.1 | 39.2 ± 2.0 | 93.1 ± 2.6 | 24.7 ± 1.7 | a=0.01; a=0.01; a=0.01 / a=0.1; a=0.1; a=0.1 |
| feat_only_pertaskV (extra) | 2.3 ± 0.7 | 13.1 ± 2.7 | 38.5 ± 6.4 | 7.9 ± 1.7 | 8.4 ± 0.7 | 33.8 ± 6.5 | 75.9 ± 14.1 | 21.0 ± 3.8 | a=0.01; a=0.01; a=0.01 / a=0.1; a=0.1; a=0.1 |
| stac_cumsum_pertaskV (extra) | 3.5 | 9.3 | 32.1 | 5.7 | 4.9 | 12.3 | 38.7 | 7.7 | a=0.01 / a=0.1 |

`never*` = no parameter meets the budget on val (LOO) for any seed; the rule then does nothing (0 / 0). `†k` = k seeds had no feasible parameter and contribute 0 / 0 to the mean. `_pertaskV` (extra, not in the spec) = per-task threshold only where the task's split-conformal quantile is not capped at the maximum (ceil((n+1)(1-alpha)) <= n), else the global one. References: `never` = 0 / 0, `oracle_start` = 0 lost / 100 saved (see sanity checks).

## groot_robocasa

Test numbers (%) at the val-selected operating point. lost = successes lost, saved = failure time saved, caught = failures caught, total = total robot time saved.

| rule | B=5%: lost | saved | caught | total | B=10%: lost | saved | caught | total | params at 5% / 10% (per seed) |
|---|---|---|---|---|---|---|---|---|---|
| timer | 5.0 | 24.8 | 93.0 | 15.1 | 9.5 | 33.1 | 93.0 | 20.5 | a=0.05 / a=0.1 |
| task_gate | 4.7 | 29.4 | 29.4 | 19.6 | 9.7 | 43.3 | 43.3 | 31.2 | c=0.683824 (k=3.0) / c=0.558824 (k=4.8) |
| full_global | 5.0 ± 0.3 | 40.0 ± 0.7 | 92.1 ± 1.1 | 24.4 ± 0.4 | 10.5 ± 0.1 | 56.0 ± 0.7 | 96.9 ± 0.2 | 35.5 ± 0.6 | a=0.05; a=0.05; a=0.05 / a=0.1; a=0.1; a=0.1 |
| full_pertask | never* | never* | never* | never* | 6.2 ± 0.6 | 36.2 ± 0.1 | 83.9 ± 0.8 | 22.4 ± 0.1 | none feasible; none feasible; none feasible / a=0.05; a=0.05; a=0.05 |
| feat_only_global | 4.9 ± 0.4 | 37.2 ± 1.3 | 89.7 ± 0.5 | 22.7 ± 0.8 | 9.9 ± 0.3 | 48.9 ± 1.5 | 95.6 ± 0.3 | 30.6 ± 1.0 | a=0.05; a=0.05; a=0.05 / a=0.1; a=0.1; a=0.1 |
| feat_only_pertask | never* | never* | never* | never* | 9.1 ± 0.3 | 37.1 ± 1.0 | 81.9 ± 1.4 | 23.2 ± 0.7 | none feasible; none feasible; none feasible / a=0.1; a=0.1; a=0.1 |
| stac_cumsum_global | 4.9 | 28.7 | 73.3 | 17.6 | 8.7 | 37.5 | 84.2 | 23.4 | a=0.05 / a=0.1 |
| stac_cumsum_pertask | never* | never* | never* | never* | 7.5 | 32.0 | 75.8 | 19.9 | none feasible / a=0.1 |
| gate+stac_cumsum_pertask | never* | never* | never* | never* | 7.1 | 42.2 | 76.1 | 26.9 | none feasible / a=0.01, c=0.816176 (k=2.0) |
| gate+feat_only_pertask | never* | never* | never* | never* | 8.1 ± 0.5 | 44.8 ± 0.9 | 81.0 ± 1.7 | 28.6 ± 0.7 | none feasible; none feasible; none feasible / a=0.01, c=0.816176 (k=2.0); a=0.01, c=0.816176 (k=2.0); a=0.01, c=0.816176 (k=2.0) |
| gate+timer | 4.9 | 33.2 | 93.0 | 21.1 | 10.3 | 49.6 | 93.0 | 32.4 | a=0.02, c=0.816176 (k=2.0) / a=0.05, c=0.669118 (k=3.4) |
| stac_cumsum_pertask OR timer | never* | never* | never* | never* | 7.1 | 35.1 | 94.8 | 21.6 | none feasible / a=0.1 |
| feat_only_pertask OR timer | never* | never* | never* | never* | 8.1 ± 0.5 | 38.0 ± 1.0 | 95.5 ± 0.3 | 23.5 ± 0.7 | none feasible; none feasible; none feasible / a=0.1; a=0.1; a=0.1 |
| full_pertaskV (extra) | 1.7 ± 0.3 | 24.4 ± 0.9 | 79.8 ± 1.0 | 14.6 ± 0.6 | 7.2 ± 0.5 | 42.1 ± 0.8 | 92.1 ± 1.0 | 25.9 ± 0.5 | a=0.02; a=0.02; a=0.02 / a=0.05; a=0.05; a=0.05 |
| feat_only_pertaskV (extra) | 2.2 ± 0.1 | 24.0 ± 1.7 | 72.8 ± 5.0 | 14.4 ± 1.0 | 6.9 ± 0.6 | 39.2 ± 1.3 | 90.7 ± 0.5 | 24.2 ± 0.9 | a=0.02; a=0.02; a=0.02 / a=0.05; a=0.05; a=0.05 |
| stac_cumsum_pertaskV (extra) | 1.9 | 15.5 | 48.4 | 9.3 | 8.3 | 35.8 | 79.1 | 22.3 | a=0.02 / a=0.1 |

`never*` = no parameter meets the budget on val (LOO) for any seed; the rule then does nothing (0 / 0). `†k` = k seeds had no feasible parameter and contribute 0 / 0 to the mean. `_pertaskV` (extra, not in the spec) = per-task threshold only where the task's split-conformal quantile is not capped at the maximum (ceil((n+1)(1-alpha)) <= n), else the global one. References: `never` = 0 / 0, `oracle_start` = 0 lost / 100 saved (see sanity checks).

## pi05_robocasa

Test numbers (%) at the val-selected operating point. lost = successes lost, saved = failure time saved, caught = failures caught, total = total robot time saved.

| rule | B=5%: lost | saved | caught | total | B=10%: lost | saved | caught | total | params at 5% / 10% (per seed) |
|---|---|---|---|---|---|---|---|---|---|
| timer | 2.4 | 21.9 | 71.5 | 6.7 | 8.0 | 36.2 | 94.9 | 11.6 | a=0.01 / a=0.1 |
| task_gate | 4.3 | 18.7 | 17.8 | 8.5 | 9.1 | 31.3 | 33.2 | 14.6 | c=0.441176 (k=1.6) / c=0.294118 (k=3.2) |
| full_global | 3.9 ± 0.6 | 34.2 ± 1.2 | 77.1 ± 2.0 | 10.9 ± 0.3 | 8.3 ± 0.1 | 42.9 ± 1.5 | 84.9 ± 3.8 | 14.7 ± 0.4 | a=0.05; a=0.05; a=0.05 / a=0.1; a=0.1; a=0.1 |
| full_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| feat_only_global | 3.7 ± 0.8 | 29.6 ± 1.4 | 61.1 ± 3.8 | 10.2 ± 0.7 | 8.1 ± 0.9 | 40.4 ± 2.0 | 74.8 ± 1.2 | 14.7 ± 1.1 | a=0.05; a=0.05; a=0.05 / a=0.1; a=0.1; a=0.1 |
| feat_only_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| stac_cumsum_global | 3.4 | 29.9 | 65.0 | 10.1 | 7.1 | 39.5 | 76.6 | 14.0 | a=0.05 / a=0.1 |
| stac_cumsum_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible / none feasible |
| gate+stac_cumsum_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible / none feasible |
| gate+feat_only_pertask | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| gate+timer | 4.5 | 28.6 | 72.0 | 10.0 | 10.4 | 44.9 | 81.3 | 18.4 | a=0.01, c=0.529412 (k=0.8) / a=0.01, c=0.411765 (k=3.0) |
| stac_cumsum_pertask OR timer | never* | never* | never* | never* | never* | never* | never* | never* | none feasible / none feasible |
| feat_only_pertask OR timer | never* | never* | never* | never* | never* | never* | never* | never* | none feasible; none feasible; none feasible / none feasible; none feasible; none feasible |
| full_pertaskV (extra) | 3.9 ± 0.6 | 34.2 ± 1.2 | 77.1 ± 2.0 | 10.9 ± 0.3 | 8.3 ± 0.1 | 42.9 ± 1.5 | 84.9 ± 3.8 | 14.7 ± 0.4 | a=0.05; a=0.05; a=0.05 / a=0.1; a=0.1; a=0.1 |
| feat_only_pertaskV (extra) | 3.7 ± 0.8 | 29.6 ± 1.4 | 61.1 ± 3.8 | 10.2 ± 0.7 | 8.1 ± 0.9 | 40.4 ± 2.0 | 74.8 ± 1.2 | 14.7 ± 1.1 | a=0.05; a=0.05; a=0.05 / a=0.1; a=0.1; a=0.1 |
| stac_cumsum_pertaskV (extra) | 3.4 | 29.9 | 65.0 | 10.1 | 7.1 | 39.5 | 76.6 | 14.0 | a=0.05 / a=0.1 |

`never*` = no parameter meets the budget on val (LOO) for any seed; the rule then does nothing (0 / 0). `†k` = k seeds had no feasible parameter and contribute 0 / 0 to the mean. `_pertaskV` (extra, not in the spec) = per-task threshold only where the task's split-conformal quantile is not capped at the maximum (ceil((n+1)(1-alpha)) <= n), else the global one. References: `never` = 0 / 0, `oracle_start` = 0 lost / 100 saved (see sanity checks).

## pi05_robocasa_multistage

Test numbers (%) at the val-selected operating point. lost = successes lost, saved = failure time saved, caught = failures caught, total = total robot time saved.

| rule | B=5%: lost | saved | caught | total | B=10%: lost | saved | caught | total | params at 5% / 10% (per seed) |
|---|---|---|---|---|---|---|---|---|---|
| timer | never* | never* | never* | never* | 9.0 | 28.5 | 93.0 | 20.2 | none feasible / a=0.1 |
| task_gate | 0.0 | 0.0 | 0.0 | 0.0 | 10.7 | 33.9 | 36.7 | 25.9 | c=inf (k=0) / c=0.705882 (k=1.2) |
| full_global | never* | never* | never* | never* | 13.7 ± 5.9 | 45.8 ± 8.6 | 74.7 ± 1.6 | 33.6 ± 7.5 | none feasible; none feasible; none feasible / a=0.01; a=0.01; a=0.2 |
| full_pertask | never* | never* | never* | never* | 13.7 ± 5.9 | 45.8 ± 8.6 | 74.7 ± 1.6 | 33.6 ± 7.5 | none feasible; none feasible; none feasible / a=0.01; a=0.01; a=0.2 |
| feat_only_global | never* | never* | never* | never* | 5.7 ± 2.2 | 32.0 ± 1.3 | 60.7 ± 4.7 | 22.4 ± 1.1 | none feasible; none feasible; none feasible / a=0.01; a=0.01; a=0.01 |
| feat_only_pertask | never* | never* | never* | never* | 5.7 ± 2.2 | 32.0 ± 1.3 | 60.7 ± 4.7 | 22.4 ± 1.1 | none feasible; none feasible; none feasible / a=0.01; a=0.01; a=0.01 |
| stac_cumsum_global | never* | never* | never* | never* | 6.6 | 31.8 | 68.0 | 22.3 | none feasible / a=0.01 |
| stac_cumsum_pertask | never* | never* | never* | never* | 6.6 | 31.8 | 68.0 | 22.3 | none feasible / a=0.01 |
| gate+stac_cumsum_pertask | never* | never* | never* | never* | 6.6 | 31.8 | 68.0 | 22.3 | none feasible / a=0.01, c=inf (k=0) |
| gate+feat_only_pertask | never* | never* | never* | never* | 5.7 ± 2.2 | 32.0 ± 1.3 | 60.7 ± 4.7 | 22.4 ± 1.1 | none feasible; none feasible; none feasible / a=0.01, c=inf (k=0); a=0.01, c=inf (k=0); a=0.01, c=inf (k=0) |
| gate+timer | never* | never* | never* | never* | 10.7 | 38.9 | 82.0 | 28.2 | none feasible / a=0.01, c=0.823529 (k=0.8) |
| stac_cumsum_pertask OR timer | never* | never* | never* | never* | 11.5 | 40.2 | 93.8 | 28.5 | none feasible / a=0.15 |
| feat_only_pertask OR timer | never* | never* | never* | never* | 10.1 ± 3.8 | 40.3 ± 2.0 | 91.1 ± 3.9 | 28.4 ± 1.7 | none feasible; none feasible; none feasible / a=0.15; a=0.15; a=0.01 |
| full_pertaskV (extra) | never* | never* | never* | never* | 13.7 ± 5.9 | 45.8 ± 8.6 | 74.7 ± 1.6 | 33.6 ± 7.5 | none feasible; none feasible; none feasible / a=0.01; a=0.01; a=0.2 |
| feat_only_pertaskV (extra) | never* | never* | never* | never* | 5.7 ± 2.2 | 32.0 ± 1.3 | 60.7 ± 4.7 | 22.4 ± 1.1 | none feasible; none feasible; none feasible / a=0.01; a=0.01; a=0.01 |
| stac_cumsum_pertaskV (extra) | never* | never* | never* | never* | 6.6 | 31.8 | 68.0 | 22.3 | none feasible / a=0.01 |

`never*` = no parameter meets the budget on val (LOO) for any seed; the rule then does nothing (0 / 0). `†k` = k seeds had no feasible parameter and contribute 0 / 0 to the mean. `_pertaskV` (extra, not in the spec) = per-task threshold only where the task's split-conformal quantile is not capped at the maximum (ceil((n+1)(1-alpha)) <= n), else the global one. References: `never` = 0 / 0, `oracle_start` = 0 lost / 100 saved (see sanity checks).

## Cross-setting: test failure time saved (%) at the 10 % budget (realised test successes lost in parentheses)

| rule | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| timer | 27.0 (6.0) | 21.0 (10.8) | 33.1 (9.5) | 36.2 (8.0) | 28.5 (9.0) |
| task_gate | 52.3 (8.7) | 17.5 (4.5) | 43.3 (9.7) | 31.3 (9.1) | 33.9 (10.7) |
| full_global | 49.9 ± 3.7 (9.0 ± 0.5) | 39.2 ± 2.0 (10.5 ± 1.1) | 56.0 ± 0.7 (10.5 ± 0.1) | 42.9 ± 1.5 (8.3 ± 0.1) | 45.8 ± 8.6 (13.7 ± 5.9) |
| full_pertask | never* | never* | 36.2 ± 0.1 (6.2 ± 0.6) | never* | 45.8 ± 8.6 (13.7 ± 5.9) |
| feat_only_global | 46.8 ± 3.9 (7.8 ± 0.7) | 33.8 ± 6.5 (8.4 ± 0.7) | 48.9 ± 1.5 (9.9 ± 0.3) | 40.4 ± 2.0 (8.1 ± 0.9) | 32.0 ± 1.3 (5.7 ± 2.2) |
| feat_only_pertask | never* | never* | 37.1 ± 1.0 (9.1 ± 0.3) | never* | 32.0 ± 1.3 (5.7 ± 2.2) |
| stac_cumsum_global | 34.6 (9.8) | 12.3 (4.9) | 37.5 (8.7) | 39.5 (7.1) | 31.8 (6.6) |
| stac_cumsum_pertask | never* | never* | 32.0 (7.5) | never* | 31.8 (6.6) |
| gate+stac_cumsum_pertask | never* | never* | 42.2 (7.1) | never* | 31.8 (6.6) |
| gate+feat_only_pertask | never* | never* | 44.8 ± 0.9 (8.1 ± 0.5) | never* | 32.0 ± 1.3 (5.7 ± 2.2) |
| gate+timer | 61.2 (10.7) | 26.2 (6.9) | 49.6 (10.3) | 44.9 (10.4) | 38.9 (10.7) |
| stac_cumsum_pertask OR timer | never* | never* | 35.1 (7.1) | never* | 40.2 (11.5) |
| feat_only_pertask OR timer | never* | never* | 38.0 ± 1.0 (8.1 ± 0.5) | never* | 40.3 ± 2.0 (10.1 ± 3.8) |
| full_pertaskV | 49.9 ± 3.7 (9.0 ± 0.5) | 39.2 ± 2.0 (10.5 ± 1.1) | 42.1 ± 0.8 (7.2 ± 0.5) | 42.9 ± 1.5 (8.3 ± 0.1) | 45.8 ± 8.6 (13.7 ± 5.9) |
| feat_only_pertaskV | 46.8 ± 3.9 (7.8 ± 0.7) | 33.8 ± 6.5 (8.4 ± 0.7) | 39.2 ± 1.3 (6.9 ± 0.6) | 40.4 ± 2.0 (8.1 ± 0.9) | 32.0 ± 1.3 (5.7 ± 2.2) |
| stac_cumsum_pertaskV | 34.6 (9.8) | 12.3 (4.9) | 35.8 (8.3) | 39.5 (7.1) | 31.8 (6.6) |

### Same, 5 % budget

| rule | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| timer | 16.3 (2.5) | 9.1 (2.8) | 24.8 (5.0) | 21.9 (2.4) | never* |
| task_gate | 39.3 (0.8) | 17.5 (4.5) | 29.4 (4.7) | 18.7 (4.3) | 0.0 (0.0) |
| full_global | 39.3 ± 3.0 (6.7 ± 0.6) | 20.1 ± 2.7 (4.5 ± 0.3) | 40.0 ± 0.7 (5.0 ± 0.3) | 34.2 ± 1.2 (3.9 ± 0.6) | never* |
| full_pertask | never* | never* | never* | never* | never* |
| feat_only_global | 34.8 ± 4.7 (3.8 ± 0.7) | 13.1 ± 2.7 (2.3 ± 0.7) | 37.2 ± 1.3 (4.9 ± 0.4) | 29.6 ± 1.4 (3.7 ± 0.8) | never* |
| feat_only_pertask | never* | never* | never* | never* | never* |
| stac_cumsum_global | 27.4 (4.9) | 9.3 (3.5) | 28.7 (4.9) | 29.9 (3.4) | never* |
| stac_cumsum_pertask | never* | never* | never* | never* | never* |
| gate+stac_cumsum_pertask | never* | never* | never* | never* | never* |
| gate+feat_only_pertask | never* | never* | never* | never* | never* |
| gate+timer | 48.9 (3.0) | 15.6 (4.9) | 33.2 (4.9) | 28.6 (4.5) | never* |
| stac_cumsum_pertask OR timer | never* | never* | never* | never* | never* |
| feat_only_pertask OR timer | never* | never* | never* | never* | never* |
| full_pertaskV | 39.3 ± 3.0 (6.7 ± 0.6) | 20.1 ± 2.7 (4.5 ± 0.3) | 24.4 ± 0.9 (1.7 ± 0.3) | 34.2 ± 1.2 (3.9 ± 0.6) | never* |
| feat_only_pertaskV | 34.8 ± 4.7 (3.8 ± 0.7) | 13.1 ± 2.7 (2.3 ± 0.7) | 24.0 ± 1.7 (2.2 ± 0.1) | 29.6 ± 1.4 (3.7 ± 0.8) | never* |
| stac_cumsum_pertaskV | 27.4 (4.9) | 9.3 (3.5) | 15.5 (1.9) | 29.9 (3.4) | never* |

### Sensitivity: in-sample val selection (`>=`, calibration successes included), 10 % budget

| rule | pi0_libero | openvla_libero | groot_robocasa | pi05_robocasa | pi05_robocasa_multistage |
|---|---|---|---|---|---|
| timer | 34.8 (12.0) | 26.1 (14.6) | 33.1 (9.5) | 39.2 (10.9) | 28.5 (9.0) |
| task_gate | 52.3 (8.7) | 17.5 (4.5) | 43.3 (9.7) | 31.3 (9.1) | 33.9 (10.7) |
| full_global | 49.9 ± 3.7 (9.0 ± 0.5) | 39.2 ± 2.0 (10.5 ± 1.1) | 56.0 ± 0.7 (10.5 ± 0.1) | 42.9 ± 1.5 (8.3 ± 0.1) | 46.0 ± 2.4 (14.5 ± 2.6) |
| full_pertask | never* | never* | 43.7 ± 0.7 (9.9 ± 0.3) | never* | 46.0 ± 2.4 (14.5 ± 2.6) |
| feat_only_global | 46.8 ± 3.9 (7.8 ± 0.7) | 33.8 ± 6.5 (8.4 ± 0.7) | 48.9 ± 1.5 (9.9 ± 0.3) | 40.4 ± 2.0 (8.1 ± 0.9) | 45.5 ± 3.3 (12.6 ± 2.9) |
| feat_only_pertask | never* | never* | 37.1 ± 1.0 (9.1 ± 0.3) | never* | 45.5 ± 3.3 (12.6 ± 2.9) |
| stac_cumsum_global | 34.6 (9.8) | 12.3 (4.9) | 37.5 (8.7) | 39.5 (7.1) | 47.9 (13.9) |
| stac_cumsum_pertask | never* | never* | 35.9 (10.9) | never* | 47.9 (13.9) |
| gate+stac_cumsum_pertask | never* | never* | 44.3 (9.7) | never* | 47.9 (13.9) |
| gate+feat_only_pertask | never* | never* | 46.3 ± 0.6 (10.8 ± 0.2) | never* | 45.5 ± 3.3 (12.6 ± 2.9) |
| gate+timer | 65.2 (13.4) | 29.5 (10.1) | 50.5 (10.9) | 49.8 (11.7) | 45.1 (13.1) |
| stac_cumsum_pertask OR timer | never* | never* | 38.3 (9.1) | never* | 42.2 (12.3) |
| feat_only_pertask OR timer | never* | never* | 40.2 ± 1.0 (9.4 ± 0.6) | never* | 43.8 ± 0.8 (12.3 ± 1.4) |
| full_pertaskV | 49.9 ± 3.7 (9.0 ± 0.5) | 39.2 ± 2.0 (10.5 ± 1.1) | 50.8 ± 0.5 (11.6 ± 0.3) | 42.9 ± 1.5 (8.3 ± 0.1) | 46.0 ± 2.4 (14.5 ± 2.6) |
| feat_only_pertaskV | 46.8 ± 3.9 (7.8 ± 0.7) | 33.8 ± 6.5 (8.4 ± 0.7) | 42.8 ± 1.6 (10.1 ± 0.3) | 40.4 ± 2.0 (8.1 ± 0.9) | 45.5 ± 3.3 (12.6 ± 2.9) |
| stac_cumsum_pertaskV | 34.6 (9.8) | 12.3 (4.9) | 35.9 (10.9) | 39.5 (7.1) | 47.9 (13.9) |

## Frontier quality on test (test-selected envelope, optimistic; for ranking rule families only)

Per rule: seed-mean test points per parameter value; AUC20 = mean over loss levels x in [0, 20 %] of the best failure time saved with test successes lost <= x; S5 / S10 = best saved with test lost <= 5 / 10 %.

| rule | pi0_libero AUC20 / S5 / S10 | openvla_libero AUC20 / S5 / S10 | groot_robocasa AUC20 / S5 / S10 | pi05_robocasa AUC20 / S5 / S10 | pi05_robocasa_multistage AUC20 / S5 / S10 |
|---|---|---|---|---|---|
| timer | 26.0 / 16.3 / 27.0 | 15.5 / 9.1 / 12.4 | 27.7 / 24.8 / 33.1 | 31.0 / 28.9 / 36.2 | 21.3 / 17.6 / 28.5 |
| task_gate | 47.5 / 39.3 / 52.3 | 15.6 / 17.5 / 17.5 | 38.6 / 29.4 / 43.3 | 23.5 / 18.7 / 31.3 | 21.7 / 0.0 / 30.0 |
| full_global | 39.5 / 22.6 / 49.9 | 26.5 / 20.1 / 20.1 | 44.6 / 24.4 / 40.0 | 38.5 / 34.2 / 42.9 | 22.6 / 0.0 / 35.3 |
| full_pertask | 16.8 / 0.0 / 0.0 | 10.5 / 0.0 / 0.0 | 31.5 / 0.0 / 43.7 | 13.8 / 0.0 / 0.0 | 22.6 / 0.0 / 35.3 |
| feat_only_global | 41.6 / 34.8 / 46.8 | 27.0 / 13.1 / 33.8 | 39.7 / 37.2 / 48.9 | 35.0 / 29.6 / 40.4 | 27.9 / 0.0 / 32.0 |
| feat_only_pertask | 18.7 / 0.0 / 0.0 | 10.3 / 0.0 / 0.0 | 27.5 / 0.0 / 37.1 | 15.2 / 0.0 / 0.0 | 27.9 / 0.0 / 32.0 |
| stac_cumsum_global | 27.4 / 27.4 / 34.6 | 14.2 / 12.3 / 12.3 | 32.3 / 28.7 / 37.5 | 35.3 / 29.9 / 39.5 | 26.2 / 0.0 / 31.8 |
| stac_cumsum_pertask | 15.0 / 0.0 / 0.0 | 6.3 / 0.0 / 0.0 | 26.8 / 28.1 / 32.0 | 17.0 / 0.0 / 0.0 | 26.2 / 0.0 / 31.8 |
| gate+stac_cumsum_pertask | 22.9 / 0.0 / 0.0 | 8.1 / 0.0 / 0.0 | 39.9 / 28.1 / 48.6 | 18.5 / 0.0 / 0.0 | 28.4 / 0.0 / 31.8 |
| gate+feat_only_pertask | 24.4 / 0.0 / 0.0 | 11.7 / 0.0 / 0.0 | 38.9 / 0.0 / 44.8 | 16.3 / 0.0 / 0.0 | 31.0 / 0.0 / 32.0 |
| gate+timer | 51.4 / 48.9 / 55.5 | 23.9 / 15.6 / 26.2 | 43.8 / 33.2 / 48.0 | 38.7 / 30.5 / 42.4 | 29.9 / 17.6 / 28.5 |
| stac_cumsum_pertask OR timer | 14.3 / 0.0 / 0.0 | 5.6 / 0.0 / 0.0 | 29.1 / 0.0 / 38.3 | 16.0 / 0.0 / 0.0 | 22.5 / 0.0 / 37.1 |
| feat_only_pertask OR timer | 16.3 / 0.0 / 0.0 | 8.4 / 0.0 / 0.0 | 28.8 / 0.0 / 38.0 | 14.3 / 0.0 / 0.0 | 24.4 / 0.0 / 38.1 |
| full_pertaskV | 37.9 / 22.6 / 49.9 | 26.5 / 20.1 / 20.1 | 38.1 / 24.4 / 42.1 | 36.7 / 34.2 / 42.9 | 22.6 / 0.0 / 35.3 |
| feat_only_pertaskV | 39.8 / 34.8 / 46.8 | 26.8 / 13.1 / 33.8 | 34.1 / 24.0 / 39.2 | 34.6 / 29.6 / 40.4 | 27.9 / 0.0 / 32.0 |
| stac_cumsum_pertaskV | 28.0 / 27.4 / 34.6 | 13.1 / 12.3 / 12.3 | 29.9 / 15.5 / 35.8 | 35.4 / 29.9 / 39.5 | 26.2 / 0.0 / 31.8 |

Best three rules by AUC20 per setting: pi0_libero: gate+timer (51.4), task_gate (47.5), feat_only_global (41.6); openvla_libero: feat_only_global (27.0), feat_only_pertaskV (26.8), full_pertaskV (26.5); groot_robocasa: full_global (44.6), gate+timer (43.8), gate+stac_cumsum_pertask (39.9); pi05_robocasa: gate+timer (38.7), full_global (38.5), full_pertaskV (36.7); pi05_robocasa_multistage: gate+feat_only_pertask (31.0), gate+timer (29.9), gate+stac_cumsum_pertask (28.4)

## Nominal alpha vs realised successes lost (%): test (val LOO), calibrated rules, mean over seeds

The val LOO loss at the smallest alpha is the lowest loss a rule can certify on val; budgets below it are infeasible (with n calibration successes and the quantile capped at the maximum, LOO loss >= 1/n).

| setting | rule | a=0.01 | a=0.02 | a=0.05 | a=0.1 | a=0.15 | a=0.2 | a=0.3 |
|---|---|---|---|---|---|---|---|---|
| pi0_libero | timer | 2.2 (2.3) | 2.5 (2.3) | 6.0 (5.5) | 12.0 (10.5) | 15.3 (15.5) | 18.9 (19.5) | 28.4 (30.5) |
| pi0_libero | full_global | 2.4 (2.3) | 2.4 (2.3) | 6.7 (4.4) | 9.0 (9.1) | 12.8 (13.3) | 19.3 (18.2) | 29.6 (28.8) |
| pi0_libero | full_pertask | 12.0 (15.0) | 12.0 (15.0) | 15.3 (16.7) | 16.8 (19.8) | 18.9 (22.6) | 23.1 (25.6) | 32.9 (31.4) |
| pi0_libero | feat_only_global | 1.4 (2.3) | 1.4 (2.3) | 3.8 (4.5) | 7.8 (9.1) | 12.7 (13.5) | 18.7 (18.3) | 29.2 (28.5) |
| pi0_libero | feat_only_pertask | 11.7 (15.0) | 11.7 (15.0) | 13.2 (16.5) | 15.3 (18.6) | 17.9 (20.2) | 19.5 (22.3) | 27.9 (25.5) |
| pi0_libero | stac_cumsum_global | 3.3 (2.3) | 3.3 (2.3) | 4.9 (4.5) | 9.8 (8.6) | 14.5 (13.2) | 20.8 (18.6) | 29.0 (29.1) |
| pi0_libero | stac_cumsum_pertask | 12.3 (14.1) | 12.3 (14.1) | 12.8 (15.5) | 14.2 (18.2) | 15.8 (20.0) | 18.3 (21.8) | 26.2 (25.9) |
| pi0_libero | gate+stac_cumsum_pertask | 44.6 (45.3) | 44.6 (45.3) | 44.8 (45.9) | 45.3 (46.8) | 45.9 (47.4) | 46.6 (48.0) | 52.3 (49.3) |
| pi0_libero | gate+feat_only_pertask | 44.5 (45.6) | 44.5 (45.6) | 45.0 (46.2) | 45.6 (47.0) | 46.4 (47.6) | 47.0 (48.4) | 52.2 (49.4) |
| pi0_libero | full_pertaskV | 2.4 (2.3) | 2.4 (2.3) | 6.7 (4.4) | 9.0 (9.1) | 16.8 (18.9) | 23.1 (25.6) | 32.9 (31.4) |
| pi0_libero | feat_only_pertaskV | 1.4 (2.3) | 1.4 (2.3) | 3.8 (4.5) | 7.8 (9.1) | 16.6 (18.3) | 19.5 (22.3) | 27.9 (25.5) |
| pi0_libero | stac_cumsum_pertaskV | 3.3 (2.3) | 3.3 (2.3) | 4.9 (4.5) | 9.8 (8.6) | 13.7 (15.5) | 18.3 (21.8) | 26.2 (25.9) |
| openvla_libero | timer | 2.8 (3.3) | 2.8 (3.3) | 5.9 (7.7) | 10.8 (9.9) | 14.6 (12.2) | 20.5 (17.1) | 30.9 (25.4) |
| openvla_libero | full_global | 4.5 (2.8) | 4.5 (2.8) | 4.5 (2.8) | 10.5 (8.1) | 15.4 (13.6) | 21.5 (19.3) | 33.4 (27.4) |
| openvla_libero | full_pertask | 13.4 (10.9) | 13.4 (10.9) | 13.4 (10.9) | 17.7 (15.1) | 21.8 (19.7) | 26.6 (24.7) | 36.1 (31.5) |
| openvla_libero | feat_only_global | 2.3 (2.8) | 2.3 (2.8) | 2.3 (2.8) | 8.4 (7.7) | 14.4 (13.4) | 19.2 (19.0) | 31.8 (26.9) |
| openvla_libero | feat_only_pertask | 12.3 (10.9) | 12.3 (10.9) | 12.3 (10.9) | 17.0 (15.1) | 21.4 (19.3) | 25.5 (24.1) | 34.8 (30.4) |
| openvla_libero | stac_cumsum_global | 3.5 (2.8) | 3.5 (2.8) | 3.5 (2.8) | 4.9 (8.3) | 10.1 (13.8) | 15.3 (18.8) | 27.1 (27.1) |
| openvla_libero | stac_cumsum_pertask | 12.8 (10.5) | 12.8 (10.5) | 12.8 (10.5) | 14.2 (14.4) | 16.3 (18.2) | 19.8 (20.4) | 29.5 (28.2) |
| openvla_libero | gate+stac_cumsum_pertask | 53.3 (51.2) | 53.3 (51.2) | 53.3 (51.2) | 53.6 (52.4) | 54.1 (54.1) | 55.4 (55.0) | 59.1 (57.5) |
| openvla_libero | gate+feat_only_pertask | 53.5 (51.2) | 53.5 (51.2) | 53.5 (51.2) | 55.0 (52.4) | 56.4 (53.9) | 57.9 (55.8) | 61.3 (58.3) |
| openvla_libero | full_pertaskV | 4.5 (2.8) | 4.5 (2.8) | 4.5 (2.8) | 10.5 (8.1) | 15.4 (13.6) | 26.6 (24.7) | 36.1 (31.5) |
| openvla_libero | feat_only_pertaskV | 2.3 (2.8) | 2.3 (2.8) | 2.3 (2.8) | 8.4 (7.7) | 14.4 (13.4) | 25.5 (24.1) | 34.8 (30.4) |
| openvla_libero | stac_cumsum_pertaskV | 3.5 (2.8) | 3.5 (2.8) | 3.5 (2.8) | 4.9 (8.3) | 10.1 (13.8) | 19.8 (20.4) | 29.5 (28.2) |
| groot_robocasa | timer | 1.4 (1.1) | 2.5 (2.0) | 5.0 (4.8) | 9.5 (8.8) | 13.8 (13.6) | 18.8 (18.0) | 27.1 (26.7) |
| groot_robocasa | full_global | 0.8 (0.9) | 1.7 (1.8) | 5.0 (4.7) | 10.5 (9.8) | 15.0 (14.8) | 20.0 (19.8) | 30.9 (29.8) |
| groot_robocasa | full_pertask | 5.6 (6.0) | 5.7 (6.1) | 6.2 (6.6) | 9.9 (10.2) | 14.6 (14.4) | 19.4 (19.1) | 27.6 (27.3) |
| groot_robocasa | feat_only_global | 1.3 (0.9) | 2.2 (1.8) | 4.9 (4.7) | 9.9 (9.8) | 14.8 (14.7) | 20.1 (19.8) | 29.8 (29.8) |
| groot_robocasa | feat_only_pertask | 5.7 (5.9) | 5.7 (6.0) | 5.9 (6.2) | 9.1 (9.3) | 13.5 (13.4) | 19.0 (18.5) | 27.4 (27.2) |
| groot_robocasa | stac_cumsum_global | 0.8 (0.9) | 1.9 (1.8) | 4.9 (4.7) | 8.7 (9.8) | 13.7 (14.8) | 18.9 (19.8) | 30.0 (29.9) |
| groot_robocasa | stac_cumsum_pertask | 4.7 (5.9) | 4.7 (5.9) | 4.8 (6.0) | 7.5 (8.7) | 10.9 (12.5) | 16.3 (17.8) | 25.2 (26.1) |
| groot_robocasa | gate+stac_cumsum_pertask | 37.3 (37.9) | 37.3 (37.9) | 37.4 (37.9) | 39.4 (39.9) | 41.8 (42.6) | 45.1 (45.9) | 51.0 (51.2) |
| groot_robocasa | gate+feat_only_pertask | 37.9 (37.9) | 37.9 (37.9) | 37.9 (37.9) | 40.1 (40.0) | 43.1 (42.8) | 46.3 (45.8) | 51.9 (51.4) |
| groot_robocasa | full_pertaskV | 0.8 (0.9) | 1.7 (1.8) | 7.2 (7.0) | 11.6 (11.9) | 14.6 (14.4) | 19.4 (19.1) | 27.6 (27.3) |
| groot_robocasa | feat_only_pertaskV | 1.3 (0.9) | 2.2 (1.8) | 6.9 (6.9) | 10.1 (10.4) | 13.5 (13.4) | 19.0 (18.5) | 27.4 (27.2) |
| groot_robocasa | stac_cumsum_pertaskV | 0.8 (0.9) | 1.9 (1.8) | 5.1 (5.2) | 8.3 (9.8) | 10.9 (12.5) | 16.3 (17.8) | 25.2 (26.1) |
| pi05_robocasa | timer | 2.4 (2.5) | 2.4 (2.5) | 4.0 (5.2) | 8.0 (8.7) | 10.9 (11.9) | 13.6 (16.8) | 21.8 (22.5) |
| pi05_robocasa | full_global | 0.5 (0.8) | 1.5 (1.7) | 3.9 (4.6) | 8.3 (9.7) | 13.1 (14.5) | 18.3 (19.6) | 29.4 (29.8) |
| pi05_robocasa | full_pertask | 13.7 (16.4) | 13.9 (16.6) | 14.8 (17.5) | 16.3 (19.6) | 18.8 (21.5) | 21.0 (23.5) | 27.9 (27.3) |
| pi05_robocasa | feat_only_global | 1.2 (0.8) | 1.6 (1.7) | 3.7 (4.7) | 8.1 (9.7) | 14.4 (14.7) | 19.8 (19.6) | 30.3 (29.4) |
| pi05_robocasa | feat_only_pertask | 13.1 (16.3) | 13.1 (16.3) | 13.6 (16.9) | 15.0 (18.6) | 16.8 (20.2) | 18.3 (21.0) | 23.8 (23.2) |
| pi05_robocasa | stac_cumsum_global | 0.8 (0.8) | 1.1 (1.7) | 3.4 (4.7) | 7.1 (9.6) | 13.9 (14.6) | 18.6 (19.8) | 28.7 (29.4) |
| pi05_robocasa | stac_cumsum_pertask | 12.4 (16.3) | 12.5 (16.4) | 12.8 (16.6) | 13.2 (17.1) | 14.0 (18.1) | 15.0 (18.3) | 18.5 (20.6) |
| pi05_robocasa | gate+stac_cumsum_pertask | 49.4 (50.9) | 49.4 (50.9) | 49.5 (51.0) | 49.5 (51.1) | 49.7 (51.2) | 49.9 (51.3) | 51.6 (51.8) |
| pi05_robocasa | gate+feat_only_pertask | 49.2 (50.9) | 49.2 (50.9) | 49.3 (51.1) | 49.5 (51.3) | 49.9 (51.6) | 50.2 (51.8) | 53.2 (52.3) |
| pi05_robocasa | full_pertaskV | 0.5 (0.8) | 1.5 (1.7) | 3.9 (4.6) | 8.3 (9.7) | 16.6 (19.2) | 21.0 (23.5) | 27.9 (27.3) |
| pi05_robocasa | feat_only_pertaskV | 1.2 (0.8) | 1.6 (1.7) | 3.7 (4.7) | 8.1 (9.7) | 15.6 (17.1) | 18.3 (21.0) | 23.8 (23.2) |
| pi05_robocasa | stac_cumsum_pertaskV | 0.8 (0.8) | 1.1 (1.7) | 3.4 (4.7) | 7.1 (9.6) | 13.7 (14.9) | 15.0 (18.3) | 18.5 (20.6) |
| pi05_robocasa_multistage | timer | 4.1 (5.7) | 4.1 (5.7) | 7.4 (7.1) | 9.0 (10.0) | 16.4 (14.3) | 19.7 (20.0) | 24.6 (25.7) |
| pi05_robocasa_multistage | full_global | 9.0 (7.1) | 9.0 (7.1) | 9.0 (7.1) | 9.0 (7.1) | 14.5 (11.9) | 19.1 (11.9) | 25.4 (26.7) |
| pi05_robocasa_multistage | full_pertask | 9.0 (7.1) | 9.0 (7.1) | 9.0 (7.1) | 9.0 (7.1) | 14.5 (11.9) | 19.1 (11.9) | 25.4 (26.7) |
| pi05_robocasa_multistage | feat_only_global | 5.7 (7.1) | 5.7 (7.1) | 5.7 (7.1) | 5.7 (7.1) | 12.6 (14.3) | 20.8 (14.3) | 27.0 (27.6) |
| pi05_robocasa_multistage | feat_only_pertask | 5.7 (7.1) | 5.7 (7.1) | 5.7 (7.1) | 5.7 (7.1) | 12.6 (14.3) | 20.8 (14.3) | 27.0 (27.6) |
| pi05_robocasa_multistage | stac_cumsum_global | 6.6 (7.1) | 6.6 (7.1) | 6.6 (7.1) | 6.6 (7.1) | 13.9 (12.9) | 23.8 (12.9) | 24.6 (27.1) |
| pi05_robocasa_multistage | stac_cumsum_pertask | 6.6 (7.1) | 6.6 (7.1) | 6.6 (7.1) | 6.6 (7.1) | 13.9 (12.9) | 23.8 (12.9) | 24.6 (27.1) |
| pi05_robocasa_multistage | gate+stac_cumsum_pertask | 36.2 (37.9) | 36.2 (37.9) | 36.2 (37.9) | 36.2 (37.9) | 41.2 (41.6) | 46.9 (41.6) | 47.5 (48.6) |
| pi05_robocasa_multistage | gate+feat_only_pertask | 35.6 (37.3) | 35.6 (37.3) | 35.6 (37.3) | 35.6 (37.3) | 39.1 (40.1) | 44.0 (40.1) | 48.0 (48.0) |
| pi05_robocasa_multistage | full_pertaskV | 9.0 (7.1) | 9.0 (7.1) | 9.0 (7.1) | 9.0 (7.1) | 14.5 (11.9) | 19.1 (11.9) | 25.4 (26.7) |
| pi05_robocasa_multistage | feat_only_pertaskV | 5.7 (7.1) | 5.7 (7.1) | 5.7 (7.1) | 5.7 (7.1) | 12.6 (14.3) | 20.8 (14.3) | 27.0 (27.6) |
| pi05_robocasa_multistage | stac_cumsum_pertaskV | 6.6 (7.1) | 6.6 (7.1) | 6.6 (7.1) | 6.6 (7.1) | 13.9 (12.9) | 23.8 (12.9) | 24.6 (27.1) |

## Realised test loss vs budget at the chosen points

Cases with realised test loss > 1.5 x budget, or no feasible parameter:

- B=5%, pi0_libero: no feasible parameter on val for full_pertask[seed0], full_pertask[seed1], full_pertask[seed2], feat_only_pertask[seed0], gate+feat_only_pertask[seed0], feat_only_pertask OR timer[seed0], feat_only_pertask[seed1], gate+feat_only_pertask[seed1], feat_only_pertask OR timer[seed1], feat_only_pertask[seed2], gate+feat_only_pertask[seed2], feat_only_pertask OR timer[seed2], stac_cumsum_pertask, gate+stac_cumsum_pertask, stac_cumsum_pertask OR timer
- B=5%, openvla_libero: no feasible parameter on val for full_pertask[seed0], full_pertask[seed1], full_pertask[seed2], feat_only_pertask[seed0], gate+feat_only_pertask[seed0], feat_only_pertask OR timer[seed0], feat_only_pertask[seed1], gate+feat_only_pertask[seed1], feat_only_pertask OR timer[seed1], feat_only_pertask[seed2], gate+feat_only_pertask[seed2], feat_only_pertask OR timer[seed2], stac_cumsum_pertask, gate+stac_cumsum_pertask, stac_cumsum_pertask OR timer
- B=5%, groot_robocasa: no feasible parameter on val for full_pertask[seed0], full_pertask[seed1], full_pertask[seed2], feat_only_pertask[seed0], gate+feat_only_pertask[seed0], feat_only_pertask OR timer[seed0], feat_only_pertask[seed1], gate+feat_only_pertask[seed1], feat_only_pertask OR timer[seed1], feat_only_pertask[seed2], gate+feat_only_pertask[seed2], feat_only_pertask OR timer[seed2], stac_cumsum_pertask, gate+stac_cumsum_pertask, stac_cumsum_pertask OR timer
- B=5%, pi05_robocasa: no feasible parameter on val for full_pertask[seed0], full_pertask[seed1], full_pertask[seed2], feat_only_pertask[seed0], gate+feat_only_pertask[seed0], feat_only_pertask OR timer[seed0], feat_only_pertask[seed1], gate+feat_only_pertask[seed1], feat_only_pertask OR timer[seed1], feat_only_pertask[seed2], gate+feat_only_pertask[seed2], feat_only_pertask OR timer[seed2], stac_cumsum_pertask, gate+stac_cumsum_pertask, stac_cumsum_pertask OR timer
- B=5%, pi05_robocasa_multistage: no feasible parameter on val for timer, gate+timer, full_global[seed0], full_pertask[seed0], full_pertaskV[seed0], full_global[seed1], full_pertask[seed1], full_pertaskV[seed1], full_global[seed2], full_pertask[seed2], full_pertaskV[seed2], feat_only_global[seed0], feat_only_pertask[seed0], feat_only_pertaskV[seed0], gate+feat_only_pertask[seed0], feat_only_pertask OR timer[seed0], feat_only_global[seed1], feat_only_pertask[seed1], feat_only_pertaskV[seed1], gate+feat_only_pertask[seed1], feat_only_pertask OR timer[seed1], feat_only_global[seed2], feat_only_pertask[seed2], feat_only_pertaskV[seed2], gate+feat_only_pertask[seed2], feat_only_pertask OR timer[seed2], stac_cumsum_global, stac_cumsum_pertask, stac_cumsum_pertaskV, gate+stac_cumsum_pertask, stac_cumsum_pertask OR timer
- B=10%, pi0_libero: no feasible parameter on val for full_pertask[seed0], full_pertask[seed1], full_pertask[seed2], feat_only_pertask[seed0], gate+feat_only_pertask[seed0], feat_only_pertask OR timer[seed0], feat_only_pertask[seed1], gate+feat_only_pertask[seed1], feat_only_pertask OR timer[seed1], feat_only_pertask[seed2], gate+feat_only_pertask[seed2], feat_only_pertask OR timer[seed2], stac_cumsum_pertask, gate+stac_cumsum_pertask, stac_cumsum_pertask OR timer
- B=10%, openvla_libero: no feasible parameter on val for full_pertask[seed0], full_pertask[seed1], full_pertask[seed2], feat_only_pertask[seed0], gate+feat_only_pertask[seed0], feat_only_pertask OR timer[seed0], feat_only_pertask[seed1], gate+feat_only_pertask[seed1], feat_only_pertask OR timer[seed1], feat_only_pertask[seed2], gate+feat_only_pertask[seed2], feat_only_pertask OR timer[seed2], stac_cumsum_pertask, gate+stac_cumsum_pertask, stac_cumsum_pertask OR timer
- B=10%, pi05_robocasa: no feasible parameter on val for full_pertask[seed0], full_pertask[seed1], full_pertask[seed2], feat_only_pertask[seed0], gate+feat_only_pertask[seed0], feat_only_pertask OR timer[seed0], feat_only_pertask[seed1], gate+feat_only_pertask[seed1], feat_only_pertask OR timer[seed1], feat_only_pertask[seed2], gate+feat_only_pertask[seed2], feat_only_pertask OR timer[seed2], stac_cumsum_pertask, gate+stac_cumsum_pertask, stac_cumsum_pertask OR timer
- pi05_robocasa_multistage / full_global / seed seed2 / B=10%: test lost 20.5 % (val 10.0 %), params a=0.2
- pi05_robocasa_multistage / full_pertask / seed seed2 / B=10%: test lost 20.5 % (val 10.0 %), params a=0.2
- pi05_robocasa_multistage / full_pertaskV / seed seed2 / B=10%: test lost 20.5 % (val 10.0 %), params a=0.2

## Per-task threshold fallback (task has < 5 calibration successes -> global / pooled threshold)

Calibration successes: val successes of the task (detectors) or train+val successes (timer), per fold. Numbers are over the 5 folds (identical for all alphas and seeds).

| setting | rule | tasks x folds | fallback tasks x folds | share of test episodes on fallback | calibration successes per task (min / median / max) |
|---|---|---|---|---|---|
| pi0_libero | timer | 50 | 5 | 10.0 % | 2 / 32 / 40 |
| pi0_libero | detector per-task (all dets, val successes) | 50 | 21 | 42.0 % | 0 / 5 / 6 |
| openvla_libero | timer | 50 | 0 | 0.0 % | 10 / 24 / 32 |
| openvla_libero | detector per-task (all dets, val successes) | 50 | 35 | 70.0 % | 1 / 4 / 5 |
| groot_robocasa | timer | 110 | 0 | 0.0 % | 26 / 99 / 148 |
| groot_robocasa | detector per-task (all dets, val successes) | 110 | 10 | 9.1 % | 4 / 15 / 22 |
| pi05_robocasa | timer | 120 | 0 | 0.0 % | 19 / 34 / 40 |
| pi05_robocasa | detector per-task (all dets, val successes) | 120 | 24 | 20.1 % | 3 / 5 / 6 |
| pi05_robocasa_multistage | timer | 25 | 0 | 0.0 % | 7 / 21 / 29 |
| pi05_robocasa_multistage | detector per-task (all dets, val successes) | 25 | 25 | 100.0 % | 1 / 3 / 4 |

- pi0_libero, val successes per task (tasks in sorted order), per fold: seen_0: 5 6 3 6 4 5 4 6 0 5; seen_1: 5 6 3 6 4 5 4 6 0 5; seen_2: 5 6 3 6 4 5 4 6 0 4; seen_3: 5 6 3 6 4 5 4 6 0 5; seen_4: 5 6 4 6 4 5 4 6 0 5
  - extra `_pertaskV`: share of test episodes on the global threshold: a=0.05: 100.0 %, a=0.1: 100.0 %, a=0.15: 70.0 %, a=0.2: 42.0 %
- openvla_libero, val successes per task (tasks in sorted order), per fold: seen_0: 4 5 5 4 2 5 3 4 1 3; seen_1: 3 5 5 4 3 5 3 4 1 3; seen_2: 3 5 5 4 3 5 3 4 1 3; seen_3: 3 5 5 4 3 5 3 4 2 3; seen_4: 3 5 5 4 3 5 2 4 2 3
  - extra `_pertaskV`: share of test episodes on the global threshold: a=0.05: 100.0 %, a=0.1: 100.0 %, a=0.15: 100.0 %, a=0.2: 70.0 %
- groot_robocasa, val successes per task (tasks in sorted order), per fold: seen_0: 20 22 15 8 11 21 21 12 12 4 11 15 4 14 12 22 22 8 22 21 19 21; seen_1: 21 22 15 8 11 21 21 12 12 4 11 15 4 14 12 22 22 8 22 21 19 21; seen_2: 21 22 15 7 11 20 20 12 12 4 11 15 4 14 12 22 22 8 22 21 20 21; seen_3: 21 22 15 7 11 21 21 12 12 4 11 15 4 14 12 22 22 8 22 21 20 21; seen_4: 21 22 15 7 11 21 21 12 12 4 11 15 4 14 12 22 22 8 22 20 20 21
  - extra `_pertaskV`: share of test episodes on the global threshold: a=0.05: 54.6 %, a=0.1: 18.2 %, a=0.15: 9.1 %, a=0.2: 9.1 %
- pi05_robocasa, val successes per task (tasks in sorted order), per fold: seen_0: 5 6 5 6 5 3 6 6 6 5 5 5 6 5 3 5 5 4 5 3 5 5 5 6; seen_1: 5 6 5 6 5 3 6 6 6 5 5 5 6 5 3 5 5 4 5 3 5 5 5 6; seen_2: 5 6 5 6 5 3 6 6 6 5 5 5 6 5 3 5 5 4 5 3 5 5 5 6; seen_3: 5 6 5 6 5 3 6 5 6 5 5 5 6 5 3 4 5 4 5 4 5 5 4 6; seen_4: 5 6 5 6 5 3 6 6 6 5 5 5 6 5 3 4 5 4 5 3 5 5 4 6
  - extra `_pertaskV`: share of test episodes on the global threshold: a=0.05: 100.0 %, a=0.1: 100.0 %, a=0.15: 71.8 %, a=0.2: 20.1 %
- pi05_robocasa_multistage, val successes per task (tasks in sorted order), per fold: seen_0: 4 1 3 2 4; seen_1: 4 1 3 2 4; seen_2: 4 1 3 2 4; seen_3: 4 1 3 2 4; seen_4: 4 1 3 2 4
  - extra `_pertaskV`: share of test episodes on the global threshold: a=0.05: 100.0 %, a=0.1: 100.0 %, a=0.15: 100.0 %, a=0.2: 100.0 %

## Sanity checks

- pi0_libero: (i) never 0.0 / 0.0; oracle_start 0.0 / 100.0. (ii) task_gate at c = 0.0 (k = 10.0 of all tasks): 100.0 / 100.0. (iv) timer aborts at or before the shortest train+val success of the task: 250 of 1060 timer aborts (all alphas, folds; 0 on tasks with their own threshold).
- openvla_libero: (i) never 0.0 / 0.0; oracle_start 0.0 / 100.0. (ii) task_gate at c = 0.205882 (k = 10.0 of all tasks): 100.0 / 100.0. (iv) timer aborts at or before the shortest train+val success of the task: 0 of 1738 timer aborts (all alphas, folds; 0 on tasks with their own threshold).
- groot_robocasa: (i) never 0.0 / 0.0; oracle_start 0.0 / 100.0. (ii) task_gate at c = 0.045455 (k = 22.0 of all tasks): 100.0 / 100.0. (iv) timer aborts at or before the shortest train+val success of the task: 0 of 12845 timer aborts (all alphas, folds; 0 on tasks with their own threshold).
- pi05_robocasa: (i) never 0.0 / 0.0; oracle_start 0.0 / 100.0. (ii) task_gate at c = 0.0 (k = 24.0 of all tasks): 100.0 / 100.0. (iv) timer aborts at or before the shortest train+val success of the task: 0 of 1972 timer aborts (all alphas, folds; 0 on tasks with their own threshold).
- pi05_robocasa_multistage: (i) never 0.0 / 0.0; oracle_start 0.0 / 100.0. (ii) task_gate at c = 0.264706 (k = 5.0 of all tasks): 100.0 / 100.0. (iv) timer aborts at or before the shortest train+val success of the task: 0 of 929 timer aborts (all alphas, folds; 0 on tasks with their own threshold).
- (iii) independent recomputation of `pi0_libero:stac_cumsum:0.15` (scripts/opv_check.py): independent 14.48 / 38.75 (53 successes lost, 4768 failure calls saved); analysis 14.48 / 38.75 (53, 4768); match = True.

## Files

- `frontier.csv`: every operating point (rule, seed, alpha, c, mean number of gated tasks k_mean) with test / val_loo / val_in counts and ratios.
- `selected.csv`: chosen point per (setting, rule, seed, budget, val selection mode).
- `fallback.csv`: per-fold fallback counts and calibration successes per task.
- `sanity.json`; figures in `fig/` (scripts/opv_plot.py).

