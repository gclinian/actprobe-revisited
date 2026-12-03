"""F-audit A1 (part 2): per-episode extra features that results/own/audit/dataset (= own_build_dataset.py output)
does not contain. Incremental: one cache file per finished episode, results/own/audit/dataset/extra/<bench>/<stem>.npz.

Per policy call k (chunks C_k of shape (6, 50, 7); rows 0 = requested instruction / noise eps0 (executed),
1 = empty instruction / eps0, 2-5 = requested instruction / fresh noise eps1..eps4; r = 10 = replan):
  stac_multi_k = mean over i in S, j in S (S = rows 0,2,3,4,5; 25 pairs) of mean_{t<40, d}
                 (C_{k-1}[i, r:] - C_k[j, :H-r])^2 ;  0 at k = 0  (our multi-sample STAC; per-call, cumsum later)
  stac_energy_k = energy distance between X = the 5 rows of call k-1, steps [10:50], flattened (280-d) and Y = the
                 5 rows of call k, steps [0:40]: 2 mean_ij ||X_i - Y_j|| - mean_{i!=i'} ||X_i - X_i'||
                 - mean_{j!=j'} ||Y_j - Y_j'|| (Euclidean; 0 at k = 0)  (lead's definition, shared with F-types)
  instr_gap_k  = mean_{t, d} (C_k[0] - C_k[1])^2     (MSE requested vs empty instruction, whole chunk)
  samp_var_k   = mean_{t, d} var_{rows S}(C_k)       (ddof 0) -- recomputed and checked == dataset disp_chunk
  tce_k, acm_k recomputed and checked == dataset tce / acm_exec (same definitions as src/apdata/features.py)
for both action spaces (_e = chunks_env = real action units, _n = normalised policy output).
Per episode: init_obj_pos = obj_pos_f32[0] (positions of all movable objects = LIBERO objects_dict, after the first
policy step; objects have not been touched yet), object names, md5 of sim_state_after_init (the init state actually
set), fixture names/positions after reset (fixture placement depends on the reset seed).

Usage: python scripts/ownaudit_extra.py [--workers 3]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import traceback
from multiprocessing import Pool
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
from apdata import common as C  # noqa: E402

OUT = RUN / "results/own/audit/dataset/extra"
S_ROWS = [0, 2, 3, 4, 5]
R_ = 10


def cache_path(rec):
    return OUT / rec["bench"] / (C.stem(rec) + ".npz")


def feats(Ch):
    C_ = Ch.astype(np.float32)
    K, B, H, D = C_.shape
    S = C_[:, S_ROWS]
    sm = np.zeros(K, np.float64)
    en = np.zeros(K, np.float64)
    n = S.shape[1]
    off = ~np.eye(n, dtype=bool)
    for k in range(1, K):
        prev = S[k - 1][:, R_:]          # (5, 40, 7)
        cur = S[k][:, : H - R_]          # (5, 40, 7)
        d = prev[:, None] - cur[None, :]  # (5, 5, 40, 7)
        sm[k] = float((d.astype(np.float64) ** 2).mean())
        X = prev.reshape(n, -1).astype(np.float64)
        Y = cur.reshape(n, -1).astype(np.float64)
        dxy = np.linalg.norm(X[:, None] - Y[None], axis=-1)
        dxx = np.linalg.norm(X[:, None] - X[None], axis=-1)[off]
        dyy = np.linalg.norm(Y[:, None] - Y[None], axis=-1)[off]
        en[k] = 2 * dxy.mean() - dxx.mean() - dyy.mean()
    gap = ((C_[:, 0] - C_[:, 1]).astype(np.float64) ** 2).mean((1, 2))
    var = S.var(1).mean((1, 2))
    c0 = C_[:, 0]
    tce = np.zeros(K, np.float32)
    if K > 1:
        tce[1:] = ((c0[:-1, R_:] - c0[1:, : H - R_]) ** 2).mean(1).mean(1)
    acm = np.sqrt((c0[:, :R_] ** 2).mean((1, 2)))
    return dict(stac_multi=sm, stac_energy=en, instr_gap=gap, samp_var=var.astype(np.float64), tce=tce, acm=acm)


def one(args):
    camp, rec = args
    out = cache_path(rec)
    try:
        with np.load(camp / rec["file"], allow_pickle=False) as z:
            arr = {}
            for tag, key in (("n", "chunks"), ("e", "chunks_env")):
                for k, v in feats(np.asarray(z[key])).items():
                    arr[f"{k}_{tag}"] = v
            arr["init_obj_pos"] = np.asarray(z["obj_pos_f32"][0], np.float32)
            arr["objects"] = np.asarray(z["objects"]).astype(str)
            sa = np.asarray(z["sim_state_after_init"], np.float64)
            arr["init_state_md5"] = np.array(hashlib.md5(np.round(sa[1:], 8).tobytes()).hexdigest())
            arr["fixture_names"] = np.asarray(z["fixture_names"]).astype(str)
            arr["fixture_pos"] = np.asarray(z["fixture_pos"], np.float64)
            arr["n_calls"] = np.array(len(z["call_t"]))
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.name + ".tmp.npz")
        np.savez(tmp, **arr)
        os.replace(tmp, out)
        return rec["key"], None
    except Exception:
        return rec["key"], traceback.format_exc().strip().splitlines()[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    camp = C.CAMPAIGN
    recs, crashed = C.read_records(camp)
    def stale(r):
        p = cache_path(r)
        if not p.exists():
            return True
        with np.load(p) as z:
            return "stac_energy_e" not in z.files
    todo = [r for r in recs if stale(r)]
    t0 = time.time()
    print(f"[{time.strftime('%H:%M:%S')}] extra: {len(recs)} finished, {len(todo)} to process", flush=True)
    failed = []
    if todo:
        with Pool(max(1, min(a.workers, 3))) as pool:
            for i, (k, err) in enumerate(pool.imap_unordered(one, [(camp, r) for r in todo], chunksize=4)):
                if err:
                    failed.append(dict(key=k, error=err))
                if (i + 1) % 500 == 0:
                    print(f"  {i + 1}/{len(todo)} ({time.time() - t0:.0f}s)", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "failed.json").write_text(json.dumps(failed, indent=1))
    print(f"[{time.strftime('%H:%M:%S')}] extra done in {time.time() - t0:.0f}s; failed {len(failed)}", flush=True)


if __name__ == "__main__":
    main()
