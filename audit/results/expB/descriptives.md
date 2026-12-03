# Exp B1 descriptives (pi0.5 LIBERO / LIBERO-CF logs of the sibling run)

Episodes: 1274; policy calls: 40570. Source: sibling `data/main/*/episodes.jsonl` (+npz), labels from a verbatim copy of `src/vlafd/features.py::label_episode` (`scripts/expB_sibling_features.py`).

Replan check: call_t[k+1]-call_t[k] == 5 for every consecutive call pair of every episode (0 exceptions). Rows of `chunks`: row 0 = requested instruction (executed; verified `tasks[0]` == requested instruction in all episodes), row 1 = empty instruction, rows 2..n_shared-1 = alternative instructions (verified == candidates[1:]), remaining rows = 4 extra noise samples of the requested instruction (S/src/vlafd/policy.py docstring). Chunks are the policy's NORMALIZED actions (row 0 is unnormalized by the post-processor before execution), so TCE/ACM here are in normalized action units. The last call of an episode executes 1-5 steps before termination; acm_exec still uses C_k[:5] (repo convention: actions[:replan_steps]).

## Counts by suite x kind x outcome

| suite | kind | n | success | wrong_task | other_fail | success % | wrong_task % | other_fail % | n tasks |
|---|---|---|---|---|---|---|---|---|---|
| object | cf | 300 | 10 | 279 | 11 | 3.3 | 93.0 | 3.7 | 10 |
| spatial | cf | 225 | 44 | 168 | 13 | 19.6 | 74.7 | 5.8 | 15 |
| long | cf | 108 | 47 | 45 | 16 | 43.5 | 41.7 | 14.8 | 9 |
| object | nominal | 200 | 198 | 0 | 2 | 99.0 | 0.0 | 1.0 | 10 |
| spatial | nominal | 150 | 144 | 5 | 1 | 96.0 | 3.3 | 0.7 | 10 |
| long | nominal | 81 | 76 | 1 | 4 | 93.8 | 1.2 | 4.9 | 9 |
| goal | nominal | 90 | 85 | 2 | 3 | 94.4 | 2.2 | 3.3 | 10 |
| object | para | 60 | 60 | 0 | 0 | 100.0 | 0.0 | 0.0 | 20 |
| spatial | para | 60 | 55 | 2 | 3 | 91.7 | 3.3 | 5.0 | 20 |
| **all** | **cf** | 633 | 101 | 492 | 40 | 16.0 | 77.7 | 6.3 | 34 |
| **all** | **nominal** | 521 | 503 | 8 | 10 | 96.5 | 1.5 | 1.9 | 39 |
| **all** | **para** | 120 | 115 | 2 | 3 | 95.8 | 1.7 | 2.5 | 40 |
| **all** | **all** | 1274 | 719 | 502 | 53 | 56.4 | 39.4 | 4.2 | 113 |

### Check against the sibling REPORT.md label table

| set | n (ref) | n (ours) | success % ref | ours | wrong_task % ref | ours | match |
|---|---|---|---|---|---|---|---|
| cf object | 300 | 300 | 3.3 | 3.3 | 93.0 | 93.0 | yes |
| cf spatial | 225 | 225 | 19.6 | 19.6 | 74.7 | 74.7 | yes |
| cf long | 108 | 108 | 43.5 | 43.5 | 41.7 | 41.7 | yes |
| nominal object | 200 | 200 | 99.0 | 99.0 | - | 0.0 | yes |
| nominal spatial | 150 | 150 | 96.0 | 96.0 | - | 3.3 | yes |
| nominal long | 81 | 81 | 93.8 | 93.8 | - | 1.2 | yes |
| nominal goal | 90 | 90 | 94.4 | 94.4 | - | 2.2 | yes |
| para (object+spatial) | 120 | 120 | 95.8 | 95.8 | - | 1.7 | yes |

## n_calls (policy calls per episode) by kind x outcome: min / median / max (n)

| kind | success | wrong_task | other_fail |
|---|---|---|---|
| cf | 16 / 24 / 86 (n=101) | 14 / 30 / 100 (n=492) | 44 / 56 / 100 (n=40) |
| nominal | 14 / 25 / 72 (n=503) | 44 / 44 / 100 (n=8) | 44 / 60 / 100 (n=10) |
| para | 15 / 25 / 37 (n=115) | 44 / 44 / 44 (n=2) | 44 / 44 / 44 (n=3) |
| all | 14 / 25 / 86 (n=719) | 14 / 30 / 100 (n=502) | 44 / 56 / 100 (n=53) |

By suite x kind x outcome (min / median / max):

| suite | kind | max_steps -> max calls | success | wrong_task | other_fail |
|---|---|---|---|---|---|
| object | cf | 280 -> 56 | 28 / 36.5 / 46 (n=10) | 22 / 31 / 56 (n=279) | 56 / 56 / 56 (n=11) |
| spatial | cf | 220 -> 44 | 16 / 21 / 33 (n=44) | 14 / 21 / 44 (n=168) | 44 / 44 / 44 (n=13) |
| long | cf | 500 -> 100 | 18 / 46 / 86 (n=47) | 32 / 46 / 100 (n=45) | 100 / 100 / 100 (n=16) |
| object | nominal | 280 -> 56 | 23 / 28 / 52 (n=198) | - | 56 / 56 / 56 (n=2) |
| spatial | nominal | 220 -> 44 | 15 / 21 / 30 (n=144) | 44 / 44 / 44 (n=5) | 44 / 44 / 44 (n=1) |
| long | nominal | 500 -> 100 | 15 / 44 / 72 (n=76) | 100 / 100 / 100 (n=1) | 100 / 100 / 100 (n=4) |
| goal | nominal | 300 -> 60 | 14 / 18 / 39 (n=85) | 60 / 60 / 60 (n=2) | 60 / 60 / 60 (n=3) |
| object | para | 280 -> 56 | 23 / 27 / 37 (n=60) | - | - |
| spatial | para | 220 -> 44 | 15 / 21 / 34 (n=55) | 44 / 44 / 44 (n=2) | 44 / 44 / 44 (n=3) |

## How episodes end

Rollout loop (S/src/vlafd/rollout.py, `run_episode`):

```python
    req_set = set(req["goal"])
    term_alts = [i for i, c in enumerate(cands) if i > 0 and not set(c["goal"]).issubset(req_set)]
    ...
    end_reason = "max_steps"
    while t < spec["max_steps"]:
        ...
        t += 1
        if cond[0]:
            end_reason = "requested_goal"
            break
        if any(cond[i] for i in term_alts):
            end_reason = "alt_goal"
            break
```

So an episode stops early when the requested goal holds (success) OR when an alternative task's goal holds (unless that goal is a subset of the requested goal); otherwise it runs to `max_steps` (object 280, spatial 220, long 500, goal 300 env steps after 10 settle steps; S/src/vlafd/specs.py MAX_STEPS).

| kind | outcome | n | requested_goal | alt_goal | max_steps |
|---|---|---|---|---|---|
| cf | success | 101 | 101 | 0 | 0 |
| cf | wrong_task | 492 | 0 | 392 | 100 |
| cf | other_fail | 40 | 0 | 0 | 40 |
| nominal | success | 503 | 503 | 0 | 0 |
| nominal | wrong_task | 8 | 0 | 0 | 8 |
| nominal | other_fail | 10 | 0 | 0 | 10 |
| para | success | 115 | 115 | 0 | 0 |
| para | wrong_task | 2 | 0 | 0 | 2 |
| para | other_fail | 3 | 0 | 0 | 3 |

Wrong-task episodes: 392/502 end early at an alternative goal; 110 run to max_steps (wrong object engaged but no alt goal reached, or alt goal held only transiently / was a subset goal). Wrong-task with alt_goal flag (an alt goal held at some step): 392.

Consequence: episode LENGTH differs systematically by outcome (successes and alt-goal wrong-task episodes stop early, other_fail mostly time out), so any window that depends on episode length (e.g. taskmax_q25 clipped to the episode) can be informative about the outcome by itself; fixed-K windows on the at-risk set avoid this.

## Tasks per kind and tasks with both outcomes

`task` = sibling spec task id (cf_<suite>/<nn>, nom_<suite>/<name>, para_<suite>/<name>#p<j>); each task has one requested instruction.

| kind | distinct tasks | distinct instructions | tasks with >=3 success AND >=3 wrong_task | >=3 success AND >=3 other_fail | >=3 success AND >=3 any-failure | tasks with >=1 success and >=1 wrong_task | >=1 success and >=1 other_fail |
|---|---|---|---|---|---|---|---|
| cf | 34 | 25 | 2 | 2 | 3 | 10 | 6 |
| nominal | 39 | 36 | 1 | 0 | 1 | 4 | 9 |
| para | 40 | 40 | 0 | 0 | 0 | 2 | 3 |
| all | 113 | 87 | 3 | 2 | 4 | 16 | 18 |

Per-task outcome counts (tasks with at least one failure):

| task | n | success | wrong_task | other_fail |
|---|---|---|---|---|
| cf_long/01 | 12 | 0 | 11 | 1 |
| cf_long/02 | 12 | 0 | 12 | 0 |
| cf_long/05 | 12 | 0 | 12 | 0 |
| cf_long/06 | 12 | 1 | 9 | 2 |
| cf_long/07 | 12 | 0 | 1 | 11 |
| cf_long/08 | 12 | 10 | 0 | 2 |
| cf_object/01 | 30 | 1 | 28 | 1 |
| cf_object/02 | 30 | 0 | 30 | 0 |
| cf_object/03 | 30 | 0 | 30 | 0 |
| cf_object/04 | 30 | 0 | 27 | 3 |
| cf_object/05 | 30 | 0 | 30 | 0 |
| cf_object/06 | 30 | 0 | 30 | 0 |
| cf_object/07 | 30 | 0 | 26 | 4 |
| cf_object/08 | 30 | 0 | 28 | 2 |
| cf_object/09 | 30 | 9 | 20 | 1 |
| cf_object/10 | 30 | 0 | 30 | 0 |
| cf_spatial/01 | 15 | 5 | 7 | 3 |
| cf_spatial/02 | 15 | 0 | 15 | 0 |
| cf_spatial/03 | 15 | 1 | 14 | 0 |
| cf_spatial/04 | 15 | 2 | 13 | 0 |
| cf_spatial/05 | 15 | 0 | 15 | 0 |
| cf_spatial/06 | 15 | 0 | 13 | 2 |
| cf_spatial/07 | 15 | 14 | 1 | 0 |
| cf_spatial/08 | 15 | 0 | 15 | 0 |
| cf_spatial/09 | 15 | 8 | 1 | 6 |
| cf_spatial/10 | 15 | 1 | 14 | 0 |
| cf_spatial/11 | 15 | 0 | 14 | 1 |
| cf_spatial/12 | 15 | 0 | 15 | 0 |
| cf_spatial/13 | 15 | 13 | 2 | 0 |
| cf_spatial/14 | 15 | 0 | 14 | 1 |
| cf_spatial/15 | 15 | 0 | 15 | 0 |
| nom_goal/open_the_middle_drawer_of_the_cabinet | 9 | 8 | 1 | 0 |
| nom_goal/open_the_top_drawer_and_put_the_bowl_inside | 9 | 7 | 1 | 1 |
| nom_goal/put_the_cream_cheese_in_the_bowl | 9 | 8 | 0 | 1 |
| nom_goal/put_the_wine_bottle_on_top_of_the_cabinet | 9 | 8 | 0 | 1 |
| nom_long/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_it | 9 | 8 | 0 | 1 |
| nom_long/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudding_to_the_right_of_the_plate | 9 | 7 | 1 | 1 |
| nom_long/open_the_top_drawer_and_put_the_bowl_inside | 9 | 8 | 0 | 1 |
| nom_long/put_the_wine_bottle_on_top_of_the_cabinet | 9 | 8 | 0 | 1 |
| nom_object/pick_up_the_bbq_sauce_and_place_it_in_the_basket | 20 | 18 | 0 | 2 |
| nom_spatial/pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_plate | 15 | 9 | 5 | 1 |
| para_spatial/pick_up_the_black_bowl_from_table_center_and_place_it_on_the_plate#p1 | 3 | 2 | 1 | 0 |
| para_spatial/pick_up_the_black_bowl_in_the_top_drawer_of_the_wooden_cabinet_and_place_it_on_the_plate#p1 | 3 | 2 | 0 | 1 |
| para_spatial/pick_up_the_black_bowl_next_to_the_plate_and_place_it_on_the_plate#p0 | 3 | 2 | 0 | 1 |
| para_spatial/pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_plate#p1 | 3 | 1 | 1 | 1 |
