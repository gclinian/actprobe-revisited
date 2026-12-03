"""[exp-C4] Step 2: fit the pre-execution predictors with nested cross-validation over initial states.

  python scripts/pre_models.py --setting main|c1 --fold-seed R      (one process; the driver runs <= 4 in parallel)

Settings
  main  LIBERO-10, episodes = exact replicates E of every (task, init) (results/rep definition: seeds 0, 2-5, plus seed 1
        in the five LIVING_ROOM tasks; only finished episodes). Units = 500 initial states.
  c1    campaign 1 only, all 4 suites x 10 tasks x 50 inits, seeds 0 and 1 (seed 1 = exact twin in 15 tasks,
        fixture-shifted in 25). Units = 2000 initial states.
Protocol (per fold seed R): inside every task the 50 initial states are split into 5 folds of 10 (rng([R, task index]));
outer fold f = test units; training units = the other 40 per task. Training signal
  a  ONE outcome per training unit: its seed-0 episode;
  b  ALL available episodes of the training unit (main: all exact replicates; c1: both seeds), each one a sample.
Test rows = every evaluation episode of the test units (identical for a and b). Hyper-parameters: inner 4-fold over the
training units of every task (rng([R, task, f, 777])), criterion = same-task AUROC on the inner held-out units (pairs inside
task and inner fold) with the labels of the training signal; one configuration per model shared by all tasks. The inner
out-of-fold scores of the chosen configuration give the start-gate thresholds (budgets 10 % / 5 % refused successes among
the training rows). Asserted: no test unit is a training unit or an inner-CV unit.
Models (score = predicted failure risk)
  M0   task failure rate of the training rows.
  M1   k-NN within task on F-pose (z-scored on training rows; constant columns dropped); without F-plan: k nearest
       training UNITS (unit distance = min over its rows), score = pooled failure rate of their rows; with F-plan: k
       nearest training rows. k in {3, 5, 10, 20}.
  M2   L2 logistic regression within task on F-pose, C in {0.01, 0.1, 1, 10}.
  M3   RBF kernel ridge within task on F-pose (y centred by the training rate), alpha in {0.1, 1, 10}, gamma = g / n_feat,
       g in {0.3, 1, 3}.
  M4w  within task: PCA (centred, whitened) of F-hidden fitted on the unique training units, d in {2, 5, 10, 20}
       (<= n_units - 1), L2 logistic regression, C in {0.01, 0.1, 1}.
  M4p  pooled: F-hidden z-scored within task (scaler of the task's training units), PCA pooled over all training units
       (d in {5, 10, 20, 50}, whitened), + task one-hot, L2 logistic regression, C in {0.01, 0.1, 1}.
  M5   pooled HistGradientBoosting on [task one-hot, generic F-pose (NaN where undefined), PCA(F-hidden) as in M4p,
       F-plan]; max_depth in {2, 3}, max_iter in {100, 300}, d in {5, 10}; lr 0.05, min_samples_leaf 20, l2 1.0.
  '+plan' / '-plan' variants: F-plan (z-scored within task for M1-M4) added to M1-M4, removed from M5.
  M6   per outer fold and signal: the family among M1, M2, M3, M4w, M4p, M5 with the best inner-CV AUROC; M6 = its
       base variant, M6t = the same family with F-plan toggled (added to M1-M4, removed from M5).
Sanity: SH_<model> = the same model trained on labels shuffled between initial states inside a task (training units only:
unit u gets the episodes/labels of unit pi(u), features stay those of u).
Out: results/pre/<setting>/preds_seed<R>.npz + preds_seed<R>.json (configs, inner scores, M6 choices).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pre_common as PC  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import rankdata  # noqa: E402
from sklearn.decomposition import PCA  # noqa: E402
from sklearn.ensemble import HistGradientBoostingClassifier  # noqa: E402
from sklearn.exceptions import ConvergenceWarning  # noqa: E402
from sklearn.kernel_ridge import KernelRidge  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402

warnings.filterwarnings("ignore", category=ConvergenceWarning)


# ------------------------------------------------------------------------------------------------ data
class Data:
    def __init__(self, setting):
        ep = pd.read_csv(PC.OUT / "episodes.csv")
        z = np.load(PC.OUT / "features.npz", allow_pickle=False)
        names = json.loads((PC.OUT / "feature_names.json").read_text())
        assert list(z["keys"]) == list(ep.key)
        if setting == "main":
            m = (ep.bench == "libero_10") & (ep.in_E == 1)
        elif setting == "c1":
            m = ep.campaign == 1
        else:
            raise ValueError(setting)
        idx = np.flatnonzero(m.values)
        self.df = ep.iloc[idx].reset_index(drop=True)
        self.setting = setting
        self.tasks = sorted(self.df.task.unique())
        self.tix = {t: i for i, t in enumerate(self.tasks)}
        self.task = np.array([self.tix[t] for t in self.df.task])
        self.units = sorted(set(zip(self.df.task, self.df.init)), key=lambda x: (self.tix[x[0]], x[1]))
        self.uix = {u: i for i, u in enumerate(self.units)}
        self.unit = np.array([self.uix[(t, i)] for t, i in zip(self.df.task, self.df.init)])
        self.unit_task = np.array([self.tix[t] for t, _ in self.units])
        self.y = self.df.fail.values.astype(float)
        self.seed = self.df.seed.values
        self.hidden = z["hidden"][idx].astype(np.float32)
        self.plan = z["plan"][idx].astype(np.float64)
        self.generic = z["generic"][idx].astype(np.float64)
        po = z["pose_off"]
        pf = z["pose_flat"]
        self.plan_names = names["plan"]
        self.generic_names = names["generic"]
        # within-task F-pose = per-task scene vector + the generic features defined for the task
        self.pose = [None] * len(idx)
        self.pose_names = {}
        for t in self.tasks:
            rows = np.flatnonzero(self.task == self.tix[t])
            gdef = np.isfinite(self.generic[rows]).all(0)
            self.pose_names[t] = names["pose"][t] + [n for n, d in zip(self.generic_names, gdef) if d]
            for r in rows:
                k = idx[r]
                self.pose[r] = np.concatenate([pf[po[k]:po[k + 1]], self.generic[r, gdef]])
        assert np.isfinite(self.plan).all()
        # seed-0 representative row of every unit
        self.rep_row = np.full(len(self.units), -1)
        for r in np.flatnonzero(self.seed == 0):
            self.rep_row[self.unit[r]] = r
        assert (self.rep_row >= 0).all(), "every unit needs its seed-0 episode"

    def folds(self, R):
        """unit -> outer fold (0..4), 10 units per fold inside every task."""
        f = np.full(len(self.units), -1)
        for t in range(len(self.tasks)):
            us = np.flatnonzero(self.unit_task == t)
            assert len(us) == 50, (self.tasks[t], len(us))
            perm = np.random.default_rng([R, t]).permutation(len(us))
            f[us[perm]] = np.arange(len(us)) % PC.N_FOLD
        return f


def rows_set(D, rows, f=None, p=None, unit=None, y=None):
    rows = np.asarray(rows)
    return dict(rows=rows, f=rows if f is None else np.asarray(f), p=rows if p is None else np.asarray(p),
                unit=D.unit[rows] if unit is None else np.asarray(unit), y=D.y[rows] if y is None else np.asarray(y),
                task=D.task[rows])


def subset(S, m):
    return {k: v[m] for k, v in S.items()}


def training_rows(D, train_units, signal, shuffle_rng=None):
    tu = np.zeros(len(D.units), bool)
    tu[train_units] = True
    if shuffle_rng is None:
        m = tu[D.unit] & ((D.seed == 0) if signal == "a" else True)
        return rows_set(D, np.flatnonzero(m))
    # labels shuffled between units inside a task: unit u receives the rows (labels) of pi(u), features of u
    rows, f, unit = [], [], []
    for t in range(len(D.tasks)):
        us = np.array([u for u in train_units if D.unit_task[u] == t])
        pi = us[shuffle_rng.permutation(len(us))]
        for u, v in zip(us, pi):
            src = np.flatnonzero((D.unit == v) & ((D.seed == 0) if signal == "a" else True))
            rows += list(src)
            unit += [u] * len(src)
            # pose / hidden of unit u: its row with the same seed if present, else its seed-0 row
            for s in src:
                same = np.flatnonzero((D.unit == u) & (D.seed == D.seed[s]))
                f.append(same[0] if len(same) else D.rep_row[u])
    rows = np.array(rows)
    return rows_set(D, rows, f=np.array(f), p=rows, unit=np.array(unit))


# ------------------------------------------------------------------------------------------------ metric
def same_task_auc(score, y, task, block):
    num = den = 0.0
    key = task.astype(np.int64) * 1000 + block.astype(np.int64)
    for k in np.unique(key):
        m = key == k
        yy = y[m]
        n1 = int((yy > 0.5).sum())
        n0 = int(len(yy) - n1)
        if n1 == 0 or n0 == 0:
            continue
        r = rankdata(score[m])
        num += r[yy > 0.5].sum() - n1 * (n1 + 1) / 2
        den += n1 * n0
    return num / den if den else np.nan


# ------------------------------------------------------------------------------------------------ features
def zfit(X):
    mu = X.mean(0)
    sd = X.std(0)
    keep = sd > 1e-9
    return mu, np.where(keep, sd, 1.0), keep


def zapply(X, st):
    mu, sd, keep = st
    return ((X - mu) / sd)[:, keep]


def pose_mat(D, S):
    return np.stack([D.pose[i] for i in S["f"]]) if len(S["f"]) else np.zeros((0, 0))


# ------------------------------------------------------------------------------------------------ families
GRIDS = {
    "M1": [dict(k=k) for k in [3, 5, 10, 20]],
    "M2": [dict(C=c) for c in [0.01, 0.1, 1.0, 10.0]],
    "M3": [dict(alpha=a, g=g) for a in [0.1, 1.0, 10.0] for g in [0.3, 1.0, 3.0]],
    "M4w": [dict(d=d, C=c) for d in [2, 5, 10, 20] for c in [0.01, 0.1, 1.0]],
    "M4p": [dict(d=d, C=c) for d in [5, 10, 20, 50] for c in [0.01, 0.1, 1.0]],
    "M5": [dict(depth=dp, iters=it, d=d) for dp in [2, 3] for it in [100, 300] for d in [5, 10]],
}


def lr_fit_predict(X, y, Xt, C):
    if len(np.unique(y)) < 2:
        return np.full(len(Xt), float(y.mean()))
    m = LogisticRegression(C=C, max_iter=3000).fit(X, y)
    return m.predict_proba(Xt)[:, 1]


def within_task(D, tr, te, plan, fit_task):
    """Loop over tasks; fit_task(Xtr, ytr, Str, Xte, Ste) -> {cfg_i: scores}. Features: F-pose (+ F-plan) z-scored."""
    out = None
    for t in np.unique(te["task"]):
        a, b = subset(tr, tr["task"] == t), subset(te, te["task"] == t)
        if not len(b["rows"]):
            continue
        Xa, Xb = pose_mat(D, a), pose_mat(D, b)
        if plan:
            Xa = np.hstack([Xa, D.plan[a["p"]]])
            Xb = np.hstack([Xb, D.plan[b["p"]]])
        st = zfit(Xa)
        res = fit_task(zapply(Xa, st), a["y"], a, zapply(Xb, st), b)
        if out is None:
            out = {c: np.full(len(te["rows"]), np.nan) for c in res}
        mt = te["task"] == t
        for c, s in res.items():
            out[c][mt] = s
    return out


def fam_M1(D, tr, te, plan, grid):
    def fit(Xa, ya, a, Xb, b):
        dist = np.linalg.norm(Xb[:, None, :] - Xa[None, :, :], axis=2) if Xa.shape[1] else np.zeros((len(Xb), len(Xa)))
        res = {}
        if not plan:
            us = np.unique(a["unit"])
            ud = np.stack([dist[:, a["unit"] == u].min(1) for u in us], 1)
            uf = np.array([ya[a["unit"] == u].sum() for u in us])
            un = np.array([(a["unit"] == u).sum() for u in us], float)
            order = np.argsort(ud, axis=1, kind="stable")
            for i, c in enumerate(grid):
                o = order[:, :c["k"]]
                res[i] = uf[o].sum(1) / un[o].sum(1)
        else:
            order = np.argsort(dist, axis=1, kind="stable")
            for i, c in enumerate(grid):
                res[i] = ya[order[:, :c["k"]]].mean(1)
        return res
    return within_task(D, tr, te, plan, fit)


def fam_M2(D, tr, te, plan, grid):
    def fit(Xa, ya, a, Xb, b):
        return {i: lr_fit_predict(Xa, ya, Xb, c["C"]) for i, c in enumerate(grid)}
    return within_task(D, tr, te, plan, fit)


def fam_M3(D, tr, te, plan, grid):
    def fit(Xa, ya, a, Xb, b):
        mu = ya.mean()
        res = {}
        for i, c in enumerate(grid):
            if len(np.unique(ya)) < 2 or Xa.shape[1] == 0:
                res[i] = np.full(len(Xb), mu)
                continue
            m = KernelRidge(kernel="rbf", alpha=c["alpha"], gamma=c["g"] / Xa.shape[1]).fit(Xa, ya - mu)
            res[i] = m.predict(Xb) + mu
        return res
    return within_task(D, tr, te, plan, fit)


def fam_M4w(D, tr, te, plan, grid):
    out = None
    for t in np.unique(te["task"]):
        a, b = subset(tr, tr["task"] == t), subset(te, te["task"] == t)
        if not len(b["rows"]):
            continue
        # PCA on the unique training units (F-hidden identical among exact replicates; c1 shifted twins: first row)
        _, first = np.unique(a["unit"], return_index=True)
        Hu = D.hidden[a["f"][first]].astype(np.float64)
        dmax = min(max(c["d"] for c in grid), len(first) - 1)
        pca = PCA(n_components=dmax, whiten=True, svd_solver="full").fit(Hu)
        Za, Zb = pca.transform(D.hidden[a["f"]].astype(np.float64)), pca.transform(D.hidden[b["f"]].astype(np.float64))
        if plan:
            st = zfit(D.plan[a["p"]])
            Pa, Pb = zapply(D.plan[a["p"]], st), zapply(D.plan[b["p"]], st)
        res = {}
        for i, c in enumerate(grid):
            d = min(c["d"], dmax)
            Xa, Xb = Za[:, :d], Zb[:, :d]
            if plan:
                Xa, Xb = np.hstack([Xa, Pa]), np.hstack([Xb, Pb])
            res[i] = lr_fit_predict(Xa, a["y"], Xb, c["C"])
        if out is None:
            out = {c: np.full(len(te["rows"]), np.nan) for c in res}
        mt = te["task"] == t
        for c, s in res.items():
            out[c][mt] = s
    return out


def pooled_hidden(D, tr, te, dmax):
    """F-hidden z-scored within task (scaler fitted on the task's unique training units), PCA pooled over all unique
    training units, whitened. Returns (Za, Zb)."""
    Ha = np.zeros((len(tr["rows"]), D.hidden.shape[1]))
    Hb = np.zeros((len(te["rows"]), D.hidden.shape[1]))
    U = []
    for t in np.unique(tr["task"]):
        ma, mb = tr["task"] == t, te["task"] == t
        _, first = np.unique(tr["unit"][ma], return_index=True)
        Hu = D.hidden[tr["f"][ma][first]].astype(np.float64)
        mu, sd = Hu.mean(0), Hu.std(0)
        sd = np.where(sd > 1e-6, sd, 1.0)
        Ha[ma] = (D.hidden[tr["f"][ma]] - mu) / sd
        Hb[mb] = (D.hidden[te["f"][mb]] - mu) / sd
        U.append((Hu - mu) / sd)
    U = np.vstack(U)
    pca = PCA(n_components=min(dmax, len(U) - 1), whiten=True, svd_solver="randomized", random_state=0).fit(U)
    return pca.transform(Ha), pca.transform(Hb)


def onehot(D, task):
    O = np.zeros((len(task), len(D.tasks)))
    O[np.arange(len(task)), task] = 1.0
    return O


def plan_within_task(D, tr, te):
    Pa = np.zeros((len(tr["rows"]), D.plan.shape[1]))
    Pb = np.zeros((len(te["rows"]), D.plan.shape[1]))
    for t in np.unique(tr["task"]):
        ma, mb = tr["task"] == t, te["task"] == t
        X = D.plan[tr["p"][ma]]
        mu, sd = X.mean(0), X.std(0)
        sd = np.where(sd > 1e-12, sd, 1.0)
        Pa[ma] = (X - mu) / sd
        Pb[mb] = (D.plan[te["p"][mb]] - mu) / sd
    return Pa, Pb


def fam_M4p(D, tr, te, plan, grid):
    dmax = max(c["d"] for c in grid)
    Za, Zb = pooled_hidden(D, tr, te, dmax)
    Oa, Ob = onehot(D, tr["task"]), onehot(D, te["task"])
    if plan:
        Pa, Pb = plan_within_task(D, tr, te)
    res = {}
    for i, c in enumerate(grid):
        d = min(c["d"], Za.shape[1])
        Xa, Xb = np.hstack([Oa, Za[:, :d]]), np.hstack([Ob, Zb[:, :d]])
        if plan:
            Xa, Xb = np.hstack([Xa, Pa]), np.hstack([Xb, Pb])
        res[i] = lr_fit_predict(Xa, tr["y"], Xb, c["C"])
    return res


def fam_M5(D, tr, te, plan, grid):
    dmax = max(c["d"] for c in grid)
    Za, Zb = pooled_hidden(D, tr, te, dmax)
    base_a = [onehot(D, tr["task"]), D.generic[tr["f"]]]
    base_b = [onehot(D, te["task"]), D.generic[te["f"]]]
    if plan:
        base_a.append(D.plan[tr["p"]])
        base_b.append(D.plan[te["p"]])
    res = {}
    for i, c in enumerate(grid):
        Xa = np.hstack(base_a + [Za[:, :c["d"]]])
        Xb = np.hstack(base_b + [Zb[:, :c["d"]]])
        if len(np.unique(tr["y"])) < 2:
            res[i] = np.full(len(Xb), tr["y"].mean())
            continue
        m = HistGradientBoostingClassifier(max_depth=c["depth"], max_iter=c["iters"], learning_rate=0.05,
                                           min_samples_leaf=20, l2_regularization=1.0, early_stopping=False,
                                           random_state=0).fit(Xa, tr["y"])
        res[i] = m.predict_proba(Xb)[:, 1]
    return res


ROUND = 10   # scores rounded to 1e-10: identical feature rows can differ by ~1e-16 after BLAS (spurious non-ties)
FAM = {"M1": fam_M1, "M2": fam_M2, "M3": fam_M3, "M4w": fam_M4w, "M4p": fam_M4p, "M5": fam_M5}
BASE_PLAN = {"M1": False, "M2": False, "M3": False, "M4w": False, "M4p": False, "M5": True}


def m0(D, tr, te):
    rate = {t: tr["y"][tr["task"] == t].mean() for t in np.unique(tr["task"])}
    return np.array([rate[t] for t in te["task"]])


def thresholds(oof, y, budgets):
    """Smallest threshold c (refuse if score >= c) with refused successes among the training rows <= budget."""
    s = oof[y < 0.5]
    cand = np.unique(oof)
    out = []
    for B in budgets:
        ok = [c for c in cand if (s >= c).mean() <= B]
        out.append(float(min(ok)) if ok else np.inf)
    return out


def nested(D, fam, plan, tr, te, inner_fold_of_unit):
    """Inner CV over the training units -> best config, its OOF scores (for thresholds), refit, test scores."""
    grid = GRIDS[fam]
    infold = inner_fold_of_unit[tr["unit"]]
    assert (infold >= 0).all()
    oof = np.full((len(grid), len(tr["rows"])), np.nan)
    for k in range(PC.N_INNER):
        a, b = subset(tr, infold != k), subset(tr, infold == k)
        assert not set(a["unit"]) & set(b["unit"])
        res = FAM[fam](D, a, b, plan, grid)
        for i in range(len(grid)):
            oof[i, infold == k] = res[i]
    assert np.isfinite(oof).all(), fam
    oof = np.round(oof, ROUND)
    sc = np.array([same_task_auc(oof[i], tr["y"], tr["task"], infold) for i in range(len(grid))])
    best = int(np.nanargmax(np.where(np.isfinite(sc), sc, -1)))
    full = np.round(FAM[fam](D, tr, te, plan, [grid[best]])[0], ROUND)
    assert np.isfinite(full).all(), fam
    return dict(score=full, cfg=grid[best], inner=float(sc[best]), inner_all=[float(x) for x in sc],
                thr=thresholds(oof[best], tr["y"], PC.BUDGETS))


def nested_m0(D, tr, te, inner_fold_of_unit):
    infold = inner_fold_of_unit[tr["unit"]]
    oof = np.full(len(tr["rows"]), np.nan)
    for k in range(PC.N_INNER):
        oof[infold == k] = m0(D, subset(tr, infold != k), subset(tr, infold == k))
    return dict(score=m0(D, tr, te), cfg={}, inner=float(same_task_auc(oof, tr["y"], tr["task"], infold)),
                thr=thresholds(oof, tr["y"], PC.BUDGETS))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--setting", required=True, choices=["main", "c1"])
    ap.add_argument("--fold-seed", type=int, required=True)
    ap.add_argument("--families", default="M1,M2,M3,M4w,M4p,M5")
    a = ap.parse_args()
    t0 = time.time()
    D = Data(a.setting)
    R = a.fold_seed
    fold = D.folds(R)
    fams = a.families.split(",")
    N = len(D.y)
    variants = ["M0"] + [f + ("" if not BASE_PLAN[f] else "") for f in fams] + \
               [f + ("+plan" if not BASE_PLAN[f] else "-plan") for f in fams] + ["M6", "M6t"] + \
               ["SH_M2", "SH_M4w", "SH_M5-plan"]
    preds = {s: {v: np.full(N, np.nan) for v in variants} for s in "ab"}
    thr = {s: {v: np.full((N, len(PC.BUDGETS)), np.nan) for v in variants} for s in "ab"}
    info = {s: {v: [] for v in variants} for s in "ab"}
    for f in range(PC.N_FOLD):
        test_units = np.flatnonzero(fold == f)
        train_units = np.flatnonzero(fold != f)
        assert not set(test_units) & set(train_units)
        te = rows_set(D, np.flatnonzero(np.isin(D.unit, test_units)))
        # inner folds of the training units, inside every task
        inner = np.full(len(D.units), -1)
        for t in range(len(D.tasks)):
            us = np.array([u for u in train_units if D.unit_task[u] == t])
            perm = np.random.default_rng([R, t, f, 777]).permutation(len(us))
            inner[us[perm]] = np.arange(len(us)) % PC.N_INNER
        assert (inner[test_units] == -1).all()
        for s in "ab":
            tr = training_rows(D, train_units, s)
            assert not set(tr["unit"]) & set(test_units), "test unit in training"
            assert not set(D.unit[tr["rows"]]) & set(test_units)
            mt = te["rows"]

            def put(v, r):
                preds[s][v][mt] = r["score"]
                thr[s][v][mt] = r["thr"]
                info[s][v].append(dict(fold=f, cfg=r["cfg"], inner=r["inner"], inner_all=r.get("inner_all"),
                                       thr=r["thr"], n_train_rows=int(len(tr["rows"])),
                                       n_train_fail=int(tr["y"].sum())))
            put("M0", nested_m0(D, tr, te, inner))
            res = {}
            for fam in fams:
                for pl in [BASE_PLAN[fam], not BASE_PLAN[fam]]:
                    v = fam if pl == BASE_PLAN[fam] else fam + ("+plan" if pl else "-plan")
                    res[v] = nested(D, fam, pl, tr, te, inner)
                    put(v, res[v])
            best = max(fams, key=lambda x: res[x]["inner"])
            tog = best + ("+plan" if not BASE_PLAN[best] else "-plan")
            put("M6", res[best])
            info[s]["M6"][-1]["family"] = best
            put("M6t", res[tog])
            info[s]["M6t"][-1]["family"] = tog
            # shuffled-label sanity (labels permuted between training units inside each task)
            for v, fam, pl in [("SH_M2", "M2", False), ("SH_M4w", "M4w", False), ("SH_M5-plan", "M5", False)]:
                trs = training_rows(D, train_units, s, shuffle_rng=np.random.default_rng([R, f, 999, ord(s)]))
                assert not set(trs["unit"]) & set(test_units)
                put(v, nested(D, fam, pl, trs, te, inner))
        print(f"[{time.strftime('%H:%M:%S')}] {a.setting} R={R} fold {f} done ({time.time() - t0:.0f}s)", flush=True)
    for s in "ab":
        for v in variants:
            assert np.isfinite(preds[s][v]).all(), (s, v)
    od = PC.OUT / a.setting
    od.mkdir(parents=True, exist_ok=True)
    arr = {}
    for s in "ab":
        for v in variants:
            arr[f"pred__{s}__{v}"] = preds[s][v]
            arr[f"thr__{s}__{v}"] = thr[s][v]
    arr["fold"] = fold[D.unit]
    arr["keys"] = np.array(D.df.key, dtype=str)
    tmp = od / f"preds_seed{R}.tmp.npz"
    np.savez(tmp, **arr)
    tmp.replace(od / f"preds_seed{R}.npz")
    PC.atomic_write_text(od / f"preds_seed{R}.json", json.dumps(dict(setting=a.setting, fold_seed=R, n_rows=N,
                                                                     n_units=len(D.units), info=info,
                                                                     seconds=time.time() - t0), indent=1))
    print(f"[{time.strftime('%H:%M:%S')}] {a.setting} R={R} done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
