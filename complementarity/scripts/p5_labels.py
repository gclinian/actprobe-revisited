"""X3 (EXPLORATORY, addendum C, change-log entry 4): label controls of the pi0.5 replication that the phase-1 runner
does not have. Thin wrapper around comp.rq3_train (no phase-1 file is modified).

Three label controls, identical in everything but the labels (LSTM, c' = 26, M4 / M6 / M7, 5 folds x training seeds
0-2 x the 4 grid configurations; same splits, inputs, grid, budget and torch seeds as the true-label run):
  (a) shuffle_task    permuted within task: the phase-1 option `rq3_run.py train --shuffle-labels`
                      (comp.rq3_data.fit_labels(shuffle=True), default_rng([NEG_SEED, fold, seed])); run negctl_task
  (b) bernoulli_task  truth-free: label ~ Bernoulli(p_task) independently per fit episode, p_task = failure rate of the
                      task among the fit (training + validation) episodes of the fold; the function that draws the
                      labels receives no outcome (comp.one_update.make_fit_labels, default_rng([BERN_SEED, fold,
                      seed])); run neg_bern  (THIS script)
  (c) shuffle_global  permuted across all fit episodes of the fold regardless of task (comp.one_update.make_fit_labels,
                      default_rng([GLOBAL_SEED, fold, seed])); run neg_global  (THIS script)
The labels depend only on (scheme, fold, training seed) and the data set, never on the group or the grid
configuration: M4, M6 and M7 of one (fold, seed) get the same labels (checked by `fingerprints`). Test episodes are NaN
in every scheme (comp.rq3_train.fit_lstm asserts it).

Result files: exactly the format of scripts/rq3_run.py (<root>/runs/<run>/models/<id>.npz with meta, percall, part,
keys_sha; <id>.pt with the weights), so `rq3_eval.py scores` reads them unchanged. The meta adds label_mode,
label_rng, p_task (Bernoulli), the per-task label rates, y_fit_sha (same definition as rq3_run.py) and the GPU model name
(no hardware identifier is written).

  source complementarity/env.sh; export CUDA_VISIBLE_DEVICES=<i>          # tools/gpu_status.sh
  R=$COMP_WORK/pi05/rq3; OPT="--root $R --dataset $R/dataset.npz --vis $R/vis_dinov3_vitb16.npy"
  CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/p5_labels.py selftest
  $COMP_PY -B complementarity/scripts/p5_labels.py train $OPT --run neg_bern --label-mode bernoulli_task --workers 4
  $COMP_PY -B complementarity/scripts/p5_labels.py train $OPT --run neg_global --label-mode shuffle_global --workers 4
  CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/p5_labels.py fingerprints   # after all runs
Outputs of selftest / fingerprints: $COMP_WORK/out/08_second_policy/labels_selftest.json, label_fingerprints.csv,
label_fingerprints.json.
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
import hashlib  # noqa: E402
import inspect  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

from comp import one_update as OU, p5_data as PD, rq3_data as RD, rq3_train as RT  # noqa: E402

OUT = Path(os.environ["COMP_WORK"]) / "out/08_second_policy"
SCHEME_RUNS = {"shuffle_task": "negctl_task", "bernoulli_task": "neg_bern", "shuffle_global": "neg_global"}
CONTROL_GROUPS = ("M4", "M6", "M7")
CONTROL_C = 26


def log(msg):
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}", flush=True)


def ints(s):
    return [int(x) for x in str(s).split(",") if x != ""]


def strs(s):
    return [x for x in str(s).split(",") if x]


def y_sha(y: np.ndarray) -> str:
    """Identical to the y_fit_sha of scripts/rq3_run.py."""
    return hashlib.sha1(np.nan_to_num(y, nan=-1.0).astype(np.int8).tobytes()).hexdigest()


def labels_for(d: RD.Data, sp: RD.Split, mode: str, seed: int) -> tuple:
    """Fit labels of one (scheme, fold, training seed). No group argument: identical for every group and grid cfg."""
    y, info = OU.make_fit_labels(d, sp, mode, seed)
    if mode in ("true", "shuffle_task"):        # bit-identical to the phase-1 runner's labels
        ref = RD.fit_labels(d, sp, shuffle=mode == "shuffle_task", seed=seed)
        assert np.array_equal(np.nan_to_num(y, nan=-1), np.nan_to_num(ref, nan=-1))
    assert np.isnan(y[sp.test]).all()
    return y, info


def stop_requested(a) -> bool:
    cands = [Path(a.root) / "runs" / a.run / "STOP", Path(a.root) / "STOP", Path(os.environ["COMP_WORK"]) / "STOP"]
    return any(p.exists() for p in cands)


def all_jobs(a) -> list:
    jobs = []
    for c in ints(a.cutoffs):
        for g in strs(a.groups):
            for f in ints(a.folds):
                for s in ints(a.seeds):
                    for cfg in RT.probe_configs("lstm"):
                        jobs.append(dict(probe="lstm", group=g, c=c, fold=f, seed=s, cfg=cfg,
                                         id=RT.model_id("lstm", g, c, f, s, cfg)))
    return jobs


def run_config(a) -> None:
    rd = Path(a.root) / "runs" / a.run
    rd.mkdir(parents=True, exist_ok=True)
    cur = dict(shuffle_labels=a.label_mode == "shuffle_task", max_epochs=a.max_epochs, split_seed=RD.SPLIT_SEED,
               dataset=Path(a.dataset).name, vis_files=[Path(a.vis).name], label_mode=a.label_mode,
               runner="scripts/p5_labels.py (wrapper around comp.rq3_train)")
    p = rd / "run.json"
    if p.exists():
        old = json.loads(p.read_text())
        for k, v in cur.items():
            if old.get(k) != v:
                sys.exit(f"run {a.run}: {k} = {v!r} differs from run.json ({old.get(k)!r}); use another --run")
        return
    tmp = rd / f".run.{os.getpid()}.json"
    tmp.write_text(json.dumps(cur, indent=1))
    os.replace(tmp, p)


def save_npz(path: Path, **arrs) -> None:
    tmp = path.with_name(f".{path.stem}.{os.getpid()}.tmp.npz")
    np.savez(tmp, **arrs)
    os.replace(tmp, path)


def do_train_worker(a, jobs: list) -> None:
    """The LSTM branch of rq3_run.do_train_worker, with the labels of --label-mode."""
    import torch
    from threadpoolctl import threadpool_limits
    threadpool_limits(a.threads)
    RT.setup_torch(a.threads)
    md = Path(a.root) / "runs" / a.run / "models"
    md.mkdir(parents=True, exist_ok=True)
    todo = [j for j in jobs if not (md / f"{j['id']}.npz").exists()]
    log(f"worker {a.worker_id}/{a.workers}: {len(jobs)} jobs, {len(todo)} to do")
    if not todo:
        return
    d = RD.load_dataset(a.dataset, a.vis, mmap_vis=False)
    if not os.environ.get("CUDA_VISIBLE_DEVICES") or not torch.cuda.is_available():
        sys.exit("CUDA_VISIBLE_DEVICES is not set or no GPU: export the GPU picked by tools/gpu_status.sh")
    device = "cuda"
    log(f"worker {a.worker_id}: device {torch.cuda.get_device_name(0)} "
        f"(CUDA_VISIBLE_DEVICES={os.environ.get('CUDA_VISIBLE_DEVICES')})")
    dd = RT.DevData(d, device, True)
    splits = {f: RD.make_split(d, f) for f in range(RD.N_FOLDS)}
    grid = {g["cfg"]: g for g in RT.grid_configs()}
    allidx = np.arange(d.N)
    for j in todo:
        if stop_requested(a):
            log("STOP file found; exiting")
            return
        out = md / f"{j['id']}.npz"
        if out.exists():
            continue
        sp = splits[j["fold"]]
        y_fit, linfo = labels_for(d, sp, a.label_mode, j["seed"])
        meta = dict(j, run=a.run, shuffle_labels=a.label_mode == "shuffle_task", vis=Path(a.vis).name,
                    slots=[list(x) for x in RD.GROUPS[j["group"]]], n_train=len(sp.train), n_val=len(sp.val),
                    n_test=len(sp.test), device=device, host_gpu=torch.cuda.get_device_name(0),
                    y_fit_sum=float(np.nansum(y_fit)), y_fit_sha=y_sha(y_fit), runner="p5_labels.py", **linfo)
        g = grid[j["cfg"]]
        model, info = RT.fit_lstm(dd, d, sp, y_fit, j["group"], j["c"], g["lr"], g["wd"], j["seed"],
                                  max_epochs=a.max_epochs)
        meta.update(info, lr=g["lr"], wd=g["wd"])
        t1 = time.time()
        pc = RT.score_lstm(model, dd, j["group"], allidx, j["c"])
        meta["score_time_s"] = time.time() - t1
        torch.save(dict(state_dict={k: v.cpu() for k, v in model.state_dict().items()},
                        dims=model.dims, n_tasks=model.n_tasks, meta=meta), md / f"{j['id']}.pt")
        save_npz(out, meta=np.array(json.dumps(meta)), percall=pc.astype(np.float32), part=sp.part(d.N),
                 keys_sha=np.array(RD.keys_sha(d.keys)))
        log(f"{j['id']}: val {info['val_loss']:.4f} best ep {info['best_epoch']} / {info['epochs_run']} "
            f"{info['train_time_s']:.1f} s")


def cmd_train(a):
    assert a.label_mode in ("bernoulli_task", "shuffle_global", "shuffle_task", "true"), a.label_mode
    jobs = all_jobs(a)
    if a.worker_id is None:
        run_config(a)
        d = RD.load_dataset(a.dataset)
        for f in range(RD.N_FOLDS):
            RD.make_split(d, f)
        if any(g in ("M6", "M7") for g in strs(a.groups)):
            from comp.rq3_models import assert_m6_m7_identical
            log(f"M6/M7 architecture identical: {assert_m6_m7_identical(d.n_tasks)}")
        log(f"{len(jobs)} jobs in run {a.run} ({a.label_mode})")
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
def dump(name, res):
    OUT.mkdir(parents=True, exist_ok=True)
    s = json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    (OUT / name).write_text(s)
    print(s)


def cmd_selftest(a):
    """Label tests on the pi0.5 data set (labels only, no model, no score), every fold and training seed 0-2:
    bern_no_outcome_arg  draw_bernoulli_labels has no parameter that could carry an outcome, and make_fit_labels passes
                         it only (p_task, task ids, fit indices, N, fold, seed);
    bern_invariant       the Bernoulli labels are bit-identical when the true outcomes of the fit episodes are replaced
                         by another vector with the same per-task failure counts (a within-task permutation, 5 draws):
                         the true outcome of an episode cannot enter its own label;
    bern_independence    within task, agreement of drawn and true labels vs. its expectation under independence
                         (reported; no threshold, the test above is the proof);
    global_crosses_tasks the global permutation is reproduced from default_rng([GLOBAL_SEED, fold, seed]); the share of
                         fit episodes whose label comes from an episode of ANOTHER task is > 0.5 in every fold and seed,
                         the number of failures of the fold is kept, and the per-task label rates change;
    same_labels_groups   labels_for has no group argument and gives one fingerprint per (scheme, fold, seed);
    task_identical       shuffle_task == comp.rq3_data.fit_labels(shuffle=True) bit for bit (the --shuffle-labels run);
    test_hidden          every scheme: NaN on every test episode, finite on every fit episode;
    fingerprints_differ  the four schemes (true, shuffle_task, bernoulli_task, shuffle_global) differ for every
                         (fold, seed)."""
    d = RD.load_dataset(PD.dataset_path())
    seeds = ints(a.seeds)
    T = {}
    params = list(inspect.signature(OU.draw_bernoulli_labels).parameters)
    src = inspect.getsource(OU.make_fit_labels)
    call = [ln.strip() for ln in src.splitlines() if "draw_bernoulli_labels(" in ln]
    T["bern_no_outcome_arg"] = dict(params=params, call=call,
                                    pass_=bool(params == ["p_task", "task_id", "fit_idx", "n", "fold", "seed"]
                                               and len(call) == 1 and "fail" not in call[0].split("(", 1)[1]))
    T["same_labels_groups"] = dict(params=list(inspect.signature(labels_for).parameters),
                                   pass_=bool("group" not in inspect.signature(labels_for).parameters))
    inv, agree, expect, cross, kept, rate_change, ident, hidden, fp, rows = [], [], [], [], [], [], [], [], [], []
    rng_alt = np.random.default_rng(20261221)
    for f in range(RD.N_FOLDS):
        sp = RD.make_split(d, f)
        fit = np.sort(np.concatenate([sp.train, sp.val]))
        true_rate = OU.task_fail_rates(d.fail.astype(float), d.task_id, fit, d.n_tasks)
        alts = []
        for _ in range(5):
            alt = d.fail.astype(float).copy()
            for t in range(d.n_tasks):
                idx = fit[d.task_id[fit] == t]
                alt[idx] = alt[rng_alt.permutation(idx)]
            alts.append(RD.Data(**{**vars(d), "fail": alt.astype(d.fail.dtype)}))
        assert any(not np.array_equal(x.fail, d.fail) for x in alts)
        for s in seeds:
            yt, _ = labels_for(d, sp, "true", s)
            ys, _ = labels_for(d, sp, "shuffle_task", s)
            yb, ib = labels_for(d, sp, "bernoulli_task", s)
            yg, ig = labels_for(d, sp, "shuffle_global", s)
            for x in alts:
                yb2, _ = labels_for(x, sp, "bernoulli_task", s)
                inv.append(bool(np.array_equal(np.nan_to_num(yb, nan=-1), np.nan_to_num(yb2, nan=-1))))
            for t in range(d.n_tasks):
                idx = fit[d.task_id[fit] == t]
                p, q = d.fail[idx].mean(), yb[idx].mean()
                agree.append(float(np.mean(yb[idx] == d.fail[idx])) * len(idx))
                expect.append(float(p * q + (1 - p) * (1 - q)) * len(idx))
            # reproduce the global permutation: source episode of every fit label
            perm = np.random.default_rng([OU.GLOBAL_SEED, f, s]).permutation(fit)
            assert np.array_equal(yg[fit], d.fail[perm].astype(float))
            share_other = float(np.mean(d.task_id[perm] != d.task_id[fit]))
            cross.append(share_other)
            kept.append(bool(np.nansum(yg[fit]) == d.fail[fit].sum()))
            rate_change.append(float(np.abs(np.array(ig["fit_task_rate"]) - true_rate).max()))
            ident.append(bool(np.array_equal(np.nan_to_num(ys, nan=-1),
                                             np.nan_to_num(RD.fit_labels(d, sp, shuffle=True, seed=s), nan=-1))))
            for y in (yt, ys, yb, yg):
                hidden.append(bool(np.isnan(y[sp.test]).all() and np.isfinite(y[fit]).all()))
            shas = [y_sha(y) for y in (yt, ys, yb, yg)]
            fp.append(len(set(shas)) == 4)
            rows.append(dict(fold=f, seed=s, sha_true=shas[0], sha_shuffle_task=shas[1], sha_bernoulli_task=shas[2],
                             sha_shuffle_global=shas[3], p_task=ib["p_task"],
                             bern_task_rate=ib["fit_task_rate"], global_task_rate=ig["fit_task_rate"],
                             true_task_rate=true_rate.tolist(), global_share_other_task=share_other,
                             n_fit=len(fit), n_fail_fit=int(d.fail[fit].sum()), n_fail_bern=int(np.nansum(yb[fit]))))
    T["bern_invariant"] = dict(n=len(inv), n_identical=int(sum(inv)), pass_=bool(all(inv)))
    n_tot = sum(r["n_fit"] for r in rows)
    T["bern_independence"] = dict(agreement=float(np.sum(agree) / n_tot),
                                  expected_under_independence=float(np.sum(expect) / n_tot),
                                  note="share of fit episodes whose drawn label equals the true outcome, pooled over "
                                       "folds and seeds; expectation = sum over tasks of n_t (p q + (1-p)(1-q)) with "
                                       "p the true and q the drawn task rate; reported only", pass_=True)
    T["global_crosses_tasks"] = dict(min_share_label_from_other_task=min(cross), max_share=max(cross),
                                     n_failures_kept=bool(all(kept)), min_max_abs_task_rate_change=min(rate_change),
                                     pass_=bool(min(cross) > 0.5 and all(kept) and min(rate_change) > 0.0))
    T["task_identical"] = dict(n=len(ident), pass_=bool(all(ident)))
    T["test_hidden"] = dict(n=len(hidden), pass_=bool(all(hidden)))
    T["fingerprints_differ"] = dict(n=len(fp), pass_=bool(all(fp)))
    res = dict(tests=T, pass_=bool(all(v["pass_"] for v in T.values())), seeds=seeds, per_fold_seed=rows,
               status="exploratory (phase 2, change-log entry 4); labels only, no model and no score")
    dump("labels_selftest.json", res)
    if not res["pass_"]:
        sys.exit(1)


def cmd_fingerprints(a):
    """After training: the label fingerprint (y_fit_sha) of every model file of the c' = 26 LSTM runs main (true
    labels), negctl_task, neg_bern, neg_global. Checks: one fingerprint per (run, fold, seed) across M4 / M6 / M7 and the
    4 grid configurations; it equals the fingerprint recomputed from the label functions; the four runs differ for every
    (fold, seed); every model file of a control run has its 60 models per group."""
    import pandas as pd
    d = RD.load_dataset(PD.dataset_path())
    splits = {f: RD.make_split(d, f) for f in range(RD.N_FOLDS)}
    runs = {"main": "true", **{v: k for k, v in SCHEME_RUNS.items()}}
    rows = []
    for run, mode in runs.items():
        md = Path(a.root) / "runs" / run / "models"
        for g in CONTROL_GROUPS:
            for f in range(RD.N_FOLDS):
                for s in ints(a.seeds):
                    for cfg in RT.probe_configs("lstm"):
                        p = md / f"{RT.model_id('lstm', g, CONTROL_C, f, s, cfg)}.npz"
                        m = RT.read_meta(p) if p.exists() else {}
                        rows.append(dict(run=run, label_mode=mode, group=g, fold=f, seed=s, cfg=cfg,
                                         exists=p.exists(), y_fit_sha=m.get("y_fit_sha"),
                                         y_fit_sum=m.get("y_fit_sum"), n_params=m.get("n_params"),
                                         gpu_uuid=None,  # column kept, left blank: no hardware identifiers
                                         host_gpu=m.get("host_gpu")))
    df = pd.DataFrame(rows)
    exp = {}
    for run, mode in runs.items():
        for f in range(RD.N_FOLDS):
            for s in ints(a.seeds):
                exp[(run, f, s)] = y_sha(labels_for(d, splits[f], mode, s)[0])
    df["expected_sha"] = [exp[(r.run, r.fold, r.seed)] for r in df.itertuples()]
    df["sha_ok"] = df.y_fit_sha == df.expected_sha
    df.to_csv(OUT / "label_fingerprints.csv", index=False)
    per = df.groupby(["run", "fold", "seed"]).y_fit_sha.nunique()
    differ = all(len({exp[(r, f, s)] for r in runs}) == len(runs) for f in range(RD.N_FOLDS) for s in ints(a.seeds))
    n_par = df[df.group.isin(["M6", "M7"])].n_params.dropna().unique().tolist()
    res = dict(all_exist=bool(df.exists.all()), n_models=int(df.exists.sum()), n_expected=len(df),
               one_sha_per_run_fold_seed=bool((per == 1).all()), sha_matches_label_function=bool(df.sha_ok.all()),
               schemes_differ_every_fold_seed=bool(differ), m6_m7_n_params=n_par,
               m6_m7_same_n_params=bool(len(n_par) == 1),
               gpus={k: int(v) for k, v in df.host_gpu.fillna("rq3_run.py (not logged)").value_counts().items()},
               status="exploratory (phase 2, change-log entry 4)")
    res["pass_"] = bool(res["all_exist"] and res["one_sha_per_run_fold_seed"] and res["sha_matches_label_function"]
                        and res["schemes_differ_every_fold_seed"] and res["m6_m7_same_n_params"])
    dump("label_fingerprints.json", res)
    if not res["pass_"]:
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["train", "selftest", "fingerprints"])
    ap.add_argument("--root", default=None)
    ap.add_argument("--dataset", default=None)
    ap.add_argument("--vis", default=None)
    ap.add_argument("--run", default=None)
    ap.add_argument("--label-mode", default=None)
    ap.add_argument("--groups", default=",".join(CONTROL_GROUPS))
    ap.add_argument("--cutoffs", default=str(CONTROL_C))
    ap.add_argument("--folds", default="0,1,2,3,4")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--max-epochs", type=int, default=RT.MAX_EPOCHS)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--worker-id", type=int, default=None)
    ap.add_argument("--threads", type=int, default=1)
    a = ap.parse_args()
    a.root = a.root or str(PD.rq3_root())
    a.dataset = a.dataset or str(Path(a.root) / "dataset.npz")
    a.vis = a.vis or str(Path(a.root) / f"vis_{PD.FEAT_TAG}.npy")
    if a.cmd == "train":
        if not a.run or not a.label_mode:
            sys.exit("train needs --run and --label-mode")
    {"train": cmd_train, "selftest": cmd_selftest, "fingerprints": cmd_fingerprints}[a.cmd](a)


if __name__ == "__main__":
    main()
