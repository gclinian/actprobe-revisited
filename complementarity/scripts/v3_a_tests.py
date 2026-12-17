"""v3 item Y3 (analysis A, EXPLORATORY): unit tests of comp.v3_peer on SYNTHETIC scores only (specification
docs/plan/PLAN_1223_V3.md section 5, "單元測試"). No real score is read. Test 5 reads the real bootstrap multiplicities
(comp.pairs.boot_weights) and the real cross-scene pair STRUCTURE (comp.v3.pair_table), never a score.

Every test also runs on an input for which it must fail ("fails_on_bad_input" must be true), so it cannot pass
trivially.

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v3_a_tests.py
Output: $COMP_WORK/out/final_1223_v3/A/unit_tests.json (exit code 1 if a test fails).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import pairing as PG, v3_peer as VP  # noqa: E402


# ----------------------------------------------------------------------------------------------------------------
def synth_frame(rng, n_tasks=2, n_folds=2, scenes_per=3, runs=(1, 6)) -> pd.DataFrame:
    """Synthetic episode frame: random scene sizes (1..6 runs), outcomes and n_calls (some successes end early)."""
    rows, g = [], 0
    for t in range(n_tasks):
        for f in range(n_folds):
            for _ in range(scenes_per):
                for r in range(int(rng.integers(runs[0], runs[1] + 1))):
                    fail = int(rng.random() < 0.4)
                    n_calls = 50 if fail else int(rng.integers(5, 51))
                    rows.append(dict(key=f"T{t}|seed{r}|init{g}", g=g, task=f"T{t}", fold=f, fail=fail,
                                     n_calls=n_calls, in_E=int(rng.random() > 0.05), noise=r))
                g += 1
    return pd.DataFrame(rows)


def population(e: pd.DataFrame, c: int):
    """Pairs of analysis A via comp.pairing (cross-scene) + the >= 2 eligible runs rule; members by scene_members."""
    G = int(e.g.max() + 1)
    T = PG.build_pair_table(e, c, n_scenes_total=G).pairing("cross")
    el = (e.in_E.to_numpy() == 1) & (e.n_calls.to_numpy() >= c)
    n_el = np.bincount(e.g.to_numpy()[el], minlength=G)
    keep = (n_el[T.gf] >= 2) & (n_el[T.gs] >= 2)
    T = T.subset(keep)
    return T, VP.scene_members(e.g.to_numpy(), el, G), el


def bruteforce_pairs(e: pd.DataFrame, c: int):
    """Independent plain-loop enumeration of the pairs of analysis A (does not use comp.pairing)."""
    el = [(r.in_E == 1 and r.n_calls >= c) for r in e.itertuples()]
    scene_rows = {}
    for idx, r in enumerate(e.itertuples()):
        if el[idx]:
            scene_rows.setdefault(r.g, []).append(idx)
    pairs = []
    for i, ri in enumerate(e.itertuples()):
        for j, rj in enumerate(e.itertuples()):
            if (el[i] and el[j] and ri.fail == 1 and rj.fail == 0 and ri.task == rj.task and ri.fold == rj.fold
                    and ri.g != rj.g and len(scene_rows[ri.g]) >= 2 and len(scene_rows[rj.g]) >= 2):
                pairs.append((i, j))
    return sorted(pairs), scene_rows


def run_tests() -> dict:
    rng = np.random.default_rng(20261217)
    res = {}

    # (1) scores constant inside every scene -> R = Own - Peer = 0 exactly for every pair --------------------------
    e = synth_frame(rng, scenes_per=4)
    T, mem, el = population(e, 13)
    lev = rng.normal(size=int(e.g.max() + 1))
    s_const = lev[e.g.to_numpy()][None, :].repeat(3, 0)                          # 3 'training seeds'
    pv = VP.peer_values(s_const, T.f_idx, T.s_idx, T.gf, T.gs, mem)
    R = pv["own"] - pv["peer"]
    ok = bool(np.all(R == 0.0)) and len(T) > 0
    bad = s_const + rng.normal(scale=1.0, size=s_const.shape)                     # not constant inside scenes
    pb = VP.peer_values(bad, T.f_idx, T.s_idx, T.gf, T.gs, mem)
    res["1_constant_in_scene_R_zero"] = dict(
        expected="R = 0 exactly for every pair and seed", n_pairs=len(T), max_abs_R=float(np.abs(R).max()),
        passed=ok, bad_input="independent N(0,1) noise added to every run's score",
        bad_max_abs_R=float(np.abs(pb["own"] - pb["peer"]).max()),
        fails_on_bad_input=bool(not np.all(pb["own"] - pb["peer"] == 0.0)))

    # (2) all scores equal -> Own = Peer = PeerIncl = 0.5 ---------------------------------------------------------
    s_eq = np.full((3, len(e)), 0.37)
    pv = VP.peer_values(s_eq, T.f_idx, T.s_idx, T.gf, T.gs, mem)
    ok = all(bool(np.all(pv[k] == 0.5)) for k in ("own", "peer", "peer_incl"))
    bad = s_eq.copy()
    bad[:, T.f_idx[0]] += 1e-3                                                     # one failure raised above the tie band
    pb = VP.peer_values(bad, T.f_idx, T.s_idx, T.gf, T.gs, mem)
    res["2_all_equal_half"] = dict(
        expected="Own = Peer = PeerIncl = 0.5 for every pair", own=float(pv["own"].mean()),
        peer=float(pv["peer"].mean()), peer_incl=float(pv["peer_incl"].mean()), passed=ok,
        bad_input="one failing run's score raised by 1e-3 (> tolerance 1e-6)",
        fails_on_bad_input=bool(not all(np.all(pb[k] == 0.5) for k in ("own", "peer", "peer_incl"))))

    # (3) two scenes, one failure and one success each, score = outcome label ------------------------------------
    # Scene 0: a1 (fail, s=1), a2 (success, s=0); scene 1: b1 (fail, s=1), b2 (success, s=0); same task and fold.
    # Cross-scene pairs: (a1, b2) and (b1, a2).
    #   Own(a1, b2) = h(1, 0) = 1;  Own(b1, a2) = h(1, 0) = 1                          -> Own = 1
    #   Peer(a1, b2): k in {a2} (s=0), l in {b1} (s=1): h(0, 1) = 0
    #   Peer(b1, a2): k in {b2} (s=0), l in {a1} (s=1): h(0, 1) = 0                     -> Peer = 0
    #   PeerIncl(a1, b2): k in {a1, a2} = {1, 0}, l in {b1, b2} = {1, 0}:
    #     h(1,1) = .5, h(1,0) = 1, h(0,1) = 0, h(0,0) = .5 -> mean 0.5; same for (b1, a2) -> PeerIncl = 0.5
    # Excluding the run itself leaves only the OTHER outcome in each scene: the finite-sample effect that makes Peer
    # low; PeerIncl (uniform draw inside the scene, self included) is the reference 0.5.
    e3 = pd.DataFrame(dict(key=["a1", "a2", "b1", "b2"], g=[0, 0, 1, 1], task="T", fold=0, fail=[1, 0, 1, 0],
                           n_calls=[50, 50, 50, 50], in_E=1))
    T3, mem3, _ = population(e3, 13)
    s3 = e3.fail.to_numpy(float)[None, :]
    pv = VP.peer_values(s3, T3.f_idx, T3.s_idx, T3.gf, T3.gs, mem3)
    ok = (len(T3) == 2 and np.all(pv["own"] == 1.0) and np.all(pv["peer"] == 0.0)
          and np.all(pv["peer_incl"] == 0.5))
    pb = VP.peer_values(1.0 - s3, T3.f_idx, T3.s_idx, T3.gf, T3.gs, mem3)       # score = success label
    res["3_two_scenes_label_score"] = dict(
        expected="Own = 1, Peer = 0, PeerIncl = 0.5 (derived by hand in the source)", n_pairs=len(T3),
        own=float(pv["own"].mean()), peer=float(pv["peer"].mean()), peer_incl=float(pv["peer_incl"].mean()),
        passed=bool(ok), bad_input="score = success label (1 - fail)",
        bad_values=dict(own=float(pb["own"].mean()), peer=float(pb["peer"].mean())),
        fails_on_bad_input=bool(not (np.all(pb["own"] == 1.0) and np.all(pb["peer"] == 0.0))))

    # (4) brute force (plain loops) == vectorised: pairs, Own, Peer, PeerIncl, noise-seed split, weighted stats ---
    t4 = {}
    all_ok = True
    for rep in range(5):
        e4 = synth_frame(rng, n_tasks=2, n_folds=2, scenes_per=4)
        c = int(rng.choice([1, 13, 25]))
        T4, mem4, _ = population(e4, c)
        bp, scene_rows = bruteforce_pairs(e4, c)
        vp = sorted(zip(T4.f_idx.tolist(), T4.s_idx.tolist()))
        same_pairs = vp == bp
        # ties on purpose: round scores to 1 decimal so h = 0.5 occurs
        s4 = np.round(rng.random((3, len(e4))), 1)
        noise = e4.noise.to_numpy()
        tol = float(rng.choice([0.0, 1e-6]))
        A = VP.peer_values(s4, T4.f_idx, T4.s_idx, T4.gf, T4.gs, mem4, tol, noise=noise)
        Bf = VP.peer_values_bruteforce(s4, T4.f_idx, T4.s_idx, T4.gf, T4.gs, scene_rows, tol, noise=noise)
        exact = {}
        for k in ("own", "peer", "peer_incl", "peer_same", "peer_diff"):
            exact[k] = bool(np.array_equal(A[k], Bf[k], equal_nan=True))
        for k in ("n_f", "n_s", "cnt_same", "cnt_diff"):
            exact[k] = bool(np.array_equal(A[k], Bf[k]))
        # weighted statistic: several resample weight vectors (random multiplicities incl. zeros) x pair weights
        G = int(e4.g.max() + 1)
        W = rng.integers(0, 4, size=(6, G)).astype(float)
        W[0] = 1.0
        vals = A["peer"].mean(0)
        wdiff = {}
        for kind in ("pair", "scene", "task"):
            a = VP.pair_weights(T4, kind)
            for extra in (None, rng.random(len(T4)) + 0.1):
                aa = a if extra is None else a * extra
                v_vec = VP.boot_weighted(vals, T4, W, "product", aa)
                v_bf = VP.boot_bruteforce(vals, T4, W, range(W.shape[0]), aa, "product")
                d = np.nanmax(np.abs(v_vec - v_bf)) if np.isfinite(v_bf).any() else 0.0
                same_nan = bool(np.array_equal(np.isnan(v_vec), np.isnan(v_bf)))
                wdiff[f"{kind}{'' if extra is None else '*random'}"] = (float(d), same_nan)
        w_ok = all(d <= 1e-12 and sn for d, sn in wdiff.values())
        rep_ok = same_pairs and all(exact.values()) and w_ok and len(T4) > 0
        all_ok &= rep_ok
        t4[f"rep{rep}"] = dict(c=c, tol=tol, n_pairs=len(T4), same_pair_set=same_pairs, exact_equal=exact,
                               weighted_max_abs_diff={k: v[0] for k, v in wdiff.items()}, passed=bool(rep_ok))
    # bad implementation: Peer that does not exclude the run itself (= PeerIncl) must differ from brute force
    bad_differs = not np.array_equal(A["peer_incl"], Bf["peer"])
    res["4_bruteforce_equals_vectorised"] = dict(
        expected="identical pair sets; Own, Peer, PeerIncl, donor counts and noise-seed split exactly equal; weighted "
                 "means (6 resample weight vectors x 6 pair-weight vectors) equal to <= 1e-12 (summation order)",
        reps=t4, passed=bool(all_ok),
        bad_input="a wrong vectorised Peer that keeps the run itself among the donors, compared with brute force",
        fails_on_bad_input=bool(bad_differs))

    # (5) bootstrap weights of the statistic == comp.pairing cross-scene weights (product), on a REAL resample -----
    from comp import v3
    W = v3.boot_weights()
    Tr = v3.pair_table(13).pairing("cross")
    b = 7                                                                          # one real resample
    Wu, u = PG.combo_weights(Tr, W["init"], "product")
    w_ours = Wu[b, u]
    w_expl = W["init"][b, Tr.gf] * W["init"][b, Tr.gs]                             # product of scene multiplicities
    v_syn = rng.random(len(Tr))                                                    # synthetic per-pair values
    d_ours = VP.boot_weighted(v_syn, Tr, W["init"], "product")
    d_pg = PG.boot_distribution(v_syn, Tr, "init", W["init"])
    d_pg_task = PG.boot_distribution(v_syn, Tr, "task", W["task"])
    d_ours_task = VP.boot_weighted(v_syn, Tr, W["task"], "single")
    sub = Tr.subset(np.arange(len(Tr)) < 400)
    d_bf = VP.boot_bruteforce(v_syn[:400], sub, W["init"], [b], None, "product")
    d_sub = VP.boot_weighted(v_syn[:400], sub, W["init"], "product")[b]
    ok = (bool(np.array_equal(w_ours, w_expl)) and float(np.abs(d_ours - d_pg).max()) == 0.0
          and float(np.abs(d_ours_task - d_pg_task).max()) == 0.0 and abs(d_bf[0] - d_sub) <= 1e-12)
    w_bad = W["init"][b, Tr.gf] + W["init"][b, Tr.gs]                              # wrong rule: sum
    res["5_bootstrap_weights_equal_comp_pairing"] = dict(
        expected="per-pair weight of resample b = w_gf * w_gs (comp.pairing rule 'product'); bootstrap distribution "
                 "identical to comp.pairing.boot_distribution (init and task schemes)",
        resample=b, n_pairs=len(Tr), weights_identical=bool(np.array_equal(w_ours, w_expl)),
        max_abs_dist_init=float(np.abs(d_ours - d_pg).max()),
        max_abs_dist_task=float(np.abs(d_ours_task - d_pg_task).max()),
        bruteforce_resample_abs_diff=float(abs(d_bf[0] - d_sub)), passed=bool(ok),
        bad_input="weights w_gf + w_gs (sum instead of product)",
        fails_on_bad_input=bool(not np.array_equal(w_bad, w_ours)),
        note="real resample multiplicities and real pair structure; the per-pair values are synthetic")
    return res


def main():
    t0 = time.time()
    res = run_tests()
    ok = all(r["passed"] and r["fails_on_bad_input"] for r in res.values())
    out = Path(os.environ["COMP_WORK"]) / "out" / "final_1223_v3" / "A"
    out.mkdir(parents=True, exist_ok=True)
    doc = dict(all_passed=bool(ok), seconds=round(time.time() - t0, 2), data="synthetic scores only", tests=res)
    (out / "unit_tests.json").write_text(json.dumps(doc, indent=1))
    for k, r in res.items():
        print(f"{k}: passed={r['passed']} fails_on_bad_input={r['fails_on_bad_input']}")
    print("ALL PASSED" if ok else "FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
