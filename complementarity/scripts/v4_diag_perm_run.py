"""V4 diagnostics, track B (POST HOC, EXPLORATORY): repeated within-task label permutations of E1.
Specification: docs/plan/PLAN_1223_V4_DIAG.md sections 4.1, 4.2, 4.3, 4.6.

One replicate r = the 240 E1 fits of the perm label scheme: arms hybrid and bce0, groups M4 and M7, folds 0-4, training
seeds 0-2, the four grid configurations, c = 25. Everything is as in 'v4_run.py train' (same training function
comp.v4_train.fit_v4, pair pools, pair schedules, seeds, grid, max epochs, early stopping, validation-BCE selection, 4
workers on one GPU, setup_torch(1)). The only difference is the fit labels:
  r = 0   comp.v4_train.fit_labels_v4(d, sp, "perm", seed), unchanged (rng [20261220, fold, seed]) = the E1 labels;
  r >= 1  the same perm branch (train and validation permuted separately within task, same loop order) with
          rng = np.random.default_rng([20261224, r, fold, seed]).
The four conditions of one (r, fold, seed) share one label vector (y_fit_sha in the meta).

This module only ADDS code: comp.* and complementarity/scripts/v4_run.py are imported and never modified.

  source <mirror>/complementarity/env.sh; P="nice -n 10 $COMP_PY -B"
  export CUDA_VISIBLE_DEVICES=<i>     # the GPU picked by tools/gpu_status.sh; never an excluded one
  $P complementarity/scripts/v4_diag_perm_run.py train --rep 0 --workers 4
  # r = 0 against the stored E1 models (CPU): permutations/r0_check.json
  CUDA_VISIBLE_DEVICES="" $P complementarity/scripts/v4_diag_perm_run.py check0
  # labels and pair pools of r = 0..50 (CPU): permutations/label_checks.json, permutations/pool_by_true_outcome.csv
  CUDA_VISIBLE_DEVICES="" $P complementarity/scripts/v4_diag_perm_run.py labelcheck --reps 0-50

Model files: $COMP_WORK/v4/diag/perm/r<rr>/models/<arm>-perm-<group>-c25-f<fold>-s<seed>-<cfg>.npz with meta (json
string; E1 meta plus replicate, label_rng_seed, written_at), percall (3000, 25) float32 sigmoid scores NaN beyond L,
part (3000,) int8, keys_sha. No .pt file (no weights are kept). Resumable: finished models are skipped. A STOP file in
the replicate directory, in $COMP_WORK/v4/diag/perm/ or in $COMP_WORK ends every worker after its current model.
This script never evaluates test pairs; the 'percall' arrays are written, not read, by 'train'.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v4_run as VR  # noqa: E402  (sets the thread limits from --threads at import, as v4_run does)

import argparse  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

from comp import rq3_data as RD, rq3_train as RT, v4_train as V4  # noqa: E402

C = V4.C_V4
REP_SEED = 20261224            # replicate r >= 1: default_rng([REP_SEED, r, fold, seed])
N_PER_REP = 240
ARMS = ("hybrid", "bce0")
GROUPS = ("M4", "M7")
log = VR.log


def label_rng_seed(r: int, fold: int, seed: int) -> list:
    return [V4.PERM_SEED, fold, seed] if r == 0 else [REP_SEED, r, fold, seed]


def perm_labels(d: RD.Data, sp: RD.Split, r: int, seed: int) -> np.ndarray:
    """Fit labels of replicate r (1 = failure, NaN on every test episode)."""
    if r == 0:
        return V4.fit_labels_v4(d, sp, "perm", seed)
    # verbatim the perm branch of comp.v4_train.fit_labels_v4, only the rng differs
    y_true = RD.fit_labels(d, sp)
    y = y_true.copy()
    rng = np.random.default_rng(label_rng_seed(r, sp.fold, seed))
    for part in (sp.train, sp.val):
        for t in range(d.n_tasks):
            idx = np.sort(part[d.task_id[part] == t])
            y[idx] = y_true[rng.permutation(idx)]
    assert np.isnan(y[sp.test]).all()
    return y


class RepCtx(VR.Ctx):
    """v4_run.Ctx with the labels of replicate r (pools and schedules are built from them by the inherited code)."""

    def __init__(self, d: RD.Data, r: int):
        super().__init__(d)
        self.r = r

    def labels(self, scheme, fold, seed):
        assert scheme == "perm", scheme
        k = (scheme, fold, seed)
        if k not in self._y:
            self._y[k] = perm_labels(self.d, self.splits[fold], self.r, seed)
        return self._y[k]


def perm_root(a) -> Path:
    return Path(a.root)


def rep_dir(a, r: int) -> Path:
    return perm_root(a) / f"r{r:02d}"


def all_jobs() -> list:
    """Order: arm -> group -> fold -> seed -> configuration (as v4_run.all_jobs with labels = perm)."""
    jobs = []
    for arm in ARMS:
        for g in GROUPS:
            for f in range(RD.N_FOLDS):
                for s in (0, 1, 2):
                    for cfg in RT.probe_configs("lstm"):
                        jobs.append(dict(arm=arm, labels="perm", group=g, c=C, fold=f, seed=s, cfg=cfg,
                                         id=VR.model_id(arm, "perm", g, f, s, cfg)))
    assert len(jobs) == N_PER_REP
    return jobs


def stop_requested(a, r: int) -> bool:
    cands = [rep_dir(a, r) / "STOP", perm_root(a) / "STOP"]
    if os.environ.get("COMP_WORK"):
        cands.append(Path(os.environ["COMP_WORK"]) / "STOP")
    return any(p.exists() for p in cands)


def git_commit() -> str:
    try:
        return subprocess.run(["git", "-C", str(Path(__file__).resolve().parent), "rev-parse", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def run_config(a, r: int) -> dict:
    """r<rr>/run.json pins the settings of one replicate; a resumed run with other settings stops."""
    cur = dict(replicate=r, label_scheme="perm", label_rng=("[20261220, fold, seed] (E1)" if r == 0 else
                                                            f"[{REP_SEED}, {r}, fold, seed]"),
               max_epochs=a.max_epochs, split_seed=RD.SPLIT_SEED, dataset="dataset.npz", c=C, lam=V4.LAMBDA,
               pair_seed=V4.PAIR_SEED, pairs_per_step=V4.PAIRS_PER_STEP, vis_file=Path(VR.vis_file(a)).name,
               arms=list(ARMS), groups=list(GROUPS), folds=list(range(RD.N_FOLDS)), seeds=[0, 1, 2],
               configs=RT.probe_configs("lstm"), n_models=N_PER_REP, workers=a.workers, threads=a.threads)
    p = rep_dir(a, r) / "run.json"
    launch = dict(started=time.strftime("%Y-%m-%d %H:%M:%S"), started_unix=time.time(), commit=git_commit(),
                  cuda_visible_devices=os.environ.get("CUDA_VISIBLE_DEVICES"))
    if p.exists():
        old = json.loads(p.read_text())
        for k, v in cur.items():
            if old.get(k) != v:
                sys.exit(f"{k} = {v!r} differs from {p} ({old.get(k)!r})")
        old.setdefault("launches", []).append(launch)
        VR.write_json(p, old)
        return old
    cur["launches"] = [launch]
    VR.write_json(p, cur)
    return cur


def do_train_worker(a, r: int, jobs: list) -> None:
    """Same steps as v4_run.do_train_worker; differences: labels of replicate r, no .pt file, three meta fields more."""
    import torch
    from threadpoolctl import threadpool_limits
    threadpool_limits(a.threads)
    RT.setup_torch(a.threads)
    rd = rep_dir(a, r)
    md = rd / "models"
    md.mkdir(parents=True, exist_ok=True)
    todo = [j for j in jobs if not (md / f"{j['id']}.npz").exists()]
    t_start = time.time()
    VR.write_json(rd / "timing" / f"worker{a.worker_id}_{int(t_start)}.json",
                  dict(worker=a.worker_id, workers=a.workers, start_unix=t_start, n_jobs=len(jobs), n_todo=len(todo),
                       start=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t_start))))
    log(f"r{r:02d} worker {a.worker_id}/{a.workers}: {len(jobs)} jobs, {len(todo)} to do")
    if not todo:
        return
    need_vis = any(RD.needs_vision(j["group"]) for j in todo)
    vis = VR.vis_file(a)
    d = RD.load_dataset(Path(a.rq3_root) / "dataset.npz", vis if need_vis else None, mmap_vis=False)
    device = VR.pick_device(a)
    dd = RT.DevData(d, device, need_vis)
    ctx = RepCtx(d, r)
    grid = {g["cfg"]: g for g in RT.grid_configs()}
    allidx = np.arange(d.N)
    gpu = torch.cuda.get_device_name(0) if device == "cuda" else None
    for j in todo:
        if stop_requested(a, r):
            log("STOP file found; exiting")
            return
        out = md / f"{j['id']}.npz"
        if out.exists():
            continue
        sp = ctx.splits[j["fold"]]
        y_fit = ctx.labels(j["labels"], j["fold"], j["seed"])
        sch = ctx.schedule(j["arm"], j["labels"], j["fold"], j["seed"])
        vpool = ctx.pool(j["labels"], j["fold"], j["seed"], "val")
        tpool = ctx.pool(j["labels"], j["fold"], j["seed"], "train")
        g = grid[j["cfg"]]
        lam = V4.ARM_LAMBDA[j["arm"]]
        meta = dict(j, lam=lam, vis=Path(vis).name if RD.needs_vision(j["group"]) else None,
                    slots=[list(x) for x in RD.GROUPS[j["group"]]], n_train=len(sp.train), n_val=len(sp.val),
                    n_test=len(sp.test), device=device, host_gpu=gpu, torch=torch.__version__,
                    y_fit_sum=float(np.nansum(y_fit)), y_fit_sha=V4.y_fit_sha(y_fit),
                    pool_train_scenes=int(len(tpool.cells)), pool_train_pairs=tpool.n_pairs,
                    pool_val_scenes=int(len(vpool.cells)), pool_val_pairs=vpool.n_pairs,
                    sched_sha1=sch.sha1(a.max_epochs) if sch is not None else "",
                    sched_sha1_epochs=a.max_epochs if sch is not None else 0,
                    replicate=r, label_rng_seed=label_rng_seed(r, j["fold"], j["seed"]),
                    cuda_visible_devices=os.environ.get("CUDA_VISIBLE_DEVICES"))
        model, info = V4.fit_v4(dd, d, sp, y_fit, j["group"], C, g["lr"], g["wd"], j["seed"], lam=lam, schedule=sch,
                                val_pool=vpool, max_epochs=a.max_epochs)
        meta.update(info, lr=g["lr"], wd=g["wd"])
        t1 = time.time()
        pc = RT.score_lstm(model, dd, j["group"], allidx, C)
        meta["score_time_s"] = time.time() - t1
        meta["written_at"] = time.time()
        VR.save_npz(out, meta=np.array(json.dumps(meta)), percall=pc.astype(np.float32), part=sp.part(d.N),
                    keys_sha=np.array(RD.keys_sha(d.keys)))
        log(f"r{r:02d} {j['id']}: val {info['val_loss']:.4f} best ep {info['best_epoch']} / {info['epochs_run']} "
            f"{info['train_time_s']:.1f} s")


def cmd_train(a):
    r = a.rep
    jobs = all_jobs()
    if a.worker_id is None:
        run_config(a, r)
        md = rep_dir(a, r) / "models"
        done = sum((md / f"{j['id']}.npz").exists() for j in jobs)
        log(f"r{r:02d}: {len(jobs)} jobs, {done} already done; workers {a.workers}")
        if a.workers <= 1:
            a.worker_id, a.workers = 0, 1
            do_train_worker(a, r, jobs)
            return
        procs = [subprocess.Popen([sys.executable, "-B", __file__] + sys.argv[1:] + ["--worker-id", str(i)])
                 for i in range(a.workers)]
        rc = [p.wait() for p in procs]
        log(f"r{r:02d}: workers finished, return codes {rc}")
        if any(rc):
            sys.exit(1)
        return
    do_train_worker(a, r, jobs[a.worker_id::a.workers])


def cmd_status(a):
    """Prints 'complete' when the 240 npz files of replicate --rep exist (used by tools/v4_diag_perm_driver.sh)."""
    md = rep_dir(a, a.rep) / "models"
    n = sum((md / f"{j['id']}.npz").exists() for j in all_jobs())
    print(f"r{a.rep:02d} {n}/{N_PER_REP} {'complete' if n == N_PER_REP else 'incomplete'}")


# ----------------------------------------------------------------------------------------------------------------
def cmd_check0(a):
    """Replicate 0 against the stored E1 perm models, bit for bit. Reads no test pair and computes no AUROC."""
    md = rep_dir(a, 0) / "models"
    e1 = Path(a.e1_root) / "models"
    rows, n_bit, worst = [], 0, 0.0
    fields = ("val_loss", "best_epoch", "epochs_run", "history", "y_fit_sha", "sched_sha1", "val_rank_history",
              "seed_int", "init_sha1", "lr", "wd", "lam")
    written, gpus, cvd = [], set(), set()
    for j in all_jobs():
        pn, po = md / f"{j['id']}.npz", e1 / f"{j['id']}.npz"
        if not pn.exists():
            rows.append(dict(id=j["id"], present=False))
            continue
        with np.load(pn, allow_pickle=False) as z:
            mn, xn, partn, kn = json.loads(str(z["meta"])), z["percall"], z["part"], str(z["keys_sha"])
        with np.load(po, allow_pickle=False) as z:
            mo, xo, parto, ko = json.loads(str(z["meta"])), z["percall"], z["part"], str(z["keys_sha"])
        written.append(mn["written_at"])
        gpus.add(mn["host_gpu"])
        cvd.add(mn.get("cuda_visible_devices"))
        bit = bool(np.array_equal(xn, xo, equal_nan=True))
        nan_eq = bool(np.array_equal(np.isnan(xn), np.isnan(xo)))
        dmax = float(np.nanmax(np.abs(xn.astype(np.float64) - xo.astype(np.float64)))) if nan_eq else float("nan")
        row = dict(id=j["id"], present=True, percall_bitwise=bit, nan_pattern_equal=nan_eq, max_abs_diff=dmax,
                   part_equal=bool(np.array_equal(partn, parto)), keys_sha_equal=kn == ko)
        for k in fields:
            row[f"{k}_equal"] = (mn.get(k) == mo.get(k)) if k in mo else None
        row["all_equal"] = bool(bit and row["part_equal"] and row["keys_sha_equal"]
                                and all(row[f"{k}_equal"] is not False for k in fields))
        n_bit += bit
        worst = max(worst, dmax) if np.isfinite(dmax) else worst
        rows.append(row)
    # timing: first worker start of the launches -> last model written
    starts = []
    for p in sorted((rep_dir(a, 0) / "timing").glob("worker*.json")):
        starts.append(json.loads(p.read_text())["start_unix"])
    rc = json.loads((rep_dir(a, 0) / "run.json").read_text())
    pres = [r_ for r_ in rows if r_["present"]]
    res = dict(
        status="post hoc, exploratory (PLAN_1223_V4_DIAG section 4.2 step 1); no test number is computed here",
        n_expected=N_PER_REP, n_compared=len(pres), n_percall_bitwise_equal=int(n_bit),
        n_all_fields_equal=int(sum(r_["all_equal"] for r_ in pres)),
        max_abs_percall_diff=worst,
        fields_compared=["percall (equal_nan)", "part", "keys_sha"] + list(fields),
        mismatches=[r_ for r_ in pres if not r_["all_equal"]],
        n_launches=len(rc.get("launches", [])), n_worker_starts=len(starts),
        T_seconds=(max(written) - min(starts)) if written and starts else None,
        start=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(min(starts))) if starts else None,
        end=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(max(written))) if written else None,
        T_definition="wall time from the first worker start to the last model written (meta written_at)",
        timezone=time.strftime("%Z"), gpu_models=sorted(gpus), cuda_visible_devices=sorted(map(str, cvd)),
        workers=rc["workers"], threads=rc["threads"], commits=sorted({x["commit"] for x in rc["launches"]}),
        sum_train_time_s=float(sum(json.loads(str(np.load(md / f"{j['id']}.npz")["meta"]))["train_time_s"]
                                   for j in all_jobs() if (md / f"{j['id']}.npz").exists())),
        e1_root="$COMP_WORK/v4/e1/models (read only)")
    res["passed"] = bool(res["n_compared"] == N_PER_REP and res["n_all_fields_equal"] == N_PER_REP)
    out = Path(a.out) / "permutations"
    VR.write_json(out / "r0_check.json", res)
    print(json.dumps({k: v for k, v in res.items() if k != "mismatches"}, indent=1))
    print(f"mismatches: {len(res['mismatches'])}")


# ----------------------------------------------------------------------------------------------------------------
def parse_reps(s: str) -> list:
    if "-" in s:
        lo, hi = s.split("-")
        return list(range(int(lo), int(hi) + 1))
    return VR.ints(s)


def cmd_labelcheck(a):
    """Section 4.6 on the labels and pair pools of replicates --reps (CPU, no model, no test label, no test pair).
    Writes permutations/label_checks.json and permutations/pool_by_true_outcome.csv."""
    import pandas as pd
    reps = parse_reps(a.reps)
    d = RD.load_dataset(Path(a.rq3_root) / "dataset.npz")
    splits = {f: RD.make_split(d, f) for f in range(RD.N_FOLDS)}
    res = dict(status="post hoc, exploratory (PLAN_1223_V4_DIAG section 4.6); labels and pools only, no model, "
                      "no test label and no test pair is read", reps=[min(reps), max(reps)], folds={}, passed=True)
    pool_rows = []
    for f in range(RD.N_FOLDS):
        sp = splits[f]
        y_true = RD.fit_labels(d, sp)
        test_cells = set(sp.test_cells.tolist())
        fr = dict(y_fit_sha={}, checks={}, excluded_by_real_episode_filters={}, bce_mask_L={})
        # filters of the pair pool that use properties of the real episode (labels play no part here)
        for part, idx in (("train", sp.train), ("val", sp.val)):
            yt = y_true[idx]
            notE = d.in_E[idx] != 1
            short = d.n_calls[idx] < V4.POOL_MIN_CALLS
            ex = notE | short
            fr["excluded_by_real_episode_filters"][part] = dict(
                n_part=int(len(idx)), n_true_fail=int((yt == 1).sum()), n_true_succ=int((yt == 0).sum()),
                excluded_any_fail=int((ex & (yt == 1)).sum()), excluded_any_succ=int((ex & (yt == 0)).sum()),
                excluded_not_in_E_fail=int((notE & (yt == 1)).sum()), excluded_not_in_E_succ=int((notE & (yt == 0)).sum()),
                excluded_n_calls_lt25_fail=int((short & (yt == 1)).sum()),
                excluded_n_calls_lt25_succ=int((short & (yt == 0)).sum()),
                excluded_n_calls_lt25_only_fail=int((short & ~notE & (yt == 1)).sum()),
                excluded_n_calls_lt25_only_succ=int((short & ~notE & (yt == 0)).sum()))
            # BCE mask: L = min(n_calls, 25) calls per episode enter the BCE (a real-episode property)
            L = d.L[idx]
            fr["bce_mask_L"][part] = {
                k: dict(n=int(m.sum()), mean_L=float(L[m].mean()) if m.any() else None,
                        n_L_lt25=int((L[m] < C).sum()), calls_in_bce=int(L[m].sum()))
                for k, m in (("true_fail", yt == 1), ("true_succ", yt == 0))}
        shas = {}
        ok = dict(fail_counts_per_part_task_unchanged=True, test_labels_nan=True, differs_from_true=True,
                  differs_from_every_other_r=True, pools_outside_test=True, pool_rows_in_part=True)
        for s in (0, 1, 2):
            ys = {}
            for r in reps:
                y = perm_labels(d, sp, r, s)
                ys[r] = y
                ok["test_labels_nan"] &= bool(np.isnan(y[sp.test]).all())
                for part in (sp.train, sp.val):
                    for t in range(d.n_tasks):
                        m = part[d.task_id[part] == t]
                        ok["fail_counts_per_part_task_unchanged"] &= int(y[m].sum()) == int(y_true[m].sum())
                fit = np.concatenate([sp.train, sp.val])
                ok["differs_from_true"] &= bool((y[fit] != y_true[fit]).any())
                shas[f"r{r:02d}-s{s}"] = V4.y_fit_sha(y)
                for part in ("train", "val"):
                    pool = V4.build_pool(d, sp, y, part)
                    ok["pools_outside_test"] &= not (set(pool.cells.tolist()) & test_cells)
                    prow = pool.rows()
                    ok["pool_rows_in_part"] &= bool(np.isin(prow, sp.train if part == "train" else sp.val).all())
                    Fr = np.concatenate(pool.F) if len(pool.cells) else np.zeros(0, np.int64)
                    Sr = np.concatenate(pool.S) if len(pool.cells) else np.zeros(0, np.int64)
                    # pairs by true outcome of the (perm-label failure, perm-label success) members
                    pf = np.zeros((2, 2), np.int64)
                    for Fc, Sc in zip(pool.F, pool.S):
                        a1 = np.bincount(y_true[Fc].astype(int), minlength=2)
                        b1 = np.bincount(y_true[Sc].astype(int), minlength=2)
                        pf += np.outer(a1, b1)
                    pool_rows.append(dict(
                        r=r, fold=f, seed=s, part=part, n_scenes=int(len(pool.cells)), n_pairs=pool.n_pairs,
                        n_eps=int(len(prow)), n_eps_true_fail=int((y_true[prow] == 1).sum()),
                        n_eps_true_succ=int((y_true[prow] == 0).sum()),
                        permF_true_fail=int((y_true[Fr] == 1).sum()), permF_true_succ=int((y_true[Fr] == 0).sum()),
                        permS_true_fail=int((y_true[Sr] == 1).sum()), permS_true_succ=int((y_true[Sr] == 0).sum()),
                        pairs_Ftruefail_Struesucc=int(pf[1, 0]), pairs_Ftruefail_Struefail=int(pf[1, 1]),
                        pairs_Ftruesucc_Struesucc=int(pf[0, 0]), pairs_Ftruesucc_Struefail=int(pf[0, 1])))
            # labels differ between replicates (same fold and seed)
            keys = sorted(ys)
            for i_, r1 in enumerate(keys):
                for r2 in keys[i_ + 1:]:
                    if np.array_equal(ys[r1], ys[r2], equal_nan=True):
                        ok["differs_from_every_other_r"] = False
        fr["y_fit_sha"] = shas
        fr["checks"] = {k: bool(v) for k, v in ok.items()}
        fr["passed"] = all(fr["checks"].values())
        res["folds"][f] = fr
        res["passed"] &= fr["passed"]
    df = pd.DataFrame(pool_rows)
    # r = 0 exactly; r >= 1 mean, min and max over replicates, per fold, seed and part
    num = [c for c in df.columns if c not in ("r", "fold", "seed", "part")]
    r0 = df[df.r == 0].assign(stat="r0_exact")
    rest = df[df.r >= 1]
    summ = []
    if len(rest):
        g = rest.groupby(["fold", "seed", "part"])[num]
        for stat, x in (("r1plus_mean", g.mean()), ("r1plus_min", g.min()), ("r1plus_max", g.max())):
            summ.append(x.reset_index().assign(stat=stat))
    out_df = pd.concat([r0.drop(columns="r")] + summ, ignore_index=True)
    out_df = out_df[["stat", "fold", "seed", "part"] + num].sort_values(["fold", "seed", "part", "stat"])
    out = Path(a.out) / "permutations"
    out.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(out / "pool_by_true_outcome.csv", index=False, float_format="%.6g")
    # code facts (read from the code, recorded with the data checks)
    res["code_facts"] = dict(
        pool_filters=("comp.v4_train.build_pool: episode in the part (train or val), in_E == 1, n_calls >= 25 (real "
                      "episode properties, label-free); then per scene, fit label 1 -> F, 0 -> S; scenes with both"),
        bce_mask="comp.rq3_train.DevData.inputs: call t enters the BCE iff t < L = min(n_calls, 25) (real episode length)",
        selection=("comp.v4_train.fit_v4: early stopping and best epoch on rq3_train.eval_loss(sp.val, fit labels); "
                   "v4_eval.select: configuration with the smallest meta val_loss (ties by name). Both use only the "
                   "(permuted) validation labels; test labels are NaN in y_fit and asserted NaN in fit_v4"),
        test_in_training=("fit_v4 asserts sp.train, sp.val, pool rows and validation pairs are outside the test scenes "
                          "(Split.assert_fit_indices); test rows appear only in score_lstm after training"))
    res["seed_rule"] = dict(r0="[20261220, fold, seed] (E1, comp.v4_train.PERM_SEED)", r_ge_1=f"[{REP_SEED}, r, fold, seed]")
    VR.write_json(out / "label_checks.json", res)
    print(json.dumps({f: v["checks"] for f, v in res["folds"].items()}, indent=1))
    print("passed", res["passed"])
    if not res["passed"]:
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["train", "status", "check0", "labelcheck"])
    ap.add_argument("--rep", type=int, default=0)
    ap.add_argument("--reps", default="0-50", help="labelcheck: replicates, e.g. 0-50")
    ap.add_argument("--root", default=None, help="default $COMP_WORK/v4/diag/perm")
    ap.add_argument("--e1-root", default=None, help="default $COMP_WORK/v4/e1 (read only)")
    ap.add_argument("--out", default=None, help="default $COMP_WORK/out/final_1223_v4/diagnostics")
    ap.add_argument("--rq3-root", default=None, help="default $COMP_WORK/rq3 (read only)")
    ap.add_argument("--feats", default="dinov3_vitb16")
    ap.add_argument("--max-epochs", type=int, default=RT.MAX_EPOCHS)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--worker-id", type=int, default=None)
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--cpu", action="store_true")
    a = ap.parse_args()
    w = RD.work_dir()
    a.root = a.root or str(w / "v4" / "diag" / "perm")
    a.e1_root = a.e1_root or str(w / "v4" / "e1")
    a.out = a.out or str(w / "out" / "final_1223_v4" / "diagnostics")
    a.rq3_root = a.rq3_root or str(RD.default_root())
    {"train": cmd_train, "status": cmd_status, "check0": cmd_check0, "labelcheck": cmd_labelcheck}[a.cmd](a)


if __name__ == "__main__":
    main()
