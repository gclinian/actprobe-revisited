"""Per-call detector features of one campaign episode (F1).

Definitions (r = replan = 10 executed steps per call, H = 50 chunk horizon, chunk C_k = row 0 = executed):
  tce_k        = mean over the (H-r) x 7 overlap of (C_{k-1}[r:] - C_k[:H-r])^2, 0 at k = 0
                 (= ActProbe extract_features.compute_chunk_mse with replan_steps = r)
  acm_exec_k   = sqrt(mean(C_k[:r]^2))          (= ActProbe compute_action_norm)
  acm_chunk_k  = ||C_k||_2 over all H x 7 entries
  tce_dim_k    = per-dimension tce (7)          exec_mean_k = mean of C_k[:r] per dimension (7)
  disp_exec_k / disp_chunk_k = mean over time and dims of the variance (ddof 0) across the 5 requested-instruction
                 rows (0, 2, 3, 4, 5), first r steps / whole chunk
  contrast_exec_k / contrast_chunk_k = sqrt(mean((row0 - row1)^2)) (row 1 = empty instruction), first r / whole
Every action feature exists for the normalised chunks (`_n`, policy output space, field `chunks`) and the real
action units (`_e`, field `chunks_env`, after the policy post-processor = what is sent to env.step).
Embedding `emb_req` = (3, 960) pooled prefix vectors of row 0: [agent-view image tokens, wrist image tokens,
language tokens]; the stored 4th vector is checked to be identical to the 3rd (it is a duplicate in policy_smolvla).
"""
from __future__ import annotations

import json

import numpy as np

from apdata.common import HORIZON, REPLAN

SAMPLE_ROWS = [0, 2, 3, 4, 5]
SCALAR_FEATS = ["tce", "acm_exec", "acm_chunk", "disp_exec", "disp_chunk", "contrast_exec", "contrast_chunk"]
VEC_FEATS = ["tce_dim", "exec_mean"]


def chunk_features(C: np.ndarray, r: int = REPLAN) -> dict:
    """C: (K, 6, H, 7) float32 chunks of one episode (one action space). Returns per-call arrays."""
    K, B, H, D = C.shape
    assert B == 6 and D == 7, C.shape
    c0 = C[:, 0]
    out = {}
    tce_dim = np.zeros((K, D), np.float32)
    if K > 1:
        tce_dim[1:] = ((c0[:-1, r:] - c0[1:, : H - r]) ** 2).mean(1)
    out["tce_dim"] = tce_dim
    out["tce"] = tce_dim.mean(1)
    out["acm_exec"] = np.sqrt((c0[:, :r] ** 2).mean((1, 2)))
    out["acm_chunk"] = np.sqrt((c0 ** 2).sum((1, 2)))
    out["exec_mean"] = c0[:, :r].mean(1)
    S = C[:, SAMPLE_ROWS]
    var = S.var(1)  # (K, H, D)
    out["disp_exec"] = var[:, :r].mean((1, 2))
    out["disp_chunk"] = var.mean((1, 2))
    d = C[:, 0] - C[:, 1]
    out["contrast_exec"] = np.sqrt((d[:, :r] ** 2).mean((1, 2)))
    out["contrast_chunk"] = np.sqrt((d ** 2).mean((1, 2)))
    return {k: v.astype(np.float32) for k, v in out.items()}


def episode_features(z) -> tuple[dict, dict]:
    """z: opened campaign npz. Returns (per-call arrays, per-step arrays, checks)."""
    ct = np.asarray(z["call_t"])
    if len(ct) > 1:
        assert np.all(np.diff(ct) == REPLAN), "call_t not every replan steps"
    calls = {"call_t": ct.astype(np.int16), "call_state": np.asarray(z["call_state"], np.float32)}
    for tag, key in (("n", "chunks"), ("e", "chunks_env")):
        C = np.asarray(z[key], np.float32)
        assert C.shape[2] == HORIZON
        for k, v in chunk_features(C).items():
            calls[f"{k}_{tag}"] = v
    emb = np.asarray(z["emb"])  # (K, 2, 4, 960) float16
    dup = float(np.abs(emb[:, 0, 3].astype(np.float32) - emb[:, 0, 2].astype(np.float32)).max())
    calls["emb_req"] = emb[:, 0, :3].astype(np.float16)
    steps = {
        "eef": np.asarray(z["eef"], np.float32),
        "grip": np.asarray(z["grip"], np.float16),
        "action": np.asarray(z["action"], np.float16),
        "obj_pos": np.asarray(z["obj_pos_f32"], np.float16),
        "touch": np.asarray(z["touch"], bool),
        "touch_l": np.asarray(z["touch_l"], bool),
        "touch_r": np.asarray(z["touch_r"], bool),
        "cond": np.asarray(z["cond"][:, 0], bool),
    }
    checks = dict(emb_dup_maxdiff=dup,
                  emb_dup_maxdiff_row1=float(np.abs(emb[:, 1, 3].astype(np.float32) - emb[:, 1, 2].astype(np.float32)).max()),
                  obj_nan=bool(np.isnan(steps["obj_pos"].astype(np.float32)).any()))
    return calls, steps, checks


def episode_meta(rec: dict, z) -> dict:
    m = json.loads(str(z["meta_json"]))
    return dict(key=rec["key"], bench=rec["bench"], task=rec["task"], task_id=int(rec["task_id"]),
                instruction=m["instruction"], goal=m["goal"], seed=int(rec["seed"]), init=int(rec["init"]),
                success=bool(rec["success"]), T=int(rec["T"]), n_calls=int(rec["n_calls"]), max_steps=int(m["max_steps"]),
                objects=[str(o) for o in z["objects"]], file=rec["file"], sw_id=rec.get("sw_id"))
