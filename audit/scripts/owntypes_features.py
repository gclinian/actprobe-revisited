"""F-types T3: training-free per-call detectors in REAL action units (campaign field `chunks_env`).

  python scripts/owntypes_features.py [--workers 3]   (analysis env: source env.sh)

Chunk C_k: (6, H=50, 7), rows: 0 = requested instruction / noise eps0 (EXECUTED), 1 = empty instruction / eps0,
2..5 = requested instruction / eps1..eps4 (row layout asserted from the episode meta). r = 10 executed steps per call.
Same-instruction samples S = rows [0, 2, 3, 4, 5].
Per call k (all 0 at k = 0 where a previous call is needed):
  tce          mean over (H-r) x 7 of (C_{k-1}[0, r:] - C_k[0, :H-r])^2                    (ActProbe TCE)
  stac_single  cumsum of tce
  acm_exec     sqrt(mean(C_k[0, :r]^2)); detector neg_acm_exec = -acm_exec (low magnitude = failure on LIBERO)
  samp_var     variance (ddof 0) over S per (time, dim), mean over the H x 7 chunk;  samp_var_cum = cumsum
  stac_multi_inst  mean over the 5 x 5 pairs (i of call k-1, j of call k) of mean((S_i^{k-1}[r:] - S_j^k[:H-r])^2);
               stac_multi = cumsum
  stac_energy_inst  energy distance between X = {S_i^{k-1}[r:] flattened (280-d)} and Y = {S_j^k[:H-r]}:
               2 mean_ij ||X_i - Y_j|| - mean_{i!=i'} ||X_i - X_i'|| - mean_{j!=j'} ||Y_j - Y_j'||;  stac_energy = cumsum
  instr_gap    mean over H x 7 of (C_k[0] - C_k[1])^2 (requested vs empty instruction, shared noise)
  step_index   k
Output: results/own/types_v2/features.npz (keys, offsets, per-call arrays) + per-episode cache (incremental).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from apdata import common as C  # noqa: E402

OUT = C.OUT / "types_v2"
CACHE = OUT / "feat_cache"
R = C.REPLAN
SAMPLES = [0, 2, 3, 4, 5]
RAW = ["tce", "acm_exec", "samp_var", "stac_multi_inst", "stac_energy_inst", "instr_gap"]
VERSION = 2


def _pdist_mean(A, B, offdiag=False):
    d = np.sqrt(np.maximum(((A[:, None, :] - B[None, :, :]) ** 2).sum(-1), 0.0))
    if offdiag:
        n = len(A)
        return float(d[~np.eye(n, dtype=bool)].mean())
    return float(d.mean())


def episode_detectors(Ce: np.ndarray) -> dict:
    Ce = np.asarray(Ce, np.float64)
    K, B, H, D = Ce.shape
    assert B == 6 and D == 7 and H == C.HORIZON, Ce.shape
    c0 = Ce[:, 0]
    S = Ce[:, SAMPLES]
    out = {k: np.zeros(K) for k in RAW}
    out["acm_exec"] = np.sqrt((c0[:, :R] ** 2).mean((1, 2)))
    out["samp_var"] = S.var(1).mean((1, 2))
    out["instr_gap"] = ((c0 - Ce[:, 1]) ** 2).mean((1, 2))
    for k in range(1, K):
        out["tce"][k] = ((c0[k - 1, R:] - c0[k, :H - R]) ** 2).mean()
        X = S[k - 1, :, R:].reshape(len(SAMPLES), -1)
        Y = S[k, :, :H - R].reshape(len(SAMPLES), -1)
        sq = ((X[:, None, :] - Y[None, :, :]) ** 2)  # (5, 5, 280)
        out["stac_multi_inst"][k] = sq.mean()
        out["stac_energy_inst"][k] = 2 * _pdist_mean(X, Y) - _pdist_mean(X, X, True) - _pdist_mean(Y, Y, True)
    return {k: v.astype(np.float64) for k, v in out.items()}


def cache_path(rec):
    return CACHE / rec["bench"] / (C.stem(rec) + ".npz")


def one(args):
    camp, rec = args
    p = cache_path(rec)
    try:
        with np.load(camp / rec["file"], allow_pickle=False) as z:
            m = json.loads(str(z["meta_json"]))
            assert list(z["tasks"])[1] == "" and len(set(np.asarray(z["tasks"])[SAMPLES])) == 1, list(z["tasks"])
            assert "EXECUTED" in m["row_layout"][0] and "empty" in m["row_layout"][1]
            ct = np.asarray(z["call_t"])
            assert len(ct) < 2 or np.all(np.diff(ct) == R)
            d = episode_detectors(np.asarray(z["chunks_env"]))
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(p.name + ".tmp.npz")
        np.savez(tmp, version=VERSION, **d)
        os.replace(tmp, p)
        return rec["key"], None
    except Exception as e:  # noqa: BLE001
        return rec["key"], repr(e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()
    t0 = time.time()
    camp = C.CAMPAIGN
    recs, _ = C.read_records(camp)
    order = {b: i for i, b in enumerate(C.BENCH_ORDER)}
    recs.sort(key=lambda r: (order.get(r["bench"], 9), r["task"], r["seed"], r["init"]))

    def ok(r):
        p = cache_path(r)
        if not p.exists():
            return False
        try:
            with np.load(p) as z:
                return int(z["version"]) == VERSION
        except Exception:
            return False

    todo = [r for r in recs if not ok(r)]
    print(f"[{time.strftime('%H:%M:%S')}] {len(recs)} episodes, {len(todo)} to compute", flush=True)
    errs = []
    if todo:
        with Pool(max(1, min(3, args.workers))) as pool:
            for key, err in pool.imap_unordered(one, [(camp, r) for r in todo], chunksize=8):
                if err:
                    errs.append((key, err))
    keys, off, arrs = [], [0], {k: [] for k in RAW}
    for r in recs:
        p = cache_path(r)
        if not p.exists():
            continue
        with np.load(p) as z:
            n = len(z["tce"])
            if n != int(r["n_calls"]):
                errs.append((r["key"], f"n_calls {n} != {r['n_calls']}"))
                continue
            for k in RAW:
                arrs[k].append(z[k])
        keys.append(r["key"])
        off.append(off[-1] + n)
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / "features.tmp.npz"
    np.savez(tmp, keys=np.array(keys), off=np.array(off, np.int64), **{k: np.concatenate(v) for k, v in arrs.items()})
    os.replace(tmp, OUT / "features.npz")
    print(f"[{time.strftime('%H:%M:%S')}] features for {len(keys)} episodes ({off[-1]} calls), errors {len(errs)} "
          f"{errs[:5]}; {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
