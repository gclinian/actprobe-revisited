"""[exp-M0] D6 (one evidence model across the five settings) and D13 (non-negative stacking)."""
import numpy as np

from .. import features as FT
from .base import Ctx, FeaturePipe, Variant, episode_rows, episode_weights, logreg, rank_pairs, strat_folds


class CrossSetting(Variant):
    """D6: one linear evidence model fitted on the fit parts of ALL five settings for the same fold name (settings
    that lack the fold are skipped), inputs = the two paper features (the only ones defined everywhere), each setting
    standardised by its own pipe (asinh scale, per-task time-indexed standardisation against its own fit successes,
    global z-scoring over its own fit rows); loss 'balanced' (every setting the same total weight, task-balanced
    inside) or 'rank' (task-stratified at-risk pairs inside each setting, settings equal weight). Pooled score of the
    target setting: Platt on its own fit evidence (in-sample: the model has seen that part)."""
    defaults = dict(ops=FT.OPS, std="both", k=5.0, time_feats=True, loss="balanced", l2=1.0, max_rows=30000,
                    n_pairs=30000)

    def fit(self, ctx, fit_eps):
        c = self.cfg
        D = ctx.D
        rng = np.random.default_rng(3000 + ctx.k)
        self.fit_eps = fit_eps
        Xs, ys, ws = [], [], []
        self.used = []
        for b2 in D.SETTINGS:
            if ctx.fold not in D.folds(b2, ctx.protocol):
                continue
            if b2 == ctx.b:
                eps2, ctx2 = fit_eps, ctx
            else:
                sp2 = D.screening_split(b2, ctx.fold)
                eps2 = D.episodes(b2, sp2["fit"])
                ctx2 = Ctx(b2, ctx.fold, sp2, D)
            pipe = FeaturePipe(which="two", ops=c["ops"], std=c["std"], k=c["k"], time_feats=c["time_feats"]).fit(ctx2, eps2)
            if b2 == ctx.b:
                self.pipe = pipe
            if c["loss"] == "rank":
                mats = [pipe.rows(e, is_fit=True) for e in eps2]
                Dd = rank_pairs(eps2, mats, c["n_pairs"], rng)
                if Dd is None:
                    continue
                Xs += [Dd, -Dd]
                ys += [np.ones(len(Dd)), np.zeros(len(Dd))]
                ws += [np.full(len(Dd), 1.0 / len(Dd))] * 2
            else:
                X, ei, ti, corr, _ = episode_rows(pipe, eps2, c["max_rows"], rng, is_fit=True)
                w_ep = episode_weights(eps2, "balanced")
                L = np.array([e["length"] for e in eps2], float)
                w = (w_ep / L)[ei] * corr
                w = w / w.sum()
                Xs.append(X)
                ys.append(np.array([int(e["label"]) for e in eps2], float)[ei])
                ws.append(w)
            self.used.append(b2)
        X, y, w = np.vstack(Xs), np.concatenate(ys), np.concatenate(ws)
        keep = w > 0
        n_eff = sum(len(D.screening_split(b2, ctx.fold)["fit"]) for b2 in self.used)
        self.b, self.b0 = logreg(X[keep], y[keep], w[keep], l2=c["l2"], intercept=(c["loss"] != "rank"), n_eff=n_eff)
        ev = [self.evidence(e, is_fit=True) for e in fit_eps]
        off = FT.prior_logits(ctx, fit_eps, fit_eps, for_fit=True)
        self.a, self.c0 = FT.platt(ev, [int(e["label"]) for e in fit_eps], off)
        return self

    def evidence(self, ep, is_fit=False):
        return self.pipe.rows(ep, is_fit=is_fit) @ self.b + self.b0

    def score(self, ctx, eps):
        pr = FT.prior_logits(ctx, self.fit_eps, eps)
        out = []
        for e, p in zip(eps, pr):
            ev = self.evidence(e)
            out.append((FT.sigmoid(p + self.a * ev + self.c0), ev))
        return out


class Stack(Variant):
    """D13: non-negative linear stacking of member evidence scores. Member evidence on the fit part is cross-fitted
    (K inner folds, every member refitted on the other folds); members are z-scored over the cross-fitted fit rows;
    weights w >= 0 by the task-stratified at-risk ranking loss on those cross-fitted scores; members refitted on the
    whole fit part score the targets. Pooled score: Platt (with the prior) on the cross-fitted stacked fit evidence."""
    defaults = dict(members=("ref_stac", "d7_self_tce"), K=3, n_pairs=40000, l2=1.0)

    def _members(self):
        """Members as registered; a member composed by Platt is run with compose='none' here (only its evidence is
        used, and the evidence does not depend on the Platt step), which saves its inner cross-fitting."""
        from . import make
        out = []
        for m in self.cfg["members"]:
            v = make(m)
            if v.cfg.get("compose") == "platt":
                v.cfg["compose"] = "none"
            out.append(v)
        return out

    def fit(self, ctx, fit_eps):
        c = self.cfg
        self.fit_eps = fit_eps
        folds = strat_folds(fit_eps, c["K"], 555 + ctx.k)
        cross = [[None] * len(fit_eps) for _ in c["members"]]
        for kk in range(c["K"]):
            tr = [e for e, f in zip(fit_eps, folds) if f != kk]
            ho_idx = np.nonzero(folds == kk)[0]
            ho = [{k: v for k, v in fit_eps[j].items() if k != "label"} for j in ho_idx]
            for m_i, m in enumerate(self._members()):
                m.fit(ctx, tr)
                for j, (s, ev) in zip(ho_idx, m.score(ctx, ho)):
                    cross[m_i][j] = ev
        R = [np.concatenate(cr) for cr in cross]
        self.mu = np.array([r.mean() for r in R])
        self.sd = np.array([r.std() + 1e-9 for r in R])
        mats = [np.stack([(cross[m][j] - self.mu[m]) / self.sd[m] for m in range(len(R))], 1)
                for j in range(len(fit_eps))]
        rng = np.random.default_rng(4000 + ctx.k)
        Dd = rank_pairs(fit_eps, mats, c["n_pairs"], rng)
        X = np.vstack([Dd, -Dd])
        y = np.concatenate([np.ones(len(Dd)), np.zeros(len(Dd))])
        self.w, _ = logreg(X, y, np.ones(len(y)), l2=c["l2"], intercept=False, nonneg=True, n_eff=len(fit_eps))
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
        for j, (e, p) in enumerate(zip(eps, pr)):
            Z = np.stack([(outs[m][j][1] - self.mu[m]) / self.sd[m] for m in range(len(outs))], 1)
            ev = Z @ self.w
            res.append((FT.sigmoid(p + self.a * ev + self.c0), ev))
        return res
