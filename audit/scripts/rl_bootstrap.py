"""E5: paired bootstrap = experiment C's scripts/cv_bootstrap.py::cell (imported unchanged: 2000 resamples,
outcome-stratified episode bootstrap within fold + task-cluster bootstrap, same resample indices for all detectors
of a (benchmark, protocol) cell -> paired differences; percentile 95 % intervals), on E's detectors.
Differences: ev_* - stac_cumsum, ev_* - full (RUN), comp_* / compknn_* - full (PAPER and RUN), stac_tasknorm -
stac_cumsum. All of C's metrics (PAPER, RUN, RUN_q10, RUN_q50) are computed for every pair.
Usage: python -B scripts/rl_bootstrap.py [--n-boot 2000] [--workers 5] [--smoke]
Out:   results/runlevel/bootstrap.csv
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rl_common as R  # noqa: E402
import rl_lib  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--n-boot", type=int, default=2000)
ap.add_argument("--workers", type=int, default=5)
ap.add_argument("--smoke", action="store_true")
a = ap.parse_args()
if a.smoke:
    L = rl_lib.install(runs=R.RL / "smoke_runs", derived=R.RL / "smoke_derived", reuse_c=False,
                       only_folds=["seen_0"])
    OUT = R.RL / "smoke"
else:
    L = rl_lib.install()
    OUT = R.RL
import cv_bootstrap as CB  # noqa: E402

CB.DETS = ["full", "feat_only", "lang_only", "task_prior", "stac_cumsum", "stac_tasknorm"] + rl_lib.EV + R.COMP + R.COMPKNN
CB.DIFFS = ([(e, "stac_cumsum") for e in rl_lib.EV] + [(e, "full") for e in rl_lib.EV]
            + [(c, "full") for c in R.COMP + R.COMPKNN] + [("stac_tasknorm", "stac_cumsum"), ("stac_tasknorm", "full")]
            # added for the lead's Q1/Q2/Q3 report: objectives vs pooled BCE, ten vs two features, composed vs STAC
            + [("ev_bal2", "ev_pool2"), ("ev_res2", "ev_pool2"), ("ev_bal10", "ev_pool10"), ("ev_res10", "ev_pool10"),
               ("ev_bal10", "ev_bal2"), ("ev_res10", "ev_res2"), ("ev_pool10", "ev_pool2")]
            + [(c, "stac_cumsum") for c in R.COMP + R.COMPKNN])


def main():
    jobs = [(b, p, a.n_boot) for b in R.BENCHMARKS for p in ["seen", "unseen"]]
    with Pool(a.workers) as pool:
        res = pool.map(CB.cell, jobs)
    rows = [r for x in res for r in x]
    # point estimates must equal metrics_summary.csv
    ms = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r
          for r in csv.DictReader((OUT / "metrics_summary.csv").open())}
    n_chk = 0
    for r in rows:
        if r["kind"] != "single":
            continue
        m = ms.get((r["benchmark"], r["protocol"], r["detector"]) + CB.METRICS[r["metric"]])
        if m is None:
            continue
        ref = m["ens"] if (r["detector"] in L.PROBES and r["seedset"] == "ens") else \
            (m["seed0"] if r["detector"] in L.PROBES else m["value"])
        if ref not in ("", "nan") and not math.isnan(r["point"]):
            assert abs(float(ref) - r["point"]) < 1e-9, (r, ref)
            n_chk += 1
    with (OUT / "bootstrap.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"bootstrap rows {len(rows)}; point estimates checked against metrics_summary.csv: {n_chk}")


if __name__ == "__main__":
    main()
