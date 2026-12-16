"""One-update monitor U (phase 2, addendum section B; EXPLORATORY): train every (variant, cutoff, fold, seed, grid
configuration), re-score with donor frames or V0 in the fresh slot, plan the run.

Resumable: one result file per trained model under <root>/runs/<run>/models/ (root default $COMP_WORK/ou); finished
models are skipped. A STOP file in <root>/runs/<run>/, in <root>/ or in $COMP_WORK ends every worker after its current
model. The data (dataset, splits, image features) are read from $COMP_WORK/rq3 (read-only).

  # plan only: job count and estimated GPU time (from finished models of the same run, or --default-time)
  $COMP_PY -B complementarity/scripts/ou_run.py train --run main --variants every,last --cutoffs 13,25 --plan
  # train (K worker processes share the GPU picked by tools/gpu_status.sh; CUDA_VISIBLE_DEVICES must be set)
  $COMP_PY -B complementarity/scripts/ou_run.py train --run main --variants every,last --cutoffs 13,25 --workers 4
  # B7 shuffled-label control: variant every, c = 25, labels of train + val permuted within task (phase-1 permutation)
  $COMP_PY -B complementarity/scripts/ou_run.py train --run negctl --variants every --cutoffs 25 --shuffle-labels --workers 4
  # X2c diagnosis (NOT pre-specified): truth-free Bernoulli(p_task) labels and labels permuted across all tasks,
  # designed like negctl_extra (variant every, c = 25, seeds 3-12; label seed = training seed)
  $COMP_PY -B complementarity/scripts/ou_run.py train --run diag_bern --label-mode bernoulli_task --variants every --cutoffs 25 --seeds 3,4,5,6,7,8,9,10,11,12 --workers 4
  $COMP_PY -B complementarity/scripts/ou_run.py train --run diag_global --label-mode shuffle_global --variants every --cutoffs 25 --seeds 3,4,5,6,7,8,9,10,11,12 --workers 4
  # B6 image-content check: fresh slot filled with a same-scene replicate's frame (20 repeats, selected models)
  $COMP_PY -B complementarity/scripts/ou_run.py rescore --run main --variants every --cutoffs 25 --mode donor
  # B7 equivalence on every trained model: fresh slot filled with V0 (label-free; max |fresh - stale|)
  $COMP_PY -B complementarity/scripts/ou_run.py rescore --run main --variants every,last --cutoffs 13,25 --mode v0
  # B8 pilot table and GPU-time estimate of the complete plan (time and memory only)
  $COMP_PY -B complementarity/scripts/ou_run.py pilot --run main --variants every --cutoffs 25 --folds 0 --seeds 0 --out <dir>

Model files: <id>.npz with meta (json), stale (N, c) and fresh (N, c) per-call sigmoid scores (NaN beyond L) of ALL
3,000 episodes, part (N,) (0 train, 1 val, 2 test of this fold), keys_sha; <id>.pt with the state dict and meta.
id = ou-<variant>-c<c>-f<fold>-s<seed>-<cfg> (comp.one_update.model_id).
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
import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

from comp import one_update as OU, rq3_data as RD, rq3_train as RT  # noqa: E402


def log(msg):
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}", flush=True)


def ints(s):
    return [int(x) for x in str(s).split(",") if x != ""]


def strs(s):
    return [x for x in str(s).split(",") if x]


def stop_requested(a) -> bool:
    cands = [Path(a.root) / "runs" / a.run / "STOP", Path(a.root) / "STOP"]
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


def y_sha(y_fit: np.ndarray) -> str:
    """Fingerprint of the fit labels, identical to the y_fit_sha of the phase-1 model files (scripts/rq3_run.py)."""
    return hashlib.sha1(np.nan_to_num(y_fit, nan=-1.0).astype(np.int8).tobytes()).hexdigest()


def all_jobs(a) -> list:
    jobs = []
    for c in ints(a.cutoffs):
        for v in strs(a.variants):
            assert v in OU.VARIANTS, v
            for f in ints(a.folds):
                for s in ints(a.seeds):
                    for g in RT.grid_configs():
                        jobs.append(dict(variant=v, c=c, fold=f, seed=s, cfg=g["cfg"], lr=g["lr"], wd=g["wd"],
                                         id=OU.model_id(v, c, f, s, g["cfg"])))
    return jobs


def run_config(a) -> dict:
    rd = Path(a.root) / "runs" / a.run
    rd.mkdir(parents=True, exist_ok=True)
    cur = dict(shuffle_labels=bool(a.shuffle_labels), max_epochs=a.max_epochs, split_seed=RD.SPLIT_SEED,
               dataset=Path(a.dataset).name, vis=Path(a.vis).name, model="one_update U (comp.one_update)")
    if a.label_mode not in ("true", "shuffle_task"):
        cur["label_mode"] = a.label_mode          # runs before X2c have no label_mode (implied by shuffle_labels)
    p = rd / "run.json"
    if p.exists():
        old = json.loads(p.read_text())
        for k, v in cur.items():
            if old.get(k) != v:
                sys.exit(f"run {a.run}: {k} = {v!r} differs from run.json ({old.get(k)!r}); use another --run")
        return old
    tmp = rd / f".run.{os.getpid()}.json"
    tmp.write_text(json.dumps(cur, indent=1))
    os.replace(tmp, p)
    return cur


def save_npz(path: Path, **arrs) -> None:
    tmp = path.with_name(f".{path.stem}.{os.getpid()}.tmp.npz")
    np.savez(tmp, **arrs)
    os.replace(tmp, path)


def load_data(a, vision=True):
    d = RD.load_dataset(a.dataset, a.vis if vision else None, mmap_vis=False)
    return d


def do_train_worker(a, jobs: list) -> None:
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
    d = load_data(a)
    device = pick_device(a)
    dd = RT.DevData(d, device, True)
    splits = {f: RD.make_split(d, f) for f in range(RD.N_FOLDS)}
    allidx = np.arange(d.N)
    for j in todo:
        if stop_requested(a):
            log("STOP file found; exiting")
            return
        out = md / f"{j['id']}.npz"
        if out.exists():
            continue
        sp = splits[j["fold"]]
        y_fit, linfo = OU.make_fit_labels(d, sp, a.label_mode, j["seed"])
        if a.label_mode in ("true", "shuffle_task"):     # bit-identical to the labels of the runs before X2c
            assert np.array_equal(np.nan_to_num(y_fit, nan=-1), np.nan_to_num(
                RD.fit_labels(d, sp, shuffle=a.shuffle_labels, seed=j["seed"]), nan=-1))
        meta = dict(j, run=a.run, model="U", shuffle_labels=bool(a.shuffle_labels), vis=Path(a.vis).name,
                    n_train=len(sp.train), n_val=len(sp.val), n_test=len(sp.test), device=device,
                    host_gpu=torch.cuda.get_device_name(0) if device == "cuda" else None,
                    y_fit_sum=float(np.nansum(y_fit)), y_fit_sha=y_sha(y_fit), workers=a.workers, **linfo)
        if device == "cuda":
            torch.cuda.synchronize()
            torch.cuda.reset_peak_memory_stats()
        model, info = OU.fit_ou(dd, d, sp, y_fit, j["variant"], j["c"], j["lr"], j["wd"], j["seed"],
                                max_epochs=a.max_epochs)
        meta.update(info)
        t1 = time.time()
        stale, fresh = OU.score_ou(model, dd, allidx, j["c"])
        meta["score_time_s"] = time.time() - t1
        if device == "cuda":
            torch.cuda.synchronize()
            meta["peak_gpu_mem_allocated_mib"] = torch.cuda.max_memory_allocated() / 2 ** 20
            meta["peak_gpu_mem_reserved_mib"] = torch.cuda.max_memory_reserved() / 2 ** 20
        torch.save(dict(state_dict={k: v.cpu() for k, v in model.state_dict().items()}, dims=model.dims,
                        n_tasks=model.n_tasks, meta=meta), md / f"{j['id']}.pt")
        save_npz(out, meta=np.array(json.dumps(meta)), stale=stale.astype(np.float32), fresh=fresh.astype(np.float32),
                 part=sp.part(d.N), keys_sha=np.array(RD.keys_sha(d.keys)))
        log(f"{j['id']}: val {info['val_loss']:.4f} best ep {info['best_epoch']} / {info['epochs_run']} "
            f"{info['train_time_s']:.1f} s" + (f", peak {meta['peak_gpu_mem_reserved_mib']:.0f} MiB reserved"
                                               if device == "cuda" else ""))


def estimate(a, jobs) -> dict:
    """GPU time of the jobs still to do: median train time of finished models of the same (variant, c) in this run;
    otherwise that of any finished c = 25 model of the run directory given by --estimate-from (or this run), scaled
    by c / 25 only if --scale-by-c is given; otherwise --default-time."""
    md = Path(a.root) / "runs" / a.run / "models"
    done = [j for j in jobs if (md / f"{j['id']}.npz").exists()]
    ref_dir = Path(a.root) / "runs" / (a.estimate_from or a.run) / "models"
    t = {}
    for p in sorted(ref_dir.glob("ou-*.npz")):
        m = RT.read_meta(p)
        t.setdefault((m["variant"], m["c"]), []).append(m["train_time_s"] + m.get("score_time_s", 0.0))
    anyt = [x for v in t.values() for x in v]
    todo = [j for j in jobs if j not in done]
    total = 0.0
    for j in todo:
        k = (j["variant"], j["c"])
        if k in t:
            total += float(np.median(t[k]))
        elif anyt:
            total += float(np.median(anyt))
        else:
            total += a.default_time
    res = dict(n_jobs=len(jobs), n_done=len(done), n_todo=len(todo), est_model_seconds=total,
               est_gpu_hours_serial=total / 3600)
    log(f"{len(jobs)} jobs, {len(done)} done, {len(todo)} to do; estimated {total / 3600:.2f} GPU-hours if run one "
        f"model at a time (reference: {sorted((k, len(v)) for k, v in t.items())})")
    return res


def cmd_train(a):
    jobs = all_jobs(a)
    if a.plan:
        estimate(a, jobs)
        return
    if a.worker_id is None:
        run_config(a)
        d = RD.load_dataset(a.dataset)
        for f in range(RD.N_FOLDS):
            RD.make_split(d, f)          # split invariants (disjoint cells) asserted for every fold
        estimate(a, jobs)
        if a.workers <= 1:
            a.worker_id, a.workers = 0, 1
            do_train_worker(a, jobs)
            return
        procs = []
        for i in range(a.workers):
            cmd = [sys.executable, "-B", __file__] + sys.argv[1:] + ["--worker-id", str(i)]
            procs.append(subprocess.Popen(cmd))
        rc = [p.wait() for p in procs]
        log(f"workers finished, return codes {rc}")
        if any(rc):
            sys.exit(1)
        return
    do_train_worker(a, jobs[a.worker_id::a.workers])


# ----------------------------------------------------------------------------------------------------------------
def cmd_rescore(a):
    """mode donor: B6 image-content check. For every (variant, c), the selected model of every (fold, seed) scores its
    TEST episodes with the fresh slot filled by a same-scene replicate's frame (comp.rq3_data.swap_donors, repeats
    0..R-1; call 0 own frame). Output <root>/runs/<run>/donor/ou-<variant>-c<c>-r<rr>.npz: uF (S, N) of the test-fold
    model (NaN where L < c), donor (N,), n_without_donor, keys, seeds.
    mode v0: B7 equivalence, label-free. EVERY model file of the run (all grid configurations): fresh slot = V0, all
    3,000 episodes; writes <root>/runs/<run>/v0_equivalence.csv (max |fresh_v0 - stale| per model, sigmoid and
    sigmoid scores)."""
    import torch
    import pandas as pd
    RT.setup_torch(a.threads)
    d = load_data(a)
    device = pick_device(a)
    dd = RT.DevData(d, device, True)
    rd = Path(a.root) / "runs" / a.run
    md = rd / "models"
    splits = {f: RD.make_split(d, f) for f in range(RD.N_FOLDS)}
    seeds = ints(a.seeds)
    if a.mode == "v0":
        rows = []
        for p in sorted(md.glob("ou-*.pt")):
            m, meta = OU.load_model(p, device)
            c = meta["c"]
            st, fr = OU.score_ou(m, dd, np.arange(d.N), c, mode="v0")
            ok = np.isfinite(st)
            rows.append(dict(model=p.stem, variant=meta["variant"], c=c, fold=meta["fold"], seed=meta["seed"],
                             cfg=meta["cfg"], max_abs_diff_v0_fresh_vs_stale=float(np.abs(fr[ok] - st[ok]).max()),
                             n_values=int(ok.sum())))
            log(rows[-1])
        pd.DataFrame(rows).to_csv(rd / "v0_equivalence.csv", index=False)
        if a.out:
            Path(a.out).mkdir(parents=True, exist_ok=True)
            pd.DataFrame(rows).to_csv(Path(a.out) / f"v0_equivalence_{a.run}.csv", index=False)
        return
    assert a.mode == "donor"
    od = rd / "donor"
    od.mkdir(parents=True, exist_ok=True)
    for c in ints(a.cutoffs):
        for v in strs(a.variants):
            models = {}
            for f in range(RD.N_FOLDS):
                for s in seeds:
                    cfg, _, _ = OU.select_config(md, v, c, f, s)
                    models[(f, s)] = OU.load_model(md / f"{OU.model_id(v, c, f, s, cfg)}.pt", device)[0]
            for r in range(a.repeats):
                if stop_requested(a):
                    log("STOP file found; exiting")
                    return
                p = od / f"ou-{v}-c{c}-r{r:02d}.npz"
                if p.exists():
                    continue
                donor, n_none = RD.swap_donors(d, c, r)
                uF = np.full((len(seeds), d.N), np.nan)
                for f in range(RD.N_FOLDS):
                    te = splits[f].test
                    for si, s in enumerate(seeds):
                        st, fr = OU.score_ou(models[(f, s)], dd, te, c, mode=donor)
                        uF[si, te] = OU.current_scores(st, fr, c)["uF"]
                save_npz(p, uF=uF, donor=donor, n_without_donor=np.array(n_none), keys=d.keys, seeds=np.array(seeds))
                log(f"donor {v} c={c} repeat {r}: {n_none} receivers without an eligible donor")


def cmd_pilot(a):
    """B8: timing table of the pilot models (run --run, variant(s), cutoff(s), folds, seeds of the arguments) and the
    GPU-time estimate of the complete plan: variants every and last x c in {13, 25} x 5 folds x 3 seeds x 4
    configurations, plus the shuffled-label run (variant every, c = 25, 5 x 3 x 4). Per model: the median pilot time
    (training + scoring all 3,000 episodes, one model at a time on the pilot GPU), the c = 25 time also used for
    c = 13 (shorter sequences: an upper bound); worst case: every model runs all 100 epochs at the slowest pilot
    time per epoch. Looks only at time and memory (B8), never at a result."""
    import pandas as pd
    md = Path(a.root) / "runs" / a.run / "models"
    rows = []
    for j in all_jobs(a):
        p = md / f"{j['id']}.npz"
        if not p.exists():
            continue
        m = RT.read_meta(p)
        rows.append(dict(model=j["id"], variant=m["variant"], c=m["c"], fold=m["fold"], seed=m["seed"], cfg=m["cfg"],
                         train_time_s=m["train_time_s"], score_time_s=m["score_time_s"], epochs_run=m["epochs_run"],
                         best_epoch=m["best_epoch"], val_loss=m["val_loss"],
                         val_bce_stale=m["val_parts"]["bce_stale"], val_bce_fresh_all=m["val_parts"]["bce_fresh_all"],
                         val_bce_fresh_last=m["val_parts"]["bce_fresh_last"],
                         peak_gpu_mem_allocated_mib=m.get("peak_gpu_mem_allocated_mib"),
                         peak_gpu_mem_reserved_mib=m.get("peak_gpu_mem_reserved_mib"), gpu=m.get("host_gpu"),
                         n_params=m["n_params"], workers=m.get("workers")))
    df = pd.DataFrame(rows)
    if df.empty:
        sys.exit("no pilot models found")
    per_model = float((df.train_time_s + df.score_time_s).median())
    per_epoch_max = float((df.train_time_s / df.epochs_run).max())
    worst = per_epoch_max * RT.MAX_EPOCHS + float(df.score_time_s.max())
    n_main = len(OU.VARIANTS) * 2 * RD.N_FOLDS * 3 * len(RT.grid_configs())
    n_neg = 1 * 1 * RD.N_FOLDS * 3 * len(RT.grid_configs())
    est = dict(definition="GPU time if every model of the plan runs one at a time on one GPU like the pilot",
               n_models_main=n_main, n_models_shuffled=n_neg, n_models_total=n_main + n_neg,
               per_model_s_median_pilot=per_model, per_epoch_s_max_pilot=per_epoch_max,
               per_model_s_worst_case_100_epochs=worst,
               est_gpu_hours=(n_main + n_neg) * per_model / 3600,
               est_gpu_hours_worst_case=(n_main + n_neg) * worst / 3600,
               rule_b8_limit_gpu_hours=8.0)
    est["rule_b8_outcome"] = ("run the complete plan (estimate and worst case both within 8 GPU-hours)"
                              if est["est_gpu_hours_worst_case"] <= 8.0 else
                              "run the complete plan (estimate within 8 GPU-hours; worst case above)"
                              if est["est_gpu_hours"] <= 8.0 else "reduce in the order of B8")
    disk = sum(p.stat().st_size for p in md.glob(f"*")) / len(df) / 2 ** 20
    est["disk_mib_per_model_pilot"] = disk
    est["disk_gib_total_estimate"] = disk * (n_main + n_neg) / 1024
    log(df.to_string())
    log(json.dumps(est, indent=1))
    if a.out:
        Path(a.out).mkdir(parents=True, exist_ok=True)
        df.to_csv(Path(a.out) / "pilot_models.csv", index=False)
        (Path(a.out) / "pilot_estimate.json").write_text(json.dumps(est, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["train", "rescore", "pilot"])
    ap.add_argument("--root", default=None, help="default $COMP_WORK/ou")
    ap.add_argument("--dataset", default=None, help="default $COMP_WORK/rq3/dataset.npz")
    ap.add_argument("--vis", default=None, help="default $COMP_WORK/rq3/vis_dinov3_vitb16.npy")
    ap.add_argument("--run", default="main")
    ap.add_argument("--variants", default="every")
    ap.add_argument("--cutoffs", default="25")
    ap.add_argument("--folds", default="0,1,2,3,4")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--shuffle-labels", action="store_true", help="B7 control: permute fit labels within task "
                    "(= --label-mode shuffle_task)")
    ap.add_argument("--label-mode", default=None, choices=list(OU.LABEL_MODES),
                    help="fit-label scheme (comp.one_update.make_fit_labels); default true, or shuffle_task with "
                         "--shuffle-labels")
    ap.add_argument("--max-epochs", type=int, default=RT.MAX_EPOCHS)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--worker-id", type=int, default=None)
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--cpu", action="store_true")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--estimate-from", default=None, help="--plan: run whose finished models give the times")
    ap.add_argument("--default-time", type=float, default=60.0, help="seconds per model for --plan")
    ap.add_argument("--mode", default="donor", choices=["donor", "v0"])
    ap.add_argument("--repeats", type=int, default=20)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if a.label_mode is None:
        a.label_mode = "shuffle_task" if a.shuffle_labels else "true"
    elif a.shuffle_labels and a.label_mode != "shuffle_task":
        sys.exit("--shuffle-labels contradicts --label-mode")
    a.shuffle_labels = a.label_mode == "shuffle_task"
    a.root = a.root or str(OU.default_root())
    a.dataset = a.dataset or str(RD.default_root() / "dataset.npz")
    a.vis = a.vis or str(RD.vis_path("dinov3_vitb16"))
    {"train": cmd_train, "rescore": cmd_rescore, "pilot": cmd_pilot}[a.cmd](a)


if __name__ == "__main__":
    main()
