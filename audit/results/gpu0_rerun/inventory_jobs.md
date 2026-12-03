# Non-rollout GPU jobs: on which physical GPU each one ran (verified)

[exp-G0J], 2026-11-19 23:55. This verifies and completes Part 2 of `results/gpu0_rerun/inventory.md`. One row per job,
with its evidence, in `results/gpu0_rerun/inventory_jobs.csv` (2,744 rows; built by
`scratch/gpu0_jobs/build_inventory.py`; the J5 seed attribution comes from `scratch/gpu0_jobs/hs_attrib.py`).

## How the device was established

- **Device string and `CUDA_VISIBLE_DEVICES` together.** Most launchers never set `CUDA_VISIBLE_DEVICES`:
  `audit_launch.py` set it only to `""` for its CPU queue (`audit_launch.py:74` of the original), and
  `cv_launch.py`, `rl_launch.py`, the run-level smoke script and the ActProbe branch of `ownaudit_launch.py` /
  `ownaudit_retry.py` never set it. `~/.bashrc` / `.profile` do not set it either. Under those conditions `cuda:N` is
  physical GPU N. As a consistency check, the `cuda:1` jobs of the same pools ran successfully, which would fail with an
  invalid ordinal if only one GPU had been visible. `hs_launch.py`, `ownaudit_*` (SAFE kind),
  `expB_launch_train.sh` and `launch_table1_train.sh` set `CUDA_VISIBLE_DEVICES=g`, and the process then reports
  `cuda` / `cuda:0` for physical GPU g.
- **Saved device fields** (`result.json` / `model.pt`) and the **launch-log line** of every job (DONE line with the
  device), cited per row as file:line.
- **J5** (two launchers, a forward one on alternating GPUs and a reverse one on GPU 1, with per-seed locks): each seed's
  `result.json` modification time was matched to the launch–done windows of the processes in
  `logs/audit_HS/launch.log` and `logs/audit_HS/launch_rev.log`. 250 of 252 fall in exactly one window. 2 fall in
  windows of both launchers (gpu0 and gpu1) and count as GPU 0.
- **Unknown counts as GPU 0.**

## Counts per group

| Group | Jobs | GPU 0 | unknown → GPU 0 | GPU 1 | CPU | Evidence | Result directory |
|---|---|---|---|---|---|---|---|
| J1 audit trainings (Table-1 cells × 7 variants) | 189 | 57 (OpenVLA 42 = all; GR00T 15) | 0 | 27 (GR00T) | 105 (π0, π0.5, multi-stage) | `result.json` device + `logs/audit_P/launch.log`, `launch_cuda0.log`, `launch_groot_cuda0.log` | `results/audit_P/<b>/<cell>/<variant>` |
| J1 diagnostics (`_sanity`, `_timing`) | 35 | 1 (`_sanity/gpu0`) | 0 | 20 | 14 | `result.json` device; `scripts/audit_timing.sh` (cuda:1) | `results/audit_P/_sanity`, `_timing` |
| J2 cross-validation (C2) | 624 | **336** (GR00T 72, OpenVLA 69, π0.5-S 69, π0.5-L 62, π0 64) | 0 | 288 | 0 | `result.json` device + `logs/audit_CV/launch.log` (DONE cuda:N) | `results/audit_CV/runs` |
| J3 Table-1 CUDA port (27 settings × seeds, 3 runs each) + 1 sanity test | 28 | 0 | **28** | 0 | 0 | no device in any output or log; see surprise 2 | `results/table1_train_gpu_seed{0,1,2}`, `_seed0_test` |
| J4 experiment B: embedding | 1 | 0 | **1** | 0 | 0 | `results/expB/embedding_validation.json:2` (`"device": "cuda"`, no `CUDA_VISIBLE_DEVICES`) | `results/expB/instr_emb.pkl` |
| J4 experiment B: trainings | 90 | 46 (workers w0, w1) | 0 | 44 (w2, w3), **but all read the embedding** | 0 | `logs/expB/train_w*.log` + `expB_launch_train.sh:7-9` (CVD = w // 2) | `results/expB/train/<protocol>_<variant>/fold<k>` |
| J5 hidden-state probes (SAFE-MLP/LSTM ± TDQC) | 252 | 135 | 2 | 115 | 0 | launch windows (above) | `results/audit_HS/runs` |
| J6 evidence models | 780 | 485 | 0 | 295 | 0 | `result.json` device + `logs/runlevel/launch.log` | `results/runlevel/runs` |
| J6 smoke runs | 13 | 13 | 0 | 0 | 0 | `logs/runlevel/smoke/run_smoke.sh:6` (`--device cuda:0`, no CVD) | `results/runlevel/smoke_runs` |
| J6 derived detectors (comp_*, compknn_*, stac_tasknorm) | 948 `result.json` | 0 | 0 | 0 | all | `scripts/rl_derive.py` (no CUDA) | `results/runlevel/derived` (reads GPU-0 inputs) |
| J7 probes on own rollouts (inventory only, not re-run) | 750 + 14 smoke | 470 + 8 (ActProbe 275, SAFE 203) | 0 | 280 + 6 | 0 | `result.json` device / `cuda_visible`; `logs/own_audit/retry.log` | `results/own/audit/runs`, `smoke_interim_runs` |
| J8 π0 diagnosis: LeRobot's own evaluation; diagnosis batches | 2 | 2 | 0 | 0 | 0 | `JOURNAL.md:669`; `scripts/pi0_diag_run.sh:12` (`GPU=0`) | `results/pi0_diag/official`, `data/pi0_nominal/_diag_*` |
| J9 π0 validation rollouts; row-noise tests; checks; π0.5 repeat test | 4 | 1 | 1 (row tests) | 1 (π0.5 repeat test) | 1 (checks) | `JOURNAL.md:450, 479-480, 694` | `data/pi0_nominal/_validate*`, `logs/pi0_val/rowtest_*`, `logs/pi05_val/repeat_test.*` |
| J10 pre-execution predictor (features, models, eval) | 1 pipeline | 0 | 0 | 0 | all | `scripts/pre_*.py` do not import torch | `results/pre` (reads GPU-0 rollouts) |
| J11 GPU probes / EGL smoke (2026-11-19) | 1 | 1 | 0 | 0 | 0 | `JOURNAL.md:766-785` | `logs/sensor` |
| other: SAFE on its own rollouts, probes on replicates, SAFE-MLP sweep, own-rollout embeddings, all baselines / metrics / bootstrap / decision / review analyses | — | 0 | 0 | 0 | all | `safeown_safe_train.py:22` (`SAFE_DEVICE=cpu`), `safeown_sweep.py:8`, `rep_probes.py:58`, `rep_probes_sweep_train.py:40` (CVD=""), `ownaudit_embed.py:24` (`DEV=cpu`); the other scripts have no torch/CUDA | see CSV |

**To re-run in Part 2 (J1–J6):** J1 58 (57 + the GPU-0 sanity cell), J2 336, J3 28, J4 1 embedding + 90 trainings
(all of them, because the embedding is upstream), J5 137, J6 498 (485 + 13 smoke). That makes 1,148 jobs.

## Surprises

1. **The 2026-11-18 "cuda:0 == cuda:1 bit-identical" sanity cell is itself GPU-0 output.**
   `results/audit_P/_sanity/gpu0` was trained on GPU 0, so it is re-run too. The GPU-1 copy (`_sanity/gpu`) is valid.
2. **J3 (Table-1 CUDA port): device unknown → all 28 count as GPU 0.** `launch_table1_train.sh` set
   `CUDA_VISIBLE_DEVICES=$gpu`, but no output or log records it. The current file has `gpu=(seed+len(b))%2`, which
   would put some jobs on GPU 1. However, that file was edited at 00:18:11, while the run (started 00:15:19, function
   already exported) was going (`JOURNAL.md:111`), so the formula actually used cannot be established.
   `train_seeded.py` was also edited, at 00:17:53, while the run was going (adding `--run`, `JOURNAL.md:66`). The six
   seed-0 GR00T / OpenVLA / π0 jobs had already started with the earlier version. The re-run uses the current file.
3. **J4: the instruction embedding (Qwen3-Embedding) ran on `cuda` with an unrecorded `CUDA_VISIBLE_DEVICES`.** It
   counts as GPU 0. So all 90 experiment-B trainings are tainted, including the 44 that ran on GPU 1. The inventory
   said "to verify" here. Note that `expB_train.py`'s docstring says "CPU, 1 thread", but the run used `--impl copy
   --device cuda`.
4. **J5: every `result.json` says `"device": "cuda:0"`, but 115 of the 252 ran on physical GPU 1**
   (`CUDA_VISIBLE_DEVICES` remap). The field alone would have marked all 252 as GPU 0. 2 seeds are ambiguous between
   the two launchers.
5. **J6: the 13 smoke runs (the ev_pool2 == C feat_only check) ran on GPU 0.** The 948 derived detectors are CPU
   outputs, but they read the GPU-0 runs of J6 and of J2. The run-level analyses also read `results/audit_CV`
   directly (ev_pool2 = C's feat_only), so J6 is only valid together with J2.
6. **J7: the three trainings that crashed on GPU 0 were retried on GPU 0 again** (`logs/own_audit/retry.log:2-5`,
   "RETRY … on gpu0"). The 14 `smoke_interim_runs` were trained on GPU 0 (8) and GPU 1 (6).
7. **J9: the π0 row-noise tests have no recorded device** (count as GPU 0). The π0.5 repeat test ran on GPU 1.
8. **Nothing listed as CPU used a GPU.** SAFE on its own rollouts, the probes on replicates, the SAFE-MLP sweep and
   the pre-execution predictor are CPU-only by code (`CUDA_VISIBLE_DEVICES=""` forced, `SAFE_DEVICE=cpu`, or no torch).
   `src/vlafd/scene_features.py` (a GPU model) is never called in this run. The val back-fill of 10 J1 runs
   (`--rescore-val`) ran on CPU from the saved `model.pt` (`val_meta.json`).
9. **Upstream inputs that never touched our GPU 0:** experiment B's dataset comes from the sibling run's logs on
   server-C, a different machine. J1, J2, J3, J5 and J6 train only on ActProbe's released data and on CPU-made fold
   files.

## Jobs that ran on CPU or GPU 1 but read an input produced on GPU 0

| Job / output | Device | GPU-0 input |
|---|---|---|
| 44 experiment-B trainings on GPU 1 (`results/expB/train/*`, workers w2/w3) | GPU 1 | `results/expB/instr_emb.pkl` (J4 embedding) |
| experiment B probe-score evaluation (`results/expB/probe_scores*`, `scores_*.npz`) | CPU | all 90 J4 trainings |
| run-level derived detectors (`results/runlevel/derived`, 948) and every run-level metric / alarm / bootstrap / summary | CPU | J6 runs (485 on GPU 0) + J2 runs |
| audit_CV metrics, bootstrap, alarms, summary; `results/accounting`; `results/opvalue*`; the released-data rows of `results/review_tables` | CPU | J2 (+ J5 for accounting, opvalue `summary_hs`, review T2/T4) |
| audit_P metrics / bootstrap / summary | CPU | J1 |
| audit_HS metrics / bootstrap / summary | CPU | J5 |
| `results/table1_repro*.md/json` (GPU-port column) | CPU | J3 |
| 286 J7 trainings on GPU 1, the pre-execution predictor (J10), probes on replicates, the SAFE-MLP sweep, all `rep_*` / `perturb*` / `replan` / `sensor` / `review_controls` pipelines | GPU 1 / CPU | own rollouts with GPU-0 episodes (inventory Part 3); J10 uses the hidden states `emb` recorded during the GPU-0 rollouts |

## Which tables depend on which group (from the result paths cited in the drafts)

| Group | Paper A | Paper B |
|---|---|---|
| J1 `audit_P` | not cited by path (round-1 audit, `rounds/01/REPORT.md` §2) | — |
| J2 `audit_CV` | §5 Tables A and B, §5.3 alarms, §5.4 accounting model (`results/accounting`); §8.1 Tables D and D3 (`results/opvalue`, which reads `audit_CV`); §8.2 Table G (`results/runlevel`, which reads `audit_CV`); `review_tables` T1, T2, T4, T6, T7, T8 | indirectly through `results/opvalue_own` (`opv_own.py` reads `results/opvalue`) |
| J3 `table1_train_gpu_seed*` | §4 reproduction (`results/table1_repro.md`, GPU-port column); `review_tables` T4 | — |
| J4 `expB` | not cited by path (round 1, `rounds/01/REPORT.md` §B) | — |
| J5 `audit_HS` | §6 Table C; §8.1 hidden-state paragraph (`results/opvalue/summary_hs.md`); accounting model; `review_tables` T2, T4 | — |
| J6 `runlevel` | §8.2 Table G; `opv_analysis.py` (Table D) reads `results/runlevel` | — |
| J7 `own/audit` | §7.2 Table F1, §8.1 Table D4 | §6 and the own-rollout sections |
| J8 / J9 | — | §10 ("at what level the policies run", π0 non-determinism) |
| J10 `pre` | — | §8 |

Table C2 (SAFE on its own rollouts, §6.1) is CPU-only and does not depend on any GPU-0 job.
