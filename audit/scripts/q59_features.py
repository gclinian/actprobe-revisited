"""[exp-P2F] Q59: per-call features of the pi0 valid rollouts -> cache/q59/pi0 (read by src/method_own/q59_store.py).

  source env.sh; CUDA_VISIBLE_DEVICES="" nice -n 15 python -B scripts/q59_features.py [--workers 4]

Input: data/pi0_nominal/campaign3b_valid through src/method_own/q59_valid.py (gpu == '1' per record, symlink targets,
file meta: pi0 / lean / replan 5 / chunk 50 checked).
Per policy call k (K = n_calls <= 100; call k at env step 5 k executes chunks_env[k, 0, 0:5]):
  scripts/rep_features.chunk_scores(chunks_env, r = 5, row_layout = the file's row_layout) (unchanged; lean branch):
    tce_k = mean over the 45 x 7 overlap of (C_{k-1}[0, 5:50] - C_k[0, 0:45])^2 (0 at k = 0)  -> STAC-Single = cumsum
    acm_k = sqrt(mean(C_k[0, 0:5]^2))  (RMS of the executed actions, env units)            -> ActProbe input 1
    instr_gap_k (stored, not used)
  ActProbe's per-call input is raw = [acm, tce] (the own-audit column order action_norm, chunk_mse); the z-scoring is
  done by the official training core on the training part (splits.fit_norm), the call index / 100 is added there.
Checks: call_t = 0, 5, 10, ...; K == record n_calls == ceil(T / 5); failures have K == 100 (the step limit 500);
executed actions == chunks_env[k, 0, :5] (float16 rounding, <= 1e-3).
Output: cache/q59/pi0/features/<stem>.npz (tce, acm, instr_gap, meta_json with the outcome), index.json (no outcome).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
import traceback
from multiprocessing import Pool
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
from rep_features import chunk_scores  # noqa: E402
from method_own import q59_valid as V  # noqa: E402

OUT = RUN / "cache/q59/pi0"
R_ = 5
LIMIT = 100


def stem(rec):
    return Path(rec["file"]).name[:-4]


def one(rec):
    try:
        z, m = V.load_episode(rec)
        with z:
            ch = np.asarray(z["chunks_env"])
            ct = np.asarray(z["call_t"])
            act = np.asarray(z["action"], np.float32)
        K, T = len(ct), len(act)
        assert K == int(rec["n_calls"]) == math.ceil(int(rec["T"]) / R_) and T == int(rec["T"]), rec["key"]
        assert np.array_equal(ct, np.arange(K) * R_), rec["key"]
        assert ch.shape == (K, 2, 50, 7), ch.shape
        ex = np.concatenate([ch[k, 0, :min(R_, T - R_ * k)].astype(np.float32) for k in range(K)])
        assert float(np.abs(ex - act).max()) <= 1e-3, rec["key"]
        label = int(not bool(rec["success"]))
        assert K <= LIMIT and (label == 0 or K == LIMIT), (rec["key"], K, label)
        f = chunk_scores(ch, R_, m["row_layout"])
        meta = dict(uid=rec["uid"], suite="libero_10", task=rec["task"], task_idx=int(rec["task_id"]), seed=int(rec["seed"]),
                    init=int(rec["init"]), label=label, n_calls=K, T=T, limit_calls=LIMIT, instruction=m["instruction"],
                    gpu=str(rec["gpu"]), sw_id=rec.get("sw_id"))
        out = OUT / "features" / (stem(rec) + ".npz")
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.name + ".tmp.npz")
        np.savez(tmp, meta_json=np.array(json.dumps(meta)), tce=np.asarray(f["tce"], np.float64),
                 acm=np.asarray(f["acm"], np.float64), instr_gap=np.asarray(f["instr_gap"], np.float64))
        os.replace(tmp, out)
        return rec["uid"], None
    except Exception:
        return rec["uid"], traceback.format_exc()[-1200:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    t0 = time.time()
    recs = V.records()
    for r in recs:
        V.episode_path(r)
    errs = []
    with Pool(max(1, min(4, a.workers))) as pool:
        for uid, err in pool.imap_unordered(one, recs, chunksize=8):
            if err:
                errs.append((uid, err))
    idx = [dict(uid=r["uid"], stem=stem(r), suite="libero_10", task=r["task"], seed=int(r["seed"]), init=int(r["init"]))
           for r in recs]
    info = dict(built=time.strftime("%Y-%m-%d %H:%M:%S"), n=len(idx), errors=len(errs), valid_set=V.valid_info()["built"],
                feasibility_records_check=V.check_against_feasibility())
    (OUT / "index.json").write_text(json.dumps(dict(info=info, episodes=idx)) + "\n")
    for uid, e in errs[:5]:
        print("ERROR", uid, e)
    print(f"features: {len(idx)} episodes, {len(errs)} errors, {time.time() - t0:.0f}s; {info['feasibility_records_check']}")
    assert not errs


if __name__ == "__main__":
    main()
