"""Experiment E (run-level evidence vs task prior): shared definitions.

Reuses experiment C's folds / loaders / metric primitives by import (scripts/cv_common.py, scripts/cv_lib.py);
nothing of C is edited. Outputs live in results/runlevel/.
"""
import json
import os
import math
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
CV = Path(os.environ.get("AP_CV_ROOT") or RUN / "results/audit_CV")  # [exp-G0J] root switch for the GPU-1 valid trees (default unchanged)
RL = Path(os.environ.get("AP_RL_ROOT") or RUN / "results/runlevel")  # [exp-G0J] root switch for the GPU-1 valid trees (default unchanged)
LOGS = RUN / "logs/runlevel"
BENCHMARKS = ["pi0_libero", "openvla_libero", "groot_robocasa", "pi05_robocasa", "pi05_robocasa_multistage"]
SEEDS = [0, 1, 2]

# trained evidence models: name -> (feature set, objective)
#   feature set '2'   = official 2-feature input [action_norm (ACM), chunk_mse (TCE)]  (ep["raw"])
#   feature set 'all' = all shipped per-step scalars (10; OpenVLA 6)                   (ep["raw10"] / ep["raw_full"])
#   objective  'pool' = official per-step BCE (pooled), 'bal' = task-balanced episode weights,
#              'res'  = per-step BCE on logit b_g + f (b_g fixed train-split task logit)
EV_MODELS = {
    "ev_bal2": ("2", "bal"), "ev_bal10": ("all", "bal"),
    "ev_res2": ("2", "res"), "ev_res10": ("all", "res"),
    "ev_pool2": ("2", "pool"), "ev_pool10": ("all", "pool"),
}
COMP_BASES = ["ev_bal2", "ev_res2", "ev_bal10", "ev_res10"]
COMP = [f"comp_{f}" for f in COMP_BASES]
COMPKNN = [f"compknn_{f}" for f in COMP_BASES]          # differs from comp_* only on unseen folds
DERIVED_DET = ["stac_tasknorm"]                          # deterministic, seen protocol only
C_PROBES = ["full", "feat_lang", "feat_only", "lang_only"]
C_BASELINES = ["task_prior", "lang_logreg", "lang_knn", "step_index", "stac_cumsum", "tce", "acm", "tce_cal", "acm_cal"]
# ev_pool2 == C's feat_only (bit-compatibility verified in the smoke test, see JOURNAL) -> C's runs are reused
REUSE_FROM_C = {"ev_pool2": "feat_only"}
VAL_MIN_PAIRS = 20


def full_key(benchmark):
    return "raw_full" if benchmark == "openvla_libero" else "raw10"


def run_dir(b, fold, model, seed):
    return RL / "runs" / b / fold / model / f"seed{seed}"


def logit(p):
    return math.log(p / (1 - p))


def dump(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=1, allow_nan=True, default=float) + "\n")
    tmp.replace(path)


def task_offsets(train_eps):
    """b_g = logit((n_fail + 1) / (n + 2)) of the TRAIN split per task; global = logit(unsmoothed train rate)."""
    cnt = {}
    for e in train_eps:
        n, f = cnt.get(e["task_id"], (0, 0))
        cnt[e["task_id"]] = (n + 1, f + int(e["label"]))
    b = {t: logit((f + 1) / (n + 2)) for t, (n, f) in cnt.items()}
    rate = sum(int(e["label"]) for e in train_eps) / len(train_eps)
    return b, logit(rate), cnt


def balanced_weights(train_eps):
    """w_i = 1 / (2 n_{g,y} n_tasks_both); tasks with one outcome in train get 0. Returns (w list, info)."""
    n = {}
    for e in train_eps:
        k = (e["task_id"], int(e["label"]))
        n[k] = n.get(k, 0) + 1
    tasks = sorted({e["task_id"] for e in train_eps})
    both = [t for t in tasks if n.get((t, 0), 0) > 0 and n.get((t, 1), 0) > 0]
    G = len(both)
    assert G > 0, "no task with both outcomes in train"
    w = [(1.0 / (2 * n[(e["task_id"], int(e["label"]))] * G)) if e["task_id"] in both else 0.0 for e in train_eps]
    # assert the specification: every (task, outcome) cell of a both-outcome task sums to 1/(2G), total 1
    tot = {}
    for e, wi in zip(train_eps, w):
        k = (e["task_id"], int(e["label"]))
        tot[k] = tot.get(k, 0.0) + wi
    for t in both:
        for y in (0, 1):
            assert abs(tot[(t, y)] - 1 / (2 * G)) < 1e-12, (t, y, tot[(t, y)])
    for t in tasks:
        if t not in both:
            assert all(wi == 0.0 for e, wi in zip(train_eps, w) if e["task_id"] == t)
    assert abs(sum(w) - 1.0) < 1e-9, sum(w)
    info = dict(n_tasks=len(tasks), n_tasks_both=G, tasks_both=both,
                tasks_zero_weight=[t for t in tasks if t not in both],
                n_zero_weight_eps=sum(1 for x in w if x == 0.0), sum_w=sum(w))
    return w, info
