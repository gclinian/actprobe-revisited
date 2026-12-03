"""[exp-R9S] Label-free per-call chunk statistics for the D19 variants (Q54), DEVELOPMENT episodes only.

The feature store (cache/e3/features) keeps per-dimension squared TCE but not the raw chunks; the range-normalised
disagreement of D19 needs |a_{k-1}[R+i, d] - a_k[i, d]| and the range of the current chunk prefix. This script reads the
executed chunk (row 0 of chunks_env, env action units, H = 50, D = 7) of every development episode through
src/method_own/valid.py, AFTER the store's lock guard has been set from cache/e3/protocol/lock.json and asked for the
uid (ST.episode raises for a locked uid; the uid list is the protocol's development list, so no locked file is opened).
No outcome is read (only chunks_env and call_t of the episode file).

Per episode (K = n_calls, R = 10 executed steps per call, overlap = steps R..H-1 of chunk k-1 against 0..H-R-1 of chunk k):
  mad  (K, 7)  mean over the 40 overlap steps of |a_{k-1}[R+i, d] - a_k[i, d]|           (row 0 = 0: no overlap)
  rng  (K, 7)  max - min of a_k[0..H-R-1, d] (the prefix of the current chunk that overlaps the previous one)
  tce  (K,)    STAC-Single's per-call error recomputed exactly as scripts/ownaudit_extra.feats (float32 MSE) -- check
  amin, amax (7,) per-dimension min / max of the executed chunk values (descriptive)

  source env.sh; export CUDA_VISIBLE_DEVICES=""; nice -n 15 python -B scripts/r9_chunkstats.py [--workers 6]
Output: scratch/r9/chunkstats.pkl ({uid: dict}) + scratch/r9/chunkstats_meta.json
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import argparse  # noqa: E402
import json  # noqa: E402
import pickle  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from multiprocessing import get_context  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
from method_own import protocol as PR  # noqa: E402
from method_own import store as ST  # noqa: E402
from method_own import valid as VD  # noqa: E402

OUT = RUN / "scratch/r9"
R_, H_ = 10, 50
G = {}


def stats(ch):
    c0 = np.asarray(ch[:, 0], np.float32)          # (K, 50, 7) executed chunk
    K, H, D = c0.shape
    assert H == H_ and D == 7, c0.shape
    mad = np.zeros((K, D))
    tce = np.zeros(K, np.float32)
    if K > 1:
        diff = c0[:-1, R_:].astype(np.float64) - c0[1:, :H - R_].astype(np.float64)
        mad[1:] = np.abs(diff).mean(1)
        tce[1:] = ((c0[:-1, R_:] - c0[1:, :H - R_]) ** 2).mean(1).mean(1)       # ownaudit_extra.feats, float32
    pre = c0[:, :H - R_].astype(np.float64)
    rng = pre.max(1) - pre.min(1)
    return dict(mad=mad, rng=rng, tce=tce.astype(np.float64), amin=c0.min((0, 1)).astype(np.float64),
                amax=c0.max((0, 1)).astype(np.float64))


def one(uid):
    ST._check(uid)                                   # guard (raises for a locked uid)
    assert uid not in G["locked"]
    rec = G["recs"][uid]
    with VD.load_episode(rec) as z:
        ch = np.asarray(z["chunks_env"])
        K = len(z["call_t"])
    assert ch.shape[0] == K
    return uid, stats(ch)


def init(locked):
    ST.set_lock(locked, name="seen_4+unseen_4 test (r9_chunkstats)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    t0 = time.time()
    lock, devd = PR.load(RUN / "cache/e3/protocol")
    locked = lock["locked_uids"]
    ST.set_lock(locked, name="seen_4+unseen_4 test (r9_chunkstats)")
    G["locked"] = set(locked)
    dev = [r["uid"] for r in devd["dev"]]
    assert not (set(dev) & G["locked"])
    recs = {}
    devset = set(dev)
    for c in (1, 2):
        for r in VD.records(c):
            if r["uid"] in devset:
                recs[r["uid"]] = r
    assert len(recs) == len(dev), (len(recs), len(dev))
    G["recs"] = recs
    out = {}
    with get_context("fork").Pool(min(a.workers, 6), initializer=init, initargs=(locked,)) as pool:
        for i, (uid, s) in enumerate(pool.imap_unordered(one, dev, chunksize=8)):
            out[uid] = s
            if (i + 1) % 500 == 0:
                print(f"{i + 1}/{len(dev)} ({time.time() - t0:.0f} s)", flush=True)
    # check against the feature store (guarded read): tce identical, per-dim squared TCE consistent
    mx_tce = 0.0
    for uid in dev:
        e = ST.episode(uid)
        mx_tce = max(mx_tce, float(np.max(np.abs(e["tce"] - out[uid]["tce"]))))
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "chunkstats.pkl", "wb") as fh:
        pickle.dump(out, fh)
    amin = np.min([s["amin"] for s in out.values()], 0)
    amax = np.max([s["amax"] for s in out.values()], 0)
    R = np.concatenate([s["rng"] for s in out.values()])
    meta = dict(date=time.strftime("%Y-%m-%d %H:%M:%S"), n=len(out), max_abs_tce_vs_store=mx_tce,
                lock_denied=ST.denied_count(), action_min=amin.tolist(), action_max=amax.tolist(),
                range_pcts={p: np.percentile(R, p, axis=0).tolist() for p in (1, 5, 25, 50, 95)},
                frac_range_zero=(R == 0).mean(0).tolist(), seconds=round(time.time() - t0, 1))
    (OUT / "chunkstats_meta.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps(meta, indent=1))
    assert ST.denied_count() == 0


if __name__ == "__main__":
    main()
