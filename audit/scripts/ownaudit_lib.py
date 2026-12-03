"""F-audit: route experiment C's analysis code (scripts/cv_lib.py and the cv_metrics / cv_alarms functions that use it;
imported, NOT edited) to results/own/audit. install() rebinds cv_lib's module-level paths, settings, detector lists
and windows (same mechanism as scripts/rl_lib.py). All metric / window / tie / pair definitions stay C's:
  episode score = max over the first c = min(L, cut) calls; cohort T_g = the suite's step limit in calls;
  atrisk = L >= uncapped cut; pooled = all failure-success pairs of a test fold; within = same-task pairs;
  probe scores are float-noise snapped (TIE_TOL 1e-6) before within-task ranking.
Added windows (fixed number of policy calls, the same for every task): k005, k010, k020 -> cut = K.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv_lib as L  # noqa: E402
import ownaudit_common as O  # noqa: E402

PROBES = ["full", "feat_only", "lang_only", "safe_mlp", "safe_lstm"]
ACTPROBE = ["full", "feat_only", "lang_only"]
SAFE = ["safe_mlp", "safe_lstm"]
BASELINES = ["task_prior", "step_index", "tce", "stac_single", "acm", "samp_var", "samp_var_cum", "stac_multi", "stac_energy",
             "instr_gap", "hs0_logreg", "init_knn"]
SEEN_ONLY = {"init_knn"}
KS = [5, 10, 20]
WINDOWS = [f"q{int(round(q * 100)):03d}" for q in L.QS] + [f"k{k:03d}" for k in KS] + ["first_call", "official_q25"]
_orig_cut_for = L.cut_for


def cut_for(eps, window, b):
    if window.startswith("k"):
        K = int(window[1:])
        Ls = np.array([e["length"] for e in eps])
        raw = np.full(len(eps), K, int)
        return np.minimum(raw, Ls), raw
    return _orig_cut_for(eps, window, b)


def install():
    L.CV = O.AUD
    L.BENCHMARKS = O.settings() + O.virtual_settings()
    L.UNSEEN_GROUPS = {b: O.N_UNSEEN for b in L.BENCHMARKS}
    L.PROBES = list(PROBES)
    L.BASELINES = list(BASELINES)
    L.WINDOWS = list(WINDOWS)
    L.PER_TASK_EMB = set(L.BENCHMARKS)
    L.cut_for = cut_for
    # lead 10:00 / 11:35: probes are trained only for the settings in train_settings.json (all40); partial probe runs
    # of other real settings (none started so far) are ignored; virtual all40@<suite> settings carry the all40 probes
    tsp = O.AUD / "train_settings.json"
    if tsp.exists():
        trained = set(json.loads(tsp.read_text())["train"])
        if not getattr(L, "_orig_available", None):
            L._orig_available = L.available

        def available(b, fold, det, seed, _t=trained):
            if det in L.PROBES and "@" not in b and b not in _t:
                return False
            return L._orig_available(b, fold, det, seed)
        L.available = available
    L.meta.cache_clear()
    return L
