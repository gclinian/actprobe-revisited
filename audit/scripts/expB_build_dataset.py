"""Exp B1: build per-call ActProbe features (TCE, ACM) from the sibling run's pi0.5 LIBERO/LIBERO-CF logs.

Reads (read-only) S/data/main/<job>/episodes.jsonl + npz. Run with PYTHONDONTWRITEBYTECODE=1.
Per call k, from row 0 (requested instruction, executed) normalized chunk C_k (50x7):
  tce[k]       = mean((C_{k-1}[r:] - C_k[:-r])**2), 0 at k=0   (repo compute_chunk_mse, r=5)
  acm_exec[k]  = sqrt(mean(C_k[:r]**2))                         (repo compute_action_norm, r=5)
  acm_chunk[k] = ||vec(C_k)||_2                                 (paper text: L2 norm of the whole chunk)
r is the replan interval; asserted equal to call_t[k+1]-call_t[k] (exceptions counted and reported).
Outputs: results/expB/dataset.npz (concatenated per-call arrays + offsets) and dataset.json (per-episode meta).
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_SIBLING_ROOT = _os.environ.get("ACTPROBE_SIBLING_ROOT", _os.path.join(_os.path.dirname(_AUDIT_ROOT), "vla-language-failure-detection"))  # [release] the earlier (sibling) run's directory
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from expB_sibling_features import label_episode  # noqa: E402  (verbatim copy of S/src/vlafd/features.py)

S = Path(_SIBLING_ROOT)
RUN = HERE.parent
OUT = RUN / "results/expB"
R = 5


def load_recs():
    recs = []
    for d in sorted((S / "data/main").iterdir()):
        f = d / "episodes.jsonl"
        if not f.exists():
            continue
        for line in open(f):
            r = json.loads(line)
            if r.get("error"):
                continue
            r["path"] = str(d / r["file"])
            r["job"] = d.name
            recs.append(r)
    n_raw = len(recs)
    uniq = list({r["key"]: r for r in recs}.values())  # same de-dup rule as S load_episodes (keep last)
    return uniq, n_raw


def process(rec):
    z = np.load(rec["path"], allow_pickle=False)
    lab = label_episode(rec, z)
    C = z["chunks"][:, 0].astype(np.float32)  # (K, 50, 7) row 0 = requested instruction (executed)
    ct = np.asarray(z["call_t"]).astype(int)
    K = C.shape[0]
    d = np.diff(ct)
    exceptions = [(int(k), int(d[k])) for k in range(len(d)) if d[k] != R]
    tce = np.zeros(K, np.float64)
    for k in range(1, K):
        tce[k] = np.mean((C[k - 1][R:] - C[k][:-R]) ** 2)
    acm_exec = np.sqrt(np.mean(C[:, :R] ** 2, axis=(1, 2)))
    acm_chunk = np.linalg.norm(C.reshape(K, -1), axis=1)
    T = int(len(z["cond"]))
    # executed-action check: row-0 chunks are normalized, `action` is unnormalized; record shapes only
    meta = dict(key=rec["key"], job=rec["job"], kind=rec["kind"], suite=rec["suite"], task=rec["task"],
                seed=int(rec["seed"]), init=int(rec["init"]), instruction=rec["candidates"][0]["instruction"],
                alt_instructions=[c["instruction"] for c in rec["candidates"][1:]],
                label=lab["label"], alt_goal=bool(lab["alt_goal"]), n_calls=int(K), T=T, T_rec=int(rec["T"]),
                n_calls_rec=int(rec["n_calls"]), end_reason=rec["end_reason"], outcome_step=rec["outcome_step"],
                t_wrong_touch=lab["t_wrong_touch"], t_wrong_engage=lab["t_wrong_engage"],
                t_req_touch=lab["t_req_touch"], first_engaged=lab["first_engaged"], ground=lab["ground"],
                row_tasks=[str(x) for x in z["tasks"]], n_shared=int(z["n_shared"]),
                last_call_exec_steps=int(T - ct[-1]), replan_exceptions=exceptions, chunk_shape=list(z["chunks"].shape))
    return meta, dict(tce=tce, acm_exec=acm_exec, acm_chunk=acm_chunk, call_t=ct)


def main():
    recs, n_raw = load_recs()
    recs.sort(key=lambda r: r["key"])
    with Pool(4) as p:
        res = p.map(process, recs, chunksize=8)
    metas = [m for m, _ in res]
    arrs = [a for _, a in res]
    off = np.concatenate([[0], np.cumsum([m["n_calls"] for m in metas])]).astype(np.int64)
    out = {k: np.concatenate([a[k] for a in arrs]) for k in ["tce", "acm_exec", "acm_chunk", "call_t"]}
    np.savez_compressed(OUT / "dataset.npz", offsets=off, keys=np.array([m["key"] for m in metas]), **out)
    info = dict(n_records_raw=n_raw, n_episodes=len(metas), replan=R,
                note="per-call arrays in dataset.npz: episode i = arrays[offsets[i]:offsets[i+1]]; order = episodes list",
                episodes=metas)
    (OUT / "dataset.json").write_text(json.dumps(info, indent=1))
    print("episodes", len(metas), "raw records", n_raw, "calls", int(off[-1]))


if __name__ == "__main__":
    main()
