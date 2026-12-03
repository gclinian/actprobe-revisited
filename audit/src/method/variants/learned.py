"""[exp-M0] Learned evidence models (D1 family, D3 hazard, learned D7) on integrated statistics, composed with the
task prior for the pooled score."""
import math

import numpy as np

from .. import features as FT
from .base import (FeaturePipe, Variant, episode_rows, episode_weights, logreg, rank_pairs, strat_folds)


class EvidenceModel(Variant):
    """Evidence e_t = learner(integrated features up to t); pooled score = sigmoid(prior logit + a e_t + c) with (a, c)
    Platt-fitted on K-fold cross-fitted evidence of the fit part ('platt'), or sigmoid(prior + e_t) for a model
    trained with the prior as a fixed offset ('res')."""
    defaults = dict(which="two", ops=FT.OPS, std="none", k=5.0, time_feats=True, learner="lr", loss="pooled",
                    l2=1.0, max_rows=60000, n_pairs=60000, compose="platt", K=3, mono=True,
                    gbt=dict(max_iter=150, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=200,
                             l2_regularization=1.0))

    # ----------------------------------------------------------------- learner on a subset of fit episodes
    def _train(self, ctx, eps, offsets=None):
        c = self.cfg
        rng = np.random.default_rng(1000 + ctx.k)
        if c["loss"] == "rank":
            mats = [self.pipe.rows(e, is_fit=True) for e in eps]
            D = rank_pairs(eps, mats, c["n_pairs"], rng)
            if D is None:
                return ("const",)
            X = np.vstack([D, -D])
            y = np.concatenate([np.ones(len(D)), np.zeros(len(D))])
            if c["learner"] != "lr":
                raise ValueError("rank loss only with the linear learner")
            b, _ = logreg(X, y, np.ones(len(y)), l2=c["l2"], intercept=False, n_eff=len(eps))
            return ("lr", b, 0.0)
        X, ei, ti, corr, mats = episode_rows(self.pipe, eps, c["max_rows"], rng, is_fit=True)
        w_ep = episode_weights(eps, "balanced" if c["loss"] == "balanced" else ("steps" if c["loss"] == "steps" else "pooled"))
        L = np.array([e["length"] for e in eps], float)
        if c["loss"] == "steps":
            w = corr
        else:
            w = (w_ep / L)[ei] * corr
        y = np.array([int(e["label"]) for e in eps], float)[ei]
        keep = w > 0
        X, y, w, ei = X[keep], y[keep], w[keep], ei[keep]
        if c["learner"] == "lr":
            off = None if offsets is None else offsets[ei]
            b, b0 = logreg(X, y, w, off=off, l2=c["l2"], n_eff=len(eps))
            return ("lr", b, b0)
        if c["learner"] == "gbt":
            from sklearn.ensemble import HistGradientBoostingClassifier
            mono = None
            if c["mono"]:
                names = self.pipe.names()
                tcej = 1 if self.pipe.which == "two" else ctx.tce_all
                mono = [1 if (any(n == f"{o}{tcej}" or n == f"z_{o}{tcej}" for o in ("cum", "mean", "max"))) else 0
                        for n in names]
            m = HistGradientBoostingClassifier(random_state=ctx.k, monotonic_cst=mono, early_stopping=False,
                                               **c["gbt"])
            m.fit(X, y, sample_weight=w / w.mean())
            return ("gbt", m)
        raise KeyError(c["learner"])

    def _evid(self, model, ep, is_fit=False):
        R = self.pipe.rows(ep, is_fit=is_fit)
        if model[0] == "const":
            return np.zeros(len(R))
        if model[0] == "lr":
            return R @ model[1] + model[2]
        return model[1].decision_function(R)

    # ------------------------------------------------------------------------------------------ fit / score
    def _pipe(self):
        c = self.cfg
        return FeaturePipe(which=c["which"], ops=c["ops"], std=c["std"], k=c["k"], time_feats=c["time_feats"])

    def fit(self, ctx, fit_eps):
        c = self.cfg
        self.fit_eps = fit_eps
        self.pipe = self._pipe().fit(ctx, fit_eps)
        if c["compose"] == "res":
            off = FT.prior_logits(ctx, fit_eps, fit_eps, for_fit=True)
            self.model = self._train(ctx, fit_eps, offsets=off)
            self.a, self.c0 = 1.0, 0.0
            return self
        self.model = self._train(ctx, fit_eps)
        if c["compose"] == "platt":
            folds = strat_folds(fit_eps, c["K"], 77 + ctx.k)
            ev = [None] * len(fit_eps)
            for kk in range(c["K"]):
                tr = [e for e, f in zip(fit_eps, folds) if f != kk]
                m = self._train(ctx, tr)
                for j in np.nonzero(folds == kk)[0]:
                    ev[j] = self._evid(m, fit_eps[j], is_fit=True)
            off = FT.prior_logits(ctx, fit_eps, fit_eps, for_fit=True)
            self.a, self.c0 = FT.platt(ev, [int(e["label"]) for e in fit_eps], off)
        else:
            self.a, self.c0 = 1.0, 0.0
        return self

    def score(self, ctx, eps):
        pr = FT.prior_logits(ctx, self.fit_eps, eps)
        out = []
        for e, p in zip(eps, pr):
            ev = self._evid(self.model, e)
            if self.cfg["compose"] == "none":
                out.append((ev, ev))
            else:
                out.append((FT.sigmoid(p + self.a * ev + self.c0), ev))
        return out


class HazardModel(EvidenceModel):
    """D3: discrete-time hazard of SUCCESS with time-varying covariates: logistic h(t | x_t) on at-risk rows (every
    fit episode contributes its rows t < L; event = 1 at the last row of a success, failures are censored at their
    end). Evidence: 'cumhaz' = cumulative success hazard H_t = sum_{s<=t} -log(1 - h_s) of a still-running episode
    (a still-running episode that 'should have succeeded by now' scores high), or 'remfail' = log-odds of no success
    until the step limit with the covariates frozen at t: sum_{s=t+1}^{T} log(1 - h(s | x_t))."""
    defaults = dict(EvidenceModel.defaults, evidence="cumhaz", time_basis=True)

    def _train(self, ctx, eps, offsets=None):
        c = self.cfg
        rng = np.random.default_rng(2000 + ctx.k)
        X, ei, ti, corr, mats = episode_rows(self.pipe, eps, c["max_rows"], rng, is_fit=True)
        L = np.array([e["length"] for e in eps])
        lab = np.array([int(e["label"]) for e in eps])
        ev = ((ti == L[ei] - 1) & (lab[ei] == 0)).astype(float)
        # keep every event row (they may have been subsampled away): add them back
        miss = [j for j in range(len(eps)) if lab[j] == 0 and not np.any((ei == j) & (ti == L[j] - 1))]
        if miss:
            X = np.vstack([X] + [mats[j][L[j] - 1][None] for j in miss])
            ei = np.concatenate([ei, miss])
            ti = np.concatenate([ti, [L[j] - 1 for j in miss]])
            corr = np.concatenate([corr, np.ones(len(miss))])
            ev = np.concatenate([ev, np.ones(len(miss))])
        Xb = self._basis(X, ti)
        w = np.where(ev == 1, 1.0, corr)
        b, b0 = logreg(Xb, ev, w, l2=c["l2"], n_eff=len(eps))
        return ("lr", b, b0)

    def _basis(self, X, ti):
        if not self.cfg["time_basis"]:
            return X
        u = (ti + 1) / self.ctx_limit
        return np.hstack([X, np.stack([u, u ** 2, np.sqrt(u)], 1)])

    def fit(self, ctx, fit_eps):
        self.ctx_limit = float(ctx.step_limit)
        return super().fit(ctx, fit_eps)

    def _evid(self, model, ep, is_fit=False):
        R = self.pipe.rows(ep, is_fit=is_fit)
        b, b0 = model[1], model[2]
        L = len(R)
        if self.cfg["evidence"] in ("cumhaz", "negcumhaz"):
            z = self._basis(R, np.arange(L)) @ b + b0
            H = np.cumsum(np.logaddexp(0, z))          # -log(1 - sigmoid(z)) = softplus(z)
            return H if self.cfg["evidence"] == "cumhaz" else -H
        # remfail: covariates frozen at t, time basis over s = t+1 .. T
        T = int(self.ctx_limit)
        p = R.shape[1]
        lin = R @ b[:p] + b0
        out = np.empty(L)
        if self.cfg["time_basis"]:
            s = np.arange(1, T + 1) / self.ctx_limit
            tb = np.stack([s, s ** 2, np.sqrt(s)], 1) @ b[p:]
        else:
            tb = np.zeros(T)
        for t in range(L):
            fut = tb[t + 1:] if t + 1 < T else tb[-1:]
            out[t] = -np.sum(np.logaddexp(0, lin[t] + fut))   # sum log(1 - h) ; higher = more likely to fail
        return out


class GRUModel(Variant):
    """D1 comparison: a small GRU on the same per-call inputs as the pipe (integrated + standardised features),
    trained with the prior as a fixed offset (residual, per-step BCE, task-balanced episode weights); epoch chosen
    on an inner 20 % hold-out of the fit part by the same-task at-risk AUROC at q = 0.25; score = sigmoid(prior + f)."""
    defaults = dict(which="two", ops=FT.OPS, std="both", k=5.0, time_feats=True, hidden=16, epochs=30,
                    lr=3e-3, wd=1e-4, batch=64, every=3)

    def fit(self, ctx, fit_eps):
        import torch
        torch.set_num_threads(1)
        torch.manual_seed(ctx.k)
        c = self.cfg
        self.fit_eps = fit_eps
        self.pipe = FeaturePipe(which=c["which"], ops=c["ops"], std=c["std"], k=c["k"],
                                time_feats=c["time_feats"]).fit(ctx, fit_eps)
        folds = strat_folds(fit_eps, 5, 99 + ctx.k)
        tr = [e for e, f in zip(fit_eps, folds) if f != 0]
        va = [e for e, f in zip(fit_eps, folds) if f == 0]
        off_all = FT.prior_logits(ctx, fit_eps, fit_eps, for_fit=True)
        offm = {e["audit_id"]: o for e, o in zip(fit_eps, off_all)}
        w = episode_weights(tr, "balanced")
        p = len(self.pipe.names())

        class Net(torch.nn.Module):
            def __init__(s):
                super().__init__()
                s.gru = torch.nn.GRU(p, c["hidden"], batch_first=True)
                s.head = torch.nn.Linear(c["hidden"], 1)

            def forward(s, x):
                h, _ = s.gru(x)
                return s.head(h)[..., 0]
        self.net = Net()
        opt = torch.optim.AdamW(self.net.parameters(), lr=c["lr"], weight_decay=c["wd"])

        def batchify(eps):
            T = max(e["length"] for e in eps)
            X = np.zeros((len(eps), T, p), np.float32)
            M = np.zeros((len(eps), T), np.float32)
            for j, e in enumerate(eps):
                R = self.pipe.rows(e, is_fit=True)
                X[j, :len(R)] = R
                M[j, :len(R)] = 1
            return torch.from_numpy(X), torch.from_numpy(M)
        rng = np.random.default_rng(ctx.k)
        Xtr, Mtr = batchify(tr)
        ytr = torch.tensor([float(e["label"]) for e in tr])
        otr = torch.tensor([offm[e["audit_id"]] for e in tr], dtype=torch.float32)
        wtr = torch.tensor(w, dtype=torch.float32)
        Ltr = Mtr.sum(1)
        best, best_state = -2.0, None   # [exp-M0 v2 edge case] -2 < the -1 sentinel of an undefined AUROC
        import copy
        from .. import metrics as MM
        for ep_ in range(1, c["epochs"] + 1):
            self.net.train()
            perm = rng.permutation(len(tr))
            for s in range(0, len(tr), c["batch"]):
                idx = torch.from_numpy(perm[s:s + c["batch"]])
                f = self.net(Xtr[idx]) + otr[idx][:, None]
                bce = torch.nn.functional.binary_cross_entropy_with_logits(
                    f, ytr[idx][:, None].expand_as(f), reduction="none")
                loss = ((bce * Mtr[idx]).sum(1) / Ltr[idx] * wtr[idx]).sum() / len(idx)
                opt.zero_grad()
                loss.backward()
                torch.nn.utils.clip_grad_norm_(self.net.parameters(), 1.0)
                opt.step()
            if ep_ % c["every"] == 0 or ep_ == c["epochs"]:
                ev = self._evid_many(va, is_fit=True)
                r = MM.auroc_units([(ev, va)], ctx.b, qs_run=(0.25,))["run_q025"]
                r = -1.0 if not np.isfinite(r) else r
                if r > best + 1e-4:
                    best, best_state, self.best_epoch = r, copy.deepcopy(self.net.state_dict()), ep_
        self.net.load_state_dict(best_state)
        self.inner_val = best
        return self

    def _evid_many(self, eps, is_fit=False):
        import torch
        self.net.eval()
        out = []
        with torch.no_grad():
            for e in eps:
                R = torch.from_numpy(self.pipe.rows(e, is_fit=is_fit).astype(np.float32))[None]
                out.append(self.net(R)[0].numpy().astype(np.float64))
        return out

    def score(self, ctx, eps):
        pr = FT.prior_logits(ctx, self.fit_eps, eps)
        ev = self._evid_many(eps)
        return [(FT.sigmoid(p + f), f) for p, f in zip(pr, ev)]


class SelfRefPipe(FeaturePipe):
    """D7 inputs: each episode's transformed per-call features standardised by its own first kk calls (sd floored by
    the median first-kk sd of the fit successes), zero for t <= kk, then integrated like the other pipes."""

    def __init__(self, kk=3, **kw):
        super().__init__(**kw)
        self.kk = kk

    def fit(self, ctx, fit_eps):
        tr = FT.InputTransform(fit_eps, self.which, self.transform)
        sds = [tr(e)[:self.kk].std(0) for e in fit_eps if int(e["label"]) == 0 and e["length"] >= self.kk]
        self.floor = np.maximum(np.median(np.array(sds), 0), 1e-3)
        return super().fit(ctx, fit_eps)

    def _integ(self, ep):
        U = self.tr(ep)
        m = U[:self.kk].mean(0)
        sd = np.maximum(U[:self.kk].std(0), self.floor)
        Z = (U - m) / sd
        Z[:self.kk] = 0.0
        return FT.integrate(Z, self.ops)


class SelfRefEvidence(EvidenceModel):
    """D7 learned: EvidenceModel on self-referenced integrated features."""
    defaults = dict(EvidenceModel.defaults, kk=3)

    def _pipe(self):
        c = self.cfg
        return SelfRefPipe(kk=c["kk"], which=c["which"], ops=c["ops"], std=c["std"], k=c["k"],
                           time_feats=c["time_feats"])
