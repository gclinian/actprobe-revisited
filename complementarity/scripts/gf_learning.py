"""Training-length and data-amount supplement (EXPLORATORY RQ4 training diagnostic): plan file, data precheck, smoke
run, formal training, status and timing. Specification: docs/plan/PLAN_GF_LEARNING.md (sections 2-4, 6).

Groups GF4, GF6, GF7 (comp.gf); cutoff c = 25; folds 0-4; training seeds 0-2; the four grid configurations of
comp.rq3_train.grid_configs(); every fit 100 epochs (comp.gfl.fit_long). Batches (comp.gfl.BATCH_CELLS): K1 540,
K2 240, K3 720, K4 960 fits. This program trains and stores; it never computes or prints a test quantity.

  source <mirror>/complementarity/env.sh; P="nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning.py"
  CUDA_VISIBLE_DEVICES="" $P --write-plan --run gf_learning_v1     # plan.json (run dir and output dir)
  CUDA_VISIBLE_DEVICES="" $P --precheck --run gf_learning_v1       # data checks -> precheck.json, splits.csv
  export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=<i>     # the GPU picked by tools/gpu_status.sh
  $P --smoke                                                       # run gf_learning_smoke (see cmd_smoke)
  $P --timing --workers 4 --epochs 20                              # throughput, no fit file written
  $P --run gf_learning_v1 --batch K1 --resume --workers W
  $P --run gf_learning_v1 --status                                 # complete / missing per batch (no metric)

Files ($COMP_WORK/gated_fusion/<run>/): plan.json, fits/<id>.npz, fits/<id>.pt (format: comp.gfl), logs/, DONE_<batch>
(written by tools/gf_learning_driver.sh). Smoke: the 3-epoch fits live in fits_short/ (same ids as two of the 100-epoch
fits). Output directory $COMP_WORK/out/gf_learning/<run>/: plan.json, precheck.json, unit_tests.json, splits.csv,
timing.json.
Workers partition the jobs by (fold, seed); each worker loads the data once. Resume skips a fit only if its npz reads
back completely with the run's config_sha, the current code_sha (comp/gfl.py) and runner_sha (this file), and its .pt
reads back with states whose sha1 equal meta cand_state_sha1. A STOP file in the run directory ends every worker after
its current fit. The formal run starts only with a passing precheck.json and a unit_tests.json in which every test
passed for the current gfl.py, gf_learning.py and gf_learning_tests.py (real mode on cuda); every worker checks this
too.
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
import csv  # noqa: E402
import hashlib  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

from comp import gf as GF, gfl as GL, rq3_data as RD, rq3_train as RT, v4_train as V4  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
PLAN_DOC = "docs/plan/PLAN_GF_LEARNING.md"
MANIFEST_V4 = REPO / "audit" / "results" / "final_1223_v4" / "e1" / "manifest.json"
CODE_FILES = ("complementarity/src/comp/gfl.py", "complementarity/scripts/gf_learning.py")
TESTS_FILE = "complementarity/scripts/gf_learning_tests.py"
N_EPISODES = 3000
SPLIT_SIZES = (1920, 480, 600)
OLD_RUN = "gf25_v1"
SMOKE_SHORT_EPOCHS = 3
UNIFORM_KEYS = ("gpu_name", "code_sha", "runner_sha", "torch_version")
REPORT_KEYS = UNIFORM_KEYS + ("commit",)


def now_tpe() -> str:
    try:
        from datetime import datetime
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Asia/Taipei")).isoformat(timespec="seconds")
    except Exception:  # noqa: BLE001
        return time.strftime("%Y-%m-%dT%H:%M:%S%z")


LOG_FILE = None


def log(msg: str) -> None:
    line = f"[{now_tpe()}] {msg}"
    print(line, flush=True)
    if LOG_FILE is not None:
        with open(LOG_FILE, "a") as fh:
            fh.write(line + "\n")


def runner_sha() -> str:
    """sha256 of this file (complementarity/scripts/gf_learning.py), recorded in every fit (meta runner_sha)."""
    return GL.sha256_file(Path(__file__).resolve())


def strs(s):
    return [x for x in str(s).split(",") if x]


def run_dir(run: str) -> Path:
    return RD.work_dir() / "gated_fusion" / run


def out_dir(run: str) -> Path:
    return RD.work_dir() / "out" / "gf_learning" / run


def fits_dir(run: str, phase: str = "full") -> Path:
    return run_dir(run) / ("fits_short" if phase == "short" else "fits")


def fit_paths(run: str, fid: str, phase: str = "full") -> tuple:
    fd = fits_dir(run, phase)
    return fd / f"{fid}.npz", fd / f"{fid}.pt"


def dataset_path() -> Path:
    return RD.default_root() / "dataset.npz"


def vis_file() -> Path:
    return RD.vis_path(GL.FEATS)


def git_commit() -> str:
    try:
        return subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def code_dirty() -> bool:
    r = subprocess.run(["git", "-C", str(REPO), "diff", "--quiet", "HEAD", "--"] + list(CODE_FILES))
    return r.returncode != 0


def stop_requested(run: str) -> bool:
    return (run_dir(run) / "STOP").exists()


# ----------------------------------------------------------------------------------------------------------------
# settings, plan, jobs
def make_settings(smoke: bool, dataset_sha: str, vis_sha: str, keys_sha: str, n: int) -> dict:
    grid = RT.grid_configs()
    s = dict(c=GL.C, groups=list(GL.GROUPS), folds=list(range(RD.N_FOLDS)), seeds=[0, 1, 2],
             grid=[dict(cfg=g["cfg"], lr=g["lr"], wd=g["wd"]) for g in grid], max_epochs=GL.MAX_EPOCHS,
             patience_sim=GL.PATIENCE_SIM, batch=GL.BATCH, split_seed=RD.SPLIT_SEED, perm_seed=V4.PERM_SEED,
             perm_reps=list(GL.PERM_REPS), subset_seeds=list(GL.SUBSET_SEEDS), fractions=list(GL.FRACTIONS),
             scenes_per_task={str(k): v for k, v in GL.SCENES_PER_TASK.items()}, u_step=GL.U_STEP, u_max=GL.U_MAX,
             candidates=list(GL.CANDIDATES), tol=GL.TOL, feats=GL.FEATS, dataset_sha256=dataset_sha,
             vis_sha256=vis_sha, keys_sha=keys_sha, n_episodes=int(n))
    if smoke:
        s.update(folds=[0], seeds=[0], grid=[s["grid"][0]], smoke_short_epochs=SMOKE_SHORT_EPOCHS)
    return s


def all_jobs(settings: dict, smoke: bool, batches=None) -> list:
    """Formal: the jobs of the given batches (default all) in batch order; within a batch labels -> fraction ->
    subset -> group -> fold -> seed -> cfg. Smoke: phase "short" (GF4, GF6, GF7 at 100 %, smoke_short_epochs) and
    phase "full" (GF7 at 100 %, GF4 at 25 % subset 1; 100 epochs), fold 0, seed 0, first grid configuration."""
    grid = settings["grid"]
    if smoke:
        jobs = []
        for phase, cells, ep in (("short", [("GF4", 100, 0), ("GF6", 100, 0), ("GF7", 100, 0)],
                                  settings["smoke_short_epochs"]),
                                 ("full", [("GF7", 100, 0), ("GF4", 25, 1)], settings["max_epochs"])):
            for g, frac, u in cells:
                gc = grid[0]
                jobs.append(dict(batch=phase, phase=phase, labels="true", perm_rep=None, group=g, fraction=frac,
                                 subset=u, subset_seed=GL.subset_seed_of(u), fold=0, seed=0, cfg=gc["cfg"],
                                 lr=gc["lr"], wd=gc["wd"], max_epochs=ep,
                                 id=GL.fit_id("true", g, frac, u, 0, 0, gc["cfg"])))
        if batches is not None:
            jobs = [j for j in jobs if j["phase"] in batches]
        return jobs
    batches = list(GL.BATCHES) if batches is None else list(batches)
    jobs = []
    for b in batches:
        for j in GL.batch_jobs(b, settings["folds"], settings["seeds"], grid):
            j.update(phase="full", max_epochs=settings["max_epochs"])
            jobs.append(j)
    ids = [j["id"] for j in jobs]
    assert len(ids) == len(set(ids)), "duplicate job id across batches"
    return jobs


def comparisons() -> list:
    """Plan section 5 (direction: first minus second). A-* and B-* are the readings; the rest is descriptive."""
    def lv(group, frac, cand, u=None):
        return dict(group=group, fraction=frac, subset=(0 if frac == 100 else 1) if u is None else u, cand=cand)
    return [
        dict(id="A-D10", kind="diff", a=lv("GF7", 100, "A10"), b=lv("GF4", 100, "A10"), status="reading"),
        dict(id="A-D100", kind="diff", a=lv("GF7", 100, "A100"), b=lv("GF4", 100, "A100"), status="reading"),
        dict(id="A-DD", kind="diff_of_diff", a="A-D100", b="A-D10", status="reading (main reading of A)"),
        dict(id="A-OWN7", kind="diff", a=lv("GF7", 100, "A100"), b=lv("GF7", 100, "A10"), status="reading"),
        dict(id="A-OWN4", kind="diff", a=lv("GF4", 100, "A100"), b=lv("GF4", 100, "A10"), status="reading"),
        dict(id="B-D25", kind="diff", a=lv("GF7", 25, "A100"), b=lv("GF4", 25, "A100"), status="reading"),
        dict(id="B-D100", kind="diff", a=lv("GF7", 100, "A100"), b=lv("GF4", 100, "A100"), status="reading",
             note="equal to A-D100"),
        dict(id="B-DD", kind="diff_of_diff", a="B-D100", b="B-D25", status="reading (main reading of B)"),
        dict(id="descriptive", kind="list", status="descriptive only",
             items=["levels of every group under every rule", "D at 50 and 75 percent", "every item under ARANK and "
                    "U700", "data curve under A10", "GF7 - GF6 and the GF6 items", "ARANK - A100", "per training seed",
                    "K3 per subset and the mean of the three subsets", "K4 per permutation",
                    "comparison with gf25_v1, M4, M7"]),
    ]


def eval_rules() -> dict:
    return dict(
        risk_score="max of the sigmoid scores over the valid calls 0..24 (rq3_train.running_max_at)",
        pairs="comp.pairs.build_pairs(25): 815 pairs, 151 scenes, 10 tasks; out-of-fold scores", tie_tol=GL.TOL,
        pair_value="1 failing higher / 0.5 |diff| <= 1e-6 / 0", seed_mean="per pair mean over seeds 0-2, then mean "
        "over pairs", bootstrap=dict(scheme="init", n_boot=2000, seed=20261118, level=0.95,
                                     note="differences per pair, shared resample weights"),
        selection=dict(A10_A100_U700="lowest candidate validation BCE over the 4 grid cells, ties smallest cfg name",
                       ARANK="highest validation AUROC over the 4 grid cells, ties lower BCE, earlier epoch, smaller "
                             "cfg name"),
        main_rule_B="A100; A10 and U700 sensitivity readings",
        negative_control="perm0: level condition = every permuted model set of the comparison has interval lower "
                         "bound <= 0.5; difference condition = the same comparison under perm0 has an interval "
                         "containing 0; otherwise or if missing: not judged",
        reading="lower bound > 0 higher; upper bound < 0 lower; else cannot be distinguished; unrounded intervals",
        perm_reps="K4 listed in full; formal judgement uses perm0 only; 'control unstable' if 2+ of 5 fail",
        overfit_sign="val BCE at the last epoch above the minimum and train BCE at the last epoch below the train BCE "
                     "at the minimum; proportion only, descriptive")


def data_identity(d: RD.Data) -> tuple:
    return GL.sha256_file(dataset_path()), GL.sha256_file(vis_file()), RD.keys_sha(d.keys)


def plan_content(run: str, settings: dict, smoke: bool) -> dict:
    jobs = all_jobs(settings, smoke)
    batches = {}
    for j in jobs:
        batches.setdefault(j["batch"], []).append(j["id"])
    if not smoke:
        for b, n in GL.BATCH_SIZES.items():
            assert len(batches[b]) == n, (b, len(batches[b]))
    pd_path = REPO / PLAN_DOC
    return dict(run=run, smoke=bool(smoke), settings=settings, config_sha=GL.config_sha(settings), batches=batches,
                comparisons=comparisons(), eval_rules=eval_rules(), plan_doc=PLAN_DOC,
                plan_doc_sha256=GL.sha256_file(pd_path), written_at=now_tpe())


PLAN_COMPARE_KEYS = ("run", "smoke", "settings", "config_sha", "batches", "comparisons", "eval_rules", "plan_doc",
                     "plan_doc_sha256")


def write_plan(run: str, settings: dict, smoke: bool) -> dict:
    """Write plan.json into the run directory and the output directory; refuse to overwrite a different plan (all
    keys but written_at compared). Returns the plan in force."""
    new = plan_content(run, settings, smoke)
    paths = [run_dir(run) / "plan.json", out_dir(run) / "plan.json"]
    for p in paths:
        if p.exists():
            old = json.loads(p.read_text())
            diff = [k for k in PLAN_COMPARE_KEYS if json.dumps(old.get(k), sort_keys=True)
                    != json.dumps(new[k], sort_keys=True)]
            if diff:
                sys.exit(f"{p} exists with different {diff}; a plan cannot change")
    cur = None
    for p in paths:
        if p.exists():
            cur = json.loads(p.read_text())
            break
    cur = cur or new
    for p in paths:
        if not p.exists():
            GF.write_json_atomic(p, cur)
    return cur


def load_plan(run: str, settings: dict) -> dict:
    p = run_dir(run) / "plan.json"
    if not p.exists():
        sys.exit(f"missing {p}: run --write-plan --run {run} first")
    pl = json.loads(p.read_text())
    if pl["settings"] != settings or pl["config_sha"] != GL.config_sha(settings) \
            or GL.config_sha(pl["settings"]) != pl["config_sha"]:
        sys.exit("plan.json settings differ from this start; the settings of a run cannot change")
    return pl


# ----------------------------------------------------------------------------------------------------------------
# fit files
def check_fit_files(npz: Path, pt: Path, job: dict, cfg_sha: str, csha: str, rsha: str, keys_sha: str,
                    L: np.ndarray, part: np.ndarray | None = None, c: int = GL.C) -> tuple:
    """(True, "", meta) if both files of a fit read back completely: npz with every meta key, status ok, this id, the
    run's config_sha, the given code_sha and runner_sha, keys_sha, array shapes / dtypes, the NaN pattern of L in all
    four candidates, part equal to the expected part (if given), hist rows = epochs 1..max_epochs, 14 ucheck rows;
    .pt readable (weights_only) with the same meta and states whose sha1 equal meta cand_state_sha1. Else
    (False, reason, None)."""
    fid = job["id"]
    if not npz.exists():
        return False, "missing", None
    if not pt.exists():
        return False, "no .pt", None
    try:
        with np.load(npz, allow_pickle=False) as z:
            meta = json.loads(str(z["meta"]))
            pc, pa, hist, uc, ks = z["percall"], z["part"], z["hist"], z["ucheck"], str(z["keys_sha"])
    except Exception as e:  # noqa: BLE001
        return False, f"unreadable ({type(e).__name__})", None
    miss = [k for k in GL.META_KEYS if k not in meta]
    if miss:
        return False, f"meta keys missing {miss}", None
    if meta["status"] != "ok" or meta["id"] != fid:
        return False, "status / id", None
    if meta["config_sha"] != cfg_sha:
        return False, "config_sha differs", None
    if meta["code_sha"] != csha:
        return False, "code_sha differs", None
    if meta["runner_sha"] != rsha:
        return False, "runner_sha differs", None
    if ks != keys_sha or meta["keys_sha"] != keys_sha:
        return False, "keys_sha differs", None
    n, E = len(L), int(job["max_epochs"])
    if pc.shape != (len(GL.CANDIDATES), n, c) or pc.dtype != np.float32 or pa.shape != (n,) or pa.dtype != np.int8:
        return False, "array shapes", None
    if hist.shape != (E, len(GL.HIST_COLS)) or hist.dtype != np.float64 or uc.shape != (GL.N_UCHECK, 3):
        return False, "hist / ucheck shapes", None
    if not np.array_equal(hist[:, 0], np.arange(1, E + 1)) or meta["epochs_run"] != E:
        return False, "epochs", None
    if not np.isfinite(hist[:, [1, 2, 5, 6]]).all():
        return False, "non-finite history", None
    pat = np.arange(c)[None, :] >= np.minimum(L, c)[:, None]
    if not all(np.array_equal(np.isnan(pc[k]), pat) for k in range(len(GL.CANDIDATES))):
        return False, "NaN pattern differs from L", None
    if part is not None and not np.array_equal(pa, part):
        return False, "part differs", None
    for k in ("group", "fraction", "subset", "fold", "seed", "cfg", "labels"):
        if meta[k] != job[k]:
            return False, f"meta {k} differs from the job", None
    try:
        import torch
        obj = torch.load(pt, map_location="cpu", weights_only=True)
        states, ckey, pmeta = obj["states"], obj["cand_key"], obj["meta"]
    except Exception as e:  # noqa: BLE001
        return False, f".pt unreadable ({type(e).__name__})", None
    if json.dumps(pmeta, sort_keys=True) != json.dumps(meta, sort_keys=True):
        return False, ".pt meta differs from npz meta", None
    for cand in GL.CANDIDATES:
        k = ckey.get(cand)
        if k not in states or GL.sd_sha1(states[k]) != meta["cand_state_sha1"][cand]:
            return False, f".pt state sha1 of {cand} differs from meta", None
    return True, "", meta


def make_meta(run: str, job: dict, settings: dict, y_fit: np.ndarray, sp_full: RD.Split, sp_sub: RD.Split,
              info: dict, gpu: str, device: str, torch_version: str, commit: str, csha: str, rsha: str, cfg_sha: str,
              ks: str, extra: dict | None = None) -> dict:
    unused = int(len(sp_full.train) - len(sp_sub.train))
    meta = dict(run=run, id=job["id"], labels=job["labels"], perm_rep=job["perm_rep"], group=job["group"], c=GL.C,
                fold=job["fold"], seed=job["seed"], cfg=job["cfg"], lr=job["lr"], wd=job["wd"],
                fraction=job["fraction"], subset=job["subset"], subset_seed=job["subset_seed"],
                n_train_scenes=int(len(sp_sub.train_cells)), n_train=int(len(sp_sub.train)), n_train_unused=unused,
                n_val=int(len(sp_full.val)), n_test=int(len(sp_full.test)), max_epochs=int(job["max_epochs"]),
                epochs_run=info["epochs_run"], cand=info["cand"], cand_state_sha1=info["cand_state_sha1"],
                n_val_pairs=info["n_val_pairs"], overfit_sign=info["overfit_sign"],
                train_time_s=info["train_time_s"], n_params=info["n_params"], seed_int=info["seed_int"],
                y_fit_sha=GL.y_fit_sha(y_fit), subset_sha=GL.rows_sha(sp_sub.train), init_sha1=info["init_sha1"],
                gpu_name=str(gpu), device=str(device), torch_version=str(torch_version), commit=commit,
                code_sha=csha, runner_sha=rsha, config_sha=cfg_sha, keys_sha=ks, patience_sim=settings["patience_sim"],
                batch_size=settings["batch"], batch=job["batch"], slot_group=info["slot_group"],
                n_ucheck=info["n_ucheck"])
    assert meta["y_fit_sha"] == info["y_fit_sha"] and meta["subset_sha"] == info["subset_sha"]
    if extra:
        meta.update(extra)
    meta.update(status="ok", finished_at=now_tpe())
    miss = [k for k in GL.META_KEYS if k not in meta]
    assert not miss, miss
    json.dumps(meta)
    return meta


def save_fit(npz: Path, pt: Path, states: dict, dims: dict, group: str, meta: dict, pc: np.ndarray,
             part: np.ndarray, hist: np.ndarray, ucheck: np.ndarray, ks: str) -> None:
    """.pt first, then .npz; each through a temporary file and os.replace."""
    st, key = GL.dedup_states(states)
    assert key == meta["cand_state_sha1"]
    npz.parent.mkdir(parents=True, exist_ok=True)
    GF.torch_save_atomic(pt, dict(states=st, cand_key=key, dims=dict(dims), group=group, meta=meta))
    GF.save_npz_atomic(npz, meta=np.array(json.dumps(meta)), percall=pc.astype(np.float32), part=part.astype(np.int8),
                       hist=np.asarray(hist, np.float64), ucheck=np.asarray(ucheck, np.float64),
                       keys_sha=np.array(ks))


def uniformity(metas: list) -> dict:
    vals = {k: {} for k in REPORT_KEYS}
    for m in metas:
        for k in REPORT_KEYS:
            v = str(m.get(k))
            vals[k][v] = vals[k].get(v, 0) + 1
    return dict(values=vals, uniform=bool(metas) and all(len(vals[k]) == 1 and "None" not in vals[k]
                                                         for k in UNIFORM_KEYS))


def partition(jobs: list, worker_id: int, workers: int) -> list:
    fs = sorted({(j["fold"], j["seed"]) for j in jobs})
    mine = {fs[k] for k in range(len(fs)) if k % workers == worker_id}
    return [j for j in jobs if (j["fold"], j["seed"]) in mine]


# ----------------------------------------------------------------------------------------------------------------
# data of a worker
class Ctx:
    """Splits, subsets and labels of one worker (the group never enters the labels)."""

    def __init__(self, d: RD.Data, folds):
        self.d = d
        self.splits = {f: RD.make_split(d, f) for f in folds}
        self._sub, self._y, self._part = {}, {}, {}

    def sub(self, fold: int, fraction: int, u: int) -> RD.Split:
        k = (fold, fraction, u)
        if k not in self._sub:
            self._sub[k] = GL.subset_split(self.d, self.splits[fold], fraction, GL.subset_seed_of(u))
        return self._sub[k]

    def part(self, fold: int, fraction: int, u: int) -> np.ndarray:
        k = (fold, fraction, u)
        if k not in self._part:
            self._part[k] = GL.part_array(self.d.N, self.splits[fold], self.sub(fold, fraction, u))
        return self._part[k]

    def labels(self, labels: str, fold: int, fraction: int, u: int, seed: int) -> np.ndarray:
        k = (labels, fold, fraction, u, seed)
        if k not in self._y:
            self._y[k] = GL.fit_labels_l(self.d, self.splits[fold], self.sub(fold, fraction, u), labels, seed)
        return self._y[k]

    def for_job(self, j: dict) -> tuple:
        sp_full = self.splits[j["fold"]]
        sp_sub = self.sub(j["fold"], j["fraction"], j["subset"])
        y = self.labels(j["labels"], j["fold"], j["fraction"], j["subset"], j["seed"])
        return sp_full, sp_sub, y, self.part(j["fold"], j["fraction"], j["subset"])


def pick_device() -> str:
    import torch
    if not os.environ.get("CUDA_VISIBLE_DEVICES"):
        sys.exit("CUDA_VISIBLE_DEVICES is not set: export the GPU picked by tools/gpu_status.sh")
    if os.environ.get("CUDA_DEVICE_ORDER") != "PCI_BUS_ID":
        sys.exit("export CUDA_DEVICE_ORDER=PCI_BUS_ID (the index of tools/gpu_status.sh is the PCI bus order)")
    if not torch.cuda.is_available():
        sys.exit("CUDA is not available: the training runs on a GPU only")
    return "cuda"


def load_worker_data(need_vis: bool) -> RD.Data:
    if need_vis:
        return RD.load_dataset(dataset_path(), vis_file(), mmap_vis=False)
    return RD.load_dataset(dataset_path())


def run_one(ctx: Ctx, dd, j: dict, run: str, settings: dict, cfg_sha: str, ks: str, env: dict) -> tuple:
    """Fit, score and save one job; returns (meta, seconds of the whole job)."""
    import torch
    t_job = time.time()
    d = ctx.d
    sp_full, sp_sub, y_fit, part = ctx.for_job(j)
    if dd.device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    model, states, info = GL.fit_long(dd, d, sp_sub, y_fit, j["group"], GL.C, j["lr"], j["wd"], j["seed"],
                                      max_epochs=j["max_epochs"], patience_sim=settings["patience_sim"],
                                      batch=settings["batch"])
    t1 = time.time()
    pc = GL.score_cands(model, states, dd, j["group"], d.N, GL.C)
    extra = dict(score_time_s=time.time() - t1)
    if dd.device == "cuda":
        extra["gpu_peak_alloc_mib"] = round(torch.cuda.max_memory_allocated() / 2 ** 20, 1)
        extra["gpu_peak_reserved_mib"] = round(torch.cuda.max_memory_reserved() / 2 ** 20, 1)
    meta = make_meta(run, j, settings, y_fit, sp_full, sp_sub, info, env["gpu"], dd.device, env["torch"],
                     env["commit"], env["csha"], env["rsha"], cfg_sha, ks, extra)
    npz, pt = fit_paths(run, j["id"], j["phase"])
    save_fit(npz, pt, states, model.dims, j["group"], meta, pc, part, info["hist"], info["ucheck"], ks)
    return meta, time.time() - t_job


# ----------------------------------------------------------------------------------------------------------------
def resolve_run(a) -> None:
    if a.smoke:
        if a.run not in (None, GL.SMOKE):
            sys.exit(f"--smoke uses the run name '{GL.SMOKE}' only")
        a.run = GL.SMOKE
    if a.run is None:
        a.run = GL.FORMAL
    if a.run not in GL.RUNS:
        sys.exit(f"unknown run {a.run!r}; runs: {GL.RUNS}")


def current_settings(run: str) -> tuple:
    d = RD.load_dataset(dataset_path())
    if d.N != N_EPISODES:
        sys.exit(f"dataset has {d.N} episodes, expected {N_EPISODES}")
    ds, vs, ks = data_identity(d)
    return d, make_settings(run == GL.SMOKE, ds, vs, ks, d.N)


def tests_sha() -> str:
    """sha256 of complementarity/scripts/gf_learning_tests.py (recorded in unit_tests.json as tests_sha)."""
    return GL.sha256_file(REPO / TESTS_FILE)


def check_formal_gates(run: str, settings: dict, od: Path | None = None) -> None:
    """Exit unless the output directory holds a passing precheck.json made with the run's data files and a complete,
    passing unit_tests.json made with the current gfl.py, gf_learning.py and gf_learning_tests.py, whose real mode ran
    on cuda. Checked by every formal start, also by a worker started with --worker-id."""
    od = out_dir(run) if od is None else od
    pc, ut = od / "precheck.json", od / "unit_tests.json"
    if not pc.exists():
        sys.exit(f"missing {pc}: run --precheck first")
    p = json.loads(pc.read_text())
    if not p.get("passed"):
        sys.exit("precheck.json did not pass")
    if p.get("dataset_sha256") != settings["dataset_sha256"] or p.get("vis_sha256") != settings["vis_sha256"]:
        sys.exit("precheck.json was made with other data files")
    if not ut.exists():
        sys.exit(f"missing {ut}: run gf_learning_tests.py --synthetic and --real first")
    u = json.loads(ut.read_text())
    if not (u.get("all_passed") and u.get("complete")):
        sys.exit("unit_tests.json: not every test passed (or a mode is missing)")
    if u.get("code_sha") != GL.code_sha():
        sys.exit("unit_tests.json was made with another version of comp/gfl.py")
    if u.get("runner_sha") != runner_sha():
        sys.exit("unit_tests.json was made with another version of scripts/gf_learning.py")
    if u.get("tests_sha") != tests_sha():
        sys.exit("unit_tests.json was made with another version of scripts/gf_learning_tests.py")
    modes = u.get("modes", {})
    if any(modes.get(m, {}).get("tests_sha") != u.get("tests_sha") or not modes.get(m, {}).get("all_passed")
           for m in ("synthetic", "real")):
        sys.exit("unit_tests.json: a mode did not pass or was made with another test file")
    if modes["real"].get("device") != "cuda":
        sys.exit("unit_tests.json: the real mode did not run on cuda")


def cmd_write_plan(a) -> None:
    d, settings = current_settings(a.run)
    pl = write_plan(a.run, settings, a.run == GL.SMOKE)
    print(f"plan.json run {a.run} config_sha {pl['config_sha']} batches "
          + ", ".join(f"{k} {len(v)}" for k, v in pl["batches"].items()))


def cmd_train(a, phases=None) -> int:
    """Train the jobs of the given batches (formal) or smoke phases. Returns the number of jobs that were to do in
    this start (after the resume check)."""
    if code_dirty():
        sys.exit("gfl.py or gf_learning.py differ from the committed version; commit first (sync.sh) and run in the "
                 "mirror")
    smoke = a.run == GL.SMOKE
    d, settings = current_settings(a.run)
    if smoke:
        pl = write_plan(a.run, settings, True)
        sel = phases
    else:
        pl = load_plan(a.run, settings)
        if not a.batch:
            sys.exit("give --batch (K1, K2, K3, K4; comma list)")
        sel = strs(a.batch)
        for b in sel:
            if b not in GL.BATCHES:
                sys.exit(f"unknown batch {b!r}")
        check_formal_gates(a.run, settings)                       # also in a worker started with --worker-id
    cfg_sha = pl["config_sha"]
    jobs = all_jobs(settings, smoke, sel)
    tag = "-".join(sel)
    if a.worker_id is not None:
        return do_worker(a, partition(jobs, a.worker_id, a.workers), d, settings, cfg_sha, tag)
    global LOG_FILE
    fits_dir(a.run, "full").mkdir(parents=True, exist_ok=True)
    if smoke:
        fits_dir(a.run, "short").mkdir(parents=True, exist_ok=True)
    (run_dir(a.run) / "logs").mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    LOG_FILE = run_dir(a.run) / "logs" / f"{stamp}_{tag}_main.log"
    csha, rsha, ks = GL.code_sha(), runner_sha(), settings["keys_sha"]
    ctx = Ctx(d, settings["folds"])

    def ok(j):
        npz, pt = fit_paths(a.run, j["id"], j["phase"])
        return check_fit_files(npz, pt, j, cfg_sha, csha, rsha, ks, d.L,
                               ctx.part(j["fold"], j["fraction"], j["subset"]))[0]

    done = sum(ok(j) for j in jobs)
    if done and not a.resume:
        log(f"{done} fits of this job list exist: give --resume")
        sys.exit(2)
    log(f"run {a.run}: {len(jobs)} jobs ({tag}), {done} complete; workers {a.workers}; config_sha {cfg_sha}; "
        f"commit {git_commit()}; code_sha {csha}; runner_sha {rsha}")
    if a.workers <= 1:
        a.worker_id, a.workers = 0, 1
        n_todo = do_worker(a, jobs, d, settings, cfg_sha, tag)
    else:
        procs, files = [], []
        for i in range(a.workers):
            lf = open(run_dir(a.run) / "logs" / f"{stamp}_{tag}_w{i}.log", "a")
            files.append(lf)
            cmd = [sys.executable, "-B", __file__, "--run", a.run, "--workers", str(a.workers), "--worker-id", str(i)]
            cmd += ["--batch", ",".join(sel)] if not smoke else ["--smoke", "--phase", ",".join(sel)]
            procs.append(subprocess.Popen(cmd, stdout=lf, stderr=subprocess.STDOUT))
        rc = [p.wait() for p in procs]
        for lf in files:
            lf.close()
        log(f"workers finished, return codes {rc}")
        n_todo = len(jobs) - done
        if any(rc):
            sys.exit(1)
    n_ok = sum(ok(j) for j in jobs)
    log(f"run {a.run}: {n_ok} / {len(jobs)} fits of this job list complete")
    if n_ok != len(jobs):
        if stop_requested(a.run):
            log("STOP file present: run ended early")
            sys.exit(3)
        sys.exit(1)
    return n_todo


def do_worker(a, jobs: list, d: RD.Data, settings: dict, cfg_sha: str, tag: str) -> int:
    """Fit the jobs of one worker that are not complete; writes logs/worker_summary_<tag>_w<id>.json (tag = the
    requested batches or smoke phases, also when the worker has no job)."""
    import torch
    RT.setup_torch(1)
    ks = settings["keys_sha"]
    csha, rsha = GL.code_sha(), runner_sha()
    ctx = Ctx(d, settings["folds"])

    def chk(j):
        npz, pt = fit_paths(a.run, j["id"], j["phase"])
        return check_fit_files(npz, pt, j, cfg_sha, csha, rsha, ks, d.L,
                               ctx.part(j["fold"], j["fraction"], j["subset"]))

    todo = [j for j in jobs if not chk(j)[0]]
    pairs = sorted({(j["fold"], j["seed"]) for j in jobs})
    log(f"worker {a.worker_id}/{a.workers}: (fold, seed) {pairs}; {len(jobs)} jobs, {len(todo)} to do")
    summ = dict(worker=a.worker_id, jobs=len(jobs), todo=len(todo), done=[], time=now_tpe())
    if todo:
        device = pick_device()
        need_vis = any(j["group"] != "GF4" for j in todo)
        if need_vis:
            d = load_worker_data(True)
            ctx = Ctx(d, settings["folds"])
        if RD.keys_sha(d.keys) != ks:
            sys.exit("worker: keys_sha of the dataset differs from plan.json")
        dd = RT.DevData(d, device, need_vis)
        env = dict(gpu=torch.cuda.get_device_name(0), torch=torch.__version__, commit=git_commit(), csha=csha,
                   rsha=rsha)
        for j in todo:
            if stop_requested(a.run):
                log("STOP file found; worker exits")
                break
            ok, why, _ = chk(j)
            if ok:
                continue
            if why != "missing":
                log(f"{j['id']}: existing file incomplete ({why}); fitting again")
            meta, sec = run_one(ctx, dd, j, a.run, settings, cfg_sha, ks, env)
            summ["done"].append(dict(id=j["id"], seconds=round(sec, 2), train_time_s=round(meta["train_time_s"], 2),
                                     score_time_s=round(meta["score_time_s"], 2),
                                     gpu_peak_alloc_mib=meta.get("gpu_peak_alloc_mib"),
                                     gpu_peak_reserved_mib=meta.get("gpu_peak_reserved_mib")))
            cm = meta["cand"]
            log(f"{j['id']}: A10 ep {cm['A10']['epoch']} (stop {cm['A10']['stop_epoch']}) A100 ep "
                f"{cm['A100']['epoch']} ARANK ep {cm['ARANK']['epoch']} U700 upd {cm['U700']['updates']}; "
                f"{meta['train_time_s']:.1f} s train, {sec:.1f} s job")
    GF.write_json_atomic(run_dir(a.run) / "logs" / f"worker_summary_{tag}_w{a.worker_id}.json", summ)
    return len(todo)


# ----------------------------------------------------------------------------------------------------------------
def cmd_status(a) -> None:
    p = run_dir(a.run) / "plan.json"
    if not p.exists():
        print(f"STATUS complete=0 expected=unknown (no plan.json for {a.run})")
        return
    pl = json.loads(p.read_text())
    settings = pl["settings"]
    smoke = bool(pl["smoke"])
    d = RD.load_dataset(dataset_path())
    ctx = Ctx(d, settings["folds"])
    csha, rsha, ks = GL.code_sha(), runner_sha(), settings["keys_sha"]
    jobs = all_jobs(settings, smoke)
    if a.batch:
        jobs = [j for j in jobs if j["batch"] in strs(a.batch)]
    by_batch = {}
    for j in jobs:
        by_batch.setdefault(j["batch"], []).append(j)
    print(f"run {a.run}  config_sha {pl['config_sha']}  code_sha {csha}  runner_sha {rsha}")
    tot_ok, tot_exp, all_metas = 0, 0, []
    for b, js in by_batch.items():
        cnt, bad, metas = {}, [], []
        for j in js:
            npz, pt = fit_paths(a.run, j["id"], j["phase"])
            ok, why, meta = check_fit_files(npz, pt, j, pl["config_sha"], csha, rsha, ks, d.L,
                                            ctx.part(j["fold"], j["fraction"], j["subset"]))
            k = (j["labels"], j["fraction"], j["subset"], j["group"])
            c = cnt.setdefault(k, [0, 0])
            c[0 if ok else 1] += 1
            if ok:
                metas.append(meta)
            elif why != "missing":
                bad.append((j["id"], why))
        print(f"-- batch {b}")
        print(f"   {'labels':<6} {'pct':>4} {'u':>2} {'group':<5} {'complete':>8} {'missing':>8}")
        for (lab, fr, u, g), (n_ok, n_miss) in cnt.items():
            print(f"   {lab:<6} {fr:>4} {u:>2} {g:<5} {n_ok:>8} {n_miss:>8}")
        for fid, why in bad:
            print(f"   incomplete file: {fid} ({why})")
        un = uniformity(metas)
        for k in REPORT_KEYS:
            print(f"   {k:<14} " + "; ".join(f"{v} ({n})" for v, n in sorted(un["values"][k].items())))
        n_ok = len(metas)
        print(f"BATCH {b} complete={n_ok} expected={len(js)} uniform={'yes' if un['uniform'] else 'no'}")
        tot_ok += n_ok
        tot_exp += len(js)
        all_metas += metas
    un = uniformity(all_metas)
    print(f"STATUS complete={tot_ok} expected={tot_exp} uniform={'yes' if un['uniform'] else 'no'}")


# ----------------------------------------------------------------------------------------------------------------
def cmd_precheck(a) -> None:
    """Plan section 6 step 2 (data checks; no model, no score)."""
    import pandas as pd  # noqa: F401  (comp.pairs needs it)
    from comp import data as CD, pairs as CP
    t0 = time.time()
    res, ok = dict(run=a.run, time=now_tpe(), commit=git_commit(), checks={}), True

    def chk(name, passed, **kw):
        nonlocal ok
        res["checks"][name] = dict(passed=bool(passed), **kw)
        ok &= bool(passed)

    d = RD.load_dataset(dataset_path(), vis_file(), mmap_vis=True)
    chk("n_episodes", d.N == N_EPISODES, value=int(d.N), expected=N_EPISODES)
    chk("vis_shape", tuple(d.V.shape) == (N_EPISODES, RD.T_MAX, RD.V_SLOT_DIM), value=list(d.V.shape))
    pairs = CP.build_pairs(GL.C)
    chk("pairs_c25", (pairs.n_pairs, pairs.n_cells, pairs.n_tasks) == (815, 151, 10),
        n_pairs=int(pairs.n_pairs), n_scenes=int(pairs.n_cells), n_tasks=int(pairs.n_tasks),
        expected=dict(n_pairs=815, n_scenes=151, n_tasks=10))
    man = json.loads(MANIFEST_V4.read_text())["inputs"]
    ds, vs = GL.sha256_file(dataset_path()), GL.sha256_file(vis_file())
    res["dataset_sha256"], res["vis_sha256"], res["keys_sha"] = ds, vs, RD.keys_sha(d.keys)
    vis_key = f"rq3/{vis_file().name}"
    chk("dataset_sha256", ds == man["rq3/dataset.npz"]["sha256"], value=ds,
        expected=man["rq3/dataset.npz"]["sha256"], source="audit/results/final_1223_v4/e1/manifest.json")
    chk("vis_sha256", vis_key in man and vs == man[vis_key]["sha256"], value=vs,
        expected=man.get(vis_key, {}).get("sha256"), source="audit/results/final_1223_v4/e1/manifest.json")
    e = CD.episodes()
    chk("key_order_vs_comp_data", bool(np.array_equal(e.key.astype(str).to_numpy(), d.keys)
                                       and np.array_equal(e.n_calls.to_numpy(), d.n_calls)
                                       and np.array_equal(e.in_E.to_numpy(), d.in_E)))
    ki = d.key_index()
    miss = [k for k in list(pairs.f_key) + list(pairs.s_key) if str(k) not in ki]
    chk("pair_keys_in_rows", not miss, n_missing=len(miss), n_keys=2 * pairs.n_pairs)
    # splits
    sizes, test_count, split_ok, splits = {}, np.zeros(d.N, int), True, {}
    for f in range(RD.N_FOLDS):
        sp = RD.make_split(d, f)
        splits[f] = sp
        cs = [set(np.unique(d.cell_id[x]).tolist()) for x in (sp.train, sp.val, sp.test)]
        disjoint = not (cs[0] & cs[1] or cs[0] & cs[2] or cs[1] & cs[2])
        sz = (len(sp.train), len(sp.val), len(sp.test))
        sizes[f] = dict(train=sz[0], val=sz[1], test=sz[2], scenes_disjoint=disjoint)
        split_ok &= disjoint and sz == SPLIT_SIZES
        test_count[sp.test] += 1
    chk("splits", split_ok, folds=sizes, expected=list(SPLIT_SIZES))
    chk("test_once", bool((test_count == 1).all()), n_not_once=int((test_count != 1).sum()))
    # validation pairs under true labels (every fold must have some)
    vp = {}
    for f, sp in splits.items():
        fv, sv = GL.val_pairs(d, sp, GL.fit_labels_l(d, sp, sp, "true", 0))
        vp[f] = dict(n_pairs=int(len(fv)), n_scenes=int(len(np.unique(d.cell_id[fv]))) if len(fv) else 0)
    chk("val_pairs_true", all(v["n_pairs"] > 0 for v in vp.values()), folds=vp)
    # validation pairs under the permuted labels of the job list (recorded; ARANK is null for a fit without pairs)
    perm_vp, n_zero = {}, 0
    for r in GL.PERM_REPS:
        for f, sp in splits.items():
            for frac, u in ((25, 1), (100, 0)):
                sub = GL.subset_split(d, sp, frac, GL.subset_seed_of(u))
                for s in (0, 1, 2):
                    fv, _ = GL.val_pairs(d, sub, GL.fit_labels_l(d, sp, sub, f"perm{r}", s))
                    perm_vp[f"perm{r}-p{frac:03d}-u{u}-f{f}-s{s}"] = int(len(fv))
                    n_zero += int(len(fv) == 0)
    res["val_pairs_perm"] = dict(n_label_sets=len(perm_vp), n_without_pair=n_zero, min=min(perm_vp.values()),
                                 max=max(perm_vp.values()), counts=perm_vp)
    # subsets
    rows_csv, sub_ok, sub_sizes = [], True, {}
    ct = {int(c): int(t) for c, t in zip(d.cell_id, d.task_id)}
    for f, sp in splits.items():
        for u in (0, 1, 2, 3):
            fracs = (100,) if u == 0 else (25, 50, 75)
            prev = None
            for frac in fracs:
                sub = GL.subset_split(d, sp, frac, GL.subset_seed_of(u))
                exp_rows = {25: 480, 50: 960, 75: 1440, 100: 1920}[frac]
                cells = np.asarray(sub.train_cells)
                good = (len(sub.train) == exp_rows and len(cells) == GL.SCENES_PER_TASK[frac] * d.n_tasks
                        and not np.isin(cells, sp.val_cells).any() and not np.isin(cells, sp.test_cells).any()
                        and (prev is None or np.isin(prev, cells).all()))
                sub_ok &= bool(good)
                prev = cells
                sub_sizes[f"f{f}-u{u}-p{frac:03d}"] = dict(rows=int(len(sub.train)), scenes=int(len(cells)))
                for t in range(d.n_tasks):
                    tc = np.array(sorted(c for c in cells.tolist() if ct[c] == t), np.int64)
                    rr = np.flatnonzero(np.isin(d.cell_id, tc))
                    rows_csv.append(dict(fold=f, subset=u, subset_seed=GL.subset_seed_of(u), fraction=frac,
                                         task_id=t, n_scenes=len(tc), scene_ids=";".join(str(c) for c in tc),
                                         n_episodes=len(rr), n_fail=int(d.fail[rr].sum()),
                                         n_success=int((d.fail[rr] == 0).sum())))
    chk("subsets", sub_ok, sizes=sub_sizes, expected_rows=dict(p025=480, p050=960, p075=1440, p100=1920))
    # gf25_v1 true-label fit files read back with a history (read only)
    old = RD.work_dir() / "gated_fusion" / OLD_RUN / "fits"
    n_read, bad_old = 0, []
    for g in GL.GROUPS:
        for f in range(RD.N_FOLDS):
            for s in (0, 1, 2):
                for gc in RT.grid_configs():
                    fid = GF.fit_id("true", g, f, s, gc["cfg"])
                    try:
                        with np.load(old / f"{fid}.npz", allow_pickle=False) as z:
                            m = json.loads(str(z["meta"]))
                        h = np.asarray(m["history"], np.float64)
                        good = h.ndim == 2 and h.shape[1] == 2 and len(h) == m["epochs_run"] >= 1 \
                            and np.isfinite(h).all()
                    except Exception as ex:  # noqa: BLE001
                        good = False
                        bad_old.append(f"{fid}: {type(ex).__name__}")
                        continue
                    n_read += int(good)
                    if not good:
                        bad_old.append(fid)
    chk("gf25_v1_true_histories", n_read == 180 and not bad_old, n_read=n_read, expected=180, bad=bad_old[:10])
    res["passed"] = bool(ok)
    res["seconds"] = round(time.time() - t0, 1)
    od = out_dir(a.run)
    GF.write_json_atomic(od / "precheck.json", res)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows_csv[0]))
    w.writeheader()
    w.writerows(rows_csv)
    GF.write_text_atomic(od / "splits.csv", buf.getvalue())
    for k, v in res["checks"].items():
        print(f"{k:<26} {'pass' if v['passed'] else 'FAIL'}")
    print("val pairs (true labels) per fold: " + ", ".join(f"f{f} {v['n_pairs']} ({v['n_scenes']} scenes)"
                                                          for f, v in vp.items()))
    print(f"val pairs (permuted label sets): {len(perm_vp)} sets, min {res['val_pairs_perm']['min']}, max "
          f"{res['val_pairs_perm']['max']}, without pair {n_zero}")
    print("PRECHECK", "PASSED" if ok else "FAILED", od / "precheck.json")
    if not ok:
        sys.exit(1)


# ----------------------------------------------------------------------------------------------------------------
def cmd_smoke(a) -> None:
    """Run gf_learning_smoke: (1) phase short: GF4, GF6, GF7 at 100 %, 3 epochs; (2) restart of phase short in a new
    process: must have 0 jobs to do; (3) the .pt of the GF4 short fit cut in half, restart: exactly 1 job to do, and the
    refit gives the same arrays as before; (4) phase full: GF7 at 100 % and GF4 at 25 % subset 1, 100 epochs. Every
    step is a separate process (the worker loads the data once per process)."""
    me = [sys.executable, "-B", __file__, "--smoke", "--resume"]
    rd = run_dir(GL.SMOKE)
    (rd / "logs").mkdir(parents=True, exist_ok=True)
    out = dict(run=GL.SMOKE, steps=[], time=now_tpe(), commit=git_commit())

    def step(name, phase):
        t0 = time.time()
        r = subprocess.run(me + ["--phase", phase], capture_output=True, text=True)
        txt = r.stdout + r.stderr
        (rd / "logs" / f"smoke_{name}.log").write_text(txt)
        if r.returncode != 0:
            print(txt[-3000:])
            sys.exit(f"smoke step {name} failed (rc {r.returncode})")
        summ = json.loads((rd / "logs" / f"worker_summary_{phase}_w0.json").read_text())
        out["steps"].append(dict(step=name, phase=phase, rc=r.returncode, todo=summ["todo"], jobs=summ["jobs"],
                                 done=summ["done"], seconds=round(time.time() - t0, 1)))
        print(f"smoke step {name}: rc {r.returncode}, {summ['jobs']} jobs, {summ['todo']} to do", flush=True)
        return summ

    step("short", "short")
    s2 = step("short_restart", "short")
    restart_ok = s2["todo"] == 0
    # file recovery: damage the GF4 short .pt, keep a copy of the npz arrays, restart
    gc = RT.grid_configs()[0]
    fid = GL.fit_id("true", "GF4", 100, 0, 0, 0, gc["cfg"])
    npz, pt = fit_paths(GL.SMOKE, fid, "short")
    keep = rd / "logs" / f".{fid}.before.npz"
    shutil.copy(npz, keep)
    b = pt.read_bytes()
    pt.write_bytes(b[:len(b) // 2])
    s3 = step("short_recovery", "short")
    with np.load(keep, allow_pickle=False) as z0, np.load(npz, allow_pickle=False) as z1:
        same = {k: bool(np.array_equal(z0[k], z1[k], equal_nan=True)) for k in ("percall", "part", "ucheck")}
        h0, h1 = z0["hist"], z1["hist"]
        same["hist_without_seconds"] = bool(np.array_equal(np.delete(h0, 7, 1), np.delete(h1, 7, 1), equal_nan=True))
        m0, m1 = json.loads(str(z0["meta"])), json.loads(str(z1["meta"]))
        same["cand_state_sha1"] = m0["cand_state_sha1"] == m1["cand_state_sha1"]
    keep.unlink()
    recovery_ok = s3["todo"] == 1 and all(same.values())
    step("full", "full")
    out.update(restart_skips_all=bool(restart_ok), recovery_refits_one=bool(s3["todo"] == 1),
               recovery_bit_identical=same, recovery_ok=bool(recovery_ok))
    GF.write_json_atomic(rd / "smoke_summary.json", out)
    print(f"SMOKE restart_skips_all={restart_ok} recovery_ok={recovery_ok} -> {rd / 'smoke_summary.json'}")
    if not (restart_ok and recovery_ok):
        sys.exit(1)


# ----------------------------------------------------------------------------------------------------------------
TIMING_TYPES = (("GF7", 100, 0), ("GF4", 100, 0), ("GF7", 25, 1), ("GF4", 25, 1))


def cmd_timing_worker(a) -> None:
    """One timing worker: load the data, wait for the others (barrier files), run the four short job types (fold 0,
    seed 0, first grid cell, a.epochs epochs, true labels) with scoring, write the times; no fit file is written."""
    import torch
    RT.setup_torch(1)
    device = pick_device()
    d = load_worker_data(True)
    dd = RT.DevData(d, device, True)
    ctx = Ctx(d, [0])
    bar = Path(a.timing_dir)
    (bar / f"ready_{a.worker_id}").write_text("1")
    while len(list(bar.glob("ready_*"))) < a.workers:
        time.sleep(0.2)
    gc = RT.grid_configs()[0]
    rec = []
    torch.cuda.reset_peak_memory_stats()
    t_start = time.time()
    for g, frac, u in TIMING_TYPES:
        j = dict(fold=0, seed=0, fraction=frac, subset=u, labels="true")
        _, sp_sub, y, _ = ctx.for_job(j)
        t0 = time.time()
        model, states, info = GL.fit_long(dd, d, sp_sub, y, g, GL.C, gc["lr"], gc["wd"], 0, max_epochs=a.epochs)
        t1 = time.time()
        GL.score_cands(model, states, dd, g, d.N, GL.C)
        rec.append(dict(group=g, fraction=frac, epochs=a.epochs, train_s=t1 - t0, score_s=time.time() - t1))
    t_end = time.time()
    smi = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits"],
                         capture_output=True, text=True).stdout
    mine = [ln for ln in smi.splitlines() if ln.split(",")[0].strip() == str(os.getpid())]
    GF.write_json_atomic(bar / f"result_{a.worker_id}.json",
                         dict(worker=a.worker_id, start=t_start, end=t_end, jobs=rec,
                              peak_alloc_mib=round(torch.cuda.max_memory_allocated() / 2 ** 20, 1),
                              peak_reserved_mib=round(torch.cuda.max_memory_reserved() / 2 ** 20, 1),
                              nvidia_smi_process_mib=float(mine[0].split(",")[1]) if mine else None,
                              gpu_name=torch.cuda.get_device_name(0)))


def cmd_timing(a) -> None:
    """Run a.workers timing workers at the same time on the current GPU; append the result to
    timing_runs.json in the output directory of gf_learning_v1 (the estimate is written by --timing-report)."""
    if code_dirty():
        sys.exit("commit first (sync.sh) and run in the mirror")
    pick_device()
    base = RD.work_dir() / "audit_tmp" / "gfltrain" / f"timing_w{a.workers}_{os.getpid()}"
    shutil.rmtree(base, ignore_errors=True)
    base.mkdir(parents=True)
    procs = [subprocess.Popen([sys.executable, "-B", __file__, "--timing-worker", "--workers", str(a.workers),
                               "--worker-id", str(i), "--epochs", str(a.epochs), "--timing-dir", str(base)],
                              stdout=open(base / f"w{i}.log", "w"), stderr=subprocess.STDOUT)
             for i in range(a.workers)]
    rc = [p.wait() for p in procs]
    if any(rc):
        sys.exit(f"timing workers failed: {rc}; logs in {base}")
    res = [json.loads((base / f"result_{i}.json").read_text()) for i in range(a.workers)]
    wall = max(r["end"] for r in res) - min(r["start"] for r in res)
    n_jobs = sum(len(r["jobs"]) for r in res)
    entry = dict(time=now_tpe(), commit=git_commit(), workers=a.workers, epochs=a.epochs, wall_s=round(wall, 2),
                 short_jobs=n_jobs, short_jobs_per_min=round(60 * n_jobs / wall, 3), gpu_name=res[0]["gpu_name"],
                 per_worker=res)
    p = out_dir(GL.FORMAL) / "timing_runs.json"
    runs = json.loads(p.read_text()) if p.exists() else []
    runs.append(entry)
    GF.write_json_atomic(p, runs)
    shutil.rmtree(base, ignore_errors=True)
    print(f"TIMING workers {a.workers} epochs {a.epochs}: wall {wall:.1f} s, {n_jobs} short jobs "
          f"({entry['short_jobs_per_min']:.2f} / min); peak alloc per worker "
          f"{max(r['peak_alloc_mib'] for r in res)} MiB; nvidia-smi per process "
          f"{[r['nvidia_smi_process_mib'] for r in res]}")


def cmd_timing_report(a) -> None:
    """timing.json (output directory of gf_learning_v1) from (i) the two 100-epoch smoke fits (single worker; training
    records only), (ii) the timing runs (timing_runs.json). The wall-clock of each batch is an ESTIMATE:
    t100(group, fraction) = 100 x seconds per epoch of that short job type at 1 worker + its scoring time + the
    measured save overhead (GF6 taken as GF7; 50 / 75 % interpolated linearly between 25 and 100 %);
    slowdown(W) = mean per-worker time of the same short jobs at W workers / time at 1 worker;
    wall(batch, W) = ceil(15 / W) x (sum of t100 over the batch / 15) x slowdown(W) (workers own whole (fold, seed)
    pairs; the speed-up when some workers finish early is ignored)."""
    import math
    runs = json.loads((out_dir(GL.FORMAL) / "timing_runs.json").read_text())
    last = {}
    for r in runs:
        last[r["workers"]] = r                                   # the latest run per worker count
    if 1 not in last:
        sys.exit("timing: no run with 1 worker")
    ep = last[1]["epochs"]
    base = {(j["group"], j["fraction"]): j for j in last[1]["per_worker"][0]["jobs"]}
    per_epoch = {k: v["train_s"] / v["epochs"] for k, v in base.items()}
    score = {k: v["score_s"] for k, v in base.items()}
    # smoke 100-epoch fits (training records only)
    sm = json.loads((run_dir(GL.SMOKE) / "smoke_summary.json").read_text())
    full = [s for s in sm["steps"] if s["step"] == "full"][0]["done"]
    smoke_fits = {}
    for x in full:
        with np.load(fit_paths(GL.SMOKE, x["id"], "full")[0], allow_pickle=False) as z:
            m = json.loads(str(z["meta"]))
        smoke_fits[x["id"]] = dict(group=m["group"], fraction=m["fraction"], job_seconds=x["seconds"],
                                   train_time_s=m["train_time_s"], score_time_s=m["score_time_s"],
                                   gpu_peak_alloc_mib=m.get("gpu_peak_alloc_mib"),
                                   gpu_peak_reserved_mib=m.get("gpu_peak_reserved_mib"), gpu_name=m["gpu_name"])
    save_over = float(np.mean([v["job_seconds"] - v["train_time_s"] - v["score_time_s"] for v in smoke_fits.values()]))

    def pe(g, frac):
        g = "GF7" if g == "GF6" else g
        lo, hi = per_epoch[(g, 25)], per_epoch[(g, 100)]
        return lo + (hi - lo) * (frac - 25) / 75.0

    def sc(g):
        g = "GF7" if g == "GF6" else g
        return float(np.mean([score[(g, 25)], score[(g, 100)]]))

    def t100(g, frac):
        return 100 * pe(g, frac) + sc(g) + save_over

    slow = {}
    for w, r in last.items():
        tw = np.mean([sum(j["train_s"] + j["score_s"] for j in pw["jobs"]) for pw in r["per_worker"]])
        t1 = sum(j["train_s"] + j["score_s"] for j in last[1]["per_worker"][0]["jobs"])
        slow[w] = float(tw / t1)
    settings = make_settings(False, "-", "-", "-", N_EPISODES)
    est = {}
    for b in GL.BATCHES:
        js = GL.batch_jobs(b, settings["folds"], settings["seeds"], settings["grid"])
        serial = sum(t100(j["group"], j["fraction"]) for j in js)
        est[b] = dict(n_fits=len(js), serial_single_worker_s=round(serial, 1),
                      wall_s_by_workers={str(w): round(math.ceil(15 / w) * serial / 15 * slow[w], 1)
                                         for w in sorted(slow)})
    tot = {str(w): round(sum(e["wall_s_by_workers"][str(w)] for e in est.values()), 1) for w in sorted(slow)}
    rec = min(slow, key=lambda w: tot[str(w)])
    max_fit = max(t100(g, f) * slow[rec] for g in GL.GROUPS for f in GL.FRACTIONS)
    doc = dict(time=now_tpe(), commit=git_commit(),
               smoke_100_epoch_fits_single_worker=smoke_fits, save_overhead_s=round(save_over, 2),
               short_job_epochs=ep, per_epoch_s_single_worker={f"{g}-p{f:03d}": round(v, 4)
                                                                for (g, f), v in per_epoch.items()},
               score_s_single_worker={f"{g}-p{f:03d}": round(v, 3) for (g, f), v in score.items()},
               t100_estimate_s={f"{g}-p{f:03d}": round(t100(g, f), 1) for g in GL.GROUPS for f in GL.FRACTIONS},
               timing_runs={str(w): dict(wall_s=r["wall_s"], short_jobs=r["short_jobs"],
                                         short_jobs_per_min=r["short_jobs_per_min"],
                                         fits100_per_min_estimate=round(
                                             60 * w / (slow[w] * np.mean([t100(g, f) for g, f, _ in TIMING_TYPES])), 2),
                                         slowdown_vs_1_worker=round(slow[w], 3),
                                         peak_alloc_mib=[p["peak_alloc_mib"] for p in r["per_worker"]],
                                         peak_reserved_mib=[p["peak_reserved_mib"] for p in r["per_worker"]],
                                         nvidia_smi_process_mib=[p["nvidia_smi_process_mib"] for p in r["per_worker"]],
                                         gpu_name=r["gpu_name"], time=r["time"])
                            for w, r in sorted(last.items())},
               ESTIMATE=dict(note="estimate, not a measurement; method in gf_learning.py cmd_timing_report",
                             batches=est, total_wall_s_by_workers=tot, recommended_workers=int(rec),
                             longest_fit_s_at_recommended=round(max_fit, 1),
                             any_fit_over_5_min=bool(max_fit > 300)))
    GF.write_json_atomic(out_dir(GL.FORMAL) / "timing.json", doc)
    print(json.dumps(doc["ESTIMATE"], indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", default=None)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--phase", default=None, help="smoke only: short, full (internal)")
    ap.add_argument("--batch", default=None, help="comma list of K1, K2, K3, K4")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--worker-id", type=int, default=None)
    ap.add_argument("--write-plan", action="store_true")
    ap.add_argument("--precheck", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--timing", action="store_true")
    ap.add_argument("--timing-worker", action="store_true")
    ap.add_argument("--timing-dir", default=None)
    ap.add_argument("--timing-report", action="store_true")
    ap.add_argument("--epochs", type=int, default=20)
    a = ap.parse_args()
    if sum(map(bool, (a.write_plan, a.precheck, a.status, a.timing, a.timing_worker, a.timing_report))) > 1:
        sys.exit("--write-plan, --precheck, --status, --timing and --timing-report are separate commands")
    if a.timing_worker:
        cmd_timing_worker(a)
        return
    if a.timing:
        cmd_timing(a)
        return
    if a.timing_report:
        cmd_timing_report(a)
        return
    resolve_run(a)
    if a.write_plan:
        cmd_write_plan(a)
    elif a.precheck:
        cmd_precheck(a)
    elif a.status:
        cmd_status(a)
    elif a.smoke and a.phase is None:
        cmd_smoke(a)
    elif a.smoke:
        cmd_train(a, strs(a.phase))
    else:
        if a.run == GL.SMOKE:
            sys.exit("the smoke run is started with --smoke")
        cmd_train(a)


if __name__ == "__main__":
    main()
