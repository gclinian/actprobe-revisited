"""V4 experiment E1 (EXPLORATORY) runner: pair pools, training of every (arm, label scheme, group, fold, seed, grid
configuration), and the GPU part of check C1. Specification: docs/plan/PLAN_1223_V4.md sections 2, 3, 5, 6.

Arms: bce0 (lambda = 0, = rq3_train.fit_lstm), hybrid (BCE + 0.5 R, all draws), ssc (same-scene ranking on the
re-pairable subset), stc (same-task, different-scene ranking on the same subset). Label schemes: true, perm (within-task
permutation), bern (Bernoulli). Cutoff c = 25 only.

Resumable: one result file per trained model under $COMP_WORK/v4/e1/models/; finished models are skipped. A STOP file
in $COMP_WORK/v4/e1/ or $COMP_WORK ends every worker after its current model.

  source <mirror>/complementarity/env.sh; P="nice -n 10 $COMP_PY -B"
  # pair pools, dropped share of the re-pairing, check C3 (CPU)
  CUDA_VISIBLE_DEVICES="" $P complementarity/scripts/v4_run.py pools
  # training (GPU picked by tools/gpu_status.sh; RTX 3090 for every V4 LSTM)
  export CUDA_VISIBLE_DEVICES=<i>
  $P complementarity/scripts/v4_run.py train --arms hybrid --labels true --groups M4,M6,M7 --workers 4
  # C1 (ii): compare the lambda = 0 models of fold 0, seed 0 (M4, M7, four configurations) with the stored ones
  $P complementarity/scripts/v4_run.py c1gpu

Model files ($COMP_WORK/v4/e1/models/<id>.npz, id = <arm>-<labels>-<group>-c25-f<fold>-s<seed>-<cfg>):
  meta (json string), percall (3000, 25) float32 sigmoid scores NaN beyond L, part (3000,) int8 (0 train, 1 val, 2 test),
  keys_sha (rq3_data.keys_sha of the episode order); <id>.pt = state dict + dims + meta.
"""
from __future__ import annotations

import os
import sys


def _limit_threads() -> None:
    n = "1"
    if "--threads" in sys.argv:
        n = sys.argv[sys.argv.index("--threads") + 1]
    for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS",
              "VECLIB_MAXIMUM_THREADS"):
        os.environ[v] = n


_limit_threads()

import argparse  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

from comp import rq3_data as RD, rq3_train as RT, v4_train as V4  # noqa: E402

C = V4.C_V4


def log(msg):
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}", flush=True)


def ints(s):
    return [int(x) for x in str(s).split(",") if x != ""]


def strs(s):
    return [x for x in str(s).split(",") if x]


def e1_root(a) -> Path:
    return Path(a.root)


def out_dir(a) -> Path:
    return Path(a.out)


def model_id(arm, labels, group, fold, seed, cfg) -> str:
    return f"{arm}-{labels}-{group}-c{C}-f{fold}-s{seed}-{cfg}"


def stop_requested(a) -> bool:
    cands = [e1_root(a) / "STOP"]
    if os.environ.get("COMP_WORK"):
        cands.append(Path(os.environ["COMP_WORK"]) / "STOP")
    return any(p.exists() for p in cands)


def pick_device(a) -> str:
    import torch
    if a.cpu or not torch.cuda.is_available():
        return "cpu"
    if not os.environ.get("CUDA_VISIBLE_DEVICES"):
        sys.exit("CUDA_VISIBLE_DEVICES is not set: export the GPU picked by tools/gpu_status.sh (or use --cpu)")
    return "cuda"


def vis_file(a) -> str:
    return str(RD.vis_path(a.feats, Path(a.rq3_root)))


def save_npz(path: Path, **arrs) -> None:
    tmp = path.with_name(f".{path.stem}.{os.getpid()}.tmp.npz")
    np.savez(tmp, **arrs)
    os.replace(tmp, path)


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(obj, indent=1, default=str))
    os.replace(tmp, path)


# ----------------------------------------------------------------------------------------------------------------
def all_jobs(a) -> list:
    """Order: arm -> label scheme -> group -> fold -> seed -> configuration (fixed; never depends on a result)."""
    jobs = []
    for arm in strs(a.arms):
        assert arm in V4.ARMS, arm
        for lab in strs(a.labels):
            assert lab in V4.LABEL_SCHEMES, lab
            for g in strs(a.groups):
                for f in ints(a.folds):
                    for s in ints(a.seeds):
                        for cfg in RT.probe_configs("lstm"):
                            jobs.append(dict(arm=arm, labels=lab, group=g, c=C, fold=f, seed=s, cfg=cfg,
                                             id=model_id(arm, lab, g, f, s, cfg)))
    return jobs


def run_config(a) -> dict:
    """run.json pins the settings that must not change inside $COMP_WORK/v4/e1."""
    cur = dict(max_epochs=a.max_epochs, split_seed=RD.SPLIT_SEED, dataset="dataset.npz", c=C, lam=V4.LAMBDA,
               pair_seed=V4.PAIR_SEED, perm_seed=V4.PERM_SEED, bern_seed=V4.BERN_SEED,
               pairs_per_step=V4.PAIRS_PER_STEP, vis_file=Path(vis_file(a)).name)
    p = e1_root(a) / "run.json"
    if p.exists():
        old = json.loads(p.read_text())
        for k, v in cur.items():
            if old.get(k) != v:
                sys.exit(f"{k} = {v!r} differs from {p} ({old.get(k)!r})")
        return old
    write_json(p, cur)
    return cur


class Ctx:
    """Labels, pools and schedules of one worker (cached per fold / scheme / seed)."""

    def __init__(self, d: RD.Data):
        self.d = d
        self.splits = {f: RD.make_split(d, f) for f in range(RD.N_FOLDS)}
        self._y, self._pool = {}, {}

    def labels(self, scheme, fold, seed):
        k = (scheme, fold, 0 if scheme == "true" else seed)
        if k not in self._y:
            self._y[k] = V4.fit_labels_v4(self.d, self.splits[fold], scheme, seed)
        return self._y[k]

    def pool(self, scheme, fold, seed, part):
        k = (scheme, fold, 0 if scheme == "true" else seed, part)
        if k not in self._pool:
            self._pool[k] = V4.build_pool(self.d, self.splits[fold], self.labels(scheme, fold, seed), part)
        return self._pool[k]

    def schedule(self, arm, scheme, fold, seed):
        if arm == "bce0":
            return None
        sp = self.splits[fold]
        return V4.PairSchedule(self.pool(scheme, fold, seed, "train"), fold, seed, V4.n_steps_of(len(sp.train)), arm)


def do_train_worker(a, jobs: list) -> None:
    import torch
    from threadpoolctl import threadpool_limits
    threadpool_limits(a.threads)
    RT.setup_torch(a.threads)
    md = e1_root(a) / "models"
    md.mkdir(parents=True, exist_ok=True)
    todo = [j for j in jobs if not (md / f"{j['id']}.npz").exists()]
    log(f"worker {a.worker_id}/{a.workers}: {len(jobs)} jobs, {len(todo)} to do")
    if not todo:
        return
    need_vis = any(RD.needs_vision(j["group"]) for j in todo)
    vis = vis_file(a)
    d = RD.load_dataset(Path(a.rq3_root) / "dataset.npz", vis if need_vis else None, mmap_vis=False)
    device = pick_device(a)
    dd = RT.DevData(d, device, need_vis)
    ctx = Ctx(d)
    grid = {g["cfg"]: g for g in RT.grid_configs()}
    allidx = np.arange(d.N)
    gpu = torch.cuda.get_device_name(0) if device == "cuda" else None
    for j in todo:
        if stop_requested(a):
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
                    sched_sha1_epochs=a.max_epochs if sch is not None else 0)
        model, info = V4.fit_v4(dd, d, sp, y_fit, j["group"], C, g["lr"], g["wd"], j["seed"], lam=lam, schedule=sch,
                                val_pool=vpool, max_epochs=a.max_epochs)
        meta.update(info, lr=g["lr"], wd=g["wd"])
        t1 = time.time()
        pc = RT.score_lstm(model, dd, j["group"], allidx, C)
        meta["score_time_s"] = time.time() - t1
        torch.save(dict(state_dict={k: v.cpu() for k, v in model.state_dict().items()}, dims=model.dims,
                        n_tasks=model.n_tasks, meta=meta), md / f"{j['id']}.pt")
        save_npz(out, meta=np.array(json.dumps(meta)), percall=pc.astype(np.float32), part=sp.part(d.N),
                 keys_sha=np.array(RD.keys_sha(d.keys)))
        log(f"{j['id']}: val {info['val_loss']:.4f} rank {info['val_rank_loss']:.4f} best ep {info['best_epoch']} / "
            f"{info['epochs_run']} dropped {info['n_dropped_run']} {info['train_time_s']:.1f} s")


def cmd_train(a):
    jobs = all_jobs(a)
    if a.worker_id is None:
        run_config(a)
        done = sum((e1_root(a) / "models" / f"{j['id']}.npz").exists() for j in jobs)
        log(f"{len(jobs)} jobs, {done} already done; workers {a.workers}")
        if a.workers <= 1:
            a.worker_id, a.workers = 0, 1
            do_train_worker(a, jobs)
            return
        procs = [subprocess.Popen([sys.executable, "-B", __file__] + sys.argv[1:] + ["--worker-id", str(i)])
                 for i in range(a.workers)]
        rc = [p.wait() for p in procs]
        log(f"workers finished, return codes {rc}")
        if any(rc):
            sys.exit(1)
        return
    do_train_worker(a, jobs[a.worker_id::a.workers])


# ----------------------------------------------------------------------------------------------------------------
def cmd_pools(a):
    """pair_pool.csv (pools of every fold, part and label scheme; per task) with the dropped share of the re-pairing
    over training seeds 0, 1, 2 and epochs 0..max_epochs-1 (true labels), and c3.json (check C3)."""
    import pandas as pd
    d = RD.load_dataset(Path(a.rq3_root) / "dataset.npz")
    ctx = Ctx(d)
    rows, c3 = [], dict(folds={}, passed=True)
    for f in range(RD.N_FOLDS):
        sp = ctx.splits[f]
        test_cells = set(sp.test_cells.tolist())
        fc = dict(train_pool_scenes_in_test=0, val_pool_scenes_in_test=0, sched_rows_outside_train=0,
                  test_labels_nan_all_schemes=True)
        for scheme in V4.LABEL_SCHEMES:
            seeds = [0] if scheme == "true" else [0, 1, 2]
            for seed in seeds:
                y = ctx.labels(scheme, f, seed)
                fc["test_labels_nan_all_schemes"] &= bool(np.isnan(y[sp.test]).all())
                for part in ("train", "val"):
                    pool = ctx.pool(scheme, f, seed, part)
                    key = "train_pool_scenes_in_test" if part == "train" else "val_pool_scenes_in_test"
                    fc[key] += len(set(pool.cells.tolist()) & test_cells)
                    rep = {}
                    if scheme == "true" and part == "train":
                        n_steps = V4.n_steps_of(len(sp.train))
                        for s in (0, 1, 2):
                            for ep in range(a.max_epochs):
                                dr = V4.draw_epoch(pool, f, s, ep, n_steps)
                                bad = ~np.isin(np.concatenate([dr["f"], dr["s"]]), sp.train)
                                fc["sched_rows_outside_train"] += int(bad.sum())
                                _, drop = V4.repair(dr["cell"], dr["task"], dr["s"])
                                for t in range(d.n_tasks):
                                    m = dr["task"] == t
                                    r = rep.setdefault(t, [0, 0])
                                    r[0] += int(m.sum())
                                    r[1] += int((drop & m).sum())
                    for t in list(range(d.n_tasks)) + ["ALL"]:
                        m = np.ones(len(pool.cells), bool) if t == "ALL" else pool.task == t
                        nF, nS = pool.n_F[m], pool.n_S[m]
                        row = dict(labels=scheme, seed=seed if scheme != "true" else "", fold=f, part=part,
                                   task=t if t == "ALL" else d.tasks[t], task_id=t, n_scenes=int(m.sum()),
                                   n_pairs=int((nF * nS).sum()), n_fail_eps=int(nF.sum()), n_succ_eps=int(nS.sum()),
                                   empty=bool(len(pool.cells) == 0))
                        if rep:
                            dr_ = [sum(v[0] for v in rep.values()), sum(v[1] for v in rep.values())] if t == "ALL" \
                                else rep.get(t, [0, 0])
                            row.update(repair_draws=dr_[0], repair_dropped=dr_[1],
                                       repair_dropped_share=dr_[1] / dr_[0] if dr_[0] else float("nan"))
                        rows.append(row)
        fc["passed"] = (fc["train_pool_scenes_in_test"] == 0 and fc["val_pool_scenes_in_test"] == 0
                        and fc["sched_rows_outside_train"] == 0 and fc["test_labels_nan_all_schemes"])
        c3["folds"][f] = fc
        c3["passed"] &= fc["passed"]
    df = pd.DataFrame(rows)
    out_dir(a).mkdir(parents=True, exist_ok=True)
    df.to_csv(out_dir(a) / "pair_pool.csv", index=False)
    c3["definition"] = ("pool scenes of train and validation pools of every fold and label scheme are not test scenes;"
                        " pair draws of seeds 0-2, epochs 0..max_epochs-1 (true labels) use train rows only; fit labels"
                        " of every scheme are NaN on the test episodes")
    write_json(out_dir(a) / "c3.json", c3)
    al = df[(df.labels == "true") & (df.task == "ALL")]
    print(al[["fold", "part", "n_scenes", "n_pairs", "repair_dropped_share"]].to_string())
    print(json.dumps(c3, indent=1))
    if not c3["passed"]:
        sys.exit(1)


# ----------------------------------------------------------------------------------------------------------------
def cmd_c1gpu(a):
    """C1 (ii): lambda = 0, fold 0, seed 0, M4 and M7, four configurations, trained by 'train' with this code on the
    GPU, against the stored models of the phase-1 main run. If the test scores differ by more than 1e-6, the original
    rq3_train.fit_lstm is run twice on this GPU and compared with itself and with the new code."""
    import torch
    RT.setup_torch(a.threads)
    md = e1_root(a) / "models"
    old = Path(a.rq3_root) / "runs" / "main" / "models"
    res = dict(groups={}, gpu=None)
    worst = 0.0
    for g in ("M4", "M7"):
        gr = dict(configs={})
        for cfg in RT.probe_configs("lstm"):
            with np.load(md / f"{model_id('bce0', 'true', g, 0, 0, cfg)}.npz", allow_pickle=False) as z:
                mn, pn = json.loads(str(z["meta"])), z["percall"]
            with np.load(old / f"{RT.model_id('lstm', g, C, 0, 0, cfg)}.npz", allow_pickle=False) as z:
                mo, po, part = json.loads(str(z["meta"])), z["percall"], z["part"]
            te_rows = np.flatnonzero(part == RD.PART_TEST)
            dtest = float(np.max(np.abs(RT.running_max_at(pn[te_rows], C) - RT.running_max_at(po[te_rows], C))))
            res["gpu"] = mn["host_gpu"]
            same_nan = bool(np.array_equal(np.isnan(pn), np.isnan(po)))
            dmax = float(np.nanmax(np.abs(pn.astype(np.float64) - po.astype(np.float64))))
            te = mn["n_test"]
            hn, ho = np.array(mn["history"]), np.array(mo["history"])
            gr["configs"][cfg] = dict(max_abs_test_score=dtest, max_abs_percall_all=dmax, nan_pattern_equal=same_nan,
                                      bitwise_percall=bool(np.array_equal(pn, po, equal_nan=True)),
                                      val_loss_new=mn["val_loss"], val_loss_stored=mo["val_loss"],
                                      epochs_new=mn["epochs_run"], epochs_stored=mo["epochs_run"],
                                      history_equal=bool(hn.shape == ho.shape and np.array_equal(hn, ho)),
                                      y_fit_sha_equal=(mn["y_fit_sha"] == mo["y_fit_sha"]) if "y_fit_sha" in mo else None,
                                      gpu_new=mn["host_gpu"], gpu_stored=mo["host_gpu"], n_test=te)
            worst = max(worst, dtest)
        ln = {k: v["val_loss_new"] for k, v in gr["configs"].items()}
        lo = {k: v["val_loss_stored"] for k, v in gr["configs"].items()}
        gr["chosen_new"] = min(ln, key=lambda k: (ln[k], k))
        gr["chosen_stored"] = min(lo, key=lambda k: (lo[k], k))
        gr["chosen_equal"] = gr["chosen_new"] == gr["chosen_stored"]
        res["groups"][g] = gr
    res["max_abs_test_score_diff"] = worst
    res["max_abs_percall_diff_all_episodes"] = max(v["max_abs_percall_all"] for r in res["groups"].values()
                                                   for v in r["configs"].values())
    res["reproduced_le_1e-6"] = bool(worst <= 1e-6 and all(r["chosen_equal"] for r in res["groups"].values()))
    if not res["reproduced_le_1e-6"] or a.force_orig:
        # original code twice on this GPU
        device = pick_device(a)
        d = RD.load_dataset(Path(a.rq3_root) / "dataset.npz", vis_file(a), mmap_vis=False)
        dd = RT.DevData(d, device, True)
        sp = RD.make_split(d, 0)
        y = RD.fit_labels(d, sp)
        grid = {g["cfg"]: g for g in RT.grid_configs()}
        res["orig_twice"] = {}
        ok = True
        for g in ("M4", "M7"):
            for cfg in RT.probe_configs("lstm"):
                runs = []
                for rep in range(2):
                    m, info = RT.fit_lstm(dd, d, sp, y, g, C, grid[cfg]["lr"], grid[cfg]["wd"], 0)
                    runs.append(RT.score_lstm(m, dd, g, np.arange(d.N), C))
                with np.load(md / f"{model_id('bce0', 'true', g, 0, 0, cfg)}.npz", allow_pickle=False) as z:
                    pn = z["percall"]
                te = sp.test
                d12 = float(np.max(np.abs(RT.running_max_at(runs[0][te], C) - RT.running_max_at(runs[1][te], C))))
                dn = float(np.max(np.abs(RT.running_max_at(runs[0][te], C) - RT.running_max_at(pn[te], C))))
                res["orig_twice"][f"{g}-{cfg}"] = dict(orig_run1_vs_run2=d12, new_vs_orig=dn,
                                                      gpu=torch.cuda.get_device_name(0) if device == "cuda" else None)
                ok &= d12 <= 1e-6 and dn <= 1e-6
        res["orig_twice_passed"] = bool(ok)
    res["decision_rule"] = ("PLAN_1223_V4 section 2: reproduced (<= 1e-6, same chosen configuration) -> BCE column from"
                            " the stored OOF scores; otherwise -> same-device lambda = 0 retrain of M4, M6, M7 (180 fits)"
                            " is the BCE column of the main Delta and I; I against the stored OOF is a sensitivity")
    res["bce_source"] = "stored" if res["reproduced_le_1e-6"] else "retrain"
    write_json(out_dir(a) / "c1_gpu.json", res)
    print(json.dumps(res, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["train", "pools", "c1gpu"])
    ap.add_argument("--root", default=None, help="default $COMP_WORK/v4/e1")
    ap.add_argument("--out", default=None, help="default $COMP_WORK/out/final_1223_v4/e1")
    ap.add_argument("--rq3-root", default=None, help="default $COMP_WORK/rq3 (read only)")
    ap.add_argument("--feats", default="dinov3_vitb16")
    ap.add_argument("--arms", default="hybrid")
    ap.add_argument("--labels", default="true")
    ap.add_argument("--groups", default="M4,M6,M7")
    ap.add_argument("--folds", default="0,1,2,3,4")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--max-epochs", type=int, default=RT.MAX_EPOCHS)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--worker-id", type=int, default=None)
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--cpu", action="store_true")
    ap.add_argument("--force-orig", action="store_true", help="c1gpu: run the original code twice in any case")
    a = ap.parse_args()
    w = RD.work_dir()
    a.root = a.root or str(w / "v4" / "e1")
    a.out = a.out or str(w / "out" / "final_1223_v4" / "e1")
    a.rq3_root = a.rq3_root or str(RD.default_root())
    {"train": cmd_train, "pools": cmd_pools, "c1gpu": cmd_c1gpu}[a.cmd](a)


if __name__ == "__main__":
    main()
