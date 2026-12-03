# Stage S-C2: headline numbers (retrained probes J7, replicate analyses, SmolVLA scene decomposition; π0 parts pending)

before = `<AUDIT_ROOT>/results_before_gpu0_rerun`, after = `<AUDIT_ROOT>/results` (2026-11-20 23:29, `scripts/g0c_headline_SC2.py`). AUROC and differences in points (x100). Intervals: [episode]/[init] = bootstrap over episodes / initial states within task, [task] = over tasks, 2,000 draws, as in the original pipelines. 'changed (DR1)': see the docstring; verdicts in section 3 are evaluated with the registered thresholds on the quantity the round reports used.

**DR1 flags: 427** (listed at the end; most are changes at printed precision, expected: the probes were retrained on the valid rollouts, J7, and campaign 1 / 2 outcomes differ in 12 of 2,930 re-run keys).

**Claim-level changes under DR1 (3)** (sign / order reversal, interval moving across zero, verdict flip): 31

- F1 paired seen RUN (seed ensemble) [episode] [task]: feat_only - stac_single: -3.1 [episode -6.1, -0.4] [task -5.8, -0.5] -> -2.5 [episode -5.3, +0.4] [task -5.4, +0.2] (value at printed precision; episode excl0- -> incl0; task excl0- -> incl0)
- F1 paired seen RUN (seed ensemble) [episode] [task]: full - stac_single: -1.9 [episode -4.2, +0.5] [task -3.6, -0.5] -> -1.0 [episode -3.4, +1.6] [task -3.0, +0.7] (value at printed precision; task excl0- -> incl0)
- F1 paired unseen PAPER (seed ensemble) [episode] [task]: feat_only - stac_single: -2.2 [episode -4.0, -0.4] [task -7.8, +2.0] -> -1.5 [episode -3.3, +0.3] [task -6.4, +2.2] (value at printed precision; episode excl0- -> incl0)
- F1 paired unseen PAPER (seed ensemble) [episode] [task]: full - feat_only: -7.6 [episode -9.9, -5.4] [task -13.7, +0.2] -> -7.5 [episode -9.8, -5.2] [task -13.8, -0.3] (value at printed precision; task incl0 -> excl0-)
- decomp differences: feat_only seed_mean 0.5 e-d: +10.5 [init +3.2, +17.6] [task -0.0, +16.3] -> +11.6 [init +3.8, +19.0] [task +3.1, +16.7] (value at printed precision; task incl0 -> excl0+)
- decomp differences: feat_only seed_mean 0.5 f-b: -5.4 [init -11.7, +0.6] [task -9.2, -0.7] -> -3.9 [init -10.3, +2.2] [task -7.9, +1.4] (value at printed precision; task excl0- -> incl0)
- decomp differences: full seed_mean 0.25 e-d: +12.8 [init +4.1, +22.4] [task -1.0, +22.8] -> +15.0 [init +6.7, +23.4] [task +2.5, +26.0] (value at printed precision; task incl0 -> excl0+)
- decomp differences: full seed_mean 0.25 f-b: -2.9 [init -9.1, +3.0] [task -7.2, +1.1] -> +0.8 [init -5.1, +6.4] [task -4.9, +6.4] (value at printed precision; SIGN / ORDER reverses)
- decomp differences: full seed_mean 0.5 f-b: -5.6 [init -12.3, +0.7] [task -11.6, -0.2] -> -4.0 [init -10.2, +1.7] [task -9.5, +2.2] (value at printed precision; task excl0- -> incl0)
- decomp differences: safe_mlp seed_mean 0.25 b-c: -6.4 [init -12.2, -1.0] [task -10.7, -2.3] -> -6.6 [init -12.1, -0.9] [task -13.8, +1.7] (value at printed precision; task excl0- -> incl0)
- decomp differences: safe_mlp seed_mean 0.25 f-b: -3.7 [init -9.8, +2.3] [task -7.5, -0.6] -> -1.7 [init -7.7, +4.4] [task -8.7, +3.5] (value at printed precision; task excl0- -> incl0)
- decomp differences: stac_single deterministic 0.25 f-b: +0.1 [init -5.0, +4.9] [task -3.1, +3.8] -> -0.6 [init -5.7, +4.2] [task -3.6, +3.1] (value at printed precision; SIGN / ORDER reverses)
- B2 probes − STAC-Single: q=0.25 feat_only seed_ensemble: -3.8 [init -6.9, -0.3] [task -7.0, -0.7] -> -1.8 [init -5.4, +2.2] [task -5.1, +0.3] (value at printed precision; init excl0- -> incl0; task excl0- -> incl0)
- B2 probes − STAC-Single: q=0.25 feat_only seed_mean: -3.6 [init -6.5, -0.5] [task -7.1, -0.1] -> -2.3 [init -5.7, +1.4] [task -6.1, +0.0] (value at printed precision; init excl0- -> incl0; task excl0- -> incl0)
- B2 probes − STAC-Single: q=0.25 safe_lstm seed_ensemble: -3.1 [init -7.9, +1.7] [task -6.3, -0.3] -> -1.3 [init -6.1, +3.4] [task -3.8, +0.7] (value at printed precision; task excl0- -> incl0)
- B2 probes − STAC-Single: q=0.25 safe_mlp seed_mean: -0.6 [init -4.9, +4.0] [task -4.4, +3.0] -> -3.4 [init -7.9, +1.1] [task -5.9, -0.1] (value at printed precision; task incl0 -> excl0-)
- B2 probes − STAC-Single: q=0.50 full seed_ensemble: +1.0 [init -2.3, +4.3] [task -1.2, +2.9] -> -1.1 [init -4.8, +2.4] [task -4.6, +1.9] (value at printed precision; SIGN / ORDER reverses)
- B2 probes − STAC-Single: q=0.50 safe_lstm seed_ensemble: -4.0 [init -9.0, +0.7] [task -8.2, +0.2] -> -5.3 [init -10.5, -0.4] [task -9.1, -1.6] (value at printed precision; init incl0 -> excl0-; task incl0 -> excl0-)
- B2 probes − STAC-Single: q=0.50 safe_lstm seed_mean: -3.8 [init -8.2, +0.6] [task -6.4, -1.6] -> -6.1 [init -10.6, -1.7] [task -9.4, -3.2] (value at printed precision; init incl0 -> excl0-)
- B2 probes − STAC-Single: q=0.50 safe_mlp seed_mean: -1.3 [init -5.5, +2.9] [task -5.4, +3.4] -> -4.7 [init -9.5, -0.1] [task -9.6, +0.4] (value at printed precision; init incl0 -> excl0-)
- D4 paired differences, time saved (seed mean) [group] [task]: all40 (6)-(3): +9.1 [group +6.8, +11.4] [task +2.3, +19.2] -> +9.9 [group +6.6, +13.1] [task -3.1, +25.4] (value at printed precision; task excl0+ -> incl0)
- D4 paired differences, time saved (seed mean) [group] [task]: all40 (full)-(feat_only): +4.8 [group +3.7, +6.0] [task +1.3, +7.5] -> +3.2 [group +2.2, +4.3] [task -0.1, +6.3] (value at printed precision; task excl0+ -> incl0)
- D4 paired differences, time saved (seed mean) [group] [task]: all40 (g+feat_only|T)-(6): +1.3 [group -0.1, +2.7] [task -5.5, +7.1] -> +2.2 [group +1.3, +3.1] [task +0.2, +4.6] (value at printed precision; group incl0 -> excl0+; task incl0 -> excl0+)
- D4 paired differences, time saved (seed mean) [group] [task]: all40 (g+safe_mlp|T)-(6): -2.9 [group -4.1, -1.7] [task -5.3, -1.0] -> -4.9 [group -6.9, -2.8] [task -12.6, +2.6] (value at printed precision; task excl0- -> incl0)
- D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (full)-(feat_only): +3.3 [group +2.1, +4.4] [task +2.0, +4.4] -> +0.7 [group -0.8, +2.0] [task -1.4, +2.8] (value at printed precision; group excl0+ -> incl0; task excl0+ -> incl0)
- D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (g+feat_only|T)-(6): +2.2 [group +0.3, +4.0] [task -1.5, +4.6] -> +5.0 [group +3.1, +6.9] [task +0.8, +8.0] (value at printed precision; task incl0 -> excl0+)
- D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (g+safe_mlp|T)-(6): -12.2 [group -15.5, -8.8] [task -24.9, -1.3] -> -10.1 [group -13.8, -6.6] [task -23.5, +1.2] (value at printed precision; task excl0- -> incl0)
- D5 diffs saved: R3_P - R3 0.05: -0.9 [init -2.5, +0.7] [task -3.2, +0.6] -> +3.0 [init -0.3, +6.3] [task +1.2, +5.1] (value at printed precision; SIGN / ORDER reverses; task incl0 -> excl0+)
- D5 diffs saved: R4_P - R4 0.05: -1.7 [init -3.8, +0.3] [task -4.4, +0.3] -> +1.5 [init +0.0, +3.2] [task -0.1, +2.5] (value at printed precision; SIGN / ORDER reverses; init incl0 -> excl0+)
- tube decision: T1 - R3: +0.9 [init -1.0, +2.9] [task -1.4, +3.9] -> -0.4 [init -2.6, +1.7] [task -2.5, +2.2] (value at printed precision; SIGN / ORDER reverses)
- tube decision: T4 - T3: +3.0 [init +1.6, +4.3] [task +1.1, +4.9] -> +1.5 [init +0.5, +2.6] [task -0.2, +3.4] (value at printed precision; task excl0+ -> incl0)

## 1. Headline components (locators of `scripts/g0b_headline_spec.json`)

| id | component | draft | before | after | changed (DR1) | file |
|---|---|---|---|---|---|---|
| A7 | ActProbe(full) - STAC-Single, own rollouts all 40 tasks, seen, pooled, seed means | +6.7 | 6.7 | 6.5 | **yes** | `own/audit/metrics_summary.csv` |
| A7 | ActProbe(full) - STAC-Single, own rollouts all 40 tasks, seen, same-task, seed means | -1.7 | -1.7 | -1.6 | **yes** | `own/audit/metrics_summary.csv` |
| A10 | STAC same-task AUROC, all same-task pairs, q=.25 | 71.1 | 71.1 | 70.9 | **yes** | `rep_decomp/decomp_smolvla.csv` |
| A10 | STAC, inside one scene (matched pairs), q=.25 | 60.5 | 60.5 | 60.7 | **yes** | `rep_decomp/decomp_smolvla.csv` |
| A10 | STAC, all pairs, q=.50 | 84.6 | 84.6 | 84.3 | **yes** | `rep_decomp/decomp_smolvla.csv` |
| A10 | STAC, inside one scene, q=.50 | 74.7 | 74.7 | 75.5 | **yes** | `rep_decomp/decomp_smolvla.csv` |
| A10 | share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.25: min | 38 (of 38–65 % / 17–29 %) | 38 | 46 | **yes** | `rep_decomp/decomp_smolvla.csv` |
| A10 | share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.25: max | 65 (of 38–65 % / 17–29 %) | 65 | 59 | **yes** | `rep_decomp/decomp_smolvla.csv` |
| A10 | share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.5: min | 17 (of 38–65 % / 17–29 %) | 17 | 19 | **yes** | `rep_decomp/decomp_smolvla.csv` |
| A10 | share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.5: max | 29 (of 38–65 % / 17–29 %) | 29 | 26 | **yes** | `rep_decomp/decomp_smolvla.csv` |
| A14 | Table D4 all40: Gate + timer: time saved % | 63.9 | 63.9 | 63.1 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Gate + timer: realised loss % | 9.9 | 9.9 | 9.9 | no | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: STAC-Single alone: time saved % | 61.5 | 61.5 | 61.6 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: STAC-Single alone: realised loss % | 10.0 | 10.0 | 10.1 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Gate + STAC-Single OR timer: time saved % | 73.0 | 73.0 | 73.0 | no | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Gate + STAC-Single OR timer: realised loss % | 9.0 | 9.0 | 9.1 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Replicate start gate alone: time saved % | 65.1 | 65.1 | 65.6 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Replicate start gate alone: realised loss % | 7.8 | 7.8 | 7.7 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Replicate gate, then gate + STAC OR timer: time saved % | 77.4 | 77.4 | 78.0 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Replicate gate, then gate + STAC OR timer: realised loss % | 8.8 | 8.8 | 9.0 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Start gate on first-call hidden state: time saved % | 36.3 | 36.3 | 34.3 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Start gate on first-call hidden state: realised loss % | 10.0 | 10.0 | 9.6 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: ActProbe alone: time saved % | 70.4 | 70.4 | 69.6 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: ActProbe alone: realised loss % | 9.6 | 9.6 | 9.4 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: ActProbe alone: sd over seeds | 1.6 | 1.6 | 0.3 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Gate + ActProbe OR timer: time saved % | 75.7 | 75.7 | 75.6 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Gate + ActProbe OR timer: realised loss % | 9.0 | 9.0 | 9.1 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Gate + ActProbe OR timer: sd over seeds | 1.2 | 1.2 | 0.1 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Gate + action-only OR timer: time saved % | 74.3 | 74.3 | 75.2 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Gate + action-only OR timer: realised loss % | 8.7 | 8.7 | 9.1 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Gate + action-only OR timer: sd over seeds | 1.0 | 1.0 | 0.3 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Gate + SAFE-LSTM OR timer: time saved % | 73.9 | 73.9 | 74.0 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Gate + SAFE-LSTM OR timer: realised loss % | 9.6 | 9.6 | 9.7 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 all40: Gate + SAFE-LSTM OR timer: sd over seeds | 0.9 | 0.9 | 0.3 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 libero_10: Gate + timer: time saved % | 28.6 | 28.6 | 30.5 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 libero_10: Gate + timer: realised loss % | 7.4 | 7.4 | 8.7 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 libero_10: STAC-Single alone: time saved % | 49.5 | 49.5 | 50.1 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 libero_10: STAC-Single alone: realised loss % | 7.6 | 7.6 | 8.1 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 libero_10: Gate + STAC-Single OR timer: time saved % | 49.5 | 49.5 | 50.1 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 libero_10: Gate + STAC-Single OR timer: realised loss % | 7.6 | 7.6 | 8.1 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 libero_10: Start gate on first-call hidden state: time saved % | 18.2 | 18.2 | 14.1 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 libero_10: Start gate on first-call hidden state: realised loss % | 9.5 | 9.5 | 6.7 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 libero_10: ActProbe alone (all-40 model): time saved % | 54.9 | 54.9 | 55.7 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 libero_10: ActProbe alone (all-40 model): realised loss % | 9.2 | 9.2 | 9.9 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 libero_10: ActProbe alone (all-40 model): sd over seeds | 1.6 | 1.6 | 0.7 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 libero_10: Gate + ActProbe OR timer: time saved % | 54.9 | 54.9 | 55.7 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 libero_10: Gate + ActProbe OR timer: realised loss % | 9.2 | 9.2 | 9.9 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 libero_10: Gate + ActProbe OR timer: sd over seeds | 1.6 | 1.6 | 0.7 | **yes** | `opvalue_own/selected.csv` |
| A14 | Table D4 libero_10: replicate start gate does not fit the budget | does not fit | False | False | no | `opvalue_own/selected.csv` |
| A14 | Table D4 libero_10: replicate gate alone, successes refused % | 14.7 % refused | 14.7 | ValueError: regex not found | **yes** | `opvalue_own/summary.md` |
| B1 | STAC (e) failures of always-fail scenes vs successes of other scenes, q=.25 | 80 | 80 | 80 | no | `rep_decomp/decomp_smolvla.csv` |
| B1 | STAC (d) failures of mixed scenes vs successes of other scenes, q=.25 | 65 | 65 | 65 | no | `rep_decomp/decomp_smolvla.csv` |
| B1 | STAC (g) successes of risky vs safe scenes, q=.25 (lower end) | 58 | 58 | 58 | no | `rep_decomp/decomp_smolvla.csv` |
| B1 | STAC (g) same, q=.50 (upper end) | 68 | 68 | 68 | no | `rep_decomp/decomp_smolvla.csv` |
| B1 | (as A10) STAC same-task AUROC, all same-task pairs, q=.25 | 71.1 | 71.1 | 70.9 | **yes** | `rep_decomp/decomp_smolvla.csv` |
| B1 | (as A10) STAC, inside one scene (matched pairs), q=.25 | 60.5 | 60.5 | 60.7 | **yes** | `rep_decomp/decomp_smolvla.csv` |
| B1 | (as A10) STAC, all pairs, q=.50 | 84.6 | 84.6 | 84.3 | **yes** | `rep_decomp/decomp_smolvla.csv` |
| B1 | (as A10) STAC, inside one scene, q=.50 | 74.7 | 74.7 | 75.5 | **yes** | `rep_decomp/decomp_smolvla.csv` |
| B1 | (as A10) share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.25: min | 38 (of 38–65 % / 17–29 %) | 38 | 46 | **yes** | `rep_decomp/decomp_smolvla.csv` |
| B1 | (as A10) share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.25: max | 65 (of 38–65 % / 17–29 %) | 65 | 59 | **yes** | `rep_decomp/decomp_smolvla.csv` |
| B1 | (as A10) share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.5: min | 17 (of 38–65 % / 17–29 %) | 17 | 19 | **yes** | `rep_decomp/decomp_smolvla.csv` |
| B1 | (as A10) share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.5: max | 29 (of 38–65 % / 17–29 %) | 29 | 26 | **yes** | `rep_decomp/decomp_smolvla.csv` |
| B2 | matched pairs, STAC-Single, q=0.25 | 60.5 | 60.5 | 60.7 | **yes** | `rep/A4_matched_pairs.csv` |
| B2 | matched pairs, STAC-Single, q=0.50 | 74.7 | 74.7 | 75.5 | **yes** | `rep/A4_matched_pairs.csv` |
| B2 | learned probes minus STAC on matched pairs: lower end | -3.6 (of -3.6 … 0.0) | -3.6 | -2.3 | **yes** | `rep_probes/paired_diff.csv` |
| B2 | same: upper end | 0.0 (of -3.6 … 0.0) | -0.0 | -0.7 | **yes** | `rep_probes/paired_diff.csv` |
| B10 | failed grasp attempt in successes, artefact removed (lower end) | 7 (of 7–10 %) | 7 | 7 | no | `own/event_conditioned_A_base_rates.csv` |
| B10 | failed grasp attempt in successes, label definition (upper end) | 10 (of 7–10 %) | 10 | 10 | no | `own/event_conditioned_A_base_rates.csv` |
| B10 | eventual failure vs recovery after first failed attempt, k=+1..+3, all scores, first_failed_gra | 61 (of 61–70) | 61 | 60 | **yes** | `own/event_conditioned_B_auroc.csv` |
| B10 | eventual failure vs recovery after first failed attempt, k=+1..+3, all scores, first_failed_gra | 70 (of 61–70) | 70 | 69 | **yes** | `own/event_conditioned_B_auroc.csv` |
| B10 | eventual failure vs recovery after first failed attempt, k=+1..+3, all scores, first_failed_gra | 52 (of (52–67)) | 52 | 52 | no | `own/event_conditioned_B_auroc.csv` |
| B10 | eventual failure vs recovery after first failed attempt, k=+1..+3, all scores, first_failed_gra | 67 (of (52–67)) | 67 | 67 | no | `own/event_conditioned_B_auroc.csv` |
| B10 | same failures vs all same-task successes (R2), action-based scores, k=+1..+3: min | 85 (of 85–92) | 85 | 85 | no | `own/event_conditioned_B_reference.csv` |
| B10 | same failures vs all same-task successes (R2), action-based scores, k=+1..+3: max | 92 (of 85–92) | 92 | 92 | no | `own/event_conditioned_B_reference.csv` |
| B10 | out of 100 failures with an event: alarmed before the event beyond chance | 11 (of 11 / 37 / 40) | 11 | 12 | **yes** | `own/event_conditioned_D_timing.csv` |
| B10 | out of 100 failures with an event: alarmed between event and timer | 37 (of 11 / 37 / 40) | 37 | 36 | **yes** | `own/event_conditioned_D_timing.csv` |
| B10 | out of 100 failures with an event: left to the timer | 40 (of 11 / 37 / 40) | 40 | 39 | **yes** | `own/event_conditioned_D_timing.csv` |

## 2. Rows with intervals

### A7 / Table F1 (all 40 tasks; seed means; paper metric = q025 all pooled, same-task = q025 atrisk within)

| quantity | before | after | changed (DR1) |
|---|---|---|---|
| F1 seen paper: feat_only | 82.8 | 83.0 | **yes** (value at printed precision) |
| F1 seen paper: full | 87.1 | 86.9 | **yes** (value at printed precision) |
| F1 seen paper: lang_only | 81.5 | 81.5 | no |
| F1 seen paper: safe_lstm | 82.6 | 83.4 | **yes** (value at printed precision) |
| F1 seen paper: safe_mlp | 82.9 | 82.7 | **yes** (value at printed precision) |
| F1 seen paper: stac_single | 80.4 | 80.4 | no |
| F1 seen paper: task_prior | 82.1 | 82.1 | no |
| F1 seen same-task: feat_only | 68.3 | 68.8 | **yes** (value at printed precision) |
| F1 seen same-task: full | 69.8 | 69.9 | **yes** (value at printed precision) |
| F1 seen same-task: lang_only | 50.0 | 50.0 | no |
| F1 seen same-task: safe_lstm | 63.4 | 64.2 | **yes** (value at printed precision) |
| F1 seen same-task: safe_mlp | 67.8 | 66.5 | **yes** (value at printed precision) |
| F1 seen same-task: stac_single | 71.5 | 71.5 | no |
| F1 seen same-task: task_prior | 50.0 | 50.0 | no |
| F1 unseen paper: feat_only | 76.9 | 77.9 | **yes** (value at printed precision) |
| F1 unseen paper: full | 69.0 | 70.6 | **yes** (value at printed precision) |
| F1 unseen paper: lang_only | 48.9 | 48.6 | **yes** (value at printed precision) |
| F1 unseen paper: safe_lstm | 66.5 | 63.2 | **yes** (value at printed precision) |
| F1 unseen paper: safe_mlp | 68.1 | 67.4 | **yes** (value at printed precision) |
| F1 unseen paper: stac_single | 79.5 | 79.5 | no |
| F1 unseen paper: task_prior | 50.0 | 50.0 | no |
| F1 unseen same-task: feat_only | 68.2 | 68.3 | **yes** (value at printed precision) |
| F1 unseen same-task: full | 70.6 | 70.8 | **yes** (value at printed precision) |
| F1 unseen same-task: lang_only | 50.0 | 50.0 | no |
| F1 unseen same-task: safe_lstm | 62.2 | 60.6 | **yes** (value at printed precision) |
| F1 unseen same-task: safe_mlp | 63.2 | 62.6 | **yes** (value at printed precision) |
| F1 unseen same-task: stac_single | 71.7 | 71.6 | **yes** (value at printed precision) |
| F1 unseen same-task: task_prior | 50.0 | 50.0 | no |
| F1 paired seen PAPER (seed ensemble) [episode] [task]: feat_only - stac_single | +2.6 [episode +1.1, +4.0] [task -0.4, +5.5] | +2.8 [episode +1.4, +4.3] [task -0.1, +5.6] | **yes** (value at printed precision) |
| F1 paired seen PAPER (seed ensemble) [episode] [task]: full - feat_only | +4.2 [episode +2.7, +5.7] [task +1.8, +7.4] | +3.9 [episode +2.5, +5.5] [task +1.6, +7.0] | **yes** (value at printed precision) |
| F1 paired seen PAPER (seed ensemble) [episode] [task]: full - stac_single | +6.8 [episode +5.1, +8.4] [task +2.9, +11.2] | +6.7 [episode +5.1, +8.4] [task +2.8, +11.2] | **yes** (value at printed precision) |
| F1 paired seen PAPER (seed ensemble) [episode] [task]: full - task_prior | +5.2 [episode +3.9, +6.6] [task +3.0, +8.7] | +5.1 [episode +3.8, +6.5] [task +2.9, +8.6] | **yes** (value at printed precision) |
| F1 paired seen PAPER (seed ensemble) [episode] [task]: safe_lstm - stac_single | +3.0 [episode +0.7, +5.1] [task -2.1, +7.8] | +3.7 [episode +1.4, +5.8] [task -1.4, +8.7] | **yes** (value at printed precision) |
| F1 paired seen PAPER (seed ensemble) [episode] [task]: safe_mlp - stac_single | +3.6 [episode +1.6, +5.5] [task -0.7, +9.0] | +2.9 [episode +0.7, +5.0] [task -1.5, +8.1] | **yes** (value at printed precision) |
| F1 paired seen RUN (seed ensemble) [episode] [task]: feat_only - stac_single | -3.1 [episode -6.1, -0.4] [task -5.8, -0.5] | -2.5 [episode -5.3, +0.4] [task -5.4, +0.2] | **yes** (value at printed precision; episode excl0- -> incl0; task excl0- -> incl0) |
| F1 paired seen RUN (seed ensemble) [episode] [task]: full - feat_only | +1.2 [episode -1.7, +4.4] [task -1.5, +3.7] | +1.5 [episode -1.4, +4.6] [task -0.8, +3.9] | **yes** (value at printed precision) |
| F1 paired seen RUN (seed ensemble) [episode] [task]: full - stac_single | -1.9 [episode -4.2, +0.5] [task -3.6, -0.5] | -1.0 [episode -3.4, +1.6] [task -3.0, +0.7] | **yes** (value at printed precision; task excl0- -> incl0) |
| F1 paired seen RUN (seed ensemble) [episode] [task]: full - task_prior | +19.6 [episode +15.5, +23.2] [task +13.5, +25.8] | +20.5 [episode +16.5, +23.9] [task +14.9, +26.6] | **yes** (value at printed precision) |
| F1 paired seen RUN (seed ensemble) [episode] [task]: safe_lstm - stac_single | -7.3 [episode -12.0, -2.6] [task -12.0, -3.1] | -6.3 [episode -10.8, -1.7] [task -11.3, -1.6] | **yes** (value at printed precision) |
| F1 paired seen RUN (seed ensemble) [episode] [task]: safe_mlp - stac_single | -1.7 [episode -5.6, +2.6] [task -4.7, +1.7] | -4.1 [episode -8.3, +0.3] [task -8.9, +0.7] | **yes** (value at printed precision) |
| F1 paired unseen PAPER (seed ensemble) [episode] [task]: feat_only - stac_single | -2.2 [episode -4.0, -0.4] [task -7.8, +2.0] | -1.5 [episode -3.3, +0.3] [task -6.4, +2.2] | **yes** (value at printed precision; episode excl0- -> incl0) |
| F1 paired unseen PAPER (seed ensemble) [episode] [task]: full - feat_only | -7.6 [episode -9.9, -5.4] [task -13.7, +0.2] | -7.5 [episode -9.8, -5.2] [task -13.8, -0.3] | **yes** (value at printed precision; task incl0 -> excl0-) |
| F1 paired unseen PAPER (seed ensemble) [episode] [task]: full - stac_single | -9.8 [episode -12.1, -7.5] [task -16.4, -2.6] | -9.1 [episode -11.2, -6.9] [task -15.8, -1.9] | **yes** (value at printed precision) |
| F1 paired unseen PAPER (seed ensemble) [episode] [task]: safe_lstm - stac_single | -11.8 [episode -14.7, -8.9] [task -18.6, -4.7] | -14.3 [episode -17.3, -11.4] [task -21.3, -6.4] | **yes** (value at printed precision) |
| F1 paired unseen PAPER (seed ensemble) [episode] [task]: safe_mlp - stac_single | -10.6 [episode -13.3, -8.1] [task -17.7, -3.4] | -10.5 [episode -13.1, -7.9] [task -17.7, -2.9] | **yes** (value at printed precision) |
| F1 paired unseen RUN (seed ensemble) [episode] [task]: feat_only - stac_single | -3.2 [episode -6.0, -0.5] [task -6.3, +0.0] | -3.1 [episode -5.9, -0.4] [task -6.6, +0.3] | **yes** (value at printed precision) |
| F1 paired unseen RUN (seed ensemble) [episode] [task]: full - feat_only | +1.7 [episode -0.6, +3.9] [task -0.2, +3.6] | +1.7 [episode -0.7, +4.2] [task -0.3, +3.9] | no |
| F1 paired unseen RUN (seed ensemble) [episode] [task]: full - stac_single | -1.5 [episode -4.1, +1.0] [task -4.1, +1.2] | -1.4 [episode -4.2, +1.2] [task -4.1, +1.5] | **yes** (value at printed precision) |
| F1 paired unseen RUN (seed ensemble) [episode] [task]: safe_lstm - stac_single | -8.3 [episode -12.2, -4.4] [task -13.7, -3.5] | -10.3 [episode -14.1, -6.6] [task -15.0, -6.0] | **yes** (value at printed precision) |
| F1 paired unseen RUN (seed ensemble) [episode] [task]: safe_mlp - stac_single | -7.1 [episode -10.6, -3.5] [task -10.7, -3.0] | -7.0 [episode -10.5, -3.3] [task -10.5, -3.2] | **yes** (value at printed precision) |
| A7 ActProbe − STAC-Single, seen, pooled, seed means | +6.67 | +6.45 | **yes** (value at printed precision) |
| A7 ActProbe − STAC-Single, seen, same-task, seed means | -1.64 | -1.67 | **yes** (value at printed precision) |

### Twin pairs (Q13; Table F twin rows): discordant twins at risk, all40

| quantity | before | after | changed (DR1) |
|---|---|---|---|
| twins all40 T1_atrisk: first_call feat_only ens | 50.0 | 48.8 | **yes** (value at printed precision) |
| twins all40 T1_atrisk: first_call full ens | 46.1 | 46.8 | **yes** (value at printed precision) |
| twins all40 T1_atrisk: first_call lang_only ens | 50.0 | 50.0 | no |
| twins all40 T1_atrisk: first_call safe_lstm ens | 56.4 | 55.0 | **yes** (value at printed precision) |
| twins all40 T1_atrisk: first_call safe_mlp ens | 52.5 | 54.0 | **yes** (value at printed precision) |
| twins all40 T1_atrisk: first_call stac_single det | 50.0 | 50.0 | no |
| twins all40 T1_atrisk: q025 feat_only ens | 57.8 | 59.1 | **yes** (value at printed precision) |
| twins all40 T1_atrisk: q025 full ens | 60.9 | 62.7 | **yes** (value at printed precision) |
| twins all40 T1_atrisk: q025 lang_only ens | 50.0 | 50.0 | no |
| twins all40 T1_atrisk: q025 safe_lstm ens | 63.9 | 58.3 | **yes** (value at printed precision) |
| twins all40 T1_atrisk: q025 safe_mlp ens | 67.8 | 62.7 | **yes** (value at printed precision) |
| twins all40 T1_atrisk: q025 stac_single det | 61.7 | 61.1 | **yes** (value at printed precision) |

### A10 / B1 scene decomposition (SmolVLA, LIBERO-10), AUROC x100 with [init] [task] intervals

| quantity | before | after | changed (DR1) |
|---|---|---|---|
| decomp: feat_only seed_mean 0.25 a | 70.0 [init 65.4, 74.3] [task 60.8, 79.6] | 70.1 [init 65.6, 74.2] [task 61.3, 79.1] | **yes** (value at printed precision) |
| decomp: feat_only seed_mean 0.25 b | 56.9 [init 52.5, 61.0] [task 49.1, 65.7] | 58.3 [init 54.0, 62.3] [task 52.1, 64.9] | **yes** (value at printed precision) |
| decomp: feat_only seed_mean 0.25 c | 70.6 [init 65.8, 75.0] [task 61.3, 80.1] | 70.7 [init 66.1, 74.9] [task 61.6, 79.8] | **yes** (value at printed precision) |
| decomp: feat_only seed_mean 0.25 d | 65.9 [init 60.4, 70.9] [task 59.8, 73.7] | 65.3 [init 59.9, 70.4] [task 59.8, 72.5] | **yes** (value at printed precision) |
| decomp: feat_only seed_mean 0.25 e | 77.3 [init 68.6, 86.0] [task 60.4, 89.5] | 78.2 [init 70.2, 85.8] [task 62.2, 89.8] | **yes** (value at printed precision) |
| decomp: feat_only seed_mean 0.25 g | 60.5 [init 52.3, 68.7] [task 53.6, 66.4] | 60.5 [init 52.6, 68.3] [task 54.5, 65.0] | no |
| decomp: feat_only seed_mean 0.5 a | 83.0 [init 79.3, 86.3] [task 70.8, 91.6] | 82.5 [init 79.0, 85.8] [task 70.6, 91.2] | **yes** (value at printed precision) |
| decomp: feat_only seed_mean 0.5 b | 74.3 [init 69.9, 78.3] [task 66.4, 82.1] | 74.8 [init 70.4, 79.1] [task 68.2, 81.8] | **yes** (value at printed precision) |
| decomp: feat_only seed_mean 0.5 c | 83.4 [init 79.5, 86.8] [task 71.1, 92.1] | 82.9 [init 79.3, 86.4] [task 70.8, 91.8] | **yes** (value at printed precision) |
| decomp: feat_only seed_mean 0.5 d | 78.4 [init 73.6, 82.9] [task 67.9, 87.6] | 77.4 [init 72.5, 81.8] [task 67.1, 86.2] | **yes** (value at printed precision) |
| decomp: feat_only seed_mean 0.5 e | 89.0 [init 83.2, 94.1] [task 73.6, 96.9] | 89.0 [init 83.1, 94.1] [task 74.3, 97.5] | no |
| decomp: feat_only seed_mean 0.5 g | 66.8 [init 56.7, 76.0] [task 63.9, 69.3] | 64.4 [init 54.2, 73.9] [task 59.7, 69.6] | **yes** (value at printed precision) |
| decomp: full seed_mean 0.25 a | 69.9 [init 65.6, 73.9] [task 60.0, 80.4] | 70.2 [init 66.0, 74.3] [task 61.9, 78.9] | **yes** (value at printed precision) |
| decomp: full seed_mean 0.25 b | 60.3 [init 56.4, 64.0] [task 51.5, 70.6] | 59.2 [init 55.3, 63.0] [task 51.8, 67.2] | **yes** (value at printed precision) |
| decomp: full seed_mean 0.25 c | 70.3 [init 65.8, 74.5] [task 60.4, 80.9] | 70.7 [init 66.4, 74.9] [task 62.2, 79.5] | **yes** (value at printed precision) |
| decomp: full seed_mean 0.25 d | 65.0 [init 59.5, 69.8] [task 58.2, 73.0] | 64.5 [init 59.2, 69.2] [task 59.5, 70.3] | **yes** (value at printed precision) |
| decomp: full seed_mean 0.25 e | 77.8 [init 70.1, 85.3] [task 60.7, 90.7] | 79.5 [init 72.1, 86.2] [task 64.2, 91.4] | **yes** (value at printed precision) |
| decomp: full seed_mean 0.25 g | 60.2 [init 52.1, 68.1] [task 51.6, 67.2] | 57.7 [init 51.2, 64.7] [task 49.2, 63.7] | **yes** (value at printed precision) |
| decomp: full seed_mean 0.5 a | 82.2 [init 78.4, 85.7] [task 70.3, 90.9] | 81.8 [init 78.0, 85.4] [task 70.8, 89.7] | **yes** (value at printed precision) |
| decomp: full seed_mean 0.5 b | 74.7 [init 70.3, 78.7] [task 66.8, 82.2] | 74.0 [init 70.1, 77.7] [task 66.7, 81.1] | **yes** (value at printed precision) |
| decomp: full seed_mean 0.5 c | 82.6 [init 78.7, 86.3] [task 70.5, 91.2] | 82.2 [init 78.3, 85.9] [task 70.9, 90.2] | **yes** (value at printed precision) |
| decomp: full seed_mean 0.5 d | 77.4 [init 72.4, 82.1] [task 66.4, 86.2] | 76.5 [init 71.6, 80.8] [task 67.9, 84.1] | **yes** (value at printed precision) |
| decomp: full seed_mean 0.5 e | 88.3 [init 82.5, 93.6] [task 72.4, 96.4] | 88.4 [init 82.2, 93.8] [task 72.2, 97.0] | **yes** (value at printed precision) |
| decomp: full seed_mean 0.5 g | 66.9 [init 56.2, 76.6] [task 62.8, 71.3] | 64.7 [init 54.7, 74.5] [task 59.3, 68.4] | **yes** (value at printed precision) |
| decomp: lang_only seed_mean 0.25 a | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | no |
| decomp: lang_only seed_mean 0.25 b | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | no |
| decomp: lang_only seed_mean 0.25 c | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | no |
| decomp: lang_only seed_mean 0.25 d | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | no |
| decomp: lang_only seed_mean 0.25 e | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | no |
| decomp: lang_only seed_mean 0.25 g | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | no |
| decomp: lang_only seed_mean 0.5 a | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | no |
| decomp: lang_only seed_mean 0.5 b | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | no |
| decomp: lang_only seed_mean 0.5 c | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | no |
| decomp: lang_only seed_mean 0.5 d | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | no |
| decomp: lang_only seed_mean 0.5 e | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | no |
| decomp: lang_only seed_mean 0.5 g | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | 50.0 [init 50.0, 50.0] [task 50.0, 50.0] | no |
| decomp: safe_lstm seed_mean 0.25 a | 67.8 [init 62.9, 72.5] [task 61.4, 75.7] | 68.0 [init 63.6, 72.5] [task 61.7, 75.7] | **yes** (value at printed precision) |
| decomp: safe_lstm seed_mean 0.25 b | 57.0 [init 53.3, 60.7] [task 50.3, 65.0] | 57.8 [init 54.0, 61.5] [task 52.2, 64.7] | **yes** (value at printed precision) |
| decomp: safe_lstm seed_mean 0.25 c | 68.3 [init 63.2, 73.2] [task 61.9, 76.2] | 68.5 [init 63.9, 73.2] [task 62.1, 76.2] | **yes** (value at printed precision) |
| decomp: safe_lstm seed_mean 0.25 d | 62.4 [init 56.5, 68.2] [task 56.1, 68.3] | 61.8 [init 55.5, 67.6] [task 56.3, 66.9] | **yes** (value at printed precision) |
| decomp: safe_lstm seed_mean 0.25 e | 76.8 [init 68.6, 84.4] [task 65.2, 87.1] | 78.0 [init 70.2, 85.1] [task 66.9, 87.5] | **yes** (value at printed precision) |
| decomp: safe_lstm seed_mean 0.25 g | 60.3 [init 50.9, 68.7] [task 51.0, 67.6] | 61.8 [init 53.1, 69.7] [task 52.8, 68.8] | **yes** (value at printed precision) |
| decomp: safe_lstm seed_mean 0.5 a | 77.0 [init 72.6, 81.2] [task 67.4, 85.4] | 76.1 [init 71.5, 80.4] [task 65.7, 85.0] | **yes** (value at printed precision) |
| decomp: safe_lstm seed_mean 0.5 b | 70.9 [init 66.8, 75.1] [task 62.2, 79.8] | 69.4 [init 64.9, 73.5] [task 62.1, 76.1] | **yes** (value at printed precision) |
| decomp: safe_lstm seed_mean 0.5 c | 77.3 [init 72.8, 81.7] [task 67.7, 85.9] | 76.4 [init 71.6, 80.9] [task 65.9, 85.5] | **yes** (value at printed precision) |
| decomp: safe_lstm seed_mean 0.5 d | 70.5 [init 64.4, 76.2] [task 63.2, 77.2] | 67.1 [init 60.3, 73.5] [task 59.4, 74.4] | **yes** (value at printed precision) |
| decomp: safe_lstm seed_mean 0.5 e | 84.8 [init 78.2, 91.0] [task 71.7, 93.5] | 86.6 [init 80.5, 92.2] [task 72.1, 94.9] | **yes** (value at printed precision) |
| decomp: safe_lstm seed_mean 0.5 g | 56.4 [init 44.6, 67.0] [task 48.6, 65.1] | 58.4 [init 47.5, 68.3] [task 49.9, 68.4] | **yes** (value at printed precision) |
| decomp: safe_mlp seed_mean 0.25 a | 66.0 [init 61.8, 70.4] [task 58.7, 73.9] | 63.5 [init 58.7, 67.9] [task 57.8, 72.7] | **yes** (value at printed precision) |
| decomp: safe_mlp seed_mean 0.25 b | 59.9 [init 56.1, 63.9] [task 55.1, 65.9] | 57.3 [init 53.7, 60.9] [task 51.1, 64.5] | **yes** (value at printed precision) |
| decomp: safe_mlp seed_mean 0.25 c | 66.3 [init 61.9, 70.9] [task 58.9, 74.3] | 63.8 [init 58.9, 68.3] [task 57.9, 73.1] | **yes** (value at printed precision) |
| decomp: safe_mlp seed_mean 0.25 d | 62.4 [init 57.2, 67.5] [task 56.7, 68.4] | 59.2 [init 53.7, 64.4] [task 54.9, 64.5] | **yes** (value at printed precision) |
| decomp: safe_mlp seed_mean 0.25 e | 71.8 [init 64.2, 79.1] [task 59.9, 82.8] | 70.3 [init 61.4, 78.7] [task 57.5, 82.8] | **yes** (value at printed precision) |
| decomp: safe_mlp seed_mean 0.25 g | 63.4 [init 55.6, 70.7] [task 55.0, 70.4] | 59.4 [init 51.4, 67.3] [task 51.3, 66.9] | **yes** (value at printed precision) |
| decomp: safe_mlp seed_mean 0.5 a | 78.1 [init 73.9, 81.7] [task 64.7, 88.8] | 75.6 [init 71.5, 79.3] [task 62.8, 86.0] | **yes** (value at printed precision) |
| decomp: safe_mlp seed_mean 0.5 b | 73.4 [init 68.9, 77.6] [task 62.6, 84.7] | 70.7 [init 66.4, 75.0] [task 60.3, 80.9] | **yes** (value at printed precision) |
| decomp: safe_mlp seed_mean 0.5 c | 78.3 [init 74.1, 82.1] [task 64.7, 89.1] | 75.9 [init 71.6, 79.6] [task 62.8, 86.3] | **yes** (value at printed precision) |
| decomp: safe_mlp seed_mean 0.5 d | 73.1 [init 67.5, 78.0] [task 62.5, 82.6] | 69.5 [init 63.8, 74.7] [task 60.4, 78.8] | **yes** (value at printed precision) |
| decomp: safe_mlp seed_mean 0.5 e | 84.2 [init 77.5, 90.2] [task 66.2, 95.4] | 82.8 [init 76.4, 88.3] [task 65.0, 94.0] | **yes** (value at printed precision) |
| decomp: safe_mlp seed_mean 0.5 g | 57.7 [init 46.9, 67.8] [task 47.0, 68.9] | 60.8 [init 50.2, 70.4] [task 50.5, 73.5] | **yes** (value at printed precision) |
| decomp: stac_single deterministic 0.25 a | 71.1 [init 67.2, 74.7] [task 62.2, 80.7] | 70.9 [init 66.9, 74.5] [task 61.9, 80.6] | **yes** (value at printed precision) |
| decomp: stac_single deterministic 0.25 b | 60.5 [init 56.0, 64.8] [task 53.8, 68.5] | 60.7 [init 56.1, 65.0] [task 54.1, 68.6] | **yes** (value at printed precision) |
| decomp: stac_single deterministic 0.25 c | 71.2 [init 67.3, 74.8] [task 62.2, 80.7] | 71.0 [init 67.0, 74.6] [task 61.9, 80.6] | **yes** (value at printed precision) |
| decomp: stac_single deterministic 0.25 d | 65.0 [init 60.1, 69.5] [task 59.8, 71.1] | 64.7 [init 59.8, 69.2] [task 59.5, 70.9] | **yes** (value at printed precision) |
| decomp: stac_single deterministic 0.25 e | 80.0 [init 74.2, 86.4] [task 65.0, 92.3] | 79.9 [init 74.0, 86.2] [task 64.8, 92.2] | **yes** (value at printed precision) |
| decomp: stac_single deterministic 0.25 g | 58.1 [init 51.8, 64.6] [task 50.4, 64.1] | 58.2 [init 51.9, 64.6] [task 50.5, 64.4] | **yes** (value at printed precision) |
| decomp: stac_single deterministic 0.5 a | 84.6 [init 81.7, 87.4] [task 73.1, 93.0] | 84.3 [init 81.2, 87.1] [task 72.5, 93.0] | **yes** (value at printed precision) |
| decomp: stac_single deterministic 0.5 b | 74.7 [init 70.0, 79.3] [task 66.4, 83.2] | 75.5 [init 70.8, 80.0] [task 68.0, 83.3] | **yes** (value at printed precision) |
| decomp: stac_single deterministic 0.5 c | 84.7 [init 81.7, 87.6] [task 73.2, 93.1] | 84.3 [init 81.3, 87.2] [task 72.5, 93.1] | **yes** (value at printed precision) |
| decomp: stac_single deterministic 0.5 d | 81.0 [init 77.2, 84.3] [task 71.3, 89.3] | 80.5 [init 76.5, 84.0] [task 70.4, 89.3] | **yes** (value at printed precision) |
| decomp: stac_single deterministic 0.5 e | 89.0 [init 84.8, 93.1] [task 74.3, 97.0] | 88.9 [init 84.7, 93.0] [task 74.0, 97.0] | **yes** (value at printed precision) |
| decomp: stac_single deterministic 0.5 g | 67.8 [init 60.1, 75.2] [task 62.3, 73.4] | 68.1 [init 60.3, 75.3] [task 62.3, 73.5] | **yes** (value at printed precision) |
| decomp differences: feat_only seed_mean 0.25 b-c | -13.7 [init -19.2, -8.2] [task -19.6, -6.9] | -12.3 [init -18.1, -6.8] [task -18.4, -5.3] | **yes** (value at printed precision) |
| decomp differences: feat_only seed_mean 0.25 e-d | +11.4 [init +1.6, +21.9] [task -3.7, +22.5] | +12.9 [init +3.7, +22.3] [task -0.7, +23.1] | **yes** (value at printed precision) |
| decomp differences: feat_only seed_mean 0.25 f-b | +2.0 [init -4.4, +7.9] [task -3.0, +7.9] | +2.2 [init -4.4, +8.2] [task -3.4, +8.3] | **yes** (value at printed precision) |
| decomp differences: feat_only seed_mean 0.5 b-c | -9.1 [init -14.1, -4.2] [task -13.0, -3.2] | -8.1 [init -13.3, -3.2] [task -14.9, -0.2] | **yes** (value at printed precision) |
| decomp differences: feat_only seed_mean 0.5 e-d | +10.5 [init +3.2, +17.6] [task -0.0, +16.3] | +11.6 [init +3.8, +19.0] [task +3.1, +16.7] | **yes** (value at printed precision; task incl0 -> excl0+) |
| decomp differences: feat_only seed_mean 0.5 f-b | -5.4 [init -11.7, +0.6] [task -9.2, -0.7] | -3.9 [init -10.3, +2.2] [task -7.9, +1.4] | **yes** (value at printed precision; task excl0- -> incl0) |
| decomp differences: full seed_mean 0.25 b-c | -10.0 [init -15.4, -4.6] [task -13.6, -4.7] | -11.5 [init -16.6, -6.5] [task -16.6, -4.9] | **yes** (value at printed precision) |
| decomp differences: full seed_mean 0.25 e-d | +12.8 [init +4.1, +22.4] [task -1.0, +22.8] | +15.0 [init +6.7, +23.4] [task +2.5, +26.0] | **yes** (value at printed precision; task incl0 -> excl0+) |
| decomp differences: full seed_mean 0.25 f-b | -2.9 [init -9.1, +3.0] [task -7.2, +1.1] | +0.8 [init -5.1, +6.4] [task -4.9, +6.4] | **yes** (value at printed precision; SIGN / ORDER reverses) |
| decomp differences: full seed_mean 0.5 b-c | -7.9 [init -12.9, -2.6] [task -12.7, -1.8] | -8.2 [init -13.2, -3.4] [task -13.8, -1.7] | **yes** (value at printed precision) |
| decomp differences: full seed_mean 0.5 e-d | +10.9 [init +3.5, +18.0] [task -2.7, +17.7] | +11.9 [init +4.4, +19.3] [task -0.1, +18.4] | **yes** (value at printed precision) |
| decomp differences: full seed_mean 0.5 f-b | -5.6 [init -12.3, +0.7] [task -11.6, -0.2] | -4.0 [init -10.2, +1.7] [task -9.5, +2.2] | **yes** (value at printed precision; task excl0- -> incl0) |
| decomp differences: lang_only seed_mean 0.25 b-c | +0.0 [init +0.0, +0.0] [task +0.0, +0.0] | +0.0 [init +0.0, +0.0] [task +0.0, +0.0] | no |
| decomp differences: lang_only seed_mean 0.25 e-d | +0.0 [init +0.0, +0.0] [task +0.0, +0.0] | +0.0 [init +0.0, +0.0] [task +0.0, +0.0] | no |
| decomp differences: lang_only seed_mean 0.25 f-b | +0.0 [init +0.0, +0.0] [task +0.0, +0.0] | +0.0 [init +0.0, +0.0] [task +0.0, +0.0] | no |
| decomp differences: lang_only seed_mean 0.5 b-c | +0.0 [init +0.0, +0.0] [task +0.0, +0.0] | +0.0 [init +0.0, +0.0] [task +0.0, +0.0] | no |
| decomp differences: lang_only seed_mean 0.5 e-d | +0.0 [init +0.0, +0.0] [task +0.0, +0.0] | +0.0 [init +0.0, +0.0] [task +0.0, +0.0] | no |
| decomp differences: lang_only seed_mean 0.5 f-b | +0.0 [init +0.0, +0.0] [task +0.0, +0.0] | +0.0 [init +0.0, +0.0] [task +0.0, +0.0] | no |
| decomp differences: safe_lstm seed_mean 0.25 b-c | -11.3 [init -17.3, -5.3] [task -16.1, -6.1] | -10.7 [init -16.5, -5.2] [task -14.4, -7.0] | **yes** (value at printed precision) |
| decomp differences: safe_lstm seed_mean 0.25 e-d | +14.4 [init +4.8, +23.8] [task +0.9, +25.2] | +16.2 [init +6.6, +25.6] [task +4.6, +24.8] | **yes** (value at printed precision) |
| decomp differences: safe_lstm seed_mean 0.25 f-b | +2.5 [init -3.5, +8.3] [task -4.1, +7.8] | +0.3 [init -6.6, +7.4] [task -6.3, +5.1] | **yes** (value at printed precision) |
| decomp differences: safe_lstm seed_mean 0.5 b-c | -6.4 [init -11.9, -0.6] [task -13.1, +1.5] | -7.0 [init -12.7, -1.3] [task -13.3, +0.2] | **yes** (value at printed precision) |
| decomp differences: safe_lstm seed_mean 0.5 e-d | +14.3 [init +5.3, +23.0] [task +2.8, +19.8] | +19.6 [init +10.4, +28.6] [task +7.8, +23.4] | **yes** (value at printed precision) |
| decomp differences: safe_lstm seed_mean 0.5 f-b | -4.8 [init -12.1, +1.8] [task -9.6, +0.6] | -5.8 [init -14.3, +2.2] [task -12.7, +3.0] | **yes** (value at printed precision) |
| decomp differences: safe_mlp seed_mean 0.25 b-c | -6.4 [init -12.2, -1.0] [task -10.7, -2.3] | -6.6 [init -12.1, -0.9] [task -13.8, +1.7] | **yes** (value at printed precision; task excl0- -> incl0) |
| decomp differences: safe_mlp seed_mean 0.25 e-d | +9.4 [init +0.7, +18.1] [task -0.3, +18.3] | +11.0 [init +1.2, +20.8] [task -1.7, +20.8] | **yes** (value at printed precision) |
| decomp differences: safe_mlp seed_mean 0.25 f-b | -3.7 [init -9.8, +2.3] [task -7.5, -0.6] | -1.7 [init -7.7, +4.4] [task -8.7, +3.5] | **yes** (value at printed precision; task excl0- -> incl0) |
| decomp differences: safe_mlp seed_mean 0.5 b-c | -4.9 [init -10.3, +0.4] [task -9.9, +0.9] | -5.1 [init -10.1, +0.1] [task -10.9, +1.6] | **yes** (value at printed precision) |
| decomp differences: safe_mlp seed_mean 0.5 e-d | +11.1 [init +2.7, +19.8] [task +1.1, +17.0] | +13.3 [init +4.7, +21.8] [task +2.4, +19.0] | **yes** (value at printed precision) |
| decomp differences: safe_mlp seed_mean 0.5 f-b | -6.0 [init -12.5, -0.2] [task -10.6, -1.3] | -8.3 [init -15.1, -1.7] [task -14.7, -2.9] | **yes** (value at printed precision) |
| decomp differences: stac_single deterministic 0.25 b-c | -10.7 [init -15.9, -5.8] [task -15.8, -5.2] | -10.3 [init -15.6, -5.2] [task -15.3, -4.8] | **yes** (value at printed precision) |
| decomp differences: stac_single deterministic 0.25 e-d | +15.0 [init +7.4, +23.2] [task +3.2, +24.1] | +15.1 [init +7.5, +23.2] [task +3.5, +24.2] | **yes** (value at printed precision) |
| decomp differences: stac_single deterministic 0.25 f-b | +0.1 [init -5.0, +4.9] [task -3.1, +3.8] | -0.6 [init -5.7, +4.2] [task -3.6, +3.1] | **yes** (value at printed precision; SIGN / ORDER reverses) |
| decomp differences: stac_single deterministic 0.5 b-c | -9.9 [init -15.1, -5.1] [task -14.9, -3.7] | -8.9 [init -14.0, -4.1] [task -14.3, -2.3] | **yes** (value at printed precision) |
| decomp differences: stac_single deterministic 0.5 e-d | +8.0 [init +2.7, +13.6] [task -0.6, +12.1] | +8.4 [init +3.0, +13.9] [task -0.4, +12.9] | **yes** (value at printed precision) |
| decomp differences: stac_single deterministic 0.5 f-b | -1.7 [init -7.1, +3.4] [task -4.8, +2.1] | -3.3 [init -8.8, +1.9] [task -8.1, +1.8] | **yes** (value at printed precision) |

### B2 / Q18 learned probes minus STAC-Single on matched pairs (inside one scene)

| quantity | before | after | changed (DR1) |
|---|---|---|---|
| B2 probes − STAC-Single: q=0.25 feat_only seed_ensemble | -3.8 [init -6.9, -0.3] [task -7.0, -0.7] | -1.8 [init -5.4, +2.2] [task -5.1, +0.3] | **yes** (value at printed precision; init excl0- -> incl0; task excl0- -> incl0) |
| B2 probes − STAC-Single: q=0.25 feat_only seed_mean | -3.6 [init -6.5, -0.5] [task -7.1, -0.1] | -2.3 [init -5.7, +1.4] [task -6.1, +0.0] | **yes** (value at printed precision; init excl0- -> incl0; task excl0- -> incl0) |
| B2 probes − STAC-Single: q=0.25 full seed_ensemble | -0.7 [init -4.3, +3.2] [task -4.0, +2.7] | -1.0 [init -4.4, +2.4] [task -5.0, +2.9] | **yes** (value at printed precision) |
| B2 probes − STAC-Single: q=0.25 full seed_mean | -0.2 [init -3.5, +3.3] [task -3.2, +2.9] | -1.5 [init -4.6, +1.7] [task -3.9, +0.8] | **yes** (value at printed precision) |
| B2 probes − STAC-Single: q=0.25 lang_only seed_ensemble | -10.5 [init -14.8, -6.0] [task -18.5, -3.8] | -10.7 [init -15.0, -6.1] [task -18.6, -4.1] | **yes** (value at printed precision) |
| B2 probes − STAC-Single: q=0.25 lang_only seed_mean | -10.5 [init -14.8, -6.0] [task -18.5, -3.8] | -10.7 [init -15.0, -6.1] [task -18.6, -4.1] | **yes** (value at printed precision) |
| B2 probes − STAC-Single: q=0.25 safe_lstm seed_ensemble | -3.1 [init -7.9, +1.7] [task -6.3, -0.3] | -1.3 [init -6.1, +3.4] [task -3.8, +0.7] | **yes** (value at printed precision; task excl0- -> incl0) |
| B2 probes − STAC-Single: q=0.25 safe_lstm seed_mean | -3.5 [init -7.9, +0.9] [task -6.3, -1.0] | -2.9 [init -7.6, +1.5] [task -5.8, -0.3] | **yes** (value at printed precision) |
| B2 probes − STAC-Single: q=0.25 safe_mlp seed_ensemble | -0.9 [init -5.7, +4.1] [task -4.7, +4.0] | -4.0 [init -9.2, +1.1] [task -7.2, +1.3] | **yes** (value at printed precision) |
| B2 probes − STAC-Single: q=0.25 safe_mlp seed_mean | -0.6 [init -4.9, +4.0] [task -4.4, +3.0] | -3.4 [init -7.9, +1.1] [task -5.9, -0.1] | **yes** (value at printed precision; task incl0 -> excl0-) |
| B2 probes − STAC-Single: q=0.50 feat_only seed_ensemble | -0.1 [init -3.7, +3.4] [task -3.7, +2.6] | -1.6 [init -5.4, +2.1] [task -5.0, +1.1] | **yes** (value at printed precision) |
| B2 probes − STAC-Single: q=0.50 feat_only seed_mean | -0.4 [init -3.7, +2.7] [task -3.2, +1.9] | -0.7 [init -4.0, +2.5] [task -4.1, +2.2] | **yes** (value at printed precision) |
| B2 probes − STAC-Single: q=0.50 full seed_ensemble | +1.0 [init -2.3, +4.3] [task -1.2, +2.9] | -1.1 [init -4.8, +2.4] [task -4.6, +1.9] | **yes** (value at printed precision; SIGN / ORDER reverses) |
| B2 probes − STAC-Single: q=0.50 full seed_mean | -0.0 [init -3.0, +3.0] [task -2.2, +1.6] | -1.5 [init -4.9, +1.9] [task -4.3, +0.5] | **yes** (value at printed precision) |
| B2 probes − STAC-Single: q=0.50 lang_only seed_ensemble | -24.7 [init -29.3, -20.0] [task -33.2, -16.4] | -25.5 [init -30.0, -20.8] [task -33.3, -18.0] | **yes** (value at printed precision) |
| B2 probes − STAC-Single: q=0.50 lang_only seed_mean | -24.7 [init -29.3, -20.0] [task -33.2, -16.4] | -25.5 [init -30.0, -20.8] [task -33.3, -18.0] | **yes** (value at printed precision) |
| B2 probes − STAC-Single: q=0.50 safe_lstm seed_ensemble | -4.0 [init -9.0, +0.7] [task -8.2, +0.2] | -5.3 [init -10.5, -0.4] [task -9.1, -1.6] | **yes** (value at printed precision; init incl0 -> excl0-; task incl0 -> excl0-) |
| B2 probes − STAC-Single: q=0.50 safe_lstm seed_mean | -3.8 [init -8.2, +0.6] [task -6.4, -1.6] | -6.1 [init -10.6, -1.7] [task -9.4, -3.2] | **yes** (value at printed precision; init incl0 -> excl0-) |
| B2 probes − STAC-Single: q=0.50 safe_mlp seed_ensemble | -0.3 [init -5.0, +4.3] [task -4.6, +4.8] | -2.9 [init -8.2, +2.5] [task -8.8, +3.0] | **yes** (value at printed precision) |
| B2 probes − STAC-Single: q=0.50 safe_mlp seed_mean | -1.3 [init -5.5, +2.9] [task -5.4, +3.4] | -4.7 [init -9.5, -0.1] [task -9.6, +0.4] | **yes** (value at printed precision; init incl0 -> excl0-) |
| B2 matched-pair AUROC: q=0.25 feat_only seed_mean | 56.9 [init 52.5, 61.0] [task 49.1, 65.7] | 58.3 [init 54.0, 62.3] [task 52.1, 64.9] | **yes** (value at printed precision) |
| B2 matched-pair AUROC: q=0.25 full seed_mean | 60.3 [init 56.4, 64.0] [task 51.5, 70.6] | 59.2 [init 55.3, 63.0] [task 51.8, 67.2] | **yes** (value at printed precision) |
| B2 matched-pair AUROC: q=0.25 safe_lstm seed_mean | 57.0 [init 53.3, 60.7] [task 50.3, 65.0] | 57.8 [init 54.0, 61.5] [task 52.2, 64.7] | **yes** (value at printed precision) |
| B2 matched-pair AUROC: q=0.25 safe_mlp seed_mean | 59.9 [init 56.1, 63.9] [task 55.1, 65.9] | 57.3 [init 53.7, 60.9] [task 51.1, 64.5] | **yes** (value at printed precision) |
| B2 matched-pair AUROC: q=0.25 stac_single deterministic | 60.5 [init 56.0, 64.8] [task 53.8, 68.5] | 60.7 [init 56.1, 65.0] [task 54.1, 68.6] | **yes** (value at printed precision) |
| B2 matched-pair AUROC: q=0.50 feat_only seed_mean | 74.3 [init 69.9, 78.3] [task 66.4, 82.1] | 74.8 [init 70.4, 79.1] [task 68.2, 81.8] | **yes** (value at printed precision) |
| B2 matched-pair AUROC: q=0.50 full seed_mean | 74.7 [init 70.3, 78.7] [task 66.8, 82.2] | 74.0 [init 70.1, 77.7] [task 66.7, 81.1] | **yes** (value at printed precision) |
| B2 matched-pair AUROC: q=0.50 safe_lstm seed_mean | 70.9 [init 66.8, 75.1] [task 62.2, 79.8] | 69.4 [init 64.9, 73.5] [task 62.1, 76.1] | **yes** (value at printed precision) |
| B2 matched-pair AUROC: q=0.50 safe_mlp seed_mean | 73.4 [init 68.9, 77.6] [task 62.6, 84.7] | 70.7 [init 66.4, 75.0] [task 60.3, 80.9] | **yes** (value at printed precision) |
| B2 matched-pair AUROC: q=0.50 stac_single deterministic | 74.7 [init 70.0, 79.3] [task 66.4, 83.2] | 75.5 [init 70.8, 80.0] [task 68.0, 83.3] | **yes** (value at printed precision) |

### A14 / Table D4 decision value on own rollouts (test, seed means; % of failing-attempt time saved / successes lost)

| quantity | before | after | changed (DR1) |
|---|---|---|---|
| D4 time saved %: all40 full_global seed0 | 69.9 | 69.9 | no |
| D4 time saved %: all40 full_global seed1 | 72.2 | 69.2 | **yes** (value at printed precision) |
| D4 time saved %: all40 full_global seed2 | 69.2 | 69.6 | **yes** (value at printed precision) |
| D4 time saved %: all40 gate+feat_only_global OR timer seed0 | 75.2 | 75.1 | **yes** (value at printed precision) |
| D4 time saved %: all40 gate+feat_only_global OR timer seed1 | 73.2 | 74.9 | **yes** (value at printed precision) |
| D4 time saved %: all40 gate+feat_only_global OR timer seed2 | 74.6 | 75.5 | **yes** (value at printed precision) |
| D4 time saved %: all40 gate+full_global OR timer seed0 | 76.0 | 75.5 | **yes** (value at printed precision) |
| D4 time saved %: all40 gate+full_global OR timer seed1 | 76.8 | 75.7 | **yes** (value at printed precision) |
| D4 time saved %: all40 gate+full_global OR timer seed2 | 74.4 | 75.6 | **yes** (value at printed precision) |
| D4 time saved %: all40 gate+safe_lstm_global OR timer seed0 | 73.1 | 73.8 | **yes** (value at printed precision) |
| D4 time saved %: all40 gate+safe_lstm_global OR timer seed1 | 74.9 | 73.8 | **yes** (value at printed precision) |
| D4 time saved %: all40 gate+safe_lstm_global OR timer seed2 | 73.8 | 74.4 | **yes** (value at printed precision) |
| D4 time saved %: all40 gate+stac_cumsum_global OR timer det | 73.0 | 73.0 | no |
| D4 time saved %: all40 gate+timer det | 63.9 | 63.1 | **yes** (value at printed precision) |
| D4 time saved %: all40 hs0_logreg_global det | 36.3 | 34.3 | **yes** (value at printed precision) |
| D4 time saved %: all40 rep+gate+stac_cumsum_global OR timer det | 77.4 | 78.0 | **yes** (value at printed precision) |
| D4 time saved %: all40 rep_gate det | 65.1 | 65.6 | **yes** (value at printed precision) |
| D4 time saved %: all40 stac_cumsum_global det | 61.5 | 61.6 | **yes** (value at printed precision) |
| D4 time saved %: libero_10 full_global seed0 | 54.3 | 56.4 | **yes** (value at printed precision) |
| D4 time saved %: libero_10 full_global seed1 | 56.6 | 55.0 | **yes** (value at printed precision) |
| D4 time saved %: libero_10 full_global seed2 | 53.7 | 55.8 | **yes** (value at printed precision) |
| D4 time saved %: libero_10 gate+feat_only_global OR timer seed0 | 51.9 | 55.6 | **yes** (value at printed precision) |
| D4 time saved %: libero_10 gate+feat_only_global OR timer seed1 | 52.5 | 55.1 | **yes** (value at printed precision) |
| D4 time saved %: libero_10 gate+feat_only_global OR timer seed2 | 50.4 | 54.5 | **yes** (value at printed precision) |
| D4 time saved %: libero_10 gate+full_global OR timer seed0 | 54.3 | 56.4 | **yes** (value at printed precision) |
| D4 time saved %: libero_10 gate+full_global OR timer seed1 | 56.6 | 55.0 | **yes** (value at printed precision) |
| D4 time saved %: libero_10 gate+full_global OR timer seed2 | 53.7 | 55.8 | **yes** (value at printed precision) |
| D4 time saved %: libero_10 gate+safe_lstm_global OR timer seed0 | 55.0 | 53.3 | **yes** (value at printed precision) |
| D4 time saved %: libero_10 gate+safe_lstm_global OR timer seed1 | 56.2 | 54.1 | **yes** (value at printed precision) |
| D4 time saved %: libero_10 gate+safe_lstm_global OR timer seed2 | 53.3 | 57.0 | **yes** (value at printed precision) |
| D4 time saved %: libero_10 gate+stac_cumsum_global OR timer det | 49.5 | 50.1 | **yes** (value at printed precision) |
| D4 time saved %: libero_10 gate+timer det | 28.6 | 30.5 | **yes** (value at printed precision) |
| D4 time saved %: libero_10 hs0_logreg_global det | 18.2 | 14.1 | **yes** (value at printed precision) |
| D4 time saved %: libero_10 rep+gate+stac_cumsum_global OR timer det | 0.0 | 0.0 | no |
| D4 time saved %: libero_10 rep_gate det | 0.0 | 0.0 | no |
| D4 time saved %: libero_10 stac_cumsum_global det | 49.5 | 50.1 | **yes** (value at printed precision) |
| D4 successes lost %: all40 full_global seed0 | 10.3 | 9.9 | **yes** (value at printed precision) |
| D4 successes lost %: all40 full_global seed1 | 9.2 | 9.5 | **yes** (value at printed precision) |
| D4 successes lost %: all40 full_global seed2 | 9.2 | 8.9 | **yes** (value at printed precision) |
| D4 successes lost %: all40 gate+feat_only_global OR timer seed0 | 8.8 | 9.2 | **yes** (value at printed precision) |
| D4 successes lost %: all40 gate+feat_only_global OR timer seed1 | 8.8 | 9.1 | **yes** (value at printed precision) |
| D4 successes lost %: all40 gate+feat_only_global OR timer seed2 | 8.4 | 8.8 | **yes** (value at printed precision) |
| D4 successes lost %: all40 gate+full_global OR timer seed0 | 9.3 | 9.2 | **yes** (value at printed precision) |
| D4 successes lost %: all40 gate+full_global OR timer seed1 | 8.9 | 9.2 | **yes** (value at printed precision) |
| D4 successes lost %: all40 gate+full_global OR timer seed2 | 8.7 | 9.0 | **yes** (value at printed precision) |
| D4 successes lost %: all40 gate+safe_lstm_global OR timer seed0 | 9.5 | 9.7 | **yes** (value at printed precision) |
| D4 successes lost %: all40 gate+safe_lstm_global OR timer seed1 | 9.5 | 10.0 | **yes** (value at printed precision) |
| D4 successes lost %: all40 gate+safe_lstm_global OR timer seed2 | 9.7 | 9.4 | **yes** (value at printed precision) |
| D4 successes lost %: all40 gate+stac_cumsum_global OR timer det | 9.0 | 9.1 | **yes** (value at printed precision) |
| D4 successes lost %: all40 gate+timer det | 9.9 | 9.9 | no |
| D4 successes lost %: all40 hs0_logreg_global det | 10.0 | 9.6 | **yes** (value at printed precision) |
| D4 successes lost %: all40 rep+gate+stac_cumsum_global OR timer det | 8.8 | 9.0 | **yes** (value at printed precision) |
| D4 successes lost %: all40 rep_gate det | 7.8 | 7.7 | **yes** (value at printed precision) |
| D4 successes lost %: all40 stac_cumsum_global det | 10.0 | 10.1 | **yes** (value at printed precision) |
| D4 successes lost %: libero_10 full_global seed0 | 9.6 | 10.0 | **yes** (value at printed precision) |
| D4 successes lost %: libero_10 full_global seed1 | 9.5 | 10.0 | **yes** (value at printed precision) |
| D4 successes lost %: libero_10 full_global seed2 | 8.6 | 9.7 | **yes** (value at printed precision) |
| D4 successes lost %: libero_10 gate+feat_only_global OR timer seed0 | 8.4 | 9.3 | **yes** (value at printed precision) |
| D4 successes lost %: libero_10 gate+feat_only_global OR timer seed1 | 8.9 | 9.0 | **yes** (value at printed precision) |
| D4 successes lost %: libero_10 gate+feat_only_global OR timer seed2 | 8.4 | 9.3 | **yes** (value at printed precision) |
| D4 successes lost %: libero_10 gate+full_global OR timer seed0 | 9.6 | 10.0 | **yes** (value at printed precision) |
| D4 successes lost %: libero_10 gate+full_global OR timer seed1 | 9.5 | 10.0 | **yes** (value at printed precision) |
| D4 successes lost %: libero_10 gate+full_global OR timer seed2 | 8.6 | 9.7 | **yes** (value at printed precision) |
| D4 successes lost %: libero_10 gate+safe_lstm_global OR timer seed0 | 10.8 | 9.2 | **yes** (value at printed precision) |
| D4 successes lost %: libero_10 gate+safe_lstm_global OR timer seed1 | 11.6 | 9.0 | **yes** (value at printed precision) |
| D4 successes lost %: libero_10 gate+safe_lstm_global OR timer seed2 | 10.9 | 9.9 | **yes** (value at printed precision) |
| D4 successes lost %: libero_10 gate+stac_cumsum_global OR timer det | 7.6 | 8.1 | **yes** (value at printed precision) |
| D4 successes lost %: libero_10 gate+timer det | 7.4 | 8.7 | **yes** (value at printed precision) |
| D4 successes lost %: libero_10 hs0_logreg_global det | 9.5 | 6.7 | **yes** (value at printed precision) |
| D4 successes lost %: libero_10 rep+gate+stac_cumsum_global OR timer det | 0.0 | 0.0 | no |
| D4 successes lost %: libero_10 rep_gate det | 0.0 | 0.0 | no |
| D4 successes lost %: libero_10 stac_cumsum_global det | 7.6 | 8.1 | **yes** (value at printed precision) |
| D4 paired differences, time saved (seed mean) [group] [task]: all40 (6)-(3) | +9.1 [group +6.8, +11.4] [task +2.3, +19.2] | +9.9 [group +6.6, +13.1] [task -3.1, +25.4] | **yes** (value at printed precision; task excl0+ -> incl0) |
| D4 paired differences, time saved (seed mean) [group] [task]: all40 (R3)-(3) | +8.9 [group +5.1, +13.1] [task -5.0, +27.3] | +9.8 [group +5.9, +13.7] [task -4.3, +28.5] | **yes** (value at printed precision) |
| D4 paired differences, time saved (seed mean) [group] [task]: all40 (R6)-(6) | +4.4 [group +1.8, +7.0] [task -5.3, +16.7] | +5.0 [group +2.6, +7.6] [task -4.1, +15.5] | **yes** (value at printed precision) |
| D4 paired differences, time saved (seed mean) [group] [task]: all40 (R6)-(R3) | +4.6 [group +3.0, +6.1] [task +0.1, +8.7] | +5.1 [group +3.7, +6.6] [task +0.8, +9.1] | **yes** (value at printed precision) |
| D4 paired differences, time saved (seed mean) [group] [task]: all40 (full)-(5) | +9.0 [group +7.5, +10.5] [task +3.5, +13.3] | +8.0 [group +6.6, +9.4] [task +3.2, +12.0] | **yes** (value at printed precision) |
| D4 paired differences, time saved (seed mean) [group] [task]: all40 (full)-(feat_only) | +4.8 [group +3.7, +6.0] [task +1.3, +7.5] | +3.2 [group +2.2, +4.3] [task -0.1, +6.3] | **yes** (value at printed precision; task excl0+ -> incl0) |
| D4 paired differences, time saved (seed mean) [group] [task]: all40 (g+feat_only|T)-(6) | +1.3 [group -0.1, +2.7] [task -5.5, +7.1] | +2.2 [group +1.3, +3.1] [task +0.2, +4.6] | **yes** (value at printed precision; group incl0 -> excl0+; task incl0 -> excl0+) |
| D4 paired differences, time saved (seed mean) [group] [task]: all40 (g+full|T)-(6) | +2.8 [group +1.8, +3.7] [task -0.7, +7.1] | +2.6 [group +1.1, +4.2] [task -2.5, +9.5] | **yes** (value at printed precision) |
| D4 paired differences, time saved (seed mean) [group] [task]: all40 (g+safe_lstm|T)-(6) | +0.9 [group -0.5, +2.4] [task -2.1, +4.9] | +1.0 [group -1.0, +3.2] [task -5.0, +8.7] | **yes** (value at printed precision) |
| D4 paired differences, time saved (seed mean) [group] [task]: all40 (g+safe_mlp|T)-(6) | -2.9 [group -4.1, -1.7] [task -5.3, -1.0] | -4.9 [group -6.9, -2.8] [task -12.6, +2.6] | **yes** (value at printed precision; task excl0- -> incl0) |
| D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (6)-(3) | +20.8 [group +15.9, +25.7] [task -2.4, +41.0] | +19.5 [group +14.6, +24.4] [task -3.5, +38.9] | **yes** (value at printed precision) |
| D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (R3)-(3) | -28.6 [group -33.9, -23.5] [task -58.3, -6.3] | -30.5 [group -35.9, -25.3] [task -59.9, -8.0] | **yes** (value at printed precision) |
| D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (R6)-(6) | -49.5 [group -52.3, -46.5] [task -59.9, -38.9] | -50.1 [group -53.1, -47.2] [task -60.2, -39.8] | **yes** (value at printed precision) |
| D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (R6)-(R3) | +0.0 [group +0.0, +0.0] [task +0.0, +0.0] | +0.0 [group +0.0, +0.0] [task +0.0, +0.0] | no |
| D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (full)-(5) | +5.4 [group +3.7, +7.1] [task +1.1, +8.3] | +5.6 [group +3.8, +7.6] [task +1.4, +8.4] | **yes** (value at printed precision) |
| D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (full)-(feat_only) | +3.3 [group +2.1, +4.4] [task +2.0, +4.4] | +0.7 [group -0.8, +2.0] [task -1.4, +2.8] | **yes** (value at printed precision; group excl0+ -> incl0; task excl0+ -> incl0) |
| D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (g+feat_only|T)-(6) | +2.2 [group +0.3, +4.0] [task -1.5, +4.6] | +5.0 [group +3.1, +6.9] [task +0.8, +8.0] | **yes** (value at printed precision; task incl0 -> excl0+) |
| D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (g+full|T)-(6) | +5.4 [group +3.7, +7.1] [task +1.1, +8.3] | +5.6 [group +3.8, +7.6] [task +1.4, +8.4] | **yes** (value at printed precision) |
| D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (g+safe_lstm|T)-(6) | +5.4 [group +2.1, +8.6] [task -3.7, +11.7] | +4.7 [group +1.5, +7.8] [task -4.6, +11.1] | **yes** (value at printed precision) |
| D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (g+safe_mlp|T)-(6) | -12.2 [group -15.5, -8.8] [task -24.9, -1.3] | -10.1 [group -13.8, -6.6] [task -23.5, +1.2] | **yes** (value at printed precision; task excl0- -> incl0) |
| A14 / D4 libero_10: replicate gate alone (pooled, 500 scenes; the spec's regex pins the old counts 687 / 313) | 14.7 % of 687 successes refused, failure time saved 67.7 % (313 failures) | 14.5 % of 688 successes refused, failure time saved 67.9 % (312 failures) | **yes** (value at printed precision) |

### Table D5 / Q19 (history + monitor; rep_decision diffs, per-fold, [init] [task])

| quantity | before | after | changed (DR1) |
|---|---|---|---|
| D5 diffs saved: R2 - R0 0.05 | +13.3 [init +6.7, +20.0] [task +1.1, +23.9] | +11.8 [init +4.4, +19.8] [task +5.1, +18.7] | **yes** (value at printed precision) |
| D5 diffs saved: R2 - R0 0.1 | +20.1 [init +13.0, +27.7] [task +0.2, +37.1] | +21.3 [init +14.0, +28.9] [task +0.4, +42.8] | **yes** (value at printed precision) |
| D5 diffs saved: R3 - R1b 0.05 | +10.1 [init +5.5, +15.2] [task +5.4, +14.8] | +9.6 [init +4.8, +14.7] [task +5.5, +14.3] | **yes** (value at printed precision) |
| D5 diffs saved: R3 - R1b 0.1 | +17.2 [init +12.0, +22.2] [task +11.1, +22.0] | +20.1 [init +15.5, +24.7] [task +13.5, +28.1] | **yes** (value at printed precision) |
| D5 diffs saved: R3_P - R3 0.05 | -0.9 [init -2.5, +0.7] [task -3.2, +0.6] | +3.0 [init -0.3, +6.3] [task +1.2, +5.1] | **yes** (value at printed precision; SIGN / ORDER reverses; task incl0 -> excl0+) |
| D5 diffs saved: R3_P - R3 0.1 | +1.9 [init +0.6, +3.3] [task -1.2, +4.4] | +2.1 [init +0.1, +3.9] [task -0.9, +4.7] | **yes** (value at printed precision) |
| D5 diffs saved: R4 - R1 0.05 | +15.2 [init +10.7, +20.1] [task +10.6, +19.5] | +8.6 [init +3.7, +13.7] [task +4.4, +13.7] | **yes** (value at printed precision) |
| D5 diffs saved: R4 - R1 0.1 | +21.2 [init +17.1, +25.1] [task +17.4, +25.4] | +23.9 [init +19.8, +28.0] [task +19.9, +27.9] | **yes** (value at printed precision) |
| D5 diffs saved: R4 - R1b 0.05 | +15.2 [init +10.7, +20.1] [task +10.6, +19.5] | +8.6 [init +3.7, +13.7] [task +4.4, +13.7] | **yes** (value at printed precision) |
| D5 diffs saved: R4 - R1b 0.1 | +22.4 [init +17.6, +26.9] [task +14.4, +29.0] | +23.6 [init +19.3, +28.0] [task +15.3, +32.5] | **yes** (value at printed precision) |
| D5 diffs saved: R4_P - R4 0.05 | -1.7 [init -3.8, +0.3] [task -4.4, +0.3] | +1.5 [init +0.0, +3.2] [task -0.1, +2.5] | **yes** (value at printed precision; SIGN / ORDER reverses; init incl0 -> excl0+) |
| D5 diffs saved: R4_P - R4 0.1 | +1.5 [init +0.5, +2.6] [task -0.5, +3.1] | +1.9 [init +0.2, +3.6] [task -1.6, +5.3] | **yes** (value at printed precision) |
| D5 diffs saved, charged: R3 - R1b 0.05 | +6.2 [init +3.4, +9.3] [task +3.3, +9.1] | +5.9 [init +3.0, +8.9] [task +3.4, +8.8] | **yes** (value at printed precision) |
| D5 diffs saved, charged: R3 - R1b 0.1 | +10.6 [init +7.5, +13.6] [task +6.8, +13.7] | +12.4 [init +9.6, +15.1] [task +8.3, +17.4] | **yes** (value at printed precision) |
| D5 diffs saved, charged: R4 - R1 0.05 | +9.4 [init +6.7, +12.2] [task +6.4, +12.0] | +5.3 [init +2.3, +8.3] [task +2.7, +8.4] | **yes** (value at printed precision) |
| D5 diffs saved, charged: R4 - R1 0.1 | +13.1 [init +10.7, +15.3] [task +10.5, +15.7] | +14.8 [init +12.4, +17.0] [task +12.0, +17.3] | **yes** (value at printed precision) |
| D5 diffs saved, charged: R4 - R1b 0.05 | +9.4 [init +6.7, +12.2] [task +6.4, +12.0] | +5.3 [init +2.3, +8.3] [task +2.7, +8.4] | **yes** (value at printed precision) |
| D5 diffs saved, charged: R4 - R1b 0.1 | +13.8 [init +11.0, +16.4] [task +8.9, +18.1] | +14.6 [init +12.0, +17.1] [task +9.3, +20.1] | **yes** (value at printed precision) |

### Q21 replicate-referenced tube score minus STAC-Single (matched pairs) and decision gain

| quantity | before | after | changed (DR1) |
|---|---|---|---|
| tube − STAC: q=0.25 comb_stac+tube_all_hold | +0.6 [init -4.7, +5.8] [task -5.6, +5.2] | +0.6 [init -4.7, +5.8] [task -5.6, +5.1] | no |
| tube − STAC: q=0.25 comb_stac+tube_all_path | +0.6 [init -4.7, +5.8] [task -5.6, +5.2] | +0.6 [init -4.7, +5.8] [task -5.6, +5.1] | no |
| tube − STAC: q=0.25 tube_all_hold | +0.4 [init -6.1, +6.9] [task -8.4, +6.6] | +0.5 [init -6.1, +7.1] [task -8.2, +6.5] | **yes** (value at printed precision) |
| tube − STAC: q=0.25 tube_all_path | +0.4 [init -6.1, +6.9] [task -8.4, +6.6] | +0.5 [init -6.1, +7.1] [task -8.2, +6.5] | **yes** (value at printed precision) |
| tube − STAC: q=0.50 comb_stac+tube_all_hold | +1.6 [init -3.0, +5.8] [task -3.1, +7.5] | +0.7 [init -4.1, +5.2] [task -4.5, +7.0] | **yes** (value at printed precision) |
| tube − STAC: q=0.50 comb_stac+tube_all_path | +1.9 [init -2.6, +6.1] [task -2.7, +7.6] | +1.0 [init -3.8, +5.4] [task -4.2, +7.2] | **yes** (value at printed precision) |
| tube − STAC: q=0.50 tube_all_hold | -1.3 [init -7.1, +4.0] [task -5.8, +3.7] | -2.0 [init -8.1, +3.4] [task -6.5, +3.3] | **yes** (value at printed precision) |
| tube − STAC: q=0.50 tube_all_path | -0.9 [init -6.6, +4.6] [task -5.4, +4.1] | -1.6 [init -7.8, +3.8] [task -6.2, +3.7] | **yes** (value at printed precision) |
| tube decision: T1 - R3 | +0.9 [init -1.0, +2.9] [task -1.4, +3.9] | -0.4 [init -2.6, +1.7] [task -2.5, +2.2] | **yes** (value at printed precision; SIGN / ORDER reverses) |
| tube decision: T1 - R4 | -4.3 [init -6.2, -2.4] [task -7.0, -2.0] | -4.0 [init -5.9, -2.1] [task -7.2, -0.9] | **yes** (value at printed precision) |
| tube decision: T3 - R3 | +4.3 [init +2.7, +5.9] [task +2.3, +6.8] | +3.7 [init +2.1, +5.4] [task +1.6, +5.9] | **yes** (value at printed precision) |
| tube decision: T4 - T3 | +3.0 [init +1.6, +4.3] [task +1.1, +4.9] | +1.5 [init +0.5, +2.6] [task -0.2, +3.4] | **yes** (value at printed precision; task excl0+ -> incl0) |

### B10 event-conditioned analysis (failed grasp attempt)

| quantity | before | after | changed (DR1) |
|---|---|---|---|
| B10 A base rates (% successes with the event): failed grasp attempt | 9.9 | 9.9 | no |
| B10 A base rates (% successes with the event): failed grasp attempt; post-grasp re-closures excluded | 6.8 | 6.9 | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp feat_only 1 | 64.7 [58.5, 70.6] | 64.0 [57.6, 69.8] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp feat_only 2 | 66.9 [60.6, 73.1] | 67.4 [60.9, 73.3] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp feat_only 3 | 69.5 [63.2, 76.0] | 69.5 [62.7, 75.6] | no |
| B10 B AUROC after the event (task pairing): first_failed_grasp full 1 | 63.7 [57.0, 69.5] | 62.2 [55.9, 68.5] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp full 2 | 65.9 [59.7, 72.0] | 65.4 [59.3, 71.5] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp full 3 | 68.6 [62.4, 74.3] | 68.5 [62.7, 74.4] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp inc 1 | 62.1 [55.5, 68.5] | 62.3 [55.8, 68.5] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp inc 2 | 64.6 [58.3, 70.6] | 64.8 [58.5, 70.7] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp inc 3 | 66.2 [60.1, 72.2] | 66.0 [60.0, 72.1] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp prank 1 | 62.6 [55.2, 68.9] | 62.9 [55.7, 69.1] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp prank 2 | 62.8 [55.8, 69.1] | 63.1 [56.2, 69.5] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp prank 3 | 66.1 [59.4, 72.2] | 66.3 [59.7, 72.4] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp safe_lstm 1 | 65.4 [59.0, 71.6] | 64.7 [58.5, 70.6] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp safe_lstm 2 | 67.0 [60.9, 72.9] | 66.8 [61.1, 72.3] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp safe_lstm 3 | 68.2 [62.2, 74.3] | 68.7 [63.0, 74.5] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp safe_mlp 1 | 61.6 [55.5, 67.5] | 60.3 [54.3, 66.4] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp safe_mlp 2 | 61.9 [55.9, 67.9] | 60.8 [54.8, 66.9] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp safe_mlp 3 | 62.5 [56.4, 68.5] | 61.7 [55.7, 67.9] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp stac 1 | 64.1 [57.5, 70.1] | 64.2 [57.6, 70.3] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp stac 2 | 66.3 [60.0, 72.3] | 66.7 [60.3, 72.6] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp stac 3 | 68.9 [62.2, 75.5] | 69.0 [62.3, 75.5] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp tce 1 | 60.8 [54.3, 66.8] | 60.8 [54.3, 66.8] | no |
| B10 B AUROC after the event (task pairing): first_failed_grasp tce 2 | 65.8 [59.3, 72.4] | 66.1 [59.7, 72.6] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp tce 3 | 64.2 [57.5, 71.4] | 63.8 [57.1, 71.1] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp tce_rm 1 | 62.4 [55.4, 68.4] | 62.8 [55.8, 68.6] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp tce_rm 2 | 61.8 [55.2, 67.6] | 62.1 [55.5, 68.0] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp tce_rm 3 | 60.6 [53.5, 67.2] | 60.5 [53.5, 66.9] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp z 1 | 61.9 [54.4, 68.4] | 62.2 [54.8, 68.7] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp z 2 | 61.6 [54.3, 68.1] | 61.9 [54.7, 68.6] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp z 3 | 65.2 [58.1, 71.5] | 65.6 [58.7, 72.0] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp feat_only 1 | 59.5 [52.5, 66.3] | 59.9 [52.4, 66.8] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp feat_only 2 | 62.9 [55.7, 70.1] | 64.1 [56.7, 71.1] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp feat_only 3 | 65.6 [58.3, 73.1] | 66.1 [58.8, 73.4] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp full 1 | 56.6 [49.3, 63.8] | 55.5 [48.5, 62.7] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp full 2 | 60.8 [53.9, 68.0] | 60.4 [54.1, 67.3] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp full 3 | 64.0 [56.9, 70.8] | 64.3 [57.8, 71.0] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp inc 1 | 53.8 [45.7, 61.0] | 54.2 [46.2, 61.3] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp inc 2 | 58.7 [51.4, 65.6] | 59.0 [51.7, 65.8] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp inc 3 | 60.9 [54.1, 67.8] | 60.9 [54.1, 67.6] | no |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp prank 1 | 56.6 [48.4, 63.6] | 57.1 [48.9, 64.3] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp prank 2 | 57.3 [49.7, 64.6] | 57.9 [50.2, 65.2] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp prank 3 | 62.1 [55.0, 69.6] | 62.4 [55.3, 69.8] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp safe_lstm 1 | 61.4 [54.3, 68.7] | 61.9 [55.1, 68.7] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp safe_lstm 2 | 63.7 [56.6, 70.6] | 64.7 [58.6, 70.8] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp safe_lstm 3 | 65.1 [58.3, 72.1] | 66.9 [60.3, 73.5] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp safe_mlp 1 | 58.8 [52.2, 65.5] | 59.0 [51.8, 65.8] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp safe_mlp 2 | 59.2 [52.6, 66.0] | 59.8 [52.8, 66.5] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp safe_mlp 3 | 59.9 [53.3, 66.7] | 60.6 [53.6, 67.4] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp stac 1 | 59.7 [52.3, 66.7] | 60.1 [52.7, 67.0] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp stac 2 | 63.3 [56.3, 70.1] | 63.8 [56.7, 70.6] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp stac 3 | 66.7 [58.7, 74.7] | 66.9 [58.9, 74.8] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp tce 1 | 51.9 [44.4, 58.7] | 52.3 [44.9, 59.0] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp tce 2 | 61.4 [54.0, 68.9] | 61.9 [54.5, 69.4] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp tce 3 | 60.1 [52.0, 68.6] | 59.5 [51.6, 68.1] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp tce_rm 1 | 56.2 [48.5, 62.9] | 56.7 [48.9, 63.4] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp tce_rm 2 | 56.6 [49.0, 63.0] | 57.0 [49.4, 63.4] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp tce_rm 3 | 55.3 [47.2, 62.7] | 55.2 [46.9, 62.7] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp z 1 | 54.3 [46.0, 61.9] | 54.9 [46.7, 62.4] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp z 2 | 54.8 [46.8, 62.8] | 55.3 [47.3, 63.3] | **yes** (value at printed precision) |
| B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp z 3 | 60.3 [52.8, 67.9] | 60.9 [53.4, 68.3] | **yes** (value at printed precision) |
| B10 D timing, alarm before the event beyond chance (points): in-sample (task references; Table E) all failures with a t_event | +15.2 [+11.4, +18.9] | +14.5 [+10.9, +18.3] | **yes** (value at printed precision) |
| B10 D timing, alarm before the event beyond chance (points): in-sample (task references; Table E) grasp_fail | +16.9 [+12.0, +21.7] | +16.3 [+11.7, +21.1] | **yes** (value at printed precision) |
| B10 D timing, alarm before the event beyond chance (points): in-sample (task references; Table E) of which with >= 1 failed grasp attempt | +19.6 [+15.3, +24.0] | +18.8 [+14.4, +23.3] | **yes** (value at printed precision) |
| B10 D timing, alarm before the event beyond chance (points): test-fold (task AND test-fold references) all failures with a t_event | +10.8 [+7.1, +14.8] | +11.8 [+7.8, +16.0] | **yes** (value at printed precision) |
| B10 D timing, alarm before the event beyond chance (points): test-fold (task AND test-fold references) grasp_fail | +10.1 [+4.9, +15.3] | +12.6 [+7.3, +17.9] | **yes** (value at printed precision) |
| B10 D timing, alarm before the event beyond chance (points): test-fold (task AND test-fold references) of which with >= 1 failed grasp attempt | +14.7 [+9.8, +19.7] | +16.7 [+12.0, +21.8] | **yes** (value at printed precision) |
| B10 D timing, before event %: in-sample (task references; Table E) all failures with a t_event | 24.4 | 23.7 | **yes** (value at printed precision) |
| B10 D timing, before event %: in-sample (task references; Table E) grasp_fail | 25.5 | 24.9 | **yes** (value at printed precision) |
| B10 D timing, before event %: in-sample (task references; Table E) of which with >= 1 failed grasp attempt | 28.8 | 28.0 | **yes** (value at printed precision) |
| B10 D timing, before event %: test-fold (task AND test-fold references) all failures with a t_event | 23.7 | 25.3 | **yes** (value at printed precision) |
| B10 D timing, before event %: test-fold (task AND test-fold references) grasp_fail | 22.4 | 25.5 | **yes** (value at printed precision) |
| B10 D timing, before event %: test-fold (task AND test-fold references) of which with >= 1 failed grasp attempt | 27.5 | 30.0 | **yes** (value at printed precision) |
| B10 D timing, event to timer %: in-sample (task references; Table E) all failures with a t_event | 43.4 | 43.1 | **yes** (value at printed precision) |
| B10 D timing, event to timer %: in-sample (task references; Table E) grasp_fail | 56.0 | 56.1 | **yes** (value at printed precision) |
| B10 D timing, event to timer %: in-sample (task references; Table E) of which with >= 1 failed grasp attempt | 47.4 | 47.7 | **yes** (value at printed precision) |
| B10 D timing, event to timer %: test-fold (task AND test-fold references) all failures with a t_event | 36.8 | 36.1 | **yes** (value at printed precision) |
| B10 D timing, event to timer %: test-fold (task AND test-fold references) grasp_fail | 49.2 | 49.0 | **yes** (value at printed precision) |
| B10 D timing, event to timer %: test-fold (task AND test-fold references) of which with >= 1 failed grasp attempt | 41.9 | 41.0 | **yes** (value at printed precision) |
| B10 D timing, not before timer %: in-sample (task references; Table E) all failures with a t_event | 32.2 | 33.1 | **yes** (value at printed precision) |
| B10 D timing, not before timer %: in-sample (task references; Table E) grasp_fail | 18.5 | 18.9 | **yes** (value at printed precision) |
| B10 D timing, not before timer %: in-sample (task references; Table E) of which with >= 1 failed grasp attempt | 23.8 | 24.4 | **yes** (value at printed precision) |
| B10 D timing, not before timer %: test-fold (task AND test-fold references) all failures with a t_event | 39.6 | 38.6 | **yes** (value at printed precision) |
| B10 D timing, not before timer %: test-fold (task AND test-fold references) grasp_fail | 28.3 | 25.5 | **yes** (value at printed precision) |
| B10 D timing, not before timer %: test-fold (task AND test-fold references) of which with >= 1 failed grasp attempt | 30.6 | 29.0 | **yes** (value at printed precision) |

## 3. Registered predictions (verdict-relevant quantities)

| prediction part | rule | before | after | verdict flips |
|---|---|---|---|---|
| Q4 (a) prior within 3 points of the full probe, paper metric (seed ensemble; seed-mean value in brackets) | |diff| <= 3 | full − prior +5.2 [+3.9, +6.6] [task +3.0, +8.7] (seed means +5.0) → fails | full − prior +5.1 [+3.8, +6.5] [task +2.9, +8.6] (seed means +4.8) → fails | no |
| Q4 (b) ActProbe − STAC-Single within ±3 among same-task rollouts (seed ensemble) | |diff| <= 3 | -1.9 [-4.2, +0.5] [task -3.6, -0.5] → holds | -1.0 [-3.4, +1.6] [task -3.0, +0.7] → holds | no |
| Q13 (a) twin pairs (discordant, at risk, q025): no learned probe more than 5 above STAC-Single (seed means) | max <= +5 | STAC 61.7; best seed mean safe_mlp +2.4; best ensemble safe_mlp +6.1 → holds | STAC 61.1; best seed mean safe_mlp +0.7; best ensemble full +1.6 → holds | no |
| Q13 (b) SAFE's first call 50 ± 5: safe_mlp (seed mean, first_call) | |x - 50| <= 5 | 53.5 → holds | 53.2 → holds | no |
| Q13 (b) SAFE's first call 50 ± 5: safe_lstm (seed mean, first_call) | |x - 50| <= 5 | 55.8 → fails | 55.4 → fails | no |
| Q18 matched pairs: no learned probe more than 4 above STAC-Single at q = .25 | max <= +4 | best full -0.2 → holds | best full -1.5 → holds | no |
| Q18 (±5 at q = .50) | |max| <= 5 | best full -0.0 → holds | best feat_only -0.7 → holds | no |
| Q19 (a) replicate gate + monitor at least 10 points above the monitor (R3 − R1b, 10 %, per-fold, uncharged) | >= +10 | +17.2 [+12.0, +22.2] → holds | +20.1 [+15.5, +24.7] → holds | no |
| Q19 (a') same, charged (round 5: like-for-like) | >= +10 (reported, round 5) | +10.6 [+7.5, +13.6] → holds | +12.4 [+9.6, +15.1] → holds | no |
| Q19 (b) monitor (R1, 10 %) at least 10 points weaker in clean-history scenes | >= 10 | overall 51.5 − clean-history (k = 0) 45.4 = 6.1 → fails | overall 47.9 − clean-history (k = 0) 41.9 = 6.0 → fails | no |
| Q21 tube (tube_all_hold) at least 5 above STAC-Single at q = .25 | >= +5 | +0.4 → fails | +0.5 → fails | no |
| Q21 tube (tube_all_hold) at least 8 above STAC-Single at q = .50 | >= +8 | -1.3 → fails | -2.0 → fails | no |
| Q21 decision gain at least 5 (T3 − R3, 10 %) | >= +5 | +4.3 → fails | +3.7 → fails | no |

## DR1 flags

- A7 ActProbe(full) - STAC-Single, own rollouts all 40 tasks, seen, pooled, seed mean: 6.7 -> 6.5
- A7 ActProbe(full) - STAC-Single, own rollouts all 40 tasks, seen, same-task, seed m: -1.7 -> -1.6
- A10 STAC same-task AUROC, all same-task pairs, q=.25: 71.1 -> 70.9
- A10 STAC, inside one scene (matched pairs), q=.25: 60.5 -> 60.7
- A10 STAC, all pairs, q=.50: 84.6 -> 84.3
- A10 STAC, inside one scene, q=.50: 74.7 -> 75.5
- A10 share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.2: 38 -> 46
- A10 share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.2: 65 -> 59
- A10 share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.5: 17 -> 19
- A10 share of above-chance same-task AUROC lost inside a scene, five detectors, q=0.5: 29 -> 26
- A14 Table D4 all40: Gate + timer: time saved %: 63.9 -> 63.1
- A14 Table D4 all40: STAC-Single alone: time saved %: 61.5 -> 61.6
- A14 Table D4 all40: STAC-Single alone: realised loss %: 10.0 -> 10.1
- A14 Table D4 all40: Gate + STAC-Single OR timer: realised loss %: 9.0 -> 9.1
- A14 Table D4 all40: Replicate start gate alone: time saved %: 65.1 -> 65.6
- A14 Table D4 all40: Replicate start gate alone: realised loss %: 7.8 -> 7.7
- A14 Table D4 all40: Replicate gate, then gate + STAC OR timer: time saved %: 77.4 -> 78.0
- A14 Table D4 all40: Replicate gate, then gate + STAC OR timer: realised loss %: 8.8 -> 9.0
- A14 Table D4 all40: Start gate on first-call hidden state: time saved %: 36.3 -> 34.3
- A14 Table D4 all40: Start gate on first-call hidden state: realised loss %: 10.0 -> 9.6
- A14 Table D4 all40: ActProbe alone: time saved %: 70.4 -> 69.6
- A14 Table D4 all40: ActProbe alone: realised loss %: 9.6 -> 9.4
- A14 Table D4 all40: ActProbe alone: sd over seeds: 1.6 -> 0.3
- A14 Table D4 all40: Gate + ActProbe OR timer: time saved %: 75.7 -> 75.6
- A14 Table D4 all40: Gate + ActProbe OR timer: realised loss %: 9.0 -> 9.1
- A14 Table D4 all40: Gate + ActProbe OR timer: sd over seeds: 1.2 -> 0.1
- A14 Table D4 all40: Gate + action-only OR timer: time saved %: 74.3 -> 75.2
- A14 Table D4 all40: Gate + action-only OR timer: realised loss %: 8.7 -> 9.1
- A14 Table D4 all40: Gate + action-only OR timer: sd over seeds: 1.0 -> 0.3
- A14 Table D4 all40: Gate + SAFE-LSTM OR timer: time saved %: 73.9 -> 74.0
- A14 Table D4 all40: Gate + SAFE-LSTM OR timer: realised loss %: 9.6 -> 9.7
- A14 Table D4 all40: Gate + SAFE-LSTM OR timer: sd over seeds: 0.9 -> 0.3
- A14 Table D4 libero_10: Gate + timer: time saved %: 28.6 -> 30.5
- A14 Table D4 libero_10: Gate + timer: realised loss %: 7.4 -> 8.7
- A14 Table D4 libero_10: STAC-Single alone: time saved %: 49.5 -> 50.1
- A14 Table D4 libero_10: STAC-Single alone: realised loss %: 7.6 -> 8.1
- A14 Table D4 libero_10: Gate + STAC-Single OR timer: time saved %: 49.5 -> 50.1
- A14 Table D4 libero_10: Gate + STAC-Single OR timer: realised loss %: 7.6 -> 8.1
- A14 Table D4 libero_10: Start gate on first-call hidden state: time saved %: 18.2 -> 14.1
- A14 Table D4 libero_10: Start gate on first-call hidden state: realised loss %: 9.5 -> 6.7
- A14 Table D4 libero_10: ActProbe alone (all-40 model): time saved %: 54.9 -> 55.7
- A14 Table D4 libero_10: ActProbe alone (all-40 model): realised loss %: 9.2 -> 9.9
- A14 Table D4 libero_10: ActProbe alone (all-40 model): sd over seeds: 1.6 -> 0.7
- A14 Table D4 libero_10: Gate + ActProbe OR timer: time saved %: 54.9 -> 55.7
- A14 Table D4 libero_10: Gate + ActProbe OR timer: realised loss %: 9.2 -> 9.9
- A14 Table D4 libero_10: Gate + ActProbe OR timer: sd over seeds: 1.6 -> 0.7
- A14 Table D4 libero_10: replicate gate alone, successes refused %: 14.7 -> ValueError: regex not found
- B1 (as A10) STAC same-task AUROC, all same-task pairs, q=.25: 71.1 -> 70.9
- B1 (as A10) STAC, inside one scene (matched pairs), q=.25: 60.5 -> 60.7
- B1 (as A10) STAC, all pairs, q=.50: 84.6 -> 84.3
- B1 (as A10) STAC, inside one scene, q=.50: 74.7 -> 75.5
- B1 (as A10) share of above-chance same-task AUROC lost inside a scene, five detecto: 38 -> 46
- B1 (as A10) share of above-chance same-task AUROC lost inside a scene, five detecto: 65 -> 59
- B1 (as A10) share of above-chance same-task AUROC lost inside a scene, five detecto: 17 -> 19
- B1 (as A10) share of above-chance same-task AUROC lost inside a scene, five detecto: 29 -> 26
- B2 matched pairs, STAC-Single, q=0.25: 60.5 -> 60.7
- B2 matched pairs, STAC-Single, q=0.50: 74.7 -> 75.5
- B2 learned probes minus STAC on matched pairs: lower end: -3.6 -> -2.3
- B2 same: upper end: -0.0 -> -0.7
- B10 eventual failure vs recovery after first failed attempt, k=+1..+3, all scores, f: 61 -> 60
- B10 eventual failure vs recovery after first failed attempt, k=+1..+3, all scores, f: 70 -> 69
- B10 out of 100 failures with an event: alarmed before the event beyond chance: 11 -> 12
- B10 out of 100 failures with an event: alarmed between event and timer: 37 -> 36
- B10 out of 100 failures with an event: left to the timer: 40 -> 39
- F1 seen paper: feat_only: 82.8 -> 83.0 (value at printed precision)
- F1 seen paper: full: 87.1 -> 86.9 (value at printed precision)
- F1 seen paper: safe_lstm: 82.6 -> 83.4 (value at printed precision)
- F1 seen paper: safe_mlp: 82.9 -> 82.7 (value at printed precision)
- F1 seen same-task: feat_only: 68.3 -> 68.8 (value at printed precision)
- F1 seen same-task: full: 69.8 -> 69.9 (value at printed precision)
- F1 seen same-task: safe_lstm: 63.4 -> 64.2 (value at printed precision)
- F1 seen same-task: safe_mlp: 67.8 -> 66.5 (value at printed precision)
- F1 unseen paper: feat_only: 76.9 -> 77.9 (value at printed precision)
- F1 unseen paper: full: 69.0 -> 70.6 (value at printed precision)
- F1 unseen paper: lang_only: 48.9 -> 48.6 (value at printed precision)
- F1 unseen paper: safe_lstm: 66.5 -> 63.2 (value at printed precision)
- F1 unseen paper: safe_mlp: 68.1 -> 67.4 (value at printed precision)
- F1 unseen same-task: feat_only: 68.2 -> 68.3 (value at printed precision)
- F1 unseen same-task: full: 70.6 -> 70.8 (value at printed precision)
- F1 unseen same-task: safe_lstm: 62.2 -> 60.6 (value at printed precision)
- F1 unseen same-task: safe_mlp: 63.2 -> 62.6 (value at printed precision)
- F1 unseen same-task: stac_single: 71.7 -> 71.6 (value at printed precision)
- F1 paired seen PAPER (seed ensemble) [episode] [task]: feat_only - stac_single: +2.6 [episode +1.1, +4.0] [task -0.4, +5.5] -> +2.8 [episode +1.4, +4.3] [task -0.1, +5.6] (value at printed precision)
- F1 paired seen PAPER (seed ensemble) [episode] [task]: full - feat_only: +4.2 [episode +2.7, +5.7] [task +1.8, +7.4] -> +3.9 [episode +2.5, +5.5] [task +1.6, +7.0] (value at printed precision)
- F1 paired seen PAPER (seed ensemble) [episode] [task]: full - stac_single: +6.8 [episode +5.1, +8.4] [task +2.9, +11.2] -> +6.7 [episode +5.1, +8.4] [task +2.8, +11.2] (value at printed precision)
- F1 paired seen PAPER (seed ensemble) [episode] [task]: full - task_prior: +5.2 [episode +3.9, +6.6] [task +3.0, +8.7] -> +5.1 [episode +3.8, +6.5] [task +2.9, +8.6] (value at printed precision)
- F1 paired seen PAPER (seed ensemble) [episode] [task]: safe_lstm - stac_single: +3.0 [episode +0.7, +5.1] [task -2.1, +7.8] -> +3.7 [episode +1.4, +5.8] [task -1.4, +8.7] (value at printed precision)
- F1 paired seen PAPER (seed ensemble) [episode] [task]: safe_mlp - stac_single: +3.6 [episode +1.6, +5.5] [task -0.7, +9.0] -> +2.9 [episode +0.7, +5.0] [task -1.5, +8.1] (value at printed precision)
- F1 paired seen RUN (seed ensemble) [episode] [task]: feat_only - stac_single: -3.1 [episode -6.1, -0.4] [task -5.8, -0.5] -> -2.5 [episode -5.3, +0.4] [task -5.4, +0.2] (value at printed precision; episode excl0- -> incl0; task excl0- -> incl0)
- F1 paired seen RUN (seed ensemble) [episode] [task]: full - feat_only: +1.2 [episode -1.7, +4.4] [task -1.5, +3.7] -> +1.5 [episode -1.4, +4.6] [task -0.8, +3.9] (value at printed precision)
- F1 paired seen RUN (seed ensemble) [episode] [task]: full - stac_single: -1.9 [episode -4.2, +0.5] [task -3.6, -0.5] -> -1.0 [episode -3.4, +1.6] [task -3.0, +0.7] (value at printed precision; task excl0- -> incl0)
- F1 paired seen RUN (seed ensemble) [episode] [task]: full - task_prior: +19.6 [episode +15.5, +23.2] [task +13.5, +25.8] -> +20.5 [episode +16.5, +23.9] [task +14.9, +26.6] (value at printed precision)
- F1 paired seen RUN (seed ensemble) [episode] [task]: safe_lstm - stac_single: -7.3 [episode -12.0, -2.6] [task -12.0, -3.1] -> -6.3 [episode -10.8, -1.7] [task -11.3, -1.6] (value at printed precision)
- F1 paired seen RUN (seed ensemble) [episode] [task]: safe_mlp - stac_single: -1.7 [episode -5.6, +2.6] [task -4.7, +1.7] -> -4.1 [episode -8.3, +0.3] [task -8.9, +0.7] (value at printed precision)
- F1 paired unseen PAPER (seed ensemble) [episode] [task]: feat_only - stac_single: -2.2 [episode -4.0, -0.4] [task -7.8, +2.0] -> -1.5 [episode -3.3, +0.3] [task -6.4, +2.2] (value at printed precision; episode excl0- -> incl0)
- F1 paired unseen PAPER (seed ensemble) [episode] [task]: full - feat_only: -7.6 [episode -9.9, -5.4] [task -13.7, +0.2] -> -7.5 [episode -9.8, -5.2] [task -13.8, -0.3] (value at printed precision; task incl0 -> excl0-)
- F1 paired unseen PAPER (seed ensemble) [episode] [task]: full - stac_single: -9.8 [episode -12.1, -7.5] [task -16.4, -2.6] -> -9.1 [episode -11.2, -6.9] [task -15.8, -1.9] (value at printed precision)
- F1 paired unseen PAPER (seed ensemble) [episode] [task]: safe_lstm - stac_single: -11.8 [episode -14.7, -8.9] [task -18.6, -4.7] -> -14.3 [episode -17.3, -11.4] [task -21.3, -6.4] (value at printed precision)
- F1 paired unseen PAPER (seed ensemble) [episode] [task]: safe_mlp - stac_single: -10.6 [episode -13.3, -8.1] [task -17.7, -3.4] -> -10.5 [episode -13.1, -7.9] [task -17.7, -2.9] (value at printed precision)
- F1 paired unseen RUN (seed ensemble) [episode] [task]: feat_only - stac_single: -3.2 [episode -6.0, -0.5] [task -6.3, +0.0] -> -3.1 [episode -5.9, -0.4] [task -6.6, +0.3] (value at printed precision)
- F1 paired unseen RUN (seed ensemble) [episode] [task]: full - stac_single: -1.5 [episode -4.1, +1.0] [task -4.1, +1.2] -> -1.4 [episode -4.2, +1.2] [task -4.1, +1.5] (value at printed precision)
- F1 paired unseen RUN (seed ensemble) [episode] [task]: safe_lstm - stac_single: -8.3 [episode -12.2, -4.4] [task -13.7, -3.5] -> -10.3 [episode -14.1, -6.6] [task -15.0, -6.0] (value at printed precision)
- F1 paired unseen RUN (seed ensemble) [episode] [task]: safe_mlp - stac_single: -7.1 [episode -10.6, -3.5] [task -10.7, -3.0] -> -7.0 [episode -10.5, -3.3] [task -10.5, -3.2] (value at printed precision)
- A7 ActProbe − STAC-Single, seen, pooled, seed means: +6.67 -> +6.45 (value at printed precision)
- A7 ActProbe − STAC-Single, seen, same-task, seed means: -1.64 -> -1.67 (value at printed precision)
- twins all40 T1_atrisk: first_call feat_only ens: 50.0 -> 48.8 (value at printed precision)
- twins all40 T1_atrisk: first_call full ens: 46.1 -> 46.8 (value at printed precision)
- twins all40 T1_atrisk: first_call safe_lstm ens: 56.4 -> 55.0 (value at printed precision)
- twins all40 T1_atrisk: first_call safe_mlp ens: 52.5 -> 54.0 (value at printed precision)
- twins all40 T1_atrisk: q025 feat_only ens: 57.8 -> 59.1 (value at printed precision)
- twins all40 T1_atrisk: q025 full ens: 60.9 -> 62.7 (value at printed precision)
- twins all40 T1_atrisk: q025 safe_lstm ens: 63.9 -> 58.3 (value at printed precision)
- twins all40 T1_atrisk: q025 safe_mlp ens: 67.8 -> 62.7 (value at printed precision)
- twins all40 T1_atrisk: q025 stac_single det: 61.7 -> 61.1 (value at printed precision)
- decomp: feat_only seed_mean 0.25 a: 70.0 [init 65.4, 74.3] [task 60.8, 79.6] -> 70.1 [init 65.6, 74.2] [task 61.3, 79.1] (value at printed precision)
- decomp: feat_only seed_mean 0.25 b: 56.9 [init 52.5, 61.0] [task 49.1, 65.7] -> 58.3 [init 54.0, 62.3] [task 52.1, 64.9] (value at printed precision)
- decomp: feat_only seed_mean 0.25 c: 70.6 [init 65.8, 75.0] [task 61.3, 80.1] -> 70.7 [init 66.1, 74.9] [task 61.6, 79.8] (value at printed precision)
- decomp: feat_only seed_mean 0.25 d: 65.9 [init 60.4, 70.9] [task 59.8, 73.7] -> 65.3 [init 59.9, 70.4] [task 59.8, 72.5] (value at printed precision)
- decomp: feat_only seed_mean 0.25 e: 77.3 [init 68.6, 86.0] [task 60.4, 89.5] -> 78.2 [init 70.2, 85.8] [task 62.2, 89.8] (value at printed precision)
- decomp: feat_only seed_mean 0.5 a: 83.0 [init 79.3, 86.3] [task 70.8, 91.6] -> 82.5 [init 79.0, 85.8] [task 70.6, 91.2] (value at printed precision)
- decomp: feat_only seed_mean 0.5 b: 74.3 [init 69.9, 78.3] [task 66.4, 82.1] -> 74.8 [init 70.4, 79.1] [task 68.2, 81.8] (value at printed precision)
- decomp: feat_only seed_mean 0.5 c: 83.4 [init 79.5, 86.8] [task 71.1, 92.1] -> 82.9 [init 79.3, 86.4] [task 70.8, 91.8] (value at printed precision)
- decomp: feat_only seed_mean 0.5 d: 78.4 [init 73.6, 82.9] [task 67.9, 87.6] -> 77.4 [init 72.5, 81.8] [task 67.1, 86.2] (value at printed precision)
- decomp: feat_only seed_mean 0.5 g: 66.8 [init 56.7, 76.0] [task 63.9, 69.3] -> 64.4 [init 54.2, 73.9] [task 59.7, 69.6] (value at printed precision)
- decomp: full seed_mean 0.25 a: 69.9 [init 65.6, 73.9] [task 60.0, 80.4] -> 70.2 [init 66.0, 74.3] [task 61.9, 78.9] (value at printed precision)
- decomp: full seed_mean 0.25 b: 60.3 [init 56.4, 64.0] [task 51.5, 70.6] -> 59.2 [init 55.3, 63.0] [task 51.8, 67.2] (value at printed precision)
- decomp: full seed_mean 0.25 c: 70.3 [init 65.8, 74.5] [task 60.4, 80.9] -> 70.7 [init 66.4, 74.9] [task 62.2, 79.5] (value at printed precision)
- decomp: full seed_mean 0.25 d: 65.0 [init 59.5, 69.8] [task 58.2, 73.0] -> 64.5 [init 59.2, 69.2] [task 59.5, 70.3] (value at printed precision)
- decomp: full seed_mean 0.25 e: 77.8 [init 70.1, 85.3] [task 60.7, 90.7] -> 79.5 [init 72.1, 86.2] [task 64.2, 91.4] (value at printed precision)
- decomp: full seed_mean 0.25 g: 60.2 [init 52.1, 68.1] [task 51.6, 67.2] -> 57.7 [init 51.2, 64.7] [task 49.2, 63.7] (value at printed precision)
- decomp: full seed_mean 0.5 a: 82.2 [init 78.4, 85.7] [task 70.3, 90.9] -> 81.8 [init 78.0, 85.4] [task 70.8, 89.7] (value at printed precision)
- decomp: full seed_mean 0.5 b: 74.7 [init 70.3, 78.7] [task 66.8, 82.2] -> 74.0 [init 70.1, 77.7] [task 66.7, 81.1] (value at printed precision)
- decomp: full seed_mean 0.5 c: 82.6 [init 78.7, 86.3] [task 70.5, 91.2] -> 82.2 [init 78.3, 85.9] [task 70.9, 90.2] (value at printed precision)
- decomp: full seed_mean 0.5 d: 77.4 [init 72.4, 82.1] [task 66.4, 86.2] -> 76.5 [init 71.6, 80.8] [task 67.9, 84.1] (value at printed precision)
- decomp: full seed_mean 0.5 e: 88.3 [init 82.5, 93.6] [task 72.4, 96.4] -> 88.4 [init 82.2, 93.8] [task 72.2, 97.0] (value at printed precision)
- decomp: full seed_mean 0.5 g: 66.9 [init 56.2, 76.6] [task 62.8, 71.3] -> 64.7 [init 54.7, 74.5] [task 59.3, 68.4] (value at printed precision)
- decomp: safe_lstm seed_mean 0.25 a: 67.8 [init 62.9, 72.5] [task 61.4, 75.7] -> 68.0 [init 63.6, 72.5] [task 61.7, 75.7] (value at printed precision)
- decomp: safe_lstm seed_mean 0.25 b: 57.0 [init 53.3, 60.7] [task 50.3, 65.0] -> 57.8 [init 54.0, 61.5] [task 52.2, 64.7] (value at printed precision)
- decomp: safe_lstm seed_mean 0.25 c: 68.3 [init 63.2, 73.2] [task 61.9, 76.2] -> 68.5 [init 63.9, 73.2] [task 62.1, 76.2] (value at printed precision)
- decomp: safe_lstm seed_mean 0.25 d: 62.4 [init 56.5, 68.2] [task 56.1, 68.3] -> 61.8 [init 55.5, 67.6] [task 56.3, 66.9] (value at printed precision)
- decomp: safe_lstm seed_mean 0.25 e: 76.8 [init 68.6, 84.4] [task 65.2, 87.1] -> 78.0 [init 70.2, 85.1] [task 66.9, 87.5] (value at printed precision)
- decomp: safe_lstm seed_mean 0.25 g: 60.3 [init 50.9, 68.7] [task 51.0, 67.6] -> 61.8 [init 53.1, 69.7] [task 52.8, 68.8] (value at printed precision)
- decomp: safe_lstm seed_mean 0.5 a: 77.0 [init 72.6, 81.2] [task 67.4, 85.4] -> 76.1 [init 71.5, 80.4] [task 65.7, 85.0] (value at printed precision)
- decomp: safe_lstm seed_mean 0.5 b: 70.9 [init 66.8, 75.1] [task 62.2, 79.8] -> 69.4 [init 64.9, 73.5] [task 62.1, 76.1] (value at printed precision)
- decomp: safe_lstm seed_mean 0.5 c: 77.3 [init 72.8, 81.7] [task 67.7, 85.9] -> 76.4 [init 71.6, 80.9] [task 65.9, 85.5] (value at printed precision)
- decomp: safe_lstm seed_mean 0.5 d: 70.5 [init 64.4, 76.2] [task 63.2, 77.2] -> 67.1 [init 60.3, 73.5] [task 59.4, 74.4] (value at printed precision)
- decomp: safe_lstm seed_mean 0.5 e: 84.8 [init 78.2, 91.0] [task 71.7, 93.5] -> 86.6 [init 80.5, 92.2] [task 72.1, 94.9] (value at printed precision)
- decomp: safe_lstm seed_mean 0.5 g: 56.4 [init 44.6, 67.0] [task 48.6, 65.1] -> 58.4 [init 47.5, 68.3] [task 49.9, 68.4] (value at printed precision)
- decomp: safe_mlp seed_mean 0.25 a: 66.0 [init 61.8, 70.4] [task 58.7, 73.9] -> 63.5 [init 58.7, 67.9] [task 57.8, 72.7] (value at printed precision)
- decomp: safe_mlp seed_mean 0.25 b: 59.9 [init 56.1, 63.9] [task 55.1, 65.9] -> 57.3 [init 53.7, 60.9] [task 51.1, 64.5] (value at printed precision)
- decomp: safe_mlp seed_mean 0.25 c: 66.3 [init 61.9, 70.9] [task 58.9, 74.3] -> 63.8 [init 58.9, 68.3] [task 57.9, 73.1] (value at printed precision)
- decomp: safe_mlp seed_mean 0.25 d: 62.4 [init 57.2, 67.5] [task 56.7, 68.4] -> 59.2 [init 53.7, 64.4] [task 54.9, 64.5] (value at printed precision)
- decomp: safe_mlp seed_mean 0.25 e: 71.8 [init 64.2, 79.1] [task 59.9, 82.8] -> 70.3 [init 61.4, 78.7] [task 57.5, 82.8] (value at printed precision)
- decomp: safe_mlp seed_mean 0.25 g: 63.4 [init 55.6, 70.7] [task 55.0, 70.4] -> 59.4 [init 51.4, 67.3] [task 51.3, 66.9] (value at printed precision)
- decomp: safe_mlp seed_mean 0.5 a: 78.1 [init 73.9, 81.7] [task 64.7, 88.8] -> 75.6 [init 71.5, 79.3] [task 62.8, 86.0] (value at printed precision)
- decomp: safe_mlp seed_mean 0.5 b: 73.4 [init 68.9, 77.6] [task 62.6, 84.7] -> 70.7 [init 66.4, 75.0] [task 60.3, 80.9] (value at printed precision)
- decomp: safe_mlp seed_mean 0.5 c: 78.3 [init 74.1, 82.1] [task 64.7, 89.1] -> 75.9 [init 71.6, 79.6] [task 62.8, 86.3] (value at printed precision)
- decomp: safe_mlp seed_mean 0.5 d: 73.1 [init 67.5, 78.0] [task 62.5, 82.6] -> 69.5 [init 63.8, 74.7] [task 60.4, 78.8] (value at printed precision)
- decomp: safe_mlp seed_mean 0.5 e: 84.2 [init 77.5, 90.2] [task 66.2, 95.4] -> 82.8 [init 76.4, 88.3] [task 65.0, 94.0] (value at printed precision)
- decomp: safe_mlp seed_mean 0.5 g: 57.7 [init 46.9, 67.8] [task 47.0, 68.9] -> 60.8 [init 50.2, 70.4] [task 50.5, 73.5] (value at printed precision)
- decomp: stac_single deterministic 0.25 a: 71.1 [init 67.2, 74.7] [task 62.2, 80.7] -> 70.9 [init 66.9, 74.5] [task 61.9, 80.6] (value at printed precision)
- decomp: stac_single deterministic 0.25 b: 60.5 [init 56.0, 64.8] [task 53.8, 68.5] -> 60.7 [init 56.1, 65.0] [task 54.1, 68.6] (value at printed precision)
- decomp: stac_single deterministic 0.25 c: 71.2 [init 67.3, 74.8] [task 62.2, 80.7] -> 71.0 [init 67.0, 74.6] [task 61.9, 80.6] (value at printed precision)
- decomp: stac_single deterministic 0.25 d: 65.0 [init 60.1, 69.5] [task 59.8, 71.1] -> 64.7 [init 59.8, 69.2] [task 59.5, 70.9] (value at printed precision)
- decomp: stac_single deterministic 0.25 e: 80.0 [init 74.2, 86.4] [task 65.0, 92.3] -> 79.9 [init 74.0, 86.2] [task 64.8, 92.2] (value at printed precision)
- decomp: stac_single deterministic 0.25 g: 58.1 [init 51.8, 64.6] [task 50.4, 64.1] -> 58.2 [init 51.9, 64.6] [task 50.5, 64.4] (value at printed precision)
- decomp: stac_single deterministic 0.5 a: 84.6 [init 81.7, 87.4] [task 73.1, 93.0] -> 84.3 [init 81.2, 87.1] [task 72.5, 93.0] (value at printed precision)
- decomp: stac_single deterministic 0.5 b: 74.7 [init 70.0, 79.3] [task 66.4, 83.2] -> 75.5 [init 70.8, 80.0] [task 68.0, 83.3] (value at printed precision)
- decomp: stac_single deterministic 0.5 c: 84.7 [init 81.7, 87.6] [task 73.2, 93.1] -> 84.3 [init 81.3, 87.2] [task 72.5, 93.1] (value at printed precision)
- decomp: stac_single deterministic 0.5 d: 81.0 [init 77.2, 84.3] [task 71.3, 89.3] -> 80.5 [init 76.5, 84.0] [task 70.4, 89.3] (value at printed precision)
- decomp: stac_single deterministic 0.5 e: 89.0 [init 84.8, 93.1] [task 74.3, 97.0] -> 88.9 [init 84.7, 93.0] [task 74.0, 97.0] (value at printed precision)
- decomp: stac_single deterministic 0.5 g: 67.8 [init 60.1, 75.2] [task 62.3, 73.4] -> 68.1 [init 60.3, 75.3] [task 62.3, 73.5] (value at printed precision)
- decomp differences: feat_only seed_mean 0.25 b-c: -13.7 [init -19.2, -8.2] [task -19.6, -6.9] -> -12.3 [init -18.1, -6.8] [task -18.4, -5.3] (value at printed precision)
- decomp differences: feat_only seed_mean 0.25 e-d: +11.4 [init +1.6, +21.9] [task -3.7, +22.5] -> +12.9 [init +3.7, +22.3] [task -0.7, +23.1] (value at printed precision)
- decomp differences: feat_only seed_mean 0.25 f-b: +2.0 [init -4.4, +7.9] [task -3.0, +7.9] -> +2.2 [init -4.4, +8.2] [task -3.4, +8.3] (value at printed precision)
- decomp differences: feat_only seed_mean 0.5 b-c: -9.1 [init -14.1, -4.2] [task -13.0, -3.2] -> -8.1 [init -13.3, -3.2] [task -14.9, -0.2] (value at printed precision)
- decomp differences: feat_only seed_mean 0.5 e-d: +10.5 [init +3.2, +17.6] [task -0.0, +16.3] -> +11.6 [init +3.8, +19.0] [task +3.1, +16.7] (value at printed precision; task incl0 -> excl0+)
- decomp differences: feat_only seed_mean 0.5 f-b: -5.4 [init -11.7, +0.6] [task -9.2, -0.7] -> -3.9 [init -10.3, +2.2] [task -7.9, +1.4] (value at printed precision; task excl0- -> incl0)
- decomp differences: full seed_mean 0.25 b-c: -10.0 [init -15.4, -4.6] [task -13.6, -4.7] -> -11.5 [init -16.6, -6.5] [task -16.6, -4.9] (value at printed precision)
- decomp differences: full seed_mean 0.25 e-d: +12.8 [init +4.1, +22.4] [task -1.0, +22.8] -> +15.0 [init +6.7, +23.4] [task +2.5, +26.0] (value at printed precision; task incl0 -> excl0+)
- decomp differences: full seed_mean 0.25 f-b: -2.9 [init -9.1, +3.0] [task -7.2, +1.1] -> +0.8 [init -5.1, +6.4] [task -4.9, +6.4] (value at printed precision; SIGN / ORDER reverses)
- decomp differences: full seed_mean 0.5 b-c: -7.9 [init -12.9, -2.6] [task -12.7, -1.8] -> -8.2 [init -13.2, -3.4] [task -13.8, -1.7] (value at printed precision)
- decomp differences: full seed_mean 0.5 e-d: +10.9 [init +3.5, +18.0] [task -2.7, +17.7] -> +11.9 [init +4.4, +19.3] [task -0.1, +18.4] (value at printed precision)
- decomp differences: full seed_mean 0.5 f-b: -5.6 [init -12.3, +0.7] [task -11.6, -0.2] -> -4.0 [init -10.2, +1.7] [task -9.5, +2.2] (value at printed precision; task excl0- -> incl0)
- decomp differences: safe_lstm seed_mean 0.25 b-c: -11.3 [init -17.3, -5.3] [task -16.1, -6.1] -> -10.7 [init -16.5, -5.2] [task -14.4, -7.0] (value at printed precision)
- decomp differences: safe_lstm seed_mean 0.25 e-d: +14.4 [init +4.8, +23.8] [task +0.9, +25.2] -> +16.2 [init +6.6, +25.6] [task +4.6, +24.8] (value at printed precision)
- decomp differences: safe_lstm seed_mean 0.25 f-b: +2.5 [init -3.5, +8.3] [task -4.1, +7.8] -> +0.3 [init -6.6, +7.4] [task -6.3, +5.1] (value at printed precision)
- decomp differences: safe_lstm seed_mean 0.5 b-c: -6.4 [init -11.9, -0.6] [task -13.1, +1.5] -> -7.0 [init -12.7, -1.3] [task -13.3, +0.2] (value at printed precision)
- decomp differences: safe_lstm seed_mean 0.5 e-d: +14.3 [init +5.3, +23.0] [task +2.8, +19.8] -> +19.6 [init +10.4, +28.6] [task +7.8, +23.4] (value at printed precision)
- decomp differences: safe_lstm seed_mean 0.5 f-b: -4.8 [init -12.1, +1.8] [task -9.6, +0.6] -> -5.8 [init -14.3, +2.2] [task -12.7, +3.0] (value at printed precision)
- decomp differences: safe_mlp seed_mean 0.25 b-c: -6.4 [init -12.2, -1.0] [task -10.7, -2.3] -> -6.6 [init -12.1, -0.9] [task -13.8, +1.7] (value at printed precision; task excl0- -> incl0)
- decomp differences: safe_mlp seed_mean 0.25 e-d: +9.4 [init +0.7, +18.1] [task -0.3, +18.3] -> +11.0 [init +1.2, +20.8] [task -1.7, +20.8] (value at printed precision)
- decomp differences: safe_mlp seed_mean 0.25 f-b: -3.7 [init -9.8, +2.3] [task -7.5, -0.6] -> -1.7 [init -7.7, +4.4] [task -8.7, +3.5] (value at printed precision; task excl0- -> incl0)
- decomp differences: safe_mlp seed_mean 0.5 b-c: -4.9 [init -10.3, +0.4] [task -9.9, +0.9] -> -5.1 [init -10.1, +0.1] [task -10.9, +1.6] (value at printed precision)
- decomp differences: safe_mlp seed_mean 0.5 e-d: +11.1 [init +2.7, +19.8] [task +1.1, +17.0] -> +13.3 [init +4.7, +21.8] [task +2.4, +19.0] (value at printed precision)
- decomp differences: safe_mlp seed_mean 0.5 f-b: -6.0 [init -12.5, -0.2] [task -10.6, -1.3] -> -8.3 [init -15.1, -1.7] [task -14.7, -2.9] (value at printed precision)
- decomp differences: stac_single deterministic 0.25 b-c: -10.7 [init -15.9, -5.8] [task -15.8, -5.2] -> -10.3 [init -15.6, -5.2] [task -15.3, -4.8] (value at printed precision)
- decomp differences: stac_single deterministic 0.25 e-d: +15.0 [init +7.4, +23.2] [task +3.2, +24.1] -> +15.1 [init +7.5, +23.2] [task +3.5, +24.2] (value at printed precision)
- decomp differences: stac_single deterministic 0.25 f-b: +0.1 [init -5.0, +4.9] [task -3.1, +3.8] -> -0.6 [init -5.7, +4.2] [task -3.6, +3.1] (value at printed precision; SIGN / ORDER reverses)
- decomp differences: stac_single deterministic 0.5 b-c: -9.9 [init -15.1, -5.1] [task -14.9, -3.7] -> -8.9 [init -14.0, -4.1] [task -14.3, -2.3] (value at printed precision)
- decomp differences: stac_single deterministic 0.5 e-d: +8.0 [init +2.7, +13.6] [task -0.6, +12.1] -> +8.4 [init +3.0, +13.9] [task -0.4, +12.9] (value at printed precision)
- decomp differences: stac_single deterministic 0.5 f-b: -1.7 [init -7.1, +3.4] [task -4.8, +2.1] -> -3.3 [init -8.8, +1.9] [task -8.1, +1.8] (value at printed precision)
- B2 probes − STAC-Single: q=0.25 feat_only seed_ensemble: -3.8 [init -6.9, -0.3] [task -7.0, -0.7] -> -1.8 [init -5.4, +2.2] [task -5.1, +0.3] (value at printed precision; init excl0- -> incl0; task excl0- -> incl0)
- B2 probes − STAC-Single: q=0.25 feat_only seed_mean: -3.6 [init -6.5, -0.5] [task -7.1, -0.1] -> -2.3 [init -5.7, +1.4] [task -6.1, +0.0] (value at printed precision; init excl0- -> incl0; task excl0- -> incl0)
- B2 probes − STAC-Single: q=0.25 full seed_ensemble: -0.7 [init -4.3, +3.2] [task -4.0, +2.7] -> -1.0 [init -4.4, +2.4] [task -5.0, +2.9] (value at printed precision)
- B2 probes − STAC-Single: q=0.25 full seed_mean: -0.2 [init -3.5, +3.3] [task -3.2, +2.9] -> -1.5 [init -4.6, +1.7] [task -3.9, +0.8] (value at printed precision)
- B2 probes − STAC-Single: q=0.25 lang_only seed_ensemble: -10.5 [init -14.8, -6.0] [task -18.5, -3.8] -> -10.7 [init -15.0, -6.1] [task -18.6, -4.1] (value at printed precision)
- B2 probes − STAC-Single: q=0.25 lang_only seed_mean: -10.5 [init -14.8, -6.0] [task -18.5, -3.8] -> -10.7 [init -15.0, -6.1] [task -18.6, -4.1] (value at printed precision)
- B2 probes − STAC-Single: q=0.25 safe_lstm seed_ensemble: -3.1 [init -7.9, +1.7] [task -6.3, -0.3] -> -1.3 [init -6.1, +3.4] [task -3.8, +0.7] (value at printed precision; task excl0- -> incl0)
- B2 probes − STAC-Single: q=0.25 safe_lstm seed_mean: -3.5 [init -7.9, +0.9] [task -6.3, -1.0] -> -2.9 [init -7.6, +1.5] [task -5.8, -0.3] (value at printed precision)
- B2 probes − STAC-Single: q=0.25 safe_mlp seed_ensemble: -0.9 [init -5.7, +4.1] [task -4.7, +4.0] -> -4.0 [init -9.2, +1.1] [task -7.2, +1.3] (value at printed precision)
- B2 probes − STAC-Single: q=0.25 safe_mlp seed_mean: -0.6 [init -4.9, +4.0] [task -4.4, +3.0] -> -3.4 [init -7.9, +1.1] [task -5.9, -0.1] (value at printed precision; task incl0 -> excl0-)
- B2 probes − STAC-Single: q=0.50 feat_only seed_ensemble: -0.1 [init -3.7, +3.4] [task -3.7, +2.6] -> -1.6 [init -5.4, +2.1] [task -5.0, +1.1] (value at printed precision)
- B2 probes − STAC-Single: q=0.50 feat_only seed_mean: -0.4 [init -3.7, +2.7] [task -3.2, +1.9] -> -0.7 [init -4.0, +2.5] [task -4.1, +2.2] (value at printed precision)
- B2 probes − STAC-Single: q=0.50 full seed_ensemble: +1.0 [init -2.3, +4.3] [task -1.2, +2.9] -> -1.1 [init -4.8, +2.4] [task -4.6, +1.9] (value at printed precision; SIGN / ORDER reverses)
- B2 probes − STAC-Single: q=0.50 full seed_mean: -0.0 [init -3.0, +3.0] [task -2.2, +1.6] -> -1.5 [init -4.9, +1.9] [task -4.3, +0.5] (value at printed precision)
- B2 probes − STAC-Single: q=0.50 lang_only seed_ensemble: -24.7 [init -29.3, -20.0] [task -33.2, -16.4] -> -25.5 [init -30.0, -20.8] [task -33.3, -18.0] (value at printed precision)
- B2 probes − STAC-Single: q=0.50 lang_only seed_mean: -24.7 [init -29.3, -20.0] [task -33.2, -16.4] -> -25.5 [init -30.0, -20.8] [task -33.3, -18.0] (value at printed precision)
- B2 probes − STAC-Single: q=0.50 safe_lstm seed_ensemble: -4.0 [init -9.0, +0.7] [task -8.2, +0.2] -> -5.3 [init -10.5, -0.4] [task -9.1, -1.6] (value at printed precision; init incl0 -> excl0-; task incl0 -> excl0-)
- B2 probes − STAC-Single: q=0.50 safe_lstm seed_mean: -3.8 [init -8.2, +0.6] [task -6.4, -1.6] -> -6.1 [init -10.6, -1.7] [task -9.4, -3.2] (value at printed precision; init incl0 -> excl0-)
- B2 probes − STAC-Single: q=0.50 safe_mlp seed_ensemble: -0.3 [init -5.0, +4.3] [task -4.6, +4.8] -> -2.9 [init -8.2, +2.5] [task -8.8, +3.0] (value at printed precision)
- B2 probes − STAC-Single: q=0.50 safe_mlp seed_mean: -1.3 [init -5.5, +2.9] [task -5.4, +3.4] -> -4.7 [init -9.5, -0.1] [task -9.6, +0.4] (value at printed precision; init incl0 -> excl0-)
- B2 matched-pair AUROC: q=0.25 feat_only seed_mean: 56.9 [init 52.5, 61.0] [task 49.1, 65.7] -> 58.3 [init 54.0, 62.3] [task 52.1, 64.9] (value at printed precision)
- B2 matched-pair AUROC: q=0.25 full seed_mean: 60.3 [init 56.4, 64.0] [task 51.5, 70.6] -> 59.2 [init 55.3, 63.0] [task 51.8, 67.2] (value at printed precision)
- B2 matched-pair AUROC: q=0.25 safe_lstm seed_mean: 57.0 [init 53.3, 60.7] [task 50.3, 65.0] -> 57.8 [init 54.0, 61.5] [task 52.2, 64.7] (value at printed precision)
- B2 matched-pair AUROC: q=0.25 safe_mlp seed_mean: 59.9 [init 56.1, 63.9] [task 55.1, 65.9] -> 57.3 [init 53.7, 60.9] [task 51.1, 64.5] (value at printed precision)
- B2 matched-pair AUROC: q=0.25 stac_single deterministic: 60.5 [init 56.0, 64.8] [task 53.8, 68.5] -> 60.7 [init 56.1, 65.0] [task 54.1, 68.6] (value at printed precision)
- B2 matched-pair AUROC: q=0.50 feat_only seed_mean: 74.3 [init 69.9, 78.3] [task 66.4, 82.1] -> 74.8 [init 70.4, 79.1] [task 68.2, 81.8] (value at printed precision)
- B2 matched-pair AUROC: q=0.50 full seed_mean: 74.7 [init 70.3, 78.7] [task 66.8, 82.2] -> 74.0 [init 70.1, 77.7] [task 66.7, 81.1] (value at printed precision)
- B2 matched-pair AUROC: q=0.50 safe_lstm seed_mean: 70.9 [init 66.8, 75.1] [task 62.2, 79.8] -> 69.4 [init 64.9, 73.5] [task 62.1, 76.1] (value at printed precision)
- B2 matched-pair AUROC: q=0.50 safe_mlp seed_mean: 73.4 [init 68.9, 77.6] [task 62.6, 84.7] -> 70.7 [init 66.4, 75.0] [task 60.3, 80.9] (value at printed precision)
- B2 matched-pair AUROC: q=0.50 stac_single deterministic: 74.7 [init 70.0, 79.3] [task 66.4, 83.2] -> 75.5 [init 70.8, 80.0] [task 68.0, 83.3] (value at printed precision)
- D4 time saved %: all40 full_global seed1: 72.2 -> 69.2 (value at printed precision)
- D4 time saved %: all40 full_global seed2: 69.2 -> 69.6 (value at printed precision)
- D4 time saved %: all40 gate+feat_only_global OR timer seed0: 75.2 -> 75.1 (value at printed precision)
- D4 time saved %: all40 gate+feat_only_global OR timer seed1: 73.2 -> 74.9 (value at printed precision)
- D4 time saved %: all40 gate+feat_only_global OR timer seed2: 74.6 -> 75.5 (value at printed precision)
- D4 time saved %: all40 gate+full_global OR timer seed0: 76.0 -> 75.5 (value at printed precision)
- D4 time saved %: all40 gate+full_global OR timer seed1: 76.8 -> 75.7 (value at printed precision)
- D4 time saved %: all40 gate+full_global OR timer seed2: 74.4 -> 75.6 (value at printed precision)
- D4 time saved %: all40 gate+safe_lstm_global OR timer seed0: 73.1 -> 73.8 (value at printed precision)
- D4 time saved %: all40 gate+safe_lstm_global OR timer seed1: 74.9 -> 73.8 (value at printed precision)
- D4 time saved %: all40 gate+safe_lstm_global OR timer seed2: 73.8 -> 74.4 (value at printed precision)
- D4 time saved %: all40 gate+timer det: 63.9 -> 63.1 (value at printed precision)
- D4 time saved %: all40 hs0_logreg_global det: 36.3 -> 34.3 (value at printed precision)
- D4 time saved %: all40 rep+gate+stac_cumsum_global OR timer det: 77.4 -> 78.0 (value at printed precision)
- D4 time saved %: all40 rep_gate det: 65.1 -> 65.6 (value at printed precision)
- D4 time saved %: all40 stac_cumsum_global det: 61.5 -> 61.6 (value at printed precision)
- D4 time saved %: libero_10 full_global seed0: 54.3 -> 56.4 (value at printed precision)
- D4 time saved %: libero_10 full_global seed1: 56.6 -> 55.0 (value at printed precision)
- D4 time saved %: libero_10 full_global seed2: 53.7 -> 55.8 (value at printed precision)
- D4 time saved %: libero_10 gate+feat_only_global OR timer seed0: 51.9 -> 55.6 (value at printed precision)
- D4 time saved %: libero_10 gate+feat_only_global OR timer seed1: 52.5 -> 55.1 (value at printed precision)
- D4 time saved %: libero_10 gate+feat_only_global OR timer seed2: 50.4 -> 54.5 (value at printed precision)
- D4 time saved %: libero_10 gate+full_global OR timer seed0: 54.3 -> 56.4 (value at printed precision)
- D4 time saved %: libero_10 gate+full_global OR timer seed1: 56.6 -> 55.0 (value at printed precision)
- D4 time saved %: libero_10 gate+full_global OR timer seed2: 53.7 -> 55.8 (value at printed precision)
- D4 time saved %: libero_10 gate+safe_lstm_global OR timer seed0: 55.0 -> 53.3 (value at printed precision)
- D4 time saved %: libero_10 gate+safe_lstm_global OR timer seed1: 56.2 -> 54.1 (value at printed precision)
- D4 time saved %: libero_10 gate+safe_lstm_global OR timer seed2: 53.3 -> 57.0 (value at printed precision)
- D4 time saved %: libero_10 gate+stac_cumsum_global OR timer det: 49.5 -> 50.1 (value at printed precision)
- D4 time saved %: libero_10 gate+timer det: 28.6 -> 30.5 (value at printed precision)
- D4 time saved %: libero_10 hs0_logreg_global det: 18.2 -> 14.1 (value at printed precision)
- D4 time saved %: libero_10 stac_cumsum_global det: 49.5 -> 50.1 (value at printed precision)
- D4 successes lost %: all40 full_global seed0: 10.3 -> 9.9 (value at printed precision)
- D4 successes lost %: all40 full_global seed1: 9.2 -> 9.5 (value at printed precision)
- D4 successes lost %: all40 full_global seed2: 9.2 -> 8.9 (value at printed precision)
- D4 successes lost %: all40 gate+feat_only_global OR timer seed0: 8.8 -> 9.2 (value at printed precision)
- D4 successes lost %: all40 gate+feat_only_global OR timer seed1: 8.8 -> 9.1 (value at printed precision)
- D4 successes lost %: all40 gate+feat_only_global OR timer seed2: 8.4 -> 8.8 (value at printed precision)
- D4 successes lost %: all40 gate+full_global OR timer seed0: 9.3 -> 9.2 (value at printed precision)
- D4 successes lost %: all40 gate+full_global OR timer seed1: 8.9 -> 9.2 (value at printed precision)
- D4 successes lost %: all40 gate+full_global OR timer seed2: 8.7 -> 9.0 (value at printed precision)
- D4 successes lost %: all40 gate+safe_lstm_global OR timer seed0: 9.5 -> 9.7 (value at printed precision)
- D4 successes lost %: all40 gate+safe_lstm_global OR timer seed1: 9.5 -> 10.0 (value at printed precision)
- D4 successes lost %: all40 gate+safe_lstm_global OR timer seed2: 9.7 -> 9.4 (value at printed precision)
- D4 successes lost %: all40 gate+stac_cumsum_global OR timer det: 9.0 -> 9.1 (value at printed precision)
- D4 successes lost %: all40 hs0_logreg_global det: 10.0 -> 9.6 (value at printed precision)
- D4 successes lost %: all40 rep+gate+stac_cumsum_global OR timer det: 8.8 -> 9.0 (value at printed precision)
- D4 successes lost %: all40 rep_gate det: 7.8 -> 7.7 (value at printed precision)
- D4 successes lost %: all40 stac_cumsum_global det: 10.0 -> 10.1 (value at printed precision)
- D4 successes lost %: libero_10 full_global seed0: 9.6 -> 10.0 (value at printed precision)
- D4 successes lost %: libero_10 full_global seed1: 9.5 -> 10.0 (value at printed precision)
- D4 successes lost %: libero_10 full_global seed2: 8.6 -> 9.7 (value at printed precision)
- D4 successes lost %: libero_10 gate+feat_only_global OR timer seed0: 8.4 -> 9.3 (value at printed precision)
- D4 successes lost %: libero_10 gate+feat_only_global OR timer seed1: 8.9 -> 9.0 (value at printed precision)
- D4 successes lost %: libero_10 gate+feat_only_global OR timer seed2: 8.4 -> 9.3 (value at printed precision)
- D4 successes lost %: libero_10 gate+full_global OR timer seed0: 9.6 -> 10.0 (value at printed precision)
- D4 successes lost %: libero_10 gate+full_global OR timer seed1: 9.5 -> 10.0 (value at printed precision)
- D4 successes lost %: libero_10 gate+full_global OR timer seed2: 8.6 -> 9.7 (value at printed precision)
- D4 successes lost %: libero_10 gate+safe_lstm_global OR timer seed0: 10.8 -> 9.2 (value at printed precision)
- D4 successes lost %: libero_10 gate+safe_lstm_global OR timer seed1: 11.6 -> 9.0 (value at printed precision)
- D4 successes lost %: libero_10 gate+safe_lstm_global OR timer seed2: 10.9 -> 9.9 (value at printed precision)
- D4 successes lost %: libero_10 gate+stac_cumsum_global OR timer det: 7.6 -> 8.1 (value at printed precision)
- D4 successes lost %: libero_10 gate+timer det: 7.4 -> 8.7 (value at printed precision)
- D4 successes lost %: libero_10 hs0_logreg_global det: 9.5 -> 6.7 (value at printed precision)
- D4 successes lost %: libero_10 stac_cumsum_global det: 7.6 -> 8.1 (value at printed precision)
- D4 paired differences, time saved (seed mean) [group] [task]: all40 (6)-(3): +9.1 [group +6.8, +11.4] [task +2.3, +19.2] -> +9.9 [group +6.6, +13.1] [task -3.1, +25.4] (value at printed precision; task excl0+ -> incl0)
- D4 paired differences, time saved (seed mean) [group] [task]: all40 (R3)-(3): +8.9 [group +5.1, +13.1] [task -5.0, +27.3] -> +9.8 [group +5.9, +13.7] [task -4.3, +28.5] (value at printed precision)
- D4 paired differences, time saved (seed mean) [group] [task]: all40 (R6)-(6): +4.4 [group +1.8, +7.0] [task -5.3, +16.7] -> +5.0 [group +2.6, +7.6] [task -4.1, +15.5] (value at printed precision)
- D4 paired differences, time saved (seed mean) [group] [task]: all40 (R6)-(R3): +4.6 [group +3.0, +6.1] [task +0.1, +8.7] -> +5.1 [group +3.7, +6.6] [task +0.8, +9.1] (value at printed precision)
- D4 paired differences, time saved (seed mean) [group] [task]: all40 (full)-(5): +9.0 [group +7.5, +10.5] [task +3.5, +13.3] -> +8.0 [group +6.6, +9.4] [task +3.2, +12.0] (value at printed precision)
- D4 paired differences, time saved (seed mean) [group] [task]: all40 (full)-(feat_only): +4.8 [group +3.7, +6.0] [task +1.3, +7.5] -> +3.2 [group +2.2, +4.3] [task -0.1, +6.3] (value at printed precision; task excl0+ -> incl0)
- D4 paired differences, time saved (seed mean) [group] [task]: all40 (g+feat_only|T)-(6): +1.3 [group -0.1, +2.7] [task -5.5, +7.1] -> +2.2 [group +1.3, +3.1] [task +0.2, +4.6] (value at printed precision; group incl0 -> excl0+; task incl0 -> excl0+)
- D4 paired differences, time saved (seed mean) [group] [task]: all40 (g+full|T)-(6): +2.8 [group +1.8, +3.7] [task -0.7, +7.1] -> +2.6 [group +1.1, +4.2] [task -2.5, +9.5] (value at printed precision)
- D4 paired differences, time saved (seed mean) [group] [task]: all40 (g+safe_lstm|T)-(6): +0.9 [group -0.5, +2.4] [task -2.1, +4.9] -> +1.0 [group -1.0, +3.2] [task -5.0, +8.7] (value at printed precision)
- D4 paired differences, time saved (seed mean) [group] [task]: all40 (g+safe_mlp|T)-(6): -2.9 [group -4.1, -1.7] [task -5.3, -1.0] -> -4.9 [group -6.9, -2.8] [task -12.6, +2.6] (value at printed precision; task excl0- -> incl0)
- D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (6)-(3): +20.8 [group +15.9, +25.7] [task -2.4, +41.0] -> +19.5 [group +14.6, +24.4] [task -3.5, +38.9] (value at printed precision)
- D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (R3)-(3): -28.6 [group -33.9, -23.5] [task -58.3, -6.3] -> -30.5 [group -35.9, -25.3] [task -59.9, -8.0] (value at printed precision)
- D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (R6)-(6): -49.5 [group -52.3, -46.5] [task -59.9, -38.9] -> -50.1 [group -53.1, -47.2] [task -60.2, -39.8] (value at printed precision)
- D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (full)-(5): +5.4 [group +3.7, +7.1] [task +1.1, +8.3] -> +5.6 [group +3.8, +7.6] [task +1.4, +8.4] (value at printed precision)
- D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (full)-(feat_only): +3.3 [group +2.1, +4.4] [task +2.0, +4.4] -> +0.7 [group -0.8, +2.0] [task -1.4, +2.8] (value at printed precision; group excl0+ -> incl0; task excl0+ -> incl0)
- D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (g+feat_only|T)-(6): +2.2 [group +0.3, +4.0] [task -1.5, +4.6] -> +5.0 [group +3.1, +6.9] [task +0.8, +8.0] (value at printed precision; task incl0 -> excl0+)
- D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (g+full|T)-(6): +5.4 [group +3.7, +7.1] [task +1.1, +8.3] -> +5.6 [group +3.8, +7.6] [task +1.4, +8.4] (value at printed precision)
- D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (g+safe_lstm|T)-(6): +5.4 [group +2.1, +8.6] [task -3.7, +11.7] -> +4.7 [group +1.5, +7.8] [task -4.6, +11.1] (value at printed precision)
- D4 paired differences, time saved (seed mean) [group] [task]: libero_10 (g+safe_mlp|T)-(6): -12.2 [group -15.5, -8.8] [task -24.9, -1.3] -> -10.1 [group -13.8, -6.6] [task -23.5, +1.2] (value at printed precision; task excl0- -> incl0)
- A14 / D4 libero_10: replicate gate alone (pooled, 500 scenes; the spec's regex pins the old counts 687 / 313): 14.7 % of 687 successes refused, failure time saved 67.7 % (313 failures) -> 14.5 % of 688 successes refused, failure time saved 67.9 % (312 failures) (value at printed precision)
- D5 diffs saved: R2 - R0 0.05: +13.3 [init +6.7, +20.0] [task +1.1, +23.9] -> +11.8 [init +4.4, +19.8] [task +5.1, +18.7] (value at printed precision)
- D5 diffs saved: R2 - R0 0.1: +20.1 [init +13.0, +27.7] [task +0.2, +37.1] -> +21.3 [init +14.0, +28.9] [task +0.4, +42.8] (value at printed precision)
- D5 diffs saved: R3 - R1b 0.05: +10.1 [init +5.5, +15.2] [task +5.4, +14.8] -> +9.6 [init +4.8, +14.7] [task +5.5, +14.3] (value at printed precision)
- D5 diffs saved: R3 - R1b 0.1: +17.2 [init +12.0, +22.2] [task +11.1, +22.0] -> +20.1 [init +15.5, +24.7] [task +13.5, +28.1] (value at printed precision)
- D5 diffs saved: R3_P - R3 0.05: -0.9 [init -2.5, +0.7] [task -3.2, +0.6] -> +3.0 [init -0.3, +6.3] [task +1.2, +5.1] (value at printed precision; SIGN / ORDER reverses; task incl0 -> excl0+)
- D5 diffs saved: R3_P - R3 0.1: +1.9 [init +0.6, +3.3] [task -1.2, +4.4] -> +2.1 [init +0.1, +3.9] [task -0.9, +4.7] (value at printed precision)
- D5 diffs saved: R4 - R1 0.05: +15.2 [init +10.7, +20.1] [task +10.6, +19.5] -> +8.6 [init +3.7, +13.7] [task +4.4, +13.7] (value at printed precision)
- D5 diffs saved: R4 - R1 0.1: +21.2 [init +17.1, +25.1] [task +17.4, +25.4] -> +23.9 [init +19.8, +28.0] [task +19.9, +27.9] (value at printed precision)
- D5 diffs saved: R4 - R1b 0.05: +15.2 [init +10.7, +20.1] [task +10.6, +19.5] -> +8.6 [init +3.7, +13.7] [task +4.4, +13.7] (value at printed precision)
- D5 diffs saved: R4 - R1b 0.1: +22.4 [init +17.6, +26.9] [task +14.4, +29.0] -> +23.6 [init +19.3, +28.0] [task +15.3, +32.5] (value at printed precision)
- D5 diffs saved: R4_P - R4 0.05: -1.7 [init -3.8, +0.3] [task -4.4, +0.3] -> +1.5 [init +0.0, +3.2] [task -0.1, +2.5] (value at printed precision; SIGN / ORDER reverses; init incl0 -> excl0+)
- D5 diffs saved: R4_P - R4 0.1: +1.5 [init +0.5, +2.6] [task -0.5, +3.1] -> +1.9 [init +0.2, +3.6] [task -1.6, +5.3] (value at printed precision)
- D5 diffs saved, charged: R3 - R1b 0.05: +6.2 [init +3.4, +9.3] [task +3.3, +9.1] -> +5.9 [init +3.0, +8.9] [task +3.4, +8.8] (value at printed precision)
- D5 diffs saved, charged: R3 - R1b 0.1: +10.6 [init +7.5, +13.6] [task +6.8, +13.7] -> +12.4 [init +9.6, +15.1] [task +8.3, +17.4] (value at printed precision)
- D5 diffs saved, charged: R4 - R1 0.05: +9.4 [init +6.7, +12.2] [task +6.4, +12.0] -> +5.3 [init +2.3, +8.3] [task +2.7, +8.4] (value at printed precision)
- D5 diffs saved, charged: R4 - R1 0.1: +13.1 [init +10.7, +15.3] [task +10.5, +15.7] -> +14.8 [init +12.4, +17.0] [task +12.0, +17.3] (value at printed precision)
- D5 diffs saved, charged: R4 - R1b 0.05: +9.4 [init +6.7, +12.2] [task +6.4, +12.0] -> +5.3 [init +2.3, +8.3] [task +2.7, +8.4] (value at printed precision)
- D5 diffs saved, charged: R4 - R1b 0.1: +13.8 [init +11.0, +16.4] [task +8.9, +18.1] -> +14.6 [init +12.0, +17.1] [task +9.3, +20.1] (value at printed precision)
- tube − STAC: q=0.25 tube_all_hold: +0.4 [init -6.1, +6.9] [task -8.4, +6.6] -> +0.5 [init -6.1, +7.1] [task -8.2, +6.5] (value at printed precision)
- tube − STAC: q=0.25 tube_all_path: +0.4 [init -6.1, +6.9] [task -8.4, +6.6] -> +0.5 [init -6.1, +7.1] [task -8.2, +6.5] (value at printed precision)
- tube − STAC: q=0.50 comb_stac+tube_all_hold: +1.6 [init -3.0, +5.8] [task -3.1, +7.5] -> +0.7 [init -4.1, +5.2] [task -4.5, +7.0] (value at printed precision)
- tube − STAC: q=0.50 comb_stac+tube_all_path: +1.9 [init -2.6, +6.1] [task -2.7, +7.6] -> +1.0 [init -3.8, +5.4] [task -4.2, +7.2] (value at printed precision)
- tube − STAC: q=0.50 tube_all_hold: -1.3 [init -7.1, +4.0] [task -5.8, +3.7] -> -2.0 [init -8.1, +3.4] [task -6.5, +3.3] (value at printed precision)
- tube − STAC: q=0.50 tube_all_path: -0.9 [init -6.6, +4.6] [task -5.4, +4.1] -> -1.6 [init -7.8, +3.8] [task -6.2, +3.7] (value at printed precision)
- tube decision: T1 - R3: +0.9 [init -1.0, +2.9] [task -1.4, +3.9] -> -0.4 [init -2.6, +1.7] [task -2.5, +2.2] (value at printed precision; SIGN / ORDER reverses)
- tube decision: T1 - R4: -4.3 [init -6.2, -2.4] [task -7.0, -2.0] -> -4.0 [init -5.9, -2.1] [task -7.2, -0.9] (value at printed precision)
- tube decision: T3 - R3: +4.3 [init +2.7, +5.9] [task +2.3, +6.8] -> +3.7 [init +2.1, +5.4] [task +1.6, +5.9] (value at printed precision)
- tube decision: T4 - T3: +3.0 [init +1.6, +4.3] [task +1.1, +4.9] -> +1.5 [init +0.5, +2.6] [task -0.2, +3.4] (value at printed precision; task excl0+ -> incl0)
- B10 A base rates (% successes with the event): failed grasp attempt; post-grasp re-closures excluded: 6.8 -> 6.9 (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp feat_only 1: 64.7 [58.5, 70.6] -> 64.0 [57.6, 69.8] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp feat_only 2: 66.9 [60.6, 73.1] -> 67.4 [60.9, 73.3] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp full 1: 63.7 [57.0, 69.5] -> 62.2 [55.9, 68.5] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp full 2: 65.9 [59.7, 72.0] -> 65.4 [59.3, 71.5] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp full 3: 68.6 [62.4, 74.3] -> 68.5 [62.7, 74.4] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp inc 1: 62.1 [55.5, 68.5] -> 62.3 [55.8, 68.5] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp inc 2: 64.6 [58.3, 70.6] -> 64.8 [58.5, 70.7] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp inc 3: 66.2 [60.1, 72.2] -> 66.0 [60.0, 72.1] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp prank 1: 62.6 [55.2, 68.9] -> 62.9 [55.7, 69.1] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp prank 2: 62.8 [55.8, 69.1] -> 63.1 [56.2, 69.5] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp prank 3: 66.1 [59.4, 72.2] -> 66.3 [59.7, 72.4] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp safe_lstm 1: 65.4 [59.0, 71.6] -> 64.7 [58.5, 70.6] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp safe_lstm 2: 67.0 [60.9, 72.9] -> 66.8 [61.1, 72.3] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp safe_lstm 3: 68.2 [62.2, 74.3] -> 68.7 [63.0, 74.5] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp safe_mlp 1: 61.6 [55.5, 67.5] -> 60.3 [54.3, 66.4] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp safe_mlp 2: 61.9 [55.9, 67.9] -> 60.8 [54.8, 66.9] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp safe_mlp 3: 62.5 [56.4, 68.5] -> 61.7 [55.7, 67.9] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp stac 1: 64.1 [57.5, 70.1] -> 64.2 [57.6, 70.3] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp stac 2: 66.3 [60.0, 72.3] -> 66.7 [60.3, 72.6] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp stac 3: 68.9 [62.2, 75.5] -> 69.0 [62.3, 75.5] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp tce 2: 65.8 [59.3, 72.4] -> 66.1 [59.7, 72.6] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp tce 3: 64.2 [57.5, 71.4] -> 63.8 [57.1, 71.1] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp tce_rm 1: 62.4 [55.4, 68.4] -> 62.8 [55.8, 68.6] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp tce_rm 2: 61.8 [55.2, 67.6] -> 62.1 [55.5, 68.0] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp tce_rm 3: 60.6 [53.5, 67.2] -> 60.5 [53.5, 66.9] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp z 1: 61.9 [54.4, 68.4] -> 62.2 [54.8, 68.7] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp z 2: 61.6 [54.3, 68.1] -> 61.9 [54.7, 68.6] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp z 3: 65.2 [58.1, 71.5] -> 65.6 [58.7, 72.0] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp feat_only 1: 59.5 [52.5, 66.3] -> 59.9 [52.4, 66.8] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp feat_only 2: 62.9 [55.7, 70.1] -> 64.1 [56.7, 71.1] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp feat_only 3: 65.6 [58.3, 73.1] -> 66.1 [58.8, 73.4] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp full 1: 56.6 [49.3, 63.8] -> 55.5 [48.5, 62.7] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp full 2: 60.8 [53.9, 68.0] -> 60.4 [54.1, 67.3] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp full 3: 64.0 [56.9, 70.8] -> 64.3 [57.8, 71.0] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp inc 1: 53.8 [45.7, 61.0] -> 54.2 [46.2, 61.3] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp inc 2: 58.7 [51.4, 65.6] -> 59.0 [51.7, 65.8] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp prank 1: 56.6 [48.4, 63.6] -> 57.1 [48.9, 64.3] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp prank 2: 57.3 [49.7, 64.6] -> 57.9 [50.2, 65.2] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp prank 3: 62.1 [55.0, 69.6] -> 62.4 [55.3, 69.8] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp safe_lstm 1: 61.4 [54.3, 68.7] -> 61.9 [55.1, 68.7] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp safe_lstm 2: 63.7 [56.6, 70.6] -> 64.7 [58.6, 70.8] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp safe_lstm 3: 65.1 [58.3, 72.1] -> 66.9 [60.3, 73.5] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp safe_mlp 1: 58.8 [52.2, 65.5] -> 59.0 [51.8, 65.8] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp safe_mlp 2: 59.2 [52.6, 66.0] -> 59.8 [52.8, 66.5] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp safe_mlp 3: 59.9 [53.3, 66.7] -> 60.6 [53.6, 67.4] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp stac 1: 59.7 [52.3, 66.7] -> 60.1 [52.7, 67.0] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp stac 2: 63.3 [56.3, 70.1] -> 63.8 [56.7, 70.6] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp stac 3: 66.7 [58.7, 74.7] -> 66.9 [58.9, 74.8] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp tce 1: 51.9 [44.4, 58.7] -> 52.3 [44.9, 59.0] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp tce 2: 61.4 [54.0, 68.9] -> 61.9 [54.5, 69.4] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp tce 3: 60.1 [52.0, 68.6] -> 59.5 [51.6, 68.1] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp tce_rm 1: 56.2 [48.5, 62.9] -> 56.7 [48.9, 63.4] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp tce_rm 2: 56.6 [49.0, 63.0] -> 57.0 [49.4, 63.4] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp tce_rm 3: 55.3 [47.2, 62.7] -> 55.2 [46.9, 62.7] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp z 1: 54.3 [46.0, 61.9] -> 54.9 [46.7, 62.4] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp z 2: 54.8 [46.8, 62.8] -> 55.3 [47.3, 63.3] (value at printed precision)
- B10 B AUROC after the event (task pairing): first_failed_grasp_excl_post_grasp z 3: 60.3 [52.8, 67.9] -> 60.9 [53.4, 68.3] (value at printed precision)
- B10 D timing, alarm before the event beyond chance (points): in-sample (task references; Table E) all failures with a t_event: +15.2 [+11.4, +18.9] -> +14.5 [+10.9, +18.3] (value at printed precision)
- B10 D timing, alarm before the event beyond chance (points): in-sample (task references; Table E) grasp_fail: +16.9 [+12.0, +21.7] -> +16.3 [+11.7, +21.1] (value at printed precision)
- B10 D timing, alarm before the event beyond chance (points): in-sample (task references; Table E) of which with >= 1 failed grasp attempt: +19.6 [+15.3, +24.0] -> +18.8 [+14.4, +23.3] (value at printed precision)
- B10 D timing, alarm before the event beyond chance (points): test-fold (task AND test-fold references) all failures with a t_event: +10.8 [+7.1, +14.8] -> +11.8 [+7.8, +16.0] (value at printed precision)
- B10 D timing, alarm before the event beyond chance (points): test-fold (task AND test-fold references) grasp_fail: +10.1 [+4.9, +15.3] -> +12.6 [+7.3, +17.9] (value at printed precision)
- B10 D timing, alarm before the event beyond chance (points): test-fold (task AND test-fold references) of which with >= 1 failed grasp attempt: +14.7 [+9.8, +19.7] -> +16.7 [+12.0, +21.8] (value at printed precision)
- B10 D timing, before event %: in-sample (task references; Table E) all failures with a t_event: 24.4 -> 23.7 (value at printed precision)
- B10 D timing, before event %: in-sample (task references; Table E) grasp_fail: 25.5 -> 24.9 (value at printed precision)
- B10 D timing, before event %: in-sample (task references; Table E) of which with >= 1 failed grasp attempt: 28.8 -> 28.0 (value at printed precision)
- B10 D timing, before event %: test-fold (task AND test-fold references) all failures with a t_event: 23.7 -> 25.3 (value at printed precision)
- B10 D timing, before event %: test-fold (task AND test-fold references) grasp_fail: 22.4 -> 25.5 (value at printed precision)
- B10 D timing, before event %: test-fold (task AND test-fold references) of which with >= 1 failed grasp attempt: 27.5 -> 30.0 (value at printed precision)
- B10 D timing, event to timer %: in-sample (task references; Table E) all failures with a t_event: 43.4 -> 43.1 (value at printed precision)
- B10 D timing, event to timer %: in-sample (task references; Table E) grasp_fail: 56.0 -> 56.1 (value at printed precision)
- B10 D timing, event to timer %: in-sample (task references; Table E) of which with >= 1 failed grasp attempt: 47.4 -> 47.7 (value at printed precision)
- B10 D timing, event to timer %: test-fold (task AND test-fold references) all failures with a t_event: 36.8 -> 36.1 (value at printed precision)
- B10 D timing, event to timer %: test-fold (task AND test-fold references) grasp_fail: 49.2 -> 49.0 (value at printed precision)
- B10 D timing, event to timer %: test-fold (task AND test-fold references) of which with >= 1 failed grasp attempt: 41.9 -> 41.0 (value at printed precision)
- B10 D timing, not before timer %: in-sample (task references; Table E) all failures with a t_event: 32.2 -> 33.1 (value at printed precision)
- B10 D timing, not before timer %: in-sample (task references; Table E) grasp_fail: 18.5 -> 18.9 (value at printed precision)
- B10 D timing, not before timer %: in-sample (task references; Table E) of which with >= 1 failed grasp attempt: 23.8 -> 24.4 (value at printed precision)
- B10 D timing, not before timer %: test-fold (task AND test-fold references) all failures with a t_event: 39.6 -> 38.6 (value at printed precision)
- B10 D timing, not before timer %: test-fold (task AND test-fold references) grasp_fail: 28.3 -> 25.5 (value at printed precision)
- B10 D timing, not before timer %: test-fold (task AND test-fold references) of which with >= 1 failed grasp attempt: 30.6 -> 29.0 (value at printed precision)
