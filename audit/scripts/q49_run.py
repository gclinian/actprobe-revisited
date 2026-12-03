"""[exp-Q49] Step 2: per-task standardisation of every detector's per-call score from k successful episodes of the
task (fold x role x task cells), calibration episodes removed; control = same removal, no standardisation; the
unchanged DR-M5 frontier (view all, task draws as the evaluation), false alarms at alpha .15, pooled paper metric and
same-task AUROC q .25 (check). One job = (k, draw seed, protocol): all four suites, both conditions.

  export CUDA_VISIBLE_DEVICES=""; nice -n 15 env/bin/python -B scripts/q49_run.py [--boot all|seed0] [--k 5 10 20]
      [--seeds 0-19] [--nproc 3]
Out: scratch/q49/jobs/k<k>_s<seed>_<prot>.json (one per job; existing files are skipped = resume).

Choices fixed before any standardised number (also at the top of results/method_own/q49_recalibration.md):
  C1 calibration cell = (fold, role, task), role in {val, test}; seen folds: a task's val and test episodes are
     calibrated separately, each from successes of its own role;
  C2 draw: numpy default_rng(seed), cells in sorted order, k successes without replacement from the sorted success
     uids of the cell; the same draw for every detector and for the control; draws for different k are independent;
  C3 cell with fewer than k + 5 successes: all but 5 are used (listed); a cell with <= 5 successes has no per-task
     calibration: its scores are standardised with the pooled calls of the calibration episodes of the OTHER tasks of
     the same (fold, role, suite), and nothing of it is removed (listed);
  C4 mean and sd (ddof 0) over all per-call scores of the calibration episodes; sd floored at 1e-6 x the sd of all
     per-call scores of the detector over val + test of all ten folds;
  C5 column structure and bootstrap draws of the frontier from the full episode sets (identical draws to the
     evaluation); removed episodes just leave their columns.
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"          # before numpy is imported (one thread per worker)
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import argparse  # noqa: E402
import json  # noqa: E402
import multiprocessing as mp  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import q49_lib as L  # noqa: E402

RUN = L.RUN
JOBS = RUN / "scratch/q49/jobs"
G = {}


def calib(k, seed):
    eps, folds = G["eps"], G["folds"]
    succ = L.success_counts(folds, eps)
    cal, short = L.draw_calibration(succ, k, seed)
    return cal, short


def standardise_c3(S, cal, gsd):
    """L.standardise + rule C3 for cells without calibration episodes."""
    eps, folds = G["eps"], G["folds"]
    Z, stats = L.standardise(S, folds, eps, cal, gsd)
    fallback = []
    for (f, role, t), st in stats.items():
        if st is not None:
            continue
        suite = eps[next(i for i in folds[f][role] if eps[i]["task"] == t)]["suite"]
        others = [i for (f2, r2, t2), ids in cal.items()
                  if ids and f2 == f and r2 == role and t2 != t and eps[ids[0]]["suite"] == suite for i in ids]
        x = np.concatenate([S[f][i] for i in others])
        mu, sd = float(x.mean()), max(float(x.std()), 1e-6 * gsd)
        for i in folds[f][role]:
            if eps[i]["task"] == t:
                Z[f][i] = (S[f][i] - mu) / sd
        fallback.append(dict(fold=f, role=role, task=t, n_other_cal_eps=len(others)))
    return Z, fallback


def job(a):
    k, seed, prot, boot = a
    out_p = JOBS / f"k{k}_s{seed}_{prot}.json"
    if out_p.exists():
        return str(out_p), 0.0
    t0 = time.time()
    eps, folds, rows = G["eps"], G["folds"], G["rows"]
    cal, short = calib(k, seed)
    fred = L.reduced_folds(folds, cal)
    std, fb = {}, None
    for r, S in rows.items():
        std[r], fb_r = standardise_c3(S, cal, G["gsd"][r])
        fb = fb_r if fb is None else fb
    do_boot = boot == "all" or seed == 0
    per_std, per_ctl = {}, {}
    for si, s in enumerate(L.SUITES):
        per_std[s] = L.frontier_suite(prot, s, si, std, folds, fred, eps, boot=do_boot)
        ctl = L.frontier_suite(prot, s, si, rows, folds, fred, eps, boot=do_boot)
        # gate + timer does not use scores: identical in both conditions (asserted)
        assert np.allclose(ctl["gate_timer"][0], per_std[s]["gate_timer"][0], equal_nan=True)
        per_ctl[s] = ctl
    res = dict(k=k, seed=seed, prot=prot, boot=do_boot,
               n_removed=dict(val=sum(len(v) for (f, r, _), v in cal.items() if f.startswith(prot) and r == "val"),
                              test=sum(len(v) for (f, r, _), v in cal.items() if f.startswith(prot) and r == "test")),
               n_eval=dict(val=sum(len(fred[f]["val"]) for f in fred if f.startswith(prot)),
                           test=sum(len(fred[f]["test"]) for f in fred if f.startswith(prot))),
               short=[x for x in short if x["fold"].startswith(prot)], fallback=[x for x in fb if x["fold"].startswith(prot)],
               std=dict(frontier=L.frontier_summary(per_std), panel=L.panel_metrics(std, fred, eps, prot)),
               control=dict(frontier=L.frontier_summary(per_ctl), panel=L.panel_metrics(rows, fred, eps, prot)),
               seconds=round(time.time() - t0, 1))
    JOBS.mkdir(parents=True, exist_ok=True)
    tmp = out_p.with_suffix(".tmp")
    tmp.write_text(json.dumps(res, default=float))
    tmp.rename(out_p)
    return str(out_p), time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", default="all", choices=["all", "seed0"])
    ap.add_argument("--k", type=int, nargs="+", default=[5, 10, 20])
    ap.add_argument("--seeds", default="0-19")
    ap.add_argument("--prot", nargs="+", default=["unseen", "seen"])
    ap.add_argument("--nproc", type=int, default=3)
    a = ap.parse_args()
    lo, hi = (int(x) for x in a.seeds.split("-")) if "-" in a.seeds else (int(a.seeds), int(a.seeds))
    eps, folds, rows = L.load_meta(), L.load_folds(), L.load_rows()
    G.update(eps=eps, folds=folds, rows=rows, gsd={r: L.global_sd(S, folds) for r, S in rows.items()})
    jobs = [(k, s, p, a.boot) for s in range(lo, hi + 1) for k in a.k for p in a.prot]
    jobs.sort(key=lambda j: (j[1] != 0, j[0] != 10, j[1], j[0]))          # seed 0 and k = 10 first
    t0 = time.time()
    print(f"[{time.strftime('%H:%M:%S')}] {len(jobs)} jobs, global sd {G['gsd']}", flush=True)
    with mp.get_context("fork").Pool(min(a.nproc, 3)) as pool:
        for n, (p, dt) in enumerate(pool.imap_unordered(job, jobs), 1):
            print(f"[{time.strftime('%H:%M:%S')}] {n}/{len(jobs)} {Path(p).name} {dt:.0f} s (total {time.time() - t0:.0f} s)",
                  flush=True)


if __name__ == "__main__":
    main()
