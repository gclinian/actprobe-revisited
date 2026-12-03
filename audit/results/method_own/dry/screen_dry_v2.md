PARTIAL DATA — 4032 of 6000 keys

# Own-rollout screening leaderboard ([exp-E3]; source results/method_own/dry/screen_dry_v2.tsv; latest row per variant)

Development data only (locked folds never read). d = difference to STAC-Single on the same episodes, interval = paired task bootstrap (run25: also scenes within task) / scene bootstrap (matched pairs). dec10 = failing-attempt time saved at a 10 % lost-success budget (rule gate + timer + alarm), lost10 = realised lost successes; compare decision values only at matched realised loss. Frontier (rule DR-M5): failing time saved against realised loss traced by budgets 1-15 %, mean difference over realised loss 3-12 % (and at 10 %), task bootstrap of the whole procedure. Rows without a frontier value were run before the frontier was added. Matched pairs are 'not defined' for the twin-scene rows (a scene-level score compared inside its own scene).

## Methods and references

| variant | dir. | status | commit | CPU s | seen run25 | d [task] [scene] | seen run50 | unseen run25 | d [task] | seen frontier d vs gate+timer+STAC, 3-12 % [task] | at 10 % | unseen frontier d [task] | seen dec10 fixed budget (lost10) | d dec10 [task] | unseen dec10 (lost10) | far sd | matched pairs q.25 | d [scene] | within-between |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all_stack | D13 | ok | 97d8669 | 418.2 | 69.0 | +1.4 [-1.6, +4.0] [-1.6, +4.5] | 84.4 | 71.1 | +3.0 [+0.0, +7.4] | +2.0 [+0.4, +4.3] | +2.3 | +0.9 [-0.6, +9.1] | 53.1 (9.0) | +2.1 [+0.9, +3.3] | 55.9 (17.2) | 13.4 | 61.0 | +2.0 [-1.8, +5.6] | -10.7 |
| stack2_own | D13 | ok | 97d8669 | 105.6 | 68.8 | +1.2 [-2.0, +3.5] [-3.2, +5.9] | 80.0 | 71.6 | +3.5 [+0.8, +6.6] | +1.3 [-1.6, +3.5] | +3.5 | +0.8 [-5.3, +5.2] | 52.5 (8.7) | +1.5 [+0.8, +2.3] | 55.8 (18.9) | 14.3 | 60.0 | +1.0 [-3.4, +5.5] | -9.8 |

## PRIVILEGED rows (upper bounds; not methods)

| variant | dir. | status | commit | CPU s | seen run25 | d [task] [scene] | seen run50 | unseen run25 | d [task] | seen frontier d vs gate+timer+STAC, 3-12 % [task] | at 10 % | unseen frontier d [task] | seen dec10 fixed budget (lost10) | d dec10 [task] | unseen dec10 (lost10) | far sd | matched pairs q.25 | d [scene] | within-between |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

