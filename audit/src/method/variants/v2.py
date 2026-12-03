"""[exp-M0] Batch-2 variants (development protocol v2): shrinkage towards the training-free score, cross-setting
boosting, progress templates. Every choice is made inside the unit's fit part (nested), never on its dev part."""
import math

import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm

from .. import features as FT
from .base import (Ctx, FeaturePipe, Variant, episode_rows, episode_weights, hash_half, logreg, rank_pairs,
                   strat_folds)
from .learned import EvidenceModel

OPS4 = ("cum", "mean", "max", "last")


# ------------------------------------------------------------------------------------------------ helpers
def stac(ep):
    return np.cumsum(ep["raw2"][:, 1].astype(np.float32)).astype(np.float64)


def within_auc(eps, evs, T_g, q=0.25):
    """Same-task at-risk AUROC (window max up to ceil(q T_g)) of evidence arrays; (U, pairs)."""
    by = {}
    for e, s in zip(eps, evs):
        c = max(1, math.ceil(q * T_g[e["task_id"]]))
        if e["length"] < c:
            continue
        by.setdefault(e["task_id"], ([], []))[int(e["label"])].append(float(np.max(s[:c])))
    U = P = 0.0
    for S_, F_ in by.values():
        if not S_ or not F_:
            continue
        S_, F_ = np.array(S_), np.array(F_)
        d = F_[:, None] - S_[None, :]
        U += (d > 0).sum() + 0.5 * (d == 0).sum()
        P += d.size
    return U, P


def nested_split(ctx, eps, K, seed):
    """Seen: (task, outcome)-stratified K folds; unseen: task-disjoint folds (K <= number of tasks)."""
    if ctx.protocol == "seen":
        return strat_folds(eps, K, seed), K
    tasks = sorted({e["task_id"] for e in eps})
    rng = np.random.default_rng(seed)
    rng.shuffle(tasks)
    K = min(K, len(tasks))
    tj = {t: n % K for n, t in enumerate(tasks)}
    return np.array([tj[e["task_id"]] for e in eps]), K


def strip(e):
    return {k: v for k, v in e.items() if k != "label"}


# ---------------------------------------------------------------------- Newton boosting with an offset
class OffsetBooster:
    """Logistic gradient boosting (Newton leaf values with L2 lam) starting from a fixed per-row offset; trees from
    sklearn DecisionTreeRegressor on the gradient; weighted rows."""

    def __init__(self, lr=0.05, leaves=8, min_leaf=200, lam=10.0, seed=0):
        self.lr, self.leaves, self.min_leaf, self.lam, self.seed = lr, leaves, min_leaf, lam, seed
        self.trees = []

    def fit(self, X, y, w, off, n_trees, monitor=None, every=10):
        from sklearn.tree import DecisionTreeRegressor
        w = w / w.mean()
        F = off.copy()
        hist = []
        if monitor is not None:
            hist.append((0, monitor(self)))
        for m in range(n_trees):
            p = 1 / (1 + np.exp(-F))
            g = y - p
            h = np.maximum(p * (1 - p), 1e-6)
            t = DecisionTreeRegressor(max_leaf_nodes=self.leaves, min_samples_leaf=self.min_leaf,
                                      random_state=self.seed + m)
            t.fit(X, g / h, sample_weight=w * h)
            leaf = t.apply(X)
            n = int(leaf.max()) + 1
            num = np.bincount(leaf, weights=w * g, minlength=n)
            den = np.bincount(leaf, weights=w * h, minlength=n) + self.lam
            vals = num / den
            self.trees.append((t, vals))
            F += self.lr * vals[leaf]
            if monitor is not None and (m + 1) % every == 0:
                hist.append((m + 1, monitor(self)))
        return hist

    def predict(self, X, n=None):
        out = np.zeros(len(X))
        for t, vals in self.trees[: (len(self.trees) if n is None else n)]:
            out += self.lr * vals[t.apply(X)]
        return out


class GBTOffsetSTAC(Variant):
    """(b) Boosted trees starting from the rank-transformed STAC-Single score: offset o_t = a * Phi^-1(ECDF_fit(STAC_t))
    + c (task-balanced logistic fit of a, c); trees on the d1_gbt_all_tstd inputs (ALL features integrated
    cum/mean/max/last + per-task standardised); lr 0.05, 8 leaves, >= 200 rows per leaf, leaf L2 10; number of trees
    by nested early stopping on a 1/3 hold-out of the fit part (same-task at-risk AUROC q .25, every 10 trees,
    0 trees allowed), then refitted on the whole fit part. Pooled score: Platt with the prior on the fit part."""
    defaults = dict(max_trees=200, lr=0.05, leaves=8, min_leaf=200, lam=10.0, max_rows=40000)

    def _offset_feats(self, ep):
        s = stac(ep)
        u = np.searchsorted(self.sorted_s, s, side="right") / (len(self.sorted_s) + 1)
        return norm.ppf(np.clip(u, 1e-4, 1 - 1e-4))

    def _rows(self, eps, rng, is_fit=True):
        X, ei, ti, corr, _ = episode_rows(self.pipe, eps, self.cfg["max_rows"], rng, is_fit=is_fit)
        zs = [self._offset_feats(e) for e in eps]
        z = np.array([zs[j][t] for j, t in zip(ei, ti)])
        w_ep = episode_weights(eps, "balanced")
        L = np.array([e["length"] for e in eps], float)
        w = (w_ep / L)[ei] * corr
        y = np.array([int(e.get("label", 0)) for e in eps], float)[ei]
        return X, z, y, w

    def fit(self, ctx, fit_eps):
        c = self.cfg
        self.fit_eps, self.ctx = fit_eps, ctx
        rng = np.random.default_rng(5000 + ctx.k)
        self.pipe = FeaturePipe(which="all", ops=OPS4, std="both").fit(ctx, fit_eps)
        self.sorted_s = np.sort(np.concatenate([stac(e) for e in fit_eps]))
        X, z, y, w = self._rows(fit_eps, rng)
        keep = w > 0
        X, z, y, w = X[keep], z[keep], y[keep], w[keep]
        ab, a0 = logreg(z[:, None], y, w, l2=1e-3, n_eff=len(fit_eps))
        self.a, self.c_off = float(ab[0]), float(a0)
        # nested early stopping
        folds = strat_folds(fit_eps, 3, 6000 + ctx.k)
        tr = [e for e, f in zip(fit_eps, folds) if f != 0]
        ho = [e for e, f in zip(fit_eps, folds) if f == 0]
        Xt, zt, yt, wt = self._rows(tr, rng)
        kt = wt > 0
        Xh = [self.pipe.rows(e, is_fit=True) for e in ho]
        oh = [self.a * self._offset_feats(e) + self.c_off for e in ho]
        bst = OffsetBooster(c["lr"], c["leaves"], c["min_leaf"], c["lam"], seed=ctx.k)

        cache = dict(n=0, pred=[np.zeros(len(x)) for x in Xh])

        def mon(bb):                       # incremental held-out predictions (same numbers as bb.predict)
            for t, vals in bb.trees[cache["n"]:]:
                for j, x in enumerate(Xh):
                    cache["pred"][j] += bb.lr * vals[t.apply(x)]
            cache["n"] = len(bb.trees)
            U, P = within_auc(ho, [o + p_ for o, p_ in zip(oh, cache["pred"])], ctx.T_g)
            return U / P if P else 0.0
        hist = bst.fit(Xt[kt], yt[kt], wt[kt], self.a * zt[kt] + self.c_off, c["max_trees"], monitor=mon)
        base = hist[0][1]
        best_n, best_v = 0, base
        for n, v in hist:
            if v > best_v + 1e-4:
                best_n, best_v = n, v
        self.n_trees, self.es_hist = best_n, hist
        self.bst = OffsetBooster(c["lr"], c["leaves"], c["min_leaf"], c["lam"], seed=ctx.k)
        if best_n:
            self.bst.fit(X, y, w, self.a * z + self.c_off, best_n)
        ev = [self.evidence(e, True) for e in fit_eps]
        off = FT.prior_logits(ctx, fit_eps, fit_eps, for_fit=True)
        self.pa, self.pc = FT.platt(ev, [int(e["label"]) for e in fit_eps], off)
        return self

    def evidence(self, ep, is_fit=False):
        o = self.a * self._offset_feats(ep) + self.c_off
        if not self.n_trees:
            return o
        return o + self.bst.predict(self.pipe.rows(ep, is_fit=is_fit))

    def score(self, ctx, eps):
        pr = FT.prior_logits(ctx, self.fit_eps, eps)
        return [(FT.sigmoid(p + self.pa * ev + self.pc), ev) for p, ev in ((p, self.evidence(e)) for e, p in zip(eps, pr))]


# ------------------------------------------------------------------------------------- (a) nested selection
class SelNested(Variant):
    """(a) Per unit (= per setting and fold), choose one library member by nested cross-fitted same-task at-risk AUROC
    (q .25) on the fit part (seen: 3 stratified folds; unseen: up to 3 task-disjoint folds); STAC-Single is the
    default and is replaced only by a member whose nested mean beats STAC-Single's by more than the member's own
    standard error over the nested folds (sd / sqrt(K)). With fewer than 2 nested folds STAC-Single is kept."""
    defaults = dict(library=("ref_stac", "d2_cusum_task", "d2_ewma_task", "d1_gbt_all_tstd", "d1_gbt2_tstd",
                             "d1_bal_all_tstd", "d13_stack_lin"), K=3)

    def fit(self, ctx, fit_eps):
        from . import make
        c = self.cfg
        folds, K = nested_split(ctx, fit_eps, c["K"], 7000 + ctx.k)
        self.table = {}
        if K >= 2:
            for name in c["library"]:
                per = []
                for kk in range(K):
                    tr = [e for e, f in zip(fit_eps, folds) if f != kk]
                    ho = [e for e, f in zip(fit_eps, folds) if f == kk]
                    if len({int(e["label"]) for e in tr}) < 2:
                        per.append(float("nan"))
                        continue
                    m = make(name)
                    if m.cfg.get("compose") == "platt":
                        m.cfg["compose"] = "none"
                    try:
                        m.fit(ctx, tr)
                        evs = [ev for _, ev in m.score(ctx, [strip(e) for e in ho])]
                    except Exception as ex:  # noqa: BLE001  (member not fittable on this nested part)
                        self.errors = getattr(self, "errors", []) + [f"{name} fold {kk}: {type(ex).__name__}"]
                        per.append(float("nan"))
                        continue
                    U, P = within_auc(ho, evs, ctx.T_g)
                    per.append(U / P if P else float("nan"))
                per = np.array(per)
                ok = per[np.isfinite(per)]
                self.table[name] = dict(per_fold=per.tolist(), mean=float(ok.mean()) if len(ok) else float("nan"),
                                        se=float(ok.std(ddof=1) / math.sqrt(len(ok))) if len(ok) > 1 else float("inf"))
        chosen = "ref_stac"
        if "ref_stac" in self.table and np.isfinite(self.table["ref_stac"]["mean"]):
            base = self.table["ref_stac"]["mean"]
            cands = [(v["mean"], n) for n, v in self.table.items()
                     if n != "ref_stac" and np.isfinite(v["mean"]) and v["mean"] - base > v["se"]]
            if cands:
                chosen = max(cands)[1]
        self.chosen = chosen
        try:
            self.model = make(chosen).fit(ctx, fit_eps)
        except Exception as ex:  # noqa: BLE001
            self.errors = getattr(self, "errors", []) + [f"final {chosen}: {type(ex).__name__} -> ref_stac"]
            self.chosen = "ref_stac"
            self.model = make("ref_stac").fit(ctx, fit_eps)
        return self

    def score(self, ctx, eps):
        return self.model.score(ctx, eps)


# ------------------------------------------------------------------------------- (c) shrunk stacking
def _pair_obj(D_, w0, lam, n_eff):
    """mean logistic loss of +D and -D pairs (no intercept) + 0.5 lam / n_eff |w - w0|^2."""
    def f(w):
        from scipy.special import expit
        z = D_ @ w
        l_ = np.logaddexp(0, -z)
        s = -expit(-z)
        g = D_.T @ s / len(z) + lam / n_eff * (w - w0)
        return float(l_.mean() + 0.5 * lam / n_eff * np.sum((w - w0) ** 2)), g
    return f


class StackShrunk(Variant):
    """(c) Non-negative stacking (members STAC-Single, d1_gbt_all_tstd, d7_self_tce; member evidence cross-fitted
    K = 3 inside fit, z-scored) with a ridge penalty towards the STAC-only weight vector w0 = (w_STAC, 0, 0) (w_STAC
    fitted alone); penalty lambda in LAMS chosen by nested cross-fitting over the same K groups (weights on K-1 groups'
    cross-fitted scores, same-task at-risk AUROC on the remaining group; ties -> the larger lambda). Pairs of the
    ranking loss only inside one cross-fitting fold (scores of the same member model)."""
    defaults = dict(members=("ref_stac", "d1_gbt_all_tstd", "d7_self_tce"), K=3, n_pairs=30000,
                    lams=(0.0, 10.0, 100.0, 1000.0, 10000.0))

    def _members(self):
        from . import make
        out = []
        for m in self.cfg["members"]:
            v = make(m)
            if v.cfg.get("compose") == "platt":
                v.cfg["compose"] = "none"
            out.append(v)
        return out

    def _fitw(self, eps, mats, lam, rng, groups=None):
        D_ = rank_pairs(eps, mats, self.cfg["n_pairs"], rng, groups=groups)
        if D_ is None:
            return self.w0.copy()
        n_eff = len(eps)
        r = minimize(_pair_obj(D_, self.w0, lam, n_eff), self.w0.copy(), jac=True, method="L-BFGS-B",
                     bounds=[(0, None)] * len(self.w0))
        return r.x

    def fit(self, ctx, fit_eps):
        c = self.cfg
        self.fit_eps = fit_eps
        folds = strat_folds(fit_eps, c["K"], 8000 + ctx.k) if ctx.protocol == "seen" else nested_split(ctx, fit_eps, c["K"], 8000 + ctx.k)[0]
        K = int(folds.max()) + 1
        self.degenerate = K < 2
        if self.degenerate:                # [after batch 2] one fit task (unseen): episode-level folds, lambda = max
            folds = strat_folds(fit_eps, c["K"], 8000 + ctx.k)
            K = int(folds.max()) + 1
        cross = [[None] * len(fit_eps) for _ in c["members"]]
        for kk in range(K):
            tr = [e for e, f in zip(fit_eps, folds) if f != kk]
            ho_idx = np.nonzero(folds == kk)[0]
            for m_i, m in enumerate(self._members()):
                m.fit(ctx, tr)
                for j, (s, ev) in zip(ho_idx, m.score(ctx, [strip(fit_eps[j]) for j in ho_idx])):
                    cross[m_i][j] = ev
        R = [np.concatenate(cr) for cr in cross]
        self.mu = np.array([r.mean() for r in R])
        self.sd = np.array([r.std() + 1e-9 for r in R])
        mats = [np.stack([(cross[m][j] - self.mu[m]) / self.sd[m] for m in range(len(R))], 1) for j in range(len(fit_eps))]
        rng = np.random.default_rng(9000 + ctx.k)
        Ds = rank_pairs(fit_eps, [m_[:, :1] for m_ in mats], c["n_pairs"], rng, groups=folds)
        ws, _ = logreg(np.vstack([Ds, -Ds]), np.r_[np.ones(len(Ds)), np.zeros(len(Ds))], np.ones(2 * len(Ds)),
                       intercept=False, nonneg=True, n_eff=len(fit_eps))
        self.w0 = np.r_[ws[0], np.zeros(len(R) - 1)]
        scores = {}
        if K >= 2 and not self.degenerate:
            for lam in c["lams"]:
                U = P = 0.0
                for kk in range(K):
                    tri = [j for j in range(len(fit_eps)) if folds[j] != kk]
                    hoi = [j for j in range(len(fit_eps)) if folds[j] == kk]
                    w = self._fitw([fit_eps[j] for j in tri], [mats[j] for j in tri], lam, rng, groups=folds[tri])
                    u, p = within_auc([fit_eps[j] for j in hoi], [mats[j] @ w for j in hoi], ctx.T_g)
                    U += u
                    P += p
                scores[lam] = U / P if P else 0.0
            best = max(scores.values())
            self.lam = max(l_ for l_, v in scores.items() if v >= best - 1e-9)
        else:
            self.lam = max(c["lams"])
        self.lam_scores = scores
        self.w = self._fitw(fit_eps, mats, self.lam, rng, groups=folds)
        ev = [m_ @ self.w for m_ in mats]
        off = FT.prior_logits(ctx, fit_eps, fit_eps, for_fit=True)
        self.a, self.c0 = FT.platt(ev, [int(e["label"]) for e in fit_eps], off)
        self.full = self._members()
        for m in self.full:
            m.fit(ctx, fit_eps)
        return self

    def score(self, ctx, eps):
        outs = [m.score(ctx, eps) for m in self.full]
        pr = FT.prior_logits(ctx, self.fit_eps, eps)
        res = []
        for j, p in enumerate(pr):
            Z = np.stack([(outs[m][j][1] - self.mu[m]) / self.sd[m] for m in range(len(outs))], 1)
            ev = Z @ self.w
            res.append((FT.sigmoid(p + self.a * ev + self.c0), ev))
        return res


# --------------------------------------------------------------------------- (d) hierarchical pooling
class HierPool(Variant):
    """(d) Per-setting task-balanced logistic models on the integrated two features (+ per-task standardisation, time
    features; the same unit in every setting that has it), coefficients shrunk by empirical Bayes towards their
    precision-weighted cross-setting mean: beta_s* = (tau^2 beta_s + v_s mu) / (tau^2 + v_s), v_s = diagonal of the
    inverse Fisher information (episode-weighted), tau^2 = max(0, between-setting variance - mean v) per
    coefficient; intercepts not shrunk. Pooled score: Platt with the prior on the target's fit part."""
    defaults = dict(l2=1.0, max_rows=30000)

    def fit(self, ctx, fit_eps):
        c = self.cfg
        D = ctx.D
        rng = np.random.default_rng(10000 + ctx.k)
        self.fit_eps = fit_eps
        B, V, b0s = {}, {}, {}
        for b2 in D.SETTINGS:
            if ctx.fold not in D.folds(b2, ctx.protocol):
                continue
            if b2 == ctx.b:
                eps2, ctx2 = fit_eps, ctx
            else:
                sp2 = D.screening_split(b2, ctx.fold)
                eps2, ctx2 = D.episodes(b2, sp2["fit"]), Ctx(b2, ctx.fold, sp2, D)
            pipe = FeaturePipe(which="two", ops=FT.OPS, std="both").fit(ctx2, eps2)
            if b2 == ctx.b:
                self.pipe = pipe
            X, ei, ti, corr, _ = episode_rows(pipe, eps2, c["max_rows"], rng, is_fit=True)
            w_ep = episode_weights(eps2, "balanced")
            L = np.array([e["length"] for e in eps2], float)
            w = (w_ep / L)[ei] * corr
            y = np.array([int(e["label"]) for e in eps2], float)[ei]
            k = w > 0
            X, y, w = X[k], y[k], w[k]
            b, b0 = logreg(X, y, w, l2=c["l2"], n_eff=len(eps2))
            p = 1 / (1 + np.exp(-(X @ b + b0)))
            Wn = w / w.sum() * len(eps2)
            H = (X * (Wn * p * (1 - p))[:, None]).T @ X + c["l2"] * np.eye(X.shape[1])
            B[b2], V[b2], b0s[b2] = b, np.diag(np.linalg.inv(H)), b0
        Bm = np.stack(list(B.values()))
        Vm = np.stack(list(V.values()))
        prec = 1 / Vm
        mu = (prec * Bm).sum(0) / prec.sum(0)
        tau2 = np.maximum(0.0, Bm.var(0, ddof=1) - Vm.mean(0)) if len(B) > 1 else np.zeros(Bm.shape[1])
        bs, vs = B[ctx.b], V[ctx.b]
        self.beta = (tau2 * bs + vs * mu) / (tau2 + vs)
        self.b0 = b0s[ctx.b]
        self.shrink = (vs / (tau2 + vs)).tolist()
        ev = [self.evidence(e, True) for e in fit_eps]
        off = FT.prior_logits(ctx, fit_eps, fit_eps, for_fit=True)
        self.a, self.c0 = FT.platt(ev, [int(e["label"]) for e in fit_eps], off)
        return self

    def evidence(self, ep, is_fit=False):
        return self.pipe.rows(ep, is_fit=is_fit) @ self.beta + self.b0

    def score(self, ctx, eps):
        pr = FT.prior_logits(ctx, self.fit_eps, eps)
        return [(FT.sigmoid(p + self.a * ev + self.c0), ev) for p, ev in ((p, self.evidence(e)) for e, p in zip(eps, pr))]


# ------------------------------------------------------------------------------------ D6: cross-setting GBT
class CrossGBT(Variant):
    """D6: boosted trees (HistGradientBoosting, 200 iterations, lr 0.05, 15 leaves, >= 200 rows per leaf, L2 1,
    monotone + on chunk-error integrals) on the setting-standardised integrated two features of the fit parts of all
    settings that have the unit (each setting the same total weight, task-balanced inside). finetune: plus a
    per-setting residual of `ft_trees` Newton trees (lr 0.05, 8 leaves, >= 100 rows, leaf L2 10) on the target's fit
    part, starting from the cross-setting logit. Pooled score: Platt with the prior on the target's fit part."""
    defaults = dict(max_rows=25000, finetune=False, ft_trees=20)

    def fit(self, ctx, fit_eps):
        from sklearn.ensemble import HistGradientBoostingClassifier
        c = self.cfg
        D = ctx.D
        rng = np.random.default_rng(11000 + ctx.k)
        self.fit_eps = fit_eps
        Xs, ys, ws = [], [], []
        for b2 in D.SETTINGS:
            if ctx.fold not in D.folds(b2, ctx.protocol):
                continue
            if b2 == ctx.b:
                eps2, ctx2 = fit_eps, ctx
            else:
                sp2 = D.screening_split(b2, ctx.fold)
                eps2, ctx2 = D.episodes(b2, sp2["fit"]), Ctx(b2, ctx.fold, sp2, D)
            pipe = FeaturePipe(which="two", ops=FT.OPS, std="both").fit(ctx2, eps2)
            if b2 == ctx.b:
                self.pipe = pipe
            X, ei, ti, corr, _ = episode_rows(pipe, eps2, c["max_rows"], rng, is_fit=True)
            w_ep = episode_weights(eps2, "balanced")
            L = np.array([e["length"] for e in eps2], float)
            w = (w_ep / L)[ei] * corr
            Xs.append(X)
            ys.append(np.array([int(e["label"]) for e in eps2], float)[ei])
            ws.append(w / w.sum())
        X, y, w = np.vstack(Xs), np.concatenate(ys), np.concatenate(ws)
        k = w > 0
        names = self.pipe.names()
        mono = [1 if any(n == f"{o}1" or n == f"z_{o}1" for o in ("cum", "mean", "max")) else 0 for n in names]
        self.gbt = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15,
                                                  min_samples_leaf=200, l2_regularization=1.0, monotonic_cst=mono,
                                                  early_stopping=False, random_state=ctx.k)
        self.gbt.fit(X[k], y[k], sample_weight=w[k] / w[k].mean())
        self.ft = None
        if c["finetune"]:
            Xt, ei, ti, corr, _ = episode_rows(self.pipe, fit_eps, c["max_rows"], rng, is_fit=True)
            w_ep = episode_weights(fit_eps, "balanced")
            L = np.array([e["length"] for e in fit_eps], float)
            wt = (w_ep / L)[ei] * corr
            yt = np.array([int(e["label"]) for e in fit_eps], float)[ei]
            kk = wt > 0
            self.ft = OffsetBooster(0.05, 8, 100, 10.0, seed=ctx.k)
            self.ft.fit(Xt[kk], yt[kk], wt[kk], self.gbt.decision_function(Xt[kk]), c["ft_trees"])
        ev = [self.evidence(e, True) for e in fit_eps]
        off = FT.prior_logits(ctx, fit_eps, fit_eps, for_fit=True)
        self.a, self.c0 = FT.platt(ev, [int(e["label"]) for e in fit_eps], off)
        return self

    def evidence(self, ep, is_fit=False):
        R = self.pipe.rows(ep, is_fit=is_fit)
        f = self.gbt.decision_function(R)
        return f + (self.ft.predict(R) if self.ft is not None else 0.0)

    def score(self, ctx, eps):
        pr = FT.prior_logits(ctx, self.fit_eps, eps)
        return [(FT.sigmoid(p + self.a * ev + self.c0), ev) for p, ev in ((p, self.evidence(e)) for e, p in zip(eps, pr))]


# ------------------------------------------------------------------------------- D9-lite: progress templates
TEMPLATE_COLS = {  # released per-call columns (results/runlevel/feature_definitions.json)
    "pi0_libero": {"eef_z": 5, "eef_z_vel": 6, "eef_speed_3d": 7, "gripper_qpos_mean": 8},
    "openvla_libero": {"eef_z": 5},
    "groot_robocasa": {"eef_z": 3, "gripper_qpos_mean": 6, "eef_z_vel": 7, "eef_speed_3d": 8},
    "pi05_robocasa": {"eef_z": 3, "gripper_qpos_mean": 6, "eef_z_vel": 7, "eef_speed_3d": 8},
    "pi05_robocasa_multistage": {"eef_z": 3, "gripper_qpos_mean": 6, "eef_z_vel": 7, "eef_speed_3d": 8},
}


class TemplatePipe(FeaturePipe):
    """d1_gbt_all_tstd inputs + progress-template deviations: per task and call index, mean / sd of gripper opening,
    end-effector height, vertical velocity and speed (where released) of the fit successes (shrunk to pooled,
    pooled only on the unseen protocol; fit episodes against the other half = cross-fitted); features |z_t|,
    running mean |z| and running max |z| per column."""

    def fit(self, ctx, fit_eps):
        self.tcols = list(TEMPLATE_COLS[ctx.b].values())
        self.ctx = ctx
        T = max(ctx.step_limit, max(e["length"] for e in fit_eps)) + 1
        succ = [e for e in fit_eps if int(e["label"]) == 0]
        po = ctx.protocol == "unseen"
        raw = lambda e: np.asarray(e["rawall"], np.float64)[:, self.tcols]  # noqa: E731
        lab = lambda e: "_p" if po else e["task_id"]  # noqa: E731
        self.tref = FT.TimeRef([raw(e) for e in succ], [lab(e) for e in succ], 5.0, T)
        hh = {e["audit_id"]: hash_half(e["audit_id"]) for e in fit_eps}
        self.thalf = {}
        for h in (0, 1):
            oth = [e for e in succ if hh[e["audit_id"]] != h] or succ
            self.thalf[h] = FT.TimeRef([raw(e) for e in oth], [lab(e) for e in oth], 5.0, T)
        self._th, self._raw, self._lab = hh, raw, lab
        return super().fit(ctx, fit_eps)

    def _assemble(self, ep, Z, is_fit):
        base = super()._assemble(ep, Z, is_fit)
        ref = self.thalf[self._th[ep["audit_id"]]] if (is_fit and ep["audit_id"] in self._th) else self.tref
        z = np.abs(np.clip(ref.z(self._raw(ep), self._lab(ep)), -50, 50))
        t = np.arange(1, len(z) + 1, dtype=np.float64)[:, None]
        return np.hstack([base, z, np.cumsum(z, 0) / t, np.maximum.accumulate(z, 0)])

    def names(self):
        n = super().names()
        k = len(self.tcols)
        return n + [f"tz{j}" for j in range(k)] + [f"tmean{j}" for j in range(k)] + [f"tmax{j}" for j in range(k)]


class TemplateGBT(EvidenceModel):
    """D9-lite: d1_gbt_all_tstd with progress-template deviation features added."""

    def _pipe(self):
        c = self.cfg
        return TemplatePipe(which=c["which"], ops=c["ops"], std=c["std"], k=c["k"], time_feats=c["time_feats"])
