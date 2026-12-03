"""[exp-M0] Variant interface and shared building blocks.

A variant is fitted on the fit part of one (setting, fold) and scores episodes WITHOUT labels (the runner strips
`label` from every dev record before score() is called, so a variant cannot read dev outcomes). score() returns,
per episode, (score, evidence): `score` = per-step pooled score (paper metric: running max, pooled AUROC);
`evidence` = per-step monitor score (same-task AUROC, alarms, decision rule "gate + timer + alarm"). For a variant
without a prior both are the same array.
"""
import math

import numpy as np
from scipy.optimize import minimize

from .. import features as FT


class Ctx:
    """What a variant may see of a (setting, fold): ids, the fit episodes with labels, metadata, embeddings."""

    def __init__(self, b, fold, split, data_mod):
        self.b, self.fold = b, fold
        self.protocol = fold.split("_")[0]
        self.k = int(fold.split("_")[1])
        self.split = split
        self.D = data_mod
        self.T_g = data_mod.cohort_T_g(b)
        self.n_feat = data_mod.n_features(b)
        self.tce_all = FT.tce_col_all(b)
        self.step_limit = data_mod.step_limit(b, split["fit"])
        self.seed = 0

    def emb(self, key):
        return self.D.embedding(self.b, key)


class Variant:
    name = "base"
    direction = ""
    description = ""
    defaults = {}

    def __init__(self, **cfg):
        self.cfg = dict(self.defaults)
        self.cfg.update(cfg)

    def fit(self, ctx, fit_eps):
        raise NotImplementedError

    def score(self, ctx, eps):
        raise NotImplementedError


# --------------------------------------------------------------------------------------- feature pipeline
class FeaturePipe:
    """inputs ('two' | 'all') -> asinh transform -> integrated statistics (ops) -> optional per-task standardisation
    against the fit successes at the same time index (TimeRef, shrunk with strength k; pooled only on the unseen
    protocol; fit episodes standardised with the other half's successes = cross-fitted) -> [raw integrated |
    standardised] (cfg 'std': 'none' | 'only' | 'both') -> + time features -> global z-scoring over the fit rows."""

    def __init__(self, which="two", ops=FT.OPS, std="none", k=5.0, time_feats=True, transform="asinh",
                 xfit_std=True):
        self.which, self.ops, self.std, self.k = which, tuple(ops), std, k
        self.time_feats, self.transform, self.xfit_std = time_feats, transform, xfit_std

    def _integ(self, ep):
        return FT.integrate(self.tr(ep), self.ops)

    def fit(self, ctx, fit_eps):
        self.ctx = ctx
        self.tr = FT.InputTransform(fit_eps, self.which, self.transform)
        self.T = max(ctx.step_limit, max(e["length"] for e in fit_eps)) + 1
        integ = {e["audit_id"]: self._integ(e) for e in fit_eps}
        self._fit_integ = integ
        if self.std != "none":
            succ = [e for e in fit_eps if int(e["label"]) == 0]
            if not succ:                   # [exp-M0 v2 edge case] no success in a tiny nested fit part
                succ = list(fit_eps)
            pooled_only = ctx.protocol == "unseen"
            tasks = [None if pooled_only else e["task_id"] for e in succ]
            self.ref = FT.TimeRef([integ[e["audit_id"]] for e in succ], [t or "_pool" for t in tasks], self.k, self.T)
            self.pooled_only = pooled_only
            if self.xfit_std:
                h = {e["audit_id"]: (hash_half(e["audit_id"])) for e in fit_eps}
                self.half_refs = {}
                for hh in (0, 1):
                    other = [e for e in succ if h[e["audit_id"]] != hh]
                    if len(other) < 4:
                        other = succ
                    self.half_refs[hh] = FT.TimeRef([integ[e["audit_id"]] for e in other],
                                                    [("_pool" if pooled_only else e["task_id"]) for e in other],
                                                    self.k, self.T)
                self._half = h
        mats = [self._assemble(e, integ[e["audit_id"]], is_fit=True) for e in fit_eps]
        R = np.concatenate(mats)
        self.mu = R.mean(0)
        self.sd = R.std(0) + 1e-8
        self._fit_rows = {e["audit_id"]: (m - self.mu) / self.sd for e, m in zip(fit_eps, mats)}
        return self

    def _assemble(self, ep, Z, is_fit):
        parts = []
        if self.std in ("none", "both"):
            parts.append(Z)
        if self.std != "none":
            g = "_pool" if self.pooled_only else ep["task_id"]
            ref = self.half_refs[self._half[ep["audit_id"]]] if (is_fit and self.xfit_std) else self.ref
            parts.append(np.clip(ref.z(Z, g), -50, 50))
        if self.time_feats:
            t = np.arange(1, len(Z) + 1, dtype=np.float64)[:, None]
            parts.append(np.hstack([t / self.ctx.step_limit, np.log(t)]))
        return np.hstack(parts)

    def rows(self, ep, is_fit=False):
        if is_fit and ep["audit_id"] in self._fit_rows:
            return self._fit_rows[ep["audit_id"]]
        return (self._assemble(ep, self._integ(ep), is_fit=False) - self.mu) / self.sd

    def names(self):
        d = 2 if self.which == "two" else self.ctx.n_feat
        base = [f"{o}{j}" for o in self.ops for j in range(d)]
        out = []
        if self.std in ("none", "both"):
            out += base
        if self.std != "none":
            out += [f"z_{n}" for n in base]
        if self.time_feats:
            out += ["t_rel", "log_t"]
        return out


def hash_half(s):
    h = 0
    for ch in s:
        h = (h * 131 + ord(ch)) % 1000003
    return h % 2


# ------------------------------------------------------------------------------------------- linear learner
def logreg(X, y, w, off=None, l2=1.0, intercept=True, x0=None, n_eff=None, nonneg=False):
    """Weighted logistic regression with offset: min sum_i w_i BCE(y_i, sigmoid(off_i + X_i b + c)) / sum w
    + l2/2 |b|^2 / n_eff (n_eff = number of episodes / pairs, default rows). Returns (b, c)."""
    n, p = X.shape
    off = np.zeros(n) if off is None else off
    W = w / w.sum()
    lam = l2 / max(n_eff or n, 1)

    def obj(theta):
        b = theta[:p]
        c = theta[p] if intercept else 0.0
        z = off + X @ b + c
        l_ = np.logaddexp(0, z) - y * z
        s_ = 1 / (1 + np.exp(-z)) - y
        g = X.T @ (W * s_) + lam * b
        f = float((W * l_).sum() + 0.5 * lam * b @ b)
        if intercept:
            return f, np.concatenate([g, [(W * s_).sum()]])
        return f, g
    th0 = np.zeros(p + int(intercept)) if x0 is None else x0
    bounds = ([(0, None)] * p + ([(None, None)] if intercept else [])) if nonneg else None
    r = minimize(obj, th0, jac=True, method="L-BFGS-B", bounds=bounds, options=dict(maxiter=500))
    return r.x[:p], (r.x[p] if intercept else 0.0)


def episode_rows(pipe, eps, max_rows, rng, is_fit=True):
    """Stack per-step rows of episodes, subsampling steps so that at most max_rows rows are used; returns
    X, episode index per row, time index per row, and the per-row weight correction (L_i / kept_i) so that each
    episode keeps its intended total weight."""
    mats = [pipe.rows(e, is_fit=is_fit) for e in eps]
    tot = sum(len(m) for m in mats)
    frac = min(1.0, max_rows / tot)
    Xs, ei, ti, corr = [], [], [], []
    for j, m in enumerate(mats):
        L = len(m)
        if frac < 1.0:
            k = max(1, int(round(frac * L)))
            idx = np.sort(rng.choice(L, size=k, replace=False))
        else:
            idx = np.arange(L)
        Xs.append(m[idx])
        ei.append(np.full(len(idx), j))
        ti.append(idx)
        corr.append(np.full(len(idx), L / len(idx)))
    return np.concatenate(Xs), np.concatenate(ei), np.concatenate(ti), np.concatenate(corr), mats


def episode_weights(eps, kind):
    """'pooled': every episode weight 1; 'balanced': every (task, outcome) cell of tasks with both outcomes the
    same total weight (rl_common.balanced_weights rule), 0 for one-outcome tasks; 'steps': official per-step loss
    (weight L_i)."""
    n = len(eps)
    if kind == "pooled":
        return np.ones(n)
    if kind == "steps":
        return np.array([e["length"] for e in eps], float)
    if kind == "balanced":
        cnt = {}
        for e in eps:
            k = (e["task_id"], int(e["label"]))
            cnt[k] = cnt.get(k, 0) + 1
        tasks = sorted({e["task_id"] for e in eps})
        both = [t for t in tasks if cnt.get((t, 0), 0) and cnt.get((t, 1), 0)]
        G = max(len(both), 1)
        if not both:                       # [exp-M0 v2 edge case] no task with both outcomes -> pooled weights
            return np.ones(n)
        return np.array([(n / (2 * cnt[(e["task_id"], int(e["label"]))] * G)) if e["task_id"] in both else 0.0
                         for e in eps])
    raise KeyError(kind)


def rank_pairs(eps, mats, n_pairs, rng, t_max_frac=1.0, T_g=None, groups=None):
    """Task-stratified at-risk pairs: (failure i, success j) of the same task, both still running at cutoff t
    (L > t, 0-based t), sampled with probability proportional to the number of such pairs at (task, t) (= the
    pair weighting of the same-task at-risk AUROC). Returns difference rows x_i(t) - x_j(t)."""
    by_task = {}
    for j, e in enumerate(eps):
        key = e["task_id"] if groups is None else (e["task_id"], int(groups[j]))   # groups: pairs only inside a group
        by_task.setdefault(key, ([], []))[int(e["label"])].append(j)
    cells = []
    for g, (S, F) in by_task.items():
        if not S or not F:
            continue
        LS = np.array([eps[j]["length"] for j in S])
        LF = np.array([eps[j]["length"] for j in F])
        Tm = int(min(LS.max(), LF.max()))
        if T_g is not None and t_max_frac < 1.0:
            Tm = min(Tm, max(1, math.ceil(t_max_frac * T_g[g if groups is None else g[0]])))
        for t in range(Tm):
            nf, ns = int((LF > t).sum()), int((LS > t).sum())
            if nf and ns:
                cells.append((g, t, nf * ns))
    if not cells:
        return None
    w = np.array([c[2] for c in cells], float)
    counts = rng.multinomial(n_pairs, w / w.sum())
    rows = []
    for (g, t, _), c in zip(cells, counts):
        if c == 0:
            continue
        S, F = by_task[g]
        Fa = [j for j in F if eps[j]["length"] > t]
        Sa = [j for j in S if eps[j]["length"] > t]
        fi = rng.choice(Fa, size=c)
        si = rng.choice(Sa, size=c)
        rows.append(np.stack([mats[a][t] - mats[s][t] for a, s in zip(fi, si)]))
    return np.concatenate(rows)


def strat_folds(eps, K, seed):
    """Inner cross-fitting folds of the fit episodes, stratified by (task, outcome)."""
    rng = np.random.default_rng(seed)
    strata = {}
    for j, e in enumerate(eps):
        strata.setdefault((e["task_id"], int(e["label"])), []).append(j)
    f = np.zeros(len(eps), int)
    off = 0
    for k in sorted(strata):
        idx = np.array(strata[k])
        rng.shuffle(idx)
        f[idx] = (np.arange(len(idx)) + off) % K
        off += len(idx)
    return f
