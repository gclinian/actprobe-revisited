"""Review tables (exp-V4), helper for T1/T2: episode- and task-cluster bootstrap of ActProbe(full) - STAC-Single
with the `official_q25` window (test-fold T_g), which results/audit_CV/bootstrap.csv does not contain.

Pure reuse of scripts/cv_bootstrap.py::cell (read-only import): the resample indices are drawn before any metric
is evaluated (task multiplicities, then per-fold outcome-stratified episode weights, same RNG seed per cell), so
restricting the detector list / adding metrics leaves the resamples identical to those of bootstrap.csv.
Check: the q025 PAPER / RUN rows recomputed here must equal bootstrap.csv exactly (asserted).
Usage: python -B scripts/review_tables_boot_official.py [--n-boot 2000] [--workers 3]
Out:   results/review_tables/boot_official_q25.csv
"""
import argparse
import csv
import math
import os
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv_bootstrap as CB  # noqa: E402

CB.METRICS = {"PAPER": ("q025", "all", "pooled"), "RUN": ("q025", "atrisk", "within"),
              "PAPER_official": ("official_q25", "all", "pooled"), "RUN_official": ("official_q25", "atrisk", "within")}
CB.DETS = ["full", "stac_cumsum"]
CB.DIFFS = [("full", "stac_cumsum")]
CB.SEEDSETS = ["ens", 0]
OUT = CB.L.RUN / "results/review_tables/boot_official_q25.csv"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=2000)
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    jobs = [(b, p, a.n_boot) for b in CB.L.BENCHMARKS for p in CB.L.PROTOCOLS]
    with Pool(min(a.workers, 3)) as pool:
        res = pool.map(CB.cell, jobs)
    rows = [r for x in res for r in x]
    ref = {}
    for r in csv.DictReader((CB.L.CV / "bootstrap.csv").open()):
        ref[(r["benchmark"], r["protocol"], r["metric"], r["seedset"], r["detector"])] = r
    n_chk = 0
    for r in rows:
        if r["metric"] in ("PAPER", "RUN"):
            q = ref[(r["benchmark"], r["protocol"], r["metric"], str(r["seedset"]), r["detector"])]
            for k in ["point", "ep_lo", "ep_hi", "task_lo", "task_hi"]:
                x, y = float(q[k]), float(r[k])
                assert (math.isnan(x) and math.isnan(y)) or abs(x - y) < 1e-9, (r, q, k)
            n_chk += 1
    print(f"q025 rows identical to results/audit_CV/bootstrap.csv: {n_chk}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("wrote", OUT, len(rows))


if __name__ == "__main__":
    main()
