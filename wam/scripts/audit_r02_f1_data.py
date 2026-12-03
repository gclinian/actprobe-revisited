"""Round-2 audit F1: success counts, per-task, scene identity, cross-process reproducibility (read-only)."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.join(_os.path.dirname(_WM_RUN), "actprobe-audit"))  # [release] run directory of the audit part (audit/ of the release)
import json, glob, os, sys, hashlib
from collections import Counter, defaultdict
import numpy as np

RUN = _WM_RUN
D = RUN + "/data"
OLD = _AUDIT_ROOT + "/data/smolvla_nominal"


def recs(d):
    return [json.loads(l) for l in open(f"{D}/{d}/episodes.jsonl")]


def npz(d, key):
    t, rest = key.split("/")[1].split("|")[0], key
    task = key.split("/")[1].split("|")[0]
    seed = key.split("|")[1]
    init = key.split("|")[2]
    return np.load(f"{D}/{d}/episodes/libero_10__{task}__{seed}__{init}.npz", allow_pickle=True)


def spearman(a, b):
    from scipy.stats import spearmanr
    return spearmanr(a, b).correlation


out = {}
for d in ("c3_campA_nas16_mon8", "lw_campL_nas10", "smolvla_campS_nas10", "c3_campB_nas8"):
    R = recs(d)
    keys = [r["key"] for r in R]
    n, f = len(R), sum(not r["success"] for r in R)
    pt = Counter(r["task_id"] for r in R)
    pf = Counter(r["task_id"] for r in R if not r["success"])
    print(f"== {d}: n={n} unique={len(set(keys))} fail={f} succ%={100*(n-f)/n:.2f}")
    print("  per task n:", dict(sorted(pt.items())), "\n  per task fail:", dict(sorted(pf.items())))
    print("  end_reason:", Counter(r["end_reason"] for r in R), "max_steps:", Counter(r.get("max_steps") for r in R),
          "n_action_steps", Counter(r.get("n_action_steps") for r in R), "chunk", Counter(r.get("chunk_size") for r in R),
          "rev", Counter(r.get("policy_revision", "")[:8] for r in R), "pid", Counter(r.get("pid") for r in R))
    print("  time range", min(r["time"] for r in R), max(r["time"] for r in R))
    out[d] = R
# Light-WAM within 520 steps
L = out["lw_campL_nas10"]
s520 = sum(1 for r in L if r["success"] and r["first_success_step"] < 520)
s520b = sum(1 for r in L if r["success"] and r["n_env_steps"] <= 520)
print(f"LW success within 520: first_success_step<520: {s520} ({100*s520/500:.2f}%), n_env_steps<=520: {s520b} ({100*s520b/500:.2f}%)")
print("LW success steps > 520:", sorted(r["first_success_step"] for r in L if r["success"] and r["first_success_step"] >= 515))
# exec_vs_chunk and monitoring
A = out["c3_campA_nas16_mon8"]
print("A exec_vs_chunk_maxabs max:", max(r["exec_vs_chunk_maxabs"] for r in A), "shadow calls", Counter(r["n_shadow_calls"] > 0 for r in A))
# Cosmos3 arm A failures
print("A failures:", [(r["key"], r["n_env_steps"], r["end_reason"]) for r in A if not r["success"]])
print("A successes:", sum(r["success"] for r in A))
# SmolVLA earlier run
for c in ("campaign1_valid", "campaign2_valid"):
    pass
old = []
for c in ("campaign1_valid", "campaign2_valid"):
    old += [json.loads(l) for l in open(f"{OLD}/{c}/episodes.jsonl") if '"libero_10"' in l]
old = [r for r in old if r["bench"] == "libero_10"]
print("old n", len(old), "succ%", 100 * np.mean([r["success"] for r in old]))
for s in sorted(set(r["seed"] for r in old)):
    o = [r for r in old if r["seed"] == s]
    print(f"  old seed {s}: n={len(o)} succ={100*np.mean([r['success'] for r in o]):.2f}%")
S = out["smolvla_campS_nas10"]
print("arm S seeds", Counter(r["seed"] for r in S), "noise seeds unique", len(set(r["noise_seed"] for r in S)))
ts = [np.mean([r["success"] for r in S if r["task_id"] == t]) for t in range(10)]
to = [np.mean([r["success"] for r in old if r["task_id"] == t]) for t in range(10)]
to0 = [np.mean([r["success"] for r in old if r["task_id"] == t and r["seed"] == 0]) for t in range(10)]
print("per-task success S:", np.round(ts, 3), "\nold all:", np.round(to, 3), "\nold seed0:", np.round(to0, 3))
print("spearman S vs old all", spearman(ts, to), "vs old seed0", spearman(ts, to0))
tl = [np.mean([r["success"] for r in L if r["task_id"] == t]) for t in range(10)]
print("per-task LW:", np.round(tl, 3))
