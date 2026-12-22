"""Training-length and data-amount supplement of RQ4 (EXPLORATORY training diagnostic, docs/plan/PLAN_GF_LEARNING.md):
evaluation of the fits of the run gf_learning_v1 (plan sections 2, 3, 5, 6 step 7 and 7). Run ONCE, after the training.

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning_eval.py --selftest
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning_eval.py --run gf_learning_v1 --formal
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning_eval.py --run gf_learning_v1 --formal \
      --rerun-reason "<why the completed evaluation has to be repeated>"
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning_eval.py --run gf_learning_v1 \
      --allow-incomplete        # only if K1 or K2 cannot be completed

This program does not import comp.gfl or comp.gf: it reads the shared file format (fixed by the coordinator) with its
own constants, its own subset / label / validation-pair / candidate implementations, and stops on anything unexpected.

Inputs   $COMP_WORK/gated_fusion/<run>/plan.json, fits/<id>.npz, fits/<id>.pt (existence only), DONE_K1..DONE_K4 (run
         directory or logs/)
         $COMP_WORK/out/gf_learning/<run>/precheck.json, unit_tests.json (training side)
         $COMP_WORK/out/gf_learning/gf_learning_selftest/eval_selftest.json (the self-test of this file)
         $COMP_WORK/rq3/dataset.npz, vis_dinov3_vitb16.npy (hashes); comp.pairs.build_pairs(25)
         reference rows: $COMP_WORK/gated_fusion/gf25_v1/fits/*.npz (read only) with the selection of
         complementarity/results/gated_fusion/selected.csv (compared with complementarity/results/gated_fusion/metrics.csv)
         and phase-1 M4, M6, M7 from comp.v3.oof(group, 25)
Outputs  $COMP_WORK/out/gf_learning/<run>/: eval_log.txt (append-only), fits.csv, selected.csv, history.csv.gz,
         ucheck.csv.gz, oof_scores.csv.gz (true labels and permutation 0), oof_scores_perm_reps.csv.gz (permutations
         1-4; stays on the server), by_pair.csv.gz (wide: one column per arm_id = seed-mean pair value), metrics.csv,
         contrasts.csv, perm_replicates.csv (when K4 is included), per_seed.csv, training_summary.csv, checks.json,
         tables_zh.md, manifest.json; gate_report.json when the gate fails (then no metric is computed).

Modes
  --run R --formal            completeness gate first (no score read before it passes). K1 and K2 are required (exactly
                              the ids of plan.json, every check passed, uniform code / runner / GPU / torch); K3 and K4
                              are included only as WHOLE batches (DONE file, every fit present, every check passed,
                              uniform with K1 / K2), otherwise left out and reported.
  single evaluation           once ANY evaluation of the run (formal or incomplete) has passed the gate, every further
                              evaluation of either mode needs --rerun-reason (earlier outputs moved into
                              superseded_<time>/); --allow-incomplete is always refused after a formal evaluation.
  --run R --allow-incomplete  only when K1 or K2 cannot be completed (refused when both are complete). Arms with all 60
                              fits are evaluated; a judged contrast whose permutation-0 arms are missing is "not judged"
                              (note "control not complete"); the first line of tables_zh.md gives the missing counts.
  --run R --tables-only --reason <text>
                              NOT an evaluation and not counted by the single-evaluation guard: needs a completed formal
                              evaluation in the output directory; rebuilds the arguments of tables_zh() from metrics.csv,
                              contrasts.csv, perm_replicates.csv, training_summary.csv and checks.json (no fit file, no
                              score file), moves the old tables_zh.md unchanged into superseded_tables/ (refused when a
                              copy is there), writes the new tables_zh.md and tables_fix.json; no other file is touched
                              (eval_log.txt gets no line).
  --selftest                  synthetic run in $COMP_WORK/gated_fusion/gf_learning_selftest/ (fit files in the shared
                              format with ARTIFICIAL scores) checked against planted values and a second implementation;
                              writes $COMP_WORK/out/gf_learning/gf_learning_selftest/eval_selftest.json.

Estimation (plan sections 2 and 5): per (labels, group, fraction, subset, fold, seed) and rule in {A10, A100, ARANK,
U700} one of the four grid cells is selected on validation values only; the episode score is the running max of the
selected fit's per-call scores of that candidate over calls 0..24 (rq3_train.running_max_at), from the fold whose test
part holds the episode. Pairs: comp.pairs.build_pairs(25) (815 pairs, 151 scenes, 10 tasks); pair value with
comp.pairs.pair_value_matrix (tol 1e-6) per seed, then the seed mean per pair. Intervals: comp.pairs.bootstrap_distribution
(scheme 'init', 2,000 resamples, seed 20261118) and comp.pairs.percentile_ci (95 %). Every difference and difference of
differences is formed per pair first and bootstrapped with the same weights. Scale 0-1 in every csv.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import datetime as _dt  # noqa: E402
import getpass  # noqa: E402
import gzip  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import re  # noqa: E402
import shutil  # noqa: E402
import socket  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import zipfile  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import pairs as CP, rq3_data as RD, rq3_train as RT, v4_train as V4  # noqa: E402

# ----------------------------------------------------------------------------------------------------------------
# constants of the shared file format and of the plan (own copies; checked against the modules where they exist)
RUN_FORMAL = "gf_learning_v1"
RUN_SMOKE = "gf_learning_smoke"
PROTECTED_RUNS = (RUN_FORMAL, RUN_SMOKE)
SELFTEST_RUN = "gf_learning_selftest"
REF_RUN = "gf25_v1"
C = 25
TOL = 1e-6
NEAR_TIE = 1e-5          # score-rounding window around TOL for the validation-AUROC consistency check (read_scores)
GROUPS = ("GF4", "GF6", "GF7")
BGROUPS = ("GF4", "GF7")
FOLDS = (0, 1, 2, 3, 4)
SEEDS = (0, 1, 2)
GRID = (("lr0.001_wd0.0001", 1e-3, 1e-4), ("lr0.001_wd0.01", 1e-3, 1e-2), ("lr0.0003_wd0.0001", 3e-4, 1e-4),
        ("lr0.0003_wd0.01", 3e-4, 1e-2))
CFGS = tuple(g[0] for g in GRID)
LRWD = {c: (lr, wd) for c, lr, wd in GRID}
MAX_EPOCHS, PATIENCE_SIM, BATCH = 100, 10, 64
SPLIT_SEED, PERM_SEED = 20261215, 20261220
PERM_REPS = (0, 1, 2, 3, 4)
SUBSET_SEEDS = (20261222, 20261223, 20261224)
FRACTIONS = (25, 50, 75, 100)
SCENES_PER_TASK = {25: 8, 50: 16, 75: 24, 100: 32}
U_STEP, U_MAX = 50, 700
U_POINTS = tuple(range(U_STEP, U_MAX + 1, U_STEP))                     # 14 checks
CANDS = ("A10", "A100", "ARANK", "U700")
RULES = CANDS
FEATS = "dinov3_vitb16"
N_EPISODES = 3000
N_PAIRS, N_SCENES_PAIRS, N_TASKS = 815, 151, 10
N_BOOT, BOOT_SEED = 2000, 20261118
PART_USED, PART_VAL, PART_TEST, PART_UNUSED = 0, 1, 2, 3
LABELS = ("true",) + tuple(f"perm{r}" for r in PERM_REPS)
HIST_COLS = ("epoch", "train_bce", "val_bce", "val_auroc", "n_val_pairs", "updates_in_epoch", "cum_updates",
             "epoch_seconds")
NPZ_MEMBERS = {"meta.npy", "percall.npy", "part.npy", "hist.npy", "ucheck.npy", "keys_sha.npy"}
META_KEYS = ("run", "id", "labels", "perm_rep", "group", "c", "fold", "seed", "cfg", "lr", "wd", "fraction", "subset",
             "subset_seed", "n_train_scenes", "n_train", "n_train_unused", "n_val", "n_test", "max_epochs",
             "epochs_run", "cand", "cand_state_sha1", "n_val_pairs", "overfit_sign", "train_time_s", "n_params",
             "seed_int", "y_fit_sha", "subset_sha", "init_sha1", "gpu_name", "device", "torch_version", "commit",
             "code_sha", "runner_sha", "config_sha", "keys_sha", "status", "finished_at")
SETTINGS_KEYS = ("c", "groups", "folds", "seeds", "grid", "max_epochs", "patience_sim", "batch", "split_seed",
                 "perm_seed", "perm_reps", "subset_seeds", "fractions", "scenes_per_task", "u_step", "u_max",
                 "candidates", "tol", "feats", "dataset_sha256", "vis_sha256", "keys_sha", "n_episodes")
PLAN_KEYS = ("run", "smoke", "settings", "config_sha", "batches", "comparisons", "eval_rules", "plan_doc",
             "plan_doc_sha256", "written_at")
BATCH_NAMES = ("K1", "K2", "K3", "K4")
REQUIRED_BATCHES = ("K1", "K2")
STATUS = ("exploratory training diagnostic added to RQ4 after all earlier results were seen "
          "(docs/plan/PLAN_GF_LEARNING.md); same rollouts and test scenes as before")
PHASE1 = ("M4", "M6", "M7")
WORD_ZH = {"higher": "高於", "lower": "低於", "cannot be distinguished": "無法區分", "not judged": "暫不判定",
           "descriptive only": "僅描述", "control": "對照"}
PASS_KEYS = ("passed", "all_passed", "ok", "pass", "fails_on_bad_input")
EXIT_GATE, EXIT_REFUSED = 2, 3
REF_TOL = 1e-12
OUTPUT_FILES = ("fits.csv", "selected.csv", "history.csv.gz", "ucheck.csv.gz", "oof_scores.csv.gz",
                "oof_scores_perm_reps.csv.gz", "by_pair.csv.gz", "metrics.csv", "contrasts.csv", "perm_replicates.csv",
                "per_seed.csv", "training_summary.csv", "checks.json", "tables_zh.md", "manifest.json",
                "gate_report.json")
UNSTABLE_NOTE = "control unstable: {n} of 5 permutations violate a control condition"

_SCORE_READS = [0]          # number of per-call score arrays read (the self-test checks it stays 0 on a gate failure)


class Refused(Exception):
    """The invocation is not allowed (rerun guard, protected directory, wrong mode for the run)."""


class GateFailed(Exception):
    def __init__(self, problems):
        super().__init__(f"{len(problems)} problem(s); first: {problems[0]}")
        self.problems = problems


# ----------------------------------------------------------------------------------------------------------------
# ids and the batch plan
def fit_id(labels: str, group: str, pct: int, u: int, fold: int, seed: int, cfg: str) -> str:
    return f"gl-{labels}-{group}-p{pct:03d}-u{u}-f{fold}-s{seed}-{cfg}"


ID_RE = re.compile(r"gl-(true|perm[0-4])-(GF4|GF6|GF7)-p(025|050|075|100)-u([0-3])-f([0-4])-s([0-2])-(\S+)")


def parse_id(i: str):
    m = ID_RE.fullmatch(i)
    if not m or m[7] not in CFGS:
        return None
    pct, u = int(m[3]), int(m[4])
    if (pct == 100) != (u == 0):
        return None
    return dict(labels=m[1], group=m[2], pct=pct, u=u, fold=int(m[5]), seed=int(m[6]), cfg=m[7])


def batch_cells() -> dict:
    """{batch: [(labels, group, pct, u)]} of plan section 3 (the coordinator's batch table)."""
    k1 = [("true", g, 100, 0) for g in GROUPS] + [("true", g, p, 1) for g in BGROUPS for p in (25, 50, 75)]
    k2 = [("perm0", g, p, u) for g in BGROUPS for p, u in ((25, 1), (100, 0))]
    k3 = [("true", g, p, u) for u in (2, 3) for g in BGROUPS for p in (25, 50, 75)]
    k4 = [(f"perm{r}", g, p, u) for r in (1, 2, 3, 4) for g in BGROUPS for p, u in ((25, 1), (100, 0))]
    return {"K1": k1, "K2": k2, "K3": k3, "K4": k4}


BATCH_CELLS = batch_cells()
CELL_BATCH = {cell: b for b, cells in BATCH_CELLS.items() for cell in cells}


def expected_ids(batch: str) -> list:
    return [fit_id(lab, g, p, u, f, s, cfg) for lab, g, p, u in BATCH_CELLS[batch] for f in FOLDS for s in SEEDS
            for cfg in CFGS]


def batch_of_id(i: str) -> str | None:
    p = parse_id(i)
    if p is None:
        return None
    return CELL_BATCH.get((p["labels"], p["group"], p["pct"], p["u"]))


def arm_id(labels: str, group: str, pct: int, u, rule: str) -> str:
    us = "pool" if u == "pool" else f"u{u}"
    return f"{labels}-{group}-p{pct:03d}-{us}-{rule}"


def a(labels, group, pct, rule, u=None) -> str:
    """Arm id with the default subset (0 at 100 %, 1 otherwise)."""
    if u is None:
        u = 0 if pct == 100 else 1
    return arm_id(labels, group, pct, u, rule)


REF_ARM = {g: f"ref-{REF_RUN}-{g}" for g in GROUPS}
P1_ARM = {g: f"ref-phase1-{g}" for g in PHASE1}


# ----------------------------------------------------------------------------------------------------------------
# small helpers
def taipei_now() -> str:
    try:
        from zoneinfo import ZoneInfo
        return _dt.datetime.now(ZoneInfo("Asia/Taipei")).strftime("%Y-%m-%d %H:%M")
    except Exception:          # noqa: BLE001
        return subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True,
                              env={**os.environ, "TZ": "Asia/Taipei"}).stdout.strip()


def repo_root() -> Path:
    r = os.environ.get("COMP_REPO")
    return Path(r) if r else Path(__file__).resolve().parents[2]


def git_head() -> str:
    try:
        return subprocess.run(["git", "-C", str(repo_root()), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:          # noqa: BLE001
        return "unknown"


def git_file_clean(rel: str) -> bool:
    try:
        return subprocess.run(["git", "-C", str(repo_root()), "diff", "--quiet", "HEAD", "--", rel]).returncode == 0
    except Exception:          # noqa: BLE001
        return False


_SHA_CACHE = {}


def sha256(p: Path) -> str:
    p = Path(p)
    st = p.stat()
    k = (str(p), st.st_size, st.st_mtime_ns)
    if k not in _SHA_CACHE:
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for b in iter(lambda: f.read(1 << 22), b""):
                h.update(b)
        _SHA_CACHE[k] = h.hexdigest()
    return _SHA_CACHE[k]


def config_sha(settings: dict) -> str:
    return hashlib.sha1(json.dumps(settings, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def y_sha(y: np.ndarray) -> str:
    """Same definition as v4_train.y_fit_sha (own copy; equality checked in the self-test)."""
    return hashlib.sha1(np.nan_to_num(y, nan=-1.0).astype(np.int8).tobytes()).hexdigest()


def private_words() -> list:
    out = []
    for f in (socket.gethostname, getpass.getuser):
        try:
            w = f().split(".")[0]
            if len(w) >= 3:
                out.append(w)
        except Exception:      # noqa: BLE001
            pass
    return out


def sanitize(s) -> str:
    s = str(s)
    for env, rep in (("COMP_WORK", "$COMP_WORK"), ("COMP_ROOT", "<repo>/complementarity"), ("COMP_REPO", "<repo>"),
                     ("ACTPROBE_AUDIT_ROOT", "<audit root>"), ("HOME", "<home>")):
        v = os.environ.get(env)
        if v:
            s = s.replace(v, rep)
    for w in private_words():
        s = re.sub(rf"\b{re.escape(w)}\b", "<private>", s)
    return s.replace("\n", " ").replace("|", "/")


def fnum(x) -> float:
    try:
        return float("nan") if x is None or x == "" else float(x)
    except (TypeError, ValueError):
        return float("nan")


def same_num(x, y) -> bool:
    """Exact equality with NaN == NaN and None == NaN."""
    a_, b_ = fnum(x), fnum(y)
    if math.isnan(a_) or math.isnan(b_):
        return math.isnan(a_) and math.isnan(b_)
    return a_ == b_


def pts(x) -> str:
    """x (0-1 scale) * 100, one decimal, rounded once from the unrounded value."""
    x = fnum(x)
    return "—" if not math.isfinite(x) else f"{100.0 * x:.1f}"


def ci_txt(lo, hi) -> str:
    if not (math.isfinite(fnum(lo)) and math.isfinite(fnum(hi))):
        return "—"
    return f"[{pts(lo)}, {pts(hi)}]"


def work_dir() -> Path:
    return RD.work_dir()


def run_dir_of(run: str) -> Path:
    return work_dir() / "gated_fusion" / run


def out_dir_of(run: str) -> Path:
    return work_dir() / "out" / "gf_learning" / run


def assert_not_protected(path: Path) -> None:
    """The self-test never writes into (or below) a directory named gf_learning_v1 or gf_learning_smoke."""
    bad = [p for p in Path(path).parts if p in PROTECTED_RUNS]
    if bad:
        raise Refused(f"the self-test refuses to run inside a directory named {bad[0]}")


def pass_flags(obj, path="") -> list:
    """[(json path, flag)] of every boolean under a key in PASS_KEYS and every failing 'status' string."""
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{path}.{k}" if path else str(k)
            if k in PASS_KEYS and isinstance(v, bool):
                out.append((p, v))
            elif k == "status" and isinstance(v, str) and v.lower() in ("fail", "failed", "error"):
                out.append((p, False))
            else:
                out += pass_flags(v, p)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out += pass_flags(v, f"{path}[{i}]")
    return out


def _json_default(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (set, tuple)):
        return list(o)
    return str(o)


def qstats(x) -> tuple:
    x = np.asarray([v for v in x if v is not None and math.isfinite(fnum(v))], float)
    if not len(x):
        return (np.nan, np.nan, np.nan)
    q = np.percentile(x, [25, 50, 75])
    return float(q[0]), float(q[1]), float(q[2])


# ----------------------------------------------------------------------------------------------------------------
# data identity, subsets, labels and validation pairs (own implementations of plan sections 2 and 3)
def data_paths() -> dict:
    return {"dataset": RD.default_root() / "dataset.npz", "vis": RD.vis_path(FEATS)}


def expected_settings(d: RD.Data) -> dict:
    dp = data_paths()
    return dict(c=C, groups=list(GROUPS), folds=list(FOLDS), seeds=list(SEEDS),
                grid=[dict(cfg=c, lr=lr, wd=wd) for c, lr, wd in GRID], max_epochs=MAX_EPOCHS,
                patience_sim=PATIENCE_SIM, batch=BATCH, split_seed=SPLIT_SEED, perm_seed=PERM_SEED,
                perm_reps=list(PERM_REPS), subset_seeds=list(SUBSET_SEEDS), fractions=list(FRACTIONS),
                scenes_per_task={str(k): v for k, v in SCENES_PER_TASK.items()}, u_step=U_STEP, u_max=U_MAX,
                candidates=list(CANDS), tol=TOL, feats=FEATS, dataset_sha256=sha256(dp["dataset"]),
                vis_sha256=sha256(dp["vis"]), keys_sha=RD.keys_sha(d.keys), n_episodes=int(d.N))


def settings_problems(got: dict, exp: dict) -> list:
    p = []
    if not isinstance(got, dict):
        return ["plan.json settings is not an object"]
    extra = sorted(set(got) - set(SETTINGS_KEYS))
    if extra:
        p.append(f"plan.json settings: unexpected key(s) {extra}")
    for k in SETTINGS_KEYS:
        if k not in got:
            p.append(f"plan.json settings: key {k} missing")
            continue
        g, e = got[k], exp[k]
        if k == "grid":
            try:
                g = [(str(x["cfg"]), float(x["lr"]), float(x["wd"])) for x in g]
                e = [(x["cfg"], x["lr"], x["wd"]) for x in e]
            except Exception:  # noqa: BLE001
                p.append("plan.json settings: grid not readable")
                continue
        if g != e:
            p.append(f"plan.json settings: {k} = {g!r}, expected {e!r}")
    return p


def module_constants_check() -> list:
    p = []
    rg = [(g["cfg"], g["lr"], g["wd"]) for g in RT.grid_configs()]
    if rg != list(GRID):
        p.append(f"grid differs from rq3_train.grid_configs(): {rg}")
    for x, y, n in ((MAX_EPOCHS, RT.MAX_EPOCHS, "max_epochs"), (PATIENCE_SIM, RT.PATIENCE, "patience"),
                    (BATCH, RT.BATCH, "batch"), (SPLIT_SEED, RD.SPLIT_SEED, "split_seed"),
                    (PERM_SEED, V4.PERM_SEED, "perm_seed"), (N_BOOT, CP.N_BOOT, "n_boot"),
                    (BOOT_SEED, CP.BOOT_SEED, "boot_seed"), (PART_TEST, RD.PART_TEST, "part_test"),
                    (PART_VAL, RD.PART_VAL, "part_val"), (PART_USED, RD.PART_TRAIN, "part_train")):
        if x != y:
            p.append(f"{n}: own {x} != module {y}")
    return p


class Truth:
    """Everything the fit files are checked against, computed here from the dataset and the plan."""

    def __init__(self, d: RD.Data):
        self.d = d
        self.N = int(d.N)
        self.splits = {f: RD.make_split(d, f) for f in FOLDS}
        self.task_of_cell = {}
        for c_, t_ in zip(d.cell_id, d.task_id):
            self.task_of_cell[int(c_)] = int(t_)
        self.valid = np.arange(C)[None, :] < np.minimum(d.L, C)[:, None]
        self.keys_sha = RD.keys_sha(d.keys)
        self._sub, self._lab = {}, {}

    def subset(self, fold: int, pct: int, u: int) -> dict:
        """Plan section 3: per task, the training scenes sorted by cell_id, permuted once with
        default_rng([subset_seed, fold, task_id]); the first 8 / 16 / 24 / 32. u = 0: all training scenes (100 %)."""
        k = (fold, pct, u)
        if k not in self._sub:
            sp = self.splits[fold]
            if u == 0:
                if pct != 100:
                    raise ValueError("u = 0 only at 100 %")
                cells = np.array(sorted(int(c_) for c_ in sp.train_cells), np.int64)
            else:
                if pct == 100 or u not in (1, 2, 3):
                    raise ValueError(f"no subset {u} at {pct} %")
                n_take = SCENES_PER_TASK[pct]
                cl = []
                for t in range(self.d.n_tasks):
                    tc = np.array(sorted(int(c_) for c_ in sp.train_cells if self.task_of_cell[int(c_)] == t), np.int64)
                    if len(tc) < n_take:
                        raise ValueError(f"fold {fold} task {t}: {len(tc)} training scenes < {n_take}")
                    order = np.random.default_rng([SUBSET_SEEDS[u - 1], fold, t]).permutation(len(tc))
                    cl.extend(tc[order[:n_take]].tolist())
                cells = np.array(sorted(cl), np.int64)
            rows = np.flatnonzero(np.isin(self.d.cell_id, cells)).astype(np.int64)
            assert np.isin(rows, sp.train).all(), "subset rows outside the train part"
            part = np.full(self.N, -1, np.int8)
            part[sp.train] = PART_UNUSED
            part[rows] = PART_USED
            part[sp.val] = PART_VAL
            part[sp.test] = PART_TEST
            assert (part >= 0).all()
            self._sub[k] = dict(rows=rows, cells=cells, part=part,
                                sha=hashlib.sha1(np.sort(rows).astype(np.int64).tobytes()).hexdigest())
        return self._sub[k]

    def labels(self, labels: str, pct: int, u: int, fold: int, seed: int) -> dict:
        """Fit labels of plan section 3: true = rq3_data.fit_labels; perm r = the within-task permutation of
        v4_train.fit_labels_v4 with the train part replaced by the subset (r = 0: default_rng([PERM_SEED, fold, seed]);
        r >= 1: default_rng([PERM_SEED, fold, seed, r])); unused train rows and test rows NaN."""
        k = (labels, pct, u, fold, seed)
        if k not in self._lab:
            sp = self.splits[fold]
            S = self.subset(fold, pct, u)
            rows = np.sort(S["rows"])
            unused = np.setdiff1d(sp.train, rows)
            yt = self.d.fail.astype(np.float64).copy()
            yt[sp.test] = np.nan
            yt[unused] = np.nan
            y = yt.copy()
            if labels != "true":
                r = int(labels[4:])
                rng = (np.random.default_rng([PERM_SEED, fold, seed]) if r == 0
                       else np.random.default_rng([PERM_SEED, fold, seed, r]))
                for part in (rows, sp.val):
                    for t in range(self.d.n_tasks):
                        idx = np.sort(part[self.d.task_id[part] == t])
                        y[idx] = yt[rng.permutation(idx)]
            assert np.isnan(y[sp.test]).all() and np.isnan(y[unused]).all()
            assert np.isfinite(y[rows]).all() and np.isfinite(y[sp.val]).all()
            vf, vs = self.val_pairs(y, fold)
            self._lab[k] = dict(y=y, sha=y_sha(y), vf=vf, vs=vs, n_val_pairs=int(len(vf)))
        return self._lab[k]

    def val_pairs(self, y: np.ndarray, fold: int) -> tuple:
        """Plan section 2: validation episodes of the fold with in_E == 1, same scene, one with fit label 1 and one with
        fit label 0, the label-0 episode with n_calls >= 25."""
        d = self.d
        v = self.splits[fold].val
        v = v[d.in_E[v] == 1]
        F, S = [], []
        for c_ in np.unique(d.cell_id[v]):
            r = v[d.cell_id[v] == c_]
            f = np.sort(r[y[r] == 1])
            s = np.sort(r[(y[r] == 0) & (d.n_calls[r] >= C)])
            for x in f:
                for z in s:
                    F.append(x)
                    S.append(z)
        return np.array(F, np.int64), np.array(S, np.int64)

    def val_auroc(self, rmax: np.ndarray, labels: str, pct: int, u: int, fold: int, seed: int) -> float:
        """Validation same-scene AUROC from episode scores rmax (N,) (validation rows only)."""
        L = self.labels(labels, pct, u, fold, seed)
        if not len(L["vf"]):
            return float("nan")
        return float(CP.compare_scores(rmax[L["vf"]], rmax[L["vs"]], TOL).mean())

    def val_auroc_slack(self, rmax: np.ndarray, labels: str, pct: int, u: int, fold: int, seed: int) -> float:
        """Largest change of the validation AUROC that score rounding alone can cause: every validation pair whose
        score difference lies within NEAR_TIE of the tie tolerance (|  |d| - TOL  | <= NEAR_TIE) may move by 0.5.
        The hist value comes from scoring the validation rows only during training, the stored scores from scoring
        all rows afterwards (different batches on the GPU), so last-digit differences are possible there."""
        L = self.labels(labels, pct, u, fold, seed)
        if not len(L["vf"]):
            return 0.0
        dd = np.abs(rmax[L["vf"]].astype(np.float64) - rmax[L["vs"]].astype(np.float64))
        return float(0.5 * np.count_nonzero(np.abs(dd - TOL) <= NEAR_TIE) / len(L["vf"]))


# ----------------------------------------------------------------------------------------------------------------
# candidates (plan section 2), recomputed from hist / ucheck
def recompute_cands(hist: np.ndarray, uck: np.ndarray) -> dict:
    """A10 = fit_gf's weights (strict new minimum, stop when 10 epochs in a row bring none; equal to A100 if that never
    happens); A100 = lowest val_bce, earliest on ties; ARANK = highest val_auroc, ties lower val_bce, then earlier epoch
    (None without any finite val_auroc); U700 = lowest val_bce among the 14 update checks, earliest on ties.
    Epochs 1-based."""
    tr, vb, va = hist[:, 1], hist[:, 2], hist[:, 3]
    n = len(vb)
    best, be, wait, stop = np.inf, -1, 0, None
    for i in range(n):
        if vb[i] < best:
            best, be, wait = vb[i], i, 0
        else:
            wait += 1
            if wait >= PATIENCE_SIM:
                stop = i
                break
    i100 = int(np.argmin(vb))
    fin = np.flatnonzero(np.isfinite(va))
    irk = None
    if len(fin):
        irk = int(min(fin, key=lambda i: (-va[i], vb[i], i)))
    j = int(np.argmin(uck[:, 1]))
    out = {"A10": dict(epoch=be + 1, val_bce=float(vb[be]), val_auroc=float(va[be]), stopped=stop is not None,
                       stop_epoch=None if stop is None else stop + 1),
           "A100": dict(epoch=i100 + 1, val_bce=float(vb[i100]), val_auroc=float(va[i100])),
           "ARANK": (dict(epoch=irk + 1, val_bce=float(vb[irk]), val_auroc=float(va[irk])) if irk is not None
                     else dict(epoch=None, val_bce=None, val_auroc=float("nan"))),
           "U700": dict(updates=int(uck[j, 0]), epoch=int(uck[j, 2]), val_bce=float(uck[j, 1]))}
    if stop is None:
        assert be == i100
    out["overfit_sign"] = bool(vb[-1] > vb.min() and tr[-1] < tr[i100])
    return out


def cand_problems(mc, rc: dict) -> list:
    """Differences between meta cand and the recomputed candidates."""
    p = []
    if not isinstance(mc, dict) or set(mc) != set(CANDS):
        return [f"meta cand keys {sorted(mc) if isinstance(mc, dict) else mc!r}"]
    for k, fields in (("A10", ("epoch", "val_bce", "val_auroc", "stopped", "stop_epoch")),
                      ("A100", ("epoch", "val_bce", "val_auroc")), ("ARANK", ("epoch", "val_bce", "val_auroc")),
                      ("U700", ("updates", "epoch", "val_bce"))):
        m = mc[k]
        if not isinstance(m, dict):
            p.append(f"cand {k} is not an object")
            continue
        for f in fields:
            if f not in m:
                p.append(f"cand {k} key {f} missing")
                continue
            if k == "ARANK" and rc[k]["epoch"] is None and f == "val_bce":
                continue                         # no ARANK: the A100 state is stored in its place; val_bce unspecified
            x, y = m[f], rc[k][f]
            if f in ("stopped",):
                ok = x is y or x == y and isinstance(x, bool)
            elif f in ("epoch", "stop_epoch", "updates"):
                ok = (x is None and y is None) or (x is not None and y is not None and isinstance(x, int)
                                                   and not isinstance(x, bool) and x == y)
            else:
                ok = same_num(x, y)
            if not ok:
                p.append(f"cand {k} {f} = {x!r}, recomputed from hist / ucheck {y!r}")
    return p


# ----------------------------------------------------------------------------------------------------------------
# reading fit files
def npz_header(path: Path, name: str) -> tuple:
    """(shape, dtype str) of one member of an npz file, read from the header only (no data)."""
    with zipfile.ZipFile(path) as zf:
        with zf.open(name + ".npy") as f:
            ver = np.lib.format.read_magic(f)
            if ver == (1, 0):
                shape, _, dt = np.lib.format.read_array_header_1_0(f)
            else:
                shape, _, dt = np.lib.format.read_array_header_2_0(f)
    return tuple(shape), np.dtype(dt).str


def read_small(path: Path) -> tuple:
    """(meta, part, hist, ucheck, keys_sha) of one fit file; the per-call scores are not read."""
    with np.load(path, allow_pickle=False) as z:
        meta = json.loads(str(z["meta"]))
        part = np.array(z["part"])
        hist = np.array(z["hist"])
        uck = np.array(z["ucheck"])
        ks = str(z["keys_sha"])
    return meta, part, hist, uck, ks


def read_percall(path: Path) -> np.ndarray:
    """The ONLY place where per-call scores of this run are read (counted)."""
    _SCORE_READS[0] += 1
    with np.load(path, allow_pickle=False) as z:
        return np.array(z["percall"])


def find_done(rdir: Path, b: str) -> str | None:
    for p in (rdir / f"DONE_{b}", rdir / "logs" / f"DONE_{b}"):
        if p.exists():
            return str(p.relative_to(rdir))
    return None


# ----------------------------------------------------------------------------------------------------------------
# the completeness gate (no score read)
def check_fit(i: str, p: Path, T: Truth, plan_csha: str, run: str) -> tuple:
    """Checks of one fit file without its scores. Returns (record or None, problems)."""
    q = []
    pid = parse_id(i)
    try:
        with zipfile.ZipFile(p) as zf:
            names = set(zf.namelist())
        if names != NPZ_MEMBERS:
            return None, [f"members {sorted(names)}"]
        hdr = {n: npz_header(p, n) for n in ("meta", "percall", "part", "hist", "ucheck", "keys_sha")}
        if hdr["percall"] != ((len(CANDS), N_EPISODES, C), "<f4"):
            q.append(f"percall header {hdr['percall']}")
        if hdr["part"] != ((N_EPISODES,), "|i1"):
            q.append(f"part header {hdr['part']}")
        if hdr["hist"] != ((MAX_EPOCHS, len(HIST_COLS)), "<f8"):
            q.append(f"hist header {hdr['hist']}")
        if hdr["ucheck"] != ((len(U_POINTS), 3), "<f8"):
            q.append(f"ucheck header {hdr['ucheck']}")
        for n in ("meta", "keys_sha"):
            if hdr[n][0] != () or not hdr[n][1].startswith("<U"):
                q.append(f"{n} header {hdr[n]}")
        if q:
            return None, q
        m, part, hist, uck, ks = read_small(p)
    except Exception as e:     # noqa: BLE001
        return None, [f"not readable ({type(e).__name__}: {sanitize(e)})"]
    pt = p.with_suffix(".pt")
    if not pt.exists() or pt.stat().st_size == 0:
        q.append(".pt file missing or empty")
    miss = [k for k in META_KEYS if k not in m]
    if miss:
        return None, q + [f"meta keys missing {miss}"]
    lab, g, pct, u, f, s, cfg = (pid[k] for k in ("labels", "group", "pct", "u", "fold", "seed", "cfg"))
    exp = dict(run=run, id=i, labels=lab, perm_rep=None if lab == "true" else int(lab[4:]), group=g, c=C, fold=f,
               seed=s, cfg=cfg, lr=LRWD[cfg][0], wd=LRWD[cfg][1], fraction=pct, subset=u,
               subset_seed=0 if u == 0 else SUBSET_SEEDS[u - 1], max_epochs=MAX_EPOCHS, epochs_run=MAX_EPOCHS,
               status="ok", config_sha=plan_csha, keys_sha=T.keys_sha, seed_int=RT.seed_int(s, f, C), device="cuda")
    for k, v in exp.items():
        if not (m[k] == v and type(m[k]) is type(v) or (isinstance(v, float) and isinstance(m[k], float) and m[k] == v)):
            q.append(f"meta {k} = {m[k]!r}, expected {v!r}")
    if ks != T.keys_sha:
        q.append("keys_sha array differs from the dataset")
    sp = T.splits[f]
    try:
        S = T.subset(f, pct, u)
        L = T.labels(lab, pct, u, f, s)
    except Exception as e:     # noqa: BLE001
        return None, q + [f"subset / labels not computable: {e}"]
    nn = dict(n_train_scenes=len(S["cells"]), n_train=len(S["rows"]), n_train_unused=len(sp.train) - len(S["rows"]),
              n_val=len(sp.val), n_test=len(sp.test), n_val_pairs=L["n_val_pairs"])
    for k, v in nn.items():
        if m[k] != v:
            q.append(f"meta {k} = {m[k]!r}, expected {v}")
    if m["subset_sha"] != S["sha"]:
        q.append("subset_sha differs from the subset recomputed here")
    if m["y_fit_sha"] != L["sha"]:
        q.append("y_fit_sha differs from the fit labels recomputed here")
    if not np.array_equal(part, S["part"]):
        q.append("part array differs from the split / subset recomputed here")
    # history
    upe = -(-len(S["rows"]) // BATCH)
    hp = []
    if not np.array_equal(hist[:, 0], np.arange(1, MAX_EPOCHS + 1)):
        hp.append("epoch column")
    if not (np.isfinite(hist[:, [1, 2]]).all() and (hist[:, [1, 2]] >= 0).all()):
        hp.append("train / val bce not finite")
    if not (hist[:, 4] == L["n_val_pairs"]).all():
        hp.append("n_val_pairs column")
    va = hist[:, 3]
    if L["n_val_pairs"] == 0:
        if not np.isnan(va).all():
            hp.append("val_auroc must be NaN without a validation pair")
    elif not (np.isfinite(va).all() and (va >= 0).all() and (va <= 1).all()):
        hp.append("val_auroc not finite in [0, 1]")
    if not (hist[:, 5] == upe).all():
        hp.append(f"updates_in_epoch (expected {upe})")
    if not np.array_equal(hist[:, 6], np.cumsum(hist[:, 5])) or not (np.diff(hist[:, 6]) > 0).all():
        hp.append("cum_updates not the cumulative sum / not increasing")
    if not (np.isfinite(hist[:, 7]).all() and (hist[:, 7] >= 0).all()):
        hp.append("epoch_seconds")
    if not np.array_equal(uck[:, 0], np.array(U_POINTS, float)):
        hp.append("ucheck cum_updates")
    if not np.array_equal(uck[:, 2], np.ceil(uck[:, 0] / upe)):
        hp.append("ucheck epoch")
    if not (np.isfinite(uck[:, 1]).all() and (uck[:, 1] >= 0).all()):
        hp.append("ucheck val_bce")
    if MAX_EPOCHS * upe < U_MAX:
        hp.append("fewer updates than u_max")
    q += [f"hist / ucheck: {x}" for x in hp]
    rc = None
    if not hp:
        rc = recompute_cands(hist, uck)
        q += cand_problems(m["cand"], rc)
        if m["overfit_sign"] is not rc["overfit_sign"]:
            q.append(f"overfit_sign = {m['overfit_sign']!r}, recomputed {rc['overfit_sign']}")
    cs = m["cand_state_sha1"]
    if not (isinstance(cs, dict) and set(cs) == set(CANDS) and all(isinstance(v, str) and v for v in cs.values())):
        q.append(f"cand_state_sha1 {cs!r}")
    elif rc is not None:
        if rc["A10"]["epoch"] == rc["A100"]["epoch"] and cs["A10"] != cs["A100"]:
            q.append("A10 and A100 have the same epoch but different state sha1")
        if rc["ARANK"]["epoch"] is None and cs["ARANK"] != cs["A100"]:
            q.append("no ARANK: the A100 state must be stored in its place")
        if rc["ARANK"]["epoch"] == rc["A100"]["epoch"] and cs["ARANK"] != cs["A100"]:
            q.append("ARANK and A100 have the same epoch but different state sha1")
    if not (isinstance(m["train_time_s"], (int, float)) and math.isfinite(m["train_time_s"])
            and m["train_time_s"] >= 0):
        q.append("train_time_s")
    for k in ("code_sha", "runner_sha", "gpu_name", "torch_version", "commit", "init_sha1", "finished_at"):
        if not (isinstance(m[k], str) and m[k]):
            q.append(f"meta {k} empty")
    rec = dict(meta=m, part=part, hist=hist, ucheck=uck, cand=rc)
    return rec, q


def gate(run: str, rdir: Path, odir: Path, T: Truth, mode: str, require_selftest: bool) -> dict:
    problems = list(module_constants_check())
    info = dict(mode=mode)
    pj = rdir / "plan.json"
    if not pj.exists():
        raise GateFailed(["plan.json missing"])
    try:
        R = json.loads(pj.read_text())
    except Exception as e:     # noqa: BLE001
        raise GateFailed([f"plan.json not readable: {type(e).__name__}"])
    miss = [k for k in PLAN_KEYS if k not in R]
    if miss:
        raise GateFailed([f"plan.json: key(s) {miss} missing"])
    if R["run"] != run:
        problems.append(f"plan.json run = {R['run']!r}, expected {run!r}")
    if R["smoke"] is not False:
        problems.append(f"plan.json smoke = {R['smoke']!r} (an evaluation needs a non-smoke run)")
    csha = config_sha(R["settings"])
    if csha != R["config_sha"]:
        problems.append(f"plan.json config_sha {R['config_sha']} != sha1 of its settings {csha}")
    problems += settings_problems(R["settings"], expected_settings(T.d))
    pdoc = repo_root() / "docs" / "plan" / "PLAN_GF_LEARNING.md"
    info["plan_json"] = dict(run=R["run"], smoke=R["smoke"], config_sha=R["config_sha"], config_sha_recomputed=csha,
                             plan_doc=R["plan_doc"], plan_doc_sha256=R["plan_doc_sha256"],
                             plan_doc_sha256_now=sha256(pdoc) if pdoc.exists() else None, written_at=R["written_at"],
                             sha256=sha256(pj))
    oc = odir / "plan.json"
    info["plan_json"]["out_copy"] = ("missing" if not oc.exists() else
                                     "identical" if sha256(oc) == sha256(pj) else "differs")
    if info["plan_json"]["out_copy"] == "differs":
        problems.append("the copy of plan.json in the output directory differs from the run's plan.json")
    if not isinstance(R["batches"], dict) or set(R["batches"]) != set(BATCH_NAMES):
        problems.append(f"plan.json batches keys {sorted(R['batches']) if isinstance(R['batches'], dict) else None}")
    else:
        for b in BATCH_NAMES:
            ids = list(R["batches"][b])
            if len(ids) != len(set(ids)) or set(ids) != set(expected_ids(b)):
                problems.append(f"plan.json batch {b}: ids differ from the plan's batch table "
                                f"({len(ids)} listed, {len(expected_ids(b))} expected)")

    # file set
    fdir = rdir / "fits"
    present = {p.stem for p in fdir.glob("*.npz")} if fdir.is_dir() else set()
    all_exp = {i for b in BATCH_NAMES for i in expected_ids(b)}
    unexpected = sorted(present - all_exp)
    other = sorted(p.name for p in fdir.iterdir() if p.suffix not in (".npz", ".pt")) if fdir.is_dir() else []
    if unexpected:
        problems.append(f"{len(unexpected)} unexpected fit file(s), e.g. {unexpected[0]}")
    binfo, bprob, recs = {}, {b: [] for b in BATCH_NAMES}, {}
    for b in BATCH_NAMES:
        ids = expected_ids(b)
        missing = [i for i in ids if i not in present]
        binfo[b] = dict(expected=len(ids), present=len(ids) - len(missing), missing=len(missing),
                        missing_examples=missing[:5], done_file=find_done(rdir, b))
        if missing:
            bprob[b].append(f"{len(missing)} expected fit file(s) missing, e.g. {missing[0]}")
        if binfo[b]["done_file"] is None:
            bprob[b].append(f"DONE_{b} missing")
        for i in ids:
            if i not in present:
                continue
            rec, q = check_fit(i, fdir / f"{i}.npz", T, R["config_sha"], run)
            bprob[b] += [f"{i}: {x}" for x in q]
            if rec is not None:
                recs[i] = rec
    info["files"] = dict(unexpected_npz=unexpected, other_files=other, batches=binfo)

    # cross-fit label checks: one y_fit_sha per (labels, fraction, subset, fold, seed); perm differ from true and from
    # each other; perm0 at 100 % equals the gf25_v1 permutation labels
    lab = {}
    for i, r in recs.items():
        m = r["meta"]
        lab.setdefault((m["labels"], m["fraction"], m["subset"], m["fold"], m["seed"]), {}).setdefault(
            m["y_fit_sha"], []).append(i)
    n_not_unique = 0
    for k, v in lab.items():
        if len(v) != 1:
            n_not_unique += 1
            b = batch_of_id(next(iter(v.values()))[0])
            bprob[b].append(f"y_fit_sha not unique for {k}: {len(v)} values over groups / grid cells")
    n_eq_true, n_eq_other = 0, 0
    for (labels, pct, u, f, s), v in lab.items():
        if labels == "true" or len(v) != 1:
            continue
        h = next(iter(v))
        b = batch_of_id(next(iter(v.values()))[0])
        t = lab.get(("true", pct, u, f, s))
        if t and h in t:
            n_eq_true += 1
            bprob[b].append(f"y_fit_sha of {(labels, pct, u, f, s)} equals the true-label hash")
        for r2 in PERM_REPS:
            o = f"perm{r2}"
            if o != labels and (o, pct, u, f, s) in lab and h in lab[(o, pct, u, f, s)]:
                n_eq_other += 1
                bprob[b].append(f"y_fit_sha of {(labels, pct, u, f, s)} equals that of {o}")
    gf25 = gf25_perm_hashes()
    n_gf25_bad = 0
    for (f, s), h in gf25.items():
        v = lab.get(("perm0", 100, 0, f, s))
        if v is not None and set(v) != {h}:
            n_gf25_bad += 1
            bprob["K2"].append(f"perm0 at 100 % fold {f} seed {s}: y_fit_sha differs from the gf25_v1 perm labels")
    if len(gf25) != len(FOLDS) * len(SEEDS):
        problems.append(f"gf25_v1 fits.csv: {len(gf25)} perm label hashes, expected 15")
    info["labels"] = dict(groups_checked=len(lab), not_unique=n_not_unique, perm_equal_true=n_eq_true,
                          perm_equal_other_perm=n_eq_other, perm0_100_vs_gf25_mismatch=n_gf25_bad,
                          recomputed="own implementation of plan section 3 (checked against v4_train.fit_labels_v4)")

    # uniformity: K1 + K2 define the values; K3 / K4 must match them
    def vals(batches, key):
        return sorted({recs[i]["meta"][key] for b in batches for i in expected_ids(b) if i in recs})

    uni = {}
    for key in ("code_sha", "runner_sha", "gpu_name", "torch_version"):
        v12 = vals(REQUIRED_BATCHES, key)
        uni[key] = {b: vals([b], key) for b in BATCH_NAMES}
        if len(v12) > 1:
            for b in REQUIRED_BATCHES:
                bprob[b].append(f"{len(v12)} different {key} values over K1 and K2")
        for b in ("K3", "K4"):
            vb_ = vals([b], key)
            if vb_ and (len(vb_) > 1 or vb_ != v12):
                bprob[b].append(f"{key} values {len(vb_)} / not equal to K1 and K2")
    info["uniformity"] = dict(values=uni, commits={b: vals([b], "commit") for b in BATCH_NAMES})

    # precheck.json and unit_tests.json (training side)
    for name in ("precheck.json", "unit_tests.json"):
        p = odir / name
        if not p.exists():
            problems.append(f"{name} missing")
            info[name] = None
            continue
        try:
            fl = pass_flags(json.loads(p.read_text()))
        except Exception as e:     # noqa: BLE001
            problems.append(f"{name} not readable ({type(e).__name__})")
            info[name] = None
            continue
        info[name] = dict(sha256=sha256(p), n_flags=len(fl), failed=[x for x, ok in fl if not ok][:20],
                          all_passed=bool(fl) and all(ok for _, ok in fl))
        if not fl:
            problems.append(f"{name}: no pass flag found")
        elif not all(ok for _, ok in fl):
            problems.append(f"{name}: failed flag(s) {[x for x, ok in fl if not ok][:5]}")

    # the self-test of this program, with the current file
    if require_selftest:
        st = out_dir_of(SELFTEST_RUN) / "eval_selftest.json"
        cur = sha256(Path(__file__))
        if not st.exists():
            problems.append("eval_selftest.json missing (run gf_learning_eval.py --selftest first)")
            info["selftest"] = None
        else:
            sj = json.loads(st.read_text())
            info["selftest"] = dict(all_passed=sj.get("all_passed"), sha256=sj.get("gf_learning_eval_sha256"),
                                    commit=sj.get("commit"), finished_at=sj.get("finished_at"),
                                    n_tests=len(sj.get("tests", {})))
            if sj.get("all_passed") is not True:
                problems.append("eval_selftest.json: not all passed")
            if sj.get("gf_learning_eval_sha256") != cur:
                problems.append("eval_selftest.json was written by another version of gf_learning_eval.py")
        info["gf_learning_eval_sha256"] = cur

    # decisions
    included, excluded = [], {}
    for b in BATCH_NAMES:
        if not bprob[b]:
            included.append(b)
        else:
            excluded[b] = [sanitize(x) for x in bprob[b][:20]] + ([f"... {len(bprob[b]) - 20} more"]
                                                                   if len(bprob[b]) > 20 else [])
    if mode == "formal":
        for b in REQUIRED_BATCHES:
            problems += [f"{b}: {x}" for x in bprob[b]]
    else:
        # --allow-incomplete: K1 / K2 may miss fits (or their DONE file), but every present fit must pass its checks
        for b in REQUIRED_BATCHES:
            problems += [f"{b}: {x}" for x in bprob[b] if "expected fit file(s) missing" not in x
                         and not x.startswith("DONE_")]
    info["batch_problems"] = {b: len(bprob[b]) for b in BATCH_NAMES}
    info["problems"] = [sanitize(x) for x in problems]
    if problems:
        raise GateFailed(problems)
    if mode == "incomplete":
        included = [b for b in included if b not in REQUIRED_BATCHES] + [b for b in REQUIRED_BATCHES]
        included = [b for b in BATCH_NAMES if b in included]
    info["included"] = included
    info["excluded"] = {b: v for b, v in excluded.items() if b not in REQUIRED_BATCHES or mode == "formal"}
    if mode == "incomplete":
        info["required_incomplete"] = {b: [sanitize(x) for x in bprob[b][:5]] for b in REQUIRED_BATCHES if bprob[b]}
    use = {i: r for i, r in recs.items() if batch_of_id(i) in included}
    return dict(info=info, recs=use, plan=R)


def gf25_perm_hashes() -> dict:
    p = repo_root() / "complementarity" / "results" / "gated_fusion" / "fits.csv"
    fz = pd.read_csv(p, dtype={"labels": str})
    fz = fz[fz.labels == "perm"]
    out = {}
    for (f, s), df in fz.groupby(["fold", "seed"]):
        v = set(df.y_fit_sha)
        out[(int(f), int(s))] = next(iter(v)) if len(v) == 1 else "not unique"
    return out


# ----------------------------------------------------------------------------------------------------------------
# after the gate: scores, selection, out-of-fold scores
def read_scores(recs: dict, rdir: Path, T: Truth, check_val_auroc: bool = True) -> tuple:
    """Reads every per-call score array of the included fits and checks its structure (NaN exactly at call index >= L
    for each candidate, finite values in [0, 1] elsewhere) and, with check_val_auroc, that the validation AUROC of the
    stored A10, A100, ARANK scores equals the recorded value up to the score-rounding slack (Truth.val_auroc_slack).
    Returns ({id: (4, N) float32 running max at 25}, {id: [problems]}, info). Validation pairs only (no test
    quantity). check_val_auroc is False only for the synthetic self-test run, whose planted histories are not built
    from its artificial scores (a dedicated self-test case runs the check)."""
    rmax, bad = {}, {}
    same_epoch_diff = []
    vauc_diff = []
    vauc_within_slack = []
    reg = {}
    for i, r in recs.items():
        x = read_percall(rdir / "fits" / f"{i}.npz")
        q = []
        if x.shape != (len(CANDS), N_EPISODES, C) or x.dtype != np.float32:
            bad[i] = [f"percall {x.shape} {x.dtype}"]
            continue
        for k in range(len(CANDS)):
            if not np.array_equal(np.isnan(x[k]), ~T.valid):
                q.append(f"percall {CANDS[k]}: NaN pattern differs from the episode lengths")
            v = x[k][T.valid]
            if not (np.isfinite(v).all() and (v >= 0).all() and (v <= 1).all()):
                q.append(f"percall {CANDS[k]}: scores not finite or outside [0, 1]")
        if q:
            bad[i] = q
            continue
        rm = np.nanmax(x, axis=2).astype(np.float32)                 # (4, N): running max over calls 0..24
        rmax[i] = rm
        m, rc = r["meta"], r["cand"]
        for a_, b_ in (("A10", "A100"), ("ARANK", "A100")):
            if rc[a_]["epoch"] == rc[b_]["epoch"] or (a_ == "ARANK" and rc[a_]["epoch"] is None):
                ka, kb = CANDS.index(a_), CANDS.index(b_)
                if not np.array_equal(x[ka], x[kb], equal_nan=True):
                    same_epoch_diff.append(f"{i}: {a_} / {b_}")
        # validation AUROC recomputed from the stored candidate scores against the recorded (hist) value that the
        # candidates and the ARANK selection use: beyond score-rounding slack it is a problem of the fit (a required
        # batch stops the evaluation, K3 / K4 are excluded as whole batches); within the slack it is counted
        lab_ = (m["labels"], m["fraction"], m["subset"], m["fold"], m["seed"])
        for k, cn in enumerate(("A10", "A100", "ARANK")):
            if cn == "ARANK" and rc[cn]["epoch"] is None:
                continue
            va = T.val_auroc(rm[k].astype(np.float64), *lab_)
            vr = fnum(rc[cn]["val_auroc"])
            if math.isnan(va) and math.isnan(vr):
                dv = 0.0
            elif math.isfinite(va) and math.isfinite(vr):
                dv = abs(va - vr)
            else:
                dv = float("inf")
            vauc_diff.append(dv)
            if dv > 1e-9 and check_val_auroc:
                slack = T.val_auroc_slack(rm[k], *lab_)
                if dv > slack + 1e-9:
                    q.append(f"validation AUROC of {cn} recomputed from the stored scores {va:.6f} differs from the "
                             f"recorded value {vr:.6f} by more than the score-rounding slack {slack:.6f}")
                else:
                    vauc_within_slack.append(f"{i}: {cn} {dv:.3g} <= {slack:.3g}")
        if q:
            bad[i] = q
            rmax.pop(i)
            continue
        if m["labels"] == "true" and m["fraction"] == 100:
            reg[i] = x[0].copy()
    info = dict(fits_read=len(recs), bad=len(bad), same_epoch_scores_differ=len(same_epoch_diff),
                same_epoch_scores_differ_examples=same_epoch_diff[:5],
                val_auroc_recomputed_from_scores=dict(n=len(vauc_diff),
                                                      max_abs_diff=float(max(vauc_diff)) if vauc_diff else None,
                                                      n_above_1e_9=int(sum(v > 1e-9 for v in vauc_diff)),
                                                      n_above_1e_9_within_slack=len(vauc_within_slack),
                                                      within_slack_examples=vauc_within_slack[:10],
                                                      near_tie_window=NEAR_TIE, checked=check_val_auroc,
                                                      note="validation pairs only; a difference above the "
                                                           "score-rounding slack is a score-structure problem of the "
                                                           "fit (stops K1 / K2, excludes K3 / K4)"))
    return rmax, bad, info, reg


def select_cells(by: dict) -> dict:
    """by: {cfg: cand dict (recomputed)} of one (labels, group, fraction, subset, fold, seed). Returns
    {rule: cfg or None}. A10, A100, U700: lowest candidate val_bce, ties smallest cfg name. ARANK: highest val_auroc,
    then lower val_bce, then earlier epoch, then smallest cfg name; cells without ARANK cannot be selected."""
    out = {}
    for r in ("A10", "A100", "U700"):
        out[r] = min(CFGS, key=lambda c_: (by[c_][r]["val_bce"], c_))
    el = [c_ for c_ in CFGS if by[c_]["ARANK"]["epoch"] is not None]
    out["ARANK"] = (min(el, key=lambda c_: (-by[c_]["ARANK"]["val_auroc"], by[c_]["ARANK"]["val_bce"],
                                            by[c_]["ARANK"]["epoch"], c_)) if el else None)
    return out


def select_all(recs: dict) -> pd.DataFrame:
    by = {}
    for i, r in recs.items():
        m = r["meta"]
        by.setdefault((m["labels"], m["group"], m["fraction"], m["subset"], m["fold"], m["seed"]), {})[m["cfg"]] = (i, r)
    rows = []
    for k in sorted(by, key=lambda k: (LABELS.index(k[0]), GROUPS.index(k[1]), k[2], k[3], k[4], k[5])):
        v = by[k]
        if set(v) != set(CFGS):
            continue
        cand = {c_: v[c_][1]["cand"] for c_ in CFGS}
        sel = select_cells(cand)
        for rule in RULES:
            c_ = sel[rule]
            row = dict(labels=k[0], perm_rep="" if k[0] == "true" else int(k[0][4:]), group=k[1], fraction=k[2],
                       subset=k[3], fold=k[4], seed=k[5], rule=rule, cfg=c_ if c_ else "",
                       id=v[c_][0] if c_ else "")
            cd = cand[c_][rule] if c_ else {}
            row.update(cand_epoch=cd.get("epoch"), cand_updates=cd.get("updates"), cand_val_bce=cd.get("val_bce"),
                       cand_val_auroc=cd.get("val_auroc"))
            for cc in CFGS:
                x = cand[cc][rule]
                row[f"val_bce_{cc}"] = x.get("val_bce")
                row[f"val_auroc_{cc}"] = x.get("val_auroc", np.nan)
                row[f"epoch_{cc}"] = x.get("epoch")
            rows.append(row)
    return pd.DataFrame(rows)


def oof_scores(sel: pd.DataFrame, rmax: dict, recs: dict, T: Truth) -> tuple:
    """{arm_id: (3, N) float64} for every arm with a selection in all 15 (fold, seed); arms without a full
    selection (no ARANK somewhere) are listed."""
    out, cov, missing = {}, {}, {}
    for (lab, g, pct, u, rule), df in sel.groupby(["labels", "group", "fraction", "subset", "rule"], sort=False):
        aid = arm_id(lab, g, int(pct), int(u), rule)
        if (df.id == "").any() or len(df) != len(FOLDS) * len(SEEDS):
            missing[aid] = int((df.id == "").sum())
            continue
        sc = np.full((len(SEEDS), T.N), np.nan)
        n = np.zeros((len(SEEDS), T.N), int)
        k = CANDS.index(rule)
        for r in df.itertuples():
            te = np.flatnonzero(recs[r.id]["part"] == PART_TEST)
            assert np.all(T.d.fold[te] == r.fold), f"{r.id}: test part is not the episodes of test fold {r.fold}"
            si = SEEDS.index(r.seed)
            assert np.isnan(sc[si, te]).all(), f"{r.id}: an episode got a second test score"
            sc[si, te] = rmax[r.id][k, te].astype(np.float64)
            n[si, te] += 1
        assert (n == 1).all(), f"{aid}: not exactly one score per episode and seed"
        assert np.isfinite(sc).all(), f"{aid}: an episode has no OOF score"
        out[aid] = sc
        cov[aid] = int((n == 1).all(0).sum())
    return out, cov, missing


class Pairs:
    def __init__(self, d: RD.Data):
        P = CP.build_pairs(C)
        self.P = P
        self.keys = [str(k) for k in d.keys]
        kix = {k: i for i, k in enumerate(self.keys)}
        self.f_rows = np.array([kix[k] for k in P.f_key])
        self.s_rows = np.array([kix[k] for k in P.s_key])
        self.check = dict(n_pairs=len(P), n_scenes=P.n_cells, n_tasks=P.n_tasks,
                          fail_side_fails=bool((d.fail[self.f_rows] == 1).all()),
                          success_side_succeeds=bool((d.fail[self.s_rows] == 0).all()),
                          same_scene=bool(np.array_equal(d.cell_id[self.f_rows], d.cell_id[self.s_rows])
                                          and np.array_equal(d.cell_id[self.f_rows], P.gi)),
                          both_in_E=bool((d.in_E[self.f_rows] == 1).all() and (d.in_E[self.s_rows] == 1).all()),
                          success_runs_to_c=bool((d.n_calls[self.s_rows] >= C).all()))
        self.check["passed"] = bool(len(P) == N_PAIRS and P.n_cells == N_SCENES_PAIRS and P.n_tasks == N_TASKS
                                    and all(v for v in self.check.values() if isinstance(v, bool)))
        assert self.check["passed"], f"pair check failed: {self.check}"
        self.base = dict(n_pairs=len(P), n_cells=P.n_cells, n_tasks=P.n_tasks)

    def values(self, sc: np.ndarray) -> np.ndarray:
        """(3, n_pairs) per-seed pair values (comp.pairs.pair_value_matrix, tol 1e-6)."""
        return CP.pair_value_matrix([dict(zip(self.keys, x.tolist())) for x in sc], self.P, TOL)

    def stat(self, v) -> dict:
        v = np.asarray(v, float)
        assert v.shape == (len(self.P),)
        if not np.isfinite(v).all():
            return dict(estimate=np.nan, ci_lo=np.nan, ci_hi=np.nan)
        bt = CP.bootstrap_distribution(v, self.P, "init")
        lo, hi = CP.percentile_ci(bt, 0.95)
        return dict(estimate=float(v.mean()), ci_lo=lo, ci_hi=hi)


# ----------------------------------------------------------------------------------------------------------------
# contrasts (plan section 5)
def comb(*parts) -> dict:
    """Linear combination of arms: comb((+1, terms), (-1, terms)) with terms {arm_id: coef}."""
    out = {}
    for s, t in parts:
        for k, v in t.items():
            out[k] = out.get(k, 0) + s * v
    return {k: v for k, v in out.items() if v != 0}


def dif(x: str, y: str) -> dict:
    return comb((1, {x: 1}), (-1, {y: 1}))


JUDGED_IDS = ("A-D10", "A-D100", "A-DD", "A-OWN7", "A-OWN4", "B-D25", "B-D100", "B-DD")
MAIN_IDS = ("A-DD", "B-DD")


def judged_specs(L: str) -> list:
    """The eight judged contrasts with labels L (true, or a permutation for the control rows)."""
    d10 = dif(a(L, "GF7", 100, "A10"), a(L, "GF4", 100, "A10"))
    d100 = dif(a(L, "GF7", 100, "A100"), a(L, "GF4", 100, "A100"))
    d25 = dif(a(L, "GF7", 25, "A100"), a(L, "GF4", 25, "A100"))
    return [("A-D10", "GF7 - GF4, 100 %", "A10", d10),
            ("A-D100", "GF7 - GF4, 100 %", "A100", d100),
            ("A-DD", "A-D100 - A-D10", "A100 - A10", comb((1, d100), (-1, d10))),
            ("A-OWN7", "GF7 (A100) - GF7 (A10), 100 %", "A100 - A10",
             dif(a(L, "GF7", 100, "A100"), a(L, "GF7", 100, "A10"))),
            ("A-OWN4", "GF4 (A100) - GF4 (A10), 100 %", "A100 - A10",
             dif(a(L, "GF4", 100, "A100"), a(L, "GF4", 100, "A10"))),
            ("B-D25", "GF7 - GF4, 25 % (subset 1)", "A100", d25),
            ("B-D100", "GF7 - GF4, 100 % (= A-D100)", "A100", d100),
            ("B-DD", "B-D100 - B-D25", "A100", comb((1, d100), (-1, d25)))]


def descriptive_specs(with_k3: bool) -> list:
    t = "true"
    out = []
    dr = dif(a(t, "GF7", 100, "ARANK"), a(t, "GF4", 100, "ARANK"))
    d100 = dif(a(t, "GF7", 100, "A100"), a(t, "GF4", 100, "A100"))
    out += [("A-DRANK", "GF7 - GF4, 100 %", "ARANK", dr),
            ("A-DU700", "GF7 - GF4, 100 %", "U700", dif(a(t, "GF7", 100, "U700"), a(t, "GF4", 100, "U700"))),
            ("A-OWN6", "GF6 (A100) - GF6 (A10), 100 %", "A100 - A10",
             dif(a(t, "GF6", 100, "A100"), a(t, "GF6", 100, "A10")))]
    for r, nm in (("A10", "A-E10"), ("A100", "A-E100"), ("ARANK", "A-ERANK")):
        out.append((nm, "GF7 - GF6, 100 %", r, dif(a(t, "GF7", 100, r), a(t, "GF6", 100, r))))
    for g in GROUPS:
        out.append((f"A-RK{g[2]}", f"{g} (ARANK) - {g} (A100), 100 %", "ARANK - A100",
                    dif(a(t, g, 100, "ARANK"), a(t, g, 100, "A100"))))
    out.append(("A-RKD", "A-DRANK - A-D100", "ARANK - A100", comb((1, dr), (-1, d100))))
    for p in (50, 75):
        out.append((f"B-D{p}", f"GF7 - GF4, {p} % (subset 1)", "A100",
                    dif(a(t, "GF7", p, "A100"), a(t, "GF4", p, "A100"))))
    for g in ("GF7", "GF4"):
        out.append((f"B-OWN{g[2]}", f"{g}: 100 % - 25 % (subset 1)", "A100",
                    dif(a(t, g, 100, "A100"), a(t, g, 25, "A100"))))
    for r, pre in (("A10", "B10"), ("U700", "BU"), ("ARANK", "BRK")):     # data-amount curve under each other rule
        dd = {p: dif(a(t, "GF7", p, r), a(t, "GF4", p, r)) for p in FRACTIONS}
        for p in FRACTIONS:
            out.append((f"{pre}-D{p}", f"GF7 - GF4, {p} %" + (" (subset 1)" if p < 100 else ""), r, dd[p]))
        out.append((f"{pre}-DD", f"{pre}-D100 - {pre}-D25", r, comb((1, dd[100]), (-1, dd[25]))))
    if with_k3:
        for u in (2, 3, "pool"):
            sfx = f"u{u}" if u != "pool" else "pool"
            dd = {p: dif(arm_id(t, "GF7", p, u, "A100"), arm_id(t, "GF4", p, u, "A100")) for p in (25, 50, 75)}
            nm = f"subset {u}" if u != "pool" else "subsets 1-3 pooled"
            for p in (25, 50, 75):
                out.append((f"B-D{p}-{sfx}", f"GF7 - GF4, {p} % ({nm})", "A100", dd[p]))
            out.append((f"B-DD-{sfx}", f"B-D100 - B-D25-{sfx}", "A100", comb((1, d100), (-1, dd[25]))))
    for g in GROUPS:
        out.append((f"REG-{g}", f"{g} at 100 % (A10) - {g} of gf25_v1 (reference)", "A10 - gf25_v1",
                    dif(a(t, g, 100, "A10"), REF_ARM[g])))
    out.append(("REF-M", "A-D100 - (M7 - M4 of phase 1)", "A100 - phase 1",
                comb((1, d100), (-1, dif(P1_ARM["M7"], P1_ARM["M4"])))))
    return out


def judge(perm_arm_lo: list, pd_lo, pd_hi, lo, hi) -> dict:
    """Control rule and reading rule of plan section 5 (unrounded values). perm_arm_lo: ci_lo under the permutation of
    every arm that enters the contrast; pd_lo, pd_hi: interval of the same contrast under the permutation."""
    vals = [fnum(x) for x in list(perm_arm_lo) + [pd_lo, pd_hi]]
    if not perm_arm_lo or not all(math.isfinite(x) for x in vals):
        return dict(level_ok=None, diff_ok=None, control_pass=False, reading="not judged")
    level_ok = bool(all(fnum(x) <= 0.5 for x in perm_arm_lo))
    diff_ok = bool(fnum(pd_lo) <= 0.0 <= fnum(pd_hi))
    cp = level_ok and diff_ok
    if not cp:
        w = "not judged"
    elif fnum(lo) > 0:
        w = "higher"
    elif fnum(hi) < 0:
        w = "lower"
    else:
        w = "cannot be distinguished"
    return dict(level_ok=level_ok, diff_ok=diff_ok, control_pass=cp, reading=w)


def perm_condition(terms_true: dict, L: str, M: dict, stats: dict, PR: Pairs) -> dict | None:
    """Level and difference conditions of one contrast under permutation L; None when an arm is missing."""
    tp = {k.replace("true-", f"{L}-", 1): v for k, v in terms_true.items()}
    if any(k not in M for k in tp):
        return None
    st = PR.stat(sum(v * M[k] for k, v in tp.items()))
    lv = {k: stats[k]["ci_lo"] for k in tp}
    return dict(arms_ci_lo=lv, diff=st, level_ok=bool(all(x <= 0.5 for x in lv.values())),
                diff_ok=bool(st["ci_lo"] <= 0.0 <= st["ci_hi"]))


def build_contrasts(M: dict, stats: dict, PR: Pairs, with_k3: bool, with_k4: bool) -> tuple:
    """contrasts.csv rows, control details and the replicate rows. M: {arm_id: seed-mean pair values}; stats:
    {arm_id: stat dict}."""
    rows, controls, reps = [], {}, []
    base = PR.base
    cols0 = dict(level_ok="", diff_ok="", control_pass="", n_reps="", n_reps_violating="", control_unstable="")
    for cid, txt, rule, terms in judged_specs("true"):
        role = "main" if cid in MAIN_IDS else "judged"
        miss = [k for k in terms if k not in M]
        st = (PR.stat(sum(v * M[k] for k, v in terms.items())) if not miss
              else dict(estimate=np.nan, ci_lo=np.nan, ci_hi=np.nan))
        r = dict(id=cid, labels="true", perm_rep="", contrast=txt, rule=rule, role=role, **st, **base, **cols0)
        notes = []
        pc = perm_condition(terms, "perm0", M, stats, PR)
        ctl = dict(contrast=txt, rule=rule, role=role, arms=sorted(terms))
        if miss:
            j = dict(level_ok=None, diff_ok=None, control_pass=False, reading="not judged")
            notes.append("missing data: " + ", ".join(miss))
        if pc is None:
            j = dict(level_ok=None, diff_ok=None, control_pass=False, reading="not judged")
            notes.append("control not complete")
            ctl.update(j)
        else:
            if not miss:
                j = judge(list(pc["arms_ci_lo"].values()), pc["diff"]["ci_lo"], pc["diff"]["ci_hi"], st["ci_lo"],
                          st["ci_hi"])
            for k, v in pc["arms_ci_lo"].items():
                if not v <= 0.5:
                    notes.append(f"level condition: {k} ci_lo {v!r} > 0.5")
            if not pc["diff_ok"]:
                notes.append(f"difference condition: permutation-0 interval [{pc['diff']['ci_lo']!r}, "
                             f"{pc['diff']['ci_hi']!r}] does not contain 0")
            ctl.update(j, perm0=pc)
        if with_k4 and pc is not None:
            nv, per = 0, {}
            for rp in PERM_REPS:
                c2 = perm_condition(terms, f"perm{rp}", M, stats, PR)
                assert c2 is not None, f"K4 included but {cid} perm{rp} arms missing"
                per[rp] = dict(level_ok=c2["level_ok"], diff_ok=c2["diff_ok"])
                nv += int(not (c2["level_ok"] and c2["diff_ok"]))
            unstable = nv >= 2
            r.update(n_reps=len(PERM_REPS), n_reps_violating=nv, control_unstable=unstable)
            ctl.update(replicates=per, n_reps_violating=nv, control_unstable=unstable)
            if unstable:
                notes.append(UNSTABLE_NOTE.format(n=nv))
        r.update(level_ok=j["level_ok"], diff_ok=j["diff_ok"], control_pass=j["control_pass"],
                 reading_en=j["reading"], reading_zh=WORD_ZH[j["reading"]], note="; ".join(notes))
        controls[cid] = ctl
        rows.append(r)
    # control rows (permutation 0) and the replicate rows (permutations 0-4 when K4 is included)
    for rp in (PERM_REPS if with_k4 else (0,)):
        L = f"perm{rp}"
        for cid, txt, rule, terms in judged_specs(L):
            if any(k not in M for k in terms):
                continue
            st = PR.stat(sum(v * M[k] for k, v in terms.items()))
            if rp == 0:
                rows.append(dict(id=cid, labels=L, perm_rep=rp, contrast=txt, rule=rule, role="control", **st, **base,
                                 **cols0, reading_zh=WORD_ZH["control"], reading_en="control", note=""))
            if with_k4:
                tt = {k.replace(f"{L}-", "true-", 1): v for k, v in terms.items()}
                pc = perm_condition(tt, L, M, stats, PR)
                reps.append(dict(kind="contrast", perm_rep=rp, id=cid, arm_id="", contrast=txt, rule=rule, **st,
                                 level_ok=pc["level_ok"], diff_ok=pc["diff_ok"]))
    # descriptive contrasts
    for cid, txt, rule, terms in descriptive_specs(with_k3):
        miss = [k for k in terms if k not in M]
        st = (PR.stat(sum(v * M[k] for k, v in terms.items())) if not miss
              else dict(estimate=np.nan, ci_lo=np.nan, ci_hi=np.nan))
        rows.append(dict(id=cid, labels="true", perm_rep="", contrast=txt, rule=rule, role="descriptive", **st, **base,
                         **cols0, reading_zh=WORD_ZH["descriptive only"], reading_en="descriptive only",
                         note=("missing data: " + ", ".join(miss)) if miss else ""))
    if with_k4:
        for k in sorted(M):
            mm = re.match(r"perm(\d)-", k)
            if mm:
                reps.append(dict(kind="level", perm_rep=int(mm[1]), id="", arm_id=k, contrast="", rule=k.split("-")[-1],
                                 **stats[k], level_ok=bool(stats[k]["ci_lo"] <= 0.5), diff_ok=""))
    cols = ["id", "labels", "perm_rep", "contrast", "rule", "role", "estimate", "ci_lo", "ci_hi", "n_pairs", "n_cells",
            "n_tasks", "level_ok", "diff_ok", "control_pass", "n_reps", "n_reps_violating", "control_unstable",
            "reading_zh", "reading_en", "note"]
    rep_df = pd.DataFrame(reps, columns=["kind", "perm_rep", "id", "arm_id", "contrast", "rule", "estimate", "ci_lo",
                                         "ci_hi", "level_ok", "diff_ok"])
    return pd.DataFrame(rows)[cols], controls, rep_df


# ----------------------------------------------------------------------------------------------------------------
# reference rows
def gf25_reference(T: Truth, PR: Pairs) -> dict:
    """gf25_v1 true-label GF4, GF6, GF7 recomputed from its fit files with the selection of
    complementarity/results/gated_fusion/selected.csv; compared with complementarity/results/gated_fusion/metrics.csv."""
    res_dir = repo_root() / "complementarity" / "results" / "gated_fusion"
    sel = pd.read_csv(res_dir / "selected.csv", dtype={"labels": str})
    sel = sel[sel.labels == "true"]
    off = pd.read_csv(res_dir / "metrics.csv", float_precision="round_trip", dtype={"labels": str})
    fdir = run_dir_of(REF_RUN) / "fits"
    out = {}
    worst = 0.0
    rows = {}
    for g in GROUPS:
        df = sel[sel.group == g]
        assert len(df) == len(FOLDS) * len(SEEDS), g
        sc = np.full((len(SEEDS), T.N), np.nan)
        for r in df.itertuples():
            with np.load(fdir / f"{r.id}.npz", allow_pickle=False) as z:
                pc = np.array(z["percall"])
                part = np.array(z["part"])
            te = np.flatnonzero(part == PART_TEST)
            assert np.all(T.d.fold[te] == r.fold)
            assert np.isnan(sc[SEEDS.index(r.seed), te]).all()
            sc[SEEDS.index(r.seed), te] = RT.running_max_at(pc[te], C)
        assert np.isfinite(sc).all(), g
        V = PR.values(sc)
        st = PR.stat(V.mean(0))
        ps = [float(x.mean()) for x in V]
        o = off[(off.labels == "true") & (off.source == "gf") & (off.group == g)].iloc[0]
        dd = max(abs(st["estimate"] - o.estimate), abs(st["ci_lo"] - o.ci_lo), abs(st["ci_hi"] - o.ci_hi),
                 *(abs(ps[k] - getattr(o, f"seed{k}")) for k in range(3)))
        worst = max(worst, dd)
        rows[g] = dict(estimate=st["estimate"], ci_lo=st["ci_lo"], ci_hi=st["ci_hi"], max_abs_diff=dd)
        out[g] = dict(V=V, stat=st, seeds=ps, sel={(int(r.fold), int(r.seed)): r.cfg for r in df.itertuples()})
    return dict(groups=out, check=dict(rows=rows, max_abs_diff=worst, tol=REF_TOL, passed=bool(worst <= REF_TOL),
                                       source="complementarity/results/gated_fusion/metrics.csv"))


def phase1_reference(T: Truth, PR: Pairs) -> dict:
    from comp import v3
    ep = v3.episodes()
    assert np.array_equal(ep.key.to_numpy().astype(str), T.d.keys.astype(str)), "phase-1 episode order differs"
    off = pd.read_csv(repo_root() / "complementarity" / "results" / "gated_fusion" / "metrics.csv",
                      float_precision="round_trip", dtype={"labels": str})
    out, rows, worst = {}, {}, 0.0
    for g in PHASE1:
        sc = v3.oof(g, C)
        assert sc.shape == (len(SEEDS), T.N) and np.isfinite(sc).all(), g
        V = PR.values(sc)
        st = PR.stat(V.mean(0))
        ps = [float(x.mean()) for x in V]
        o = off[(off.labels == "true") & (off.source == "phase1") & (off.group == g)].iloc[0]
        dd = max(abs(st["estimate"] - o.estimate), abs(st["ci_lo"] - o.ci_lo), abs(st["ci_hi"] - o.ci_hi),
                 *(abs(ps[k] - getattr(o, f"seed{k}")) for k in range(3)))
        worst = max(worst, dd)
        rows[g] = dict(estimate=st["estimate"], ci_lo=st["ci_lo"], ci_hi=st["ci_hi"], max_abs_diff=dd)
        out[g] = dict(V=V, stat=st, seeds=ps)
    return dict(groups=out, check=dict(rows=rows, max_abs_diff=worst, tol=REF_TOL, passed=bool(worst <= REF_TOL),
                                       source="complementarity/results/gated_fusion/metrics.csv (phase1 rows)"))


def regression_check(reg: dict, recs: dict, sel: pd.DataFrame, ref_sel: dict) -> dict:
    """Plan section 4: the A10 candidate of experiment A (100 %, true labels) against gf25_v1 on the same GPU model:
    selection per (group, fold, seed) and the per-call scores of every grid cell (all 3,000 episodes)."""
    fdir = run_dir_of(REF_RUN) / "fits"
    per_cell, worst, n_ident, n_val_same = [], 0.0, 0, 0
    for i, x in sorted(reg.items()):
        m = recs[i]["meta"]
        oid = f"gf-true-{m['group']}-c{C}-f{m['fold']}-s{m['seed']}-{m['cfg']}"
        with np.load(fdir / f"{oid}.npz", allow_pickle=False) as z:
            y = np.array(z["percall"])
            om = json.loads(str(z["meta"]))
        same_nan = bool(np.array_equal(np.isnan(x), np.isnan(y)))
        dmax = float(np.nanmax(np.abs(x.astype(np.float64) - y.astype(np.float64)))) if same_nan else float("inf")
        ident = bool(same_nan and np.array_equal(x, y, equal_nan=True))
        rc = recs[i]["cand"]["A10"]
        vsame = bool(rc["val_bce"] == om["val_loss"] and rc["epoch"] == om["best_epoch"] + 1
                     and (rc["stop_epoch"] if rc["stopped"] else MAX_EPOCHS) == om["epochs_run"])
        n_ident += ident
        n_val_same += vsame
        worst = max(worst, dmax)
        per_cell.append(dict(id=i, ref_id=oid, identical=ident, max_abs_diff=dmax, val_same=vsame))
    s = sel[(sel.labels == "true") & (sel.fraction == 100) & (sel.rule == "A10")]
    n_sel_same = 0
    diffs = []
    for r in s.itertuples():
        o = ref_sel[r.group][(int(r.fold), int(r.seed))]
        if o == r.cfg:
            n_sel_same += 1
        else:
            diffs.append(f"{r.group} f{r.fold} s{r.seed}: {r.cfg} vs {o}")
    return dict(n_cells=len(per_cell), n_bit_identical=n_ident, max_abs_diff=worst,
                n_a10_val_epoch_stop_equal=n_val_same, n_selected=len(s), n_selection_equal=n_sel_same,
                selection_differences=diffs[:20],
                all_identical=bool(len(per_cell) == 180 and n_ident == 180 and n_sel_same == len(s) == 45),
                note=("if not identical, the paired comparisons of experiment A stay inside the new run "
                      "(plan section 4); the size of the difference is given above"),
                cells_not_identical=[c_ for c_ in per_cell if not c_["identical"]][:20])


# ----------------------------------------------------------------------------------------------------------------
# eval log and rerun guard
def log_line(odir: Path, mode: str, argv: list, outcome: str, reason: str | None = None) -> None:
    odir.mkdir(parents=True, exist_ok=True)
    parts = [taipei_now(), f"commit={git_head()}", f"mode={mode}", "args=" + sanitize(" ".join(argv)),
             "outcome=" + sanitize(outcome)]
    if reason:
        parts.append("reason=" + sanitize(reason))
    with open(odir / "eval_log.txt", "a") as fh:
        fh.write(" | ".join(parts) + "\n")


GATE_PASSED = "gate passed (per-call scores are read next)"


def evaluated_modes(odir: Path) -> list:
    p = odir / "eval_log.txt"
    if not p.exists():
        return []
    out = []
    for ln in p.read_text().splitlines():
        f = dict(x.split("=", 1) for x in ln.split(" | ")[1:] if "=" in x)
        oc = f.get("outcome", "")
        if oc.startswith("completed") or oc.startswith("gate passed"):
            out.append(f.get("mode"))
    return out


def move_previous(odir: Path) -> str | None:
    old = [n for n in OUTPUT_FILES if (odir / n).exists()]
    if not old:
        return None
    stamp = taipei_now().replace("-", "").replace(" ", "-").replace(":", "")
    sub = odir / f"superseded_{stamp}"
    k = 1
    while sub.exists():
        k += 1
        sub = odir / f"superseded_{stamp}_{k}"
    sub.mkdir()
    for n in old:
        shutil.move(str(odir / n), str(sub / n))
    return sub.name


# ----------------------------------------------------------------------------------------------------------------
# the evaluation
def evaluate(run: str, mode: str, argv: list, rerun_reason: str | None = None, rdir: Path | None = None,
             odir: Path | None = None, require_selftest: bool = True, T: Truth | None = None,
             check_val_auroc: bool = True) -> dict:
    """mode 'formal' or 'incomplete'. Every invocation writes one line to eval_log.txt."""
    t0 = time.time()
    rdir = Path(rdir) if rdir else run_dir_of(run)
    odir = Path(odir) if odir else out_dir_of(run)
    odir.mkdir(parents=True, exist_ok=True)
    try:
        if run == SELFTEST_RUN and require_selftest:
            raise Refused("the self-test run is evaluated only inside --selftest")
        done = evaluated_modes(odir)
        # single evaluation (plan sections 0.4 and 6.7): once any evaluation (formal or incomplete) has passed the
        # gate, test scores have been read, so every further evaluation of either mode needs --rerun-reason
        if done and not rerun_reason:
            raise Refused(f"an evaluation of this run already passed the gate (mode {done[-1]}; completed or failed "
                          "later); give --rerun-reason to evaluate again")
        if mode == "incomplete":
            if "formal" in done:
                raise Refused("a formal evaluation of this run exists; --allow-incomplete is not used after it")
            if all((rdir / "fits" / f"{i}.npz").exists() for b in REQUIRED_BATCHES for i in expected_ids(b)):
                raise Refused("all fits of K1 and K2 exist: use --formal")
        if T is None:
            d = RD.load_dataset()
            assert d.N == N_EPISODES
            T = Truth(d)

        def report(stage, problems):
            (odir / "gate_report.json").write_text(json.dumps(dict(
                time=taipei_now(), run=run, mode=mode, stage=stage, passed=False,
                problems=[sanitize(p) for p in problems[:500]], n_problems=len(problems)), indent=1))

        try:
            G = gate(run, rdir, odir, T, mode, require_selftest)
        except GateFailed as e:
            report("completeness gate (no score read)", e.problems)
            raise
        log_line(odir, mode, argv, GATE_PASSED, rerun_reason)
        rmax, bad, sinfo, reg = read_scores(G["recs"], rdir, T, check_val_auroc)
        if bad:
            bb = {}
            for i in bad:
                bb.setdefault(batch_of_id(i), []).append(i)
            req = [b for b in bb if b in REQUIRED_BATCHES]
            if req:
                probs = [f"score structure: {i}: {q}" for i in bad for q in bad[i] if batch_of_id(i) in req]
                report("score structure (after the gate; no metric computed; earlier outputs not moved)", probs)
                raise GateFailed(probs)
            for b, ids in bb.items():
                G["info"]["included"].remove(b)
                G["info"]["excluded"][b] = [f"score structure: {i}: {bad[i][0]}" for i in ids[:20]]
                for i in list(G["recs"]):
                    if batch_of_id(i) == b:
                        G["recs"].pop(i)
                        rmax.pop(i, None)
        moved = move_previous(odir)
        if moved:
            log_line(odir, mode, argv, f"note: earlier outputs moved to {moved}", rerun_reason)
        res = _evaluate_after_gate(run, mode, G, rmax, sinfo, reg, T, odir)
        res["seconds"] = round(time.time() - t0, 1)
        log_line(odir, mode, argv, f"completed ({res['seconds']} s)", rerun_reason)
        return res
    except Refused as e:
        log_line(odir, mode, argv, f"refused: {e}", rerun_reason)
        raise
    except GateFailed as e:
        log_line(odir, mode, argv, f"gate failed: {e}", rerun_reason)
        raise
    except BaseException as e:     # noqa: BLE001
        log_line(odir, mode, argv, f"failed: {type(e).__name__}: {e}", rerun_reason)
        raise


def _evaluate_after_gate(run, mode, G, rmax, sinfo, reg, T: Truth, odir: Path) -> dict:
    recs = G["recs"]
    included = G["info"]["included"]
    with_k3, with_k4 = "K3" in included, "K4" in included
    assert set(rmax) == set(recs), "score arrays and records differ"
    sel = select_all(recs)
    if mode == "formal":
        for b in ("K1", "K2"):
            assert b in included
    S, cov, no_sel = oof_scores(sel, rmax, recs, T)
    PR = Pairs(T.d)
    V = {k: PR.values(sc) for k, sc in S.items()}                    # (3, 815) per seed
    M = {k: v.mean(0) for k, v in V.items()}                          # seed mean per pair
    seeds = {k: [float(x.mean()) for x in v] for k, v in V.items()}

    # pooled subsets (K3): per pair mean over subsets 1-3 of the seed-mean pair values
    if with_k3:
        for g in BGROUPS:
            for p in (25, 50, 75):
                for rule in RULES:
                    ks = [arm_id("true", g, p, u, rule) for u in (1, 2, 3)]
                    if all(k in M for k in ks):
                        pid = arm_id("true", g, p, "pool", rule)
                        V[pid] = np.mean([V[k] for k in ks], axis=0)
                        M[pid] = np.mean([M[k] for k in ks], axis=0)
                        seeds[pid] = [float(x.mean()) for x in V[pid]]
    # references
    R25 = gf25_reference(T, PR)
    RP1 = phase1_reference(T, PR)
    for g in GROUPS:
        V[REF_ARM[g]] = R25["groups"][g]["V"]
        M[REF_ARM[g]] = V[REF_ARM[g]].mean(0)
        seeds[REF_ARM[g]] = R25["groups"][g]["seeds"]
    for g in PHASE1:
        V[P1_ARM[g]] = RP1["groups"][g]["V"]
        M[P1_ARM[g]] = V[P1_ARM[g]].mean(0)
        seeds[P1_ARM[g]] = RP1["groups"][g]["seeds"]
    stats = {k: PR.stat(M[k]) for k in M}

    # metrics.csv
    mrows = []
    for k in M:
        if k.startswith("ref-"):
            continue
        lab, g, pp, us, rule = k.split("-")
        pct = int(pp[1:])
        u = us[1:] if us != "pool" else "pool"
        if u != "pool":
            u = int(u)
        b = "K1+K3" if u == "pool" else CELL_BATCH[(lab, g, pct, u)]
        role = "pooled" if u == "pool" else ("estimate" if lab == "true" else "control")
        mrows.append(dict(arm_id=k, labels=lab, perm_rep="" if lab == "true" else int(lab[4:]), group=g, fraction=pct,
                          subset=u, subset_seed=("" if u == "pool" else 0 if u == 0 else SUBSET_SEEDS[u - 1]),
                          rule=rule, **stats[k], **PR.base, seed0=seeds[k][0], seed1=seeds[k][1], seed2=seeds[k][2],
                          sd_seeds=float(np.std(seeds[k], ddof=1)), batch=b, role=role))
    for g in GROUPS:
        k = REF_ARM[g]
        mrows.append(dict(arm_id=k, labels="true", perm_rep="", group=g, fraction=100, subset=0, subset_seed=0,
                          rule="patience10", **stats[k], **PR.base, seed0=seeds[k][0], seed1=seeds[k][1],
                          seed2=seeds[k][2], sd_seeds=float(np.std(seeds[k], ddof=1)), batch=REF_RUN, role="reference"))
    for g in PHASE1:
        k = P1_ARM[g]
        mrows.append(dict(arm_id=k, labels="true", perm_rep="", group=g, fraction=100, subset=0, subset_seed=0,
                          rule="phase1", **stats[k], **PR.base, seed0=seeds[k][0], seed1=seeds[k][1],
                          seed2=seeds[k][2], sd_seeds=float(np.std(seeds[k], ddof=1)), batch="phase1",
                          role="reference"))
    order = {"estimate": 0, "pooled": 1, "control": 2, "reference": 3}
    metrics = pd.DataFrame(mrows)
    metrics["_o"] = metrics.role.map(order)
    metrics = metrics.sort_values(["_o", "labels", "group", "fraction", "rule"], kind="stable").drop(columns="_o")
    metrics = metrics.reset_index(drop=True)
    con, controls, reps = build_contrasts(M, stats, PR, with_k3, with_k4)
    ref_sel = {g: R25["groups"][g]["sel"] for g in GROUPS}
    regc = regression_check(reg, recs, sel, ref_sel) if all(
        a("true", g, 100, "A10") in S for g in GROUPS) else dict(note="true labels at 100 % not complete")

    # ---------------------------------------------------------------- files
    FF = "%.17g"
    gz = dict(method="gzip", mtime=0)
    selmap = {}
    for r in sel.itertuples():
        if r.id:
            selmap.setdefault(r.id, set()).add(r.rule)
    frows, hrows, urows = [], [], []
    for b in BATCH_NAMES:
        if b not in included:
            continue
        for i in expected_ids(b):
            if i not in recs:
                continue
            r = recs[i]
            m, rc = r["meta"], r["cand"]
            frows.append(dict(id=i, batch=b, labels=m["labels"], perm_rep="" if m["perm_rep"] is None else m["perm_rep"],
                              group=m["group"], fraction=m["fraction"], subset=m["subset"], fold=m["fold"],
                              seed=m["seed"], cfg=m["cfg"], lr=m["lr"], wd=m["wd"], gpu_name=m["gpu_name"],
                              a10_epoch=rc["A10"]["epoch"], a10_val_bce=rc["A10"]["val_bce"],
                              a10_val_auroc=rc["A10"]["val_auroc"], a10_stopped=rc["A10"]["stopped"],
                              a10_stop_epoch=rc["A10"]["stop_epoch"], a100_epoch=rc["A100"]["epoch"],
                              a100_val_bce=rc["A100"]["val_bce"], a100_val_auroc=rc["A100"]["val_auroc"],
                              arank_epoch=rc["ARANK"]["epoch"], arank_val_bce=rc["ARANK"]["val_bce"],
                              arank_val_auroc=rc["ARANK"]["val_auroc"], u700_updates=rc["U700"]["updates"],
                              u700_epoch=rc["U700"]["epoch"], u700_val_bce=rc["U700"]["val_bce"],
                              overfit_sign=rc["overfit_sign"], n_val_pairs=m["n_val_pairs"], n_train=m["n_train"],
                              train_time_s=m["train_time_s"], status=m["status"], y_fit_sha=m["y_fit_sha"],
                              finished_at=m["finished_at"],
                              **{f"selected_{x}": int(x in selmap.get(i, ())) for x in RULES}))
            h = r["hist"]
            hrows.append(pd.DataFrame(dict(id=i, epoch=h[:, 0].astype(int), train_bce=h[:, 1], val_bce=h[:, 2],
                                           val_auroc=h[:, 3], n_val_pairs=h[:, 4].astype(int),
                                           cum_updates=h[:, 6].astype(int))))
            u_ = r["ucheck"]
            urows.append(pd.DataFrame(dict(id=i, cum_updates=u_[:, 0].astype(int), val_bce=u_[:, 1],
                                           epoch=u_[:, 2].astype(int))))
    fits = pd.DataFrame(frows)
    fits.to_csv(odir / "fits.csv", index=False, float_format=FF)
    sel.to_csv(odir / "selected.csv", index=False, float_format=FF)
    pd.concat(hrows, ignore_index=True).to_csv(odir / "history.csv.gz", index=False, float_format=FF, compression=gz)
    pd.concat(urows, ignore_index=True).to_csv(odir / "ucheck.csv.gz", index=False, float_format=FF, compression=gz)
    o_main, o_rep = [], []
    for k, sc in S.items():
        lab, g, pp, us, rule = k.split("-")
        for si, s in enumerate(SEEDS):
            df = pd.DataFrame(dict(labels=lab, group=g, fraction=int(pp[1:]), subset=int(us[1:]), rule=rule, seed=s,
                                   row=np.arange(T.N), score=sc[si]))
            (o_main if lab in ("true", "perm0") else o_rep).append(df)
    for name, parts in (("oof_scores.csv.gz", o_main), ("oof_scores_perm_reps.csv.gz", o_rep)):
        if parts:
            oof = pd.concat(parts, ignore_index=True)
            oof.to_csv(odir / name, index=False, float_format=FF, compression=gz)
            o2 = pd.read_csv(odir / name, float_precision="round_trip", dtype={"labels": str})
            assert np.array_equal(o2.score.to_numpy(), oof.score.to_numpy()), f"{name} round trip"
    bcols = {k: M[k] for k in M if k.startswith(("true-", "perm0-", "ref-"))}
    bp = pd.DataFrame(dict(pair_id=[CP.pair_id(f, s) for f, s in zip(PR.P.f_key, PR.P.s_key)], scene=PR.P.gi,
                           task=PR.P.task, f_row=PR.f_rows, s_row=PR.s_rows, **bcols))
    bp.to_csv(odir / "by_pair.csv.gz", index=False, float_format=FF, compression=gz)
    metrics.to_csv(odir / "metrics.csv", index=False, float_format=FF)
    con.to_csv(odir / "contrasts.csv", index=False, float_format=FF)
    if with_k4:
        reps.to_csv(odir / "perm_replicates.csv", index=False, float_format=FF)
    metrics[["arm_id", "labels", "group", "fraction", "subset", "rule", "seed0", "seed1", "seed2", "sd_seeds"]].to_csv(
        odir / "per_seed.csv", index=False, float_format=FF)
    tsum = training_summary(fits)
    tsum.to_csv(odir / "training_summary.csv", index=False, float_format=FF)

    # checks.json
    info = G["info"]
    counts = {b: int((fits.batch == b).sum()) for b in BATCH_NAMES}
    checks = dict(
        status=STATUS, mode=mode, run=run,
        completeness_gate=dict(passed=True, **{k: v for k, v in info.items()
                                               if k not in ("problems", "precheck.json", "unit_tests.json")}),
        precheck=info.get("precheck.json"), unit_tests=info.get("unit_tests.json"),
        batches=dict(included=included, excluded=info["excluded"], fits_per_batch=counts,
                     expected_per_batch={b: len(expected_ids(b)) for b in BATCH_NAMES}),
        score_structure=dict(passed=True, **sinfo),
        pairs=PR.check,
        split_subset_labels=dict(parts_equal_recomputed=True, subset_sha_equal=True, y_fit_sha_recomputed=True,
                                 n_val_pairs_recomputed=True, labels=info["labels"],
                                 n_train_val_test={f: [len(T.splits[f].train), len(T.splits[f].val),
                                                       len(T.splits[f].test)] for f in FOLDS}),
        candidates=dict(recomputed_from_hist_ucheck=True, n_fits=len(recs),
                        rule="A10 strict new minimum + patience 10; A100 earliest min; ARANK max val_auroc, then lower "
                             "val_bce, then earlier epoch; U700 earliest min of 14 checks"),
        selection=dict(n_rows=len(sel), arms_without_full_selection=no_sel,
                       rule="A10 / A100 / U700: lowest candidate val_bce, ties smallest cfg name; ARANK: highest "
                            "val_auroc, then lower val_bce, then earlier epoch, then smallest cfg name"),
        oof_coverage=dict(n_arms=len(S), episodes_one_score_per_seed=sorted(set(cov.values()))),
        regression_vs_gf25_v1=regc,
        reference_gf25_v1=R25["check"], reference_phase1=RP1["check"],
        controls=controls,
        replicate_summary=({cid: dict(n_reps_violating=c_.get("n_reps_violating"),
                                      control_unstable=c_.get("control_unstable")) for cid, c_ in controls.items()}
                           if with_k4 else "K4 not included"),
        train_time_s_total=float(fits.train_time_s.sum()),
        uniformity=info["uniformity"],
        settings=dict(c=C, tol=TOL, n_boot=N_BOOT, boot_seed=BOOT_SEED, boot_scheme="init", level=0.95))
    (odir / "checks.json").write_text(json.dumps(checks, indent=1, default=_json_default))
    missing_counts = {b: info["files"]["batches"][b]["missing"] for b in BATCH_NAMES}
    (odir / "tables_zh.md").write_text(tables_zh(metrics, con, reps, tsum, mode, included, info["excluded"],
                                                 missing_counts, R25["check"]["passed"] and RP1["check"]["passed"]))
    scan = privacy_scan(odir)
    if not scan["passed"]:
        raise RuntimeError(f"privacy scan failed in {scan['files']}")
    R = G["plan"]
    files = {n: sha256(odir / n) for n in OUTPUT_FILES if (odir / n).exists() and n != "manifest.json"}
    for n in ("plan.json", "precheck.json", "unit_tests.json", "splits.csv", "timing.json"):
        if (odir / n).exists():
            files[n] = sha256(odir / n)
    man = dict(item="Training-length and data-amount supplement of RQ4: GF4, GF6, GF7 (c = 25)", status=STATUS,
               spec="docs/plan/PLAN_GF_LEARNING.md sections 2-7", run=run, mode=mode,
               fit_code_commits=info["uniformity"]["commits"],
               code_sha=sorted({m["meta"]["code_sha"] for m in recs.values()}),
               runner_sha=sorted({m["meta"]["runner_sha"] for m in recs.values()}),
               evaluation_commit=git_head(), evaluation_code_sha256=sha256(Path(__file__)),
               evaluation_code_clean=git_file_clean("complementarity/scripts/gf_learning_eval.py"),
               dataset_sha256=R["settings"]["dataset_sha256"], vis_sha256=R["settings"]["vis_sha256"],
               keys_sha=R["settings"]["keys_sha"], settings=R["settings"], config_sha=R["config_sha"],
               batches=dict(included=included, excluded=sorted(info["excluded"])), counts=dict(
                   fits=len(fits), fits_per_batch=counts, selections=len(sel), arms=len(S), pairs=len(PR.P),
                   scenes=PR.P.n_cells, tasks=PR.P.n_tasks),
               gpu_model=sorted(set(fits.gpu_name)), train_time_s_total=float(fits.train_time_s.sum()),
               reference_rows=dict(gf25_v1=REF_ARM, phase1=P1_ARM), privacy_scan=scan["passed"], files=files,
               evaluated_at=taipei_now())
    (odir / "manifest.json").write_text(json.dumps(man, indent=1, default=_json_default))
    scan2 = privacy_scan(odir)
    if not scan2["passed"]:
        raise RuntimeError(f"privacy scan failed in {scan2['files']}")
    return dict(metrics=metrics, contrasts=con, controls=controls, reps=reps, selected=sel, S=S, M=M, stats=stats,
                n_fits=len(fits), included=included, regression=regc)


def training_summary(fits: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (lab, g, p, u), df in fits.groupby(["labels", "group", "fraction", "subset"], sort=False):
        r = dict(labels=lab, group=g, fraction=p, subset=u, n_fits=len(df), n_a10_stopped=int(df.a10_stopped.sum()),
                 share_a10_stopped=float(df.a10_stopped.mean()),
                 n_arank_missing=int(df.arank_epoch.isna().sum()),
                 share_overfit_sign=float(df.overfit_sign.mean()))
        for col, nm in (("a10_stop_epoch", "a10_stop_epoch"), ("a10_epoch", "a10_epoch"), ("a100_epoch", "a100_epoch"),
                        ("arank_epoch", "arank_epoch"), ("u700_updates", "u700_updates")):
            q1, md, q3 = qstats(df[col].tolist())
            r.update({f"{nm}_q1": q1, f"{nm}_median": md, f"{nm}_q3": q3})
        rows.append(r)
    return pd.DataFrame(rows)


def privacy_scan(odir: Path) -> dict:
    needles = [v for v in (os.environ.get(k) for k in ("COMP_WORK", "COMP_REPO", "ACTPROBE_AUDIT_ROOT", "HOME"))
               if v and len(v) > 1]
    words = private_words()
    hits = []
    for n in OUTPUT_FILES + ("eval_log.txt",):
        p = odir / n
        if not p.exists():
            continue
        raw = p.read_bytes()
        if n.endswith(".gz"):
            raw = gzip.decompress(raw)
        t = raw.decode("utf-8", "replace")
        if any(x in t for x in needles) or "/home/" in t or any(re.search(rf"\b{re.escape(w)}\b", t) for w in words):
            hits.append(n)
    return dict(passed=not hits, files=hits)


# ----------------------------------------------------------------------------------------------------------------
# tables_zh.md
def tables_zh(metrics, con, reps, tsum, mode, included, excluded, missing, refs_ok) -> str:
    L = []
    if mode != "formal":
        L.append(f"**未完成：K1 缺 {missing['K1']} 次訓練、K2 缺 {missing['K2']} 次、K3 缺 {missing['K3']} 次、"
                 f"K4 缺 {missing['K4']} 次（--allow-incomplete）。置換第 0 組不完整的判讀比較記為暫不判定"
                 "（control not complete）；缺資料的組別標為未完成。**")
        L.append("")
    L += ["# 訓練輪次與資料量的補充實驗：結果表（自動產生）", "",
          "RQ4 的探索性追加訓練診斷（`docs/plan/PLAN_GF_LEARNING.md`），在先前所有結果都已看過之後才提出，"
          "沿用同一批 rollout 與 test 場景。截點 c = 25；815 對、151 個場景、10 個任務。"
          "AUROC 與差值都 ×100，保留一位小數，各自由未四捨五入的值四捨五入一次；方括號是 95% percentile 區間"
          "（任務內以場景為單位重抽 2,000 次，所有比較共用同一組權重）。三個訓練 seed 先逐對平均，再對配對平均。", "",
          f"納入的批次：{'、'.join(included)}。"
          + ("未納入：" + "；".join(f"{b}（{v[0] if v else ''}）" for b, v in excluded.items()) + "。" if excluded
             else "四個批次都納入。"), ""]
    mm = {r.arm_id: r for r in metrics.itertuples()}

    def cell(k):
        r = mm.get(k)
        if r is None:
            return "未完成"
        if not math.isfinite(fnum(r.estimate)):
            return "缺資料"
        return f"{pts(r.estimate)} {ci_txt(r.ci_lo, r.ci_hi)}"

    L += ["## 表 1　實驗 A：100% 訓練資料、真實標籤，各選模規則的同場景 AUROC（×100）", "",
          "| 組別 | A10 | A100 | A-rank | U700 |", "|---|---|---|---|---|"]
    for g in GROUPS:
        L.append(f"| {g} | " + " | ".join(cell(a("true", g, 100, r)) for r in RULES) + " |")
    L += ["", "參考列（僅描述）：", "",
          "| 參考 | 同場景 AUROC（×100） |", "|---|---|"]
    for g in GROUPS:
        L.append(f"| gf25_v1 {g}（patience 10，原結果） | {cell(REF_ARM[g])} |")
    for g in PHASE1:
        L.append(f"| 第一階段 {g} | {cell(P1_ARM[g])} |")
    if not refs_ok:
        L += ["", "參考列的重算與既有結果表不一致（見 checks.json）。"]
    L += ["", "## 表 2　預定的判讀比較（差值，點）", "",
          "| 代號 | 比較 | 規則 | 地位 | 差值 [95% 區間] | 水準條件 | 差值條件 | 負對照 | 五組置換中不符合的組數 | 判讀 |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    role_zh = {"main": "主要讀法", "judged": "判讀", "descriptive": "僅描述", "control": "對照"}

    def yn(v):
        if v is True or v == "True":
            return "成立"
        if v is False or v == "False":
            return "未成立"
        return ""

    def val(r):
        return f"{pts(r.estimate)} {ci_txt(r.ci_lo, r.ci_hi)}" if math.isfinite(fnum(r.estimate)) else "缺資料"

    for r in con[con.role.isin(["main", "judged"])].itertuples():
        cp = "未完成" if "control not complete" in str(r.note) else yn(r.control_pass)
        nrv = "" if r.n_reps in ("", None) or (isinstance(r.n_reps, float) and math.isnan(r.n_reps)) else \
            f"{int(r.n_reps_violating)} / 5" + ("（對照不穩定）" if str(r.control_unstable) == "True" else "")
        L.append(f"| {r.id} | {r.contrast.replace(' - ', ' − ')} | {r.rule} | {role_zh[r.role]} | {val(r)} | "
                 f"{yn(r.level_ok)} | {yn(r.diff_ok)} | {cp} | {nrv} | {r.reading_zh} |")
    L += ["", "置換第 0 組之下的同一批比較（對照）：", "", "| 代號 | 差值 [95% 區間] |", "|---|---|"]
    for r in con[con.role == "control"].itertuples():
        L.append(f"| {r.id} | {val(r)} |")
    # tables 3 and 4 show true-label rows only: the permutation-0 control rows share the ids of the judged rows, so the
    # lookup is restricted to labels == "true" (where every id is unique)
    con_true = con[con.labels == "true"]
    assert not con_true.id.duplicated().any(), "duplicate true-label contrast ids"
    L += ["", "## 表 3　實驗 B：訓練資料量（子集 1；100% 為實驗 A 的同一批訓練）", ""]
    for rule, pre in (("A100", "B"), ("A10", "B10"), ("U700", "BU"), ("ARANK", "BRK")):
        L += [f"規則 {rule}：", "", "| 比例 | 訓練場景數 | GF4 | GF7 | GF7 − GF4 |", "|---|---|---|---|---|"]
        cm = {r.id: r for r in con_true.itertuples()}
        for p in FRACTIONS:
            dd = cm.get(f"{pre}-D{p}")
            L.append(f"| {p}% | {SCENES_PER_TASK[p] * 10} | {cell(a('true', 'GF4', p, rule))} | "
                     f"{cell(a('true', 'GF7', p, rule))} | {val(dd) if dd is not None else '未完成'} |")
        dd = cm.get(f"{pre}-DD")
        L += ["", f"{pre}-DD（100% 的差值 − 25% 的差值）：{val(dd) if dd is not None else '未完成'}", ""]
    if "K3" in included:
        cm = {r.id: r for r in con_true.itertuples()}
        L += ["## 表 4　另外兩組子集與三組平均（規則 A100，僅描述）", "",
              "| 比例 | 子集 | GF4 | GF7 | GF7 − GF4 |", "|---|---|---|---|---|"]
        for p in (25, 50, 75):
            for u in (1, 2, 3, "pool"):
                cid = f"B-D{p}" + ("" if u == 1 else f"-u{u}" if u != "pool" else "-pool")
                dd = cm.get(cid)
                nm = "三組平均" if u == "pool" else str(u)
                L.append(f"| {p}% | {nm} | {cell(arm_id('true', 'GF4', p, u, 'A100'))} | "
                         f"{cell(arm_id('true', 'GF7', p, u, 'A100'))} | {val(dd) if dd is not None else '未完成'} |")
        for u in (2, 3, "pool"):
            dd = cm.get(f"B-DD-{'pool' if u == 'pool' else f'u{u}'}")
            L.append(f"\nB-DD（子集 {u}）：{val(dd) if dd is not None else '未完成'}")
        L.append("")
    else:
        L += ["## 表 4　另外兩組子集", "", "K3 未納入（未完成或未通過檢查），本表從缺。", ""]
    if "K4" in included and len(reps):
        L += ["## 表 5　五組置換（僅描述；正式判定只用第 0 組）", "",
              "| 置換 | 代號 | 差值 [95% 區間] | 水準條件 | 差值條件 |", "|---|---|---|---|---|"]
        for r in reps[reps.kind == "contrast"].itertuples():
            L.append(f"| {r.perm_rep} | {r.id} | {pts(r.estimate)} {ci_txt(r.ci_lo, r.ci_hi)} | {yn(r.level_ok)} | "
                     f"{yn(r.diff_ok)} |")
        L += ["", "各置換模型組的水準：", "", "| 置換 | 模型組 | AUROC [95% 區間] |", "|---|---|---|"]
        for r in reps[reps.kind == "level"].itertuples():
            L.append(f"| {r.perm_rep} | {r.arm_id} | {pts(r.estimate)} {ci_txt(r.ci_lo, r.ci_hi)} |")
        L.append("")
    else:
        L += ["## 表 5　五組置換", "", "K4 未納入（未完成或未通過檢查），本表從缺。", ""]
    L += ["## 表 6　訓練紀錄摘要（每列 60 次訓練；輪次從 1 起算；中位數 [四分位距]）", "",
          "| 標籤 | 組別 | 比例 | 子集 | A10 觸發停止的比例 | A10 停止輪次 | A10 輪次 | A100 輪次 | A-rank 輪次 | 有過度擬合跡象的比例 |",
          "|---|---|---|---|---|---|---|---|---|---|"]

    def q(r, nm):
        v = [getattr(r, f"{nm}_{x}") for x in ("median", "q1", "q3")]
        if not all(math.isfinite(fnum(x)) for x in v):
            return "—"
        return f"{v[0]:g} [{v[1]:g}, {v[2]:g}]"

    for r in tsum.itertuples():
        L.append(f"| {r.labels} | {r.group} | {r.fraction}% | {r.subset} | {100 * r.share_a10_stopped:.0f}% | "
                 f"{q(r, 'a10_stop_epoch')} | {q(r, 'a10_epoch')} | {q(r, 'a100_epoch')} | {q(r, 'arank_epoch')} | "
                 f"{100 * r.share_overfit_sign:.0f}% |")
    L += ["", "過度擬合跡象的定義：第 100 輪的 validation BCE 高於該次訓練的最低值，且第 100 輪的 train BCE 低於最低值所在輪次的 "
          "train BCE（只報比例，屬描述）。", "",
          "## 表 7　其餘比較（僅描述）", "", "| 代號 | 比較 | 規則 | 差值 [95% 區間] | 備註 |", "|---|---|---|---|---|"]
    for r in con[con.role == "descriptive"].itertuples():
        L.append(f"| {r.id} | {r.contrast.replace(' - ', ' − ')} | {r.rule} | {val(r)} | {r.note} |")
    L += ["", "地位：A-DD 與 B-DD 是兩個實驗的主要讀法；A-D10、A-D100、A-OWN7、A-OWN4、B-D25、B-D100 是判讀比較"
          "（B-D100 與 A-D100 是同一個量）；其餘各項只描述。負對照用置換第 0 組判定：該比較用到的每個置換模型組，"
          "區間下界都不高於 50，且置換之下的同一個比較區間包含 0；任一條件未成立或置換訓練未完成時記「暫不判定」，"
          "數字照樣列出。「暫不判定」的量不配效果動詞。五組置換完成時，若兩組以上不符合某項比較的條件，該比較加註「對照不穩定」，"
          "判讀不因此改變。沒有多重比較校正；兩個實驗都是探索性的。", ""]
    return "\n".join(L)


# ----------------------------------------------------------------------------------------------------------------
# --tables-only: rewrite tables_zh.md from the small files of a completed formal evaluation (not an evaluation)
SUPERSEDED_TABLES = "superseded_tables"
TABLES_ONLY_CSV = ("metrics.csv", "contrasts.csv", "perm_replicates.csv", "training_summary.csv")
REP_COLS = ("kind", "perm_rep", "id", "arm_id", "contrast", "rule", "estimate", "ci_lo", "ci_hi", "level_ok", "diff_ok")


def last_evaluation(odir: Path) -> dict | None:
    """Fields of the last eval_log.txt line whose outcome is 'gate passed' or 'completed' (None without such a line)."""
    p = odir / "eval_log.txt"
    if not p.exists():
        return None
    last = None
    for ln in p.read_text().splitlines():
        f = dict(x.split("=", 1) for x in ln.split(" | ")[1:] if "=" in x)
        oc = f.get("outcome", "")
        if oc.startswith("completed") or oc.startswith("gate passed"):
            last = f
    return last


def tables_inputs(odir: Path) -> dict:
    """The arguments of tables_zh() rebuilt from files a completed evaluation wrote; no fit file and no score file.
    metrics.csv -> metrics (floats read round-trip; only arm_id, estimate, ci_lo, ci_hi are used); contrasts.csv and
    perm_replicates.csv -> con and reps with every cell kept as its csv text (True / False / blank are the strings
    that tables_zh() prints like the in-memory values; numbers go through fnum); training_summary.csv -> tsum (quantile
    and share columns as floats); checks.json -> mode, batches included / excluded, the missing counts of the
    completeness gate per batch, and refs_ok = both reference checks passed."""
    chk = json.loads((odir / "checks.json").read_text())
    metrics = pd.read_csv(odir / "metrics.csv", float_precision="round_trip", dtype={"labels": str, "arm_id": str})
    con = pd.read_csv(odir / "contrasts.csv", dtype=str, keep_default_na=False)
    rp = odir / "perm_replicates.csv"
    reps = pd.read_csv(rp, dtype=str, keep_default_na=False) if rp.exists() else pd.DataFrame(columns=list(REP_COLS))
    tsum = pd.read_csv(odir / "training_summary.csv", float_precision="round_trip",
                       dtype={"labels": str, "group": str})
    for c_ in tsum.columns:
        if c_.endswith(("_q1", "_median", "_q3")) or c_.startswith("share_"):
            tsum[c_] = tsum[c_].astype(float)
    b = chk["batches"]
    missing = {k: chk["completeness_gate"]["files"]["batches"][k]["missing"] for k in BATCH_NAMES}
    refs_ok = bool(chk["reference_gf25_v1"]["passed"] and chk["reference_phase1"]["passed"])
    return dict(metrics=metrics, con=con, reps=reps, tsum=tsum, mode=chk["mode"], included=b["included"],
                excluded=b["excluded"], missing=missing, refs_ok=refs_ok)


def delta_cells_check(text: str, con: pd.DataFrame) -> dict:
    """Every GF7 - GF4 cell and every difference-of-differences line of tables 3 and 4 of a tables_zh.md text against
    the once-rounded true-label row of contrasts.csv (same number format as the table)."""
    ct = {r.id: r for r in con[con.labels == "true"].itertuples()}

    def want(cid):
        r = ct.get(cid)
        if r is None:
            return "未完成"
        return f"{pts(r.estimate)} {ci_txt(r.ci_lo, r.ci_hi)}" if math.isfinite(fnum(r.estimate)) else "缺資料"

    pre_of = {"A100": "B", "A10": "B10", "U700": "BU", "ARANK": "BRK"}
    sec, pre, n_checked, bad = None, None, 0, []
    for n, ln in enumerate(text.splitlines(), 1):
        if ln.startswith("## "):
            sec = 3 if ln.startswith("## 表 3") else 4 if ln.startswith("## 表 4") else None
            continue
        cells = [x.strip() for x in ln.strip().strip("|").split("|")] if ln.startswith("|") else []
        cid = got = None
        if sec == 3:
            m = re.fullmatch(r"規則 (\S+)：", ln)
            if m:
                pre = pre_of[m[1]]
                continue
            m = re.fullmatch(r"(\S+)-DD（100% 的差值 − 25% 的差值）：(.*)", ln)
            if m:
                cid, got = (f"{m[1]}-DD" if m[1] == pre else f"?{m[1]}"), m[2]
            elif len(cells) == 5 and re.fullmatch(r"\d+%", cells[0]):
                cid, got = f"{pre}-D{cells[0][:-1]}", cells[4]
        elif sec == 4:
            m = re.fullmatch(r"B-DD（子集 (\S+)）：(.*)", ln)
            if m:
                cid, got = "B-DD-" + ("pool" if m[1] == "pool" else f"u{m[1]}"), m[2]
            elif len(cells) == 5 and re.fullmatch(r"\d+%", cells[0]):
                u = cells[1]
                cid, got = f"B-D{cells[0][:-1]}" + ("" if u == "1" else "-pool" if u == "三組平均" else f"-u{u}"), cells[4]
        if cid is None:
            continue
        n_checked += 1
        if got != want(cid):
            bad.append(dict(line=n, id=cid, table=got, true_label=want(cid)))
    return dict(n_checked=n_checked, mismatches=bad, passed=n_checked > 0 and not bad)


def _private_hits(text: str) -> bool:
    needles = [v for v in (os.environ.get(k) for k in ("COMP_WORK", "COMP_REPO", "ACTPROBE_AUDIT_ROOT", "HOME"))
               if v and len(v) > 1]
    return (any(x in text for x in needles) or "/home/" in text
            or any(re.search(rf"\b{re.escape(w)}\b", text) for w in private_words()))


def tables_only(run: str, argv: list, reason: str, odir: Path | None = None) -> dict:
    """Rewrite tables_zh.md with the current tables_zh() from the small files of a COMPLETED FORMAL evaluation. Not an
    evaluation: no fit file, no score file, no eval_log.txt line. The old tables_zh.md is moved unchanged into
    superseded_tables/ (refused when a copy is already there); tables_fix.json records the change. Every other file of
    the output directory keeps its bytes."""
    import difflib
    odir = Path(odir) if odir else out_dir_of(run)
    if not reason or not str(reason).strip():
        raise Refused("--tables-only needs --reason")
    last = last_evaluation(odir)
    if last is None or last.get("mode") != "formal" or not last.get("outcome", "").startswith("completed"):
        raise Refused("--tables-only needs a completed formal evaluation in the output directory (eval_log.txt: the "
                      "last evaluation line is not a completed formal one)")
    need = ("manifest.json", "checks.json", "metrics.csv", "contrasts.csv", "training_summary.csv", "tables_zh.md")
    miss = [n for n in need if not (odir / n).exists()]
    if miss:
        raise Refused(f"--tables-only: files of the evaluation missing: {miss}")
    sup = odir / SUPERSEDED_TABLES
    if (sup / "tables_zh.md").exists() or (odir / "tables_fix.json").exists():
        raise Refused(f"{SUPERSEDED_TABLES}/tables_zh.md or tables_fix.json exists already; an earlier superseded copy "
                      "is not overwritten")
    man = json.loads((odir / "manifest.json").read_text())
    old_text = (odir / "tables_zh.md").read_text()
    old_sha = hashlib.sha256((odir / "tables_zh.md").read_bytes()).hexdigest()
    if man.get("mode") != "formal" or man.get("files", {}).get("tables_zh.md") != old_sha:
        raise Refused("tables_zh.md is not the file the formal evaluation recorded in manifest.json")
    inp = tables_inputs(odir)
    if inp["mode"] != "formal":
        raise Refused("checks.json is not from a formal evaluation")
    new_text = tables_zh(**inp)
    if _private_hits(new_text) or _private_hits(str(reason)):
        raise RuntimeError("private identifier in the new tables_zh.md or in the reason")
    dc = delta_cells_check(new_text, inp["con"])
    if not dc["passed"]:
        raise RuntimeError(f"new tables_zh.md: a Delta cell differs from its true-label row: {dc['mismatches'][:3]}")
    ol, nl = old_text.splitlines(), new_text.splitlines()
    changes = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=ol, b=nl, autojunk=False).get_opcodes():
        if tag != "equal":
            changes.append(dict(op=tag, old_lines=[i1 + 1, i2], new_lines=[j1 + 1, j2], old=ol[i1:i2], new=nl[j1:j2]))
    inputs = {n: hashlib.sha256((odir / n).read_bytes()).hexdigest()
              for n in ("eval_log.txt", "manifest.json", "checks.json") + TABLES_ONLY_CSV if (odir / n).exists()}
    sup.mkdir(exist_ok=True)
    shutil.move(str(odir / "tables_zh.md"), str(sup / "tables_zh.md"))
    (odir / "tables_zh.md").write_text(new_text)
    new_sha = hashlib.sha256((odir / "tables_zh.md").read_bytes()).hexdigest()
    rec = dict(item="tables_zh.md rewritten from the files of the completed formal evaluation (--tables-only)",
               status=STATUS, run=run, mode="tables-only", time=taipei_now(), reason=sanitize(reason),
               args=sanitize(" ".join(argv)),
               note="not an evaluation: no fit file and no score file opened, no eval_log.txt line written; only "
                    "tables_zh.md was replaced (the old file is in superseded_tables/), every other file keeps its "
                    "bytes",
               old=dict(file=f"{SUPERSEDED_TABLES}/tables_zh.md", sha256=old_sha,
                        written_by=dict(script="complementarity/scripts/gf_learning_eval.py",
                                        sha256=man.get("evaluation_code_sha256"), commit=man.get("evaluation_commit"),
                                        at=man.get("evaluated_at"))),
               new=dict(file="tables_zh.md", sha256=new_sha,
                        written_by=dict(script="complementarity/scripts/gf_learning_eval.py",
                                        sha256=sha256(Path(__file__)), commit=git_head(),
                                        code_clean=git_file_clean("complementarity/scripts/gf_learning_eval.py"))),
               inputs_sha256=inputs, n_changed_lines=sum(max(c_["old_lines"][1] - c_["old_lines"][0] + 1,
                                                             c_["new_lines"][1] - c_["new_lines"][0] + 1)
                                                         for c_ in changes),
               changed_lines=changes, delta_cells_true_label=dc)
    (odir / "tables_fix.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False, default=_json_default))
    return rec


# ----------------------------------------------------------------------------------------------------------------
# self-test
def selftest() -> bool:
    t0 = time.time()
    tests = {}
    obase = out_dir_of(SELFTEST_RUN)
    try:
        _selftest_body(tests)
    except Exception as e:     # noqa: BLE001
        import traceback
        tb = traceback.format_exc().splitlines()[-6:]
        tests["uncaught_exception"] = dict(passed=False, error=sanitize(f"{type(e).__name__}: {e}")[:400],
                                           where=[sanitize(x)[:200] for x in tb])
        print(f"FAIL  uncaught_exception  {tests['uncaught_exception']}", flush=True)
    allp = bool(tests) and all(t["passed"] for t in tests.values())
    res = dict(all_passed=allp, n_tests=len(tests), tests=tests, gf_learning_eval_sha256=sha256(Path(__file__)),
               commit=git_head(), code_clean=git_file_clean("complementarity/scripts/gf_learning_eval.py"),
               seconds=round(time.time() - t0, 1), finished_at=taipei_now(),
               note="synthetic run with artificial per-call scores; no fit of gf_learning_v1 or gf_learning_smoke is "
                    "read; the gf25_v1 fit files (read only) supply the reference rows and the regression case")
    obase.mkdir(parents=True, exist_ok=True)
    (obase / "eval_selftest.json").write_text(json.dumps(res, indent=1, default=_json_default))
    print("ALL PASSED" if allp else "FAILED", f"{len(tests)} tests", res["seconds"], "s", flush=True)
    return allp


def rewrite_npz(path: Path, meta_changes: dict | None = None, arrays: dict | None = None, cand_changes=None) -> None:
    """Self-test helper: rewrite one synthetic fit file with changed meta keys and / or replaced arrays."""
    with np.load(path, allow_pickle=False) as z:
        arr = {k: np.array(z[k]) for k in z.files}
    m = json.loads(str(arr["meta"]))
    if meta_changes:
        m.update(meta_changes)
    if cand_changes:
        for k, v in cand_changes.items():
            m["cand"][k].update(v)
    arr["meta"] = np.array(json.dumps(m))
    for k, v in (arrays or {}).items():
        assert k in arr and arr[k].shape == v.shape and arr[k].dtype == v.dtype, k
        arr[k] = v
    tmp = path.with_name(path.name + ".tmp.npz")
    np.savez_compressed(tmp, **arr)
    os.replace(tmp, path)


def _hint(*xs) -> int:
    return int(hashlib.sha1(repr(xs).encode()).hexdigest()[:12], 16)


# planted score patterns of the selected (cell, candidate) per arm; everything else is random
#   H fail 0.80-0.85 / success 0.10-0.15 (AUROC 1)    L the reverse (AUROC 0)    T fail 0.5000005, success 0.5
#   (difference below 1e-6: AUROC 0.5)    S seed-mean case: fail (0.9, 0.1, 0.1), success (0.15, 0.2, 0.2) in seeds
#   0 / 1 / 2 -> seed mean of the pair values 1/3 (averaging the scores first would give 1)
PLANT = {
    a("true", "GF7", 100, "A100"): "H", a("true", "GF4", 100, "A100"): "T", a("true", "GF6", 100, "A100"): "S",
    a("true", "GF7", 25, "A100"): "L", a("true", "GF4", 25, "A100"): "T",
    arm_id("true", "GF7", 25, 2, "A100"): "H", arm_id("true", "GF7", 25, 3, "A100"): "T",
    arm_id("true", "GF4", 25, 2, "A100"): "T", arm_id("true", "GF4", 25, 3, "A100"): "T",
}
for _r in PERM_REPS:
    for _g in BGROUPS:
        for _p in (25, 100):
            for _rule in ("A10", "A100"):
                PLANT[a(f"perm{_r}", _g, _p, _rule)] = "T"
PLANT[a("perm0", "GF7", 25, "A100")] = "L"          # permutation 0: B-D25 difference condition fails
PLANT[a("perm1", "GF7", 100, "A100")] = "H"         # permutation 1: level condition fails for the A100 GF7 arm
PLANT[a("perm2", "GF4", 25, "A100")] = "H"          # permutation 2: level condition fails for the 25 % GF4 arm
EXPECT_READING = {"A-D10": "cannot be distinguished", "A-D100": "higher", "A-DD": "higher", "A-OWN7": "higher",
                  "A-OWN4": "lower", "B-D25": "not judged", "B-D100": "higher", "B-DD": "not judged"}
EXPECT_NREPS = {"A-D10": 0, "A-D100": 1, "A-DD": 1, "A-OWN7": 1, "A-OWN4": 0, "B-D25": 2, "B-D100": 1, "B-DD": 3}


def plant_target(pattern: str, fail: np.ndarray, s: int, key) -> np.ndarray:
    N = len(fail)
    u = np.random.default_rng([_hint("u", key) % (2 ** 32), s]).random(N) * 0.05
    if pattern == "H":
        return np.where(fail, 0.80 + u, 0.10 + u)
    if pattern == "L":
        return np.where(fail, 0.10 + u, 0.80 + u)
    if pattern == "T":
        return np.where(fail, 0.5000005, 0.5)
    if pattern == "S":
        return np.where(fail, (0.9, 0.1, 0.1)[s], (0.15, 0.2, 0.2)[s])
    return np.random.default_rng([_hint("R", key) % (2 ** 32), s]).random(N) * 0.98 + 0.01


def percall_from(target: np.ndarray, valid: np.ndarray, key: int) -> np.ndarray:
    """Per-call scores (N, 25) whose running max over calls 0..24 is exactly float32(target); compressible."""
    N = len(target)
    r = np.random.default_rng(key % (2 ** 32))
    t32 = target.astype(np.float32)
    x = np.repeat((t32 * np.float32(0.5))[:, None], C, axis=1)
    Lc = valid.sum(1)
    pos = (r.random(N) * Lc).astype(int)
    x[np.arange(N), pos] = t32
    x[~valid] = np.nan
    return x


def hist_from(spec: dict, n_val_pairs: int, upe: int, prefix=None) -> tuple:
    """Synthetic history (100, 8) and ucheck (14, 3) with PLANTED candidates (returned as the cand dict).
    spec: e10, v10, stop (bool), e100, v100, erk, a_rk, b_rk, rk_tie ('', 'bce', 'epoch'), tie10, tie100, ju, vu,
    tieu, overfit (bool). prefix: optional list of (train_bce, val_bce) for the first epochs (gf25_v1 history)."""
    n = MAX_EPOCHS
    vb = np.zeros(n)
    tr = np.linspace(0.7, 0.2, n)
    e10, e100 = spec["e10"], spec["e100"]                 # 1-based
    if prefix is not None:
        k = len(prefix)
        vb[:k] = [x[1] for x in prefix]
        tr[:k] = [x[0] for x in prefix]
        stop_ep = k if spec["stop"] else None
        nxt = k
        top = max(vb[:k].max(), spec["v10"]) + 0.05
    elif spec["stop"]:
        vb[:e10] = np.linspace(spec["v10"] + 0.3, spec["v10"], e10)
        vb[e10:e10 + PATIENCE_SIM] = spec["v10"] + 0.002 * np.arange(1, PATIENCE_SIM + 1)
        if spec["tie10"]:
            vb[e10 + 2] = spec["v10"]                      # equal to the best: no new minimum
        stop_ep = e10 + PATIENCE_SIM
        nxt = stop_ep
        top = spec["v10"] - 0.001
    else:
        vb[:e100] = np.linspace(0.9, spec["v100"], e100)
        stop_ep, nxt, top = None, e100, None
    if spec["stop"]:
        m_ = e100 - nxt
        assert m_ >= 1
        vb[nxt:e100] = np.linspace(top, spec["v100"], m_ + 1)[1:] if m_ > 1 else spec["v100"]
        vb[e100 - 1] = spec["v100"]
    vb[e100:] = spec["v100"] + 0.003 + 0.0005 * np.arange(1, n - e100 + 1)
    if spec["tie100"] and e100 + 4 <= n:
        vb[e100 + 3] = spec["v100"]                        # later epoch with the same minimum: earliest wins
    if spec["overfit"] is False:
        tr[e100:] = tr[e100 - 1] + 0.01                    # train BCE does not keep falling
    va = 0.4 + 0.25 * np.abs(np.sin(np.arange(n) * 0.7))   # <= 0.65 < every planted a_rk
    erk = spec["erk"]
    va[erk - 1] = spec["a_rk"]
    vb[erk - 1] = spec["b_rk"]
    if spec["rk_tie"] == "bce":                             # same AUROC, higher BCE at another epoch
        e2 = erk - 2
        va[e2 - 1] = spec["a_rk"]
        vb[e2 - 1] = spec["b_rk"] + 0.01
    elif spec["rk_tie"] == "epoch":                         # same AUROC and BCE at a later epoch
        e2 = erk + 2
        va[e2 - 1] = spec["a_rk"]
        vb[e2 - 1] = spec["b_rk"]
    if n_val_pairs == 0:
        va[:] = np.nan
    cum = upe * np.arange(1, n + 1)
    hist = np.stack([np.arange(1, n + 1), tr, vb, va, np.full(n, n_val_pairs), np.full(n, upe), cum,
                     np.full(n, 0.5)], 1).astype(np.float64)
    up = np.array(U_POINTS, float)
    uv = spec["vu"] + 0.004 + 0.001 * np.abs(np.arange(len(up)) - spec["ju"])
    uv[spec["ju"]] = spec["vu"]
    if spec["tieu"] and spec["ju"] + 3 < len(up):
        uv[spec["ju"] + 3] = spec["vu"]
    uck = np.stack([up, uv, np.ceil(up / upe)], 1).astype(np.float64)
    i100 = e100 - 1
    cand = {"A10": dict(epoch=e10, val_bce=float(vb[e10 - 1]), val_auroc=float(va[e10 - 1]), stopped=bool(spec["stop"]),
                        stop_epoch=stop_ep),
            "A100": dict(epoch=e100, val_bce=float(vb[i100]), val_auroc=float(va[i100])),
            "ARANK": (dict(epoch=erk, val_bce=float(vb[erk - 1]), val_auroc=float(va[erk - 1])) if n_val_pairs
                      else dict(epoch=None, val_bce=None, val_auroc=float("nan"))),
            "U700": dict(updates=int(up[spec["ju"]]), epoch=int(uck[spec["ju"], 2]), val_bce=float(uv[spec["ju"]]))}
    overfit = bool(vb[-1] > vb.min() and tr[-1] < tr[i100])
    return hist, uck, cand, overfit


def simple_cands(hist, uck) -> dict:
    """Builder-side simple check of the planted history (catches builder mistakes, not evaluator mistakes)."""
    vb, va = list(hist[:, 2]), list(hist[:, 3])
    best, be, wait, stop = 1e9, 0, 0, None
    for i, v in enumerate(vb):
        if v < best:
            best, be, wait = v, i, 0
        else:
            wait += 1
            if wait == PATIENCE_SIM:
                stop = i
                break
    order = sorted(range(len(vb)), key=lambda i: (vb[i], i))
    rk = sorted([i for i in range(len(va)) if va[i] == va[i]], key=lambda i: (-va[i], vb[i], i))
    uo = sorted(range(len(uck)), key=lambda j: (uck[j, 1], j))
    return dict(A10=be + 1, stop=None if stop is None else stop + 1, A100=order[0] + 1,
                ARANK=rk[0] + 1 if rk else None, U700=int(uck[uo[0], 0]))


def build_synthetic(base: Path, T: Truth, torch) -> dict:
    """The full batch plan (2,460 fit files) in the shared format with ARTIFICIAL per-call scores, histories and metas.
    True labels at 100 %: the first epochs of every grid cell are the gf25_v1 history of the same cell and the A10
    per-call scores are the gf25_v1 per-call scores (regression case); everything else is planted (see PLANT)."""
    assert_not_protected(base)
    assert base.name == SELFTEST_RUN
    d = T.d
    fdir = base / "fits"
    fdir.mkdir(parents=True)
    (base / "logs").mkdir()
    settings = expected_settings(d)
    pdoc = repo_root() / "docs" / "plan" / "PLAN_GF_LEARNING.md"
    plan = dict(run=SELFTEST_RUN, smoke=False, settings=settings, config_sha=config_sha(settings),
                batches={b: expected_ids(b) for b in BATCH_NAMES}, comparisons=list(JUDGED_IDS),
                eval_rules={"selftest": True}, plan_doc="docs/plan/PLAN_GF_LEARNING.md",
                plan_doc_sha256=sha256(pdoc) if pdoc.exists() else "", written_at="2026-12-22 00:00")
    (base / "plan.json").write_text(json.dumps(plan, indent=1))
    for b in BATCH_NAMES:
        (base / f"DONE_{b}").write_text("selftest\n")
    fail = d.fail.astype(bool)
    gf = run_dir_of(REF_RUN) / "fits"
    planted_sel, planted_cand, n_ties, n_rk_chain = {}, {}, dict(A10=0, A100=0, U700=0), dict(bce=0, epoch=0, name=0)
    n_nostop = 0
    oof_plant = {}
    for b in BATCH_NAMES:
        for (lab, g, pct, u) in BATCH_CELLS[b]:
            for f in FOLDS:
                S = T.subset(f, pct, u)
                upe = -(-len(S["rows"]) // BATCH)
                sp = T.splits[f]
                for s in SEEDS:
                    L = T.labels(lab, pct, u, f, s)
                    gk = (lab, g, pct, u, f, s)
                    h = _hint("group", gk)
                    rng = np.random.default_rng(h % (2 ** 32))
                    ref = lab == "true" and pct == 100
                    specs, prefix = {}, {}
                    for ci, cfg in enumerate(CFGS):
                        r_ = rng.random(6)
                        e10 = 3 + int(r_[0] * 10)
                        e100 = e10 + PATIENCE_SIM + 3 + int(r_[1] * 15)
                        sp_ = dict(e10=e10, v10=0.45 + 0.04 * r_[2], stop=True, e100=e100, v100=0.31 + 0.02 * r_[3],
                                   erk=85, a_rk=0.75 + 0.1 * r_[4], b_rk=0.5 + 0.1 * r_[5], rk_tie="", tie10=ci == 1,
                                   tie100=ci == 2, ju=int(r_[0] * 13), vu=0.37 + 0.02 * r_[1], tieu=ci == 3,
                                   overfit=(h + ci) % 5 != 0)
                        if ref:
                            gid = f"gf-true-{g}-c{C}-f{f}-s{s}-{cfg}"
                            with np.load(gf / f"{gid}.npz", allow_pickle=False) as z:
                                om = json.loads(str(z["meta"]))
                                prefix[cfg] = (om["history"], np.array(z["percall"]))
                            k = len(om["history"])
                            sp_.update(e10=om["best_epoch"] + 1, v10=float(om["val_loss"]), stop=k < MAX_EPOCHS,
                                       e100=k + 5 + int(r_[1] * 10), tie10=False)
                            assert sp_["e100"] + 4 < sp_["erk"] - 2, ("gf25_v1 history too long", gid, k)
                        elif ci == 0 and h % 11 == 0:
                            sp_.update(stop=False, e100=92, e10=92, erk=96, tie100=False)
                            sp_["v10"] = sp_["v100"]
                        specs[cfg] = sp_
                    # planted winners (with ties that must go to the smaller name)
                    for rule, key, val in (("A10", "v10", 0.40), ("A100", "v100", 0.30), ("U700", "vu", 0.36)):
                        if rule == "A10" and (ref or any(not specs[c_]["stop"] for c_ in CFGS)):
                            continue                                      # winner follows from the values
                        ch = CFGS[(h >> (3 * RULES.index(rule))) % 4]
                        specs[ch][key] = val
                        bigger = [c_ for c_ in CFGS if c_ > ch]
                        if bigger and (h >> 20) % 2 == 0:
                            specs[bigger[0]][key] = val
                            n_ties[rule] += 1
                    ch = CFGS[(h >> 12) % 4]
                    specs[ch]["a_rk"] = 0.9
                    specs[ch]["b_rk"] = 0.5
                    kind = (h >> 14) % 4
                    others = [c_ for c_ in CFGS if c_ != ch]
                    if kind == 1:                       # equal AUROC, higher BCE (the smaller name must not win)
                        o = min(others)
                        specs[o].update(a_rk=0.9, b_rk=0.55)
                        n_rk_chain["bce"] += 1
                    elif kind == 2:                     # equal AUROC and BCE, later epoch
                        o = min(others)
                        specs[o].update(a_rk=0.9, b_rk=0.5, erk=specs[ch]["erk"] + 1)
                        n_rk_chain["epoch"] += 1
                    elif kind == 3:                     # full tie: the smaller name wins
                        o = [c_ for c_ in others if c_ > ch]
                        if o:
                            specs[o[0]].update(a_rk=0.9, b_rk=0.5, erk=specs[ch]["erk"])
                            n_rk_chain["name"] += 1
                    specs[ch]["rk_tie"] = ("bce", "epoch", "", "")[(h >> 16) % 4]
                    cands, hists = {}, {}
                    for cfg in CFGS:
                        pre = prefix[cfg][0] if ref else None
                        if not specs[cfg]["stop"]:
                            specs[cfg]["rk_tie"] = "bce"
                        hist, uck, cand, ov = hist_from(specs[cfg], L["n_val_pairs"], upe, pre)
                        sc = simple_cands(hist, uck)
                        assert (sc["A10"], sc["A100"], sc["ARANK"], sc["U700"]) == (
                            cand["A10"]["epoch"], cand["A100"]["epoch"], cand["ARANK"]["epoch"],
                            cand["U700"]["updates"]), ("builder", gk, cfg, sc, specs[cfg])
                        assert sc["stop"] == cand["A10"]["stop_epoch"], ("builder stop", gk, cfg)
                        cands[cfg] = cand
                        hists[cfg] = (hist, uck, ov)
                    # planted selection: simple sort of the planted values
                    win = {}
                    for rule in ("A10", "A100", "U700"):
                        win[rule] = sorted(CFGS, key=lambda c_: (cands[c_][rule]["val_bce"], c_))[0]
                    win["ARANK"] = sorted(CFGS, key=lambda c_: (-cands[c_]["ARANK"]["val_auroc"],
                                                                cands[c_]["ARANK"]["val_bce"],
                                                                cands[c_]["ARANK"]["epoch"], c_))[0]
                    n_nostop += sum(not specs[c_]["stop"] for c_ in CFGS)
                    for rule in RULES:
                        planted_sel[gk + (rule,)] = win[rule]
                    for cfg in CFGS:
                        i = fit_id(lab, g, pct, u, f, s, cfg)
                        hist, uck, ov = hists[cfg]
                        cand = cands[cfg]
                        pc = np.empty((len(CANDS), T.N, C), np.float32)
                        for k, rule in enumerate(CANDS):
                            aid = arm_id(lab, g, pct, u, rule)
                            if ref and rule == "A10":
                                pc[k] = prefix[cfg][1]
                                continue
                            pat = PLANT.get(aid, "R") if win[rule] == cfg else "R"
                            key = (aid, f) if pat != "R" else (i, rule)
                            tgt = plant_target(pat, fail, s, key)
                            pc[k] = percall_from(tgt, T.valid, _hint("pc", i, rule))
                            if win[rule] == cfg:
                                oof_plant.setdefault(aid, np.full((len(SEEDS), T.N), np.nan))[s, sp.test] = \
                                    tgt.astype(np.float32).astype(np.float64)[sp.test]
                        sha = {r_: hashlib.sha1(f"{i}-{cand[r_]['epoch']}".encode()).hexdigest() for r_ in
                               ("A10", "A100", "ARANK")}
                        sha["U700"] = hashlib.sha1(f"{i}-u{cand['U700']['updates']}".encode()).hexdigest()
                        meta = dict(run=SELFTEST_RUN, id=i, labels=lab, perm_rep=None if lab == "true" else int(lab[4:]),
                                    group=g, c=C, fold=f, seed=s, cfg=cfg, lr=LRWD[cfg][0], wd=LRWD[cfg][1],
                                    fraction=pct, subset=u, subset_seed=0 if u == 0 else SUBSET_SEEDS[u - 1],
                                    n_train_scenes=len(S["cells"]), n_train=len(S["rows"]),
                                    n_train_unused=len(sp.train) - len(S["rows"]), n_val=len(sp.val),
                                    n_test=len(sp.test), max_epochs=MAX_EPOCHS, epochs_run=MAX_EPOCHS, cand=cand,
                                    cand_state_sha1=sha, n_val_pairs=L["n_val_pairs"], overfit_sign=ov,
                                    train_time_s=10.0 + CFGS.index(cfg), n_params=970753,
                                    seed_int=RT.seed_int(s, f, C), y_fit_sha=L["sha"], subset_sha=S["sha"],
                                    init_sha1="0" * 40, gpu_name="SYNTHETIC GPU", device="cuda",
                                    torch_version=torch.__version__, commit="selftest", code_sha="a" * 64,
                                    runner_sha="b" * 64, config_sha=plan["config_sha"], keys_sha=T.keys_sha,
                                    status="ok", finished_at="2026-12-22T00:00:00+08:00")
                        planted_cand[i] = cand
                        np.savez_compressed(fdir / f"{i}.npz", meta=np.array(json.dumps(meta)), percall=pc,
                                            part=S["part"].copy(), hist=hist, ucheck=uck, keys_sha=np.array(T.keys_sha))
                        torch.save(dict(states={}, cand_key={r_: "x" for r_ in CANDS}, dims={}, group=g, meta=meta),
                                   fdir / f"{i}.pt")
    oof_plant = {k: v for k, v in oof_plant.items() if k in PLANT}
    for k, v in oof_plant.items():
        assert np.isfinite(v).all(), k
    return dict(selected=planted_sel, cand=planted_cand, n_ties=n_ties, n_rk_chain=n_rk_chain, n_nostop=n_nostop,
                oof=oof_plant)


class Independent:
    """Second, simple implementation used by the self-test: own candidate loop, own selection (sorting), own
    per-episode OOF loop (test fold from the dataset), own pair comparison, own bootstrap statistic, own contrast and
    control definitions."""

    def __init__(self, base: Path, T: Truth, included: list):
        from comp import v3
        d = T.d
        self.metas, self.pcs = {}, {}
        for b in included:
            for i in expected_ids(b):
                with np.load(base / "fits" / f"{i}.npz", allow_pickle=False) as z:
                    m = json.loads(str(z["meta"]))
                    h, uc = np.array(z["hist"]), np.array(z["ucheck"])
                self.metas[i] = (m, simple_cands(h, uc), h, uc)
        self.selected = {}
        groups = {}
        for i, (m, sc, h, uc) in self.metas.items():
            groups.setdefault((m["labels"], m["group"], m["fraction"], m["subset"], m["fold"], m["seed"]), []).append(i)
        for k, ids in groups.items():
            assert len(ids) == 4
            for rule in ("A10", "A100", "U700"):
                def vb(i, rule=rule):
                    m, sc, h, uc = self.metas[i]
                    if rule == "U700":
                        return float(uc[[int(x) for x in uc[:, 0]].index(sc["U700"]), 1])
                    return float(h[sc[rule] - 1, 2])
                best = sorted(ids, key=lambda i: (vb(i), self.metas[i][0]["cfg"]))[0]
                self.selected[k + (rule,)] = self.metas[best][0]["cfg"]
            el = [i for i in ids if self.metas[i][1]["ARANK"] is not None]

            def rk(i):
                m, sc, h, uc = self.metas[i]
                e = sc["ARANK"]
                return (-h[e - 1, 3], h[e - 1, 2], e, m["cfg"])
            self.selected[k + ("ARANK",)] = self.metas[sorted(el, key=rk)[0]][0]["cfg"] if el else None
        cache = {}
        self.oof = {}
        arms = sorted({k[:4] + (k[6],) for k in self.selected})
        for (lab, g, pct, u, rule) in arms:
            sc = np.zeros((3, d.N))
            for s in SEEDS:
                for i in range(d.N):
                    f = int(d.fold[i])
                    cfg = self.selected[(lab, g, pct, u, f, s, rule)]
                    fid = fit_id(lab, g, pct, u, f, s, cfg)
                    if (fid, rule) not in cache:
                        with np.load(base / "fits" / f"{fid}.npz") as z:
                            cache[(fid, rule)] = np.array(z["percall"][CANDS.index(rule)], np.float64)
                    row = cache[(fid, rule)][i]
                    sc[s, i] = max(v for v in row[:C] if not math.isnan(v))
            self.oof[arm_id(lab, g, pct, u, rule)] = sc
        P = CP.build_pairs(C)
        kix = {str(k): i for i, k in enumerate(d.keys)}
        self.f = np.array([kix[k] for k in P.f_key])
        self.s = np.array([kix[k] for k in P.s_key])
        self.gi = np.asarray(P.gi)
        self.W = CP.boot_weights()["init"][:, self.gi]
        self.pv = {k: self.pair_vals(v) for k, v in self.oof.items()}
        if "K3" in included:
            for g in BGROUPS:
                for p in (25, 50, 75):
                    for rule in RULES:
                        self.pv[arm_id("true", g, p, "pool", rule)] = sum(
                            self.pv[arm_id("true", g, p, u, rule)] for u in (1, 2, 3)) / 3.0
        self.ref_oof = {}
        for g in PHASE1:
            self.pv[P1_ARM[g]] = self.pair_vals(v3.oof(g, C))
        sel = pd.read_csv(repo_root() / "complementarity" / "results" / "gated_fusion" / "selected.csv", dtype={"labels": str})
        for g in GROUPS:
            sc = np.zeros((3, d.N))
            for r in sel[(sel.labels == "true") & (sel.group == g)].itertuples():
                with np.load(run_dir_of(REF_RUN) / "fits" / f"{r.id}.npz") as z:
                    pc = np.array(z["percall"], np.float64)
                for i in np.flatnonzero(d.fold == r.fold):
                    sc[r.seed, i] = max(v for v in pc[i, :C] if not math.isnan(v))
            self.pv[REF_ARM[g]] = self.pair_vals(sc)
        self.m = {k: v.mean(0) for k, v in self.pv.items()}
        self.metrics = {k: dict(self.stat(v), **{f"seed{s}": self.pv[k][s].mean() for s in SEEDS})
                        for k, v in self.m.items()}

    def pair_vals(self, sc):
        out = np.zeros((3, len(self.f)))
        for s in range(3):
            for k in range(len(self.f)):
                x, y = sc[s, self.f[k]], sc[s, self.s[k]]
                out[s, k] = 0.5 if abs(x - y) <= 1e-6 else (1.0 if x > y else 0.0)
        return out

    def stat(self, v):
        bt = (self.W * v[None, :]).sum(1) / self.W.sum(1)
        lo, hi = np.percentile(bt, [2.5, 97.5])
        return dict(estimate=float(np.mean(v)), ci_lo=float(lo), ci_hi=float(hi))

    def judged(self, L):
        m = self.m
        g = lambda grp, p, r: m[a(L, grp, p, r)]          # noqa: E731
        d10 = g("GF7", 100, "A10") - g("GF4", 100, "A10")
        d100 = g("GF7", 100, "A100") - g("GF4", 100, "A100")
        d25 = g("GF7", 25, "A100") - g("GF4", 25, "A100")
        arms = {"A-D10": [("GF7", 100, "A10"), ("GF4", 100, "A10")],
                "A-D100": [("GF7", 100, "A100"), ("GF4", 100, "A100")],
                "A-DD": [("GF7", 100, "A100"), ("GF4", 100, "A100"), ("GF7", 100, "A10"), ("GF4", 100, "A10")],
                "A-OWN7": [("GF7", 100, "A100"), ("GF7", 100, "A10")],
                "A-OWN4": [("GF4", 100, "A100"), ("GF4", 100, "A10")],
                "B-D25": [("GF7", 25, "A100"), ("GF4", 25, "A100")],
                "B-D100": [("GF7", 100, "A100"), ("GF4", 100, "A100")],
                "B-DD": [("GF7", 100, "A100"), ("GF4", 100, "A100"), ("GF7", 25, "A100"), ("GF4", 25, "A100")]}
        vals = {"A-D10": d10, "A-D100": d100, "A-DD": d100 - d10,
                "A-OWN7": g("GF7", 100, "A100") - g("GF7", 100, "A10"),
                "A-OWN4": g("GF4", 100, "A100") - g("GF4", 100, "A10"), "B-D25": d25, "B-D100": d100,
                "B-DD": d100 - d25}
        return vals, {k: [a(L, *x) for x in v] for k, v in arms.items()}

    def contrasts(self, with_k4: bool):
        out = {}
        tv, _ = self.judged("true")
        pv, parms = self.judged("perm0")
        for cid in JUDGED_IDS:
            st = self.stat(tv[cid])
            ps = self.stat(pv[cid])
            lv = [self.metrics[k]["ci_lo"] for k in parms[cid]]
            st["reading"] = ind_judge(lv, ps["ci_lo"], ps["ci_hi"], st["ci_lo"], st["ci_hi"])
            if with_k4:
                nv = 0
                for r in PERM_REPS:
                    v2, a2 = self.judged(f"perm{r}")
                    s2 = self.stat(v2[cid])
                    ok = all(self.metrics[k]["ci_lo"] <= 0.5 for k in a2[cid]) and s2["ci_lo"] <= 0 <= s2["ci_hi"]
                    nv += not ok
                st["n_reps_violating"] = nv
            out[(cid, "true")] = st
            out[(cid, "perm0")] = dict(self.stat(pv[cid]), reading="control")
        return out


def ind_judge(perm_los, pdl, pdh, lo, hi) -> str:
    if any(x > 0.5 for x in perm_los) or pdl > 0 or pdh < 0:
        return "not judged"
    return "higher" if lo > 0 else ("lower" if hi < 0 else "cannot be distinguished")


def _selftest_body(tests: dict) -> None:
    import torch
    base = run_dir_of(SELFTEST_RUN)
    obase = out_dir_of(SELFTEST_RUN)
    assert_not_protected(base)
    assert_not_protected(obase)
    assert base.name == SELFTEST_RUN and obase.name == SELFTEST_RUN

    def rec(name, ok, **kw):
        tests[name] = dict(passed=bool(ok), **kw)
        print(f"{'PASS' if ok else 'FAIL'}  {name}  {json.dumps(kw, default=_json_default)[:300]}", flush=True)

    # 0. protected directories are refused
    ref = []
    for n in PROTECTED_RUNS:
        for p in (run_dir_of(n), run_dir_of(n) / "x", out_dir_of(n)):
            try:
                assert_not_protected(p)
                ref.append(False)
            except Refused:
                ref.append(True)
    rec("refuses_protected_dirs", all(ref), n=len(ref))
    rec("module_constants", not module_constants_check(), problems=module_constants_check())

    d = RD.load_dataset()
    T = Truth(d)

    # 1. subsets (plan section 3): nested, scenes per task, only train scenes, independent of the labels; second
    #    implementation with a plain loop
    bad = []
    for f in FOLDS:
        sp = T.splits[f]
        prev = None
        for p in (25, 50, 75):
            for u in (1, 2, 3):
                S = T.subset(f, p, u)
                tasks = [T.task_of_cell[int(c_)] for c_ in S["cells"]]
                if sorted(np.bincount(tasks, minlength=10).tolist()) != [SCENES_PER_TASK[p]] * 10:
                    bad.append(f"f{f} p{p} u{u}: scenes per task")
                if not np.isin(S["cells"], sp.train_cells).all():
                    bad.append(f"f{f} p{p} u{u}: non-train scene")
                if (S["part"][sp.val] != PART_VAL).any() or (S["part"][sp.test] != PART_TEST).any():
                    bad.append(f"f{f} p{p} u{u}: val / test parts")
                # second implementation
                cl = []
                for t in range(10):
                    tc = sorted(int(c_) for c_ in sp.train_cells if T.task_of_cell[int(c_)] == t)
                    perm = np.random.default_rng([SUBSET_SEEDS[u - 1], f, t]).permutation(len(tc))
                    cl += [tc[j] for j in perm[:SCENES_PER_TASK[p]]]
                if sorted(cl) != S["cells"].tolist():
                    bad.append(f"f{f} p{p} u{u}: second implementation")
            for u in (1, 2, 3):
                ch = [set(T.subset(f, p_, u)["cells"].tolist()) for p_ in (25, 50, 75)] + [
                    set(T.subset(f, 100, 0)["cells"].tolist())]
                if not (ch[0] <= ch[1] <= ch[2] <= ch[3]):
                    bad.append(f"f{f} u{u}: not nested")
        n100 = len(T.subset(f, 100, 0)["rows"])
        if n100 != len(sp.train):
            bad.append(f"f{f}: 100 % != train")
        prev = prev
    rows25 = [len(T.subset(f, 25, 1)["rows"]) for f in FOLDS]
    rec("unit_subsets", not bad, failed=bad[:5], rows_25pct=rows25,
        n_train_100=[len(T.splits[f].train) for f in FOLDS])

    # 2. labels: own implementation against v4_train.fit_labels_v4; unused / test NaN; reps differ; labels do not depend
    #    on the group (the function has no group argument) and are equal for the same key
    bad = []
    for f in (0, 3):
        sp = T.splits[f]
        for s in SEEDS:
            y0 = T.labels("perm0", 100, 0, f, s)["y"]
            yv = V4.fit_labels_v4(d, sp, "perm", s)
            if not np.array_equal(np.nan_to_num(y0, nan=-1), np.nan_to_num(yv, nan=-1)):
                bad.append(f"perm0 100 % f{f} s{s} != fit_labels_v4")
            if T.labels("perm0", 100, 0, f, s)["sha"] != V4.y_fit_sha(yv):
                bad.append("y_sha != v4_train.y_fit_sha")
            yt = T.labels("true", 100, 0, f, s)["y"]
            if not np.array_equal(np.nan_to_num(yt, nan=-1), np.nan_to_num(RD.fit_labels(d, sp), nan=-1)):
                bad.append("true 100 % != rq3_data.fit_labels")
            S = T.subset(f, 25, 1)
            sp2 = RD.Split(f, np.sort(S["rows"]), sp.val, sp.test, S["cells"], sp.val_cells, sp.test_cells)
            yv2 = V4.fit_labels_v4(d, sp2, "perm", s)
            yv2[np.setdiff1d(sp.train, S["rows"])] = np.nan
            y25 = T.labels("perm0", 25, 1, f, s)["y"]
            if not np.array_equal(np.nan_to_num(y25, nan=-1), np.nan_to_num(yv2, nan=-1)):
                bad.append(f"perm0 25 % f{f} s{s} != fit_labels_v4 on the subset split")
            unused = np.setdiff1d(sp.train, S["rows"])
            if not (np.isnan(y25[unused]).all() and np.isnan(y25[sp.test]).all()):
                bad.append("unused / test not NaN")
            shas = {T.labels(f"perm{r}", 25, 1, f, s)["sha"] for r in PERM_REPS}
            if len(shas) != 5 or T.labels("true", 25, 1, f, s)["sha"] in shas:
                bad.append("permutations not all different")
    gf25 = gf25_perm_hashes()
    n_eq = sum(T.labels("perm0", 100, 0, f, s)["sha"] == gf25[(f, s)] for f in FOLDS for s in SEEDS)
    rec("unit_labels", not bad and n_eq == 15, failed=bad[:5], perm0_100_equal_gf25_v1=n_eq)

    # 3. validation pairs under true labels = build_pairs(25) restricted to the fold's validation episodes
    P = CP.build_pairs(C)
    kix = d.key_index()
    pf = np.array([kix[k] for k in P.f_key])
    ps_ = np.array([kix[k] for k in P.s_key])
    bad = []
    for f in FOLDS:
        L = T.labels("true", 100, 0, f, 0)
        v = set(T.splits[f].val.tolist())
        exp = sorted((x, y) for x, y in zip(pf, ps_) if x in v and y in v)
        got = sorted(zip(L["vf"].tolist(), L["vs"].tolist()))
        if exp != got:
            bad.append(f"fold {f}: {len(got)} vs {len(exp)}")
    Lp = T.labels("perm0", 100, 0, 0, 0)
    ok_perm = bool(len(Lp["vf"]) and (Lp["y"][Lp["vf"]] == 1).all() and (Lp["y"][Lp["vs"]] == 0).all()
                   and np.isin(np.concatenate([Lp["vf"], Lp["vs"]]), T.splits[0].val).all())
    rec("unit_validation_pairs", not bad and ok_perm, failed=bad,
        n_val_pairs_true=[T.labels("true", 100, 0, f, 0)["n_val_pairs"] for f in FOLDS])
    # validation AUROC from planted validation scores
    yv = Lp["y"]
    sc = np.where(yv == 1, 0.9, 0.1)
    sc2 = np.where(yv == 1, 0.5000005, 0.5)
    rec("unit_validation_auroc", T.val_auroc(sc, "perm0", 100, 0, 0, 0) == 1.0
        and T.val_auroc(sc2, "perm0", 100, 0, 0, 0) == 0.5)

    # 4. candidates on hand-made sequences
    def mk(vb, va=None, uv=None, tr=None):
        n = len(vb)
        va = np.full(n, 0.5) if va is None else np.asarray(va, float)
        tr = np.linspace(0.7, 0.2, n) if tr is None else np.asarray(tr, float)
        h = np.stack([np.arange(1, n + 1), tr, vb, va, np.ones(n), np.ones(n), np.arange(1, n + 1), np.zeros(n)], 1)
        uv = np.linspace(1, 0.5, 14) if uv is None else np.asarray(uv, float)
        uc = np.stack([np.array(U_POINTS, float), uv, np.ones(14)], 1)
        return recompute_cands(h, uc)

    base_vb = [0.9, 0.8, 0.7] + [0.71] * 10 + [0.6] + [0.65] * 86
    c1 = mk(base_vb)
    t_stop = (c1["A10"]["epoch"] == 3 and c1["A10"]["stopped"] and c1["A10"]["stop_epoch"] == 13
              and c1["A100"]["epoch"] == 14)
    vb2 = [0.9, 0.8, 0.7] + [0.7] * 10 + [0.69] + [0.75] * 86         # equal values are no new minimum
    c2 = mk(vb2)
    t_strict = c2["A10"]["epoch"] == 3 and c2["A10"]["stop_epoch"] == 13 and c2["A100"]["epoch"] == 14
    vb3 = list(np.linspace(1, 0.5, 100))
    c3 = mk(vb3)
    t_nostop = (not c3["A10"]["stopped"] and c3["A10"]["stop_epoch"] is None and c3["A10"]["epoch"] == 100
                == c3["A100"]["epoch"])
    vb4 = [0.9, 0.5, 0.7, 0.5] + [0.6] * 96
    t_a100tie = mk(vb4)["A100"]["epoch"] == 2
    va5 = [0.5] * 100
    va5[10], va5[20], va5[30] = 0.8, 0.8, 0.8
    vb5 = [0.9] * 100
    vb5[10], vb5[20], vb5[30] = 0.6, 0.5, 0.5
    t_rk = mk(vb5, va5)["ARANK"]["epoch"] == 21                         # lower BCE first, then the earlier epoch
    va6 = [np.nan] * 100
    c6 = mk(base_vb, va6)
    t_rknone = c6["ARANK"]["epoch"] is None
    uv7 = [0.9] * 14
    uv7[4], uv7[9] = 0.3, 0.3
    c7 = mk(base_vb, uv=uv7)
    t_u = c7["U700"]["updates"] == 250 and c7["U700"]["val_bce"] == 0.3
    t_over = c1["overfit_sign"] is True and mk(vb3)["overfit_sign"] is False
    rec("unit_candidates", all([t_stop, t_strict, t_nostop, t_a100tie, t_rk, t_rknone, t_u, t_over]),
        stop=t_stop, strict=t_strict, nostop=t_nostop, a100_tie=t_a100tie, arank_chain=t_rk, arank_none=t_rknone,
        u700_tie=t_u, overfit=t_over)

    # 5. selection rules on constructed candidates (ties, ARANK chain, a cell without ARANK, none with ARANK)
    def cc(v10, v100, vu, rk):
        return {"A10": dict(val_bce=v10), "A100": dict(val_bce=v100), "U700": dict(val_bce=vu),
                "ARANK": (dict(epoch=rk[2], val_auroc=rk[0], val_bce=rk[1]) if rk else dict(epoch=None))}
    c_ = sorted(CFGS)                                                 # name order (not the grid order)
    by = {c_[0]: cc(0.5, 0.4, 0.3, (0.7, 0.5, 9)), c_[1]: cc(0.4, 0.4, 0.3, (0.8, 0.6, 9)),
          c_[2]: cc(0.4, 0.3, 0.2, (0.8, 0.5, 12)), c_[3]: cc(0.6, 0.3, 0.2, (0.8, 0.5, 10))}
    s1 = select_cells(by)
    t1 = s1 == {"A10": c_[1], "A100": c_[2], "U700": c_[2], "ARANK": c_[3]}
    by[c_[2]]["ARANK"] = dict(epoch=10, val_auroc=0.8, val_bce=0.5)
    t2 = select_cells(by)["ARANK"] == c_[2]                              # full tie -> smaller name
    by[c_[2]]["ARANK"] = dict(epoch=None)
    by[c_[3]]["ARANK"] = dict(epoch=None)
    t3 = select_cells(by)["ARANK"] == c_[1]                              # cells without ARANK cannot be selected
    for k in c_:
        by[k]["ARANK"] = dict(epoch=None)
    t4 = select_cells(by)["ARANK"] is None
    rec("unit_selection", t1 and t2 and t3 and t4, ties_and_chain=t1, full_tie=t2, cell_without_arank=t3,
        none_with_arank=t4)

    # 6. control and reading rule on planted numbers (each branch)
    cases = [("level_fails_arm1", ([0.51, 0.4, 0.4, 0.4], -0.1, 0.1, 0.05, 0.2), "not judged", False, True),
             ("level_fails_arm2", ([0.4, 0.5000001, 0.4, 0.4], -0.1, 0.1, 0.05, 0.2), "not judged", False, True),
             ("level_fails_arm3", ([0.4, 0.4, 0.6, 0.4], -0.1, 0.1, 0.05, 0.2), "not judged", False, True),
             ("level_fails_arm4", ([0.4, 0.4, 0.4, 0.7], -0.1, 0.1, 0.05, 0.2), "not judged", False, True),
             ("level_boundary_0.5_ok", ([0.5, 0.5], -0.1, 0.1, 0.05, 0.2), "higher", True, True),
             ("difference_fails_pos", ([0.4, 0.45], 0.01, 0.1, 0.05, 0.2), "not judged", True, False),
             ("difference_fails_neg", ([0.4, 0.45], -0.2, -0.0001, 0.05, 0.2), "not judged", True, False),
             ("difference_boundary_0_ok", ([0.4, 0.45], 0.0, 0.1, 0.05, 0.2), "higher", True, True),
             ("higher", ([0.4, 0.45], -0.1, 0.1, 0.0001, 0.2), "higher", True, True),
             ("lower", ([0.4, 0.45], -0.1, 0.1, -0.3, -0.0001), "lower", True, True),
             ("cannot_be_distinguished", ([0.4, 0.45], -0.1, 0.1, 0.0, 0.2), "cannot be distinguished", True, True),
             ("cannot_be_distinguished_hi0", ([0.4, 0.45], -0.1, 0.1, -0.2, 0.0), "cannot be distinguished", True,
              True),
             ("control_missing", ([np.nan, 0.45], -0.1, 0.1, 0.05, 0.2), "not judged", None, None)]
    bad = []
    for name, args, w, lv, df in cases:
        j = judge(*args)
        if j["reading"] != w or j["level_ok"] != lv or j["diff_ok"] != df:
            bad.append(name)
        if name != "control_missing" and ind_judge(*args) != w:
            bad.append(name + " (second implementation)")
    rec("unit_control_and_reading_rule", not bad, failed=bad, n_cases=len(cases))

    # 7. contrasts built from planted per-pair vectors: level failure through each of the four arms of A-DD and of
    #    B-DD (with the real contrast builder), difference failure, difference of differences per pair vs rounded means
    PR = Pairs(d)
    n = len(PR.P)
    rng = np.random.default_rng(5)
    Mt = {}
    for L in ("true", "perm0"):
        for g in BGROUPS:
            for p in (25, 100):
                for rule in RULES:
                    Mt[a(L, g, p, rule)] = (rng.random(n) < 0.5).astype(float) if L == "perm0" else \
                        (rng.random(n) < 0.7).astype(float)
    for g in ("GF6",):
        for rule in RULES:
            Mt[a("true", g, 100, rule)] = (rng.random(n) < 0.6).astype(float)
    st0 = {k: PR.stat(v) for k, v in Mt.items()}
    bad = []
    for cid in ("A-DD", "B-DD"):
        arms = dict((x[0], x[3]) for x in judged_specs("perm0"))[cid]
        for k in arms:
            st = {kk: dict(v) for kk, v in st0.items()}
            for kk in arms:
                st[kk]["ci_lo"] = 0.45
            st[k]["ci_lo"] = 0.55
            # make the perm0 difference contain 0: equal vectors under perm0
            M2 = dict(Mt)
            for kk in arms:
                M2[kk] = np.full(n, 0.5)
            con, ctl, _ = build_contrasts(M2, st, PR, False, False)
            r = con[(con.id == cid) & (con.labels == "true")].iloc[0]
            if not (r.reading_en == "not judged" and r.level_ok is False and r.diff_ok is True and k in r.note):
                bad.append(f"{cid} via {k}")
    rec("contrast_level_failure_each_arm", not bad, failed=bad)
    # difference of differences per pair vs the difference of rounded means
    x1 = np.zeros(n)
    x1[:570] = 1                                         # 69.94 -> 69.9
    y1 = np.zeros(n)
    y1[:408] = 1                                         # 50.06 -> 50.1; per pair 19.88 -> 19.9, rounded 19.8
    dd_pair = float((x1 - y1).mean())
    dd_round = round(100 * x1.mean(), 1) - round(100 * y1.mean(), 1)
    stx = PR.stat(x1 - y1)
    rec("dd_per_pair_not_from_rounded", abs(stx["estimate"] - dd_pair) <= 1e-15 and abs(100 * dd_pair - dd_round) > 0.05,
        per_pair_points=100 * dd_pair, from_rounded_points=dd_round)

    # 8. the synthetic run
    for p in (base, obase):
        if p.exists():
            shutil.rmtree(p)
    t1_ = time.time()
    plant = build_synthetic(base, T, torch)
    rec("synthetic_run_built", len(list((base / "fits").glob("*.npz"))) == sum(len(expected_ids(b))
                                                                               for b in BATCH_NAMES),
        n_fits=len(list((base / "fits").glob("*.npz"))), seconds=round(time.time() - t1_, 1),
        ties=plant["n_ties"], arank_chain=plant["n_rk_chain"], cells_without_stop=plant["n_nostop"])

    def side(o: Path, precheck_ok=True, unit_present=True):
        o.mkdir(parents=True, exist_ok=True)
        shutil.copy2(base / "plan.json", o / "plan.json")
        (o / "precheck.json").write_text(json.dumps(dict(all_passed=precheck_ok, checks={
            "pairs": dict(passed=True), "sha": dict(passed=precheck_ok)})))
        if unit_present:
            (o / "unit_tests.json").write_text(json.dumps(dict(all_passed=True, tests={"t1": dict(passed=True)})))
        elif (o / "unit_tests.json").exists():
            (o / "unit_tests.json").unlink()

    last_error = [""]

    def run_eval(o: Path, reason=None, mode="formal", vcheck=False):
        args = ["--run", SELFTEST_RUN, "--formal" if mode == "formal" else "--allow-incomplete"]
        if reason:
            args += ["--rerun-reason", reason]
        _SCORE_READS[0] = 0
        last_error[0] = ""
        try:
            return 0, evaluate(SELFTEST_RUN, mode, args, reason, rdir=base, odir=o, require_selftest=False, T=T,
                               check_val_auroc=vcheck)
        except GateFailed:
            return EXIT_GATE, None
        except Refused:
            return EXIT_REFUSED, None
        except Exception as e:     # noqa: BLE001
            import traceback
            last_error[0] = sanitize(f"{type(e).__name__}: {e} @ {traceback.format_exc().splitlines()[-3]}")[:400]
            return 1, None

    o_main = obase / "formal"
    side(o_main)
    t1_ = time.time()
    code, res = run_eval(o_main)
    rec("formal_completes", code == 0 and res is not None, exit=code, error=last_error[0],
        seconds=round(time.time() - t1_, 1))
    if res is None:
        return
    met = pd.read_csv(o_main / "metrics.csv", float_precision="round_trip", dtype={"labels": str})
    con = pd.read_csv(o_main / "contrasts.csv", float_precision="round_trip", keep_default_na=False, na_values=[""],
                      dtype={"labels": str})
    mrow = {r.arm_id: r for r in met.itertuples()}
    crow = {(r.id, r.labels): r for r in con.itertuples()}
    chk = json.loads((o_main / "checks.json").read_text())
    rec("all_batches_included", chk["batches"]["included"] == list(BATCH_NAMES), included=chk["batches"]["included"])

    # candidates: the gate recomputed them and compared with meta cand; here against the planted values directly
    fits_ = pd.read_csv(o_main / "fits.csv", dtype={"labels": str})
    badc = 0
    for r in fits_.itertuples():
        pc_ = plant["cand"][r.id]
        badc += not (r.a10_epoch == pc_["A10"]["epoch"] and r.a100_epoch == pc_["A100"]["epoch"]
                     and r.arank_epoch == pc_["ARANK"]["epoch"] and r.u700_updates == pc_["U700"]["updates"]
                     and bool(r.a10_stopped) == pc_["A10"]["stopped"])
    rec("candidates_planted", badc == 0 and len(fits_) == 2460, n_mismatch=badc, n_fits=len(fits_))

    # selection
    sel = pd.read_csv(o_main / "selected.csv", dtype={"labels": str})
    got = {(r.labels, r.group, r.fraction, r.subset, r.fold, r.seed, r.rule): r.cfg for r in sel.itertuples()}
    nm = sum(got.get(k) != v for k, v in plant["selected"].items())
    rec("selection_planted", nm == 0 and len(got) == len(plant["selected"]), n_mismatch=nm, n=len(got))
    t1_ = time.time()
    ind = Independent(base, T, list(BATCH_NAMES))
    nm2 = sum(got.get(k) != v for k, v in ind.selected.items())
    rec("selection_second_implementation", nm2 == 0 and len(ind.selected) == len(got), n_mismatch=nm2,
        seconds=round(time.time() - t1_, 1))

    # out-of-fold assembly
    oof = pd.read_csv(o_main / "oof_scores.csv.gz", float_precision="round_trip", dtype={"labels": str})
    oofr = pd.read_csv(o_main / "oof_scores_perm_reps.csv.gz", float_precision="round_trip", dtype={"labels": str})
    allo = pd.concat([oof, oofr], ignore_index=True)
    ok, n_arms = True, 0
    for (lab, g, p, u, rule), df in allo.groupby(["labels", "group", "fraction", "subset", "rule"]):
        k = arm_id(lab, g, int(p), int(u), rule)
        n_arms += 1
        for s in SEEDS:
            x = df[df.seed == s].sort_values("row").score.to_numpy()
            ok &= len(x) == T.N and np.array_equal(x, ind.oof[k][s])
    planted_ok = all(np.array_equal(ind.oof[k], v) for k, v in plant["oof"].items())
    only_main = set(oof.labels) == {"true", "perm0"} and set(oofr.labels) == {"perm1", "perm2", "perm3", "perm4"}
    rec("oof_assembly", ok and planted_ok and n_arms == len(ind.oof) and only_main, n_arms=n_arms,
        planted_checked=len(plant["oof"]))

    def mclose(k, est, lo, hi, tol=1e-12):
        r = mrow[k]
        return abs(r.estimate - est) <= tol and abs(r.ci_lo - lo) <= tol and abs(r.ci_hi - hi) <= tol

    rec("auroc_planted_1_0_05", mclose(a("true", "GF7", 100, "A100"), 1, 1, 1)
        and mclose(a("true", "GF7", 25, "A100"), 0, 0, 0) and mclose(a("true", "GF4", 100, "A100"), 0.5, 0.5, 0.5)
        and mclose(a("perm3", "GF4", 25, "A10"), 0.5, 0.5, 0.5),
        note="score differences 4.8e-7 count as ties")
    k6 = a("true", "GF6", 100, "A100")
    sm = ind.oof[k6].mean(0)
    naive = float(np.where(np.abs(sm[ind.f] - sm[ind.s]) <= 1e-6, 0.5, np.where(sm[ind.f] > sm[ind.s], 1.0, 0.0)).mean())
    rec("seed_mean_before_pair_mean", abs(mrow[k6].estimate - 1 / 3) <= 1e-12 and naive == 1.0,
        estimate=mrow[k6].estimate, averaging_scores_first=naive)
    reg_ok = all(crow[(f"REG-{g}", "true")].estimate == 0 and crow[(f"REG-{g}", "true")].ci_lo == 0
                 and crow[(f"REG-{g}", "true")].ci_hi == 0 for g in GROUPS)
    rec("contrast_with_itself_zero", reg_ok, note="A10 at 100 % carries the gf25_v1 per-call scores")
    rg = chk["regression_vs_gf25_v1"]
    rec("regression_check_identical", rg["all_identical"] and rg["n_bit_identical"] == 180
        and rg["n_selection_equal"] == 45 and rg["n_a10_val_epoch_stop_equal"] == 180,
        n_identical=rg["n_bit_identical"], n_selection_equal=rg["n_selection_equal"])
    # regression check with one changed per-call score (function level): not identical, size reported
    fdir = base / "fits"
    rids = [fit_id("true", "GF4", 100, 0, 0, 0, c_) for c_ in CFGS[:2]]
    recs_, reg_ = {}, {}
    for i in rids:
        with np.load(fdir / f"{i}.npz") as z:
            recs_[i] = dict(meta=json.loads(str(z["meta"])), cand=plant["cand"][i])
            reg_[i] = np.array(z["percall"][0])
    jj = np.argwhere(T.valid)[0]
    reg_[rids[1]][jj[0], jj[1]] += np.float32(1e-4)
    rsel = pd.read_csv(repo_root() / "complementarity" / "results" / "gated_fusion" / "selected.csv", dtype={"labels": str})
    rsel = rsel[rsel.labels == "true"]
    ref_sel = {g: {(int(r.fold), int(r.seed)): r.cfg for r in rsel[rsel.group == g].itertuples()} for g in GROUPS}
    rg2 = regression_check(reg_, recs_, sel, ref_sel)
    rec("regression_check_detects_difference", rg2["n_bit_identical"] == 1 and not rg2["all_identical"]
        and 0.9e-4 < rg2["max_abs_diff"] < 1.1e-4 and rg2["n_selection_equal"] == 45,
        n_identical=rg2["n_bit_identical"], max_abs_diff=rg2["max_abs_diff"])
    rec("reference_rows_reproduced", chk["reference_gf25_v1"]["passed"] and chk["reference_phase1"]["passed"],
        gf25_max_abs_diff=chk["reference_gf25_v1"]["max_abs_diff"],
        phase1_max_abs_diff=chk["reference_phase1"]["max_abs_diff"])
    pool = mrow.get(arm_id("true", "GF7", 25, "pool", "A100"))
    pv = (ind.pv[arm_id("true", "GF7", 25, 1, "A100")] + ind.pv[arm_id("true", "GF7", 25, 2, "A100")]
          + ind.pv[arm_id("true", "GF7", 25, 3, "A100")]) / 3
    rec("pooled_subsets", pool is not None and mclose(arm_id("true", "GF7", 25, "pool", "A100"), 0.5, 0.5, 0.5)
        and abs(pool.seed0 - pv[0].mean()) <= 1e-12)

    # every metric and contrast against the second implementation
    ic = ind.contrasts(True)
    worst, wrong, nmiss = 0.0, [], 0
    for k, st in ind.metrics.items():
        r = mrow.get(k)
        if r is None:
            nmiss += 1
            continue
        for x in ("estimate", "ci_lo", "ci_hi", "seed0", "seed1", "seed2"):
            worst = max(worst, abs(getattr(r, x) - st[x]))
    for k, st in ic.items():
        r = crow[k]
        for x in ("estimate", "ci_lo", "ci_hi"):
            worst = max(worst, abs(getattr(r, x) - st[x]))
        if r.reading_en != st["reading"]:
            wrong.append(k)
        if k[1] == "true" and int(r.n_reps_violating) != st["n_reps_violating"]:
            wrong.append(k + ("n_reps",))
    rec("metrics_contrasts_second_implementation", worst <= 1e-12 and not wrong and nmiss == 0
        and len(ind.metrics) == len(met), max_abs_diff=worst, wrong=wrong, n_metrics=len(met),
        n_independent=len(ind.metrics))
    # data-amount curve under A-rank (plan section 5, descriptive): BRK-D25 .. BRK-D100 and BRK-DD
    dk = {p: ind.m[a("true", "GF7", p, "ARANK")] - ind.m[a("true", "GF4", p, "ARANK")] for p in FRACTIONS}
    want = dict({f"BRK-D{p}": dk[p] for p in FRACTIONS}, **{"BRK-DD": dk[100] - dk[25]})
    wb, miss_b = 0.0, []
    for cid, v in want.items():
        r = crow.get((cid, "true"))
        if r is None or r.role != "descriptive" or r.rule != "ARANK":
            miss_b.append(cid)
            continue
        st = ind.stat(v)
        wb = max(wb, *(abs(getattr(r, x) - st[x]) for x in ("estimate", "ci_lo", "ci_hi")))
    rec("arank_data_amount_rows", not miss_b and wb <= 1e-12 and np.isfinite(crow[("BRK-DD", "true")].estimate)
        and "BRK-DD" in (o_main / "tables_zh.md").read_text(), missing=miss_b, max_abs_diff=wb)
    got_r = {cid: crow[(cid, "true")].reading_en for cid in JUDGED_IDS}
    rec("end_to_end_readings", got_r == EXPECT_READING and crow[("A-DD", "true")].role == "main"
        and crow[("A-D10", "perm0")].reading_zh == "對照" and crow[("A-DRANK", "true")].reading_zh == "僅描述",
        readings=got_r)
    got_n = {cid: int(crow[(cid, "true")].n_reps_violating) for cid in JUDGED_IDS}
    uns = {cid: str(crow[(cid, "true")].control_unstable) for cid in JUDGED_IDS}
    rec("unstable_note_2_of_5", got_n == EXPECT_NREPS and uns["B-D25"] == "True" and uns["A-D100"] == "False"
        and "2 of 5" in crow[("B-D25", "true")].note and "unstable" not in str(crow[("A-D100", "true")].note)
        and (o_main / "perm_replicates.csv").exists(), n_reps_violating=got_n)

    # batch inclusion: K3 missing one fit -> K3 left out entirely, K1 / K2 results unchanged
    fdir = base / "fits"
    hold = base / "hold"
    hold.mkdir(exist_ok=True)

    def move_out(ids):
        def f():
            for i in ids:
                shutil.move(str(fdir / f"{i}.npz"), str(hold / f"{i}.npz"))
        return f

    def move_back(ids):
        def f():
            for i in ids:
                shutil.move(str(hold / f"{i}.npz"), str(fdir / f"{i}.npz"))
        return f

    def same_k12(o):
        m2 = pd.read_csv(o / "metrics.csv", float_precision="round_trip", dtype={"labels": str})
        c2 = pd.read_csv(o / "contrasts.csv", float_precision="round_trip", keep_default_na=False, na_values=[""],
                         dtype={"labels": str})
        a1 = met[met.batch.isin(["K1", "K2", REF_RUN, "phase1"])].set_index("arm_id")
        a2 = m2.set_index("arm_id")
        ok_ = set(a1.index) <= set(a2.index) and all(
            a1.loc[k, x] == a2.loc[k, x] for k in a1.index for x in ("estimate", "ci_lo", "ci_hi", "seed0"))
        j1 = con[con.role.isin(["main", "judged", "control"])].set_index(["id", "labels"])
        j2 = c2[c2.role.isin(["main", "judged", "control"])].set_index(["id", "labels"])
        ok_ &= all(j1.loc[k, x] == j2.loc[k, x] for k in j1.index for x in ("estimate", "ci_lo", "ci_hi",
                                                                             "reading_en"))
        return ok_, m2, c2

    def batch_case(name, mutate, restore, excluded_b):
        o = obase / f"batch_{name}"
        side(o)
        mutate()
        try:
            c, _ = run_eval(o)
        finally:
            restore()
        if c != 0:
            rec(f"batch_{name}", False, exit=c, error=last_error[0])
            return
        ck = json.loads((o / "checks.json").read_text())
        ok_, m2, c2 = same_k12(o)
        bnames = set(m2.batch)
        ok_ &= excluded_b not in ck["batches"]["included"] and excluded_b in ck["batches"]["excluded"]
        if excluded_b == "K3":
            ok_ &= not any("pool" in x or "-u2-" in x or "-u3-" in x for x in m2.arm_id) and \
                not any(x.endswith(("-u2", "-u3", "-pool")) for x in c2.id) and "K3" not in bnames
        if excluded_b == "K4":
            ok_ &= not (o / "perm_replicates.csv").exists() and not any(
                x.startswith(("perm1", "perm2", "perm3", "perm4")) for x in m2.arm_id) and \
                (c2[c2.role.isin(["main", "judged"])].n_reps.isna()).all()
        rec(f"batch_{name}", ok_, exit=c, included=ck["batches"]["included"],
            reason=(ck["batches"]["excluded"].get(excluded_b) or [""])[0][:160])

    v3 = fit_id("true", "GF7", 50, 2, 1, 0, CFGS[2])
    batch_case("K3_missing_one_fit", move_out([v3]), move_back([v3]), "K3")
    done3 = base / "DONE_K3"
    batch_case("K3_done_missing", lambda: shutil.move(str(done3), str(hold / "DONE_K3")),
               lambda: shutil.move(str(hold / "DONE_K3"), str(done3)), "K3")
    v4 = fit_id("perm3", "GF4", 100, 0, 4, 2, CFGS[0])

    def mut_k4():
        shutil.copy2(fdir / f"{v4}.npz", hold / f"{v4}.npz")
        rewrite_npz(fdir / f"{v4}.npz", meta_changes=dict(gpu_name="OTHER GPU"))
    batch_case("K4_fit_on_other_gpu", mut_k4, move_back([v4]), "K4")
    v4b = fit_id("perm2", "GF7", 25, 1, 0, 1, CFGS[1])

    def mut_k4b():
        shutil.copy2(fdir / f"{v4b}.npz", hold / f"{v4b}.npz")
        with np.load(fdir / f"{v4b}.npz") as z:
            x = np.array(z["percall"])
        x[2, 0, 0] = np.nan
        rewrite_npz(fdir / f"{v4b}.npz", arrays=dict(percall=x))
    batch_case("K4_score_structure", mut_k4b, move_back([v4b]), "K4")

    # completeness gate: each failure in K1 / K2 stops the formal mode before any score is read
    victim = fit_id("true", "GF7", 100, 0, 2, 1, CFGS[1])
    victim25 = fit_id("true", "GF4", 50, 1, 3, 2, CFGS[0])

    def gate_case(name, mutate, restore, expect, sidekw=None):
        o = obase / f"gate_{name}"
        side(o, **(sidekw or {}))
        mutate()
        try:
            code_, _ = run_eval(o)
            reads = _SCORE_READS[0]
        finally:
            restore()
        rep = json.loads((o / "gate_report.json").read_text()) if (o / "gate_report.json").exists() else {}
        probs = rep.get("problems") or []
        hit = [p for p in probs if expect in p]
        ok_ = (code_ == EXIT_GATE and reads == 0 and not (o / "metrics.csv").exists() and bool(hit)
               and str(rep.get("stage", "")).startswith("completeness gate"))
        rec(f"gate_{name}", ok_, exit=code_, score_reads=reads, expected=expect,
            matching_problem=(hit or [""])[0][:160], first_problem=(probs or [""])[0][:160], error=last_error[0])

    def rewrite_case(ids, meta=None, arrays_fn=None, cand=None):
        def mut():
            for i in ids:
                shutil.copy2(fdir / f"{i}.npz", hold / f"{i}.npz")
                arrs = arrays_fn(i) if arrays_fn else None
                rewrite_npz(fdir / f"{i}.npz", meta_changes=meta, arrays=arrs, cand_changes=cand)
        return mut, move_back(ids)

    gate_case("K1_missing_one_fit", move_out([victim]), move_back([victim]), "1 expected fit file(s) missing")
    for name, ids, meta, expect in (
            ("wrong_config_sha", [victim], dict(config_sha="0" * 40), "meta config_sha"),
            ("two_code_sha", [victim], dict(code_sha="e" * 64), "different code_sha values"),
            ("y_fit_sha_mismatch_across_groups", [victim], dict(y_fit_sha="f" * 40), "y_fit_sha not unique"),
            ("two_gpu_models", [victim25], dict(gpu_name="OTHER GPU"), "different gpu_name values"),
            ("perm0_hash_differs_from_gf25", [fit_id("perm0", g, 100, 0, 1, 2, c_) for g in BGROUPS for c_ in CFGS],
             dict(y_fit_sha="9" * 40), "differs from the gf25_v1 perm labels")):
        mut, rst = rewrite_case(ids, meta=meta)
        gate_case(name, mut, rst, expect)

    def bad_part(i):
        with np.load(fdir / f"{i}.npz") as z:
            p = np.array(z["part"])
        j = np.flatnonzero(p == PART_USED)[0]
        k = np.flatnonzero(p == PART_UNUSED)[0]
        p[j], p[k] = PART_UNUSED, PART_USED
        return dict(part=p)
    mut, rst = rewrite_case([victim25], arrays_fn=bad_part)
    gate_case("part_not_matching_subset", mut, rst, "part array differs")
    mut, rst = rewrite_case([victim], cand={"A100": dict(epoch=plant["cand"][victim]["A100"]["epoch"] + 1)})
    gate_case("candidate_epoch_contradicts_hist", mut, rst, "cand A100 epoch")
    mut, rst = rewrite_case([victim], cand={"A10": dict(stopped=False, stop_epoch=None)})
    gate_case("a10_stop_contradicts_hist", mut, rst, "cand A10 stopped")
    gate_case("precheck_failed", lambda: None, lambda: None, "precheck.json: failed", sidekw=dict(precheck_ok=False))
    gate_case("unit_tests_missing", lambda: None, lambda: None, "unit_tests.json missing",
              sidekw=dict(unit_present=False))
    done1 = base / "DONE_K1"
    gate_case("K1_done_missing", lambda: shutil.move(str(done1), str(hold / "DONE_K1")),
              lambda: shutil.move(str(hold / "DONE_K1"), str(done1)), "DONE_K1 missing")
    rec("synthetic_run_restored", sorted(p.stem for p in fdir.glob("*.npz")) == sorted(
        i for b in BATCH_NAMES for i in expected_ids(b)) and not list(hold.iterdir()))

    # score-structure failure in K1 after the gate: no metric, earlier outputs not moved
    o_s = obase / "score_structure_K1"
    side(o_s)

    def nan_valid(i):
        with np.load(fdir / f"{i}.npz") as z:
            x = np.array(z["percall"])
        x[1, 0, 0] = np.nan
        return dict(percall=x)
    mut, rst = rewrite_case([victim], arrays_fn=nan_valid)
    mut()
    try:
        code_s, _ = run_eval(o_s)
    finally:
        rst()
    rep = json.loads((o_s / "gate_report.json").read_text()) if (o_s / "gate_report.json").exists() else {}
    rec("score_structure_K1_stops", code_s == EXIT_GATE and str(rep.get("stage", "")).startswith("score structure")
        and not (o_s / "metrics.csv").exists() and any(victim in p for p in rep.get("problems", [])), exit=code_s)

    # validation AUROC of the stored candidate scores against the recorded value (which the candidates and the ARANK
    # selection use). (a) function level on one fit copied into a scratch run directory: consistent -> no problem;
    # A100 validation scores reversed -> problem; one validation label-0 episode moved to TOL + 3e-6 below its label-1
    # partners -> a record lower by those pairs' 0.5 is within the slack, one more pair (1 / n) beyond it is a problem.
    # (b) end to end with the check on: the synthetic histories are not built from the artificial scores, so the
    # evaluation must stop at the score-structure stage with no metric. (c) the check is on by default.
    vdir = obase / "val_auroc_check"
    (vdir / "fits").mkdir(parents=True, exist_ok=True)
    vpath = vdir / "fits" / f"{victim}.npz"
    with np.load(fdir / f"{victim}.npz") as z:
        vm_ = json.loads(str(z["meta"]))
        x0 = np.array(z["percall"])
    Lv = T.labels("true", 100, 0, vm_["fold"], vm_["seed"])
    nvp = len(Lv["vf"])
    rm0 = np.nanmax(x0, axis=2)
    cand0 = json.loads(json.dumps(plant["cand"][victim]))
    for k_, cn in enumerate(("A10", "A100", "ARANK")):
        if cand0[cn]["epoch"] is not None:
            cand0[cn]["val_auroc"] = T.val_auroc(rm0[k_].astype(np.float64), "true", 100, 0, vm_["fold"], vm_["seed"])
    ka = CANDS.index("A100")

    def vcase(x, a100_val):
        shutil.copy2(fdir / f"{victim}.npz", vpath)
        rewrite_npz(vpath, arrays=dict(percall=x))
        c_ = json.loads(json.dumps(cand0))
        if a100_val is not None:
            c_["A100"]["val_auroc"] = a100_val
        _, bad_, inf_, _ = read_scores({victim: dict(meta=vm_, cand=c_)}, vdir, T, True)
        return bad_.get(victim, []), inf_["val_auroc_recomputed_from_scores"]

    def set_val(x, rows, v):
        x[ka, rows, :] = np.where(T.valid[rows], np.float32(v), np.float32(np.nan))

    p_ok, _ = vcase(x0.copy(), None)
    xr = x0.copy()
    set_val(xr, np.unique(Lv["vf"]), 0.1)
    set_val(xr, np.unique(Lv["vs"]), 0.9)                   # stored A100 validation AUROC 0
    p_rev, _ = vcase(xr, 0.75)
    xn = x0.copy()
    set_val(xn, np.unique(Lv["vf"]), 0.6)
    set_val(xn, np.unique(Lv["vs"]), 0.4)
    s0 = int(Lv["vs"][0])
    set_val(xn, np.array([s0]), np.float32(0.6) - np.float32(TOL + 3e-6))   # still > TOL below: value 1, near a tie
    kn = int(np.count_nonzero(Lv["vs"] == s0))
    p_in, inf_in = vcase(xn, 1.0 - 0.5 * kn / nvp)
    p_out, _ = vcase(xn, 1.0 - 0.5 * kn / nvp - 1.0 / nvp)
    shutil.rmtree(vdir)
    rec("val_auroc_check_function", nvp > 0 and not p_ok and any("validation AUROC of A100" in q for q in p_rev)
        and not p_in and inf_in["n_above_1e_9_within_slack"] == 1
        and any("validation AUROC of A100" in q for q in p_out),
        n_val_pairs=nvp, pairs_near_tie=kn, consistent=p_ok[:1], reversed=p_rev[:1], within_slack=p_in[:1],
        beyond_slack=p_out[:1])
    o_v = obase / "val_auroc_check_on"
    side(o_v)
    code_v, _ = run_eval(o_v, vcheck=True)
    rep = json.loads((o_v / "gate_report.json").read_text()) if (o_v / "gate_report.json").exists() else {}
    hit = [p for p in rep.get("problems", []) if "validation AUROC of" in p]
    rec("val_auroc_check_stops_evaluation", code_v == EXIT_GATE and str(rep.get("stage", "")).startswith(
        "score structure") and not (o_v / "metrics.csv").exists() and bool(hit), exit=code_v,
        n_problems=rep.get("n_problems"), problem=(hit or [""])[0][:200], error=last_error[0])
    import inspect
    rec("val_auroc_check_default_on", inspect.signature(evaluate).parameters["check_val_auroc"].default is True
        and inspect.signature(read_scores).parameters["check_val_auroc"].default is True
        and "check_val_auroc" not in inspect.getsource(main))

    # rerun guard
    sha_before = sha256(o_main / "metrics.csv")
    code2, _ = run_eval(o_main)
    unchanged = sha256(o_main / "metrics.csv") == sha_before
    code3, _ = run_eval(o_main, reason="selftest: rerun guard check")
    subs = [p for p in o_main.iterdir() if p.is_dir() and p.name.startswith("superseded_")]
    kept = len(subs) == 1 and (subs[0] / "metrics.csv").exists() and sha256(subs[0] / "metrics.csv") == sha_before
    log = (o_main / "eval_log.txt").read_text().splitlines()
    rec("rerun_guard", code2 == EXIT_REFUSED and unchanged and code3 == 0 and kept
        and sha256(o_main / "metrics.csv") == sha_before
        and any("outcome=refused" in x for x in log) and any("reason=selftest: rerun guard check" in x for x in log)
        and sum("outcome=completed" in x for x in log) == 2, refused_exit=code2, rerun_exit=code3,
        log_lines=len(log))

    # --allow-incomplete: refused on a complete K1 / K2; with one permutation-0 fit missing, the contrasts whose
    # permutation-0 arms are missing are "not judged" (control not complete), the others are judged as in the formal run
    o_r = obase / "incomplete_refused"
    side(o_r)
    c_r, _ = run_eval(o_r, mode="incomplete")
    rec("allow_incomplete_refused_on_complete_run", c_r == EXIT_REFUSED, exit=c_r)
    o_i = obase / "incomplete_K2"
    side(o_i)
    vk2 = fit_id("perm0", "GF4", 25, 1, 2, 0, CFGS[3])
    move_out([vk2])()
    try:
        c_i, _ = run_eval(o_i, mode="incomplete")
    finally:
        move_back([vk2])()
    ok = c_i == 0
    first = ""
    if ok:
        ci = pd.read_csv(o_i / "contrasts.csv", keep_default_na=False, na_values=[""], float_precision="round_trip",
                         dtype={"labels": str})
        mi = pd.read_csv(o_i / "metrics.csv", dtype={"labels": str})
        first = (o_i / "tables_zh.md").read_text().splitlines()[0]
        jt = ci[ci.role.isin(["main", "judged"])].set_index("id")
        ok = (all(jt.loc[c_, "reading_en"] == "not judged" and "control not complete" in jt.loc[c_, "note"]
                  for c_ in ("B-D25", "B-DD"))
              and all(jt.loc[c_, "reading_en"] == crow[(c_, "true")].reading_en
                      and jt.loc[c_, "estimate"] == crow[(c_, "true")].estimate
                      for c_ in ("A-D10", "A-D100", "A-DD", "A-OWN7", "A-OWN4", "B-D100"))
              and first.startswith("**未完成：K1 缺 0 次訓練、K2 缺 1 次")
              and not mi.arm_id.str.startswith("perm0-GF4-p025").any()
              and mi.arm_id.str.startswith("perm0-GF7-p025").any())
    rec("allow_incomplete_K2_missing", ok, exit=c_i, first_line=first[:120], error=last_error[0])
    # single evaluation after an incomplete one: a second --allow-incomplete (K2 still incomplete) and a later --formal
    # (K2 complete again) are both refused without --rerun-reason; the outputs are not touched
    sha_i = sha256(o_i / "metrics.csv") if (o_i / "metrics.csv").exists() else None
    move_out([vk2])()
    try:
        c_ii, _ = run_eval(o_i, mode="incomplete")
    finally:
        move_back([vk2])()
    c_if, _ = run_eval(o_i, mode="formal")
    log_i = (o_i / "eval_log.txt").read_text().splitlines()
    rec("rerun_guard_after_incomplete", c_i == 0 and c_ii == EXIT_REFUSED and c_if == EXIT_REFUSED
        and sha_i is not None and sha256(o_i / "metrics.csv") == sha_i
        and sum("outcome=completed" in x for x in log_i) == 1 and sum("outcome=refused" in x for x in log_i) == 2
        and not any(p.name.startswith("superseded_") for p in o_i.iterdir()),
        incomplete_again_exit=c_ii, formal_after_incomplete_exit=c_if, log_lines=len(log_i))
    rec("synthetic_run_restored_after_incomplete", sorted(p.stem for p in fdir.glob("*.npz")) == sorted(
        i for b in BATCH_NAMES for i in expected_ids(b)) and not list(hold.iterdir()))

    # tables_zh.md, tables 3 and 4 (fault found after the formal evaluation, plan section 13): (i) every GF7 - GF4 cell
    # and every difference-of-differences line equals the once-rounded TRUE-LABEL row of contrasts.csv; the old lookup
    # by id alone (permutation-0 control rows share the ids of the judged rows; emulated here by giving the true rows of
    # those ids the control row's values, which is what the old dict returned) must fail the same check
    inp = tables_inputs(o_main)
    dc = delta_cells_check((o_main / "tables_zh.md").read_text(), inp["con"])
    c_old = inp["con"].copy()
    ctl_ = c_old[c_old.labels == "perm0"].set_index("id")
    for ix in c_old.index[(c_old.labels == "true") & c_old.id.isin(ctl_.index)]:
        for x in ("estimate", "ci_lo", "ci_hi"):
            c_old.at[ix, x] = ctl_.at[c_old.at[ix, "id"], x]
    dc_old = delta_cells_check(tables_zh(**dict(inp, con=c_old)), inp["con"])
    rec("tables_delta_cells_true_label", dc["passed"] and dc["n_checked"] == 35 and not dc_old["passed"]
        and {x["id"] for x in dc_old["mismatches"]} <= {"B-D25", "B-D100", "B-DD"},
        n_checked=dc["n_checked"], mismatches=dc["mismatches"][:3], old_index_mismatches=dc_old["mismatches"])
    # (ii) --tables-only on a copy of the formal outputs, with the fits directory absent and np.load / pd.read_csv
    # watched: byte-identical tables_zh.md to the full evaluation's, no other file changed, old file moved unchanged,
    # a second call refused, eval_log.txt and the guard decision unchanged; refused without a completed formal run
    o_t = obase / "tables_only"
    if o_t.exists():
        shutil.rmtree(o_t)
    shutil.copytree(o_main, o_t, ignore=shutil.ignore_patterns("superseded_*"))

    def listing(o):
        return {p.relative_to(o).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in o.rglob("*") if p.is_file()}
    before = listing(o_t)
    modes_before = evaluated_modes(o_t)
    away = base / "fits_away"
    loads, csvs, err_t = [], [], ""
    orig_load, orig_csv = np.load, pd.read_csv

    def spy_load(*a__, **k__):
        loads.append(str(a__[0]) if a__ else "?")
        return orig_load(*a__, **k__)

    def spy_csv(*a__, **k__):
        csvs.append(Path(a__[0]).name if a__ else "?")
        return orig_csv(*a__, **k__)
    (base / "fits").rename(away)
    np.load, pd.read_csv = spy_load, spy_csv
    try:
        tables_only(SELFTEST_RUN, ["--tables-only", "--reason", "selftest"], "selftest: tables-only check", odir=o_t)
    except Exception as e:     # noqa: BLE001
        err_t = sanitize(f"{type(e).__name__}: {e}")[:300]
    finally:
        np.load, pd.read_csv = orig_load, orig_csv
        away.rename(base / "fits")
    after = listing(o_t)
    fixj = json.loads((o_t / "tables_fix.json").read_text()) if (o_t / "tables_fix.json").exists() else {}
    try:
        tables_only(SELFTEST_RUN, ["--tables-only"], "second call", odir=o_t)
        second_refused = False
    except Refused:
        second_refused = True
    after2 = listing(o_t)
    code_g, _ = run_eval(o_t)
    ok_t = (not err_t and not loads and set(csvs) <= set(TABLES_ONLY_CSV)
            and (o_t / "tables_zh.md").read_bytes() == (o_main / "tables_zh.md").read_bytes()
            and all(after.get(k) == v for k, v in before.items() if k != "tables_zh.md")
            and set(after) - set(before) == {f"{SUPERSEDED_TABLES}/tables_zh.md", "tables_fix.json"}
            and after[f"{SUPERSEDED_TABLES}/tables_zh.md"] == before["tables_zh.md"]
            and fixj.get("n_changed_lines") == 0 and fixj.get("old", {}).get("sha256") == before["tables_zh.md"]
            and fixj.get("delta_cells_true_label", {}).get("passed") is True
            and second_refused and after2 == after and evaluated_modes(o_t) == modes_before
            and code_g == EXIT_REFUSED and (base / "fits").is_dir())
    rec("tables_only_mode", ok_t, error=err_t, np_load_calls=len(loads), csv_read=sorted(set(csvs)),
        changed=sorted(k for k in before if after.get(k) != before[k]), added=sorted(set(after) - set(before)),
        second_refused=second_refused, guard_exit=code_g)
    # refused without a completed formal evaluation: only the gate line in eval_log.txt; and the incomplete run
    o_n = obase / "tables_only_no_formal"
    if o_n.exists():
        shutil.rmtree(o_n)
    shutil.copytree(o_main, o_n, ignore=shutil.ignore_patterns("superseded_*"))
    gl = [x for x in (o_n / "eval_log.txt").read_text().splitlines() if GATE_PASSED in x][:1]
    (o_n / "eval_log.txt").write_text("\n".join(gl) + "\n")
    bn = listing(o_n)
    refused_n = []
    for o in (o_n, o_i):
        try:
            tables_only(SELFTEST_RUN, ["--tables-only"], "selftest: must be refused", odir=o)
            refused_n.append(False)
        except Refused:
            refused_n.append(True)
    rec("tables_only_needs_completed_formal", all(refused_n) and len(gl) == 1 and listing(o_n) == bn
        and not (o_i / SUPERSEDED_TABLES).exists(), refused=refused_n)

    # no private identifier in the outputs
    outs = [o_main, o_i] + [p for p in obase.iterdir() if p.is_dir() and p.name.startswith("batch_")]
    rec("privacy_scan_outputs", all(privacy_scan(o)["passed"] for o in outs), n_dirs=len(outs))


# ----------------------------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", default=None)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--formal", action="store_true")
    g.add_argument("--allow-incomplete", action="store_true")
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--tables-only", action="store_true")
    ap.add_argument("--rerun-reason", default=None)
    ap.add_argument("--reason", default=None, help="with --tables-only: why tables_zh.md is rewritten")
    a_ = ap.parse_args()
    argv = sys.argv[1:]
    if a_.selftest:
        if a_.run:
            ap.error("--selftest takes no --run")
        sys.exit(0 if selftest() else 1)
    if not a_.run:
        ap.error("--run is required")
    if a_.run == SELFTEST_RUN:
        ap.error("the self-test run is evaluated only by --selftest")
    if a_.run != RUN_FORMAL:
        ap.error(f"only {RUN_FORMAL} is evaluated (the smoke run is never evaluated)")
    if a_.tables_only:
        if a_.rerun_reason:
            ap.error("--tables-only takes --reason, not --rerun-reason")
        if not a_.reason:
            ap.error("--tables-only needs --reason")
        try:
            r = tables_only(a_.run, argv, a_.reason)
        except Refused as e:
            print(f"REFUSED: {e}", file=sys.stderr)
            sys.exit(EXIT_REFUSED)
        print(f"tables-only: tables_zh.md rewritten ({r['n_changed_lines']} changed line(s)); old file in "
              f"{SUPERSEDED_TABLES}/; record tables_fix.json; Delta cells checked {r['delta_cells_true_label']['n_checked']}")
        return
    if a_.reason:
        ap.error("--reason is used only with --tables-only")
    mode = "formal" if a_.formal else "incomplete"
    try:
        res = evaluate(a_.run, mode, argv, a_.rerun_reason)
    except Refused as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        sys.exit(EXIT_REFUSED)
    except GateFailed as e:
        print("GATE FAILED (no metric computed):", file=sys.stderr)
        for p in e.problems[:50]:
            print("  " + sanitize(p), file=sys.stderr)
        sys.exit(EXIT_GATE)
    print(f"completed: {res['n_fits']} fits, batches {res['included']}, {res['seconds']} s; outputs in "
          f"$COMP_WORK/out/gf_learning/{a_.run}/")


if __name__ == "__main__":
    main()
