"""[exp-E3] Metrics of the own-rollout screening panel. Definitions are the audited ones (checked numerically by
scripts/e3_verify.py against cv_lib / rep_analysis / rep_decomp on the same data):

* window / cut: c = min(L, max(1, ceil(q T_g))), T_g = the suite's step limit in policy calls (cohort T_g of the own
  audit); episode score = max of the per-call score over calls 0..c-1 (running max).
* same-task (RUN) AUROC at q: pairs of a failure and a success of the SAME task, the success at risk (L >= uncapped
  cut), ties 0.5, formed inside one unit (an inner held-out part = one fitted model) and aggregated over units by
  pair counts (cv_lib.fold_stats convention). Pooled ('paper') AUROC: all failure-success pairs of a unit, window
  q = .25, no at-risk restriction.
* scene-level pair sums: for every (unit, task) the (G x G) matrices U, N of at-risk failure-success pairs by the
  scenes of the two episodes; same-task = all entries, matched pairs / within-scene = diagonal, between-scene =
  off-diagonal (rep_decomp contrasts a, b, c). Bootstrap (rep_common.boot_weights): 'scene' = scenes resampled within
  task, pair (g, h != g) weighted w_g w_h, within-scene pair w_g (rep_decomp convention); 'task' = tasks resampled,
  weight m_t. Differences (variant - reference) are taken inside every replicate (paired).
* alarms: alpha = 0.15, tau = fcp_tau of one half's success window maxima (q = .25), alarms on the other half (both
  directions, inside one part); per-task false-alarm rate pooled; spread = sd (ddof 1) over tasks with >= 5
  successes, worst = max (M0 panel convention).
* decision value: src/method_own/decision.py (opv v2 rules, copied from src/method/panel_v2.py).
"""
from __future__ import annotations

import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

RUN = Path(__file__).resolve().parents[2]
for _p in [str(RUN / "scripts"), str(RUN / "third_party/actprobe")]:
    if _p not in sys.path:
        sys.path.insert(0, _p)
from lib_shared.metrics import fcp_tau  # noqa: E402  (the repo's split-conformal threshold)
import rep_common as RC  # noqa: E402  (boot_weights; no side effects)

N_BOOT = 2000
BOOT_SEED = 20261118
QS = (0.25, 0.50)


def cut(eps, q):
    L = np.array([e["length"] for e in eps])
    raw = np.array([max(1, math.ceil(q * e["limit_calls"])) for e in eps])
    return np.minimum(raw, L), raw


def window(scores, c):
    return np.array([float(np.max(s[:k])) for s, k in zip(scores, c)])


def u_pairs(v, y):
    nf = int(y.sum())
    ns = len(y) - nf
    if nf == 0 or ns == 0:
        return 0.0, 0
    r = rankdata(v)
    return float(r[y == 1].sum() - nf * (nf + 1) / 2), nf * ns


def cmp(a, b):
    d = a[:, None] - b[None, :]
    return np.where(d > 0, 1.0, np.where(d == 0, 0.5, 0.0))


# ------------------------------------------------------------------------------------------- pair sums
def pair_sums(units, q):
    """units: list of (scores list, eps list). Returns list of blocks dict(task, scenes, U, N) (one per unit x task)
    with scene-level at-risk FS pair sums, plus pooled (paper) U / P over the units."""
    blocks = []
    up = pp = 0.0
    for sc, eps in units:
        y = np.array([int(e["label"]) for e in eps])
        L = np.array([e["length"] for e in eps])
        c, raw = cut(eps, q)
        v = window(sc, c)
        if q == 0.25:
            u, p = u_pairs(v, y)
            up += u
            pp += p
        risk = L >= raw
        tasks = np.array([e["task"] for e in eps])
        scn = np.array([e["scene"] for e in eps])
        for t in sorted(set(tasks)):
            m = tasks == t
            F = np.flatnonzero(m & (y == 1))
            S = np.flatnonzero(m & (y == 0) & risk)
            if not len(F) or not len(S):
                continue
            scenes = sorted(set(scn[F]) | set(scn[S]))
            ix = {g: j for j, g in enumerate(scenes)}
            gF = np.array([ix[g] for g in scn[F]])
            gS = np.array([ix[g] for g in scn[S]])
            M = cmp(v[F], v[S])
            G = len(scenes)
            U = np.zeros((G, G))
            N = np.zeros((G, G))
            np.add.at(U, (gF[:, None], gS[None, :]), M)
            np.add.at(N, (gF[:, None], gS[None, :]), 1.0)
            blocks.append(dict(task=t, scenes=scenes, U=U, N=N))
    return blocks, (up, pp)


def _contrast(U, N, which):
    if which == "all":
        return U, N
    eye = np.eye(len(U))
    if which == "within":
        return U * eye, N * eye
    return U * (1 - eye), N * (1 - eye)


class Boot:
    """Shared bootstrap draws: scenes within task and tasks, over a fixed list of (task, scene) units."""

    def __init__(self, scene_task, n_boot=N_BOOT, seed=BOOT_SEED):
        # scenes ordered as (task, init) tuples = rep_analysis.Data.inits order (same draws as the rep pipeline)
        self.scenes = sorted(scene_task, key=lambda g: (g.rsplit("|init", 1)[0], int(g.rsplit("|init", 1)[1])))
        self.six = {g: j for j, g in enumerate(self.scenes)}
        tasks = sorted(set(scene_task.values()))
        self.tix = {t: j for j, t in enumerate(tasks)}
        gt = np.array([self.tix[scene_task[g]] for g in self.scenes])
        W = RC.boot_weights(gt, n_boot, seed)
        self.Wi, self.Wt = W["init"], W["task"]
        self.B = n_boot


def stat(blocks, which, boot=None):
    """Point (%), pairs, and bootstrap arrays (%) of one contrast ('all' = same-task, 'within' = matched pairs inside a
    scene, 'between')."""
    num = den = 0.0
    B = boot.B if boot else 0
    ni, di, nt, dt = (np.zeros(B) for _ in range(4))
    per_task = defaultdict(lambda: [0.0, 0.0])
    for bl in blocks:
        U, N = _contrast(bl["U"], bl["N"], which)
        u, n = U.sum(), N.sum()
        if n == 0:
            continue
        num += u
        den += n
        per_task[bl["task"]][0] += u
        per_task[bl["task"]][1] += n
        if boot:
            gi = np.array([boot.six[g] for g in bl["scenes"]])
            W = boot.Wi[:, gi]
            dU, dN = np.diag(U), np.diag(N)
            Uo, No = U - np.diag(dU), N - np.diag(dN)
            ni += W @ dU + ((W @ Uo) * W).sum(1)
            di += W @ dN + ((W @ No) * W).sum(1)
            mt = boot.Wt[:, gi[0]]
            nt += mt * u
            dt += mt * n
    out = dict(value=100 * num / den if den else math.nan, pairs=int(den), per_task=dict(per_task))
    if boot:
        with np.errstate(invalid="ignore", divide="ignore"):
            out["boot_scene"] = 100 * ni / di
            out["boot_task"] = 100 * nt / dt
    return out


def interval(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return (float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))) if len(x) else (math.nan, math.nan)


# ---------------------------------------------------------------------------------------------- alarms
def alarms(half_pairs, alpha=0.15, q=0.25, min_succ=5):
    """half_pairs: list of ((cal_scores, cal_eps), (tgt_scores, tgt_eps)) inside one part."""
    per_task = defaultdict(lambda: [0, 0])
    tot = dict(fa=0, ns=0, ta=0, nf=0)
    for (cs, ce), (ts, te) in half_pairs:
        cv = window(cs, cut(ce, q)[0])
        cy = np.array([int(e["label"]) for e in ce])
        if not (cy == 0).any():
            continue
        tau = fcp_tau(cv[cy == 0], alpha)
        tv = window(ts, cut(te, q)[0])
        for e, v in zip(te, tv):
            a = int(v >= tau)
            if e["label"] == 0:
                per_task[e["task"]][0] += 1
                per_task[e["task"]][1] += a
                tot["ns"] += 1
                tot["fa"] += a
            else:
                tot["nf"] += 1
                tot["ta"] += a
    fars = [a / n for n, a in per_task.values() if n >= min_succ]
    return dict(far_sd=100 * float(np.std(fars, ddof=1)) if len(fars) > 1 else math.nan,
                far_max=100 * float(np.max(fars)) if fars else math.nan, n_tasks_far=len(fars),
                fpr=100 * tot["fa"] / max(tot["ns"], 1), tpr=100 * tot["ta"] / max(tot["nf"], 1))
