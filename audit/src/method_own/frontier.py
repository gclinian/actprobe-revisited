"""[exp-E3] Decision value by the FRONTIER definition of rule DR-M5 (predictions.tsv, commit 77e7529).

COPIED from scripts/m_frontier.py ([exp-M0]): candidates / totals / merge / frontier_points / curve / rule_curves
(the procedure itself unchanged), with the data roles of this harness:
  units     one per inner part j (one fitted model): direction 0 = selection on half A of every part, evaluation on
            half B; direction 1 = the reverse; held-out counts summed over directions (m_frontier dev mode roles).
  rules     'gate+X_global OR timer' (X = the variant's score) and 'gate+timer'; unseen protocol: the gate grid is
            {off} and the timer is pooled (decision.py settings = src/method/panel_v2 settings). No time-slope rule.
  frontier  budget B = 1 %, ..., 15 %: parameters chosen on the selection half (loss <= B, max failing time saved,
            m_frontier tie order), evaluated on the other half -> (realised loss, failing time saved); interpolated
            through (0, 0). Primary = mean vertical difference A - B over realised loss 3-12 % (grid 0.1); secondary
            = differences at 5 % and 10 %. Task-level bootstrap of the whole procedure (2,000 draws, parameter choice
            repeated in every draw on the re-weighted selection data; calibration quantities held at full-sample
            values, as m_frontier); the suite mean combines the suites' draws per draw index.
The alarm threshold tau is calibrated per unit (= per fitted model) by opv_analysis2, so no cross-model scaling is
needed (m_frontier additionally centres / scales per part, label-free; that is a no-op for per-unit thresholds up
to ties).
"""
from __future__ import annotations

import math
from collections import defaultdict

import numpy as np

from . import decision as DC

A2, V1 = DC.A2, DC.V1
INF = math.inf
BUDGETS = [b / 100 for b in range(1, 16)]
GRID = np.round(np.arange(3.0, 12.0001, 0.1), 4)


def candidates(S, rule, units, tasks, recd, tag):
    tix = {t: i for i, t in enumerate(tasks)}
    T = len(tasks)
    det, wg, wt, wd = DC.rule_spec(rule)
    VS, VL, TS, TL, keys, specs = [], [], [], [], [], []
    for spec, fa in A2.grid(rule, det, "det", "global", S.cuts, wg, wt, wd):
        vs, vl, ts, tl = np.zeros(T), np.zeros(T), np.zeros(T), np.zeros(T)
        for u in units:
            for split, s_arr, l_arr, ids in (("val_loo", vs, vl, u["val"]), ("test", ts, tl, u["test"])):
                a = S.aborts(spec, u["name"], split)
                for i, ai in zip(ids, a):
                    e = recd[i]
                    j = tix[e["task_id"]]
                    if e["label"] == 1:
                        s_arr[j] += e["length"] - min(ai, e["length"])
                    elif ai <= e["length"]:
                        l_arr[j] += 1
        VS.append(vs)
        VL.append(vl)
        TS.append(ts)
        TL.append(tl)
        keys.append((fa if fa is not None else 0.0, spec["c"] if spec["c"] != INF else 9.0,
                     (spec["da"] is not None) + (spec["ta"] is not None), tag if tag is not None else 0.0))
        specs.append((spec, tag))
    return dict(VS=np.array(VS), VL=np.array(VL), TS=np.array(TS), TL=np.array(TL), keys=keys, specs=specs)


def totals(units, tasks, recd):
    tix = {t: i for i, t in enumerate(tasks)}
    T = len(tasks)
    VF, VN, TF, TN = np.zeros(T), np.zeros(T), np.zeros(T), np.zeros(T)
    for u in units:
        for ids, F_, N_ in ((u["val"], VF, VN), (u["test"], TF, TN)):
            for i in ids:
                e = recd[i]
                if e["label"] == 1:
                    F_[tix[e["task_id"]]] += e["length"]
                else:
                    N_[tix[e["task_id"]]] += 1
    return dict(VF=VF, VN=VN, TF=TF, TN=TN)


def frontier_points(tab, tot, W):
    order = np.lexsort(np.array([[k[3] for k in tab["keys"]], [k[2] for k in tab["keys"]], [k[1] for k in tab["keys"]],
                                 [k[0] for k in tab["keys"]]]))
    rank = np.empty(len(order))
    rank[order] = np.arange(len(order))
    with np.errstate(invalid="ignore", divide="ignore"):
        vsav = (tab["VS"] @ W.T) / (W @ tot["VF"])[None, :]
        vlos = (tab["VL"] @ W.T) / (W @ tot["VN"])[None, :]
    tsav = tab["TS"] @ W.T
    tlos = tab["TL"] @ W.T
    TFw, TNw = W @ tot["TF"], W @ tot["TN"]
    vsav = np.nan_to_num(vsav)
    keyb = vsav - 1e-7 * vlos - 1e-12 * rank[:, None]
    outL = np.zeros((W.shape[0], len(BUDGETS)))
    outS = np.zeros_like(outL)
    d = np.arange(W.shape[0])
    for jb, B in enumerate(BUDGETS):
        k = np.where(vlos <= B + 1e-12, keyb, -np.inf)
        idx = k.argmax(0)
        none = ~np.isfinite(k[idx, d])
        outS[:, jb] = np.where(none, 0.0, tsav[idx, d])
        outL[:, jb] = np.where(none, 0.0, tlos[idx, d])
    return outL, outS, TFw, TNw


def curve(L, S):
    pts = defaultdict(list)
    pts[0.0].append(0.0)
    for l_, s_ in zip(L, S):
        pts[round(float(l_), 9)].append(float(s_))
    xs = np.array(sorted(pts))
    ys = np.array([np.mean(pts[x]) for x in xs])
    return np.interp(GRID, xs, ys), float(xs.max())


def rule_curves(dirs, W):
    Ls = Ss = Fs = Ns = 0
    for tab, tot in dirs:
        L_, S_, F_, N_ = frontier_points(tab, tot, W)
        Ls, Ss = Ls + L_, Ss + S_
        Fs, Ns = Fs + F_, Ns + N_
    with np.errstate(invalid="ignore", divide="ignore"):
        loss = 100 * Ls / Ns[:, None]
        saved = 100 * Ss / Fs[:, None]
    C = np.zeros((W.shape[0], len(GRID)))
    cov = np.zeros(W.shape[0])
    for d in range(W.shape[0]):
        C[d], cov[d] = curve(loss[d], saved[d])
    return C, cov, loss[0], saved[0]


def tables(prot, halves, rec, scores, with_det, tasks):
    """halves: list over parts of (A ids, B ids); returns [(tab, tot)] for the two directions."""
    rule = "gate+X_global OR timer" if with_det else "gate+timer"
    out = []
    for direction in (0, 1):
        units = []
        for j, (A, B) in enumerate(halves):
            sel, ev = (A, B) if direction == 0 else (B, A)
            units.append(dict(name=f"p{j}", train=sel, val=sel, test=ev))
        dets = {}
        if with_det:
            dets = {"X": {u["name"]: {"val": [scores[i] for i in u["val"]], "test": [scores[i] for i in u["test"]]}
                          for u in units}}
        S = DC._setting("e3", prot, units, rec, dets)
        out.append((candidates(S, rule, units, tasks, rec, None), totals(units, tasks, rec)))
    return out


def draws_matrix(n_tasks, seed, n_boot=2000):
    rng = np.random.default_rng(seed)
    dr = rng.integers(0, n_tasks, (n_boot, n_tasks))
    Wb = np.stack([np.bincount(d, minlength=n_tasks) for d in dr]).astype(float)
    return np.vstack([np.ones((1, n_tasks)), Wb])


def cell(prot, halves, rec, scores, ref_scores, with_det, seed):
    """Frontier of the variant's rule, of gate + timer + STAC-Single alarm (ref) and of gate + timer, on one suite /
    protocol. Returns curves (n_draws + 1, |GRID|) and the point summaries."""
    tasks = sorted({rec[i]["task_id"] for A, B in halves for i in A + B})
    W = draws_matrix(len(tasks), seed)
    Cv, cov_v, Lv, Sv = rule_curves(tables(prot, halves, rec, scores, with_det, tasks), W)
    Cr, cov_r, Lr, Sr = rule_curves(tables(prot, halves, rec, ref_scores, True, tasks), W)
    Cg, cov_g, Lg, Sg = rule_curves(tables(prot, halves, rec, None, False, tasks), W)
    return dict(Cv=Cv, Cr=Cr, Cg=Cg, coverage=(float(cov_v[0]), float(cov_r[0]), float(cov_g[0])),
                points_v=dict(loss=Lv.tolist(), saved=Sv.tolist()), points_r=dict(loss=Lr.tolist(), saved=Sr.tolist()))


def summary(Cv, Cr):
    """Primary (mean A - B over 3-12 %), at 5 % and at 10 %: point (draw 0) and percentile intervals over draws 1..N."""
    D = Cv - Cr
    prim = D.mean(1)
    i5, i10 = int(np.argmin(np.abs(GRID - 5.0))), int(np.argmin(np.abs(GRID - 10.0)))
    out = {}
    for k, v in (("primary", prim), ("at5", D[:, i5]), ("at10", D[:, i10])):
        x = v[1:][np.isfinite(v[1:])]
        out[k] = float(v[0])
        out[k + "_ci"] = (float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))) if len(x) else (math.nan, math.nan)
    out["level_mean"] = float(Cv[0].mean())
    return out
