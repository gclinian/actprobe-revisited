"""[exp-an] Metrics of one evaluation run (one test set + its validation set), long format.

Paper metrics (official code, lib_shared/metrics.py, imported unchanged):
  auroc q in {0.25, 0.5, 1.0}  = 100 * q_auc(test, mode="taskmax", q): failure-positive AUROC of the max score within
                                 the first min(L, ceil(q * longest test episode of the task)) calls (q = 0.25 is the
                                 Table-1 metric, identical to _table1_core.score; asserted in wm_an/train.py).
  f1 / bal_acc at alpha = 0.15 = f1_at_alpha(test, val, mode="taskmax", alpha=0.15, q=0.25) (threshold = fcp_tau of
                                 the validation successes' window maxima; task maxima over test + val).
  alpha sweep                  = eval_alpha_sweep.alpha_sweep_for_run for the 20 official alphas, with ONE change: the
                                 window is the taskmax window of f1_at_alpha (the official sweep script uses the
                                 task-min window of its older pi0 protocol); asserted equal to f1_at_alpha at 0.15.
                                 T-det / detection rate = detection_metrics (first step with score >= tau over the
                                 whole episode, T-det = det / L, 1.0 if never detected, mean over failures).
  hypervolume                  = area of {(t, f) in [0,1]^2 : exists alpha with T-det_alpha <= t and f <= F1_alpha/100},
                                 i.e. the region dominated by the 20 (T-det, F1/100) points (minimise T-det, maximise
                                 F1) w.r.t. the reference point (T-det = 1, F1 = 0). Range [0, 1]; computed exactly as
                                 integral_0^1 max{F1_a/100 : T-det_a <= t} dt.
Audit additions (copied from E/scripts/cv_lib.py):
  auroc_same_task              = sum U / sum pairs over failure-success pairs of the same task (ties 0.5), window as
                                 above; learned-probe window scores snapped with TIE_TOL = 1e-6 first (cv_lib.snap);
                                 subsets all / atrisk (atrisk = episodes with L >= the uncapped cut ceil(q * T_task)).
  cross_task_share             = 1 - same-task pairs / all failure-success pairs.
Full-episode threshold (honesty check): tau_full = fcp_tau(alpha = 0.15) of the FULL-EPISODE maxima of the
  validation successes (i.e. calibrated for 15 % false alarms over the whole episode instead of the early window);
  at tau_full: T-det, share of failures alarmed, false-alarm rate on successes (whole episode), share of failures
  alarmed before the median success length, first alarm (s)  -> timeliness columns full_*, metrics *_full015.
Timeliness at alpha = 0.15 (per task and ALL): first-alarm call index (official detect_step over the whole episode),
  fraction det / L, share of failures alarmed inside the early (q = 0.25 F1) window (= TPR of the F1 decision),
  false-alarm rate of successes over the whole episode and inside the window (= FPR of the F1 decision).
"""
from __future__ import annotations

import math

import numpy as np
from scipy.stats import rankdata

from wm_an import common as C
from wm_an.dataset import official_lib


def M():
    official_lib()
    from lib_shared import metrics
    return metrics


# ------------------------------------------------------------------ copied from E/scripts/cv_lib.py
def snap(v, tol=C.TIE_TOL):
    if tol <= 0 or len(v) == 0:
        return v
    o = np.argsort(v, kind="stable")
    sv = v[o]
    gid = np.concatenate([[0], np.cumsum(np.diff(sv) > tol)])
    first = sv[np.searchsorted(gid, gid)]
    out = np.empty_like(v)
    out[o] = first
    return out


def u_pairs(v, y):
    """(concordant failure>success pairs with ties 0.5, number of pairs), exact via ranks."""
    nf = int(y.sum())
    ns = len(y) - nf
    if nf == 0 or ns == 0:
        return 0.0, 0
    r = rankdata(v)
    return float(r[y == 1].sum() - nf * (nf + 1) / 2), nf * ns


def fold_stats(v_raw, v_snap, y, tasks):
    """Pooled (raw) and within-task (snapped) U / pairs of one evaluation set (cv_lib.fold_stats)."""
    up, pp = u_pairs(v_raw, y)
    uw = pw = 0.0
    nt = 0
    for t in np.unique(tasks):
        m = tasks == t
        u, p = u_pairs(v_snap[m], y[m])
        if p:
            uw += u
            pw += p
            nt += 1
    return dict(u_pooled=up, p_pooled=pp, u_within=uw, p_within=pw, n_tasks_within=nt)
# ------------------------------------------------------------------


def task_max(preds):
    t = {}
    for p in preds:
        t[p["task_id"]] = max(t.get(p["task_id"], 0), p["length"])
    return t


def cuts(preds, q, tmax):
    """(capped cut = lib_shared.task_max_cutoff, uncapped cut) per episode."""
    m = M()
    cap = np.array([m.task_max_cutoff(tmax[p["task_id"]], q, p["length"]) for p in preds])
    raw = np.array([max(1, int(math.ceil(q * tmax[p["task_id"]]))) for p in preds])
    return cap, raw


def window_values(preds, cap):
    m = M()
    return np.array([m.quantile_max(p["scores"], p["length"], c) for p, c in zip(preds, cap)])


def physical(det_steps, labels, tasks, phys):
    """Earliness in physical time of first alarms (call indices, None = no alarm). phys: dict(s, hz, length_env
    (array per test episode, env steps), med_succ_env {task: median env length of successful episodes of the
    task in the whole data set}). Call k is issued at env step k * s (asserted from call_t where recorded).
    Returns per-episode arrays: alarm_env, lead_env, lead_frac, early (alarm_env < median success length of the
    task; False if no alarm; NaN if the task has no success)."""
    s, hz, Le = phys["s"], phys["hz"], np.asarray(phys["length_env"], float)
    a_env = np.array([np.nan if d is None else d * s for d in det_steps], float)
    lead = Le - a_env
    med = np.array([phys["med_succ_env"].get(t, np.nan) for t in tasks], float)
    early = np.where(np.isfinite(med), np.where(np.isfinite(a_env), (a_env < med).astype(float), 0.0), np.nan)
    return dict(alarm_env=a_env, alarm_s=a_env / hz, lead_env=lead, lead_s=lead / hz, lead_frac=lead / Le,
                early=early, med=med)


def phys_summary(P, fm):
    """Summary of physical earliness over the failures fm (bool mask)."""
    al = fm & np.isfinite(P["alarm_env"])
    ev = P["early"][fm]
    ev = ev[np.isfinite(ev)]
    mean = lambda x: float(x[al].mean()) if al.any() else np.nan  # noqa: E731
    return dict(first_alarm_env_mean=mean(P["alarm_env"]), first_alarm_s_mean=mean(P["alarm_s"]),
                first_alarm_s_median=float(np.median(P["alarm_s"][al])) if al.any() else np.nan,
                lead_env_mean=mean(P["lead_env"]), lead_s_mean=mean(P["lead_s"]), lead_frac_mean=mean(P["lead_frac"]),
                n_fail_medsucc=int(len(ev)), share_fail_before_medsucc=float(ev.mean()) if len(ev) else np.nan)


def alpha_sweep(test, val, alphas=C.ALPHAS, q=0.25, phys=None):
    """eval_alpha_sweep.alpha_sweep_for_run with the taskmax window of f1_at_alpha (task maxima over test + val)."""
    from sklearn.metrics import balanced_accuracy_score, f1_score
    m = M()
    tmax = task_max(list(test) + list(val))
    cut = lambda r: m.task_max_cutoff(tmax[r["task_id"]], q, r["length"])  # noqa: E731
    val_succ_q = [m.quantile_max(r["scores"], r["length"], cut(r)) for r in val if r["label"] == 0]
    test_q = np.array([m.quantile_max(r["scores"], r["length"], cut(r)) for r in test])
    labels = np.array([r["label"] for r in test])
    recs = [{"task_id": r["task_id"], "length": r["length"], "label": r["label"], "scores": r["scores"]} for r in test]
    out = {}
    if not val_succ_q or len(set(labels)) < 2:
        return out
    for alpha in alphas:
        tau = m.fcp_tau(np.asarray(val_succ_q), alpha)
        pr = (test_q >= tau).astype(int)
        f1 = f1_score(labels, pr) * 100 if (pr.sum() + labels.sum()) > 0 else 0.0
        bacc = balanced_accuracy_score(labels, pr) * 100
        tpr = (pr & (labels == 1)).sum() / max((labels == 1).sum(), 1) * 100
        fpr = (pr & (labels == 0)).sum() / max((labels == 0).sum(), 1) * 100
        dm = m.detection_metrics(recs, tau)
        out[alpha] = dict(tau=float(tau), f1=float(f1), bal_acc=float(bacc), tpr=float(tpr), fpr=float(fpr),
                          tdet=float(dm["tdet"]), det_rate=float(dm["det_rate"]), n_det=dm["n_det"],
                          n_fail=dm["n_fail"])
        if phys is not None:
            P = physical([e["det_step"] for e in dm["per_ep"]], labels, [r["task_id"] for r in test], phys)
            ps = phys_summary(P, labels == 1)
            out[alpha].update(first_alarm_s_mean=ps["first_alarm_s_mean"], lead_s_mean=ps["lead_s_mean"],
                              lead_frac_mean=ps["lead_frac_mean"], share_fail_before_medsucc=ps["share_fail_before_medsucc"],
                              false_alarm_rate_any=float(np.mean([e["det_step"] is not None for e in dm["per_ep"]
                                                                   if e["label"] == 0])) if (labels == 0).any() else np.nan)
    return out


def hypervolume(points):
    """points: iterable of (tdet, f1_fraction). Exact 2-D hypervolume w.r.t. reference (tdet=1, f1=0)."""
    pts = [(float(t), float(f)) for t, f in points if np.isfinite(t) and np.isfinite(f) and f > 0 and 0 <= t <= 1]
    if not pts:
        return 0.0
    xs = sorted({t for t, _ in pts})
    hv, best = 0.0, 0.0
    for i, x in enumerate(xs):
        best = max(best, max(f for t, f in pts if t == x))
        nxt = xs[i + 1] if i + 1 < len(xs) else 1.0
        hv += (nxt - x) * best
    return hv


def evaluate(test, val, learned, ids, phys=None):
    """test / val: lists of {scores, length, label, task_id}; ids: dict(audit_id, group) lists for test;
    phys: see physical() (None -> no physical-time columns).
    Returns (metric rows, sweep rows, timeliness rows, window rows) without the run key columns."""
    m = M()
    y = np.array([p["label"] for p in test])
    tasks = np.array([p["task_id"] for p in test])
    L = np.array([p["length"] for p in test])
    nf, ns = int(y.sum()), int((1 - y).sum())
    rows, win = [], {}
    tm = task_max(test)
    for q in C.QS:
        cap, raw = cuts(test, q, tm)
        v = window_values(test, cap)
        win[q] = (cap, raw, v)
        auc_off = 100 * m.q_auc(test, mode="taskmax", q=q) if nf and ns else float("nan")
        vs = snap(v) if learned else v
        for sub in ["all", "atrisk"]:
            mk = np.ones(len(y), bool) if sub == "all" else L >= raw
            st = fold_stats(v[mk], vs[mk], y[mk], tasks[mk])
            base = dict(q=q, subset=sub, n_fail=int(y[mk].sum()), n_succ=int((1 - y[mk]).sum()))
            pa = 100 * st["u_pooled"] / st["p_pooled"] if st["p_pooled"] else float("nan")
            if sub == "all" and st["p_pooled"]:
                assert abs(pa - auc_off) < 1e-8, (pa, auc_off)
            rows.append(dict(metric="auroc", value=auc_off if sub == "all" else pa, U=st["u_pooled"],
                             n_pairs=st["p_pooled"], **base))
            rows.append(dict(metric="auroc_same_task",
                             value=100 * st["u_within"] / st["p_within"] if st["p_within"] else float("nan"),
                             U=st["u_within"], n_pairs=st["p_within"], n_tasks_within=st["n_tasks_within"], **base))
            rows.append(dict(metric="cross_task_share",
                             value=100 * (1 - st["p_within"] / st["p_pooled"]) if st["p_pooled"] else float("nan"),
                             U=np.nan, n_pairs=st["p_pooled"], **base))
    f = m.f1_at_alpha(test, val, mode="taskmax", alpha=C.ALPHA, q=0.25)
    sw = alpha_sweep(test, val, phys=phys)
    sweep_rows = [dict(alpha=a, **v) for a, v in sw.items()]
    base = dict(q=0.25, subset="all", n_fail=nf, n_succ=ns)
    if sw:
        a = sw[C.ALPHA]
        assert abs(a["f1"] - f["f1"]) < 1e-9 and abs(a["bal_acc"] - f["bal_acc"]) < 1e-9, (a, f)
        hv = hypervolume([(v["tdet"], v["f1"] / 100) for v in sw.values()])
        for k in ["tdet", "det_rate", "tpr", "fpr"]:
            rows.append(dict(metric=f"{k}_a015", value=a[k], **base))
        rows.append(dict(metric="hypervolume", value=hv, **base))
        if phys is not None:
            for k, name in [("share_fail_before_medsucc", "early_share_a015"), ("first_alarm_s_mean", "first_alarm_s_a015"),
                            ("lead_s_mean", "lead_s_a015"), ("lead_frac_mean", "lead_frac_a015")]:
                rows.append(dict(metric=name, value=a[k], **base))
    rows += [dict(metric="f1_a015", value=f["f1"], **base), dict(metric="balacc_a015", value=f["bal_acc"], **base),
             dict(metric="tau_a015", value=f["tau"], **base)]
    # timeliness at alpha = 0.15 (tau of f1_at_alpha; window of f1_at_alpha)
    tau = f["tau"]
    tmx = task_max(list(test) + list(val))
    capF = np.array([m.task_max_cutoff(tmx[p["task_id"]], 0.25, p["length"]) for p in test])
    det = [m.detect_step(p["scores"], tau, max_step=p["length"]) if np.isfinite(tau) else None for p in test]
    detv = np.array([np.nan if d is None else d for d in det], float)
    alarm_w = np.array([d is not None and d < c for d, c in zip(det, capF)])
    P = physical(det, y, tasks, phys) if phys is not None else None
    vs_full = [float(np.max(p["scores"][:p["length"]])) for p in val if p["label"] == 0]
    tau_full = m.fcp_tau(np.asarray(vs_full), C.ALPHA) if vs_full else np.nan
    detF = [m.detect_step(p["scores"], tau_full, max_step=p["length"]) if np.isfinite(tau_full) else None for p in test]
    detFv = np.array([np.nan if d is None else d for d in detF], float)
    PF = physical(detF, y, tasks, phys) if phys is not None else None
    tl = []
    for t in ["ALL"] + sorted(set(tasks.tolist()), key=lambda s: int(s.split("_")[1])):
        mk = np.ones(len(y), bool) if t == "ALL" else tasks == t
        fm, sm = mk & (y == 1), mk & (y == 0)
        dfm = fm & np.isfinite(detv)
        tl.append(dict(task=t, n_fail=int(fm.sum()), n_succ=int(sm.sum()), n_fail_alarmed=int(dfm.sum()),
                       first_alarm_mean=float(detv[dfm].mean()) if dfm.any() else np.nan,
                       first_alarm_median=float(np.median(detv[dfm])) if dfm.any() else np.nan,
                       first_alarm_frac_mean_detected=float((detv[dfm] / L[dfm]).mean()) if dfm.any() else np.nan,
                       tdet_official=float(np.mean(np.where(np.isfinite(detv[fm]), detv[fm] / L[fm], 1.0)))
                       if fm.any() else np.nan,
                       share_fail_alarmed_q25=float(alarm_w[fm].mean()) if fm.any() else np.nan,
                       share_fail_alarmed_any=float(np.isfinite(detv[fm]).mean()) if fm.any() else np.nan,
                       false_alarm_rate_any=float(np.isfinite(detv[sm]).mean()) if sm.any() else np.nan,
                       false_alarm_rate_q25=float(alarm_w[sm].mean()) if sm.any() else np.nan,
                       full_tau=tau_full,
                       full_tdet=float(np.mean(np.where(np.isfinite(detFv[fm]), detFv[fm] / L[fm], 1.0)))
                       if fm.any() else np.nan,
                       full_share_fail_alarmed_any=float(np.isfinite(detFv[fm]).mean()) if fm.any() else np.nan,
                       full_false_alarm_rate_any=float(np.isfinite(detFv[sm]).mean()) if sm.any() else np.nan,
                       **({f"full_{k}": v for k, v in phys_summary(PF, fm).items()} if PF is not None else {}),
                       tau=tau, **(dict(phys_summary(P, fm), med_succ_env=float(np.nanmedian(P["med"][mk]))
                                        if mk.any() and np.isfinite(P["med"][mk]).any() else np.nan,
                                        s=phys["s"]) if P is not None else {})))
    if sw:
        assert abs(100 * tl[0]["share_fail_alarmed_q25"] - sw[C.ALPHA]["tpr"]) < 1e-9
        assert abs(tl[0]["tdet_official"] - sw[C.ALPHA]["tdet"]) < 1e-9
        if P is not None:
            assert tl[0]["share_fail_before_medsucc"] == sw[C.ALPHA]["share_fail_before_medsucc"] or \
                not np.isfinite(tl[0]["share_fail_before_medsucc"])
    t0_ = tl[0]
    for name, k in [("tdet_full015", "full_tdet"), ("fa_any_full015", "full_false_alarm_rate_any"),
                    ("alarmed_any_full015", "full_share_fail_alarmed_any"), ("fa_any_a015", "false_alarm_rate_any")] + \
            ([("early_share_full015", "full_share_fail_before_medsucc")] if PF is not None else []):
        rows.append(dict(metric=name, value=t0_[k], q=0.25, subset="all", n_fail=nf, n_succ=ns))
    wrows = []
    for j, p in enumerate(test):
        r = dict(audit_id=ids["audit_id"][j], group=ids["group"][j], task_id=p["task_id"], label=int(p["label"]),
                 length=int(p["length"]), det_a015=detv[j], alarm_q25_a015=bool(alarm_w[j]))
        if P is not None:
            r.update(length_env=float(phys["length_env"][j]), alarm_env_a015=P["alarm_env"][j],
                     early_a015=P["early"][j])
        for q in C.QS:
            cap, raw, v = win[q]
            tag = f"q{int(round(q * 100)):03d}"
            r[f"cut_{tag}"] = int(cap[j])
            r[f"rawcut_{tag}"] = int(raw[j])
            r[f"v_{tag}"] = float(v[j])
        wrows.append(r)
    return rows, sweep_rows, tl, wrows
