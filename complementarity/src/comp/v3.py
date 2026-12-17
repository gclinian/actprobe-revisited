"""Phase 3 (v3, EXPLORATORY): shared loader for analyses A (cross-seed score replacement) and B (outcome-controlled
visual swap). Specification: docs/plan/PLAN_1223_V3.md (sections 3, 5, 6); documentation and acceptance:
docs/experiments/10_final_v3/foundation.md.

This module only WRAPS verified code (comp.data, comp.pairs, comp.pairing, comp.rq3_data); it re-implements neither
the pairs nor the bootstrap. Every loader asserts its invariants and fails loudly.

Inputs (read only):
  $COMP_WORK/rq3/scores/main/lstm-{M4,M6,M7}-c{13,25}.npz   test-fold scores of the phase-1 RQ3 main run
  $COMP_WORK/rq3/dataset.npz, $COMP_WORK/rq3/splits.json     episode order, folds, cells
  <ACTPROBE_AUDIT_ROOT>/results/rep/episodes.csv              (through comp.data.episodes())

Row order everywhere = episodes.csv order = the row order of the score files (N = 3,000).
Scores: field 'score' (S = 3 training seeds 0, 1, 2; each episode scored by the model whose TEST fold holds its
scene). 'score_allfolds' rows of training / validation parts are never returned.

    from comp import v3
    ep = v3.episodes()                  # one row per episode
    el = v3.eligible(13)                # (N,) bool: in E and n_calls >= 13
    s = v3.oof("M7", 13)                # (3, N) test-fold scores at the cutoff
    T = v3.pair_table(13)               # comp.pairing.PairTable: within-scene then cross-scene pairs
    v = v3.pair_values(s, T.pairing("cross"))      # (3, n_pairs) values h(s_f, s_s)
    e = v3.estimate(v, T.pairing("cross"))         # seed mean + the 2,000 resamples of every earlier number
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from comp import data as CD, pairing as PG, pairs as CP, rq3_data as RD

GROUPS = ("M4", "M6", "M7")
CUTOFFS = (13, 25)
SEEDS = (0, 1, 2)
TOL = 1e-6
N_EPISODES = 3000
N_SCENES = 500
CALL0_CUTOFF = 13          # call0() reads the per-call scores of the c = 13 run (see call0_check())
_KEY_RE = re.compile(r"^(?P<task>.+)\|seed(?P<seed>\d+)\|init(?P<init>\d+)$")


# ----------------------------------------------------------------------------------------------------------------
# paths
def rq3_root() -> Path:
    return RD.default_root()


def score_path(group: str, c: int) -> Path:
    assert group in GROUPS and c in CUTOFFS, (group, c)
    return rq3_root() / "scores" / "main" / f"lstm-{group}-c{c}.npz"


def input_files() -> dict:
    """{name relative to COMP_WORK or to the audit root: absolute Path} of every input this module reads."""
    f = {f"rq3/scores/main/lstm-{g}-c{c}.npz": score_path(g, c) for c in CUTOFFS for g in GROUPS}
    f["rq3/dataset.npz"] = rq3_root() / "dataset.npz"
    f["rq3/splits.json"] = rq3_root() / "splits.json"
    f["<audit root>/results/rep/episodes.csv"] = CD.audit_root() / "results" / "rep" / "episodes.csv"
    return f


# ----------------------------------------------------------------------------------------------------------------
@lru_cache(maxsize=8)
def _score_file(group: str, c: int) -> dict:
    with np.load(score_path(group, c), allow_pickle=False) as z:
        out = {k: z[k] for k in ("keys", "test_fold", "seeds", "score", "config", "part", "percall_allfolds")}
    out["keys"] = out["keys"].astype(str)
    out["config"] = out["config"].astype(str)
    N = len(out["keys"])
    assert N == N_EPISODES, (group, c, N)
    assert out["score"].shape == (len(SEEDS), N), (group, c, out["score"].shape)
    assert np.isfinite(out["score"]).all(), f"{group} c={c}: non-finite test score"
    assert out["seeds"].tolist() == list(SEEDS), f"{group} c={c}: training seeds {out['seeds'].tolist()}"
    # the test fold of every episode is the only fold whose part is TEST
    tf = out["test_fold"]
    assert np.all((out["part"] == RD.PART_TEST).sum(0) == 1), f"{group} c={c}: not exactly one test fold"
    assert np.array_equal(np.argmax(out["part"] == RD.PART_TEST, axis=0), tf), f"{group} c={c}: part != test_fold"
    return out


@lru_cache(maxsize=1)
def _episodes() -> pd.DataFrame:
    e = CD.episodes()
    cl, g_task, tasks = CP.cells()
    gix = {g: i for i, g in enumerate(cl)}
    keys = e.key.astype(str).to_numpy()
    assert len(keys) == N_EPISODES and len(set(keys)) == N_EPISODES, "episode keys are not unique"
    parsed = [_KEY_RE.match(k) for k in keys]
    assert all(parsed), "a key does not match <task>|seed<s>|init<i>"
    noise = np.array([int(m["seed"]) for m in parsed])
    init = np.array([int(m["init"]) for m in parsed])
    assert np.array_equal(noise, e.seed.to_numpy()), "noise seed parsed from the key != episodes.csv seed"
    assert np.array_equal(init, e.init.to_numpy()), "init parsed from the key != episodes.csv init"
    assert all(m["task"] == t for m, t in zip(parsed, e.task)), "task parsed from the key != episodes.csv task"
    g = np.array([gix[x] for x in e.cell])
    fo = CD.folds()
    fold = np.array([int(str(fo[k]).split("_")[-1]) for k in keys])
    # score files: same key order and test fold in all six
    for grp in GROUPS:
        for c in CUTOFFS:
            z = _score_file(grp, c)
            assert np.array_equal(z["keys"], keys), f"{grp} c={c}: key order differs from episodes.csv"
            assert np.array_equal(z["test_fold"], fold), f"{grp} c={c}: test_fold differs from comp.data.folds()"
    # dataset.npz
    d = RD.load_dataset()
    assert np.array_equal(d.keys, keys), "dataset.npz key order differs"
    assert np.array_equal(d.fold, fold) and np.array_equal(d.cell_id, g), "dataset.npz fold / cell differ"
    assert np.array_equal(d.fail, e.fail.to_numpy()) and np.array_equal(d.in_E, e.in_E.to_numpy())
    assert np.array_equal(d.n_calls, e.n_calls.to_numpy())
    # splits.json: test cells of fold k are exactly the scenes whose episodes have test fold k
    sp = json.loads((rq3_root() / "splits.json").read_text())
    for k in range(RD.N_FOLDS):
        tc = set(sp["folds"][f"seen_{k}"]["test_cells"])
        assert tc == set(g[fold == k].tolist()), f"splits.json test cells of fold {k} differ"
    for gg in np.unique(g):
        assert len(set(fold[g == gg].tolist())) == 1, f"scene {gg} spans two test folds"
    out = pd.DataFrame(dict(row=np.arange(N_EPISODES), key=keys, task=e.task.astype(str).to_numpy(),
                            task_id=e.task_id.to_numpy(), init=init, g=g, noise_seed=noise,
                            campaign=e.campaign.to_numpy(), fold=fold, n_calls=e.n_calls.to_numpy().astype(int),
                            fail=e.fail.to_numpy().astype(int), in_E=e.in_E.to_numpy().astype(int)))
    return out


def episodes() -> pd.DataFrame:
    """One row per episode in the row order of the score files (a copy; safe to modify).
    Columns: row, key, task, task_id, init, g (scene index = comp.pairs.cells() order), noise_seed (parsed from the
    key), campaign, fold (test fold 0-4), n_calls, fail (1 = failure), in_E."""
    return _episodes().copy()


def eligible(c: int) -> np.ndarray:
    """(N,) bool: in set E and n_calls >= c (specification section 3)."""
    e = _episodes()
    return (e.in_E.to_numpy() == 1) & (e.n_calls.to_numpy() >= int(c))


def oof(group: str, c: int) -> np.ndarray:
    """(3, N) float64 test-fold scores at cutoff c (field 'score'), rows = training seeds 0, 1, 2. A copy."""
    _episodes()                      # runs the order / fold assertions once
    return np.array(_score_file(group, c)["score"], np.float64)


def config(group: str, c: int) -> np.ndarray:
    """(5, 3) selected grid configuration of every (fold, training seed) (field 'config' of the score file)."""
    return _score_file(group, c)["config"].copy()


def call0(group: str) -> np.ndarray:
    """(3, N) per-call score at call 0 (the first policy call) from the TEST-fold model of the c = 13 run: the
    episode score at c = 1 (running max over call 0 only). Analysis A, c = 1 row. The c = 25 run has its own models;
    their call-0 scores differ (call0_check())."""
    z = _score_file(group, CALL0_CUTOFF)
    tf = z["test_fold"]
    pc = z["percall_allfolds"]                                      # (5, S, N, c)
    x = pc[tf, :, np.arange(len(tf)), 0].T.astype(np.float64)       # (S, N)
    assert np.isfinite(x).all(), "call 0 missing for an episode"
    return x


def call0_check(group: str) -> dict:
    """Describes (does not assume) how the call-0 score of the c = 13 run relates to (a) the same run's test score
    and (b) the call-0 score of the c = 25 run (separately trained models)."""
    a = call0(group)
    z25 = _score_file(group, 25)
    tf = z25["test_fold"]
    b = z25["percall_allfolds"][tf, :, np.arange(len(tf)), 0].T.astype(np.float64)
    z13 = _score_file(group, 13)
    rm13 = np.nanmax(z13["percall_allfolds"][tf, :, np.arange(len(tf)), :].transpose(1, 0, 2), axis=-1)
    same_cfg = int((z13["config"] == z25["config"]).sum())
    return dict(group=group,
                c13_running_max_vs_score_maxabs=float(np.abs(rm13 - oof(group, 13)).max()),
                call0_le_score_c13=bool((a <= oof(group, 13) + 1e-12).all()),
                call0_c13_vs_c25_maxabs=float(np.abs(a - b).max()),
                call0_c13_vs_c25_corr=float(np.corrcoef(a.ravel(), b.ravel())[0, 1]),
                call0_c13_vs_c25_identical_frac=float((a == b).mean()),
                same_config_c13_c25_of_15=same_cfg)


def h(a, b, tol: float = TOL) -> np.ndarray:
    """Comparison of the specification: 1 if a > b + tol, 0.5 if |a - b| <= tol, 0 otherwise (comp.pairs)."""
    return CP.compare_scores(a, b, tol)


# ----------------------------------------------------------------------------------------------------------------
# pairs and bootstrap (thin wrappers: the SAME pairs and the SAME resamples as every earlier number)
@lru_cache(maxsize=4)
def pair_table(c: int) -> PG.PairTable:
    """comp.pairing.eligible_pairs(c): within-scene pairs (asserted identical to comp.pairs.build_pairs(c)) followed
    by cross-scene pairs (same task, same test fold, different scene). .pairing('within' | 'cross').

    The result is cached (lru_cache): every call with the same c returns the SAME shared PairTable object, not a
    copy. Do not modify it or its arrays in place (a later call would see the change); derive new tables with
    .pairing('within' | 'cross') or .subset(mask), which copy the arrays (boolean indexing). Note that
    .pairing('same_task') returns the shared object itself and the .info dict is shared by every derived table."""
    return PG.eligible_pairs(int(c))


def pair_table_from(mask: np.ndarray, c: int) -> PG.PairTable:
    """Pairs of comp.pairing's rule built on the episodes where mask is True (others treated as not in E), e.g.
    mask = episodes().noise_seed != 1. Scene indices and the bootstrap columns stay those of the full data."""
    e = PG.real_episode_frame()
    m = np.asarray(mask, bool)
    assert m.shape == (len(e),)
    e = e.copy()
    e.loc[~m, "in_E"] = 0
    return PG.build_pair_table(e, int(c), n_scenes_total=N_SCENES)


def boot_weights() -> dict:
    """{'init': (2000, 500), 'task': (2000, 500)} multiplicities (comp.pairs.boot_weights(); seed 20261118; scenes
    within task). Columns = scene index g."""
    W = CP.boot_weights()
    assert W["init"].shape == (CP.N_BOOT, N_SCENES) and CP.BOOT_SEED == 20261118
    return W


def pair_values(score: np.ndarray, T: PG.PairTable, tol: float = TOL) -> np.ndarray:
    """(S, n_pairs) values h(score[f], score[s]) of an (S, N) score array (comp.pairing.pair_values_seeds)."""
    return PG.pair_values_seeds(score, T, tol)


def boot_distribution(values, T: PG.PairTable, scheme: str = "init") -> np.ndarray:
    """(B,) or (K, B): weighted pair mean per resample; within-scene pair weight w_i, cross-scene w_i * w_j
    (comp.pairing.boot_distribution)."""
    return PG.boot_distribution(values, T, scheme, boot_weights()[scheme])


def estimate(values_seeds, T: PG.PairTable, schemes=("init", "task")) -> PG.Est:
    """Seed mean of the pair mean with its bootstrap distributions (comp.pairing.estimate); Est supports a - b."""
    return PG.estimate(values_seeds, T, schemes)


# ----------------------------------------------------------------------------------------------------------------
# populations
def scene_counts(c: int, mask: np.ndarray | None = None) -> pd.DataFrame:
    """Per scene g: task, fold, n_E, n_elig (eligible runs), n_F / n_S (eligible failures / successes), all_elig
    (every E member eligible at c). mask restricts the episodes (e.g. noise seed != 1)."""
    e = _episodes()
    m = np.ones(len(e), bool) if mask is None else np.asarray(mask, bool)
    el = eligible(c) & m
    inE = (e.in_E.to_numpy() == 1) & m
    df = pd.DataFrame(dict(g=e.g, task=e.task, fold=e.fold, inE=inE, el=el, F=el & (e.fail.to_numpy() == 1),
                           S=el & (e.fail.to_numpy() == 0)))
    out = df.groupby("g").agg(task=("task", "first"), fold=("fold", "first"), n_E=("inE", "sum"),
                              n_elig=("el", "sum"), n_F=("F", "sum"), n_S=("S", "sum")).reset_index()
    out["all_elig"] = out.n_E == out.n_elig
    return out


def scenes_B(c: int) -> pd.DataFrame:
    """Population of analysis B: scenes with at least two eligible failures and two eligible successes at c, with
    n_pairs = n_F n_S, n_quad = n_F n_S (n_F - 1)(n_S - 1) (ordered (F, S, F', S'), F' != F, S' != S) and
    n_ordered = n_elig (n_elig - 1) ordered (receiver, donor) runs."""
    s = scene_counts(c)
    s = s[(s.n_F >= 2) & (s.n_S >= 2)].copy()
    s["n_pairs"] = s.n_F * s.n_S
    s["n_quad"] = s.n_F * s.n_S * (s.n_F - 1) * (s.n_S - 1)
    s["n_ordered"] = s.n_elig * (s.n_elig - 1)
    return s.reset_index(drop=True)


def cross_pairs_A(c: int, mask: np.ndarray | None = None, all_elig_only: bool = False) -> tuple:
    """Population of analysis A: (PairTable of cross-scene pairs whose two scenes each have >= 2 eligible runs,
    donors_f (n,), donors_s (n,)) where donors = eligible runs of that scene minus the run itself.
    mask: episodes kept (e.g. noise_seed != 1; applied to the pairs AND to the donor counts).
    all_elig_only: keep only scenes all of whose E members (within mask) are eligible at c."""
    T = (pair_table(c) if mask is None else pair_table_from(mask, c)).pairing("cross")
    sc = scene_counts(c, mask).set_index("g")
    ok = sc.n_elig >= 2
    if all_elig_only:
        ok &= sc.all_elig
    okset = set(sc.index[ok].tolist())
    keep = np.array([a in okset and b in okset for a, b in zip(T.gf.tolist(), T.gs.tolist())], bool)
    TA = T.subset(keep)
    el = eligible(c) if mask is None else eligible(c) & np.asarray(mask, bool)
    assert el[TA.f_idx].all() and el[TA.s_idx].all(), "a pair member is not eligible"
    n_el = sc.n_elig.to_dict()
    df = np.array([n_el[x] - 1 for x in TA.gf.tolist()], int)
    ds = np.array([n_el[x] - 1 for x in TA.gs.tolist()], int)
    return TA, df, ds
