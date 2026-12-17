"""Unit tests of comp.v3_progress (v3 follow-up, docs/plan/PLAN_1223_V3.md section 10.3-10.6). Synthetic data except
where a test names the real data (identity of the motion statistic, the pair structure, the population of A).
Writes unit_tests.json (default: $COMP_WORK/out/final_1223_v3/progress/); exit code 1 if a test fails.

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_progress_tests.py [--out <dir>]
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import traceback  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

from comp import pairing as PG, pairs as CP, rq3_data as RD, v3, v3_peer as VP  # noqa: E402
from comp import v3_progress as PR  # noqa: E402

RESULTS = []


def test(name):
    def deco(fn):
        def run():
            try:
                detail = fn()
                RESULTS.append(dict(name=name, passed=True, detail=str(detail)))
            except Exception as e:  # noqa: BLE001
                RESULTS.append(dict(name=name, passed=False, detail=f"{type(e).__name__}: {e}"))
                traceback.print_exc()
        run.__name__ = name
        return run
    return deco


# ----------------------------------------------------------------------------------------------------------------
# synthetic data
def synth(seed=0, n_tasks=3, scenes_per_task=20, runs=6, p_fail=0.45):
    """Scenes with a fold each (scene index mod 5); failures move less on average. Returns a dict of arrays and the
    within-scene pairs (failure x success)."""
    rng = np.random.default_rng(seed)
    G = n_tasks * scenes_per_task
    g = np.repeat(np.arange(G), runs)
    task = np.array([f"t{x // scenes_per_task}" for x in g])
    fold = (g % 5).astype(int)
    fail = (rng.random(len(g)) < p_fail).astype(int)
    m = np.where(fail == 1, rng.normal(5.0, 1.0, len(g)), rng.normal(6.5, 1.0, len(g)))
    f_idx, s_idx = [], []
    for x in range(G):
        r = np.flatnonzero(g == x)
        for a in r[fail[r] == 1]:
            for b in r[fail[r] == 0]:
                f_idx.append(a)
                s_idx.append(b)
    gt = np.array([int(t[1:]) for t in task[np.r_[0:len(g):runs]]])
    W = CP.boot_weights_raw(gt, 300, 7)["init"]
    return dict(g=g, task=task, fold=fold, fail=fail, m=m, f=np.array(f_idx), s=np.array(s_idx), W=W, G=G)


def auroc_sets(D, score, tol=0.0):
    sig, _ = PR.sigma_task_fold(D["m"], D["task"], D["fold"], np.ones(len(D["m"]), bool))
    gp = PR.gap(D["m"], sig, D["f"], D["s"])
    sets, _ = PR.pair_sets(gp, gp)
    v = CP.compare_scores(score[D["f"]], score[D["s"]], tol)
    gi = D["g"][D["f"]]
    return {k: PR.subset_stat(v, gi, X, D["W"]) for k, X in sets.items()}, sets


# ----------------------------------------------------------------------------------------------------------------
@test("path_stats_identity")
def t_identity():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import ou_diag  # noqa: E402  (phase-2 script, imported read-only)
    d = RD.load_dataset()
    out = []
    for c in (13, 25):
        a, b = PR.path_stats(d, c), ou_diag.path_stats(d, c)
        for k in ("path", "last5", "k"):
            assert a[k].shape == (3000,) and np.array_equal(a[k], b[k]), (c, k)
        out.append(f"c={c}: path, last5, k identical on {d.N} episodes")
    return "; ".join(out)


@test("subset_dist_vectorised_equals_bruteforce")
def t_vec():
    rng = np.random.default_rng(1)
    n, G, B = 80, 15, 60
    gi = rng.integers(0, G, n)
    W = rng.integers(0, 3, (B, G)).astype(float)
    v = rng.choice([0.0, 0.5, 1.0, 1 / 3], n)
    worst = 0.0
    for X in (np.ones(n, bool), rng.random(n) < 0.5, gi < 3):
        a = PR.subset_dist(v, gi, X, W)
        b = PR.subset_dist_bruteforce(v, gi, X, W, range(B))
        assert np.array_equal(np.isnan(a), np.isnan(b))
        ok = np.isfinite(a)
        worst = max(worst, float(np.max(np.abs(a[ok] - b[ok]))) if ok.any() else 0.0)
    assert worst <= 1e-12, worst
    D = synth(3)
    v = CP.compare_scores(-D["m"][D["f"]], -D["m"][D["s"]], 0.0)
    X = D["f"] % 2 == 0
    gi = D["g"][D["f"]]
    a = PR.subset_dist(v, gi, X, D["W"])
    b = PR.subset_dist_bruteforce(v, gi, X, D["W"], range(D["W"].shape[0]))
    w2 = float(np.nanmax(np.abs(a - b)))
    assert np.array_equal(np.isnan(a), np.isnan(b)) and w2 <= 1e-12
    return f"max abs diff {max(worst, w2):.1e} (random and synthetic, including resamples with empty subsets)"


@test("subset_dist_ALL_equals_comp_pairs_bootstrap_real_pairs")
def t_all_real():
    rng = np.random.default_rng(2)
    out = []
    for c in (13, 25):
        T = v3.pair_table(c).pairing("within")
        P = CP.build_pairs(c)
        v = rng.random(len(T))
        a = PR.subset_dist(v, T.gf, np.ones(len(T), bool), v3.boot_weights()["init"])
        b = CP.bootstrap_distribution(v, P, "init")
        mx = float(np.max(np.abs(a - b)))
        assert mx <= 1e-12, mx
        out.append(f"c={c}: {len(T)} pairs, max abs {mx:.1e}")
    return "; ".join(out)


@test("synthetic_minus_m_NEAR_closer_to_half")
def t_minus_m():
    D = synth(4)
    st, _ = auroc_sets(D, -D["m"])
    a, n = st["ALL"]["point"], st["NEAR"]["point"]
    assert abs(n - 0.5) < abs(a - 0.5), (a, n)
    return f"ALL {a:.3f}, NEAR {n:.3f}, NEAR3 {st['NEAR3']['point']:.3f}, FAR {st['FAR']['point']:.3f}"


@test("synthetic_label_score_is_1_on_every_subset")
def t_label():
    D = synth(5)
    st, _ = auroc_sets(D, D["fail"].astype(float))
    for k, r in st.items():
        assert r["point"] == 1.0 and np.all(r["dist"][np.isfinite(r["dist"])] == 1.0), k
    return "point and every resample = 1 on ALL, NEAR, FAR, NEAR3, NEARL5"


@test("synthetic_random_score_about_half")
def t_random():
    D = synth(6, n_tasks=4, scenes_per_task=60)
    rng = np.random.default_rng(9)
    st, _ = auroc_sets(D, rng.random(len(D["m"])))
    dev = {k: abs(r["point"] - 0.5) for k, r in st.items()}
    assert max(dev.values()) < 0.04, dev
    return "max |AUROC - 0.5| = " + f"{max(dev.values()):.3f} over the five sets ({len(D['f'])} pairs)"


@test("sigma_uses_only_other_folds")
def t_sigma():
    D = synth(7)
    el = np.ones(len(D["m"]), bool)
    s0, tab = PR.sigma_task_fold(D["m"], D["task"], D["fold"], el)
    # changing the motion of every run of fold 2 must not change sigma of fold-2 scenes
    m2 = D["m"].copy()
    m2[D["fold"] == 2] = 1e6
    s1, _ = PR.sigma_task_fold(m2, D["task"], D["fold"], el)
    k = D["fold"] == 2
    assert np.array_equal(s0[k], s1[k])
    assert not np.array_equal(s0[~k], s1[~k])
    for r in tab.itertuples():
        assert str(r.fold) not in r.folds_used.split(";")
    # direct recomputation for one (task, fold)
    t, f = "t1", 3
    use = (D["task"] == t) & (D["fold"] != f)
    assert s0[(D["task"] == t) & (D["fold"] == f)][0] == np.std(D["m"][use], ddof=1)
    return "sigma of fold-f scenes unchanged when fold-f motion is altered; folds_used never contains f"


@test("NEAR_has_at_least_half_of_the_pairs")
def t_half():
    out = []
    D = synth(8)
    _, sets = auroc_sets(D, -D["m"])
    assert sets["NEAR"].sum() >= len(D["f"]) / 2
    out.append(f"synthetic {int(sets['NEAR'].sum())}/{len(D['f'])}")
    d = RD.load_dataset()
    ep = v3.episodes()
    for c in (13, 25):
        T = v3.pair_table(c).pairing("within")
        ms = PR.path_stats(d, c)
        sp, _ = PR.sigma_task_fold(ms["path"], ep.task.to_numpy(), ep.fold.to_numpy(), v3.eligible(c))
        sl, _ = PR.sigma_task_fold(ms["last5"], ep.task.to_numpy(), ep.fold.to_numpy(), v3.eligible(c))
        sets, _ = PR.pair_sets(PR.gap(ms["path"], sp, T.f_idx, T.s_idx), PR.gap(ms["last5"], sl, T.f_idx, T.s_idx))
        for k in ("NEAR", "NEARL5"):
            assert sets[k].sum() >= len(T) / 2, (c, k)
        assert sets["NEAR3"].sum() >= len(T) / 3
        out.append(f"real c={c}: NEAR {int(sets['NEAR'].sum())}, NEARL5 {int(sets['NEARL5'].sum())} of {len(T)}")
    return "; ".join(out)


def rand_scene(rng, n=6, S=3, ties=True):
    fail = np.array([1, 0] * (n // 2))
    rng.shuffle(fail)
    M = rng.choice([0.1, 0.2, 0.3, 0.2 + 5e-7], (S, n, n)) if ties else rng.random((S, n, n))
    pairs = [(a, b) for a in np.flatnonzero(fail == 1) for b in np.flatnonzero(fail == 0)]
    return M, fail, pairs


@test("quads_vectorised_equals_bruteforce")
def t_quads():
    rng = np.random.default_rng(10)
    tot = 0
    for rep in range(20):
        M, fail, pairs = rand_scene(rng, n=int(rng.choice([4, 5, 6])) // 2 * 2, ties=rep % 2 == 0)
        if fail.sum() < 2 or (1 - fail).sum() < 2:
            continue
        q = PR.scene_quads(M, fail, pairs, 1e-6)
        bf = PR.scene_quads_bruteforce(M, fail, pairs, 1e-6)
        assert len(bf) == len(q["pair"])
        for k, (p, f, s, fp, sp, mt, rv) in enumerate(bf):
            assert (q["pair"][k], q["f"][k], q["s"][k], q["fp"][k], q["sp"][k]) == (p, f, s, fp, sp)
            assert tuple(q["matched"][:, k]) == mt and tuple(q["reversed"][:, k]) == rv
        tot += len(bf)
    return f"{tot} combinations identical (order and values), with near-ties at 5e-7"


@test("synthetic_scorers_D_action_only_0_donor_label_1")
def t_synth_D():
    rng = np.random.default_rng(11)
    out = []
    for kind, expect in (("action_only", 0.0), ("donor_label", 1.0)):
        dqs, pairs_all, gs = [], [], []
        for sc in range(12):
            n = 6
            fail = np.array([1, 1, 1, 0, 0, 0])
            if kind == "action_only":
                base = rng.random(n)
                M = np.broadcast_to(base[None, :, None], (3, n, n)).copy()        # s(a, b) = f(a)
            else:
                M = np.broadcast_to(fail[None, None, :].astype(float), (3, n, n)).copy()   # s(a, b) = fail(b)
            pairs = [(a, b) for a in range(3) for b in range(3, 6)]
            q = PR.scene_quads(M, fail, pairs, 1e-6)
            dqs.append((q["matched"] - q["reversed"]).mean(0))
            pairs_all.append(q["pair"] + 100 * sc)
            gs.append(rng.random(len(q["pair"])))
        dq, pk, g = np.concatenate(dqs), np.concatenate(pairs_all), np.concatenate(gs)
        b, _, _ = PR.tertile_bins(g)
        for k in (1, 2, 3):
            D, _ = PR.two_level_mean(pk, dq, b == k)
            assert D == expect, (kind, k, D)
        out.append(f"{kind}: D = {expect:g} in T1, T2, T3")
    return "; ".join(out)


@test("tertile_bins_and_two_level_mean")
def t_bins():
    g = np.arange(9, dtype=float)
    b, q1, q2 = PR.tertile_bins(g)
    assert q1 == np.quantile(g, 1 / 3) and q2 == np.quantile(g, 2 / 3)
    assert b.tolist() == [1, 1, 1, 2, 2, 2, 3, 3, 3]
    v, n = PR.two_level_mean(np.array([0, 0, 0, 1]), np.array([1.0, 0.0, 0.0, 1.0]), np.ones(4, bool))
    assert n == 2 and abs(v - (1 / 3 + 1) / 2) < 1e-15
    return "bins T1/T2/T3 with numpy.quantile edges; pair-then-pair mean"


@test("motion_peer_values_vectorised_equals_bruteforce_real_slice")
def t_peer():
    d = RD.load_dataset()
    ep = v3.episodes()
    c = 13
    TA, df, ds = v3.cross_pairs_A(c)
    sel = np.flatnonzero((TA.fold == 0) & (TA.task == sorted(set(TA.task.tolist()))[0]))[:400]
    T = TA.subset(np.isin(np.arange(len(TA)), sel))
    el = v3.eligible(c)
    members = VP.scene_members(ep.g.to_numpy(), el, v3.N_SCENES)
    rows = {int(x): [int(r) for r in members[x] if r >= 0] for x in set(T.gf.tolist()) | set(T.gs.tolist())}
    x = -PR.path_stats(d, c)["path"][None, :]
    a = VP.peer_values(x, T.f_idx, T.s_idx, T.gf, T.gs, members, 0.0)
    b = VP.peer_values_bruteforce(x, T.f_idx, T.s_idx, T.gf, T.gs, rows, 0.0)
    for k in ("own", "peer", "peer_incl"):
        assert np.array_equal(a[k], b[k]), k
    return f"{len(T)} pairs of one task and fold at c = 13, motion score, tolerance 0: identical"


@test("bounds_inclusion_rule_synthetic")
def t_bounds():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "complementarity/results/09_phase2_summary").mkdir(parents=True)
        (root / "complementarity/results/02_rq2").mkdir(parents=True)
        (root / "complementarity/results/03_rq3_vision").mkdir(parents=True)
        cols = ["id", "policy", "monitor_or_score", "cutoff_calls", "pairing", "n_pairs", "n_scenes", "n_tasks", "point",
                "lo95", "hi95", "status", "reading", "note", "interval_type"]
        vals = {"G-dfusion": (-0.01, -0.02, 0.01, "97.5% [-0.025, +0.015]"),
                "G-dvision": (0.0, -0.03, 0.02, "97.5% [-0.035, +0.031]"),
                "A-13-wi-M6mM4": (0.0, -0.03, 0.05, ""), "A-13-wi-M7mM4": (0.0, -0.03, 0.0, ""),
                "A-25-wi-M6mM4": (-0.05, -0.08, -0.001, ""), "A-25-wi-M7mM6": (0.05, 0.001, 0.09, ""),
                "A-25-wi-M7mM4": (0.0, 0.0, 0.0299, "")}
        with open(root / "complementarity/results/09_phase2_summary/official_table.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(cols)
            for k, (p, lo, hi, note) in vals.items():
                w.writerow([k, "SmolVLA", k, 13, "within-scene", 10, 5, 2, p, lo, hi, "s", "r", note, "i"])
        with open(root / "complementarity/results/02_rq2/fusion_diff.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["c", "calib", "fusion", "minus", "point", "init_hi", "init_lo_975", "init_hi_975"])
            w.writerow([13, "val", "STAC-Single + SAFE-LSTM", "STAC-Single", -0.01, 0.01, -0.025, 0.015])
        with open(root / "complementarity/results/03_rq3_vision/delta_vision_main.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["run", "contrast", "probe", "c", "point", "init_hi", "init_lo_975", "init_hi_975"])
            w.writerow(["main", "M7 - M6", "lstm", 13, 0.0, 0.02, -0.035, 0.031])
        rows = {r["source_id"]: r for r in PR.bounds_rows(root)}
    inc = {k for k, r in rows.items() if r["included"]}
    assert inc == {"G-dfusion", "G-dvision", "A-13-wi-M6mM4", "A-13-wi-M7mM4", "A-25-wi-M7mM4"}, inc
    assert not rows["A-25-wi-M6mM4"]["included"] and "hi95 < 0" in rows["A-25-wi-M6mM4"]["exclusion_reason"]
    assert not rows["A-25-wi-M7mM6"]["included"]
    assert rows["G-dvision"]["reaches_delta"] is True and rows["G-dfusion"]["reaches_delta"] is False
    assert rows["A-13-wi-M6mM4"]["reaches_delta"] is True and rows["A-25-wi-M7mM4"]["reaches_delta"] is False
    assert rows["G-dvision"]["wording_value"] == 0.031      # the 97.5% bound is used for the wording
    return ("lo95 <= 0 <= hi95 included (boundary 0 included); hi95 < 0 and lo95 > 0 excluded; delta reached with the "
            "97.5% bound for the primaries")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    out = Path(a.out) if a.out else Path(os.environ["COMP_WORK"]) / "out" / "final_1223_v3" / "progress"
    out.mkdir(parents=True, exist_ok=True)
    for fn in (t_identity, t_vec, t_all_real, t_minus_m, t_label, t_random, t_sigma, t_half, t_quads, t_synth_D,
               t_bins, t_peer, t_bounds):
        fn()
        r = RESULTS[-1]
        print(f"{'PASS' if r['passed'] else 'FAIL'}  {r['name']}: {r['detail']}", flush=True)
    rep = Path(os.environ["COMP_REPO"])
    head = subprocess.run(["git", "-C", str(rep), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    taipei = subprocess.run(["date", "+%Y-%m-%d %H:%M:%S %Z"], capture_output=True, text=True,
                            env={**os.environ, "TZ": "Asia/Taipei"}).stdout.strip()
    res = dict(script="complementarity/scripts/v3_progress_tests.py", git_commit=head, run_taipei=taipei,
               numpy=np.__version__, all_passed=all(r["passed"] for r in RESULTS), tests=RESULTS)
    (out / "unit_tests.json").write_text(json.dumps(res, indent=1))
    print(f"all passed: {res['all_passed']}")
    sys.exit(0 if res["all_passed"] else 1)


if __name__ == "__main__":
    main()
