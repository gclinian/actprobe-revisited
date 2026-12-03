# Q59: ActProbe vs the training-free alarm on unseen LIBERO-10 tasks — π0 and the SmolVLA LIBERO-10 anchor

[exp-P2F]. Prediction Q59 (`predictions.tsv`, registered at 13abd13; `rounds/09/REPORT.md` §1j).

## Fixed before any fit (written 2026-11-21 14:20, before the first ActProbe fit of Q59; committed with the fold files)

**Data.**
- π0: `data/pi0_nominal/campaign3b_valid` (valid set of 13:54, builder `g0f_pi0_build_valid.py`), read only through
  `src/method_own/q59_valid.py`.
  - 1,500 records, all gpu = '1', 1,500 unique keys equal to the plan; 868 failures.
  - Every symlink target lies in `campaign3b/` or `campaign3b_gpu1/`.
  - The meta of every file says pi0 / lean / replan 5 / chunk 50.
  - Record by record (key, success, T, n_calls, end_reason, gpu, sw_id, seed, init), the valid set is identical to
    the GPU-1 records counted by the feasibility study (`scripts/p2_counts.py`): 0 records differ, so **the
    feasibility counts are unchanged**.
- SmolVLA anchor: `data/smolvla_nominal/campaign1_valid`, LIBERO-10 only (1,000 episodes), through the harness store
  `cache/e3`.

**Features (π0, `scripts/q59_features.py` -> `cache/q59/pi0`, `src/method_own/q59_store.py`).** Computed by
`rep_features.chunk_scores(chunks_env, r = 5)`, unchanged.
- Per call k: tce_k = chunk-overlap error over 45 × 7 (env units), and acm_k = RMS of the 5 executed actions.
- STAC-Single = cumsum(tce) (`variants.StacSingle`).
- ActProbe input = [acm, tce], plus the call index / 100 and the stored 1024-d instruction embedding by task; the
  z-scoring happens inside the official training core, fitted on the **training part only**.
- Checks:
  - call_t every 5 steps;
  - K = ceil(T / 5) ≤ 100, and failures have K = 100;
  - the executed actions equal `chunks_env[k, 0, :5]` (≤ 1e-3).
- Anchor: the own-audit dataset (R = 10, 40-step overlap, ≤ 50 calls) for ActProbe, as J7, and the harness store for
  STAC-Single.

**Folds (`scripts/q59_folds.py`).**
- **R′** = `folds.suite_folds`, unchanged.
  - The test tasks are the SmolVLA harness's LIBERO-10 groups, checked equal.
  - Training tasks: the other 8. Their scenes (all noise seeds of a scene together) are split 70 / 30 per (task,
    scene-outcome pattern) with `random.Random(fold)`.
  - For SmolVLA, R′ equals `results/own/audit/folds/libero_10` (checked). No scene lies on two sides (checked).
- **C′** = R′ restricted to the 6 tasks left after the Q58 rule: validation tasks at positions (2f) mod 8 and
  (2f + 1) mod 8 of the sorted training tasks. Validation = R′'s validation scenes of those 6 tasks.
- **T′** = C′'s training episodes, with validation = all episodes of the 2 validation tasks.

Tasks: K3 = KITCHEN_SCENE3 (stove + moka pot), K4 (bowl in drawer), K6 (mug in microwave), K8 (both moka pots),
LR1 (soup + cream cheese), LR2a (soup + tomato sauce), LR2b (cream cheese + butter), LR5 (two mugs), LR6 (mug +
pudding), S1 = STUDY_SCENE1 (book). Counts are n / failures.

| fold | test tasks | validation tasks C′ / T′ (positions) | π0 R′ train, val, test | π0 C′ train, val | π0 T′ val | SmolVLA R′ train, val, test | SmolVLA C′ train, val | SmolVLA T′ val |
|---|---|---|---|---|---|---|---|---|
| unseen_0 | LR5, LR6 | K3, K4 (0, 1) | 789/414, 411/209, 300/245 | 591/367, 309/183 | 300/73 | 542/139, 258/73, 200/100 | 406/133, 194/67 | 200/12 |
| unseen_1 | K4, LR2a | K8, LR1 (2, 3) | 795/478, 405/233, 300/157 | 597/330, 303/161 | 300/220 | 540/165, 260/84, 200/63 | 404/103, 196/56 | 200/90 |
| unseen_2 | K8, LR1 | LR2b, LR5 (4, 5) | 792/433, 408/215, 300/220 | 594/296, 306/149 | 300/203 | 540/144, 260/78, 200/90 | 404/104, 196/57 | 200/61 |
| unseen_3 | K3, K6 | LR6, S1 (6, 7) | 792/515, 408/252, 300/101 | 591/388, 309/192 | 300/187 | 542/186, 258/93, 200/33 | 408/143, 192/71 | 200/65 |
| unseen_4 | LR2b, S1 | K3, K4 (0, 1) | 792/484, 408/239, 300/145 | 594/437, 306/213 | 300/73 | 540/190, 260/96, 200/26 | 404/184, 196/90 | 200/12 |

Under T′, the anchor's validation sets of folds 0 and 4 hold only 12 failures (K3 and K4: 7 + 5 failures in 200
episodes).

**ActProbe.**
- Variant `full`, seeds 0–2, CPU, 1 thread. `scripts/q59_actprobe_train.py` is a copy of `ownaudit_train.py`; its
  docstring lists every change:
  - the policy / protocol fold source;
  - the episode source: own-audit dataset for SmolVLA, Q59 store for π0;
  - the partition check: disjoint parts instead of "union = all episodes";
  - the output directory;
  - CPU only, with no trim guard or GPU slot.
- Training-episode order: the fold file's **sorted ids**. Early stopping / model selection uses the validation part.
- Ensemble = the mean per-call score of the three seeds. 45 fits per policy: anchor first, then π0.

**Decision and metrics (`scripts/q59_eval.py`, functions of `scripts/e3_eval.py` / `src/method_own`, unchanged).**
- **Gate:** off (unseen protocol).
- **Timer:** pooled quantiles of the success lengths of the **training part** in every protocol, as in Q58.
- **Threshold tau:** split-conformal on the whole-episode maxima of the validation successes. Rule parameters are
  chosen on validation at the budgets 1–15 %, then evaluated on test.
- **Frontier:** DR-M5; mean over realised loss 3–12 %, at 5 %, at 10 %.
- **Bootstrap:** task-level (10 tasks) and scene-level draws, 2,000 draws, seed BOOT_SEED + 7 + 0 + 50 — the seed of
  the round-7 LIBERO-10 unseen cell.
- **False-alarm rate:** target 15 %. tau from the q = .25 window maxima of the validation successes; rate on the
  test successes; per-task sd over tasks with ≥ 5 test successes; also per fold.
- **Same-task still-running AUROC:** at q = .25 and .50, task-level intervals.
- **Paired T′ − C′ interval of ActProbe's level:** the same draws (the scene sets of the columns are identical), *not
  registered*.

**Self-test (`scripts/q59_selftest.py`, before anything on π0).** The evaluation path of `q59_eval.py` reproduces the
round-7 SmolVLA LIBERO-10 cells of `RESULT.json` from the stored scores (STAC-Single, ActProbe ens, all_gbt), in both
protocols:
- unseen: 162 frontier numbers and 57 panel numbers;
- seen: 162 and 57;
- all equal, max |diff| 0; the STAC-Single variant equals the saved scores.

Two quantities are not reproducible this way, for a reason that matters for reading part (a):
- **False-alarm rates.** In the round-7 panel, the per-suite false-alarm rate calibrates tau on the validation
  successes of **all four suites** (`e3_eval.panel` passes `folds[f]["val"]` unrestricted to `MO.alarms`). Q59 has one
  suite, so its tau comes from LIBERO-10's validation successes. On the same round-7 scores, LIBERO-10 unseen:

  | | round-7 tau (four-suite validation) | LIBERO-10-only tau |
  |---|---|---|
  | ActProbe | 63.1 % | 19.8 % |
  | STAC-Single | 40.6 % | 16.1 % |
  | all_gbt | 38.4 % | 10.0 % |

  The registered 37.5 % (four-suite mean) and Q58's part (a) are rates of that cross-suite calibration. Q59's rates
  are within-suite. The registered text ("thresholds on the validation part") leaves only this one definition for a
  single-suite protocol, so this is not a deviation. But the SmolVLA 37.5 % is not the like-for-like reference for
  (a) and (f).
- **paper_prior.** Its task prior for unseen tasks falls back to the pooled training failure rate of all suites.

**Deviations from the registered text:** none.

## Results (run token c0b468e, evaluated 2026-11-21 14:50, HEAD c04f10b)

### Frontier levels (timer + X alarm; timer alone), mean over realised loss 3–12 %, unseen folds

| policy | protocol | timer + ActProbe (ens) | timer + STAC-Single | timer alone | STAC − ActProbe 3–12 % [task] [scene] | at 5 % [task] | at 10 % [task] |
|---|---|---|---|---|---|---|---|
| π0 | R′ | 24.7 | 27.0 | 13.8 | +2.2 [-7.8, +10.5] [-2.1, +5.7] | +7.5 [-9.9, +11.5] | +1.5 [-8.6, +12.1] |
| π0 | C′ | 24.0 | 25.1 | 12.4 | +1.1 [-6.6, +8.7] [-2.0, +4.2] | +2.2 [-8.7, +11.5] | +2.2 [-7.1, +9.4] |
| π0 | T′ | 19.5 | 24.1 | 12.4 | +4.6 [-4.7, +6.2] [-3.5, +7.2] | +2.0 [-7.7, +11.1] | +9.5 [-7.0, +8.2] |
| SmolVLA LIBERO-10 anchor | R′ | 44.5 | 41.1 | 19.0 | -3.4 [-5.1, +3.8] [-5.4, +3.4] | -4.1 [-6.2, +7.4] | +0.1 [-10.5, +9.4] |
| SmolVLA LIBERO-10 anchor | C′ | 43.7 | 35.7 | 16.1 | -8.0 [-11.0, +3.1] [-12.7, +1.9] | -7.0 [-11.2, +10.1] | -15.9 [-18.1, +5.0] |
| SmolVLA LIBERO-10 anchor | T′ | 44.0 | 45.2 | 16.1 | +1.2 [-6.0, +5.7] [-5.6, +3.6] | +2.6 [-7.3, +10.0] | +1.3 [-11.9, +6.9] |

### False alarms at the 15 % target (test successes; tau from the validation successes, LIBERO-10 only) and realised loss at the 10 % budget

| policy | protocol | detector | FAR | per-task sd | FAR per fold (0–4) | realised loss at 10 % budget | failing time saved at 10 % budget |
|---|---|---|---|---|---|---|---|
| π0 | R′ | ActProbe (ens) | 6.2 | 16.8 | 3.6 / 6.3 / 25.0 / 4.0 / 0.0 | 13.1 | 39.0 |
| π0 | R′ | STAC-Single | 13.3 | 22.4 | 40.0 / 5.6 / 28.8 / 14.6 / 1.3 | 10.6 | 32.9 |
| π0 | R′ | timer alone | – | – | – | 11.9 | 24.5 |
| π0 | C′ | ActProbe (ens) | 17.4 | 34.2 | 25.5 / 0.0 / 40.0 / 32.2 / 0.0 | 15.7 | 36.4 |
| π0 | C′ | STAC-Single | 11.2 | 23.6 | 38.2 / 6.3 / 31.2 / 8.0 / 0.0 | 10.1 | 31.1 |
| π0 | C′ | timer alone | – | – | – | 12.0 | 23.6 |
| π0 | T′ | ActProbe (ens) | 29.3 | 28.7 | 45.5 / 1.4 / 26.2 / 54.8 / 18.1 | 12.8 | 33.3 |
| π0 | T′ | STAC-Single | 34.0 | 34.1 | 40.0 / 2.8 / 18.8 / 84.9 / 3.2 | 22.6 | 33.8 |
| π0 | T′ | timer alone | – | – | – | 12.0 | 23.6 |
| SmolVLA LIBERO-10 anchor | R′ | ActProbe (ens) | 6.8 | 7.7 | 8.0 / 4.4 / 16.4 / 6.6 / 2.3 | 8.3 | 51.8 |
| SmolVLA LIBERO-10 anchor | R′ | STAC-Single | 16.1 | 16.2 | 39.0 / 4.4 / 30.9 / 10.2 / 8.6 | 8.4 | 51.1 |
| SmolVLA LIBERO-10 anchor | R′ | timer alone | – | – | – | 11.8 | 28.2 |
| SmolVLA LIBERO-10 anchor | C′ | ActProbe (ens) | 5.8 | 7.6 | 7.0 / 2.9 / 16.4 / 4.8 / 1.7 | 9.2 | 53.4 |
| SmolVLA LIBERO-10 anchor | C′ | STAC-Single | 13.2 | 16.1 | 25.0 / 4.4 / 36.4 / 3.6 / 8.0 | 15.1 | 49.7 |
| SmolVLA LIBERO-10 anchor | C′ | timer alone | – | – | – | 13.2 | 29.7 |
| SmolVLA LIBERO-10 anchor | T′ | ActProbe (ens) | 29.8 | 39.7 | 7.0 / 2.2 / 14.5 / 100.0 / 6.9 | 29.9 | 57.2 |
| SmolVLA LIBERO-10 anchor | T′ | STAC-Single | 23.1 | 23.5 | 64.0 / 3.6 / 22.7 / 24.0 / 14.4 | 12.5 | 53.6 |
| SmolVLA LIBERO-10 anchor | T′ | timer alone | – | – | – | 11.5 | 24.1 |

### Same-task still-running AUROC (unseen test folds; [task-level interval])

| policy | protocol | ActProbe q .25 | STAC-Single q .25 | STAC − ActProbe q .25 [task] | ActProbe q .50 | STAC-Single q .50 | STAC − ActProbe q .50 [task] |
|---|---|---|---|---|---|---|---|
| π0 | R′ | 59.1 [+53.7, +65.2] | 64.5 [+55.9, +72.8] | +5.3 [-2.7, +14.1] | 73.4 [+63.6, +79.6] | 74.1 [+64.4, +81.2] | +0.7 [-3.5, +4.6] |
| π0 | C′ | 58.3 [+50.8, +66.3] | 64.5 [+55.9, +72.8] | +6.2 [-1.3, +14.1] | 74.9 [+63.9, +81.4] | 74.1 [+64.4, +81.2] | -0.8 [-5.4, +3.5] |
| π0 | T′ | 60.0 [+53.7, +66.9] | 64.5 [+55.9, +72.8] | +4.4 [-1.0, +10.6] | 74.7 [+62.2, +82.6] | 74.1 [+64.4, +81.2] | -0.5 [-4.6, +4.1] |
| SmolVLA LIBERO-10 anchor | R′ | 70.4 [+62.8, +78.2] | 69.7 [+60.4, +79.5] | -0.7 [-5.1, +3.3] | 82.8 [+73.0, +91.0] | 83.0 [+70.2, +93.6] | +0.2 [-3.0, +3.4] |
| SmolVLA LIBERO-10 anchor | C′ | 70.5 [+62.4, +78.7] | 69.7 [+60.4, +79.5] | -0.8 [-4.8, +3.0] | 82.7 [+72.3, +91.6] | 83.0 [+70.2, +93.6] | +0.2 [-2.4, +3.2] |
| SmolVLA LIBERO-10 anchor | T′ | 70.5 [+62.6, +78.6] | 69.7 [+60.4, +79.5] | -0.8 [-4.9, +3.0] | 82.1 [+71.7, +91.0] | 83.0 [+70.2, +93.6] | +0.9 [-2.0, +4.1] |

### ActProbe's selected epochs (epochs run / selected; seeds 0, 1, 2)

| policy | protocol | unseen_0 | unseen_1 | unseen_2 | unseen_3 | unseen_4 |
|---|---|---|---|---|---|---|
| π0 | R′ | 205/155, 190/140, 215/165 | 175/125, 150/100, 290/240 | 270/220, 240/190, 110/60 | 195/145, 60/10, 60/10 | 65/15, 240/190, 105/55 |
| π0 | C′ | 60/10, 55/5, 55/5 | 185/135, 195/145, 60/10 | 220/170, 115/65, 255/205 | 185/135, 185/135, 205/155 | 305/255, 160/110, 130/80 |
| π0 | T′ | 55/5, 60/10, 55/5 | 60/10, 55/5, 55/5 | 55/5, 55/5, 55/5 | 60/10, 60/10, 80/30 | 70/20, 65/15, 65/15 |
| SmolVLA LIBERO-10 anchor | R′ | 80/30, 95/45, 235/185 | 65/15, 70/20, 285/235 | 60/10, 65/15, 70/20 | 105/55, 70/20, 100/50 | 140/90, 80/30, 95/45 |
| SmolVLA LIBERO-10 anchor | C′ | 70/20, 75/25, 85/35 | 70/20, 65/15, 90/40 | 65/15, 80/30, 65/15 | 75/25, 75/25, 120/70 | 145/95, 90/40, 80/30 |
| SmolVLA LIBERO-10 anchor | T′ | 150/100, 55/5, 100/50 | 60/10, 65/15, 75/25 | 100/50, 55/5, 130/80 | 75/25, 80/30, 70/20 | 140/90, 135/85, 60/10 |

### Paired T′ − C′ of the frontier levels (same task draws; NOT registered)

| policy | same scene sets (draws identical) | ActProbe | STAC-Single | timer alone |
|---|---|---|---|---|
| π0 | True | -4.5 [-13.9, +9.3] | -1.0 [-10.0, +6.9] | +0.0 [-4.7, +4.6] |
| SmolVLA LIBERO-10 anchor | True | +0.4 [-9.8, +5.2] | +9.6 [-7.4, +11.1] | +0.0 [-6.9, +4.0] |

### Q59 as numbers (registered ranges; inside / outside computed mechanically)

| part | quantity | value | registered range | inside |
|---|---|---|---|---|
| (a) | pi0 R': ActProbe FAR at the 15 % target; STAC-Single FAR | 6.2 ; 13.3 | ActProbe >= 25; STAC-Single in [8, 25] | OUTSIDE (each: outside, inside) |
| (b) | pi0: ActProbe FAR C' - T' | -11.9 (17.4 − 29.3) | >= 5 | OUTSIDE |
| (c) | pi0/R: frontier STAC-Single - ActProbe (3-12 %) | +2.2 [-7.8, +10.5] | [-4, +10] and task interval includes 0 | inside |
| (d) | pi0/T: frontier STAC-Single - ActProbe (3-12 %) | +4.6 [-4.7, +6.2] | [-6, +6] and task interval includes 0 | inside |
| (e) | pi0 R': same-task still-running AUROC q .25, STAC-Single - ActProbe | +5.3 [-2.7, +14.1] | |value| <= 5 or task interval includes 0 | inside |
| (f) | anchor SmolVLA LIBERO-10 R': ActProbe FAR; frontier STAC-Single - ActProbe | 6.8 ; -3.4 [-5.1, +3.8] | FAR >= 25; frontier in [-6, +10] with task interval including 0 | OUTSIDE (each: outside, inside) |

### Notes (facts of this run)

- **One run.** Token c0b468e; 90 ActProbe fits (45 anchor, then 45 π0), all exit 0; one evaluation (14:50), nothing
  refitted. HEAD at evaluation: c04f10b (other agents' commits after the token).
  - Scores: `results/method_own/q59/scores/`. Runs: `results/method_own/q59/runs/<policy>/<protocol>/`.
  - Per-draw levels: `results/method_own/q59/per_draw_{pi0,smolvla}.npz`. Logs: `logs/q59/`.
- **Consistency with round 7.** The anchor's R′ folds are the round-7 LIBERO-10 folds, and STAC-Single's scores are
  the same, so the anchor's R′ levels of STAC-Single (41.1) and of the timer alone (19.0) equal the round-7 LIBERO-10
  cell. ActProbe trained on LIBERO-10 only reaches 44.5 on the anchor's R′; trained on all40 in round 7 it reached
  40.5.
- **The anchor's R′ false-alarm rate depends on the calibration.** It is 6.8 % with the within-suite calibration.
  The all40-trained probe of round 7 gives 19.8 % with a LIBERO-10-only tau and 63.1 % with round 7's four-suite tau;
  see the definitional note above.
- **Direction of (b).** On π0, the false-alarm rate rises from C′ to T′ for both detectors (ActProbe 17.4 → 29.3,
  STAC-Single 11.2 → 34.0), mostly in folds 0 and 3. Per fold, the rate under T′ ranges from 1.4 % to 84.9 %.
- **Anchor T′, fold 3.** ActProbe has a 100 % false-alarm rate on the test tasks (K3, K6) with tau calibrated on LR6
  and S1.
- **ActProbe under T′ stops very early.** On π0 the selected epoch is 5–30 in every fold.
- **Points outside their own intervals.** Several point values at 5 % / 10 % lie outside their own task-level
  percentile intervals, e.g. π0 T′ at 10 %: +9.5 [−7.0, +8.2]. This is a property of the registered procedure:
  parameters are re-chosen per draw, and draw 0 is not the centre of the draws.
- **Same-task AUROC.** STAC-Single's values are identical in R′, C′ and T′ (same scores, same test folds), as
  expected.
