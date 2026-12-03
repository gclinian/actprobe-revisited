# Experiment C sanity checks

Official score() agreement: per-fold pooled `official_q25`/all AUROC of `full` equals result.json (core.score) for 156 (fold, seed) runs (|diff| < 1e-8).

## (a) RUN (within / atrisk / q=0.25) must be 0.5 exactly for task-constant detectors

| benchmark | protocol | detector | RUN seed0 | seed1 | seed2 | ens | det value | pass |
|---|---|---|---|---|---|---|---|---|
| pi0_libero | seen | task_prior |  |  |  |  | 0.500000 | PASS |
| pi0_libero | seen | step_index |  |  |  |  | 0.500000 | PASS |
| pi0_libero | seen | lang_only | 0.500000 | 0.500000 | 0.500000 | 0.500000 |  | PASS |
| pi0_libero | seen | lang_logreg |  |  |  |  | 0.500000 | PASS |
| pi0_libero | seen | lang_knn |  |  |  |  | 0.500000 | PASS |
| pi0_libero | unseen | task_prior |  |  |  |  | 0.500000 | PASS |
| pi0_libero | unseen | step_index |  |  |  |  | 0.500000 | PASS |
| pi0_libero | unseen | lang_only | 0.500000 | 0.500000 | 0.500000 | 0.500000 |  | PASS |
| pi0_libero | unseen | lang_logreg |  |  |  |  | 0.500000 | PASS |
| pi0_libero | unseen | lang_knn |  |  |  |  | 0.500000 | PASS |
| openvla_libero | seen | task_prior |  |  |  |  | 0.500000 | PASS |
| openvla_libero | seen | step_index |  |  |  |  | 0.500000 | PASS |
| openvla_libero | seen | lang_only | 0.500000 | 0.500000 | 0.500000 | 0.500000 |  | PASS |
| openvla_libero | seen | lang_logreg |  |  |  |  | 0.500000 | PASS |
| openvla_libero | seen | lang_knn |  |  |  |  | 0.500000 | PASS |
| openvla_libero | unseen | task_prior |  |  |  |  | 0.500000 | PASS |
| openvla_libero | unseen | step_index |  |  |  |  | 0.500000 | PASS |
| openvla_libero | unseen | lang_only | 0.500000 | 0.500000 | 0.500000 | 0.500000 |  | PASS |
| openvla_libero | unseen | lang_logreg |  |  |  |  | 0.500000 | PASS |
| openvla_libero | unseen | lang_knn |  |  |  |  | 0.500000 | PASS |
| groot_robocasa | seen | task_prior |  |  |  |  | 0.500000 | PASS |
| groot_robocasa | seen | step_index |  |  |  |  | 0.500000 | PASS |
| groot_robocasa | seen | lang_only | 0.500000 | 0.500000 | 0.500000 | 0.500000 |  | PASS |
| groot_robocasa | seen | lang_logreg |  |  |  |  | 0.500000 | PASS |
| groot_robocasa | seen | lang_knn |  |  |  |  | 0.500000 | PASS |
| groot_robocasa | unseen | task_prior |  |  |  |  | 0.500000 | PASS |
| groot_robocasa | unseen | step_index |  |  |  |  | 0.500000 | PASS |
| groot_robocasa | unseen | lang_only | 0.500000 | 0.500000 | 0.500000 | 0.500000 |  | PASS |
| groot_robocasa | unseen | lang_logreg |  |  |  |  | 0.500000 | PASS |
| groot_robocasa | unseen | lang_knn |  |  |  |  | 0.500000 | PASS |
| pi05_robocasa | seen | task_prior |  |  |  |  | 0.500000 | PASS |
| pi05_robocasa | seen | step_index |  |  |  |  | 0.500000 | PASS |
| pi05_robocasa | unseen | task_prior |  |  |  |  | 0.500000 | PASS |
| pi05_robocasa | unseen | step_index |  |  |  |  | 0.500000 | PASS |
| pi05_robocasa_multistage | seen | task_prior |  |  |  |  | 0.500000 | PASS |
| pi05_robocasa_multistage | seen | step_index |  |  |  |  | 0.500000 | PASS |
| pi05_robocasa_multistage | unseen | task_prior |  |  |  |  | 0.500000 | PASS |
| pi05_robocasa_multistage | unseen | step_index |  |  |  |  | 0.500000 | PASS |

For pi0.5 (embedding per instruction) lang_* are not constant within task; shown for reference:

- pi05_robocasa/seen/lang_only: RUN mean 0.5382 (ens 0.5441)
- pi05_robocasa/seen/lang_logreg: RUN mean 0.5420
- pi05_robocasa/seen/lang_knn: RUN mean 0.5462
- pi05_robocasa/unseen/lang_only: RUN mean 0.5106 (ens 0.5162)
- pi05_robocasa/unseen/lang_logreg: RUN mean 0.5121
- pi05_robocasa/unseen/lang_knn: RUN mean 0.5133
- pi05_robocasa_multistage/seen/lang_only: RUN mean 0.4862 (ens 0.4665)
- pi05_robocasa_multistage/seen/lang_logreg: RUN mean 0.4803
- pi05_robocasa_multistage/seen/lang_knn: RUN mean 0.4843
- pi05_robocasa_multistage/unseen/lang_only: RUN mean 0.4969 (ens 0.4855)
- pi05_robocasa_multistage/unseen/lang_logreg: RUN mean 0.4939
- pi05_robocasa_multistage/unseen/lang_knn: RUN mean 0.4947

## (b) Scores permuted within (fold, task): RUN should be ~0.5

| benchmark | protocol/detector | mean RUN over permutations | sd | n_perm |
|---|---|---|---|---|
| pi0_libero | seen/full | 0.5014 | 0.0387 | 200 |
| pi0_libero | seen/stac_cumsum | 0.5030 | 0.0403 | 200 |
| pi0_libero | unseen/full | 0.4977 | 0.0366 | 200 |
| pi0_libero | unseen/stac_cumsum | 0.5024 | 0.0359 | 200 |
| openvla_libero | seen/full | 0.5010 | 0.0296 | 200 |
| openvla_libero | seen/stac_cumsum | 0.5016 | 0.0264 | 200 |
| openvla_libero | unseen/full | 0.5003 | 0.0282 | 200 |
| openvla_libero | unseen/stac_cumsum | 0.4993 | 0.0299 | 200 |
| groot_robocasa | seen/full | 0.4994 | 0.0117 | 200 |
| groot_robocasa | seen/stac_cumsum | 0.4997 | 0.0122 | 200 |
| groot_robocasa | unseen/full | 0.5011 | 0.0112 | 200 |
| groot_robocasa | unseen/stac_cumsum | 0.5003 | 0.0117 | 200 |
| pi05_robocasa | seen/full | 0.4960 | 0.0261 | 200 |
| pi05_robocasa | seen/stac_cumsum | 0.5010 | 0.0232 | 200 |
| pi05_robocasa | unseen/full | 0.5000 | 0.0230 | 200 |
| pi05_robocasa | unseen/stac_cumsum | 0.5023 | 0.0254 | 200 |
| pi05_robocasa_multistage | seen/full | 0.5000 | 0.0434 | 200 |
| pi05_robocasa_multistage | seen/stac_cumsum | 0.5071 | 0.0429 | 200 |
| pi05_robocasa_multistage | unseen/full | 0.5000 | 0.0425 | 200 |
| pi05_robocasa_multistage | unseen/stac_cumsum | 0.4937 | 0.0423 | 200 |

## (c) seen PAPER (pooled / all / q=0.25, cohort T_g) of `full` vs round-1 retrained numbers

| benchmark | round 1 (official partitions, 1 run x 3 partitions) | CV seed0 | seed1 | seed2 | mean ± sd | ens | official_q25 (test-fold T_g) mean | diff (mean - round1) |
|---|---|---|---|---|---|---|---|---|
| pi0_libero | 79.7 | 82.5 | 83.7 | 83.5 | 83.3 ± 0.6 | 83.7 | 83.5 | +3.6 |
| openvla_libero | 75.3 | 76.3 | 73.0 | 76.1 | 75.1 ± 1.9 | 76.6 | 75.1 | -0.2 |
| groot_robocasa | 81.9 | 83.3 | 83.3 | 83.6 | 83.4 ± 0.2 | 83.6 | 83.4 | +1.5 |
| pi05_robocasa | 69.0 | 76.5 | 76.4 | 77.0 | 76.6 ± 0.3 | 77.5 | 75.3 | +7.6 |
| pi05_robocasa_multistage | 82.9 | 76.9 | 76.8 | 76.9 | 76.8 ± 0.1 | 77.8 | 76.4 | -6.1 |
