"""[exp-C4] Step 4: results/pre/summary.md from results/pre/{main,c1}/*.csv, eval_meta.json, feature_checks.json and the
reference rows of results/rep (A2, A6) and results/opvalue_own/summary.md (read-only).

  python scripts/pre_summary.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pre_common as PC  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

MODELS = ["M0", "M1", "M1+plan", "M2", "M2+plan", "M3", "M3+plan", "M4w", "M4w+plan", "M4p", "M4p+plan", "M5",
          "M5-plan", "M6", "M6t"]
DESC = {"M0": "task rate", "M1": "k-NN F-pose", "M1+plan": "k-NN F-pose + F-plan", "M2": "LR F-pose",
        "M2+plan": "LR F-pose + F-plan", "M3": "RBF kernel ridge F-pose", "M3+plan": "RBF KRR F-pose + F-plan",
        "M4w": "LR PCA(F-hidden), within task", "M4w+plan": "M4w + F-plan", "M4p": "LR PCA(F-hidden), pooled",
        "M4p+plan": "M4p + F-plan", "M5": "GBM pooled, incl. F-plan", "M5-plan": "GBM pooled, no F-plan",
        "M6": "inner-CV best of M1-M5", "M6t": "M6 family, F-plan toggled",
        "SH_M2": "M2, labels shuffled", "SH_M4w": "M4w, labels shuffled", "SH_M5-plan": "M5-plan, labels shuffled"}


def pct(x, d=1):
    return "-" if x is None or not np.isfinite(x) else f"{100 * x:.{d}f}"


def iv(lo, hi, d=1):
    return "" if not (np.isfinite(lo) and np.isfinite(hi)) else f"[{100 * lo:.{d}f}, {100 * hi:.{d}f}]"


def rho(x):
    return "-" if not np.isfinite(x) else f"{x:+.3f}"


def riv(lo, hi):
    return "" if not (np.isfinite(lo) and np.isfinite(hi)) else f"[{lo:+.2f}, {hi:+.2f}]"


def opvalue_rows():
    """LIBERO-10 cells of rows (1), (3), (5) of results/opvalue_own/summary.md, per budget table."""
    p = PC.RUN / "results/opvalue_own/summary.md"
    if not p.exists():
        return {}
    head, out, col = None, {}, None
    for line in p.read_text().splitlines():
        if line.startswith("## "):
            head = line[3:].strip()
            col = None
        if line.startswith("| row | rule |"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            col = {c: cells.index(c) for c in ["all40", "libero_10"] if c in cells} or None
        for key in ["(1) task gate", "(3) gate + timer", "(5) STAC-Single global tau alone"]:
            if line.startswith(f"| {key} |") and col is not None and head and "budget" in head:
                cells = [c.strip() for c in line.strip("|").split("|")]
                out.setdefault(head, {})[key] = " / ".join(f"{c} {cells[i]}" for c, i in col.items())
    return out


def main():
    t0 = time.time()
    fc = json.loads((PC.OUT / "feature_checks.json").read_text())
    meta = {s: json.loads((PC.OUT / s / "eval_meta.json").read_text()) for s in ["main", "c1"]}
    met = {s: pd.read_csv(PC.OUT / s / "metrics.csv") for s in ["main", "c1"]}
    gat = {s: pd.read_csv(PC.OUT / s / "gate.csv") for s in ["main", "c1"]}
    dif = {s: pd.read_csv(PC.OUT / s / "diffs.csv") for s in ["main", "c1"]}
    ptk = pd.read_csv(PC.OUT / "main" / "per_task.csv")
    rep_ep = pd.read_csv(PC.REP / "episodes.csv")
    pre_ep = pd.read_csv(PC.OUT / "episodes.csv")
    L = []
    w = L.append
    w("# Pre-execution failure predictors trained on replicate outcomes (LIBERO-10 replicates; campaign-1 generality)\n")
    w(f"Built {time.strftime('%Y-%m-%d %H:%M')} by `bash scripts/pre_pipeline.sh` (scripts/pre_features.py, pre_models.py, "
      f"pre_eval.py, pre_summary.py; CPU only). All numbers are % unless marked; [init] / [task] = 95 % bootstrap "
      f"({PC.N_BOOT} resamples) over initial states within task / over tasks; every number is the mean over "
      f"{len(PC.FOLD_SEEDS)} fold seeds of a 5-fold CV over initial states inside every task.\n")
    # ------------------------------------------------------------------ data status
    c2 = rep_ep[rep_ep.campaign == 2]
    m = meta["main"]
    w("## Data status\n")
    w(f"- {'Campaign 2 is complete.' if len(c2) >= 2000 else '**Campaign 2 is still running: partial data.**'} Finished campaign-2 LIBERO-10 episodes used: {len(c2)} of the "
      f"planned 2,000 (per seed: { {int(k): int(v) for k, v in c2.seed.value_counts().sort_index().items()} }); campaign 1 complete (2,000 episodes, seeds 0/1).")
    w(f"- Main setting (LIBERO-10, exact replicates E = seeds 0, 2-5, plus seed 1 in the 5 LIVING_ROOM tasks): "
      f"{m['n_episodes']} episodes, {m['n_fail']} failures, {m['n_units']} initial states, {m['n_tasks']} tasks. "
      f"Exact replicates available per initial state: {m['replicates_per_unit']} (replicates: count of initial states).")
    w(f"- Training rows per outer fold: signal a (seed 0 only) {m['train_rows']['a']}, signal b (all exact replicates) "
      f"{m['train_rows']['b']}.")
    c = meta["c1"]
    w(f"- Secondary setting (campaign 1, 4 suites x 10 tasks, seeds 0 and 1): {c['n_episodes']} episodes, {c['n_fail']} "
      f"failures, {c['n_units']} initial states; training rows a {c['train_rows']['a']}, b {c['train_rows']['b']}.")
    w(f"- Campaign 2 runs seed by seed in blocks of initial states, so the initial states with > 2 replicates are the first "
      f"ones of every task, not a random subset (as in results/rep/summary.md).\n")
    # ------------------------------------------------------------------ main table
    w("## 1. Main result (LIBERO-10): ranking on held-out initial states\n")
    w("Same-task AUROC: (failure, success) pairs inside one task and one outer test fold, ties 0.5, pair-weighted over tasks. "
      "Within-init AUROC: only pairs of replicates of ONE initial state (exactly 50 for models whose features are "
      "identical across replicates). Spearman: inside task x test fold, unit mean score vs held-out failure fraction "
      "(units with >= 2 replicates), weighted mean over blocks; [init] bootstrap. AUROC (>= 2 rep.) = the same AUROC on "
      "the episodes of initial states with >= 2 replicates (the subset of the replicate reference in section 3).\n")
    mm = met["main"][met["main"].subset == "all"]
    rows = []
    for v in MODELS:
        for s in "ab":
            r = mm[(mm.model == v) & (mm.signal == s)]
            if not len(r):
                continue
            r = r.iloc[0]
            rows.append([v, DESC[v], s, f"**{pct(r.auroc)}**", iv(r.init_lo, r.init_hi), iv(r.task_lo, r.task_hi),
                         f"{r.n_pairs:.0f}", f"{pct(r.within_init_auroc)} {iv(r.wi_lo, r.wi_hi)} ({r.within_init_pairs:.0f})",
                         f"{rho(r.spearman)} {riv(r.spearman_lo, r.spearman_hi)}",
                         f"{r.spearman_units:.0f}/{r.spearman_blocks:.0f}",
                         f"{pct(r.auroc_ge2)} {iv(r.ge2_lo, r.ge2_hi)}"])
    w(PC.fmt_table(rows, ["model", "features", "signal", "same-task AUROC", "[init]", "[task]", "pairs/seed",
                          "within-init AUROC [init] (pairs)", "Spearman [init]", "units/blocks",
                          "AUROC (>= 2 rep.) [init]"]))
    d = dif["main"][dif["main"].subset == "all"]
    w("\n**Training signal b - a** (same held-out episodes, paired bootstrap over initial states, points of AUROC):\n")
    rows = [[r.model, f"{100 * r['diff']:+.1f}", iv(r.lo, r.hi)] for _, r in d[d.comparison == "b - a"].iterrows()
            if r.model in MODELS]
    w(PC.fmt_table(rows, ["model", "b - a", "95 % [init]"]))
    w("\n**F-plan added / removed** (does the first-call plan add anything to the scene?):\n")
    rows = [[r.comparison, r.signal, f"{100 * r['diff']:+.1f}", iv(r.lo, r.hi)] for _, r in
            d[d.comparison != "b - a"].iterrows()]
    w(PC.fmt_table(rows, ["comparison", "signal", "diff", "95 % [init]"]))
    fam = m["m6_family_counts"]
    w(f"\nM6 family chosen by inner CV (count over 5 fold seeds x 5 outer folds): signal a {fam.get('a')}, signal b "
      f"{fam.get('b')}. Mean inner-CV AUROC of the chosen configurations: " +
      ", ".join(f"{k} {100 * v:.1f}" for k, v in m["inner_mean"].items() if not k.split("|")[1].startswith("SH_")
                and k.split("|")[1] in ["M1", "M2", "M3", "M4w", "M4p", "M5", "M6"]) + ".\n")
    # ------------------------------------------------------------------ gate
    w("## 2. Decision value (LIBERO-10): start gate 'refuse if predicted risk >= threshold'\n")
    w("Threshold per model, outer fold and signal = smallest value whose refused share of TRAINING successes (inner "
      "out-of-fold scores of the chosen configuration, labels of the training signal) is <= the budget. Held-out "
      "initial states: refused successes % of test successes; failing-attempt time avoided % = refused failures' steps "
      "/ all failures' steps (every failure runs to the 500-step limit, so a refused failure saves the whole limit). "
      "Seeds over budget = fold seeds (of 5) whose realised refused successes exceed the budget.\n")
    gg = gat["main"][gat["main"].subset == "all"]
    rows = []
    for v in MODELS:
        for s in "ab":
            cells = [v, s]
            for B in PC.BUDGETS:
                r = gg[(gg.model == v) & (gg.signal == s) & (np.isclose(gg.budget, B))]
                if not len(r):
                    cells += ["-", "-", "-"]
                    continue
                r = r.iloc[0]
                cells += [f"{pct(r.succ_refused)} {iv(r.sr_lo, r.sr_hi)}", f"**{pct(r.fail_time_avoided)}** {iv(r.ft_lo, r.ft_hi)}",
                          f"{r.n_seeds_over_budget}"]
            rows.append(cells)
    n_s, n_f = int(gg.n_succ.iloc[0]), int(gg.n_fail.iloc[0])
    w(f"Test episodes: {n_s} successes, {n_f} failures.\n")
    w(PC.fmt_table(rows, ["model", "signal", "10 %: succ. refused [init]", "10 %: fail time avoided [init]",
                          "seeds over", "5 %: succ. refused [init]", "5 %: fail time avoided [init]", "seeds over"]))
    w("\n**Reference rows (not the same protocol; read-only copies):**\n")
    a6 = pd.read_csv(PC.REP / "A6_gate.csv")
    for _, r in a6.iterrows():
        if np.isfinite(r.get("sr_eval", np.nan)):
            w(f"- Replicate start gate (results/rep A6), h = {int(r.h)}, refuse if >= {int(r.j)} of the h history "
              f"replicates failed, {int(r.n_inits)} initial states: evaluated attempts {pct(r.sr_eval)} % successes refused, "
              f"{pct(r.ft_eval)} % failing time avoided; charged (history attempts executed) {pct(r.sr_charged)} / "
              f"{pct(r.ft_charged)}.")
    op = opvalue_rows()
    for head, cells in op.items():
        if "AUC20" in head:
            continue
        w(f"- results/opvalue_own/summary.md, '{head}', all40 / LIBERO-10 (campaign 1, failure time saved % (successes lost %); "
          f"run-time detectors save only the time after the alarm; all40 is the comparison for section 4): " +
          "; ".join(f"{k}: {v}" for k, v in cells.items()))
    w("")
    # ------------------------------------------------------------------ per task (M6)
    w("## 3. Per task (LIBERO-10), M6 (inner-CV selected; no test-set choice) and the replicate reference\n")
    oc = pd.read_csv(PC.REP / "A2_oracle_ceiling.csv")
    ceil = oc[oc.model == "common-rho beta-binomial"].iloc[0]
    tasks = sorted(pre_ep[pre_ep.bench == "libero_10"].task.unique())
    rows = []
    for i, t in enumerate(tasks):
        cells = [PC.short_task(t)]
        for s in "ab":
            r = ptk[(ptk.model == "M6") & (ptk.signal == s) & (ptk.task == t)].iloc[0]
            cells += [f"{pct(r.auroc)} {iv(r.init_lo, r.init_hi)}", rho(r.spearman)]
        r2 = ptk[(ptk.model == "M2") & (ptk.signal == "b") & (ptk.task == t)].iloc[0]
        cells += [f"{pct(r2.auroc)}", f"{r.n_fail}/{r.n_episodes - r.n_fail}", pct(float(ceil[f"task{i}"]))]
        rows.append(cells)
    w(PC.fmt_table(rows, ["task", "M6 a AUROC [init]", "M6 a Spearman", "M6 b AUROC [init]", "M6 b Spearman",
                          "M2 b AUROC", "fail/succ", "BB ceiling (A2, common rho)"]))
    w("\n**Replicate reference and ceiling** (results/rep/A2_*.csv: all same-task pairs, any fold):\n")
    a2 = pd.read_csv(PC.REP / "A2_reference_auroc.csv")
    for _, r in a2.iterrows():
        w(f"- {r.score} (m = {int(r.m)} other replicates): {pct(r.auroc)} [init {pct(r.init_lo)}, {pct(r.init_hi)}] "
          f"[task {pct(r.task_lo)}, {pct(r.task_hi)}], {int(r.n_episodes)} episodes, {int(r.n_inits)} inits, "
          f"{int(r.n_pairs)} pairs.")
    ms = sorted(set(a2.m.astype(int)))
    if max(ms) < 4:
        w(f"- m = {max(ms) + 1} .. 4: not computable yet (largest exact-replicate set too small).")
    for _, r in oc.iterrows():
        w(f"- Oracle ceiling, {r.model}: {pct(r.auroc)} (pair weight {int(r.pair_weight)}).")
    rs = m.get("reference_same_pairing")
    if rs:
        w(f"- **Same pairing as section 1** (pairs inside task x test fold, initial states with >= 2 replicates, "
          f"{rs['episodes']} episodes, {rs['units']} inits, {rs['m1']['pairs']:.0f} pairs/seed): replicate reference m = 1 "
          f"{pct(rs['m1']['auroc'])} {iv(*rs['m1']['init'])}; failure fraction of ALL other available replicates "
          f"{pct(rs['all_others']['auroc'])} {iv(*rs['all_others']['init'])}. Compare with column 'AUROC (>= 2 rep.)' "
          f"of section 1.\n")
    # ------------------------------------------------------------------ secondary
    w("## 4. Secondary: campaign 1, all 40 tasks (two seeds)\n")
    w("Signal a = seed-0 outcome of each training initial state; b = seeds 0 and 1 (each its own sample with its own "
      "features). Test = both seeds of the held-out initial states. Exact-twin tasks (15: 5 LIVING_ROOM of LIBERO-10 + "
      "10 LIBERO-object) have identical scenes in seeds 0/1; in the 25 shifted tasks seed 1 has a re-drawn fixture "
      "placement (about 1 cm; F-pose differs in "
      f"{fc['shifted_seed1_vs_seed0_pose_differs']['differ']} of {fc['shifted_seed1_vs_seed0_pose_differs']['pairs']} "
      "shifted pairs), so b there is not a replicate-averaged label of one scene. Pooled models (M4p, M5) are fitted on "
      "all 40 tasks; subsets only select the evaluation pairs.\n")
    mc = met["c1"]
    gc = gat["c1"]
    for sub, title in [("all", "all 40 tasks"), ("exact_twin_tasks", "exact-twin tasks (15)"),
                       ("shifted_tasks", "fixture-shifted tasks (25)")]:
        x = mc[mc.subset == sub]
        if not len(x):
            continue
        w(f"**{title}**: {int(x.n_episodes.iloc[0])} episodes, {int(x.n_fail.iloc[0])} failures, "
          f"{int(x.n_units.iloc[0])} initial states.\n")
        rows = []
        for v in MODELS:
            cells = [v]
            for s in "ab":
                r = x[(x.model == v) & (x.signal == s)]
                if not len(r):
                    cells += ["-", "-"]
                    continue
                r = r.iloc[0]
                g = gc[(gc.subset == sub) & (gc.model == v) & (gc.signal == s) & np.isclose(gc.budget, 0.10)].iloc[0]
                cells += [f"{pct(r.auroc)} {iv(r.init_lo, r.init_hi)} {iv(r.task_lo, r.task_hi)}",
                          f"{rho(r.spearman)}", f"{pct(g.succ_refused)} / {pct(g.fail_time_avoided)}"]
            dd = dif["c1"][(dif["c1"].subset == sub) & (dif["c1"].comparison == "b - a") & (dif["c1"].model == v)]
            cells.append(f"{100 * dd['diff'].iloc[0]:+.1f} {iv(dd.lo.iloc[0], dd.hi.iloc[0])}" if len(dd) else "-")
            rows.append(cells)
        w(PC.fmt_table(rows, ["model", "a: AUROC [init] [task]", "a: Spearman", "a: gate 10 % succ. refused / fail time",
                              "b: AUROC [init] [task]", "b: Spearman", "b: gate 10 % succ. refused / fail time",
                              "b - a [init]"]))
        w("")
    rows = []
    for b in ["libero_10", "libero_spatial", "libero_goal", "libero_object"]:
        x = mc[mc.subset == b]
        if not len(x):
            continue
        cells = [b, f"{int(x.n_fail.iloc[0])}/{int(x.n_episodes.iloc[0])}"]
        for v in ["M2", "M6"]:
            for s in "ab":
                r = x[(x.model == v) & (x.signal == s)].iloc[0]
                cells.append(f"{pct(r.auroc)} {iv(r.init_lo, r.init_hi)}")
        rows.append(cells)
    w("Per suite (same-task AUROC [init]):\n")
    w(PC.fmt_table(rows, ["suite", "fail/eps", "M2 a", "M2 b", "M6 a", "M6 b"]))
    w(f"\nM6 family counts (c1): a {meta['c1']['m6_family_counts'].get('a')}, b {meta['c1']['m6_family_counts'].get('b')}.\n")
    # ------------------------------------------------------------------ sanity
    w("## 5. Sanity checks\n")
    ex = fc["exact_replicates"]
    w(f"- M0 (task rate) same-task AUROC = 50.0 exactly in every setting / subset / signal (asserted in pre_eval.py): "
      f"main {', '.join(pct(v, 4) for v in met['main'][met['main'].model == 'M0'].auroc)}; c1 "
      f"{', '.join(pct(v, 4) for v in met['c1'][(met['c1'].model == 'M0') & (met['c1'].subset == 'all')].auroc)}.")
    for st in ["main", "c1"]:
        x = met[st][(met[st].subset == "all") & met[st].model.str.startswith("SH_")]
        w(f"- Labels shuffled between initial states inside task ({st}): " + "; ".join(
            f"{r.model} {r.signal} {pct(r.auroc)} {iv(r.init_lo, r.init_hi)}" for _, r in x.iterrows()) +
          f" -> all within 50 +- 3: {bool(((x.auroc - 0.5).abs() <= 0.03).all())}.")
    w("- No test initial state in training or in the inner CV: asserted in pre_models.py for every outer fold, signal "
      "and fold seed (all runs completed).")
    w(f"- Exact replicates ({ex['pairs_vs_first']} replicate pairs, each vs the first replicate of its initial state; "
      f"{ex['groups_with_ge2']} initial states with >= 2, LIBERO-10 + exact-twin campaign-1 tasks): not "
      f"identical pose {ex['pose_not_identical']}, hidden {ex['hidden_not_identical']} (asserted); F-plan identical in "
      f"{ex['plan_identical']} pairs (asserted 0), smallest max-abs difference {ex['plan_min_maxabsdiff']:.4f}.")
    hl = ex.get("hidden_not_identical_list", [])
    for h in hl:
        w(f"- **F-hidden NOT identical in {len(hl)} replicate pair(s)**: {h['key']} vs {h['vs']}: {h['n_dims_diff']} of 2880 "
          f"dims differ, L2 {h['l2']:.3f} = {100 * h['ratio']:.1f} % of the task's median distance between an initial "
          f"state and its nearest other initial state ({h['task_median_nn_init_l2']:.2f}); object poses, fixtures, "
          f"proprio and the simulator init state are identical (scene check of results/rep passed), so the first "
          f"forward pass itself differed slightly (GPU non-determinism?). Accepted (rare, tiny); each episode keeps its "
          f"own vector.")
    wih = m.get("within_init_hidden_models", {})
    w(f"- Models without F-plan give within-init AUROC exactly 50 in the main setting (asserted for F-pose models"
      + (f"; F-hidden models: {', '.join(f'{k} {pct(v)}' for k, v in wih.items())}, affected only by the pair above"
         if hl else " and F-hidden models") +
      "; scores rounded to 1e-10 because identical rows can differ by ~1e-16 after BLAS).")
    w(f"- Stored model XML: fixture body positions equal fixture_pos (max |diff| "
      f"{fc['xml_fixture_body_vs_fixture_pos_maxabs']:.1e} m), so static region sites taken from the XML follow the "
      f"actual fixture placement.")
    fr = fc["frame_check_cos_plan10_vs_eef_disp10"]
    w(f"- Frame of the planned displacement: cosine between the summed xyz of the executed 10 actions and the actual "
      f"gripper displacement after 10 steps: median {fr['median']:.3f}, 10th percentile {fr['q10']:.3f} (diagnostic only; "
      f"action axes = world axes, so p_cos_tgt is meaningful).\n")
    # ------------------------------------------------------------------ features
    w("## 6. Features: what was built and what not\n")
    w("**F-pose (per task, models M1-M3):** for every movable object xyz + heading (sin, cos of the body x axis in the "
      "table plane) + tilt (z of the body z axis) at the first policy step; every fixture xyz + heading; gripper start = "
      "proprio state of the first call (xyz, rotation matrix from the axis-angle, 2 finger positions); plus the generic "
      "features defined for the task. Constant columns dropped per training fold. Object poses are read from "
      "obj_pos_f32[0] / obj_quat[0] (recorded after the first env step), which are identical in all exact replicates "
      "although their first actions differ, i.e. the first action does not move the objects - they are the initial scene.")
    w("\n**Generic (task-independent) features, from the goal predicates `meta_json['goal']` and names only:** "
      "targets = objects moved by 'in'/'on' predicates (articulation-only tasks: the articulated fixture). "
      "g_d_grip_tgt_mean/min (3-D gripper-start -> target), g_dxy_grip_tgt_mean, g_dz_grip_tgt_mean (height above "
      "target), g_dxy_tgt_goal_mean/max and g_d3_tgt_goal_mean (target -> goal reference), g_dxy_grip_goal_mean, "
      "g_dxy_tgt_nn_mean/min (target -> nearest other movable object), g_n10_tgt_mean (other objects within 10 cm), "
      "g_dxy_tgt_nnfix_mean (target -> nearest fixture), g_dxy_tgt_pair (distance between two targets), "
      "g_tgt_hsin/hcos/tilt (orientation of the first target).")
    w("\nGoal reference resolution (from names; no simulator): object name -> object position; "
      "'<object>_..._region' (basket contain region) -> the object's centre (proxy); region site with a joint-free "
      "parent chain -> its static world position composed from the stored XML (stove cook region, microwave heating "
      "region, caddy back compartment, cabinet top side, wine-rack top, table regions such as "
      "'living_room_table_plate_right_region', 'main_table_stove_front_region'); region inside a jointed part "
      "(drawers of white_cabinet_1 / wooden_cabinet_1) -> fixture body position (proxy; the drawer's slide state is not "
      "used). Per task:\n")
    rows = []
    for t, v in fc["goal_resolution"].items():
        rows.append([t.split("/")[0], PC.short_task(t, 60), "; ".join(f"{g['pred']} {g['ref']} -> {g['ref_how']}" for g in v["goal"]),
                     ", ".join(x.replace("g_", "") for x in v["generic_undefined"]) or "-"])
    w(PC.fmt_table(rows, ["suite", "task", "goal predicates -> reference", "generic features undefined"]))
    w("\n**F-hidden:** emb[0, 0, :3] = pooled prefix vectors [agent view, wrist, language] of row 0 (requested "
      "instruction) of the FIRST call, 2880-d (the vector behind hs0_logreg); PCA fitted on the training initial states "
      "only (within task for M4w; within-task z-score + pooled PCA for M4p / M5).")
    w("\n**F-plan (episode's own noise seed; first call `chunks_env[0]`, rows: 0 executed, 1 empty instruction, 2-5 more "
      "noise samples):** p_samp_var (+ _pos, _rot, _grip: variance over the 5 requested-instruction samples, mean over "
      "50 x 7), p_instr_gap (MSE executed vs empty-instruction chunk) and p_instr_gap_mean (sample mean vs empty), "
      "p_disp10 / p_disp50 (norm of the summed xyz of the first 10 / all 50 actions), p_dir_x/y/z (direction of the "
      "50-step displacement), p_cos_tgt (cosine of that direction with gripper -> target), p_dir_agree (length of the "
      "mean unit direction over the 5 samples), p_rot50, p_acm10 (RMS of the executed 10 actions), gripper pattern of the "
      "executed chunk: p_grip_close_frac, p_grip_first_close, p_grip_switches, p_grip_close_any_S (share of samples "
      "that command a close within the chunk).")
    w("\n**Not built (and why):** (1) goal-region extents / containment geometry (site sizes exist in the XML but inside/"
      "on tests need the simulator's predicate code); (2) drawer / door / knob joint states at the start (in sim_state "
      "qpos, but the qpos -> joint map needs the compiled model; only the fixture body position is used); (3) object "
      "size, shape, graspable-part pose (handles) - meshes only, no generic definition from names; (4) distances to "
      "the goal for the articulation-only goal tasks ('open the middle drawer', 'turn on the stove'): no moved object, "
      "so target -> goal and orientation features are undefined there (listed above); (5) for the "
      "basket-contain-region and drawer-region references only proxies (object centre / fixture body origin), not the "
      "region itself; (6) contact / support relations at the start (e.g. bowl on the cookie box) - not stored as "
      "predicates; objects' heights partly encode them.\n")
    # ------------------------------------------------------------------ configs
    w("## 7. Chosen hyper-parameters (inner CV; counts over 25 outer folds)\n")
    rows = []
    for k, v in meta["main"]["cfg_counts"].items():
        s, mod = k.split("|")
        if mod in ["M1", "M2", "M3", "M4w", "M4p", "M5"]:
            rows.append([mod, s, "; ".join(f"{c} x{n}" for c, n in sorted(v.items(), key=lambda x: -x[1]))])
    w(PC.fmt_table(rows, ["model", "signal", "configuration x count (main)"]))
    w("\n## Files\n")
    w("- Code: scripts/pre_common.py, pre_features.py, pre_models.py, pre_eval.py, pre_summary.py; driver "
      "scripts/pre_pipeline.sh (logs/pre/).")
    w("- results/pre/episodes.csv, features.npz, feature_names.json, feature_checks.json; "
      "results/pre/{main,c1}/preds_seed{0-4}.npz/.json (test scores, thresholds, configurations), metrics.csv, "
      "diffs.csv, gate.csv, per_task.csv, eval_meta.json.")
    w(f"- Rerun: `bash scripts/pre_pipeline.sh` (refreshes results/rep first; PRE_SKIP_REP=1 skips that).")
    PC.atomic_write_text(PC.OUT / "summary.md", "\n".join(L) + "\n")
    print(f"summary written ({time.time() - t0:.1f}s)")


if __name__ == "__main__":
    main()
