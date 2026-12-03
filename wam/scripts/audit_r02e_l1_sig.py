"""L1: arm-A (c3A_env7) signals from the feature files, own code.
Early window: first min(L, ceil(0.25 * longest episode of the task, all episodes)) calls; 'before median success':
first min(L, median length of the task's successful episodes) calls. TCE over calls 1..c-1, ACM over 0..c-1.
Also: relative disagreement sqrt(TCE)/ACM per call k>=1 (episode median, median over successes), motion Spearman
(TCE without gripper vs executed trans+rot squared magnitude, calls k>=1, episodes with >= 6 calls), gripper share.
Also median success time from the episode records."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import glob, json, math
import numpy as np
from scipy.stats import spearmanr

RUN = _WM_RUN


def load(tag, minlen=0):
    eps = []
    for f in glob.glob(f"{RUN}/data/an/features/{tag}/metrics_logs/task_*.jsonl"):
        t = int(f.split("_")[-1][:-6])
        for line in open(f):
            d = json.loads(line)
            if len(d["steps"]) < minlen:
                continue
            d["task"] = t
            eps.append(d)
    return eps


def U(pos, neg):
    pos, neg = np.asarray(pos), np.asarray(neg)
    return sum(((p > neg).sum() + 0.5 * (p == neg).sum()) for p in pos), len(pos) * len(neg)


out = {}
for minlen in (0, 5):
    eps = load("c3A_env7", minlen)
    y = np.array([int(not e["success"]) for e in eps]); tasks = np.array([e["task"] for e in eps])
    tmax, smed = {}, {}
    for t in set(tasks):
        L = [len(e["steps"]) for e in eps if e["task"] == t]
        tmax[t] = max(L)
        smed[t] = int(np.median([len(e["steps"]) for e in eps if e["task"] == t and e["success"]]))
    o = dict(n=len(eps), fail=int(y.sum()))
    for win in ("early", "before_med", "whole"):
        for sig, key in (("tce", "chunk_mse"), ("acm", "action_norm")):
            v = []
            for e in eps:
                L = len(e["steps"])
                c = {"early": min(L, max(1, math.ceil(0.25 * tmax[e["task"]]))), "before_med": min(L, smed[e["task"]]), "whole": L}[win]
                x = [s[key] for s in (e["steps"][1:c] if sig == "tce" else e["steps"][:c])]
                v.append(np.mean(x) if x else np.nan)
            v = np.array(v, float); ok = np.isfinite(v)
            ratio = np.median(v[ok & (y == 1)]) / np.median(v[ok & (y == 0)])
            uw = pw = 0.0
            for t in np.unique(tasks):
                m = ok & (tasks == t)
                u, p = U(v[m & (y == 1)], v[m & (y == 0)]); uw += u; pw += p
            o[f"{sig}_{win}_ratio"] = round(float(ratio), 4)
            o[f"{sig}_{win}_same_task_DESCRIPTIVE_ONLY"] = round(100 * uw / pw, 2)
    meds = {0: [], 1: []}
    for e, yy in zip(eps, y):
        r = [math.sqrt(s["chunk_mse"]) / s["action_norm"] for s in e["steps"][1:] if s["action_norm"] > 0]
        if r:
            meds[yy].append(np.median(r))
    o["disagreement_succ"] = round(float(np.median(meds[0])), 4)
    per = {0: [], 1: []}; g = {0: [0.0, 0.0], 1: [0.0, 0.0]}
    for e, yy in zip(eps, y):
        st = e["steps"][1:]
        for s in st:
            g[yy][0] += s["tce_sse_grip"]; g[yy][1] += s["tce_sse_trans"] + s["tce_sse_rot"] + s["tce_sse_grip"]
        if len(st) < 6:
            continue
        a = np.array([s["tce_sse_trans"] + s["tce_sse_rot"] for s in st]); b = np.array([s["acm_ss_trans"] + s["acm_ss_rot"] for s in st])
        if a.std() == 0 or b.std() == 0:
            continue
        per[yy].append(spearmanr(a, b).statistic)
    o["motion_rho_succ"] = round(float(np.median(per[0])), 4); o["n_motion_succ"] = len(per[0])
    o["motion_rho_fail"] = round(float(np.median(per[1])), 4) if per[1] else None; o["n_motion_fail"] = len(per[1])
    o["grip_share_succ"] = round(g[0][0] / g[0][1], 4); o["grip_share_fail"] = round(g[1][0] / g[1][1], 4)
    out[f"minlen{minlen}"] = o
R = [json.loads(l) for l in open(RUN + "/data/c3_campA_nas16_mon8/episodes.jsonl")]
s = [r for r in R if r["success"]]
out["succ_median_first_success_step"] = float(np.median([r["first_success_step"] for r in s]))
out["succ_median_n_env_steps"] = float(np.median([r["n_env_steps"] for r in s]))
out["succ_median_s_at_20Hz"] = out["succ_median_n_env_steps"] / 20
out["n_calls_per_exec"] = [float(np.median([r["n_calls"] for r in R])), float(np.median([r["n_shadow_calls"] for r in R]))]
print(json.dumps(out, indent=1))
json.dump(out, open(RUN + "/worktrees/worldmodel/scripts/audit_r02e_l1_sig.json", "w"), indent=1)
