"""RQ2 (pre-registration sections 4.2-4.4): episode scores of every fold model, percentile calibration, score fusion,
error overlap of two detectors on the same matched pairs, and the within-group permutation reference.

Everything matched-pair related (pairs, pair values, bootstrap) goes through comp.pairs; this module only builds the
per-episode scores that are handed to it and a few per-pair quantities.

Detectors of RQ2 and their score source (ONE numeric path for calibration and test scores):
  stac_single     STAC-Single = cumsum of the per-call tce (results/rep/calls.npz through comp.data); no fold models
  safe_lstm       SAFE-LSTM (TF32-emulated) per-call scores of every fold model and training seed,
                  $COMP_WORK/calib/scores_safe_lstm_allfolds.npz (W1, comp.rescore)
  actprobe_full   ActProbe full, $COMP_WORK/calib/scores_actprobe_full_allfolds.npz
Episode score at cutoff c = running max over calls 0..c-1 (all calls if the episode is shorter), as comp.data.

Calibration (4.4, task C1): for the model of fold k and cutoff c the calibration set is the VALIDATION part of fold k
(part[k, i] == 1) restricted to episodes still running at c (n_calls >= c); variant 'val_c2' keeps only its
campaign-2 episodes. A test episode is scored by the model of its test fold and converted with that fold's
calibration set; STAC-Single is converted with the same calibration episodes.

Percentile (mid-rank): p(x) = (#{y in C : y < x - tol} + 0.5 * #{y in C : |y - x| <= tol}) / |C|,
  tol = 0 for STAC-Single (exact), 1e-6 for learned scores (the pre-registered tie rule of section 2).
Fusion: mean of the members' percentiles (equal weights). Both episodes of a pair share a cell, hence a test fold
and a calibration set, so their fused scores lie on the same lattice of spacing 1 / (2 m |C|) for m members (1/(40|C|)
for the weight curve with w on a 0.05 grid), at least 5e-5 here. Fused scores are compared with TOL_PCT = 1e-9:
that counts exactly the lattice ties and absorbs float rounding (about 1e-16) and nothing else.
"""
from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path

import numpy as np

from comp import data as CD

DETS = ("stac_single", "safe_lstm", "actprobe_full")
LEARNED = ("safe_lstm", "actprobe_full")
LABEL = {"stac_single": "STAC-Single", "safe_lstm": "SAFE-LSTM", "actprobe_full": "ActProbe"}
TOL_RAW = {"stac_single": 0.0, "safe_lstm": 1e-6, "actprobe_full": 1e-6}
TOL_PCT = 1e-9
N_FOLDS = 5
SEEDS = (0, 1, 2)
CALIB_VARIANTS = ("val", "val_c2")


def calib_dir() -> Path:
    w = os.environ.get("COMP_WORK")
    if not w:
        raise RuntimeError("COMP_WORK is not set; source complementarity/env.sh")
    return Path(w) / "calib"


@lru_cache(maxsize=None)
def allfolds(det: str) -> dict:
    """Arrays of scores_<det>_allfolds.npz (learned detectors), rows aligned to comp.data.episodes()."""
    z = np.load(calib_dir() / f"scores_{det}_allfolds.npz", allow_pickle=False)
    out = {k: z[k] for k in ["keys", "off", "part", "test_fold", "n_calls", "label", "campaign", "in_E", "scores"]}
    keys = [str(k) for k in out["keys"]]
    assert keys == CD.episodes().key.tolist(), "episode order differs from episodes.csv"
    out["keys"] = np.array(keys, dtype=object)
    return out


@lru_cache(maxsize=1)
def meta() -> dict:
    """Episode-level arrays shared by every detector (checked identical across the two npz files and episodes.csv)."""
    a, b = allfolds("safe_lstm"), allfolds("actprobe_full")
    for k in ["off", "part", "test_fold", "n_calls", "label", "campaign", "in_E"]:
        assert np.array_equal(a[k], b[k]), f"{k} differs between the calibration files"
    e = CD.episodes()
    assert np.array_equal(a["n_calls"], e.n_calls.to_numpy())
    assert np.array_equal(a["label"], e.fail.to_numpy())
    fo = CD.folds()
    assert all(fo[k] == f"seen_{t}" for k, t in zip(a["keys"], a["test_fold"])), "test folds differ from comp.data"
    return dict(keys=a["keys"], part=a["part"], test_fold=a["test_fold"].astype(int), n_calls=a["n_calls"],
                fail=a["label"].astype(int), campaign=a["campaign"].astype(int), in_E=a["in_E"].astype(int),
                cell=np.array([f"{t}|init{i}" for t, i in zip(e.task, e.init)], dtype=object))


def _rmax_at(flat: np.ndarray, off: np.ndarray, c: int) -> np.ndarray:
    """(..., n_episodes) running max of flat[..., off[i]:off[i]+c] (all calls if the episode is shorter)."""
    n = len(off) - 1
    out = np.empty(flat.shape[:-1] + (n,))
    for i in range(n):
        lo, hi = off[i], min(off[i] + c, off[i + 1])
        assert hi > lo
        out[..., i] = flat[..., lo:hi].max(-1)
    return out


@lru_cache(maxsize=None)
def fold_scores(det: str, c: int) -> np.ndarray:
    """(5 folds, n_seeds, 3000) score at cutoff c of every fold model on every episode. STAC-Single has no model:
    (5, 1, 3000), the same values in every fold."""
    if det == "stac_single":
        pc = CD.per_call("stac_single")
        keys = meta()["keys"]
        v = np.array([pc[k][:c].max() for k in keys])
        return np.broadcast_to(v, (N_FOLDS, 1, len(v))).copy()
    z = allfolds(det)
    return _rmax_at(z["scores"], z["off"], c)


def test_scores(det: str, c: int) -> np.ndarray:
    """(n_seeds, 3000): each episode scored by the model of its test fold."""
    F = fold_scores(det, c)
    tf = meta()["test_fold"]
    return F[tf, :, np.arange(F.shape[2])].T


def calib_mask(c: int, fold: int, variant: str = "val") -> np.ndarray:
    """Calibration episodes of fold `fold` at cutoff c: validation part, still running at c (campaign 2 only for
    variant 'val_c2')."""
    m = meta()
    mask = (m["part"][fold] == 1) & (m["n_calls"] >= c)
    if variant == "val_c2":
        mask &= m["campaign"] == 2
    elif variant != "val":
        raise ValueError(variant)
    return mask


def midrank(x: np.ndarray, cal: np.ndarray, tol: float) -> np.ndarray:
    """Mid-rank percentile of each x in the calibration sample cal (formula in the module docstring)."""
    cal = np.sort(np.asarray(cal, float))
    x = np.asarray(x, float)
    less = np.searchsorted(cal, x - tol, side="left")          # y < x - tol
    leq = np.searchsorted(cal, x + tol, side="right")          # y <= x + tol
    return (less + 0.5 * (leq - less)) / len(cal)


@lru_cache(maxsize=None)
def percentiles(det: str, c: int, variant: str = "val") -> np.ndarray:
    """(n_seeds, 3000) percentile of every episode's test score in the calibration set of its test fold."""
    F = fold_scores(det, c)
    tf = meta()["test_fold"]
    T = test_scores(det, c)
    out = np.full(T.shape, np.nan)
    for k in range(N_FOLDS):
        m = calib_mask(c, k, variant)
        idx = np.flatnonzero(tf == k)
        for s in range(F.shape[1]):
            out[s, idx] = midrank(T[s, idx], F[k, s, m], TOL_RAW[det])
    assert np.isfinite(out).all()
    return out


def calib_percentiles(det: str, c: int, fold: int, seed: int, variant: str = "val") -> tuple:
    """(episode indices of the calibration set, their in-sample mid-rank percentiles) - for the exploratory
    logistic-regression weights, which are fitted on the validation part only."""
    F = fold_scores(det, c)
    m = calib_mask(c, fold, variant)
    s = 0 if det == "stac_single" else seed
    v = F[fold, s, m]
    return np.flatnonzero(m), midrank(v, v, TOL_RAW[det])


def calib_size(c: int, variant: str = "val") -> np.ndarray:
    """(3000,) size of the calibration set used for each episode."""
    tf = meta()["test_fold"]
    n = np.array([calib_mask(c, k, variant).sum() for k in range(N_FOLDS)])
    return n[tf]


def leak_check(c: int, variant: str = "val") -> dict:
    """Assert that no episode of a fold's test part (and no cell of it) enters that fold's calibration set."""
    m = meta()
    tf, cell = m["test_fold"], m["cell"]
    out = {}
    for k in range(N_FOLDS):
        cm = calib_mask(c, k, variant)
        test_k = tf == k
        n_overlap_ep = int((cm & test_k).sum())
        cells_test = set(cell[test_k])
        n_overlap_cell = len(set(cell[cm]) & cells_test)
        assert n_overlap_ep == 0 and n_overlap_cell == 0, f"leak in fold {k}"
        assert (m["part"][k][cm] == 1).all()
        out[f"seen_{k}"] = dict(n_calib=int(cm.sum()), n_calib_campaign1=int((cm & (m["campaign"] == 1)).sum()),
                                n_calib_campaign2=int((cm & (m["campaign"] == 2)).sum()),
                                n_calib_cells=len(set(cell[cm])), n_test_episodes=int(test_k.sum()),
                                n_test_cells=len(cells_test), calib_test_episode_overlap=n_overlap_ep,
                                calib_test_cell_overlap=n_overlap_cell)
    return out


def as_dicts(arr: np.ndarray) -> list:
    """(n_seeds, 3000) -> list of {episode key: value} (one per seed)."""
    keys = meta()["keys"]
    return [dict(zip(keys, row.tolist())) for row in np.atleast_2d(arr)]


@lru_cache(maxsize=1)
def failure_labels() -> dict:
    """{episode key: label record} from the failure taxonomy of part 2 (labels v3): campaign 1 from
    results/own/labels_v3.jsonl (bench libero_10), campaign 2 from results/rep/labels_c2.jsonl, as
    audit/scripts/rep_analysis.py load_smolvla. Record fields used here: type, t_event (env step or None)."""
    R = CD.audit_root()
    lab = {}
    for path, keep in [(R / "results/own/labels_v3.jsonl", lambda x: x.get("bench") == "libero_10"),
                       (R / "results/rep/labels_c2.jsonl", lambda x: True)]:
        with open(path) as f:
            for line in f:
                x = json.loads(line)
                if keep(x):
                    lab[x["key"]] = dict(type=x["type"], t_event=x.get("t_event"))
    return lab


# ----------------------------------------------------------------------------------------------------------------
# error overlap of two detectors on the same pairs (values 1 / 0.5 / 0 from comp.pairs)
def overlap_parts(va: np.ndarray, vb: np.ndarray) -> dict:
    """Per-pair shares of the four cells with ties split as a fair coin (value 0.5 = right with probability 1/2,
    independently for the two detectors). For pairs without ties these are 0/1 indicators."""
    va, vb = np.asarray(va, float), np.asarray(vb, float)
    return dict(both_right=va * vb, only_a=va * (1 - vb), only_b=(1 - va) * vb, both_wrong=(1 - va) * (1 - vb))


def disagreement(va, vb) -> np.ndarray:
    """Per pair: probability that exactly one detector is right (ties split as in overlap_parts)."""
    p = overlap_parts(va, vb)
    return p["only_a"] + p["only_b"]


def overlap_counts(va, vb) -> dict:
    """Counts of the four cells over pairs where neither detector ties, and the tie counts listed separately."""
    va, vb = np.asarray(va), np.asarray(vb)
    ta, tb = va == 0.5, vb == 0.5
    dec = ~ta & ~tb
    return dict(n_pairs=len(va), both_right=int((dec & (va == 1) & (vb == 1)).sum()),
                only_a=int((dec & (va == 1) & (vb == 0)).sum()), only_b=int((dec & (va == 0) & (vb == 1)).sum()),
                both_wrong=int((dec & (va == 0) & (vb == 0)).sum()), tie_a=int(ta.sum()), tie_b=int(tb.sum()),
                tie_any=int((ta | tb).sum()))


def phi_from_moments(a, b, ab):
    """Correlation of correctness from E[x_a], E[x_b], E[x_a x_b] (works element-wise on bootstrap arrays)."""
    a, b, ab = np.asarray(a, float), np.asarray(b, float), np.asarray(ab, float)
    den = np.sqrt(a * (1 - a) * b * (1 - b))
    return np.where(den > 0, (ab - a * b) / np.where(den > 0, den, 1.0), np.nan)


# ----------------------------------------------------------------------------------------------------------------
# permutation reference (4.3): permute ONE detector's pair judgements within groups
def within_group_permutations(groups: np.ndarray, n_perm: int, seed: int) -> np.ndarray:
    """(n_perm, n) index arrays: perm[r][j] = the pair whose judgement is moved to pair j; each permutation shuffles
    only inside the groups (e.g. tasks or cells), so every group keeps its own accuracy."""
    g = np.asarray(groups)
    n = len(g)
    _, gcode = np.unique(g, return_inverse=True)
    base = np.lexsort((np.arange(n), gcode))         # positions ordered by group (stable)
    rng = np.random.default_rng(seed)
    out = np.empty((n_perm, n), dtype=np.int64)
    for r in range(n_perm):
        idx = np.lexsort((rng.random(n), gcode))     # same group sizes, random order within each group
        perm = np.empty(n, dtype=np.int64)
        perm[base] = idx
        out[r] = perm
    return out
