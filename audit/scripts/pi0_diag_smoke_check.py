"""[exp-D0] check a Part 3 smoke run (scratch/pi0_diag/smoke/_diag_<variant>): >= 2 records, no error, the one changed
factor visible in the episode files (replan / dtype / rows / step limit), everything else as in campaign3b.
Exit 1 on any failure. Usage: python -B scripts/pi0_diag_smoke_check.py <variant>"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import json
import math
import sys
from pathlib import Path

import numpy as np

R = Path(_AUDIT_ROOT)
v = sys.argv[1]
camp = R / "scratch/pi0_diag/smoke" / f"_diag_{v}"
recs = [json.loads(x) for x in open(camp / "episodes.jsonl")]
meta = json.load(open(camp / "meta.json"))
base = json.load(open(R / "data/pi0_nominal/campaign3b/meta.json"))
exp = dict(replan=5, dtype="bfloat16", rows=2, max_steps=500)
exp.update({"replan50": dict(replan=50), "replan10": dict(replan=10), "fp32": dict(dtype="float32"),
            "single": dict(rows=1), "steps520": dict(max_steps=520)}[v])
ok = True


def check(cond, msg):
    global ok
    print(("OK   " if cond else "FAIL ") + msg)
    ok &= bool(cond)


check(len(recs) >= 2, f"{len(recs)} records")
for k in ["policy", "n_alt_max", "record_attn", "settle_steps", "camera", "reset_seed_from_seed"]:
    check(meta[k] == base[k], f"meta {k} = {meta[k]} (campaign3b {base[k]})")
check(meta["replan"] == exp["replan"], f"meta replan {meta['replan']}")
check(meta["max_steps"]["libero_10"] == exp["max_steps"], f"meta max_steps {meta['max_steps']['libero_10']}")
for r in recs:
    check(r.get("error") is None, f"{r['key'][-40:]} no error")
    if r.get("error"):
        print(r["error"][-1500:])
        continue
    z = np.load(camp / r["file"])
    m = json.loads(str(z["meta_json"]))
    T, nc = r["T"], r["n_calls"]
    check(nc == math.ceil(T / exp["replan"]), f"T {T} calls {nc} = ceil(T/{exp['replan']})")
    check(m["replan"] == exp["replan"] and m["dtype"] == exp["dtype"] and m["max_steps"] == exp["max_steps"],
          f"episode meta replan {m['replan']} dtype {m['dtype']} max_steps {m['max_steps']}")
    check(z["chunks"].shape[1:] == (exp["rows"], 50, 7), f"chunks shape {z['chunks'].shape}")
    check(list(z["tasks"]) == ([m["instruction"], ""] if exp["rows"] == 2 else [m["instruction"]]),
          f"rows {list(z['tasks'])}")
    check(r["post_row0_maxdiff"] <= 1e-6, f"post_row0_maxdiff {r['post_row0_maxdiff']}")
    check(r["cond_env_mismatch_steps"] == 0, "success detector == env")
    print(f"     success {r['success']} end {r['end_reason']} median_infer_ms {r['median_infer_ms']:.0f} "
          f"peak_reserved {r['cuda_max_reserved_mb']:.0f} MiB wall {r['wall_s']:.0f} s")
print("SMOKE CHECK", "PASSED" if ok else "FAILED", v)
sys.exit(0 if ok else 1)
