# Event-conditioned discrimination: after a first failed grasp attempt, does the score tell eventual failure from recovery?

Built 2026-11-20 23:17 by `scripts/own_event_conditioned.py` (CPU only; `source env.sh; CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 nice -n 10 python scripts/own_event_conditioned.py`, about 1 min). Inputs (read-only): labels_v3.jsonl, task_stats_v3.json, timeline_v3/, types_v2/features.npz (per-call tce), probe per-call outputs of the F-audit all40 SEEN folds (audit/runs/all40/seen_k/<variant>/seed<s>/scores.npz; every episode is a test episode of exactly one fold per seed, so every probe score used here is held out). Nothing was trained or re-fitted. Campaign 1: 4,000 episodes, 722 failures, 40 tasks x 50 initial states x 2 noise seeds. CSV files: `results/own/event_conditioned_*.csv` (one per table; `event_conditioned_population.csv` lists the conditioned rollouts).

## Definitions

* **Failed grasp attempt (label definition)** = labeller v3 (`src/apdata/events.py`, label_core): a close-command run (gripper action > 0, gaps <= 2 steps closed) that starts with the end effector within R_near of a placement subject (R_near = 1.2 x the largest distance of a successful close in the task's successes, clipped to [5, 15] cm) or touches it, and starts no carry of that subject. Recomputed from `timeline_v3/*/grasp_attempts` + `task_stats_v3.json`; it reproduces `n_failed_grasps` of labels_v3 for all 4,000 episodes (check in the script). A close run that is a failed attempt on two subjects counts once. t_first = t_closed of the earliest such run (step at which the fingers stop closing; this is t_event of grasp_fail failures when the first failed attempt is on the focus subject).
* **Post-grasp re-closures excluded (sensitivity definition, added here)**: the label definition also counts a close command issued right after the gripper opens to release an object that is being placed (example: `nom_object/pick_up_the_alphabet_soup_and_place_it_in_the_basket|seed0|init3`, successful grasp run 50-132, 'placed' release at 138, a 'failed attempt' at 140, success at 141). Of the 326 successes with a failed attempt, 69 have their first one in the last 2 calls of the episode. The sensitivity definition drops a failed run on subject s if (a) the same close run starts a carry of any subject (4 episodes have such a run), or (b) a successful grasp of s started earlier and the last release of s before the run was not a slip or drop (re-grasps after a slip / drop are kept). Uses only the past of the run (release kinds look up to 30 steps ahead, as in the labeller).
* **Time zero** c0 = t_first // 10: the policy call whose 10 executed steps contain t_first (call c covers env steps 10c..10c+9; its chunk and every score at c are computed at step 10c, i.e. up to 9 steps before t_first at k = 0). Offset k = call c0 + k. A rollout enters at k only if 0 <= c0 + k < n_calls (still running; failures run to the step limit, successes stop at success). The same rule is applied to successes and failures.
* **AUROC** (x100) = P(score of the eventual failure > score of the eventual success) + 0.5 P(tie, |diff| <= 1e-6) over pairs from the SAME task (pair counts summed over tasks, as T4 of failure_types.md). Both rollouts are taken at their own call c0 + k, i.e. at the same time relative to their own first failed attempt, generally at different absolute calls. **Interval** = 2.5 / 97.5 % percentiles of 2,000 bootstrap draws that resample the 50 initial states of each task with replacement (both noise seeds of an initial state stay together, and a drawn initial state brings all its rollouts, failure and success); the same draws for every cell. Probes: AUROC averaged over the 3 training seeds (point and every bootstrap draw).
* **Scores**: (i) tce(c) = mean squared difference between the overlapping parts of the executed chunks of calls c-1 and c (tce(0) = 0); (i') running max of tce (the score-so-far T4/T6 use for tce); (ii) STAC-Single(c) = sum_{j<=c} tce(j); (iii) increment = sum_{j=c0}^{c0+k} tce(j) (k >= 0 only); (iv) band z(c) = (STAC(c) - mean_ref(c)) / sd_ref(c), ref = same-task successes still running at c without both rollouts of the own initial state, >= 5 references (else undefined; the task with 5 successes is undefined throughout) - the per-call statistic thresholded in Table E (in-sample, task references); (iv') percentile rank of STAC(c) in the same reference set (T5 statistic, leave-own-initial-state-out); (v) the probes' raw per-call outputs (SAFE-MLP's output is cumulative by construction).
* **Pairings**: `task` (main); `task+fold` = also same test fold (probe scores of different folds come from different models; twins share a fold); `pooled` (z and percentile only, which are already standardised per task and call) = failures and successes of all tasks compared with each other.
* **References (no conditioning)**: R1 = all failures vs all successes of the task, both at the SAME absolute call c, with every call c weighted by the number of conditioned rollouts (both outcomes) that sit at c at this offset (so R1 looks at the same calls as the conditioned cell; weights follow the bootstrap); restricted to the tasks of the conditioned cell. R2 = the conditioned failures (at their call c0 + k) vs ALL successes of the task still running at that same absolute call (conditioning on the failure side only). There is no reference for (iii), which needs a time zero.

## A. Base rates

### A1. Failed grasp attempts per suite

| definition | suite | successes | failures | successes with >= 1 | failures with >= 1 | P(failure given >= 1) % | P(failure given none) % |
|---|---|---|---|---|---|---|---|
| failed grasp attempt | libero_10 | 688 | 312 | 97 (14.1 %) | 223 (71.5 %) | 69.7 | 13.1 |
| failed grasp attempt | libero_spatial | 786 | 214 | 21 (2.7 %) | 149 (69.6 %) | 87.6 | 7.8 |
| failed grasp attempt | libero_goal | 874 | 126 | 33 (3.8 %) | 84 (66.7 %) | 71.8 | 4.8 |
| failed grasp attempt | libero_object | 930 | 70 | 175 (18.8 %) | 62 (88.6 %) | 26.2 | 1.0 |
| failed grasp attempt | ALL | 3278 | 722 | 326 (9.9 %) | 518 (71.7 %) | 61.4 | 6.5 |
| failed grasp attempt, post-grasp re-closures excluded | libero_10 | 688 | 312 | 68 (9.9 %) | 205 (65.7 %) | 75.1 | 14.7 |
| failed grasp attempt, post-grasp re-closures excluded | libero_spatial | 786 | 214 | 20 (2.5 %) | 144 (67.3 %) | 87.8 | 8.4 |
| failed grasp attempt, post-grasp re-closures excluded | libero_goal | 874 | 126 | 25 (2.9 %) | 78 (61.9 %) | 75.7 | 5.4 |
| failed grasp attempt, post-grasp re-closures excluded | libero_object | 930 | 70 | 112 (12.0 %) | 59 (84.3 %) | 34.5 | 1.3 |
| failed grasp attempt, post-grasp re-closures excluded | ALL | 3278 | 722 | 225 (6.9 %) | 486 (67.3 %) | 68.4 | 7.2 |


### A2. Number of failed attempts (distinct close runs), all suites

| definition | suite | outcome | n | n_fa=0 | n_fa=1 | n_fa=2 | n_fa=3 | n_fa=4 | n_fa=5+ | mean n_fa given >=1 | median n_fa given >=1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| label definition | ALL | success | 3278 | 2952 | 221 | 65 | 20 | 8 | 12 | 1.64 | 1.0 |
| label definition | ALL | failure | 722 | 204 | 149 | 110 | 79 | 50 | 130 | 3.55 | 2.5 |
| post-grasp re-closures excluded | ALL | success | 3278 | 3053 | 154 | 42 | 17 | 6 | 6 | 1.53 | 1.0 |
| post-grasp re-closures excluded | ALL | failure | 722 | 236 | 147 | 101 | 78 | 47 | 113 | 3.25 | 2.0 |

Per suite: event_conditioned_A_n_attempts.csv.


### A3. Time of the first failed attempt (rollouts with >= 1)

| definition | suite | outcome | n | env step: median [q25, q75] | / task median success length: median [q25, q75] | first attempt in the last 2 calls |
|---|---|---|---|---|---|---|
| label definition | libero_10 | success | 97 | 124 [73, 190] | 0.50 [0.30, 0.77] | 2 |
| label definition | libero_10 | failure | 223 | 189 [83, 219] | 0.75 [0.32, 0.90] | 3 |
| label definition | libero_spatial | success | 21 | 56 [50, 58] | 0.63 [0.38, 0.67] | 1 |
| label definition | libero_spatial | failure | 149 | 52 [49, 63] | 0.31 [0.29, 0.49] | 1 |
| label definition | libero_goal | success | 33 | 56 [45, 92] | 0.63 [0.54, 0.89] | 7 |
| label definition | libero_goal | failure | 84 | 60 [48, 98] | 0.63 [0.53, 0.76] | 2 |
| label definition | libero_object | success | 175 | 69 [63, 132] | 0.54 [0.49, 0.95] | 58 |
| label definition | libero_object | failure | 62 | 69 [59, 72] | 0.50 [0.47, 0.55] | 0 |
| label definition | ALL | success | 326 | 71 [61, 138] | 0.55 [0.47, 0.91] | 68 |
| label definition | ALL | failure | 518 | 69 [55, 176] | 0.52 [0.31, 0.79] | 6 |
| post-grasp re-closures excluded | libero_10 | success | 68 | 89 [69, 195] | 0.33 [0.27, 0.78] | 0 |
| post-grasp re-closures excluded | libero_10 | failure | 205 | 189 [79, 216] | 0.77 [0.30, 0.90] | 3 |
| post-grasp re-closures excluded | libero_spatial | success | 20 | 56 [50, 58] | 0.63 [0.36, 0.65] | 0 |
| post-grasp re-closures excluded | libero_spatial | failure | 144 | 52 [49, 62] | 0.31 [0.28, 0.49] | 1 |
| post-grasp re-closures excluded | libero_goal | success | 25 | 48 [44, 59] | 0.60 [0.52, 0.67] | 0 |
| post-grasp re-closures excluded | libero_goal | failure | 78 | 57 [48, 91] | 0.62 [0.53, 0.71] | 2 |
| post-grasp re-closures excluded | libero_object | success | 112 | 66 [61, 69] | 0.50 [0.47, 0.54] | 0 |
| post-grasp re-closures excluded | libero_object | failure | 59 | 69 [59, 71] | 0.50 [0.46, 0.55] | 0 |
| post-grasp re-closures excluded | ALL | success | 225 | 66 [59, 72] | 0.51 [0.45, 0.60] | 0 |
| post-grasp re-closures excluded | ALL | failure | 486 | 68 [54, 176] | 0.51 [0.31, 0.77] | 6 |


### A4. Other recoverable anomalies (all suites; per suite in event_conditioned_A_base_rates.csv)

From `timeline_v3`: releases of goal subjects with kind (placed / set_down / dropped) and slip flag, non-goal object engagements (two-finger contact, push > 5 cm or lift), non-goal fixture engagements, first contact with each subject. The labels file itself carries t_first_anomaly for failures only; it is recomputed here for successes with the same rule (reproduces labels_v3 for all 722 failures). 'Re-grasped after a slip' cannot be separated from 'slipped' with the label files except through the outcome (every slip in a success that needs the object was followed by a re-grasp).


| anomaly | successes with (of 3278) | failures with (of 722) | P(failure given with) % | P(failure given none) % |
|---|---|---|---|---|
| failed grasp attempt | 326 (9.9 %) | 518 (71.7 %) | 61.4 | 6.5 |
| failed grasp attempt, post-grasp re-closures excluded | 225 (6.9 %) | 486 (67.3 %) | 68.4 | 7.2 |
| slip (release after a carry < 10 steps or < 5 cm) | 16 (0.5 %) | 73 (10.1 %) | 82.0 | 16.6 |
| drop after a transport (release mid-air + fall > 3 cm, not a slip) | 5 (0.2 %) | 55 (7.6 %) | 91.7 | 16.9 |
| slip or drop | 21 (0.6 %) | 120 (16.6 %) | 85.1 | 15.6 |
| wrong-object engagement (non-goal object) | 24 (0.7 %) | 94 (13.0 %) | 79.7 | 16.2 |
| non-goal fixture engagement | 15 (0.5 %) | 68 (9.4 %) | 81.9 | 16.7 |
| wrong object / fixture engaged before any goal-subject contact | 10 (0.3 %) | 61 (8.4 %) | 85.9 | 16.8 |
| first anomaly v3 (slip, drop, wrong object / fixture) | 60 (1.8 %) | 258 (35.7 %) | 81.1 | 12.6 |
| any of the above incl. failed grasp attempt | 378 (11.5 %) | 586 (81.2 %) | 60.8 | 4.5 |


## B. Event-conditioned discrimination (eventual failure vs eventual success, same task)

### B1. Label definition of the failed attempt; task pairing; AUROC x100 [95 % bootstrap interval]

| score | k=-3 | k=-2 | k=-1 | k=+0 | k=+1 | k=+2 | k=+3 | k=+5 | k=+8 |
|---|---|---|---|---|---|---|---|---|---|
| (i) tce, per call | 59.9 [54.0, 65.9] | 56.9 [50.4, 62.7] | 55.6 [49.0, 61.7] | 57.4 [51.7, 62.9] | 60.8 [54.3, 66.8] | 66.1 [59.7, 72.6] | 63.8 [57.1, 71.1] | 76.4 [69.5, 82.5] | 80.9 [75.7, 85.2] |
| (i') tce running max | 55.9 [49.5, 62.5] | 57.5 [51.0, 63.6] | 58.0 [51.3, 64.1] | 63.4 [57.5, 68.8] | 62.8 [55.8, 68.6] | 62.1 [55.5, 68.0] | 60.5 [53.5, 66.9] | 62.8 [55.8, 69.6] | 65.9 [58.9, 72.8] |
| (ii) STAC-Single cumulative | 53.5 [47.2, 60.1] | 54.9 [48.6, 61.3] | 56.1 [49.6, 62.5] | 61.3 [55.2, 66.9] | 64.2 [57.6, 70.3] | 66.7 [60.3, 72.6] | 69.0 [62.3, 75.5] | 74.9 [68.5, 81.1] | 81.7 [75.8, 87.1] |
| (iii) STAC-Single increment since c0 | - | - | - | 57.4 [51.7, 62.9] | 62.3 [55.8, 68.5] | 64.8 [58.5, 70.7] | 66.0 [60.0, 72.1] | 74.7 [68.0, 80.6] | 81.0 [75.0, 86.1] |
| (iv) band z (Table E statistic) | 60.4 [53.9, 66.6] | 61.8 [55.7, 68.2] | 62.2 [55.9, 67.9] | 67.8 [61.4, 73.3] | 62.2 [54.8, 68.7] | 61.9 [54.7, 68.6] | 65.6 [58.7, 72.0] | 74.0 [67.7, 79.5] | 79.0 [72.7, 84.2] |
| (iv') percentile among same-task successes | 60.4 [54.2, 66.4] | 61.4 [55.0, 67.6] | 62.0 [55.7, 67.5] | 67.5 [61.3, 72.9] | 62.9 [55.7, 69.1] | 63.1 [56.2, 69.5] | 66.3 [59.7, 72.4] | 73.1 [67.0, 78.5] | 77.9 [72.0, 83.0] |
| (v) ActProbe full | 63.7 [58.4, 69.0] | 63.4 [58.0, 68.6] | 59.3 [53.8, 64.9] | 61.4 [55.6, 67.0] | 62.2 [55.9, 68.5] | 65.4 [59.3, 71.5] | 68.5 [62.7, 74.4] | 76.5 [70.7, 81.9] | 84.2 [79.0, 88.6] |
| (v) ActProbe action-only | 64.1 [58.8, 69.5] | 63.2 [57.6, 68.4] | 61.3 [55.5, 67.0] | 60.1 [54.1, 65.7] | 64.0 [57.6, 69.8] | 67.4 [60.9, 73.3] | 69.5 [62.7, 75.6] | 76.7 [69.9, 82.7] | 84.8 [79.3, 88.9] |
| (v) SAFE-MLP | 55.8 [50.0, 61.7] | 56.9 [51.2, 62.9] | 58.3 [52.6, 64.2] | 59.8 [54.2, 65.7] | 60.3 [54.3, 66.4] | 60.8 [54.8, 66.9] | 61.7 [55.7, 67.9] | 64.0 [58.2, 70.0] | 67.7 [62.1, 73.6] |
| (v) SAFE-LSTM | 62.3 [56.3, 68.5] | 63.9 [57.9, 69.7] | 65.0 [59.0, 70.6] | 65.3 [59.4, 70.9] | 64.7 [58.5, 70.6] | 66.8 [61.1, 72.3] | 68.7 [63.0, 74.5] | 76.9 [71.9, 81.7] | 82.8 [78.0, 87.1] |


Counts (pairs / tasks contributing / failures / successes entering):


| pairs / tasks / failures / successes | k=-3 | k=-2 | k=-1 | k=+0 | k=+1 | k=+2 | k=+3 | k=+5 | k=+8 |
|---|---|---|---|---|---|---|---|---|---|
| (ii) STAC-Single cumulative | 4980 / 31 / 474 / 291 | 4980 / 31 / 474 / 291 | 4980 / 31 / 474 / 291 | 4980 / 31 / 474 / 291 | 4445 / 30 / 470 / 240 | 4260 / 30 / 469 / 225 | 4163 / 30 / 467 / 221 | 4153 / 30 / 466 / 221 | 3935 / 29 / 446 / 203 |
| (iv) band z (Table E statistic) | 4417 / 29 / 374 / 283 | 4394 / 29 / 373 / 282 | 4322 / 29 / 372 / 279 | 4207 / 29 / 370 / 275 | 3699 / 29 / 362 / 228 | 3524 / 29 / 354 / 214 | 3426 / 29 / 351 / 210 | 3325 / 26 / 333 / 197 | 2894 / 20 / 268 / 172 |

Rows (i), (i'), (ii), (iii), (v) have the counts of the stac row, (iv') those of the z row.


### B2. Post-grasp re-closures excluded; task pairing

| score | k=-3 | k=-2 | k=-1 | k=+0 | k=+1 | k=+2 | k=+3 | k=+5 | k=+8 |
|---|---|---|---|---|---|---|---|---|---|
| (i) tce, per call | 59.9 [53.1, 66.7] | 55.8 [48.4, 63.1] | 54.9 [46.7, 62.8] | 54.9 [48.0, 61.4] | 52.3 [44.9, 59.0] | 61.9 [54.5, 69.4] | 59.5 [51.6, 68.1] | 74.8 [66.3, 82.2] | 80.6 [74.8, 85.3] |
| (i') tce running max | 61.5 [54.2, 68.5] | 60.3 [52.9, 67.6] | 58.4 [50.2, 66.2] | 60.4 [53.3, 67.2] | 56.7 [48.9, 63.4] | 57.0 [49.4, 63.4] | 55.2 [46.9, 62.7] | 57.5 [49.4, 65.6] | 60.4 [52.4, 68.7] |
| (ii) STAC-Single cumulative | 59.9 [52.4, 67.0] | 59.4 [52.0, 66.8] | 58.5 [50.8, 66.2] | 61.4 [54.3, 68.4] | 60.1 [52.7, 67.0] | 63.8 [56.7, 70.6] | 66.9 [58.9, 74.8] | 74.0 [65.9, 81.9] | 80.3 [72.6, 87.0] |
| (iii) STAC-Single increment since c0 | - | - | - | 54.9 [48.0, 61.4] | 54.2 [46.2, 61.3] | 59.0 [51.7, 65.8] | 60.8 [54.1, 67.6] | 72.3 [64.1, 79.5] | 78.7 [71.2, 85.0] |
| (iv) band z (Table E statistic) | 60.5 [53.2, 67.9] | 60.2 [53.2, 67.5] | 58.9 [51.6, 66.0] | 62.7 [54.8, 69.9] | 54.9 [46.7, 62.4] | 55.3 [47.3, 63.3] | 60.9 [53.4, 68.3] | 71.3 [64.4, 77.7] | 76.0 [68.3, 82.5] |
| (iv') percentile among same-task successes | 60.8 [53.6, 67.9] | 60.8 [53.6, 68.4] | 59.6 [52.2, 66.5] | 63.9 [56.5, 70.6] | 57.1 [48.9, 64.3] | 57.9 [50.2, 65.2] | 62.4 [55.3, 69.8] | 70.8 [63.9, 77.0] | 75.3 [68.3, 81.6] |
| (v) ActProbe full | 58.3 [52.0, 64.8] | 58.3 [51.8, 64.6] | 53.8 [47.5, 60.5] | 57.1 [50.5, 64.1] | 55.5 [48.5, 62.7] | 60.4 [54.1, 67.3] | 64.3 [57.8, 71.0] | 74.1 [67.4, 80.2] | 82.3 [76.0, 87.7] |
| (v) ActProbe action-only | 59.6 [53.1, 66.2] | 58.6 [51.5, 65.3] | 58.2 [51.1, 65.4] | 58.2 [50.9, 65.4] | 59.9 [52.4, 66.8] | 64.1 [56.7, 71.1] | 66.1 [58.8, 73.4] | 75.3 [67.1, 82.9] | 84.1 [77.5, 89.1] |
| (v) SAFE-MLP | 56.4 [49.5, 63.3] | 57.1 [50.0, 64.0] | 57.7 [50.7, 64.6] | 58.7 [51.7, 65.4] | 59.0 [51.8, 65.8] | 59.8 [52.8, 66.5] | 60.6 [53.6, 67.4] | 62.8 [56.3, 69.8] | 66.2 [59.9, 73.2] |
| (v) SAFE-LSTM | 59.8 [52.7, 67.0] | 61.6 [54.8, 68.7] | 62.5 [55.9, 69.0] | 62.0 [55.1, 68.7] | 61.9 [55.1, 68.7] | 64.7 [58.6, 70.8] | 66.9 [60.3, 73.5] | 75.5 [69.6, 81.1] | 80.8 [74.7, 86.1] |



| pairs / tasks / failures / successes | k=-3 | k=-2 | k=-1 | k=+0 | k=+1 | k=+2 | k=+3 | k=+5 | k=+8 |
|---|---|---|---|---|---|---|---|---|---|
| (ii) STAC-Single cumulative | 3192 / 30 / 442 / 194 | 3192 / 30 / 442 / 194 | 3192 / 30 / 442 / 194 | 3192 / 30 / 442 / 194 | 3173 / 29 / 438 / 191 | 3157 / 29 / 437 / 191 | 3106 / 29 / 435 / 190 | 3106 / 29 / 435 / 190 | 2905 / 28 / 416 / 173 |
| (iv) band z (Table E statistic) | 2697 / 28 / 347 / 186 | 2685 / 28 / 346 / 185 | 2676 / 28 / 345 / 184 | 2635 / 28 / 345 / 183 | 2596 / 28 / 340 / 183 | 2571 / 28 / 337 / 183 | 2501 / 28 / 333 / 182 | 2444 / 25 / 319 / 171 | 2058 / 20 / 255 / 147 |


### B3. References without conditioning on the success side (same calls)

| definition | score | reference | k=-3 | k=-2 | k=-1 | k=+0 | k=+1 | k=+2 | k=+3 | k=+5 | k=+8 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| label definition | (i) tce, per call | R1 | 63.1 [60.2, 65.4] | 65.1 [62.4, 67.4] | 68.3 [65.7, 70.8] | 73.8 [71.4, 76.4] | 78.1 [75.9, 80.4] | 78.3 [76.0, 81.0] | 76.6 [73.5, 79.6] | 76.5 [73.1, 79.9] | 77.9 [75.0, 80.7] |
| label definition | (i) tce, per call | R2 | 58.2 [54.5, 62.1] | 62.3 [58.2, 66.1] | 68.9 [65.2, 72.2] | 81.9 [78.9, 84.6] | 90.5 [88.4, 92.3] | 90.3 [88.1, 92.0] | 85.4 [82.4, 88.0] | 82.1 [78.4, 85.4] | 82.9 [79.4, 86.2] |
| label definition | (i') tce running max | R1 | 63.0 [59.6, 65.7] | 66.1 [62.7, 68.9] | 68.9 [65.5, 71.8] | 73.7 [70.5, 76.6] | 77.5 [74.6, 80.3] | 78.5 [75.5, 81.4] | 78.2 [75.1, 81.3] | 75.7 [71.8, 79.8] | 73.1 [68.5, 77.9] |
| label definition | (i') tce running max | R2 | 56.7 [52.6, 60.8] | 60.0 [55.9, 64.1] | 65.3 [61.1, 69.0] | 77.1 [73.6, 80.4] | 88.9 [86.5, 91.0] | 90.5 [88.4, 92.3] | 90.5 [88.4, 92.3] | 88.7 [85.9, 91.0] | 85.0 [81.1, 88.3] |
| label definition | (ii) STAC-Single cumulative | R1 | 63.7 [60.1, 66.5] | 66.5 [62.9, 69.3] | 69.9 [66.2, 72.8] | 74.7 [71.3, 77.9] | 79.1 [76.1, 82.0] | 80.7 [77.8, 83.5] | 80.9 [77.8, 84.1] | 80.2 [76.5, 84.1] | 81.0 [77.1, 85.0] |
| label definition | (ii) STAC-Single cumulative | R2 | 57.2 [53.2, 61.3] | 60.4 [56.3, 64.7] | 65.5 [61.4, 69.6] | 78.0 [74.4, 81.4] | 89.6 [87.3, 91.7] | 91.4 [89.3, 93.0] | 92.2 [90.0, 93.8] | 91.5 [88.7, 93.7] | 90.8 [87.6, 93.4] |
| label definition | (iv) band z (Table E statistic) | R1 | 64.8 [61.4, 67.4] | 67.3 [63.8, 70.1] | 71.1 [67.5, 73.7] | 76.2 [73.0, 78.9] | 80.0 [77.0, 82.6] | 81.3 [78.4, 83.9] | 82.3 [79.5, 84.9] | 82.4 [79.3, 85.3] | 82.8 [79.3, 86.0] |
| label definition | (iv) band z (Table E statistic) | R2 | 58.2 [54.4, 62.1] | 61.0 [57.0, 65.1] | 66.1 [62.1, 70.1] | 78.5 [74.8, 81.8] | 90.0 [87.7, 92.0] | 91.5 [89.5, 93.1] | 92.6 [90.6, 94.1] | 92.6 [90.1, 94.4] | 92.2 [89.4, 94.4] |
| label definition | (iv') percentile among same-task successes | R1 | 64.1 [60.8, 66.8] | 66.9 [63.3, 69.5] | 70.8 [67.2, 73.4] | 76.0 [72.8, 78.6] | 79.8 [77.0, 82.5] | 81.2 [78.4, 83.8] | 82.2 [79.5, 84.9] | 82.2 [79.0, 85.2] | 82.5 [79.0, 85.8] |
| label definition | (iv') percentile among same-task successes | R2 | 57.2 [53.2, 61.3] | 60.5 [56.4, 64.7] | 65.9 [61.7, 69.9] | 78.4 [74.8, 81.7] | 90.2 [87.9, 92.1] | 91.8 [89.8, 93.4] | 92.8 [90.9, 94.3] | 92.5 [90.1, 94.3] | 92.0 [89.3, 94.2] |
| label definition | (v) ActProbe full | R1 | 60.9 [57.6, 63.5] | 63.1 [59.9, 65.7] | 67.0 [63.9, 69.6] | 72.4 [69.4, 75.2] | 77.3 [74.7, 80.1] | 78.6 [75.8, 81.6] | 78.8 [75.9, 82.0] | 78.3 [74.8, 82.0] | 79.5 [75.8, 83.1] |
| label definition | (v) ActProbe full | R2 | 54.7 [50.9, 58.5] | 57.3 [53.3, 61.4] | 62.7 [58.6, 66.6] | 76.1 [72.6, 79.6] | 90.1 [88.0, 91.8] | 91.2 [89.2, 92.9] | 91.5 [89.4, 93.2] | 89.9 [86.9, 92.2] | 88.2 [84.4, 91.3] |
| label definition | (v) ActProbe action-only | R1 | 61.3 [57.9, 63.9] | 63.7 [60.5, 66.3] | 67.3 [64.0, 70.2] | 72.5 [69.3, 75.7] | 77.3 [74.6, 80.2] | 78.7 [75.8, 81.9] | 78.9 [75.7, 82.4] | 78.6 [74.9, 82.5] | 80.9 [77.3, 84.4] |
| label definition | (v) ActProbe action-only | R2 | 55.0 [51.1, 59.1] | 58.8 [54.8, 62.9] | 65.0 [61.0, 69.0] | 77.6 [74.1, 80.8] | 90.7 [88.5, 92.6] | 92.0 [90.0, 93.7] | 92.3 [90.1, 94.0] | 89.8 [86.9, 92.2] | 87.9 [83.8, 91.1] |
| label definition | (v) SAFE-MLP | R1 | 60.3 [56.7, 63.5] | 61.4 [57.9, 64.7] | 63.1 [59.7, 66.5] | 64.9 [61.6, 68.4] | 66.4 [63.0, 69.9] | 67.9 [64.6, 71.4] | 69.1 [65.7, 72.7] | 70.4 [66.5, 74.4] | 71.4 [67.1, 75.6] |
| label definition | (v) SAFE-MLP | R2 | 58.9 [55.2, 62.9] | 60.7 [57.0, 64.5] | 64.4 [60.8, 68.0] | 68.3 [64.7, 71.9] | 71.0 [67.3, 74.6] | 73.4 [69.6, 77.0] | 75.6 [72.0, 79.1] | 75.9 [71.6, 80.0] | 77.6 [73.1, 82.0] |
| label definition | (v) SAFE-LSTM | R1 | 63.4 [60.1, 66.5] | 65.6 [62.3, 68.6] | 69.1 [66.0, 72.1] | 72.6 [69.6, 75.6] | 75.3 [72.3, 78.4] | 77.2 [74.3, 80.2] | 78.4 [75.5, 81.6] | 80.3 [77.1, 83.6] | 81.5 [78.0, 85.0] |
| label definition | (v) SAFE-LSTM | R2 | 62.8 [59.2, 66.6] | 66.4 [62.9, 70.0] | 72.7 [69.4, 76.1] | 80.0 [76.9, 83.0] | 85.8 [83.3, 88.2] | 88.4 [86.0, 90.7] | 89.8 [87.4, 92.0] | 90.3 [87.6, 92.6] | 90.9 [87.9, 93.4] |
| post-grasp re-closures excluded | (i) tce, per call | R1 | 60.4 [57.4, 63.0] | 63.0 [60.3, 65.4] | 66.9 [64.2, 69.5] | 73.2 [70.7, 76.0] | 78.0 [75.8, 80.4] | 78.3 [75.9, 81.2] | 76.8 [73.6, 80.0] | 76.0 [72.4, 79.7] | 77.7 [74.6, 80.8] |
| post-grasp re-closures excluded | (i) tce, per call | R2 | 57.8 [53.9, 61.9] | 62.0 [57.7, 66.0] | 68.4 [64.6, 72.0] | 81.2 [78.1, 84.2] | 91.5 [89.5, 93.2] | 91.0 [88.9, 92.7] | 85.8 [82.8, 88.5] | 83.0 [79.1, 86.4] | 82.5 [78.7, 85.9] |
| post-grasp re-closures excluded | (i') tce running max | R1 | 60.2 [56.7, 63.3] | 63.8 [60.2, 66.8] | 67.1 [63.6, 70.2] | 72.9 [69.8, 75.9] | 77.7 [74.9, 80.6] | 78.9 [76.0, 81.9] | 78.6 [75.5, 81.8] | 75.7 [71.7, 79.9] | 71.9 [66.9, 77.1] |
| post-grasp re-closures excluded | (i') tce running max | R2 | 56.9 [52.8, 61.2] | 60.3 [55.9, 64.4] | 65.3 [61.2, 69.3] | 77.3 [73.7, 80.8] | 89.8 [87.5, 91.9] | 91.6 [89.6, 93.2] | 91.6 [89.6, 93.3] | 89.9 [87.2, 92.2] | 86.1 [82.2, 89.4] |
| post-grasp re-closures excluded | (ii) STAC-Single cumulative | R1 | 60.7 [56.8, 63.8] | 63.8 [59.9, 67.0] | 67.7 [63.9, 70.9] | 73.6 [70.1, 76.9] | 78.9 [76.0, 81.9] | 80.7 [78.0, 83.7] | 81.1 [78.0, 84.4] | 80.1 [76.2, 84.4] | 80.2 [75.9, 84.6] |
| post-grasp re-closures excluded | (ii) STAC-Single cumulative | R2 | 57.5 [53.4, 61.7] | 60.6 [56.3, 64.9] | 65.6 [61.3, 69.8] | 78.1 [74.4, 81.7] | 90.5 [88.2, 92.4] | 92.4 [90.4, 93.9] | 93.3 [91.4, 94.8] | 93.3 [90.8, 95.3] | 92.4 [89.2, 94.9] |
| post-grasp re-closures excluded | (iv) band z (Table E statistic) | R1 | 61.8 [58.2, 64.8] | 64.7 [60.9, 67.8] | 69.0 [65.4, 71.9] | 75.3 [72.0, 78.0] | 79.9 [77.1, 82.7] | 81.4 [78.7, 84.1] | 82.5 [79.9, 85.2] | 82.6 [79.5, 85.7] | 82.2 [78.5, 85.6] |
| post-grasp re-closures excluded | (iv) band z (Table E statistic) | R2 | 58.6 [54.5, 62.5] | 61.3 [57.1, 65.4] | 66.2 [62.0, 70.3] | 78.6 [74.9, 82.1] | 90.8 [88.6, 92.7] | 92.4 [90.6, 93.9] | 93.6 [92.0, 95.0] | 94.3 [92.4, 95.7] | 93.8 [91.3, 95.6] |
| post-grasp re-closures excluded | (iv') percentile among same-task successes | R1 | 61.0 [57.4, 64.1] | 64.2 [60.3, 67.3] | 68.7 [65.0, 71.5] | 75.0 [71.7, 77.8] | 79.8 [77.0, 82.5] | 81.3 [78.6, 84.1] | 82.4 [79.8, 85.2] | 82.4 [79.2, 85.4] | 82.0 [78.2, 85.5] |
| post-grasp re-closures excluded | (iv') percentile among same-task successes | R2 | 57.5 [53.4, 61.7] | 60.7 [56.5, 65.0] | 65.9 [61.6, 70.1] | 78.5 [74.8, 82.0] | 91.0 [88.8, 92.8] | 92.8 [90.9, 94.2] | 93.9 [92.2, 95.1] | 94.2 [92.4, 95.6] | 93.6 [91.2, 95.4] |
| post-grasp re-closures excluded | (v) ActProbe full | R1 | 57.8 [54.4, 60.6] | 60.3 [57.0, 63.1] | 64.8 [61.5, 67.7] | 71.3 [68.2, 74.3] | 77.3 [74.6, 80.2] | 78.8 [75.9, 81.8] | 79.1 [76.2, 82.4] | 78.2 [74.7, 82.2] | 78.4 [74.5, 82.4] |
| post-grasp re-closures excluded | (v) ActProbe full | R2 | 55.2 [51.2, 59.0] | 57.3 [53.1, 61.6] | 62.8 [58.4, 66.9] | 76.3 [72.6, 79.8] | 90.9 [88.9, 92.6] | 92.2 [90.4, 93.9] | 92.7 [90.8, 94.4] | 91.7 [89.1, 93.7] | 88.7 [84.8, 91.9] |
| post-grasp re-closures excluded | (v) ActProbe action-only | R1 | 58.1 [54.4, 61.0] | 60.8 [57.3, 63.7] | 65.1 [61.5, 68.2] | 71.4 [68.1, 74.7] | 77.1 [74.4, 80.2] | 78.8 [75.9, 82.1] | 79.2 [75.9, 82.7] | 78.6 [74.7, 82.8] | 80.1 [76.2, 83.9] |
| post-grasp re-closures excluded | (v) ActProbe action-only | R2 | 55.8 [51.6, 59.8] | 58.9 [54.6, 63.1] | 65.0 [60.7, 69.1] | 77.4 [73.6, 80.6] | 91.2 [88.9, 93.1] | 92.6 [90.5, 94.3] | 92.9 [90.8, 94.7] | 91.3 [88.4, 93.6] | 88.5 [84.3, 91.8] |
| post-grasp re-closures excluded | (v) SAFE-MLP | R1 | 59.2 [55.7, 62.6] | 60.4 [56.9, 63.7] | 62.3 [58.9, 65.6] | 64.5 [61.1, 67.9] | 66.3 [63.0, 69.8] | 67.9 [64.6, 71.5] | 69.2 [65.8, 72.8] | 70.4 [66.4, 74.5] | 71.0 [66.8, 75.3] |
| post-grasp re-closures excluded | (v) SAFE-MLP | R2 | 58.7 [54.7, 62.8] | 60.5 [56.5, 64.5] | 64.3 [60.4, 68.0] | 68.4 [64.6, 72.2] | 71.4 [67.7, 75.2] | 73.8 [70.1, 77.5] | 76.1 [72.5, 79.6] | 76.5 [72.1, 80.6] | 78.3 [73.7, 82.7] |
| post-grasp re-closures excluded | (v) SAFE-LSTM | R1 | 61.3 [57.8, 64.6] | 63.6 [60.2, 66.8] | 67.7 [64.5, 70.7] | 71.8 [68.8, 74.9] | 74.9 [72.1, 78.1] | 77.0 [74.1, 80.1] | 78.3 [75.5, 81.5] | 80.0 [76.9, 83.4] | 80.8 [77.3, 84.5] |
| post-grasp re-closures excluded | (v) SAFE-LSTM | R2 | 62.5 [58.7, 66.3] | 66.2 [62.5, 70.0] | 72.8 [69.4, 76.4] | 80.4 [77.2, 83.5] | 86.5 [83.8, 89.0] | 89.1 [86.6, 91.4] | 90.5 [88.0, 92.6] | 90.9 [88.1, 93.3] | 91.1 [88.0, 93.8] |


R2 pairs (stac, label definition): k=-3: 24110, k=-2: 23757, k=-1: 23412, k=+0: 22969, k=+1: 22343, k=+2: 21623, k=+3: 20185, k=+5: 14585, k=+8: 9527. R1 compares ~0.5-1.1 M weighted pairs per cell (csv).


### B4. Task AND test-fold pairing (label definition)

| score | k=-3 | k=-2 | k=-1 | k=+0 | k=+1 | k=+2 | k=+3 | k=+5 | k=+8 |
|---|---|---|---|---|---|---|---|---|---|
| (ii) STAC-Single cumulative | 52.4 [43.2, 60.7] | 53.1 [44.8, 61.5] | 53.7 [44.9, 62.4] | 58.9 [50.0, 66.6] | 63.1 [53.3, 70.7] | 66.0 [56.9, 73.5] | 67.9 [58.6, 76.0] | 74.3 [65.7, 81.5] | 81.5 [73.7, 88.1] |
| (iii) STAC-Single increment since c0 | - | - | - | 55.7 [47.8, 62.6] | 62.9 [53.7, 69.8] | 63.5 [54.3, 70.6] | 64.2 [55.7, 71.7] | 74.2 [66.0, 81.1] | 81.6 [73.8, 88.0] |
| (iv) band z (Table E statistic) | 57.9 [49.4, 65.9] | 59.9 [51.7, 67.8] | 60.6 [52.2, 68.2] | 65.7 [57.0, 72.8] | 61.0 [50.9, 69.2] | 61.6 [51.0, 69.9] | 64.4 [55.1, 72.3] | 73.1 [64.7, 80.5] | 79.4 [70.1, 86.3] |
| (v) ActProbe full | 63.4 [56.6, 69.8] | 61.9 [55.1, 68.8] | 59.9 [52.5, 67.0] | 61.3 [53.2, 68.2] | 63.5 [55.3, 70.2] | 67.7 [59.1, 74.5] | 70.2 [62.0, 76.7] | 78.7 [71.1, 84.4] | 86.1 [79.5, 90.4] |
| (v) ActProbe action-only | 64.9 [57.1, 71.5] | 62.6 [55.0, 69.5] | 61.1 [53.3, 67.9] | 60.7 [52.0, 67.3] | 64.5 [55.7, 70.5] | 68.1 [58.6, 74.8] | 69.3 [60.1, 76.9] | 77.9 [69.5, 84.2] | 85.6 [78.3, 90.2] |
| (v) SAFE-MLP | 55.6 [47.6, 63.1] | 57.3 [49.4, 65.1] | 58.4 [50.3, 65.8] | 59.8 [51.9, 67.0] | 60.8 [51.9, 68.6] | 61.7 [53.0, 69.7] | 62.6 [54.0, 70.6] | 64.9 [56.6, 72.9] | 68.8 [60.8, 76.8] |
| (v) SAFE-LSTM | 61.7 [53.6, 69.3] | 63.2 [55.2, 70.7] | 64.5 [56.5, 71.4] | 64.2 [55.6, 71.1] | 64.3 [55.9, 72.1] | 66.1 [57.7, 73.9] | 68.0 [59.5, 75.9] | 77.5 [70.2, 83.8] | 83.3 [75.7, 88.8] |



| pairs / tasks / failures / successes | k=-3 | k=-2 | k=-1 | k=+0 | k=+1 | k=+2 | k=+3 | k=+5 | k=+8 |
|---|---|---|---|---|---|---|---|---|---|
| (ii) STAC-Single cumulative | 1001 / 28 / 465 / 286 | 1001 / 28 / 465 / 286 | 1001 / 28 / 465 / 286 | 1001 / 28 / 465 / 286 | 895 / 28 / 462 / 238 | 857 / 28 / 461 / 223 | 838 / 28 / 459 / 219 | 837 / 28 / 458 / 219 | 789 / 26 / 437 / 199 |
| (iv) band z (Table E statistic) | 887 / 27 / 366 / 281 | 882 / 27 / 365 / 280 | 868 / 27 / 364 / 277 | 846 / 26 / 361 / 270 | 743 / 26 / 353 / 223 | 711 / 26 / 345 / 209 | 693 / 26 / 342 / 205 | 674 / 23 / 325 / 192 | 588 / 16 / 253 / 167 |


### B5. Pooled across tasks (task-standardised scores; label definition)

| score | k=-3 | k=-2 | k=-1 | k=+0 | k=+1 | k=+2 | k=+3 | k=+5 | k=+8 |
|---|---|---|---|---|---|---|---|---|---|
| (iv) band z (Table E statistic) | 58.2 [53.8, 62.9] | 60.9 [56.3, 65.5] | 61.2 [56.4, 65.6] | 64.6 [60.0, 68.9] | 63.9 [59.2, 68.5] | 64.9 [60.2, 69.5] | 66.9 [62.3, 71.2] | 69.5 [64.7, 73.9] | 80.8 [76.9, 84.4] |
| (iv') percentile among same-task successes | 57.1 [52.7, 61.3] | 58.4 [54.1, 62.8] | 56.6 [52.1, 61.0] | 58.7 [54.5, 62.9] | 57.8 [53.4, 62.1] | 60.6 [56.3, 64.6] | 60.4 [56.1, 64.4] | 59.9 [55.5, 64.1] | 71.7 [67.3, 75.7] |


### B6. Secondary population: first anomaly of any kind (failed attempt by the label definition, slip, drop, wrong object / fixture); time zero = its call

| score | k=-3 | k=-2 | k=-1 | k=+0 | k=+1 | k=+2 | k=+3 | k=+5 | k=+8 |
|---|---|---|---|---|---|---|---|---|---|
| (i) tce, per call | 53.5 [48.1, 59.1] | 53.0 [47.4, 58.8] | 49.9 [43.9, 55.6] | 50.9 [45.5, 56.4] | 57.0 [51.2, 62.7] | 67.9 [62.2, 73.5] | 67.7 [61.7, 74.2] | 76.0 [69.8, 81.6] | 81.5 [76.7, 85.4] |
| (ii) STAC-Single cumulative | 48.0 [42.6, 53.7] | 49.6 [44.2, 55.3] | 50.5 [45.0, 56.3] | 53.4 [48.0, 59.0] | 56.6 [50.8, 62.2] | 61.3 [55.4, 67.1] | 67.0 [61.0, 73.2] | 73.4 [67.2, 79.2] | 80.0 [74.0, 85.4] |
| (iii) STAC-Single increment since c0 | - | - | - | 50.9 [45.5, 56.4] | 56.1 [50.0, 61.8] | 61.6 [55.7, 67.2] | 65.5 [59.6, 71.3] | 74.7 [68.7, 80.1] | 80.3 [74.9, 85.4] |
| (iv) band z (Table E statistic) | 59.3 [53.4, 65.1] | 59.7 [54.3, 65.6] | 61.1 [55.5, 66.5] | 64.4 [58.6, 69.6] | 60.0 [53.4, 66.3] | 63.2 [57.1, 68.9] | 67.5 [61.6, 73.2] | 75.9 [70.5, 80.9] | 79.2 [73.4, 84.4] |



| pairs / tasks / failures / successes | k=-3 | k=-2 | k=-1 | k=+0 | k=+1 | k=+2 | k=+3 | k=+5 | k=+8 |
|---|---|---|---|---|---|---|---|---|---|
| (ii) STAC-Single cumulative | 6200 / 34 / 575 / 341 | 6243 / 34 / 576 / 343 | 6243 / 34 / 576 / 343 | 6243 / 34 / 576 / 343 | 5670 / 34 / 575 / 283 | 5465 / 34 / 574 / 262 | 5368 / 34 / 571 / 256 | 5348 / 34 / 569 / 256 | 4953 / 32 / 549 / 230 |
| (iv) band z (Table E statistic) | 5604 / 33 / 471 / 336 | 5631 / 33 / 472 / 337 | 5593 / 33 / 472 / 335 | 5471 / 33 / 470 / 330 | 4894 / 33 / 463 / 271 | 4697 / 33 / 455 / 251 | 4578 / 32 / 450 / 244 | 4444 / 28 / 426 / 227 | 3777 / 22 / 354 / 193 |


## C. Trivial explanations

C1 = number of further failed attempts (the first excluded) whose t_closed falls in calls c0..c0+k, used as a score (an oracle from the simulator state); C1b = the score restricted to rollouts with exactly one failed attempt in the whole episode (conditions on the future; as requested); C1c = restricted to rollouts without a further failed attempt up to call c0+k (causal version of C1b); C2 = the env step of the first failed attempt itself as a score (within task), and its fraction of the task's median success length pooled across tasks.


| definition | check | k=+0 | k=+1 | k=+2 | k=+3 | k=+5 | k=+8 |
|---|---|---|---|---|---|---|---|
| label definition | C1 number of further failed attempts in calls c0..c0+k | 50.0 [50.0, 50.0] (4980/474/291) | 49.4 [46.0, 52.6] (4445/470/240) | 50.7 [46.5, 54.8] (4260/469/225) | 52.3 [46.8, 57.7] (4163/467/221) | 56.5 [49.8, 62.8] (4153/466/221) | 63.2 [56.1, 70.0] (3935/446/203) |
| label definition | C1b inc, given exactly one failed attempt in the episode | 57.1 [45.9, 68.8] (508/115/85) | 64.8 [52.6, 75.7] (409/104/73) | 71.6 [60.6, 81.3] (398/103/73) | 74.1 [61.9, 84.4] (386/101/72) | 78.9 [66.3, 88.8] (384/100/72) | 83.8 [72.1, 92.4] (309/75/60) |
| label definition | C1c inc, given no further failed attempt up to call c0+k | 57.4 [51.7, 62.9] (4980/474/291) | 61.1 [53.9, 67.8] (3421/428/213) | 64.6 [57.2, 71.7] (2661/387/187) | 68.7 [61.6, 75.7] (2010/332/176) | 80.6 [72.2, 87.3] (1040/193/134) | 83.0 [73.5, 90.1] (613/128/91) |
| label definition | C1b z, given exactly one failed attempt in the episode | 63.8 [51.0, 75.1] (398/86/73) | 61.8 [46.5, 75.2] (335/77/67) | 68.5 [54.3, 79.5] (330/75/66) | 69.2 [54.3, 81.6] (321/73/61) | 72.3 [58.3, 83.5] (318/70/61) | 75.2 [60.3, 86.2] (250/46/46) |
| label definition | C1c z, given no further failed attempt up to call c0+k | 67.8 [61.4, 73.3] (4207/370/275) | 58.2 [50.2, 65.6] (2775/324/203) | 59.2 [50.5, 67.2] (2055/283/177) | 65.2 [56.4, 72.8] (1667/248/168) | 74.6 [64.7, 82.6] (920/140/120) | 75.5 [63.9, 84.7] (489/69/73) |
| label definition | C1b tce, given exactly one failed attempt in the episode | 57.1 [45.9, 68.8] (508/115/85) | 61.4 [47.9, 73.3] (409/104/73) | 78.6 [69.1, 87.1] (398/103/73) | 73.8 [63.0, 84.4] (386/101/72) | 79.7 [68.2, 88.7] (384/100/72) | 83.2 [71.9, 92.1] (309/75/60) |
| label definition | C1c tce, given no further failed attempt up to call c0+k | 57.4 [51.7, 62.9] (4980/474/291) | 59.7 [52.6, 66.1] (3421/428/213) | 66.9 [59.2, 74.3] (2661/387/187) | 70.0 [62.5, 77.5] (2010/332/176) | 82.5 [75.2, 88.4] (1040/193/134) | 80.9 [71.5, 88.2] (613/128/91) |
| post-grasp re-closures excluded | C1 number of further failed attempts in calls c0..c0+k | 50.0 [50.0, 50.0] (3192/442/194) | 51.4 [48.3, 54.2] (3173/438/191) | 50.7 [46.5, 55.1] (3157/437/191) | 51.7 [45.5, 58.0] (3106/435/190) | 56.2 [48.6, 64.0] (3106/435/190) | 62.0 [53.5, 70.5] (2905/416/173) |
| post-grasp re-closures excluded | C1b inc, given exactly one failed attempt in the episode | 60.2 [48.7, 72.4] (327/107/58) | 58.9 [45.3, 70.2] (319/103/55) | 69.9 [56.9, 80.4] (312/102/55) | 75.7 [61.9, 86.2] (300/100/54) | 82.3 [69.8, 92.1] (300/100/54) | 84.2 [71.2, 93.0] (221/89/43) |
| post-grasp re-closures excluded | C1c inc, given no further failed attempt up to call c0+k | 54.9 [48.0, 61.4] (3192/442/194) | 55.4 [47.3, 62.8] (2698/404/183) | 60.2 [51.6, 67.9] (2100/365/164) | 65.0 [57.0, 72.9] (1514/311/153) | 82.8 [73.3, 89.6] (702/177/111) | 81.2 [69.0, 90.1] (398/119/69) |
| post-grasp re-closures excluded | C1b z, given exactly one failed attempt in the episode | 68.9 [55.6, 81.4] (264/80/52) | 56.6 [40.4, 72.3] (258/78/52) | 61.2 [44.2, 75.4] (258/78/52) | 64.6 [47.1, 79.0] (246/76/47) | 70.1 [54.4, 83.5] (244/74/47) | 69.8 [50.3, 85.7] (162/50/33) |
| post-grasp re-closures excluded | C1c z, given no further failed attempt up to call c0+k | 62.7 [54.8, 69.9] (2635/345/183) | 52.9 [44.2, 60.9] (2149/308/175) | 53.3 [44.1, 62.4] (1577/272/156) | 60.1 [50.6, 69.2] (1227/236/147) | 74.3 [63.5, 83.4] (600/132/100) | 71.0 [54.4, 83.9] (300/65/55) |
| post-grasp re-closures excluded | C1b tce, given exactly one failed attempt in the episode | 60.2 [48.7, 72.4] (327/107/58) | 52.0 [37.8, 64.2] (319/103/55) | 73.7 [60.7, 84.3] (312/102/55) | 75.0 [62.5, 85.9] (300/100/54) | 80.3 [68.2, 89.9] (300/100/54) | 81.9 [68.4, 91.5] (221/89/43) |
| post-grasp re-closures excluded | C1c tce, given no further failed attempt up to call c0+k | 54.9 [48.0, 61.4] (3192/442/194) | 53.3 [45.6, 60.3] (2698/404/183) | 63.6 [54.4, 72.1] (2100/365/164) | 67.8 [58.6, 76.6] (1514/311/153) | 83.0 [74.1, 89.5] (702/177/111) | 80.9 [69.8, 88.8] (398/119/69) |

Cell = AUROC x100 [interval] (pairs / failures / successes).


| definition | check | AUROC x100 [interval] | pairs | tasks | failures | successes |
|---|---|---|---|---|---|---|
| label definition | C2 env step of the first failed attempt (later = failure) | 51.0 [44.9, 57.3] | 4980 | 31 | 474 | 291 |
| label definition | C2 first failed attempt / task median success duration, pooled across tasks | 43.5 [39.5, 47.6] | 168868 | - | 518 | 326 |
| post-grasp re-closures excluded | C2 env step of the first failed attempt (later = failure) | 57.7 [50.6, 65.4] | 3192 | 30 | 442 | 194 |
| post-grasp re-closures excluded | C2 first failed attempt / task median success duration, pooled across tasks | 52.2 [48.0, 56.3] | 109350 | - | 486 | 225 |


## D. Table E restated, in-sample and out of sample

Band rule (owntypes_analysis.band_alarms; reimplemented here and checked against the published numbers): per reference group, z(c) as in B (iv) on STAC-Single; m = max_c z(c); tau = 90th percentile of m over the group's successes (leave-own-initial-state-out for a success, all successes for a failure); alarm = first call with z(c) > tau; groups with < 10 successes are left out. Timer = per TASK the 90th percentile of success lengths in calls, rounded up (leave-own-initial-state-out for successes); it fires at that call if the episode still runs. Failure categories (failures with a t_event, event call c_e = t_event // 10, timer call c_t): before the event = alarm < c_e and < c_t; event..timer = c_e <= alarm < c_t; not before the timer = alarm >= c_t (split: alarm at or after the timer / never alarmed). Chance (T6c) = per failure the share of its group's successes that alarm at a call <= c_e - 1, averaged; observed = share of failures alarmed at <= c_e - 1; excess = observed - chance, bootstrap over failures (2,000 draws, seed 1; the published intervals used seed 0 and a different draw order, so the interval ends can differ in the first decimal). **In-sample** = groups are tasks (Table E, failure_types.md T6); **test-fold** = groups are (task, test fold) as in failure_types_probes.md P-T6 (only successes of the same fold serve as reference; STAC-Single has no fitted parameters, so this variant changes only the reference set and the threshold).


| variant | failures | n | % before event (n) | observed / chance / excess [CI] (alarm <= c_e - 1) | % event..timer (n) | % not before timer | of which alarm at/after timer % (n) | of which never alarmed % (n) |
|---|---|---|---|---|---|---|---|---|
| in-sample (task references; Table E) | all failures with a t_event | 510 | 23.7 (121) | 23.9 / 9.4 / 14.5 [10.9, 18.3] | 43.1 (220) | 33.1 | 0.8 (4) | 32.4 (165) |
| in-sample (task references; Table E) | of which with >= 1 failed grasp attempt | 386 | 28.0 (108) | 28.0 / 9.2 / 18.8 [14.4, 23.3] | 47.7 (184) | 24.4 | 0.3 (1) | 24.1 (93) |
| in-sample (task references; Table E) | grasp_fail | 301 | 24.9 (75) | 24.9 / 8.6 / 16.3 [11.7, 21.1] | 56.1 (169) | 18.9 | 0.3 (1) | 18.6 (56) |
| test-fold (task AND test-fold references) | all failures with a t_event | 427 | 25.3 (108) | 25.3 / 13.5 / 11.8 [7.8, 16.0] | 36.1 (154) | 38.6 | 0.0 (0) | 38.6 (165) |
| test-fold (task AND test-fold references) | of which with >= 1 failed grasp attempt | 317 | 30.0 (95) | 30.0 / 13.3 / 16.7 [12.0, 21.8] | 41.0 (130) | 29.0 | 0.0 (0) | 29.0 (92) |
| test-fold (task AND test-fold references) | grasp_fail | 251 | 25.5 (64) | 25.5 / 12.9 / 12.6 [7.3, 17.9] | 49.0 (123) | 25.5 | 0.0 (0) | 25.5 (64) |


Excluded failures (722 -> entering):


| variant | item | count |
|---|---|---|
| in-sample (task references; Table E) | failures | 722 |
| in-sample (task references; Table E) | excluded: no t_event, type articulation_fail | 25 |
| in-sample (task references; Table E) | excluded: no t_event, type carry_no_place | 25 |
| in-sample (task references; Table E) | excluded: no t_event, type grasp_fail | 33 |
| in-sample (task references; Table E) | excluded: no t_event, type misplace | 3 |
| in-sample (task references; Table E) | excluded: no t_event, type no_engage | 11 |
| in-sample (task references; Table E) | excluded: no t_event, type other | 6 |
| in-sample (task references; Table E) | excluded: no t_event, type slow | 17 |
| in-sample (task references; Table E) | excluded: t_event but group with < 10 successes, type grasp_fail | 50 |
| in-sample (task references; Table E) | excluded: t_event but group with < 10 successes, type lost_object | 3 |
| in-sample (task references; Table E) | excluded: t_event but group with < 10 successes, type misplace | 13 |
| in-sample (task references; Table E) | excluded: t_event but group with < 10 successes, type wrong_object | 26 |
| in-sample (task references; Table E) | skipped groups (< 10 successes) | pick_up_the_black_bowl_on_the_ramekin_and_pla (5 succ) |
| in-sample (task references; Table E) | entering | 510 |
| test-fold (task AND test-fold references) | failures | 722 |
| test-fold (task AND test-fold references) | excluded: no t_event, type articulation_fail | 25 |
| test-fold (task AND test-fold references) | excluded: no t_event, type carry_no_place | 25 |
| test-fold (task AND test-fold references) | excluded: no t_event, type grasp_fail | 33 |
| test-fold (task AND test-fold references) | excluded: no t_event, type misplace | 3 |
| test-fold (task AND test-fold references) | excluded: no t_event, type no_engage | 11 |
| test-fold (task AND test-fold references) | excluded: no t_event, type other | 6 |
| test-fold (task AND test-fold references) | excluded: no t_event, type slow | 17 |
| test-fold (task AND test-fold references) | excluded: t_event but group with < 10 successes, type grasp_fail | 100 |
| test-fold (task AND test-fold references) | excluded: t_event but group with < 10 successes, type lost_object | 8 |
| test-fold (task AND test-fold references) | excluded: t_event but group with < 10 successes, type misplace | 26 |
| test-fold (task AND test-fold references) | excluded: t_event but group with < 10 successes, type stall | 5 |
| test-fold (task AND test-fold references) | excluded: t_event but group with < 10 successes, type undone | 4 |
| test-fold (task AND test-fold references) | excluded: t_event but group with < 10 successes, type wrong_object | 32 |
| test-fold (task AND test-fold references) | skipped groups (< 10 successes) | KITCHEN_SCENE8_put_both_moka_pots_on_the_stov seen_4 (9 succ); LIVING_ROOM_SCENE2_put_both_the_alphabet_soup seen_1 (8 succ); LIVING_ROOM_SCENE2_put_both_the_alphabet_soup seen_3 (8 succ); LIVING_ROOM_SCENE2_put_both_the_alphabet_soup seen_2 (8 succ); LIVING_ROOM_SCENE2_put_both_the_alphabet_soup seen_0 (8 succ); LIVING_ROOM_SCENE6_put_the_white_mug_on_the_p seen_0 (9 succ); LIVING_ROOM_SCENE6_put_the_white_mug_on_the_p seen_2 (8 succ); LIVING_ROOM_SCENE6_put_the_white_mug_on_the_p seen_1 (8 succ); pick_up_the_black_bowl_on_the_ramekin_and_pla seen_1 (1 succ); pick_up_the_black_bowl_on_the_ramekin_and_pla seen_3 (1 succ); pick_up_the_black_bowl_on_the_ramekin_and_pla seen_0 (1 succ); pick_up_the_black_bowl_on_the_ramekin_and_pla seen_4 (1 succ); pick_up_the_black_bowl_on_the_ramekin_and_pla seen_2 (1 succ) |
| test-fold (task AND test-fold references) | entering | 427 |


Successes alarmed by the same rule (any call), and the timer:


| variant | outcome | subset | n | n alarmed | % alarmed (band) | % running at timer | % band OR timer |
|---|---|---|---|---|---|---|---|
| in-sample (task references; Table E) | success | all successes | 3273 | 364 | 11.1 | 7.2 | 15.2 |
| in-sample (task references; Table E) | success | with >= 1 failed grasp attempt | 321 | 110 | 34.3 | 39.9 | 50.2 |
| in-sample (task references; Table E) | success | without a failed grasp attempt | 2952 | 254 | 8.6 | 3.7 | 11.4 |
| in-sample (task references; Table E) | success | with >= 1 failed attempt, post-grasp re-closures excluded | 220 | 101 | 45.9 | 51.4 | 63.6 |
| in-sample (task references; Table E) | success | without such an attempt (post-grasp re-closures excluded) | 3053 | 263 | 8.6 | 4.0 | 11.7 |
| in-sample (task references; Table E) | success | >= 1 failed attempt: first band alarm before c0 / at or after c0 / at or after c0 and before the timer | 321 | 28 / 82 / 82 | 8.7 / 25.5 / 25.5 |  |  |
| in-sample (task references; Table E) | failure | >= 1 failed attempt: first band alarm before c0 / at or after c0 / at or after c0 and before the timer | 430 | 101 / 224 / 223 | 23.5 / 52.1 / 51.9 |  |  |
| in-sample (task references; Table E) | success | >= 1 failed attempt [post-grasp re-closures excluded]: first band alarm before c0 / at or after c0 / at or after c0 and before the timer | 220 | 20 / 81 / 81 | 9.1 / 36.8 / 36.8 |  |  |
| in-sample (task references; Table E) | failure | >= 1 failed attempt [post-grasp re-closures excluded]: first band alarm before c0 / at or after c0 / at or after c0 and before the timer | 399 | 96 / 221 / 220 | 24.1 / 55.4 / 55.1 |  |  |
| test-fold (task AND test-fold references) | success | all successes | 3207 | 480 | 15.0 | 7.1 | 19.0 |
| test-fold (task AND test-fold references) | success | with >= 1 failed grasp attempt | 300 | 110 | 36.7 | 40.3 | 52.3 |
| test-fold (task AND test-fold references) | success | without a failed grasp attempt | 2907 | 370 | 12.7 | 3.6 | 15.5 |
| test-fold (task AND test-fold references) | success | with >= 1 failed attempt, post-grasp re-closures excluded | 206 | 96 | 46.6 | 51.5 | 64.6 |
| test-fold (task AND test-fold references) | success | without such an attempt (post-grasp re-closures excluded) | 3001 | 384 | 12.8 | 4.0 | 15.8 |
| test-fold (task AND test-fold references) | success | >= 1 failed attempt: first band alarm before c0 / at or after c0 / at or after c0 and before the timer | 300 | 42 / 68 / 68 | 14.0 / 22.7 / 22.7 |  |  |
| test-fold (task AND test-fold references) | failure | >= 1 failed attempt: first band alarm before c0 / at or after c0 / at or after c0 and before the timer | 355 | 84 / 166 / 166 | 23.7 / 46.8 / 46.8 |  |  |
| test-fold (task AND test-fold references) | success | >= 1 failed attempt [post-grasp re-closures excluded]: first band alarm before c0 / at or after c0 / at or after c0 and before the timer | 206 | 30 / 66 / 66 | 14.6 / 32.0 / 32.0 |  |  |
| test-fold (task AND test-fold references) | failure | >= 1 failed attempt [post-grasp re-closures excluded]: first band alarm before c0 / at or after c0 / at or after c0 and before the timer | 328 | 77 / 162 / 162 | 23.5 / 49.4 / 49.4 |  |  |


For the last rows of each variant the cells are counts and % of the subset: first band alarm before c0 / at or after c0 / at or after c0 and before the timer (c0 = call of the first failed attempt).


## Reading (numbers only)

* **A.** 326 of 3278 successes (9.9 %) and 518 of 722 failures (71.7 %) contain a failed grasp attempt by the label definition; P(failure | >= 1 attempt) = 61.4 %, so 38.6 % of these rollouts succeed (the reviewer's 9.9 % / 39 %), against P(failure | none) = 6.5 %. 68 of the 326 successes have their first 'failed attempt' in the last two calls of the episode (libero_object: 58); these are close commands around the final release (see Definitions). Without such post-grasp re-closures: 225 successes (6.9 %) and 486 failures (67.3 %), P(failure | >= 1) = 68.4 %. Failures repeat the attempt more often (median 2 vs 1 attempts; 5 or more: 130 of 722 failures vs 12 of 3278 successes). The first attempt comes at a median of 69 steps in failures and 71 in successes (68 vs 66 without re-closures). Slips, drops and wrong-object / fixture contacts are rare in successes (0.2-0.7 % each) and P(failure | with) is 79-92 % for each of them.

* **B, after the event.** Conditioned on a first failed attempt, eventual failures and eventual successes of the same task are separated with AUROC 60-69 at k = +1..+3 calls (0.5-1.5 s; all scores, label definition), e.g. STAC-Single 64.2 [57.6, 70.3] at k = +1, band z 62.2 [54.8, 68.7]. Without post-grasp re-closures the range is 52-67: band z 54.9 [46.7, 62.4], increment 54.2 [46.2, 61.3], per-call tce 52.3 [44.9, 59.0] at k = +1. At the same calls, conditioned failures against ALL successes still running (R2) give 85-93 for tce, STAC-Single, band z and the two ActProbe variants, and all failures against all successes (R1) 77-82. For these five scores the conditioned AUROC is 22-30 points below R2 at k = +1..+3 (label definition; 26-39 without re-closures). At k = +5 and +8 (2.5 and 4 s) the conditioned AUROC is 74-85 (71-84 without re-closures; SAFE-MLP 64.0 / 67.7); the successes still running at these offsets are those that have not finished 2.5-4 s after their first failed attempt (counts in B1/B2).

* **B, before the event and across scores.** At k = -3..-1 the conditioned AUROC is 54-65 (label definition) and 54-63 without re-closures; the lower interval ends of these cells are 47-59. At k = -3..-1 (label definition) the ActProbe variants and SAFE-LSTM give 59-65, cumulative STAC-Single 54-56 and band z 60-62; at k >= +1 all scores except SAFE-MLP and the tce running max are within 61-69 (k = +1..+3) and 73-85 (k = +5, +8). The intervals are per score, not for differences between scores. Pairing within the test fold (B4) changes a cell by at most 2.4 points (about 4-5 times fewer pairs); pooling across tasks (B5) changes band z by -4.6 to +3.0 and the percentile by -13.2 to -2.5 points relative to within-task pairs.

* **C.** The number of further failed attempts within c0..c0+k does not separate the groups for k <= +3 (49.4, 50.7, 52.3 at k = +1, +2, +3) and reaches 56.5 / 63.2 at k = +5 / +8. Restricted to rollouts with exactly one failed attempt in the episode the increment gives 64.8 / 71.6 / 74.1 at k = +1 / +2 / +3 (about 104 failures and 73 successes; intervals about +-11), without re-closures 58.9 / 69.9 / 75.7; the causal restriction (no further attempt yet) gives 61.1 / 64.6 / 68.7. The time of the first attempt itself: within-task AUROC 51.0 [44.9, 57.3] (label definition) and 57.7 [50.6, 65.4] (re-closures excluded).

* **D.** The in-sample band reproduces Table E: 510 failures, 24 / 43 / 33 % (before the event / event..timer / not before the timer; the last = 0.8 % alarmed at or after the timer + 32.4 % never alarmed), excess over chance 14.5 [10.9, 18.3] points. Test-fold references: 427 failures, 25 / 36 / 39 %, excess 11.8 [7.8, 16.0]. The same rule alarms 34.3 % of the 321 successes with a failed attempt and 8.6 % of the 2952 without (45.9 % of 220 with re-closures excluded); 39.9 % of the successes with a failed attempt also run past the timer. Among rollouts with a failed attempt, the first band alarm falls at or after the attempt's call and before the timer in 51.9 % of failures and 25.5 % of successes (in-sample; 55.1 vs 36.8 % without re-closures; test-fold 46.8 vs 22.7 %).
