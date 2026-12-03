"""Exp B metrics: windowed episode scores, pooled and within-task (pair-weighted) AUROC, stratified bootstrap.

Self-contained (numpy/scipy only).
- Episode score for window K: max of per-call scores over calls 0..K-1, computed only for the AT-RISK set
  (episodes with n_calls >= K).
- 'taskmin': K = shortest episode (n_calls) of that task (over all episodes of the task in the dataset) -> all at risk.
- 'taskmax_q25': cut = min(n_calls, ceil(0.25 * longest n_calls of the task)) on all episodes (ActProbe paper metric;
  the max is over all episodes of the task in the dataset, which here is also the held-out evaluation cohort).
- pooled AUROC: Mann-Whitney over all positive/negative pairs (ties 0.5), positive = failure.
- within_pair AUROC: only (positive, negative) pairs from the same task; sum of concordant (ties 0.5) / number of pairs.
- CIs: ci = 2000 episode resamples stratified by task x outcome (as specified); ci2 = stratified by outcome only
  (sensitivity: (task, outcome) cells with a single episode contribute no resampling variance to ci);
  ci3 = task-cluster bootstrap (resample tasks; within-pair: only pair-contributing tasks), NaN if < 5 tasks.
"""
import math

import numpy as np
from scipy.stats import rankdata

LABELS = ("success", "wrong_task", "other_fail")
CONTRASTS = {"a_wrong_vs_succ": ({"wrong_task"}, {"success"}),
             "b_other_vs_succ": ({"other_fail"}, {"success"}),
             "c_anyfail_vs_succ": ({"wrong_task", "other_fail"}, {"success"})}
SETS = {"cf": {"cf"}, "nominal+para": {"nominal", "para"}, "all": {"cf", "nominal", "para"}}
WINDOWS = ["K1", "K3", "K5", "K10", "K20", "taskmin", "taskmax_q25"]
CI_WINDOWS = ("K5", "K10", "taskmax_q25")


def episode_window_scores(per_call, n_calls, tasks, window):
    """Returns (episode_scores array with NaN where not at risk, at_risk bool array)."""
    n = len(per_call)
    out = np.full(n, np.nan)
    if window.startswith("K"):
        K = int(window[1:])
        cuts = np.where(n_calls >= K, K, 0)
    elif window == "taskmin":
        tmin = {}
        for t, m in zip(tasks, n_calls):
            tmin[t] = min(tmin.get(t, 10**9), m)
        cuts = np.array([tmin[t] for t in tasks])
    elif window == "taskmax_q25":
        tmax = {}
        for t, m in zip(tasks, n_calls):
            tmax[t] = max(tmax.get(t, 0), m)
        cuts = np.array([min(m, math.ceil(0.25 * tmax[t])) for t, m in zip(tasks, n_calls)])
    else:
        raise ValueError(window)
    for i, (s, c) in enumerate(zip(per_call, cuts)):
        if c >= 1:
            v = np.asarray(s[:c], dtype=np.float64)
            if not np.isfinite(v).all():
                raise ValueError("non-finite per-call score")
            out[i] = v.max()
    return out, cuts >= 1


def _mw_grouped(S, Y, G, ngroups):
    """Vectorized Mann-Whitney per group. S, Y (bool), G (int group ids): (B, n). Returns (U, pairs) of shape (B,)."""
    B, n = S.shape
    r01 = rankdata(S, axis=1) / (n + 1.0)
    key = G.astype(np.float64) + r01
    rr = rankdata(key, axis=1)  # global midranks, groups are contiguous blocks in key order
    rowoff = (np.arange(B)[:, None] * ngroups)
    flat = (rowoff + G).ravel()
    cnt = np.bincount(flat, minlength=B * ngroups).reshape(B, ngroups)
    start = np.cumsum(cnt, axis=1) - cnt  # elements in lower groups
    within_rank = rr - np.take_along_axis(start, G, axis=1)
    Yf = Y.astype(np.float64)
    Rp = np.bincount(flat, weights=(within_rank * Yf).ravel(), minlength=B * ngroups).reshape(B, ngroups)
    nP = np.bincount(flat, weights=Yf.ravel(), minlength=B * ngroups).reshape(B, ngroups)
    nN = cnt - nP
    U = (Rp - nP * (nP + 1) / 2.0)
    pairs = nP * nN
    U = np.where(pairs > 0, U, 0.0)
    return U.sum(1), pairs.sum(1), (pairs > 0).sum(1)


def auc_pooled(s, y):
    s = np.asarray(s, float)[None]
    y = np.asarray(y, bool)[None]
    U, P, _ = _mw_grouped(s, y, np.zeros_like(s, dtype=np.int64), 1)
    return float(U[0] / P[0]) if P[0] > 0 else float("nan")


def auc_within(s, y, groups):
    gid = np.unique(np.asarray(groups), return_inverse=True)[1].astype(np.int64)
    U, P, T = _mw_grouped(np.asarray(s, float)[None], np.asarray(y, bool)[None], gid[None], int(gid.max()) + 1)
    return (float(U[0] / P[0]) if P[0] > 0 else float("nan")), int(P[0]), int(T[0])


def bootstrap_ci(s, y, groups, strata, B=2000, seed=0, alpha=0.05):
    """Stratified (by `strata`, e.g. (task, outcome)) episode bootstrap. Returns dict with pooled/within CIs."""
    s = np.asarray(s, float)
    y = np.asarray(y, bool)
    gid = np.unique(np.asarray(groups), return_inverse=True)[1].astype(np.int64)
    ng = int(gid.max()) + 1
    rng = np.random.default_rng(seed)
    cells = {}
    for i, st in enumerate(strata):
        cells.setdefault(st, []).append(i)
    idx = np.concatenate([np.asarray(m)[rng.integers(0, len(m), size=(B, len(m)))] for m in cells.values()], axis=1)
    S, Y, G = s[idx], y[idx], gid[idx]
    Up, Pp, _ = _mw_grouped(S, Y, np.zeros_like(G), 1)
    Uw, Pw, _ = _mw_grouped(S, Y, G, ng)
    pooled = Up / Pp
    with np.errstate(invalid="ignore", divide="ignore"):
        within = np.where(Pw > 0, Uw / np.maximum(Pw, 1), np.nan)
    q = [100 * alpha / 2, 100 * (1 - alpha / 2)]
    res = dict(pooled=tuple(np.percentile(pooled, q)))
    wv = within[np.isfinite(within)]
    res["within_pair"] = tuple(np.percentile(wv, q)) if len(wv) > 0.9 * B else (float("nan"), float("nan"))
    return res


def cluster_ci(s, y, groups, B=2000, seed=0, alpha=0.05, min_tasks=5):
    """Task-cluster bootstrap: resample tasks with replacement (all their episodes). Pooled CI uses all tasks in the
    subset; within-pair CI resamples only the tasks that contribute pairs. NaN if fewer than `min_tasks` tasks."""
    s = np.asarray(s, float)
    y = np.asarray(y, bool)
    g = np.asarray(groups)
    rng = np.random.default_rng(seed)
    q = [100 * alpha / 2, 100 * (1 - alpha / 2)]
    ut = np.unique(g)
    members = {t: np.flatnonzero(g == t) for t in ut}
    contrib = [t for t in ut if y[members[t]].any() and (~y[members[t]]).any()]
    res = {}
    for name, pool in (("pooled", list(ut)), ("within_pair", contrib)):
        if len(pool) < min_tasks:
            res[name] = (float("nan"), float("nan"))
            continue
        vals = []
        for _ in range(B):
            pick = rng.integers(0, len(pool), len(pool))
            idx = np.concatenate([members[pool[j]] for j in pick])
            gid = np.repeat(np.arange(len(pick)), [len(members[pool[j]]) for j in pick])  # duplicates = new clusters
            if name == "pooled":
                yy = y[idx]
                if yy.all() or (~yy).all():
                    continue
                vals.append(auc_pooled(s[idx], yy))
            else:
                vals.append(auc_within(s[idx], y[idx], gid)[0])
        res[name] = tuple(np.percentile(vals, q)) if len(vals) > 0.9 * B else (float("nan"), float("nan"))
    return res


def evaluate(per_call_by_det, meta, B=2000, seed=0, ci_windows=CI_WINDOWS, extra=None):
    """per_call_by_det: {detector: list of per-call score arrays (aligned with meta)}.
    meta: list of dicts with kind, task, label, n_calls. Returns list of row dicts."""
    kinds = np.array([m["kind"] for m in meta])
    tasks = np.array([m["task"] for m in meta])
    labels = np.array([m["label"] for m in meta])
    ncalls = np.array([m["n_calls"] for m in meta])
    rows = []
    for det, pcs in per_call_by_det.items():
        for win in WINDOWS:
            es, risk = episode_window_scores(pcs, ncalls, tasks, win)
            for setname, ks in SETS.items():
                for cname, (pos, neg) in CONTRASTS.items():
                    sel = risk & np.isin(kinds, list(ks)) & (np.isin(labels, list(pos)) | np.isin(labels, list(neg)))
                    s, y, g = es[sel], np.isin(labels[sel], list(pos)), tasks[sel]
                    npos, nneg = int(y.sum()), int((~y).sum())
                    base = dict(detector=det, window=win, set=setname, contrast=cname, n_pos=npos, n_neg=nneg,
                                n_episodes=int(sel.sum()), **(extra or {}))
                    if npos == 0 or nneg == 0:
                        nanf = dict(ci_lo=np.nan, ci_hi=np.nan, ci2_lo=np.nan, ci2_hi=np.nan, ci3_lo=np.nan, ci3_hi=np.nan, n_singleton_cells=0,
                                    max_task_pair_share=np.nan)
                        rows.append(dict(base, pooling="pooled", auroc=np.nan, n_pairs=npos * nneg, n_tasks=len(set(g)), **nanf))
                        rows.append(dict(base, pooling="within_pair", auroc=np.nan, n_pairs=0, n_tasks=0, **nanf))
                        continue
                    ap = auc_pooled(s, y)
                    aw, npairs, ntasks = auc_within(s, y, g)
                    ci = ci2 = ci3 = None
                    if B and win in ci_windows:
                        ci = bootstrap_ci(s, y, g, list(zip(g, labels[sel])), B=B, seed=seed)
                        ci2 = bootstrap_ci(s, y, g, list(labels[sel]), B=B, seed=seed + 1)
                        ci3 = cluster_ci(s, y, g, B=B, seed=seed + 2)
                    # diagnostics: positives/negatives that sit alone in their (task, outcome) cell (no bootstrap
                    # variability under task x outcome stratification), and the largest single-task share of pairs
                    cell = {}
                    for t, l in zip(g, labels[sel]):
                        cell[(t, l)] = cell.get((t, l), 0) + 1
                    n_single = sum(1 for t, l in zip(g, labels[sel]) if cell[(t, l)] == 1)
                    tp = {}
                    for t in set(g):
                        m = g == t
                        tp[t] = int(y[m].sum()) * int((~y[m]).sum())
                    share = max(tp.values()) / npairs if npairs else np.nan
                    pick = lambda c, k, j: c[k][j] if c else np.nan
                    rows.append(dict(base, pooling="pooled", auroc=ap,
                                     ci_lo=pick(ci, "pooled", 0), ci_hi=pick(ci, "pooled", 1),
                                     ci2_lo=pick(ci2, "pooled", 0), ci2_hi=pick(ci2, "pooled", 1),
                                     ci3_lo=pick(ci3, "pooled", 0), ci3_hi=pick(ci3, "pooled", 1),
                                     n_pairs=npos * nneg, n_tasks=len(set(g)), n_singleton_cells=n_single,
                                     max_task_pair_share=np.nan))
                    rows.append(dict(base, pooling="within_pair", auroc=aw,
                                     ci_lo=pick(ci, "within_pair", 0), ci_hi=pick(ci, "within_pair", 1),
                                     ci2_lo=pick(ci2, "within_pair", 0), ci2_hi=pick(ci2, "within_pair", 1),
                                     ci3_lo=pick(ci3, "within_pair", 0), ci3_hi=pick(ci3, "within_pair", 1),
                                     n_pairs=npairs, n_tasks=ntasks, n_singleton_cells=n_single,
                                     max_task_pair_share=share))
    return rows


def self_test():
    from sklearn.metrics import roc_auc_score
    rng = np.random.default_rng(1)
    for _ in range(50):
        n = rng.integers(5, 200)
        s = rng.integers(0, 6, n).astype(float)  # many ties
        y = rng.random(n) < 0.4
        g = rng.integers(0, 7, n)
        if y.all() or (~y).all():
            continue
        assert abs(auc_pooled(s, y) - roc_auc_score(y, s)) < 1e-12
        num = den = 0.0
        for t in np.unique(g):
            p, q = s[(g == t) & y], s[(g == t) & ~y]
            if len(p) and len(q):
                d = p[:, None] - q[None, :]
                num += (d > 0).sum() + 0.5 * (d == 0).sum()
                den += d.size
        aw, npairs, _ = auc_within(s, y, g)
        if den:
            assert abs(aw - num / den) < 1e-12 and npairs == den, (aw, num / den)
    return True


if __name__ == "__main__":
    print("self-test ok:", self_test())
