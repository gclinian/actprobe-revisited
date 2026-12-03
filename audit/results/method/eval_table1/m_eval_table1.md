# Table-1 protocol: frozen stack_shrunk on the released partitions (test partitions)

Commit **588480b**. `scripts/m_eval_table1.py` (protocol in its docstring). Values x100. Paper metric = the release's official score() (pooled AUROC, window q .25 of the test partition's longest episode per task), mean over the three runs; same-task AUROC pooled over the runs by pairs. Δ: [episodes] [tasks] 95 % bootstrap; published: difference of means only.

## Per cell

| cell | metric | stack_shrunk (seeds) | ActProbe retrained (J1) | published | STAC-Single | lookup | Δ retrained [ep] [task] | Δ published |
|---|---|---|---|---|---|---|---|---|
| pi0 seen | paper (composed) | 80.8 (81.0, 80.8, 80.8) | 79.7 | 80.1 | 64.6 | 78.1 | +1.1 [-1.2, +3.8] [-2.3, +5.2] | +0.7 |
| pi0 seen | paper (evidence) | 66.0 (67.1, 65.4, 65.6) | 79.7 |  | 64.6 | 78.1 | -13.7 [-20.6, -6.7] [-26.2, -0.1] |  |
| pi0 seen | same-task q .25 | 58.9 (59.4, 58.6, 58.6) | 62.9 |  | 58.6 | 50.0 | -4.0 [-16.7, +8.2] [-14.3, +9.5] |  |
| pi0 seen | same-task q .50 | 80.1 (80.1, 80.1, 80.1) | 70.5 |  | 80.1 | 50.0 | +9.6 [-2.5, +24.0] [+0.2, +25.4] |  |
| pi0 unseen | paper (composed) | 70.6 (71.9, 70.3, 69.5) | 71.0 | 71.4 | 65.0 | 50.0 | -0.4 [-4.9, +4.4] [-9.0, +12.5] | -0.8 |
| pi0 unseen | paper (evidence) | 53.3 (55.7, 53.4, 50.9) | 71.0 |  | 65.0 | 50.0 | -17.7 [-26.0, -9.0] [-33.8, +13.6] |  |
| pi0 unseen | same-task q .25 | 57.8 (61.3, 58.1, 54.0) | 57.6 |  | 69.0 | 50.0 | +0.2 [-9.0, +9.5] [-8.7, +23.0] |  |
| pi0 unseen | same-task q .50 | 67.8 (68.0, 67.3, 68.2) | 62.7 |  | 73.8 | 50.0 | +5.1 [-3.4, +15.2] [-0.6, +14.2] |  |
| OpenVLA seen | paper (composed) | 78.8 (78.2, 79.0, 79.4) | 75.3 | 76.3 | 49.4 | 65.3 | +3.6 [-0.3, +7.8] [-2.2, +9.8] | +2.5 |
| OpenVLA seen | paper (evidence) | 74.1 (73.6, 73.9, 75.0) | 75.3 |  | 49.4 | 65.3 | -1.1 [-8.3, +6.6] [-11.4, +9.8] |  |
| OpenVLA seen | same-task q .25 | 74.4 (72.9, 73.5, 76.7) | 70.5 |  | 55.4 | 50.0 | +3.9 [-5.0, +13.5] [-11.7, +21.3] |  |
| OpenVLA seen | same-task q .50 | 80.2 (79.7, 78.5, 82.5) | 75.7 |  | 39.7 | 50.0 | +4.5 [-5.8, +14.3] [-0.4, +10.6] |  |
| OpenVLA unseen | paper (composed) | 79.0 (77.0, 79.9, 80.1) | 74.9 | 73.8 | 61.9 | 50.0 | +4.1 [-1.0, +9.3] [-8.6, +17.5] | +5.2 |
| OpenVLA unseen | paper (evidence) | 76.5 (74.2, 77.4, 78.0) | 74.9 |  | 61.9 | 50.0 | +1.7 [-4.1, +7.3] [-8.6, +17.1] |  |
| OpenVLA unseen | same-task q .25 | 75.5 (73.6, 76.6, 76.5) | 67.5 |  | 62.6 | 50.0 | +8.1 [+1.3, +14.5] [-9.5, +23.5] |  |
| OpenVLA unseen | same-task q .50 | 76.4 (74.2, 78.3, 76.6) | 74.8 |  | 58.5 | 50.0 | +1.6 [-5.5, +8.5] [-17.2, +13.1] |  |
| GR00T seen | paper (composed) | 83.6 (83.6, 83.7, 83.6) | 81.9 | 77.4 | 73.6 | 78.9 | +1.7 [+0.9, +2.5] [+0.5, +3.4] | +6.2 |
| GR00T seen | paper (evidence) | 77.1 (77.0, 77.3, 77.0) | 81.9 |  | 73.6 | 78.9 | -4.8 [-7.0, -2.7] [-8.1, -0.5] |  |
| GR00T seen | same-task q .25 | 70.7 (70.1, 70.8, 71.2) | 63.7 |  | 64.9 | 50.0 | +6.9 [+4.1, +9.9] [+1.1, +11.6] |  |
| GR00T seen | same-task q .50 | 72.5 (72.8, 73.1, 71.7) | 67.0 |  | 64.3 | 50.0 | +5.5 [+0.8, +9.8] [-6.3, +12.4] |  |
| GR00T unseen | paper (composed) | 71.8 (71.4, 71.9, 72.1) | 63.4 | 76.3 | 73.8 | 50.0 | +8.4 [+6.9, +9.9] [-4.8, +26.7] | -4.5 |
| GR00T unseen | paper (evidence) | 75.0 (74.3, 75.1, 75.6) | 63.4 |  | 73.8 | 50.0 | +11.6 [+9.8, +13.3] [-2.4, +29.1] |  |
| GR00T unseen | same-task q .25 | 66.6 (65.9, 66.1, 67.9) | 62.7 |  | 62.6 | 50.0 | +3.9 [+1.9, +5.9] [+0.1, +6.8] |  |
| GR00T unseen | same-task q .50 | 66.4 (66.5, 65.2, 67.5) | 63.6 |  | 62.3 | 50.0 | +2.8 [+0.1, +5.3] [-3.5, +9.5] |  |
| pi0.5-S seen | paper (composed) | 70.4 (70.4, 70.3, 70.4) | 69.0 | 70.0 | 62.9 | 68.2 | +1.4 [-1.5, +4.6] [-1.9, +4.5] | +0.4 |
| pi0.5-S seen | paper (evidence) | 62.7 (62.8, 62.4, 62.9) | 69.0 |  | 62.9 | 68.2 | -6.2 [-11.0, -1.5] [-13.1, -0.1] |  |
| pi0.5-S seen | same-task q .25 | 65.1 (65.3, 64.3, 65.5) | 61.9 |  | 65.0 | 50.0 | +3.2 [-3.5, +10.2] [-5.5, +12.8] |  |
| pi0.5-S seen | same-task q .50 | 73.1 (73.1, 74.0, 72.1) | 60.6 |  | 72.1 | 50.0 | +12.5 [-2.0, +26.5] [+3.8, +20.9] |  |
| pi0.5-S unseen | paper (composed) | 72.1 (72.1, 72.2, 72.1) | 74.2 | 73.8 | 69.1 | 50.0 | -2.1 [-6.6, +2.7] [-15.4, +6.8] | -1.7 |
| pi0.5-S unseen | paper (evidence) | 69.0 (69.0, 69.1, 69.0) | 74.2 |  | 69.1 | 50.0 | -5.2 [-10.7, +0.4] [-21.6, +6.8] |  |
| pi0.5-S unseen | same-task q .25 | 74.1 (73.8, 74.4, 74.0) | 69.1 |  | 74.3 | 50.0 | +5.0 [+1.0, +9.2] [-1.9, +11.8] |  |
| pi0.5-S unseen | same-task q .50 | 80.3 (80.1, 80.4, 80.4) | 76.2 |  | 80.4 | 50.0 | +4.0 [-6.9, +14.6] [-10.5, +17.0] |  |
| pi0.5-L seen | paper (composed) | 81.9 (81.4, 82.1, 82.1) | 82.9 | 82.7 | 81.0 | 69.4 | -1.0 [-4.3, +2.0] [-7.7, +2.5] | -0.8 |
| pi0.5-L seen | paper (evidence) | 80.1 (80.4, 79.2, 80.6) | 82.9 |  | 81.0 | 69.4 | -2.8 [-9.4, +3.6] [-12.4, +5.8] |  |
| pi0.5-L seen | same-task q .25 | 77.4 (77.1, 77.4, 77.8) | 81.7 |  | 78.5 | 50.0 | -4.3 [-12.6, +2.6] [-11.0, +6.2] |  |
| pi0.5-L seen | same-task q .50 | 85.7 (85.7, 85.7, 85.7) | 85.7 |  | 85.7 | 50.0 | +0.0 [-25.0, +20.4] [-20.0, +11.1] |  |

## Means over the cells

| metric | stack_shrunk | ActProbe retrained | published (paper metric) | Δ retrained [ep] [task] | Δ published | cells ahead of retrained | cells ahead of published |
|---|---|---|---|---|---|---|---|
| paper (composed) | 76.6 | 74.7 | 75.8 | +1.9 [+0.7, +3.1] [-1.0, +5.0] | +0.8 | 6 of 9 | 5 of 9 |
| paper (evidence) | 70.4 | 74.7 |  | -4.3 [-6.1, -2.2] [-7.7, +1.5] |  | 2 of 9 |  |
| same-task q .25 | 68.9 | 66.4 |  | +2.5 [-0.0, +5.0] [-0.9, +6.7] |  | 7 of 9 |  |
| same-task q .50 | 75.8 | 70.8 |  | +5.1 [+1.2, +9.0] [+1.2, +8.5] |  | 8 of 9 |  |

## Alarms at alpha = 0.15: per-task false-alarm sd / worst task (global threshold from the validation successes)

| cell | stack_shrunk | ActProbe | STAC-Single |
|---|---|---|---|
| pi0 seen | 12.1 / 31.1 | 32.8 / 100.0 | 11.4 / 26.7 |
| pi0 unseen | 15.5 / 36.7 | 34.6 / 69.4 | 23.6 / 50.0 |
| OpenVLA seen | 7.9 / 23.3 | 30.9 / 100.0 | 12.8 / 33.3 |
| OpenVLA unseen | 9.5 / 25.8 | 6.3 / 16.7 | 12.9 / 36.7 |
| GR00T seen | 13.7 / 49.4 | 37.3 / 100.0 | 22.3 / 72.2 |
| GR00T unseen | 22.3 / 83.8 | 39.5 / 100.0 | 19.8 / 63.6 |
| pi0.5-S seen | 18.7 / 71.4 | 28.6 / 100.0 | 18.7 / 71.4 |
| pi0.5-S unseen | 23.6 / 75.6 | 30.6 / 100.0 | 23.4 / 75.6 |
| pi0.5-L seen | 11.9 / 31.5 | 22.1 / 50.0 | 10.9 / 22.2 |
| seen mean | 12.9 | 30.3 | 15.2 |

## Q40 laid out as numbers (the lead writes the verdict)

(a) composed paper metric, mean of the nine cells − retrained ActProbe: +1.9 [task -1.0, +5.0] (registered +2 to +5, task interval excluding 0)
(b) against the published numbers: +0.8 on the nine-cell mean; ahead in 5 of 9 cells; GR00T unseen -4.5 (registered 0 to +4, >= 6 of 9 ahead, behind on GR00T unseen)
(c) same-task q .25, mean of nine − retrained ActProbe: +2.5 [task -0.9, +6.7]; ahead in 7 of 9 cells (registered +3 to +8, >= 8 of 9)
(d) per-task false-alarm sd at alpha 0.15, seen cells: stack_shrunk 12.9 vs ActProbe 30.3 (ratio 0.42; registered <= 0.5)

