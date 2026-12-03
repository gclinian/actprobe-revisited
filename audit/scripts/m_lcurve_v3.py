"""[exp-M0] Batch 3, item 1 — LEARNING-CURVE DIAGNOSTIC (promotes nothing; DR-M4 (6)).

GR00T seen and pi0.5 single-stage seen, development protocol v3 units (outer folds 0-3 x inner 2-fold): the fit
part of every unit is cut to n in SIZES episodes by task-and-outcome-stratified subsampling (proportional
allocation, largest remainder; 3 subsampling seeds), the held-out part is unchanged. Variants stack_shrunk and
d1_gbt_all_tstd against STAC-Single (training-free: the same at every size). Same-task AUROC (q .25, pairs inside one
inner held-out part); difference to STAC-Single with a task-level 95 % interval (2,000 draws, tasks resampled;
the per-draw difference is averaged over the 3 seeds). A size larger than a unit's fit part is not run (n/a).
Usage: python -B scripts/m_lcurve_v3.py --commit HASH
Out: results/method/lcurve_v3.csv, results/method/lcurve_v3.md
"""
import argparse
import csv
import json
import math
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
for v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[v] = "1"
RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
import numpy as np  # noqa: E402

from method import data_v3 as DV  # noqa: E402

DV.enter_screening_mode()
from method import panel_v2 as P  # noqa: E402

P.D = DV
from method import variants as VR  # noqa: E402
from method.variants.base import Ctx  # noqa: E402

SETS = ["groot_robocasa", "pi05_robocasa"]
VARS = ["stack_shrunk", "d1_gbt_all_tstd"]
SIZES = [200, 400, 800, 1600, "full"]
SEEDS = [0, 1, 2]
OUT = RUN / "results/method"


def subsample(eps, n, seed):
    strata = {}
    for e in eps:
        strata.setdefault((e["task_id"], int(e["label"])), []).append(e)
    keys = sorted(strata)
    N = len(eps)
    quota = {k: n * len(strata[k]) / N for k in keys}
    base = {k: int(math.floor(q)) for k, q in quota.items()}
    rest = n - sum(base.values())
    for k in sorted(keys, key=lambda k: -(quota[k] - base[k]))[:rest]:
        base[k] += 1
    rng = np.random.default_rng(seed)
    out = []
    for k in keys:
        g = strata[k]
        idx = rng.choice(len(g), size=min(base[k], len(g)), replace=False)
        out += [g[i] for i in sorted(idx)]
    return out


def job(args):
    b, v, size, seed = args
    units = DV.folds(b, "seen")
    per_outer = {k: {} for k in DV.OUTER}
    t0 = time.process_time()
    nfit = []
    for u in units:
        sp = DV.screening_split(b, u)
        fit = DV.episodes(b, sp["fit"])
        if size != "full":
            if size >= len(fit):
                return dict(b=b, v=v, size=size, seed=seed, na=True, n_fit=len(fit))
            fit = subsample(fit, size, 1000 * seed + 10 * sp["outer"] + sp["inner"])
        nfit.append(len(fit))
        ctx = Ctx(b, u, sp, DV)
        dev = [{k: x for k, x in e.items() if k != "label"} for e in DV.episodes(b, sp["dev"])]
        m = VR.make(v)
        m.fit(ctx, fit)
        for e, (s, ev) in zip(dev, m.score(ctx, dev)):
            per_outer[sp["outer"]][e["audit_id"]] = (np.asarray(s, float), np.asarray(ev, float))
    a = P.auroc(b, "seen", per_outer, 1)
    return dict(b=b, v=v, size=size, seed=seed, na=False, run25=a["run25"], task=a["task_run25"],
                n_fit_mean=float(np.mean(nfit)), cpu=time.process_time() - t0, pairs=a["n_pairs_run25"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", required=True)
    ap.add_argument("--procs", type=int, default=5)
    a = ap.parse_args()
    jobs = [(b, "ref_stac", "full", 0) for b in SETS]
    for b in SETS:
        for v in VARS:
            for size in SIZES:
                for seed in (SEEDS if size != "full" else [0]):
                    jobs.append((b, v, size, seed))
    with Pool(min(a.procs, 6)) as pool:
        res = pool.map(job, jobs, chunksize=1)
    stac = {r["b"]: r for r in res if r["v"] == "ref_stac"}
    rows = []
    L = ["# LEARNING-CURVE DIAGNOSTIC (promotes nothing; DR-M4 (6)) — development protocol v3", "",
         f"Commit {a.commit}. `scripts/m_lcurve_v3.py`. Seen protocol, units = outer folds 0-3 x inner 2-fold; the fit "
         "part of every unit cut to n episodes (task-and-outcome-stratified subsampling, seeds 0-2; `full` = the whole "
         "fit part, one run), the held-out parts unchanged. Same-task AUROC q .25 (pairs inside one held-out part). "
         "Δ = variant − STAC-Single, task-level 95 % interval (per-draw Δ averaged over the seeds). n/a = n is larger "
         "than the units' fit parts.", ""]
    for b in SETS:
        st = stac[b]
        L += [f"## {b} (STAC-Single {st['run25']:.1f}; {st['pairs']} same-task pairs; mean fit part of a unit "
              f"{st['n_fit_mean']:.0f} episodes)", "",
              "| variant | n (fit episodes per unit) | RUN.25 per seed | mean | Δ STAC [task 95 %] | CPU s (all seeds) |",
              "|---|---|---|---|---|---|"]
        for v in VARS:
            for size in SIZES:
                rs = [r for r in res if r["b"] == b and r["v"] == v and r["size"] == size]
                if any(r["na"] for r in rs):
                    L.append(f"| {v} | {size} | n/a (fit parts have {rs[0]['n_fit']} episodes) | | | |")
                    rows.append(dict(setting=b, variant=v, size=size, na=True))
                    continue
                diffs = []
                for r in rs:
                    x, y = P.boot_setting(b, r["task"], st["task"], "run25")
                    diffs.append(x - y)
                d = np.mean(np.stack(diffs), 0)
                lo, hi = P.interval(d)
                m = float(np.mean([r["run25"] for r in rs]))
                n_lab = f"{size}" if size != "full" else f"full ({rs[0]['n_fit_mean']:.0f})"
                seeds_txt = ", ".join("%.1f" % r["run25"] for r in rs)
                L.append(f"| {v} | {n_lab} | {seeds_txt} | {m:.1f} | "
                         f"{m - st['run25']:+.1f} [{lo:+.1f}, {hi:+.1f}] | {sum(r['cpu'] for r in rs):.0f} |")
                rows.append(dict(setting=b, variant=v, size=size, n_fit=rs[0]["n_fit_mean"], run25=m,
                                 stac=st["run25"], d=m - st["run25"], lo=lo, hi=hi, seeds=[r["run25"] for r in rs],
                                 cpu=sum(r["cpu"] for r in rs)))
        L.append("")
    (OUT / "lcurve_v3.md").write_text("\n".join(L) + "\n")
    with (OUT / "lcurve_v3.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["setting", "variant", "size", "n_fit", "run25", "stac", "d", "lo", "hi", "seeds", "cpu", "na"])
        w.writeheader()
        w.writerows(rows)
    print("wrote lcurve_v3.md")


if __name__ == "__main__":
    main()
