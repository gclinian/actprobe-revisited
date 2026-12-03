"""C6: alarm analysis for experiment C (pure function of saved test + val scores).

Follows third_party/actprobe/lib_shared/metrics.py (fcp_tau, detection_metrics) and
benchmarks/pi0_libero/code/eval/eval_alpha_sweep.py::alpha_sweep_for_run, with our window (q = 0.25, cohort T_g)
in place of the repo's task-min cutoff:
  tau      = fcp_tau(window-max scores of the fold's VALIDATION successes, alpha)
  alarm    = test window-max >= tau                      -> F1, TPR, FPR (as alpha_sweep_for_run)
  T-det    = detection_metrics(full test episodes, tau)  -> first step >= tau over the full episode / own length,
             undetected failures = 1.0, mean over failures
  hypervolume = area of the union of [T-det_i, 1] x [0, F1_i/100] over the repo's ALPHAS
At alpha = 0.15 also: per-task alarm rates among successes (FPR_g) / failures (TPR_g); Pearson / Spearman over the
fold's tasks between the task's overall alarm rate and its failure rate (per fold; and over all (fold, task) units
of a seed, "units" version, needed for unseen folds with 1-4 tasks); within-task informedness = pair-weighted
(n_fail_g * n_succ_g) mean of TPR_g - FPR_g over tasks with both outcomes.
Per (fold, seed); aggregated over folds (mean) then seeds (mean, sd ddof=1).
Usage: python -B scripts/cv_alarms.py
Out: results/audit_CV/alarms.md, alarms_fold.csv, alarms_task.csv, alarms_sweep.csv, alarms_agg.csv
"""
import csv
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import pearsonr, spearmanr
from sklearn.metrics import f1_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv_lib as L  # noqa: E402

sys.path.insert(0, str(L.RUN / "third_party/actprobe"))
from lib_shared import metrics as M  # noqa: E402

# copied from benchmarks/pi0_libero/code/eval/eval_alpha_sweep.py (that module imports torch + eval_main_table)
ALPHAS = [0.02, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45,
          0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]
DETS = ["full", "feat_only", "lang_only", "task_prior", "lang_logreg", "stac_cumsum"]
A0 = 0.15


def hypervolume(points):
    """Area of the union of rectangles [t_i, 1] x [0, f_i] (t = T-det in [0,1], f = F1/100)."""
    pts = sorted((min(max(t, 0.), 1.), f) for t, f in points if t is not None and f is not None)
    if not pts:
        return float("nan")
    xs = [p[0] for p in pts] + [1.0]
    area, run = 0.0, 0.0
    for i, (t, f) in enumerate(pts):
        run = max(run, f)
        area += run * (xs[i + 1] - t)
    return area


def corr(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return float("nan"), float("nan")
    return float(pearsonr(x, y)[0]), float(spearmanr(x, y)[0])


def run_fold(b, f, det, seed):
    s = seed if det in L.PROBES else "det"
    sc, eps = L.load_scores(b, f, det, s, "test")
    vsc, veps = L.load_scores(b, f, det, s, "val")
    cut, _ = L.cut_for(eps, "q025", b)
    vcut, _ = L.cut_for(veps, "q025", b)
    v = L.window_scores(sc, cut)
    vv = L.window_scores(vsc, vcut)
    y = np.array([e["label"] for e in eps])
    vy = np.array([e["label"] for e in veps])
    tasks = np.array([e["task_id"] for e in eps])
    val_succ = vv[vy == 0]
    recs = [dict(task_id=e["task_id"], length=e["length"], label=e["label"], scores=s_) for e, s_ in zip(eps, sc)]
    sweep = {}
    for alpha in ALPHAS:
        tau = M.fcp_tau(np.asarray(val_succ), alpha)
        preds = (v >= tau).astype(int)
        f1 = f1_score(y, preds) * 100 if (preds.sum() + y.sum()) > 0 else 0.0
        tpr = (preds & (y == 1)).sum() / max((y == 1).sum(), 1) * 100
        fpr = (preds & (y == 0)).sum() / max((y == 0).sum(), 1) * 100
        dm = M.detection_metrics(recs, tau)
        sweep[alpha] = dict(tau=tau, f1=f1, tpr=tpr, fpr=fpr, tdet=dm["tdet"], det_rate=dm["det_rate"])
    hv = hypervolume([(sweep[a]["tdet"], sweep[a]["f1"] / 100) for a in ALPHAS])
    tau = sweep[A0]["tau"]
    preds = (v >= tau).astype(int)
    trows = []
    num = den = 0.
    for g in np.unique(tasks):
        m = tasks == g
        nf, ns = int(y[m].sum()), int((1 - y[m]).sum())
        fpr_g = preds[m & (y == 0)].mean() if ns else float("nan")
        tpr_g = preds[m & (y == 1)].mean() if nf else float("nan")
        trows.append(dict(task=g, n_fail=nf, n_succ=ns, fail_rate=nf / (nf + ns), alarm_rate=preds[m].mean(),
                          fpr_g=fpr_g, tpr_g=tpr_g))
        if nf and ns:
            num += nf * ns * (tpr_g - fpr_g)
            den += nf * ns
    pr, sr = corr([t["alarm_rate"] for t in trows], [t["fail_rate"] for t in trows])
    out = dict(benchmark=b, fold=f, detector=det, seed=seed if det in L.PROBES else "det", tau015=tau,
               fpr015=sweep[A0]["fpr"], tpr015=sweep[A0]["tpr"], f1015=sweep[A0]["f1"], tdet015=sweep[A0]["tdet"],
               pearson_fold=pr, spearman_fold=sr, informedness_within=(num / den) if den else float("nan"),
               within_pairs=den, n_tasks=len(trows), hypervolume=hv, n_val_succ=int(len(val_succ)))
    return out, trows, sweep


def cell(args):
    b, prot = args
    fl = L.folds(b, prot)
    fold_rows, task_rows, sweep_rows = [], [], []
    for det in DETS:
        for seed in (L.SEEDS if det in L.PROBES else ["det"]):
            if not all(L.available(b, f, det, seed if det in L.PROBES else None) for f in fl):
                continue
            units = []
            for f in fl:
                o, tr, sw = run_fold(b, f, det, seed)
                o["protocol"] = prot
                fold_rows.append(o)
                for t in tr:
                    task_rows.append(dict(benchmark=b, protocol=prot, detector=det, seed=o["seed"], fold=f, **t))
                    units.append((t["alarm_rate"], t["fail_rate"]))
                for a, d in sw.items():
                    sweep_rows.append(dict(benchmark=b, protocol=prot, detector=det, seed=o["seed"], fold=f,
                                           alpha=a, **d))
            pu, su = corr([u[0] for u in units], [u[1] for u in units])
            for o in fold_rows:
                if o["detector"] == det and o["seed"] == (seed if det in L.PROBES else "det") and o["protocol"] == prot:
                    o["pearson_units"], o["spearman_units"] = pu, su
    return fold_rows, task_rows, sweep_rows


def nanmean(x):
    x = [v for v in x if v is not None and not (isinstance(v, float) and math.isnan(v))]
    return float(np.mean(x)) if x else float("nan")


def main():
    jobs = [(b, p) for b in L.BENCHMARKS for p in L.PROTOCOLS]
    with Pool(5) as pool:
        res = pool.map(cell, jobs)
    fold_rows = [r for x in res for r in x[0]]
    task_rows = [r for x in res for r in x[1]]
    sweep_rows = [r for x in res for r in x[2]]
    for name, rows in [("alarms_fold.csv", fold_rows), ("alarms_task.csv", task_rows), ("alarms_sweep.csv", sweep_rows)]:
        with (L.CV / name).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    metrics = ["fpr015", "tpr015", "f1015", "tdet015", "pearson_fold", "spearman_fold", "pearson_units",
               "spearman_units", "informedness_within", "hypervolume"]
    agg = []
    for b in L.BENCHMARKS:
        for prot in L.PROTOCOLS:
            for det in DETS:
                per_seed = {}
                for r in fold_rows:
                    if r["benchmark"] == b and r["protocol"] == prot and r["detector"] == det:
                        per_seed.setdefault(r["seed"], []).append(r)
                if not per_seed:
                    continue
                row = dict(benchmark=b, protocol=prot, detector=det, n_seeds=len(per_seed))
                for m in metrics:
                    vals = [nanmean([r[m] for r in rs]) for rs in per_seed.values()]
                    vals = [v for v in vals if not math.isnan(v)]
                    row[m + "_mean"] = float(np.mean(vals)) if vals else float("nan")
                    row[m + "_sd"] = float(np.std(vals, ddof=1)) if len(vals) > 1 else float("nan")
                    row[m + "_nfolds_defined"] = min(sum(not math.isnan(r[m]) for r in rs) for rs in per_seed.values())
                agg.append(row)
    with (L.CV / "alarms_agg.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(agg[0]))
        w.writeheader()
        w.writerows(agg)
    # sweep aggregated: mean over folds, then seeds
    sw = {}
    for r in sweep_rows:
        sw.setdefault((r["benchmark"], r["protocol"], r["detector"], r["alpha"], r["seed"]), []).append(r)
    write_md(agg, sw)
    print(f"fold rows {len(fold_rows)}, task rows {len(task_rows)}, sweep rows {len(sweep_rows)}")


def write_md(agg, sw):
    def ms(r, m, scale=1.0, nd=1):
        mu, sd = r[m + "_mean"], r[m + "_sd"]
        if math.isnan(mu):
            return "n/a"
        s = f"{scale*mu:.{nd}f}"
        if not math.isnan(sd):
            s += f" ± {scale*sd:.{nd}f}"
        return s
    out = ["# Experiment C alarm analysis", "",
           "Threshold tau = fcp_tau(val-success window-max, alpha) per (fold, seed); window q = 0.25 of the cohort "
           "T_g; alarm = window-max >= tau; T-det over the full episode (repo detection_metrics). Values: mean over "
           "folds, then mean ± sd (ddof=1) over model seeds 0-2 (deterministic detectors: no sd). FPR/TPR/F1 in %, "
           "T-det as fraction of episode length. r(alarm, fail) = Pearson / Spearman over tasks between the task's "
           "alarm rate and failure rate: `fold` = within each fold (mean over folds with >= 3 tasks), `units` = over "
           "all (fold, task) units of a seed. Informedness = pair-weighted mean of TPR_g - FPR_g over tasks with both "
           "outcomes (mean over folds). HV = hypervolume of the (T-det, F1/100) points over the repo's 20 alphas "
           "(mean over folds). Constant-over-time detectors (task_prior, lang_*) alarm at step 0 or never.", "",
           "## alpha = 0.15", "",
           "| benchmark | protocol | detector | FPR | TPR | F1 | T-det | Pearson fold | Spearman fold | Pearson units | Spearman units | within-task informedness | HV |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in agg:
        out.append(f"| {r['benchmark']} | {r['protocol']} | {r['detector']} | {ms(r,'fpr015')} | {ms(r,'tpr015')} | "
                   f"{ms(r,'f1015')} | {ms(r,'tdet015',1,3)} | {ms(r,'pearson_fold',1,2)} | {ms(r,'spearman_fold',1,2)} | "
                   f"{ms(r,'pearson_units',1,2)} | {ms(r,'spearman_units',1,2)} | {ms(r,'informedness_within',100,1)} | "
                   f"{ms(r,'hypervolume',1,3)} |")
    out += ["", "## alpha sweep (F1 % / T-det; mean over folds, then over seeds)", ""]
    for b in L.BENCHMARKS:
        for prot in L.PROTOCOLS:
            dets = [d for d in DETS if any(k[:3] == (b, prot, d) for k in sw)]
            if not dets:
                continue
            out += [f"### {b} / {prot}", "", "| alpha | " + " | ".join(dets) + " |", "|---|" + "---|" * len(dets)]
            for a in ALPHAS:
                cells = []
                for d in dets:
                    seeds = sorted({k[4] for k in sw if k[:4] == (b, prot, d, a)}, key=str)
                    f1 = np.mean([nanmean([r["f1"] for r in sw[(b, prot, d, a, s)]]) for s in seeds])
                    td = np.mean([nanmean([r["tdet"] for r in sw[(b, prot, d, a, s)]]) for s in seeds])
                    cells.append(f"{f1:.1f} / {td:.3f}")
                out.append(f"| {a:.2f} | " + " | ".join(cells) + " |")
            out.append("")
    (L.CV / "alarms.md").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
