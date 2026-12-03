"""[exp-R9S] Round-9 screen variants (prediction Q54; rounds/09/REPORT.md section 1e). NEW file: it imports the harness
(src/method_own/variants.py) and adds its variants to the same REGISTRY; nothing of the harness is modified.

Ideas re-implemented from the descriptions in the task (no code of the papers is used):
  D19  training-free chunk disagreement (VLA-FAIL, arXiv 2606.21386)
  D18  same-task margin objective (Hide-and-Seek, arXiv 2605.30834)
  D9   running-mean hidden-state features (VLA-Scope, arXiv 2609.21246)

Chunk geometry (scripts/e3_features.py, scripts/ownaudit_extra.feats): executed chunk = row 0 of chunks_env, env action
units, H = 50 steps, R = 10 steps executed per call, D = 7 = [dx, dy, dz, d-rot (3, axis-angle), gripper]; overlap of
call k = steps R..H-1 of chunk k-1 against 0..H-R-1 of chunk k (40 steps). STAC-Single = cumsum_k tce_k,
tce_k = mean over the 40 overlap steps and the 7 dims of the squared difference (tce_0 = 0).
Per-call chunk statistics for D19 come from scratch/r9/chunkstats.pkl (scripts/r9_chunkstats.py; label-free, development
uids only, read through the lock guard below).
"""
from __future__ import annotations

import math
import os
import pickle
from pathlib import Path

import numpy as np

from . import featx as FX
from . import store as ST
from . import variants as VR
from .variants import (MAX_ROWS, AllGBT, BoostFromStac, Stack, Variant, _rng_rows, reg, scene_holdout,
                       within_auc)

RUN = Path(__file__).resolve().parents[2]
CHUNKSTATS = RUN / "scratch/r9/chunkstats.pkl"
_CS = {}


def chunkstats(uid):
    """Guarded access to the label-free chunk statistics of one episode."""
    ST._check(uid)
    if not _CS:
        with open(CHUNKSTATS, "rb") as fh:
            _CS.update(pickle.load(fh))
    return _CS[uid]


# ---------------------------------------------------------------------------------------------- D19
class RangeNorm(Variant):
    """per-call s_hat_k = mean_{i, d} |a_{k-1}[R+i, d] - a_k[i, d]| / v_d^k, v_d^k = max(range of a_k[0..H-R-1, d], v_min_d),
    v_min_d = 5th percentile of that range over all calls of the fit part (label-free); s_hat_0 = 0."""
    uses_labels = False

    def fit(self, fit_eps, ctx):
        R = np.concatenate([chunkstats(e["uid"])["rng"] for e in fit_eps])
        self.vmin = np.percentile(R, 5, axis=0)
        self.info = dict(vmin=[round(float(x), 5) for x in self.vmin])

    def shat(self, e):
        cs = chunkstats(e["uid"])
        v = np.maximum(cs["rng"], self.vmin[None, :])
        s = (cs["mad"] / v).mean(1)
        s[0] = 0.0
        return s


@reg("d19_rangenorm_cum", "D19", "variant", "training-free: range-normalised chunk disagreement per dimension (v_min = 5th pct of the chunk-prefix range on the fit part), cumulative sum as STAC-Single")
class D19RangeCum(RangeNorm):
    def score(self, eps, ctx):
        return [np.cumsum(self.shat(e)) for e in eps]


@reg("d19_rangenorm_ema", "D19", "variant", "training-free: the same per-call disagreement smoothed exponentially, s_k = 0.9 s_{k-1} + 0.1 s_hat_k (s_{-1} = 0)")
class D19RangeEMA(RangeNorm):
    def score(self, eps, ctx):
        out = []
        for e in eps:
            sh = self.shat(e)
            s = np.zeros_like(sh)
            prev = 0.0
            for k, x in enumerate(sh):
                prev = 0.9 * prev + 0.1 * x
                s[k] = prev
            out.append(s)
        return out


@reg("d19_pos_cum", "D19", "variant", "training-free: STAC-Single's per-call squared chunk error restricted to the position dims 0-2 (dx, dy, dz), cumulative")
class D19PosCum(Variant):
    uses_labels = False

    def score(self, eps, ctx):
        return [np.cumsum(np.asarray(e["tce_dim"], float)[:, :3].mean(1)) for e in eps]


@reg("d19_or_rank", "D19", "variant", "training-free: rank-OR of STAC-Single and d19_rangenorm_cum (each rank-transformed against the still-running fit-part episodes of the same call index; maximum)")
class D19OrRank(Variant):
    uses_labels = False

    def fit(self, fit_eps, ctx):
        self.rn = D19RangeCum()
        self.rn.fit(fit_eps, ctx)
        A = [FX.stac(e) for e in fit_eps]
        B = self.rn.score(fit_eps, ctx)
        kmax = max(e["n_calls"] for e in fit_eps)
        self.refA = [np.sort([a[k] for a in A if len(a) > k]) for k in range(kmax)]
        self.refB = [np.sort([b[k] for b in B if len(b) > k]) for k in range(kmax)]
        self.info = dict(vmin=self.rn.info["vmin"], kmax=kmax, n_ref_last=len(self.refA[-1]))

    @staticmethod
    def _rank(ref, x):
        lo = np.searchsorted(ref, x, side="left")
        hi = np.searchsorted(ref, x, side="right")
        return (lo + hi) / 2.0 / len(ref)

    def score(self, eps, ctx):
        out = []
        B = self.rn.score(eps, ctx)
        for e, b in zip(eps, B):
            a = FX.stac(e)
            s = np.zeros(e["n_calls"])
            for k in range(e["n_calls"]):
                kk = min(k, len(self.refA) - 1)
                s[k] = max(self._rank(self.refA[kk], a[k]), self._rank(self.refB[kk], b[k]))
            out.append(s)
        return out


# ---------------------------------------------------------------------------------------------- D18
def _torch():
    import torch
    torch.set_num_threads(1)
    try:
        torch.set_num_interop_threads(1)
    except RuntimeError:
        pass
    torch.set_flush_denormal(True)
    return torch


class GRUMargin(Variant):
    """Single-layer GRU (hidden 64) + linear head on the per-call deployable feature vector of all_gbt (standardised on
    the fit part, clipped to +-10); trained with L = mean over pairs (failure f, success s) in the batch of
    hinge(1 - max_t s_t(f) + max_t s_t(s)) + 0.1 L_intra, L_intra = mean over failures of
    hinge(0.2 - mean_{t >= t_on} s_t + mean_{t < t_on} s_t), t_on = argmax_{t >= 1} (s_t - s_{t-1}) (no gradient).
    max over all calls of the episode. Adam 1e-3, 60 epochs, batch = all fit episodes of 8 tasks (tasks reshuffled every
    epoch). Epoch count by the inner scene-held-out third of the fit part (scene_holdout, the harness's split; same-task
    AUROC q = .25 on its campaign-1 episodes after every epoch, gain > 1e-4, >= 1 epoch), then refit on the whole fit part
    for that many epochs. Several seeds: score = mean over seeds of the seed's score z-scored by its fit-part calls."""
    pair_mode = "task"
    seeds = (0, 1, 2)
    fit_campaigns = (1,)
    shuffle_labels = False
    hidden, epochs, lr, batch_tasks, margin, m_intra, lam_intra = 64, 60, 1e-3, 8, 1.0, 0.2, 0.1
    groups = ("stac", "disp", "prop", "ev", "time")

    # features = all_gbt's _X (same PCA seed as all_gbt)
    def _feat_fit(self, fit_eps, ctx):
        self.fx = AllGBT()
        self.fx._pca_fit(fit_eps, ctx, 100 * ctx.part + 13)
        M = np.concatenate([self.fx._X(e, ctx) for e in fit_eps])
        self.mu = M.mean(0)
        self.sd = M.std(0) + 1e-6

    def _feat(self, e, ctx):
        return np.clip((self.fx._X(e, ctx) - self.mu) / self.sd, -10, 10).astype(np.float32)

    def _pairs(self, eps, ctx):
        """list over episodes of the group key; pairs are (failure, success) with the same key."""
        if self.pair_mode == "task":
            return [e["task"] for e in eps], 0
        inE = ctx.inE
        lab = {}
        for e in eps:
            if inE.get(e["uid"], False):
                lab.setdefault(e["scene"], set()).add(int(e["label"]))
        mixed = {g for g, v in lab.items() if len(v) == 2}
        keys = [("scene", e["scene"]) if (inE.get(e["uid"], False) and e["scene"] in mixed) else ("task", e["task"])
                for e in eps]
        return keys, len(mixed)

    def _train(self, X, L, y, keys, tasks, seed, n_epochs, monitor=None):
        torch = _torch()
        torch.manual_seed(seed)
        nn = torch.nn
        D = X.shape[2]
        gru = nn.GRU(D, self.hidden, num_layers=1, batch_first=True)
        head = nn.Linear(self.hidden, 1)
        params = list(gru.parameters()) + list(head.parameters())
        opt = torch.optim.Adam(params, lr=self.lr)
        Xt = torch.from_numpy(X)
        Lt = torch.from_numpy(L.astype(np.int64))
        Tm = X.shape[1]
        mask_all = torch.arange(Tm)[None, :] < Lt[:, None]
        ut = sorted(set(tasks))
        task_ix = {t: [i for i, x in enumerate(tasks) if x == t] for t in ut}
        rng = np.random.default_rng(seed)
        hist = []
        model = (gru, head)
        for ep in range(n_epochs):
            order = list(ut)
            rng.shuffle(order)
            for b0 in range(0, len(order), self.batch_tasks):
                idx = [i for t in order[b0:b0 + self.batch_tasks] for i in task_ix[t]]
                Tb = int(L[idx].max())
                xb = Xt[idx, :Tb]
                mb = mask_all[idx, :Tb]
                s = head(gru(xb)[0]).squeeze(-1)
                smax = s.masked_fill(~mb, -1e9).max(1).values
                yb = y[idx]
                kb = [keys[i] for i in idx]
                fi, si = [], []
                byk = {}
                for j, (k, yy) in enumerate(zip(kb, yb)):
                    byk.setdefault(k, ([], []))[int(yy)].append(j)
                for k, (S_, F_) in byk.items():
                    for f in F_:
                        for s_ in S_:
                            fi.append(f)
                            si.append(s_)
                loss = torch.zeros(())
                if fi:
                    fi_t, si_t = torch.tensor(fi), torch.tensor(si)
                    loss = loss + torch.relu(self.margin - smax[fi_t] + smax[si_t]).mean()
                F_all = [j for j, yy in enumerate(yb) if yy == 1]
                if F_all and Tb > 1:
                    sf = s[F_all]
                    mf = mb[F_all]
                    d = (sf[:, 1:] - sf[:, :-1]).detach()
                    d = d.masked_fill(~mf[:, 1:], -1e9)
                    ton = d.argmax(1) + 1                                     # in 1..L-1
                    tt = torch.arange(Tb)[None, :]
                    after = (tt >= ton[:, None]) & mf
                    before = (tt < ton[:, None]) & mf
                    ma = (sf * after).sum(1) / after.sum(1).clamp(min=1)
                    mbf = (sf * before).sum(1) / before.sum(1).clamp(min=1)
                    loss = loss + self.lam_intra * torch.relu(self.m_intra - ma + mbf).mean()
                if loss.requires_grad:
                    opt.zero_grad()
                    loss.backward()
                    opt.step()
            if monitor is not None:
                hist.append((ep + 1, monitor(model)))
        return model, hist

    def _shuffle(self, fit_eps, y_all, base):
        """Q54 sanity row: one global permutation of the fit-part labels."""
        return np.random.default_rng(777 + base).permutation(y_all)

    def _pad(self, mats):
        Tm = max(len(m) for m in mats)
        X = np.zeros((len(mats), Tm, mats[0].shape[1]), np.float32)
        for i, m in enumerate(mats):
            X[i, :len(m)] = m
        return X, np.array([len(m) for m in mats])

    def _predict(self, model, mats):
        torch = _torch()
        gru, head = model
        X, L = self._pad(mats)
        with torch.no_grad():
            s = head(gru(torch.from_numpy(X))[0]).squeeze(-1).numpy()
        return [s[i, :L[i]].astype(np.float64) for i in range(len(mats))]

    def fit(self, fit_eps, ctx):
        base = 100 * ctx.part + (0 if ctx.protocol == "seen" else 7)
        self._feat_fit(fit_eps, ctx)
        y_all = np.array([int(e["label"]) for e in fit_eps])
        if self.shuffle_labels:
            y_all = self._shuffle(fit_eps, y_all, base)
        lab = {e["uid"]: int(v) for e, v in zip(fit_eps, y_all)}
        tr, ho = scene_holdout(fit_eps, base)
        ho1 = [e for e in ho if e["campaign"] == 1]
        ho1_lab = [dict(e, label=lab[e["uid"]]) for e in ho1]
        mats_tr = [self._feat(e, ctx) for e in tr]
        mats_ho = [self._feat(e, ctx) for e in ho1]
        mats_all = [self._feat(e, ctx) for e in fit_eps]
        tr_l = [dict(e, label=lab[e["uid"]]) for e in tr]
        all_l = [dict(e, label=lab[e["uid"]]) for e in fit_eps]
        k_tr, nm_tr = self._pairs(tr_l, ctx)
        k_all, nm_all = self._pairs(all_l, ctx)
        Xtr, Ltr = self._pad(mats_tr)
        Xall, Lall = self._pad(mats_all)
        self.models, self.zs, info = [], [], dict(seeds={}, mixed_scenes_train=nm_tr, mixed_scenes_all=nm_all,
                                                  n_fit=len(fit_eps), shuffled=self.shuffle_labels)
        for sd in self.seeds:
            seed = 1000 * sd + base

            def mon(model):
                return within_auc(ho1_lab, self._predict(model, mats_ho))
            _, hist = self._train(Xtr, Ltr, np.array([e["label"] for e in tr_l]), k_tr, [e["task"] for e in tr], seed,
                                  self.epochs, monitor=mon)
            best_n, best_v = hist[0]
            for n, v in hist:
                if v > best_v + 1e-4:
                    best_n, best_v = n, v
            self._pc = None
            model, _ = self._train(Xall, Lall, np.array([e["label"] for e in all_l]), k_all, [e["task"] for e in fit_eps],
                                   seed, best_n)
            pc_refit = self._pc
            sc = np.concatenate(self._predict(model, mats_all))
            self.models.append(model)
            self.zs.append((float(sc.mean()), float(sc.std() + 1e-9)))
            info["seeds"][str(sd)] = dict(best_epochs=best_n, holdout_auc_best=round(best_v, 3),
                                          holdout_auc_ep1=round(hist[0][1], 3),
                                          holdout_auc_last=round(hist[-1][1], 3), z=self.zs[-1])
            if pc_refit is not None:
                info["seeds"][str(sd)]["pairs_per_epoch_refit"] = pc_refit
        self.info = info

    def score(self, eps, ctx):
        mats = [self._feat(e, ctx) for e in eps]
        per = [self._predict(m, mats) for m in self.models]
        return [np.mean([(per[s][j] - self.zs[s][0]) / self.zs[s][1] for s in range(len(per))], 0)
                for j in range(len(eps))]


@reg("d18_gru_task", "D18", "variant", "GRU (64) on all_gbt's per-call features, same-task max-margin pairs (Hide-and-Seek objective with pairs restricted to the same task) + 0.1 intra-trajectory onset loss; 3 seeds (score = z-scored seed ensemble)")
class D18GRUTask(GRUMargin):
    pair_mode = "task"


@reg("d18_gru_scene", "D18", "variant", "the same with pairs restricted to the same exact-replicate scene where the fit part has both outcomes in it (LIBERO-10: fit part = campaign 1 + campaign-2 replicates of the fit-part scenes), same-task pairs otherwise")
class D18GRUScene(GRUMargin):
    pair_mode = "scene"
    fit_campaigns = (1, 2)


@reg("d18_stack", "D18", "variant", "non-negative stack (all_stack's code) of STAC-Single and d18_gru_task (3-seed ensemble)")
class D18Stack(Stack):
    members = ("stac_single", "d18_gru_task")


@reg("sanity_d18_gru_task_shuffled", "sanity", "sanity", "SANITY: d18_gru_task, one seed, fit-part labels permuted (expected at chance)")
class D18Shuffled(GRUMargin):
    pair_mode = "task"
    seeds = (0,)
    shuffle_labels = True


# ---------------------------------------------------------------------------------------------- D9
class RunMeanPCA:
    """PCA (32) of the running mean of the hidden state over calls 0..k, fitted on the fit part's running-mean vectors of
    calls k < ceil(0.50 T_g) (the q = .50 window), <= 15,000 random rows, standardised by those rows' mean / sd."""
    n_pc = 32

    def fit(self, fit_eps, ctx, seed):
        from sklearn.decomposition import PCA
        rows = []
        for e in fit_eps:
            c = max(1, math.ceil(0.50 * e["limit_calls"]))
            rows.append(self.runmean(ctx.hidden(e["uid"]))[:c])
        A = np.concatenate(rows)
        rng = np.random.default_rng(seed)
        if len(A) > 15000:
            A = A[np.sort(rng.choice(len(A), 15000, replace=False))]
        self.mu = A.mean(0)
        self.sd = A.std(0) + 1e-6
        self.pca = PCA(self.n_pc, svd_solver="randomized", random_state=seed).fit((A - self.mu) / self.sd)
        self.evr = float(self.pca.explained_variance_ratio_.sum())
        return self

    @staticmethod
    def runmean(H):
        H = np.asarray(H, np.float64)
        return np.cumsum(H, 0) / np.arange(1, len(H) + 1)[:, None]

    def __call__(self, e, ctx):
        return self.pca.transform((self.runmean(ctx.hidden(e["uid"])) - self.mu) / self.sd)


@reg("d9_gbt_hsmean32", "D9", "variant", "all_gbt + 32 PCA components of the running mean of the hidden state (VLA-Scope 'progress' feature; PCA on fit-part calls up to the q = .50 window)")
class D9GBT(AllGBT):
    def fit(self, fit_eps, ctx):
        self.rm = RunMeanPCA().fit(fit_eps, ctx, 100 * ctx.part + 14)
        AllGBT.fit(self, fit_eps, ctx)
        self.info["rm_evr"] = round(self.rm.evr, 4)

    def _X(self, e, ctx):
        return np.concatenate([AllGBT._X(self, e, ctx), self.rm(e, ctx)], 1)


@reg("d9_logit_hsmean32", "D9", "variant", "logistic regression per call on [log1p STAC, TCE, running-max TCE, last-3 mean TCE, 32 running-mean hidden-state components], class-balanced")
class D9Logit(Variant):
    def _X(self, e, ctx):
        return np.concatenate([FX.g_stac(e)[:, :4], self.rm(e, ctx)], 1)

    def fit(self, fit_eps, ctx):
        from sklearn.linear_model import LogisticRegression
        from sklearn.preprocessing import StandardScaler
        seed = 100 * ctx.part + 15 + (0 if ctx.protocol == "seen" else 7)
        self.rm = RunMeanPCA().fit(fit_eps, ctx, 100 * ctx.part + 14)
        mats = [self._X(e, ctx) for e in fit_eps]
        _, X, y, w = _rng_rows(fit_eps, mats, MAX_ROWS, seed)
        wc = np.where(y == 1, 0.5 / w[y == 1].sum(), 0.5 / w[y == 0].sum())      # class-balanced total weight
        w = w * wc
        self.sc = StandardScaler().fit(X)
        self.m = LogisticRegression(C=1.0, max_iter=3000).fit(self.sc.transform(X), y, sample_weight=w / w.mean())
        self.info = dict(rm_evr=round(self.rm.evr, 4), coef_stac=[round(float(c), 3) for c in self.m.coef_[0][:4]])

    def score(self, eps, ctx):
        return [self.m.decision_function(self.sc.transform(self._X(e, ctx))) for e in eps]


# ---------------------------------------------------------------------------------------------- D18b (Q55)
class GRUPrefix(GRUMargin):
    """Q55: as GRUMargin (features, GRU 64, Adam 1e-3, 60 epochs, early stopping / refit rule, seeds, ensemble), but the loss
    is, for every (failure f, success s) pair of the batch with the same pair key, a call index c drawn uniformly from
    C_SET = {13, 25, 38} (fresh draw per pair and batch); if both are still running at c (n_calls > c) the pair adds
    hinge(1.0 - max_{t <= c} s_t(f) + max_{t <= c} s_t(s)); otherwise nothing. Loss = mean over the surviving pairs.
    No intra-trajectory term. c is the same set for every suite (as registered; = q .25 / .50 / .75 of LIBERO-10's limit 50
    only). Pair counts per epoch (formed, surviving; by key kind and by suite) are recorded for the refit run."""
    C_SET = (13, 25, 38)

    def _shuffle(self, fit_eps, y_all, base):
        """Q55 control: labels permuted WITHIN each task among the fitting episodes (tasks in sorted order, one
        numpy default_rng(777 + base + 1000 * seed) for the job's seed)."""
        rng = np.random.default_rng(777 + base + 1000 * int(self.seeds[0]))
        y = y_all.copy()
        tasks = np.array([e["task"] for e in fit_eps])
        for t in sorted(set(tasks.tolist())):
            ix = np.flatnonzero(tasks == t)
            y[ix] = rng.permutation(y_all[ix])
        return y

    def _train(self, X, L, y, keys, tasks, seed, n_epochs, monitor=None):
        torch = _torch()
        torch.manual_seed(seed)
        nn = torch.nn
        D = X.shape[2]
        gru = nn.GRU(D, self.hidden, num_layers=1, batch_first=True)
        head = nn.Linear(self.hidden, 1)
        opt = torch.optim.Adam(list(gru.parameters()) + list(head.parameters()), lr=self.lr)
        Xt = torch.from_numpy(X)
        ut = sorted(set(tasks))
        task_ix = {t: [i for i, x in enumerate(tasks) if x == t] for t in ut}
        suite_of = [t.split("/")[0] for t in tasks]
        rng = np.random.default_rng(seed)
        crng = np.random.default_rng(seed + 99991)
        cset = np.array(self.C_SET)
        hist = []
        model = (gru, head)
        pc = dict(formed=0, surviving=0, surv_scene=0, surv_task=0, formed_scene=0, formed_task=0)
        pcs = {}
        for ep in range(n_epochs):
            order = list(ut)
            rng.shuffle(order)
            for b0 in range(0, len(order), self.batch_tasks):
                idx = [i for t in order[b0:b0 + self.batch_tasks] for i in task_ix[t]]
                Tb = int(L[idx].max())
                s = head(gru(Xt[idx, :Tb])[0]).squeeze(-1)
                cm = torch.cummax(s, 1).values
                yb, kb, Lb = y[idx], [keys[i] for i in idx], L[idx]
                byk = {}
                for j, (k, yy) in enumerate(zip(kb, yb)):
                    byk.setdefault(k, ([], []))[int(yy)].append(j)
                fi, si, kind = [], [], []
                for k, (S_, F_) in byk.items():
                    kd = k[0] if isinstance(k, tuple) else "task"
                    for f in F_:
                        for s_ in S_:
                            fi.append(f)
                            si.append(s_)
                            kind.append(kd)
                if not fi:
                    continue
                fi, si, kind = np.array(fi), np.array(si), np.array(kind)
                c = crng.choice(cset, len(fi))
                ok = (Lb[fi] > c) & (Lb[si] > c)
                pc["formed"] += len(fi)
                pc["surviving"] += int(ok.sum())
                for kd in ("scene", "task"):
                    pc["formed_" + kd] += int((kind == kd).sum())
                    pc["surv_" + kd] += int(((kind == kd) & ok).sum())
                for j in np.flatnonzero(ok):
                    su = suite_of[idx[fi[j]]]
                    pcs.setdefault(su, {}).setdefault(int(c[j]), 0)
                    pcs[su][int(c[j])] += 1
                if not ok.any():
                    continue
                f_t = torch.from_numpy(fi[ok])
                s_t = torch.from_numpy(si[ok])
                c_t = torch.from_numpy(c[ok].astype(np.int64))
                loss = torch.relu(self.margin - cm[f_t, c_t] + cm[s_t, c_t]).mean()
                opt.zero_grad()
                loss.backward()
                opt.step()
            if monitor is not None:
                hist.append((ep + 1, monitor(model)))
        n = max(n_epochs, 1)
        self._pc = dict({k: round(v / n, 1) for k, v in pc.items()}, epochs=n_epochs,
                        surviving_by_suite_c={su: {str(cc): round(v / n, 1) for cc, v in sorted(d.items())}
                                              for su, d in sorted(pcs.items())})
        return model, hist


@reg("d18b_gru_task", "D18b", "variant", "Q55: GRU as d18_gru_task, hinge on running maxima up to a call index c drawn per pair from {13, 25, 38}, both rollouts still running at c, same-task pairs; no intra term; 3 seeds")
class D18bGRUTask(GRUPrefix):
    pair_mode = "task"


@reg("d18b_gru_task_rep", "D18b", "variant", "Q55: d18b_gru_task fitted on d18_gru_scene's episodes (fit part + campaign-2 LIBERO-10 replicates of the fit scenes), same-task pairs")
class D18bGRUTaskRep(GRUPrefix):
    pair_mode = "task"
    fit_campaigns = (1, 2)


@reg("d18b_gru_scene", "D18b", "variant", "Q55: the prefix-maximum loss with same-scene pairs where the fitting data have both outcomes in an exact-replicate scene, same-task otherwise; fitted on the same episodes as d18b_gru_task_rep")
class D18bGRUScene(GRUPrefix):
    pair_mode = "scene"
    fit_campaigns = (1, 2)


@reg("d18b_stack", "D18b", "variant", "Q55: non-negative stack (all_stack's code) of STAC-Single and d18b_gru_task (3-seed ensemble)")
class D18bStack(Stack):
    members = ("stac_single", "d18b_gru_task")


@reg("control_d18b_gru_task_shuffled", "control", "control", "Q55 control: d18b_gru_task with fit labels permuted within task (one job per seed)")
class D18bShuffled(GRUPrefix):
    pair_mode = "task"
    shuffle_labels = True


R9B_VARIANTS = ["d18b_gru_task", "d18b_gru_task_rep", "d18b_gru_scene", "d18b_stack"]
R9_VARIANTS = ["d19_rangenorm_cum", "d19_rangenorm_ema", "d19_pos_cum", "d19_or_rank", "d18_gru_task", "d18_gru_scene",
               "d18_stack", "d9_gbt_hsmean32", "d9_logit_hsmean32"]
SKIPPED = {"d18_gbt_pairrank": "neither LightGBM nor XGBoost is installed in env/ (checked by import; no install)"}
