# B7: replicate-referenced tube score (LIBERO-10, SmolVLA, set E)

Script `scripts/rep_tube.py` (driver `scripts/rep_tube.sh`, log `logs/rep_tube.log`); CPU only; every definition is also in the script's docstring. Cached per-call distances: `results/rep_tube/cache/` (`states.npz` raw call_state of the E episodes; `pairwise_d.npz` d_{i,r}(t) for every episode i and successful replicate r != i of its scene, per feature set and variant; `pairs_d.npz` d(t) of both members of every kept matched pair; `decision_d.npz` d(t) of the decision episodes against their successful history).

## Definitions

- **State.** Per policy call t (one row per 10 env steps; t = 0..T-1, call t made at env step 10 t) the episode field `call_state` = the 8-dim proprio state the policy received before call t (`src/vlafd/rollout.py`): end-effector position `robot0_eef_pos` (3, m), end-effector orientation `quat2axisangle(robot0_eef_quat)` (3, axis-angle vector, rad), gripper finger joints `robot0_gripper_qpos` (2, m). Used as given (no unwrapping of the axis-angle vector). Feature sets: `all` = 8 dims, `pos` = the 3 position dims, `grip` = the 2 gripper joints.
- **Standardisation.** For an episode of scene s: every dimension divided by its pooled standard deviation (ddof 0, no centring) over all calls of all E episodes of the same task from the 49 other scenes (leave-scene-out; `sd_by_scene.csv`). Episode and references share the divisor (same scene).
- **Distance** (W = 3 calls). d_{i,r}(t) = min over tau in [t-3, t+3] cap [0, T_r-1] of ||z_i(t) - z_r(tau)||_2. When t - 3 > T_r - 1 (the reference has finished): `path` skips r at t; `hold` uses ||z_i(t) - z_r(T_r-1)||_2. d_i(t) = min over r in R (path: undefined if every r is skipped). Score S_i(c) = max over t < c of the defined d_i(t) (running max); `cumsum` = sum over t < c of the defined d_i(t).
- **Matched pairs** = the A4 pair set (every (failed i, successful j) pair of E replicates of one scene; at cutoff c = ceil(q x 500 / 10) calls only pairs with T_j >= c; share of pairs with S_i(c) > S_j(c), ties 0.5). Tube reference R = successful replicates of the scene other than i and j (for j this is its leave-one-out set); pairs with empty R (scenes with exactly one success) are dropped. STAC-Single / tce recomputed with `rep_analysis.pair_stats` on exactly the kept pairs (and on all A4 pairs as reproduction check). Intervals: 95 % bootstrap, the A-section resamples (2,000, seed 20261118): [init] scenes within task, [task] tasks. Differences paired on common resamples.
- **Combination** (no fitting): comb(c) = STAC(c) / m_STAC + tube_all(c) / m_tube, m_X = median of X(c) over the successful E episodes of the same task, other scenes, still running at c (tube: those with a non-empty leave-one-out reference set, scored against the other successful replicates of their own scene). Both pair members share the divisors (`combination_medians.csv`).
- **Event-aligned**: as A4 for tce: call floor((t_event + o) / 10), o = -50..+50 env steps, both rollouts running at that call, share of pairs with d_i > d_j (per-call d, not the running max); pairs where d is undefined (path) for either member at that call are skipped (counted).

## State diagnostics

E episodes 2750, calls 93021. Per-dimension min / max / sd over all calls: eef_x -0.611 / 0.234 / 0.110; eef_y -0.584 / 0.891 / 0.175; eef_z 0.446 / 1.311 / 0.264; aa_x -1.138 / 4.117 / 0.377; aa_y -4.003 / 3.730 / 1.236; aa_z -2.037 / 2.016 / 0.312; grip_q1 -0.002 / 0.043 / 0.014; grip_q2 -0.041 / 0.002 / 0.014. Axis-angle norm range 1.355 .. 4.297 rad (94.5 % of calls above 3.0 rad); consecutive calls with an orientation-component jump > 1 rad: 0 of 90271 (axis-angle wrap near pi). First-call state identical to the scene's first replicate: 2250/2250.

## (i) Matched pairs

### Pair counts

| cutoff | calls | A4 pairs (inits) | kept pairs / inits / tasks | dropped pairs (inits) |
|---|---|---|---|---|
| q=0.05 | 3 | 1190 (188) | 1025 / 152 / 10 | 165 (36) |
| q=0.10 | 5 | 1190 (188) | 1025 / 152 / 10 | 165 (36) |
| q=0.15 | 8 | 1190 (188) | 1025 / 152 / 10 | 165 (36) |
| q=0.25 | 13 | 1190 (188) | 1025 / 152 / 10 | 165 (36) |
| q=0.35 | 18 | 1178 (187) | 1013 / 151 / 10 | 165 (36) |
| q=0.50 | 25 | 815 (151) | 694 / 124 / 10 | 121 (27) |

Reference-set size |R| over kept pairs: {1: 308, 2: 300, 3: 292, 4: 125}. Reproduction: STAC-Single / tce on all A4 pairs equal results/rep/A4_matched_pairs.csv in 198 cells (max |diff| 0.0e+00); this script's pair statistic equals rep_analysis.pair_stats on the kept pairs (max |diff| 0.0e+00); event-aligned tce equals rep_analysis.event_aligned on the kept pairs (max |diff| 0.0e+00).

STAC-Single / tce on ALL A4 pairs (reference):

| score | q=0.05 | q=0.10 | q=0.15 | q=0.25 | q=0.35 | q=0.50 |
|---|---|---|---|---|---|---|
| stac_single | 0.484 (n 1190) | 0.509 (n 1190) | 0.546 (n 1190) | 0.607 (n 1190) | 0.661 (n 1178) | 0.755 (n 815) |
| tce | 0.500 (n 1190) | 0.516 (n 1190) | 0.553 (n 1190) | 0.567 (n 1190) | 0.605 (n 1178) | 0.676 (n 815) |

### Share of kept pairs in which the failing rollout scores higher (all failure types)

Cell: share [init] [task]; second line in csv. n = kept pairs at the cutoff (same for every score).

| score | q=0.05 (n 1025) | q=0.10 (n 1025) | q=0.15 (n 1025) | q=0.25 (n 1025) | q=0.35 (n 1013) | q=0.50 (n 694) |
|---|---|---|---|---|---|---|
| stac_single | 0.485 [0.439, 0.532] [0.434, 0.537] | 0.511 [0.468, 0.553] [0.484, 0.546] | 0.550 [0.505, 0.598] [0.498, 0.600] | 0.611 [0.561, 0.660] [0.549, 0.685] | 0.666 [0.619, 0.712] [0.593, 0.751] | 0.752 [0.699, 0.804] [0.681, 0.832] |
| tce | 0.500 [0.455, 0.543] [0.471, 0.535] | 0.515 [0.473, 0.557] [0.486, 0.543] | 0.552 [0.504, 0.600] [0.485, 0.588] | 0.578 [0.530, 0.628] [0.515, 0.642] | 0.606 [0.557, 0.655] [0.538, 0.683] | 0.664 [0.602, 0.722] [0.584, 0.746] |
| tube_all_hold | 0.475 [0.428, 0.523] [0.439, 0.515] | 0.487 [0.437, 0.538] [0.436, 0.560] | 0.584 [0.532, 0.636] [0.528, 0.624] | 0.616 [0.563, 0.666] [0.555, 0.662] | 0.618 [0.565, 0.673] [0.563, 0.673] | 0.732 [0.673, 0.790] [0.662, 0.797] |
| tube_all_path | 0.475 [0.428, 0.523] [0.439, 0.515] | 0.487 [0.437, 0.538] [0.436, 0.560] | 0.584 [0.532, 0.636] [0.528, 0.624] | 0.616 [0.563, 0.666] [0.555, 0.662] | 0.618 [0.565, 0.673] [0.563, 0.673] | 0.736 [0.678, 0.793] [0.669, 0.797] |
| tube_pos_hold | 0.490 [0.443, 0.534] [0.449, 0.536] | 0.495 [0.448, 0.541] [0.451, 0.540] | 0.546 [0.499, 0.595] [0.509, 0.582] | 0.590 [0.538, 0.644] [0.568, 0.614] | 0.637 [0.585, 0.688] [0.584, 0.691] | 0.718 [0.658, 0.779] [0.684, 0.754] |
| tube_pos_path | 0.490 [0.443, 0.534] [0.449, 0.536] | 0.495 [0.448, 0.541] [0.451, 0.540] | 0.546 [0.499, 0.595] [0.509, 0.582] | 0.590 [0.538, 0.644] [0.568, 0.614] | 0.637 [0.585, 0.688] [0.584, 0.691] | 0.716 [0.656, 0.777] [0.682, 0.754] |
| tube_grip_hold | 0.540 [0.493, 0.587] [0.501, 0.601] | 0.511 [0.460, 0.564] [0.473, 0.581] | 0.549 [0.499, 0.600] [0.508, 0.589] | 0.583 [0.531, 0.635] [0.537, 0.632] | 0.593 [0.543, 0.644] [0.535, 0.645] | 0.663 [0.601, 0.724] [0.579, 0.734] |
| tube_grip_path | 0.540 [0.493, 0.587] [0.501, 0.601] | 0.511 [0.460, 0.564] [0.473, 0.581] | 0.549 [0.499, 0.600] [0.508, 0.589] | 0.583 [0.531, 0.635] [0.537, 0.632] | 0.593 [0.543, 0.644] [0.535, 0.645] | 0.664 [0.601, 0.725] [0.581, 0.735] |
| tube_all_hold_cumsum | 0.488 [0.442, 0.535] [0.446, 0.535] | 0.479 [0.430, 0.527] [0.428, 0.539] | 0.556 [0.504, 0.607] [0.505, 0.608] | 0.614 [0.558, 0.668] [0.539, 0.668] | 0.641 [0.588, 0.695] [0.573, 0.699] | 0.719 [0.660, 0.775] [0.681, 0.761] |
| tube_all_path_cumsum | 0.488 [0.442, 0.535] [0.446, 0.535] | 0.479 [0.430, 0.527] [0.428, 0.539] | 0.556 [0.504, 0.607] [0.505, 0.608] | 0.614 [0.558, 0.668] [0.539, 0.668] | 0.641 [0.588, 0.695] [0.573, 0.699] | 0.719 [0.660, 0.775] [0.681, 0.761] |
| comb_stac+tube_all_hold | 0.477 [0.432, 0.524] [0.428, 0.519] | 0.500 [0.449, 0.550] [0.449, 0.573] | 0.577 [0.527, 0.630] [0.524, 0.619] | 0.617 [0.562, 0.666] [0.547, 0.675] | 0.669 [0.620, 0.721] [0.603, 0.750] | 0.759 [0.703, 0.813] [0.670, 0.838] |
| comb_stac+tube_all_path | 0.477 [0.432, 0.524] [0.428, 0.519] | 0.500 [0.449, 0.550] [0.449, 0.573] | 0.577 [0.527, 0.630] [0.524, 0.619] | 0.617 [0.562, 0.666] [0.547, 0.675] | 0.669 [0.620, 0.721] [0.603, 0.750] | 0.762 [0.707, 0.814] [0.678, 0.838] |

### Paired difference to STAC-Single on the same pairs (share - STAC share)

| score | q=0.05 | q=0.10 | q=0.15 | q=0.25 | q=0.35 | q=0.50 |
|---|---|---|---|---|---|---|
| tce | +0.015 [-0.013, +0.042] [-0.017, +0.045] | +0.004 [-0.038, +0.047] [-0.027, +0.026] | +0.002 [-0.040, +0.042] [-0.058, +0.040] | -0.033 [-0.073, +0.007] [-0.056, -0.014] | -0.060 [-0.104, -0.018] [-0.090, -0.036] | -0.088 [-0.152, -0.027] [-0.152, -0.028] |
| tube_all_hold | -0.010 [-0.078, +0.058] [-0.083, +0.067] | -0.024 [-0.088, +0.042] [-0.077, +0.052] | +0.034 [-0.027, +0.096] [-0.026, +0.081] | +0.005 [-0.061, +0.071] [-0.082, +0.065] | -0.048 [-0.114, +0.016] [-0.148, +0.021] | -0.020 [-0.081, +0.034] [-0.065, +0.033] |
| tube_all_path | -0.010 [-0.078, +0.058] [-0.083, +0.067] | -0.024 [-0.088, +0.042] [-0.077, +0.052] | +0.034 [-0.027, +0.096] [-0.026, +0.081] | +0.005 [-0.061, +0.071] [-0.082, +0.065] | -0.048 [-0.114, +0.016] [-0.148, +0.021] | -0.016 [-0.078, +0.038] [-0.062, +0.037] |
| tube_pos_hold | +0.005 [-0.060, +0.069] [-0.071, +0.092] | -0.017 [-0.081, +0.047] [-0.064, +0.030] | -0.004 [-0.060, +0.055] [-0.038, +0.031] | -0.020 [-0.085, +0.049] [-0.091, +0.033] | -0.030 [-0.092, +0.037] [-0.151, +0.059] | -0.035 [-0.091, +0.019] [-0.089, +0.021] |
| tube_pos_path | +0.005 [-0.060, +0.069] [-0.071, +0.092] | -0.017 [-0.081, +0.047] [-0.064, +0.030] | -0.004 [-0.060, +0.055] [-0.038, +0.031] | -0.020 [-0.085, +0.049] [-0.091, +0.033] | -0.030 [-0.092, +0.037] [-0.151, +0.059] | -0.036 [-0.092, +0.017] [-0.089, +0.018] |
| tube_grip_hold | +0.055 [-0.018, +0.127] [-0.015, +0.157] | +0.000 [-0.060, +0.063] [-0.052, +0.071] | -0.001 [-0.066, +0.063] [-0.046, +0.056] | -0.027 [-0.093, +0.038] [-0.085, +0.021] | -0.073 [-0.130, -0.015] [-0.149, -0.019] | -0.089 [-0.157, -0.026] [-0.168, -0.011] |
| tube_grip_path | +0.055 [-0.018, +0.127] [-0.015, +0.157] | +0.000 [-0.060, +0.063] [-0.052, +0.071] | -0.001 [-0.066, +0.063] [-0.046, +0.056] | -0.027 [-0.093, +0.038] [-0.085, +0.021] | -0.073 [-0.130, -0.015] [-0.149, -0.019] | -0.088 [-0.156, -0.024] [-0.167, -0.009] |
| tube_all_hold_cumsum | +0.003 [-0.063, +0.067] [-0.073, +0.079] | -0.032 [-0.092, +0.033] [-0.075, +0.024] | +0.006 [-0.056, +0.067] [-0.040, +0.063] | +0.003 [-0.069, +0.075] [-0.096, +0.079] | -0.026 [-0.089, +0.038] [-0.159, +0.066] | -0.033 [-0.096, +0.025] [-0.095, +0.023] |
| tube_all_path_cumsum | +0.003 [-0.063, +0.067] [-0.073, +0.079] | -0.032 [-0.092, +0.033] [-0.075, +0.024] | +0.006 [-0.056, +0.067] [-0.040, +0.063] | +0.003 [-0.069, +0.075] [-0.096, +0.079] | -0.026 [-0.089, +0.038] [-0.159, +0.066] | -0.033 [-0.096, +0.025] [-0.095, +0.023] |
| comb_stac+tube_all_hold | -0.008 [-0.058, +0.037] [-0.095, +0.071] | -0.012 [-0.061, +0.039] [-0.060, +0.059] | +0.026 [-0.017, +0.071] [-0.006, +0.054] | +0.006 [-0.047, +0.058] [-0.056, +0.051] | +0.003 [-0.038, +0.044] [-0.034, +0.031] | +0.007 [-0.041, +0.052] [-0.045, +0.070] |
| comb_stac+tube_all_path | -0.008 [-0.058, +0.037] [-0.095, +0.071] | -0.012 [-0.061, +0.039] [-0.060, +0.059] | +0.026 [-0.017, +0.071] [-0.006, +0.054] | +0.006 [-0.047, +0.058] [-0.056, +0.051] | +0.003 [-0.038, +0.044] [-0.034, +0.031] | +0.010 [-0.038, +0.054] [-0.042, +0.072] |

### By failure type of the failing rollout (q = 0.25 and 0.50; types with >= 60 kept pairs at the cutoff)

Cell: share [init] (diff to STAC-Single [init]).

**q=0.25**

| score | grasp_fail (n 511) | misplace (n 152) | lost_object (n 117) | carry_no_place (n 71) |
|---|---|---|---|---|
| stac_single | 0.593 [0.530, 0.655] | 0.592 [0.473, 0.711] | 0.744 [0.605, 0.856] | 0.606 [0.427, 0.787] |
| tce | 0.554 [0.488, 0.617] (-0.039 [-0.088, +0.009]) | 0.566 [0.446, 0.696] (-0.026 [-0.138, +0.075]) | 0.709 [0.580, 0.829] (-0.034 [-0.123, +0.065]) | 0.479 [0.324, 0.635] (-0.127 [-0.259, -0.016]) |
| tube_all_hold | 0.601 [0.531, 0.667] (+0.008 [-0.074, +0.089]) | 0.697 [0.591, 0.795] (+0.105 [-0.049, +0.248]) | 0.641 [0.504, 0.763] (-0.103 [-0.242, +0.043]) | 0.690 [0.561, 0.817] (+0.085 [-0.125, +0.299]) |
| tube_all_path | 0.601 [0.531, 0.667] (+0.008 [-0.074, +0.089]) | 0.697 [0.591, 0.795] (+0.105 [-0.049, +0.248]) | 0.641 [0.504, 0.763] (-0.103 [-0.242, +0.043]) | 0.690 [0.561, 0.817] (+0.085 [-0.125, +0.299]) |
| tube_pos_hold | 0.564 [0.488, 0.636] (-0.029 [-0.112, +0.055]) | 0.612 [0.480, 0.727] (+0.020 [-0.167, +0.184]) | 0.632 [0.489, 0.763] (-0.111 [-0.267, +0.050]) | 0.606 [0.469, 0.750] (+0.000 [-0.266, +0.266]) |
| tube_pos_path | 0.564 [0.488, 0.636] (-0.029 [-0.112, +0.055]) | 0.612 [0.480, 0.727] (+0.020 [-0.167, +0.184]) | 0.632 [0.489, 0.763] (-0.111 [-0.267, +0.050]) | 0.606 [0.469, 0.750] (+0.000 [-0.266, +0.266]) |
| tube_grip_hold | 0.581 [0.512, 0.647] (-0.012 [-0.086, +0.065]) | 0.618 [0.520, 0.713] (+0.026 [-0.110, +0.160]) | 0.650 [0.513, 0.770] (-0.094 [-0.260, +0.068]) | 0.577 [0.456, 0.700] (-0.028 [-0.240, +0.190]) |
| tube_grip_path | 0.581 [0.512, 0.647] (-0.012 [-0.086, +0.065]) | 0.618 [0.520, 0.713] (+0.026 [-0.110, +0.160]) | 0.650 [0.513, 0.770] (-0.094 [-0.260, +0.068]) | 0.577 [0.456, 0.700] (-0.028 [-0.240, +0.190]) |
| tube_all_hold_cumsum | 0.599 [0.525, 0.668] (+0.006 [-0.081, +0.091]) | 0.691 [0.576, 0.797] (+0.099 [-0.066, +0.255]) | 0.684 [0.547, 0.807] (-0.060 [-0.217, +0.110]) | 0.634 [0.485, 0.766] (+0.028 [-0.212, +0.261]) |
| tube_all_path_cumsum | 0.599 [0.525, 0.668] (+0.006 [-0.081, +0.091]) | 0.691 [0.576, 0.797] (+0.099 [-0.066, +0.255]) | 0.684 [0.547, 0.807] (-0.060 [-0.217, +0.110]) | 0.634 [0.485, 0.766] (+0.028 [-0.212, +0.261]) |
| comb_stac+tube_all_hold | 0.581 [0.513, 0.650] (-0.012 [-0.075, +0.048]) | 0.684 [0.573, 0.789] (+0.092 [-0.030, +0.207]) | 0.769 [0.644, 0.874] (+0.026 [-0.069, +0.126]) | 0.592 [0.426, 0.759] (-0.014 [-0.158, +0.129]) |
| comb_stac+tube_all_path | 0.581 [0.513, 0.650] (-0.012 [-0.075, +0.048]) | 0.684 [0.573, 0.789] (+0.092 [-0.030, +0.207]) | 0.769 [0.644, 0.874] (+0.026 [-0.069, +0.126]) | 0.592 [0.426, 0.759] (-0.014 [-0.158, +0.129]) |

**q=0.50**

| score | grasp_fail (n 364) | lost_object (n 83) | misplace (n 67) |
|---|---|---|---|
| stac_single | 0.780 [0.706, 0.850] | 0.867 [0.759, 0.958] | 0.522 [0.380, 0.649] |
| tce | 0.706 [0.631, 0.779] (-0.074 [-0.161, +0.012]) | 0.783 [0.613, 0.928] (-0.084 [-0.240, +0.057]) | 0.552 [0.368, 0.733] (+0.030 [-0.091, +0.143]) |
| tube_all_hold | 0.753 [0.676, 0.825] (-0.027 [-0.110, +0.043]) | 0.843 [0.724, 0.934] (-0.024 [-0.138, +0.072]) | 0.672 [0.488, 0.823] (+0.149 [+0.000, +0.288]) |
| tube_all_path | 0.753 [0.676, 0.825] (-0.027 [-0.110, +0.043]) | 0.843 [0.724, 0.934] (-0.024 [-0.138, +0.072]) | 0.716 [0.548, 0.855] (+0.194 [+0.026, +0.354]) |
| tube_pos_hold | 0.720 [0.636, 0.800] (-0.060 [-0.131, +0.009]) | 0.807 [0.687, 0.906] (-0.060 [-0.197, +0.071]) | 0.687 [0.492, 0.825] (+0.164 [-0.037, +0.346]) |
| tube_pos_path | 0.720 [0.636, 0.800] (-0.060 [-0.131, +0.009]) | 0.807 [0.687, 0.906] (-0.060 [-0.197, +0.071]) | 0.687 [0.492, 0.825] (+0.164 [-0.037, +0.346]) |
| tube_grip_hold | 0.679 [0.596, 0.761] (-0.102 [-0.197, -0.018]) | 0.795 [0.671, 0.894] (-0.072 [-0.183, +0.032]) | 0.731 [0.630, 0.829] (+0.209 [+0.095, +0.340]) |
| tube_grip_path | 0.679 [0.596, 0.761] (-0.102 [-0.197, -0.018]) | 0.795 [0.671, 0.894] (-0.072 [-0.183, +0.032]) | 0.746 [0.643, 0.845] (+0.224 [+0.101, +0.370]) |
| tube_all_hold_cumsum | 0.731 [0.644, 0.811] (-0.049 [-0.140, +0.034]) | 0.867 [0.767, 0.946] (+0.000 [-0.104, +0.098]) | 0.731 [0.565, 0.859] (+0.209 [+0.050, +0.362]) |
| tube_all_path_cumsum | 0.731 [0.644, 0.811] (-0.049 [-0.140, +0.034]) | 0.867 [0.767, 0.946] (+0.000 [-0.104, +0.098]) | 0.731 [0.565, 0.859] (+0.209 [+0.050, +0.362]) |
| comb_stac+tube_all_hold | 0.772 [0.691, 0.848] (-0.008 [-0.071, +0.051]) | 0.867 [0.746, 0.957] (+0.000 [-0.094, +0.088]) | 0.672 [0.515, 0.802] (+0.149 [+0.020, +0.274]) |
| comb_stac+tube_all_path | 0.772 [0.691, 0.848] (-0.008 [-0.071, +0.051]) | 0.867 [0.746, 0.957] (+0.000 [-0.094, +0.088]) | 0.701 [0.566, 0.818] (+0.179 [+0.043, +0.308]) |

### Event-aligned (all failure types; kept pairs with a v3 t_event)

Cell: share (n pairs used); per type and init intervals in `event_aligned.csv`.

| series | pairs with t_event | d=-50 | d=-40 | d=-30 | d=-20 | d=-10 | d=+0 | d=+10 | d=+20 | d=+30 | d=+40 | d=+50 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tube_all_hold d(t) (per call) | 846 | 0.573 (n745) | 0.570 (n739) | 0.568 (n732) | 0.579 (n718) | 0.631 (n702) | 0.666 (n686) | 0.759 (n671) | 0.755 (n640) | 0.771 (n584) | 0.759 (n556) | 0.768 (n530) |
| tube_all_path d(t) (per call) | 846 | 0.574 (n741) | 0.569 (n734) | 0.569 (n727) | 0.577 (n712) | 0.633 (n695) | 0.670 (n678) | 0.759 (n665) | 0.756 (n634) | 0.773 (n576) | 0.758 (n550) | 0.774 (n521) |
| tce (per call), same pairs | 846 | 0.514 (n745) | 0.520 (n739) | 0.563 (n732) | 0.606 (n718) | 0.587 (n702) | 0.697 (n686) | 0.775 (n671) | 0.723 (n640) | 0.704 (n584) | 0.757 (n556) | 0.723 (n530) |

## (ii) Forward in time (history = seeds 0, 2; decisions on seeds 3-5; per-fold selection)

Rules: T1 = replicate gate (k = 2 refuse) + tube(all, hold) global conformal threshold OR per-task timer (v2 grid: for a in ALPHAS det a/2 + timer a/2 | det a | timer a, + all off); T2 = same with tube(all, path); T3 = replicate gate + (STAC-Single >= tau_S OR tube(hold) >= tau_T) OR timer, levels (l_S, l_T) in ({never} U TA)^2, timer in {off} U TA, TA = [0.005, 0.01, 0.02, 0.025, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3], chosen jointly on val, thresholds on val successes with k < 2; T4s (EXTRA, not in the brief; sensitivity for the forced k = 2 refusal): T4 with k = 2 allowed STAC-Single alone at an R4 level (never / TA / refuse, thresholds on val successes with k = 2). T4 = per k in {0, 1} a pair (l_S, l_T) (thresholds on val successes with that k) or refuse, k = 2 refuse, one timer. R3 / R4 = results/rep_decision rules recomputed in this run. Tube reference R = successful history rollouts of the scene: {'k=0, |R|=2': 897, 'k=1, |R|=1': 300, 'k=2, |R|=0': 303} decision episodes. Decision episodes (pooled test folds): {'k=0': {'fail': 77, 'succ': 820}, 'k=1': {'fail': 155, 'succ': 145}, 'k=2': {'fail': 256, 'succ': 47}}; 1,500 episodes, 488 failures, 1,012 successes.

Metrics as rep_decision (evaluated on decision episodes, history not charged): failing-attempt time saved % and successes lost %, 95 % bootstrap [scenes within task] [tasks].

### Budget 10 %

| rule | failing time saved % [init] [task] | successes lost % [init] [task] | failures caught % | val saved / lost % | folds feasible | params per fold |
|---|---|---|---|---|---|---|
| R3 | 68.3 [63.2, 73.2] [59.5, 78.7] | 9.7 [7.3, 12.2] [5.8, 15.5] | 94.1 | 70.9 / 9.4 | 5/5 | 0: rep k>=2 + det a=0.01 + timer a=0.01 | 1: rep k>=2 + det a=0.025 + timer a=0.025 | 2: rep k>=2 + gate c=0.6452 + det a=0.01 + timer a=0.01 | 3: rep k>=2 + det a=0.05 | 4: rep k>=2 + det a=0.05 + timer a=0.05 |
| R4 | 71.8 [67.4, 76.3] [63.9, 80.1] | 12.0 [9.4, 14.5] [8.1, 17.4] | 96.3 | 73.1 / 9.6 | 5/5 | 0: 0.005/0.15/refuse + timer 0.005 | 1: 0.02/0.15/refuse + timer 0.02 | 2: 0.025/0.2/refuse + timer 0.1 | 3: 0.05/0.2/refuse + timer off | 4: 0.025/0.3/refuse + timer 0.02 |
| T1 | 67.8 [63.0, 72.9] [60.2, 77.0] | 10.7 [8.3, 13.2] [7.7, 14.6] | 93.4 | 70.5 / 9.1 | 5/5 | 0: rep k>=2 + det a=0.01 + timer a=0.01 | 1: rep k>=2 + det a=0.025 + timer a=0.025 | 2: rep k>=2 + det a=0.05 + timer a=0.05 | 3: rep k>=2 + det a=0.05 | 4: rep k>=2 + det a=0.05 |
| T2 | 67.0 [62.1, 72.2] [58.4, 76.9] | 10.8 [8.3, 13.3] [7.8, 15.0] | 90.4 | 69.2 / 9.1 | 5/5 | 0: rep k>=2 + det a=0.01 + timer a=0.01 | 1: rep k>=2 + det a=0.025 + timer a=0.025 | 2: rep k>=2 + det a=0.05 + timer a=0.05 | 3: rep k>=2 + det a=0.05 | 4: rep k>=2 + det a=0.05 |
| T3 | 71.9 [67.6, 76.4] [64.4, 80.8] | 12.1 [9.5, 14.7] [8.2, 17.2] | 98.8 | 73.6 / 9.3 | 5/5 | 0: rep k>=2 + STAC 0.025 / tube 0.025 + timer off | 1: rep k>=2 + STAC 0.025 / tube 0.025 + timer off | 2: rep k>=2 + STAC 0.05 / tube 0.05 + timer 0.075 | 3: rep k>=2 + STAC 0.02 / tube 0.05 + timer off | 4: rep k>=2 + STAC never / tube 0.05 + timer 0.02 |
| T4 | 73.5 [69.4, 77.8] [66.3, 81.5] | 14.0 [11.3, 16.8] [9.2, 20.8] | 97.1 | 75.7 / 9.7 | 5/5 | 0: k0 0.005,never / k1 0.2,0.1 / k2 refuse + timer off | 1: k0 0.02,0.025 / k1 never,0.15 / k2 refuse + timer 0.02 | 2: k0 0.02,0.025 / k1 0.2,0.2 / k2 refuse + timer 0.075 | 3: k0 0.025,0.05 / k1 0.2,0.2 / k2 refuse + timer off | 4: k0 never,0.025 / k1 0.3,0.15 / k2 refuse + timer off |
| T4s | 73.5 [69.4, 77.8] [66.3, 81.5] | 14.0 [11.3, 16.8] [9.2, 20.8] | 97.1 | 75.7 / 9.7 | 5/5 | 0: k0 0.005,never / k1 0.2,0.1 / k2 refuse + timer off | 1: k0 0.02,0.025 / k1 never,0.15 / k2 refuse + timer 0.02 | 2: k0 0.02,0.025 / k1 0.2,0.2 / k2 refuse + timer 0.075 | 3: k0 0.025,0.05 / k1 0.2,0.2 / k2 refuse + timer off | 4: k0 never,0.025 / k1 0.3,0.15 / k2 refuse + timer off |

### Budget 5 %

| rule | failing time saved % [init] [task] | successes lost % [init] [task] | failures caught % | val saved / lost % | folds feasible | params per fold |
|---|---|---|---|---|---|---|
| R3 | 47.4 [42.2, 53.0] [38.3, 58.1] | 6.3 [4.4, 8.5] [4.2, 9.3] | 77.7 | 51.4 / 4.8 | 5/5 | 0: det a=0.05 | 1: det a=0.05 | 2: rep k>=2 + det a=0.01 + timer a=0.01 | 3: rep k>=2 | 4: rep k>=2 + timer a=0.02 |
| R4 | 46.4 [41.2, 51.7] [37.9, 56.6] | 5.8 [4.1, 7.7] [3.2, 9.6] | 81.6 | 50.2 / 4.8 | 5/5 | 0: 0.005/0.1/0.3 + timer 0.005 | 1: 0.02/0.075/0.3 + timer 0.025 | 2: 0.005/0.005/refuse + timer off | 3: never/never/refuse + timer off | 4: 0.005/never/refuse + timer 0.025 |
| T1 | 30.4 [24.3, 37.0] [24.8, 37.0] | 4.1 [2.5, 5.9] [2.5, 6.2] | 41.2 | 35.3 / 2.8 | 3/5 | 0: none feasible | 1: none feasible | 2: rep k>=2 + det a=0.01 + timer a=0.01 | 3: rep k>=2 | 4: rep k>=2 + timer a=0.02 |
| T2 | 30.2 [24.1, 36.9] [24.7, 36.7] | 4.1 [2.5, 5.9] [2.5, 6.2] | 40.0 | 35.1 / 2.8 | 3/5 | 0: none feasible | 1: none feasible | 2: rep k>=2 + det a=0.01 + timer a=0.01 | 3: rep k>=2 | 4: rep k>=2 + timer a=0.02 |
| T3 | 31.3 [25.2, 37.9] [25.9, 37.7] | 4.1 [2.5, 5.9] [2.5, 6.2] | 42.6 | 37.0 / 2.8 | 3/5 | 0: none feasible | 1: none feasible | 2: rep k>=2 + STAC 0.005 / tube never + timer 0.01 | 3: rep k>=2 + STAC never / tube never + timer off | 4: rep k>=2 + STAC never / tube never + timer 0.025 |
| T4 | 31.7 [25.6, 38.3] [26.0, 38.2] | 3.5 [2.1, 5.1] [1.9, 5.7] | 43.6 | 37.2 / 2.8 | 3/5 | 0: none feasible | 1: none feasible | 2: k0 0.005,0.005 / k1 0.005,never / k2 refuse + timer off | 3: k0 never,never / k1 never,never / k2 refuse + timer off | 4: k0 0.005,never / k1 never,never / k2 refuse + timer 0.025 |
| T4s | 47.1 [41.8, 52.4] [38.6, 57.3] | 6.7 [4.9, 8.8] [3.8, 10.8] | 80.5 | 50.7 / 4.8 | 5/5 | 0: k0 0.005,never / k1 0.15,0.1 / k2 STAC 0.3 + timer off | 1: k0 0.02,never / k1 never,0.15 / k2 STAC 0.3 + timer 0.025 | 2: k0 0.005,0.005 / k1 0.005,never / k2 refuse + timer off | 3: k0 never,never / k1 never,never / k2 refuse + timer off | 4: k0 0.005,never / k1 never,never / k2 refuse + timer 0.025 |

### Paired differences (percentage points)

| budget | pair | Δ saved [init] [task] | Δ lost [init] [task] |
|---|---|---|---|
| 10% | T1 - R3 | -0.4 [-2.6, +1.7] [-2.5, +2.2] | +1.0 [-0.8, +2.9] [-2.7, +3.1] |
| 10% | T1 - R4 | -4.0 [-5.9, -2.1] [-7.2, -0.9] | -1.3 [-2.9, +0.3] [-3.4, +0.2] |
| 10% | T2 - R3 | -1.3 [-3.5, +0.7] [-4.1, +2.0] | +1.1 [-0.8, +3.0] [-3.0, +3.4] |
| 10% | T2 - R4 | -4.8 [-6.8, -2.9] [-9.0, -1.3] | -1.2 [-2.8, +0.4] [-3.4, +0.4] |
| 10% | T3 - R3 | +3.7 [+2.1, +5.4] [+1.6, +5.9] | +2.4 [+0.6, +4.2] [-0.5, +4.6] |
| 10% | T3 - R4 | +0.1 [-1.3, +1.5] [-2.4, +2.6] | +0.1 [-1.4, +1.7] [-1.3, +1.4] |
| 10% | T4 - R3 | +5.2 [+3.5, +6.9] [+2.6, +7.3] | +4.3 [+2.0, +6.4] [+0.7, +8.1] |
| 10% | T4 - R4 | +1.7 [+0.7, +2.6] [+0.9, +2.7] | +2.1 [+0.9, +3.4] [+0.5, +4.7] |
| 10% | T3 - T1 | +4.1 [+3.0, +5.2] [+2.6, +5.6] | +1.4 [+0.7, +2.2] [+0.4, +2.8] |
| 10% | T4 - T3 | +1.5 [+0.5, +2.6] [-0.2, +3.4] | +2.0 [+0.6, +3.4] [+0.4, +4.3] |
| 10% | T4s - R4 | +1.7 [+0.7, +2.6] [+0.9, +2.7] | +2.1 [+0.9, +3.4] [+0.5, +4.7] |
| 10% | T4s - T4 | +0.0 [+0.0, +0.0] [+0.0, +0.0] | +0.0 [+0.0, +0.0] [+0.0, +0.0] |
| 5% | T1 - R3 | -17.0 [-20.3, -13.5] [-22.6, -10.9] | -2.3 [-3.6, -1.2] [-4.1, -0.9] |
| 5% | T1 - R4 | -16.0 [-18.9, -13.0] [-21.0, -9.8] | -1.8 [-3.2, -0.4] [-4.4, +0.3] |
| 5% | T2 - R3 | -17.1 [-20.5, -13.7] [-22.7, -10.9] | -2.3 [-3.6, -1.2] [-4.1, -0.9] |
| 5% | T2 - R4 | -16.1 [-19.1, -13.2] [-21.2, -9.9] | -1.8 [-3.2, -0.4] [-4.4, +0.3] |
| 5% | T3 - R3 | -16.0 [-19.4, -12.7] [-21.3, -10.4] | -2.3 [-3.6, -1.2] [-4.1, -0.9] |
| 5% | T3 - R4 | -15.0 [-18.0, -12.1] [-19.7, -9.3] | -1.8 [-3.2, -0.4] [-4.4, +0.3] |
| 5% | T4 - R3 | -15.7 [-19.3, -12.4] [-20.8, -10.3] | -2.9 [-4.4, -1.6] [-4.5, -1.4] |
| 5% | T4 - R4 | -14.7 [-17.8, -11.8] [-19.2, -9.2] | -2.4 [-3.6, -1.3] [-4.5, -1.0] |
| 5% | T3 - T1 | +0.9 [+0.3, +1.7] [+0.3, +1.6] | +0.0 [+0.0, +0.0] [+0.0, +0.0] |
| 5% | T4 - T3 | +0.3 [+0.1, +0.7] [+0.0, +0.7] | -0.6 [-1.5, +0.0] [-1.7, +0.0] |
| 5% | T4s - R4 | +0.7 [+0.0, +1.4] [+0.3, +1.4] | +0.9 [+0.2, +1.8] [+0.2, +2.0] |
| 5% | T4s - T4 | +15.4 [+12.3, +18.7] [+10.1, +20.0] | +3.3 [+1.9, +4.7] [+1.6, +5.7] |

## Sanity

- R3 / R4 recomputed vs results/rep_decision/main.csv (per-fold rows): {"R3@0.1": {"max_abs_diff": 0.0, "params_equal": true, "n_fields": 23}, "R3@0.05": {"max_abs_diff": 0.0, "params_equal": true, "n_fields": 23}, "R4@0.1": {"max_abs_diff": 0.0, "params_equal": true, "n_fields": 23}, "R4@0.05": {"max_abs_diff": 0.0, "params_equal": true, "n_fields": 23}}.
- T4 table-vs-direct count checks: {'n': 36, 'bad': 0}.
- Val successes lost by the forced k = 2 refusal alone (T1-T4), per fold: {'seen_0': '10/169 = 5.9 %', 'seen_1': '10/170 = 5.9 %', 'seen_2': '5/157 = 3.2 %', 'seen_3': '8/164 = 4.9 %', 'seen_4': '7/161 = 4.3 %'}; where this exceeds the budget no grid point is feasible and the rule does nothing in that fold (rep_decision convention, 0 / 0): folds 0 and 2 at 5 %. R3 / R4 / T4s can avoid it (R3: replicate gate off; R4 / T4s: STAC-only level for k = 2).
- A4 reproduction and own-vs-imported statistic checks: see Pair counts above.
- Run time 20 s.

