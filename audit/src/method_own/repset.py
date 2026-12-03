"""[exp-E3] The exact-replicate set E of LIBERO-10 scenes (rep_common.py definition) from the feature store.

E of a (task, init) = noise seeds {0, 2, 3, 4, 5} (campaign 1 seed 0 + campaign 2 seeds 2-5, same scene by
construction) + seed 1 when it is an exact twin of seed 0: fixture positions identical and first-step object
positions within 1e-6 (ownaudit_twinlib.twin_strata rule; scene arrays are PRIVILEGED simulator state used only to
define the replicate set, never as a feature). Seed 1 of the other tasks is the fixture-shifted rollout (not in E).
"""
from __future__ import annotations

import numpy as np

EXACT_SEEDS = (0, 2, 3, 4, 5)
OBJ_TOL = 1e-6


def exact_twin(e0, e1):
    fa, fc = np.asarray(e0["scene_fixture_pos"]), np.asarray(e1["scene_fixture_pos"])
    fix = float(np.abs(fa - fc).max()) if fa.size and fa.shape == fc.shape else (0.0 if not fa.size and not fc.size else float("inf"))
    oa, oc = np.asarray(e0["scene_obj0"], np.float64), np.asarray(e1["scene_obj0"], np.float64)
    obj = float(np.nanmax(np.abs(oa - oc))) if oa.shape == oc.shape else float("inf")
    return bool(fix == 0 and obj <= OBJ_TOL), fix, obj


def in_E(eps):
    """eps: list of LIBERO-10 episode dicts (store.episode). Returns {uid: bool} and {scene: exact_twin or None}."""
    by = {}
    for e in eps:
        by.setdefault(e["scene"], {})[e["seed"]] = e
    out, tw = {}, {}
    for g, d in by.items():
        ex = None
        if 0 in d and 1 in d:
            ex = exact_twin(d[0], d[1])[0]
        tw[g] = ex
        for s, e in d.items():
            out[e["uid"]] = (s in EXACT_SEEDS) or (s == 1 and bool(ex))
    return out, tw
