"""[exp-G0B] Rebuild plan after the GPU-0 re-run: every analysis step with its inputs, outputs, cost and command;
taint propagation (which result directories contain a GPU-0-derived input) and the stages S-A ... S-G.

  python scripts/g0b_stages.py map            -> results/gpu0_rerun/rebuild_map.md + rebuild_map.csv
  python scripts/g0b_stages.py steps <stage>  -> the step list of a stage (tab separated: id, env, command)
  python scripts/g0b_stages.py check <stage> [--allow-partial]  -> input completeness of a stage (exit 1 if not)
Commands are run by scripts/g0b_rebuild.sh with the working directory = an overlay root (scripts/g0b_valid.py), so
`results/...` and `data/...` in them are the overlay's (valid inputs, fresh outputs). $W = number of workers (<= 4).
Inputs: data:<dir> (data/<dir>), res:<dir> (results/<dir>), jt:<group> (results/gpu0_rerun/valid/<group>).
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import csv
import json
import sys
from pathlib import Path

RUN = Path(_AUDIT_ROOT)
OUT_MD = RUN / "results/gpu0_rerun/rebuild_map.md"
OUT_CSV = RUN / "results/gpu0_rerun/rebuild_map.csv"
PY = "nice -n 15 python -B"

# ---------------------------------------------------------------------------------------------- GPU-0 sources
SOURCES = {   # input -> why it is GPU-0 derived
    "data:smolvla/campaign1": "1,900 of 4,000 episodes gpu 0",
    "data:smolvla/campaign1[L10]": "500 of the 1,000 LIBERO-10 episodes gpu 0",
    "data:smolvla/campaign2": "1,030 of 2,000 gpu 0",
    "data:smolvla/campaign4": "1,252 of 2,500 gpu 0",
    "data:smolvla/_validate_perturb": "19 of 19 gpu 0 (displacement-hook validation)",
    "data:smolvla/_validate_sensor": "1 error record gpu 0 (a_sd0)",
    "data:pi05/campaign6": "1,070 of 1,500 gpu 0",
    "data:pi0/campaign3b": "1,073 (+1 re-run) of 1,500 gpu 0",
    "data:pi0/_diag": "_diag_fp32 / _diag_replan10 / _diag_replan50: 251 of 251 gpu 0",
    "data:pi0/_validate": "22 of 22 gpu 0",
    "jt:J1": "audit_P: 57 trainings + sanity cell gpu 0",
    "jt:J2": "audit_CV/runs: 336 of 624 gpu 0",
    "jt:J3": "table1_train_gpu_seed*: 28 of 28 device unknown",
    "jt:J4": "expB: embedding device unknown -> all 90 trainings",
    "jt:J5": "audit_HS/runs: 137 of 252 gpu 0 / unknown",
    "jt:J6": "runlevel/runs: 498 of 793 gpu 0",
    "gpu:J7": "own/audit/runs: 478 of 764 gpu 0; all retrained (training data change)",
    "gpu:J8": "pi0_diag/official: LeRobot evaluation on gpu 0",
}
CLEAN = {   # inputs with no GPU-0 ancestry
    "data:smolvla/campaign5": "1,500 episodes, all gpu 1",
    "data:smolvla/campaign7": "1,500 episodes, all gpu 1",
    "data:smolvla/campaign8": "367 of 1,000 so far, all gpu 1 (paused)",
    "data:smolvla/_validate_replan": "r5 20 / r10 6 episodes, all gpu 1",
    "data:smolvla/_validate_perturb_rep": "22 episodes, all gpu 1",
    "data:pi05/_validate": "22 episodes, all gpu 1",
    "ext:released": "ActProbe / SAFE released data (other machines), CPU fold files",
    "ext:sibling": "sibling run's rollouts on server-C (experiment B dataset)",
    "res:safe_own": "CPU only (SAFE_DEVICE=cpu) on SAFE's released rollouts",
    "res:inventory": "counts of the released data (CPU)",
    "res:baselines": "training-free Table-1 baselines on released partitions (CPU)",
    "res:table1_cpu": "CPU repo-exact Table-1 runs (table1_train_cpuseed0, _official, _seed0check, _seed1, _seed2, table1_eval_*)",
    "res:aborted_cpu_20way": "aborted CPU run, read only by audit_sanity",
    "res:repo_inventory.md": "inventory of the ActProbe repository",
}

# ---------------------------------------------------------------------------------------------- the steps
# stage, id, name, env (analysis|rollout|gpu|none), command, reads, writes, cost, evidence/notes
S = []


def step(stage, sid, name, env, cmd, reads, writes, cost, note=""):
    S.append(dict(stage=stage, id=sid, name=name, env=env, cmd=cmd, reads=reads, writes=writes, cost=cost, note=note))


# ---- S-A released-data audit (after J1-J6)
step("S-A", "A01", "audit_P analysis (round-1 audit)", "analysis",
     f"{PY} scripts/audit_metrics.py && {PY} scripts/audit_bootstrap.py && {PY} scripts/audit_sanity.py",
     ["jt:J1", "jt:J3", "res:aborted_cpu_20way"], ["res:audit_P"], "<= 5 min CPU (mtimes 01:22-01:26 on 11-18)",
     "audit_metrics/bootstrap take no arguments; audit_sanity reads table1_train_gpu_seed0 (J3)")
step("S-A", "A02", "Table-1 reproduction table", "analysis", f"{PY} scripts/make_table1.py",
     ["jt:J3", "res:table1_cpu", "res:baselines", "res:repo_inventory.md"],
     ["res:table1_repro.md", "res:table1_repro.json", "res:table1_repro_table.md"], "seconds",
     "GPU-port column from J3; CPU columns unchanged")
step("S-A", "A03", "cross-validated audit C (metrics, bootstrap, alarms, summary)", "analysis",
     f"{PY} scripts/cv_metrics.py --workers $W && {PY} scripts/cv_bootstrap.py --n-boot 2000 --workers $W && "
     f"{PY} scripts/cv_alarms.py && {PY} scripts/cv_summary.py",
     ["jt:J2"], ["res:audit_CV"], "2 min CPU (57 + 32 + 21 + 1 s, logs/audit_CV/*.log)",
     "baselines/ and folds/ are CPU inputs linked from the valid tree")
step("S-A", "A04", "hidden-state probes D (metrics, bootstrap, summary)", "analysis",
     f"{PY} scripts/hs_metrics.py && {PY} scripts/hs_bootstrap.py --n-boot 2000 && {PY} scripts/hs_summary.py",
     ["jt:J5", "res:audit_CV"], ["res:audit_HS"], "<= 3 min CPU", "hs_metrics reads audit_CV/metrics_summary.csv")
step("S-A", "A05", "experiment B (instruction variants) scores", "analysis",
     f"{PY} scripts/expB_raw_scores.py && {PY} scripts/expB_probe_scores.py && {PY} scripts/expB_descriptives.py",
     ["jt:J4", "ext:sibling"], ["res:expB"], "11 min CPU (168 s + 475 s)",
     "needs the re-run embedding linked into valid/J4 (instr_emb.pkl, embedding_validation.json are not in the tree yet)")
step("S-A", "A06", "accounting model, hard-third alarms, prior sample size", "analysis",
     f"{PY} scripts/acct_model.py && {PY} scripts/alarm_thirds.py && {PY} scripts/prior_n.py",
     ["res:audit_CV", "res:audit_HS"], ["res:accounting"], "seconds")
step("S-A", "A07", "run-level evidence models E (derive, metrics, bootstrap, alarms, summary, attribution, acct)",
     "analysis",
     "for B in groot_robocasa openvla_libero pi05_robocasa pi0_libero pi05_robocasa_multistage; do "
     f"{PY} scripts/rl_derive.py --benchmark $B || exit 1; done && {PY} scripts/rl_metrics.py --workers $W && "
     f"{PY} scripts/rl_bootstrap.py --workers $W && {PY} scripts/rl_alarms.py --workers $W && "
     f"{PY} scripts/rl_summary.py && {PY} scripts/rl_featattr.py && {PY} scripts/rl_acct.py && "
     # [exp-G0C] rl_summary.py adds its feature-attribution / Q7 sections only when feature_attribution.csv / acct_q7.csv
     # exist; the original summary was regenerated after them (first real A07: section missing) -> summary once more
     f"{PY} scripts/rl_summary.py",
     ["jt:J6", "res:audit_CV", "res:accounting"], ["res:runlevel", "res:accounting"],
     "8 min CPU (logs/runlevel/pipeline.log 10:12-10:20, 5 workers)", "the trainings themselves are J6 (re-run by G0J)")
step("S-A", "A08", "decision value on released data (Tables D, D2, D3, hidden-state paragraph)", "analysis",
     f"{PY} scripts/opv_analysis.py --root results/audit_CV --out results/opvalue --dets full feat_only stac_cumsum "
     f"--gate-dets stac_cumsum feat_only --or-dets stac_cumsum feat_only && {PY} scripts/opv_plot.py --out results/opvalue && "
     # [exp-G0C] the v1 outputs were kept as *_v1.* (copied by hand on 11-18 06:34, before v2 overwrote them; summary.md
     # points to summary_v1.md): the same copies here, so that they exist and are compared with the snapshot
     "(cd results/opvalue && for f in fallback frontier selected; do cp -p $f.csv ${f}_v1.csv; done && "
     "cp -p sanity.json sanity_v1.json && cp -p summary.md summary_v1.md && cp -p fig/frontier_all.pdf fig/frontier_all_v1.pdf && "
     "cp -p fig/frontier_all.png fig/frontier_all_v1.png) && "
     f"{PY} scripts/opv_analysis2.py --root results/audit_CV --out results/opvalue && "
     f"{PY} scripts/opv_plot2.py --out results/opvalue && {PY} scripts/opv_extra.py --part unseen && "
     f"{PY} scripts/opv_extra.py --part hs && {PY} scripts/opv_unseen2.py --procs 3",
     ["res:audit_CV", "res:audit_HS"], ["res:opvalue"], "6 min CPU (logs/opvalue/*.log)",
     "commands from the scripts' usage lines (the original flags were not logged): the comparison against the "
     "snapshot must show zero differences on the GPU-1 part, otherwise a flag differs. [exp-G0C] res:runlevel removed "
     "from the reads: no opv_* script opens results/runlevel (all read --root results/audit_CV and results/audit_HS); "
     "run with runlevel hidden from the overlay (J6 incomplete), so a read would have failed")
step("S-A", "A09", "review tables T1, T3-T8 (released data)", "analysis",
     f"{PY} scripts/review_tables_boot_official.py && " + " && ".join(f"{PY} scripts/review_tables_t{k}.py" for k in (1, 3, 4, 5, 6, 7, 8)),
     ["res:audit_CV", "res:audit_HS", "res:opvalue", "res:accounting", "res:table1_repro_table.md", "res:safe_own",
      "res:inventory"], ["res:review_tables"], "~5 min CPU (bootstrap of T1)", "T2 and the summary need S-C (opvalue_own, rep_decision)")

# ---- S-B LIBERO-10 replicates (campaign-1 LIBERO-10 keys + campaign 2)
OWNBASE = [
    ("rollout", f"{PY} scripts/own_build_dataset.py --workers $W"),
    ("rollout", f"{PY} scripts/own_label_failures.py --workers $W --version 1"),   # own_pipeline.sh calls it without
    ("rollout", f"{PY} scripts/own_descriptives.py"),                              # --version; the default is 3 now
    ("rollout", f"{PY} scripts/own_label_failures.py --workers $W --version 3"),
    ("rollout", f"{PY} scripts/own_label_failures.py --workers $W --version 2"),
    ("analysis", f"{PY} scripts/owntypes_features.py --workers $W"),
    ("analysis", f"{PY} scripts/owntypes_labelchecks.py"),
    ("analysis", f"{PY} scripts/owntypes_analysis.py"),
    ("analysis", f"{PY} scripts/owntypes_twins.py"),
]
OWNAUDIT_DATA = [
    ("rollout", f"{PY} scripts/own_build_dataset.py --out results/own/audit/dataset --workers $W"),
    ("rollout", f"{PY} scripts/ownaudit_extra.py --workers $W"),
    ("analysis", f"{PY} scripts/ownaudit_dataset.py"),
    ("analysis", "HF_HUB_OFFLINE=1 " + f"{PY} scripts/ownaudit_embed.py"),
    ("analysis", f"{PY} scripts/ownaudit_folds.py"),
    ("analysis", "for s in $(python -c \"import json;print(' '.join(json.load(open('results/own/audit/folds/settings.json'))['settings']))\"); "
                 f"do {PY} scripts/ownaudit_baselines.py --setting $s > logs/ownaudit_baselines_$s.log 2>&1 && "
                 "grep -q BASELINES_DONE logs/ownaudit_baselines_$s.log || exit 1; done"),
    ("analysis", f"{PY} scripts/ownaudit_twins.py --n-boot 2000 --workers $W"),
    ("analysis", f"{PY} scripts/ownaudit_repeat.py"),
]
for k, (env, c) in enumerate(OWNBASE):
    step("S-B", f"B0{k + 1}" if k < 9 else f"B{k + 1}", "own labels / failure types (campaign 1; L10 part final in S-B)", env, c,
         ["data:smolvla/campaign1[L10]"], ["res:own"], "4 min CPU in total (owntypes_pipeline 3m51s; own_pipeline 13 s at 346 eps)",
         "own_pipeline.sh / owntypes_pipeline.sh without their contact-sheet steps (EGL); per-task statistics, so the "
         "LIBERO-10 rows are final once the LIBERO-10 keys are complete; re-run on all of campaign 1 in S-C1")
for k, (env, c) in enumerate(OWNAUDIT_DATA):
    if "ownaudit_embed" in c:
        continue        # the instruction embedding is used only by the probes (S-C2); in S-C1 it needs J4's re-run
    step("S-B", f"B1{k}", "own audit dataset, deterministic detectors, twins, repeatability", env, c,
         ["data:smolvla/campaign1[L10]", "res:own"], ["res:own"],
         "~5 min CPU (pipeline A0-A3 79 s; twins ~2 min; repeat 53 s)",
         "ownaudit_pipeline.sh CPU part (baselines one setting at a time instead of 5 in parallel: <= 4 processes); "
         "ownaudit_embed asserts the pooling chosen in results/expB/embedding_validation.json (J4 re-run, valid/J4) "
         "and its embedding is used only by the probes (S-C2)")
step("S-B", "B20", "replicates of LIBERO-10 scenes (A1-A6)", "none", "bash scripts/rep_pipeline.sh",
     ["data:smolvla/campaign1[L10]", "data:smolvla/campaign2", "res:own", "res:opvalue_own"], ["res:rep"],
     "55 s CPU (logs/rep/rep_pipeline_20261118-165834.log)",
     "rep_analysis A6 quotes results/opvalue_own/summary.md (S-C2): fails without it -> re-run in S-C2")
# ---- S-C1 all of campaign 1 (CPU part) + contact sheets; then GPU retraining J7
for k, (env, c) in enumerate(OWNBASE + OWNAUDIT_DATA):
    step("S-C1", f"C{k + 1:02d}", "own base + own audit data on ALL of campaign 1", env, c,
         ["data:smolvla/campaign1"] + (["jt:J4"] if "ownaudit_embed" in c else []), ["res:own"], "~10 min CPU in total", "same steps as S-B on the complete set")
step("S-C1", "C20", "contact sheets (EGL rendering, GPU 1)", "render",
     f"{PY} scripts/own_contact_sheets.py --per_type 3 && "
     f"{PY} scripts/owntypes_contact_sheets.py --version 3 --moved --per 2 --max 40 && "
     f"{PY} scripts/owntypes_contact_sheets.py --version 3 --stratified --per 4 --n_other 6 --max 400",
     ["data:smolvla/campaign1", "res:own"], ["res:own"], "~2 min + 82 s, EGL on GPU 1 (images only, no numbers)",
     "renders: needs MUJOCO_EGL_DEVICE_ID=1 and the GPU-1 guard; skipped in dry runs")
step("S-C1", "C21", "J7: probes on own rollouts retrained on campaign1_valid (GPU 1)", "gpu",
     "bash scripts/g0b_own_probes.sh --out-root results",
     ["res:own", "jt:J4"], ["res:own"], "original: 4.1 h wall (14,664 s) on two GPUs with 3-6 slots each; 150 real "
     "trainings (90 ActProbe, 60 SAFE; the other 600 queue entries were trimmed settings that exit at once). GPU-seconds "
     "in logs/own_audit/launch.log: ActProbe ~68,000 s (101 entries incl. retries, mean 678 s), SAFE ~87,000 s (59, "
     "mean 1,476 s) -> ~155,000 GPU-s / 4 slots = ~11 h if the per-job times hold on a GPU 1 shared with the rollouts "
     "(estimate 9-14 h)",
     "launcher prepared, not started; writes results/own/audit/runs")
step("S-C1", "C22", "scene-difficulty predictors (pre)", "none", "PRE_SKIP_REP=1 bash scripts/pre_pipeline.sh",
     ["res:rep", "res:own", "data:smolvla/campaign1", "res:opvalue_own"], ["res:pre"], "23 min CPU, 4 workers (logs/pre/pre_pipeline_20261118-164034.log)",
     "pre_features.py uses ALL of campaign 1 (setting c1: the other three suites, seeds 0/1, and their twin table) -> S-C1, not S-B (dry run 4); pre_summary quotes opvalue_own when present (S-C2) -> re-run in C36")
step("S-C1", "C23", "learning curve of the predictors (pre_curve)", "analysis",
     "mkdir -p results/pre_curve/preds && rm -f results/pre_curve/preds/R*_f*.npz results/pre_curve/preds/R*_f*.json && "
     f"{PY} scripts/pre_curve.py fit --workers $W --draws 3 && {PY} scripts/pre_curve.py eval",
     ["res:pre", "res:rep"], ["res:pre_curve"],
     "7 min CPU, 4 workers", "= scripts/pre_curve.sh without its last step fig_pre_curve.py, which reads perturb + "
     "review_controls (S-D) and writes paper/figures -> S-G. CAUTION: pre_curve.py fit hangs (Pool initializer "
     "restarted for ever) instead of failing when results/pre is missing; the master's step timeout ends it")

# ---- S-C2 after J7
step("S-C2", "C30", "own audit metrics / bootstrap / alarms / repeatability / summaries (Table F1)", "analysis",
     f"{PY} scripts/ownaudit_metrics.py --workers $W && {PY} scripts/ownaudit_bootstrap.py --n-boot 2000 --workers $W && "
     f"{PY} scripts/ownaudit_alarms.py && {PY} scripts/ownaudit_repeat.py && {PY} scripts/ownaudit_summary.py && "
     f"{PY} scripts/ownaudit_summary.py --training-free && touch results/own/audit/MILESTONE_final",
     ["res:own", "gpu:J7", "res:audit_CV"], ["res:own"], "5 min CPU (analysis_rerun.log A4-A6 4m44s)",
     "ownaudit_summary reads audit_CV/summary.md (S-A)")
step("S-C2", "C30t", "twin-pair analysis with the retrained probes (Table F twin rows, Q13)", "analysis",
     f"{PY} scripts/ownaudit_twins.py --n-boot 2000 --workers $W",
     ["res:own", "gpu:J7"], ["res:own"], "~2 min CPU",
     "[exp-G0C] added: ownaudit_twins ran in S-C1 (C16) BEFORE J7, so results/own/twins.* hold only the deterministic "
     "detectors of the five real settings (no full / feat_only / lang_only / SAFE rows, no all40@<suite> virtual "
     "settings, which ownaudit_metrics builds in C30); the original ran it at 13:48 on 11-18 after the probes. Must "
     "follow C30; twin_pairs.csv is rewritten (deterministic, checked against the S-C1 file)")
step("S-C2", "C31", "failure-type probes, event-conditioned analysis", "analysis",
     f"{PY} scripts/owntypes_probes.py --workers $W && {PY} scripts/own_event_conditioned.py",
     ["res:own", "gpu:J7"], ["res:own"], "42 s + ~2 min CPU")
step("S-C2", "C32", "decision value on own rollouts (Table D4) and by failure type", "analysis",
     f"{PY} scripts/opv_own.py --procs 4 && {PY} scripts/opv_own_plot.py && {PY} scripts/opv_own_types.py",
     ["res:own", "gpu:J7", "res:opvalue"], ["res:opvalue_own"], "~5 min CPU", "reads results/opvalue/summary.md (S-A)")
step("S-C2", "C33", "probes on replicates (Table F4)", "none", "bash scripts/rep_probes.sh",
     ["res:own", "gpu:J7", "res:rep"], ["res:rep_probes"], "~15 min CPU (tf32 emulation check ~11 min)")
step("S-C2", "C34", "replicate decision (history gate, A6/Table D5)", "none", "bash scripts/rep_decision.sh",
     ["res:rep", "res:rep_probes", "res:opvalue_own", "res:own"], ["res:rep_decision"], "29 s CPU")
step("S-C2", "C35", "success-tube reference", "none", "bash scripts/rep_tube.sh",
     ["res:rep", "res:rep_decision"], ["res:rep_tube"], "51 s CPU")
step("S-C2", "C36", "re-run rep_analysis and pre_summary with opvalue_own present", "analysis",
     f"{PY} scripts/rep_analysis.py && {PY} scripts/pre_summary.py",
     ["res:rep", "res:pre", "res:opvalue_own"], ["res:rep", "res:pre"], "1 min CPU")
step("S-C2", "C37", "review tables T2 + summary", "analysis",
     f"{PY} scripts/review_tables_t2.py && {PY} scripts/review_tables_summary.py",
     ["res:review_tables", "res:opvalue_own", "res:rep_decision", "res:audit_CV", "res:audit_HS", "res:opvalue", "res:safe_own"],
     ["res:review_tables"], "seconds")
step("S-C2", "C38", "SmolVLA rows of the π0 level table, π0 rows pending (results/rep_pi0 pending build)", "analysis",
     f"{PY} scripts/g0b_rep_pi0_pending.py --n-boot 2000",
     ["res:rep"], ["res:rep_pi0"], "~20 s CPU",
     "SmolVLA rows = rep_pi0_analysis.section_P3 on results/rep alone (bit-identical to the full build, proof "
     "results/gpu0_rerun/pending_proof.md); π0 rows written as 'pi0: NOT YET RE-RUN' (value NaN); PI0_PENDING.txt")
step("S-C2", "C39", "scene decomposition of SmolVLA (Table F7, A10 / B1) with π0 pending", "none",
     "G0B_PI0_PENDING=1 bash scripts/rep_decomp.sh",
     ["res:rep", "res:pre", "res:rep_probes", "res:audit_CV", "res:rep_pi0"], ["res:rep_decomp"], "75 s CPU",
     "rep_decomp.py in π0-pending mode (minimal guarded edit): SmolVLA tables unchanged, decomp_pi0*.csv = one "
     "pending row, summary says pending; re-run with π0 in S-F")
step("S-C3", "C40", "SAFE-MLP sweep on own rollouts (rep_probes_sweep; CPU trainings)", "none",
     "bash scripts/rep_probes_sweep.sh prep && "
     # [exp-G0C] jobs_sweep.json is written by `rep_probes_sweep_queue.py make-sweep`, which the step list never ran
     # (the stage would have stopped at once on a missing file in a fresh results/rep_probes_sweep)
     "nice -n 15 python -B scripts/rep_probes_sweep_queue.py make-sweep && "
     "nice -n 15 python -B scripts/rep_probes_sweep_queue.py run results/rep_probes_sweep/jobs_sweep.json --workers 6 && "
     "bash scripts/rep_probes_sweep.sh select && "
     "nice -n 15 python -B scripts/rep_probes_sweep_queue.py run results/rep_probes_sweep/jobs_test.json --workers 6 && "
     "bash scripts/rep_probes_sweep.sh final",
     ["res:own", "res:rep", "res:rep_probes", "res:safe_own"], ["res:rep_probes_sweep"],
     "6 workers (= rep_probes_sweep.sh with --workers 6 instead of 8, same steps): sweep 60 jobs x mean 3,174 s = "
     "~190,000 CPU-s -> ~8.8 h, test 20 jobs ~1.7 h x 8/6 = ~2.3 h, prep/select/final < 1 min: ~11 h; up to ~16 h if "
     "the slow (float32-denormal) jobs of the original recur (7 jobs were killed after 4.8 h and re-queued)",
     "Paper B Table F4 sweep row only; needs 6 CPU processes (G0B_STEP_TIMEOUT must be raised above 12 h: "
     "G0B_STEP_TIMEOUT=86400). Not started")

# ---- S-D campaign 4 and comparisons with campaigns 5, 7, 8
step("S-D", "D01", "campaign-2 ranges for the finite checks", "analysis",
     # [exp-G0E] + t7_c2_pct.py: adds the amended (f) bounds, key "pct", read by t7_finite.episode_check (the snapshot's
     # c2_ranges.json has it; without it D07 stops with KeyError 'pct', dry run 2026-11-21 05:27)
     f"{PY} scripts/t7_c2_ranges.py && {PY} scripts/t7_c2_pct.py",
     ["data:smolvla/campaign2"], ["res:sensor"], "seconds", "read by t7_finite (imported by sensor / perturb_rep); t7_c2_pct.py uses Pool(6)")
step("S-D", "D02", "scene sensitivity (displacement, Table F6)", "none", "bash scripts/perturb_pipeline.sh",
     ["data:smolvla/campaign4", "data:smolvla/campaign1[L10]", "res:rep"],
     ["res:perturb"], "17 s CPU (7.4 GB RSS; 12 s / 3.4 GB in the dry run)",
     "results/perturb/validation.md (cited by Paper B §9) is NOT written here but by scripts/perturb_validate.py from "
     "data/smolvla_nominal/_validate_perturb (19 of 19 GPU 0): it needs the R7 re-run and is not in the step list yet")
step("S-D", "D03", "review controls C1-C8", "analysis",
     f"{PY} scripts/review_controls_settle_extract.py --workers 3 && {PY} scripts/review_controls_gate.py && "
     f"{PY} scripts/review_controls_decision.py && {PY} scripts/review_controls_tables.py && "
     f"{PY} scripts/review_controls_settle.py && {PY} scripts/review_controls_diverge.py --workers 3 && "
     f"{PY} scripts/review_controls_summary.py",
     ["data:smolvla/campaign1", "data:smolvla/campaign4", "res:rep", "res:perturb", "res:pre", "res:pre_curve",
      "res:rep_decision"], ["res:review_controls"], "~10 min CPU", "fragments in scratch/v3 (overlay scratch)")
step("S-D", "D04", "re-planning every 5 steps (campaign 5 vs 1/2)", "none", "bash scripts/replan_pipeline.sh",
     ["data:smolvla/campaign5", "res:rep", "res:rep_pi0"], ["res:replan"], "38 s CPU",
     "asserts its reference rows against results/rep_pi0 P3 SmolVLA rows: the pending build of S-C2 (C38) provides "
     "them (identical to a full build); nothing of π0 is read. Final for SmolVLA; re-run in S-F only to refresh the reference")
step("S-D", "D05", "image noise (campaign 7 vs 1/2)", "none", "bash scripts/sensor_pipeline.sh",
     ["data:smolvla/campaign7", "res:rep", "res:perturb", "res:rep_pi0", "res:sensor"], ["res:sensor"], "30 s CPU",
     "reads only the SmolVLA rows of the rep_pi0 P3 table (pending build of S-C2), as D04")
step("S-D", "D06", "displaced-scene replicates (campaign 8 vs 4)", "none", "bash scripts/perturb_rep_pipeline.sh",
     ["data:smolvla/campaign4", "data:smolvla/campaign8", "res:rep", "res:perturb", "res:sensor"], ["res:perturb_rep"],
     "40 s CPU", "campaign 8 paused at 367 of 1,000")

step("S-D", "D07", "validation checks of the displacement hook and of the sensor / replan / displaced-replicate "
     "campaigns", "rollout",
     f"{PY} scripts/perturb_validate.py && {PY} scripts/sensor_validate.py && {PY} scripts/perturb_rep_validate.py && "
     f"{PY} scripts/replan_validate.py && {PY} scripts/t7_validation_md.py",
     ["data:smolvla/_validate_perturb", "data:smolvla/_validate_sensor", "data:smolvla/campaign1",
      "data:smolvla/campaign2", "data:smolvla/campaign4", "data:pi05/campaign6"],
     ["res:perturb_rep", "res:replan", "res:sensor", "data:checks"], "~2 min CPU",
     "checks.json are written next to the validation sets (inside the overlay's data view, not into data/); "
     "results/perturb/validation.md was hand-written on 11-18 from _validate_perturb/checks.json (no script writes it) "
     "-> to be rewritten by hand from the new checks.json. Needs the R7 re-runs (_validate_perturb/*_gpu1) complete")

# ---- S-E π0.5
step("S-E", "E01", "π0.5 replicates (three seeds, Table F5)", "none",
     "G0B_PI0_PENDING=1 bash scripts/rep_pi05_pipeline.sh --seeds 0,1,2",
     ["data:pi05/campaign6", "res:rep", "res:own", "res:rep_pi0"], ["res:rep_pi05_s012", "res:rep_decomp"],
     "49 s CPU", "overlay maps data/pi05_nominal/campaign6 -> campaign6_valid (equivalent to --campaign campaign6_valid); "
     "π0-pending mode (minimal guarded edit of rep_pi05_analysis.py): π0.5 sections and SmolVLA x π0.5 (P2) final, P3 "
     "π0 row and P4 (π0 x π0.5) written as 'pi0: NOT YET RE-RUN'; re-run in S-F")
step("S-E", "E02", "π0.5 default build (results/rep_pi05 = copy of the three-seed build)", "none",
     "G0B_PI0_PENDING=1 bash scripts/rep_pi05_pipeline.sh --seeds 0,1,2 --out results/rep_pi05",
     ["data:pi05/campaign6", "res:rep", "res:own", "res:rep_pi0"], ["res:rep_pi05"], "49 s CPU",
     "results/rep_pi05 was the three-seed build (campaign 9 postponed); π0-pending mode as E01")

# ---- S-F π0 + cross-policy
step("S-F", "F01", "π0 replicates and the SmolVLA / π0 level table (P1-P3): fills the pending π0 rows", "none",
     "rm -f results/rep_pi0/PI0_PENDING.txt && bash scripts/rep_pi0_pipeline.sh",
     ["data:pi0/campaign3b", "data:pi0/_validate", "res:rep", "res:own"], ["res:rep_pi0"], "35 s CPU (real run 82 s, 1 worker)",
     "[exp-G0F] real S-F 2026-11-21: run 1 (4 workers, 13:55) failed in rep_pi0_labels.py: two parallel replay jobs of "
     "one task rewrite the task's _static/<task>.json through the same fixed '<file>.tmp' name (rep_labels.py jobs of 40 "
     "+ own_label_failures.replay_task + common.atomic_write_text) -> FileNotFoundError on os.replace -> assert, rc 1 "
     "(no wrong number possible: the step aborts). Aborted caches moved to scratch/g0f/aborted_F01_labels/; run 2 with "
     "G0B_WORKERS=1 (13:59-14:04) F01/F02/F03 rc 0. Run S-F with G0B_WORKERS=1 until the temp name is made unique")
step("S-F", "F02", "π0 diagnosis tables", "analysis",
     f"mkdir -p results/pi0_diag && ln -sfn {RUN}/results/gpu0_rerun/pi0_official_gpu1 results/pi0_diag/official && "
     f"{PY} scripts/pi0_diag_analyze.py",  # [exp-G0F] E2b: LeRobot GPU-1 re-run visible as results/pi0_diag/official
     ["data:pi0/_diag", "gpu:J8"], ["res:pi0_diag"], "seconds", "LeRobot's own evaluation re-run by G0P (pi0_official_gpu1); [exp-G0F] E2 (2026-11-21): the link "
     "results/pi0_diag/official -> pi0_official_gpu1 is made by the command (the real stage re-creates results/pi0_diag "
     "empty) and pi0_diag_analyze.py skips the hidden campaign3b_rerun_b1")
step("S-F", "F03", "re-run of the cross-policy parts: π0.5, scene decomposition, replan / sensor / perturb_rep", "none",
     "rm -f results/rep_pi05/campaign_P4_status.csv results/rep_pi05_s012/campaign_P4_status.csv && "  # [exp-G0F] E3: stale pending file
     "bash scripts/rep_pi05_pipeline.sh --seeds 0,1,2 && bash scripts/rep_pi05_pipeline.sh --seeds 0,1,2 --out results/rep_pi05 && "
     "bash scripts/rep_decomp.sh && bash scripts/replan_pipeline.sh && bash scripts/sensor_pipeline.sh && "
     "bash scripts/perturb_rep_pipeline.sh",
     ["res:rep_pi0", "res:rep", "res:pre", "res:rep_probes", "res:audit_CV", "data:pi05/campaign6",
      "data:smolvla/campaign5", "data:smolvla/campaign7", "data:smolvla/campaign8", "res:perturb"],
     ["res:rep_pi05_s012", "res:rep_pi05", "res:rep_decomp", "res:replan", "res:sensor", "res:perturb_rep"],
     "~5 min CPU (rep_decomp 75 s)", "flag off: replaces every pending π0 row / section of S-C2, S-D and S-E; the "
     "SmolVLA rows do not change (pending_proof); [exp-G0F] E3 (2026-11-21): the stale campaign_P4_status.csv of S-E is "
     "removed first. Real run 213 s; every non-π0 file byte-identical to its state before S-F")
# ---- S-G figures
FIGS = sorted(p.name for p in (RUN / "scripts").glob("fig_*.py") if p.name != "fig_common.py")
step("S-G", "G01", "all figures of both papers", "analysis",
     " && ".join(f"{PY} scripts/{f}" for f in FIGS),
     ["res:audit_CV", "res:accounting", "res:runlevel", "res:own", "res:opvalue", "res:opvalue_own", "res:rep",
      "res:rep_decomp", "res:rep_decision", "res:review_controls", "res:perturb", "res:pre", "res:pre_curve",
      "res:rep_pi0", "res:rep_pi05", "res:replan"], ["paper:figures"], "< 2 min CPU (1-3 s per figure)",
     "writes paper/figures/*.pdf|png and paper/figures/data/*_values.csv")


CITED = {   # result directory -> sections / tables of the drafts that cite it (scan of paper/A, paper/B draft.md, 00:30)
    "table1_repro.md": "A §4 reproduction table",
    "review_tables": "A §4 (T4, T5), §5.1 (T6), §5.2 Table B1 (T1), §5.3 (T7), §8.1 (T3)",
    "audit_CV": "A §5 Tables A, B, B2; §5.3 alarms",
    "accounting": "A §5.1 (prior_sample_size.md), §5.4 accounting table",
    "audit_HS": "A §6 Table C",
    "safe_own": "A §6.1 Table C2",
    "own": "A §7.2 Tables F0, F1; B §5 Table F2, §6 Table F, §7 failure types / Table E / Figs B5-B7",
    "rep": "A §7.3 Table F7; B §5 Table F2, §6 Table F, §13",
    "rep_probes": "A §7.3 Table F7; B §6 Table F4",
    "rep_decomp": "A §7.3 Table F7, Fig A8; B §6 Table F7, Fig B2",
    "opvalue": "A §8.1 Tables D, D2, D3, hidden-state paragraph, Fig A9",
    "opvalue_own": "A §8.1 Table D4; B §11 (summary_types.md)",
    "runlevel": "A §8.2 Tables G, H",
    "review_controls": "B §5 (C4, C5, C8), §6 (C1), §8 (C7), §9 (C6), §11 Table D5",
    "rep_probes_sweep": "B §6 Table F4 sweep row",
    "rep_tube": "B §6",
    "pre": "B §8 Table F3",
    "pre_curve": "B §8 Fig B8",
    "perturb": "B §9 Table F6",
    "sensor": "B §9",
    "rep_pi0": "B §10 Table F5, Fig B10",
    "rep_pi05": "B §10 Table F5, Fig B10",
    "replan": "B §10 Table F5",
    "gpu_check": "B §10 (note on the π0.5 data)",
    "rep_decision": "B §11 Table D5",
    "(not cited)": "aborted_cpu_20way, baselines, expB, inventory, perturb_rep, pi0_diag, rep_pi05_s012, table1_train_*/table1_eval_*, table1_repro.json, table1_repro_table.md, repo_inventory.md",
}
LEAD_CHECKS = ["lead_check_twins.py (A §7.1, §7.2; B §4, §5)", "lead_check_runlevel_own.py (A §7.2)",
               "lead_check_runlevel.py (A §8.2)", "lead_check_unseen_within.py (A §8.1 Table D3)",
               "lead_check_reps.py (B §5)", "lead_check_pre.py (B §8)", "lead_check_perturb.py (B §9)",
               "lead_check_pi0.py, lead_check_replan.py, lead_check_gpu.py (B §10)", "alarm_thirds.py (A Table B3; step A06)"]

DRY_FINDINGS = [   # what the dry runs into scratch/g0b/out/ showed (2026-11-20 00:38-02:30), see the report of [exp-G0B]
    "own_pipeline.sh calls own_label_failures.py without --version, but its default is 3 since [exp-Ft]: labels_v1 "
    "(read by owntypes_labelchecks and own_descriptives) is never rebuilt by the pipeline as it stands -> step B02/C02 "
    "passes --version 1 explicitly.",
    "Every Python process of the rollout env tried to write numba's cache into env_rollout/site-packages (robosuite "
    "jit functions with cache=True); the overlay sets NUMBA_CACHE_DIR=cache/g0b_numba and PYTHONDONTWRITEBYTECODE=1.",
    "ownaudit_embed.py asserts the pooling chosen in results/expB/embedding_validation.json, an output of the J4 "
    "embedding (device unknown) -> the step waits for the J4 re-run (moved from S-B to S-C1; S-B does not need it).",
    "rep_analysis.py (B20) needs every LIBERO-10 init of campaign 1 seeds 0 and 1 (asserts 50 inits per task) and "
    "quoted results/opvalue_own/summary.md unconditionally (S-C2) -> one-line edit: section omitted when the file is "
    "missing; rep_analysis re-run in S-C2 (C36).",
    "pre_curve.sh ends with fig_pre_curve.py, which reads perturb + review_controls (S-D) and writes paper/figures -> "
    "B22 runs fit + eval only; the figure is in S-G. pre_curve.py fit HANGS (Pool initializer restarted for ever) "
    "instead of failing when results/pre is missing -> every step runs under a timeout.",
    "replan / sensor / perturb_rep assert a reference row against results/rep_pi0 (P3 SmolVLA row), which rep_pi0 "
    "computes together with π0 campaign 3b -> D04-D06 cannot finish before S-F unless rep_pi0_analysis gets a "
    "SmolVLA-only mode (decision for the lead).",
    "rep_pi05 / rep_pi0 datasets read results/own/twin_pairs.csv and task_stats_v3.json (S-B outputs).",
    "pre_features.py (pre, Table F3) uses ALL of campaign 1 (setting c1 = the other three suites) -> pre and pre_curve "
    "moved from S-B to S-C1 (C22, C23). In dry run 5 pre_features passed on the seed-0/1-complete scenes, pre_models "
    "stops (asserts 50 inits per task), pre_curve fit ran and its eval stops without pre/main/metrics.csv: both need "
    "the complete campaign 1.",
    "rep_pi05_analysis.py (π0.5 Table F5) reads results/rep_pi0/episodes.csv for its cross-policy sections: the π0.5 "
    "dataset and labels ran on the partial campaign6_valid (597 keys, all checks passed), the analysis stops without "
    "rep_pi0 -> S-E cannot finish before S-F (π0, ~2026-11-22) unless rep_pi05_analysis gets a mode without π0 "
    "(decision for the lead).",
    "perturb_pipeline (D02) ran on the partial campaign4_valid (1,248 of 2,500; the 0 mm level is all GPU 0); "
    "review_controls (D03) asserts 500 episodes at 0 mm and stops on partial data, as it should.",
    "ownaudit_train.py leaves its O_EXCL .lock behind when it crashes; a retry then exits 0 without a result ('locked "
    "by another process, skip') -> the J7 queue removes stale locks of pending jobs and counts rc 0 without result as a failure.",
    "ownaudit_hs_train.py (SAFE probes) cannot run on CPU (int(CUDA_VISIBLE_DEVICES) with ''), so its path under the "
    "switch is untested until the first GPU-1 job; the ActProbe path ran on CPU (5 epochs) with the switch on.",
    "review_tables / review_controls keep fragments in scratch/v4 and scratch/v3: the real overlays share "
    "scratch/g0b/out/real_shared_scratch across stages (T2 + summary in S-C2 need S-A's fragments).",
    "J7 needs results/own/audit/train_settings.json (the 2026-11-18 trim to all40: 150 trainings instead of 750); "
    "g0b_own_probes.sh copies it from the snapshot (a configuration file, not a result).",
]

STAGES = {
    "S-A": "released-data audit; waits for the valid trees J1-J6 (results/gpu0_rerun/valid/J*/MISSING.txt empty)",
    "S-B": "SmolVLA LIBERO-10 replicates; waits for campaign1_valid LIBERO-10 keys + campaign2_valid complete",
    "S-C1": "all of campaign 1 (CPU) and the J7 retraining on GPU 1; waits for campaign1_valid complete",
    "S-C2": "everything reading the retrained probes, the SmolVLA rows of the π0 level table and the SmolVLA scene "
            "decomposition (π0 pending); waits for J7 (results/own/audit/runs complete) and S-A",
    "S-C3": "SAFE-MLP sweep on own rollouts (long CPU job); after S-C2",
    "S-D": "campaign 4 and the comparisons of campaigns 5, 7, 8 (SmolVLA rows final, π0 rows pending); waits for "
           "campaign4_valid complete and S-C2; D07 (validation checks) waits for the R7 validation re-runs",
    "S-E": "π0.5 (π0.5 rows and SmolVLA x π0.5 final, π0 parts pending); waits for campaign6_valid complete",
    "S-F": "π0: fills the pending π0 rows and re-runs what reads them; waits for campaign3b_valid + π0 diagnosis re-runs",
    "S-G": "figures; after all of the above",
}
ORDER = list(STAGES)


# ---------------------------------------------------------------------------------------------- taint + topo order
def taint():
    bad = {k: v for k, v in SOURCES.items()}
    why = {k: [k] for k in SOURCES}
    changed = True
    while changed:
        changed = False
        for s in S:
            src = [r for r in s["reads"] if r in bad]
            if src:
                for w in s["writes"]:
                    if w not in bad:
                        bad[w] = f"via {s['id']} ({', '.join(src)})"
                        why[w] = src
                        changed = True
    return bad


def topo():
    order, done = [], set()
    writers = {}
    for s in S:
        for w in s["writes"]:
            writers.setdefault(w, []).append(s["id"])
    ids = [s["id"] for s in S]
    pos = {i: k for k, i in enumerate(ids)}
    return sorted(ids, key=lambda i: (ORDER.index(next(s["stage"] for s in S if s["id"] == i)), pos[i]))


def write_map():
    bad = taint()
    rows = []
    for s in S:
        t = [r for r in s["reads"] if r in bad]
        rows.append(dict(stage=s["stage"], id=s["id"], name=s["name"], env=s["env"],
                         gpu_or_models=("GPU 1 (trainings)" if s["env"] == "gpu" else "EGL on GPU 1" if s["env"] == "render"
                                        else "trained probes (J7)" if "gpu:J7" in s["reads"] else "CPU"),
                         reads=";".join(s["reads"]), writes=";".join(s["writes"]), gpu0_inputs=";".join(t),
                         affected="yes" if t else "no", cost=s["cost"], command=s["cmd"], note=s["note"]))
    with open(OUT_CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    resdirs = sorted({x for s in S for x in s["writes"]})
    md = ["# Rebuild map after the GPU-0 re-run", "",
          f"[exp-G0B], generated by `python scripts/g0b_stages.py map` ({__import__('time').strftime('%Y-%m-%d %H:%M')}). "
          "One row per analysis step in `rebuild_map.csv` (stage, inputs, outputs, cost from the original logs, GPU / "
          "models, exact command as run by `scripts/g0b_rebuild.sh` inside an overlay root). Taint is propagated "
          "automatically from the GPU-0 sources below through every step's inputs.", "",
          "## GPU-0 sources", "", "| input | why |", "|---|---|"]
    md += [f"| `{k}` | {v} |" for k, v in SOURCES.items()]
    md += ["", "## Inputs with no GPU-0 ancestry", "", "| input | why |", "|---|---|"]
    md += [f"| `{k}` | {v} |" for k, v in CLEAN.items()]
    md += ["", "## Result directories and their GPU-0 ancestry", "", "| output | GPU-0 derived? | first reason | written by |", "|---|---|---|---|"]
    for d in resdirs:
        md.append(f"| `{d}` | {'**yes**' if d in bad else 'no'} | {bad.get(d, '')} | "
                  f"{', '.join(s['id'] for s in S if d in s['writes'])} |")
    md += ["", "## Stages (rebuild order; within a stage the steps run in the listed order)", ""]
    for st, desc in STAGES.items():
        md += [f"### {st}: {desc}", "", "| id | step | reads | writes | cost | note |", "|---|---|---|---|---|---|"]
        for s in S:
            if s["stage"] == st:
                md.append(f"| {s['id']} | {s['name']} | {', '.join(s['reads'])} | {', '.join(s['writes'])} | {s['cost']} | {s['note']} |")
        md.append("")
        md.append(f"Command: `bash scripts/g0b_rebuild.sh {st}` (dry: `bash scripts/g0b_rebuild.sh {st} --dry scratch/g0b/out/{st} --allow-partial`)")
        md.append("")
    md += ["## π0-pending mode (lead's decision 2026-11-20: the SmolVLA analyses do not wait for the π0 re-run)", "",
           "- `scripts/g0b_rep_pi0_pending.py` (S-C2, C38) writes results/rep_pi0/campaign_P3_level_table.csv with the "
           "SmolVLA rows computed by rep_pi0_analysis.section_P3 from results/rep alone and one row per π0 statistic "
           "marked `pi0: NOT YET RE-RUN on GPU 1 (GPU-0 episodes excluded); filled in stage S-F` (value NaN, n_pairs 0, "
           "column `status`), plus summary.md and PI0_PENDING.txt. No π0 file is opened.",
           "- `G0B_PI0_PENDING=1` switches rep_decomp.py (C39) and rep_pi05_analysis.py (E01, E02) to the same mode "
           "(minimal guarded edits; originals in scratch/g0b/orig/): every SmolVLA / π0.5 / SmolVLA x π0.5 number is "
           "computed as before, every π0 part is an explicit pending row or line.",
           "- replan / sensor / perturb_rep (D04-D06) read only the SmolVLA rows of the P3 table: no change needed.",
           "- Proof on the snapshot inputs, switch off: results/gpu0_rerun/pending_proof.md (scripts/g0b_pending_proof.sh): "
           "flag off reproduces the snapshot, flag on gives bit-identical SmolVLA / π0.5 tables.",
           "- S-F (F01) removes PI0_PENDING.txt and runs the real rep_pi0 pipeline; F03 re-runs every consumer with the flag off.", ""]
    md += ["## What the dry runs showed (fixed in the step list unless stated)", ""] + [f"- {x}" for x in DRY_FINDINGS] + [""]
    md += ["## GPU-0-derived but not rebuilt (history)", "",
           "- `results/gpu_check/`: the 2026-11-19 diagnosis of the π0.5 GPU-0 episodes (scan of campaign-6 / campaign-1/2/4 "
           "files, the 166-key GPU-check re-run). Not an input of any step (t7_finite only names its rule in a docstring); "
           "Paper B §10 cites it in the note on the π0.5 data, which the drafts must reword. Reads of it are refused with "
           "the switch on.", ""]
    md += ["## Which draft sections cite which result directory", "", "| result dir | cited in |", "|---|---|"]
    md += [f"| `{k}` | {v} |" for k, v in CITED.items()]
    md += ["", "Stand-alone check scripts cited as sources by the drafts (print to stdout; re-run by hand after the "
           "stage that rebuilds their inputs, with the switch on: `bash scripts/g0b_run.sh <overlay> python scripts/<check>`):", ""]
    md += [f"- {x}" for x in LEAD_CHECKS]
    md += ["", "## Not affected (no GPU-0 input anywhere upstream)", ""]
    md += [f"- `{k}`: {v}" for k, v in CLEAN.items() if k.startswith("res:")]
    md += ["- `review_tables/T5_success_rates.csv` (reads only inventory + safe_own; regenerated in S-A anyway)",
           "- `audit_P` CPU runs (π0, π0.5, multi-stage; 105 + 14 jobs) and the GPU-1 runs of J1/J2/J5/J6 (linked into the valid trees)",
           "- Paper A §6.1 Table C2 (SAFE on its own rollouts), the CPU columns of the Table-1 reproduction (§4), A1 (share of cross-task pairs: property of the released data)",
           ""]
    OUT_MD.write_text("\n".join(md) + "\n")
    print(f"wrote {OUT_MD} and {OUT_CSV}: {len(S)} steps, {sum(1 for d in resdirs if d in bad)} of {len(resdirs)} outputs GPU-0 derived")


# ---------------------------------------------------------------------------------------------- input checks
def _valid(name):
    d = RUN / "data" / name
    j = d / "valid_set.json"
    if not j.exists():
        return None
    return json.loads(j.read_text())


def _jl(p):
    out = []
    if Path(p).exists():
        for line in open(p):
            try:
                out.append(json.loads(line))
            except Exception:
                pass
    return out


def check(stage, partial=False, real=False, only=None):
    """Inputs of the selected steps of a stage (all steps, or --only ids): derived from each step's reads."""
    probs = []
    steps = [s for s in S if s["stage"] == stage and (not only or s["id"] in only)]
    reads = {r for s in steps for r in s["reads"]}

    def need_set(name, bench=None, rr_complete=None):
        v = _valid(name)
        if v is None:
            probs.append(f"{name}: valid set not built")
            return
        miss = v.get("missing_keys", [])
        if bench:
            miss = [k for k in miss if k.startswith(bench)]
        if miss:
            probs.append(f"{name}: {len(miss)} keys missing{' (' + bench + ')' if bench else ''}")
        if rr_complete and not bench and not (RUN / "data" / rr_complete / "COMPLETE").exists():
            probs.append(f"{rr_complete}/COMPLETE missing")

    def need_tree(g):
        m = RUN / "results/gpu0_rerun/valid" / g / "MISSING.txt"
        if not m.exists():
            probs.append(f"valid tree {g}: not built")
        elif m.read_text().strip():
            probs.append(f"valid tree {g}: {len(m.read_text().split())} jobs missing")

    def need_complete(d):
        p = RUN / "data" / d
        if (p / "COMPLETE").exists():
            return
        # [exp-G0F] E1: rr_pi0_chain.sh writes DONE; complete = DONE + its rr_pi0_check.py result complete
        sj = p / "scene_check.json"
        if d.startswith("pi0_nominal/") and (p / "DONE").exists() and sj.exists() and json.loads(sj.read_text()).get("complete"):
            return
        probs.append(f"{d}/COMPLETE missing")

    for r in sorted(reads):
        if r.startswith("jt:"):
            need_tree(r[3:])
        elif r == "data:smolvla/campaign1[L10]":
            need_set("smolvla_nominal/campaign1_valid", bench="nom_long/")
        elif r in ("data:smolvla/campaign1", "data:smolvla/campaign2", "data:smolvla/campaign4"):
            c = r.split("/")[1]
            need_set(f"smolvla_nominal/{c}_valid", rr_complete=f"smolvla_nominal/{c}_gpu1")
        elif r == "data:smolvla/_validate_perturb":
            vp = RUN / "data/smolvla_nominal/_validate_perturb"
            for g in sorted(vp.glob("*_gpu1")):
                plan = {x["key"] for x in _jl(g / "plan.jsonl")}
                done = {x["key"] for x in _jl(g / "episodes.jsonl") if not x.get("error") and str(x.get("gpu")) == "1"}
                if plan - done:
                    probs.append(f"R7: {g.relative_to(RUN)}: {len(plan - done)} of {len(plan)} keys not re-run")
            if not list(vp.glob("*_gpu1")):
                probs.append("R7: no GPU-1 re-run of _validate_perturb planned")
        elif r == "data:pi05/campaign6":
            bi = RUN / "data/pi05_nominal/campaign6_valid/build_info.json"
            if not bi.exists():
                probs.append("pi05 campaign6_valid not built")
            else:
                b = json.loads(bi.read_text())
                if b.get("missing") or b.get("n_missing") or not b.get("complete", False):
                    probs.append(f"pi05 campaign6_valid incomplete ({b.get('missing', b.get('n_missing'))} missing)")
            need_complete("pi05_nominal/campaign6_gpu1")
        elif r == "data:pi0/campaign3b":
            need_set("pi0_nominal/campaign3b_valid")        # [exp-G0F] E1, was: only "directory exists"; valid_set.json has missing_keys
            need_complete("pi0_nominal/campaign3b_gpu1")
        elif r == "data:pi0/_diag":
            for n in ["_diag_fp32_gpu1", "_diag_replan10_gpu1", "_diag_replan50_gpu1"]:
                need_complete(f"pi0_nominal/{n}")
        elif r == "data:pi0/_validate":
            for n in ["_validate_gpu1", "_validate_rerun_gpu1"]:
                need_complete(f"pi0_nominal/{n}")
        elif r == "gpu:J7":
            if not (RUN / "results/own/audit/runs/J7_COMPLETE").exists():
                probs.append("J7 retraining not complete (results/own/audit/runs/J7_COMPLETE missing)")
        elif r == "gpu:J8":
            for t in ("l10_nas50", "l10_nas10"):             # [exp-G0F] E1, was: only "directory exists"
                if not (RUN / f"results/gpu0_rerun/pi0_official_gpu1/{t}/eval_info.json").exists():
                    probs.append(f"J8: results/gpu0_rerun/pi0_official_gpu1/{t}/eval_info.json missing")
    if real:   # upstream result directories written by EARLIER stages must carry REBUILT_FROM_VALID.txt
        sys.path.insert(0, str(RUN / "scripts"))
        import g0b_valid as V
        earlier = {w for s in S if ORDER.index(s["stage"]) < ORDER.index(stage) for w in s["writes"]}
        for r in sorted({r for r in reads if r.startswith("res:")}):
            d = r[4:]
            if r not in earlier or V.classify(d) not in ("affected", "jtree"):
                continue
            base = (RUN / "results/gpu0_rerun/g0b_assembled" / d) if V.classify(d) == "jtree" else (RUN / "results" / d)
            ok = (RUN / "results/gpu0_rerun/g0b_rebuilt_files" / d).exists() if d.endswith((".md", ".json")) else \
                (base / "REBUILT_FROM_VALID.txt").exists()
            if not ok:
                probs.append(f"upstream result {d} not rebuilt yet (no REBUILT_FROM_VALID.txt)")
    for p in probs:
        print(("WARNING (partial allowed): " if partial else "INCOMPLETE: ") + p)
    if not probs:
        print(f"{stage}{' ' + ','.join(sorted(only)) if only else ''}: inputs complete")
    return 0 if (not probs or partial) else 1


def main():
    cmd = sys.argv[1]
    if cmd == "map":
        write_map()
    elif cmd == "steps":
        for s in S:
            if s["stage"] == sys.argv[2]:
                print(f"{s['id']}\t{s['env']}\t{s['cmd']}")
    elif cmd == "check":
        only = None
        if "--only" in sys.argv:
            only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
        sys.exit(check(sys.argv[2], "--allow-partial" in sys.argv, "--real" in sys.argv, only))


if __name__ == "__main__":
    main()
