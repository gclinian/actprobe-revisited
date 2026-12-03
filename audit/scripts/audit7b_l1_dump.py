"""[exp-Audit7b] Level-1 lookup: dump every number of RESULT.json that the audited texts can cite, as flat
key -> value lines (scratch/audit7b/l1_dump.txt). Read-only on results/method_own/eval/RESULT.json."""
import json
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
d = json.load(open(RUN / "results/method_own/eval/RESULT.json"))
out = []


def fmt(v):
    if isinstance(v, float):
        return f"{v:+.3f}"
    if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
        return f"[{v[0]:+.3f}, {v[1]:+.3f}]"
    return json.dumps(v)


def flat(x, p):
    if isinstance(x, dict):
        for k, v in x.items():
            if k == "points":
                continue
            flat(v, f"{p}/{k}")
    else:
        out.append(f"{p} = {fmt(x)}")


flat(d["meta"], "meta")
for row, x in d["panel"].items():
    for prot, y in x.items():
        for view, z in y.items():
            flat(z.get("mean4", {}), f"panel/{row}/{prot}/{view}/mean4")
            for s in ("libero_10", "libero_spatial", "libero_goal", "libero_object", "all40"):
                if s in z:
                    flat({k: v for k, v in z[s].items() if not k.startswith("d_") or "stac" in k or "actprobe" in k},
                         f"panel/{row}/{prot}/{view}/{s}")
flat(d["replicate"], "replicate")
flat(d["frontier"], "frontier")
flat(d["frontier_pooled"], "frontier_pooled")
p = RUN / "scratch/audit7b/l1_dump.txt"
p.write_text("\n".join(out) + "\n")
print(len(out), "lines ->", p)
