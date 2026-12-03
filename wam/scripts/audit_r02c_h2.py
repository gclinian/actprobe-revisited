"""H2 (audit pass 2B part 1): own recomputation on the COMPLETE pi0.5 set (pi05_full).
1. The paper's 3 bundled pi0 allseen checkpoints on pi05_full: pooled / same-task (src norm), label-free dst norm,
   action inputs zeroed; own alpha-0.15 threshold of each checkpoint (fcp on the val successes of its released
   partition, taskmax window over test+val), F1 (window max >= tau) and share of successes with an alarm at any time;
   Spearman of per-task failure rates pi0 vs pi05_full.
2. Cross-fitted lookup table (priors from train+val of each protocol-B fold, applied to its test episodes, scored as
   one set) and STAC-Single (cumulative TCE) on all episodes, window over all episodes.
3. Transfer-matrix cells: pi05_full diagonal (OOF, all-episode window and per-fold window) and src -> dst cells.
Own loading, z-scoring, windows and AUROC; only the official ActProbeNet class is reused. One thread."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import glob, json, math, sys
import numpy as np
import torch

W = _WM_REPO
RUN = _WM_RUN
sys.path.insert(0, W + "/benchmarks/pi0_libero/code")
from lib.methods.actprobe import ActProbeNet  # noqa: E402
torch.set_num_threads(1)


def load(tag):
    F = f"{RUN}/data/an/features/{tag}"
    eps = {}
    for f in sorted(glob.glob(F + "/metrics_logs/task_*.jsonl")):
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


def pooled_same(items, snap=1e-6):
    t = np.array([i[0] for i in items]); y = np.array([i[1] for i in items]); w = np.array([i[2] for i in items])
    pu, pn = U(w[y == 1], w[y == 0])
    ws = np.round(w / snap) * snap if snap else w
    su = sn = 0
    for k in set(t.tolist()):
        u, n = U(ws[(t == k) & (y == 1)], ws[(t == k) & (y == 0)])
        su += u; sn += n
    return 100 * pu / pn, (100 * su / sn if sn else float("nan"))


def window(E, longest=None):
    if longest is None:
        longest = {}
        for e in E:
            longest[e["task"]] = max(longest.get(e["task"], 0), e["L"])
    return {id(e): min(e["L"], math.ceil(0.25 * longest[e["task"]])) for e in E}


@torch.no_grad()
def scores(model, E, emb, mu, sd, zero=False):
    out = []
    for e in E:
        x = (e["raw"] - mu) / (sd + 1e-7)
        if zero:
            x = np.zeros_like(x)
        ts = (np.arange(e["L"], dtype=np.float32) / 100.).reshape(-1, 1)
        xx = torch.from_numpy(np.hstack([x, ts]).astype(np.float32))[None]
        lang = torch.from_numpy(np.asarray(emb[e["task"]], np.float32))[None]
        out.append(model(xx, lang, torch.tensor([e["L"]]))[0].numpy())
    return out


def fcp_tau(v, alpha=0.15):
    n = len(v)
    q = min(np.ceil((n + 1) * (1 - alpha)) / n, 1.0)
    return float(np.quantile(np.asarray(v), q))


def own_tau(model, mu, sd, part, pi0, pemb):
    P = json.load(open(part))
    te = [pi0[k] for k in P["test"]]; va = [pi0[k] for k in P["val"]]
    tm = {}
    for e in te + va:
        tm[e["task"]] = max(tm.get(e["task"], 0), e["L"])
    sv = scores(model, va, pemb, mu, sd)
    vmax = [float(np.max(s[:min(e["L"], math.ceil(0.25 * tm[e["task"]]))])) for e, s in zip(va, sv) if e["y"] == 0]
    return fcp_tau(vmax)


def f1(y, pred):
    tp = int(((pred == 1) & (y == 1)).sum()); fp = int(((pred == 1) & (y == 0)).sum()); fn = int(((pred == 0) & (y == 1)).sum())
    return 100 * 2 * tp / (2 * tp + fp + fn) if tp else 0.0


def bundled(tag):
    from scipy.stats import spearmanr
    eps, emb = load(tag)
    E = list(eps.values())
    pi0, pemb = load("pi0_released")
    win = window(E)
    y = np.array([e["y"] for e in E])
    arr = np.concatenate([e["raw"] for e in E], 0)
    dmu, dsd = arr.mean(0).astype(np.float32), (arr.std(0) + 1e-8).astype(np.float32)
    res = []
    for r in (1, 2, 3):
        ck = torch.load(f"{W}/artifacts/table1/pi0_libero/allseen_run_{r}.pt", map_location="cpu", weights_only=True)
        m = ActProbeNet(); m.load_state_dict(ck["model_state_dict"]); m.eval()
        smu, ssd = np.array(ck["norm_mean"], np.float32), np.array(ck["norm_std"], np.float32)
        tau = own_tau(m, smu, ssd, f"{W}/artifacts/table1/partitions/pi0_libero/allseen_run_{r}.json", pi0, pemb)
        row = {"tau": tau}
        for name, mu, sd, z in (("src", smu, ssd, False), ("dst", dmu, dsd, False), ("zero", smu, ssd, True)):
            S = scores(m, E, emb, mu, sd, z)
            w = np.array([float(np.max(s[:win[id(e)]])) for e, s in zip(E, S)])
            p, st = pooled_same([(e["task"], e["y"], wi) for e, wi in zip(E, w)])
            row[name] = (p, st)
            if name == "src":
                pred = (w >= tau).astype(int)
                row["f1"] = f1(y, pred)
                anyal = [bool(np.any(s[:e["L"]] >= tau)) for e, s in zip(E, S) if e["y"] == 0]
                row["succ_alarm_any"] = float(np.mean(anyal))
        res.append(row)
        print(json.dumps(dict(run=r, **{k: (np.round(v, 4).tolist() if isinstance(v, tuple) else round(v, 5)) for k, v in row.items()})), flush=True)

    def ms(f):
        v = np.array([f(x) for x in res]); return round(float(v.mean()), 3), round(float(v.std()), 3)
    summ = dict(n=len(E), fail=int(y.sum()),
                src_pooled=ms(lambda x: x["src"][0]), src_same=ms(lambda x: x["src"][1]),
                dst_pooled=ms(lambda x: x["dst"][0]), dst_same=ms(lambda x: x["dst"][1]),
                zero_pooled=ms(lambda x: x["zero"][0]), f1=ms(lambda x: x["f1"]),
                succ_alarm_any=ms(lambda x: x["succ_alarm_any"]), tau=[round(x["tau"], 6) for x in res])
    rate = lambda D: {t: np.mean([e["y"] for e in D if e["task"] == t]) for t in range(10)}
    rp, rt = rate(list(pi0.values())), rate(E)
    summ["spearman"] = round(float(spearmanr([rp[t] for t in range(10)], [rt[t] for t in range(10)]).statistic), 4)
    # cross-fitted lookup over all episodes (train+val priors per fold -> its test episodes)
    sc = {}
    for fold in sorted(glob.glob(f"{RUN}/data/an/pred/{tag}/B/seen/fold*")):
        P = json.load(open(fold + "/partition.json"))
        cnt = {}
        for k in P["train"] + P["val"]:
            n, f_ = cnt.get(eps[k]["task"], (0, 0)); cnt[eps[k]["task"]] = (n + 1, f_ + eps[k]["y"])
        for k in P["test"]:
            n, f_ = cnt[eps[k]["task"]]
            sc[k] = (f_ + 1) / (n + 2)
    assert len(sc) == len(eps), (len(sc), len(eps))
    items = [(eps[k]["task"], eps[k]["y"], v) for k, v in sc.items()]
    summ["lookup_crossfit_one_set"] = round(pooled_same(items)[0], 3)
    # STAC-Single: cumulative TCE, window over all episodes
    st = [(e["task"], e["y"], float(np.max(np.cumsum(e["raw"][:, 1])[:win[id(e)]]))) for e in E]
    summ["stac_pooled_same"] = [round(v, 3) for v in pooled_same(st)]
    print("BUNDLED", tag, json.dumps(summ), flush=True)
    return summ


def diagonal(tag):
    eps, _ = load(tag)
    la = {}
    for e in eps.values():
        la[e["task"]] = max(la.get(e["task"], 0), e["L"])
    out = {}
    for mode in ("all", "fold"):
        PU = PN = SU = SN = 0.0
        for fold in sorted(glob.glob(f"{RUN}/data/an/pred/{tag}/B/seen/fold*")):
            for sd in sorted(glob.glob(fold + "/actprobe/seed*")):
                te = json.load(open(sd + "/test_episodes.json")); S = np.load(sd + "/test_scores.npz")
                lt = {}
                for i, e in enumerate(te):
                    lt[eps[e["audit_id"]]["task"]] = max(lt.get(eps[e["audit_id"]]["task"], 0), len(S[f"episode_{i}"]))
                t = []; yy = []; w = []
                for i, e in enumerate(te):
                    ep = eps[e["audit_id"]]; s = S[f"episode_{i}"]
                    assert len(s) == ep["L"] and ep["y"] == e["label"]
                    L = la[ep["task"]] if mode == "all" else lt[ep["task"]]
                    t.append(ep["task"]); yy.append(ep["y"]); w.append(float(np.max(s[:min(len(s), math.ceil(0.25 * L))])))
                t, yy, w = np.array(t), np.array(yy), np.array(w)
                u, n = U(w[yy == 1], w[yy == 0]); PU += u; PN += n
                ws = np.round(w / 1e-6) * 1e-6
                for k in set(t.tolist()):
                    u, n = U(ws[(t == k) & (yy == 1)], ws[(t == k) & (yy == 0)]); SU += u; SN += n
        out[mode] = (round(100 * PU / PN, 3), round(100 * SU / SN, 3))
    print("DIAG", tag, out, flush=True)
    return out


@torch.no_grad()
def transfer(src, dst):
    eps, emb = load(dst)
    E = list(eps.values())
    win = window(E)
    res = []
    for mp in sorted(glob.glob(f"{RUN}/data/an/pred/{src}/B/seen/fold*/actprobe/seed*/model.pt")):
        ck = torch.load(mp, map_location="cpu", weights_only=False)
        m = ActProbeNet(); m.load_state_dict(ck["model_state_dict"]); m.eval()
        mu, sd = np.array(ck["norm_mean"], np.float32), np.array(ck["norm_std"], np.float32)
        S = scores(m, E, emb, mu, sd)
        res.append(pooled_same([(e["task"], e["y"], float(np.max(s[:win[id(e)]]))) for e, s in zip(E, S)]))
    R = np.array(res)
    out = dict(n=len(res), pooled=(round(float(R[:, 0].mean()), 3), round(float(R[:, 0].std()), 3)),
               same=(round(float(R[:, 1].mean()), 3), round(float(R[:, 1].std()), 3)))
    print("XFER", src, "->", dst, json.dumps(out), flush=True)
    return out


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "bundled":
        bundled("pi05_full")
    elif what == "diag":
        diagonal("pi05_full")
    elif what == "xfer":
        transfer(sys.argv[2], sys.argv[3])


def snap_chain(v, tol=1e-6):
    """Tie convention re-implemented from the description in wm_an/common.py (values within tol chained into one tie)."""
    o = np.argsort(v, kind="stable"); sv = v[o]
    gid = np.concatenate([[0], np.cumsum(np.diff(sv) > tol)])
    first = sv[np.searchsorted(gid, gid)]
    out = np.empty_like(v); out[o] = first
    return out


@torch.no_grad()
def transfer_chain(src, dst):
    eps, emb = load(dst)
    E = list(eps.values()); win = window(E)
    t = np.array([e["task"] for e in E]); y = np.array([e["y"] for e in E])
    res = []
    for mp in sorted(glob.glob(f"{RUN}/data/an/pred/{src}/B/seen/fold*/actprobe/seed*/model.pt")):
        ck = torch.load(mp, map_location="cpu", weights_only=False)
        m = ActProbeNet(); m.load_state_dict(ck["model_state_dict"]); m.eval()
        mu, sd = np.array(ck["norm_mean"], np.float32), np.array(ck["norm_std"], np.float32)
        S = scores(m, E, emb, mu, sd)
        w = snap_chain(np.array([float(np.max(s[:win[id(e)]])) for e, s in zip(E, S)]))
        su = sn = 0
        for k in range(10):
            u, n = U(w[(t == k) & (y == 1)], w[(t == k) & (y == 0)]); su += u; sn += n
        res.append(100 * su / sn)
    R = np.array(res)
    print("XFER-CHAIN", src, "->", dst, round(float(R.mean()), 3), round(float(R.std()), 3), flush=True)


if __name__ == "__main__" and sys.argv[1] == "xfer_chain":
    transfer_chain(sys.argv[2], sys.argv[3])


def boot_same_task(B=1000, seed=0):
    """Group bootstrap ((task, init) groups resampled within task) of the shipped detector's same-task AUROC on
    pi05_full, src normalisation, mean score over the 3 checkpoints' window maxima and per checkpoint."""
    F = f"{RUN}/data/an/features/pi05_full/metrics_logs"
    grp = []
    for f in sorted(glob.glob(F + "/task_*.jsonl")):
        for line in open(f):
            d = json.loads(line)
            grp.append((d["task_id"], d.get("init", d.get("episode_id"))))
    eps, emb = load("pi05_full")
    E = list(eps.values()); win = window(E)
    assert len(grp) == len(E)
    t = np.array([e["task"] for e in E]); y = np.array([e["y"] for e in E])
    W_ = []
    for r in (1, 2, 3):
        ck = torch.load(f"{W}/artifacts/table1/pi0_libero/allseen_run_{r}.pt", map_location="cpu", weights_only=True)
        m = ActProbeNet(); m.load_state_dict(ck["model_state_dict"]); m.eval()
        S = scores(m, E, emb, np.array(ck["norm_mean"], np.float32), np.array(ck["norm_std"], np.float32))
        W_.append(np.array([float(np.max(s[:win[id(e)]])) for e, s in zip(E, S)]))
    rng = np.random.default_rng(seed)
    g = np.array([f"{a}|{b}" for a, b in grp])
    by_task = {k: np.unique(g[t == k]) for k in range(10)}
    idx_of = {gg: np.flatnonzero(g == gg) for gg in np.unique(g)}

    def st(w, idx):
        su = sn = 0
        for k in range(10):
            ii = idx[t[idx] == k]
            u, n = U(w[ii][y[ii] == 1], w[ii][y[ii] == 0]); su += u; sn += n
        return 100 * su / sn
    full = np.arange(len(E))
    est = [st(w, full) for w in W_]
    bs = []
    for _ in range(B):
        idx = np.concatenate([np.concatenate([idx_of[x] for x in rng.choice(by_task[k], len(by_task[k]))]) for k in range(10)])
        bs.append([st(w, idx) for w in W_])
    bs = np.array(bs)
    m = bs.mean(1)
    print("BOOT same-task per ckpt", np.round(est, 2).tolist(), "mean", round(float(np.mean(est)), 2),
          "95% CI of the 3-ckpt mean", np.round(np.percentile(m, [2.5, 97.5]), 2).tolist(),
          "per-ckpt CIs", [np.round(np.percentile(bs[:, j], [2.5, 97.5]), 2).tolist() for j in range(3)],
          "share of draws with mean <= 50", round(float((m <= 50).mean()), 3), flush=True)


if __name__ == "__main__" and sys.argv[1] == "boot":
    boot_same_task(int(sys.argv[2]) if len(sys.argv) > 2 else 1000)
