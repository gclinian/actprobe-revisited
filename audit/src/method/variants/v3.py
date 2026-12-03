"""[exp-M0] Batch-3 variants (development protocol v3, DR-M4)."""
import numpy as np

from .. import features as FT
from .base import FeaturePipe, logreg, strat_folds
from .v2 import OPS4, GBTOffsetSTAC, OffsetBooster, stac, within_auc


class GBTOffsetExact(GBTOffsetSTAC):
    """gbt_offset_exact: boosted trees whose initial score reproduces STAC-Single EXACTLY: offset
    o_t = log1p(STAC_t / q) + c, q = median of the fit part's STAC values (> 0, else 1), slope fixed at 1 (only the
    intercept c is fitted, task-balanced logistic), no empirical-CDF transform -- a strictly increasing map of the
    cumulative chunk error, so with zero trees every within-task ranking (and every running-max window) equals
    STAC-Single's. Trees, nested early stopping (0 trees allowed), Platt as gbt_offset_stac (max 15,000 rows, max
    120 trees as gbt_offset_stac_b, for the budget)."""
    defaults = dict(GBTOffsetSTAC.defaults, max_rows=15000, max_trees=120)

    def _offset_feats(self, ep):
        return np.log1p(stac(ep) / self.q)

    def fit(self, ctx, fit_eps):
        c = self.cfg
        self.fit_eps, self.ctx = fit_eps, ctx
        rng = np.random.default_rng(5000 + ctx.k)
        self.pipe = FeaturePipe(which="all", ops=OPS4, std="both").fit(ctx, fit_eps)
        allv = np.concatenate([stac(e) for e in fit_eps])
        q = float(np.median(allv))
        self.q = q if q > 0 else 1.0
        X, z, y, w = self._rows(fit_eps, rng)
        keep = w > 0
        X, z, y, w = X[keep], z[keep], y[keep], w[keep]
        _, c0 = logreg(np.zeros((len(z), 1)), y, w, off=z, l2=1.0, n_eff=len(fit_eps))   # intercept only, slope 1
        self.a, self.c_off = 1.0, float(c0)
        folds = strat_folds(fit_eps, 3, 6000 + ctx.k)
        tr = [e for e, f in zip(fit_eps, folds) if f != 0]
        ho = [e for e, f in zip(fit_eps, folds) if f == 0]
        Xt, zt, yt, wt = self._rows(tr, rng)
        kt = wt > 0
        Xh = [self.pipe.rows(e, is_fit=True) for e in ho]
        oh = [self._offset_feats(e) + self.c_off for e in ho]
        bst = OffsetBooster(c["lr"], c["leaves"], c["min_leaf"], c["lam"], seed=ctx.k)
        cache = dict(n=0, pred=[np.zeros(len(x)) for x in Xh])

        def mon(bb):
            for t, vals in bb.trees[cache["n"]:]:
                for j, x in enumerate(Xh):
                    cache["pred"][j] += bb.lr * vals[t.apply(x)]
            cache["n"] = len(bb.trees)
            U, P = within_auc(ho, [o + p_ for o, p_ in zip(oh, cache["pred"])], ctx.T_g)
            return U / P if P else 0.0
        hist = bst.fit(Xt[kt], yt[kt], wt[kt], zt[kt] + self.c_off, c["max_trees"], monitor=mon)
        best_n, best_v = 0, hist[0][1]
        for n, v in hist:
            if v > best_v + 1e-4:
                best_n, best_v = n, v
        self.n_trees, self.es_hist = best_n, hist
        self.bst = OffsetBooster(c["lr"], c["leaves"], c["min_leaf"], c["lam"], seed=ctx.k)
        if best_n:
            self.bst.fit(X, y, w, z + self.c_off, best_n)
        ev = [self.evidence(e, True) for e in fit_eps]
        off = FT.prior_logits(ctx, fit_eps, fit_eps, for_fit=True)
        self.pa, self.pc = FT.platt(ev, [int(e["label"]) for e in fit_eps], off)
        return self


# ------------------------------------------------------------------------------ batch 4: stack ablations (Part B)
import contextlib  # noqa: E402

from scipy.optimize import minimize  # noqa: E402

from .v2 import StackShrunk  # noqa: E402


@contextlib.contextmanager
def _prior_override(kind):
    """Replace features.prior_logits for the duration of a fit / score call (single-threaded worker)."""
    orig = FT.prior_logits

    def none_(ctx, fit_eps, target_eps, for_fit=False):
        return np.zeros(len(target_eps))

    def raw_(ctx, fit_eps, target_eps, for_fit=False):
        cnt = {}
        for e in fit_eps:
            n, f = cnt.get(e["task_id"], (0, 0))
            cnt[e["task_id"]] = (n + 1, f + int(e["label"]))
        glob = float(np.mean([int(e["label"]) for e in fit_eps]))
        out = []
        for e in target_eps:
            p = cnt[e["task_id"]][1] / cnt[e["task_id"]][0] if e["task_id"] in cnt else glob
            out.append(FT._logit(p, eps=1e-3))
        return np.array(out)

    def kernel_(ctx, fit_eps, target_eps, for_fit=False):
        if ctx.protocol == "unseen":
            return orig(ctx, fit_eps, target_eps, for_fit=for_fit)
        kp, g = FT.kernel_prior([e["emb_key"] for e in target_eps], fit_eps, ctx.emb)
        return np.array([kp[e["emb_key"]] for e in target_eps])
    rep = {"shrunk": orig, "none": none_, "raw": raw_, "kernel": kernel_}[kind]
    FT.prior_logits = rep
    try:
        yield
    finally:
        FT.prior_logits = orig


class StackShrunkAbl(StackShrunk):
    """Ablation copy of stack_shrunk (defaults reproduce it exactly): members, lams, weight_loss ('rank' = same-task
    at-risk ranking loss as stack_shrunk; 'pooled' = task-blind per-step logistic loss, every episode weight 1, with
    intercept, non-negative, ridge towards w0), prior ('shrunk' = as stack_shrunk; 'none'; 'raw' = per-task fit
    failure rate without shrinkage; 'kernel' = kernel prior in instruction space also on seen tasks). With members
    that do not start with STAC-Single the shrinkage target w0 is the first member alone."""
    defaults = dict(StackShrunk.defaults, weight_loss="rank", prior="shrunk")

    def _fitw(self, eps, mats, lam, rng, groups=None):
        if self.cfg["weight_loss"] == "rank":
            return super()._fitw(eps, mats, lam, rng, groups=groups)
        X = np.concatenate(mats)
        y = np.concatenate([np.full(len(m), float(e["label"])) for e, m in zip(eps, mats)])
        w = np.concatenate([np.full(len(m), 1.0 / len(m)) for m in mats])
        w = w / w.sum()
        p = X.shape[1]
        n_eff = len(eps)
        w0 = self.w0

        def obj(th):
            b, c = th[:p], th[p]
            z = X @ b + c
            l_ = np.logaddexp(0, z) - y * z
            s = 1 / (1 + np.exp(-z)) - y
            pen = 0.5 * lam / n_eff * np.sum((b - w0) ** 2)
            return float((w * l_).sum() + pen), np.r_[X.T @ (w * s) + lam / n_eff * (b - w0), (w * s).sum()]
        r = minimize(obj, np.r_[w0, 0.0], jac=True, method="L-BFGS-B", bounds=[(0, None)] * p + [(None, None)])
        return r.x[:p]

    def fit(self, ctx, fit_eps):
        with _prior_override(self.cfg["prior"]):
            return super().fit(ctx, fit_eps)

    def score(self, ctx, eps):
        with _prior_override(self.cfg["prior"]):
            return super().score(ctx, eps)
