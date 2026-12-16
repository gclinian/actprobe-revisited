"""X3-prep (EXPLORATORY, addendum C): build and check the pi0.5 RQ3 inputs, in the format of $COMP_WORK/rq3/dataset.npz
(comp.rq3_data.load_dataset reads them unchanged; T = 50 calls instead of 25).

  source complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/p5_build_dataset.py dataset   # A, P, labels, folds
  CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/p5_build_dataset.py feats     # vis_dinov3_vitb16.npy
  CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/p5_build_dataset.py check     # independent re-read

Files ($COMP_WORK/pi05/rq3/):
  dataset.npz   A (N, 50, 350) float16 = row 0 (the EXECUTED row; meta.json row_layout) of chunks_env (n, 2, 50, 7)
                flattened; P (N, 50, 8) float32 = call_state; zero beyond L; L = min(n_calls, 50); n_calls; fail;
                keys; stems; task_id (index into tasks); tasks (sorted task strings = the SmolVLA data set's order);
                task_id_libero (the jsonl's task_id, for reference only); cell_id (index into comp.pairs.cells());
                fold (SmolVLA test fold of the same scene); in_E (= 1); seed; init. Rows sorted by (task, init, seed).
  vis_dinov3_vitb16.npy   (N, 50, 3072) float16 = [agent_cls, agent_pm, wrist_cls, wrist_pm] per call, zero beyond L,
                from $COMP_WORK/pi05/feats/dinov3_vitb16/<stem>.npz
Outputs of the checks: $COMP_WORK/out/08_second_policy/dataset_build.json, vis_build.json, dataset_check.json,
v0_replicates.csv. Reads only data/pi05_nominal/campaign6_valid (read-only).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from multiprocessing import Pool  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import p5_data as PD  # noqa: E402
from comp import rq3_data as RD  # noqa: E402

EXEC_ROW = 0
ACTION_TOL = 1e-3
OUT = Path(os.environ["COMP_WORK"]) / "out/08_second_policy"


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def dump(name, res):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    log(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


def load_one(args):
    key, path = args
    with np.load(path, allow_pickle=False) as z:
        ch, st, act, ct = z["chunks_env"], z["call_state"], z["action"], z["call_t"]
        meta = json.loads(str(z["meta_json"]))
    n, T = ch.shape[0], act.shape[0]
    assert ch.shape[1:] == (2, 50, 7) and st.shape == (n, 8) and len(ct) == n, (key, ch.shape, st.shape)
    assert meta["key"] == key, (meta["key"], key)
    diffs = np.zeros(2)
    for i in range(n):
        lo = int(ct[i])
        hi = int(ct[i + 1]) if i + 1 < n else T
        assert 1 <= hi - lo <= PD.REPLAN, (key, i, hi - lo)
        a = act[lo:hi].astype(np.float64)
        for r in range(2):
            diffs[r] = max(diffs[r], float(np.abs(ch[i, r, :hi - lo].astype(np.float64) - a).max()))
    m = min(n, PD.T_MAX)
    return dict(key=key, n=n, T=T, call_t_ok=bool(np.array_equal(ct, np.arange(n) * PD.REPLAN)),
                A=ch[:m, EXEC_ROW].reshape(m, -1).astype(np.float16), P=st[:m].astype(np.float32),
                row_maxdiff=diffs.tolist(), replan=int(meta.get("replan", -1)))


def cmd_dataset(a):
    from comp import pairs as CP

    e = PD.episodes()
    _, _, tasks = CP.cells()
    rl = json.loads((PD.campaign_dir() / "meta.json").read_text())["row_layout"]
    assert "EXECUTED" in rl[EXEC_ROW] and "EXECUTED" not in rl[1], rl
    log(f"reading {len(e)} episode files with {a.workers} workers")
    with Pool(min(8, a.workers)) as pool:
        res = pool.map(load_one, list(zip(e.key, e.path)), chunksize=8)
    N = len(e)
    A = np.zeros((N, PD.T_MAX, RD.A_DIM), np.float16)
    P = np.zeros((N, PD.T_MAX, RD.P_DIM), np.float32)
    L = np.zeros(N, np.int64)
    nc = np.zeros(N, np.int64)
    rows = np.zeros((N, 2))
    for i, r in enumerate(res):
        assert r["key"] == e.key[i]
        m = len(r["A"])
        A[i, :m], P[i, :m], L[i], nc[i] = r["A"], r["P"], m, r["n"]
        rows[i] = r["row_maxdiff"]
    fail = e.fail.to_numpy().astype(np.int64)
    checks = dict(
        n_episodes=N, shapes=dict(A=list(A.shape), P=list(P.shape)), row_layout=rl,
        no_nan_A=bool(np.isfinite(A.astype(np.float32)).all()), no_nan_P=bool(np.isfinite(P).all()),
        n_calls_equal_jsonl=bool(np.array_equal(nc, e.n_calls.to_numpy())),
        T_equal_jsonl=bool(all(r["T"] == t for r, t in zip(res, e["T"]))),
        L_min=int(L.min()), L_max=int(L.max()), n_L_eq_50=int((L == PD.T_MAX).sum()),
        call_t_every_5=bool(all(r["call_t_ok"] for r in res)), replan=sorted({r["replan"] for r in res}),
        row0_vs_action_maxdiff=float(rows[:, 0].max()), row1_vs_action_min_of_episode_maxdiff=float(rows[:, 1].min()),
        action_tol=ACTION_TOL,
        padding_zero=bool(all((A[i, L[i]:] == 0).all() and (P[i, L[i]:] == 0).all() for i in range(N))),
        n_fail=int(fail.sum()), n_success=int(N - fail.sum()),
        folds_episodes={int(k): int(v) for k, v in e.fold.value_counts().sort_index().items()},
        folds_scenes={int(k): int(v) for k, v in e.drop_duplicates("cell_id").fold.value_counts().sort_index().items()})
    checks["row0_ok"] = checks["row0_vs_action_maxdiff"] <= ACTION_TOL
    checks["pass"] = bool(all(checks[k] for k in ("no_nan_A", "no_nan_P", "n_calls_equal_jsonl", "T_equal_jsonl",
                                                   "call_t_every_5", "row0_ok", "padding_zero"))
                          and checks["L_min"] >= 1 and checks["n_fail"] == PD.N_FAIL)
    out = PD.dataset_path()
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(".dataset.tmp.npz")
    np.savez(tmp, keys=e.key.to_numpy().astype(str), stems=e.stem.to_numpy().astype(str), A=A, P=P, L=L, n_calls=nc,
             fail=fail, task_id=e.task_id.to_numpy().astype(np.int64), tasks=np.array(tasks),
             task_id_libero=e.task_id_libero.to_numpy().astype(np.int64), cell_id=e.cell_id.to_numpy().astype(np.int64),
             fold=e.fold.to_numpy().astype(np.int64), in_E=e.in_E.to_numpy().astype(np.int64),
             seed=e.seed.to_numpy().astype(np.int64), init=e.init.to_numpy().astype(np.int64))
    os.replace(tmp, out)
    d = RD.load_dataset(out)
    assert d.N == N and np.array_equal(d.fail, fail) and np.array_equal(d.L, L) and d.n_tasks == 10
    checks["file_bytes"] = out.stat().st_size
    dump("dataset_build.json", checks)
    if not checks["pass"]:
        sys.exit("dataset checks FAILED")


def cmd_feats(a):
    d = RD.load_dataset(PD.dataset_path())
    src = PD.feats_dir()
    stems = [RD.episode_stem(k) for k in d.keys]
    missing = [s for s in stems if not (src / f"{s}.npz").exists()]
    if missing:
        sys.exit(f"{len(missing)} feature files missing (e.g. {missing[0]}); not building")
    dst = PD.vis_path()
    tmp = dst.with_name(f".{dst.stem}.tmp.npy")
    V = np.lib.format.open_memmap(tmp, mode="w+", dtype=np.float16, shape=(d.N, PD.T_MAX, RD.V_SLOT_DIM))
    bad = []
    for i, s in enumerate(stems):
        with np.load(src / f"{s}.npz", allow_pickle=False) as z:
            n = int(d.L[i])
            ok = str(z["key"]) == d.keys[i] and np.array_equal(z["call_idx"], np.arange(n)) and \
                np.array_equal(z["call_t"], np.arange(n) * PD.REPLAN)
            x = np.concatenate([z[p] for p in RD.FEAT_PARTS], axis=1)
        if not ok or x.shape != (n, RD.V_SLOT_DIM) or not np.isfinite(x.astype(np.float32)).all():
            bad.append(s)
            continue
        V[i, :n] = x.astype(np.float16)
        V[i, n:] = 0
    V.flush()
    del V
    chk = dict(tag=PD.FEAT_TAG, n_episodes=d.N, n_bad=len(bad), bad=bad[:20], shape=[d.N, PD.T_MAX, RD.V_SLOT_DIM])
    if bad:
        tmp.unlink()
        dump("vis_build.json", chk)
        sys.exit("feature checks FAILED")
    os.replace(tmp, dst)
    chk["file_bytes"] = dst.stat().st_size
    dump("vis_build.json", chk)


def _raw_one(args):
    key, path = args
    with np.load(path, allow_pickle=False) as z:
        return key, z["chunks_env"][:, 0], z["call_state"]


def cmd_check(a):
    """Independent re-read of both files against the raw episode files, the feature files and the SmolVLA folds."""
    from comp import data as CD
    from comp import pairs as CP

    z = np.load(PD.dataset_path(), allow_pickle=False)
    keys = z["keys"].astype(str)
    N = len(keys)
    recs = [r for r in PD.read_jsonl(PD.campaign_dir() / "episodes.jsonl") if r.get("bench") == "libero_10"]
    jl = {r["key"]: r for r in recs}
    path = {r["key"]: str(PD.campaign_dir() / r["file"]) for r in recs}
    with Pool(min(8, a.workers)) as pool:
        raw = dict((k, (c, s)) for k, c, s in pool.map(_raw_one, [(k, path[k]) for k in keys], chunksize=8))
    nA = nP = npad = 0
    for i, k in enumerate(keys):
        c, s = raw[k]
        m = min(len(c), PD.T_MAX)
        nA += int(np.array_equal(z["A"][i, :m], c[:m].reshape(m, -1)))
        nP += int(np.array_equal(z["P"][i, :m], s[:m]))
        npad += int(not z["A"][i, m:].any() and not z["P"][i, m:].any() and z["L"][i] == m and z["n_calls"][i] == len(c))
    fail = z["fail"]
    lab_ok = int(sum(int(not jl[k]["success"]) == f for k, f in zip(keys, fail)))
    cl, _, tasks = CP.cells()
    cell_ok = int(sum(cl[g] == (jl[k]["task"], int(jl[k]["init"])) for k, g in zip(keys, z["cell_id"])))
    task_ok = int(sum(tasks[t] == jl[k]["task"] for k, t in zip(keys, z["task_id"])))
    # folds: every pi0.5 scene in the SmolVLA test fold of the same scene
    se = CD.episodes()
    fo = CD.folds()
    smol_fold = {}
    for k, cell in zip(se.key, se.cell):
        smol_fold[cell] = int(fo[k].split("_")[1])
    fold_ok = int(sum(smol_fold[cl[g]] == f for g, f in zip(z["cell_id"], z["fold"])))
    df = pd.DataFrame(dict(cell=z["cell_id"], fold=z["fold"]))
    # validation / training scenes: rq3_data.make_split on the pi0.5 data vs the SmolVLA splits.json
    d = RD.load_dataset(PD.dataset_path(), PD.vis_path(), mmap_vis=True)
    sj = json.loads((Path(os.environ["COMP_WORK"]) / "rq3/splits.json").read_text())["folds"]
    split_same = {}
    for f in range(RD.N_FOLDS):
        sp = RD.make_split(d, f)
        s = sj[f"seen_{f}"]
        split_same[f] = dict(train=sorted(sp.train_cells.tolist()) == sorted(s["train_cells"]),
                             val=sorted(sp.val_cells.tolist()) == sorted(s["val_cells"]),
                             test=sorted(sp.test_cells.tolist()) == sorted(s["test_cells"]),
                             n_train_eps=len(sp.train), n_val_eps=len(sp.val), n_test_eps=len(sp.test),
                             n_test_fail=int(d.fail[sp.test].sum()))
    # image features
    V = d.V
    n_mis = n_pad = n_nan = n_v0 = 0
    for i, k in enumerate(keys):
        with np.load(PD.feats_dir() / f"{PD.episode_stem(k)}.npz", allow_pickle=False) as f:
            x = np.concatenate([f[p] for p in RD.FEAT_PARTS], axis=1).astype(np.float16)
        n = int(d.L[i])
        v = np.asarray(V[i])
        n_mis += int(not (x.shape[0] == n and np.array_equal(v[:n], x)))
        n_pad += int(np.any(v[n:] != 0))
        n_nan += int(not np.isfinite(v.astype(np.float32)).all())
        n_v0 += int(not np.array_equal(v[0], x[0]))
    # V0 across the replicates of a scene, and the call-0 images themselves
    rows = []
    for g, idx in df.groupby("cell").groups.items():
        idx = np.sort(np.asarray(idx))
        v0 = np.asarray(V[idx, 0], np.float32)
        imgs = []
        for i in idx:
            with np.load(PD.frames_dir() / f"{PD.episode_stem(keys[i])}.npz") as fr:
                imgs.append(np.concatenate([fr["agent"][0].ravel(), fr["wrist"][0].ravel()]))
        imgs = np.stack(imgs).astype(np.int16)
        rows.append(dict(cell=int(g), n_rep=len(idx), v0_maxdiff=float(np.abs(v0 - v0[0]).max()),
                         v0_bitidentical=bool((v0 == v0[0]).all()),
                         img0_maxdiff=int(np.abs(imgs - imgs[0]).max()), img0_bitidentical=bool((imgs == imgs[0]).all())))
    vr = pd.DataFrame(rows)
    vr.to_csv(OUT / "v0_replicates.csv", index=False)
    f16_step = float(np.spacing(np.float16(6.0)))  # float16 spacing at the largest feature magnitude (~5.7)
    res = dict(
        n_episodes=N, A_bitequal_raw=nA, P_bitequal_raw=nP, padding_L_ncalls_ok=npad,
        labels_equal_jsonl=lab_ok, n_fail=int(fail.sum()), n_success=int(N - fail.sum()),
        cell_id_ok=cell_ok, task_id_ok=task_ok, tasks_equal_smolvla_dataset=bool(
            np.load(Path(os.environ["COMP_WORK"]) / "rq3/dataset.npz")["tasks"].astype(str).tolist() == list(z["tasks"])),
        fold_equal_smolvla_scene_fold=fold_ok,
        folds_scenes={int(k): int(v) for k, v in df.drop_duplicates("cell").fold.value_counts().sort_index().items()},
        folds_episodes={int(k): int(v) for k, v in df.fold.value_counts().sort_index().items()},
        in_E_all_one=bool((z["in_E"] == 1).all()),
        splits_equal_smolvla=split_same,
        vis_shape=list(V.shape), vis_dtype=str(V.dtype), vis_values_mismatch=n_mis, vis_padding_not_zero=n_pad,
        vis_with_nan=n_nan, vis_v0_not_call0=n_v0, A_P_nan=int(not np.isfinite(z["A"].astype(np.float32)).all()
                                                               or not np.isfinite(z["P"]).all()),
        v0_replicates=dict(n_scenes=len(vr), scenes_v0_bitidentical=int(vr.v0_bitidentical.sum()),
                           v0_maxdiff=float(vr.v0_maxdiff.max()), float16_spacing_at_6=f16_step,
                           scenes_img0_bitidentical=int(vr.img0_bitidentical.sum()), img0_maxdiff=int(vr.img0_maxdiff.max())))
    res["pass"] = bool(nA == N and nP == N and npad == N and lab_ok == N and cell_ok == N and task_ok == N
                       and fold_ok == N and res["n_fail"] == PD.N_FAIL and res["tasks_equal_smolvla_dataset"]
                       and set(res["folds_scenes"].values()) == {100} and set(res["folds_episodes"].values()) == {300}
                       and n_mis == 0 and n_pad == 0 and n_nan == 0 and n_v0 == 0 and res["A_P_nan"] == 0
                       and list(V.shape) == [N, PD.T_MAX, RD.V_SLOT_DIM]
                       and res["v0_replicates"]["v0_maxdiff"] <= f16_step)
    dump("dataset_check.json", res)
    if not res["pass"]:
        sys.exit("dataset check FAILED")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["dataset", "feats", "check"])
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    {"dataset": cmd_dataset, "feats": cmd_feats, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    main()
