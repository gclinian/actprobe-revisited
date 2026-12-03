"""[exp-Q50] Q52 (predictions.tsv commit b027bde): the released-data comparisons with ActProbe as its three-seed
ENSEMBLE (mean of the seeds' per-call scores). Saved scores only; no standardisation; nothing removed.

Code paths (imported, not re-written; both modules have a __main__ guard, importing runs nothing):
  * scripts/m_eval.py: ref_scores / var_scores (score access), ens (per-call seed mean), aurocs (paper metric of the
    composed score, same-task AUROC q .25 of the evidence; probes tie-snapped), Boot (paired bootstrap draws, seed
    BOOT_SEED + 1000 * setting index + 100 * unseen + 10 * view index, view 'all' = 0), alarms (fpr at alpha .15).
    This is the path that produced results/method/eval/{results.pkl, cells.csv, means.csv, m_eval_report.md}.
  * scripts/q50_lib.frontier = m_frontier.py --mode test (DR-M5 frontier, task draws panel_v2._draws).
Per (setting, protocol) job: seed-mean rows (reproduction) and ensemble rows of ActProbe and of the stack.

  export CUDA_VISIBLE_DEVICES=""; nice -n 15 env/bin/python -B scripts/q52_run.py [--nproc 3]
Out: scratch/q52/jobs/<B>_<prot>.pkl
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"          # before numpy is imported (one thread per worker)
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import argparse  # noqa: E402
import multiprocessing as mp  # noqa: E402
import pickle  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import q50_lib as L  # noqa: E402
import m_eval as ME  # noqa: E402  (guarded by __main__)

RUN = L.RUN
JOBS = RUN / "scratch/q52/jobs"
TAG = "test_ec64ef7"


def check_same(per_seed, R, name):
    """The three seeds score the same episodes (same ids per fold and role) with the same number of calls."""
    bad = []
    for f in R:
        for g in ("val", "test"):
            ids0 = list(per_seed[0][f][g].keys())
            if sorted(ids0) != sorted(R[f][g]):
                bad.append((name, f, g, "ids differ from fold"))
            for s in per_seed[1:]:
                if sorted(s[f][g].keys()) != sorted(ids0):
                    bad.append((name, f, g, "ids differ between seeds"))
                    continue
                for i in ids0:
                    for j in (0, 1):
                        if len(s[f][g][i][j]) != len(per_seed[0][f][g][i][j]):
                            bad.append((name, f, g, i, "length differs"))
    return bad


def job(a):
    b, prot = a
    p = JOBS / f"{b}_{prot}.pkl"
    if p.exists():
        return str(p), 0.0
    t0 = time.time()
    folds = ME.D.folds(b, prot)
    R = {f: ME.roles(b, f, False) for f in folds}
    # --- scores through m_eval's own access functions
    ap = [{f: ME.ref_scores(b, f, "full", s, R[f], False)[0] for f in folds} for s in ME.SEEDS]
    st = [{f: ME.var_scores(TAG, "stack_shrunk", b, f, s) for f in folds} for s in ME.SEEDS]
    stac = {f: ME.ref_scores(b, f, "stac_cumsum", None, R[f], False)[0] for f in folds}
    bad = check_same(ap, R, "actprobe") + check_same(st, R, "stack")
    if bad:
        raise RuntimeError(f"seed mismatch {b} {prot}: {bad[:5]}")
    ap_ens = {f: ME.ens([x[f] for x in ap]) for f in folds}
    st_ens = {f: ME.ens([x[f] for x in st]) for f in folds}
    # --- AUROCs (paper of the composed score / same-task q .25 of the evidence) and paired draws, view 'all'
    bt = ME.Boot(b, R, folds, ME.BOOT_SEED + 1000 * ME.D.SETTINGS.index(b) + 100 * (prot == "unseen") + 10 * 0)
    au, dr = {}, {}
    for name, seeds, ensd, snap in (("actprobe", ap, ap_ens, True), ("stack", st, st_ens, False)):
        ps = [ME.aurocs(b, s_, R, folds, snap) for s_ in seeds]
        au[name] = dict(seeds=ps, mean={k: float(np.mean([x[k] for x in ps])) for k in ps[0]},
                        ens=ME.aurocs(b, ensd, R, folds, snap))
        d_s = [bt.auroc_draws(b, R, folds, s_, snap) for s_ in seeds]
        dr[name] = dict(mean={wn: np.mean([x[wn] for x in d_s], 0) for wn in bt.W},
                        ens=bt.auroc_draws(b, R, folds, ensd, snap))
    # --- alarms at alpha .15 (global threshold), seed mean and ensemble
    al = {}
    for name, seeds, ensd in (("actprobe", ap, ap_ens), ("stack", st, st_ens)):
        a_s = [ME.alarms(b, s_, R, folds) for s_ in seeds]
        al[name] = dict(mean={k: float(np.nanmean([x[k] for x in a_s])) for k in a_s[0]}, ens=ME.alarms(b, ensd, R, folds))
    # --- frontier (m_frontier test procedure): per-call evidence of the stack, raw ActProbe score
    recd = L.records(b)
    Rl = {f: dict(train=R[f]["train"], val=R[f]["val"], test=R[f]["test"]) for f in folds}
    ev = lambda d: {f: {g: {i: np.asarray(d[f][g][i][1], np.float64) for i in d[f][g]} for g in ("val", "test")} for f in d}  # noqa: E731
    sc_mean = {"actprobe": {s: ev(ap[s]) for s in range(3)}, "stack": {s: ev(st[s]) for s in range(3)},
               "stac": {None: ev(stac)}}
    sc_ens = {"actprobe": {"ens": ev(ap_ens)}, "stack": {"ens": ev(st_ens)}, "stac": {None: ev(stac)}}
    fr_mean = L.summarise(L.frontier(b, prot, sc_mean, Rl, Rl, recd, gt=True))
    fr_ens = L.summarise(L.frontier(b, prot, sc_ens, Rl, Rl, recd, gt=False))
    res = dict(setting=b, protocol=prot, auroc=au, draws=dr, alarms=al, frontier=dict(mean=fr_mean, ens=fr_ens),
               n_test=sum(len(R[f]["test"]) for f in folds), seconds=time.time() - t0)
    JOBS.mkdir(parents=True, exist_ok=True)
    with open(p.with_suffix(".tmp"), "wb") as fh:
        pickle.dump(res, fh, protocol=4)
    p.with_suffix(".tmp").rename(p)
    return str(p), time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nproc", type=int, default=3)
    a = ap.parse_args()
    jobs = [(b, p) for b in ["groot_robocasa", "pi05_robocasa", "pi0_libero", "openvla_libero", "pi05_robocasa_multistage"]
            for p in L.PROTOCOLS]
    t0 = time.time()
    with mp.get_context("fork").Pool(min(a.nproc, 3)) as pool:
        for n, (p, dt) in enumerate(pool.imap_unordered(job, jobs), 1):
            print(f"[{time.strftime('%H:%M:%S')}] {n}/{len(jobs)} {Path(p).name} {dt:.0f} s (total {time.time() - t0:.0f} s)",
                  flush=True)


if __name__ == "__main__":
    main()
