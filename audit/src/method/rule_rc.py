"""[exp-M0] Risk-controlled decision rule (D4, `rule_rc`) on development protocol v3.

Rule family (opv v2 machinery, src/method/panel_v2._setting): task gate (c) + per-task timer + alarm on the evidence
whose threshold may fall with time: alarm at the first call t with  z_t >= a - b * t / m_g  (z = evidence centred /
scaled per inner part, label-free; m_g = median success length of the task in the train-role half, >= 5 successes,
else pooled; unseen: pooled), i.e. z_t + b * t / m_g >= a, b in BETAS (b >= 0; b = 0 is the fixed threshold).
a comes from the conformal level alpha of the opv grid (tau calibrated on the val-role half's successes).
Selection on the val-role half (leave-one-out for calibration successes), maximising failing-attempt time saved:
  mode 'plain' : val successes lost <= B (the selection used so far);
  mode 'crc'   : conformal-risk-control correction (k + 1) / (n + 1) <= B (k successes lost of n on the selection
                 half; guarantees the expected loss on exchangeable new episodes <= B for a FIXED parameter; with
                 selection over a grid it is a correction, not a proof);
  mode 'cp'    : the one-sided Clopper-Pearson upper bound (level 1 - DELTA) of the val successes-lost rate <= B
                 (stricter, high-probability version).
Evaluated on the other half, both directions, counts summed; per-task counts kept for the task-level bootstrap.
"""
import math
from collections import defaultdict

import numpy as np
from scipy.stats import beta as beta_dist

from . import panel_v2 as P

A2, M = P.A2, P.M
INF = math.inf
BETAS = [0.0, 0.25, 0.5, 1.0, 2.0, 4.0]
DELTA = 0.10


def cp_upper(k, n, delta=DELTA):
    if n == 0:
        return 1.0
    if k >= n:
        return 1.0
    return float(beta_dist.ppf(1 - delta, k + 1, n - k))


def _rows(S, rule):
    det, wg, wt, wd = M.rule_spec(rule)
    out = []
    for spec, fa in A2.grid(rule, det, "det", "global", S.cuts, wg, wt, wd):
        tot, kk = S.evaluate(spec)
        v = tot["val_loo"]
        out.append(dict(spec=spec, alpha=0.0 if fa is None else fa, k=kk, n_ld=v["n_succ_lost"], n_s=v["n_succ"],
                        v_lost=v["n_succ_lost"] / v["n_succ"] if v["n_succ"] else 1.0,
                        v_saved=v["fail_time_saved"] / v["fail_time_total"] if v["fail_time_total"] else 0.0,
                        n_active=(spec["da"] is not None) + (spec["ta"] is not None)))
    return out


def _feasible(r, B, mode):
    if mode == "plain":
        return r["v_lost"] <= B + 1e-12
    if mode == "crc":                      # conformal risk control: (n R_hat + 1) / (n + 1) <= B
        return (r["n_ld"] + 1) / (r["n_s"] + 1) <= B + 1e-12
    return cp_upper(r["n_ld"], r["n_s"]) <= B + 1e-12


def decide(b, prot, per_outer, with_det=True, betas=(None,), mode="plain", budgets=(0.05, 0.10)):
    """Returns {B: dict(dec, lost, params, task={task: [saved, fail_total, lost, n_succ]})}."""
    D = P.D
    E = {}
    rule = "gate+X_global OR timer" if with_det else "gate+timer"
    agg = {B: defaultdict(lambda: np.zeros(4)) for B in budgets}
    params = {B: [] for B in budgets}
    if with_det:
        per_outer = P.normalise(b, prot, per_outer)
    for k in sorted(per_outer if with_det else D.OUTER):
        A, Bh = D.halves(b, prot, k)
        ids = A + Bh
        for e in P._rec(b, ids):
            E[e["audit_id"]] = e
        d = per_outer[k] if with_det else None
        for tr_h, te_h in ((A, Bh), (Bh, A)):
            unit = dict(name=f"o{k}", train=tr_h, val=tr_h, test=te_h)
            best = {B: None for B in budgets}
            for bb in (betas if with_det else (None,)):
                dets = {}
                if with_det:
                    ev = {i: d[i][1] for i in ids}
                    if bb is not None:
                        succ = [E[i] for i in tr_h if E[i]["label"] == 0]
                        pooled = float(np.median([e["length"] for e in succ]))
                        med = {}
                        for g in {E[i]["task_id"] for i in ids}:
                            Ls = [e["length"] for e in succ if e["task_id"] == g]
                            med[g] = float(np.median(Ls)) if (prot == "seen" and len(Ls) >= 5) else pooled
                        ev = {i: ev[i] + bb * np.arange(1, len(ev[i]) + 1) / med[E[i]["task_id"]] for i in ids}
                    dets = {"X": {f"o{k}": {"val": [ev[i] for i in tr_h], "test": [ev[i] for i in te_h]}}}
                S = P._setting(b, prot, [unit], E, dets)
                rows = _rows(S, rule)
                for B in budgets:
                    feas = [r for r in rows if _feasible(r, B, mode)]
                    if not feas:
                        cand = None
                    else:
                        cand = min(feas, key=lambda r: (-r["v_saved"], r["v_lost"], r["alpha"], r["k"], r["n_active"]))
                    if cand is not None and (best[B] is None or cand["v_saved"] > best[B][0]["v_saved"] + 1e-12):
                        best[B] = (cand, bb, S)
            for B in budgets:
                if best[B] is None:
                    a = np.full(len(te_h), INF)
                    params[B].append("none feasible -> never stop")
                else:
                    cand, bb, S = best[B]
                    a = S.test_episode_arrays(cand["spec"])
                    sp = cand["spec"]
                    params[B].append(f"c={'off' if sp['c'] == INF else round(sp['c'], 3)} det_a={sp['da']} timer_a={sp['ta']} b={bb}")
                for i, ai in zip(te_h, a):
                    e = E[i]
                    L = e["length"]
                    t = agg[B][e["task_id"]]
                    if e["label"] == 1:
                        t[0] += L - min(ai, L)
                        t[1] += L
                    else:
                        t[2] += int(ai <= L)
                        t[3] += 1
    out = {}
    for B in budgets:
        tot = sum(agg[B].values())
        out[B] = dict(dec=100 * tot[0] / tot[1] if tot[1] else float("nan"),
                      lost=100 * tot[2] / tot[3] if tot[3] else float("nan"),
                      params=params[B], task={g: v.tolist() for g, v in agg[B].items()})
    return out


def boot_pair(b, tv, tr):
    """Per-draw (Δ saved, Δ lost) of one setting, task-cluster resample with the panel's seeded draws."""
    tasks = sorted(set(tv) | set(tr))
    dr = P._draws(b, tasks)
    W = np.stack([np.bincount(dr[k], minlength=len(tasks)) for k in range(P.N_BOOT)]).astype(float)
    g = lambda t, j: np.array([t.get(x, [0, 0, 0, 0])[j] for x in tasks])  # noqa: E731
    with np.errstate(invalid="ignore", divide="ignore"):
        sv = 100 * (W @ g(tv, 0)) / (W @ g(tv, 1))
        sr = 100 * (W @ g(tr, 0)) / (W @ g(tr, 1))
        lv = 100 * (W @ g(tv, 2)) / (W @ g(tv, 3))
        lr = 100 * (W @ g(tr, 2)) / (W @ g(tr, 3))
    return sv - sr, lv - lr
