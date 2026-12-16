"""Phase-2 batch 1 (pre-registration addendum, section A): matched pairs of three kinds and their scene bootstrap.

EXPLORATORY analysis (proposed after the phase-1 results were seen; addendum, status paragraph).

Pairs (addendum A2). A pair is one (failed, successful) pair of episodes that are both in set E, of the same task and
of the same TEST fold, whose successful episode is still running at the cutoff (n_calls >= c):

  within-scene   both episodes in the same scene (cell = task, init). Identical to comp.pairs.build_pairs(c).
  cross-scene    different scenes of the same task and the same test fold.
  same-task      the union of the two.

Same-task pairs whose two episodes are in different test folds are excluded (their scores come from different fold
models); their number is reported (PairTable.info). Scenes are grouped into folds, so a within-scene pair is always
inside one fold.

Statistic and bootstrap (addendum A3). Per pair a value (1 / 0.5 / 0 for AUROC, tolerance 1e-6, or any number). The
resamples are those of comp.pairs.boot_weights() (2,000, seed 20261118; the SAME draws as every phase-1 number):

  'init'  scenes resampled with replacement within their task; w_i = multiplicity of scene i.
          weight of a within-scene pair of scene i        = w_i
          weight of a cross-scene pair of scenes i and j  = w_i * w_j
          (the resampled data set holds w_i copies of scene i; pairs are formed inside each copy and between any copy
          of i and any copy of j != i; pairs between two copies of the SAME scene are not formed)
  'task'  tasks resampled with replacement; a task drawn m times gives weight m to every one of its pairs (pairs are
          formed only inside one copy of a task).

  statistic per resample = sum(weight * pair value) / sum(weight); every difference (and D) is computed per resample on
  the same resamples. Implementation: pairs are grouped by their (failing scene, successful scene) combination; the
  weight of a combination is one column of a (B, U) matrix, so any per-pair value vector (or K of them) and any subset
  of pairs costs one matrix product.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from comp import pairs as CP

PAIRINGS = ("within", "cross", "same_task")
PAIRING_LABEL = {"within": "within-scene", "cross": "cross-scene", "same_task": "same-task",
                 "cross_restricted": "cross-scene, both scenes with a within-scene pair"}
TOL = 1e-6


# ----------------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class PairTable:
    """Pairs at one cutoff; arrays aligned, one entry per pair. Episode indices refer to the episode frame rows."""
    c: int
    f_idx: np.ndarray          # row of the failing episode
    s_idx: np.ndarray          # row of the successful episode
    f_key: np.ndarray
    s_key: np.ndarray
    gf: np.ndarray             # scene (cell) index of the failing episode
    gs: np.ndarray             # scene index of the successful episode
    task: np.ndarray           # task string
    fold: np.ndarray           # test fold (same for both episodes)
    within: np.ndarray         # bool: same scene
    n_scenes_total: int = 500  # number of scene columns of the bootstrap weights
    info: dict = field(default_factory=dict, compare=False)

    def __len__(self):
        return len(self.f_idx)

    @property
    def n_pairs(self) -> int:
        return len(self.f_idx)

    @property
    def n_scenes(self) -> int:
        return len(set(self.gf.tolist()) | set(self.gs.tolist()))

    @property
    def n_tasks(self) -> int:
        return len(set(self.task.tolist()))

    def subset(self, mask) -> "PairTable":
        m = np.asarray(mask)
        return PairTable(self.c, self.f_idx[m], self.s_idx[m], self.f_key[m], self.s_key[m], self.gf[m], self.gs[m],
                         self.task[m], self.fold[m], self.within[m], self.n_scenes_total, self.info)

    def pairing(self, name: str) -> "PairTable":
        if name == "within":
            return self.subset(self.within)
        if name == "cross":
            return self.subset(~self.within)
        if name == "same_task":
            return self
        if name == "cross_restricted":
            return self.subset(self.cross_restricted_mask())
        raise KeyError(name)

    def cross_restricted_mask(self) -> np.ndarray:
        """Cross-scene pairs whose two scenes both have at least one within-scene pair at this cutoff (addendum A4)."""
        sc = set(self.gf[self.within].tolist())
        ok = np.array([a in sc and b in sc for a, b in zip(self.gf.tolist(), self.gs.tolist())], bool)
        return (~self.within) & ok

    def table(self) -> pd.DataFrame:
        return pd.DataFrame(dict(c=self.c, fail_key=self.f_key, success_key=self.s_key, fail_scene=self.gf,
                                 success_scene=self.gs, task=self.task, fold=self.fold,
                                 pairing=np.where(self.within, "within", "cross")))


def build_pair_table(eps: pd.DataFrame, c: int, n_scenes_total: int | None = None) -> PairTable:
    """Eligible pairs of addendum A2 at cutoff c from an episode frame with columns
       key, g (scene index 0..G-1), task, fold, fail (1 = failure), n_calls, in_E.
    Order: within-scene pairs first, sorted by (scene, failing row, successful row) (= the order of comp.pairs), then
    cross-scene pairs sorted by (task, fold, failing row, successful row).
    info: per-task counts of excluded pairs (different test folds; successful episode not running at c)."""
    e = eps.reset_index(drop=True)
    E = e[e.in_E == 1]
    G = int(n_scenes_total if n_scenes_total is not None else e.g.max() + 1)
    rows_w, rows_x = [], []
    excl = {}
    for t, et in E.groupby("task", sort=True):
        F = et[et.fail == 1]
        S = et[et.fail == 0]
        Sr = S[S.n_calls >= c]
        Sn = S[S.n_calls < c]
        fF = F.fold.to_numpy()
        # same task, success running, different test folds: excluded
        diff_fold = int(sum((Sr.fold.to_numpy()[None, :] != fF[:, None]).sum(1))) if len(F) and len(Sr) else 0
        # same task, same fold, success NOT running at c: excluded by the still-running rule (within / cross)
        nr_w = nr_x = 0
        for fi in F.itertuples():
            m = Sn.fold.to_numpy() == fi.fold
            same = Sn.g.to_numpy()[m] == fi.g
            nr_w += int(same.sum())
            nr_x += int((~same).sum())
        excl[t] = dict(excluded_diff_fold=diff_fold, excluded_not_running_within=nr_w,
                       excluded_not_running_cross=nr_x)
        for fi in F.itertuples():
            for si in Sr[Sr.fold == fi.fold].itertuples():
                r = (fi.Index, si.Index, fi.key, si.key, int(fi.g), int(si.g), t, fi.fold)
                (rows_w if fi.g == si.g else rows_x).append(r)
    rows_w.sort(key=lambda r: (r[4], r[0], r[1]))
    rows_x.sort(key=lambda r: (r[6], str(r[7]), r[0], r[1]))
    rows = rows_w + rows_x
    a = list(zip(*rows)) if rows else [[]] * 8
    within = np.array([True] * len(rows_w) + [False] * len(rows_x), bool)
    return PairTable(c, np.array(a[0], int), np.array(a[1], int), np.array(a[2], dtype=object),
                     np.array(a[3], dtype=object), np.array(a[4], int), np.array(a[5], int),
                     np.array(a[6], dtype=object), np.array(a[7]), within, G, info=dict(excluded=excl))


def real_episode_frame() -> pd.DataFrame:
    """The 3,000 episodes (episodes.csv order) with g = comp.pairs.cells() index and fold = test fold 0..4."""
    from comp import data as CD
    e = CD.episodes()
    cl, _, _ = CP.cells()
    gix = {g: i for i, g in enumerate(cl)}
    fo = CD.folds()
    out = pd.DataFrame(dict(key=e.key.astype(str), g=[gix[x] for x in e.cell], task=e.task.astype(str),
                            fold=[int(str(fo[k]).split("_")[-1]) for k in e.key], fail=e.fail.astype(int),
                            n_calls=e.n_calls.astype(int), in_E=e.in_E.astype(int)))
    return out


def eligible_pairs(c: int, check_cp: bool = True) -> PairTable:
    """Pairs of addendum A2 on the real data; asserts that the within-scene subset is exactly comp.pairs.build_pairs(c)
    (same pairs, same order)."""
    T = build_pair_table(real_episode_frame(), c, n_scenes_total=len(CP.cells()[0]))
    if check_cp:
        P = CP.build_pairs(c)
        W = T.pairing("within")
        assert W.n_pairs == P.n_pairs, (W.n_pairs, P.n_pairs)
        assert np.array_equal(W.f_key.astype(str), P.f_key.astype(str)), "within-scene failing keys differ"
        assert np.array_equal(W.s_key.astype(str), P.s_key.astype(str)), "within-scene successful keys differ"
        assert np.array_equal(W.gf, P.gi) and np.array_equal(W.gs, P.gi)
    return T


# ----------------------------------------------------------------------------------------------------------------
# pair values
def pair_values_seeds(score: np.ndarray, T: PairTable, tol: float = TOL) -> np.ndarray:
    """(S, n_pairs) pair values of an (S, N) score array (rows = training seeds, columns = episode rows)."""
    s = np.atleast_2d(np.asarray(score, float))
    return np.stack([CP.compare_scores(x[T.f_idx], x[T.s_idx], tol) for x in s])


# ----------------------------------------------------------------------------------------------------------------
# bootstrap
def combo_weights(T: PairTable, W: np.ndarray, rule: str) -> tuple:
    """(Wu (B, U), u (n_pairs,)): weight of every (failing scene, successful scene) combination per resample.
    rule 'product' (scene bootstrap): w_i for a within-scene combination (i, i), w_i * w_j for i != j;
    rule 'single' (task bootstrap): w of the failing scene (= the task multiplicity, same for both scenes)."""
    G = W.shape[1]
    code = T.gf.astype(np.int64) * G + T.gs.astype(np.int64)
    uc, u = np.unique(code, return_inverse=True)
    i, j = uc // G, uc % G
    if rule == "product":
        Wu = np.where((i == j)[None, :], W[:, i], W[:, i] * W[:, j])
    elif rule == "single":
        if not np.array_equal(W[:, i], W[:, j]):
            raise ValueError("rule 'single' needs equal weights for the two scenes of a pair (task bootstrap)")
        Wu = W[:, i]
    else:
        raise KeyError(rule)
    return Wu, u.ravel()


RULE = {"init": "product", "task": "single"}


def boot_distribution(values, T: PairTable, scheme: str = "init", W: np.ndarray | None = None,
                      rule: str | None = None) -> np.ndarray:
    """Bootstrap distribution of the weighted pair mean. values (n,) -> (B,); (K, n) -> (K, B).
    W: (B, G) multiplicities (default comp.pairs.boot_weights()[scheme]); rule default RULE[scheme]."""
    if W is None:
        W = CP.boot_weights()[scheme]
    rule = rule or RULE[scheme]
    v = np.asarray(values, float)
    one = v.ndim == 1
    v = np.atleast_2d(v)
    assert v.shape[1] == len(T), (v.shape, len(T))
    Wu, u = combo_weights(T, W, rule)
    U = Wu.shape[1]
    N = np.bincount(u, minlength=U).astype(float)
    S = np.stack([np.bincount(u, weights=x, minlength=U) for x in v])
    den = Wu @ N
    num = S @ Wu.T
    bt = np.where(den > 0, num / np.maximum(den, 1e-300), np.nan)
    return bt[0] if one else bt


# ----------------------------------------------------------------------------------------------------------------
@dataclass
class Est:
    """A point estimate with its bootstrap distributions (same resamples for every Est) and per-seed values.
    Supports a - b (per resample, per seed) for paired differences and differences of differences (D)."""
    point: float
    dist: dict                       # {"init": (B,), "task": (B,)}
    per_seed: list | None = None
    n_pairs: int = 0
    n_scenes: int = 0
    n_tasks: int = 0

    def __sub__(self, o: "Est") -> "Est":
        ps = None
        if self.per_seed is not None and o.per_seed is not None and len(self.per_seed) == len(o.per_seed):
            ps = [a - b for a, b in zip(self.per_seed, o.per_seed)]
        same = (self.n_pairs, self.n_scenes, self.n_tasks) == (o.n_pairs, o.n_scenes, o.n_tasks)
        return Est(self.point - o.point, {k: self.dist[k] - o.dist[k] for k in self.dist}, ps,
                   self.n_pairs if same else -1, self.n_scenes if same else -1, self.n_tasks if same else -1)

    def ci(self, scheme="init", level=0.95):
        return CP.percentile_ci(self.dist[scheme], level)

    def row(self) -> dict:
        r = dict(point=self.point)
        for sc in ("init", "task"):
            for lv, suf in ((0.95, ""), (0.975, "_975")):
                lo, hi = self.ci(sc, lv)
                r[f"{sc}_lo{suf}"], r[f"{sc}_hi{suf}"] = lo, hi
        for i in range(3):
            r[f"seed{i}"] = self.per_seed[i] if self.per_seed is not None and i < len(self.per_seed) else np.nan
        r["sd_seeds"] = (float(np.std(self.per_seed, ddof=1)) if self.per_seed is not None and len(self.per_seed) > 1
                         else np.nan)
        r["n_pairs"], r["n_scenes"], r["n_tasks"] = self.n_pairs, self.n_scenes, self.n_tasks
        return r


def estimate(values_seeds: np.ndarray, T: PairTable, schemes=("init", "task"), W: dict | None = None) -> Est:
    """Seed mean of the pair-weighted mean of per-pair values (S, n) (or (n,)); distributions per scheme."""
    v = np.atleast_2d(np.asarray(values_seeds, float))
    m = v.mean(0)
    dist = {sc: boot_distribution(m, T, sc, None if W is None else W[sc]) for sc in schemes}
    ps = [float(x.mean()) for x in v] if v.shape[0] > 1 else None
    return Est(float(m.mean()) if len(m) else np.nan, dist, ps, T.n_pairs, T.n_scenes, T.n_tasks)
