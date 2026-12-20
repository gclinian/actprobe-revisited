"""V4 diagnostics, track B (POST HOC, EXPLORATORY): the single evaluation of the label-permutation replicates.
Specification: docs/plan/PLAN_1223_V4_DIAG.md sections 4.3-4.6, the last bullet of 4.7, and the definition of k in the
dated line of 2026-12-20 16:07 in section 8. Written after the V4 results were seen; it changes no V4 reading:
G(Hybrid), I and Delta7 stay 'not judged'. The permuted-label I is never subtracted from the true-label I, and no
aggregation replaces the original metric (max).

  source <mirror>/complementarity/env.sh; P="nice -n 10 $COMP_PY -B"
  CUDA_VISIBLE_DEVICES="" $P complementarity/scripts/v4_diag_perm_eval.py --progress    # file counts only
  CUDA_VISIBLE_DEVICES="" $P complementarity/scripts/v4_diag_perm_eval.py --selftest    # r = 0 and synthetic tests
  CUDA_VISIBLE_DEVICES="" $P complementarity/scripts/v4_diag_perm_eval.py --final       # once, after DONE exists
  ... --final --rerun-reason "<why>"                                                     # only for a second run

Estimates: comp.v4_diag.replicate_estimates(<models dir>, 'perm') (selection by validation BCE, OOF per-call risks,
four aggregations, 815 pairs, seed means, scene bootstrap), unchanged. This script only adds the replicate set, the
checks, the tables, the summaries across replicates and the descriptors of plan section 4.5.

Replicate set. r = 1..N (N = 50, plan section 8, 16:07) in order. A replicate counts toward k only if its 240 model
files exist and every meta 'written_at' is before 2026-12-21 08:00 Taipei time; r = 1..k must be consecutive. A
replicate that finished after the deadline is listed separately and not evaluated. r = 0 is the original E1
permutation ($COMP_WORK/v4/e1/models, labels perm); it is listed apart and never enters the summaries of r = 1..k.

Safety. Model files of r >= 1 are opened only with --final, and --final refuses to run unless
$COMP_WORK/v4/diag/perm/DONE exists. --final appends to the evaluation log $COMP_WORK/v4/diag/perm_eval_log.txt
(copied to permutations/eval_log.txt) and refuses a second --final unless --rerun-reason is given (the reason is
logged). --progress only counts file names. --selftest opens only the E1 models (r = 0) and synthetic tables.

Outputs ($COMP_WORK/out/final_1223_v4/diagnostics/): permutations.csv; permutations/{by_fold_seed.csv, selected.csv,
timing.csv, summary.json, summary_table.csv, descriptors.json, checks.json, manifest.json, eval_log.txt};
--selftest writes permutations/eval_selftest.json only.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import rq3_data as RD, rq3_train as RT, v4_diag as VD  # noqa: E402

STATUS = ("post hoc exploratory diagnostic (docs/plan/PLAN_1223_V4_DIAG.md sections 4.3-4.6, 4.7), written after "
          "the V4 results were seen; described only; no V4 reading changes (G(Hybrid), I, Delta7 stay not judged)")
TPE = timezone(timedelta(hours=8))                      # Taipei, no daylight saving time
N_PLAN = 50                                             # plan section 8, 2026-12-20 16:07
DEADLINE = "2026-12-21 08:00"                           # Taipei time, plan sections 4.3 and 8
DEADLINE_UNIX = datetime(2026, 12, 21, 8, 0, tzinfo=TPE).timestamp()
N_PER_REP = 240
ARMS = ("hybrid", "bce0")
REP_SEED = 20261224
PERM_SEED_R0 = 20261220
SHIFT_SHARE = 0.80                                      # 偏移重現: at least 80 % of I < 0
TAIL_SHARE = 0.05                                       # 原單次結果在尾端: fewer than 5 % below the r = 0 value
PLAN_R0_I = -0.070                                      # the rounded original value written in the plan (-7.0)
AUROC_Q = ("HYB-M4", "HYB-M7", "BCE-M4", "BCE-M7")
E1_PERM_ID = {"HYB-M4": "V4-E1-PERM-HYB-M4", "HYB-M7": "V4-E1-PERM-HYB-M7", "BCE-M4": "V4-E1-PERM-BCE0-M4",
              "BCE-M7": "V4-E1-PERM-BCE0-M7", "G-HYB": "V4-E1-PERM-G-HYB", "G-BCE": "V4-E1-PERM-G-BCE0",
              "I": "V4-E1-PERM-I", "D4": "V4-E1-PERM-D4", "D7": "V4-E1-PERM-D7"}
COND_KEYS = ("a_M4_lo_not_above_0.5", "a_M7_lo_not_above_0.5", "a", "b_G_hybrid_contains_0", "c_I_contains_0",
             "d_M4_hyb_minus_bce_contains_0", "d_M7_hyb_minus_bce_contains_0")

_FINAL_ARMED = False            # set only by run_final() after the gate; guards every path to r >= 1 model files


# ----------------------------------------------------------------------------------------------------------------
# paths
def work() -> Path:
    return RD.work_dir()


def perm_root(a=None) -> Path:
    return Path(getattr(a, "perm_root", None) or work() / "v4" / "diag" / "perm")


def e1_models(a=None) -> Path:
    return Path(getattr(a, "e1", None) or work() / "v4" / "e1") / "models"


def out_root(a=None) -> Path:
    return Path(getattr(a, "out", None) or work() / "out" / "final_1223_v4" / "diagnostics")


def eval_log_path(a=None) -> Path:
    return Path(getattr(a, "eval_log", None) or work() / "v4" / "diag" / "perm_eval_log.txt")


def rep_models_dir(r: int, a=None) -> Path:
    """Models directory of replicate r. r >= 1 only after the --final gate."""
    if r == 0:
        return e1_models(a)
    if not _FINAL_ARMED:
        raise PermissionError(f"replicate r = {r}: model files of r >= 1 are opened only by --final")
    return perm_root(a) / f"r{r:02d}" / "models"


def expected_ids() -> list:
    """The 240 model ids of one replicate (E1 naming)."""
    return [VD.model_id(arm, "perm", g, f, s, cfg) for arm in ARMS for g in VD.GROUPS for f in range(RD.N_FOLDS)
            for s in VD.SEEDS for cfg in RT.probe_configs("lstm")]


def count_models(md: Path) -> int:
    """Number of the 240 expected npz names that exist (file names only; nothing is opened)."""
    return sum((md / f"{i}.npz").exists() for i in expected_ids())


def git_head(root: Path) -> str:
    try:
        return subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:          # noqa: BLE001
        return "unknown"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def now_tpe() -> str:
    return datetime.now(TPE).strftime("%Y-%m-%d %H:%M:%S")


def tpe(ts) -> str | None:
    return None if ts is None or not np.isfinite(ts) else datetime.fromtimestamp(ts, TPE).strftime("%Y-%m-%d %H:%M:%S")


# ----------------------------------------------------------------------------------------------------------------
# k rule (pure; plan section 8, 2026-12-20 16:07)
def k_rule(status: dict, n_plan: int = N_PLAN, deadline_unix: float = DEADLINE_UNIX) -> dict:
    """status[r] (r = 1..n_plan): None (no models directory) or dict(n_models=int, written_at=list of floats; read
    only when n_models == 240). Returns k (largest r such that 1..r all count), used, not_used [{r, reason}] and
    finished_after_deadline (complete, but some written_at at or after the deadline)."""
    used, not_used, late = [], [], []
    broken = None
    for r in range(1, n_plan + 1):
        s = status.get(r)
        last = None
        if s is None or s.get("n_models", 0) == 0:
            reason = "not started (no model file)"
        elif s["n_models"] < N_PER_REP:
            reason = f"incomplete ({s['n_models']}/{N_PER_REP} model files)"
        else:
            w = np.asarray(s.get("written_at") or [], float)
            if len(w) != N_PER_REP or not np.isfinite(w).all():
                reason = f"written_at missing or not finite ({int(np.isfinite(w).sum())}/{N_PER_REP})"
            else:
                last = float(w.max())
                if last >= deadline_unix:
                    reason = "finished after the deadline (last written_at not before it)"
                    late.append(dict(r=r, last_written_at=last, last_written_at_taipei=tpe(last)))
                else:
                    reason = None
        if reason is None and broken is None:
            used.append(r)
            continue
        if reason is None:
            reason = f"would count, but r = {broken} does not; r = 1..k must be consecutive"
        broken = broken or r
        not_used.append(dict(r=r, reason=reason, last_written_at=last, last_written_at_taipei=tpe(last)))
    return dict(k=len(used), used=used, not_used=not_used, finished_after_deadline=late, n_plan=n_plan,
                deadline_taipei=DEADLINE if deadline_unix == DEADLINE_UNIX else tpe(deadline_unix),
                deadline_unix=deadline_unix)


# ----------------------------------------------------------------------------------------------------------------
# rows of one replicate (from the dict of comp.v4_diag.replicate_estimates)
def replicate_row(r: int, R: dict) -> dict:
    """One row of permutations.csv (values on the 0-1 scale, full precision)."""
    E = R["estimates"]
    row = dict(r=r, role="original E1 permutation (listed apart)" if r == 0 else "replicate",
               in_summary=False if r == 0 else True,
               label_rng=f"[{PERM_SEED_R0}, fold, seed]" if r == 0 else f"[{REP_SEED}, {r}, fold, seed]")
    for q in VD.QUANTITIES:
        e = E["max"][q]
        for f in ("value", "lo95", "hi95", "boot_se"):
            row[f"max_{q}_{f}"] = e[f]
    for c in COND_KEYS:
        row[f"max_cond_{c}"] = bool(R["conditions"]["max"][c])
    for agg in ("last", "mean", "last5"):
        for q in ("I", "G-HYB"):
            e = E[agg][q]
            for f in ("value", "lo95", "hi95", "boot_se"):
                row[f"{agg}_{q}_{f}"] = e[f]
    for agg in VD.AGGS:
        for i, s in enumerate(VD.SEEDS):
            row[f"{agg}_I_seed{s}"] = E[agg]["I"]["seeds"][i]
    return row


def long_rows(r: int, R: dict) -> list:
    """by_fold_seed.csv: per aggregation and quantity the estimate, interval, bootstrap SE, 3 seeds and 5 folds."""
    out = []
    for agg in VD.AGGS:
        for q in VD.QUANTITIES:
            e = R["estimates"][agg][q]
            out.append(dict(r=r, aggregation=agg, quantity=q, value=e["value"], lo95=e["lo95"], hi95=e["hi95"],
                            boot_se=e["boot_se"], **{f"seed{s}": e["seeds"][i] for i, s in enumerate(VD.SEEDS)},
                            **{f"fold{f}": e["folds"][f] for f in range(RD.N_FOLDS)}))
    return out


def selected_rows(r: int, R: dict) -> list:
    out = []
    for s in R["selected"]:
        s2 = {k: v for k, v in s.items() if k != "val_bce_grid"}
        s2.update({f"val_bce_{k}": v for k, v in s["val_bce_grid"].items()})
        out.append(dict(r=r, **s2))
    return out


# ----------------------------------------------------------------------------------------------------------------
# summaries across r = 1..k and descriptors (pure; input = by_fold_seed rows)
def summarize(long_df: pd.DataFrame, r0_long: pd.DataFrame) -> tuple:
    """long_df: rows of r = 1..k only (columns of long_rows); r0_long: rows of r = 0. Returns (table rows, dict)."""
    assert (long_df.r >= 1).all() and (r0_long.r == 0).all(), "r = 0 must stay out of the summaries"
    reps = sorted(long_df.r.unique())
    rows = []
    for agg in VD.AGGS:
        for q in VD.QUANTITIES:
            x = long_df[(long_df.aggregation == agg) & (long_df.quantity == q)].sort_values("r")
            assert list(x.r) == reps, (agg, q)
            v = x.value.to_numpy(float)
            r0 = r0_long[(r0_long.aggregation == agg) & (r0_long.quantity == q)]
            r0v = float(r0.value.iloc[0]) if len(r0) else float("nan")
            excl0 = (x.lo95.to_numpy() > 0) | (x.hi95.to_numpy() < 0)
            row = dict(aggregation=agg, quantity=q, k=len(v), median=float(np.median(v)), mean=float(np.mean(v)),
                       sd=float(np.std(v, ddof=1)) if len(v) > 1 else float("nan"), min=float(np.min(v)),
                       max=float(np.max(v)), n_negative=int((v < 0).sum()), share_negative=float((v < 0).mean()),
                       n_interval_excludes_0=int(excl0.sum()),
                       n_lo95_above_0_5=int((x.lo95.to_numpy() > 0.5).sum()) if q in AUROC_Q else None,
                       median_boot_se=float(np.median(x.boot_se.to_numpy(float))), r0_value=r0v,
                       n_below_r0=int((v < r0v).sum()) if (agg == "max" and q == "I") else None,
                       n_below_plan_value_minus_0_070=int((v < PLAN_R0_I).sum()) if (agg == "max" and q == "I")
                       else None)
            for s in VD.SEEDS:
                sv = x[f"seed{s}"].to_numpy(float)
                row[f"share_negative_seed{s}"] = float((sv < 0).mean())
                row[f"n_negative_seed{s}"] = int((sv < 0).sum())
            rows.append(row)
    tab = pd.DataFrame(rows)
    summ = dict(k=len(reps), replicates=[int(r) for r in reps], quantities={})
    for row in rows:
        summ["quantities"].setdefault(row["aggregation"], {})[row["quantity"]] = row
    summ["share_I_negative_per_seed"] = {agg: {f"seed{s}": summ["quantities"][agg]["I"][f"share_negative_seed{s}"]
                                               for s in VD.SEEDS} for agg in VD.AGGS}
    return tab, summ


def descriptors(summ: dict) -> dict:
    """Mechanical outcome of every descriptor of plan section 4.5 (max aggregation of I unless stated)."""
    k = summ["k"]
    qI = summ["quantities"]["max"]["I"]
    share_neg = qI["n_negative"] / k
    shift = bool(share_neg >= SHIFT_SHARE)
    share_below = qI["n_below_r0"] / k
    tail = bool(share_below < TAIL_SHARE and not shift)
    sd, mse = qI["sd"], qI["median_boot_se"]
    unstable = bool(np.isfinite(sd) and sd >= mse) if k > 1 else None
    share = {agg: summ["quantities"][agg]["I"]["n_negative"] / k for agg in VD.AGGS}
    reach = {agg: bool(v >= SHIFT_SHARE) for agg, v in share.items()}
    others = [a for a in VD.AGGS if a != "max"]
    if reach["max"] and not any(reach[a] for a in others):
        agg_rule = "結果對聚合方式敏感"
    elif all(reach.values()):
        agg_rule = "各種聚合都有偏移"
    else:
        agg_rule = "只列表"
    d = {
        "status": STATUS,
        "k": k,
        "note_k": ("k <= 10: 只作診斷，不估尾端機率 (plan section 4.5)" if k <= 10 else
                   "k > 10"),
        "偏移重現": dict(holds=shift, rule="max 聚合的 I：k 個 replicate 中至少 80% 的 I < 0",
                     n_I_negative=qI["n_negative"], k=k, share_I_negative=share_neg, threshold=SHIFT_SHARE),
        "原單次結果在尾端": dict(holds=tail, rule="比原本 r = 0 的 I 小的 replicate 少於 5%，且「偏移重現」不成立",
                         r0_I_value=qI["r0_value"], n_below_r0=qI["n_below_r0"], share_below_r0=share_below,
                         threshold=TAIL_SHARE, shift_reproduced=shift,
                         n_below_plan_value_minus_0_070=qI["n_below_plan_value_minus_0_070"],
                         holds_with_plan_value_minus_0_070=bool(
                             qI["n_below_plan_value_minus_0_070"] / k < TAIL_SHARE and not shift),
                         tail_probability_estimated=bool(k > 10)),
        "控制不穩": dict(holds=unstable, rule="I 的跨 replicate 標準差（ddof 1）>= 各 replicate 場景重抽標準誤的中位數",
                     sd_I_across_replicates=sd, median_boot_se_I=mse),
        "聚合方式": dict(outcome=agg_rule, share_I_negative=share, reaches_80_percent=reach,
                     rule=("max 達 80% 而其他三種都未達：結果對聚合方式敏感；四種都達 80%：各種聚合都有偏移（接著檢查"
                           "配對池、選模與長度遮罩，第 4.6 節）；其他情形只列表"),
                     follow_up_section_4_6=bool(agg_rule == "各種聚合都有偏移")),
        "V4_readings": "unchanged: G(Hybrid), I, Delta7 stay not judged (暫不判定) whatever these descriptors say",
    }
    return d


# ----------------------------------------------------------------------------------------------------------------
# checks on the meta of one replicate (opened only for r = 0 in selftest, for r = 1..k in --final)
def meta_checks(r: int, md: Path, ctx: dict, label_shas: dict | None) -> tuple:
    """Returns (check dict, timing row, y_fit_sha by (fold, seed))."""
    d = ctx["d"]
    ks = ctx["keys_sha"]
    parts = {f: RD.make_split(d, f).part(d.N) for f in range(RD.N_FOLDS)}
    ids = expected_ids()
    missing = [i for i in ids if not (md / f"{i}.npz").exists()]
    sha = {}
    bad_keys, bad_part, bad_meta, gpus, cvds, wat, ttrain = [], [], [], set(), set(), [], []
    no_gpu, no_cvd = 0, 0
    for i in ids:
        p = md / f"{i}.npz"
        if not p.exists():
            continue
        with np.load(p, allow_pickle=False) as z:
            m = json.loads(str(z["meta"]))
            part = z["part"]
            kz = str(z["keys_sha"])
        f, s = int(m["fold"]), int(m["seed"])
        sha.setdefault((f, s), set()).add(m["y_fit_sha"])
        if kz != ks:
            bad_keys.append(i)
        if not np.array_equal(part, parts[f]):
            bad_part.append(i)
        if m.get("labels") != "perm" or m.get("id") != i:
            bad_meta.append(i)
        if r >= 1 and (m.get("replicate") != r or m.get("label_rng_seed") != [REP_SEED, r, f, s]):
            bad_meta.append(i)
        g = m.get("host_gpu")
        gpus.add(g)
        no_gpu += g is None
        if "cuda_visible_devices" in m:
            cvds.add(m["cuda_visible_devices"])
            no_cvd += m["cuda_visible_devices"] is None
        else:
            no_cvd += 1
        wat.append(m.get("written_at", float("nan")))
        ttrain.append(m.get("train_time_s", float("nan")))
    one_sha = {f"f{f}-s{s}": (len(v) == 1) for (f, s), v in sorted(sha.items())}
    sha1 = {k: next(iter(v)) for k, v in sha.items() if len(v) == 1}
    lab_eq = None
    if label_shas is not None:
        lab_eq = {f"f{f}-s{s}": sha1.get((f, s)) == label_shas.get((r, f, s)) for f in range(RD.N_FOLDS)
                  for s in VD.SEEDS}
    w = np.asarray(wat, float)
    c = dict(r=r, n_models=N_PER_REP - len(missing), missing=missing[:10],
             one_y_fit_sha_per_fold_seed=all(one_sha.values()) and len(one_sha) == RD.N_FOLDS * len(VD.SEEDS),
             y_fit_sha_equal_label_checks=(all(lab_eq.values()) if lab_eq is not None else None),
             keys_sha_equal_dataset=not bad_keys, part_equal_split=not bad_part, n_bad_keys=len(bad_keys),
             n_bad_part=len(bad_part), meta_fields_ok=not bad_meta, bad_meta=sorted(set(bad_meta))[:10],
             gpu_models=sorted(map(str, gpus)), n_meta_without_gpu=no_gpu,
             cuda_visible_devices=sorted(map(str, cvds)), n_meta_without_cuda_visible_devices=no_cvd,
             gpu_recorded_in_every_meta=no_gpu == 0,
             cuda_visible_devices_recorded_in_every_meta=no_cvd == 0)
    timing = dict(r=r, n_models=len(wat), first_written_at=float(np.nanmin(w)) if np.isfinite(w).any() else None,
                  last_written_at=float(np.nanmax(w)) if np.isfinite(w).any() else None,
                  sum_train_time_s=float(np.nansum(ttrain)))
    timing["first_written_at_taipei"] = tpe(timing["first_written_at"])
    timing["last_written_at_taipei"] = tpe(timing["last_written_at"])
    return c, timing, sha1


def load_label_shas(repo: Path) -> dict:
    p = repo / "audit" / "results" / "final_1223_v4" / "diagnostics" / "permutations" / "label_checks.json"
    lc = json.loads(p.read_text())
    out = {}
    for f, fr in lc["folds"].items():
        for key, v in fr["y_fit_sha"].items():
            rr, ss = key.split("-")
            out[(int(rr[1:]), int(f), int(ss[1:]))] = v
    return out


def read_written_at(md: Path) -> list:
    out = []
    for i in expected_ids():
        out.append(float(RT.read_meta(md / f"{i}.npz").get("written_at", float("nan"))))
    return out


# ----------------------------------------------------------------------------------------------------------------
# --final gate and log
def final_gate(done: Path, log: Path, rerun_reason: str | None) -> list:
    """Raises SystemExit unless DONE exists and (no earlier --final in the log, or a rerun reason is given).
    Returns the earlier --final lines."""
    if not done.exists():
        raise SystemExit(f"refused: the DONE marker of the permutation driver does not exist ({done.name})")
    prev = [ln for ln in (log.read_text().splitlines() if log.exists() else []) if "\tfinal-start\t" in ln]
    if prev and not (rerun_reason and rerun_reason.strip()):
        raise SystemExit(f"refused: --final already ran {len(prev)} time(s) (see the evaluation log); give "
                         "--rerun-reason to run it again")
    return prev


def log_line(log: Path, event: str, text: str) -> None:
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "a") as fh:
        fh.write(f"{now_tpe()} (Taipei)\t{event}\t{text}\n")


# ----------------------------------------------------------------------------------------------------------------
def cmd_progress(a):
    """File counts per replicate (names only)."""
    root = perm_root(a)
    for r in range(1, N_PLAN + 1):
        md = root / f"r{r:02d}" / "models"
        if md.exists():
            print(f"r{r:02d} {count_models(md)}/{N_PER_REP}")
    print("DONE exists:", (root / "DONE").exists())


def run_final(a):
    global _FINAL_ARMED
    t0 = time.time()
    repo = Path(os.environ["COMP_REPO"])
    root = perm_root(a)
    log = eval_log_path(a)
    prev = final_gate(root / "DONE", log, a.rerun_reason)
    commit = git_head(repo)
    log_line(log, "final-start", f"commit {commit}; rerun_reason: {a.rerun_reason or '-'}; earlier runs {len(prev)}")
    _FINAL_ARMED = True
    out = out_root(a)
    sub = out / "permutations"
    sub.mkdir(parents=True, exist_ok=True)
    done_text = (root / "DONE").read_text()
    eval_time = now_tpe()

    # ---------------------------------------------------------------- replicate set (k rule)
    status = {}
    for r in range(1, N_PLAN + 1):
        md = root / f"r{r:02d}" / "models"
        if not md.exists():
            status[r] = None
            continue
        n = count_models(md)
        status[r] = dict(n_models=n, written_at=read_written_at(md) if n == N_PER_REP else [])
    kr = k_rule(status)
    k, used = kr["k"], kr["used"]

    # ---------------------------------------------------------------- checks before any estimate
    ctx = VD.pair_context()
    label_shas = load_label_shas(repo)
    checks = dict(status=STATUS, eval_time_taipei=eval_time, commit=commit, k_rule=kr,
                  done_marker=done_text.splitlines(), n_pairs=len(ctx["P"]), n_scenes=ctx["P"].n_cells,
                  pairs_815_151_10=bool(len(ctx["P"]) == 815 and ctx["P"].n_cells == 151), replicates={})
    timing_rows, shas = [], {}
    for r in [0] + used:
        c, t, s1 = meta_checks(r, rep_models_dir(r, a), ctx, label_shas)
        checks["replicates"][str(r)] = c
        timing_rows.append(t)
        shas[r] = s1
    distinct = {}
    for f in range(RD.N_FOLDS):
        for s in VD.SEEDS:
            v = [shas[r].get((f, s)) for r in shas]
            distinct[f"f{f}-s{s}"] = bool(None not in v and len(set(v)) == len(v))
    checks["y_fit_sha_differs_across_r"] = distinct
    rep_ok = []
    for r, c in checks["replicates"].items():
        ok = (c["n_models"] == N_PER_REP and c["one_y_fit_sha_per_fold_seed"] and c["y_fit_sha_equal_label_checks"]
              and c["keys_sha_equal_dataset"] and c["part_equal_split"] and c["meta_fields_ok"]
              and c["gpu_recorded_in_every_meta"]
              and (c["cuda_visible_devices_recorded_in_every_meta"] or r == "0"))
        c["passed"] = bool(ok)
        rep_ok.append(ok)
    checks["note_r0"] = "r = 0 = E1 models: their meta has no cuda_visible_devices and no written_at (E1 code)"
    dl = [ln for ln in done_text.splitlines() if ln.startswith("complete:")]
    done_set = {int(x) for x in dl[0].split(":", 1)[1].split()} if dl else set()
    checks["used_subset_of_done_complete"] = set(used) <= done_set
    checks["k_ge_2"] = k >= 2
    passed = (checks["pairs_815_151_10"] and all(rep_ok) and all(distinct.values())
              and checks["used_subset_of_done_complete"] and checks["k_ge_2"])
    checks["passed"] = bool(passed)
    (sub / "checks.json").write_text(VD.dumps(checks))
    if not passed:
        log_line(log, "final-end", "checks failed; no estimate computed")
        shutil.copyfile(log, sub / "eval_log.txt")
        sys.exit("checks failed: see permutations/checks.json; no estimate computed")

    # ---------------------------------------------------------------- estimates
    rows, longs, sels, valid = [], [], [], {}
    for r in [0] + used:
        R = VD.replicate_estimates(rep_models_dir(r, a), "perm")
        rows.append(replicate_row(r, R))
        longs += long_rows(r, R)
        sels += selected_rows(r, R)
        valid[str(r)] = R["valid_calls"]
        print(f"r{r:02d} evaluated", flush=True)
    checks["valid_calls_all_25"] = all(v["L_ge_25"] and v["n_calls_ge_25"] and v["percall_all_finite"]
                                       for vv in valid.values() for v in vv.values())
    (sub / "checks.json").write_text(VD.dumps(checks))
    pdf = pd.DataFrame(rows)
    pdf.to_csv(out / "permutations.csv", index=False)
    ldf = pd.DataFrame(longs)
    ldf.to_csv(sub / "by_fold_seed.csv", index=False)
    pd.DataFrame(sels).to_csv(sub / "selected.csv", index=False)
    pd.DataFrame(timing_rows).to_csv(sub / "timing.csv", index=False)
    tab, summ = summarize(ldf[ldf.r >= 1], ldf[ldf.r == 0])
    summ.update(status=STATUS, N_plan=N_PLAN, k=k, not_used=kr["not_used"],
                finished_after_deadline=kr["finished_after_deadline"],
                note=("scene-bootstrap intervals (within one replicate) and the distribution across replicates are "
                      "reported separately; the 815 pairs are not multiplied by the number of permutations; the "
                      "distribution is over permutations and training on one fixed test set; r = 0 is listed apart"))
    tab.to_csv(sub / "summary_table.csv", index=False)
    (sub / "summary.json").write_text(VD.dumps(summ))
    (sub / "descriptors.json").write_text(json.dumps(descriptors(summ), indent=1, ensure_ascii=False))

    inputs = {"v4/diag/perm/DONE": sha256(root / "DONE"),
              "audit/results/final_1223_v4/diagnostics/permutations/label_checks.json":
                  sha256(repo / "audit/results/final_1223_v4/diagnostics/permutations/label_checks.json"),
              "rq3/dataset.npz": sha256(RD.default_root() / "dataset.npz")}
    for s in sels:
        rel = ("v4/e1/models/" if s["r"] == 0 else f"v4/diag/perm/r{s['r']:02d}/models/") + f"{s['id']}.npz"
        inputs[rel] = sha256(rep_models_dir(s["r"], a) / f"{s['id']}.npz")
    man = dict(item="V4 diagnostics B: single evaluation of the label-permutation replicates", status=STATUS,
               spec="docs/plan/PLAN_1223_V4_DIAG.md sections 4.3-4.6, 4.7 (last bullet), section 8 (16:07, k)",
               commit=commit, eval_time_taipei=eval_time, rerun_reason=a.rerun_reason, earlier_final_runs=len(prev),
               program="complementarity/scripts/v4_diag_perm_eval.py --final; module comp/v4_diag.py "
                       "(replicate_estimates)", N_plan=N_PLAN, k=k, used=used, deadline_taipei=DEADLINE,
               n_inputs=len(inputs), inputs_sha256=inputs, eval_seconds=round(time.time() - t0, 1),
               files=["permutations.csv"] + [f"permutations/{x}" for x in
                                             ("by_fold_seed.csv", "selected.csv", "timing.csv", "summary.json",
                                              "summary_table.csv", "descriptors.json", "checks.json",
                                              "manifest.json", "eval_log.txt")])
    (sub / "manifest.json").write_text(json.dumps(man, indent=1))
    log_line(log, "final-end", f"ok; k = {k}; {round(time.time() - t0, 1)} s")
    shutil.copyfile(log, sub / "eval_log.txt")
    print(f"done: k = {k}; outputs in permutations.csv and permutations/")


# ----------------------------------------------------------------------------------------------------------------
# selftest
def _synthetic_long(I_max, seeds=None, boot_se=0.02, other=None, lo_hi=None) -> pd.DataFrame:
    """by_fold_seed-like rows for r = 1..len(I_max); I under max as given, every other (agg, quantity) value from
    'other' ({agg: list of I values}) or 0.01."""
    rows = []
    for j, v in enumerate(I_max):
        r = j + 1
        for agg in VD.AGGS:
            for q in VD.QUANTITIES:
                if q == "I":
                    val = v if agg == "max" else (other or {}).get(agg, [0.01] * len(I_max))[j]
                else:
                    val = 0.6 if q in AUROC_Q else 0.01
                lo, hi = (lo_hi[j] if (lo_hi is not None and agg == "max" and q == "I") else (val - 0.05, val + 0.05))
                sd = seeds[j] if (seeds is not None and q == "I" and agg == "max") else [val, val, val]
                se = boot_se[j] if isinstance(boot_se, (list, tuple)) else boot_se
                rows.append(dict(r=r, aggregation=agg, quantity=q, value=val, lo95=lo, hi95=hi, boot_se=se,
                                 **{f"seed{s}": sd[i] for i, s in enumerate(VD.SEEDS)},
                                 **{f"fold{f}": val for f in range(RD.N_FOLDS)}))
    return pd.DataFrame(rows)


def _r0_long(I0=-0.0702) -> pd.DataFrame:
    rows = []
    for agg in VD.AGGS:
        for q in VD.QUANTITIES:
            val = I0 if (q == "I" and agg == "max") else 0.0
            rows.append(dict(r=0, aggregation=agg, quantity=q, value=val, lo95=val - .05, hi95=val + .05, boot_se=.02,
                             seed0=val, seed1=val, seed2=val, **{f"fold{f}": val for f in range(RD.N_FOLDS)}))
    return pd.DataFrame(rows)


def synthetic_tests() -> dict:
    T = {}

    def check(name, cond, detail=None):
        T[name] = dict(passed=bool(cond), detail=detail)

    r0 = _r0_long(-0.0702)
    # --- summary statistics on a hand-made set of 5 replicates
    I = [-0.08, -0.02, 0.01, -0.0702, -0.10]
    seeds = [[-0.1, 0.0, 0.1], [-0.01, -0.02, 0.03], [0.02, 0.0, -0.01], [-0.05, -0.06, -0.1], [0.0, -0.1, -0.2]]
    lohi = [(-0.12, -0.04), (-0.05, 0.01), (-0.02, 0.04), (-0.1, 0.0), (-0.15, -0.05)]
    tab, s = summarize(_synthetic_long(I, seeds=seeds, boot_se=[0.01, 0.03, 0.02, 0.05, 0.04], lo_hi=lohi), r0)
    q = s["quantities"]["max"]["I"]
    check("summary_median", q["median"] == -0.0702, q["median"])
    check("summary_mean", abs(q["mean"] - (-0.2602 / 5)) < 1e-14, q["mean"])
    check("summary_sd_ddof1", abs(q["sd"] - float(np.std(I, ddof=1))) < 1e-14, q["sd"])
    check("summary_min_max", q["min"] == -0.10 and q["max"] == 0.01, [q["min"], q["max"]])
    check("summary_n_negative", q["n_negative"] == 4, q["n_negative"])
    check("summary_n_interval_excludes_0", q["n_interval_excludes_0"] == 2, q["n_interval_excludes_0"])
    check("summary_n_below_r0_strict", q["n_below_r0"] == 2, q["n_below_r0"])         # -0.08, -0.10; -0.0702 tied
    check("summary_n_below_plan_value", q["n_below_plan_value_minus_0_070"] == 3, q["n_below_plan_value_minus_0_070"])
    check("summary_median_boot_se", q["median_boot_se"] == 0.03, q["median_boot_se"])
    check("summary_share_negative_per_seed",
          (q["share_negative_seed0"], q["share_negative_seed1"], q["share_negative_seed2"]) == (0.6, 0.6, 0.6),
          [q[f"share_negative_seed{x}"] for x in VD.SEEDS])
    check("summary_n_below_only_for_max_I", tab[tab.n_below_r0.notna()].shape[0] == 1, None)
    check("summary_r0_outside", s["replicates"] == [1, 2, 3, 4, 5], s["replicates"])
    try:
        summarize(pd.concat([r0, _synthetic_long(I)]), r0)
        check("summary_refuses_r0_inside", False)
    except AssertionError:
        check("summary_refuses_r0_inside", True)

    # --- descriptors
    def desc(I, **kw):
        return descriptors(summarize(_synthetic_long(I, **kw), r0)[1])

    base = [-0.03] * 16 + [0.02] * 4                     # 16/20 = 80 % negative, none below r0
    d = desc(base)
    check("shift_holds_at_exactly_80pct", d["偏移重現"]["holds"] is True, d["偏移重現"])
    d = desc([-0.03] * 15 + [0.02] * 5)
    check("shift_not_at_75pct", d["偏移重現"]["holds"] is False, d["偏移重現"]["share_I_negative"])
    check("tail_holds_none_below_no_shift", d["原單次結果在尾端"]["holds"] is True, d["原單次結果在尾端"])
    d = desc([-0.03] * 14 + [0.02] * 5 + [-0.09])       # 1/20 = 5 % below r0 (not < 5 %)
    check("tail_not_at_5pct", d["原單次結果在尾端"]["holds"] is False, d["原單次結果在尾端"]["share_below_r0"])
    d = desc([-0.03] * 15 + [0.02] * 24 + [-0.09])       # 1/40 = 2.5 % below r0, 15/40 negative
    check("tail_holds_at_2_5pct", d["原單次結果在尾端"]["holds"] is True, d["原單次結果在尾端"]["share_below_r0"])
    d = desc([-0.03] * 20)                              # shift holds, nothing below r0 -> tail does not hold
    check("tail_not_when_shift_holds", d["偏移重現"]["holds"] and d["原單次結果在尾端"]["holds"] is False, None)
    d = desc([-0.0702] * 20)                            # ties with r0 are not below
    check("tail_ties_not_below", d["原單次結果在尾端"]["n_below_r0"] == 0, None)
    x = [0.0, 0.02, 0.0, 0.02]                          # sd (ddof 1) = 0.011547
    sdx = float(np.std(x, ddof=1))
    d = desc(x, boot_se=sdx)
    check("unstable_holds_at_equality", d["控制不穩"]["holds"] is True, d["控制不穩"])
    d = desc(x, boot_se=0.012)
    check("unstable_not_when_sd_below", d["控制不穩"]["holds"] is False, d["控制不穩"])
    d = desc(x, boot_se=[0.001, 0.002, 0.5, 0.6])        # median 0.251 -> not
    check("unstable_uses_median_se", abs(d["控制不穩"]["median_boot_se_I"] - 0.251) < 1e-12 and d["控制不穩"]["holds"] is False,
          d["控制不穩"]["median_boot_se_I"])
    neg, pos = [-0.01] * 10, [0.01] * 10
    d = desc(neg, other={"last": pos, "mean": pos, "last5": pos})
    check("agg_sensitive", d["聚合方式"]["outcome"] == "結果對聚合方式敏感", d["聚合方式"])
    d = desc(neg, other={"last": neg, "mean": neg, "last5": neg})
    check("agg_all_shifted", d["聚合方式"]["outcome"] == "各種聚合都有偏移" and d["聚合方式"]["follow_up_section_4_6"],
          d["聚合方式"]["outcome"])
    d = desc(neg, other={"last": neg, "mean": pos, "last5": pos})
    check("agg_only_table_when_one_other_reaches", d["聚合方式"]["outcome"] == "只列表", d["聚合方式"]["outcome"])
    d = desc(pos, other={"last": neg, "mean": neg, "last5": neg})
    check("agg_only_table_when_max_below", d["聚合方式"]["outcome"] == "只列表", d["聚合方式"]["outcome"])
    m8 = [-0.01] * 8 + [0.01] * 2                        # exactly 80 % under max and under last
    d = desc(m8, other={"last": m8, "mean": pos, "last5": pos})
    check("agg_share_80pct_counts", d["聚合方式"]["reaches_80_percent"]["last"] is True
          and d["聚合方式"]["outcome"] == "只列表", d["聚合方式"]["share_I_negative"])
    d = desc([-0.01] * 10)
    check("note_k_le_10", d["note_k"].startswith("k <= 10") and not d["原單次結果在尾端"]["tail_probability_estimated"],
          d["note_k"])

    # --- k rule with made-up written_at
    dl = DEADLINE_UNIX
    ok = dict(n_models=N_PER_REP, written_at=[dl - 3600 + i for i in range(N_PER_REP)])
    st = {r: dict(ok) for r in range(1, 51)}
    kr = k_rule(st)
    check("k_all_in_time", kr["k"] == 50 and not kr["not_used"], kr["k"])
    st2 = dict(st)
    st2[50] = dict(n_models=N_PER_REP, written_at=[dl - 100] * 239 + [dl + 5])
    kr = k_rule(st2)
    check("k_last_after_deadline", kr["k"] == 49 and [x["r"] for x in kr["finished_after_deadline"]] == [50]
          and kr["not_used"][0]["r"] == 50, kr)
    st3 = dict(st)
    st3[50] = dict(n_models=N_PER_REP, written_at=[dl - 100] * 239 + [dl])          # exactly at the deadline
    check("k_at_deadline_not_before", k_rule(st3)["k"] == 49, None)
    st4 = {r: dict(ok) for r in range(1, 30)}
    st4[30] = dict(n_models=117, written_at=[])
    kr = k_rule(st4)
    check("k_incomplete_and_not_started", kr["k"] == 29 and kr["not_used"][0]["reason"].startswith("incomplete")
          and kr["not_used"][1]["reason"].startswith("not started") and len(kr["not_used"]) == 21, kr["not_used"][:2])
    st5 = dict(st)
    st5[5] = dict(n_models=N_PER_REP, written_at=[dl + 10] * N_PER_REP)
    kr = k_rule(st5)
    check("k_consecutive", kr["k"] == 4 and kr["not_used"][1]["r"] == 6 and "consecutive" in kr["not_used"][1]["reason"],
          kr["not_used"][:2])
    st6 = dict(st)
    st6[3] = dict(n_models=N_PER_REP, written_at=[dl - 10] * 239 + [float("nan")])
    kr = k_rule(st6)
    check("k_missing_written_at", kr["k"] == 2 and "written_at missing" in kr["not_used"][0]["reason"], kr["not_used"][0])
    check("k_none_started", k_rule({})["k"] == 0, None)
    check("deadline_is_0000_utc", datetime.fromtimestamp(DEADLINE_UNIX, timezone.utc).strftime("%Y-%m-%d %H:%M")
          == "2026-12-21 00:00", None)

    # --- guard and gate
    try:
        rep_models_dir(1)
        check("guard_r_ge_1_refused", False)
    except PermissionError:
        check("guard_r_ge_1_refused", True)
    base = work() / "audit_tmp" / "permevalprep"
    base.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="perm_eval_gate_", dir=base))
    done, log = tmp / "DONE", tmp / "log.txt"
    try:
        final_gate(done, log, None)
        check("gate_refuses_without_done", False)
    except SystemExit:
        check("gate_refuses_without_done", True)
    done.write_text("complete: 1 2\n")
    check("gate_allows_first_run", final_gate(done, log, None) == [], None)
    log_line(log, "final-start", "test")
    try:
        final_gate(done, log, None)
        check("gate_refuses_second_run", False)
    except SystemExit:
        check("gate_refuses_second_run", True)
    try:
        final_gate(done, log, "   ")
        check("gate_refuses_blank_reason", False)
    except SystemExit:
        check("gate_refuses_blank_reason", True)
    check("gate_allows_rerun_with_reason", len(final_gate(done, log, "test reason")) == 1, None)
    shutil.rmtree(tmp)
    return T


def cmd_selftest(a):
    t0 = time.time()
    repo = Path(os.environ["COMP_REPO"])
    out = out_root(a) / "permutations"
    out.mkdir(parents=True, exist_ok=True)
    res = dict(status=STATUS, commit=git_head(repo), time_taipei=now_tpe(),
               scope="r = 0 (E1 models) and synthetic tables only; no model file of r >= 1 is opened")
    # (i) r = 0
    ctx = VD.pair_context()
    R = VD.replicate_estimates(rep_models_dir(0, a), "perm")
    row = replicate_row(0, R)
    lr = pd.DataFrame(long_rows(0, R))
    tab = pd.read_csv(repo / "audit/results/final_1223_v4/e1/table_e1.csv", float_precision="round_trip").set_index("id")
    e1 = {}
    for q, tid in E1_PERM_ID.items():
        o = tab.loc[tid]
        dd = max(abs(row[f"max_{q}_value"] - o.value), abs(row[f"max_{q}_lo95"] - o.lo95),
                 abs(row[f"max_{q}_hi95"] - o.hi95))
        e1[tid] = dict(max_abs_diff=dd, value=row[f"max_{q}_value"], table_value=float(o.value))
    res["table_e1_perm_rows"] = e1
    res["table_e1_n_rows"] = len(e1)
    res["table_e1_max_abs_diff"] = max(v["max_abs_diff"] for v in e1.values())
    res["table_e1_ok_le_1e-12"] = bool(len(e1) == 9 and res["table_e1_max_abs_diff"] <= 1e-12)
    ag = pd.read_csv(repo / "audit/results/final_1223_v4/diagnostics/aggregation.csv",
                     float_precision="round_trip").set_index("id")
    worst, n = 0.0, 0
    for q in VD.QUANTITIES:
        o = ag.loc[f"VD-AGG-PERM-MAX-{q.replace('BCE', 'BCE0')}"]
        e = lr[(lr.aggregation == "max") & (lr.quantity == q)].iloc[0]
        for f in ("value", "lo95", "hi95", "seed0", "seed1", "seed2"):
            worst = max(worst, abs(float(e[f]) - float(o[f])))
            n += 1
        worst = max(worst, abs(row[f"max_{q}_value"] - o.value))
    res["aggregation_csv_max_perm_rows"] = dict(n_rows=len(VD.QUANTITIES), n_values=n, max_abs_diff=worst)
    res["aggregation_csv_ok_le_1e-12"] = bool(worst <= 1e-12)
    det = pd.read_csv(repo / "audit/results/final_1223_v4/diagnostics/aggregation/estimates_detail.csv",
                      float_precision="round_trip")
    det = det[det.labels == "perm"].set_index(["aggregation", "quantity"])
    worst2, n2 = 0.0, 0
    cols = ["value", "lo95", "hi95", "boot_se"] + [f"seed{s}" for s in VD.SEEDS] + [f"fold{f}" for f in range(5)]
    for e in lr.itertuples():
        o = det.loc[(e.aggregation, e.quantity)]
        for f in cols:
            worst2 = max(worst2, abs(float(getattr(e, f)) - float(o[f])))
            n2 += 1
    for agg in ("last", "mean", "last5"):
        for q in ("I", "G-HYB"):
            for f in ("value", "lo95", "hi95", "boot_se"):
                worst2 = max(worst2, abs(row[f"{agg}_{q}_{f}"] - float(det.loc[(agg, q)][f])))
    for agg in VD.AGGS:
        for s in VD.SEEDS:
            worst2 = max(worst2, abs(row[f"{agg}_I_seed{s}"] - float(det.loc[(agg, "I")][f"seed{s}"])))
    res["estimates_detail_perm_all_aggs"] = dict(n_values=n2, max_abs_diff=worst2)
    res["estimates_detail_ok_le_1e-12"] = bool(worst2 <= 1e-12)
    cj = json.loads((repo / "audit/results/final_1223_v4/diagnostics/aggregation/conditions.json").read_text())["perm"]
    res["conditions_equal_aggregation_conditions_json"] = all(
        row[f"max_cond_{c}"] == cj["max"][c] for c in COND_KEYS)
    c0, t0row, _ = meta_checks(0, rep_models_dir(0, a), ctx, load_label_shas(repo))
    res["r0_meta_checks"] = c0
    res["r0_meta_ok"] = bool(c0["n_models"] == N_PER_REP and c0["one_y_fit_sha_per_fold_seed"]
                             and c0["y_fit_sha_equal_label_checks"] and c0["keys_sha_equal_dataset"]
                             and c0["part_equal_split"] and c0["meta_fields_ok"] and c0["gpu_recorded_in_every_meta"])
    res["r0_timing"] = t0row
    res["r0_valid_calls_all_25"] = all(v["L_ge_25"] and v["n_calls_ge_25"] and v["percall_all_finite"]
                                       for v in R["valid_calls"].values())
    res["r0_n_selected"] = len(R["selected"])
    # (ii) synthetic
    T = synthetic_tests()
    res["synthetic_tests"] = T
    res["n_synthetic_tests"] = len(T)
    res["n_synthetic_passed"] = sum(v["passed"] for v in T.values())
    res["passed"] = bool(res["table_e1_ok_le_1e-12"] and res["aggregation_csv_ok_le_1e-12"]
                         and res["estimates_detail_ok_le_1e-12"] and res["conditions_equal_aggregation_conditions_json"]
                         and res["r0_meta_ok"] and res["r0_valid_calls_all_25"] and res["r0_n_selected"] == 60
                         and res["n_synthetic_passed"] == res["n_synthetic_tests"])
    res["seconds"] = round(time.time() - t0, 1)
    (out / "eval_selftest.json").write_text(json.dumps(VD.to_jsonable(res), indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in VD.to_jsonable(res).items()
                      if k not in ("synthetic_tests", "table_e1_perm_rows", "r0_meta_checks")}, indent=1,
                     ensure_ascii=False))
    failed = [k for k, v in T.items() if not v["passed"]]
    print("synthetic failed:", failed)
    if not res["passed"]:
        sys.exit("selftest FAILED")
    print("selftest passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--final", action="store_true")
    g.add_argument("--progress", action="store_true")
    ap.add_argument("--rerun-reason", default=None, help="required for a second --final; written to the log")
    ap.add_argument("--e1", default=None, help="default $COMP_WORK/v4/e1 (read only)")
    ap.add_argument("--perm-root", default=None, help="default $COMP_WORK/v4/diag/perm (read only)")
    ap.add_argument("--out", default=None, help="default $COMP_WORK/out/final_1223_v4/diagnostics")
    ap.add_argument("--eval-log", default=None, help="default $COMP_WORK/v4/diag/perm_eval_log.txt")
    a = ap.parse_args()
    if a.selftest:
        cmd_selftest(a)
    elif a.progress:
        cmd_progress(a)
    else:
        run_final(a)


if __name__ == "__main__":
    main()
