# Stage S-A part 1: headline numbers of the released-data audit (evidence models E / J6 not yet rebuilt)

before = `<AUDIT_ROOT>/results_before_gpu0_rerun`, after = `<AUDIT_ROOT>/results` (assembled released-data trees `results/gpu0_rerun/g0b_assembled/` where the installed copy is absent) (2026-11-20 22:57, `scripts/g0c_headline_SA1.py`). Steps run: A01-A06, A08, A09 (`bash scripts/g0b_rebuild.sh S-A --only A01,A02,A03,A04,A05,A06,A08,A09`); A07 (run-level evidence models) waits for J6. AUROC and differences in points (x100). [episode] = bootstrap over episodes within task, [task] = over tasks; 2,000 draws as in the original. 'changed (DR1)': differs at the draft's printed precision; for differences also an interval moving across zero or a sign (= detector order) reversal.

**DR1 flags: 0.**

## 1. The headline components (locators of `scripts/g0b_headline_spec.json`)

| id | component | draft | before | after | changed (DR1) | file |
|---|---|---|---|---|---|---|
| A2 | lookup table within ... points of ActProbe (max over the 4 non-OpenVLA seen settings of seed-me | 3.6 | 3.6 | 3.6 | no | `audit_CV/metrics_summary.csv` |
| A2 | 'in four of five settings' (count of seen settings with full - task_prior <= 3.6) | four of five | 4 | 4 | no | `audit_CV/metrics_summary.csv` |
| A2 | probe established above lookup table: GR00T | +3 | 3 | 3 | no | `audit_CV/bootstrap.csv` |
| A2 | probe established above lookup table: OpenVLA | +7 | 7 | 7 | no | `audit_CV/bootstrap.csv` |
| A2 | 'in two' settings established (ep_lo > 0 and task_lo > 0) | two | 2 | 2 | no | `audit_CV/bootstrap.csv` |
| A3 | ActProbe same-task still-running AUROC: min over the 10 cells of Table B (seed mean) | 58 (of 58–70) | 58 | 58 | no | `audit_CV/metrics_summary.csv` |
| A3 | same: max over the 10 cells | 70 (of 58–70) | 70 | 70 | no | `audit_CV/metrics_summary.csv` |
| A4 | cells where ActProbe ahead of STAC-Single, same-task, nine cells | 3 | 3 | 3 | no | `review_tables/T1_means.csv` |
| A4 | cells where ActProbe behind | 6 | 6 | 6 | no | `review_tables/T1_means.csv` |
| A4 | mean of ActProbe - STAC-Single, same-task, nine cells | -0.0 | -0.0 | -0.0 | no | `review_tables/T1_means.csv` |
| A4 | same, without the two OpenVLA cells | -3.6 | -3.6 | -3.6 | no | `review_tables/T1_means.csv` |
| A4 | pooled lead (paper metric), nine-cell mean | +9.2 | 9.2 | 9.2 | no | `review_tables/T1_means.csv` |
| A5 | SAFE-MLP - STAC-Single, pi0.5 single-stage seen, pooled | +13.1 | 13.1 | 13.1 | no | `audit_HS/bootstrap.csv` |
| A5 | same, same-task | -0.1 | -0.1 | -0.1 | no | `audit_HS/bootstrap.csv` |
| A5 | same, multi-stage seen, pooled | -1.2 | -1.2 | -1.2 | no | `audit_HS/bootstrap.csv` |
| A5 | same, multi-stage seen, same-task | -6.5 | -6.5 | -6.5 | no | `audit_HS/bootstrap.csv` |
| A8 | successes of the hardest third stopped, min over 4 settings (multi-stage excluded) | 40 (of 40–61 %) | 40 | 40 | no | `review_tables/T8_hard_third.csv` |
| A8 | same, max | 61 (of 40–61 %) | 61 | 61 | no | `review_tables/T8_hard_third.csv` |
| A8 | single hardest task (max fail_rate per setting): share of its successes stopped, min over 5 set | 92 (of 92–100 %) | 92 | 92 | no | `review_tables/T8_hard_tasks.csv` |
| A8 | single hardest task (max fail_rate per setting): share of its successes stopped, max over 5 set | 100 (of 92–100 %) | 100 | 100 | no | `review_tables/T8_hard_tasks.csv` |
| A8 | unseen false alarms up to x nominal (max over unseen settings of fpr015_mean / 15) | up to 2x nominal | 2 | 2 | no | `audit_CV/alarms_agg.csv` |
| A9 | gate + timer: failing-attempt time saved, min over 5 seen settings (10 % budget) | 26 (of 26–61 %) | 26 | 26 | no | `opvalue/decomposition.csv` |
| A9 | same, max | 61 (of 26–61 %) | 61 | 61 | no | `opvalue/decomposition.csv` |
| A9 | gate + timer: realised lost successes, min | 7 (of 7–11 %) | 7 | 7 | no | `opvalue/decomposition.csv` |
| A9 | same, max | 11 (of 7–11 %) | 11 | 11 | no | `opvalue/decomposition.csv` |
| A9 | detector's increment over gate+timer at equal realised loss, min (both probes, x = 5 % and 10 % | 0 (of 0–10 points) | 0 | 0 | no | `review_tables/T3_matched_diffs.csv` |
| A9 | same, max | 10 (of 0–10 points) | 10 | 10 | no | `review_tables/T3_matched_diffs.csv` |
| A12 | Section 4 table, pi0 seen: published | 80.1 | 80.1 | 80.1 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0 seen: released checkpoints (mean of 3 partitions) | 79.2 | 79.2 | 79.2 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0 seen: retrained mean (all CPU+GPU seed x partition AUCs) | 79.1 | 79.1 | 79.1 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0 seen: retrained sd (ddof=0 over the same values) | 1.4 | 1.4 | 1.4 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0 unseen: published | 71.4 | 71.4 | 71.4 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0 unseen: released checkpoints (mean of 3 partitions) | 71.4 | 71.4 | 71.4 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0 unseen: retrained mean (all CPU+GPU seed x partition AUCs) | 71.4 | 71.4 | 71.4 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0 unseen: retrained sd (ddof=0 over the same values) | 10.0 | 10.0 | 10.0 | no | `table1_repro.json` |
| A12 | Section 4 table, OpenVLA seen: published | 76.3 | 76.3 | 76.3 | no | `table1_repro.json` |
| A12 | Section 4 table, OpenVLA seen: released checkpoints (mean of 3 partitions) | 76.3 | 76.3 | 76.3 | no | `table1_repro.json` |
| A12 | Section 4 table, OpenVLA seen: retrained mean (all CPU+GPU seed x partition AUCs) | 74.8 | 74.8 | 74.8 | no | `table1_repro.json` |
| A12 | Section 4 table, OpenVLA seen: retrained sd (ddof=0 over the same values) | 1.4 | 1.4 | 1.4 | no | `table1_repro.json` |
| A12 | Section 4 table, OpenVLA unseen: published | 73.8 | 73.8 | 73.8 | no | `table1_repro.json` |
| A12 | Section 4 table, OpenVLA unseen: released checkpoints (mean of 3 partitions) | 73.8 | 73.8 | 73.8 | no | `table1_repro.json` |
| A12 | Section 4 table, OpenVLA unseen: retrained mean (all CPU+GPU seed x partition AUCs) | 74.2 | 74.2 | 74.2 | no | `table1_repro.json` |
| A12 | Section 4 table, OpenVLA unseen: retrained sd (ddof=0 over the same values) | 2.2 | 2.2 | 2.2 | no | `table1_repro.json` |
| A12 | Section 4 table, GR00T seen: published | 77.4 | 77.4 | 77.4 | no | `table1_repro.json` |
| A12 | Section 4 table, GR00T seen: released checkpoints (mean of 3 partitions) | 77.3 | 77.3 | 77.3 | no | `table1_repro.json` |
| A12 | Section 4 table, GR00T seen: retrained mean (all CPU+GPU seed x partition AUCs) | 82.0 | 82.0 | 82.0 | no | `table1_repro.json` |
| A12 | Section 4 table, GR00T seen: retrained sd (ddof=0 over the same values) | 0.5 | 0.5 | 0.5 | no | `table1_repro.json` |
| A12 | Section 4 table, GR00T unseen: published | 76.3 | 76.3 | 76.3 | no | `table1_repro.json` |
| A12 | Section 4 table, GR00T unseen: released checkpoints (mean of 3 partitions) | 76.3 | 76.3 | 76.3 | no | `table1_repro.json` |
| A12 | Section 4 table, GR00T unseen: retrained mean (all CPU+GPU seed x partition AUCs) | 63.7 | 63.7 | 63.7 | no | `table1_repro.json` |
| A12 | Section 4 table, GR00T unseen: retrained sd (ddof=0 over the same values) | 5.9 | 5.9 | 5.9 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0.5-S seen: published | 70.0 | 70.0 | 70.0 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0.5-S seen: released checkpoints (mean of 3 partitions) | 70.0 | 70.0 | 70.0 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0.5-S seen: retrained mean (all CPU+GPU seed x partition AUCs) | 69.5 | 69.5 | 69.5 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0.5-S seen: retrained sd (ddof=0 over the same values) | 1.6 | 1.6 | 1.6 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0.5-S unseen: published | 73.8 | 73.8 | 73.8 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0.5-S unseen: released checkpoints (mean of 3 partitions) | 73.8 | 73.8 | 73.8 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0.5-S unseen: retrained mean (all CPU+GPU seed x partition AUCs) | 75.4 | 75.4 | 75.4 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0.5-S unseen: retrained sd (ddof=0 over the same values) | 2.6 | 2.6 | 2.6 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0.5-L seen: published | 82.7 | 82.7 | 82.7 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0.5-L seen: released checkpoints (mean of 3 partitions) | 83.0 | 83.0 | 83.0 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0.5-L seen: retrained mean (all CPU+GPU seed x partition AUCs) | 80.9 | 80.9 | 80.9 | no | `table1_repro.json` |
| A12 | Section 4 table, pi0.5-L seen: retrained sd (ddof=0 over the same values) | 2.2 | 2.2 | 2.2 | no | `table1_repro.json` |
| A12 | retraining reproduces 7 of 9 cells (|retrained mean - published| <= 2) | 7 of 9 | 7 | 7 | no | `table1_repro.json` |
| A12 | released checkpoints within ... points of published (max |bundled mean - published|) | 0.9 | 0.9 | 0.9 | no | `table1_repro.json` |

## 2. Intervals and per-cell values behind them

| quantity | before | after | changed (DR1) |
|---|---|---|---|
| A2 full − lookup table, seen, paper metric (ens), [episode] [task]: GR00T | +3.4 [+2.6, +4.2] [task +2.3, +6.0] | +3.4 [+2.6, +4.2] [task +2.3, +6.0] | no |
| A2 full − lookup table, seen, paper metric (ens), [episode] [task]: OpenVLA | +7.2 [+3.6, +10.7] [task +3.0, +16.5] | +7.2 [+3.6, +10.7] [task +3.0, +16.5] | no |
| A2 full − lookup table, seen, paper metric (ens), [episode] [task]: π0.5-S | +2.5 [-0.3, +5.3] [task -0.6, +6.6] | +2.5 [-0.3, +5.3] [task -0.6, +6.6] | no |
| A2 full − lookup table, seen, paper metric (ens), [episode] [task]: π0.5-L | +4.5 [-0.1, +9.3] [task +2.8, +16.8] | +4.5 [-0.1, +9.3] [task +2.8, +16.8] | no |
| A2 full − lookup table, seen, paper metric (ens), [episode] [task]: π0 | +0.3 [-1.9, +2.5] [task -2.3, +4.2] | +0.3 [-1.9, +2.5] [task -2.3, +4.2] | no |
| A3 ActProbe same-task (RUN, ens): GR00T seen | 65.3 [63.0, 67.5] [task 61.7, 69.0] | 65.3 [63.0, 67.5] [task 61.7, 69.0] | no |
| A3 ActProbe same-task (RUN, ens): GR00T unseen | 64.1 [62.1, 66.1] [task 60.7, 67.3] | 64.1 [62.1, 66.1] [task 60.7, 67.3] | no |
| A3 ActProbe same-task (RUN, ens): OpenVLA seen | 68.6 [61.9, 74.8] [task 61.1, 76.9] | 68.6 [61.9, 74.8] [task 61.1, 76.9] | no |
| A3 ActProbe same-task (RUN, ens): OpenVLA unseen | 64.6 [58.8, 70.0] [task 53.7, 75.0] | 64.6 [58.8, 70.0] [task 53.7, 75.0] | no |
| A3 ActProbe same-task (RUN, ens): π0.5-S seen | 66.6 [60.5, 72.8] [task 60.8, 71.5] | 66.6 [60.5, 72.8] [task 60.8, 71.5] | no |
| A3 ActProbe same-task (RUN, ens): π0.5-S unseen | 65.0 [60.2, 70.2] [task 57.7, 72.4] | 65.0 [60.2, 70.2] [task 57.7, 72.4] | no |
| A3 ActProbe same-task (RUN, ens): π0.5-L seen | 69.3 [59.8, 78.2] [task 60.9, 78.7] | 69.3 [59.8, 78.2] [task 60.9, 78.7] | no |
| A3 ActProbe same-task (RUN, ens): π0.5-L unseen | 69.6 [62.1, 76.8] [task 61.7, 79.6] | 69.6 [62.1, 76.8] [task 61.7, 79.6] | no |
| A3 ActProbe same-task (RUN, ens): π0 seen | 56.9 [47.4, 66.4] [task 47.3, 65.7] | 56.9 [47.4, 66.4] [task 47.3, 65.7] | no |
| A3 ActProbe same-task (RUN, ens): π0 unseen | 59.0 [51.5, 66.5] [task 52.7, 65.7] | 59.0 [51.5, 66.5] [task 52.7, 65.7] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): GR00T seen PAPER | +10.6 [+9.1, +12.0] [task +5.3, +15.4] | +10.6 [+9.1, +12.0] [task +5.3, +15.4] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): GR00T seen RUN | +0.9 [-1.2, +3.0] [task -1.5, +3.3] | +0.9 [-1.2, +3.0] [task -1.5, +3.3] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): GR00T unseen PAPER | -4.8 [-6.5, -2.8] [task -15.5, +5.3] | -4.8 [-6.5, -2.8] [task -15.5, +5.3] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): GR00T unseen RUN | -0.1 [-2.1, +1.9] [task -3.7, +2.8] | -0.1 [-2.1, +1.9] [task -3.7, +2.8] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): OpenVLA seen PAPER | +26.4 [+19.1, +33.3] [task +14.5, +35.8] | +26.4 [+19.1, +33.3] [task +14.5, +35.8] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): OpenVLA seen RUN | +14.6 [+4.3, +24.2] [task +1.7, +27.7] | +14.6 [+4.3, +24.2] [task +1.7, +27.7] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): OpenVLA unseen PAPER | +14.6 [+6.6, +22.0] [task -8.5, +29.3] | +14.6 [+6.6, +22.0] [task -8.5, +29.3] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): OpenVLA unseen RUN | +10.6 [+1.8, +19.3] [task -7.1, +27.2] | +10.6 [+1.8, +19.3] [task -7.1, +27.2] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): π0.5-S seen PAPER | +8.9 [+5.0, +12.8] [task +1.9, +16.0] | +8.9 [+5.0, +12.8] [task +1.9, +16.0] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): π0.5-S seen RUN | -4.9 [-9.8, +0.1] [task -9.7, -0.9] | -4.9 [-9.8, +0.1] [task -9.7, -0.9] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): π0.5-S unseen PAPER | -4.9 [-9.4, -0.2] [task -18.2, +8.1] | -4.9 [-9.4, -0.2] [task -18.2, +8.1] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): π0.5-S unseen RUN | -5.8 [-10.3, -1.5] [task -11.2, -0.8] | -5.8 [-10.3, -1.5] [task -11.2, -0.8] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): π0.5-L seen PAPER | +0.5 [-4.1, +5.5] [task -7.2, +5.8] | +0.5 [-4.1, +5.5] [task -7.2, +5.8] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): π0.5-L seen RUN | -0.8 [-7.5, +6.0] [task -10.7, +5.0] | -0.8 [-7.5, +6.0] [task -10.7, +5.0] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): π0.5-L unseen PAPER | -2.1 [-6.0, +1.5] [task -4.9, +0.2] | -2.1 [-6.0, +1.5] [task -4.9, +0.2] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): π0.5-L unseen RUN | -2.1 [-5.9, +1.4] [task -4.3, -0.3] | -2.1 [-5.9, +1.4] [task -4.3, -0.3] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): π0 seen PAPER | +17.8 [+12.0, +23.5] [task -2.5, +35.2] | +17.8 [+12.0, +23.5] [task -2.5, +35.2] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): π0 seen RUN | -8.7 [-19.0, +1.4] [task -15.9, -1.9] | -8.7 [-19.0, +1.4] [task -15.9, -1.9] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): π0 unseen PAPER | +14.0 [+7.4, +20.1] [task -17.2, +46.7] | +14.0 [+7.4, +20.1] [task -17.2, +46.7] | no |
| A4 ActProbe − STAC-Single (ens, cohort window): π0 unseen RUN | -6.1 [-15.5, +3.2] [task -19.3, +4.4] | -6.1 [-15.5, +3.2] [task -19.3, +4.4] | no |
| A5 SAFE-MLP − STAC-Single, seen: π0.5-S FC_pooled | +23.3 [+19.6, +26.7] [task +15.6, +29.3] | +23.3 [+19.6, +26.7] [task +15.6, +29.3] | no |
| A5 SAFE-MLP − STAC-Single, seen: π0.5-S FC_within | +10.9 [+5.3, +16.3] [task +5.3, +16.3] | +10.9 [+5.3, +16.3] [task +5.3, +16.3] | no |
| A5 SAFE-MLP − STAC-Single, seen: π0.5-S PAPER | +13.1 [+8.9, +17.1] [task +5.0, +21.3] | +13.1 [+8.9, +17.1] [task +5.0, +21.3] | no |
| A5 SAFE-MLP − STAC-Single, seen: π0.5-S RUN | -0.1 [-6.6, +6.8] [task -6.6, +5.9] | -0.1 [-6.6, +6.8] [task -6.6, +5.9] | no |
| A5 SAFE-MLP − STAC-Single, seen: π0.5-L FC_pooled | +20.1 [+13.8, +26.2] [task +1.4, +29.4] | +20.1 [+13.8, +26.2] [task +1.4, +29.4] | no |
| A5 SAFE-MLP − STAC-Single, seen: π0.5-L FC_within | +4.4 [-5.1, +13.4] [task -1.0, +10.5] | +4.4 [-5.1, +13.4] [task -1.0, +10.5] | no |
| A5 SAFE-MLP − STAC-Single, seen: π0.5-L PAPER | -1.2 [-6.9, +4.5] [task -7.5, +1.7] | -1.2 [-6.9, +4.5] [task -7.5, +1.7] | no |
| A5 SAFE-MLP − STAC-Single, seen: π0.5-L RUN | -6.5 [-15.9, +3.6] [task -8.9, -4.7] | -6.5 [-15.9, +3.6] [task -8.9, -4.7] | no |
| A8 ActProbe: successes of the hardest third stopped, π0 | 48.4 % (seeds 43.8–56.2) | 48.4 % (seeds 43.8–56.2) | no |
| A8 ActProbe: successes of the hardest third stopped, OpenVLA | 45.5 % (seeds 38.2–54.5) | 45.5 % (seeds 38.2–54.5) | no |
| A8 ActProbe: successes of the hardest third stopped, GR00T | 61.2 % (seeds 59.9–62.0) | 61.2 % (seeds 59.9–62.0) | no |
| A8 ActProbe: successes of the hardest third stopped, π0.5-S | 39.7 % (seeds 39.0–40.1) | 39.7 % (seeds 39.0–40.1) | no |
| A8 ActProbe: successes of the hardest third stopped, π0.5-L | 100.0 % (seeds 100.0–100.0) | 100.0 % (seeds 100.0–100.0) | no |
| A8 unseen false alarms at α = .15, ActProbe, π0 | 25.3 ± 3.9 % (= 1.69× nominal) | 25.3 ± 3.9 % (= 1.69× nominal) | no |
| A8 unseen false alarms at α = .15, ActProbe, OpenVLA | 15.4 ± 8.3 % (= 1.03× nominal) | 15.4 ± 8.3 % (= 1.03× nominal) | no |
| A8 unseen false alarms at α = .15, ActProbe, GR00T | 31.9 ± 9.1 % (= 2.12× nominal) | 31.9 ± 9.1 % (= 2.12× nominal) | no |
| A8 unseen false alarms at α = .15, ActProbe, π0.5-S | 19.1 ± 2.1 % (= 1.28× nominal) | 19.1 ± 2.1 % (= 1.28× nominal) | no |
| A8 unseen false alarms at α = .15, ActProbe, π0.5-L | 5.8 ± 5.7 % (= 0.39× nominal) | 5.8 ± 5.7 % (= 0.39× nominal) | no |
| A9 gate + timer, π0 (10 % budget) | saved 61.2 ± 0.0 %, lost 10.7 ± 0.0 % | saved 61.2 ± 0.0 %, lost 10.7 ± 0.0 % | no |
| A9 gate + timer, OpenVLA (10 % budget) | saved 26.2 ± 0.0 %, lost 6.9 ± 0.0 % | saved 26.2 ± 0.0 %, lost 6.9 ± 0.0 % | no |
| A9 gate + timer, GR00T (10 % budget) | saved 49.6 ± 0.0 %, lost 10.3 ± 0.0 % | saved 49.6 ± 0.0 %, lost 10.3 ± 0.0 % | no |
| A9 gate + timer, π0.5-S (10 % budget) | saved 44.9 ± 0.0 %, lost 10.4 ± 0.0 % | saved 44.9 ± 0.0 %, lost 10.4 ± 0.0 % | no |
| A9 gate + timer, π0.5-L (10 % budget) | saved 38.9 ± 0.0 %, lost 10.7 ± 0.0 % | saved 38.9 ± 0.0 %, lost 10.7 ± 0.0 % | no |
| A9 increment (5) − (3) gate+feat_only_global OR timer vs gate+timer, π0, loss 0.05 | +4.4 (seeds +3.3/+4.8/+5.1); interval not available | +4.4 (seeds +3.3/+4.8/+5.1); interval not available | no |
| A9 increment (5) − (3) gate+feat_only_global OR timer vs gate+timer, π0, loss 0.1 | +1.4 (seeds +0.9/+1.2/+2.2); interval not available | +1.4 (seeds +0.9/+1.2/+2.2); interval not available | no |
| A9 increment (5) − (3) gate+feat_only_global OR timer vs gate+timer, OpenVLA, loss 0.05 | +2.4 (seeds -0.4/+5.7/+1.8); interval not available | +2.4 (seeds -0.4/+5.7/+1.8); interval not available | no |
| A9 increment (5) − (3) gate+feat_only_global OR timer vs gate+timer, OpenVLA, loss 0.1 | +9.9 (seeds +10.5/+12.4/+6.8); interval not available | +9.9 (seeds +10.5/+12.4/+6.8); interval not available | no |
| A9 increment (5) − (3) gate+feat_only_global OR timer vs gate+timer, GR00T, loss 0.05 | +5.9 (seeds +6.6/+4.8/+6.1); interval not available | +5.9 (seeds +6.6/+4.8/+6.1); interval not available | no |
| A9 increment (5) − (3) gate+feat_only_global OR timer vs gate+timer, GR00T, loss 0.1 | +6.4 (seeds +5.6/+6.5/+7.2); interval not available | +6.4 (seeds +5.6/+6.5/+7.2); interval not available | no |
| A9 increment (5) − (3) gate+feat_only_global OR timer vs gate+timer, π0.5-S, loss 0.05 | +3.9 (seeds +3.1/+3.2/+5.2); interval not available | +3.9 (seeds +3.1/+3.2/+5.2); interval not available | no |
| A9 increment (5) − (3) gate+feat_only_global OR timer vs gate+timer, π0.5-S, loss 0.1 | +3.7 (seeds +1.1/+5.0/+5.0); interval not available | +3.7 (seeds +1.1/+5.0/+5.0); interval not available | no |
| A9 increment (5) − (3) gate+feat_only_global OR timer vs gate+timer, π0.5-L, loss 0.05 | +0.0 (seeds +0.0/+0.0/+0.0); interval not available | +0.0 (seeds +0.0/+0.0/+0.0); interval not available | no |
| A9 increment (5) − (3) gate+feat_only_global OR timer vs gate+timer, π0.5-L, loss 0.1 | +0.9 (seeds +1.1/+1.5/+0.0); interval not available | +0.9 (seeds +1.1/+1.5/+0.0); interval not available | no |
| A9 increment (7) − (3) gate+full_global OR timer vs gate+timer, π0, loss 0.05 | +0.7 (seeds +1.4/+1.0/-0.4); interval not available | +0.7 (seeds +1.4/+1.0/-0.4); interval not available | no |
| A9 increment (7) − (3) gate+full_global OR timer vs gate+timer, π0, loss 0.1 | +0.5 (seeds +0.0/+1.0/+0.6); interval not available | +0.5 (seeds +0.0/+1.0/+0.6); interval not available | no |
| A9 increment (7) − (3) gate+full_global OR timer vs gate+timer, OpenVLA, loss 0.05 | +2.6 (seeds +1.3/+3.8/+2.8); interval not available | +2.6 (seeds +1.3/+3.8/+2.8); interval not available | no |
| A9 increment (7) − (3) gate+full_global OR timer vs gate+timer, OpenVLA, loss 0.1 | +8.7 (seeds +8.5/+8.2/+9.3); interval not available | +8.7 (seeds +8.5/+8.2/+9.3); interval not available | no |
| A9 increment (7) − (3) gate+full_global OR timer vs gate+timer, GR00T, loss 0.05 | +7.7 (seeds +7.5/+7.8/+7.7); interval not available | +7.7 (seeds +7.5/+7.8/+7.7); interval not available | no |
| A9 increment (7) − (3) gate+full_global OR timer vs gate+timer, GR00T, loss 0.1 | +7.8 (seeds +7.2/+8.6/+7.4); interval not available | +7.8 (seeds +7.2/+8.6/+7.4); interval not available | no |
| A9 increment (7) − (3) gate+full_global OR timer vs gate+timer, π0.5-S, loss 0.05 | +3.9 (seeds +3.6/+3.7/+4.3); interval not available | +3.9 (seeds +3.6/+3.7/+4.3); interval not available | no |
| A9 increment (7) − (3) gate+full_global OR timer vs gate+timer, π0.5-S, loss 0.1 | +1.7 (seeds +1.0/+3.2/+0.9); interval not available | +1.7 (seeds +1.0/+3.2/+0.9); interval not available | no |
| A9 increment (7) − (3) gate+full_global OR timer vs gate+timer, π0.5-L, loss 0.05 | +0.0 (seeds +0.0/+0.0/+0.0); interval not available | +0.0 (seeds +0.0/+0.0/+0.0); interval not available | no |
| A9 increment (7) − (3) gate+full_global OR timer vs gate+timer, π0.5-L, loss 0.1 | +1.0 (seeds +1.4/+3.5/-1.9); interval not available | +1.0 (seeds +1.4/+3.5/-1.9); interval not available | no |
| A12 π0 allseen | published 80.1; bundled 79.2; retrained 79.1 ± 1.4 (n 18) | published 80.1; bundled 79.2; retrained 79.1 ± 1.4 (n 18) | no |
| A12 π0 unseen | published 71.4; bundled 71.4; retrained 71.4 ± 10.0 (n 18) | published 71.4; bundled 71.4; retrained 71.4 ± 10.0 (n 18) | no |
| A12 OpenVLA allseen | published 76.3; bundled 76.3; retrained 74.8 ± 1.4 (n 9) | published 76.3; bundled 76.3; retrained 74.8 ± 1.4 (n 9) | no |
| A12 OpenVLA unseen | published 73.8; bundled 73.8; retrained 74.2 ± 2.2 (n 9) | published 73.8; bundled 73.8; retrained 74.2 ± 2.2 (n 9) | no |
| A12 GR00T allseen | published 77.4; bundled 77.3; retrained 82.0 ± 0.5 (n 12) | published 77.4; bundled 77.3; retrained 82.0 ± 0.5 (n 12) | no |
| A12 GR00T unseen | published 76.3; bundled 76.3; retrained 63.7 ± 5.9 (n 12) | published 76.3; bundled 76.3; retrained 63.7 ± 5.9 (n 12) | no |
| A12 π0.5-S allseen | published 70.0; bundled 70.0; retrained 69.5 ± 1.6 (n 18) | published 70.0; bundled 70.0; retrained 69.5 ± 1.6 (n 18) | no |
| A12 π0.5-S unseen | published 73.8; bundled 73.8; retrained 75.4 ± 2.6 (n 18) | published 73.8; bundled 73.8; retrained 75.4 ± 2.6 (n 18) | no |
| A12 π0.5-L allseen | published 82.7; bundled 83.0; retrained 80.9 ± 2.2 (n 18) | published 82.7; bundled 83.0; retrained 80.9 ± 2.2 (n 18) | no |
