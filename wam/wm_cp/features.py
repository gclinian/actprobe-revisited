"""ActProbe's two features from Cosmos Policy RoboCasa rollouts (wm_cp/rollout_robocasa.py output), computed with the
official extractor's own functions (benchmarks/pi0_libero/scripts/collect/extract_features.py):
    TCE = compute_chunk_mse(prev, cur, s)  = MSE(prev[s:], cur[:-s])   (0 at the first call)
    ACM = compute_action_norm(cur, s)      = RMS(cur[:s])
one row per policy call, s = n_action_steps (16 in the published setting), H = 32 -> overlap 16.
Default space: the policy's 7-D un-normalised action (chunk_unnorm). --space env uses the 12-D env action
(chunk_env = 7-D + constant base pad [0,0,0,0,-1]; same TCE, larger ACM because of the constant -1).

usage: python wm_cp/features.py DATA_DIR [--space unnorm|env|raw] [--out FILE]
"""
import argparse
import importlib.util
import json
import os
import sys
import types

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.modules.setdefault("tqdm", types.SimpleNamespace(tqdm=lambda x, **k: x))  # official file imports tqdm
_spec = importlib.util.spec_from_file_location(
    "official_extract_features", os.path.join(REPO, "benchmarks/pi0_libero/scripts/collect/extract_features.py"))
_off = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_off)
compute_chunk_mse, compute_action_norm = _off.compute_chunk_mse, _off.compute_action_norm


def key_to_fname(key):
    return key.replace("/", "__").replace("|", "__") + ".npz"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data_dir")
    ap.add_argument("--space", default="unnorm", choices=["unnorm", "env", "raw"])
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    out = a.out or os.path.join(a.data_dir, f"features_{a.space}.jsonl")
    recs = {}
    for line in open(os.path.join(a.data_dir, "episodes.jsonl")):
        r = json.loads(line)
        if "error" not in r:
            recs[r["key"]] = r  # last good record per key
    with open(out, "w") as fo:
        for key, r in sorted(recs.items()):
            z = np.load(os.path.join(a.data_dir, "episodes", key_to_fname(key)))
            chunks = z[f"chunk_{a.space}"].astype(np.float64)
            s = int(r["n_action_steps"])
            steps, prev = [], None
            for i, (c, t) in enumerate(zip(chunks, z["call_t"])):
                steps.append({"t": i, "env_t": int(t), "action_norm": compute_action_norm(c, s),
                              "chunk_mse": compute_chunk_mse(prev, c, s)})
                prev = c
            fo.write(json.dumps({"episode_id": key, "task_id": r["task"], "task_description": r["task_instruction"],
                                 "success": r["success"], "length": len(steps), "n_env_steps": r["n_env_steps"],
                                 "steps": steps}) + "\n")
            tce = np.array([x["chunk_mse"] for x in steps[1:]] or [np.nan])
            acm = np.array([x["action_norm"] for x in steps])
            print(f"{key:44s} succ={int(r['success'])} steps={r['n_env_steps']:4d}/{r['max_steps']} calls={len(steps):3d} "
                  f"TCE mean={np.nanmean(tce):.3e} max={np.nanmax(tce):.3e} | ACM mean={acm.mean():.4f} "
                  f"max={acm.max():.4f}")
    print("wrote", out)


if __name__ == "__main__":
    main()
