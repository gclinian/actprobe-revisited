"""Phase 3 (v3, EXPLORATORY) analysis B: Outcome-controlled Visual Swap (docs/plan/PLAN_1223_V3.md section 6).

Pure functions (no file I/O, no model): population, donor rounds, the four conditions per pair, the mismatch
distances and the weighted bootstrap. The inference lives in complementarity/scripts/v3_b_infer.py and uses the
phase-1 code paths unchanged (comp.rq3_train.score_lstm / DevData.inputs, i.e. the wiring of comp.rq3_data._slot_source:
calls 1..c-1 of the current-image slot come from the donor, call 0 and V0 stay the receiver's own).

Notation. s(i, j) = score of receiver i when its current-image slot (calls 1..c-1) comes from donor j; s(i, i) = the
natural input. In one scene with eligible failures F and successes S, for a pair (F, S) and every other eligible
failure F' != F and success S' != S of the same scene (a "four-run combination", ordered):

    Original  = h(s(F, F),  s(S, S))
    Matched   = h(s(F, F'), s(S, S'))
    Reversed  = h(s(F, S'), s(S, F'))
    Shared    = [h(s(F, F'), s(S, F')) + h(s(F, S'), s(S, S'))] / 2
    delta_donor_outcome (D) = Matched - Reversed

Each condition is first averaged over the (F', S') of the pair, then over pairs (equal weight per pair), per training
seed, then over seeds. Outcome labels are used only here (offline grouping), never as a model input.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from comp import v3

CONDS = ("original", "matched", "reversed", "shared")


# ----------------------------------------------------------------------------------------------------------------
# population
def population(c: int) -> dict:
    """Population of B at cutoff c.
    Returns dict(scenes = v3.scenes_B(c) frame, runs = {g: sorted eligible rows of scene g},
                 T = within-scene PairTable restricted to the B scenes (pairs F x S, both eligible),
                 receivers = sorted array of all eligible rows of the B scenes)."""
    B = v3.scenes_B(c)
    ep = v3.episodes()
    el = v3.eligible(c)
    gset = set(B.g.tolist())
    runs = {}
    for g in B.g.tolist():
        r = np.flatnonzero(el & (ep.g.to_numpy() == g))
        runs[int(g)] = r
    Tw = v3.pair_table(c).pairing("within")
    keep = np.array([x in gset for x in Tw.gf.tolist()], bool)
    T = Tw.subset(keep)
    assert el[T.f_idx].all() and el[T.s_idx].all(), "a B pair member is not eligible"
    assert T.n_pairs == int(B.n_pairs.sum()), (T.n_pairs, int(B.n_pairs.sum()))
    rec = np.sort(np.concatenate(list(runs.values())))
    return dict(scenes=B, runs=runs, T=T, receivers=rec)


def donor_rounds(runs: dict, N: int) -> list:
    """Cyclic donor assignment: round k (1 .. max n - 1) gives receiver runs[g][p] the donor runs[g][(p + k) % n].
    Over k = 1 .. n - 1 every ordered (receiver, donor) pair of different runs of one scene appears exactly once.
    Returns [(donor (N,) int array, identity outside the active receivers; active (N,) bool)] per round."""
    nmax = max(len(r) for r in runs.values())
    out = []
    for k in range(1, nmax):
        donor = np.arange(N)
        active = np.zeros(N, bool)
        for r in runs.values():
            n = len(r)
            if k >= n:
                continue
            donor[r] = r[(np.arange(n) + k) % n]
            active[r] = True
        out.append((donor, active))
    return out


# ----------------------------------------------------------------------------------------------------------------
# conditions
def scene_matrices(score_rows: pd.DataFrame, runs: dict, n_seeds: int) -> dict:
    """{g: (S, n, n) array M with M[s, a, b] = s(runs[g][a], runs[g][b])} from rows (seed, receiver, donor, score).
    Asserts that every entry is filled exactly once."""
    out = {}
    pos = {}
    for g, r in runs.items():
        out[g] = np.full((n_seeds, len(r), len(r)), np.nan)
        for p, i in enumerate(r.tolist()):
            pos[i] = (g, p)
    seen = np.zeros(1, int)
    for s, i, j, x in zip(score_rows.seed.to_numpy(), score_rows.receiver.to_numpy(), score_rows.donor.to_numpy(),
                          score_rows.score.to_numpy()):
        g, a = pos[int(i)]
        g2, b = pos[int(j)]
        assert g == g2, "receiver and donor in different scenes"
        assert np.isnan(out[g][int(s), a, b]), "duplicate s(i, j)"
        out[g][int(s), a, b] = x
        seen[0] += 1
    for g, M in out.items():
        assert np.isfinite(M).all(), f"scene {g}: missing s(i, j)"
    return out


def pair_conditions(M: np.ndarray, fail: np.ndarray, pairs: list, combo_mask=None, tol: float = v3.TOL,
                    variant: str = "standard") -> dict:
    """Condition values of the pairs of one scene.
    M (S, n, n): s(receiver a, donor b); fail (n,) 0/1 of the scene's eligible runs (local order);
    pairs: [(a_F, b_S)] local indices; combo_mask: optional {(a_F, b_S): (nF-1, nS-1) bool} of retained (F', S').
    variant 'standard'; 'swap_roles' (F' and S' exchange roles: check 3); 'bug_reversed' (a deliberately wrong
    Reversed = h(s(F, S'), s(S, S')) used only to show that check 3 can fail); 'bug_reversed+swap_roles' (both).
    Returns {cond: (S, n_pairs) array, 'n_combo': (n_pairs,)}; a pair whose retained set is empty gets NaN."""
    F = np.flatnonzero(fail == 1)
    S = np.flatnonzero(fail == 0)
    nseeds = M.shape[0]
    res = {k: np.full((nseeds, len(pairs)), np.nan) for k in CONDS}
    ncombo = np.zeros(len(pairs), int)
    h = lambda a, b: v3.h(a, b, tol)  # noqa: E731
    for q, (f, s) in enumerate(pairs):
        Fp = F[F != f]
        Sp = S[S != s]
        fp, sp = np.meshgrid(Fp, Sp, indexing="ij")        # (nF-1, nS-1)
        keep = np.ones(fp.shape, bool) if combo_mask is None else combo_mask[(f, s)]
        ncombo[q] = int(keep.sum())
        res["original"][:, q] = h(M[:, f, f], M[:, s, s])
        if not keep.any():
            for k in ("matched", "reversed", "shared"):
                res[k][:, q] = np.nan
            res["original"][:, q] = np.nan
            continue
        fp, sp = fp[keep], sp[keep]
        if "swap_roles" in variant:
            fp, sp = sp, fp                                     # F' plays S' and vice versa
        sFFp, sSSp = M[:, f, fp], M[:, s, sp]                   # (S, K)
        sFSp, sSFp = M[:, f, sp], M[:, s, fp]
        mt = h(sFFp, sSSp)
        rv = h(sFSp, sSSp) if "bug_reversed" in variant else h(sFSp, sSFp)
        sh = (h(sFFp, sSFp) + h(sFSp, sSSp)) / 2.0
        res["matched"][:, q] = mt.mean(1)
        res["reversed"][:, q] = rv.mean(1)
        res["shared"][:, q] = sh.mean(1)
    res["n_combo"] = ncombo
    return res


def all_conditions(mats: dict, runs: dict, T, fail_all: np.ndarray, combo_masks: dict | None = None,
                   tol: float = v3.TOL, variant: str = "standard") -> dict:
    """Conditions for every pair of PairTable T (same order as T). mats: {g: (S, n, n)} (scene_matrices or a
    synthetic scorer); combo_masks: {g: {(a, b): mask}} or None. Returns {cond: (S, n_pairs), 'n_combo': (n,)}."""
    pos = {}
    for g, r in runs.items():
        for p, i in enumerate(r.tolist()):
            pos[i] = p
    nseeds = next(iter(mats.values())).shape[0]
    out = {k: np.full((nseeds, T.n_pairs), np.nan) for k in CONDS}
    out["n_combo"] = np.zeros(T.n_pairs, int)
    for g in np.unique(T.gf):
        g = int(g)
        sel = np.flatnonzero(T.gf == g)
        pairs = [(pos[int(a)], pos[int(b)]) for a, b in zip(T.f_idx[sel], T.s_idx[sel])]
        r = pair_conditions(mats[g], fail_all[runs[g]], pairs, None if combo_masks is None else combo_masks[g],
                            tol, variant)
        for k in CONDS:
            out[k][:, sel] = r[k]
        out["n_combo"][sel] = r["n_combo"]
    return out


# ----------------------------------------------------------------------------------------------------------------
# mismatch distances (specification section 6, "錯配檢查")
def seq_distance(X: np.ndarray, sd: np.ndarray, rows: np.ndarray, c: int) -> np.ndarray:
    """(n, n) distance between the sequences of the runs `rows` over calls 1..c-1: standardised with the training-fold
    sd of the scoring model (the mean cancels in a difference), squared difference averaged over the input dimensions
    at every call (per-step mean squared distance), then averaged over the calls 1..c-1."""
    Z = np.asarray(X[rows, 1:c], np.float64) / np.asarray(sd, np.float64)[None, None, :]   # (n, c-1, d)
    diff = Z[:, None] - Z[None, :]                                                             # (n, n, c-1, d)
    return (diff ** 2).mean(axis=(2, 3))


def pair_mismatch(dA: np.ndarray, fail: np.ndarray, pairs: list, combo_mask=None) -> dict:
    """Per pair: mean over its (retained) (F', S') of Matched distance [d(F,F') + d(S,S')] / 2 and Reversed distance
    [d(F,S') + d(S,F')] / 2; plus the per-combination difference Reversed - Matched (for the low-mismatch split)."""
    F = np.flatnonzero(fail == 1)
    S = np.flatnonzero(fail == 0)
    mt, rv, per_combo = np.full(len(pairs), np.nan), np.full(len(pairs), np.nan), {}
    for q, (f, s) in enumerate(pairs):
        fp, sp = np.meshgrid(F[F != f], S[S != s], indexing="ij")
        m = (dA[f, fp] + dA[s, sp]) / 2.0
        r = (dA[f, sp] + dA[s, fp]) / 2.0
        per_combo[(f, s)] = r - m
        keep = np.ones(fp.shape, bool) if combo_mask is None else combo_mask[(f, s)]
        if keep.any():
            mt[q], rv[q] = m[keep].mean(), r[keep].mean()
    return dict(matched=mt, reversed=rv, per_combo=per_combo)


# ----------------------------------------------------------------------------------------------------------------
# bootstrap with pair weights (generalises comp.pairing for within-scene pairs; equal pair weights reproduce it)
def boot_weighted(values: np.ndarray, T, base_w: np.ndarray | None = None, scheme: str = "init",
                  task_equal: bool = False) -> tuple:
    """(point, (B,) distribution) of sum_p W_b[g_p] a_p v_p / sum_p W_b[g_p] a_p over within-scene pairs, where W_b are
    the resample multiplicities of comp.pairs.boot_weights() and a_p = base_w (default 1 = equal weight per pair).
    task_equal: the ratio is formed per task and the tasks are averaged with equal weight. A task with zero weight in
    a resample is skipped in that resample (nanmean). This happens under scheme 'task' and also under scheme 'init',
    because the resample matrix draws from all scenes of a task, not only the scenes of the pair set T."""
    W = v3.boot_weights()[scheme]                                   # (B, G)
    v = np.asarray(values, float)
    a = np.ones(len(v)) if base_w is None else np.asarray(base_w, float)
    assert v.shape == (T.n_pairs,) and np.isfinite(v).all()
    assert np.array_equal(T.gf, T.gs), "boot_weighted is for within-scene pairs"
    g = T.gf.astype(int)
    if not task_equal:
        point = float((a * v).sum() / a.sum())
        num = W[:, g] @ (a * v)
        den = W[:, g] @ a
        return point, num / den
    tasks = np.unique(T.task.astype(str))
    pts, nums, dens = [], [], []
    for t in tasks:
        m = T.task.astype(str) == t
        pts.append((a[m] * v[m]).sum() / a[m].sum())
        nums.append(W[:, g[m]] @ (a[m] * v[m]))
        dens.append(W[:, g[m]] @ a[m])
    nums, dens = np.stack(nums), np.stack(dens)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.where(dens > 0, nums / np.where(dens > 0, dens, 1), np.nan)
    return float(np.mean(pts)), np.nanmean(r, axis=0)


def ci95(dist: np.ndarray) -> tuple:
    from comp import pairs as CP
    return CP.percentile_ci(dist, 0.95)


def scene_equal_weights(T) -> np.ndarray:
    """a_p = 1 / (pairs of the pair's scene): every scene weighs the same."""
    g = T.gf.astype(int)
    cnt = pd.Series(g).value_counts()
    return 1.0 / cnt.loc[g].to_numpy().astype(float)
