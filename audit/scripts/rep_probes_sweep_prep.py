"""[exp-V5] Data cache for the SAFE-MLP sweep on the own hidden states (scripts/rep_probes_sweep_*.py).

Writes scratch/v5/cache/:
  hs_E.npz    per-call hidden states (float16, (sum L, 2880)) of every episode of rep_probes.episode_set()
              (= E of results/rep + all campaign-1 LIBERO-10 episodes): keys / off / hs. Campaign 1 from the audit shard
              (O.hs_of, = the training input), campaign 2 from the raw campaign files exactly as scripts/rep_probes.py
              (emb[:, 0, :3] -> float16 -> concat 2880). A sample of campaign-1 episodes is re-checked raw == shard.
  episodes.json  per episode: key, campaign, seed, init, task_id, group, label, length, in_E, test_fold, val_folds
              (folds whose inner validation part = the audit fold's 'val' part holds the scene).
  folds.json  per outer fold: train / val / test audit ids (copied from results/own/audit/folds/all40, asserted disjoint
              by scene) + task_min_step of every task (SAFE's set_task_min_step over all 4,000 campaign-1 episodes).
Usage: python -B scripts/rep_probes_sweep_prep.py
"""
from __future__ import annotations

import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import ownaudit_common as O  # noqa: E402
import rep_common as RC  # noqa: E402
import rep_probes as RP  # noqa: E402  (read-only reuse: episode_set, campaign_files)

OUT = RC.RUN / "scratch/v5/cache"


def main():
    t0 = time.time()
    sys.path.insert(0, str(RC.RUN / "src"))
    OUT.mkdir(parents=True, exist_ok=True)
    eps, meta, instr = RP.episode_set()
    em = meta["episodes"]
    folds = {}
    val_of = defaultdict(list)
    for k in range(O.N_SEEN):
        fx = O.read_fold("all40", f"seen_{k}")
        g = {p: {em[i]["group"] for i in fx[p]} for p in ["train", "val", "test"]}
        assert not (g["train"] & g["val"]) and not (g["train"] & g["test"]) and not (g["val"] & g["test"])
        folds[f"seen_{k}"] = {p: fx[p] for p in ["train", "val", "test"]}
        for gg in g["val"]:
            val_of[gg].append(f"seen_{k}")
    # SAFE set_task_min_step over all loaded rollouts (= all campaign-1 episodes of the task)
    tms = defaultdict(lambda: 10 ** 9)
    for i, m in em.items():
        tms[m["task"]] = min(tms[m["task"]], int(m["length"]))
    files = RP.campaign_files()
    parts = O.hidden_states()
    hs, rows = [], []
    rng = np.random.default_rng(0)
    c1 = [j for j, e in enumerate(eps) if e["campaign"] == 1]
    check = set(rng.choice(c1, 60, replace=False).tolist())
    mx = 0.0
    for j, e in enumerate(eps):
        if e["campaign"] == 1:
            x = O.hs_of(e, parts)
            if j in check:
                with np.load(files[e["key"]], allow_pickle=False) as z:
                    r = z["emb"][:, 0, :3].astype(np.float16).astype(np.float32).reshape(e["length"], -1)
                mx = max(mx, float(np.abs(r - x).max()))
        else:
            with np.load(files[e["key"]], allow_pickle=False) as z:
                emb = np.asarray(z["emb"])
            assert emb.shape[0] == e["length"]
            x = emb[:, 0, :3].astype(np.float16).astype(np.float32).reshape(emb.shape[0], -1)
        assert x.shape == (e["length"], 2880) and np.isfinite(x).all()
        hs.append(x.astype(np.float16))
        rows.append(dict(key=e["key"], campaign=e["campaign"], seed=e["seed"], init=e["init"], task_id=e["task_id"],
                         group=e["group"], label=e["label"], length=e["length"], in_E=e["in_E"], test_fold=e["fold"],
                         val_folds=val_of.get(e["group"], [])))
        if (j + 1) % 500 == 0:
            print(f"  {j + 1}/{len(eps)} ({time.time() - t0:.0f}s)", flush=True)
    assert mx == 0.0, mx
    # float16 round trip is exact (inputs were float16)
    off = np.concatenate([[0], np.cumsum([r["length"] for r in rows])]).astype(np.int64)
    H = np.concatenate(hs)
    np.savez(OUT / "hs_E.tmp.npz", keys=np.array([r["key"] for r in rows], dtype=str), off=off, hs=H)
    os.replace(OUT / "hs_E.tmp.npz", OUT / "hs_E.npz")
    RC.atomic_write_text(OUT / "episodes.json", json.dumps(rows))
    RC.atomic_write_text(OUT / "folds.json", json.dumps(dict(folds=folds, task_min_step=dict(tms))))
    # consistency: every E scene is in exactly one test fold and its test fold never lists it as validation
    for r in rows:
        assert r["test_fold"] not in r["val_folds"]
    nv = {f: len({r["group"] for r in rows if f in r["val_folds"] and r["in_E"]}) for f in folds}
    print(json.dumps(dict(n_eps=len(rows), n_calls=int(off[-1]), raw_vs_shard_c1_checked=len(check), max_abs_diff=mx,
                          E_val_scenes_per_fold=nv, seconds=round(time.time() - t0))), flush=True)


if __name__ == "__main__":
    main()
