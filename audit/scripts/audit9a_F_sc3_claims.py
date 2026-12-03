"""[exp-Audit9a] fork F: mechanical claim-level check of headline_S-C3.md §2/§4 (interval status vs zero on exact
values; sign of the point estimate at one decimal). Read-only."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for k in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[k] = "1"
import csv
R = _AUDIT_ROOT
rd = lambda p: {(r["rule"], r["level"], r["window"]): r for r in csv.DictReader(open(p))}
B = rd(f"{R}/results_before_gpu0_rerun/rep_probes_sweep/test_results.csv")
A = rd(f"{R}/results/rep_probes_sweep/test_results.csv")
st = lambda lo, hi: "excl-" if hi < 0 else ("excl+" if lo > 0 else "incl0")
def sg(x):
    v = round(100 * x, 1)
    return "+" if v > 0 else ("-" if v < 0 else "0")
for key in A:
    b, a = B[key], A[key]
    ch = []
    for nm, p in [("matched-pair diff", "diff"), ("AUROC diff", "auc_diff")]:
        if sg(float(b[p])) != sg(float(a[p])):
            ch.append(f"{nm}: sign {sg(float(b[p]))} -> {sg(float(a[p]))}")
        for lab, lo, hi in [("", f"{p}_init_lo", f"{p}_init_hi"), (" [task]", f"{p}_task_lo", f"{p}_task_hi")]:
            s0, s1 = st(float(b[lo]), float(b[hi])), st(float(a[lo]), float(a[hi]))
            if s0 != s1:
                ch.append(f"{nm}{lab} interval {s0} -> {s1}")
    print(key, "|", "; ".join(ch) if ch else "-")
