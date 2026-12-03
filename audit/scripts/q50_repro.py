"""[exp-Q50] Step 2: reproduction WITHOUT standardisation or removal of results/method/frontier_test_posthoc.md
(gate + timer + {stack evidence, STAC-Single, ActProbe} alarm, seen / unseen, per setting and mean over settings) and of
the evaluation's panel numbers (fpr / far_sd at alpha .15, same-task AUROC q .25; results/method/eval/results.pkl,
view 'all', seed mean), from the saved scores.

  export CUDA_VISIBLE_DEVICES=""; nice -n 15 env/bin/python -B scripts/q50_repro.py [--nproc 3]
Out: scratch/q50/repro_jobs/<B>_<prot>.pkl, results/method/q50_repro.json
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import argparse  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import multiprocessing as mp  # noqa: E402
import pickle  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import q50_lib as L  # noqa: E402

RUN = L.RUN
JOBS = RUN / "scratch/q50/repro_jobs"
PAIRS = [("gate+timer+stack evidence", "gate+timer+ActProbe"), ("gate+timer+STAC", "gate+timer+ActProbe"),
         ("gate+timer+stack evidence", "gate+timer+STAC")]


def job(a):
    b, prot = a
    p = JOBS / f"{b}_{prot}.pkl"
    if p.exists():
        return str(p), 0.0
    t0 = time.time()
    recd = L.records(b)
    R = L.roles_full(b, prot)
    sc = L.load_scores(b, prot)
    fr = L.frontier(b, prot, sc, R, R, recd, boot=True)
    pa = L.panel(b, sc, R, list(R))
    JOBS.mkdir(parents=True, exist_ok=True)
    with open(p.with_suffix(".tmp"), "wb") as f:
        pickle.dump(dict(setting=b, protocol=prot, frontier=fr, panel=pa, seconds=time.time() - t0), f, protocol=4)
    p.with_suffix(".tmp").rename(p)
    return str(p), time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nproc", type=int, default=3)
    a = ap.parse_args()
    jobs = [(b, p) for b in L.SETTINGS for p in L.PROTOCOLS]
    t0 = time.time()
    with mp.get_context("fork").Pool(min(a.nproc, 3)) as pool:
        for n, (p, dt) in enumerate(pool.imap_unordered(job, jobs), 1):
            print(f"[{time.strftime('%H:%M:%S')}] {n}/{len(jobs)} {Path(p).name} {dt:.0f} s (total {time.time() - t0:.0f} s)",
                  flush=True)
    res = {}
    for b, prot in jobs:
        with open(JOBS / f"{b}_{prot}.pkl", "rb") as f:
            res[(b, prot)] = pickle.load(f)
    # --- compare curves with the saved results of m_frontier --mode test
    with open(RUN / "scratch/m0/frontier_test_results.pkl", "rb") as f:
        saved = {(r["setting"], r["protocol"]): r for r in pickle.load(f)}
    maxdiff_curves = 0.0
    for c, r in res.items():
        for name in L.ROWS:
            d = float(np.max(np.abs(r["frontier"][name]["C"] - saved[c]["curves"][name])))
            maxdiff_curves = max(maxdiff_curves, d)
    # --- compare differences with the CSV (full precision)
    csvrows = list(csv.DictReader((RUN / "results/method/frontier_test_posthoc.csv").open()))
    maxdiff_csv, ncmp = 0.0, 0
    table = {}
    for prot in L.PROTOCOLS:
        cells = [c for c in res if c[1] == prot]
        for A, B in PAIRS + [(y, x) for x, y in PAIRS]:
            mean = L.diff_stats(np.mean([res[c]["frontier"][A]["C"] for c in cells], 0),
                                np.mean([res[c]["frontier"][B]["C"] for c in cells], 0))
            per = {c[0]: L.diff_stats(res[c]["frontier"][A]["C"], res[c]["frontier"][B]["C"]) for c in cells}
            table[f"{prot}|{A}-{B}"] = dict(mean=mean, per_setting=per)
            for r in csvrows:
                if r["protocol"] != prot or r["rule"] != A or r["reference"] != B:
                    continue
                st = mean if r["setting"] == "MEAN" else per[r["setting"]]
                pairs = [("d_mean3_12", st["mean3_12"][0]), ("lo", st["mean3_12"][1]), ("hi", st["mean3_12"][2])]
                if r["setting"] == "MEAN":
                    pairs += [("d_at5", st["at5"][0]), ("at5_lo", st["at5"][1]), ("at5_hi", st["at5"][2]),
                              ("d_at10", st["at10"][0]), ("at10_lo", st["at10"][1]), ("at10_hi", st["at10"][2])]
                for k, v in pairs:
                    maxdiff_csv = max(maxdiff_csv, abs(float(r[k]) - v))
                    ncmp += 1
    levels = {}
    for prot in L.PROTOCOLS:
        cells = [c for c in res if c[1] == prot]
        rows = [L.GT] + list(L.ROWS)
        levels[prot] = {n: dict(mean=float(np.mean([res[c]["frontier"][n]["C"][0].mean() for c in cells])),
                                per_setting={c[0]: float(res[c]["frontier"][n]["C"][0].mean()) for c in cells},
                                coverage={c[0]: res[c]["frontier"][n]["coverage"] for c in cells}) for n in rows}
    # --- panel against results.pkl (view all, seed mean)
    with open(RUN / "results/method/eval/results.pkl", "rb") as f:
        ev = {(r["setting"], r["protocol"]): r for r in pickle.load(f)}
    name_ev = {"actprobe": "actprobe", "stac": "stac", "stack": "stack_shrunk"}
    maxdiff_panel, panel_tab = 0.0, {}
    for c, r in res.items():
        V = ev[c]["views"]["all"]
        for det, pr in r["panel"].items():
            ref = dict(fpr=V["alarms"][name_ev[det]]["fpr_global"], far_sd=V["alarms"][name_ev[det]]["far_sd_global"],
                       run25=V["auroc"][name_ev[det]]["mean"]["run25"])
            for k, v in ref.items():
                maxdiff_panel = max(maxdiff_panel, abs(v - pr[k]))
            panel_tab[f"{c[0]}|{c[1]}|{det}"] = dict(mine={k: pr[k] for k in ("fpr", "far_sd", "run25", "run25_exact")},
                                                     eval=ref)
    out = dict(max_abs_diff_curves_vs_saved_pkl=maxdiff_curves, max_abs_diff_vs_csv=maxdiff_csv, n_csv_values=ncmp,
               max_abs_diff_panel_vs_results_pkl=maxdiff_panel, levels=levels,
               diffs={k: v for k, v in table.items()}, panel=panel_tab,
               seconds={f"{c[0]}|{c[1]}": r["seconds"] for c, r in res.items()})
    (RUN / "results/method/q50_repro.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(dict(max_abs_diff_curves_vs_saved_pkl=maxdiff_curves, max_abs_diff_vs_csv=maxdiff_csv, n_csv_values=ncmp,
                          max_abs_diff_panel_vs_results_pkl=maxdiff_panel)))


if __name__ == "__main__":
    main()
