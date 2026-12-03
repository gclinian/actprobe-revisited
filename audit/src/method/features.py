"""[exp-M0] Feature utilities shared by the variants: input selection / transform, integrated statistics, per-task
standardisation at the same time index against the fit part's successes (shrunk towards the pooled reference),
priors (Beta-binomial shrunk task rate; kernel prior in instruction-embedding space), Platt calibration."""
import math

import numpy as np
from scipy.optimize import minimize

TCE_COL = {"two": 1}          # in raw2 = [ACM, TCE]


def tce_col_all(b):
    """Column of the chunk error (TCE) in the full released feature matrix (feature_definitions.json):
    LIBERO loaders: col 1; RoboCasa loaders: col 4."""
    return 1 if b in ("pi0_libero", "openvla_libero") else 4


def acm_col_all(b):
    return 0


def inputs(ep, which):
    return np.asarray(ep["raw2"] if which == "two" else ep["rawall"], dtype=np.float64)


class InputTransform:
    """asinh(x / s_j), s_j = median |x_j| over the fit steps (robust scale; 1 if 0)."""

    def __init__(self, fit_eps, which, transform="asinh"):
        self.which, self.transform = which, transform
        X = np.concatenate([inputs(e, which) for e in fit_eps])
        s = np.median(np.abs(X), axis=0)
        s[~np.isfinite(s) | (s <= 0)] = 1.0
        self.s = s

    def __call__(self, ep):
        X = inputs(ep, self.which)
        if self.transform == "asinh":
            return np.arcsinh(X / self.s)
        if self.transform == "scale":
            return X / self.s
        return X


def trailing_slope(X, w=5):
    """Least-squares slope of each column over the trailing min(w, t) calls (0 for t = 1)."""
    L = len(X)
    t = np.arange(L, dtype=np.float64)
    out = np.zeros_like(X)
    cx = np.vstack([np.zeros((1, X.shape[1])), np.cumsum(X, 0)])
    ctx = np.vstack([np.zeros((1, X.shape[1])), np.cumsum(X * t[:, None], 0)])
    ct = np.concatenate([[0.], np.cumsum(t)])
    ct2 = np.concatenate([[0.], np.cumsum(t * t)])
    for i in range(L):
        a = max(0, i - w + 1)
        n = i - a + 1
        if n < 2:
            continue
        st, st2 = ct[i + 1] - ct[a], ct2[i + 1] - ct2[a]
        sx, stx = cx[i + 1] - cx[a], ctx[i + 1] - ctx[a]
        den = n * st2 - st * st
        out[i] = (n * stx - st * sx) / den
    return out


OPS = ("cum", "mean", "max", "last", "slope")


def integrate(X, ops=OPS):
    t = np.arange(1, len(X) + 1, dtype=np.float64)[:, None]
    cum = np.cumsum(X, 0)
    parts = []
    for o in ops:
        if o == "cum":
            parts.append(cum)
        elif o == "mean":
            parts.append(cum / t)
        elif o == "max":
            parts.append(np.maximum.accumulate(X, 0))
        elif o == "min":
            parts.append(np.minimum.accumulate(X, 0))
        elif o == "last":
            parts.append(X)
        elif o == "slope":
            parts.append(trailing_slope(X))
        else:
            raise KeyError(o)
    return np.hstack(parts)


# ---------------------------------------------------------------------------- time-indexed task reference
class TimeRef:
    """Mean / sd at each time index of per-step feature matrices of reference (fit success) episodes, per task and
    pooled; task statistics shrunk towards the pooled ones with strength k (pseudo-count):
      mu = (n_g mu_g + k mu_p) / (n_g + k),  var = (SS_g + k var_p) / (n_g + k)   (SS_g = sum of squares about mu_g)
    beyond the last time index with data the last statistics are carried forward."""

    def __init__(self, mats, tasks, k=5.0, T=None, sd_floor=1e-3):
        p = mats[0].shape[1]
        T = T or max(len(m) for m in mats)
        self.T, self.k, self.p = T, k, p
        self.pool = self._stats(mats, T, p)
        self.task = {}
        for g in sorted(set(tasks)):
            ms = [m for m, t in zip(mats, tasks) if t == g]
            self.task[g] = self._stats(ms, T, p)
        mu_p, var_p, n_p = self.pool
        self.sd_floor = np.maximum(sd_floor, 0.05 * np.sqrt(np.nanmean(var_p, 0)))
        self.cache = {}

    @staticmethod
    def _stats(ms, T, p):
        S = np.zeros((T, p))
        S2 = np.zeros((T, p))
        n = np.zeros(T)
        for m in ms:
            L = min(len(m), T)
            S[:L] += m[:L]
            S2[:L] += m[:L] ** 2
            n[:L] += 1
        with np.errstate(invalid="ignore", divide="ignore"):
            mu = S / n[:, None]
            ss = S2 - n[:, None] * mu ** 2
        # carry the last statistics with data forward (n stays the count at that last index)
        last = None
        for t in range(T):
            if n[t] > 0:
                last = t
            elif last is not None:
                mu[t], ss[t], n[t] = mu[last], ss[last], n[last]
        return mu, np.maximum(ss, 0), n

    def _shrunk(self, g):
        if g in self.cache:
            return self.cache[g]
        mu_p, ss_p, n_p = self.pool
        var_p = np.where(n_p[:, None] > 1, ss_p / np.maximum(n_p[:, None] - 1, 1), np.nan)
        var_p = np.where(np.isfinite(var_p), var_p, np.nanmean(var_p, 0))
        if g is None or g not in self.task:
            mu, var = mu_p, var_p
        else:
            mu_g, ss_g, n_g = self.task[g]
            ng = n_g[:, None]
            mu_g = np.where(ng > 0, mu_g, mu_p)
            mu = (ng * mu_g + self.k * mu_p) / (ng + self.k)
            var = (np.where(ng > 0, ss_g, 0) + self.k * var_p) / (ng + self.k)
        sd = np.maximum(np.sqrt(var), self.sd_floor)
        self.cache[g] = (mu, sd)
        return mu, sd

    def z(self, M, g):
        mu, sd = self._shrunk(g)
        idx = np.minimum(np.arange(len(M)), self.T - 1)
        return (M - mu[idx]) / sd[idx]


# ----------------------------------------------------------------------------------------------- priors
def beta_binomial_prior(fit_eps):
    """Empirical-Bayes Beta prior over the fit tasks' failure rates (method of moments, strength >= 2), posterior
    mean per task. Returns ({task: p}, global p, (a, b))."""
    cnt = {}
    for e in fit_eps:
        n, f = cnt.get(e["task_id"], (0, 0))
        cnt[e["task_id"]] = (n + 1, f + int(e["label"]))
    rates = np.array([f / n for n, f in cnt.values()])
    ns = np.array([n for n, f in cnt.values()])
    m = float(sum(f for n, f in cnt.values()) / sum(ns))
    v = float(np.var(rates, ddof=1)) if len(rates) > 1 else 0.0
    nbar = float(np.mean(ns))
    v_between = max(v - m * (1 - m) / nbar, 1e-6)
    s = max(m * (1 - m) / v_between - 1, 2.0)
    a, b_ = m * s, (1 - m) * s
    post = {t: (f + a) / (n + a + b_) for t, (n, f) in cnt.items()}
    return post, m, (a, b_)


def _logit(p, eps=1e-4):
    p = min(max(p, eps), 1 - eps)
    return math.log(p / (1 - p))


def kernel_prior(target_keys, fit_eps, emb, tau=0.05, exclude_own_task=None):
    """softmax(cos / tau)-weighted failure rate of the fit embedding keys (round-1 lang_knn rule), shrunk half-way
    towards the global rate in logit space (round-3 compknn rule). exclude_own_task: {key: task} -> the target's own
    task is left out (used for fit episodes so that their prior mimics an unseen task's)."""
    key_rate, key_task = {}, {}
    for e in fit_eps:
        key_rate.setdefault(e["emb_key"], []).append(int(e["label"]))
        key_task[e["emb_key"]] = e["task_id"]
    keys = sorted(key_rate)
    R = np.array([np.mean(key_rate[k]) for k in keys])
    T = np.array([key_task[k] for k in keys])
    E = np.stack([emb(k) for k in keys]).astype(np.float64)
    E /= np.linalg.norm(E, axis=1, keepdims=True)
    glob = float(np.mean([int(e["label"]) for e in fit_eps]))
    out = {}
    for k in sorted(set(target_keys)):
        q = emb(k).astype(np.float64)
        q /= np.linalg.norm(q)
        s = E @ q / tau
        mask = np.ones(len(keys), bool)
        if exclude_own_task is not None and k in exclude_own_task:
            mask = T != exclude_own_task[k]
        if not mask.any():                 # [exp-M0 v2 edge case] only the own task in fit -> global rate
            out[k] = _logit(glob)
            continue
        s = np.where(mask, s, -np.inf)
        w = np.exp(s - s[mask].max())
        w /= w.sum()
        out[k] = 0.5 * _logit(float(w @ R)) + 0.5 * _logit(glob)
    return out, _logit(glob)


def prior_logits(ctx, fit_eps, target_eps, for_fit=False):
    """Per-episode prior logit. seen: Beta-binomial posterior of the task (global for tasks absent from fit);
    unseen: kernel prior (for fit episodes leave-own-task-out, so it mimics an unseen task)."""
    if ctx.protocol == "seen":
        post, m, _ = beta_binomial_prior(fit_eps)
        return np.array([_logit(post.get(e["task_id"], m)) for e in target_eps])
    excl = {e["emb_key"]: e["task_id"] for e in target_eps} if for_fit else None
    kp, g = kernel_prior([e["emb_key"] for e in target_eps], fit_eps, ctx.emb, exclude_own_task=excl)
    return np.array([kp[e["emb_key"]] for e in target_eps])


def platt(scores, labels, offsets):
    """min_(a, c) sum_e mean_t BCE(y_e, sigmoid(b_e + a s_et + c)) (each episode weight 1, spread over its steps),
    as scripts/rl_derive.py's platt(). Returns (a, c)."""
    F = np.concatenate(scores)
    Bv = np.concatenate([np.full(len(s), b) for s, b in zip(scores, offsets)])
    Y = np.concatenate([np.full(len(s), float(y)) for s, y in zip(scores, labels)])
    W = np.concatenate([np.full(len(s), 1.0 / len(s)) for s in scores]) / len(scores)
    sF = F.std() + 1e-12

    def obj(p):
        z = Bv + p[0] * F / sF + p[1]
        l_ = np.logaddexp(0, z) - Y * z
        s_ = 1 / (1 + np.exp(-z)) - Y
        return float((W * l_).sum()), np.array([(W * s_ * F / sF).sum(), (W * s_).sum()])
    r = minimize(obj, np.array([1.0, 0.0]), jac=True, method="L-BFGS-B")
    return float(r.x[0] / sF), float(r.x[1])


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))
