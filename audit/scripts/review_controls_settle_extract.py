"""[exp-V3] C4 step 1: per-object simulator positions around the 10 settle steps (LIBERO-10, SmolVLA).

  CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 nice -n 10 python -B scripts/review_controls_settle_extract.py [--workers 3]

Read-only inputs: data/smolvla_nominal/campaign4 (delta = 0 episodes, `perturb_um` = 0) and
data/smolvla_nominal/campaign1 (LIBERO-10 noise-seed-0 episodes of the same 500 scenes), and LIBERO's own init-state
files third_party/VLA-CF/libero/libero/init_files/libero_10/*.pruned_init (md5-identical to the installed package copy).
Output: scratch/v3/settle_extract.npz (one row per (source, task, init, object)).

Positions are the free-joint qpos (x, y, z) of every movable object (campaign-4 `perturb_qpos_adr`; for campaign 1 the
address of the same scene's campaign-4 file, with the model's body list asserted equal). Simulator states used
(sim_state layout [time, qpos, qvel]):
  init_file  = the LIBERO init-state file row of the scene (torch.load of the .pruned_init, row = init)
  c4_state_in= campaign-4 `sim_state_init_file` (the state handed to set_init_state before displacement; delta 0 here)
  after_init = `sim_state_after_init` (right after LIBERO set_init_state, before any env step)
  first_obs  = `sim_state_settled` (after the 10 settle steps = state of the first policy observation)
  step[t]    = `sim_state[t]` (float32), recorded after env.step(action[t]), t = 0..T-1; t = 0 is env step 11 counted
               from set_init_state (settle steps = env steps 1..10).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
C4 = RUN / "data/smolvla_nominal/campaign4"
C1 = RUN / "data/smolvla_nominal/campaign1"
INIT_ROOT = RUN / "third_party/VLA-CF/libero/libero/init_files"
OUT = RUN / "scratch/v3/settle_extract.npz"
NSTEP = 100  # policy steps kept


def jl(p):
    return [json.loads(x) for x in open(p) if x.strip()]


def one(args):
    src, rec, adr, names, body_names = args
    base = C4 if src == "c4" else C1
    with np.load(base / rec["file"], allow_pickle=False) as z:
        objs = [str(x) for x in z["objects"]]
        assert objs == names, (rec["key"], objs, names)
        assert [str(x) for x in z["body_names"]] == body_names, rec["key"]
        S = np.asarray(z["sim_state"], np.float64)
        ai = np.asarray(z["sim_state_after_init"], np.float64)
        fo = np.asarray(z["sim_state_settled"], np.float64)
        touch = np.asarray(z["touch"], bool)
        st_in = np.asarray(z["sim_state_init_file"], np.float64) if "sim_state_init_file" in z.files else None
        img = z["first_img_agentview"] if "first_img_agentview" in z.files else None
    T = len(S)
    out = []
    for i, a in enumerate(adr):
        sl = slice(1 + a, 4 + a)
        steps = np.full((NSTEP, 3), np.nan)
        n = min(T, NSTEP)
        steps[:n] = S[:n, sl]
        tch = np.zeros(NSTEP, bool)
        tch[:n] = touch[:n, i]
        out.append(dict(after_init=ai[sl], first_obs=fo[sl], steps=steps, touch=tch, T=T,
                        state_in=None if st_in is None else st_in[sl]))
    return src, rec["task"], int(rec["init"]), out, (img is not None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    import torch  # only to read LIBERO's .pruned_init files (pickled numpy arrays)
    c4 = [r for r in jl(C4 / "episodes.jsonl") if r.get("perturb_um") == 0 and not r.get("error")]
    c4 = list({r["key"]: r for r in c4}.values())
    assert len(c4) == 500, len(c4)
    c1 = {(r["task"], int(r["init"])): r for r in jl(C1 / "episodes.jsonl")
          if r["bench"] == "libero_10" and int(r["seed"]) == 0 and not r.get("error")}
    assert len(c1) == 500
    # addresses / names / body list per scene from the campaign-4 file
    meta = {}
    for r in c4:
        with np.load(C4 / r["file"], allow_pickle=False) as z:
            meta[(r["task"], int(r["init"]))] = ([int(x) for x in z["perturb_qpos_adr"]],
                                                 [str(x) for x in z["perturb_obj_names"]],
                                                 [str(x) for x in z["body_names"]],
                                                 json.loads(str(z["meta_json"]))["init_file"])
    jobs = [("c4", r, *meta[(r["task"], int(r["init"]))][:3]) for r in c4]
    jobs += [("c1", c1[k], *meta[k][:3]) for k in sorted(c1)]
    init_cache = {}
    rows = []
    with Pool(a.workers) as p:
        for src, task, init, out, _ in p.imap_unordered(one, jobs, chunksize=8):
            adr, names, _, initf = meta[(task, init)]
            if initf not in init_cache:
                init_cache[initf] = np.asarray(torch.load(INIT_ROOT / initf, weights_only=False), np.float64)
            fs = init_cache[initf][init]
            for i, o in enumerate(out):
                rows.append(dict(src=src, task=task, init=init, obj=names[i], obj_index=i, adr=adr[i],
                                 init_file=fs[1 + adr[i]:4 + adr[i]], **o))
    rows.sort(key=lambda r: (r["src"], r["task"], r["init"], r["obj_index"]))
    N = len(rows)
    arr = dict(src=np.array([r["src"] for r in rows]), task=np.array([r["task"] for r in rows]),
               init=np.array([r["init"] for r in rows]), obj=np.array([r["obj"] for r in rows]),
               obj_index=np.array([r["obj_index"] for r in rows]), adr=np.array([r["adr"] for r in rows]),
               T=np.array([r["T"] for r in rows]),
               init_file=np.stack([r["init_file"] for r in rows]),
               state_in=np.stack([r["state_in"] if r["state_in"] is not None else np.full(3, np.nan) for r in rows]),
               after_init=np.stack([r["after_init"] for r in rows]), first_obs=np.stack([r["first_obs"] for r in rows]),
               steps=np.stack([r["steps"] for r in rows]), touch=np.stack([r["touch"] for r in rows]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT, **arr)
    print(f"wrote {OUT}: {N} object rows ({sum(arr['src'] == 'c4')} c4, {sum(arr['src'] == 'c1')} c1)")


if __name__ == "__main__":
    sys.exit(main())
