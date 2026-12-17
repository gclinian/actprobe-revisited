"""Phase 3 (v3, EXPLORATORY) analysis A: cross-seed score replacement (specification docs/plan/PLAN_1223_V3.md,
section 5). Pure functions on arrays; no file access. Used by complementarity/scripts/v3_a_*.py.

Population (built by comp.v3.cross_pairs_A): cross-scene pairs (failure i, success j) of the same task and test fold,
different scenes, both eligible at the cutoff, each scene with at least two eligible runs. Per pair and training seed:

  Own      = h(s_i, s_j)
  Peer     = mean over k in D(scene of i) minus {i}, l in D(scene of j) minus {j} of h(s_k, s_l)
  PeerIncl = mean over k in D(scene of i),           l in D(scene of j)           of h(s_k, s_l)

D(g) = the eligible runs of scene g (any outcome; never selected by outcome). Labels of i and j are not changed.
Averaging: inside a pair over (k, l) first, then the seed mean of the pair value, then the pair mean (equal weight per
pair, or a declared pair weight a). Bootstrap: the resamples of comp.pairs.boot_weights(); a cross-scene pair of
scenes (g, g') gets weight w_g * w_g' * a (comp.pairing.combo_weights, rule 'product'); task scheme: the task
multiplicity * a (rule 'single').
"""
from __future__ import annotations

import numpy as np

from comp import pairing as PG, pairs as CP

TOL = 1e-6


# ----------------------------------------------------------------------------------------------------------------
def scene_members(g: np.ndarray, keep: np.ndarray, n_scenes: int) -> np.ndarray:
    """(n_scenes, m) int array: rows (episode indices, ascending) of the kept episodes of every scene, padded -1."""
    g = np.asarray(g, int)
    keep = np.asarray(keep, bool)
    rows = [np.flatnonzero(keep & (g == x)) for x in range(n_scenes)]
    m = max(1, max(len(r) for r in rows))
    out = -np.ones((n_scenes, m), int)
    for x, r in enumerate(rows):
        out[x, :len(r)] = r
    return out


def peer_values(score, f_idx, s_idx, gf, gs, members, tol: float = TOL, noise=None) -> dict:
    """Vectorised per-pair Own, Peer, PeerIncl.

    score (S, N) or (N,); pairs given by aligned arrays f_idx, s_idx (episode rows), gf, gs (scene indices);
    members from scene_members(). Returns arrays (S, n): own, peer, peer_incl; (n,): n_f, n_s (donors excluding the
    run itself). If noise (N,) is given also peer_same / peer_diff (S, n; NaN where no such donor combination) =
    Peer restricted to donor combinations (k, l) whose noise seeds are equal / different, and cnt_same / cnt_diff (n,).
    """
    x = np.atleast_2d(np.asarray(score, float))
    f_idx, s_idx = np.asarray(f_idx, int), np.asarray(s_idx, int)
    mf, ms = members[np.asarray(gf, int)], members[np.asarray(gs, int)]              # (n, m)
    vf, vs = mf >= 0, ms >= 0
    assert (mf == f_idx[:, None]).any(1).all(), "a failing run is not a member of its scene"
    assert (ms == s_idx[:, None]).any(1).all(), "a successful run is not a member of its scene"
    xf_ok, xs_ok = np.where(vf, mf, 0), np.where(vs, ms, 0)
    ef = vf & (mf != f_idx[:, None])                                                 # donors on the failure side
    es = vs & (ms != s_idx[:, None])
    n_f, n_s = ef.sum(1), es.sum(1)
    assert (n_f >= 1).all() and (n_s >= 1).all(), "a pair without donors"
    both_incl = (vf[:, :, None] & vs[:, None, :]).astype(float)                     # (n, m, m)
    both_excl = (ef[:, :, None] & es[:, None, :]).astype(float)
    out = dict(own=[], peer=[], peer_incl=[], n_f=n_f, n_s=n_s)
    if noise is not None:
        nz = np.asarray(noise)
        q = (nz[xf_ok][:, :, None] == nz[xs_ok][:, None, :])
        m_same, m_diff = both_excl * q, both_excl * (~q)
        c_same, c_diff = m_same.sum((1, 2)), m_diff.sum((1, 2))
        out.update(peer_same=[], peer_diff=[], cnt_same=c_same.astype(int), cnt_diff=c_diff.astype(int))
    for xs in x:
        H = CP.compare_scores(xs[xf_ok][:, :, None], xs[xs_ok][:, None, :], tol)    # (n, m, m)
        out["own"].append(CP.compare_scores(xs[f_idx], xs[s_idx], tol))
        out["peer"].append((H * both_excl).sum((1, 2)) / both_excl.sum((1, 2)))
        out["peer_incl"].append((H * both_incl).sum((1, 2)) / both_incl.sum((1, 2)))
        if noise is not None:
            with np.errstate(invalid="ignore", divide="ignore"):
                out["peer_same"].append(np.where(c_same > 0, (H * m_same).sum((1, 2)) / c_same, np.nan))
                out["peer_diff"].append(np.where(c_diff > 0, (H * m_diff).sum((1, 2)) / c_diff, np.nan))
    for k in ("own", "peer", "peer_incl", "peer_same", "peer_diff"):
        if k in out:
            out[k] = np.stack(out[k])
    return out


def peer_values_bruteforce(score, f_idx, s_idx, gf, gs, scene_rows: dict, tol: float = TOL, noise=None) -> dict:
    """Plain-loop reference of peer_values (scene_rows: {scene: list of member rows}). Same outputs."""
    x = np.atleast_2d(np.asarray(score, float))
    S, n = x.shape[0], len(f_idx)
    res = {k: np.full((S, n), np.nan) for k in ("own", "peer", "peer_incl", "peer_same", "peer_diff")}
    n_f, n_s = np.zeros(n, int), np.zeros(n, int)
    c_same, c_diff = np.zeros(n, int), np.zeros(n, int)

    def h(a, b):
        d = a - b
        return 1.0 if d > tol else (0.5 if d >= -tol else 0.0)

    for p in range(n):
        i, j = int(f_idx[p]), int(s_idx[p])
        A, B = list(scene_rows[int(gf[p])]), list(scene_rows[int(gs[p])])
        n_f[p], n_s[p] = len(A) - 1, len(B) - 1
        for s in range(S):
            res["own"][s, p] = h(x[s, i], x[s, j])
            tot = cnt = 0.0
            tot_i = cnt_i = 0.0
            ts = cs = td = cd = 0.0
            for k in A:
                for l in B:
                    v = h(x[s, k], x[s, l])
                    tot_i += v
                    cnt_i += 1
                    if k != i and l != j:
                        tot += v
                        cnt += 1
                        if noise is not None:
                            if noise[k] == noise[l]:
                                ts += v
                                cs += 1
                            else:
                                td += v
                                cd += 1
            res["peer"][s, p] = tot / cnt
            res["peer_incl"][s, p] = tot_i / cnt_i
            if noise is not None:
                res["peer_same"][s, p] = ts / cs if cs else np.nan
                res["peer_diff"][s, p] = td / cd if cd else np.nan
                c_same[p], c_diff[p] = int(cs), int(cd)
    out = dict(own=res["own"], peer=res["peer"], peer_incl=res["peer_incl"], n_f=n_f, n_s=n_s)
    if noise is not None:
        out.update(peer_same=res["peer_same"], peer_diff=res["peer_diff"], cnt_same=c_same, cnt_diff=c_diff)
    return out


# ----------------------------------------------------------------------------------------------------------------
# pair weights and the weighted bootstrap
def pair_weights(T: PG.PairTable, kind: str = "pair") -> np.ndarray:
    """(n,) pair weights. 'pair': 1 each (main); 'scene': every (failing scene, successful scene) combination has total
    weight 1; 'task': every task has total weight 1."""
    n = len(T)
    if kind == "pair":
        return np.ones(n)
    if kind == "scene":
        code = T.gf.astype(np.int64) * T.n_scenes_total + T.gs.astype(np.int64)
    elif kind == "task":
        _, code = np.unique(T.task.astype(str), return_inverse=True)
    else:
        raise KeyError(kind)
    _, inv, cnt = np.unique(code, return_inverse=True, return_counts=True)
    return 1.0 / cnt[inv.ravel()]


def boot_weighted(values, T: PG.PairTable, W: np.ndarray, rule: str = "product", a=None) -> np.ndarray:
    """Weighted pair mean per resample: sum_p (resample weight of p) a_p v_p / sum_p (resample weight of p) a_p.
    The resample weight of a pair is comp.pairing.combo_weights(T, W, rule). values (n,) -> (B,), (K, n) -> (K, B).
    With a = None this is comp.pairing.boot_distribution."""
    v = np.asarray(values, float)
    one = v.ndim == 1
    v = np.atleast_2d(v)
    assert v.shape[1] == len(T)
    a = np.ones(len(T)) if a is None else np.asarray(a, float)
    Wu, u = PG.combo_weights(T, W, rule)
    U = Wu.shape[1]
    Na = np.bincount(u, weights=a, minlength=U)
    Sa = np.stack([np.bincount(u, weights=a * x, minlength=U) for x in v])
    den = Wu @ Na
    num = Sa @ Wu.T
    bt = np.where(den > 0, num / np.maximum(den, 1e-300), np.nan)
    return bt[0] if one else bt


def boot_bruteforce(values, T: PG.PairTable, W: np.ndarray, rows, a=None, rule: str = "product") -> np.ndarray:
    """Plain-loop reference of boot_weighted for the resamples in rows."""
    v = np.asarray(values, float)
    a = np.ones(len(T)) if a is None else np.asarray(a, float)
    out = []
    for b in rows:
        num = den = 0.0
        for p in range(len(T)):
            i, j = int(T.gf[p]), int(T.gs[p])
            if rule == "product":
                w = W[b, i] if i == j else W[b, i] * W[b, j]
            else:
                w = W[b, i]
            num += w * a[p] * v[p]
            den += w * a[p]
        out.append(num / den if den > 0 else np.nan)
    return np.array(out)


def estimate_many(V: dict, T: PG.PairTable, Wd: dict, a=None, schemes=("init", "task")) -> dict:
    """{name: comp.pairing.Est} for every per-pair value array V[name] (S, n): point = weighted pair mean of the seed
    mean, per_seed = weighted pair mean per training seed, dist = boot_weighted of the seed mean (one matrix product
    for all names). Rows of V with NaN are not allowed (subset first)."""
    names = list(V)
    a1 = np.ones(len(T)) if a is None else np.asarray(a, float)
    M = np.stack([np.atleast_2d(V[k]).mean(0) for k in names])
    assert np.isfinite(M).all(), "NaN pair values: subset the pairs first"
    dist = {sc: boot_weighted(M, T, Wd[sc], PG.RULE[sc], a1) for sc in schemes}
    out = {}
    for r, k in enumerate(names):
        x = np.atleast_2d(V[k])
        ps = [float((a1 * y).sum() / a1.sum()) for y in x] if x.shape[0] > 1 else None
        out[k] = PG.Est(float((a1 * M[r]).sum() / a1.sum()), {sc: dist[sc][r] for sc in schemes}, ps,
                        T.n_pairs, T.n_scenes, T.n_tasks)
    return out


# ----------------------------------------------------------------------------------------------------------------
# reading thresholds of the specification (section 5, executor's decision)
def direction(lo: float, hi: float) -> str:
    """'positive' (lower bound > 0), 'negative' (upper bound < 0), otherwise 'indistinguishable'."""
    if lo > 0:
        return "positive"
    if hi < 0:
        return "negative"
    return "indistinguishable"


def near_zero(lo: float, hi: float, band: float = 0.03) -> bool:
    """'close to 0' only if the whole 95% interval lies inside [-band, +band]."""
    return bool(lo >= -band and hi <= band)
