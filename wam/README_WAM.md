<!-- [release] This section was prepended to the upstream ActProbe README on the original `worldmodel` branch.
     Files it mentions that are not part of this release: REPORT.md, STATUS.md, JOURNAL.md, rounds/.
     In this release the run directory is set with the environment variable WM_RUN (see UPSTREAM.md), not by
     editing wm_env.sh; `scripts/run_table1.sh` and `requirements-table1.txt` are upstream ActProbe files. -->
<!-- worldmodel-side-study -->
# Side study on this branch (`worldmodel`): does ActProbe work on world-action models?

Branch `main` is the unmodified ActProbe code (upstream commit `bcdd52d`); everything in this section was added on
branch `worldmodel` for a course project. Reports: `REPORT.md` (final), `rounds/NN/REPORT.md` (per round),
`rounds/01/survey_wam.md` (which models count as world-action models), `rounds/02/cosmos3_feasibility.md`,
`rounds/01/cosmos_policy_feasibility.md`. Ledgers: `STATUS.md`, `JOURNAL.md`, `predictions.tsv` (predictions written
before each experiment, with verdicts), `results.tsv`, `results/audit/` (independent re-derivation of report numbers).
The original README of ActProbe follows below this section.

**Layout.** Code is in this repository; heavy state lives outside git in the run directory `$WM_RUN` (environments,
Hugging Face cache, rollouts in `$WM_RUN/data`, logs). `source wm_env.sh` first in every shell: it puts every cache
inside `$WM_RUN` and selects the GPU. Edit the first line of `wm_env.sh` to move the run directory.

| Part | Code | Environment |
|---|---|---|
| Official ActProbe (paper's data) | `scripts/run_table1.sh` (unchanged) | `env_ap` — `bash scripts/ap_install_env.sh` (Python 3.11, CPU torch) |
| Analysis pipeline (every policy) | `wm_an/`, `scripts/wm_an_*`; documentation `results/an/README.md` | `env_ap` |
| Rollout harness for LeRobot policies on LIBERO | `wm/rollout_lerobot.py`, `scripts/wm_c3_*`, `scripts/wm_vla_campaign.sh` | `env_lerobot` — `bash scripts/wm_c3_build_env.sh` (Python 3.12, LeRobot 0.7.0, MuJoCo 3.8.1) |
| Light-WAM on LIBERO (its authors' episode function with a recording wrapper) | `wm_lw/`, `scripts/wm_lw_*` | `env_lw` — `bash scripts/wm_lw_build_env.sh` (Python 3.10, the authors' pins, MuJoCo 3.3.2); weights `bash scripts/wm_lw_download_weights.sh` |
| Cosmos Policy on RoboCasa (prepared, not run: assets not available under our download rule) | `wm_cp/`, `scripts/wm_cp_*`, `third_party_patches/cosmos_policy/` | `bash scripts/wm_cp_build_env.sh` |
| GPU queue gate (shared GPU: wait for free memory, never squeeze other users) | `scripts/wm_gpu_wait.sh NEED_MIB cmd…` | — |

**1. The paper's detector on the paper's data** (CPU, minutes):
```bash
source wm_env.sh
ACTPROBE_PYTHON=$WM_RUN/env_ap/bin/python bash scripts/run_table1.sh --output results/ap_table1/evaluate          # bundled checkpoints
ACTPROBE_PYTHON=$WM_RUN/env_ap/bin/python bash scripts/run_table1.sh --mode train --benchmarks pi0_libero openvla_libero --output results/ap_table1/train_libero
$WM_RUN/env_ap/bin/python scripts/ap_summarize.py                                                                 # results/ap_table1/summary.md
```

**2. Rollouts of a policy with every action chunk recorded** (GPU; one process per arm; resumable; stop with
`touch <out>/STOP`):
```bash
bash scripts/wm_c3_download_ckpt.sh                               # lerobot/Cosmos3-Edge-Policy-LIBERO_10 into $HF_HOME
bash scripts/wm_c3_smoke.sh                                       # 20 episodes at 16 and at 8 executed steps
tmux new-session -d -s wm-c3-campA "bash $WM_REPO/scripts/wm_c3_campaign.sh A > $WM_RUN/logs/wm_c3_campA.log 2>&1"   # official 16 executed steps + monitoring-only query every 8
tmux new-session -d -s wm-c3-campB "bash $WM_REPO/scripts/wm_c3_campaign.sh B > $WM_RUN/logs/wm_c3_campB.log 2>&1"   # re-planned every 8 steps
bash scripts/wm_c3_campaign_seed.sh A 1                           # arm A (official setting), noise seed 1, own directory data/c3_campA_nas16_mon8_s1 (round 3)
bash scripts/wm_c3_campaign_seed.sh B 1                           # arm B, noise seed 1 (prepared, not run), own directory data/c3_campB_nas8_s1
tmux new-session -d -s wm-c3-next "bash $WM_REPO/scripts/wm_c3_next.sh >> $WM_RUN/logs/wm_c3_next.log 2>&1"   # chain after arm B seed 0: seed 1 if < 30 failures, then rest of arm A
tmux new-session -d -s wm-vla-campS "bash $WM_REPO/scripts/wm_vla_campaign.sh S > $WM_RUN/logs/wm_vla_campS.log 2>&1"  # SmolVLA, same harness and scenes, 10 executed steps of 50
# any LeRobot policy / setting:  bash scripts/wm_c3_run.sh NEED_MIB OUT_DIR --policy_path <hub id> --suite libero_10 --tasks 0-9 --inits 0-49 --seeds 0 --n_action_steps N [--monitor_stride M]
bash scripts/wm_lw_smoke.sh                                       # Light-WAM, 20 episodes, official setting
tmux new-session -d -s wm-lw-campL "bash $WM_REPO/scripts/wm_lw_campaign.sh > $WM_RUN/logs/wm_lw_campL.log 2>&1"     # Light-WAM, 500 scenes (same scenes as the other arms)
```
Output directories: `$WM_RUN/data/c3_campA_nas16_mon8`, `c3_campB_nas8`, `smolvla_campS_nas10`, `lw_campL_nas10`.
Output per arm: `plan.jsonl`, `episodes.jsonl` (one record per episode: key, success, steps, calls, versions, GPU) and
`episodes/<key>.npz` (every policy query: raw, un-normalised and env-space chunk, whether it was executed; every env
step: executed action, end-effector pose, gripper).

**3. Analysis of one campaign directory** (CPU; features → signals → transfer from VLA-trained detectors → in-domain
training if there are at least 30 failures → tables):
```bash
bash scripts/wm_an_campaign.sh data/c3_campA_nas16_mon8 c3A      # Cosmos3-Edge, official setting + monitoring queries
bash scripts/wm_an_campaign.sh data/c3_campB_nas8 c3B            # Cosmos3-Edge re-planned every 8 steps
bash scripts/wm_an_campaign.sh data/smolvla_campS_nas10 smS      # SmolVLA in the same harness
bash scripts/wm_an_campaign.sh data/lw_campL_nas10 lwL           # Light-WAM
PY=$WM_RUN/env_ap/bin/python
$PY scripts/wm_an_final.py                                       # ONE renderer for everything cross-policy (also the last step of wm_an_campaign.sh):
                                                                 #   results/an/summary.md (Tables 1-7), summary_transfer.md, transfer_matrix.md,
                                                                 #   window_check.md, report_table.csv, figures/F1..F8
$PY scripts/wm_an_paired.py c3A c3B                              # same scenes, two arms (any two of c3A c3B smS lwL)
$PY scripts/wm_an_window_check.py lwL_env7                       # the paper's early window against a window fixed from the training split
$PY scripts/wm_an_matrix.py                                      # detector trained on one policy applied to every other (missing / stale pairs only)
$PY scripts/wm_an_tce_motion.py pi0_released smolvla_lw smS_env7 lwL_env7 c3A_env7 c3B_env7   # consistency error against executed motion, per episode
$PY scripts/wm_an_relcons.py                                     # motion-normalised consistency r = sqrt(TCE)/ACM without the gripper (results/an/relcons.md)
bash scripts/wm_an_finish_c3A.sh                                 # arm A's final chain: campaign (with arm B's detectors as a source), paired A vs B, stream comparison, re-render
```
VLA reference from an earlier run on the same NFS (read-only there): `$PY scripts/wm_an_build_pi05_full.py build`
assembles the complete good-GPU π0.5 set (one rollout per key, the earlier run's own inclusion checks; tag
`pi05_full`); `scripts/wm_an_pi05_full_waiter.sh` waits for that run's re-run to finish and then runs the whole chain.
Each campaign run writes `results/an/<tag>/summary.md` (policy success per task, feature checks, signals, transfer
of the VLA-trained detectors, in-domain results, and — for any number of failures — a per-failure case table and
the share of successful episodes that raise an alarm) and refreshes the cross-policy tables `results/an/summary.md`
and `results/an/summary_transfer.md`. Below 15 failures the detection metrics print "n/a (k failures)".
VLA reference sets: `scripts/wm_an_features.py pi0_released` (the paper's released features) and `smolvla_lw` /
`pi05_full` (rollouts of an earlier run on the same NFS; see `wm_an/sources.py` for the paths; `pi05_lw` is a
superseded, failure-enriched 597-episode subset), then
`scripts/wm_an_run.py <tag> --protocol A|B`, `scripts/wm_an_signals.py <tag>`, `scripts/wm_an_transfer.py SRC DST`.
All stages, options and output files: `results/an/README.md`.

**Definitions used everywhere** (identical for every policy): features per policy query as in the official extractor
(`chunk_mse` = TCE on the overlap of consecutive chunks, `action_norm` = ACM of the executed part), computed on all 7
dimensions of the env-space action chunk; the paper's early-detection AUROC (maximum score within the first quarter of
the task's longest episode), F1 and normalised first-alarm time at the conformal threshold; added: AUROC among
rollouts of the same task, a lookup table of per-task failure rates, the training-free STAC-Single, a pure timer,
first-alarm time in seconds, and every pooled AUROC also with an early window fixed from the training split (the
paper's window is a quarter of the longest *test* episode of the task and so depends on the test labels).

**Number audit.** `results/audit/round-NN.{csv,md}`: every number of the reports re-derived by a separate agent with
its own scripts (`scripts/audit_r0*`), with the list of corrections that were applied.
