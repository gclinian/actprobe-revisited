"""Episode-level detection metrics, conformal thresholds and lead times."""
from __future__ import annotations

import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score


def auroc(y, s):
    """Mann-Whitney AUROC with tie correction (identical to sklearn.roc_auc_score, much faster)."""
    from scipy.stats import rankdata

    y = np.asarray(y, bool); s = np.asarray(s, float)
    ok = np.isfinite(s)
    y, s = y[ok], s[ok]
    n1, n0 = int(y.sum()), int((~y).sum())
    if n1 == 0 or n0 == 0:
        return np.nan
    r = rankdata(s)
    return float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def auprc(y, s):
    y = np.asarray(y, bool); s = np.asarray(s, float)
    ok = np.isfinite(s)
    y, s = y[ok], s[ok]
    if y.all() or (~y).all():
        return np.nan
    return average_precision_score(y, s)


def running(series, how):
    """series: per-call scores (higher = more anomalous). Returns running statistic per call."""
    x = np.asarray(series, float)
    x = np.where(np.isfinite(x), x, np.nan)
    if how == "max":
        return np.fmax.accumulate(np.nan_to_num(x, nan=-np.inf))
    if how == "mean":
        c = np.nancumsum(x); n = np.cumsum(np.isfinite(x))
        return np.where(n > 0, c / np.maximum(n, 1), -np.inf)
    if how == "first":
        return np.full_like(x, x[0])
    raise ValueError(how)


def conformal_threshold(cal_scores, alpha):
    """Split-conformal threshold so that P(score_test > thr) <= alpha for exchangeable negatives."""
    s = np.sort(np.asarray(cal_scores, float))
    n = len(s)
    k = int(np.ceil((1 - alpha) * (n + 1)))
    if k > n:
        return np.inf
    return s[k - 1]


def alarm_time(run_stat, t_calls, thr):
    idx = np.flatnonzero(run_stat > thr)
    return int(t_calls[idx[0]]) if len(idx) else None
