"""Experiment D analysis helpers: loading saved scores of results/audit_HS/runs. Metric primitives (windows,
snapping, pair counts, comparison matrix) are IMPORTED from experiment C's scripts/cv_lib.py (read-only) so that
the definitions are identical: cut_for (cohort T_g from C's folds_meta.json), window_scores, snap (TIE_TOL 1e-6),
u_pairs, fold_stats, comparison_matrix.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv_lib as CL  # noqa: E402,F401  (experiment C, read-only)

RUN = Path(__file__).resolve().parents[1]
HS = RUN / "results/audit_HS"
BENCHMARKS = ["pi05_robocasa", "pi05_robocasa_multistage"]
PROTOCOLS = ["seen", "unseen"]
SEEDS = [0, 1, 2]
TRAINED = ["safe_mlp", "safe_mlp_perstep", "safe_lstm", "safe_mlp_tdqc", "safe_lstm_tdqc"]
DETERMINISTIC = ["cosine_knn", "hs0_logreg", "hs0_3_logreg", "task_prior", "stac_cumsum", "step_index"]
DETECTORS = TRAINED + DETERMINISTIC
WINDOWS = CL.WINDOWS          # q005..q100, first_call, official_q25


def folds(b, protocol):
    return CL.folds(b, protocol)


def run_dir(b, fold, det, seed):
    src = "safe_mlp" if det == "safe_mlp_perstep" else det
    return HS / "runs" / b / fold / src / f"seed{seed}"


def _load(d, split, key):
    eps = json.loads((d / f"{split}.json").read_text())
    z = np.load(d / f"{split}.npz")
    sc = [z[f"{key}{j}"] for j in range(len(eps))]
    for s, e in zip(sc, eps):
        assert len(s) == e["length"], d
    return sc, eps


def available(b, fold, det, seed):
    if det in TRAINED:
        ss = SEEDS if seed == "ens" else [seed]
        return all((run_dir(b, fold, det, s) / "result.json").exists() for s in ss)
    return (run_dir(b, fold, det, 0) / "test.npz").exists()


def load_scores(b, fold, det, seed, split="test"):
    """Per-step scores of one (fold, detector, seed). seed 'ens' = per-step mean over seeds 0-2 (for safe_mlp:
    mean of the per-step g_t, then cumsum; identical to the mean of the cumsums up to float rounding)."""
    if det in TRAINED:
        key = "g" if det == "safe_mlp_perstep" or det == "safe_mlp" and seed == "ens" else "e"
        ss = SEEDS if seed == "ens" else [seed]
        parts = [_load(run_dir(b, fold, det, s), split, key) for s in ss]
        ids = [e["audit_id"] for e in parts[0][1]]
        for _, eps in parts[1:]:
            assert [e["audit_id"] for e in eps] == ids
        sc = [np.mean([p[0][j] for p in parts], axis=0) for j in range(len(ids))]
        if det == "safe_mlp" and seed == "ens":
            sc = [np.cumsum(s) for s in sc]
        eps = parts[0][1]
    else:
        sc, eps = _load(run_dir(b, fold, det, 0), split, "e")
    if split == "test":
        fx = json.loads((CL.CV / "folds" / b / f"{fold}.json").read_text())
        assert [e["audit_id"] for e in eps] == fx["test"], (b, fold, det, seed)
    return sc, eps


def seeds_of(det):
    return SEEDS + ["ens"] if det in TRAINED else ["det"]


def snapped(det):
    """C's convention: float-noise snapping before within-task ranking only for learned neural probe scores."""
    return det in TRAINED
