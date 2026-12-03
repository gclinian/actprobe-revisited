"""Append pass-2B rows to results/audit/round-02.csv; adds a 'pass' column (pass-1 rows: '1', pass-2A rows kept, pass-2A and 2B rows kept, new rows: '2B2').
Idempotent: existing 2A rows are replaced."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv, os
from collections import Counter

W = _WM_REPO
P = W + "/results/audit/round-02.csv"
cols = ["id", "pass", "location", "quoted_text", "claimed_value", "source", "rederived_value", "status", "note"]
ok = {"match", "rounding", "wrong", "imprecise", "unsupported", "not-checkable"}
old = [r for r in csv.DictReader(open(P)) if r.get("pass", "1") in ("", "1", "2A", "2B", "2B2")]
for r in old:
    r["pass"] = r.get("pass") or "1"
new = []
for f in ("audit_r02e_l1_rows.csv", "audit_r02e_l2_rows.csv", "audit_r02e_l3_rows.csv", "audit_r02e_own_rows.csv"):
    p = f"{W}/scripts/{f}"
    if not os.path.exists(p):
        print("MISSING", f)
        continue
    for r in csv.DictReader(open(p)):
        r = {k: (r.get(k) or "").strip() for k in cols}
        r["pass"] = "2B3"
        r["status"] = r["status"].lower().replace("not_checkable", "not-checkable")
        if not r["id"].startswith("P2B3-"):
            r["id"] = "P2B3-" + r["id"]
        if r["status"] not in ok:
            print("BAD STATUS", f, r["id"], r["status"])
        new.append(r)
with open(P, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
    w.writeheader()
    w.writerows(old + new)
print("pass1", len(old), "pass2A", len(new), dict(Counter(r["status"] for r in new)))
for r in new:
    if r["status"] != "match":
        print(f"{r['id']} [{r['status']}] {r['location']} | {r['quoted_text'][:120]} | re {r['rederived_value'][:160]} | {r['note'][:350]}")
