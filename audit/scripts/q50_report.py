"""[exp-Q50] Writes results/method/q50_task_standardised.md / .json from results/method/q50_repro.json,
q50_feasibility.json and q50_agg.json (tables generated, not transcribed).

  env/bin/python -B scripts/q50_report.py --stamp "$(date '+%F %T %Z')"
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "results/method"
SH = {"pi0_libero": "pi0", "openvla_libero": "OpenVLA", "groot_robocasa": "GR00T", "pi05_robocasa": "pi0.5-S",
      "pi05_robocasa_multistage": "pi0.5-L"}
ROWN = {"gate+timer": "gate + timer", "gate+timer+stack evidence": "stack evidence", "gate+timer+STAC": "STAC-Single",
        "gate+timer+ActProbe": "ActProbe (seed mean)"}
ROWS = list(ROWN)
PAIRS = [("gate+timer+stack evidence", "gate+timer+ActProbe", "stack-ActProbe"),
         ("gate+timer+STAC", "gate+timer+ActProbe", "STAC-ActProbe"),
         ("gate+timer+stack evidence", "gate+timer+STAC", "stack-STAC")]
DETN = {"stack": "stack", "stac": "STAC", "actprobe": "ActProbe"}


def f3(x):
    return f"{x[0]:+.1f} [{x[1]:+.1f}, {x[2]:+.1f}]"


def fd(d):
    return f"{d['point']:+.1f} [{d['lo']:+.1f}, {d['hi']:+.1f}]"


def io(b):
    return "inside" if b else "outside"


def sec_choices():
    return ["## Choices fixed before any standardised number", "",
            "C1-C7 were written at 02:46 (first version of this report, commit 0cbe16f); C8-C10 were fixed in code "
            "(scripts/q50_lib.py, q50_run.py) before the run of 02:51, i.e. before any standardised number; the "
            "coordinator's decision (predictions.tsv commit c8eb8b1, rows Q50 / Q50b) fixed the rest.", "",
            "- C1 Q50 as written: calibration cell = (setting, fold, role, task), role in {val (selection), test}; one numpy "
            "default_rng(seed) per (k, seed) iterates over ALL Q50 cells of all settings and both protocols in sorted key "
            "order; k successes without replacement from the sorted success ids (success = label 0); the same draw for every "
            "detector, every seed of a detector and the control; different k independent (seeds 0-19 each).",
            "- C2 fewer than k + 5 successes: all but 5; <= 5 successes: pooled calibration calls of the other tasks of the same "
            "(setting, fold, role), nothing removed.",
            "- C3 mean / sd (ddof 0) over all per-call scores of the calibration episodes; sd floored at 1e-6 x the sd of all "
            "per-call scores of that detector and seed over val + test of all folds of both protocols of the setting.",
            "- C4 ActProbe = retrained ActProbe 'full', three seeds, each standardised separately, frontier = mean of the "
            "three seeds' curves per bootstrap draw (m_frontier.py --mode test: seed mean, not the ensemble); stack evidence "
            "likewise; STAC-Single one score.",
            "- C5 unchanged m_frontier test procedure on the reduced role lists: per-fold median / IQR normalisation of the "
            "alarm score from the fold's remaining validation calls (positive affine per fold, no effect on any abort); task "
            "list and bootstrap draws (2,000) from the FULL test folds; full bootstrap for every draw.",
            "- C6 gate rates = per-task failure rates of the fold's TRAIN episodes (labels only; untouched by standardisation "
            "or removal; the gate does not use the detector's score level); seen timer = per-task quantile of train + val "
            "success lengths (val loses the removed successes, identically in control and standardised); unseen: no gate, "
            "pooled timer from train successes. The alarm threshold is fcp_tau of the remaining validation successes of "
            "non-gated tasks, on the standardised scale.",
            "- C7 false-alarm rate: m_eval.alarms 'global' (tau from the fold's validation successes, window max q .25, "
            "alpha .15), seed mean; far_sd over tasks with >= 5 test successes; same-task check: run25 (snapped for ActProbe "
            "as m_eval) and exact, standardised against the control on the same episodes.",
            "- C8 Q50b: cell = (setting, fold, task) pooling validation and test roles; one default_rng(seed) per (k, seed) "
            "over ALL Q50b cells (seen folds of all five settings) in sorted key order; draws from the pooled sorted "
            "success ids, each removed from the role it sits in; pooled rule over the other tasks of the same (setting, fold) "
            "(both roles' calibration calls).",
            "- C9 leave-one-out: an episode's statistics are the calls of all successes of its cell except itself (a failing "
            "episode: all successes of the cell); fewer than 2 -> all successes of the other cells of the group (seen: same "
            "setting and fold, both roles; unseen information run: cell (setting, fold, role, task), group (setting, fold, "
            "role)); floor as C3; nothing removed; compared with the registered run (control = raw scores, full sets).",
            "- C10 gate + timer alone uses no score: computed once per draw on the reduced sets and shared by control and "
            "standardised. Q50 / Q50b 'inside' is applied mechanically to the mean over draws; draws inside are counted per "
            "draw.", ""]


def sec_scores(rep):
    L = ["## Step 1: saved scores", "",
         "- Stack (stack_shrunk), 3 seeds, per call, val and test of every fold of both protocols, all five settings: "
         "scratch/m0/eval_scores/test_ec64ef7/stack_shrunk/<B>/<fold>_s<seed>.pkl, scores[role][id] = (composed score with "
         "prior, EVIDENCE without prior); the evidence (index 1) is what m_frontier.py's 'stack evidence' alarm uses.",
         "- STAC-Single: training-free 'stac_cumsum', per call, val_ and test files of results/audit_CV/baselines/<B>/<fold>/.",
         "- Retrained ActProbe 'full', seeds 0-2, per call, val_ and test files of the audit runs (src/method/data.load_saved; "
         "all provenance records valid). The existing frontier analysis uses the SEED MEAN of the three seeds' frontier curves.",
         "- results/method/eval/results.pkl holds metrics, not per-call scores.", "",
         "## Step 2: reproduction (no standardisation, no removal)", "",
         f"Curves against scratch/m0/frontier_test_results.pkl: max |difference| {rep['max_abs_diff_curves_vs_saved_pkl']:.1e}; "
         f"against results/method/frontier_test_posthoc.csv ({rep['n_csv_values']} values): {rep['max_abs_diff_vs_csv']:.1e}; "
         f"fpr / far_sd / same-task AUROC against results/method/eval/results.pkl: {rep['max_abs_diff_panel_vs_results_pkl']:.1e}. "
         "gate + timer alone computed with the same building blocks (not a row of the test mode).", ""]
    for prot in ("seen", "unseen"):
        lv = rep["levels"][prot]
        L += [f"### {prot} (registered)", "", "| row | mean of 5 | " + " | ".join(SH.values()) + " |", "|---|---|" + "---|" * 5]
        for n in ROWS:
            L.append(f"| {ROWN[n]} | {lv[n]['mean']:.1f} | " + " | ".join(f"{lv[n]['per_setting'][b]:.1f}" for b in SH) + " |")
        L += ["", "| difference | 3-12 % mean [task 95 %] | at 5 % | at 10 % | per setting (3-12 %) |", "|---|---|---|---|---|"]
        for A, B, lab in PAIRS:
            d = rep["diffs"][f"{prot}|{A}-{B}"]
            m = d["mean"]
            L.append(f"| {lab} | {f3(m['mean3_12'])} | {f3(m['at5'])} | {f3(m['at10'])} | "
                     + "; ".join(f"{SH[b]} {f3(x['mean3_12'])}" for b, x in d["per_setting"].items()) + " |")
        L += ["", "fpr at 15 % target / far_sd / same-task AUROC q .25 (seed mean), mean of 5: " + "; ".join(
            f"{DETN[det]} " + " / ".join(f"{sum(rep['panel'][f'{b}|{prot}|{det}']['mine'][k] for b in SH) / 5:.1f}"
                                         for k in ("fpr", "far_sd", "run25")) for det in ("stack", "stac", "actprobe")), ""]
    return L


def sec_feas(fea):
    L = ["## Feasibility of the calibration cells (counts; computed before any standardised number)", "",
         "| setting | protocol | role | folds | cells | episodes / cell | successes / cell |", "|---|---|---|---|---|---|---|"]
    for key, v in fea["episodes"].items():
        b, prot, role = key.split("|")
        L.append(f"| {SH[b]} | {prot} | {role} | {v['n_folds']} | {v['n_cells']} | {v['eps_median']:.0f} [{v['eps_min']}-{v['eps_max']}] | "
                 f"{v['succ_median']:.0f} [{v['succ_min']}-{v['succ_max']}] |")
    L += ["", "Q50 cells (per role) by rule; UNDEFINED = pooled cell whose (setting, fold, role) has no calibrated task:", "",
          "| setting | protocol | role | k | cells | full k | all-but-5 | pooled | UNDEFINED | mean n_cal | removed |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, v in fea["summary"].items():
        b, prot, role, k = key.split("|")
        L.append(f"| {SH[b]} | {prot} | {role} | {k[1:]} | {v['n_cells']} | {v['full_k']} | {v['all_but_5']} | "
                 f"{v['pooled_other_tasks']} | {v['pooled_rule_undefined']} | {v['n_cal_mean']:.1f} | {v['n_removed']} |")
    L += ["", "On seen folds the Q50 rule is undefined for every validation cell of OpenVLA and pi0.5-L (<= 5 successes in every "
          "task and fold) and k = 10 is reached nowhere outside GR00T; hence Q50 seen parts are 'not evaluable as written' "
          "and the seen protocol was re-registered as Q50b (pooled cell) before any standardised number.", ""]
    return L


def mm(x):
    return f"{x['mean']:.1f} ({x['min']:.1f}-{x['max']:.1f})"


def dcell(d):
    return (f"{d['mean']:+.1f} ({d['min']:+.1f} to {d['max']:+.1f}) [{d['draw0']['lo']:+.1f}, {d['draw0']['hi']:+.1f}] "
            f"{{{d['mean_lo']:+.1f}, {d['mean_hi']:+.1f}; {d['n_incl0']}/{len(d['values'])}; pos {d['n_pos']}}}")


def sec_config(A, rep, design, prot, ks, title):
    L = [f"## {title}", ""]
    cfgs = [(k, A.get(f"{design}|{prot}|{k}")) for k in ks]
    cfgs = [(k, c) for k, c in cfgs if c]
    if not cfgs:
        return L + ["(no jobs)", ""]
    settings = cfgs[0][1]["settings"]
    regl = rep["levels"][prot]
    reg_lv = {r: (regl[r]["mean"] if len(settings) == 5 else regl[r]["per_setting"][settings[0]]) for r in ROWS}
    L += [f"Settings: {', '.join(SH[b] for b in settings)}. Frontier levels (3-12 % mean), mean over draws (min-max):", "",
          "| k | condition | removed val / test (mean over draws) | " + " | ".join(ROWN[r] for r in ROWS) + " |", "|---|---|---|" + "---|" * 4,
          "| – | registered | 0 / 0 | " + " | ".join(f"{reg_lv[r]:.1f}" for r in ROWS) + " |"]
    for k, c in cfgs:
        rm = c["n_removed_total"]
        for cond, lab in (("control", "control"), ("std", "standardised")):
            L.append(f"| {k} | {lab} | {rm['val']:.0f} / {rm['test']:.0f} | " + " | ".join(mm(c["cond"][cond]["level"][r]) for r in ROWS) + " |")
    L += ["", "Differences, 3-12 % mean: mean over draws (min to max) [task interval of draw 0] {mean interval bounds; draws "
          "whose interval includes 0; draws positive}:", "", "| k | condition | " + " | ".join(p[2] for p in PAIRS) + " |",
          "|---|---|---|---|---|"]
    rd = {lab: (rep["diffs"][f"{prot}|{A_}-{B_}"]["mean"]["mean3_12"] if len(settings) == 5
                else rep["diffs"][f"{prot}|{A_}-{B_}"]["per_setting"][settings[0]]["mean3_12"]) for A_, B_, lab in PAIRS}
    L.append("| – | registered | " + " | ".join(f3(rd[p[2]]) for p in PAIRS) + " |")
    for k, c in cfgs:
        for cond, lab in (("control", "control"), ("std", "standardised")):
            L.append(f"| {k} | {lab} | " + " | ".join(dcell(c["cond"][cond]["diff"][p[2]]["m"]) for p in PAIRS) + " |")
    L += ["", "At 5 % / at 10 % realised loss (mean over draws; draw-0 interval):", "", "| k | condition | " + " | ".join(p[2] for p in PAIRS) + " |",
          "|---|---|---|---|---|"]
    for k, c in cfgs:
        for cond, lab in (("control", "control"), ("std", "standardised")):
            cells = []
            for p in PAIRS:
                d5, d10 = c["cond"][cond]["diff"][p[2]]["a5"], c["cond"][cond]["diff"][p[2]]["a10"]
                cells.append(f"{d5['mean']:+.1f} [{d5['draw0']['lo']:+.1f}, {d5['draw0']['hi']:+.1f}] / "
                             f"{d10['mean']:+.1f} [{d10['draw0']['lo']:+.1f}, {d10['draw0']['hi']:+.1f}]")
            L.append(f"| {k} | {lab} | " + " | ".join(cells) + " |")
    if len(settings) > 1:
        L += ["", "Per setting, stack - ActProbe 3-12 % (mean over draws (min to max); draws positive) and levels stack / ActProbe:", ""]
        for k, c in cfgs:
            for cond, lab in (("control", "control"), ("std", "standardised")):
                C = c["cond"][cond]
                L.append(f"- k = {k}, {lab}: " + "; ".join(
                    f"{SH[b]} {C['diff_setting']['stack-ActProbe'][b]['mean']:+.1f} ({C['diff_setting']['stack-ActProbe'][b]['min']:+.1f} to "
                    f"{C['diff_setting']['stack-ActProbe'][b]['max']:+.1f}; {C['diff_setting']['stack-ActProbe'][b]['n_pos']}/{c['n_draws']}) "
                    f"{C['level_setting']['gate+timer+stack evidence'][b]['mean']:.1f} / {C['level_setting']['gate+timer+ActProbe'][b]['mean']:.1f}"
                    for b in settings))
        L.append("- registered: " + "; ".join(
            f"{SH[b]} {rep['diffs'][f'{prot}|gate+timer+stack evidence-gate+timer+ActProbe']['per_setting'][b]['mean3_12'][0]:+.1f} "
            f"{regl['gate+timer+stack evidence']['per_setting'][b]:.1f} / {regl['gate+timer+ActProbe']['per_setting'][b]:.1f}" for b in settings))
    L += ["", "False-alarm rate on successes at the 15 % target (fpr) / per-task sd (far_sd), mean of settings, mean over draws "
          "(fpr range); same-task check = max |run25 standardised - control| over draws, settings, detectors:", "",
          "| k | condition | " + " | ".join(f"{DETN[d]} fpr / far_sd" for d in ("stack", "stac", "actprobe")) + " | same-task check snapped / exact | cells full k / all-but-5 / pooled | floor hits |",
          "|---|---|---|---|---|---|---|---|"]
    regp = {d: [rep["panel"][f"{b}|{prot}|{d}"]["mine"] for b in settings] for d in ("stack", "stac", "actprobe")}
    L.append("| – | registered | " + " | ".join(
        f"{sum(x['fpr'] for x in regp[d]) / len(settings):.1f} / {sum(x['far_sd'] for x in regp[d]) / len(settings):.1f}"
        for d in ("stack", "stac", "actprobe")) + " | – | – | – |")
    for k, c in cfgs:
        kt = c["kinds_total"]
        for cond, lab in (("control", "control"), ("std", "standardised")):
            P = c["cond"][cond]["panel"]
            chk = c["same_task_check_max_abs"] if cond == "std" else None
            L.append(f"| {k} | {lab} | " + " | ".join(
                f"{P[d]['fpr']['mean']:.1f} ({P[d]['fpr']['min']:.1f}-{P[d]['fpr']['max']:.1f}) / {P[d]['far_sd']['mean']:.1f}"
                for d in ("stack", "stac", "actprobe")) + " | "
                + (f"{chk['run25']:.2e} / {chk['run25_exact']:.2e}" if chk else "–") + " | "
                + f"{kt.get('full_k', 0)} / {kt.get('all_but_5', 0)} / {kt.get('pooled_other_tasks', 0)} | "
                + (str(c["n_floor"]) if cond == "std" else "–") + " |")
    # cells per setting / role at the first listed k
    L += ["", "Cells by rule per setting (and role), removed episodes val / test, evaluated episodes val / test (summed over folds; "
          + ("draw 0; under the pooled cell the val / test split of the removals varies by draw, " if design == "q50b" else "draw 0; ")
          + "the total removed is the same in every draw: " + ", ".join(f"k = {k}: {c['n_removed_same_every_draw']}" for k, c in cfgs) + "):", ""]
    for k, c in cfgs:
        L.append(f"- k = {k}: " + "; ".join(
            f"{SH[b]} " + ", ".join(f"{kk.replace('pooled|', '').replace('pooled_other_tasks', 'pooled').replace('all_but_5', 'all-but-5').replace('full_k', 'full k')} {v}"
                                   for kk, v in sorted(c["kinds_by_role"][b].items()))
            + f" (of {c['n_cells'][b]}; calibrated per task {100 * (1 - c['kinds'][b].get('pooled_other_tasks', 0) / c['n_cells'][b]):.0f} %); "
              f"removed {c['n_removed'][b]['val']} / {c['n_removed'][b]['test']}; evaluated {c['n_eval'][b]['val']} / {c['n_eval'][b]['test']}"
            for b in settings))
    k0, c0 = cfgs[0]
    pooled = {b: v for b, v in c0["pooled_cells"].items() if v}
    if pooled:
        L += ["", f"Cells under the pooled rule (k = {k0}; the same at every k of this table where listed in the json): " + "; ".join(
            f"{SH[b]}: " + ", ".join(x.split("|", 1)[1] for x in v) for b, v in pooled.items())]
    L += ["", "Level change against the control of the same draw (standardised - control), mean over draws (min-max): " + "; ".join(
        f"k = {k}: " + ", ".join(f"{ROWN[r]} {c['level_change_vs_control'][r]['mean']:+.1f} ({c['level_change_vs_control'][r]['min']:+.1f} to "
                                 f"{c['level_change_vs_control'][r]['max']:+.1f})" for r in ROWS[1:]) for k, c in cfgs), ""]
    return L


def sec_loo(A, rep):
    L = ["## Leave-one-out standardisation (Q50b (g) on seen folds; unseen = information only), nothing removed", ""]
    for prot in ("seen", "unseen"):
        c = A.get(f"loo|{prot}|0")
        if not c:
            continue
        S, C = c["cond"]["std"], c["cond"]["control"]
        L += [f"### {prot} (cell = {'setting, fold, task (val + test)' if prot == 'seen' else 'setting, fold, role, task'})", "",
              "| row | registered | leave-one-out | " + " | ".join(f"{SH[b]} reg / loo" for b in c["settings"]) + " |",
              "|---|---|---|" + "---|" * len(c["settings"])]
        for r in ROWS:
            L.append(f"| {ROWN[r]} | {C['level'][r]['mean']:.1f} | {S['level'][r]['mean']:.1f} | " + " | ".join(
                f"{C['level_setting'][r][b]['mean']:.1f} / {S['level_setting'][r][b]['mean']:.1f}" for b in c["settings"]) + " |")
        L += ["", "| difference | registered 3-12 % | leave-one-out 3-12 % | at 5 % / 10 % (loo) | per setting (loo) |", "|---|---|---|---|---|"]
        for p in PAIRS:
            dS, dC = S["diff"][p[2]], C["diff"][p[2]]
            L.append(f"| {p[2]} | {fd(dC['m']['draw0'])} | {fd(dS['m']['draw0'])} | {fd(dS['a5']['draw0'])} / {fd(dS['a10']['draw0'])} | "
                     + "; ".join(f"{SH[b]} {fd(S['diff_setting'][p[2]][b]['draw0'])}" for b in c["settings"]) + " |")
        L += ["", "fpr / far_sd (mean of settings), registered -> leave-one-out: " + "; ".join(
            f"{DETN[d]} {C['panel'][d]['fpr']['mean']:.1f} / {C['panel'][d]['far_sd']['mean']:.1f} -> "
            f"{S['panel'][d]['fpr']['mean']:.1f} / {S['panel'][d]['far_sd']['mean']:.1f}" for d in ("stack", "stac", "actprobe"))
            + f". Same-task AUROC change (max |loo - registered|; leave-one-out is not one affine map per task, so it can move): "
              f"snapped {c['same_task_check_max_abs']['run25']:.2f}, exact {c['same_task_check_max_abs']['run25_exact']:.2f}; "
              "run25 registered -> loo (mean of settings): " + "; ".join(
                  f"{DETN[d]} {C['panel'][d]['run25']['mean']:.1f} -> {S['panel'][d]['run25']['mean']:.1f}" for d in ("stack", "stac", "actprobe"))
            + ". Episodes on the fallback (fewer than 2 other successes in the cell): " + ", ".join(
                f"{SH[b]} {v}" for b, v in c["n_fallback_episodes"].items()) + f"; floor hits {c['n_floor']}.", ""]
    return L


def sec_tables(T):
    L = ["## Q50 at k = 10 (as written; value = mean over 20 draws, inside / outside mechanically)", "",
         "| part | value | min to max | registered range | inside | draws inside | reference |", "|---|---|---|---|---|---|---|"]
    for r in T["q50_k10"]:
        if r["part"] == "b":
            L.append(f"| (b) {r['what']} | {r['value']:+.1f} | {r['min']:+.1f} to {r['max']:+.1f} | {r['registered']} | "
                     f"mean: {io(r['inside_mean'])}; positive {r['n_pos']}/{r['n_draws']}: {io(r['inside_pos'])} | "
                     f">= +2: {r['draws_ge2']}/{r['n_draws']} | control {r['control_mean']:+.1f}; draw-0 interval "
                     f"[{r['draw0']['lo']:+.1f}, {r['draw0']['hi']:+.1f}]; intervals including 0: {r['n_incl0']}/{r['n_draws']} |")
        else:
            info = r.get("groot_seen_info", {})
            txt = ""
            if "mean" in info and "n_pos" in info:
                txt = (f"GR00T seen only (information): {info['mean']:+.1f} ({info['min']:+.1f} to {info['max']:+.1f}), positive "
                       f"{info['n_pos']}/{info['n_draws']}, intervals including 0 {info['n_incl0']}/{info['n_draws']}")
            elif "mean" in info:
                txt = f"GR00T seen only (information): {info['mean']:+.1f} ({info['min']:+.1f} to {info['max']:+.1f})"
            elif info:
                txt = f"GR00T seen only (information): stack - ActProbe {info['sign_stack_ap_mean']:+.1f} (one setting)"
            L.append(f"| ({r['part']}) | – | – | as registered | {r['status']} | – | {txt} |")
    L += ["", "## Q50b at k = 5 (value = mean over 20 draws, inside / outside mechanically; (g) one deterministic run)", "",
          "| part | value | min to max | registered range | inside | draws inside |", "|---|---|---|---|---|---|"]
    for r in T["q50b_k5"]:
        p = r["part"]
        if p == "a":
            L.append(f"| (a) stack - ActProbe, mean of 5 | {r['value']:+.1f} | {r['min']:+.1f} to {r['max']:+.1f} | {r['registered']} | "
                     f"mean: {io(r['inside_mean'])}; positive {r['n_pos']}/{r['n_draws']}: {io(r['inside_pos'])}; interval excluding 0 "
                     f"{r['n_excl0']}/{r['n_draws']}: {io(r['inside_excl'])} | >= +3: {r['draws_ge3']}/{r['n_draws']} (draw-0 interval "
                     f"[{r['draw0']['lo']:+.1f}, {r['draw0']['hi']:+.1f}]) |")
        elif p == "f":
            L.append(f"| (f) settings with positive stack - ActProbe | {r['value']} of 5 ("
                     + ", ".join(f"{SH[b]} {v:+.1f}" for b, v in r["per_setting"].items()) + f") | – | {r['registered']} | "
                     f"{io(r['inside_mean'])} | draws with >= 4 positive: {r['draws_inside']}/{r['n_draws']} |")
        elif p == "g":
            L.append(f"| (g) leave-one-out, stack - ActProbe, mean of 5 | {r['value']:+.1f} [{r['interval'][0]:+.1f}, {r['interval'][1]:+.1f}] "
                     f"| – | {r['registered']} | {io(r['inside_mean'])} | – (registered unstandardised {r['registered_unstd']:+.1f}) |")
        else:
            name = {"c": "(c) STAC - ActProbe", "d": "(d) drop of ActProbe's level - drop of stack's (vs control)",
                    "e": "(e) stack - STAC"}[p]
            L.append(f"| {name} | {r['value']:+.1f} | {r['min']:+.1f} to {r['max']:+.1f} | {r['registered']} | "
                     f"{io(r['inside_mean'])} | {r['draws_inside']}/{r['n_draws']} |")
    return L + [""]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stamp", required=True)
    a = ap.parse_args()
    rep = json.loads((OUT / "q50_repro.json").read_text())
    fea = json.loads((OUT / "q50_feasibility.json").read_text())
    A = json.loads((OUT / "q50_agg.json").read_text())
    L = ["# Q50 / Q50b: per-task standardisation from k successes on ActProbe's released data (evaluation of commit ec64ef7)",
         "", f"[exp-Q50], written {a.stamp}. Scripts: scripts/q50_lib.py, q50_repro.py, q50_feasibility.py, q50_run.py, "
         "q50_aggregate.py, q50_report.py. Every number: results/method/q50_task_standardised.json (aggregate of "
         "scratch/q50/jobs/; also q50_repro.json, q50_feasibility.json, q50_agg.json). Post hoc on test folds evaluated "
         "once; promotes nothing.", "",
         "## Status", "",
         "02:47: stopped before any standardised number (seen calibration cells too small; first version, commit 0cbe16f). "
         "The coordinator then registered (predictions.tsv commit c8eb8b1): Q50 as written on the UNSEEN protocol of all "
         "settings (k = 5, 10, 20) and on GR00T seen (k = 10; information); Q50 (a), (c)-(f) 'not evaluable as written'; "
         "Q50b = seen protocol with a pooled (setting, fold, task) cell, k = 5 primary (3 and 10 too), and (g) leave-one-out "
         "standardisation without removal. This version reports those runs (started 02:51, run log logs/method/q50_run.log).", ""]
    L += sec_choices() + sec_scores(rep) + sec_feas(fea)
    L += sec_tables(A["tables"])
    L += sec_config(A, rep, "q50b", "seen", (5, 3, 10), "Q50b: seen protocol, pooled cell (setting, fold, task), all five settings")
    L += sec_config(A, rep, "q50", "unseen", (10, 5, 20), "Q50 as written: unseen protocol, cell (setting, fold, role, task), all five settings")
    L += sec_config(A, rep, "q50", "seen", (10,), "Q50 as written: seen protocol, GR00T only (information)")
    L += sec_loo(A, rep)
    L += ["## Caveats", "",
          "- Few-shot protocol using outcome labels: the calibration successes of a task come from that task's own "
          "validation / test episodes of the fold (k known successes of every task are needed before monitoring).",
          "- Post hoc on test folds evaluated once (Q50 registered 02:37, Q50b 02:47, both before any standardised number).",
          "- Episodes per task and role: seen val 5-7 (GR00T 23-24), seen test 9-10 (GR00T 38-41), unseen val 15-16 (GR00T "
          "59-61), unseen test 48-50 (GR00T 193-201). Too few successes per task for k = 10 or 20 under the per-role cell: every "
          "seen setting except GR00T (and GR00T at k = 20); unseen validation cells at k = 10 below k + 5 successes: pi0 28 / 40, "
          "OpenVLA 40 / 40, GR00T 10 / 110, pi0.5-S 90 / 120, pi0.5-L 20 / 20. Under the pooled Q50b cell the shares are in the "
          "Q50b section.",
          "- Removal: on seen folds the removed calibration successes come out of the small validation part (where the threshold "
          "and the rule parameters are chosen) and of the test part; compare standardised rows with the control of the same draw.",
          "- Frontiers do not always cover 3-12 % in small settings (held flat beyond the largest realised loss); draw-0 coverage "
          "per setting, row and condition is in the json.",
          "- Task-level intervals of the frontier differences are percentile intervals of the whole procedure re-run per "
          "bootstrap draw (selection repeated); they need not be centred on the point estimate (e.g. leave-one-out seen, "
          "stack - ActProbe +1.5 with [+0.9, +6.6]).",
          "- One pi0 / OpenVLA task (task_8; 0-1 successes per fold and role) and two pi0.5-L tasks are never calibrated per "
          "task (pooled rule; listed in each section); on leave-one-out seen 79 pi0 episodes use the fallback.",
          "- Draws: the Q50 stream runs over all Q50 cells of both protocols, so the unseen draws of Q50 do not depend on the seen "
          "rule; Q50b has its own stream.",
          "- The planned-analysis note of Q50 quoted the Table-1 frontier (Q43) as the unstandardised reference; the coordinator "
          "corrected it in the outcome column (commit c8eb8b1); the registered reference used here is the ec64ef7 run (Step 2)."]
    (OUT / "q50_task_standardised.md").write_text("\n".join(L) + "\n")
    js = dict(status="complete: Q50 (unseen all settings k 5/10/20; GR00T seen k 10 information), Q50b (seen, pooled cell, "
                     "k 3/5/10), leave-one-out (seen, unseen)", written=a.stamp, reproduction=rep,
              feasibility=dict(episodes=fea["episodes"], summary=fea["summary"]), results=A)
    (OUT / "q50_task_standardised.json").write_text(json.dumps(js, indent=1, default=float))


if __name__ == "__main__":
    main()
