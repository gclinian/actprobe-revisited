"""J2 (audit pass 2B part 2): own recomputation on Cosmos3-Edge arm B (c3B_env7).
Reuses the auditor's own pass-2B driver scripts/audit_r02c_h2.py (own loading, z-scoring, windows, AUROC, fcp tau;
only the official ActProbeNet class is reused): shipped pi0 detector (3 bundled checkpoints) on c3B_env7, arm-B
diagonal of the transfer matrix, src -> dst transfer cells; group bootstrap of the shipped detector's same-task
AUROC on c3B_env7. One thread.
Usage: audit_r02d_j2.py bundled | diag | xfer SRC DST | xfer_chain SRC DST | boot [B]"""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import importlib.util, sys, json, glob, math
import numpy as np

W = _WM_REPO
spec = importlib.util.spec_from_file_location("h2", W + "/scripts/audit_r02c_h2.py")
h2 = importlib.util.module_from_spec(spec)
argv = sys.argv
sys.argv = ["x", "none"]
spec.loader.exec_module(h2)
sys.argv = argv
import torch
torch.set_num_threads(1)

TAG = "c3B_env7"


def boot(B=1000, seed=0, norm='src'):
    F = f"{h2.RUN}/data/an/features/{TAG}/metrics_logs"
    grp = []
    for f in sorted(glob.glob(F + "/task_*.jsonl")):
        for line in open(f):
            d = json.loads(line)
            grp.append((d["task_id"], d.get("init", d.get("episode_id"))))
    eps, emb = h2.load(TAG)
    E = list(eps.values()); win = h2.window(E)
    assert len(grp) == len(E)
    t = np.array([e["task"] for e in E]); y = np.array([e["y"] for e in E])
    arr = np.concatenate([e["raw"] for e in E], 0)
    dmu, dsd = arr.mean(0).astype(np.float32), (arr.std(0) + 1e-8).astype(np.float32)
    W_ = []
    for r in (1, 2, 3):
        ck = torch.load(f"{W}/artifacts/table1/pi0_libero/allseen_run_{r}.pt", map_location="cpu", weights_only=True)
        m = h2.ActProbeNet(); m.load_state_dict(ck["model_state_dict"]); m.eval()
        mu, sd = (np.array(ck["norm_mean"], np.float32), np.array(ck["norm_std"], np.float32)) if norm == "src" else (dmu, dsd)
        S = h2.scores(m, E, emb, mu, sd)
        W_.append(np.array([float(np.max(s[:win[id(e)]])) for e, s in zip(E, S)]))
    rng = np.random.default_rng(seed)
    g = np.array([f"{a}|{b}" for a, b in grp])
    by_task = {k: np.unique(g[t == k]) for k in range(10)}
    idx_of = {gg: np.flatnonzero(g == gg) for gg in np.unique(g)}

    def st(w, idx):
        su = sn = 0
        for k in range(10):
            ii = idx[t[idx] == k]
            u, n = h2.U(w[ii][y[ii] == 1], w[ii][y[ii] == 0]); su += u; sn += n
        return 100 * su / sn if sn else np.nan
    full = np.arange(len(E))
    est = [st(w, full) for w in W_]
    bs = []
    for _ in range(B):
        idx = np.concatenate([np.concatenate([idx_of[x] for x in rng.choice(by_task[k], len(by_task[k]))]) for k in range(10)])
        bs.append([st(w, idx) for w in W_])
    bs = np.array(bs); m = np.nanmean(bs, 1)
    print("BOOT", TAG, norm, "per ckpt", np.round(est, 2).tolist(), "mean", round(float(np.mean(est)), 2),
          "95% CI 3-ckpt mean", np.round(np.nanpercentile(m, [2.5, 97.5]), 2).tolist(),
          "share <= 50", round(float((m <= 50).mean()), 3), flush=True)


if __name__ == "__main__":
    w = sys.argv[1]
    if w == "bundled":
        h2.bundled(TAG)
    elif w == "diag":
        h2.diagonal(TAG)
    elif w == "xfer":
        h2.transfer(sys.argv[2], sys.argv[3])
    elif w == "xfer_chain":
        h2.transfer_chain(sys.argv[2], sys.argv[3])
    elif w == "boot":
        boot(int(sys.argv[2]) if len(sys.argv) > 2 else 1000, norm=sys.argv[3] if len(sys.argv) > 3 else "src")
