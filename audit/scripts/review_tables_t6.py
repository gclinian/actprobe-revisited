"""T6: leave-one-task-out robustness of the task prior and of the main contrasts (seen tasks) (exp-V4).

Per setting (seen protocol, 5 stratified folds of results/audit_CV):
  oracle prior  : score = in-sample failure rate of the episode's task over the WHOLE release, AUROC over all
                  pooled failure-success pairs of the setting (definition of scratch/review_r5/prior_loo.py; counts
                  from results/inventory/per_task_tables.md).
  lookup prior  : detector `task_prior` of results/audit_CV/baselines (train-split rate of the fold), paper metric
                  (q025 cohort window, all episodes, pooled pairs inside a fold, folds aggregated by pair counts).
  contrasts     : full - task_prior (PAPER), full - stac_cumsum (PAPER and same-task at-risk RUN), probes as seed
                  ensemble and per seed (mean ± sd over seeds), recomputed from per-episode scores under
                  results/audit_CV/runs and results/audit_CV/baselines with one task REMOVED FROM EVALUATION
                  (its test episodes dropped from every fold; models and train-split rates unchanged, no retraining).
Check: the all-task values equal results/audit_CV/metrics_summary.csv (asserted).
Out: results/review_tables/T6_loo.csv, T6_summary.csv, scratch/v4/T6.md
"""
import os
import re
import sys
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv_lib as L_  # noqa: E402
from review_tables_common import RUN, BENCH, SHORT, read_csv, write_csv, write_frag, mean, sd  # noqa: E402

MS = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r
      for r in read_csv("results/audit_CV/metrics_summary.csv")}

# per-task counts
sets, cur = {}, None
for line in (RUN / "results/inventory/per_task_tables.md").read_text().splitlines():
    m = re.match(r"#### (\S+)", line)
    if m:
        cur = m.group(1); sets[cur] = {}; continue
    c = [x.strip() for x in line.split("|")]
    if cur and len(c) > 5 and c[2].isdigit():
        sets[cur][c[1]] = (int(c[3]), int(c[4]))   # succ, fail


def oracle(T):
    items = list(T.values())
    nf = sum(f for s, f in items); ns = sum(s for s, f in items)
    w = 0.0
    for s1, f1 in items:
        r1 = f1 / (s1 + f1)
        for s2, f2 in items:
            r2 = f2 / (s2 + f2)
            w += f1 * s2 * (1.0 if r1 > r2 else 0.5 if r1 == r2 else 0.0)
    return 100 * w / (nf * ns)


DETS = [("full", 0), ("full", 1), ("full", 2), ("full", "ens"), ("task_prior", "det"), ("stac_cumsum", "det")]


def fold_data(b):
    out = []
    for f in L_.folds(b, "seen"):
        d = {}
        for det, seed in DETS:
            sc, eps = L_.load_scores(b, f, det, seed if det in L_.PROBES else None)
            cut, raw = L_.cut_for(eps, "q025", b)
            v = L_.window_scores(sc, cut)
            vs = L_.snap(v) if det in L_.PROBES else v
            d[(det, seed)] = (v, vs)
        y = np.array([e["label"] for e in eps]); t = np.array([e["task_id"] for e in eps])
        lens = np.array([e["length"] for e in eps]); _, raw = L_.cut_for(eps, "q025", b)
        out.append(dict(d=d, y=y, t=t, atrisk=lens >= raw))
    return out


def metric(FD, det, seed, drop, kind):
    U = P = 0.0
    for fd in FD:
        keep = fd["t"] != drop if drop is not None else np.ones(len(fd["y"]), bool)
        v, vs = fd["d"][(det, seed)]
        if kind == "PAPER":
            u, p = L_.u_pairs(v[keep], fd["y"][keep])
            U += u; P += p
        else:
            m = keep & fd["atrisk"]
            st = L_.fold_stats(v[m], vs[m], fd["y"][m], fd["t"][m])
            U += st["u_within"]; P += st["p_within"]
    return 100 * U / P if P else float("nan")


rows, summ = [], []
for b in BENCH:
    FD = fold_data(b)
    tasks = sorted(sets[b])
    T = sets[b]
    nf_all = sum(f for s, f in T.values())
    hardest = max(tasks, key=lambda g: (T[g][1] / sum(T[g]), T[g][1]))
    # check all-task values
    for det, seed in DETS:
        for kind, (sub, pool) in [("PAPER", ("all", "pooled")), ("RUN", ("atrisk", "within"))]:
            r = MS[(b, "seen", det, "q025", sub, pool)]
            col = {"det": "value", "ens": "ens", 0: "seed0", 1: "seed1", 2: "seed2"}[seed]
            ref = 100 * float(r[col])
            assert abs(metric(FD, det, seed, None, kind) - ref) < 1e-8, (b, det, seed, kind)
    for drop in [None] + tasks:
        T2 = {g: v for g, v in T.items() if g != drop}
        o = dict(setting=b, dropped=drop or "(none)",
                 dropped_fail_rate=None if drop is None else 100 * T[drop][1] / sum(T[drop]),
                 dropped_fail_share=None if drop is None else 100 * T[drop][1] / nf_all,
                 oracle_prior=oracle(T2))
        for kind in ["PAPER", "RUN"]:
            for det, seed in DETS:
                o[f"{kind}_{det}_{seed}"] = metric(FD, det, seed, drop, kind)
        for seed in [0, 1, 2, "ens"]:
            o[f"PAPER_full-prior_{seed}"] = o[f"PAPER_full_{seed}"] - o["PAPER_task_prior_det"]
            o[f"PAPER_full-stac_{seed}"] = o[f"PAPER_full_{seed}"] - o["PAPER_stac_cumsum_det"]
            o[f"RUN_full-stac_{seed}"] = o[f"RUN_full_{seed}"] - o["RUN_stac_cumsum_det"]
        for k in ["PAPER_full-prior", "PAPER_full-stac", "RUN_full-stac", "PAPER_full", "RUN_full"]:
            vals = [o[f"{k}_{s}"] for s in [0, 1, 2]]
            o[f"{k}_seedmean"] = mean(vals); o[f"{k}_seedsd"] = sd(vals)
        rows.append(o)
    allr = [r for r in rows if r["setting"] == b and r["dropped"] == "(none)"][0]
    loo = [r for r in rows if r["setting"] == b and r["dropped"] != "(none)"]
    hr = [r for r in loo if r["dropped"] == hardest][0]
    s = dict(setting=b, n_tasks=len(tasks), hardest_task=hardest, hardest_fail=f"{T[hardest][1]}/{sum(T[hardest])}",
             hardest_fail_share=100 * T[hardest][1] / nf_all)
    for k in ["oracle_prior", "PAPER_task_prior_det", "PAPER_full_ens", "PAPER_full-prior_ens", "PAPER_full-prior_seedmean",
              "PAPER_full-stac_ens", "PAPER_full-stac_seedmean", "RUN_full-stac_ens", "RUN_full-stac_seedmean"]:
        vals = [r[k] for r in loo]
        s[f"{k}_all"] = allr[k]; s[f"{k}_loo_min"] = min(vals); s[f"{k}_loo_max"] = max(vals)
        s[f"{k}_loo_argmin"] = min(loo, key=lambda r: r[k])["dropped"]; s[f"{k}_loo_argmax"] = max(loo, key=lambda r: r[k])["dropped"]
        s[f"{k}_without_hardest"] = hr[k]
    for k in ["PAPER_full-prior", "PAPER_full-stac", "RUN_full-stac"]:
        s[f"{k}_seedsd_without_hardest"] = hr[f"{k}_seedsd"]; s[f"{k}_seedsd_all"] = allr[f"{k}_seedsd"]
    summ.append(s)
write_csv("T6_loo.csv", rows)
write_csv("T6_summary.csv", summ)

f = lambda x: f"{x:.1f}"  # noqa
g = lambda x: f"{x:+.1f}"  # noqa
L = ["## T6. Leave-one-task-out robustness (seen tasks)", "",
     "Recomputed from per-episode scores (`results/audit_CV/runs/<setting>/seen_*/full/seed*/scores.npz`, "
     "`results/audit_CV/baselines/<setting>/seen_*/{task_prior,stac_cumsum}/scores.npz`; windows and pairing as "
     "`scripts/cv_metrics.py`; all-task values asserted equal to `metrics_summary.csv`). A removed task is dropped "
     "from evaluation only (models and train-split rates unchanged). *Oracle prior*: in-sample failure rate of the "
     "task over the whole release as score, all pairs of the setting (as `scratch/review_r5/prior_loo.py`); *lookup "
     "prior*: `task_prior` (train-split rate, cross-validated). Hardest task = highest failure rate. Files: "
     "`T6_loo.csv` (every removal), `T6_summary.csv`.", "",
     "### T6.1 Task prior", "",
     "| setting | tasks | hardest task (failures; share of all failures) | oracle prior: all / LOO min–max / without hardest | lookup prior: all / LOO min–max / without hardest |",
     "|---|---|---|---|---|"]
for s in summ:
    L.append(f"| {SHORT[s['setting']]} | {s['n_tasks']} | {s['hardest_task']} ({s['hardest_fail']}; {s['hardest_fail_share']:.0f} %) | "
             f"{f(s['oracle_prior_all'])} / {f(s['oracle_prior_loo_min'])}–{f(s['oracle_prior_loo_max'])} / {f(s['oracle_prior_without_hardest'])} | "
             f"{f(s['PAPER_task_prior_det_all'])} / {f(s['PAPER_task_prior_det_loo_min'])}–{f(s['PAPER_task_prior_det_loo_max'])} "
             f"(min without {s['PAPER_task_prior_det_loo_argmin']}) / {f(s['PAPER_task_prior_det_without_hardest'])} |")
import json  # noqa: E402
g3 = json.loads((RUN / "results/safe_own/g3_pi0fast.json").read_text())["per_task_failure_rate"]
TS = {k: (round(50 * (1 - v)), round(50 * v)) for k, v in g3.items()}
hs_ = max(TS, key=lambda k: TS[k][1] / sum(TS[k]))
loo_s = [oracle({k: v for k, v in TS.items() if k != j}) for j in TS]
L.append(f"| SAFE π0-FAST (whole release, 50 per task; `results/safe_own/g3_pi0fast.json`) | {len(TS)} | task {hs_} "
         f"({TS[hs_][1]}/50; {100*TS[hs_][1]/sum(v[1] for v in TS.values()):.0f} %) | {oracle(TS):.1f} / {min(loo_s):.1f}–{max(loo_s):.1f} / "
         f"{oracle({k: v for k, v in TS.items() if k != hs_}):.1f} | (SAFE splits: see T4c, lookup 84.6 ± 4.8 over splits) |")
L += ["", "### T6.2 Main contrasts with the hardest task removed (ensemble; seed mean ± sd in parentheses)", "",
      "| setting | ActProbe − lookup, PAPER: all → without hardest [LOO range] | ActProbe − STAC, PAPER: all → without hardest [LOO range] | ActProbe − STAC, same-task: all → without hardest [LOO range] |",
      "|---|---|---|---|"]
for s in summ:
    hr = [r for r in rows if r["setting"] == s["setting"] and r["dropped"] == s["hardest_task"]][0]
    al = [r for r in rows if r["setting"] == s["setting"] and r["dropped"] == "(none)"][0]
    cells = []
    for k in ["PAPER_full-prior", "PAPER_full-stac", "RUN_full-stac"]:
        cells.append(f"{g(al[k + '_ens'])} ({g(al[k + '_seedmean'])} ± {f(al[k + '_seedsd'])}) → **{g(hr[k + '_ens'])}** "
                     f"({g(hr[k + '_seedmean'])} ± {f(hr[k + '_seedsd'])}) [{g(s[k + '_ens_loo_min'])}, {g(s[k + '_ens_loo_max'])}]")
    L.append(f"| {SHORT[s['setting']]} | " + " | ".join(cells) + " |")
L.append("")
p0 = summ[0]
L += [f"**Reproduction check:** draft Sec. 5.1 (Table A) task prior π0 83.4 → lookup all-task {p0['PAPER_task_prior_det_all']:.2f}; "
      f"draft '+0.3' (π0, full − prior, ensemble) → {p0['PAPER_full-prior_ens_all']:+.2f}. Reproduced. "
      f"Reviewer's oracle numbers (`scratch/review_r5/prior_loo.py`) use the same in-sample definition as column 'oracle prior'.", ""]
write_frag("T6.md", L)
print("\n".join(L))
