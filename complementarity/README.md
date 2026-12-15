# Part 5: detector complementarity and the value of continued vision

Code, small result tables and figures of the follow-up study planned in [`docs/plan/PLAN.md`](../docs/plan/PLAN.md),
with the rules fixed in advance in [`docs/plan/PREREGISTRATION.md`](../docs/plan/PREREGISTRATION.md) (including its
two change-log entries). It reuses the replicated SmolVLA rollouts on LIBERO-10 (500 scenes x 6 noise seeds = 3,000
episodes), the per-call scores and the trained probes of parts 1-3, and asks two questions:

- **RQ2.** Do failure detectors with similar same-scene AUROC miss the same failures, and does score fusion turn any
  difference into an improvement?
- **RQ3.** With the action chunks, the proprioception and the first frame fixed, do the later camera frames add
  information about the outcome?

**Results first:** the index [`docs/experiments/README.md`](../docs/experiments/README.md) (Traditional Chinese) gives
every answer, the status of every pre-registered check and where each deliverable is. The summary figure is
[`figures/05_summary/fig_deltas.png`](figures/05_summary/fig_deltas.png). In one sentence: detectors do err on
different rollouts, but neither fusing a hidden-state detector with the training-free action score nor feeding the
monitor continued vision gave a gain of 3 points or more within a scene in the first quarter of an episode; at
mid-episode both questions stay open.

## Layout

```
env.sh            environment for the servers: reads the run directory of parts 1-3, writes only to work/
src/comp/         library (on PYTHONPATH after sourcing env.sh)
scripts/          entry points, one per step (usage in each file's header)
tools/            helper shell scripts (below)
results/<item>/   small result tables behind every reported number (tracked; copied from work/out/<item>/)
figures/<item>/   figures used in the documents, report and poster (tracked)
work/             frames, features, checkpoints, score files, logs, scratch (gitignored, servers only)
local/            machine-specific settings (gitignored, never committed)
```

### `src/comp/`

| Module | Content |
|---|---|
| `data.py` | read-only access to the episodes, folds and per-call detector scores of parts 1-3 |
| `pairs.py` | same-scene matched pairs, pair values, same-scene AUROC, the scene-within-task and task bootstraps (bit-identical to part 2; use it for every matched-pair number) |
| `rescore.py` | calibration scores: every fold model of parts 1-3 re-scored on all episodes (W1) |
| `fusion.py` | RQ2: percentile calibration, score fusion, error overlap, permutation references |
| `render.py` | restore the camera images the policy received, by exact replay of the recorded episodes |
| `vision.py` | frozen DINOv3 ViT-B/16 image encoder |
| `rq3_data.py`, `rq3_models.py`, `rq3_train.py` | RQ3: cached inputs and splits, the seven monitors M1-M7 (LSTM and logistic regression), training, scoring, visual-swap donors |
| `poscontrol.py` | positive control: "object lifted 2 cm" labels, weighted AUROC and scene bootstrap |

The interface of `data` and `pairs` is documented in
[`docs/experiments/00_foundation/api.md`](../docs/experiments/00_foundation/api.md).

### `scripts/` by work item, `results/` and `figures/`

| Work item | Scripts | Results | Figures | Document (`docs/experiments/`) |
|---|---|---|---|---|
| W0 pairs and RQ1 reproduction | `test_pairs.py`, `rq1_reproduce.py` | `00_foundation/` | | `00_foundation/reproduction.md`, `api.md` |
| W1 calibration scores | `rescore_folds.py` | `00_foundation_calib/` | | `00_foundation/calibration_scores.md` |
| W2 image restoration | `render_pilot_checks.py`, `render_frames.py` | `01_rendering/`, `01_rendering_full/` | | `01_rendering/pilot.md`, `full_render.md` |
| W4 image features | `extract_features.py` | `01_encoder/` | | `01_rendering/encoder.md` |
| W3 RQ2 | `rq2_overlap.py`, `rq2_fusion.py`, `rq2_cases.py`, `rq2_figures.py`, `rq2_case_sheets.py` | `02_rq2/`, `02_rq2_cases/` | `02_rq2/`, `02_rq2_cases/` | `02_rq2/results.md`, `cases.md` |
| W5 RQ3 | `rq3_build_dataset.py`, `rq3_selftest.py`, `rq3_run.py`, `rq3_eval.py`, `rq3_figures.py` | `03_rq3_novision/`, `03_rq3_vision/` | `03_rq3/` | `03_rq3/pipeline_and_no_vision.md`, `results.md` |
| W6 positive control | `positive_control.py` | `04_controls/` | `04_controls/` | `04_controls/positive_control.md` |
| W8 summary | `summary_figures.py` | `05_summary/` | `05_summary/` | `README.md` |

Independent audits of every item: `docs/experiments/05_audit/`.

### `tools/`

| Tool | Use |
|---|---|
| `gpu_status.sh <MiB>` | table of the GPUs of the servers and a PICK (least used GPU with enough free memory; faulty GPUs listed in `local/hosts.env` are EXCLUDED and never picked). Run it before every GPU job and export the variables it prints |
| `sync.sh "<message>" <paths...>` | commit only the given paths, run `leak_check.sh`, push, and update the mirror checkout on the servers with `git pull --ff-only` (nobody edits or commits in the mirror) |
| `fetch_results.sh <item>` | copy the small tables (and figures under 2 MB) from `work/out/<item>/` on the servers to `results/<item>/` |
| `leak_check.sh` | refuses staged changes that contain private identifiers, large files or data files (called by `sync.sh`) |

## Setup

Nothing private is tracked. Create the two settings files by hand (both gitignored):

- `local/paths.env` (on the servers): must define `ACTPROBE_AUDIT_ROOT`, the run directory of parts 1-3 (see the
  main README). It may define `COMP_PY` (Python with torch, scikit-learn, pandas, matplotlib) and `COMP_PY_ANALYSIS`.
  The code only reads `ACTPROBE_AUDIT_ROOT` and never writes there; only the episode files of
  `data/smolvla_nominal/campaign1_valid` and `campaign2_valid` are used.
- `local/hosts.env` (on the machine that runs the tools): `GPU_HOSTS` (ssh names of the GPU servers), `GPU_EXCLUDE`
  (`host:gpu` pairs never to use), `NAS_HOST` and `NAS_REPO` (the server and path of the mirror checkout on the
  shared disk), `AUDIT_ROOT`.
- `local/leak_patterns.txt` (one extended regular expression per line: your host names, user names, private paths;
  `leak_check.sh` fails closed without it) and optionally `local/commit_trailer.txt`.

```bash
source complementarity/env.sh                 # defines COMP_ROOT, COMP_WORK, COMP_PY, PYTHONPATH, caches in work/
$COMP_PY -B complementarity/scripts/<step>.py --help
```

Shared servers: run with `nice -n 10`, at most 4 BLAS threads and 8 worker processes, jobs over five minutes in a
tmux session, and `CUDA_VISIBLE_DEVICES=""` for every CPU-only step. The report and poster are built locally with
tectonic, see [`docs/experiments/00_foundation/build_toolchain.md`](../docs/experiments/00_foundation/build_toolchain.md).

## Rerunning, in order

The exact commands are in the "如何重跑" section at the end of each document; the order is:

1. `test_pairs.py`, then `rq1_reproduce.py` (reproduction gate; must pass before anything else).
2. `rescore_folds.py` (GPU): calibration scores of every fold model.
3. `render_pilot_checks.py` and `render_frames.py` (GPU, EGL): restore the images; each episode is checked to be an
   exact replay and refused otherwise. Only on servers that pass the start-up self-check.
4. `extract_features.py` (GPU): frozen DINOv3 features of all calls.
5. RQ2 (CPU, about a minute): `rq2_overlap.py`, `rq2_fusion.py`, `rq2_fusion.py --robustness`, `rq2_cases.py`,
   `rq2_figures.py`, `rq2_case_sheets.py`.
6. RQ3: `rq3_build_dataset.py`, `rq3_selftest.py`, `rq3_run.py train` (GPU; main run and the two shuffled-label
   runs), `rq3_run.py swap` (GPU), then `rq3_eval.py` (`report`, `vision`, `negsummary`, `swap`, `cost`, `explore`)
   and `rq3_figures.py` (CPU).
7. Positive control: `positive_control.py` (`labels`, `features`, `probe`, `evaluate`, `sheets`; CPU).
8. After `tools/fetch_results.sh` for each item: `summary_figures.py --out <dir>` (reads only `results/`; needs
   pandas and matplotlib, no data disk).

Retraining an RQ3 model on the same GPU reproduces the stored scores bit for bit; re-scoring on another GPU model
differed by at most 3.6e-7, below the tie tolerance of 1e-6 (`docs/experiments/03_rq3/results.md`, section 10).
