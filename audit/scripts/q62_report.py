"""[exp-Q62] Renders results/method_own/q62_d16_design.md + .json from scratch/q62/q62_result.pkl (scripts/q62_run.py) and
scratch/q62/scene_vary.json (scripts/q62_scene_vary.py). Numbers only; Q62b parts read mechanically.
  source env.sh; python -B scripts/q62_report.py --commit HASH
"""
from __future__ import annotations

import argparse
import json
import math
import pickle
import time
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
GRP = ["EXACT", "DISPLACED", "ALL40", "L10", "object", "L10_exact", "L10_disp", "spatial", "goal"]
GRP_LABEL = {"EXACT": "EXACT (15 tasks: object + L10 exact)", "DISPLACED": "DISPLACED (25 tasks: spatial + goal + L10 displaced)",
             "ALL40": "forty-task mixture (4 suites)", "L10": "LIBERO-10 (10 tasks)", "object": "libero_object (EXACT)",
             "L10_exact": "LIBERO-10 exact 5 (EXACT)", "L10_disp": "LIBERO-10 displaced 5 (DISPLACED)",
             "spatial": "libero_spatial (DISPLACED)", "goal": "libero_goal (DISPLACED)"}


def f(x, nd=1, s=False):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "–"
    return f"{x:+.{nd}f}" if s else f"{x:.{nd}f}"


def ci(c, nd=1):
    if c is None or any(v is None or not math.isfinite(v) for v in c):
        return "[–]"
    return f"[{c[0]:+.{nd}f}, {c[1]:+.{nd}f}]"


def clean(x):
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items() if not str(k).startswith("_")}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, np.ndarray):
        return None
    if isinstance(x, (np.floating, np.integer, np.bool_)):
        return x.item()
    return x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", default="none")
    a = ap.parse_args()
    R = pickle.load(open(RUN / "scratch/q62/q62_result.pkl", "rb"))
    V = json.loads((RUN / "scratch/q62/scene_vary.json").read_text())
    SE, A, FG, VC, SIM = R["scene_effect"], R["A"], R["FG"], R["VC"], R["sim"]
    L = []
    w = L.append
    w("# Q62b: design review of direction D16 (campaign 9) on campaign 1 — post hoc, privileged ([exp-Q62])")
    w("")
    w(f"Written {time.strftime('%Y-%m-%d %H:%M')} by `scripts/q62_report.py` from `scratch/q62/q62_result.pkl` "
      f"(`scripts/q62_run.py`, run {R['date']}, {R['seconds']:.0f} s) and `scratch/q62/scene_vary.json`. Prediction Q62b "
      f"registered at fc4f7e4 (Q62 closed as not evaluable). Code commit f7e0357; results commit: {a.commit}. Data: "
      "campaign1_valid (every record gpu = 1; 40 tasks × 50 scenes × 2 noise seeds), the seen folds of the round-7 evaluation "
      "(token 928f258) and its saved per-call scores; test folds read before (post hoc). No rollout, no baseline trained. "
      "**A design analysis with a privileged prior (the outcome of another rollout of the same scene), not a method result.**")
    w("")
    w("## 0. Definitions and checks")
    w("")
    for t in [
        "Twin k(u) = outcome of the other noise seed of the same (task, init). EXACT tasks: identical fixture and object poses "
        "in the two seeds' recorded scene arrays (`repset.exact_twin`); DISPLACED: identical objects, fixtures displaced. "
        "Constant within every task (asserted). Both seeds of every scene lie on the same side of all five seen splits "
        "(asserted).",
        "Composition = `src/method_own/rim.py` (m = 1, κ from KAPPAS by log-likelihood, s_t = logit p_g + a logit r + b e_t + c, "
        "e_t = log1p(STAC / q), q = median STAC of the fit calls), fitted per seen fold on that fold's TRAIN episodes, "
        "separately for EXACT and DISPLACED tasks (one parameter set per twin error, as the frozen configuration), applied "
        "to the fold's val and test episodes. Rehearsal free (no charge).",
        "Same-task AUROC: e3_eval conventions (pairs inside a fold; ActProbe / SAFE-LSTM windows tie-snapped over the fold's "
        "test set); intervals [scenes] [tasks] with INDEPENDENT draws per suite (`boot_run.py` 'perm' scheme, as eval_r9). "
        "Group value (i) = mean of the suite-group values, per draw (the registered reading for (b) and (c)); (ii) = pooled "
        "over the group's tasks (pair sums).",
        "Frontier: `e3_eval.frontier_cell` with one column per episode (registered task / scene draws, seed BOOT_SEED + 7 + "
        "suite index), gate + timer + alarm; parameters chosen on the WHOLE suite's validation part, evaluation restricted to "
        "the test episodes of the subgroup's tasks (parameters unchanged). Group (i) = mean of the suite-groups' curves per "
        "draw; (ii) = pooled over the group's tasks (lost / saved sums of the suite-groups, each with its suite's "
        "parameters). The registered 'frontier_pooled' (all suites in one setting) is not computed.",
        f"Checks before any new row: this code reproduces the registered same-task AUROC (eval_r9 RESULT.json panel_ind), the "
        f"pooled metric and the frontier (eval RESULT.json) of STAC-Single, ActProbe and all_gbt: max |diff| "
        f"{R['checks']['same_task_pooled_max']:.2g} / {R['checks']['frontier_max']:.2g}. Lock-denied count {R['lock_denied']} "
        "(lock off: post hoc on test folds, as registered).",
    ]:
        w(f"- {t}")
    w("")
    # ---------------- item 1
    w("## 1. Scene effect per suite (two noise seeds per scene)")
    w("")
    w("Estimator = `rep_analysis.icc_all` (the estimator of `results/rep/A1_icc.csv`): pooled pairwise ICC = Σ over "
      "within-scene pairs of c_j c_k / Σ over pairs of (c_j² + c_k²)/2, c = y − task failure rate, pooled over the tasks "
      "of the group (one pair per scene with two seeds); intervals: scenes resampled within task [scenes], tasks resampled "
      "[tasks] (2,000 draws, independent per group). LIBERO-10 from its exact replicates (rounds 4–8, up to 6 per scene): "
      "0.479 [0.414, 0.529] [scenes] [0.413, 0.556] [tasks].")
    w("")
    w("| group | scenes | failure rate % | scenes with 0 / 1 / 2 failures | pairwise ICC [scenes] [tasks] | ANOVA ICC |")
    w("|---|---|---|---|---|---|")
    for g in ["object", "L10_exact", "L10_disp", "spatial", "goal", "L10", "EXACT", "DISPLACED", "ALL40"]:
        x = SE[g]
        w(f"| {GRP_LABEL.get(g, g)} | {x['n_scenes']} | {x['fail_rate']:.1f} | {x['scenes_0']} / {x['scenes_1']} / "
          f"{x['scenes_2']} | {x['icc']:.3f} {ci(x['icc_scene_ci'], 3)} {ci(x['icc_task_ci'], 3)} | {x['icc_anova']:.3f} |")
    w("")
    w("Per task (fixture displacement between the two seeds of a scene: median / max over the 50 scenes):")
    w("")
    w("| task | twin | fixture displacement mm (median / max) | fail % | scenes 0 / 1 / 2 | pairwise ICC [scenes] |")
    w("|---|---|---|---|---|---|")
    for g in ["L10", "spatial", "goal", "object"]:
        for t in SE[g]["tasks"]:
            x = SE[g]["per_task"][t]
            w(f"| {t} | {'EXACT' if x['exact'] else 'DISPLACED'} | {x['fix_disp_median_mm']:.1f} / {x['fix_disp_max_mm']:.1f} | "
              f"{x['fail_rate']:.0f} | {x['scenes_0']} / {x['scenes_1']} / {x['scenes_2']} | {f(x['icc'], 3)} "
              f"{ci(x['icc_scene_ci'], 2)} |")
    w("")
    w("LIBERO-10 exact tasks: " + "; ".join(t.split("/")[1] for t in SE["L10_exact"]["tasks"]) + ".")
    w("")
    w("LIBERO-10 displaced tasks: " + "; ".join(t.split("/")[1] for t in SE["L10_disp"]["tasks"]) + ".")
    w("")
    # ---------------- item 2
    w("## 2. Privileged upper bound: one rehearsal (the other seed) composed with STAC-Single, seen test folds")
    w("")
    w("### Same-task still-running AUROC (levels; group value (i) mean of suite-groups / (ii) pooled over tasks)")
    w("")
    for q in (0.25, 0.50):
        w(f"**q = {q:.2f}**")
        w("")
        w("| row | " + " | ".join(GRP_LABEL[g] for g in GRP) + " |")
        w("|---|" + "---|" * len(GRP))
        for row in ("stac_single", "actprobe", "all_gbt", "safe_lstm", "twin", "rim"):
            x = A[(row, q, "level")]
            w(f"| {'twin + STAC-Single' if row == 'rim' else row} | " +
              " | ".join(f"{x[g]['level']:.1f} / {x[g]['pooled_level']:.1f}" for g in GRP) + " |")
        w("")
    w("Twin alone and the composed prior before the first action (q = 0, all same-task pairs):")
    w("")
    w("| row | " + " | ".join(GRP_LABEL[g] for g in GRP) + " |")
    w("|---|" + "---|" * len(GRP))
    for row in ("twin", "rim_prior"):
        x = A[(row, 0.0, "level")]
        w(f"| {'twin (pre-execution)' if row == 'twin' else 'composed prior only'} | " +
          " | ".join(f"{x[g]['level']:.1f} / {x[g]['pooled_level']:.1f}" for g in GRP) + " |")
    w("")
    w("### Differences, same-task AUROC (value [scenes] [tasks]; (i) mean of suite-groups, (ii) pooled)")
    w("")
    w("| difference | q | group | (i) | (ii) pooled |")
    w("|---|---|---|---|---|")
    for row, ref in (("rim", "stac_single"), ("rim", "actprobe"), ("rim", "all_gbt"), ("rim", "safe_lstm"),
                     ("all_gbt", "actprobe"), ("stac_single", "actprobe")):
        for q in (0.25, 0.50):
            for g in GRP:
                x = A[(row, q, ref)][g]
                w(f"| {'twin + STAC' if row == 'rim' else row} − {ref} | {q:.2f} | {GRP_LABEL[g]} | {x['d']:+.2f} "
                  f"{ci(x['d_scene_ci'], 2)} {ci(x['d_task_ci'], 2)} | {x['pooled_d']:+.2f} {ci(x['pooled_d_scene_ci'], 2)} "
                  f"{ci(x['pooled_d_task_ci'], 2)} |")
    w("")
    w("Pooled paper metric (q .25), per suite: " + "; ".join(
        f"{row}: " + ", ".join(f"{s.replace('libero_', '')} {v:.1f}" for s, v in R["paper"][row].items())
        for row in ("stac_single", "actprobe", "all_gbt", "rim")) + ".")
    w("")
    w("### DR-M5 frontier (3–12 %): gate + timer + X alarm minus gate + timer + reference alarm")
    w("")
    w("| X | reference | group | (i) mean of suite-groups [tasks] / [scenes] | (ii) pooled over tasks [tasks] / [scenes] | X level (i) | at 5 % / 10 % (i) |")
    w("|---|---|---|---|---|---|---|")
    for row, ref in (("rim", "actprobe"), ("stac_single", "actprobe"), ("all_gbt", "actprobe"), ("rim", "stac_single"),
                     ("rim", "all_gbt"), ("safe_lstm", "actprobe"), ("startgate_fixed", "actprobe"),
                     ("startgate_optional", "actprobe"), ("startgate_fixed", "stac_single"), ("startgate_optional", "stac_single")):
        for g in GRP:
            xt, xs = FG[(row, ref, "task")][g], FG[(row, ref, "scene")][g]
            name = {"rim": "twin + STAC-Single", "startgate_fixed": "START GATE (fixed) + STAC", "startgate_optional":
                    "START GATE (optional) + STAC"}.get(row, row)
            w(f"| {name} | {ref} | {GRP_LABEL[g]} | {xt['primary']:+.2f} {ci(xt['primary_ci'], 2)} / {ci(xs['primary_ci'], 2)} | "
              f"{xt['pooled_primary']:+.2f} {ci(xt['pooled_primary_ci'], 2)} / {ci(xs['pooled_primary_ci'], 2)} | "
              f"{xt['level']:.1f} | {xt['at5']:+.1f} / {xt['at10']:+.1f} |")
    w("")
    w("START GATE rows (labelled; 'hard gate unusable' was round 7's note): 'do not start the attempt when the twin failed' "
      "(e3_twin_displaced._gate_ab) + gate + timer + STAC-Single alarm; 'fixed' = always on, 'optional' = on / off chosen "
      "with the other parameters on the validation part. Refusal rates on the test episodes: " + "; ".join(
          f"{GRP_LABEL[g]}: {v['refuses_successes']:.1f} % of successes, {v['refuses_failures']:.1f} % of failures"
          for g, v in R["gate_rates"].items()) + ".")
    w("")
    # ---------------- Q62b
    w("## 3. Q62b as numbers (mechanical reading)")
    w("")
    w("| part | quantity | value | registered range | inside / outside |")
    w("|---|---|---|---|---|")
    parts = {}

    def add(p, qty, val, rng, ins):
        parts.setdefault(p, []).append(ins)
        w(f"| ({p}) | {qty} | {val} | {rng} | {'inside' if ins else 'outside'} |")
    add("a", "two-seed ICC, EXACT libero_object", f"{SE['object']['icc']:.3f} {ci(SE['object']['icc_task_ci'], 3)}",
        "0.25 to 0.60", 0.25 <= SE["object"]["icc"] <= 0.60)
    add("a", "two-seed ICC, EXACT LIBERO-10 tasks", f"{SE['L10_exact']['icc']:.3f} {ci(SE['L10_exact']['icc_task_ci'], 3)}",
        "0.35 to 0.60", 0.35 <= SE["L10_exact"]["icc"] <= 0.60)
    for g in ("spatial", "goal", "L10_disp"):
        add("a", f"two-seed ICC, DISPLACED {g}", f"{SE[g]['icc']:.3f} {ci(SE[g]['icc_task_ci'], 3)}", "0.00 to 0.30",
            0.0 <= SE[g]["icc"] <= 0.30)
    add("a", "DISPLACED LIBERO-10 below EXACT LIBERO-10", f"{SE['L10_disp']['icc']:.3f} vs {SE['L10_exact']['icc']:.3f}",
        "below", SE["L10_disp"]["icc"] < SE["L10_exact"]["icc"])
    x = A[("rim", 0.25, "stac_single")]["EXACT"]
    add("b", "same-task q.25, twin + STAC − STAC, EXACT (i) [tasks]", f"{x['d']:+.2f} {ci(x['d_task_ci'], 2)}",
        "+5 to +12, interval excluding 0", 5 <= x["d"] <= 12 and x["d_task_ci"][0] > 0)
    x = A[("rim", 0.25, "stac_single")]["DISPLACED"]
    add("b", "same-task q.25, twin + STAC − STAC, DISPLACED (i) [tasks]", f"{x['d']:+.2f} {ci(x['d_task_ci'], 2)}",
        "−2 to +4, interval including 0", -2 <= x["d"] <= 4 and x["d_task_ci"][0] <= 0 <= x["d_task_ci"][1])
    x = FG[("rim", "actprobe", "task")]["EXACT"]
    add("c", "frontier, twin + STAC alarm − ActProbe alarm, EXACT (i) mean of the two suite-groups [tasks]",
        f"{x['primary']:+.2f} {ci(x['primary_ci'], 2)}", "+2 to +10, interval excluding 0",
        2 <= x["primary"] <= 10 and x["primary_ci"][0] > 0)
    x = FG[("rim", "actprobe", "task")]["L10_exact"]
    add("d", "frontier, same, five EXACT LIBERO-10 tasks [tasks]", f"{x['primary']:+.2f} {ci(x['primary_ci'], 2)}",
        "interval includes 0", x["primary_ci"][0] <= 0 <= x["primary_ci"][1])
    w("")
    xp = FG[("rim", "actprobe", "task")]["EXACT"]
    w(f"(c) (ii), pooled over the 15 EXACT tasks (not the registered reading): {xp['pooled_primary']:+.2f} "
      f"{ci(xp['pooled_primary_ci'], 2)} [tasks]. (b) (ii) pooled: EXACT "
      f"{A[('rim', 0.25, 'stac_single')]['EXACT']['pooled_d']:+.2f} {ci(A[('rim', 0.25, 'stac_single')]['EXACT']['pooled_d_task_ci'], 2)}, "
      f"DISPLACED {A[('rim', 0.25, 'stac_single')]['DISPLACED']['pooled_d']:+.2f} "
      f"{ci(A[('rim', 0.25, 'stac_single')]['DISPLACED']['pooled_d_task_ci'], 2)}. Forty-task mixture (no prediction): same-task "
      f"{A[('rim', 0.25, 'stac_single')]['ALL40']['d']:+.2f} {ci(A[('rim', 0.25, 'stac_single')]['ALL40']['d_task_ci'], 2)}; "
      f"frontier vs ActProbe alarm {FG[('rim', 'actprobe', 'task')]['ALL40']['primary']:+.2f} "
      f"{ci(FG[('rim', 'actprobe', 'task')]['ALL40']['primary_ci'], 2)}.")
    w("")
    w("Summary (mechanical): " + "; ".join(f"({k}) " + ("inside" if all(v) else ("outside" if not any(v) else
                                                                              f"{sum(v)} of {len(v)} inside"))
                                         for k, v in sorted(parts.items())) + ".")
    w("")
    # ---------------- item 3
    w("## 4. SIMULATION — synthetic degradation, not data: how strong must a prior be?")
    w("")
    w("**SIMULATION, not data.** A: the twin's outcome flipped with probability ε per (fold, twin group), ε = (1 − (T − 50) "
      "/ (A0 − 50)) / 2 with A0 the twin's pre-execution same-task AUROC on the fold's training episodes (ε = 0 where "
      "A0 ≤ T: the target is not reachable by degrading this twin, flagged). B: the episode's OWN outcome flipped with ε = "
      "(100 − T)/100 (expected pre-execution AUROC = T on every task; independent of the run's evidence given the outcome, so "
      "optimistic). Both composed with STAC-Single by the same per-fold RIM fit. 20 replicates per target. DR-A1 mapped per "
      "design: frontier vs gate + timer + ActProbe alarm with task lower end > 0, AND same-task q.25 minus ActProbe and "
      "minus SAFE-LSTM (stored seed-ensemble scores) with task lower ends > 0, AND pooled q.25 metric ≥ ActProbe's. Designs: "
      "LIBERO-10 alone (10 tasks, its suite cell) and the four-suite mean (40 tasks), both on the seen test folds.")
    w("")
    for mode in ("A", "B"):
        w(f"**SIMULATION {mode}** ({'twin flip' if mode == 'A' else 'own-outcome flip'}) — mean (sd) over 20 replicates")
        w("")
        w("| target T | design | realised pre-exec AUROC (test) | Δ STAC q.25 | Δ ActProbe q.25 | Δ SAFE-LSTM q.25 | frontier vs ActProbe alarm | mean task CI of frontier | fraction meeting DR-A1 (frontier / same-task / pooled / all) |")
        w("|---|---|---|---|---|---|---|---|---|")
        for T in (58, 62, 66, 70):
            reps = [v for v in SIM.values() if v["mode"] == mode and v["T"] == T]
            for design in ("L10", "ALL40"):
                g = lambda k: np.array([r[design][k] for r in reps], float)  # noqa: E731
                pa = np.array([r["pre_auc_test"][design] for r in reps])
                lo = np.array([r[design]["fr_vs_actprobe_task_ci"][0] for r in reps])
                hi = np.array([r[design]["fr_vs_actprobe_task_ci"][1] for r in reps])
                fr = lambda k: float(np.mean([bool(r[design][k]) for r in reps]))  # noqa: E731
                unr = sorted({u for r in reps for u in r["unreachable"]})
                w(f"| {T} | {design} | {pa.mean():.1f} ({pa.std():.1f}) | {g('d_stac_single').mean():+.2f} ({g('d_stac_single').std():.2f}) | "
                  f"{g('d_actprobe').mean():+.2f} ({g('d_actprobe').std():.2f}) | {g('d_safe_lstm').mean():+.2f} ({g('d_safe_lstm').std():.2f}) | "
                  f"{g('fr_vs_actprobe').mean():+.2f} ({g('fr_vs_actprobe').std():.2f}) | [{lo.mean():+.1f}, {hi.mean():+.1f}] | "
                  f"{fr('dra1_frontier'):.2f} / {fr('dra1_sametask'):.2f} / {fr('dra1_pooled'):.2f} / **{fr('dra1_all'):.2f}** |"
                  + (f" (A0 ≤ T in {len(unr)} (fold, group) cells: ε = 0)" if unr and design == "L10" else ""))
        w("")
    w("Undegraded twin, training-episode pre-execution AUROC A0 per (fold, group): " + ", ".join(
        f"{k[0]}|{k[1]} {v:.1f}" for k, v in sorted(R["A0"].items())) + ".")
    w("")
    # ---------------- item 4
    w("## 5. Variance components and predicted task-level 95 % half-widths")
    w("")
    w("From the bootstrap variances of the group's pooled-over-tasks difference (twin + STAC-Single − ActProbe) at S0 = 50 "
      "test scenes × 2 seeds per task: V_task (tasks resampled), V_scene (scenes within task), V_seed (the two seeds "
      "resampled within each scene). σ²_task = T0 (V_task − V_scene), v_scene = T0 (V_scene − V_seed), v_seed = T0 V_seed; "
      "predicted variance of a T-task design with S test scenes × 2 seeds = (σ²_task + (v_scene + v_seed) S0 / S) / T, "
      "half-width = 1.96 √. The prediction assumes the design's tasks are drawn from the same population of tasks and the "
      "prior has the same strength.")
    w("")
    w("| quantity | estimated from | T0 | σ²_task | v_scene | v_seed | observed half-width | 10 × 100 (campaign 9) | 40 × 25 | 40 × 50 | 10 × 50 |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    for g in ("EXACT", "DISPLACED", "ALL40", "L10"):
        for k, lab in (("sametask_rim_minus_actprobe", "same-task q.25"), ("frontier_rim_vs_actprobe", "frontier 3–12 %")):
            v = VC[g][k]
            p = v["pred_halfwidth"]
            w(f"| {lab} | {GRP_LABEL[g]} | {v['T0']} | {v['sigma2_task']:.2f} | {v['v_scene']:.2f} | {v['v_seed']:.2f} | "
              f"{v['observed_halfwidth']:.2f} | {p['10x100']:.2f} | {p['40x25']:.2f} | {p['40x50']:.2f} | {p['10x50']:.2f} |")
    w("")
    w("Extrapolation from fifteen tasks of two suites to forty: σ²_task estimated from 15 tasks has roughly ±37 % relative "
      "standard error (χ² with 14 df), it carries no between-suite heterogeneity beyond the two suites present, and the "
      "EXACT prior's strength does not hold where the scene's fixtures move; the forty-task row of the table uses the "
      "mixture as it is (exact and displaced twins).")
    w("")
    # ---------------- item 5
    c10 = V["c10"]
    st = V["c1_steps"]
    w("## 6. Cost of the designs (GPU 1) and what a forty-task campaign requires")
    w("")
    w(f"Campaign 10's measured rate (read-only from `data/smolvla_nominal/campaign10/episodes.jsonl`; {c10['workers']}): "
      f"{c10['n_ok']} finished episodes in {c10['span_h']:.2f} h = {c10['episodes_per_h']:.0f} episodes/h, "
      f"{c10['env_steps_per_h']:.0f} env steps/h (mean {c10['mean_T']:.0f} steps per episode). {c10['replay_note']}; the "
      "costs below use the env-step rate with campaign-1 mean steps per episode of each suite (" +
      ", ".join(f"{s.replace('libero_', '')} {v['mean_steps']:.0f}" for s, v in st.items()) + ").")
    w("")
    rate = c10["env_steps_per_h"]
    ms = {s: v["mean_steps"] for s, v in st.items()}
    w("| design | episodes | env steps | GPU-1 hours (env-step rate) | hours at campaign 10's episode rate |")
    w("|---|---|---|---|---|")
    designs = [("prepared campaign 9: LIBERO-10, 500 train × 1 + 100 test × 2 per task", {"libero_10": (500, 100)})]
    for tr in (100, 150, 200):
        for te in (25, 50):
            designs.append((f"forty tasks: {tr} train × 1 + {te} test × 2 per task", {s: (tr, te) for s in ms}))
    for name, d in designs:
        eps_ = sum(10 * (tr + 2 * te) for s, (tr, te) in d.items())
        steps = sum(10 * (tr + 2 * te) * ms[s] for s, (tr, te) in d.items())
        w(f"| {name} | {eps_:,} | {steps:,.0f} | {steps / rate:.1f} | {eps_ / c10['episodes_per_h']:.1f} |")
    w("")
    w("What the benchmark's initial scenes vary (per suite: maximum over the suite's tasks; objects from the 50 benchmark "
      "init states, fixtures from the campaign-1 rollouts' recorded scene arrays, noise seed 0, over the 50 inits):")
    w("")
    w("| suite | object xy sd over the 50 inits, mm (max over objects; min–max over tasks) | fixture position sd over inits, mm | seed-0 vs seed-1 fixture displacement, mm (max) | sampler dry check (5 scenes, first task): ran / object xy sd mm / fixture sd mm |")
    w("|---|---|---|---|---|")
    for s in ("libero_10", "libero_spatial", "libero_goal", "libero_object"):
        ob = V["objects_and_sampler"][s]
        tks = list(ob)
        mx = [ob[t]["max_obj_xy_sd_mm"] for t in tks]
        fxs = [V["fixtures"][t]["fix_pos_sd_mm_max"] for t in tks if V["fixtures"].get(t)]
        fxs = [x for x in fxs if x is not None]
        dsp = [V["fixtures"][t]["seed_disp_mm_max"] for t in tks if V["fixtures"].get(t)]
        sd = next((ob[t]["sampler_dry"] for t in tks if "sampler_dry" in ob[t]), None)
        w(f"| {s} | {min(mx):.1f}–{max(mx):.1f} | {(f'{min(fxs):.1f}–{max(fxs):.1f}' if fxs else 'no fixtures')} | "
          f"{max(dsp):.1f} | " + (f"{sd['ok']} / {sd['obj_xy_sd_mm']:.1f} / {f(sd['fix_pos_sd_mm'])}" if sd else "–") + " |")
    w("")
    w("What would have to change for a forty-task campaign 9 (read from the code, nothing changed): "
      "`scripts/c9_sample_scenes.py` `_specs()` returns `nominal_specs(\"libero_10\")` (hard-coded suite) — the scene "
      "definition (`src/aprollout/c9_scene.py`: one seeded hard reset with default robot noise, fixture poses recorded, "
      "fresh env for tasks with property samplers) is suite-independent and ran on the first task of every suite in the "
      "dry check above; `src/aprollout/c9_rollout.py` has `BENCH = \"libero_10\"` (plan, paths, max steps) and the plan "
      "sizes come from `c9_scene.SPLITS` (train 500 / test 100 / reserve 500 per task); the distribution check "
      "(`scripts/c9_compare_dist.py`) and its acceptance tables exist for LIBERO-10 only (c9_prepare.md notes that "
      "libero_spatial's `.pruned_init` skips some `.init` rows: a filter the sampler does not reproduce, to be checked per "
      "suite); `scripts/c9_launch.sh` / LOCK / plan files and the registered rule DR-A1 (LIBERO-10, 100 test scenes per "
      "task) would be amended before any rollout.")
    w("")
    (RUN / "results/method_own/q62_d16_design.md").write_text("\n".join(L) + "\n")
    js = dict(meta=dict(date=R["date"], seconds=R["seconds"], prediction="Q62b (fc4f7e4)", code_commit="f7e0357",
                        results_commit=a.commit, checks=R["checks"]),
              scene_effect=clean(SE), exact=R["exact"], suite_group=R["suite_group"], fixture_disp=R["fixture_disp"],
              same_task={f"{k[0]}|{k[1]}|{k[2]}": clean(v) for k, v in A.items()},
              frontier={f"{k[0]}|{k[1]}|{k[2]}": clean(v) for k, v in FG.items()}, paper=R["paper"],
              gate_rates=R["gate_rates"], rim_info=R["rim_info"], A0={f"{k[0]}|{k[1]}": v for k, v in R["A0"].items()},
              simulation=clean(SIM), variance_components=clean(VC), scene_vary=V,
              q62b_parts={k: v for k, v in parts.items()})
    (RUN / "results/method_own/q62_d16_design.json").write_text(json.dumps(js, indent=1, default=str))
    print("\n".join(L))


if __name__ == "__main__":
    main()
