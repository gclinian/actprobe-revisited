# LEARNING-CURVE DIAGNOSTIC (promotes nothing; DR-M4 (6)) — development protocol v3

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

