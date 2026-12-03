"""[exp-P5] Compare two pi0.5 result directories (e.g. results/rep_pi05_s012 vs a regeneration). CPU, read only.

  python scripts/pi05_s012_compare.py <dirA> <dirB> [out.json]

Compares every csv present in A (exact: same columns, same shape, numeric max |diff| = 0 with NaN at the same places,
strings equal), episodes.csv, labels.jsonl (records equal), calls.npz (arrays equal), dataset_checks.json /
labels_checks.json (equal except 'built' and 'seed_filter'), and lists the differing lines of summary.md.
"""
import difflib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

A, B = Path(sys.argv[1]), Path(sys.argv[2])
res = dict(csv={}, other={})
for f in sorted(A.glob("*.csv")):
    g = B / f.name
    if not g.exists():
        res["csv"][f.name] = "missing in B"
        continue
    x, y = pd.read_csv(f), pd.read_csv(g)
    if list(x.columns) != list(y.columns) or x.shape != y.shape:
        res["csv"][f.name] = f"shape/columns differ {x.shape} {y.shape}"
        continue
    mx, bad = 0.0, []
    for c in x.columns:
        a, b = x[c], y[c]
        if pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(b):
            av, bv = a.astype(float).values, b.astype(float).values
            if not np.array_equal(np.isnan(av), np.isnan(bv)):
                bad.append(c)
            elif np.isfinite(av).any():
                mx = max(mx, float(np.nanmax(np.abs(av - bv))))
        elif not a.astype(str).equals(b.astype(str)):
            bad.append(c)
    res["csv"][f.name] = "identical" if not bad and mx == 0 else f"max abs diff {mx}, columns differing {bad}"
extra_b = sorted(set(p.name for p in B.glob("*.csv")) - set(p.name for p in A.glob("*.csv")))
res["csv_only_in_B"] = extra_b
la = [json.loads(l) for l in open(A / "labels.jsonl")]
lb = [json.loads(l) for l in open(B / "labels.jsonl")]
res["other"]["labels.jsonl"] = "identical" if la == lb else f"differ ({len(la)} vs {len(lb)} records)"
za, zb = np.load(A / "calls.npz"), np.load(B / "calls.npz")
res["other"]["calls.npz"] = "identical" if set(za.files) == set(zb.files) and all(
    za[k].shape == zb[k].shape and np.array_equal(za[k], zb[k], equal_nan=za[k].dtype.kind == "f") for k in za.files) else "differ"
for j in ("dataset_checks.json", "labels_checks.json"):
    a, b = json.load(open(A / j)), json.load(open(B / j))
    for d in (a, b):
        d.pop("built", None)
        d.pop("seed_filter", None)
    res["other"][j] = "identical except built" if a == b else "differ: " + str(sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)))
sa, sb = (A / "summary.md").read_text().splitlines(), (B / "summary.md").read_text().splitlines()
res["summary_md_diff_lines"] = [l for l in difflib.unified_diff(sa, sb, lineterm="", n=0) if l[:1] in "+-" and l[:3] not in ("+++", "---")]
n_ident = sum(v == "identical" for v in res["csv"].values())
res["n_csv"], res["n_csv_identical"] = len(res["csv"]), n_ident
if len(sys.argv) > 3:
    Path(sys.argv[3]).write_text(json.dumps(res, indent=1))
print(f"csv identical: {n_ident} / {len(res['csv'])}; not identical: " +
      str({k: v for k, v in res["csv"].items() if v != "identical"}))
print("csv only in B:", extra_b)
print("other:", res["other"])
print(f"summary.md differing lines ({len(res['summary_md_diff_lines'])}):")
for l in res["summary_md_diff_lines"]:
    print("  " + l[:300])
