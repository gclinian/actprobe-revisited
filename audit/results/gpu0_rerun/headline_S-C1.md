# Stage S-C1: headline numbers made final (campaign 1, all suites; no trained probe)

before = `<AUDIT_ROOT>/results_before_gpu0_rerun`, after = `<AUDIT_ROOT>/results` (2026-11-20 11:33, `scripts/g0b_headline_SC1.py`). AUROC x100; [init] = bootstrap over scenes within task (or episodes for the audit rows), [task] = over tasks. 'changed (DR1)' = differs at the precision printed in the draft.

| quantity | before | after | changed (DR1) |
|---|---|---|---|
| A13 campaign-1 failures / episodes | 722 / 4000 | 722 / 4000 | no |
| A13 failure rate libero_10 % (failures / episodes) | 31.3 (313 / 1000) | 31.2 (312 / 1000) | **yes** |
| A13 failure rate libero_spatial % (failures / episodes) | 21.5 (215 / 1000) | 21.4 (214 / 1000) | **yes** |
| A13 failure rate libero_goal % (failures / episodes) | 12.4 (124 / 1000) | 12.6 (126 / 1000) | **yes** |
| A13 failure rate libero_object % (failures / episodes) | 7.0 (70 / 1000) | 7.0 (70 / 1000) | no |
| F0 / A7 all40 seen, lookup table, paper metric (pooled), q = .25 | 82.1 [80.0, 84.0] [task [75.4, 86.8]] | 82.1 [80.2, 83.9] [task [75.5, 86.8]] | no |
| F0 / A7 all40 seen, lookup table, same-task (still running), q = .25 | 50.0 [50.0, 50.0] [task [50.0, 50.0]] | 50.0 [50.0, 50.0] [task [50.0, 50.0]] | no |
| F0 / A7 all40 seen, STAC-Single, paper metric (pooled), q = .25 | 80.4 [78.2, 82.5] [task [73.1, 86.1]] | 80.4 [78.2, 82.5] [task [73.1, 86.1]] | no |
| F0 / A7 all40 seen, STAC-Single, same-task (still running), q = .25 | 71.5 [67.3, 74.9] [task [65.5, 77.7]] | 71.5 [67.3, 74.8] [task [65.5, 77.9]] | no |
| F0 / A7 all40 unseen, lookup table, paper metric (pooled), q = .25 | 50.0 [50.0, 50.0] [task [50.0, 50.0]] | 50.0 [50.0, 50.0] [task [50.0, 50.0]] | no |
| F0 / A7 all40 unseen, lookup table, same-task (still running), q = .25 | 50.0 [50.0, 50.0] [task [50.0, 50.0]] | 50.0 [50.0, 50.0] [task [50.0, 50.0]] | no |
| F0 / A7 all40 unseen, STAC-Single, paper metric (pooled), q = .25 | 79.5 [77.3, 81.7] [task [70.9, 85.1]] | 79.5 [77.3, 81.7] [task [70.8, 85.1]] | no |
| F0 / A7 all40 unseen, STAC-Single, same-task (still running), q = .25 | 71.7 [68.3, 74.8] [task [65.3, 77.7]] | 71.6 [68.3, 74.6] [task [65.1, 77.7]] | **yes** |
| twins (all): outcome correlation, twin reference | ICC 0.411 [0.345, 0.459] [task 0.339, 0.473]; twin-outcome AUROC 70.5 [67.2, 72.9] [task [66.9, 73.6]]; agreement 0.872; FF/FS/SF/SS 233/120/136/1511 | ICC 0.420 [0.355, 0.468] [task 0.349, 0.482]; twin-outcome AUROC 71.0 [67.8, 73.4] [task [67.5, 74.1]]; agreement 0.874; FF/FS/SF/SS 235/119/133/1513 | **yes** |
| twins (libero_10): outcome correlation, twin reference | ICC 0.425 [0.320, 0.510] [task 0.318, 0.516]; twin-outcome AUROC 71.2 [66.0, 75.5] [task [65.9, 75.8]]; agreement 0.798; FF/FS/SF/SS 106/41/60/293 | ICC 0.430 [0.327, 0.517] [task 0.331, 0.516]; twin-outcome AUROC 71.5 [66.3, 75.9] [task [66.6, 75.8]]; agreement 0.800; FF/FS/SF/SS 106/40/60/294 | **yes** |
| twins (libero_spatial): outcome correlation, twin reference | ICC 0.278 [0.149, 0.394] [task 0.150, 0.360]; twin-outcome AUROC 63.9 [57.5, 69.7] [task [57.5, 68.0]]; agreement 0.858; FF/FS/SF/SS 72/33/38/357 | ICC 0.283 [0.153, 0.401] [task 0.157, 0.362]; twin-outcome AUROC 64.2 [57.7, 70.1] [task [57.8, 68.1]]; agreement 0.860; FF/FS/SF/SS 72/32/38/358 | **yes** |
| twins (libero_goal): outcome correlation, twin reference | ICC 0.387 [0.248, 0.499] [task 0.231, 0.516]; twin-outcome AUROC 69.3 [62.4, 74.9] [task [61.5, 75.8]]; agreement 0.880; FF/FS/SF/SS 32/33/27/408 | ICC 0.412 [0.279, 0.519] [task 0.243, 0.540]; twin-outcome AUROC 70.6 [64.0, 76.0] [task [62.2, 77.0]]; agreement 0.884; FF/FS/SF/SS 34/34/24/408 | **yes** |
| twins (libero_object): outcome correlation, twin reference | ICC 0.618 [0.459, 0.739] [task 0.433, 0.753]; twin-outcome AUROC 80.9 [73.0, 87.0] [task [71.7, 87.7]]; agreement 0.952; FF/FS/SF/SS 23/13/11/453 | ICC 0.618 [0.459, 0.739] [task 0.433, 0.753]; twin-outcome AUROC 80.9 [73.0, 87.0] [task [71.7, 87.7]]; agreement 0.952; FF/FS/SF/SS 23/13/11/453 | no |
| twins all40: STAC-Single on discordant twins at risk (T1_atrisk), q = .25 | 61.7 (256 pairs) | 61.1 (252 pairs) | **yes** |
| B4 scene predictor M2 (signal a), same-task AUROC (DR1 column at 1 decimal) | 56.0 [51.8, 59.6] [task [51.2, 60.8]] | 55.9 [51.7, 59.6] [task [50.9, 61.0]] | **yes** |
| B4 scene predictor M3 (signal a), same-task AUROC (DR1 column at 1 decimal) | 56.7 [52.6, 60.3] [task [52.5, 61.7]] | 56.5 [52.5, 60.2] [task [52.2, 61.6]] | **yes** |
| B4 scene predictor M3+plan (signal a), same-task AUROC (DR1 column at 1 decimal) | 57.8 [53.8, 61.3] [task [54.5, 61.8]] | 57.4 [53.3, 60.9] [task [53.9, 61.5]] | **yes** |
| B4 scene predictor M4w (signal a), same-task AUROC (DR1 column at 1 decimal) | 50.7 [47.0, 54.6] [task [46.1, 54.8]] | 50.5 [46.7, 54.4] [task [45.9, 54.5]] | **yes** |
| B4 scene predictor M6 (signal a), same-task AUROC (DR1 column at 1 decimal) | 54.3 [50.9, 57.5] [task [50.8, 57.8]] | 53.7 [50.2, 57.0] [task [49.9, 57.2]] | **yes** |
| B4 scene predictor M6t (signal a), same-task AUROC (DR1 column at 1 decimal) | 55.3 [52.0, 58.4] [task [53.7, 57.4]] | 54.8 [51.6, 57.9] [task [52.8, 57.0]] | **yes** |
| B4 scene predictor M2 (signal b), same-task AUROC (DR1 column at 1 decimal) | 58.7 [54.4, 62.2] [task [52.0, 64.9]] | 58.3 [54.0, 61.8] [task [51.6, 64.5]] | **yes** |
| B4 scene predictor M3 (signal b), same-task AUROC (DR1 column at 1 decimal) | 59.2 [54.6, 62.8] [task [53.0, 65.5]] | 58.7 [54.2, 62.3] [task [52.1, 65.3]] | **yes** |
| B4 scene predictor M3+plan (signal b), same-task AUROC (DR1 column at 1 decimal) | 60.7 [56.2, 64.1] [task [55.6, 65.8]] | 60.7 [56.3, 64.2] [task [55.7, 65.8]] | no |
| B4 scene predictor M4w (signal b), same-task AUROC (DR1 column at 1 decimal) | 51.7 [48.0, 55.6] [task [46.6, 55.6]] | 51.6 [47.8, 55.4] [task [46.3, 55.4]] | **yes** |
| B4 scene predictor M6 (signal b), same-task AUROC (DR1 column at 1 decimal) | 55.3 [51.4, 58.6] [task [49.2, 60.7]] | 54.7 [50.9, 58.0] [task [48.2, 60.3]] | **yes** |
| B4 scene predictor M6t (signal b), same-task AUROC (DR1 column at 1 decimal) | 58.8 [54.8, 62.0] [task [54.4, 62.7]] | 58.7 [54.7, 61.9] [task [54.4, 62.5]] | **yes** |
| B4 claim 'scene predictors 55-61' (M6 ... best model, integers) | 55-61 | 55-61 | no |
| learning curve (Fig. B8, M3+plan = the drafted curve): 5 training scenes per task | 52.3 M3+plan [50.6, 53.8] [task 50.3, 54.5] | 52.4 M3+plan [50.8, 53.9] [task 50.5, 54.4] | **yes** |
| learning curve (Fig. B8, M3+plan = the drafted curve): 10 training scenes per task | 54.5 M3+plan [52.1, 56.4] [task 52.1, 56.9] | 54.5 M3+plan [52.1, 56.5] [task 52.2, 56.9] | no |
| learning curve (Fig. B8, M3+plan = the drafted curve): 20 training scenes per task | 57.4 M3+plan [54.0, 59.9] [task 54.0, 61.0] | 57.2 M3+plan [53.9, 59.8] [task 53.8, 61.0] | **yes** |
| learning curve (Fig. B8, M3+plan = the drafted curve): 30 training scenes per task | 59.1 M3+plan [55.4, 62.2] [task 54.6, 63.7] | 58.9 M3+plan [55.3, 62.0] [task 54.4, 63.5] | **yes** |
| learning curve (Fig. B8, M3+plan = the drafted curve): 40 training scenes per task | 60.7 M3+plan [56.2, 64.1] [task 55.6, 65.8] | 60.7 M3+plan [56.3, 64.2] [task 55.7, 65.8] | no |
| pre_curve equal budget M1: 10x4 - 40x1 (points) | -0.4 [-2.4, +1.6] | -0.5 [-2.5, +1.5] | **yes** |
| pre_curve equal budget M1: 20x2 - 40x1 (points) | -0.1 [-1.7, +1.5] | -0.2 [-1.9, +1.4] | **yes** |
| pre_curve equal budget M1: 8x5 - 40x1 (points) | -1.4 [-3.5, +0.8] | -1.7 [-3.9, +0.5] | **yes** |
| pre_curve equal budget M2: 10x4 - 40x1 (points) | -2.6 [-4.9, -0.1] | -2.4 [-4.6, +0.1] (interval now includes 0) | **yes** |
| pre_curve equal budget M2: 20x2 - 40x1 (points) | -1.4 [-3.0, +0.4] | -1.3 [-3.0, +0.5] | **yes** |
| pre_curve equal budget M2: 8x5 - 40x1 (points) | -3.3 [-5.6, -0.7] | -3.3 [-5.6, -0.7] | no |
| pre_curve equal budget M3: 10x4 - 40x1 (points) | -2.3 [-4.3, -0.2] | -2.5 [-4.5, -0.3] | **yes** |
| pre_curve equal budget M3: 20x2 - 40x1 (points) | -1.3 [-2.7, +0.1] | -1.3 [-2.7, +0.3] | no |
| pre_curve equal budget M3: 8x5 - 40x1 (points) | -3.0 [-5.1, -0.5] | -3.0 [-5.3, -0.5] | no |
| pre_curve equal budget M3+plan: 10x4 - 40x1 (points) | -3.2 [-5.1, -1.0] | -3.1 [-5.1, -0.9] | **yes** |
| pre_curve equal budget M3+plan: 20x2 - 40x1 (points) | -1.5 [-2.9, -0.0] | -1.5 [-3.0, -0.0] | no |
| pre_curve equal budget M3+plan: 8x5 - 40x1 (points) | -3.8 [-5.8, -1.5] | -3.8 [-5.7, -1.4] | no |
| pre-event alarms minus chance, STAC-Single, ALL_FAILURES, alarm >= 1 call(s) before the event (points, n_fail) | +15.2 [+11.5, +18.8] (509) | +14.5 [+10.8, +18.4] (510) | no |
| pre-event alarms minus chance, STAC-Single, ALL_FAILURES, alarm >= 2 call(s) before the event (points, n_fail) | +12.5 [+9.1, +15.8] (509) | +12.1 [+8.8, +15.6] (510) | no |
| pre-event alarms minus chance, STAC-Single, ALL_FAILURES, alarm >= 4 call(s) before the event (points, n_fail) | +9.9 [+6.8, +13.3] (509) | +9.5 [+6.4, +12.5] (510) | **yes** |
| pre-event alarms minus chance, STAC-Single, grasp_fail, alarm >= 1 call(s) before the event (points, n_fail) | +16.9 [+12.0, +21.9] (302) | +16.3 [+11.7, +21.1] (301) | **yes** |
| pre-event alarms minus chance, STAC-Single, grasp_fail, alarm >= 2 call(s) before the event (points, n_fail) | +13.1 [+9.0, +17.6] (302) | +12.8 [+8.6, +17.5] (301) | no |
| pre-event alarms minus chance, STAC-Single, grasp_fail, alarm >= 4 call(s) before the event (points, n_fail) | +8.1 [+4.4, +12.2] (302) | +7.8 [+4.1, +11.4] (301) | no |
| pre-event alarms minus chance, STAC-Single, lost_object, alarm >= 1 call(s) before the event (points, n_fail) | +10.7 [-0.8, +22.5] (51) | +10.5 [+0.4, +22.3] (51) (interval now excludes 0) | **yes** |
| pre-event alarms minus chance, STAC-Single, lost_object, alarm >= 2 call(s) before the event (points, n_fail) | +9.0 [-0.9, +20.6] (51) | +8.9 [-1.4, +20.5] (51) | no |
| pre-event alarms minus chance, STAC-Single, lost_object, alarm >= 4 call(s) before the event (points, n_fail) | +10.8 [+0.4, +22.3] (51) | +10.9 [+0.2, +21.8] (51) | no |
| pre-event alarms minus chance, STAC-Single, misplace, alarm >= 1 call(s) before the event (points, n_fail) | +12.6 [+5.0, +21.0] (105) | +11.5 [+3.3, +19.8] (106) | **yes** |
| pre-event alarms minus chance, STAC-Single, misplace, alarm >= 2 call(s) before the event (points, n_fail) | +11.8 [+4.2, +20.1] (105) | +10.7 [+3.2, +18.3] (106) | **yes** |
| pre-event alarms minus chance, STAC-Single, misplace, alarm >= 4 call(s) before the event (points, n_fail) | +12.6 [+5.1, +20.8] (105) | +11.5 [+4.1, +19.8] (106) | **yes** |
| pre-event alarms minus chance, STAC-Single, other, alarm >= 1 call(s) before the event (points, n_fail) | +9.5 [-3.3, +22.4] (31) | +8.9 [-3.5, +21.8] (32) | **yes** |
| pre-event alarms minus chance, STAC-Single, other, alarm >= 2 call(s) before the event (points, n_fail) | +10.7 [-1.6, +25.8] (31) | +10.0 [-2.4, +23.0] (32) | **yes** |
| pre-event alarms minus chance, STAC-Single, other, alarm >= 4 call(s) before the event (points, n_fail) | +9.6 [-1.6, +23.4] (31) | +9.0 [-2.2, +21.6] (32) | **yes** |
| pre-event alarms minus chance, STAC-Single, wrong_object, alarm >= 1 call(s) before the event (points, n_fail) | +23.7 [+4.9, +43.7] (20) | +23.7 [+4.9, +43.7] (20) | no |
| pre-event alarms minus chance, STAC-Single, wrong_object, alarm >= 2 call(s) before the event (points, n_fail) | +18.8 [+1.0, +37.7] (20) | +18.8 [+1.0, +37.7] (20) | no |
| pre-event alarms minus chance, STAC-Single, wrong_object, alarm >= 4 call(s) before the event (points, n_fail) | +20.6 [+3.5, +39.3] (20) | +20.6 [+3.5, +39.3] (20) | no |

Notes:

- The 'twin gate' row of Table D4 is an opvalue_own result (stage S-C2).
- B4 'scene predictors 55-61': M6 55.3 -> 54.7; max over models 60.7 -> 60.7 (draft range: M6 to the best model).
- B10 event statistics: own_event_conditioned.py is an S-C2 step (it also scores the probes).
