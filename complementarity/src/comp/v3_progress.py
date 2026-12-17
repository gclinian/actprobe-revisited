"""Phase 3 (v3) follow-up, NOT pre-specified, descriptive only: progress (motion) checks and excludable gains.
Specification: docs/plan/PLAN_1223_V3.md section 10 (written before any of its numbers). Four items:

  (b) progress-matched pairs (10.3): same-scene AUROC of every score on the pair sets ALL / NEAR / FAR / NEAR3 /
      NEAR-L5, NEAR - ALL on the same resamples, and M7 - M4, M7 - M6, M6 - M4 on NEAR;
  (a) donor-progress bins for analysis B (10.4): the four-run combinations of B in three bins of the standardised
      motion gap of the two donor runs, D = Matched - Reversed per bin (point estimates only);
  (c) motion-score row for analysis A (10.5): Own, Peer, PeerIncl, R of the motion score through comp.v3_peer;
  (d) excludable gains (10.6): bounds read from the official table (standard library only, nothing estimated).

Shared definitions (10.2):
  motion m(i, c)  path_stats() below = a verbatim copy of complementarity/scripts/ou_diag.py path_stats (identity is
                  tested on all 3,000 episodes at c = 13 and 25 by scripts/v3_progress_tests.py). Position p_t =
                  comp.rq3_data.load_dataset().P[..., :3]; k = min(n_calls, c) (L = min(n_calls, 25) and c <= 25).
                  m_path = sum of |p_t - p_{t-1}| over t = 1..k-1; m_last5 = the last five of those intervals.
  motion score    -m (less motion = higher risk); no training seed; tie tolerance 0.
  sigma           sigma_task,f(c): sample sd (ddof 1) of m(., c) over the runs of the same task whose scene is NOT in
                  test fold f, in E and eligible at c (n_calls >= c); f = the test fold of the scene (comp.v3 'fold').
                  m_path and m_last5 have their own sigma.
  gap             g(i, j) = |m(i, c) - m(j, c)| / sigma_task,f(c) (one sigma per scene).
  sets            NEAR: g_path <= numpy.median(g_path over all same-scene pairs at c); NEAR3: g_path <=
                  numpy.quantile(g_path, 1/3); NEAR-L5: g_last5 <= median(g_last5); FAR = not NEAR; ALL = every pair.
                  Thresholds are computed once on the original sample and never inside a resample.
  subset stat     resample b: sum_{p in X} W_b[scene(p)] v_p / sum_{p in X} W_b[scene(p)], W = comp.pairs.boot_weights()
                  ['init'] (2,000 resamples, seed 20261118, scenes within task); v_p = seed-mean pair value. A resample
                  in which X has no weight gives NaN; it is dropped from the percentile interval and counted.

Run (on a server, in the mirror; CPU only):
  source complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress_tests.py
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress.py --small
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress.py
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
import pandas as pd

CUTOFFS = (13, 25)
SETS = ("ALL", "NEAR", "FAR", "NEAR3", "NEARL5")
SET_LABEL = {"ALL": "all same-scene pairs", "NEAR": "NEAR: g_path <= median(g_path)", "FAR": "FAR: not NEAR",
             "NEAR3": "NEAR3: g_path <= quantile(g_path, 1/3)", "NEARL5": "NEAR-L5: g_last5 <= median(g_last5)"}
DELTA = 0.03
STATUS = "not pre-specified; proposed after the v3 results were seen; descriptive"


# ----------------------------------------------------------------------------------------------------------------
# motion statistic (verbatim copy of complementarity/scripts/ou_diag.py path_stats; identity tested)
def path_stats(d, c: int) -> dict:
    """Label-free motion statistics of every episode from the proprioception P (end-effector position = P[..., :3])
    at the calls 0..min(L, c)-1: path = sum of |p_t - p_{t-1}| over those calls; last5 = sum over the five intervals
    ending at the last call used (calls k-5..k-1, k = min(L, c); fewer if k < 6)."""
    pos = np.asarray(d.P[..., :3], float)
    step = np.linalg.norm(np.diff(pos, axis=1), axis=-1)          # (N, T-1): interval t-1 -> t
    k = np.minimum(np.asarray(d.L), c)
    path = np.array([step[i, :max(k[i] - 1, 0)].sum() for i in range(d.N)])
    last5 = np.array([step[i, max(k[i] - 1 - 5, 0):max(k[i] - 1, 0)].sum() for i in range(d.N)])
    return dict(path=path, last5=last5, k=k)


# ----------------------------------------------------------------------------------------------------------------
# sigma, gap, sets (pure functions on arrays)
def sigma_task_fold(m: np.ndarray, task: np.ndarray, fold: np.ndarray, elig: np.ndarray) -> tuple:
    """(sig (N,), table): sig[i] = sample sd (ddof 1) of m over the eligible runs of task(i) whose test fold is not
    fold(i). table: one row per (task, fold) with n_used, folds_used, sd. Raises if fewer than 2 runs are used."""
    m = np.asarray(m, float)
    task = np.asarray(task).astype(str)
    fold = np.asarray(fold, int)
    elig = np.asarray(elig, bool)
    sig = np.full(len(m), np.nan)
    rows = []
    for t in sorted(set(task.tolist())):
        for f in sorted(set(fold[task == t].tolist())):
            use = (task == t) & (fold != f) & elig
            assert use.sum() >= 2, (t, f, int(use.sum()))
            assert not np.any(fold[use] == f), "sigma uses a run of its own test fold"
            sd = float(np.std(m[use], ddof=1))
            sig[(task == t) & (fold == f)] = sd
            rows.append(dict(task=t, fold=f, n_used=int(use.sum()),
                             folds_used=";".join(str(x) for x in sorted(set(fold[use].tolist()))), sd=sd))
    return sig, pd.DataFrame(rows)


def gap(m: np.ndarray, sig: np.ndarray, a_idx: np.ndarray, b_idx: np.ndarray) -> np.ndarray:
    """|m(a) - m(b)| / sigma; the two runs must share sigma (same scene, hence same task and fold)."""
    a_idx, b_idx = np.asarray(a_idx, int), np.asarray(b_idx, int)
    assert np.array_equal(sig[a_idx], sig[b_idx]), "the two runs of a pair have different sigma"
    s = sig[a_idx]
    assert np.isfinite(s).all() and (s > 0).all()
    return np.abs(m[a_idx] - m[b_idx]) / s


def pair_sets(g_path: np.ndarray, g_last5: np.ndarray) -> tuple:
    """({set: bool mask}, thresholds) for ALL / NEAR / FAR / NEAR3 / NEARL5 (spec 10.2; numpy defaults)."""
    med = float(np.median(g_path))
    q3 = float(np.quantile(g_path, 1 / 3))
    med5 = float(np.median(g_last5))
    near = g_path <= med
    sets = {"ALL": np.ones(len(g_path), bool), "NEAR": near, "FAR": ~near, "NEAR3": g_path <= q3,
            "NEARL5": g_last5 <= med5}
    return sets, dict(median_g_path=med, quantile13_g_path=q3, median_g_last5=med5)


# ----------------------------------------------------------------------------------------------------------------
# subset statistic on the shared resamples
def subset_dist(values, gi: np.ndarray, X: np.ndarray, W: np.ndarray) -> np.ndarray:
    """Per resample sum_{p in X} W[b, gi_p] v_p / sum_{p in X} W[b, gi_p]. values (n,) -> (B,), (K, n) -> (K, B);
    NaN where the subset has no weight."""
    v = np.asarray(values, float)
    one = v.ndim == 1
    v = np.atleast_2d(v)
    X = np.asarray(X, bool).astype(float)
    G = W.shape[1]
    gi = np.asarray(gi, int)
    N_ = np.bincount(gi, weights=X, minlength=G)
    S_ = np.stack([np.bincount(gi, weights=x * X, minlength=G) for x in v])
    den = W @ N_
    num = S_ @ W.T
    with np.errstate(invalid="ignore", divide="ignore"):
        bt = np.where(den > 0, num / np.where(den > 0, den, 1.0), np.nan)
    return bt[0] if one else bt


def subset_dist_bruteforce(values, gi, X, W, rows) -> np.ndarray:
    """Plain-loop reference of subset_dist for one value vector and the resamples in rows."""
    out = []
    for b in rows:
        num = den = 0.0
        for p in range(len(values)):
            if X[p]:
                w = W[b, int(gi[p])]
                num += w * float(values[p])
                den += w
        out.append(num / den if den > 0 else np.nan)
    return np.array(out)


def ci95(dist: np.ndarray) -> tuple:
    """95% percentile interval with non-finite resamples dropped (comp.pairs.percentile_ci) and the drop count."""
    from comp import pairs as CP
    lo, hi = CP.percentile_ci(dist, 0.95)
    return lo, hi, int((~np.isfinite(np.asarray(dist, float))).sum())


def subset_stat(v: np.ndarray, gi: np.ndarray, X: np.ndarray, W: np.ndarray) -> dict:
    """Point (pair mean over X), (B,) distribution, 95% interval and number of dropped resamples."""
    X = np.asarray(X, bool)
    dist = subset_dist(v, gi, X, W)
    lo, hi, nd = ci95(dist)
    return dict(point=float(np.asarray(v, float)[X].mean()), dist=dist, lo=lo, hi=hi, n_drop=nd)


def diff_stat(a: dict, b: dict) -> dict:
    """a - b on the same resamples (both from subset_stat)."""
    dist = a["dist"] - b["dist"]
    lo, hi, nd = ci95(dist)
    return dict(point=a["point"] - b["point"], dist=dist, lo=lo, hi=hi, n_drop=nd)


# ----------------------------------------------------------------------------------------------------------------
# reading words (spec 10.2)
def word_level(lo: float, hi: float) -> str:
    """AUROC-type level read against 0.5."""
    if lo > 0.5:
        return "above 0.5"
    if hi < 0.5:
        return "below 0.5"
    return "cannot be distinguished from 0.5"


def word_diff(lo: float, hi: float) -> str:
    """Difference read against 0."""
    if lo > 0:
        return "above 0"
    if hi < 0:
        return "below 0"
    return "cannot be distinguished from 0"


def step_class(lo: float, hi: float) -> int:
    """Steps 1-3 of the (b) reading table: 1 = lower bound > 0.5, 2 = upper bound < 0.5, 3 = otherwise."""
    return 1 if lo > 0.5 else (2 if hi < 0.5 else 3)


# ----------------------------------------------------------------------------------------------------------------
# (a) four-run combinations of analysis B
def scene_quads(M: np.ndarray, fail_local: np.ndarray, pairs_local: list, tol: float) -> dict:
    """All (F, S, F', S') of one scene in the enumeration order of comp.v3_swap.pair_conditions (F' over the other
    failures, S' over the other successes, meshgrid 'ij').
    M (S, n, n) = s(receiver a, donor b); returns arrays per combination: pair (index into pairs_local), f, s, fp, sp
    (local indices), matched (S, K), reversed (S, K)."""
    from comp import pairs as CP
    F = np.flatnonzero(fail_local == 1)
    Sx = np.flatnonzero(fail_local == 0)
    out = dict(pair=[], f=[], s=[], fp=[], sp=[], matched=[], reversed=[])
    for q, (f, s) in enumerate(pairs_local):
        fp, sp = np.meshgrid(F[F != f], Sx[Sx != s], indexing="ij")
        fp, sp = fp.ravel(), sp.ravel()
        mt = CP.compare_scores(M[:, f, fp], M[:, s, sp], tol)
        rv = CP.compare_scores(M[:, f, sp], M[:, s, fp], tol)
        K = len(fp)
        out["pair"].append(np.full(K, q))
        out["f"].append(np.full(K, f))
        out["s"].append(np.full(K, s))
        out["fp"].append(fp)
        out["sp"].append(sp)
        out["matched"].append(mt)
        out["reversed"].append(rv)
    res = {k: np.concatenate(out[k]) for k in ("pair", "f", "s", "fp", "sp")}
    res["matched"] = np.concatenate(out["matched"], axis=1)
    res["reversed"] = np.concatenate(out["reversed"], axis=1)
    return res


def scene_quads_bruteforce(M, fail_local, pairs_local, tol) -> list:
    """Plain-loop reference: [(pair, f, s, fp, sp, matched per seed tuple, reversed per seed tuple)]."""
    def h(a, b):
        d = a - b
        return 1.0 if d > tol else (0.5 if d >= -tol else 0.0)
    out = []
    n = len(fail_local)
    for q, (f, s) in enumerate(pairs_local):
        for fp in range(n):
            if fail_local[fp] != 1 or fp == f:
                continue
            for sp in range(n):
                if fail_local[sp] != 0 or sp == s:
                    continue
                mt = tuple(h(M[k, f, fp], M[k, s, sp]) for k in range(M.shape[0]))
                rv = tuple(h(M[k, f, sp], M[k, s, fp]) for k in range(M.shape[0]))
                out.append((q, f, s, fp, sp, mt, rv))
    return out


def tertile_bins(g: np.ndarray) -> tuple:
    """(bin (n,) in 1, 2, 3; q1, q2) with q1, q2 = numpy.quantile(g, [1/3, 2/3]); T1: g <= q1; T2: q1 < g <= q2;
    T3: g > q2."""
    q1, q2 = (float(x) for x in np.quantile(g, [1 / 3, 2 / 3]))
    b = np.where(g <= q1, 1, np.where(g <= q2, 2, 3))
    return b, q1, q2


def two_level_mean(pair_key: np.ndarray, x: np.ndarray, sel: np.ndarray) -> tuple:
    """Mean over pairs (with at least one selected combination) of the mean of x over that pair's selected
    combinations. Returns (value, number of pairs)."""
    sel = np.asarray(sel, bool)
    if not sel.any():
        return np.nan, 0
    k = np.asarray(pair_key)[sel]
    v = np.asarray(x, float)[sel]
    u, inv = np.unique(k, return_inverse=True)
    s = np.bincount(inv.ravel(), weights=v)
    n = np.bincount(inv.ravel())
    return float((s / n).mean()), int(len(u))


# ----------------------------------------------------------------------------------------------------------------
# (d) bounds from the official table (standard library only)
D_CANDIDATES = ("G-dfusion", "G-dvision", "A-13-wi-M6mM4", "A-13-wi-M7mM4", "A-25-wi-M6mM4", "A-25-wi-M7mM6",
                "A-25-wi-M7mM4")
D_PRIMARY_975 = {
    "G-dfusion": ("complementarity/results/02_rq2/fusion_diff.csv",
                  {"c": "13", "calib": "val", "fusion": "STAC-Single + SAFE-LSTM", "minus": "STAC-Single"}),
    "G-dvision": ("complementarity/results/03_rq3_vision/delta_vision_main.csv",
                  {"run": "main", "contrast": "M7 - M6", "probe": "lstm", "c": "13"}),
}


def _pick_csv(path: Path, sel: dict) -> dict:
    with open(path, newline="") as f:
        rows = [r for r in csv.DictReader(f) if all(r[k] == v for k, v in sel.items())]
    assert len(rows) == 1, (str(path), sel, len(rows))
    return rows[0]


def _fmt_signed(x: float, dec: int = 3) -> str:
    return ("+" if x >= 0 else "-") + f"{abs(x):.{dec}f}"


def bounds_rows(repo: Path) -> list:
    """(d): one dict per candidate id of spec 10.6 (standard library only; nothing estimated).
    included = lo95 <= 0 <= hi95 of the source row (0-1, unrounded); X = hi95; for the two pre-specified primaries the
    97.5% upper bound init_hi_975 of the phase-1 file is also read, checked against the note column of the official
    table (rounded to 3 decimals) and used for the wording; reaches_delta = wording bound >= 0.03."""
    repo = Path(repo)
    off_path = repo / "complementarity/results/09_phase2_summary/official_table.csv"
    with open(off_path, newline="") as f:
        off = {}
        for r in csv.DictReader(f):
            off.setdefault(r["id"], r)            # first occurrence (as drop_duplicates('id') of the earlier scripts)
    out = []
    for cid in D_CANDIDATES:
        r = off[cid]
        pt, lo, hi = float(r["point"]), float(r["lo95"]), float(r["hi95"])
        row = dict(source_id=cid, policy=r["policy"], monitor_or_score=r["monitor_or_score"],
                   cutoff_calls=int(r["cutoff_calls"]), pairing=r["pairing"], n_pairs=int(r["n_pairs"]),
                   n_scenes=int(r["n_scenes"]), n_tasks=int(r["n_tasks"]), value=pt, lo95=lo, hi95=hi,
                   value_pts=round(100 * pt, 1), lo_pts=round(100 * lo, 1), hi_pts=round(100 * hi, 1),
                   source_status=r["status"], source_reading=r["reading"], source_note=r["note"],
                   source_interval=r["interval_type"])
        if hi < 0:
            row.update(included=False, exclusion_reason="hi95 < 0 (reading 'lower'): not a candidate for an "
                                                        "excludable gain (rule of spec 10.6)")
        elif lo <= 0 <= hi:
            row.update(included=True, exclusion_reason="")
        else:
            row.update(included=False, exclusion_reason="lo95 > 0: the interval excludes 0")
        row["X"] = hi
        row["X_pts"] = round(100 * hi, 1)
        if cid in D_PRIMARY_975:
            fn, sel = D_PRIMARY_975[cid]
            p = _pick_csv(repo / fn, sel)
            h975 = float(p["init_hi_975"])
            l975 = float(p["init_lo_975"])
            note_txt = f"97.5% [{_fmt_signed(l975)}, {_fmt_signed(h975)}]"
            assert note_txt in r["note"], (cid, note_txt, r["note"])
            assert abs(float(p["point"]) - pt) <= 1e-12 and abs(float(p["init_hi"]) - hi) <= 1e-12, cid
            row.update(X975=h975, X975_pts=round(100 * h975, 1), lo975=l975, source_975_file=fn,
                       source_975_selector="; ".join(f"{k}={v}" for k, v in sel.items()) + "; column=init_hi_975",
                       note_975_agrees=True, wording_bound="97.5% upper bound", wording_value=h975)
        else:
            row.update(X975=None, X975_pts=None, lo975=None, source_975_file="", source_975_selector="",
                       note_975_agrees=None, wording_bound="95% upper bound", wording_value=hi)
        row["reaches_delta"] = bool(row["wording_value"] >= DELTA)
        if cid == "G-dvision":
            row["duplicate_note"] = "same number as A-13-wi-M7mM6 (listed once)"
        else:
            row["duplicate_note"] = ""
        out.append(row)
    return out
