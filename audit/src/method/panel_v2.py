"""[exp-M0] Panel of development protocol v2 (DR-M3).

Input per (setting, protocol): {outer fold k: {episode id: (score, evidence)}} with OUT-OF-FOLD scores of every
unlocked development episode of outer folds 0-2 (inner 3-fold cross-fitting, src/method/data_v2.py).
  paper / run25 / run50 : as v1 (cv_lib primitives), pairs formed inside each outer fold, T_g = longest unlocked
                          episode of the task; per-task U / pairs of run25 kept for the task-level bootstrap.
  (pairs for paper / run25 / run50 only inside one inner held-out part (k, j); evidence centred / scaled per
  inner part, label-free, before alarms and the decision rule -- see auroc() and normalise())
  far_sd / far_max      : alpha = 0.15, tau from one half's successes, alarms on the other half, both directions.
  dec10 / lost10, dec5 / lost5 : rule `gate + per-task timer + alarm` (opv v2 family). Roles per direction: the
                          half A plays train (gate rates, timer) AND val (thresholds and rule parameters, leave-one-out
                          for calibration successes incl. the timer), half B is evaluated; then B -> A; counts summed.
                          (Gate rates on A are in-sample for A's own val numbers; evaluation on B is clean.)
                          Unseen protocol: no gate; one pooled timer from the train-role successes.
  time term (option)    : evidence z = e / sd(e over the train-role half's steps) plus beta * t / m_g, m_g = median
                          success length of the task in the train-role half (>= 5 successes, else pooled; unseen:
                          pooled); beta in BETAS chosen together with the rule parameters on the val-role half.
Task-level statistics (per task: run25 U and pairs; decision saved / total failing time, lost / successes) are
returned for the paired task-level bootstrap (bootstrap_diff).
"""
import math
from collections import defaultdict

import numpy as np

from . import data_v2 as D
from . import metrics as M

CL, A2, V1 = M.CL, M.A2, M.V1
INF = math.inf
BETAS = [0.0, 0.25, 0.5, 1.0, 2.0, 4.0]
N_BOOT = 2000
BOOT_SEED = 20261124


def _rec(b, ids):
    E = D.episodes(b, ids)
    return [dict(audit_id=i, task_id=e["task_id"], label=e["label"], length=e["length"]) for i, e in zip(ids, E)]


def cut(eps, q, b):
    Tg = D.cohort_T_g(b)
    L = np.array([e["length"] for e in eps])
    raw = np.array([max(1, math.ceil(q * Tg[e["task_id"]])) for e in eps])
    return np.minimum(raw, L), raw


def units_of(b, prot, per_outer):
    """{(k, j): sorted ids}: the inner held-out parts (one fitted model each)."""
    out = {}
    for k, d in per_outer.items():
        fj, K = D.inner_folds(b, prot, k)
        for i in d:
            out.setdefault((k, fj[i]), []).append(i)
    return {u: sorted(v) for u, v in out.items()}


def auroc(b, prot, per_outer, which, snap=False):
    """Pairs are formed inside each inner held-out part (k, j) only: scores of different inner models are never
    compared (pooling them creates a leave-out bias: an inner model's offset depends on the outcomes of the other
    inner folds of the same task, so it is anti-correlated with the held-out episode's own outcome)."""
    acc = defaultdict(float)
    task = defaultdict(lambda: [0.0, 0.0])
    for (k, j), ids in units_of(b, prot, per_outer).items():
        d = per_outer[k]
        eps = _rec(b, ids)
        sc = [d[i][which] for i in ids]
        y = np.array([e["label"] for e in eps])
        t = np.array([e["task_id"] for e in eps])
        L = np.array([e["length"] for e in eps])
        c, raw = cut(eps, 0.25, b)
        v = CL.window_scores(sc, c)
        st = CL.fold_stats(v, CL.snap(v) if snap else v, y, t)
        acc["u_paper"] += st["u_pooled"]
        acc["p_paper"] += st["p_pooled"]
        for q in (0.25, 0.50):
            c, raw = cut(eps, q, b)
            v = CL.window_scores(sc, c)
            m = L >= raw
            vv = (CL.snap(v) if snap else v)[m]
            st = CL.fold_stats(v[m], vv, y[m], t[m])
            acc[f"u{q}"] += st["u_within"]
            acc[f"p{q}"] += st["p_within"]
            if q == 0.25:
                for g in np.unique(t[m]):
                    mm = t[m] == g
                    u, p = CL.u_pairs(vv[mm], y[m][mm])
                    task[g][0] += u
                    task[g][1] += p
    f = lambda u, p: 100 * u / p if p else float("nan")  # noqa: E731
    return dict(paper=f(acc["u_paper"], acc["p_paper"]), run25=f(acc["u0.25"], acc["p0.25"]),
                run50=f(acc["u0.5"], acc["p0.5"]), n_pairs_run25=int(acc["p0.25"]), n_pairs_paper=int(acc["p_paper"]),
                task_run25={g: v for g, v in task.items()})


def alarms(b, prot, per_outer):
    pairs = []
    for k, d in per_outer.items():
        A, B = D.halves(b, prot, k)
        ra, rb = _rec(b, A), _rec(b, B)
        ea, eb = [d[i][1] for i in A], [d[i][1] for i in B]
        pairs += [((ea, ra), (eb, rb)), ((eb, rb), (ea, ra))]
    # metrics.alarm_units uses cv_lib.cut_for (full-cohort T_g): replicate with the v2 window
    per_task = defaultdict(lambda: [0, 0])
    for (cs, ce), (ts, te) in pairs:
        cv = CL.window_scores(cs, cut(ce, 0.25, b)[0])
        cy = np.array([e["label"] for e in ce])
        tau = M.fcp_tau(cv[cy == 0], 0.15)
        tv = CL.window_scores(ts, cut(te, 0.25, b)[0])
        for e, v in zip(te, tv):
            if e["label"] == 0:
                per_task[e["task_id"]][0] += 1
                per_task[e["task_id"]][1] += int(v >= tau)
    fars = [a / n for n, a in per_task.values() if n >= 5]
    return dict(far_sd=100 * float(np.std(fars, ddof=1)) if len(fars) > 1 else float("nan"),
                far_max=100 * float(np.max(fars)) if fars else float("nan"), n_tasks_far=len(fars))


class TrainTimerSetting(A2.Setting):
    """Timer per task from the TRAIN-role successes only (>= 5, else off), leave-one-out for val_loo targets
    (the train role and the val role are the same half here)."""

    def timer(self, alpha, f, split):
        key = (alpha, f, split)
        if key not in self.cache_t:
            sp = self.F[f]["split"]
            ok = sp["train"]["y"] == 0
            ids = [i for i, o in zip(sp["train"]["ids"], ok) if o]
            Ls, ts = sp["train"]["L"][ok], sp["train"]["task"][ok]
            tg = self.tg(f, split)
            selfi = V1.self_index(tg["ids"], ids) if split == "val_loo" else np.full(len(tg["ids"]), -1)
            Q, fb = V1.calib_taus(Ls, ts, tg["task"], selfi, alpha, True, V1.q_higher)
            Q = np.where(fb, INF, Q)
            self.cache_t[key] = (V1.timer_abort(tg["L"], Q), fb)
        return self.cache_t[key][0]


class TrainPooledTimerSetting(A2.Setting):
    """Unseen: one pooled timer from the train-role successes, leave-one-out for val_loo targets."""

    def timer(self, alpha, f, split):
        key = (alpha, f, split)
        if key not in self.cache_t:
            sp = self.F[f]["split"]
            ok = sp["train"]["y"] == 0
            ids = [i for i, o in zip(sp["train"]["ids"], ok) if o]
            Ls = sp["train"]["L"][ok]
            tg = self.tg(f, split)
            selfi = V1.self_index(tg["ids"], ids) if split == "val_loo" else np.full(len(tg["ids"]), -1)
            Q = np.array([V1.q_higher(np.delete(Ls, s) if s >= 0 else Ls, alpha) for s in selfi])
            self.cache_t[key] = (V1.timer_abort(tg["L"], Q), np.zeros(len(Q), bool))
        return self.cache_t[key][0]


def _setting(b, prot, units, rec, dets):
    cls = TrainPooledTimerSetting if prot == "unseen" else TrainTimerSetting
    tasks = sorted({rec[i]["task_id"] for u in units for g in ("train", "val", "test") for i in u[g]})
    tix = {t: i for i, t in enumerate(tasks)}
    S = cls.__new__(cls)
    S.setting, S.folds = b, [u["name"] for u in units]
    S.F, S.kinds, S.tasks, S.sanity = {}, {}, tasks, {}
    for u in units:
        sp = {g: M._sp(u[g], rec, tix) for g in ("train", "val", "test")}
        rates = np.full(len(tasks), -1.0)
        for t in np.unique(sp["train"]["ti"]):
            rates[t] = sp["train"]["y"][sp["train"]["ti"] == t].mean()
        sc = {}
        for name, per_unit in dets.items():
            d = per_unit[u["name"]]
            sc[(name, "det")] = {g: A2.pad([np.maximum.accumulate(np.asarray(s, float)) for s in d[g]])
                                 for g in ("val", "test")}
        S.F[u["name"]] = dict(split=sp, rates=rates, scores=sc)
    for name in dets:
        S.kinds[name] = ("det", ["det"])
    S.timer_fallback = "off"
    S.cache_t, S.cache_g, S.cache_p = {}, {}, {}
    S.cuts = [INF] if prot == "unseen" else [INF] + sorted({float(v) for f in S.folds for v in S.F[f]["rates"] if v >= 0},
                                                           reverse=True)
    return S


def _select(S, rule, budgets):
    det, wg, wt, wd = M.rule_spec(rule)
    rows, specs = [], []
    for spec, fa in A2.grid(rule, det, "det", "global", S.cuts, wg, wt, wd):
        tot, kk = S.evaluate(spec)
        r = dict(setting=S.setting, rule=rule, seed="det", alpha="" if fa is None else fa,
                 c="" if not wg else ("off" if spec["c"] == INF else round(spec["c"], 6)), k_mean=kk,
                 det_alpha="" if spec["da"] is None else spec["da"], timer_alpha="" if spec["ta"] is None else spec["ta"],
                 _i=len(rows))
        for split in A2.SPLITS:
            for key, v in A2.ratios(tot[split]).items():
                r[f"{split}_{key}"] = v
        rows.append(r)
        specs.append(spec)
    out = {}
    for B in budgets:
        sel = A2.select2(rows, B, "val_loo")[(S.setting, rule, "det")]
        out[B] = (sel, specs[sel["_i"]] if sel else None)
    return out


def decision(b, prot, per_outer, with_det=True, time_term=False, budgets=(0.05, 0.10)):
    """Returns dict dec5/lost5/dec10/lost10, params, chosen beta, and per-task decision stats per budget."""
    E = {}
    rule = "gate+X_global OR timer" if with_det else "gate+timer"
    agg = {B: defaultdict(lambda: np.zeros(4)) for B in budgets}       # saved, fail total, lost, n_succ
    params = {B: [] for B in budgets}
    for k, d in per_outer.items():
        A, Bh = D.halves(b, prot, k)
        ids = A + Bh
        for e in _rec(b, ids):
            E[e["audit_id"]] = e
        for tr_h, te_h in ((A, Bh), (Bh, A)):
            unit = dict(name=f"o{k}", train=tr_h, val=tr_h, test=te_h)
            betas = BETAS if (time_term and with_det) else [None]
            best = {B: None for B in budgets}
            for beta in betas:
                dets = {}
                if with_det:
                    ev = {i: d[i][1] for i in ids}
                    if beta is not None:
                        sd = np.std(np.concatenate([ev[i] for i in tr_h])) + 1e-12
                        succ = [E[i] for i in tr_h if E[i]["label"] == 0]
                        pooled = float(np.median([e["length"] for e in succ]))
                        med = {}
                        for g in {E[i]["task_id"] for i in ids}:
                            Ls = [e["length"] for e in succ if e["task_id"] == g]
                            med[g] = float(np.median(Ls)) if (prot == "seen" and len(Ls) >= 5) else pooled
                        ev = {i: ev[i] / sd + beta * np.arange(1, len(ev[i]) + 1) / med[E[i]["task_id"]] for i in ids}
                    dets = {"X": {"o%d" % k: {"val": [ev[i] for i in tr_h], "test": [ev[i] for i in te_h]}}}
                S = _setting(b, prot, [unit], E, dets)
                for B, (sel, spec) in _select(S, rule, budgets).items():
                    vs = sel["val_loo_fail_saved"] if sel else -1.0
                    if best[B] is None or vs > best[B][0] + 1e-12:
                        best[B] = (vs, beta, sel, spec, S)
            for B in budgets:
                vs, beta, sel, spec, S = best[B]
                a = S.test_episode_arrays(spec) if sel else np.full(len(te_h), INF)
                params[B].append((A2.pstr(sel) if sel else "none feasible") + (f" beta={beta:g}" if beta is not None else ""))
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
        pct = int(round(100 * B))
        out[f"dec{pct}"] = 100 * tot[0] / tot[1] if tot[1] else float("nan")
        out[f"lost{pct}"] = 100 * tot[2] / tot[3] if tot[3] else float("nan")
        out[f"params{pct}"] = params[B]
        out[f"task_dec{pct}"] = {g: v.tolist() for g, v in agg[B].items()}
    return out


def normalise(b, prot, per_outer):
    """Label-free per-unit centring / scaling of the EVIDENCE for the threshold-based parts (alarms, decision rule):
    e' = (e - median) / IQR over all steps of the unit's development episodes (sd if IQR = 0, 1 if both are 0).
    Removes the additive / scale offsets between inner models, which a global threshold would otherwise mix."""
    out = {k: {} for k in per_outer}
    for (k, j), ids in units_of(b, prot, per_outer).items():
        allv = np.concatenate([per_outer[k][i][1] for i in ids])
        med = float(np.median(allv))
        q75, q25 = np.percentile(allv, [75, 25])
        sc = float(q75 - q25) or float(np.std(allv)) or 1.0
        for i in ids:
            s_, e_ = per_outer[k][i]
            out[k][i] = (s_, (e_ - med) / sc)
    return out


def panel(b, prot, per_outer, snap=False, time_term=False):
    a_s = auroc(b, prot, per_outer, 0, snap)
    a_e = auroc(b, prot, per_outer, 1, snap)
    per_outer = normalise(b, prot, per_outer)
    out = dict(paper=a_s["paper"], run25=a_e["run25"], run50=a_e["run50"], n_pairs_run25=a_e["n_pairs_run25"],
               n_pairs_paper=a_s["n_pairs_paper"], task_run25=a_e["task_run25"])
    out.update(alarms(b, prot, per_outer))
    out.update(decision(b, prot, per_outer, time_term=False))
    if time_term:
        tt = decision(b, prot, per_outer, time_term=True)
        out.update({f"tt_{k}": v for k, v in tt.items()})
    return out


# ------------------------------------------------------------------------------------------- bootstrap
def _draws(b, tasks):
    rng = np.random.default_rng(BOOT_SEED + D.SETTINGS.index(b))
    return rng.integers(0, len(tasks), (N_BOOT, len(tasks)))


def boot_setting(b, tv, tr, kind):
    """Per-draw (variant, reference) value of one setting under a task-cluster resample (same draws for every
    variant: seeded by the setting). kind: 'run25' (task -> [U, P]) or 'decXX' (task -> [saved, total, lost, n])."""
    tasks = sorted(set(tv) | set(tr))
    dr = _draws(b, tasks)
    W = np.stack([np.bincount(dr[k], minlength=len(tasks)) for k in range(N_BOOT)]).astype(float)
    if kind == "run25":
        Uv = np.array([tv.get(t, [0, 0])[0] for t in tasks])
        Pv = np.array([tv.get(t, [0, 0])[1] for t in tasks])
        Ur = np.array([tr.get(t, [0, 0])[0] for t in tasks])
        Pr = np.array([tr.get(t, [0, 0])[1] for t in tasks])
        with np.errstate(invalid="ignore", divide="ignore"):
            return 100 * (W @ Uv) / (W @ Pv), 100 * (W @ Ur) / (W @ Pr)
    Sv = np.array([tv.get(t, [0, 0, 0, 0])[0] for t in tasks])
    Tv = np.array([tv.get(t, [0, 0, 0, 0])[1] for t in tasks])
    Sr = np.array([tr.get(t, [0, 0, 0, 0])[0] for t in tasks])
    Tr = np.array([tr.get(t, [0, 0, 0, 0])[1] for t in tasks])
    with np.errstate(invalid="ignore", divide="ignore"):
        return 100 * (W @ Sv) / (W @ Tv), 100 * (W @ Sr) / (W @ Tr)


def interval(x):
    x = x[np.isfinite(x)]
    return (float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))) if len(x) else (float("nan"), float("nan"))
