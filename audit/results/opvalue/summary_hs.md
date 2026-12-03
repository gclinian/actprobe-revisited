# Experiment H, hidden-state probes (S), seen protocol

Script `scripts/opv_extra.py --part hs`. Source: results/audit_HS/runs/<setting>/seen_<k>/<det>/seed<S>/{test,val}.{npz,json} (written by scripts/hs_train.py / hs_baselines.py; folds = experiment C's seen folds, ids asserted identical). Detectors found there: safe_mlp, safe_lstm, safe_mlp_tdqc, safe_lstm_tdqc (3 seeds, trained, VAL scores stored), hs0_logreg / hs0_3_logreg (logistic regression on the first-call / first-3-call hidden state, train split only, constant over the episode), cosine_knn, task_prior, stac_cumsum, step_index (deterministic, seed0). Validation scores exist for all of them, so every threshold is calibrated on val successes as in v2 (no recomputation needed). Note: SAFE (repo train_safe_*.py) and ActProbe (train_actprobe.py) both select their checkpoint by val AUC, so val is used for model selection and for calibration alike for all learned probes. `start_gate`: abort at call 0 (do not start) when the hs0_logreg score >= tau, tau = fcp_tau of the val successes' first-call scores (non-gated tasks only when combined with a gate). Timer: v2 (per task; off for tasks with < 5 train+val successes). Grids/selection/bootstrap as v2.

## Decomposition rows, budget 10%: test failure time saved % (realised test successes lost %)

| row | rule | pi05_robocasa | pi05_robocasa_multistage | AUC20 (optimistic) pi05_robocasa / pi05_robocasa_multistage |
|---|---|---|---|---|
| (3) gate + timer | `gate+timer` | 44.9 (10.4) | 38.9 (10.7) | 38.9 / 30.9 |
| (5) gate + ActProbe action-only OR timer | `gate+feat_only_global OR timer` | 47.8 ± 2.6 (9.9 ± 1.3) | 40.6 ± 1.5 (11.7 ± 0.9) | 44.4 / 34.2 |
| (6) ActProbe as published | `full_global` | 42.9 ± 1.5 (8.3 ± 0.1) | 45.8 ± 8.6 (13.7 ± 5.9) | 38.5 / 22.6 |
| (7) gate + ActProbe OR timer | `gate+full_global OR timer` | 45.9 ± 1.7 (9.7 ± 1.2) | 47.0 ± 8.4 (15.0 ± 5.0) | 44.5 / 32.0 |
| SAFE-MLP, global tau | `safe_mlp_global` | 48.6 ± 0.3 (8.2 ± 0.3) | 26.1 ± 0.8 (6.6 ± 0.0) | 43.7 / 23.3 |
| SAFE-LSTM, global tau | `safe_lstm_global` | 55.7 ± 0.0 (8.9 ± 0.3) | 43.7 ± 1.0 (9.8 ± 1.6) | 50.1 / 22.2 |
| gate + SAFE-MLP OR timer | `gate+safe_mlp_global OR timer` | 48.8 ± 0.8 (9.6 ± 0.3) | 38.9 ± 0.0 (10.7 ± 0.0) | 48.8 / 31.3 |
| gate + SAFE-LSTM OR timer | `gate+safe_lstm_global OR timer` | 54.4 ± 0.2 (8.5 ± 1.1) | 47.9 ± 1.0 (10.9 ± 1.3) | 53.9 / 33.5 |
| start gate (first-call hidden state) alone | `start_gate` | 32.9 (11.0) | 17.5 (4.9) | 26.3 / 13.8 |
| gate + start gate OR timer (level 1) | `gate+start_gate OR timer` | 44.9 (10.4) | 38.9 (10.7) | 41.1 / 31.2 |

## Decomposition rows, budget 5%: test failure time saved % (realised test successes lost %)

| row | rule | pi05_robocasa | pi05_robocasa_multistage | AUC20 (optimistic) pi05_robocasa / pi05_robocasa_multistage |
|---|---|---|---|---|
| (3) gate + timer | `gate+timer` | 28.6 (4.5) | off° (0 / 0) | 38.9 / 30.9 |
| (5) gate + ActProbe action-only OR timer | `gate+feat_only_global OR timer` | 34.9 ± 0.6 (5.1 ± 0.2) | off° (0 / 0) | 44.4 / 34.2 |
| (6) ActProbe as published | `full_global` | 34.2 ± 1.2 (3.9 ± 0.6) | never* | 38.5 / 22.6 |
| (7) gate + ActProbe OR timer | `gate+full_global OR timer` | 34.2 ± 1.2 (3.9 ± 0.6) | off° (0 / 0) | 44.5 / 32.0 |
| SAFE-MLP, global tau | `safe_mlp_global` | 37.3 ± 0.8 (3.9 ± 0.2) | never* | 43.7 / 23.3 |
| SAFE-LSTM, global tau | `safe_lstm_global` | 44.6 ± 0.4 (3.6 ± 0.2) | never* | 50.1 / 22.2 |
| gate + SAFE-MLP OR timer | `gate+safe_mlp_global OR timer` | 37.3 ± 0.8 (3.9 ± 0.2) | off° (0 / 0) | 48.8 / 31.3 |
| gate + SAFE-LSTM OR timer | `gate+safe_lstm_global OR timer` | 44.6 ± 0.4 (3.6 ± 0.2) | off° (0 / 0) | 53.9 / 33.5 |
| start gate (first-call hidden state) alone | `start_gate` | 22.9 (6.2) | never* | 26.3 / 13.8 |
| gate + start gate OR timer (level 1) | `gate+start_gate OR timer` | 28.6 (4.5) | off° (0 / 0) | 41.1 / 31.2 |

## Consistency with v2 (rows recomputed here vs results/opvalue/selected.csv)

- pi05_robocasa / gate+timer / B=5%: identical
- pi05_robocasa / gate+timer / B=10%: identical
- pi05_robocasa / gate+feat_only_global OR timer / B=5%: identical
- pi05_robocasa / gate+feat_only_global OR timer / B=10%: identical
- pi05_robocasa / full_global / B=5%: identical
- pi05_robocasa / full_global / B=10%: identical
- pi05_robocasa / gate+full_global OR timer / B=5%: identical
- pi05_robocasa / gate+full_global OR timer / B=10%: identical
- pi05_robocasa_multistage / gate+timer / B=5%: identical
- pi05_robocasa_multistage / gate+timer / B=10%: identical
- pi05_robocasa_multistage / gate+feat_only_global OR timer / B=5%: identical
- pi05_robocasa_multistage / gate+feat_only_global OR timer / B=10%: identical
- pi05_robocasa_multistage / full_global / B=5%: identical
- pi05_robocasa_multistage / full_global / B=10%: identical
- pi05_robocasa_multistage / gate+full_global OR timer / B=5%: identical
- pi05_robocasa_multistage / gate+full_global OR timer / B=10%: identical

## Paired bootstrap

Δ = rule 1 minus rule 2 in percentage points; selected parameters held fixed; 2,000 paired resamples of the pooled test episodes; `strat` = resampled within outcome, `task` = task-cluster; `mean` = mean over seeds of per-seed statistics on common resamples, `s0` = seed 0. The two rules are NOT at the same realised loss: read Δ saved together with Δ lost.

### Budget 5%

| setting | pair | Δ saved | strat (mean) | task (mean) | strat (s0) | task (s0) | Δ lost | strat (mean) | task (mean) |
|---|---|---|---|---|---|---|---|---|---|
| pi05_robocasa | gate+safe_mlp_global OR timer - gate+timer | +8.7 | [+4.5, +12.6] | [-4.7, +20.3] | [+5.3, +13.5] | [-3.7, +21.1] | -0.6 | [-1.9, +0.7] | [-3.2, +1.5] |
| pi05_robocasa | gate+safe_lstm_global OR timer - gate+timer | +16.0 | [+11.4, +20.3] | [+1.0, +28.2] | [+11.7, +20.7] | [+1.3, +28.6] | -0.9 | [-2.3, +0.5] | [-4.5, +1.6] |
| pi05_robocasa | safe_mlp_global - gate+timer | +8.7 | [+4.5, +12.6] | [-4.7, +20.3] | [+5.3, +13.5] | [-3.7, +21.1] | -0.6 | [-1.9, +0.7] | [-3.2, +1.5] |
| pi05_robocasa | safe_lstm_global - gate+timer | +16.0 | [+11.4, +20.3] | [+1.0, +28.2] | [+11.7, +20.7] | [+1.3, +28.6] | -0.9 | [-2.3, +0.5] | [-4.5, +1.6] |
| pi05_robocasa | gate+start_gate OR timer - gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa | gate+safe_mlp_global OR timer - gate+feat_only_global OR timer | +2.4 | [-2.0, +6.3] | [-9.6, +13.2] | [-0.9, +7.8] | [-8.4, +14.6] | -1.2 | [-2.5, +0.1] | [-3.7, +1.0] |
| pi05_robocasa | gate+safe_lstm_global OR timer - gate+feat_only_global OR timer | +9.7 | [+5.1, +14.0] | [-3.4, +20.8] | [+5.8, +14.7] | [-2.7, +21.6] | -1.5 | [-2.9, -0.1] | [-5.1, +1.1] |
| pi05_robocasa | safe_mlp_global - gate+feat_only_global OR timer | +2.4 | [-2.0, +6.3] | [-9.6, +13.2] | [-0.9, +7.8] | [-8.4, +14.6] | -1.2 | [-2.5, +0.1] | [-3.7, +1.0] |
| pi05_robocasa | safe_lstm_global - gate+feat_only_global OR timer | +9.7 | [+5.1, +14.0] | [-3.4, +20.8] | [+5.8, +14.7] | [-2.7, +21.6] | -1.5 | [-2.9, -0.1] | [-5.1, +1.1] |
| pi05_robocasa | gate+start_gate OR timer - gate+feat_only_global OR timer | -6.3 | [-8.2, -4.6] | [-9.1, -3.6] | [-8.2, -4.1] | [-8.8, -3.2] | -0.6 | [-1.1, -0.2] | [-1.1, -0.2] |
| pi05_robocasa_multistage | gate+safe_mlp_global OR timer - gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | gate+safe_lstm_global OR timer - gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | safe_mlp_global - gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | safe_lstm_global - gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | gate+start_gate OR timer - gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | gate+safe_mlp_global OR timer - gate+feat_only_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | gate+safe_lstm_global OR timer - gate+feat_only_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | safe_mlp_global - gate+feat_only_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | safe_lstm_global - gate+feat_only_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | gate+start_gate OR timer - gate+feat_only_global OR timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |

### Budget 10%

| setting | pair | Δ saved | strat (mean) | task (mean) | strat (s0) | task (s0) | Δ lost | strat (mean) | task (mean) |
|---|---|---|---|---|---|---|---|---|---|
| pi05_robocasa | gate+safe_mlp_global OR timer - gate+timer | +3.9 | [+1.0, +6.6] | [-2.7, +10.9] | [+1.6, +7.3] | [-2.0, +11.6] | -0.7 | [-1.8, +0.3] | [-1.5, +0.1] |
| pi05_robocasa | gate+safe_lstm_global OR timer - gate+timer | +9.5 | [+6.2, +12.5] | [-0.7, +19.5] | [+5.9, +13.2] | [-4.2, +22.9] | -1.9 | [-3.0, -0.7] | [-6.5, +1.1] |
| pi05_robocasa | safe_mlp_global - gate+timer | +3.7 | [-1.5, +8.8] | [-15.5, +22.7] | [-1.3, +9.1] | [-15.0, +22.7] | -2.2 | [-4.2, -0.2] | [-10.3, +3.7] |
| pi05_robocasa | safe_lstm_global - gate+timer | +10.8 | [+5.8, +15.4] | [-6.3, +28.1] | [+5.9, +15.3] | [-6.0, +27.6] | -1.5 | [-3.5, +0.3] | [-9.0, +3.7] |
| pi05_robocasa | gate+start_gate OR timer - gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa | gate+safe_mlp_global OR timer - gate+feat_only_global OR timer | +1.0 | [-1.7, +3.8] | [-6.4, +7.4] | [+1.6, +7.3] | [-2.0, +11.6] | -0.3 | [-1.5, +0.8] | [-2.6, +3.0] |
| pi05_robocasa | gate+safe_lstm_global OR timer - gate+feat_only_global OR timer | +6.6 | [+4.2, +8.9] | [+1.6, +11.7] | [+5.9, +13.2] | [-4.2, +22.9] | -1.5 | [-2.3, -0.5] | [-3.1, -0.2] |
| pi05_robocasa | safe_mlp_global - gate+feat_only_global OR timer | +0.8 | [-3.7, +5.0] | [-13.4, +15.2] | [-1.3, +9.1] | [-15.0, +22.7] | -1.7 | [-3.5, -0.0] | [-7.1, +2.5] |
| pi05_robocasa | safe_lstm_global - gate+feat_only_global OR timer | +7.9 | [+3.9, +11.7] | [-5.1, +19.9] | [+5.9, +15.3] | [-6.0, +27.6] | -1.1 | [-2.7, +0.6] | [-5.9, +2.6] |
| pi05_robocasa | gate+start_gate OR timer - gate+feat_only_global OR timer | -2.9 | [-4.7, -1.1] | [-8.7, +3.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.4 | [-0.2, +1.1] | [-1.6, +3.5] |
| pi05_robocasa_multistage | gate+safe_mlp_global OR timer - gate+timer | -0.0 | [-0.0, +0.0] | [-0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [-0.0, +0.0] | [-0.0, +0.0] |
| pi05_robocasa_multistage | gate+safe_lstm_global OR timer - gate+timer | +9.1 | [+3.0, +15.3] | [-13.2, +29.5] | [+1.8, +14.7] | [-15.0, +29.4] | +0.3 | [-5.2, +5.7] | [-18.8, +9.2] |
| pi05_robocasa_multistage | safe_mlp_global - gate+timer | -12.7 | [-19.3, -6.4] | [-41.5, +11.5] | [-20.1, -7.2] | [-41.7, +9.9] | -4.1 | [-10.7, +2.5] | [-27.5, +7.6] |
| pi05_robocasa_multistage | safe_lstm_global - gate+timer | +4.8 | [-1.9, +11.7] | [-16.6, +25.1] | [-2.8, +11.5] | [-17.8, +25.2] | -0.8 | [-6.8, +4.9] | [-18.9, +9.0] |
| pi05_robocasa_multistage | gate+start_gate OR timer - gate+timer | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | [+0.0, +0.0] | +0.0 | [+0.0, +0.0] | [+0.0, +0.0] |
| pi05_robocasa_multistage | gate+safe_mlp_global OR timer - gate+feat_only_global OR timer | -1.7 | [-6.1, +2.9] | [-16.7, +17.7] | [-9.0, +4.6] | [-25.4, +26.3] | -1.1 | [-5.2, +3.6] | [-6.5, +16.2] |
| pi05_robocasa_multistage | gate+safe_lstm_global OR timer - gate+feat_only_global OR timer | +7.4 | [+3.6, +11.2] | [+1.5, +15.9] | [+0.9, +10.0] | [-4.4, +14.4] | -0.8 | [-5.2, +3.8] | [-4.8, +4.5] |
| pi05_robocasa_multistage | safe_mlp_global - gate+feat_only_global OR timer | -14.5 | [-18.2, -10.8] | [-26.6, -4.4] | [-20.0, -12.0] | [-25.0, -11.7] | -5.2 | [-10.7, +0.0] | [-14.5, +2.6] |
| pi05_robocasa_multistage | safe_lstm_global - gate+feat_only_global OR timer | +3.1 | [-2.1, +8.0] | [-2.0, +11.2] | [-4.1, +7.1] | [-9.7, +11.3] | -1.9 | [-6.8, +3.0] | [-6.7, +4.0] |
| pi05_robocasa_multistage | gate+start_gate OR timer - gate+feat_only_global OR timer | -1.7 | [-6.1, +2.9] | [-16.7, +17.7] | [-9.0, +4.6] | [-25.4, +26.3] | -1.1 | [-5.2, +3.6] | [-6.5, +16.2] |

## Chosen parameters (per seed)

- pi05_robocasa / gate+timer: 5 %: gate c=0.529412 (k=0.8) + timer a=0.01 | 10 %: gate c=0.411765 (k=3.0) + timer a=0.01
- pi05_robocasa / gate+feat_only_global OR timer: 5 %: gate c=0.529412 (k=0.8) + det a=0.005 + timer a=0.005; gate c=0.529412 (k=0.8) + det a=0.005 + timer a=0.005; gate c=0.529412 (k=0.8) + det a=0.005 + timer a=0.005 | 10 %: gate c=0.411765 (k=3.0) + timer a=0.01; gate c=0.411765 (k=3.0) + det a=0.005 + timer a=0.005; gate c=0.5 (k=1.0) + det a=0.05 + timer a=0.05
- pi05_robocasa / full_global: 5 %: det a=0.05; det a=0.05; det a=0.05 | 10 %: det a=0.1; det a=0.1; det a=0.1
- pi05_robocasa / gate+full_global OR timer: 5 %: det a=0.05; det a=0.05; det a=0.05 | 10 %: gate c=0.411765 (k=3.0) + timer a=0.01; gate c=0.5 (k=1.0) + det a=0.05 + timer a=0.05; gate c=0.411765 (k=3.0) + timer a=0.01
- pi05_robocasa / safe_mlp_global: 5 %: det a=0.05; det a=0.05; det a=0.05 | 10 %: det a=0.1; det a=0.1; det a=0.1
- pi05_robocasa / safe_lstm_global: 5 %: det a=0.05; det a=0.05; det a=0.05 | 10 %: det a=0.1; det a=0.1; det a=0.1
- pi05_robocasa / gate+safe_mlp_global OR timer: 5 %: det a=0.05; det a=0.05; det a=0.05 | 10 %: gate c=0.411765 (k=3.0) + det a=0.02; gate c=0.411765 (k=3.0) + det a=0.02; gate c=0.411765 (k=3.0) + det a=0.02
- pi05_robocasa / gate+safe_lstm_global OR timer: 5 %: det a=0.05; det a=0.05; det a=0.05 | 10 %: gate c=0.5 (k=1.0) + det a=0.05 + timer a=0.05; gate c=0.411765 (k=3.0) + det a=0.02; gate c=0.441176 (k=1.6) + det a=0.05
- pi05_robocasa / start_gate: 5 %: det a=0.05 | 10 %: det a=0.1
- pi05_robocasa / gate+start_gate OR timer: 5 %: gate c=0.529412 (k=0.8) + timer a=0.01 | 10 %: gate c=0.411765 (k=3.0) + timer a=0.01
- pi05_robocasa_multistage / gate+timer: 5 %: nothing (never) | 10 %: gate c=0.823529 (k=0.8) + timer a=0.01
- pi05_robocasa_multistage / gate+feat_only_global OR timer: 5 %: nothing (never); nothing (never); nothing (never) | 10 %: det a=0.075 + timer a=0.075; det a=0.075 + timer a=0.075; gate c=0.823529 (k=0.8) + timer a=0.01
- pi05_robocasa_multistage / full_global: 5 %: none feasible; none feasible; none feasible | 10 %: det a=0.01; det a=0.01; det a=0.2
- pi05_robocasa_multistage / gate+full_global OR timer: 5 %: nothing (never); nothing (never); nothing (never) | 10 %: gate c=0.823529 (k=0.8) + timer a=0.01; det a=0.075 + timer a=0.075; det a=0.2
- pi05_robocasa_multistage / safe_mlp_global: 5 %: none feasible; none feasible; none feasible | 10 %: det a=0.01; det a=0.01; det a=0.01
- pi05_robocasa_multistage / safe_lstm_global: 5 %: none feasible; none feasible; none feasible | 10 %: det a=0.01; det a=0.01; det a=0.01
- pi05_robocasa_multistage / gate+safe_mlp_global OR timer: 5 %: nothing (never); nothing (never); nothing (never) | 10 %: gate c=0.823529 (k=0.8) + timer a=0.01; gate c=0.823529 (k=0.8) + timer a=0.01; gate c=0.823529 (k=0.8) + timer a=0.01
- pi05_robocasa_multistage / gate+safe_lstm_global OR timer: 5 %: nothing (never); nothing (never); nothing (never) | 10 %: det a=0.005 + timer a=0.005; det a=0.005 + timer a=0.005; det a=0.005 + timer a=0.005
- pi05_robocasa_multistage / start_gate: 5 %: none feasible | 10 %: det a=0.01
- pi05_robocasa_multistage / gate+start_gate OR timer: 5 %: nothing (never) | 10 %: gate c=0.823529 (k=0.8) + timer a=0.01

Files: `hs_frontier.csv`, `hs_selected.csv`, `hs_bootstrap.csv`.

