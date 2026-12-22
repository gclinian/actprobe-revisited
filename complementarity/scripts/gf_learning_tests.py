"""Training-length and data-amount supplement (EXPLORATORY): unit tests of docs/plan/PLAN_GF_LEARNING.md section 4,
items 1-6 (training side: comp/gfl.py and scripts/gf_learning.py).

  --synthetic   no real cache (CPU): 1s fit_long = fit_gf and record on / off on synthetic data, 3s validation pairs on a
                constructed example (true and permuted labels), 3v the validation AUROC on artificial scores, 4 the
                candidate tracker on hand-made sequences (and mutants of it), 4u the update checks of a synthetic fit
                with 700+ updates, 6 fit files (atomic write, read-back, resume rejects other config / code / runner
                sha and damaged files) and bit-identical repeat of a short fit, 6u the uniformity check behind the
                DONE files, 6g the start gates of the formal run (also for a worker started with --worker-id)
  --real        real data (server; --device cuda for the fits): 1 fit_long = comp.gf.fit_gf (GF7, GF4, GF6; fold 0,
                seed 0, first grid cell, full train; 25 epochs with the patience stop inside the window, and 5 epochs
                without it; record off = record on), 1u update checks of real short fits at 100 and 25 percent, 2
                subsets and standardisation statistics, 3 validation pairs = build_pairs(25) restricted to the fold's validation
                episodes (five folds) and under permuted labels, 5 labels (perm0 = fit_labels_v4 and the y_fit_sha of
                gf25_v1, NaN rows, perm1-4, counts), 6r a real short fit twice = bit-identical, file read-back,
                2r the runner's Ctx.for_job for all 2,460 formal jobs = direct subsets / labels / part, 3f validation
                pairs inside permuted fit_long fits come from the permuted labels
No test computes or reads a quantity of TEST episodes of a trained model: the fits are compared with each other and with
fit_gf (training and validation records, weights); the metric code uses artificial scores. Every test also runs on a
deliberately wrong input on which it must fail ("fails_on_bad_input" must be true).

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning_tests.py --synthetic
  export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=<i>
  nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning_tests.py --real --device cuda
Output: unit_tests.json (default $COMP_WORK/out/gf_learning/gf_learning_v1/unit_tests.json). Results of the other mode
already in the file are kept only if they were made with the same gfl.py, gf_learning.py and this file; all_passed is
true only when every test of both modes is present and passed. Exit code 1 if a test of this call fails.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

import argparse  # noqa: E402
import copy  # noqa: E402
import csv  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import shutil  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402

from comp import gf as GF, gfl as GL, rq3_data as RD, rq3_train as RT, v4_train as V4  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gf_learning as GR  # noqa: E402
from gf_tests import np_slot_stats, synth_data, synth_labels, synth_split  # noqa: E402

SYNTHETIC = ("1s_fit_long_equals_fit_gf_synthetic", "3s_val_pairs_constructed", "3v_val_auroc_artificial",
             "4_candidates_hand_made", "4u_update_checks_synthetic", "6s_files_resume_repeat", "6u_uniformity",
             "6g_formal_gates")
REAL = ("1_fit_long_equals_fit_gf_real", "1u_update_checks_real", "2_subsets_statistics", "2r_runner_ctx_wiring",
        "3_val_pairs_real", "3f_fit_long_perm_val_pairs_real", "5_labels", "6r_repeat_and_files_real")
C = GL.C
GC0 = RT.grid_configs()[0]


def now_tpe() -> str:
    return GR.now_tpe()


def hist_losses(h: np.ndarray) -> np.ndarray:
    return np.asarray(h)[:, [1, 2]]


# ----------------------------------------------------------------------------------------------------------------
# synthetic tests
def t1s() -> dict:
    """Item 1 on synthetic data (CPU, GF7, GF4 and GF6, 30 epochs, patience stop expected inside the window or not):
    the A10 state sha1 and the history up to fit_gf's last epoch equal comp.gf.fit_gf; record=False gives the same
    per-epoch BCE and the same final weights. Must fail: fit_long with another seed."""
    d = synth_data(21)
    sp = synth_split(d)
    y = synth_labels(d, sp)
    out, ok, bad = {}, True, True
    for g in ("GF7", "GF4", "GF6"):
        dd = RT.DevData(d, "cpu", True)
        m0, i0 = GF.fit_gf(dd, d, sp, y, g, C, GC0["lr"], GC0["wd"], 0, max_epochs=30)
        m1, st1, i1 = GL.fit_long(dd, d, sp, y, g, C, GC0["lr"], GC0["wd"], 0, max_epochs=30)
        m2, st2, i2 = GL.fit_long(dd, d, sp, y, g, C, GC0["lr"], GC0["wd"], 0, max_epochs=30, record=False)
        _, _, i3 = GL.fit_long(dd, d, sp, y, g, C, GC0["lr"], GC0["wd"], 1, max_epochs=30)
        E = i0["epochs_run"]
        h_ok = np.array_equal(hist_losses(i1["hist"])[:E], np.asarray(i0["history"]))
        a10 = i1["cand_state_sha1"]["A10"] == i0["state_sha1"] and i1["cand"]["A10"]["epoch"] == i0["best_epoch"] + 1
        stop_ok = (i1["cand"]["A10"]["stopped"] == (E < 30)) and (i1["cand"]["A10"]["stop_epoch"] == (E if E < 30
                                                                                                        else None))
        rec_ok = np.array_equal(hist_losses(i1["hist"]), hist_losses(i2["hist"])) \
            and GF.state_sha1(m1) == GF.state_sha1(m2) and i1["cand_state_sha1"]["A10"] == i2["cand_state_sha1"]["A10"]
        r = dict(fit_gf_epochs_run=E, stop_inside_window=E < 30, a10_equal=bool(a10), history_equal=bool(h_ok),
                 stop_recorded=bool(stop_ok), record_off_equal=bool(rec_ok),
                 record_off_ucheck_all_nan=bool(np.isnan(i2["ucheck"]).all()))
        ok &= a10 and h_ok and stop_ok and rec_ok and r["record_off_ucheck_all_nan"]
        bad &= i3["cand_state_sha1"]["A10"] != i0["state_sha1"] \
            and not np.array_equal(hist_losses(i3["hist"])[:E], np.asarray(i0["history"]))
        out[g] = r
    return dict(expected="fit_long: A10 sha1 = fit_gf state sha1, history up to fit_gf's last epoch equal, stop epoch "
                         "recorded; record=False: same per-epoch BCE and final weights", groups=out, passed=bool(ok),
                bad_input="fit_long with training seed 1 against fit_gf with seed 0", fails_on_bad_input=bool(bad))


def small_data() -> RD.Data:
    """Constructed example for the validation pairs: 4 validation scenes (cells 10-13), 1 train scene, 1 test scene.
    rows: cell 10: 0 F(n25) 1 S(n25) 2 S(n24) 3 S(n30, in_E 0); cell 11: 4 F(n10) 5 S(n25) 6 S(n26);
    cell 12: 7 F 8 F (only failures); cell 13: 9 S 10 S (only successes); cell 20 (train): 11 F 12 S;
    cell 30 (test): 13 F 14 S."""
    n = 15
    fail = np.array([1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 0])
    ncalls = np.array([25, 25, 24, 30, 10, 25, 26, 25, 25, 25, 25, 25, 25, 25, 25])
    inE = np.ones(n, np.int64)
    inE[3] = 0
    cell = np.array([10, 10, 10, 10, 11, 11, 11, 12, 12, 13, 13, 20, 20, 30, 30])
    T = RD.T_MAX
    L = np.minimum(ncalls, T)
    z = np.zeros((n, T, 1), np.float32)
    return RD.Data(keys=np.array([f"k{i}" for i in range(n)]), A=z, P=z, L=L.astype(np.int64),
                   fail=fail.astype(np.int64), task_id=np.zeros(n, np.int64), cell_id=cell.astype(np.int64),
                   fold=np.where(cell == 30, 0, 1).astype(np.int64), in_E=inE, n_tasks=10,
                   n_calls=ncalls.astype(np.int64))


def small_split(d: RD.Data) -> RD.Split:
    tr = np.flatnonzero(d.cell_id == 20)
    va = np.flatnonzero(np.isin(d.cell_id, [10, 11, 12, 13]))
    te = np.flatnonzero(d.cell_id == 30)
    return RD.Split(0, tr, va, te, np.array([20]), np.array([10, 11, 12, 13]), np.array([30]))


def t3s() -> dict:
    """Item 3 on a constructed example: true labels -> pairs (0,1), (4,5), (4,6) (row 2: n_calls 24; row 3: not in E;
    cells 12 and 13 one-sided); permuted labels (row 0 <-> 1 swapped, row 7 -> success with n_calls 25) -> the pairs
    follow the permuted labels: (1,0), (8,7), (4,5), (4,6). Must fail: the pairs of the true labels compared with the
    expected permuted pairs; pairs without the n_calls condition (c = 1) compared with the true expectation."""
    d = small_data()
    sp = small_split(d)
    y = d.fail.astype(np.float64)
    y[sp.test] = np.nan
    f, s = GL.val_pairs(d, sp, y, C)
    got = sorted(zip(f.tolist(), s.tolist()))
    exp = sorted([(0, 1), (4, 5), (4, 6)])
    yp = y.copy()
    yp[0], yp[1] = 0.0, 1.0
    yp[7] = 0.0
    fp, spp = GL.val_pairs(d, sp, yp, C)
    gotp = sorted(zip(fp.tolist(), spp.tolist()))
    expp = sorted([(1, 0), (8, 7), (4, 5), (4, 6)])
    in_val = bool(np.isin(np.concatenate([f, s, fp, spp]), sp.val).all())
    f1, s1 = GL.val_pairs(d, sp, y, 1)
    bad = got != expp and sorted(zip(f1.tolist(), s1.tolist())) != exp
    ok = got == exp and gotp == expp and in_val
    return dict(expected=dict(true=exp, permuted=expp), got=dict(true=got, permuted=gotp), both_in_val=in_val,
                passed=bool(ok), bad_input="true-label pairs against the permuted expectation; c = 1 against the true "
                "expectation", fails_on_bad_input=bool(bad))


def t3v() -> dict:
    """Validation AUROC on artificial scores: all right 1, all wrong 0, all tied 0.5, within 1e-6 0.5, one of two
    pairs right 0.5, no pair NaN. Must fail: tie tolerance 0 on the 'within 1e-6' scores (gives 1, not 0.5)."""
    f = np.array([0, 2])
    s = np.array([1, 3])
    cases = {"all_right": (np.array([0.9, 0.1, 0.8, 0.2]), 1.0), "all_wrong": (np.array([0.1, 0.9, 0.2, 0.8]), 0.0),
             "all_tied": (np.full(4, 0.4), 0.5), "within_1e-6": (np.array([0.4 + 5e-7, 0.4, 0.3 + 9e-7, 0.3]), 0.5),
             "half": (np.array([0.9, 0.1, 0.2, 0.8]), 0.5)}
    out, ok = {}, True
    for k, (sc, e) in cases.items():
        v = GL.val_auroc(sc, f, s)
        out[k] = dict(value=v, expected=e)
        ok &= v == e
    nan_ok = math.isnan(GL.val_auroc(np.zeros(4), np.zeros(0, np.int64), np.zeros(0, np.int64)))
    ok &= nan_ok
    bad = GL.val_auroc(cases["within_1e-6"][0], f, s, tol=0.0) != 0.5
    return dict(expected="1 / 0 / 0.5 / 0.5 / 0.5 and NaN without a pair", cases=out, no_pair_nan=bool(nan_ok),
                passed=bool(ok), bad_input="tolerance 0 on scores that differ by < 1e-6", fails_on_bad_input=bool(bad))


class _TrackerLE(GL.CandTracker):
    """Mutant: a tie counts as a new minimum for A10 / A100 (latest on ties)."""

    def epoch(self, ep, vl, auc):
        super().epoch(ep, vl - 1e-12 if vl == self.a100["val_bce"] else vl, auc)


def run_tracker(cls, case: dict, patience: int = 10) -> tuple:
    cur = {"ep": None}
    tr = cls(patience, snapshot=lambda: f"state@{cur['ep']}")
    for k, (vl, auc) in enumerate(zip(case["vl"], case["auc"])):
        cur["ep"] = f"e{k + 1}"
        tr.epoch(k + 1, vl, auc)
    for cum, vl, ep in case.get("checks", []):
        cur["ep"] = f"u{cum}"
        tr.update(cum, vl, ep)
    states, meta = tr.result()
    return states, meta


def tracker_cases() -> dict:
    nan = float("nan")
    flat = [1.0, 0.9] + [0.95] * 10 + [0.5, 0.6]                   # stop at epoch 12 (10 epochs after epoch 2)
    nine = [1.0, 0.9] + [0.95] * 9 + [0.85] + [0.95] * 3           # 9 without a new minimum, then a minimum: no stop
    ties = [1.0, 0.8, 0.9, 0.8, 0.7, 0.7, 0.75]                      # A100 earliest of the tied minima (epoch 5)
    # with a constant AUROC, ARANK follows the lowest BCE (earliest); ties case: AUROC 0.7 at epochs 3, 4, 6, 7 ->
    # lowest BCE among them is epoch 6
    return {
        "patience_stop_then_later_minimum": dict(
            vl=flat, auc=[0.5] * len(flat),
            exp=dict(A10=(2, True, 12), A100=13, ARANK=13, states=dict(A10="state@e2", A100="state@e13",
                                                                          ARANK="state@e13"))),
        "nine_epochs_no_stop": dict(
            vl=nine, auc=[0.5] * len(nine),
            exp=dict(A10=(12, False, None), A100=12, ARANK=12, states=dict(A10="state@e12", A100="state@e12"))),
        "ties_earliest": dict(
            vl=ties, auc=[0.5, 0.6, 0.7, 0.7, 0.65, 0.7, 0.7],
            exp=dict(A10=(5, False, None), A100=5, ARANK=6, states=dict(A100="state@e5", ARANK="state@e6"))),
        "arank_tie_bce_then_epoch": dict(
            vl=[0.5, 0.48, 0.47, 0.47, 0.4], auc=[0.6, 0.7, 0.7, 0.7, 0.65],
            exp=dict(A10=(5, False, None), A100=5, ARANK=3, states=dict(ARANK="state@e3"))),
        "arank_nan": dict(
            vl=[0.5, 0.4, 0.45], auc=[nan, nan, nan],
            exp=dict(A10=(2, False, None), A100=2, ARANK=None, states=dict(ARANK="state@e2"))),
        "u700_earliest_tie": dict(
            vl=[0.5, 0.4], auc=[0.5, 0.5], checks=[(50, 0.6, 1), (100, 0.45, 1), (150, 0.45, 2), (200, 0.5, 2)],
            exp=dict(A10=(2, False, None), A100=2, ARANK=2, U700=(100, 1), states=dict(U700="state@u100"))),
    }


def check_case(states: dict, meta: dict, exp: dict) -> bool:
    a = meta["A10"]
    ok = (a["epoch"], a["stopped"], a["stop_epoch"]) == exp["A10"] and meta["A100"]["epoch"] == exp["A100"] \
        and meta["ARANK"]["epoch"] == exp["ARANK"]
    if "U700" in exp:
        ok &= (meta["U700"]["updates"], meta["U700"]["epoch"]) == exp["U700"]
    for k, v in exp["states"].items():
        ok &= states[k] == v
    if exp["ARANK"] is None:
        ok &= math.isnan(meta["ARANK"]["val_auroc"])
    return bool(ok)


def t4() -> dict:
    """Item 4: the tracker that fit_long uses (comp.gfl.CandTracker) on hand-made validation sequences: A10 with and
    without a patience stop, ties (earliest), A100 after a later minimum, ARANK ties broken by BCE then epoch, a NaN
    AUROC case (ARANK null, A100 state stored), U700 earliest tie; is_check true exactly at 50, 100, ..., 700. Must
    fail: two mutants (latest on ties; patience 11) on the same cases."""
    cases = tracker_cases()
    out, ok = {}, True
    for k, cs in cases.items():
        st, me = run_tracker(GL.CandTracker, cs)
        r = check_case(st, me, cs["exp"])
        out[k] = dict(passed=r, got=dict(A10=me["A10"], A100=me["A100"]["epoch"], ARANK=me["ARANK"]["epoch"],
                                         U700=me["U700"]))
        ok &= r
    tr = GL.CandTracker()
    checks = [u for u in range(1, 801) if tr.is_check(u)]
    chk_ok = checks == list(range(50, 701, 50))
    ok &= chk_ok
    mut = {}
    for name, cls, pat in (("latest_on_ties", _TrackerLE, 10), ("patience_11", GL.CandTracker, 11)):
        caught = any(not check_case(*run_tracker(cls, cs, pat), cs["exp"]) for cs in cases.values())
        mut[name] = bool(caught)
    return dict(expected="candidate epochs, stop epochs and states of every hand-made case; update checks at "
                         "50..700", cases=out, check_points=checks, check_points_ok=bool(chk_ok), passed=bool(ok),
                bad_input="mutant trackers (latest on ties; patience 11)", mutants_caught=mut,
                fails_on_bad_input=bool(all(mut.values())))


def t4u() -> dict:
    """Item 4 (update checks) on a synthetic fit with batch 2 (6 train rows -> 3 updates per epoch), 240 epochs: 14
    checks at cumulative updates 50, 100, ..., 700 in epoch ceil(update / 3); hist updates_in_epoch = 3, cum_updates
    = 3 x epoch; U700 = the earliest lowest check. Must fail: the expected epochs of 4 updates per epoch."""
    d = synth_data(22)
    sp = synth_split(d)
    y = synth_labels(d, sp)
    dd = RT.DevData(d, "cpu", True)
    _, _, info = GL.fit_long(dd, d, sp, y, "GF4", C, GC0["lr"], GC0["wd"], 0, max_epochs=240, batch=2)
    uc = info["ucheck"]
    per = 3
    exp = np.array([[u, math.ceil(u / per)] for u in range(50, 701, 50)], float)
    got = uc[:, [0, 2]]
    h = info["hist"]
    hist_ok = bool((h[:, 5] == per).all() and np.array_equal(h[:, 6], per * h[:, 0]))
    k = int(np.argmin(uc[:, 1]))
    u_ok = info["cand"]["U700"]["updates"] == int(uc[k, 0]) and info["cand"]["U700"]["epoch"] == int(uc[k, 2])
    ok = np.array_equal(got, exp) and info["n_ucheck"] == 14 and hist_ok and u_ok
    bad_exp = np.array([[u, math.ceil(u / 4)] for u in range(50, 701, 50)], float)
    return dict(expected="14 checks at 50..700, epoch ceil(u / 3)", checks=got.tolist(), n_checks=info["n_ucheck"],
                hist_counts_ok=hist_ok, u700=info["cand"]["U700"], u700_ok=bool(u_ok), passed=bool(ok),
                bad_input="expected epochs for 4 updates per epoch", fails_on_bad_input=bool(not np.array_equal(
                    got, bad_exp)))


def save_synthetic_fit(dirp: Path, d, sp, y, cfg_sha: str, csha: str, rsha: str, epochs: int = 2) -> tuple:
    dd = RT.DevData(d, "cpu", True)
    job = dict(id=GL.fit_id("true", "GF7", 100, 0, 0, 0, GC0["cfg"]), batch="K1", phase="full", labels="true",
               perm_rep=None, group="GF7", fraction=100, subset=0, subset_seed=0, fold=0, seed=0, cfg=GC0["cfg"],
               lr=GC0["lr"], wd=GC0["wd"], max_epochs=epochs)
    model, states, info = GL.fit_long(dd, d, sp, y, "GF7", C, GC0["lr"], GC0["wd"], 0, max_epochs=epochs)
    pc = GL.score_cands(model, states, dd, "GF7", d.N, C)
    settings = dict(patience_sim=GL.PATIENCE_SIM, batch=GL.BATCH)
    meta = GR.make_meta("unit_test", job, settings, y, sp, sp, info, "TEST GPU", "cpu", torch.__version__, "test",
                        csha, rsha, cfg_sha, RD.keys_sha(d.keys), dict(score_time_s=0.0))
    part = GL.part_array(d.N, sp, sp)
    npz, pt = dirp / f"{job['id']}.npz", dirp / f"{job['id']}.pt"
    GR.save_fit(npz, pt, states, model.dims, "GF7", meta, pc, part, info["hist"], info["ucheck"], RD.keys_sha(d.keys))
    return job, npz, pt, meta, pc, part, info, states, model


def t6s(tmp_base: Path) -> dict:
    """Item 6 (synthetic, CPU): a short fit saved with the runner (make_meta, save_fit) is accepted by
    check_fit_files (the resume test); rejected: another config_sha, code_sha or runner_sha, .pt cut in half, .pt
    missing, .npz cut in half, .pt with another meta, .pt with one changed weight, another part array; no temporary
    file is left; the arrays read back equal the arrays written; the same fit run twice gives bit-identical arrays
    (hist without the seconds column, ucheck, percall, candidate sha1). Must fail: every damaged copy is rejected, and
    a fit with another seed differs."""
    d = synth_data(23)
    sp = synth_split(d)
    y = synth_labels(d, sp)
    tmp = tmp_base / f".gfl_tests_tmp_{os.getpid()}"
    shutil.rmtree(tmp, ignore_errors=True)
    (tmp / "src").mkdir(parents=True)
    cfg, csha, rsha = "c" * 40, GL.code_sha(), GR.runner_sha()
    ks = RD.keys_sha(d.keys)
    try:
        job, npz0, pt0, meta, pc, part, info, states, model = save_synthetic_fit(tmp / "src", d, sp, y, cfg, csha,
                                                                                  rsha)
        leftovers = [p.name for p in (tmp / "src").iterdir() if p.name.startswith(".")]
        with np.load(npz0, allow_pickle=False) as z:
            rb = dict(percall=np.array_equal(z["percall"], pc, equal_nan=True), part=np.array_equal(z["part"], part),
                      hist=np.array_equal(z["hist"], info["hist"], equal_nan=True),
                      ucheck=np.array_equal(z["ucheck"], info["ucheck"], equal_nan=True),
                      meta=json.loads(str(z["meta"])) == json.loads(json.dumps(meta)))

        def case(name, damage, cfg_sha=cfg, code=csha, runner=rsha, prt=part):
            dst = tmp / name
            dst.mkdir()
            npz, pt = dst / npz0.name, dst / pt0.name
            shutil.copy(npz0, npz)
            shutil.copy(pt0, pt)
            damage(npz, pt)
            ok, why, _ = GR.check_fit_files(npz, pt, job, cfg_sha, code, runner, ks, d.L, prt)
            return dict(accepted=bool(ok), reason=why)

        def cut(p):
            b = p.read_bytes()
            p.write_bytes(b[:len(b) // 2])

        st_cpu, key = GL.dedup_states(states)

        def other_meta(npz, pt):
            GF.torch_save_atomic(pt, dict(states=st_cpu, cand_key=key, dims=dict(model.dims), group="GF7",
                                          meta=dict(meta, train_time_s=meta["train_time_s"] + 1)))

        def other_weight(npz, pt):
            st2 = copy.deepcopy(st_cpu)
            k0 = next(iter(st2))
            st2[k0]["head.bias"] += 1.0
            GF.torch_save_atomic(pt, dict(states=st2, cand_key=key, dims=dict(model.dims), group="GF7", meta=meta))

        part2 = part.copy()
        part2[sp.train[0]] = GL.PART_UNUSED
        good = case("good", lambda n, p: None)
        bad = {"other_config_sha": case("cfg", lambda n, p: None, cfg_sha="d" * 40),
               "other_code_sha": case("code", lambda n, p: None, code="e" * 64),
               "other_runner_sha": case("runner", lambda n, p: None, runner="f" * 64),
               "pt_half": case("pt_half", lambda n, p: cut(p)), "pt_missing": case("pt_missing", lambda n, p: p.unlink()),
               "npz_half": case("npz_half", lambda n, p: cut(n)), "pt_other_meta": case("pt_meta", other_meta),
               "pt_other_weight": case("pt_weight", other_weight),
               "other_part": case("part", lambda n, p: None, prt=part2)}
        # the same fit twice, and a fit with another seed
        (tmp / "again").mkdir()
        _, npz1, _, meta1, pc1, _, info1, _, _ = save_synthetic_fit(tmp / "again", d, sp, y, cfg, csha, rsha)
        same = dict(percall=bool(np.array_equal(pc, pc1, equal_nan=True)),
                    hist_without_seconds=bool(np.array_equal(np.delete(info["hist"], 7, 1),
                                                             np.delete(info1["hist"], 7, 1), equal_nan=True)),
                    ucheck=bool(np.array_equal(info["ucheck"], info1["ucheck"], equal_nan=True)),
                    cand_state_sha1=meta["cand_state_sha1"] == meta1["cand_state_sha1"])
        dd = RT.DevData(d, "cpu", True)
        _, _, info_s1 = GL.fit_long(dd, d, sp, y, "GF7", C, GC0["lr"], GC0["wd"], 1, max_epochs=2)
        seed_differs = info_s1["cand_state_sha1"]["A100"] != meta["cand_state_sha1"]["A100"]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    rejected = not any(v["accepted"] for v in bad.values())
    ok = good["accepted"] and not leftovers and all(rb.values()) and all(same.values())
    return dict(expected="good file accepted, read back equal, no temporary file left, repeat bit-identical",
                good=good, read_back=rb, temporary_files_left=leftovers, damaged=bad, repeat=same, passed=bool(ok),
                bad_input="damaged / mismatching copies (must be rejected by the resume check); a fit with seed 1 "
                          "(must differ)", all_damaged_rejected=bool(rejected), other_seed_differs=bool(seed_differs),
                fails_on_bad_input=bool(rejected and seed_differs))


def uniformity_cases() -> dict:
    """{case: (got uniform, expected uniform)} of gf_learning.uniformity on hand-made metas."""
    base = dict(gpu_name="NVIDIA GeForce RTX 4090", code_sha="a" * 64, runner_sha="b" * 64,
                torch_version="2.10.0+cu128", commit="c" * 40)
    cases = {"all_equal": ([dict(base) for _ in range(3)], True), "empty": ([], False),
             "commit_differs": ([dict(base), dict(base, commit="d" * 40)], True)}
    for k in ("gpu_name", "code_sha", "runner_sha", "torch_version"):
        cases[f"{k}_differs"] = ([dict(base), dict(base), dict(base, **{k: "other"})], False)
        miss = dict(base)
        del miss[k]
        cases[f"{k}_missing"] = ([dict(base), miss], False)
    return {k: (bool(GR.uniformity(m)["uniform"]), e) for k, (m, e) in cases.items()}


def t6u() -> dict:
    """Uniformity check of the runner (gf_learning.uniformity, used by --status and therefore by the driver's DONE
    files): uniform only if every meta has the same gpu_name, code_sha, runner_sha and torch_version (a different
    commit is allowed); a difference or a missing value in any of the four, or no meta, gives not uniform.
    Must fail: the same cases with gpu_name dropped from UNIFORM_KEYS (examiner's mutant M15)."""
    got = uniformity_cases()
    ok = all(g == e for g, e in got.values()) and set(GR.UNIFORM_KEYS) == {"gpu_name", "code_sha", "runner_sha",
                                                                           "torch_version"}
    keep = GR.UNIFORM_KEYS
    try:
        GR.UNIFORM_KEYS = tuple(k for k in keep if k != "gpu_name")
        got_bad = uniformity_cases()
    finally:
        GR.UNIFORM_KEYS = keep
    bad = any(g != e for g, e in got_bad.values())
    return dict(expected="uniform only with one gpu_name, code_sha, runner_sha and torch_version",
                cases={k: dict(got=g, expected=e) for k, (g, e) in got.items()}, uniform_keys=list(GR.UNIFORM_KEYS),
                passed=bool(ok), bad_input="UNIFORM_KEYS without gpu_name", fails_on_bad_input=bool(bad))


class _Reached(Exception):
    pass


def t6g(tmp_base: Path) -> dict:
    """Start gates of the formal run (gf_learning.check_formal_gates): a passing precheck.json with the run's data
    sha256 and a complete, passing unit_tests.json with the current code_sha, runner_sha and tests_sha whose real
    mode ran on cuda are accepted; every damaged copy is rejected (precheck failed / other data; unit tests
    incomplete / failed / other code_sha / runner_sha / tests_sha / a mode with another tests_sha / real mode on cpu).
    The gate is also applied to a worker started directly with --worker-id: cmd_train (data loading, plan and the
    worker itself replaced by stubs) stops at the gate with damaged files and reaches the worker with good files.
    Must fail: every damaged copy is rejected, also through the worker path."""
    tmp = tmp_base / f".gfl_tests_gates_{os.getpid()}"
    shutil.rmtree(tmp, ignore_errors=True)
    settings = GR.make_settings(False, "d" * 64, "v" * 64, "k" * 40, GR.N_EPISODES)
    tsha = GR.tests_sha()
    pre = dict(passed=True, dataset_sha256="d" * 64, vis_sha256="v" * 64)
    mode = dict(all_passed=True, tests_sha=tsha)
    ut = dict(all_passed=True, complete=True, code_sha=GL.code_sha(), runner_sha=GR.runner_sha(), tests_sha=tsha,
              modes=dict(synthetic=dict(mode, device="cpu"), real=dict(mode, device="cuda")))
    variants = {
        "precheck_failed": (dict(pre, passed=False), ut),
        "precheck_other_data": (dict(pre, vis_sha256="w" * 64), ut),
        "tests_incomplete": (pre, dict(ut, complete=False)),
        "tests_failed": (pre, dict(ut, all_passed=False)),
        "other_code_sha": (pre, dict(ut, code_sha="0" * 64)),
        "other_runner_sha": (pre, dict(ut, runner_sha="0" * 64)),
        "other_tests_sha": (pre, dict(ut, tests_sha="0" * 64)),
        "mode_other_tests_sha": (pre, dict(ut, modes=dict(ut["modes"], synthetic=dict(mode, tests_sha="0" * 64)))),
        "all_other_tests_sha": (pre, dict(ut, tests_sha="0" * 64,
                                          modes={k: dict(v, tests_sha="0" * 64) for k, v in ut["modes"].items()})),
        "real_mode_on_cpu": (pre, dict(ut, modes=dict(ut["modes"], real=dict(mode, device="cpu")))),
    }

    def write(name, p, u):
        od = tmp / name
        od.mkdir(parents=True)
        (od / "precheck.json").write_text(json.dumps(p))
        (od / "unit_tests.json").write_text(json.dumps(u))
        return od

    def gate(od):
        try:
            GR.check_formal_gates(GL.FORMAL, settings, od)
            return True
        except SystemExit:
            return False

    saved = {k: getattr(GR, k) for k in ("current_settings", "load_plan", "code_dirty", "do_worker", "out_dir")}

    def via_worker(od):
        """'reached' if cmd_train with --worker-id passes the gate, 'stopped' if it exits before the worker."""
        GR.current_settings = lambda run: (None, settings)
        GR.load_plan = lambda run, st: dict(config_sha="c" * 40)
        GR.code_dirty = lambda: False
        GR.out_dir = lambda run: od

        def stub(*a, **k):
            raise _Reached()
        GR.do_worker = stub
        a = argparse.Namespace(run=GL.FORMAL, batch="K1", worker_id=0, workers=2, resume=True, smoke=False)
        try:
            GR.cmd_train(a)
            return "returned"
        except _Reached:
            return "reached"
        except SystemExit:
            return "stopped"
        finally:
            for k, v in saved.items():
                setattr(GR, k, v)

    try:
        good = write("good", pre, ut)
        good_ok, good_worker = gate(good), via_worker(good)
        bad = {}
        for name, (p, u) in variants.items():
            od = write(name, p, u)
            bad[name] = dict(accepted=gate(od), worker=via_worker(od))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    rejected = all(not v["accepted"] and v["worker"] == "stopped" for v in bad.values())
    ok = good_ok and good_worker == "reached"
    return dict(expected="good gate files accepted (also by a worker started with --worker-id); damaged copies "
                         "rejected", good=dict(accepted=good_ok, worker=good_worker), damaged=bad, passed=bool(ok),
                bad_input="damaged / mismatching precheck.json and unit_tests.json", fails_on_bad_input=bool(rejected))


# ----------------------------------------------------------------------------------------------------------------
# real-data tests
OLD_GF7_F0S0 = "gf-true-GF7-c25-f0-s0-" + GC0["cfg"]
OLD_GF6_F0S0 = "gf-true-GF6-c25-f0-s0-" + GC0["cfg"]


def old_meta(fid: str):
    p = RD.work_dir() / "gated_fusion" / "gf25_v1" / "fits" / f"{fid}.npz"
    if not p.exists():
        return None
    with np.load(p, allow_pickle=False) as z:
        return json.loads(str(z["meta"]))


def t1_real(dd, d, sp, y) -> tuple:
    """Item 1 on the real data (fold 0, seed 0, first grid cell, full train, true labels): for GF7, GF4 and GF6 (GF6
    feeds the first image twice: M6 slots, not the M7 slots of GF7), fit_gf and
    fit_long with max_epochs 25 (patience stop inside the window if fit_gf runs fewer than 25 epochs) and 5 (no stop);
    A10 sha1, A10 epoch, A10 val BCE and the history up to fit_gf's last epoch equal; record=False (25 epochs) gives
    the same per-epoch BCE, final weights and A10 / A100. Must fail: fit_long with one training label flipped."""
    out, ok, keep = {}, True, {}
    for g in ("GF7", "GF4", "GF6"):
        r = {}
        for E in (25, 5):
            m0, i0 = GF.fit_gf(dd, d, sp, y, g, C, GC0["lr"], GC0["wd"], 0, max_epochs=E)
            m1, st1, i1 = GL.fit_long(dd, d, sp, y, g, C, GC0["lr"], GC0["wd"], 0, max_epochs=E)
            Er = i0["epochs_run"]
            a = i1["cand"]["A10"]
            c = dict(fit_gf_epochs_run=Er, stop_inside_window=Er < E, fit_gf_best_epoch_1based=i0["best_epoch"] + 1,
                     a10_epoch=a["epoch"], a10_stop_epoch=a["stop_epoch"],
                     a10_sha1_equal=i1["cand_state_sha1"]["A10"] == i0["state_sha1"],
                     a10_val_bce_equal=a["val_bce"] == i0["val_loss"],
                     history_equal=bool(np.array_equal(hist_losses(i1["hist"])[:Er], np.asarray(i0["history"]))),
                     stop_consistent=(a["stopped"] == (Er < E)) and (a["stop_epoch"] == (Er if Er < E else None))
                     and a["epoch"] == i0["best_epoch"] + 1,
                     a10_equals_a100_without_stop=(Er < E) or i1["cand_state_sha1"]["A10"]
                     == i1["cand_state_sha1"]["A100"], fit_gf_state_sha1=i0["state_sha1"])
            cok = c["a10_sha1_equal"] and c["a10_val_bce_equal"] and c["history_equal"] and c["stop_consistent"] \
                and c["a10_equals_a100_without_stop"]
            if E == 25:
                m2, _, i2 = GL.fit_long(dd, d, sp, y, g, C, GC0["lr"], GC0["wd"], 0, max_epochs=E, record=False)
                c["record_off_equal"] = bool(np.array_equal(hist_losses(i1["hist"]), hist_losses(i2["hist"]))
                                             and GF.state_sha1(m1) == GF.state_sha1(m2)
                                             and all(i1["cand_state_sha1"][k] == i2["cand_state_sha1"][k]
                                                     for k in ("A10", "A100")))
                cok &= c["record_off_equal"]
                keep[g] = i1
                c["slot_group"] = i1["slot_group"]
                if g in ("GF7", "GF6"):
                    om = old_meta(OLD_GF7_F0S0 if g == "GF7" else OLD_GF6_F0S0)
                    c["info_gf25_v1_state_sha1"] = None if om is None else om["state_sha1"]
                    c["info_equal_to_gf25_v1_file"] = None if om is None else (om["state_sha1"]
                                                                               == i1["cand_state_sha1"]["A10"])
            r[f"epochs{E}"] = c
            ok &= cok
        out[g] = r
    y1 = y.copy()
    k = int(sp.train[0])
    y1[k] = 1.0 - y1[k]
    _, _, ib = GL.fit_long(dd, d, sp, y1, "GF7", C, GC0["lr"], GC0["wd"], 0, max_epochs=5)
    bad = ib["cand_state_sha1"]["A10"] != out["GF7"]["epochs5"]["fit_gf_state_sha1"]
    return dict(expected="fit_long A10 = fit_gf (state sha1, epoch, val BCE, history up to fit_gf's last epoch); "
                         "record off = on", groups=out, passed=bool(ok),
                bad_input="fit_long (GF7, 5 epochs) with one training label flipped against fit_gf",
                fails_on_bad_input=bool(bad)), keep


def t1u_real(dd, d, sp, y, info_gf7_100, sub25, y25) -> tuple:
    """Item 4 / 1 (update checks) in real short fits: GF7 at 100 % (25 epochs: 30 updates per epoch, 750 updates ->
    14 checks at 50..700, epoch ceil(u / 30)) and GF4 at 25 % subset 1 (25 epochs: 8 updates per epoch, 200 updates
    -> 4 checks at 50..200, epoch ceil(u / 8)). Must fail: the 25 % checks against the 100 % expectation."""
    out, ok = {}, True
    _, st25, i25 = GL.fit_long(dd, d, sub25, y25, "GF4", C, GC0["lr"], GC0["wd"], 0, max_epochs=25)
    for name, info, n_tr in (("GF7_p100", info_gf7_100, len(sp.train)), ("GF4_p025", i25, len(sub25.train))):
        per = math.ceil(n_tr / GL.BATCH)
        total = per * 25
        exp_u = [u for u in range(50, 701, 50) if u <= total]
        uc = info["ucheck"]
        n = info["n_ucheck"]
        got = uc[:n, [0, 2]].tolist()
        exp = [[float(u), float(math.ceil(u / per))] for u in exp_u]
        h = info["hist"]
        hist_ok = bool((h[:, 5] == per).all() and np.array_equal(h[:, 6], per * h[:, 0]))
        rest_nan = bool(np.isnan(uc[n:]).all())
        r = dict(train_rows=int(n_tr), updates_per_epoch=per, total_updates=total, n_checks=n, checks=got,
                 expected=exp, hist_counts_ok=hist_ok, unreached_rows_nan=rest_nan)
        ok &= got == exp and hist_ok and rest_nan
        out[name] = r
    bad = out["GF4_p025"]["checks"] != out["GF7_p100"]["expected"]
    return dict(expected="update checks exactly at 50, 100, ... (<= 700 and <= the updates run), epoch ceil(u / "
                         "updates per epoch)", fits=out, passed=bool(ok), bad_input="25 % checks against the 100 % "
                "expectation", fails_on_bad_input=bool(bad)), (st25, i25)


def t2_subsets(d, info25, dd, y_by) -> dict:
    """Item 2: for the five folds and subsets 1-3: 8 / 16 / 24 / 32 scenes per task and fold, 480 / 960 / 1440 / 1920
    rows, nested, no validation or test scene, 100 % = sp.train unchanged; subsets of different seeds differ; the
    train rows with finite labels equal the subset for true, perm0..perm4 (the subset does not depend on the labels);
    standardisation buffers of a GF7 fit at 25 % (2 epochs) = statistics recomputed from the subset rows only
    (independent numpy) and differ from the full-train statistics.
    Must fail: the full-train statistics against the buffers (difference larger than the tolerance)."""
    counts, ok = {}, True
    rows_exp = {25: 480, 50: 960, 75: 1440, 100: 1920}
    for f in range(RD.N_FOLDS):
        sp = RD.make_split(d, f)
        full = GL.subset_split(d, sp, 100, 0)
        ok &= np.array_equal(full.train, sp.train)
        per_u = {}
        for u in (1, 2, 3):
            prev, r = None, {}
            for frac in (25, 50, 75):
                sub = GL.subset_split(d, sp, frac, GL.subset_seed_of(u))
                cells = sub.train_cells
                tasks = np.bincount([int(d.task_id[d.cell_id == c][0]) for c in cells], minlength=10)
                good = len(sub.train) == rows_exp[frac] and (tasks == GL.SCENES_PER_TASK[frac]).all() \
                    and not np.isin(cells, sp.val_cells).any() and not np.isin(cells, sp.test_cells).any() \
                    and (prev is None or np.isin(prev, cells).all()) and np.isin(sub.train, sp.train).all() \
                    and np.array_equal(sub.val, sp.val) and np.array_equal(sub.test, sp.test)
                ok &= bool(good)
                prev = cells
                r[frac] = dict(rows=int(len(sub.train)), scenes=int(len(cells)), ok=bool(good))
            per_u[u] = r
        diff_seed = all(not np.array_equal(GL.subset_split(d, sp, 25, GL.subset_seed_of(1)).train_cells,
                                           GL.subset_split(d, sp, 25, GL.subset_seed_of(u)).train_cells)
                        for u in (2, 3))
        ok &= diff_seed
        counts[f] = dict(subsets=per_u, full_rows=int(len(full.train)), seeds_differ=bool(diff_seed))
    # labels do not change the subset (finite train rows = subset rows)
    lab_ok = True
    sp0 = RD.make_split(d, 0)
    for frac, u in ((25, 1), (50, 2), (100, 0)):
        sub = GL.subset_split(d, sp0, frac, GL.subset_seed_of(u))
        for lab in GL.LABELS:
            yy = GL.fit_labels_l(d, sp0, sub, lab, 0)
            fin = sp0.train[np.isfinite(yy[sp0.train])]
            lab_ok &= bool(np.array_equal(np.sort(fin), np.sort(sub.train)))
    ok &= lab_ok
    # standardisation statistics
    sub25 = GL.subset_split(d, sp0, 25, GL.subset_seed_of(1))
    m7, _, _ = GL.fit_long(dd, d, sub25, y_by, "GF7", C, GC0["lr"], GC0["wd"], 0, max_epochs=2)
    st, st_ok, st_bad = {}, True, True
    for name, src in RD.GROUPS["M7"]:
        mu, sd = np_slot_stats(d, src, sub25.train)
        mu_f, sd_f = np_slot_stats(d, src, sp0.train)
        bm = getattr(m7, f"mu_{name}").cpu().double().numpy()
        bs = getattr(m7, f"sd_{name}").cpu().double().numpy()
        dm, dsd = float(np.max(np.abs(bm - mu))), float(np.max(np.abs(bs - np.maximum(sd, 1e-6))))
        tol_m, tol_s = 1e-4 * max(1.0, float(np.max(np.abs(mu)))), 1e-4 * max(1.0, float(sd.max()))
        dmf = float(np.max(np.abs(bm - mu_f)))
        st[name] = dict(max_abs_mu_subset=dm, max_abs_sd_subset=dsd, max_abs_mu_full=dmf,
                        ok=dm <= tol_m and dsd <= tol_s)
        st_ok &= st[name]["ok"]
        st_bad &= dmf > tol_m
    ok &= st_ok
    return dict(expected="subset sizes 8/16/24/32 scenes per task, 480/960/1440/1920 rows, nested, outside val and "
                         "test, seed-dependent, label-independent; statistics from the subset rows only",
                folds=counts, labels_keep_subset=bool(lab_ok), stats_gf7_p025=st, stats_subset_only=bool(st_ok),
                passed=bool(ok), bad_input="full-train statistics against the 25 % buffers",
                fails_on_bad_input=bool(st_bad))


def t3_real(d) -> dict:
    """Item 3: for the five folds, the validation pairs under true labels = comp.pairs.build_pairs(25) restricted to
    pairs whose two keys are validation episodes of the fold (sets of key pairs); both members are validation rows;
    under perm0 (fold 0..4, seed 0) every pair has fit label 1 / 0, the label-0 member n_calls >= 25, same scene, and
    the set differs from the true-label set. Must fail: the pairs with c = 1 (no n_calls condition) and the pairs of
    fold f against the restriction for fold f + 1."""
    from comp import pairs as CP
    P = CP.build_pairs(C)
    keys = d.keys
    out, ok, bad = {}, True, True
    pair_sets = {}
    for f in range(RD.N_FOLDS):
        sp = RD.make_split(d, f)
        vk = set(keys[sp.val].tolist())
        ref = {(str(a), str(b)) for a, b in zip(P.f_key, P.s_key) if str(a) in vk and str(b) in vk}
        y = GL.fit_labels_l(d, sp, sp, "true", 0)
        fv, sv = GL.val_pairs(d, sp, y)
        got = {(keys[a], keys[b]) for a, b in zip(fv, sv)}
        in_val = bool(np.isin(np.concatenate([fv, sv]), sp.val).all())
        yp = GL.fit_labels_l(d, sp, sp, "perm0", 0)
        fp, spp = GL.val_pairs(d, sp, yp)
        perm_ok = bool((yp[fp] == 1).all() and (yp[spp] == 0).all() and (d.n_calls[spp] >= C).all()
                       and (d.cell_id[fp] == d.cell_id[spp]).all() and (d.in_E[fp] == 1).all()
                       and (d.in_E[spp] == 1).all() and np.isin(np.concatenate([fp, spp]), sp.val).all())
        got_p = {(keys[a], keys[b]) for a, b in zip(fp, spp)}
        f1, s1 = GL.val_pairs(d, sp, y, 1)
        got1 = {(keys[a], keys[b]) for a, b in zip(f1, s1)}
        r = dict(n_pairs=len(got), n_ref=len(ref), equal=got == ref, both_in_val=in_val, n_pairs_perm0=len(got_p),
                 perm0_follows_labels=perm_ok, perm0_differs=got_p != got, n_pairs_c1=len(got1))
        ok &= r["equal"] and in_val and perm_ok and r["perm0_differs"] and len(got) > 0
        bad &= got1 != ref
        pair_sets[f] = (got, ref)
        out[f] = r
    bad &= all(pair_sets[f][0] != pair_sets[(f + 1) % 5][1] for f in range(5))
    return dict(expected="true-label validation pairs = build_pairs(25) within the fold's validation episodes; perm0 "
                         "pairs follow the permuted labels", folds=out, passed=bool(ok),
                bad_input="c = 1 (no n_calls condition); fold f pairs against fold f + 1",
                fails_on_bad_input=bool(bad))


ROWS_EXP = {25: 480, 50: 960, 75: 1440, 100: 1920}


def check_ctx_wiring(ctx_cls, d, settings: dict, jobs: list) -> dict:
    """Every job through ctx_cls(d, folds).for_job (one context for all jobs, as a worker uses it) against the
    direct computation: RD.make_split, GL.subset_split(fraction, subset_seed_of(subset)), GL.fit_labels_l and an
    independent part array; the subset rows of one (fold, fraction, subset) must be the same for every training seed
    and both groups."""
    ctx = ctx_cls(d, settings["folds"])
    sps, subs, ys = {}, {}, {}
    sub_sha = {}
    n_bad, first_bad = 0, []
    for j in jobs:
        f, fr, u, s, lab = j["fold"], j["fraction"], j["subset"], j["seed"], j["labels"]
        if f not in sps:
            sps[f] = RD.make_split(d, f)
        sp = sps[f]
        if (f, fr, u) not in subs:
            subs[(f, fr, u)] = GL.subset_split(d, sp, fr, GL.subset_seed_of(u))
        sub = subs[(f, fr, u)]
        if (lab, f, fr, u, s) not in ys:
            ys[(lab, f, fr, u, s)] = GL.y_fit_sha(GL.fit_labels_l(d, sp, sub, lab, s))
        sp_full, sp_sub, y, part = ctx.for_job(j)
        unused = np.setdiff1d(sp.train, sub.train)
        chk = dict(
            job_fields=j["subset_seed"] == GL.subset_seed_of(u) and (u == 0) == (fr == 100)
            and j["perm_rep"] == GL.perm_rep_of(lab),
            full_split=np.array_equal(sp_full.train, sp.train) and np.array_equal(sp_full.val, sp.val)
            and np.array_equal(sp_full.test, sp.test),
            subset_rows=np.array_equal(sp_sub.train, sub.train) and np.array_equal(sp_sub.train_cells, sub.train_cells)
            and len(sp_sub.train) == ROWS_EXP[fr],
            subset_val_test=np.array_equal(sp_sub.val, sp.val) and np.array_equal(sp_sub.test, sp.test),
            labels=GL.y_fit_sha(y) == ys[(lab, f, fr, u, s)]
            and np.array_equal(np.flatnonzero(np.isfinite(y)), np.sort(np.concatenate([sub.train, sp.val]))),
            part=np.array_equal(np.flatnonzero(part == GL.PART_TRAIN), np.sort(sub.train))
            and np.array_equal(np.flatnonzero(part == GL.PART_VAL), np.sort(sp.val))
            and np.array_equal(np.flatnonzero(part == GL.PART_TEST), np.sort(sp.test))
            and np.array_equal(np.flatnonzero(part == GL.PART_UNUSED), np.sort(unused)) and part.dtype == np.int8)
        sub_sha.setdefault((f, fr, u), set()).add(GL.rows_sha(sp_sub.train))
        if not all(chk.values()):
            n_bad += 1
            if len(first_bad) < 5:
                first_bad.append(dict(id=j["id"], failed=[k for k, v in chk.items() if not v]))
    same_subset = all(len(v) == 1 for v in sub_sha.values())
    return dict(n_jobs=len(jobs), n_jobs_wrong=n_bad, first_wrong=first_bad, n_label_sets=len(ys),
                n_subsets=len(sub_sha), subset_same_for_all_seeds_and_groups=bool(same_subset),
                ok=bool(n_bad == 0 and same_subset and len(jobs) > 0))


class _CtxFullTrain(GR.Ctx):
    """Mutant (examiner's M12a): every fraction trains on all training rows."""

    def sub(self, fold, fraction, u):
        return self.splits[fold]


class _CtxSeedSubset(GR.Ctx):
    """Mutant (examiner's M08): the subset changes with the training seed."""

    def for_job(self, j):
        sp_full = self.splits[j["fold"]]
        sub = GL.subset_split(self.d, sp_full, j["fraction"], GL.subset_seed_of(j["subset"]) + j["seed"])
        y = GL.fit_labels_l(self.d, sp_full, sub, j["labels"], j["seed"])
        return sp_full, sub, y, GL.part_array(self.d.N, sp_full, sub)


def t2r_ctx(d) -> dict:
    """Items 2 and 5 through the runner's own wiring: all 2,460 formal jobs (K1-K4, the job list of plan.json) through
    gf_learning.Ctx.for_job, which run_one uses for every fit: full split, subset rows and scenes, labels (y_fit_sha
    and the finite rows = used train + validation rows) and the part array equal the direct computation; one subset
    per (fold, fraction, subset) for all three training seeds and both groups; job fields subset_seed / perm_rep
    consistent. Must fail: two mutant contexts (all training rows at every fraction; subset seed plus training seed)
    on the jobs of the first grid configuration."""
    settings = GR.make_settings(False, "-", "-", RD.keys_sha(d.keys), d.N)
    jobs = GR.all_jobs(settings, False)
    res = check_ctx_wiring(GR.Ctx, d, settings, jobs)
    ok = res["ok"] and len(jobs) == sum(GL.BATCH_SIZES.values())
    sel = [j for j in jobs if j["cfg"] == GC0["cfg"]]
    mut = {name: check_ctx_wiring(cls, d, settings, sel) for name, cls in (("all_train_rows", _CtxFullTrain),
                                                                           ("subset_seed_plus_seed", _CtxSeedSubset))}
    caught = {k: not v["ok"] for k, v in mut.items()}
    return dict(expected="Ctx.for_job = direct subset_split / fit_labels_l / part for every formal job; one subset for "
                         "all seeds", formal=res, n_formal_jobs=len(jobs), passed=bool(ok),
                bad_input="mutant contexts (all train rows; subset seed + training seed)",
                mutants={k: dict(n_jobs_wrong=v["n_jobs_wrong"], same_subset=v["subset_same_for_all_seeds_and_groups"],
                                 caught=caught[k]) for k, v in mut.items()},
                fails_on_bad_input=bool(all(caught.values())))


def t3f_real(dd, d) -> dict:
    """Item 3 inside fit_long: short GF4 fits (2 epochs, first grid cell) with permuted labels (perm0 at 25 % subset
    1 seed 0; perm2 at 100 % seed 1; fold 0): n_val_pairs and hist column n_val_pairs equal the number of
    val_pairs(permuted labels), which differs from the true-label count; the validation AUROC of the last epoch (hist)
    equals, bit for bit, val_auroc of the returned final weights on the permuted pairs (episode_scores on the same
    rows). Must fail: the true-label pairs against the fit's record (count and last-epoch AUROC)."""
    sp = RD.make_split(d, 0)
    sg = GF.slot_group_of("GF4")
    out, ok, bad = {}, True, True
    for lab, fr, u, s in (("perm0", 25, 1, 0), ("perm2", 100, 0, 1)):
        sub = GL.subset_split(d, sp, fr, GL.subset_seed_of(u))
        yp = GL.fit_labels_l(d, sp, sub, lab, s)
        yt = GL.fit_labels_l(d, sp, sub, "true", s)
        fp, spp = GL.val_pairs(d, sub, yp)
        ft, st = GL.val_pairs(d, sub, yt)
        m, _, info = GL.fit_long(dd, d, sub, yp, "GF4", C, GC0["lr"], GC0["wd"], s, max_epochs=2)
        h = info["hist"]
        rows_p = np.unique(np.concatenate([fp, spp]))
        auc_p = GL.val_auroc(GL.episode_scores(m, dd, sg, rows_p, C, d.N), fp, spp)
        rows_t = np.unique(np.concatenate([ft, st]))
        auc_t = GL.val_auroc(GL.episode_scores(m, dd, sg, rows_t, C, d.N), ft, st)
        r = dict(n_val_pairs_fit=info["n_val_pairs"], hist_n_val_pairs=sorted(set(h[:, 4].tolist())),
                 n_pairs_permuted=int(len(fp)), n_pairs_true=int(len(ft)), hist_last_val_auroc=float(h[-1, 3]),
                 val_auroc_permuted_pairs=auc_p, val_auroc_true_pairs=auc_t)
        good = info["n_val_pairs"] == len(fp) and bool((h[:, 4] == len(fp)).all()) and len(fp) != len(ft) \
            and len(fp) > 0 and float(h[-1, 3]) == auc_p
        r["ok"] = bool(good)
        ok &= good
        bad &= info["n_val_pairs"] != len(ft) and float(h[-1, 3]) != auc_t
        out[f"{lab}_p{fr:03d}_s{s}"] = r
    return dict(expected="fit_long builds its validation pairs from the permuted fit labels", fits=out,
                passed=bool(ok), bad_input="true-label pairs against the fit's record", fails_on_bad_input=bool(bad))


def t5_labels(d) -> dict:
    """Item 5: perm0 at 100 % = v4_train.fit_labels_v4(perm) and its y_fit_sha = the perm y_fit_sha of gf25_v1
    (complementarity/results/gated_fusion/fits.csv) for every (fold, seed); the generic loop of perm r >= 1 with the
    three-element seed reproduces fit_labels_v4 (the loop is a faithful copy); unused train rows and test rows NaN,
    used train and validation rows finite; labels of GF4 and GF7 jobs of the same (labels, fraction, subset, fold,
    seed) equal through the runner's label cache (no group argument); perm1..perm4 differ from perm0 and from each
    other; within-task label counts of the used train rows and of the validation rows preserved by every permutation.
    Must fail: the gf25_v1 sha of seed s + 1 against ours of seed s; the perm0 labels against perm1."""
    p = GR.REPO / "complementarity" / "results" / "gated_fusion" / "fits.csv"
    old = {}
    with open(p, newline="") as fh:
        for r in csv.DictReader(fh):
            if r["labels"] == "perm":
                old.setdefault((int(r["fold"]), int(r["seed"])), set()).add(r["y_fit_sha"])
    cmp_old, ok = {}, True
    loop_ok, nan_ok, cnt_ok, distinct_ok = True, True, True, True
    for f in range(RD.N_FOLDS):
        sp = RD.make_split(d, f)
        full = GL.subset_split(d, sp, 100, 0)
        for s in (0, 1, 2):
            y0 = GL.fit_labels_l(d, sp, full, "perm0", s)
            v4y = V4.fit_labels_v4(d, sp, "perm", s)
            eq_v4 = bool(np.array_equal(y0, v4y, equal_nan=True))
            sha = GL.y_fit_sha(y0)
            m = len(old.get((f, s), ())) == 1 and sha in old[(f, s)]
            cmp_old[f"f{f}s{s}"] = dict(equal_fit_labels_v4=eq_v4, y_fit_sha=sha, equal_gf25_v1=bool(m))
            ok &= eq_v4 and m
            loop = GL.perm_labels(d, sp, np.random.default_rng([V4.PERM_SEED, f, s]))
            loop_ok &= bool(np.array_equal(loop, v4y, equal_nan=True))
            for frac, u in ((25, 1), (100, 0), (50, 3)):
                sub = GL.subset_split(d, sp, frac, GL.subset_seed_of(u))
                unused = np.setdiff1d(sp.train, sub.train)
                yt = GL.fit_labels_l(d, sp, sub, "true", s)
                ys = {lab: GL.fit_labels_l(d, sp, sub, lab, s) for lab in GL.LABELS}
                shas = [GL.y_fit_sha(ys[f"perm{r}"]) for r in GL.PERM_REPS]
                distinct_ok &= len(set(shas)) == 5
                for lab, yy in ys.items():
                    nan_ok &= bool(np.isnan(yy[sp.test]).all() and np.isnan(yy[unused]).all()
                                   and np.isfinite(yy[sub.train]).all() and np.isfinite(yy[sp.val]).all())
                    for part in (sub.train, sp.val):
                        for t in range(d.n_tasks):
                            idx = part[d.task_id[part] == t]
                            cnt_ok &= float(yy[idx].sum()) == float(yt[idx].sum())
    ok &= loop_ok and nan_ok and cnt_ok and distinct_ok
    # GF4 and GF7 share the labels: through the runner's job list and label cache
    settings = GR.make_settings(False, "-", "-", RD.keys_sha(d.keys), d.N)
    ctx = GR.Ctx(d, settings["folds"])
    shas = {}
    for j in GR.all_jobs(settings, False, ["K1", "K2", "K4"]):
        if j["cfg"] != GC0["cfg"]:
            continue
        _, _, yy, _ = ctx.for_job(j)
        shas.setdefault((j["labels"], j["fraction"], j["subset"], j["fold"], j["seed"]), {})[j["group"]] = \
            GL.y_fit_sha(yy)
    share = all(len(set(v.values())) == 1 for v in shas.values())
    ok &= share
    bad_old = (0, 1) in old and cmp_old["f0s0"]["y_fit_sha"] not in old[(0, 1)]
    sp0 = RD.make_split(d, 0)
    bad_p = not np.array_equal(GL.fit_labels_l(d, sp0, sp0, "perm0", 0), GL.fit_labels_l(d, sp0, sp0, "perm1", 0),
                               equal_nan=True)
    return dict(expected="perm0 = fit_labels_v4 = gf25_v1 y_fit_sha; loop faithful; NaN rows; counts preserved; GF4 "
                         "= GF7 labels; perm1-4 distinct", perm0_vs_v4_and_gf25_v1=cmp_old, loop_reproduces_v4=loop_ok,
                nan_rows_ok=bool(nan_ok), within_task_counts_preserved=bool(cnt_ok),
                five_permutations_distinct=bool(distinct_ok), gf4_gf7_same_labels=bool(share),
                n_label_keys_checked=len(shas), passed=bool(ok),
                bad_input="gf25_v1 sha of seed 1 against ours of seed 0; perm0 against perm1",
                fails_on_bad_input=bool(bad_old and bad_p))


def t6_real(dd, d, sp, y, tmp_base: Path) -> dict:
    """Item 6 on the real data (device of the run): GF7 at 100 %, 3 epochs, run twice: hist (without seconds), ucheck,
    candidate sha1 and the (4, N, 25) per-call arrays bit-identical; written with the runner and accepted by
    check_fit_files, rejected with another code_sha. Must fail: a run with seed 1 differs."""
    res = []
    for seed in (0, 0, 1):
        m, st, info = GL.fit_long(dd, d, sp, y, "GF7", C, GC0["lr"], GC0["wd"], seed, max_epochs=3)
        pc = GL.score_cands(m, st, dd, "GF7", d.N, C)
        res.append((m, st, info, pc))
    a, b, c = res
    same = dict(hist_without_seconds=bool(np.array_equal(np.delete(a[2]["hist"], 7, 1), np.delete(b[2]["hist"], 7, 1),
                                                          equal_nan=True)),
                ucheck=bool(np.array_equal(a[2]["ucheck"], b[2]["ucheck"], equal_nan=True)),
                cand_state_sha1=a[2]["cand_state_sha1"] == b[2]["cand_state_sha1"],
                percall=bool(np.array_equal(a[3], b[3], equal_nan=True)))
    differs = a[2]["cand_state_sha1"] != c[2]["cand_state_sha1"]
    tmp = tmp_base / f".gfl_tests_real_{os.getpid()}"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    try:
        job = dict(id=GL.fit_id("true", "GF7", 100, 0, 0, 0, GC0["cfg"]), batch="K1", phase="full", labels="true",
                   perm_rep=None, group="GF7", fraction=100, subset=0, subset_seed=0, fold=0, seed=0, cfg=GC0["cfg"],
                   lr=GC0["lr"], wd=GC0["wd"], max_epochs=3)
        cfg, csha, rsha, ks = "c" * 40, GL.code_sha(), GR.runner_sha(), RD.keys_sha(d.keys)
        meta = GR.make_meta("unit_test", job, dict(patience_sim=10, batch=64), y, sp, sp, a[2], "TEST", dd.device,
                            torch.__version__, "test", csha, rsha, cfg, ks, dict(score_time_s=0.0))
        part = GL.part_array(d.N, sp, sp)
        npz, pt = tmp / f"{job['id']}.npz", tmp / f"{job['id']}.pt"
        GR.save_fit(npz, pt, a[1], a[0].dims, "GF7", meta, a[3], part, a[2]["hist"], a[2]["ucheck"], ks)
        acc = GR.check_fit_files(npz, pt, job, cfg, csha, rsha, ks, d.L, part)[0]
        rej = not GR.check_fit_files(npz, pt, job, cfg, "0" * 64, rsha, ks, d.L, part)[0]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ok = all(same.values()) and acc and rej
    return dict(expected="same real short fit twice bit-identical; file accepted; other code_sha rejected",
                repeat=same, file_accepted=bool(acc), other_code_sha_rejected=bool(rej), device=dd.device,
                passed=bool(ok), bad_input="the same fit with seed 1", fails_on_bad_input=bool(differs))


# ----------------------------------------------------------------------------------------------------------------
def run_synthetic(tmp_base: Path) -> dict:
    RT.setup_torch(1)
    return {"1s_fit_long_equals_fit_gf_synthetic": t1s(), "3s_val_pairs_constructed": t3s(),
            "3v_val_auroc_artificial": t3v(), "4_candidates_hand_made": t4(), "4u_update_checks_synthetic": t4u(),
            "6s_files_resume_repeat": t6s(tmp_base), "6u_uniformity": t6u(), "6g_formal_gates": t6g(tmp_base)}


def run_real(device: str, tmp_base: Path) -> dict:
    RT.setup_torch(1)
    d = RD.load_dataset(GR.dataset_path(), GR.vis_file(), mmap_vis=False)
    dd = RT.DevData(d, device, True)
    sp = RD.make_split(d, 0)
    y = GL.fit_labels_l(d, sp, sp, "true", 0)
    assert np.array_equal(y, GF.fit_labels(d, sp, "true", 0), equal_nan=True)
    tests = {}
    tests["1_fit_long_equals_fit_gf_real"], keep = t1_real(dd, d, sp, y)
    sub25 = GL.subset_split(d, sp, 25, GL.subset_seed_of(1))
    y25 = GL.fit_labels_l(d, sp, sub25, "true", 0)
    tests["1u_update_checks_real"], _ = t1u_real(dd, d, sp, y, keep["GF7"], sub25, y25)
    tests["2_subsets_statistics"] = t2_subsets(d, None, dd, y25)
    tests["2r_runner_ctx_wiring"] = t2r_ctx(d)
    tests["3_val_pairs_real"] = t3_real(d)
    tests["3f_fit_long_perm_val_pairs_real"] = t3f_real(dd, d)
    tests["5_labels"] = t5_labels(d)
    tests["6r_repeat_and_files_real"] = t6_real(dd, d, sp, y, tmp_base)
    return tests


def test_ok(t: dict) -> bool:
    return bool(t.get("passed")) and bool(t.get("fails_on_bad_input"))


def _json_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return str(o)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--real", action="store_true")
    ap.add_argument("--device", default="cpu", choices=["cpu", "cuda"], help="device of the --real fits")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if not (a.synthetic or a.real):
        sys.exit("give --synthetic and / or --real")
    if a.device == "cpu" and os.environ.get("CUDA_VISIBLE_DEVICES", None) != "":
        sys.exit('run with CUDA_VISIBLE_DEVICES="" (CPU), or give --device cuda')
    if a.device == "cuda":
        GR.pick_device()
    out = Path(a.out) if a.out else GR.out_dir(GL.FORMAL) / "unit_tests.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    csha = GL.code_sha()
    tsha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    rsha = GR.runner_sha()
    prev = json.loads(out.read_text()) if out.exists() else {}
    same_code = prev.get("code_sha") == csha and prev.get("tests_sha") == tsha and prev.get("runner_sha") == rsha
    keep = prev.get("tests", {}) if same_code else {}
    modes = prev.get("modes", {}) if same_code else {}
    new = {}
    for mode, fn in (("synthetic", lambda: run_synthetic(out.parent)), ("real", lambda: run_real(a.device,
                                                                                                   out.parent))):
        if not getattr(a, mode):
            continue
        t0 = time.time()
        res = fn()
        for t in res.values():
            t["mode"] = mode
        new.update(res)
        gpu = torch.cuda.get_device_name(0) if (mode == "real" and a.device == "cuda") else None
        modes[mode] = dict(time=now_tpe(), seconds=round(time.time() - t0, 1),
                           device="cpu" if mode == "synthetic" else a.device, gpu_name=gpu, torch=torch.__version__,
                           commit=GR.git_commit(), tests_sha=tsha, all_passed=all(test_ok(t) for t in res.values()))
    tests = {**keep, **new}
    expected = list(SYNTHETIC) + list(REAL)
    complete = all(k in tests for k in expected)
    doc = dict(all_passed=bool(complete and all(test_ok(tests[k]) for k in expected)), complete=bool(complete),
               expected_tests=expected, code_sha=csha, tests_sha=tsha, runner_sha=rsha, modes=modes, tests=tests)
    tmp = out.with_name(f".{out.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(doc, indent=1, default=_json_default))
    os.replace(tmp, out)
    for k in expected:
        if k in new:
            t = new[k]
            print(f"{k:<40} passed={t['passed']} fails_on_bad_input={t.get('fails_on_bad_input', '-')}")
    print(f"this call: {'ALL PASSED' if all(test_ok(t) for t in new.values()) else 'FAILED'}; file: complete="
          f"{complete} all_passed={doc['all_passed']} -> {out}")
    sys.exit(0 if all(test_ok(t) for t in new.values()) else 1)


if __name__ == "__main__":
    main()
