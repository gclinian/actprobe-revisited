"""[exp-Audit8] Level-2 aggregation of Q49 (own rollouts) and comparison with q49_recalibration.json.

Reads only scratch/q49/jobs/k{K}_s{S}_{prot}.json (one per draw) and the aggregate json; own aggregation code.
For k in 5/10/20, prot seen/unseen, condition std/control: mean, min, max over the 20 draws of the frontier
difference (3-12 % primary) all_gbt-actprobe, stac_single-actprobe, all_gbt-stac_single, all_gbt-safe_lstm; levels;
ActProbe's fpr (four-suite mean); draws whose task interval includes zero. Output scratch/audit8/q49_l2.tsv.
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import glob
import json
import numpy as np

R = _AUDIT_ROOT
agg = json.load(open(f"{R}/results/method_own/q49_recalibration.json"))
DIFFS = ["all_gbt-actprobe", "stac_single-actprobe", "all_gbt-stac_single", "all_gbt-safe_lstm"]
DETS = ["all_gbt", "actprobe", "stac_single", "safe_lstm", "gate_timer"]
lines = ["k\tprot\tcond\tquantity\town_mean\town_min\town_max\tn_draws\tincl0\tfile_mean\tfile_min\tfile_max\tfile_incl0\tmaxabs"]
worst = 0.0
for k in (5, 10, 20):
    for prot in ("unseen", "seen"):
        files = sorted(glob.glob(f"{R}/scratch/q49/jobs/k{k}_s*_{prot}.json"))
        J = [json.load(open(f)) for f in files]
        assert len(J) == 20 and sorted(j["seed"] for j in J) == list(range(20)), (k, prot, len(J))
        for cond in ("std", "control"):
            fa = agg["results"][prot][str(k)][cond]
            q = {}
            for dn in DIFFS:
                v = np.array([j[cond]["frontier"]["diff"][dn]["primary"] for j in J])
                ci = np.array([j[cond]["frontier"]["diff"][dn]["primary_ci"] for j in J])
                incl = int(((ci[:, 0] <= 0) & (ci[:, 1] >= 0)).sum())
                q[f"diff {dn}"] = (v, incl, fa["diff"][dn]["primary"], fa["diff"][dn].get("primary_ci_draws_incl_zero"))
            for det in DETS:
                v = np.array([j[cond]["frontier"]["level"][det] for j in J])
                fl = fa["level"][det] if "level" in fa else None
                q[f"level {det}"] = (v, None, fl, None)
            v = np.array([j[cond]["panel"]["actprobe"]["mean4"]["fpr"] for j in J])
            fp = fa.get("panel", {}).get("actprobe", {}).get("fpr") if isinstance(fa.get("panel"), dict) else None
            q["fpr actprobe"] = (v, None, fp, None)
            for name, (v, incl, fv, finc) in q.items():
                own = (v.mean(), v.min(), v.max())
                if isinstance(fv, dict) and "mean" in fv:
                    fvals = (fv["mean"], fv["min"], fv["max"])
                    md = max(abs(a - b) for a, b in zip(own, fvals))
                    worst = max(worst, md)
                    fs = "\t".join(f"{x:.4f}" for x in fvals)
                else:
                    fs, md = "NA\tNA\tNA", float("nan")
                lines.append(f"{k}\t{prot}\t{cond}\t{name}\t{own[0]:.4f}\t{own[1]:.4f}\t{own[2]:.4f}\t{len(v)}\t"
                             f"{'' if incl is None else incl}\t{fs}\t{'' if finc is None else finc}\t{md:.2e}")
        # removed test episodes
        nrt = sorted({j["n_removed"]["test"] for j in J})
        lines.append(f"{k}\t{prot}\t-\tn_removed_test (distinct over draws)\t{nrt}\t\t\t{len(J)}\t\t\t\t\t\t")
        lines.append(f"{k}\t{prot}\t-\tn_short_cells (distinct)\t{sorted({len(j['short']) for j in J})}\t\t\t\t\t\t\t\t\t")
open(f"{R}/scratch/audit8/q49_l2.tsv", "w").write("\n".join(lines) + "\n")
print("max |own - file| over mean/min/max:", worst)
for l in lines:
    if "\t10\t" in "\t" + l[:3] or l.startswith("10\t") or l.startswith("k\t"):
        print(l)
