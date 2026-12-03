"""F1: incremental analysis dataset from the SmolVLA nominal campaign -> results/own/dataset_v1/.

  python scripts/own_build_dataset.py [--campaign data/smolvla_nominal/campaign1] [--workers 3]

Step 1 (incremental): every finished episode in episodes.jsonl without a per-episode cache file gets one
  (dataset_v1/cache/<bench>/<episode>.npz). Files that fail to load are skipped and listed in failed_loads.json
  (retried on the next run). Crashed episodes (error / success None) are listed, not processed.
Step 2: per suite, all cached episodes are concatenated into one uncompressed shard <bench>.npz (ragged arrays with
  offsets) + <bench>_emb_req.npy (memory-mappable float16 embeddings); episodes.csv + manifest.json describe it.
  Load with apdata.dataset.load().
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from apdata import common as C  # noqa: E402
from apdata.features import episode_features, episode_meta  # noqa: E402

VERSION = "dataset_v1"


def cache_path(root: Path, rec: dict) -> Path:
    return root / "cache" / rec["bench"] / (C.stem(rec) + ".npz")


def build_one(args):
    camp, root, rec = args
    out = cache_path(root, rec)
    try:
        with np.load(camp / rec["file"], allow_pickle=False) as z:
            meta = episode_meta(rec, z)
            calls, steps, checks = episode_features(z)
        assert len(calls["call_t"]) == meta["n_calls"], (len(calls["call_t"]), meta["n_calls"])
        assert len(steps["eef"]) == meta["T"], (len(steps["eef"]), meta["T"])
        assert bool(steps["cond"].any()) == meta["success"], "success flag != logged cond"
        meta["checks"] = checks
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.name + ".tmp.npz")
        np.savez(tmp, meta_json=np.array(json.dumps(meta)), **{f"c_{k}": v for k, v in calls.items()},
                 **{f"s_{k}": v for k, v in steps.items()})
        os.replace(tmp, out)
        return rec["key"], None
    except Exception:
        return rec["key"], traceback.format_exc().strip().splitlines()[-1]


def consolidate(root: Path, recs: list[dict]) -> dict:
    by_bench = {}
    for r in recs:
        p = cache_path(root, r)
        if p.exists():
            by_bench.setdefault(r["bench"], []).append((r, p))
    summary = {}
    rows = []
    for bench in [b for b in C.BENCH_ORDER if b in by_bench] + sorted(set(by_bench) - set(C.BENCH_ORDER)):
        items = sorted(by_bench[bench], key=lambda x: (x[0]["seed"], x[0]["task_id"], x[0]["init"]))
        metas, calls, steps = [], {}, {}
        for r, p in items:
            with np.load(p, allow_pickle=False) as z:
                m = json.loads(str(z["meta_json"]))
                metas.append(m)
                for k in z.files:
                    if k.startswith("c_"):
                        calls.setdefault(k[2:], []).append(z[k])
                    elif k.startswith("s_"):
                        steps.setdefault(k[2:], []).append(z[k])
        E = len(metas)
        nobj = np.array([len(m["objects"]) for m in metas])
        nmax = int(nobj.max())
        objnames = np.full((E, nmax), "", dtype="<U40")
        for i, m in enumerate(metas):
            objnames[i, : len(m["objects"])] = m["objects"]
        K = np.array([len(x) for x in calls["call_t"]])
        T = np.array([len(x) for x in steps["eef"]])
        arrs = dict(
            ep_key=np.array([m["key"] for m in metas]), ep_task=np.array([m["task"] for m in metas]),
            ep_task_id=np.array([m["task_id"] for m in metas], np.int16),
            ep_instruction=np.array([m["instruction"] for m in metas]),
            ep_goal_json=np.array([json.dumps(m["goal"]) for m in metas]),
            ep_seed=np.array([m["seed"] for m in metas], np.int16), ep_init=np.array([m["init"] for m in metas], np.int16),
            ep_success=np.array([m["success"] for m in metas], bool), ep_T=T.astype(np.int32),
            ep_n_calls=K.astype(np.int32), ep_max_steps=np.array([m["max_steps"] for m in metas], np.int32),
            ep_objects=objnames, ep_n_obj=nobj.astype(np.int16),
            call_off=np.concatenate([[0], np.cumsum(K)]).astype(np.int64),
            step_off=np.concatenate([[0], np.cumsum(T)]).astype(np.int64))
        for k, v in calls.items():
            if k == "emb_req":
                continue
            arrs[f"c_{k}"] = np.concatenate(v)
        for k, v in steps.items():
            if k in ("obj_pos", "touch", "touch_l", "touch_r"):
                padded = []
                for x in v:
                    pad = [(0, 0), (0, nmax - x.shape[1])] + [(0, 0)] * (x.ndim - 2)
                    padded.append(np.pad(x, pad, constant_values=(np.nan if x.dtype.kind == "f" else False)))
                arrs[f"s_{k}"] = np.concatenate(padded)
            else:
                arrs[f"s_{k}"] = np.concatenate(v)
        tmp = root / f"{bench}.tmp.npz"
        np.savez(tmp, **arrs)
        os.replace(tmp, root / f"{bench}.npz")
        emb = np.concatenate(calls["emb_req"]).astype(np.float16)
        tmp = root / f"{bench}_emb_req.tmp.npy"
        np.save(tmp, emb)
        os.replace(tmp, root / f"{bench}_emb_req.npy")
        dup = max(max(m["checks"]["emb_dup_maxdiff"], m["checks"]["emb_dup_maxdiff_row1"]) for m in metas)
        summary[bench] = dict(episodes=E, calls=int(K.sum()), steps=int(T.sum()), n_obj_max=nmax,
                              successes=int(sum(m["success"] for m in metas)),
                              emb_vec3_eq_vec4_maxdiff=dup, any_obj_nan=any(m["checks"]["obj_nan"] for m in metas),
                              shard_MB=round((root / f"{bench}.npz").stat().st_size / 1e6, 1),
                              emb_MB=round((root / f"{bench}_emb_req.npy").stat().st_size / 1e6, 1))
        for m, k_, t_ in zip(metas, K, T):
            rows.append(dict(key=m["key"], bench=bench, task=m["task"], task_id=m["task_id"], seed=m["seed"],
                             init=m["init"], success=m["success"], T=int(t_), n_calls=int(k_),
                             max_steps=m["max_steps"], instruction=m["instruction"]))
    import pandas as pd

    pd.DataFrame(rows).to_csv(root / "episodes.csv.tmp", index=False)
    os.replace(root / "episodes.csv.tmp", root / "episodes.csv")
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--campaign", default=str(C.CAMPAIGN))
    ap.add_argument("--out", default=str(C.DATASET))
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--force_consolidate", action="store_true")
    args = ap.parse_args()
    camp, root = Path(args.campaign), Path(args.out)
    root.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    recs, crashed = C.read_records(camp)
    todo = [r for r in recs if not cache_path(root, r).exists()]
    print(f"[{time.strftime('%H:%M:%S')}] {len(recs)} finished episodes, {len(crashed)} crashed, {len(todo)} to process",
          flush=True)
    failed = []
    if todo:
        with Pool(max(1, min(args.workers, 3))) as pool:
            for i, (key, err) in enumerate(pool.imap_unordered(build_one, [(camp, root, r) for r in todo], chunksize=4)):
                if err:
                    failed.append(dict(key=key, error=err))
                if (i + 1) % 200 == 0:
                    print(f"  {i + 1}/{len(todo)} ({time.time() - t0:.0f}s)", flush=True)
    C.atomic_write_text(root / "failed_loads.json", json.dumps(dict(failed=failed, crashed=[
        dict(key=r["key"], error=(r.get("error") or "").strip().splitlines()[-1:]) for r in crashed]), indent=1))
    man_p = root / "manifest.json"
    cached = sorted(r["key"] for r in recs if cache_path(root, r).exists())
    old = json.loads(man_p.read_text()) if man_p.exists() else {}
    if todo or args.force_consolidate or old.get("n_episodes") != len(cached):
        summary = consolidate(root, recs)
        man = dict(version=VERSION, built=time.strftime("%Y-%m-%d %H:%M:%S"), campaign=str(camp),
                   n_episodes=len(cached), n_failed_loads=len(failed), n_crashed=len(crashed), suites=summary,
                   layout=dict(
                       shard="<bench>.npz: ep_* (one row per episode), c_* (per policy call, concatenated; episode i = "
                             "call_off[i]:call_off[i+1]), s_* (per env step, step_off), obj arrays padded to n_obj_max "
                             "(names in ep_objects, '' = padding, NaN/False values)",
                       emb="<bench>_emb_req.npy: (n_calls, 3, 960) float16, rows aligned with c_*: [agent-view image "
                           "tokens, wrist image tokens, language tokens] mean-pooled prefix output of row 0",
                       feature_suffix="_n = normalised policy chunks, _e = real action units (chunks_env)",
                       steps="s_eef float32 (m), s_grip/s_action/s_obj_pos float16, s_touch* bool (gripper body contact "
                             "with each tracked object; _l/_r = left/right finger), s_cond = full goal holds"),
                   build_seconds=round(time.time() - t0, 1))
        C.atomic_write_text(man_p, json.dumps(man, indent=1))
        print(json.dumps(man["suites"], indent=1))
    else:
        print("nothing new; shards unchanged")
    print(f"[{time.strftime('%H:%M:%S')}] done in {time.time() - t0:.1f}s; failed loads: {len(failed)}", flush=True)


if __name__ == "__main__":
    main()
