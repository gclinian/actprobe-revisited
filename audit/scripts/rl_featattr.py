"""E8 (lead's addition 2): single-feature attribution without training.
For every shipped per-step scalar j (ep["raw10"], OpenVLA ep["raw_full"]; loader column order lib.data.METRIC_KEYS):
  runmax_j : per-step score s * x_j(t)            -> window max over the first c steps = running max (sign s)
  cumsum_j : per-step score s * cumsum(x_j)(t)    -> window max over the first c steps
Sign s in {+1, -1} chosen per fold on the TRAIN split by the same-task at-risk AUROC at q = 0.25 (the target metric;
ties -> +1). Test metric = C's RUN: within-task, at-risk, q = 0.25 (cohort T_g), pairs formed within each test fold,
aggregated over the folds of a protocol by pair counts (cv_lib.cut_for / window_scores / fold_stats; deterministic
scores, no tie snapping, as C's baselines). Also the pooled PAPER value and the test RUN of both fixed signs
(run_plus / run_minus) for transparency: for features that are 0 at the first step, the '-' running max is -min = 0
(constant) and gives exactly 0.5, so a '-' choice on train can yield a degenerate 50.0 (same quirk as C's tce_cal).
Usage: python -B scripts/rl_featattr.py [--benchmarks a,b]
Out:   results/runlevel/feature_attribution.csv
"""
import argparse
import csv
import os
import subprocess
import sys
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"]:
    os.environ.setdefault(_v, "1")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rl_common as R  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--benchmarks", default=",".join(R.BENCHMARKS))
ap.add_argument("--one", default=None)
a = ap.parse_args()

if a.one is None:      # one subprocess per benchmark (each benchmark has its own `lib` package)
    rows = []
    for b in a.benchmarks.split(","):
        out = R.RL / f"feature_attribution_{b}.csv"
        subprocess.run([sys.executable, "-B", __file__, "--one", b], check=True)
        rows += list(csv.DictReader(out.open()))
        out.unlink()
    with (R.RL / "feature_attribution.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {R.RL / 'feature_attribution.csv'} ({len(rows)} rows)")
    sys.exit(0)

B = a.one
import cv_common as C  # noqa: E402
C.setup_paths(B)
import numpy as np  # noqa: E402
import cv_lib as L  # noqa: E402
from lib import data  # noqa: E402

episodes, embeddings, index, EMB_KEY, setting = C.load_benchmark(B)
KEY = R.full_key(B)
NF = len(data.METRIC_KEYS)


def series(eps, j, kind, s):
    out = []
    for e in eps:
        x = e[KEY][:, j].astype(np.float64)
        out.append(s * (x if kind == "runmax" else np.cumsum(x)))
    return out


def stats(eps, sc, window="q025"):
    cut, raw = L.cut_for(eps, window, B)
    v = L.window_scores(sc, cut)
    y = np.array([int(e["label"]) for e in eps])
    t = np.array([e["task_id"] for e in eps])
    lens = np.array([e["length"] for e in eps])
    m = lens >= raw
    st = L.fold_stats(v[m], v[m], y[m], t[m])
    up, pp = L.u_pairs(v, y)
    return st["u_within"], st["p_within"], up, pp


rows = []
for prot in ["seen", "unseen"]:
    acc = {}
    for fold in L.folds(B, prot):
        part, fx = C.build_partition(B, fold, index)
        for j in range(NF):
            for kind in ["runmax", "cumsum"]:
                # both signs evaluated explicitly (window max of -x = -min x, not the negation of max x)
                uw, pw, _, _ = stats(part["train"], series(part["train"], j, kind, +1))
                un, pn, _, _ = stats(part["train"], series(part["train"], j, kind, -1))
                s = +1 if (pw == 0 or uw / pw >= un / pn) else -1
                u, p, up, pp = stats(part["test"], series(part["test"], j, kind, s))
                u1, p1, _, _ = stats(part["test"], series(part["test"], j, kind, +1))
                u2, p2, _, _ = stats(part["test"], series(part["test"], j, kind, -1))
                a_ = acc.setdefault((j, kind), dict(U=0., P=0., UP=0., PP=0., plus=0, n=0, U1=0., U2=0.))
                a_["U1"] += u1
                a_["U2"] += u2
                a_["U"] += u
                a_["P"] += p
                a_["UP"] += up
                a_["PP"] += pp
                a_["plus"] += s > 0
                a_["n"] += 1
    for (j, kind), v in sorted(acc.items()):
        rows.append(dict(benchmark=B, protocol=prot, col=j, feature=data.METRIC_KEYS[j], kind=kind,
                         run=v["U"] / v["P"] if v["P"] else float("nan"), n_within_pairs=v["P"],
                         paper=v["UP"] / v["PP"] if v["PP"] else float("nan"),
                         run_plus=v["U1"] / v["P"] if v["P"] else float("nan"),
                         run_minus=v["U2"] / v["P"] if v["P"] else float("nan"),
                         folds_sign_plus=v["plus"], n_folds=v["n"]))
with (R.RL / f"feature_attribution_{B}.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(B, "done", flush=True)
