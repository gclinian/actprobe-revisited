"""[exp-V3] C3, C7, C8: tables assembled from stored results (no new computation except the inner-CV learning curve).

  CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 nice -n 10 python -B scripts/review_controls_tables.py

C3  charged and uncharged replicate start-gate values: exact rows of results/rep/A6_gate.csv (h, j) and
    results/rep_decision/main.csv (R2 fixed j = 1 / j = 2, per-fold mode; identical for both budgets).
C7  targets for the pre-execution predictor: results/perturb/S4_replicate_reference.csv (m = 1, 4 per delta),
    results/rep/A2_reference_auroc.csv (E, m = 1, 4), results/pre/main/metrics.csv (best post-hoc model by same-task
    AUROC, M6 = inner-CV choice), results/pre_curve/points.csv (end points), and NEW: the learning curve of the model
    that inner cross-validation picks at each training size among the four curve models (M1, M2, M3, M3+plan), from
    the stored per-(fold seed, outer fold, configuration) predictions and inner AUROCs (results/pre_curve/preds/*.json /
    *.npz); evaluation with pre_eval.unit_pairs / auc_point_boot exactly as scripts/pre_curve.py. Reproduction check:
    the same evaluation path on M3 recomputes points.csv.
C8  fixture-shift dose-response: results/rep/A3_fixture_shift.csv rows as stored.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review_controls_common as CC  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

RUN = CC.RUN


def section_C3():
    A6 = pd.read_csv(RUN / "results/rep/A6_gate.csv")
    M = pd.read_csv(RUN / "results/rep_decision/main.csv")
    rules = [("refuse if the one earlier attempt failed (1 of 1)", 1, 1), ("refuse if both of two failed (2 of 2)", 2, 2),
             ("at least 1 of 2 failed", 2, 1), ("at least 2 of 3 failed", 3, 2), ("at least 3 of 4 failed", 4, 3)]
    rows, out = [], []
    for lab, h, j in rules:
        r = A6[(A6.h == h) & (A6.j == j)].iloc[0]
        rows.append([lab, f"results/rep/A6_gate.csv h={h}, j={j}", int(r.n_inits), f"{int(r.eval_succ)} / {int(r.eval_fail)}",
                     f"{100 * r.sr_eval:.1f} [{100 * r.sr_eval_lo:.1f}, {100 * r.sr_eval_hi:.1f}]",
                     f"{100 * r.ft_eval:.1f} [{100 * r.ft_eval_lo:.1f}, {100 * r.ft_eval_hi:.1f}]",
                     f"{int(r.hist_succ)} / {int(r.hist_fail)}",
                     f"{100 * r.sr_charged:.1f} [{100 * r.sr_charged_lo:.1f}, {100 * r.sr_charged_hi:.1f}]",
                     f"{100 * r.ft_charged:.1f} [{100 * r.ft_charged_lo:.1f}, {100 * r.ft_charged_hi:.1f}]"])
        out.append(dict(rule=lab, source=f"results/rep/A6_gate.csv h={h} j={j}", inits=int(r.n_inits),
                        sr_eval=r.sr_eval, sr_eval_lo=r.sr_eval_lo, sr_eval_hi=r.sr_eval_hi, ft_eval=r.ft_eval,
                        ft_eval_lo=r.ft_eval_lo, ft_eval_hi=r.ft_eval_hi, sr_charged=r.sr_charged, sr_charged_lo=r.sr_charged_lo,
                        sr_charged_hi=r.sr_charged_hi, ft_charged=r.ft_charged, ft_charged_lo=r.ft_charged_lo,
                        ft_charged_hi=r.ft_charged_hi))
    for name, lab in [("R2_j2", "refuse if both of two failed (2 of 2)"), ("R2_j1", "at least 1 of 2 failed")]:
        for B in (0.10, 0.05):
            r = M[(M.rule == name) & (M.budget == B) & (M["mode"] == "perfold")].iloc[0]
            rows.append([lab, f"results/rep_decision/main.csv {name}, budget {B:g}, per-fold", 500,
                         f"{int(r.test_n_succ)} / {int(r.test_n_fail)}",
                         f"{100 * r.eval_lost:.1f} [{100 * r.eval_lost_init_lo:.1f}, {100 * r.eval_lost_init_hi:.1f}]",
                         f"{100 * r.eval_saved:.1f} [{100 * r.eval_saved_init_lo:.1f}, {100 * r.eval_saved_init_hi:.1f}]",
                         "697 / 303",
                         f"{100 * r.charged_lost:.1f} [{100 * r.charged_lost_init_lo:.1f}, {100 * r.charged_lost_init_hi:.1f}]",
                         f"{100 * r.charged_saved:.1f} [{100 * r.charged_saved_init_lo:.1f}, {100 * r.charged_saved_init_hi:.1f}]"])
            out.append(dict(rule=lab, source=f"results/rep_decision/main.csv {name} {B} perfold", inits=500,
                            sr_eval=r.eval_lost, sr_eval_lo=r.eval_lost_init_lo, sr_eval_hi=r.eval_lost_init_hi,
                            ft_eval=r.eval_saved, ft_eval_lo=r.eval_saved_init_lo, ft_eval_hi=r.eval_saved_init_hi,
                            sr_charged=r.charged_lost, sr_charged_lo=r.charged_lost_init_lo, sr_charged_hi=r.charged_lost_init_hi,
                            ft_charged=r.charged_saved, ft_charged_lo=r.charged_saved_init_lo, ft_charged_hi=r.charged_saved_init_hi))
    CC.write_csv(pd.DataFrame(out), "C3_gate_charged_uncharged")
    md = ["## C3. Charged and uncharged gate values side by side\n",
          "No new computation: exact rows of results/rep/A6_gate.csv (history = the first h of seeds 0, 2, 3, 4, 5; the "
          "rule applies to the remaining finished seeds; 'charged' = the h history attempts count as executed and never "
          "stopped: their successes join the success denominator, their failing time the failing-time denominator) and "
          "of results/rep_decision/main.csv (history = seeds 0, 2; decisions = seeds 3-5; R2 fixed j; charged as in A6). "
          "Cells: % [95 % bootstrap over scenes within task]. The paper draft (Section 7.4 / 8.1) quotes the evaluated "
          "values of the rules 1 of 1, 2 of 2 and 3 of 4.\n",
          CC.table(rows, ["rule", "source row", "scenes", "evaluated succ / fail", "successes refused % (evaluated)",
                          "failing time avoided % (evaluated)", "history succ / fail", "successes refused % (charged)",
                          "failing time avoided % (charged)"])]
    return "\n".join(md)


def inner_cv_curve():
    import pre_common as PC
    import pre_models as PM
    import pre_eval as PE
    import pre_curve as PCU
    D = PM.Data("main")
    folds = {}
    full = {}           # (config, model, R) -> scores
    meta = {}
    n_draws = None
    for R in PC.FOLD_SEEDS:
        fold = D.folds(R)
        folds[R] = fold[D.unit]
        for f in range(PC.N_FOLD):
            z = np.load(PCU.PRED / f"R{R}_f{f}.npz", allow_pickle=False)
            j = json.loads((PCU.PRED / f"R{R}_f{f}.json").read_text())
            n_draws = j["draws"]
            rows = z["rows"]
            assert list(z["keys"]) == list(np.array(D.df.key, dtype=str)[rows])
            meta[(R, f)] = j["info"]
            for k in z.files:
                if "__" not in k:
                    continue
                c, m = k.split("__")
                arr = full.setdefault((c, m, R), np.full(len(D.y), np.nan))
                arr[rows] = np.round(z[k], 10)
    models = [m for m, _, _ in PCU.MODELS]
    # inner-CV choice per (R, f, config) among the four curve models (ties: first in MODELS order, as max())
    chosen_count = {}
    for c in PCU.configs(n_draws):
        for R in PC.FOLD_SEEDS:
            arr = np.full(len(D.y), np.nan)
            for f in range(PC.N_FOLD):
                info = meta[(R, f)][c]["models"]
                best = max(models, key=lambda m: info[m]["inner"])
                chosen_count.setdefault(c, {}).setdefault(best, 0)
                chosen_count[c][best] += 1
                m_rows = folds[R] == f
                arr[m_rows] = full[(c, best, R)][m_rows]
            assert np.isfinite(arr).all()
            full[(c, "CV4", R)] = arr
    W, WT = PE.boot_weights(D.unit_task, PC.N_BOOT, 20261118)
    allrows = np.arange(len(D.y))
    groups = {}
    for c in PCU.configs(n_draws):
        for lab in PCU.point_label(c):
            groups.setdefault(lab[:2], []).append((c, lab[2]))
    pts = []
    for (curve, x), members in groups.items():
        for m in ["CV4", "M3"]:
            prs = [PE.unit_pairs(full[(c, m, R)], D.y, D.unit, D.task, folds[R], allrows) for c, _ in members for R in PC.FOLD_SEEDS]
            p, cii, cit, npairs = PE.auc_point_boot(prs, W, WT)
            cc = {}
            for c, _ in members:
                for k, v in chosen_count[c].items():
                    cc[k] = cc.get(k, 0) + v
            pts.append(dict(curve=curve, x=x, model=m, auroc=100 * p, init_lo=100 * cii[0], init_hi=100 * cii[1],
                            task_lo=100 * cit[0], task_hi=100 * cit[1], n_sets=len(prs),
                            chosen=json.dumps(cc) if m == "CV4" else ""))
    return pd.DataFrame(pts)


def section_C7():
    S4 = pd.read_csv(RUN / "results/perturb/S4_replicate_reference.csv")
    A2 = pd.read_csv(RUN / "results/rep/A2_reference_auroc.csv")
    PMx = pd.read_csv(RUN / "results/pre/main/metrics.csv")
    PMx = PMx[PMx.subset == "all"]
    P = pd.read_csv(RUN / "results/pre_curve/points.csv")
    md = ["## C7. Targets for the pre-execution predictor\n"]
    rows = []
    for lev in ["0 (re-run)", "0.1 mm", "1 mm", "3 mm", "10 mm", "ref: c1 seed 0 recording"]:
        r = [lev]
        for m in (1, 4):
            x = S4[(S4.level == lev) & (S4.m == m)].iloc[0]
            r.append(f"{100 * x.auroc:.1f} [{100 * x.init_lo:.1f}, {100 * x.init_hi:.1f}]")
        rows.append(r)
    for m in (1, 4):
        pass
    e1 = A2[A2.score == "E_m1"].iloc[0]
    e4 = A2[A2.score == "E_m4"].iloc[0]
    rows.append(["E (exact replicates, A2, all same-task pairs)", f"{100 * e1.auroc:.1f} [{100 * e1.init_lo:.1f}, {100 * e1.init_hi:.1f}]",
                 f"{100 * e4.auroc:.1f} [{100 * e4.init_lo:.1f}, {100 * e4.init_hi:.1f}]"])
    md.append("**Replicate reference** (score = failure fraction of m exact replicates with other noise: S4 = seeds 2-5 of "
              "the original scene scoring the campaign-4 episode at delta; A2 = m other replicates of E scoring an E "
              "episode). Same-task AUROC % [init], all same-task pairs, pair-weighted over tasks. Source: "
              "results/perturb/S4_replicate_reference.csv, results/rep/A2_reference_auroc.csv.\n")
    md.append(CC.table(rows, ["episodes scored", "m = 1", "m = 4"]))
    # predictors
    am = PMx[~PMx.model.isin(["M0"]) & ~PMx.model.str.startswith("SH")]
    best = am.loc[am.auroc.idxmax()]
    prow = []
    for lab, sel in [("best post-hoc model (max over all rows of section 1)", best)] + \
                    [(f"M6 (inner-CV choice of M1-M5), signal {s}", PMx[(PMx.model == "M6") & (PMx.signal == s)].iloc[0]) for s in "ab"] + \
                    [(f"M6t (M6 family, F-plan toggled), signal {s}", PMx[(PMx.model == "M6t") & (PMx.signal == s)].iloc[0]) for s in "ab"]:
        prow.append([lab, f"{sel.model} / {sel.signal}", f"{100 * sel.auroc:.1f} [{100 * sel.init_lo:.1f}, {100 * sel.init_hi:.1f}]",
                     f"{sel.n_pairs:.0f}"])
    for m in ["M1", "M2", "M3", "M3+plan"]:
        x = P[(P.curve == "N") & (P.x.astype(str) == "40") & (P.model == m)].iloc[0]
        x5 = P[(P.curve == "N") & (P.x.astype(str) == "5") & (P.model == m)].iloc[0]
        prow.append([f"learning curve end point N = 40 scenes (all replicates); N = 5 for scale", m,
                     f"{x.auroc:.1f} [{x.init_lo:.1f}, {x.init_hi:.1f}] (N = 5: {x5.auroc:.1f})", f"{x.n_pairs:.0f}"])
    md.append("\n**Pre-execution predictors** (results/pre/main/metrics.csv subset 'all', results/pre_curve/points.csv). "
              "Same-task AUROC on held-out scenes, pairs inside task x outer test fold (NOT the all-pairs pairing of the "
              "replicate rows above), mean over 5 fold seeds, [init]. 'Best post-hoc' is chosen on these test numbers.\n")
    md.append(CC.table(prow, ["row", "model / signal", "AUROC % [init]", "pairs per fold seed"]))
    md.append("\nSame pairing as the predictors (results/pre/summary.md section 3, copied): replicate reference m = 1 "
              "72.7 [68.1, 74.2]; failure fraction of ALL other available replicates 82.3 [74.9, 82.2] (as stored: the "
              "point estimate lies above its bootstrap interval).\n")
    # inner-CV curve
    C = inner_cv_curve()
    CC.write_csv(C, "C7_inner_cv_curve")
    chk = []
    for r in C[C.model == "M3"].itertuples():
        p = P[(P.curve == r.curve) & (P.x.astype(str) == str(r.x)) & (P.model == "M3")]
        if len(p):
            chk.append(abs(float(p.iloc[0].auroc) - r.auroc))
    md.append(f"\n**Learning curve of the inner-CV choice.** points.csv stores only per-model means, so the choice "
              f"cannot be made from it; the stored per-(fold seed, outer fold, configuration) predictions and inner "
              f"AUROCs (results/pre_curve/preds) allow it among the four curve models M1, M2, M3, M3+plan (M4 / M5 of "
              f"results/pre's M6 family were not part of the learning-curve runs, so this is NOT M6). Rule: per fold "
              f"seed x outer fold x configuration, the model with the highest inner-CV AUROC (ties: first of M1, M2, M3, "
              f"M3+plan); evaluated exactly as scripts/pre_curve.py. Reproduction: the same path recomputes M3 of "
              f"points.csv at {len(chk)} points, max |difference| {max(chk):.2e} AUROC points.\n")
    crow = []
    order = {"N": ["5", "10", "20", "30", "40"], "R": ["seed0", "1", "2", "3", "5", "all"], "EB": ["40x1", "20x2", "10x4", "8x5"]}
    for curve, xs in order.items():
        for x in xs:
            r = C[(C.curve == curve) & (C.x.astype(str) == x) & (C.model == "CV4")]
            if not len(r):
                continue
            r = r.iloc[0]
            pm = P[(P.curve == curve) & (P.x.astype(str) == x)]
            bestm = pm.loc[pm.auroc.idxmax()] if len(pm) else None
            crow.append([curve, x, f"{r.auroc:.1f} [{r.init_lo:.1f}, {r.init_hi:.1f}]",
                         f"{bestm.model} {bestm.auroc:.1f}" if bestm is not None else "-", r.chosen])
    md.append(CC.table(crow, ["curve", "point", "inner-CV choice AUROC % [init]", "best single model at the point (post hoc)",
                              "chosen model counts (fold seeds x folds x draws)"]))
    return "\n".join(md)


def section_C8():
    A3 = pd.read_csv(RUN / "results/rep/A3_fixture_shift.csv")
    rows = []
    for r in A3.itertuples():
        if r.group == "shifted" and (r.subset == "all" or r.subset.startswith("fixture shift tertile")) or \
                (r.group.startswith("control") and r.subset == "all"):
            rows.append([r.group, r.subset, r.n_inits, r.n_tasks, f"{100 * r.D1:.1f}", f"{100 * r.DE:.1f}",
                         f"{100 * r.d:+.1f}", f"[{100 * r.d_init_lo:+.1f}, {100 * r.d_init_hi:+.1f}]",
                         f"[{100 * r.d_task_lo:+.1f}, {100 * r.d_task_hi:+.1f}]"])
    md = ["## C8. Fixture-shift dose-response (as stored)\n",
          "Exact rows of results/rep/A3_fixture_shift.csv (A3 of results/rep/summary.md): per scene D1 = share of exact "
          "replicates whose outcome differs from the seed-1 (fixture-shifted) episode, DE = share of pairs of exact "
          "replicates with different outcomes; d = D1 - DE, mean over scenes, percentage points; 95 % bootstrap over "
          "scenes within task [init] and over tasks [task]. Tertiles of the largest fixture displacement of the scene. "
          "The csv holds the intervals, so nothing was recomputed.\n",
          CC.table(rows, ["group", "subset", "scenes", "tasks", "D1 %", "DE %", "excess d (points)", "[init]", "[task]"])]
    return "\n".join(md)


def main():
    CC.write_fragment("C3", section_C3())
    CC.write_fragment("C8", section_C8())
    CC.write_fragment("C7", section_C7())
    print("C3 / C7 / C8 done")


if __name__ == "__main__":
    main()
