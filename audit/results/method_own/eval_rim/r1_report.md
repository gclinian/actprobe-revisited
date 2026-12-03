# R1 report: frozen rehearsal-informed monitoring (RIM) on the locked LIBERO-10 scenes

[exp-R1], 2026-11-21. One run: `python -B scripts/e3_eval_rim.py --token 929ac21`, started 2026-11-21 04:33:40 CST,
finished 04:34:43 CST (63.9 s), exit 0, tmux `ap-r1-eval`, log `logs/method_own/r1_eval_run.log`. Outputs:
`results/method_own/eval_rim/{RESULT.json, eval_rim.md, RUN_STARTED.json, run.log, scores/}`.
**RESULT.json md5 76b816f2c33c56eecf07ad6e6fdaab8a.** No output file is over 5 MB, so everything is committed.
The tables below are produced by `scripts/r1_report.py` from RESULT.json and `results/method_own/rim_dev.json`, without
recomputing anything. Values are given with registered ranges and thresholds. The inside / outside entries are computed
mechanically by the script, and this report draws no verdicts from them.

## 1. Guards, history of the locked episodes, conventions

**Guards (all passed at the run's start; listed in eval_rim.md):**
- run token 929ac21 = HEAD;
- valid sets and protocol complete;
- `configs/rim.json` md5 edb12781… and `src/method_own/rim.py` unchanged since ce103d5 and committed (`git diff` empty);
- the all_gbt pickle md5 65f1df4d… equals the config's value;
- campaign 8 has 1,000 of 1,000 keys on GPU 1;
- campaign 4 has its 1 mm and 3 mm levels complete on GPU 1, and campaign4_valid is complete on GPU 1 (all five levels, 500
  each), with its 1 mm and 3 mm records identical to campaign 4's (500 of 500 each);
- J7_COMPLETE is present;
- results/rep_probes was rebuilt from valid data;
- the results/pre marker is present (preds_seed0.npz dated 2026-11-20 11:06, before the development run);
- the three probe caches cover all 1,080 locked LIBERO-10 episodes with the same scoring fold.

**Selftest before the run (development scenes only, 0 locked reads; `logs/method_own/r1_selftest.log`,
`scratch/r1/selftest.json`, `scratch/r1/selftest_B.md`):**
- (A) The development cross-fit was rebuilt with the same parts, halves and seeds. Campaign 8 was restricted to the 367
  records that had finished before the development run: the 3 mm m = 2 rows of rim_dev used exactly those records, so this
  makes all 18 development rows comparable. The rebuilt fit was run through this script's `evaluate()` and reproduced every
  number of `rim_dev.json` exactly (max difference 0) for all 18 rows. The numbers checked were counts, q = 0 / .25 / .50,
  differences to STAC with their intervals, the pooled metric, the false-alarm spread, the frontier free and charged with
  intervals, the charge and the break-even.
- (A) Refitting the frozen parameters from the same development data gives rim.json exactly (difference 0), and retraining
  all_gbt gives the pickle's scores exactly.
- (B) The frozen config was run through the full R1 code path on the development scenes. This is in-sample and not a
  result.

**Locked episodes:** they were read once before, on 2026-11-20, by the round-7 test evaluation of OTHER variants (all_gbt,
all_stack and the baselines; `results/method_own/eval/`). RIM's configuration was frozen (2026-11-20 12:15) before that
read and has not been touched since. No RIM number had been computed on the locked scenes before this run. I did not open
`results/method_own/eval/`.

**Conventions used by this run:**
- **Learned probes, tie snapping.** ActProbe, SAFE-MLP and SAFE-LSTM window scores are tie-snapped at 1e-6 (`EV.snap`)
  before within-task ranking. This follows the round-7 e3_eval convention and applies to the seed ensemble and to each
  seed. RIM and STAC-Single are not snapped.
- **Pairs inside one scoring unit.** Pairs are formed inside the seen fold whose probe model scored the scene (seen_4: 100
  scenes; seen_0..3: 20 scenes each, all from the two unseen-locked tasks). No pair compares two different probe models.
  RIM and every reference use the same units.
  - The prepared script used one unit for everything. Its same-task AUROC is reported as a secondary column ("1 unit",
    eval_rim.md), and this choice matters (section 4).
- **Baseline references.** The main reference is the seed ensemble. The seed mean averages the statistic over the three
  seeds in every bootstrap draw.
- **Intervals.** 2,000 draws.
  - Scene-level draws resample scenes within each task.
  - Task-level draws resample tasks with replacement.
  - Differences are paired inside every draw. Only one suite (LIBERO-10) is involved, so the panel helper's "same task draw
    for every suite" issue does not arise.
  - Frontier task draws use `FR.draws_matrix` (identical to e3_rim_dev). Frontier scene draws use `MO.Boot` scene weights
    on held-out sums per scene (as in e3_eval).
  - The rehearsal charge is recomputed inside every draw.
- **Pooled metric.** Raw windows. RIM includes the task prior and the references do not.
- **Frontier (DR-M5).** Inside each unit the scenes are split into two halves (per task, scenes in init order alternately;
  label-free). Parameters are chosen on one half and evaluated on the other, in both directions.
- **Charge.** As in e3_rim_dev, every attempt pays for its m rehearsal rollouts at simulator real time, counted as failing
  time not saved.
- **Rows without a frozen row of their own.** Unseen-locked tasks get the pooled rate. 3 mm with m = 3 uses the frozen 3 mm
  m = 2 row. 10 mm on every scene (campaign4_valid) uses the frozen 10 mm subset row. **No frozen 0.1 mm row exists**, so
  no 0.1 mm number is reported.

**What had to change in `scripts/e3_eval_rim.py`** (full list in its docstring, "CHANGES BY [exp-R1]"):
- **Interface.** The calls into `e3_eval` (`guards`, `rep_probe_scores`) still worked; the new optional arguments have
  defaults. So there was no hard break.
- **Conventions (the real breakage).** The prepared script compared the probes without tie snapping, used no seed means,
  paired across probe models, and had no scene-level frontier intervals.
- **Missing pieces.** It had:
  - no saved scores and no RUN_STARTED.json or resume path;
  - no campaign-4 guard;
  - no 10 mm row on every scene;
  - no break-even value;
  - no SAFE-MLP / seed-mean / gate + timer frontier references;
  - no Q46 / DR-R1 tables.
- **The old selftest.** It exercised neither the baselines nor the m = 3 row.
- **Not changed.** The method and the frozen parameters.

## 2. Unseen-locked tasks, numbers of scenes

- **Size.** 10 tasks: 8 development tasks with 10 locked scenes each, and 2 unseen-locked tasks with 50 scenes each:
  - LIVING_ROOM_SCENE2 put both the cream cheese box and the butter in the basket;
  - STUDY_SCENE1 pick up the book and place it in the back compartment of the caddy.
- **Failure rate.** The locked set fails less often than the development set: 229 of 990 exact-set episodes (23 %),
  against 673 of 1,760 (38 %).
- **Small-number rows:**
  - 10 mm GPU-1 subset: 78 scenes, 352 episodes;
  - 3 mm m = 3: 450 episodes (seeds 1, 4, 5 only), 110 failures.

## 3. Caveats

- **Privileged input.** Every RIM row except the geometry row needs a simulator copy of the scene. The baselines do not
  use one.
- **Choices in the baselines' favour:**
  - the probes on the two unseen-locked tasks were trained on other scenes of those tasks, while RIM gets only the pooled
    rate there;
  - the seed ensemble is the main reference;
  - tie snapping is applied to the probes.
- **Choices in RIM's favour.** The pooled metric of RIM includes a task prior and the references' does not.
- **Upper bound.** The exact-twin rows are an upper bound (DR-R1), not the claim.
- **Q46 (f) with a negative 3 mm gain.** With all_gbt as evidence, the 3 mm gain over STAC-Single is negative (−1.4). The
  mechanical test "geometry < half of the 3 mm gain" then compares two negative numbers and returns "inside". The registered
  wording does not cover this case.
- **Parameter reuse for m = 3.** m = 3 is evaluated with the m = 2 parameters (kappa = 4, weights fitted for m = 2).
- **Sensitivity to the pairing rule.** Same-task numbers differ noticeably between the two pairing conventions (section 4).
- **Large charge.** The charge is large (250–1,050 points) because rehearsal time is charged on every attempt, while the
  locked set has relatively little failing time to save. That makes the charged frontier condition unreachable in every
  row. Break-even speed-ups only exist where the free gain is positive:
  - against ActProbe: 266× (exact m = 4, all_gbt) and 2,779× (3 mm m = 1 on the m = 3 set, all_gbt; free gain +0.1);
  - against STAC: 76–1,348× for the exact rows.

## 4. Surprises (reported plainly)

- **3 mm twin:**
  - With one rehearsal it gives essentially nothing over STAC-Single or ActProbe on the locked scenes: +1.3 / +1.2 with
    STAC evidence, and −1.4 / −1.5 with the primary all_gbt evidence. Development gave +2.4 / +2.6 over STAC.
  - Prior-only AUROC at q = 0 is 57.5 (development 61.1).
- **Free frontier.** Against gate + timer + ActProbe alarm, the free frontier is negative or near zero in every row,
  including the exact twin (−3.0 / −1.2 for m = 1). The only positive value is exact m = 4 with all_gbt (+3.9
  [−2.8, +13.6]). On development every row was +5 to +13 over STAC. Here it is −7 to +9 over STAC.
- **Primary flags.** The all_gbt evidence, primary by development for exact, 3 mm, 3 mm m = 2 and 10 mm, is 1–4 points
  below STAC evidence on the locked scenes in almost every row.
- **Pairing convention.** Exact m = 1 STAC: d vs ActProbe +10.5 inside units against +12.3 with one unit. 3 mm m = 3 STAC:
  +6.4 against +3.4. Pairing across probe models changes the baselines' numbers by several points.
- **False-alarm spread.** RIM's spread is 21–32, against 14–17 for STAC-Single and 23–32 for the probes on the same sets.
- **References at the first call.** At q → 0 (first call) the references are not at exactly 50: ActProbe 47.9, SAFE-LSTM
  47.3, SAFE-MLP 45.3 on the exact set.

## Main table (locked LIBERO-10 scenes)

Same-task still-running AUROC; d = RIM minus reference on the same episodes and pairs, [task] intervals (scene-level intervals in eval_rim.md); frontier = DR-M5 primary (mean over realised loss 3-12 %) of gate + timer + RIM alarm minus gate + timer + reference alarm, [task] [scene]; * = primary by development ((i) inherited).

| twin condition | evidence | * | eps (fail) / scenes / tasks | q = 0 | q = .25 [task] | q = .50 | d STAC q .25 | d ActProbe ens q .25 | d ActProbe seed-mean | d SAFE-LSTM ens | d SAFE-MLP ens | frontier vs ActProbe, free | charged | charge | break-even x |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| exact, m = 1 | stac |  | 990 (229) / 180 / 10 | 74.7 | 82.0 [+74.3, +87.3] | 85.4 | +9.7 [+5.9, +13.9] | +10.5 [+8.4, +13.7] | +11.4 [+8.7, +14.1] | +13.0 [+5.0, +18.4] | +18.3 [+9.9, +26.3] | -3.0 [-8.2, +4.7] [-13.3, +7.4] | -265.4 [-357.9, -185.2] [-312.2, -230.0] | 262 | – |
| exact, m = 1 | all_gbt | * | 990 (229) / 180 / 10 | 74.7 | 80.6 [+73.5, +86.2] | 81.4 | +8.4 [+4.1, +14.4] | +9.2 [+6.2, +14.5] | +10.0 [+7.0, +14.6] | +11.6 [+4.0, +17.1] | +16.9 [+9.6, +24.9] | -1.2 [-6.7, +8.3] [-9.1, +9.4] | -263.6 [-353.0, -185.4] [-309.1, -228.1] | 262 | – |
| exact, m = 2 | stac |  | 990 (229) / 180 / 10 | 79.1 | 84.2 [+78.1, +88.6] | 85.6 | +11.9 [+6.6, +17.8] | +12.7 [+9.1, +17.7] | +13.5 [+9.8, +18.0] | +15.1 [+8.2, +19.9] | +20.4 [+12.9, +28.0] | -4.3 [-7.4, +6.6] [-14.0, +8.2] | -529.0 [-711.7, -366.9] [-619.6, -459.7] | 525 | – |
| exact, m = 2 | all_gbt |  | 990 (229) / 180 / 10 | 79.1 | 83.0 [+76.9, +87.8] | 83.7 | +10.7 [+5.3, +17.6] | +11.5 [+7.6, +17.5] | +12.4 [+8.3, +17.6] | +14.0 [+7.3, +19.1] | +19.2 [+12.3, +26.9] | -0.1 [-4.1, +11.3] [-8.1, +11.1] | -524.8 [-708.9, -364.3] [-618.2, -454.0] | 525 | – |
| exact, m = 4 | stac |  | 990 (229) / 180 / 10 | 83.0 | 86.3 [+80.5, +90.7] | 87.0 | +14.0 [+8.1, +21.0] | +14.8 [+10.8, +20.4] | +15.7 [+11.5, +20.8] | +17.3 [+10.3, +22.1] | +22.6 [+15.5, +29.6] | -3.2 [-8.6, +8.2] [-16.7, +10.0] | -1052.6 [-1429.6, -728.8] [-1241.3, -916.7] | 1049 | – |
| exact, m = 4 | all_gbt |  | 990 (229) / 180 / 10 | 83.0 | 85.7 [+80.0, +90.2] | 85.8 | +13.4 [+7.2, +20.9] | +14.2 [+9.9, +20.6] | +15.1 [+10.5, +21.1] | +16.7 [+9.7, +21.8] | +22.0 [+14.8, +29.2] | +3.9 [-2.8, +13.6] [-8.2, +14.9] | -1045.5 [-1426.2, -723.9] [-1238.1, -907.5] | 1049 | 266.3 |
| 1 mm, m = 1 | stac | * | 810 (190) / 180 / 10 | 65.1 | 79.0 [+73.0, +85.6] | 83.6 | +7.9 [+1.4, +17.3] | +7.8 [+1.8, +15.5] | +8.8 [+3.8, +15.8] | +9.2 [+1.6, +17.5] | +13.6 [+7.6, +21.0] | -5.4 [-15.2, +1.9] [-18.3, +2.9] | -270.1 [-373.8, -185.0] [-327.8, -231.9] | 265 | – |
| 1 mm, m = 1 | all_gbt |  | 810 (190) / 180 / 10 | 65.1 | 76.4 [+70.3, +84.6] | 79.5 | +5.2 [-3.1, +17.0] | +5.1 [-2.9, +15.8] | +6.1 [-0.8, +16.0] | +6.5 [-1.4, +16.9] | +10.9 [+4.8, +20.3] | -8.6 [-15.5, +5.3] [-15.1, +4.1] | -273.2 [-368.9, -187.4] [-325.2, -230.3] | 265 | – |
| 3 mm, m = 1 | stac |  | 810 (190) / 180 / 10 | 57.5 | 72.4 [+63.2, +78.2] | 82.6 | +1.3 [-2.0, +3.8] | +1.2 [-3.4, +5.4] | +2.2 [-2.6, +6.1] | +2.6 [-6.5, +8.8] | +7.0 [-3.8, +15.3] | -6.5 [-12.0, +3.0] [-16.4, +3.8] | -263.8 [-356.3, -182.6] [-318.8, -222.5] | 257 | – |
| 3 mm, m = 1 | all_gbt | * | 810 (190) / 180 / 10 | 57.5 | 69.8 [+63.0, +75.1] | 78.3 | -1.4 [-5.9, +5.7] | -1.5 [-5.8, +5.6] | -0.5 [-4.2, +5.7] | -0.1 [-8.0, +6.9] | +4.3 [-2.7, +12.2] | -8.4 [-15.6, +4.4] [-14.2, +3.8] | -265.7 [-355.0, -186.3] [-318.1, -221.4] | 257 | – |
| 3 mm, m = 2 | stac |  | 630 (150) / 180 / 10 | 60.6 | 75.5 [+68.7, +80.6] | 84.6 | +2.4 [-0.6, +6.3] | +3.7 [-1.5, +10.7] | +4.7 [-0.8, +10.7] | +5.1 [-2.8, +13.8] | +8.5 [-1.8, +17.3] | -10.2 [-13.7, +4.3] [-19.6, +10.8] | -519.8 [-704.6, -346.4] [-627.6, -434.7] | 510 | – |
| 3 mm, m = 2 | all_gbt | * | 630 (150) / 180 / 10 | 60.6 | 73.3 [+67.9, +78.3] | 80.1 | +0.2 [-4.8, +8.1] | +1.5 [-3.6, +10.1] | +2.5 [-1.7, +9.8] | +2.9 [-4.5, +12.1] | +6.3 [-0.0, +14.3] | -8.5 [-18.6, +6.5] [-17.0, +10.6] | -518.1 [-702.3, -351.6] [-627.5, -431.8] | 510 | – |
| 3 mm, m = 1 on the m = 2 set | stac |  | 630 (150) / 180 / 10 | 57.1 | 74.6 [+66.5, +79.9] | 84.2 | +1.4 [-0.7, +3.6] | +2.8 [-1.6, +8.5] | +3.8 [-1.0, +8.5] | +4.2 [-5.1, +13.0] | +7.6 [-3.1, +16.6] | -8.2 [-18.9, +4.2] [-19.8, +10.6] | -262.5 [-354.0, -178.5] [-316.1, -215.5] | 254 | – |
| 3 mm, m = 1 on the m = 2 set | all_gbt |  | 630 (150) / 180 / 10 | 57.1 | 70.9 [+64.3, +76.5] | 79.3 | -2.2 [-6.6, +5.7] | -0.9 [-5.5, +7.3] | +0.1 [-3.5, +6.7] | +0.5 [-7.5, +9.5] | +3.9 [-2.6, +12.6] | -8.1 [-18.7, +8.3] [-14.4, +11.8] | -262.4 [-346.9, -180.4] [-313.7, -212.9] | 254 | – |
| 3 mm, m = 3 | stac |  | 450 (110) / 180 / 10 | 64.5 | 80.4 [+74.5, +84.2] | 87.9 | +3.4 [-0.3, +6.3] | +6.4 [+1.6, +12.7] | +7.4 [+2.6, +12.9] | +10.2 [+1.0, +18.8] | +14.2 [+3.1, +23.8] | -0.6 [-13.6, +8.9] [-15.6, +13.3] | -764.1 [-1123.4, -495.4] [-935.8, -640.3] | 763 | – |
| 3 mm, m = 3 | all_gbt | *(i) | 450 (110) / 180 / 10 | 64.5 | 77.5 [+72.4, +83.6] | 83.5 | +0.6 [-5.3, +9.4] | +3.5 [-2.5, +14.1] | +4.6 [-0.9, +14.0] | +7.3 [-1.3, +17.3] | +11.3 [+2.6, +21.2] | -1.2 [-15.6, +10.4] [-15.6, +13.0] | -764.7 [-1121.9, -498.5] [-935.3, -638.3] | 763 | – |
| 3 mm, m = 1 on the m = 3 set | stac |  | 450 (110) / 180 / 10 | 57.4 | 78.2 [+72.8, +82.0] | 87.3 | +1.3 [-1.6, +3.8] | +4.2 [+0.3, +10.1] | +5.3 [+1.5, +9.8] | +8.0 [-1.3, +17.4] | +12.0 [+1.0, +22.2] | -1.8 [-16.1, +9.1] [-16.9, +11.6] | -250.9 [-370.9, -165.9] [-309.5, -207.8] | 249 | – |
| 3 mm, m = 1 on the m = 3 set | all_gbt |  | 450 (110) / 180 / 10 | 57.4 | 75.0 [+69.7, +80.6] | 82.4 | -1.9 [-7.1, +5.8] | +1.1 [-4.4, +10.9] | +2.1 [-2.8, +10.9] | +4.9 [-3.7, +14.5] | +8.8 [+0.3, +18.9] | +0.1 [-18.5, +11.2] [-12.0, +13.1] | -249.0 [-364.3, -169.3] [-306.9, -204.9] | 249 | 2778.6 |
| 10 mm, m = 1 (every scene) | stac |  | 810 (190) / 180 / 10 | 59.7 | 71.8 [+61.7, +79.1] | 82.0 | +0.7 [-1.4, +3.3] | +0.6 [-4.2, +6.1] | +1.6 [-3.4, +6.6] | +2.0 [-7.1, +7.9] | +6.4 [-3.9, +16.0] | -13.2 [-17.1, +0.9] [-18.4, +1.5] | -276.8 [-371.8, -186.7] [-328.7, -230.2] | 264 | – |
| 10 mm, m = 1 (every scene) | all_gbt | *(i) | 810 (190) / 180 / 10 | 59.7 | 70.2 [+62.8, +75.9] | 77.8 | -1.0 [-5.4, +5.8] | -1.1 [-4.9, +6.1] | -0.1 [-3.9, +6.5] | +0.3 [-8.1, +7.0] | +4.8 [-2.8, +12.7] | -8.0 [-15.4, +3.9] [-13.5, +4.2] | -271.5 [-368.7, -184.9] [-323.6, -226.6] | 264 | – |
| 10 mm, m = 1 (GPU-1 subset) | stac |  | 352 (82) / 78 / 10 | 50.5 | 65.3 [+55.8, +73.8] | 83.2 | +1.7 [-1.7, +5.9] | +1.0 [-5.1, +12.1] | +2.3 [-3.4, +13.0] | -1.7 [-14.1, +9.8] | +5.0 [-6.6, +22.2] | -14.6 [-27.0, +6.4] [-27.1, +2.9] | -286.5 [-490.2, -167.0] [-365.9, -223.2] | 272 | – |
| 10 mm, m = 1 (GPU-1 subset) | all_gbt | * | 352 (82) / 78 / 10 | 50.5 | 63.3 [+54.1, +74.4] | 78.5 | -0.3 [-5.2, +6.7] | -1.0 [-8.2, +12.3] | +0.3 [-7.1, +13.2] | -3.7 [-11.8, +6.7] | +2.9 [-10.0, +19.9] | -17.3 [-21.8, +7.7] [-23.8, +4.4] | -289.2 [-488.4, -162.9] [-367.1, -221.2] | 272 | – |
| scene geometry (no simulator) | stac |  | 990 (229) / 180 / 10 | 54.5 | 73.7 [+64.0, +80.4] | 82.4 | +1.4 [-0.4, +2.8] | +2.2 [-2.1, +6.6] | +3.0 [-1.7, +7.1] | +4.6 [-4.5, +11.6] | +9.9 [-0.9, +19.3] | -6.9 [-12.2, +2.5] [-15.3, +3.3] | -6.9 [-12.2, +2.5] [-15.3, +3.3] | 0 | – |
| scene geometry (no simulator) | all_gbt |  | 990 (229) / 180 / 10 | 45.5 | 68.3 [+60.6, +76.5] | 78.2 | -4.0 [-9.7, +4.9] | -3.2 [-8.5, +4.7] | -2.4 [-6.8, +4.6] | -0.8 [-8.9, +7.7] | +4.5 [-2.5, +13.0] | -4.7 [-13.7, +3.7] [-11.8, +5.3] | -4.7 [-13.7, +3.7] [-11.8, +5.3] | 0 | – |
| scene geometry on the 3 mm set | stac |  | 810 (190) / 180 / 10 | 55.2 | 72.7 [+61.8, +80.2] | 82.1 | +1.6 [-0.6, +3.2] | +1.4 [-3.7, +6.4] | +2.5 [-3.2, +6.9] | +2.8 [-7.1, +9.5] | +7.3 [-4.1, +16.7] | – | – | – | – |
| scene geometry on the 3 mm set | all_gbt |  | 810 (190) / 180 / 10 | 44.8 | 67.3 [+58.6, +75.5] | 77.5 | -3.8 [-9.9, +6.1] | -3.9 [-9.5, +4.4] | -2.9 [-7.7, +4.7] | -2.5 [-12.3, +7.1] | +1.9 [-5.8, +10.6] | – | – | – | – |

References on the episode sets (levels at q = 0 / .25 / .50):

| set (rows) | eps | STAC-Single | ActProbe ens | ActProbe seed-mean | SAFE-LSTM ens | SAFE-MLP ens |
|---|---|---|---|---|---|---|
| exact_m1, exact_m2, exact_m4, geometry_pre | 990 | 50.0 / 72.3 / 82.4 | 47.9 / 71.5 / 80.9 | 48.4 / 70.6 / 80.5 | 47.3 / 69.0 / 74.5 | 45.3 / 63.8 / 77.7 |
| disp_10mm_valid, disp_1mm, disp_3mm, geometry_pre_on_3mmset | 810 | 50.0 / 71.1 / 82.0 | 48.3 / 71.2 / 81.0 | 48.7 / 70.2 / 80.3 | 48.5 / 69.8 / 75.4 | 46.7 / 65.4 / 79.2 |
| disp_3mm_m1_on_m2set, disp_3mm_m2 | 630 | 50.0 / 73.1 / 83.8 | 48.8 / 71.8 / 82.6 | 49.1 / 70.8 / 81.6 | 48.8 / 70.4 / 75.4 | 46.7 / 67.0 / 79.4 |
| disp_3mm_m1_on_m3set, disp_3mm_m3 | 450 | 50.0 / 76.9 / 86.5 | 48.7 / 74.0 / 83.9 | 49.3 / 72.9 / 83.1 | 44.7 / 70.2 / 75.5 | 43.5 / 66.2 / 78.7 |
| disp_10mm_subset | 352 | 50.0 / 63.6 / 83.7 | 48.4 / 64.3 / 82.5 | 47.6 / 63.0 / 80.5 | 49.7 / 67.0 / 69.5 | 44.0 / 60.3 / 72.5 |

Frontier against the other references (primary, [task] [scene]), free / charged:

| row | vs SAFE-LSTM ens free | charged | vs STAC free | charged | vs gate + timer free | break-even x vs STAC |
|---|---|---|---|---|---|---|
| rim_exact_m1_stac | +2.5 [-3.6, +11.6] [-9.7, +13.5] | -259.9 [-353.3, -179.6] [-307.1, -224.8] | +1.7 [-6.7, +6.7] [-10.1, +8.8] | -260.7 [-356.7, -180.8] [-310.9, -227.7] | +21.8 [+11.8, +33.8] | 157.2 |
| rim_exact_m1_all_gbt | +4.3 [-2.7, +14.9] [-5.4, +15.5] | -258.1 [-348.7, -180.1] [-303.8, -221.4] | +3.5 [-4.2, +11.1] [-7.0, +10.9] | -258.9 [-351.9, -181.3] [-308.6, -224.5] | +23.6 [+16.2, +33.7] | 75.9 |
| rim_exact_m2_stac | +1.2 [-2.9, +13.2] [-11.1, +13.8] | -523.5 [-707.9, -361.9] [-616.1, -453.3] | +0.4 [-6.1, +10.5] [-11.7, +9.7] | -524.3 [-711.5, -362.9] [-619.5, -456.4] | +20.5 [+12.8, +35.0] | 1348.1 |
| rim_exact_m2_all_gbt | +5.5 [-0.2, +17.2] [-4.3, +17.0] | -519.3 [-704.9, -359.7] [-610.4, -448.1] | +4.6 [-2.9, +15.6] [-6.8, +13.6] | -520.1 [-707.4, -360.6] [-617.6, -450.6] | +24.8 [+16.7, +37.3] | 113.5 |
| rim_exact_m4_stac | +2.3 [-3.6, +14.9] [-13.9, +15.4] | -1047.1 [-1426.0, -723.8] [-1236.5, -910.4] | +1.5 [-7.6, +13.2] [-14.3, +11.3] | -1048.0 [-1428.2, -723.9] [-1239.5, -914.4] | +21.6 [+11.5, +37.5] | 715.6 |
| rim_exact_m4_all_gbt | +9.5 [+1.2, +19.4] [-6.0, +20.8] | -1040.0 [-1421.6, -719.8] [-1229.2, -902.9] | +8.6 [-2.7, +18.8] [-5.9, +17.1] | -1040.8 [-1422.7, -720.1] [-1234.2, -905.2] | +28.8 [+17.4, +40.9] | 121.7 |
| rim_disp_1mm_stac | -0.6 [-12.1, +6.3] [-16.3, +10.1] | -265.2 [-368.5, -182.4] [-323.7, -225.7] | -0.1 [-12.0, +5.0] [-13.8, +4.7] | -264.8 [-370.0, -185.1] [-324.5, -227.2] | +22.2 [+7.1, +30.7] | – |
| rim_disp_1mm_all_gbt | -3.7 [-11.3, +9.5] [-13.0, +11.2] | -268.4 [-364.2, -183.0] [-322.8, -223.9] | -3.2 [-11.8, +9.4] [-11.3, +7.1] | -267.9 [-366.9, -186.9] [-322.5, -226.7] | +19.1 [+9.4, +33.4] | – |
| rim_disp_3mm_stac | -1.6 [-8.6, +7.1] [-12.9, +10.8] | -259.0 [-353.0, -178.4] [-315.8, -216.8] | -1.1 [-8.4, +4.6] [-9.9, +5.1] | -258.5 [-355.3, -179.6] [-315.3, -220.6] | +21.2 [+11.0, +32.0] | – |
| rim_disp_3mm_all_gbt | -3.5 [-12.2, +8.6] [-11.7, +11.0] | -260.9 [-350.5, -183.6] [-315.7, -215.6] | -3.0 [-12.0, +7.4] [-10.8, +6.7] | -260.4 [-353.5, -184.8] [-315.3, -220.3] | +19.3 [+11.1, +31.6] | – |
| rim_disp_3mm_m2_stac | +2.5 [-10.4, +10.8] [-15.6, +17.2] | -507.1 [-703.7, -341.3] [-624.2, -428.3] | -4.3 [-12.8, +3.1] [-15.2, +4.7] | -513.9 [-708.0, -344.8] [-627.8, -434.4] | +19.9 [+6.3, +35.6] | – |
| rim_disp_3mm_m2_all_gbt | +4.2 [-13.7, +12.3] [-14.5, +18.3] | -505.4 [-700.7, -346.3] [-623.5, -424.8] | -2.6 [-16.2, +4.8] [-16.4, +9.0] | -512.2 [-704.1, -351.0] [-626.6, -431.5] | +21.5 [+7.2, +35.0] | – |
| rim_disp_3mm_m1_on_m2set_stac | +4.5 [-14.2, +10.5] [-16.2, +16.5] | -249.8 [-351.8, -172.1] [-313.9, -209.6] | -2.3 [-15.6, +3.0] [-15.7, +4.3] | -256.6 [-354.4, -178.4] [-317.1, -216.8] | +21.9 [+5.9, +33.4] | – |
| rim_disp_3mm_m1_on_m2set_all_gbt | +4.6 [-14.3, +14.1] [-12.2, +19.1] | -249.7 [-344.6, -175.3] [-309.8, -206.0] | -2.2 [-16.2, +6.3] [-14.6, +10.5] | -256.6 [-349.1, -181.0] [-316.1, -213.2] | +21.9 [+10.3, +35.8] | – |
| rim_disp_3mm_m3_stac | +1.8 [-7.8, +14.1] [-11.9, +19.7] | -761.7 [-1115.5, -492.5] [-930.3, -636.1] | -6.2 [-14.1, +5.1] [-16.0, +8.9] | -769.6 [-1123.3, -497.0] [-937.7, -642.3] | +16.6 [+5.7, +36.7] | – |
| rim_disp_3mm_m3_all_gbt | +1.2 [-9.4, +16.1] [-10.1, +18.6] | -762.3 [-1117.7, -494.6] [-929.4, -636.6] | -6.8 [-15.4, +7.4] [-18.0, +13.0] | -770.2 [-1124.3, -497.6] [-937.5, -642.7] | +16.1 [+4.3, +36.3] | – |
| rim_disp_3mm_m1_on_m3set_stac | +0.6 [-8.7, +13.3] [-12.3, +18.4] | -248.4 [-364.8, -160.9] [-306.9, -202.3] | -7.3 [-15.1, +3.4] [-15.5, +6.0] | -256.4 [-372.5, -166.2] [-309.9, -210.2] | +15.5 [+2.9, +36.0] | – |
| rim_disp_3mm_m1_on_m3set_all_gbt | +2.5 [-15.1, +16.6] [-8.5, +19.8] | -246.6 [-357.8, -166.3] [-302.3, -199.4] | -5.4 [-20.4, +7.4] [-13.8, +12.3] | -254.5 [-366.4, -170.8] [-308.7, -206.8] | +17.4 [+5.1, +35.9] | – |
| rim_disp_10mm_valid_stac | -8.4 [-13.0, +5.0] [-15.5, +7.8] | -271.9 [-367.5, -181.1] [-325.7, -226.1] | -7.9 [-12.3, +1.8] [-13.8, +2.9] | -271.4 [-371.9, -183.8] [-324.1, -227.9] | +14.4 [+8.7, +28.1] | – |
| rim_disp_10mm_valid_all_gbt | -3.2 [-11.1, +8.7] [-11.6, +11.0] | -266.7 [-363.1, -180.4] [-321.4, -221.7] | -2.7 [-11.1, +7.1] [-10.0, +7.5] | -266.2 [-368.6, -182.5] [-322.1, -222.5] | +19.7 [+11.4, +31.5] | – |
| rim_disp_10mm_subset_stac | +1.1 [-18.1, +17.3] [-20.2, +13.4] | -270.8 [-471.9, -164.1] [-358.8, -214.7] | +0.5 [-18.7, +7.7] [-16.1, +13.8] | -271.5 [-485.6, -165.9] [-358.4, -217.0] | +2.7 [-9.2, +28.1] | 575.6 |
| rim_disp_10mm_subset_all_gbt | -1.6 [-16.0, +19.4] [-17.3, +15.6] | -273.5 [-472.3, -160.1] [-358.8, -212.3] | -2.2 [-17.7, +8.6] [-14.0, +14.6] | -274.1 [-484.2, -161.7] [-358.9, -214.7] | +0.0 [-7.5, +30.1] | – |
| rim_geometry_pre_stac | -1.4 [-8.0, +9.6] [-11.5, +9.6] | -1.4 [-8.0, +9.6] [-11.5, +9.6] | -2.2 [-8.1, +1.7] [-10.4, +3.0] | -2.2 [-8.1, +1.7] [-10.4, +3.0] | +17.9 [+10.0, +30.9] | – |
| rim_geometry_pre_all_gbt | +0.8 [-10.3, +11.4] [-8.2, +11.7] | +0.8 [-10.3, +11.4] [-8.2, +11.7] | -0.0 [-10.3, +6.7] [-9.6, +6.8] | -0.0 [-10.3, +6.7] [-9.6, +6.8] | +20.1 [+14.1, +28.7] | – |

## DR-R1 laid out as numbers (twin error 3 mm)

Conditions: (1) q = .25 same-task AUROC minus retrained ActProbe > 0 with task-level interval excluding zero; (2) the same against SAFE-LSTM; (3) frontier against gate + timer + ActProbe alarm with rehearsal CHARGED at simulator real time > 0 with an interval excluding zero. Main reference = seed ensemble; seed mean in brackets.

| row | * | (1) value [task] | lower bound > 0 | (2) value [task] | lower bound > 0 | (3) value [task] [scene] | task lower > 0 | scene lower > 0 | seed-mean refs (1) / (2) / (3) |
|---|---|---|---|---|---|---|---|---|---|
| rim_disp_3mm_stac |  | +1.2 [-3.4, +5.4] | False | +2.6 [-6.5, +8.8] | False | -263.8 [-356.3, -182.6] [-318.8, -222.5] | False | False | +2.2 [-2.6, +6.1] / +3.6 [-5.4, +9.3] / -255.6 [-352.0, -176.1] |
| rim_disp_3mm_all_gbt | * | -1.5 [-5.8, +5.6] | False | -0.1 [-8.0, +6.9] | False | -265.7 [-355.0, -186.3] [-318.1, -221.4] | False | False | -0.5 [-4.2, +5.7] / +1.0 [-7.0, +7.3] / -257.5 [-351.0, -180.9] |
| rim_disp_3mm_m2_stac |  | +3.7 [-1.5, +10.7] | False | +5.1 [-2.8, +13.8] | False | -519.8 [-704.6, -346.4] [-627.6, -434.7] | False | False | +4.7 [-0.8, +10.7] / +6.3 [-1.2, +13.8] / -511.6 [-699.9, -340.1] |
| rim_disp_3mm_m2_all_gbt | * | +1.5 [-3.6, +10.1] | False | +2.9 [-4.5, +12.1] | False | -518.1 [-702.3, -351.6] [-627.5, -431.8] | False | False | +2.5 [-1.7, +9.8] / +4.1 [-2.8, +12.2] / -509.9 [-698.3, -345.9] |
| rim_disp_3mm_m3_stac |  | +6.4 [+1.6, +12.7] | True | +10.2 [+1.0, +18.8] | True | -764.1 [-1123.4, -495.4] [-935.8, -640.3] | False | False | +7.4 [+2.6, +12.9] / +11.4 [+2.7, +18.5] / -758.1 [-1114.7, -490.6] |
| rim_disp_3mm_m3_all_gbt | *(i) | +3.5 [-2.5, +14.1] | False | +7.3 [-1.3, +17.3] | False | -764.7 [-1121.9, -498.5] [-935.3, -638.3] | False | False | +4.6 [-0.9, +14.0] / +8.5 [+0.6, +16.8] / -758.7 [-1113.9, -493.6] |

## Q46 parts (a)-(f) as numbers

| part | row | * | quantity | value | [task] | [scene] | registered range | inside |
|---|---|---|---|---|---|---|---|---|
| (a) | rim_exact_m1_stac |  | d run25 vs ActProbe (ens); seed-mean reference +11.4 | +10.5 | [+8.4, +13.7] | [+5.3, +15.5] | >= 8 | inside |
| (b) | rim_disp_3mm_stac |  | d run25 vs ActProbe (ens); seed-mean reference +2.2 | +1.2 | [-3.4, +5.4] | [-4.3, +5.9] | +2 to +7 and task interval excluding zero | outside |
| (c) | rim_disp_3mm_m3_stac |  | run25(m = 3) - run25(m = 1), same episodes; m = 3 80.4, m = 1 78.2 | +2.2 | [+0.3, +4.1] | [-0.1, +5.2] | >= 2 | inside |
| (d) | rim_disp_3mm_m3_stac |  | run0 (prior only, q = 0) | 64.5 | [+57.4, +70.2] | [+54.8, +74.3] | 60 to 68 | inside |
| (e) | rim_disp_3mm_m3_stac |  | frontier free vs gate + timer + ActProbe (ens) | -0.6 | [-13.6, +8.9] | [-15.6, +13.3] | +2 to +8 | outside |
| (e) | rim_disp_3mm_m3_stac |  | frontier charged vs gate + timer + ActProbe (ens) | -764.1 | [-1123.4, -495.4] | [-935.8, -640.3] | -2 to +5 | outside |
| (f) | rim_geometry_pre_stac vs rim_disp_3mm_stac |  | gain over STAC-Single at q .25: geometry prior vs one 3 mm rehearsal; 3 mm gain +1.3, half of it +0.6; each row on its own episodes (development convention) | +1.4 | [-0.4, +2.8] | [–] | geometry < 0.5 x (3 mm gain) | outside |
| (f) | rim_geometry_pre_on_3mmset_stac vs rim_disp_3mm_stac |  | gain over STAC-Single at q .25: geometry prior vs one 3 mm rehearsal; 3 mm gain +1.3, half of it +0.6; same episodes | +1.6 | [-0.6, +3.2] | [–] | geometry < 0.5 x (3 mm gain) | outside |
| (a) | rim_exact_m1_all_gbt | * | d run25 vs ActProbe (ens); seed-mean reference +10.0 | +9.2 | [+6.2, +14.5] | [+4.2, +14.1] | >= 8 | inside |
| (b) | rim_disp_3mm_all_gbt | * | d run25 vs ActProbe (ens); seed-mean reference -0.5 | -1.5 | [-5.8, +5.6] | [-7.2, +3.9] | +2 to +7 and task interval excluding zero | outside |
| (c) | rim_disp_3mm_m3_all_gbt | * | run25(m = 3) - run25(m = 1), same episodes; m = 3 77.5, m = 1 75.0 | +2.5 | [+1.6, +3.7] | [-0.1, +5.5] | >= 2 | inside |
| (d) | rim_disp_3mm_m3_all_gbt | * | run0 (prior only, q = 0) | 64.5 | [+57.4, +70.2] | [+54.8, +74.3] | 60 to 68 | inside |
| (e) | rim_disp_3mm_m3_all_gbt | * | frontier free vs gate + timer + ActProbe (ens) | -1.2 | [-15.6, +10.4] | [-15.6, +13.0] | +2 to +8 | outside |
| (e) | rim_disp_3mm_m3_all_gbt | * | frontier charged vs gate + timer + ActProbe (ens) | -764.7 | [-1121.9, -498.5] | [-935.3, -638.3] | -2 to +5 | outside |
| (f) | rim_geometry_pre_all_gbt vs rim_disp_3mm_all_gbt | * | gain over STAC-Single at q .25: geometry prior vs one 3 mm rehearsal; 3 mm gain -1.4, half of it -0.7; each row on its own episodes (development convention) | -4.0 | [-9.7, +4.9] | [–] | geometry < 0.5 x (3 mm gain) | inside |
| (f) | rim_geometry_pre_on_3mmset_all_gbt vs rim_disp_3mm_all_gbt | * | gain over STAC-Single at q .25: geometry prior vs one 3 mm rehearsal; 3 mm gain -1.4, half of it -0.7; same episodes | -3.8 | [-9.9, +6.1] | [–] | geometry < 0.5 x (3 mm gain) | inside |

## Development vs locked scenes (frozen rows; development = cross-fitted, rim_dev.md)

| row | dev eps / scenes | locked eps / scenes | q = 0 dev / locked | q = .25 dev / locked | d STAC q .25 dev / locked | frontier free vs STAC dev / locked | charged vs STAC dev / locked | far sd dev / locked |
|---|---|---|---|---|---|---|---|---|
| rim_exact_m1_stac | 1760 / 320 | 990 / 180 | 74.3 / 74.7 | 80.8 / 82.0 | +10.6 / +9.7 | +6.6 / +1.7 | -180.6 / -260.7 | 14.2 / 21.3 |
| rim_exact_m1_all_gbt | 1760 / 320 | 990 / 180 | 74.3 / 74.7 | 81.0 / 80.6 | +10.8 / +8.4 | +8.8 / +3.5 | -178.4 / -258.9 | 15.7 / 21.3 |
| rim_exact_m2_stac | 1760 / 320 | 990 / 180 | 79.2 / 79.1 | 83.4 / 84.2 | +13.2 / +11.9 | +7.7 / +0.4 | -366.6 / -524.3 | 15.2 / 22.5 |
| rim_exact_m2_all_gbt | 1760 / 320 | 990 / 180 | 79.2 / 79.1 | 82.8 / 83.0 | +12.7 / +10.7 | +8.4 / +4.6 | -365.9 / -520.1 | 16.4 / 24.9 |
| rim_exact_m4_stac | 1760 / 320 | 990 / 180 | 83.2 / 83.0 | 85.7 / 86.3 | +15.5 / +14.0 | +11.1 / +1.5 | -737.6 / -1048.0 | 17.2 / 21.9 |
| rim_exact_m4_all_gbt | 1760 / 320 | 990 / 180 | 83.2 / 83.0 | 85.2 / 85.7 | +15.0 / +13.4 | +12.7 / +8.6 | -735.9 / -1040.8 | 18.7 / 24.8 |
| rim_disp_1mm_stac | 1440 / 320 | 810 / 180 | 69.1 / 65.1 | 78.3 / 79.0 | +7.8 / +7.9 | +9.2 / -0.1 | -166.3 / -264.8 | 16.8 / 25.0 |
| rim_disp_1mm_all_gbt | 1440 / 320 | 810 / 180 | 69.1 / 65.1 | 77.7 / 76.4 | +7.3 / +5.2 | +7.7 / -3.2 | -167.8 / -267.9 | 18.8 / 25.7 |
| rim_disp_3mm_stac | 1440 / 320 | 810 / 180 | 61.1 / 57.5 | 72.8 / 72.4 | +2.4 / +1.3 | +6.0 / -1.1 | -170.4 / -258.5 | 18.5 / 26.9 |
| rim_disp_3mm_all_gbt | 1440 / 320 | 810 / 180 | 61.1 / 57.5 | 73.1 / 69.8 | +2.6 / -1.4 | +8.4 / -3.0 | -167.9 / -260.4 | 18.8 / 26.7 |
| rim_disp_3mm_m2_stac | 796 / 227 | 630 / 180 | 65.5 / 60.6 | 74.2 / 75.5 | +5.4 / +2.4 | +5.0 / -4.3 | -345.9 / -513.9 | 25.9 / 30.4 |
| rim_disp_3mm_m2_all_gbt | 796 / 227 | 630 / 180 | 65.5 / 60.6 | 75.1 / 73.3 | +6.3 / +0.2 | +7.7 / -2.6 | -343.3 / -512.2 | 23.3 / 21.8 |
| rim_disp_3mm_m1_on_m2set_stac | 796 / 227 | 630 / 180 | 62.0 / 57.1 | 70.9 / 74.6 | +2.1 / +1.4 | +6.3 / -2.3 | -169.8 / -256.6 | 25.6 / 31.9 |
| rim_disp_3mm_m1_on_m2set_all_gbt | 796 / 227 | 630 / 180 | 62.0 / 57.1 | 73.2 / 70.9 | +4.4 / -2.2 | +5.6 / -2.2 | -170.6 / -256.6 | 22.1 / 22.3 |
| rim_disp_10mm_subset_stac | 763 / 170 | 352 / 78 | 58.7 / 50.5 | 70.4 / 65.3 | +3.0 / +1.7 | +5.9 / +0.5 | -185.4 / -271.5 | 28.2 / 20.1 |
| rim_disp_10mm_subset_all_gbt | 763 / 170 | 352 / 78 | 58.7 / 50.5 | 70.4 / 63.3 | +3.0 / -0.3 | +10.0 / -2.2 | -181.3 / -274.1 | 28.2 / 20.5 |
| rim_geometry_pre_stac | 1760 / 320 | 990 / 180 | 53.6 / 54.5 | 70.8 / 73.7 | +0.6 / +1.4 | +2.6 / -2.2 | +2.6 / -2.2 | 20.3 / 25.6 |
| rim_geometry_pre_all_gbt | 1760 / 320 | 990 / 180 | 47.5 / 45.5 | 71.1 / 68.3 | +0.9 / -4.0 | +7.1 / -0.0 | +7.1 / -0.0 | 18.5 / 26.0 |

Rows evaluated on locked scenes with the parameters of another frozen row: disp_3mm_m3 (3 mm m = 2 row), disp_3mm_m1_on_m3set (3 mm m = 1 row), disp_10mm_valid (10 mm subset row), geometry_pre_on_3mmset (geometry row).

## Episode sets, units, unseen-locked tasks

- unseen-locked tasks (no development episode; pooled task rate): ['nom_long/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket', 'nom_long/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_caddy']
- set0: first source exact_m1, 990 episodes, units ['seen_0', 'seen_1', 'seen_2', 'seen_3', 'seen_4'], bootstrap seed 20262218
- set1: first source disp_1mm, 810 episodes, units ['seen_0', 'seen_1', 'seen_2', 'seen_3', 'seen_4'], bootstrap seed 20262221
- set2: first source disp_3mm_m2, 630 episodes, units ['seen_0', 'seen_1', 'seen_2', 'seen_3', 'seen_4'], bootstrap seed 20262223
- set3: first source disp_3mm_m3, 450 episodes, units ['seen_0', 'seen_1', 'seen_2', 'seen_3', 'seen_4'], bootstrap seed 20262225
- set4: first source disp_10mm_subset, 352 episodes, units ['seen_0', 'seen_1', 'seen_2', 'seen_3', 'seen_4'], bootstrap seed 20262228

## Files

- RESULT.json md5 76b816f2c33c56eecf07ad6e6fdaab8a
- no file over 5 MB

## Uncommitted files (results/ is gitignored; the checkpoint's selection rule scripts/git_select.py commits only .md and small text files at most two levels below results/, so these stay on disk only) — md5

- results/method_own/eval_rim/run.log: 3608eaead19db6e2876b9b6f2beecd8e
- results/method_own/eval_rim/scores/episodes.tsv: d03ebf6dcffad1a7ba187e3b5876b796
- results/method_own/eval_rim/scores/evidence.npz: 6f439063a9c3a9d47bbf85654e35a23a
- results/method_own/eval_rim/scores/references.npz: 0ca177c1dee4a9336f954bcb650d591e
- results/method_own/eval_rim/scores/row_rim_disp_10mm_subset_all_gbt.npz: 799353e7a067b458c6353557432a2f48
- results/method_own/eval_rim/scores/row_rim_disp_10mm_subset_stac.npz: 3ca4cd17baa7fb63591aa59dfc7a6ec4
- results/method_own/eval_rim/scores/row_rim_disp_10mm_valid_all_gbt.npz: 0cbec38f55b212cae60e69d52d26ee1c
- results/method_own/eval_rim/scores/row_rim_disp_10mm_valid_stac.npz: 4fb439e58c8126aab44a1ce3efb38b81
- results/method_own/eval_rim/scores/row_rim_disp_1mm_all_gbt.npz: 928776c42c7780d2a66624c2ea3614e1
- results/method_own/eval_rim/scores/row_rim_disp_1mm_stac.npz: 5e1a0f9689bb1b42c7c374c0a75a8410
- results/method_own/eval_rim/scores/row_rim_disp_3mm_all_gbt.npz: 302f3609b297d27d243029fc3b7fd634
- results/method_own/eval_rim/scores/row_rim_disp_3mm_m1_on_m2set_all_gbt.npz: 3cc1249132cd281990f6f63123bf4ac9
- results/method_own/eval_rim/scores/row_rim_disp_3mm_m1_on_m2set_stac.npz: d0589bc771d7dd81fa15fabdabcbe38d
- results/method_own/eval_rim/scores/row_rim_disp_3mm_m1_on_m3set_all_gbt.npz: b217764044fdfbf646dccaf34805f16a
- results/method_own/eval_rim/scores/row_rim_disp_3mm_m1_on_m3set_stac.npz: b50f5754831b26c304930d30a99cde3f
- results/method_own/eval_rim/scores/row_rim_disp_3mm_m2_all_gbt.npz: a10ea7a527948fd0fc6f9b5e2919c234
- results/method_own/eval_rim/scores/row_rim_disp_3mm_m2_stac.npz: fea5eed5dad188af0eced1864e54b676
- results/method_own/eval_rim/scores/row_rim_disp_3mm_m3_all_gbt.npz: 0cdb06ca40a1b683a3710623ce1ea205
- results/method_own/eval_rim/scores/row_rim_disp_3mm_m3_stac.npz: b6f3fead389cd7927574316b742644d1
- results/method_own/eval_rim/scores/row_rim_disp_3mm_stac.npz: 3c41ba49eae12f591bfeb87568c94f94
- results/method_own/eval_rim/scores/row_rim_exact_m1_all_gbt.npz: 5de545421b440634e4ce0cc113707326
- results/method_own/eval_rim/scores/row_rim_exact_m1_stac.npz: 78caff970c83d978e88a2059367ee94e
- results/method_own/eval_rim/scores/row_rim_exact_m2_all_gbt.npz: 149bf7a3b44118d125dc4e58cfd7af2b
- results/method_own/eval_rim/scores/row_rim_exact_m2_stac.npz: 5f2a28ad4bb540b1e05c8f564e272b9c
- results/method_own/eval_rim/scores/row_rim_exact_m4_all_gbt.npz: b93a3703c23ac86c8c293c7982054c5b
- results/method_own/eval_rim/scores/row_rim_exact_m4_stac.npz: bc5195b744df9ee2e25eae3b856bf2be
- results/method_own/eval_rim/scores/row_rim_geometry_pre_all_gbt.npz: a6e9c63f364278b2c22e9ab8103879d2
- results/method_own/eval_rim/scores/row_rim_geometry_pre_on_3mmset_all_gbt.npz: fe761f351709bc69e194a29816175b59
- results/method_own/eval_rim/scores/row_rim_geometry_pre_on_3mmset_stac.npz: 8f06a8224651be47462eb7567a104ff3
- results/method_own/eval_rim/scores/row_rim_geometry_pre_stac.npz: 8ce9db2c5554310277adf2ddd3584218
