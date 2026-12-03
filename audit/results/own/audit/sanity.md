# F-audit sanity checks

Official score() agreement: per-fold pooled `official_q25`/all AUROC of `full` equals result.json (core.score) for 150 (fold, seed) runs (|diff| < 1e-8).

init_knn is seen-only by design (9 unseen sets absent).
Probes are trained only for ['all40'] (lead's queue trim); 160 probe/seed sets of the other real settings are absent by that decision (their probe rows = the all40-trained probes under all40@<suite>).

Other incomplete detector/seed sets: 0.

## (a) RUN (within / atrisk / q=0.25) must be 0.5 exactly for task-constant detectors

| setting | protocol | detector | seed0 | seed1 | seed2 | ens | det value | pass |
|---|---|---|---|---|---|---|---|---|
| libero_10 | seen | task_prior |  |  |  |  | 0.500000 | PASS |
| libero_10 | seen | step_index |  |  |  |  | 0.500000 | PASS |
| libero_10 | unseen | task_prior |  |  |  |  | 0.500000 | PASS |
| libero_10 | unseen | step_index |  |  |  |  | 0.500000 | PASS |
| libero_spatial | seen | task_prior |  |  |  |  | 0.500000 | PASS |
| libero_spatial | seen | step_index |  |  |  |  | 0.500000 | PASS |
| libero_spatial | unseen | task_prior |  |  |  |  | 0.500000 | PASS |
| libero_spatial | unseen | step_index |  |  |  |  | 0.500000 | PASS |
| libero_goal | seen | task_prior |  |  |  |  | 0.500000 | PASS |
| libero_goal | seen | step_index |  |  |  |  | 0.500000 | PASS |
| libero_goal | unseen | task_prior |  |  |  |  | 0.500000 | PASS |
| libero_goal | unseen | step_index |  |  |  |  | 0.500000 | PASS |
| libero_object | seen | task_prior |  |  |  |  | 0.500000 | PASS |
| libero_object | seen | step_index |  |  |  |  | 0.500000 | PASS |
| libero_object | unseen | task_prior |  |  |  |  | 0.500000 | PASS |
| libero_object | unseen | step_index |  |  |  |  | 0.500000 | PASS |
| all40 | seen | task_prior |  |  |  |  | 0.500000 | PASS |
| all40 | seen | step_index |  |  |  |  | 0.500000 | PASS |
| all40 | seen | lang_only | 0.500000 | 0.500000 | 0.500000 | 0.500000 |  | PASS |
| all40 | unseen | task_prior |  |  |  |  | 0.500000 | PASS |
| all40 | unseen | step_index |  |  |  |  | 0.500000 | PASS |
| all40 | unseen | lang_only | 0.500000 | 0.500000 | 0.500000 | 0.500000 |  | PASS |
| all40@libero_10 | seen | task_prior |  |  |  |  | 0.500000 | PASS |
| all40@libero_10 | seen | step_index |  |  |  |  | 0.500000 | PASS |
| all40@libero_10 | seen | lang_only | 0.500000 | 0.500000 | 0.500000 | 0.500000 |  | PASS |
| all40@libero_10 | unseen | task_prior |  |  |  |  | 0.500000 | PASS |
| all40@libero_10 | unseen | step_index |  |  |  |  | 0.500000 | PASS |
| all40@libero_10 | unseen | lang_only | 0.500000 | 0.500000 | 0.500000 | 0.500000 |  | PASS |
| all40@libero_spatial | seen | task_prior |  |  |  |  | 0.500000 | PASS |
| all40@libero_spatial | seen | step_index |  |  |  |  | 0.500000 | PASS |
| all40@libero_spatial | seen | lang_only | 0.500000 | 0.500000 | 0.500000 | 0.500000 |  | PASS |
| all40@libero_spatial | unseen | task_prior |  |  |  |  | 0.500000 | PASS |
| all40@libero_spatial | unseen | step_index |  |  |  |  | 0.500000 | PASS |
| all40@libero_spatial | unseen | lang_only | 0.500000 | 0.500000 | 0.500000 | 0.500000 |  | PASS |
| all40@libero_goal | seen | task_prior |  |  |  |  | 0.500000 | PASS |
| all40@libero_goal | seen | step_index |  |  |  |  | 0.500000 | PASS |
| all40@libero_goal | seen | lang_only | 0.500000 | 0.500000 | 0.500000 | 0.500000 |  | PASS |
| all40@libero_goal | unseen | task_prior |  |  |  |  | 0.500000 | PASS |
| all40@libero_goal | unseen | step_index |  |  |  |  | 0.500000 | PASS |
| all40@libero_goal | unseen | lang_only | 0.500000 | 0.500000 | 0.500000 | 0.500000 |  | PASS |
| all40@libero_object | seen | task_prior |  |  |  |  | 0.500000 | PASS |
| all40@libero_object | seen | step_index |  |  |  |  | 0.500000 | PASS |
| all40@libero_object | seen | lang_only | 0.500000 | 0.500000 | 0.500000 | 0.500000 |  | PASS |
| all40@libero_object | unseen | task_prior |  |  |  |  | 0.500000 | PASS |
| all40@libero_object | unseen | step_index |  |  |  |  | 0.500000 | PASS |
| all40@libero_object | unseen | lang_only | 0.500000 | 0.500000 | 0.500000 | 0.500000 |  | PASS |

(a) overall: PASS

## (b) Window scores permuted within (fold, task): RUN should be ~0.5

| setting | protocol/detector/seed | mean RUN over permutations | sd | n_perm |
|---|---|---|---|---|
| libero_10 | seen/stac_single/seeddet | 0.5000 | 0.0232 | 200 |
| libero_10 | unseen/stac_single/seeddet | 0.4994 | 0.0195 | 200 |
| libero_spatial | seen/stac_single/seeddet | 0.4999 | 0.0318 | 200 |
| libero_spatial | unseen/stac_single/seeddet | 0.4960 | 0.0306 | 200 |
| libero_goal | seen/stac_single/seeddet | 0.5022 | 0.0308 | 200 |
| libero_goal | unseen/stac_single/seeddet | 0.4984 | 0.0279 | 200 |
| libero_object | seen/stac_single/seeddet | 0.5000 | 0.0360 | 200 |
| libero_object | unseen/stac_single/seeddet | 0.5032 | 0.0397 | 200 |
| all40 | seen/full/seed0 | 0.4996 | 0.0133 | 200 |
| all40 | seen/full/seedens | 0.5004 | 0.0140 | 200 |
| all40 | seen/stac_single/seeddet | 0.4976 | 0.0145 | 200 |
| all40 | seen/safe_mlp/seedens | 0.4992 | 0.0138 | 200 |
| all40 | unseen/full/seed0 | 0.5011 | 0.0137 | 200 |
| all40 | unseen/full/seedens | 0.4998 | 0.0136 | 200 |
| all40 | unseen/stac_single/seeddet | 0.4995 | 0.0127 | 200 |
| all40 | unseen/safe_mlp/seedens | 0.4997 | 0.0146 | 200 |
| all40@libero_10 | seen/full/seed0 | 0.5016 | 0.0229 | 200 |
| all40@libero_10 | seen/full/seedens | 0.5000 | 0.0223 | 200 |
| all40@libero_10 | seen/stac_single/seeddet | 0.4986 | 0.0201 | 200 |
| all40@libero_10 | seen/safe_mlp/seedens | 0.4973 | 0.0224 | 200 |
| all40@libero_10 | unseen/full/seed0 | 0.5017 | 0.0224 | 200 |
| all40@libero_10 | unseen/full/seedens | 0.5015 | 0.0215 | 200 |
| all40@libero_10 | unseen/stac_single/seeddet | 0.4980 | 0.0226 | 200 |
| all40@libero_10 | unseen/safe_mlp/seedens | 0.4970 | 0.0200 | 200 |
| all40@libero_spatial | seen/full/seed0 | 0.4974 | 0.0292 | 200 |
| all40@libero_spatial | seen/full/seedens | 0.4962 | 0.0300 | 200 |
| all40@libero_spatial | seen/stac_single/seeddet | 0.4984 | 0.0292 | 200 |
| all40@libero_spatial | seen/safe_mlp/seedens | 0.4980 | 0.0286 | 200 |
| all40@libero_spatial | unseen/full/seed0 | 0.5004 | 0.0306 | 200 |
| all40@libero_spatial | unseen/full/seedens | 0.4975 | 0.0287 | 200 |
| all40@libero_spatial | unseen/stac_single/seeddet | 0.4982 | 0.0310 | 200 |
| all40@libero_spatial | unseen/safe_mlp/seedens | 0.4986 | 0.0315 | 200 |
| all40@libero_goal | seen/full/seed0 | 0.5039 | 0.0298 | 200 |
| all40@libero_goal | seen/full/seedens | 0.5019 | 0.0312 | 200 |
| all40@libero_goal | seen/stac_single/seeddet | 0.5016 | 0.0281 | 200 |
| all40@libero_goal | seen/safe_mlp/seedens | 0.4981 | 0.0277 | 200 |
| all40@libero_goal | unseen/full/seed0 | 0.5015 | 0.0295 | 200 |
| all40@libero_goal | unseen/full/seedens | 0.4977 | 0.0328 | 200 |
| all40@libero_goal | unseen/stac_single/seeddet | 0.4993 | 0.0297 | 200 |
| all40@libero_goal | unseen/safe_mlp/seedens | 0.4985 | 0.0290 | 200 |
| all40@libero_object | seen/full/seed0 | 0.4999 | 0.0359 | 200 |
| all40@libero_object | seen/full/seedens | 0.4969 | 0.0370 | 200 |
| all40@libero_object | seen/stac_single/seeddet | 0.5008 | 0.0346 | 200 |
| all40@libero_object | seen/safe_mlp/seedens | 0.4988 | 0.0344 | 200 |
| all40@libero_object | unseen/full/seed0 | 0.4990 | 0.0381 | 200 |
| all40@libero_object | unseen/full/seedens | 0.5044 | 0.0374 | 200 |
| all40@libero_object | unseen/stac_single/seeddet | 0.4980 | 0.0340 | 200 |
| all40@libero_object | unseen/safe_mlp/seedens | 0.5016 | 0.0342 | 200 |
