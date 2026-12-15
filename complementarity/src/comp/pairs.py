"""Same-scene matched pairs, pair values, same-scene AUROC and the bootstrap of part 2.

Definitions (pre-registration sections 1-2; identical to audit/scripts/rep_analysis.py build_pairs / pair_stats and
audit/scripts/rep_probes.py analyze):

  cell        one (task, init) of LIBERO-10; 500 cells, ordered by sorted (task string, init)
  set E       episodes with in_E == 1 (exact replicates of one scene)
  pair        (failed, successful) episodes of E in the same cell; at cutoff c only pairs whose SUCCESSFUL episode is
              still running at c (n_calls >= c) are kept
  score       running max of the per-call score over calls 0..c-1 (comp.data.score_at)
  pair value  1 if the failing episode scores higher, 0.5 tie (|diff| <= tol), 0 lower
              tol = 0 (exact) for stac_single / tce, 1e-6 for learned detectors
  AUROC       same-scene AUROC = mean pair value over all pairs (pair-weighted)
  seed mean   learned detectors: mean over seeds 0-2 of the per-pair values; its interval is recomputed per resample
  bootstrap   2,000 percentile resamples, numpy default_rng(20261118), the SAME weights as part 2:
                'init' = cells resampled with replacement within their task (task mix fixed),
                'task' = tasks resampled with replacement with all their cells;
              statistic per resample = sum(w_cell * sum of pair values in cell) / sum(w_cell * pairs in cell)
  difference  per pair value(A) - value(B) on the same pairs, same resamples

Any per-pair quantity (an indicator that two detectors disagree, a fused-score pair value, ...) can be passed to
bootstrap(): the statistic is always the pair-weighted mean with the resamples above.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from typing import Mapping, Sequence

import numpy as np
import pandas as pd

from comp import data as CD

BOOT_SEED = 20261118
N_BOOT = 2000
LEVELS = (0.95, 0.975)       # 0.975 = Holm-ready interval for a family of two at alpha 0.05
SCHEMES = ("init", "task")


# ----------------------------------------------------------------------------------------------------------------
# cells and bootstrap weights
@lru_cache(maxsize=1)
def cells() -> tuple:
    """(cells, g_task, tasks): cells = sorted list of the 500 (task, init); g_task[i] = index of the cell's task in
    tasks = sorted task strings. Same order as rep_analysis.Data.inits / g_task."""
    e = CD.episodes()
    cl = sorted(set(e.cell))
    tasks = sorted({t for t, _ in cl})
    tix = {t: i for i, t in enumerate(tasks)}
    g_task = np.array([tix[t] for t, _ in cl])
    return cl, g_task, tasks


def boot_weights_raw(groups_task, n_boot: int, seed: int) -> dict:
    """Copy of audit/scripts/rep_common.boot_weights (same random stream). groups_task: (G,) task index per unit.
    Returns {'init': (B, G) multinomial counts within task, 'task': (B, G) task multiplicities}."""
    rng = np.random.default_rng(seed)
    gt = np.asarray(groups_task)
    G = len(gt)
    W = np.zeros((n_boot, G))
    for t in np.unique(gt):
        idx = np.flatnonzero(gt == t)
        W[:, idx] = rng.multinomial(len(idx), np.full(len(idx), 1 / len(idx)), size=n_boot)
    tasks = np.unique(gt)
    mt = rng.multinomial(len(tasks), np.full(len(tasks), 1 / len(tasks)), size=n_boot).astype(float)
    tix = {t: i for i, t in enumerate(tasks)}
    WT = mt[:, [tix[t] for t in gt]]
    return {"init": W, "task": WT}


@lru_cache(maxsize=4)
def boot_weights(n_boot: int = N_BOOT, seed: int = BOOT_SEED) -> dict:
    """Bootstrap weights over the 500 cells, identical to part 2 (rep_analysis.Data.W). Do not modify in place."""
    _, g_task, _ = cells()
    return boot_weights_raw(g_task, n_boot, seed)


def percentile_ci(bt: np.ndarray, level: float = 0.95) -> tuple:
    """Percentile interval of a bootstrap distribution, NaN resamples dropped (as rep_common.ci)."""
    v = np.asarray(bt, float)
    v = v[np.isfinite(v)]
    if not len(v):
        return (np.nan, np.nan)
    a = round(50.0 * (1.0 - level), 10)
    return (float(np.percentile(v, a)), float(np.percentile(v, 100.0 - a)))


# ----------------------------------------------------------------------------------------------------------------
# pairs
@dataclass(frozen=True)
class PairSet:
    """Matched pairs at one cutoff. Arrays are aligned (one entry per pair)."""
    c: int
    f_key: np.ndarray       # failing episode key
    s_key: np.ndarray       # successful episode key
    gi: np.ndarray          # cell index into cells()[0]
    task: np.ndarray        # task string
    init: np.ndarray        # initial-state index
    Lf: np.ndarray          # n_calls of the failing episode
    Ls: np.ndarray          # n_calls of the successful episode

    def __len__(self):
        return len(self.f_key)

    @property
    def n_pairs(self) -> int:
        return len(self.f_key)

    @property
    def n_cells(self) -> int:
        return len(set(self.gi.tolist()))

    @property
    def n_tasks(self) -> int:
        return len(set(self.task.tolist()))

    def subset(self, mask) -> "PairSet":
        m = np.asarray(mask)
        return PairSet(self.c, self.f_key[m], self.s_key[m], self.gi[m], self.task[m], self.init[m], self.Lf[m],
                       self.Ls[m])

    def table(self) -> pd.DataFrame:
        """pair_id, task, init, cell index, failing key, successful key, n_calls of both."""
        return pd.DataFrame(dict(pair_id=[pair_id(f, s) for f, s in zip(self.f_key, self.s_key)], task=self.task,
                                 init=self.init, cell=self.gi, fail_key=self.f_key, success_key=self.s_key,
                                 fail_n_calls=self.Lf, success_n_calls=self.Ls))


def pair_id(f_key: str, s_key: str) -> str:
    return f"{f_key}||{s_key}"


@lru_cache(maxsize=1)
def all_pairs() -> PairSet:
    """Every (failed, successful) pair of E replicates inside one cell, before the cutoff filter (rep_analysis
    build_pairs(D, 'E') order: cells in order, failing then successful episodes in episodes.csv row order)."""
    cl, _, _ = cells()
    gix = {g: i for i, g in enumerate(cl)}
    E = CD.episodes_E()
    by = {}
    for r in E.itertuples():
        by.setdefault(r.cell, []).append(r)
    rows = []
    for g in cl:
        eps = by.get(g, [])
        F = [r for r in eps if r.fail == 1]
        S = [r for r in eps if r.fail == 0]
        for f in F:
            for s in S:
                rows.append((f.key, s.key, gix[g], g[0], g[1], int(f.n_calls), int(s.n_calls)))
    a = list(zip(*rows))
    return PairSet(0, np.array(a[0], dtype=object), np.array(a[1], dtype=object), np.array(a[2], int),
                   np.array(a[3], dtype=object), np.array(a[4], int), np.array(a[5], int), np.array(a[6], int))


@lru_cache(maxsize=16)
def build_pairs(c: int) -> PairSet:
    """Matched pairs at cutoff c (calls): successful episode still running at c (n_calls >= c)."""
    P = all_pairs()
    Q = P.subset(P.Ls >= c)
    return PairSet(c, Q.f_key, Q.s_key, Q.gi, Q.task, Q.init, Q.Lf, Q.Ls)


def common_pairs(*cutoffs: int) -> PairSet:
    """Pairs present at every given cutoff (c attribute = the largest cutoff)."""
    c = max(cutoffs)
    sets = [set(zip(build_pairs(x).f_key, build_pairs(x).s_key)) for x in cutoffs]
    keep = set.intersection(*sets)
    P = all_pairs()
    m = np.array([(f, s) in keep for f, s in zip(P.f_key, P.s_key)])
    Q = P.subset(m)
    return PairSet(c, Q.f_key, Q.s_key, Q.gi, Q.task, Q.init, Q.Lf, Q.Ls)


# ----------------------------------------------------------------------------------------------------------------
# pair values and statistics
def compare_scores(a, b, tol: float) -> np.ndarray:
    """1 if a > b + tol, 0.5 if |a - b| <= tol, 0 otherwise (element-wise). tol = 0 -> exact equality."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    if not (np.isfinite(a).all() and np.isfinite(b).all()):
        raise ValueError("non-finite scores")
    d = a - b
    return np.where(d > tol, 1.0, np.where(d >= -tol, 0.5, 0.0))


def pair_values(scores: Mapping, pairs: PairSet, tol: float) -> np.ndarray:
    """Per-pair values (n_pairs,) of ONE score dict {episode key: score at the cutoff}."""
    scores = CD.as_mapping(scores)
    a = np.fromiter((scores[k] for k in pairs.f_key), float, len(pairs))
    b = np.fromiter((scores[k] for k in pairs.s_key), float, len(pairs))
    return compare_scores(a, b, tol)


def _as_seed_list(scores) -> list:
    if isinstance(scores, (Mapping, pd.Series)):
        return [scores]
    return list(scores)


def pair_value_matrix(scores, pairs: PairSet, tol: float) -> np.ndarray:
    """(n_seeds, n_pairs): scores is one dict or a list of dicts (one per training seed)."""
    return np.stack([pair_values(s, pairs, tol) for s in _as_seed_list(scores)])


def bootstrap_distribution(values: np.ndarray, pairs: PairSet, scheme: str = "init", n_boot: int = N_BOOT,
                           seed: int = BOOT_SEED) -> np.ndarray:
    """(B,) bootstrap distribution of the pair-weighted mean of `values` (n_pairs,) or (K, n_pairs) -> (K, B)."""
    W = boot_weights(n_boot, seed)[scheme]
    G = W.shape[1]
    v = np.asarray(values, float)
    one = v.ndim == 1
    v = np.atleast_2d(v)
    N_ = np.bincount(pairs.gi, minlength=G).astype(float)
    S_ = np.stack([np.bincount(pairs.gi, weights=x, minlength=G) for x in v])
    den = W @ N_
    num = S_ @ W.T
    bt = np.where(den > 0, num / np.maximum(den, 1e-12), np.nan)
    return bt[0] if one else bt


@dataclass
class Stat:
    """Point estimate and percentile intervals of a pair-weighted mean (or of a seed mean / difference)."""
    point: float
    ci: dict = field(default_factory=dict)     # {(scheme, level): (lo, hi)}
    n_pairs: int = 0
    n_cells: int = 0
    n_tasks: int = 0
    per_seed: list | None = None               # per-seed point values (learned detectors)
    sd_seeds: float | None = None              # sd over seeds, ddof 1
    n_ties: int | None = None                  # pairs with value 0.5 (single-seed / deterministic only)
    values: np.ndarray | None = None           # per-pair values used (seed mean if several seeds)

    def lo(self, scheme="init", level=0.95):
        return self.ci[(scheme, level)][0]

    def hi(self, scheme="init", level=0.95):
        return self.ci[(scheme, level)][1]

    def row(self, prefix: str = "") -> dict:
        """Flat dict: point, init_lo / init_hi / task_lo / task_hi (95 %), *_975 (97.5 %), counts, seeds."""
        out = {f"{prefix}point": self.point, f"{prefix}n_pairs": self.n_pairs, f"{prefix}n_cells": self.n_cells,
               f"{prefix}n_tasks": self.n_tasks}
        for (sc, lv), (lo, hi) in self.ci.items():
            suf = "" if lv == 0.95 else f"_{int(round(lv * 1000))}"
            out[f"{prefix}{sc}_lo{suf}"] = lo
            out[f"{prefix}{sc}_hi{suf}"] = hi
        if self.per_seed is not None:
            for i, x in enumerate(self.per_seed):
                out[f"{prefix}seed{i}"] = x
            out[f"{prefix}sd_seeds"] = self.sd_seeds
        if self.n_ties is not None:
            out[f"{prefix}n_ties"] = self.n_ties
        return out


def bootstrap(values: np.ndarray, pairs: PairSet, levels=LEVELS, schemes=SCHEMES, n_boot: int = N_BOOT,
              seed: int = BOOT_SEED) -> Stat:
    """Point (pair-weighted mean) and percentile intervals of ANY per-pair quantity `values` (n_pairs,)."""
    v = np.asarray(values, float)
    assert v.shape == (len(pairs),), (v.shape, len(pairs))
    st = Stat(point=float(v.mean()), n_pairs=len(pairs), n_cells=pairs.n_cells, n_tasks=pairs.n_tasks, values=v)
    for sc in schemes:
        bt = bootstrap_distribution(v, pairs, sc, n_boot, seed)
        for lv in levels:
            st.ci[(sc, lv)] = percentile_ci(bt, lv)
    return st


def _resolve(scores, pairs: PairSet, tol):
    """scores: detector name (str), dict, or list of dicts -> (value matrix (K, n), tol used)."""
    if isinstance(scores, str):
        det = scores
        tol = CD.tie_tol(det) if tol is None else tol
        scores = CD.scores_at(det, pairs.c)
    if tol is None:
        raise ValueError("give tol for a score dict (1e-6 for learned scores, 0 for exact ties)")
    return pair_value_matrix(scores, pairs, tol), tol


def _pairs_of(cutoff_or_pairs) -> PairSet:
    return cutoff_or_pairs if isinstance(cutoff_or_pairs, PairSet) else build_pairs(int(cutoff_or_pairs))


def evaluate(scores, cutoff_or_pairs, tol: float | None = None, levels=LEVELS, schemes=SCHEMES,
             n_boot: int = N_BOOT, seed: int = BOOT_SEED) -> Stat:
    """Same-scene AUROC of a detector with bootstrap intervals.

    scores: a known detector name ('stac_single', 'safe_lstm', ...), or {episode key: score at the cutoff}, or a
            list of such dicts (one per training seed -> seed mean, interval of the seed mean).
            Scores must already be the score AT the cutoff (running max up to c-1 calls), e.g. comp.data.score_at.
    cutoff_or_pairs: cutoff c in calls (13, 25, ...) or a PairSet.
    tol: tie tolerance; default from the detector name (0 for stac_single / tce, 1e-6 learned); REQUIRED for dicts.
    """
    pairs = _pairs_of(cutoff_or_pairs)
    M, _ = _resolve(scores, pairs, tol)
    st = bootstrap(M.mean(0), pairs, levels, schemes, n_boot, seed)
    if M.shape[0] > 1:
        st.per_seed = [float(x.mean()) for x in M]
        st.sd_seeds = float(np.std(st.per_seed, ddof=1))
    else:
        st.n_ties = int((M[0] == 0.5).sum())
    return st


def difference(scores_a, scores_b, cutoff_or_pairs, tol_a: float | None = None, tol_b: float | None = None,
               levels=LEVELS, schemes=SCHEMES, n_boot: int = N_BOOT, seed: int = BOOT_SEED) -> Stat:
    """AUROC(A) - AUROC(B) on the same pairs and the same resamples (per pair: seed-mean value of A minus that of B).
    Arguments as in evaluate(). per_seed is filled when A has several seeds (seed s of A minus the seed mean of B)."""
    pairs = _pairs_of(cutoff_or_pairs)
    A, _ = _resolve(scores_a, pairs, tol_a)
    B, _ = _resolve(scores_b, pairs, tol_b)
    st = bootstrap(A.mean(0) - B.mean(0), pairs, levels, schemes, n_boot, seed)
    if A.shape[0] > 1:
        st.per_seed = [float((x - B.mean(0)).mean()) for x in A]
        st.sd_seeds = float(np.std(st.per_seed, ddof=1))
    return st


def per_task(values: np.ndarray, pairs: PairSet) -> pd.DataFrame:
    """Per-task pair counts, cell counts and mean pair value (no intervals)."""
    df = pd.DataFrame(dict(task=pairs.task, gi=pairs.gi, v=np.asarray(values, float)))
    g = df.groupby("task")
    return pd.DataFrame(dict(n_pairs=g.size(), n_cells=g.gi.nunique(), share=g.v.mean())).reset_index()


def evaluate_new(scores_by_key, c: int, tol: float = 1e-6, baseline: str | None = "stac_single",
                 levels=LEVELS) -> pd.DataFrame:
    """One-call entry point for a NEW detector (RQ2 fusion, RQ3 monitors).

    scores_by_key: {episode key: score at cutoff c} or a list of such dicts (one per training seed). Every episode of
                   the pairs at c must be present (KeyError otherwise). Keys = episodes.csv 'key'.
    Returns a one- or two-row DataFrame: row 'detector' (AUROC, intervals, counts, per-seed values) and, if baseline
    is given, row 'minus_<baseline>' (difference on the same pairs and resamples). Columns: point, init_lo, init_hi,
    task_lo, task_hi (95 %), init_lo_975 ... (97.5 %), n_pairs, n_cells, n_tasks, seed0.. / sd_seeds when seeds.
    """
    pairs = build_pairs(c)
    rows = [dict(row="detector", **evaluate(scores_by_key, pairs, tol, levels).row())]
    if baseline:
        rows.append(dict(row=f"minus_{baseline}",
                         **difference(scores_by_key, baseline, pairs, tol_a=tol, levels=levels).row()))
    return pd.DataFrame(rows)
