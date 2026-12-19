"""V4, experiment E2 (EXPLORATORY, POST HOC, DESCRIBED ONLY): does the stored leak-check result agree with the
episode-length explanation? Specification: docs/experiments/11_final_v4/exp2.md section 10 (written and committed
before this script was run). No model is trained or loaded; CPU only; reads stored score files only.

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_lengthcheck.py

Inputs : $COMP_WORK/out/final_1223_v4/e2/perm/perm_test_f0_s0.csv.gz (permuted-label ReAP, fold 0, seed 0),
         $COMP_WORK/out/final_1223_v4/e2/scores/test_f0_s0.csv.gz (true-label ReAP, fold 0, seed 0),
         comp.rq3_data dataset (n_calls, fail), comp.pairs.build_pairs(25), comp.v4_train.fit_labels_v4.
Checks : sha256 of the two score files = audit/results/final_1223_v4/e2/manifest.json; recomputed pair values =
         perm/by_pair_f0.csv.gz; permuted labels = perm/labels_f0_s0.json (per-task counts).
Output : $COMP_WORK/out/final_1223_v4/e2/perm/length_check.json (or --out).

Statistics (exp2.md section 10.3):
  P1  Spearman rho (Pearson of average ranks) between true n_calls and the episode score over the distinct success
      ends of the 170 fold-0 pairs; per resample each episode repeated (its scene weight) times. Holds: hi < 0.
  P2  m = median n_calls of those success ends; short = pairs with success n_calls <= m, long = > m;
      D = AUROC_long - AUROC_short on the same resamples. P2a holds: lo(D) > 0. P2b: pairs with success n_calls
      >= 45; holds: its interval contains 0.5 (fewer than 10 pairs: not assessable).
  P3  fold-0 train part, permuted labels, labelled failures split by true outcome: mean (per episode, then over
      episodes) of the stage-1 target clip(k / max(n - 1, 1), 0, 1), k = 0..min(n, 25) - 1; secondary: the stage-2
      target at min(k + 1, n - 1) over predictor training samples (call 24 left out when n > 25). Holds: mean of true
      successes > mean of true failures.
  intervals  comp.pairs.boot_weights(2000, 20261223)['init'] (scenes within task), 95 % percentile.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import pairs as CP, rq3_data as RD, v4_train as V4  # noqa: E402

C25 = 25
TOL = 1e-6
BOOT_SEED = 20261223
N_BOOT = 2000
NEAR50 = 45
MIN_NEAR = 10


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def rankavg(x: np.ndarray) -> np.ndarray:
    """Average ranks (1-based) with ties sharing the mean rank."""
    x = np.asarray(x, float)
    order = np.argsort(x, kind="mergesort")
    xs = x[order]
    r = np.empty(len(x))
    i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[j + 1] == xs[i]:
            j += 1
        r[order[i:j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return r


def spearman(x: np.ndarray, y: np.ndarray) -> float:
    if len(x) < 3:
        return float("nan")
    rx, ry = rankavg(x), rankavg(y)
    if rx.std() == 0 or ry.std() == 0:
        return float("nan")
    return float(np.corrcoef(rx, ry)[0, 1])


def ci(bt) -> dict:
    bt = np.asarray(bt, float)
    lo, hi = CP.percentile_ci(bt, 0.95)
    return dict(lo95=lo, hi95=hi, n_resamples_finite=int(np.isfinite(bt).sum()))


def wmean_boot(v: np.ndarray, gi: np.ndarray, W: np.ndarray) -> np.ndarray:
    """Pair-weighted mean per resample (same ratio estimator as comp.pairs.bootstrap_distribution)."""
    G = W.shape[1]
    N_ = np.bincount(gi, minlength=G).astype(float)
    S_ = np.bincount(gi, weights=v, minlength=G)
    den = W @ N_
    return np.where(den > 0, (W @ S_) / np.maximum(den, 1e-12), np.nan)


def p1(score: np.ndarray, n: np.ndarray, gi: np.ndarray, W: np.ndarray) -> dict:
    rho = spearman(n, score)
    bt = np.full(W.shape[0], np.nan)
    for b in range(W.shape[0]):
        w = W[b, gi].astype(np.int64)
        if w.sum() >= 3:
            bt[b] = spearman(np.repeat(n, w), np.repeat(score, w))
    out = dict(rho=rho, **ci(bt))
    out["holds"] = bool(out["hi95"] < 0)
    out["direction"] = "below 0" if out["hi95"] < 0 else ("above 0" if out["lo95"] > 0 else
                                                           "cannot be distinguished from 0")
    return out


def group(v: np.ndarray, gi: np.ndarray, m: np.ndarray, W: np.ndarray) -> tuple[dict, np.ndarray]:
    if m.sum() == 0:
        return dict(n_pairs=0, n_scenes=0, auroc=float("nan")), np.full(W.shape[0], np.nan)
    bt = wmean_boot(v[m], gi[m], W)
    return dict(n_pairs=int(m.sum()), n_scenes=int(len(set(gi[m].tolist()))), auroc=float(v[m].mean()),
                **ci(bt)), bt


def p2(v: np.ndarray, Ls: np.ndarray, gi: np.ndarray, med: float, W: np.ndarray) -> dict:
    short, long_, near = Ls <= med, Ls > med, Ls >= NEAR50
    gs, bs = group(v, gi, short, W)
    gl, bl = group(v, gi, long_, W)
    gn, _ = group(v, gi, near, W)
    out = dict(split_median_n_calls=float(med), short=gs, long=gl, near50=dict(rule=f"success n_calls >= {NEAR50}", **gn))
    if gl["n_pairs"] == 0 or gs["n_pairs"] == 0:
        out["D_long_minus_short"] = dict(value=float("nan"))
        out["P2a"] = "not assessable"
    else:
        out["D_long_minus_short"] = dict(value=gl["auroc"] - gs["auroc"], **ci(bl - bs))
        out["P2a"] = "holds" if out["D_long_minus_short"]["lo95"] > 0 else "does not hold"
    if gn["n_pairs"] < MIN_NEAR:
        out["P2b"] = "not assessable"
    else:
        out["P2b"] = "holds" if gn["lo95"] <= 0.5 <= gn["hi95"] else "does not hold"
    return out


def target_stats(rows: np.ndarray, n_calls: np.ndarray, L: np.ndarray) -> dict:
    """Mean official target of episodes labelled failure (permuted label = failure)."""
    det_ep, pred_ep, n_det, n_pred = [], [], 0, 0
    for r in rows:
        n, l = int(n_calls[r]), int(L[r])
        den = max(n - 1, 1)
        det = [float(np.clip(k / den, 0, 1)) for k in range(l)]
        pred = [float(np.clip(min(k + 1, n - 1) / den, 0, 1)) for k in range(l)
                if not (k + 1 >= l and k != n - 1)]
        det_ep.append(np.mean(det))
        n_det += len(det)
        if pred:
            pred_ep.append(np.mean(pred))
            n_pred += len(pred)
    return dict(episodes=int(len(rows)), calls_stage1=int(n_det), samples_stage2=int(n_pred),
                n_calls_min=int(n_calls[rows].min()), n_calls_median=float(np.median(n_calls[rows])),
                n_calls_max=int(n_calls[rows].max()),
                mean_target_stage1=float(np.mean(det_ep)), mean_target_stage2=float(np.mean(pred_ep)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    t0 = time.time()
    w = RD.work_dir()
    e2out = w / "out" / "final_1223_v4" / "e2"
    out = Path(a.out) if a.out else e2out / "perm" / "length_check.json"
    repo = Path(os.environ["COMP_REPO"])
    res = repo / "audit" / "results" / "final_1223_v4" / "e2"
    man = json.loads((res / "manifest.json").read_text())

    files = {"perm": e2out / "perm" / "perm_test_f0_s0.csv.gz", "true": e2out / "scores" / "test_f0_s0.csv.gz"}
    checks = {}
    for k, p in files.items():
        key = "out/final_1223_v4/e2/" + str(p.relative_to(e2out))
        checks[f"sha256_{k}"] = sha256(p) == man["inputs"][key]["sha256"]
        assert checks[f"sha256_{k}"], key

    d = RD.load_dataset()
    N = d.N
    S = {}
    for k, p in files.items():
        df = pd.read_csv(p, float_precision="round_trip")
        assert np.all(d.fold[df.row] == 0)
        assert np.array_equal(d.n_calls[df.row], df.n_calls.to_numpy())
        x = np.full(N, np.nan)
        x[df.row.to_numpy()] = df.score_c25.to_numpy()
        S[k] = x

    P = CP.build_pairs(C25)
    kix = d.key_index()
    f_rows = np.array([kix[k] for k in P.f_key])
    s_rows = np.array([kix[k] for k in P.s_key])
    m0 = d.fold[f_rows] == 0
    P0 = P.subset(m0)
    fr, sr, gi = f_rows[m0], s_rows[m0], P0.gi
    assert np.all(d.fold[sr] == 0) and np.all(d.fail[fr] == 1) and np.all(d.fail[sr] == 0)
    checks["pairs_fold0"] = dict(n_pairs=len(P0), n_scenes=P0.n_cells, n_tasks=P0.n_tasks)
    assert (len(P0), P0.n_cells, P0.n_tasks) == (170, 30, 7)
    V = {k: CP.compare_scores(x[fr], x[sr], TOL) for k, x in S.items()}
    bp = pd.read_csv(res / "perm" / "by_pair_f0.csv.gz")
    assert np.array_equal(bp.f_row.to_numpy(), fr) and np.array_equal(bp.s_row.to_numpy(), sr)
    checks["pair_values_equal_by_pair_f0"] = bool(np.array_equal(bp["ReAP_perm.s0"].to_numpy(), V["perm"])
                                                  and np.array_equal(bp["ReAP.s0"].to_numpy(), V["true"]))
    assert checks["pair_values_equal_by_pair_f0"]
    checks["auroc_reproduced"] = dict(perm=float(V["perm"].mean()), true=float(V["true"].mean()))

    W = CP.boot_weights(N_BOOT, BOOT_SEED)["init"]

    # distinct success ends
    su, first = np.unique(sr, return_index=True)
    su_gi = gi[first]
    n_su = d.n_calls[su].astype(float)
    Ls = d.n_calls[sr].astype(float)
    med = float(np.median(n_su))
    success_ends = dict(episodes=int(len(su)), scenes=int(len(set(su_gi.tolist()))), n_calls_min=int(n_su.min()),
                        n_calls_median=med, n_calls_max=int(n_su.max()),
                        n_calls_counts={str(int(v)): int((n_su == v).sum()) for v in np.unique(n_su)})

    models = {}
    for k in ("perm", "true"):
        models[k] = dict(P1=p1(S[k][su], n_su, su_gi, W), P2=p2(V[k], Ls, gi, med, W))

    # P3: train part of fold 0 under the permuted labels of the leak check
    sp = RD.make_split(d, 0)
    y = V4.fit_labels_v4(d, sp, "perm", 0)
    lab = json.loads((res / "perm" / "labels_f0_s0.json").read_text())
    tr = np.sort(sp.train)
    for t in lab["train"]:
        idx = tr[d.task_id[tr] == t["task"]]
        assert len(idx) == t["episodes"] and int(np.nansum(y[idx])) == t["failures_perm"]
        assert int(d.fail[idx].sum()) == t["failures_true"] and int((y[idx] != d.fail[idx]).sum()) == t["changed"]
    checks["perm_labels_match_labels_json"] = True
    lf = tr[y[tr] == 1]
    p3 = dict(train_episodes=int(len(tr)), labelled_failure=int(len(lf)),
              true_success=target_stats(lf[d.fail[lf] == 0], d.n_calls, d.L),
              true_failure=target_stats(lf[d.fail[lf] == 1], d.n_calls, d.L))
    p3["holds"] = bool(p3["true_success"]["mean_target_stage1"] > p3["true_failure"]["mean_target_stage1"])

    summary = {
        "P1_perm": "holds" if models["perm"]["P1"]["holds"] else "does not hold",
        "P2a_perm": models["perm"]["P2"]["P2a"],
        "P2b_perm": models["perm"]["P2"]["P2b"],
        "P3": "holds" if p3["holds"] else "does not hold",
    }
    rep = dict(
        item="V4 E2 leak check: episode-length description (post hoc, described only, no retraining)",
        spec="docs/experiments/11_final_v4/exp2.md section 10 (written before this computation)",
        status="post hoc, not pre-specified in PLAN_1223_V4; described only; changes no reading",
        scale="AUROC and pair values on the 0-1 scale; rho is a Spearman correlation",
        bootstrap=dict(scheme="init (scenes resampled within task)", n_boot=N_BOOT, seed=BOOT_SEED, level=0.95,
                       weights="comp.pairs.boot_weights(2000, 20261223)['init']"),
        target=("official reap.data.preprocessing.progress_label: 0 if labelled success, else clip(k / max(n_calls - 1, "
                "1), 0, 1) with the TRUE n_calls (policy calls); stage 1 at call k, stage 2 at call min(k + 1, "
                "n_calls - 1); class-balanced BCE by the (permuted) label"),
        checks=checks, success_ends=success_ends, models=models, P3=p3, summary=summary,
        seconds=round(time.time() - t0, 1))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rep, indent=1, ensure_ascii=True) + "\n")
    print(json.dumps(summary, indent=1))
    print("wrote", out)


if __name__ == "__main__":
    main()
