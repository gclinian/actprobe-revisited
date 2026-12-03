"""Compare two harness output dirs on their common keys ([exp-c3]): executed actions (max |diff|), steps, success,
scene hashes, and the raw chunks of the EXECUTED calls (shadow calls of a monitoring run are left out).
usage: python -m wm.c3_compare_runs REF_DIR OTHER_DIR
"""

import json
import sys
from pathlib import Path

import numpy as np


def load(d):
    by = {}
    for line in open(Path(d) / "episodes.jsonl"):
        if line.strip():
            r = json.loads(line)
            by[r["key"]] = r
    return by


def npz(d, key):
    return np.load(Path(d) / "episodes" / (key.replace("/", "__").replace("|", "__") + ".npz"))


def main():
    a_dir, b_dir = sys.argv[1], sys.argv[2]
    A, B = load(a_dir), load(b_dir)
    keys = sorted(set(A) & set(B))
    print(f"{len(keys)} common keys")
    worst = 0.0
    for k in keys:
        ra, rb = A[k], B[k]
        za, zb = npz(a_dir, k), npz(b_dir, k)
        ea = za["call_executed"] if "call_executed" in za.files else np.ones(len(za["call_t"]), bool)
        eb = zb["call_executed"] if "call_executed" in zb.files else np.ones(len(zb["call_t"]), bool)
        same_len = za["action"].shape == zb["action"].shape
        n = min(len(za["action"]), len(zb["action"]))
        dact = float(np.abs(za["action"][:n] - zb["action"][:n]).max()) if n else float("nan")
        first_div = int(np.argmax(np.abs(za["action"][:n] - zb["action"][:n]).max(1) > 0)) if dact > 0 else -1
        ca, cb = za["chunk_raw"][ea], zb["chunk_raw"][eb]
        m = min(len(ca), len(cb))
        dch = float(np.abs(ca[:m] - cb[:m]).max()) if m else float("nan")
        scene = all(ra.get(h) == rb.get(h) for h in ("sim_state_md5", "body_pos_md5", "first_frame_md5"))
        worst = max(worst, dact if same_len else float("inf"))
        print(f"{k:26s} steps {ra['n_env_steps']}/{rb['n_env_steps']} success {ra['success']}/{rb['success']} "
              f"exec_calls {int(ea.sum())}/{int(eb.sum())} shadow {int((~ea).sum())}/{int((~eb).sum())} "
              f"max|d action| {dact:.3g} (first diff step {first_div}) max|d exec chunk| {dch:.3g} scene_equal {scene}")
    print(f"WORST max|d action| over keys: {worst}")


if __name__ == "__main__":
    main()
