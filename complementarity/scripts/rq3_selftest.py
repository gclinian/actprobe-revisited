"""Fast self-tests of the RQ3 pipeline on SYNTHETIC data (no real data is read).

  $COMP_PY -B complementarity/scripts/rq3_selftest.py [--device cpu|cuda] [--out-json <file>]

Tests
  planted     a signal planted in one modality (A, P, or the image of calls >= 3 only, so V0 does not carry it) is found
              by the groups that see it (test AUROC >= 0.80) and not by the others (<= 0.70), for the LSTM and the
              logistic regression. The image signal must be found by M3, M5, M7 and NOT by M6 (which sees V0 only).
  no_test     the fitting code never touches test scenes: test-scene inputs set to NaN, fit -> all parameters,
              statistics and validation losses finite; a split whose fit indices include a test cell is refused;
              the labels handed to the fit are NaN on every test episode.
  m6_m7       M6 and M7: identical slots, input dimensions, state-dict shapes and parameter count.
  one_call    the logistic-regression summary of an episode with a single call is finite (range = 0).
  shuffle     negative-control permutation keeps every task's base rate on train+val and leaves test hidden; it
              depends only on (fold, training seed), not on the group, so shuffled M6 and M7 share their labels.
  swap        donors: same cell, set E, not self, at least as many calls within the cutoff; deterministic per repeat.
              The swapped Vt slot keeps the receiver's call 0 and takes calls 1..c-1 from the donor (LSTM inputs and
              LR summaries); A, P, V0 unchanged; a model of M6 (no Vt source) gives identical scores under a swap.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):     # shared servers: cap BLAS threads
    os.environ.setdefault(_v, "4")

import argparse
import json
import time
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import roc_auc_score

from comp import rq3_data as RD, rq3_models as RM, rq3_train as RT


def synthetic(n_cells=200, reps=6, n_tasks=10, seed=0, signal=None, strength=1.0) -> RD.Data:
    rng = np.random.default_rng(seed)
    N = n_cells * reps
    cell = np.repeat(np.arange(n_cells), reps)
    task = cell % n_tasks
    fold = (cell // n_tasks) % RD.N_FOLDS
    L = rng.integers(15, 26, size=N)
    L[rng.random(N) < 0.05] = 1                                 # some one-call episodes
    fail = (rng.random(N) < 0.35).astype(np.int64)
    T = RD.T_MAX
    A = rng.standard_normal((N, T, RD.A_DIM), dtype=np.float32)
    P = rng.standard_normal((N, T, RD.P_DIM), dtype=np.float32)
    V = rng.standard_normal((N, T, RD.V_SLOT_DIM), dtype=np.float32)
    s = (2 * fail - 1)[:, None, None] * strength
    if signal == "A":
        A[:, :, :5] += s
    elif signal == "P":
        P[:, :, :2] += s
    elif signal == "Vt":
        V[:, 3:, :16] += 2.0 * s                               # never at call 0 -> invisible in V0
    m = (np.arange(T)[None, :] < L[:, None])[..., None]
    A, P, V = A * m, P * m, V * m
    in_E = np.ones(N, np.int64)
    in_E[rng.random(N) < 0.08] = 0
    return RD.Data(keys=np.array([f"syn|{i}" for i in range(N)]), A=A.astype(np.float16), P=P, L=L.astype(np.int64),
                   fail=fail, task_id=task, cell_id=cell, fold=fold, in_E=in_E, n_tasks=n_tasks,
                   V=V.astype(np.float16), n_calls=L.copy())


def test_auc(d, sp, scores):
    te = sp.test
    return float(roc_auc_score(d.fail[te], scores[te]))


def t_planted(device, epochs, c=13):
    expect = {"A": {"M1", "M4", "M5", "M6", "M7"}, "P": {"M2", "M4", "M6", "M7"}, "Vt": {"M3", "M5", "M7"}}
    rows, ok = [], True
    for sig, seen in expect.items():
        d = synthetic(signal=sig, seed=1)
        dd = RT.DevData(d, device, True)
        sp = RD.make_split(d, 0)
        y = RD.fit_labels(d, sp)
        allidx = np.arange(d.N)
        for g in RD.GROUPS:
            model, info = RT.fit_lstm(dd, d, sp, y, g, c, 1e-3, 1e-4, 0, max_epochs=epochs, patience=5)
            pc = RT.score_lstm(model, dd, g, allidx, c)
            auc_l = test_auc(d, sp, RT.running_max_at(pc, c))
            pr, _ = RT.fit_lr(d, sp, y, g, c)
            auc_r = test_auc(d, sp, RT.score_lr(pr, d, g, allidx, c))
            want = g in seen
            good = all((a >= 0.80) if want else (a <= 0.70) for a in (auc_l, auc_r))
            ok &= good
            rows.append(dict(signal=sig, group=g, should_find=want, auc_lstm=round(auc_l, 3), auc_lr=round(auc_r, 3),
                             ok=good))
            print(rows[-1], flush=True)
    return ok, rows


def t_no_test(device):
    d = synthetic(signal="A", seed=2)
    sp = RD.make_split(d, 1)
    te = sp.test
    d.A = d.A.astype(np.float32)
    d.A[te] = np.nan
    d.P[te] = np.nan
    V = d.V.astype(np.float32)
    V[te] = np.nan
    d.V = V.astype(np.float16)
    y = RD.fit_labels(d, sp)
    res = {"test_labels_hidden": bool(np.isnan(y[te]).all() and np.isfinite(y[sp.train]).all())}
    dd = RT.DevData(d, device, True)
    model, info = RT.fit_lstm(dd, d, sp, y, "M7", 13, 1e-3, 1e-4, 0, max_epochs=3, patience=2)
    res["lstm_params_and_stats_finite"] = bool(all(torch.isfinite(v).all() for v in model.state_dict().values()))
    res["lstm_val_losses_finite"] = bool(np.isfinite(np.array(info["history"])).all())
    pr, inf2 = RT.fit_lr(d, sp, y, "M7", 13)
    fin = all(np.isfinite(pr.pre[s][0]).all() and np.isfinite(pr.pre[s][2].components_).all() for s in pr.slots)
    res["lr_fit_finite"] = bool(fin and np.isfinite(pr.model.coef_).all())
    # a split whose training part includes a test cell must be refused
    bad = RD.Split(sp.fold, np.concatenate([sp.train, te[:6]]), sp.val, te, sp.train_cells, sp.val_cells,
                   sp.test_cells)
    try:
        RT.fit_lstm(dd, d, bad, y, "M1", 13, 1e-3, 1e-4, 0, max_epochs=1)
        res["bad_split_refused"] = False
    except AssertionError:
        res["bad_split_refused"] = True
    try:
        RT.fit_lr(d, bad, y, "M1", 13)
        res["bad_split_refused_lr"] = False
    except AssertionError:
        res["bad_split_refused_lr"] = True
    # labels that are not hidden must be refused
    try:
        RT.fit_lstm(dd, d, sp, d.fail.astype(float), "M1", 13, 1e-3, 1e-4, 0, max_epochs=1)
        res["visible_test_labels_refused"] = False
    except AssertionError:
        res["visible_test_labels_refused"] = True
    return all(res.values()), res


def t_m6_m7():
    info = RM.assert_m6_m7_identical()
    return True, dict(info, slots_M6=RD.GROUPS["M6"], slots_M7=RD.GROUPS["M7"])


def t_one_call():
    d = synthetic(n_cells=20, seed=3)
    d.L[:] = 1
    ok = True
    out = {}
    for g in RD.GROUPS:
        f = RD.summary_features(d, g, 13, np.arange(5))
        fin = all(np.isfinite(v).all() for v in f.values())
        rng0 = all(np.all(v[:, 2 * (v.shape[1] // 3):] == 0) for v in f.values())
        out[g] = dict(finite=bool(fin), range_zero=bool(rng0))
        ok &= fin and rng0
    return bool(ok), out


def t_shuffle():
    d = synthetic(seed=4)
    sp = RD.make_split(d, 2)
    y0 = RD.fit_labels(d, sp)
    y1 = RD.fit_labels(d, sp, shuffle=True, seed=1)
    fit = np.concatenate([sp.train, sp.val])
    same_rate = all(np.nansum(y0[fit][d.task_id[fit] == t]) == np.nansum(y1[fit][d.task_id[fit] == t])
                    for t in range(d.n_tasks))
    changed = float(np.mean(y0[fit] != y1[fit]))
    import inspect
    params = list(inspect.signature(RD.fit_labels).parameters)
    # paired negative control: the runner calls fit_labels(d, split, shuffle, seed) for every group; the labels can
    # therefore not depend on the group. Same (fold, seed) -> same labels; another seed or fold -> other labels.
    y_other_seed = RD.fit_labels(d, sp, shuffle=True, seed=2)
    y_other_fold = RD.fit_labels(d, RD.make_split(d, 3), shuffle=True, seed=1)
    res = dict(task_base_rate_kept=bool(same_rate), test_hidden=bool(np.isnan(y1[sp.test]).all()),
               fraction_changed=changed, deterministic=bool(np.array_equal(
                   y1, RD.fit_labels(d, sp, shuffle=True, seed=1), equal_nan=True)),
               fit_labels_parameters=params, group_independent=bool("group" not in params),
               other_seed_differs=bool(not np.array_equal(y1, y_other_seed, equal_nan=True)),
               other_fold_differs=bool(not np.array_equal(y1, y_other_fold, equal_nan=True)))
    ok = same_rate and res["test_hidden"] and changed > 0.2 and res["deterministic"] and res["group_independent"] \
        and res["other_seed_differs"] and res["other_fold_differs"]
    return bool(ok), res


def t_swap(device="cpu"):
    d = synthetic(seed=5)
    c = 13
    ok = True
    Lc = np.minimum(d.L, c)
    don, n_none = RD.swap_donors(d, c, 0)
    don2, _ = RD.swap_donors(d, c, 0)
    don3, _ = RD.swap_donors(d, c, 1)
    for i in range(d.N):
        j = don[i]
        if j == i:
            cand = [k for k in range(d.N) if d.cell_id[k] == d.cell_id[i] and k != i and d.in_E[k] and Lc[k] >= Lc[i]]
            ok &= len(cand) == 0
        else:
            ok &= bool(d.cell_id[j] == d.cell_id[i] and d.in_E[j] == 1 and Lc[j] >= Lc[i])
    res = dict(rule_holds=bool(ok), deterministic=bool(np.array_equal(don, don2)),
               repeats_differ=bool(not np.array_equal(don, don3)), n_without_donor=int(n_none))
    # inputs under a swap: Vt call 0 = own, calls 1..c-1 = donor's; every other slot unchanged
    dd = RT.DevData(d, device, True)
    idx = np.flatnonzero(don != np.arange(d.N))[:200]
    ti = torch.as_tensor(idx, device=device)
    tdon = torch.as_tensor(don, device=device)
    x0, sh0, m0 = dd.inputs(RD.GROUPS["M7"], ti, c)
    x1, sh1, m1 = dd.inputs(RD.GROUPS["M7"], ti, c, tdon)
    V = torch.as_tensor(np.asarray(d.V), device=device)
    res["lstm_vt_call0_own"] = bool(torch.equal(x1["Vt"][:, 0], V[ti, 0]))
    res["lstm_vt_calls_1_on_donor"] = bool(torch.equal(x1["Vt"][:, 1:], V[tdon[ti], 1:c]))
    res["lstm_other_slots_unchanged"] = bool(all(torch.equal(x0[k], x1[k]) for k in ("A", "P", "V0"))
                                             and torch.equal(sh0, sh1) and torch.equal(m0, m1))
    res["lstm_vt_changed"] = bool(not torch.equal(x0["Vt"], x1["Vt"]))
    f0 = RD.summary_features(d, "M7", c, idx)
    f1 = RD.summary_features(d, "M7", c, idx, don)
    Vd = np.asarray(d.V[don[idx], :c], np.float32).copy()
    Vd[:, 0] = np.asarray(d.V[idx, 0], np.float32)
    ref = RD.summarize(Vd, np.minimum(d.L[idx], c))
    res["lr_vt_summary_call0_own"] = bool(np.allclose(f1["Vt"], ref))
    res["lr_other_slots_unchanged"] = bool(all(np.array_equal(f0[k], f1[k]) for k in ("A", "P", "V0")))
    # M6 never reads Vt: a swap must change nothing (LSTM scores and LR summaries bit-identical)
    sp = RD.make_split(d, 0)
    y = RD.fit_labels(d, sp)
    m6, _ = RT.fit_lstm(dd, d, sp, y, "M6", c, 1e-3, 1e-4, 0, max_epochs=2, patience=2)
    s0 = RT.score_lstm(m6, dd, "M6", sp.test, c)
    s1 = RT.score_lstm(m6, dd, "M6", sp.test, c, don)
    res["m6_scores_unchanged_by_swap"] = bool(np.array_equal(s0, s1, equal_nan=True))
    g0 = RD.summary_features(d, "M6", c, idx)
    g1 = RD.summary_features(d, "M6", c, idx, don)
    res["m6_lr_summary_unchanged_by_swap"] = bool(all(np.array_equal(g0[k], g1[k]) for k in g0))
    keys = [k for k in res if k not in ("n_without_donor",)]
    return bool(all(res[k] for k in keys)), res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--epochs", type=int, default=20)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--out-json", default=None)
    ap.add_argument("--skip-planted", action="store_true")
    a = ap.parse_args()
    RT.setup_torch(a.threads)
    t0 = time.time()
    results = {}
    tests = [("m6_m7", t_m6_m7), ("one_call", t_one_call), ("shuffle", t_shuffle), ("swap", lambda: t_swap(a.device)),
             ("no_test", lambda: t_no_test(a.device))]
    if not a.skip_planted:
        tests.append(("planted", lambda: t_planted(a.device, a.epochs)))
    for name, fn in tests:
        ok, detail = fn()
        results[name] = dict(ok=bool(ok), detail=detail)
        print(f"{name}: {'PASS' if ok else 'FAIL'}", flush=True)
    results["all_pass"] = all(v["ok"] for k, v in results.items() if isinstance(v, dict))
    results["seconds"] = round(time.time() - t0, 1)
    results["device"] = a.device
    print("ALL PASS" if results["all_pass"] else "SOME TESTS FAILED")
    if a.out_json:
        Path(a.out_json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out_json).write_text(json.dumps(results, indent=1, default=str))
    raise SystemExit(0 if results["all_pass"] else 1)


if __name__ == "__main__":
    main()
