"""Merge round-2 audit row files into results/audit/round-02.csv and print counts / non-match list."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv, os
from collections import Counter

W = _WM_REPO
cols = ["id", "location", "quoted_text", "claimed_value", "source", "rederived_value", "status", "note"]
ok = {"match", "rounding", "wrong", "imprecise", "unsupported", "not-checkable"}
rows = []
for f in ("audit_r02_f1_rows.csv", "audit_r02_f2_rows.csv", "audit_r02_f3_rows.csv", "audit_r02_own_rows.csv"):
    p = f"{W}/scripts/{f}"
    if not os.path.exists(p):
        print("MISSING", f)
        continue
    for r in csv.DictReader(open(p)):
        r = {k: (r.get(k) or "").strip() for k in cols}
        r["status"] = r["status"].lower().replace("not_checkable", "not-checkable")
        if r["status"] not in ok:
            print("BAD STATUS", f, r["id"], r["status"])
        rows.append(r)
os.makedirs(W + "/results/audit", exist_ok=True)
with open(W + "/results/audit/round-02.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
print(len(rows), dict(Counter(r["status"] for r in rows)))
for r in rows:
    if r["status"] != "match":
        print(f"{r['id']} [{r['status']}] {r['location']} | {r['quoted_text'][:110]} | claimed {r['claimed_value'][:40]} | re {r['rederived_value'][:140]} | {r['note'][:300]}")
