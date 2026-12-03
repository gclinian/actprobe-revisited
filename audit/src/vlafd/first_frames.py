"""Re-render the first policy observation (after the 10 settle steps) of every logged episode, CPU/EGL only.
Saves a 64x64 agentview thumbnail per episode key -> data/first_frames.npz (used for scene retrieval).

Usage: python -m vlafd.first_frames --data data/main data/smolvla --out data/first_frames.npz
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import torch

from vlafd import specs as S
from vlafd.rollout import DUMMY, write_libero_config


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--size", type=int, default=64)
    args = ap.parse_args()
    write_libero_config()
    from libero.libero.envs import OffScreenRenderEnv
    import cv2

    out = Path(args.out)
    have = dict(np.load(out)) if out.exists() else {}
    todo = {}
    for d in args.data:
        for p in Path(d).glob("*/episodes.jsonl"):
            for line in open(p):
                r = json.loads(line)
                if r.get("error") or r["key"] in have:
                    continue
                todo.setdefault((r["task"], r["seed"]), []).append(r)
    # map task -> spec (bddl, init file)
    allspecs = S.all_specs_by_task()  # cf, nominal, para, para2
    n = 0
    for (_, seed), recs in todo.items():
        sp = allspecs[recs[0]["task"]]
        env = OffScreenRenderEnv(bddl_file_name=str(S.BDDL_ROOT / sp["bddl"]), camera_heights=256, camera_widths=256)
        env.seed(seed)
        init = torch.load(S.INIT_ROOT / sp["init_file"], weights_only=False)
        for r in recs:
            env.reset()
            obs = env.set_init_state(init[r["init"] % len(init)])
            for _ in range(10):
                obs, *_ = env.step(DUMMY)
            img = np.ascontiguousarray(obs["agentview_image"][::-1, ::-1])
            have[r["key"]] = cv2.resize(img, (args.size, args.size), interpolation=cv2.INTER_AREA)
            n += 1
        env.close()
        ng = getattr(main, "_ng", 0) + 1
        main._ng = ng
        if ng % 25 == 0:
            np.savez_compressed(out, **have)
            print("rendered", n, flush=True)
    np.savez_compressed(out, **have)
    print("FIRST_FRAMES_DONE", len(have))


if __name__ == "__main__":
    main()
