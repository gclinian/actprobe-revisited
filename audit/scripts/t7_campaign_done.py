"""[exp-T7] exit 0 if every plan key of the campaign has a record whose LAST record is either without error or has used
all retry attempts (aprollout.retry_queue.MAX_ATTEMPTS = 3); prints counts.  python scripts/t7_campaign_done.py <dir>"""
import json, sys
from collections import Counter
from pathlib import Path
c = Path(sys.argv[1])
if not (c / "plan.jsonl").exists():
    print("no plan"); sys.exit(1)
plan = [json.loads(l)["key"] for l in open(c / "plan.jsonl") if l.strip()]
last, nerr = {}, Counter()
if (c / "episodes.jsonl").exists():
    for l in open(c / "episodes.jsonl"):
        try:
            r = json.loads(l)
        except Exception:
            continue
        last[r["key"]] = r
        nerr[r["key"]] += bool(r.get("error"))
ok = sum(1 for k in plan if k in last and not last[k].get("error"))
exhausted = sum(1 for k in plan if k in last and last[k].get("error") and nerr[k] >= 3)
todo = len(plan) - ok - exhausted
print(f"planned {len(plan)} ok {ok} crashed-exhausted {exhausted} remaining {todo}")
sys.exit(0 if todo == 0 else 1)
