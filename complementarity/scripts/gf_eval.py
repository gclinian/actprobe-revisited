"""Gated fusion supplement (EXPLORATORY, started after the V4 freeze): evaluation of the 540 fits of
docs/plan/PLAN_GATED_FUSION.md (sections 5 step 6, 7 and 8). Run ONCE, after all training has finished.

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_eval.py --selftest
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_eval.py --run gf25_v1 --require-complete
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_eval.py --run gf25_v1 --require-complete \
      --rerun-reason "<why the completed evaluation has to be repeated>"
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_eval.py --run gf25_v1 --allow-incomplete

This program does not import comp.gf: it reads the shared file format (fixed by the coordinator) with its own
constants and stops on anything unexpected.

Inputs   $COMP_WORK/gated_fusion/<run>/run.json, fits/<id>.npz, fits/<id>.pt
         $COMP_WORK/out/gated_fusion/<run>/precheck.json, unit_tests.json (written by the training side)
         $COMP_WORK/out/gated_fusion/selftest_eval/eval_selftest.json (formal mode: the self-test of this program)
         $COMP_WORK/rq3/dataset.npz, vis_dinov3_vitb16.npy; phase-1 scores through comp.v3.oof(group, 25);
         complementarity/results/09_phase2_summary/official_table.csv (rows A-25-wi-M4, A-25-wi-M6, A-25-wi-M7)
Outputs  $COMP_WORK/out/gated_fusion/<run>/: eval_log.txt (append-only), fits.csv, selected.csv, gate_stats.csv,
         oof_scores.csv.gz, by_pair.csv.gz, metrics.csv, contrasts.csv, per_task.csv, checks.json, tables_zh.md,
         manifest.json; gate_report.json when the completeness gate fails (then nothing else is computed).

Modes
  --run R --require-complete   formal evaluation. Completeness gate first (no score is read before it passes): exactly
                               the 540 expected fits, metas consistent with run.json, one code_sha, one GPU model,
                               shared labels per (labels, fold, seed), parts equal to rq3_data.make_split,
                               precheck.json / unit_tests.json passed, the self-test of this program passed with the
                               current file. A second formal evaluation after one that passed the gate (scores read;
                               completed or failed later) needs --rerun-reason; the earlier outputs are then moved
                               into a subfolder (kept). A failure of the score-structure check after the gate writes
                               gate_report.json and leaves the earlier outputs in place.
  --run R --allow-incomplete   only when the formal run cannot be completed: needs the 180 true fits; label schemes
                               with all 180 fits are evaluated. The C readings follow plan section 7: "not judged"
                               (control not complete) when perm is incomplete; when perm is complete the perm control
                               and the reading rule apply as in the formal mode (bern is only a diagnostic). The first
                               line of tables_zh.md gives the missing counts and which label schemes are missing.
                               Refused when all 540 fits exist.
  --selftest                   synthetic run in $COMP_WORK/gated_fusion/selftest_eval/ (540 fit files with ARTIFICIAL
                               scores) checked against planted values and a second, simple implementation; writes
                               $COMP_WORK/out/gated_fusion/selftest_eval/eval_selftest.json. No trained model is read.

Estimation (plan section 7): episode score = running max of the per-call sigmoid over calls 0..24
(rq3_train.running_max_at) from the selected model of the fold whose test part holds the episode; selection = lowest
val_loss per (labels, group, fold, seed), ties by the smallest configuration name (rq3_train.select_config).
Pairs: comp.pairs.build_pairs(25) (815 pairs, 151 scenes, 10 tasks); pair value by comp.pairs.pair_value_matrix
(tol 1e-6) per seed, then the seed mean per pair, then the mean over pairs. Intervals: comp.pairs.bootstrap_distribution
(scheme 'init', 2,000 resamples, seed 20261118) and comp.pairs.percentile_ci (95 %). Every difference is formed per pair
first and bootstrapped with the same weights. Scale 0-1 in every csv.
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
RUN_FORMAL = "gf25_v1"
RUN_SMOKE = "smoke"
PROTECTED_RUNS = (RUN_FORMAL, RUN_SMOKE)
SELFTEST_RUN = "selftest_eval"
C = 25
TOL = 1e-6
GROUPS = ("GF4", "GF6", "GF7")
IMAGE_GROUPS = ("GF6", "GF7")
LABELS = ("true", "perm", "bern")
FOLDS = (0, 1, 2, 3, 4)
SEEDS = (0, 1, 2)
GRID = (("lr0.001_wd0.0001", 1e-3, 1e-4), ("lr0.001_wd0.01", 1e-3, 1e-2), ("lr0.0003_wd0.0001", 3e-4, 1e-4),
        ("lr0.0003_wd0.01", 3e-4, 1e-2))
CFGS = tuple(g[0] for g in GRID)
MAX_EPOCHS, PATIENCE, BATCH = 100, 10, 64
SPLIT_SEED, PERM_SEED, BERN_SEED = 20261215, 20261220, 20261221
FEATS = "dinov3_vitb16"
N_EPISODES = 3000
N_FITS = len(LABELS) * len(GROUPS) * len(FOLDS) * len(SEEDS) * len(CFGS)          # 540
N_SELECTED = len(LABELS) * len(GROUPS) * len(FOLDS) * len(SEEDS)                  # 135
N_PAIRS, N_SCENES_PAIRS, N_TASKS = 815, 151, 10
N_BOOT, BOOT_SEED = 2000, 20261118
PART_TRAIN, PART_VAL, PART_TEST = 0, 1, 2
PHASE1 = ("M4", "M6", "M7")
OFFICIAL_IDS = {"M4": "A-25-wi-M4", "M6": "A-25-wi-M6", "M7": "A-25-wi-M7"}
PHASE1_TOL = 1e-9
META_KEYS = ("run", "id", "labels", "group", "c", "fold", "seed", "cfg", "lr", "wd", "val_loss", "best_epoch",
             "epochs_run", "max_epochs", "train_time_s", "history", "n_params", "seed_int", "y_fit_sha", "init_sha1",
             "state_sha1", "gate_changed", "unused_unchanged", "gate_stats", "gpu_name", "device", "torch_version",
             "commit", "code_sha", "config_sha", "keys_sha", "n_train", "n_val", "n_test", "status", "finished_at")
SETTINGS_KEYS = ("c", "groups", "folds", "seeds", "grid", "max_epochs", "patience", "batch", "split_seed", "perm_seed",
                 "bern_seed", "feats", "dataset_sha256", "vis_sha256", "keys_sha", "n_episodes")
STATUS = "exploratory supplement started after the V4 freeze (docs/plan/PLAN_GATED_FUSION.md)"
C_CONTRASTS = (("C1", "GF7", "GF6", "main"), ("C2", "GF7", "GF4", "exploratory"), ("C3", "GF6", "GF4", "exploratory"))
D_CONTRASTS = (("D1", "GF7 - M4"), ("D2", "GF7 - M7"), ("D3", "GF6 - M6"), ("D4", "(GF7 - GF6) - (M7 - M6)"),
               ("D5", "GF4 - M4"))
WORD_ZH = {"higher": "高於", "lower": "低於", "cannot be distinguished": "無法區分", "not judged": "暫不判定",
           "descriptive only": "僅描述", "control": "對照"}
BERN_RAISED = "raised without relation to the true outcome, no leak seen"
BERN_LEAK = "suspected leak: stop reading this contrast and investigate"
OUTPUT_FILES = ("fits.csv", "selected.csv", "gate_stats.csv", "oof_scores.csv.gz", "by_pair.csv.gz", "metrics.csv",
                "contrasts.csv", "per_task.csv", "checks.json", "tables_zh.md", "manifest.json", "gate_report.json")
PASS_KEYS = ("passed", "all_passed", "ok", "pass", "fails_on_bad_input")
EXIT_GATE, EXIT_REFUSED = 2, 3

_SCORE_READS = [0]          # number of per-call score arrays read (the self-test checks it stays 0 on a gate failure)


class Refused(Exception):
    """The invocation is not allowed (rerun guard, protected directory, wrong mode for the run)."""


class GateFailed(Exception):
    def __init__(self, problems):
        super().__init__(f"{len(problems)} problem(s); first: {problems[0]}")
        self.problems = problems


# ----------------------------------------------------------------------------------------------------------------
# small helpers
def fit_id(labels: str, group: str, fold: int, seed: int, cfg: str) -> str:
    return f"gf-{labels}-{group}-c{C}-f{fold}-s{seed}-{cfg}"


def expected_ids() -> list:
    return [fit_id(lab, g, f, s, cfg) for lab in LABELS for g in GROUPS for f in FOLDS for s in SEEDS for cfg in CFGS]


def parse_id(i: str):
    m = re.fullmatch(r"gf-(true|perm|bern)-(GF4|GF6|GF7)-c(\d+)-f(\d+)-s(\d+)-(\S+)", i)
    if not m:
        return None
    return dict(labels=m[1], group=m[2], c=int(m[3]), fold=int(m[4]), seed=int(m[5]), cfg=m[6])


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
        r = subprocess.run(["git", "-C", str(repo_root()), "diff", "--quiet", "HEAD", "--", rel])
        return r.returncode == 0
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


def sanitize(s: str) -> str:
    """Remove absolute paths of this machine and the user / host names from a text that goes into an output."""
    s = str(s)
    for env, rep in (("COMP_WORK", "$COMP_WORK"), ("COMP_ROOT", "<repo>/complementarity"), ("COMP_REPO", "<repo>"),
                     ("ACTPROBE_AUDIT_ROOT", "<audit root>"), ("HOME", "<home>")):
        v = os.environ.get(env)
        if v:
            s = s.replace(v, rep)
    for w in private_words():
        s = re.sub(rf"\b{re.escape(w)}\b", "<private>", s)
    return s.replace("\n", " ").replace("|", "/")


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


def fnum(x) -> float:
    return float("nan") if x is None else float(x)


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
    return work_dir() / "out" / "gated_fusion" / run


def assert_not_protected(path: Path) -> None:
    """The self-test never writes into (or below) a directory named gf25_v1 or smoke."""
    parts = Path(path).parts
    bad = [p for p in parts if p in PROTECTED_RUNS]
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


# ----------------------------------------------------------------------------------------------------------------
# data identity
def data_paths() -> dict:
    return {"dataset": RD.default_root() / "dataset.npz", "vis": RD.vis_path(FEATS)}


def expected_settings(d: RD.Data) -> dict:
    dp = data_paths()
    return dict(c=C, groups=list(GROUPS), folds=list(FOLDS), seeds=list(SEEDS),
                grid=[dict(cfg=c, lr=lr, wd=wd) for c, lr, wd in GRID], max_epochs=MAX_EPOCHS, patience=PATIENCE,
                batch=BATCH, split_seed=SPLIT_SEED, perm_seed=PERM_SEED, bern_seed=BERN_SEED, feats=FEATS,
                dataset_sha256=sha256(dp["dataset"]), vis_sha256=sha256(dp["vis"]), keys_sha=RD.keys_sha(d.keys),
                n_episodes=int(d.N))


def module_constants_check() -> list:
    """Own constants equal to those of the modules they mirror."""
    p = []
    rg = [(g["cfg"], g["lr"], g["wd"]) for g in RT.grid_configs()]
    if rg != list(GRID):
        p.append(f"grid differs from rq3_train.grid_configs(): {rg}")
    for a, b, n in ((MAX_EPOCHS, RT.MAX_EPOCHS, "max_epochs"), (PATIENCE, RT.PATIENCE, "patience"),
                    (BATCH, RT.BATCH, "batch"), (SPLIT_SEED, RD.SPLIT_SEED, "split_seed"),
                    (PERM_SEED, V4.PERM_SEED, "perm_seed"), (BERN_SEED, V4.BERN_SEED, "bern_seed"),
                    (N_BOOT, CP.N_BOOT, "n_boot"), (BOOT_SEED, CP.BOOT_SEED, "boot_seed"),
                    (PART_TEST, RD.PART_TEST, "part_test"), (PART_VAL, RD.PART_VAL, "part_val"),
                    (PART_TRAIN, RD.PART_TRAIN, "part_train")):
        if a != b:
            p.append(f"{n}: own {a} != module {b}")
    return p


def settings_problems(got: dict, exp: dict) -> list:
    p = []
    for k in SETTINGS_KEYS:
        if k not in got:
            p.append(f"run.json settings: key {k} missing")
            continue
        g, e = got[k], exp[k]
        if k == "grid":
            try:
                g = [(str(x["cfg"]), float(x["lr"]), float(x["wd"])) for x in g]
                e = [(x["cfg"], x["lr"], x["wd"]) for x in e]
            except Exception:  # noqa: BLE001
                p.append("run.json settings: grid not readable")
                continue
        elif k in ("groups", "folds", "seeds"):
            g = list(g)
        if g != e:
            p.append(f"run.json settings: {k} = {g!r}, expected {e!r}")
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
    """(meta dict, part array, keys_sha str) of one fit file; the per-call scores are not read."""
    with np.load(path, allow_pickle=False) as z:
        meta = json.loads(str(z["meta"]))
        part = np.array(z["part"])
        ks = str(z["keys_sha"])
    return meta, part, ks


def read_percall(path: Path) -> np.ndarray:
    """The ONLY place where per-call scores are read (counted)."""
    _SCORE_READS[0] += 1
    with np.load(path, allow_pickle=False) as z:
        return np.array(z["percall"])


# ----------------------------------------------------------------------------------------------------------------
# completeness gate (no score read)
def gate(run: str, rdir: Path, odir: Path, d: RD.Data, splits: dict, mode: str, require_selftest: bool) -> dict:
    problems = list(module_constants_check())
    info = dict(mode=mode)
    rj = rdir / "run.json"
    if not rj.exists():
        raise GateFailed(["run.json missing"])
    try:
        R = json.loads(rj.read_text())
    except Exception as e:     # noqa: BLE001
        raise GateFailed([f"run.json not readable: {type(e).__name__}"])
    for k in ("run", "smoke", "settings", "config_sha"):
        if k not in R:
            problems.append(f"run.json: key {k} missing")
    if problems and any(p.startswith("run.json: key") for p in problems):
        raise GateFailed(problems)
    if R["run"] != run:
        problems.append(f"run.json run = {R['run']!r}, expected {run!r}")
    if R["smoke"] is not False:
        problems.append(f"run.json smoke = {R['smoke']!r} (an evaluation needs a non-smoke run)")
    csha = config_sha(R["settings"])
    if csha != R["config_sha"]:
        problems.append(f"run.json config_sha {R['config_sha']} != sha1 of its settings {csha}")
    exp = expected_settings(d)
    problems += settings_problems(R["settings"], exp)
    info["run_json"] = dict(run=R["run"], smoke=R["smoke"], config_sha=R["config_sha"], config_sha_recomputed=csha)
    data_keys_sha = RD.keys_sha(d.keys)

    # file set
    fdir = rdir / "fits"
    present = {p.stem for p in fdir.glob("*.npz")} if fdir.is_dir() else set()
    expd = expected_ids()
    exp_set = set(expd)
    missing = [i for i in expd if i not in present]
    unexpected = sorted(present - exp_set)
    other = sorted(p.name for p in fdir.iterdir() if p.suffix not in (".npz", ".pt")) if fdir.is_dir() else []
    info["files"] = dict(expected=len(expd), present_expected=len(exp_set & present), missing=len(missing),
                         unexpected_npz=unexpected, other_files=other)
    if unexpected:
        problems.append(f"{len(unexpected)} unexpected fit file(s), e.g. {unexpected[0]}")
    if mode == "formal" and missing:
        problems.append(f"{len(missing)} expected fit file(s) missing, e.g. {missing[0]}")
    if mode == "incomplete":
        miss_true = [i for i in missing if i.startswith("gf-true-")]
        if miss_true:
            problems.append(f"{len(miss_true)} true-label fit file(s) missing, e.g. {miss_true[0]}")
    info["missing_by_labels"] = {lab: sum(i.startswith(f"gf-{lab}-") for i in missing) for lab in LABELS}

    # per fit
    metas, parts = {}, {}
    code_shas, gpus, commits, torch_versions, n_params = {}, {}, {}, {}, {}
    for i in expd:
        if i not in present:
            continue
        p = fdir / f"{i}.npz"
        q = []
        try:
            with zipfile.ZipFile(p) as zf:
                bad = zf.testzip()
                names = set(zf.namelist())
            if bad is not None:
                q.append(f"corrupt member {bad}")
            if names != {"meta.npy", "percall.npy", "part.npy", "keys_sha.npy"}:
                q.append(f"members {sorted(names)}")
            hdr = {n: npz_header(p, n) for n in ("meta", "percall", "part", "keys_sha") if n + ".npy" in names}
            if hdr.get("percall") != ((N_EPISODES, C), "<f4"):
                q.append(f"percall header {hdr.get('percall')}")
            if hdr.get("part") != ((N_EPISODES,), "|i1"):
                q.append(f"part header {hdr.get('part')}")
            if hdr.get("meta", ((None,), ""))[0] != () or not hdr.get("meta", ((), ""))[1].startswith("<U"):
                q.append(f"meta header {hdr.get('meta')}")
            if hdr.get("keys_sha", ((None,), ""))[0] != () or not hdr.get("keys_sha", ((), ""))[1].startswith("<U"):
                q.append(f"keys_sha header {hdr.get('keys_sha')}")
            m, part, ks = read_small(p)
        except Exception as e:     # noqa: BLE001
            problems.append(f"{i}: not readable ({type(e).__name__}: {sanitize(e)})")
            continue
        pt = fdir / f"{i}.pt"
        if not pt.exists() or pt.stat().st_size == 0:
            q.append(".pt file missing or empty")
        miss_k = [k for k in META_KEYS if k not in m]
        if miss_k:
            q.append(f"meta keys missing {miss_k}")
            problems += [f"{i}: {x}" for x in q]
            continue
        pid = parse_id(i)
        lr_wd = {c: (lr, wd) for c, lr, wd in GRID}
        if m["id"] != i:
            q.append(f"meta id {m['id']}")
        if m["run"] != run:
            q.append(f"meta run {m['run']}")
        for k in ("labels", "group", "c", "fold", "seed", "cfg"):
            if m[k] != pid[k]:
                q.append(f"meta {k} = {m[k]!r}, id says {pid[k]!r}")
        if m["c"] != C:
            q.append(f"c = {m['c']}")
        if (m["lr"], m["wd"]) != lr_wd.get(m["cfg"]):
            q.append(f"lr/wd {m['lr']}/{m['wd']} do not match {m['cfg']}")
        if m["status"] != "ok":
            q.append(f"status {m['status']!r}")
        if m["config_sha"] != R["config_sha"]:
            q.append("config_sha differs from run.json")
        if m["keys_sha"] != data_keys_sha or ks != data_keys_sha:
            q.append("keys_sha differs from the dataset")
        if m["max_epochs"] != MAX_EPOCHS:
            q.append(f"max_epochs {m['max_epochs']}")
        h = m["history"]
        vl = m["val_loss"]
        try:
            ok_hist = (isinstance(h, list) and len(h) == m["epochs_run"] and 1 <= m["epochs_run"] <= MAX_EPOCHS
                       and 0 <= m["best_epoch"] < m["epochs_run"] and all(len(x) == 2 for x in h)
                       and math.isfinite(vl) and float(h[m["best_epoch"]][1]) == float(vl)
                       and float(vl) == min(float(x[1]) for x in h))
        except Exception:          # noqa: BLE001
            ok_hist = False
        if not ok_hist:
            q.append("history / best_epoch / val_loss inconsistent")
        if m["group"] == "GF4":
            if m["gate_changed"] is not None or m["gate_stats"] is not None:
                q.append("GF4 must have gate_changed = gate_stats = null")
            if m["unused_unchanged"] is not True:
                q.append(f"GF4 unused_unchanged = {m['unused_unchanged']!r} (image projections / gates changed)")
        else:
            gc = m["gate_changed"]
            if not (isinstance(gc, dict) and set(gc) == {"gate0", "gatet"}
                    and all(isinstance(v, bool) for v in gc.values())):
                q.append(f"gate_changed {gc!r}")
            if m["unused_unchanged"] is not None:
                q.append("unused_unchanged must be null for GF6 / GF7")
            gs = m["gate_stats"]
            try:
                vals = [float(gs[a][b]) for a in ("g0", "gt") for b in ("mean", "min", "max")]
                if not all(math.isfinite(v) and 0.0 <= v <= 1.0 for v in vals):
                    q.append("gate_stats outside [0, 1] or not finite")
                if not all(gs[a]["min"] <= gs[a]["mean"] <= gs[a]["max"] for a in ("g0", "gt")):
                    q.append("gate_stats min <= mean <= max violated")
            except Exception:      # noqa: BLE001
                q.append(f"gate_stats {gs!r}")
        sp = splits[m["fold"]]
        if (m["n_train"], m["n_val"], m["n_test"]) != (len(sp.train), len(sp.val), len(sp.test)):
            q.append(f"n_train/n_val/n_test {m['n_train']}/{m['n_val']}/{m['n_test']}")
        if not np.array_equal(part, sp.part(N_EPISODES)):
            q.append("part array differs from rq3_data.make_split")
        if not (isinstance(m["train_time_s"], (int, float)) and math.isfinite(m["train_time_s"])
                and m["train_time_s"] >= 0):
            q.append("train_time_s")
        if m["seed_int"] != RT.seed_int(m["seed"], m["fold"], C):
            q.append(f"seed_int {m['seed_int']!r} != rq3_train.seed_int(seed, fold, {C})")
        if m["device"] != "cuda":
            q.append(f"device {m['device']!r} (the training runs on a GPU only)")
        problems += [f"{i}: {x}" for x in q]
        metas[i] = m
        parts[i] = part
        for dct, key in ((code_shas, "code_sha"), (gpus, "gpu_name"), (commits, "commit"),
                         (torch_versions, "torch_version"), (n_params, "n_params")):
            dct[m[key]] = dct.get(m[key], 0) + 1
    if len(code_shas) != 1:
        problems.append(f"{len(code_shas)} different code_sha values")
    if len(gpus) != 1:
        problems.append(f"{len(gpus)} different gpu_name values")
    if len(torch_versions) != 1:
        problems.append(f"{len(torch_versions)} different torch_version values")
    if len(n_params) != 1:
        # plan section 3: GF6 and GF7 have the same parameter count; GF4 has the same parameter shapes
        problems.append(f"{len(n_params)} different n_params values (GF4, GF6 and GF7 must be equal)")
    info["code_sha"] = code_shas
    info["gpu_name"] = gpus
    info["commits"] = commits
    info["torch_version"] = torch_versions
    info["n_params"] = {str(k): v for k, v in n_params.items()}

    # labels: one y_fit_sha per (labels, fold, seed); perm / bern differ from true; recomputed from fit_labels_v4
    lab = {}
    for i, m in metas.items():
        lab.setdefault((m["labels"], m["fold"], m["seed"]), set()).add(m["y_fit_sha"])
    n_bad_shared = 0
    for k, v in lab.items():
        if len(v) != 1:
            n_bad_shared += 1
            problems.append(f"y_fit_sha not unique for {k}: {len(v)} values")
    n_same_true, n_recomp_bad = 0, 0
    for (labels, f, s), v in sorted(lab.items()):
        if len(v) != 1:
            continue
        y = V4.fit_labels_v4(d, splits[f], labels, s)
        if V4.y_fit_sha(y) != next(iter(v)):
            n_recomp_bad += 1
            problems.append(f"y_fit_sha of {(labels, f, s)} differs from v4_train.fit_labels_v4 recomputed")
        if labels != "true" and ("true", f, s) in lab and v == lab[("true", f, s)]:
            n_same_true += 1
            problems.append(f"y_fit_sha of {(labels, f, s)} equals the true-label hash")
    info["labels"] = dict(groups_checked=len(lab), not_unique=n_bad_shared, equal_to_true=n_same_true,
                          recomputed_mismatch=n_recomp_bad,
                          fits_per_group=sorted({sum(1 for m in metas.values() if (m["labels"], m["fold"], m["seed"]) == k)
                                                 for k in lab}))
    if mode == "formal" and info["labels"]["fits_per_group"] != [len(GROUPS) * len(CFGS)]:
        problems.append(f"fits per (labels, fold, seed) {info['labels']['fits_per_group']}, expected [12]")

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
        info[name] = dict(sha256=sha256(p), flags=[dict(name=a, passed=b) for a, b in fl],
                          all_passed=bool(fl) and all(b for _, b in fl))
        if not fl:
            problems.append(f"{name}: no pass flag found")
        elif not all(b for _, b in fl):
            problems.append(f"{name}: failed flag(s) {[a for a, b in fl if not b][:5]}")

    # the self-test of this program, with the current file
    if require_selftest:
        st = out_dir_of(SELFTEST_RUN) / "eval_selftest.json"
        cur = sha256(Path(__file__))
        if not st.exists():
            problems.append("eval_selftest.json missing (run gf_eval.py --selftest first)")
            info["selftest"] = None
        else:
            sj = json.loads(st.read_text())
            info["selftest"] = dict(all_passed=sj.get("all_passed"), gf_eval_sha256=sj.get("gf_eval_sha256"),
                                    commit=sj.get("commit"), finished_at=sj.get("finished_at"),
                                    n_tests=len(sj.get("tests", {})))
            if sj.get("all_passed") is not True:
                problems.append("eval_selftest.json: not all passed")
            if sj.get("gf_eval_sha256") != cur:
                problems.append("eval_selftest.json was written by another version of gf_eval.py")
        info["gf_eval_sha256"] = cur
    info["problems"] = problems
    if problems:
        raise GateFailed(problems)
    info["settings"] = R["settings"]
    info["n_fits"] = len(metas)
    return dict(info=info, metas=metas, parts=parts, run_json=R)


def check_scores(metas: dict, rdir: Path, d: RD.Data) -> tuple:
    """Read every per-call score array (after the gate) and check its structure: NaN exactly at call index >= L,
    finite values in [0, 1] elsewhere. No metric is computed here."""
    pcs, bad = {}, []
    valid = np.arange(C)[None, :] < np.minimum(d.L, C)[:, None]
    for i in metas:
        x = read_percall(rdir / "fits" / f"{i}.npz")
        if x.shape != (N_EPISODES, C) or x.dtype != np.float32:
            bad.append(f"{i}: percall {x.shape} {x.dtype}")
            continue
        if not np.array_equal(np.isnan(x), ~valid):
            bad.append(f"{i}: NaN pattern differs from the episode lengths")
        v = x[valid]
        if not (np.isfinite(v).all() and (v >= 0).all() and (v <= 1).all()):
            bad.append(f"{i}: per-call scores not finite or outside [0, 1]")
        pcs[i] = x
    return pcs, bad


# ----------------------------------------------------------------------------------------------------------------
# selection, out-of-fold scores, pair values, statistics
def select(metas: dict) -> pd.DataFrame:
    by = {}
    for m in metas.values():
        by.setdefault((m["labels"], m["group"], m["fold"], m["seed"]), {})[m["cfg"]] = m
    rows = []
    for k in sorted(by, key=lambda k: (LABELS.index(k[0]), GROUPS.index(k[1]), k[2], k[3])):
        v = by[k]
        if set(v) != set(CFGS):
            continue                                    # incomplete grid (allowed only in --allow-incomplete)
        best = min(CFGS, key=lambda c: (v[c]["val_loss"], c))
        m = v[best]
        gs = m["gate_stats"] or {}
        r = dict(labels=k[0], group=k[1], fold=k[2], seed=k[3], cfg=best, id=m["id"], val_loss=m["val_loss"])
        for c in CFGS:
            r[f"val_loss_{c}"] = v[c]["val_loss"]
        r.update(best_epoch=m["best_epoch"], epochs_run=m["epochs_run"])
        for a in ("g0", "gt"):
            for b in ("mean", "min", "max"):
                r[f"{a}_{b}"] = gs[a][b] if a in gs else np.nan
        rows.append(r)
    return pd.DataFrame(rows)


def select_check(metas: dict, sel: pd.DataFrame) -> bool:
    """Second implementation of the selection rule (sort by loss then name, first row) on the same metas."""
    df = pd.DataFrame([dict(labels=m["labels"], group=m["group"], fold=m["fold"], seed=m["seed"], cfg=m["cfg"],
                            v=m["val_loss"]) for m in metas.values()])
    n = df.groupby(["labels", "group", "fold", "seed"]).cfg.transform("size")
    df = df[n == len(CFGS)]
    first = df.sort_values(["v", "cfg"]).groupby(["labels", "group", "fold", "seed"]).head(1)
    a = {(r.labels, r.group, r.fold, r.seed): r.cfg for r in first.itertuples()}
    b = {(r.labels, r.group, r.fold, r.seed): r.cfg for r in sel.itertuples()}
    return a == b


def oof_scores(sel: pd.DataFrame, pcs: dict, parts: dict, d: RD.Data) -> tuple:
    """{(labels, group): (3, N) float64} for every (labels, group) with all 15 selected models; coverage info."""
    out, cov = {}, {}
    for (lab, g), df in sel.groupby(["labels", "group"]):
        if len(df) != len(FOLDS) * len(SEEDS):
            continue
        sc = np.full((len(SEEDS), N_EPISODES), np.nan)
        n = np.zeros((len(SEEDS), N_EPISODES), int)
        for r in df.itertuples():
            te = np.flatnonzero(parts[r.id] == PART_TEST)
            assert np.all(d.fold[te] == r.fold), f"{r.id}: test part is not the episodes of test fold {r.fold}"
            si = SEEDS.index(r.seed)
            assert np.isnan(sc[si, te]).all(), f"{r.id}: an episode got a second test score"
            sc[si, te] = RT.running_max_at(pcs[r.id][te], C)
            n[si, te] += 1
        assert (n == 1).all(), f"{lab} {g}: not exactly one score per episode and seed"
        assert np.isfinite(sc).all(), f"{lab} {g}: an episode has no OOF score"
        out[(lab, g)] = sc
        cov[f"{lab}.{g}"] = dict(n_models=len(df), episodes_with_one_score_per_seed=int((n == 1).all(0).sum()))
    return out, cov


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
                          success_runs_to_c=bool((d.n_calls[self.s_rows] >= C).all()),
                          both_ends_found=True)
        self.check["passed"] = bool(len(P) == N_PAIRS and P.n_cells == N_SCENES_PAIRS and P.n_tasks == N_TASKS
                                    and all(v for k, v in self.check.items() if isinstance(v, bool)))
        assert self.check["passed"], f"pair check failed: {self.check}"

    def values(self, sc: np.ndarray) -> np.ndarray:
        """(3, n_pairs) per-seed pair values (comp.pairs.pair_value_matrix, tol 1e-6)."""
        return CP.pair_value_matrix([dict(zip(self.keys, x.tolist())) for x in sc], self.P, TOL)

    def stat(self, v: np.ndarray) -> dict:
        v = np.asarray(v, float)
        assert v.shape == (len(self.P),)
        if not np.isfinite(v).all():
            return dict(estimate=np.nan, ci_lo=np.nan, ci_hi=np.nan)
        bt = CP.bootstrap_distribution(v, self.P, "init")
        lo, hi = CP.percentile_ci(bt, 0.95)
        return dict(estimate=float(v.mean()), ci_lo=lo, ci_hi=hi)


def judge(perm_x_lo, perm_y_lo, perm_d_lo, perm_d_hi, lo, hi) -> dict:
    """Control rule and reading rule of plan section 7 (unrounded values)."""
    vals = [fnum(x) for x in (perm_x_lo, perm_y_lo, perm_d_lo, perm_d_hi)]
    if not all(math.isfinite(x) for x in vals):
        return dict(level_ok=None, diff_ok=None, control_pass=False, reading="not judged")
    level_ok = bool(vals[0] <= 0.5 and vals[1] <= 0.5)
    diff_ok = bool(vals[2] <= 0.0 <= vals[3])
    cp = level_ok and diff_ok
    if not cp:
        w = "not judged"
    elif lo > 0:
        w = "higher"
    elif hi < 0:
        w = "lower"
    else:
        w = "cannot be distinguished"
    return dict(level_ok=level_ok, diff_ok=diff_ok, control_pass=cp, reading=w)


def bern_diagnostic(perm: dict, bern: dict | None) -> str:
    """Plan section 7 / PLAN_1223_V4 section 3.5 point 2, for a group whose perm level condition fails."""
    if bern is None or not math.isfinite(fnum(bern.get("estimate"))):
        return "bern not complete: diagnostic not possible"
    raised = bern["ci_lo"] > 0.5 or bern["estimate"] >= perm["ci_lo"]
    return BERN_RAISED if raised else BERN_LEAK


def phase1_check(MP_stats: dict, official: dict) -> dict:
    rows, worst = {}, 0.0
    for g in PHASE1:
        s, o = MP_stats[g], official[g]
        dd = max(abs(s["estimate"] - o["point"]), abs(s["ci_lo"] - o["lo95"]), abs(s["ci_hi"] - o["hi95"]))
        if not math.isfinite(dd):
            dd = float("inf")
        worst = max(worst, dd)
        rows[OFFICIAL_IDS[g]] = dict(group=g, point=s["estimate"], lo95=s["ci_lo"], hi95=s["ci_hi"],
                                     official_point=o["point"], official_lo95=o["lo95"], official_hi95=o["hi95"],
                                     max_abs_diff=dd)
    return dict(rows=rows, max_abs_diff=worst, tol=PHASE1_TOL, passed=bool(worst <= PHASE1_TOL))


def read_official() -> dict:
    p = repo_root() / "complementarity" / "results" / "09_phase2_summary" / "official_table.csv"
    off = pd.read_csv(p, float_precision="round_trip").set_index("id")
    out = {}
    for g, oid in OFFICIAL_IDS.items():
        r = off.loc[oid]
        assert int(r.cutoff_calls) == C and r.pairing == "within-scene" and int(r.n_pairs) == N_PAIRS, oid
        out[g] = dict(point=float(r.point), lo95=float(r.lo95), hi95=float(r.hi95))
    return out


def build_contrasts(M: dict, MP: dict | None, PR: Pairs, stats: dict, phase1_ok: bool, perm_complete: bool) -> tuple:
    """contrasts.csv rows and the control details. M: {(labels, group): seed-mean pair values}; MP: {M4/M6/M7:
    seed-mean pair values of the phase-1 models} or None; stats: {(labels, group): stat dict} of the GF groups."""
    rows, controls = [], {}
    base = dict(n_pairs=len(PR.P), n_cells=PR.P.n_cells, n_tasks=PR.P.n_tasks)
    for lab in LABELS:
        for cid, x, y, role in C_CONTRASTS:
            if (lab, x) not in M or (lab, y) not in M:
                if lab == "true":
                    raise AssertionError("true-label groups missing")
                continue
            st = PR.stat(M[(lab, x)] - M[(lab, y)])
            r = dict(id=cid, labels=lab, contrast=f"{x} - {y}", **st, **base, level_ok="", diff_ok="",
                     control_pass="", note="")
            if lab == "true":
                r["role"] = role
                ctl = dict(contrast=f"{x} - {y}", role=role)
                if not perm_complete or ("perm", x) not in M or ("perm", y) not in M:
                    j = dict(level_ok=None, diff_ok=None, control_pass=False, reading="not judged")
                    r["note"] = "control not complete"
                    ctl.update(j, reasons=["control not complete"])
                else:
                    px, py = stats[("perm", x)], stats[("perm", y)]
                    pd_ = PR.stat(M[("perm", x)] - M[("perm", y)])
                    j = judge(px["ci_lo"], py["ci_lo"], pd_["ci_lo"], pd_["ci_hi"], st["ci_lo"], st["ci_hi"])
                    reasons = []
                    if not px["ci_lo"] <= 0.5:
                        reasons.append(f"level condition: perm {x} ci_lo {px['ci_lo']!r} > 0.5")
                    if not py["ci_lo"] <= 0.5:
                        reasons.append(f"level condition: perm {y} ci_lo {py['ci_lo']!r} > 0.5")
                    if not j["diff_ok"]:
                        reasons.append(f"difference condition: perm {x} - {y} interval [{pd_['ci_lo']!r}, "
                                       f"{pd_['ci_hi']!r}] does not contain 0")
                    diag = {}
                    for g, s_ in ((x, px), (y, py)):
                        if not s_["ci_lo"] <= 0.5:
                            diag[g] = bern_diagnostic(s_, stats.get(("bern", g)))
                    ctl.update(j, perm_x_ci_lo=px["ci_lo"], perm_y_ci_lo=py["ci_lo"], perm_diff=pd_,
                               reasons=reasons, bern_diagnostic=diag)
                    notes = list(reasons) + [f"bern diagnostic {g}: {v}" for g, v in diag.items()]
                    r["note"] = "; ".join(notes)
                r.update(level_ok=j["level_ok"], diff_ok=j["diff_ok"], control_pass=j["control_pass"],
                         reading_en=j["reading"], reading_zh=WORD_ZH[j["reading"]])
                controls[cid] = ctl
            else:
                r.update(role="control", reading_en="control", reading_zh=WORD_ZH["control"])
            rows.append(r)
    for cid, txt in D_CONTRASTS:
        if MP is None or not phase1_ok or ("true", "GF7") not in M:
            st = dict(estimate=np.nan, ci_lo=np.nan, ci_hi=np.nan)
            note = "missing data: phase-1 reproduction check failed" if not phase1_ok else "missing data"
        else:
            g4, g6, g7 = M[("true", "GF4")], M[("true", "GF6")], M[("true", "GF7")]
            v = {"D1": g7 - MP["M4"], "D2": g7 - MP["M7"], "D3": g6 - MP["M6"],
                 "D4": (g7 - g6) - (MP["M7"] - MP["M6"]), "D5": g4 - MP["M4"]}[cid]
            st = PR.stat(v)
            note = "phase-1 models: different parameter count, input width and possibly training device; no label control"
        rows.append(dict(id=cid, labels="true", contrast=txt, role="descriptive", **st, **base, level_ok="",
                         diff_ok="", control_pass="", reading_zh=WORD_ZH["descriptive only"],
                         reading_en="descriptive only", note=note))
    cols = ["id", "labels", "contrast", "role", "estimate", "ci_lo", "ci_hi", "n_pairs", "n_cells", "n_tasks",
            "level_ok", "diff_ok", "control_pass", "reading_zh", "reading_en", "note"]
    return pd.DataFrame(rows)[cols], controls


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
    """Modes of earlier invocations that passed the completeness gate (so scores were read), whether they then
    completed or failed later. A formal evaluation after any of them is a rerun and needs --rerun-reason."""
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
             odir: Path | None = None, require_selftest: bool = True, official: dict | None = None) -> dict:
    """mode 'formal' (--require-complete) or 'incomplete' (--allow-incomplete). Returns a summary dict. Raises
    Refused / GateFailed / other exceptions; every invocation writes one line to eval_log.txt."""
    t0 = time.time()
    rdir = Path(rdir) if rdir else run_dir_of(run)
    odir = Path(odir) if odir else out_dir_of(run)
    odir.mkdir(parents=True, exist_ok=True)
    moved = None
    try:
        if run == SELFTEST_RUN and require_selftest:
            raise Refused("the self-test run is evaluated only inside --selftest")
        done = evaluated_modes(odir)
        if mode == "formal" and "formal" in done and not rerun_reason:
            raise Refused("a formal evaluation of this run already passed the gate (completed or failed later); "
                          "give --rerun-reason to repeat it")
        if mode == "incomplete":
            if "formal" in done:
                raise Refused("a formal evaluation of this run exists; --allow-incomplete is not used after it")
            if all((rdir / "fits" / f"{i}.npz").exists() for i in expected_ids()):
                raise Refused("all 540 fits exist: use --require-complete")
        d = RD.load_dataset()
        assert d.N == N_EPISODES
        splits = {f: RD.make_split(d, f) for f in FOLDS}
        def report(stage, problems):
            (odir / "gate_report.json").write_text(json.dumps(dict(
                time=taipei_now(), run=run, mode=mode, stage=stage, passed=False,
                problems=[sanitize(p) for p in problems]), indent=1))

        try:
            G = gate(run, rdir, odir, d, splits, mode, require_selftest)
        except GateFailed as e:
            report("completeness gate (no score read)", e.problems)
            raise
        log_line(odir, mode, argv, GATE_PASSED, rerun_reason)
        # score structure: after the gate, before any earlier output is moved and before any metric
        pcs, bad = check_scores(G["metas"], rdir, d)
        if bad:
            probs = [f"score structure: {b}" for b in bad]
            report("score structure (after the gate; no metric computed; earlier outputs not moved)", probs)
            raise GateFailed(probs)
        moved = move_previous(odir)
        if moved:
            log_line(odir, mode, argv, f"note: earlier outputs moved to {moved}", rerun_reason)
        res = _evaluate_after_gate(run, mode, G, pcs, d, splits, rdir, odir, official)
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


def _evaluate_after_gate(run, mode, G, pcs, d, splits, rdir, odir, official) -> dict:
    from comp import v3
    metas, parts = G["metas"], G["parts"]
    assert set(pcs) == set(metas), "score arrays and metas differ"
    sel = select(metas)
    sel_ok = select_check(metas, sel)
    assert sel_ok, "selection not reproduced by the second implementation"
    complete_labels = [lab for lab in LABELS
                       if sum(1 for m in metas.values() if m["labels"] == lab) == N_FITS // len(LABELS)]
    if mode == "formal":
        assert complete_labels == list(LABELS) and len(sel) == N_SELECTED, "formal: incomplete after the gate"
    assert "true" in complete_labels, "the 180 true-label fits are needed"
    sel = sel[sel.labels.isin(complete_labels)].reset_index(drop=True)
    S, cov = oof_scores(sel, pcs, parts, d)
    assert set(S) == {(lab, g) for lab in complete_labels for g in GROUPS}, sorted(S)

    # phase-1 models
    ep = v3.episodes()
    assert np.array_equal(ep.key.to_numpy().astype(str), d.keys.astype(str)), "phase-1 episode order differs"
    SP = {g: v3.oof(g, C) for g in PHASE1}
    for g in PHASE1:
        assert SP[g].shape == (len(SEEDS), N_EPISODES) and np.isfinite(SP[g]).all(), g

    PR = Pairs(d)
    V = {k: PR.values(sc) for k, sc in S.items()}                    # (3, 815) per seed
    M = {k: v.mean(0) for k, v in V.items()}                          # seed mean per pair
    VP = {g: PR.values(SP[g]) for g in PHASE1}
    MPv = {g: v.mean(0) for g, v in VP.items()}
    official = official or read_official()
    stats = {k: PR.stat(M[k]) for k in M}
    pstats = {g: PR.stat(MPv[g]) for g in PHASE1}
    p1 = phase1_check(pstats, official)

    # metrics.csv
    mrows = []
    base = dict(n_pairs=len(PR.P), n_cells=PR.P.n_cells, n_tasks=PR.P.n_tasks)
    for lab in LABELS:
        for g in GROUPS:
            if (lab, g) not in M:
                continue
            ps = [float(x.mean()) for x in V[(lab, g)]]
            mrows.append(dict(labels=lab, source="gf", group=g, **stats[(lab, g)], **base, seed0=ps[0], seed1=ps[1],
                              seed2=ps[2], sd_seeds=float(np.std(ps, ddof=1)),
                              role="estimate" if lab == "true" else "control"))
    for g in PHASE1:
        ps = [float(x.mean()) for x in VP[g]]
        st = pstats[g] if p1["passed"] else dict(estimate=np.nan, ci_lo=np.nan, ci_hi=np.nan)
        if not p1["passed"]:
            ps = [np.nan] * 3
        mrows.append(dict(labels="true", source="phase1", group=g, **st, **base, seed0=ps[0], seed1=ps[1], seed2=ps[2],
                          sd_seeds=float(np.std(ps, ddof=1)) if p1["passed"] else np.nan, role="descriptive"))
    metrics = pd.DataFrame(mrows)
    # plan section 7: "not judged" when a control condition fails or the perm training is incomplete; bern is only a
    # diagnostic, so a missing bern does not stop the reading (in either mode)
    perm_complete = "perm" in complete_labels
    con, controls = build_contrasts(M, MPv if p1["passed"] else None, PR, stats, p1["passed"], perm_complete)

    # bern diagnostic (per group whose perm level condition fails)
    diag = {}
    if "perm" in complete_labels:
        for g in GROUPS:
            ps_ = stats[("perm", g)]
            if not ps_["ci_lo"] <= 0.5:
                b = stats.get(("bern", g))
                diag[g] = dict(perm_ci_lo=ps_["ci_lo"], bern_estimate=None if b is None else b["estimate"],
                               bern_ci_lo=None if b is None else b["ci_lo"], result=bern_diagnostic(ps_, b))
        bern_diag = dict(groups=diag, statement=("no level condition fails: the diagnostic is not needed" if not diag
                                                 else "see groups"))
    else:
        bern_diag = dict(groups={}, statement="perm not complete: level conditions not available")

    # ---------------------------------------------------------------- files
    sel_ids = set(sel.id)
    frows = []
    for i in expected_ids():
        if i not in metas:
            continue
        m = metas[i]
        frows.append(dict(id=i, run=m["run"], labels=m["labels"], group=m["group"], fold=m["fold"], seed=m["seed"],
                          cfg=m["cfg"], lr=m["lr"], wd=m["wd"], gpu_name=m["gpu_name"], best_epoch=m["best_epoch"],
                          epochs_run=m["epochs_run"], val_loss=m["val_loss"], selected=int(i in sel_ids),
                          train_time_s=m["train_time_s"], status=m["status"], y_fit_sha=m["y_fit_sha"],
                          n_params=m["n_params"], finished_at=m["finished_at"]))
    fits = pd.DataFrame(frows)
    FF = "%.17g"
    fits.to_csv(odir / "fits.csv", index=False, float_format=FF)
    sel.to_csv(odir / "selected.csv", index=False, float_format=FF)
    gcols = ["labels", "group", "fold", "seed", "cfg", "g0_mean", "g0_min", "g0_max", "gt_mean", "gt_min", "gt_max"]
    sel[gcols].to_csv(odir / "gate_stats.csv", index=False, float_format=FF)
    gz = dict(method="gzip", mtime=0)
    orows = []
    for (lab, g), sc in sorted(S.items(), key=lambda kv: (LABELS.index(kv[0][0]), GROUPS.index(kv[0][1]))):
        for si, s in enumerate(SEEDS):
            orows.append(pd.DataFrame(dict(labels=lab, group=g, seed=s, row=np.arange(N_EPISODES), score=sc[si])))
    for g in PHASE1:
        for si, s in enumerate(SEEDS):
            orows.append(pd.DataFrame(dict(labels="true", group=g, seed=s, row=np.arange(N_EPISODES), score=SP[g][si])))
    oof = pd.concat(orows, ignore_index=True)
    oof.to_csv(odir / "oof_scores.csv.gz", index=False, float_format=FF, compression=gz)
    o2 = pd.read_csv(odir / "oof_scores.csv.gz", float_precision="round_trip")
    assert np.array_equal(o2.score.to_numpy(), oof.score.to_numpy()), "oof_scores round trip"
    bcols = {}
    for (lab, g), v in sorted(V.items(), key=lambda kv: (LABELS.index(kv[0][0]), GROUPS.index(kv[0][1]))):
        for si, s in enumerate(SEEDS):
            bcols[f"{lab}.{g}.s{s}"] = v[si]
    for g in PHASE1:
        for si, s in enumerate(SEEDS):
            bcols[f"phase1.{g}.s{s}"] = VP[g][si]
    bp = pd.DataFrame(dict(pair_id=[CP.pair_id(f, s) for f, s in zip(PR.P.f_key, PR.P.s_key)], scene=PR.P.gi,
                           task=PR.P.task, f_row=PR.f_rows, s_row=PR.s_rows, **bcols))
    bp.to_csv(odir / "by_pair.csv.gz", index=False, float_format=FF, compression=gz)
    metrics.to_csv(odir / "metrics.csv", index=False, float_format=FF)
    con.to_csv(odir / "contrasts.csv", index=False, float_format=FF)
    pt = None
    for g in GROUPS:
        t = CP.per_task(M[("true", g)], PR.P).rename(columns={"share": f"{g}_mean_pair_value"})
        pt = t if pt is None else pt.merge(t, on=["task", "n_pairs", "n_cells"])
    pt.to_csv(odir / "per_task.csv", index=False, float_format=FF)

    # checks.json
    missing = G["info"]["missing_by_labels"]
    checks = dict(
        status=STATUS, mode=mode, run=run,
        completeness_gate=dict(passed=True, **{k: v for k, v in G["info"].items()
                                               if k not in ("problems", "settings", "precheck.json", "unit_tests.json")}),
        precheck=G["info"].get("precheck.json"), unit_tests=G["info"].get("unit_tests.json"),
        score_structure=dict(passed=True, fits_read=len(pcs)),
        pairs=PR.check,
        split_and_labels=dict(parts_equal_make_split=True, labels=G["info"]["labels"],
                              n_train_val_test={f: [len(splits[f].train), len(splits[f].val), len(splits[f].test)]
                                                for f in FOLDS}),
        selection=dict(reproduced=sel_ok, n_selected=len(sel), rule="lowest val_loss, ties by smallest cfg name"),
        oof_coverage=cov,
        phase1_reproduction=p1,
        code_sha=G["info"]["code_sha"], gpu_model=G["info"]["gpu_name"],
        controls=controls, bern_diagnostic=bern_diag,
        train_time_s_total=float(fits.train_time_s.sum()),
        counts=dict(fits=len(fits), selected=len(sel), complete_labels=complete_labels, missing_by_labels=missing,
                    fits_by_labels_group={f"{a}.{b}": int(n) for (a, b), n in
                                          fits.groupby(["labels", "group"]).size().items()},
                    gate_changed_true={g: {k: int(sum(1 for m in metas.values() if m["group"] == g and
                                                      (m["gate_changed"] or {}).get(k) is True))
                                           for k in ("gate0", "gatet")} for g in IMAGE_GROUPS},
                    n_params_by_group={g: sorted({m["n_params"] for m in metas.values() if m["group"] == g})
                                       for g in GROUPS}),
        settings=dict(c=C, tol=TOL, n_boot=N_BOOT, boot_seed=BOOT_SEED, boot_scheme="init", level=0.95))
    (odir / "checks.json").write_text(json.dumps(checks, indent=1, default=_json_default))

    # tables_zh.md
    (odir / "tables_zh.md").write_text(tables_zh(metrics, con, mode, missing, p1["passed"]))

    # privacy scan of the outputs written so far
    scan = privacy_scan(odir)
    if not scan["passed"]:
        raise RuntimeError(f"privacy scan failed in {scan['files']}")

    # manifest
    R = G["run_json"]
    files = {}
    for n in OUTPUT_FILES:
        p = odir / n
        if p.exists() and n != "manifest.json":
            files[n] = sha256(p)
    for n in ("precheck.json", "unit_tests.json"):
        if (odir / n).exists():
            files[n] = sha256(odir / n)
    man = dict(item="Gated fusion supplement (c = 25): GF4, GF6, GF7", status=STATUS,
               spec="docs/plan/PLAN_GATED_FUSION.md sections 5-8", run=run, mode=mode,
               fit_code_commit=sorted(G["info"]["commits"]), code_sha=sorted(G["info"]["code_sha"]),
               evaluation_commit=git_head(),
               evaluation_code_sha256=sha256(Path(__file__)),
               evaluation_code_clean=git_file_clean("complementarity/scripts/gf_eval.py"),
               dataset_sha256=R["settings"]["dataset_sha256"], vis_sha256=R["settings"]["vis_sha256"],
               settings=R["settings"], config_sha=R["config_sha"],
               counts=dict(fits=len(fits), selected=len(sel), pairs=len(PR.P), scenes=PR.P.n_cells,
                           tasks=PR.P.n_tasks, missing_by_labels=missing),
               gpu_model=sorted(G["info"]["gpu_name"]), train_time_s_total=float(fits.train_time_s.sum()),
               official_table="complementarity/results/09_phase2_summary/official_table.csv",
               official_rows=OFFICIAL_IDS, privacy_scan=scan["passed"], files=files, evaluated_at=taipei_now())
    (odir / "manifest.json").write_text(json.dumps(man, indent=1, default=_json_default))
    scan2 = privacy_scan(odir)
    if not scan2["passed"]:
        raise RuntimeError(f"privacy scan failed in {scan2['files']}")
    return dict(metrics=metrics, contrasts=con, controls=controls, phase1=p1, selected=sel, S=S, M=M, MP=MPv,
                n_fits=len(fits))


def _json_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (set, tuple)):
        return list(o)
    return str(o)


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


def tables_zh(metrics: pd.DataFrame, con: pd.DataFrame, mode: str, missing: dict, phase1_ok: bool) -> str:
    L = []
    if mode != "formal" or any(missing.values()):
        miss = sum(missing.values())
        incomplete = [lab for lab in LABELS if missing[lab]]
        head = (f"**未完成：缺 {miss} 次訓練（true {missing['true']}、perm {missing['perm']}、bern {missing['bern']}）；"
                f"未完成的標籤做法：{'、'.join(incomplete) if incomplete else '無'}（表中標為未完成）。")
        if missing["perm"]:
            head += "perm 未完成，對照未完成，所有 C 比較暫不判定。**"
        else:
            head += ("perm 已完成，C 比較依 perm 的負對照與讀法判定；bern 未完成，"
                     "水準條件未成立時無法做 Bernoulli 診斷。**" if missing["bern"] else "**")
        L.append(head)
        L.append("")
    L += ["# Gated fusion 補充實驗：結果表（自動產生）", "",
          "凍結後追加的探索性補充（`docs/plan/PLAN_GATED_FUSION.md`）。截點 c = 25；815 對、151 個場景、10 個任務。"
          "AUROC 與差值都 ×100，保留一位小數，各自由未四捨五入的值四捨五入一次；方括號是 95% percentile 區間"
          "（任務內以場景為單位重抽 2,000 次，所有比較共用同一組權重）。三個 training seed 先逐對平均，再對配對平均。", "",
          "## 表 1　三組的同場景 AUROC（×100）", "",
          "| 組別 | 兩個影像欄位 | true | perm（置換標籤） | bern（Bernoulli 標籤） |", "|---|---|---|---|---|"]
    slots = {"GF4": "無（兩欄為零）", "GF6": "V0、V0", "GF7": "V0、Vt"}
    mm = {(r.labels, r.source, r.group): r for r in metrics.itertuples()}

    def cell(lab, src, g):
        r = mm.get((lab, src, g))
        if r is None:
            return "未完成"
        if not math.isfinite(fnum(r.estimate)):
            return "缺資料"
        return f"{pts(r.estimate)} {ci_txt(r.ci_lo, r.ci_hi)}"

    for g in GROUPS:
        L.append(f"| {g} | {slots[g]} | {cell('true', 'gf', g)} | {cell('perm', 'gf', g)} | {cell('bern', 'gf', g)} |")
    p1txt = {"M4": "無影像（A + P）", "M6": "V0、V0", "M7": "V0、Vt"}
    for g in PHASE1:
        L.append(f"| {g}（第一階段，僅描述） | {p1txt[g]} | {cell('true', 'phase1', g)} | — | — |")
    if not phase1_ok:
        L += ["", "第一階段 M4、M6、M7 的重算與正式結果表不一致，D1–D5 與第一階段的列標為缺資料。"]
    L += ["", "## 表 2　比較（差值，點）", "",
          "| 代號 | 比較 | 標籤 | 地位 | 差值 [95% 區間] | 水準條件 | 差值條件 | 負對照 | 判讀 |",
          "|---|---|---|---|---|---|---|---|---|"]
    role_zh = {"main": "主比較", "exploratory": "探索性", "descriptive": "只描述", "control": "對照"}

    def yn(v):
        if v is True or v == "True":
            return "成立"
        if v is False or v == "False":
            return "未成立"
        return ""

    for r in con.itertuples():
        if math.isfinite(fnum(r.estimate)):
            val = f"{pts(r.estimate)} {ci_txt(r.ci_lo, r.ci_hi)}"
        else:
            val = "缺資料"
        cp = yn(r.control_pass) if r.role in ("main", "exploratory") else ""
        if r.role in ("main", "exploratory") and r.note == "control not complete":
            cp = "未完成"
        L.append(f"| {r.id} | {r.contrast.replace(' - ', ' − ')} | {r.labels} | {role_zh[r.role]} | {val} | "
                 f"{yn(r.level_ok)} | {yn(r.diff_ok)} | {cp} | {r.reading_zh} |")
    L += ["", "主比較只有 C1（GF7 − GF6）；C2（GF7 − GF4）與 C3（GF6 − GF4）是探索性比較；D1–D5 只描述"
          "（第一階段的 M4、M6、M7 沒有對應的置換標籤對照，參數量、LSTM 輸入寬度與訓練裝置也可能不同）；"
          "perm、bern 之下的列是對照。負對照用 perm 判定：該比較兩組在 perm 之下的區間下界都不高於 50，"
          "且 perm 之下的差值區間包含 0；任一條件未成立時記為「暫不判定」，數字照樣列出。「暫不判定」的量不配任何效果動詞。", ""]
    return "\n".join(L)


# ----------------------------------------------------------------------------------------------------------------
# self-test
def selftest() -> bool:
    """Runs the self-test body; an uncaught exception is recorded as a failed test, so eval_selftest.json is always
    written (all_passed false in that case)."""
    t0 = time.time()
    tests = {}
    obase = out_dir_of(SELFTEST_RUN)
    try:
        _selftest_body(tests)
    except Exception as e:     # noqa: BLE001
        tests["uncaught_exception"] = dict(passed=False, error=sanitize(f"{type(e).__name__}: {e}")[:400])
        print(f"FAIL  uncaught_exception  {tests['uncaught_exception']['error']}", flush=True)
    return finish_selftest(tests, t0, obase)


def _selftest_body(tests: dict) -> None:
    import torch
    base = run_dir_of(SELFTEST_RUN)
    obase = out_dir_of(SELFTEST_RUN)
    assert_not_protected(base)
    assert_not_protected(obase)
    assert base.name == SELFTEST_RUN and obase.name == SELFTEST_RUN

    def rec(name, ok, **kw):
        tests[name] = dict(passed=bool(ok), **{k: v for k, v in kw.items()})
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

    for p in (base, obase):
        if p.exists():
            shutil.rmtree(p)
    d = RD.load_dataset()
    splits = {f: RD.make_split(d, f) for f in FOLDS}
    plant = build_synthetic(base, d, splits, torch)
    rec("synthetic_run_built", len(list((base / "fits").glob("*.npz"))) == N_FITS, n_fits=N_FITS)

    def write_side_files(o: Path, precheck_ok=True, unit_ok=True, unit_present=True):
        o.mkdir(parents=True, exist_ok=True)
        (o / "precheck.json").write_text(json.dumps(dict(all_passed=precheck_ok, checks={
            "pairs": dict(passed=True), "sha": dict(passed=precheck_ok)})))
        if unit_present:
            (o / "unit_tests.json").write_text(json.dumps(dict(all_passed=unit_ok, tests={
                "t1": dict(passed=True), "t2": dict(passed=unit_ok, fails_on_bad_input=True)})))

    last_error = [""]

    def run_formal(o: Path, reason=None, mode="formal"):
        """Exit code as main() would give it: 0 completed, EXIT_GATE, EXIT_REFUSED, 1 any other failure."""
        args = ["--run", SELFTEST_RUN, "--require-complete" if mode == "formal" else "--allow-incomplete"]
        if reason:
            args += ["--rerun-reason", reason]
        _SCORE_READS[0] = 0
        last_error[0] = ""
        try:
            r = evaluate(SELFTEST_RUN, mode, args, reason, rdir=base, odir=o, require_selftest=False)
            return 0, r
        except GateFailed:
            return EXIT_GATE, None
        except Refused:
            return EXIT_REFUSED, None
        except Exception as e:     # noqa: BLE001
            last_error[0] = sanitize(f"{type(e).__name__}: {e}")[:300]
            return 1, None

    # 1. full evaluation of the complete synthetic run
    o_main = obase / "formal"
    write_side_files(o_main)
    code, res = run_formal(o_main)
    rec("formal_completes", code == 0 and res is not None, exit=code, error=last_error[0])
    if res is None:
        return
    met = pd.read_csv(o_main / "metrics.csv", float_precision="round_trip")
    con = pd.read_csv(o_main / "contrasts.csv", float_precision="round_trip", keep_default_na=False,
                      na_values=[""])
    mrow = {(r.labels, r.source, r.group): r for r in met.itertuples()}
    crow = {(r.id, r.labels): r for r in con.itertuples()}

    # 2. selection with ties (planted) and second implementation
    sel = pd.read_csv(o_main / "selected.csv")
    got = {(r.labels, r.group, r.fold, r.seed): r.cfg for r in sel.itertuples()}
    rec("selection_planted", got == plant["selected"] and len(got) == N_SELECTED,
        n_ties=plant["n_ties"], n_mismatch=sum(got.get(k) != v for k, v in plant["selected"].items()))
    ind = Independent(base, d)
    rec("selection_second_implementation", ind.selected == got)

    # 3. out-of-fold assembly (each episode scored by its fold's selected model)
    oof = pd.read_csv(o_main / "oof_scores.csv.gz", float_precision="round_trip")
    ok = True
    for (lab, g), sc in ind.oof.items():
        for si, s in enumerate(SEEDS):
            x = oof[(oof.labels == lab) & (oof.group == g) & (oof.seed == s)].sort_values("row").score.to_numpy()
            ok &= len(x) == N_EPISODES and np.array_equal(x, sc[si])
    planted_ok = all(np.array_equal(ind.oof[k], v) for k, v in plant["oof"].items())
    rec("oof_assembly", ok and planted_ok and len(ind.oof) == 9, planted_checked=len(plant["oof"]))

    # 4. planted orderings and ties
    def mclose(key, est, lo, hi, tol=1e-12):
        r = mrow[key]
        return abs(r.estimate - est) <= tol and abs(r.ci_lo - lo) <= tol and abs(r.ci_hi - hi) <= tol

    rec("auroc_1_all_correct", mclose(("true", "gf", "GF7"), 1, 1, 1) and mclose(("true", "gf", "GF4"), 1, 1, 1))
    rec("auroc_0_all_wrong", mclose(("bern", "gf", "GF4"), 0, 0, 0))
    rec("auroc_05_ties_within_tol", mclose(("true", "gf", "GF6"), 0.5, 0.5, 0.5)
        and mclose(("perm", "gf", "GF4"), 0.5, 0.5, 0.5), note="score differences 4.8e-7 count as ties")
    naive = seed_mean_scores_value(ind.oof[("bern", "GF7")], ind)
    rec("seed_mean_before_pair_mean", abs(mrow[("bern", "gf", "GF7")].estimate - 1 / 3) <= 1e-12 and naive == 1.0,
        estimate=mrow[("bern", "gf", "GF7")].estimate, averaging_scores_first=naive)
    r = crow[("C1", "perm")]
    rec("contrast_with_itself_zero", r.estimate == 0 and r.ci_lo == 0 and r.ci_hi == 0,
        note="perm GF7 and perm GF6 have identical scores")

    # 5. every metric and contrast against the second implementation
    worst, wrong_words = 0.0, []
    for key, st in ind.metrics.items():
        r = mrow[key]
        for a in ("estimate", "ci_lo", "ci_hi", "seed0", "seed1", "seed2"):
            worst = max(worst, abs(getattr(r, a) - st[a]))
    for key, st in ind.contrasts.items():
        r = crow[key]
        for a in ("estimate", "ci_lo", "ci_hi"):
            worst = max(worst, abs(getattr(r, a) - st[a]))
        if r.reading_en != st["reading"]:
            wrong_words.append(key)
    rec("metrics_contrasts_second_implementation", worst <= 1e-12 and not wrong_words and
        len(ind.metrics) == len(met) and len(ind.contrasts) == len(con), max_abs_diff=worst, wrong_readings=wrong_words)
    rec("end_to_end_readings", crow[("C1", "true")].reading_zh == "高於" and crow[("C2", "true")].reading_zh == "無法區分"
        and crow[("C3", "true")].reading_zh == "低於" and crow[("C1", "perm")].reading_zh == "對照"
        and crow[("D1", "true")].reading_zh == "僅描述",
        C1=crow[("C1", "true")].reading_en, C2=crow[("C2", "true")].reading_en, C3=crow[("C3", "true")].reading_en)
    r4 = crow[("D4", "true")]
    d4 = ind.contrasts[("D4", "true")]
    rec("d4_per_pair", abs(r4.estimate - d4["estimate"]) <= 1e-12 and abs(r4.ci_lo - d4["ci_lo"]) <= 1e-12
        and abs(r4.ci_hi - d4["ci_hi"]) <= 1e-12, estimate=r4.estimate)
    chk = json.loads((o_main / "checks.json").read_text())
    rec("phase1_reproduced", chk["phase1_reproduction"]["passed"] is True,
        max_abs_diff=chk["phase1_reproduction"]["max_abs_diff"])
    rec("bern_diagnostic_not_needed", chk["bern_diagnostic"]["groups"] == {} and
        chk["bern_diagnostic"]["statement"].startswith("no level condition fails"))
    rec("pairs_815_151_10", chk["pairs"]["passed"] and chk["pairs"]["n_pairs"] == 815)

    # 6. control rule and reading rule on planted rows (each branch)
    cases = [("level_fails_x", (0.51, 0.40, -0.1, 0.1, 0.05, 0.2), "not judged", False, True),
             ("level_fails_y", (0.40, 0.5000001, -0.1, 0.1, 0.05, 0.2), "not judged", False, True),
             ("level_boundary_0.5_ok", (0.5, 0.5, -0.1, 0.1, 0.05, 0.2), "higher", True, True),
             ("difference_fails", (0.40, 0.45, 0.01, 0.1, 0.05, 0.2), "not judged", True, False),
             ("difference_fails_neg", (0.40, 0.45, -0.2, -0.0001, 0.05, 0.2), "not judged", True, False),
             ("difference_boundary_0_ok", (0.40, 0.45, 0.0, 0.1, 0.05, 0.2), "higher", True, True),
             ("higher", (0.40, 0.45, -0.1, 0.1, 0.0001, 0.2), "higher", True, True),
             ("lower", (0.40, 0.45, -0.1, 0.1, -0.3, -0.0001), "lower", True, True),
             ("cannot_be_distinguished", (0.40, 0.45, -0.1, 0.1, 0.0, 0.2), "cannot be distinguished", True, True),
             ("cannot_be_distinguished_hi0", (0.40, 0.45, -0.1, 0.1, -0.2, 0.0), "cannot be distinguished", True,
              True),
             ("control_missing", (np.nan, 0.45, -0.1, 0.1, 0.05, 0.2), "not judged", None, None)]
    bad = []
    for name, args, w, lv, df in cases:
        j = judge(*args)
        if j["reading"] != w or j["level_ok"] != lv or j["diff_ok"] != df or WORD_ZH[j["reading"]] is None:
            bad.append(name)
        if ind_judge(*args) != w:
            bad.append(name + " (second implementation)")
    rec("control_and_reading_rule_branches", not bad, failed=bad, n_cases=len(cases))
    bd = [bern_diagnostic(dict(ci_lo=0.55), dict(estimate=0.6, ci_lo=0.52)) == BERN_RAISED,
          bern_diagnostic(dict(ci_lo=0.55), dict(estimate=0.56, ci_lo=0.45)) == BERN_RAISED,
          bern_diagnostic(dict(ci_lo=0.55), dict(estimate=0.55, ci_lo=0.45)) == BERN_RAISED,
          bern_diagnostic(dict(ci_lo=0.55), dict(estimate=0.50, ci_lo=0.45)) == BERN_LEAK,
          bern_diagnostic(dict(ci_lo=0.55), None).startswith("bern not complete")]
    rec("bern_diagnostic_branches", all(bd), results=bd)
    # contrast table with a failing level condition (built from the synthetic values with a planted perm level)
    PR = Pairs(d)
    M = res["M"]
    st_ = {k: PR.stat(v) for k, v in M.items()}
    st_[("perm", "GF7")] = dict(st_[("perm", "GF7")], ci_lo=0.53)
    st_[("bern", "GF7")] = dict(estimate=0.40, ci_lo=0.35, ci_hi=0.45)
    cdf, ctl = build_contrasts(M, res["MP"], PR, st_, True, True)
    c1 = cdf[(cdf.id == "C1") & (cdf.labels == "true")].iloc[0]
    rec("level_failure_in_table", c1.reading_zh == "暫不判定" and c1.control_pass in (False,) and
        "level condition" in c1.note and BERN_LEAK in c1.note and ctl["C3"]["control_pass"] is True,
        note=c1.note[:200])
    # phase-1 mismatch: D rows become missing data
    off = read_official()
    off_bad = {g: dict(v) for g, v in off.items()}
    off_bad["M6"]["point"] += 1e-8
    pst = {g: PR.stat(res["MP"][g]) for g in PHASE1}
    p_ok, p_bad = phase1_check(pst, off), phase1_check(pst, off_bad)
    cdf2, _ = build_contrasts(M, None, PR, st_, False, True)
    drows = cdf2[cdf2.id.str.startswith("D")]
    rec("phase1_mismatch_marks_D_missing", p_ok["passed"] and not p_bad["passed"] and drows.estimate.isna().all()
        and drows.note.str.startswith("missing data").all() and len(drows) == 5)

    # 7. completeness gate: each failure stops the formal mode before any score is read, and for the reason the case
    #    is named after (the expected problem text must be among the reported problems)
    fdir = base / "fits"
    hold = base / "hold"
    hold.mkdir(exist_ok=True)
    victim = fit_id("true", "GF7", 2, 1, CFGS[1])

    def group_ids(lab, f, s):
        return [fit_id(lab, g, f, s, c) for g in GROUPS for c in CFGS]

    def gate_case(name, mutate, restore, expect, side=None):
        o = obase / f"gate_{name}"
        write_side_files(o, **(side or {}))
        mutate()
        try:
            code, _ = run_formal(o)
            reads = _SCORE_READS[0]
        finally:
            restore()
        rep = json.loads((o / "gate_report.json").read_text()) if (o / "gate_report.json").exists() else {}
        probs = rep.get("problems") or []
        hit = [p for p in probs if expect in p]
        ok = (code == EXIT_GATE and reads == 0 and not (o / "metrics.csv").exists() and bool(hit)
              and str(rep.get("stage", "")).startswith("completeness gate"))
        rec(f"gate_{name}", ok, exit=code, score_reads=reads, expected=expect, n_problems=len(probs),
            matching_problem=(hit or [""])[0][:160], first_problem=(probs or [""])[0][:160], error=last_error[0])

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

    def rewrite_case(ids, changes):
        def mut():
            for i in ids:
                shutil.copy2(fdir / f"{i}.npz", hold / f"{i}.npz")
                rewrite_npz(fdir / f"{i}.npz", meta_changes=changes)
        return mut, move_back(ids)

    # one file missing (stopped by the missing-file check; the per-group count also fails)
    gate_case("missing_fit", move_out([victim]), move_back([victim]), "1 expected fit file(s) missing")
    # a whole (labels, fold, seed) group of 12 files missing: only the missing-file check can stop it
    g_miss = group_ids("bern", 3, 0)
    gate_case("missing_whole_group", move_out(g_miss), move_back(g_miss), "12 expected fit file(s) missing")
    for name, ids, key, val, expect in (
            ("wrong_config_sha", [victim], "config_sha", "0" * 40, "config_sha differs from run.json"),
            ("y_fit_sha_mismatch", [victim], "y_fit_sha", "f" * 40, "y_fit_sha not unique"),
            # all 12 files of one group carry the same wrong hash: only the recomputation from fit_labels_v4 stops it
            ("y_fit_sha_group_wrong", group_ids("perm", 2, 1), "y_fit_sha", "f" * 40,
             "differs from v4_train.fit_labels_v4 recomputed"),
            ("two_code_sha", [victim], "code_sha", "e" * 64, "different code_sha values"),
            ("wrong_seed_int", [victim], "seed_int", 12345, "seed_int"),
            ("wrong_device", [victim], "device", "cpu", "device 'cpu'"),
            ("two_torch_versions", [victim], "torch_version", "0.0.0", "different torch_version values"),
            ("two_n_params", [victim], "n_params", 124, "different n_params values")):
        mut, res_ = rewrite_case(ids, {key: val})
        gate_case(name, mut, res_, expect)
    gate_case("precheck_failed", lambda: None, lambda: None, "precheck.json: failed", side=dict(precheck_ok=False))
    gate_case("unit_tests_missing", lambda: None, lambda: None, "unit_tests.json missing",
              side=dict(unit_present=False))
    # the run is intact again
    rec("synthetic_run_restored", sorted(p.stem for p in fdir.glob("*.npz")) == sorted(expected_ids()) and
        not list(hold.iterdir()))

    # 8. rerun guard
    sha_before = sha256(o_main / "metrics.csv")
    code2, _ = run_formal(o_main)
    unchanged = sha256(o_main / "metrics.csv") == sha_before
    code3, _ = run_formal(o_main, reason="selftest: rerun guard check")
    subs = [p for p in o_main.iterdir() if p.is_dir() and p.name.startswith("superseded_")]
    kept = len(subs) == 1 and (subs[0] / "metrics.csv").exists() and sha256(subs[0] / "metrics.csv") == sha_before
    log = (o_main / "eval_log.txt").read_text().splitlines()
    rec("rerun_guard", code2 == EXIT_REFUSED and unchanged and code3 == 0 and kept
        and sha256(o_main / "metrics.csv") == sha_before
        and any("outcome=refused" in x for x in log) and any("reason=selftest: rerun guard check" in x for x in log)
        and sum("outcome=completed" in x for x in log) == 2,
        refused_exit=code2, rerun_exit=code3, log_lines=len(log))

    # 8b. a formal evaluation that fails AFTER writing outputs (forced privacy-scan failure) also counts: the next
    #     formal evaluation needs --rerun-reason, and the earlier outputs are kept
    o_fail = obase / "fail_after_outputs"
    write_side_files(o_fail)
    real_scan = globals()["privacy_scan"]
    globals()["privacy_scan"] = lambda o: dict(passed=False, files=["selftest: forced failure"])
    try:
        code_a, _ = run_formal(o_fail)
        err_a = last_error[0]
    finally:
        globals()["privacy_scan"] = real_scan
    written_a = (o_fail / "metrics.csv").exists()
    sha_a = sha256(o_fail / "metrics.csv") if written_a else None
    code_b, _ = run_formal(o_fail)
    reason_c = "selftest: program error after the outputs were written"
    code_c, _ = run_formal(o_fail, reason=reason_c)
    subs = [p for p in o_fail.iterdir() if p.is_dir() and p.name.startswith("superseded_")]
    log = (o_fail / "eval_log.txt").read_text().splitlines()
    rec("rerun_guard_after_late_failure", code_a == 1 and written_a and code_b == EXIT_REFUSED and code_c == 0
        and len(subs) == 1 and (subs[0] / "metrics.csv").exists() and sha256(subs[0] / "metrics.csv") == sha_a
        and any("outcome=failed: RuntimeError: privacy scan failed" in x for x in log)
        and any("outcome=refused" in x for x in log) and any(f"reason={reason_c}" in x for x in log),
        first_exit=code_a, first_error=err_a, second_exit_without_reason=code_b, third_exit_with_reason=code_c)

    # 8c. score-structure failure after the gate: gate_report.json written, no metric, earlier outputs NOT moved
    sha_m = sha256(o_fail / "metrics.csv")
    n_sub = len([p for p in o_fail.iterdir() if p.is_dir() and p.name.startswith("superseded_")])
    shutil.copy2(fdir / f"{victim}.npz", hold / f"{victim}.npz")
    try:
        with np.load(fdir / f"{victim}.npz", allow_pickle=False) as z:
            x = np.array(z["percall"])
        assert d.L[0] >= 1
        x[0, 0] = np.nan                                   # a valid call becomes NaN
        rewrite_npz(fdir / f"{victim}.npz", arrays=dict(percall=x))
        code_d, _ = run_formal(o_fail, reason="selftest: score structure check")
        reads_d = _SCORE_READS[0]
    finally:
        move_back([victim])()
    rep = json.loads((o_fail / "gate_report.json").read_text()) if (o_fail / "gate_report.json").exists() else {}
    probs = rep.get("problems") or []
    n_sub2 = len([p for p in o_fail.iterdir() if p.is_dir() and p.name.startswith("superseded_")])
    log = (o_fail / "eval_log.txt").read_text().splitlines()
    rec("score_structure_failure_reported", code_d == EXIT_GATE and reads_d > 0
        and str(rep.get("stage", "")).startswith("score structure")
        and any("score structure" in p and victim in p and "NaN pattern" in p for p in probs)
        and sha256(o_fail / "metrics.csv") == sha_m and n_sub2 == n_sub
        and "outcome=gate failed" in log[-1],
        exit=code_d, stage=rep.get("stage"), first_problem=(probs or [""])[0][:160], superseded=[n_sub, n_sub2])
    rec("synthetic_run_restored_after_score_case",
        sorted(p.stem for p in fdir.glob("*.npz")) == sorted(expected_ids()) and not list(hold.iterdir()))

    # 9. --allow-incomplete: refused on a complete run. Plan section 7: with only bern missing the C rows are judged
    #    from perm exactly as in the formal run; with perm missing every C row is "not judged" (control not complete)
    o_ref = obase / "incomplete_refused"
    write_side_files(o_ref)
    c_ref, _ = run_formal(o_ref, mode="incomplete")
    rec("allow_incomplete_refused_on_complete_run", c_ref == EXIT_REFUSED, exit=c_ref)

    def incomplete_case(lab):
        o = obase / f"incomplete_{lab}_missing"
        write_side_files(o)
        ids = group_ids(lab, 3, 0)
        move_out(ids)()
        try:
            c, _ = run_formal(o, mode="incomplete")
        finally:
            move_back(ids)()
        if c != 0:
            return c, None, None, None, ""
        ci = pd.read_csv(o / "contrasts.csv", keep_default_na=False, na_values=[""])
        mi = pd.read_csv(o / "metrics.csv")
        first = (o / "tables_zh.md").read_text().splitlines()[0]
        ck = json.loads((o / "checks.json").read_text())
        return c, ci, mi, ck, first

    c_b, ci, mi, ck, first = incomplete_case("bern")
    ok = c_b == 0
    if ok:
        ctrue = ci[(ci.labels == "true") & ci.id.str.startswith("C")].set_index("id")
        ok = (len(ctrue) == 3
              and all(ctrue.loc[c].reading_zh == crow[(c, "true")].reading_zh for c in ("C1", "C2", "C3"))
              and [ctrue.loc[c].reading_zh for c in ("C1", "C2", "C3")] == ["高於", "無法區分", "低於"]
              and all(ctrue.loc[c].estimate == crow[(c, "true")].estimate and
                      ctrue.loc[c].ci_lo == crow[(c, "true")].ci_lo and ctrue.loc[c].ci_hi == crow[(c, "true")].ci_hi
                      for c in ("C1", "C2", "C3"))
              and (ctrue.control_pass.astype(str) == "True").all() and (ctrue.note != "control not complete").all()
              and first.startswith("**未完成：缺 12 次訓練（true 0、perm 0、bern 12）") and "perm 已完成" in first
              and "暫不判定" not in first
              and not ((mi.labels == "bern") & (mi.source == "gf")).any()
              and ((mi.labels == "true") & (mi.source == "gf")).sum() == 3
              and ((mi.labels == "perm") & (mi.source == "gf")).sum() == 3
              and ck["bern_diagnostic"]["statement"].startswith("no level condition fails")
              and ck["counts"]["complete_labels"] == ["true", "perm"])
    rec("allow_incomplete_only_bern_missing", ok, exit=c_b, first_line=first[:120],
        readings=None if ci is None else list(ci[(ci.labels == "true") & ci.id.str.startswith("C")].reading_en))

    c_p, ci, mi, ck, first = incomplete_case("perm")
    ok = c_p == 0
    if ok:
        ctrue = ci[(ci.labels == "true") & ci.id.str.startswith("C")]
        ok = (len(ctrue) == 3 and (ctrue.reading_zh == "暫不判定").all() and (ctrue.note == "control not complete").all()
              and first.startswith("**未完成：缺 12 次訓練（true 0、perm 12、bern 0）") and "所有 C 比較暫不判定" in first
              and not ((mi.labels == "perm") & (mi.source == "gf")).any()
              and ((mi.labels == "bern") & (mi.source == "gf")).sum() == 3
              and ck["bern_diagnostic"]["statement"].startswith("perm not complete")
              and ck["counts"]["complete_labels"] == ["true", "bern"])
    rec("allow_incomplete_perm_missing", ok, exit=c_p, first_line=first[:120])
    rec("synthetic_run_restored_after_incomplete", sorted(p.stem for p in fdir.glob("*.npz")) == sorted(expected_ids())
        and not list(hold.iterdir()))

    # 10. no private identifier in the outputs
    outs = [o_main, o_fail, obase / "incomplete_bern_missing", obase / "incomplete_perm_missing"]
    rec("privacy_scan_outputs", all(privacy_scan(o)["passed"] for o in outs))


def finish_selftest(tests: dict, t0: float, obase: Path) -> bool:
    allp = bool(tests) and all(t["passed"] for t in tests.values())
    res = dict(all_passed=allp, n_tests=len(tests), tests=tests, gf_eval_sha256=sha256(Path(__file__)),
               commit=git_head(), code_clean=git_file_clean("complementarity/scripts/gf_eval.py"),
               seconds=round(time.time() - t0, 1), finished_at=taipei_now(),
               note="synthetic run with artificial per-call scores; no trained model is read")
    obase.mkdir(parents=True, exist_ok=True)
    (obase / "eval_selftest.json").write_text(json.dumps(res, indent=1, default=_json_default))
    print("ALL PASSED" if allp else "FAILED", f"{len(tests)} tests", res["seconds"], "s")
    return allp


def rewrite_npz(path: Path, meta_changes: dict | None = None, arrays: dict | None = None) -> None:
    """Self-test helper: rewrite one synthetic fit file with changed meta keys and / or replaced arrays."""
    with np.load(path, allow_pickle=False) as z:
        arr = {k: np.array(z[k]) for k in z.files}
    if meta_changes:
        m = json.loads(str(arr["meta"]))
        m.update(meta_changes)
        arr["meta"] = np.array(json.dumps(m))
    for k, v in (arrays or {}).items():
        assert k in arr and arr[k].shape == v.shape and arr[k].dtype == v.dtype, k
        arr[k] = v
    tmp = path.with_name(path.name + ".tmp.npz")
    np.savez(tmp, **arr)
    os.replace(tmp, path)


def build_synthetic(base: Path, d: RD.Data, splits: dict, torch) -> dict:
    """540 fit files in the shared format with ARTIFICIAL per-call scores. Planted:
      selection   the selected configuration of every (labels, group, fold, seed), with ties on the minimum loss that
                  must go to the smaller configuration name
      true  GF7, GF4   failures 0.80-0.85, successes 0.10-0.15 (AUROC 1); different values in GF7 and GF4
      true  GF6        failures 0.50000048, successes 0.5 (ties within 1e-6: AUROC 0.5)
      perm  GF4/6/7    ties as true GF6; GF6 and GF7 identical
      bern  GF7        failures 0.9 / 0.1 / 0.1, successes 0.15 / 0.2 / 0.2 in seeds 0 / 1 / 2: seed mean of the pair
                       values 1/3, while averaging the scores first would give 1
      bern  GF4        failures 0.10-0.15, successes 0.80-0.85 (AUROC 0)
      bern  GF6        random
    Non-selected configurations get random per-call scores."""
    assert_not_protected(base)
    assert base.name == SELFTEST_RUN
    fdir = base / "fits"
    fdir.mkdir(parents=True)
    settings = expected_settings(d)
    R = dict(run=SELFTEST_RUN, smoke=False, settings=settings, config_sha=config_sha(settings))
    (base / "run.json").write_text(json.dumps(R, indent=1))
    N = d.N
    Lc = np.minimum(d.L, C)
    valid = np.arange(C)[None, :] < Lc[:, None]
    fail = d.fail.astype(bool)
    ks = RD.keys_sha(d.keys)
    ysha = {(lab, f, s): V4.y_fit_sha(V4.fit_labels_v4(d, splits[f], lab, s))
            for lab in LABELS for f in FOLDS for s in SEEDS}
    rng0 = np.random.default_rng(20261221)

    def planted(lab, g, s):
        r = np.random.default_rng([7, LABELS.index(lab), GROUPS.index(g), s])
        u = r.random(N) * 0.05
        if lab == "true" and g in ("GF7", "GF4"):
            return np.where(fail, 0.80 + u, 0.10 + u)
        if lab == "true" and g == "GF6" or lab == "perm":
            return np.where(fail, 0.5000005, 0.5)
        if lab == "bern" and g == "GF7":
            return np.where(fail, (0.9, 0.1, 0.1)[s], (0.15, 0.2, 0.2)[s])
        if lab == "bern" and g == "GF4":
            return np.where(fail, 0.10 + u, 0.80 + u)
        return r.random(N) * 0.98 + 0.01

    def percall_from(target, key):
        """Per-call scores whose running max over calls 0..24 is exactly float32(target)."""
        r = np.random.default_rng(key)
        t32 = target.astype(np.float32)
        x = (t32[:, None] * r.uniform(0.3, 0.999, (N, C))).astype(np.float32)
        x = np.minimum(x, t32[:, None])
        pos = (r.random(N) * Lc).astype(int)
        x[np.arange(N), pos] = t32
        x[~valid] = np.nan
        return x

    selected, n_ties, oof = {}, 0, {}
    for lab in LABELS:
        for g in GROUPS:
            tgt = {s: planted(lab, g, s) for s in SEEDS}
            oof[(lab, g)] = np.full((len(SEEDS), N), np.nan)
            for f in FOLDS:
                sp = splits[f]
                part = sp.part(N)
                te = sp.test
                for s in SEEDS:
                    k = (LABELS.index(lab) * 7 + GROUPS.index(g) * 3 + f * 5 + s) % 4
                    chosen = CFGS[k]
                    loss = {c: 0.6 + 0.05 * rng0.random() for c in CFGS}
                    loss[chosen] = 0.45 + 0.001 * f
                    partners = [c for c in CFGS if c > chosen]
                    if partners and (f + s) % 2 == 0:
                        loss[partners[0]] = loss[chosen]       # tie on the minimum: the smaller name must win
                        n_ties += 1
                    selected[(lab, g, f, s)] = chosen
                    for ci, (cfg, lr, wd) in enumerate(GRID):
                        i = fit_id(lab, g, f, s, cfg)
                        seed_key = int(hashlib.sha1(i.encode()).hexdigest()[:12], 16)
                        if cfg == chosen:
                            # GF6 and GF7 under perm: identical per-call scores
                            gkey = "GF7" if lab == "perm" and g == "GF6" else g
                            pc = percall_from(tgt[s], [11, LABELS.index(lab), GROUPS.index(gkey), f, s])
                        else:
                            pc = percall_from(np.random.default_rng(seed_key).random(N) * 0.98 + 0.01, seed_key)
                        ep = 3 + (seed_key % 20)
                        be = seed_key % ep
                        hist = [[0.7 - 0.001 * e, loss[cfg] + 0.01 * (1 + abs(e - be))] for e in range(ep)]
                        hist[be][1] = loss[cfg]
                        gs = None if g == "GF4" else {a: dict(mean=0.5, min=0.2, max=0.8) for a in ("g0", "gt")}
                        meta = dict(run=SELFTEST_RUN, id=i, labels=lab, group=g, c=C, fold=f, seed=s, cfg=cfg, lr=lr,
                                    wd=wd, val_loss=loss[cfg], best_epoch=be, epochs_run=ep, max_epochs=MAX_EPOCHS,
                                    train_time_s=1.0 + ci, history=hist, n_params=123, seed_int=RT.seed_int(s, f, C),
                                    y_fit_sha=ysha[(lab, f, s)], init_sha1="0" * 40, state_sha1="1" * 40,
                                    gate_changed=None if g == "GF4" else dict(gate0=True, gatet=True),
                                    unused_unchanged=True if g == "GF4" else None, gate_stats=gs,
                                    gpu_name="SYNTHETIC GPU", device="cuda", torch_version=torch.__version__,
                                    commit="selftest", code_sha="a" * 64, config_sha=R["config_sha"], keys_sha=ks,
                                    n_train=len(sp.train), n_val=len(sp.val), n_test=len(sp.test), status="ok",
                                    finished_at="2026-12-21 00:00")
                        np.savez(fdir / f"{i}.npz", meta=np.array(json.dumps(meta)), percall=pc,
                                 part=part.astype(np.int8), keys_sha=np.array(ks))
                        torch.save(dict(state_dict={}, dims={}, group=g, meta=meta), fdir / f"{i}.pt")
                        if cfg == chosen:
                            oof[(lab, g)][s, te] = np.nanmax(pc[te].astype(np.float64), axis=1)
    planted_oof = {k: v for k, v in oof.items()
                   if k in (("true", "GF7"), ("true", "GF4"), ("true", "GF6"), ("perm", "GF6"), ("perm", "GF7"),
                            ("bern", "GF7"), ("bern", "GF4"))}
    for k, v in planted_oof.items():
        assert np.isfinite(v).all()
        for s in SEEDS:
            assert np.array_equal(v[s], planted(k[0], k[1], s).astype(np.float32).astype(np.float64)), k
    return dict(selected=selected, n_ties=n_ties, oof=planted_oof)


class Independent:
    """Second, simple implementation used by the self-test: own selection, own per-episode OOF loop (test fold from
    the dataset, not from the part arrays), own pair comparison, own bootstrap statistic over the shared weights."""

    def __init__(self, base: Path, d: RD.Data):
        from comp import v3
        metas = {}
        for p in sorted((base / "fits").glob("*.npz")):
            with np.load(p, allow_pickle=False) as z:
                metas[p.stem] = json.loads(str(z["meta"]))
        self.selected = {}
        for lab in LABELS:
            for g in GROUPS:
                for f in FOLDS:
                    for s in SEEDS:
                        cand = sorted((metas[fit_id(lab, g, f, s, c)]["val_loss"], c) for c in CFGS)
                        self.selected[(lab, g, f, s)] = cand[0][1]
        cache = {}
        self.oof = {}
        for lab in LABELS:
            for g in GROUPS:
                sc = np.zeros((3, d.N))
                for s in SEEDS:
                    for i in range(d.N):
                        f = int(d.fold[i])
                        fid = fit_id(lab, g, f, s, self.selected[(lab, g, f, s)])
                        if fid not in cache:
                            with np.load(base / "fits" / f"{fid}.npz") as z:
                                cache[fid] = np.array(z["percall"], np.float64)
                        row = cache[fid][i]
                        sc[s, i] = max(v for v in row[:C] if not math.isnan(v))
                self.oof[(lab, g)] = sc
        P = CP.build_pairs(C)
        kix = {str(k): i for i, k in enumerate(d.keys)}
        self.f = np.array([kix[k] for k in P.f_key])
        self.s = np.array([kix[k] for k in P.s_key])
        self.gi = np.asarray(P.gi)
        self.W = CP.boot_weights()["init"][:, self.gi]          # (B, n_pairs) weight of each pair's scene
        pv = {k: self.pair_vals(v) for k, v in self.oof.items()}
        php = {g: self.pair_vals(v3.oof(g, C)) for g in PHASE1}
        self.metrics = {}
        for (lab, g), v in pv.items():
            self.metrics[(lab, "gf", g)] = dict(self.stat(v.mean(0)), **{f"seed{s}": v[s].mean() for s in SEEDS})
        for g, v in php.items():
            self.metrics[("true", "phase1", g)] = dict(self.stat(v.mean(0)), **{f"seed{s}": v[s].mean() for s in SEEDS})
        m = {k: v.mean(0) for k, v in pv.items()}
        mp = {g: v.mean(0) for g, v in php.items()}
        st = {k: self.stat(v) for k, v in m.items()}
        self.contrasts = {}
        for lab in LABELS:
            for cid, x, y, _ in C_CONTRASTS:
                c = self.stat(m[(lab, x)] - m[(lab, y)])
                if lab == "true":
                    pd_ = self.stat(m[("perm", x)] - m[("perm", y)])
                    c["reading"] = ind_judge(st[("perm", x)]["ci_lo"], st[("perm", y)]["ci_lo"], pd_["ci_lo"],
                                             pd_["ci_hi"], c["ci_lo"], c["ci_hi"])
                else:
                    c["reading"] = "control"
                self.contrasts[(cid, lab)] = c
        t = lambda g: m[("true", g)]          # noqa: E731
        for cid, v in (("D1", t("GF7") - mp["M4"]), ("D2", t("GF7") - mp["M7"]), ("D3", t("GF6") - mp["M6"]),
                       ("D4", t("GF7") - t("GF6") - mp["M7"] + mp["M6"]), ("D5", t("GF4") - mp["M4"])):
            self.contrasts[(cid, "true")] = dict(self.stat(v), reading="descriptive only")

    def pair_vals(self, sc):
        out = np.zeros((3, len(self.f)))
        for s in range(3):
            for k in range(len(self.f)):
                a, b = sc[s, self.f[k]], sc[s, self.s[k]]
                out[s, k] = 0.5 if abs(a - b) <= 1e-6 else (1.0 if a > b else 0.0)
        return out

    def stat(self, v):
        bt = (self.W * v[None, :]).sum(1) / self.W.sum(1)
        lo, hi = np.percentile(bt, [2.5, 97.5])
        return dict(estimate=float(np.mean(v)), ci_lo=float(lo), ci_hi=float(hi))


def ind_judge(pxl, pyl, pdl, pdh, lo, hi) -> str:
    if any(isinstance(z, float) and math.isnan(z) for z in (pxl, pyl, pdl, pdh)):
        return "not judged"
    if pxl > 0.5 or pyl > 0.5 or pdl > 0 or pdh < 0:
        return "not judged"
    return "higher" if lo > 0 else ("lower" if hi < 0 else "cannot be distinguished")


def seed_mean_scores_value(sc: np.ndarray, ind: Independent) -> float:
    """The WRONG order (average the scores over seeds first), used only to show that the planted case separates it."""
    m = sc.mean(0)
    a, b = m[ind.f], m[ind.s]
    return float(np.where(np.abs(a - b) <= 1e-6, 0.5, np.where(a > b, 1.0, 0.0)).mean())


# ----------------------------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", default=None)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--require-complete", action="store_true")
    g.add_argument("--allow-incomplete", action="store_true")
    g.add_argument("--selftest", action="store_true")
    ap.add_argument("--rerun-reason", default=None)
    a = ap.parse_args()
    argv = sys.argv[1:]
    if a.selftest:
        if a.run:
            ap.error("--selftest takes no --run")
        sys.exit(0 if selftest() else 1)
    if not a.run:
        ap.error("--run is required")
    if a.run == SELFTEST_RUN:
        ap.error("the self-test run is evaluated only by --selftest")
    mode = "formal" if a.require_complete else "incomplete"
    try:
        res = evaluate(a.run, mode, argv, a.rerun_reason)
    except Refused as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        sys.exit(EXIT_REFUSED)
    except GateFailed as e:
        print("GATE FAILED (no metric computed):", file=sys.stderr)
        for p in e.problems[:50]:
            print("  " + sanitize(p), file=sys.stderr)
        sys.exit(EXIT_GATE)
    print(f"completed: {res['n_fits']} fits, {res['seconds']} s; outputs in $COMP_WORK/out/gated_fusion/{a.run}/")


if __name__ == "__main__":
    main()
