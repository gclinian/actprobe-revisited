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
