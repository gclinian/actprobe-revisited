"""RQ2 part C (score fusion, pre-registration 4.4) and the decision of section 7 for Delta-Fusion (part D1).

  source complementarity/env.sh
  CUDA_VISIBLE_DEVICES= nice -n 10 $COMP_PY -B complementarity/scripts/rq2_fusion.py       # ~1 min, CPU only

Writes to $COMP_WORK/out/02_rq2/:
  fusion_auroc.csv        same-scene AUROC of every single detector (raw and percentile) and every fusion, seed mean
                          with intervals and per-seed values; calibration variant val (main) and val_c2 (C6)
  fusion_diff.csv         every fusion minus each of its members (raw scores), same pairs and resamples; primary row
                          flagged; init 95 / 97.5 % and task 95 / 97.5 % intervals
  fixed_broken.csv        C4: pairs wrong under the reference and right under the fusion (fixed) and the reverse
                          (broken), ties listed, per seed and seed mean
  exploratory_fusion.csv  C5 (exploratory): max of percentiles; logistic-regression weights fitted on the validation part
  exploratory_lr_weights.csv  the fitted weights per fold, seed, cutoff
  weight_curve.csv        C5 (exploratory, descriptive): fused AUROC against the weight w of STAC-Single
  sanity.csv, sanity.json C7: percentile transform alone, self-fusion, integer-lattice check, leak counts
  decision.json           D1: section 7 applied to Delta-Fusion

  --robustness            only the robustness check of pre-registration section 6 (added after the audit; the files
                          above are not rewritten):
  fusion_per_task.csv     every fusion minus STAC-Single per task, c = 13 and 25, calibration val: pairs, cells,
                          point, per-seed values, init 95 % interval (within-task cell resampling, comp.pairs);
                          interval_reported = False when the task has fewer than MIN_CELLS_CI cells
  fusion_per_seed.csv     every fusion minus STAC-Single, all pairs, per training seed and seed mean, with the
                          sign of each value and the number of tasks with a positive / negative / zero point

Scores: STAC-Single from results/rep/calls.npz (comp.data); learned detectors from $COMP_WORK/calib/scores_<det>_allfolds.npz,
every episode scored by the model of its test fold; calibration = validation part of that fold, episodes running at c
(comp.fusion). Tie tolerance: raw STAC-Single exact; raw learned 1e-6; percentile and fused scores 1e-9 (lattice
argument in comp/fusion.py). Learned fusions combine members of the same training seed index; the main number is the
mean over the three seeds.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from comp import fusion as FU
from comp import pairs as CP

CUTS = (13, 25)
DELTA = 0.03
FUSIONS = {  # name -> members
    "STAC-Single + SAFE-LSTM": ("stac_single", "safe_lstm"),
    "STAC-Single + ActProbe": ("stac_single", "actprobe_full"),
    "STAC-Single + SAFE-LSTM + ActProbe": ("stac_single", "safe_lstm", "actprobe_full"),
}
PRIMARY = ("STAC-Single + SAFE-LSTM", "stac_single", 13, "val")
W_GRID = np.round(np.arange(0, 1.0001, 0.05), 2)
MIN_CELLS_CI = 10  # robustness table: init interval reported only for tasks with at least this many cells


def out_dir() -> Path:
    d = Path(os.environ["COMP_WORK"]) / "out" / "02_rq2"
    d.mkdir(parents=True, exist_ok=True)
    return d


def seed_rows(arr: np.ndarray, s: int) -> np.ndarray:
    return arr[0] if arr.shape[0] == 1 else arr[s]


def fuse(pct: dict, members, how="mean") -> np.ndarray:
    """(3, 3000) fused percentile score per training seed index (members of the same seed index)."""
    out = []
    for s in FU.SEEDS:
        X = np.stack([seed_rows(pct[d], s) for d in members])
        if how == "mean":
            out.append(X.mean(0))
        elif how == "max":
            out.append(X.max(0))
        else:
            raise ValueError(how)
    return np.stack(out)


def stat_row(st: CP.Stat) -> dict:
    return st.row()


def raw_scores(det, c):
    T = FU.test_scores(det, c)
    return FU.as_dicts(T)[0] if det == "stac_single" else FU.as_dicts(T)


def fixed_broken(ref_v: np.ndarray, new_v: np.ndarray) -> dict:
    return dict(fixed=int(((ref_v == 0) & (new_v == 1)).sum()), broken=int(((ref_v == 1) & (new_v == 0)).sum()),
                net=int(((ref_v == 0) & (new_v == 1)).sum() - ((ref_v == 1) & (new_v == 0)).sum()),
                ref_ties=int((ref_v == 0.5).sum()), new_ties=int((new_v == 0.5).sum()),
                tie_to_right=int(((ref_v == 0.5) & (new_v == 1)).sum()),
                tie_to_wrong=int(((ref_v == 0.5) & (new_v == 0)).sum()),
                right_to_tie=int(((ref_v == 1) & (new_v == 0.5)).sum()),
                wrong_to_tie=int(((ref_v == 0) & (new_v == 0.5)).sum()))


def midrank2(x, cal, tol):
    """Integer doubled mid-rank: #{y < x - tol} + #{y <= x + tol} (= 2 |C| x percentile)."""
    cal = np.sort(cal)
    return np.searchsorted(cal, x - tol, "left") + np.searchsorted(cal, x + tol, "right")


def integer_fused(members, c, variant):
    """(3, 3000) integer sum of doubled mid-ranks (exact lattice) for the equal-weight fusion."""
    m = FU.meta()
    tf = m["test_fold"]
    out = np.zeros((3, 3000), np.int64)
    for d in members:
        F = FU.fold_scores(d, c)
        T = FU.test_scores(d, c)
        for k in range(FU.N_FOLDS):
            cm = FU.calib_mask(c, k, variant)
            idx = np.flatnonzero(tf == k)
            for s in FU.SEEDS:
                ss = 0 if d == "stac_single" else s
                out[s, idx] += midrank2(T[ss, idx], F[k, ss, cm], FU.TOL_RAW[d])
    return out


def decide(st: CP.Stat, checks_ok: bool, delta: float = DELTA) -> str:
    lo, hi = st.lo("init"), st.hi("init")
    if not checks_ok:
        return "not judged (a check failed)"
    if lo > 0:
        return "supported (lower end > 0)"
    if lo <= 0 <= hi and hi >= delta:
        return "not enough evidence (interval contains 0, upper end >= delta)"
    if hi < delta:
        return "gain is limited (< delta): checks passed and upper end < delta"
    return "no rule applies"


def main():
    t0 = time.time()
    od = out_dir()
    rows_auc, rows_diff, rows_fb, rows_exp, rows_w, rows_curve, rows_san = [], [], [], [], [], [], []
    sanity = {"leak": {}, "checks": {}}
    primary_stat = None
    for c in CUTS:
        P = CP.build_pairs(c)
        raw = {d: raw_scores(d, c) for d in FU.DETS}
        Vraw = {d: CP.pair_value_matrix(raw[d], P, FU.TOL_RAW[d]) for d in FU.DETS}
        for d in FU.DETS:
            st = CP.evaluate(raw[d], P, FU.TOL_RAW[d])
            rows_auc.append(dict(c=c, calib="raw", score=FU.LABEL[d], kind="single_raw", tol=FU.TOL_RAW[d],
                                 **stat_row(st)))
        for variant in FU.CALIB_VARIANTS:
            sanity["leak"][f"c{c}_{variant}"] = FU.leak_check(c, variant)
            pct = {d: FU.percentiles(d, c, variant) for d in FU.DETS}
            # C7: percentile transform alone
            for d in FU.DETS:
                Vp = CP.pair_value_matrix(FU.as_dicts(pct[d]), P, FU.TOL_PCT)
                flips = int(((Vraw[d] == 1) & (Vp == 0)).sum() + ((Vraw[d] == 0) & (Vp == 1)).sum())
                assert flips == 0, f"percentile transform flipped {flips} pair judgements of {d}"
                st = CP.evaluate(FU.as_dicts(pct[d]) if pct[d].shape[0] > 1 else FU.as_dicts(pct[d])[0], P,
                                 FU.TOL_PCT)
                rows_auc.append(dict(c=c, calib=variant, score=f"{FU.LABEL[d]} (percentile)", kind="single_pct",
                                     tol=FU.TOL_PCT, **stat_row(st)))
                dd = CP.difference(FU.as_dicts(pct[d]) if pct[d].shape[0] > 1 else FU.as_dicts(pct[d])[0], raw[d], P,
                                   tol_a=FU.TOL_PCT, tol_b=FU.TOL_RAW[d])
                # self-fusion: fusing a detector with itself returns it
                self_f = (pct[d] + pct[d]) / 2
                Vself = CP.pair_value_matrix(FU.as_dicts(self_f), P, FU.TOL_PCT)
                rows_san.append(dict(c=c, calib=variant, detector=FU.LABEL[d], check="percentile_only",
                                     auroc_raw=float(Vraw[d].mean()), auroc_pct=float(Vp.mean()),
                                     change=dd.point, change_init_lo=dd.lo("init"), change_init_hi=dd.hi("init"),
                                     flips=flips, decisive_to_tie=int(((Vraw[d] != 0.5) & (Vp == 0.5)).sum()),
                                     tie_to_decisive=int(((Vraw[d] == 0.5) & (Vp != 0.5)).sum()),
                                     self_fusion_pairs_changed=int((Vself != Vp).sum()),
                                     n_pairs_x_seeds=int(Vp.size)))
                assert (Vself == Vp).all()
            # fusions
            for name, members in FUSIONS.items():
                fz = fuse(pct, members)
                fd = FU.as_dicts(fz)
                st = CP.evaluate(fd, P, FU.TOL_PCT)
                Vf = CP.pair_value_matrix(fd, P, FU.TOL_PCT)
                # integer-lattice check of the tie tolerance
                Vi = CP.pair_value_matrix(FU.as_dicts(integer_fused(members, c, variant).astype(float)), P, 0.0)
                sanity["checks"][f"c{c}_{variant}_{name}_lattice_pairs_changed"] = int((Vi != Vf).sum())
                rows_auc.append(dict(c=c, calib=variant, score=name, kind="fusion_mean", tol=FU.TOL_PCT,
                                     n_fused_ties_seed_mean=float((Vf == 0.5).sum(1).mean()), **stat_row(st)))
                for ref in members:
                    d = CP.difference(fd, raw[ref], P, tol_a=FU.TOL_PCT, tol_b=FU.TOL_RAW[ref])
                    is_primary = (name, ref, c, variant) == PRIMARY
                    if is_primary:
                        primary_stat = d
                    rows_diff.append(dict(c=c, calib=variant, fusion=name, minus=FU.LABEL[ref], primary=is_primary,
                                          role=("primary" if is_primary else
                                                ("sensitivity C6" if variant == "val_c2" else "secondary")),
                                          **stat_row(d)))
                    for s in FU.SEEDS:
                        rv = Vraw[ref][0] if ref == "stac_single" else Vraw[ref][s]
                        rows_fb.append(dict(c=c, calib=variant, fusion=name, reference=FU.LABEL[ref], seed=s,
                                            **fixed_broken(rv, Vf[s])))
                    sub = [r for r in rows_fb if r["c"] == c and r["calib"] == variant and r["fusion"] == name and
                           r["reference"] == FU.LABEL[ref] and r["seed"] != "mean"]
                    rows_fb.append(dict(c=c, calib=variant, fusion=name, reference=FU.LABEL[ref], seed="mean",
                                        **{k: float(np.mean([r[k] for r in sub])) for k in sub[0] if
                                           k not in ("c", "calib", "fusion", "reference", "seed")}))
            if variant != "val":
                continue
            # C5 exploratory: max, logistic-regression weights (validation part only), weight curve
            for name, members in FUSIONS.items():
                fz = fuse(pct, members, "max")
                fd = FU.as_dicts(fz)
                rows_exp.append(dict(c=c, method="max of percentiles", fusion=name, row="fusion",
                                     **stat_row(CP.evaluate(fd, P, FU.TOL_PCT))))
                for ref in members:
                    rows_exp.append(dict(c=c, method="max of percentiles", fusion=name, row=f"minus {FU.LABEL[ref]}",
                                         **stat_row(CP.difference(fd, raw[ref], P, tol_a=FU.TOL_PCT,
                                                                  tol_b=FU.TOL_RAW[ref]))))
                # logistic regression on the validation part (in-sample percentiles of the calibration set)
                m = FU.meta()
                tf = m["test_fold"]
                fz = np.zeros((3, 3000))
                for k in range(FU.N_FOLDS):
                    idx_test = np.flatnonzero(tf == k)
                    for s in FU.SEEDS:
                        cols = []
                        for d in members:
                            ii, pp = FU.calib_percentiles(d, c, k, s, "val")
                            cols.append(pp)
                        X = np.stack(cols, 1)
                        y = m["fail"][ii]
                        lr = LogisticRegression(C=1.0, max_iter=1000).fit(X, y)
                        w = lr.coef_[0]
                        rows_w.append(dict(c=c, fusion=name, fold=f"seen_{k}", seed=s, n_val=len(y),
                                           n_val_fail=int(y.sum()), intercept=float(lr.intercept_[0]),
                                           **{f"w_{FU.LABEL[d]}": float(x) for d, x in zip(members, w)}))
                        Xt = np.stack([seed_rows(pct[d], s)[idx_test] for d in members], 1)
                        fz[s, idx_test] = Xt @ w
                fd = FU.as_dicts(fz)
                rows_exp.append(dict(c=c, method="logistic-regression weights (validation part)", fusion=name,
                                     row="fusion", **stat_row(CP.evaluate(fd, P, FU.TOL_PCT))))
                for ref in members:
                    rows_exp.append(dict(c=c, method="logistic-regression weights (validation part)", fusion=name,
                                         row=f"minus {FU.LABEL[ref]}",
                                         **stat_row(CP.difference(fd, raw[ref], P, tol_a=FU.TOL_PCT,
                                                                  tol_b=FU.TOL_RAW[ref]))))
            for learned in FU.LEARNED:
                for w in W_GRID:
                    fz = np.stack([w * pct["stac_single"][0] + (1 - w) * pct[learned][s] for s in FU.SEEDS])
                    st = CP.evaluate(FU.as_dicts(fz), P, FU.TOL_PCT)
                    rows_curve.append(dict(c=c, learned=FU.LABEL[learned], w_stac=float(w),
                                           **{k: v for k, v in stat_row(st).items()
                                              if k in ("point", "init_lo", "init_hi", "seed0", "seed1", "seed2")}))
        print(f"c={c} done ({time.time() - t0:.0f} s)", flush=True)

    od.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows_auc).to_csv(od / "fusion_auroc.csv", index=False)
    pd.DataFrame(rows_diff).to_csv(od / "fusion_diff.csv", index=False)
    pd.DataFrame(rows_fb).to_csv(od / "fixed_broken.csv", index=False)
    pd.DataFrame(rows_exp).to_csv(od / "exploratory_fusion.csv", index=False)
    pd.DataFrame(rows_w).to_csv(od / "exploratory_lr_weights.csv", index=False)
    pd.DataFrame(rows_curve).to_csv(od / "weight_curve.csv", index=False)
    pd.DataFrame(rows_san).to_csv(od / "sanity.csv", index=False)

    lattice_ok = all(v == 0 for v in sanity["checks"].values())
    san = pd.DataFrame(rows_san)
    sanity["checks"]["percentile_flips_total"] = int(san.flips.sum())
    sanity["checks"]["self_fusion_pairs_changed_total"] = int(san.self_fusion_pairs_changed.sum())
    sanity["checks"]["max_abs_auroc_change_percentile_only"] = float(san.change.abs().max())
    sanity["passed"] = bool(lattice_ok and san.flips.sum() == 0 and san.self_fusion_pairs_changed.sum() == 0)
    with open(od / "sanity.json", "w") as f:
        json.dump(sanity, f, indent=1)

    # D1: section 7
    gate_w0 = json.load(open(Path(os.environ["COMP_ROOT"]) / "results/00_foundation/gate.json"))
    checks = dict(reproduction_gate=bool(gate_w0["gate_pass"]),
                  calibration_check="passed (docs/experiments/00_foundation/calibration_scores.md)",
                  rq2_sanity_C7=sanity["passed"])
    checks_ok = checks["reproduction_gate"] is True and sanity["passed"]
    st = primary_stat
    dec = dict(comparison="Delta-Fusion = AUROC(STAC-Single + SAFE-LSTM) - AUROC(STAC-Single), c = 13, seed mean",
               delta=DELTA, point=st.point, per_seed=st.per_seed, sd_seeds=st.sd_seeds,
               init_95=st.ci[("init", 0.95)], init_975=st.ci[("init", 0.975)], task_95=st.ci[("task", 0.95)],
               task_975=st.ci[("task", 0.975)], n_pairs=st.n_pairs, n_cells=st.n_cells, n_tasks=st.n_tasks,
               checks=checks,
               rule=("section 7: lower end > 0 -> supported; interval contains 0 and upper end >= delta -> not enough "
                     "evidence; all checks passed and upper end < delta -> gain is limited (< delta); a check failed "
                     "-> not judged. Interval = 95 % init-level bootstrap."),
               conclusion=decide(st, checks_ok),
               conclusion_975=decide(CP.Stat(point=st.point, ci={("init", 0.95): st.ci[("init", 0.975)]}), checks_ok))
    with open(od / "decision.json", "w") as f:
        json.dump(dec, f, indent=1, default=float)
    print(json.dumps(dec, indent=1, default=float))
    print(json.dumps(sanity["checks"], indent=1))
    print(f"wrote {od} in {time.time() - t0:.0f} s")


def robustness():
    """Pre-registration section 6 (Robustness): direction of fusion - STAC-Single across seeds and tasks."""
    od = out_dir()
    rows_task, rows_seed = [], []
    for c in CUTS:
        P = CP.build_pairs(c)
        stac = raw_scores("stac_single", c)
        pct = {d: FU.percentiles(d, c, "val") for d in FU.DETS}
        for name, members in FUSIONS.items():
            fd = FU.as_dicts(fuse(pct, members))
            full = CP.difference(fd, stac, P, tol_a=FU.TOL_PCT, tol_b=FU.TOL_RAW["stac_single"])
            signs = []
            for t in sorted(set(P.task)):
                Q = P.subset(P.task == t)
                d = CP.difference(fd, stac, Q, tol_a=FU.TOL_PCT, tol_b=FU.TOL_RAW["stac_single"])
                ok = Q.n_cells >= MIN_CELLS_CI
                signs.append(np.sign(round(d.point, 12)))
                rows_task.append(dict(c=c, fusion=name, minus="STAC-Single", task=t, n_pairs=Q.n_pairs,
                                      n_cells=Q.n_cells, point=d.point, seed0=d.per_seed[0], seed1=d.per_seed[1],
                                      seed2=d.per_seed[2], init_lo=d.lo("init"), init_hi=d.hi("init"),
                                      interval_reported=ok, n_seeds_negative=int(sum(x < 0 for x in d.per_seed)),
                                      n_seeds_positive=int(sum(x > 0 for x in d.per_seed))))
            for s_, x in [*enumerate(full.per_seed), ("mean", full.point)]:
                rows_seed.append(dict(c=c, fusion=name, minus="STAC-Single", seed=s_, value=x,
                                      sign=int(np.sign(round(x, 12))), init_lo=full.lo("init") if s_ == "mean" else None,
                                      init_hi=full.hi("init") if s_ == "mean" else None,
                                      n_tasks_positive=int(sum(v > 0 for v in signs)),
                                      n_tasks_negative=int(sum(v < 0 for v in signs)),
                                      n_tasks_zero=int(sum(v == 0 for v in signs))))
    pd.DataFrame(rows_task).to_csv(od / "fusion_per_task.csv", index=False)
    pd.DataFrame(rows_seed).to_csv(od / "fusion_per_seed.csv", index=False)
    print(pd.DataFrame(rows_seed).to_string())
    print(pd.DataFrame(rows_task).to_string())


if __name__ == "__main__":
    sys.exit(robustness() if "--robustness" in sys.argv[1:] else main())
