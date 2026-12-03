"""[exp-Audit8] Count campaign 10's plan (data/smolvla_nominal/campaign10/plan.jsonl) and the mixed-outcome LIBERO-10
scenes of the valid replicate data (campaign 1 / 2 valid). Read-only."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json
from collections import Counter, defaultdict
R = _AUDIT_ROOT
NOM = f"{R}/data/smolvla_nominal"
plan = [json.loads(l) for l in open(f"{NOM}/campaign10/plan.jsonl") if l.strip()]
kind = Counter()
byq = defaultdict(lambda: dict(scenes=set(), bases=set(), cont=0, tasks=defaultdict(set)))
for p in plan:
    k = p["key"]
    if k.endswith("|control"):
        kind["control"] += 1
        continue
    q = "q25" if "|c10q25|" in k else "q50"
    b = byq[q]
    b["scenes"].add(p["scene"]); b["bases"].add(p["base_key"]); b["cont"] += 1
    b["tasks"][p["task"]].add(p["scene"])
print("plan episodes", len(plan), "controls", kind["control"])
for q, b in sorted(byq.items()):
    print(q, "scenes", len(b["scenes"]), "base rollouts", len(b["bases"]), "continuations", b["cont"],
          "scenes per task", sorted(len(v) for v in b["tasks"].values()), "tasks", len(b["tasks"]))
ctl = [p for p in plan if p["key"].endswith("|control")]
print("control base rollouts", len({p["base_key"] for p in ctl}))
recs = []
for c in ("campaign1_valid", "campaign2_valid"):
    recs += [json.loads(l) for l in open(f"{NOM}/{c}/episodes.jsonl") if l.strip()]
l10 = [r for r in recs if r["bench"] == "libero_10"]
sc = defaultdict(set)
for r in l10:
    sc[(r["task"], int(r["init"]))].add(bool(r["success"]))
print("valid LIBERO-10 records", len(l10), "scenes", len(sc), "scenes with both outcomes (all records)",
      sum(len(v) == 2 for v in sc.values()))
print("LIBERO-10 failure rate, campaign 1 valid (seed 0):",
      round(100 * sum(not r["success"] for r in recs if r["bench"] == "libero_10" and r["seed"] == 0)
            / sum(1 for r in recs if r["bench"] == "libero_10" and r["seed"] == 0), 2),
      "| all valid L10 records:", round(100 * sum(not r["success"] for r in l10) / len(l10), 2))
