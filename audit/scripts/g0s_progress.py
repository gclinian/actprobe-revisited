"""[exp-G0S] Progress of a GPU-1 re-run directory (read-only). Usage:
  python scripts/g0s_progress.py <rerun dir> [--benches b1,b2] [--json]
Exit code 0 when nothing is left to run for the selected benches (every key has a successful last record, or a crashed
last record with no attempt left: MAX_ATTEMPTS = 2 as in aprollout.g0s_rollout_rerun), 1 otherwise.
"""
import argparse
import collections
import json
import sys
import time
from pathlib import Path

MAX_ATTEMPTS = 2


def read_jsonl(p):
    out = []
    if Path(p).exists():
        for line in open(p):
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    return out


def progress(d, benches=None):
    d = Path(d)
    plan = [x for x in read_jsonl(d / "plan.jsonl") if not benches or x["bench"] in benches]
    keys = {x["key"] for x in plan}
    last, nerr = {}, collections.Counter()
    ends = []
    for r in read_jsonl(d / "episodes.jsonl"):
        if r["key"] not in keys:
            continue
        last[r["key"]] = r
        if r.get("error"):
            nerr[r["key"]] += 1
        else:
            ends.append((r["t_end"], r.get("T") or 0))
    ok = sum(1 for k in keys if k in last and not last[k].get("error"))
    exhausted = sum(1 for k in keys if k in last and last[k].get("error") and nerr[k] >= MAX_ATTEMPTS)
    retryable = sum(1 for k in keys if k in last and last[k].get("error") and nerr[k] < MAX_ATTEMPTS)
    remaining = len(keys) - ok - exhausted
    now = time.time()
    rec30 = [e for e in ends if e[0] >= now - 1800]
    rate = None
    if len(rec30) >= 3:
        span = max(now - min(e[0] for e in rec30), 600)
        rate = len(rec30) / span * 3600
    return dict(dir=str(d), benches=benches or "all", planned=len(keys), ok=ok, crashed_exhausted=exhausted,
                crashed_retryable=retryable, remaining=remaining, episodes_per_h_last30min=rate,
                eta_h=(remaining / rate) if rate else None, n_crash_records=sum(nerr.values()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("dir"); ap.add_argument("--benches", default=""); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    p = progress(a.dir, [b for b in a.benches.split(",") if b])
    if a.json:
        print(json.dumps(p))
    else:
        r = f"{p['episodes_per_h_last30min']:.0f}/h" if p["episodes_per_h_last30min"] else "n/a"
        eta = f"{p['eta_h']:.1f} h" if p["eta_h"] else "n/a"
        print(f"{Path(a.dir).name} [{p['benches']}]: planned {p['planned']} ok {p['ok']} remaining {p['remaining']} "
              f"crashed(retryable {p['crashed_retryable']}, exhausted {p['crashed_exhausted']}) rate {r} ETA {eta}")
    sys.exit(0 if p["remaining"] == 0 else 1)
