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

**Phase 2 (exploratory).** After the pre-registered results above, the authors fixed further analyses in a dated
addendum before their numbers were computed; a diagnosis and descriptive statistics added afterwards are marked as
not pre-specified ([`docs/plan/PREREGISTRATION_ADDENDUM.md`](../docs/plan/PREREGISTRATION_ADDENDUM.md),
change-log entries 1-5; plan [`docs/plan/PLAN_1223.md`](../docs/plan/PLAN_1223.md)). They are exploratory and change
none of the phase-1 numbers. Question: a monitor already reads the executed action chunks (A) and the proprioception
(P); what does the first image add (V0), and what do later images add (Vt)? Three parts: vision by pairing (M4 / M6 / M7
on within-scene, cross-scene and same-task pairs of the phase-1 SmolVLA rollouts, so not an independent validation),
a one-update monitor (fresh against stale image at the scoring call; its main comparison is **not judged** because a
pre-specified shuffled-label control failed) and a second policy, pi0.5 (monitors retrained on its own rollouts of the
same scenes; a low-power cross-policy replication). Start with
[`docs/experiments/09_phase2_summary/summary.md`](../docs/experiments/09_phase2_summary/summary.md); every phase-2
number is in [`results/09_phase2_summary/official_table.csv`](results/09_phase2_summary/official_table.csv), and the
index lists every deliverable, check and decision.

**Phase 3 (v3, exploratory).** Three further analyses, proposed after the phase-1 and phase-2 results were seen and
run on the same rollouts and stored scores; the work items and the rules were fixed in
[`docs/plan/PLAN_1223_V3.md`](../docs/plan/PLAN_1223_V3.md) before any phase-3 number was computed (operational choices
that the plan did not fix are marked "executor's decision" there). They change none of the earlier numbers. S (RQ1):
SAFE-LSTM against STAC-Single on SAFE's own pi0-FAST rollouts, split by SAFE split, task and pairing. A (RQ2,
cross-seed score replacement): how much of the cross-scene ranking of M4 / M6 / M7 survives when a run's score is
replaced by the scores of other runs from the same initial state (stored test-fold scores only). B (RQ3,
outcome-controlled visual swap): the frozen phase-1 M7 re-scored with the later frames of another run of the same
scene, assigned by that run's outcome (inference only, nothing is trained). Start with
[`docs/experiments/10_final_v3/README.md`](../docs/experiments/10_final_v3/README.md); every phase-3 number is in
[`audit/results/final_1223_v3/main_table.csv`](../audit/results/final_1223_v3/main_table.csv), and the index
[`docs/experiments/README.md`](../docs/experiments/README.md) lists every deliverable, check and decision. Unlike the
earlier phases, the phase-3 results live under `audit/results/final_1223_v3/` (the folder the plan names), not under
`results/`.

**Phase 4 (V4, exploratory).** Two added experiments at mid-episode (c = 25), proposed after the mid-episode motion
and swap results were seen and run on the same rollouts; the settings, checks and reading rules were fixed in
[`docs/plan/PLAN_1223_V4.md`](../docs/plan/PLAN_1223_V4.md) and its dated additions before any of their test numbers.
E1 (training objective): the LSTM monitors M4, M6, M7 trained with BCE plus a same-scene pairwise ranking term
(Hybrid), a same-task ranking control and a label-permutation control; its main quantity is not judged because the
permutation control failed. E2 (architecture): one external detector, ReAP, chosen by a mechanical rule and run as an
adaptation of the official code; it compares whole methods only. They change none of the earlier numbers. Start with
[`audit/results/final_1223_v4/summary.md`](../audit/results/final_1223_v4/summary.md) (Traditional Chinese) and
[`docs/experiments/11_final_v4/README.md`](../docs/experiments/11_final_v4/README.md); every V4 number is in
[`audit/results/final_1223_v4/v4_table.csv`](../audit/results/final_1223_v4/v4_table.csv). The official ReAP code is
not copied into this repository; the adapter scripts `scripts/v4_reap_*.py` clone it on the server.

**Post hoc diagnostics before submission (exploratory).** Proposed after the V4 results were seen, with the plan fixed
in [`docs/plan/PLAN_1223_V4_DIAG.md`](../docs/plan/PLAN_1223_V4_DIAG.md) before any of their numbers: the visual swap
decomposition, the score aggregation of E1, 50 repeated label permutations of E1, untrained-model reference values and
the ReAP checks. They change no V4 reading. Start with
[`audit/results/final_1223_v4/diagnostics/summary.md`](../audit/results/final_1223_v4/diagnostics/summary.md)
(Traditional Chinese) and [`docs/experiments/12_v4_diagnostics/README.md`](../docs/experiments/12_v4_diagnostics/README.md).

**Gated fusion supplement (exploratory, added after the V4 freeze).** Started after the freeze of 21 Dec 18:00 as an
exploratory supplement to RQ4, with the rules fixed in [`docs/plan/PLAN_GATED_FUSION.md`](../docs/plan/PLAN_GATED_FUSION.md)
before any code or number: three LSTM monitors trained from scratch at c = 25 with sigmoid gates on the two image
projections (GF4 no image, GF6 initial image twice, GF7 initial and current image), 540 fits, evaluated once. It
changes no earlier number or conclusion. Start with
[`results/gated_fusion/summary_zh.md`](results/gated_fusion/summary_zh.md) (Traditional Chinese) and
[`docs/experiments/13_gated_fusion/README.md`](../docs/experiments/13_gated_fusion/README.md).

**Training-length and data-amount supplement (RQ4, exploratory training diagnostic).** Proposed on 22 Dec after all
earlier results (including the gated fusion supplement) were seen, with the rules fixed in
[`docs/plan/PLAN_GF_LEARNING.md`](../docs/plan/PLAN_GF_LEARNING.md) before any code or number, on the same rollouts and
test scenes: GF4, GF6, GF7 at c = 25 trained for 100 epochs without early stopping and read under four selection
rules (A10 reproduces the earlier patience-10 training, A100, A-rank, U700); GF4 and GF7 on 25, 50, 75 and 100 % of
the training scenes; label-permutation controls for GF4 and GF7 at 25 and 100 % (five permutation sets). 2,460 fits,
evaluated once. It changes no earlier number or conclusion. Start with
[`results/gf_learning_v1/summary_zh.md`](results/gf_learning_v1/summary_zh.md) (Traditional Chinese),
[`results/gf_learning_v1/README.md`](results/gf_learning_v1/README.md) and
[`docs/experiments/14_gf_learning/README.md`](../docs/experiments/14_gf_learning/README.md).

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
| `pairing.py` | phase 2, batch 1: within-scene, cross-scene and same-task pairs (same test fold) and their weighted scene bootstrap |
| `one_update.py` | phase 2, batch 2: the one-update monitor U (stale and fresh branch, shared weights), training and scoring |
| `p5_data.py` | phase 2, second policy: pi0.5 episode table, paths, folds and same-scene pairs |
| `v3.py` | phase 3: shared read-only loader for A and B (episodes, eligibility, test-fold scores, call-0 scores, the within- and cross-scene pair tables, estimates with the 2,000 shared resamples); wraps `data`, `pairs`, `pairing`, `rq3_data` and asserts its invariants |
| `v3_peer.py` | phase 3, analysis A: Own, Peer, PeerIncl per cross-scene pair and training seed, weighted estimates on the shared resamples (pure functions) |
| `v3_swap.py` | phase 3, analysis B: population, donor rounds, the four conditions (Original, Matched, Reversed, Shared), the mismatch distances and the weighted bootstrap (pure functions; the inference is in `scripts/v3_b_infer.py`) |
| `v4_train.py` | phase 4, E1: the training function `fit_v4` (BCE plus the same-scene ranking term; weight 0 reproduces `rq3_train.fit_lstm` bit for bit), the training pair pools, the pair draws, the same-task re-pairing of the control, and the permuted and Bernoulli labels |
| `v4_diag.py` | phase 4, post hoc diagnostics: out-of-fold per-call risks of the selected E1 configurations, the aggregations max (the original metric), last, mean and last5, and `replicate_estimates` (values, seed, fold and bootstrap values of one label-permutation replicate); used by the aggregation, the untrained reference and the replicate evaluation |
| `gf.py` | gated fusion supplement (exploratory): `GatedMonitorLSTM` (MonitorLSTM with sigmoid gates on the two image projections, driven by the action and proprioception projections; GF4 reads no image), `fit_gf` (the operations of `rq3_train.fit_lstm` in the same order), validation-only gate statistics, ids and the fit-file format |
| `gfl.py` | training-length and data-amount supplement (exploratory): nested training-scene subsets drawn within task, true and permuted labels (`fit_labels_l`), validation same-scene pairs, the candidate tracker (A10, A100, A-rank, U700) and `fit_long` (the operations of `gf.fit_gf` in the same order, 100 epochs, no early stop); shared fit-file format |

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
| X1 vision by pairing (phase 2) | `test_pairing.py`, `b1_pairing.py`, `b1_initial_risk.py`, `b1_figures.py` | `06_pairing/` | `06_pairing/` | `06_pairing/results.md`, `reproduction_checks.md` |
| X2a/X2b one update (phase 2) | `ou_selftest.py`, `ou_run.py`, `ou_eval.py`, `ou_lr.py`, `ou_cost.py`, `ou_figures.py` | `07_one_update/` | `07_one_update/` | `07_one_update/alignment_and_controls.md`, `results.md` |
| X2c label-control diagnosis (phase 2, not pre-specified) | `ou_diag.py` (and `ou_run.py`, `ou_eval.py`) | `07_one_update/` (`predictions.json`, `diag_*`) | `07_one_update/` | `07_one_update/diagnosis.md` |
| X3 second policy pi0.5 (phase 2) | `p5_inventory.py`, `p5_replay_pilot.py`, `p5_emb_check.py`, `p5_render.py`, `extract_features.py`, `p5_selftest.py`, `p5_build_dataset.py`, `p5_run.py`, `rq3_run.py`, `rq3_eval.py`, `p5_labels.py`, `p5_eval.py`, `p5_figures.py` | `08_second_policy/` | `08_second_policy/` | `08_second_policy/inventory.md`, `data.md`, `results.md` |
| X4 phase-2 table and summary | `p2_summary.py` | `09_phase2_summary/` | `09_phase2_summary/` | `09_phase2_summary/summary.md` |
| Y1 v3 foundation (phase 3) | `v3_foundation.py` | `audit/results/final_1223_v3/foundation/` | | `10_final_v3/foundation.md` |
| Y2 S, SAFE by split and task (phase 3) | `audit/scripts/v3_safe_by_task.py`, `audit/scripts/v3_safe_stac_check.py`, `audit/scripts/v3_safe_fig.py` | `audit/results/final_1223_v3/safe/`, `safe_by_task.csv` | `audit/results/final_1223_v3/figures/` (figure 1) | `10_final_v3/rq1_safe.md` |
| Y3 A, cross-seed score replacement (phase 3) | `v3_a_tests.py`, `v3_a_run.py` | `audit/results/final_1223_v3/A/` | | `10_final_v3/rq2_score_replacement.md` |
| Y4 B, outcome-controlled visual swap (phase 3) | `v3_b_infer.py` (GPU), `v3_b_analyze.py` | `audit/results/final_1223_v3/B/` | | `10_final_v3/rq3_visual_swap.md` |
| Y5 phase-3 table, figures and summary | `v3_summary.py` | `audit/results/final_1223_v3/` (`main_table.csv`, `summary.md`, `checks.md`, `manifest.json`, `summary_values.json`) | `audit/results/final_1223_v3/figures/` (figures 2 and 3) | `10_final_v3/README.md`, `audit/results/final_1223_v3/summary.md` |
| Z1 E1, same-scene ranking (phase 4) | `v4_tests.py`, `v4_run.py`, `v4_eval.py` | `audit/results/final_1223_v4/e1/` | | `11_final_v4/exp1_ranking.md` |
| Z2 E2, external method ReAP (phase 4) | `v4_reap_common.py` (module), `v4_reap_data.py`, `v4_reap_train.py`, `v4_reap_perm.py`, `v4_reap_score.py`, `v4_reap_eval.py`, `v4_reap_lengthcheck.py` | `audit/results/final_1223_v4/e2/` | | `11_final_v4/external_method.md`, `exp2.md` |
| Z3 phase-4 table, macros, figures and summary | `v4_summary.py`, `v4_report_numbers.py`, `v4_figure.py` | `audit/results/final_1223_v4/` (`v4_table.csv`, `summary.md`); `docs/report/v4_numbers.tex` | `audit/results/final_1223_v4/figures/` | `11_final_v4/README.md`, `audit/results/final_1223_v4/summary.md` |
| D1 visual swap decomposition (post hoc diagnostics) | `v4_diag_swap_handoff.py` (the review's program, unchanged), `v4_diag_swap.py` | `audit/results/final_1223_v4/diagnostics/` (`swap_decomposition.csv`, `swap/`) | | `12_v4_diagnostics/swap.md` |
| D2 E1 score aggregation (post hoc diagnostics) | `v4_diag_aggregation.py` (`aggregate` CPU, `reinfer` GPU spot check) | `audit/results/final_1223_v4/diagnostics/` (`aggregation.csv`, `aggregation/`) | | `12_v4_diagnostics/aggregation.md` |
| D3 E1 label-permutation replicates (post hoc diagnostics) | `v4_diag_perm_run.py` (training, `check0`, `labelcheck`), `tools/v4_diag_perm_driver.sh`, `v4_diag_perm_eval.py` (single `--final` evaluation), `v4_diag_perm_checks46.py`, `v4_diag_perm_summary.py`, `v4_diag_perm_figure.py` | `audit/results/final_1223_v4/diagnostics/` (`permutations.csv`, `permutations/`) | `audit/results/final_1223_v4/diagnostics/figures/` (`fig_v4d_perm`) | `12_v4_diagnostics/permutations.md` |
| D4 untrained-model reference (post hoc diagnostics) | `v4_diag_init.py` (`score` GPU, `analyze` CPU) | `audit/results/final_1223_v4/diagnostics/` (`init_reference.csv`, `init_reference/`) | | `12_v4_diagnostics/init_reference.md` |
| D5 ReAP checks (post hoc diagnostics) | `v4_diag_reap.py` (`facts`, `aggregate`, `perm_eval`; CPU), `v4_diag_reap_perm.py` (wrapper of `v4_reap_perm.py` that writes outside the E2 work area) | `audit/results/final_1223_v4/diagnostics/reap/` | | `12_v4_diagnostics/reap.md` |
| D6 report macros and replicate table (post hoc diagnostics) | `v4d_report_numbers.py` | `docs/report/v4d_numbers.tex` (poster copy `docs/poster/v4d_numbers.tex`), `docs/report/v4d_perm_table.tex` | | `12_v4_diagnostics/README.md`, `audit/results/final_1223_v4/diagnostics/summary.md` |
| G1 gated fusion supplement (exploratory, after the V4 freeze) | `gf_tests.py` (unit tests), `gf_run.py` (precheck, training runner, status), `gf_eval.py` (single formal evaluation and self-test), `tools/gf_driver.sh`, `tools/fetch_gf.sh` | `gated_fusion/` (`summary_zh.md`, `tables_zh.md`, `metrics.csv`, `contrasts.csv`, ...; see its `README.md`) | | `13_gated_fusion/README.md` |
| G2 training-length and data-amount supplement (exploratory training diagnostic) | `gf_learning_tests.py` (unit tests), `gf_learning.py` (plan file, precheck, smoke, timing, training runner, status), `gf_learning_eval.py` (single formal evaluation and self-test), `gf_learning_figs.py` (figures A and B with `check_drawn`), `tools/gf_learning_driver.sh`, `tools/fetch_gf_learning.sh` | `gf_learning_v1/` (`summary_zh.md`, `tables_zh.md`, `metrics.csv`, `contrasts.csv`, `perm_replicates.csv`, ...; see its `README.md`) | `gf_learning_v1/fig_A.*`, `fig_B.*` | `14_gf_learning/README.md` |

Independent audits of every item: `docs/experiments/05_audit/`.

### `tools/`

| Tool | Use |
|---|---|
| `gpu_status.sh <MiB>` | table of the GPUs of the servers and a PICK (least used GPU with enough free memory; faulty GPUs listed in `local/hosts.env` are EXCLUDED and never picked). Run it before every GPU job and export the variables it prints |
| `sync.sh "<message>" <paths...>` | commit only the given paths, run `leak_check.sh`, push, and update the mirror checkout on the servers with `git pull --ff-only` (nobody edits or commits in the mirror) |
| `fetch_results.sh <item>` | copy the small tables (and figures under 2 MB) from `work/out/<item>/` on the servers to `results/<item>/` |
| `fetch_v3.sh [subdir]` | phase 3: copy the small tables and figures (text, `.csv.gz`, PNG, PDF, each under 3 MB) from `work/out/final_1223_v3/<subdir>/` in the mirror to `audit/results/final_1223_v3/<subdir>/` (subdir: `foundation`, `safe`, `A`, `B`, `figures`, `summary`, `progress`); deletes nothing |
| `fetch_v4.sh [subdir]` | phase 4: the same for `work/out/final_1223_v4/<subdir>/` to `audit/results/final_1223_v4/<subdir>/` (subdir: `e1`, `e2`, `figures`, ...); deletes nothing |
| `v4_diag_perm_driver.sh FIRST LAST "<deadline>"` | post hoc diagnostics: trains the label-permutation replicates FIRST..LAST one after another on the GPU in `CUDA_VISIBLE_DEVICES` (a replicate counts when its 240 files exist); starts no new replicate after the deadline (Taipei time) or when a STOP file exists; writes `DONE`; never evaluates test pairs |
| `gf_driver.sh <run> <gpu_index> <workers>` | gated fusion supplement: formal training driver (precheck, true, then perm and bern, status); writes `DONE` only when all 540 fits are complete on one GPU model with one code version; never evaluates test episodes |
| `fetch_gf.sh` | gated fusion supplement: copy the small output files of `work/out/gated_fusion/gf25_v1/` from the mirror to `results/gated_fusion/`; deletes nothing; exits 1 when an expected file is missing |
| `gf_learning_driver.sh <run> <gpu_index> <workers> [K1,K2,K3,K4]` | training-length and data-amount supplement: formal training driver (precheck, then each batch with `--resume`, then `--status`); writes `DONE_<batch>` only when the batch is complete and the run so far is uniform (one GPU model, one code_sha, one runner_sha, one torch version); never evaluates test episodes |
| `fetch_gf_learning.sh` | training-length and data-amount supplement: copy the small output files of `work/out/gf_learning/gf_learning_v1/` from the mirror to `results/gf_learning_v1/` (files above 25 MB and `oof_scores_perm_reps.csv.gz` stay on the server); deletes nothing; exits 1 when an expected file is missing |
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

### Phase 2 (exploratory)

The exact commands, with every option, are in the rerun sections of the phase-2 documents: `06_pairing/results.md`
section 9, `07_one_update/alignment_and_controls.md` section 8 and `results.md` section 10, `07_one_update/diagnosis.md`
section 11, `08_second_policy/data.md` section 9 and `results.md` section 9, `09_phase2_summary/summary.md` section (g)
(all under `docs/experiments/`). The list below is abridged: it gives the order and the main subcommands, not every
command; the documents list each one. The order is:

9. X1 (CPU, about a minute): `test_pairing.py --data`, then `b1_pairing.py freeze`, `b1_pairing.py gate` (addendum
   A5; `tables` and `midpoint` refuse to run if it failed), `b1_pairing.py tables`, `b1_pairing.py midpoint`,
   `b1_initial_risk.py`, `b1_figures.py`.
10. X2a/X2b one update: `ou_selftest.py timeorder` / `evalsynth` and `ou_eval.py m4check` (CPU); `ou_run.py train`
    (GPU; `--run main --variants every,last --cutoffs 13,25`, then the B7 shuffled-label run `--run negctl --variants
    every --cutoffs 25 --shuffle-labels`), `ou_run.py rescore --mode v0` and `--mode donor` (GPU), `ou_selftest.py
    model`, `ou_lr.py --cutoffs 13,25`; then on the CPU `ou_eval.py scores`, `negctl`, `m4repro`, `b7`; the follow-up of
    the failed B7 check (not pre-specified): `ou_run.py train --run negctl_extra ... --shuffle-labels` (GPU, seeds 3–12),
    `ou_eval.py scores` / `negctl --run negctl_extra`, `ou_eval.py negdiag`, `atyp`; and only after
    them `ou_eval.py report ... --b7 fail` (it refuses without an explicit `pass` or `fail` that agrees with
    `b7_checks.json`), `ou_eval.py summary`, `ou_figures.py`; cost `ou_cost.py` (GPU).
11. X2c diagnosis (not pre-specified): `ou_selftest.py labels`, `ou_diag.py observe`, the predictions
    (`predictions.json`) committed before any diagnostic model, `ou_run.py train --label-mode bernoulli_task` and
    `--label-mode shuffle_global` (GPU), `ou_eval.py scores` / `negctl` for both runs, then `ou_diag.py fingerprints`,
    `compare`, `figure`, `seedci` and `motion --override-p1-gate "<reason>"` (change-log entry 5, point 3).
12. X3 pi0.5: inventory `p5_inventory.py`, `p5_replay_pilot.py`, `p5_emb_check.py`; images and features
    `p5_render.py` (GPU, EGL), `p5_selftest.py frames-vs-probe` / `frames-check`, `extract_features.py`,
    `p5_selftest.py feats-recompute`; dataset `p5_build_dataset.py dataset` / `feats` / `check`,
    `p5_selftest.py timeorder` / `pairs`, `p5_run.py check` / `smoke` / `estimate`; training with the phase-1 scripts
    on the pi0.5 dataset (`rq3_run.py train --root $R --dataset $R/dataset.npz --vis $R/vis_dinov3_vitb16.npy ...`,
    main run and `--shuffle-labels`), `p5_labels.py selftest` and `p5_labels.py train` (the Bernoulli and across-task label controls); then
    `rq3_eval.py scores`, `p5_labels.py fingerprints`, `p5_eval.py checks` (must come first; the other commands refuse
    without it or if it says stop), `p5_eval.py main`, `robust`, `side`, `supp`, `p5_figures.py`.
13. X4: `p2_summary.py --out $COMP_WORK/out/09_phase2_summary` (reads only the tracked tables in `results/`; pandas
    and matplotlib, no GPU; figures go to `<out>/figures` unless `--fig-out` is given), then
    `tools/fetch_results.sh 09_phase2_summary` and copy the figures to `figures/09_phase2_summary/`.

After each item: `tools/fetch_results.sh <item>` on the local machine; figures are copied from `results/<item>/figures/`
to `figures/<item>/`.

### Phase 3 (v3, exploratory)

The exact commands are also in the rerun sections of the phase-3 documents (`docs/experiments/10_final_v3/foundation.md`
section 9, `rq1_safe.md` "如何重跑", `rq2_score_replacement.md` section 9, `rq3_visual_swap.md` section 12) and in
`audit/results/final_1223_v3/manifest.json` (`commands`). Every step except the B inference runs on the CPU in a few
seconds to about a minute. On a server, in the mirror, after `source complementarity/env.sh`; outputs go to
`$COMP_WORK/out/final_1223_v3/<subdir>/` and come back with `bash complementarity/tools/fetch_v3.sh <subdir>` on the
local machine. The order is:

14. Y1 foundation: `CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_foundation.py`
    (`--no-hash-vis` skips the sha256 of the image-feature file); fetch `foundation`.
15. S (analysis environment of parts 1-3, `$COMP_PY_ANALYSIS`):
    ```bash
    export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
    R=$ACTPROBE_AUDIT_ROOT; O=$COMP_WORK/out/final_1223_v3
    A="--data-dir $R/data/safe/pi0fast_libero10 --cfg-dir $R/results/safe_own/train/lstm_encoded_mean --g4-csv $R/results/safe_own/g4_lstm/g4_per_seed.csv"
    CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY_ANALYSIS -I -B $COMP_REPO/audit/scripts/v3_safe_by_task.py $A --nboot 2000 --out-dir $O/safe
    CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY_ANALYSIS -I -B $COMP_REPO/audit/scripts/v3_safe_by_task.py $A --nboot 2000 --stac-variant rmean --out-dir $O/safe/stac_rmean   # not pre-specified
    CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY_ANALYSIS -I -B $COMP_REPO/audit/scripts/v3_safe_stac_check.py $R/data/safe/pi0fast_libero10 $O/safe/stac_variants.csv
    CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY_ANALYSIS -I -B $COMP_REPO/audit/scripts/v3_safe_fig.py $O/safe $O/figures/fig1_safe_pairing
    ```
    `v3_safe_by_task.py` also takes `--rng-seed` (default 20261118) and `--window` (common window in calls, default
    29). Fetch `safe` and `figures`, then copy `audit/results/final_1223_v3/safe/safe_by_task.csv` to
    `audit/results/final_1223_v3/safe_by_task.csv`.
16. A: `v3_a_tests.py` (unit tests on synthetic scores; exit code 1 if one fails), `v3_a_run.py --small` (one task,
    fold 0, training seed 0, 100 resamples; written to `$COMP_WORK/v3/v3_a/`), then `v3_a_run.py` (all), each as
    `CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/<script>`; fetch `A`.
17. B: on the local machine `bash complementarity/tools/gpu_status.sh 3000` and use its PICK (never a GPU marked
    EXCLUDED); on that server `export CUDA_VISIBLE_DEVICES=<picked gpu>` and
    `nice -n 10 $COMP_PY -B complementarity/scripts/v3_b_infer.py` (frozen phase-1 checkpoints, inference only;
    `--small`: fold 0, training seed 0, M7 only, for timing; `--threads` sets the CPU threads, default 4; caches in
    `$COMP_WORK/v3/B/`), then `CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_b_analyze.py`
    (`--no-hash-vis` as in step 14); fetch `B`.
18. Y5: `v3_summary.py` reads only files tracked in the repository, so first commit the fetched results of steps 14-17
    with `tools/sync.sh` (which also updates the mirror). Then
    ```bash
    CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_summary.py --out $COMP_WORK/out/final_1223_v3/summary --fig-out $COMP_WORK/out/final_1223_v3/figures
    CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/v3_summary.py --manifest $COMP_WORK/out/final_1223_v3/summary/run_info.json --out $COMP_WORK/out/final_1223_v3/summary
    ```
    The first command runs itself a second time in a temporary directory and stops unless the outputs are
    byte-identical. Fetch `summary` and `figures`, and move `main_table.csv`, `summary_values.json`, `checks.md` and
    `manifest.json` from `audit/results/final_1223_v3/summary/` to `audit/results/final_1223_v3/`.
    `v3_summary.py --check-docs <file.md> [...]` checks that every decimal number in the given documents equals a
    formatted value of `main_table.csv` and that every quoted id exists.
19. Additions after v3 (plan section 10; not pre-specified, added after the v3 results were seen, descriptive only):
    progress-matched pairs, the donor-motion split of B, the motion-score row of A and the gains the intervals
    exclude. CPU only, a few seconds each; code in `src/comp/v3_progress.py` and `scripts/v3_progress*.py`:
    ```bash
    CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress_tests.py --out $COMP_WORK/v3/progress_check/tests   # unit tests (without --out they overwrite unit_tests.json in the output folder)
    CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress.py --small   # trial: 100 resamples, in $COMP_WORK/v3/progress_pg_impl/small/
    CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress.py           # all; to $COMP_WORK/out/final_1223_v3/progress/
    ```
    Fetch `progress`. The report macros of these rows are then regenerated on the local machine (standard library
    only; reads only `audit/results/final_1223_v3/progress/progress_table.csv`, writes
    `docs/report/v3_progress_numbers.tex`; `v3_numbers.tex` and the poster are not touched):
    ```bash
    python3 -B complementarity/scripts/v3_progress_numbers.py
    python3 -B complementarity/scripts/v3_progress_numbers.py --check   # second code path, no id shared with v3_numbers.tex, every PG- id of main.tex defined
    ```
    Document: `docs/experiments/10_final_v3/progress.md`.

### Phase 4 (V4, exploratory)

The exact commands, with every option, are in `docs/experiments/11_final_v4/exp1_ranking.md` section 10 (E1),
`exp2.md` section 8 (E2) and `docs/experiments/11_final_v4/README.md` ("重建"). On a server, in the mirror, after
`source complementarity/env.sh`; before every GPU job run `bash complementarity/tools/gpu_status.sh <MiB>` on the local
machine and use its PICK (E1 used the RTX 3090 GPUs, never a GPU marked EXCLUDED). Outputs go to
`$COMP_WORK/out/final_1223_v4/<subdir>/` and come back with `bash complementarity/tools/fetch_v4.sh <subdir>`.

20. E1: `v4_run.py pools` (pair pools, check C3), `v4_tests.py` (unit tests C2) and `v4_tests.py --c1` (C1 (i), CPU);
    on the GPU `v4_run.py c1gpu` (C1 (ii)), then `v4_run.py train` for the arms in the fixed order (Hybrid M4, M6, M7;
    SS-c and ST-c M4, M7; permuted and Bernoulli labels with Hybrid and weight 0, M4, M7); after all training, once,
    `CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_eval.py --bce-source stored`; fetch `e1`.
21. E2: `v4_reap_data.py frames`, `splits`, `selftest` (frame cache from the stored re-rendered frames; the cache was
    deleted after the run); per fold and seed `v4_reap_train.py --fold F --seed S --stage all` on one GPU; the leak
    check `v4_reap_perm.py train --fold 0 --seed 0`; only after all training `v4_reap_score.py ... --split test
    --allow-test` and `v4_reap_perm.py score --fold 0 --seed 0`; then `CUDA_VISIBLE_DEVICES="" ... v4_reap_eval.py`
    and, for the post hoc description of the leak check, `v4_reap_lengthcheck.py` (CPU, stored scores only); fetch
    `e2`.
22. Table, macros, figures and PDFs, on the local machine (standard library only) unless noted:
    ```bash
    python3 -B complementarity/scripts/v4_summary.py                 # audit/results/final_1223_v4/v4_table.csv
    python3 -B complementarity/scripts/v4_summary.py --check
    python3 -B complementarity/scripts/v4_report_numbers.py          # docs/report/v4_numbers.tex (copy it to docs/poster/)
    python3 -B complementarity/scripts/v4_report_numbers.py --check  # second code path; every V4- id used in docs/report/main.tex is defined
    # figures: on a server, CPU only (pandas, matplotlib); two runs give byte-identical files
    CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_figure.py $COMP_WORK/out/final_1223_v4/figures --figures main,e1,added
    ```
    Fetch `figures` and copy the PDFs to `docs/report/fig/` (and those the poster uses to `docs/poster/fig/`). The
    report and the poster are built with XeLaTeX (tectonic): `tectonic -X compile docs/report/main.tex` and
    `tectonic -X compile docs/poster/poster.tex`; the PDFs are copied to `docs/report.pdf` and `docs/poster.pdf`.
23. Post hoc diagnostics (plan `docs/plan/PLAN_1223_V4_DIAG.md`; the exact commands are in the header of each script
    and in the documents of `docs/experiments/12_v4_diagnostics/`; outputs go to
    `$COMP_WORK/out/final_1223_v4/diagnostics/`). CPU: `v4_diag_swap_handoff.py`, `v4_diag_swap.py`,
    `v4_diag_aggregation.py aggregate`, `v4_diag_reap.py facts` and `aggregate`, `v4_diag_init.py analyze`; GPU:
    `v4_diag_aggregation.py reinfer`, `v4_diag_init.py score`, the replicates with `v4_diag_perm_run.py train --rep 0`
    and then `tools/v4_diag_perm_driver.sh 1 50 "<deadline>"`, the ReAP folds with `v4_diag_reap_perm.py`. The single
    evaluation `v4_diag_perm_eval.py --final` has been run once; a second run needs `--rerun-reason`, which is logged.
    Macros and the replicate table, on the local machine:
    ```bash
    python3 -B complementarity/scripts/v4_diag_perm_summary.py       # permutations/summary_macros.csv
    python3 -B complementarity/scripts/v4d_report_numbers.py         # docs/report/v4d_numbers.tex, poster copy, v4d_perm_table.tex
    python3 -B complementarity/scripts/v4d_report_numbers.py --check # second code path; every VD- id of main.tex and poster.tex is defined
    ```

### Gated fusion supplement (exploratory, after the V4 freeze)

Plan `docs/plan/PLAN_GATED_FUSION.md`. The exact commands, in the order they were run, with versions, times and the
resume procedure, are in [`results/gated_fusion/README.md`](results/gated_fusion/README.md) sections 2-6; it also shows
how to recompute both result tables from `by_pair.csv.gz` without the servers (section 8). On a server, in the mirror,
after `source complementarity/env.sh`:

24. `gf_tests.py --synthetic` and `--real` (CPU), `gf_run.py --precheck --run gf25_v1` (CPU), `gf_run.py --smoke
    --resume` (GPU), `gf_eval.py --selftest` (CPU); then, in tmux on the GPU picked by `tools/gpu_status.sh`,
    `bash complementarity/tools/gf_driver.sh gf25_v1 <gpu_index> 3`; after all 540 fits, once,
    `CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_eval.py --run gf25_v1 --require-complete`
    (it has been run; a second run needs `--rerun-reason`, which is logged); on the local machine
    `bash complementarity/tools/fetch_gf.sh`.

### Training-length and data-amount supplement (exploratory training diagnostic)

Plan `docs/plan/PLAN_GF_LEARNING.md`. The exact commands, in the order they were run, with versions, times, the resume
procedure and the completeness check, are in [`results/gf_learning_v1/README.md`](results/gf_learning_v1/README.md)
sections 2-6; section 8 shows how to recompute any contrast from `by_pair.csv.gz` without the servers. On a server, in
the mirror, after `source complementarity/env.sh` and with `P="nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning.py"`:

25. `CUDA_VISIBLE_DEVICES="" $P --write-plan --run gf_learning_v1`; `$P --timing --workers W --epochs 20` and
    `$P --timing-report` (GPU); `gf_learning_tests.py --synthetic` (CPU) and `--real --device cuda` (GPU);
    `$P --smoke` (GPU); `gf_learning_eval.py --selftest` (CPU); then, in tmux on the GPU picked by
    `tools/gpu_status.sh`, `bash complementarity/tools/gf_learning_driver.sh gf_learning_v1 <gpu_index> 5` (it runs
    `--precheck` and K1, K2, K3, K4 with `--resume`; `$P --run gf_learning_v1 --status` shows completeness); after the
    training, once, `CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning_eval.py --run
    gf_learning_v1 --formal` (it has been run; a second run needs `--rerun-reason`, which is logged), then
    `gf_learning_figs.py --dir $COMP_WORK/out/gf_learning/gf_learning_v1`; on the local machine
    `bash complementarity/tools/fetch_gf_learning.sh`.
