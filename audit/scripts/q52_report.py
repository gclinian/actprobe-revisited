"""[exp-Q50] Q52: reproduction checks, ensemble-reference tables and the Q52 table from scratch/q52/jobs/*.pkl.
Writes results/method/q52_ensemble_reference.md / .json (tables generated, not transcribed).

  env/bin/python -B scripts/q52_report.py --stamp "$(date '+%F %T %Z')"
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import argparse  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import pickle  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import q50_lib as L  # noqa: E402

RUN = L.RUN
OUT = RUN / "results/method"
SH = L.SHORT
NINE = [(b, p) for b in L.SETTINGS for p in L.PROTOCOLS if not (b == "pi05_robocasa_multistage" and p == "unseen")]
AP, ST, STAC, GT = "gate+timer+ActProbe", "gate+timer+stack evidence", "gate+timer+STAC", "gate+timer"
MCOL = {"paper": 0, "run25": 2}


def iv(x):
    x = np.asarray(x)
    x = x[np.isfinite(x)]
    return (float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))) if len(x) else (float("nan"), float("nan"))


def load():
    J = {}
    for p in (RUN / "scratch/q52/jobs").glob("*.pkl"):
        with open(p, "rb") as f:
            r = pickle.load(f)
        J[(r["setting"], r["protocol"])] = r
    assert len(J) == 10
    return J


# ------------------------------------------------------------------------------------------- reproduction
def reproduction(J):
    with open(RUN / "scratch/m0/frontier_test_results.pkl", "rb") as f:
        sv = {(r["setting"], r["protocol"]): r for r in pickle.load(f)}
    with open(OUT / "eval/results.pkl", "rb") as f:
        ev = {(r["setting"], r["protocol"]): r for r in pickle.load(f)}
    g5, g10 = int(np.argmin(np.abs(L.MF.GRID - 5))), int(np.argmin(np.abs(L.MF.GRID - 10)))
    d_fr = 0.0
    for c, r in J.items():
        for row in (AP, ST, STAC):
            C = sv[c]["curves"][row]
            for key, vec in (("m", C.mean(1)), ("a5", C[:, g5]), ("a10", C[:, g10])):
                d_fr = max(d_fr, float(np.max(np.abs(r["frontier"]["mean"][row][key] - vec))))
    nm = {"actprobe": "actprobe", "stack": "stack_shrunk"}
    d_pt, d_pt_ens, d_dr, d_al = 0.0, 0.0, 0.0, 0.0
    for c, r in J.items():
        V = ev[c]["views"]["all"]
        for name in ("actprobe", "stack"):
            for k in ("paper", "paper_ev", "run25", "run50"):
                d_pt = max(d_pt, abs(r["auroc"][name]["mean"][k] - V["auroc"][nm[name]]["mean"][k]))
                d_pt_ens = max(d_pt_ens, abs(r["auroc"][name]["ens"][k] - V["auroc"][nm[name]]["ens"][k]))
            for wn in ("episodes", "tasks"):
                a, b_ = r["draws"][name]["mean"][wn], V["draws"][nm[name]][wn]
                d_dr = max(d_dr, float(np.nanmax(np.abs(a - b_))))
                assert np.array_equal(np.isnan(a), np.isnan(b_))
            for k, v in V["alarms"][nm[name]].items():
                d_al = max(d_al, abs(r["alarms"][name]["mean"][k] - v) if np.isfinite(v) else 0.0)
    # registered differences (means.csv) recomputed
    reg = {}
    rows = list(csv.DictReader((OUT / "eval/means.csv").open()))
    d_means = 0.0
    for gname, cells in (("seen mean (5)", [(b, "seen") for b in L.SETTINGS]), ("unseen mean (5)", [(b, "unseen") for b in L.SETTINGS]),
                         ("nine Table-1 cells", NINE)):
        for mk in ("paper", "run25"):
            mine = auroc_diff(J, cells, mk, ("stack", "mean"), ("actprobe", "mean"))
            r_ = next(x for x in rows if x["view"] == "all" and x["group"] == gname and x["variant"] == "stack_shrunk"
                      and x["reference"] == "actprobe" and x["metric"] == mk)
            ref = (float(r_["diff"]), float(r_["task_lo"]), float(r_["task_hi"]))
            d_means = max(d_means, max(abs(a - b_) for a, b_ in zip(mine, ref)))
            reg[f"{gname}|{mk}"] = dict(mine=mine, means_csv=ref)
    return dict(max_abs_frontier_vs_saved_curves=d_fr, max_abs_auroc_points_seed_mean_vs_results_pkl=d_pt,
                max_abs_auroc_points_ensemble_vs_results_pkl=d_pt_ens, max_abs_auroc_draws_vs_results_pkl=d_dr,
                max_abs_alarms_seed_mean_vs_results_pkl=d_al, max_abs_means_csv=d_means, registered=reg)


# ----------------------------------------------------------------------------------------------- contrasts
def auroc_diff(J, cells, mk, A, B):
    """point = mean over cells of A - B (A, B = (detector, 'mean' | 'ens')); task interval from the paired draws."""
    j = MCOL[mk]
    pt = float(np.mean([J[c]["auroc"][A[0]][A[1]][mk] - J[c]["auroc"][B[0]][B[1]][mk] for c in cells]))
    dd = np.mean([J[c]["draws"][A[0]][A[1]]["tasks"][:, j] - J[c]["draws"][B[0]][B[1]]["tasks"][:, j] for c in cells], 0)
    lo, hi = iv(dd)
    return (pt, lo, hi)


def fr_diff(J, cells, A, B):
    """A, B = (row, 'mean' | 'ens'); per-draw vectors averaged over cells; task interval from draws 1..N."""
    out = {}
    for key in ("m", "a5", "a10"):
        v = np.mean([J[c]["frontier"][A[1]][A[0]][key] - J[c]["frontier"][B[1]][B[0]][key] for c in cells], 0)
        lo, hi = L.P.interval(v[1:])
        out[key] = (float(v[0]), float(lo), float(hi))
    return out


def level(J, cells, row, agg):
    return float(np.mean([J[c]["frontier"][agg][row]["m"][0] for c in cells]))


CONTRASTS = [("stack (seed mean) - ActProbe (seed mean) [registered]", (ST, "mean"), (AP, "mean"), ("stack", "mean"), ("actprobe", "mean")),
             ("stack (seed mean) - ActProbe (ens)", (ST, "mean"), (AP, "ens"), ("stack", "mean"), ("actprobe", "ens")),
             ("stack (ens) - ActProbe (ens)", (ST, "ens"), (AP, "ens"), ("stack", "ens"), ("actprobe", "ens"))]


def f3(x):
    return f"{x[0]:+.1f} [{x[1]:+.1f}, {x[2]:+.1f}]"


def io(b):
    return "inside" if b else "outside"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stamp", required=True)
    a = ap.parse_args()
    J = load()
    rep = reproduction(J)
    res = dict(levels={}, frontier={}, same_task={}, pooled={}, alarms={})
    for prot in L.PROTOCOLS:
        cells = [(b, prot) for b in L.SETTINGS]
        res["levels"][prot] = {f"{row}|{agg}": dict(mean=level(J, cells, row, agg),
                                                     per_setting={b: float(J[(b, prot)]["frontier"][agg][row]["m"][0]) for b in L.SETTINGS})
                               for row in (GT, AP, ST, STAC) for agg in ("mean", "ens") if not (row == GT and agg == "ens")}
        res["frontier"][prot] = {lab: dict(mean=fr_diff(J, cells, A, B), per_setting={b: fr_diff(J, [(b, prot)], A, B) for b in L.SETTINGS})
                                 for lab, A, B, _, _ in CONTRASTS}
        res["frontier"][prot]["ActProbe (ens) - ActProbe (seed mean)"] = dict(
            mean=fr_diff(J, cells, (AP, "ens"), (AP, "mean")), per_setting={b: fr_diff(J, [(b, prot)], (AP, "ens"), (AP, "mean")) for b in L.SETTINGS})
        res["frontier"][prot]["stack (ens) - stack (seed mean)"] = dict(
            mean=fr_diff(J, cells, (ST, "ens"), (ST, "mean")), per_setting={b: fr_diff(J, [(b, prot)], (ST, "ens"), (ST, "mean")) for b in L.SETTINGS})
        res["same_task"][prot] = {lab: dict(mean=auroc_diff(J, cells, "run25", A2, B2),
                                            per_setting={b: auroc_diff(J, [(b, prot)], "run25", A2, B2) for b in L.SETTINGS})
                                  for lab, _, _, A2, B2 in CONTRASTS}
        res["same_task"][prot]["values"] = {f"{d}|{agg}": dict(mean=float(np.mean([J[c]["auroc"][d][agg]["run25"] for c in cells])),
                                                               per_setting={b: J[(b, prot)]["auroc"][d][agg]["run25"] for b in L.SETTINGS})
                                            for d in ("stack", "actprobe") for agg in ("mean", "ens")}
        res["alarms"][prot] = {f"{d}|{agg}": dict(fpr=float(np.mean([J[c]["alarms"][d][agg]["fpr_global"] for c in cells])),
                                                  far_sd=float(np.nanmean([J[c]["alarms"][d][agg]["far_sd_global"] for c in cells])),
                                                  per_setting={b: J[(b, prot)]["alarms"][d][agg]["fpr_global"] for b in L.SETTINGS})
                               for d in ("stack", "actprobe") for agg in ("mean", "ens")}
    res["pooled"] = {lab: dict(nine=auroc_diff(J, NINE, "paper", A2, B2),
                               per_cell={f"{b}|{p}": auroc_diff(J, [(b, p)], "paper", A2, B2) for b, p in NINE})
                     for lab, _, _, A2, B2 in CONTRASTS}
    res["pooled"]["values"] = {f"{d}|{agg}": dict(nine=float(np.mean([J[c]["auroc"][d][agg]["paper"] for c in NINE])),
                                                  per_cell={f"{b}|{p}": J[(b, p)]["auroc"][d][agg]["paper"] for b, p in NINE})
                               for d in ("stack", "actprobe") for agg in ("mean", "ens")}
    # ---------------------------------------------------------------------------------------- Q52 table
    lv = res["levels"]
    da = {p: lv[p][f"{AP}|ens"]["mean"] - lv[p][f"{AP}|mean"]["mean"] for p in L.PROTOCOLS}
    fb = res["frontier"]["unseen"]["stack (seed mean) - ActProbe (ens)"]["mean"]["m"]
    fc = res["frontier"]["seen"]["stack (seed mean) - ActProbe (ens)"]["mean"]["m"]
    fdu = res["frontier"]["unseen"]["stack (ens) - ActProbe (ens)"]["mean"]["m"]
    fds = res["frontier"]["seen"]["stack (ens) - ActProbe (ens)"]["mean"]["m"]
    se = res["same_task"]["seen"]["stack (seed mean) - ActProbe (ens)"]["mean"]
    pf = res["pooled"]["stack (seed mean) - ActProbe (ens)"]["nine"]
    Q = [dict(part="a", what="ActProbe (ens) - ActProbe (seed mean), frontier level, mean of 5",
              value=f"seen {da['seen']:+.1f}; unseen {da['unseen']:+.1f}", range="+0.5 to +4 on seen and on unseen",
              inside=f"seen {io(0.5 <= da['seen'] <= 4)}; unseen {io(0.5 <= da['unseen'] <= 4)}"),
         dict(part="b", what="frontier unseen, stack (seed mean) - ActProbe (ens), 3-12 %", value=f3(fb),
              range="-1 to +3, interval including 0", inside=f"value {io(-1 <= fb[0] <= 3)}; interval includes 0: {fb[1] <= 0 <= fb[2]}"),
         dict(part="c", what="frontier seen, stack (seed mean) - ActProbe (ens), 3-12 %", value=f3(fc), range="-3 to +1",
              inside=io(-3 <= fc[0] <= 1)),
         dict(part="d", what="frontier, stack (ens) - ActProbe (ens), 3-12 %", value=f"unseen {f3(fdu)}; seen {f3(fds)}",
              range="unseen 0 to +4; seen -1.5 to +2.5", inside=f"unseen {io(0 <= fdu[0] <= 4)}; seen {io(-1.5 <= fds[0] <= 2.5)}"),
         dict(part="e", what="same-task AUROC q .25, seen mean, stack (seed mean) - ActProbe (ens)", value=f3(se),
              range=">= +4, interval excluding 0", inside=f"value {io(se[0] >= 4)}; interval excludes 0: {not (se[1] <= 0 <= se[2])}"),
         dict(part="f", what="pooled metric, nine cells, stack with prior (seed mean) - ActProbe (ens)", value=f3(pf),
              range="+1 to +4", inside=io(1 <= pf[0] <= 4))]
    res["q52"] = Q
    # ---------------------------------------------------------------------------------------- markdown
    M = [f"# Q52: released-data comparisons with ActProbe as its three-seed ensemble (evaluation of commit ec64ef7)", "",
         f"[exp-Q50], written {a.stamp}. Scripts: scripts/q52_run.py, q52_report.py (+ q50_lib.py). Every number: "
         "results/method/q52_ensemble_reference.json. Saved scores only; no standardisation; nothing removed; post hoc on test "
         "folds evaluated once; promotes nothing.", "",
         "## Choices fixed before any ensemble number (journal entry 05:56)", "",
         "- ActProbe (ens) = m_eval.ens: per-call mean of seeds 0-2 of the saved scores (ref_scores 'full'), per setting, fold, "
         "role and episode; stack (ens) = the same over the three seeds' saved (composed, evidence) pairs. Before averaging, "
         "every fold and role is checked to have the same episode ids in all three seeds and the same number of calls per "
         "episode; any mismatch would stop the job (no repair). Result: no mismatch (no job raised).",
         "- Same-task AUROC q .25 (evidence) and pooled paper metric (stack: composed score with prior; ActProbe: its score) by "
         "m_eval.aurocs, probes tie-snapped as in the evaluation; paired draws by m_eval.Boot with the evaluation's seed for "
         "view 'all'; intervals = task-cluster draws (the [tasks] interval of means.csv); means over cells combine the cells' "
         "draws per draw index. The seed-mean side of a contrast uses the seed mean of points and of per-seed draws (as the "
         "evaluation), the ensemble side the ensemble's point and draws.",
         "- Frontier: m_frontier.py --mode test procedure (q50_lib.frontier), the same task draws for every row; a contrast's "
         "per-draw difference is formed between the two rows' curves on the same draws.",
         "- Unseen pi0.5-L is in the frontier and same-task means of five (as m_frontier and means.csv 'unseen mean (5)'); the "
         "pooled metric uses the nine Table-1 cells (without it), as registered.", "",
         "## Reproduction of the registered (seed-mean) numbers", "",
         f"- Frontier per-draw primary / at-5 % / at-10 % values of ActProbe, stack evidence and STAC rows against "
         f"scratch/m0/frontier_test_results.pkl: max |difference| {rep['max_abs_frontier_vs_saved_curves']:.1e} (Q50 reproduced "
         "the same curves against frontier_test_posthoc.csv to 1.1e-14).",
         f"- AUROC points (paper, paper_ev, run25, run50; seed mean) against results/method/eval/results.pkl: "
         f"{rep['max_abs_auroc_points_seed_mean_vs_results_pkl']:.1e}; ensemble points against the 'ens' entries already in "
         f"results.pkl: {rep['max_abs_auroc_points_ensemble_vs_results_pkl']:.1e}; seed-mean bootstrap draws (episodes and tasks) "
         f"against results.pkl: {rep['max_abs_auroc_draws_vs_results_pkl']:.1e}; alarms (seed mean): "
         f"{rep['max_abs_alarms_seed_mean_vs_results_pkl']:.1e}.",
         f"- Registered differences in means.csv (stack_shrunk - actprobe, view all, point and task interval), recomputed: max "
         f"|difference| {rep['max_abs_means_csv']:.1e}: " + "; ".join(
             f"{k.replace('|', ' ')} {f3(v['mine'])}" for k, v in rep["registered"].items()), ""]
    M += ["## Main table: seed-mean reference against ensemble reference", "",
          "| quantity | stack (seed mean) - ActProbe (seed mean) [registered] | stack (seed mean) - ActProbe (ens) | stack (ens) - ActProbe (ens) |",
          "|---|---|---|---|"]
    for prot in ("seen", "unseen"):
        for key, lab in (("m", "3-12 % mean"), ("a5", "at 5 %"), ("a10", "at 10 %")):
            M.append(f"| frontier {prot}, {lab} | " + " | ".join(f3(res["frontier"][prot][c[0]]["mean"][key]) for c in CONTRASTS) + " |")
    for prot in ("seen", "unseen"):
        M.append(f"| same-task AUROC q .25, {prot} mean of 5 | " + " | ".join(f3(res["same_task"][prot][c[0]]["mean"]) for c in CONTRASTS) + " |")
    M.append("| pooled paper metric, nine cells | " + " | ".join(f3(res["pooled"][c[0]]["nine"]) for c in CONTRASTS) + " |")
    M += ["", "Frontier levels (3-12 % mean), mean of five settings (per setting):", "",
          "| row | seen | unseen |", "|---|---|---|"]
    for row, agg, lab in ((GT, "mean", "gate + timer"), (AP, "mean", "ActProbe (seed mean)"), (AP, "ens", "ActProbe (ens)"),
                          (ST, "mean", "stack (seed mean)"), (ST, "ens", "stack (ens)"), (STAC, "mean", "STAC-Single")):
        M.append(f"| {lab} | " + " | ".join(
            f"{lv[p][f'{row}|{agg}']['mean']:.1f} (" + ", ".join(f"{SH[b]} {lv[p][f'{row}|{agg}']['per_setting'][b]:.1f}" for b in L.SETTINGS) + ")"
            for p in ("seen", "unseen")) + " |")
    M += ["", "ActProbe (ens) - ActProbe (seed mean), frontier 3-12 %: " + "; ".join(
        f"{p} {f3(res['frontier'][p]['ActProbe (ens) - ActProbe (seed mean)']['mean']['m'])}" for p in ("seen", "unseen"))
        + ". stack (ens) - stack (seed mean): " + "; ".join(
        f"{p} {f3(res['frontier'][p]['stack (ens) - stack (seed mean)']['mean']['m'])}" for p in ("seen", "unseen")) + ".", ""]
    M += ["Per setting (3-12 % frontier; same-task q .25; for each contrast):", ""]
    for prot in ("seen", "unseen"):
        for c in CONTRASTS:
            M.append(f"- frontier {prot}, {c[0]}: " + "; ".join(f"{SH[b]} {f3(res['frontier'][prot][c[0]]['per_setting'][b]['m'])}" for b in L.SETTINGS))
        for c in CONTRASTS:
            M.append(f"- same-task {prot}, {c[0]}: " + "; ".join(f"{SH[b]} {f3(res['same_task'][prot][c[0]]['per_setting'][b])}" for b in L.SETTINGS))
    for c in CONTRASTS:
        M.append(f"- pooled metric, {c[0]}: " + "; ".join(f"{SH[k.split('|')[0]]} {k.split('|')[1]} {f3(v)}" for k, v in res["pooled"][c[0]]["per_cell"].items()))
    M += ["", "Values: same-task AUROC q .25, mean of 5 (seen / unseen): " + "; ".join(
        f"{k.replace('|', ' ')} {res['same_task']['seen']['values'][k]['mean']:.1f} / {res['same_task']['unseen']['values'][k]['mean']:.1f}"
        for k in res["same_task"]["seen"]["values"]) + ". Pooled metric, nine cells: " + "; ".join(
        f"{k.replace('|', ' ')} {v['nine']:.1f}" for k, v in res["pooled"]["values"].items()) + ".", "",
        "Realised false-alarm rate on successes at the 15 % target (global threshold, alpha .15), mean of 5 (seen / unseen), "
        "fpr / per-task sd: " + "; ".join(
            f"{k.replace('|', ' ')} {res['alarms']['seen'][k]['fpr']:.1f} / {res['alarms']['seen'][k]['far_sd']:.1f} ; "
            f"{res['alarms']['unseen'][k]['fpr']:.1f} / {res['alarms']['unseen'][k]['far_sd']:.1f}" for k in res["alarms"]["seen"]) + "."]
    M += ["", "ActProbe (ens) fpr per setting, unseen: " + ", ".join(
        f"{SH[b]} {res['alarms']['unseen']['actprobe|ens']['per_setting'][b]:.1f}" for b in L.SETTINGS) + "; seen: " + ", ".join(
        f"{SH[b]} {res['alarms']['seen']['actprobe|ens']['per_setting'][b]:.1f}" for b in L.SETTINGS) + ".", ""]
    M += ["## Q52 as numbers (inside / outside mechanically)", "", "| part | quantity | value | registered range | inside / outside |",
          "|---|---|---|---|---|"]
    for q in Q:
        M.append(f"| ({q['part']}) | {q['what']} | {q['value']} | {q['range']} | {q['inside']} |")
    M += ["", "## Caveats", "",
          "- Post hoc on test folds evaluated once; Q52 registered 05:54 before any ensemble number on the released data was "
          "computed by this analysis. However, the evaluation's report (results/method/eval/m_eval_report.md, cells.csv) already "
          "printed ENSEMBLE AUROC points per cell in parentheses (paper metric, same-task AUROC) for ActProbe and the stack since "
          "the evaluation of ec64ef7; the ensemble frontier and the ensemble contrasts with intervals are new.",
          "- The stack's ensemble is the mean of three seeds' per-call evidence (and composed) scores; nothing was refitted.",
          "- Seed-mean sides keep the registered convention (mean of per-seed results and per-seed draws), so the ensemble and "
          "seed-mean sides of a contrast differ in aggregation by design.",
          "- Frontier intervals are percentile intervals of the whole procedure re-run per task draw; they need not be centred on "
          "the point.",
          "- Run: 10 jobs, 3 workers at nice 15, one thread each by environment and os.environ; the whole run took 42 s, too short "
          "to observe the workers with ps (only the finished shell was seen)."]
    (OUT / "q52_ensemble_reference.md").write_text("\n".join(M) + "\n")
    (OUT / "q52_ensemble_reference.json").write_text(json.dumps(dict(written=a.stamp, reproduction=rep, results=res), indent=1, default=float))
    print("\n".join(M[M.index("## Main table: seed-mean reference against ensemble reference"):]))


if __name__ == "__main__":
    main()
