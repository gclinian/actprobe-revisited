# ActProbe official Table-1 code on released LIBERO data (CPU, server-B)

AUROC = failure-positive ROC-AUC of the max probe score within the first 25 % of the per-task max episode length (config metric: taskmax, q=0.25), x100. Mean ± population std (ddof=0) over the 3 fixed partitions shipped with the repo.

## AUROC: bundled checkpoints vs retrained vs paper

| benchmark | split | run | reference_auc (config) | bundled ckpt (evaluate) | |eval-ref| | retrained | retrain selected epoch / epochs run | paper target |
|---|---|---|---|---|---|---|---|---|
| pi0_libero | allseen | run_1 | 77.48 | 77.48 | 0.000000 | 78.69 | 20 / 70 | |
| pi0_libero | allseen | run_2 | 80.47 | 80.47 | 0.000000 | 80.18 | 95 / 145 | |
| pi0_libero | allseen | run_3 | 79.78 | 79.78 | 0.000000 | 79.38 | 35 / 85 | |
| pi0_libero | allseen | mean ± std | **79.24 ± 1.28** | **79.24 ± 1.28** | | **79.42 ± 0.61** | | **80.1** |
| pi0_libero | unseen | run_1 | 77.84 | 77.84 | 0.000000 | 78.37 | 20 / 70 | |
| pi0_libero | unseen | run_2 | 58.32 | 58.32 | 0.000000 | 61.12 | 50 / 100 | |
| pi0_libero | unseen | run_3 | 78.02 | 78.02 | 0.000000 | 79.97 | 15 / 65 | |
| pi0_libero | unseen | mean ± std | **71.39 ± 9.25** | **71.39 ± 9.25** | | **73.16 ± 8.53** | | **71.4** |
| openvla_libero | allseen | run_1 | 75.94 | 75.94 | 0.000000 | 75.75 | 75 / 125 | |
| openvla_libero | allseen | run_2 | 76.17 | 76.17 | 0.000000 | 72.84 | 70 / 120 | |
| openvla_libero | allseen | run_3 | 76.88 | 76.88 | 0.000000 | 74.20 | 60 / 110 | |
| openvla_libero | allseen | mean ± std | **76.33 ± 0.40** | **76.33 ± 0.40** | | **74.27 ± 1.19** | | **76.3** |
| openvla_libero | unseen | run_1 | 75.75 | 75.75 | 0.000000 | 75.90 | 175 / 225 | |
| openvla_libero | unseen | run_2 | 74.25 | 74.25 | 0.000000 | 75.90 | 100 / 150 | |
| openvla_libero | unseen | run_3 | 71.40 | 71.40 | 0.000000 | 69.78 | 70 / 120 | |
| openvla_libero | unseen | mean ± std | **73.80 ± 1.80** | **73.80 ± 1.80** | | **73.86 ± 2.88** | | **73.8** |

## Released data (from `benchmarks/<b>/data/metrics_logs/task_*.jsonl`)

Rows = policy calls (one row per action chunk). `raw` = every episode in the files; `cohort` = the episodes the official launcher actually uses (loader drops T<5; openvla_libero is subsampled to 50/task with the official stratified `subsample_50eps(seed=42)`). Feature means: `ep` = mean over episodes of the per-episode mean over all rows (row t=0 has chunk_mse = 0 by construction); `step` = mean over all rows pooled. S = success, F = failure. `at cap` = episodes whose length equals the benchmark's maximum length (the step limit: pi0_libero 104 rows, openvla_libero 520 rows), i.e. timeouts.

### pi0_libero — raw (500 episodes)

| task | eps | fails | success % | fails / succ at cap | len min/med/max | med len S / F | chunk_mse S / F (ep) | chunk_mse S / F (step) | action_norm S / F (ep) | action_norm S / F (step) |
|---|---|---|---|---|---|---|---|---|---|---|
| task_0 | 50 | 10 | 80.0 | 10 / 0 | 49/55.5/104 | 54.0 / 104.0 | 0.01944 / 0.16452 | 0.01949 / 0.16452 | 0.4404 / 0.4266 | 0.4401 / 0.4266 |
| task_1 | 50 | 1 | 98.0 | 1 / 0 | 45/51.5/104 | 51.0 / 104.0 | 0.02340 / 0.08235 | 0.02453 / 0.08235 | 0.4643 / 0.4360 | 0.4636 / 0.4360 |
| task_2 | 50 | 21 | 58.0 | 9 / 0 | 41/53.5/104 | 50.0 / 75.0 | 0.02781 / 0.30529 | 0.02891 / 0.40550 | 0.4325 / 0.4710 | 0.4313 / 0.4864 |
| task_3 | 50 | 3 | 94.0 | 2 / 0 | 40/45.0/104 | 45.0 / 104.0 | 0.01998 / 0.02190 | 0.02052 / 0.02109 | 0.4350 / 0.4402 | 0.4347 / 0.4418 |
| task_4 | 50 | 14 | 72.0 | 9 / 0 | 43/51.0/104 | 49.0 / 104.0 | 0.02644 / 0.03451 | 0.02802 / 0.03662 | 0.4297 / 0.4110 | 0.4282 / 0.4070 |
| task_5 | 50 | 8 | 84.0 | 6 / 0 | 27/38.0/104 | 36.0 / 104.0 | 0.00910 / 0.02876 | 0.00902 / 0.03155 | 0.4308 / 0.4670 | 0.4312 / 0.4746 |
| task_6 | 50 | 18 | 64.0 | 11 / 0 | 42/49.0/104 | 48.5 / 104.0 | 0.02458 / 0.04159 | 0.02554 / 0.04650 | 0.4222 / 0.4140 | 0.4213 / 0.4110 |
| task_7 | 50 | 0 | 100.0 | 0 / 0 | 43/50.0/97 | 50.0 / nan | 0.02813 / nan | 0.02912 / nan | 0.4483 / nan | 0.4470 / nan |
| task_8 | 50 | 47 | 6.0 | 44 / 0 | 76/104.0/104 | 82.0 / 104.0 | 0.01620 / 0.39861 | 0.01640 / 0.40288 | 0.4204 / 0.5521 | 0.4203 / 0.5535 |
| task_9 | 50 | 12 | 76.0 | 8 / 0 | 47/55.5/104 | 54.5 / 104.0 | 0.02048 / 0.31718 | 0.02106 / 0.37156 | 0.4362 / 0.4900 | 0.4361 / 0.4998 |
| **ALL** | 500 | 134 | 73.2 | 100 / 0 | 27/52.0/104 | 50.0 / 104.0 | 0.02192 / 0.24035 | 0.02308 / 0.26919 | 0.4390 / 0.4827 | 0.4387 / 0.4899 |

### pi0_libero (raw = cohort: all 500 episodes used)

### openvla_libero — raw (1998 episodes)

| task | eps | fails | success % | fails / succ at cap | len min/med/max | med len S / F | chunk_mse S / F (ep) | chunk_mse S / F (step) | action_norm S / F (ep) | action_norm S / F (step) |
|---|---|---|---|---|---|---|---|---|---|---|
| task_0 | 200 | 84 | 58.0 | 84 / 0 | 250/398.5/520 | 280.0 / 520.0 | 0.03607 / 0.04339 | 0.03720 / 0.04339 | 0.4360 / 0.4126 | 0.4347 / 0.4126 |
| task_1 | 200 | 44 | 78.0 | 44 / 0 | 215/276.5/520 | 266.0 / 520.0 | 0.03997 / 0.03318 | 0.04007 / 0.03318 | 0.4597 / 0.4251 | 0.4583 / 0.4251 |
| task_2 | 200 | 48 | 76.0 | 48 / 0 | 207/304.5/520 | 288.5 / 520.0 | 0.02528 / 0.02708 | 0.02590 / 0.02708 | 0.4271 / 0.3972 | 0.4253 / 0.3972 |
| task_3 | 200 | 74 | 63.0 | 74 / 0 | 187/335.5/520 | 262.5 / 520.0 | 0.02187 / 0.04300 | 0.02215 / 0.04300 | 0.4328 / 0.4032 | 0.4322 / 0.4032 |
| task_4 | 200 | 116 | 42.0 | 116 / 0 | 215/520.0/520 | 252.0 / 520.0 | 0.02098 / 0.04585 | 0.02085 / 0.04585 | 0.4277 / 0.4010 | 0.4261 / 0.4010 |
| task_5 | 200 | 39 | 80.5 | 39 / 0 | 139/197.0/520 | 185.0 / 520.0 | 0.00915 / 0.02565 | 0.00961 / 0.02565 | 0.4299 / 0.4181 | 0.4296 / 0.4181 |
| task_6 | 200 | 116 | 42.0 | 116 / 0 | 189/520.0/520 | 237.0 / 520.0 | 0.02675 / 0.04863 | 0.02758 / 0.04863 | 0.4238 / 0.4057 | 0.4225 / 0.4057 |
| task_7 | 200 | 80 | 60.0 | 80 / 0 | 218/324.0/520 | 277.0 / 520.0 | 0.04393 / 0.05120 | 0.04489 / 0.05120 | 0.4457 / 0.4117 | 0.4448 / 0.4117 |
| task_8 | 200 | 149 | 25.5 | 149 / 0 | 323/520.0/520 | 420.0 / 520.0 | 0.03219 / 0.04984 | 0.03289 / 0.04984 | 0.4210 / 0.4044 | 0.4207 / 0.4044 |
| task_9 | 198 | 98 | 50.5 | 98 / 0 | 213/511.0/520 | 317.0 / 520.0 | 0.03605 / 0.03660 | 0.03683 / 0.03660 | 0.4309 / 0.4087 | 0.4301 / 0.4087 |
| **ALL** | 1998 | 848 | 57.6 | 848 / 0 | 139/382.0/520 | 272.0 / 520.0 | 0.02871 / 0.04323 | 0.03031 / 0.04323 | 0.4353 / 0.4073 | 0.4340 / 0.4073 |

### openvla_libero — cohort (500 episodes)

| task | eps | fails | success % | fails / succ at cap | len min/med/max | med len S / F | chunk_mse S / F (ep) | chunk_mse S / F (step) | action_norm S / F (ep) | action_norm S / F (step) |
|---|---|---|---|---|---|---|---|---|---|---|
| task_0 | 50 | 21 | 58.0 | 21 / 0 | 250/473.0/520 | 281.0 / 520.0 | 0.04051 / 0.04099 | 0.04213 / 0.04099 | 0.4358 / 0.4120 | 0.4340 / 0.4120 |
| task_1 | 50 | 11 | 78.0 | 11 / 0 | 237/284.0/520 | 269.0 / 520.0 | 0.04029 / 0.03421 | 0.04065 / 0.03421 | 0.4594 / 0.4230 | 0.4586 / 0.4230 |
| task_2 | 50 | 12 | 76.0 | 12 / 0 | 209/302.0/520 | 281.5 / 520.0 | 0.02642 / 0.03544 | 0.02732 / 0.03544 | 0.4274 / 0.3968 | 0.4258 / 0.3968 |
| task_3 | 50 | 18 | 64.0 | 18 / 0 | 197/323.0/520 | 264.5 / 520.0 | 0.02141 / 0.05791 | 0.02119 / 0.05791 | 0.4342 / 0.4015 | 0.4345 / 0.4015 |
| task_4 | 50 | 29 | 42.0 | 29 / 0 | 224/520.0/520 | 249.0 / 520.0 | 0.01711 / 0.04402 | 0.01674 / 0.04402 | 0.4276 / 0.3998 | 0.4251 / 0.3998 |
| task_5 | 50 | 10 | 80.0 | 10 / 0 | 139/196.5/520 | 186.5 / 520.0 | 0.00923 / 0.02383 | 0.00941 / 0.02383 | 0.4295 / 0.4234 | 0.4289 / 0.4234 |
| task_6 | 50 | 29 | 42.0 | 29 / 0 | 189/520.0/520 | 231.0 / 520.0 | 0.02657 / 0.04811 | 0.02765 / 0.04811 | 0.4237 / 0.4051 | 0.4224 / 0.4051 |
| task_7 | 50 | 20 | 60.0 | 20 / 0 | 218/330.0/520 | 273.0 / 520.0 | 0.04220 / 0.05513 | 0.04419 / 0.05513 | 0.4459 / 0.4102 | 0.4449 / 0.4102 |
| task_8 | 50 | 37 | 26.0 | 37 / 0 | 323/520.0/520 | 431.0 / 520.0 | 0.03254 / 0.04889 | 0.03339 / 0.04889 | 0.4207 / 0.4047 | 0.4204 / 0.4047 |
| task_9 | 50 | 25 | 50.0 | 25 / 0 | 213/495.5/520 | 311.0 / 520.0 | 0.03284 / 0.02875 | 0.03475 / 0.02875 | 0.4324 / 0.4110 | 0.4322 / 0.4110 |
| **ALL** | 500 | 212 | 57.6 | 212 / 0 | 139/379.0/520 | 267.0 / 520.0 | 0.02858 / 0.04361 | 0.03059 / 0.04361 | 0.4354 / 0.4072 | 0.4343 / 0.4072 |

## Notes

- **Evaluate (bundled checkpoints)**: all 27 runs reproduce `reference_auc` exactly (|diff| = 0); `evaluate/summary.json` is identical to the shipped `artifacts/table1/reference_results.json`. Against the paper, 7 of 9 cells agree to within 0.06; **pi0_libero allseen is 79.24 vs paper 80.1 (-0.86)** and pi05_robocasa_multistage allseen is 82.95 vs 82.7 (+0.26). Those two gaps are already in the release, not caused by this machine.
- **Retraining** uses the official recipe (CPU, 1 thread, deterministic algorithms, seed 0, AdamW 1e-3, cosine T_max=400, val every 5 epochs, early stop after 50 epochs without val gain). It is **bit-exact repeatable on this machine**: a second pi0_libero retrain (`cache/tmp/ap_det_pi0`) gave identical `model.pt` sha256 for all 6 runs. Retrained checkpoints still **do not reproduce the bundled ones**: per-run differences are up to 3.3 AUROC (openvla allseen run_2 72.84 vs 76.17), and openvla allseen mean is 74.27 vs 76.33 bundled / 76.3 paper. The bundled .pt files carry no `selected_epoch`, so the provenance of the difference (other hardware/torch build or a different selection) cannot be checked from the release.
- **openvla unseen run_1 and run_2 both retrain to 75.8987**. This is a coincidence, not a copy: the two runs share the same test set (tasks 4, 5, 7) and have different checkpoints (selected epochs 175 vs 100) and different per-episode scores (max |diff| 0.28, rank corr 0.87), and both happen to get 4075 of 5369 concordant pairs.
- **The "unseen" protocol is weaker than three independent task holdouts.** Each unseen partition holds out 3 tasks (150 test episodes). pi0 runs 1 and 3 both hold out {4,5,7} and run 2 holds out {0,4,5}; openvla runs 1 and 2 both hold out {4,5,7} and run 3 holds out {0,1,3}. Validation (model selection) episodes come from the training tasks. pi0 task_7 has 0 failures, so in pi0 unseen runs 1 and 3 all test failures come from tasks 4 and 5. pi0 unseen run_2 (holding out task_0) is the 58-61 outlier that drives the 8.5-9.3 std.
- **What a row is**: pi0 rows = policy calls with replan_steps=5 (104 rows = 520 env steps), and chunk_mse = MSE on the overlap of consecutive predicted chunks. OpenVLA has execution horizon 1 (`benchmarks/openvla_libero/scripts/collect/extract_features.py`), so a row is one env step (cap 520), and "chunk_mse" is the MSE between consecutive single 7-D actions.
- **Failures are mostly timeouts** (length = cap): openvla_libero 848/848 failures (cohort 212/212); pi0_libero 100/134. The other 34 pi0 failures end before the cap (e.g. task_2: 9 of 21 failures at the cap). No success reaches the cap. Successes and failures differ strongly in length, but the AUROC window (first ceil(0.25 x per-task max length) rows) is shorter than every episode, so length itself is not visible inside the window. The only time signal the probe gets is the absolute step index / 100.
- **Wall times** (CPU, server-B, launcher forces 1 thread): env install 140 s (torch wheel 28 s); evaluate of all 9 cells 37 s; LIBERO retrain 8429 s in total (pi0 runs 10-36 s each; openvla runs 656-3096 s each). openvla slowed from ~8 s to ~40 s per epoch between about 13:20 and 14:10 while another job of this run (`wm_an_run.py`, 12 worker processes) loaded the machine (load average 18-24 on 24 CPUs). The 3096 s for openvla allseen run_2 is mostly that contention.
- Output sizes: no file above 5 MB (largest `predictions.npz` is under 1 MB). The `model.pt` and `predictions.npz` files are git-ignored by the branch `.gitignore`.

## Commands

```bash
# all from the worktree root, after: source $RUN/worktrees/worldmodel/wm_env.sh   (RUN=<WAM_ROOT>)
# 1. environment (140 s; log logs/ap_env_install.log; freeze logs/ap_env_freeze.txt) -- scripts/ap_install_env.sh does steps 1b-1c
UV_PYTHON_DOWNLOADS=never <HOME>/.local/bin/uv venv --python 3.11 $RUN/env_ap      # CPython 3.11.15 (existing uv-managed interpreter)
uv pip install --python $RUN/env_ap/bin/python 'torch==2.10.0' --index-url https://download.pytorch.org/whl/cpu
uv pip install --python $RUN/env_ap/bin/python -r requirements-table1.txt pandas matplotlib tqdm
# 2. evaluate bundled checkpoints, all 9 cells / 27 runs (37 s wall; log logs/ap_evaluate.log)
ACTPROBE_PYTHON=$RUN/env_ap/bin/python bash scripts/run_table1.sh --output results/ap_table1/evaluate
# 3. retrain the two LIBERO settings with the official recipe (8429 s wall, tmux wm-ap-train; log logs/ap_train_libero.log)
bash scripts/ap_train_libero.sh    # = ACTPROBE_PYTHON=... bash scripts/run_table1.sh --mode train --benchmarks pi0_libero openvla_libero --output results/ap_table1/train_libero
# 3b. determinism check (second pi0_libero retrain, outside results/; log logs/ap_determinism_pi0.log)
ACTPROBE_PYTHON=$RUN/env_ap/bin/python bash scripts/run_table1.sh --mode train --benchmarks pi0_libero --output $RUN/cache/tmp/ap_det_pi0
# 4. this summary
$RUN/env_ap/bin/python -B scripts/ap_summarize.py --evaluate results/ap_table1/evaluate --train results/ap_table1/train_libero --out results/ap_table1 --commands <this file>
```

