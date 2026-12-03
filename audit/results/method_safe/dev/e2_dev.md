# E2 development table: SAFE's TRAIN split only, cross-fitted inside it (no test rollout read)

scripts/e2_dev.py, 534 s. Out-of-fold scores of 3 inner folds per (seed, protocol); seen = (task, outcome)-stratified folds, unseen = task-disjoint folds; pairs inside one held-out fold. Values in %.

## Members: same-task still-running AUROC q .25 (selection metric), per cell

```
protocol       seen             unseen            
seed              0     1     2      0     1     2
member                                            
cons           60.5  52.8  55.9   61.8  50.3  56.2
gbt            52.3  55.9  61.4   64.2  61.1  57.9
hs_pca_gbt     59.3  59.9  55.9   56.6  57.6  49.8
pre_mahala     64.2  67.5  63.1   53.9  67.3  60.2
pre_safe_lstm  63.0  68.9  53.6   56.9  68.9  55.9
pre_safe_mlp   64.2  61.6  61.4   59.0  56.4  45.7
self           57.6  52.3  49.3   56.7  52.1  49.2
```

## Members: means over the 6 cells

```
               run_q25  run_q50  safecut
member                                  
cons              56.2     65.9     73.8
gbt               58.8     81.0     75.1
hs_pca_gbt        56.5     77.8     65.1
pre_mahala        62.7     75.1     78.9
pre_safe_lstm     61.2     82.4     79.7
pre_safe_mlp      58.1     69.3     66.2
self              52.9     73.6     72.9
```

HS candidates (mean run_q25): pre_safe_lstm 61.2, pre_safe_mlp 58.1, pre_mahala 62.7, hs_pca_gbt 56.5
Chosen hidden-state member (rule: highest mean run_q25 over 6 cells): pre_mahala

## Stacks fitted on the full train split: nested held-out same-task AUROC (q .25) by ridge penalty

| stack | seed | protocol | lambda chosen | held-out AUROC at chosen | at lambda 0 | at max lambda (= target only) | weights |
|---|---|---|---|---|---|---|---|
| stack_shrunk | s0 | seen | 10000 | 60.9 | 59.7 | 60.9 | 1.217, 0.002, 0.001 |
| stack_shrunk | s0 | unseen | 10 | 65.0 | 58.8 | 61.8 | 1.401, 0.662, 0.476 |
| stack_shrunk | s1 | seen | 100 | 58.2 | 57.6 | 53.7 | 1.348, 0.290, 0.089 |
| stack_shrunk | s1 | unseen | 10 | 63.3 | 60.7 | 52.5 | 1.319, 0.731, 0.374 |
| stack_shrunk | s2 | seen | 10000 | 63.4 | 59.5 | 63.4 | 0.381, 0.004, 0.001 |
| stack_shrunk | s2 | unseen | 1000 | 59.4 | 58.6 | 59.3 | 0.363, 0.028, 0.007 |
| hs_lstm | s0 | seen | 0 | 67.5 | 67.5 | 60.5 | 53.190, 0.000, 1.299, 1.122 |
| hs_lstm | s0 | unseen | 1000 | 67.2 | 57.8 | 62.2 | 1.352, 0.038, 0.013, 0.029 |
| hs_lstm | s1 | seen | 0 | 67.5 | 67.5 | 55.4 | 13.310, 0.855, 0.422, 1.039 |
| hs_lstm | s1 | unseen | 10 | 65.4 | 64.3 | 53.5 | 1.307, 0.588, 0.295, 0.668 |
| hs_lstm | s2 | seen | 0 | 61.4 | 61.4 | 57.2 | 58.035, 1.182, 0.000, 0.577 |
| hs_lstm | s2 | unseen | 10000 | 59.2 | 55.7 | 59.2 | 0.363, 0.003, 0.001, 0.003 |
| hs_mlp | s0 | seen | 0 | 71.6 | 71.6 | 60.9 | 61.718, 0.000, 2.202, 10.154 |
| hs_mlp | s0 | unseen | 100 | 66.1 | 63.9 | 61.9 | 1.361, 0.263, 0.100, 0.047 |
| hs_mlp | s1 | seen | 0 | 64.7 | 64.7 | 54.0 | 15.837, 0.965, 0.506, 5.813 |
| hs_mlp | s1 | unseen | 10 | 62.9 | 57.9 | 52.4 | 1.318, 0.728, 0.372, 0.149 |
| hs_mlp | s2 | seen | 0 | 64.4 | 64.4 | 63.1 | 84.989, 1.204, 0.069, 3.449 |
| hs_mlp | s2 | unseen | 1000 | 60.4 | 58.0 | 59.4 | 0.363, 0.028, 0.007, 0.002 |
| hs_mahala | s0 | seen | 0 | 60.9 | 60.9 | 60.5 | 55.094, 0.000, 0.800, 1.161 |
| hs_mahala | s0 | unseen | 10000 | 62.9 | 59.2 | 62.9 | 1.351, 0.004, 0.001, 0.001 |
| hs_mahala | s1 | seen | 100 | 65.8 | 65.0 | 54.8 | 1.347, 0.248, 0.078, 0.269 |
| hs_mahala | s1 | unseen | 10 | 65.1 | 62.5 | 52.9 | 1.313, 0.682, 0.340, 0.408 |
| hs_mahala | s2 | seen | 10000 | 66.7 | 62.4 | 66.7 | 0.381, 0.004, 0.001, 0.004 |
| hs_mahala | s2 | unseen | 10000 | 60.0 | 58.0 | 60.0 | 0.363, 0.003, 0.001, 0.002 |
| hs_pca | s0 | seen | 0 | 70.4 | 70.4 | 62.6 | 64.575, 0.000, 0.940, 1.035 |
| hs_pca | s0 | unseen | 100 | 66.3 | 59.9 | 61.2 | 1.360, 0.255, 0.098, 0.126 |
| hs_pca | s1 | seen | 100 | 63.8 | 63.3 | 54.5 | 1.347, 0.268, 0.080, 0.185 |
| hs_pca | s1 | unseen | 1000 | 59.9 | 59.3 | 52.3 | 1.277, 0.033, 0.012, 0.028 |
| hs_pca | s2 | seen | 10000 | 63.7 | 60.1 | 63.7 | 0.381, 0.004, 0.001, 0.003 |
| hs_pca | s2 | unseen | 10000 | 57.6 | 56.1 | 57.6 | 0.363, 0.003, 0.001, 0.002 |
| lstm_target | s0 | seen | 0 | 67.5 | 67.5 | 63.0 | 1.122, 53.192, 0.000, 1.300 |
| lstm_target | s0 | unseen | 10 | 60.4 | 57.8 | 56.9 | 0.890, 0.038, 0.610, 0.391 |
| lstm_target | s1 | seen | 1000 | 68.9 | 67.5 | 68.6 | 1.362, 0.001, 0.021, 0.008 |
| lstm_target | s1 | unseen | 100 | 69.4 | 64.3 | 69.0 | 1.181, 0.005, 0.150, 0.059 |
| lstm_target | s2 | seen | 0 | 61.4 | 61.4 | 53.6 | 0.577, 58.035, 1.182, 0.000 |
| lstm_target | s2 | unseen | 100 | 56.3 | 55.7 | 55.9 | 0.780, 0.006, 0.150, 0.038 |
