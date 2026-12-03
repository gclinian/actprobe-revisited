"""G3 descriptives + integrity checks on the reduced SAFE rollouts.
Usage: python -I -B safeown_describe.py <data_dir> <out_json>
"""
import json, os, re, sys
from collections import defaultdict
import numpy as np

d = sys.argv[1]
meta = [json.loads(l) for l in open(os.path.join(d, "meta.jsonl"))]
out = {}
out["n_rollouts"] = len(meta)
out["n_tasks"] = len({m["task_id"] for m in meta})
out["total_calls"] = int(sum(m["n_calls"] for m in meta))
out["success_rate"] = float(np.mean([m["episode_success"] for m in meta]))

# integrity
chk = {}
fn_ok = 0
for m in meta:
    t, e, s = map(int, re.match(r"task(\d+)--ep(\d+)--succ(\d+)\.pkl", m["env_record"]).groups())
    fn_ok += (t == m["task_id"] and e == m["episode_idx"] and s == m["episode_success"])
chk["filename_matches_record"] = f"{fn_ok}/{len(meta)}"
chk["prompt_matches_task_description"] = f"{sum(m['prompt_matches_task_description'] for m in meta)}/{len(meta)}"
eps = defaultdict(set)
for m in meta:
    eps[m["task_id"]].add(m["episode_idx"])
chk["episode_idx_0_49_per_task"] = all(v == set(range(50)) for v in eps.values())
steps = []
for m in meta:
    a = int(m["policy_record_first"].split("_")[1]); b = int(m["policy_record_last"].split("_")[1])
    steps.append((a, b))
chk["policy_steps_contiguous"] = all(steps[i][0] == (steps[i - 1][1] + 1 if i else 0) and steps[i][1] - steps[i][0] + 1 == meta[i]["n_calls"] for i in range(len(steps)))
chk["replan_steps"] = sorted({m["replan_steps"] for m in meta})
chk["num_steps_wait"] = sorted({m.get("num_steps_wait") for m in meta})
chk["pred_horizon"] = sorted({m["pred_horizon"] for m in meta}); chk["dim_action"] = sorted({m["dim_action"] for m in meta})
# alignment check with robot state: jump at episode boundaries vs within-episode steps
within, boundary, first_states = [], [], []
prev_last = None
feat_dim = None
ntok = []
for m in meta:
    z = np.load(os.path.join(d, "rollouts", f"r{m['idx']:04d}.npz"))
    st = z["state"]
    if feat_dim is None:
        feat_dim = {k: list(z[k].shape[1:]) for k in z.files}
    within.append(np.linalg.norm(np.diff(st[:, :3], axis=0), axis=1).max() if len(st) > 1 else 0.0)
    first_states.append(st[0])
    if prev_last is not None:
        boundary.append(np.linalg.norm(st[0, :3] - prev_last[:3]))
    prev_last = st[-1]
    ntok.append(z["n_tokens"])
    assert (z["decode_step"] == z["n_tokens"]).all()
fs = np.stack(first_states)
chk["first_call_state_xyz_sd_across_rollouts"] = fs[:, :3].std(0).round(4).tolist()
chk["max_within_episode_eef_step"] = float(np.max(within))
chk["median_within_episode_max_step"] = float(np.median(within))
chk["boundary_jump_min_median"] = [float(np.min(boundary)), float(np.median(boundary))]
chk["decode_step_equals_n_tokens"] = True
ntok = np.concatenate(ntok)
out["tokens_per_call"] = {"min": int(ntok.min()), "median": float(np.median(ntok)), "max": int(ntok.max())}
out["npz_keys_and_per_call_shape"] = feat_dim
out["checks"] = chk

# per task
rows = []
for t in sorted({m["task_id"] for m in meta}):
    mt = [m for m in meta if m["task_id"] == t]
    S = [m for m in mt if m["episode_success"]]; Fl = [m for m in mt if not m["episode_success"]]
    def q(v):
        return [int(np.min(v)), float(np.median(v)), int(np.max(v))] if len(v) else None
    rows.append({"task_id": t, "description": mt[0]["task_description"], "n": len(mt), "n_success": len(S), "n_fail": len(Fl),
                 "calls_success_min_med_max": q([m["n_calls"] for m in S]), "calls_fail_min_med_max": q([m["n_calls"] for m in Fl]),
                 "endstep_success_min_med_max": q([m["end_step"] for m in S]), "endstep_fail_min_med_max": q([m["end_step"] for m in Fl]),
                 "task_min_step": int(min(m["n_calls"] for m in mt))})
out["per_task"] = rows
S = [m for m in meta if m["episode_success"]]; Fl = [m for m in meta if not m["episode_success"]]
out["calls_by_outcome"] = {"success": [int(np.min([m['n_calls'] for m in S])), float(np.median([m['n_calls'] for m in S])), int(np.max([m['n_calls'] for m in S]))],
                           "fail": [int(np.min([m['n_calls'] for m in Fl])), float(np.median([m['n_calls'] for m in Fl])), int(np.max([m['n_calls'] for m in Fl]))]}
out["endstep_by_outcome"] = {"success": [int(np.min([m['end_step'] for m in S])), float(np.median([m['end_step'] for m in S])), int(np.max([m['end_step'] for m in S]))],
                             "fail": sorted({m['end_step'] for m in Fl})[:5] + ["..."] + sorted({m['end_step'] for m in Fl})[-3:]}
out["fail_calls_values"] = sorted({m["n_calls"] for m in Fl})
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "per_task"}, indent=1))
for r in rows:
    print(r)
