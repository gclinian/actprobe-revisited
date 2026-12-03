"""Exp B1 descriptives -> results/expB/descriptives.md"""
import collections
import json
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "results/expB"
E = json.load(open(OUT / "dataset.json"))["episodes"]
LAB = ["success", "wrong_task", "other_fail"]
L = []
w = L.append

w("# Exp B1 descriptives (pi0.5 LIBERO / LIBERO-CF logs of the sibling run)\n")
w(f"Episodes: {len(E)}; policy calls: {sum(e['n_calls'] for e in E)}. Source: sibling `data/main/*/episodes.jsonl` (+npz), "
  "labels from a verbatim copy of `src/vlafd/features.py::label_episode` (`scripts/expB_sibling_features.py`).\n")
w("Replan check: call_t[k+1]-call_t[k] == 5 for every consecutive call pair of every episode (0 exceptions). "
  "Rows of `chunks`: row 0 = requested instruction (executed; verified `tasks[0]` == requested instruction in all episodes), "
  "row 1 = empty instruction, rows 2..n_shared-1 = alternative instructions (verified == candidates[1:]), "
  "remaining rows = 4 extra noise samples of the requested instruction (S/src/vlafd/policy.py docstring). "
  "Chunks are the policy's NORMALIZED actions (row 0 is unnormalized by the post-processor before execution), so TCE/ACM here are "
  "in normalized action units. The last call of an episode executes 1-5 steps before termination; acm_exec still uses C_k[:5] "
  "(repo convention: actions[:replan_steps]).\n")

# counts by suite x kind x outcome
w("## Counts by suite x kind x outcome\n")
w("| suite | kind | n | success | wrong_task | other_fail | success % | wrong_task % | other_fail % | n tasks |")
w("|---|---|---|---|---|---|---|---|---|---|")
groups = collections.defaultdict(list)
for e in E:
    groups[(e["suite"], e["kind"])].append(e)
order = [("object", "cf"), ("spatial", "cf"), ("long", "cf"), ("object", "nominal"), ("spatial", "nominal"),
         ("long", "nominal"), ("goal", "nominal"), ("object", "para"), ("spatial", "para")]
tot = collections.Counter()
for g in order:
    es = groups.get(g, [])
    c = collections.Counter(e["label"] for e in es)
    n = len(es)
    tot.update(c)
    w(f"| {g[0]} | {g[1]} | {n} | " + " | ".join(str(c[l]) for l in LAB) + " | " +
      " | ".join(f"{100*c[l]/n:.1f}" for l in LAB) + f" | {len({e['task'] for e in es})} |")
assert sum(len(groups[g]) for g in order) == len(E)
for kind in ["cf", "nominal", "para"]:
    es = [e for e in E if e["kind"] == kind]
    c = collections.Counter(e["label"] for e in es)
    w(f"| **all** | **{kind}** | {len(es)} | " + " | ".join(str(c[l]) for l in LAB) + " | " +
      " | ".join(f"{100*c[l]/len(es):.1f}" for l in LAB) + f" | {len({e['task'] for e in es})} |")
w(f"| **all** | **all** | {len(E)} | " + " | ".join(str(tot[l]) for l in LAB) + " | " +
  " | ".join(f"{100*tot[l]/len(E):.1f}" for l in LAB) + f" | {len({e['task'] for e in E})} |")

# sibling report comparison
w("\n### Check against the sibling REPORT.md label table\n")
ref = {("object", "cf"): (300, 3.3, 93.0), ("spatial", "cf"): (225, 19.6, 74.7), ("long", "cf"): (108, 43.5, 41.7),
       ("object", "nominal"): (200, 99.0, None), ("spatial", "nominal"): (150, 96.0, None),
       ("long", "nominal"): (81, 93.8, None), ("goal", "nominal"): (90, 94.4, None)}
w("| set | n (ref) | n (ours) | success % ref | ours | wrong_task % ref | ours | match |")
w("|---|---|---|---|---|---|---|---|")
for g, (n, s, wt) in ref.items():
    es = groups[g]
    c = collections.Counter(e["label"] for e in es)
    so, wo = 100 * c["success"] / len(es), 100 * c["wrong_task"] / len(es)
    ok = len(es) == n and abs(so - s) < 0.06 and (wt is None or abs(wo - wt) < 0.06)
    w(f"| {g[1]} {g[0]} | {n} | {len(es)} | {s} | {so:.1f} | {wt if wt is not None else '-'} | {wo:.1f} | {'yes' if ok else 'NO'} |")
es = [e for e in E if e["kind"] == "para"]
c = collections.Counter(e["label"] for e in es)
so = 100 * c["success"] / len(es)
w(f"| para (object+spatial) | 120 | {len(es)} | 95.8 | {so:.1f} | - | {100*c['wrong_task']/len(es):.1f} | "
  f"{'yes' if len(es) == 120 and abs(so - 95.8) < 0.06 else 'NO'} |")

# n_calls quantiles
w("\n## n_calls (policy calls per episode) by kind x outcome: min / median / max (n)\n")
w("| kind | success | wrong_task | other_fail |")
w("|---|---|---|---|")
for kind in ["cf", "nominal", "para", "all"]:
    cells = []
    for l in LAB:
        v = [e["n_calls"] for e in E if (kind == "all" or e["kind"] == kind) and e["label"] == l]
        cells.append(f"{min(v)} / {np.median(v):g} / {max(v)} (n={len(v)})" if v else "-")
    w(f"| {kind} | " + " | ".join(cells) + " |")
w("\nBy suite x kind x outcome (min / median / max):\n")
w("| suite | kind | max_steps -> max calls | success | wrong_task | other_fail |")
w("|---|---|---|---|---|---|")
MAXS = {"object": 280, "spatial": 220, "long": 500, "goal": 300}
for g in order:
    cells = []
    for l in LAB:
        v = [e["n_calls"] for e in groups[g] if e["label"] == l]
        cells.append(f"{min(v)} / {np.median(v):g} / {max(v)} (n={len(v)})" if v else "-")
    w(f"| {g[0]} | {g[1]} | {MAXS[g[0]]} -> {MAXS[g[0]]//5} | " + " | ".join(cells) + " |")

# end reasons
w("\n## How episodes end\n")
w("Rollout loop (S/src/vlafd/rollout.py, `run_episode`):\n")
w("```python\n    req_set = set(req[\"goal\"])\n"
  "    term_alts = [i for i, c in enumerate(cands) if i > 0 and not set(c[\"goal\"]).issubset(req_set)]\n"
  "    ...\n    end_reason = \"max_steps\"\n    while t < spec[\"max_steps\"]:\n        ...\n        t += 1\n"
  "        if cond[0]:\n            end_reason = \"requested_goal\"\n            break\n"
  "        if any(cond[i] for i in term_alts):\n            end_reason = \"alt_goal\"\n            break\n```\n")
w("So an episode stops early when the requested goal holds (success) OR when an alternative task's goal holds "
  "(unless that goal is a subset of the requested goal); otherwise it runs to `max_steps` "
  "(object 280, spatial 220, long 500, goal 300 env steps after 10 settle steps; S/src/vlafd/specs.py MAX_STEPS).\n")
w("| kind | outcome | n | requested_goal | alt_goal | max_steps |")
w("|---|---|---|---|---|---|")
for kind in ["cf", "nominal", "para"]:
    for l in LAB:
        es = [e for e in E if e["kind"] == kind and e["label"] == l]
        if not es:
            continue
        c = collections.Counter(e["end_reason"] for e in es)
        w(f"| {kind} | {l} | {len(es)} | {c['requested_goal']} | {c['alt_goal']} | {c['max_steps']} |")
wt = [e for e in E if e["label"] == "wrong_task"]
w(f"\nWrong-task episodes: {sum(e['end_reason']=='alt_goal' for e in wt)}/{len(wt)} end early at an alternative goal; "
  f"{sum(e['end_reason']=='max_steps' for e in wt)} run to max_steps (wrong object engaged but no alt goal reached, or alt goal "
  f"held only transiently / was a subset goal). "
  f"Wrong-task with alt_goal flag (an alt goal held at some step): {sum(e['alt_goal'] for e in wt)}.\n")
w("Consequence: episode LENGTH differs systematically by outcome (successes and alt-goal wrong-task episodes stop early, "
  "other_fail mostly time out), so any window that depends on episode length (e.g. taskmax_q25 clipped to the episode) "
  "can be informative about the outcome by itself; fixed-K windows on the at-risk set avoid this.\n")

# tasks
w("## Tasks per kind and tasks with both outcomes\n")
w("`task` = sibling spec task id (cf_<suite>/<nn>, nom_<suite>/<name>, para_<suite>/<name>#p<j>); each task has one requested instruction.\n")
w("| kind | distinct tasks | distinct instructions | tasks with >=3 success AND >=3 wrong_task | >=3 success AND >=3 other_fail | >=3 success AND >=3 any-failure | tasks with >=1 success and >=1 wrong_task | >=1 success and >=1 other_fail |")
w("|---|---|---|---|---|---|---|---|")
for kind in ["cf", "nominal", "para", "all"]:
    es = [e for e in E if kind == "all" or e["kind"] == kind]
    bt = collections.defaultdict(collections.Counter)
    for e in es:
        bt[e["task"]][e["label"]] += 1
    f = lambda a, b, m: sum(1 for c in bt.values() if c["success"] >= m and (sum(c[x] for x in b)) >= m)
    w(f"| {kind} | {len(bt)} | {len({e['instruction'] for e in es})} | {f('s', ['wrong_task'], 3)} | {f('s', ['other_fail'], 3)} | "
      f"{f('s', ['wrong_task', 'other_fail'], 3)} | {f('s', ['wrong_task'], 1)} | {f('s', ['other_fail'], 1)} |")
w("\nPer-task outcome counts (tasks with at least one failure):\n")
w("| task | n | success | wrong_task | other_fail |")
w("|---|---|---|---|---|")
bt = collections.defaultdict(collections.Counter)
for e in E:
    bt[e["task"]][e["label"]] += 1
for t in sorted(bt):
    c = bt[t]
    if c["wrong_task"] + c["other_fail"] > 0:
        w(f"| {t} | {sum(c.values())} | {c['success']} | {c['wrong_task']} | {c['other_fail']} |")
(OUT / "descriptives.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
