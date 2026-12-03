# Inventory of everything that ran on GPU 0

Written 2026-11-19 23:33 by the lead, on the researcher's decision of 2026-11-19 (`DECISIONS.md`, "GPU 0 is broken"):
every output produced on GPU 0 at any time is invalid until re-run on GPU 1. Part 1 is exact (counted from the
`gpu` field of every episode record; script `scratch/gpu0/count_episodes.py`; a worker sets
`CUDA_VISIBLE_DEVICES` and `MUJOCO_EGL_DEVICE_ID` to the same GPU, so the field covers policy inference and
rendering). Part 2 is from the journal and is being verified job by job against launch logs and saved device
fields by [exp-G0J] (`results/gpu0_rerun/inventory_jobs.md`); a job whose device cannot be established counts
as GPU 0. Part 3 lists what never ran on GPU 0 but used GPU-0 outputs as input and must be rebuilt.

## 1. Rollout episodes recorded with gpu = 0 (my count agrees with the researcher's)

| Policy | Directory under `data/` | Episodes | of them gpu 0 | What the GPU-0 episodes are | Used by |
|---|---|---|---|---|---|
| SmolVLA | `smolvla_nominal/campaign1` | 4,000 | **1,900** | 190 units of 10 initial states; LIBERO-10 500, Spatial 470, Goal 450, Object 480; noise seed 0: 980, seed 1: 920 | Paper A §7.1–7.3, §8.1 (Table D4); Paper B everywhere; all probes trained on own rollouts |
| SmolVLA | `smolvla_nominal/campaign2` | 2,000 | **1,030** | LIBERO-10, noise seeds 2–5 (270 / 290 / 230 / 240) | exact replicates: Paper A §7.3, Paper B §5–8, 11 |
| SmolVLA | `smolvla_nominal/campaign4` | 2,500 | **1,252** | displacement levels 0 mm (all 500), 0.1 mm (all 500), 10 mm (252 of 500); the 1 mm and 3 mm levels ran on GPU 1 | Paper B §9, §11 (gate under displacement); re-run floor in Paper A §7.1 |
| SmolVLA | `smolvla_nominal/validate` | 8 | 4 | launch validation of campaign 1 | validation only |
| SmolVLA | `smolvla_nominal/_validate_perturb/*` | 19 | 19 | validation of the displacement hook (run1 13, rerun 2, diag 3, smoke 1) — not in the researcher's list | `results/perturb/validation.md` |
| SmolVLA | `smolvla_nominal/_validate_sensor/a_sd0` | 7 | 1 | one episode lost to the GPU-0 fault at 10:25 on 2026-11-19 (error record) | none |
| π0 checkpoint | `pi0_nominal/campaign3` | 16 | 9 | aborted first recording mode | none (superseded by 3b) |
| π0 checkpoint | `pi0_nominal/campaign3b` | 1,500 | **1,073** | noise seed 0: 270, seed 1: 303, seed 2: all 500 | Paper B §10 |
| π0 checkpoint | `pi0_nominal/campaign3b_rerun_b1` | 1 | 1 | re-run of the one crashed key | Paper B §10 |
| π0 checkpoint | `pi0_nominal/_diag_fp32`, `_diag_replan10`, `_diag_replan50` | 251 | **251** | diagnosis of the weak checkpoint (51 / 100 / 100) | Paper B §10 ("at what level the policies run") |
| π0 checkpoint | `pi0_nominal/_validate`, `_validate_rerun` | 22 | 22 | launch validation | `results/rep_pi0/validation.md` |
| π0.5 | `pi05_nominal/campaign6` | 1,500 | **1,070** | noise seed 0: 350, seed 1: 349 (+1 error record), seed 2: 370 | Paper B §10 |

Total: **6,632** episode records with gpu = 0 (6,577 in the campaign, re-run and diagnosis sets; 55 in validation and aborted sets).
Episodes with gpu = 1 only (valid as recorded): SmolVLA campaigns 5 (1,500), 7 (1,500), 8 (running),
the validation sets of the re-planning, sensor and displaced-replicate campaigns; π0.5 `_validate` (22),
`campaign6_rerun_b1` (1) and `campaign6_gpucheck` (262, of which **166 are GPU-1 re-runs of GPU-0 keys of
campaign 6** with the same key, seeds and settings — they count as done). Records without a gpu field:
`data/smoke/*` (26 throughput and smoke episodes of 2026-11-17, used for no result) and one error record each in
campaigns 3 and 3b.

## 2. Non-rollout GPU jobs (verified job by job on 2026-11-19 23:58: `inventory_jobs.md`, one row per job with its evidence in `inventory_jobs.csv`, 2,744 rows)

Device established from the saved device field together with the launcher's `CUDA_VISIBLE_DEVICES` (several
launchers never set it, so `cuda:N` was physical GPU N; others remap, so a saved `cuda:0` can be physical GPU 1),
from the launch-log line of each job, and for the hidden-state probes from the time windows of the two
launchers. A job whose device cannot be established counts as GPU 0.

| # | Job group | Result directory | Jobs | GPU 0 | unknown → GPU 0 | GPU 1 | CPU | Used by |
|---|---|---|---|---|---|---|---|---|
| J1 | Audit trainings on ActProbe's released data | `results/audit_P/` | 189 (+35 diagnostics) | 57 (OpenVLA 42 = all, GR00T 15) + 1 sanity cell | 0 | 27 (+20) | 105 (+14) | Paper A §5 (single-partition audit, alarms) |
| J2 | Cross-validated audit trainings, three seeds | `results/audit_CV/runs` | 624 | **336** (GR00T 72, OpenVLA 69, π0.5-S 69, π0.5-L 62, π0 64) | 0 | 288 | 0 | Paper A Tables A–C, D–D3, G, H |
| J3 | Table-1 reproduction, CUDA port | `results/table1_train_gpu_seed*` | 28 | 0 | **28** (device never recorded; launcher edited while running) | 0 | 0 | Paper A §4 (the CPU repo-exact runs are separate and valid) |
| J4 | Experiment B: instruction embedding + trainings | `results/expB/` | 1 + 90 | 46 trainings | **1 embedding** — upstream of all 90 trainings, so all 90 count | 44 (tainted by the embedding) | 0 | Paper A §5 (instruction variants) |
| J5 | Hidden-state probes on released π0.5 hidden states | `results/audit_HS/runs` | 252 | 135 | 2 | 115 | 0 | Paper A §6 |
| J6 | Evidence models (run-level trainings) and smoke runs | `results/runlevel/runs`, `smoke_runs` | 780 + 13 | 485 + 13 | 0 | 295 | (948 derived detectors on CPU read them) | Paper A §8.2 |
| J7 | Probes on own rollouts | `results/own/audit/runs` | 750 + 14 | 470 + 8 | 0 | 280 + 6 | 0 | Paper A §7.2, §8.1; Paper B §6 — all retrained anyway (training data change) |
| J8 | π0 diagnosis: LeRobot's own evaluation; diagnosis batches | `results/pi0_diag/official` | 2 | 2 | 0 | 0 | 0 | Paper B §10 |
| J9 | π0 validation rollouts, row-noise tests; π0.5 repeat test | `logs/pi0_val/`, `logs/pi05_val/` | 4 | 1 | 1 | 1 | 1 | non-determinism statement, Paper B §10 |
| J10 | Pre-execution predictor | `results/pre` | — | 0 | 0 | 0 | all (no torch) | Paper B §8 (reads GPU-0 rollouts: Part 3) |
| J11 | GPU probes / one EGL smoke on 2026-11-19 | `logs/sensor` | 1 | 1 | 0 | 0 | 0 | diagnostics only |

**To re-run on GPU 1 from J1–J6: 1,148 jobs** (J2 336, J1 58, J5 137, J4 1 + 90, J3 28, J6 498); J7 (764) is
retrained in full after the SmolVLA re-run; J8 and J9 belong to the π0 re-run.

Points of the verification that change what I wrote before:
- The check of 2026-11-18 that "cuda:0 and cuda:1 give bit-identical trainings" rests on a sanity cell that was
  itself trained on GPU 0; it is re-run and is no evidence until then.
- Experiment B's instruction embedding has no recorded device, so all 90 of its trainings count, including the 44
  that ran on GPU 1.
- The three own-rollout trainings that crashed on GPU 0 on 2026-11-18 were retried on GPU 0 again.
- Nothing I had listed as CPU used a GPU: SAFE on its own rollouts, the probes on replicates, the SAFE-MLP sweep,
  the embeddings of own-rollout instructions and the pre-execution predictor are CPU-only by code.

## 3. Outputs that did not run on GPU 0 but depend on GPU-0 outputs (to be rebuilt from the GPU-1 versions)

- Everything computed from SmolVLA campaigns 1, 2, 4: `results/own/` (labels, audit, event tables), `results/rep/`,
  `results/rep_probes/`, `results/rep_probes_sweep/`, `results/rep_decomp/`, `results/pre/`, `results/pre_curve/`,
  `results/perturb/`, `results/opvalue_own/`, `results/review_controls/`, the own-rollout rows of
  `results/review_tables/`; and the comparisons of campaigns 5, 7, 8 (valid themselves) with campaigns 1, 2, 4:
  `results/replan/`, `results/sensor/`, `results/perturb_rep/`.
- Everything computed from π0 campaign 3b and π0.5 campaign 6: `results/rep_pi0/`, `results/rep_pi05/`,
  `results/rep_pi05_s012/`, `results/pi0_diag/`, the cross-policy tables, `results/gpu_check/` (becomes history).
- Everything computed from J1–J6 scores: `results/audit_CV/` summaries, `results/opvalue/`, the released-data rows
  of `results/review_tables/`, accounting model, composed detector.
- All figures (`paper/figures/`), both paper drafts, `REPORT.md`, the round reports' numbers.

## 4. What is not affected
SAFE on its own released rollouts (CPU; Paper A §6.1); the CPU repo-exact reproduction of ActProbe's Table 1;
the CPU audit trainings of π0, π0.5 and the multi-stage setting in J1 (105 jobs) — unless Part 2's verification
finds a GPU-0 input upstream of them.
