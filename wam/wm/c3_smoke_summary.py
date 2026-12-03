"""Summarise harness outputs: success per task, steps, and ActProbe's two features ([exp-c3]).

Features exactly as the official extractor (benchmarks/pi0_libero/scripts/collect/extract_features.py):
  chunk_mse(prev, cur, r) = mean((prev[r:] - cur[:-r])**2) over the overlap (0 at the first call),
  action_norm(cur, r)     = sqrt(mean(cur[:r]**2)),
with r = the spacing of consecutive calls (n_action_steps, or monitor_stride for a monitoring run, whose shadow
calls are interleaved with the executed ones), one value per policy call; computed on the env-space 7-D chunk
and, separately, on the un-normalised 10-D chunk. Per-episode mean: chunk_mse over calls 2..C (the first call has
no predecessor; the official stream sets it to 0), action_norm over all calls.

Usage: python -m wm.c3_smoke_summary DIR [DIR ...] [--json out.json]
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np


def compute_chunk_mse(prev_actions, curr_actions, replan_steps):
    if prev_actions is None:
        return 0.0
    overlap_prev = prev_actions[replan_steps:]
    overlap_curr = curr_actions[:-replan_steps]
    n = min(len(overlap_prev), len(overlap_curr))
    if n == 0:
        return 0.0
    return float(np.mean((overlap_prev[:n] - overlap_curr[:n]) ** 2))


def compute_action_norm(actions, replan_steps):
    executed = actions[:replan_steps]
    return float(np.sqrt(np.mean(executed ** 2)))


def episode_features(npz_path: Path, replan: int) -> dict:
    z = np.load(npz_path)
    out = {}
    for space, arr in (("env7", z["chunk_env"]), ("un10", z["chunk_unnorm"])):
        mse, norm = [], []
        prev = None
        for c in range(arr.shape[0]):
            mse.append(compute_chunk_mse(prev, arr[c], replan))
            norm.append(compute_action_norm(arr[c], replan))
            prev = arr[c]
        out[f"chunk_mse_{space}"] = float(np.mean(mse[1:])) if len(mse) > 1 else float("nan")
        out[f"action_norm_{space}"] = float(np.mean(norm))
        out[f"chunk_mse_{space}_series"] = mse
    return out


def load(dirpath: Path) -> list[dict]:
    recs = []
    with open(dirpath / "episodes.jsonl") as f:
        for line in f:
            if line.strip():
                recs.append(json.loads(line))
    # last record per key wins
    by = {}
    for r in recs:
        by[r["key"]] = r
    return list(by.values())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--json", default=None)
    args = ap.parse_args()
    summary = {}
    for d in args.dirs:
        d = Path(d)
        recs = load(d)
        ok = [r for r in recs if not r.get("error")]
        err = [r for r in recs if r.get("error")]
        per_task = defaultdict(list)
        for r in ok:
            per_task[r["task_id"]].append(r)
        print(f"\n== {d}  ({len(ok)} episodes ok, {len(err)} errors)")
        if not ok:
            continue
        nas = sorted({r["n_action_steps"] for r in ok})
        print(f"n_action_steps {nas}, chunk {sorted({r['chunk_size'] for r in ok})}, dtype "
              f"{sorted({r['dtype'] for r in ok})}, gpu {sorted({r['gpu_uuid'] for r in ok})}")
        print("task  n  succ  steps(mean)  calls(mean)  median_infer_ms  wall_s(mean)")
        tab = {}
        for t in sorted(per_task):
            rs = per_task[t]
            s = sum(r["success"] for r in rs)
            tab[t] = {"n": len(rs), "success": s,
                      "steps": [r["n_env_steps"] for r in rs], "calls": [r["n_calls"] for r in rs],
                      "first_success_step": [r["first_success_step"] for r in rs],
                      "instruction": rs[0]["task_instruction"]}
            print(f"{t:4d} {len(rs):2d} {s:5d} {np.mean([r['n_env_steps'] for r in rs]):11.1f} "
                  f"{np.mean([r['n_calls'] for r in rs]):11.1f} {np.median([r['median_infer_ms'] for r in rs]):15.0f}"
                  f" {np.mean([r['wall_s'] for r in rs]):11.1f}")
        n = len(ok)
        s = sum(r["success"] for r in ok)
        within510 = sum(1 for r in ok if r["success"] and 0 <= r["first_success_step"] < 510)
        print(f"total {s}/{n} = {100 * s / n:.1f} %  (successes within the model card's 510-step budget: "
              f"{within510}/{n})")
        print(f"steps/episode mean {np.mean([r['n_env_steps'] for r in ok]):.1f}, wall/episode mean "
              f"{np.mean([r['wall_s'] for r in ok]):.1f}s, median infer {np.median([r['median_infer_ms'] for r in ok]):.0f} ms, "
              f"exec_vs_chunk max {max(r['exec_vs_chunk_maxabs'] for r in ok):.2e}, "
              f"nvsmi max {max(r['nvsmi_proc_mib_max_sampled'] for r in ok)} MiB, "
              f"torch peak alloc max {max(r['torch_peak_alloc_mib'] for r in ok):.0f} MiB")
        feats = {}
        for r in ok:
            p = d / "episodes" / (r["key"].replace("/", "__").replace("|", "__") + ".npz")
            replan = r.get("monitor_stride") or r["n_action_steps"]  # spacing of consecutive calls
            f = episode_features(p, replan)
            feats[r["key"]] = {k: v for k, v in f.items() if not k.endswith("_series")}
            feats[r["key"]]["success"] = r["success"]
        if (nas and nas[0] < max(r["chunk_size"] for r in ok)) or any(r.get("monitor_stride") for r in ok):
            print("per-episode means of the ActProbe features (TCE over calls 2..C, ACM over all calls):")
            print("key                         succ  TCE_env7   ACM_env7   TCE_un10   ACM_un10")
            for k in sorted(feats, key=lambda x: (int(x.split("/")[1].split("|")[0]), x)):
                v = feats[k]
                print(f"{k:28s} {int(v['success']):4d} {v['chunk_mse_env7']:.3e} {v['action_norm_env7']:.3e} "
                      f"{v['chunk_mse_un10']:.3e} {v['action_norm_un10']:.3e}")
            for lab, sel in (("successes", True), ("failures", False)):
                vs = [v for v in feats.values() if v["success"] == sel]
                if vs:
                    print(f"{lab:9s} n={len(vs):2d} " + "  ".join(
                        f"{m}={np.mean([v[m] for v in vs]):.3e}" for m in
                        ("chunk_mse_env7", "action_norm_env7", "chunk_mse_un10", "action_norm_un10")))
        summary[str(d)] = {"n": n, "success": s, "per_task": tab, "features": feats, "errors": len(err)}
    if args.json:
        Path(args.json).write_text(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
