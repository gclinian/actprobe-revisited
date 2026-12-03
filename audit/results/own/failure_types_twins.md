# Twins: same task and initial state, noise seeds 0 and 1 (F-types B)

Built 2026-11-20 10:56 by scripts/owntypes_twins.py from labels_v3 (4000 episodes). Twin pairs: 2000 (both succeed 1513, discordant 252, both fail 235); episodes without a twin: 0. Types with < 15 failures overall are merged into `other` for the merged-type statistics.

| suite | pairs | both succeed | discordant | both fail |
|---|---|---|---|---|
| libero_10 | 500 | 294 | 100 | 106 |
| libero_spatial | 500 | 358 | 70 | 72 |
| libero_goal | 500 | 408 | 58 | 34 |
| libero_object | 500 | 453 | 24 | 23 |


## B1: do both-fail twins fail in the same way?


**raw v3 type** (235 both-fail pairs in 32 tasks): observed agreement 0.643 [0.583, 0.706], expected under independence within task 0.466, kappa 0.331 [0.225, 0.443] (95 % bootstrap over pairs, 2000 resamples; p_e per pair from the task's failure-type distribution incl. the pair itself).

| seed 0 \ seed 1 | articulation_fail | carry_no_place | fixture_collision | grasp_fail | lost_object | misplace | no_engage | other | slow | stall | undone | wrong_object | total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| articulation_fail | 8 |  |  |  |  |  |  |  |  |  |  |  | 8 |
| carry_no_place |  |  |  | 1 | 1 |  |  |  |  | 1 |  |  | 3 |
| fixture_collision |  |  | 3 |  |  |  |  |  |  |  |  | 2 | 5 |
| grasp_fail | 1 | 2 | 3 | 104 | 3 | 11 | 1 |  | 4 |  |  | 9 | 138 |
| lost_object |  | 1 |  | 5 | 4 | 3 |  |  | 1 |  | 1 | 2 | 17 |
| misplace |  | 2 |  | 7 |  | 18 |  |  |  |  | 1 | 3 | 31 |
| no_engage |  |  |  |  | 1 |  | 3 |  |  |  |  |  | 4 |
| other |  |  |  | 1 |  |  |  | 1 |  |  | 1 |  | 3 |
| slow |  |  |  | 3 |  |  |  |  |  |  |  | 1 | 4 |
| stall |  |  |  |  |  |  |  |  |  | 3 |  |  | 3 |
| undone |  |  |  |  |  | 1 |  |  |  |  | 1 |  | 2 |
| wrong_object | 1 |  |  | 8 | 1 | 1 |  |  |  |  |  | 6 | 17 |
| total | 10 | 5 | 6 | 129 | 10 | 34 | 4 | 1 | 5 | 4 | 4 | 23 | 235 |


**merged type** (235 both-fail pairs in 32 tasks): observed agreement 0.647 [0.591, 0.706], expected under independence within task 0.469, kappa 0.335 [0.234, 0.445] (95 % bootstrap over pairs, 2000 resamples; p_e per pair from the task's failure-type distribution incl. the pair itself).

| seed 0 \ seed 1 | articulation_fail | carry_no_place | grasp_fail | lost_object | misplace | other | slow | wrong_object | total |
|---|---|---|---|---|---|---|---|---|---|
| articulation_fail | 8 |  |  |  |  |  |  |  | 8 |
| carry_no_place |  |  | 1 | 1 |  | 1 |  |  | 3 |
| grasp_fail | 1 | 2 | 104 | 3 | 11 | 4 | 4 | 9 | 138 |
| lost_object |  | 1 | 5 | 4 | 3 | 1 | 1 | 2 | 17 |
| misplace |  | 2 | 7 |  | 18 | 1 |  | 3 | 31 |
| other |  |  | 1 | 1 | 1 | 12 |  | 2 | 17 |
| slow |  |  | 3 |  |  |  |  | 1 | 4 |
| wrong_object | 1 |  | 8 | 1 | 1 |  |  | 6 | 17 |
| total | 10 | 5 | 129 | 10 | 34 | 19 | 5 | 23 | 235 |


Per suite (merged types):

| suite | both-fail pairs | observed | expected | kappa |
|---|---|---|---|---|
| libero_10 | 106 | 0.708 | 0.469 | 0.449 |
| libero_spatial | 72 | 0.417 | 0.383 | 0.054 |
| libero_goal | 34 | 0.735 | 0.417 | 0.546 |
| libero_object | 23 | 0.957 | 0.810 | 0.771 |


**v3 type / sub-type** (235 both-fail pairs in 32 tasks): observed agreement 0.532 [0.468, 0.591], expected under independence within task 0.370, kappa 0.257 [0.160, 0.349] (95 % bootstrap over pairs, 2000 resamples; p_e per pair from the task's failure-type distribution incl. the pair itself).


**Same-type both-fail pairs** (151 pairs; 124 with t_event in both): |t_event(seed 0) - t_event(seed 1)| in calls, median [q25, q75] = 0.00 [0.00, 2.00]; within 2 calls: 96/124.


| type | pairs | with both t_event | |dt| calls median [q25, q75] | |dt| <= 2 calls | same focus predicate (same goal object) | same wrong object / fixture (where named) |
|---|---|---|---|---|---|---|
| articulation_fail | 8 | 0 | - | - | 8/8 | - |
| fixture_collision | 3 | 3 | 1.00 [0.50, 1.00] | 3/3 | 3/3 | 3/3 |
| grasp_fail | 104 | 89 | 0.00 [0.00, 3.00] | 66/89 | 101/104 | - |
| lost_object | 4 | 4 | 3.00 [1.50, 5.50] | 2/4 | 4/4 | - |
| misplace | 18 | 18 | 1.00 [0.00, 1.00] | 17/18 | 18/18 | - |
| no_engage | 3 | 0 | - | - | 3/3 | - |
| other | 1 | 0 | - | - | 1/1 | - |
| stall | 3 | 3 | 1.00 [0.50, 4.00] | 2/3 | 3/3 | - |
| undone | 1 | 1 | 22.00 [22.00, 22.00] | 0/1 | 1/1 | - |
| wrong_object | 6 | 6 | 0.00 [0.00, 0.00] | 6/6 | 6/6 | 6/6 |


## B2: systematic (both twins fail) vs chance (discordant) failures

Cell = % of systematic failures / % of chance failures with that (merged) type. Systematic = both members of the 235 both-fail pairs; chance = the failing member of the 252 discordant pairs.


| suite | n systematic | n chance | grasp_fail | misplace | lost_object | wrong_object | carry_no_place | articulation_fail | slow | other |
|---|---|---|---|---|---|---|---|---|---|---|
| libero_10 | 212 | 100 | 60 / 52 | 14 / 12 | 7 / 12 | 5 / 2 | 3 / 7 | 1 / 4 | 2 / 5 | 8 / 6 |
| libero_spatial | 144 | 70 | 48 / 41 | 17 / 41 | 2 / 6 | 19 / 3 | 1 / 3 | 0 / 0 | 3 / 1 | 9 / 4 |
| libero_goal | 68 | 58 | 40 / 34 | 15 / 28 | 13 / 10 | 1 / 3 | 0 / 10 | 22 / 5 | 0 / 2 | 9 / 7 |
| libero_object | 46 | 24 | 96 / 67 | 0 / 0 | 2 / 21 | 2 / 0 | 0 / 8 | 0 / 0 | 0 / 4 | 0 / 0 |
| ALL | 470 | 252 | 57 / 46 | 14 / 23 | 6 / 11 | 9 / 2 | 2 / 7 | 4 / 3 | 2 / 3 | 8 / 5 |


Test (one failure per both-fail pair = seed 0 member, 235, vs 252 chance failures; merged types): chi-square = 28.12, dof 7, p = 0.000209; permutation p (labels permuted within task, 2000 permutations, same statistic) = 0.004.


t_event / step limit (median [q25, q75]) by group:

| group | type | failures | with t_event | t_event / limit |
|---|---|---|---|---|
| systematic | grasp_fail | 267 | 243 | 0.25 [0.20, 0.38] |
| systematic | misplace | 65 | 65 | 0.46 [0.28, 0.61] |
| systematic | lost_object | 27 | 27 | 0.47 [0.31, 0.62] |
| systematic | wrong_object | 40 | 40 | 0.20 [0.15, 0.36] |
| systematic | carry_no_place | 8 | 0 | - |
| systematic | articulation_fail | 18 | 0 | - |
| systematic | slow | 9 | 0 | - |
| systematic | other | 36 | 24 | 0.24 [0.19, 0.44] |
| systematic | ALL | 470 | 399 | 0.27 [0.21, 0.46] |
| chance | grasp_fail | 117 | 108 | 0.25 [0.21, 0.38] |
| chance | misplace | 57 | 54 | 0.49 [0.41, 0.56] |
| chance | lost_object | 27 | 27 | 0.31 [0.28, 0.39] |
| chance | wrong_object | 6 | 6 | 0.13 [0.10, 0.38] |
| chance | carry_no_place | 17 | 0 | - |
| chance | articulation_fail | 7 | 0 | - |
| chance | slow | 8 | 0 | - |
| chance | other | 13 | 8 | 0.37 [0.21, 0.43] |
| chance | ALL | 252 | 203 | 0.32 [0.23, 0.47] |


## B3: within-twin AUROC for discordant pairs (failing twin scores higher)

Cell = share of discordant pairs with the failing twin's score-so-far higher at K calls (ties 0.5) [95 % bootstrap over pairs] n = pairs whose successful twin is still running at K. 25% = floor(0.25 x limit / 10) calls.


| detector | failing twin's type | discordant pairs | K=5 | K=10 | K=20 | K=25% |
|---|---|---|---|---|---|---|
| stac_single | grasp_fail | 117 | 0.50 [0.41, 0.59] n117 | 0.75 [0.67, 0.83] n106 | 0.68 [0.56, 0.81] n57 | 0.62 [0.54, 0.71] n117 |
| stac_single | misplace | 57 | 0.60 [0.46, 0.72] n57 | 0.66 [0.51, 0.79] n47 | 0.54 [0.31, 0.77] n13 | 0.54 [0.42, 0.67] n57 |
| stac_single | lost_object | 27 | 0.67 [0.48, 0.85] n27 | 0.61 [0.39, 0.83] n23 | 0.80 [0.50, 1.00] n10 | 0.56 [0.37, 0.74] n27 |
| stac_single | wrong_object | 6 | 0.33 [0.00, 0.67] n6 | 0.75 [0.25, 1.00] n4 | 0.50 [0.00, 1.00] n2 | 0.67 [0.33, 1.00] n6 |
| stac_single | carry_no_place | 17 | 0.53 [0.29, 0.76] n17 | 0.69 [0.44, 0.88] n16 | 0.38 [0.00, 0.75] n8 | 0.71 [0.47, 0.88] n17 |
| stac_single | articulation_fail | 7 | 0.71 [0.29, 1.00] n7 | 0.86 [0.57, 1.00] n7 | 1.00 [1.00, 1.00] n4 | 0.86 [0.57, 1.00] n7 |
| stac_single | slow | 8 | 0.50 [0.12, 0.88] n8 | 0.62 [0.25, 0.88] n8 | 0.57 [0.14, 0.86] n7 | 0.50 [0.12, 0.88] n8 |
| stac_single | other | 13 | 0.77 [0.54, 1.00] n13 | 0.69 [0.46, 0.92] n13 | 0.67 [0.33, 1.00] n6 | 0.85 [0.62, 1.00] n13 |
| stac_single | ALL | 252 | 0.56 [0.50, 0.62] n252 | 0.71 [0.65, 0.77] n224 | 0.65 [0.56, 0.74] n107 | 0.62 [0.56, 0.68] n252 |
| stac_energy | grasp_fail | 117 | 0.52 [0.43, 0.61] n117 | 0.75 [0.67, 0.83] n106 | 0.63 [0.51, 0.75] n57 | 0.60 [0.50, 0.68] n117 |
| stac_energy | misplace | 57 | 0.60 [0.47, 0.72] n57 | 0.62 [0.49, 0.74] n47 | 0.62 [0.38, 0.85] n13 | 0.63 [0.49, 0.75] n57 |
| stac_energy | lost_object | 27 | 0.59 [0.41, 0.78] n27 | 0.57 [0.35, 0.74] n23 | 0.80 [0.50, 1.00] n10 | 0.48 [0.30, 0.67] n27 |
| stac_energy | wrong_object | 6 | 0.50 [0.17, 0.83] n6 | 0.75 [0.25, 1.00] n4 | 0.50 [0.00, 1.00] n2 | 0.83 [0.50, 1.00] n6 |
| stac_energy | carry_no_place | 17 | 0.71 [0.47, 0.88] n17 | 0.62 [0.38, 0.88] n16 | 0.25 [0.00, 0.62] n8 | 0.65 [0.41, 0.88] n17 |
| stac_energy | articulation_fail | 7 | 0.71 [0.43, 1.00] n7 | 0.86 [0.57, 1.00] n7 | 1.00 [1.00, 1.00] n4 | 0.86 [0.57, 1.00] n7 |
| stac_energy | slow | 8 | 0.50 [0.12, 0.88] n8 | 0.38 [0.12, 0.75] n8 | 0.71 [0.43, 1.00] n7 | 0.62 [0.25, 0.88] n8 |
| stac_energy | other | 13 | 0.54 [0.23, 0.77] n13 | 0.77 [0.54, 1.00] n13 | 0.67 [0.33, 1.00] n6 | 0.62 [0.38, 0.85] n13 |
| stac_energy | ALL | 252 | 0.56 [0.50, 0.62] n252 | 0.69 [0.62, 0.75] n224 | 0.64 [0.54, 0.72] n107 | 0.61 [0.55, 0.67] n252 |
| samp_var | grasp_fail | 117 | 0.52 [0.43, 0.61] n117 | 0.73 [0.64, 0.81] n106 | 0.56 [0.44, 0.68] n57 | 0.64 [0.56, 0.73] n117 |
| samp_var | misplace | 57 | 0.53 [0.40, 0.65] n57 | 0.45 [0.30, 0.60] n47 | 0.23 [0.00, 0.46] n13 | 0.48 [0.35, 0.61] n57 |
| samp_var | lost_object | 27 | 0.61 [0.43, 0.78] n27 | 0.61 [0.39, 0.78] n23 | 0.80 [0.50, 1.00] n10 | 0.59 [0.41, 0.78] n27 |
| samp_var | wrong_object | 6 | 0.50 [0.17, 0.83] n6 | 0.50 [0.00, 1.00] n4 | 0.00 [0.00, 0.00] n2 | 0.83 [0.50, 1.00] n6 |
| samp_var | carry_no_place | 17 | 0.59 [0.35, 0.82] n17 | 0.69 [0.44, 0.94] n16 | 0.75 [0.50, 1.00] n8 | 0.76 [0.53, 0.94] n17 |
| samp_var | articulation_fail | 7 | 0.57 [0.29, 0.86] n7 | 0.71 [0.43, 1.00] n7 | 0.25 [0.00, 0.75] n4 | 0.43 [0.14, 0.86] n7 |
| samp_var | slow | 8 | 0.50 [0.12, 0.88] n8 | 0.62 [0.25, 0.88] n8 | 0.43 [0.14, 0.86] n7 | 0.50 [0.12, 0.88] n8 |
| samp_var | other | 13 | 0.46 [0.15, 0.69] n13 | 0.58 [0.31, 0.81] n13 | 0.33 [0.00, 0.67] n6 | 0.58 [0.31, 0.85] n13 |
| samp_var | ALL | 252 | 0.53 [0.47, 0.59] n252 | 0.64 [0.57, 0.70] n224 | 0.51 [0.42, 0.61] n107 | 0.60 [0.54, 0.66] n252 |
| tce | grasp_fail | 117 | 0.54 [0.45, 0.63] n117 | 0.71 [0.61, 0.79] n106 | 0.70 [0.58, 0.82] n57 | 0.61 [0.52, 0.70] n117 |
| tce | misplace | 57 | 0.56 [0.42, 0.68] n57 | 0.64 [0.51, 0.77] n47 | 0.62 [0.38, 0.85] n13 | 0.53 [0.39, 0.65] n57 |
| tce | lost_object | 27 | 0.52 [0.33, 0.70] n27 | 0.70 [0.48, 0.87] n23 | 0.70 [0.40, 1.00] n10 | 0.52 [0.33, 0.70] n27 |
| tce | wrong_object | 6 | 0.83 [0.50, 1.00] n6 | 0.75 [0.25, 1.00] n4 | 0.50 [0.00, 1.00] n2 | 0.83 [0.50, 1.00] n6 |
| tce | carry_no_place | 17 | 0.65 [0.41, 0.88] n17 | 0.81 [0.62, 1.00] n16 | 0.62 [0.25, 0.88] n8 | 0.76 [0.53, 0.94] n17 |
| tce | articulation_fail | 7 | 0.57 [0.14, 0.86] n7 | 0.71 [0.43, 1.00] n7 | 0.50 [0.00, 1.00] n4 | 0.71 [0.43, 1.00] n7 |
| tce | slow | 8 | 0.50 [0.12, 0.88] n8 | 0.50 [0.12, 0.88] n8 | 0.43 [0.14, 0.86] n7 | 0.50 [0.12, 0.88] n8 |
| tce | other | 13 | 0.62 [0.38, 0.85] n13 | 0.85 [0.62, 1.00] n13 | 0.83 [0.50, 1.00] n6 | 0.85 [0.62, 1.00] n13 |
| tce | ALL | 252 | 0.56 [0.50, 0.62] n252 | 0.70 [0.64, 0.76] n224 | 0.66 [0.57, 0.75] n107 | 0.61 [0.54, 0.67] n252 |


## B4: failing minus successful twin around the failing twin's event (discordant pairs)

Cell = share of pairs with failing - successful > 0 (median difference, real action units^2) n = pairs with both twins running at that call. Offsets in calls relative to the failing twin's event call.


| series | failing twin's type | pairs with t_event | d=-5 | d=-4 | d=-3 | d=-2 | d=-1 | d=+0 | d=+1 | d=+2 | d=+3 | d=+4 | d=+5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tce (per call) | grasp_fail | 108 | 0.42 (+0.000) n92 | 0.50 (+0.000) n107 | 0.54 (+0.000) n108 | 0.59 (+0.000) n108 | 0.59 (+0.001) n107 | 0.62 (+0.001) n106 | 0.83 (+0.066) n106 | 0.83 (+0.103) n101 | 0.88 (+0.098) n95 | 0.85 (+0.050) n85 | 0.84 (+0.060) n74 |
| tce (per call) | misplace | 54 | 0.54 (+0.000) n52 | 0.48 (-0.000) n52 | 0.56 (+0.000) n50 | 0.62 (+0.006) n47 | 0.54 (+0.014) n37 | 0.58 (+0.001) n24 | 0.31 (-0.031) n16 | 0.21 (-0.009) n14 | 0.33 (-0.013) n12 | 0.36 (-0.015) n11 | 0.20 (-0.013) n10 |
| tce (per call) | lost_object | 27 | 0.60 (+0.000) n25 | 0.46 (-0.000) n24 | 0.33 (-0.001) n24 | 0.48 (-0.000) n23 | 0.50 (+0.000) n22 | 0.57 (+0.000) n21 | 0.89 (+0.223) n18 | 0.87 (+0.184) n15 | 0.86 (+0.099) n14 | 0.67 (+0.065) n12 | 0.90 (+0.020) n10 |
| tce (per call) | wrong_object | 6 | 0.50 (+0.122) n2 | 0.67 (+0.005) n3 | 0.00 (+0.000) n5 | 0.80 (+0.001) n5 | 0.60 (+0.000) n5 | 0.80 (+0.000) n5 | 0.80 (+0.002) n5 | 0.80 (+0.261) n5 | 1.00 (+0.173) n5 | 1.00 (+0.163) n5 | 1.00 (+0.235) n5 |
| tce (per call) | carry_no_place | 0 | - | - | - | - | - | - | - | - | - | - | - |
| tce (per call) | articulation_fail | 0 | - | - | - | - | - | - | - | - | - | - | - |
| tce (per call) | slow | 0 | - | - | - | - | - | - | - | - | - | - | - |
| tce (per call) | other | 8 | 0.80 (+0.000) n5 | 0.29 (+0.000) n7 | 0.38 (-0.001) n8 | 0.62 (+0.000) n8 | 0.12 (-0.015) n8 | 0.38 (-0.000) n8 | 0.33 (-0.007) n6 | 0.67 (+0.002) n6 | 0.67 (+0.000) n6 | 1.00 (+0.141) n6 | 0.67 (+0.066) n6 |
| tce (per call) | ALL | 203 | 0.49 (+0.000) n176 | 0.49 (+0.000) n193 | 0.50 (+0.000) n195 | 0.59 (+0.000) n191 | 0.55 (+0.000) n179 | 0.60 (+0.001) n164 | 0.76 (+0.038) n151 | 0.77 (+0.093) n141 | 0.83 (+0.084) n132 | 0.80 (+0.048) n119 | 0.78 (+0.037) n105 |
| stac_single (cumulative) | grasp_fail | 108 | 0.38 (+0.000) n92 | 0.45 (+0.000) n107 | 0.51 (+0.000) n108 | 0.57 (+0.001) n108 | 0.58 (+0.002) n107 | 0.58 (+0.014) n106 | 0.76 (+0.144) n106 | 0.84 (+0.373) n101 | 0.88 (+0.494) n95 | 0.91 (+0.575) n85 | 0.91 (+0.655) n74 |
| stac_single (cumulative) | misplace | 54 | 0.65 (+0.015) n52 | 0.56 (+0.007) n52 | 0.62 (+0.014) n50 | 0.60 (+0.012) n47 | 0.54 (+0.013) n37 | 0.50 (+0.000) n24 | 0.56 (+0.025) n16 | 0.43 (-0.025) n14 | 0.33 (-0.056) n12 | 0.27 (-0.108) n11 | 0.30 (-0.106) n10 |
| stac_single (cumulative) | lost_object | 27 | 0.68 (+0.013) n25 | 0.67 (+0.013) n24 | 0.58 (+0.013) n24 | 0.57 (+0.006) n23 | 0.55 (+0.011) n22 | 0.52 (+0.010) n21 | 0.67 (+0.260) n18 | 0.73 (+0.508) n15 | 0.79 (+0.591) n14 | 0.75 (+0.562) n12 | 0.70 (+0.617) n10 |
| stac_single (cumulative) | wrong_object | 6 | 0.50 (+0.448) n2 | 0.33 (+0.000) n3 | 0.00 (+0.000) n5 | 0.60 (+0.000) n5 | 0.60 (+0.000) n5 | 0.60 (+0.001) n5 | 0.80 (+0.012) n5 | 0.80 (+0.311) n5 | 1.00 (+0.428) n5 | 1.00 (+0.706) n5 | 1.00 (+0.951) n5 |
| stac_single (cumulative) | carry_no_place | 0 | - | - | - | - | - | - | - | - | - | - | - |
| stac_single (cumulative) | articulation_fail | 0 | - | - | - | - | - | - | - | - | - | - | - |
| stac_single (cumulative) | slow | 0 | - | - | - | - | - | - | - | - | - | - | - |
| stac_single (cumulative) | other | 8 | 1.00 (+0.018) n5 | 0.43 (+0.000) n7 | 0.38 (-0.001) n8 | 0.25 (-0.004) n8 | 0.25 (-0.016) n8 | 0.38 (-0.011) n8 | 0.33 (-0.030) n6 | 0.33 (-0.027) n6 | 0.33 (-0.019) n6 | 0.67 (+0.185) n6 | 0.67 (+0.315) n6 |
| stac_single (cumulative) | ALL | 203 | 0.52 (+0.000) n176 | 0.50 (+0.000) n193 | 0.53 (+0.001) n195 | 0.57 (+0.002) n191 | 0.55 (+0.001) n179 | 0.55 (+0.004) n164 | 0.72 (+0.075) n151 | 0.77 (+0.343) n141 | 0.80 (+0.432) n132 | 0.82 (+0.458) n119 | 0.82 (+0.569) n105 |
