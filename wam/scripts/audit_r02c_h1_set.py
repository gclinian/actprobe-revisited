"""H1 (pass 2B): independent check of the complete pi0.5 set (pi05_full) against the earlier run's original files.
Read-only everywhere. Prints a JSON summary consumed by audit_r02c_h1_rows.py."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.join(_os.path.dirname(_WM_RUN), "actprobe-audit"))  # [release] run directory of the audit part (audit/ of the release)
import json, glob, os, sys
from collections import Counter, defaultdict

RUN = _WM_RUN
O = _AUDIT_ROOT + "/data/pi05_nominal"


def jl(p):
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


plan = jl(f"{O}/campaign6/plan.jsonl")
plan_keys = [p["key"] for p in plan]
camp = jl(f"{O}/campaign6/episodes.jsonl")
srcs = {d: jl(f"{O}/{d}/episodes.jsonl") for d in ("campaign6", "campaign6_gpucheck", "campaign6_rerun_b1", "campaign6_gpu1")}
for extra in sorted(glob.glob(f"{O}/campaign6_gpu1_rerun_b*")):
    srcs[os.path.basename(extra)] = jl(extra + "/episodes.jsonl")
valid = jl(f"{O}/campaign6_valid/episodes.jsonl")
lst = jl(f"{RUN}/data/an/pi05_full/list.jsonl")
out = {}
out["plan_n"], out["plan_unique"] = len(plan_keys), len(set(plan_keys))
out["list_n"], out["list_unique"] = len(lst), len({r["key"] for r in lst})
out["list_eq_plan"] = set(r["key"] for r in lst) == set(plan_keys)
out["list_gpu"] = dict(Counter(str(r.get("gpu")) for r in lst))
out["list_error_fields"] = dict(Counter(str(r.get("error")) for r in lst))
out["list_fail"] = sum(not r["success"] for r in lst)
out["list_by_task"] = dict(sorted(Counter(int(r["task_id"]) for r in lst).items()))
out["list_by_seed"] = dict(sorted(Counter(int(r["seed"]) for r in lst).items()))
out["fail_by_task"] = dict(sorted(Counter(int(r["task_id"]) for r in lst if not r["success"]).items()))
out["fail_by_seed"] = dict(sorted(Counter(int(r["seed"]) for r in lst if not r["success"]).items()))
# campaign6 gpu per key
cgpu = {r["key"]: str(r.get("gpu")) for r in camp}
out["camp_gpu"] = dict(Counter(cgpu.values()))
gpu0_keys = {k for k, g in cgpu.items() if g == "0"}
# candidates per key among good-GPU records
cand = defaultdict(list)
for d, rs in srcs.items():
    for i, r in enumerate(rs):
        if str(r.get("gpu")) == "1":
            cand[r["key"]].append((d, i, bool(r["success"]), r.get("launch"), r.get("t_start")))
# which source does each list record come from? match by (key, launch, t_start)
src_of = {}
for r in lst:
    m = [c for c in cand[r["key"]] if c[3] == r.get("launch") and c[4] == r.get("t_start")]
    src_of[r["key"]] = m[0][0] if len(m) == 1 else ("AMBIG" if m else "NONE")
out["list_source"] = dict(Counter(src_of.values()))
# labels equal the source record
lab_bad = 0
for r in lst:
    m = [c for c in cand[r["key"]] if c[3] == r.get("launch") and c[4] == r.get("t_start")]
    if not m or m[0][2] != bool(r["success"]):
        lab_bad += 1
out["label_mismatch_vs_source"] = lab_bad
# composition
orig = [k for k in plan_keys if cgpu.get(k) == "1"]
out["n_original_gpu1"] = len(orig)
out["n_gpu0_keys"] = len(gpu0_keys)
out["original_keys_take_campaign6"] = sum(src_of[k] == "campaign6" for k in orig)
# multiplicity of good-GPU candidates for GPU-0 keys
mult = Counter(len([c for c in cand[k] if c[0] != "campaign6"]) for k in gpu0_keys)
out["gpu0_key_candidate_counts"] = dict(sorted(mult.items()))
multi = [k for k in gpu0_keys if len([c for c in cand[k] if c[0] != "campaign6"]) > 1]
disagree = [k for k in multi if len({c[2] for c in cand[k] if c[0] != "campaign6"}) > 1]
out["gpu0_keys_multi"] = len(multi)
out["gpu0_keys_multi_outcome_disagree"] = len(disagree)
out["multi_sources"] = dict(Counter(tuple(sorted(c[0] for c in cand[k] if c[0] != "campaign6")) for k in multi))
chosen_multi = Counter(src_of[k] for k in multi)
out["multi_chosen_source"] = dict(chosen_multi)
# outcome of chosen vs alternative where they disagree
alt = []
for k in disagree:
    ch = [c for c in cand[k] if c[0] == src_of[k]][0]
    oth = [c for c in cand[k] if c[0] != "campaign6" and c[0] != src_of[k]]
    alt.append((ch[2], [o[2] for o in oth]))
out["disagree_chosen_success_vs_alt"] = dict(Counter((a, tuple(b)) for a, b in alt))
# gpucheck composition: does it select by outcome of the GPU-0 campaign record?
camp_succ = {r["key"]: bool(r["success"]) for r in camp}
gc = srcs["campaign6_gpucheck"]
out["gpucheck_n"] = len(gc)
out["gpucheck_campaign_outcome"] = dict(Counter((cgpu.get(r["key"]), camp_succ.get(r["key"])) for r in gc))
out["gpucheck_gpu"] = dict(Counter(str(r.get("gpu")) for r in gc))
# GPU-0 keys covered by gpucheck vs gpu1 reruns
out["gpu0_in_gpucheck"] = len(gpu0_keys & {r["key"] for r in gc})
out["gpu0_in_gpu1"] = len(gpu0_keys & {r["key"] for r in srcs["campaign6_gpu1"]})
out["gpu1_dir_n"] = len(srcs["campaign6_gpu1"])
out["gpu1_dir_gpu"] = dict(Counter(str(r.get("gpu")) for r in srcs["campaign6_gpu1"]))
out["gpu1_dir_keys_overlap_gpucheck"] = len({r["key"] for r in srcs["campaign6_gpu1"]} & {r["key"] for r in gc})
# any list record identical to a GPU-0 record?
gpu0_ids = {(r.get("launch"), r.get("t_start")) for r in camp if str(r.get("gpu")) == "0"}
out["list_records_that_are_gpu0_records"] = sum((r.get("launch"), r.get("t_start")) in gpu0_ids for r in lst)
# compare with the earlier run's own rebuilt valid set
vk = {r["key"]: r for r in valid}
out["valid_n"] = len(valid)
out["valid_same_record"] = sum(1 for r in lst if r["key"] in vk and vk[r["key"]].get("launch") == r.get("launch") and vk[r["key"]].get("t_start") == r.get("t_start"))
out["valid_same_label"] = sum(1 for r in lst if r["key"] in vk and bool(vk[r["key"]]["success"]) == bool(r["success"]))
out["valid_fail"] = sum(not r["success"] for r in valid)
# features
feat = {}
for tag in ("pi05_full", "pi05_full_env6"):
    fs = []
    for f in sorted(glob.glob(f"{RUN}/data/an/features/{tag}/metrics_logs/*.jsonl")):
        for line in open(f):
            d = json.loads(line)
            fs.append((d.get("key"), bool(d["success"]), d.get("gpu")))
    lk = {r["key"]: bool(r["success"]) for r in lst}
    feat[tag] = dict(n=len(fs), unique=len({x[0] for x in fs}), keys_eq=set(x[0] for x in fs) == set(lk),
                     label_mismatch=sum(1 for k, s, g in fs if lk.get(k) != s), gpu=dict(Counter(str(x[2]) for x in fs)))
out["features"] = feat
# seed-0 cohort
s0 = [r for r in lst if int(r["seed"]) == 0]
out["seed0_n"], out["seed0_fail"] = len(s0), sum(not r["success"] for r in s0)
# superseded subset = old campaign6_valid (597)? reconstruct: original gpu1 + gpucheck + rerun_b1
sub = [r for r in lst if src_of[r["key"]] in ("campaign6", "campaign6_gpucheck", "campaign6_rerun_b1")]
out["subset_n"], out["subset_fail"] = len(sub), sum(not r["success"] for r in sub)
out["subset_fail_task8"] = sum(1 for r in sub if not r["success"] and int(r["task_id"]) == 8)
out["subset_success_pct"] = round(100 * (len(sub) - out["subset_fail"]) / len(sub), 2)
out["full_success_pct"] = round(100 * (1500 - out["list_fail"]) / 1500, 2)
# re-run finish time
out["gpu1_last_t"] = max(r.get("t_start", 0) for r in srcs["campaign6_gpu1"])
def fix(o):
    if isinstance(o, dict):
        return {str(k): fix(v) for k, v in o.items()}
    return o
print(json.dumps(fix(out), indent=1, default=str))
