"""[exp-E3] Method variants and reference rows of the own-rollout screening harness.

Interface: v = make(name); v.fit(fit_eps, ctx); v.score(eps, ctx) -> list of per-call scores (higher = more likely
to fail; the panel takes running maxima). fit_eps carry 'label'; the runner strips 'label' from the scored episodes.
ctx gives: protocol, part, hidden(uid) (guarded store), twin_outcomes(uid, m) (PRIVILEGED, replicate_twin only).

Shared pieces:
  exact STAC offset  o_k = log1p(STAC_k / q) + c (q = median STAC of the fit calls, c = intercept of a logistic fit
                     with slope fixed at 1): a strictly increasing map of STAC-Single, so with zero trees every
                     ranking and running-max window equals STAC-Single's.
  OffsetBooster      logistic Newton boosting from the offset; trees = sklearn DecisionTreeRegressor on the Newton
                     target (optional monotonic_cst), leaf values = the tree's (constrained) predictions x lr; rows =
                     policy calls of the fit episodes, label = the episode's outcome, weight 1 / n_calls per call;
                     <= MAX_ROWS rows (random calls); tree count by an inner scene-held-out third of the fit part
                     (same-task at-risk AUROC q = .25, every 10 trees, 0 allowed, gain > 1e-4), then refit on all.
"""
from __future__ import annotations

import math

import numpy as np

from . import featx as FX
from . import metrics as MO

MAX_ROWS = 40000
REGISTRY = {}


def reg(name, direction, kind, desc, privileged=False):
    def deco(cls):
        REGISTRY[name] = dict(cls=cls, direction=direction, kind=kind, desc=desc, privileged=privileged)
        cls.name = name
        return cls
    return deco


def make(name):
    return REGISTRY[name]["cls"]()


# ---------------------------------------------------------------------------------------------- helpers
def _rng_rows(eps, mats, max_rows, seed):
    X = np.concatenate(mats)
    y = np.concatenate([np.full(e["n_calls"], e["label"], float) for e in eps])
    w = np.concatenate([np.full(e["n_calls"], 1.0 / e["n_calls"]) for e in eps])
    idx = np.arange(len(X))
    if len(idx) > max_rows:
        idx = np.sort(np.random.default_rng(seed).choice(len(X), max_rows, replace=False))
    return idx, X[idx], y[idx], w[idx]


def scene_holdout(eps, seed, frac=1 / 3):
    scenes = sorted({e["scene"] for e in eps})
    rng = np.random.default_rng(seed)
    ho = set(rng.choice(scenes, max(1, int(len(scenes) * frac)), replace=False).tolist())
    return [e for e in eps if e["scene"] not in ho], [e for e in eps if e["scene"] in ho]


def within_auc(eps, scores, q=0.25):
    bl, _ = MO.pair_sums([(scores, eps)], q)
    s = MO.stat(bl, "all")
    return s["value"] if s["pairs"] else 50.0


class StacOffset:
    def fit(self, eps):
        allv = np.concatenate([FX.stac(e) for e in eps])
        q = float(np.median(allv))
        self.q = q if q > 0 else 1.0
        z = np.concatenate([np.log1p(FX.stac(e) / self.q) for e in eps])
        y = np.concatenate([np.full(e["n_calls"], e["label"], float) for e in eps])
        w = np.concatenate([np.full(e["n_calls"], 1.0 / e["n_calls"]) for e in eps])
        c = 0.0
        for _ in range(50):                      # Newton on the intercept, slope fixed at 1
            p = 1 / (1 + np.exp(-(z + c)))
            g = (w * (y - p)).sum()
            h = (w * p * (1 - p)).sum() + 1e-9
            c += g / h
            if abs(g / h) < 1e-10:
                break
        self.c = float(c)
        return self

    def __call__(self, e):
        return np.log1p(FX.stac(e) / self.q) + self.c


class OffsetBooster:
    def __init__(self, lr=0.05, leaves=8, min_leaf=200, mono=None, seed=0):
        self.lr, self.leaves, self.min_leaf, self.mono, self.seed = lr, leaves, min_leaf, mono, seed
        self.trees = []

    def fit(self, X, y, w, off, n_trees, monitor=None, every=10):
        from sklearn.tree import DecisionTreeRegressor
        w = w / w.mean()
        F = off.copy()
        hist = [(0, monitor(self))] if monitor else []
        for m in range(n_trees):
            p = 1 / (1 + np.exp(-F))
            g = y - p
            h = np.maximum(p * (1 - p), 1e-6)
            t = DecisionTreeRegressor(max_leaf_nodes=self.leaves, min_samples_leaf=self.min_leaf,
                                      random_state=self.seed + m, monotonic_cst=self.mono)
            t.fit(X, g / h, sample_weight=w * h)
            self.trees.append(t)
            F += self.lr * t.predict(X)
            if monitor and (m + 1) % every == 0:
                hist.append((m + 1, monitor(self)))
        return hist

    def predict(self, X, n=None):
        out = np.zeros(len(X))
        for t in self.trees[: (len(self.trees) if n is None else n)]:
            out += self.lr * t.predict(X)
        return out


class Variant:
    privileged = False
    info = None

    def fit(self, fit_eps, ctx):
        pass

    def score(self, eps, ctx):
        raise NotImplementedError


# ------------------------------------------------------------------------------------------- references
@reg("stac_single", "ref", "reference", "STAC-Single = cumulative temporal chunk error (training-free)")
class StacSingle(Variant):
    def score(self, eps, ctx):
        return [FX.stac(e) for e in eps]


@reg("stac_energy", "ref", "reference", "STAC with the energy distance between the 5 sampled chunks of consecutive calls, cumulative (training-free)")
class StacEnergy(Variant):
    def score(self, eps, ctx):
        return [np.cumsum(e["stac_energy"]) for e in eps]


@reg("lookup", "ref", "reference", "lookup table: task failure rate of the fit part ((f+1)/(n+2); unseen tasks: pooled rate); constant per task")
class Lookup(Variant):
    def fit(self, fit_eps, ctx):
        n, f = {}, {}
        for e in fit_eps:
            n[e["task"]] = n.get(e["task"], 0) + 1
            f[e["task"]] = f.get(e["task"], 0) + e["label"]
        self.rate = {t: (f[t] + 1) / (n[t] + 2) for t in n}
        self.glob = sum(f.values()) / max(sum(n.values()), 1)

    def score(self, eps, ctx):
        return [np.full(e["n_calls"], self.rate.get(e["task"], self.glob)) for e in eps]


@reg("gate_timer", "ref", "reference", "task gate + per-task timer, no detector (decision value only)")
class GateTimer(Variant):
    no_detector = True

    def score(self, eps, ctx):
        return [np.zeros(e["n_calls"]) for e in eps]


# ---------------------------------------------------------------------------------------------- D10
@reg("ev_proprio_count", "D10", "variant", "proprioceptive event detector alone: score = number of failed grasp attempts so far (closed on nothing / slipped before lift); the rule's threshold picks the k-th attempt")
class EvCount(Variant):
    def score(self, eps, ctx):
        j = FX.NAMES["ev"].index("ev_n_fail")
        return [np.asarray(e["ev"][:, j], float) for e in eps]


@reg("ev_proprio_hazard", "D10", "variant", "proprioceptive event detector alone: score = number of failed attempts not followed by a successful grasp (lift) within w calls, w in {0,1,2,3,5,8} chosen on the fit part (same-task AUROC q=.25)")
class EvHazard(Variant):
    W = (0, 1, 2, 3, 5, 8)

    @staticmethod
    def _score(e, w):
        K = e["n_calls"]
        att = e["attempts"]
        fails = [d["t_known"] for d in att if d["outcome"] in ("empty", "slip") and d["t_known"] is not None]
        lifts = [d["t_known"] for d in att if d["outcome"] == "lifted" and d["t_known"] is not None]
        out = np.zeros(K)
        for k in range(K):
            s = 10 * k - 1
            n = 0
            for tf in fails:
                if tf + 10 * w <= s and not any(tf < tl <= tf + 10 * w for tl in lifts):
                    n += 1
            out[k] = n
        return out

    def fit(self, fit_eps, ctx):
        best = None
        for w in self.W:
            v = within_auc(fit_eps, [self._score(e, w) for e in fit_eps])
            if best is None or v > best[0] + 1e-9:
                best = (v, w)
        self.w = best[1]
        self.info = dict(w=self.w)

    def score(self, eps, ctx):
        return [self._score(e, self.w) for e in eps]


class BoostFromStac(Variant):
    groups = ("ev", "time")
    mono_map = None
    offset_cls = StacOffset

    def _X(self, e, ctx):
        return FX.matrix(e, self.groups)

    def _mono(self):
        if not self.mono_map:
            return None
        return [self.mono_map.get(n, 0) for n in FX.names(self.groups)]

    def fit(self, fit_eps, ctx):
        seed = 100 * ctx.part + (0 if ctx.protocol == "seen" else 7)
        self.off = self.offset_cls().fit(fit_eps)
        tr, ho = scene_holdout(fit_eps, seed)
        mats = [self._X(e, ctx) for e in tr]
        idx, X, y, w = _rng_rows(tr, mats, MAX_ROWS, seed)
        offs = np.concatenate([self.off(e) for e in tr])[idx]
        Xh = [self._X(e, ctx) for e in ho]
        oh = [self.off(e) for e in ho]
        cache = dict(n=0, pred=[np.zeros(len(x)) for x in Xh])

        def mon(b):
            for t in b.trees[cache["n"]:]:
                for j, x in enumerate(Xh):
                    cache["pred"][j] += b.lr * t.predict(x)
            cache["n"] = len(b.trees)
            return within_auc(ho, [o + p for o, p in zip(oh, cache["pred"])])
        b = OffsetBooster(mono=self._mono(), seed=seed)
        hist = b.fit(X, y, w, offs, 150, monitor=mon)
        best_n, best_v = 0, hist[0][1]
        for n, v in hist:
            if v > best_v + 1e-4:
                best_n, best_v = n, v
        self.n_trees = best_n
        self.bst = OffsetBooster(mono=self._mono(), seed=seed)
        if best_n:
            mats = [self._X(e, ctx) for e in fit_eps]
            idx, X, y, w = _rng_rows(fit_eps, mats, MAX_ROWS, seed + 1)
            offs = np.concatenate([self.off(e) for e in fit_eps])[idx]
            self.bst.fit(X, y, w, offs, best_n)
        self.info = dict(n_trees=best_n, holdout_auc_0=hist[0][1], holdout_auc_best=best_v)

    def score(self, eps, ctx):
        return [self.off(e) + (self.bst.predict(self._X(e, ctx)) if self.n_trees else 0.0) for e in eps]


@reg("ev_plus_stac", "D10", "variant", "STAC-Single + proprioceptive event features in a monotone boosted model (exact STAC offset at zero trees; counts of failed attempts / slips / lost objects constrained increasing)")
class EvPlusStac(BoostFromStac):
    groups = ("ev", "time")
    mono_map = FX.EV_MONO


@reg("priv_events_upper", "D10", "upper bound", "PRIVILEGED upper bound: ev_plus_stac with the simulator-state event labels (labeller-v3 failed attempts, slips, drops, wrong object / fixture) instead of the proprioceptive ones", privileged=True)
class PrivEvents(BoostFromStac):
    groups = ("priv_ev", "time")
    mono_map = {n: (1 if n in ("pv_n_fa", "pv_n_fa_p", "pv_any_fa", "pv_slip", "pv_drop", "pv_wrong_obj", "pv_wrong_fix",
                               "pv_any_anom") else 0) for n in FX.PRIV_NAMES}
    privileged = True


@reg("rec_predictor", "D10", "variant", "two-stage: before the first proprioceptive failed attempt the score is STAC-Single (exact offset); from that call on a recovery predictor (logistic, trained only on fit episodes with an anomaly, rows = calls at or after it) gives the failure log-odds")
class RecPredictor(Variant):
    EVN = ["ev_n_fail", "ev_since_fail", "ev_n_lifted", "ev_recovered", "ev_holding", "ev_lifted_now", "ev_n_att",
           "ev_n_lost"]

    def _first(self, e):
        j = FX.NAMES["ev"].index("ev_n_fail")
        k = np.flatnonzero(e["ev"][:, j] > 0)
        return int(k[0]) if len(k) else None

    def _rows(self, e):
        k0 = self._first(e)
        if k0 is None:
            return None, None
        ks = np.arange(k0, e["n_calls"])
        st = FX.stac(e)
        ev = e["ev"][:, [FX.NAMES["ev"].index(n) for n in self.EVN]]
        tce = e["tce"]
        mean_since = np.array([tce[k0:k + 1].mean() for k in ks])
        X = np.column_stack([ks - k0, np.log1p(st[ks]) - np.log1p(st[k0]), np.log1p(st[ks]), mean_since, ev[ks],
                             e["eef_speed"][ks], e["eef_dz"][ks], e["width"][ks], ks / e["limit_calls"]])
        return ks, X

    def fit(self, fit_eps, ctx):
        from sklearn.linear_model import LogisticRegression
        from sklearn.preprocessing import StandardScaler
        self.off = StacOffset().fit(fit_eps)
        Xs, ys, ws = [], [], []
        n_an = 0
        for e in fit_eps:
            ks, X = self._rows(e)
            if ks is None:
                continue
            n_an += 1
            Xs.append(X)
            ys.append(np.full(len(ks), e["label"]))
            ws.append(np.full(len(ks), 1.0 / len(ks)))
        self.info = dict(n_fit_with_anomaly=n_an)
        y = np.concatenate(ys) if ys else np.zeros(0)
        if n_an < 10 or len(set(y.tolist())) < 2:
            self.model = None
            return
        X = np.concatenate(Xs)
        self.sc = StandardScaler().fit(X)
        self.model = LogisticRegression(C=1.0, max_iter=2000).fit(self.sc.transform(X), y, sample_weight=np.concatenate(ws))

    def score(self, eps, ctx):
        out = []
        for e in eps:
            s = self.off(e).copy()
            ks, X = self._rows(e)
            if ks is not None and self.model is not None:
                s[ks] = self.model.decision_function(self.sc.transform(X))
            out.append(s)
        return out


# ---------------------------------------------------------------------------------------------- D8
class HsBase(Variant):
    n_pc = 16

    def _pca_fit(self, fit_eps, ctx, seed):
        from sklearn.decomposition import PCA
        rng = np.random.default_rng(seed)
        H = [ctx.hidden(e["uid"]) for e in fit_eps]
        A = np.concatenate(H)
        if len(A) > 15000:
            A = A[np.sort(rng.choice(len(A), 15000, replace=False))]
        self.mu = A.mean(0)
        self.sd = A.std(0) + 1e-6
        self.pca = PCA(self.n_pc, svd_solver="randomized", random_state=seed).fit((A - self.mu) / self.sd)

    def _hs(self, e, ctx):
        H = ctx.hidden(e["uid"])
        Z = self.pca.transform((H - self.mu) / self.sd)
        return np.concatenate([Z, FX.hs_dyn(e, (H - self.mu) / self.sd)], 1)


@reg("hs_dyn_lr", "D8", "variant", "hidden-state dynamics: 16 PCA components of the per-call hidden state (PCA on fit calls only) + ||dh||, cos(h_k,h_k-1), cumulative ||dh||, ||h_k-h_0|| + time; logistic regression on calls (no STAC input)")
class HsLR(HsBase):
    def fit(self, fit_eps, ctx):
        from sklearn.linear_model import LogisticRegression
        from sklearn.preprocessing import StandardScaler
        seed = 100 * ctx.part + 11
        self._pca_fit(fit_eps, ctx, seed)
        mats = [np.concatenate([self._hs(e, ctx), FX.g_time(e)], 1) for e in fit_eps]
        _, X, y, w = _rng_rows(fit_eps, mats, MAX_ROWS, seed)
        self.sc = StandardScaler().fit(X)
        self.m = LogisticRegression(C=0.1, max_iter=3000).fit(self.sc.transform(X), y, sample_weight=w / w.mean())

    def score(self, eps, ctx):
        return [self.m.decision_function(self.sc.transform(np.concatenate([self._hs(e, ctx), FX.g_time(e)], 1)))
                for e in eps]


@reg("hs_dyn_gbt", "D8", "variant", "hidden-state dynamics features (as hs_dyn_lr) in a boosted model from the exact STAC offset")
class HsGBT(BoostFromStac, HsBase):
    def fit(self, fit_eps, ctx):
        self._pca_fit(fit_eps, ctx, 100 * ctx.part + 12)
        BoostFromStac.fit(self, fit_eps, ctx)

    def _X(self, e, ctx):
        return np.concatenate([self._hs(e, ctx), FX.g_time(e)], 1)

    def _mono(self):
        return None


# ---------------------------------------------------------------------------------------------- D11
@reg("disp_dyn", "D11", "variant", "sampled-chunk dispersion dynamics (variance all / executed / gripper, mean pairwise distance, consecutive-set energy distance, cumulative / running max / change / ratio to call 0) in a boosted model from the exact STAC offset")
class DispDyn(BoostFromStac):
    groups = ("disp", "time")


@reg("disp_cum", "D11", "variant", "training-free: cumulative mean pairwise distance of the 5 sampled chunks per call")
class DispCum(Variant):
    def score(self, eps, ctx):
        return [np.cumsum(e["disp_pair"]) for e in eps]


# ---------------------------------------------------------------------------------------------- D1
@reg("all_gbt", "D1", "variant", "boosted model from the exact STAC offset on all integrated deployable features: chunk statistics, dispersion, proprioception, proprioceptive events, 8 hidden-state PCA components + hidden-state dynamics, time")
class AllGBT(BoostFromStac, HsBase):
    n_pc = 8
    groups = ("stac", "disp", "prop", "ev", "time")

    def fit(self, fit_eps, ctx):
        self._pca_fit(fit_eps, ctx, 100 * ctx.part + 13)
        BoostFromStac.fit(self, fit_eps, ctx)

    def _X(self, e, ctx):
        return np.concatenate([FX.matrix(e, self.groups), self._hs(e, ctx)], 1)

    def _mono(self):
        return None


# ---------------------------------------------------------------------------------------------- D12
class ReplicateTwin(Variant):
    m = 1
    with_stac = False
    privileged = True

    def fit(self, fit_eps, ctx):
        if self.with_stac:
            from sklearn.linear_model import LogisticRegression
            self.off = StacOffset().fit(fit_eps)
            z = np.concatenate([self.off(e) for e in fit_eps])
            fr = np.concatenate([np.full(e["n_calls"], ctx.twin_outcomes(e["uid"], self.m)[0]) for e in fit_eps])
            y = np.concatenate([np.full(e["n_calls"], e["label"]) for e in fit_eps])
            w = np.concatenate([np.full(e["n_calls"], 1.0 / e["n_calls"]) for e in fit_eps])
            ok = np.isfinite(fr)
            m = LogisticRegression(C=1.0).fit(np.column_stack([z[ok], fr[ok]]), y[ok], sample_weight=w[ok] / w[ok].mean())
            a, b = m.coef_[0]
            self.beta = float(b / a) if a > 0 else 0.0     # score = offset + beta * fraction (offset slope 1)
            self.info = dict(beta=self.beta, coef=[float(a), float(b)])

    def score(self, eps, ctx):
        out = []
        for e in eps:
            fr, n = ctx.twin_outcomes(e["uid"], self.m)
            fr = 0.5 if not np.isfinite(fr) else fr
            if self.with_stac:
                out.append(self.off(e) + self.beta * fr)
            else:
                out.append(np.full(e["n_calls"], fr))
        return out


for _m in (1, 2, 4):
    for _ws in (False, True):
        _name = f"replicate_twin_m{_m}" + ("_stac" if _ws else "")
        _cls = type(_name, (ReplicateTwin,), dict(m=_m, with_stac=_ws))
        reg(_name, "D12", "upper bound",
            f"PRIVILEGED (needs a simulator copy of the scene): failure fraction of m = {_m} other exact rollouts of the "
            f"same scene as a pre-execution score" + (", added to the STAC-Single offset with a weight fitted on the fit part"
                                                      if _ws else " alone"), privileged=True)(_cls)


# ---------------------------------------------------------------------------------------------- D13 stacks
class ConstOffset:
    """Constant offset = logit of the fit part's (call-weighted) failure rate: a boosted model from it is plain
    boosted trees (no STAC in the offset)."""

    def fit(self, eps):
        y = np.array([e["label"] for e in eps], float)
        p = float(np.clip(y.mean(), 1e-3, 1 - 1e-3))
        self.c = math.log(p / (1 - p))
        return self

    def __call__(self, e):
        return np.full(e["n_calls"], self.c)


@reg("gbt_chunk", "D1", "member", "plain boosted trees (constant offset) on the integrated statistics of the action-chunk features only (log STAC, TCE, running max / last-3 mean of TCE, ACM, executed jerk / jump, instruction gap) + time; the learned member of stack2_own")
class GBTChunk(BoostFromStac):
    groups = ("stac", "time")
    offset_cls = ConstOffset


def rank_pairs(eps, mats, n_pairs, rng, groups=None):
    """COPY of src/method/variants/base.py rank_pairs: task-stratified at-risk pairs (failure i, success j of the same
    task, both running at call t), sampled proportional to the number of such pairs at (task, t); pairs only inside
    one group (groups = cross-fitting fold of each episode). Returns difference rows x_i(t) - x_j(t)."""
    by_task = {}
    for j, e in enumerate(eps):
        key = e["task"] if groups is None else (e["task"], int(groups[j]))
        by_task.setdefault(key, ([], []))[int(e["label"])].append(j)
    cells = []
    for g, (S, F) in by_task.items():
        if not S or not F:
            continue
        LS = np.array([eps[j]["n_calls"] for j in S])
        LF = np.array([eps[j]["n_calls"] for j in F])
        for t in range(int(min(LS.max(), LF.max()))):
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
        Fa = [j for j in F if eps[j]["n_calls"] > t]
        Sa = [j for j in S if eps[j]["n_calls"] > t]
        fi = rng.choice(Fa, size=c)
        si = rng.choice(Sa, size=c)
        rows.append(np.stack([mats[a][t] - mats[s][t] for a, s in zip(fi, si)]))
    return np.concatenate(rows)


def _pair_obj(D_, w0, lam, n_eff):
    """COPY of src/method/variants/v2.py _pair_obj: mean logistic loss of +D / -D pairs + 0.5 lam / n_eff |w - w0|^2."""
    from scipy.special import expit

    def f(w):
        z = D_ @ w
        g = D_.T @ (-expit(-z)) / len(z) + lam / n_eff * (w - w0)
        return float(np.logaddexp(0, -z).mean() + 0.5 * lam / n_eff * np.sum((w - w0) ** 2)), g
    return f


def _within_up(eps, scores, q=0.25):
    bl, _ = MO.pair_sums([(scores, eps)], q)
    s = MO.stat(bl, "all")
    return (s["value"] / 100 * s["pairs"] if s["pairs"] else 0.0), s["pairs"]


class Stack(Variant):
    """Non-negative stack, ADAPTED from src/method/variants/v2.py StackShrunk ([exp-M0]): member scores cross-fitted
    with K = 3 folds inside the fit part (seen: scenes stratified by task; unseen: task-disjoint), z-scored over the
    cross-fitted calls; weights >= 0 on task-stratified at-risk ranking pairs formed inside one fold, ridge penalty
    towards w0 = (w_STAC, 0) (w_STAC fitted alone); lambda in (0, 10, 100, 1000, 10000) by nested cross-fitting over
    the same folds (same-task at-risk AUROC q = .25 on the held-out fold; ties -> larger lambda); final members refitted
    on the whole fit part. Score = z-scored members @ w. Unlike StackShrunk no task prior / Platt is added: the
    harness scores the monitor's evidence only (same score for alarms and the decision rule)."""
    members = ("stac_single", "gbt_chunk")
    K, n_pairs, lams = 3, 30000, (0.0, 10.0, 100.0, 1000.0, 10000.0)

    def _folds(self, eps, ctx, seed):
        rng = np.random.default_rng(seed)
        f = np.zeros(len(eps), int)
        if ctx.protocol == "seen":
            by_t = {}
            for e in eps:
                by_t.setdefault(e["task"], set()).add(e["scene"])
            fs, off = {}, 0
            for t in sorted(by_t):
                sc = sorted(by_t[t])
                rng.shuffle(sc)
                for n, g in enumerate(sc):
                    fs[g] = (n + off) % self.K
                off += len(sc)
            for j, e in enumerate(eps):
                f[j] = fs[e["scene"]]
        else:
            tasks = sorted({e["task"] for e in eps})
            rng.shuffle(tasks)
            tj = {t: n % self.K for n, t in enumerate(tasks)}
            for j, e in enumerate(eps):
                f[j] = tj[e["task"]]
        return f

    def _fitw(self, eps, mats, lam, rng, groups):
        from scipy.optimize import minimize
        D_ = rank_pairs(eps, mats, self.n_pairs, rng, groups=groups)
        if D_ is None:
            return self.w0.copy()
        r = minimize(_pair_obj(D_, self.w0, lam, len(eps)), self.w0.copy(), jac=True, method="L-BFGS-B",
                     bounds=[(0, None)] * len(self.w0))
        return r.x

    def fit(self, fit_eps, ctx):
        from scipy.optimize import minimize
        seed = 8000 + 10 * ctx.part + (0 if ctx.protocol == "seen" else 5)
        folds = self._folds(fit_eps, ctx, seed)
        cross = [[None] * len(fit_eps) for _ in self.members]
        for kk in range(self.K):
            tr = [e for e, g in zip(fit_eps, folds) if g != kk]
            ho = np.flatnonzero(folds == kk)
            for mi, mn in enumerate(self.members):
                m = make(mn)
                m.fit(tr, ctx)
                for j, s in zip(ho, m.score([{k: v for k, v in fit_eps[j].items() if k != "label"} for j in ho], ctx)):
                    cross[mi][j] = np.asarray(s, float)
        R = [np.concatenate(c) for c in cross]
        self.mu = np.array([r.mean() for r in R])
        self.sd = np.array([r.std() + 1e-9 for r in R])
        mats = [np.stack([(cross[m][j] - self.mu[m]) / self.sd[m] for m in range(len(R))], 1) for j in range(len(fit_eps))]
        rng = np.random.default_rng(seed + 1)
        Ds = rank_pairs(fit_eps, [m_[:, :1] for m_ in mats], self.n_pairs, rng, groups=folds)
        ws = minimize(_pair_obj(Ds, np.zeros(1), 1.0, len(fit_eps)), np.ones(1), jac=True, method="L-BFGS-B",
                      bounds=[(0, None)]).x if Ds is not None else np.ones(1)
        self.w0 = np.r_[ws[0], np.zeros(len(R) - 1)]
        scores = {}
        for lam in self.lams:
            U = P = 0.0
            for kk in range(self.K):
                tri = [j for j in range(len(fit_eps)) if folds[j] != kk]
                hoi = [j for j in range(len(fit_eps)) if folds[j] == kk]
                w = self._fitw([fit_eps[j] for j in tri], [mats[j] for j in tri], lam, rng, folds[tri])
                u, p = _within_up([fit_eps[j] for j in hoi], [mats[j] @ w for j in hoi])
                U += u
                P += p
            scores[lam] = U / P if P else 0.0
        best = max(scores.values())
        self.lam = max(l_ for l_, v in scores.items() if v >= best - 1e-9)
        self.w = self._fitw(fit_eps, mats, self.lam, rng, folds)
        self.full = []
        for mn in self.members:
            m = make(mn)
            m.fit(fit_eps, ctx)
            self.full.append(m)
        self.info = dict(w=[round(float(x), 4) for x in self.w], w0=[round(float(x), 4) for x in self.w0],
                         lam=self.lam, lam_auc={str(k): round(v * 100, 2) for k, v in scores.items()},
                         members=[getattr(m, "info", None) for m in self.full])

    def score(self, eps, ctx):
        outs = [m.score(eps, ctx) for m in self.full]
        return [np.stack([(np.asarray(outs[m][j], float) - self.mu[m]) / self.sd[m] for m in range(len(outs))], 1) @ self.w
                for j in range(len(eps))]


@reg("stack2_own", "D13", "variant", "non-negative stack (StackShrunk procedure, two members, weights on cross-fitted member scores, shrunk towards STAC alone) of STAC-Single and plain boosted trees on the integrated action-chunk statistics (gbt_chunk) -- the analogue of the stack evaluated on ActProbe's data")
class Stack2Own(Stack):
    members = ("stac_single", "gbt_chunk")


@reg("all_stack", "D13", "variant", "the same stack with all_gbt (all deployable features, boosted from the exact STAC offset) as the learned member")
class AllStack(Stack):
    members = ("stac_single", "all_gbt")
