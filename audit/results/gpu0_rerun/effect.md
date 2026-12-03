# Effect of the GPU-0 re-run on the results — COMPLETE (2026-11-21 14:17; sections written as each stage finished, 2026-11-20 to 2026-11-21)

**Everything that ran on GPU 0 and that a result uses has been re-run on GPU 1 (`RERUNS_DONE`, 2026-11-21 13:50)
and every analysis rebuilt from valid data (last stage S-F, π0, 14:08; §5). The drafts' last π0 markers were resolved at
14:26 (`drafts_patchlist_SF.md`).** Rule for "changed": DR1 in `predictions.tsv` (a number is changed if it differs at the precision
printed in the draft; a claim is changed if a registered verdict flips, an interval statement moves between
excluding and including zero, or the order of two named detectors or conditions reverses). "Before" = the state
in `results_before_gpu0_rerun/` and `paper_before_gpu0_rerun/`. IDs refer to `headline_numbers.md`.

## 1. What the re-run itself shows (GPU-0 original against GPU-1 re-run of the same key)

| Item | Re-run | Identical | Different | Note |
|---|---|---|---|---|
| Cross-validation trainings of the audit (J2) | 336 of 336 | 336 bit-identical (scores, weights, selected epoch) | 0 | metrics summary rebuilt from the valid tree equals the original in all 6,000 rows |
| Audit trainings on the paper's partitions (J1) | 58 of 58 | 58 bit-identical | 0 | includes the sanity cell |
| Hidden-state probes on released π0.5 hidden states (J5) | 137 of 137 | 137 bit-identical | 0 | |
| Experiment B: instruction embedding + 90 trainings (J4) | 91 of 91 | 91 bit-identical | 0 | the embedding whose device was not recorded reproduces exactly |
| Table-1 CUDA port (J3; device never recorded) | 28 of 28 | 28 bit-identical | 0 | |
| Evidence models (J6) | 498 of 498 (finished 23:04) | 498 bit-identical | 0 | `results/runlevel` rebuilt: identical to the snapshot except a wall-time column |
| SmolVLA campaign 1 (all four suites) | 1,900 of 1,900 | 1,799 episodes identical in every action chunk; every scene identical | outcome differs in 8 (0.4 %, [0.2, 0.8]): 4 successes became failures, 4 failures successes | failure rate of the re-run keys 19.4 % → 19.4 % (paired difference +0.0 [−0.3, +0.3]) |
| SmolVLA campaign 2 | 1,030 of 1,030 | 971 episodes identical in every chunk; every scene identical | outcome differs in 4 (0.4 %, [0.2, 1.0]) | failure rate 30.1 % → 30.1 % |
| SmolVLA campaign 4 (displacement levels; complete 2026-11-21 01:19) | 1,252 of 1,252 | 1,189 episodes identical in every action chunk; every scene identical | outcome differs in 5 (0.4 %, [0.2, 0.9]): 2 at 0 mm, 3 at 0.1 mm, in two tasks | failure rate over the 2,500 keys 29.64 % → 29.60 %; per level 29.2 / 28.8 / 29.2 / 28.6 / 32.4 % → 29.2 / 28.6 / 29.2 / 28.6 / 32.4 % (0, 0.1, 1, 3, 10 mm) |
| SmolVLA validation sets (23 units) | 23 of 23 (2026-11-21 01:34) | — | — | compared in rebuild stage S-D (step D07) |
| π0.5 campaign 6 (complete 2026-11-21 03:13; valid set 1,500 keys) | 1,070 of 1,070 (903 new + 166 from the GPU check of 2026-11-19 + 1 crash re-run) | every scene identical; none of the first 166 bit-identical | outcome differs in 76 of 1,069 (7.1 %, [5.7, 8.8]; one key had only a crash record): 43 of 986 successes now fail, 33 of 83 failures now succeed | reference on a healthy card: 1 of 48 successes and 1 of 48 failures changed (a balanced sample, not one rate); failure rate 8.7 % → 9.4 % [8.0, 11.0]; π0.5 is far less reproducible than SmolVLA (0.41 %) |

Two GPU-1 runs of the same SmolVLA key are themselves not always bit-identical: of the two repeat pairs of the
re-run validation one diverged, the nine earlier GPU-1 validation re-runs were identical (rows (b) and (c) of
`smolvla_campaign1_effect.md`). The yardstick of 500 such pairs now exists (`g0d_G2_numbers.md`): campaign 1's seed-0 LIBERO-10
episodes against the re-run of campaign 4's 0 mm level, both on GPU 1, same key and identical scene in 500 of
500 — outcome differs in 0 of 500 ([0.0, 0.8] %), every action chunk identical in 472. Against it, GPU 0 → GPU 1
differs in 17 of 4,182 outcomes (0.41 %, [0.25, 0.65]); the two rates are not distinguishable.

## 2. Headline numbers rebuilt so far

| ID | Quantity | Before | After | Changed (DR1) |
|---|---|---|---|---|
| A2, A3, A4, A5, A8, A9, A12 | released-data audit: lookup table against ActProbe; same-task metric; ActProbe − STAC-Single; hidden-state probes; alarms; decision analysis; Table-1 reproduction | as in the drafts | **identical** — every table of `audit_P`, `audit_CV`, `audit_HS`, `expB`, `opvalue`, `accounting`, `review_tables` rebuilt from the valid trees equals the snapshot (stage S-A part 1, commit cba7456; `headline_S-A_part1.md`: 65 components, 87 interval rows, 0 flags) | no |
| A11 | composed detector (evidence models) | +1.4; 31.3 → 15.8; 29.6 → 20.8 | +1.4; 31.3 → 15.8; 29.6 → 20.8 (stage S-A part 2, commit f08ded9) | no |
| B3 | within-scene outcome correlation, exact replicates | 0.479 [0.415, 0.529] | 0.479 [0.414, 0.529] | no |
| B3 | replicate reference, 1 / 2 / 3 / 4 other rollouts | 74.0 / 80.2 / 83.0 / 84.6 | 74.0 / 80.2 / 83.1 / 84.6 | third value by 0.1 where the draft prints it |
| B2 (also Paper A §7.3) | matched pairs, STAC-Single, first quarter | 60.5 [56.0, 64.8] (1,190 pairs) | 60.7 [56.1, 65.0] (1,190 pairs) | **yes**, +0.2 |
| B2 (also Paper A §7.3) | matched pairs, STAC-Single, mid-episode | 74.7 [70.0, 79.3] (815 pairs) | 75.5 [70.8, 80.0] (815 pairs) | **yes**, +0.8 |
| set sizes | exact-replicate set: episodes / failures; scenes never / mixed / always failing | 2,750 / 903; 244 / 188 / 68 | 2,750 / 902; 244 / 188 / 68 | failures by 1 |

| A13 | campaign 1: failures / episodes; failure rate LIBERO-10 / Spatial / Goal / Object | 722 / 4,000; 31.3 / 21.5 / 12.4 / 7.0 % | 722 / 4,000; 31.2 / 21.4 / 12.6 / 7.0 % | rates at one decimal |
| A7 (training-free rows of Table F0) | lookup table, seen, paper metric; STAC-Single seen paper / same-task; unseen paper / same-task | 82.1; 80.4 / 71.5; 79.5 / 71.7 | 82.1; 80.4 / 71.5; 79.5 / 71.6 | one value by 0.1 |
| twins (Paper B §5, §6; Paper A §8.1) | outcome correlation of twins, all suites; same-task AUROC of the twin's outcome | 0.411 [0.345, 0.459]; 70.5 | 0.420 [0.355, 0.468]; 71.0 | **yes** |
| Table F (twin pairs) | STAC-Single on discordant twin pairs, q = .25 | 61.7 (256 pairs) | 61.1 (252 pairs) | **yes** |
| B4 | scene predictors (range of Table F3); learning curve at 5 / 10 / 20 / 30 / 40 scenes | 55–61; 52.3 / 54.5 / 57.4 / 59.1 / 60.7 | 55–61; 52.4 / 54.5 / 57.2 / 58.9 / 60.7 | range no; single values by 0.1–0.6 |
| Table E text (Paper B §7) | alarms before the anomaly beyond chance, all failures; lost objects | +15.2 [11.5, 18.8]; +10.7 [−0.8, +22.5] | +14.5 [10.8, 18.4]; +10.5 [+0.4, +22.3] | **yes; the lost-object interval now excludes zero (a claim changes: "+11 [−1, +22]")** |

| A7, Table F1 | own rollouts: ActProbe − STAC-Single, pooled / same-task (seed means); ActProbe full seen | +6.7 / −1.6 (exactly −1.64; the old draft printed −1.7 from rounded cells); 87.1 / 69.8 | +6.5 / −1.7 (exactly −1.67); 86.9 / 69.9 | yes, at one decimal |
| Table F1 | SAFE-MLP, SAFE-LSTM seen (pooled / same-task) | 82.9 / 67.8; 82.6 / 63.4 | 82.7 / 66.5; 83.4 / 64.2 | yes |
| Paper A §7.2 (paired, ensembles) | same-task: ActProbe − STAC-Single; action-only − STAC-Single | −1.9 [−4.2, +0.5] [tasks −3.6, −0.5]; −3.1 (both intervals below zero) | −1.0 [−3.4, +1.6] [tasks −3.0, +0.7]; −2.5 (both intervals include zero) | **claims change: the task-level deficit of ActProbe and the deficit of the action-only probe are no longer resolved** |
| A10 / B1 | STAC-Single same-task AUROC, all pairs → inside a scene, q = .25; q = .50 | 71.1 → 60.5; 84.6 → 74.7 | 70.9 → 60.7; 84.3 → 75.5 | yes; all − within-scene −10.7 [−15.9, −5.8] → −10.3 [−15.6, −5.2] |
| A10 | share of the above-chance same-task AUROC lost inside a scene, five detectors, q = .25 / .50 | 38–65 % / 17–29 % | 46–59 % / 19–26 % | yes ("two fifths to two thirds" → about half to three fifths) |
| B1 | failures of always-fail / mixed scenes; successes of risky vs safe scenes | 80.0 / 65.0; 58.1–67.8 | 79.9 / 64.7; 58.2–68.1 | at one decimal |
| B2, Table F4 | learned probes − STAC-Single on matched pairs, q = .25 / .50 | −0.2 … −3.6 / 0.0 … −3.8 | −1.5 … −3.4 / −0.7 … −6.1 | **claims change: at q = .50 the two hidden-state probes are now below the training-free score with scene-level intervals excluding zero; the action-only probe's deficit at q = .25 is no longer resolved; ActProbe's ensemble moves from +1.0 to −1.1** |
| Table F (twins) | probes on twin pairs; SAFE-MLP's lead over STAC-Single (seed mean / ensemble) | 59.5–64.1; +2.4 / +6.1 | 58.8–61.8; +0.7 / +1.6 | yes |
| A14, Table D4 | own rollouts, decision value at 10 %: gate + timer; ActProbe alone (40 tasks); gate + timer on LIBERO-10 | 63.9; 70.4; 28.6 at 7.4 % | 63.1; 69.6; 30.5 at 8.7 % | yes; paired difference ActProbe − action-only on LIBERO-10 +3.3 → +0.7 (**no longer resolved**) |
| B11, Table D5 | scene history + monitor against the monitor: uncharged; like-for-like | +17.2; +10.6 [+7.5, +13.6] | +20.1; +12.4 | yes; at the 5 % budget "ActProbe in place of STAC-Single in the history rules" reverses sign (−0.9 → +3.0) |
| B10 | failed grasp attempt in successes; failure vs recovery after it; before / between / timer of 100 failures | 9.9 / 6.8 %; 61–70; 11 / 37 / 40 | 9.9 / 6.9 %; 60–69; 12 / 36 / 39 | at the printed precision |

(Rows from stage S-C2, commit a292efe: `results/gpu0_rerun/headline_S-C2.md` lists all 31 claim-level changes — sign
or order reversals and intervals moving across zero — and 427 changes at printed precision, which are expected:
the 150 probes were retrained on the valid rollouts. No registered verdict flips: Q4, Q13, Q18, Q19, Q21 read as
before.)

(Rows from stage S-C1, commit 487cc19: `results/gpu0_rerun/headline_S-C1.md`, full comparison `compare_S-C1.md`;
`results/own`, `results/pre`, `results/pre_curve` are final for everything that needs no trained probe.)

Claims: no detector order on matched pairs reverses; ONE interval statement cited in the drafts moves across
zero — the lost-object row of Table E above (Paper B §7); among uncited rows one per-task row of the
fixture-shift table does too (one per-task row of the fixture-shift table does: KITCHEN_SCENE8, scene interval [−0.004, 0.184] →
[0.008, 0.200]; not cited). My own check on the valid sets (`scripts/lead_check_reps.py` pointed at them; output
recorded in `JOURNAL.md`, 2026-11-20 07:35, not in a result file): within-task correlation 0.480 on the five-seed
set, replicate reference 84.6 — agrees.

### Stages S-D and S-E (2026-11-21 05:3x–05:5x, [exp-G0E]; `headline_S-D.md`, `compare_S-D.md`, `headline_S-E.md`, `compare_S-E.md`; no GPU-0 file opened)

| ID | Quantity | Before | After | Changed (DR1) |
|---|---|---|---|---|
| B4 | correlation of a displaced scene's rollout with the original scene's rollouts of other noise seeds, 0 / 0.1 / 1 / 3 / 10 mm | 0.46 / 0.45 / 0.36 / 0.22 / 0.18 | 0.46 / 0.44 / 0.35 / 0.21 / 0.17 | yes, four of five in the last digit |
| B4 | one rollout from a scene 3 mm / 10 mm away as predictor (AUROC) | 62 / 59 | 61 / 59 | yes / no |
| B5 | outcome flips with the noise seed held: at 0.1 mm; with image noise; with a new noise seed | 15 %; 17 %; 18.4–18.5 % | 16 % (15.8 [12.8, 18.8]); 17 %; 18.5–18.7 % | yes; no; yes |
| B6 | image noise: failure-rate change; correlation among noisy rollouts | −0.2; 0.45 | −0.1; 0.45 | yes; no |
| B8 | re-planning every 5 steps: failure-rate change; within-scene correlation | +1.6; 0.47 | +1.7; 0.47 | yes; no |
| B11 | scene history + monitor against the monitor, all five attempts, 10 % budget | +11 | +12 | yes |
| B12 | displaced-scene replicates (campaign 8) | pending | 0.490 within a displaced scene; 0.246 against the original (Q27 holds) | new, not a re-run effect |
| B7 | π0.5: within-scene correlation; scene difficulty against SmolVLA | 0.21; 0.04 | 0.24 (0.245 [0.136, 0.339]); 0.04 | yes; no |
| B9 | π0.5 success rate | 91.3 % | 90.6 % | yes |
| – | π0.5 matched pairs inside a scene, q = .25 / .50 | 58.2 [49.3, 67.9] / 75.6 [66.4, 85.2] | 55.7 [46.2, 64.7] (158 pairs) / 62.2 [51.9, 72.1] (127 pairs) | yes — the mid-episode value drops by 13 points |
| – | π0.5: one / two exact replicates as predictor | 60.5 / 66.7 | 62.2 / 66.8 | yes |

Claim-level changes: S-D — 7 signs of per-task or variant differences reverse (4 in the review controls' history
variants at the 10 % budget, 1 per-task row of the re-planning table, 2 per-task rows of the displaced-replicate
table), 33 intervals of differences move across zero over all files — one of them a pooled row: same-noise flips minus
fresh-noise flips at 0.1 mm, −3.3 [−6.3, −0.5] → −2.9 [−6.0, +0.05], no longer resolved; inputs of
Q17, Q23, Q26 stay on the same side of their thresholds (Q14: best predictor 60.7 → 60.7, the selected one 55.3 →
54.7; Q20: +3.3 → +3.5). S-E — no sign reverses; π0.5 intervals are wide and many move across zero (about 136 rows of
per-task statistics; the count of 314 in `headline_S-E.md` takes each twice and includes 42 SmolVLA rows; the 20
difference intervals it lists as moving across zero are SmolVLA scene-decomposition contrasts of stage S-C2); the matched-pair value at mid-episode is the one headline number of the whole re-run that
moves by more than a few points, on 127 pairs of a policy that the re-run showed to be poorly reproducible.

### Stage S-C3 (SAFE-MLP sweep on own hidden states; finished 2026-11-21 07:14; `headline_S-C3.md`, `compare_S-C3.md`)

| ID | Quantity | Before | After | Changed (DR1) |
|---|---|---|---|---|
| Q25 | tuned SAFE-MLP minus STAC-Single on matched pairs, q = .25 / .50 (selection by validation same-task AUROC) | −1.0 [−5.8, +4.0] / +2.0 [−2.9, +6.8] | −2.0 [−6.9, +2.9] / −0.0 [−4.9, +4.7] | yes — the mid-episode lead of 2 points is gone; Q25 holds as before |
| – | the same with SAFE's own selection criterion | −1.6 / +0.8 | −3.1 / −0.5 | yes, sign at mid-episode |
| – | released configuration | −0.6 / −1.3 | −3.4 / −4.7 [−9.5, −0.1] | yes — at mid-episode the interval now excludes zero |
| – | all twelve configurations (seed 0): above STAC-Single at q = .25 / .50 | 0 / 4 (by at most 2.0) | 2 / 2 (by at most 0.7 / 1.0) | yes |

The selected configuration is unchanged for two of the three rules; per-fold choices changed in most folds. The
60 sweep trainings ran on CPU; they were repeated because their training rollouts changed with the re-run.

## 3. Registered predictions for the re-run (`predictions.tsv`), state
G1 (trainings bit-identical): **holds** — 1,148 of 1,148 re-run trainings are bit-identical (J1 58, J2 336, J5 137, J6 498; J3 28 and J4 91, for which I had made no prediction). G2 (SmolVLA outcomes): **holds** — (a) 17 of
4,182 outcomes differ (0.41 %, threshold 3 %); (b) 0.41 points above the rate between two GPU-1 runs (0 of 500; threshold 2 points); (c) failure rates of campaigns 1, 2, 4 change by 0.00, 0.00 and 0.04 points (threshold 1). **G3 (SmolVLA headline results): holds** — within-scene correlation 0.479 (range 0.45–0.51), matched pairs 60.7 (58.5–62.5), same-task minus within-scene −10.3 [−15.6, −5.2]; of the 21 predictions Q4–Q21, Q23, Q25, Q26 every registered part (39) reads the same before and after (`g0f_G3_table.md`, 2026-11-21 14:15); two forms that were not the registered ones cross their thresholds — Q13's seed-ensemble form (+6.1 → +1.6 against +5) and Q15's task-centred Pearson (0.172 → 0.141 against 0.15). **G4 (π0.5): holds** — 7.1 % of outcomes differ (range 5–15 %), failure rate 9.4 % (7.5–11.5 %), within-scene correlation 0.245 (0.14–0.30), correlation with SmolVLA 0.043 (below 0.15), Q24 unchanged. **G5 (π0): holds** — failure rate 57.9 % (range 55–61), within-scene correlation 0.110 (0.07–0.19), LeRobot's own evaluation 36 and 44 of 100 (30–52); Q15 and Q22 final with unchanged readings (`g0f_G5_numbers.md`). **No registered verdict changed in the whole re-run.**

## 4. Not rebuilt (state 2026-11-21 14:17)
Nothing that a number of the drafts rests on. Not regenerated: the two hand-written validation notes
(`perturb/validation.md`, `replan/validation.md`; no script produces them; they exist in
`results_before_gpu0_rerun/` only, and their validation units were re-run on GPU 1); `results/gpu_check/` (derived
from GPU 0 by design, kept as history; Paper B uses only its GPU-1 × GPU-1 control rows). Fig. 19 (three
policies) was redrawn in stage S-F and installed in `paper/figures/` at 14:19 (copy log `scratch/pb/SF_figcopy.txt`).

## 5. π0 checkpoint (stage S-F, 2026-11-21 13:53-14:08, [exp-G0F]; `pi0_campaign3b_effect.md`, `headline_S-F.md`, `compare_S-F.md`, `g0f_G5_numbers.md`, `report_patchlist_SF.md`, `g0f_SF_report.md`)

Re-run (GPU-0 original x GPU-1 re-run of the same key; the two sides are mixed only in this comparison): 1,074 of 1,074
keys re-run, every scene identical, 32 trajectories bit-identical; outcome differs in 106 of 1,074 = 9.9 % [8.2, 11.8]
(55 of 457 successes now fail, 51 of 617 failures now succeed; SmolVLA 0.41 %, π0.5 7.1 %); failure rate of these keys
57.4 % -> 57.8 % (+0.4 [-1.6, +2.3]). Diagnosis batches (successes): replan10 51 -> 51, replan50 41 -> 38, fp32 19 -> 19
(51 cells), validation 8 -> 8 of 20; LeRobot's own evaluation 36 -> 36 and 45 -> 44 of 100. Healthy-card reference: the
2 keys run twice on GPU 1 are bit-identical (J9, `g0f_J9_rowtest.md`; on GPU 0 they diverged).

| | before (snapshot: GPU-0 and GPU-1 episodes mixed) | after (campaign3b_valid, 1,500 GPU-1 episodes) |
|---|---|---|
| failure rate | 57.6 % (864 / 1,500) | 57.9 % (868 / 1,500) [55.4, 60.3] |
| within-scene correlation (pooled pairwise ICC) | 0.124 [0.064, 0.176] | 0.110 [0.047, 0.162] |
| SmolVLA x π0 scene difficulty, Spearman | 0.208 [0.127, 0.287] | 0.187 [0.110, 0.266] |
| π0 x π0.5, Spearman | 0.078 [-0.009, 0.150] | 0.122 [0.047, 0.211] (interval now excludes 0) |
| matched pairs STAC-Single q = .25 / .50 | 60.0 / 68.2 (520 / 346 pairs) | 59.5 / 70.7 (524 / 351 pairs) |
| replicate reference m = 1 / STAC-Single same-task | 56.2 / 64.1 | 55.5 / 64.5 |
| scene component (b) - (c), STAC-Single q = .25 / .50 | -4.2 [-8.2, -0.5] / -5.9 [-10.6, -1.4] | -5.0 [-8.7, -1.2] / -3.5 [-7.9, +0.8] (q = .50 now includes 0) |
| failure-type kappa within scene | 0.17 [0.08, 0.26] | 0.22 [0.13, 0.31] |

No SmolVLA or π0.5 table changed in S-F (every non-π0 csv / md of the F03 outputs is byte-identical to its state before
S-F; only P3 / P4 π0 rows, `decomp_pi0*` and the removal of the stale `campaign_P4_status.csv`). Fig. 19 (B10) and its
two-policy variant redrawn and installed in paper/figures at 14:19; Fig. 20 values byte-identical. Predictions: values only
in `g0f_G5_numbers.md` (G5, Q15, Q22) and `g0f_SF_report.md` (G3).
