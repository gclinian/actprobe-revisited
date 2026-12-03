# Failure types x training-free action-space detectors (F-types)

Built 2026-11-20 10:56 by scripts/owntypes_analysis.py (one command: `bash scripts/owntypes_pipeline.sh`). Episodes: 4000 with labels_v3 + detector features (722 failures). **Interim unless the campaign shows 4000/4000.** Types with < 15 failures over all suites are merged into `other`. `*` = fewer than 100 within-task pairs. One policy call = 10 env steps = 0.5 s (LIBERO control_freq 20 Hz). All detectors in real action units (chunks_env).

## Episodes and failure types per suite (labels_v3)

| suite | episodes | successes | failures | grasp_fail | misplace | lost_object | wrong_object | articulation_fail | carry_no_place | slow | other | raw types merged into other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| libero_10 | 1000 | 688 | 312 | 179 | 42 | 26 | 12 | 7 | 14 | 9 | 23 | other 6; stall 9; undone 8 |
| libero_spatial | 1000 | 786 | 214 | 98 | 54 | 7 | 30 | 0 | 3 | 6 | 16 | fixture_collision 14; no_engage 2 |
| libero_goal | 1000 | 874 | 126 | 47 | 26 | 15 | 3 | 18 | 6 | 1 | 10 | no_engage 9; stall 1 |
| libero_object | 1000 | 930 | 70 | 60 | 0 | 6 | 1 | 0 | 2 | 1 | 0 |  |
| ALL | 4000 | 3278 | 722 | 384 | 122 | 54 | 46 | 25 | 25 | 17 | 49 | fixture_collision 14; no_engage 11; other 6; stall 10; undone 8 |


## T2: event times (t_event = physical event, never a deadline) relative to the step limit

Cell = median [q25, q75] of t_event / step limit over failures with an event; t_fail (v1 semantics, may be a deadline) for comparison.

t_first_anomaly = first slip / drop of a goal object or first wrong-object / non-goal-fixture contact; t_clock = the task's 90th percentile of successful episode lengths (calls, rounded up) x 10 steps, all successes of the task (tasks without successes: none).


| suite | type | n | with t_event | no_event | t_event / limit | t_first_anomaly / limit | t_clock / limit | t_fail / limit | t_event basis (count) |
|---|---|---|---|---|---|---|---|---|---|
| libero_10 | grasp_fail | 179 | 149 | 30 | 0.38 [0.16, 0.48] | 0.29 [0.13, 0.59] (n=40; earlier than t_event: 12) | 0.70 [0.58, 0.74] (n=179) | 0.65 [0.36, 0.77] | first failed grasp attempt (fingers closed, no carry) (130); no_event: no grasp attempt near the object (30); first grasp slip (release after a carry < 10 steps or < 5 cm from the lift-off point) (19) |
| libero_10 | misplace | 42 | 42 | 0 | 0.29 [0.24, 0.43] | 0.31 [0.26, 0.46] (n=4; earlier than t_event: 3) | 0.58 [0.56, 0.58] (n=42) | 0.29 [0.24, 0.43] | first release of the focus subject away from the target (after a transport) (42) |
| libero_10 | lost_object | 26 | 26 | 0 | 0.45 [0.26, 0.55] | 0.41 [0.26, 0.53] (n=26; earlier than t_event: 1) | 0.64 [0.58, 0.70] (n=26) | 0.45 [0.26, 0.55] | first drop (release mid-air + fall) after a transport (26) |
| libero_10 | wrong_object | 12 | 12 | 0 | 0.09 [0.09, 0.15] | 0.09 [0.09, 0.10] (n=12; earlier than t_event: 1) | 0.74 [0.70, 0.74] (n=12) | 0.15 [0.10, 0.35] | first gripper contact with the wrong object (9); first contact with the wrong object after the last progress (3) |
| libero_10 | articulation_fail | 7 | 0 | 7 | - | 0.38 [0.38, 0.38] (n=1; earlier than t_event: 0) | 0.58 [0.58, 0.61] (n=7) | 0.82 [0.82, 0.87] | no_event: articulation (7) |
| libero_10 | carry_no_place | 14 | 0 | 14 | - | - (n=0; earlier than t_event: 0) | 0.58 [0.58, 0.70] (n=14) | 0.96 [0.60, 0.96] | no_event: carry_no_place (14) |
| libero_10 | slow | 9 | 0 | 9 | - | 0.51 [0.51, 0.51] (n=1; earlier than t_event: 0) | 0.92 [0.74, 0.92] (n=9) | 0.96 [0.96, 0.96] | no_event: slow (9) |
| libero_10 | other | 23 | 17 | 6 | 0.43 [0.29, 0.53] | 0.10 [0.08, 0.31] (n=3; earlier than t_event: 0) | 0.56 [0.56, 0.58] (n=23) | 0.44 [0.32, 0.68] | start of the final stall (9); step after the focus predicate last held (stably) (8); no_event: other (6) |
| libero_spatial | grasp_fail | 98 | 98 | 0 | 0.24 [0.22, 0.29] | 0.18 [0.17, 0.24] (n=35; earlier than t_event: 26) | 1.00 [0.64, 1.00] (n=98) | 0.72 [0.38, 0.82] | first failed grasp attempt (fingers closed, no carry) (89); first grasp slip (release after a carry < 10 steps or < 5 cm from the lift-off point) (9) |
| libero_spatial | misplace | 54 | 54 | 0 | 0.57 [0.50, 0.65] | 0.35 [0.34, 0.63] (n=5; earlier than t_event: 4) | 0.59 [0.45, 0.64] (n=54) | 0.57 [0.50, 0.65] | first release of the focus subject away from the target (after a transport) (54) |
| libero_spatial | lost_object | 7 | 7 | 0 | 0.37 [0.33, 0.55] | 0.35 [0.33, 0.38] (n=7; earlier than t_event: 1) | 0.64 [0.59, 1.00] (n=7) | 0.37 [0.33, 0.55] | first drop (release mid-air + fall) after a transport (7) |
| libero_spatial | wrong_object | 30 | 30 | 0 | 0.20 [0.16, 0.42] | 0.20 [0.16, 0.36] (n=30; earlier than t_event: 3) | 1.00 [1.00, 1.00] (n=30) | 0.43 [0.41, 0.59] | first gripper contact with the wrong (first lifted) object (27); first gripper contact with the wrong object (3) |
| libero_spatial | carry_no_place | 3 | 0 | 3 | - | 0.29 [0.29, 0.29] (n=1; earlier than t_event: 0) | 0.59 [0.59, 0.61] (n=3) | 0.93 [0.82, 0.93] | no_event: carry_no_place (3) |
| libero_spatial | slow | 6 | 0 | 6 | - | 0.98 [0.98, 0.98] (n=1; earlier than t_event: 0) | 0.73 [0.45, 1.00] (n=6) | 0.96 [0.93, 0.99] | no_event: slow (6) |
| libero_spatial | other | 16 | 14 | 2 | 0.18 [0.18, 0.20] | 0.18 [0.18, 0.20] (n=14; earlier than t_event: 0) | 0.64 [0.64, 0.64] (n=16) | 0.18 [0.18, 0.20] | first gripper contact with the fixture that supports / contains the goal object (14); no_event: no goal contact (2) |
| libero_goal | grasp_fail | 47 | 47 | 0 | 0.19 [0.16, 0.30] | 0.40 [0.21, 0.52] (n=28; earlier than t_event: 3) | 0.50 [0.33, 0.53] (n=47) | 0.38 [0.19, 0.84] | first failed grasp attempt (fingers closed, no carry) (40); first grasp slip (release after a carry < 10 steps or < 5 cm from the lift-off point) (7) |
| libero_goal | misplace | 26 | 23 | 3 | 0.45 [0.36, 0.55] | 0.65 [0.50, 0.85] (n=13; earlier than t_event: 0) | 0.50 [0.37, 0.53] (n=26) | 0.50 [0.37, 0.59] | first release of the focus subject away from the target (after a transport) (23); no_event: push task: no release event (3) |
| libero_goal | lost_object | 15 | 15 | 0 | 0.30 [0.29, 0.56] | 0.30 [0.29, 0.56] (n=15; earlier than t_event: 0) | 0.50 [0.50, 0.50] (n=15) | 0.30 [0.29, 0.56] | first drop (release mid-air + fall) after a transport (15) |
| libero_goal | wrong_object | 3 | 3 | 0 | 0.11 [0.11, 0.18] | 0.11 [0.11, 0.18] (n=3; earlier than t_event: 0) | 0.33 [0.33, 0.57] (n=3) | 0.11 [0.11, 0.25] | first gripper contact with the wrong fixture (2); first gripper contact with the wrong (first lifted) object (1) |
| libero_goal | articulation_fail | 18 | 0 | 18 | - | 0.45 [0.31, 0.60] (n=4; earlier than t_event: 0) | 0.80 [0.50, 0.80] (n=18) | 0.96 [0.85, 0.96] | no_event: articulation (18) |
| libero_goal | carry_no_place | 6 | 0 | 6 | - | 0.72 [0.59, 0.75] (n=4; earlier than t_event: 0) | 0.52 [0.50, 0.73] (n=6) | 0.96 [0.96, 0.96] | no_event: carry_no_place (6) |
| libero_goal | slow | 1 | 0 | 1 | - | - (n=0; earlier than t_event: 0) | 0.80 [0.80, 0.80] (n=1) | 0.96 [0.96, 0.96] | no_event: slow (1) |
| libero_goal | other | 10 | 1 | 9 | 0.45 [0.45, 0.45] | - (n=0; earlier than t_event: 0) | 0.42 [0.33, 0.53] (n=10) | 0.30 [0.15, 0.47] | no_event: no goal contact (9); start of the final stall (1) |
| libero_object | grasp_fail | 60 | 57 | 3 | 0.25 [0.21, 0.25] | 0.27 [0.26, 0.30] (n=4; earlier than t_event: 0) | 0.57 [0.54, 0.61] (n=60) | 0.38 [0.35, 0.50] | first failed grasp attempt (fingers closed, no carry) (53); first grasp slip (release after a carry < 10 steps or < 5 cm from the lift-off point) (4); no_event: no grasp attempt near the object (3) |
| libero_object | lost_object | 6 | 6 | 0 | 0.33 [0.31, 0.35] | 0.33 [0.31, 0.35] (n=6; earlier than t_event: 0) | 0.61 [0.58, 0.63] (n=6) | 0.33 [0.31, 0.35] | first drop (release mid-air + fall) after a transport (6) |
| libero_object | wrong_object | 1 | 1 | 0 | 0.54 [0.54, 0.54] | 0.54 [0.54, 0.54] (n=1; earlier than t_event: 0) | 0.64 [0.64, 0.64] (n=1) | 0.69 [0.69, 0.69] | first gripper contact with the wrong (first lifted) object (1) |
| libero_object | carry_no_place | 2 | 0 | 2 | - | - (n=0; earlier than t_event: 0) | 0.57 [0.57, 0.57] (n=2) | 0.97 [0.97, 0.97] | no_event: carry_no_place (2) |
| libero_object | slow | 1 | 0 | 1 | - | - (n=0; earlier than t_event: 0) | 0.57 [0.57, 0.57] (n=1) | 0.97 [0.97, 0.97] | no_event: slow (1) |
| ALL | grasp_fail | 384 | 351 | 33 | 0.25 [0.20, 0.38] | 0.25 [0.17, 0.52] (n=107; earlier than t_event: 41) | 0.64 [0.54, 0.74] (n=384) | 0.52 [0.35, 0.82] | first failed grasp attempt (fingers closed, no carry) (312); first grasp slip (release after a carry < 10 steps or < 5 cm from the lift-off point) (39); no_event: no grasp attempt near the object (33) |
| ALL | misplace | 122 | 119 | 3 | 0.49 [0.33, 0.59] | 0.58 [0.35, 0.79] (n=22; earlier than t_event: 7) | 0.56 [0.50, 0.59] (n=122) | 0.49 [0.34, 0.59] | first release of the focus subject away from the target (after a transport) (119); no_event: push task: no release event (3) |
| ALL | lost_object | 54 | 54 | 0 | 0.37 [0.29, 0.55] | 0.37 [0.29, 0.53] (n=54; earlier than t_event: 2) | 0.61 [0.50, 0.69] (n=54) | 0.37 [0.29, 0.55] | first drop (release mid-air + fall) after a transport (54) |
| ALL | wrong_object | 46 | 46 | 0 | 0.19 [0.15, 0.36] | 0.18 [0.13, 0.33] (n=46; earlier than t_event: 4) | 1.00 [0.74, 1.00] (n=46) | 0.42 [0.20, 0.49] | first gripper contact with the wrong (first lifted) object (29); first gripper contact with the wrong object (12); first contact with the wrong object after the last progress (3); first gripper contact with the wrong fixture (2) |
| ALL | articulation_fail | 25 | 0 | 25 | - | 0.38 [0.34, 0.57] (n=5; earlier than t_event: 0) | 0.64 [0.58, 0.80] (n=25) | 0.91 [0.82, 0.96] | no_event: articulation (25) |
| ALL | carry_no_place | 25 | 0 | 25 | - | 0.72 [0.29, 0.72] (n=5; earlier than t_event: 0) | 0.58 [0.57, 0.70] (n=25) | 0.96 [0.73, 0.96] | no_event: carry_no_place (25) |
| ALL | slow | 17 | 0 | 17 | - | 0.75 [0.63, 0.86] (n=2; earlier than t_event: 0) | 0.92 [0.70, 0.92] (n=17) | 0.96 [0.93, 0.96] | no_event: slow (17) |
| ALL | other | 49 | 32 | 17 | 0.25 [0.19, 0.44] | 0.18 [0.18, 0.20] (n=17; earlier than t_event: 0) | 0.58 [0.56, 0.64] (n=49) | 0.27 [0.18, 0.48] | first gripper contact with the fixture that supports / contains the goal object (14); no_event: no goal contact (11); start of the final stall (10); step after the focus predicate last held (stably) (8); no_event: other (6) |


## T4: same-task AUROC, ALL, K = 10 calls and K = 25 % of the step limit

| type | K | tce | stac_single | neg_acm_exec | samp_var | samp_var_cum | stac_multi | stac_energy | instr_gap | neg_instr_gap | step_index | pairs / tasks / fail / succ at risk |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| grasp_fail | 10 | 0.84 | 0.83 | 0.52 | 0.77 | 0.75 | 0.84 | 0.83 | 0.58 | 0.46 | 0.50 | 20415 / 34 / 384 / 2164 |
| grasp_fail | 25% | 0.74 | 0.74 | 0.47 | 0.68 | 0.66 | 0.74 | 0.73 | 0.56 | 0.46 | 0.50 | 22699 / 34 / 384 / 2694 |
| misplace | 10 | 0.58 | 0.57 | 0.43 | 0.53 | 0.52 | 0.57 | 0.57 | 0.52 | 0.47 | 0.50 | 6359 / 20 / 122 / 1090 |
| misplace | 25% | 0.56 | 0.57 | 0.47 | 0.53 | 0.53 | 0.56 | 0.58 | 0.57 | 0.46 | 0.50 | 7820 / 20 / 122 / 1483 |
| lost_object | 10 | 0.66 | 0.66 | 0.52 | 0.69 | 0.64 | 0.64 | 0.64 | 0.59 | 0.44 | 0.50 | 3165 / 20 / 54 / 1312 |
| lost_object | 25% | 0.63 | 0.65 | 0.46 | 0.66 | 0.64 | 0.62 | 0.61 | 0.46 | 0.50 | 0.50 | 3737 / 20 / 54 / 1514 |
| wrong_object | 10 | 0.81 | 0.85 | 0.56 | 0.74 | 0.79 | 0.85 | 0.84 | 0.58 | 0.42 | 0.50 | 1265 / 8 / 46 / 483 |
| wrong_object | 25% | 0.69 | 0.72 | 0.38 | 0.72 | 0.76 | 0.75 | 0.71 | 0.55 | 0.45 | 0.50 | 1369 / 8 / 46 / 535 |
| articulation_fail | 10 | 0.80 | 0.74 | 0.49 | 0.79 | 0.80 | 0.75 | 0.76 | 0.49 | 0.26 | 0.50 | 1767 / 5 / 25 / 347 |
| articulation_fail | 25% | 0.86 | 0.82 | 0.30 | 0.79 | 0.79 | 0.82 | 0.83 | 0.46 | 0.34 | 0.50 | 2135 / 5 / 25 / 439 |
| carry_no_place | 10 | 0.64 | 0.60 | 0.41 | 0.59 | 0.51 | 0.59 | 0.59 | 0.48 | 0.45 | 0.50 | 1563 / 10 / 25 / 675 |
| carry_no_place | 25% | 0.60 | 0.61 | 0.45 | 0.64 | 0.60 | 0.61 | 0.60 | 0.56 | 0.42 | 0.50 | 1674 / 10 / 25 / 712 |
| slow | 10 | 0.76 | 0.75 | 0.40 | 0.57 | 0.55 | 0.72 | 0.69 | 0.43 | 0.40 | 0.50 | 773 / 8 / 17 / 394 |
| slow | 25% | 0.75 | 0.73 | 0.35 | 0.66 | 0.58 | 0.72 | 0.72 | 0.46 | 0.38 | 0.50 | 895 / 8 / 17 / 500 |
| other | 10 | 0.85 | 0.83 | 0.47 | 0.67 | 0.63 | 0.84 | 0.84 | 0.51 | 0.37 | 0.50 | 2887 / 12 / 49 / 825 |
| other | 25% | 0.67 | 0.69 | 0.35 | 0.51 | 0.49 | 0.69 | 0.71 | 0.48 | 0.36 | 0.50 | 3147 / 12 / 49 / 877 |
| ALL_FAILURES | 10 | 0.77 | 0.76 | 0.49 | 0.70 | 0.68 | 0.76 | 0.76 | 0.55 | 0.44 | 0.50 | 38194 / 38 / 722 / 2456 |
| ALL_FAILURES | 25% | 0.69 | 0.70 | 0.45 | 0.65 | 0.63 | 0.70 | 0.69 | 0.54 | 0.45 | 0.50 | 43476 / 38 / 722 / 3078 |


## T4: same-task AUROC, libero_10, K = 10 calls and K = 25 % of the step limit

| type | K | tce | stac_single | neg_acm_exec | samp_var | samp_var_cum | stac_multi | stac_energy | instr_gap | neg_instr_gap | step_index | pairs / tasks / fail / succ at risk |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| grasp_fail | 10 | 0.74 | 0.72 | 0.50 | 0.69 | 0.66 | 0.72 | 0.71 | 0.52 | 0.52 | 0.50 | 9776 / 9 / 179 / 593 |
| grasp_fail | 25% | 0.72 | 0.74 | 0.49 | 0.71 | 0.67 | 0.74 | 0.74 | 0.51 | 0.52 | 0.50 | 9776 / 9 / 179 / 593 |
| misplace | 10 | 0.55 | 0.53 | 0.42 | 0.53 | 0.49 | 0.53 | 0.56 | 0.58 | 0.44 | 0.50 | 2191 / 6 / 42 / 368 |
| misplace | 25% | 0.58 | 0.57 | 0.31 | 0.53 | 0.49 | 0.56 | 0.58 | 0.59 | 0.45 | 0.50 | 2191 / 6 / 42 / 368 |
| lost_object | 10 | 0.61 | 0.61 | 0.44 | 0.71 | 0.60 | 0.59 | 0.57 | 0.53 | 0.53 | 0.50 | 1763 / 7 / 26 / 455 |
| lost_object | 25% | 0.62 | 0.65 | 0.43 | 0.70 | 0.63 | 0.64 | 0.63 | 0.51 | 0.55 | 0.50 | 1763 / 7 / 26 / 455 |
| wrong_object | 10 | 0.74 | 0.82 | 0.42 | 0.65 | 0.77 | 0.82 | 0.80 | 0.49 | 0.48 | 0.50 | 630 / 2 / 12 / 126 |
| wrong_object | 25% | 0.75 | 0.85 | 0.43 | 0.66 | 0.79 | 0.85 | 0.85 | 0.47 | 0.48 | 0.50 | 630 / 2 / 12 / 126 |
| articulation_fail | 10 | 0.61 | 0.43 | 0.52 | 0.54 | 0.50 | 0.45 | 0.51 | 0.29 | 0.55 | 0.50 | 623 / 2 / 7 / 169 |
| articulation_fail | 25% | 0.62 | 0.44 | 0.52 | 0.57 | 0.56 | 0.45 | 0.50 | 0.41 | 0.55 | 0.50 | 623 / 2 / 7 / 169 |
| carry_no_place | 10 | 0.59 | 0.54 | 0.43 | 0.57 | 0.53 | 0.49 | 0.47 | 0.47 | 0.58 | 0.50 | 834 / 4 / 14 / 255 |
| carry_no_place | 25% | 0.55 | 0.59 | 0.48 | 0.62 | 0.56 | 0.56 | 0.53 | 0.62 | 0.48 | 0.50 | 834 / 4 / 14 / 255 |
| slow | 10 | 0.68 | 0.69 | 0.43 | 0.59 | 0.63 | 0.62 | 0.58 | 0.46 | 0.52 | 0.50 | 458 / 3 / 9 / 152 |
| slow | 25% | 0.76 | 0.80 | 0.35 | 0.69 | 0.64 | 0.76 | 0.75 | 0.53 | 0.52 | 0.50 | 458 / 3 / 9 / 152 |
| other | 10 | 0.71 | 0.67 | 0.42 | 0.50 | 0.44 | 0.69 | 0.71 | 0.43 | 0.44 | 0.50 | 1283 / 6 / 23 / 400 |
| other | 25% | 0.63 | 0.69 | 0.44 | 0.52 | 0.48 | 0.70 | 0.72 | 0.43 | 0.40 | 0.50 | 1283 / 6 / 23 / 400 |
| ALL_FAILURES | 10 | 0.69 | 0.67 | 0.47 | 0.64 | 0.61 | 0.66 | 0.66 | 0.51 | 0.51 | 0.50 | 17558 / 10 / 312 / 688 |
| ALL_FAILURES | 25% | 0.68 | 0.69 | 0.45 | 0.66 | 0.62 | 0.69 | 0.69 | 0.52 | 0.50 | 0.50 | 17558 / 10 / 312 / 688 |


## T4: same-task AUROC, libero_spatial, K = 10 calls and K = 25 % of the step limit

| type | K | tce | stac_single | neg_acm_exec | samp_var | samp_var_cum | stac_multi | stac_energy | instr_gap | neg_instr_gap | step_index | pairs / tasks / fail / succ at risk |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| grasp_fail | 10 | 0.96 | 0.96 | 0.57 | 0.90 | 0.87 | 0.96 | 0.95 | 0.67 | 0.44 | 0.50 | 3382 / 10 / 98 / 584 |
| grasp_fail | 25% | 0.61 | 0.60 | 0.44 | 0.54 | 0.57 | 0.61 | 0.59 | 0.54 | 0.48 | 0.50 | 3972 / 10 / 98 / 786 |
| misplace | 10 | 0.55 | 0.56 | 0.40 | 0.54 | 0.53 | 0.54 | 0.52 | 0.49 | 0.44 | 0.50 | 2899 / 9 / 54 / 503 |
| misplace | 25% | 0.51 | 0.50 | 0.52 | 0.53 | 0.54 | 0.47 | 0.47 | 0.54 | 0.43 | 0.50 | 3495 / 9 / 54 / 689 |
| lost_object | 10 | 0.82 | 0.83 | 0.82 | 0.89 | 0.84 | 0.83 | 0.88 | 0.85 | 0.44 | 0.50 | 345 / 4 / 7 / 252 |
| lost_object | 25% | 0.38 | 0.53 | 0.53 | 0.76 | 0.58 | 0.43 | 0.43 | 0.26 | 0.42 | 0.50 | 361 / 4 / 7 / 268 |
| wrong_object | 10 | 0.84 | 0.81 | 0.66 | 0.77 | 0.73 | 0.81 | 0.80 | 0.68 | 0.47 | 0.50 | 411 / 3 / 30 / 162 |
| wrong_object | 25% | 0.38 | 0.29 | 0.34 | 0.65 | 0.61 | 0.39 | 0.26 | 0.44 | 0.54 | 0.50 | 411 / 3 / 30 / 162 |
| articulation_fail | 10 | - | - | - | - | - | - | - | - | - | - | 0 / 0 / 0 / 0 |
| articulation_fail | 25% | - | - | - | - | - | - | - | - | - | - | 0 / 0 / 0 / 0 |
| carry_no_place | 10 | 0.86 | 0.76 | 0.79 | 0.77 | 0.75 | 0.84 | 0.78 | 0.34 | 0.49 | 0.50 | 228 / 2 / 3 / 145 |
| carry_no_place | 25% | 0.64 | 0.55 | 0.31 | 0.69 | 0.82 | 0.68 | 0.55 | 0.50 | 0.47 | 0.50 | 228 / 2 / 3 / 145 |
| slow | 10 | 0.87 | 0.89 | 0.72 | 0.61 | 0.64 | 0.91 | 0.88 | 0.37 | 0.38 | 0.50 | 145 / 3 / 6 / 72 |
| slow | 25% | 0.66 | 0.67 | 0.51 | 0.56 | 0.55 | 0.66 | 0.71 | 0.58 | 0.33 | 0.50 | 267 / 3 / 6 / 178 |
| other | 10 | 1.00 | 1.00 | 0.58 | 0.91 | 0.88 | 1.00 | 1.00 | 0.56 | 0.42 | 0.50 | 1034 / 2 / 16 / 145 |
| other | 25% | 0.62 | 0.63 | 0.25 | 0.42 | 0.45 | 0.61 | 0.62 | 0.51 | 0.47 | 0.50 | 1034 / 2 / 16 / 145 |
| ALL_FAILURES | 10 | 0.81 | 0.81 | 0.54 | 0.76 | 0.74 | 0.80 | 0.80 | 0.59 | 0.44 | 0.50 | 8444 / 10 / 214 / 584 |
| ALL_FAILURES | 25% | 0.56 | 0.55 | 0.44 | 0.54 | 0.55 | 0.55 | 0.53 | 0.52 | 0.46 | 0.50 | 9768 / 10 / 214 / 786 |


## T4: same-task AUROC, libero_goal, K = 10 calls and K = 25 % of the step limit

| type | K | tce | stac_single | neg_acm_exec | samp_var | samp_var_cum | stac_multi | stac_energy | instr_gap | neg_instr_gap | step_index | pairs / tasks / fail / succ at risk |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| grasp_fail | 10 | 0.81 | 0.81 | 0.49 | 0.80 | 0.73 | 0.81 | 0.82 | 0.75 | 0.31 | 0.50 | 1889 / 7 / 47 / 257 |
| grasp_fail | 25% | 0.83 | 0.81 | 0.57 | 0.77 | 0.72 | 0.82 | 0.80 | 0.52 | 0.49 | 0.50 | 3583 / 7 / 47 / 585 |
| misplace | 10 | 0.68 | 0.67 | 0.53 | 0.50 | 0.53 | 0.72 | 0.71 | 0.50 | 0.58 | 0.50 | 1269 / 5 / 26 / 219 |
| misplace | 25% | 0.62 | 0.68 | 0.58 | 0.52 | 0.55 | 0.70 | 0.75 | 0.60 | 0.52 | 0.50 | 2134 / 5 / 26 / 426 |
| lost_object | 10 | 0.62 | 0.61 | 0.65 | 0.60 | 0.60 | 0.62 | 0.65 | 0.51 | 0.41 | 0.50 | 505 / 4 / 15 / 147 |
| lost_object | 25% | 0.69 | 0.68 | 0.58 | 0.58 | 0.66 | 0.67 | 0.66 | 0.50 | 0.62 | 0.50 | 1061 / 4 / 15 / 333 |
| wrong_object | 10 | 1.00 | 1.00 | 0.96 | 0.99 | 1.00 | 1.00 | 1.00 | 1.00 | 0.04 | 0.50 | 136 / 2 / 3 / 107 |
| wrong_object | 25% | 1.00 | 1.00 | 0.42 | 1.00 | 0.89 | 1.00 | 1.00 | 1.00 | 0.23 | 0.50 | 240 / 2 / 3 / 159 |
| articulation_fail | 10 | 0.91 | 0.91 | 0.47 | 0.92 | 0.96 | 0.91 | 0.90 | 0.60 | 0.10 | 0.50 | 1144 / 3 / 18 / 178 |
| articulation_fail | 25% | 0.96 | 0.97 | 0.21 | 0.88 | 0.88 | 0.97 | 0.97 | 0.48 | 0.25 | 0.50 | 1512 / 3 / 18 / 270 |
| carry_no_place | 10 | 0.79 | 0.80 | 0.25 | 0.47 | 0.42 | 0.80 | 0.79 | 0.65 | 0.06 | 0.50 | 317 / 3 / 6 / 183 |
| carry_no_place | 25% | 0.79 | 0.81 | 0.58 | 0.72 | 0.70 | 0.80 | 0.79 | 0.58 | 0.27 | 0.50 | 428 / 3 / 6 / 220 |
| slow | 10 | 0.88* | 0.96* | 0.01* | 0.09* | 0.12* | 0.97* | 0.97* | 0.03* | 0.03* | 0.50* | 78 / 1 / 1 / 78 |
| slow | 25% | 0.85* | 0.88* | 0.13* | 0.54* | 0.37* | 0.88* | 0.91* | 0.03* | 0.00* | 0.50* | 78 / 1 / 1 / 78 |
| other | 10 | 0.88 | 0.86 | 0.38 | 0.61 | 0.57 | 0.87 | 0.87 | 0.59 | 0.14 | 0.50 | 570 / 4 / 10 / 280 |
| other | 25% | 0.79 | 0.77 | 0.35 | 0.62 | 0.57 | 0.79 | 0.79 | 0.53 | 0.16 | 0.50 | 830 / 4 / 10 / 332 |
| ALL_FAILURES | 10 | 0.80 | 0.79 | 0.49 | 0.70 | 0.69 | 0.81 | 0.81 | 0.62 | 0.30 | 0.50 | 5908 / 10 / 126 / 454 |
| ALL_FAILURES | 25% | 0.79 | 0.79 | 0.49 | 0.70 | 0.69 | 0.80 | 0.81 | 0.54 | 0.43 | 0.50 | 9866 / 10 / 126 / 874 |


## T4: same-task AUROC, libero_object, K = 10 calls and K = 25 % of the step limit

| type | K | tce | stac_single | neg_acm_exec | samp_var | samp_var_cum | stac_multi | stac_energy | instr_gap | neg_instr_gap | step_index | pairs / tasks / fail / succ at risk |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| grasp_fail | 10 | 0.97 | 0.97 | 0.54 | 0.82 | 0.85 | 0.97 | 0.97 | 0.55 | 0.42 | 0.50 | 5368 / 8 / 60 / 730 |
| grasp_fail | 25% | 0.81 | 0.81 | 0.40 | 0.68 | 0.69 | 0.80 | 0.78 | 0.69 | 0.33 | 0.50 | 5368 / 8 / 60 / 730 |
| misplace | 10 | - | - | - | - | - | - | - | - | - | - | 0 / 0 / 0 / 0 |
| misplace | 25% | - | - | - | - | - | - | - | - | - | - | 0 / 0 / 0 / 0 |
| lost_object | 10 | 0.75 | 0.76 | 0.47 | 0.56 | 0.66 | 0.71 | 0.68 | 0.69 | 0.17 | 0.50 | 552 / 5 / 6 / 458 |
| lost_object | 25% | 0.73 | 0.71 | 0.28 | 0.61 | 0.65 | 0.63 | 0.52 | 0.39 | 0.18 | 0.50 | 552 / 5 / 6 / 458 |
| wrong_object | 10 | 0.85* | 1.00* | 0.55* | 0.75* | 0.90* | 1.00* | 1.00* | 0.05* | 0.42* | 0.50* | 88 / 1 / 1 / 88 |
| wrong_object | 25% | 0.93* | 1.00* | 0.12* | 0.80* | 0.86* | 1.00* | 0.99* | 0.33* | 0.43* | 0.50* | 88 / 1 / 1 / 88 |
| articulation_fail | 10 | - | - | - | - | - | - | - | - | - | - | 0 / 0 / 0 / 0 |
| articulation_fail | 25% | - | - | - | - | - | - | - | - | - | - | 0 / 0 / 0 / 0 |
| carry_no_place | 10 | 0.36 | 0.36 | 0.13 | 0.66 | 0.33 | 0.39 | 0.58 | 0.44 | 0.43 | 0.50 | 184 / 1 / 2 / 92 |
| carry_no_place | 25% | 0.36 | 0.30 | 0.14 | 0.45 | 0.29 | 0.30 | 0.49 | 0.32 | 0.43 | 0.50 | 184 / 1 / 2 / 92 |
| slow | 10 | 0.85* | 0.65* | 0.02* | 0.82* | 0.36* | 0.68* | 0.66* | 0.73* | 0.12* | 0.50* | 92 / 1 / 1 / 92 |
| slow | 25% | 0.87* | 0.40* | 0.02* | 0.84* | 0.52* | 0.51* | 0.41* | 0.15* | 0.12* | 0.50* | 92 / 1 / 1 / 92 |
| other | 10 | - | - | - | - | - | - | - | - | - | - | 0 / 0 / 0 / 0 |
| other | 25% | - | - | - | - | - | - | - | - | - | - | 0 / 0 / 0 / 0 |
| ALL_FAILURES | 10 | 0.93 | 0.93 | 0.51 | 0.79 | 0.81 | 0.93 | 0.93 | 0.55 | 0.39 | 0.50 | 6284 / 8 / 70 / 730 |
| ALL_FAILURES | 25% | 0.79 | 0.78 | 0.37 | 0.68 | 0.67 | 0.77 | 0.75 | 0.64 | 0.32 | 0.50 | 6284 / 8 / 70 / 730 |


## T4 (all suites), all K

| type | K | tce | stac_single | neg_acm_exec | samp_var | samp_var_cum | stac_multi | stac_energy | instr_gap | neg_instr_gap | step_index | pairs / tasks / fail / succ at risk |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| grasp_fail | 5 | 0.58 | 0.55 | 0.46 | 0.52 | 0.52 | 0.55 | 0.54 | 0.47 | 0.50 | 0.50 | 22699 / 34 / 384 / 2694 |
| grasp_fail | 10 | 0.84 | 0.83 | 0.52 | 0.77 | 0.75 | 0.84 | 0.83 | 0.58 | 0.46 | 0.50 | 20415 / 34 / 384 / 2164 |
| grasp_fail | 20 | 0.76 | 0.79 | 0.51 | 0.74 | 0.73 | 0.79 | 0.79 | 0.61 | 0.50 | 0.50 | 9687 / 22 / 310 / 564 |
| grasp_fail | 25% | 0.74 | 0.74 | 0.47 | 0.68 | 0.66 | 0.74 | 0.73 | 0.56 | 0.46 | 0.50 | 22699 / 34 / 384 / 2694 |
| grasp_fail | all | 0.96 | 1.00 | 0.63 | 0.95 | 0.99 | 1.00 | 1.00 | 0.88 | 0.46 | 1.00 | 22699 / 34 / 384 / 2694 |
| misplace | 5 | 0.54 | 0.54 | 0.50 | 0.51 | 0.52 | 0.52 | 0.52 | 0.55 | 0.45 | 0.50 | 7820 / 20 / 122 / 1483 |
| misplace | 10 | 0.58 | 0.57 | 0.43 | 0.53 | 0.52 | 0.57 | 0.57 | 0.52 | 0.47 | 0.50 | 6359 / 20 / 122 / 1090 |
| misplace | 20 | 0.64 | 0.64 | 0.42 | 0.58 | 0.56 | 0.64 | 0.65 | 0.60 | 0.53 | 0.50 | 2292 / 14 / 103 / 383 |
| misplace | 25% | 0.56 | 0.57 | 0.47 | 0.53 | 0.53 | 0.56 | 0.58 | 0.57 | 0.46 | 0.50 | 7820 / 20 / 122 / 1483 |
| misplace | all | 0.92 | 0.96 | 0.91 | 0.89 | 0.95 | 0.96 | 0.97 | 0.76 | 0.89 | 1.00 | 7820 / 20 / 122 / 1483 |
| lost_object | 5 | 0.52 | 0.54 | 0.47 | 0.58 | 0.55 | 0.51 | 0.49 | 0.44 | 0.48 | 0.50 | 3737 / 20 / 54 / 1514 |
| lost_object | 10 | 0.66 | 0.66 | 0.52 | 0.69 | 0.64 | 0.64 | 0.64 | 0.59 | 0.44 | 0.50 | 3165 / 20 / 54 / 1312 |
| lost_object | 20 | 0.74 | 0.79 | 0.46 | 0.71 | 0.72 | 0.79 | 0.77 | 0.67 | 0.50 | 0.50 | 1721 / 15 / 48 / 416 |
| lost_object | 25% | 0.63 | 0.65 | 0.46 | 0.66 | 0.64 | 0.62 | 0.61 | 0.46 | 0.50 | 0.50 | 3737 / 20 / 54 / 1514 |
| lost_object | all | 0.91 | 0.98 | 0.77 | 0.90 | 0.97 | 0.98 | 0.98 | 0.92 | 0.68 | 1.00 | 3737 / 20 / 54 / 1514 |
| wrong_object | 5 | 0.64 | 0.54 | 0.38 | 0.56 | 0.57 | 0.56 | 0.49 | 0.58 | 0.45 | 0.50 | 1369 / 8 / 46 / 535 |
| wrong_object | 10 | 0.81 | 0.85 | 0.56 | 0.74 | 0.79 | 0.85 | 0.84 | 0.58 | 0.42 | 0.50 | 1265 / 8 / 46 / 483 |
| wrong_object | 20 | 0.85 | 0.90 | 0.37 | 0.76 | 0.84 | 0.89 | 0.85 | 0.62 | 0.50 | 0.50 | 703 / 5 / 40 / 149 |
| wrong_object | 25% | 0.69 | 0.72 | 0.38 | 0.72 | 0.76 | 0.75 | 0.71 | 0.55 | 0.45 | 0.50 | 1369 / 8 / 46 / 535 |
| wrong_object | all | 0.92 | 0.97 | 0.66 | 0.94 | 0.99 | 0.97 | 0.97 | 0.95 | 0.32 | 0.99 | 1369 / 8 / 46 / 535 |
| articulation_fail | 5 | 0.77 | 0.78 | 0.34 | 0.68 | 0.67 | 0.78 | 0.75 | 0.46 | 0.36 | 0.50 | 2135 / 5 / 25 / 439 |
| articulation_fail | 10 | 0.80 | 0.74 | 0.49 | 0.79 | 0.80 | 0.75 | 0.76 | 0.49 | 0.26 | 0.50 | 1767 / 5 / 25 / 347 |
| articulation_fail | 20 | 0.83 | 0.88 | 0.62 | 0.87 | 0.87 | 0.86 | 0.86 | 0.52 | 0.45 | 0.50 | 819 / 4 / 21 / 187 |
| articulation_fail | 25% | 0.86 | 0.82 | 0.30 | 0.79 | 0.79 | 0.82 | 0.83 | 0.46 | 0.34 | 0.50 | 2135 / 5 / 25 / 439 |
| articulation_fail | all | 0.94 | 0.98 | 0.68 | 0.88 | 0.98 | 0.98 | 0.99 | 0.74 | 0.44 | 1.00 | 2135 / 5 / 25 / 439 |
| carry_no_place | 5 | 0.53 | 0.53 | 0.51 | 0.45 | 0.48 | 0.52 | 0.56 | 0.38 | 0.48 | 0.50 | 1674 / 10 / 25 / 712 |
| carry_no_place | 10 | 0.64 | 0.60 | 0.41 | 0.59 | 0.51 | 0.59 | 0.59 | 0.48 | 0.45 | 0.50 | 1563 / 10 / 25 / 675 |
| carry_no_place | 20 | 0.58 | 0.61 | 0.56 | 0.56 | 0.49 | 0.56 | 0.55 | 0.55 | 0.53 | 0.50 | 742 / 9 / 24 / 207 |
| carry_no_place | 25% | 0.60 | 0.61 | 0.45 | 0.64 | 0.60 | 0.61 | 0.60 | 0.56 | 0.42 | 0.50 | 1674 / 10 / 25 / 712 |
| carry_no_place | all | 0.85 | 0.96 | 0.72 | 0.80 | 0.92 | 0.96 | 0.97 | 0.72 | 0.48 | 1.00 | 1674 / 10 / 25 / 712 |
| slow | 5 | 0.59 | 0.55 | 0.45 | 0.54 | 0.44 | 0.53 | 0.60 | 0.41 | 0.43 | 0.50 | 895 / 8 / 17 / 500 |
| slow | 10 | 0.76 | 0.75 | 0.40 | 0.57 | 0.55 | 0.72 | 0.69 | 0.43 | 0.40 | 0.50 | 773 / 8 / 17 / 394 |
| slow | 20 | 0.68 | 0.81 | 0.44 | 0.65 | 0.67 | 0.78 | 0.79 | 0.26 | 0.52 | 0.50 | 485 / 7 / 16 / 174 |
| slow | 25% | 0.75 | 0.73 | 0.35 | 0.66 | 0.58 | 0.72 | 0.72 | 0.46 | 0.38 | 0.50 | 895 / 8 / 17 / 500 |
| slow | all | 0.86 | 0.97 | 0.62 | 0.79 | 0.83 | 0.97 | 0.99 | 0.68 | 0.41 | 1.00 | 895 / 8 / 17 / 500 |
| other | 5 | 0.62 | 0.62 | 0.36 | 0.47 | 0.48 | 0.63 | 0.64 | 0.57 | 0.39 | 0.50 | 3147 / 12 / 49 / 877 |
| other | 10 | 0.85 | 0.83 | 0.47 | 0.67 | 0.63 | 0.84 | 0.84 | 0.51 | 0.37 | 0.50 | 2887 / 12 / 49 / 825 |
| other | 20 | 0.66 | 0.76 | 0.48 | 0.55 | 0.53 | 0.77 | 0.81 | 0.48 | 0.36 | 0.50 | 1322 / 10 / 30 / 420 |
| other | 25% | 0.67 | 0.69 | 0.35 | 0.51 | 0.49 | 0.69 | 0.71 | 0.48 | 0.36 | 0.50 | 3147 / 12 / 49 / 877 |
| other | all | 0.94 | 0.97 | 0.67 | 0.86 | 0.94 | 0.97 | 0.98 | 0.76 | 0.56 | 1.00 | 3147 / 12 / 49 / 877 |
| ALL_FAILURES | 5 | 0.58 | 0.56 | 0.45 | 0.53 | 0.52 | 0.56 | 0.55 | 0.49 | 0.47 | 0.50 | 43476 / 38 / 722 / 3078 |
| ALL_FAILURES | 10 | 0.77 | 0.76 | 0.49 | 0.70 | 0.68 | 0.76 | 0.76 | 0.55 | 0.44 | 0.50 | 38194 / 38 / 722 / 2456 |
| ALL_FAILURES | 20 | 0.73 | 0.77 | 0.49 | 0.70 | 0.69 | 0.77 | 0.77 | 0.59 | 0.49 | 0.50 | 17771 / 25 / 592 / 663 |
| ALL_FAILURES | 25% | 0.69 | 0.70 | 0.45 | 0.65 | 0.63 | 0.70 | 0.69 | 0.54 | 0.45 | 0.50 | 43476 / 38 / 722 / 3078 |
| ALL_FAILURES | all | 0.94 | 0.98 | 0.70 | 0.92 | 0.97 | 0.98 | 0.99 | 0.84 | 0.56 | 1.00 | 43476 / 38 / 722 / 3078 |


K in calls (score at call K-1); 25% = floor(0.25 x limit / 10) = 12 (libero_10), 5 (spatial), 7 (goal, object); all = whole episode, which for step_index only measures episode length (failures always run to the limit). Successes shorter than K drop out (at-risk), so at large K the reference set is the slow successes.


## T5: event-aligned percentile rank among same-task successes still running (all suites)

Cell = median [q25, q75] percentile rank at offset d (calls) over failures with t_event; n = failures with a defined rank (>= 5 same-task successes still running at that call). Full grid d = -10..+10 in failure_types_t5_event_aligned.csv; plots in failure_types_fig/<detector>.png.

| detector | type | d=-10 | d=-5 | d=-3 | d=-1 | d=0 | d=1 | d=3 | d=5 | d=10 |
|---|---|---|---|---|---|---|---|---|---|---|
| tce | grasp_fail | 62 [40,84] n119 | 50 [37,78] n300 | 66 [29,89] n339 | 72 [37,90] n338 | 86 [56,98] n338 | 97 [84,100] n331 | 97 [88,100] n327 | 95 [79,100] n310 | 95 [83,100] n147 |
| tce | misplace | 50 [38,80] n105 | 60 [40,86] n110 | 58 [37,78] n108 | 56 [28,84] n100 | 58 [20,80] n92 | 58 [20,77] n69 | 58 [20,79] n55 | 58 [20,78] n41 | 61 [31,91] n32 |
| tce | lost_object | 46 [18,83] n34 | 63 [25,86] n53 | 67 [25,81] n52 | 74 [54,87] n48 | 73 [47,88] n48 | 80 [59,93] n47 | 83 [43,96] n46 | 78 [19,95] n39 | 67 [20,85] n27 |
| tce | wrong_object | 76 [30,87] n11 | 81 [56,100] n18 | 50 [36,75] n44 | 72 [40,96] n42 | 75 [40,96] n42 | 50 [20,81] n42 | 88 [46,100] n41 | 79 [24,88] n37 | 74 [20,91] n24 |
| tce | articulation_fail | - | - | - | - | - | - | - | - | - |
| tce | carry_no_place | - | - | - | - | - | - | - | - | - |
| tce | slow | - | - | - | - | - | - | - | - | - |
| tce | other | 64 [47,96] n17 | 87 [40,89] n17 | 50 [42,80] n29 | 51 [35,65] n29 | 56 [24,76] n29 | 71 [50,83] n28 | 88 [67,100] n28 | 100 [73,100] n27 | 100 [56,100] n22 |
| tce | misplace@first_anomaly | 50 [33,79] n105 | 61 [40,86] n115 | 60 [39,80] n112 | 59 [29,85] n105 | 60 [20,80] n98 | 58 [21,77] n75 | 56 [20,80] n61 | 57 [20,79] n46 | 65 [36,93] n34 |
| stac_single | grasp_fail | 64 [41,89] n119 | 50 [38,76] n300 | 61 [27,88] n339 | 71 [34,93] n338 | 85 [49,98] n338 | 95 [80,100] n331 | 98 [89,100] n327 | 100 [80,100] n310 | 100 [90,100] n147 |
| stac_single | misplace | 50 [31,78] n105 | 58 [33,81] n110 | 55 [33,75] n108 | 60 [28,80] n100 | 57 [35,83] n92 | 50 [31,80] n69 | 64 [20,80] n55 | 62 [20,80] n41 | 54 [22,88] n32 |
| stac_single | lost_object | 55 [29,85] n34 | 72 [43,92] n53 | 73 [44,87] n52 | 79 [58,87] n48 | 77 [54,92] n48 | 84 [59,96] n47 | 86 [56,99] n46 | 86 [37,99] n39 | 50 [14,97] n27 |
| stac_single | wrong_object | 65 [35,91] n11 | 74 [25,100] n18 | 50 [36,77] n44 | 60 [20,100] n42 | 60 [20,81] n42 | 40 [20,82] n42 | 90 [20,100] n41 | 40 [20,100] n37 | 99 [20,100] n24 |
| stac_single | articulation_fail | - | - | - | - | - | - | - | - | - |
| stac_single | carry_no_place | - | - | - | - | - | - | - | - | - |
| stac_single | slow | - | - | - | - | - | - | - | - | - |
| stac_single | other | 58 [49,96] n17 | 78 [47,89] n17 | 50 [42,81] n29 | 61 [35,82] n29 | 68 [31,84] n29 | 79 [49,90] n28 | 100 [77,100] n28 | 100 [98,100] n27 | 100 [100,100] n22 |
| stac_single | misplace@first_anomaly | 50 [30,80] n105 | 58 [33,83] n115 | 56 [33,76] n112 | 64 [29,80] n105 | 59 [36,83] n98 | 50 [28,80] n75 | 64 [20,80] n61 | 62 [20,80] n46 | 56 [23,89] n34 |
| neg_acm_exec | grasp_fail | 53 [24,80] n119 | 52 [25,74] n300 | 45 [21,73] n339 | 51 [24,80] n338 | 43 [20,74] n338 | 43 [20,74] n331 | 47 [21,80] n327 | 50 [20,80] n310 | 47 [15,81] n147 |
| neg_acm_exec | misplace | 48 [25,76] n105 | 42 [22,66] n110 | 43 [22,65] n108 | 33 [20,64] n100 | 33 [16,65] n92 | 51 [29,63] n69 | 60 [33,100] n55 | 49 [29,69] n41 | 33 [28,64] n32 |
| neg_acm_exec | lost_object | 57 [21,70] n34 | 53 [25,73] n53 | 49 [21,73] n52 | 52 [21,71] n48 | 56 [28,72] n48 | 60 [22,71] n47 | 65 [21,86] n46 | 66 [38,84] n39 | 60 [25,75] n27 |
| neg_acm_exec | wrong_object | 40 [34,59] n11 | 40 [22,70] n18 | 57 [20,80] n44 | 49 [20,80] n42 | 40 [19,77] n42 | 40 [23,80] n42 | 40 [20,80] n41 | 53 [29,80] n37 | 60 [37,80] n24 |
| neg_acm_exec | articulation_fail | - | - | - | - | - | - | - | - | - |
| neg_acm_exec | carry_no_place | - | - | - | - | - | - | - | - | - |
| neg_acm_exec | slow | - | - | - | - | - | - | - | - | - |
| neg_acm_exec | other | 64 [30,91] n17 | 80 [33,85] n17 | 61 [37,82] n29 | 53 [15,78] n29 | 50 [15,76] n29 | 42 [19,81] n28 | 54 [34,82] n28 | 56 [44,80] n27 | 0 [0,62] n22 |
| neg_acm_exec | misplace@first_anomaly | 48 [25,78] n105 | 44 [21,66] n115 | 44 [22,65] n112 | 33 [20,64] n105 | 33 [17,64] n98 | 51 [29,64] n75 | 60 [33,100] n61 | 48 [24,68] n46 | 35 [28,64] n34 |
| samp_var | grasp_fail | 67 [36,85] n119 | 57 [31,80] n300 | 58 [26,79] n339 | 60 [37,85] n338 | 65 [37,92] n338 | 80 [44,98] n331 | 95 [63,100] n327 | 93 [62,100] n310 | 93 [59,100] n147 |
| samp_var | misplace | 43 [18,73] n105 | 53 [29,78] n110 | 50 [24,77] n108 | 58 [35,80] n100 | 57 [35,82] n92 | 50 [30,80] n69 | 60 [26,81] n55 | 49 [24,87] n41 | 56 [23,78] n32 |
| samp_var | lost_object | 58 [40,86] n34 | 64 [42,83] n53 | 60 [34,77] n52 | 57 [35,90] n48 | 52 [32,89] n48 | 64 [29,92] n47 | 76 [24,91] n46 | 71 [32,87] n39 | 60 [11,83] n27 |
| samp_var | wrong_object | 60 [37,85] n11 | 60 [25,88] n18 | 54 [40,80] n44 | 60 [20,61] n42 | 51 [24,60] n42 | 40 [20,65] n42 | 40 [20,81] n41 | 60 [20,100] n37 | 72 [20,100] n24 |
| samp_var | articulation_fail | - | - | - | - | - | - | - | - | - |
| samp_var | carry_no_place | - | - | - | - | - | - | - | - | - |
| samp_var | slow | - | - | - | - | - | - | - | - | - |
| samp_var | other | 33 [18,64] n17 | 41 [7,72] n17 | 40 [18,81] n29 | 49 [13,79] n29 | 53 [9,79] n29 | 63 [17,75] n28 | 71 [43,91] n28 | 87 [48,100] n27 | 100 [50,100] n22 |
| samp_var | misplace@first_anomaly | 42 [18,73] n105 | 51 [26,78] n115 | 52 [23,77] n112 | 57 [34,80] n105 | 57 [35,82] n98 | 50 [33,80] n75 | 60 [27,82] n61 | 56 [25,86] n46 | 57 [23,83] n34 |
| samp_var_cum | grasp_fail | 62 [33,86] n119 | 58 [29,80] n300 | 54 [26,80] n339 | 60 [35,83] n338 | 63 [40,92] n338 | 80 [50,98] n331 | 94 [60,100] n327 | 95 [72,100] n310 | 100 [72,100] n147 |
| samp_var_cum | misplace | 43 [22,69] n105 | 47 [24,71] n110 | 49 [28,74] n108 | 52 [28,72] n100 | 58 [36,82] n92 | 51 [20,80] n69 | 60 [31,78] n55 | 49 [20,76] n41 | 60 [27,87] n32 |
| samp_var_cum | lost_object | 63 [45,89] n34 | 64 [50,83] n53 | 64 [41,82] n52 | 67 [48,85] n48 | 64 [40,90] n48 | 61 [40,94] n47 | 81 [24,96] n46 | 76 [29,91] n39 | 60 [20,90] n27 |
| samp_var_cum | wrong_object | 65 [51,84] n11 | 62 [60,91] n18 | 60 [40,80] n44 | 60 [42,80] n42 | 60 [40,80] n42 | 40 [21,72] n42 | 60 [20,98] n41 | 65 [20,100] n37 | 92 [40,100] n24 |
| samp_var_cum | articulation_fail | - | - | - | - | - | - | - | - | - |
| samp_var_cum | carry_no_place | - | - | - | - | - | - | - | - | - |
| samp_var_cum | slow | - | - | - | - | - | - | - | - | - |
| samp_var_cum | other | 29 [16,64] n17 | 42 [7,78] n17 | 44 [13,80] n29 | 42 [9,74] n29 | 56 [13,76] n29 | 64 [17,85] n28 | 80 [36,98] n28 | 89 [56,99] n27 | 97 [51,100] n22 |
| samp_var_cum | misplace@first_anomaly | 43 [22,67] n105 | 46 [21,71] n115 | 49 [27,73] n112 | 51 [28,71] n105 | 58 [35,81] n98 | 51 [26,80] n75 | 60 [33,80] n61 | 52 [29,78] n46 | 61 [27,88] n34 |
| stac_multi | grasp_fail | 65 [42,92] n119 | 50 [37,78] n300 | 63 [33,87] n339 | 70 [34,94] n338 | 86 [56,98] n338 | 95 [80,100] n331 | 98 [88,100] n327 | 100 [82,100] n310 | 100 [90,100] n147 |
| stac_multi | misplace | 50 [30,73] n105 | 51 [33,80] n110 | 47 [34,79] n108 | 60 [30,83] n100 | 58 [33,83] n92 | 50 [24,78] n69 | 65 [20,80] n55 | 58 [22,80] n41 | 58 [20,88] n32 |
| stac_multi | lost_object | 54 [38,85] n34 | 68 [40,89] n53 | 74 [39,88] n52 | 78 [46,88] n48 | 78 [49,92] n48 | 85 [53,96] n47 | 86 [42,99] n46 | 86 [24,99] n39 | 50 [17,97] n27 |
| stac_multi | wrong_object | 84 [45,87] n11 | 79 [45,100] n18 | 50 [40,80] n44 | 60 [40,89] n42 | 60 [22,83] n42 | 40 [20,82] n42 | 90 [40,100] n41 | 40 [20,100] n37 | 99 [20,100] n24 |
| stac_multi | articulation_fail | - | - | - | - | - | - | - | - | - |
| stac_multi | carry_no_place | - | - | - | - | - | - | - | - | - |
| stac_multi | slow | - | - | - | - | - | - | - | - | - |
| stac_multi | other | 56 [47,96] n17 | 80 [50,89] n17 | 53 [35,80] n29 | 55 [34,82] n29 | 71 [31,85] n29 | 81 [42,89] n28 | 100 [78,100] n28 | 100 [98,100] n27 | 100 [100,100] n22 |
| stac_multi | misplace@first_anomaly | 50 [27,77] n105 | 53 [34,82] n115 | 48 [35,80] n112 | 61 [30,84] n105 | 60 [37,83] n98 | 50 [22,79] n75 | 62 [20,80] n61 | 58 [21,80] n46 | 66 [21,89] n34 |
| stac_energy | grasp_fail | 62 [40,90] n119 | 50 [35,76] n300 | 60 [28,85] n339 | 67 [32,93] n338 | 84 [43,98] n338 | 95 [78,100] n331 | 98 [84,100] n327 | 99 [78,100] n310 | 100 [89,100] n147 |
| stac_energy | misplace | 50 [35,83] n105 | 53 [31,78] n110 | 51 [32,80] n108 | 61 [31,81] n100 | 56 [29,81] n92 | 50 [20,78] n69 | 67 [33,80] n55 | 64 [24,80] n41 | 65 [25,88] n32 |
| stac_energy | lost_object | 52 [20,87] n34 | 64 [43,93] n53 | 68 [34,88] n52 | 73 [42,92] n48 | 73 [50,92] n48 | 85 [54,96] n47 | 86 [43,99] n46 | 86 [21,99] n39 | 53 [20,88] n27 |
| stac_energy | wrong_object | 73 [55,86] n11 | 64 [40,91] n18 | 50 [38,68] n44 | 60 [28,85] n42 | 59 [20,80] n42 | 40 [20,85] n42 | 60 [20,100] n41 | 40 [20,100] n37 | 100 [35,100] n24 |
| stac_energy | articulation_fail | - | - | - | - | - | - | - | - | - |
| stac_energy | carry_no_place | - | - | - | - | - | - | - | - | - |
| stac_energy | slow | - | - | - | - | - | - | - | - | - |
| stac_energy | other | 82 [62,93] n17 | 80 [69,93] n17 | 58 [47,80] n29 | 62 [44,87] n29 | 73 [35,89] n29 | 83 [42,96] n28 | 100 [79,100] n28 | 100 [99,100] n27 | 100 [100,100] n22 |
| stac_energy | misplace@first_anomaly | 50 [31,84] n105 | 53 [34,80] n115 | 52 [34,81] n112 | 63 [31,83] n105 | 57 [32,81] n98 | 50 [20,78] n75 | 67 [25,80] n61 | 64 [21,80] n46 | 73 [28,89] n34 |
| instr_gap | grasp_fail | 55 [27,81] n119 | 49 [24,79] n300 | 48 [25,77] n339 | 56 [29,89] n338 | 71 [33,99] n338 | 75 [32,100] n331 | 81 [22,100] n327 | 83 [38,100] n310 | 95 [42,100] n147 |
| instr_gap | misplace | 57 [31,81] n105 | 62 [34,89] n110 | 61 [38,90] n108 | 61 [36,84] n100 | 58 [33,83] n92 | 58 [27,83] n69 | 60 [40,87] n55 | 60 [29,91] n41 | 66 [32,76] n32 |
| instr_gap | lost_object | 60 [16,85] n34 | 44 [16,83] n53 | 48 [19,79] n52 | 68 [42,93] n48 | 76 [48,92] n48 | 80 [47,97] n47 | 79 [53,98] n46 | 86 [48,99] n39 | 88 [46,99] n27 |
| instr_gap | wrong_object | 40 [24,68] n11 | 49 [40,100] n18 | 46 [20,81] n44 | 39 [20,76] n42 | 40 [20,77] n42 | 40 [20,100] n42 | 79 [40,100] n41 | 60 [20,100] n37 | 80 [51,100] n24 |
| instr_gap | articulation_fail | - | - | - | - | - | - | - | - | - |
| instr_gap | carry_no_place | - | - | - | - | - | - | - | - | - |
| instr_gap | slow | - | - | - | - | - | - | - | - | - |
| instr_gap | other | 76 [20,91] n17 | 47 [17,70] n17 | 56 [29,77] n29 | 49 [24,74] n29 | 53 [26,77] n29 | 57 [28,79] n28 | 45 [20,95] n28 | 56 [7,100] n27 | 100 [33,100] n22 |
| instr_gap | misplace@first_anomaly | 57 [34,80] n105 | 62 [34,90] n115 | 61 [37,88] n112 | 61 [31,83] n105 | 58 [29,80] n98 | 58 [26,83] n75 | 60 [40,84] n61 | 59 [27,89] n46 | 66 [36,76] n34 |
| neg_instr_gap | grasp_fail | 57 [20,71] n119 | 54 [24,76] n300 | 51 [23,75] n339 | 49 [22,71] n338 | 49 [20,71] n338 | 49 [20,71] n331 | 40 [16,69] n327 | 40 [20,69] n310 | 49 [31,67] n147 |
| neg_instr_gap | misplace | 47 [22,73] n105 | 42 [18,70] n110 | 43 [18,71] n108 | 35 [13,71] n100 | 53 [11,86] n92 | 80 [58,91] n69 | 62 [40,81] n55 | 62 [36,80] n41 | 64 [29,78] n32 |
| neg_instr_gap | lost_object | 47 [19,67] n34 | 57 [31,74] n53 | 50 [20,72] n52 | 51 [18,74] n48 | 41 [18,63] n48 | 47 [18,72] n47 | 55 [30,83] n46 | 64 [31,90] n39 | 69 [28,80] n27 |
| neg_instr_gap | wrong_object | 33 [23,66] n11 | 43 [21,79] n18 | 40 [26,60] n44 | 40 [27,60] n42 | 40 [35,60] n42 | 40 [40,68] n42 | 40 [20,69] n41 | 40 [20,69] n37 | 50 [20,72] n24 |
| neg_instr_gap | articulation_fail | - | - | - | - | - | - | - | - | - |
| neg_instr_gap | carry_no_place | - | - | - | - | - | - | - | - | - |
| neg_instr_gap | slow | - | - | - | - | - | - | - | - | - |
| neg_instr_gap | other | 53 [31,75] n17 | 53 [14,67] n17 | 35 [10,62] n29 | 40 [8,67] n29 | 50 [20,71] n29 | 40 [16,68] n28 | 46 [10,74] n28 | 56 [12,78] n27 | 39 [0,73] n22 |
| neg_instr_gap | misplace@first_anomaly | 47 [22,73] n105 | 40 [19,68] n115 | 43 [18,71] n112 | 41 [13,74] n105 | 56 [9,86] n98 | 78 [55,91] n75 | 62 [40,80] n61 | 60 [29,76] n46 | 64 [24,77] n34 |
| step_index | grasp_fail | 50 [50,50] n119 | 50 [50,50] n300 | 50 [50,50] n339 | 50 [50,50] n338 | 50 [50,50] n338 | 50 [50,50] n331 | 50 [50,50] n327 | 50 [50,50] n310 | 50 [50,50] n147 |
| step_index | misplace | 50 [50,50] n105 | 50 [50,50] n110 | 50 [50,50] n108 | 50 [50,50] n100 | 50 [50,50] n92 | 50 [50,50] n69 | 50 [50,50] n55 | 50 [50,50] n41 | 50 [50,50] n32 |
| step_index | lost_object | 50 [50,50] n34 | 50 [50,50] n53 | 50 [50,50] n52 | 50 [50,50] n48 | 50 [50,50] n48 | 50 [50,50] n47 | 50 [50,50] n46 | 50 [50,50] n39 | 50 [50,50] n27 |
| step_index | wrong_object | 50 [50,50] n11 | 50 [50,50] n18 | 50 [50,50] n44 | 50 [50,50] n42 | 50 [50,50] n42 | 50 [50,50] n42 | 50 [50,50] n41 | 50 [50,50] n37 | 50 [50,50] n24 |
| step_index | articulation_fail | - | - | - | - | - | - | - | - | - |
| step_index | carry_no_place | - | - | - | - | - | - | - | - | - |
| step_index | slow | - | - | - | - | - | - | - | - | - |
| step_index | other | 50 [50,50] n17 | 50 [50,50] n17 | 50 [50,50] n29 | 50 [50,50] n29 | 50 [50,50] n29 | 50 [50,50] n28 | 50 [50,50] n28 | 50 [50,50] n27 | 50 [50,50] n22 |
| step_index | misplace@first_anomaly | 50 [50,50] n105 | 50 [50,50] n115 | 50 [50,50] n112 | 50 [50,50] n105 | 50 [50,50] n98 | 50 [50,50] n75 | 50 [50,50] n61 | 50 [50,50] n46 | 50 [50,50] n34 |
| tce_inst | grasp_fail | 57 [35,85] n119 | 50 [38,76] n300 | 63 [26,91] n339 | 75 [38,93] n338 | 89 [60,99] n338 | 98 [89,100] n331 | 98 [84,100] n327 | 98 [72,100] n310 | 98 [77,100] n147 |
| tce_inst | misplace | 50 [24,76] n105 | 55 [27,79] n110 | 60 [35,82] n108 | 71 [34,89] n100 | 61 [33,89] n92 | 27 [0,56] n69 | 47 [29,80] n55 | 50 [18,80] n41 | 88 [40,98] n32 |
| tce_inst | lost_object | 73 [43,86] n34 | 74 [40,91] n53 | 65 [33,91] n52 | 63 [33,94] n48 | 80 [49,94] n48 | 87 [32,100] n47 | 90 [46,100] n46 | 64 [30,94] n39 | 80 [40,99] n27 |
| tce_inst | wrong_object | 52 [43,87] n11 | 94 [40,100] n18 | 50 [34,65] n44 | 66 [32,99] n42 | 40 [20,71] n42 | 40 [3,94] n42 | 88 [60,100] n41 | 80 [20,100] n37 | 98 [80,100] n24 |
| tce_inst | articulation_fail | - | - | - | - | - | - | - | - | - |
| tce_inst | carry_no_place | - | - | - | - | - | - | - | - | - |
| tce_inst | slow | - | - | - | - | - | - | - | - | - |
| tce_inst | other | 59 [35,69] n17 | 71 [29,87] n17 | 50 [42,87] n29 | 56 [33,81] n29 | 75 [27,89] n29 | 77 [59,95] n28 | 100 [94,100] n28 | 98 [79,100] n27 | 97 [89,100] n22 |
| tce_inst | misplace@first_anomaly | 50 [24,74] n105 | 56 [27,79] n115 | 60 [35,82] n112 | 70 [34,90] n105 | 61 [33,89] n98 | 29 [0,64] n75 | 45 [26,80] n61 | 60 [21,80] n46 | 88 [42,98] n34 |
| samp_var_inst | grasp_fail | 57 [31,86] n119 | 56 [33,80] n300 | 53 [28,79] n339 | 66 [36,86] n338 | 74 [46,95] n338 | 90 [64,99] n331 | 85 [61,99] n327 | 83 [58,100] n310 | 90 [56,100] n147 |
| samp_var_inst | misplace | 48 [20,80] n105 | 53 [25,74] n110 | 61 [33,85] n108 | 71 [28,87] n100 | 67 [22,95] n92 | 40 [8,67] n69 | 49 [28,79] n55 | 41 [15,67] n41 | 65 [41,89] n32 |
| samp_var_inst | lost_object | 59 [40,88] n34 | 70 [25,88] n53 | 58 [38,87] n52 | 69 [41,93] n48 | 67 [42,88] n48 | 82 [31,95] n47 | 72 [36,96] n46 | 61 [37,91] n39 | 55 [31,83] n27 |
| samp_var_inst | wrong_object | 67 [48,87] n11 | 72 [60,94] n18 | 41 [20,80] n44 | 60 [31,98] n42 | 57 [20,73] n42 | 40 [20,74] n42 | 79 [40,100] n41 | 80 [20,100] n37 | 100 [80,100] n24 |
| samp_var_inst | articulation_fail | - | - | - | - | - | - | - | - | - |
| samp_var_inst | carry_no_place | - | - | - | - | - | - | - | - | - |
| samp_var_inst | slow | - | - | - | - | - | - | - | - | - |
| samp_var_inst | other | 39 [22,58] n17 | 59 [29,78] n17 | 38 [20,82] n29 | 48 [22,66] n29 | 62 [32,87] n29 | 73 [36,86] n28 | 88 [73,100] n28 | 67 [34,81] n27 | 82 [51,100] n22 |
| samp_var_inst | misplace@first_anomaly | 48 [20,78] n105 | 52 [24,74] n115 | 61 [31,85] n112 | 64 [28,87] n105 | 67 [22,94] n98 | 40 [4,67] n75 | 49 [23,79] n61 | 42 [17,68] n46 | 65 [41,89] n34 |
| stac_energy_inst | grasp_fail | 58 [34,86] n119 | 50 [36,76] n300 | 62 [28,86] n339 | 77 [37,93] n338 | 89 [58,99] n338 | 98 [86,100] n331 | 98 [84,100] n327 | 96 [67,100] n310 | 94 [75,100] n147 |
| stac_energy_inst | misplace | 50 [33,77] n105 | 47 [27,76] n110 | 55 [34,81] n108 | 71 [34,89] n100 | 60 [29,88] n92 | 27 [10,53] n69 | 56 [33,75] n55 | 50 [18,80] n41 | 86 [52,98] n32 |
| stac_energy_inst | lost_object | 64 [37,92] n34 | 73 [43,88] n53 | 70 [45,90] n52 | 61 [36,94] n48 | 77 [54,94] n48 | 89 [35,100] n47 | 88 [43,100] n46 | 64 [30,92] n39 | 80 [40,99] n27 |
| stac_energy_inst | wrong_object | 55 [48,83] n11 | 86 [44,99] n18 | 50 [38,73] n44 | 60 [39,84] n42 | 40 [20,76] n42 | 43 [7,91] n42 | 88 [60,100] n41 | 80 [20,100] n37 | 95 [79,100] n24 |
| stac_energy_inst | articulation_fail | - | - | - | - | - | - | - | - | - |
| stac_energy_inst | carry_no_place | - | - | - | - | - | - | - | - | - |
| stac_energy_inst | slow | - | - | - | - | - | - | - | - | - |
| stac_energy_inst | other | 64 [53,76] n17 | 53 [31,83] n17 | 56 [42,95] n29 | 56 [34,77] n29 | 71 [32,89] n29 | 82 [49,95] n28 | 100 [90,100] n28 | 100 [85,100] n27 | 100 [80,100] n22 |
| stac_energy_inst | misplace@first_anomaly | 50 [32,77] n105 | 47 [27,77] n115 | 55 [34,80] n112 | 70 [34,89] n105 | 60 [29,88] n98 | 29 [13,59] n75 | 55 [33,76] n61 | 59 [19,80] n46 | 86 [51,98] n34 |


## T6: lead time with a studentised band and an honest episode-level false-alarm rate (failures with a t_event, all suites)

Per task and detector: z(c) = (s(c) - mean_ref(c)) / sd_ref(c), ref = score-so-far at call c of the same-task successes still running at c, without both episodes of the episode's own initial state (evaluated only with >= 5 such successes; sd floor 1e-6 x pooled sd); m = max_c z(c); tau = 90th percentile of m over the task's successes (leave-own-initial-state-out for each success; all successes for failures); alarm = first evaluated c with z(c) > tau. Tasks with < 10 successes left out: 1 tasks (95 failures): pick_up_the_black_bowl_on_the_ramekin_an (5 succ). Successes used: 3273; with a twin episode (same initial state, other noise seed): 3273; twin also a success (so excluded from the reference): 3026. before = alarm call < event call; 0-5 = the event call or 1-5 calls after (the event call's chunk is produced at step 10c, up to 9 steps before the event). Times in s (1 call = 0.5 s).


### Realised false-alarm rate (% of successes that ever alarm)

| detector | libero_10 | libero_spatial | libero_goal | libero_object | ALL |
|---|---|---|---|---|---|
| tce | 11.2 (9.7) | 10.8 (7.0) | 11.1 (9.0) | 11.4 (10.0) | 11.1 (9.0) |
| stac_single | 11.6 (10.0) | 10.9 (7.6) | 10.9 (8.8) | 11.2 (9.4) | 11.1 (8.9) |
| neg_acm_exec | 11.5 (8.3) | 11.3 (8.7) | 11.2 (8.9) | 11.0 (7.2) | 11.2 (8.2) |
| samp_var | 11.2 (7.7) | 11.1 (6.8) | 10.9 (8.9) | 11.0 (9.8) | 11.0 (8.4) |
| samp_var_cum | 11.2 (8.0) | 10.9 (8.5) | 10.6 (9.6) | 10.8 (9.2) | 10.8 (8.9) |
| stac_multi | 11.3 (9.3) | 11.1 (7.6) | 11.1 (9.3) | 10.8 (9.0) | 11.1 (8.8) |
| stac_energy | 11.2 (8.6) | 11.1 (7.2) | 11.3 (9.5) | 10.9 (8.6) | 11.1 (8.5) |
| instr_gap | 11.2 (7.3) | 11.0 (6.4) | 11.3 (9.6) | 10.9 (9.4) | 11.1 (8.3) |
| neg_instr_gap | 11.6 (5.7) | 10.9 (9.5) | 11.4 (9.7) | 11.3 (5.1) | 11.3 (7.5) |
| step_index | 0.0 (0.0) | 0.0 (0.0) | 0.0 (0.0) | 0.0 (0.0) | 0.0 (0.0) |

Cell = whole episode (alarm within the first 25 % of the step limit).


### alarms anywhere in the episode

| detector | type | n fail | % before event | % event call / 1-5 after | % later | % never | alarm - event, s: median [q25, q75] |
|---|---|---|---|---|---|---|---|
| tce | grasp_fail | 301 | 23 | 41 | 1 | 36 | +0.0 [-1.0, +0.5] |
| tce | grasp_fail@first_anomaly | 303 | 19 | 44 | 1 | 36 | +0.0 [-0.5, +0.5] |
| tce | misplace | 106 | 24 | 1 | 5 | 71 | -4.0 [-6.0, -1.8] |
| tce | misplace@first_anomaly | 109 | 22 | 2 | 6 | 71 | -3.5 [-5.6, +0.0] |
| tce | lost_object | 51 | 16 | 20 | 2 | 63 | +0.5 [-4.2, +0.5] |
| tce | lost_object@first_anomaly | 51 | 16 | 20 | 2 | 63 | +0.5 [-4.2, +0.5] |
| tce | wrong_object | 20 | 30 | 50 | 0 | 20 | +1.0 [-2.5, +1.0] |
| tce | wrong_object@first_anomaly | 20 | 15 | 65 | 0 | 20 | +1.0 [+1.0, +1.0] |
| tce | articulation_fail@first_anomaly | 5 | 80 | 0 | 0 | 20 | -5.5 [-6.8, -3.9] |
| tce | carry_no_place@first_anomaly | 5 | 60 | 20 | 0 | 20 | -4.2 [-8.4, -0.2] |
| tce | slow@first_anomaly | 1 | 0 | 0 | 0 | 100 | - |
| tce | other | 32 | 16 | 44 | 0 | 41 | +1.5 [-2.0, +1.8] |
| tce | other@first_anomaly | 34 | 21 | 41 | 0 | 38 | +1.5 [-1.0, +1.5] |
| tce | ALL_FAILURES | 510 | 22 | 31 | 2 | 45 | +0.0 [-2.0, +0.5] |
| tce | ALL_FAILURES@first_anomaly | 528 | 20 | 33 | 2 | 45 | +0.0 [-1.5, +1.0] |
| stac_single | grasp_fail | 301 | 25 | 47 | 10 | 19 | +0.5 [-1.0, +1.0] |
| stac_single | grasp_fail@first_anomaly | 303 | 22 | 49 | 10 | 18 | +0.5 [-0.5, +1.5] |
| stac_single | misplace | 106 | 23 | 1 | 4 | 73 | -4.0 [-7.0, -2.5] |
| stac_single | misplace@first_anomaly | 109 | 22 | 2 | 4 | 72 | -3.5 [-5.9, -1.4] |
| stac_single | lost_object | 51 | 22 | 29 | 4 | 45 | +0.5 [-3.5, +1.1] |
| stac_single | lost_object@first_anomaly | 51 | 22 | 29 | 4 | 45 | +0.5 [-3.5, +1.1] |
| stac_single | wrong_object | 20 | 30 | 50 | 20 | 0 | +1.0 [-0.9, +1.0] |
| stac_single | wrong_object@first_anomaly | 20 | 15 | 65 | 20 | 0 | +1.0 [+1.0, +2.0] |
| stac_single | articulation_fail@first_anomaly | 5 | 80 | 0 | 0 | 20 | -5.5 [-6.8, -3.9] |
| stac_single | carry_no_place@first_anomaly | 5 | 60 | 20 | 0 | 20 | -4.2 [-8.4, -0.2] |
| stac_single | slow@first_anomaly | 1 | 100 | 0 | 0 | 0 | -4.5 [-4.5, -4.5] |
| stac_single | other | 32 | 19 | 44 | 9 | 28 | +1.5 [-0.5, +2.0] |
| stac_single | other@first_anomaly | 34 | 24 | 41 | 9 | 26 | +1.5 [-1.0, +2.0] |
| stac_single | ALL_FAILURES | 510 | 24 | 35 | 8 | 32 | +0.5 [-1.5, +1.5] |
| stac_single | ALL_FAILURES@first_anomaly | 528 | 23 | 37 | 8 | 32 | +0.5 [-1.5, +1.5] |
| neg_acm_exec | grasp_fail | 301 | 11 | 7 | 8 | 74 | +1.5 [-2.0, +3.0] |
| neg_acm_exec | grasp_fail@first_anomaly | 303 | 11 | 7 | 8 | 74 | +1.5 [-2.0, +3.0] |
| neg_acm_exec | misplace | 106 | 8 | 11 | 9 | 72 | +1.0 [-0.4, +4.2] |
| neg_acm_exec | misplace@first_anomaly | 109 | 9 | 11 | 9 | 71 | +1.0 [-1.4, +3.8] |
| neg_acm_exec | lost_object | 51 | 12 | 12 | 16 | 61 | +2.0 [-2.0, +3.8] |
| neg_acm_exec | lost_object@first_anomaly | 51 | 12 | 12 | 16 | 61 | +2.0 [-2.0, +3.8] |
| neg_acm_exec | wrong_object | 20 | 10 | 10 | 5 | 75 | +0.5 [-2.0, +2.0] |
| neg_acm_exec | wrong_object@first_anomaly | 20 | 5 | 15 | 5 | 75 | +2.0 [+0.5, +2.5] |
| neg_acm_exec | articulation_fail@first_anomaly | 5 | 40 | 60 | 0 | 0 | +0.0 [-4.5, +0.5] |
| neg_acm_exec | carry_no_place@first_anomaly | 5 | 20 | 0 | 0 | 80 | -8.5 [-8.5, -8.5] |
| neg_acm_exec | slow@first_anomaly | 1 | 0 | 0 | 0 | 100 | - |
| neg_acm_exec | other | 32 | 16 | 6 | 3 | 75 | -1.8 [-5.4, +1.1] |
| neg_acm_exec | other@first_anomaly | 34 | 15 | 6 | 3 | 76 | -1.8 [-5.4, +1.1] |
| neg_acm_exec | ALL_FAILURES | 510 | 11 | 8 | 9 | 72 | +1.5 [-2.0, +3.5] |
| neg_acm_exec | ALL_FAILURES@first_anomaly | 528 | 11 | 9 | 9 | 72 | +1.0 [-2.0, +3.0] |
| samp_var | grasp_fail | 301 | 13 | 39 | 11 | 37 | +1.0 [+0.0, +1.5] |
| samp_var | grasp_fail@first_anomaly | 303 | 11 | 40 | 12 | 38 | +1.0 [+0.0, +2.0] |
| samp_var | misplace | 106 | 15 | 6 | 8 | 71 | -0.5 [-3.8, +4.0] |
| samp_var | misplace@first_anomaly | 109 | 15 | 6 | 8 | 72 | -0.5 [-3.5, +4.0] |
| samp_var | lost_object | 51 | 10 | 14 | 0 | 76 | +0.5 [-5.5, +0.6] |
| samp_var | lost_object@first_anomaly | 51 | 10 | 14 | 0 | 76 | +0.5 [-5.5, +0.6] |
| samp_var | wrong_object | 20 | 20 | 35 | 10 | 35 | +1.0 [-2.0, +2.5] |
| samp_var | wrong_object@first_anomaly | 20 | 10 | 45 | 10 | 35 | +1.5 [+1.0, +2.5] |
| samp_var | articulation_fail@first_anomaly | 5 | 80 | 0 | 0 | 20 | -3.8 [-4.9, -2.6] |
| samp_var | carry_no_place@first_anomaly | 5 | 20 | 20 | 0 | 60 | -3.0 [-4.8, -1.2] |
| samp_var | slow@first_anomaly | 1 | 0 | 0 | 0 | 100 | - |
| samp_var | other | 32 | 3 | 25 | 16 | 56 | +2.0 [+1.5, +3.8] |
| samp_var | other@first_anomaly | 34 | 3 | 24 | 15 | 59 | +2.0 [+1.5, +3.8] |
| samp_var | ALL_FAILURES | 510 | 13 | 28 | 10 | 49 | +1.0 [-0.2, +2.0] |
| samp_var | ALL_FAILURES@first_anomaly | 528 | 12 | 29 | 10 | 50 | +1.0 [+0.0, +2.0] |
| samp_var_cum | grasp_fail | 301 | 16 | 36 | 9 | 39 | +1.0 [-0.5, +1.5] |
| samp_var_cum | grasp_fail@first_anomaly | 303 | 14 | 38 | 10 | 39 | +1.0 [+0.0, +2.0] |
| samp_var_cum | misplace | 106 | 16 | 3 | 6 | 75 | -3.5 [-5.0, +0.4] |
| samp_var_cum | misplace@first_anomaly | 109 | 15 | 4 | 6 | 76 | -3.0 [-5.0, +0.4] |
| samp_var_cum | lost_object | 51 | 18 | 16 | 0 | 67 | -1.0 [-5.0, +0.5] |
| samp_var_cum | lost_object@first_anomaly | 51 | 18 | 16 | 0 | 67 | -1.0 [-5.0, +0.5] |
| samp_var_cum | wrong_object | 20 | 25 | 30 | 20 | 25 | +1.5 [-1.2, +2.8] |
| samp_var_cum | wrong_object@first_anomaly | 20 | 15 | 40 | 20 | 25 | +2.0 [+0.8, +2.8] |
| samp_var_cum | articulation_fail@first_anomaly | 5 | 80 | 0 | 0 | 20 | -5.8 [-6.8, -4.5] |
| samp_var_cum | carry_no_place@first_anomaly | 5 | 20 | 0 | 0 | 80 | -6.5 [-6.5, -6.5] |
| samp_var_cum | slow@first_anomaly | 1 | 0 | 0 | 0 | 100 | - |
| samp_var_cum | other | 32 | 12 | 31 | 0 | 56 | +1.5 [-0.4, +1.5] |
| samp_var_cum | other@first_anomaly | 34 | 12 | 29 | 0 | 59 | +1.5 [-0.4, +1.5] |
| samp_var_cum | ALL_FAILURES | 510 | 16 | 27 | 7 | 50 | +0.5 [-1.5, +1.5] |
| samp_var_cum | ALL_FAILURES@first_anomaly | 528 | 15 | 27 | 8 | 50 | +1.0 [-1.0, +2.0] |
| stac_multi | grasp_fail | 301 | 26 | 45 | 10 | 20 | +0.5 [-1.0, +1.0] |
| stac_multi | grasp_fail@first_anomaly | 303 | 23 | 48 | 10 | 19 | +0.5 [-0.5, +1.5] |
| stac_multi | misplace | 106 | 21 | 1 | 3 | 75 | -4.0 [-6.4, -2.6] |
| stac_multi | misplace@first_anomaly | 109 | 20 | 2 | 3 | 75 | -4.0 [-5.8, -1.8] |
| stac_multi | lost_object | 51 | 14 | 27 | 6 | 53 | +0.5 [-2.6, +1.5] |
| stac_multi | lost_object@first_anomaly | 51 | 14 | 27 | 6 | 53 | +0.5 [-2.6, +1.5] |
| stac_multi | wrong_object | 20 | 30 | 50 | 20 | 0 | +1.0 [-2.2, +1.0] |
| stac_multi | wrong_object@first_anomaly | 20 | 15 | 65 | 20 | 0 | +1.0 [+1.0, +2.0] |
| stac_multi | articulation_fail@first_anomaly | 5 | 80 | 0 | 0 | 20 | -5.5 [-6.8, -3.9] |
| stac_multi | carry_no_place@first_anomaly | 5 | 60 | 20 | 0 | 20 | -4.2 [-8.4, -0.2] |
| stac_multi | slow@first_anomaly | 1 | 100 | 0 | 0 | 0 | -4.5 [-4.5, -4.5] |
| stac_multi | other | 32 | 16 | 44 | 9 | 31 | +1.5 [+1.5, +2.0] |
| stac_multi | other@first_anomaly | 34 | 21 | 41 | 9 | 29 | +1.5 [-0.6, +2.0] |
| stac_multi | ALL_FAILURES | 510 | 23 | 34 | 8 | 35 | +0.5 [-1.5, +1.5] |
| stac_multi | ALL_FAILURES@first_anomaly | 528 | 22 | 36 | 8 | 34 | +0.5 [-1.5, +1.5] |
| stac_energy | grasp_fail | 301 | 21 | 51 | 7 | 22 | +0.5 [-0.5, +1.0] |
| stac_energy | grasp_fail@first_anomaly | 303 | 18 | 52 | 7 | 22 | +0.5 [+0.0, +1.5] |
| stac_energy | misplace | 106 | 22 | 1 | 1 | 76 | -4.0 [-7.0, -3.0] |
| stac_energy | misplace@first_anomaly | 109 | 21 | 2 | 1 | 76 | -3.5 [-6.2, -3.0] |
| stac_energy | lost_object | 51 | 14 | 29 | 2 | 55 | +0.5 [-3.8, +1.0] |
| stac_energy | lost_object@first_anomaly | 51 | 14 | 29 | 2 | 55 | +0.5 [-3.8, +1.0] |
| stac_energy | wrong_object | 20 | 30 | 60 | 5 | 5 | +1.0 [-1.2, +1.5] |
| stac_energy | wrong_object@first_anomaly | 20 | 15 | 75 | 5 | 5 | +1.0 [+1.0, +2.0] |
| stac_energy | articulation_fail@first_anomaly | 5 | 80 | 0 | 0 | 20 | -5.2 [-6.4, -3.9] |
| stac_energy | carry_no_place@first_anomaly | 5 | 60 | 20 | 0 | 20 | -4.2 [-8.4, -0.2] |
| stac_energy | slow@first_anomaly | 1 | 100 | 0 | 0 | 0 | -6.0 [-6.0, -6.0] |
| stac_energy | other | 32 | 19 | 47 | 0 | 34 | +1.5 [-1.0, +1.5] |
| stac_energy | other@first_anomaly | 34 | 21 | 47 | 0 | 32 | +1.5 [-0.8, +1.5] |
| stac_energy | ALL_FAILURES | 510 | 20 | 38 | 5 | 37 | +0.5 [-1.5, +1.5] |
| stac_energy | ALL_FAILURES@first_anomaly | 528 | 20 | 39 | 5 | 36 | +0.5 [-1.5, +1.5] |
| instr_gap | grasp_fail | 301 | 19 | 34 | 11 | 36 | +0.5 [-0.5, +1.9] |
| instr_gap | grasp_fail@first_anomaly | 303 | 17 | 36 | 11 | 36 | +0.5 [-0.5, +2.0] |
| instr_gap | misplace | 106 | 18 | 5 | 4 | 74 | -3.8 [-5.0, +1.1] |
| instr_gap | misplace@first_anomaly | 109 | 17 | 5 | 5 | 74 | -3.5 [-4.6, +1.1] |
| instr_gap | lost_object | 51 | 18 | 14 | 2 | 67 | -0.5 [-3.0, +0.5] |
| instr_gap | lost_object@first_anomaly | 51 | 18 | 14 | 2 | 67 | -0.5 [-3.0, +0.5] |
| instr_gap | wrong_object | 20 | 30 | 25 | 20 | 25 | +0.5 [-3.0, +3.0] |
| instr_gap | wrong_object@first_anomaly | 20 | 15 | 40 | 20 | 25 | +1.0 [+0.5, +3.2] |
| instr_gap | articulation_fail@first_anomaly | 5 | 20 | 20 | 20 | 40 | +1.5 [-3.5, +2.2] |
| instr_gap | carry_no_place@first_anomaly | 5 | 40 | 20 | 0 | 40 | -6.5 [-8.2, -2.5] |
| instr_gap | slow@first_anomaly | 1 | 0 | 0 | 0 | 100 | - |
| instr_gap | other | 32 | 0 | 38 | 16 | 47 | +2.0 [+1.5, +3.0] |
| instr_gap | other@first_anomaly | 34 | 0 | 35 | 15 | 50 | +2.0 [+1.5, +3.0] |
| instr_gap | ALL_FAILURES | 510 | 18 | 26 | 9 | 47 | +0.5 [-1.5, +2.0] |
| instr_gap | ALL_FAILURES@first_anomaly | 528 | 16 | 27 | 9 | 47 | +0.5 [-1.0, +2.0] |
| neg_instr_gap | grasp_fail | 301 | 7 | 1 | 1 | 91 | -2.0 [-4.5, +0.5] |
| neg_instr_gap | grasp_fail@first_anomaly | 303 | 6 | 2 | 1 | 91 | -0.5 [-3.5, +0.8] |
| neg_instr_gap | misplace | 106 | 4 | 22 | 11 | 63 | +0.5 [+0.0, +8.5] |
| neg_instr_gap | misplace@first_anomaly | 109 | 4 | 21 | 11 | 64 | +0.5 [+0.0, +8.5] |
| neg_instr_gap | lost_object | 51 | 14 | 14 | 8 | 65 | +1.5 [-3.5, +2.5] |
| neg_instr_gap | lost_object@first_anomaly | 51 | 14 | 14 | 8 | 65 | +1.5 [-3.5, +2.5] |
| neg_instr_gap | wrong_object | 20 | 0 | 0 | 0 | 100 | - |
| neg_instr_gap | wrong_object@first_anomaly | 20 | 0 | 0 | 0 | 100 | - |
| neg_instr_gap | articulation_fail@first_anomaly | 5 | 0 | 0 | 20 | 80 | +7.0 [+7.0, +7.0] |
| neg_instr_gap | carry_no_place@first_anomaly | 5 | 0 | 0 | 0 | 100 | - |
| neg_instr_gap | slow@first_anomaly | 1 | 0 | 0 | 0 | 100 | - |
| neg_instr_gap | other | 32 | 6 | 0 | 3 | 91 | -6.0 [-6.2, -0.5] |
| neg_instr_gap | other@first_anomaly | 34 | 6 | 0 | 3 | 91 | -6.0 [-6.2, -0.5] |
| neg_instr_gap | ALL_FAILURES | 510 | 6 | 6 | 4 | 83 | +0.5 [-2.5, +2.5] |
| neg_instr_gap | ALL_FAILURES@first_anomaly | 528 | 6 | 7 | 4 | 83 | +0.5 [-2.5, +2.6] |
| step_index | grasp_fail | 301 | 0 | 0 | 0 | 100 | - |
| step_index | grasp_fail@first_anomaly | 303 | 0 | 0 | 0 | 100 | - |
| step_index | misplace | 106 | 0 | 0 | 0 | 100 | - |
| step_index | misplace@first_anomaly | 109 | 0 | 0 | 0 | 100 | - |
| step_index | lost_object | 51 | 0 | 0 | 0 | 100 | - |
| step_index | lost_object@first_anomaly | 51 | 0 | 0 | 0 | 100 | - |
| step_index | wrong_object | 20 | 0 | 0 | 0 | 100 | - |
| step_index | wrong_object@first_anomaly | 20 | 0 | 0 | 0 | 100 | - |
| step_index | articulation_fail@first_anomaly | 5 | 0 | 0 | 0 | 100 | - |
| step_index | carry_no_place@first_anomaly | 5 | 0 | 0 | 0 | 100 | - |
| step_index | slow@first_anomaly | 1 | 0 | 0 | 0 | 100 | - |
| step_index | other | 32 | 0 | 0 | 0 | 100 | - |
| step_index | other@first_anomaly | 34 | 0 | 0 | 0 | 100 | - |
| step_index | ALL_FAILURES | 510 | 0 | 0 | 0 | 100 | - |
| step_index | ALL_FAILURES@first_anomaly | 528 | 0 | 0 | 0 | 100 | - |


### only alarms raised before the first 25 % of the step limit ends (later alarms count as never)

| detector | type | n fail | % before event | % event call / 1-5 after | % later | % never | alarm - event, s: median [q25, q75] |
|---|---|---|---|---|---|---|---|
| tce | grasp_fail | 301 | 19 | 18 | 0 | 62 | -0.5 [-2.0, +0.5] |
| tce | grasp_fail@first_anomaly | 303 | 17 | 21 | 0 | 62 | +0.0 [-1.5, +0.5] |
| tce | misplace | 106 | 15 | 0 | 0 | 85 | -5.8 [-7.0, -4.0] |
| tce | misplace@first_anomaly | 109 | 15 | 1 | 0 | 84 | -5.0 [-7.0, -3.5] |
| tce | lost_object | 51 | 16 | 0 | 0 | 84 | -5.8 [-10.5, -3.0] |
| tce | lost_object@first_anomaly | 51 | 16 | 0 | 0 | 84 | -5.8 [-10.5, -3.0] |
| tce | wrong_object | 20 | 10 | 50 | 0 | 40 | +1.0 [+1.0, +1.0] |
| tce | wrong_object@first_anomaly | 20 | 10 | 50 | 0 | 40 | +1.0 [+1.0, +1.0] |
| tce | articulation_fail@first_anomaly | 5 | 80 | 0 | 0 | 20 | -5.5 [-6.8, -3.9] |
| tce | carry_no_place@first_anomaly | 5 | 60 | 0 | 0 | 40 | -8.0 [-8.8, -4.2] |
| tce | slow@first_anomaly | 1 | 0 | 0 | 0 | 100 | - |
| tce | other | 32 | 16 | 0 | 0 | 84 | -6.0 [-6.5, -5.5] |
| tce | other@first_anomaly | 34 | 21 | 0 | 0 | 79 | -5.5 [-6.2, -3.2] |
| tce | ALL_FAILURES | 510 | 17 | 13 | 0 | 70 | -0.8 [-4.0, +0.5] |
| tce | ALL_FAILURES@first_anomaly | 528 | 17 | 14 | 0 | 69 | -0.5 [-4.0, +0.5] |
| stac_single | grasp_fail | 301 | 18 | 22 | 0 | 60 | +0.0 [-1.5, +0.5] |
| stac_single | grasp_fail@first_anomaly | 303 | 15 | 24 | 0 | 60 | +0.0 [-1.0, +0.5] |
| stac_single | misplace | 106 | 13 | 0 | 0 | 87 | -5.5 [-7.0, -3.8] |
| stac_single | misplace@first_anomaly | 109 | 13 | 1 | 0 | 86 | -5.0 [-6.5, -3.2] |
| stac_single | lost_object | 51 | 14 | 4 | 0 | 82 | -5.5 [-8.5, -3.0] |
| stac_single | lost_object@first_anomaly | 51 | 14 | 4 | 0 | 82 | -5.5 [-8.5, -3.0] |
| stac_single | wrong_object | 20 | 5 | 50 | 5 | 40 | +1.0 [+1.0, +1.0] |
| stac_single | wrong_object@first_anomaly | 20 | 5 | 50 | 5 | 40 | +1.0 [+1.0, +1.0] |
| stac_single | articulation_fail@first_anomaly | 5 | 80 | 0 | 0 | 20 | -5.5 [-6.8, -3.9] |
| stac_single | carry_no_place@first_anomaly | 5 | 60 | 0 | 0 | 40 | -8.0 [-8.8, -4.2] |
| stac_single | slow@first_anomaly | 1 | 0 | 0 | 0 | 100 | - |
| stac_single | other | 32 | 12 | 3 | 0 | 84 | -6.5 [-7.5, -6.0] |
| stac_single | other@first_anomaly | 34 | 18 | 3 | 0 | 79 | -6.0 [-7.0, -0.8] |
| stac_single | ALL_FAILURES | 510 | 15 | 16 | 0 | 69 | +0.0 [-3.0, +0.5] |
| stac_single | ALL_FAILURES@first_anomaly | 528 | 15 | 17 | 0 | 68 | +0.0 [-3.0, +0.5] |
| samp_var | grasp_fail | 301 | 7 | 13 | 0 | 80 | +0.0 [-0.5, +0.5] |
| samp_var | grasp_fail@first_anomaly | 303 | 5 | 14 | 0 | 81 | +0.5 [-0.5, +0.5] |
| samp_var | misplace | 106 | 8 | 0 | 0 | 92 | -4.5 [-6.9, -3.0] |
| samp_var | misplace@first_anomaly | 109 | 7 | 0 | 0 | 93 | -3.8 [-5.2, -2.6] |
| samp_var | lost_object | 51 | 6 | 2 | 0 | 92 | -8.5 [-10.5, -5.1] |
| samp_var | lost_object@first_anomaly | 51 | 6 | 2 | 0 | 92 | -8.5 [-10.5, -5.1] |
| samp_var | wrong_object | 20 | 5 | 35 | 0 | 60 | +1.2 [+0.9, +2.5] |
| samp_var | wrong_object@first_anomaly | 20 | 5 | 35 | 0 | 60 | +1.2 [+0.9, +2.5] |
| samp_var | articulation_fail@first_anomaly | 5 | 60 | 0 | 0 | 40 | -4.5 [-5.2, -3.8] |
| samp_var | carry_no_place@first_anomaly | 5 | 0 | 0 | 0 | 100 | - |
| samp_var | slow@first_anomaly | 1 | 0 | 0 | 0 | 100 | - |
| samp_var | other | 32 | 3 | 0 | 0 | 97 | -9.5 [-9.5, -9.5] |
| samp_var | other@first_anomaly | 34 | 3 | 0 | 0 | 97 | -9.5 [-9.5, -9.5] |
| samp_var | ALL_FAILURES | 510 | 6 | 9 | 0 | 84 | +0.0 [-2.6, +0.5] |
| samp_var | ALL_FAILURES@first_anomaly | 528 | 6 | 9 | 0 | 84 | +0.0 [-3.0, +0.5] |
| stac_energy | grasp_fail | 301 | 14 | 22 | 0 | 64 | +0.0 [-1.5, +0.5] |
| stac_energy | grasp_fail@first_anomaly | 303 | 12 | 23 | 1 | 64 | +0.2 [-1.0, +0.6] |
| stac_energy | misplace | 106 | 12 | 0 | 0 | 88 | -5.0 [-6.5, -3.0] |
| stac_energy | misplace@first_anomaly | 109 | 12 | 1 | 0 | 87 | -4.0 [-5.5, -3.0] |
| stac_energy | lost_object | 51 | 12 | 6 | 0 | 82 | -5.0 [-7.5, +0.0] |
| stac_energy | lost_object@first_anomaly | 51 | 12 | 6 | 0 | 82 | -5.0 [-7.5, +0.0] |
| stac_energy | wrong_object | 20 | 5 | 50 | 5 | 40 | +1.0 [+1.0, +1.4] |
| stac_energy | wrong_object@first_anomaly | 20 | 5 | 50 | 5 | 40 | +1.0 [+1.0, +1.4] |
| stac_energy | articulation_fail@first_anomaly | 5 | 80 | 0 | 0 | 20 | -5.2 [-6.4, -3.9] |
| stac_energy | carry_no_place@first_anomaly | 5 | 60 | 0 | 0 | 40 | -8.0 [-8.8, -4.2] |
| stac_energy | slow@first_anomaly | 1 | 0 | 0 | 0 | 100 | - |
| stac_energy | other | 32 | 12 | 0 | 0 | 88 | -6.2 [-7.2, -4.8] |
| stac_energy | other@first_anomaly | 34 | 15 | 3 | 0 | 82 | -3.5 [-6.4, -0.6] |
| stac_energy | ALL_FAILURES | 510 | 13 | 15 | 0 | 72 | +0.0 [-3.0, +0.5] |
| stac_energy | ALL_FAILURES@first_anomaly | 528 | 13 | 16 | 1 | 70 | +0.0 [-3.0, +0.6] |


### Clock reference (timer) and the band detectors

t_clock = per task the 90th percentile of the successful episodes' lengths in calls (leave-own-initial-state-out for successes, all successes for failures); the timer alarms at call ceil(t_clock) if the episode is still running. Realised timer false-alarm rate (% of successes still running at ceil(t_clock)): libero_10 9.9 % (n=688), libero_spatial 5.5 % (n=781), libero_goal 6.8 % (n=874), libero_object 7.1 % (n=930), ALL 7.2 % (n=3273). Union 'detector OR timer' success alarm rate: tce 15.3 %, stac_single 15.2 %, samp_var 15.8 %, stac_energy 15.2 %.

(a) detector alarm before the event (and before the clock); (b) detector alarm at/after the event call but before the clock; (c) no detector alarm before the clock (the timer catches these at the same false-alarm level, no later); (c-union) = (c) for the alarm 'detector OR timer' (sanity check, must be 0); 'clock <= event' = failures whose clock call is not after the event call. Reference = t_event (rows <type>@first_anomaly: the earlier of t_first_anomaly and t_event). Failures left out (tasks with < 10 successes), by type: grasp_fail 50, lost_object 3, misplace 13, slow 3, wrong_object 26 (with a t_event: grasp_fail 50, lost_object 3, misplace 13, wrong_object 26).

| detector | type | n fail | (a) % before event | (b) % event..clock | (c) % not before clock | (c-union) % | % clock <= event | median clock - event (s) | median clock - alarm (s) |
|---|---|---|---|---|---|---|---|---|---|
| tce | grasp_fail | 301 | 22 | 41 | 37 | 0 | 4 | +4.5 | +4.5 |
| tce | grasp_fail@first_anomaly | 303 | 19 | 44 | 37 | 0 | 4 | +5.0 | +4.5 |
| tce | misplace | 106 | 24 | 5 | 72 | 0 | 38 | +0.5 | +3.8 |
| tce | misplace@first_anomaly | 109 | 22 | 6 | 72 | 0 | 36 | +0.5 | +4.0 |
| tce | lost_object | 51 | 16 | 22 | 63 | 0 | 14 | +3.5 | +4.5 |
| tce | lost_object@first_anomaly | 51 | 16 | 22 | 63 | 0 | 12 | +3.5 | +4.5 |
| tce | wrong_object | 20 | 30 | 50 | 20 | 0 | 15 | +7.5 | +12.2 |
| tce | wrong_object@first_anomaly | 20 | 15 | 65 | 20 | 0 | 5 | +10.0 | +12.2 |
| tce | articulation_fail@first_anomaly | 5 | 80 | 0 | 20 | 0 | 0 | +7.0 | +10.5 |
| tce | carry_no_place@first_anomaly | 5 | 60 | 20 | 20 | 0 | 40 | +1.5 | +4.8 |
| tce | slow@first_anomaly | 1 | 0 | 0 | 100 | 0 | 0 | +5.0 | - |
| tce | other | 32 | 16 | 44 | 41 | 0 | 12 | +5.0 | +3.5 |
| tce | other@first_anomaly | 34 | 21 | 41 | 38 | 0 | 12 | +5.0 | +3.5 |
| tce | ALL_FAILURES | 510 | 22 | 32 | 46 | 0 | 13 | +4.5 | +4.5 |
| tce | ALL_FAILURES@first_anomaly | 528 | 20 | 34 | 46 | 0 | 12 | +4.5 | +4.5 |
| stac_single | grasp_fail | 301 | 25 | 56 | 19 | 0 | 4 | +4.5 | +4.5 |
| stac_single | grasp_fail@first_anomaly | 303 | 22 | 59 | 19 | 0 | 4 | +5.0 | +4.8 |
| stac_single | misplace | 106 | 23 | 5 | 73 | 0 | 38 | +0.5 | +5.0 |
| stac_single | misplace@first_anomaly | 109 | 22 | 6 | 72 | 0 | 36 | +0.5 | +4.8 |
| stac_single | lost_object | 51 | 20 | 31 | 49 | 0 | 14 | +3.5 | +5.8 |
| stac_single | lost_object@first_anomaly | 51 | 20 | 31 | 49 | 0 | 12 | +3.5 | +5.8 |
| stac_single | wrong_object | 20 | 30 | 65 | 5 | 0 | 15 | +7.5 | +9.0 |
| stac_single | wrong_object@first_anomaly | 20 | 15 | 80 | 5 | 0 | 5 | +10.0 | +9.0 |
| stac_single | articulation_fail@first_anomaly | 5 | 80 | 0 | 20 | 0 | 0 | +7.0 | +10.5 |
| stac_single | carry_no_place@first_anomaly | 5 | 60 | 20 | 20 | 0 | 40 | +1.5 | +4.8 |
| stac_single | slow@first_anomaly | 1 | 100 | 0 | 0 | 0 | 0 | +5.0 | +9.5 |
| stac_single | other | 32 | 19 | 53 | 28 | 0 | 12 | +5.0 | +3.5 |
| stac_single | other@first_anomaly | 34 | 24 | 50 | 26 | 0 | 12 | +5.0 | +3.5 |
| stac_single | ALL_FAILURES | 510 | 24 | 43 | 33 | 0 | 13 | +4.5 | +4.5 |
| stac_single | ALL_FAILURES@first_anomaly | 528 | 23 | 44 | 33 | 0 | 12 | +4.5 | +5.0 |
| samp_var | grasp_fail | 301 | 13 | 49 | 39 | 0 | 4 | +4.5 | +4.5 |
| samp_var | grasp_fail@first_anomaly | 303 | 11 | 50 | 39 | 0 | 4 | +5.0 | +4.5 |
| samp_var | misplace | 106 | 15 | 9 | 75 | 0 | 38 | +0.5 | +3.5 |
| samp_var | misplace@first_anomaly | 109 | 15 | 9 | 76 | 0 | 36 | +0.5 | +3.5 |
| samp_var | lost_object | 51 | 10 | 14 | 76 | 0 | 14 | +3.5 | +3.8 |
| samp_var | lost_object@first_anomaly | 51 | 10 | 14 | 76 | 0 | 12 | +3.5 | +3.8 |
| samp_var | wrong_object | 20 | 20 | 45 | 35 | 0 | 15 | +7.5 | +11.0 |
| samp_var | wrong_object@first_anomaly | 20 | 10 | 55 | 35 | 0 | 5 | +10.0 | +11.0 |
| samp_var | articulation_fail@first_anomaly | 5 | 80 | 0 | 20 | 0 | 0 | +7.0 | +10.5 |
| samp_var | carry_no_place@first_anomaly | 5 | 20 | 20 | 60 | 0 | 40 | +1.5 | +2.2 |
| samp_var | slow@first_anomaly | 1 | 0 | 0 | 100 | 0 | 0 | +5.0 | - |
| samp_var | other | 32 | 3 | 41 | 56 | 0 | 12 | +5.0 | +3.2 |
| samp_var | other@first_anomaly | 34 | 3 | 38 | 59 | 0 | 12 | +5.0 | +3.2 |
| samp_var | ALL_FAILURES | 510 | 13 | 36 | 51 | 0 | 13 | +4.5 | +4.0 |
| samp_var | ALL_FAILURES@first_anomaly | 528 | 12 | 37 | 52 | 0 | 12 | +4.5 | +4.0 |
| stac_energy | grasp_fail | 301 | 21 | 57 | 22 | 0 | 4 | +4.5 | +4.5 |
| stac_energy | grasp_fail@first_anomaly | 303 | 18 | 59 | 22 | 0 | 4 | +5.0 | +4.5 |
| stac_energy | misplace | 106 | 22 | 2 | 76 | 0 | 38 | +0.5 | +4.0 |
| stac_energy | misplace@first_anomaly | 109 | 21 | 3 | 76 | 0 | 36 | +0.5 | +4.2 |
| stac_energy | lost_object | 51 | 14 | 29 | 57 | 0 | 14 | +3.5 | +5.2 |
| stac_energy | lost_object@first_anomaly | 51 | 14 | 29 | 57 | 0 | 12 | +3.5 | +5.2 |
| stac_energy | wrong_object | 20 | 30 | 65 | 5 | 0 | 15 | +7.5 | +9.0 |
| stac_energy | wrong_object@first_anomaly | 20 | 15 | 80 | 5 | 0 | 5 | +10.0 | +9.0 |
| stac_energy | articulation_fail@first_anomaly | 5 | 80 | 0 | 20 | 0 | 0 | +7.0 | +10.2 |
| stac_energy | carry_no_place@first_anomaly | 5 | 60 | 20 | 20 | 0 | 40 | +1.5 | +4.8 |
| stac_energy | slow@first_anomaly | 1 | 100 | 0 | 0 | 0 | 0 | +5.0 | +11.0 |
| stac_energy | other | 32 | 19 | 47 | 34 | 0 | 12 | +5.0 | +3.5 |
| stac_energy | other@first_anomaly | 34 | 21 | 47 | 32 | 0 | 12 | +5.0 | +3.5 |
| stac_energy | ALL_FAILURES | 510 | 20 | 43 | 37 | 0 | 13 | +4.5 | +4.5 |
| stac_energy | ALL_FAILURES@first_anomaly | 528 | 20 | 44 | 37 | 0 | 12 | +4.5 | +4.5 |


### T6c: pre-event alarms against chance

Observed = % of failures (with a t_event, tasks with >= 10 successes) whose band alarm comes at a call <= c_e - g (g = 1: any call before the event call; g = 2: >= 1 s before; g = 4: >= 2 s before). Chance = for each such failure, the share of the SAME task's successes (their own leave-own-initial-state-out thresholds; successes that ended before c_e count with whatever they did while running) that alarmed at a call <= c_e - g, averaged over the failures = the expected % if the failing rollouts behaved like successes up to the event. Difference with a 95 % bootstrap interval over failures (2000 resamples).


| detector | type | alarm before the event call by | n fail | observed % | chance % | observed - chance (pp) [95 % CI] |
|---|---|---|---|---|---|---|
| tce | grasp_fail | >= 1 call (0.5 s) | 301 | 22.6 | 9.1 | +13.5 [+8.9, +18.3] |
| tce | grasp_fail | >= 2 calls (1.0 s) | 301 | 18.3 | 7.9 | +10.3 [+6.2, +14.7] |
| tce | grasp_fail | >= 4 calls (2.0 s) | 301 | 11.3 | 6.0 | +5.3 [+1.7, +8.7] |
| tce | misplace | >= 1 call (0.5 s) | 106 | 23.6 | 10.3 | +13.3 [+5.7, +21.6] |
| tce | misplace | >= 2 calls (1.0 s) | 106 | 22.6 | 10.0 | +12.6 [+4.9, +21.1] |
| tce | misplace | >= 4 calls (2.0 s) | 106 | 21.7 | 9.3 | +12.4 [+5.2, +20.6] |
| tce | lost_object | >= 1 call (0.5 s) | 51 | 15.7 | 11.0 | +4.7 [-4.7, +14.6] |
| tce | lost_object | >= 2 calls (1.0 s) | 51 | 15.7 | 10.6 | +5.1 [-4.6, +16.2] |
| tce | lost_object | >= 4 calls (2.0 s) | 51 | 15.7 | 9.0 | +6.7 [-2.5, +16.7] |
| tce | wrong_object | >= 1 call (0.5 s) | 20 | 30.0 | 6.3 | +23.7 [+5.0, +43.6] |
| tce | wrong_object | >= 2 calls (1.0 s) | 20 | 25.0 | 6.2 | +18.8 [+1.0, +37.5] |
| tce | wrong_object | >= 4 calls (2.0 s) | 20 | 25.0 | 4.8 | +20.2 [+3.4, +38.6] |
| tce | other | >= 1 call (0.5 s) | 32 | 15.6 | 10.0 | +5.6 [-6.6, +18.2] |
| tce | other | >= 2 calls (1.0 s) | 32 | 15.6 | 8.8 | +6.9 [-5.3, +19.4] |
| tce | other | >= 4 calls (2.0 s) | 32 | 15.6 | 6.0 | +9.6 [-1.1, +22.1] |
| tce | ALL_FAILURES | >= 1 call (0.5 s) | 510 | 22.0 | 9.5 | +12.5 [+8.8, +16.1] |
| tce | ALL_FAILURES | >= 2 calls (1.0 s) | 510 | 19.0 | 8.6 | +10.4 [+7.1, +13.8] |
| tce | ALL_FAILURES | >= 4 calls (2.0 s) | 510 | 14.7 | 6.9 | +7.8 [+5.0, +10.7] |
| stac_single | grasp_fail | >= 1 call (0.5 s) | 301 | 24.9 | 8.6 | +16.3 [+11.7, +21.1] |
| stac_single | grasp_fail | >= 2 calls (1.0 s) | 301 | 20.6 | 7.8 | +12.8 [+8.6, +17.5] |
| stac_single | grasp_fail | >= 4 calls (2.0 s) | 301 | 14.0 | 6.2 | +7.8 [+4.1, +11.4] |
| stac_single | misplace | >= 1 call (0.5 s) | 106 | 22.6 | 11.1 | +11.5 [+3.3, +19.8] |
| stac_single | misplace | >= 2 calls (1.0 s) | 106 | 21.7 | 11.0 | +10.7 [+3.2, +18.3] |
| stac_single | misplace | >= 4 calls (2.0 s) | 106 | 21.7 | 10.2 | +11.5 [+4.1, +19.8] |
| stac_single | lost_object | >= 1 call (0.5 s) | 51 | 21.6 | 11.0 | +10.5 [+0.4, +22.3] |
| stac_single | lost_object | >= 2 calls (1.0 s) | 51 | 19.6 | 10.7 | +8.9 [-1.4, +20.5] |
| stac_single | lost_object | >= 4 calls (2.0 s) | 51 | 19.6 | 8.7 | +10.9 [+0.2, +21.8] |
| stac_single | wrong_object | >= 1 call (0.5 s) | 20 | 30.0 | 6.3 | +23.7 [+4.9, +43.7] |
| stac_single | wrong_object | >= 2 calls (1.0 s) | 20 | 25.0 | 6.2 | +18.8 [+1.0, +37.7] |
| stac_single | wrong_object | >= 4 calls (2.0 s) | 20 | 25.0 | 4.4 | +20.6 [+3.5, +39.3] |
| stac_single | other | >= 1 call (0.5 s) | 32 | 18.8 | 9.9 | +8.9 [-3.5, +21.8] |
| stac_single | other | >= 2 calls (1.0 s) | 32 | 18.8 | 8.7 | +10.0 [-2.4, +23.0] |
| stac_single | other | >= 4 calls (2.0 s) | 32 | 15.6 | 6.6 | +9.0 [-2.2, +21.6] |
| stac_single | ALL_FAILURES | >= 1 call (0.5 s) | 510 | 23.9 | 9.4 | +14.5 [+10.8, +18.4] |
| stac_single | ALL_FAILURES | >= 2 calls (1.0 s) | 510 | 20.8 | 8.7 | +12.1 [+8.8, +15.6] |
| stac_single | ALL_FAILURES | >= 4 calls (2.0 s) | 510 | 16.7 | 7.2 | +9.5 [+6.4, +12.5] |
| samp_var | grasp_fail | >= 1 call (0.5 s) | 301 | 13.0 | 7.7 | +5.2 [+1.6, +9.0] |
| samp_var | grasp_fail | >= 2 calls (1.0 s) | 301 | 10.0 | 7.1 | +2.9 [-0.2, +6.4] |
| samp_var | grasp_fail | >= 4 calls (2.0 s) | 301 | 7.0 | 6.4 | +0.6 [-2.2, +3.5] |
| samp_var | misplace | >= 1 call (0.5 s) | 106 | 15.1 | 9.4 | +5.7 [-0.7, +12.8] |
| samp_var | misplace | >= 2 calls (1.0 s) | 106 | 13.2 | 9.1 | +4.1 [-1.9, +10.9] |
| samp_var | misplace | >= 4 calls (2.0 s) | 106 | 10.4 | 8.3 | +2.1 [-3.3, +8.4] |
| samp_var | lost_object | >= 1 call (0.5 s) | 51 | 9.8 | 9.7 | +0.1 [-7.3, +8.5] |
| samp_var | lost_object | >= 2 calls (1.0 s) | 51 | 9.8 | 9.5 | +0.3 [-7.4, +9.7] |
| samp_var | lost_object | >= 4 calls (2.0 s) | 51 | 7.8 | 8.3 | -0.4 [-6.5, +7.5] |
| samp_var | wrong_object | >= 1 call (0.5 s) | 20 | 20.0 | 5.1 | +14.9 [-0.1, +33.9] |
| samp_var | wrong_object | >= 2 calls (1.0 s) | 20 | 20.0 | 4.9 | +15.1 [-0.5, +32.5] |
| samp_var | wrong_object | >= 4 calls (2.0 s) | 20 | 20.0 | 3.8 | +16.2 [+1.5, +35.0] |
| samp_var | other | >= 1 call (0.5 s) | 32 | 3.1 | 5.6 | -2.5 [-6.5, +4.1] |
| samp_var | other | >= 2 calls (1.0 s) | 32 | 3.1 | 5.6 | -2.5 [-6.5, +4.3] |
| samp_var | other | >= 4 calls (2.0 s) | 32 | 3.1 | 5.3 | -2.2 [-6.2, +4.3] |
| samp_var | ALL_FAILURES | >= 1 call (0.5 s) | 510 | 12.7 | 8.0 | +4.7 [+1.8, +7.6] |
| samp_var | ALL_FAILURES | >= 2 calls (1.0 s) | 510 | 10.6 | 7.6 | +3.0 [+0.5, +5.6] |
| samp_var | ALL_FAILURES | >= 4 calls (2.0 s) | 510 | 8.0 | 6.8 | +1.2 [-1.0, +3.6] |
| stac_energy | grasp_fail | >= 1 call (0.5 s) | 301 | 20.6 | 7.7 | +12.9 [+8.5, +17.6] |
| stac_energy | grasp_fail | >= 2 calls (1.0 s) | 301 | 17.9 | 7.0 | +10.9 [+6.9, +15.3] |
| stac_energy | grasp_fail | >= 4 calls (2.0 s) | 301 | 13.0 | 5.7 | +7.3 [+3.6, +10.9] |
| stac_energy | misplace | >= 1 call (0.5 s) | 106 | 21.7 | 10.2 | +11.5 [+3.9, +19.8] |
| stac_energy | misplace | >= 2 calls (1.0 s) | 106 | 21.7 | 10.0 | +11.7 [+4.1, +19.5] |
| stac_energy | misplace | >= 4 calls (2.0 s) | 106 | 21.7 | 9.2 | +12.5 [+5.0, +20.7] |
| stac_energy | lost_object | >= 1 call (0.5 s) | 51 | 13.7 | 10.7 | +3.0 [-6.4, +12.7] |
| stac_energy | lost_object | >= 2 calls (1.0 s) | 51 | 13.7 | 10.2 | +3.6 [-4.6, +14.7] |
| stac_energy | lost_object | >= 4 calls (2.0 s) | 51 | 13.7 | 8.2 | +5.5 [-3.2, +15.4] |
| stac_energy | wrong_object | >= 1 call (0.5 s) | 20 | 30.0 | 4.5 | +25.5 [+6.8, +45.3] |
| stac_energy | wrong_object | >= 2 calls (1.0 s) | 20 | 25.0 | 4.5 | +20.5 [+3.0, +39.2] |
| stac_energy | wrong_object | >= 4 calls (2.0 s) | 20 | 25.0 | 3.9 | +21.1 [+3.8, +39.6] |
| stac_energy | other | >= 1 call (0.5 s) | 32 | 18.8 | 7.4 | +11.3 [-1.0, +24.3] |
| stac_energy | other | >= 2 calls (1.0 s) | 32 | 18.8 | 7.3 | +11.5 [-1.2, +26.5] |
| stac_energy | other | >= 4 calls (2.0 s) | 32 | 15.6 | 5.3 | +10.3 [-1.1, +22.8] |
| stac_energy | ALL_FAILURES | >= 1 call (0.5 s) | 510 | 20.4 | 8.4 | +12.0 [+8.7, +15.5] |
| stac_energy | ALL_FAILURES | >= 2 calls (1.0 s) | 510 | 18.6 | 7.9 | +10.8 [+7.5, +14.0] |
| stac_energy | ALL_FAILURES | >= 4 calls (2.0 s) | 510 | 15.5 | 6.6 | +8.9 [+5.8, +12.0] |


Figure: failure_types_fig/event_aligned_main.{png,pdf} (T5 medians / IQR for stac_single and stac_energy, points with >= 15 failures).


# Appendix: earlier lead-time rules (v2 report)


## Appendix A: lead time, per-call 90th-percentile rule, all failures (reference time = t_event, else the v1 t_fail, which may be a deadline), all suites

| detector | type | n fail | % before event | % 0-5 calls after | % later | % never | median alarm - event (calls) | (s) | % successes ever alarmed |
|---|---|---|---|---|---|---|---|---|---|
| tce | grasp_fail | 384 | 60 | 33 | 1 | 6 | -3.0 | -1.5 | 39 |
| tce | misplace | 122 | 52 | 15 | 9 | 24 | -8.0 | -4.0 | 39 |
| tce | lost_object | 54 | 67 | 15 | 4 | 15 | -6.0 | -3.0 | 39 |
| tce | wrong_object | 46 | 61 | 33 | 0 | 7 | -2.0 | -1.0 | 39 |
| tce | articulation_fail | 25 | 92 | 0 | 0 | 8 | -26.0 | -13.0 | 39 |
| tce | carry_no_place | 25 | 64 | 4 | 0 | 32 | -23.0 | -11.5 | 39 |
| tce | slow | 17 | 88 | 0 | 0 | 12 | -37.0 | -18.5 | 39 |
| tce | other | 49 | 55 | 29 | 2 | 14 | -2.5 | -1.2 | 39 |
| tce | ALL_FAILURES | 722 | 61 | 25 | 2 | 11 | -4.0 | -2.0 | 39 |
| stac_single | grasp_fail | 384 | 58 | 35 | 6 | 1 | -2.0 | -1.0 | 38 |
| stac_single | misplace | 122 | 52 | 17 | 23 | 8 | -6.0 | -3.0 | 38 |
| stac_single | lost_object | 54 | 57 | 22 | 7 | 13 | -6.0 | -3.0 | 38 |
| stac_single | wrong_object | 46 | 50 | 30 | 7 | 13 | -1.5 | -0.8 | 38 |
| stac_single | articulation_fail | 25 | 92 | 0 | 0 | 8 | -26.0 | -13.0 | 38 |
| stac_single | carry_no_place | 25 | 92 | 4 | 4 | 0 | -20.0 | -10.0 | 38 |
| stac_single | slow | 17 | 88 | 0 | 0 | 12 | -18.0 | -9.0 | 38 |
| stac_single | other | 49 | 63 | 31 | 4 | 2 | -3.0 | -1.5 | 38 |
| stac_single | ALL_FAILURES | 722 | 60 | 28 | 8 | 4 | -3.0 | -1.5 | 38 |
| neg_acm_exec | grasp_fail | 384 | 29 | 8 | 15 | 49 | -1.0 | -0.5 | 31 |
| neg_acm_exec | misplace | 122 | 25 | 35 | 17 | 23 | +2.0 | +1.0 | 31 |
| neg_acm_exec | lost_object | 54 | 30 | 20 | 17 | 33 | +1.0 | +0.5 | 31 |
| neg_acm_exec | wrong_object | 46 | 22 | 11 | 13 | 54 | +0.0 | +0.0 | 31 |
| neg_acm_exec | articulation_fail | 25 | 60 | 0 | 0 | 40 | -21.0 | -10.5 | 31 |
| neg_acm_exec | carry_no_place | 25 | 64 | 4 | 0 | 32 | -19.0 | -9.5 | 31 |
| neg_acm_exec | slow | 17 | 53 | 0 | 0 | 47 | -20.0 | -10.0 | 31 |
| neg_acm_exec | other | 49 | 31 | 4 | 20 | 45 | -3.0 | -1.5 | 31 |
| neg_acm_exec | ALL_FAILURES | 722 | 31 | 13 | 14 | 43 | -1.0 | -0.5 | 31 |
| samp_var | grasp_fail | 384 | 47 | 31 | 7 | 15 | -1.5 | -0.8 | 32 |
| samp_var | misplace | 122 | 42 | 19 | 16 | 23 | -2.0 | -1.0 | 32 |
| samp_var | lost_object | 54 | 57 | 11 | 11 | 20 | -9.0 | -4.5 | 32 |
| samp_var | wrong_object | 46 | 46 | 22 | 9 | 24 | -3.0 | -1.5 | 32 |
| samp_var | articulation_fail | 25 | 84 | 0 | 0 | 16 | -27.0 | -13.5 | 32 |
| samp_var | carry_no_place | 25 | 56 | 4 | 0 | 40 | -18.0 | -9.0 | 32 |
| samp_var | slow | 17 | 59 | 0 | 0 | 41 | -21.0 | -10.5 | 32 |
| samp_var | other | 49 | 29 | 33 | 12 | 27 | +2.5 | +1.2 | 32 |
| samp_var | ALL_FAILURES | 722 | 48 | 24 | 9 | 20 | -3.0 | -1.5 | 32 |
| samp_var_cum | grasp_fail | 384 | 49 | 32 | 17 | 3 | -1.0 | -0.5 | 37 |
| samp_var_cum | misplace | 122 | 45 | 18 | 24 | 13 | -2.0 | -1.0 | 37 |
| samp_var_cum | lost_object | 54 | 52 | 13 | 24 | 11 | -6.0 | -3.0 | 37 |
| samp_var_cum | wrong_object | 46 | 48 | 26 | 24 | 2 | +0.0 | +0.0 | 37 |
| samp_var_cum | articulation_fail | 25 | 88 | 0 | 0 | 12 | -23.0 | -11.5 | 37 |
| samp_var_cum | carry_no_place | 25 | 84 | 0 | 0 | 16 | -11.0 | -5.5 | 37 |
| samp_var_cum | slow | 17 | 88 | 0 | 0 | 12 | -25.0 | -12.5 | 37 |
| samp_var_cum | other | 49 | 39 | 35 | 16 | 10 | +1.5 | +0.8 | 37 |
| samp_var_cum | ALL_FAILURES | 722 | 51 | 25 | 17 | 7 | -2.0 | -1.0 | 37 |
| stac_multi | grasp_fail | 384 | 60 | 33 | 6 | 1 | -2.0 | -1.0 | 38 |
| stac_multi | misplace | 122 | 50 | 18 | 25 | 7 | -2.0 | -1.0 | 38 |
| stac_multi | lost_object | 54 | 57 | 22 | 7 | 13 | -6.0 | -3.0 | 38 |
| stac_multi | wrong_object | 46 | 52 | 28 | 11 | 9 | -2.0 | -1.0 | 38 |
| stac_multi | articulation_fail | 25 | 92 | 0 | 0 | 8 | -26.0 | -13.0 | 38 |
| stac_multi | carry_no_place | 25 | 92 | 4 | 4 | 0 | -14.0 | -7.0 | 38 |
| stac_multi | slow | 17 | 88 | 0 | 0 | 12 | -20.0 | -10.0 | 38 |
| stac_multi | other | 49 | 65 | 31 | 4 | 0 | -3.0 | -1.5 | 38 |
| stac_multi | ALL_FAILURES | 722 | 61 | 26 | 9 | 4 | -3.0 | -1.5 | 38 |
| stac_energy | grasp_fail | 384 | 57 | 33 | 9 | 1 | -2.0 | -1.0 | 37 |
| stac_energy | misplace | 122 | 51 | 16 | 25 | 7 | -6.0 | -3.0 | 37 |
| stac_energy | lost_object | 54 | 54 | 24 | 11 | 11 | -5.0 | -2.5 | 37 |
| stac_energy | wrong_object | 46 | 48 | 26 | 11 | 15 | -2.0 | -1.0 | 37 |
| stac_energy | articulation_fail | 25 | 88 | 0 | 0 | 12 | -26.0 | -13.0 | 37 |
| stac_energy | carry_no_place | 25 | 96 | 4 | 0 | 0 | -14.0 | -7.0 | 37 |
| stac_energy | slow | 17 | 94 | 0 | 0 | 6 | -22.0 | -11.0 | 37 |
| stac_energy | other | 49 | 63 | 31 | 2 | 4 | -5.0 | -2.5 | 37 |
| stac_energy | ALL_FAILURES | 722 | 59 | 26 | 11 | 4 | -3.0 | -1.5 | 37 |
| instr_gap | grasp_fail | 384 | 47 | 27 | 13 | 13 | -1.0 | -0.5 | 36 |
| instr_gap | misplace | 122 | 45 | 9 | 9 | 37 | -9.0 | -4.5 | 36 |
| instr_gap | lost_object | 54 | 50 | 13 | 15 | 22 | -4.0 | -2.0 | 36 |
| instr_gap | wrong_object | 46 | 41 | 33 | 20 | 7 | +0.0 | +0.0 | 36 |
| instr_gap | articulation_fail | 25 | 76 | 0 | 0 | 24 | -19.0 | -9.5 | 36 |
| instr_gap | carry_no_place | 25 | 56 | 4 | 0 | 40 | -14.0 | -7.0 | 36 |
| instr_gap | slow | 17 | 47 | 0 | 0 | 53 | -21.0 | -10.5 | 36 |
| instr_gap | other | 49 | 43 | 31 | 6 | 20 | -3.0 | -1.5 | 36 |
| instr_gap | ALL_FAILURES | 722 | 48 | 21 | 11 | 20 | -3.0 | -1.5 | 36 |
| neg_instr_gap | grasp_fail | 384 | 26 | 4 | 12 | 58 | -3.0 | -1.5 | 44 |
| neg_instr_gap | misplace | 122 | 34 | 39 | 8 | 19 | +0.0 | +0.0 | 44 |
| neg_instr_gap | lost_object | 54 | 30 | 22 | 19 | 30 | +2.0 | +1.0 | 44 |
| neg_instr_gap | wrong_object | 46 | 30 | 11 | 13 | 46 | -1.0 | -0.5 | 44 |
| neg_instr_gap | articulation_fail | 25 | 52 | 0 | 0 | 48 | -15.0 | -7.5 | 44 |
| neg_instr_gap | carry_no_place | 25 | 44 | 0 | 0 | 56 | -28.0 | -14.0 | 44 |
| neg_instr_gap | slow | 17 | 35 | 0 | 0 | 65 | -18.0 | -9.0 | 44 |
| neg_instr_gap | other | 49 | 31 | 4 | 24 | 41 | -3.0 | -1.5 | 44 |
| neg_instr_gap | ALL_FAILURES | 722 | 30 | 11 | 12 | 47 | -3.0 | -1.5 | 44 |
| step_index | grasp_fail | 384 | 4 | 12 | 84 | 0 | +10.0 | +5.0 | 5 |
| step_index | misplace | 122 | 18 | 48 | 34 | 0 | +2.0 | +1.0 | 5 |
| step_index | lost_object | 54 | 11 | 17 | 72 | 0 | +10.5 | +5.2 | 5 |
| step_index | wrong_object | 46 | 9 | 11 | 80 | 0 | +11.0 | +5.5 | 5 |
| step_index | articulation_fail | 25 | 100 | 0 | 0 | 0 | -5.0 | -2.5 | 5 |
| step_index | carry_no_place | 25 | 80 | 4 | 16 | 0 | -7.0 | -3.5 | 5 |
| step_index | slow | 17 | 100 | 0 | 0 | 0 | -5.0 | -2.5 | 5 |
| step_index | other | 49 | 14 | 10 | 76 | 0 | +11.0 | +5.5 | 5 |
| step_index | ALL_FAILURES | 722 | 16 | 17 | 66 | 0 | +9.0 | +4.5 | 5 |


## Appendix A: lead time, per-call 90th-percentile rule, deadline-free subset (failures with a t_event only), all suites

| detector | type | n fail | % before event | % 0-5 calls after | % later | % never | median alarm - event (calls) | (s) | % successes ever alarmed |
|---|---|---|---|---|---|---|---|---|---|
| tce | grasp_fail | 351 | 56 | 36 | 1 | 7 | -2.0 | -1.0 | 39 |
| tce | misplace | 119 | 51 | 15 | 9 | 24 | -8.0 | -4.0 | 39 |
| tce | lost_object | 54 | 67 | 15 | 4 | 15 | -6.0 | -3.0 | 39 |
| tce | wrong_object | 46 | 61 | 33 | 0 | 7 | -2.0 | -1.0 | 39 |
| tce | other | 32 | 41 | 38 | 3 | 19 | -1.0 | -0.5 | 39 |
| tce | ALL_FAILURES | 602 | 56 | 30 | 3 | 12 | -3.0 | -1.5 | 39 |
| stac_single | grasp_fail | 351 | 54 | 39 | 7 | 1 | -1.0 | -0.5 | 38 |
| stac_single | misplace | 119 | 50 | 18 | 24 | 8 | -2.0 | -1.0 | 38 |
| stac_single | lost_object | 54 | 57 | 22 | 7 | 13 | -6.0 | -3.0 | 38 |
| stac_single | wrong_object | 46 | 50 | 30 | 7 | 13 | -1.5 | -0.8 | 38 |
| stac_single | other | 32 | 50 | 41 | 6 | 3 | -2.0 | -1.0 | 38 |
| stac_single | ALL_FAILURES | 602 | 53 | 33 | 10 | 5 | -2.0 | -1.0 | 38 |
| neg_acm_exec | grasp_fail | 351 | 27 | 8 | 16 | 48 | -1.0 | -0.5 | 31 |
| neg_acm_exec | misplace | 119 | 24 | 36 | 18 | 23 | +2.0 | +1.0 | 31 |
| neg_acm_exec | lost_object | 54 | 30 | 20 | 17 | 33 | +1.0 | +0.5 | 31 |
| neg_acm_exec | wrong_object | 46 | 22 | 11 | 13 | 54 | +0.0 | +0.0 | 31 |
| neg_acm_exec | other | 32 | 28 | 3 | 19 | 50 | -4.0 | -2.0 | 31 |
| neg_acm_exec | ALL_FAILURES | 602 | 26 | 15 | 16 | 43 | +1.0 | +0.5 | 31 |
| samp_var | grasp_fail | 351 | 43 | 34 | 7 | 16 | -1.0 | -0.5 | 32 |
| samp_var | misplace | 119 | 42 | 19 | 17 | 22 | -2.0 | -1.0 | 32 |
| samp_var | lost_object | 54 | 57 | 11 | 11 | 20 | -9.0 | -4.5 | 32 |
| samp_var | wrong_object | 46 | 46 | 22 | 9 | 24 | -3.0 | -1.5 | 32 |
| samp_var | other | 32 | 28 | 28 | 16 | 28 | +3.0 | +1.5 | 32 |
| samp_var | ALL_FAILURES | 602 | 44 | 28 | 10 | 19 | -1.0 | -0.5 | 32 |
| samp_var_cum | grasp_fail | 351 | 44 | 34 | 18 | 3 | +0.0 | +0.0 | 37 |
| samp_var_cum | misplace | 119 | 45 | 18 | 24 | 13 | -1.5 | -0.8 | 37 |
| samp_var_cum | lost_object | 54 | 52 | 13 | 24 | 11 | -6.0 | -3.0 | 37 |
| samp_var_cum | wrong_object | 46 | 48 | 26 | 24 | 2 | +0.0 | +0.0 | 37 |
| samp_var_cum | other | 32 | 38 | 34 | 22 | 6 | +2.5 | +1.2 | 37 |
| samp_var_cum | ALL_FAILURES | 602 | 45 | 29 | 21 | 6 | +0.0 | +0.0 | 37 |
| stac_multi | grasp_fail | 351 | 56 | 36 | 6 | 1 | -1.0 | -0.5 | 38 |
| stac_multi | misplace | 119 | 50 | 18 | 25 | 7 | -2.0 | -1.0 | 38 |
| stac_multi | lost_object | 54 | 57 | 22 | 7 | 13 | -6.0 | -3.0 | 38 |
| stac_multi | wrong_object | 46 | 52 | 28 | 11 | 9 | -2.0 | -1.0 | 38 |
| stac_multi | other | 32 | 53 | 41 | 6 | 0 | -2.0 | -1.0 | 38 |
| stac_multi | ALL_FAILURES | 602 | 54 | 31 | 10 | 4 | -2.0 | -1.0 | 38 |
| stac_energy | grasp_fail | 351 | 52 | 36 | 10 | 1 | -1.0 | -0.5 | 37 |
| stac_energy | misplace | 119 | 50 | 17 | 26 | 8 | -4.5 | -2.2 | 37 |
| stac_energy | lost_object | 54 | 54 | 24 | 11 | 11 | -5.0 | -2.5 | 37 |
| stac_energy | wrong_object | 46 | 48 | 26 | 11 | 15 | -2.0 | -1.0 | 37 |
| stac_energy | other | 32 | 50 | 41 | 3 | 6 | -3.0 | -1.5 | 37 |
| stac_energy | ALL_FAILURES | 602 | 51 | 31 | 13 | 5 | -1.0 | -0.5 | 37 |
| instr_gap | grasp_fail | 351 | 43 | 30 | 14 | 13 | +0.0 | +0.0 | 36 |
| instr_gap | misplace | 119 | 45 | 9 | 9 | 36 | -8.5 | -4.2 | 36 |
| instr_gap | lost_object | 54 | 50 | 13 | 15 | 22 | -4.0 | -2.0 | 36 |
| instr_gap | wrong_object | 46 | 41 | 33 | 20 | 7 | +0.0 | +0.0 | 36 |
| instr_gap | other | 32 | 47 | 28 | 6 | 19 | -3.0 | -1.5 | 36 |
| instr_gap | ALL_FAILURES | 602 | 44 | 24 | 13 | 18 | -1.0 | -0.5 | 36 |
| neg_instr_gap | grasp_fail | 351 | 27 | 4 | 13 | 56 | -3.0 | -1.5 | 44 |
| neg_instr_gap | misplace | 119 | 34 | 39 | 8 | 18 | +0.0 | +0.0 | 44 |
| neg_instr_gap | lost_object | 54 | 30 | 22 | 19 | 30 | +2.0 | +1.0 | 44 |
| neg_instr_gap | wrong_object | 46 | 30 | 11 | 13 | 46 | -1.0 | -0.5 | 44 |
| neg_instr_gap | other | 32 | 28 | 6 | 28 | 38 | +3.0 | +1.5 | 44 |
| neg_instr_gap | ALL_FAILURES | 602 | 29 | 13 | 13 | 44 | -1.0 | -0.5 | 44 |
| step_index | grasp_fail | 351 | 4 | 8 | 88 | 0 | +10.0 | +5.0 | 5 |
| step_index | misplace | 119 | 16 | 50 | 34 | 0 | +3.0 | +1.5 | 5 |
| step_index | lost_object | 54 | 11 | 17 | 72 | 0 | +10.5 | +5.2 | 5 |
| step_index | wrong_object | 46 | 9 | 11 | 80 | 0 | +11.0 | +5.5 | 5 |
| step_index | other | 32 | 9 | 6 | 84 | 0 | +11.0 | +5.5 | 5 |
| step_index | ALL_FAILURES | 602 | 7 | 17 | 75 | 0 | +10.0 | +5.0 | 5 |


Threshold: per task and call, 90th percentile of same-task successes still running (>= 5; carried forward after that); successes use thresholds without their own initial state's episodes. 'before' = alarm call < event call (an alarm in the event call itself counts as 0 and happens at step 10c, i.e. up to 9 steps before the event step). Failures in tasks with < 5 successes have no threshold and are left out (0 failures). Per-suite rows in failure_types_t6_lead_time.csv.


## Appendix B: lead time with a threshold calibrated to <= 10 % alarmed successes, deadline-free subset, all suites

The 90th-percentile-per-call rule of appendix A alarms 31-44 % of the successes at least once (multiplicity over calls; step_index excluded), which makes 'before the event' cheap. Here, per detector, the per-call quantile q is raised to the smallest of 0.9, 0.95, 0.98, 1.0 whose realised (leave-own-init-out) success alarm rate over all suites is <= 10 % (q = 1.0 = the maximum of the other successes; if even that exceeds 10 %, q = 1.0 is used and its rate shown).

| detector | q | type | n fail | % before event | % 0-5 calls after | % later | % never | median alarm - event (calls) | (s) | % successes ever alarmed | success alarm % per q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| tce | 1.0 | grasp_fail | 351 | 25 | 40 | 6 | 29 | +1.0 | +0.5 | 8 | 0.9:39% 0.95:25% 0.98:15% 1.0:8% |
| tce | 1.0 | misplace | 119 | 24 | 9 | 8 | 60 | -6.0 | -3.0 | 8 | 0.9:39% 0.95:25% 0.98:15% 1.0:8% |
| tce | 1.0 | lost_object | 54 | 11 | 19 | 11 | 59 | +1.5 | +0.8 | 8 | 0.9:39% 0.95:25% 0.98:15% 1.0:8% |
| tce | 1.0 | wrong_object | 46 | 46 | 39 | 4 | 11 | -1.0 | -0.5 | 8 | 0.9:39% 0.95:25% 0.98:15% 1.0:8% |
| tce | 1.0 | other | 32 | 16 | 47 | 0 | 38 | +3.0 | +1.5 | 8 | 0.9:39% 0.95:25% 0.98:15% 1.0:8% |
| tce | 1.0 | ALL_FAILURES | 602 | 25 | 32 | 6 | 37 | +1.0 | +0.5 | 8 | 0.9:39% 0.95:25% 0.98:15% 1.0:8% |
| stac_single | 1.0 | grasp_fail | 351 | 29 | 44 | 23 | 5 | +1.0 | +0.5 | 9 | 0.9:38% 0.95:24% 0.98:14% 1.0:9% |
| stac_single | 1.0 | misplace | 119 | 26 | 13 | 39 | 23 | +5.5 | +2.8 | 9 | 0.9:38% 0.95:24% 0.98:14% 1.0:9% |
| stac_single | 1.0 | lost_object | 54 | 13 | 30 | 22 | 35 | +4.0 | +2.0 | 9 | 0.9:38% 0.95:24% 0.98:14% 1.0:9% |
| stac_single | 1.0 | wrong_object | 46 | 43 | 33 | 9 | 15 | -1.0 | -0.5 | 9 | 0.9:38% 0.95:24% 0.98:14% 1.0:9% |
| stac_single | 1.0 | other | 32 | 22 | 50 | 16 | 12 | +3.0 | +1.5 | 9 | 0.9:38% 0.95:24% 0.98:14% 1.0:9% |
| stac_single | 1.0 | ALL_FAILURES | 602 | 28 | 36 | 25 | 12 | +2.0 | +1.0 | 9 | 0.9:38% 0.95:24% 0.98:14% 1.0:9% |
| neg_acm_exec | 1.0 | grasp_fail | 351 | 10 | 8 | 17 | 65 | +5.0 | +2.5 | 7 | 0.9:31% 0.95:20% 0.98:12% 1.0:7% |
| neg_acm_exec | 1.0 | misplace | 119 | 12 | 39 | 21 | 29 | +3.0 | +1.5 | 7 | 0.9:31% 0.95:20% 0.98:12% 1.0:7% |
| neg_acm_exec | 1.0 | lost_object | 54 | 15 | 17 | 17 | 52 | +3.0 | +1.5 | 7 | 0.9:31% 0.95:20% 0.98:12% 1.0:7% |
| neg_acm_exec | 1.0 | wrong_object | 46 | 13 | 7 | 9 | 72 | +0.0 | +0.0 | 7 | 0.9:31% 0.95:20% 0.98:12% 1.0:7% |
| neg_acm_exec | 1.0 | other | 32 | 16 | 9 | 16 | 59 | +2.0 | +1.0 | 7 | 0.9:31% 0.95:20% 0.98:12% 1.0:7% |
| neg_acm_exec | 1.0 | ALL_FAILURES | 602 | 11 | 15 | 17 | 57 | +4.0 | +2.0 | 7 | 0.9:31% 0.95:20% 0.98:12% 1.0:7% |
| samp_var | 1.0 | grasp_fail | 351 | 15 | 28 | 20 | 38 | +2.0 | +1.0 | 6 | 0.9:32% 0.95:21% 0.98:12% 1.0:6% |
| samp_var | 1.0 | misplace | 119 | 13 | 22 | 22 | 44 | +4.0 | +2.0 | 6 | 0.9:32% 0.95:21% 0.98:12% 1.0:6% |
| samp_var | 1.0 | lost_object | 54 | 9 | 9 | 19 | 63 | +5.5 | +2.8 | 6 | 0.9:32% 0.95:21% 0.98:12% 1.0:6% |
| samp_var | 1.0 | wrong_object | 46 | 24 | 22 | 13 | 41 | +2.0 | +1.0 | 6 | 0.9:32% 0.95:21% 0.98:12% 1.0:6% |
| samp_var | 1.0 | other | 32 | 3 | 34 | 16 | 47 | +4.0 | +2.0 | 6 | 0.9:32% 0.95:21% 0.98:12% 1.0:6% |
| samp_var | 1.0 | ALL_FAILURES | 602 | 14 | 25 | 20 | 42 | +3.0 | +1.5 | 6 | 0.9:32% 0.95:21% 0.98:12% 1.0:6% |
| samp_var_cum | 1.0 | grasp_fail | 351 | 16 | 34 | 42 | 8 | +5.0 | +2.5 | 9 | 0.9:37% 0.95:24% 0.98:15% 1.0:9% |
| samp_var_cum | 1.0 | misplace | 119 | 17 | 28 | 35 | 20 | +5.0 | +2.5 | 9 | 0.9:37% 0.95:24% 0.98:15% 1.0:9% |
| samp_var_cum | 1.0 | lost_object | 54 | 20 | 15 | 39 | 26 | +6.5 | +3.2 | 9 | 0.9:37% 0.95:24% 0.98:15% 1.0:9% |
| samp_var_cum | 1.0 | wrong_object | 46 | 26 | 26 | 46 | 2 | +5.0 | +2.5 | 9 | 0.9:37% 0.95:24% 0.98:15% 1.0:9% |
| samp_var_cum | 1.0 | other | 32 | 9 | 25 | 50 | 16 | +9.0 | +4.5 | 9 | 0.9:37% 0.95:24% 0.98:15% 1.0:9% |
| samp_var_cum | 1.0 | ALL_FAILURES | 602 | 17 | 30 | 41 | 12 | +5.0 | +2.5 | 9 | 0.9:37% 0.95:24% 0.98:15% 1.0:9% |
| stac_multi | 1.0 | grasp_fail | 351 | 26 | 45 | 24 | 4 | +1.0 | +0.5 | 9 | 0.9:38% 0.95:25% 0.98:15% 1.0:9% |
| stac_multi | 1.0 | misplace | 119 | 25 | 15 | 38 | 22 | +5.0 | +2.5 | 9 | 0.9:38% 0.95:25% 0.98:15% 1.0:9% |
| stac_multi | 1.0 | lost_object | 54 | 15 | 30 | 20 | 35 | +3.0 | +1.5 | 9 | 0.9:38% 0.95:25% 0.98:15% 1.0:9% |
| stac_multi | 1.0 | wrong_object | 46 | 43 | 33 | 9 | 15 | -1.0 | -0.5 | 9 | 0.9:38% 0.95:25% 0.98:15% 1.0:9% |
| stac_multi | 1.0 | other | 32 | 22 | 50 | 16 | 12 | +3.0 | +1.5 | 9 | 0.9:38% 0.95:25% 0.98:15% 1.0:9% |
| stac_multi | 1.0 | ALL_FAILURES | 602 | 26 | 37 | 25 | 12 | +2.0 | +1.0 | 9 | 0.9:38% 0.95:25% 0.98:15% 1.0:9% |
| stac_energy | 1.0 | grasp_fail | 351 | 25 | 39 | 34 | 3 | +2.0 | +1.0 | 8 | 0.9:37% 0.95:25% 0.98:15% 1.0:8% |
| stac_energy | 1.0 | misplace | 119 | 23 | 12 | 48 | 18 | +7.0 | +3.5 | 8 | 0.9:37% 0.95:25% 0.98:15% 1.0:8% |
| stac_energy | 1.0 | lost_object | 54 | 17 | 28 | 28 | 28 | +4.0 | +2.0 | 8 | 0.9:37% 0.95:25% 0.98:15% 1.0:8% |
| stac_energy | 1.0 | wrong_object | 46 | 37 | 28 | 17 | 17 | +1.5 | +0.8 | 8 | 0.9:37% 0.95:25% 0.98:15% 1.0:8% |
| stac_energy | 1.0 | other | 32 | 25 | 53 | 12 | 9 | +3.0 | +1.5 | 8 | 0.9:37% 0.95:25% 0.98:15% 1.0:8% |
| stac_energy | 1.0 | ALL_FAILURES | 602 | 25 | 33 | 34 | 9 | +3.0 | +1.5 | 8 | 0.9:37% 0.95:25% 0.98:15% 1.0:8% |
| instr_gap | 1.0 | grasp_fail | 351 | 24 | 24 | 22 | 30 | +1.0 | +0.5 | 8 | 0.9:36% 0.95:23% 0.98:14% 1.0:8% |
| instr_gap | 1.0 | misplace | 119 | 21 | 13 | 15 | 50 | +3.0 | +1.5 | 8 | 0.9:36% 0.95:23% 0.98:14% 1.0:8% |
| instr_gap | 1.0 | lost_object | 54 | 22 | 13 | 24 | 41 | +2.0 | +1.0 | 8 | 0.9:36% 0.95:23% 0.98:14% 1.0:8% |
| instr_gap | 1.0 | wrong_object | 46 | 28 | 33 | 28 | 11 | +1.0 | +0.5 | 8 | 0.9:36% 0.95:23% 0.98:14% 1.0:8% |
| instr_gap | 1.0 | other | 32 | 0 | 38 | 16 | 47 | +4.0 | +2.0 | 8 | 0.9:36% 0.95:23% 0.98:14% 1.0:8% |
| instr_gap | 1.0 | ALL_FAILURES | 602 | 22 | 22 | 21 | 34 | +2.0 | +1.0 | 8 | 0.9:36% 0.95:23% 0.98:14% 1.0:8% |
| neg_instr_gap | 1.0 | grasp_fail | 351 | 9 | 2 | 13 | 75 | +7.0 | +3.5 | 11 | 0.9:44% 0.95:30% 0.98:19% 1.0:11% |
| neg_instr_gap | 1.0 | misplace | 119 | 8 | 49 | 11 | 33 | +1.0 | +0.5 | 11 | 0.9:44% 0.95:30% 0.98:19% 1.0:11% |
| neg_instr_gap | 1.0 | lost_object | 54 | 9 | 26 | 19 | 46 | +4.0 | +2.0 | 11 | 0.9:44% 0.95:30% 0.98:19% 1.0:11% |
| neg_instr_gap | 1.0 | wrong_object | 46 | 11 | 13 | 17 | 59 | +1.0 | +0.5 | 11 | 0.9:44% 0.95:30% 0.98:19% 1.0:11% |
| neg_instr_gap | 1.0 | other | 32 | 6 | 3 | 38 | 53 | +12.0 | +6.0 | 11 | 0.9:44% 0.95:30% 0.98:19% 1.0:11% |
| neg_instr_gap | 1.0 | ALL_FAILURES | 602 | 9 | 14 | 15 | 62 | +2.0 | +1.0 | 11 | 0.9:44% 0.95:30% 0.98:19% 1.0:11% |
| step_index | 0.9 | grasp_fail | 351 | 4 | 8 | 88 | 0 | +10.0 | +5.0 | 5 | 0.9:5% 0.95:5% 0.98:5% 1.0:5% |
| step_index | 0.9 | misplace | 119 | 16 | 50 | 34 | 0 | +3.0 | +1.5 | 5 | 0.9:5% 0.95:5% 0.98:5% 1.0:5% |
| step_index | 0.9 | lost_object | 54 | 11 | 17 | 72 | 0 | +10.5 | +5.2 | 5 | 0.9:5% 0.95:5% 0.98:5% 1.0:5% |
| step_index | 0.9 | wrong_object | 46 | 9 | 11 | 80 | 0 | +11.0 | +5.5 | 5 | 0.9:5% 0.95:5% 0.98:5% 1.0:5% |
| step_index | 0.9 | other | 32 | 9 | 6 | 84 | 0 | +11.0 | +5.5 | 5 | 0.9:5% 0.95:5% 0.98:5% 1.0:5% |
| step_index | 0.9 | ALL_FAILURES | 602 | 7 | 17 | 75 | 0 | +10.0 | +5.0 | 5 | 0.9:5% 0.95:5% 0.98:5% 1.0:5% |


## T1 label checks (labeller v3, all finished episodes)

### Predicate verification (replayed logged states vs logged `cond`)

| suite | outcome | episodes | eps with mismatch | mismatch steps | eps: all mismatches within the 5 steps up to and incl. the logged success step | eps: mismatch elsewhere | predicate eval errors | mean touch agreement |
|---|---|---|---|---|---|---|---|---|
| libero_10 | success | 688 | 33 | 33 | 33 | 0 | 0 | 0.9985 |
| libero_10 | failure | 312 | 1 | 1 | 0 | 1 | 0 | 0.9978 |
| libero_spatial | success | 786 | 318 | 359 | 316 | 2 | 0 | 0.9992 |
| libero_spatial | failure | 214 | 0 | 0 | 0 | 0 | 0 | 0.9982 |
| libero_goal | success | 874 | 138 | 167 | 133 | 5 | 0 | 0.9992 |
| libero_goal | failure | 126 | 2 | 3 | 0 | 2 | 0 | 0.9990 |
| libero_object | success | 930 | 35 | 35 | 35 | 0 | 0 | 0.9996 |
| libero_object | failure | 70 | 0 | 0 | 0 | 0 | 0 | 0.9992 |


A mismatch at the success boundary = the replayed (mj_forward) state satisfies the goal one or two steps before the env reported it, or not yet at the final logged step (contacts evaluated after vs during the step); it does not affect failure labels (failures: 0 mismatching steps).


### Share of `other` (unlabelled) and of failures without a physical event

| suite | failures | raw other | % | no_event | % | t_fail deadline-based | other sub-types |
|---|---|---|---|---|---|---|---|
| libero_10 | 312 | 6 | 1.9 | 66 | 21.2 | 196 | ('other', 'lifted_but_unclassified') 3; ('other', 'subject_never_touched') 3 |
| libero_spatial | 214 | 0 | 0.0 | 11 | 5.1 | 100 |  |
| libero_goal | 126 | 0 | 0.0 | 37 | 29.4 | 77 |  |
| libero_object | 70 | 0 | 0.0 | 6 | 8.6 | 59 |  |
| ALL | 722 | 6 | 0.8 | 120 | 16.6 | 432 | ('other', 'lifted_but_unclassified') 3; ('other', 'subject_never_touched') 3 |


### Goal predicates that already hold at t = 0

| suite | task | predicate | eps where it holds at t=0 |
|---|---|---|---|
| libero_10 | KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | P3: turnon flat_stove_1 | 100/100 |


A predicate that holds at t = 0 counts as satisfied when it still holds at the end (it is never the focus predicate unless undone); no task has ALL its predicates true at t = 0.


### Articulated-object tasks (explicit articulated predicates or implicit containers)

| suite | task | articulated predicates | implicit container | eps | succ | failure types (sub) | successes: joint progress to threshold at end min/med/max |
|---|---|---|---|---|---|---|---|
| libero_goal | open_the_middle_drawer_of_the_cabinet | open wooden_cabinet_1_middle_region | - | 100 | 96 | articulation_fail/partial_motion 1; articulation_fail/touched_no_motion 1; no_engage 2 | 1.00 / 1.03 / 1.06 |
| libero_goal | open_the_top_drawer_and_put_the_bowl_inside | - | P1 target container open at start in 0/100 | 100 | 78 | articulation_fail/implicit_open_no_part_contact 4; articulation_fail/implicit_open_partial 8; carry_no_place 2; grasp_fail/slip 2; lost_object 2; no_engage 2; slow/carrying_at_end 1; wrong_object/first_lift 1 | - |
| libero_goal | turn_on_the_stove | turnon flat_stove_1 | - | 100 | 96 | articulation_fail/partial_motion 1; articulation_fail/touched_no_motion 3 | 1.00 / 1.04 / 1.07 |
| libero_10 | KITCHEN_SCENE3_turn_on_the_stove_and_put_the_moka_pot_on_it | turnon flat_stove_1 | - | 100 | 93 | grasp_fail/failed_attempt 6; undone 1 | 2.00 / 2.74 / 3.23 |
| libero_10 | KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_th | close white_cabinet_1_bottom_region | P2 target container open at start in 100/100 | 100 | 95 | articulation_fail/partial_motion 5 | 1.00 / 1.01 / 1.01 |
| libero_10 | KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave | close microwave_1 | - | 100 | 74 | articulation_fail/partial_motion 2; grasp_fail/failed_attempt 5; grasp_fail/slip 6; lost_object 9; misplace/far 2; other/lifted_but_unclassified 1; undone 1 | 1.00 / 1.01 / 1.02 |
| libero_10 | KITCHEN_SCENE8_put_both_moka_pots_on_the_stove | turnon flat_stove_1 | - | 100 | 49 | carry_no_place 3; grasp_fail/failed_attempt 15; grasp_fail/no_attempt 22; grasp_fail/slip 1; lost_object 1; misplace/far 2; slow/carrying_at_end 3; slow/subject_never_touched 3; undone 1 | 0.00 / 0.00 / 0.00 |


### v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type)

62 of 722 failures change type: lost_object -> grasp_fail: 28, wrong_object -> fixture_collision: 14, misplace -> grasp_fail: 11, lost_object -> misplace: 6, lost_object -> carry_no_place: 3

| v2 \ v3 | articulation_fail | carry_no_place | fixture_collision | grasp_fail | lost_object | misplace | no_engage | other | slow | stall | undone | wrong_object | total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| articulation_fail | 25 |  |  |  |  |  |  |  |  |  |  |  | 25 |
| carry_no_place |  | 22 |  |  |  |  |  |  |  |  |  |  | 22 |
| grasp_fail |  |  |  | 345 |  |  |  |  |  |  |  |  | 345 |
| lost_object |  | 3 |  | 28 | 54 | 6 |  |  |  |  |  |  | 91 |
| misplace |  |  |  | 11 |  | 116 |  |  |  |  |  |  | 127 |
| no_engage |  |  |  |  |  |  | 11 |  |  |  |  |  | 11 |
| other |  |  |  |  |  |  |  | 6 |  |  |  |  | 6 |
| slow |  |  |  |  |  |  |  |  | 17 |  |  |  | 17 |
| stall |  |  |  |  |  |  |  |  |  | 10 |  |  | 10 |
| undone |  |  |  |  |  |  |  |  |  |  | 8 |  | 8 |
| wrong_object |  |  | 14 |  |  |  |  |  |  |  |  | 46 | 60 |


Per suite: libero_10: lost_object -> grasp_fail 10; libero_10: lost_object -> misplace 2; libero_10: misplace -> grasp_fail 9; libero_goal: lost_object -> carry_no_place 2; libero_goal: lost_object -> grasp_fail 6; libero_goal: lost_object -> misplace 2; libero_goal: misplace -> grasp_fail 1; libero_object: lost_object -> grasp_fail 4; libero_spatial: lost_object -> carry_no_place 1; libero_spatial: lost_object -> grasp_fail 8; libero_spatial: lost_object -> misplace 2; libero_spatial: misplace -> grasp_fail 1; libero_spatial: wrong_object -> fixture_collision 14


v3 rules: fixture_collision = the non-goal fixture the robot engaged (no goal contact) supports / contains the goal object at t = 0 (subject-fixture contact on the first logged state); wrong_object keeps unrelated fixtures and other movable objects. grasp_fail/slip = all releases of the focus object away from the target follow a carry of < 10 steps or end < 5 cm (xy) from the lift-off point.


### v1 -> v3 label changes on the same episodes

131 of 722 failures changed type (591 unchanged): lost_object -> misplace: 41, lost_object -> grasp_fail: 29, no_engage -> fixture_collision: 14, misplace -> grasp_fail: 10, misplace -> stall: 9, misplace -> carry_no_place: 7, lost_object -> carry_no_place: 5, no_engage -> articulation_fail: 5, carry_no_place -> articulation_fail: 2, grasp_fail -> articulation_fail: 2, no_engage -> wrong_object: 2, other -> misplace: 1, misplace -> slow: 1, lost_object -> articulation_fail: 1, misplace -> articulation_fail: 1, slow -> articulation_fail: 1


Per suite: libero_10: lost_object -> grasp_fail 10; libero_10: lost_object -> misplace 5; libero_10: misplace -> carry_no_place 7; libero_10: misplace -> grasp_fail 9; libero_10: misplace -> stall 9; libero_10: other -> misplace 1; libero_goal: carry_no_place -> articulation_fail 2; libero_goal: grasp_fail -> articulation_fail 2; libero_goal: lost_object -> articulation_fail 1; libero_goal: lost_object -> carry_no_place 2; libero_goal: lost_object -> grasp_fail 6; libero_goal: lost_object -> misplace 2; libero_goal: misplace -> articulation_fail 1; libero_goal: misplace -> grasp_fail 1; libero_goal: no_engage -> articulation_fail 5; libero_goal: no_engage -> wrong_object 2; libero_goal: slow -> articulation_fail 1; libero_object: lost_object -> grasp_fail 4; libero_spatial: lost_object -> carry_no_place 3; libero_spatial: lost_object -> grasp_fail 9; libero_spatial: lost_object -> misplace 34; libero_spatial: misplace -> slow 1; libero_spatial: no_engage -> fixture_collision 14


### misplace distances and grasp attempts

misplace: 122 failures, final xy distance subject -> target reference q10/q25/median/q75/q90 = 3.1 / 3.4 / 4.0 / 5.5 / 10.1 cm; near_miss (< 5 cm) 80, by suite libero_10 32/42, libero_spatial 43/54, libero_goal 5/26, libero_object 0/0.


Failed grasp attempts (close-command run within R_near of a subject or touching it, no carry started): 9.9 % of successes have >= 1 (recovered misses); grasp_fail episodes: median 2 failed attempts on the focus subject; 33 grasp_fail without any attempt near the object (no_event; touched / pushed with an open gripper). grasp_fail/slip (v3): 39 (carry < 10 steps: 22, released < 5 cm from the lift-off point: 39; release kind dropped 28, set_down 11). R_near per subject = 1.2 x the largest eef-object distance at the start of a successful close in successes, clipped to [5, 15] cm (task_stats_v2.json).


### Stall threshold check (`ends_in_stall`)

Flag: 10-step centred moving mean of the eef speed < 1 mm/step (STALL_V) for a run of >= 100 steps (STALL_END) that reaches the last step. Distributions q10/q25/median/q75/q90 (successes: their last 100 steps end at success).


| episodes | n | flagged | mean smoothed speed last 100 steps (mm/step) | net eef displacement last 100 steps (cm) | final low-speed run (steps) | longest low-speed run anywhere (steps) |
|---|---|---|---|---|---|---|
| failures | 722 | 97 | 0.34 / 1.04 / 2.83 / 5.38 / 6.41 | 1.0 / 3.3 / 7.5 / 13.0 / 20.5 | 0 / 0 / 0 / 20 / 141 | 0 / 1 / 17 / 87 / 181 |
| successes | 3278 | 3 | 5.56 / 7.09 / 8.43 / 9.14 / 9.84 | 15.3 / 27.4 / 36.2 / 43.5 / 51.1 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 1 / 3 / 11 |


Failures, histogram of log10(mean smoothed speed over the last 100 steps, m/step), bins of 0.25 from -5: 0 7 7 7 16 29 41 70 89 114 187 154 1 (the 1 mm/step threshold is log10 = -3).
Flagged failures: net displacement over the last 100 steps 0.1 / 0.3 / 0.7 / 1.8 / 3.4 cm. Unflagged failures with net displacement < 1 cm over the last 100 steps (arm jitters in place at 0.09 / 0.81 / 5.63 mm/step min/med/max): 18 (articulation_fail, articulation_fail, carry_no_place, carry_no_place, grasp_fail, grasp_fail, grasp_fail, grasp_fail, grasp_fail, grasp_fail, grasp_fail, grasp_fail, grasp_fail, grasp_fail, grasp_fail, misplace, undone, undone).
Successes: longest low-speed run anywhere median 1, q90 11, max 189 steps; 3 success(es) flagged.
