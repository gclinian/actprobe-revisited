"""[exp-Audit8] Level-2 aggregation of Q50 / Q50b (ActProbe's released data) from scratch/q50/jobs/*.pkl.

Own code: per job (design, setting, protocol, k, seed) the frontier arrays 'm' (index 0 = point, 1..2000 = task
bootstrap draws of the 3-12 % mean) of each rule; per draw seed: mean over the five settings of (A - B), draw-wise
for the interval (2.5 / 97.5 percentiles of draws 1..2000). Then over the 20 seeds: mean, min, max, positives,
intervals including / excluding zero; per-setting means; level drops vs control (Q50b (d)); leave-one-out rows.
Output scratch/audit8/q50_l2.tsv. Read-only.
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import glob
import json
import pickle
import re
import numpy as np

R = _AUDIT_ROOT
SETS = ["pi0_libero", "openvla_libero", "groot_robocasa", "pi05_robocasa", "pi05_robocasa_multistage"]
ST, AP, TF, GT = "gate+timer+stack evidence", "gate+timer+ActProbe", "gate+timer+STAC", "gate+timer"
PAIRS = {"stack-ActProbe": (ST, AP), "STAC-ActProbe": (TF, AP), "stack-STAC": (ST, TF)}
pat = re.compile(r"(q50b|q50|loo)_(.+)_(seen|unseen)_k(\d+)_s(\d+)\.pkl$")
J = {}
for f in glob.glob(f"{R}/scratch/q50/jobs/*.pkl"):
    m = pat.search(os.path.basename(f))
    des, st, prot, k, s = m.group(1), m.group(2), m.group(3), int(m.group(4)), int(m.group(5))
    J[(des, st, prot, k, s)] = pickle.load(open(f, "rb"))

lines = ["design\tprot\tk\tcond\tquantity\tmean\tmin\tmax\tn_pos\tn_incl0\tn_excl0\tdraw0_ci"]


def frontier(job, cond, rule):
    return np.asarray(job[cond]["frontier"][rule]["m"], float)


def summarise(des, prot, k, settings, cond):
    seeds = sorted({key[4] for key in J if key[0] == des and key[2] == prot and key[3] == k})
    for lab, (A, B) in PAIRS.items():
        pts, incl, ci0 = [], 0, None
        for s in seeds:
            d = np.mean([frontier(J[(des, b, prot, k, s)], cond, A) - frontier(J[(des, b, prot, k, s)], cond, B)
                         for b in settings], 0)
            lo, hi = np.percentile(d[1:], 2.5), np.percentile(d[1:], 97.5)
            pts.append(d[0])
            incl += int(lo <= 0 <= hi)
            if s == 0:
                ci0 = (lo, hi)
        pts = np.array(pts)
        lines.append(f"{des}\t{prot}\t{k}\t{cond}\t{lab}\t{pts.mean():+.4f}\t{pts.min():+.4f}\t{pts.max():+.4f}\t"
                     f"{int((pts > 0).sum())}\t{incl}\t{len(seeds) - incl}\t[{ci0[0]:+.3f}, {ci0[1]:+.3f}]")
        if lab == "stack-ActProbe":
            for b in settings:
                v = np.array([frontier(J[(des, b, prot, k, s)], cond, A)[0] - frontier(J[(des, b, prot, k, s)], cond, B)[0]
                              for s in seeds])
                lines.append(f"{des}\t{prot}\t{k}\t{cond}\t{lab} {b}\t{v.mean():+.4f}\t{v.min():+.4f}\t{v.max():+.4f}\t"
                             f"{int((v > 0).sum())}\t\t\t")
    for rule in (ST, AP, TF, GT):
        v = np.array([np.mean([frontier(J[(des, b, prot, k, s)], cond, rule)[0] for b in settings]) for s in seeds])
        lines.append(f"{des}\t{prot}\t{k}\t{cond}\tlevel {rule}\t{v.mean():.4f}\t{v.min():.4f}\t{v.max():.4f}\t\t\t\t")
    return seeds


for des, prot, ks, settings in (("q50", "unseen", (5, 10, 20), SETS), ("q50b", "seen", (3, 5, 10), SETS),
                                ("q50", "seen", (10,), ["groot_robocasa"])):
    for k in ks:
        for cond in ("std", "control"):
            seeds = summarise(des, prot, k, settings, cond)
        # Q50b (d): drop of ActProbe's level minus drop of the stack's, against the control of the same draw
        dd = []
        for s in seeds:
            lv = {c: {r: np.mean([frontier(J[(des, b, prot, k, s)], c, r)[0] for b in settings]) for r in (ST, AP)}
                  for c in ("std", "control")}
            dd.append((lv["control"][AP] - lv["std"][AP]) - (lv["control"][ST] - lv["std"][ST]))
        dd = np.array(dd)
        lines.append(f"{des}\t{prot}\t{k}\t-\tdrop_AP_minus_drop_stack\t{dd.mean():+.4f}\t{dd.min():+.4f}\t{dd.max():+.4f}\t\t\t\t")
        nf = sum(1 for key in J if key[0] == des and key[2] == prot and key[3] == k)
        lines.append(f"{des}\t{prot}\t{k}\t-\tn_job_files\t{nf}\t\t\t\t\t\t")

# leave-one-out (one deterministic run per setting and protocol)
for prot in ("seen", "unseen"):
    jobs = {b: J[("loo", b, prot, 0, 0)] for b in SETS}
    print(prot, "loo job keys:", list(jobs[SETS[0]].keys()))
    for cond in [c for c in jobs[SETS[0]] if isinstance(jobs[SETS[0]][c], dict) and "frontier" in jobs[SETS[0]][c]]:
        for lab, (A, B) in PAIRS.items():
            d = np.mean([frontier(jobs[b], cond, A) - frontier(jobs[b], cond, B) for b in SETS], 0)
            lo, hi = np.percentile(d[1:], 2.5), np.percentile(d[1:], 97.5)
            lines.append(f"loo\t{prot}\t0\t{cond}\t{lab}\t{d[0]:+.4f}\t\t\t\t\t\t[{lo:+.3f}, {hi:+.3f}]")
open(f"{R}/scratch/audit8/q50_l2.tsv", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
