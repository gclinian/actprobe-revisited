"""E6: alarm analysis = experiment C's scripts/cv_alarms.py (cell / run_fold, imported unchanged, alpha = 0.15,
window q = 0.25 cohort T_g, tau = fcp_tau of the fold's VALIDATION-success window-max) on E's detectors, plus
  * per-task FPR spread: per (detector, seed) the task's alarm rate among its test successes pooled over the test
    folds; sd (ddof=1) and max over tasks with >= 5 test successes; mean over seeds.
  * r_task: Pearson over tasks between the task's alarm rate (all its test episodes pooled over folds) and its
    test failure rate (C's pearson_fold / pearson_units are reported too).
  * per-task threshold variant `<det>@pertask` (seen protocol only): tau_g = fcp_tau(val successes of task g, alpha)
    when the fold's val split has >= 5 successes of g, else the global tau of the fold.
Usage: python -B scripts/rl_alarms.py [--dets a,b] [--smoke]
Out:   results/runlevel/alarms_fold.csv, alarms_task.csv, alarms_agg.csv, alarms.md
"""
import os
for _v in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"]:
    os.environ.setdefault(_v, "1")
import argparse
import csv
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import pearsonr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rl_common as R  # noqa: E402
import rl_lib  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--dets", default=None)
ap.add_argument("--pertask", default=None, help="detectors for the per-task-threshold variant (default: ev_* and comp_*)")
ap.add_argument("--smoke", action="store_true")
ap.add_argument("--workers", type=int, default=5)
a = ap.parse_args()
if a.smoke:
    L = rl_lib.install(runs=R.RL / "smoke_runs", derived=R.RL / "smoke_derived", reuse_c=False,
                       only_folds=["seen_0"])
    OUT = R.RL / "smoke"
else:
    L = rl_lib.install()
    OUT = R.RL
import cv_alarms as CA  # noqa: E402

DETS = a.dets.split(",") if a.dets else (["full", "feat_only", "task_prior", "stac_cumsum", "stac_tasknorm"]
                                         + rl_lib.EV + R.COMP + R.COMPKNN)
PERTASK = a.pertask.split(",") if a.pertask else rl_lib.EV + R.COMP
CA.DETS = DETS
A0 = CA.A0
MIN_SUCC = 5


def pertask_fold(b, f, det, seed):
    sc, eps = L.load_scores(b, f, det, seed, "test")
    vsc, veps = L.load_scores(b, f, det, seed, "val")
    v = L.window_scores(sc, L.cut_for(eps, "q025", b)[0])
    vv = L.window_scores(vsc, L.cut_for(veps, "q025", b)[0])
    y = np.array([e["label"] for e in eps])
    vy = np.array([e["label"] for e in veps])
    tasks = np.array([e["task_id"] for e in eps])
    vt = np.array([e["task_id"] for e in veps])
    tau_glob = CA.M.fcp_tau(vv[vy == 0], A0)
    taus, n_own = {}, 0
    for g in np.unique(tasks):
        vs = vv[(vy == 0) & (vt == g)]
        if len(vs) >= MIN_SUCC:
            taus[g] = CA.M.fcp_tau(vs, A0)
            n_own += 1
        else:
            taus[g] = tau_glob
    preds = np.array([int(s >= taus[t]) for s, t in zip(v, tasks)])
    trows, num, den = [], 0., 0.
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
    pr, sr = CA.corr([t["alarm_rate"] for t in trows], [t["fail_rate"] for t in trows])
    out = dict(benchmark=b, fold=f, detector=f"{det}@pertask", seed=seed, tau015=float("nan"),
               fpr015=100 * preds[y == 0].mean(), tpr015=100 * preds[y == 1].mean(), f1015=float("nan"),
               tdet015=float("nan"), pearson_fold=pr, spearman_fold=sr,
               informedness_within=(num / den) if den else float("nan"), within_pairs=den, n_tasks=len(trows),
               hypervolume=float("nan"), n_val_succ=int((vy == 0).sum()), n_tasks_own_tau=n_own, protocol="seen")
    return out, trows


def pertask_cell(args):
    b, det = args
    fl = L.folds(b, "seen")
    fr, tr = [], []
    for seed in L.SEEDS:
        if not all(L.available(b, f, det, seed) for f in fl):
            continue
        units = []
        rows = []
        for f in fl:
            o, t = pertask_fold(b, f, det, seed)
            rows.append(o)
            for x in t:
                tr.append(dict(benchmark=b, protocol="seen", detector=f"{det}@pertask", seed=seed, fold=f, **x))
                units.append((x["alarm_rate"], x["fail_rate"]))
        pu, su = CA.corr([u[0] for u in units], [u[1] for u in units])
        for o in rows:
            o["pearson_units"], o["spearman_units"] = pu, su
        fr += rows
    return fr, tr


def task_level(task_rows):
    """per (b, prot, det, seed): pool each task over the test folds."""
    acc = {}
    for r in task_rows:
        k = (r["benchmark"], r["protocol"], r["detector"], str(r["seed"]))
        t = acc.setdefault(k, {}).setdefault(r["task"], dict(ns=0, nf=0, fa=0., ta=0.))
        t["ns"] += r["n_succ"]
        t["nf"] += r["n_fail"]
        if r["n_succ"]:
            t["fa"] += r["fpr_g"] * r["n_succ"]
        if r["n_fail"]:
            t["ta"] += r["tpr_g"] * r["n_fail"]
    out = {}
    for k, tasks in acc.items():
        fars = [t["fa"] / t["ns"] for t in tasks.values() if t["ns"] >= MIN_SUCC]
        ar = [(t["fa"] + t["ta"]) / (t["ns"] + t["nf"]) for t in tasks.values()]
        fr = [t["nf"] / (t["ns"] + t["nf"]) for t in tasks.values()]
        r_ = float(pearsonr(ar, fr)[0]) if len(ar) >= 3 and np.ptp(ar) > 0 and np.ptp(fr) > 0 else float("nan")
        out[k] = dict(far_sd=float(np.std(fars, ddof=1)) * 100 if len(fars) > 1 else float("nan"),
                      far_max=float(np.max(fars)) * 100 if fars else float("nan"), n_tasks_far=len(fars),
                      r_task=r_)
    return out


def main():
    jobs = [(b, p) for b in R.BENCHMARKS for p in ["seen", "unseen"]]
    with Pool(a.workers) as pool:
        res = pool.map(CA.cell, jobs)
        pres = pool.map(pertask_cell, [(b, d) for b in R.BENCHMARKS for d in PERTASK])
    fold_rows = [r for x in res for r in x[0]] + [r for x in pres for r in x[0]]
    task_rows = [r for x in res for r in x[1]] + [r for x in pres for r in x[1]]
    for name, rows in [("alarms_fold.csv", fold_rows), ("alarms_task.csv", task_rows)]:
        cols = []
        for r in rows:
            cols += [c for c in r if c not in cols]
        with (OUT / name).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
    tl = task_level(task_rows)
    metrics = ["fpr015", "tpr015", "pearson_fold", "pearson_units", "informedness_within"]
    agg = []
    keys = sorted({(r["benchmark"], r["protocol"], r["detector"]) for r in fold_rows},
                  key=lambda k: (R.BENCHMARKS.index(k[0]), k[1], k[2]))
    for b, prot, det in keys:
        per_seed = {}
        for r in fold_rows:
            if (r["benchmark"], r["protocol"], r["detector"]) == (b, prot, det):
                per_seed.setdefault(str(r["seed"]), []).append(r)
        row = dict(benchmark=b, protocol=prot, detector=det, n_seeds=len(per_seed))
        for m in metrics:
            vals = [CA.nanmean([r[m] for r in rs]) for rs in per_seed.values()]
            vals = [v for v in vals if not math.isnan(v)]
            row[m + "_mean"] = float(np.mean(vals)) if vals else float("nan")
            row[m + "_sd"] = float(np.std(vals, ddof=1)) if len(vals) > 1 else float("nan")
        for m in ["far_sd", "far_max", "r_task", "n_tasks_far"]:
            vals = [tl[(b, prot, det, s)][m] for s in per_seed if (b, prot, det, s) in tl]
            vals = [v for v in vals if not math.isnan(v)]
            row[m + "_mean"] = float(np.mean(vals)) if vals else float("nan")
            row[m + "_sd"] = float(np.std(vals, ddof=1)) if len(vals) > 1 else float("nan")
        agg.append(row)
    with (OUT / "alarms_agg.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(agg[0]))
        w.writeheader()
        w.writerows(agg)
    print(f"fold rows {len(fold_rows)} task rows {len(task_rows)} agg rows {len(agg)}")


if __name__ == "__main__":
    main()
