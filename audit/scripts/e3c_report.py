"""[exp-E3c] Report of the test-fold evaluation (scripts/e3_eval.py RESULT.json) -> results/method_own/eval/e3c_report.md.
Written and tested on the selftest output BEFORE the real run; reads only RESULT.json and the baseline check
(results/method_own/eval/e3c_baseline_check.json); computes nothing new from scores (every number is in RESULT.json).

  python -B scripts/e3c_report.py [--result results/method_own/eval/RESULT.json] [--out results/method_own/eval/e3c_report.md]

Q47 parts are laid out as numbers next to the registered ranges with a MECHANICAL inside / outside flag; the verdict
is the lead's.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
SUITES = ["libero_10", "libero_spatial", "libero_goal", "libero_object"]
SH = {"libero_10": "L10", "libero_spatial": "spatial", "libero_goal": "goal", "libero_object": "object", "mean4": "mean4"}
ROWS = ["all_gbt", "all_stack", "stac_single", "lookup", "actprobe", "actprobe_seedmean", "safe_mlp", "safe_mlp_seedmean",
        "safe_lstm", "safe_lstm_seedmean"]
NAME = {"all_gbt": "all_gbt", "all_stack": "all_stack", "stac_single": "STAC-Single", "lookup": "lookup table",
        "actprobe": "ActProbe (ens)", "actprobe_seedmean": "ActProbe (seed mean)", "safe_mlp": "SAFE-MLP (ens)",
        "safe_mlp_seedmean": "SAFE-MLP (seed mean)", "safe_lstm": "SAFE-LSTM (ens)", "safe_lstm_seedmean": "SAFE-LSTM (seed mean)",
        "gate_timer": "gate + timer (no alarm)"}
VIEWS = [("all", "all test episodes"), ("locked", "locked episodes (never read in development)"),
         ("other", "non-locked episodes"), ("lockfold", "locked folds seen_4 / unseen_4"), ("otherfolds", "folds 0-3")]


def f1(x, s=False):
    if x is None or isinstance(x, str) or (isinstance(x, float) and not math.isfinite(x)):
        return "–"
    return f"{x:+.1f}" if s else f"{x:.1f}"


def ci(c):
    if not c or any(v is None or not math.isfinite(v) for v in c):
        return ""
    return f" [{c[0]:+.1f}, {c[1]:+.1f}]"


def dci(d, key):
    """'+x [scene] [task]' from a dict with key, key_scene_ci, key_task_ci."""
    if key not in d:
        return "–"
    return f"{f1(d[key], True)}{ci(d.get(key + '_scene_ci'))}{ci(d.get(key + '_task_ci'))}"


def incl0(c):
    return c is not None and len(c) == 2 and c[0] <= 0 <= c[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--result", default=str(RUN / "results/method_own/eval/RESULT.json"))
    ap.add_argument("--out", default=str(RUN / "results/method_own/eval/e3c_report.md"))
    ap.add_argument("--check", default=str(RUN / "results/method_own/eval/e3c_baseline_check.json"))
    a = ap.parse_args()
    res = json.loads(Path(a.result).read_text())
    P, REP, FRt, FRP = res["panel"], res["replicate"], res["frontier"], res.get("frontier_pooled", {})
    rows = [r for r in ROWS if r in P]
    L = ["# Test-fold evaluation on our own SmolVLA rollouts: all_gbt / all_stack vs ActProbe, SAFE, STAC-Single ([exp-E3c])", "",
         f"Source: `{a.result}` (scripts/e3_eval.py, token {res['meta']['token']}, {res['meta']['date']}). "
         f"Guards: " + "; ".join(res["meta"].get("guards", [])) + ".", ""]
    if res["meta"].get("resumed"):
        L += ["**The run was resumed after a crash (saved row scores loaded, nothing changed).**", ""]
    ck = Path(a.check)
    if ck.exists():
        c = json.loads(ck.read_text())
        off = c.get("official", {}).get("full", {})
        L += ["## Baseline check (scripts/e3c_verify_baselines.py)", "",
              f"{len(c['checks'])} runs (3 detectors x 10 folds x 3 seeds), structural failures: "
              f"{sum(1 for r in c['checks'] if not all(v for k, v in r.items() if k.endswith(('_equal_fold', '_lengths_equal', '_len_equal', '_finite', 'md5_equal'))))}. "
              "ActProbe full: official test-fold AUROC (released code's taskmax window, q = .25) recomputed from the scores "
              "e3_eval.py loads vs the run's result.json:", "",
              "| fold | seed 0 | seed 1 | seed 2 | max abs diff |", "|---|---|---|---|---|"]
        for f, d in off.items():
            L.append(f"| {f} | " + " | ".join(f"{d[s]['recomputed']:.4f} / {d[s]['result_json']:.4f}" for s in ("seed0", "seed1", "seed2"))
                     + f" | {max(d[s]['absdiff'] for s in d):.1e} |")
        for det in ("safe_mlp", "safe_lstm"):
            o = c.get("official", {}).get(det, {})
            diffs = [x["absdiff"] for d in o.values() for x in d.values()]
            if diffs:
                L.append(f"\n{det}: no test metric is stored; validation full-episode AUROC recomputed vs best_val_auc: "
                         f"{sum(d < 5e-5 for d in diffs)} of {len(diffs)} equal to 4 dp, max |diff| {max(diffs):.1e} points.")
        for det, x in c.get("replicate_cache", {}).items():
            L.append(f"\nreplicate cache {det}: {x['n_keys']} keys, unknown {x['unknown']}, wrong fold {x['wrong_fold']}, "
                     f"missing c2 {x['missing_c2_l10']}, missing c1 test {x['missing_c1_l10_test']}; seed-0 c1 vs J7 stored max |diff| "
                     f"{x['c1_vs_j7_seed0_max_absdiff']:.1e}")
        L.append("")
    L += ["Conventions: same-task = still-running AUROC among rollouts of one task (q = fraction of the suite's step limit); "
          "learned probes tie-snapped at 1e-6 (cv_lib); paper = pooled AUROC at q = .25 (cohort window), + prior = Platt on "
          "val with the task's train failure rate; official = released code's taskmax window. Intervals: [scene] = scenes "
          "resampled within task, [task] = tasks resampled; differences paired per draw; mean4 = mean of the four suites. "
          "ens = seed ensemble (mean per-call score of the 3 seeds); seed mean = mean of the 3 seeds' statistics.", ""]
    # ------------------------------------------------------------------ same-task
    for prot in ("seen", "unseen"):
        L += [f"## Same-task still-running AUROC, {prot} folds, view all", "",
              "| row | " + " | ".join(f"q.25 {SH[s]}" for s in SUITES) + " | q.25 mean4 [scene] [task] | " +
              " | ".join(f"q.50 {SH[s]}" for s in SUITES) + " | q.50 mean4 |", "|---" * 11 + "|"]
        for r in rows:
            v = P[r][prot]["all"]
            m = v.get("mean4", {})
            L.append(f"| {NAME[r]} | " + " | ".join(f1(v.get(s, {}).get("run25")) for s in SUITES) +
                     f" | {f1(m.get('run25'))}{ci(m.get('run25_scene_ci'))}{ci(m.get('run25_task_ci'))} | " +
                     " | ".join(f1(v.get(s, {}).get("run50")) for s in SUITES) + f" | {f1(m.get('run50'))} |")
        L.append("")
        for q in (25, 50):
            L += [f"### Differences, same-task q = .{q}, {prot}, view all (row - reference) [scene] [task]", "",
                  "| row | ref | " + " | ".join(SH[s] for s in SUITES) + " | mean4 |", "|---" * 7 + "|"]
            for r in ("all_gbt", "all_stack", "actprobe", "actprobe_seedmean", "safe_lstm", "safe_mlp"):
                if r not in P:
                    continue
                for rn in ("stac_single", "actprobe", "actprobe_seedmean", "safe_mlp", "safe_lstm", "safe_lstm_seedmean"):
                    if rn == r or (r.startswith(("actprobe", "safe")) and rn != "stac_single"):
                        continue
                    v = P[r][prot]["all"]
                    k = f"d_{rn}_run{q}"
                    if k not in v.get("mean4", {}):
                        continue
                    L.append(f"| {NAME[r]} | {NAME[rn]} | " + " | ".join(dci(v.get(s, {}), k) for s in SUITES) +
                             f" | {dci(v['mean4'], k)} |")
            L.append("")
        pr = [r for r in rows if r in P and "run25_exact" in P[r][prot]["all"].get("mean4", {})]
        if pr:
            L += [f"Tie-snap sensitivity ({prot}, mean4, q .25 / .50, snapped -> exact): " +
                  "; ".join(f"{NAME[r]} {f1(P[r][prot]['all']['mean4']['run25'])} -> {f1(P[r][prot]['all']['mean4']['run25_exact'])}, "
                            f"{f1(P[r][prot]['all']['mean4']['run50'])} -> {f1(P[r][prot]['all']['mean4']['run50_exact'])}" for r in pr), ""]
    # ------------------------------------------------------------------ pooled metric
    for prot in ("seen", "unseen"):
        L += [f"## Pooled paper metric (q = .25), {prot} folds, view all", "",
              "| row | " + " | ".join(SH[s] for s in SUITES) + " | mean4 [scene] [task] | + prior " + " | + prior ".join(SH[s] for s in SUITES) +
              " | + prior mean4 [scene] [task] | official mean4 |", "|---" * 12 + "|"]
        for r in rows:
            v = P[r][prot]["all"]
            m = v.get("mean4", {})
            L.append(f"| {NAME[r]} | " + " | ".join(f1(v.get(s, {}).get("paper")) for s in SUITES) +
                     f" | {f1(m.get('paper'))}{ci(m.get('paper_scene_ci'))}{ci(m.get('paper_task_ci'))} | " +
                     " | ".join(f1(v.get(s, {}).get("paper_prior")) for s in SUITES) +
                     f" | {f1(m.get('paper_prior'))}{ci(m.get('paper_prior_scene_ci'))}{ci(m.get('paper_prior_task_ci'))} | {f1(m.get('paper_official'))} |")
        L += ["", f"Differences ({prot}, mean4) [scene] [task]:", ""]
        for r in ("all_gbt", "all_stack"):
            if r not in P:
                continue
            m = P[r][prot]["all"]["mean4"]
            for rn in ("actprobe", "actprobe_seedmean", "safe_lstm", "safe_mlp", "stac_single"):
                if f"d_{rn}_paper" in m:
                    L.append(f"- {NAME[r]} - {NAME[rn]}: raw {dci(m, f'd_{rn}_paper')}; both with prior {dci(m, f'd_{rn}_paper_prior')}; "
                             f"{r} with prior vs {NAME[rn]} raw {dci(m, f'd_{rn}_paper_prior_vs_paper')}")
        L.append("")
    # ------------------------------------------------------------------ false alarms
    for prot in ("seen", "unseen"):
        L += [f"## Per-task false-alarm spread (alpha .15, q .25; sd / worst over tasks, %), {prot}, view all", "",
              "| row | " + " | ".join(f"{SH[s]} sd / max" for s in SUITES) + " | mean4 sd / max | FPR / TPR mean4 |", "|---" * 7 + "|"]
        for r in rows:
            v = P[r][prot]["all"]
            m = v.get("mean4", {})
            L.append(f"| {NAME[r]} | " + " | ".join(f"{f1(v.get(s, {}).get('far_sd'))} / {f1(v.get(s, {}).get('far_max'))}" for s in SUITES) +
                     f" | {f1(m.get('far_sd'))} / {f1(m.get('far_max'))} | {f1(m.get('fpr'))} / {f1(m.get('tpr'))} |")
        L.append("")
    # ------------------------------------------------------------------ replicates
    L += ["## Matched pairs inside a scene (LIBERO-10 exact replicates, seen folds, q = .25)", ""]
    for b in ("actprobe", "safe_mlp", "safe_lstm"):
        if isinstance(REP.get(b), str):
            L.append(f"- {NAME[b]}: {REP[b]}")
    for view, vname in VIEWS:
        L += [f"### view {view} ({vname})", "",
              "| row | episodes / scenes | matched pairs (within) [scene] [task] | d STAC within [scene] [task] | all pairs | between | within - between [scene] [task] | pairs within | same episodes as STAC |",
              "|---|---|---|---|---|---|---|---|---|"]
        for r in rows:
            x = REP.get(r)
            if not isinstance(x, dict) or view not in x:
                continue
            x = x[view]
            L.append(f"| {NAME[r]} | {x.get('n_eps')} / {x.get('n_scenes')} | {dci(x, 'within25')} | {dci(x, 'd_stac_single_within25')} | "
                     f"{f1(x.get('all25'))} | {f1(x.get('between25'))} | {dci(x, 'w_minus_b25')} | {x.get('within25_pairs')} | {x.get('same_ids_as_stac')} |")
        L.append("")
    x = REP.get("all_gbt", {}).get("all", {}) if isinstance(REP.get("all_gbt"), dict) else {}
    if x:
        L += [f"q = .50, view all: " + "; ".join(f"{NAME[r]} within {dci(REP[r]['all'], 'within50')}, d STAC {dci(REP[r]['all'], 'd_stac_single_within50')}"
                                                for r in rows if isinstance(REP.get(r), dict) and "all" in REP[r]), ""]
    # ------------------------------------------------------------------ frontier
    L += ["## Decision frontier (DR-M5): gate + timer + X alarm, failing-attempt time saved vs realised loss of successes", "",
          "Per suite (folds restricted to the suite; parameters chosen on val, evaluated on test, budgets 1-15 %), mean of the "
          "four suites per bootstrap draw. 'level' = mean of the frontier over realised loss 3-12 % (points of failing time "
          "saved). Differences: mean over 3-12 % (primary), at 5 %, at 10 %, [scene] [task].", ""]
    refs = [("actprobe", "+ActProbe"), ("safe_lstm", "+SAFE-LSTM"), ("stac_single", "+STAC-Single"), ("safe_mlp", "+SAFE-MLP"),
            ("gate_timer", "gate+timer")]
    frows = [r for r in ["all_gbt", "all_stack", "stac_single", "lookup", "actprobe", "actprobe_seedmean", "safe_mlp",
                         "safe_mlp_seedmean", "safe_lstm", "safe_lstm_seedmean", "gate_timer"]]
    for prot in ("seen", "unseen"):
        for view, vname in VIEWS:
            d = FRt.get(prot, {}).get(view)
            if not d:
                continue
            L += [f"### {prot}, view {view} ({vname}): primary (3-12 %)", "",
                  "| row | level | " + " | ".join(f"vs gate+timer{n}" if rn != "gate_timer" else "vs gate+timer" for rn, n in refs) + " | draws used (scene/task) |",
                  "|---" * (len(refs) + 3) + "|"]
            for r in frows:
                m = d.get(r, {}).get("mean4")
                if not m:
                    continue
                cells = []
                for rn, _ in refs:
                    x = m.get(f"vs_{rn}")
                    cells.append(dci(x, "primary") if x and rn != r else "–")
                L.append(f"| {NAME[r]} | {f1(m['level'])} | " + " | ".join(cells) +
                         f" | {m.get('finite_draws_scene')}/{m.get('finite_draws_task')} |")
            L += ["", f"At 5 % / 10 % realised loss ({prot}, {view}):", "",
                  "| row | vs +ActProbe at 5 % | at 10 % | vs +SAFE-LSTM at 5 % | at 10 % | vs +STAC-Single at 5 % | at 10 % |", "|---" * 7 + "|"]
            for r in ("all_gbt", "all_stack", "actprobe", "safe_lstm"):
                m = d.get(r, {}).get("mean4")
                if not m:
                    continue
                cells = []
                for rn in ("actprobe", "safe_lstm", "stac_single"):
                    x = m.get(f"vs_{rn}")
                    cells += [dci(x, "at5"), dci(x, "at10")] if x and rn != r else ["–", "–"]
                L.append(f"| {NAME[r]} | " + " | ".join(cells) + " |")
            if view == "all":
                L += ["", f"Per suite, primary ({prot}, view all):", "",
                      "| row | ref | " + " | ".join(SH[s] for s in SUITES) + " |", "|---" * 6 + "|"]
                for r in ("all_gbt", "all_stack"):
                    for rn in ("actprobe", "safe_lstm", "stac_single", "gate_timer"):
                        L.append(f"| {NAME[r]} | {NAME[rn]} | " + " | ".join(dci(d.get(r, {}).get(s, {}).get(f"vs_{rn}", {}), "primary") for s in SUITES) + " |")
                L += ["", "| row | " + " | ".join(f"level {SH[s]} (max realised loss)" for s in SUITES) + " |", "|---" * 5 + "|"]
                for r in frows:
                    if r in d:
                        L.append(f"| {NAME[r]} | " + " | ".join(
                            f"{f1(d[r].get(s, {}).get('level'))} ({f1(d[r].get(s, {}).get('points', {}).get('coverage'))})" for s in SUITES) + " |")
            L.append("")
    if FRP:
        L += ["### Frontier pooled over the four suites (the original script's definition: 40 tasks in one setting, task draws), view all", "",
              "| protocol | row | level | vs +ActProbe | vs +SAFE-LSTM | vs +STAC-Single | vs gate+timer |", "|---" * 7 + "|"]
        for prot, d in FRP.items():
            for r in ("all_gbt", "all_stack", "stac_single", "actprobe", "safe_mlp", "safe_lstm", "gate_timer"):
                if r not in d:
                    continue
                x = d[r]
                g = lambda rn: (f"{f1(x[f'vs_{rn}']['primary'], True)}{ci(x[f'vs_{rn}']['primary_ci'])}" if f"vs_{rn}" in x else "–")  # noqa: E731
                L.append(f"| {prot} | {NAME[r]} | {f1(x['level'])} | {g('actprobe')} | {g('safe_lstm')} | {g('stac_single')} | {g('gate_timer')} |")
        L.append("")
    # ------------------------------------------------------------------ three views summary
    L += ["## Three views (episode views: all / locked / other; fold views: locked folds / other folds)", "",
          "| quantity | protocol | all | locked eps | other eps | locked folds | folds 0-3 |", "|---" * 7 + "|"]
    for prot in ("seen", "unseen"):
        for r, rn in (("all_gbt", "actprobe"), ("all_gbt", "safe_lstm"), ("all_gbt", "stac_single"), ("all_stack", "actprobe"),
                      ("all_stack", "stac_single"), ("actprobe", "stac_single")):
            if r not in P:
                continue
            L.append(f"| same-task q.25 {NAME[r]} - {NAME[rn]} | {prot} | " +
                     " | ".join(dci(P[r][prot].get(v, {}).get("mean4", {}), f"d_{rn}_run25") for v, _ in VIEWS) + " |")
        for r, rn in (("all_gbt", "actprobe"), ("all_gbt", "safe_lstm"), ("all_gbt", "stac_single"), ("all_stack", "actprobe"),
                      ("all_stack", "stac_single"), ("actprobe", "stac_single")):
            L.append(f"| frontier 3-12 % {NAME[r]} - {NAME[rn]} | {prot} | " +
                     " | ".join(dci(FRt.get(prot, {}).get(v, {}).get(r, {}).get("mean4", {}).get(f"vs_{rn}", {}), "primary") for v, _ in VIEWS) + " |")
        if "all_gbt" in P:
            L.append(f"| paper + prior all_gbt - ActProbe raw | {prot} | " +
                     " | ".join(dci(P["all_gbt"][prot].get(v, {}).get("mean4", {}), "d_actprobe_paper_prior_vs_paper") for v, _ in VIEWS) + " |")
    L += ["", "Matched pairs (within, q .25) difference to STAC-Single by view: " + "; ".join(
        f"{NAME[r]}: " + ", ".join(f"{v} {dci(REP[r][v], 'd_stac_single_within25')}" for v, _ in VIEWS if v in REP[r])
        for r in ("all_gbt", "all_stack", "actprobe", "safe_lstm") if isinstance(REP.get(r), dict)), ""]
    # ------------------------------------------------------------------ Q47
    L += ["## Q47 (predictions.tsv, commit 9033e75): the six parts as numbers", "",
          "Registered ranges copied from the prediction; 'inside' is a mechanical check of the point and the interval "
          "condition as worded (task-level intervals where the prediction says so); the verdict is the lead's.", "",
          "| part | quantity | value [scene] [task] | registered | mechanical |", "|---|---|---|---|---|"]

    def q_row(part, qty, d, key, lo, hi, ci_cond, txt):
        if key not in d:
            L.append(f"| {part} | {qty} | not available | {txt} | – |")
            return
        v, tci = d[key], d.get(key + "_task_ci")
        ok = lo <= v <= hi
        if ci_cond == "incl":
            ok = ok and incl0(tci)
        elif ci_cond == "excl":
            ok = ok and tci is not None and not incl0(tci)
        L.append(f"| {part} | {qty} | {dci(d, key)} | {txt} | {'inside' if ok else 'OUTSIDE'} |")

    m = P.get("all_gbt", {}).get("seen", {}).get("all", {}).get("mean4", {})
    q_row("(a)", "same-task q.25 seen mean4, all_gbt - ActProbe (ens)", m, "d_actprobe_run25", -1, 5, "incl", "-1 to +5, task CI incl. 0")
    q_row("(a)", "same-task q.25 seen mean4, all_gbt - SAFE-LSTM (ens)", m, "d_safe_lstm_run25", -2, 5, "incl", "-2 to +5, task CI incl. 0")
    q_row("(a) seed mean", "all_gbt - ActProbe (seed mean)", m, "d_actprobe_seedmean_run25", -1, 5, "incl", "(as above, seed-mean reference)")
    q_row("(a) seed mean", "all_gbt - SAFE-LSTM (seed mean)", m, "d_safe_lstm_seedmean_run25", -2, 5, "incl", "(as above, seed-mean reference)")
    for prot in ("seen", "unseen"):
        fm = FRt.get(prot, {}).get("all", {}).get("all_gbt", {}).get("mean4", {})
        q_row(f"(b) {prot}", f"frontier 3-12 % {prot} mean4, all_gbt vs ActProbe alarm", fm.get("vs_actprobe", {}), "primary", -2, 4, "incl",
              "-2 to +4, CI incl. 0")
        q_row(f"(b) {prot}", f"frontier 3-12 % {prot} mean4, all_gbt vs STAC-Single alarm", fm.get("vs_stac_single", {}), "primary", 1, 5, "excl",
              "+1 to +5, CI excl. 0")
    q_row("(c)", "paper metric seen mean4, all_gbt with prior - ActProbe (ens, raw)", m, "d_actprobe_paper_prior_vs_paper", -2, 2, None, "within +-2")
    q_row("(c) alt", "all_gbt with prior - ActProbe with prior", m, "d_actprobe_paper_prior", -2, 2, None, "(alternative reading)")
    for r in ("all_gbt", "all_stack", "actprobe", "safe_lstm"):
        x = REP.get(r, {}).get("all", {}) if isinstance(REP.get(r), dict) else {}
        if not x:
            L.append(f"| (d) | matched pairs q.25, {NAME[r]} - STAC-Single | not available | within +-3 | – |")
        else:
            q_row("(d)", f"matched pairs q.25, {NAME[r]} - STAC-Single", x, "d_stac_single_within25", -3, 3, None, "within +-3")
    for prot in ("seen", "unseen"):
        g = lambda v: FRt.get(prot, {}).get(v, {}).get("all_gbt", {}).get("mean4", {}).get("vs_stac_single", {})  # noqa: E731
        for a_, b_, nm in (("lockfold", "otherfolds", "by fold"), ("locked", "other", "by episode")):
            xa, xb = g(a_), g(b_)
            if "primary" in xa and "primary" in xb:
                same = (xa["primary"] > 0) == (xb["primary"] > 0)
                L.append(f"| (e) {prot} | frontier all_gbt vs STAC-Single, locked vs other ({nm}) | {dci(xa, 'primary')} vs {dci(xb, 'primary')} | same sign | {'inside' if same else 'OUTSIDE'} |")
    ma = P.get("actprobe", {}).get("seen", {}).get("all", {}).get("mean4", {})
    if "d_stac_single_run25" in ma:
        v = ma["d_stac_single_run25"]
        L.append(f"| (f) | same-task q.25 seen mean4, ActProbe (ens) - STAC-Single | {dci(ma, 'd_stac_single_run25')} | below 0 | {'inside' if v < 0 else 'OUTSIDE'} |")
    ms = P.get("actprobe_seedmean", {}).get("seen", {}).get("all", {}).get("mean4", {})
    if "d_stac_single_run25" in ms:
        v = ms["d_stac_single_run25"]
        L.append(f"| (f) seed mean | ActProbe (seed mean) - STAC-Single | {dci(ms, 'd_stac_single_run25')} | below 0 | {'inside' if v < 0 else 'OUTSIDE'} |")
    L.append("")
    Path(a.out).write_text("\n".join(L) + "\n")
    print(f"written {a.out}")


if __name__ == "__main__":
    main()
