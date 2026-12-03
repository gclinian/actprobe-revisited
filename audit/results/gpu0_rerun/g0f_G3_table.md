# G3: readings of Q4-Q21, Q23, Q25, Q26 before and after the rebuild from the valid sets

[exp-G0F], 2026-11-21 14:15. Registered text (predictions.tsv, G3): "After the rebuild from the valid sets:
within-scene outcome correlation of the exact replicates in 0.45-0.51 (0.479 before); STAC-Single on matched pairs at
q = .25 in 58.5-62.5 (60.5 before); same-task minus within-scene AUROC of STAC-Single still negative with an interval
excluding zero (-10.7 [-15.9, -5.8] before); no verdict of Q4-Q21, Q23, Q25, Q26 changes. Refuted if any of these
fails."

How the table was made:
- Each part is read mechanically as inside / outside its registered threshold on the point estimate, before and after.
  "same" / "different" compares the two readings; I add no verdict words.
- before = `results_before_gpu0_rerun/` (GPU-0 and GPU-1 episodes mixed) or the predictions.tsv outcome column.
- after = the rebuilt `results/` files named in each row.
- Values marked "(S-C2)", "(S-D)", "(S-C3)" were extracted from the rebuilt files by the headline scripts of those stages
  (`headline_S-C2.md` §3, `headline_S-D.md`, `headline_S-C3.md`). Every other value was read by me from the files named.
- All ids Q4-Q26 exist in predictions.tsv; none is missing. Q22 and Q24 are not in G3's list.

## Readings that differ

- **Registered forms of every part: none differ.** On the registered quantity and form, every mechanically readable part
  reads the same before and after.
- **Two non-registered secondary forms read differently** (reported here because they are printed next to the
  registered numbers):
  - **Q13 (a), seed-ensemble form.** Best learned probe minus STAC-Single on the twin pairs: ensemble +6.1 before
    (above +5) and +1.6 after (below +5). The registered reading is on seed means: +2.4 before, +0.7 after, inside both
    times. The outcome column quotes the ensemble as "+6.1 inside the interval".
  - **Q15 (b), task-centred Pearson form.** 0.172 before (above 0.15), 0.141 after (below 0.15). The registered form,
    Spearman, is 0.208 before and 0.187 after, inside both times.
- **Not mechanical:** Q6 (qualitative wording). Its numbers are in the table.

## The three explicit G3 quantities (SmolVLA exact replicates, campaigns 1 + 2 valid sets; unchanged by S-F)

| quantity | registered | before | after | source (after) | reading |
|---|---|---|---|---|---|
| within-scene outcome correlation (pooled pairwise ICC) | 0.45-0.51 | 0.479 [0.415, 0.529] | 0.479 [0.414, 0.529] | `results/rep/A1_icc.csv` (task = pooled) | inside / inside: same |
| STAC-Single matched pairs, q = .25 | 58.5-62.5 | 60.5 [56.0, 64.8] (1,190 pairs) | 60.7 [56.1, 65.0] (1,190 pairs) | `results/rep/A4_matched_pairs.csv` (stac_single, q=0.25, ALL) | inside / inside: same |
| same-task minus within-scene, STAC-Single q = .25 ((b) - (c)) | negative, interval excluding 0 | -10.7 [-15.9, -5.8] | -10.3 [init -15.6, -5.2] [task -15.3, -4.8] | `results/rep_decomp/decomp_smolvla.csv` (stac_single, deterministic, q 0.25, b-c) | negative, excludes 0 / same |

## Per prediction

| id | hypothesis (short) | data it rests on | part: registered threshold | before | after (file) | reading before / after |
|---|---|---|---|---|---|---|
| Q4 | the audit replicates on own rollouts | own rollouts, campaign 1 (valid set) + J7 probes retrained on GPU 1 | (a) full probe minus prior within 3 points (paper metric) | +5.2 | +5.1 (S-C2; `results/own/audit/`) | outside / outside: same |
| | | | (b) ActProbe minus STAC-Single within ±3 (same-task) | -1.9 | -1.0 (S-C2) | inside / inside: same |
| Q5 | the scene fixes part of the outcome | own rollouts, campaign 1 twins (seeds 0 / 1), valid set | twin outcome correlation 0.1-0.4 | 0.411 | 0.420 [0.355, 0.468] (`results/own/repeatability.md`, row all) | outside / outside: same |
| Q6 | failures recognised after the anomaly, not before | own rollouts, campaign 1 + J7 probes | qualitative ("recognised only after the event"; "at chance before it") | grasp failures: median alarm - event +0.5 s; misplacement 70 % not before the timer; pre-event excess over chance (STAC-Single, >= 1 call / >= 2 s) +10.8 / +7.0 pp | +0.5 s; 72 %; +11.8 / +6.9 pp (`results/own/failure_types_probes.md`, stac_single rows and line 13) | not mechanical |
| Q7 | accounting model | released data: J2 / J5 trainings (all 1,148 re-run trainings bit-identical, `results/gpu0_rerun/jobs_effect.csv`: 1,148 of 1,148 `scores_bit_identical`) | composed detectors within 2 points of the model, 20 of 20 cells | 20 of 20 (max 1.9, mean 0.8) | `results/accounting/model.csv`, `model.md` byte-identical to the snapshot; same inputs | inside / inside: same (identical inputs) |
| Q8 | run-level evidence with the initial state controlled | own rollouts, campaign 1 twins | STAC-Single on discordant twin pairs at risk, q = .25: 64-74 | 61.7 (256 pairs) | 61.1 (252 pairs) (`results/own/twins.csv`, all40, stac_single, q025, T1_atrisk) | outside / outside: same |
| Q9 | scores read the scene | own rollouts, campaign 1 twins | successes from initial states that can fail score higher: 55-65 | 55.4 | 55.2 (`results/own/twins.csv`, T3) | inside / inside: same |
| Q10 | replicates predict outcomes | own rollouts, campaigns 1 + 2 (LIBERO-10) | replicate reference, five other seeds: 78-86 | 84.8 (four others 84.6) | 84.8 (four others 84.6) (`results/rep/A2_reference_auroc.csv`, E_m5 / E_m4) | inside / inside: same |
| Q11 | the scene's share | campaigns 1 + 2 | within-task correlation among exact replicates 0.35-0.50 | 0.479 | 0.479 (`results/rep/A1_icc.csv`) | inside / inside: same |
| Q12 | matched pairs | campaigns 1 + 2 | (a) STAC-Single q = .25: 58-66 | 60.5 | 60.7 (`results/rep/A4_matched_pairs.csv`) | inside / inside: same |
| | | | (b) misplacements not above 55 | 59.6 | 59.6 (same file, fail_type misplace) | outside / outside: same |
| Q13 | learned probes on twin pairs | campaign 1 twins + J7 probes | (a) no learned probe more than 5 above STAC-Single (seed means) | +2.4 (STAC 61.7) | +0.7 (STAC 61.1) (S-C2; `results/own/twins.csv`) | inside / inside: same |
| | | | (a') seed-ensemble form | +6.1 | +1.6 (S-C2) | outside / inside: **different** (non-registered form) |
| | | | (b) SAFE first call 50 ± 5: SAFE-MLP | 53.5 | 53.2 (S-C2) | inside / inside: same |
| | | | (b) SAFE-LSTM | 55.8 | 55.4 (S-C2) | outside / outside: same |
| Q14 | pre-execution predictor | campaign 1 (all suites) + campaigns 1 + 2 replicates | (a) at least 62 on held-out scenes | 60.7 (M6 55.3) | 60.7 (M6 54.7) (S-D; `results/pre`) | outside / outside: same |
| | | | (b) more than 10 below the replicate reference | 13.3-24.0 below | 13.3-24.0 below (S-D; `results/rep`, `results/pre`) | inside / inside: same |
| Q15 | second policy (π0 checkpoint) | π0 campaign 3b valid set (S-F) | (a) within-scene correlation >= 0.25 | 0.124 | 0.110 (`results/rep_pi0/campaign_A1_icc.csv`) | outside / outside: same |
| | | | (b) SmolVLA x π0 Spearman > 0.15 | 0.208 | 0.187 (`results/rep_pi0/campaign_P2_correlation.csv`) | inside / inside: same |
| | | | (b') task-centred Pearson form | 0.172 | 0.141 (same file) | inside / outside: **different** (non-registered form) |
| Q16 | SAFE's own data | SAFE's released rollouts, CPU only (`results/safe_own`), no GPU-0 input | (a) lookup >= 80 % of SAFE's above-chance score; (b) SAFE same-task within 5 of STAC-Single | 80 % and 86 %; LSTM +1.0, MLP -9.4 | not rebuilt (not affected) | same (unchanged input) |
| Q17 | scene perturbation | campaign 4 (valid set) + campaigns 1 / 2 | (a) other-noise minus exact within 0.08 at 0.1 mm | -0.043 | -0.054 (S-D; `results/perturb`) | inside / inside: same |
| | | | (a) same at 1 mm | -0.133 | -0.139 (S-D) | outside / outside: same |
| | | | (a) 0.25-0.40 at 10 mm | 0.178 | 0.175 (S-D) | outside / outside: same |
| | | | (b) same noise, 0.1 mm: 4-12 % of scenes change | 15.2 % | 15.8 % (S-D) | outside / outside: same |
| Q18 | learned probes inside a scene | campaigns 1 + 2 + J7 probes | no learned probe more than 4 above STAC-Single at q = .25 | -0.2 | -1.5 (S-C2; `results/rep_probes`) | inside / inside: same |
| | | | ±5 at q = .50 | -0.0 | -0.7 (S-C2) | inside / inside: same |
| Q19 | scene history plus monitor | campaigns 1 + 2 + probes | (a) gate + monitor >= 10 above the monitor (uncharged) | +17.2 | +20.1 (S-C2; `results/rep_decision`) | inside / inside: same |
| | | | (a, charged, round 5) | +10.6 | +12.4 (S-C2) | inside / inside: same |
| | | | (b) monitor >= 10 points weaker in clean-history scenes | 6.1 | 6.0 (S-C2) | outside / outside: same |
| Q20 | predictor learning curve | campaign 1 + replicates | (a) gain < 3 points from 20 to 40 scenes | +3.3 | +3.5 (S-D; `results/pre_curve`) | outside / outside: same |
| | | | (b) many scenes beat many replicates (8 x 5 minus 40 x 1 < 0) | -3.8 | -3.8 (S-D) | inside / inside: same |
| Q21 | replicate-referenced tube score | campaigns 1 + 2 + decision | (a) >= +5 above STAC-Single at q = .25 | +0.4 | +0.5 (S-C2; `results/rep_tube`) | outside / outside: same |
| | | | (a) >= +8 at q = .50 | -1.3 | -2.0 (S-C2) | outside / outside: same |
| | | | (c) decision gain >= 5 | +4.3 | +3.7 (S-C2) | outside / outside: same |
| Q23 | re-planning interval not the cause | campaign 5 (all GPU 1) vs campaigns 1 / 2 | failure-rate change < 8 points | +1.6 | +1.7 (S-D; `results/replan`) | inside / inside: same |
| | | | within-scene correlation 0.35-0.50 | 0.474 | 0.474 (S-D) | inside / inside: same |
| | | | correlation across intervals >= 0.35 (same / different noise seed) | 0.409 / 0.393 | 0.405 / 0.393 (S-D) | inside / inside: same |
| Q25 | tuned hidden-state probe does not beat STAC-Single inside a scene | campaigns 1 + 2, SAFE-MLP sweep (CPU) | not more than 3 above STAC-Single on matched pairs (q = .25 / .50) | -1.0 / +2.0 | -2.0 / -0.0 (S-C3; `results/rep_probes_sweep/test_results.csv`) | inside / inside: same |
| Q26 | scene's failure probability survives sensor noise | campaign 7 (all GPU 1) vs campaigns 1 / 2 | (a) 12-22 % of scenes change | 16.9 % | 16.9 % (S-D; `results/sensor`) | inside / inside: same |
| | | | (b) noisy correlation >= 0.40; with clean rollouts >= 0.40 | 0.452; 0.460 | 0.452; 0.459 (S-D) | inside / inside: same |
| | | | (c) failure-rate change < 4 points | -0.2 | -0.1 (S-D) | inside / inside: same |

## Summary

- **21 predictions:**
  - Q7 rests on released-data trainings (bit-identical re-runs).
  - Q16 rests on SAFE's released rollouts (CPU, not affected).
  - The other 19 rest on own rollouts or probes trained on them: SmolVLA campaigns 1, 2, 4, 5, 7 and π0 campaign 3b
    (Q15).
- **Mechanical parts:**
  - 39 registered parts (Q16 counted as one, unchanged input) plus the three explicit G3 quantities: all read the
    same before and after.
  - 2 non-registered secondary forms read differently: Q13 (a') ensemble and Q15 (b') Pearson.
  - Q6 is not mechanical.
