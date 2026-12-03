"""F3 audit: own recomputation of the paper's bundled pi0 detectors (3 allseen checkpoints) on target feature sets.
Own feature loading, own z-scoring, own windows and own AUROC; only the network class is the official one.
Prints per checkpoint: pooled AUROC (src norm), same-task (src norm), pooled/same-task with label-free DST norm,
pooled with both action inputs zeroed (lang_time), and per-task failure-rate Spearman pi0 vs target."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import glob, json, math, os, sys
import numpy as np
import torch

W = _WM_REPO
RUN = _WM_RUN
sys.path.insert(0, W + "/benchmarks/pi0_libero/code")
from lib.methods.actprobe import ActProbeNet  # noqa: E402

torch.set_num_threads(2)


def load(tag):
    eps = []
    F = f"{RUN}/data/an/features/{tag}"
    files = sorted(glob.glob(F + "/metrics_logs/task_*.jsonl"), key=lambda p: int(p.split("_")[-1][:-6]))
    for f in files:
        t = int(f.split("_")[-1][:-6])
        for line in open(f):
            d = json.loads(line)
            if len(d["steps"]) < 5:
                continue
            raw = np.array([[s.get("action_norm", 0.0) or 0.0, s.get("chunk_mse", 0.0) or 0.0] for s in d["steps"]], np.float32)
            eps.append(dict(raw=raw, y=int(not d["success"]), task=t, L=len(d["steps"])))
    emb = np.load(F + "/task_embeddings.npy", allow_pickle=True).item()
    return eps, emb


def auroc(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if len(pos) == 0 or len(neg) == 0:
        return 0.0, 0
    U = sum(((p > neg).sum() + 0.5 * (p == neg).sum()) for p in pos)
    return U, len(pos) * len(neg)


def metrics_from_scores(eps, scores, snap_tol=1e-6):
    longest = {}
    for e in eps:
        longest[e["task"]] = max(longest.get(e["task"], 0), e["L"])
    w = np.array([float(np.max(s[:min(e["L"], math.ceil(0.25 * longest[e["task"]]))])) for e, s in zip(eps, scores)])
    y = np.array([e["y"] for e in eps])
    U, n = auroc(w[y == 1], w[y == 0])
    ws = np.round(w / snap_tol) * snap_tol if snap_tol else w
    Us = ns = 0.0
    for t in sorted(set(e["task"] for e in eps)):
        m = np.array([e["task"] == t for e in eps])
        u, k = auroc(ws[m & (y == 1)], ws[m & (y == 0)])
        Us += u
        ns += k
    return 100 * U / n, (100 * Us / ns if ns else float("nan"))


@torch.no_grad()
def predict(model, eps, emb, mean, std, zero_action=False):
    out = []
    for e in eps:
        x = (e["raw"] - mean) / (std + 1e-7)
        if zero_action:
            x = np.zeros_like(x)
        ts = (np.arange(e["L"], dtype=np.float32) / 100.).reshape(-1, 1)
        x = torch.from_numpy(np.hstack([x, ts]).astype(np.float32))[None]
        lang = torch.from_numpy(np.asarray(emb[e["task"]], np.float32))[None]
        out.append(model(x, lang, torch.tensor([e["L"]]))[0].numpy())
    return out


def rates(eps):
    r = {}
    for e in eps:
        n, f = r.get(e["task"], (0, 0))
        r[e["task"]] = (n + 1, f + e["y"])
    return {k: f / n for k, (n, f) in r.items()}


def main(tags):
    from scipy.stats import spearmanr
    pi0, _ = load("pi0_released")
    rp = rates(pi0)
    for tag in tags:
        eps, emb = load(tag)
        arr = np.concatenate([e["raw"] for e in eps], 0)
        dmean, dstd = arr.mean(0).astype(np.float32), (arr.std(0) + 1e-8).astype(np.float32)
        res = []
        for r in (1, 2, 3):
            ck = torch.load(f"{W}/artifacts/table1/pi0_libero/allseen_run_{r}.pt", map_location="cpu", weights_only=True)
            m = ActProbeNet()
            m.load_state_dict(ck["model_state_dict"])
            m.eval()
            sm, ss = np.array(ck["norm_mean"], np.float32), np.array(ck["norm_std"], np.float32)
            a = metrics_from_scores(eps, predict(m, eps, emb, sm, ss))
            b = metrics_from_scores(eps, predict(m, eps, emb, dmean, dstd))
            c = metrics_from_scores(eps, predict(m, eps, emb, sm, ss, zero_action=True))
            res.append(a + b + c)
        R = np.array(res)
        rt = rates(eps)
        ks = sorted(set(rp) & set(rt))
        rho = spearmanr([rp[k] for k in ks], [rt[k] for k in ks]).statistic
        print(json.dumps(dict(tag=tag, n=len(eps), fail=int(sum(e["y"] for e in eps)),
                              per_run=np.round(R, 3).tolist(),
                              mean=np.round(R.mean(0), 3).tolist(), std_pop=np.round(R.std(0), 3).tolist(),
                              cols=["src_pooled", "src_same", "dst_pooled", "dst_same", "zero_pooled", "zero_same"],
                              spearman_pi0=round(float(rho), 4))))


if __name__ == "__main__":
    main(sys.argv[1:])
