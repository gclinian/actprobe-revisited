# E2: the shrunk-stack method on SAFE's own benchmark (pi0-FAST, LIBERO-10) -- E2 test run (one run), config sha256 98b84b1aeac104ab, commit a74f757

Run: scripts/e2_eval.py, commit a74f757, config `results/method_safe/configs/e2_frozen.json` (sha256 98b84b1aeac104ab), total 162 s, bootstrap 2000 draws. SAFE's three seeds; test = SAFE's val_seen (7 seen tasks, 140 rollouts) and val_unseen (3 unseen tasks, 150 rollouts); every method row fitted on SAFE's train split only (210 rollouts). Values in %.

Hidden-state member chosen in development (train-only): `pre_mahala` (pre_safe_lstm 61.2, pre_safe_mlp 58.1, pre_mahala 62.7, hs_pca_gbt 56.5; mean cross-fitted same-task AUROC q .25).

## 1. Main table (seed means +- sd over the 3 seeds)

| detector | SAFE metric seen | SAFE metric unseen | same-task q .25 seen / unseen | q .50 seen / unseen | same-task @ SAFE cut seen / unseen | FCP false alarms seen / unseen | per-task FA sd seen / unseen | worst task seen / unseen |
|---|---|---|---|---|---|---|---|---|
| **stack_shrunk_hs + prior (FROZEN METHOD)** | 93.2 +- 2.7 | 89.0 +- 9.9 | 66.3 / 59.4 | 86.3 / 80.9 | 87.4 / 70.3 | 16.5 / 9.6 | 41.1 / 20.4 | 90.5 / 31.7 |
| stack_shrunk_hs, evidence alone | 94.6 +- 2.1 | 85.0 +- 15.3 | 66.3 / 59.4 | 86.3 / 80.9 | 87.4 / 70.3 | 16.5 / 15.4 | 32.1 / 17.2 | 77.1 / 36.0 |
| stack_shrunk (no hidden states) + prior | 92.5 +- 2.3 | 89.0 +- 10.0 | 64.1 / 57.2 | 83.1 / 88.5 | 83.7 / 70.6 | 16.9 / 13.7 | 38.2 / 24.9 | 85.7 / 43.3 |
| stack_shrunk (no hidden states), evidence alone | 91.4 +- 1.9 | 87.7 +- 9.5 | 64.1 / 57.2 | 83.1 / 88.5 | 83.7 / 70.6 | 16.0 / 31.7 | 22.6 / 33.1 | 58.9 / 66.7 |
| VARIANT: stack shrunk to SAFE-LSTM + prior | 92.8 +- 2.8 | 87.4 +- 8.7 | 69.1 / 53.1 | 88.7 / 88.5 | 83.9 / 64.0 | 16.1 / 9.4 | 41.1 / 20.9 | 90.5 / 36.9 |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | 94.0 +- 1.7 | 84.5 +- 8.9 | 69.1 / 53.1 | 88.7 / 88.5 | 83.9 / 64.0 | 16.8 / 37.6 | 37.8 / 39.9 | 85.7 / 75.8 |
| SAFE-LSTM (round 4, SAFE's code) | 92.7 +- 1.5 | 83.7 +- 8.1 | 68.5 / 53.1 | 86.9 / 86.1 | 82.6 / 60.4 | 15.1 / 30.8 | 34.4 / 32.9 | 79.4 / 63.1 |
| SAFE-MLP (round 4, SAFE's sweep + selection) | 90.1 +- 3.4 | 80.2 +- 7.1 | 64.6 / 51.8 | 87.1 / 77.8 | 72.2 / 55.5 | 17.0 / 27.7 | 40.2 / 46.2 | 95.2 / 71.9 |
| Mahalanobis (round 4, SAFE's sweep + selection) | 93.6 +- 2.8 | 83.9 +- 8.8 | 68.4 / 64.5 | 85.7 / 86.2 | 84.9 / 66.6 | 13.3 / 30.7 | 26.9 / 40.5 | 64.4 / 65.9 |
| consistency score (STAC-Single) | 83.7 +- 9.0 | 77.5 +- 13.6 | 60.1 / 65.1 | 79.1 / 77.6 | 81.6 / 74.5 | 12.1 / 18.9 | 9.5 / 16.0 | 36.8 / 31.2 |
| lookup table (train failure rate) | 84.6 +- 4.8 |  +-  | 50.0 /  | 50.0 /  | 50.0 /  | 27.0 /  | 53.9 /  | 100.0 /  |
| lookup table + STAC-Single (round 4 composed) | 91.3 +- 3.5 |  +-  | 60.1 /  | 79.1 /  | 81.6 /  | 22.0 /  | 43.2 /  | 93.3 /  |

Same-task metrics are identical for 'evidence' and 'composed' up to ties (the prior is constant within a task). FCP = SAFE's functional conformal alarm at alpha 0.2 calibrated on val_seen successes (SAFE's / round 4's procedure, the same for every row; in-sample on seen tasks); per-task FA sd over tasks with >= 5 successes; worst task = highest per-task false-alarm rate (mean over seeds of the per-seed maximum).

## 2. Differences to SAFE-LSTM and SAFE-MLP (bootstrap 95 % intervals; seed mean and per seed)

### minus SAFE-LSTM (round 4, SAFE's code)

| row | metric | split | seed mean [rollouts] [tasks] | seed 0 | seed 1 | seed 2 |
|---|---|---|---|---|---|---|
| **stack_shrunk_hs + prior (FROZEN METHOD)** | SAFE metric | val_seen | +0.5 [-1.3, +2.4] [-1.6, +3.9] | +1.4 [-1.1, +4.4] | +1.1 [-2.0, +4.7] | -1.0 [-5.0, +2.7] |
| **stack_shrunk_hs + prior (FROZEN METHOD)** | SAFE metric | val_unseen | +5.3 [+1.9, +8.5] [-2.7, +18.0] | +1.0 [-5.7, +7.5] | +12.9 [+6.9, +19.8] | +2.0 [-0.5, +4.4] |
| **stack_shrunk_hs + prior (FROZEN METHOD)** | same-task q .25 | val_seen | -2.3 [-12.0, +6.7] [-11.1, +5.4] | -7.8 [-27.6, +11.3] | +2.2 [-12.0, +16.0] | -1.3 [-16.9, +15.3] |
| **stack_shrunk_hs + prior (FROZEN METHOD)** | same-task q .25 | val_unseen | +6.3 [-3.9, +16.9] [-6.4, +13.5] | +0.1 [-16.6, +16.8] | +21.2 [+0.3, +42.2] | -2.4 [-18.1, +14.2] |
| **stack_shrunk_hs + prior (FROZEN METHOD)** | same-task q .50 | val_seen | -0.7 [-18.5, +8.1] [-16.8, +4.8] | +7.0 [-22.2, +28.1] | -2.5 [-13.9, +7.6] | -6.5 [-50.0, +0.0] |
| **stack_shrunk_hs + prior (FROZEN METHOD)** | same-task q .50 | val_unseen | -5.3 [-20.1, +4.3] [-17.6, +0.0] | -15.4 [-41.6, +8.6] | +0.0 [+0.0, +0.0] | -0.4 [-14.5, +11.0] |
| **stack_shrunk_hs + prior (FROZEN METHOD)** | same-task @ SAFE cut | val_seen | +4.7 [-2.8, +12.1] [-3.1, +11.9] | +7.4 [-8.3, +24.2] | +5.2 [-3.4, +15.0] | +1.6 [-11.3, +14.8] |
| **stack_shrunk_hs + prior (FROZEN METHOD)** | same-task @ SAFE cut | val_unseen | +9.9 [+0.3, +19.4] [-4.3, +17.0] | +5.0 [-10.4, +20.3] | +18.9 [-2.3, +40.7] | +6.0 [-6.2, +17.0] |
| stack_shrunk_hs, evidence alone | SAFE metric | val_seen | +1.9 [+0.1, +3.8] [-0.5, +5.3] | +1.9 [-0.6, +5.0] | +3.0 [+0.1, +6.3] | +0.8 [-3.1, +4.7] |
| stack_shrunk_hs, evidence alone | SAFE metric | val_unseen | +1.3 [-2.4, +5.1] [-7.4, +16.5] | -9.2 [-18.4, -0.3] | +10.8 [+4.7, +17.8] | +2.4 [-0.4, +5.3] |
| stack_shrunk_hs, evidence alone | same-task q .25 | val_seen | -2.3 [-12.0, +6.7] [-11.1, +5.4] | -7.8 [-27.6, +11.3] | +2.2 [-12.0, +16.0] | -1.3 [-16.9, +15.3] |
| stack_shrunk_hs, evidence alone | same-task q .25 | val_unseen | +6.3 [-3.9, +16.9] [-6.4, +13.5] | +0.1 [-16.6, +16.8] | +21.2 [+0.3, +42.2] | -2.4 [-18.1, +14.2] |
| stack_shrunk_hs, evidence alone | same-task q .50 | val_seen | -0.7 [-18.5, +8.1] [-16.8, +4.8] | +7.0 [-22.2, +28.1] | -2.5 [-13.9, +7.6] | -6.5 [-50.0, +0.0] |
| stack_shrunk_hs, evidence alone | same-task q .50 | val_unseen | -5.3 [-20.1, +4.3] [-17.6, +0.0] | -15.4 [-41.6, +8.6] | +0.0 [+0.0, +0.0] | -0.4 [-14.5, +11.0] |
| stack_shrunk_hs, evidence alone | same-task @ SAFE cut | val_seen | +4.7 [-2.8, +12.1] [-3.1, +11.9] | +7.4 [-8.3, +24.2] | +5.2 [-3.4, +15.0] | +1.6 [-11.3, +14.8] |
| stack_shrunk_hs, evidence alone | same-task @ SAFE cut | val_unseen | +9.9 [+0.3, +19.4] [-4.3, +17.0] | +5.0 [-10.4, +20.3] | +18.9 [-2.3, +40.7] | +6.0 [-6.2, +17.0] |
| stack_shrunk (no hidden states) + prior | SAFE metric | val_seen | -0.2 [-2.2, +1.9] [-2.7, +2.5] | +0.3 [-3.1, +3.6] | +0.4 [-3.4, +4.1] | -1.4 [-5.3, +2.2] |
| stack_shrunk (no hidden states) + prior | SAFE metric | val_unseen | +5.3 [+2.1, +8.5] [-0.3, +15.7] | +0.9 [-5.0, +6.6] | +13.2 [+6.9, +20.5] | +1.9 [-0.9, +4.8] |
| stack_shrunk (no hidden states) + prior | same-task q .25 | val_seen | -4.5 [-14.2, +5.3] [-11.4, +1.6] | -11.9 [-32.2, +7.8] | -0.2 [-14.5, +15.2] | -1.3 [-17.3, +14.6] |
| stack_shrunk (no hidden states) + prior | same-task q .25 | val_unseen | +4.1 [-6.4, +14.2] [-9.3, +9.6] | -8.7 [-24.8, +6.9] | +25.7 [+3.6, +46.2] | -4.7 [-20.2, +11.4] |
| stack_shrunk (no hidden states) + prior | same-task q .50 | val_seen | -3.9 [-22.5, +7.2] [-19.5, +2.2] | -1.8 [-34.5, +25.5] | -3.3 [-16.4, +8.6] | -6.5 [-50.0, +0.0] |
| stack_shrunk (no hidden states) + prior | same-task q .50 | val_unseen | +2.4 [-6.7, +12.4] [-6.2, +9.9] | +3.8 [-14.8, +23.6] | +0.0 [+0.0, +0.0] | +3.4 [-9.9, +15.9] |
| stack_shrunk (no hidden states) + prior | same-task @ SAFE cut | val_seen | +1.1 [-7.4, +9.1] [-7.9, +8.7] | +2.2 [-16.7, +22.3] | +1.7 [-7.6, +11.6] | -0.8 [-14.2, +12.5] |
| stack_shrunk (no hidden states) + prior | same-task @ SAFE cut | val_unseen | +10.2 [+0.7, +19.2] [-0.3, +13.4] | +4.1 [-8.4, +16.2] | +22.1 [-1.1, +44.6] | +4.5 [-7.2, +16.5] |
| stack_shrunk (no hidden states), evidence alone | SAFE metric | val_seen | -1.3 [-3.9, +1.3] [-4.4, +2.3] | -1.2 [-5.7, +3.2] | -0.7 [-5.8, +3.9] | -2.1 [-6.7, +2.3] |
| stack_shrunk (no hidden states), evidence alone | SAFE metric | val_unseen | +4.0 [+0.5, +7.6] [-0.3, +12.5] | +0.2 [-7.1, +7.4] | +9.9 [+3.1, +17.3] | +1.9 [-1.3, +5.4] |
| stack_shrunk (no hidden states), evidence alone | same-task q .25 | val_seen | -4.5 [-14.2, +5.3] [-11.4, +1.6] | -11.9 [-32.2, +7.8] | -0.2 [-14.5, +15.2] | -1.3 [-17.3, +14.6] |
| stack_shrunk (no hidden states), evidence alone | same-task q .25 | val_unseen | +4.1 [-6.4, +14.2] [-9.3, +9.6] | -8.7 [-24.8, +6.9] | +25.7 [+3.6, +46.2] | -4.7 [-20.2, +11.4] |
| stack_shrunk (no hidden states), evidence alone | same-task q .50 | val_seen | -3.9 [-22.5, +7.2] [-19.5, +2.2] | -1.8 [-34.5, +25.5] | -3.3 [-16.4, +8.6] | -6.5 [-50.0, +0.0] |
| stack_shrunk (no hidden states), evidence alone | same-task q .50 | val_unseen | +2.4 [-6.7, +12.4] [-6.2, +9.9] | +3.8 [-14.8, +23.6] | +0.0 [+0.0, +0.0] | +3.4 [-9.9, +15.9] |
| stack_shrunk (no hidden states), evidence alone | same-task @ SAFE cut | val_seen | +1.1 [-7.4, +9.1] [-7.9, +8.7] | +2.2 [-16.7, +22.3] | +1.7 [-7.6, +11.6] | -0.8 [-14.2, +12.5] |
| stack_shrunk (no hidden states), evidence alone | same-task @ SAFE cut | val_unseen | +10.2 [+0.7, +19.2] [-0.3, +13.4] | +4.1 [-8.4, +16.2] | +22.1 [-1.1, +44.6] | +4.5 [-7.2, +16.5] |
| VARIANT: stack shrunk to SAFE-LSTM + prior | SAFE metric | val_seen | +0.2 [-1.4, +1.8] [-1.6, +2.7] | +1.3 [-1.0, +3.9] | +0.6 [-1.7, +3.1] | -1.4 [-5.0, +2.0] |
| VARIANT: stack shrunk to SAFE-LSTM + prior | SAFE metric | val_unseen | +3.7 [+1.6, +5.8] [-0.8, +12.7] | +1.0 [-3.3, +5.3] | +8.6 [+5.0, +13.0] | +1.5 [-0.5, +3.6] |
| VARIANT: stack shrunk to SAFE-LSTM + prior | same-task q .25 | val_seen | +0.6 [-5.8, +6.8] [-5.1, +5.4] | +2.6 [-5.9, +12.3] | +0.5 [-8.4, +8.6] | -1.3 [-15.0, +13.3] |
| VARIANT: stack shrunk to SAFE-LSTM + prior | same-task q .25 | val_unseen | +0.0 [-4.2, +4.4] [-3.3, +4.1] | -2.8 [-12.3, +6.4] | -0.1 [-2.2, +1.8] | +3.0 [-5.0, +12.6] |
| VARIANT: stack shrunk to SAFE-LSTM + prior | same-task q .50 | val_seen | +1.8 [-8.4, +9.1] [-8.6, +5.2] | +8.8 [+0.0, +27.0] | +0.8 [-6.9, +9.0] | -4.3 [-33.3, +0.0] |
| VARIANT: stack shrunk to SAFE-LSTM + prior | same-task q .50 | val_unseen | +2.3 [-6.3, +11.7] [-3.2, +9.9] | +0.0 [-18.0, +19.0] | +0.0 [+0.0, +0.0] | +7.0 [-3.7, +18.1] |
| VARIANT: stack shrunk to SAFE-LSTM + prior | same-task @ SAFE cut | val_seen | +1.3 [-3.5, +5.9] [-3.5, +5.4] | +3.3 [-2.3, +9.9] | +1.0 [-3.5, +5.0] | -0.5 [-12.5, +11.3] |
| VARIANT: stack shrunk to SAFE-LSTM + prior | same-task @ SAFE cut | val_unseen | +3.7 [-0.8, +8.3] [-1.0, +7.6] | +5.8 [-2.3, +14.1] | -1.2 [-4.2, +1.1] | +6.4 [-3.9, +16.0] |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | SAFE metric | val_seen | +1.3 [+0.0, +2.6] [-0.5, +3.3] | +1.3 [+0.4, +2.4] | +1.8 [+0.3, +3.6] | +0.8 [-2.5, +4.2] |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | SAFE metric | val_unseen | +0.9 [-0.8, +2.7] [-1.2, +5.9] | -0.1 [-4.7, +4.7] | +1.0 [+0.2, +1.9] | +1.6 [-0.4, +3.7] |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | same-task q .25 | val_seen | +0.6 [-5.8, +6.8] [-5.1, +5.4] | +2.6 [-5.9, +12.3] | +0.5 [-8.4, +8.6] | -1.3 [-15.0, +13.3] |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | same-task q .25 | val_unseen | +0.0 [-4.2, +4.4] [-3.3, +4.1] | -2.8 [-12.3, +6.4] | -0.1 [-2.2, +1.8] | +3.0 [-5.0, +12.6] |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | same-task q .50 | val_seen | +1.8 [-8.4, +9.1] [-8.6, +5.2] | +8.8 [+0.0, +27.0] | +0.8 [-6.9, +9.0] | -4.3 [-33.3, +0.0] |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | same-task q .50 | val_unseen | +2.3 [-6.3, +11.7] [-3.2, +9.9] | +0.0 [-18.0, +19.0] | +0.0 [+0.0, +0.0] | +7.0 [-3.7, +18.1] |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | same-task @ SAFE cut | val_seen | +1.3 [-3.5, +5.9] [-3.5, +5.4] | +3.3 [-2.3, +9.9] | +1.0 [-3.5, +5.0] | -0.5 [-12.5, +11.3] |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | same-task @ SAFE cut | val_unseen | +3.7 [-0.8, +8.3] [-1.0, +7.6] | +5.8 [-2.3, +14.1] | -1.2 [-4.2, +1.1] | +6.4 [-3.9, +16.0] |

### minus SAFE-MLP (round 4, SAFE's sweep + selection)

| row | metric | split | seed mean [rollouts] [tasks] | seed 0 | seed 1 | seed 2 |
|---|---|---|---|---|---|---|
| **stack_shrunk_hs + prior (FROZEN METHOD)** | SAFE metric | val_seen | +3.0 [+1.2, +4.9] [+0.0, +8.1] | +1.7 [-0.6, +4.3] | +4.9 [+1.8, +8.5] | +2.5 [-1.4, +6.3] |
| **stack_shrunk_hs + prior (FROZEN METHOD)** | SAFE metric | val_unseen | +8.8 [+5.5, +12.2] [-1.3, +27.3] | +1.8 [-3.7, +6.9] | +18.4 [+11.5, +26.1] | +6.1 [+1.9, +10.5] |
| **stack_shrunk_hs + prior (FROZEN METHOD)** | same-task q .25 | val_seen | +1.7 [-9.4, +12.7] [-6.5, +10.1] | -7.0 [-30.4, +16.4] | +3.7 [-14.7, +20.0] | +8.3 [-8.9, +25.3] |
| **stack_shrunk_hs + prior (FROZEN METHOD)** | same-task q .25 | val_unseen | +7.6 [-4.1, +18.9] [-4.1, +15.9] | +4.9 [-12.3, +21.4] | +10.3 [-12.0, +33.9] | +7.5 [-12.4, +25.4] |
| **stack_shrunk_hs + prior (FROZEN METHOD)** | same-task q .50 | val_seen | -0.8 [-16.3, +12.1] [-15.4, +8.7] | +5.3 [-26.9, +35.2] | -3.3 [-22.6, +15.3] | -4.3 [-33.3, +0.0] |
| **stack_shrunk_hs + prior (FROZEN METHOD)** | same-task q .50 | val_unseen | +3.1 [-11.7, +19.3] [-12.5, +9.9] | -12.9 [-44.9, +18.9] | +0.0 [+0.0, +0.0] | +22.2 [+2.6, +39.7] |
| **stack_shrunk_hs + prior (FROZEN METHOD)** | same-task @ SAFE cut | val_seen | +15.1 [+5.9, +23.6] [+5.7, +22.0] | +20.0 [+1.2, +37.9] | +13.2 [+0.8, +26.7] | +12.2 [-2.4, +26.6] |
| **stack_shrunk_hs + prior (FROZEN METHOD)** | same-task @ SAFE cut | val_unseen | +14.8 [+3.5, +25.8] [+1.5, +23.6] | +2.5 [-12.8, +17.7] | +12.6 [-9.4, +34.8] | +29.2 [+8.9, +46.8] |
| stack_shrunk_hs, evidence alone | SAFE metric | val_seen | +4.4 [+2.3, +6.7] [+1.0, +9.6] | +2.2 [-0.4, +5.0] | +6.8 [+2.7, +11.3] | +4.3 [-0.2, +9.2] |
| stack_shrunk_hs, evidence alone | SAFE metric | val_unseen | +4.8 [+0.7, +8.8] [-4.6, +24.1] | -8.4 [-17.7, +0.3] | +16.3 [+9.5, +23.7] | +6.5 [+2.1, +11.3] |
| stack_shrunk_hs, evidence alone | same-task q .25 | val_seen | +1.7 [-9.4, +12.7] [-6.5, +10.1] | -7.0 [-30.4, +16.4] | +3.7 [-14.7, +20.0] | +8.3 [-8.9, +25.3] |
| stack_shrunk_hs, evidence alone | same-task q .25 | val_unseen | +7.6 [-4.1, +18.9] [-4.1, +15.9] | +4.9 [-12.3, +21.4] | +10.3 [-12.0, +33.9] | +7.5 [-12.4, +25.4] |
| stack_shrunk_hs, evidence alone | same-task q .50 | val_seen | -0.8 [-16.3, +12.1] [-15.4, +8.7] | +5.3 [-26.9, +35.2] | -3.3 [-22.6, +15.3] | -4.3 [-33.3, +0.0] |
| stack_shrunk_hs, evidence alone | same-task q .50 | val_unseen | +3.1 [-11.7, +19.3] [-12.5, +9.9] | -12.9 [-44.9, +18.9] | +0.0 [+0.0, +0.0] | +22.2 [+2.6, +39.7] |
| stack_shrunk_hs, evidence alone | same-task @ SAFE cut | val_seen | +15.1 [+5.9, +23.6] [+5.7, +22.0] | +20.0 [+1.2, +37.9] | +13.2 [+0.8, +26.7] | +12.2 [-2.4, +26.6] |
| stack_shrunk_hs, evidence alone | same-task @ SAFE cut | val_unseen | +14.8 [+3.5, +25.8] [+1.5, +23.6] | +2.5 [-12.8, +17.7] | +12.6 [-9.4, +34.8] | +29.2 [+8.9, +46.8] |
| stack_shrunk (no hidden states) + prior | SAFE metric | val_seen | +2.3 [+0.2, +4.4] [-1.0, +6.7] | +0.6 [-2.4, +3.3] | +4.2 [+0.7, +8.2] | +2.2 [-1.9, +6.1] |
| stack_shrunk (no hidden states) + prior | SAFE metric | val_unseen | +8.8 [+5.4, +12.2] [+0.7, +26.8] | +1.6 [-3.3, +6.5] | +18.8 [+11.4, +26.8] | +6.0 [+1.8, +10.6] |
| stack_shrunk (no hidden states) + prior | same-task q .25 | val_seen | -0.5 [-11.6, +10.4] [-7.2, +7.0] | -11.1 [-33.1, +11.9] | +1.2 [-16.4, +16.7] | +8.3 [-8.4, +25.0] |
| stack_shrunk (no hidden states) + prior | same-task q .25 | val_unseen | +5.4 [-5.4, +16.4] [-6.4, +10.7] | -3.9 [-20.0, +11.4] | +14.7 [-7.7, +37.5] | +5.2 [-14.1, +23.5] |
| stack_shrunk (no hidden states) + prior | same-task q .50 | val_seen | -4.0 [-19.1, +9.8] [-16.9, +5.8] | -3.5 [-35.0, +27.3] | -4.1 [-23.1, +15.0] | -4.3 [-33.3, +0.0] |
| stack_shrunk (no hidden states) + prior | same-task q .50 | val_unseen | +10.7 [-0.7, +29.2] [-1.6, +21.6] | +6.3 [-22.3, +34.3] | +0.0 [+0.0, +0.0] | +25.9 [+8.7, +42.2] |
| stack_shrunk (no hidden states) + prior | same-task @ SAFE cut | val_seen | +11.5 [+1.7, +20.4] [+1.3, +18.8] | +14.8 [-5.9, +34.9] | +9.7 [-4.1, +23.6] | +9.9 [-5.6, +25.3] |
| stack_shrunk (no hidden states) + prior | same-task @ SAFE cut | val_unseen | +15.1 [+4.6, +25.4] [+4.2, +20.2] | +1.5 [-11.3, +13.9] | +15.9 [-6.3, +38.5] | +27.8 [+8.1, +45.3] |
| stack_shrunk (no hidden states), evidence alone | SAFE metric | val_seen | +1.2 [-1.9, +4.2] [-2.6, +6.5] | -0.9 [-5.2, +2.9] | +3.1 [-3.5, +9.2] | +1.4 [-3.9, +6.7] |
| stack_shrunk (no hidden states), evidence alone | SAFE metric | val_unseen | +7.5 [+3.7, +11.4] [+0.7, +22.9] | +1.0 [-6.0, +8.2] | +15.4 [+8.2, +23.3] | +6.1 [+1.3, +11.1] |
| stack_shrunk (no hidden states), evidence alone | same-task q .25 | val_seen | -0.5 [-11.6, +10.4] [-7.2, +7.0] | -11.1 [-33.1, +11.9] | +1.2 [-16.4, +16.7] | +8.3 [-8.4, +25.0] |
| stack_shrunk (no hidden states), evidence alone | same-task q .25 | val_unseen | +5.4 [-5.4, +16.4] [-6.4, +10.7] | -3.9 [-20.0, +11.4] | +14.7 [-7.7, +37.5] | +5.2 [-14.1, +23.5] |
| stack_shrunk (no hidden states), evidence alone | same-task q .50 | val_seen | -4.0 [-19.1, +9.8] [-16.9, +5.8] | -3.5 [-35.0, +27.3] | -4.1 [-23.1, +15.0] | -4.3 [-33.3, +0.0] |
| stack_shrunk (no hidden states), evidence alone | same-task q .50 | val_unseen | +10.7 [-0.7, +29.2] [-1.6, +21.6] | +6.3 [-22.3, +34.3] | +0.0 [+0.0, +0.0] | +25.9 [+8.7, +42.2] |
| stack_shrunk (no hidden states), evidence alone | same-task @ SAFE cut | val_seen | +11.5 [+1.7, +20.4] [+1.3, +18.8] | +14.8 [-5.9, +34.9] | +9.7 [-4.1, +23.6] | +9.9 [-5.6, +25.3] |
| stack_shrunk (no hidden states), evidence alone | same-task @ SAFE cut | val_unseen | +15.1 [+4.6, +25.4] [+4.2, +20.2] | +1.5 [-11.3, +13.9] | +15.9 [-6.3, +38.5] | +27.8 [+8.1, +45.3] |
| VARIANT: stack shrunk to SAFE-LSTM + prior | SAFE metric | val_seen | +2.7 [+0.8, +4.6] [-0.2, +7.0] | +1.6 [-0.7, +4.2] | +4.4 [+1.5, +7.8] | +2.1 [-2.1, +6.2] |
| VARIANT: stack shrunk to SAFE-LSTM + prior | SAFE metric | val_unseen | +7.2 [+4.3, +10.1] [-0.8, +23.4] | +1.8 [-2.8, +6.1] | +14.2 [+8.0, +21.0] | +5.6 [+1.9, +9.2] |
| VARIANT: stack shrunk to SAFE-LSTM + prior | same-task q .25 | val_seen | +4.6 [-6.1, +15.2] [-3.8, +12.9] | +3.3 [-17.7, +24.0] | +2.0 [-15.5, +18.1] | +8.3 [-7.7, +25.2] |
| VARIANT: stack shrunk to SAFE-LSTM + prior | same-task q .25 | val_unseen | +1.3 [-8.6, +11.3] [-4.6, +10.0] | +2.1 [-13.0, +17.9] | -11.1 [-29.1, +6.8] | +13.0 [-7.0, +31.2] |
| VARIANT: stack shrunk to SAFE-LSTM + prior | same-task q .50 | val_seen | +1.6 [-10.2, +11.6] [-7.7, +8.1] | +7.0 [-12.5, +31.3] | +0.0 [-19.3, +18.8] | -2.2 [-19.3, +0.0] |
| VARIANT: stack shrunk to SAFE-LSTM + prior | same-task q .50 | val_unseen | +10.7 [-0.8, +28.0] [+0.9, +20.3] | +2.5 [-27.5, +28.5] | +0.0 [+0.0, +0.0] | +29.5 [+14.4, +44.0] |
| VARIANT: stack shrunk to SAFE-LSTM + prior | same-task @ SAFE cut | val_seen | +11.7 [+3.2, +20.2] [+5.1, +16.8] | +15.9 [-2.1, +34.1] | +8.9 [-2.4, +20.4] | +10.2 [-4.4, +25.1] |
| VARIANT: stack shrunk to SAFE-LSTM + prior | same-task @ SAFE cut | val_unseen | +8.5 [-0.7, +17.6] [+1.2, +16.5] | +3.3 [-9.7, +15.4] | -7.4 [-25.3, +10.6] | +29.7 [+10.4, +45.7] |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | SAFE metric | val_seen | +3.8 [+1.6, +6.2] [+0.7, +8.1] | +1.6 [-1.0, +4.0] | +5.6 [+1.5, +9.9] | +4.3 [-0.0, +9.0] |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | SAFE metric | val_unseen | +4.3 [+1.3, +7.2] [-0.7, +15.4] | +0.7 [-5.4, +6.9] | +6.5 [+1.0, +12.4] | +5.7 [+2.0, +9.3] |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | same-task q .25 | val_seen | +4.6 [-6.1, +15.2] [-3.8, +12.9] | +3.3 [-17.7, +24.0] | +2.0 [-15.5, +18.1] | +8.3 [-7.7, +25.2] |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | same-task q .25 | val_unseen | +1.3 [-8.6, +11.3] [-4.6, +10.0] | +2.1 [-13.0, +17.9] | -11.1 [-29.1, +6.8] | +13.0 [-7.0, +31.2] |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | same-task q .50 | val_seen | +1.6 [-10.2, +11.6] [-7.7, +8.1] | +7.0 [-12.5, +31.3] | +0.0 [-19.3, +18.8] | -2.2 [-19.3, +0.0] |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | same-task q .50 | val_unseen | +10.7 [-0.8, +28.0] [+0.9, +20.3] | +2.5 [-27.5, +28.5] | +0.0 [+0.0, +0.0] | +29.5 [+14.4, +44.0] |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | same-task @ SAFE cut | val_seen | +11.7 [+3.2, +20.2] [+5.1, +16.8] | +15.9 [-2.1, +34.1] | +8.9 [-2.4, +20.4] | +10.2 [-4.4, +25.1] |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | same-task @ SAFE cut | val_unseen | +8.5 [-0.7, +17.6] [+1.2, +16.5] | +3.3 [-9.7, +15.4] | -7.4 [-25.3, +10.6] | +29.7 [+10.4, +45.7] |

## 3. Per seed (SAFE metric / same-task q .25)

| detector | split | seed 0 | seed 1 | seed 2 |
|---|---|---|---|---|
| **stack_shrunk_hs + prior (FROZEN METHOD)** | val_seen | 95.8 / 54.1 | 93.3 / 75.7 | 90.4 / 69.0 |
| **stack_shrunk_hs + prior (FROZEN METHOD)** | val_unseen | 77.6 / 60.6 | 94.8 / 55.7 | 94.5 / 61.8 |
| stack_shrunk_hs, evidence alone | val_seen | 96.3 / 54.1 | 95.2 / 75.7 | 92.2 / 69.0 |
| stack_shrunk_hs, evidence alone | val_unseen | 67.4 / 60.6 | 92.7 / 55.7 | 94.9 / 61.8 |
| stack_shrunk (no hidden states) + prior | val_seen | 94.7 / 50.0 | 92.6 / 73.2 | 90.1 / 69.0 |
| stack_shrunk (no hidden states) + prior | val_unseen | 77.5 / 51.8 | 95.2 / 60.2 | 94.4 / 59.5 |
| stack_shrunk (no hidden states), evidence alone | val_seen | 93.1 / 50.0 | 91.6 / 73.2 | 89.4 / 69.0 |
| stack_shrunk (no hidden states), evidence alone | val_unseen | 76.8 / 51.8 | 91.8 / 60.2 | 94.5 / 59.5 |
| VARIANT: stack shrunk to SAFE-LSTM + prior | val_seen | 95.7 / 64.4 | 92.8 / 73.9 | 90.0 / 69.0 |
| VARIANT: stack shrunk to SAFE-LSTM + prior | val_unseen | 77.6 / 57.7 | 90.6 / 34.3 | 94.0 / 67.3 |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | val_seen | 95.7 / 64.4 | 94.1 / 73.9 | 92.2 / 69.0 |
| VARIANT: stack shrunk to SAFE-LSTM, evidence alone | val_unseen | 76.5 / 57.7 | 83.0 / 34.3 | 94.1 / 67.3 |
| SAFE-LSTM (round 4, SAFE's code) | val_seen | 94.4 / 61.9 | 92.2 / 73.4 | 91.4 / 70.3 |
| SAFE-LSTM (round 4, SAFE's code) | val_unseen | 76.6 / 60.5 | 81.9 / 34.5 | 92.5 / 64.3 |
| SAFE-MLP (round 4, SAFE's sweep + selection) | val_seen | 94.1 / 61.1 | 88.5 / 72.0 | 87.9 / 60.7 |
| SAFE-MLP (round 4, SAFE's sweep + selection) | val_unseen | 75.8 / 55.6 | 76.4 / 45.5 | 88.4 / 54.3 |
| Mahalanobis (round 4, SAFE's sweep + selection) | val_seen | 96.2 / 61.9 | 94.0 / 72.5 | 90.6 / 70.8 |
| Mahalanobis (round 4, SAFE's sweep + selection) | val_unseen | 76.0 / 57.7 | 82.3 / 62.6 | 93.3 / 73.3 |
| consistency score (STAC-Single) | val_seen | 92.9 / 48.1 | 83.3 / 64.3 | 75.0 / 68.0 |
| consistency score (STAC-Single) | val_unseen | 63.3 / 62.3 | 78.8 / 75.6 | 90.4 / 57.3 |
| lookup table (train failure rate) | val_seen | 90.1 / 50.0 | 83.0 / 50.0 | 80.8 / 50.0 |
| lookup table + STAC-Single (round 4 composed) | val_seen | 95.1 / 48.1 | 90.3 / 64.3 | 88.3 / 68.0 |

## 4. Diagnostic: members of the frozen stacks alone (full-train fits; not separately frozen methods)

| stack :: member | SAFE metric seen / unseen | same-task q .25 seen / unseen | q .50 seen / unseen |
|---|---|---|---|
| stack_lstm_target::member::cons | 83.7 / 77.5 | 60.1 / 65.1 | 79.1 / 77.6 |
| stack_lstm_target::member::gbt | 89.1 / 86.5 | 60.7 / 56.0 | 81.2 / 84.6 |
| stack_lstm_target::member::pre_mahala | 93.6 / 83.9 | 68.4 / 64.5 | 85.7 / 86.2 |
| stack_lstm_target::member::pre_safe_lstm | 92.7 / 83.7 | 68.5 / 53.1 | 86.9 / 86.1 |
| stack_lstm_target::member::self | 79.3 / 75.7 | 61.5 / 52.6 | 74.0 / 67.5 |
| stack_shrunk::member::cons | 83.7 / 77.5 | 60.1 / 65.1 | 79.1 / 77.6 |
| stack_shrunk::member::gbt | 89.1 / 86.5 | 60.7 / 56.0 | 81.2 / 84.6 |
| stack_shrunk::member::self | 79.3 / 75.7 | 61.5 / 52.6 | 74.0 / 67.5 |
| stack_shrunk_hs::member::cons | 83.7 / 77.5 | 60.1 / 65.1 | 79.1 / 77.6 |
| stack_shrunk_hs::member::gbt | 89.1 / 86.5 | 60.7 / 56.0 | 81.2 / 84.6 |
| stack_shrunk_hs::member::pre_mahala | 93.6 / 83.9 | 68.4 / 64.5 | 85.7 / 86.2 |
| stack_shrunk_hs::member::self | 79.3 / 75.7 | 61.5 / 52.6 | 74.0 / 67.5 |

## 5. Fitted stacks (train split): ridge penalty and weights per seed / protocol

| row | seed | protocol | lambda | weights (members in config order) | seconds |
|---|---|---|---|---|---|
| stack_shrunk (cons+gbt+self) | 0 | seen | 10000 | 1.217, 0.002, 0.001 | 4 |
| stack_shrunk (cons+gbt+self) | 0 | unseen | 10 | 1.401, 0.662, 0.476 | 4 |
| stack_shrunk (cons+gbt+self) | 1 | seen | 100 | 1.348, 0.290, 0.089 | 4 |
| stack_shrunk (cons+gbt+self) | 1 | unseen | 10 | 1.319, 0.731, 0.374 | 4 |
| stack_shrunk (cons+gbt+self) | 2 | seen | 10000 | 0.381, 0.004, 0.001 | 4 |
| stack_shrunk (cons+gbt+self) | 2 | unseen | 1000 | 0.363, 0.028, 0.007 | 4 |
| stack_shrunk_hs (cons+gbt+self+pre_mahala) | 0 | seen | 0 | 55.094, 0.000, 0.800, 1.161 | 4 |
| stack_shrunk_hs (cons+gbt+self+pre_mahala) | 0 | unseen | 10000 | 1.351, 0.004, 0.001, 0.001 | 4 |
| stack_shrunk_hs (cons+gbt+self+pre_mahala) | 1 | seen | 100 | 1.347, 0.248, 0.078, 0.269 | 4 |
| stack_shrunk_hs (cons+gbt+self+pre_mahala) | 1 | unseen | 10 | 1.313, 0.682, 0.340, 0.408 | 4 |
| stack_shrunk_hs (cons+gbt+self+pre_mahala) | 2 | seen | 10000 | 0.381, 0.004, 0.001, 0.004 | 4 |
| stack_shrunk_hs (cons+gbt+self+pre_mahala) | 2 | unseen | 10000 | 0.363, 0.003, 0.001, 0.002 | 4 |
| stack_lstm_target (pre_safe_lstm+cons+gbt+self+pre_mahala) | 0 | seen | 10 | 1.199, 0.042, 0.171, 0.335, 0.537 | 4 |
| stack_lstm_target (pre_safe_lstm+cons+gbt+self+pre_mahala) | 0 | unseen | 0 | 0.746, 41.777, 0.283, 1.814, 0.000 | 4 |
| stack_lstm_target (pre_safe_lstm+cons+gbt+self+pre_mahala) | 1 | seen | 10 | 1.115, 0.021, 0.548, 0.235, 0.414 | 4 |
| stack_lstm_target (pre_safe_lstm+cons+gbt+self+pre_mahala) | 1 | unseen | 100 | 1.178, 0.005, 0.148, 0.058, 0.065 | 5 |
| stack_lstm_target (pre_safe_lstm+cons+gbt+self+pre_mahala) | 2 | seen | 0 | 0.360, 53.319, 1.090, 0.000, 0.583 | 4 |
| stack_lstm_target (pre_safe_lstm+cons+gbt+self+pre_mahala) | 2 | unseen | 10 | 0.661, 0.038, 0.579, 0.247, 0.163 | 4 |

## 6. Q33 laid out (numbers only; verdict by the lead)

Q33: 'With hidden states added: composed score within +-1.5 of SAFE-LSTM on SAFE's metric on seen tasks (92.7) and not above it on unseen tasks (83.7); same-task metric 1-4 points above SAFE-LSTM.'

- (a) SAFE metric, seen: method 93.2 vs SAFE-LSTM 92.7; difference +0.49 [rollouts -1.3, +2.4] [tasks -1.6, +3.9]
- (b) SAFE metric, unseen: method 89.0 vs SAFE-LSTM 83.7; difference +5.31 [rollouts +1.9, +8.5] [tasks -2.7, +18.0]
- (c) same-task still-running AUROC q .25: seen -2.28 [rollouts -12.0, +6.7] [tasks -11.1, +5.4]; unseen +6.30 [rollouts -3.9, +16.9] [tasks -6.4, +13.5]
- (c') q .50: seen -0.66 [rollouts -18.5, +8.1] [tasks -16.8, +4.8]; unseen -5.26 [rollouts -20.1, +4.3] [tasks -17.6, +0.0]
- (c'') same-task at SAFE's cut (round 4's same-task number): seen +4.73 [rollouts -2.8, +12.1] [tasks -3.1, +11.9]; unseen +9.94 [rollouts +0.3, +19.4] [tasks -4.3, +17.0]

## 7. Notes

- Same-task pairs per seed (failure-success pairs inside one task, still running at the cut): s0 val_seen: q .25 270, q .50 57; s0 val_unseen: q .25 1549, q .50 318; s1 val_seen: q .25 403, q .50 121; s1 val_unseen: q .25 673, q .50 23; s2 val_seen: q .25 384, q .50 46; s2 val_unseen: q .25 954, q .50 528. The q .50 cells rest on 23-528 pairs; per-seed same-task intervals are wide.
- Hidden-state member: chosen by the registered train-only rule (results/method_safe/dev/e2_dev.md). Its configuration (Mahalanobis on pre_logits mean, cumsum false; SAFE's default is cumsum true) is the one SAFE's selection rule picked in round 4 on val_seen of these seeds, i.e. one test-informed hyper-parameter enters the frozen method through it. The same holds for the SAFE-LSTM member of the variant row (`encoded` features, matched to the published row) and for SAFE-MLP's configuration. No E2 choice was made on test data.
- FCP rows calibrate on val_seen successes (SAFE's procedure): on seen tasks this is in-sample for every row.
- 'stack_lstm_target' is a variant (shrinkage target SAFE-LSTM), not the frozen method.
