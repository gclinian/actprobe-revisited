# Source: appendix of the team's supplement of 2026-12-20 ("V4 diagnostics and report revision"), copied unchanged
# below this header. Exploratory, post hoc (written after the V3 and V4 results were seen); plan
# docs/plan/PLAN_1223_V4_DIAG.md section 2, step 1. Run from the repository root:
#   python v4_diag_swap_handoff.py audit/results/final_1223_v3/B/swap_by_pair.csv
# Output: A, B, C, excluded, B-A, C-B (points x 100), then the 2.5 and 97.5 percentiles of its resampling.
import csv, sys
from collections import defaultdict
import numpy as np

with open(sys.argv[1], encoding="utf-8-sig", newline="") as f:
    rows = [r for r in csv.DictReader(f) if int(r["cutoff"]) == 25]
assert len({(r["F"], r["S"]) for r in rows}) == len(rows) == 510
groups = defaultdict(lambda: np.zeros(6))
for r in rows:
    d = float(r["matched"]) - float(r["reversed"])
    ok = int(r["n_combos_low_mismatch"]) > 0
    lo = float(r["low_mismatch_matched"]) - float(r["low_mismatch_reversed"]) if ok else 0
    groups[r["task"], r["g"]] += [1, d, ok, d*ok, lo, d*(not ok)]
keys = sorted(groups)
x = np.array([groups[k] for k in keys])
assert x[:,2].sum() == 327 and len(x) == 73 and (x[:,2]>0).sum() == 56
def stats(t):
    n, total, m, kept, low, dropped = t.T
    a, b, c = total/n, kept/m, low/m
    return 100*np.array([a, b, c, dropped/(n-m), b-a, c-b])
rng = np.random.default_rng(20261217)
boot = np.zeros((2000,6))
for task in sorted({k[0] for k in keys}):
    y = x[[k[0] == task for k in keys]]
    n = len(y)
    boot += rng.multinomial(n, np.ones(n)/n, size=2000) @ y
assert np.all((boot[:,2]>0) & (boot[:,0]>boot[:,2]))
print("A B C excluded B-A C-B")
print(stats(x.sum(axis=0)).round(3))
print(np.percentile(stats(boot), [2.5,97.5], axis=1).round(3))
