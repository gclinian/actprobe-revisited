"""[exp-M0] Training-free / few-parameter statistics: references (STAC-Single, lookup table, kNN prior, STAC
task-norm), D2 sequential statistics (CUSUM, EWMA, Page-Hinkley, betting e-process), D5 one-class functional bands,
D7 self-referenced scores. Pooled score = sigmoid(prior + a e + c), (a, c) Platt-fitted in-sample on the fit part
(the statistics have no outcome-fitted parameters except the success references)."""
import math

import numpy as np

from .. import features as FT
from .base import FeaturePipe, Variant, logreg, episode_rows, episode_weights


def _tce(ctx, ep):
    return np.asarray(ep["raw2"][:, 1], dtype=np.float64)


class Composed(Variant):
    """Base: subclasses implement _setup(ctx, fit_eps) and evidence(ep). compose: 'platt' | 'none'."""
    defaults = dict(compose="platt")

    def fit(self, ctx, fit_eps):
        self.fit_eps = fit_eps
        self.ctx = ctx
        self._setup(ctx, fit_eps)
        if self.cfg["compose"] == "platt":
            ev = [self.evidence(e, is_fit=True) for e in fit_eps]
            off = FT.prior_logits(ctx, fit_eps, fit_eps, for_fit=True)
            self.a, self.c0 = FT.platt(ev, [int(e["label"]) for e in fit_eps], off)
        return self

    def _setup(self, ctx, fit_eps):
        pass

    def score(self, ctx, eps):
        out = []
        if self.cfg["compose"] == "platt":
            pr = FT.prior_logits(ctx, self.fit_eps, eps)
            for e, p in zip(eps, pr):
                ev = self.evidence(e)
                out.append((FT.sigmoid(p + self.a * ev + self.c0), ev))
        else:
            for e in eps:
                ev = self.evidence(e)
                out.append((ev, ev))
        return out


# --------------------------------------------------------------------------------------------- references
class RefSTAC(Composed):
    """STAC-Single as experiment C's stac_cumsum baseline: cumsum of the chunk error (float32 cumsum)."""
    defaults = dict(compose="none")

    def evidence(self, ep, is_fit=False):
        return np.cumsum(ep["raw2"][:, 1].astype(np.float32)).astype(np.float64)


class RefLookup(Variant):
    """Lookup table = experiment C's task_prior: (n_fail + 1) / (n + 2) of the task in the fit part; tasks absent from
    fit get the global fit failure rate (unsmoothed). Constant over the episode."""

    def fit(self, ctx, fit_eps):
        cnt = {}
        for e in fit_eps:
            n, f = cnt.get(e["task_id"], (0, 0))
            cnt[e["task_id"]] = (n + 1, f + int(e["label"]))
        self.prior = {t: (f + 1) / (n + 2) for t, (n, f) in cnt.items()}
        self.glob = float(np.mean([int(e["label"]) for e in fit_eps]))
        return self

    def score(self, ctx, eps):
        out = []
        for e in eps:
            s = np.full(e["length"], self.prior.get(e["task_id"], self.glob), dtype=np.float64)
            out.append((s, s))
        return out


class RefKnnPrior(Variant):
    """Experiment C's lang_knn: softmax(cos / 0.05)-weighted fit failure rate of the fit embedding keys."""

    def fit(self, ctx, fit_eps):
        key_rate = {}
        for e in fit_eps:
            key_rate.setdefault(e["emb_key"], []).append(int(e["label"]))
        self.keys = sorted(key_rate)
        E = np.stack([ctx.emb(k).astype(np.float64) for k in self.keys])
        self.E = E / np.linalg.norm(E, axis=1, keepdims=True)
        self.R = np.array([np.mean(key_rate[k]) for k in self.keys])
        return self

    def score(self, ctx, eps):
        out, cache = [], {}
        for e in eps:
            k = e["emb_key"]
            if k not in cache:
                q = ctx.emb(k).astype(np.float64)
                q /= np.linalg.norm(q)
                s = self.E @ q / 0.05
                w = np.exp(s - s.max())
                cache[k] = float(w @ self.R / w.sum())
            s = np.full(e["length"], cache[k])
            out.append((s, s))
        return out


class RefSTACTaskNorm(Composed):
    """opv_analysis2's stac_cumsum_tasknorm: STAC divided by the median whole-episode max of the task's fit
    successes (>= 5 and > 0, else the pooled median)."""
    defaults = dict(compose="none")

    def _setup(self, ctx, fit_eps):
        mx = {e["audit_id"]: float(np.cumsum(e["raw2"][:, 1].astype(np.float32))[-1]) for e in fit_eps}
        succ = [e for e in fit_eps if int(e["label"]) == 0]
        pooled = float(np.median([mx[e["audit_id"]] for e in succ]))
        self.scale = {}
        for g in {e["task_id"] for e in fit_eps}:
            v = [mx[e["audit_id"]] for e in succ if e["task_id"] == g]
            self.scale[g] = float(np.median(v)) if (len(v) >= 5 and np.median(v) > 0) else pooled
        self.pooled = pooled if pooled > 0 else 1.0

    def evidence(self, ep, is_fit=False):
        s = np.cumsum(ep["raw2"][:, 1].astype(np.float32)).astype(np.float64)
        d = self.scale.get(ep["task_id"], self.pooled)
        return s / (d if d > 0 else 1.0)


# --------------------------------------------------------------------------------------- D2: sequential stats
class _ZRef(Composed):
    """Per-call standardised chunk error z_t = (u_t - mu_g(t)) / sd_g(t), u = asinh(TCE / s), reference from the fit
    successes at the same call index (task shrunk to pooled with pseudo-count k; pooled only if ref='pooled' or on
    the unseen protocol)."""
    defaults = dict(compose="platt", ref="task", k=5.0, cols=("tce",))

    def _cols(self, ctx):
        return [1 if c == "tce" else 0 for c in self.cfg["cols"]]

    def _u(self, ep):
        X = np.asarray(ep["raw2"], dtype=np.float64)[:, self.cidx]
        return np.arcsinh(X / self.s)

    def _setup(self, ctx, fit_eps):
        self.cidx = self._cols(ctx)
        X = np.concatenate([np.asarray(e["raw2"], np.float64)[:, self.cidx] for e in fit_eps])
        s = np.median(np.abs(X), axis=0)
        s[s <= 0] = 1.0
        self.s = s
        succ = [e for e in fit_eps if int(e["label"]) == 0]
        self.pooled = self.cfg["ref"] == "pooled" or ctx.protocol == "unseen"
        T = max(ctx.step_limit, max(e["length"] for e in fit_eps)) + 1
        self.ref = FT.TimeRef([self._u(e) for e in succ], ["_p" if self.pooled else e["task_id"] for e in succ],
                              self.cfg["k"], T)

    def z(self, ep):
        return self.ref.z(self._u(ep), "_p" if self.pooled else ep["task_id"])


class CUSUM(_ZRef):
    """S_t = max(0, S_{t-1} + z_t - kappa) summed over the configured columns (TCE one-sided; ACM two-sided)."""
    defaults = dict(_ZRef.defaults, kappa=0.5)

    def evidence(self, ep, is_fit=False):
        Z = self.z(ep)
        tot = np.zeros(len(Z))
        for j, c in enumerate(self.cfg["cols"]):
            zz = Z[:, j] if c == "tce" else np.abs(Z[:, j])
            S, out = 0.0, np.empty(len(zz))
            for t, v in enumerate(zz):
                S = max(0.0, S + v - self.cfg["kappa"])
                out[t] = S
            tot += out
        return tot


class EWMA(_ZRef):
    defaults = dict(_ZRef.defaults, lam=0.2)

    def evidence(self, ep, is_fit=False):
        z = self.z(ep)[:, 0]
        E, out, lam = 0.0, np.empty(len(z)), self.cfg["lam"]
        for t, v in enumerate(z):
            E = (1 - lam) * E + lam * v
            out[t] = E
        return out


class PageHinkley(_ZRef):
    """m_t = sum_{s<=t} (z_s - delta), PH_t = m_t - min_{s<=t} m_s (upward change of the standardised chunk error)."""
    defaults = dict(_ZRef.defaults, delta=0.25)

    def evidence(self, ep, is_fit=False):
        z = self.z(ep)[:, 0]
        m = np.cumsum(z - self.cfg["delta"])
        return m - np.minimum.accumulate(np.minimum(m, 0.0))


class EProcess(_ZRef):
    """Betting e-process: conformal p-value p_t of u_t among the fit successes' values at the same call index (task's
    own if >= min_ref successes at t, else pooled), log-wealth W_t = sum_s log(1 + lam (1 - 2 p_s)) (a fair bet
    when p is uniform; grows when the chunk error is persistently high)."""
    defaults = dict(_ZRef.defaults, lam=0.5, min_ref=5, compose="platt")

    def _setup(self, ctx, fit_eps):
        super()._setup(ctx, fit_eps)
        succ = [e for e in fit_eps if int(e["label"]) == 0]
        T = max(ctx.step_limit, max(e["length"] for e in fit_eps)) + 1
        self.T = T
        vals = {}
        for e in succ:
            u = self._u(e)[:, 0]
            for t, v in enumerate(u):
                vals.setdefault(("_p", t), []).append(v)
                if not self.pooled:
                    vals.setdefault((e["task_id"], t), []).append(v)
        self.sorted = {k: np.sort(np.array(v)) for k, v in vals.items()}
        self.last_t = max(t for (g, t) in vals if g == "_p")

    def _p(self, g, t, v):
        key = (g, t)
        if g != "_p" and (key not in self.sorted or len(self.sorted[key]) < self.cfg["min_ref"]):
            key = ("_p", min(t, self.last_t))
        if key not in self.sorted:
            key = ("_p", min(t, self.last_t))
        a = self.sorted[key]
        n_ge = len(a) - np.searchsorted(a, v, side="left")
        return (1 + n_ge) / (len(a) + 1)

    def evidence(self, ep, is_fit=False):
        u = self._u(ep)[:, 0]
        g = "_p" if self.pooled else ep["task_id"]
        lam = self.cfg["lam"]
        p = np.array([self._p(g, t, v) for t, v in enumerate(u)])
        return np.cumsum(np.log1p(lam * (1 - 2 * p)))


# -------------------------------------------------------------------------------------- D5: one-class bands
class Bands(Composed):
    """Time-indexed functional band of integrated statistics of the fit successes; deviation in band units
    d_t = max_j |z_j(t)| (agg='max') or sqrt(mean_j z_j(t)^2) (agg='rms'); evidence = d_t. The band of a task is
    its own successes shrunk (pseudo-count k) towards the band of its nearest tasks in instruction-embedding space
    (top m, softmax(cos / tau) weights, own task excluded); an unseen task gets the neighbours' band."""
    defaults = dict(compose="platt", which="two", ops=("mean", "max"), k=5.0, agg="max", m=3, tau=0.05,
                    neighbours=True)

    def _setup(self, ctx, fit_eps):
        c = self.cfg
        self.pipe_tr = FT.InputTransform(fit_eps, c["which"])
        self.T = max(ctx.step_limit, max(e["length"] for e in fit_eps)) + 1
        succ = [e for e in fit_eps if int(e["label"]) == 0]
        mats = {e["audit_id"]: FT.integrate(self.pipe_tr(e), c["ops"]) for e in succ}
        self.tasks = sorted({e["task_id"] for e in succ})
        self.stats = {g: FT.TimeRef._stats([mats[e["audit_id"]] for e in succ if e["task_id"] == g], self.T,
                                           next(iter(mats.values())).shape[1]) for g in self.tasks}
        self.pool = FT.TimeRef._stats(list(mats.values()), self.T, next(iter(mats.values())).shape[1])
        # task embedding = mean of its keys' embeddings (fit episodes)
        keys = {}
        for e in fit_eps:
            keys.setdefault(e["task_id"], set()).add(e["emb_key"])
        self.temb = {}
        for g in self.tasks:
            v = np.mean([ctx.emb(k).astype(np.float64) for k in sorted(keys[g])], 0)
            self.temb[g] = v / np.linalg.norm(v)
        self.cache = {}
        self.ctx = ctx

    def _mix(self, q, exclude):
        cand = [g for g in self.tasks if g != exclude]
        if not cand or not self.cfg["neighbours"]:
            mu, ss, n = self.pool
            return mu, np.where(n[:, None] > 1, ss / np.maximum(n[:, None] - 1, 1), np.nan)
        sims = np.array([self.temb[g] @ q for g in cand])
        top = np.argsort(-sims)[: self.cfg["m"]]
        w = np.exp((sims[top] - sims[top].max()) / self.cfg["tau"])
        w /= w.sum()
        mus, vars_ = [], []
        mu_p, ss_p, n_p = self.pool
        var_p = np.where(n_p[:, None] > 1, ss_p / np.maximum(n_p[:, None] - 1, 1), np.nan)
        for j in top:
            mu_g, ss_g, n_g = self.stats[cand[j]]
            v = np.where(n_g[:, None] > 1, ss_g / np.maximum(n_g[:, None] - 1, 1), var_p)
            mus.append(np.where(n_g[:, None] > 0, mu_g, mu_p))
            vars_.append(np.where(np.isfinite(v), v, var_p))
        mu = sum(wi * m for wi, m in zip(w, mus))
        var = sum(wi * (v + (m - mu) ** 2) for wi, m, v in zip(w, mus, vars_))
        return mu, var

    def _band(self, ep):
        g = ep["task_id"]
        key = g if self.ctx.protocol == "seen" else ("_emb", ep["emb_key"])
        if key in self.cache:
            return self.cache[key]
        if self.ctx.protocol == "seen" and g in self.stats:
            q = self.temb[g]
            mu_n, var_n = self._mix(q, exclude=g)
            mu_g, ss_g, n_g = self.stats[g]
            ng = n_g[:, None]
            mu = (ng * np.where(ng > 0, mu_g, mu_n) + self.cfg["k"] * mu_n) / (ng + self.cfg["k"])
            var = (np.where(ng > 0, ss_g, 0) + self.cfg["k"] * var_n) / (ng + self.cfg["k"])
        else:
            q = self.ctx.emb(ep["emb_key"]).astype(np.float64)
            q /= np.linalg.norm(q)
            mu, var = self._mix(q, exclude=None)
        var = np.where(np.isfinite(var), var, np.nanmean(var, 0))
        sd = np.maximum(np.sqrt(var), 1e-3 + 0.05 * np.sqrt(np.nanmean(var, 0)))
        self.cache[key] = (mu, sd)
        return mu, sd

    def evidence(self, ep, is_fit=False):
        Z = FT.integrate(self.pipe_tr(ep), self.cfg["ops"])
        mu, sd = self._band(ep)
        idx = np.minimum(np.arange(len(Z)), self.T - 1)
        z = (Z - mu[idx]) / sd[idx]
        if self.cfg["agg"] == "max":
            return np.max(np.abs(z), axis=1)
        return np.sqrt(np.mean(z ** 2, axis=1))


# ------------------------------------------------------------------------------------- D7: self-referenced
class SelfRef(Composed):
    """Each episode standardised by its own first k calls: z_t = (u_t - mean(u_1..k)) / max(sd(u_1..k), floor), u =
    asinh(x / s); floor = median over fit successes of their own first-k sd (per column); z = 0 for t <= k.
    evidence: 'cumpos' = cumulative sum of max(z_TCE, 0)."""
    defaults = dict(compose="platt", kk=3, which="two")

    def _setup(self, ctx, fit_eps):
        self.tr = FT.InputTransform(fit_eps, self.cfg["which"])
        kk = self.cfg["kk"]
        sds = [self.tr(e)[:kk].std(0) for e in fit_eps if int(e["label"]) == 0 and e["length"] >= kk]
        self.floor = np.maximum(np.median(np.array(sds), 0), 1e-3)
        self.tcej = 1 if self.cfg["which"] == "two" else ctx.tce_all

    def zself(self, ep):
        U = self.tr(ep)
        kk = self.cfg["kk"]
        m = U[:kk].mean(0)
        sd = np.maximum(U[:kk].std(0), self.floor)
        Z = (U - m) / sd
        Z[:kk] = 0.0
        return Z

    def evidence(self, ep, is_fit=False):
        return np.cumsum(np.maximum(self.zself(ep)[:, self.tcej], 0.0))
