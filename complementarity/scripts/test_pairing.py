"""Self-tests of comp.pairing (phase 2, batch 1): pair construction and the weighted scene / task bootstrap.

  source complementarity/env.sh
  $COMP_PY -B complementarity/scripts/test_pairing.py            # synthetic tests only (seconds, no data read)
  $COMP_PY -B complementarity/scripts/test_pairing.py --data     # also checks on the real data (reads ACTPROBE_AUDIT_ROOT)

The bootstrap tests compare the vectorised statistic with a brute-force evaluation that MATERIALISES every resampled
data set: scene i drawn w_i times becomes w_i separate copies; pairs are formed inside each copy and between copies of
different scenes of the same task and fold; pairs between two copies of the same scene are not formed (this is what the
weight w_i, not w_i^2, of a within-scene pair means). For the task bootstrap a task drawn m times becomes m copies and
pairs are formed inside one copy only. The tests fail if the weights are wrong (checked by a sensitivity test that
feeds deliberately wrong weight rules). Exit status 0 = all tests passed.
"""
from __future__ import annotations

import argparse
import sys
import traceback

import numpy as np
import pandas as pd

from comp import pairs as CP
from comp import pairing as PG

TESTS = []


def test(f):
    TESTS.append(f)
    return f


# --------------------------------------------------------------------------------------------------------------
def synthetic(seed=0, n_tasks=3, scenes_per_task=6, reps=4, ties=True):
    """Random world: scenes split over 2 folds per task, replicates with random outcome / length / score."""
    rng = np.random.default_rng(seed)
    rows, g = [], 0
    for t in range(n_tasks):
        for s in range(scenes_per_task):
            fold = s % 2
            for r in range(reps):
                fail = int(rng.random() < 0.45)
                n_calls = int(rng.integers(8, 30))
                score = float(rng.integers(0, 5) / 4) if ties else float(rng.random())
                in_E = int(rng.random() < 0.9)
                rows.append(dict(key=f"t{t}|s{s}|r{r}", g=g, task=f"T{t}", fold=fold, fail=fail, n_calls=n_calls,
                                 in_E=in_E, score=score))
            g += 1
    return pd.DataFrame(rows)


def task_index_of_scenes(eps):
    gt = eps.groupby("g").task.first().sort_index()
    tasks = sorted(gt.unique())
    return np.array([tasks.index(t) for t in gt])


def brute_force(eps, c, W, scheme, tol=0.0):
    """Materialise every resample and compute the pair-mean of the resampled data set. Returns (B,)."""
    E = eps[eps.in_E == 1]
    by_scene = {g: df for g, df in E.groupby("g")}
    scene_task = eps.groupby("g").task.first().to_dict()
    out = np.full(W.shape[0], np.nan)
    for b in range(W.shape[0]):
        copies = []                     # (copy id, scene, task-copy id, episode rows)
        if scheme == "init":
            for g, df in by_scene.items():
                for k in range(int(W[b, g])):
                    copies.append(((g, k), g, scene_task[g], df))
        else:                            # task: copy k of the task holds copy k of all its scenes
            for g, df in by_scene.items():
                for k in range(int(W[b, g])):
                    copies.append(((g, k), g, (scene_task[g], k), df))
        vals = []
        for cid_f, g_f, tk_f, df_f in copies:
            F = df_f[df_f.fail == 1]
            for cid_s, g_s, tk_s, df_s in copies:
                if scheme == "init":
                    if scene_task[g_f] != scene_task[g_s]:
                        continue
                    if g_f == g_s and cid_f != cid_s:
                        continue          # two copies of the same scene: no pair
                else:
                    if tk_f != tk_s:
                        continue          # pairs only inside one copy of a task
                    if g_f == g_s and cid_f != cid_s:
                        continue
                S = df_s[(df_s.fail == 0) & (df_s.n_calls >= c)]
                for f in F.itertuples():
                    for s in S.itertuples():
                        if f.fold != s.fold:
                            continue
                        d = f.score - s.score
                        vals.append(1.0 if d > tol else (0.5 if d >= -tol else 0.0))
        out[b] = np.mean(vals) if vals else np.nan
    return out


def table_values(eps, T, tol=0.0):
    sc = eps.score.to_numpy()
    return CP.compare_scores(sc[T.f_idx], sc[T.s_idx], tol)


# --------------------------------------------------------------------------------------------------------------
@test
def pairs_hand_case():
    """Hand-computable case: fold restriction, still-running rule, within / cross flags, exclusion counts."""
    eps = pd.DataFrame([
        # key, g, task, fold, fail, n_calls, in_E
        ("a_f", 0, "A", 0, 1, 50, 1), ("a_s", 0, "A", 0, 0, 30, 1), ("a_short", 0, "A", 0, 0, 10, 1),
        ("b_f", 1, "A", 0, 1, 50, 1), ("b_s", 1, "A", 0, 0, 20, 1), ("b_notE", 1, "A", 0, 0, 40, 0),
        ("c_s", 2, "A", 1, 0, 40, 1), ("c_f", 2, "A", 1, 1, 50, 1),
        ("d_f", 3, "B", 0, 1, 50, 1),
    ], columns=["key", "g", "task", "fold", "fail", "n_calls", "in_E"])
    T = PG.build_pair_table(eps, 13)
    got = set(zip(T.f_key, T.s_key, T.within))
    want = {("a_f", "a_s", True), ("b_f", "b_s", True), ("a_f", "b_s", False), ("b_f", "a_s", False),
            ("c_f", "c_s", True)}
    assert got == want, got
    ex = T.info["excluded"]["A"]
    # different folds (success running): a_f-c_s, b_f-c_s, c_f-a_s, c_f-b_s
    assert ex["excluded_diff_fold"] == 4, ex
    # not running (a_short), same fold: a_f-a_short within, b_f-a_short cross
    assert ex["excluded_not_running_within"] == 1 and ex["excluded_not_running_cross"] == 1, ex
    assert T.n_scenes == 3 and T.n_tasks == 1
    # within-scene pairs come first, ordered by scene
    assert list(T.within) == [True, True, True, False, False]
    assert list(T.gf[:3]) == [0, 1, 2]


@test
def bootstrap_matches_brute_force_init():
    for seed in range(3):
        eps = synthetic(seed)
        T = PG.build_pair_table(eps, 13)
        assert (~T.within).sum() > 0 and T.within.sum() > 0
        W = CP.boot_weights_raw(task_index_of_scenes(eps), 40, 100 + seed)["init"]
        v = table_values(eps, T)
        fast = PG.boot_distribution(v, T, "init", W)
        slow = brute_force(eps, 13, W, "init")
        assert np.allclose(fast, slow, atol=1e-12, equal_nan=True), np.max(np.abs(fast - slow))
        # the same for the two subsets alone (statistic restricted to within / cross pairs)
        for name in ("within", "cross"):
            Ts = T.pairing(name)
            fs = PG.boot_distribution(table_values(eps, Ts), Ts, "init", W)
            e2 = eps.copy()
            # brute force of a subset: drop the other kind by giving it no eligible partner -> compute directly
            sl = brute_force_subset(eps, 13, W, "init", within=(name == "within"))
            assert np.allclose(fs, sl, atol=1e-12, equal_nan=True), (name, np.nanmax(np.abs(fs - sl)))


def brute_force_subset(eps, c, W, scheme, within: bool):
    """Brute force restricted to within-scene (same original scene) or cross-scene pairs."""
    E = eps[eps.in_E == 1]
    by_scene = {g: df for g, df in E.groupby("g")}
    scene_task = eps.groupby("g").task.first().to_dict()
    out = np.full(W.shape[0], np.nan)
    for b in range(W.shape[0]):
        copies = [((g, k), g, df) for g, df in by_scene.items() for k in range(int(W[b, g]))]
        vals = []
        for cid_f, g_f, df_f in copies:
            for cid_s, g_s, df_s in copies:
                if scene_task[g_f] != scene_task[g_s] or (g_f == g_s) != within:
                    continue
                if g_f == g_s and cid_f != cid_s:
                    continue
                F = df_f[df_f.fail == 1]
                S = df_s[(df_s.fail == 0) & (df_s.n_calls >= c)]
                for f in F.itertuples():
                    for s in S.itertuples():
                        if f.fold == s.fold:
                            d = f.score - s.score
                            vals.append(1.0 if d > 0 else (0.5 if d >= 0 else 0.0))
        out[b] = np.mean(vals) if vals else np.nan
    return out


@test
def bootstrap_matches_brute_force_task():
    for seed in range(3):
        eps = synthetic(seed + 10)
        T = PG.build_pair_table(eps, 13)
        W = CP.boot_weights_raw(task_index_of_scenes(eps), 40, 200 + seed)["task"]
        v = table_values(eps, T)
        fast = PG.boot_distribution(v, T, "task", W)
        slow = brute_force(eps, 13, W, "task")
        assert np.allclose(fast, slow, atol=1e-12, equal_nan=True), np.max(np.abs(fast - slow))


@test
def wrong_weights_are_detected():
    """Sensitivity of the brute-force comparison: squaring the within weight, or using w_i alone for cross pairs,
    must give a different distribution (otherwise the tests above could not catch a weight error)."""
    eps = synthetic(5, ties=False)
    T = PG.build_pair_table(eps, 13)
    W = CP.boot_weights_raw(task_index_of_scenes(eps), 40, 7)["init"]
    v = table_values(eps, T)
    slow = brute_force(eps, 13, W, "init")
    Wu, u = PG.combo_weights(T, W, "product")
    G = W.shape[1]
    code = T.gf * G + T.gs
    uc = np.unique(code)
    i, j = uc // G, uc % G
    for wrong in (W[:, i] * W[:, j],                     # within weight w_i^2
                  np.where((i == j)[None, :], W[:, i], W[:, i])):   # cross weight w_i only
        N = np.bincount(u, minlength=len(uc)).astype(float)
        S = np.bincount(u, weights=v, minlength=len(uc))
        bt = (wrong @ S) / (wrong @ N)
        assert not np.allclose(bt, slow, atol=1e-9, equal_nan=True), "a wrong weight rule was not detected"


@test
def all_weights_one_is_plain_mean():
    eps = synthetic(3)
    T = PG.build_pair_table(eps, 13)
    v = table_values(eps, T)
    W = np.ones((5, eps.g.max() + 1))
    for sc in ("init", "task"):
        bt = PG.boot_distribution(v, T, sc, W)
        assert np.allclose(bt, v.mean(), atol=1e-14), (sc, bt)
    Tw = T.pairing("within")
    assert np.allclose(PG.boot_distribution(table_values(eps, Tw), Tw, "init", W), table_values(eps, Tw).mean())


@test
def multi_value_and_differences():
    eps = synthetic(4, ties=False)
    T = PG.build_pair_table(eps, 13)
    W = CP.boot_weights_raw(task_index_of_scenes(eps), 30, 3)["init"]
    rng = np.random.default_rng(0)
    a, b = rng.random(len(T)), rng.random(len(T))
    K = PG.boot_distribution(np.stack([a, b]), T, "init", W)
    assert np.allclose(K[0], PG.boot_distribution(a, T, "init", W))
    assert np.allclose(K[0] - K[1], PG.boot_distribution(a - b, T, "init", W))


@test
def within_equals_comp_pairs_formula_synthetic():
    """Within-scene pairs only: identical to the formula of comp.pairs.bootstrap_distribution (sum of w * scene sums
    over sum of w * scene counts) with the same weights."""
    eps = synthetic(8)
    T = PG.build_pair_table(eps, 13).pairing("within")
    W = CP.boot_weights_raw(task_index_of_scenes(eps), 50, 9)["init"]
    v = table_values(eps, T)
    G = W.shape[1]
    N_ = np.bincount(T.gf, minlength=G).astype(float)
    S_ = np.bincount(T.gf, weights=v, minlength=G)
    ref = (W @ S_) / (W @ N_)
    assert np.allclose(PG.boot_distribution(v, T, "init", W), ref, atol=1e-14)


# --------------------------------------------------------------------------------------------------------------
def data_tests():
    from comp import data as CD
    out = []
    for c in (13, 25):
        T = PG.eligible_pairs(c)          # asserts within == comp.pairs.build_pairs(c)
        P = CP.build_pairs(c)
        Tw = T.pairing("within")
        assert Tw.n_pairs == P.n_pairs and Tw.n_scenes == P.n_cells
        sc = CD.score_at("stac_single", c)
        v = CP.pair_values(sc, P, 0.0)
        for scheme in ("init", "task"):
            a = PG.boot_distribution(v, Tw, scheme)
            b = CP.bootstrap_distribution(v, P, scheme)
            assert np.array_equal(np.isnan(a), np.isnan(b))
            md = float(np.nanmax(np.abs(a - b)))
            assert md < 1e-12, md
            out.append((c, scheme, md))
        # cross-scene pairs: same task, same fold, different scenes
        X = T.pairing("cross")
        assert (X.gf != X.gs).all()
        e = PG.real_episode_frame()
        assert (e.task.to_numpy()[X.f_idx] == e.task.to_numpy()[X.s_idx]).all()
        assert (e.fold.to_numpy()[X.f_idx] == e.fold.to_numpy()[X.s_idx]).all()
        assert (e.n_calls.to_numpy()[T.s_idx] >= c).all() and (e.in_E.to_numpy()[T.f_idx] == 1).all()
        print(f"c={c}: within {Tw.n_pairs} pairs / {Tw.n_scenes} scenes; cross {X.n_pairs}; same-task {T.n_pairs}")
    for c, scheme, md in out:
        print(f"  within-scene bootstrap vs comp.pairs c={c} {scheme}: max |diff| = {md:.2e}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", action="store_true")
    a = ap.parse_args()
    fails = 0
    for t in TESTS:
        try:
            t()
            print(f"PASS {t.__name__}")
        except Exception:
            fails += 1
            print(f"FAIL {t.__name__}")
            traceback.print_exc()
    if a.data and not fails:
        try:
            data_tests()
            print("PASS data_tests")
        except Exception:
            fails += 1
            print("FAIL data_tests")
            traceback.print_exc()
    print(f"{len(TESTS) - fails if not a.data else '-'} / {len(TESTS)} synthetic tests passed; failures: {fails}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
