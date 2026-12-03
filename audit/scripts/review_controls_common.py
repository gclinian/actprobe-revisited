"""[exp-V3] Shared helpers of the review controls (scripts/review_controls_*.py -> results/review_controls/).

Everything is read-only on results/, data/, scripts/ (imports of rep_common / rep_analysis only). CPU only.
Bootstrap: rep_analysis.Data weights (rep_common.boot_weights over the 500 LIBERO-10 scenes, seed 20261118, 2,000
resamples; [init] = scenes resampled with replacement within task, [task] = tasks resampled), percentile 95 %.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[_v] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import rep_common as RC  # noqa: E402

RUN = RC.RUN
OUT = RUN / "results/review_controls"
SCR = RUN / "scratch/v3"
C4 = RUN / "data/smolvla_nominal/campaign4"
C1 = RUN / "data/smolvla_nominal/campaign1"
LEVELS = [0, 100, 1000, 3000, 10000]          # um, reporting order
REP_SEEDS = [2, 3, 4, 5]


def lname(um):
    return "0 (re-run)" if um == 0 else f"{um / 1000:g} mm"


def load_c4(D):
    """Campaign-4 episodes (finished, no error; last record per key) -> DataFrame."""
    recs = list({r["key"]: r for r in RC.load_json_lines(C4 / "episodes.jsonl")}.values())
    rows = []
    for r in recs:
        if r.get("error") or "success" not in r:
            continue
        g = (r["task"], int(r["init"]))
        rows.append(dict(key=r["key"], um=int(r["perturb_um"]), task=r["task"], t=D.tix[r["task"]], init=int(r["init"]),
                         gi=D.gix[g], fail=int(not r["success"]), T=int(r["T"]), n_calls=int(r["n_calls"]),
                         file=r["file"], flag=bool(r.get("perturb_flag"))))
    df = pd.DataFrame(rows)
    assert len(df) == 2500 and df.groupby("um").size().eq(500).all(), df.groupby("um").size()
    return df


def c1_seed0(D):
    """campaign-1 seed-0 episodes (original recordings) of the 500 LIBERO-10 scenes: {gi: row}."""
    out = {}
    for r in RC.load_json_lines(C1 / "episodes.jsonl"):
        if r["bench"] == RC.BENCH and int(r["seed"]) == 0 and not r.get("error"):
            out[D.gix[(r["task"], int(r["init"]))]] = r
    assert len(out) == 500
    return out


def boot_ratio(D, num, den, W=None):
    """num, den: (G,) per-scene sums. Point = sum num / sum den; CIs from the init / task weights."""
    num = np.asarray(num, float)
    den = np.asarray(den, float)
    W = W or D.W
    pt = num.sum() / den.sum() if den.sum() > 0 else np.nan
    out = {}
    for k in ("init", "task"):
        d = W[k] @ den
        out[k] = RC.ci(np.where(d > 0, (W[k] @ num) / np.maximum(d, 1e-12), np.nan))
    return pt, out["init"], out["task"]


def boot_ratio_diff(D, numA, denA, numB, denB, W=None):
    W = W or D.W
    pt = numA.sum() / denA.sum() - numB.sum() / denB.sum()
    out = {}
    for k in ("init", "task"):
        a = (W[k] @ numA) / np.maximum(W[k] @ denA, 1e-12)
        b = (W[k] @ numB) / np.maximum(W[k] @ denB, 1e-12)
        out[k] = RC.ci(a - b)
    return pt, out["init"], out["task"]


def subset_weights(D, keep, n_boot=None, seed=20261118):
    """Bootstrap weights over the KEPT scenes only (resampled within task among kept scenes), zero elsewhere.
    Same generator and seed as rep_common.boot_weights; for keep = all scenes this IS D.W."""
    keep = np.asarray(keep, bool)
    n_boot = n_boot or D.B
    idx = np.flatnonzero(keep)
    w = RC.boot_weights(D.g_task[idx], n_boot, seed)
    out = {}
    for k in ("init", "task"):
        full = np.zeros((n_boot, len(keep)))
        full[:, idx] = w[k]
        out[k] = full
    return out


def f1(x, d=1, scale=100.0, signed=False):
    if x is None or not np.isfinite(x):
        return "-"
    return f"{scale * x:+.{d}f}" if signed else f"{scale * x:.{d}f}"


def fci(c, d=1, scale=100.0, signed=False):
    if c is None or not all(np.isfinite(c)):
        return "-"
    if signed:
        return f"[{scale * c[0]:+.{d}f}, {scale * c[1]:+.{d}f}]"
    return f"[{scale * c[0]:.{d}f}, {scale * c[1]:.{d}f}]"


def table(rows, header):
    return RC.fmt_table(rows, header)


def write_csv(df, name):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.csv"
    tmp = OUT / f".{name}.csv.tmp"
    pd.DataFrame(df).to_csv(tmp, index=False)
    os.replace(tmp, p)
    return p


def write_fragment(name, text):
    SCR.mkdir(parents=True, exist_ok=True)
    RC.atomic_write_text(SCR / f"{name}.md", text)


def jdump(obj, name):
    SCR.mkdir(parents=True, exist_ok=True)
    RC.atomic_write_text(SCR / f"{name}.json", json.dumps(obj, indent=1, default=float))
