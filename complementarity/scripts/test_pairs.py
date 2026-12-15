"""Self-tests of comp.pairs / comp.data on synthetic data (hand-computable cases). No data files are read.

  source complementarity/env.sh
  $COMP_PY -B complementarity/scripts/test_pairs.py            # synthetic tests only (about 1 s)
  $COMP_PY -B complementarity/scripts/test_pairs.py --data     # also checks on the real data (reads ACTPROBE_AUDIT_ROOT)

Exit status 0 = all tests passed.
"""
from __future__ import annotations

import argparse
import sys
import traceback

import numpy as np
import pandas as pd

from comp import data as CD
from comp import pairs as CP

TESTS = []


def test(f):
    TESTS.append(f)
    return f


def close(a, b, tol=1e-12):
    return abs(float(a) - float(b)) <= tol


# --------------------------------------------------------------------------------------------------------------
# synthetic world: 2 tasks; task A has cells (A,0), (A,1); task B has cell (B,0)
#   (A,0): f1 (fail, 50 calls), s1 (success, 20 calls), s2 (success, 10 calls), x1 (not in E, fail)
#   (A,1): f2 (fail, 50 calls), s3 (success, 30 calls)
#   (B,0): f3, f4 (fail), s4 (success, 15 calls)
EPS = pd.DataFrame([
    ("f1", "A", 0, 1, 50, 1), ("s1", "A", 0, 0, 20, 1), ("s2", "A", 0, 0, 10, 1), ("x1", "A", 0, 1, 50, 0),
    ("f2", "A", 1, 1, 50, 1), ("s3", "A", 1, 0, 30, 1),
    ("f3", "B", 0, 1, 50, 1), ("f4", "B", 0, 1, 50, 1), ("s4", "B", 0, 0, 15, 1),
], columns=["key", "task", "init", "fail", "n_calls", "in_E"])
EPS["cell"] = list(zip(EPS.task, EPS.init))


def install_synthetic(weights=None):
    """Point comp at the synthetic episode table and (optionally) hand-made bootstrap weights."""
    CD.episodes = lambda: EPS
    for f in (CP.cells, CP.all_pairs, CP.build_pairs, CP.boot_weights):
        if hasattr(f, "cache_clear"):
            f.cache_clear()
    if weights is not None:
        CP.boot_weights = lambda n_boot=CP.N_BOOT, seed=CP.BOOT_SEED: weights
    else:
        _, g_task, _ = CP.cells()
        W = CP.boot_weights_raw(g_task, 4000, 7)
        CP.boot_weights = lambda n_boot=CP.N_BOOT, seed=CP.BOOT_SEED: W


@test
def t_compare_scores_ties():
    v = CP.compare_scores([1, 0, 0, 1 + 5e-7, 1 + 5e-7, 1 - 2e-6], [0, 0, 1, 1, 1, 1], tol=0.0)
    assert v.tolist() == [1, 0.5, 0, 1, 1, 0], v
    v = CP.compare_scores([1 + 5e-7, 1 - 5e-7, 1 + 2e-6, 1 - 2e-6], [1, 1, 1, 1], tol=1e-6)
    assert v.tolist() == [0.5, 0.5, 1, 0], v
    try:
        CP.compare_scores([np.nan], [0], 0.0)
        raise AssertionError("NaN accepted")
    except ValueError:
        pass


@test
def t_running_max_at_cutoff():
    v = np.array([0.1, 0.5, 0.2, 0.3, 0.9, 0.0, 0.0])    # episode 1: 4 calls, episode 2: 3 calls
    off = np.array([0, 4, 7])
    rm = CD._running_max_flat(v, off)
    assert CD.running_max_at(rm, off, 1).tolist() == [0.1, 0.9]
    assert CD.running_max_at(rm, off, 2).tolist() == [0.5, 0.9]
    assert CD.running_max_at(rm, off, 4).tolist() == [0.5, 0.9]
    assert CD.running_max_at(rm, off, 100).tolist() == [0.5, 0.9]     # shorter episodes: all calls
    v2 = np.array([0.3, 0.1, 0.4, 0.2])
    rm2 = CD._running_max_flat(v2, np.array([0, 4]))
    assert CD.running_max_at(rm2, np.array([0, 4]), 3).tolist() == [0.4]


@test
def t_pairs_built_by_hand():
    install_synthetic()
    P = CP.all_pairs()
    got = sorted(zip(P.f_key, P.s_key))
    assert got == sorted([("f1", "s1"), ("f1", "s2"), ("f2", "s3"), ("f3", "s4"), ("f4", "s4")]), got   # x1 not in E
    P12 = CP.build_pairs(12)          # s2 (10 calls) drops out
    assert sorted(zip(P12.f_key, P12.s_key)) == sorted([("f1", "s1"), ("f2", "s3"), ("f3", "s4"), ("f4", "s4")])
    P16 = CP.build_pairs(16)          # s4 (15 calls) drops out
    assert sorted(zip(P16.f_key, P16.s_key)) == sorted([("f1", "s1"), ("f2", "s3")])
    assert (P16.n_pairs, P16.n_cells, P16.n_tasks) == (2, 2, 1)
    C = CP.common_pairs(12, 16)
    assert sorted(zip(C.f_key, C.s_key)) == sorted(zip(P16.f_key, P16.s_key)) and C.c == 16
    P10 = CP.build_pairs(10)          # n_calls >= c is inclusive
    assert P10.n_pairs == 5


@test
def t_auroc_by_hand_and_bootstrap_by_hand():
    # one bootstrap resample, hand-made weights over cells [(A,0), (A,1), (B,0)]
    W = {"init": np.array([[2.0, 0.0, 1.0]]), "task": np.array([[0.0, 0.0, 2.0]])}
    install_synthetic(W)
    P = CP.build_pairs(10)            # pairs (f1,s1) (f1,s2) (f2,s3) (f3,s4) (f4,s4)
    sc = dict(f1=0.5, s1=0.5, s2=0.7, f2=0.9, s3=0.1, f3=0.2, f4=0.3, s4=0.25)
    v = CP.pair_values(sc, P, 0.0)
    exp = {("f1", "s1"): 0.5, ("f1", "s2"): 0.0, ("f2", "s3"): 1.0, ("f3", "s4"): 0.0, ("f4", "s4"): 1.0}
    assert v.tolist() == [exp[(f, s)] for f, s in zip(P.f_key, P.s_key)]
    st = CP.evaluate(sc, P, tol=0.0, levels=(0.95,))
    assert close(st.point, 2.5 / 5) and st.n_ties == 1
    # init resample: cell (A,0) twice (sum 0.5 over 2 pairs) + (B,0) once (sum 1 over 2 pairs) -> (2*0.5+1)/(2*2+2)
    assert close(st.lo("init"), 2.0 / 6) and close(st.hi("init"), 2.0 / 6)
    # task resample: task B twice -> (2*1)/(2*2) = 0.5
    assert close(st.lo("task"), 0.5)


@test
def t_perfect_and_chance_detectors():
    install_synthetic()
    P = CP.build_pairs(10)
    perfect = {k: float(f) for k, f in zip(EPS.key, EPS.fail)}
    st = CP.evaluate(perfect, P, tol=0.0)
    assert st.point == 1.0 and all(v == (1.0, 1.0) for v in st.ci.values())
    inverse = {k: 1.0 - x for k, x in perfect.items()}
    assert CP.evaluate(inverse, P, tol=0.0).point == 0.0
    const = {k: 0.3 for k in EPS.key}
    st = CP.evaluate(const, P, tol=0.0)
    assert st.point == 0.5 and all(v == (0.5, 0.5) for v in st.ci.values()) and st.n_ties == P.n_pairs


@test
def t_random_detector_near_half():
    # large synthetic world: 20 tasks x 30 cells, 3 fails and 3 successes per cell, random scores
    rng = np.random.default_rng(0)
    rows = []
    for t in range(20):
        for i in range(30):
            for j in range(6):
                rows.append((f"T{t}|{i}|{j}", f"T{t:02d}", i, int(j < 3), 50, 1))
    big = pd.DataFrame(rows, columns=["key", "task", "init", "fail", "n_calls", "in_E"])
    big["cell"] = list(zip(big.task, big.init))
    CD.episodes = lambda: big
    for f in (CP.cells, CP.all_pairs, CP.build_pairs):
        f.cache_clear()
    _, g_task, _ = CP.cells()
    W = CP.boot_weights_raw(g_task, 1000, 1)
    CP.boot_weights = lambda n_boot=CP.N_BOOT, seed=CP.BOOT_SEED: W
    P = CP.build_pairs(13)
    assert P.n_pairs == 20 * 30 * 9
    sc = dict(zip(big.key, rng.random(len(big))))
    st = CP.evaluate(sc, P, tol=1e-6)
    assert abs(st.point - 0.5) < 0.03, st.point
    lo, hi = st.ci[("init", 0.95)]
    lo2, hi2 = st.ci[("init", 0.975)]
    assert lo < 0.5 < hi and lo2 <= lo and hi2 >= hi, (lo, hi, lo2, hi2)
    # seeds: the seed-mean interval is the interval of the mean per-pair values
    seeds = [dict(zip(big.key, rng.random(len(big)))) for _ in range(3)]
    sm = CP.evaluate(seeds, P, tol=1e-6)
    M = CP.pair_value_matrix(seeds, P, 1e-6)
    ref = CP.bootstrap(M.mean(0), P)
    assert close(sm.point, M.mean()) and sm.ci == ref.ci
    assert np.allclose(sm.per_seed, M.mean(1)) and close(sm.sd_seeds, np.std(M.mean(1), ddof=1))
    install_synthetic()


@test
def t_paired_difference_invariance():
    install_synthetic()
    P = CP.build_pairs(10)
    rng = np.random.default_rng(3)
    a = dict(zip(EPS.key, rng.random(len(EPS))))
    b = dict(zip(EPS.key, rng.random(len(EPS))))
    da = CP.evaluate(a, P, tol=0.0)
    db = CP.evaluate(b, P, tol=0.0)
    dab = CP.difference(a, b, P, tol_a=0.0, tol_b=0.0)
    dba = CP.difference(b, a, P, tol_a=0.0, tol_b=0.0)
    assert close(dab.point, da.point - db.point) and close(dab.point, -dba.point)
    for k in dab.ci:      # mirror image on the same resamples
        assert close(dab.ci[k][0], -dba.ci[k][1]) and close(dab.ci[k][1], -dba.ci[k][0])
    daa = CP.difference(a, a, P, tol_a=0.0, tol_b=0.0)
    assert daa.point == 0 and all(v == (0.0, 0.0) for v in daa.ci.values())
    # per resample, the difference distribution = distribution(A) - distribution(B) (same resamples)
    va, vb = CP.pair_values(a, P, 0.0), CP.pair_values(b, P, 0.0)
    for sc in CP.SCHEMES:
        assert np.allclose(CP.bootstrap_distribution(va - vb, P, sc),
                           CP.bootstrap_distribution(va, P, sc) - CP.bootstrap_distribution(vb, P, sc),
                           equal_nan=True)
    # monotone transform of the scores changes nothing
    a2 = {k: np.exp(3 * x) for k, x in a.items()}
    assert CP.evaluate(a2, P, tol=0.0).ci == da.ci


@test
def t_boot_weights_structure():
    g_task = np.array([0, 0, 0, 1, 1, 2])
    W = CP.boot_weights_raw(g_task, 500, 20261118)
    assert W["init"].shape == (500, 6)
    assert np.all(W["init"][:, :3].sum(1) == 3) and np.all(W["init"][:, 3:5].sum(1) == 2) and np.all(W["init"][:, 5] == 1)
    T = W["task"]
    assert np.all(T[:, 0] == T[:, 1]) and np.all(T[:, 3] == T[:, 4])
    assert np.all(T[:, [0, 3, 5]].sum(1) == 3)
    W2 = CP.boot_weights_raw(g_task, 500, 20261118)
    assert all(np.array_equal(W[k], W2[k]) for k in W)


@test
def t_percentile_levels():
    x = np.arange(1001, dtype=float)
    assert CP.percentile_ci(x, 0.95) == (25.0, 975.0)
    assert CP.percentile_ci(x, 0.975) == (12.5, 987.5)
    assert CP.percentile_ci(np.array([np.nan, 1.0, 1.0]), 0.95) == (1.0, 1.0)


@test
def t_evaluate_new_and_missing_keys():
    install_synthetic()
    sc = dict(f1=0.5, s1=0.5, s2=0.7, f2=0.9, s3=0.1, f3=0.2, f4=0.3, s4=0.25)
    # baseline by name needs the real data, so use baseline=None here
    df = CP.evaluate_new(sc, 10, tol=0.0, baseline=None)
    assert list(df.row) == ["detector"] and close(df.point.iloc[0], 0.5) and int(df.n_pairs.iloc[0]) == 5
    assert {"init_lo", "init_hi", "task_lo", "task_hi", "init_lo_975", "task_hi_975"} <= set(df.columns)
    bad = dict(sc)
    del bad["s4"]
    try:
        CP.evaluate(bad, 10, tol=0.0)
        raise AssertionError("missing key accepted")
    except KeyError:
        pass
    try:
        CP.evaluate(sc, 10)
        raise AssertionError("dict without tol accepted")
    except ValueError:
        pass


def data_tests():
    """Checks on the real data (reads ACTPROBE_AUDIT_ROOT)."""
    import importlib
    importlib.reload(CD)
    importlib.reload(CP)
    e = CD.episodes()
    assert len(e) == 3000 and int(e.in_E.sum()) == 2750
    cl, g_task, tasks = CP.cells()
    assert len(cl) == 500 and len(tasks) == 10
    for c, exp in [(13, (1190, 188, 10)), (25, (815, 151, 10))]:
        P = CP.build_pairs(c)
        assert (P.n_pairs, P.n_cells, P.n_tasks) == exp, (c, P.n_pairs, P.n_cells, P.n_tasks)
    st = CP.evaluate("stac_single", 13)
    assert round(st.point, 3) == 0.607, st.point
    # stac_single = cumsum(tce): score at c = sum of the first c tce values when tce >= 0
    tce = CD.per_call("tce")
    s13 = CD.score_at("stac_single", 13)
    k = e.key.iloc[0]
    assert close(s13[k], np.max(np.cumsum(tce[k])[:13]))
    d = CP.evaluate_new([CD.score_at("safe_lstm", 13, s) for s in CD.SEEDS], 13, tol=1e-6)
    assert round(d.point.iloc[0], 3) == 0.578 and round(100 * d.point.iloc[1], 1) == -2.9, d
    print("data tests passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", action="store_true")
    a = ap.parse_args()
    orig = (CD.episodes, CP.boot_weights)
    fails = 0
    for t in TESTS:
        try:
            t()
            print(f"ok    {t.__name__}")
        except Exception:
            fails += 1
            print(f"FAIL  {t.__name__}")
            traceback.print_exc()
    CD.episodes, CP.boot_weights = orig
    print(f"{len(TESTS) - fails} / {len(TESTS)} synthetic tests passed")
    if a.data:
        data_tests()
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
