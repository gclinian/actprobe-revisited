"""Read-only access to the replicated SmolVLA LIBERO-10 rollouts and the per-call detector scores of parts 1-3.

Every path goes through the environment variable ACTPROBE_AUDIT_ROOT (the run directory of parts 1-3). Nothing is
ever written there; this module only reads.

Inputs (relative to ACTPROBE_AUDIT_ROOT):
  results/rep/episodes.csv                       3,000 LIBERO-10 episodes (10 tasks x 50 initial states x 6 seeds)
  results/rep/calls.npz                          per-call raw signals; keys (3000), off (3001), tce, ...
  results/rep_probes/cache/scores_<name>.npz     per-call scores of the learned probes: keys, off, fold, seed0-2

Detectors (names used everywhere in comp):
  stac_single         STAC-Single = cumulative sum of the per-call tce (audit/scripts/rep_analysis.py, Data.series:
                      stac_single = np.cumsum(tce)); deterministic, no training seeds
  tce                 per-call tce (deterministic)
  actprobe_full       ActProbe, full input           (cache scores_full.npz)
  actprobe_feat_only  ActProbe, [ACM, TCE] only      (cache scores_feat_only.npz)
  actprobe_lang_only  ActProbe, language only        (cache scores_lang_only.npz; sanity detector, always 0.5)
  safe_mlp            SAFE-MLP                       (cache scores_safe_mlp.npz)
  safe_lstm           SAFE-LSTM, TF32-emulated scores = the main rows of part 2 (cache scores_safe_lstm_tf32emu.npz)
  safe_lstm_fp32      SAFE-LSTM, plain CPU fp32 scores (sensitivity row of part 2; cache scores_safe_lstm.npz)
Learned detectors have training seeds 0, 1, 2; seed "ens" = mean of the three seeds' per-call scores.

Episode score at cutoff c (calls): running maximum of the per-call score over calls 0..c-1. An episode that ended
before c calls is scored over all its calls (as audit/scripts/rep_probes.py rmax_at = max(series[:c])).

Tie tolerance of the pair comparison (pre-registration section 2): 0 (exact equality) for stac_single / tce,
1e-6 for the learned probes.
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Mapping

import numpy as np
import pandas as pd

LEARNED_CACHE = {
    "actprobe_full": "full",
    "actprobe_feat_only": "feat_only",
    "actprobe_lang_only": "lang_only",
    "safe_mlp": "safe_mlp",
    "safe_lstm": "safe_lstm_tf32emu",
    "safe_lstm_fp32": "safe_lstm",
}
DETERMINISTIC = ("stac_single", "tce")
LEARNED = tuple(LEARNED_CACHE)
DETECTORS = DETERMINISTIC + LEARNED
SEEDS = (0, 1, 2)
TIE_TOL = {**{d: 0.0 for d in DETERMINISTIC}, **{d: 1e-6 for d in LEARNED}}
NAMES = {"stac_single": "STAC-Single", "tce": "tce", "actprobe_full": "ActProbe full",
         "actprobe_feat_only": "ActProbe feat_only", "actprobe_lang_only": "ActProbe lang_only (sanity)",
         "safe_mlp": "SAFE-MLP", "safe_lstm": "SAFE-LSTM", "safe_lstm_fp32": "SAFE-LSTM (CPU fp32, sensitivity)"}
REPLAN = 10          # env steps per policy call
LIMIT_STEPS = 500    # LIBERO-10 step limit
LIMIT_CALLS = LIMIT_STEPS // REPLAN
CUTOFF_MAIN = 13     # q = 0.25: ceil(0.25 * 500 / 10)
CUTOFF_SECOND = 25   # q = 0.50


def cutoff_of_fraction(q: float) -> int:
    """Cutoff in policy calls for a fraction q of the step limit: ceil(q * 500 / 10) (rep_analysis.cut_of)."""
    import math
    return max(1, math.ceil(q * LIMIT_STEPS / REPLAN))


def audit_root() -> Path:
    r = os.environ.get("ACTPROBE_AUDIT_ROOT")
    if not r:
        raise RuntimeError("ACTPROBE_AUDIT_ROOT is not set; source complementarity/env.sh")
    return Path(r)


def _rep() -> Path:
    return audit_root() / "results" / "rep"


def _cache() -> Path:
    return audit_root() / "results" / "rep_probes" / "cache"


# ----------------------------------------------------------------------------------------------------------------
@lru_cache(maxsize=1)
def episodes() -> pd.DataFrame:
    """The episode table (3,000 rows, row order of episodes.csv). Columns of episodes.csv plus
    cell = (task, init) tuple. Do not modify the returned frame in place (it is cached); copy it first."""
    df = pd.read_csv(_rep() / "episodes.csv")
    assert len(df) == 3000 and df.key.is_unique
    df["cell"] = list(zip(df.task, df.init.astype(int)))
    return df


def episodes_E() -> pd.DataFrame:
    """Episodes of set E (in_E == 1; 2,750 rows)."""
    e = episodes()
    return e[e.in_E == 1]


class _Ragged:
    """Per-call values of many episodes stored as one flat array with offsets."""

    def __init__(self, keys, off, values: dict):
        self.keys = [str(k) for k in keys]
        self.pos = {k: i for i, k in enumerate(self.keys)}
        self.off = np.asarray(off, np.int64)
        self.values = values
        assert len(self.off) == len(self.keys) + 1
        for v in values.values():
            assert len(v) == self.off[-1]

    def series(self, name, key) -> np.ndarray:
        i = self.pos[key]
        return self.values[name][self.off[i]:self.off[i + 1]]


def _running_max_flat(v, off):
    """Running max restarted at every episode boundary, computed once per array."""
    out = np.empty_like(v, dtype=np.float64)
    for i in range(len(off) - 1):
        lo, hi = off[i], off[i + 1]
        out[lo:hi] = np.maximum.accumulate(v[lo:hi])
    return out


def running_max_at(rm: np.ndarray, off: np.ndarray, c: int) -> np.ndarray:
    """Per-episode value at cutoff c from a flat running-max array: rm[min(off[i] + c, off[i+1]) - 1]."""
    lo = off[:-1]
    hi = np.minimum(off[1:], lo + c)
    if np.any(hi <= lo):
        raise ValueError("an episode has no calls")
    return rm[hi - 1]


@lru_cache(maxsize=1)
def _calls() -> _Ragged:
    z = np.load(_rep() / "calls.npz", allow_pickle=False)
    tce = np.asarray(z["tce"], np.float64)
    off = np.asarray(z["off"], np.int64)
    stac = np.empty_like(tce)
    for i in range(len(off) - 1):
        stac[off[i]:off[i + 1]] = np.cumsum(tce[off[i]:off[i + 1]])
    return _Ragged(z["keys"], off, {"tce": tce, "stac_single": stac})


@lru_cache(maxsize=None)
def _learned(det: str) -> tuple:
    z = np.load(_cache() / f"scores_{LEARNED_CACHE[det]}.npz", allow_pickle=False)
    vals = {s: np.asarray(z[f"seed{s}"], np.float64) for s in SEEDS}
    vals["ens"] = np.mean([vals[s] for s in SEEDS], axis=0)
    rg = _Ragged(z["keys"], z["off"], vals)
    fold = dict(zip(rg.keys, [str(f) for f in z["fold"]]))
    return rg, fold


@lru_cache(maxsize=None)
def _rm_cache(det: str, seed):
    rg = _calls() if det in DETERMINISTIC else _learned(det)[0]
    name = det if det in DETERMINISTIC else seed
    return rg, _running_max_flat(rg.values[name], rg.off)


def _check(det, seed):
    if det not in DETECTORS:
        raise KeyError(f"unknown detector {det!r}; choose from {DETECTORS}")
    if det in DETERMINISTIC and seed is not None:
        raise ValueError(f"{det} is deterministic: use seed=None")
    if det in LEARNED and seed not in SEEDS + ("ens",):
        raise ValueError(f"{det} needs seed in 0, 1, 2 or 'ens'")


def per_call(det: str, seed=None) -> dict:
    """{episode key: per-call score array (float64)}. seed: None for stac_single / tce; 0, 1, 2 or 'ens' otherwise."""
    _check(det, seed)
    rg = _calls() if det in DETERMINISTIC else _learned(det)[0]
    name = det if det in DETERMINISTIC else seed
    return {k: rg.series(name, k) for k in rg.keys}


def score_at(det: str, c: int, seed=None) -> dict:
    """{episode key: score at cutoff c} = running max of the per-call score over calls 0..c-1 (fewer if the
    episode is shorter). seed: None for stac_single / tce; 0, 1, 2 or 'ens' for learned detectors."""
    _check(det, seed)
    if c < 1:
        raise ValueError("cutoff c must be >= 1")
    rg, rm = _rm_cache(det, seed)
    return dict(zip(rg.keys, running_max_at(rm, rg.off, c).tolist()))


def scores_at(det: str, c: int) -> list | dict:
    """Seed-aware convenience: deterministic -> one dict; learned -> [dict seed 0, seed 1, seed 2]."""
    if det in DETERMINISTIC:
        return score_at(det, c)
    return [score_at(det, c, s) for s in SEEDS]


def folds() -> dict:
    """{episode key: test fold ('seen_0'..'seen_4')}: the fold whose TEST part holds the episode's cell (every
    learned score of the episode comes from that fold's model). Asserted identical across all learned caches."""
    ref = _learned("actprobe_full")[1]
    for d in LEARNED:
        f = _learned(d)[1]
        assert f == ref, f"fold arrays differ between caches ({d})"
    return dict(ref)


def tie_tol(det: str) -> float:
    """Tie tolerance of a known detector (0 for stac_single / tce, 1e-6 for learned ones)."""
    return TIE_TOL[det]


def episode_scores_table(c: int, detectors=DETECTORS) -> pd.DataFrame:
    """Wide table: one row per episode (key, task, init, seed, fail, n_calls, in_E, fold) and one column per
    detector (deterministic) or detector__seed{0,1,2} / detector__ens (learned) with the score at cutoff c."""
    e = episodes()[["key", "task", "init", "seed", "fail", "n_calls", "in_E"]].copy()
    fo = folds()
    e["fold"] = e.key.map(fo)
    for d in detectors:
        if d in DETERMINISTIC:
            e[d] = e.key.map(score_at(d, c))
        else:
            for s in SEEDS + ("ens",):
                e[f"{d}__{'ens' if s == 'ens' else f'seed{s}'}"] = e.key.map(score_at(d, c, s))
    return e


def as_mapping(x) -> Mapping:
    """Accept a dict {key: score} or a pandas Series indexed by key."""
    if isinstance(x, pd.Series):
        return x.to_dict()
    return x
