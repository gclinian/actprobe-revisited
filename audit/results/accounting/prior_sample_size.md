How many past rollouts per task does the task prior need? (lead's check, round 3)

Seen protocol of experiment C. For every fold: labels of all episodes come from the test-episode lists of the five
seen folds (every episode appears once); the prior for a task is estimated from n episodes drawn without
replacement from the task's TRAIN+VAL episodes of that fold (smoothed rate (k + 0.5) / (n + 1); if a task has fewer
than n, all of them), then the pooled AUROC of that per-task constant is computed on the fold's test episodes with
the paper's pair definition (all failure-success pairs of a fold, ties 0.5), summed over folds. 200 random draws.
Output: results/accounting/prior_sample_size.md

| Setting | episodes per task (median) | n = 1 | n = 2 | n = 3 | n = 5 | n = 10 | n = 20 | n = all |
|---|---|---|---|---|---|---|---|---|
| pi0 + LIBERO | 50 | 67.1 ± 2.4 | 72.2 ± 2.2 | 75.0 ± 1.5 | 77.6 ± 1.3 | 80.5 ± 0.9 | 82.2 ± 0.4 | 83.5 |
| OpenVLA + LIBERO | 50 | 55.6 ± 1.9 | 58.6 ± 2.1 | 60.0 ± 2.1 | 62.5 ± 1.7 | 65.6 ± 1.0 | 67.9 ± 0.5 | 69.3 |
| GR00T + RoboCasa | 200 | 63.3 ± 2.0 | 68.5 ± 1.7 | 71.5 ± 1.4 | 74.5 ± 1.0 | 77.3 ± 0.5 | 78.8 ± 0.2 | 80.2 |
| pi0.5 + RoboCasa single-stage | 50 | 56.3 ± 1.6 | 60.0 ± 1.7 | 62.6 ± 1.7 | 66.1 ± 1.2 | 70.1 ± 0.9 | 73.1 ± 0.4 | 75.1 |
| pi0.5 + RoboCasa multi-stage | 50 | 58.8 ± 3.8 | 62.1 ± 3.5 | 64.7 ± 3.3 | 67.8 ± 2.3 | 70.7 ± 1.2 | 72.6 ± 0.6 | 73.2 |
