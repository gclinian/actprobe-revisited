"""[exp-E2] Members and stacks on SAFE's benchmark. Reuses src/method (round 7) unchanged by import:
  d1_gbt_all_tstd, d7_self_tce        from method.variants (registry, same classes and configs)
  StackShrunk                         from method.variants.v2 (subclassed only to resolve members in this registry)
New here:
  cons            the training-free consistency score of round 4: SAFE's STAC-Single (compute_stac_metrics_single on
                  the stored chunks, exec horizon 5) as its running max (= the score SAFE's metric evaluates)
  pre_<model>     SAFE's own models (safe_lstm, safe_mlp, mahala), trained by SAFE's training script; inside the
                  stack's cross-fitting the model trained on the other inner folds of SAFE's train split
                  (results/method_safe/inner/<model>/s<seed>_<protocol>_f<k>), for the final fit the round-4 run
                  trained on the whole train split (results/safe_own/...). Raw per-call output of SAFE's model.
  hs_pca_gbt      boosted trees (d1_gbt_all_tstd's learner, loss and integration) on hidden-state statistics: pre_logits
                  (mean-pooled, SAFE's default feature) projected on the first 32 principal components of the fit
                  calls (whitened); inputs = PCs 1-8 + Euclidean distance (in the 32-PC whitened space, / sqrt 32) to the
                  mean of the fit successes' calls; integrated cum / mean / max / last, per-task standardised where
                  tasks are seen, time features.
"""
import numpy as np

from method import features as FT
from method.variants import make as m_make
from method.variants.base import FeaturePipe, Variant, strat_folds
from method.variants.learned import EvidenceModel
from method.variants.v2 import StackShrunk, nested_split

from . import data as D
from . import saved as S

INNER = D.RUN / "results/method_safe/inner"
K_INNER = 3


def inner_folds(seed, protocol, fit_eps):
    """The stack's inner folds (as StackShrunk.fit computes them for ctx.k = seed)."""
    if protocol == "seen":
        return strat_folds(fit_eps, K_INNER, 8000 + seed)
    ctx = D.Ctx(seed, protocol, [e["idx"] for e in fit_eps])
    return nested_split(ctx, fit_eps, K_INNER, 8000 + seed)[0]


class Consistency(Variant):
    def fit(self, ctx, fit_eps):
        return self

    def score(self, ctx, eps):
        out = []
        for e in eps:
            v = np.maximum.accumulate(np.asarray(e["stac"], np.float64))
            out.append((v, v))
        return out


class Precomputed(Variant):
    """SAFE model trained (by SAFE's script) on exactly the episodes passed to fit(); scores looked up."""
    defaults = dict(model="safe_lstm")

    def fit(self, ctx, fit_eps):
        model, s = self.cfg["model"], ctx.k
        ids = sorted(e["idx"] for e in fit_eps)
        if ids == sorted(D.split(s)["train"]):
            sc = S.load_scores(S.BASELINES[model], s)
            self.src = str(S.BASELINES[model])
            self.table = {**sc["train"], **sc["val_seen"], **sc["val_unseen"]}
            return self
        full = D.fit_eps(s)
        folds = inner_folds(s, ctx.protocol, full)
        for kk in range(int(folds.max()) + 1):
            tr = sorted(e["idx"] for e, f in zip(full, folds) if f != kk)
            if tr == ids:
                d = INNER / model / f"s{s}_{ctx.protocol}_f{kk}"
                sc = S.load_scores(d, s)
                self.src = str(d)
                self.table = dict(sc["val_seen"])          # the held-out inner fold only
                return self
        raise KeyError(f"no SAFE {model} training for this fit set (seed {s}, {ctx.protocol}, n={len(ids)})")

    def score(self, ctx, eps):
        out = []
        for e in eps:
            v = np.asarray(self.table[e["idx"]], np.float64)
            assert len(v) == e["length"]
            out.append((v, v))
        return out


class HSPipe(FeaturePipe):
    def __init__(self, n_pc=8, n_pc_dist=32, feat="pre_logits", pool="mean", **kw):
        super().__init__(**kw)
        self.n_pc, self.n_pc_dist, self.feat, self.pool = n_pc, n_pc_dist, feat, pool

    def fit(self, ctx, fit_eps):
        H = np.concatenate([D.hidden(e["idx"], self.feat, self.pool) for e in fit_eps]).astype(np.float64)
        self.hmu = H.mean(0)
        U, sv, Vt = np.linalg.svd(H - self.hmu, full_matrices=False)
        k = self.n_pc_dist
        self.V = Vt[:k].T
        self.psd = sv[:k] / np.sqrt(len(H) - 1) + 1e-8
        P = (H - self.hmu) @ self.V / self.psd
        lab = np.concatenate([np.full(e["length"], int(e["label"])) for e in fit_eps])
        self.cs = P[lab == 0].mean(0) if (lab == 0).any() else P.mean(0)
        return super().fit(ctx, fit_eps)

    def hs_inputs(self, ep):
        P = (D.hidden(ep["idx"], self.feat, self.pool).astype(np.float64) - self.hmu) @ self.V / self.psd
        dist = np.linalg.norm(P - self.cs, axis=1, keepdims=True) / np.sqrt(self.n_pc_dist)
        return np.hstack([P[:, : self.n_pc], dist])

    def _integ(self, ep):
        return FT.integrate(self.hs_inputs(ep), self.ops)

    def names(self):
        base = [f"{o}h{j}" for o in self.ops for j in range(self.n_pc + 1)]
        out = []
        if self.std in ("none", "both"):
            out += base
        if self.std != "none":
            out += [f"z_{n}" for n in base]
        if self.time_feats:
            out += ["t_rel", "log_t"]
        return out


class HSPcaGBT(EvidenceModel):
    defaults = dict(EvidenceModel.defaults, n_pc=8, n_pc_dist=32, feat="pre_logits", pool="mean", mono=False)

    def _pipe(self):
        c = self.cfg
        return HSPipe(n_pc=c["n_pc"], n_pc_dist=c["n_pc_dist"], feat=c["feat"], pool=c["pool"], which="all",
                      ops=c["ops"], std=c["std"], k=c["k"], time_feats=c["time_feats"])


OPS4 = ("cum", "mean", "max", "last")
REG = {
    "cons": (Consistency, {}),
    "gbt": ("d1_gbt_all_tstd", {}),
    "self": ("d7_self_tce", {}),
    "pre_safe_lstm": (Precomputed, dict(model="safe_lstm")),
    "pre_safe_mlp": (Precomputed, dict(model="safe_mlp")),
    "pre_mahala": (Precomputed, dict(model="mahala")),
    "hs_pca_gbt": (HSPcaGBT, dict(which="all", std="both", ops=OPS4, learner="gbt", loss="balanced", K=2,
                                  max_rows=40000, compose="none")),
}
HS_CANDIDATES = ["pre_safe_lstm", "pre_safe_mlp", "pre_mahala", "hs_pca_gbt"]


def make_member(name):
    cls, cfg = REG[name]
    if isinstance(cls, str):
        v = m_make(cls)
        if v.cfg.get("compose") == "platt":
            v.cfg["compose"] = "none"
    else:
        v = cls(**cfg)
    v.name = name
    return v


class StackShrunkSafe(StackShrunk):
    """StackShrunk (round 7, unchanged) with members from this registry. The FIRST member is the shrinkage target."""

    def _members(self):
        return [make_member(m) for m in self.cfg["members"]]


def describe_member(name):
    cls, cfg = REG[name]
    v = make_member(name)
    return dict(name=name, cls=(cls if isinstance(cls, str) else cls.__name__), config={
        k: (list(x) if isinstance(x, tuple) else x) for k, x in v.cfg.items()})
