"""Gated fusion supplement (EXPLORATORY, started after the V4 freeze): training runner, data precheck and status.
Specification: docs/plan/PLAN_GATED_FUSION.md (sections 2, 4 and 5).

Groups GF4, GF6, GF7 (comp.gf); cutoff c = 25; label schemes true, perm, bern (comp.v4_train.fit_labels_v4); folds
0-4; training seeds 0-2; the four grid configurations of comp.rq3_train.grid_configs(). Formal run gf25_v1: 540 fits.
This program trains and stores; it never computes or prints a test quantity.

  source <mirror>/complementarity/env.sh; P="nice -n 10 $COMP_PY -B complementarity/scripts/gf_run.py"
  CUDA_VISIBLE_DEVICES="" $P --precheck --run gf25_v1          # data checks of plan section 2 -> precheck.json
  export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=<i>  # the GPU picked by tools/gpu_status.sh
  $P --smoke --resume                                          # 3 fits: fold 0, seed 0, first configuration, 2 epochs
  $P --run gf25_v1 --labels true --resume --workers 3
  $P --run gf25_v1 --labels perm,bern --resume --workers 3
  $P --run gf25_v1 --status                                    # complete / missing fits (no metric)

Files ($COMP_WORK/gated_fusion/<run>/): run.json (pinned settings and config_sha), fits/<id>.npz and fits/<id>.pt (see
comp.gf), logs/ (worker logs). Output directory $COMP_WORK/out/gated_fusion/<run>/: precheck.json, unit_tests.json.
Job order: label scheme -> group -> fold -> seed -> configuration (fixed). Workers partition the jobs by (fold, seed).
Resume skips a fit only if its npz reads back completely with the run's config_sha AND its .pt reads back with the
same meta and a state dict whose sha1 equals meta state_sha1. A STOP file in the run directory ends every worker after
its current fit. The formal run starts only with a passing precheck.json and a unit_tests.json in which every test
passed (same gf.py and gf_run.py). Every start writes a log file under logs/ (also with one worker). --status also
reports the GPU models, code_sha (gf.py), runner_sha (gf_run.py), torch versions and commits of the complete fits and
prints "uniform=yes" only if there is one GPU model, one code_sha and one runner_sha (plan section 4).
"""
from __future__ import annotations

import os
import sys


def _limit_threads() -> None:
    for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS",
              "VECLIB_MAXIMUM_THREADS"):
        os.environ[v] = "1"


_limit_threads()

import argparse  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

from comp import gf as GF, rq3_data as RD, rq3_train as RT  # noqa: E402

RUNS = ("smoke", "gf25_v1")
SMOKE = "smoke"
FORMAL = "gf25_v1"
REPO = Path(__file__).resolve().parents[2]
MANIFEST_V4 = REPO / "audit" / "results" / "final_1223_v4" / "e1" / "manifest.json"
CODE_FILES = ("complementarity/src/comp/gf.py", "complementarity/scripts/gf_run.py")
N_EPISODES = 3000
SPLIT_SIZES = (1920, 480, 600)


def now_tpe() -> str:
    try:
        from datetime import datetime
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Asia/Taipei")).isoformat(timespec="seconds")
    except Exception:  # noqa: BLE001
        return time.strftime("%Y-%m-%dT%H:%M:%S%z")


LOG_FILE = None          # set by cmd_train in the main process: every log line is also appended to logs/<...>.log


def log(msg: str) -> None:
    line = f"[{now_tpe()}] {msg}"
    print(line, flush=True)
    if LOG_FILE is not None:
        with open(LOG_FILE, "a") as fh:
            fh.write(line + "\n")


def runner_sha() -> str:
    """sha256 of this file (complementarity/scripts/gf_run.py), recorded in every fit (meta runner_sha)."""
    return GF.sha256_file(Path(__file__).resolve())


def ints(s):
    return [int(x) for x in str(s).split(",") if x != ""]


def strs(s):
    return [x for x in str(s).split(",") if x]


def run_dir(run: str) -> Path:
    return RD.work_dir() / "gated_fusion" / run


def out_dir(run: str) -> Path:
    return RD.work_dir() / "out" / "gated_fusion" / run


def dataset_path() -> Path:
    return RD.default_root() / "dataset.npz"


def vis_file() -> Path:
    return RD.vis_path(GF.FEATS)


def git_commit() -> str:
    try:
        return subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def code_dirty() -> bool:
    """True if gf.py or gf_run.py differ from the committed version (server runs use committed code only)."""
    r = subprocess.run(["git", "-C", str(REPO), "diff", "--quiet", "HEAD", "--"] + list(CODE_FILES))
    return r.returncode != 0


def stop_requested(run: str) -> bool:
    return (run_dir(run) / "STOP").exists()


# ----------------------------------------------------------------------------------------------------------------
# settings, jobs, completeness
def design(smoke: bool) -> dict:
    grid = RT.grid_configs()
    if smoke:
        return dict(groups=list(GF.GF_GROUPS), folds=[0], seeds=[0], grid=[grid[0]], max_epochs=2)
    return dict(groups=list(GF.GF_GROUPS), folds=list(range(RD.N_FOLDS)), seeds=[0, 1, 2], grid=grid,
                max_epochs=RT.MAX_EPOCHS)


def make_settings(smoke: bool, dataset_sha: str, vis_sha: str, keys_sha: str, n: int) -> dict:
    """Everything that must not change inside a run (the keys of the shared format, nothing else)."""
    ds = design(smoke)
    return dict(c=GF.C, groups=ds["groups"], folds=ds["folds"], seeds=ds["seeds"],
                grid=[dict(cfg=g["cfg"], lr=g["lr"], wd=g["wd"]) for g in ds["grid"]],
                max_epochs=ds["max_epochs"], patience=RT.PATIENCE, batch=RT.BATCH, split_seed=RD.SPLIT_SEED,
                perm_seed=GF.V4.PERM_SEED, bern_seed=GF.V4.BERN_SEED, feats=GF.FEATS, dataset_sha256=dataset_sha,
                vis_sha256=vis_sha, keys_sha=keys_sha, n_episodes=int(n))


def all_jobs(settings: dict, labels, groups=None, folds=None, seeds=None) -> list:
    """Order: label scheme -> group -> fold -> seed -> configuration (fixed; never depends on a result)."""
    groups = settings["groups"] if groups is None else groups
    folds = settings["folds"] if folds is None else folds
    seeds = settings["seeds"] if seeds is None else seeds
    for g in groups:
        assert g in settings["groups"], g
    for f in folds:
        assert f in settings["folds"], f
    for s in seeds:
        assert s in settings["seeds"], s
    jobs = []
    for lab in labels:
        assert lab in GF.LABEL_SCHEMES, lab
        for g in [x for x in settings["groups"] if x in groups]:
            for f in [x for x in settings["folds"] if x in folds]:
                for s in [x for x in settings["seeds"] if x in seeds]:
                    for gc in settings["grid"]:
                        jobs.append(dict(labels=lab, group=g, c=settings["c"], fold=f, seed=s, cfg=gc["cfg"],
                                         lr=gc["lr"], wd=gc["wd"], id=GF.fit_id(lab, g, f, s, gc["cfg"])))
    ids = [j["id"] for j in jobs]
    assert len(ids) == len(set(ids)), "duplicate job id"
    return jobs


def partition(jobs: list, worker_id: int, workers: int) -> list:
    """Jobs of one worker: the (fold, seed) pairs at positions worker_id, worker_id + workers, ... of the ordered
    list of (fold, seed) pairs; no job belongs to two workers."""
    fs = sorted({(j["fold"], j["seed"]) for j in jobs})
    mine = {fs[k] for k in range(len(fs)) if k % workers == worker_id}
    return [j for j in jobs if (j["fold"], j["seed"]) in mine]


def fit_paths(run: str, fid: str) -> tuple:
    fd = run_dir(run) / "fits"
    return fd / f"{fid}.npz", fd / f"{fid}.pt"


def _sha1_state_dict(sd: dict) -> str:
    """The definition of comp.v4_train.state_sha1, applied to a saved state dict (same key order)."""
    import hashlib
    h = hashlib.sha1()
    for k, v in sd.items():
        h.update(k.encode())
        h.update(v.detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()


def check_fit_files(npz: Path, pt: Path, fid: str, cfg_sha: str, keys_sha: str, L: np.ndarray,
                    c: int = GF.C) -> tuple:
    """(True, "", meta) if both files of a fit read back completely: npz with every meta key, this run's config_sha
    and keys_sha, the array shapes and the NaN pattern of L; .pt readable with the same meta and a state dict whose sha1
    equals meta state_sha1. Else (False, reason, None)."""
    if not npz.exists():
        return False, "missing", None
    if not pt.exists():
        return False, "no .pt", None
    try:
        with np.load(npz, allow_pickle=False) as z:
            meta = json.loads(str(z["meta"]))
            pc = z["percall"]
            part = z["part"]
            ks = str(z["keys_sha"])
    except Exception as e:  # noqa: BLE001
        return False, f"unreadable ({type(e).__name__})", None
    miss = [k for k in GF.META_KEYS if k not in meta]
    if miss:
        return False, f"meta keys missing {miss}", None
    n = len(L)
    if meta["status"] != "ok" or meta["id"] != fid:
        return False, "status / id", None
    if meta["config_sha"] != cfg_sha:
        return False, "config_sha differs", None
    if ks != keys_sha or meta["keys_sha"] != keys_sha:
        return False, "keys_sha differs", None
    if pc.shape != (n, c) or pc.dtype != np.float32 or part.shape != (n,) or part.dtype != np.int8:
        return False, "array shapes", None
    if not np.array_equal(np.isnan(pc), np.arange(c)[None, :] >= np.minimum(L, c)[:, None]):
        return False, "NaN pattern differs from L", None
    try:
        import torch
        obj = torch.load(pt, map_location="cpu", weights_only=True)
        sd, pmeta = obj["state_dict"], obj["meta"]
    except Exception as e:  # noqa: BLE001
        return False, f".pt unreadable ({type(e).__name__})", None
    if json.dumps(pmeta, sort_keys=True) != json.dumps(meta, sort_keys=True):
        return False, ".pt meta differs from npz meta", None
    if _sha1_state_dict(sd) != meta["state_sha1"]:
        return False, ".pt state sha1 differs from meta", None
    return True, "", meta


def fit_ok(run: str, fid: str, cfg_sha: str, keys_sha: str, L: np.ndarray, c: int = GF.C) -> tuple:
    """(True, "") if both files of the fit read back completely (check_fit_files); else (False, reason)."""
    npz, pt = fit_paths(run, fid)
    ok, why, _ = check_fit_files(npz, pt, fid, cfg_sha, keys_sha, L, c)
    return ok, why


UNIFORM_KEYS = ("gpu_name", "code_sha", "runner_sha")     # must each take one value over the fits of a run
REPORT_KEYS = UNIFORM_KEYS + ("torch_version", "commit")


def uniformity(metas: list) -> dict:
    """Distinct values (with counts) of REPORT_KEYS over the given fit metas; uniform = one value of each UNIFORM_KEYS
    key (plan section 4: one GPU model; one version of gf.py and gf_run.py). A missing key counts as the value None."""
    vals = {k: {} for k in REPORT_KEYS}
    for m in metas:
        for k in REPORT_KEYS:
            v = str(m.get(k))
            vals[k][v] = vals[k].get(v, 0) + 1
    return dict(values=vals, uniform=bool(metas) and all(len(vals[k]) == 1 and "None" not in vals[k]
                                                         for k in UNIFORM_KEYS))


def make_meta(run: str, job: dict, settings: dict, y_fit: np.ndarray, sp: RD.Split, info: dict, gpu: str,
              device: str, torch_version: str, commit: str, csha: str, rsha: str, cfg_sha: str, ks: str,
              score_time_s: float) -> dict:
    """The meta of one fit (every key of comp.gf.META_KEYS, plus batch, patience, score_time_s, runner_sha and the
    extra keys of fit_gf's info). Plain JSON types only (torch.__version__ is stored as str), so that the .pt reads
    back with torch.load(weights_only=True)."""
    meta = dict(run=run, id=job["id"], labels=job["labels"], group=job["group"], c=GF.C, fold=job["fold"],
                seed=job["seed"], cfg=job["cfg"], lr=job["lr"], wd=job["wd"], max_epochs=settings["max_epochs"],
                patience=settings["patience"], batch=settings["batch"], y_fit_sha=GF.y_fit_sha(y_fit),
                gpu_name=str(gpu), device=str(device), torch_version=str(torch_version), commit=commit, code_sha=csha,
                runner_sha=rsha, config_sha=cfg_sha, keys_sha=ks, n_train=int(len(sp.train)),
                n_val=int(len(sp.val)), n_test=int(len(sp.test)), score_time_s=score_time_s)
    meta.update(info)
    meta.update(status="ok", finished_at=now_tpe())
    miss = [k for k in GF.META_KEYS if k not in meta]
    assert not miss, miss
    return meta


def save_fit(npz: Path, pt: Path, model, group: str, meta: dict, pc: np.ndarray, part: np.ndarray, ks: str) -> None:
    """.pt first, then .npz; each through a temporary file and os.replace."""
    GF.torch_save_atomic(pt, dict(state_dict={k: v.detach().cpu() for k, v in model.state_dict().items()},
                                  dims=dict(model.dims), group=group, meta=meta))
    GF.save_npz_atomic(npz, meta=np.array(json.dumps(meta)), percall=pc, part=part, keys_sha=np.array(ks))


def data_identity(d: RD.Data) -> tuple:
    return GF.sha256_file(dataset_path()), GF.sha256_file(vis_file()), RD.keys_sha(d.keys)


def pin_run(a, settings: dict) -> dict:
    """Create run.json or check that it pins the same settings. Returns its content."""
    p = run_dir(a.run) / "run.json"
    cur = dict(run=a.run, smoke=bool(a.smoke), settings=settings, config_sha=GF.config_sha(settings))
    if p.exists():
        old = json.loads(p.read_text())
        if not a.resume:
            sys.exit(f"{p} exists: give --resume to continue this run")
        for k in ("run", "smoke", "config_sha"):
            if old.get(k) != cur[k]:
                sys.exit(f"run.json {k} = {old.get(k)!r} differs from this start ({cur[k]!r}); the settings of a run "
                         "cannot change")
        if old.get("settings") != settings or GF.config_sha(old["settings"]) != old["config_sha"]:
            sys.exit("run.json settings differ from this start; the settings of a run cannot change")
        return old
    GF.write_json_atomic(p, cur)
    log(f"run.json written: config_sha {cur['config_sha']}")
    return cur


def check_formal_gates(run: str, settings: dict) -> None:
    """The formal run starts only after a passing precheck and a complete, passing unit-test file of the same gf.py."""
    od = out_dir(run)
    pc, ut = od / "precheck.json", od / "unit_tests.json"
    if not pc.exists():
        sys.exit(f"missing {pc}: run --precheck first")
    p = json.loads(pc.read_text())
    if not p.get("passed"):
        sys.exit("precheck.json did not pass")
    if p.get("dataset_sha256") != settings["dataset_sha256"] or p.get("vis_sha256") != settings["vis_sha256"]:
        sys.exit("precheck.json was made with other data files")
    if not ut.exists():
        sys.exit(f"missing {ut}: run gf_tests.py --synthetic and --real first")
    u = json.loads(ut.read_text())
    if not (u.get("all_passed") and u.get("complete")):
        sys.exit("unit_tests.json: not every test passed (or a mode is missing)")
    if u.get("code_sha") != GF.code_sha():
        sys.exit("unit_tests.json was made with another version of comp/gf.py")
    if u.get("runner_sha") != runner_sha():
        sys.exit("unit_tests.json was made with another version of scripts/gf_run.py")


def pick_device() -> str:
    import torch
    if not os.environ.get("CUDA_VISIBLE_DEVICES"):
        sys.exit("CUDA_VISIBLE_DEVICES is not set: export the GPU picked by tools/gpu_status.sh")
    if os.environ.get("CUDA_DEVICE_ORDER") != "PCI_BUS_ID":
        sys.exit("export CUDA_DEVICE_ORDER=PCI_BUS_ID (the index of tools/gpu_status.sh is the PCI bus order)")
    if not torch.cuda.is_available():
        sys.exit("CUDA is not available: the training runs on a GPU only")
    return "cuda"


class LabelCache:
    """Fit labels of every (scheme, fold, seed); the group never enters (the three groups share the labels)."""

    def __init__(self, d: RD.Data, splits: dict):
        self.d, self.splits, self._y = d, splits, {}

    def get(self, scheme: str, fold: int, seed: int) -> np.ndarray:
        k = (scheme, fold, seed)
        if k not in self._y:
            self._y[k] = GF.fit_labels(self.d, self.splits[fold], scheme, seed)
        return self._y[k]

    def for_job(self, job: dict) -> np.ndarray:
        return self.get(job["labels"], job["fold"], job["seed"])


# ----------------------------------------------------------------------------------------------------------------
def resolve_args(a) -> None:
    if a.smoke:
        if a.run not in (None, SMOKE):
            sys.exit(f"--smoke uses the run name '{SMOKE}' only")
        a.run = SMOKE
        for name, val in (("labels", a.labels), ("groups", a.groups), ("folds", a.folds), ("seeds", a.seeds)):
            if val is not None and not (name == "labels" and strs(val) == ["true"]):
                sys.exit(f"--smoke fixes --{name}; do not give it")
        a.labels = "true"
    else:
        if a.run is None:
            sys.exit("give --run (gf25_v1) or --smoke")
        if a.run == SMOKE and not (a.precheck or a.status):
            sys.exit("the run name 'smoke' is reserved for --smoke")
        if a.run not in RUNS:
            sys.exit(f"unknown run {a.run!r}; runs: {RUNS}")


def cmd_train(a) -> None:
    if not a.labels:
        sys.exit("give --labels (true, perm, bern; comma list)")
    labels = strs(a.labels)
    for x in labels:
        if x not in GF.LABEL_SCHEMES:
            sys.exit(f"unknown label scheme {x!r}")
    if code_dirty():
        sys.exit("gf.py or gf_run.py differ from the committed version; commit first (sync.sh) and run in the mirror")
    d = RD.load_dataset(dataset_path())
    if d.N != N_EPISODES:
        sys.exit(f"dataset has {d.N} episodes, expected {N_EPISODES}")
    ds, vs, ks = data_identity(d)
    settings = make_settings(a.smoke, ds, vs, ks, d.N)
    if a.worker_id is None:
        if not a.smoke:
            check_formal_gates(a.run, settings)
        rj = pin_run(a, settings)
    else:
        rj = json.loads((run_dir(a.run) / "run.json").read_text())
        if rj["settings"] != settings or rj["config_sha"] != GF.config_sha(settings):
            sys.exit("worker: run.json differs from the settings of this start")
    cfg_sha = rj["config_sha"]
    jobs = all_jobs(settings, labels, strs(a.groups) if a.groups else None, ints(a.folds) if a.folds else None,
                    ints(a.seeds) if a.seeds else None)
    if a.worker_id is not None:
        do_worker(a, partition(jobs, a.worker_id, a.workers), d, settings, cfg_sha)
        return
    global LOG_FILE
    (run_dir(a.run) / "fits").mkdir(parents=True, exist_ok=True)
    (run_dir(a.run) / "logs").mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    LOG_FILE = run_dir(a.run) / "logs" / f"{stamp}_{'-'.join(labels)}_main.log"
    done = sum(fit_ok(a.run, j["id"], cfg_sha, ks, d.L)[0] for j in jobs)
    if done and not a.resume:
        log(f"{done} fits of this job list exist: give --resume")
        sys.exit(f"{done} fits of this job list exist: give --resume")
    log(f"run {a.run}: {len(jobs)} jobs ({','.join(labels)}), {done} complete; workers {a.workers}; "
        f"config_sha {cfg_sha}; commit {git_commit()}; code_sha {GF.code_sha()}; runner_sha {runner_sha()}")
    if a.workers <= 1:
        a.worker_id, a.workers = 0, 1
        do_worker(a, jobs, d, settings, cfg_sha)
    else:
        procs, files = [], []
        for i in range(a.workers):
            lf = open(run_dir(a.run) / "logs" / f"{stamp}_{'-'.join(labels)}_w{i}.log", "a")
            files.append(lf)
            procs.append(subprocess.Popen([sys.executable, "-B", __file__] + sys.argv[1:] + ["--worker-id", str(i)],
                                          stdout=lf, stderr=subprocess.STDOUT))
        rc = [p.wait() for p in procs]
        for lf in files:
            lf.close()
        log(f"workers finished, return codes {rc}")
        if any(rc):
            sys.exit(1)
    n_ok = sum(fit_ok(a.run, j["id"], cfg_sha, ks, d.L)[0] for j in jobs)
    log(f"run {a.run}: {n_ok} / {len(jobs)} fits of this job list complete")
    if n_ok != len(jobs):
        if stop_requested(a.run):
            log("STOP file present: run ended early")
            sys.exit(3)
        sys.exit(1)


def do_worker(a, jobs: list, d: RD.Data, settings: dict, cfg_sha: str) -> None:
    import torch
    RT.setup_torch(1)
    ks = settings["keys_sha"]
    todo = [j for j in jobs if not fit_ok(a.run, j["id"], cfg_sha, ks, d.L)[0]]
    pairs = sorted({(j["fold"], j["seed"]) for j in jobs})
    log(f"worker {a.worker_id}/{a.workers}: (fold, seed) {pairs}; {len(jobs)} jobs, {len(todo)} to do")
    if not todo:
        return
    device = pick_device()
    need_vis = any(j["group"] != "GF4" for j in todo)
    if need_vis:
        d = RD.load_dataset(dataset_path(), vis_file(), mmap_vis=False)
    if RD.keys_sha(d.keys) != ks:
        sys.exit("worker: keys_sha of the dataset differs from run.json")
    dd = RT.DevData(d, device, need_vis)
    splits = {f: RD.make_split(d, f) for f in settings["folds"]}
    labels = LabelCache(d, splits)
    gpu = torch.cuda.get_device_name(0)
    commit = git_commit()
    csha = GF.code_sha()
    rsha = runner_sha()
    for j in todo:
        if stop_requested(a.run):
            log("STOP file found; worker exits")
            return
        ok, why = fit_ok(a.run, j["id"], cfg_sha, ks, d.L)
        if ok:
            continue
        if why != "missing":
            log(f"{j['id']}: existing file incomplete ({why}); fitting again")
        sp = splits[j["fold"]]
        y_fit = labels.for_job(j)
        model, info = GF.fit_gf(dd, d, sp, y_fit, j["group"], GF.C, j["lr"], j["wd"], j["seed"],
                                max_epochs=settings["max_epochs"], patience=settings["patience"],
                                batch=settings["batch"])
        t1 = time.time()
        pc = GF.score_all(model, dd, j["group"], d.N, GF.C)
        meta = make_meta(a.run, j, settings, y_fit, sp, info, gpu, device, torch.__version__, commit, csha, rsha,
                         cfg_sha, ks, time.time() - t1)
        npz, pt = fit_paths(a.run, j["id"])
        save_fit(npz, pt, model, j["group"], meta, pc, sp.part(d.N), ks)
        log(f"{j['id']}: best epoch {info['best_epoch']} val {info['val_loss']:.4f} epochs {info['epochs_run']} "
            f"{info['train_time_s']:.1f} s")


# ----------------------------------------------------------------------------------------------------------------
def cmd_status(a) -> None:
    p = run_dir(a.run) / "run.json"
    if not p.exists():
        print(f"STATUS complete=0 expected=unknown (no run.json for {a.run})")
        return
    rj = json.loads(p.read_text())
    d = RD.load_dataset(dataset_path())
    settings = rj["settings"]
    jobs = all_jobs(settings, list(GF.LABEL_SCHEMES) if not rj["smoke"] else ["true"])
    cnt, bad, metas = {}, [], []
    for j in jobs:
        npz, pt = fit_paths(a.run, j["id"])
        ok, why, meta = check_fit_files(npz, pt, j["id"], rj["config_sha"], settings["keys_sha"], d.L)
        c = cnt.setdefault((j["labels"], j["group"]), [0, 0])
        c[0 if ok else 1] += 1
        if ok:
            metas.append(meta)
        elif why != "missing":
            bad.append((j["id"], why))
    print(f"run {a.run}  config_sha {rj['config_sha']}")
    print(f"{'labels':<6} {'group':<5} {'complete':>8} {'missing':>8}")
    for (lab, g), (n_ok, n_miss) in cnt.items():
        print(f"{lab:<6} {g:<5} {n_ok:>8} {n_miss:>8}")
    for fid, why in bad:
        print(f"incomplete file: {fid} ({why})")
    u = uniformity(metas)
    for k in REPORT_KEYS:
        print(f"{k:<14} " + "; ".join(f"{v} ({n})" for v, n in sorted(u["values"][k].items())))
    n_ok = sum(v[0] for v in cnt.values())
    print(f"STATUS complete={n_ok} expected={len(jobs)} uniform={'yes' if u['uniform'] else 'no'}")


# ----------------------------------------------------------------------------------------------------------------
def cmd_precheck(a) -> None:
    """Plan section 2 (data checks; no model, no score)."""
    import pandas as pd  # noqa: F401  (comp.pairs needs it)
    from comp import data as CD, pairs as CP, v3
    t0 = time.time()
    res, ok = dict(run=a.run, time=now_tpe(), commit=git_commit(), checks={}), True

    def chk(name, passed, **kw):
        nonlocal ok
        res["checks"][name] = dict(passed=bool(passed), **kw)
        ok &= bool(passed)

    d = RD.load_dataset(dataset_path(), vis_file(), mmap_vis=True)
    chk("n_episodes", d.N == N_EPISODES, value=int(d.N), expected=N_EPISODES)
    chk("vis_shape", tuple(d.V.shape) == (N_EPISODES, RD.T_MAX, RD.V_SLOT_DIM), value=list(d.V.shape))
    pairs = CP.build_pairs(GF.C)
    chk("pairs_c25", (pairs.n_pairs, pairs.n_cells, pairs.n_tasks) == (815, 151, 10),
        n_pairs=int(pairs.n_pairs), n_scenes=int(pairs.n_cells), n_tasks=int(pairs.n_tasks),
        expected=dict(n_pairs=815, n_scenes=151, n_tasks=10))
    man = json.loads(MANIFEST_V4.read_text())["inputs"]
    ds, vs = GF.sha256_file(dataset_path()), GF.sha256_file(vis_file())
    res["dataset_sha256"], res["vis_sha256"] = ds, vs
    vis_key = f"rq3/{vis_file().name}"
    chk("dataset_sha256", ds == man["rq3/dataset.npz"]["sha256"], value=ds,
        expected=man["rq3/dataset.npz"]["sha256"], source="audit/results/final_1223_v4/e1/manifest.json")
    chk("vis_sha256", vis_key in man and vs == man[vis_key]["sha256"], value=vs,
        expected=man.get(vis_key, {}).get("sha256"), source="audit/results/final_1223_v4/e1/manifest.json")
    # comp.v3.episodes() runs the order / fold / scene assertions of comp.v3 (score files, dataset.npz, splits.json)
    try:
        ep = v3.episodes()
        v3_ok, v3_err = True, ""
    except AssertionError as e:
        ep, v3_ok, v3_err = None, False, str(e)
    chk("v3_assertions", v3_ok, error=v3_err)
    e = CD.episodes()
    keys_ok = bool(np.array_equal(e.key.astype(str).to_numpy(), d.keys))
    chk("key_order_vs_comp_data", keys_ok)
    if ep is not None:
        chk("v3_keys_folds_scenes", bool(np.array_equal(ep.key.to_numpy(), d.keys)
                                         and np.array_equal(ep.fold.to_numpy(), d.fold)
                                         and np.array_equal(ep.g.to_numpy(), d.cell_id)
                                         and np.array_equal(ep.fail.to_numpy(), d.fail)))
    fo = CD.folds()
    chk("folds_vs_comp_data", bool(np.array_equal(np.array([int(str(fo[k]).split("_")[-1]) for k in d.keys]),
                                                  d.fold)))
    ki = d.key_index()
    miss = [k for k in list(pairs.f_key) + list(pairs.s_key) if str(k) not in ki]
    chk("pair_keys_in_rows", not miss, n_missing=len(miss), n_keys=2 * pairs.n_pairs)
    sizes, test_count = {}, np.zeros(d.N, int)
    split_ok = True
    for f in range(RD.N_FOLDS):
        sp = RD.make_split(d, f)
        cs = [set(np.unique(d.cell_id[x]).tolist()) for x in (sp.train, sp.val, sp.test)]
        disjoint = not (cs[0] & cs[1] or cs[0] & cs[2] or cs[1] & cs[2])
        sz = (len(sp.train), len(sp.val), len(sp.test))
        sizes[f] = dict(train=sz[0], val=sz[1], test=sz[2], scenes_disjoint=disjoint)
        split_ok &= disjoint and sz == SPLIT_SIZES
        test_count[sp.test] += 1
    chk("splits", split_ok, folds=sizes, expected=list(SPLIT_SIZES))
    chk("test_once", bool((test_count == 1).all()), n_not_once=int((test_count != 1).sum()))
    res["passed"] = bool(ok)
    res["seconds"] = round(time.time() - t0, 1)
    GF.write_json_atomic(out_dir(a.run) / "precheck.json", res)
    for k, v in res["checks"].items():
        print(f"{k:<26} {'pass' if v['passed'] else 'FAIL'}")
    print("PRECHECK", "PASSED" if ok else "FAILED", out_dir(a.run) / "precheck.json")
    if not ok:
        sys.exit(1)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", default=None)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--labels", default=None, help="comma list of true, perm, bern")
    ap.add_argument("--groups", default=None)
    ap.add_argument("--folds", default=None)
    ap.add_argument("--seeds", default=None)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--worker-id", type=int, default=None)
    ap.add_argument("--precheck", action="store_true")
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args()
    if a.precheck and a.status:
        sys.exit("--precheck and --status are separate commands")
    if a.precheck and a.run is None and not a.smoke:
        a.run = FORMAL
    resolve_args(a)
    if a.precheck:
        cmd_precheck(a)
    elif a.status:
        cmd_status(a)
    else:
        cmd_train(a)


if __name__ == "__main__":
    main()
