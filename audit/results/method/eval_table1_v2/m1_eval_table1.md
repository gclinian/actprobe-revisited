# Table-1 protocol: frozen levels_v2 on the released partitions — test partitions, one run (prediction Q44 (d), (e))

Commit **b020a26**. `scripts/m1_eval_table1.py` (protocol in its docstring). Values x100. levels_v2 fitted on train + validation of each partition (cross-fitting inside the union); v1 = stack_shrunk (results/method/eval_table1/, commit 588480b; fitted on train only), shown next to each number. Paper metric = the release's official score() (window q .25 of the test partition's longest episode per task), mean over the three runs; same-task AUROC pooled over the runs by pairs. Δ: [episodes] [tasks] 95 % bootstrap (2,000); published: difference of means only. Count of variants scored on the Table-1 partitions so far: one (v1) + levels_v2 = two.

## Per cell

| cell | metric | levels_v2 (seeds) | v1 | ActProbe retrained | published | STAC-Single | lookup | Δ retrained [ep] [task] (v1 Δ) | Δ published (v1) | Δ STAC [ep] [task] (v1 Δ) |
|---|---|---|---|---|---|---|---|---|---|---|
| pi0 seen | paper (composed) | 81.9 (82.1, 81.7, 82.0) | 80.8 | 79.7 | 80.1 | 64.6 | 78.1 | +2.2 [-0.4, +5.3] [-1.8, +7.1] (+1.1) | +1.8 (+0.7) | +17.3 [+10.8, +23.9] [+3.1, +30.5] (+16.2) |
| pi0 seen | paper (evidence) | 69.8 (70.0, 69.8, 69.7) | 66.0 | 79.7 |  | 64.6 | 78.1 | -9.9 [-17.9, -1.7] [-20.2, -0.4] (-13.7) |  | +5.2 [-1.1, +12.1] [-5.3, +14.8] (+1.4) |
| pi0 seen | same-task q .25 | 59.9 (60.4, 59.6, 59.6) | 58.9 | 62.9 |  | 58.6 | 50.0 | -3.0 [-16.9, +11.0] [-17.4, +15.3] (-4.0) |  | +1.3 [-9.2, +12.3] [-9.7, +20.1] (+0.3) |
| pi0 seen | same-task q .50 | 77.9 (78.1, 77.4, 78.1) | 80.1 | 70.5 |  | 80.1 | 50.0 | +7.3 [-7.0, +23.0] [-6.3, +24.6] (+9.6) |  | -2.3 [-13.0, +8.0] [-17.2, +12.2] (+0.0) |
| pi0 unseen | paper (composed) | 75.3 (75.2, 75.4, 75.2) | 70.6 | 71.0 | 71.4 | 65.0 | 50.0 | +4.3 [+0.7, +8.1] [-3.5, +15.9] (-0.4) | +3.9 (-0.8) | +10.3 [+5.5, +14.8] [-6.1, +23.8] (+5.6) |
| pi0 unseen | paper (evidence) | 65.7 (65.7, 65.5, 65.8) | 53.3 | 71.0 |  | 65.0 | 50.0 | -5.3 [-12.7, +2.7] [-22.2, +17.3] (-17.7) |  | +0.7 [-3.0, +4.6] [-5.7, +9.4] (-11.6) |
| pi0 unseen | same-task q .25 | 66.2 (65.9, 66.2, 66.4) | 57.8 | 57.6 |  | 69.0 | 50.0 | +8.6 [-0.6, +17.7] [+1.8, +40.2] (+0.2) |  | -2.8 [-7.3, +1.8] [-7.3, -0.2] (-11.2) |
| pi0 unseen | same-task q .50 | 73.2 (73.8, 72.4, 73.5) | 67.8 | 62.7 |  | 73.8 | 50.0 | +10.5 [+0.9, +22.3] [+6.4, +13.6] (+5.1) |  | -0.5 [-3.8, +2.7] [-17.9, +1.7] (-5.9) |
| OpenVLA seen | paper (composed) | 78.8 (79.4, 78.2, 78.7) | 78.8 | 75.3 | 76.3 | 49.4 | 65.3 | +3.5 [-0.1, +7.2] [-0.1, +7.6] (+3.6) | +2.5 (+2.5) | +29.4 [+20.8, +37.9] [+17.2, +38.0] (+29.5) |
| OpenVLA seen | paper (evidence) | 72.5 (72.2, 72.1, 73.1) | 74.1 | 75.3 |  | 49.4 | 65.3 | -2.8 [-10.4, +4.9] [-9.8, +6.6] (-1.1) |  | +23.1 [+14.4, +32.0] [+11.3, +33.8] (+24.8) |
| OpenVLA seen | same-task q .25 | 74.7 (74.2, 74.7, 75.2) | 74.4 | 70.5 |  | 55.4 | 50.0 | +4.2 [-4.3, +12.5] [-6.8, +17.2] (+3.9) |  | +19.3 [+7.2, +31.1] [+0.9, +38.7] (+18.9) |
| OpenVLA seen | same-task q .50 | 85.7 (86.2, 85.5, 85.5) | 80.2 | 75.7 |  | 39.7 | 50.0 | +10.1 [+1.0, +18.9] [+1.6, +17.1] (+4.5) |  | +46.1 [+31.6, +59.9] [+21.4, +61.8] (+40.5) |
| OpenVLA unseen | paper (composed) | 79.8 (79.8, 80.4, 79.1) | 79.0 | 74.9 | 73.8 | 61.9 | 50.0 | +4.9 [+0.6, +9.0] [+0.7, +15.6] (+4.1) | +6.0 (+5.2) | +17.8 [+11.5, +24.6] [+5.6, +22.3] (+17.1) |
| OpenVLA unseen | paper (evidence) | 76.7 (76.3, 77.6, 76.2) | 76.5 | 74.9 |  | 61.9 | 50.0 | +1.9 [-3.5, +6.9] [-2.5, +13.7] (+1.7) |  | +14.8 [+8.3, +21.6] [+2.9, +20.9] (+14.6) |
| OpenVLA unseen | same-task q .25 | 75.2 (74.7, 75.9, 75.0) | 75.5 | 67.5 |  | 62.6 | 50.0 | +7.7 [+1.5, +13.7] [-0.9, +18.3] (+8.1) |  | +12.6 [+5.5, +20.1] [-3.2, +32.2] (+13.0) |
| OpenVLA unseen | same-task q .50 | 81.1 (81.6, 81.5, 80.2) | 76.4 | 74.8 |  | 58.5 | 50.0 | +6.4 [+0.7, +12.2] [-1.1, +14.1] (+1.6) |  | +22.7 [+13.2, +32.2] [-8.4, +47.3] (+17.9) |
| GR00T seen | paper (composed) | 82.2 (82.2, 82.2, 82.3) | 83.6 | 81.9 | 77.4 | 73.6 | 78.9 | +0.3 [-0.4, +1.0] [-0.7, +1.3] (+1.7) | +4.8 (+6.2) | +8.6 [+6.5, +10.7] [+3.7, +13.0] (+10.0) |
| GR00T seen | paper (evidence) | 69.1 (69.5, 68.4, 69.5) | 77.1 | 81.9 |  | 73.6 | 78.9 | -12.8 [-15.1, -10.3] [-15.8, -8.6] (-4.8) |  | -4.4 [-6.4, -2.4] [-9.2, +0.3] (+3.5) |
| GR00T seen | same-task q .25 | 64.1 (64.1, 63.7, 64.5) | 70.7 | 63.7 |  | 64.9 | 50.0 | +0.4 [-2.4, +3.1] [-4.2, +4.7] (+6.9) |  | -0.8 [-3.1, +1.6] [-5.2, +3.8] (+5.7) |
| GR00T seen | same-task q .50 | 65.6 (64.5, 66.7, 65.6) | 72.5 | 67.0 |  | 64.3 | 50.0 | -1.4 [-5.8, +2.7] [-10.5, +5.5] (+5.5) |  | +1.3 [-2.0, +4.5] [-2.9, +9.5] (+8.3) |
| GR00T unseen | paper (composed) | 70.1 (70.3, 69.8, 70.2) | 71.8 | 63.4 | 76.3 | 73.8 | 50.0 | +6.7 [+5.2, +8.1] [-6.7, +22.5] (+8.4) | -6.2 (-4.5) | -3.7 [-5.2, -2.4] [-13.9, +5.9] (-2.0) |
| GR00T unseen | paper (evidence) | 70.0 (70.3, 69.8, 70.0) | 75.0 | 63.4 |  | 73.8 | 50.0 | +6.6 [+4.9, +8.3] [-6.5, +22.4] (+11.6) |  | -3.8 [-4.9, -2.7] [-7.2, +0.6] (+1.2) |
| GR00T unseen | same-task q .25 | 62.4 (62.8, 62.1, 62.3) | 66.6 | 62.7 |  | 62.6 | 50.0 | -0.3 [-2.3, +1.6] [-3.4, +2.6] (+3.9) |  | -0.2 [-1.9, +1.5] [-3.3, +2.7] (+4.0) |
| GR00T unseen | same-task q .50 | 66.7 (66.5, 67.0, 66.4) | 66.4 | 63.6 |  | 62.3 | 50.0 | +3.1 [+0.2, +5.8] [-0.1, +5.6] (+2.8) |  | +4.3 [+2.1, +6.4] [+0.4, +11.5] (+4.0) |
| pi0.5-S seen | paper (composed) | 71.5 (71.5, 71.5, 71.6) | 70.4 | 69.0 | 70.0 | 62.9 | 68.2 | +2.5 [-0.6, +5.7] [-0.7, +5.7] (+1.4) | +1.5 (+0.4) | +8.6 [+4.3, +12.7] [+2.5, +15.8] (+7.5) |
| pi0.5-S seen | paper (evidence) | 62.9 (62.8, 62.8, 62.9) | 62.7 | 69.0 |  | 62.9 | 68.2 | -6.1 [-11.6, -0.7] [-12.9, +0.5] (-6.2) |  | -0.0 [-4.3, +4.2] [-5.6, +5.2] (-0.1) |
| pi0.5-S seen | same-task q .25 | 63.3 (63.0, 63.7, 63.1) | 65.1 | 61.9 |  | 65.0 | 50.0 | +1.4 [-6.1, +8.6] [-5.4, +10.1] (+3.2) |  | -1.7 [-7.8, +4.4] [-10.8, +8.2] (+0.0) |
| pi0.5-S seen | same-task q .50 | 76.3 (76.0, 76.9, 76.0) | 73.1 | 60.6 |  | 72.1 | 50.0 | +15.7 [-2.2, +33.0] [-1.2, +30.6] (+12.5) |  | +4.2 [-7.3, +16.7] [-7.6, +22.1] (+1.0) |
| pi0.5-S unseen | paper (composed) | 70.8 (70.8, 71.1, 70.5) | 72.1 | 74.2 | 73.8 | 69.1 | 50.0 | -3.4 [-8.3, +2.0] [-19.4, +6.3] (-2.1) | -3.0 (-1.7) | +1.7 [-0.7, +4.4] [-4.6, +7.0] (+3.1) |
| pi0.5-S unseen | paper (evidence) | 69.0 (69.1, 69.0, 68.9) | 69.0 | 74.2 |  | 69.1 | 50.0 | -5.2 [-10.8, +0.6] [-23.3, +5.4] (-5.2) |  | -0.0 [-2.2, +1.9] [-6.1, +2.6] (-0.0) |
| pi0.5-S unseen | same-task q .25 | 71.6 (71.7, 71.5, 71.5) | 74.1 | 69.1 |  | 74.3 | 50.0 | +2.5 [-2.6, +7.0] [-6.1, +8.2] (+5.0) |  | -2.7 [-7.3, +1.3] [-13.1, +4.4] (-0.2) |
| pi0.5-S unseen | same-task q .50 | 78.1 (78.3, 77.4, 78.6) | 80.3 | 76.2 |  | 80.4 | 50.0 | +1.9 [-10.5, +13.4] [-19.0, +16.2] (+4.0) |  | -2.2 [-7.0, +0.5] [-9.4, -0.0] (-0.1) |
| pi0.5-L seen | paper (composed) | 79.6 (79.7, 79.1, 79.9) | 81.9 | 82.9 | 82.7 | 81.0 | 69.4 | -3.3 [-7.2, +0.2] [-8.5, +1.6] (-1.0) | -3.1 (-0.8) | -1.4 [-8.6, +5.6] [-5.8, +5.6] (+0.9) |
| pi0.5-L seen | paper (evidence) | 77.3 (77.7, 76.2, 78.1) | 80.1 | 82.9 |  | 81.0 | 69.4 | -5.6 [-13.2, +1.8] [-17.0, +3.6] (-2.8) |  | -3.7 [-8.6, +1.4] [-7.0, -0.3] (-0.9) |
| pi0.5-L seen | same-task q .25 | 74.0 (74.2, 73.5, 74.2) | 77.4 | 81.7 |  | 78.5 | 50.0 | -7.8 [-16.9, +0.0] [-13.4, +4.5] (-4.3) |  | -4.5 [-11.3, +1.6] [-7.9, -1.8] (-1.1) |
| pi0.5-L seen | same-task q .50 | 79.4 (81.0, 76.2, 81.0) | 85.7 | 85.7 |  | 85.7 | 50.0 | -6.3 [-41.7, +18.2] [-40.0, +7.4] (+0.0) |  | -6.3 [-27.3, +0.0] [-20.0, +0.0] (+0.0) |

## Means over the nine cells

| metric | levels_v2 | v1 | ActProbe retrained | published | Δ retrained [ep] [task] | v1 Δ retrained [ep] [task] | Δ published (v1) | Δ STAC [ep] [task] | cells ahead of retrained (v1) | cells ahead of published (v1) | cells ahead of STAC |
|---|---|---|---|---|---|---|---|---|---|---|---|
| paper (composed) | 76.7 | 76.6 | 74.7 | 75.8 | +2.0 [+0.8, +3.1] [-0.6, +5.1] | +1.9 [+0.7, +3.1] [-1.0, +5.0] | +0.9 (+0.8) | +9.9 [+8.0, +11.8] [+5.7, +12.6] | 7 of 9 (6) | 6 of 9 (5) | 7 of 9 |
| paper (evidence) | 70.3 | 70.4 | 74.7 |  | -4.4 [-6.4, -2.3] [-7.4, +0.4] | -4.3 [-6.1, -2.2] [-7.7, +1.5] |  | +3.5 [+1.9, +5.2] [+0.8, +5.7] | 2 of 9 (2) |  | 4 of 9 |
| same-task q .25 | 67.9 | 68.9 | 66.4 |  | +1.5 [-1.0, +4.0] [-1.4, +6.1] | +2.5 [-0.0, +5.0] [-0.9, +6.7] |  | +2.2 [-0.2, +4.5] [-1.0, +5.9] | 6 of 9 (7) |  | 3 of 9 |
| same-task q .50 | 76.0 | 75.8 | 70.8 |  | +5.2 [+0.6, +9.6] [+0.3, +9.1] | +5.1 [+1.2, +9.0] [+1.2, +8.5] |  | +7.5 [+3.9, +10.3] [+2.1, +11.9] | 7 of 9 (8) |  | 5 of 9 |

## Alarms at alpha = 0.15: per-task false-alarm sd / worst task (global threshold; levels_v2 from the cross-fitted union)

| cell | levels_v2 | v1 (from v1 report) | ActProbe | STAC-Single |
|---|---|---|---|---|
| pi0 seen | 9.6 / 29.2 | see eval_table1/m_eval_table1.md | 32.8 / 100.0 | 11.4 / 26.7 |
| pi0 unseen | 7.9 / 18.7 | see eval_table1/m_eval_table1.md | 34.6 / 69.4 | 23.6 / 50.0 |
| OpenVLA seen | 8.5 / 22.2 | see eval_table1/m_eval_table1.md | 30.9 / 100.0 | 12.8 / 33.3 |
| OpenVLA unseen | 4.8 / 12.8 | see eval_table1/m_eval_table1.md | 6.3 / 16.7 | 12.9 / 36.7 |
| GR00T seen | 11.1 / 39.3 | see eval_table1/m_eval_table1.md | 37.3 / 100.0 | 22.3 / 72.2 |
| GR00T unseen | 15.5 / 56.6 | see eval_table1/m_eval_table1.md | 39.5 / 100.0 | 19.8 / 63.6 |
| pi0.5-S seen | 13.7 / 50.8 | see eval_table1/m_eval_table1.md | 28.6 / 100.0 | 18.7 / 71.4 |
| pi0.5-S unseen | 21.4 / 76.4 | see eval_table1/m_eval_table1.md | 30.6 / 100.0 | 23.4 / 75.6 |
| pi0.5-L seen | 13.2 / 33.3 | see eval_table1/m_eval_table1.md | 22.1 / 50.0 | 10.9 / 22.2 |
| seen mean | 11.2 | v1 12.9 (report §5.6) | 30.3 | 15.2 |

## Decision value by the frontier definition (DR-M5) on the partitions

gate + timer + levels_v2 evidence alarm − reference; per partition parameters chosen on its validation split (levels_v2: cross-fitted validation scores), evaluated on its test split, the three partitions' counts summed; primary = mean difference over realised loss 3–12 %; [task 95 %]. v1 = gate + timer + stack_shrunk evidence (results/method/frontier_table1.csv).

| protocol | reference | Δ mean 3–12 % | Δ at 5 % | Δ at 10 % | v1 Δ mean 3–12 % | per cell |
|---|---|---|---|---|---|---|
| seen | gate+timer+ActProbe | -0.3 [-4.4, +3.0] | -0.6 [-4.8, +3.3] | -0.2 [-4.9, +3.8] | -1.3 [-4.6, +3.6] | pi0 -3.1; OpenVLA +5.9; GR00T -4.1; pi0.5-S -0.3; pi0.5-L -0.0 |
| seen | gate+timer+STAC | +2.5 [-0.8, +4.9] | +2.2 [-1.5, +4.9] | +2.9 [-1.3, +5.8] | +1.6 [+0.2, +4.4] | pi0 -1.7; OpenVLA +12.1; GR00T +2.1; pi0.5-S +0.3; pi0.5-L -0.0 |
| unseen | gate+timer+ActProbe | +2.9 [-2.8, +8.4] | +5.9 [-3.1, +11.3] | +3.0 [-5.7, +8.1] | +4.9 [-2.1, +9.8] | pi0 +7.0; OpenVLA -0.2; GR00T +5.5; pi0.5-S -0.7 |
| unseen | gate+timer+STAC | +1.7 [-2.4, +5.0] | +3.7 [-3.7, +7.1] | +1.1 [-3.8, +5.2] | +3.6 [-1.6, +6.6] | pi0 +2.0; OpenVLA +5.7; GR00T -0.4; pi0.5-S -0.4 |

Old definition (budget 10 %, plain selection; point estimates from the frontier points, no interval): seen-cell mean saved (realised loss)

| rule | seen mean | unseen mean |
|---|---|---|
| gate+timer | 43.3 (12.1) | 21.3 (8.5) |
| gate+timer+ActProbe | 50.2 (12.8) | 38.2 (12.2) |
| gate+timer+STAC | 48.1 (12.6) | 34.2 (9.4) |
| gate+timer+levels_v2 | 51.2 (13.3) | 35.4 (8.9) |

Coverage (largest realised loss of each frontier, %): pi0 seen: gate+timer 15.1, ActProbe 12.9, STAC 13.4, levels_v2 15.8; pi0 unseen: gate+timer 7.2, ActProbe 10.7, STAC 8.3, levels_v2 7.3; OpenVLA seen: gate+timer 14.7, ActProbe 16.0, STAC 14.7, levels_v2 15.8; OpenVLA unseen: gate+timer 6.0, ActProbe 6.0, STAC 10.6, levels_v2 6.6; GR00T seen: gate+timer 15.2, ActProbe 16.4, STAC 15.7, levels_v2 14.9; GR00T unseen: gate+timer 11.3, ActProbe 22.3, STAC 12.8, levels_v2 14.5; pi0.5-S seen: gate+timer 15.1, ActProbe 21.0, STAC 17.6, levels_v2 16.5; pi0.5-S unseen: gate+timer 22.0, ActProbe 24.2, STAC 23.8, levels_v2 24.1; pi0.5-L seen: gate+timer 25.8, ActProbe 19.7, STAC 21.2, levels_v2 26.3

## DR-M1 read literally on the Table-1 protocol

(i) paper metric (composed), mean of the nine cells − retrained ActProbe: +2.0 [tasks -0.6, +5.1]; worst cell -3.4 → NOT met
(ii) same-task q .25, mean of the nine cells − retrained ActProbe: +1.5 [tasks -1.4, +6.1]; − STAC-Single +2.2 [tasks -1.0, +5.9] → NOT met
(iii) decision value vs gate + timer + ActProbe, frontier, mean of the five seen cells: -0.3 [-4.4, +3.0] → NOT met

## Q44 (d), (e) laid out as numbers (the lead writes the verdict)

(d) pooled (paper metric, composed), mean of nine − retrained ActProbe: +2.0 [tasks -0.6, +5.1] (registered +2.5 to +5, interval excluding 0; v1 +1.9 [-1.0, +5.0]); − published: +0.9 on the mean, ahead in 6 of 9 cells (registered +1.5 to +4 and >= 6 of 9)
(e) same-task q .25, mean of nine − retrained ActProbe: +1.5 [tasks -1.4, +6.1] (registered +2 to +6)

## Per-cell wins / losses of levels_v2 ('*' = task interval excludes 0; published: point only)

| cell | paper vs retrained | paper vs published | same-task vs retrained | same-task vs STAC | paper vs STAC |
|---|---|---|---|---|---|
| pi0 seen | win +2.2 | win +1.8 | loss -3.0 | win +1.3 | win +17.3* |
| pi0 unseen | win +4.3 | win +3.9 | win +8.6* | loss -2.8* | win +10.3 |
| OpenVLA seen | win +3.5 | win +2.5 | win +4.2 | win +19.3* | win +29.4* |
| OpenVLA unseen | win +4.9* | win +6.0 | win +7.7 | win +12.6 | win +17.8* |
| GR00T seen | win +0.3 | win +4.8 | win +0.4 | loss -0.8 | win +8.6* |
| GR00T unseen | win +6.7 | loss -6.2 | loss -0.3 | loss -0.2 | loss -3.7 |
| pi0.5-S seen | win +2.5 | win +1.5 | win +1.4 | loss -1.7 | win +8.6* |
| pi0.5-S unseen | loss -3.4 | loss -3.0 | win +2.5 | loss -2.7 | win +1.7 |
| pi0.5-L seen | loss -3.3 | loss -3.1 | loss -7.8 | loss -4.5* | loss -1.4 |

