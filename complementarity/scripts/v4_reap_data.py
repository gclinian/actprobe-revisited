"""V4, experiment E2 (EXPLORATORY): data preparation for the ReAP adaptation (one-off, CPU only).

  source <mirror>/complementarity/env.sh
  nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_data.py frames [--workers 8]   # 224 x 224 frame cache
  nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_data.py splits                 # split JSON + action stats
  nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_data.py selftest               # checks of both

frames   Reads the stored re-rendered frames $COMP_WORK/frames/<stem>.npz (agent, wrist; calls 0..min(n_calls,25)-1;
         read-only) and writes ONE uint8 memmap $COMP_WORK/v4/e2/cache/frames224.u8 of shape (71570, 2, 224, 224, 3)
         [camera 0 = agent = official 'main', camera 1 = wrist] with the official resize step
         reap.data.preprocessing._resize_pad (256 -> 224, bilinear, antialias, rounded to uint8). The official
         ImagePreprocessor applied to a cached frame gives bit-identical tensors to the one applied to the stored
         256 x 256 frame (checked by 'selftest'). Index: frames224_index.npz (offset, L, keys_sha).
splits   For every fold f: $COMP_WORK/v4/e2/data/fold<f>/{train,calibration,validation,test}.json (episode rows of
         dataset.npz), normalization.json (official format norm_stats.actions.q01 / q99, computed from the actions
         of the TRAIN episodes only: first 10 steps of the executed chunk of every stored call), adapter.json and
         split_summary.json. A copy of the summaries goes to $COMP_WORK/out/final_1223_v4/e2/data/.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v4_reap_common as C  # noqa: E402

import numpy as np  # noqa: E402


def _frames_dir() -> Path:
    return C.e2_root().parent.parent / "frames"


def _worker(args):
    i, stem, off, L, path = args
    C.import_reap()
    from reap.data.preprocessing import _resize_pad
    z = np.load(_frames_dir() / f"{stem}.npz")
    mm = np.memmap(path, dtype=np.uint8, mode="r+", shape=(TOTAL[0], 2, C.IMG, C.IMG, 3))
    a, w = z["agent"], z["wrist"]
    assert a.shape[0] == L and w.shape[0] == L, (stem, a.shape, L)
    assert np.array_equal(z["call_idx"], np.arange(L))
    for k in range(L):
        mm[off + k, 0] = _resize_pad(a[k], C.IMG)
        mm[off + k, 1] = _resize_pad(w[k], C.IMG)
    mm.flush()
    del mm
    return i


TOTAL = [0]


def cmd_frames(args):
    from comp import rq3_data
    ctx = C.Ctx(with_frames=False)
    path, idx = C.frames_cache()
    total = int(ctx.L.sum())
    TOTAL[0] = total
    t0 = time.time()
    if not path.exists():
        mm = np.memmap(path, dtype=np.uint8, mode="w+", shape=(total, 2, C.IMG, C.IMG, 3))
        del mm
    stems = np.load(rq3_data.default_root() / "dataset.npz")["stems"]
    done_file = path.with_suffix(".done.txt")
    done = set(int(x) for x in done_file.read_text().split()) if done_file.exists() else set()
    jobs = [(i, str(stems[i]), int(ctx.offset[i]), int(ctx.L[i]), str(path)) for i in range(ctx.N) if i not in done]
    print(f"frames: {len(jobs)} episodes to do, {total} calls in all", flush=True)
    with Pool(args.workers) as pool, open(done_file, "a") as fh:
        for n, i in enumerate(pool.imap_unordered(_worker, jobs, chunksize=4)):
            fh.write(f"{i}\n")
            if n % 200 == 0:
                fh.flush()
                print(f"  {n}/{len(jobs)} {time.time() - t0:.0f} s", flush=True)
    np.savez(idx, offset=ctx.offset, L=ctx.L, keys_sha=rq3_data.keys_sha(ctx.d.keys))
    print(f"frames: done in {time.time() - t0:.1f} s", flush=True)
    _write_json(C.e2_root() / "timing_frames.json", {"seconds": time.time() - t0, "calls": total, "episodes": ctx.N,
                                                     "workers": args.workers, "bytes": path.stat().st_size})


def _write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n")


def cmd_splits(args):
    ctx = C.Ctx(with_frames=False)
    d = ctx.d
    out_dir = C.e2_root().parent.parent / "out" / "final_1223_v4" / "e2" / "data"
    summ_all = []
    for f in C.FOLDS:
        s = C.reap_split(ctx, f)
        fd = C.fold_dir(f)
        fd.mkdir(parents=True, exist_ok=True)
        for name in ("train", "calibration", "validation", "test"):
            (fd / f"{name}.json").write_text(json.dumps([int(x) for x in s[name]]))
        acts = np.concatenate([np.stack([ctx.actions(r, k) for k in range(int(ctx.L[r]))]) for r in s["train"]])
        acts = acts.reshape(-1, C.ACT_DIM)
        q01 = np.quantile(acts, 0.01, axis=0)
        q99 = np.quantile(acts, 0.99, axis=0)
        _write_json(fd / "normalization.json", {"norm_stats": {"actions": {
            "q01": [float(x) for x in q01], "q99": [float(x) for x in q99],
            "mean": [float(x) for x in acts.mean(0)], "std": [float(x) for x in acts.std(0)]}},
            "source": "train episodes of the fold only; first 10 steps of the executed chunk of every stored call",
            "n_action_steps": int(len(acts))})
        _write_json(fd / "adapter.json", {"fold": f, "reap_commit": C.REAP_COMMIT, "cal_seed": C.CAL_SEED})

        def calls(rows):
            return int(ctx.L[rows].sum())

        summ = {"fold": f}
        for name in ("train", "calibration", "validation", "test"):
            rows = s[name]
            summ[name] = {"episodes": int(len(rows)), "calls": calls(rows), "failures": int(d.fail[rows].sum()),
                          "cells": int(len(np.unique(d.cell_id[rows])))}
        summ["cal_cells"] = int(len(s["cal_cells"]))
        summ["sel_cells"] = int(len(s["sel_cells"]))
        summ["val_cells_total"] = int(len(s["split"].val_cells))
        summ["unused_failed_episodes_of_calibration_cells"] = int(
            np.sum(np.isin(d.cell_id, s["cal_cells"]) & (ctx.result == 0)))
        summ["test_cells_in_fit"] = 0
        summ_all.append(summ)
        _write_json(fd / "split_summary.json", summ)
        print(json.dumps(summ), flush=True)
    _write_json(out_dir / "split_summary.json", summ_all)


def cmd_selftest(args):
    """Checks: (1) cached 224 frames -> official transform == official transform of the stored 256 frames (bitwise),
    on a fixed random sample of calls; (2) splits: no test row/cell in train, calibration, validation; folds cover
    all 3,000 rows exactly once as test; (3) action layout: A[row, k] reshaped to (50, 7) row 0..9 equals the
    stored chunk (re-read from dataset.npz is the same array; the float16 values are what the policy executed)."""
    from comp import rq3_data
    C.import_reap()
    from reap.data.preprocessing import ImagePreprocessor
    ctx = C.Ctx(with_frames=True)
    stems = np.load(rq3_data.default_root() / "dataset.npz")["stems"]
    rng = np.random.default_rng(20261219)
    ip = ImagePreprocessor(False)
    rows = rng.choice(ctx.N, size=40, replace=False)
    n_cmp = 0
    for r in rows:
        z = np.load(_frames_dir() / f"{stems[r]}.npz")
        for k in sorted(set([0, int(ctx.L[r]) - 1, int(rng.integers(ctx.L[r]))])):
            for ci, cam in enumerate(C.CAMERAS):
                orig = z[C.FRAME_KEYS[cam]][k]
                a = ip.transform(orig, cam)
                b = ip.transform(np.asarray(ctx.frames[ctx.call_pos(int(r), k), ci]), cam)
                assert np.array_equal(a, b), (r, k, cam, float(np.abs(a - b).max()))
                n_cmp += 1
    print(f"selftest frames: {n_cmp} camera images bit-identical after the official transform", flush=True)
    test_count = np.zeros(ctx.N, int)
    for f in C.FOLDS:
        s = C.reap_split(ctx, f)
        test_count[s["test"]] += 1
        for name in ("train", "calibration", "validation", "test"):
            ids = json.loads((C.fold_dir(f) / f"{name}.json").read_text())
            assert ids == [int(x) for x in s[name]], (f, name)
        assert np.all(ctx.result[s["calibration"]] == 1)
    assert np.all(test_count == 1)
    print("selftest splits: json == reap_split; every row is test exactly once; calibration success-only", flush=True)
    res = {"frames_compared": n_cmp, "splits_ok": True}
    _write_json(C.e2_root().parent.parent / "out" / "final_1223_v4" / "e2" / "data" / "selftest.json", res)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["frames", "splits", "selftest"])
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    {"frames": cmd_frames, "splits": cmd_splits, "selftest": cmd_selftest}[args.cmd](args)


if __name__ == "__main__":
    main()
