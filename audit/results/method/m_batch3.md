# Screening batch 3 (exp-M0) — development protocol v3 (DR-M4)

Batch commit (`git_checkpoint.sh` before the batch): **e4c84ea**. Registered prediction: **Q37** (`predictions.tsv`, commit 351bbeb, lead's). Decision rule: **DR-M4**. No test-fold read at all in this batch (lock below). Variants: 8 (+ 4 reference / time-term rows). Values x100 / %.

## Summary (written after reading the results; development data under protocol v3 only)

- **Screened:** 8 variants (7 re-screens + gbt_offset_exact) + 4 reference rows in one batch (commit **e4c84ea**),
  plus the decision-rule comparison (`rule_rc_v3.md`) and the learning-curve DIAGNOSTIC (`lcurve_v3.md`, promotes
  nothing). All within the 60-minute budget (largest: gbt_offset_exact 3,077 CPU-s); no errors.
- **Protocol v3 data:** 31–36 % of the episodes locked (subset of the v2 lock, asserted); development pairs (RUN q .25)
  seen / unseen: π0 1,474 / 3,945, OpenVLA 2,962 / 7,920, GR00T 86,027 / 239,458, π0.5-S 4,363 / 11,996, π0.5-L
  1,458 / 3,906 — 4–10× the v2 numbers. Lookup table 50.00 / 50.00. Fit part of a unit (mean, seen): π0 / OpenVLA
  120 episodes, GR00T 1,139, π0.5-S 300, π0.5-L 60 — about 1.5× v2, still about a third of batch 1's fit parts
  (inner 2-fold over the unlocked training part of an outer fold).
- **DR-M4 (screen): one promotion, `stack_shrunk` on the SEEN mean:** 69.3 vs STAC-Single 66.0,
  **+3.4 [+0.9, +5.8]** (best seen variant; next gbt_offset_exact +1.2 [−0.9, +3.7]). No variant qualifies on the
  unseen mean (stack_shrunk +0.8 [−1.5, +3.1] is the best). Per setting the seen gain is OpenVLA +17.7 [+7.2, +29.0]
  and GR00T +4.8 [+2.5, +7.0]; it loses on π0 −4.2 [−7.9, −2.0] and is level on π0.5-S (−0.2) and π0.5-L (−1.4,
  interval includes 0). So the promotion rests on two settings and comes with a clear loss on π0.
- **Exact offset:** with zero trees gbt_offset_exact reproduces STAC-Single's development AUROC to the last digit
  (GR00T unit seen_100: 64.2430 both, 10,714 pairs; π0 unit seen_100: 61.1702 both). Screen: seen +1.2 [−0.9, +3.7],
  unseen −0.6 [−4.5, +3.5]; early stopping kept 0 trees in 30 of 80 units (12 of 16 on π0.5-L, 1 of 16 on GR00T).
  It is still clearly below STAC-Single on π0 seen (−5.5 [−7.4, −3.4]) although it contains STAC exactly: the
  hold-out used for early stopping (1/3 of a fit part of ~120 π0 episodes) is too small to stop reliably.
- **Learning curve (DIAGNOSTIC, GR00T seen):** stack_shrunk vs STAC-Single +0.2 [−0.4, +0.8] at 200 fit episodes,
  +2.0 [+1.0, +2.9] at 400, +4.8 [+2.3, +7.1] at 800, +4.8 [+2.5, +7.0] at the full 1,139; d1_gbt_all_tstd −4.5 → −0.5
  → +3.4 → +4.3. The learned advantage on GR00T is a matter of training size and saturates between 800 and 1,139.
  1,600 is not reachable (fit parts have 1,139 episodes). π0.5-S fit parts have only ~300 episodes: stack_shrunk
  −0.9 (200) / −0.2 (full), d1_gbt_all_tstd −8.9 / −7.9 — no learned advantage at the sizes available there.
- **Decision rules (item 4; `rule_rc_v3.md`):** the finite-sample correction is decisive for what is feasible.
  With the conformal-risk-control correction ((k+1)/(n+1) ≤ budget), at 10 %, seen mean, against the reference
  gate + timer + STAC alarm [CRC] (44.6 % saved, 8.4 % lost):
  rule_rc d1_gbt_all_tstd **+4.8 [+0.8, +8.5] at matched loss** (8.2 % vs 8.4 % lost) — passes DR-M4's
  decision-rule test on the seen mean; rule_rc STAC +1.8 [−0.5, +4.1] (matched; interval includes 0); rule_rc
  stack_shrunk +3.3 [+0.6, +6.1] but its loss is +0.9 point higher (not matched). Unseen at 10 %: every rule_rc
  saves more (+2.9 to +4.4) but at 2.0–2.5 points more loss (not matched). At 5 % (CRC): stack_shrunk +2.2
  [+1.1, +3.4] seen and +1.2 [+0.6, +1.8] unseen, both matched; d1_gbt_all_tstd +4.2 [+1.8, +6.7] seen, matched;
  rule_rc STAC +1.6 [+1.2, +1.9] unseen, matched. Realised loss of the CRC rules: 8.2–9.3 % (10 %) on the seen mean,
  per setting at most 10.1 % seen and 12.3 % unseen. With the stricter Clopper–Pearson bound (90 %) little is
  feasible on the small halves: losses drop to 4–5 % at the 10 % budget and π0.5-L / OpenVLA mostly fall back to
  "never stop"; there no rule passes at 10 %. The plain selection (no correction) overshoots: rule_rc STAC [plain]
  10.7 % lost at the 10 % budget.
- **The clock alone (time-dependent threshold) on STAC** adds +1.8 (CRC, 10 %, interval includes 0); most of the
  decision gain of the learned rules comes from the score, not from the clock.

## Caveats
1. The seen promotion of stack_shrunk is driven by OpenVLA (+17.7; STAC-Single is weak on the unlocked OpenVLA
   tasks: 59.7) and GR00T; on π0 it loses. Its test-fold evaluation (DR-M4 (5)) should report the per-setting
   numbers, not only the mean.
2. DR-M4's matched-loss test uses the realised loss on the evaluation halves (point values); the loss differences
   carry intervals of ±1–2 points, so "matched" is a point statement.
3. CRC with selection over a grid (gate × alpha × timer × b, up to ~1,000 points) is a correction, not a guarantee;
   the realised losses above are the evidence that it held on these data.
4. The v3 lock contains episodes that batch 1 (protocol v1) read; it contains none that a v2 run read.


## Protocol v3 facts

### Lock (test episodes of seen fold 4 and unseen fold 4; a subset of the v2 lock, asserted in scripts/m_build_cache_v3.py)

| setting | episodes | locked | unlocked | seen_4 / unseen_4 test sizes | released from the v2 lock | v3 lock ⊆ v2 lock | tasks with unlocked episodes |
|---|---|---|---|---|---|---|---|
| pi0_libero | 500 | 180 (36 %) | 320 | 100 / 100 | 140 | True | 8 of 10 |
| openvla_libero | 500 | 180 (36 %) | 320 | 100 / 100 | 140 | True | 8 of 10 |
| groot_robocasa | 4390 | 1352 (31 %) | 3038 | 878 / 592 | 1239 | True | 19 of 22 |
| pi05_robocasa | 1197 | 398 (33 %) | 799 | 239 / 199 | 319 | True | 20 of 24 |
| pi05_robocasa_multistage | 250 | 90 (36 %) | 160 | 50 / 50 | 70 | True | 4 of 5 |

No episode read by a v2 screening run enters the v3 lock (v3 lock ⊆ v2 lock). Batch 1 (protocol v1) read every episode as fit or development data of some fold; the v3 lock, like the v2 lock, therefore contains episodes that batch 1 read.

### The guard firing (`python -B scripts/m_screen_v3.py --guard-demo`, logs/method/m_v3_guard_demo.log)

```
guard demo (2026-11-20 04:14:23): requesting locked ids ['task_0/loader_row_16', 'task_0/loader_row_20'] of pi0_libero
raised LockedEpisodeError: pi0_libero: 2 locked episode(s) requested, e.g. ['task_0/loader_row_16', 'task_0/loader_row_20']
full-cache access raised RuntimeError: screening v3: the full data cache (data.cache) is disabled; use data_v3
locked ids in the loaded v3 cache: 0
```

### Development data under v3 (outer folds 0-3; inner 2-fold cross-fitting)

| setting | protocol | inner folds per outer fold | development episode-scores (sum over outer folds) | of which failures | mean fit part of a unit (episodes) | same-task pairs RUN.25 | v2 pairs |
|---|---|---|---|---|---|---|---|
| pi0_libero | seen | 2, 2, 2, 2 | 960 | 243 | 120 (of 320 unlocked) | 1474 | 148 |
| pi0_libero | unseen | 2, 2, 2, 2 | 960 | 243 | 120 (of 320 unlocked) | 3945 | 676 |
| openvla_libero | seen | 2, 2, 2, 2 | 960 | 372 | 120 (of 320 unlocked) | 2962 | 492 |
| openvla_libero | unseen | 2, 2, 2, 2 | 960 | 372 | 120 (of 320 unlocked) | 7920 | 2228 |
| groot_robocasa | seen | 2, 2, 2, 2 | 9114 | 3528 | 1139 (of 3038 unlocked) | 86027 | 15034 |
| groot_robocasa | unseen | 2, 2, 2, 2 | 9594 | 3743 | 1199 (of 3038 unlocked) | 239458 | 73288 |
| pi05_robocasa | seen | 2, 2, 2, 2 | 2397 | 447 | 300 (of 799 unlocked) | 4363 | 737 |
| pi05_robocasa | unseen | 2, 2, 2, 2 | 2556 | 455 | 320 (of 799 unlocked) | 11996 | 3533 |
| pi05_robocasa_multistage | seen | 2, 2, 2, 2 | 480 | 228 | 60 (of 160 unlocked) | 1458 | 238 |
| pi05_robocasa_multistage | unseen | 2, 2, 2, 2 | 480 | 228 | 60 (of 160 unlocked) | 3906 | 1076 |

Every development episode of an outer fold appears in several outer folds (the training parts of folds 0-2 overlap), so pairs are not independent across outer folds; the task-level bootstrap resamples tasks.

## Exact-offset check (gbt_offset_exact with zero trees vs STAC-Single, one unit each; scratch/m0/m_exact_check.py)

```
groot_robocasa seen_100 RUN25 / RUN50 / pairs: {'ref_stac': (64.2430464812395, 60.75409058572445, 10714), 'gbt_offset_exact': (64.2430464812395, 60.75409058572445, 10714)} identical: True
pi0_libero seen_100 RUN25 / RUN50 / pairs: {'ref_stac': (61.170212765957444, 90.41095890410959, 188), 'gbt_offset_exact': (61.170212765957444, 90.41095890410959, 188)} identical: True
```

## Leaderboard (copy of screen_v3.md)


8 variants (12 rows in screen_v3.tsv, latest per name). Development data: out-of-fold scores of inner 2-fold cross-fitting over the UNLOCKED training episodes of outer folds 0-3 (test episodes of seen / unseen fold 4 locked). Values x100 / %. Δ STAC = variant − STAC-Single with the paired task-level bootstrap interval (2,000 draws, tasks resampled within setting, same draws for all variants). No ActProbe row on development data (DR-M4 (5)).

STAC-Single: seen mean RUN.25 66.0, unseen 66.1; decision value (gate + timer + STAC alarm) seen 48.9, unseen 31.8; gate + timer seen 41.8, unseen 20.5.

**DR-M4 promotion**: lower bound of the interval of Δ STAC on the seen (or unseen) mean RUN.25 above 0 AND within 0.5 of the best variant on that mean; at most one per mean.

| # | variant | D | seen RUN.25 | Δ STAC [task 95 %] | unseen RUN.25 | Δ STAC [task 95 %] | seen dec10 (lost) | Δ STAC dec10 | unseen dec10 (lost) | Δ STAC dec10 | seen RUN.50 | seen paper | seen FA sd | DR-M4 seen / unseen | promoted | CPU s | status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | stack_shrunk | D13 | 69.3 | +3.4 [+0.9, +5.8] | 67.0 | +0.8 [-1.5, +3.1] | 49.9 (9.8) | +1.1 [-0.3, +2.3] | 32.1 (9.8) | +0.3 [-0.5, +1.3] | 74.5 | 82.7 | 11.5 | yes / – | seen | 524.6 | ok |
| 2 | gbt_offset_exact | D1 | 67.2 | +1.2 [-0.9, +3.7] | 65.6 | -0.6 [-4.5, +3.5] | 49.8 (10.1) | +1.0 [-0.6, +2.6] | 30.5 (9.6) | -1.2 [-3.0, +0.3] | 72.5 | 80.2 | 11.4 | – / – | – | 3076.6 | ok |
| 3 | d2_ph_task | D2 | 67.0 | +1.0 [-1.1, +3.1] | 64.3 | -1.9 [-4.6, +0.8] | 52.0 (10.1) | +3.2 [+1.5, +4.9] | 30.0 (9.2) | -1.8 [-4.1, +0.2] | 69.6 | 80.5 | 10.0 | – / – | – | 2.2 | ok |
| 4 | sel_nested | D13 | 66.9 | +0.9 [-1.6, +3.5] | 65.9 | -0.2 [-1.7, +1.2] | 49.1 (10.0) | +0.2 [-1.9, +2.1] | 32.5 (9.5) | +0.7 [-0.6, +1.9] | 72.0 | 74.5 | 11.4 | – / – | – | 655.9 | ok |
| 5 | d1_gbt2_tstd | D1 | 66.3 | +0.3 [-3.2, +3.6] | 63.9 | -2.3 [-5.5, +0.9] | 50.6 (9.8) | +1.8 [-1.9, +5.8] | 28.2 (10.1) | -3.6 [-5.2, -1.7] | 70.2 | 81.8 | 9.9 | – / – | – | 181.0 | ok |
| 6 | d2_cusum_task | D2 | 66.2 | +0.2 [-1.7, +1.9] | 64.1 | -2.0 [-4.8, +0.7] | 52.0 (10.1) | +3.2 [+1.6, +5.0] | 28.5 (9.2) | -3.3 [-5.8, -1.1] | 69.6 | 79.9 | 8.6 | – / – | – | 2.8 | ok |
| 7 | d6_cross_rank | D6 | 66.1 | +0.1 [-2.5, +2.7] | 64.3 | -1.8 [-5.6, +1.9] | 47.6 (10.3) | -1.3 [-4.5, +2.1] | 31.6 (9.7) | -0.1 [-4.3, +4.2] | 72.2 | 79.6 | 13.5 | – / – | – | 324.4 | ok |
| 8 | d1_gbt_all_tstd | D1 | 63.7 | -2.2 [-6.7, +2.0] | 60.6 | -5.6 [-10.3, -1.0] | 52.2 (10.3) | +3.4 [-0.3, +7.1] | 28.8 (10.0) | -3.0 [-5.7, -0.6] | 71.9 | 80.7 | 13.8 | – / – | – | 309.2 | ok |

## Reference rows (select nothing)

| variant | seen RUN.25 | unseen RUN.25 | seen dec10 (lost) | unseen dec10 (lost) | seen dec5 (lost) | seen paper | seen FA sd |
|---|---|---|---|---|---|---|---|
| ref_stac | 66.0 | 66.1 | 48.9 (9.5) | 31.8 (10.2) | 31.3 (3.5) | 67.3 | 15.8 |
| ref_stac_tasknorm | 66.0 | 66.1 | 49.2 (9.6) | 31.8 (10.2) | 33.6 (3.9) | 63.0 | 11.9 |
| ref_lookup | 50.0 | 50.0 | 46.6 (10.6) | 20.5 (7.2) | 22.8 (2.7) | 76.9 | 46.6 |
| gate_timer |  |  | 41.8 (7.5) | 20.5 (7.2) | 19.4 (1.8) |  |  |

## seen: same-task RUN q .25 per setting (Δ STAC interval in brackets for RUN.25 / dec10)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| ref_stac | 66.2 | 59.7 | 63.6 | 70.0 | 70.4 | 66.0 |
| ref_stac_tasknorm | 66.2 [+0.0, +0.0] | 59.7 [+0.0, +0.0] | 63.6 [+0.0, +0.0] | 70.0 [+0.0, +0.0] | 70.4 [+0.0, +0.0] | 66.0 |
| ref_lookup | 50.0 [-31.3, -6.6] | 50.0 [-18.8, +1.2] | 50.0 [-17.9, -10.0] | 50.0 [-26.2, -12.6] | 50.0 [-38.5, -6.4] | 50.0 |
| stack_shrunk | 62.0 [-7.9, -2.0] | 77.4 [+7.2, +29.0] | 68.5 [+2.5, +7.0] | 69.8 [-1.4, +1.1] | 69.0 [-3.9, +1.7] | 69.3 |
| gbt_offset_exact | 60.7 [-7.4, -3.4] | 70.2 [+1.1, +20.9] | 68.5 [+2.3, +7.1] | 68.4 [-3.8, +0.4] | 68.3 [-5.5, +1.2] | 67.2 |
| d2_ph_task | 67.4 [-5.5, +8.9] | 64.8 [-0.5, +11.3] | 64.8 [-0.6, +3.2] | 71.0 [-0.8, +3.0] | 66.9 [-5.5, -1.8] | 67.0 |
| sel_nested | 62.6 [-10.0, -0.4] | 67.8 [-2.0, +18.5] | 65.6 [-0.2, +3.9] | 70.1 [-0.5, +0.8] | 68.5 [-5.5, +3.5] | 66.9 |
| d1_gbt2_tstd | 59.0 [-16.5, -1.3] | 75.1 [+5.0, +27.1] | 64.7 [-0.8, +3.1] | 63.3 [-11.3, -1.5] | 69.1 [-11.0, +9.9] | 66.3 |
| d2_cusum_task | 65.7 [-6.0, +4.8] | 66.6 [+1.6, +12.6] | 64.0 [-1.4, +2.4] | 68.7 [-3.9, +1.2] | 65.8 [-7.6, -2.4] | 66.2 |
| d6_cross_rank | 64.9 [-2.4, -0.2] | 68.8 [-1.8, +20.6] | 61.7 [-4.7, +0.3] | 67.3 [-5.2, -0.4] | 68.0 [-8.9, +1.2] | 66.1 |
| d1_gbt_all_tstd | 53.2 [-23.9, -6.4] | 74.6 [+2.6, +27.7] | 67.9 [+1.1, +7.2] | 62.1 [-13.8, -2.3] | 61.0 [-24.8, +2.0] | 63.7 |

## seen: decision value at 10 % per setting (Δ STAC interval in brackets for RUN.25 / dec10)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| ref_stac | 68.9 | 32.1 | 51.0 | 45.7 | 46.5 | 48.9 |
| ref_stac_tasknorm | 68.7 [-1.4, +1.2] | 38.0 [-0.9, +15.1] | 47.8 [-7.8, +0.4] | 44.1 [-5.4, +2.5] | 47.2 [-16.4, +16.1] | 49.2 |
| ref_lookup | 64.7 [-11.6, +0.0] | 26.9 [-13.9, +1.5] | 47.5 [-6.9, -1.2] | 39.0 [-9.8, -3.6] | 54.8 [-22.7, +25.5] | 46.6 |
| gate_timer | 64.7 [-11.6, +0.0] | 23.4 [-14.9, -4.0] | 45.3 [-13.7, -0.3] | 38.6 [-10.1, -3.9] | 37.1 [-39.6, +25.2] | 41.8 |
| stack_shrunk | 68.4 [-1.9, -0.0] | 38.8 [+2.5, +11.3] | 52.4 [+0.6, +2.5] | 45.8 [-0.2, +0.2] | 44.3 [-6.6, +2.3] | 49.9 |
| gbt_offset_exact | 68.6 [-2.3, +1.6] | 36.9 [+0.7, +10.0] | 52.6 [-0.9, +4.0] | 43.8 [-3.4, -0.7] | 47.2 [-4.2, +6.1] | 49.8 |
| d2_ph_task | 70.6 [-0.1, +6.8] | 40.6 [+2.0, +14.9] | 52.6 [+0.2, +3.4] | 46.5 [-1.3, +2.5] | 49.8 [+0.2, +6.2] | 52.0 |
| sel_nested | 67.1 [-6.2, -0.0] | 34.5 [-2.4, +6.7] | 51.1 [-3.3, +3.3] | 46.1 [+0.1, +0.5] | 46.7 [-6.6, +7.7] | 49.1 |
| d1_gbt2_tstd | 69.1 [-1.1, +1.7] | 45.1 [+2.0, +23.9] | 52.4 [-3.9, +6.7] | 43.7 [-4.6, +0.4] | 42.8 [-16.4, +9.7] | 50.6 |
| d2_cusum_task | 71.1 [+0.4, +7.8] | 40.3 [+1.7, +14.4] | 51.9 [-0.9, +3.0] | 47.2 [-0.5, +3.3] | 49.5 [+0.5, +5.6] | 52.0 |
| d6_cross_rank | 68.9 [-2.6, +2.0] | 35.8 [-0.0, +7.1] | 50.2 [-3.3, +1.6] | 39.4 [-9.2, -3.3] | 43.6 [-16.3, +13.2] | 47.6 |
| d1_gbt_all_tstd | 67.7 [-4.6, +0.2] | 48.5 [+3.4, +28.8] | 54.8 [-0.8, +8.8] | 46.9 [-2.6, +4.6] | 43.4 [-13.4, +7.2] | 52.2 |

## seen: paper metric per setting (Δ STAC interval in brackets for RUN.25 / dec10)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| ref_stac | 66.8 | 54.8 | 71.1 | 66.1 | 77.7 | 67.3 |
| ref_stac_tasknorm | 59.3 | 53.9 | 57.7 | 69.5 | 74.7 | 63.0 |
| ref_lookup | 88.5 | 70.1 | 79.2 | 74.7 | 72.0 | 76.9 |
| stack_shrunk | 90.4 | 82.6 | 83.5 | 77.4 | 79.7 | 82.7 |
| gbt_offset_exact | 88.2 | 76.5 | 83.2 | 74.1 | 78.9 | 80.2 |
| d2_ph_task | 91.0 | 74.0 | 82.4 | 77.0 | 78.0 | 80.5 |
| sel_nested | 72.1 | 75.2 | 80.2 | 67.5 | 77.2 | 74.5 |
| d1_gbt2_tstd | 90.2 | 80.9 | 82.4 | 77.0 | 78.7 | 81.8 |
| d2_cusum_task | 90.7 | 73.5 | 82.2 | 76.4 | 77.0 | 79.9 |
| d6_cross_rank | 90.5 | 75.0 | 79.7 | 75.3 | 77.7 | 79.6 |
| d1_gbt_all_tstd | 88.5 | 81.2 | 83.7 | 75.6 | 74.5 | 80.7 |

## unseen: same-task RUN q .25 per setting (Δ STAC interval in brackets for RUN.25 / dec10)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| ref_stac | 66.9 | 59.3 | 63.9 | 70.2 | 70.4 | 66.1 |
| ref_stac_tasknorm | 66.9 [+0.0, +0.0] | 59.3 [+0.0, +0.0] | 63.9 [+0.0, +0.0] | 70.2 [+0.0, +0.0] | 70.4 [+0.0, +0.0] | 66.1 |
| ref_lookup | 50.0 [-31.9, -7.1] | 50.0 [-18.2, +1.5] | 50.0 [-18.2, -10.1] | 50.0 [-26.3, -12.8] | 50.0 [-36.9, -7.6] | 50.0 |
| stack_shrunk | 66.8 [-2.4, +2.1] | 66.0 [-4.1, +17.5] | 64.4 [-1.3, +2.2] | 68.9 [-3.0, +0.2] | 68.7 [-3.1, -0.1] | 67.0 |
| gbt_offset_exact | 64.0 [-6.7, +1.5] | 65.9 [-10.5, +24.8] | 63.9 [-3.7, +3.3] | 66.4 [-6.7, -0.9] | 67.7 [-8.2, +1.6] | 65.6 |
| d2_ph_task | 63.8 [-12.1, +6.3] | 60.8 [-4.9, +6.8] | 64.4 [-1.2, +2.3] | 67.4 [-6.8, +0.9] | 65.0 [-12.2, +0.5] | 64.3 |
| sel_nested | 64.9 [-4.4, +0.1] | 61.8 [-4.0, +9.3] | 62.6 [-3.1, -0.1] | 69.9 [-1.2, +0.4] | 70.4 [+0.0, +0.0] | 65.9 |
| d1_gbt2_tstd | 58.3 [-16.4, -1.0] | 69.9 [-0.2, +23.5] | 62.1 [-4.6, +0.6] | 62.7 [-11.9, -2.8] | 66.2 [-10.3, +2.2] | 63.9 |
| d2_cusum_task | 64.0 [-13.8, +7.9] | 62.4 [-0.7, +6.8] | 63.8 [-1.5, +1.4] | 66.7 [-7.6, +0.6] | 63.7 [-12.9, -1.4] | 64.1 |
| d6_cross_rank | 67.9 [-4.7, +6.1] | 63.0 [-9.6, +19.4] | 61.3 [-5.4, -0.1] | 68.8 [-3.6, +1.2] | 60.6 [-21.7, -2.3] | 64.3 |
| d1_gbt_all_tstd | 55.5 [-21.4, -2.3] | 66.7 [-8.7, +23.5] | 63.1 [-5.4, +3.4] | 58.1 [-16.5, -6.8] | 59.4 [-24.5, -0.6] | 60.6 |

## unseen: decision value at 10 % per setting (Δ STAC interval in brackets for RUN.25 / dec10)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| ref_stac | 36.4 | 19.5 | 39.5 | 35.2 | 28.2 | 31.8 |
| ref_stac_tasknorm | 36.4 [+0.0, +0.0] | 19.5 [+0.0, +0.0] | 39.5 [+0.0, +0.0] | 35.2 [+0.0, +0.0] | 28.2 [+0.0, +0.0] | 31.8 |
| ref_lookup | 31.0 [-10.4, -3.7] | 8.4 [-15.7, -7.7] | 29.1 [-18.3, -1.7] | 13.2 [-29.7, -14.3] | 20.8 [-21.8, -2.2] | 20.5 |
| gate_timer | 31.0 [-10.4, -3.7] | 8.4 [-15.7, -7.7] | 29.1 [-18.3, -1.7] | 13.2 [-29.7, -14.3] | 20.8 [-21.8, -2.2] | 20.5 |
| stack_shrunk | 36.5 [-0.9, +1.4] | 20.6 [-1.9, +5.3] | 39.7 [-0.9, +1.6] | 33.5 [-2.8, -0.5] | 30.1 [+0.6, +2.7] | 32.1 |
| gbt_offset_exact | 35.3 [-3.2, -0.0] | 22.4 [-0.6, +7.3] | 37.3 [-6.3, +2.4] | 31.4 [-6.7, -0.5] | 26.2 [-8.7, +0.5] | 30.5 |
| d2_ph_task | 37.9 [+0.6, +3.8] | 19.6 [-8.8, +5.8] | 38.1 [-3.8, +0.8] | 29.2 [-12.7, +2.3] | 24.9 [-5.5, -1.4] | 30.0 |
| sel_nested | 36.5 [-1.7, +1.8] | 25.4 [+0.5, +10.5] | 37.6 [-5.3, +0.8] | 34.8 [-1.2, +0.1] | 28.2 [+0.0, +0.0] | 32.5 |
| d1_gbt2_tstd | 33.5 [-5.6, -0.2] | 21.1 [-2.7, +6.9] | 37.5 [-5.9, +2.7] | 25.6 [-13.9, -4.3] | 23.0 [-8.1, -2.5] | 28.2 |
| d2_cusum_task | 35.8 [-1.6, +2.2] | 18.6 [-9.0, +3.8] | 36.6 [-6.5, +0.5] | 28.2 [-14.9, +1.7] | 23.1 [-8.9, -3.8] | 28.5 |
| d6_cross_rank | 37.9 [+0.0, +4.4] | 20.6 [-3.8, +4.7] | 39.1 [-4.2, +3.6] | 30.0 [-11.7, +1.1] | 30.4 [-14.1, +22.4] | 31.6 |
| d1_gbt_all_tstd | 32.4 [-7.3, -1.7] | 24.2 [-0.1, +11.6] | 35.7 [-10.1, +3.0] | 27.1 [-12.5, -3.8] | 24.6 [-13.8, +0.1] | 28.8 |

## unseen: paper metric per setting (Δ STAC interval in brackets for RUN.25 / dec10)

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | mean |
|---|---|---|---|---|---|---|
| ref_stac | 65.4 | 56.3 | 71.6 | 66.5 | 71.9 | 66.3 |
| ref_stac_tasknorm | 65.4 | 56.3 | 71.6 | 66.5 | 71.9 | 66.3 |
| ref_lookup | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |
| stack_shrunk | 65.4 | 65.9 | 71.3 | 68.2 | 70.8 | 68.3 |
| gbt_offset_exact | 63.3 | 67.5 | 70.2 | 68.0 | 67.4 | 67.3 |
| d2_ph_task | 77.1 | 59.3 | 72.7 | 71.2 | 68.1 | 69.7 |
| sel_nested | 64.7 | 63.6 | 70.2 | 66.9 | 71.9 | 67.4 |
| d1_gbt2_tstd | 58.2 | 70.8 | 73.4 | 68.0 | 68.0 | 67.7 |
| d2_cusum_task | 77.2 | 60.8 | 71.9 | 70.6 | 67.4 | 69.6 |
| d6_cross_rank | 78.6 | 68.0 | 72.3 | 69.9 | 67.6 | 71.3 |
| d1_gbt_all_tstd | 61.9 | 66.6 | 70.0 | 65.4 | 62.3 | 65.3 |

Pairs per setting (RUN.25, development): see the `<setting>_<protocol>_n_pairs_run25` columns and results/method/m_batch2.md.


## Decision rules (item 4) (copy of results/method/rule_rc_v3.md)


Commit e4c84ea. Generated by `scripts/m_rule_rc_v3.py` from the stored out-of-fold development scores of the v3 screen. All rules: parameters (gate c, timer alpha, alarm level alpha, slope b of the time-dependent threshold) chosen on one half of each outer fold's development part, evaluated on the other half, both directions, counts summed. [plain] = selection-half loss <= budget (as before); [CP] = one-sided 90 % Clopper–Pearson upper bound of the selection-half loss <= budget. Values: failing-attempt time saved % (realised successes lost % on the evaluation halves). Δ = rule − reference with the task-level 95 % interval (2,000 draws, tasks resampled within setting, same draws as the screen). Matched loss (DR-M4): realised loss of the rule not above the reference's by more than 0.5 point.

## Budget 5 %

| rule | seen mean saved (lost) | unseen mean saved (lost) | pi0 seen | OpenVLA seen | GR00T seen | pi0.5-S seen | pi0.5-L seen | Δ saved vs ref, seen [task 95 %] | Δ lost, seen [95 %] | matched loss (seen) | Δ saved vs ref, unseen | Δ lost, unseen | matched loss (unseen) | DR-M4 decision-rule test |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gate+timer [plain] | 19.4 (1.8) | 10.0 (3.6) | 51.5 (0.8) | 0.0 (0.0) | 29.9 (5.0) | 15.6 (2.9) | 0.0 (0.0) | -11.9 [-17.2, -7.8] | -1.7 [-3.1, -0.7] | yes | -12.9 [-16.3, -10.0] | -1.0 [-2.6, +1.0] | yes | no |
| gate+timer [CRC] | 19.1 (1.7) | 6.7 (2.2) | 51.5 (0.8) | 0.0 (0.0) | 28.2 (4.8) | 15.6 (2.9) | 0.0 (0.0) | -6.5 [-10.3, -3.5] | -0.8 [-1.5, -0.2] | yes | -9.1 [-11.3, -7.0] | -0.6 [-1.2, +0.3] | yes | no |
| gate+timer [CP] | 18.3 (1.4) | 3.3 (1.1) | 51.5 (0.8) | 0.0 (0.0) | 26.5 (3.7) | 13.4 (2.6) | 0.0 (0.0) | -2.2 [-6.8, +2.1] | -0.1 [-1.0, +0.7] | yes | -7.2 [-9.2, -5.1] | -0.3 [-0.9, +0.5] | yes | no |
| gate+timer+STAC alarm [plain] | 31.3 (3.5) | 23.0 (4.6) | 60.8 (3.1) | 10.0 (3.4) | 34.7 (4.7) | 31.3 (4.7) | 19.9 (1.6) | ref | ref |  | ref | ref |  |  |
| gate+timer+STAC alarm [CRC] (reference) | 25.5 (2.5) | 15.8 (2.7) | 57.3 (1.5) | 7.1 (1.7) | 33.6 (4.7) | 29.5 (4.4) | 0.0 (0.0) | ref | ref |  | ref | ref |  |  |
| gate+timer+STAC alarm [CP] (reference) | 20.4 (1.6) | 10.5 (1.4) | 53.3 (1.3) | 0.0 (0.0) | 30.8 (3.8) | 18.1 (2.7) | 0.0 (0.0) | ref | ref |  | ref | ref |  |  |
| rule_rc STAC [plain] | 33.0 (4.3) | 24.4 (5.1) | 61.1 (3.2) | 10.7 (3.9) | 36.2 (5.2) | 34.4 (5.8) | 22.6 (3.2) | +1.7 [-0.1, +3.4] | +0.8 [+0.2, +1.3] | NO | +1.4 [+0.3, +2.4] | +0.5 [+0.0, +1.2] | yes | unseen |
| rule_rc STAC [CRC] | 26.4 (2.8) | 17.4 (3.1) | 57.3 (1.5) | 8.0 (2.2) | 34.3 (4.9) | 32.3 (5.5) | 0.0 (0.0) | +0.9 [-0.8, +2.3] | +0.4 [-0.2, +0.8] | yes | +1.6 [+1.2, +1.9] | +0.3 [+0.1, +0.6] | yes | unseen |
| rule_rc stack_shrunk [CRC] | 27.7 (2.7) | 17.0 (3.1) | 57.2 (1.7) | 12.0 (2.2) | 37.4 (5.0) | 31.8 (4.8) | 0.0 (0.0) | +2.2 [+1.1, +3.4] | +0.3 [-0.0, +0.5] | yes | +1.2 [+0.6, +1.8] | +0.4 [-0.0, +0.8] | yes | seen,unseen |
| rule_rc d1_gbt_all_tstd [CRC] | 29.8 (2.8) | 15.2 (3.1) | 57.4 (2.4) | 21.0 (2.4) | 39.8 (4.5) | 30.7 (5.0) | 0.0 (0.0) | +4.2 [+1.8, +6.7] | +0.4 [-0.5, +1.3] | yes | -0.6 [-2.2, +1.2] | +0.4 [-0.2, +1.2] | yes | seen |
| rule_rc STAC [CP] | 20.6 (1.6) | 11.2 (1.6) | 53.3 (1.3) | 0.0 (0.0) | 31.1 (3.9) | 18.6 (2.9) | 0.0 (0.0) | +0.2 [-0.1, +0.4] | +0.0 [-0.0, +0.1] | yes | +0.6 [+0.3, +1.0] | +0.2 [+0.0, +0.4] | yes | unseen |
| rule_rc stack_shrunk [CP] | 20.7 (1.6) | 11.1 (1.7) | 52.9 (1.1) | 0.0 (0.0) | 32.5 (4.1) | 18.3 (2.8) | 0.0 (0.0) | +0.3 [-0.1, +0.6] | +0.0 [-0.0, +0.1] | yes | +0.5 [-0.3, +1.1] | +0.3 [+0.0, +0.7] | yes | no |
| rule_rc d1_gbt_all_tstd [CP] | 21.9 (1.5) | 9.0 (1.4) | 53.2 (1.5) | 0.0 (0.0) | 35.0 (3.7) | 21.2 (2.4) | 0.0 (0.0) | +1.4 [-0.3, +3.2] | -0.0 [-0.5, +0.4] | yes | -1.5 [-3.2, +0.5] | +0.0 [-0.5, +0.6] | yes | no |

## Budget 10 %

| rule | seen mean saved (lost) | unseen mean saved (lost) | pi0 seen | OpenVLA seen | GR00T seen | pi0.5-S seen | pi0.5-L seen | Δ saved vs ref, seen [task 95 %] | Δ lost, seen [95 %] | matched loss (seen) | Δ saved vs ref, unseen | Δ lost, unseen | matched loss (unseen) | DR-M4 decision-rule test |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gate+timer [plain] | 41.8 (7.5) | 20.5 (7.2) | 64.7 (6.6) | 23.4 (5.6) | 45.3 (8.8) | 38.6 (8.3) | 37.1 (8.3) | -7.0 [-14.2, +0.1] | -2.0 [-4.3, +2.7] | yes | -11.3 [-14.8, -8.7] | -3.0 [-5.2, -0.5] | yes | no |
| gate+timer [CRC] | 37.3 (6.9) | 16.3 (5.7) | 63.1 (5.9) | 23.4 (5.6) | 45.3 (8.8) | 38.6 (8.3) | 16.3 (6.0) | -7.2 [-10.1, -4.9] | -1.5 [-2.4, -0.7] | yes | -11.0 [-14.0, -8.6] | -2.0 [-3.2, -0.6] | yes | no |
| gate+timer [CP] | 24.9 (3.0) | 9.9 (3.6) | 51.5 (0.8) | 0.0 (0.0) | 44.7 (8.4) | 28.4 (5.9) | 0.0 (0.0) | -6.4 [-10.3, -4.1] | -1.5 [-2.6, -0.6] | yes | -11.1 [-13.6, -8.6] | -0.8 [-2.3, +1.1] | yes | no |
| gate+timer+STAC alarm [plain] | 48.9 (9.5) | 31.8 (10.2) | 68.9 (9.6) | 32.1 (9.0) | 51.0 (9.8) | 45.7 (9.6) | 46.5 (9.5) | ref | ref |  | ref | ref |  |  |
| gate+timer+STAC alarm [CRC] (reference) | 44.6 (8.4) | 27.3 (7.7) | 68.4 (9.2) | 29.4 (7.1) | 49.9 (9.3) | 45.7 (9.6) | 29.4 (6.7) | ref | ref |  | ref | ref |  |  |
| gate+timer+STAC alarm [CP] (reference) | 31.3 (4.5) | 21.0 (4.4) | 62.6 (4.0) | 10.0 (3.4) | 47.8 (8.1) | 36.3 (6.9) | 0.0 (0.0) | ref | ref |  | ref | ref |  |  |
| rule_rc STAC [plain] | 50.2 (10.7) | 33.7 (10.7) | 69.6 (10.7) | 34.1 (9.9) | 52.3 (10.3) | 46.7 (9.8) | 48.5 (12.7) | +1.4 [+0.4, +2.7] | +1.2 [+0.6, +1.7] | NO | +1.9 [+1.0, +2.4] | +0.5 [+0.0, +1.0] | NO | no |
| rule_rc STAC [CRC] | 46.4 (8.7) | 30.7 (9.9) | 68.4 (9.5) | 31.3 (8.3) | 51.4 (10.1) | 46.1 (9.2) | 34.5 (6.3) | +1.8 [-0.5, +4.1] | +0.3 [-1.2, +1.2] | yes | +3.5 [+2.3, +4.4] | +2.2 [+1.2, +3.3] | NO | no |
| rule_rc stack_shrunk [CRC] | 47.9 (9.3) | 31.6 (9.7) | 67.6 (9.1) | 35.1 (9.5) | 52.5 (10.1) | 46.1 (9.4) | 37.9 (8.3) | +3.3 [+0.6, +6.1] | +0.9 [-0.9, +2.0] | NO | +4.4 [+2.8, +5.7] | +2.0 [+0.6, +3.6] | NO | no |
| rule_rc d1_gbt_all_tstd [CRC] | 49.4 (8.2) | 30.2 (10.2) | 66.8 (7.9) | 44.4 (8.3) | 53.9 (9.9) | 47.5 (8.6) | 34.3 (6.3) | +4.8 [+0.8, +8.5] | -0.2 [-1.9, +1.2] | yes | +2.9 [+0.9, +4.7] | +2.5 [+1.0, +4.4] | NO | seen |
| rule_rc STAC [CP] | 32.5 (4.8) | 21.6 (5.0) | 63.1 (4.2) | 10.7 (3.9) | 48.1 (8.4) | 40.5 (7.6) | 0.0 (0.0) | +1.1 [-0.4, +2.5] | +0.3 [-0.2, +0.9] | yes | +0.6 [+0.0, +1.3] | +0.6 [-0.1, +1.7] | NO | no |
| rule_rc stack_shrunk [CP] | 34.0 (4.9) | 21.0 (4.8) | 62.4 (3.6) | 17.1 (4.8) | 50.0 (8.4) | 40.3 (7.8) | 0.0 (0.0) | +2.6 [-0.5, +4.9] | +0.4 [-0.9, +1.4] | yes | +0.0 [-0.8, +0.8] | +0.4 [-0.5, +1.6] | yes | no |
| rule_rc d1_gbt_all_tstd [CP] | 37.1 (5.1) | 20.6 (5.6) | 60.7 (5.3) | 32.2 (5.4) | 53.0 (8.1) | 39.7 (6.9) | 0.0 (0.0) | +5.8 [+2.9, +8.8] | +0.6 [-0.8, +2.0] | NO | -0.4 [-2.2, +1.6] | +1.1 [-0.3, +3.0] | NO | no |

## Unseen protocol per setting (saved / lost)

| rule | budget | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L |
|---|---|---|---|---|---|---|
| gate+timer [plain] | 5 % | 12.9 (2.6) | 4.9 (3.4) | 11.7 (3.8) | 5.6 (4.0) | 15.2 (4.4) |
| gate+timer [CRC] | 5 % | 12.1 (2.1) | 4.1 (2.2) | 10.8 (3.5) | 5.3 (3.1) | 1.2 (0.0) |
| gate+timer [CP] | 5 % | 4.8 (0.8) | 1.7 (0.7) | 6.3 (2.0) | 3.9 (2.0) | 0.0 (0.0) |
| gate+timer+STAC alarm [plain] | 5 % | 26.5 (4.5) | 11.7 (4.4) | 29.8 (4.8) | 26.8 (4.8) | 19.9 (4.8) |
| gate+timer+STAC alarm [CRC] (reference) | 5 % | 22.9 (3.1) | 10.2 (3.1) | 23.4 (3.8) | 20.2 (3.8) | 2.1 (0.0) |
| gate+timer+STAC alarm [CP] (reference) | 5 % | 14.6 (1.3) | 2.4 (1.2) | 19.3 (2.2) | 16.4 (2.2) | 0.0 (0.0) |
| rule_rc STAC [plain] | 5 % | 26.9 (4.3) | 12.3 (4.6) | 31.3 (5.1) | 27.3 (5.0) | 24.1 (6.7) |
| rule_rc STAC [CRC] | 5 % | 25.5 (3.3) | 10.5 (3.1) | 27.1 (4.7) | 21.6 (4.1) | 2.1 (0.0) |
| rule_rc stack_shrunk [CRC] | 5 % | 23.8 (2.8) | 10.0 (3.4) | 26.7 (5.0) | 22.3 (4.4) | 2.1 (0.0) |
| rule_rc d1_gbt_all_tstd [CRC] | 5 % | 20.7 (3.3) | 14.0 (3.7) | 22.1 (4.4) | 16.5 (4.1) | 2.7 (0.0) |
| rule_rc STAC [CP] | 5 % | 14.2 (1.3) | 2.4 (1.2) | 21.7 (2.6) | 17.6 (2.8) | 0.0 (0.0) |
| rule_rc stack_shrunk [CP] | 5 % | 14.0 (1.7) | 3.2 (1.2) | 21.1 (2.4) | 16.9 (3.1) | 0.0 (0.0) |
| rule_rc d1_gbt_all_tstd [CP] | 5 % | 10.8 (1.7) | 2.9 (0.7) | 18.4 (2.7) | 12.9 (2.0) | 0.0 (0.0) |
| gate+timer [plain] | 10 % | 31.0 (7.8) | 8.4 (5.6) | 29.1 (8.4) | 13.2 (7.7) | 20.8 (6.3) |
| gate+timer [CRC] | 10 % | 27.3 (5.0) | 7.9 (5.6) | 19.1 (6.7) | 9.8 (6.5) | 17.3 (4.8) |
| gate+timer [CP] | 10 % | 17.6 (3.5) | 6.6 (4.1) | 14.0 (4.8) | 6.9 (4.5) | 4.2 (1.2) |
| gate+timer+STAC alarm [plain] | 10 % | 36.4 (11.3) | 19.5 (12.4) | 39.5 (9.4) | 35.2 (9.0) | 28.2 (8.7) |
| gate+timer+STAC alarm [CRC] (reference) | 10 % | 32.2 (7.7) | 16.5 (9.0) | 35.1 (9.0) | 28.5 (7.6) | 24.1 (5.2) |
| gate+timer+STAC alarm [CP] (reference) | 10 % | 28.2 (4.9) | 12.0 (4.6) | 31.7 (5.7) | 27.6 (5.8) | 5.4 (1.2) |
| rule_rc STAC [plain] | 10 % | 38.0 (11.0) | 20.7 (12.2) | 40.1 (10.2) | 36.6 (9.5) | 33.1 (10.7) |
| rule_rc STAC [CRC] | 10 % | 36.0 (9.9) | 20.4 (12.1) | 37.2 (9.6) | 31.8 (8.9) | 28.3 (8.7) |
| rule_rc stack_shrunk [CRC] | 10 % | 36.7 (10.3) | 21.4 (11.1) | 38.0 (9.7) | 31.3 (9.0) | 30.8 (8.3) |
| rule_rc d1_gbt_all_tstd [CRC] | 10 % | 34.3 (9.1) | 25.9 (10.5) | 34.6 (9.6) | 24.8 (9.4) | 31.2 (12.3) |
| rule_rc STAC [CP] | 10 % | 28.8 (5.3) | 12.2 (4.8) | 32.9 (7.4) | 27.9 (5.9) | 6.2 (1.6) |
| rule_rc stack_shrunk [CP] | 10 % | 27.7 (4.9) | 12.2 (4.3) | 32.4 (7.4) | 26.7 (5.9) | 6.2 (1.6) |
| rule_rc d1_gbt_all_tstd [CP] | 10 % | 27.4 (4.7) | 16.1 (4.4) | 31.1 (8.4) | 21.1 (5.9) | 7.1 (4.4) |

## Selected parameters (10 % budget, seen, first outer fold, both directions)

- gate+timer [plain]: pi0: c=0.933 det_a=None timer_a=0.01 b=None / c=0.933 det_a=None timer_a=0.01 b=None; OpenVLA: c=0.733 det_a=None timer_a=None b=None / c=0.733 det_a=None timer_a=None b=None; GR00T: c=0.683 det_a=None timer_a=0.02 b=None / c=0.683 det_a=None timer_a=0.02 b=None; pi0.5-S: c=0.533 det_a=None timer_a=0.01 b=None / c=0.533 det_a=None timer_a=0.01 b=None; pi0.5-L: c=0.8 det_a=None timer_a=None b=None / c=0.8 det_a=None timer_a=None b=None
- gate+timer [CRC]: pi0: c=0.933 det_a=None timer_a=0.01 b=None / c=0.933 det_a=None timer_a=None b=None; OpenVLA: c=0.733 det_a=None timer_a=None b=None / c=0.733 det_a=None timer_a=None b=None; GR00T: c=0.683 det_a=None timer_a=0.02 b=None / c=0.683 det_a=None timer_a=0.02 b=None; pi0.5-S: c=0.533 det_a=None timer_a=0.01 b=None / c=0.533 det_a=None timer_a=0.01 b=None; pi0.5-L: c=off det_a=None timer_a=None b=None / c=off det_a=None timer_a=None b=None
- gate+timer [CP]: pi0: c=0.933 det_a=None timer_a=None b=None / c=0.933 det_a=None timer_a=None b=None; OpenVLA: c=off det_a=None timer_a=None b=None / c=off det_a=None timer_a=None b=None; GR00T: c=0.683 det_a=None timer_a=0.01 b=None / c=0.683 det_a=None timer_a=0.02 b=None; pi0.5-S: c=off det_a=None timer_a=0.01 b=None / c=off det_a=None timer_a=0.01 b=None; pi0.5-L: c=off det_a=None timer_a=None b=None / c=off det_a=None timer_a=None b=None
- gate+timer+STAC alarm [plain]: pi0: c=0.933 det_a=0.075 timer_a=0.075 b=None / c=0.933 det_a=0.025 timer_a=0.025 b=None; OpenVLA: c=0.733 det_a=0.05 timer_a=None b=None / c=0.733 det_a=0.05 timer_a=None b=None; GR00T: c=0.683 det_a=0.01 timer_a=0.01 b=None / c=0.683 det_a=0.025 timer_a=0.025 b=None; pi0.5-S: c=0.533 det_a=0.025 timer_a=0.025 b=None / c=0.533 det_a=0.025 timer_a=0.025 b=None; pi0.5-L: c=off det_a=0.1 timer_a=None b=None / c=off det_a=0.1 timer_a=None b=None
- gate+timer+STAC alarm [CRC] (reference): pi0: c=0.933 det_a=0.05 timer_a=0.05 b=None / c=0.933 det_a=0.05 timer_a=None b=None; OpenVLA: c=0.733 det_a=0.01 timer_a=None b=None / c=0.733 det_a=0.01 timer_a=None b=None; GR00T: c=0.683 det_a=0.01 timer_a=0.01 b=None / c=0.683 det_a=0.025 timer_a=0.025 b=None; pi0.5-S: c=0.533 det_a=0.025 timer_a=0.025 b=None / c=0.533 det_a=0.025 timer_a=0.025 b=None; pi0.5-L: c=off det_a=0.1 timer_a=None b=None / c=off det_a=0.01 timer_a=None b=None
- gate+timer+STAC alarm [CP] (reference): pi0: c=0.933 det_a=0.05 timer_a=None b=None / c=0.933 det_a=0.01 timer_a=None b=None; OpenVLA: c=off det_a=0.05 timer_a=None b=None / c=off det_a=0.05 timer_a=None b=None; GR00T: c=0.683 det_a=0.01 timer_a=0.01 b=None / c=0.683 det_a=0.01 timer_a=0.01 b=None; pi0.5-S: c=off det_a=0.025 timer_a=0.025 b=None / c=0.533 det_a=0.05 timer_a=None b=None; pi0.5-L: c=off det_a=None timer_a=None b=None / c=off det_a=None timer_a=None b=None
- rule_rc STAC [plain]: pi0: c=0.933 det_a=0.075 timer_a=0.075 b=0.0 / c=0.933 det_a=0.025 timer_a=0.025 b=0.0; OpenVLA: c=0.733 det_a=0.05 timer_a=None b=4.0 / c=0.733 det_a=0.05 timer_a=None b=2.0; GR00T: c=0.683 det_a=0.025 timer_a=0.025 b=0.5 / c=0.683 det_a=0.025 timer_a=0.025 b=0.0; pi0.5-S: c=0.533 det_a=0.025 timer_a=0.025 b=0.0 / c=0.533 det_a=0.05 timer_a=None b=4.0; pi0.5-L: c=off det_a=0.1 timer_a=None b=0.0 / c=off det_a=0.15 timer_a=None b=0.5
- rule_rc STAC [CRC]: pi0: c=0.933 det_a=0.05 timer_a=0.05 b=0.0 / c=0.933 det_a=0.05 timer_a=None b=0.0; OpenVLA: c=0.733 det_a=0.01 timer_a=None b=4.0 / c=0.733 det_a=0.01 timer_a=None b=0.0; GR00T: c=0.683 det_a=0.025 timer_a=0.025 b=1.0 / c=0.683 det_a=0.025 timer_a=0.025 b=0.0; pi0.5-S: c=0.533 det_a=0.025 timer_a=0.025 b=0.0 / c=0.533 det_a=0.05 timer_a=None b=4.0; pi0.5-L: c=off det_a=0.1 timer_a=None b=0.0 / c=off det_a=0.01 timer_a=None b=4.0
- rule_rc stack_shrunk [CRC]: pi0: c=0.933 det_a=0.05 timer_a=0.05 b=0.0 / c=0.933 det_a=0.05 timer_a=None b=4.0; OpenVLA: c=0.733 det_a=0.01 timer_a=None b=2.0 / c=0.733 det_a=0.01 timer_a=None b=0.0; GR00T: c=0.683 det_a=0.025 timer_a=0.025 b=0.0 / c=0.683 det_a=0.025 timer_a=0.025 b=0.0; pi0.5-S: c=0.533 det_a=0.025 timer_a=0.025 b=0.0 / c=0.533 det_a=0.05 timer_a=None b=4.0; pi0.5-L: c=off det_a=0.1 timer_a=None b=2.0 / c=off det_a=0.1 timer_a=None b=4.0
- rule_rc d1_gbt_all_tstd [CRC]: pi0: c=0.933 det_a=0.05 timer_a=0.05 b=0.25 / c=0.933 det_a=0.05 timer_a=None b=1.0; OpenVLA: c=0.733 det_a=0.01 timer_a=None b=0.0 / c=off det_a=0.05 timer_a=None b=0.0; GR00T: c=0.683 det_a=0.025 timer_a=0.025 b=0.0 / c=0.817 det_a=0.05 timer_a=None b=0.0; pi0.5-S: c=0.533 det_a=0.05 timer_a=None b=0.0 / c=0.533 det_a=0.05 timer_a=None b=1.0; pi0.5-L: c=off det_a=0.1 timer_a=None b=0.25 / c=off det_a=0.01 timer_a=None b=0.0
- rule_rc STAC [CP]: pi0: c=0.933 det_a=0.05 timer_a=None b=0.0 / c=0.933 det_a=0.01 timer_a=None b=0.25; OpenVLA: c=off det_a=0.05 timer_a=None b=4.0 / c=off det_a=0.05 timer_a=None b=2.0; GR00T: c=0.683 det_a=0.01 timer_a=0.01 b=0.0 / c=0.817 det_a=0.05 timer_a=None b=1.0; pi0.5-S: c=off det_a=0.025 timer_a=0.025 b=0.0 / c=0.533 det_a=0.05 timer_a=None b=4.0; pi0.5-L: c=off det_a=None timer_a=None b=0.0 / c=off det_a=None timer_a=None b=0.0
- rule_rc stack_shrunk [CP]: pi0: c=0.933 det_a=0.01 timer_a=None b=0.0 / c=0.933 det_a=0.01 timer_a=None b=4.0; OpenVLA: c=off det_a=0.05 timer_a=None b=0.0 / c=off det_a=0.05 timer_a=None b=0.25; GR00T: c=0.817 det_a=0.05 timer_a=None b=0.5 / c=0.817 det_a=0.05 timer_a=None b=0.25; pi0.5-S: c=off det_a=0.025 timer_a=0.025 b=0.0 / c=0.533 det_a=0.05 timer_a=None b=4.0; pi0.5-L: c=off det_a=None timer_a=None b=0.0 / c=off det_a=None timer_a=None b=0.0
- rule_rc d1_gbt_all_tstd [CP]: pi0: c=off det_a=0.05 timer_a=None b=0.25 / c=0.933 det_a=0.05 timer_a=None b=0.5; OpenVLA: c=off det_a=0.05 timer_a=None b=0.5 / c=off det_a=0.05 timer_a=None b=0.0; GR00T: c=0.817 det_a=0.05 timer_a=None b=0.25 / c=0.817 det_a=0.05 timer_a=None b=0.0; pi0.5-S: c=off det_a=0.05 timer_a=None b=0.0 / c=0.533 det_a=0.05 timer_a=None b=1.0; pi0.5-L: c=off det_a=None timer_a=None b=0.0 / c=off det_a=None timer_a=None b=0.0


## LEARNING-CURVE DIAGNOSTIC (item 1; promotes nothing) (copy of results/method/lcurve_v3.md)


Commit e4c84ea. `scripts/m_lcurve_v3.py`. Seen protocol, units = outer folds 0-3 x inner 2-fold; the fit part of every unit cut to n episodes (task-and-outcome-stratified subsampling, seeds 0-2; `full` = the whole fit part, one run), the held-out parts unchanged. Same-task AUROC q .25 (pairs inside one held-out part). Δ = variant − STAC-Single, task-level 95 % interval (per-draw Δ averaged over the seeds). n/a = n is larger than the units' fit parts.

## groot_robocasa (STAC-Single 63.6; 86027 same-task pairs; mean fit part of a unit 1139 episodes)

| variant | n (fit episodes per unit) | RUN.25 per seed | mean | Δ STAC [task 95 %] | CPU s (all seeds) |
|---|---|---|---|---|---|
| stack_shrunk | 200 | 64.1, 63.6, 63.8 | 63.8 | +0.2 [-0.4, +0.8] | 165 |
| stack_shrunk | 400 | 64.9, 65.8, 66.1 | 65.6 | +2.0 [+1.0, +2.9] | 266 |
| stack_shrunk | 800 | 68.0, 68.8, 68.5 | 68.4 | +4.8 [+2.3, +7.1] | 367 |
| stack_shrunk | 1600 | n/a (fit parts have 1139 episodes) | | | |
| stack_shrunk | full (1139) | 68.5 | 68.5 | +4.8 [+2.5, +7.0] | 92 |
| d1_gbt_all_tstd | 200 | 58.5, 59.5, 59.2 | 59.1 | -4.5 [-7.6, -1.8] | 148 |
| d1_gbt_all_tstd | 400 | 63.1, 62.9, 63.4 | 63.1 | -0.5 [-3.4, +2.2] | 184 |
| d1_gbt_all_tstd | 800 | 67.1, 67.1, 66.9 | 67.1 | +3.4 [+0.4, +6.2] | 223 |
| d1_gbt_all_tstd | 1600 | n/a (fit parts have 1139 episodes) | | | |
| d1_gbt_all_tstd | full (1139) | 67.9 | 67.9 | +4.3 [+1.1, +7.2] | 67 |

## pi05_robocasa (STAC-Single 70.0; 4363 same-task pairs; mean fit part of a unit 300 episodes)

| variant | n (fit episodes per unit) | RUN.25 per seed | mean | Δ STAC [task 95 %] | CPU s (all seeds) |
|---|---|---|---|---|---|
| stack_shrunk | 200 | 69.2, 69.6, 68.6 | 69.1 | -0.9 [-2.5, +0.4] | 44 |
| stack_shrunk | 400 | n/a (fit parts have 299 episodes) | | | |
| stack_shrunk | 800 | n/a (fit parts have 299 episodes) | | | |
| stack_shrunk | 1600 | n/a (fit parts have 299 episodes) | | | |
| stack_shrunk | full (300) | 69.8 | 69.8 | -0.2 [-1.4, +1.1] | 17 |
| d1_gbt_all_tstd | 200 | 60.4, 61.2, 61.8 | 61.1 | -8.9 [-14.8, -3.6] | 29 |
| d1_gbt_all_tstd | 400 | n/a (fit parts have 299 episodes) | | | |
| d1_gbt_all_tstd | 800 | n/a (fit parts have 299 episodes) | | | |
| d1_gbt_all_tstd | 1600 | n/a (fit parts have 299 episodes) | | | |
| d1_gbt_all_tstd | full (300) | 62.1 | 62.1 | -7.9 [-13.8, -2.3] | 8 |



## Wins and losses against STAC-Single per setting (RUN.25; Δ and task-level 95 % interval; W = interval above 0, L = below 0, · = includes 0)

**seen**

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | W / L |
|---|---|---|---|---|---|---|
| stack_shrunk | -4.2 [-7.9, -2.0] L | +17.7 [+7.2, +29.0] W | +4.8 [+2.5, +7.0] W | -0.2 [-1.4, +1.1] · | -1.4 [-3.9, +1.7] · | 2 / 1 |
| gbt_offset_exact | -5.5 [-7.4, -3.4] L | +10.5 [+1.1, +20.9] W | +4.9 [+2.3, +7.1] W | -1.7 [-3.8, +0.4] · | -2.1 [-5.5, +1.2] · | 2 / 1 |
| d2_ph_task | +1.2 [-5.5, +8.9] · | +5.1 [-0.5, +11.3] · | +1.2 [-0.6, +3.2] · | +1.0 [-0.8, +3.0] · | -3.4 [-5.5, -1.8] L | 0 / 1 |
| sel_nested | -3.6 [-10.0, -0.4] L | +8.1 [-2.0, +18.5] · | +2.0 [-0.2, +3.9] · | +0.1 [-0.5, +0.8] · | -1.9 [-5.5, +3.5] · | 0 / 1 |
| d1_gbt2_tstd | -7.2 [-16.5, -1.3] L | +15.4 [+5.0, +27.1] W | +1.1 [-0.8, +3.1] · | -6.7 [-11.3, -1.5] L | -1.2 [-11.0, +9.9] · | 1 / 2 |
| d2_cusum_task | -0.5 [-6.0, +4.8] · | +7.0 [+1.6, +12.6] W | +0.4 [-1.4, +2.4] · | -1.3 [-3.9, +1.2] · | -4.6 [-7.6, -2.4] L | 1 / 1 |
| d6_cross_rank | -1.3 [-2.4, -0.2] L | +9.1 [-1.8, +20.6] · | -1.9 [-4.7, +0.3] · | -2.8 [-5.2, -0.4] L | -2.4 [-8.9, +1.2] · | 0 / 2 |
| d1_gbt_all_tstd | -13.0 [-23.9, -6.4] L | +14.9 [+2.6, +27.7] W | +4.3 [+1.1, +7.2] W | -7.9 [-13.8, -2.3] L | -9.4 [-24.8, +2.0] · | 2 / 2 |

**unseen**

| variant | pi0 | OpenVLA | GR00T | pi0.5-S | pi0.5-L | W / L |
|---|---|---|---|---|---|---|
| stack_shrunk | -0.2 [-2.4, +2.1] · | +6.7 [-4.1, +17.5] · | +0.5 [-1.3, +2.2] · | -1.3 [-3.0, +0.2] · | -1.6 [-3.1, -0.1] L | 0 / 1 |
| sel_nested | -2.0 [-4.4, +0.1] · | +2.5 [-4.0, +9.3] · | -1.2 [-3.1, -0.1] L | -0.3 [-1.2, +0.4] · | +0.0 [+0.0, +0.0] · | 0 / 1 |
| gbt_offset_exact | -2.9 [-6.7, +1.5] · | +6.6 [-10.5, +24.8] · | +0.1 [-3.7, +3.3] · | -3.9 [-6.7, -0.9] L | -2.6 [-8.2, +1.6] · | 0 / 1 |
| d6_cross_rank | +1.0 [-4.7, +6.1] · | +3.8 [-9.6, +19.4] · | -2.6 [-5.4, -0.1] L | -1.4 [-3.6, +1.2] · | -9.8 [-21.7, -2.3] L | 0 / 2 |
| d2_ph_task | -3.2 [-12.1, +6.3] · | +1.6 [-4.9, +6.8] · | +0.5 [-1.2, +2.3] · | -2.8 [-6.8, +0.9] · | -5.4 [-12.2, +0.5] · | 0 / 0 |
| d2_cusum_task | -2.9 [-13.8, +7.9] · | +3.2 [-0.7, +6.8] · | -0.1 [-1.5, +1.4] · | -3.5 [-7.6, +0.6] · | -6.6 [-12.9, -1.4] L | 0 / 1 |
| d1_gbt2_tstd | -8.6 [-16.4, -1.0] L | +10.6 [-0.2, +23.5] · | -1.8 [-4.6, +0.6] · | -7.5 [-11.9, -2.8] L | -4.2 [-10.3, +2.2] · | 0 / 2 |
| d1_gbt_all_tstd | -11.4 [-21.4, -2.3] L | +7.4 [-8.7, +23.5] · | -0.7 [-5.4, +3.4] · | -12.1 [-16.5, -6.8] L | -11.0 [-24.5, -0.6] L | 0 / 3 |

## What the nested choices did

**sel_nested — chosen**

- pi0_libero: ref_stac 13, d1_gbt_all_tstd 1, d1_gbt2_tstd 1, d2_cusum_task 1 (of 16 units)
- openvla_libero: d1_gbt2_tstd 5, d13_stack_lin 4, ref_stac 4, d1_gbt_all_tstd 2, d2_ewma_task 1 (of 16 units)
- groot_robocasa: ref_stac 8, d1_gbt_all_tstd 6, d2_cusum_task 1, d13_stack_lin 1 (of 16 units)
- pi05_robocasa: ref_stac 14, d2_ewma_task 1, d13_stack_lin 1 (of 16 units)
- pi05_robocasa_multistage: ref_stac 13, d1_gbt2_tstd 2, d2_ewma_task 1 (of 16 units)

**gbt_offset_exact — n_trees**

- pi0_libero: 0: 7, 10: 1, 20: 2, 30: 2, 40: 1, 50: 1, 60: 1, 120: 1
- openvla_libero: 0: 2, 10: 3, 20: 3, 40: 1, 50: 2, 60: 1, 70: 1, 80: 1, 90: 1, 100: 1
- groot_robocasa: 0: 1, 10: 3, 20: 3, 30: 1, 40: 2, 50: 2, 60: 1, 70: 1, 120: 2
- pi05_robocasa: 0: 8, 10: 2, 20: 1, 30: 1, 60: 1, 100: 1, 110: 1, 120: 1
- pi05_robocasa_multistage: 0: 12, 10: 1, 60: 1, 70: 1, 120: 1

**stack_shrunk — lam**

- pi0_libero: 0.0: 2, 10.0: 1, 100.0: 5, 10000.0: 8
- openvla_libero: 10.0: 10, 100.0: 5, 10000.0: 1
- groot_robocasa: 10.0: 5, 100.0: 8, 1000.0: 1, 10000.0: 2
- pi05_robocasa: 0.0: 1, 10.0: 1, 100.0: 2, 1000.0: 4, 10000.0: 8
- pi05_robocasa_multistage: 0.0: 1, 10.0: 4, 100.0: 1, 1000.0: 2, 10000.0: 8

**stack_shrunk — weights**

- pi0_libero: mean 5.85, 0.08, 0.40
- openvla_libero: mean 0.73, 0.44, 0.02
- groot_robocasa: mean 1.58, 0.53, 0.06
- pi05_robocasa: mean 2.14, 0.05, 0.09
- pi05_robocasa_multistage: mean 1.35, 0.05, 0.24

## Seconds per variant (CPU, fit + score, all settings and both protocols; budget 3,600)

| variant | CPU s | wall s | status |
|---|---|---|---|
| gbt_offset_exact | 3076.6 | 1603.3 | ok  |
| sel_nested | 655.9 | 342.8 | ok  |
| stack_shrunk | 524.6 | 231.9 | ok  |
| d6_cross_rank | 324.4 | 73.9 | ok  |
| d1_gbt_all_tstd | 309.2 | 180.5 | ok  |
| d1_gbt2_tstd | 181.0 | 76.8 | ok  |
| d2_cusum_task | 2.8 | 8.6 | ok  |
| d2_ph_task | 2.2 | 8.4 | ok  |
| ref_stac_tasknorm | 0.4 | 18.8 | ok  |
| ref_stac | 0.1 | 15.4 | ok  |
| ref_lookup | 0.0 | 10.3 | ok  |
| gate_timer | 0.0 | 6.4 | ok  |
