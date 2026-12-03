# Pre-execution failure predictors trained on replicate outcomes (LIBERO-10 replicates; campaign-1 generality)

Built 2026-11-20 23:24 by `bash scripts/pre_pipeline.sh` (scripts/pre_features.py, pre_models.py, pre_eval.py, pre_summary.py; CPU only). All numbers are % unless marked; [init] / [task] = 95 % bootstrap (2000 resamples) over initial states within task / over tasks; every number is the mean over 5 fold seeds of a 5-fold CV over initial states inside every task.

## Data status

- Campaign 2 is complete. Finished campaign-2 LIBERO-10 episodes used: 2000 of the planned 2,000 (per seed: {2: 500, 3: 500, 4: 500, 5: 500}); campaign 1 complete (2,000 episodes, seeds 0/1).
- Main setting (LIBERO-10, exact replicates E = seeds 0, 2-5, plus seed 1 in the 5 LIVING_ROOM tasks): 2750 episodes, 902 failures, 500 initial states, 10 tasks. Exact replicates available per initial state: {'5': 250, '6': 250} (replicates: count of initial states).
- Training rows per outer fold: signal a (seed 0 only) [400], signal b (all exact replicates) [2200].
- Secondary setting (campaign 1, 4 suites x 10 tasks, seeds 0 and 1): 4000 episodes, 722 failures, 2000 initial states; training rows a [1600], b [3200].
- Campaign 2 runs seed by seed in blocks of initial states, so the initial states with > 2 replicates are the first ones of every task, not a random subset (as in results/rep/summary.md).

## 1. Main result (LIBERO-10): ranking on held-out initial states

Same-task AUROC: (failure, success) pairs inside one task and one outer test fold, ties 0.5, pair-weighted over tasks. Within-init AUROC: only pairs of replicates of ONE initial state (exactly 50 for models whose features are identical across replicates). Spearman: inside task x test fold, unit mean score vs held-out failure fraction (units with >= 2 replicates), weighted mean over blocks; [init] bootstrap. AUROC (>= 2 rep.) = the same AUROC on the episodes of initial states with >= 2 replicates (the subset of the replicate reference in section 3).

| model | features | signal | same-task AUROC | [init] | [task] | pairs/seed | within-init AUROC [init] (pairs) | Spearman [init] | units/blocks | AUROC (>= 2 rep.) [init] |
|---|---|---|---|---|---|---|---|---|---|---|
| M0 | task rate | a | **50.0** | [50.0, 50.0] | [50.0, 50.0] | 26447 | 50.0 [50.0, 50.0] (1190) | -  | 0/0 | 50.0 [50.0, 50.0] |
| M0 | task rate | b | **50.0** | [50.0, 50.0] | [50.0, 50.0] | 26447 | 50.0 [50.0, 50.0] (1190) | -  | 0/0 | 50.0 [50.0, 50.0] |
| M1 | k-NN F-pose | a | **53.2** | [49.8, 56.6] | [49.3, 57.8] | 26447 | 50.0 [50.0, 50.0] (1190) | +0.092 [+0.05, +0.14] | 470/47 | 53.2 [49.8, 56.6] |
| M1 | k-NN F-pose | b | **55.8** | [51.8, 59.3] | [49.7, 61.3] | 26447 | 50.0 [50.0, 50.0] (1190) | +0.126 [+0.08, +0.16] | 470/47 | 55.8 [51.8, 59.3] |
| M1+plan | k-NN F-pose + F-plan | a | **56.1** | [52.7, 59.1] | [52.8, 59.4] | 26447 | 50.0 [46.8, 52.9] (1190) | +0.160 [+0.11, +0.20] | 470/47 | 56.1 [52.7, 59.1] |
| M1+plan | k-NN F-pose + F-plan | b | **59.5** | [55.3, 62.7] | [55.4, 63.2] | 26447 | 49.9 [46.6, 53.3] (1190) | +0.202 [+0.16, +0.24] | 470/47 | 59.5 [55.3, 62.7] |
| M2 | LR F-pose | a | **55.9** | [51.7, 59.6] | [50.9, 61.0] | 26447 | 50.0 [50.0, 50.0] (1190) | +0.139 [+0.09, +0.18] | 470/47 | 55.9 [51.7, 59.6] |
| M2 | LR F-pose | b | **58.3** | [54.0, 61.8] | [51.6, 64.5] | 26447 | 50.0 [50.0, 50.0] (1190) | +0.167 [+0.12, +0.21] | 470/47 | 58.3 [54.0, 61.8] |
| M2+plan | LR F-pose + F-plan | a | **57.0** | [53.3, 60.4] | [52.5, 61.2] | 26447 | 54.7 [48.6, 60.6] (1190) | +0.160 [+0.11, +0.20] | 470/47 | 57.0 [53.3, 60.4] |
| M2+plan | LR F-pose + F-plan | b | **58.8** | [54.7, 62.3] | [53.6, 64.4] | 26447 | 50.9 [45.7, 56.1] (1190) | +0.188 [+0.14, +0.23] | 470/47 | 58.8 [54.7, 62.3] |
| M3 | RBF kernel ridge F-pose | a | **56.5** | [52.5, 60.2] | [52.2, 61.6] | 26447 | 50.0 [50.0, 50.0] (1190) | +0.154 [+0.11, +0.19] | 470/47 | 56.5 [52.5, 60.2] |
| M3 | RBF kernel ridge F-pose | b | **58.7** | [54.2, 62.3] | [52.1, 65.3] | 26447 | 50.0 [50.0, 50.0] (1190) | +0.190 [+0.14, +0.23] | 470/47 | 58.7 [54.2, 62.3] |
| M3+plan | RBF KRR F-pose + F-plan | a | **57.4** | [53.3, 60.9] | [53.9, 61.5] | 26447 | 54.2 [48.3, 60.0] (1190) | +0.165 [+0.12, +0.20] | 470/47 | 57.4 [53.3, 60.9] |
| M3+plan | RBF KRR F-pose + F-plan | b | **60.7** | [56.3, 64.2] | [55.7, 65.8] | 26447 | 51.0 [45.6, 56.4] (1190) | +0.224 [+0.18, +0.26] | 470/47 | 60.7 [56.3, 64.2] |
| M4w | LR PCA(F-hidden), within task | a | **50.5** | [46.7, 54.4] | [45.9, 54.5] | 26447 | 50.0 [50.0, 50.0] (1190) | +0.045 [-0.00, +0.09] | 470/47 | 50.5 [46.7, 54.4] |
| M4w | LR PCA(F-hidden), within task | b | **51.6** | [47.8, 55.4] | [46.3, 55.4] | 26447 | 50.0 [50.0, 50.0] (1190) | +0.044 [-0.00, +0.09] | 470/47 | 51.6 [47.8, 55.4] |
| M4w+plan | M4w + F-plan | a | **53.1** | [49.6, 56.8] | [50.5, 55.8] | 26447 | 54.0 [48.2, 59.7] (1190) | +0.077 [+0.03, +0.12] | 470/47 | 53.1 [49.6, 56.8] |
| M4w+plan | M4w + F-plan | b | **54.7** | [51.0, 58.5] | [50.8, 58.5] | 26447 | 51.8 [46.4, 57.2] (1190) | +0.093 [+0.05, +0.13] | 470/47 | 54.7 [51.0, 58.5] |
| M4p | LR PCA(F-hidden), pooled | a | **50.1** | [46.1, 53.9] | [46.9, 52.9] | 26447 | 50.0 [50.0, 50.0] (1190) | +0.003 [-0.04, +0.05] | 470/47 | 50.1 [46.1, 53.9] |
| M4p | LR PCA(F-hidden), pooled | b | **49.1** | [45.5, 52.8] | [45.0, 52.4] | 26447 | 50.0 [50.0, 50.0] (1190) | -0.018 [-0.06, +0.03] | 470/47 | 49.1 [45.5, 52.8] |
| M4p+plan | M4p + F-plan | a | **49.0** | [45.6, 52.9] | [46.4, 51.6] | 26447 | 53.4 [46.9, 59.3] (1190) | -0.029 [-0.07, +0.02] | 470/47 | 49.0 [45.6, 52.9] |
| M4p+plan | M4p + F-plan | b | **48.3** | [44.3, 52.2] | [45.5, 51.1] | 26447 | 48.0 [42.3, 53.7] (1190) | -0.025 [-0.07, +0.02] | 470/47 | 48.3 [44.3, 52.2] |
| M5 | GBM pooled, incl. F-plan | a | **50.2** | [46.9, 53.5] | [47.4, 52.7] | 26447 | 52.6 [46.9, 57.7] (1190) | -0.016 [-0.06, +0.03] | 470/47 | 50.2 [46.9, 53.5] |
| M5 | GBM pooled, incl. F-plan | b | **50.7** | [47.2, 53.8] | [47.5, 53.7] | 26447 | 50.1 [46.8, 53.3] (1190) | +0.018 [-0.03, +0.06] | 470/47 | 50.7 [47.2, 53.8] |
| M5-plan | GBM pooled, no F-plan | a | **51.8** | [48.0, 55.1] | [49.7, 53.8] | 26447 | 50.0 [50.0, 50.0] (1190) | +0.027 [-0.02, +0.07] | 470/47 | 51.8 [48.0, 55.1] |
| M5-plan | GBM pooled, no F-plan | b | **51.4** | [48.1, 54.8] | [47.5, 55.0] | 26447 | 50.0 [50.0, 50.0] (1190) | +0.027 [-0.01, +0.07] | 470/47 | 51.4 [48.1, 54.8] |
| M6 | inner-CV best of M1-M5 | a | **53.7** | [50.2, 57.0] | [49.9, 57.2] | 26447 | 50.3 [49.4, 51.4] (1190) | +0.094 [+0.05, +0.14] | 470/47 | 53.7 [50.2, 57.0] |
| M6 | inner-CV best of M1-M5 | b | **54.7** | [50.9, 58.0] | [48.2, 60.3] | 26447 | 50.0 [50.0, 50.0] (1190) | +0.105 [+0.06, +0.14] | 470/47 | 54.7 [50.9, 58.0] |
| M6t | M6 family, F-plan toggled | a | **54.8** | [51.6, 57.9] | [52.8, 57.0] | 26447 | 52.7 [48.5, 56.6] (1190) | +0.114 [+0.06, +0.16] | 470/47 | 54.8 [51.6, 57.9] |
| M6t | M6 family, F-plan toggled | b | **58.7** | [54.7, 61.9] | [54.4, 62.5] | 26447 | 50.0 [46.2, 53.8] (1190) | +0.184 [+0.14, +0.22] | 470/47 | 58.7 [54.7, 61.9] |


**Training signal b - a** (same held-out episodes, paired bootstrap over initial states, points of AUROC):

| model | b - a | 95 % [init] |
|---|---|---|
| M0 | +0.0 | [0.0, 0.0] |
| M1 | +2.6 | [-0.6, 5.5] |
| M1+plan | +3.4 | [0.1, 6.4] |
| M2 | +2.4 | [-0.6, 5.5] |
| M2+plan | +1.8 | [-1.5, 4.7] |
| M3 | +2.2 | [-1.0, 5.6] |
| M3+plan | +3.3 | [-0.0, 6.2] |
| M4p | -1.0 | [-3.9, 1.9] |
| M4p+plan | -0.7 | [-3.9, 1.9] |
| M4w | +1.0 | [-2.4, 4.2] |
| M4w+plan | +1.6 | [-1.8, 4.7] |
| M5 | +0.5 | [-2.9, 3.5] |
| M5-plan | -0.4 | [-3.6, 3.0] |
| M6 | +1.0 | [-2.1, 4.3] |
| M6t | +3.9 | [0.4, 6.9] |


**F-plan added / removed** (does the first-call plan add anything to the scene?):

| comparison | signal | diff | 95 % [init] |
|---|---|---|---|
| M1+plan - M1 | a | +2.9 | [-0.1, 5.4] |
| M2+plan - M2 | a | +1.1 | [-1.5, 4.0] |
| M3+plan - M3 | a | +0.9 | [-1.4, 3.3] |
| M4w+plan - M4w | a | +2.6 | [-0.8, 6.1] |
| M4p+plan - M4p | a | -1.0 | [-3.8, 2.1] |
| M5 - M5-plan | a | -1.6 | [-4.1, 1.3] |
| M6t - M6 | a | +1.1 | [-1.2, 3.4] |
| M1+plan - M1 | b | +3.7 | [0.6, 6.6] |
| M2+plan - M2 | b | +0.5 | [-1.7, 2.6] |
| M3+plan - M3 | b | +2.0 | [-0.2, 4.0] |
| M4w+plan - M4w | b | +3.2 | [-0.6, 6.8] |
| M4p+plan - M4p | b | -0.8 | [-4.0, 2.3] |
| M5 - M5-plan | b | -0.8 | [-3.7, 2.0] |
| M6t - M6 | b | +4.0 | [1.4, 6.2] |


M6 family chosen by inner CV (count over 5 fold seeds x 5 outer folds): signal a {'M3': 8, 'M4w': 3, 'M2': 2, 'M1': 7, 'M4p': 3, 'M5': 2}, signal b {'M3': 12, 'M4w': 2, 'M1': 8, 'M4p': 1, 'M2': 2}. Mean inner-CV AUROC of the chosen configurations: a|M1 57.2, a|M2 56.2, a|M3 57.7, a|M4w 54.9, a|M4p 55.4, a|M5 53.4, a|M6 59.8, b|M1 59.3, b|M2 58.5, b|M3 59.8, b|M4w 54.3, b|M4p 54.3, b|M5 53.2, b|M6 60.5.

## 2. Decision value (LIBERO-10): start gate 'refuse if predicted risk >= threshold'

Threshold per model, outer fold and signal = smallest value whose refused share of TRAINING successes (inner out-of-fold scores of the chosen configuration, labels of the training signal) is <= the budget. Held-out initial states: refused successes % of test successes; failing-attempt time avoided % = refused failures' steps / all failures' steps (every failure runs to the 500-step limit, so a refused failure saves the whole limit). Seeds over budget = fold seeds (of 5) whose realised refused successes exceed the budget.

Test episodes: 1848 successes, 902 failures.

| model | signal | 10 %: succ. refused [init] | 10 %: fail time avoided [init] | seeds over | 5 %: succ. refused [init] | 5 %: fail time avoided [init] | seeds over |
|---|---|---|---|---|---|---|---|
| M0 | a | 6.6 [4.9, 8.3] | **21.1** [17.7, 24.2] | 0 | 4.2 [2.9, 5.5] | **11.4** [9.3, 13.5] | 1 |
| M0 | b | 6.6 [5.0, 8.2] | **18.3** [15.4, 21.1] | 0 | 2.2 [1.3, 3.2] | **4.8** [3.5, 6.1] | 0 |
| M1 | a | 6.5 [5.0, 8.2] | **21.1** [17.4, 25.1] | 0 | 3.2 [2.1, 4.4] | **10.3** [7.7, 13.2] | 0 |
| M1 | b | 9.6 [7.8, 11.4] | **30.2** [25.9, 35.1] | 1 | 4.7 [3.5, 6.0] | **16.7** [13.1, 20.6] | 1 |
| M1+plan | a | 5.6 [4.4, 6.8] | **18.1** [15.0, 21.5] | 0 | 2.7 [1.9, 3.5] | **10.4** [7.7, 13.2] | 0 |
| M1+plan | b | 7.4 [5.8, 9.0] | **25.7** [21.4, 30.4] | 0 | 3.4 [2.4, 4.5] | **15.1** [11.8, 18.7] | 0 |
| M2 | a | 9.6 [7.7, 11.6] | **25.6** [21.5, 29.9] | 1 | 5.1 [3.7, 6.6] | **17.1** [13.6, 20.8] | 2 |
| M2 | b | 9.6 [7.7, 11.5] | **29.3** [24.7, 34.5] | 2 | 4.1 [3.0, 5.4] | **18.3** [14.2, 22.4] | 0 |
| M2+plan | a | 10.8 [8.7, 12.9] | **28.2** [24.3, 32.4] | 5 | 6.0 [4.5, 7.6] | **17.4** [14.0, 21.1] | 5 |
| M2+plan | b | 9.2 [7.5, 11.0] | **27.9** [23.2, 32.8] | 1 | 4.3 [3.1, 5.6] | **17.4** [13.3, 21.6] | 1 |
| M3 | a | 9.5 [7.8, 11.3] | **26.3** [22.2, 30.7] | 1 | 5.3 [4.0, 6.7] | **16.4** [12.7, 20.3] | 3 |
| M3 | b | 9.1 [7.4, 10.9] | **31.5** [26.7, 36.6] | 0 | 4.5 [3.3, 5.9] | **18.5** [14.3, 23.1] | 2 |
| M3+plan | a | 9.8 [8.1, 11.5] | **27.2** [23.7, 31.1] | 2 | 5.7 [4.4, 7.0] | **17.7** [14.7, 21.2] | 4 |
| M3+plan | b | 9.3 [7.6, 10.9] | **29.5** [25.5, 33.8] | 2 | 5.1 [3.9, 6.5] | **17.8** [14.3, 21.6] | 4 |
| M4w | a | 10.3 [8.3, 12.3] | **27.5** [23.9, 31.2] | 2 | 6.4 [4.8, 8.0] | **17.8** [14.9, 20.8] | 4 |
| M4w | b | 9.4 [7.5, 11.3] | **28.0** [24.0, 32.2] | 1 | 4.6 [3.2, 6.1] | **13.1** [10.3, 16.0] | 1 |
| M4w+plan | a | 10.2 [8.4, 12.1] | **25.0** [21.5, 28.7] | 3 | 5.2 [3.9, 6.5] | **14.4** [11.4, 17.7] | 2 |
| M4w+plan | b | 8.8 [7.2, 10.5] | **22.9** [18.8, 26.9] | 0 | 4.0 [2.9, 5.1] | **12.1** [8.8, 15.6] | 0 |
| M4p | a | 11.1 [9.1, 13.1] | **21.8** [18.2, 25.3] | 4 | 5.9 [4.5, 7.2] | **12.5** [9.6, 15.4] | 3 |
| M4p | b | 12.9 [10.8, 14.9] | **29.0** [25.1, 32.7] | 5 | 6.9 [5.5, 8.4] | **15.2** [12.1, 18.3] | 5 |
| M4p+plan | a | 10.5 [8.6, 12.4] | **18.1** [15.1, 21.3] | 2 | 4.6 [3.4, 5.9] | **7.2** [5.2, 9.4] | 2 |
| M4p+plan | b | 10.8 [8.9, 12.8] | **24.1** [20.2, 28.1] | 4 | 5.3 [3.9, 6.8] | **11.5** [8.6, 14.6] | 3 |
| M5 | a | 9.4 [7.9, 11.0] | **22.9** [19.5, 26.5] | 1 | 3.8 [2.9, 4.8] | **13.2** [10.4, 16.2] | 1 |
| M5 | b | 9.9 [8.2, 11.5] | **25.1** [21.5, 28.6] | 3 | 4.6 [3.5, 5.8] | **12.5** [10.0, 15.2] | 2 |
| M5-plan | a | 10.7 [8.8, 12.6] | **25.2** [21.1, 29.4] | 4 | 4.6 [3.4, 5.9] | **13.3** [10.3, 16.3] | 2 |
| M5-plan | b | 8.9 [7.3, 10.6] | **23.9** [20.2, 27.7] | 0 | 4.6 [3.3, 5.9] | **12.2** [9.4, 15.3] | 2 |
| M6 | a | 9.1 [7.5, 10.7] | **23.6** [20.1, 27.4] | 2 | 4.5 [3.4, 5.6] | **13.1** [10.5, 15.9] | 2 |
| M6 | b | 9.5 [7.7, 11.2] | **30.2** [26.0, 34.8] | 2 | 5.1 [3.8, 6.5] | **17.4** [13.8, 21.4] | 2 |
| M6t | a | 9.3 [7.8, 10.8] | **23.3** [20.3, 26.5] | 2 | 4.7 [3.7, 5.8] | **13.6** [11.3, 16.2] | 3 |
| M6t | b | 8.8 [7.3, 10.3] | **26.7** [22.6, 31.0] | 0 | 4.6 [3.5, 5.8] | **16.5** [13.1, 20.2] | 2 |


**Reference rows (not the same protocol; read-only copies):**

- Replicate start gate (results/rep A6), h = 1, refuse if >= 1 of the h history replicates failed, 500 initial states: evaluated attempts 11.6 % successes refused, 66.3 % failing time avoided; charged (history attempts executed) 9.2 / 54.1.
- Replicate start gate (results/rep A6), h = 2, refuse if >= 1 of the h history replicates failed, 500 initial states: evaluated attempts 19.0 % successes refused, 84.2 % failing time avoided; charged (history attempts executed) 11.2 / 52.0.
- Replicate start gate (results/rep A6), h = 2, refuse if >= 2 of the h history replicates failed, 500 initial states: evaluated attempts 4.6 % successes refused, 52.5 % failing time avoided; charged (history attempts executed) 2.7 / 32.4.
- Replicate start gate (results/rep A6), h = 3, refuse if >= 1 of the h history replicates failed, 500 initial states: evaluated attempts 23.3 % successes refused, 93.6 % failing time avoided; charged (history attempts executed) 9.2 / 38.6.
- Replicate start gate (results/rep A6), h = 3, refuse if >= 2 of the h history replicates failed, 500 initial states: evaluated attempts 9.2 % successes refused, 71.8 % failing time avoided; charged (history attempts executed) 3.6 / 29.6.
- Replicate start gate (results/rep A6), h = 3, refuse if >= 3 of the h history replicates failed, 500 initial states: evaluated attempts 2.8 % successes refused, 46.3 % failing time avoided; charged (history attempts executed) 1.1 / 19.1.
- Replicate start gate (results/rep A6), h = 4, refuse if >= 1 of the h history replicates failed, 500 initial states: evaluated attempts 25.7 % successes refused, 92.2 % failing time avoided; charged (history attempts executed) 5.0 / 19.4.
- Replicate start gate (results/rep A6), h = 4, refuse if >= 2 of the h history replicates failed, 500 initial states: evaluated attempts 13.8 % successes refused, 84.9 % failing time avoided; charged (history attempts executed) 2.7 / 17.8.
- Replicate start gate (results/rep A6), h = 4, refuse if >= 3 of the h history replicates failed, 500 initial states: evaluated attempts 5.1 % successes refused, 63.3 % failing time avoided; charged (history attempts executed) 1.0 / 13.3.
- Replicate start gate (results/rep A6), h = 4, refuse if >= 4 of the h history replicates failed, 500 initial states: evaluated attempts 1.2 % successes refused, 43.4 % failing time avoided; charged (history attempts executed) 0.2 / 9.1.
- results/opvalue_own/summary.md, 'Main rows, 10% budget: test failure time saved % (realised test successes lost %)', all40 / LIBERO-10 (campaign 1, failure time saved % (successes lost %); run-time detectors save only the time after the alarm; all40 is the comparison for section 4): (1) task gate: all40 58.1 (9.4) / libero_10 25.0 (9.0); (3) gate + timer: all40 63.1 (9.9) / libero_10 30.5 (8.7); (5) STAC-Single global tau alone: all40 61.6 (10.1) / libero_10 50.1 (8.1)
- results/opvalue_own/summary.md, 'Main rows, 5% budget: test failure time saved % (realised test successes lost %)', all40 / LIBERO-10 (campaign 1, failure time saved % (successes lost %); run-time detectors save only the time after the alarm; all40 is the comparison for section 4): (1) task gate: all40 39.5 (4.3) / libero_10 3.2 (1.5); (3) gate + timer: all40 42.4 (4.6) / libero_10 15.2 (4.2); (5) STAC-Single global tau alone: all40 52.4 (4.4) / libero_10 36.0 (3.6)

## 3. Per task (LIBERO-10), M6 (inner-CV selected; no test-set choice) and the replicate reference

| task | M6 a AUROC [init] | M6 a Spearman | M6 b AUROC [init] | M6 b Spearman | M2 b AUROC | fail/succ | BB ceiling (A2, common rho) |
|---|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put_the | 65.1 [49.1, 77.8] | +0.175 | 62.3 [47.8, 74.4] | +0.130 | 43.9 | 20/230 | 96.6 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the_bot | 65.2 [46.7, 78.1] | +0.262 | 74.2 [58.1, 91.2] | +0.365 | 74.0 | 8/242 | 97.9 |
| KITCHEN_SCENE6_put_the_yellow_and_white_mug_ | 56.6 [45.8, 66.6] | +0.120 | 48.1 [38.1, 59.1] | -0.017 | 54.5 | 85/165 | 91.1 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the_sto | 54.0 [46.0, 62.4] | +0.117 | 57.9 [49.0, 65.9] | +0.194 | 56.1 | 135/115 | 90.1 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet_sou | 44.9 [35.2, 54.3] | -0.098 | 40.8 [32.2, 50.1] | -0.185 | 46.8 | 105/195 | 90.7 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet_sou | 54.2 [44.5, 63.3] | +0.135 | 56.0 [45.3, 65.7] | +0.131 | 60.2 | 186/114 | 90.6 |
| LIVING_ROOM_SCENE2_put_both_the_cream_cheese | 61.4 [49.3, 73.5] | +0.163 | 67.2 [54.5, 78.1] | +0.261 | 79.6 | 43/257 | 94.7 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_the_ | 52.1 [43.9, 60.4] | +0.073 | 54.3 [45.9, 63.2] | +0.107 | 59.3 | 133/167 | 90.2 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_the_ | 58.4 [49.5, 65.8] | +0.202 | 65.3 [56.6, 72.0] | +0.365 | 68.8 | 163/137 | 90.1 |
| STUDY_SCENE1_pick_up_the_book_and_place_it_i | 34.4 [23.8, 46.4] | -0.219 | 28.5 [15.2, 45.1] | -0.330 | 27.6 | 24/226 | 96.5 |


**Replicate reference and ceiling** (results/rep/A2_*.csv: all same-task pairs, any fold):

- E_m1 (m = 1 other replicates): 74.0 [init 70.8, 76.5] [task 69.4, 78.7], 2750 episodes, 500 inits, 138782 pairs.
- E_m2 (m = 2 other replicates): 80.2 [init 76.7, 82.5] [task 75.3, 85.1], 2750 episodes, 500 inits, 138782 pairs.
- E_m3 (m = 3 other replicates): 83.1 [init 79.6, 85.3] [task 78.1, 87.9], 2750 episodes, 500 inits, 138782 pairs.
- E_m4 (m = 4 other replicates): 84.6 [init 81.1, 86.7] [task 79.8, 89.4], 2750 episodes, 500 inits, 138782 pairs.
- E_m5 (m = 5 other replicates): 84.8 [init 80.5, 87.3] [task 79.4, 90.8], 1500 episodes, 250 inits, 97272 pairs.
- seed1_shifted_m1 (m = 1 other replicates): 65.0 [init 58.4, 71.3] [task 54.3, 73.6], 250 episodes, 250 inits, 1602 pairs.
- E_shifted_tasks_m1 (m = 1 other replicates): 76.1 [init 70.8, 80.2] [task 71.2, 81.5], 1250 episodes, 250 inits, 41510 pairs.
- seed1_shifted_m2 (m = 2 other replicates): 68.7 [init 60.8, 76.0] [task 54.9, 79.3], 250 episodes, 250 inits, 1602 pairs.
- E_shifted_tasks_m2 (m = 2 other replicates): 82.4 [init 77.1, 86.2] [task 77.3, 88.4], 1250 episodes, 250 inits, 41510 pairs.
- seed1_shifted_m3 (m = 3 other replicates): 70.6 [init 62.0, 78.4] [task 55.2, 82.3], 250 episodes, 250 inits, 1602 pairs.
- E_shifted_tasks_m3 (m = 3 other replicates): 85.2 [init 80.1, 88.6] [task 79.5, 91.4], 1250 episodes, 250 inits, 41510 pairs.
- seed1_shifted_m4 (m = 4 other replicates): 71.8 [init 63.0, 79.9] [task 55.4, 84.0], 250 episodes, 250 inits, 1602 pairs.
- E_shifted_tasks_m4 (m = 4 other replicates): 86.6 [init 81.3, 89.8] [task 80.4, 92.5], 1250 episodes, 250 inits, 41510 pairs.
- seed1_shifted_m5 (m = 5 other replicates): 73.0 [init 63.6, 81.5] [task 55.5, 85.4], 250 episodes, 250 inits, 1602 pairs.
- Oracle ceiling, per-task beta-binomial: 90.6 (pair weight 138782).
- Oracle ceiling, common-rho beta-binomial: 91.3 (pair weight 138782).
- Oracle ceiling, moments (task rate, pooled pairwise ICC): 91.0 (pair weight 138782).
- **Same pairing as section 1** (pairs inside task x test fold, initial states with >= 2 replicates, 2750 episodes, 500 inits, 26447 pairs/seed): replicate reference m = 1 72.7 [68.1, 74.2]; failure fraction of ALL other available replicates 82.3 [74.9, 82.2]. Compare with column 'AUROC (>= 2 rep.)' of section 1.

## 4. Secondary: campaign 1, all 40 tasks (two seeds)

Signal a = seed-0 outcome of each training initial state; b = seeds 0 and 1 (each its own sample with its own features). Test = both seeds of the held-out initial states. Exact-twin tasks (15: 5 LIVING_ROOM of LIBERO-10 + 10 LIBERO-object) have identical scenes in seeds 0/1; in the 25 shifted tasks seed 1 has a re-drawn fixture placement (about 1 cm; F-pose differs in 1250 of 1250 shifted pairs), so b there is not a replicate-averaged label of one scene. Pooled models (M4p, M5) are fitted on all 40 tasks; subsets only select the evaluation pairs.

**all 40 tasks**: 4000 episodes, 722 failures, 2000 initial states.

| model | a: AUROC [init] [task] | a: Spearman | a: gate 10 % succ. refused / fail time | b: AUROC [init] [task] | b: Spearman | b: gate 10 % succ. refused / fail time | b - a [init] |
|---|---|---|---|---|---|---|---|
| M0 | 50.0 [50.0, 50.0] [50.0, 50.0] | - | 8.3 / 48.5 | 50.0 [50.0, 50.0] [50.0, 50.0] | - | 9.1 / 53.9 | +0.0 [0.0, 0.0] |
| M1 | 56.5 [53.9, 58.9] [53.3, 59.8] | +0.108 | 7.1 / 39.6 | 54.5 [52.1, 56.7] [51.0, 58.2] | +0.065 | 8.7 / 48.8 | -2.1 [-4.1, -0.0] |
| M1+plan | 58.5 [55.9, 60.8] [55.4, 61.8] | +0.140 | 8.1 / 47.5 | 58.8 [56.0, 61.3] [55.1, 62.4] | +0.136 | 8.5 / 49.6 | +0.3 [-1.5, 2.0] |
| M2 | 59.9 [56.9, 62.7] [55.6, 64.3] | +0.134 | 10.7 / 48.4 | 59.7 [56.7, 62.5] [54.8, 64.6] | +0.124 | 10.1 / 47.8 | -0.2 [-2.1, 1.7] |
| M2+plan | 62.1 [59.1, 65.0] [58.0, 66.5] | +0.172 | 10.2 / 50.3 | 61.3 [58.5, 64.1] [56.6, 66.0] | +0.159 | 10.2 / 52.5 | -0.8 [-2.7, 1.1] |
| M3 | 59.7 [56.7, 62.5] [55.6, 64.1] | +0.134 | 10.2 / 50.4 | 59.9 [56.8, 62.7] [55.5, 64.5] | +0.127 | 10.3 / 52.4 | +0.2 [-1.4, 2.0] |
| M3+plan | 62.5 [59.7, 65.2] [58.5, 66.7] | +0.180 | 10.5 / 51.8 | 62.9 [59.9, 65.5] [58.3, 67.2] | +0.177 | 10.2 / 53.5 | +0.4 [-1.4, 2.2] |
| M4w | 55.9 [52.9, 58.8] [52.1, 59.6] | +0.093 | 10.0 / 50.7 | 55.4 [52.5, 58.2] [51.4, 59.1] | +0.078 | 10.1 / 52.2 | -0.5 [-2.3, 1.3] |
| M4w+plan | 58.7 [55.6, 61.4] [54.8, 62.6] | +0.130 | 10.1 / 53.2 | 59.5 [56.4, 62.1] [55.2, 63.4] | +0.138 | 10.2 / 52.9 | +0.8 [-1.3, 2.9] |
| M4p | 52.5 [49.8, 55.4] [49.9, 55.3] | +0.032 | 10.0 / 34.1 | 53.5 [50.4, 56.2] [49.6, 57.8] | +0.066 | 10.6 / 48.6 | +1.0 [-2.0, 3.7] |
| M4p+plan | 55.6 [52.5, 58.4] [52.0, 59.3] | +0.068 | 10.5 / 34.2 | 55.9 [52.8, 58.6] [52.3, 59.9] | +0.086 | 10.1 / 44.5 | +0.3 [-1.6, 2.2] |
| M5 | 55.6 [52.8, 58.2] [52.2, 59.3] | +0.079 | 9.7 / 52.6 | 55.2 [52.2, 57.7] [51.8, 59.0] | +0.078 | 10.0 / 57.0 | -0.4 [-2.5, 1.6] |
| M5-plan | 53.6 [51.0, 56.2] [51.1, 56.9] | +0.056 | 9.7 / 50.3 | 53.1 [50.5, 55.8] [49.7, 57.5] | +0.051 | 9.8 / 55.4 | -0.5 [-2.5, 1.6] |
| M6 | 58.9 [56.0, 61.5] [55.2, 62.8] | +0.123 | 10.3 / 50.1 | 59.0 [56.2, 61.7] [54.8, 63.3] | +0.111 | 10.2 / 50.7 | +0.1 [-1.8, 2.1] |
| M6t | 61.7 [58.9, 64.3] [58.1, 65.7] | +0.169 | 10.4 / 50.8 | 61.3 [58.6, 63.8] [56.7, 65.7] | +0.153 | 10.4 / 52.9 | -0.4 [-2.3, 1.6] |


**exact-twin tasks (15)**: 1500 episodes, 283 failures, 750 initial states.

| model | a: AUROC [init] [task] | a: Spearman | a: gate 10 % succ. refused / fail time | b: AUROC [init] [task] | b: Spearman | b: gate 10 % succ. refused / fail time | b - a [init] |
|---|---|---|---|---|---|---|---|
| M0 | 50.0 [50.0, 50.0] [50.0, 50.0] | - | 12.4 / 57.6 | 50.0 [50.0, 50.0] [50.0, 50.0] | - | 15.3 / 70.3 | +0.0 [0.0, 0.0] |
| M1 | 54.2 [50.3, 57.8] [49.0, 60.3] | +0.081 | 9.6 / 43.3 | 54.4 [50.4, 57.9] [48.4, 61.3] | +0.074 | 12.7 / 57.6 | +0.2 [-3.1, 3.5] |
| M1+plan | 57.3 [53.3, 60.8] [52.7, 62.2] | +0.128 | 11.5 / 54.9 | 57.8 [53.1, 61.9] [51.3, 64.7] | +0.127 | 13.1 / 59.3 | +0.5 [-2.3, 3.2] |
| M2 | 60.3 [55.5, 64.8] [54.0, 67.9] | +0.168 | 13.1 / 52.6 | 59.9 [54.9, 64.2] [51.2, 69.4] | +0.163 | 12.9 / 51.7 | -0.4 [-3.6, 2.5] |
| M2+plan | 61.7 [56.8, 66.1] [54.6, 70.1] | +0.177 | 13.2 / 54.3 | 60.8 [56.0, 64.8] [52.1, 69.9] | +0.182 | 14.0 / 57.9 | -0.9 [-4.3, 2.2] |
| M3 | 57.3 [52.5, 61.6] [51.3, 65.5] | +0.118 | 13.5 / 56.7 | 58.8 [53.8, 62.9] [51.7, 67.8] | +0.143 | 13.8 / 60.1 | +1.5 [-1.5, 4.4] |
| M3+plan | 60.7 [56.1, 64.9] [54.3, 68.7] | +0.167 | 13.7 / 56.5 | 60.3 [55.3, 64.6] [52.3, 69.2] | +0.159 | 14.2 / 60.8 | -0.4 [-3.6, 2.7] |
| M4w | 53.8 [48.5, 58.5] [46.3, 61.1] | +0.078 | 13.6 / 59.5 | 54.7 [49.6, 59.2] [47.0, 61.6] | +0.084 | 13.9 / 62.4 | +0.9 [-2.1, 3.9] |
| M4w+plan | 57.1 [52.0, 61.7] [51.3, 63.6] | +0.110 | 13.9 / 59.8 | 56.4 [51.5, 60.7] [49.5, 62.6] | +0.101 | 14.5 / 59.0 | -0.7 [-4.4, 2.8] |
| M4p | 57.2 [52.5, 61.4] [53.0, 61.9] | +0.115 | 10.3 / 40.0 | 57.7 [52.5, 62.3] [50.0, 65.7] | +0.137 | 14.1 / 59.6 | +0.5 [-4.3, 5.6] |
| M4p+plan | 59.3 [54.3, 63.3] [54.8, 65.1] | +0.156 | 12.1 / 38.9 | 58.7 [53.6, 63.2] [53.6, 65.6] | +0.163 | 14.1 / 52.2 | -0.7 [-3.8, 2.7] |
| M5 | 55.4 [50.8, 59.5] [50.4, 63.4] | +0.101 | 14.3 / 64.2 | 54.3 [49.3, 58.6] [49.1, 61.7] | +0.101 | 15.5 / 72.3 | -1.0 [-4.8, 2.4] |
| M5-plan | 54.6 [49.8, 59.0] [49.6, 61.5] | +0.079 | 14.0 / 63.7 | 53.6 [48.8, 58.0] [47.4, 62.6] | +0.082 | 15.5 / 70.3 | -0.9 [-4.6, 2.6] |
| M6 | 56.7 [52.0, 60.7] [51.1, 64.3] | +0.110 | 13.4 / 56.2 | 58.5 [53.8, 62.7] [51.0, 67.9] | +0.144 | 13.5 / 57.4 | +1.8 [-1.4, 4.8] |
| M6t | 60.0 [55.4, 64.1] [53.9, 67.6] | +0.156 | 13.5 / 55.3 | 58.8 [54.0, 62.7] [50.5, 68.0] | +0.144 | 14.3 / 60.0 | -1.2 [-4.8, 2.0] |


**fixture-shifted tasks (25)**: 2500 episodes, 439 failures, 1250 initial states.

| model | a: AUROC [init] [task] | a: Spearman | a: gate 10 % succ. refused / fail time | b: AUROC [init] [task] | b: Spearman | b: gate 10 % succ. refused / fail time | b - a [init] |
|---|---|---|---|---|---|---|---|
| M0 | 50.0 [50.0, 50.0] [50.0, 50.0] | - | 5.9 / 40.0 | 50.0 [50.0, 50.0] [50.0, 50.0] | - | 5.4 / 38.6 | +0.0 [0.0, 0.0] |
| M1 | 58.0 [54.7, 61.3] [53.9, 61.7] | +0.123 | 5.7 / 36.1 | 54.5 [51.4, 57.4] [50.3, 58.7] | +0.060 | 6.4 / 40.6 | -3.5 [-6.0, -1.0] |
| M1+plan | 59.3 [56.1, 62.4] [55.3, 63.3] | +0.146 | 6.1 / 40.6 | 59.5 [56.0, 62.7] [55.0, 63.7] | +0.141 | 5.8 / 40.6 | +0.2 [-2.0, 2.6] |
| M2 | 59.6 [55.7, 63.5] [53.7, 65.2] | +0.116 | 9.2 / 44.5 | 59.5 [56.0, 63.4] [53.4, 65.5] | +0.103 | 8.5 / 44.1 | -0.1 [-2.5, 2.5] |
| M2+plan | 62.4 [58.6, 66.1] [57.2, 67.4] | +0.170 | 8.4 / 46.7 | 61.7 [58.2, 65.3] [56.4, 67.0] | +0.146 | 7.9 / 47.5 | -0.7 [-2.9, 1.7] |
| M3 | 61.3 [57.4, 65.1] [55.8, 66.4] | +0.142 | 8.2 / 44.6 | 60.6 [57.2, 64.4] [55.0, 65.8] | +0.118 | 8.2 / 45.3 | -0.6 [-2.8, 1.8] |
| M3+plan | 63.7 [60.1, 67.4] [58.7, 68.3] | +0.186 | 8.5 / 47.4 | 64.7 [61.2, 68.1] [59.7, 69.2] | +0.188 | 7.8 / 46.6 | +1.0 [-1.3, 3.3] |
| M4w | 57.3 [53.5, 60.7] [53.2, 61.6] | +0.101 | 7.8 / 42.4 | 55.8 [52.5, 59.4] [51.4, 60.4] | +0.075 | 7.8 / 42.5 | -1.4 [-3.8, 1.0] |
| M4w+plan | 59.8 [56.0, 63.3] [55.1, 64.7] | +0.142 | 7.8 / 47.1 | 61.6 [57.9, 64.9] [56.5, 66.6] | +0.157 | 7.7 / 47.2 | +1.8 [-0.9, 4.2] |
| M4p | 49.4 [46.2, 53.2] [46.7, 52.6] | -0.014 | 9.9 / 28.5 | 50.7 [47.0, 54.0] [46.4, 55.1] | +0.028 | 8.4 / 38.2 | +1.3 [-2.0, 4.3] |
| M4p+plan | 53.1 [49.2, 56.8] [48.2, 58.3] | +0.020 | 9.5 / 29.8 | 54.0 [50.2, 57.6] [49.2, 59.1] | +0.044 | 7.8 / 37.3 | +0.9 [-1.6, 3.3] |
| M5 | 55.7 [52.2, 59.0] [51.4, 59.7] | +0.067 | 7.1 / 41.7 | 55.7 [52.1, 59.0] [51.5, 60.0] | +0.065 | 6.8 / 42.7 | +0.0 [-2.4, 2.4] |
| M5-plan | 53.0 [49.8, 56.1] [50.2, 56.9] | +0.044 | 7.1 / 37.7 | 52.8 [49.8, 55.8] [48.8, 57.7] | +0.033 | 6.4 / 41.5 | -0.2 [-2.7, 2.4] |
| M6 | 60.3 [56.6, 63.9] [55.4, 64.7] | +0.131 | 8.5 / 44.4 | 59.3 [56.1, 62.8] [54.3, 63.9] | +0.094 | 8.2 / 44.5 | -1.0 [-3.4, 1.6] |
| M6t | 62.9 [59.4, 66.5] [58.2, 67.2] | +0.176 | 8.5 / 46.7 | 63.0 [59.7, 66.3] [58.5, 67.4] | +0.158 | 8.0 / 46.2 | +0.1 [-2.1, 2.6] |


Per suite (same-task AUROC [init]):

| suite | fail/eps | M2 a | M2 b | M6 a | M6 b |
|---|---|---|---|---|---|
| libero_10 | 312/1000 | 54.8 [49.9, 59.3] | 53.7 [48.9, 58.3] | 53.9 [49.8, 58.1] | 54.3 [49.8, 58.6] |
| libero_spatial | 214/1000 | 61.9 [55.7, 68.3] | 60.5 [54.5, 66.8] | 62.1 [56.1, 68.3] | 60.2 [55.0, 65.9] |
| libero_goal | 126/1000 | 62.3 [56.2, 67.6] | 65.4 [59.2, 71.4] | 61.8 [56.0, 67.4] | 62.6 [57.1, 68.4] |
| libero_object | 70/1000 | 67.3 [59.8, 73.6] | 66.4 [58.4, 73.2] | 62.9 [55.9, 68.9] | 64.3 [56.8, 70.7] |


M6 family counts (c1): a {'M3': 20, 'M2': 3, 'M5': 1, 'M4w': 1}, b {'M2': 7, 'M5': 2, 'M3': 15, 'M4w': 1}.

## 5. Sanity checks

- M0 (task rate) same-task AUROC = 50.0 exactly in every setting / subset / signal (asserted in pre_eval.py): main 50.0000, 50.0000; c1 50.0000, 50.0000.
- Labels shuffled between initial states inside task (main): SH_M2 a 49.7 [47.2, 52.1]; SH_M4w a 49.8 [47.4, 52.2]; SH_M5-plan a 48.6 [46.0, 51.3]; SH_M2 b 51.5 [49.0, 53.9]; SH_M4w b 50.8 [48.0, 53.2]; SH_M5-plan b 49.6 [46.8, 52.2] -> all within 50 +- 3: True.
- Labels shuffled between initial states inside task (c1): SH_M2 a 50.1 [48.3, 52.0]; SH_M4w a 49.3 [47.5, 51.2]; SH_M5-plan a 50.5 [48.3, 52.5]; SH_M2 b 49.6 [47.7, 51.4]; SH_M4w b 49.2 [47.5, 51.0]; SH_M5-plan b 49.9 [47.9, 51.9] -> all within 50 +- 3: True.
- No test initial state in training or in the inner CV: asserted in pre_models.py for every outer fold, signal and fold seed (all runs completed).
- Exact replicates (2750 replicate pairs, each vs the first replicate of its initial state; 1000 initial states with >= 2, LIBERO-10 + exact-twin campaign-1 tasks): not identical pose 0, hidden 1 (asserted); F-plan identical in 0 pairs (asserted 0), smallest max-abs difference 0.0170.
- **F-hidden NOT identical in 1 replicate pair(s)**: nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it|seed2|init23 vs nom_long/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it|seed0|init23: 2211 of 2880 dims differ, L2 0.230 = 3.2 % of the task's median distance between an initial state and its nearest other initial state (7.24); object poses, fixtures, proprio and the simulator init state are identical (scene check of results/rep passed), so the first forward pass itself differed slightly (GPU non-determinism?). Accepted (rare, tiny); each episode keeps its own vector.
- Models without F-plan give within-init AUROC exactly 50 in the main setting (asserted for F-pose models; F-hidden models: a|M4p 50.0, a|M4w 50.0, a|M5-plan 50.0, a|SH_M4w 50.0, a|SH_M5-plan 50.0, b|M4p 50.0, b|M4w 50.0, b|M5-plan 50.0, b|SH_M4w 50.0, b|SH_M5-plan 50.0, affected only by the pair above; scores rounded to 1e-10 because identical rows can differ by ~1e-16 after BLAS).
- Stored model XML: fixture body positions equal fixture_pos (max |diff| 5.0e-07 m), so static region sites taken from the XML follow the actual fixture placement.
- Frame of the planned displacement: cosine between the summed xyz of the executed 10 actions and the actual gripper displacement after 10 steps: median 0.988, 10th percentile 0.960 (diagnostic only; action axes = world axes, so p_cos_tgt is meaningful).

## 6. Features: what was built and what not

**F-pose (per task, models M1-M3):** for every movable object xyz + heading (sin, cos of the body x axis in the table plane) + tilt (z of the body z axis) at the first policy step; every fixture xyz + heading; gripper start = proprio state of the first call (xyz, rotation matrix from the axis-angle, 2 finger positions); plus the generic features defined for the task. Constant columns dropped per training fold. Object poses are read from obj_pos_f32[0] / obj_quat[0] (recorded after the first env step), which are identical in all exact replicates although their first actions differ, i.e. the first action does not move the objects - they are the initial scene.

**Generic (task-independent) features, from the goal predicates `meta_json['goal']` and names only:** targets = objects moved by 'in'/'on' predicates (articulation-only tasks: the articulated fixture). g_d_grip_tgt_mean/min (3-D gripper-start -> target), g_dxy_grip_tgt_mean, g_dz_grip_tgt_mean (height above target), g_dxy_tgt_goal_mean/max and g_d3_tgt_goal_mean (target -> goal reference), g_dxy_grip_goal_mean, g_dxy_tgt_nn_mean/min (target -> nearest other movable object), g_n10_tgt_mean (other objects within 10 cm), g_dxy_tgt_nnfix_mean (target -> nearest fixture), g_dxy_tgt_pair (distance between two targets), g_tgt_hsin/hcos/tilt (orientation of the first target).

Goal reference resolution (from names; no simulator): object name -> object position; '<object>_..._region' (basket contain region) -> the object's centre (proxy); region site with a joint-free parent chain -> its static world position composed from the stored XML (stove cook region, microwave heating region, caddy back compartment, cabinet top side, wine-rack top, table regions such as 'living_room_table_plate_right_region', 'main_table_stove_front_region'); region inside a jointed part (drawers of white_cabinet_1 / wooden_cabinet_1) -> fixture body position (proxy; the drawer's slide state is not used). Per task:

| suite | task | goal predicates -> reference | generic features undefined |
|---|---|---|---|
| nom_long | KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | turnon flat_stove_1 -> fixture; on flat_stove_1_cook_region -> site_static | dxy_tgt_pair |
| nom_long | KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_th | close white_cabinet_1_bottom_region -> fixture_proxy; in white_cabinet_1_bottom_region -> fixture_proxy | dxy_tgt_pair |
| nom_long | KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave | in microwave_1_heating_region -> site_static; close microwave_1 -> fixture | dxy_tgt_pair |
| nom_long | KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | on flat_stove_1_cook_region -> site_static; on flat_stove_1_cook_region -> site_static; turnon flat_stove_1 -> fixture | - |
| nom_long | LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_and_the_cream_ | in basket_1_contain_region -> object_region_proxy; in basket_1_contain_region -> object_region_proxy | dxy_tgt_nnfix_mean |
| nom_long | LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato | in basket_1_contain_region -> object_region_proxy; in basket_1_contain_region -> object_region_proxy | dxy_tgt_nnfix_mean |
| nom_long | LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_but | in basket_1_contain_region -> object_region_proxy; in basket_1_contain_region -> object_region_proxy | dxy_tgt_nnfix_mean |
| nom_long | LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_p | on plate_1 -> object; on plate_2 -> object | dxy_tgt_nnfix_mean |
| nom_long | LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_th | on plate_1 -> object; on living_room_table_plate_right_region -> site_static | dxy_tgt_nnfix_mean |
| nom_long | STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compa | in desk_caddy_1_back_contain_region -> site_static | dxy_tgt_pair |
| nom_goal | open_the_middle_drawer_of_the_cabinet | open wooden_cabinet_1_middle_region -> fixture_proxy | dxy_tgt_goal_mean, dxy_tgt_goal_max, d3_tgt_goal_mean, dxy_grip_goal_mean, dxy_tgt_pair, tgt_hsin, tgt_hcos, tgt_tilt |
| nom_goal | open_the_top_drawer_and_put_the_bowl_inside | in wooden_cabinet_1_top_region -> fixture_proxy | dxy_tgt_pair |
| nom_goal | push_the_plate_to_the_front_of_the_stove | on main_table_stove_front_region -> site_static | dxy_tgt_pair |
| nom_goal | put_the_bowl_on_the_plate | on plate_1 -> object | dxy_tgt_pair |
| nom_goal | put_the_bowl_on_the_stove | on flat_stove_1_cook_region -> site_static | dxy_tgt_pair |
| nom_goal | put_the_bowl_on_top_of_the_cabinet | on wooden_cabinet_1_top_side -> site_static | dxy_tgt_pair |
| nom_goal | put_the_cream_cheese_in_the_bowl | on akita_black_bowl_1 -> object | dxy_tgt_pair |
| nom_goal | put_the_wine_bottle_on_the_rack | on wine_rack_1_top_region -> site_static | dxy_tgt_pair |
| nom_goal | put_the_wine_bottle_on_top_of_the_cabinet | on wooden_cabinet_1_top_side -> site_static | dxy_tgt_pair |
| nom_goal | turn_on_the_stove | turnon flat_stove_1 -> fixture | dxy_tgt_goal_mean, dxy_tgt_goal_max, d3_tgt_goal_mean, dxy_grip_goal_mean, dxy_tgt_pair, tgt_hsin, tgt_hcos, tgt_tilt |
| nom_object | pick_up_the_alphabet_soup_and_place_it_in_the_basket | in basket_1_contain_region -> object_region_proxy | dxy_tgt_nnfix_mean, dxy_tgt_pair |
| nom_object | pick_up_the_bbq_sauce_and_place_it_in_the_basket | in basket_1_contain_region -> object_region_proxy | dxy_tgt_nnfix_mean, dxy_tgt_pair |
| nom_object | pick_up_the_butter_and_place_it_in_the_basket | in basket_1_contain_region -> object_region_proxy | dxy_tgt_nnfix_mean, dxy_tgt_pair |
| nom_object | pick_up_the_chocolate_pudding_and_place_it_in_the_basket | in basket_1_contain_region -> object_region_proxy | dxy_tgt_nnfix_mean, dxy_tgt_pair |
| nom_object | pick_up_the_cream_cheese_and_place_it_in_the_basket | in basket_1_contain_region -> object_region_proxy | dxy_tgt_nnfix_mean, dxy_tgt_pair |
| nom_object | pick_up_the_ketchup_and_place_it_in_the_basket | in basket_1_contain_region -> object_region_proxy | dxy_tgt_nnfix_mean, dxy_tgt_pair |
| nom_object | pick_up_the_milk_and_place_it_in_the_basket | in basket_1_contain_region -> object_region_proxy | dxy_tgt_nnfix_mean, dxy_tgt_pair |
| nom_object | pick_up_the_orange_juice_and_place_it_in_the_basket | in basket_1_contain_region -> object_region_proxy | dxy_tgt_nnfix_mean, dxy_tgt_pair |
| nom_object | pick_up_the_salad_dressing_and_place_it_in_the_basket | in basket_1_contain_region -> object_region_proxy | dxy_tgt_nnfix_mean, dxy_tgt_pair |
| nom_object | pick_up_the_tomato_sauce_and_place_it_in_the_basket | in basket_1_contain_region -> object_region_proxy | dxy_tgt_nnfix_mean, dxy_tgt_pair |
| nom_spatial | pick_up_the_black_bowl_between_the_plate_and_the_ramekin_and | on plate_1 -> object | dxy_tgt_pair |
| nom_spatial | pick_up_the_black_bowl_from_table_center_and_place_it_on_the | on plate_1 -> object | dxy_tgt_pair |
| nom_spatial | pick_up_the_black_bowl_in_the_top_drawer_of_the_wooden_cabin | on plate_1 -> object | dxy_tgt_pair |
| nom_spatial | pick_up_the_black_bowl_next_to_the_cookie_box_and_place_it_o | on plate_1 -> object | dxy_tgt_pair |
| nom_spatial | pick_up_the_black_bowl_next_to_the_plate_and_place_it_on_the | on plate_1 -> object | dxy_tgt_pair |
| nom_spatial | pick_up_the_black_bowl_next_to_the_ramekin_and_place_it_on_t | on plate_1 -> object | dxy_tgt_pair |
| nom_spatial | pick_up_the_black_bowl_on_the_cookie_box_and_place_it_on_the | on plate_1 -> object | dxy_tgt_pair |
| nom_spatial | pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_pl | on plate_1 -> object | dxy_tgt_pair |
| nom_spatial | pick_up_the_black_bowl_on_the_stove_and_place_it_on_the_plat | on plate_1 -> object | dxy_tgt_pair |
| nom_spatial | pick_up_the_black_bowl_on_the_wooden_cabinet_and_place_it_on | on plate_1 -> object | dxy_tgt_pair |


**F-hidden:** emb[0, 0, :3] = pooled prefix vectors [agent view, wrist, language] of row 0 (requested instruction) of the FIRST call, 2880-d (the vector behind hs0_logreg); PCA fitted on the training initial states only (within task for M4w; within-task z-score + pooled PCA for M4p / M5).

**F-plan (episode's own noise seed; first call `chunks_env[0]`, rows: 0 executed, 1 empty instruction, 2-5 more noise samples):** p_samp_var (+ _pos, _rot, _grip: variance over the 5 requested-instruction samples, mean over 50 x 7), p_instr_gap (MSE executed vs empty-instruction chunk) and p_instr_gap_mean (sample mean vs empty), p_disp10 / p_disp50 (norm of the summed xyz of the first 10 / all 50 actions), p_dir_x/y/z (direction of the 50-step displacement), p_cos_tgt (cosine of that direction with gripper -> target), p_dir_agree (length of the mean unit direction over the 5 samples), p_rot50, p_acm10 (RMS of the executed 10 actions), gripper pattern of the executed chunk: p_grip_close_frac, p_grip_first_close, p_grip_switches, p_grip_close_any_S (share of samples that command a close within the chunk).

**Not built (and why):** (1) goal-region extents / containment geometry (site sizes exist in the XML but inside/on tests need the simulator's predicate code); (2) drawer / door / knob joint states at the start (in sim_state qpos, but the qpos -> joint map needs the compiled model; only the fixture body position is used); (3) object size, shape, graspable-part pose (handles) - meshes only, no generic definition from names; (4) distances to the goal for the articulation-only goal tasks ('open the middle drawer', 'turn on the stove'): no moved object, so target -> goal and orientation features are undefined there (listed above); (5) for the basket-contain-region and drawer-region references only proxies (object centre / fixture body origin), not the region itself; (6) contact / support relations at the start (e.g. bowl on the cookie box) - not stored as predicates; objects' heights partly encode them.

## 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds)

| model | signal | configuration x count (main) |
|---|---|---|
| M1 | a | {"k": 10} x17; {"k": 3} x4; {"k": 20} x3; {"k": 5} x1 |
| M2 | a | {"C": 0.1} x10; {"C": 10.0} x7; {"C": 1.0} x4; {"C": 0.01} x4 |
| M3 | a | {"alpha": 0.1, "g": 0.3} x7; {"alpha": 1.0, "g": 1.0} x5; {"alpha": 1.0, "g": 0.3} x5; {"alpha": 0.1, "g": 1.0} x3; {"alpha": 10.0, "g": 1.0} x2; {"alpha": 10.0, "g": 0.3} x1; {"alpha": 10.0, "g": 3.0} x1; {"alpha": 0.1, "g": 3.0} x1 |
| M4w | a | {"C": 0.01, "d": 20} x8; {"C": 0.1, "d": 20} x6; {"C": 1.0, "d": 20} x6; {"C": 0.01, "d": 5} x3; {"C": 0.01, "d": 2} x1; {"C": 0.1, "d": 10} x1 |
| M4p | a | {"C": 1.0, "d": 10} x6; {"C": 0.01, "d": 20} x4; {"C": 0.01, "d": 50} x4; {"C": 0.01, "d": 10} x4; {"C": 0.1, "d": 50} x3; {"C": 1.0, "d": 50} x2; {"C": 1.0, "d": 5} x1; {"C": 1.0, "d": 20} x1 |
| M5 | a | {"d": 10, "depth": 2, "iters": 300} x9; {"d": 10, "depth": 3, "iters": 300} x6; {"d": 10, "depth": 3, "iters": 100} x3; {"d": 10, "depth": 2, "iters": 100} x3; {"d": 5, "depth": 3, "iters": 100} x1; {"d": 5, "depth": 2, "iters": 300} x1; {"d": 5, "depth": 2, "iters": 100} x1; {"d": 5, "depth": 3, "iters": 300} x1 |
| M1 | b | {"k": 10} x16; {"k": 3} x4; {"k": 5} x3; {"k": 20} x2 |
| M2 | b | {"C": 0.01} x16; {"C": 0.1} x3; {"C": 10.0} x3; {"C": 1.0} x3 |
| M3 | b | {"alpha": 10.0, "g": 1.0} x7; {"alpha": 1.0, "g": 1.0} x7; {"alpha": 10.0, "g": 0.3} x5; {"alpha": 1.0, "g": 0.3} x2; {"alpha": 0.1, "g": 0.3} x2; {"alpha": 10.0, "g": 3.0} x1; {"alpha": 1.0, "g": 3.0} x1 |
| M4w | b | {"C": 0.01, "d": 20} x6; {"C": 0.1, "d": 20} x3; {"C": 0.01, "d": 5} x3; {"C": 0.1, "d": 10} x3; {"C": 0.01, "d": 10} x2; {"C": 0.01, "d": 2} x2; {"C": 1.0, "d": 20} x2; {"C": 1.0, "d": 5} x1; {"C": 0.1, "d": 2} x1; {"C": 1.0, "d": 10} x1; {"C": 0.1, "d": 5} x1 |
| M4p | b | {"C": 0.01, "d": 10} x6; {"C": 0.1, "d": 5} x3; {"C": 1.0, "d": 50} x3; {"C": 0.01, "d": 20} x3; {"C": 0.1, "d": 20} x2; {"C": 0.01, "d": 50} x2; {"C": 1.0, "d": 10} x2; {"C": 1.0, "d": 5} x1; {"C": 0.1, "d": 10} x1; {"C": 0.1, "d": 50} x1; {"C": 0.01, "d": 5} x1 |
| M5 | b | {"d": 10, "depth": 3, "iters": 300} x6; {"d": 10, "depth": 2, "iters": 100} x5; {"d": 10, "depth": 3, "iters": 100} x5; {"d": 5, "depth": 3, "iters": 300} x4; {"d": 5, "depth": 2, "iters": 300} x2; {"d": 10, "depth": 2, "iters": 300} x2; {"d": 5, "depth": 3, "iters": 100} x1 |


## Files

- Code: scripts/pre_common.py, pre_features.py, pre_models.py, pre_eval.py, pre_summary.py; driver scripts/pre_pipeline.sh (logs/pre/).
- results/pre/episodes.csv, features.npz, feature_names.json, feature_checks.json; results/pre/{main,c1}/preds_seed{0-4}.npz/.json (test scores, thresholds, configurations), metrics.csv, diffs.csv, gate.csv, per_task.csv, eval_meta.json.
- Rerun: `bash scripts/pre_pipeline.sh` (refreshes results/rep first; PRE_SKIP_REP=1 skips that).
