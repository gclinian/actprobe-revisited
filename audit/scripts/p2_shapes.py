"""[exp-P2F] Header-only scan of the pi0 / pi0.5 (and SmolVLA LIBERO-10) episode files of the valid inputs.

  source env.sh; CUDA_VISIBLE_DEVICES="" nice -n 15 python -B scripts/p2_shapes.py [--workers 4]

Per episode file: shape and dtype of every array from the .npy headers inside the npz (no array data read except
call_t, which is needed for the call spacing, and meta_json); checks against the record: n_calls == len(call_t) ==
ceil(T / replan), call_t spacing == replan, chunk tensors (K, rows, 50, 7), emb (K, rows_emb, 4, D), call_state (K, 8),
per-step arrays of length T; meta mode / replan / chunk_size / num_inference_steps / dtype / policy / row_layout.
No chunk value, no score, no outcome-dependent quantity is computed. GPU field of every record asserted '1'.
Output: scratch/p2/p2_shapes.json.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import zipfile
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "scratch/p2/p2_shapes.json"
ARR = ["call_t", "chunks", "chunks_env", "emb", "attn", "infer_ms", "call_state", "action", "eef", "eef_quat", "grip",
       "obj_pos", "obj_pos_f32", "touch", "cond", "env_done", "sim_state"]


def jl(p):
    return [json.loads(l) for l in open(p) if l.strip()]


def sources():
    out = []
    d = RUN / "data/pi05_nominal/campaign6_valid"
    out += [("pi05", d, r) for r in jl(d / "episodes.jsonl")]
    d = RUN / "data/pi0_nominal/campaign3b"
    out += [("pi0_orig_gpu1", d, r) for r in jl(d / "episodes.jsonl")
            if str(r.get("gpu")) == "1" and not r.get("error") and r.get("success") is not None]
    d = RUN / "data/pi0_nominal/campaign3b_gpu1"
    out += [("pi0_rerun_gpu1", d, r) for r in jl(d / "episodes.jsonl") if not r.get("error")]
    d = RUN / "data/smolvla_nominal/campaign1_valid"
    out += [("smolvla_L10", d, r) for r in jl(d / "episodes.jsonl") if r["bench"] == "libero_10"]
    for g, d, r in out:
        assert str(r.get("gpu")) == "1", (g, r["key"])
    return out


def header(zf, name):
    with zf.open(name + ".npy") as f:
        v = np.lib.format.read_magic(f)
        shape, fortran, dtype = (np.lib.format.read_array_header_1_0(f) if v == (1, 0)
                                 else np.lib.format.read_array_header_2_0(f))
    return tuple(shape), str(dtype)


def one(args):
    g, d, r = args
    p = d / r["file"]
    try:
        with zipfile.ZipFile(p) as zf:
            names = {n[:-4] for n in zf.namelist()}
            h = {k: header(zf, k) for k in ARR if k in names}
        with np.load(p, allow_pickle=False) as z:
            m = json.loads(str(z["meta_json"]))
            ct = np.asarray(z["call_t"])
        rep = int(m["replan"])
        K, T = int(r["n_calls"]), int(r["T"])
        chk = dict(
            n_calls_eq_len_call_t=len(ct) == K,
            n_calls_eq_ceil_T_over_replan=K == math.ceil(T / rep),
            call_t_spacing_eq_replan=bool(len(ct) < 2 or np.all(np.diff(ct) == rep)),
            call_t0=int(ct[0]) if len(ct) else None,
            chunks_K=h["chunks"][0][0] == K, chunks_env_eq_chunks_shape=h["chunks_env"][0] == h["chunks"][0],
            steps_len_T=all(h[k][0][0] == T for k in ("action", "eef", "grip", "cond") if k in h),
            emb_K=h["emb"][0][0] == K, call_state_K8=h["call_state"][0] == (K, 8))
        sig = dict(
            chunks=f"(K,{','.join(map(str, h['chunks'][0][1:]))}) {h['chunks'][1]}",
            chunks_env=f"(K,{','.join(map(str, h['chunks_env'][0][1:]))}) {h['chunks_env'][1]}",
            emb=f"(K,{','.join(map(str, h['emb'][0][1:]))}) {h['emb'][1]}",
            call_state=f"(K,{h['call_state'][0][1]}) {h['call_state'][1]}",
            action=f"(T,{h['action'][0][1]}) {h['action'][1]}",
            attn=f"(K,{','.join(map(str, h['attn'][0][1:]))}) {h['attn'][1]}" if "attn" in h else "absent",
            mode=m.get("mode", "full(6-row)"), replan=rep, chunk_size=m.get("chunk_size"),
            nfe=m.get("num_inference_steps"), dtype=m.get("dtype"), policy=m.get("policy"),
            rows=len(m.get("row_layout", [])), sw_id=r.get("sw_id"), camera=m.get("camera"))
        return g, sig, chk, None
    except Exception as e:  # noqa: BLE001
        return g, None, None, f"{r['key']}: {type(e).__name__} {e}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    src = sources()
    agg = {}
    with Pool(min(4, a.workers)) as pool:
        for g, sig, chk, err in pool.imap_unordered(one, src, chunksize=16):
            A = agg.setdefault(g, dict(n=0, errors=[], sig=Counter(), checks=Counter(), call_t0=Counter()))
            A["n"] += 1
            if err:
                A["errors"].append(err)
                continue
            A["sig"][json.dumps(sig, sort_keys=True)] += 1
            for k, v in chk.items():
                if k == "call_t0":
                    A["call_t0"][str(v)] += 1
                elif v:
                    A["checks"][k] += 1
    res = {}
    for g, A in agg.items():
        res[g] = dict(n=A["n"], errors=A["errors"][:10], n_errors=len(A["errors"]),
                      signatures=[dict(json.loads(s), count=c) for s, c in A["sig"].most_common()],
                      checks_passed={k: f"{v}/{A['n']}" for k, v in sorted(A["checks"].items())},
                      call_t0=dict(A["call_t0"]))
        print(f"== {g}: {A['n']} files, {len(A['errors'])} errors")
        for s in res[g]["signatures"]:
            print("   ", s)
        print("    checks:", res[g]["checks_passed"], "call_t0:", res[g]["call_t0"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
