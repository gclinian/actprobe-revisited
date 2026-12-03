"""[exp-E2] Saved per-call scores of the round-4 SAFE trainings (SAFE's train.py on CPU; read-only).

BASELINES: name -> directory under results/safe_own with scores_seed{s}.npz ({split}_idx, {split}_len, {split}_scores).
  safe_lstm  : SAFE-LSTM, centre of SAFE's sweep (lr 3e-4, lambda_reg 1e-2), `encoded` mean-pooled (round-4 row 92.7/83.7)
  safe_mlp   : SAFE-MLP selected by SAFE's rule (pre_logits, last token, lr 1e-4, lambda 1e-2) (90.1 / 80.2)
  mahala     : Mahalanobis (SAFE's embed model) selected by SAFE's rule (pre_logits mean, no cumsum) (93.6 / 83.9)
"""
from pathlib import Path

import numpy as np

from . import data as D

RES = D.RUN / "results/safe_own"
BASELINES = {
    "safe_lstm": RES / "train/lstm_encoded_mean",
    "safe_mlp": RES / "sweep_mlp/indep_pre_logits_1.0_lr1e-4_reg1e-2",
    "mahala": RES / "sweep_mahala/embed-mahala_pre_logits_mean_cumsumfalse",
}
# SAFE training arguments that reproduce each baseline with scripts/safeown_safe_train.py (round-4 logs.json args)
TRAIN_ARGS = {
    "safe_lstm": ["--feat", "encoded", "--pool", "mean", "--model", "lstm", "--lr", "3e-4", "--lambda_reg", "1e-2"],
    "safe_mlp": ["--feat", "pre_logits", "--pool", "1.0", "--model", "indep", "--lr", "1e-4", "--lambda_reg", "1e-2"],
    "mahala": ["--feat", "pre_logits", "--pool", "mean", "--model", "embed", "--lr", "1e-3", "--lambda_reg", "1.0",
               "--distance", "mahala", "--cumsum", "false"],
}


def load_scores(path, seed):
    """{split: {idx: per-call float32 scores}} from one scores_seed{s}.npz; asserts lengths."""
    z = np.load(Path(path) / f"scores_seed{seed}.npz")
    E = D.episodes()
    out = {}
    for sp in ["train", "val_seen", "val_unseen"]:
        if f"{sp}_idx" not in z.files:
            continue
        idx, L, flat = z[f"{sp}_idx"], z[f"{sp}_len"], z[f"{sp}_scores"]
        off = np.concatenate([[0], np.cumsum(L)])
        d = {}
        for j, i in enumerate(idx):
            s = flat[off[j]:off[j + 1]]
            assert len(s) == E[int(i)]["length"]
            d[int(i)] = s
        out[sp] = d
    return out
