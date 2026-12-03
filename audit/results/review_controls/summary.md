# Review controls C1-C8 (SmolVLA, LIBERO-10) -- built 2026-11-21 05:32

> **Caution (lead, 2026-11-21).** The paragraphs headed "Reading." below are fixed text written on 2026-11-19 from the results before the GPU-0 re-run; this script does not recompute the numbers they quote. The TABLES are rebuilt from the valid data and are what the paper drafts use (e.g. C1 at 0.1 mm: text 8.1 / 57.6, table 8.4 / 57.3; C2: text 51.1 / 12.7 and -2.0, table 48.6 / 8.8 and +0.7; C6: text 15.2 %, rebuilt 15.8 %). Read the tables.

Official versions of the outside reviewer's quick controls (scratch/review_r5/) plus the additional controls requested by the lead. Built by [exp-V3] with scripts/review_controls_*.py (CPU only, read-only on results/, data/, scripts/; temporary files in scratch/v3/). Run order: review_controls_settle_extract.py, review_controls_gate.py (C1), review_controls_decision.py (C2), review_controls_tables.py (C3, C7, C8), review_controls_settle.py (C4, C5), review_controls_diverge.py (C6), review_controls_summary.py.

Common conventions. Scenes = the 500 LIBERO-10 (task, initial state) cells. E = exact replicates of a scene (seeds 0, 2-5; plus seed 1 in the five LIVING_ROOM tasks, results/rep/episodes.csv in_E). Campaign 4 = the seed-0 episode of every scene re-run with every movable object displaced by delta (0, 0.1, 1, 3, 10 mm). Bootstrap: 2,000 resamples of results/rep (rep_common.boot_weights, seed 20261118); [init] = scenes resampled within task, [task] = tasks resampled; 95 % percentile intervals; ratios of sums. Every section states the reproduced number it was checked against before the new table. No interpretation beyond the numbers; where a definition was ambiguous the choice is stated in the section.

## C1. Replicate start gate under displacement

History = outcomes of exact replicates of the ORIGINAL scene with other noise seeds (H2 = seeds 2, 3; H4 = seeds 2-5); decision episode = the campaign-4 episode of that scene at displacement delta (noise seed 0; 500 scenes per level); reference row = the campaign-1 seed-0 recording (the undisplaced original). Rule '>= j of h failed' refuses the decision episode. Successes refused % = refused successes / successes; failures avoided % = refused failures / failures (count) or refused failing time / failing time (env steps); charged = the h history attempts count as executed and never stopped (their successes and their failing time join the denominators). Intervals: 95 % bootstrap over scenes within task (2,000; results/rep resamples) [init]; the csv also has [task]. Task-only = history from another scene of the same task drawn at random (own scene excluded), exact expectation over the draw. Script scripts/review_controls_gate.py.

**Reproduction checks.** (1) Failure rate per level 0 (re-run) 29.2 % (S0: 29.2), 0.1 mm 28.6 % (S0: 28.6), 1 mm 29.2 % (S0: 29.2), 3 mm 28.6 % (S0: 28.6), 10 mm 32.4 % (S0: 32.4). (2) The same code with history = seeds 0, 2 and decisions = seeds 3-5 against results/rep A6 h = 2: j = 2: ours 4.6 / 52.5 (charged 2.7 / 32.4), A6 4.6 / 52.5 (charged 2.7 / 32.4); j = 1: ours 19.0 / 84.2 (charged 11.2 / 52.0), A6 19.0 / 84.2 (charged 11.2 / 52.0). (3) H4 AUROC of k vs results/perturb S4 m = 4 (same score): 0 (re-run) 83.8 vs 83.8 [init 79.4, 87.8 vs 79.4, 87.8]; 0.1 mm 83.0 vs 83.0 [init 78.2, 87.6 vs 78.2, 87.6]; 1 mm 76.5 vs 76.5 [init 71.4, 81.3 vs 71.4, 81.3]; 3 mm 65.5 vs 65.5 [init 59.8, 71.3 vs 59.8, 71.3]; 10 mm 62.9 vs 62.9 [init 56.9, 68.4 vs 56.9, 68.4]; ref: c1 seed-0 recording 83.8 vs 83.8 [init 79.4, 87.8 vs 79.4, 87.8]. Campaign-4 failures: length 500-500 env steps (n = 740), so the count and failing-time versions coincide.


**Main table.** cells = point [init 95 %].

| history | decision episode | rule | decision succ / fail | refused succ / fail | successes refused % | failures avoided % (count) | failing time avoided % | charged: successes refused % | charged: failing time avoided % | task-only: succ refused / fail avoided % |
|---|---|---|---|---|---|---|---|---|---|---|
| H2 (seeds 2, 3) | 0 (re-run) | >= 2 of 2 failed | 354 / 146 | 27 / 85 | 7.6 [5.1, 10.5] | 58.2 [50.3, 66.2] | 58.2 [50.3, 66.2] | 2.6 [1.7, 3.7] | 18.3 [16.0, 20.4] | 18.5 / 31.8 |
| H2 (seeds 2, 3) | 0 (re-run) | >= 1 of 2 failed | 354 / 146 | 85 / 121 | 24.0 [19.9, 28.2] | 82.9 [76.7, 88.8] | 82.9 [76.7, 88.8] | 8.2 [6.6, 9.9] | 26.1 [23.9, 28.1] | 35.3 / 55.6 |
| H2 (seeds 2, 3) | 0.1 mm | >= 2 of 2 failed | 357 / 143 | 30 / 82 | 8.4 [5.7, 11.4] | 57.3 [49.6, 65.9] | 57.3 [49.6, 65.9] | 2.9 [1.9, 4.0] | 17.8 [15.6, 20.0] | 17.9 / 33.6 |
| H2 (seeds 2, 3) | 0.1 mm | >= 1 of 2 failed | 357 / 143 | 85 / 121 | 23.8 [19.5, 27.9] | 84.6 [78.5, 90.2] | 84.6 [78.5, 90.2] | 8.2 [6.6, 9.8] | 26.2 [24.0, 28.4] | 34.3 / 58.5 |
| H2 (seeds 2, 3) | 1 mm | >= 2 of 2 failed | 354 / 146 | 30 / 82 | 8.5 [5.7, 11.6] | 56.2 [48.2, 64.1] | 56.2 [48.2, 64.1] | 2.9 [1.9, 4.0] | 17.7 [15.4, 20.0] | 18.6 / 31.6 |
| H2 (seeds 2, 3) | 1 mm | >= 1 of 2 failed | 354 / 146 | 90 / 116 | 25.4 [21.2, 29.7] | 79.5 [72.7, 85.7] | 79.5 [72.7, 85.7] | 8.7 [7.1, 10.4] | 25.0 [22.7, 27.1] | 35.4 / 55.4 |
| H2 (seeds 2, 3) | 3 mm | >= 2 of 2 failed | 357 / 143 | 46 / 66 | 12.9 [9.7, 16.4] | 46.2 [37.9, 54.5] | 46.2 [37.9, 54.5] | 4.4 [3.3, 5.7] | 14.3 [11.9, 16.6] | 18.4 / 32.3 |
| H2 (seeds 2, 3) | 3 mm | >= 1 of 2 failed | 357 / 143 | 105 / 101 | 29.4 [25.1, 33.7] | 70.6 [63.2, 78.1] | 70.6 [63.2, 78.1] | 10.1 [8.4, 11.9] | 21.9 [19.4, 24.2] | 34.8 / 57.1 |
| H2 (seeds 2, 3) | 10 mm | >= 2 of 2 failed | 338 / 162 | 41 / 71 | 12.1 [8.9, 15.6] | 43.8 [36.3, 51.4] | 43.8 [36.3, 51.4] | 4.0 [2.9, 5.3] | 14.8 [12.6, 17.0] | 17.9 / 31.7 |
| H2 (seeds 2, 3) | 10 mm | >= 1 of 2 failed | 338 / 162 | 102 / 104 | 30.2 [25.7, 34.7] | 64.2 [56.9, 71.6] | 64.2 [56.9, 71.6] | 10.0 [8.3, 11.8] | 21.7 [19.2, 23.9] | 34.2 / 55.9 |
| H2 (seeds 2, 3) | ref: c1 seed-0 recording | >= 2 of 2 failed | 354 / 146 | 27 / 85 | 7.6 [5.1, 10.5] | 58.2 [50.3, 66.2] | 58.2 [50.3, 66.2] | 2.6 [1.7, 3.7] | 18.3 [16.0, 20.4] | 18.5 / 31.8 |
| H2 (seeds 2, 3) | ref: c1 seed-0 recording | >= 1 of 2 failed | 354 / 146 | 85 / 121 | 24.0 [19.9, 28.2] | 82.9 [76.7, 88.8] | 82.9 [76.7, 88.8] | 8.2 [6.6, 9.9] | 26.1 [23.9, 28.1] | 35.3 / 55.6 |
| H4 (seeds 2-5) | 0 (re-run) | >= 1 of 4 failed | 354 / 146 | 106 / 137 | 29.9 [25.5, 34.3] | 93.8 [90.0, 97.4] | 93.8 [90.0, 97.4] | 6.2 [5.2, 7.3] | 17.3 [15.9, 18.8] | 41.4 / 66.1 |
| H4 (seeds 2-5) | 0 (re-run) | >= 2 of 4 failed | 354 / 146 | 62 / 121 | 17.5 [13.8, 21.4] | 82.9 [77.1, 88.6] | 82.9 [77.1, 88.6] | 3.6 [2.8, 4.5] | 15.3 [13.9, 16.6] | 30.4 / 51.7 |
| H4 (seeds 2-5) | 0 (re-run) | >= 3 of 4 failed | 354 / 146 | 37 / 97 | 10.5 [7.5, 13.6] | 66.4 [58.3, 73.7] | 66.4 [58.3, 73.7] | 2.2 [1.5, 2.9] | 12.3 [10.9, 13.6] | 22.0 / 38.4 |
| H4 (seeds 2-5) | 0 (re-run) | >= 4 of 4 failed | 354 / 146 | 12 / 72 | 3.4 [1.7, 5.4] | 49.3 [41.5, 57.4] | 49.3 [41.5, 57.4] | 0.7 [0.3, 1.1] | 9.1 [7.7, 10.4] | 13.5 / 24.7 |
| H4 (seeds 2-5) | 0.1 mm | >= 1 of 4 failed | 357 / 143 | 108 / 135 | 30.3 [25.7, 34.4] | 94.4 [90.5, 97.8] | 94.4 [90.5, 97.8] | 6.3 [5.2, 7.3] | 17.2 [15.8, 18.6] | 40.1 / 69.7 |
| H4 (seeds 2-5) | 0.1 mm | >= 2 of 4 failed | 357 / 143 | 61 / 122 | 17.1 [13.3, 21.0] | 85.3 [79.7, 90.7] | 85.3 [79.7, 90.7] | 3.6 [2.7, 4.5] | 15.5 [14.2, 16.8] | 29.4 / 54.5 |
| H4 (seeds 2-5) | 0.1 mm | >= 3 of 4 failed | 357 / 143 | 37 / 97 | 10.4 [7.3, 13.4] | 67.8 [59.7, 75.3] | 67.8 [59.7, 75.3] | 2.2 [1.5, 2.8] | 12.3 [11.0, 13.6] | 21.1 / 41.0 |
| H4 (seeds 2-5) | 0.1 mm | >= 4 of 4 failed | 357 / 143 | 15 / 69 | 4.2 [2.3, 6.3] | 48.3 [39.9, 56.6] | 48.3 [39.9, 56.6] | 0.9 [0.5, 1.3] | 8.8 [7.3, 10.1] | 13.0 / 26.4 |
| H4 (seeds 2-5) | 1 mm | >= 1 of 4 failed | 354 / 146 | 115 / 128 | 32.5 [28.2, 36.7] | 87.7 [82.2, 92.4] | 87.7 [82.2, 92.4] | 6.7 [5.7, 7.8] | 16.2 [14.6, 17.7] | 41.5 / 65.8 |
| H4 (seeds 2-5) | 1 mm | >= 2 of 4 failed | 354 / 146 | 75 / 108 | 21.2 [17.1, 25.3] | 74.0 [67.1, 80.7] | 74.0 [67.1, 80.7] | 4.4 [3.5, 5.4] | 13.7 [12.2, 15.0] | 30.6 / 51.1 |
| H4 (seeds 2-5) | 1 mm | >= 3 of 4 failed | 354 / 146 | 45 / 89 | 12.7 [9.4, 16.1] | 61.0 [53.2, 69.0] | 61.0 [53.2, 69.0] | 2.6 [1.9, 3.4] | 11.3 [9.9, 12.6] | 22.0 / 38.4 |
| H4 (seeds 2-5) | 1 mm | >= 4 of 4 failed | 354 / 146 | 19 / 65 | 5.4 [3.2, 7.7] | 44.5 [37.1, 52.6] | 44.5 [37.1, 52.6] | 1.1 [0.6, 1.6] | 8.2 [6.8, 9.6] | 13.6 / 24.4 |
| H4 (seeds 2-5) | 3 mm | >= 1 of 4 failed | 357 / 143 | 130 / 113 | 36.4 [32.0, 40.7] | 79.0 [72.7, 85.5] | 79.0 [72.7, 85.5] | 7.6 [6.5, 8.8] | 14.4 [12.8, 15.9] | 40.8 / 68.0 |
| H4 (seeds 2-5) | 3 mm | >= 2 of 4 failed | 357 / 143 | 86 / 97 | 24.1 [20.0, 28.4] | 67.8 [60.4, 75.4] | 67.8 [60.4, 75.4] | 5.0 [4.0, 6.1] | 12.3 [10.8, 13.8] | 30.2 / 52.5 |
| H4 (seeds 2-5) | 3 mm | >= 3 of 4 failed | 357 / 143 | 58 / 76 | 16.2 [12.5, 20.2] | 53.1 [45.2, 61.6] | 53.1 [45.2, 61.6] | 3.4 [2.6, 4.3] | 9.7 [8.2, 11.1] | 21.8 / 39.3 |
| H4 (seeds 2-5) | 3 mm | >= 4 of 4 failed | 357 / 143 | 30 / 54 | 8.4 [5.7, 11.3] | 37.8 [29.9, 46.3] | 37.8 [29.9, 46.3] | 1.8 [1.2, 2.4] | 6.9 [5.5, 8.3] | 13.6 / 24.9 |
| H4 (seeds 2-5) | 10 mm | >= 1 of 4 failed | 338 / 162 | 123 / 120 | 36.4 [31.8, 40.8] | 74.1 [67.6, 80.4] | 74.1 [67.6, 80.4] | 7.3 [6.1, 8.4] | 14.9 [13.2, 16.4] | 40.0 / 66.5 |
| H4 (seeds 2-5) | 10 mm | >= 2 of 4 failed | 338 / 162 | 84 / 99 | 24.9 [20.9, 29.1] | 61.1 [53.8, 68.4] | 61.1 [53.8, 68.4] | 5.0 [4.0, 6.0] | 12.3 [10.7, 13.7] | 29.4 / 51.6 |
| H4 (seeds 2-5) | 10 mm | >= 3 of 4 failed | 338 / 162 | 53 / 81 | 15.7 [12.2, 19.3] | 50.0 [42.4, 57.8] | 50.0 [42.4, 57.8] | 3.1 [2.3, 4.0] | 10.0 [8.5, 11.4] | 21.2 / 38.6 |
| H4 (seeds 2-5) | 10 mm | >= 4 of 4 failed | 338 / 162 | 27 / 57 | 8.0 [5.3, 11.1] | 35.2 [28.0, 42.5] | 35.2 [28.0, 42.5] | 1.6 [1.0, 2.3] | 7.1 [5.7, 8.4] | 13.1 / 24.6 |
| H4 (seeds 2-5) | ref: c1 seed-0 recording | >= 1 of 4 failed | 354 / 146 | 106 / 137 | 29.9 [25.5, 34.3] | 93.8 [90.0, 97.4] | 93.8 [90.0, 97.4] | 6.2 [5.2, 7.3] | 17.3 [15.9, 18.8] | 41.4 / 66.1 |
| H4 (seeds 2-5) | ref: c1 seed-0 recording | >= 2 of 4 failed | 354 / 146 | 62 / 121 | 17.5 [13.8, 21.4] | 82.9 [77.1, 88.6] | 82.9 [77.1, 88.6] | 3.6 [2.8, 4.5] | 15.3 [13.9, 16.6] | 30.4 / 51.7 |
| H4 (seeds 2-5) | ref: c1 seed-0 recording | >= 3 of 4 failed | 354 / 146 | 37 / 97 | 10.5 [7.5, 13.6] | 66.4 [58.3, 73.7] | 66.4 [58.3, 73.7] | 2.2 [1.5, 2.9] | 12.3 [10.9, 13.6] | 22.0 / 38.4 |
| H4 (seeds 2-5) | ref: c1 seed-0 recording | >= 4 of 4 failed | 354 / 146 | 12 / 72 | 3.4 [1.7, 5.4] | 49.3 [41.5, 57.4] | 49.3 [41.5, 57.4] | 0.7 [0.3, 1.1] | 9.1 [7.7, 10.4] | 13.5 / 24.7 |


**Same-task AUROC of the history count k for the decision episode** (point [init]; [task] separately; task-only = expectation over a random other scene of the same task).

| history | decision episode | episodes | same-task pairs | AUROC % [init] | [task] | task-only AUROC % [init] |
|---|---|---|---|---|---|---|
| H2 (seeds 2, 3) | 0 (re-run) | 500 | 4254 | 78.4 [73.3, 82.9] | [73.3, 86.1] | 49.4 [49.3, 49.5] |
| H2 (seeds 2, 3) | 0.1 mm | 500 | 3867 | 78.4 [73.2, 83.4] | [68.9, 86.1] | 49.4 [49.3, 49.5] |
| H2 (seeds 2, 3) | 1 mm | 500 | 4256 | 75.6 [70.6, 80.4] | [70.4, 79.9] | 49.5 [49.4, 49.6] |
| H2 (seeds 2, 3) | 3 mm | 500 | 4099 | 64.1 [58.6, 69.8] | [59.8, 69.7] | 49.7 [49.6, 49.8] |
| H2 (seeds 2, 3) | 10 mm | 500 | 4390 | 61.8 [56.1, 67.1] | [53.3, 68.8] | 49.8 [49.7, 49.9] |
| H2 (seeds 2, 3) | ref: c1 seed-0 recording | 500 | 4254 | 78.4 [73.3, 82.9] | [73.3, 86.1] | 49.4 [49.3, 49.5] |
| H4 (seeds 2-5) | 0 (re-run) | 500 | 4254 | 83.8 [79.4, 87.8] | [78.6, 90.3] | 49.3 [49.2, 49.4] |
| H4 (seeds 2-5) | 0.1 mm | 500 | 3867 | 83.0 [78.2, 87.6] | [74.9, 91.2] | 49.3 [49.2, 49.4] |
| H4 (seeds 2-5) | 1 mm | 500 | 4256 | 76.5 [71.4, 81.3] | [69.3, 80.9] | 49.5 [49.4, 49.6] |
| H4 (seeds 2-5) | 3 mm | 500 | 4099 | 65.5 [59.8, 71.3] | [59.7, 72.8] | 49.7 [49.6, 49.8] |
| H4 (seeds 2-5) | 10 mm | 500 | 4390 | 62.9 [56.9, 68.4] | [52.3, 70.6] | 49.7 [49.6, 49.9] |
| H4 (seeds 2-5) | ref: c1 seed-0 recording | 500 | 4254 | 83.8 [79.4, 87.8] | [78.6, 90.3] | 49.3 [49.2, 49.4] |


**Task-only reference** (history of a random other scene of the same task; exact expectation; [init] = bootstrap of the expectation over the decision scenes, the other-scene pool held fixed). Last column: scene history minus task-only, failures avoided / successes refused, points.

| history | decision episode | rule | successes refused % | failures avoided % (count) | failing time avoided % | scene - task-only (avoided / refused) |
|---|---|---|---|---|---|---|
| H2 (seeds 2, 3) | 0 (re-run) | >= 2 of 2 failed | 18.5 [17.6, 19.4] | 31.8 [30.1, 33.5] | 31.8 [30.1, 33.5] | +26.5 / -10.9 |
| H2 (seeds 2, 3) | 0 (re-run) | >= 1 of 2 failed | 35.3 [33.9, 36.5] | 55.6 [53.0, 58.1] | 55.6 [53.0, 58.1] | +27.3 / -11.3 |
| H2 (seeds 2, 3) | 0.1 mm | >= 2 of 2 failed | 17.9 [17.0, 18.7] | 33.6 [31.9, 35.4] | 33.6 [31.9, 35.4] | +23.7 / -9.5 |
| H2 (seeds 2, 3) | 0.1 mm | >= 1 of 2 failed | 34.3 [32.8, 35.5] | 58.5 [56.0, 61.1] | 58.5 [56.0, 61.1] | +26.1 / -10.5 |
| H2 (seeds 2, 3) | 1 mm | >= 2 of 2 failed | 18.6 [17.7, 19.5] | 31.6 [29.8, 33.4] | 31.6 [29.8, 33.4] | +24.6 / -10.1 |
| H2 (seeds 2, 3) | 1 mm | >= 1 of 2 failed | 35.4 [34.0, 36.6] | 55.4 [52.9, 57.9] | 55.4 [52.9, 57.9] | +24.1 / -9.9 |
| H2 (seeds 2, 3) | 3 mm | >= 2 of 2 failed | 18.4 [17.5, 19.3] | 32.3 [30.6, 34.0] | 32.3 [30.6, 34.0] | +13.8 / -5.5 |
| H2 (seeds 2, 3) | 3 mm | >= 1 of 2 failed | 34.8 [33.5, 36.1] | 57.1 [54.6, 59.6] | 57.1 [54.6, 59.6] | +13.5 / -5.4 |
| H2 (seeds 2, 3) | 10 mm | >= 2 of 2 failed | 17.9 [16.9, 18.9] | 31.7 [30.0, 33.4] | 31.7 [30.0, 33.4] | +12.1 / -5.8 |
| H2 (seeds 2, 3) | 10 mm | >= 1 of 2 failed | 34.2 [32.6, 35.5] | 55.9 [53.5, 58.4] | 55.9 [53.5, 58.4] | +8.3 / -4.0 |
| H2 (seeds 2, 3) | ref: c1 seed-0 recording | >= 2 of 2 failed | 18.5 [17.6, 19.4] | 31.8 [30.1, 33.5] | 31.8 [30.1, 33.5] | +26.5 / -10.9 |
| H2 (seeds 2, 3) | ref: c1 seed-0 recording | >= 1 of 2 failed | 35.3 [33.9, 36.5] | 55.6 [53.0, 58.1] | 55.6 [53.0, 58.1] | +27.3 / -11.3 |
| H4 (seeds 2-5) | 0 (re-run) | >= 1 of 4 failed | 41.4 [39.7, 42.9] | 66.1 [62.9, 69.2] | 66.1 [62.9, 69.2] | +27.7 / -11.4 |
| H4 (seeds 2-5) | 0 (re-run) | >= 2 of 4 failed | 30.4 [28.9, 31.7] | 51.7 [49.0, 54.3] | 51.7 [49.0, 54.3] | +31.2 / -12.9 |
| H4 (seeds 2-5) | 0 (re-run) | >= 3 of 4 failed | 22.0 [20.8, 23.0] | 38.4 [36.3, 40.6] | 38.4 [36.3, 40.6] | +28.0 / -11.6 |
| H4 (seeds 2-5) | 0 (re-run) | >= 4 of 4 failed | 13.5 [12.7, 14.3] | 24.7 [23.2, 26.4] | 24.7 [23.2, 26.4] | +24.6 / -10.1 |
| H4 (seeds 2-5) | 0.1 mm | >= 1 of 4 failed | 40.1 [38.5, 41.7] | 69.7 [66.7, 72.9] | 69.7 [66.7, 72.9] | +24.7 / -9.9 |
| H4 (seeds 2-5) | 0.1 mm | >= 2 of 4 failed | 29.4 [28.0, 30.7] | 54.5 [51.8, 57.2] | 54.5 [51.8, 57.2] | +30.8 / -12.3 |
| H4 (seeds 2-5) | 0.1 mm | >= 3 of 4 failed | 21.1 [20.0, 22.2] | 41.0 [38.9, 43.2] | 41.0 [38.9, 43.2] | +26.9 / -10.8 |
| H4 (seeds 2-5) | 0.1 mm | >= 4 of 4 failed | 13.0 [12.2, 13.7] | 26.4 [24.8, 28.1] | 26.4 [24.8, 28.1] | +21.9 / -8.8 |
| H4 (seeds 2-5) | 1 mm | >= 1 of 4 failed | 41.5 [39.8, 43.1] | 65.8 [62.7, 68.9] | 65.8 [62.7, 68.9] | +21.9 / -9.0 |
| H4 (seeds 2-5) | 1 mm | >= 2 of 4 failed | 30.6 [29.2, 31.9] | 51.1 [48.5, 53.6] | 51.1 [48.5, 53.6] | +22.9 / -9.4 |
| H4 (seeds 2-5) | 1 mm | >= 3 of 4 failed | 22.0 [20.9, 23.1] | 38.4 [36.2, 40.6] | 38.4 [36.2, 40.6] | +22.6 / -9.3 |
| H4 (seeds 2-5) | 1 mm | >= 4 of 4 failed | 13.6 [12.8, 14.4] | 24.4 [22.8, 26.1] | 24.4 [22.8, 26.1] | +20.1 / -8.3 |
| H4 (seeds 2-5) | 3 mm | >= 1 of 4 failed | 40.8 [39.2, 42.4] | 68.0 [64.9, 71.0] | 68.0 [64.9, 71.0] | +11.0 / -4.4 |
| H4 (seeds 2-5) | 3 mm | >= 2 of 4 failed | 30.2 [28.8, 31.5] | 52.5 [49.9, 55.1] | 52.5 [49.9, 55.1] | +15.3 / -6.1 |
| H4 (seeds 2-5) | 3 mm | >= 3 of 4 failed | 21.8 [20.6, 22.8] | 39.3 [37.2, 41.5] | 39.3 [37.2, 41.5] | +13.8 / -5.5 |
| H4 (seeds 2-5) | 3 mm | >= 4 of 4 failed | 13.6 [12.7, 14.3] | 24.9 [23.3, 26.5] | 24.9 [23.3, 26.5] | +12.9 / -5.2 |
| H4 (seeds 2-5) | 10 mm | >= 1 of 4 failed | 40.0 [38.1, 41.7] | 66.5 [63.6, 69.6] | 66.5 [63.6, 69.6] | +7.5 / -3.6 |
| H4 (seeds 2-5) | 10 mm | >= 2 of 4 failed | 29.4 [27.8, 30.8] | 51.6 [49.1, 54.1] | 51.6 [49.1, 54.1] | +9.5 / -4.5 |
| H4 (seeds 2-5) | 10 mm | >= 3 of 4 failed | 21.2 [19.9, 22.3] | 38.6 [36.5, 40.7] | 38.6 [36.5, 40.7] | +11.4 / -5.5 |
| H4 (seeds 2-5) | 10 mm | >= 4 of 4 failed | 13.1 [12.2, 13.9] | 24.6 [23.0, 26.1] | 24.6 [23.0, 26.1] | +10.6 / -5.1 |
| H4 (seeds 2-5) | ref: c1 seed-0 recording | >= 1 of 4 failed | 41.4 [39.7, 42.9] | 66.1 [62.9, 69.2] | 66.1 [62.9, 69.2] | +27.7 / -11.4 |
| H4 (seeds 2-5) | ref: c1 seed-0 recording | >= 2 of 4 failed | 30.4 [28.9, 31.7] | 51.7 [49.0, 54.3] | 51.7 [49.0, 54.3] | +31.2 / -12.9 |
| H4 (seeds 2-5) | ref: c1 seed-0 recording | >= 3 of 4 failed | 22.0 [20.8, 23.0] | 38.4 [36.3, 40.6] | 38.4 [36.3, 40.6] | +28.0 / -11.6 |
| H4 (seeds 2-5) | ref: c1 seed-0 recording | >= 4 of 4 failed | 13.5 [12.7, 14.3] | 24.7 [23.2, 26.4] | 24.7 [23.2, 26.4] | +24.6 / -10.1 |


Reviewer's quick numbers (scratch/review_r5/perturb_gate.py, H2, 'both failed'; failures avoided % / successes refused %) against this script:

| delta | reviewer | this script |
|---|---|---|
| 0 (re-run) | 58.2 / 7.6 | 58.2 / 7.6 |
| 3 mm | 46.2 / 12.9 | 46.2 / 12.9 |
| 10 mm | 43.8 / 12.1 | 43.8 / 12.1 |

**Reading.** With the two-attempt history (seeds 2, 3) and the rule 'both failed', the gate refuses 7.6 % of the successes and avoids 58.2 % of the failures at delta = 0; 8.1 / 57.6 at 0.1 mm, 8.5 / 56.2 at 1 mm, 12.9 / 46.2 at 3 mm, 12.1 / 43.8 at 10 mm. The same-task AUROC of the history count falls from 78.9 (delta = 0) to 64.3 (3 mm) and 62.0 (10 mm); the task-only reference stays at 49.4-49.8 (slightly below 50 because the own scene is excluded from the draw) and refuses about 18 % of successes for about 32 % of failures avoided at every delta (17.7-18.6 % / 31.6-34.0 %). With four attempts (seeds 2-5) and '>= 3 of 4', 10.2 / 67.1 at delta = 0 and 15.4 / 50.6 at 10 mm. Charged (history attempts counted as executed), the same rules give 2.6 / 18.3 (H2, both failed, delta = 0) and 2.1 / 12.4 (H4, >= 3 of 4, delta = 0). Every campaign-4 failure runs 500 env steps, so count and failing-time weighting give identical numbers. The reviewer's three quick numbers are reproduced exactly; the intervals are new.


## C2. Like-for-like decision comparison over all five attempts of a scene

Inputs, folds, grids, per-fold validation selection and thresholds of results/rep_decision (imported unchanged from scripts/rep_decision.py; nothing re-selected). Attempts in time order: 1 = seed 0, 2 = seed 2, 3-5 = seeds 3, 4, 5; all 2,500 attempts of the 500 test scenes (each scene is a test scene once). (i) the monitor (R1b = task gate + STAC-Single OR timer; R1 = STAC-Single alone) on all five attempts. (ii) the same monitor on attempts 1-2, then on attempts 3-5 the selected R3 (replicate gate on the two earlier outcomes, then task gate + STAC-Single OR timer) or, extra row, R4 (per-history-count STAC threshold OR timer). **Charging of the two history attempts:** they are executed under the monitor exactly as in (i): a history failure stopped by the monitor saves its remaining time, a history success stopped by the monitor is a lost success, and both are in the denominators. History count used by the gate of attempts 3-5: (ii-a) true outcomes of attempts 1-2 (rep_decision's k; optimistic when the monitor stopped a history attempt, whose outcome would then be unknown); (ii-b) observed non-successes of attempts 1-2 (failed or stopped; deployable). Thresholds of R3 / R4 are those calibrated with the true k. Metrics: failing time saved % = sum over failures of (L - min(a, L)) / sum of L; successes lost % = successes with a <= L / successes. Intervals: 95 % bootstrap over scenes within task [init] (and over tasks [task] in the differences / csv). Script scripts/review_controls_decision.py.

**Reproduction.** Re-running rep_decision's selection with its own code gives exactly its per-fold test counts: R1 10 %: 47.9 / 7.9 (main.csv 47.9 / 7.9); R1 5 %: 37.8 / 4.4 (main.csv 37.8 / 4.4); R1b 10 %: 48.2 / 8.5 (main.csv 48.2 / 8.5); R1b 5 %: 37.8 / 4.4 (main.csv 37.8 / 4.4); R3 10 %: 68.3 / 9.7 (main.csv 68.3 / 9.7); R3 5 %: 47.4 / 6.3 (main.csv 47.4 / 6.3); R4 10 %: 71.8 / 12.0 (main.csv 71.8 / 12.0); R4 5 %: 46.4 / 5.8 (main.csv 46.4 / 5.8). Abort arrays of the decision attempts in the five-attempt setting equal those of the rep_decision setting in 40 of 40 (fold x rule x budget) checks. Scenes whose observed history count differs from the true one (ii-b vs ii-a): R1b_10: 49, R1_10: 49, R1b_5: 21, R1_5: 21.


**All five attempts** (point [init]); last columns: attempts 1-2 only and 3-5 only (saved / lost %), and successes / failures over all five attempts.

| budget | monitor | rule | failing time saved % | successes lost % | attempts 1-2: saved / lost | attempts 3-5: saved / lost | successes / failures |
|---|---|---|---|---|---|---|---|
| 10 % | R1b | (i) monitor on all 5 | 48.6 [45.6, 51.6] | 8.8 [6.8, 11.0] | 49.3 / 9.3 | 48.2 / 8.5 | 1710 / 790 |
| 10 % | R1b | (ii-a) R1b on 1-2, R3 on 3-5 | 61.0 [57.6, 64.2] | 9.5 [7.5, 11.6] | 49.3 / 9.3 | 68.3 / 9.7 | 1710 / 790 |
| 10 % | R1b | (ii-b) R1b on 1-2, R3 on 3-5 | 63.5 [60.2, 66.7] | 11.9 [9.5, 14.4] | 49.3 / 9.3 | 72.4 / 13.6 | 1710 / 790 |
| 10 % | R1b | (ii-a) R1b on 1-2, R4 on 3-5 | 63.2 [60.1, 66.2] | 10.9 [8.9, 12.9] | 49.3 / 9.3 | 71.8 / 12.0 | 1710 / 790 |
| 10 % | R1b | (ii-b) R1b on 1-2, R4 on 3-5 | 65.8 [62.8, 68.5] | 13.6 [10.9, 16.3] | 49.3 / 9.3 | 75.9 / 16.5 | 1710 / 790 |
| 10 % | R1 | (i) monitor on all 5 | 48.0 [45.3, 50.6] | 8.0 [6.2, 9.7] | 48.0 / 8.0 | 47.9 / 7.9 | 1710 / 790 |
| 10 % | R1 | (ii-a) R1 on 1-2, R3 on 3-5 | 60.5 [57.1, 63.7] | 9.0 [7.2, 10.9] | 48.0 / 8.0 | 68.3 / 9.7 | 1710 / 790 |
| 10 % | R1 | (ii-b) R1 on 1-2, R3 on 3-5 | 62.9 [59.5, 66.0] | 10.4 [8.2, 12.4] | 48.0 / 8.0 | 72.1 / 12.0 | 1710 / 790 |
| 10 % | R1 | (ii-a) R1 on 1-2, R4 on 3-5 | 62.7 [59.7, 65.7] | 10.4 [8.4, 12.3] | 48.0 / 8.0 | 71.8 / 12.0 | 1710 / 790 |
| 10 % | R1 | (ii-b) R1 on 1-2, R4 on 3-5 | 65.2 [62.1, 67.9] | 11.5 [9.3, 13.8] | 48.0 / 8.0 | 75.8 / 13.9 | 1710 / 790 |
| 5 % | R1b | (i) monitor on all 5 | 37.6 [35.3, 40.2] | 4.0 [2.8, 5.3] | 37.4 / 3.4 | 37.8 / 4.4 | 1710 / 790 |
| 5 % | R1b | (ii-a) R1b on 1-2, R3 on 3-5 | 43.6 [39.9, 47.2] | 5.1 [3.8, 6.7] | 37.4 / 3.4 | 47.4 / 6.3 | 1710 / 790 |
| 5 % | R1b | (ii-b) R1b on 1-2, R3 on 3-5 | 44.5 [40.8, 48.1] | 5.4 [3.9, 7.0] | 37.4 / 3.4 | 48.9 / 6.7 | 1710 / 790 |
| 5 % | R1b | (ii-a) R1b on 1-2, R4 on 3-5 | 42.9 [39.4, 46.6] | 4.9 [3.5, 6.3] | 37.4 / 3.4 | 46.4 / 5.8 | 1710 / 790 |
| 5 % | R1b | (ii-b) R1b on 1-2, R4 on 3-5 | 43.7 [40.1, 47.1] | 5.0 [3.6, 6.4] | 37.4 / 3.4 | 47.6 / 6.0 | 1710 / 790 |
| 5 % | R1 | (i) monitor on all 5 | 37.6 [35.3, 40.2] | 4.0 [2.8, 5.3] | 37.4 / 3.4 | 37.8 / 4.4 | 1710 / 790 |
| 5 % | R1 | (ii-a) R1 on 1-2, R3 on 3-5 | 43.6 [39.9, 47.2] | 5.1 [3.8, 6.7] | 37.4 / 3.4 | 47.4 / 6.3 | 1710 / 790 |
| 5 % | R1 | (ii-b) R1 on 1-2, R3 on 3-5 | 44.5 [40.8, 48.1] | 5.4 [3.9, 7.0] | 37.4 / 3.4 | 48.9 / 6.7 | 1710 / 790 |
| 5 % | R1 | (ii-a) R1 on 1-2, R4 on 3-5 | 42.9 [39.4, 46.6] | 4.9 [3.5, 6.3] | 37.4 / 3.4 | 46.4 / 5.8 | 1710 / 790 |
| 5 % | R1 | (ii-b) R1 on 1-2, R4 on 3-5 | 43.7 [40.1, 47.1] | 5.0 [3.6, 6.4] | 37.4 / 3.4 | 47.6 / 6.0 | 1710 / 790 |


**Difference (ii) - (i)**, percentage points, point [init] [task] (paired):

| budget | monitor | variant | rule on 3-5 | Δ failing time saved | Δ successes lost |
|---|---|---|---|---|---|
| 10 % | R1b | (ii-a) | R3 | +12.4 [+9.6, +15.1] [+8.3, +17.4] | +0.7 [-0.5, +2.0] [-1.6, +2.4] |
| 10 % | R1b | (ii-b) | R3 | +14.9 [+12.2, +17.5] [+11.2, +19.2] | +3.0 [+1.9, +4.2] [+1.9, +4.7] |
| 10 % | R1b | (ii-a) | R4 | +14.6 [+12.0, +17.1] [+9.3, +20.1] | +2.0 [+0.4, +3.7] [-0.4, +4.3] |
| 10 % | R1b | (ii-b) | R4 | +17.1 [+14.8, +19.5] [+12.7, +21.7] | +4.7 [+3.3, +6.3] [+3.5, +6.5] |
| 10 % | R1 | (ii-a) | R3 | +12.6 [+9.8, +15.3] [+9.8, +15.0] | +1.1 [-0.4, +2.4] [-0.5, +3.2] |
| 10 % | R1 | (ii-b) | R3 | +15.0 [+12.4, +17.5] [+12.5, +17.3] | +2.4 [+1.1, +3.8] [+1.0, +4.4] |
| 10 % | R1 | (ii-a) | R4 | +14.8 [+12.4, +17.0] [+12.0, +17.3] | +2.4 [+1.1, +3.7] [+1.0, +3.9] |
| 10 % | R1 | (ii-b) | R4 | +17.2 [+15.1, +19.4] [+14.7, +19.2] | +3.6 [+2.2, +5.1] [+2.7, +4.6] |
| 5 % | R1b | (ii-a) | R3 | +5.9 [+3.0, +8.9] [+3.4, +8.8] | +1.1 [+0.1, +2.2] [+0.1, +2.3] |
| 5 % | R1b | (ii-b) | R3 | +6.9 [+3.8, +9.8] [+4.1, +9.5] | +1.3 [+0.4, +2.4] [+0.3, +2.5] |
| 5 % | R1b | (ii-a) | R4 | +5.3 [+2.3, +8.3] [+2.7, +8.4] | +0.8 [-0.1, +1.9] [-0.3, +2.2] |
| 5 % | R1b | (ii-b) | R4 | +6.1 [+3.1, +9.2] [+3.4, +9.1] | +0.9 [-0.0, +2.0] [-0.2, +2.2] |
| 5 % | R1 | (ii-a) | R3 | +5.9 [+3.0, +8.9] [+3.4, +8.8] | +1.1 [+0.1, +2.2] [+0.1, +2.3] |
| 5 % | R1 | (ii-b) | R3 | +6.9 [+3.8, +9.8] [+4.1, +9.5] | +1.3 [+0.4, +2.4] [+0.3, +2.5] |
| 5 % | R1 | (ii-a) | R4 | +5.3 [+2.3, +8.3] [+2.7, +8.4] | +0.8 [-0.1, +1.9] [-0.3, +2.2] |
| 5 % | R1 | (ii-b) | R4 | +6.1 [+3.1, +9.2] [+3.4, +9.1] | +0.9 [-0.0, +2.0] [-0.2, +2.2] |


For comparison, rep_decision's charged rows (history attempts executed but NEVER stopped, monitor rules charged with history attempts they do not need) and evaluated rows (decision attempts only), saved / lost %:

| budget | rule | charged saved | charged lost | evaluated saved | evaluated lost |
|---|---|---|---|---|---|
| 10 % | R1 | 29.6 | 4.7 | 47.9 | 7.9 |
| 10 % | R1b | 29.8 | 5.0 | 48.2 | 8.5 |
| 10 % | R3 | 42.2 | 5.7 | 68.3 | 9.7 |
| 10 % | R4 | 44.4 | 7.1 | 71.8 | 12.0 |
| 5 % | R1 | 23.3 | 2.6 | 37.8 | 4.4 |
| 5 % | R1b | 23.3 | 2.6 | 37.8 | 4.4 |
| 5 % | R3 | 29.3 | 3.7 | 47.4 | 6.3 |
| 5 % | R4 | 28.6 | 3.5 | 46.4 | 5.8 |

**Reading.** At the 10 % budget, the monitor R1b on all five attempts saves 51.1 % of the failing time at 12.7 % lost successes; R1b on attempts 1-2 and R3 on 3-5 saves 61.6 % at 10.6 % with the true history (ii-a) and 65.2 % at 14.6 % with the observed history (ii-b). Differences (ii) - (i): +10.6 [+7.5, +13.6] saved and -2.0 [-3.5, -0.5] lost (ii-a); +14.2 [+11.3, +16.9] saved and +1.9 [+0.7, +3.2] lost (ii-b). At 5 %: +6.2 / +1.0 (ii-a) and +7.0 / +1.7 (ii-b). The ii-a differences equal rep_decision's charged differences R3 - R1b (+10.6 / -2.0 at 10 %, +6.2 / +1.0 at 5 %) to the decimal: the history attempts are treated identically in both arms, so they cancel in the numerators, and the denominators (all five attempts) are the same as in the charged accounting. The levels differ from the charged rows (charged R3 41.7 / 5.5 vs 61.6 / 10.6 here) because here the monitor also acts on the history attempts. With the observed history (ii-b) more scenes are gated (68 / 67 scenes at 10 % with R1b / R1 and 21 at 5 % have a different count), which raises both the saving and the loss.


## C3. Charged and uncharged gate values side by side

No new computation: exact rows of results/rep/A6_gate.csv (history = the first h of seeds 0, 2, 3, 4, 5; the rule applies to the remaining finished seeds; 'charged' = the h history attempts count as executed and never stopped: their successes join the success denominator, their failing time the failing-time denominator) and of results/rep_decision/main.csv (history = seeds 0, 2; decisions = seeds 3-5; R2 fixed j; charged as in A6). Cells: % [95 % bootstrap over scenes within task]. The paper draft (Section 7.4 / 8.1) quotes the evaluated values of the rules 1 of 1, 2 of 2 and 3 of 4.

| rule | source row | scenes | evaluated succ / fail | successes refused % (evaluated) | failing time avoided % (evaluated) | history succ / fail | successes refused % (charged) | failing time avoided % (charged) |
|---|---|---|---|---|---|---|---|---|
| refuse if the one earlier attempt failed (1 of 1) | results/rep/A6_gate.csv h=1, j=1 | 500 | 1356 / 644 | 11.6 [8.9, 14.4] | 66.3 [60.0, 72.4] | 354 / 146 | 9.2 [7.0, 11.4] | 54.1 [49.6, 58.1] |
| refuse if both of two failed (2 of 2) | results/rep/A6_gate.csv h=2, j=2 | 500 | 1012 / 488 | 4.6 [2.9, 6.5] | 52.5 [45.5, 59.7] | 698 / 302 | 2.7 [1.7, 3.9] | 32.4 [28.6, 36.3] |
| at least 1 of 2 failed | results/rep/A6_gate.csv h=2, j=1 | 500 | 1012 / 488 | 19.0 [15.7, 22.5] | 84.2 [79.5, 88.8] | 698 / 302 | 11.2 [9.2, 13.4] | 52.0 [49.6, 54.2] |
| at least 2 of 3 failed | results/rep/A6_gate.csv h=3, j=2 | 500 | 674 / 326 | 9.2 [6.6, 12.0] | 71.8 [65.1, 77.9] | 1036 / 464 | 3.6 [2.6, 4.8] | 29.6 [27.3, 31.7] |
| at least 3 of 4 failed | results/rep/A6_gate.csv h=4, j=3 | 500 | 334 / 166 | 5.1 [2.9, 7.4] | 63.3 [55.6, 70.4] | 1376 / 624 | 1.0 [0.6, 1.5] | 13.3 [11.9, 14.5] |
| refuse if both of two failed (2 of 2) | results/rep_decision/main.csv R2_j2, budget 0.1, per-fold | 500 | 1012 / 488 | 4.6 [2.9, 6.5] | 52.5 [45.5, 59.7] | 697 / 303 | 2.7 [1.7, 3.9] | 32.4 [28.6, 36.3] |
| refuse if both of two failed (2 of 2) | results/rep_decision/main.csv R2_j2, budget 0.05, per-fold | 500 | 1012 / 488 | 4.6 [2.9, 6.5] | 52.5 [45.5, 59.7] | 697 / 303 | 2.7 [1.7, 3.9] | 32.4 [28.6, 36.3] |
| at least 1 of 2 failed | results/rep_decision/main.csv R2_j1, budget 0.1, per-fold | 500 | 1012 / 488 | 19.0 [15.7, 22.5] | 84.2 [79.5, 88.8] | 697 / 303 | 11.2 [9.2, 13.4] | 52.0 [49.6, 54.2] |
| at least 1 of 2 failed | results/rep_decision/main.csv R2_j1, budget 0.05, per-fold | 500 | 1012 / 488 | 19.0 [15.7, 22.5] | 84.2 [79.5, 88.8] | 697 / 303 | 11.2 [9.2, 13.4] | 52.0 [49.6, 54.2] |

**Reading.** The evaluated values quoted in the paper (66.6 % at 11.7 %; 52.5 % at 4.9 %; 63.9 % at 5.1 %) become 54.2 % at 9.3 %, 32.4 % at 2.9 % and 13.4 % at 1.0 % when the history attempts are charged. The charged failing-time saving falls with the history length h because the h history failures, never stopped, enter the denominator.


## C4. Simulator state at the first policy observation

Sources: the 500 campaign-4 delta = 0 episodes and the 500 campaign-1 seed-0 episodes (same scenes), every movable object (free-joint qpos; 2,000 object-episodes per source); LIBERO's own init-state files (third_party/VLA-CF/libero/libero/init_files/libero_10/*.pruned_init, md5-identical to the installed package). Env steps are counted from LIBERO `set_init_state`: settle steps = env steps 1-10 (zero action), first policy observation = state after env step 10, policy step t = env step 11 + t. REST = position at env step 50. dz0 = z(first observation) - z(rest); dxy = horizontal distance from the position right after set_init_state (obs = at the first observation, rest = at env step 50); init - rest = z in the init file minus z at rest. Settling time = env steps after the first observation until every object stays within 1 cm (3-D) of its rest position (0 = already at the first observation; objects with a gripper-finger contact before env step 50 left out). Abnormal reset = some object without a finger contact before env step 50 has dxy(rest) > 2 cm. Script scripts/review_controls_settle.py.

**Checks.** (a) The two sources agree: largest |difference| over all 2,000 object pairs: z_init_file 0.0e+00 m, z_after_init 0.0e+00 m, z_first_obs 0.0e+00 m, z_rest 0.0e+00 m, dz0 0.0e+00 m, dxy_obs 0.0e+00 m, dxy_rest 0.0e+00 m. (b) Init file vs simulator after set_init_state: max |difference| of the object positions 0.0e+00 m (1,000 episodes); campaign-4 recorded set_init_state input vs the init file: 0.0e+00 m. (c) Rest definition (objects without finger contact before env step 50: 1974 of 2000): max distance from rest over env steps 26-50: median 0.00 mm, 0 objects > 1 cm, max 4.7 mm; |z(100) - z(50)| > 1 cm in 258 (robot interaction after env step 50 not excluded here); min z over env steps 11-110 minus z(rest): median 0.00 mm, < -1 cm in 1.

**Objects above rest at the first observation** (campaign 4, delta = 0; dz0 > 1 cm): 351 object-episodes in 150 scenes; by (task, object): LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an ketchup_1: 50/50, dz0 0.542-0.542 m; LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an cream_cheese_1: 1/50, dz0 0.162-0.162 m; LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an ketchup_1: 50/50, dz0 0.542-0.542 m; LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an milk_1: 50/50, dz0 0.382-0.382 m; LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an orange_juice_1: 50/50, dz0 0.380-0.382 m; LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box ketchup_1: 50/50, dz0 0.542-0.542 m; LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box milk_1: 50/50, dz0 0.382-0.414 m; LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box orange_juice_1: 50/50, dz0 0.382-0.382 m.

Per task and object (campaign 4, delta = 0, 50 scenes each). dz0 median [min, max] m; init - rest median m; dxy median / max mm; rest stability = max distance from rest over env steps 26-50, median / max mm; touched = scenes with a finger contact on the object before env step 50.

| task | object | scenes | dz0 (m) | init - rest z (m) | dxy obs (mm) | dxy rest (mm) | rest stability (mm) | touched |
|---|---|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put | chefmate_8_frypan_1 | 50 | +0.000 [+0.000, +0.000] | +0.071 | 0.1 / 0.1 | 0.1 / 0.1 | 0.0 / 0.0 | 0 |
| KITCHEN_SCENE3_turn_on_the_stove_and_put | moka_pot_1 | 50 | +0.000 [+0.000, +0.000] | +0.004 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the | akita_black_bowl_1 | 50 | -0.000 [-0.000, -0.000] | +0.072 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the | wine_bottle_1 | 50 | +0.000 [+0.000, +0.000] | +0.071 | 0.0 / 33.6 | 0.0 / 33.5 | 0.0 / 0.0 | 0 |
| KITCHEN_SCENE6_put_the_yellow_and_white_ | porcelain_mug_1 | 50 | +0.000 [+0.000, +0.000] | +0.072 | 0.1 / 0.1 | 0.1 / 0.1 | 0.0 / 0.0 | 0 |
| KITCHEN_SCENE6_put_the_yellow_and_white_ | white_yellow_mug_1 | 50 | -0.000 [-0.000, -0.000] | +0.070 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the | moka_pot_1 | 50 | +0.000 [+0.000, +0.000] | +0.004 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the | moka_pot_2 | 50 | +0.000 [+0.000, +0.000] | +0.004 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet | alphabet_soup_1 | 50 | -0.000 [-0.004, -0.000] | -0.015 | 8.4 / 8.5 | 8.4 / 10.6 | 0.0 / 6.6 | 2 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet | basket_1 | 50 | -0.000 [-0.000, -0.000] | +0.048 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet | cream_cheese_1 | 50 | +0.000 [+0.000, +0.000] | -0.001 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet | ketchup_1 | 50 | +0.542 [+0.542, +0.542] | -0.029 | 0.0 / 0.0 | 0.1 / 0.1 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet | tomato_sauce_1 | 50 | +0.000 [-0.000, +0.000] | +0.005 | 0.3 / 201.4 | 0.3 / 201.5 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet | alphabet_soup_1 | 50 | -0.000 [-0.000, -0.000] | -0.015 | 8.4 / 8.4 | 8.4 / 8.4 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet | basket_1 | 50 | -0.000 [-0.000, -0.000] | +0.048 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet | butter_1 | 50 | +0.000 [+0.000, +0.000] | -0.005 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet | cream_cheese_1 | 50 | +0.000 [+0.000, +0.162] | -0.001 | 0.0 / 441.3 | 0.0 / 487.5 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet | ketchup_1 | 50 | +0.542 [+0.542, +0.542] | -0.029 | 0.0 / 0.0 | 0.1 / 0.1 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet | milk_1 | 50 | +0.382 [+0.382, +0.382] | -0.027 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet | orange_juice_1 | 50 | +0.382 [+0.380, +0.382] | -0.027 | 0.0 / 3.0 | 0.0 / 14.5 | 0.0 / 2.2 | 1 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet | tomato_sauce_1 | 50 | +0.000 [+0.000, +0.000] | +0.005 | 0.3 / 0.3 | 0.3 / 0.3 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE2_put_both_the_cream_ch | alphabet_soup_1 | 50 | -0.000 [-0.000, -0.000] | -0.015 | 8.4 / 8.4 | 8.4 / 8.4 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE2_put_both_the_cream_ch | basket_1 | 50 | -0.000 [-0.000, -0.000] | +0.048 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE2_put_both_the_cream_ch | butter_1 | 50 | +0.000 [-0.000, +0.000] | -0.005 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE2_put_both_the_cream_ch | cream_cheese_1 | 50 | +0.000 [+0.000, +0.000] | -0.001 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE2_put_both_the_cream_ch | ketchup_1 | 50 | +0.542 [+0.542, +0.542] | -0.029 | 0.0 / 0.0 | 0.1 / 0.1 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE2_put_both_the_cream_ch | milk_1 | 50 | +0.382 [+0.382, +0.414] | -0.027 | 0.0 / 0.0 | 0.0 / 93.3 | 0.0 / 98.8 | 1 |
| LIVING_ROOM_SCENE2_put_both_the_cream_ch | orange_juice_1 | 50 | +0.382 [+0.382, +0.382] | -0.027 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE2_put_both_the_cream_ch | tomato_sauce_1 | 50 | +0.000 [+0.000, +0.000] | +0.005 | 0.3 / 0.3 | 0.3 / 0.3 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_ | plate_1 | 50 | -0.000 [-0.000, -0.000] | +0.041 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_ | plate_2 | 50 | -0.000 [-0.000, -0.000] | +0.041 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_ | porcelain_mug_1 | 50 | -0.000 [-0.008, -0.000] | +0.046 | 0.0 / 0.0 | 0.0 / 3.2 | 0.0 / 7.6 | 9 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_ | red_coffee_mug_1 | 50 | -0.000 [-0.000, +0.000] | +0.041 | 0.0 / 0.0 | 0.0 / 0.4 | 0.0 / 0.4 | 1 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_ | white_yellow_mug_1 | 50 | +0.000 [+0.000, +0.000] | +0.043 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_ | chocolate_pudding_1 | 50 | +0.000 [+0.000, +0.000] | +0.030 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_ | plate_1 | 50 | -0.000 [-0.000, +0.000] | +0.041 | 0.0 / 98.3 | 0.0 / 98.3 | 0.0 / 0.0 | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_ | porcelain_mug_1 | 50 | -0.000 [-0.007, -0.000] | +0.046 | 0.0 / 0.0 | 0.0 / 2.2 | 0.0 / 7.2 | 12 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_ | red_coffee_mug_1 | 50 | -0.000 [-0.000, -0.000] | +0.041 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_ | black_book_1 | 50 | +0.000 [+0.000, +0.000] | +0.054 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |
| STUDY_SCENE1_pick_up_the_book_and_place_ | white_yellow_mug_1 | 50 | -0.000 [-0.000, -0.000] | +0.052 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0 |


Per task: settling time (env steps after the first observation until every object is within 1 cm of rest for good) and abnormal resets.

| task | scenes | scenes with an object > 1 cm above rest at first obs | settling time median | max | scenes without value | objects left out (touch) | abnormal resets (dxy rest > 2 cm) | dxy obs > 2 cm |
|---|---|---|---|---|---|---|---|---|
| KITCHEN_SCENE3_turn_on_the_stove_and_put | 50 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| KITCHEN_SCENE4_put_the_black_bowl_in_the | 50 | 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| KITCHEN_SCENE6_put_the_yellow_and_white_ | 50 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| KITCHEN_SCENE8_put_both_moka_pots_on_the | 50 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| LIVING_ROOM_SCENE1_put_both_the_alphabet | 50 | 50 | 5 | 5 | 0 | 2 | 1 | 1 |
| LIVING_ROOM_SCENE2_put_both_the_alphabet | 50 | 50 | 5 | 7 | 0 | 1 | 3 | 3 |
| LIVING_ROOM_SCENE2_put_both_the_cream_ch | 50 | 50 | 5 | 5 | 0 | 1 | 0 | 0 |
| LIVING_ROOM_SCENE5_put_the_white_mug_on_ | 50 | 0 | 0 | 0 | 0 | 10 | 0 | 0 |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_ | 50 | 0 | 0 | 0 | 0 | 12 | 2 | 2 |
| STUDY_SCENE1_pick_up_the_book_and_place_ | 50 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |


**Abnormal resets** (7 scenes with an object that has no finger contact before env step 50 and dxy(rest) > 2 cm; 7 scenes with dxy(first observation) > 2 cm). Failures over E = failed / exact replicates.

| task | init | objects dxy(rest), no finger contact before env step 50 | objects dxy(first obs) | dxy(rest) > 2 cm WITH a finger contact before env step 50 (robot, not counted) | failures over E | scene type | counted as abnormal reset |
|---|---|---|---|---|---|---|---|
| KITCHEN_SCENE4_put_the_black_bowl_in_the | 19 | wine_bottle_1:3.4cm | wine_bottle_1:3.4cm | - | 0/5 | never-fail | yes |
| LIVING_ROOM_SCENE1_put_both_the_alphabet | 39 | tomato_sauce_1:20.1cm | tomato_sauce_1:20.1cm | - | 1/6 | mixed | yes |
| LIVING_ROOM_SCENE2_put_both_the_alphabet | 2 | cream_cheese_1:48.8cm | cream_cheese_1:44.1cm | - | 6/6 | always-fail | yes |
| LIVING_ROOM_SCENE2_put_both_the_alphabet | 5 | cream_cheese_1:21.6cm | cream_cheese_1:21.6cm | - | 6/6 | always-fail | yes |
| LIVING_ROOM_SCENE2_put_both_the_alphabet | 45 | cream_cheese_1:43.2cm | cream_cheese_1:43.2cm | - | 6/6 | always-fail | yes |
| LIVING_ROOM_SCENE2_put_both_the_cream_ch | 33 | - | - | milk_1:9.3cm | 5/6 | mixed | no |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_ | 14 | plate_1:9.8cm | plate_1:9.8cm | - | 6/6 | always-fail | yes |
| LIVING_ROOM_SCENE6_put_the_white_mug_on_ | 20 | plate_1:6.5cm | plate_1:6.5cm | - | 6/6 | always-fail | yes |


By scene type (all 500 scenes; abnormal = dxy(rest) > 2 cm):

| scene type over E | scenes | abnormal resets | % |
|---|---|---|---|
| never-fail | 244 | 1 | 0.4 |
| mixed | 188 | 1 | 0.5 |
| always-fail | 68 | 5 | 7.4 |


**Origin.** Objects above rest at the first observation, with their init-file height relative to rest: LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an ketchup_1 (50 scenes): init - rest z -0.029 to -0.029 m, dxy(rest) 0.1-0.1 mm; LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an cream_cheese_1 (1 scenes): init - rest z +0.436 to +0.436 m, dxy(rest) 487.5-487.5 mm; LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an ketchup_1 (50 scenes): init - rest z -0.029 to -0.029 m, dxy(rest) 0.1-0.1 mm; LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an milk_1 (50 scenes): init - rest z -0.027 to -0.027 m, dxy(rest) 0.0-0.0 mm; LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an orange_juice_1 (50 scenes): init - rest z -0.027 to -0.027 m, dxy(rest) 0.0-14.5 mm; LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box ketchup_1 (50 scenes): init - rest z -0.029 to -0.029 m, dxy(rest) 0.1-0.1 mm; LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box milk_1 (50 scenes): init - rest z -0.027 to +0.005 m, dxy(rest) 0.0-93.3 mm; LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box orange_juice_1 (50 scenes): init - rest z -0.027 to -0.027 m, dxy(rest) 0.0-0.0 mm. Objects whose init-file height is more than 1 cm BELOW their rest height (499 object-episodes): LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an alphabet_soup_1: 50; LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an ketchup_1: 50; LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an alphabet_soup_1: 50; LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an ketchup_1: 50; LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an milk_1: 50; LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an orange_juice_1: 50; LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box alphabet_soup_1: 50; LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box ketchup_1: 50; LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box milk_1: 49; LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box orange_juice_1: 50. Init - rest z over all objects: min -0.029, max +0.436 m. The state right after set_init_state equals the init-file row (check b), and the 10 settle steps are zero actions as in the standard LIBERO evaluation loop, so an evaluation with these init files, this simulator build (mujoco 3.8.1, robosuite 1.4.0, hf-libero 0.1.5 per the episode metadata) and 10 settle steps starts from the same state; whether other MuJoCo / robosuite versions resolve the initial overlap in the same way was not tested here.

**Reading.** The reviewer's observation is confirmed with these numbers: in the three basket tasks (LIVING_ROOM_SCENE1 and both LIVING_ROOM_SCENE2 tasks) ketchup_1 is 0.542 m above its rest height at the first policy observation in all 150 scenes, and milk_1 / orange_juice_1 are 0.380-0.414 m above rest in all 100 scenes of the two LIVING_ROOM_SCENE2 tasks (the reviewer's 0.39-0.55 m; small differences come from the position used). In LIBERO's init file these three objects sit 2.7-2.9 cm below their rest height (one exception: milk_1 in one scene where the robot touched it before env step 50); the simulator state after set_init_state equals the init-file row, and campaign 1 and campaign 4 agree exactly. Every object is within 1 cm of rest 5 env steps after the first observation (median 5, max 7, basket tasks; 0 in the other seven tasks, where no object is more than 1 cm above rest). Abnormal resets (an untouched object ends > 2 cm from its initial x, y): 7 of 500 scenes; 5 of the 68 always-fail scenes (7.4 %), 1 of 188 mixed, 1 of 244 never-fail. Three of the seven are the cream cheese of the alphabet-soup / tomato-sauce basket task displaced by 21.6-48.8 cm (all always-fail); two are the plate of LIVING_ROOM_SCENE6 (6.5 and 9.8 cm, always-fail).



## C5. Robustness of the replicate statistics to the reset artefacts

Pooled within-task pairwise ICC (A1 definition) and replicate reference AUROC with m = 1 and m = 4 other exact replicates (A2 definition: same-task AUROC, exact average over m-subsets, pair-weighted over tasks) on four scene sets. E = seeds 0, 2-5 plus seed 1 in the LIVING_ROOM tasks (pipeline in_E). Abnormal-reset scenes = C4 list (7 scenes, dxy(rest) > 2 cm); basket tasks = LIVING_ROOM_SCENE1_put_both_the_alphabet_soup_an, LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_an, LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box. [init] = bootstrap over the kept scenes within task (2,000; for (i) the resamples of results/rep), [task] = tasks resampled.

Reproduction (i) vs results/rep/summary.md A1 / A2 (0.479 [0.415, 0.529] [0.412, 0.556]; 74.0 [70.8, 76.5] [69.4, 78.7]; 84.6 [81.1, 86.7] [79.8, 89.4]): reproduced.

| scene set | scenes | tasks | episodes | failures | pooled ICC | [init] | [task] | AUROC m=1 % | [init] | [task] | AUROC m=4 % | [init] | [task] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| (i) all 500 scenes | 500 | 10 | 2750 | 902 | 0.479 | [0.414, 0.529] | [0.413, 0.556] | 74.0 | [70.8, 76.5] | [69.4, 78.7] | 84.6 | [81.1, 86.7] | [79.8, 89.4] |
| (ii) without abnormal-reset scenes | 493 | 10 | 2709 | 871 | 0.474 | [0.411, 0.524] | [0.405, 0.555] | 73.7 | [70.6, 76.2] | [69.0, 78.5] | 84.4 | [80.8, 86.4] | [79.3, 89.4] |
| (iii) without the 3 basket tasks | 350 | 7 | 1850 | 568 | 0.434 | [0.359, 0.493] | [0.372, 0.547] | 71.8 | [68.0, 74.8] | [68.0, 78.3] | 82.2 | [77.9, 84.9] | [78.0, 89.2] |
| (iv) without both | 347 | 7 | 1833 | 556 | 0.429 | [0.352, 0.491] | [0.365, 0.548] | 71.6 | [67.8, 74.7] | [67.7, 78.5] | 81.9 | [77.3, 84.8] | [77.7, 89.3] |

**Reading.** Removing the 7 abnormal-reset scenes changes the pooled ICC from 0.479 to 0.474 and the reference AUROC from 74.0 / 84.6 to 73.7 / 84.4 (m = 1 / 4). Removing the three basket tasks gives 0.434 and 71.8 / 82.2; removing both 0.429 and 71.6 / 81.9. All intervals overlap with those of the full set.


## C6. Divergence under displacement

Each campaign-4 episode at delta > 0 against the delta = 0 episode of the same scene (same noise seed 0), 500 scenes per delta; and the delta = 0 re-run against the campaign-1 recording. Divergence call = first policy call (0-based; call c executes env steps 10c..10c+9 after the first observation) whose executed actions differ by more than thr in env action units (LIBERO controller input, about [-1, 1] per dimension; max over steps of the call and the 7 dimensions); EEF step = first step after the first observation with end-effector positions more than 1 cm apart (index t = env step t+1 after the first observation). 'never' = no exceedance on the common length (counted, not in the quantiles). First-chunk difference (a) = max |Δ| of the 10 executed actions of call 0 (env units, float32); (b) = max |Δ| over the whole 50-step predicted chunk of call 0 (float16 storage). Script scripts/review_controls_diverge.py.

**Reproduction (results/perturb S1).** Bit-identical executed actions, re-run vs campaign-1 recording: 472 of 500 (S1: 477 of 500); outcome flips 0 (S1: 1).


**Divergence per delta** (median [q25, q75] over pairs that diverge; never = count; at call 0 = count already diverged in the first call).

| pair | pairs | div. call thr 0.05 | never | at call 0 | div. call thr 0.2 | never | at call 0 | div. call 0.05, policy-normalised units | never | EEF > 1 cm: step | never | first-chunk Δ (a) executed | first-chunk Δ (b) 50-step chunk | outcome flips % (n) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.1 mm | 500 | 7 [6, 10] | 5 | 2 | 10 [6, 13] | 47 | 0 | 2 [1, 3] | 0 | 113 [75, 145] | 23 | 0.0079 [0.0054, 0.0118] | 0.0155 [0.0116, 0.0213] | 15.8 (79) |
| 1 mm | 500 | 2 [1, 5] | 0 | 118 | 7 [5, 10] | 15 | 0 | 0 [0, 0] | 0 | 54 [31, 86] | 1 | 0.0309 [0.0202, 0.0487] | 0.0633 [0.0442, 0.0902] | 20.4 (102) |
| 3 mm | 500 | 0 [0, 1] | 0 | 275 | 5 [4, 8] | 5 | 4 | 0 [0, 0] | 0 | 22 [14, 35] | 0 | 0.0547 [0.0361, 0.0831] | 0.1157 [0.0847, 0.1707] | 25.0 (125) |
| 10 mm | 500 | 0 [0, 0] | 0 | 398 | 5 [3, 6] | 1 | 24 | 0 [0, 0] | 0 | 14 [10, 22] | 0 | 0.0795 [0.0559, 0.1205] | 0.1729 [0.1287, 0.2513] | 27.2 (136) |
| 0 re-run vs c1 (23 non-identical) | 28 | 17 [15, 20] | 16 | 0 | 18 [15, 21] | 18 | 0 | 14 [10, 19] | 10 | 181 [164, 203] | 19 | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] | 0.0 (0) |


**Outcome-flip rate by tertile of the first-chunk difference (a)** (tertiles within each delta; pooled = cut points over all delta > 0 pairs), % [init]:

| delta | tertile (range of Δ) | pairs | flip rate % |
|---|---|---|---|
| 0.1 mm | T1 (0.0020-0.0063) | 167 | 17.4 [11.7, 22.8] |
| 0.1 mm | T2 (0.0063-0.0103) | 166 | 16.3 [10.8, 21.9] |
| 0.1 mm | T3 (0.0103-0.1192) | 167 | 13.8 [8.5, 19.3] |
| 1 mm | T1 (0.0072-0.0235) | 167 | 22.8 [16.8, 29.2] |
| 1 mm | T2 (0.0236-0.0420) | 166 | 16.9 [11.3, 22.7] |
| 1 mm | T3 (0.0421-0.1613) | 167 | 21.6 [15.4, 27.7] |
| 3 mm | T1 (0.0068-0.0419) | 167 | 25.7 [19.4, 32.1] |
| 3 mm | T2 (0.0420-0.0684) | 166 | 23.5 [17.1, 29.7] |
| 3 mm | T3 (0.0685-0.2718) | 167 | 25.7 [19.5, 32.3] |
| 10 mm | T1 (0.0163-0.0630) | 167 | 24.0 [17.6, 30.2] |
| 10 mm | T2 (0.0633-0.1031) | 166 | 25.9 [19.8, 32.6] |
| 10 mm | T3 (0.1036-0.3111) | 167 | 31.7 [24.8, 38.9] |
| pooled delta > 0 | T1 (0.0020-0.0227) | 667 | 17.8 [14.8, 21.0] |
| pooled delta > 0 | T2 (0.0227-0.0586) | 666 | 21.9 [18.6, 25.2] |
| pooled delta > 0 | T3 (0.0587-0.3111) | 667 | 26.5 [23.2, 30.0] |


Composition of the pooled tertiles by delta (pairs): T1: 0.1 mm 482, 1 mm 157, 3 mm 24, 10 mm 4; T2: 0.1 mm 16, 1 mm 264, 3 mm 251, 10 mm 135; T3: 0.1 mm 2, 1 mm 79, 3 mm 225, 10 mm 361.


**Outcome-flip rate by divergence call (thr 0.05)**, % [init] (n pairs):

| delta | call 0 | calls 1-9 | calls >= 10 | never |
|---|---|---|---|---|
| 0.1 mm | 0.0 [0.0, 0.0] (n=2) | 14.4 [10.7, 18.1] (n=334) | 19.5 [13.6, 26.0] (n=159) | 0.0 [0.0, 0.0] (n=5) |
| 1 mm | 24.6 [16.7, 32.4] (n=118) | 18.0 [14.3, 21.8] (n=355) | 33.3 [16.7, 52.0] (n=27) | - - (n=0) |
| 3 mm | 24.0 [19.1, 28.8] (n=275) | 26.3 [20.8, 32.0] (n=224) | 0.0 [0.0, 0.0] (n=1) | - - (n=0) |
| 10 mm | 27.4 [23.2, 31.5] (n=398) | 26.5 [18.1, 35.6] (n=102) | - - (n=0) | - - (n=0) |
| pooled delta > 0 | 25.7 [22.5, 28.8] (n=793) | 19.5 [16.9, 22.2] (n=1015) | 21.4 [15.0, 28.2] (n=187) | 0.0 [0.0, 0.0] (n=5) |


Composition of the pooled divergence-call groups by delta (pairs): call 0: 0.1 mm 2, 1 mm 118, 3 mm 275, 10 mm 398; calls 1-9: 0.1 mm 334, 1 mm 355, 3 mm 224, 10 mm 102; calls >= 10: 0.1 mm 159, 1 mm 27, 3 mm 1, 10 mm 0; never: 0.1 mm 5, 1 mm 0, 3 mm 0, 10 mm 0.


Re-run vs campaign-1 recording, the 23 non-identical pairs: divergence call (thr 0.05) values -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, 10, 11, 14, 15, 16, 16, 18, 18, 20, 21, 26, 45; outcome flips 0.


**Outcome-flip rate by scene type** (k4 = failures among the seeds 2-5 replicates of the original scene), % [init]; fresh noise = mean over seeds 2-5 of [delta = 0 outcome != replicate outcome] (the same four replicates define the type).

| scene type | scenes | fresh noise | 0.1 mm | 1 mm | 3 mm | 10 mm |
|---|---|---|---|---|---|---|
| never-fail (k4 = 0) | 257 | 3.5 [1.5, 5.8] | 5.1 [2.4, 7.8] | 8.2 [5.0, 11.4] | 12.8 [8.9, 16.9] | 16.7 [12.6, 21.1] |
| mixed k4 = 1 | 60 | 38.3 [32.9, 44.1] | 25.0 [14.8, 36.5] | 33.3 [22.0, 45.2] | 36.7 [24.6, 48.9] | 38.3 [26.2, 50.8] |
| mixed k4 = 2 | 49 | 50.0 [50.0, 50.0] | 30.6 [17.6, 44.4] | 38.8 [25.0, 53.1] | 42.9 [28.6, 57.4] | 40.8 [27.5, 54.5] |
| mixed k4 = 3 | 50 | 50.0 [42.9, 56.9] | 46.0 [32.1, 59.7] | 46.0 [32.0, 59.3] | 38.0 [24.1, 51.0] | 46.0 [32.7, 60.0] |
| always-fail (k4 = 4) | 84 | 14.3 [7.4, 22.0] | 15.5 [8.3, 23.5] | 22.6 [14.0, 32.1] | 35.7 [25.6, 46.4] | 32.1 [22.3, 42.5] |

**Reading.** The first call whose executed actions differ by more than 0.05 has median 7 at 0.1 mm, 2 at 1 mm and 0 (the first call) at 3 and 10 mm; end-effector paths separate by 1 cm after a median of 113, 54, 22 and 14 env steps. Outcome-flip rates against the delta = 0 episode: 15.2, 20.4, 25.0, 27.2 %. Within a delta the flip rate does not rise monotonically with the first-chunk difference (e.g. 17.4 / 15.1 / 13.2 % at 0.1 mm; 24.0 / 25.9 / 31.7 % at 10 mm); the pooled tertiles (17.5 / 21.8 / 26.5 %) mix deltas (T1 is 482 of 667 pairs at 0.1 mm). By scene type, never-fail scenes flip in 4.3 % (0.1 mm) to 16.3 % (10 mm) of cases against 3.1 % with fresh noise, always-fail scenes in 14.3 % (0.1 mm) to 35.7 % (3 mm) against 14.3 %; mixed scenes flip at rates up to about their fresh-noise rate (k4 = 1: 23.3-40.0 % vs 39.2 %; k4 = 2: 32.7-42.9 % vs 50.0 %; k4 = 3: 38.0-46.0 % vs 49.0 %). The re-run vs the campaign-1 recording: of the 23 non-identical pairs, 14 exceed 0.05 (first at calls 7-48), 9 never do; one outcome flip.


## C7. Targets for the pre-execution predictor

**Replicate reference** (score = failure fraction of m exact replicates with other noise: S4 = seeds 2-5 of the original scene scoring the campaign-4 episode at delta; A2 = m other replicates of E scoring an E episode). Same-task AUROC % [init], all same-task pairs, pair-weighted over tasks. Source: results/perturb/S4_replicate_reference.csv, results/rep/A2_reference_auroc.csv.

| episodes scored | m = 1 | m = 4 |
|---|---|---|
| 0 (re-run) | 73.5 [69.8, 76.9] | 83.8 [79.4, 87.8] |
| 0.1 mm | 73.6 [69.8, 77.3] | 83.0 [78.2, 87.6] |
| 1 mm | 68.4 [64.6, 72.2] | 76.5 [71.4, 81.3] |
| 3 mm | 61.3 [57.4, 65.5] | 65.5 [59.8, 71.3] |
| 10 mm | 58.8 [54.7, 62.8] | 62.9 [56.9, 68.4] |
| ref: c1 seed 0 recording | 73.5 [69.8, 76.9] | 83.8 [79.4, 87.8] |
| E (exact replicates, A2, all same-task pairs) | 74.0 [70.8, 76.5] | 84.6 [81.1, 86.7] |


**Pre-execution predictors** (results/pre/main/metrics.csv subset 'all', results/pre_curve/points.csv). Same-task AUROC on held-out scenes, pairs inside task x outer test fold (NOT the all-pairs pairing of the replicate rows above), mean over 5 fold seeds, [init]. 'Best post-hoc' is chosen on these test numbers.

| row | model / signal | AUROC % [init] | pairs per fold seed |
|---|---|---|---|
| best post-hoc model (max over all rows of section 1) | M3+plan / b | 60.7 [56.3, 64.2] | 26447 |
| M6 (inner-CV choice of M1-M5), signal a | M6 / a | 53.7 [50.2, 57.0] | 26447 |
| M6 (inner-CV choice of M1-M5), signal b | M6 / b | 54.7 [50.9, 58.0] | 26447 |
| M6t (M6 family, F-plan toggled), signal a | M6t / a | 54.8 [51.6, 57.9] | 26447 |
| M6t (M6 family, F-plan toggled), signal b | M6t / b | 58.7 [54.7, 61.9] | 26447 |
| learning curve end point N = 40 scenes (all replicates); N = 5 for scale | M1 | 55.8 [51.8, 59.3] (N = 5: 51.7) | 26447 |
| learning curve end point N = 40 scenes (all replicates); N = 5 for scale | M2 | 58.3 [54.0, 61.8] (N = 5: 53.0) | 26447 |
| learning curve end point N = 40 scenes (all replicates); N = 5 for scale | M3 | 58.7 [54.2, 62.3] (N = 5: 53.1) | 26447 |
| learning curve end point N = 40 scenes (all replicates); N = 5 for scale | M3+plan | 60.7 [56.3, 64.2] (N = 5: 52.4) | 26447 |


Same pairing as the predictors (results/pre/summary.md section 3, copied): replicate reference m = 1 72.7 [68.1, 74.2]; failure fraction of ALL other available replicates 82.3 [74.9, 82.2] (as stored: the point estimate lies above its bootstrap interval).


**Learning curve of the inner-CV choice.** points.csv stores only per-model means, so the choice cannot be made from it; the stored per-(fold seed, outer fold, configuration) predictions and inner AUROCs (results/pre_curve/preds) allow it among the four curve models M1, M2, M3, M3+plan (M4 / M5 of results/pre's M6 family were not part of the learning-curve runs, so this is NOT M6). Rule: per fold seed x outer fold x configuration, the model with the highest inner-CV AUROC (ties: first of M1, M2, M3, M3+plan); evaluated exactly as scripts/pre_curve.py. Reproduction: the same path recomputes M3 of points.csv at 15 points, max |difference| 7.11e-15 AUROC points.

| curve | point | inner-CV choice AUROC % [init] | best single model at the point (post hoc) | chosen model counts (fold seeds x folds x draws) |
|---|---|---|---|---|
| N | 5 | 52.5 [50.9, 54.0] | M3 53.1 | {"M3+plan": 35, "M2": 18, "M3": 16, "M1": 6} |
| N | 10 | 53.7 [51.6, 55.5] | M3 55.1 | {"M3+plan": 20, "M1": 21, "M3": 17, "M2": 17} |
| N | 20 | 56.1 [53.2, 58.5] | M3 57.2 | {"M3+plan": 23, "M2": 21, "M1": 15, "M3": 16} |
| N | 30 | 58.0 [54.5, 60.9] | M3+plan 58.9 | {"M3+plan": 31, "M3": 23, "M1": 15, "M2": 6} |
| N | 40 | 58.3 [54.1, 61.8] | M3+plan 60.7 | {"M3+plan": 13, "M2": 2, "M1": 7, "M3": 3} |
| R | seed0 | 55.0 [51.2, 58.5] | M3+plan 57.4 | {"M3+plan": 12, "M2": 2, "M1": 8, "M3": 3} |
| R | 1 | 55.5 [52.5, 58.1] | M3+plan 57.5 | {"M3": 20, "M3+plan": 34, "M2": 6, "M1": 15} |
| R | 2 | 56.5 [53.1, 59.3] | M3+plan 58.5 | {"M3+plan": 24, "M3": 31, "M2": 9, "M1": 11} |
| R | 3 | 57.4 [53.6, 60.5] | M3+plan 59.1 | {"M3+plan": 28, "M3": 20, "M1": 22, "M2": 5} |
| R | 5 | 58.0 [54.0, 61.5] | M3+plan 60.1 | {"M3+plan": 34, "M2": 5, "M1": 23, "M3": 13} |
| R | all | 58.3 [54.1, 61.8] | M3+plan 60.7 | {"M3+plan": 13, "M2": 2, "M1": 7, "M3": 3} |
| EB | 40x1 | 55.5 [52.5, 58.1] | M3+plan 57.5 | {"M3": 20, "M3+plan": 34, "M2": 6, "M1": 15} |
| EB | 20x2 | 55.0 [52.4, 57.2] | M3+plan 55.9 | {"M3+plan": 22, "M2": 22, "M1": 14, "M3": 17} |
| EB | 10x4 | 53.6 [51.6, 55.3] | M3 54.5 | {"M3+plan": 22, "M1": 17, "M3": 20, "M2": 16} |
| EB | 8x5 | 53.0 [51.2, 54.7] | M3 53.9 | {"M2": 8, "M1": 17, "M3": 23, "M3+plan": 27} |

**Reading.** The replicate reference with one other rollout is 73.7 (delta = 0), 74.4 (0.1 mm), 68.7 (1 mm), 61.5 (3 mm), 59.0 (10 mm); with four rollouts 84.1, 84.2, 76.9, 65.7, 63.1. The best pre-execution model chosen post hoc reaches 60.7 [56.2, 64.1] and the inner-CV choices 54.3-55.3 (M6) or 55.3-58.8 (M6t); the inner-CV choice among the four learning-curve models goes from 52.6 (5 scenes per task) to 58.5 (40). The predictor numbers use pairs inside task x test fold; on that pairing the m = 1 reference is 72.7.


## C8. Fixture-shift dose-response (as stored)

Exact rows of results/rep/A3_fixture_shift.csv (A3 of results/rep/summary.md): per scene D1 = share of exact replicates whose outcome differs from the seed-1 (fixture-shifted) episode, DE = share of pairs of exact replicates with different outcomes; d = D1 - DE, mean over scenes, percentage points; 95 % bootstrap over scenes within task [init] and over tasks [task]. Tertiles of the largest fixture displacement of the scene. The csv holds the intervals, so nothing was recomputed.

| group | subset | scenes | tasks | D1 % | DE % | excess d (points) | [init] | [task] |
|---|---|---|---|---|---|---|---|---|
| shifted | all | 250 | 5 | 18.7 | 12.7 | +6.0 | [+2.9, +9.5] | [+2.7, +9.2] |
| shifted | fixture shift tertile 1 (1.2-8.1 mm) | 84 | 5 | 18.3 | 11.0 | +7.4 | [+1.8, +13.6] | [+1.8, +13.6] |
| shifted | fixture shift tertile 2 (8.2-12.9 mm) | 83 | 5 | 22.4 | 13.7 | +8.7 | [+2.7, +15.4] | [+0.3, +20.4] |
| shifted | fixture shift tertile 3 (12.9-19.7 mm) | 83 | 5 | 15.4 | 13.5 | +1.9 | [-2.6, +7.6] | [-5.5, +10.8] |
| control (exact) | all | 250 | 5 | 23.2 | 23.3 | -0.1 | [-2.7, +3.0] | [-2.8, +2.8] |

**Reading.** As stored: excess disagreement +6.7 [+1.0, +13.0] (1.2-8.1 mm), +8.7 [+2.7, +15.4] (8.2-12.9 mm), +1.9 [-2.6, +7.6] (12.9-19.7 mm) points, +5.8 [+2.6, +9.2] over all 250 shifted scenes, -0.1 [-2.7, +3.0] in the control tasks. The tertile intervals overlap.


## Files

results/review_controls/: summary.md, C1_gate.csv, C2_all_five_attempts.csv, C3_gate_charged_uncharged.csv, C4_objects_by_task.csv, C4_objects_episodes.csv, C4_scenes.csv, C5_robustness.csv, C6_divergence_summary.csv, C6_flip_rates.csv, C6_pairs.csv, C7_inner_cv_curve.csv. Scripts: scripts/review_controls_common.py, _settle_extract.py, _gate.py, _decision.py, _tables.py, _settle.py, _diverge.py, _summary.py. Logs: logs/review_controls/.
