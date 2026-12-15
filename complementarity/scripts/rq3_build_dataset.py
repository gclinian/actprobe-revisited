"""Build and verify the cached RQ3 inputs (pre-registration 5.1).

  # per-call A and P of the 3,000 L10 episodes -> $COMP_WORK/rq3/dataset.npz (+ checks json)
  $COMP_PY -B complementarity/scripts/rq3_build_dataset.py dataset --workers 8 --out-json $COMP_WORK/out/03_rq3_novision/dataset_check.json
  # image features of one encoder tag -> $COMP_WORK/rq3/vis_<tag>.npy (N, 25, 3072) float16, zero beyond L
  $COMP_PY -B complementarity/scripts/rq3_build_dataset.py feats --tag dinov3_vitb16 [--out-json <file>]
  # independent re-read and checks of the built feature file (+ call-0 spread within cells, descriptive)
  $COMP_PY -B complementarity/scripts/rq3_build_dataset.py feats-check --tag dinov3_vitb16 --out-json <dir>/vis_check.json
  # SYNTHETIC random image features for a dry run of the image path (never a result)
  $COMP_PY -B complementarity/scripts/rq3_build_dataset.py synthetic-feats --dst <scratch>/vis_SYNTHETIC.npy

Episode files: ONLY the episodes.jsonl of data/smolvla_nominal/campaign1_valid and campaign2_valid of the run directory
of parts 1-3 (read-only). A = row 0 of chunks_env (the executed row, see the campaign meta.json row_layout), checked
against the recorded per-step action array; P = call_state. Nothing from the simulator state enters the file.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):     # shared servers: cap BLAS threads
    os.environ.setdefault(_v, "4")

import argparse
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from comp import data as CD, pairs as CP, rq3_data as RD

CAMPAIGNS = ("campaign1_valid", "campaign2_valid")
EXEC_ROW = 0
ACTION_TOL = 1e-3     # float16 storage of chunks_env vs float32 executed action (|x| <= 1 -> rounding <= 2.5e-4)


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def episode_files() -> dict:
    root = CD.audit_root() / "data" / "smolvla_nominal"
    meta_rows = {}
    out = {}
    for camp in CAMPAIGNS:
        meta = json.loads((root / camp / "meta.json").read_text())
        meta_rows[camp] = meta.get("row_layout")
        with open(root / camp / "episodes.jsonl") as f:
            for line in f:
                r = json.loads(line)
                if r.get("error"):
                    continue
                if r["key"] in out:
                    raise RuntimeError(f"{r['key']} listed twice")
                out[r["key"]] = dict(path=str(root / camp / r["file"]), campaign=camp, success=bool(r["success"]),
                                     n_calls=int(r["n_calls"]), T=int(r["T"]))
    return out, meta_rows


def load_one(args):
    key, path = args
    with np.load(path, allow_pickle=False) as z:
        ch = z["chunks_env"]          # (n, 6, 50, 7) float16
        st = z["call_state"]          # (n, 8) float32
        act = z["action"]             # (T, 7) float32
        ct = z["call_t"]
        meta = json.loads(str(z["meta_json"]))
    n = ch.shape[0]
    T = act.shape[0]
    assert ch.shape[1:] == (6, 50, 7) and st.shape == (n, 8) and len(ct) == n, (key, ch.shape, st.shape)
    assert meta["key"] == key, (meta["key"], key)
    diffs = np.zeros(6)
    for i in range(n):
        lo = int(ct[i])
        hi = int(ct[i + 1]) if i + 1 < n else T
        k = hi - lo
        assert 1 <= k <= 10, (key, i, k)
        a = act[lo:hi].astype(np.float64)
        for r in range(6):
            diffs[r] = max(diffs[r], float(np.abs(ch[i, r, :k].astype(np.float64) - a).max()))
    m = min(n, RD.T_MAX)
    return dict(key=key, n=n, T=T, call_t_ok=bool(np.array_equal(ct, np.arange(n) * 10)),
                A=ch[:m, EXEC_ROW].reshape(m, -1).astype(np.float16), P=st[:m].astype(np.float32),
                row_maxdiff=diffs.tolist(), row_layout=meta.get("row_layout"))


def cmd_dataset(a):
    e = CD.episodes()
    fo = CD.folds()
    cl, g_task, tasks = CP.cells()
    cix = {g: i for i, g in enumerate(cl)}
    files, meta_rows = episode_files()
    for camp, rl in meta_rows.items():
        assert rl and "EXECUTED" in rl[EXEC_ROW], (camp, rl)
    missing = [k for k in e.key if k not in files]
    assert not missing, f"{len(missing)} episodes without a file, e.g. {missing[:2]}"
    jobs = [(k, files[k]["path"]) for k in e.key]
    log(f"reading {len(jobs)} episode files with {a.workers} workers")
    t0 = time.time()
    with Pool(a.workers) as pool:
        res = pool.map(load_one, jobs, chunksize=8)
    log(f"read in {time.time() - t0:.0f} s")
    N = len(e)
    A = np.zeros((N, RD.T_MAX, RD.A_DIM), np.float16)
    P = np.zeros((N, RD.T_MAX, RD.P_DIM), np.float32)
    L = np.zeros(N, np.int64)
    nc = np.zeros(N, np.int64)
    rows = np.zeros((N, 6))
    for i, r in enumerate(res):
        m = len(r["A"])
        A[i, :m], P[i, :m], L[i], nc[i] = r["A"], r["P"], m, r["n"]
        rows[i] = r["row_maxdiff"]
    tid = {t: j for j, t in enumerate(tasks)}
    fail = e.fail.to_numpy().astype(np.int64)
    checks = dict(
        n_episodes=N,
        campaigns=sorted({files[k]["campaign"] for k in e.key}),
        episodes_per_campaign={c: int(sum(files[k]["campaign"] == c for k in e.key)) for c in CAMPAIGNS},
        shapes=dict(A=list(A.shape), P=list(P.shape)),
        no_nan_A=bool(np.isfinite(A.astype(np.float32)).all()), no_nan_P=bool(np.isfinite(P).all()),
        n_calls_equal_table=bool(np.array_equal(nc, e.n_calls.to_numpy())),
        n_calls_equal_jsonl=bool(all(files[k]["n_calls"] == n for k, n in zip(e.key, nc))),
        L_min=int(L.min()), L_max=int(L.max()), n_calls_min=int(nc.min()),
        label_equals_table=bool(all((not files[k]["success"]) == bool(f) for k, f in zip(e.key, fail))),
        T_equals_table=bool(all(files[k]["T"] == t for k, t in zip(e.key, e.T_steps))),
        call_t_every_10=bool(all(r["call_t_ok"] for r in res)),
        executed_row=EXEC_ROW, row_layout=meta_rows[CAMPAIGNS[0]],
        row0_vs_action_maxdiff=float(rows[:, 0].max()),
        other_rows_vs_action_min_of_episode_maxdiff=[float(rows[:, r].min()) for r in range(1, 6)],
        episodes_where_row0_is_not_the_closest=int(sum(rows[i, 0] >= rows[i, 1:].min() for i in range(N)
                                                         if rows[i, 1:].min() > 0)),
        action_tol=ACTION_TOL,
        padding_zero=bool(all((A[i, L[i]:] == 0).all() and (P[i, L[i]:] == 0).all() for i in range(N))),
        n_fail=int(fail.sum()), n_in_E=int(e.in_E.sum()),
        folds={f"seen_{k}": int(sum(fo[x] == f"seen_{k}" for x in e.key)) for k in range(RD.N_FOLDS)},
    )
    checks["row0_ok"] = checks["row0_vs_action_maxdiff"] <= ACTION_TOL
    checks["pass"] = bool(all(checks[k] for k in ("no_nan_A", "no_nan_P", "n_calls_equal_table", "n_calls_equal_jsonl",
                                                   "label_equals_table", "T_equals_table", "call_t_every_10", "row0_ok",
                                                   "padding_zero")) and checks["L_min"] >= 1)
    out = Path(a.root) / "dataset.npz"
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(".dataset.tmp.npz")
    np.savez(tmp, keys=e.key.to_numpy().astype(str), stems=np.array([RD.episode_stem(k) for k in e.key]),
             A=A, P=P, L=L, n_calls=nc, fail=fail, task_id=np.array([tid[t] for t in e.task]), tasks=np.array(tasks),
             cell_id=np.array([cix[c] for c in e.cell]), fold=np.array([int(fo[k].split("_")[1]) for k in e.key]),
             in_E=e.in_E.to_numpy().astype(np.int64), seed=e.seed.to_numpy(), init=e.init.to_numpy())
    os.replace(tmp, out)
    # re-load and verify
    d = RD.load_dataset(out)
    assert d.N == N and np.array_equal(d.fail, fail) and np.array_equal(d.L, L)
    checks["file_bytes"] = out.stat().st_size
    log(json.dumps(checks, indent=1))
    if a.out_json:
        Path(a.out_json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out_json).write_text(json.dumps(checks, indent=1))
    if not checks["pass"]:
        sys.exit("dataset checks FAILED")


def cmd_feats(a):
    d = RD.load_dataset(Path(a.root) / "dataset.npz")
    src = Path(a.feats_dir) if a.feats_dir else RD.work_dir() / "feats" / a.tag
    stems = [RD.episode_stem(k) for k in d.keys]
    missing = [s for s in stems if not (src / f"{s}.npz").exists()]
    if missing:
        sys.exit(f"{len(missing)} feature files missing in {src.name}/ (e.g. {missing[0]}); not building")
    dst = RD.vis_path(a.tag, Path(a.root))
    tmp = dst.with_name(f".{dst.stem}.tmp.npy")
    V = np.lib.format.open_memmap(tmp, mode="w+", dtype=np.float16, shape=(d.N, RD.T_MAX, RD.V_SLOT_DIM))
    bad = []
    for i, s in enumerate(stems):
        with np.load(src / f"{s}.npz", allow_pickle=False) as z:
            n = int(d.L[i])
            ok = (str(z["key"]) == d.keys[i] if "key" in z.files else True) and \
                np.array_equal(z["call_idx"], np.arange(len(z["call_idx"]))) and len(z["call_idx"]) == n
            x = np.concatenate([z[p] for p in RD.FEAT_PARTS], axis=1)
        if not ok or x.shape != (n, RD.V_SLOT_DIM) or not np.isfinite(x.astype(np.float32)).all():
            bad.append(s)
            continue
        V[i, :n] = x.astype(np.float16)
        V[i, n:] = 0
    V.flush()
    del V
    chk = dict(tag=a.tag, n_episodes=d.N, n_bad=len(bad), bad=bad[:20], shape=[d.N, RD.T_MAX, RD.V_SLOT_DIM])
    if bad:
        tmp.unlink()
        log(json.dumps(chk))
        sys.exit("feature checks FAILED")
    os.replace(tmp, dst)
    chk["file_bytes"] = dst.stat().st_size
    log(json.dumps(chk))
    if a.out_json:
        Path(a.out_json).write_text(json.dumps(chk, indent=1))


def cmd_feats_check(a):
    """Independent re-read of vis_<tag>.npy against the per-episode feature files: shapes, exact values, zero padding,
    no NaN, the V0 slot the models read (vis[:, 0]) equals the call-0 features, calls per episode = min(n_calls, 25).
    Descriptive: spread of the call-0 features (V0) between the replicates of one cell, per task (the replicates of a
    cell start from the same initial state; a spread means the scene still moves at call 0)."""
    import pandas as pd
    d = RD.load_dataset(Path(a.root) / "dataset.npz", RD.vis_path(a.tag, Path(a.root)), mmap_vis=True)
    V = d.V
    src = Path(a.feats_dir) if a.feats_dir else RD.work_dir() / "feats" / a.tag
    n_mismatch, n_pad_bad, n_nan, n_v0_bad, n_len_bad, encs = 0, 0, 0, 0, 0, set()
    for i, k in enumerate(d.keys):
        with np.load(src / f"{RD.episode_stem(k)}.npz", allow_pickle=False) as z:
            x = np.concatenate([z[p] for p in RD.FEAT_PARTS], axis=1)
            assert str(z["key"]) == k
            encs.add(str(z["encoder"]) if "encoder" in z.files else "?")
        n = int(d.L[i])
        v = np.asarray(V[i])
        n_len_bad += int(x.shape[0] != min(int(d.n_calls[i]), RD.T_MAX))
        n_mismatch += int(not np.array_equal(v[:n], x.astype(np.float16)))
        n_pad_bad += int(np.any(v[n:] != 0))
        n_nan += int(not np.isfinite(v.astype(np.float32)).all())
        n_v0_bad += int(not np.array_equal(v[0], x[0].astype(np.float16)))
    Lc = np.minimum(d.n_calls, RD.T_MAX)
    # call-0 spread within a cell vs between cells of the same task (cosine distance of the 4 parts, mean)
    v0 = np.asarray(V[:, 0], np.float32)
    v0n = v0.reshape(d.N, 4, 768)
    v0n = v0n / np.linalg.norm(v0n, axis=-1, keepdims=True)
    rows = []
    for t in range(d.n_tasks):
        idx = np.flatnonzero(d.task_id == t)
        within, between = [], []
        cells = np.unique(d.cell_id[idx])
        for cc in cells:
            ii = idx[d.cell_id[idx] == cc]
            for p in range(len(ii)):
                for q in range(p + 1, len(ii)):
                    within.append(1 - float((v0n[ii[p]] * v0n[ii[q]]).sum(-1).mean()))
        rng = np.random.default_rng(t)
        for _ in range(500):
            p, q = rng.choice(idx, 2, replace=False)
            if d.cell_id[p] != d.cell_id[q]:
                between.append(1 - float((v0n[p] * v0n[q]).sum(-1).mean()))
        same = [bool(np.array_equal(V[ii[0], 0], V[j, 0])) for cc in cells
                for ii in [idx[d.cell_id[idx] == cc]] for j in ii[1:]]
        rows.append(dict(task=str(d.tasks[t]), n_cells=len(cells), v0_within_cell_cosdist_median=float(np.median(within)),
                         v0_within_cell_cosdist_max=float(np.max(within)),
                         v0_between_cell_cosdist_median=float(np.median(between)),
                         frac_replicates_v0_bitidentical_to_first=float(np.mean(same))))
    chk = dict(tag=a.tag, encoders=sorted(encs), shape=list(V.shape), dtype=str(V.dtype),
               n_values_mismatch=n_mismatch, n_padding_not_zero=n_pad_bad, n_with_nan=n_nan,
               n_v0_not_call0=n_v0_bad, n_calls_stored_not_min_ncalls_25=n_len_bad,
               calls_per_episode=dict(min=int(Lc.min()), max=int(Lc.max()), n_eq_25=int((Lc == 25).sum()),
                                      n_ge_13=int((Lc >= 13).sum()), histogram={int(k): int(v) for k, v in
                                                                                 zip(*np.unique(Lc, return_counts=True))}),
               feature_dim_sd_min=float(np.asarray(V[:, 0], np.float32).std(0).min()))
    chk["pass"] = bool(n_mismatch == 0 and n_pad_bad == 0 and n_nan == 0 and n_v0_bad == 0 and n_len_bad == 0
                       and list(V.shape) == [d.N, RD.T_MAX, RD.V_SLOT_DIM])
    log(json.dumps(chk, indent=1))
    out = Path(a.out_json)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(chk, indent=1))
    pd.DataFrame(rows).to_csv(out.with_name("vis_v0_spread_by_task.csv"), index=False)
    print(pd.DataFrame(rows).to_string())
    if not chk["pass"]:
        sys.exit("feature checks FAILED")


def cmd_synthetic(a):
    """Random N(0,1) features with the real shape and padding (SYNTHETIC; for the dry run only)."""
    d = RD.load_dataset(Path(a.root) / "dataset.npz")
    dst = Path(a.dst)
    assert "SYNTHETIC" in dst.name, "synthetic feature files must carry SYNTHETIC in their name"
    dst.parent.mkdir(parents=True, exist_ok=True)
    V = np.lib.format.open_memmap(dst, mode="w+", dtype=np.float16, shape=(d.N, RD.T_MAX, RD.V_SLOT_DIM))
    rng = np.random.default_rng(0)
    for i in range(d.N):
        n = int(d.L[i])
        V[i, :n] = rng.standard_normal((n, RD.V_SLOT_DIM), dtype=np.float32).astype(np.float16)
        V[i, n:] = 0
    V.flush()
    log(f"wrote SYNTHETIC features {dst} ({dst.stat().st_size / 1e6:.0f} MB)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["dataset", "feats", "feats-check", "synthetic-feats"])
    ap.add_argument("--root", default=str(RD.default_root()))
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--tag", default="dinov3_vitb16")
    ap.add_argument("--feats-dir", default=None)
    ap.add_argument("--dst", default=None)
    ap.add_argument("--out-json", default=None)
    a = ap.parse_args()
    {"dataset": cmd_dataset, "feats": cmd_feats, "feats-check": cmd_feats_check, "synthetic-feats": cmd_synthetic}[a.cmd](a)


if __name__ == "__main__":
    main()
