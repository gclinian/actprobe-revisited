"""V4 experiment E1 (EXPLORATORY) evaluation: selection, out-of-fold scores, pair values on the 815 test pairs, the
estimands of sections 3.3, 3.5 and 3.6, check C5 and the result files of section 5 (docs/plan/PLAN_1223_V4.md).
Run ONCE, after all E1 training has finished (rule: test scores are not looked at during training).

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_eval.py --bce-source <stored|retrain>

--bce-source is the decision of section 2 recorded in section 8 of the specification before this program is run
(stored = the phase-1 OOF scores comp.v3.oof(group, 25); retrain = the same-device lambda = 0 retrain, arm bce0).

Selection: for every (arm, label scheme, group, fold, training seed) the grid configuration with the lowest validation
BCE, ties by configuration name (= rq3_train.select_config). OOF score: running max of the per-call sigmoid over calls
0..24 from the model whose test fold holds the episode's scene. Pair value: 1 if failure score > success score + 1e-6,
0.5 if |difference| <= 1e-6, else 0; mean over the 3 seeds per pair, then over the 815 pairs. Intervals: 2,000
resamples of scenes within task (comp.pairs.boot_weights, seed 20261118, scheme 'init'), 95 % percentile; every
difference (and difference of differences) is computed per pair and per resample on the same pairs.

Outputs in $COMP_WORK/out/final_1223_v4/e1/: fits.csv, histories.json.gz, oof_scores.csv.gz, selected.csv,
by_pair.csv.gz, estimates.csv, readings.json, checks.md, table_e1.csv, manifest.json (pair_pool.csv, c3.json,
unit_tests.json, c1_cpu.json and c1_gpu.json come from v4_run.py and v4_tests.py and are read here).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import gzip  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import pairs as CP, rq3_data as RD, rq3_train as RT, v4_train as V4  # noqa: E402

C = V4.C_V4
TOL = 1e-6
SEEDS = (0, 1, 2)
DELTA = 0.03
STATUS = "exploratory (V4 E1), fixed in docs/plan/PLAN_1223_V4.md before any V4 number"
INTERVAL = ("95% percentile bootstrap, scenes resampled within task, 2,000 resamples (seed 20261118, [init]); "
            "differences per pair and per resample on the same pairs")
POP = "within-scene pairs (comp.pairs.build_pairs(25)): E, one failure and one success, success still running at call 25"
SCORING = "running max of the per-call sigmoid over calls 0..24"
FOLD_USE = "test-fold (OOF) scores; config chosen by lowest validation BCE per fold and seed; mean of 3 training seeds"
INPUTS = {"M4": "A + P", "M6": "A + P + V0 (second image slot repeats V0)", "M7": "A + P + V0 + Vt"}
OFFICIAL = {"M4": "A-25-wi-M4", "M6": "A-25-wi-M6", "M7": "A-25-wi-M7", "M7-M4": "A-25-wi-M7mM4",
            "M7-M6": "A-25-wi-M7mM6", "M6-M4": "A-25-wi-M6mM4"}
ARM_NAME = {"stored": "BCE (stored phase-1 OOF scores)", "bce0": "lambda = 0 (BCE only, same code and GPU model)",
            "hybrid": "Hybrid = BCE + 0.5 R (same-scene pairs)",
            "ssc": "SS-c = BCE + 0.5 R, same-scene pairs, re-pairable subset",
            "stc": "ST-c = BCE + 0.5 R, same-task different-scene pairs, re-pairable subset"}
LAB_NAME = {"true": "true labels", "perm": "within-task permuted labels (train and validation separately)",
            "bern": "Bernoulli labels (per part and task failure rate)"}
# deviations from the specification and executor's readings (also listed in exp1_ranking.md); written before any
# test number of E1 existed
DEVIATIONS = [
    "pair_pool.csv: the dropped share of the re-pairing (section 3.6) is counted over the full pair schedules of "
    "training seeds 0, 1, 2 and epochs 0-99 (true labels; the schedule does not depend on the group, configuration "
    "or early stopping); fits.csv also has the draws dropped in the epochs each SS-c / ST-c fit actually ran.",
    "fits.csv 'val_rank_loss' is the validation ranking loss at the selected (best-BCE) epoch; the per-epoch values "
    "are in histories.json.gz.",
    "fits.csv 'sched_sha1' is the sha1 of the (f, s, keep) arrays of epochs 0-99 of the arm's schedule (all epochs the "
    "fit could use), so that it is the same for every group and configuration of one (arm, labels, fold, seed).",
    "C1 (ii) compares the test scores (running max over calls 0..24 on the 600 test episodes of fold 0) as the "
    "specification says; c1_gpu.json also lists the largest per-call difference over all 3,000 episodes.",
    "When a step has no kept pair (SS-c / ST-c) or the pool is empty, no pair forward is run (R = 0), so no dropout "
    "random numbers are drawn for it.",
]


def strs(s):
    return [x for x in str(s).split(",") if x]


def git_head(root: Path) -> str:
    try:
        return subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:          # noqa: BLE001
        return "unknown"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


# ----------------------------------------------------------------------------------------------------------------
def load_fits(md: Path) -> tuple:
    metas, pcs, parts = {}, {}, {}
    for p in sorted(md.glob("*.npz")):
        with np.load(p, allow_pickle=False) as z:
            m = json.loads(str(z["meta"]))
            pcs[m["id"]] = z["percall"]
            parts[m["fold"]] = z["part"]
            ks = str(z["keys_sha"])
        m["keys_sha"] = ks
        metas[m["id"]] = m
    return metas, pcs, parts


def select(metas: dict) -> pd.DataFrame:
    by = {}
    for m in metas.values():
        by.setdefault((m["arm"], m["labels"], m["group"], m["fold"], m["seed"]), {})[m["cfg"]] = m
    rows = []
    cfgs = RT.probe_configs("lstm")
    for k, v in sorted(by.items()):
        if set(v) != set(cfgs):
            raise SystemExit(f"incomplete grid for {k}: {sorted(v)}")
        best = min(cfgs, key=lambda c: (v[c]["val_loss"], c))
        rows.append(dict(arm=k[0], labels=k[1], group=k[2], fold=k[3], seed=k[4], cfg=best, id=v[best]["id"],
                         val_bce=v[best]["val_loss"], val_rank_loss=v[best]["val_rank_loss"],
                         best_epoch=v[best]["best_epoch"], epochs_run=v[best]["epochs_run"]))
    return pd.DataFrame(rows)


def oof_scores(sel: pd.DataFrame, pcs: dict, parts: dict, N: int) -> dict:
    """{(arm, labels, group): (3, N) float64} for every complete combination (5 folds x 3 seeds)."""
    out = {}
    for (arm, lab, g), df in sel.groupby(["arm", "labels", "group"]):
        if len(df) != RD.N_FOLDS * len(SEEDS):
            # e.g. the C1 (ii) lambda = 0 fits of fold 0 / seed 0 only: no OOF score; an estimand that needs the
            # combination fails with a KeyError below
            print(f"skipped (incomplete, no OOF score): {arm} {lab} {g}: {len(df)} selected models of 15")
            continue
        sc = np.full((len(SEEDS), N), np.nan)
        for r in df.itertuples():
            te = np.flatnonzero(parts[r.fold] == RD.PART_TEST)
            assert np.isnan(sc[SEEDS.index(r.seed), te]).all()
            sc[SEEDS.index(r.seed), te] = RT.running_max_at(pcs[r.id][te], C)
        assert np.isfinite(sc).all(), f"{arm} {lab} {g}: an episode has no OOF score"
        out[(arm, lab, g)] = sc
    return out


class Est:
    """Seed-mean pair values on the 815 pairs and their bootstrap (init scheme, 2,000 resamples)."""

    def __init__(self, P: CP.PairSet, f_rows, s_rows):
        self.P, self.f, self.s = P, f_rows, s_rows
        self.W = CP.boot_weights()["init"]

    def values(self, sc: np.ndarray) -> np.ndarray:
        """(3, n_pairs) per-seed pair values."""
        return np.stack([CP.compare_scores(x[self.f], x[self.s], TOL) for x in sc])

    def stat(self, v: np.ndarray) -> dict:
        v = np.asarray(v, float)
        bt = CP.bootstrap_distribution(v, self.P, "init")
        lo, hi = CP.percentile_ci(bt, 0.95)
        btt = CP.bootstrap_distribution(v, self.P, "task")
        tlo, thi = CP.percentile_ci(btt, 0.95)
        return dict(value=float(v.mean()), lo95=lo, hi95=hi, task_lo95=tlo, task_hi95=thi)


def word(lo, hi, ref) -> str:
    if lo > ref:
        return "higher"
    if hi < ref:
        return "lower"
    return "cannot be distinguished"


# ----------------------------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bce-source", required=True, choices=["stored", "retrain"])
    ap.add_argument("--root", default=None)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    t0 = time.time()
    w = RD.work_dir()
    root = Path(a.root or w / "v4" / "e1")
    out = Path(a.out or w / "out" / "final_1223_v4" / "e1")
    out.mkdir(parents=True, exist_ok=True)
    from comp import v3
    d = RD.load_dataset()
    N = d.N
    metas, pcs, parts = load_fits(root / "models")
    assert all(m["keys_sha"] == RD.keys_sha(d.keys) for m in metas.values()), "episode order differs"
    for f, p in parts.items():
        assert np.array_equal(p, RD.make_split(d, f).part(N))
    sel = select(metas)
    sel_ids = set(sel.id)

    # fits.csv and histories
    frows, hist = [], {}
    for m in metas.values():
        frows.append(dict(id=m["id"], arm=m["arm"], labels=m["labels"], lam=m["lam"], group=m["group"],
                          fold=m["fold"], seed=m["seed"], cfg=m["cfg"], val_bce=m["val_loss"],
                          val_rank_loss=m["val_rank_loss"], best_epoch=m["best_epoch"], epochs_run=m["epochs_run"],
                          train_time_s=m["train_time_s"], selected=m["id"] in sel_ids, gpu=m["host_gpu"],
                          device=m["device"], y_fit_sha=m["y_fit_sha"], sched_sha1=m["sched_sha1"],
                          n_draws_run=m["n_draws_run"], n_dropped_run=m["n_dropped_run"],
                          n_pairs_used=m["n_pairs_used"], rank_empty=m["rank_empty"],
                          pool_train_scenes=m["pool_train_scenes"], pool_train_pairs=m["pool_train_pairs"],
                          pool_val_pairs=m["pool_val_pairs"], init_sha1=m["init_sha1"], n_params=m["n_params"]))
        hist[m["id"]] = dict(train_bce=[h[0] for h in m["history"]], val_bce=[h[1] for h in m["history"]],
                             val_rank=m["val_rank_history"], train_rank=m["train_rank_history"])
    fits = pd.DataFrame(frows).sort_values(["arm", "labels", "group", "fold", "seed", "cfg"])
    fits.to_csv(out / "fits.csv", index=False)
    with gzip.open(out / "histories.json.gz", "wt") as fh:
        json.dump(hist, fh)
    sel.to_csv(out / "selected.csv", index=False)

    # scores
    S = oof_scores(sel, pcs, parts, N)
    for g in ("M4", "M6", "M7"):
        S[("stored", "true", g)] = v3.oof(g, C)
    P = CP.build_pairs(C)
    kix = d.key_index()
    f_rows = np.array([kix[k] for k in P.f_key])
    s_rows = np.array([kix[k] for k in P.s_key])
    E = Est(P, f_rows, s_rows)
    V = {k: E.values(sc) for k, sc in S.items()}           # (3, 815)
    M = {k: v.mean(0) for k, v in V.items()}                # seed means

    # oof_scores.csv.gz and by_pair.csv.gz (exact float repr)
    cols = {f"{a_}.{l_}.{g_}.s{s}": S[(a_, l_, g_)][i] for (a_, l_, g_) in sorted(S) for i, s in enumerate(SEEDS)}
    oof = pd.DataFrame(dict(row=np.arange(N), test_fold=d.fold, **cols))
    oof.to_csv(out / "oof_scores.csv.gz", index=False, float_format="%.17g")
    bcols = {f"{a_}.{l_}.{g_}.s{s}": V[(a_, l_, g_)][i] for (a_, l_, g_) in sorted(V) for i, s in enumerate(SEEDS)}
    bp = pd.DataFrame(dict(pair_index=np.arange(len(P)), pair_id=[CP.pair_id(f, s) for f, s in zip(P.f_key, P.s_key)],
                           scene=P.gi, task=P.task, f_row=f_rows, s_row=s_rows, **bcols))
    bp.to_csv(out / "by_pair.csv.gz", index=False)
    # round trip
    o2 = pd.read_csv(out / "oof_scores.csv.gz", float_precision="round_trip")
    assert all(np.array_equal(o2[c].to_numpy(), oof[c].to_numpy()) for c in cols), "oof csv round trip"

    # ---------------------------------------------------------------- estimands
    B = "stored" if a.bce_source == "stored" else "bce0"
    rows = []

    def add(id_, block, quantity, v, unit, monitors, inputs, src, note="", ref=None):
        st = E.stat(v)
        ref = (0.5 if unit.startswith("AUROC") else 0.0) if ref is None else ref
        rows.append(dict(id=id_, block=block, quantity=quantity, unit=unit, monitors=monitors, inputs=inputs,
                         **st, reading=word(st["lo95"], st["hi95"], ref), source_selector=src, note=note))
        return st

    def auc(k):
        return M[k]

    def gm(arm, lab, a_="M7", b_="M4"):
        return M[(arm, lab, a_)] - M[(arm, lab, b_)]

    blk = "V4 E1 main (section 3.3)"
    est = {}
    for g in ("M4", "M6", "M7"):
        est[f"BCE-{g}"] = add(f"V4-E1-BCE-{g}", blk, f"same-scene AUROC of {g}, {ARM_NAME[B]}", auc((B, "true", g)),
                              "AUROC (0-1)", f"{g} (LSTM)", INPUTS[g], f"{B}.true.{g}")
        est[f"HYB-{g}"] = add(f"V4-E1-HYB-{g}", blk, f"same-scene AUROC of {g}, {ARM_NAME['hybrid']}",
                              auc(("hybrid", "true", g)), "AUROC (0-1)", f"{g} (LSTM)", INPUTS[g], f"hybrid.true.{g}")
    for g in ("M4", "M6", "M7"):
        est[f"D{g[1]}"] = add(f"V4-E1-D{g[1]}", blk, f"Delta{g[1]} = AUROC({g}, Hybrid) - AUROC({g}, BCE)",
                              M[("hybrid", "true", g)] - M[(B, "true", g)], "difference in AUROC (0-1)",
                              f"{g} Hybrid minus {g} BCE", INPUTS[g], f"hybrid.true.{g} - {B}.true.{g}")
    est["G-BCE"] = add("V4-E1-G-BCE", blk, "G(BCE) = M7 - M4 under BCE", gm(B, "true"), "difference in AUROC (0-1)",
                       "M7 minus M4", "A + P + V0 + Vt minus A + P", f"{B}.true.M7 - {B}.true.M4")
    est["G-HYB"] = add("V4-E1-G-HYB", blk, "G(Hybrid) = M7 - M4 under Hybrid", gm("hybrid", "true"),
                       "difference in AUROC (0-1)", "M7 minus M4", "A + P + V0 + Vt minus A + P",
                       "hybrid.true.M7 - hybrid.true.M4")
    est["I"] = add("V4-E1-I", blk, "I = G(Hybrid) - G(BCE) (the only main quantity of V4)",
                   gm("hybrid", "true") - gm(B, "true"), "difference of differences in AUROC (0-1)",
                   "(M7 - M4) Hybrid minus (M7 - M4) BCE", "A + P + V0 + Vt minus A + P",
                   f"(hybrid.true.M7 - hybrid.true.M4) - ({B}.true.M7 - {B}.true.M4)")
    for x, y_ in (("M7", "M6"), ("M6", "M4")):
        tag = f"{x}m{y_}"
        est[f"HYB-{tag}"] = add(f"V4-E1-HYB-{tag}", blk, f"{x} - {y_} under Hybrid", gm("hybrid", "true", x, y_),
                                "difference in AUROC (0-1)", f"{x} minus {y_}", f"{INPUTS[x]} minus {INPUTS[y_]}",
                                f"hybrid.true.{x} - hybrid.true.{y_}")
        est[f"BCE-{tag}"] = add(f"V4-E1-BCE-{tag}", blk, f"{x} - {y_} under BCE", gm(B, "true", x, y_),
                                "difference in AUROC (0-1)", f"{x} minus {y_}", f"{INPUTS[x]} minus {INPUTS[y_]}",
                                f"{B}.true.{x} - {B}.true.{y_}")
        est[f"CHG-{tag}"] = add(f"V4-E1-CHG-{tag}", blk, f"({x} - {y_}) Hybrid minus ({x} - {y_}) BCE",
                                gm("hybrid", "true", x, y_) - gm(B, "true", x, y_),
                                "difference of differences in AUROC (0-1)", f"{x} minus {y_}",
                                f"{INPUTS[x]} minus {INPUTS[y_]}",
                                f"(hybrid.true.{x} - hybrid.true.{y_}) - ({B}.true.{x} - {B}.true.{y_})")
    # sensitivity / reference columns
    other = "bce0" if B == "stored" else "stored"
    blk_s = "V4 E1 BCE reference and sensitivity (section 2)"
    if all((other, "true", g) in M for g in ("M4", "M6", "M7")):
        for g in ("M4", "M6", "M7"):
            est[f"REF-{g}"] = add(f"V4-E1-REF-{other.upper()}-{g}", blk_s, f"same-scene AUROC of {g}, {ARM_NAME[other]}",
                                  auc((other, "true", g)), "AUROC (0-1)", f"{g} (LSTM)", INPUTS[g], f"{other}.true.{g}")
        est["G-REF"] = add(f"V4-E1-G-{other.upper()}", blk_s, f"M7 - M4 under {ARM_NAME[other]}",
                           gm(other, "true"), "difference in AUROC (0-1)", "M7 minus M4",
                           "A + P + V0 + Vt minus A + P", f"{other}.true.M7 - {other}.true.M4")
        est["I-SENS"] = add(f"V4-E1-I-SENS-{other.upper()}", blk_s,
                            f"I with the BCE column from {ARM_NAME[other]} (sensitivity)",
                            gm("hybrid", "true") - gm(other, "true"), "difference of differences in AUROC (0-1)",
                            "(M7 - M4) Hybrid minus (M7 - M4) reference", "A + P + V0 + Vt minus A + P",
                            f"(hybrid.true.M7 - hybrid.true.M4) - ({other}.true.M7 - {other}.true.M4)")
        for g in ("M4", "M6", "M7"):
            add(f"V4-E1-{other.upper()}mBCE-{g}", blk_s, f"{g}: {other} minus {B} (device / reproduction difference)",
                M[(other, "true", g)] - M[(B, "true", g)], "difference in AUROC (0-1)", f"{g}", INPUTS[g],
                f"{other}.true.{g} - {B}.true.{g}")

    # internal control (3.6)
    blk_i = "V4 E1 internal control (section 3.6)"
    for arm in ("ssc", "stc"):
        for g in ("M4", "M7"):
            est[f"{arm.upper()}-{g}"] = add(f"V4-E1-{arm.upper()}-{g}", blk_i, f"same-scene AUROC of {g}, {ARM_NAME[arm]}",
                                            auc((arm, "true", g)), "AUROC (0-1)", f"{g} (LSTM)", INPUTS[g],
                                            f"{arm}.true.{g}")
        est[f"G-{arm.upper()}"] = add(f"V4-E1-G-{arm.upper()}", blk_i, f"G({arm}) = M7 - M4 under {ARM_NAME[arm]}",
                                      gm(arm, "true"), "difference in AUROC (0-1)", "M7 minus M4",
                                      "A + P + V0 + Vt minus A + P", f"{arm}.true.M7 - {arm}.true.M4")
    est["J"] = add("V4-E1-J", blk_i, "J = G(SS-c) - G(ST-c)", gm("ssc", "true") - gm("stc", "true"),
                   "difference of differences in AUROC (0-1)", "(M7 - M4) SS-c minus (M7 - M4) ST-c",
                   "A + P + V0 + Vt minus A + P", "(ssc.true.M7 - ssc.true.M4) - (stc.true.M7 - stc.true.M4)")
    est["G-STCmBCE"] = add("V4-E1-G-STCmBCE", blk_i, "G(ST-c) - G(BCE)", gm("stc", "true") - gm(B, "true"),
                           "difference of differences in AUROC (0-1)", "(M7 - M4) ST-c minus (M7 - M4) BCE",
                           "A + P + V0 + Vt minus A + P", f"(stc.true.M7 - stc.true.M4) - ({B}.true.M7 - {B}.true.M4)")
    for g in ("M4", "M7"):
        est[f"SSCmSTC-{g}"] = add(f"V4-E1-SSCmSTC-{g}", blk_i, f"{g}: SS-c minus ST-c",
                                  M[("ssc", "true", g)] - M[("stc", "true", g)], "difference in AUROC (0-1)", g,
                                  INPUTS[g], f"ssc.true.{g} - stc.true.{g}")

    # label controls (3.5)
    for lab in ("perm", "bern"):
        blk_c = f"V4 E1 label control, {lab} (section 3.5)"
        L = lab.upper()
        for g in ("M4", "M7"):
            est[f"{L}-HYB-{g}"] = add(f"V4-E1-{L}-HYB-{g}", blk_c, f"AUROC of {g}, Hybrid, {LAB_NAME[lab]}",
                                      auc(("hybrid", lab, g)), "AUROC (0-1)", f"{g} (LSTM)", INPUTS[g],
                                      f"hybrid.{lab}.{g}")
            est[f"{L}-BCE0-{g}"] = add(f"V4-E1-{L}-BCE0-{g}", blk_c, f"AUROC of {g}, lambda = 0, {LAB_NAME[lab]}",
                                       auc(("bce0", lab, g)), "AUROC (0-1)", f"{g} (LSTM)", INPUTS[g],
                                       f"bce0.{lab}.{g}")
            est[f"{L}-D{g[1]}"] = add(f"V4-E1-{L}-D{g[1]}", blk_c, f"{g}: Hybrid minus lambda = 0, {LAB_NAME[lab]}",
                                      M[("hybrid", lab, g)] - M[("bce0", lab, g)], "difference in AUROC (0-1)", g,
                                      INPUTS[g], f"hybrid.{lab}.{g} - bce0.{lab}.{g}")
        est[f"{L}-G-HYB"] = add(f"V4-E1-{L}-G-HYB", blk_c, f"G(Hybrid) = M7 - M4, {LAB_NAME[lab]}",
                                gm("hybrid", lab), "difference in AUROC (0-1)", "M7 minus M4",
                                "A + P + V0 + Vt minus A + P", f"hybrid.{lab}.M7 - hybrid.{lab}.M4")
        est[f"{L}-G-BCE0"] = add(f"V4-E1-{L}-G-BCE0", blk_c, f"G(lambda = 0) = M7 - M4, {LAB_NAME[lab]}",
                                 gm("bce0", lab), "difference in AUROC (0-1)", "M7 minus M4",
                                 "A + P + V0 + Vt minus A + P", f"bce0.{lab}.M7 - bce0.{lab}.M4")
        est[f"{L}-I"] = add(f"V4-E1-{L}-I", blk_c, f"I = G(Hybrid) - G(lambda = 0), {LAB_NAME[lab]}",
                            gm("hybrid", lab) - gm("bce0", lab), "difference of differences in AUROC (0-1)",
                            "(M7 - M4) Hybrid minus (M7 - M4) lambda = 0", "A + P + V0 + Vt minus A + P",
                            f"(hybrid.{lab}.M7 - hybrid.{lab}.M4) - (bce0.{lab}.M7 - bce0.{lab}.M4)")

    # ---------------------------------------------------------------- C5
    off = pd.read_csv(Path(os.environ["COMP_ROOT"]) / "results" / "09_phase2_summary" / "official_table.csv")
    off = off.set_index("id")
    c5 = dict(n_pairs=len(P), n_scenes=P.n_cells, n_tasks=P.n_tasks, rows={})
    st_m = {"M4": M[("stored", "true", "M4")], "M6": M[("stored", "true", "M6")], "M7": M[("stored", "true", "M7")]}
    stored_vals = {"M4": st_m["M4"], "M6": st_m["M6"], "M7": st_m["M7"], "M7-M4": st_m["M7"] - st_m["M4"],
                   "M7-M6": st_m["M7"] - st_m["M6"], "M6-M4": st_m["M6"] - st_m["M4"]}
    worst = 0.0
    for k, oid in OFFICIAL.items():
        s_ = E.stat(stored_vals[k])
        o = off.loc[oid]
        dd_ = max(abs(s_["value"] - o.point), abs(s_["lo95"] - o.lo95), abs(s_["hi95"] - o.hi95))
        worst = max(worst, dd_)
        c5["rows"][oid] = dict(point=s_["value"], lo95=s_["lo95"], hi95=s_["hi95"], official_point=float(o.point),
                               official_lo95=float(o.lo95), official_hi95=float(o.hi95), max_abs_diff=dd_)
    c5["max_abs_diff"] = worst
    c5["passed"] = bool(len(P) == 815 and P.n_cells == 151 and P.n_tasks == 10 and worst <= 1e-9)

    # C2 (from the fits): schedules and labels shared across groups and configurations
    shared = dict(sched_by_arm_labels_fold_seed_unique=True, yfit_by_labels_fold_seed_unique=True)
    for k, df in fits[fits.arm != "bce0"].groupby(["arm", "labels", "fold", "seed"]):
        shared["sched_by_arm_labels_fold_seed_unique"] &= df.sched_sha1.nunique() == 1
    for k, df in fits.groupby(["labels", "fold", "seed"]):
        shared["yfit_by_labels_fold_seed_unique"] &= df.y_fit_sha.nunique() == 1
    init_same = True
    for k, df in fits.groupby(["labels", "group", "fold", "seed", "cfg"]):
        init_same &= df.init_sha1.nunique() == 1
    shared["init_weights_same_across_arms"] = bool(init_same)
    gpus = fits.gpu.fillna("cpu").value_counts().to_dict()

    # ---------------------------------------------------------------- readings (3.5 then 3.7)
    rd = readings(est)
    rd["bce_source"] = a.bce_source

    # ---------------------------------------------------------------- table_e1.csv
    tab = []
    for r in rows:
        n_pairs, n_sc, n_t = len(P), P.n_cells, P.n_tasks
        tab.append(dict(id=r["id"], block=r["block"], quantity=r["quantity"], unit=r["unit"],
                        policy="SmolVLA (LIBERO-10)", monitors=r["monitors"], inputs=r["inputs"], cutoff_calls=C,
                        cutoff_env_steps=10 * C, pairing_or_population=POP, scoring=SCORING, fold_use=FOLD_USE,
                        n_pairs=n_pairs, n_scenes=n_sc, n_tasks=n_t, value=r["value"], lo95=r["lo95"],
                        hi95=r["hi95"], value_pts=round(100 * r["value"], 1), lo_pts=round(100 * r["lo95"], 1),
                        hi_pts=round(100 * r["hi95"], 1), interval=INTERVAL, status=STATUS, reading=r["reading"],
                        source_file="audit/results/final_1223_v4/e1/by_pair.csv.gz",
                        source_selector=f"columns <arm>.<labels>.<group>.s0..s2, seed mean per pair: {r['source_selector']}",
                        note=r["note"]))
    # descriptive counts
    ss = fits[fits.arm.isin(["ssc", "stc"])]
    drop_share = float(ss.n_dropped_run.sum() / ss.n_draws_run.sum()) if len(ss) else float("nan")
    tab.append(dict(id="V4-E1-DROP-SHARE-RUN", block="V4 E1 internal control (section 3.6)",
                    quantity="share of pair draws marked unpairable (dropped from SS-c and ST-c) over the epochs the "
                             "SS-c and ST-c fits ran", unit="share (0-1)", policy="SmolVLA (LIBERO-10)",
                    monitors="M4, M7", inputs="n/a", cutoff_calls=C, cutoff_env_steps=10 * C,
                    pairing_or_population="training pair draws", scoring="n/a", fold_use="training folds",
                    value=drop_share, status="descriptive", reading="",
                    source_file="audit/results/final_1223_v4/e1/fits.csv",
                    source_selector="arm in (ssc, stc): sum(n_dropped_run) / sum(n_draws_run)", note=""))
    pool = pd.read_csv(out / "pair_pool.csv")
    pa = pool[(pool.labels == "true") & (pool.part == "train") & (pool.task == "ALL")]
    for r in pa.itertuples():
        tab.append(dict(id=f"V4-E1-DROP-SHARE-F{r.fold}", block="V4 E1 internal control (section 3.6)",
                        quantity=f"fold {r.fold}: share of pair draws marked unpairable (seeds 0-2, epochs 0-99)",
                        unit="share (0-1)", policy="SmolVLA (LIBERO-10)", monitors="n/a", inputs="n/a",
                        cutoff_calls=C, cutoff_env_steps=10 * C, pairing_or_population="training pair draws",
                        scoring="n/a", fold_use="training folds", value=r.repair_dropped_share, status="descriptive",
                        reading="", source_file="audit/results/final_1223_v4/e1/pair_pool.csv",
                        source_selector=f"labels=true; part=train; task=ALL; fold={r.fold}; column=repair_dropped_share",
                        note=f"{r.repair_dropped} of {r.repair_draws} draws"))
    tdf = pd.DataFrame(tab)
    main_cols = pd.read_csv(Path(os.environ["COMP_REPO"]) / "audit" / "results" / "final_1223_v3" / "main_table.csv",
                            nrows=1).columns.tolist()
    for c_ in main_cols:
        if c_ not in tdf:
            tdf[c_] = ""
    tdf = tdf[main_cols]
    assert tdf.id.is_unique and tdf.id.str.startswith("V4-E1-").all()
    tdf.to_csv(out / "table_e1.csv", index=False)
    pd.DataFrame(rows).to_csv(out / "estimates.csv", index=False)

    # ---------------------------------------------------------------- checks
    def jl(name):
        p = out / name
        return json.loads(p.read_text()) if p.exists() else None

    c1c, c1g, c3, ut = jl("c1_cpu.json"), jl("c1_gpu.json"), jl("c3.json"), jl("unit_tests.json")
    checks = dict(C1_i=c1c and c1c["passed"], C1_ii=c1g and (c1g["reproduced_le_1e-6"] or c1g.get("orig_twice_passed")),
                  C1_ii_bitwise=c1g and c1g["reproduced_le_1e-6"], C2=bool(ut and ut["all_passed"]
                                                                           and all(shared.values())),
                  C3=bool(c3 and c3["passed"]), C5=c5["passed"], C4=rd["C4"])
    rd["checks"] = checks
    (out / "readings.json").write_text(json.dumps(rd, indent=1, default=str))
    write_checks(out, checks, c1c, c1g, c3, ut, shared, c5, gpus, rd, fits, drop_share)

    # ---------------------------------------------------------------- manifest
    inputs = {"rq3/dataset.npz": RD.default_root() / "dataset.npz",
              "rq3/vis_dinov3_vitb16.npy": RD.vis_path("dinov3_vitb16")}
    for g in ("M4", "M6", "M7"):
        inputs[f"rq3/scores/main/lstm-{g}-c25.npz"] = v3.score_path(g, C)
    man = dict(item="V4 E1: same-scene pairwise ranking term added to BCE (c = 25)", status=STATUS,
               spec="docs/plan/PLAN_1223_V4.md sections 2, 3, 5, 6, 7, 8", commit=git_head(Path(os.environ["COMP_ROOT"])),
               bce_source=a.bce_source, inputs={k: dict(sha256=sha256(Path(p))) for k, p in inputs.items()},
               official_table="complementarity/results/09_phase2_summary/official_table.csv",
               settings=dict(c=C, lam=V4.LAMBDA, pairs_per_step=V4.PAIRS_PER_STEP, pair_seed=V4.PAIR_SEED,
                             perm_seed=V4.PERM_SEED, bern_seed=V4.BERN_SEED, tol=TOL, n_boot=CP.N_BOOT,
                             boot_seed=CP.BOOT_SEED, boot_scheme="init", grid=[g["cfg"] for g in RT.grid_configs()],
                             max_epochs=RT.MAX_EPOCHS, patience=RT.PATIENCE, batch=RT.BATCH),
               n_fits=len(fits), fits_by_arm_labels=fits.groupby(["arm", "labels"]).size().to_dict(),
               gpu_models=gpus, train_time_s_total=float(fits.train_time_s.sum()), deviations=DEVIATIONS,
               files=sorted(p.name for p in out.iterdir() if not p.name.startswith(".")), eval_seconds=None)
    man["fits_by_arm_labels"] = {f"{k[0]}.{k[1]}": int(v) for k, v in man["fits_by_arm_labels"].items()}
    man["eval_seconds"] = round(time.time() - t0, 1)
    (out / "manifest.json").write_text(json.dumps(man, indent=1, default=str))
    show = tdf[["id", "value_pts", "lo_pts", "hi_pts", "reading"]]
    print(show.to_string())
    print(json.dumps(checks, indent=1, default=str))
    print(json.dumps({k: v for k, v in rd.items() if k != "checks"}, indent=1, default=str))


# ----------------------------------------------------------------------------------------------------------------
def contains0(s):
    return s["lo95"] <= 0 <= s["hi95"]


def readings(est: dict) -> dict:
    """Section 3.5 (conditions (a)-(d), interpretability, Bernoulli diagnosis) then section 3.7, applied mechanically."""
    r = {}
    a4 = est["PERM-HYB-M4"]["lo95"] <= 0.5
    a7 = est["PERM-HYB-M7"]["lo95"] <= 0.5
    b = contains0(est["PERM-G-HYB"])
    c = contains0(est["PERM-I"])
    d4 = contains0(est["PERM-D4"])
    d7 = contains0(est["PERM-D7"])
    r["conditions"] = {"a_M4_lo_not_above_0.5": a4, "a_M7_lo_not_above_0.5": a7, "a": a4 and a7,
                       "b_G_hybrid_perm_contains_0": b, "c_I_perm_contains_0": c,
                       "d_M4_hyb_minus_bce0_perm_contains_0": d4, "d_M7_hyb_minus_bce0_perm_contains_0": d7}
    interp = dict(G_HYB=(a4 and a7) and b, I=(a4 and a7) and b and c, D4=a4 and d4, D7=a7 and d7)
    r["interpretable"] = interp
    # Bernoulli diagnosis (only when (a) fails)
    diag = {}
    for g, ok in (("M4", a4), ("M7", a7)):
        if not ok:
            bern, perm = est[f"BERN-HYB-{g}"], est[f"PERM-HYB-{g}"]
            same = bern["lo95"] > 0.5 or bern["value"] >= perm["lo95"]
            diag[g] = dict(perm_lo=perm["lo95"], bern_value=bern["value"], bern_lo=bern["lo95"], same_high=same)
    r["bernoulli_diagnosis"] = diag
    if diag:
        r["diagnosis"] = ("elevated independently of the true outcome, no leak seen" if all(v["same_high"]
                          for v in diag.values()) else "suspected leak: stop the E1 interpretation and investigate")
    else:
        r["diagnosis"] = "not needed ((a) holds)"
    r["C4"] = dict(a=a4 and a7, b=b, c=c, d4=d4, d7=d7, diagnosis=r["diagnosis"])
    # 3.7
    G, I = est["G-HYB"], est["I"]
    r["G_HYB_word"] = word(G["lo95"], G["hi95"], 0.0)
    if not interp["G_HYB"]:
        r["step"] = "none: G(Hybrid) not judged, so I is not judged either; table not applied"
    elif not interp["I"]:
        r["step"] = ("none: G(Hybrid) interpretable, I not judged; write only the reading of G(Hybrid) and 'I not "
                     "judged, cannot say whether the vision gain changed with the training objective'")
    else:
        loI, hiI, loG, hiG = I["lo95"], I["hi95"], G["lo95"], G["hi95"]
        if loI > 0 and loG > 0:
            step = 1
        elif loI > 0 and contains0(G):
            step = 2
        elif loI > 0 and hiG < 0:
            step = 3
        elif contains0(I) and loG > 0:
            step = 4
        elif hiI < 0:
            step = 5
        elif contains0(I) and hiG < 0:
            step = 6
        else:
            step = 7
        r["step"] = step
        if step == 1:
            D7 = est["D7"]
            if not interp["D7"]:
                r["step1_D7"] = "M7's own change not judged"
            elif D7["lo95"] > 0:
                r["step1_D7"] = "M7 itself improved"
            else:
                r["step1_D7"] = "M7's own improvement not established; I > 0 may come from the change of M4"
        if step == 7:
            r["step7_clause"] = ("estimate not precise; the interval does not exclude a gain of 3 points or more"
                                 if hiI >= DELTA else f"the interval is incompatible with a gain above hi(I)")
        if step in (1, 2, 3):
            J = est["J"]
            r["J_attribution"] = ("partly attributable to same-scene pairs" if J["lo95"] > 0 else
                                  "cannot be attributed to same-scene pairs; only 'after adding a ranking term'"
                                  if contains0(J) else "hi(J) < 0: report as is")
        else:
            r["J_attribution"] = "J listed only (step not 1-3)"
    r["M6"] = {k: word(est[k]["lo95"], est[k]["hi95"], 0.0) for k in ("HYB-M7mM6", "HYB-M6mM4")}
    r["Delta_words"] = {k: word(est[k]["lo95"], est[k]["hi95"], 0.0) for k in ("D4", "D6", "D7")}
    r["I_word"] = word(I["lo95"], I["hi95"], 0.0)
    r["J_word"] = word(est["J"]["lo95"], est["J"]["hi95"], 0.0)
    return r


def write_checks(out, checks, c1c, c1g, c3, ut, shared, c5, gpus, rd, fits, drop_share):
    L = ["# V4 E1：檢查紀錄（自動產生）", "",
         "**地位：探索性（exploratory）。** 規則：`docs/plan/PLAN_1223_V4.md` 第 3.4 節。本檔由 `v4_eval.py` 產生。", ""]
    L.append("| 代號 | 結果 | 內容 |")
    L.append("|---|---|---|")
    L.append(f"| C1 (i) | {'通過' if checks['C1_i'] else '未通過'} | CPU、λ = 0 與 `fit_lstm`：見 `c1_cpu.json` |")
    if c1g:
        L.append(f"| C1 (ii) | {'通過（逐位元）' if checks['C1_ii_bitwise'] else ('通過（原程式重跑兩次）' if checks['C1_ii'] else '未通過')} | "
                 f"test 分數最大絕對差 {c1g['max_abs_test_score_diff']:.3g}；選出的設定 "
                 f"M4 {c1g['groups']['M4']['chosen_new']} / 既有 {c1g['groups']['M4']['chosen_stored']}，"
                 f"M7 {c1g['groups']['M7']['chosen_new']} / 既有 {c1g['groups']['M7']['chosen_stored']}；BCE 欄 = "
                 f"{rd['bce_source']} |")
    L.append(f"| C2 | {'通過' if checks['C2'] else '未通過'} | 單元測試 `unit_tests.json`；fits 中同一 (arm, labels, fold, "
             f"seed) 的抽樣 sha1 唯一 = {shared['sched_by_arm_labels_fold_seed_unique']}；同一 (labels, fold, seed) 的 "
             f"y_fit_sha 唯一 = {shared['yfit_by_labels_fold_seed_unique']}；各 arm 的初始權重相同 = "
             f"{shared['init_weights_same_across_arms']} |")
    L.append(f"| C3 | {'通過' if checks['C3'] else '未通過'} | `c3.json`、`pair_pool.csv` |")
    L.append(f"| C4 | 見下 | (a) {rd['C4']['a']}，(b) {rd['C4']['b']}，(c) {rd['C4']['c']}，(d) M4 {rd['C4']['d4']}、"
             f"M7 {rd['C4']['d7']}；診斷：{rd['C4']['diagnosis']} |")
    L.append(f"| C5 | {'通過' if checks['C5'] else '未通過'} | {c5['n_pairs']} 對、{c5['n_scenes']} 個場景、"
             f"{c5['n_tasks']} 個任務；六個既有數字最大差 {c5['max_abs_diff']:.3g}（門檻 1e-9） |")
    L += ["", "## C5 明細", "", "| id | 重算 | 正式結果表 | 最大差 |", "|---|---|---|---|"]
    for k, v in c5["rows"].items():
        L.append(f"| {k} | {v['point']:.6f} [{v['lo95']:.6f}, {v['hi95']:.6f}] | {v['official_point']:.6f} "
                 f"[{v['official_lo95']:.6f}, {v['official_hi95']:.6f}] | {v['max_abs_diff']:.2g} |")
    L += ["", "## 訓練", "", f"- 訓練次數：{len(fits)}；GPU 型號：{gpus}",
          f"- 合計訓練時間（每次訓練的 train_time_s 加總）：{fits.train_time_s.sum() / 60:.1f} 分鐘",
          f"- SS-c 與 ST-c 實際跑過的 epoch 中，被標為無法重配的抽樣比例：{drop_share:.4f}",
          f"- 空的訓練配對池（Ranking 項為 0）的訓練次數：{int(fits.rank_empty.sum())}", "",
          "## 判讀（機械套用，詳見 readings.json）", "", "```", json.dumps({k: v for k, v in rd.items()
                                                                        if k != 'checks'}, indent=1, default=str),
          "```", ""]
    if ut:
        L += ["## 單元測試（C2）", "", "| 測試 | 通過 | 必須失敗的輸入確實失敗 |", "|---|---|---|"]
        for k, t in ut["tests"].items():
            L.append(f"| {k} | {t['passed']} | {t.get('fails_on_bad_input', '-')} |")
    (out / "checks.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
