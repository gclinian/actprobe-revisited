"""DecodedDefault gate inputs: for every logged episode, re-create the first policy observation (same init state and
settle steps as the rollout) and evaluate the policy on [requested, "", all 40 LIBERO training instructions] with one
shared noise sample per repetition.

v2 format (round 2): <out>.npz   key -> raw normalized chunks (n_noise, 42, 50, 7) float16, or (42, 50, 7) if n_noise=1;
                     <out>_dist.npz key -> (n_noise, 2, 42) float32 derived distances, [:, 0] = d(row, empty row),
                                       [:, 1] = d(row, requested row) (chunk_dist on the float32 chunks);
                     <out>_instructions.json = the 42 row strings [requested placeholder "<REQUESTED>", "", 40 sorted
                                       training instructions], written at the START of the run.
Rows: 0 = requested, 1 = "", 2.. = training_instructions() (sorted). Incremental and resumable (keys already in <out>.npz
are skipped). v1 (d to empty only, (n_noise, 41)) is in scratch/decode_default_v1_backup.py.

The gate built from this needs only the policy and its fine-tuning instruction list (no scene bank, no retrieval).
Usage: python -m vlafd.decode_default --policy pi05 --data data/main --out data/decode2_pi05.npz [--n_noise 1] [--limit N]
"""
from __future__ import annotations

import argparse
import json
import os
import time
import zlib
from pathlib import Path

import numpy as np
import torch

from vlafd import specs as S
from vlafd.features import chunk_dist
from vlafd.rollout import DUMMY, FLIP, quat2axisangle, write_libero_config

TRAIN_SUITES = ["libero_spatial", "libero_object", "libero_goal", "libero_10"]


def training_instructions() -> list[str]:
    out = []
    for suite in TRAIN_SUITES:
        for f in sorted(os.listdir(S.BDDL_ROOT / suite)):
            if f.endswith(".bddl"):
                out.append(S.lang_from_fname(f))
    return sorted(set(out))


def all_specs():
    return S.all_specs_by_task()  # cf, nominal, para, para2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--policy", required=True, choices=["pi05", "pi0", "smolvla"])
    ap.add_argument("--data", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n_noise", type=int, default=1)
    ap.add_argument("--limit", type=int, default=None, help="decode at most N episodes (smoke tests)")
    args = ap.parse_args()
    write_libero_config()
    from libero.libero.envs import OffScreenRenderEnv

    if args.policy == "pi05":
        from vlafd.policy import Pi05Scorer as Scorer
    elif args.policy == "pi0":
        from vlafd.policy_pi0 import Pi0Scorer as Scorer
    else:
        from vlafd.policy_smolvla import SmolVLAScorer as Scorer
    train = training_instructions()
    assert len(train) == 40, len(train)
    out = Path(args.out)
    out_dist = Path(str(out).replace(".npz", "_dist.npz"))
    json.dump(["<REQUESTED>", ""] + train, open(str(out).replace(".npz", "_instructions.json"), "w"), indent=0)
    have = dict(np.load(out)) if out.exists() else {}
    have_d = dict(np.load(out_dist)) if out_dist.exists() else {}
    have = {k: v for k, v in have.items() if k in have_d}  # resumable: only keys with both files written
    todo = {}
    for d in args.data:
        for p in sorted(Path(d).glob("*/episodes.jsonl")):
            for line in open(p):
                r = json.loads(line)
                if r.get("error") or r["key"] in have:
                    continue
                if args.limit is not None and sum(len(v) for v in todo.values()) >= args.limit:
                    break
                todo.setdefault((r["task"], r["seed"]), []).append(r)
    print("episodes to decode:", sum(len(v) for v in todo.values()), flush=True)
    specs = all_specs()
    scorer = Scorer(n_alt_max=len(train), n_samples=0, record_attn=False)
    n, t0 = 0, time.time()
    for gi, ((task, seed), recs) in enumerate(sorted(todo.items())):
        sp = specs[task]
        env = OffScreenRenderEnv(bddl_file_name=str(S.BDDL_ROOT / sp["bddl"]), camera_heights=256, camera_widths=256)
        env.seed(seed)
        init = torch.load(S.INIT_ROOT / sp["init_file"], weights_only=False)
        for r in recs:
            env.reset()
            obs = env.set_init_state(init[r["init"] % len(init)])
            for _ in range(10):
                obs, *_ = env.step(DUMMY)
            if FLIP:
                img = np.ascontiguousarray(obs["agentview_image"][::-1, ::-1])
                wrist = np.ascontiguousarray(obs["robot0_eye_in_hand_image"][::-1, ::-1])
            else:
                img, wrist = obs["agentview_image"], obs["robot0_eye_in_hand_image"]
            state = np.concatenate([obs["robot0_eef_pos"], quat2axisangle(obs["robot0_eef_quat"]), obs["robot0_gripper_qpos"]])
            req = r["candidates"][0]["instruction"]
            nr = 2 + len(train)
            CH = np.zeros((args.n_noise, nr, 50, 7), np.float16)
            D = np.zeros((args.n_noise, 2, nr), np.float32)
            for j in range(args.n_noise):
                # same seed formula as v1 (rep j=0 uses the same noise as v1's first repetition)
                gen = torch.Generator().manual_seed(zlib.crc32(f"decode|{j}|{r['key']}".encode()) % (2**31))
                o = scorer(img, wrist, state, req, train, gen)
                assert list(o["tasks"][:nr]) == [req, ""] + train
                C = o["chunks"][:nr, :50, :7].astype(np.float32)  # rows: req, "", train...
                CH[j] = C.astype(np.float16)
                D[j, 0] = chunk_dist(C, C[1][None])
                D[j, 1] = chunk_dist(C, C[0][None])
            have[r["key"]] = CH[0] if args.n_noise == 1 else CH
            have_d[r["key"]] = D
            n += 1
        env.close()
        if gi % 10 == 9:
            save(out, have, out_dist, have_d)
            print(f"[{time.strftime('%H:%M:%S')}] decoded {n} ({(time.time()-t0)/max(n,1):.2f} s/ep)", flush=True)
    save(out, have, out_dist, have_d)
    print(f"[{time.strftime('%H:%M:%S')}] decoded {n} ({(time.time()-t0)/max(n,1):.2f} s/ep)", flush=True)
    print("DECODE_DONE", len(have), flush=True)


def save(out, have, out_dist, have_d):
    """Write to temporary files and rename, so an interrupted save never corrupts the resumable outputs.
    The distance file is written first; on resume only keys present in both files count as done."""
    for p, d in ((out_dist, have_d), (out, have)):
        tmp = p.with_name(p.stem + ".tmp.npz")
        np.savez_compressed(tmp, **d)
        os.replace(tmp, p)


if __name__ == "__main__":
    main()
