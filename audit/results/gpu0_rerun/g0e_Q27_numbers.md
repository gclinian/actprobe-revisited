# Q27: numbers from the complete campaign 8 on the valid sets

[exp-G0E], 2026-11-21 05:40. Numbers only; no verdict. Registered text (predictions.tsv, row Q27; rounds/06/REPORT.md §2):
"(a) within-task outcome correlation among the three rollouts of a scene displaced by 3 mm between 0.40 and 0.55;
(b) correlation between rollouts of the displaced and of the original scene with different noise seeds between 0.17
and 0.27". Planned analysis: `bash scripts/perturb_rep_pipeline.sh` + `scripts/lead_check_perturb_rep.py` on campaign 8
with the valid campaign-4 and campaign-1/2 sets.

## Sources

- Pipeline: step D06 of stage S-D (`bash scripts/g0b_rebuild.sh S-D`, real, 2026-11-21 05:33:57-05:34:47, rc 0,
  checkpoint e1614f3) -> `results/perturb_rep/D1_within.csv`, `D2_cross.csv`, `D3_latent.csv`, `summary.md`
  (n_boot 2000; [init] = scenes resampled within task, [task] = tasks resampled).
- Lead check: `bash scripts/g0b_run.sh scratch/g0b/out/real_S-D/root python -B scripts/lead_check_perturb_rep.py`
  (no arguments needed; it reads `data/smolvla_nominal/campaign{4,8,1,2}/episodes.jsonl` relative to the working
  directory, so it must run with the overlay root as working directory, which `g0b_run.sh` does; 10 s CPU, guard on).
  Output: `scratch/g0e/g0e_lead_check_perturb_rep.txt`. Bootstrap: scenes within task, 2000 draws, rng seed 0.

## Episodes

| set | resolves to | records used | GPU of the used records |
|---|---|---|---|
| displaced, campaign 4 at 3 mm, noise seed 0 | `data/smolvla_nominal/campaign4_valid` | 500 | all GPU 1 (500) |
| displaced, campaign 8, noise seeds 2 and 3 | `data/smolvla_nominal/campaign8` (GPU-1-only campaign) | 1,000 (500 + 500) | all GPU 1 (1,000) |
| original, campaign 1 LIBERO-10 seed 0 | `data/smolvla_nominal/campaign1_valid` | 500 | all GPU 1 (500) |
| original, campaign 2 LIBERO-10 seeds 2-5 | `data/smolvla_nominal/campaign2_valid` | 2,000 | all GPU 1 (2,000) |

Every record used is a GPU-1 record (`scripts/g0e_q27_provenance.py`, same selection as the lead check, output
`scratch/g0e/g0e_q27_provenance.json`: every_used_record_gpu1 = true; every record of the four files is GPU 1; no key has
more than one record). The guard of the overlay (R2: any episodes.jsonl record with gpu != '1' stops the process) was on
for both the pipeline and the lead check and did not fire.
Scenes: 500 displaced scenes (10 LIBERO-10 tasks x 50 initial states), each with 3 displaced rollouts (1,500 episodes).
The pipeline's original side is the exact-replicate set of results/rep (2,750 episodes: campaign 1 seed 0, seed 1 in the
five LIVING_ROOM tasks only, campaign 2 seeds 2-5); the lead check's original side excludes seed 1 everywhere (2,500).

## (a) within-task outcome correlation among the three rollouts of a 3 mm displaced scene

| computation | value | interval | scenes / episodes / pairs |
|---|---|---|---|
| pipeline D1 (pooled pairwise ICC) | 0.490 | [init 0.413, 0.558] [task 0.406, 0.593] | 500 scenes, 1,500 episodes, 1,500 within-scene pairs |
| lead check | 0.490 | [0.411, 0.553] | 500 scenes with 3 rollouts |

Registered range 0.40-0.55: the point estimates lie inside (pipeline and lead check).
For comparison (same scenes, pipeline): original scene on the same seeds 0.448 [init 0.369, 0.510]; all exact replicates
0.479 [init 0.414, 0.529]; displaced minus original (same seeds) +0.042 [init -0.049, +0.132] [task +0.011, +0.093];
displaced minus original (all exact) +0.011 [init -0.079, +0.095] [task -0.026, +0.057]. Lead check: original same seeds
0.448 [0.371, 0.509], all replicates 0.480 [0.416, 0.529], difference 0.010 [-0.077, 0.092].

## (b) displaced x original rollouts with different noise seeds

| computation | value | interval | pairs |
|---|---|---|---|
| pipeline D2, (ii) different noise seed | 0.246 | [init 0.175, 0.305] [task 0.216, 0.279] | 6,750 pairs (every displaced rollout x every original exact replicate with another seed), 500 scenes |
| lead check, different noise seed | 0.258 | [0.193, 0.322] | 6,000 pairs (original seeds 0, 2-5 only) |

Registered range 0.17-0.27: the point estimates lie inside (pipeline 0.246, lead check 0.258); the upper ends of both
intervals (0.305, 0.322) lie above 0.27.
The two numbers differ because the definitions differ: the pipeline includes campaign-1 seed 1 as an original replicate in
the five LIVING_ROOM tasks (exact there) and uses one task rate over the episodes entering the pairs; the lead check
excludes seed 1 and centres the displaced and original outcomes on their own task rates.
Same noise seed (for reference): pipeline 0.257 [init 0.176, 0.322] (1,500 pairs); lead check 0.269 [0.196, 0.337].
Latent correlation of the two scene failure probabilities: pipeline D3 0.507 [init 0.380, 0.618] [task 0.461, 0.563]
(original all exact; 0.525 with the original on the same seeds); lead check 0.532 [0.418, 0.652].
Failure rates (lead check): displaced 29.6 % [26.7, 32.7]; original on the same seeds 30.9 % [28.1, 33.7].

## Before the re-run

The snapshot `results_before_gpu0_rerun/perturb_rep` was built 2026-11-19 11:07 with 0 campaign-8 episodes (campaign-4
3 mm episodes only): D1 and D3 are empty files there, so (a) has no earlier value. Its D2 (one displaced rollout per
scene, campaign 4 seed 0, partly GPU 0) was 0.212 [init 0.128, 0.287] (2,250 pairs); the registration's "campaign 4, one
rollout: 0.22" is the perturb S3 value at 3 mm (0.216 before, 0.213 after the rebuild, results/perturb/S3_different_noise.csv).
