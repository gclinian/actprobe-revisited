# Headline numbers that `effect.md` must report before and after the GPU-0 re-run

Lead, 2026-11-19 23:41. One row per number that an abstract or a contribution of the two drafts states. "Before" is the value
in `paper_before_gpu0_rerun/` (source files in `results_before_gpu0_rerun/`). "Rests on" names the GPU-0 item of
`inventory.md` that makes the number provisional; "none" = no GPU-0 input known (to be confirmed by the job
inventory). The "after" column is filled in `effect.md` when the item has been re-run and the analysis rebuilt;
beyond this list, `effect.md` gets a generic comparison of every table file of the rebuilt result directories
with its snapshot.

## Paper A (audit)
| ID | Where | Quantity | Before | Source | Rests on |
|---|---|---|---|---|---|
| A1 | abstract | share of cross-task pairs behind the seen-task metric | 84–97 % | released data | none (property of the data) |
| A2 | abstract, Table A | lookup table within … points of ActProbe in four of five settings; probe above it in two | 3.6; +3 and +7 | `results/audit_CV` | J2 (336 of 624 runs) |
| A3 | abstract, Table B | ActProbe, same-task still-running AUROC | 58–70 | `results/audit_CV` | J2 |
| A4 | abstract, Table B/T2 | ActProbe − STAC-Single: same-task, nine cells (ahead / behind; mean; mean without OpenVLA); pooled lead | 3 / 6; −0.0; −3.6; +9.2 | `results/audit_CV`, `results/review_tables` | J2 |
| A5 | abstract, Section 6 | hidden-state probe − STAC on π0.5: pooled / same-task (single-stage); multi-stage | +13.1 / −0.1; −1.2 / −6.5 | `results/audit_HS` | J5 (device to verify) |
| A6 | abstract, Section 6.1 | SAFE's own rollouts: lookup table; SAFE-LSTM; lead pooled / same-task | 84.6; 92.7; 9.0 / 1.0 | `results/safe_own` | none (CPU) |
| A7 | abstract, Table F1 | own rollouts: ActProbe − STAC pooled / same-task (seed means) | +6.7 / −1.7 | `results/own/audit` | campaign 1 (1,900 of 4,000) + J7 |
| A8 | abstract, Section 5.3 | successes of the hardest third of tasks stopped; single hardest task; unseen false alarms | 40–61 %; 92–100 %; up to 2× nominal | `results/audit_CV` alarms | J2 |
| A9 | abstract, Table D | task gate + timer: time saved at lost successes; detector's increment at equal loss | 26–61 % at 7–11 %; 0–10 points | `results/opvalue` | J2 (scores) |
| A10 | abstract, Table F7 | STAC same-task AUROC: all pairs → inside a scene, q = .25 and .50; share lost over five detectors | 71.1 → 60.5; 84.6 → 74.7; 38–65 % / 17–29 % | `results/rep_decomp` | campaigns 1, 2 + probes |
| A11 | abstract, Section 8.2 | composed detector: pooled score rebuilt; false-alarm spread seen / unseen | +1.4; 31.3 → 15.8; 29.6 → 20.8 | experiment E results | J2 / J6 |
| A12 | Section 4 | Table-1 reproduction (7 of 9 cells) | as in Table of Section 4 | `results/table1*` | none for the CPU runs; J3 for the CUDA port |
| A13 | Section 7.1 | SmolVLA failures; success against published per suite | 722 of 4,000; within 3 points on LIBERO-10 | campaign 1 | campaign 1 |
| A14 | Table D4 | own rollouts, decision value: gate + timer, monitor, twin gate | as in Table D4 | `results/opvalue_own` | campaign 1 + J7 |

## Paper B (replicated scenes)
| ID | Where | Quantity | Before | Source | Rests on |
|---|---|---|---|---|---|
| B1 | abstract (i), Table F7 | as A10; failures of always-fail / mixed scenes; successes of risky vs safe scenes | 80 / 65; 58–68 | `results/rep_decomp` | campaigns 1, 2 |
| B2 | abstract (i), Table F4 | matched pairs, STAC-Single, q = .25 / .50; learned probes minus STAC | 60.5 / 74.7; −3.6 … 0.0 | `results/rep`, `results/rep_probes` | campaigns 1, 2 + probes |
| B3 | abstract (ii), Section 5 | within-scene outcome correlation; replicate reference m = 1 … 4 | 0.48; 74–85 | `results/rep` | campaigns 1, 2 |
| B4 | abstract (ii), Section 9 | correlation with the original scene at 0 / 0.1 / 1 / 3 / 10 mm; reference from a scene 3–10 mm away; scene predictors | 0.46 / 0.45 / 0.36 / 0.22 / 0.18; 59–62; 55–61 | `results/perturb`, `results/pre` | campaign 4 (0, 0.1 mm all; 10 mm half), campaign 1 |
| B5 | abstract (ii), Section 9 | same-noise outcome flips: 0.1 mm; image noise; new seed | 15 %; 17 %; 18.4–18.5 % | `results/perturb`, `results/sensor` | campaigns 4, 1, 2 (campaign 7 itself is GPU 1) |
| B6 | abstract (ii), Section 9 | image noise: failure rate difference; correlation | −0.2 points; 0.45 | `results/sensor` | comparison side: campaigns 1, 2 |
| B7 | abstract (iii), Table F5 | within-scene correlation π0.5 / π0 checkpoint; SmolVLA × π0.5 scene difficulty | 0.21 / 0.12; 0.04 | `results/rep_pi05`, `results/rep_pi0` | campaign 6 (1,070 of 1,500), campaign 3b (1,073 of 1,500) |
| B8 | abstract (iii), Section 10 | re-planning every 5 steps: failure rate difference; correlation | +1.6 points; 0.47 | `results/replan` | comparison side: campaigns 1, 2 |
| B9 | Section 10 | π0.5 success rate; π0 checkpoint success rate and its diagnosis (LeRobot's own evaluation) | 91.3 %; 42 %; 36 / 100, 45 / 100 | campaign 6; campaign 3b; `results/pi0_diag` | campaign 6; campaign 3b; J8 |
| B10 | abstract (iv), Section 7 | failed grasp attempt in successes; failure vs recovery after it; same failures vs all successes; before anomaly / between / timer | 7–10 %; 61–70 (52–67); 85–92; 11 / 37 / 40 of 100 | `results/own/event_conditioned.md`, `results/own` | campaign 1 + J7 |
| B11 | abstract (v), Table D5 | history + monitor against monitor alone; gate under 3 mm displacement | +11 points; no better | `results/rep` (A6), `results/review_controls` | campaigns 1, 2, 4 |
| B12 | Section 9, round 6 | displaced-scene replicates (Q27) | pending (campaign 8 running) | `results/perturb_rep` | campaign 4 (3 mm level is GPU 1), campaigns 1, 2 |

## Registered predictions whose verdicts are re-examined after the rebuild
Q4, Q10–Q27 (17 decided so far, 11 failed in at least one part). A verdict that changes is reported in
`effect.md` and in the round report that registered it; the registered text of a prediction is not edited.
