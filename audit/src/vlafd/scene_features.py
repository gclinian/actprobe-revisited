"""Scene features for retrieval: pi0.5's own SigLIP vision tower (+ projector) on the 224x224 first frame,
patch grid 16x16 average-pooled to 4x4, each cell L2-normalized. Scene distance = 1 - mean cell cosine.
Usage: python -m vlafd.scene_features --frames data/first_frames224.npz --out data/scene_feats.npz
"""
from __future__ import annotations

import argparse

import numpy as np
import torch
import torch.nn.functional as F


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--grid", type=int, default=4)
    args = ap.parse_args()
    from lerobot.configs.policies import PreTrainedConfig
    from lerobot.policies.pi05.modeling_pi05 import PI05Policy

    from vlafd.policy import CKPT

    cfg = PreTrainedConfig.from_pretrained(str(CKPT))
    cfg.compile_model = False
    cfg.gradient_checkpointing = False
    cfg.device = args.device
    pol = PI05Policy.from_pretrained(str(CKPT), config=cfg).eval().to(args.device)
    pwe = pol.model.paligemma_with_expert
    fr = dict(np.load(args.frames))
    keys = sorted(fr)
    feats = {}
    with torch.no_grad():
        for i in range(0, len(keys), 16):
            kb = keys[i:i + 16]
            x = torch.from_numpy(np.stack([fr[k] for k in kb])).permute(0, 3, 1, 2).float().div(255.0)
            x = (x * 2 - 1).to(args.device)
            e = pwe.embed_image(x).float()  # (B, 256, D)
            B, N, D = e.shape
            s = int(N ** 0.5)
            g = e.view(B, s, s, D).permute(0, 3, 1, 2)
            g = F.adaptive_avg_pool2d(g, args.grid).permute(0, 2, 3, 1).reshape(B, args.grid * args.grid, D)
            g = F.normalize(g, dim=-1)
            for k, v in zip(kb, g.cpu().numpy().astype(np.float16)):
                feats[k] = v
            if i % 320 == 0:
                print("embedded", i + len(kb), "/", len(keys), flush=True)
    np.savez_compressed(args.out, **feats)
    print("SCENE_FEATS_DONE", len(feats))


if __name__ == "__main__":
    main()
