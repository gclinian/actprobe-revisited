"""[exp-E2] Metrics on SAFE's benchmark.

* paper(...)      SAFE's own metric function (utils/metrics.py:eval_scores_roc_prc through
                  scripts/safeown_safeimport.safe_falert): falert_early_roc_auc = pooled ROC-AUC of max(s[:T]) with
                  T = task_min_step (the task's shortest rollout over all 500, SAFE's set_task_min_step).
* cut_safe(...)   the same per-rollout value max(s[:T]) (for bootstrap; pooled AUROC of it equals SAFE's value, checked).
* within_safecut  round 4's pair-weighted same-task AUROC at SAFE's cut (scripts/safeown_g4_analyze_lib.within_auc).
* run_q(...)      the audit's same-task still-running AUROC (scripts/cv_lib RUN(q)): cut c = max(1, ceil(q T_g)) with
                  T_g = longest rollout of the task (= 104 calls), rollouts with L >= c only, window max s[:c], pairs
                  inside one task, ties 0.5; learned float scores tie-snapped at 1e-6 as in the audit (cv_lib.snap),
                  baselines not.
* fcp_alarm(...)  round 4's replica of SAFE's functional conformal procedure (eval_functional_conformal: calibrated
                  on val_seen successes, 30 / 70 split, Tfunc modulation, mean regression, 'by earliest stop'),
                  alpha = 0.2 -> detection flag per rollout (copied from scripts/safeown_g4_analyze.py:fcp_far).
"""
import math

import numpy as np
from sklearn.metrics import roc_auc_score

from . import data as D

ALPHA_CP = 0.2


def _CL():
    import cv_lib as CL  # noqa: E402  (audited snap / u_pairs / fold_stats)
    return CL


def safe_rolls(ids):
    by = {int(r.mp4_path): r for r in D.safe_rollouts()}
    return [by[i] for i in ids]


def paper(ids_by_split, scores_by_split, name="m"):
    """SAFE's metric through SAFE's function. ids_by_split: {split: [idx]}, scores_by_split: {split: [per-call arr]}."""
    SI = D._safeimport()
    rb = {k: safe_rolls(v) for k, v in ids_by_split.items()}
    sb = {k: [np.asarray(s, np.float64) for s in v] for k, v in scores_by_split.items()}
    lg = SI.safe_falert(rb, sb, name)
    return {k: float(lg[f"falert_early_roc_auc/{name}_{k}"]) for k in ids_by_split}


def cut_safe(scores, eps):
    return np.array([float(np.max(np.asarray(s)[: e["T"]])) for s, e in zip(scores, eps)])


def pooled_auc(v, y):
    return float(roc_auc_score(y, v)) if len(set(y)) == 2 else float("nan")


def within_safecut(v, y, task):
    from safeown_g4_analyze_lib import within_auc
    return within_auc(v, y, task)


def run_q_units(scores, eps, q, snap=False, T_g=None):
    """(U, pairs) of the same-task still-running AUROC at q."""
    CL = _CL()
    T_g = T_g or D.cohort_T_g()
    c = np.array([max(1, math.ceil(q * T_g[e["task_id"]])) for e in eps])
    L = np.array([e["length"] for e in eps])
    m = L >= c
    v = np.array([float(np.max(np.asarray(s)[:cc])) for s, cc in zip(scores, c)])
    y = np.array([int(e["label"]) for e in eps])
    t = np.array([e["task_id"] for e in eps])
    st = CL.fold_stats(v[m], CL.snap(v[m]) if snap else v[m], y[m], t[m])
    return st["u_within"], st["p_within"]


def run_q(scores, eps, q, snap=False):
    u, p = run_q_units(scores, eps, q, snap)
    return u / p if p else float("nan")


def run_q_values(scores, eps, q):
    """per-rollout window values and the at-risk mask (for the bootstrap)."""
    T_g = D.cohort_T_g()
    c = np.array([max(1, math.ceil(q * T_g[e["task_id"]])) for e in eps])
    L = np.array([e["length"] for e in eps])
    v = np.array([float(np.max(np.asarray(s)[:cc])) for s, cc in zip(scores, c)])
    return v, L >= c


def within_pairs(v, y, task, snap=False):
    CL = _CL()
    st = CL.fold_stats(v, CL.snap(v) if snap else v, y, task)
    return st["u_within"] / st["p_within"] if st["p_within"] else float("nan")


# ------------------------------------------------------------------------------------- functional conformal
def fcp_alarm(cal_succ_scores, test_scores, test_eps, seed, alpha=ALPHA_CP):
    """Copy of scripts/safeown_g4_analyze.py:fcp_far (round 4): returns the per-rollout detection flag."""
    SI = D._safeimport()
    allS = list(cal_succ_scores) + list(test_scores)
    Lm = max(len(s) for s in allS)
    pad = lambda s: np.pad(np.asarray(s), (0, Lm - len(s)), mode="edge")  # noqa: E731  (dtype kept, as round 4)
    cal = np.array([pad(s) for s in cal_succ_scores])
    test = np.array([pad(s) for s in test_scores])
    rng_state = np.random.get_state()
    np.random.seed(seed)
    np.random.shuffle(cal)
    np.random.set_state(rng_state)
    n1 = int(len(cal) * 0.3)
    band = SI.FunctionalPredictor(SI.ModulationType.Tfunc, SI.RegressionType.Mean).get_one_sided_prediction_band(
        cal[:n1], cal[n1:], alpha, lower_bound=False)
    det = test >= band
    for i, e in enumerate(test_eps):
        det[i, e["T"]:] = False
    return det.any(1)


def far_per_task(det, eps, min_succ=1):
    y = np.array([int(e["label"]) for e in eps])
    t = np.array([e["task_id"] for e in eps])
    out = {}
    for g in np.unique(t):
        mk = (t == g) & (y == 0)
        if mk.sum() >= min_succ:
            out[str(g)] = (float(det[mk].mean()), int(mk.sum()))
    return out
