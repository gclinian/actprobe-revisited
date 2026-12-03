"""E4: metrics for experiment E = experiment C's metric code (scripts/cv_metrics.py: bench_rows, summarize) run on
E's detectors plus C's detectors (via rl_lib.install). Definitions unchanged: within-fold pairs, pair-weighted
aggregation over folds, cohort-T_g windows, atrisk subset, probe tie snapping, seeds 0/1/2 + 'ens'.

Usage: python -B scripts/rl_metrics.py [--workers 5] [--benchmarks a,b] [--smoke]
Out:   results/runlevel/metrics_long.csv, metrics_summary.csv, metrics_check_vs_C.txt
       (--smoke: results/runlevel/smoke/metrics_*.csv from smoke_runs / smoke_derived, no reuse of C's runs)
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
ap.add_argument("--workers", type=int, default=5)
ap.add_argument("--benchmarks", default=None)
ap.add_argument("--smoke", action="store_true")
a = ap.parse_args()
if a.smoke:
    rl_lib.install(runs=R.RL / "smoke_runs", derived=R.RL / "smoke_derived", reuse_c=False,
                       only_folds=["seen_0"])
    OUT = R.RL / "smoke"
else:
    rl_lib.install()
    OUT = R.RL
OUT.mkdir(parents=True, exist_ok=True)
import cv_metrics as M  # noqa: E402  (uses the patched cv_lib)

BS = a.benchmarks.split(",") if a.benchmarks else R.BENCHMARKS


def main():
    with Pool(min(a.workers, len(BS))) as pool:
        res = pool.map(M.bench_rows, BS)
    rows = [r for x in res for r in x[0]]
    checks = [c for x in res for c in x[1]]
    missing = [m for x in res for m in x[2]]
    cols = list(rows[0])
    with (OUT / "metrics_long.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    summ = M.summarize(rows)
    scol = ["benchmark", "protocol", "detector", "window", "subset", "pooling", "value", "seed0", "seed1", "seed2",
            "mean", "sd", "ens", "n_seeds", "n_fail", "n_succ", "n_pairs", "n_within_pairs", "n_tasks_within",
            "n_task_folds_within", "complete"]
    with (OUT / "metrics_summary.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=scol, extrasaction="ignore")
        w.writeheader()
        w.writerows(summ)
    # cross-check C's detectors against C's own metrics_summary.csv (identical code, identical files)
    lines = [f"official score() checks (full): {len(checks)}", f"missing detector/seed sets: {len(missing)}"]
    lines += [f"  {m}" for m in missing]
    cpath = R.CV / "metrics_summary.csv"
    n_eq = n_diff = 0
    if cpath.exists() and not a.smoke:
        ref = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r
               for r in csv.DictReader(cpath.open())}
        for r in summ:
            if r["detector"] not in R.C_PROBES + R.C_BASELINES:
                continue
            k = (r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"])
            c = ref.get(k)
            if c is None or c["complete"] != "True" or not r["complete"]:
                continue
            for fld in ["mean", "ens"]:
                x, y = r[fld], c[fld]
                if y in ("", "nan") or (isinstance(x, float) and math.isnan(x)):
                    continue
                if abs(float(y) - x) < 1e-12:
                    n_eq += 1
                else:
                    n_diff += 1
                    lines.append(f"DIFF {k} {fld}: E {x} vs C {y}")
    lines.insert(0, f"C detectors vs results/audit_CV/metrics_summary.csv: {n_eq} equal, {n_diff} different")
    (OUT / "metrics_check_vs_C.txt").write_text("\n".join(lines) + "\n")
    print(lines[0], lines[1], lines[2], f"rows={len(rows)} summary={len(summ)}")


if __name__ == "__main__":
    main()
