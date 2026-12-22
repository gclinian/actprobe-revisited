# Revisiting ActProbe: what do early failure detectors for robot policies actually measure?

## What this is

Code and result tables for a study of early failure detectors for generative robot policies. The study starts from
ActProbe ([arXiv:2606.08508](https://arxiv.org/abs/2606.08508)) and SAFE
([arXiv:2506.09937](https://arxiv.org/abs/2506.09937)). It has five parts:

1. **Reproduction and evaluation audit.** Reproduction of ActProbe's Table 1 with its released code and data, and an
   audit of the evaluation protocol of ActProbe and SAFE: how much of the pooled early-detection AUROC a per-task
   failure-rate lookup table already explains, and what remains among rollouts of the same task.
2. **Replicated-scene rollouts.** Our own rollouts of SmolVLA, π0 and π0.5 on LIBERO with every action chunk recorded,
   including exact replicates of the same scene with different noise seeds, perturbed scenes and re-planning variants.
3. **The LEVELS detector.** A detector built as a shrunk stack of evidence members plus an explicit task prior
   (`stack_shrunk`, `levels_v2` in the code), evaluated on ActProbe's released data, on our rollouts and on SAFE's
   rollouts.
4. **ActProbe on world-action models.** ActProbe's features and detector applied to world-action models
   (Cosmos3-Edge, Light-WAM) and compared with vision-language-action policies in the same rollout harness.
5. **Complementarity: fusion and continued vision.** A pre-registered follow-up on the six-seed SmolVLA replicates of
   part 2: do two detectors err on different rollouts, does fusing a hidden-state detector with the training-free
   action score help, and does a monitor gain from seeing the current camera frames instead of only the first one
   ([`complementarity/`](complementarity/README.md); results index [`docs/experiments/README.md`](docs/experiments/README.md),
   plan and decision rules [`docs/plan/`](docs/plan/), progress log [`docs/progress/STATUS.md`](docs/progress/STATUS.md)).
   Phase 3 (v3, exploratory) adds three analyses on SAFE's rollouts and the SmolVLA replicates; index
   [`docs/experiments/10_final_v3/README.md`](docs/experiments/10_final_v3/README.md).
   Phase 4 (V4, exploratory) adds two experiments at mid-episode, on the training objective (E1) and on the
   architecture (E2, one external detector); summary
   [`audit/results/final_1223_v4/summary.md`](audit/results/final_1223_v4/summary.md) (Traditional Chinese), index
   [`docs/experiments/11_final_v4/README.md`](docs/experiments/11_final_v4/README.md).
   Post hoc diagnostics before submission (exploratory, proposed after the V4 results were seen; they change no V4
   reading) check the swap decomposition, the score aggregation and the label-permutation control of E1 (50 further
   permutations) and the ReAP leak check; summary
   [`audit/results/final_1223_v4/diagnostics/summary.md`](audit/results/final_1223_v4/diagnostics/summary.md)
   (Traditional Chinese), index [`docs/experiments/12_v4_diagnostics/README.md`](docs/experiments/12_v4_diagnostics/README.md).

## Headline findings

All numbers are AUROC × 100 (50 = chance). Details, intervals and caveats are in the [report](docs/report.pdf).

- **Reproduction.** ActProbe's released checkpoints reproduce its published Table 1 within 0.9 points; retraining
  reproduces seven of nine cells within about 2 points (GR00T unseen does not: 63.7 against 76.3 published).
- **The pooled metric is mostly the task prior.** On seen tasks, 84–97 % of the failure–success pairs behind the
  pooled early-detection AUROC compare different tasks. A lookup table of per-task failure rates, which never
  observes a rollout, is within 3.6 points of ActProbe in four of five settings.
- **Same task, no consistent advantage.** Among rollouts of the same task that are still running, ActProbe scores
  58–70. Its lead over the training-free STAC-Single score is +9.2 on the pooled metric and −0.0 on the same-task
  metric (mean of nine cells). The same pattern holds for SAFE on its own data (SAFE-LSTM: +9.0 pooled, +1.0 same-task).
- **The scene decides a lot.** With rollouts replicated from the same simulator state, about half (46–59 %) of the
  above-chance same-task AUROC in the first quarter of an episode is the difficulty of the scene. Outcomes of one
  scene correlate at 0.48; a 0.1 mm displacement of the objects flips 16 % of single outcomes.
- **LEVELS** (explicit task prior + shrunk evidence stack + per-task alarm thresholds) is slightly but consistently
  ahead of ActProbe in cross-validation (+3.8 pooled, +6.3 same-task on seen tasks) and spreads false alarms more
  evenly over tasks. It is **not** established above the training-free score, and on the paper's own partitions its
  pooled lead (+1.9) has a task-level interval that includes zero. We do not claim a new state of the art.
- **World-action models.** In its released setting Cosmos3-Edge has no chunk overlap and almost no failures (14 in
  500), so ActProbe has nothing to measure. Re-planned every 8 steps it behaves like a VLA (same-task 70.2 against
  69.9 for STAC-Single). The π0 detector shipped with ActProbe does not transfer to other policies (same-task 48–62).
- **Fusing two detectors** (part 5; same-scene pairs, first quarter of an episode = first 13 policy calls). STAC-Single
  and SAFE-LSTM disagree on 38.6 % of the pairs, against 29.4 % between two training seeds of SAFE-LSTM, but their
  errors are positively correlated. Fusing them changes the same-scene AUROC by −0.6 [−2.6, +1.2] against STAC-Single:
  the gain is limited (below the pre-registered threshold of 3 points). At mid-episode: +1.6 [−0.2, +3.3], not enough
  evidence.
- **Continued vision** (part 5). A monitor that sees the current camera frames against the same model that sees only
  the first frame: −1.9 [−5.8, +1.9], the gain is limited (below 3 points), a verdict that holds only for the
  pre-registered LSTM in the first quarter; under a stricter reading of the plan (inconsistent directions count as a
  failed check) it would be "not judged", and neither reading supports an improvement. With shuffled training labels
  the same difference is −1.8 [−5.3, +1.7], so the estimate may be a label-free offset of the score. At mid-episode:
  +3.3 [−1.1, +7.5], not enough evidence. Continued vision costs 233.7 ms per 25 policy calls on an RTX 3090.
- **What vision adds beyond actions** (part 5, phase 2; exploratory, planned analyses fixed in a dated addendum
  before their numbers; [summary](docs/experiments/09_phase2_summary/summary.md)). For a monitor that already reads the action
  chunks and the proprioception, adding the first image did not improve the AUROC under any of the three pairings
  (within a scene: first quarter +0.1 [−3.2, +3.3], cannot be distinguished from zero; mid-episode −6.4 [−10.6, −2.1],
  lower). Adding the later images to the first-image monitor (M7 − M6) improves at mid-episode on cross-scene pairs
  (and on the same-task set that contains them; +5.3 [+1.8, +9.4] cross-scene); within a scene it cannot be
  distinguished from zero (+3.3 [−1.1, +7.5]). Against the monitor without images (M7 − M4) the full vision input is
  lower across scenes (−5.5 [−9.9, −1.4]) and cannot be distinguished from zero within a scene (−3.1 [−7.7, +1.3]).
  Showing the current frame once at the scoring call is not judged, because a pre-specified shuffled-label
  control failed; its difference (+0.3 [−1.3, +2.0]) is kept on record and not used as evidence. On a second policy,
  π0.5, with monitors retrained on its own rollouts, five of six differences replicate SmolVLA (same direction,
  overlapping intervals; the first image is lower at 250 environment steps, −18.8 [−26.8, −10.5]), with low power: its
  intervals are 1.6 to 2.4 times wider.
- **Evaluation, score replacement and foreign frames** (part 5, phase 3; exploratory: proposed after the earlier
  results were seen, on the same rollouts, with rules fixed in [`docs/plan/PLAN_1223_V3.md`](docs/plan/PLAN_1223_V3.md)
  before any phase-3 number; [index](docs/experiments/10_final_v3/README.md); every number below is read from
  [`main_table.csv`](audit/results/final_1223_v3/main_table.csv) by the id in the HTML comment next to it).
  (RQ1) On SAFE's own π0-FAST rollouts, in this project's reproduction the ranking of SAFE-LSTM and STAC-Single is
  sensitive to the pairing: on unseen tasks SAFE-LSTM minus STAC-Single is +6.19 [+2.67, +10.43]<!-- S-UNS-POOL-MEAN -->
  on pooled pairs and −14.09 [−23.45, −3.01]<!-- S-UNS-SAME-MEAN --> on same-task pairs with the tasks held fixed, mostly
  from one task (SAFE task 5); when the tasks are resampled as well, the same-task interval is
  [−24.81, +6.42]<!-- S-UNS-SAME-MEAN-TASKBOOT, not pre-specified --> and includes zero (not pre-specified,
  descriptive: an existing task-level interval, not a phase-3 number). The split
  into pooled, same-task and cross-task pairs is an accounting identity, not a causal share of a task prior.
  (RQ2) Replacing a run's score by the scores of other runs from the same initial state costs every monitor some
  cross-scene AUROC in the first quarter (loss R = Own − Peer; M4 +3.4 [+2.1, +4.9]<!-- A-c13-R-M4 -->). The contrast
  K = R(M7) − R(M4) is −1.5 [−2.5, −0.6]<!-- A-c13-K -->, negative and near zero, and cannot be distinguished from zero at
  mid-episode (−1.5 [−3.1, +0.0]<!-- A-c25-K -->; before rounding the upper bound is slightly above zero,
  column `hi95`). K is not a visual gain. (RQ3) The frozen monitor with continued vision
  (M7) was re-scored with the later frames of another run of the same scene. By the rule fixed in advance the
  mechanism is not judged at mid-episode: in the low-mismatch half the interval includes zero
  (+9.3 [−3.5, +20.5]<!-- B-c25-LOWMIS-D -->), and the opposite-outcome frames also mismatch the run's actions and
  proprioception more, which is listed as an alternative explanation. With that reading stated,
  D = Matched − Reversed (pooled over all pairs; an artificial contrast built with the true outcomes, not a
  deployable score) is +22.6 [+12.3, +32.7]<!-- B-c25-D --> at mid-episode (per pair, not pre-specified,
  descriptive: 296 positive, 90 zero, 124 negative<!-- B-c25-D-NPAIRS-POS, B-c25-D-NPAIRS-ZERO, B-c25-D-NPAIRS-NEG; not pre-specified -->).
  No causal claim is made. Whether
  images help is answered only by the natural-input M7 − M4, which is not established (within a scene
  −1.7 [−5.4, +2.1]<!-- N-A-13-wi-M7mM4 --> in the first quarter and −3.1 [−7.7, +1.3]<!-- N-A-25-wi-M7mM4 -->
  at mid-episode). A and B use different populations and are not combined.
- **Training objective and architecture** (part 5, phase 4; exploratory: proposed after the mid-episode results were
  seen, on the same rollouts, at mid-episode only, with settings fixed in [`docs/plan/PLAN_1223_V4.md`](docs/plan/PLAN_1223_V4.md)
  and its dated additions before any of their test numbers; [summary](audit/results/final_1223_v4/summary.md); ids from
  [`v4_table.csv`](audit/results/final_1223_v4/v4_table.csv)). (E1) With a same-scene ranking term added to the BCE loss,
  the change of the image gain M7 − M4 is I = +1.0 [−2.8, +5.2]<!-- V4-E1-I -->; it is not judged, because a
  label-permutation control failed, so E1 neither supports nor rules out the training objective as a limit on the value of images.
  (E2) An adaptation of the official code of one external detector, ReAP, chosen by a rule fixed in advance, reaches
  71.1 [66.8, 75.1]<!-- V4-E2-REAP -->; ReAP − M4 is +1.6 [−2.6, +5.6]<!-- V4-E2-REAPmM4 --> (cannot be distinguished
  from zero) and ReAP − M7 is +4.7 [+0.3, +9.2]<!-- V4-E2-REAPmM7 --> (above zero). ReAP has no variant without images,
  so these compare whole methods and cannot be attributed to images or to any single factor. No earlier number or
  reading changes.

Documents (the four-question versions, swapped into these paths on 22 Dec 2026 after their independent examinations):

- Report (CVPR template, English, 49 pages, main text on pages 1-8): [`docs/report.pdf`](docs/report.pdf); source
  [`docs/report/main.tex`](docs/report/main.tex) with the number macro files `docs/report/*_numbers.tex`.
- Poster (A0 portrait, English): [`docs/poster.pdf`](docs/poster.pdf); LaTeX source
  [`docs/poster/poster.tex`](docs/poster/poster.tex), PowerPoint source [`docs/poster.pptx`](docs/poster.pptx), both
  written by [`complementarity/scripts/make_poster.py`](complementarity/scripts/make_poster.py) from the content file
  [`docs/poster/poster_content.json`](docs/poster/poster_content.json); build notes in
  [`docs/poster/README.md`](docs/poster/README.md). The PDF export of the PowerPoint version
  (`docs/poster_from_pptx.pdf`) has not been made: no program on the build machine opens PowerPoint files; the steps for
  a team member are in the poster README.
- Chinese drafts (Traditional Chinese): the authors' original [`docs/研究報告整理.md`](docs/研究報告整理.md) and the
  updated version with the gated-fusion and training-diagnostic results
  [`docs/研究報告整理_更新版.md`](docs/研究報告整理_更新版.md).
- Training-length and data-amount experiment of RQ4 (exploratory training diagnostic added after all earlier results):
  plan [`docs/plan/PLAN_GF_LEARNING.md`](docs/plan/PLAN_GF_LEARNING.md), results
  [`complementarity/results/gf_learning_v1/`](complementarity/results/gf_learning_v1/README.md), write-up
  [`docs/experiments/14_gf_learning/README.md`](docs/experiments/14_gf_learning/README.md).
- Number ledgers of the Chinese draft and the map from the draft to the report:
  [`ledger_A.md`](docs/experiments/15_four_questions/ledger_A.md),
  [`ledger_B.md`](docs/experiments/15_four_questions/ledger_B.md),
  [`report_map.md`](docs/experiments/15_four_questions/report_map.md).

The report, *What Do Robot Failure Detectors Learn? From Task Difficulty and Scene Differences to Multimodal
Information*, is organised by four research questions: RQ1 task difficulty, RQ2 the initial scene, RQ3 whether a
detector only sees that the arm is stuck, RQ4 whether images add value beyond actions and arm state. The earlier
studies (reproduction and audit, replicated scenes, LEVELS, world-action models, the pre-registered complementarity
study and its follow-up, the v3 and V4 analyses, the post hoc diagnostics, gated fusion and the training diagnostics)
are kept in its appendices with their numbers unchanged. The previous versions of the report and the poster are in
[`docs/archive/`](docs/archive/README.md); the version before the four-question rewrite (commit `6242152`) is
[`report_gf_6242152.pdf`](docs/archive/report_gf_6242152.pdf) and
[`poster_gf_6242152.pdf`](docs/archive/poster_gf_6242152.pdf).

![Poster preview](docs/poster_preview.png)

## Repository layout

```
audit/                 parts 1-3 (one "run directory"; the code expects to be run from here)
  src/                 Python packages: apdata, aprollout (rollout harness), gpuguard, method, method_own,
                       method_safe (LEVELS and references), safe_patched (two patched SAFE files), vlafd
  scripts/             experiment, analysis, audit and figure scripts (about 525 files); v3_safe_*.py: part 5,
                       phase 3, item S
  env.sh               analysis environment; env_rollout.sh: rollout environment
  results/             small summary tables (*.md, *.csv, *.json under 300 KB) behind the reported numbers;
                       results/final_1223_v3/: part 5, phase 3 (main_table.csv, figures, per-item files);
                       results/final_1223_v4/: part 5, phase 4 (v4_table.csv, summary.md, e1/, e2/, figures);
                       results/final_1223_v4/diagnostics/: post hoc diagnostics (summary.md, checks.md)
  figures/             figures (png + pdf)
  results.tsv          ledger of experiments
  predictions.tsv      predictions registered before the results, with verdicts
  RELATED_WORK.md      related work notes
wam/                   part 4: files to overlay on the ActProbe repository (see wam/UPSTREAM.md)
  wm/ wm_an/ wm_cp/ wm_lw/ wm_uva/   rollout harnesses and the analysis pipeline
  scripts/             launchers, environment builders, analysis and number-audit scripts
  results/ figures/    summary tables and figures; results.tsv, predictions.tsv
  README_WAM.md        the authors' original usage notes for this part
complementarity/       part 5: library, scripts, small result tables and figures (see complementarity/README.md)
                       results/gated_fusion/: gated fusion supplement (exploratory, added after the V4 freeze;
                       summary_zh.md, tables_zh.md, metrics.csv, contrasts.csv)
                       results/gf_learning_v1/: training-length and data-amount supplement (RQ4, exploratory
                       training diagnostic added after all earlier results; summary_zh.md, README.md, metrics.csv,
                       contrasts.csv, figures A and B)
docs/                  report (CVPR template) and poster (A0): PDFs, LaTeX sources, poster.pptx; archive/: earlier versions
  plan/                part 5: plan and pre-registration (sample, primary comparisons, decision rules, change log);
                       phase 2: PLAN_1223.md and PREREGISTRATION_ADDENDUM.md (exploratory analyses, change log 1-5);
                       phase 3: PLAN_1223_V3.md (exploratory analyses S, A, B);
                       phase 4: PLAN_1223_V4.md (exploratory experiments E1, E2);
                       PLAN_1223_V4_DIAG.md (post hoc diagnostics before submission)
                       PLAN_GATED_FUSION.md (gated fusion supplement GF4/GF6/GF7, exploratory, added after
                       the V4 freeze; changes no earlier number or conclusion)
                       PLAN_GF_LEARNING.md (training-length and data-amount supplement of RQ4: GF4/GF6/GF7 trained
                       100 epochs under four selection rules, GF4/GF7 on 25-100 % of the training scenes;
                       exploratory training diagnostic added after all earlier results; changes no earlier number
                       or conclusion)
  experiments/         part 5: one result document per work item, audit notes, results index (Traditional Chinese);
                       phase 2 in 06_pairing/, 07_one_update/, 08_second_policy/; start at 09_phase2_summary/summary.md;
                       phase 3 in 10_final_v3/ (start at 10_final_v3/README.md); phase 4 in 11_final_v4/;
                       post hoc diagnostics in 12_v4_diagnostics/
                       gated fusion supplement (exploratory, after the freeze) in 13_gated_fusion/
                       training-length and data-amount supplement (exploratory training diagnostic) in
                       14_gf_learning/
  progress/            part 5: progress log (STATUS.md)
  proposal/            part 5: the project proposal
LICENSES/              full text of third-party licenses
NOTICE.md              third-party code and licenses
```

Not in this repository: rollout data, model weights, per-episode dumps, logs, the working journals and the paper
drafts. Several result tables and scripts refer to such files (`data/`, `logs/`, `scratch/`, `rounds/`, `paper/`,
`JOURNAL.md`, `REPORT.md`, `DECISIONS.md`). In text and data files, the original absolute paths were replaced by the
placeholders `<AUDIT_ROOT>` and `<WAM_ROOT>`.

## Requirements and setup

Everything was run on Linux with NVIDIA GPUs, `tmux`, conda (miniforge) and `uv`. Rollouts need a GPU and EGL
rendering. Most analysis scripts need only a CPU.

### Paths

| Variable | Meaning | Default |
|---|---|---|
| `ACTPROBE_AUDIT_ROOT` | run directory of parts 1-3 | the `audit/` directory of the checkout |
| `ACTPROBE_SIBLING_ROOT` | directory of an earlier project whose rollouts a few scripts read (`expB_*`, `vlafd`) | `<audit root>/../vla-language-failure-detection` |
| `WM_REPO` | part 4: ActProbe checkout with the `wam/` overlay | location of `wm_env.sh` |
| `WM_RUN` | part 4: run directory (environments, caches, data, logs, `third_party/`) | `$WM_REPO/../..` |
| `CONDA_ROOT`, `CONDA_EXE`, `UV` | conda installation, conda and uv executables used by the environment scripts | `$HOME/miniforge3`, `conda`, `uv` |

The code writes caches, logs, data and environments inside the run directory. Use a path without spaces.

### Parts 1-3 (`audit/`)

The code expects these directories under `audit/`. None of them is shipped.

| Directory | Content | Source |
|---|---|---|
| `third_party/actprobe` | ActProbe code with its released features, partitions and checkpoints | https://github.com/air-embodied-brain/actprobe at commit `bcdd52d` |
| `third_party/SAFE` | SAFE code | https://github.com/vla-safe/SAFE at commit `b8e31df` |
| `third_party/VLA-CF` | LIBERO-CF task files (used by the rollout harness) | https://github.com/yuffish/VLA-CF at commit `8280a50` |
| `data/safe/` | SAFE's released rollouts | link in SAFE's README; `scripts/safeown_download.py <drive_file_id> <output_path>` |
| `models/`, `cache/hf` | policy checkpoints `lerobot/smolvla_libero`, `lerobot/pi0_libero_finetuned_v044`, `lerobot/pi05_libero_finetuned_v044`; embedding model `Qwen/Qwen3-Embedding-0.6B` | Hugging Face |
| `data/smolvla_nominal`, `data/pi0_nominal`, `data/pi05_nominal` | our rollouts | produced by the campaigns of part 2 |
| `env/` | analysis environment (conda prefix, activated by `env.sh`) | no build script exists in the sources; ActProbe's `requirements-table1.txt` lists the packages its Table-1 code needs |
| `env_rollout/` | rollout environment | `bash src/aprollout/build_env.sh`: Python 3.12.16 and `src/aprollout/requirements_pinned.txt` (LeRobot 0.7.0, torch 2.10.0, MuJoCo 3.8.1, robosuite 1.4.0, hf-libero 0.1.5) |

The rollout harness reads LIBERO task files, initial states and assets from the LIBERO-CF checkout
(`src/vlafd/rollout.py`, `write_libero_config`). `source env.sh` (analysis) or
`source env_rollout.sh` (rollouts) before running a script; both put every cache inside the run directory.

### Part 4 (`wam/`)

`wam/` holds only the files that we added to the ActProbe repository. Overlay them on ActProbe commit `bcdd52d` as
described in [`wam/UPSTREAM.md`](wam/UPSTREAM.md), then `source wm_env.sh`. Environments are built by scripts:

| Environment | Build script | Content |
|---|---|---|
| `env_ap` | `scripts/ap_install_env.sh` | Python 3.11, CPU torch 2.10.0, ActProbe's `requirements-table1.txt` |
| `env_lerobot` | `scripts/wm_c3_build_env.sh` | Python 3.12.16, LeRobot 0.7.0, MuJoCo 3.8.1 (`scripts/wm_c3_requirements_pinned.txt`) |
| `env_lw` | `scripts/wm_lw_build_env.sh` | Python 3.10.20, Light-WAM's pins, MuJoCo 3.3.2 |
| `env_uva` | `scripts/wm_uva_build_env.sh` | Python 3.9 (prepared, not used for results) |

Downloads: `scripts/wm_c3_download_ckpt.sh` (`lerobot/Cosmos3-Edge-Policy-LIBERO_10`),
`scripts/wm_lw_download_weights.sh` (Light-WAM weights, pinned revisions), a Light-WAM checkout
(https://github.com/L1ziang/Light-WAM, commit `db7d05e`) and a LIBERO checkout under `$WM_RUN/third_party/`.

## Entry points

Usage lines are in the header of each script. The scripts below are the starting points; most other scripts are
steps of these pipelines, number audits (`audit*`, `lead_check*`) or one-off checks.

### 1. Reproduction and evaluation audit (`audit/`)

- `scripts/launch_table1_train.sh`, `scripts/train_seeded.py`, `scripts/make_table1.py`: ActProbe's Table 1 with the
  official code (bundled checkpoints and retraining with several seeds).
- `scripts/audit_launch.py` (jobs: `scripts/audit_train.py`): input-masked ActProbe variants and non-learned
  baselines on the official Table-1 cells.
- `scripts/cv_launch.py` (jobs: `scripts/cv_train.py`), then `scripts/cv_metrics.py`, `scripts/cv_bootstrap.py`,
  `scripts/cv_alarms.py`, `scripts/cv_summary.py`: cross-validated folds with the pooled and the same-task metric.
- `scripts/hs_launch.py`: the hidden-state baselines of the ActProbe release on the same folds.
- `scripts/rl_pipeline.sh`: run-level evidence models. `scripts/acct_model.py`: accounting model that links per-task
  failure rates, same-task evidence and the pooled AUROC.
- `scripts/opv_analysis.py`, `scripts/opv_extra.py`: operational value of a task gate, a pre-execution predictor and
  a run-level monitor.
- `scripts/safeown_*.py`: the same audit on SAFE's released rollouts (training with `scripts/safeown_safe_train.py`).
- `scripts/fig_<name>.py`: figures (`source env.sh && python scripts/fig_<name>.py`; shared code in
  `scripts/fig_common.py`).

### 2. Replicated-scene rollouts (`audit/`)

- `src/aprollout/campaign.sh start [name] [preset]` (SmolVLA), `src/aprollout/campaign_pi0.sh`,
  `src/aprollout/campaign_pi05.sh`: resumable rollout campaigns in tmux. The rollout modules are
  `aprollout.rollout_nominal`, `rollout_pi0`, `rollout_pi05`, `rollout_perturb`, `rollout_perturb_rep`,
  `rollout_replan`, `rollout_sensor`.
- `scripts/own_pipeline.sh`, `scripts/ownaudit_pipeline.sh`: dataset, failure labels and the evaluation audit on our
  own rollouts.
- `scripts/rep_pipeline.sh`, `scripts/rep_pi0_pipeline.sh`, `scripts/rep_pi05_pipeline.sh`: analysis of replicates.
- `scripts/perturb_pipeline.sh`, `scripts/perturb_rep_pipeline.sh`, `scripts/sensor_pipeline.sh`,
  `scripts/replan_pipeline.sh`, `scripts/pre_pipeline.sh`: perturbed scenes, image noise, re-planning and
  pre-execution failure predictors.

### 3. LEVELS (`audit/`)

- Definition: `src/method/variants/v2.py` (`StackShrunk`, variant `stack_shrunk`) and
  `src/method/variants/m1_levels.py` (`LevelsV2`, variant `levels_v2`); task prior and calibration in
  `src/method/features.py`.
- ActProbe's released data: `scripts/m_eval.py`, `scripts/m_eval_table1.py` (first version) and `scripts/m1_eval.py`,
  `scripts/m1_eval_table1.py` (`levels_v2`). Development screens: `scripts/m_screen*.py`, `scripts/m1_screen_v3.py`.
- Our rollouts: `src/method_own/`, `scripts/e3_eval.py`, `scripts/r9_eval.py`.
- SAFE's rollouts: `src/method_safe/`, `scripts/e2_eval.py`.

### 4. World-action models (`wam/`, after the overlay)

- Rollouts: `scripts/wm_c3_campaign.sh A|B` (Cosmos3-Edge), `scripts/wm_vla_campaign.sh S` (SmolVLA in the same
  harness), `scripts/wm_lw_campaign.sh` (Light-WAM). Harnesses: `wm/rollout_lerobot.py`, `wm_lw/rollout_lightwam.py`.
- Analysis of one campaign: `bash scripts/wm_an_campaign.sh <campaign_dir> <tag>`.
- Cross-policy tables and figures: `scripts/wm_an_final.py`; paired comparison `scripts/wm_an_paired.py`; transfer
  matrix `scripts/wm_an_matrix.py`; figures `scripts/wm_an_figures.py`.
- ActProbe's own Table 1 in this setting: upstream `scripts/run_table1.sh`, then `scripts/ap_summarize.py`.
- All commands: [`wam/README_WAM.md`](wam/README_WAM.md) and `wam/results/an/README.md`.

## Status and limitations

- Simulation only (LIBERO; the released ActProbe and SAFE data). No real-robot experiment.
- Part 5, phase 2 is exploratory: the planned analyses were proposed after the pre-registered phase-1 results and
  fixed in an addendum before their numbers (a diagnosis and descriptive statistics added afterwards are marked as not
  pre-specified); they make many comparisons without a multiplicity correction. Its first two parts
  re-split the phase-1 SmolVLA rollouts and are not an independent validation; the one-update comparison is not judged
  (a control failed); the π0.5 replication has 127 to 158 pairs. Labels are the final outcome only, so no result says
  when a failure happens. See section (f) of
  [`docs/experiments/09_phase2_summary/summary.md`](docs/experiments/09_phase2_summary/summary.md).
- Part 5, phase 3 (v3) is exploratory: proposed after the phase-1 and phase-2 results were seen, on the same rollouts,
  with rules fixed in [`docs/plan/PLAN_1223_V3.md`](docs/plan/PLAN_1223_V3.md) before its numbers; analyses outside that
  plan are marked as not pre-specified and support no conclusion. RQ1 uses SAFE's three splits with three unseen tasks
  each and depends on one task. RQ2 and RQ3 use only SmolVLA; analysis B cannot be run on π0.5, which has at most
  3<!-- P-PI05-MAXREP --> replicates per scene. The two analyses use different populations and are
  never added, subtracted or turned into shares; Matched and Reversed use the true outcomes, are not deployable scores
  and support no causal claim. See [`audit/results/final_1223_v3/summary.md`](audit/results/final_1223_v3/summary.md).
- Part 5, phase 4 (V4) is exploratory: two experiments proposed after the mid-episode results were seen, on the same
  rollouts, at mid-episode only, without a multiplicity correction. E1's main quantity, the image gain under the
  hybrid objective and M7's own change are not judged (a label-permutation control failed, with one permutation per
  fold and seed). E2 runs one external detector as an adaptation of the official code (one sample per policy call, the
  first 25 calls); it has no variant without images, so it compares whole methods. Its leak check (one fold, one seed)
  is below chance for a reason that was not tested by retraining. The manual checks left to the team are listed in
  [`audit/results/final_1223_v4/summary.md`](audit/results/final_1223_v4/summary.md). The diagnostics added before
  submission are post hoc and exploratory and change no V4 reading; what they did and did not do is in
  [`audit/results/final_1223_v4/diagnostics/summary.md`](audit/results/final_1223_v4/diagnostics/summary.md).
- This is research code. It was produced largely by automated coding agents under human direction. Comments refer to
  the agents' working files (`JOURNAL.md`, `DECISIONS.md`, `rounds/`), which are not included.
- For the release, absolute paths were replaced by environment variables with defaults relative to the checkout, and
  private identifiers were removed. Not every script was run again after that change. Checksums of scripts that are
  recorded in result files refer to the versions before the change.
- Some code is specific to the machines that were used. One GPU of the server was faulty, so `src/gpuguard` and
  `scripts/gpu1_guard.sh` refuse every device except one hard-coded GPU, and the launchers assume that layout. Adapt or
  remove these guards on other hardware. Launchers also assume `tmux`.
- `scripts/g0b_valid.py` builds an overlay copy of the run directory. It relies on the default (file-relative) run
  root: leave `ACTPROBE_AUDIT_ROOT` unset when you use it.
- `audit/results/` and `wam/results/` hold summary tables only. Large tables, per-episode files and all inputs
  (rollouts, features, trained models) are not included, so the tables cannot be rebuilt from this repository alone.
- Some experiments were paused before they finished: the second noise seed of the world-action-model rollouts and the
  RoboCasa track (Cosmos Policy; prepared in `wam/wm_cp/`, not run). The UVA harness (`wam/wm_uva/`) is untested.

## Citation

```bibtex
@misc{actprobe_revisited_2026,
  title  = {What Do Multimodal Robot Failure Detectors Actually Learn? Disentangling Task Priors, Scene Difficulty, and Visual Evidence},
  author = {林冠辰 and 邱品諺 and 蔡承恩},
  year   = {2026},
  note   = {Course project report. \url{https://github.com/gclinian/actprobe-revisited}}
}
```

Please also cite the work this study builds on: ActProbe (arXiv:2606.08508), SAFE (arXiv:2506.09937), and the
policies and benchmarks that you use (LIBERO, LeRobot, SmolVLA, π0, π0.5, Cosmos, Light-WAM).

## License

Our code is released under the MIT License (see [`LICENSE`](LICENSE)). Files that derive from third-party code keep
their original licenses; see [`NOTICE.md`](NOTICE.md).
