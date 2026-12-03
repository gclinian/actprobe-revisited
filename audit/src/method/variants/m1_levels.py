"""[exp-M1] Second version of the method (prediction Q44): `levels_v2` and its development variants.

LevelsV2 (frozen definition of Q44 / the lead's brief):
  * evidence = non-negative stack of two members, STAC-Single (`ref_stac`) and boosted trees on the integrated
    statistics of the two paper features, task-standardised (`d1_gbt2_tstd`, its own Platt step switched off as in
    stack_shrunk); member evidence CROSS-FITTED inside the fit part (K = 3; seen: stratified by task and outcome;
    unseen: task-disjoint; one fit task -> episode-level folds), each member z-scored over its cross-fitted steps;
    plain non-negative weights by a POOLED per-step logistic loss (every episode weight 1 spread over its steps,
    intercept, no ridge penalty; the intercept is not part of the evidence);
  * prior as in v1 (features.prior_logits: seen = Beta-binomial shrunk per-task rate; unseen = kernel prior in
    instruction-embedding space, leave-own-task-out for fit episodes);
  * clock term in the POOLED score only: clk_t = t / m_g, t = 1-based call index, m_g = median length of the fit
    part's successes of task g if the task has >= 5 of them (the threshold of the harness's existing time term),
    else the pooled median of the fit successes; unseen protocol: always the pooled median. Composed score
    sigmoid(prior + a * e_t + gamma * clk_t + c); (a, gamma, c) fitted jointly by the Platt objective of
    features.platt (episode weight 1 spread over its steps) on the cross-fitted evidence of the fit part, the clock
    of a fit episode computed from the successes of the OTHER cross-fitting folds. clock=False -> gamma = 0 and
    features.platt itself (v1 calibration);
  * the caller decides what the fit part is: on development data the unit's fit part (protocol v3); in the test
    evaluation (scripts/m1_eval.py, m1_eval_table1.py) the UNION of the fold's train and validation splits. The
    cross-fitted (out-of-fold) evidence and composed score of every fit episode are kept in `self.oof` so that
    alarm thresholds / rule parameters can be calibrated on held-out-by-cross-fitting scores of that union.
  * hs_settings: settings on which a third member `hs_member` (hidden-state member) is added (development
    candidate of Q44 (c); empty in the frozen configuration unless (c) shows a gain whose interval excludes 0).

HSPCAGBT (development candidate (c), pi0.5 settings only): boosted trees on integrated statistics of the PCA
projection (k = 16, fitted on the fit part's per-call hidden states, standardised per dimension) of the per-call
hidden state, its step-to-step change in PCA space, and the norm of the standardised step-to-step change; ops
mean / max / last; time features; task-balanced loss, HistGradientBoosting as d1_gbt2_tstd, no monotone
constraints. Hidden states: the release's mean-pooled per-call hidden states (raw_hs, 1024-d) as used by
scripts/hs_train.py, read from a cache set by set_hs_source() (development: unlocked episodes only).
"""
import pickle
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

from .. import features as FT
from . import make, reg
from .base import FeaturePipe, Variant, strat_folds
from .learned import EvidenceModel
from .v2 import nested_split, strip

# ---------------------------------------------------------------------------------------------- hidden states
_HS = {"dir": None, "data": {}}


def set_hs_source(directory):
    """Directory with <B>.pkl = {audit_id: float32 (L, 1024)}."""
    _HS["dir"] = Path(directory)
    _HS["data"] = {}


def hs_of(b, audit_id):
    if b not in _HS["data"]:
        if _HS["dir"] is None:
            raise RuntimeError("hidden-state source not set (m1_levels.set_hs_source)")
        with open(_HS["dir"] / f"{b}.pkl", "rb") as f:
            _HS["data"][b] = pickle.load(f)["hs"]
    return _HS["data"][b][audit_id]


class HSPipe(FeaturePipe):
    """Inputs = [PCA_k(h_t), PCA_k(h_t) - PCA_k(h_{t-1}), |h~_t - h~_{t-1}| / sqrt(d)] (h~ standardised with the fit
    part's per-dimension mean / sd; first-step changes 0) -> integrated statistics (ops) -> + time features ->
    global z-scoring over the fit rows. No per-task standardisation."""

    def __init__(self, k_pca=16, ops=("mean", "max", "last"), max_pca_rows=20000):
        super().__init__(which="hs", ops=ops, std="none", time_feats=True)
        self.k_pca, self.max_pca_rows = k_pca, max_pca_rows

    def _inputs(self, ep):
        H = (np.asarray(hs_of(self.b, ep["audit_id"]), np.float64) - self.hmu) / self.hsd
        Z = H @ self.V.T
        dZ = np.vstack([np.zeros((1, Z.shape[1])), np.diff(Z, axis=0)])
        dn = np.r_[0.0, np.linalg.norm(np.diff(H, axis=0), axis=1) / np.sqrt(H.shape[1])][:, None]
        return np.hstack([Z, dZ, dn])

    def fit(self, ctx, fit_eps):
        self.ctx, self.b = ctx, ctx.b
        Hs = [np.asarray(hs_of(ctx.b, e["audit_id"]), np.float64) for e in fit_eps]
        for e, h in zip(fit_eps, Hs):
            assert h.shape[0] == e["length"], (e["audit_id"], h.shape, e["length"])
        A = np.concatenate(Hs)
        self.hmu = A.mean(0)
        self.hsd = A.std(0) + 1e-6
        rng = np.random.default_rng(31000 + ctx.k)
        idx = rng.choice(len(A), size=min(len(A), self.max_pca_rows), replace=False)
        X = (A[idx] - self.hmu) / self.hsd
        X = X - X.mean(0)
        _, _, Vt = np.linalg.svd(X, full_matrices=False)
        self.V = Vt[: self.k_pca]
        self.tr = self._inputs
        self.T = max(ctx.step_limit, max(e["length"] for e in fit_eps)) + 1
        integ = {e["audit_id"]: self._integ(e) for e in fit_eps}
        mats = [self._assemble(e, integ[e["audit_id"]], is_fit=True) for e in fit_eps]
        R = np.concatenate(mats)
        self.mu = R.mean(0)
        self.sd = R.std(0) + 1e-8
        self._fit_rows = {e["audit_id"]: (m - self.mu) / self.sd for e, m in zip(fit_eps, mats)}
        return self

    def names(self):
        d = 2 * self.k_pca + 1
        return [f"{o}{j}" for o in self.ops for j in range(d)] + ["t_rel", "log_t"]


class HSPCAGBT(EvidenceModel):
    defaults = dict(EvidenceModel.defaults, which="hs", std="none", learner="gbt", loss="balanced", K=2,
                    max_rows=40000, mono=False, k_pca=16, hs_ops=("mean", "max", "last"))

    def _pipe(self):
        return HSPipe(k_pca=self.cfg["k_pca"], ops=self.cfg["hs_ops"])


# ------------------------------------------------------------------------------------------------- levels_v2
def _clock_medians(succ_eps, protocol, min_succ):
    """({task: median success length} for tasks with >= min_succ successes (seen only), pooled median)."""
    Ls = np.array([e["length"] for e in succ_eps], float)
    pooled = float(np.median(Ls)) if len(Ls) else 1.0
    per = {}
    if protocol == "seen":
        by = {}
        for e in succ_eps:
            by.setdefault(e["task_id"], []).append(e["length"])
        per = {t: float(np.median(v)) for t, v in by.items() if len(v) >= min_succ}
    return per, max(pooled, 1.0)


def _clock(ep, per, pooled):
    m = per.get(ep["task_id"], pooled)
    return np.arange(1, ep["length"] + 1, dtype=np.float64) / max(m, 1.0)


def platt_clock(scores, clocks, labels, offsets):
    """features.platt with an additional clock regressor: min_(a, g, c) sum_e mean_t BCE(y_e, sigmoid(b_e + a s_et +
    g k_et + c)), episode weight 1 spread over its steps. Returns (a, g, c)."""
    F = np.concatenate(scores)
    K = np.concatenate(clocks)
    Bv = np.concatenate([np.full(len(s), b) for s, b in zip(scores, offsets)])
    Y = np.concatenate([np.full(len(s), float(y)) for s, y in zip(scores, labels)])
    W = np.concatenate([np.full(len(s), 1.0 / len(s)) for s in scores]) / len(scores)
    sF, sK = F.std() + 1e-12, K.std() + 1e-12

    def obj(p):
        z = Bv + p[0] * F / sF + p[1] * K / sK + p[2]
        l_ = np.logaddexp(0, z) - Y * z
        s_ = 1 / (1 + np.exp(-z)) - Y
        return float((W * l_).sum()), np.array([(W * s_ * F / sF).sum(), (W * s_ * K / sK).sum(), (W * s_).sum()])
    r = minimize(obj, np.array([1.0, 0.0, 0.0]), jac=True, method="L-BFGS-B")
    return float(r.x[0] / sF), float(r.x[1] / sK), float(r.x[2])


class LevelsV2(Variant):
    defaults = dict(members=("ref_stac", "d1_gbt2_tstd"), K=3, clock=True, min_succ_task=5,
                    hs_settings=(), hs_member="m1_hs_pca_gbt")

    def _member_names(self, b):
        ms = list(self.cfg["members"])
        if b in tuple(self.cfg["hs_settings"]):
            ms.append(self.cfg["hs_member"])
        return ms

    def _members(self, b):
        out = []
        for m in self._member_names(b):
            v = make(m)
            if v.cfg.get("compose") == "platt":
                v.cfg["compose"] = "none"
            out.append(v)
        return out

    def _weights(self, mats, eps):
        """Non-negative weights, pooled per-step logistic loss with intercept, no penalty (abl_pooledw at lambda 0)."""
        X = np.concatenate(mats)
        y = np.concatenate([np.full(len(m), float(e["label"])) for e, m in zip(eps, mats)])
        w = np.concatenate([np.full(len(m), 1.0 / len(m)) for m in mats])
        w = w / w.sum()
        p = X.shape[1]

        def obj(th):
            b, c = th[:p], th[p]
            z = X @ b + c
            l_ = np.logaddexp(0, z) - y * z
            s = 1 / (1 + np.exp(-z)) - y
            return float((w * l_).sum()), np.r_[X.T @ (w * s), (w * s).sum()]
        x0 = np.r_[1.0, np.zeros(p - 1), 0.0]
        r = minimize(obj, x0, jac=True, method="L-BFGS-B", bounds=[(0, None)] * p + [(None, None)])
        return r.x[:p], float(r.x[p])

    def fit(self, ctx, fit_eps):
        c = self.cfg
        self.fit_eps = fit_eps
        self.protocol = ctx.protocol
        if ctx.protocol == "seen":
            folds = strat_folds(fit_eps, c["K"], 8000 + ctx.k)
        else:
            folds = nested_split(ctx, fit_eps, c["K"], 8000 + ctx.k)[0]
        K = int(folds.max()) + 1
        self.degenerate = K < 2
        if self.degenerate:                # one fit task (unseen): episode-level folds
            folds = strat_folds(fit_eps, c["K"], 8000 + ctx.k)
            K = int(folds.max()) + 1
        self.member_names = self._member_names(ctx.b)
        nm = len(self.member_names)
        cross = [[None] * len(fit_eps) for _ in range(nm)]
        clocks = [None] * len(fit_eps)
        for kk in range(K):
            tr = [e for e, f in zip(fit_eps, folds) if f != kk]
            ho_idx = np.nonzero(folds == kk)[0]
            for m_i, m in enumerate(self._members(ctx.b)):
                m.fit(ctx, tr)
                for j, (s, ev) in zip(ho_idx, m.score(ctx, [strip(fit_eps[j]) for j in ho_idx])):
                    cross[m_i][j] = ev
            per, pooled = _clock_medians([e for e in tr if int(e["label"]) == 0], ctx.protocol, c["min_succ_task"])
            for j in ho_idx:
                clocks[j] = _clock(fit_eps[j], per, pooled)
        R = [np.concatenate(cr) for cr in cross]
        self.mu = np.array([r.mean() for r in R])
        self.sd = np.array([r.std() + 1e-9 for r in R])
        mats = [np.stack([(cross[m][j] - self.mu[m]) / self.sd[m] for m in range(nm)], 1) for j in range(len(fit_eps))]
        self.w, self.w_intercept = self._weights(mats, fit_eps)
        ev = [m_ @ self.w for m_ in mats]
        off = FT.prior_logits(ctx, fit_eps, fit_eps, for_fit=True)
        ys = [int(e["label"]) for e in fit_eps]
        if c["clock"]:
            self.a, self.g, self.c0 = platt_clock(ev, clocks, ys, off)
        else:
            self.a, self.c0 = FT.platt(ev, ys, off)
            self.g = 0.0
        self.oof = {e["audit_id"]: (FT.sigmoid(p + self.a * v + self.g * k + self.c0), v)
                    for e, v, k, p in zip(fit_eps, ev, clocks, off)}
        self.oof_folds = {e["audit_id"]: int(f) for e, f in zip(fit_eps, folds)}
        self.per_med, self.pooled_med = _clock_medians([e for e in fit_eps if int(e["label"]) == 0], ctx.protocol,
                                                       c["min_succ_task"])
        self.full = self._members(ctx.b)
        for m in self.full:
            m.fit(ctx, fit_eps)
        return self

    def score(self, ctx, eps):
        outs = [m.score(ctx, eps) for m in self.full]
        pr = FT.prior_logits(ctx, self.fit_eps, eps)
        res = []
        for j, (e, p) in enumerate(zip(eps, pr)):
            Z = np.stack([(outs[m][j][1] - self.mu[m]) / self.sd[m] for m in range(len(outs))], 1)
            ev = Z @ self.w
            k = _clock(e, self.per_med, self.pooled_med)
            res.append((FT.sigmoid(p + self.a * ev + self.g * k + self.c0), ev))
        return res


# ---------------------------------------------------------------------------------------------- registry
reg("m1_hs_pca_gbt", HSPCAGBT, "M1", "hidden-state member (pi0.5 only): boosted trees on integrated PCA(16) of the per-call hidden state + its step-to-step change (+ change norm), task-balanced")
reg("m1_lv2_noclock", LevelsV2, "M1", "levels_v2 without the clock: non-negative stack (pooled logistic weights, no shrinkage) of STAC-Single + d1_gbt2_tstd, cross-fitted K=3; prior as v1; Platt calibration",
    clock=False)
reg("m1_lv2_clock", LevelsV2, "M1", "levels_v2 development copy: m1_lv2_noclock + clock term t / median task success length in the pooled score (coefficient fitted with the calibration on cross-fitted scores)",
    clock=True)
reg("m1_lv2_hs_noclock", LevelsV2, "M1", "m1_lv2_noclock + hidden-state member m1_hs_pca_gbt on the two pi0.5 settings (development candidate (c))",
    clock=False, hs_settings=("pi05_robocasa", "pi05_robocasa_multistage"))

# ------------------------------------------------------------------ FROZEN (Q44; batch 5, commit 099224e)
# Decision (c) by the rule fixed in JOURNAL.md before the result: hidden-state member NOT included (four-cell gain
# -0.27 [-2.05, +1.35], lower end <= 0; results/method/m1_batch5.md). levels_v2 = m1_lv2_clock (identical config).
# In the test evaluations it is fitted on train + validation (scripts/m1_eval.py, m1_eval_table1.py).
reg("levels_v2", LevelsV2, "M1", "FROZEN second version of the method (Q44): non-negative stack (pooled logistic weights, no shrinkage) of STAC-Single + d1_gbt2_tstd, member scores cross-fitted K=3; prior as v1; clock term t / median task success length (pooled for unseen tasks) in the pooled score, coefficient fitted with the calibration on cross-fitted scores; no hidden-state member; fitted on train + validation in the test evaluations",
    clock=True, hs_settings=())
