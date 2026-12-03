"""F3 audit: own recomputation from feature jsonl files of
 (1) Table 5 ratios + same-task AUROCs (early window = first min(L, ceil(0.25 * longest episode of the task among ALL
     episodes of the set)) calls; TCE mean over calls 1..c-1, ACM mean over calls 0..c-1),
 (2) relative disagreement r_full env7 = sqrt(chunk_mse)/action_norm per call k>=1, per-episode median, median over successes,
 (3) tce_motion: per-episode Spearman over calls k>=1 between (tce_sse_trans+rot) and (acm_ss_trans+rot), median by outcome,
 (4) gripper share of TCE pooled over calls k>=1 by outcome.
Prints one JSON line per tag."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import glob, json, math, sys
import numpy as np
from scipy.stats import spearmanr

RUN = _WM_RUN


def load(tag):
    eps = []
    for f in glob.glob(f"{RUN}/data/an/features/{tag}/metrics_logs/task_*.jsonl"):
        t = int(f.split("_")[-1][:-6])
        for line in open(f):
            d = json.loads(line)
            if len(d["steps"]) < 5:
                continue
            d["task"] = t
            eps.append(d)
    return eps


def U(pos, neg):
    pos, neg = np.asarray(pos), np.asarray(neg)
    return sum(((p > neg).sum() + 0.5 * (p == neg).sum()) for p in pos), len(pos) * len(neg)


def main(tags):
    for tag in tags:
        eps = load(tag)
        y = np.array([int(not e["success"]) for e in eps])
        tasks = np.array([e["task"] for e in eps])
        tmax = {}
        for e in eps:
            tmax[e["task"]] = max(tmax.get(e["task"], 0), len(e["steps"]))
        out = dict(tag=tag, n=len(eps), fail=int(y.sum()))
        for sig, key in (("tce", "chunk_mse"), ("acm", "action_norm")):
            v = []
            for e in eps:
                c = min(len(e["steps"]), max(1, math.ceil(0.25 * tmax[e["task"]])))
                x = [s[key] for s in (e["steps"][1:c] if sig == "tce" else e["steps"][:c])]
                v.append(np.mean(x) if x else np.nan)
            v = np.array(v, float)
            ok = np.isfinite(v)
            mf, ms = np.median(v[ok & (y == 1)]), np.median(v[ok & (y == 0)])
            uw = pw = 0.0
            for t in np.unique(tasks):
                m = ok & (tasks == t)
                u, p = U(v[m & (y == 1)], v[m & (y == 0)])
                uw += u
                pw += p
            out[f"{sig}_ratio"] = round(mf / ms, 4)
            out[f"{sig}_same_task"] = round(100 * uw / pw, 3) if pw else None
        # disagreement r_full env7 (successes), from per-call features
        meds = {0: [], 1: []}
        for e, yy in zip(eps, y):
            r = [math.sqrt(s["chunk_mse"]) / s["action_norm"] for s in e["steps"][1:] if s["action_norm"] > 0]
            if r:
                meds[yy].append(np.median(r))
        out["r_full_env7_succ"] = round(float(np.median(meds[0])), 4)
        out["r_full_env7_fail"] = round(float(np.median(meds[1])), 4) if meds[1] else None
        st1 = eps[0]["steps"][1]
        if "tce_sse_trans" in st1 and "tce_sse_grip" in st1:
            per = {0: [], 1: []}
            g = {0: [0.0, 0.0], 1: [0.0, 0.0]}
            for e, yy in zip(eps, y):
                st = e["steps"][1:]
                for s in st:
                    g[yy][0] += s["tce_sse_grip"]
                    g[yy][1] += s["tce_sse_trans"] + s["tce_sse_rot"] + s["tce_sse_grip"]
                if len(st) < 6:
                    continue
                a = np.array([s["tce_sse_trans"] + s["tce_sse_rot"] for s in st])
                b = np.array([s["acm_ss_trans"] + s["acm_ss_rot"] for s in st])
                if a.std() == 0 or b.std() == 0:
                    continue
                per[yy].append(spearmanr(a, b).statistic)
            out["motion_rho_succ"] = round(float(np.median(per[0])), 4)
            out["motion_rho_fail"] = round(float(np.median(per[1])), 4) if per[1] else None
            out["n_motion_succ"] = len(per[0])
            out["grip_share_succ"] = round(g[0][0] / g[0][1], 4)
            out["grip_share_fail"] = round(g[1][0] / g[1][1], 4) if g[1][1] else None
        print(json.dumps(out))


if __name__ == "__main__":
    main(sys.argv[1:])
