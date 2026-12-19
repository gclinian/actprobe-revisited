"""V4 experiment E1 (EXPLORATORY): unit tests of check C2 and check C1 (i) (specification docs/plan/PLAN_1223_V4.md
section 3.4). CPU only; no test score is computed or read (the training tests score the episodes only to compare two
trainings with each other, never against a label).

Where possible every test also runs on an input for which it must fail ("fails_on_bad_input" must be true).

Tests 1-9 (with 7a, 7b: ten tests) are those of the E1 run. Tests 10-12 were added after the code examination
(docs/experiments/05_audit/v4_e1_code.md, minor 1); they compare the training code with independent implementations
written from the text of the plan: 10 the pair draws (section 3.2; detects fold and seed exchanged in the generator
seed), 11 the Bernoulli labels (section 3.5; detects a failure rate pooled over train and validation), 12 the
same-task re-pairing on real draws (section 3.6; detects dropping the first instead of the last 2b - m draws).
The training code is not changed by these tests.

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_tests.py            # C2
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_tests.py --c1        # C1 (i)
Output: $COMP_WORK/out/final_1223_v4/e1/unit_tests.json (C2) and c1_cpu.json (C1 (i)); exit code 1 if a test fails.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402

from comp import rq3_data as RD, rq3_train as RT, v4_train as V4  # noqa: E402

CFG = dict(lr=1e-3, wd=1e-4, cfg="lr0.001_wd0.0001")


def t_ranknet_equal():
    s = torch.tensor([0.3, -1.2, 5.0], dtype=torch.float64)
    r = float(V4.ranknet(s, s.clone()))
    bad = float(V4.ranknet(s, s + 0.5))
    return dict(expected="R = log 2 per pair when both scores are equal", value=r, log2=math.log(2),
                passed=abs(r - math.log(2)) < 1e-12, bad_input="success score + 0.5", bad_value=bad,
                fails_on_bad_input=abs(bad - math.log(2)) >= 1e-12)


def t_ranknet_direction():
    sf = torch.tensor([0.1, 0.4], dtype=torch.float64)
    ss = torch.tensor([0.2, 0.0], dtype=torch.float64)
    base = float(V4.ranknet(sf, ss))
    up = float(V4.ranknet(sf + 0.3, ss))
    down = float(V4.ranknet(sf - 0.3, ss))
    # gradient sign: d R / d s_f < 0
    x = sf.clone().requires_grad_(True)
    V4.ranknet(x, ss).backward()
    ok = up < base < down and bool((x.grad < 0).all())
    bad = float(V4.ranknet(ss, sf + 0.3))          # wrong argument order must break the direction
    return dict(expected="raising the failure score lowers R, lowering it raises R; dR/ds_f < 0",
                base=base, failure_up=up, failure_down=down, grad=x.grad.tolist(), passed=ok,
                bad_input="arguments swapped", bad_value_after_raise=bad, fails_on_bad_input=not (bad < base))


def t_padding():
    logit = torch.tensor([[0.1, 0.2, 9.0, 9.0], [0.5, -0.2, 0.3, 0.0]])
    mask = torch.tensor([[1.0, 1.0, 0.0, 0.0], [1.0, 1.0, 1.0, 1.0]])
    s = V4.episode_max_logit(logit, mask)
    ok = torch.allclose(s, torch.tensor([0.2, 0.5]))
    bad = logit.max(1).values                       # without the mask the padding would win
    return dict(expected="padded calls (mask 0) never give the maximum", value=s.tolist(), passed=bool(ok),
                bad_input="unmasked max", bad_value=bad.tolist(), fails_on_bad_input=not torch.allclose(bad, s))


def t_pairs_valid(d, splits, ctx_labels):
    """Every drawn pair: same scene, train part of the fold, both in E, both n_calls >= 25, labels one 1 one 0.
    All folds, seeds 0-2, epochs 0-99 (true labels) and perm / bern labels (epochs 0-9)."""
    n, bad = 0, 0
    for f in range(RD.N_FOLDS):
        sp = splits[f]
        for scheme in V4.LABEL_SCHEMES:
            for seed in (0, 1, 2):
                y = ctx_labels(scheme, f, seed)
                pool = V4.build_pool(d, sp, y, "train")
                ns = V4.n_steps_of(len(sp.train))
                for ep in range(100 if scheme == "true" else 10):
                    dr = V4.draw_epoch(pool, f, seed, ep, ns)
                    fr, sr = dr["f"], dr["s"]
                    ok = ((d.cell_id[fr] == d.cell_id[sr]) & (d.cell_id[fr] == dr["cell"]) & np.isin(fr, sp.train)
                          & np.isin(sr, sp.train) & (d.in_E[fr] == 1) & (d.in_E[sr] == 1) & (d.n_calls[fr] >= 25)
                          & (d.n_calls[sr] >= 25) & (y[fr] == 1) & (y[sr] == 0)
                          & ~np.isin(d.cell_id[fr], sp.test_cells))
                    n += len(fr)
                    bad += int((~ok).sum())
                    assert len(fr) in (0, ns * V4.PAIRS_PER_STEP)
    # must-fail: a pool built with the labels flipped gives pairs that violate "failure end has label 1"
    sp = splits[0]
    y = ctx_labels("true", 0, 0)
    pool = V4.build_pool(d, sp, 1 - y, "train")
    dr = V4.draw_epoch(pool, 0, 0, 0, V4.n_steps_of(len(sp.train)))
    bad_flip = int((y[dr["f"]] != 1).sum())
    return dict(expected="0 invalid pairs", n_pairs_checked=n, n_invalid=bad, passed=bad == 0 and n > 0,
                bad_input="pool built from flipped labels", bad_n_invalid=bad_flip, fails_on_bad_input=bad_flip > 0)


def t_chisq(d, splits):
    from scipy.stats import chisquare
    sp = splits[0]
    pool = V4.build_pool(d, sp, RD.fit_labels(d, sp), "train")
    ns = V4.n_steps_of(len(sp.train))
    cnt = np.zeros(len(pool.cells))
    pos = {c: i for i, c in enumerate(pool.cells)}
    for ep in range(100):
        for c in V4.draw_epoch(pool, 0, 0, ep, ns)["cell"]:
            cnt[pos[int(c)]] += 1
    p = float(chisquare(cnt).pvalue)
    # must fail: draws weighted by the number of pairs of the scene instead of uniform over scenes
    w = (pool.n_F * pool.n_S).astype(float)
    rng = np.random.default_rng(0)
    cb = np.bincount(rng.choice(len(w), size=int(cnt.sum()), p=w / w.sum()), minlength=len(w))
    pb = float(chisquare(cb).pvalue)
    return dict(expected="chi-square of draws per scene (fold 0, seed 0, 100 epochs) p >= 0.001", n_scenes=len(cnt),
                n_draws=int(cnt.sum()), min_count=int(cnt.min()), max_count=int(cnt.max()), p=p, passed=p >= 1e-3,
                bad_input="draws proportional to pairs per scene", bad_p=pb, fails_on_bad_input=pb < 1e-3)


def t_schedule_depends_only(d, splits):
    sp = splits[1]
    y = RD.fit_labels(d, sp)
    pool = V4.build_pool(d, sp, y, "train")
    ns = V4.n_steps_of(len(sp.train))
    a = V4.draw_epoch(pool, 1, 2, 7, ns)
    b = V4.draw_epoch(V4.build_pool(d, sp, y.copy(), "train"), 1, 2, 7, ns)
    same = all(np.array_equal(a[k], b[k]) for k in a)
    s_h = V4.PairSchedule(pool, 1, 2, ns, "hybrid").sha1(5)
    s_h2 = V4.PairSchedule(V4.build_pool(d, sp, y.copy(), "train"), 1, 2, ns, "hybrid").sha1(5)
    other = [V4.draw_epoch(pool, 1, 2, 8, ns), V4.draw_epoch(pool, 1, 1, 7, ns), V4.draw_epoch(pool, 2, 2, 7, ns)]
    differ = all(not np.array_equal(a["f"], o["f"]) for o in other)
    return dict(expected="draws are a function of (fold, seed, epoch) and the pool only (no group / configuration "
                         "argument exists); identical on recomputation; another epoch, seed or fold gives other draws",
                recomputed_equal=same, sha_equal=s_h == s_h2, other_inputs_differ=differ,
                passed=same and s_h == s_h2 and differ)


def t_repair(d, splits):
    """Re-pairing: every ST-c pair same task, different scenes; per epoch every episode appears on each end exactly
    as often as before (kept subset); exhaustive over all folds, seeds 0-2, epochs 0-99 (true labels)."""
    n_ep, viol_task, viol_scene, viol_count, n_drop, n_draw = 0, 0, 0, 0, 0, 0
    for f in range(RD.N_FOLDS):
        sp = splits[f]
        pool = V4.build_pool(d, sp, RD.fit_labels(d, sp), "train")
        ns = V4.n_steps_of(len(sp.train))
        for seed in (0, 1, 2):
            for ep in range(100):
                dr = V4.draw_epoch(pool, f, seed, ep, ns)
                s_new, drop = V4.repair(dr["cell"], dr["task"], dr["s"])
                k = ~drop
                viol_task += int((d.task_id[dr["f"][k]] != d.task_id[s_new[k]]).sum())
                viol_scene += int((d.cell_id[dr["f"][k]] == d.cell_id[s_new[k]]).sum())
                a1, b1 = np.unique(dr["s"][k], return_counts=True)
                a2, b2 = np.unique(s_new[k], return_counts=True)
                viol_count += int(not (np.array_equal(a1, a2) and np.array_equal(b1, b2)))
                n_ep += 1
                n_drop += int(drop.sum())
                n_draw += len(drop)
    # must fail: a shift of 1 (instead of b_t) puts pairs in the same scene
    sp = splits[0]
    pool = V4.build_pool(d, sp, RD.fit_labels(d, sp), "train")
    dr = V4.draw_epoch(pool, 0, 0, 0, V4.n_steps_of(len(sp.train)))
    sb = dr["s"].copy()
    for t in np.unique(dr["task"]):
        pos = np.flatnonzero(dr["task"] == t)
        order = pos[np.lexsort((pos, dr["cell"][pos]))]
        sb[order] = dr["s"][order[(np.arange(len(order)) + 1) % len(order)]]
    bad_same = int((d.cell_id[dr["f"]] == d.cell_id[sb]).sum())
    return dict(expected="0 pairs across tasks, 0 pairs in the same scene, success-end counts unchanged",
                n_epochs=n_ep, n_draws=n_draw, n_dropped=n_drop, dropped_share=n_drop / n_draw,
                pairs_other_task=viol_task, pairs_same_scene=viol_scene, epochs_count_changed=viol_count,
                passed=viol_task == 0 and viol_scene == 0 and viol_count == 0,
                bad_input="cyclic shift by 1 instead of b_t", bad_pairs_same_scene=bad_same,
                fails_on_bad_input=bad_same > 0)


def t_repair_synthetic():
    """Hand-checkable case: one task, scenes 5 (x3), 7 (x1); b = 3 > m/2 = 2 -> the last 2b - m = 2 draws of scene 5
    are unpairable; the remaining (5, 7) swap their successes."""
    cell = np.array([5, 7, 5, 5])
    task = np.zeros(4, int)
    s = np.array([50, 70, 51, 52])
    s_new, drop = V4.repair(cell, task, s)
    exp_drop = np.array([False, False, True, True])
    exp_s = np.array([70, 50, 51, 52])
    ok = np.array_equal(drop, exp_drop) and np.array_equal(s_new, exp_s)
    return dict(expected="drop = [F, F, T, T], s_new = [70, 50, 51, 52]", drop=drop.tolist(), s_new=s_new.tolist(),
                passed=bool(ok))


def t_labels(d, splits):
    out, ok = {}, True
    for f in range(RD.N_FOLDS):
        sp = splits[f]
        yt = RD.fit_labels(d, sp)
        for seed in (0, 1, 2):
            yp = V4.fit_labels_v4(d, sp, "perm", seed)
            yb = V4.fit_labels_v4(d, sp, "bern", seed)
            same_counts = all(np.nansum(yp[p][d.task_id[p] == t]) == np.nansum(yt[p][d.task_id[p] == t])
                              for p in (sp.train, sp.val) for t in range(d.n_tasks))
            test_nan = bool(np.isnan(yp[sp.test]).all() and np.isnan(yb[sp.test]).all())
            det = bool(np.array_equal(yp, V4.fit_labels_v4(d, sp, "perm", seed), equal_nan=True)
                       and np.array_equal(yb, V4.fit_labels_v4(d, sp, "bern", seed), equal_nan=True))
            binary = bool(np.isin(yb[np.concatenate([sp.train, sp.val])], [0.0, 1.0]).all())
            changed = int((yp != yt)[np.concatenate([sp.train, sp.val])].sum())
            ok &= same_counts and test_nan and det and binary and changed > 0
            out[f"f{f}s{seed}"] = dict(perm_counts_per_part_task_equal=same_counts, test_nan=test_nan,
                                       deterministic=det, bern_binary=binary, perm_labels_changed=changed)
    # must fail: a permutation over train and validation together (the phase-1 rq3_data.fit_labels(shuffle=True))
    sp = splits[0]
    yt = RD.fit_labels(d, sp)
    found = False
    for seed in range(20):
        y1 = RD.fit_labels(d, sp, shuffle=True, seed=seed)
        found |= not all(np.nansum(y1[p][d.task_id[p] == t]) == np.nansum(yt[p][d.task_id[p] == t])
                         for p in (sp.train, sp.val) for t in range(d.n_tasks))
    return dict(expected="perm keeps the failures per part and task; test NaN; no group argument (same labels for every"
                         " group); deterministic; bern labels in {0, 1}", folds_seeds=out, passed=bool(ok),
                bad_input="phase-1 joint train+validation shuffle (seeds 0-19)", fails_on_bad_input=bool(found))


# ----------------------------------------------------------------------------------------------------------------
# Tests 10-12 (added after the code examination, docs/experiments/05_audit/v4_e1_code.md, minor 1): each compares the
# training code with an INDEPENDENT implementation written from the text of the plan (sections 3.1, 3.2, 3.5, 3.6).
# The spec_* functions below use only the dataset fields, the split and numpy; they call nothing of comp.v4_train.
SPEC_PAIR_SEED, SPEC_BERN_SEED, SPEC_PER_STEP, SPEC_BATCH = 20261222, 20261221, 16, 64


def spec_pool(d, sp, y):
    """Section 3.1: train episodes in E with n_calls >= 25; per scene the failing (y = 1) and successful (y = 0) rows,
    each ascending; scenes with at least one of each, ascending cell_id."""
    rows = np.asarray(sp.train)
    rows = rows[(d.in_E[rows] == 1) & (d.n_calls[rows] >= 25)]
    cells, F, S = [], [], []
    for c in sorted(set(int(x) for x in d.cell_id[rows])):
        r = rows[d.cell_id[rows] == c]
        f = sorted(int(x) for x in r[y[r] == 1])
        s = sorted(int(x) for x in r[y[r] == 0])
        if f and s:
            cells.append(c)
            F.append(f)
            S.append(s)
    return cells, F, S


def spec_draws(d, sp, y, fold, seed, epoch, swap=False):
    """Section 3.2, verbatim: rng = default_rng([20261222, fold, seed, epoch]); a = rng.integers(0, len(cells),
    size=n_steps*16); j = rng.integers(0, n_F[a]*n_S[a]); pair j = (F[j // n_S], S[j % n_S]).
    swap=True is the must-fail variant (fold and seed exchanged in the seed)."""
    cells, F, S = spec_pool(d, sp, y)
    n_steps = -(-len(sp.train) // SPEC_BATCH)
    key = [SPEC_PAIR_SEED, seed, fold, epoch] if swap else [SPEC_PAIR_SEED, fold, seed, epoch]
    rng = np.random.default_rng(key)
    nF = np.array([len(x) for x in F], np.int64)
    nS = np.array([len(x) for x in S], np.int64)
    a = rng.integers(0, len(cells), size=n_steps * SPEC_PER_STEP)
    j = rng.integers(0, nF[a] * nS[a])
    f = np.array([F[ai][ji // nS[ai]] for ai, ji in zip(a, j)], np.int64)
    s = np.array([S[ai][ji % nS[ai]] for ai, ji in zip(a, j)], np.int64)
    return f, s, np.array(cells, np.int64)[a], n_steps


def t_draws_spec(d, splits):
    """Test 10: the draws of V4.draw_epoch equal the verbatim algorithm of section 3.2 pair by pair. Cases with
    fold != seed, so that exchanging fold and seed in the generator seed is detected (mutation M4 of the examination);
    must fail: the independent draws with fold and seed exchanged."""
    cases = [(0, 0, 0), (1, 2, 0), (1, 2, 7), (3, 0, 0), (2, 1, 5), (4, 2, 99)]
    out, ok, bad_differs = {}, True, True
    for f, seed, ep in cases:
        sp = splits[f]
        y = RD.fit_labels(d, sp)
        fs, ss, cs, ns = spec_draws(d, sp, y, f, seed, ep)
        dr = V4.draw_epoch(V4.build_pool(d, sp, y, "train"), f, seed, ep, V4.n_steps_of(len(sp.train)))
        eq = bool(np.array_equal(dr["f"], fs) and np.array_equal(dr["s"], ss) and np.array_equal(dr["cell"], cs))
        ok &= eq and ns == 30 and len(fs) == 480
        out[f"f{f}s{seed}e{ep}"] = dict(n_draws=len(fs), n_steps=ns, equal=eq)
        if f != seed:
            fb, sb, _, _ = spec_draws(d, sp, y, f, seed, ep, swap=True)
            bad_differs &= not (np.array_equal(dr["f"], fb) and np.array_equal(dr["s"], sb))
    return dict(expected="draw_epoch = the verbatim draws of section 3.2 (seed [20261222, fold, seed, epoch], "
                         "j -> (F[j // n_S], S[j % n_S])), 480 draws, pair by pair", cases=out, passed=bool(ok),
                bad_input="independent draws with fold and seed exchanged in the generator seed (cases fold != seed)",
                fails_on_bad_input=bool(bad_differs))


def spec_bern(d, sp, seed, pooled=False):
    """Section 3.5, Bernoulli labels: rng = default_rng([20261221, fold, seed]); fit = train and validation rows,
    ascending; p[part, t] = true failure rate of task t in that part (train and validation separately; section 8
    point 10); y[fit] = rng.random(len(fit)) < p[part(fit), task(fit)]; test NaN.
    pooled=True is the must-fail variant (one rate per task over train and validation together)."""
    y_true = RD.fit_labels(d, sp)
    y = y_true.copy()
    train, val = np.sort(np.asarray(sp.train)), np.sort(np.asarray(sp.val))
    fit = np.sort(np.concatenate([train, val]))
    in_train = np.isin(fit, train)
    p = np.empty(len(fit))
    for t in range(d.n_tasks):
        for part_mask, rows in ((in_train, train), (~in_train, val)):
            src = np.concatenate([train, val]) if pooled else rows
            src_t = src[d.task_id[src] == t]
            sel = part_mask & (d.task_id[fit] == t)
            if sel.any():
                p[sel] = y_true[src_t].sum() / len(src_t)
    rng = np.random.default_rng([SPEC_BERN_SEED, sp.fold, seed])
    y[fit] = (rng.random(len(fit)) < p).astype(np.float64)
    return y


def t_bern_spec(d, splits):
    """Test 11: V4.fit_labels_v4(..., 'bern', seed) equals the independent implementation of section 3.5 for every
    fold and seed 0-2, element by element (test rows NaN in both). Must fail: the rate pooled over train and
    validation (mutation M8 of the examination) gives other labels."""
    out, ok, bad_differs = {}, True, True
    for f in range(RD.N_FOLDS):
        sp = splits[f]
        for seed in (0, 1, 2):
            yv = V4.fit_labels_v4(d, sp, "bern", seed)
            ys = spec_bern(d, sp, seed)
            eq = bool(np.array_equal(yv, ys, equal_nan=True))
            ok &= eq
            n_bad = int((~np.isclose(yv, spec_bern(d, sp, seed, pooled=True), equal_nan=True)).sum())
            bad_differs &= n_bad > 0
            out[f"f{f}s{seed}"] = dict(equal=eq, n_diff_if_pooled=n_bad)
    return dict(expected="Bernoulli labels = independent implementation of section 3.5 (rate per part and task)",
                folds_seeds=out, passed=bool(ok), bad_input="rate pooled over train and validation",
                fails_on_bad_input=bool(bad_differs))


def spec_repair(cell, task, s, drop_first=False):
    """Section 3.6, written from the text: per task, sort the draws by (cell_id, position in the list); b = count of
    the most frequent scene (ties: smallest cell_id). b <= m / 2: shift the successes cyclically by b along the
    sorted order. b > m / 2: the LAST 2b - m draws of that scene in the sorted order are 'unpairable'; the others keep
    their order and are shifted by m - b. drop_first=True is the must-fail variant (the first 2b - m are dropped)."""
    s_new = list(int(x) for x in s)
    drop = [False] * len(s)
    for t in sorted(set(int(x) for x in task)):
        order = sorted((int(cell[i]), i) for i in range(len(s)) if int(task[i]) == t)
        m = len(order)
        counts = {}
        for c, _ in order:
            counts[c] = counts.get(c, 0) + 1
        b = max(counts.values())
        top = min(c for c, n in counts.items() if n == b)
        if 2 * b <= m:
            kept, shift = [i for _, i in order], b
        else:
            top_pos = [i for c, i in order if c == top]
            dropped = set(top_pos[:2 * b - m] if drop_first else top_pos[len(top_pos) - (2 * b - m):])
            for i in dropped:
                drop[i] = True
            kept, shift = [i for _, i in order if i not in dropped], m - b
        for k, i in enumerate(kept):
            s_new[i] = int(s[kept[(k + shift) % len(kept)]])
    return np.array(s_new, np.int64), np.array(drop, bool)


def t_repair_spec(d, splits):
    """Test 12: V4.repair equals the independent implementation of section 3.6 on the real draws (true labels, every
    fold, seeds 0-2, epochs 0-19): the same 'unpairable' set and the same re-paired successes. The real draws contain
    tasks with b > m / 2 (one scene only, and the case m = 17, b = 10), so dropping the first instead of the last
    2b - m draws (mutation M6 of the examination) is detected on real data. Must fail: the drop-first variant."""
    n_ep, n_eq, n_drop, n_cases_drop, bad_differs = 0, 0, 0, 0, False
    for f in range(RD.N_FOLDS):
        sp = splits[f]
        y = RD.fit_labels(d, sp)
        pool = V4.build_pool(d, sp, y, "train")
        ns = V4.n_steps_of(len(sp.train))
        for seed in (0, 1, 2):
            for ep in range(20):
                dr = V4.draw_epoch(pool, f, seed, ep, ns)
                sv, dv = V4.repair(dr["cell"], dr["task"], dr["s"])
                ss, ds = spec_repair(dr["cell"], dr["task"], dr["s"])
                n_ep += 1
                n_eq += int(np.array_equal(sv, ss) and np.array_equal(dv, ds))
                n_drop += int(ds.sum())
                sb, db = spec_repair(dr["cell"], dr["task"], dr["s"], drop_first=True)
                # a drop-first rule differs from the spec only where a dropped scene has more draws than are dropped
                differs = not (np.array_equal(sv, sb) and np.array_equal(dv, db))
                n_cases_drop += int(differs)
                bad_differs |= differs
    return dict(expected="repair = independent implementation of section 3.6 (drop the LAST 2b - m draws of the "
                         "largest scene; shift b or m - b), every epoch checked", n_epochs=n_ep, n_epochs_equal=n_eq,
                n_dropped=n_drop, passed=n_eq == n_ep and n_drop > 0,
                bad_input="drop the FIRST 2b - m draws instead of the last", n_epochs_where_drop_first_differs=n_cases_drop,
                fails_on_bad_input=bool(bad_differs))


def train_pair(d, dd, group, arms, max_epochs=3, force_no_drop=False, use_orig=None):
    """Train fold 0 / seed 0 / CFG on CPU for each requested arm; returns {arm: (info, percall)}."""
    sp = RD.make_split(d, 0)
    y = RD.fit_labels(d, sp)
    tp = V4.build_pool(d, sp, y, "train")
    vp = V4.build_pool(d, sp, y, "val")
    ns = V4.n_steps_of(len(sp.train))
    out = {}
    for arm in arms:
        if arm == "orig":
            m, info = RT.fit_lstm(dd, d, sp, y, group, V4.C_V4, CFG["lr"], CFG["wd"], 0, max_epochs=max_epochs)
        elif arm == "bce0":
            m, info = V4.fit_v4(dd, d, sp, y, group, V4.C_V4, CFG["lr"], CFG["wd"], 0, lam=0.0, val_pool=vp,
                                max_epochs=max_epochs)
        else:
            sch = V4.PairSchedule(tp, 0, 0, ns, arm.replace("_nodrop", ""), force_no_drop=arm.endswith("_nodrop"))
            m, info = V4.fit_v4(dd, d, sp, y, group, V4.C_V4, CFG["lr"], CFG["wd"], 0, lam=V4.LAMBDA, schedule=sch,
                                val_pool=vp, max_epochs=max_epochs)
        out[arm] = (info, RT.score_lstm(m, dd, group, np.arange(d.N), V4.C_V4))
    return out


def t_ssc_nodrop(d, dd):
    r = train_pair(d, dd, "M4", ["hybrid", "ssc_nodrop", "ssc"])
    (ih, ph), (iz, pz), (is_, ps) = r["hybrid"], r["ssc_nodrop"], r["ssc"]
    same = ih["history"] == iz["history"] and np.array_equal(ph, pz, equal_nan=True)
    diff = not (ih["history"] == is_["history"] and np.array_equal(ph, ps, equal_nan=True))
    return dict(expected="SS-c with the 'unpairable' marks forced empty = Hybrid bit for bit (fold 0, seed 0, M4, CPU,"
                         " 3 epochs, " + CFG["cfg"] + ")", history_hybrid=ih["history"], history_ssc_nodrop=iz["history"],
                percall_bitwise=bool(np.array_equal(ph, pz, equal_nan=True)), passed=bool(same),
                bad_input="SS-c with the real marks", ssc_dropped=is_["n_dropped_run"], history_ssc=is_["history"],
                fails_on_bad_input=bool(diff))


# ----------------------------------------------------------------------------------------------------------------
def run_c2(out: Path):
    t0 = time.time()
    RT.setup_torch(1)
    d = RD.load_dataset()
    splits = {f: RD.make_split(d, f) for f in range(RD.N_FOLDS)}
    cache = {}

    def lab(scheme, f, seed):
        k = (scheme, f, seed)
        if k not in cache:
            cache[k] = V4.fit_labels_v4(d, splits[f], scheme, seed)
        return cache[k]

    tests = {}
    tests["1_ranknet_equal_log2"] = t_ranknet_equal()
    tests["2_ranknet_direction"] = t_ranknet_direction()
    tests["3_padding_never_max"] = t_padding()
    tests["4_pairs_valid"] = t_pairs_valid(d, splits, lab)
    tests["5_chisq_scenes"] = t_chisq(d, splits)
    tests["6_schedule_depends_only_on_fold_seed_epoch"] = t_schedule_depends_only(d, splits)
    tests["7a_repair_synthetic"] = t_repair_synthetic()
    tests["7b_repair_real"] = t_repair(d, splits)
    dd = RT.DevData(d, "cpu", False)
    tests["8_ssc_nodrop_equals_hybrid"] = t_ssc_nodrop(d, dd)
    tests["9_labels"] = t_labels(d, splits)
    tests["10_draws_match_spec_3_2"] = t_draws_spec(d, splits)
    tests["11_bern_labels_match_spec_3_5"] = t_bern_spec(d, splits)
    tests["12_repair_matches_spec_3_6_real"] = t_repair_spec(d, splits)
    res = dict(all_passed=all(t["passed"] and t.get("fails_on_bad_input", True) for t in tests.values()),
               seconds=round(time.time() - t0, 1), device="cpu", torch=torch.__version__, tests=tests)
    out.mkdir(parents=True, exist_ok=True)
    (out / "unit_tests.json").write_text(json.dumps(res, indent=1, default=str))
    for k, t in tests.items():
        print(k, t["passed"], t.get("fails_on_bad_input", "-"))
    print("ALL PASSED" if res["all_passed"] else "FAILED", res["seconds"], "s")
    return res["all_passed"]


def run_c1(out: Path):
    """C1 (i): CPU, setup_torch(1): lambda = 0 of the new code vs rq3_train.fit_lstm, one configuration, max_epochs 3,
    fold 0, seed 0, M4 and M7: every epoch's train and validation loss and every per-call score bit for bit; and the
    Hybrid initial weights = lambda = 0 initial weights."""
    t0 = time.time()
    RT.setup_torch(1)
    d = RD.load_dataset(vis=RD.vis_path("dinov3_vitb16"), mmap_vis=False)
    dd = RT.DevData(d, "cpu", True)
    res, ok = dict(config=CFG["cfg"], max_epochs=3, fold=0, seed=0, device="cpu", torch=torch.__version__,
                   groups={}), True
    for g in ("M4", "M7"):
        r = train_pair(d, dd, g, ["orig", "bce0", "hybrid"])
        (io, po), (i0, p0), (ih, _) = r["orig"], r["bce0"], r["hybrid"]
        same_hist = io["history"] == i0["history"]
        same_pc = bool(np.array_equal(po, p0, equal_nan=True))
        same_init = i0["init_sha1"] == ih["init_sha1"]
        res["groups"][g] = dict(history_orig=io["history"], history_new=i0["history"], history_bitwise=same_hist,
                                percall_bitwise=same_pc, max_abs_percall=float(np.nanmax(np.abs(po - p0))),
                                init_sha1_bce0=i0["init_sha1"], init_sha1_hybrid=ih["init_sha1"],
                                init_equal=same_init, val_loss_orig=io["val_loss"], val_loss_new=i0["val_loss"],
                                hybrid_history=ih["history"])
        ok &= same_hist and same_pc and same_init
    res["passed"] = bool(ok)
    res["seconds"] = round(time.time() - t0, 1)
    out.mkdir(parents=True, exist_ok=True)
    (out / "c1_cpu.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({g: {k: v for k, v in x.items() if "history" not in k} for g, x in res["groups"].items()},
                     indent=1))
    print("C1 (i)", "PASSED" if ok else "FAILED", res["seconds"], "s")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--c1", action="store_true", help="run C1 (i) instead of the C2 unit tests")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if os.environ.get("CUDA_VISIBLE_DEVICES", None) != "":
        sys.exit('run with CUDA_VISIBLE_DEVICES="" (CPU only)')
    out = Path(a.out) if a.out else RD.work_dir() / "out" / "final_1223_v4" / "e1"
    ok = run_c1(out) if a.c1 else run_c2(out)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
