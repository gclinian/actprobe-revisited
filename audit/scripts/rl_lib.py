"""E: route experiment C's analysis code (cv_lib / cv_metrics / cv_bootstrap / cv_alarms, imported, not edited) to
experiment E's detectors. install() rebinds cv_lib's module-level detector lists and det_dir(); all metric /
window / tie / bootstrap / alarm definitions stay C's.

Learned detectors (ev_*, comp_*, compknn_*) are treated as probes: seeds 0-2 + 'ens' (per-step mean of the three
seed score arrays), TIE_TOL snapping within task (they are float32-derived sigmoid scores like C's probes).
stac_tasknorm is deterministic (baseline).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv_lib as L  # noqa: E402
import rl_common as R  # noqa: E402

EV = list(R.EV_MODELS)
LEARNED = EV + R.COMP + R.COMPKNN
_orig_det_dir = L.det_dir
CFG = dict(runs=R.RL / "runs", derived=R.RL / "derived", reuse_c=True)


def det_dir(b, fold, det, seed):
    if det in R.C_PROBES or det in R.C_BASELINES:
        return _orig_det_dir(b, fold, det, seed)
    if det in R.REUSE_FROM_C and CFG["reuse_c"]:
        return _orig_det_dir(b, fold, R.REUSE_FROM_C[det], seed)
    if det in EV:
        return CFG["runs"] / b / fold / det / f"seed{seed}"
    if det in R.COMPKNN and fold.startswith("seen"):
        det = det.replace("compknn_", "comp_")      # identical prior on seen folds
    if det in R.COMP or det in R.COMPKNN:
        return CFG["derived"] / b / fold / det / f"seed{seed}"
    if det in R.DERIVED_DET:
        return CFG["derived"] / b / fold / det
    raise KeyError(det)


_orig_folds = L.folds


def install(runs=None, derived=None, reuse_c=True, only_folds=None):
    """only_folds (smoke): restrict every analysis to these fold names."""
    if only_folds is not None:
        L.folds = lambda b, protocol: [f for f in _orig_folds(b, protocol) if f in only_folds]
    if runs is not None:
        CFG["runs"] = Path(runs)
    if derived is not None:
        CFG["derived"] = Path(derived)
    CFG["reuse_c"] = reuse_c
    L.PROBES = list(R.C_PROBES) + LEARNED
    L.BASELINES = list(R.C_BASELINES) + list(R.DERIVED_DET)
    L.det_dir = det_dir
    return L
