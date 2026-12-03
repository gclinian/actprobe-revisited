"""Audit L3 (round 2, pass 2B part 3): independent re-implementation of P18's r = sqrt(TCE)/max(ACM, floor) on the
env6 feature files (no pipeline code imported). Prints a JSON summary to stdout and writes
scripts/audit_r02e_l3_relcons.json.

Definitions as registered (predictions.tsv P18) and as documented in the producing script's docstring:
- per query k >= 1: TCE_k = chunk_mse, ACM_k = action_norm of the env6 features; query 0 has r = 0;
- floor = 1st percentile (numpy linear) of ACM_k over queries k >= 1 of the successful episodes; clamp below;
- window q: c = min(L, ceil(q * longest episode of the task over ALL episodes of the set)); runmean = mean over
  queries 1..c-1 (0 if c = 1); cumsum = sum over queries 0..c-1;
- same-task AUROC = sum U / sum pairs within task, failure positive, ties 0.5; pooled = all pairs;
- group bootstrap: (task, init) groups resampled within task (all seeds of a group together), own RNG.
"""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import glob, json, math, os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np

RUN = _WM_RUN
TAGS = ["lwL_env6", "smolvla_lw_env6", "smS_env6", "pi05_full_env6", "c3B_env6"]


def load(tag):
    eps = []
    for f in sorted(glob.glob(f"{RUN}/data/an/features/{tag}/metrics_logs/*.jsonl")):
        for line in open(f):
            d = json.loads(line)
            st = d["steps"]
            eps.append(dict(task=d["task_id"], init=d["init"], y=int(not d["success"]), L=len(st),
                            tce=np.array([s["chunk_mse"] for s in st], float),
                            acm=np.array([s["action_norm"] for s in st], float)))
    return eps


def scores(eps, floor, q, kind):
    tmax = {}
    for e in eps:
        tmax[e["task"]] = max(tmax.get(e["task"], 0), e["L"])
    out = []
    for e in eps:
        c = min(e["L"], max(1, math.ceil(q * tmax[e["task"]]))) if q is not None else e["L"]
        if kind.startswith("r"):
            x = np.sqrt(e["tce"]) / (np.maximum(e["acm"], floor) if floor is not None else e["acm"])
        elif kind.startswith("tce"):
            x = e["tce"].copy()
        elif kind.startswith("clock"):
            x = np.arange(e["L"], dtype=float)
        x[0] = 0.0
        if kind.endswith("runmean"):
            v = float(np.mean(x[1:c])) if c > 1 else 0.0
        elif kind.endswith("cummax"):
            v = float(np.max(x[:c]))
        else:
            v = float(np.sum(x[:c]))
        out.append(v)
    return np.array(out)


def cmp_matrix(p, n):
    return (p[:, None] > n[None, :]).astype(float) + 0.5 * (p[:, None] == n[None, :])


def same_task(v, eps):
    U = P = 0.0
    for t in sorted({e["task"] for e in eps}):
        idx = [i for i, e in enumerate(eps) if e["task"] == t]
        p = np.array([v[i] for i in idx if eps[i]["y"] == 1]); n = np.array([v[i] for i in idx if eps[i]["y"] == 0])
        if len(p) and len(n):
            U += cmp_matrix(p, n).sum(); P += len(p) * len(n)
    return 100 * U / P


def pooled(v, eps):
    y = np.array([e["y"] for e in eps])
    return 100 * cmp_matrix(v[y == 1], v[y == 0]).mean()


def boot(vs, eps, draws, seed=12345):
    """Same draws for every score in vs (dict name -> values); returns dict name -> array of same-task AUROCs."""
    rng = np.random.default_rng(seed)
    tasks = sorted({e["task"] for e in eps})
    pre = []
    for t in tasks:
        idx = [i for i, e in enumerate(eps) if e["task"] == t]
        groups = sorted({eps[i]["init"] for i in idx})
        g_of = {g: k for k, g in enumerate(groups)}
        pi = [i for i in idx if eps[i]["y"] == 1]; ni = [i for i in idx if eps[i]["y"] == 0]
        gp = np.array([g_of[eps[i]["init"]] for i in pi], dtype=int); gn = np.array([g_of[eps[i]["init"]] for i in ni], dtype=int)
        mats = {k: cmp_matrix(v[pi], v[ni]) for k, v in vs.items()}
        pre.append((len(groups), gp, gn, mats))
    res = {k: np.empty(draws) for k in vs}
    for b in range(draws):
        U = {k: 0.0 for k in vs}; P = 0.0
        for ng, gp, gn, mats in pre:
            cnt = np.bincount(rng.integers(0, ng, ng), minlength=ng).astype(float)
            wp, wn = cnt[gp], cnt[gn]
            if wp.sum() == 0 or wn.sum() == 0:
                continue
            P += wp.sum() * wn.sum()
            for k, M in mats.items():
                U[k] += wp @ M @ wn
        for k in vs:
            res[k][b] = 100 * U[k] / P
    return res


def main():
    out = {}
    for tag in TAGS:
        eps = load(tag)
        succ_acm = np.concatenate([e["acm"][1:] for e in eps if e["y"] == 0])
        floor = float(np.percentile(succ_acm, 1))
        n_q = sum(e["L"] - 1 for e in eps)
        n_cl = sum(int((e["acm"][1:] < floor).sum()) for e in eps)
        o = dict(n=len(eps), fails=sum(e["y"] for e in eps), floor=floor, clamped=n_cl, queries=n_q)
        v = {k: scores(eps, floor, 0.25, k) for k in ("r_runmean", "r_cumsum", "tce_runmean", "tce_cumsum")}
        for k, x in v.items():
            o[f"{k}_q025_same"] = same_task(x, eps)
            o[f"{k}_q025_pooled"] = pooled(x, eps)
        # floor sensitivity (Light-WAM and arm B matter most)
        for fl_name, fl in (("nofloor", 1e-12), ("p0.1", float(np.percentile(succ_acm, 0.1))), ("p5", float(np.percentile(succ_acm, 5)))):
            o[f"r_runmean_q025_same_{fl_name}"] = same_task(scores(eps, fl, 0.25, "r_runmean"), eps)
        # half-episode window and the clock (length confound check)
        for k in ("r_cumsum", "tce_cumsum", "clock_cummax"):
            o[f"{k}_q050_same"] = same_task(scores(eps, floor, 0.5, k), eps)
        # ratios of median episode-mean r, early and whole episode
        for wname, q in (("early", 0.25), ("whole", None)):
            x = scores(eps, floor, q, "r_runmean")
            y = np.array([e["y"] for e in eps])
            o[f"ratio_{wname}"] = float(np.median(x[y == 1]) / np.median(x[y == 0]))
        draws = 2000 if len(eps) <= 1500 else 1000
        bs = boot({"r": v["r_runmean"], "t": v["tce_runmean"]}, eps, draws)
        o["boot_draws"] = draws
        o["r_ci"] = [float(np.percentile(bs["r"], 2.5)), float(np.percentile(bs["r"], 97.5))]
        o["t_ci"] = [float(np.percentile(bs["t"], 2.5)), float(np.percentile(bs["t"], 97.5))]
        d = bs["r"] - bs["t"]
        o["diff"] = o["r_runmean_q025_same"] - o["tce_runmean_q025_same"]
        o["diff_ci"] = [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]
        o["r_share_le50"] = float((bs["r"] <= 50).mean())
        out[tag] = o
        print(tag, json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in o.items()}), flush=True)
    json.dump(out, open(RUN + "/worktrees/worldmodel/scripts/audit_r02e_l3_relcons.json", "w"), indent=1)


if __name__ == "__main__":
    main()
