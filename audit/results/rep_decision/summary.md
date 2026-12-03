# B6: forward-in-time composition of replicate history and run-time monitor (LIBERO-10, SmolVLA, set E)

Script `scripts/rep_decision.py` (driver `scripts/rep_decision.sh`); every definition below is also in the script's docstring. CPU only, pure function of saved scores / labels.

## Design and definitions

- **Scenes and episodes.** 500 LIBERO-10 scenes (10 tasks x 50 initial states). Each scene has five exact replicates (same simulator state, different policy noise): seed 0 (campaign 1) and seeds 2, 3, 4, 5 (campaign 2). HISTORY = seeds 0 and 2; k = number of failures among them (0, 1, 2). DECISION episodes = seeds 3, 4, 5 (1,500). Rules act on decision episodes only; history episodes are never stopped.
- **Length / time.** L = number of policy calls (re-plan every 10 env steps); every failure runs to the step limit (500 env steps = 50 calls). Abort time a: 0 = not started (refused), t = stopped after t calls, inf = runs to its end; stopped means a <= L.
- **Metrics** (v1/v2 definitions, `scripts/opv_analysis.py`). Failing-attempt time saved % = sum over failures of (L - min(a, L)) / sum over failures of L. Successes lost % = successes with a <= L / successes. Failures caught % = failures with a < L / failures. Sums over the pooled test folds before ratios.
- **Score.** STAC-Single = cumulative chunk-overlap error, stac_single_k = sum_{j<=k} tce_j (`rep_features.py`, replan 10, overlap 40 steps); alarm at the first call whose score reaches the threshold.
- **Folds.** The audit's 5 seen folds of LIBERO-10 (`results/own/audit/folds/libero_10/seen_*.json`, `scripts/ownaudit_folds.py`, built on campaign-1 outcomes only): scene-level, all episodes of a scene in one part, train 64 % / val 16 % / test 20 % of the scenes per fold; every scene is a test scene exactly once. Only DECISION episodes of a part are used inside it: train -> task failure rates (task gate); train + val successes -> timer quantiles; val -> conformal calibration of thresholds and parameter selection (leave-one-out for calibration successes); test -> reported numbers, pooled over the 5 test folds (1,500 decision episodes).
- **Components** (v2, code reused unchanged). Task gate(c): refuse every episode of a task whose train failure rate >= c (c in {off} U the train rates of all folds). Timer(a): per task Q = (1-a) quantile (numpy 'higher') of the task's train+val success lengths, stop at call floor(Q)+1 if L > Q; off for a task with < 5 such successes. Detector global(a): ONE threshold tau = split-conformal `fcp_tau` (ceil((n+1)(1-a))/n quantile, capped at the max) of the whole-episode max score of the val successes that start; ALPHAS = [0.01, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3].
- **R0** task gate + per-task timer: v2 `gate+timer` grid (c x {off, timer a}).
- **R1** STAC-Single alone, global tau, a in ALPHAS.
- **R1b** task gate + STAC-Single OR timer: v2 `gate+X_global OR timer` grid: c x ([for a: det a/2 with timer a/2 | det a alone | timer a alone] + all off); tau calibrated on the val successes of non-gated tasks.
- **R2** replicate gate alone: refuse (a = 0) a decision episode if k >= j; j in {1, 2} chosen on val; R2_j1 / R2_j2 = fixed j (no selection).
- **R3** replicate gate then R1b: joint grid j in {off, 2, 1} x the R1b grid (contains R1b = j off, and R2 = all other components off); tau calibrated on val successes that are admitted (k < j) and not task-gated; timer and gate rates unchanged.
- **R4** history-dependent threshold: for each k in {0, 1, 2} a level l_k in {+inf = never alarm} U TA U {-inf = refuse at start}, TA = [0.005, 0.01, 0.02, 0.025, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3]; tau_k = fcp_tau(whole-episode max of the val successes with history count k, l_k) (LOO on val); OR per-task timer at a_T in {off} U TA. Joint grid 12^3 x 11 = 19,008 points. No task gate. R4 contains R2 (levels never/refuse) and the timer alone, but not R1 (its thresholds are calibrated per k).
- **R5** (reference, NOT deployable): R4 with k replaced by k5 = failures among the scene's other four replicates (seeds {0, 2, 3, 4, 5} without the episode itself; uses the outcomes of the other decision episodes); grid 12^5 x 11.
- **_P rows** (optional): the same rules with ActProbe full (seed ensemble = mean of the 3 training seeds' per-call scores, `results/rep_probes/cache/scores_full.npz`) in place of STAC-Single. Each scene is scored by the all40 seen-fold model whose test part holds the scene (asserted); hence val-scene calibration scores come from models trained on campaign-1 episodes (seeds 0/1) of other scenes including the fold's test scenes (never on decision episodes): cross-fitted, a mild departure from strict fold separation.
- **Selection** at budget B: among grid points with val (LOO) successes lost <= B, the one with the highest val failing time saved; ties as v2 `select2` (lower val loss, smaller family alpha, fewer gated tasks, fewer components), remaining ties by grid order (R3: replicate gate off, then j = 2, then j = 1; R4/R5: least aggressive levels first, k = 0 first). No feasible point in a fold -> the rule does nothing there (0 / 0). **Primary = per-fold**: test fold f uses parameters selected on fold f's val scenes only (strictly non-test scenes). **Sensitivity = pooled** (exactly v2 / opv_own): one parameter tuple selected on val counts summed over the 5 folds (these val parts contain fold f's test scenes), thresholds still per fold.
- **Bootstrap**: selected parameters fixed; 2,000 resamples shared by all rules (`rep_common.boot_weights`, seed 20261118, the resamples of results/rep/summary.md): `init` = scenes resampled with replacement within task, `task` = tasks resampled with all their scenes; 95 % percentile intervals; differences paired on common resamples.
- **Charged** accounting (c): the two history attempts of every test scene are counted as executed and never stopped: successes += history successes (1,000 history episodes: 698 successes, 302 failures x 50 calls), failing time += history failing time; numerators unchanged; same selected parameters. For R0 / R1 / R1b, which use no history, the charged numbers are given only for comparison (a deployment of them would not need the history attempts).

## Counts (decision episodes, pooled test folds)

| group | value | scenes | decision episodes | failures | successes |
|---|---|---|---|---|---|
| k | 0 | 299 | 897 | 77 | 820 |
| k | 1 | 100 | 300 | 155 | 145 |
| k | 2 | 101 | 303 | 256 | 47 |
| k5 | 0 | 282 | 778 | 34 | 744 |
| k5 | 1 | 92 | 172 | 47 | 125 |
| k5 | 2 | 90 | 169 | 93 | 76 |
| k5 | 3 | 77 | 152 | 98 | 54 |
| k5 | 4 | 85 | 229 | 216 | 13 |

Total decision episodes 1500, failures 488, successes 1012. History: 1000 episodes, 302 failures; scenes by k: {0: 299, 1: 100, 2: 101}.

## Main table (primary: per-fold selection; evaluated on decision episodes)

Test numbers (%) pooled over the 5 test folds, intervals = 95 % bootstrap [scenes within task] [tasks]. val = pooled over folds of each fold's val (LOO) value at its selected point. Params: fold: R4/R5 levels for k = 0/1/2 (R5: k5 = 0..4) + timer; 'never' = +inf, 'refuse' = -inf.

### Per-fold selection, budget 10%

| rule | failing time saved % [init] [task] | successes lost % [init] [task] | failures caught % | val saved / lost % | folds feasible | params per fold |
|---|---|---|---|---|---|---|
| R0 task gate + timer | 31.2 [27.9, 34.6] [7.1, 60.9] | 9.4 [7.2, 11.8] [2.3, 23.5] | 73.2 | 35.1 / 8.5 | 5/5 | 0: gate c=0.6061 + timer a=0.01 | 1: gate c=0.6989 + timer a=0.02 | 2: gate c=0.5625 + timer a=0.01 | 3: gate c=0.6559 + timer a=0.01 | 4: gate c=0.6771 + timer a=0.02 |
| R1 STAC-Single, global tau | 47.9 [45.3, 50.6] [36.8, 59.6] | 7.9 [5.9, 10.0] [4.4, 12.4] | 90.6 | 48.2 / 9.6 | 5/5 | 0: det a=0.1 | 1: det a=0.1 | 2: det a=0.1 | 3: det a=0.1 | 4: det a=0.1 |
| R1b gate + STAC-Single OR timer | 48.2 [45.1, 51.3] [32.3, 63.8] | 8.5 [6.4, 10.8] [3.6, 15.9] | 90.4 | 50.2 / 9.6 | 5/5 | 0: gate c=0.6061 + det a=0.05 | 1: det a=0.1 | 2: gate c=0.5625 + det a=0.01 | 3: det a=0.1 | 4: det a=0.075 + timer a=0.075 |
| R2 replicate gate (j on val) | 52.5 [45.5, 59.7] [42.9, 63.0] | 4.6 [2.9, 6.5] [2.4, 7.8] | 52.5 | 55.1 / 4.9 | 5/5 | 0: rep k>=2 | 1: rep k>=2 | 2: rep k>=2 | 3: rep k>=2 | 4: rep k>=2 |
| R2 fixed j = 1 (refuse if k >= 1) | 84.2 [79.5, 88.8] [78.5, 88.2] | 19.0 [15.7, 22.5] [11.2, 30.1] | 84.2 | 82.1 / 18.4 | 5/5 | 0: rep k>=1 | 1: rep k>=1 | 2: rep k>=1 | 3: rep k>=1 | 4: rep k>=1 |
| R2 fixed j = 2 (refuse if k = 2) | 52.5 [45.5, 59.7] [42.9, 63.0] | 4.6 [2.9, 6.5] [2.4, 7.8] | 52.5 | 55.1 / 4.9 | 5/5 | 0: rep k>=2 | 1: rep k>=2 | 2: rep k>=2 | 3: rep k>=2 | 4: rep k>=2 |
| R3 replicate gate, then gate + STAC OR timer | 68.3 [63.2, 73.2] [59.5, 78.7] | 9.7 [7.3, 12.2] [5.8, 15.5] | 94.1 | 70.9 / 9.4 | 5/5 | 0: rep k>=2 + det a=0.01 + timer a=0.01 | 1: rep k>=2 + det a=0.025 + timer a=0.025 | 2: rep k>=2 + gate c=0.6452 + det a=0.01 + timer a=0.01 | 3: rep k>=2 + det a=0.05 | 4: rep k>=2 + det a=0.05 + timer a=0.05 |
| R4 per-k STAC threshold OR timer | 71.8 [67.4, 76.3] [63.9, 80.1] | 12.0 [9.4, 14.5] [8.1, 17.4] | 96.3 | 73.1 / 9.6 | 5/5 | 0: 0.005/0.15/refuse + timer 0.005 | 1: 0.02/0.15/refuse + timer 0.02 | 2: 0.025/0.2/refuse + timer 0.1 | 3: 0.05/0.2/refuse + timer off | 4: 0.025/0.3/refuse + timer 0.02 |
| R5 (reference) per-k5 threshold OR timer | 75.9 [71.3, 80.2] [70.0, 81.7] | 12.0 [9.6, 14.5] [8.3, 16.9] | 91.8 | 75.2 / 9.7 | 5/5 | 0: never/never/0.2/refuse/refuse + timer off | 1: 0.005/0.2/0.005/refuse/refuse + timer 0.005 | 2: 0.02/0.2/0.15/refuse/refuse + timer 0.075 | 3: never/0.075/refuse/0.3/refuse + timer off | 4: 0.005/0.1/0.3/refuse/refuse + timer 0.02 |
| R1_P ActProbe, global tau | 57.9 [55.4, 60.5] [48.5, 66.5] | 10.0 [7.8, 12.2] [5.4, 16.5] | 98.0 | 57.9 / 9.7 | 5/5 | 0: det a=0.1 | 1: det a=0.1 | 2: det a=0.1 | 3: det a=0.1 | 4: det a=0.1 |
| R1b_P gate + ActProbe OR timer | 57.9 [55.4, 60.5] [48.5, 66.5] | 10.0 [7.8, 12.2] [5.4, 16.5] | 98.0 | 57.9 / 9.7 | 5/5 | 0: det a=0.1 | 1: det a=0.1 | 2: det a=0.1 | 3: det a=0.1 | 4: det a=0.1 |
| R3_P replicate gate, then gate + ActProbe OR timer | 70.3 [65.6, 75.1] [63.6, 77.8] | 9.3 [7.0, 11.7] [6.9, 12.5] | 97.5 | 72.5 / 9.5 | 5/5 | 0: rep k>=2 + det a=0.01 + timer a=0.01 | 1: rep k>=2 + det a=0.025 + timer a=0.025 | 2: rep k>=2 + det a=0.05 + timer a=0.05 | 3: rep k>=2 + det a=0.05 | 4: rep k>=2 + det a=0.05 + timer a=0.05 |
| R4_P per-k ActProbe threshold OR timer | 73.7 [69.4, 78.1] [67.8, 79.5] | 11.2 [8.7, 13.7] [6.5, 17.5] | 95.3 | 76.5 / 9.7 | 5/5 | 0: never/0.3/refuse + timer off | 1: 0.02/0.2/refuse + timer 0.02 | 2: 0.05/0.2/refuse + timer off | 3: 0.025/0.2/refuse + timer 0.005 | 4: 0.025/0.3/refuse + timer 0.02 |

### Per-fold selection, budget 5%

| rule | failing time saved % [init] [task] | successes lost % [init] [task] | failures caught % | val saved / lost % | folds feasible | params per fold |
|---|---|---|---|---|---|---|
| R0 task gate + timer | 16.3 [13.1, 19.6] [10.5, 22.4] | 5.1 [3.3, 7.0] [3.6, 6.8] | 65.6 | 16.1 / 3.3 | 5/5 | 0: gate c=0.6061 | 1: timer a=0.05 | 2: timer a=0.1 | 3: timer a=0.01 | 4: timer a=0.02 |
| R1 STAC-Single, global tau | 37.8 [35.2, 40.3] [26.4, 49.9] | 4.4 [3.0, 6.0] [2.0, 7.7] | 83.2 | 37.8 / 4.8 | 5/5 | 0: det a=0.05 | 1: det a=0.05 | 2: det a=0.05 | 3: det a=0.05 | 4: det a=0.05 |
| R1b gate + STAC-Single OR timer | 37.8 [35.2, 40.3] [26.4, 49.9] | 4.4 [3.0, 6.0] [2.0, 7.7] | 83.2 | 37.8 / 4.8 | 5/5 | 0: det a=0.05 | 1: det a=0.05 | 2: det a=0.05 | 3: det a=0.05 | 4: det a=0.05 |
| R2 replicate gate (j on val) | 28.1 [21.9, 34.9] [21.3, 35.3] | 3.4 [1.9, 5.0] [1.8, 5.6] | 28.1 | 32.7 / 2.4 | 3/5 | 0: none feasible | 1: none feasible | 2: rep k>=2 | 3: rep k>=2 | 4: rep k>=2 |
| R2 fixed j = 1 (refuse if k >= 1) | 84.2 [79.5, 88.8] [78.5, 88.2] | 19.0 [15.7, 22.5] [11.2, 30.1] | 84.2 | 82.1 / 18.4 | 5/5 | 0: rep k>=1 | 1: rep k>=1 | 2: rep k>=1 | 3: rep k>=1 | 4: rep k>=1 |
| R2 fixed j = 2 (refuse if k = 2) | 52.5 [45.5, 59.7] [42.9, 63.0] | 4.6 [2.9, 6.5] [2.4, 7.8] | 52.5 | 55.1 / 4.9 | 5/5 | 0: rep k>=2 | 1: rep k>=2 | 2: rep k>=2 | 3: rep k>=2 | 4: rep k>=2 |
| R3 replicate gate, then gate + STAC OR timer | 47.4 [42.2, 53.0] [38.3, 58.1] | 6.3 [4.4, 8.5] [4.2, 9.3] | 77.7 | 51.4 / 4.8 | 5/5 | 0: det a=0.05 | 1: det a=0.05 | 2: rep k>=2 + det a=0.01 + timer a=0.01 | 3: rep k>=2 | 4: rep k>=2 + timer a=0.02 |
| R4 per-k STAC threshold OR timer | 46.4 [41.2, 51.7] [37.9, 56.6] | 5.8 [4.1, 7.7] [3.2, 9.6] | 81.6 | 50.2 / 4.8 | 5/5 | 0: 0.005/0.1/0.3 + timer 0.005 | 1: 0.02/0.075/0.3 + timer 0.025 | 2: 0.005/0.005/refuse + timer off | 3: never/never/refuse + timer off | 4: 0.005/never/refuse + timer 0.025 |
| R5 (reference) per-k5 threshold OR timer | 61.4 [56.1, 66.8] [52.6, 71.5] | 7.2 [5.3, 9.2] [4.8, 10.6] | 90.2 | 64.5 / 4.8 | 5/5 | 0: 0.005/0.005/0.2/0.3/refuse + timer off | 1: 0.005/0.2/0.005/never/refuse + timer 0.005 | 2: 0.02/0.005/0.005/0.3/refuse + timer 0.075 | 3: 0.005/0.075/0.2/0.3/refuse + timer off | 4: never/0.1/0.15/0.3/refuse + timer 0.02 |
| R1_P ActProbe, global tau | 47.6 [44.8, 50.4] [37.9, 57.7] | 3.8 [2.5, 5.2] [1.9, 6.3] | 95.5 | 48.2 / 4.8 | 5/5 | 0: det a=0.05 | 1: det a=0.05 | 2: det a=0.05 | 3: det a=0.05 | 4: det a=0.05 |
| R1b_P gate + ActProbe OR timer | 47.6 [44.8, 50.4] [37.9, 57.7] | 3.8 [2.5, 5.2] [1.9, 6.3] | 95.5 | 48.2 / 4.8 | 5/5 | 0: det a=0.05 | 1: det a=0.05 | 2: det a=0.05 | 3: det a=0.05 | 4: det a=0.05 |
| R3_P replicate gate, then gate + ActProbe OR timer | 50.4 [46.2, 54.9] [41.2, 61.2] | 5.5 [3.8, 7.4] [3.6, 8.2] | 90.6 | 54.0 / 4.8 | 5/5 | 0: det a=0.05 | 1: det a=0.05 | 2: rep k>=2 + det a=0.01 + timer a=0.01 | 3: det a=0.05 | 4: rep k>=2 + timer a=0.02 |
| R4_P per-k ActProbe threshold OR timer | 47.9 [42.7, 53.5] [39.3, 57.4] | 5.4 [3.7, 7.4] [2.9, 8.9] | 75.8 | 52.2 / 4.8 | 5/5 | 0: 0.005/0.2/0.3 + timer off | 1: 0.005/0.2/0.3 + timer 0.01 | 2: 0.005/0.005/refuse + timer off | 3: never/never/refuse + timer off | 4: 0.005/never/refuse + timer 0.025 |

## (a) Paired bootstrap differences (rule 1 - rule 2, percentage points; per-fold selection)

Read Δ saved together with Δ lost: the rules are not at the same realised loss.

| budget | pair | Δ saved [init] [task] | Δ lost [init] [task] |
|---|---|---|---|
| 10% | R3 - R1b | +20.1 [+15.5, +24.7] [+13.5, +28.1] | +1.2 [-0.9, +3.4] [-2.6, +4.2] |
| 10% | R4 - R1b | +23.6 [+19.3, +28.0] [+15.3, +32.5] | +3.5 [+0.7, +6.2] [-0.7, +7.2] |
| 10% | R4 - R3 | +3.5 [+2.1, +5.1] [+0.9, +6.0] | +2.3 [+0.3, +4.1] [-0.3, +4.6] |
| 10% | R2 - R0 | +21.3 [+14.0, +28.9] [+0.4, +42.8] | -4.7 [-7.6, -2.0] [-16.4, +2.8] |
| 10% | R5 - R4 | +4.1 [+0.6, +7.6] [+0.3, +7.2] | +0.0 [-2.0, +2.1] [-2.3, +1.9] |
| 10% | R1b - R1 | +0.3 [-2.1, +2.6] [-6.5, +6.6] | +0.6 [-1.4, +2.7] [-2.9, +5.9] |
| 10% | R3 - R2 | +15.8 [+12.9, +18.8] [+11.6, +20.4] | +5.0 [+3.3, +7.0] [+2.4, +8.8] |
| 10% | R4 - R1 | +23.9 [+19.8, +28.0] [+19.9, +27.9] | +4.1 [+1.9, +6.2] [+1.7, +6.8] |
| 10% | R1_P - R1 | +10.0 [+8.2, +12.0] [+5.3, +13.4] | +2.1 [+0.2, +4.0] [-1.3, +6.1] |
| 10% | R3_P - R3 | +2.1 [+0.1, +3.9] [-0.9, +4.7] | -0.4 [-2.2, +1.3] [-4.6, +2.8] |
| 10% | R4_P - R4 | +1.9 [+0.2, +3.6] [-1.6, +5.3] | -0.8 [-2.5, +0.9] [-2.9, +1.3] |
| 5% | R3 - R1b | +9.6 [+4.8, +14.7] [+5.5, +14.3] | +1.9 [+0.2, +3.7] [+0.1, +3.9] |
| 5% | R4 - R1b | +8.6 [+3.7, +13.7] [+4.4, +13.7] | +1.4 [-0.2, +3.1] [-0.6, +3.8] |
| 5% | R4 - R3 | -1.0 [-2.0, +0.1] [-2.5, +0.9] | -0.5 [-1.6, +0.4] [-1.8, +0.7] |
| 5% | R2 - R0 | +11.8 [+4.4, +19.8] [+5.1, +18.7] | -1.8 [-3.9, +0.5] [-3.8, +0.5] |
| 5% | R5 - R4 | +15.0 [+10.0, +19.9] [+11.1, +17.7] | +1.4 [-0.5, +3.2] [-0.1, +2.9] |
| 5% | R1b - R1 | +0.0 [+0.0, +0.0] [+0.0, +0.0] | +0.0 [+0.0, +0.0] [+0.0, +0.0] |
| 5% | R3 - R2 | +19.3 [+16.0, +22.7] [+13.5, +24.4] | +3.0 [+1.7, +4.6] [+1.5, +4.6] |
| 5% | R4 - R1 | +8.6 [+3.7, +13.7] [+4.4, +13.7] | +1.4 [-0.2, +3.1] [-0.6, +3.8] |
| 5% | R1_P - R1 | +9.8 [+7.8, +11.9] [+5.6, +13.5] | -0.7 [-2.0, +0.6] [-3.0, +1.5] |
| 5% | R3_P - R3 | +3.0 [-0.3, +6.3] [+1.2, +5.1] | -0.8 [-1.9, +0.3] [-1.9, +0.0] |
| 5% | R4_P - R4 | +1.5 [+0.0, +3.2] [-0.1, +2.5] | -0.4 [-1.5, +0.8] [-1.7, +0.9] |

## (b) Where R1's saving comes from (R1 = STAC-Single global tau, per-fold selection), split by history

k = failures among seeds 0 and 2 (the deployable history); k5 = failures among the scene's other four replicates (R5's leave-one-out count). saved / lost: init-bootstrap 95 % interval.

### R1 STAC-Single, global tau, budget 10%

| group | value | scenes | decision eps | failures | successes | failing time saved % | successes lost % (n) | failures alarmed before the end % (n) |
|---|---|---|---|---|---|---|---|---|
| k | 0 | 299 | 897 | 77 | 820 | 41.9 [35.3, 48.3] | 5.0 [3.3, 7.0] (41) | 90.9 (70) |
| k | 1 | 100 | 300 | 155 | 145 | 39.8 [35.3, 44.5] | 16.6 [9.2, 24.2] (24) | 83.9 (130) |
| k | 2 | 101 | 303 | 256 | 47 | 54.6 [50.6, 58.6] | 31.9 [17.6, 48.2] (15) | 94.5 (242) |
| k5 | 0 | 282 | 778 | 34 | 744 | 38.2 [31.2, 44.4] | 3.8 [2.1, 5.6] (28) | 88.2 (30) |
| k5 | 1 | 92 | 172 | 47 | 125 | 46.9 [40.3, 52.9] | 16.8 [8.6, 25.2] (21) | 89.4 (42) |
| k5 | 2 | 90 | 169 | 93 | 76 | 38.7 [32.1, 45.3] | 13.2 [4.6, 23.2] (10) | 83.9 (78) |
| k5 | 3 | 77 | 152 | 98 | 54 | 42.1 [35.9, 48.0] | 29.6 [16.3, 43.8] (16) | 87.8 (86) |
| k5 | 4 | 85 | 229 | 216 | 13 | 56.3 [51.7, 60.9] | 38.5 [12.5, 66.7] (5) | 95.4 (206) |

### R1 STAC-Single, global tau, budget 5%

| group | value | scenes | decision eps | failures | successes | failing time saved % | successes lost % (n) | failures alarmed before the end % (n) |
|---|---|---|---|---|---|---|---|---|
| k | 0 | 299 | 897 | 77 | 820 | 32.3 [26.0, 38.5] | 2.8 [1.6, 4.3] (23) | 79.2 (61) |
| k | 1 | 100 | 300 | 155 | 145 | 30.6 [26.3, 35.0] | 8.3 [3.6, 14.0] (12) | 76.8 (119) |
| k | 2 | 101 | 303 | 256 | 47 | 43.7 [39.9, 47.8] | 21.3 [8.9, 35.9] (10) | 88.3 (226) |
| k5 | 0 | 282 | 778 | 34 | 744 | 27.8 [21.4, 34.0] | 1.6 [0.6, 2.9] (12) | 76.5 (26) |
| k5 | 1 | 92 | 172 | 47 | 125 | 38.5 [32.7, 44.3] | 12.0 [4.8, 19.8] (15) | 83.0 (39) |
| k5 | 2 | 90 | 169 | 93 | 76 | 30.2 [24.0, 36.6] | 6.6 [1.5, 12.5] (5) | 74.2 (69) |
| k5 | 3 | 77 | 152 | 98 | 54 | 30.6 [24.8, 36.4] | 18.5 [7.0, 31.7] (10) | 80.6 (79) |
| k5 | 4 | 85 | 229 | 216 | 13 | 45.7 [41.3, 50.3] | 23.1 [0.0, 50.0] (3) | 89.4 (193) |

### R1_P ActProbe, global tau, budget 10%

| group | value | scenes | decision eps | failures | successes | failing time saved % | successes lost % (n) | failures alarmed before the end % (n) |
|---|---|---|---|---|---|---|---|---|
| k | 0 | 299 | 897 | 77 | 820 | 49.2 [43.3, 54.9] | 6.0 [3.9, 8.2] (49) | 98.7 (76) |
| k | 1 | 100 | 300 | 155 | 145 | 51.5 [47.5, 56.0] | 24.1 [15.2, 33.1] (35) | 95.5 (148) |
| k | 2 | 101 | 303 | 256 | 47 | 64.4 [61.1, 68.0] | 36.2 [21.8, 51.5] (17) | 99.2 (254) |
| k5 | 0 | 282 | 778 | 34 | 744 | 42.4 [36.3, 48.4] | 5.1 [3.1, 7.4] (38) | 97.1 (33) |
| k5 | 1 | 92 | 172 | 47 | 125 | 57.7 [52.2, 63.0] | 15.2 [7.2, 24.4] (19) | 97.9 (46) |
| k5 | 2 | 90 | 169 | 93 | 76 | 51.8 [45.9, 58.0] | 25.0 [13.6, 36.5] (19) | 96.8 (90) |
| k5 | 3 | 77 | 152 | 98 | 54 | 50.5 [45.0, 55.8] | 37.0 [23.9, 51.2] (20) | 95.9 (94) |
| k5 | 4 | 85 | 229 | 216 | 13 | 66.4 [62.5, 70.4] | 38.5 [12.5, 66.7] (5) | 99.5 (215) |

### R1_P ActProbe, global tau, budget 5%

| group | value | scenes | decision eps | failures | successes | failing time saved % | successes lost % (n) | failures alarmed before the end % (n) |
|---|---|---|---|---|---|---|---|---|
| k | 0 | 299 | 897 | 77 | 820 | 39.1 [33.0, 44.9] | 2.1 [1.1, 3.2] (17) | 97.4 (75) |
| k | 1 | 100 | 300 | 155 | 145 | 39.9 [35.9, 44.1] | 8.3 [3.6, 13.7] (12) | 91.6 (142) |
| k | 2 | 101 | 303 | 256 | 47 | 54.8 [50.7, 59.0] | 19.1 [5.9, 34.9] (9) | 97.3 (249) |
| k5 | 0 | 282 | 778 | 34 | 744 | 33.4 [26.2, 40.3] | 1.5 [0.6, 2.6] (11) | 94.1 (32) |
| k5 | 1 | 92 | 172 | 47 | 125 | 43.5 [37.6, 49.7] | 6.4 [2.0, 11.6] (8) | 95.7 (45) |
| k5 | 2 | 90 | 169 | 93 | 76 | 43.2 [37.9, 48.7] | 10.5 [2.9, 19.2] (8) | 96.8 (90) |
| k5 | 3 | 77 | 152 | 98 | 54 | 38.2 [32.1, 44.0] | 16.7 [5.1, 30.2] (9) | 90.8 (89) |
| k5 | 4 | 85 | 229 | 216 | 13 | 56.8 [52.6, 61.5] | 15.4 [0.0, 38.9] (2) | 97.2 (210) |

## (c) Charged: history attempts counted as executed, never stopped (per-fold selection)

Same selected parameters as the main table; denominators include the 1,000 history attempts of the test scenes (their successes and their failing time). R0 / R1 / R1b do not use the history; their charged rows are only a common-denominator comparison.

### Charged, per-fold selection, budget 10%

| rule | failing time saved % [init] [task] | successes lost % [init] [task] | failures caught % | val saved / lost % | folds feasible |
|---|---|---|---|---|---|
| R0 task gate + timer | 19.3 [17.3, 21.4] [4.4, 37.6] | 5.6 [4.2, 7.0] [1.4, 13.7] | 73.2 | 35.1 / 8.5 | 5/5 |
| R1 STAC-Single, global tau | 29.6 [27.8, 31.4] [22.9, 36.2] | 4.7 [3.5, 5.9] [2.6, 7.3] | 90.6 | 48.2 / 9.6 | 5/5 |
| R1b gate + STAC-Single OR timer | 29.8 [27.7, 31.7] [20.2, 38.9] | 5.0 [3.8, 6.4] [2.1, 9.3] | 90.4 | 50.2 / 9.6 | 5/5 |
| R2 replicate gate (j on val) | 32.4 [28.6, 36.3] [26.9, 38.6] | 2.7 [1.7, 3.9] [1.4, 4.6] | 52.5 | 55.1 / 4.9 | 5/5 |
| R2 fixed j = 1 (refuse if k >= 1) | 52.0 [49.6, 54.2] [48.7, 54.3] | 11.2 [9.2, 13.4] [6.6, 17.7] | 84.2 | 82.1 / 18.4 | 5/5 |
| R2 fixed j = 2 (refuse if k = 2) | 32.4 [28.6, 36.3] [26.9, 38.6] | 2.7 [1.7, 3.9] [1.4, 4.6] | 52.5 | 55.1 / 4.9 | 5/5 |
| R3 replicate gate, then gate + STAC OR timer | 42.2 [39.6, 44.7] [37.2, 47.9] | 5.7 [4.3, 7.2] [3.4, 9.1] | 94.1 | 70.9 / 9.4 | 5/5 |
| R4 per-k STAC threshold OR timer | 44.4 [42.1, 46.5] [39.8, 48.9] | 7.1 [5.5, 8.6] [4.8, 10.3] | 96.3 | 73.1 / 9.6 | 5/5 |
| R5 (reference) per-k5 threshold OR timer | 46.9 [44.1, 49.5] [43.5, 50.0] | 7.1 [5.6, 8.7] [4.9, 9.9] | 91.8 | 75.2 / 9.7 | 5/5 |
| R1_P ActProbe, global tau | 35.8 [34.0, 37.6] [30.2, 40.6] | 5.9 [4.6, 7.3] [3.2, 9.7] | 98.0 | 57.9 / 9.7 | 5/5 |
| R1b_P gate + ActProbe OR timer | 35.8 [34.0, 37.6] [30.2, 40.6] | 5.9 [4.6, 7.3] [3.2, 9.7] | 98.0 | 57.9 / 9.7 | 5/5 |
| R3_P replicate gate, then gate + ActProbe OR timer | 43.5 [40.9, 45.8] [39.8, 47.4] | 5.5 [4.1, 7.0] [4.1, 7.3] | 97.5 | 72.5 / 9.5 | 5/5 |
| R4_P per-k ActProbe threshold OR timer | 45.5 [43.2, 47.7] [42.1, 48.6] | 6.6 [5.1, 8.1] [3.9, 10.3] | 95.3 | 76.5 / 9.7 | 5/5 |

### Charged, per-fold selection, budget 5%

| rule | failing time saved % [init] [task] | successes lost % [init] [task] | failures caught % | val saved / lost % | folds feasible |
|---|---|---|---|---|---|
| R0 task gate + timer | 10.1 [8.1, 12.1] [6.5, 13.8] | 3.0 [2.0, 4.1] [2.1, 4.0] | 65.6 | 16.1 / 3.3 | 5/5 |
| R1 STAC-Single, global tau | 23.3 [21.7, 25.0] [16.4, 30.2] | 2.6 [1.8, 3.5] [1.2, 4.6] | 83.2 | 37.8 / 4.8 | 5/5 |
| R1b gate + STAC-Single OR timer | 23.3 [21.7, 25.0] [16.4, 30.2] | 2.6 [1.8, 3.5] [1.2, 4.6] | 83.2 | 37.8 / 4.8 | 5/5 |
| R2 replicate gate (j on val) | 17.3 [13.6, 21.3] [13.4, 21.5] | 2.0 [1.1, 3.0] [1.1, 3.3] | 28.1 | 32.7 / 2.4 | 3/5 |
| R2 fixed j = 1 (refuse if k >= 1) | 52.0 [49.6, 54.2] [48.7, 54.3] | 11.2 [9.2, 13.4] [6.6, 17.7] | 84.2 | 82.1 / 18.4 | 5/5 |
| R2 fixed j = 2 (refuse if k = 2) | 32.4 [28.6, 36.3] [26.9, 38.6] | 2.7 [1.7, 3.9] [1.4, 4.6] | 52.5 | 55.1 / 4.9 | 5/5 |
| R3 replicate gate, then gate + STAC OR timer | 29.3 [26.3, 32.3] [24.1, 35.1] | 3.7 [2.6, 5.0] [2.5, 5.5] | 77.7 | 51.4 / 4.8 | 5/5 |
| R4 per-k STAC threshold OR timer | 28.6 [25.7, 31.7] [23.8, 34.1] | 3.5 [2.4, 4.6] [1.9, 5.6] | 81.6 | 50.2 / 4.8 | 5/5 |
| R5 (reference) per-k5 threshold OR timer | 37.9 [34.9, 40.9] [32.9, 43.4] | 4.3 [3.1, 5.4] [2.8, 6.2] | 90.2 | 64.5 / 4.8 | 5/5 |
| R1_P ActProbe, global tau | 29.4 [27.6, 31.2] [23.6, 34.9] | 2.2 [1.5, 3.1] [1.1, 3.7] | 95.5 | 48.2 / 4.8 | 5/5 |
| R1b_P gate + ActProbe OR timer | 29.4 [27.6, 31.2] [23.6, 34.9] | 2.2 [1.5, 3.1] [1.1, 3.7] | 95.5 | 48.2 / 4.8 | 5/5 |
| R3_P replicate gate, then gate + ActProbe OR timer | 31.1 [28.7, 33.6] [25.8, 37.1] | 3.3 [2.2, 4.4] [2.1, 4.8] | 90.6 | 54.0 / 4.8 | 5/5 |
| R4_P per-k ActProbe threshold OR timer | 29.6 [26.6, 32.5] [24.5, 34.9] | 3.2 [2.2, 4.4] [1.7, 5.2] | 75.8 | 52.2 / 4.8 | 5/5 |

Charged paired differences:

| budget | pair | Δ saved [init] [task] | Δ lost [init] [task] |
|---|---|---|---|
| 10% | R3 - R1b | +12.4 [+9.6, +15.1] [+8.3, +17.4] | +0.7 [-0.5, +2.0] [-1.6, +2.4] |
| 10% | R4 - R1b | +14.6 [+12.0, +17.1] [+9.3, +20.1] | +2.0 [+0.4, +3.7] [-0.4, +4.3] |
| 10% | R4 - R3 | +2.2 [+1.3, +3.1] [+0.5, +3.7] | +1.3 [+0.2, +2.4] [-0.2, +2.7] |
| 10% | R2 - R0 | +13.1 [+8.8, +17.6] [+0.2, +26.2] | -2.8 [-4.4, -1.2] [-9.7, +1.7] |
| 10% | R5 - R4 | +2.5 [+0.4, +4.7] [+0.2, +4.5] | +0.0 [-1.2, +1.3] [-1.3, +1.1] |
| 10% | R1b - R1 | +0.2 [-1.3, +1.6] [-4.0, +4.0] | +0.4 [-0.8, +1.6] [-1.7, +3.4] |
| 10% | R3 - R2 | +9.8 [+7.9, +11.8] [+7.1, +12.6] | +3.0 [+2.0, +4.1] [+1.4, +5.2] |
| 10% | R4 - R1 | +14.8 [+12.4, +17.0] [+12.0, +17.3] | +2.4 [+1.1, +3.7] [+1.0, +3.9] |
| 10% | R1_P - R1 | +6.2 [+5.0, +7.4] [+3.2, +8.4] | +1.2 [+0.1, +2.4] [-0.7, +3.5] |
| 10% | R3_P - R3 | +1.3 [+0.1, +2.4] [-0.5, +3.0] | -0.2 [-1.3, +0.8] [-2.7, +1.6] |
| 10% | R4_P - R4 | +1.2 [+0.1, +2.2] [-1.0, +3.4] | -0.5 [-1.5, +0.5] [-1.7, +0.7] |
| 5% | R3 - R1b | +5.9 [+3.0, +8.9] [+3.4, +8.8] | +1.1 [+0.1, +2.2] [+0.1, +2.3] |
| 5% | R4 - R1b | +5.3 [+2.3, +8.3] [+2.7, +8.4] | +0.8 [-0.1, +1.9] [-0.3, +2.2] |
| 5% | R4 - R3 | -0.6 [-1.3, +0.1] [-1.5, +0.6] | -0.3 [-0.9, +0.2] [-1.0, +0.4] |
| 5% | R2 - R0 | +7.3 [+2.7, +12.1] [+3.2, +11.3] | -1.1 [-2.3, +0.3] [-2.3, +0.3] |
| 5% | R5 - R4 | +9.3 [+6.1, +12.4] [+6.8, +11.0] | +0.8 [-0.3, +1.9] [-0.1, +1.7] |
| 5% | R1b - R1 | +0.0 [+0.0, +0.0] [+0.0, +0.0] | +0.0 [+0.0, +0.0] [+0.0, +0.0] |
| 5% | R3 - R2 | +11.9 [+9.8, +14.0] [+8.4, +14.8] | +1.8 [+1.0, +2.7] [+0.9, +2.8] |
| 5% | R4 - R1 | +5.3 [+2.3, +8.3] [+2.7, +8.4] | +0.8 [-0.1, +1.9] [-0.3, +2.2] |
| 5% | R1_P - R1 | +6.1 [+4.8, +7.3] [+3.4, +8.4] | -0.4 [-1.2, +0.4] [-1.8, +0.9] |
| 5% | R3_P - R3 | +1.9 [-0.2, +3.9] [+0.7, +3.2] | -0.5 [-1.2, +0.2] [-1.1, +0.0] |
| 5% | R4_P - R4 | +1.0 [+0.0, +2.0] [-0.1, +1.6] | -0.2 [-0.9, +0.5] [-1.0, +0.5] |

## (d) Frontier: validation-selected point per budget (per-fold selection; test saved % (test lost %))

| rule | B = 2.5 % | B = 5 % | B = 7.5 % | B = 10 % | B = 15 % |
|---|---|---|---|---|---|
| R0 task gate + timer | 7.9 (3.2) | 16.3 (5.1) | 25.5 (7.5) | 31.2 (9.4) | 42.8 (15.8) |
| R1 STAC-Single, global tau | 28.5 (2.6) | 37.8 (4.4) | 37.8 (4.4) | 47.9 (7.9) | 55.3 (13.1) |
| R1b gate + STAC-Single OR timer | 28.5 (2.6) | 37.8 (4.4) | 39.8 (6.4) | 48.2 (8.5) | 56.8 (16.7) |
| R2 replicate gate (j on val) | 0.0 (0.0) †5 | 28.1 (3.4) †2 | 52.5 (4.6) | 52.5 (4.6) | 52.5 (4.6) |
| R2 fixed j = 1 (refuse if k >= 1) | 84.2 (19.0) | 84.2 (19.0) | 84.2 (19.0) | 84.2 (19.0) | 84.2 (19.0) |
| R2 fixed j = 2 (refuse if k = 2) | 52.5 (4.6) | 52.5 (4.6) | 52.5 (4.6) | 52.5 (4.6) | 52.5 (4.6) |
| R3 replicate gate, then gate + STAC OR timer | 28.5 (2.6) | 47.4 (6.3) | 64.4 (7.6) | 68.3 (9.7) | 72.9 (14.0) |
| R4 per-k STAC threshold OR timer | 29.8 (2.4) | 46.4 (5.8) | 67.8 (8.9) | 71.8 (12.0) | 75.3 (16.6) |
| R5 (reference) per-k5 threshold OR timer | 52.6 (3.9) | 61.4 (7.2) | 69.2 (10.0) | 75.9 (12.0) | 83.9 (16.6) |
| R1_P ActProbe, global tau | 31.0 (1.5) | 47.6 (3.8) | 47.6 (3.8) | 57.9 (10.0) | 63.2 (14.8) |
| R1b_P gate + ActProbe OR timer | 31.6 (1.7) | 47.6 (3.8) | 48.2 (6.0) | 57.9 (10.0) | 63.4 (14.7) |
| R3_P replicate gate, then gate + ActProbe OR timer | 31.6 (1.7) | 50.4 (5.5) | 65.6 (7.3) | 70.3 (9.3) | 75.5 (13.2) |
| R4_P per-k ActProbe threshold OR timer | 32.1 (2.2) | 47.9 (5.4) | 68.8 (6.4) | 73.7 (11.2) | 76.9 (15.4) |

†n = n folds without a feasible point (rule inactive there). Same with pooled (v2) selection:

| rule | B = 2.5 % | B = 5 % | B = 7.5 % | B = 10 % | B = 15 % |
|---|---|---|---|---|---|
| R0 task gate + timer | 5.8 (2.1) | 15.2 (4.5) | 25.9 (7.1) | 32.1 (10.1) | 43.8 (14.0) |
| R1 STAC-Single, global tau | 28.5 (2.6) | 37.8 (4.4) | 37.8 (4.4) | 47.9 (7.9) | 55.3 (13.1) |
| R1b gate + STAC-Single OR timer | 28.5 (2.6) | 37.8 (4.4) | 41.9 (6.7) | 47.6 (8.9) | 55.7 (12.5) |
| R2 replicate gate (j on val) | 0.0 (0.0) never* | 52.5 (4.6) | 52.5 (4.6) | 52.5 (4.6) | 52.5 (4.6) |
| R2 fixed j = 1 (refuse if k >= 1) | 84.2 (19.0) | 84.2 (19.0) | 84.2 (19.0) | 84.2 (19.0) | 84.2 (19.0) |
| R2 fixed j = 2 (refuse if k = 2) | 52.5 (4.6) | 52.5 (4.6) | 52.5 (4.6) | 52.5 (4.6) | 52.5 (4.6) |
| R3 replicate gate, then gate + STAC OR timer | 28.5 (2.6) | 52.5 (4.6) | 65.1 (7.1) | 69.4 (10.4) | 73.7 (13.1) |
| R4 per-k STAC threshold OR timer | 28.3 (2.4) | 52.5 (4.6) | 66.8 (7.2) | 71.8 (10.2) | 75.2 (13.8) |
| R5 (reference) per-k5 threshold OR timer | 51.0 (2.6) | 61.4 (4.8) | 69.3 (7.2) | 75.7 (9.2) | 79.2 (13.6) |
| R1_P ActProbe, global tau | 31.0 (1.5) | 47.6 (3.8) | 47.6 (3.8) | 57.9 (10.0) | 63.2 (14.8) |
| R1b_P gate + ActProbe OR timer | 31.0 (1.5) | 47.6 (3.8) | 49.7 (6.1) | 57.9 (10.0) | 62.5 (13.8) |
| R3_P replicate gate, then gate + ActProbe OR timer | 31.0 (1.5) | 52.5 (4.6) | 66.6 (6.2) | 73.1 (9.5) | 77.9 (14.6) |
| R4_P per-k ActProbe threshold OR timer | 30.8 (1.6) | 52.5 (4.6) | 68.8 (6.8) | 73.7 (9.1) | 77.2 (15.3) |

## Sensitivity: pooled (v2 / opv_own) selection

### Pooled selection, budget 10%

| rule | failing time saved % [init] [task] | successes lost % [init] [task] | failures caught % | val saved / lost % | folds feasible | params per fold |
|---|---|---|---|---|---|---|
| R0 task gate + timer | 32.1 [28.1, 36.3] [7.1, 62.6] | 10.1 [7.8, 12.5] [1.8, 24.3] | 57.6 | 34.1 / 10.0 | 5/5 | 0: gate c=0.5859 + timer a=0.01 | 1: gate c=0.5859 + timer a=0.01 | 2: gate c=0.5859 + timer a=0.01 | 3: gate c=0.5859 + timer a=0.01 | 4: gate c=0.5859 + timer a=0.01 |
| R1 STAC-Single, global tau | 47.9 [45.3, 50.6] [36.8, 59.6] | 7.9 [5.9, 10.0] [4.4, 12.4] | 90.6 | 48.2 / 9.6 | 5/5 | 0: det a=0.1 | 1: det a=0.1 | 2: det a=0.1 | 3: det a=0.1 | 4: det a=0.1 |
| R1b gate + STAC-Single OR timer | 47.6 [44.5, 50.6] [27.7, 71.4] | 8.9 [6.8, 11.0] [2.2, 22.3] | 83.6 | 48.4 / 9.7 | 5/5 | 0: gate c=0.6061 + det a=0.05 | 1: gate c=0.6061 + det a=0.05 | 2: gate c=0.6061 + det a=0.05 | 3: gate c=0.6061 + det a=0.05 | 4: gate c=0.6061 + det a=0.05 |
| R2 replicate gate (j on val) | 52.5 [45.5, 59.7] [42.9, 63.0] | 4.6 [2.9, 6.5] [2.4, 7.8] | 52.5 | 55.1 / 4.9 | 5/5 | 0: rep k>=2 | 1: rep k>=2 | 2: rep k>=2 | 3: rep k>=2 | 4: rep k>=2 |
| R2 fixed j = 1 (refuse if k >= 1) | 84.2 [79.5, 88.8] [78.5, 88.2] | 19.0 [15.7, 22.5] [11.2, 30.1] | 84.2 | 82.1 / 18.4 | 5/5 | 0: rep k>=1 | 1: rep k>=1 | 2: rep k>=1 | 3: rep k>=1 | 4: rep k>=1 |
| R2 fixed j = 2 (refuse if k = 2) | 52.5 [45.5, 59.7] [42.9, 63.0] | 4.6 [2.9, 6.5] [2.4, 7.8] | 52.5 | 55.1 / 4.9 | 5/5 | 0: rep k>=2 | 1: rep k>=2 | 2: rep k>=2 | 3: rep k>=2 | 4: rep k>=2 |
| R3 replicate gate, then gate + STAC OR timer | 69.4 [64.7, 74.1] [60.6, 79.6] | 10.4 [7.9, 12.9] [5.6, 17.2] | 91.2 | 70.4 / 10.0 | 5/5 | 0: rep k>=2 + gate c=0.6989 + det a=0.05 | 1: rep k>=2 + gate c=0.6989 + det a=0.05 | 2: rep k>=2 + gate c=0.6989 + det a=0.05 | 3: rep k>=2 + gate c=0.6989 + det a=0.05 | 4: rep k>=2 + gate c=0.6989 + det a=0.05 |
| R4 per-k STAC threshold OR timer | 71.8 [67.4, 76.3] [63.7, 79.9] | 10.2 [7.8, 12.6] [5.6, 16.5] | 92.8 | 72.0 / 9.7 | 5/5 | 0: 0.02/0.3/refuse + timer off | 1: 0.02/0.3/refuse + timer off | 2: 0.02/0.3/refuse + timer off | 3: 0.02/0.3/refuse + timer off | 4: 0.02/0.3/refuse + timer off |
| R5 (reference) per-k5 threshold OR timer | 75.7 [70.9, 80.0] [69.3, 81.7] | 9.2 [7.1, 11.3] [5.2, 14.9] | 91.6 | 73.7 / 9.6 | 5/5 | 0: 0.005/0.1/0.2/refuse/refuse + timer off | 1: 0.005/0.1/0.2/refuse/refuse + timer off | 2: 0.005/0.1/0.2/refuse/refuse + timer off | 3: 0.005/0.1/0.2/refuse/refuse + timer off | 4: 0.005/0.1/0.2/refuse/refuse + timer off |
| R1_P ActProbe, global tau | 57.9 [55.4, 60.5] [48.5, 66.5] | 10.0 [7.8, 12.2] [5.4, 16.5] | 98.0 | 57.9 / 9.7 | 5/5 | 0: det a=0.1 | 1: det a=0.1 | 2: det a=0.1 | 3: det a=0.1 | 4: det a=0.1 |
| R1b_P gate + ActProbe OR timer | 57.9 [55.4, 60.5] [48.5, 66.5] | 10.0 [7.8, 12.2] [5.4, 16.5] | 98.0 | 57.9 / 9.7 | 5/5 | 0: det a=0.1 | 1: det a=0.1 | 2: det a=0.1 | 3: det a=0.1 | 4: det a=0.1 |
| R3_P replicate gate, then gate + ActProbe OR timer | 73.1 [69.0, 77.3] [65.8, 80.8] | 9.5 [7.3, 11.8] [4.9, 16.5] | 97.5 | 74.8 / 10.0 | 5/5 | 0: rep k>=2 + gate c=0.6989 + det a=0.05 | 1: rep k>=2 + gate c=0.6989 + det a=0.05 | 2: rep k>=2 + gate c=0.6989 + det a=0.05 | 3: rep k>=2 + gate c=0.6989 + det a=0.05 | 4: rep k>=2 + gate c=0.6989 + det a=0.05 |
| R4_P per-k ActProbe threshold OR timer | 73.7 [69.5, 78.1] [66.9, 80.3] | 9.1 [6.9, 11.3] [4.7, 15.0] | 96.7 | 75.8 / 9.9 | 5/5 | 0: 0.02/0.3/refuse + timer off | 1: 0.02/0.3/refuse + timer off | 2: 0.02/0.3/refuse + timer off | 3: 0.02/0.3/refuse + timer off | 4: 0.02/0.3/refuse + timer off |

### Pooled selection, budget 5%

| rule | failing time saved % [init] [task] | successes lost % [init] [task] | failures caught % | val saved / lost % | folds feasible | params per fold |
|---|---|---|---|---|---|---|
| R0 task gate + timer | 15.2 [11.6, 18.9] [0.0, 41.5] | 4.5 [3.0, 6.2] [0.0, 16.3] | 15.2 | 17.7 / 4.6 | 5/5 | 0: gate c=0.6452 | 1: gate c=0.6452 | 2: gate c=0.6452 | 3: gate c=0.6452 | 4: gate c=0.6452 |
| R1 STAC-Single, global tau | 37.8 [35.2, 40.3] [26.4, 49.9] | 4.4 [3.0, 6.0] [2.0, 7.7] | 83.2 | 37.8 / 4.8 | 5/5 | 0: det a=0.05 | 1: det a=0.05 | 2: det a=0.05 | 3: det a=0.05 | 4: det a=0.05 |
| R1b gate + STAC-Single OR timer | 37.8 [35.2, 40.3] [26.4, 49.9] | 4.4 [3.0, 6.0] [2.0, 7.7] | 83.2 | 37.8 / 4.8 | 5/5 | 0: det a=0.05 | 1: det a=0.05 | 2: det a=0.05 | 3: det a=0.05 | 4: det a=0.05 |
| R2 replicate gate (j on val) | 52.5 [45.5, 59.7] [42.9, 63.0] | 4.6 [2.9, 6.5] [2.4, 7.8] | 52.5 | 55.1 / 4.9 | 5/5 | 0: rep k>=2 | 1: rep k>=2 | 2: rep k>=2 | 3: rep k>=2 | 4: rep k>=2 |
| R2 fixed j = 1 (refuse if k >= 1) | 84.2 [79.5, 88.8] [78.5, 88.2] | 19.0 [15.7, 22.5] [11.2, 30.1] | 84.2 | 82.1 / 18.4 | 5/5 | 0: rep k>=1 | 1: rep k>=1 | 2: rep k>=1 | 3: rep k>=1 | 4: rep k>=1 |
| R2 fixed j = 2 (refuse if k = 2) | 52.5 [45.5, 59.7] [42.9, 63.0] | 4.6 [2.9, 6.5] [2.4, 7.8] | 52.5 | 55.1 / 4.9 | 5/5 | 0: rep k>=2 | 1: rep k>=2 | 2: rep k>=2 | 3: rep k>=2 | 4: rep k>=2 |
| R3 replicate gate, then gate + STAC OR timer | 52.5 [45.5, 59.7] [42.9, 63.0] | 4.6 [2.9, 6.5] [2.4, 7.8] | 52.5 | 55.1 / 4.9 | 5/5 | 0: rep k>=2 | 1: rep k>=2 | 2: rep k>=2 | 3: rep k>=2 | 4: rep k>=2 |
| R4 per-k STAC threshold OR timer | 52.5 [45.5, 59.7] [42.9, 63.0] | 4.6 [2.9, 6.5] [2.4, 7.8] | 52.5 | 55.1 / 4.9 | 5/5 | 0: never/never/refuse + timer off | 1: never/never/refuse + timer off | 2: never/never/refuse + timer off | 3: never/never/refuse + timer off | 4: never/never/refuse + timer off |
| R5 (reference) per-k5 threshold OR timer | 61.4 [56.2, 66.6] [52.0, 71.7] | 4.8 [3.4, 6.3] [2.3, 8.3] | 87.9 | 62.3 / 5.0 | 5/5 | 0: 0.005/0.075/0.2/0.3/refuse + timer off | 1: 0.005/0.075/0.2/0.3/refuse + timer off | 2: 0.005/0.075/0.2/0.3/refuse + timer off | 3: 0.005/0.075/0.2/0.3/refuse + timer off | 4: 0.005/0.075/0.2/0.3/refuse + timer off |
| R1_P ActProbe, global tau | 47.6 [44.8, 50.4] [37.9, 57.7] | 3.8 [2.5, 5.2] [1.9, 6.3] | 95.5 | 48.2 / 4.8 | 5/5 | 0: det a=0.05 | 1: det a=0.05 | 2: det a=0.05 | 3: det a=0.05 | 4: det a=0.05 |
| R1b_P gate + ActProbe OR timer | 47.6 [44.8, 50.4] [37.9, 57.7] | 3.8 [2.5, 5.2] [1.9, 6.3] | 95.5 | 48.2 / 4.8 | 5/5 | 0: det a=0.05 | 1: det a=0.05 | 2: det a=0.05 | 3: det a=0.05 | 4: det a=0.05 |
| R3_P replicate gate, then gate + ActProbe OR timer | 52.5 [45.5, 59.7] [42.9, 63.0] | 4.6 [2.9, 6.5] [2.4, 7.8] | 52.5 | 55.1 / 4.9 | 5/5 | 0: rep k>=2 | 1: rep k>=2 | 2: rep k>=2 | 3: rep k>=2 | 4: rep k>=2 |
| R4_P per-k ActProbe threshold OR timer | 52.5 [45.5, 59.7] [42.9, 63.0] | 4.6 [2.9, 6.5] [2.4, 7.8] | 52.5 | 55.1 / 4.9 | 5/5 | 0: never/never/refuse + timer off | 1: never/never/refuse + timer off | 2: never/never/refuse + timer off | 3: never/never/refuse + timer off | 4: never/never/refuse + timer off |

Pooled-selection paired differences:

| budget | pair | Δ saved [init] [task] | Δ lost [init] [task] |
|---|---|---|---|
| 10% | R3 - R1b | +21.8 [+17.2, +26.4] [+7.2, +33.1] | +1.5 [-0.6, +3.7] [-6.0, +6.4] |
| 10% | R4 - R1b | +24.2 [+19.8, +28.6] [+7.9, +36.7] | +1.3 [-1.3, +3.9] [-8.7, +8.0] |
| 10% | R4 - R3 | +2.4 [+1.0, +3.9] [-0.0, +4.5] | -0.2 [-1.9, +1.5] [-2.9, +2.0] |
| 10% | R2 - R0 | +20.4 [+13.0, +28.0] [+0.1, +41.6] | -5.4 [-8.2, -2.6] [-17.6, +2.2] |
| 10% | R5 - R4 | +3.9 [+0.4, +7.5] [+1.0, +7.1] | -1.0 [-2.7, +0.7] [-2.9, +0.6] |
| 10% | R1b - R1 | -0.3 [-2.0, +1.3] [-10.0, +14.6] | +1.0 [-1.1, +3.0] [-4.5, +12.1] |
| 10% | R3 - R2 | +16.9 [+13.8, +20.2] [+12.4, +22.0] | +5.7 [+3.9, +7.6] [+2.4, +10.3] |
| 10% | R4 - R1 | +23.9 [+19.9, +28.0] [+19.5, +27.8] | +2.3 [+0.2, +4.4] [-0.2, +5.5] |
| 10% | R1_P - R1 | +10.0 [+8.2, +12.0] [+5.3, +13.4] | +2.1 [+0.2, +4.0] [-1.3, +6.1] |
| 10% | R3_P - R3 | +3.8 [+2.4, +5.3] [+0.6, +6.6] | -0.9 [-2.3, +0.4] [-3.1, +1.6] |
| 10% | R4_P - R4 | +1.9 [+0.5, +3.4] [-0.4, +4.5] | -1.1 [-2.4, +0.3] [-3.3, +0.8] |
| 5% | R3 - R1b | +14.7 [+7.8, +21.5] [+6.1, +22.4] | +0.2 [-1.8, +2.3] [-2.7, +3.3] |
| 5% | R4 - R1b | +14.7 [+7.8, +21.5] [+6.1, +22.4] | +0.2 [-1.8, +2.3] [-2.7, +3.3] |
| 5% | R4 - R3 | +0.0 [+0.0, +0.0] [+0.0, +0.0] | +0.0 [+0.0, +0.0] [+0.0, +0.0] |
| 5% | R2 - R0 | +37.3 [+29.5, +44.9] [+21.2, +51.1] | +0.1 [-2.2, +2.5] [-9.9, +6.3] |
| 5% | R5 - R4 | +8.9 [+5.0, +12.8] [+4.6, +13.4] | +0.2 [-1.6, +1.9] [-2.1, +2.4] |
| 5% | R1b - R1 | +0.0 [+0.0, +0.0] [+0.0, +0.0] | +0.0 [+0.0, +0.0] [+0.0, +0.0] |
| 5% | R3 - R2 | +0.0 [+0.0, +0.0] [+0.0, +0.0] | +0.0 [+0.0, +0.0] [+0.0, +0.0] |
| 5% | R4 - R1 | +14.7 [+7.8, +21.5] [+6.1, +22.4] | +0.2 [-1.8, +2.3] [-2.7, +3.3] |
| 5% | R1_P - R1 | +9.8 [+7.8, +11.9] [+5.6, +13.5] | -0.7 [-2.0, +0.6] [-3.0, +1.5] |
| 5% | R3_P - R3 | +0.0 [+0.0, +0.0] [+0.0, +0.0] | +0.0 [+0.0, +0.0] [+0.0, +0.0] |
| 5% | R4_P - R4 | +0.0 [+0.0, +0.0] [+0.0, +0.0] | +0.0 [+0.0, +0.0] [+0.0, +0.0] |

## Sanity checks

- C1 reproduction, `gate+timer` on campaign-1 LIBERO-10 (seeds 0/1, 1,000 episodes, audit parts): 224 grid points, 224 matched to `results/opvalue_own/frontier.csv` (224 rows there), 0 with any count differing (test and val LOO), 0 not found. Pooled selection by our run: 10 % 30.5 (8.7), 5 % 15.2 (4.2); opv_own selected.csv: 10 % 30.5 (8.7), 5 % 15.2 (4.2).
- C1 reproduction, `stac_cumsum_global` on campaign-1 LIBERO-10 (seeds 0/1, 1,000 episodes, audit parts): 7 grid points, 7 matched to `results/opvalue_own/frontier.csv` (7 rows there), 0 with any count differing (test and val LOO), 0 not found. Pooled selection by our run: 10 % 50.1 (8.1), 5 % 36.0 (3.6); opv_own selected.csv: 10 % 50.1 (8.1), 5 % 36.0 (3.6).
- C1 reproduction, `gate+stac_cumsum_global OR timer` on campaign-1 LIBERO-10 (seeds 0/1, 1,000 episodes, audit parts): 616 grid points, 616 matched to `results/opvalue_own/frontier.csv` (616 rows there), 0 with any count differing (test and val LOO), 0 not found. Pooled selection by our run: 10 % 50.1 (8.1), 5 % 36.0 (3.6); opv_own selected.csv: 10 % 50.1 (8.1), 5 % 36.0 (3.6).
- R1 (no gates, no history) on the 1,500 decision episodes at 10%: pooled selection 47.9 (7.9), per-fold 47.9 (7.9); results/opvalue_own selected.csv LIBERO-10 `stac_cumsum_global` (campaign 1, 1,000 other episodes, pooled selection): 50.1 (8.1).
- R1 (no gates, no history) on the 1,500 decision episodes at 5%: pooled selection 37.8 (4.4), per-fold 37.8 (4.4); results/opvalue_own selected.csv LIBERO-10 `stac_cumsum_global` (campaign 1, 1,000 other episodes, pooled selection): 36.0 (3.6).
- R4/R5: direct evaluation of every selected tuple equals the sum of the per-k tables in 300 of 300 (fold, split) checks.
- Nesting on val (a family's selected val saving >= that of a family its grid contains: R3 >= R1b, R2; R1b >= R0, R1; R4 >= R2; probe analogues), all budgets, both modes, per fold for per-fold mode: 0 violations in 240 checks.
- ActProbe: every E episode's score comes from the seen-fold model whose test part holds its scene (asserted); score length = number of calls (asserted).
- Every failure has L = 50 calls (asserted); every scene has seeds 0, 2, 3, 4, 5 (asserted); each scene is in exactly one part per fold and a test scene exactly once (asserted). LOO conformal fast path checked against brute force at start (v2 selftest).
- Runtime 13 s, CPU, 1 thread.

## Files

`results/rep_decision/`: `main.csv` (rule x budget x selection mode: test saved / lost / caught, evaluated and charged, bootstrap intervals, val values, params per fold), `diffs.csv` (paired differences, all budgets, both modes, evaluated and charged), `by_k.csv` ((b), R1 and R1_P), `counts.csv`, `selected_params.csv`, `frontier_v2families.csv` (every grid point of R0/R1/R1b/R2/R3(_P), per fold and pooled, val LOO and test counts), `hist_tables.csv` (R4/R5 per-group tables: every level x timer, per fold and split; the full grid is the sum over groups), `c1_repro_frontier.csv`, `sanity.json`.

