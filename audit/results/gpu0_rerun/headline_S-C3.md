# Stage S-C3: SAFE-MLP sweep on own hidden states — headline numbers before → after

[exp-PB] 2026-11-21 07:18, `scripts/pb_headline_SC3.py`. before = `results_before_gpu0_rerun/rep_probes_sweep/`, after = `results/rep_probes_sweep/` (rebuilt from valid data, `REBUILT_FROM_VALID.txt`). Values read from `test_results.csv` (share, stac, diff, diff_init_lo/hi, diff_task_lo/hi, sd_seeds, auc, auc_stac, auc_diff …), `selection.csv`, `transparency_test_all_configs.csv`; points = × 100; differences are the file's per-pair differences (exact), not differences of rounded shares. DR1 (`predictions.tsv` row DR1): a number is changed if it differs at the printed precision (one decimal); a claim changes if a registered verdict flips, an interval moves across zero or a named order reverses. Rules: S1 = validation same-task AUROC (q = .25), S2 = validation matched-pair share, S3 = SAFE's pooled falert_early_roc_auc. Paper B calls S1 'selected on validation scenes by same-task AUROC' and S3 'SAFE's pooled rule'.

## 1. Selected configurations (selection.csv)

| rule | level | before | after | changed |
|---|---|---|---|---|
| S1 | global all | lr1e-5_reg1e-1 | lr1e-5_reg1e-1 | no |
| S1 | per_fold seen_0 | lr1e-5_reg1e-1 | lr3e-4_reg1e-1 | **yes** |
| S1 | per_fold seen_1 | lr1e-5_reg1e-1 | lr1e-5_reg1e-1 | no |
| S1 | per_fold seen_2 | lr3e-4_reg1e-2 | lr1e-3_reg1e-1 | **yes** |
| S1 | per_fold seen_3 | lr1e-4_reg1e-3 | lr1e-3_reg1e-3 | **yes** |
| S1 | per_fold seen_4 | lr1e-3_reg1e-2 | lr1e-4_reg1e-3 | **yes** |
| S2 | global all | lr1e-5_reg1e-3 | lr1e-5_reg1e-1 | **yes** |
| S2 | per_fold seen_0 | lr1e-4_reg1e-1 | lr1e-3_reg1e-1 | **yes** |
| S2 | per_fold seen_1 | lr1e-3_reg1e-2 | lr1e-3_reg1e-2 | no |
| S2 | per_fold seen_2 | lr1e-5_reg1e-1 | lr1e-5_reg1e-2 | **yes** |
| S2 | per_fold seen_3 | lr1e-5_reg1e-2 | lr1e-4_reg1e-3 | **yes** |
| S2 | per_fold seen_4 | lr3e-4_reg1e-2 | lr1e-5_reg1e-1 | **yes** |
| S3 | global all | lr1e-5_reg1e-3 | lr1e-5_reg1e-3 | no |
| S3 | per_fold seen_0 | lr1e-5_reg1e-3 | lr1e-5_reg1e-3 | no |
| S3 | per_fold seen_1 | lr1e-5_reg1e-3 | lr1e-5_reg1e-3 | no |
| S3 | per_fold seen_2 | lr3e-4_reg1e-2 | lr1e-5_reg1e-3 | **yes** |
| S3 | per_fold seen_3 | lr1e-4_reg1e-3 | lr1e-4_reg1e-3 | no |
| S3 | per_fold seen_4 | lr1e-5_reg1e-3 | lr1e-4_reg1e-3 | **yes** |

## 2. Test matched pairs and same-task AUROC (test_results.csv), selected configurations and the released reference

| rule | level | cutoff | share (± sd seeds) before → after | STAC-Single | minus STAC [scene] [task] before → after | same-task AUROC minus STAC [scene] [task] before → after | changed (DR1) | claim-level |
|---|---|---|---|---|---|---|---|---|
| S1 | global | q=0.25 | 59.5 ± 0.1 → 58.7 ± 0.1 | 60.5 → 60.7 | −1.0 [−5.8, +4.0] [−4.7, +2.3] → −2.0 [−6.9, +2.9] [−5.2, +0.5] | −3.2 [−8.5, +2.4] [−7.6, +1.2] → −2.0 [−7.4, +3.2] [−6.6, +2.1] | **yes** | – |
| S1 | global | q=0.50 | 76.7 ± 0.2 → 75.5 ± 0.6 | 74.7 → 75.5 | +2.0 [−2.9, +6.8] [−1.8, +6.8] → −0.0 [−4.9, +4.7] [−6.4, +6.6] | −2.2 [−5.8, +1.8] [−6.3, +1.8] → −2.2 [−5.8, +1.5] [−5.4, +1.0] | **yes** | matched-pair diff: +2.0 → −0.0 (positive → zero); matched-pair diff [task]: +2.0 → −0.0 (positive → zero) |
| S1 | per_fold | q=0.25 | 56.9 (seed 0) → 59.7 (seed 0) | 60.5 → 60.7 | −3.6 [−8.5, +1.1] [−7.5, −0.3] → −1.0 [−5.8, +3.8] [−6.0, +4.3] | −5.6 [−11.3, +0.3] [−12.3, +1.3] → −6.0 [−11.8, +0.2] [−14.2, +0.1] | **yes** | matched-pair diff [task] interval excl− → incl0 |
| S1 | per_fold | q=0.50 | 73.3 (seed 0) → 73.9 (seed 0) | 74.7 → 75.5 | −1.4 [−6.4, +3.5] [−5.4, +3.1] → −1.6 [−6.7, +3.2] [−6.2, +3.6] | −7.8 [−12.5, −2.4] [−14.5, −1.2] → −4.0 [−8.5, +0.5] [−8.9, +0.3] | **yes** | AUROC diff interval excl− → incl0; AUROC diff [task] interval excl− → incl0 |
| S2 | global | q=0.25 | 58.9 ± 0.5 → 58.7 ± 0.1 | 60.5 → 60.7 | −1.6 [−6.9, +3.6] [−6.2, +2.5] → −2.0 [−6.9, +2.9] [−5.2, +0.5] | −5.6 [−10.8, +0.2] [−9.9, −1.3] → −2.0 [−7.4, +3.2] [−6.6, +2.1] | **yes** | AUROC diff [task] interval excl− → incl0 |
| S2 | global | q=0.50 | 75.5 ± 0.7 → 75.5 ± 0.6 | 74.7 → 75.5 | +0.8 [−3.9, +5.6] [−2.8, +5.4] → −0.0 [−4.9, +4.7] [−6.4, +6.6] | −3.5 [−7.3, +0.5] [−7.1, −0.1] → −2.2 [−5.8, +1.5] [−5.4, +1.0] | **yes** | matched-pair diff: +0.8 → −0.0 (positive → zero); matched-pair diff [task]: +0.8 → −0.0 (positive → zero); AUROC diff [task] interval excl− → incl0 |
| S2 | per_fold | q=0.25 | 60.4 (seed 0) → 59.0 (seed 0) | 60.5 → 60.7 | −0.1 [−4.9, +4.7] [−3.4, +2.3] → −1.7 [−6.9, +3.7] [−5.4, +2.1] | −3.3 [−8.2, +2.1] [−9.4, +1.8] → −4.9 [−10.2, +0.8] [−12.6, +1.2] | **yes** | – |
| S2 | per_fold | q=0.50 | 75.6 (seed 0) → 75.2 (seed 0) | 74.7 → 75.5 | +0.9 [−4.1, +5.8] [−3.6, +6.0] → −0.2 [−5.5, +4.9] [−4.9, +5.9] | −4.7 [−8.9, −0.1] [−9.7, −0.7] → −4.0 [−8.4, +0.8] [−8.5, +0.1] | **yes** | matched-pair diff: sign +0.9 → −0.2; matched-pair diff [task]: sign +0.9 → −0.2; AUROC diff interval excl− → incl0; AUROC diff [task] interval excl− → incl0 |
| S3 | global | q=0.25 | 58.9 ± 0.5 → 57.6 ± 0.5 | 60.5 → 60.7 | −1.6 [−6.9, +3.6] [−6.2, +2.5] → −3.1 [−8.2, +1.9] [−7.4, +0.7] | −5.6 [−10.8, +0.2] [−9.9, −1.3] → −3.6 [−9.2, +1.8] [−8.7, +0.7] | **yes** | AUROC diff [task] interval excl− → incl0 |
| S3 | global | q=0.50 | 75.5 ± 0.7 → 75.0 ± 0.7 | 74.7 → 75.5 | +0.8 [−3.9, +5.6] [−2.8, +5.4] → −0.5 [−5.4, +4.4] [−6.2, +5.9] | −3.5 [−7.3, +0.5] [−7.1, −0.1] → −3.8 [−7.6, +0.1] [−6.9, −0.8] | **yes** | matched-pair diff: sign +0.8 → −0.5; matched-pair diff [task]: sign +0.8 → −0.5 |
| S3 | per_fold | q=0.25 | 59.2 (seed 0) → 58.4 (seed 0) | 60.5 → 60.7 | −1.3 [−6.2, +3.5] [−5.9, +4.4] → −2.2 [−7.6, +3.1] [−5.3, +0.6] | −6.6 [−12.0, −0.7] [−12.7, −0.9] → −5.3 [−11.1, +0.5] [−11.7, −0.4] | **yes** | AUROC diff interval excl− → incl0 |
| S3 | per_fold | q=0.50 | 74.5 (seed 0) → 75.0 (seed 0) | 74.7 → 75.5 | −0.2 [−5.2, +4.6] [−4.6, +4.7] → −0.5 [−5.8, +4.7] [−5.0, +5.6] | −7.1 [−11.5, −1.9] [−12.0, −1.6] → −4.5 [−9.0, +0.0] [−7.9, −1.5] | **yes** | AUROC diff interval excl− → incl0 |
| reference | ref | q=0.25 | 59.9 ± 2.5 → 57.3 ± 1.3 | 60.5 → 60.7 | −0.6 [−4.9, +4.0] [−4.4, +3.0] → −3.4 [−7.9, +1.1] [−5.9, −0.1] | −5.0 [−9.3, −0.1] [−10.3, −0.0] → −6.9 [−12.1, −1.3] [−15.1, −0.5] | **yes** | matched-pair diff [task] interval incl0 → excl− |
| reference | ref | q=0.50 | 73.4 ± 1.8 → 70.7 ± 1.4 | 74.7 → 75.5 | −1.3 [−5.5, +2.9] [−5.4, +3.4] → −4.7 [−9.5, −0.1] [−9.6, +0.4] | −6.5 [−10.5, −2.3] [−11.2, −1.4] → −8.2 [−12.3, −3.8] [−12.2, −4.0] | **yes** | matched-pair diff interval incl0 → excl− |

## 3. Transparency over the 12 configurations (seed 0; not a selection; transparency_test_all_configs.csv)

| cutoff | min / median / max before → after | configurations above STAC-Single (largest excess, points) before → after |
|---|---|---|
| q=0.25 | 55.6 / 58.6 / 59.7 → 55.2 / 58.7 / 61.4 | 0 (−0.8) → 2 (+0.7) |
| q=0.50 | 69.3 / 72.8 / 76.7 → 71.0 / 73.7 / 76.4 | 4 (+2.0) → 2 (+1.0) |

Collapse (summary.md): 0 of 60 fold runs before → 0 of 60 after.

## 4. Claim-level changes (DR1 (3), mechanical)

- S1 global q=0.50: matched-pair diff: +2.0 → −0.0 (positive → zero); matched-pair diff [task]: +2.0 → −0.0 (positive → zero)
- S1 per_fold q=0.25: matched-pair diff [task] interval excl− → incl0
- S1 per_fold q=0.50: AUROC diff interval excl− → incl0; AUROC diff [task] interval excl− → incl0
- S2 global q=0.25: AUROC diff [task] interval excl− → incl0
- S2 global q=0.50: matched-pair diff: +0.8 → −0.0 (positive → zero); matched-pair diff [task]: +0.8 → −0.0 (positive → zero); AUROC diff [task] interval excl− → incl0
- S2 per_fold q=0.50: matched-pair diff: sign +0.9 → −0.2; matched-pair diff [task]: sign +0.9 → −0.2; AUROC diff interval excl− → incl0; AUROC diff [task] interval excl− → incl0
- S3 global q=0.25: AUROC diff [task] interval excl− → incl0
- S3 global q=0.50: matched-pair diff: sign +0.8 → −0.5; matched-pair diff [task]: sign +0.8 → −0.5
- S3 per_fold q=0.25: AUROC diff interval excl− → incl0
- S3 per_fold q=0.50: AUROC diff interval excl− → incl0
- reference ref q=0.25: matched-pair diff [task] interval incl0 → excl−
- reference ref q=0.50: matched-pair diff interval incl0 → excl−
- transparency q=0.25: configurations above STAC-Single 0 → 2 (the draft's 'never above' no longer holds)
- transparency q=0.50: configurations above STAC-Single 4 → 2; largest excess +2.0 → +1.0 points

Selection changes that the drafts' sentences rest on: S1 global unchanged (lr1e-5_reg1e-1); S3 global unchanged (lr1e-5_reg1e-3); S2 global changed lr1e-5_reg1e-3 → lr1e-5_reg1e-1 (before S2 = S3, after S2 = S1; the drafts name S2 only through 'SAFE's pooled rule (and matched-pair share)' in rounds/05, not in the papers); every per-fold choice of S1 changed in 4–5 of 5 folds.

## 5. Inputs of Q25 (predictions.tsv row Q25; registered rounds/05/REPORT.md §2e: selection on validation scenes by the same-task AUROC = S1, global choice; both cutoffs; threshold: not more than +3 points above STAC-Single on the matched pairs)

| rule | cutoff | before (minus STAC, points [scene]) | after | threshold |
|---|---|---|---|---|
| S1 global (registered rule) | q=0.25 | −1.0 [−5.8, +4.0] | −2.0 [−6.9, +2.9] | ≤ +3.0 |
| S1 global (registered rule) | q=0.50 | +2.0 [−2.9, +6.8] | −0.0 [−4.9, +4.7] | ≤ +3.0 |
| S3 global (information) | q=0.25 | −1.6 [−6.9, +3.6] | −3.1 [−8.2, +1.9] | ≤ +3.0 |
| S3 global (information) | q=0.50 | +0.8 [−3.9, +5.6] | −0.5 [−5.4, +4.4] | ≤ +3.0 |
| S2 global (information) | q=0.25 | −1.6 [−6.9, +3.6] | −2.0 [−6.9, +2.9] | ≤ +3.0 |
| S2 global (information) | q=0.50 | +0.8 [−3.9, +5.6] | −0.0 [−4.9, +4.7] | ≤ +3.0 |
| S1 per_fold (information) | q=0.25 | −3.6 [−8.5, +1.1] | −1.0 [−5.8, +3.8] | ≤ +3.0 |
| S1 per_fold (information) | q=0.50 | −1.4 [−6.4, +3.5] | −1.6 [−6.7, +3.2] | ≤ +3.0 |
| S3 per_fold (information) | q=0.25 | −1.3 [−6.2, +3.5] | −2.2 [−7.6, +3.1] | ≤ +3.0 |
| S3 per_fold (information) | q=0.50 | −0.2 [−5.2, +4.6] | −0.5 [−5.8, +4.7] | ≤ +3.0 |
