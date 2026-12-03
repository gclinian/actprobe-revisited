"""[exp-lw] Check Light-WAM harness records and compute ActProbe's two features with the OFFICIAL functions.

  python -m wm_lw.check_records DIR [--compare DIR2 ...] [--scene_ref DIR_REF] [--json OUT]

Per episode (all recorded calls, s = n_action_steps = 10):
  * shapes: chunk_env / chunk_unnorm / chunk_raw (K, 32, 7); call_t == 10 k; call_executed all true;
  * executed actions == the first call_exec_steps rows of each recorded env-space chunk (max |diff|, must be 0);
  * TCE = compute_chunk_mse(prev, cur, 10) and ACM = compute_action_norm(cur, 10) from the official extractor
    benchmarks/pi0_libero/scripts/collect/extract_features.py, in env7 (chunk_env), env6 (chunk_env[..., :6]) and
    norm7 (chunk_raw, the model's normalised output) spaces; gripper share of TCE_env7; gripper sign flips in overlaps.
--compare: key-by-key identity of scene (sim_state / body_pos md5), executed actions and chunks.
--scene_ref: body_pos / sim_state of the same keys in another harness dir (e.g. data/c3_smoke_A_nas16).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import types
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "official_extract_features", REPO / "benchmarks/pi0_libero/scripts/collect/extract_features.py")
_off = importlib.util.module_from_spec(_spec)
try:
    _spec.loader.exec_module(_off)
except ModuleNotFoundError:  # the official file imports tqdm at top level
    sys.modules["tqdm"] = types.SimpleNamespace(tqdm=lambda x, **k: x)
    _spec.loader.exec_module(_off)
compute_chunk_mse, compute_action_norm = _off.compute_chunk_mse, _off.compute_action_norm


def npz_of(d: Path, key: str) -> Path:
    return d / "episodes" / (key.replace("/", "__").replace("|", "__") + ".npz")


def records(d: Path) -> dict:
    out = {}
    for line in open(d / "episodes.jsonl"):
        if line.strip():
            r = json.loads(line)
            out[r["key"]] = r
    return out


def features(chunks: np.ndarray, s: int) -> tuple[list, list]:
    tce, acm, prev = [], [], None
    for c in chunks:
        tce.append(compute_chunk_mse(prev, c, s))
        acm.append(compute_action_norm(c, s))
        prev = c
    return tce, acm


def check_episode(d: Path, r: dict) -> dict:
    z = np.load(npz_of(d, r["key"]))
    s, H = int(r["n_action_steps"]), int(r["chunk_size"])
    env, un, raw = z["chunk_env"], z["chunk_unnorm"], z["chunk_raw"]
    K = env.shape[0]
    call_t, ex, steps, act = z["call_t"], z["call_executed"], z["call_exec_steps"], z["action"]
    assert env.shape == un.shape == raw.shape == (K, H, 7), (env.shape, un.shape, raw.shape)
    assert K == int(r["n_calls"]) and np.array_equal(call_t, np.arange(K) * s), call_t[:5]
    assert ex.all()
    T = act.shape[0]
    assert T == int(r["n_env_steps"]) and z["eef_pos"].shape == (T + 1, 3) and z["done"].shape == (T,)
    diffs = [np.max(np.abs(act[t:t + k] - env[c, :k])) for c, (t, k) in enumerate(zip(call_t, steps)) if k > 0]
    covered = int(steps.sum())
    out = {"key": r["key"], "success": r["success"], "end_reason": r["end_reason"], "T": T, "K": K,
           "exec_rows_equal_chunk_maxabs": float(max(diffs)) if diffs else float("nan"),
           "exec_steps_cover_T": covered == T or r["end_reason"] == "debug_max_calls",
           "exec_steps": steps.tolist()}
    for space, arr in (("env7", env), ("env6", env[..., :6]), ("norm7", raw)):
        tce, acm = features(arr, s)
        out[f"tce_{space}"] = tce
        out[f"acm_{space}"] = acm
        out[f"tce_{space}_mean"] = float(np.mean(tce[1:])) if K > 1 else float("nan")
        out[f"acm_{space}_mean"] = float(np.mean(acm))
    if K > 1:
        num = sum(float(np.sum((env[c - 1, s:, 6] - env[c, :-s, 6]) ** 2)) for c in range(1, K))
        den = sum(float(np.sum((env[c - 1, s:] - env[c, :-s]) ** 2)) for c in range(1, K))
        out["tce_env7_gripper_share"] = num / den if den > 0 else float("nan")
        out["gripper_flips_in_overlaps"] = int(sum(int(np.sum(np.sign(env[c - 1, s:, 6]) != np.sign(env[c, :-s, 6])))
                                                   for c in range(1, K)))
        out["overlap_steps_total"] = int((K - 1) * (H - s))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--compare", nargs="*", default=[])
    ap.add_argument("--scene_ref", default=None)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    d = Path(a.dir)
    recs = {k: r for k, r in records(d).items() if not r.get("error")}
    res = {"dir": str(d), "episodes": [check_episode(d, r) for r in recs.values()]}
    for e in res["episodes"]:
        print(f"{e['key']:28s} succ={e['success']} end={e['end_reason']} T={e['T']} K={e['K']} "
              f"exec==chunk max|d|={e['exec_rows_equal_chunk_maxabs']:.1e} cover={e['exec_steps_cover_T']} "
              f"TCE env7={e['tce_env7_mean']:.5f} env6={e['tce_env6_mean']:.6f} norm7={e['tce_norm7_mean']:.5f} "
              f"ACM env7={e['acm_env7_mean']:.4f} norm7={e['acm_norm7_mean']:.4f} "
              f"grip share={e.get('tce_env7_gripper_share', float('nan')):.2f} flips={e.get('gripper_flips_in_overlaps')}")
        print("   TCE env7 per call:", np.round(e["tce_env7"], 5).tolist())
        print("   ACM env7 per call:", np.round(e["acm_env7"], 4).tolist())
    res["compare"] = []
    for d2 in map(Path, a.compare):
        r2 = records(d2)
        for k, r in recs.items():
            if k not in r2 or r2[k].get("error"):
                continue
            z1, z2 = np.load(npz_of(d, k)), np.load(npz_of(d2, k))
            n = min(len(z1["action"]), len(z2["action"]))
            K = min(len(z1["chunk_raw"]), len(z2["chunk_raw"]))
            c = {"key": k, "other": str(d2),
                 "sim_state_equal": bool(np.array_equal(z1["sim_state_reset"], z2["sim_state_reset"])),
                 "body_pos_equal": bool(np.array_equal(z1["model_body_pos"], z2["model_body_pos"])),
                 "body_quat_equal": bool(np.array_equal(z1["model_body_quat"], z2["model_body_quat"])),
                 "first_frame_md5_equal": r["first_frame_md5"] == r2[k]["first_frame_md5"],
                 "actions_maxabs_common_prefix": float(np.max(np.abs(z1["action"][:n] - z2["action"][:n]))) if n else None,
                 "chunk_raw_maxabs_common_calls": float(np.max(np.abs(z1["chunk_raw"][:K] - z2["chunk_raw"][:K]))) if K else None,
                 "n_steps": [len(z1["action"]), len(z2["action"])]}
            res["compare"].append(c)
            print("compare", json.dumps(c))
    if a.scene_ref:
        ref = Path(a.scene_ref)
        rr = records(ref)
        res["scene_ref"] = []
        for k in recs:
            if k not in rr or rr[k].get("error"):
                continue
            z1, z2 = np.load(npz_of(d, k)), np.load(npz_of(ref, k))
            bp1, bp2 = z1["model_body_pos"], z2["model_body_pos"]
            c = {"key": k, "ref": str(ref), "body_pos_shape": [list(bp1.shape), list(bp2.shape)],
                 "body_pos_equal": bool(bp1.shape == bp2.shape and np.array_equal(bp1, bp2)),
                 "body_pos_maxabs": float(np.max(np.abs(bp1 - bp2))) if bp1.shape == bp2.shape else None,
                 "body_quat_maxabs": float(np.max(np.abs(z1["model_body_quat"] - z2["model_body_quat"])))
                 if bp1.shape == bp2.shape else None,
                 "sim_state_shape": [list(z1["sim_state_reset"].shape), list(z2["sim_state_reset"].shape)]}
            res["scene_ref"].append(c)
            print("scene_ref", json.dumps(c))
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))
        print("wrote", a.json)


if __name__ == "__main__":
    main()
