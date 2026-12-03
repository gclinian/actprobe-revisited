"""Twin strata for F-twin / A5 (lead, S1-S3): per twin pair (same task + LIBERO init state, noise seeds 0 / 1)
  fix_disp = max over fixtures and xyz of |fixture position after reset, seed 0 - seed 1| (metres; fixture placement
             is sampled from the per-seed reset seed; set_init_state does not override it),
  obj_disp = max over movable objects and xyz of |object position at the first policy step, seed 0 - seed 1|,
  exact    = fix_disp == 0 and obj_disp <= 1e-6 ("exact twins"); otherwise "fixture-shifted twins".
Source: results/own/audit/dataset/extra (ownaudit_extra.py, float64 fixture_pos / float32 init_obj_pos).
"""
from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402
import numpy as np  # noqa: E402

OBJ_TOL = 1e-6


def _extra(r):
    stem = r["audit_id"].replace("/", "__").replace("|", "__")
    return np.load(O.DS / "extra" / r["suite"] / f"{stem}.npz", allow_pickle=False)


def twin_strata():
    """{group: dict(fix_disp, obj_disp, exact, suite, task, ids=(seed0 id, seed1 id), labels=(y0, y1))}"""
    tab = O.load_eps_table()
    by_g = defaultdict(dict)
    for r in tab:
        by_g[r["group"]][r["seed"]] = r
    out = {}
    for g, d in by_g.items():
        if 0 not in d or 1 not in d:
            continue
        a, c = d[0], d[1]
        ea, ec = _extra(a), _extra(c)
        fa, fc = ea["fixture_pos"], ec["fixture_pos"]
        fix = float(np.abs(fa - fc).max()) if fa.size and fa.shape == fc.shape else (0.0 if not fa.size and not fc.size else float("inf"))
        oa, oc = ea["init_obj_pos"].astype(np.float64), ec["init_obj_pos"].astype(np.float64)
        obj = float(np.abs(oa - oc).max()) if oa.size and oa.shape == oc.shape else 0.0
        out[g] = dict(fix_disp=fix, obj_disp=obj, exact=bool(fix == 0 and obj <= OBJ_TOL), suite=a["suite"],
                      task=a["task_id"], ids=(a["audit_id"], c["audit_id"]), labels=(a["label"], c["label"]),
                      lengths=(a["length"], c["length"]), init=a["init"])
    return out
