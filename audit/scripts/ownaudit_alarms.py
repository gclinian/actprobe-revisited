"""F-audit A4 alarms = experiment C's alarm code (scripts/cv_alarms.py: run_fold / cell / hypervolume; imported, not
edited) on the F-audit detectors. Global conformal threshold tau = fcp_tau(window-max scores of the fold's
VALIDATION successes, alpha), window q = 0.25 of the cohort T_g, alarm = test window-max >= tau; per-task alarm
rates at alpha = 0.15; within-task informedness = pair-weighted mean of TPR_g - FPR_g.
Added here: false-alarm rate on successes / detection rate on failures by thirds of tasks sorted by the task's
failure rate in the setting (all episodes; np.array_split of the ascending order, ties by task name), summed over
folds and model seeds (as rounds/02/REPORT.md); and per task.
Usage: python -B scripts/ownaudit_alarms.py
Out: results/own/audit/alarms_{fold,task,sweep,agg,thirds}.csv
"""
import csv
import math
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402
import ownaudit_lib  # noqa: E402

L = ownaudit_lib.install()
import cv_alarms as CA  # noqa: E402
import numpy as np  # noqa: E402

CA.DETS = ["full", "feat_only", "lang_only", "safe_mlp", "safe_lstm", "task_prior", "stac_single", "stac_energy",
           "stac_multi", "samp_var_cum", "hs0_logreg", "init_knn"]
METRICS = ["fpr015", "tpr015", "f1015", "tdet015", "pearson_fold", "spearman_fold", "pearson_units",
           "spearman_units", "informedness_within", "hypervolume"]


def nanmean(x):
    x = [v for v in x if v is not None and not (isinstance(v, float) and math.isnan(v))]
    return float(np.mean(x)) if x else float("nan")


def main():
    jobs = [(b, p) for b in L.BENCHMARKS for p in L.PROTOCOLS]
    with Pool(4) as pool:
        res = pool.map(CA.cell, jobs)
    fold_rows = [r for x in res for r in x[0]]
    task_rows = [r for x in res for r in x[1]]
    sweep_rows = [r for x in res for r in x[2]]
    for name, rows in [("alarms_fold.csv", fold_rows), ("alarms_task.csv", task_rows), ("alarms_sweep.csv", sweep_rows)]:
        with (O.AUD / name).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    agg = []
    for b in L.BENCHMARKS:
        for prot in L.PROTOCOLS:
            for det in CA.DETS:
                per_seed = defaultdict(list)
                for r in fold_rows:
                    if r["benchmark"] == b and r["protocol"] == prot and r["detector"] == det:
                        per_seed[r["seed"]].append(r)
                if not per_seed:
                    continue
                row = dict(benchmark=b, protocol=prot, detector=det, n_seeds=len(per_seed))
                for m in METRICS:
                    vals = [nanmean([r[m] for r in rs]) for rs in per_seed.values()]
                    vals = [v for v in vals if not math.isnan(v)]
                    row[m + "_mean"] = float(np.mean(vals)) if vals else float("nan")
                    row[m + "_sd"] = float(np.std(vals, ddof=1)) if len(vals) > 1 else float("nan")
                agg.append(row)
    with (O.AUD / "alarms_agg.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(agg[0]))
        w.writeheader()
        w.writerows(agg)
    # thirds by task failure rate (setting cohort)
    th = []
    for b in L.BENCHMARKS:
        em = L.meta(b)["episodes"]
        nf, nn = defaultdict(int), defaultdict(int)
        for e in em.values():
            nf[e["task"]] += e["label"]
            nn[e["task"]] += 1
        order = sorted(nn, key=lambda t: (nf[t] / nn[t], t))
        thirds = {t: k for k, grp in enumerate(np.array_split(np.array(order, dtype=object), 3)) for t in grp}
        for prot in L.PROTOCOLS:
            for det in CA.DETS:
                rs = [r for r in task_rows if r["benchmark"] == b and r["protocol"] == prot and r["detector"] == det]
                if not rs:
                    continue
                for k in range(3):
                    sub = [r for r in rs if thirds[r["task"]] == k]
                    fa = sum(r["fpr_g"] * r["n_succ"] for r in sub if r["n_succ"])
                    ns = sum(r["n_succ"] for r in sub)
                    de = sum(r["tpr_g"] * r["n_fail"] for r in sub if r["n_fail"])
                    nfl = sum(r["n_fail"] for r in sub)
                    tasks = sorted({r["task"] for r in sub})
                    th.append(dict(benchmark=b, protocol=prot, detector=det, third=["easy", "middle", "hard"][k],
                                   n_tasks=len(tasks), fail_rate_lo=min(nf[t] / nn[t] for t in tasks) if tasks else float("nan"),
                                   fail_rate_hi=max(nf[t] / nn[t] for t in tasks) if tasks else float("nan"),
                                   n_succ_x_seeds=ns, n_fail_x_seeds=nfl,
                                   false_alarm_rate=fa / ns if ns else float("nan"),
                                   detection_rate=de / nfl if nfl else float("nan")))
    with (O.AUD / "alarms_thirds.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(th[0]))
        w.writeheader()
        w.writerows(th)
    print(f"fold rows {len(fold_rows)}, task rows {len(task_rows)}, sweep rows {len(sweep_rows)}, thirds {len(th)}")


if __name__ == "__main__":
    main()
