#!/usr/bin/env python
"""[lead] Does the consistency error go with motion or against it?

For every episode of a feature set (wm_an feature jsonl, channel fields required), the Spearman correlation over
policy queries k >= 1 between the consistency error without the gripper dimension (tce_sse_trans + tce_sse_rot) and
the squared magnitude of the executed translation + rotation actions (acm_ss_trans + acm_ss_rot). Reported: median
over episodes (successes / failures) and the correlation pooled over all queries.

usage: scripts/wm_an_tce_motion.py TAG [TAG ...]   -> results/an/tce_motion.csv
"""
import csv, json, os, sys, warnings
import numpy as np
from scipy.stats import spearmanr

warnings.filterwarnings("ignore")
R = os.environ["WM_RUN"]
rows = []
for tag in sys.argv[1:]:
    d = f"{R}/data/an/features/{tag}/metrics_logs"
    eps = [json.loads(l) for f in sorted(os.listdir(d)) for l in open(f"{d}/{f}")]
    if "tce_sse_trans" not in eps[0]["steps"][1]:
        rows.append(dict(tag=tag, note="no channel fields (features only)"))
        continue
    per = {True: [], False: []}
    pool = {True: ([], []), False: ([], [])}
    for e in eps:
        st = e["steps"][1:]
        if len(st) < 6:
            continue
        tce = np.array([s["tce_sse_trans"] + s["tce_sse_rot"] for s in st])
        mot = np.array([s["acm_ss_trans"] + s["acm_ss_rot"] for s in st])
        if tce.std() == 0 or mot.std() == 0:
            continue
        ok = bool(e["success"])
        per[ok].append(spearmanr(tce, mot).statistic)
        pool[ok][0].extend(tce)
        pool[ok][1].extend(mot)
    def med(x):
        return round(float(np.median(x)), 3) if x else ""
    def pooled(p):
        return round(float(spearmanr(*p).statistic), 3) if p[0] else ""
    rows.append(dict(tag=tag, n_success=len(per[True]), n_failure=len(per[False]),
                     median_rho_success=med(per[True]), median_rho_failure=med(per[False]),
                     pooled_rho_success=pooled(pool[True]), pooled_rho_failure=pooled(pool[False]), note=""))
keys = ["tag", "n_success", "n_failure", "median_rho_success", "median_rho_failure", "pooled_rho_success",
        "pooled_rho_failure", "note"]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "an", "tce_motion.csv")
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys)
    w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, "") for k in keys})
print(open(out).read())
