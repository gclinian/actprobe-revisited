"""RQ3 runner: train every (probe, group, cutoff, fold, seed, grid configuration), score swapped inputs, time the monitor.

Resumable: one result file per trained model under <root>/runs/<run>/models/; finished models are skipped. A STOP
file in <root>/runs/<run>/, in <root>/ or in $COMP_WORK ends every worker after its current model.

  # plan only: job count and estimated time (from finished models of the same run, or a default)
  $COMP_PY -B complementarity/scripts/rq3_run.py train --run main --groups M1,M2,M4 --probes lstm,lr --plan
  # train (K worker processes share the GPU picked by gpu_status.sh; CUDA_VISIBLE_DEVICES must be set)
  $COMP_PY -B complementarity/scripts/rq3_run.py train --run main --groups M1,M2,M4 --probes lstm,lr --workers 6
  # image groups (after: rq3_build_dataset.py feats --tag dinov3_vitb16)
  $COMP_PY -B complementarity/scripts/rq3_run.py train --run main --groups M3,M5,M6,M7 --probes lstm,lr --feats dinov3_vitb16 --workers 6
  # negative control (pre-registration section 6): labels of the training and validation scenes permuted within task
  $COMP_PY -B complementarity/scripts/rq3_run.py train --run negctl_M7 --groups M7 --cutoffs 13 --probes lstm --shuffle-labels --feats dinov3_vitb16 --workers 6
  # visual swap of a trained M7 (selected grid configuration of every fold and seed), 20 repeats
  $COMP_PY -B complementarity/scripts/rq3_run.py swap --run main --group M7 --cutoffs 13,25 --feats dinov3_vitb16
  # latency of the monitor alone (one call, batch 1): GPU (if visible) and CPU
  $COMP_PY -B complementarity/scripts/rq3_run.py latency --groups M4,M7 --out-json <file>

Options --root (default $COMP_WORK/rq3), --dataset (default <root>/dataset.npz), --vis <file> (instead of --feats).
"""
from __future__ import annotations

import os
import sys


def _limit_threads() -> None:
    """Cap BLAS / OpenMP threads of this process (and of the workers it spawns) to --threads (default 1) BEFORE numpy
    is imported: the PCA and the logistic regression would otherwise use every core of a shared server."""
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
import pickle  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

from comp import rq3_data as RD, rq3_train as RT  # noqa: E402


def log(msg):
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}", flush=True)


def ints(s: str) -> list:
    return [int(x) for x in str(s).split(",") if x != ""]


def strs(s: str) -> list:
    return [x for x in str(s).split(",") if x]


def resolve_vis(a) -> str | None:
    if a.vis:
        return a.vis
    if a.feats:
        return str(RD.vis_path(a.feats, Path(a.root)))
    return None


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


# ----------------------------------------------------------------------------------------------------------------
def all_jobs(a) -> list:
    jobs = []
    for c in ints(a.cutoffs):
        for g in strs(a.groups):
            for probe in strs(a.probes):
                for f in ints(a.folds):
                    for s in RT.probe_seeds(probe, ints(a.seeds)):
                        for cfg in RT.probe_configs(probe):
                            jobs.append(dict(probe=probe, group=g, c=c, fold=f, seed=s, cfg=cfg,
                                             id=RT.model_id(probe, g, c, f, s, cfg)))
    return jobs


def run_config(a) -> dict:
    """run.json pins the settings that must not change inside one run directory."""
    rd = Path(a.root) / "runs" / a.run
    rd.mkdir(parents=True, exist_ok=True)
    vis = resolve_vis(a)
    cur = dict(shuffle_labels=bool(a.shuffle_labels), max_epochs=a.max_epochs, split_seed=RD.SPLIT_SEED,
               dataset=str(Path(a.dataset or Path(a.root) / "dataset.npz").name))
    p = rd / "run.json"
    if p.exists():
        old = json.loads(p.read_text())
        for k, v in cur.items():
            if old.get(k) != v:
                sys.exit(f"run {a.run}: {k} = {v!r} differs from run.json ({old.get(k)!r}); use another --run")
        cur = old
    if vis:
        tags = set(cur.get("vis_files", []))
        tags.add(Path(vis).name)
        if len(tags) > 1:
            sys.exit(f"run {a.run}: image features {sorted(tags)} would be mixed; use another --run")
        cur["vis_files"] = sorted(tags)
    tmp = rd / f".run.{os.getpid()}.json"
    tmp.write_text(json.dumps(cur, indent=1))
    os.replace(tmp, p)
    return cur


def write_splits(d: RD.Data, root: Path) -> None:
    p = root / "splits.json"
    out = {}
    for f in range(RD.N_FOLDS):
        sp = RD.make_split(d, f)
        out[f"seen_{f}"] = dict(train_cells=sp.train_cells.tolist(), val_cells=sp.val_cells.tolist(),
                                test_cells=sp.test_cells.tolist(), n_train_eps=len(sp.train), n_val_eps=len(sp.val),
                                n_test_eps=len(sp.test))
    if not p.exists():
        tmp = root / f".splits.{os.getpid()}.json"
        tmp.write_text(json.dumps(dict(split_seed=RD.SPLIT_SEED, val_frac=RD.VAL_FRAC,
                                       cell_index="comp.pairs.cells() order", folds=out)))
        os.replace(tmp, p)


def save_npz(path: Path, **arrs) -> None:
    tmp = path.with_name(f".{path.stem}.{os.getpid()}.tmp.npz")
    np.savez(tmp, **arrs)
    os.replace(tmp, path)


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
    vis = resolve_vis(a)
    need_vis = any(RD.needs_vision(j["group"]) for j in todo)
    if need_vis and not vis:
        sys.exit("image groups need --feats <tag> or --vis <file>")
    d = RD.load_dataset(a.dataset or Path(a.root) / "dataset.npz", vis if need_vis else None, mmap_vis=False)
    device = pick_device(a)
    dd = RT.DevData(d, device, need_vis) if any(j["probe"] == "lstm" for j in todo) else None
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
        y_fit = RD.fit_labels(d, sp, shuffle=a.shuffle_labels, seed=j["seed"])
        meta = dict(j, run=a.run, shuffle_labels=bool(a.shuffle_labels), vis=Path(vis).name if (vis and
                    RD.needs_vision(j["group"])) else None, slots=[list(x) for x in RD.GROUPS[j["group"]]],
                    n_train=len(sp.train), n_val=len(sp.val), n_test=len(sp.test), device=device,
                    host_gpu=torch.cuda.get_device_name(0) if device == "cuda" else None,
                    y_fit_sum=float(np.nansum(y_fit)),
                    y_fit_sha=hashlib.sha1(np.nan_to_num(y_fit, nan=-1.0).astype(np.int8).tobytes())
                    .hexdigest())
        part = sp.part(d.N)
        if j["probe"] == "lstm":
            g = grid[j["cfg"]]
            model, info = RT.fit_lstm(dd, d, sp, y_fit, j["group"], j["c"], g["lr"], g["wd"], j["seed"],
                                      max_epochs=a.max_epochs)
            meta.update(info, lr=g["lr"], wd=g["wd"])
            t1 = time.time()
            pc = RT.score_lstm(model, dd, j["group"], allidx, j["c"])
            meta["score_time_s"] = time.time() - t1
            torch.save(dict(state_dict={k: v.cpu() for k, v in model.state_dict().items()},
                            dims=model.dims, n_tasks=model.n_tasks, meta=meta), md / f"{j['id']}.pt")
            save_npz(out, meta=np.array(json.dumps(meta)), percall=pc.astype(np.float32), part=part,
                     keys_sha=np.array(RD.keys_sha(d.keys)))
            log(f"{j['id']}: val {info['val_loss']:.4f} best ep {info['best_epoch']} / {info['epochs_run']} "
                f"{info['train_time_s']:.1f} s")
        else:
            pr, info = RT.fit_lr(d, sp, y_fit, j["group"], j["c"])
            meta.update(info)
            sc = RT.score_lr(pr, d, j["group"], allidx, j["c"])
            with open(md / f".{j['id']}.pkl.tmp", "wb") as f:
                pickle.dump(pr, f)
            os.replace(md / f".{j['id']}.pkl.tmp", md / f"{j['id']}.pkl")
            save_npz(out, meta=np.array(json.dumps(meta)), score=sc.astype(np.float64), part=part,
                     keys_sha=np.array(RD.keys_sha(d.keys)))
            log(f"{j['id']}: C {info['C']} val {info['val_loss']:.4f} {info['train_time_s']:.1f} s")


def estimate(a, jobs) -> None:
    md = Path(a.root) / "runs" / a.run / "models"
    done = [j for j in jobs if (md / f"{j['id']}.npz").exists()]
    t = {}
    for j in done[:200]:
        m = RT.read_meta(md / f"{j['id']}.npz")
        t.setdefault((j["probe"], j["group"], j["c"]), []).append(m["train_time_s"])
    todo = [j for j in jobs if j not in done]
    total = 0.0
    for j in todo:
        k = (j["probe"], j["group"], j["c"])
        total += float(np.median(t[k])) if k in t else (a.default_time if j["probe"] == "lstm" else 10.0)
    log(f"{len(jobs)} jobs, {len(done)} done, {len(todo)} to do; estimated {total / 60:.1f} model-minutes "
        f"= {total / 60 / max(a.workers, 1):.1f} min wall with {a.workers} workers (if the GPU keeps up)")


def cmd_train(a):
    jobs = all_jobs(a)
    if a.plan:
        estimate(a, jobs)
        return
    if a.worker_id is None:
        run_config(a)
        d = RD.load_dataset(a.dataset or Path(a.root) / "dataset.npz")
        write_splits(d, Path(a.root))
        for g in strs(a.groups):
            if g in ("M6", "M7"):
                from comp.rq3_models import assert_m6_m7_identical
                log(f"M6/M7 architecture identical: {assert_m6_m7_identical(d.n_tasks)}")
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
def load_lstm(path: Path, device: str):
    import torch
    from comp.rq3_models import MonitorLSTM
    ck = torch.load(path, map_location=device, weights_only=False)
    m = MonitorLSTM(ck["dims"], ck["n_tasks"]).to(device)
    m.load_state_dict(ck["state_dict"])
    m.eval()
    return m, ck["meta"]


def cmd_swap(a):
    """Visual swap (pre-registration 5.4): calls 1..c-1 of the Vt slot of every test episode replaced by those of
    another E replicate of the same cell (rq3_data.swap_donors rule); A, P, V0 and call 0 of Vt unchanged; the
    selected model of every (fold, seed)."""
    import torch
    RT.setup_torch(a.threads)
    vis = resolve_vis(a)
    if not vis:
        sys.exit("swap needs --feats or --vis")
    d = RD.load_dataset(a.dataset or Path(a.root) / "dataset.npz", vis, mmap_vis=False)
    device = pick_device(a)
    dd = RT.DevData(d, device, True)
    rd = Path(a.root) / "runs" / a.run
    md, sd = rd / "models", rd / "swap"
    sd.mkdir(parents=True, exist_ok=True)
    g = a.group
    # any group with a slot NAMED Vt: M3, M5, M7 (source Vt) and M6 (slot Vt filled with V0, so a swap must change
    # nothing at all: the reference run that tests the swap code)
    assert any(name == "Vt" for name, _ in RD.GROUPS[g]), f"{g} has no Vt slot"
    seeds = RT.probe_seeds(a.probe, ints(a.seeds))
    for c in ints(a.cutoffs):
        models = {}
        for f in range(RD.N_FOLDS):
            for s in seeds:
                cfg, _, _ = RT.select_config(md, a.probe, g, c, f, s)
                mid = RT.model_id(a.probe, g, c, f, s, cfg)
                if a.probe == "lstm":
                    models[(f, s)] = load_lstm(md / f"{mid}.pt", device)[0]
                else:
                    with open(md / f"{mid}.pkl", "rb") as fh:
                        models[(f, s)] = pickle.load(fh)
        splits = {f: RD.make_split(d, f) for f in range(RD.N_FOLDS)}

        def score_all(donor):
            sc = np.full((len(seeds), d.N), np.nan)
            for f in range(RD.N_FOLDS):
                te = splits[f].test
                for si, s in enumerate(seeds):
                    if a.probe == "lstm":
                        pc = RT.score_lstm(models[(f, s)], dd, g, te, c, donor)
                        sc[si, te] = RT.running_max_at(pc, c)
                    else:
                        sc[si, te] = RT.score_lr(models[(f, s)], d, g, te, c, donor)
            return sc

        base = sd / f"{a.probe}-{g}-c{c}-orig.npz"
        if not base.exists():
            save_npz(base, score=score_all(None), keys=d.keys, seeds=np.array(seeds))
        for r in range(a.repeats):
            if stop_requested(a):
                log("STOP file found; exiting")
                return
            p = sd / f"{a.probe}-{g}-c{c}-r{r:02d}.npz"
            if p.exists():
                continue
            donor, n_none = RD.swap_donors(d, c, r)
            save_npz(p, score=score_all(donor), donor=donor, n_without_donor=np.array(n_none), keys=d.keys,
                     seeds=np.array(seeds))
            log(f"swap {g} c={c} repeat {r}: {n_none} receivers without an eligible donor")


# ----------------------------------------------------------------------------------------------------------------
def cmd_latency(a):
    import platform
    import torch
    from comp.rq3_models import MonitorLSTM, n_params
    res = dict(definition="monitor alone (no image encoder): one policy call, batch 1, LSTM state carried; "
                          "median over repetitions after warm-up; random weights (latency does not depend on them)",
               reps=a.reps, warmup=a.warmup, cpu_threads=a.threads, cpu=platform.processor() or platform.machine(),
               results=[])
    torch.set_num_threads(a.threads)
    devices = ["cpu"]
    if torch.cuda.is_available() and not a.cpu:
        if not os.environ.get("CUDA_VISIBLE_DEVICES"):
            sys.exit("CUDA_VISIBLE_DEVICES is not set")
        devices.append("cuda")
    for g in strs(a.groups):
        for dev in devices:
            torch.manual_seed(0)
            m = MonitorLSTM(RD.slot_dims(g)).to(dev).eval()
            x = {s: torch.randn(1, 1, dim, device=dev) for s, dim in RD.slot_dims(g).items()}
            sh = torch.zeros(1, 1, 11, device=dev)
            sh[0, 0, 0] = 1
            st = None
            times = []
            with torch.no_grad():
                for i in range(a.warmup + a.reps):
                    if dev == "cuda":
                        torch.cuda.synchronize()
                    t0 = time.perf_counter()
                    out, st = m(x, sh, st, return_state=True)
                    p = torch.sigmoid(out).item()     # includes the device -> host copy of the score
                    if dev == "cuda":
                        torch.cuda.synchronize()
                    dt = (time.perf_counter() - t0) * 1000
                    if i >= a.warmup:
                        times.append(dt)
            res["results"].append(dict(group=g, device=dev, gpu=torch.cuda.get_device_name(0) if dev == "cuda"
                                       else None, n_params=n_params(m), median_ms=float(np.median(times)),
                                       p10_ms=float(np.percentile(times, 10)), p90_ms=float(np.percentile(times, 90)),
                                       last_score=p))
            log(res["results"][-1])
    if a.out_json:
        Path(a.out_json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out_json).write_text(json.dumps(res, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["train", "swap", "latency"])
    ap.add_argument("--root", default=None)
    ap.add_argument("--dataset", default=None)
    ap.add_argument("--run", default="main")
    ap.add_argument("--groups", default="M1,M2,M4")
    ap.add_argument("--group", default="M7")
    ap.add_argument("--probes", default="lstm,lr")
    ap.add_argument("--probe", default="lstm")
    ap.add_argument("--cutoffs", default="13,25")
    ap.add_argument("--folds", default="0,1,2,3,4")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--feats", default=None, help="image feature tag (uses <root>/vis_<tag>.npy)")
    ap.add_argument("--vis", default=None, help="image feature file (overrides --feats)")
    ap.add_argument("--shuffle-labels", action="store_true", help="negative control: permute fit labels in task")
    ap.add_argument("--max-epochs", type=int, default=RT.MAX_EPOCHS)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--worker-id", type=int, default=None)
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--cpu", action="store_true")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--default-time", type=float, default=30.0, help="seconds per LSTM model for --plan")
    ap.add_argument("--repeats", type=int, default=20)
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--warmup", type=int, default=50)
    ap.add_argument("--out-json", default=None)
    a = ap.parse_args()
    a.root = a.root or str(RD.default_root())
    {"train": cmd_train, "swap": cmd_swap, "latency": cmd_latency}[a.cmd](a)


if __name__ == "__main__":
    main()
