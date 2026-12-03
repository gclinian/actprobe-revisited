"""G2 (audit pass 2A): own recomputation of transfer-matrix cells involving pi05_lw.
- diagonal pi05_lw: out-of-fold protocol-B seen ActProbe scores (test_scores.npz of 5 folds x 3 seeds), window =
  ceil(0.25 x longest episode of the task among ALL episodes of the set); same-task = sum U / sum pairs over
  failure-success pairs of the same task within a fold, pooled over folds and seeds; pooled = pairs within a fold.
  Also the per-fold window (longest TEST episode of the task in the fold) for comparison.
- off-diagonal src -> dst: the 15 source models (B/seen/fold*/actprobe/seed*/model.pt) applied to all dst episodes with
  the source normalisation stored in model.pt; same-task early AUROC with the all-episode dst window; mean +- pop std.
Own loading, windows and AUROC; only the official network class is reused."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import glob, json, math, sys
import numpy as np
import torch

W = _WM_REPO
RUN = _WM_RUN
sys.path.insert(0, W + "/benchmarks/pi0_libero/code")
from lib.methods.actprobe import ActProbeNet  # noqa: E402
torch.set_num_threads(4)


def load(tag):
    F = f"{RUN}/data/an/features/{tag}"
    eps = {}
    for f in glob.glob(F + "/metrics_logs/task_*.jsonl"):
        t = f.split("/")[-1][:-6]
        for i, line in enumerate(open(f)):
            d = json.loads(line)
            raw = np.array([[s.get("action_norm", 0.0) or 0.0, s.get("chunk_mse", 0.0) or 0.0] for s in d["steps"]], np.float32)
            eps[f"{t}/loader_row_{i}"] = dict(raw=raw, y=int(not d["success"]), task=int(t.split("_")[1]), L=len(d["steps"]))
    emb = np.load(F + "/task_embeddings.npy", allow_pickle=True).item()
    return eps, emb


def U(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if not len(pos) or not len(neg):
        return 0.0, 0
    return float(sum(((p > neg).sum() + 0.5 * (p == neg).sum()) for p in pos)), len(pos) * len(neg)


def st_and_pooled(items):
    """items: list of (task, y, wmax). Returns (pooled U, pairs, same-task U, pairs)."""
    y = np.array([i[1] for i in items]); w = np.array([i[2] for i in items]); t = np.array([i[0] for i in items])
    pu, pn = U(w[y == 1], w[y == 0])
    su = sn = 0
    for k in set(t):
        u, n = U(w[(t == k) & (y == 1)], w[(t == k) & (y == 0)])
        su += u; sn += n
    return pu, pn, su, sn


def diagonal(tag):
    eps, _ = load(tag)
    longest_all = {}
    for e in eps.values():
        longest_all[e["task"]] = max(longest_all.get(e["task"], 0), e["L"])
    out = {}
    for mode in ("all", "fold"):
        PU = PN = SU = SN = 0
        for fold in sorted(glob.glob(f"{RUN}/data/an/pred/{tag}/B/seen/fold*")):
            for sd in sorted(glob.glob(fold + "/actprobe/seed*")):
                te = json.load(open(sd + "/test_episodes.json"))
                sc = np.load(sd + "/test_scores.npz")
                lt = {}
                for i, e in enumerate(te):
                    lt[eps[e["audit_id"]]["task"]] = max(lt.get(eps[e["audit_id"]]["task"], 0), len(sc[f"episode_{i}"]))
                items = []
                for i, e in enumerate(te):
                    ep = eps[e["audit_id"]]
                    s = sc[f"episode_{i}"]
                    assert len(s) == ep["L"] and ep["y"] == e["label"]
                    L = longest_all[ep["task"]] if mode == "all" else lt[ep["task"]]
                    items.append((ep["task"], ep["y"], float(np.max(s[:min(len(s), math.ceil(0.25 * L))]))))
                a, b, c, d = st_and_pooled(items)
                PU += a; PN += b; SU += c; SN += d
        out[mode] = (100 * PU / PN, 100 * SU / SN)
    return out


@torch.no_grad()
def transfer(src, dst):
    eps, emb = load(dst)
    E = list(eps.values())
    longest = {}
    for e in E:
        longest[e["task"]] = max(longest.get(e["task"], 0), e["L"])
    res = []
    for mp in sorted(glob.glob(f"{RUN}/data/an/pred/{src}/B/seen/fold*/actprobe/seed*/model.pt")):
        ck = torch.load(mp, map_location="cpu", weights_only=False)
        m = ActProbeNet(); m.load_state_dict(ck["model_state_dict"]); m.eval()
        mu, sdv = np.array(ck["norm_mean"], np.float32), np.array(ck["norm_std"], np.float32)
        items = []
        for e in E:
            x = (e["raw"] - mu) / (sdv + 1e-7)
            ts = (np.arange(e["L"], dtype=np.float32) / 100.).reshape(-1, 1)
            xx = torch.from_numpy(np.hstack([x, ts]).astype(np.float32))[None]
            lang = torch.from_numpy(np.asarray(emb[e["task"]], np.float32))[None]
            s = m(xx, lang, torch.tensor([e["L"]]))[0].numpy()
            items.append((e["task"], e["y"], float(np.max(s[:min(e["L"], math.ceil(0.25 * longest[e["task"]]))]))))
        a, b, c, d = st_and_pooled(items)
        res.append((100 * a / b, 100 * c / d))
    R = np.array(res)
    return len(res), R.mean(0), R.std(0)


if __name__ == "__main__":
    print("diag pi05_lw", diagonal("pi05_lw"))
    print("diag pi0_released", diagonal("pi0_released"))
    for s, d in [("pi05_lw", "smolvla_lw"), ("smS_env7", "pi05_lw"), ("pi0_released", "pi05_lw")]:
        n, mu, sd = transfer(s, d)
        print(f"{s} -> {d}: n_models={n} pooled {mu[0]:.3f} ± {sd[0]:.3f}, same-task {mu[1]:.3f} ± {sd[1]:.3f}", flush=True)
