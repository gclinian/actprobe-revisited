"""[exp-an] Group bootstrap of pair-pooled AUROCs (adapted from E/scripts/cv_bootstrap.py + rep_common.boot_weights).

Statistic: AUROC* = sum over evaluation runs (folds x model seeds; for protocol A the 3 split seeds) of U / sum of
pairs, pairs formed WITHIN one run (never across models), U with ties 0.5. Because the pair set of a run does not
depend on the model seed, this equals the mean over seeds of the per-seed fold-pooled value.
Metrics: auroc (q=0.25, all, pooled = paper metric), auroc_same_task (q=0.25, all) and (q=0.25, atrisk).
Resampling units = (task, init) groups (all noise seeds of an initial state together), 2,000 draws:
  init : groups resampled with replacement WITHIN their task (task mix fixed) -> episode weight = multiplicity of its
         group; a pair weighs w_f * w_s.
  task : tasks resampled with replacement -> episode weight = multiplicity m_g of its task; pooled pairs weigh
         m_g * m_h; same-task pairs of task g weigh m_g (each copy is its own task; as cv_bootstrap.py).
The same draws are used for all detectors -> paired differences. Percentile 95 % intervals.
"""
from __future__ import annotations

import numpy as np

from wm_an import common as C
from wm_an.metrics import snap

BOOT_METRICS = [("auroc", 0.25, "all"), ("auroc_same_task", 0.25, "all"), ("auroc_same_task", 0.25, "atrisk")]
DIFFS = [("actprobe", "task_prior"), ("actprobe", "stac"), ("actprobe", "lang_time"), ("actprobe", "feat_time")]


def boot_weights(groups_task, n_boot, seed):
    """Copied from E/scripts/rep_common.py::boot_weights."""
    rng = np.random.default_rng(seed)
    gt = np.asarray(groups_task)
    G = len(gt)
    W = np.zeros((n_boot, G))
    for t in np.unique(gt):
        idx = np.flatnonzero(gt == t)
        W[:, idx] = rng.multinomial(len(idx), np.full(len(idx), 1 / len(idx)), size=n_boot)
    tasks = np.unique(gt)
    mt = rng.multinomial(len(tasks), np.full(len(tasks), 1 / len(tasks)), size=n_boot).astype(float)
    tix = {t: i for i, t in enumerate(tasks)}
    WT = mt[:, [tix[t] for t in gt]]
    return {"init": W, "task": WT, "task_mult": mt, "tasks": list(tasks)}


def run_bootstrap(win, groups, n_boot=C.N_BOOT, seed=0):
    """win: DataFrame of window scores (columns protocol, kind, fold, seed, detector, audit_id, group, task_id, label,
    length, v_q025, rawcut_q025) of ONE (protocol, kind). groups: {group: task}. Returns list of result rows."""
    gl = sorted(groups)
    gix = {g: i for i, g in enumerate(gl)}
    bw = boot_weights([groups[g] for g in gl], n_boot, seed)
    tix = {t: i for i, t in enumerate(bw["tasks"])}
    acc = {}
    for (det, fold, sd), d in win.groupby(["detector", "fold", "seed"], sort=True):
        v = d["v_q025"].to_numpy(float)
        y = d["label"].to_numpy(int)
        gi = np.array([gix[g] for g in d["group"]])
        ti = np.array([tix[t] for t in d["task_id"]])
        atr = d["length"].to_numpy() >= d["rawcut_q025"].to_numpy()
        learned = det in C.DETECTORS_LEARNED
        for met, q, sub in BOOT_METRICS:
            mk = np.ones(len(y), bool) if sub == "all" else atr
            vv = snap(v) if (learned and met == "auroc_same_task") else v
            fi, si = np.flatnonzero(mk & (y == 1)), np.flatnonzero(mk & (y == 0))
            k = (det, met, q, sub)
            a = acc.setdefault(k, dict(U=0., P=0., iU=np.zeros(n_boot), iP=np.zeros(n_boot), tU=np.zeros(n_boot),
                                       tP=np.zeros(n_boot)))
            if not len(fi) or not len(si):
                continue
            dd = vv[fi][:, None] - vv[si][None, :]
            Mm = (dd > 0) + 0.5 * (dd == 0)
            Pm = np.ones_like(Mm)
            if met == "auroc_same_task":
                S = (ti[fi][:, None] == ti[si][None, :]).astype(float)
                Mm, Pm = Mm * S, S
            a["U"] += Mm.sum()
            a["P"] += Pm.sum()
            Wf, Ws = bw["init"][:, gi[fi]], bw["init"][:, gi[si]]
            a["iU"] += ((Wf @ Mm) * Ws).sum(1)
            a["iP"] += ((Wf @ Pm) * Ws).sum(1)
            if met == "auroc_same_task":
                G = len(bw["tasks"])
                Ug = np.bincount(ti[fi], weights=Mm.sum(1), minlength=G)
                Pg = np.bincount(ti[fi], weights=Pm.sum(1), minlength=G)
                a["tU"] += bw["task_mult"] @ Ug
                a["tP"] += bw["task_mult"] @ Pg
            else:
                Tf, Ts = bw["task"][:, gi[fi]], bw["task"][:, gi[si]]
                a["tU"] += ((Tf @ Mm) * Ts).sum(1)
                a["tP"] += ((Tf @ Pm) * Ts).sum(1)

    def auc(a, k):
        U, P = a[k + "U"], a[k + "P"]
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(P > 0, 100 * U / np.where(P > 0, P, 1), np.nan)

    def ci(x):
        x = x[np.isfinite(x)]
        if not len(x):
            return np.nan, np.nan, 0
        return float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5)), int(len(x))

    rows = []
    for (det, met, q, sub), a in acc.items():
        pt = 100 * a["U"] / a["P"] if a["P"] else np.nan
        il, ih, ino = ci(auc(a, "i"))
        tl, th, tn = ci(auc(a, "t"))
        rows.append(dict(detector=det, kind_of_row="single", metric=met, q=q, subset=sub, point=pt, init_lo=il,
                         init_hi=ih, init_n=ino, task_lo=tl, task_hi=th, task_n=tn, n_pairs=a["P"]))
    for d1, d2 in DIFFS:
        for met, q, sub in BOOT_METRICS:
            k1, k2 = (d1, met, q, sub), (d2, met, q, sub)
            if k1 not in acc or k2 not in acc or not acc[k1]["P"] or not acc[k2]["P"]:
                continue
            a1, a2 = acc[k1], acc[k2]
            pt = 100 * a1["U"] / a1["P"] - 100 * a2["U"] / a2["P"]
            il, ih, ino = ci(auc(a1, "i") - auc(a2, "i"))
            tl, th, tn = ci(auc(a1, "t") - auc(a2, "t"))
            rows.append(dict(detector=f"{d1} - {d2}", kind_of_row="diff", metric=met, q=q, subset=sub, point=pt,
                             init_lo=il, init_hi=ih, init_n=ino, task_lo=tl, task_hi=th, task_n=tn,
                             n_pairs=min(a1["P"], a2["P"])))
    return rows
