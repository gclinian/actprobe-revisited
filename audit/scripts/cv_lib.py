"""Shared, dependency-light helpers for experiment-C analysis (metrics, bootstrap, alarms).
Pure functions of saved files in results/audit_CV/ (no benchmark `lib` import needed).
"""
import json
import os
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

RUN = Path(__file__).resolve().parents[1]
CV = Path(os.environ.get("AP_CV_ROOT") or RUN / "results/audit_CV")  # [exp-G0J] root switch for the GPU-1 valid trees (default unchanged)
BENCHMARKS = ["pi0_libero", "openvla_libero", "groot_robocasa", "pi05_robocasa", "pi05_robocasa_multistage"]
UNSEEN_GROUPS = {"pi0_libero": 5, "openvla_libero": 5, "groot_robocasa": 6, "pi05_robocasa": 6,
                 "pi05_robocasa_multistage": 5}
PROTOCOLS = ["seen", "unseen"]
PROBES = ["full", "feat_lang", "feat_only", "lang_only"]
BASELINES = ["task_prior", "lang_logreg", "lang_knn", "step_index", "stac_cumsum", "tce", "acm", "tce_cal", "acm_cal"]
SEEDS = [0, 1, 2]
QS = [0.05, 0.10, 0.15, 0.25, 0.35, 0.50, 0.75, 1.00]
WINDOWS = [f"q{int(round(q*100)):03d}" for q in QS] + ["first_call", "official_q25"]
PER_TASK_EMB = {"pi0_libero", "openvla_libero", "groot_robocasa"}   # embedding key = task
# Round-1 convention (scripts/audit_metrics.py): learned probes output float32 sigmoids; identical inputs give
# scores differing by up to ~1.2e-7. For probe scores (incl. the seed ensemble) sorted episode scores of a
# (fold, detector, seed, window) with consecutive gaps <= TIE_TOL are merged into one tie group (value = group min)
# before WITHIN-task ranking. Pooled AUROC is computed on raw scores. Baselines are never snapped.
TIE_TOL = 1e-6


def folds(b, protocol):
    n = 5 if protocol == "seen" else UNSEEN_GROUPS[b]
    return [f"{protocol}_{k}" for k in range(n)]


@lru_cache(None)
def meta(b):
    return json.loads((CV / "folds" / b / "folds_meta.json").read_text())


def det_dir(b, fold, det, seed):
    if det in PROBES:
        return CV / "runs" / b / fold / det / f"seed{seed}"
    return CV / "baselines" / b / fold / det


def _load(d, prefix=""):
    eps = json.loads((d / f"{prefix}episodes.json").read_text())
    z = np.load(d / f"{prefix}scores.npz")
    sc = [z[f"episode_{j}"] for j in range(len(eps))]
    for s, e in zip(sc, eps):
        assert len(s) == e["length"], d
    return sc, eps


def available(b, fold, det, seed):
    if det in PROBES and seed == "ens":
        return all((det_dir(b, fold, det, s) / "result.json").exists() for s in SEEDS)
    if det in PROBES:
        return (det_dir(b, fold, det, seed) / "result.json").exists()
    return (det_dir(b, fold, det, None) / "scores.npz").exists()


def load_scores(b, fold, det, seed, split="test"):
    """Per-step scores + episode records of one (fold, detector, seed). seed 'ens' = mean of seeds 0-2 per step."""
    prefix = "" if split == "test" else "val_"
    if det in PROBES and seed == "ens":
        parts = [_load(det_dir(b, fold, det, s), prefix) for s in SEEDS]
        ids = [e["audit_id"] for e in parts[0][1]]
        for sc, eps in parts[1:]:
            assert [e["audit_id"] for e in eps] == ids
        sc = [np.mean([p[0][j] for p in parts], axis=0) for j in range(len(ids))]
        return sc, parts[0][1]
    sc, eps = _load(det_dir(b, fold, det, seed), prefix)
    if split == "test":
        fx = json.loads((CV / "folds" / b / f"{fold}.json").read_text())
        assert [e["audit_id"] for e in eps] == fx["test"], (b, fold, det, seed)
    return sc, eps


def cut_for(eps, window, b):
    """(cut per episode, uncapped cut per episode). Cohort T_g unless window == official_q25 (test-fold T_g)."""
    L = np.array([e["length"] for e in eps])
    if window == "first_call":
        raw = np.ones(len(eps), int)
    elif window == "official_q25":
        tmax = {}
        for e in eps:
            tmax[e["task_id"]] = max(tmax.get(e["task_id"], 0), e["length"])
        raw = np.array([max(1, math.ceil(0.25 * tmax[e["task_id"]])) for e in eps])
    else:
        q = int(window[1:]) / 100
        Tg = meta(b)["cohort_T_g"]
        raw = np.array([max(1, math.ceil(q * Tg[e["task_id"]])) for e in eps])
    return np.minimum(raw, L), raw


def window_scores(sc, cut):
    return np.array([float(s[:c].max()) for s, c in zip(sc, cut)])


def snap(v, tol=TIE_TOL):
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
    """Pooled (raw) and within-task (snapped and raw) U / pairs of one fold."""
    up, pp = u_pairs(v_raw, y)
    uw = pw = uwe = 0.0
    nt = 0
    tw = []
    for t in np.unique(tasks):
        m = tasks == t
        u, p = u_pairs(v_snap[m], y[m])
        ue, _ = u_pairs(v_raw[m], y[m])
        if p:
            uw += u
            pw += p
            uwe += ue
            nt += 1
            tw.append(str(t))
    return dict(u_pooled=up, p_pooled=pp, u_within=uw, p_within=pw, u_within_exact=uwe, n_tasks_within=nt,
                tasks_within=tw)


def comparison_matrix(vf, vs):
    """M[i, j] = 1 if failure i > success j, 0.5 if equal, else 0."""
    d = vf[:, None] - vs[None, :]
    return (d > 0).astype(np.float64) + 0.5 * (d == 0)
