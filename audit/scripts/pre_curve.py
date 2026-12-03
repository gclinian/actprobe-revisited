"""[exp-C5] Learning curves of the pre-execution failure predictors (LIBERO-10, main setting of results/pre).

  python scripts/pre_curve.py fit  --workers 4 [--draws 3]     (CPU; one job per (fold seed, outer fold))
  python scripts/pre_curve.py eval                              (metrics, bootstrap, summary.md)
  driver: bash scripts/pre_curve.sh

REUSED UNCHANGED (imported, not copied): scripts/pre_models.py  Data (episodes / features of results/pre), Data.folds
(outer folds), rows_set, training_rows (signals a and b), nested (inner-CV hyper-parameter selection + refit, grids,
same-task inner criterion), fam_M1 / fam_M2 / fam_M3 via nested; scripts/pre_eval.py  boot_weights (same seed
20261118, 2000 resamples, scenes within task), unit_pairs, auc_point_boot (same-task AUROC, ties 0.5, pairs inside task x
outer test fold, pair-weighted; mean over the prediction sets inside each bootstrap replicate). Nothing in results/pre
is modified; outputs go to results/pre_curve/ only.

Models: M1 (k-NN F-pose), M2 (LR F-pose), M3 (RBF KRR F-pose), M3+plan (RBF KRR F-pose + F-plan), exactly as
pre_models.nested(fam, plan).
Per fold seed R (0-4) and outer fold f: test rows = all evaluation episodes of the 10 test scenes per task (as in
results/pre); training rows = a configuration below. Inner CV (4 folds, inside every task): the training scenes keep
the order of the pipeline's inner permutation rng([R, task, f, 777]) and are dealt round-robin into 4 folds, so with
all 40 scenes the inner folds equal the pipeline's exactly; with n < 40 the subset is dealt the same way (balanced).
Random draws d = 0..D-1 (per (R, f)):
  scene permutation   rng([R, f, task, d, 101]).permutation(the 40 training scenes of the task, sorted)
                      curve N uses its first n scenes (nested subsets: N5 c N10 c N20 c N30 within a draw)
  replicate perm.     rng([R, f, unit, d, 202]).permutation(the unit's exact-replicate rows, sorted); curve R uses its
                      first r rows (r = 5 on a 6-replicate LIVING_ROOM scene = 5 random of 6)
Configurations:
  N{n}_d{d}   n in {5, 10, 20, 30}: first n scenes of the scene permutation, ALL replicates (signal b)
  N40         all 40 scenes, all replicates = pre_models.training_rows(signal b)  (= curve R point 'all')
  R{r}_d{d}   r in {1, 2, 3, 5}: all 40 scenes, first r rows of the replicate permutation (r = 1: one random replicate)
  Rs0         all 40 scenes, the seed-0 replicate = pre_models.training_rows(signal a)
  EB{n}x{r}_d{d}  equal budget (40 rollouts per task): 20x2, 10x4, 8x5 = first n scenes of the scene permutation x
              first r rows of the replicate permutation of each; 40x1 = R1_d{d} (same rows, not refitted)
Out: results/pre_curve/preds/R{R}_f{f}.npz (+ .json: chosen configurations, inner AUROC, training rows),
     results/pre_curve/{points.csv, draws.csv, equal_budget_diffs.csv, repro_check.csv, summary.md}
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pre_common as PC  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import pre_models as M  # noqa: E402
import pre_eval as E  # noqa: E402

OUT = PC.RUN / "results/pre_curve"
PRED = OUT / "preds"
MODELS = [("M1", "M1", False), ("M2", "M2", False), ("M3", "M3", False), ("M3+plan", "M3", True)]
N_GRID = [5, 10, 20, 30]
R_GRID = [1, 2, 3, 5]
EB_GRID = [(20, 2), (10, 4), (8, 5)]
N_TRAIN = 40

_D = None


def _init():
    global _D
    _D = M.Data("main")


def configs(n_draws):
    c = [f"N{n}_d{d}" for n in N_GRID for d in range(n_draws)] + ["N40"]
    c += [f"R{r}_d{d}" for r in R_GRID for d in range(n_draws)] + ["Rs0"]
    c += [f"EB{n}x{r}_d{d}" for n, r in EB_GRID for d in range(n_draws)]
    return c


def job(args):
    R, f, n_draws = args
    D = _D
    t0 = time.time()
    fold = D.folds(R)
    test_units = np.flatnonzero(fold == f)
    train_units = np.flatnonzero(fold != f)
    te = M.rows_set(D, np.flatnonzero(np.isin(D.unit, test_units)))
    # pipeline inner permutation order of the training scenes of every task
    inner_order = {}
    for t in range(len(D.tasks)):
        us = np.array([u for u in train_units if D.unit_task[u] == t])
        assert len(us) == N_TRAIN
        perm = np.random.default_rng([R, t, f, 777]).permutation(len(us))
        inner_order[t] = us[perm]
    # rows of every unit (sorted)
    unit_rows = {u: np.flatnonzero(D.unit == u) for u in train_units}
    # random scene / replicate permutations per draw
    scene_perm = {d: {t: np.random.default_rng([R, f, t, d, 101]).permutation(
        np.sort(np.array([u for u in train_units if D.unit_task[u] == t]))) for t in range(len(D.tasks))}
        for d in range(n_draws)}
    rep_perm = {d: {u: np.random.default_rng([R, f, int(u), d, 202]).permutation(unit_rows[u]) for u in train_units}
                for d in range(n_draws)}

    def build(n=None, r=None, d=None, signal=None):
        """-> (training rows set, inner fold array over units)."""
        if signal is not None:                      # pipeline training_rows (a = seed 0, b = all replicates)
            tr = M.training_rows(D, train_units, signal)
            units = {t: inner_order[t] for t in inner_order}
        else:
            units, rows = {}, []
            for t in range(len(D.tasks)):
                chosen = set(scene_perm[d][t][:n].tolist()) if n is not None else set(inner_order[t].tolist())
                units[t] = np.array([u for u in inner_order[t] if u in chosen])      # pipeline inner order kept
                for u in units[t]:
                    rows += list(unit_rows[u] if r is None else rep_perm[d][u][:r])
            tr = M.rows_set(D, np.sort(np.array(rows)))
        inner = np.full(len(D.units), -1)
        for t, us in units.items():
            inner[us] = np.arange(len(us)) % PC.N_INNER
        assert not set(tr["unit"]) & set(test_units), "test unit in training"
        assert set(tr["unit"]) <= set(np.flatnonzero(inner >= 0))
        assert (inner[test_units] == -1).all()
        return tr, inner

    out, info = {}, {}
    for c in configs(n_draws):
        if c == "N40":
            tr, inner = build(signal="b")
        elif c == "Rs0":
            tr, inner = build(signal="a")
        else:
            d = int(c.split("_d")[1])
            head = c.split("_d")[0]
            if head.startswith("EB"):
                n, r = (int(x) for x in head[2:].split("x"))
                tr, inner = build(n=n, r=r, d=d)
            elif head.startswith("N"):
                tr, inner = build(n=int(head[1:]), d=d)
            else:
                tr, inner = build(r=int(head[1:]), d=d)
        # bookkeeping: scenes / rows per task
        nsc = [len(np.unique(tr["unit"][tr["task"] == t])) for t in range(len(D.tasks))]
        nrw = [int((tr["task"] == t).sum()) for t in range(len(D.tasks))]
        info[c] = dict(scenes_per_task=nsc, rows_per_task=nrw, n_rows=int(len(tr["rows"])),
                       n_fail=int(tr["y"].sum()), models={})
        for name, fam, plan in MODELS:
            res = M.nested(D, fam, plan, tr, te, inner)
            out[f"{c}__{name}"] = res["score"]
            info[c]["models"][name] = dict(cfg=res["cfg"], inner=res["inner"])
    PRED.mkdir(parents=True, exist_ok=True)
    tmp = PRED / f"R{R}_f{f}.tmp.npz"
    np.savez(tmp, rows=te["rows"], keys=np.array(D.df.key, dtype=str)[te["rows"]], **out)
    tmp.replace(PRED / f"R{R}_f{f}.npz")
    PC.atomic_write_text(PRED / f"R{R}_f{f}.json", json.dumps(dict(R=R, f=f, draws=n_draws, info=info,
                                                                  seconds=time.time() - t0), indent=1))
    print(f"[{time.strftime('%H:%M:%S')}] R={R} f={f} done ({time.time() - t0:.0f}s)", flush=True)
    return R, f


def fit(a):
    jobs = [(R, f, a.draws) for R in PC.FOLD_SEEDS for f in range(PC.N_FOLD)
            if a.force or not (PRED / f"R{R}_f{f}.npz").exists()]
    print(f"[{time.strftime('%H:%M:%S')}] {len(jobs)} jobs, {a.workers} workers, draws {a.draws}", flush=True)
    with Pool(a.workers, initializer=_init) as p:
        for _ in p.imap_unordered(job, jobs):
            pass


# ------------------------------------------------------------------------------------------------ eval
def point_label(c):
    """config -> (curve, x, draw)."""
    if c == "N40":
        return [("N", "40", 0), ("R", "all", 0)]
    if c == "Rs0":
        return [("R", "seed0", 0)]
    head, d = c.split("_d")
    d = int(d)
    if head.startswith("EB"):
        return [("EB", head[2:], d)]
    if head.startswith("N"):
        return [("N", head[1:], d)]
    lab = [("R", head[1:], d)]
    if head == "R1":
        lab.append(("EB", "40x1", d))
    return lab


def evaluate(a):
    t0 = time.time()
    D = M.Data("main")
    n_draws = None
    full = {}          # (config, model, R) -> score over all rows
    folds = {}
    meta = {}
    for R in PC.FOLD_SEEDS:
        fold = D.folds(R)
        folds[R] = fold[D.unit]
        for f in range(PC.N_FOLD):
            z = np.load(PRED / f"R{R}_f{f}.npz", allow_pickle=False)
            j = json.loads((PRED / f"R{R}_f{f}.json").read_text())
            n_draws = j["draws"] if n_draws is None else n_draws
            assert j["draws"] == n_draws
            rows = z["rows"]
            assert list(z["keys"]) == list(np.array(D.df.key, dtype=str)[rows])
            assert (folds[R][rows] == f).all()
            meta[(R, f)] = j["info"]
            for k in z.files:
                if "__" not in k:
                    continue
                c, m = k.split("__")
                arr = full.setdefault((c, m, R), np.full(len(D.y), np.nan))
                arr[rows] = np.round(z[k], 10)
    for k, v in full.items():
        assert np.isfinite(v).all(), k
    W, WT = E.boot_weights(D.unit_task, PC.N_BOOT, 20261118)        # identical to pre_eval
    allrows = np.arange(len(D.y))
    pair_cache = {}

    def pairs(c, m, R):
        if (c, m, R) not in pair_cache:
            pair_cache[(c, m, R)] = E.unit_pairs(full[(c, m, R)], D.y, D.unit, D.task, folds[R], allrows)
        return pair_cache[(c, m, R)]

    groups = {}
    for c in configs(n_draws):
        for lab in point_label(c):
            groups.setdefault(lab[:2], []).append((c, lab[2]))
    pts, draws, boots = [], [], {}
    for (curve, x), members in groups.items():
        for m, _, _ in MODELS:
            prs, dl = [], {}
            for c, d in members:
                for R in PC.FOLD_SEEDS:
                    pr = pairs(c, m, R)
                    prs.append(pr)
                    dl.setdefault(d, []).append(pr[2].sum() / pr[3].sum())
            p, cii, cit, npairs = E.auc_point_boot(prs, W, WT)
            boots[(curve, x, m)] = E.auc_point_boot.last[0]
            dm = np.array([np.mean(v) for _, v in sorted(dl.items())])
            for d, v in sorted(dl.items()):
                draws.append(dict(curve=curve, x=x, model=m, draw=d, auroc=100 * np.mean(v),
                                  auroc_per_fold_seed=";".join(f"{100 * q:.3f}" for q in v)))
            cfgs = [cc for cc, _ in members]
            info0 = [meta[(R, f)][cc] for cc in cfgs for R in PC.FOLD_SEEDS for f in range(PC.N_FOLD)]
            cfgc = {}
            for i in info0:
                s = json.dumps(i["models"][m]["cfg"], sort_keys=True)
                cfgc[s] = cfgc.get(s, 0) + 1
            pts.append(dict(curve=curve, x=x, model=m, n_draws=len(dm), n_sets=len(prs), auroc=100 * p,
                            sd_draws=100 * float(np.std(dm, ddof=1)) if len(dm) > 1 else np.nan,
                            init_lo=100 * cii[0], init_hi=100 * cii[1], task_lo=100 * cit[0], task_hi=100 * cit[1],
                            n_pairs=npairs,
                            train_rows_per_task_mean=float(np.mean([np.mean(i["rows_per_task"]) for i in info0])),
                            train_scenes_per_task=float(np.mean([np.mean(i["scenes_per_task"]) for i in info0])),
                            inner_auroc_mean=100 * float(np.mean([i["models"][m]["inner"] for i in info0])),
                            cfg_counts=json.dumps(dict(sorted(cfgc.items(), key=lambda kv: -kv[1])))))
    P = pd.DataFrame(pts)
    OUT.mkdir(parents=True, exist_ok=True)
    P.to_csv(OUT / "points.csv", index=False)
    pd.DataFrame(draws).to_csv(OUT / "draws.csv", index=False)
    # equal budget: paired differences vs 40x1 (same bootstrap weights)
    eb = []
    for m, _, _ in MODELS:
        for x in ["20x2", "10x4", "8x5"]:
            dd = boots[("EB", x, m)] - boots[("EB", "40x1", m)]
            pt = P[(P.curve == "EB") & (P.x == x) & (P.model == m)].auroc.iloc[0] - \
                P[(P.curve == "EB") & (P.x == "40x1") & (P.model == m)].auroc.iloc[0]
            eb.append(dict(model=m, comparison=f"{x} - 40x1", diff=pt, lo=100 * PC.ci(dd)[0], hi=100 * PC.ci(dd)[1]))
    EBD = pd.DataFrame(eb)
    EBD.to_csv(OUT / "equal_budget_diffs.csv", index=False)
    # reproduction check vs results/pre (metrics.csv + raw predictions)
    ref = pd.read_csv(PC.OUT / "main" / "metrics.csv")
    rc = []
    for (curve, x, sig) in [("N", "40", "b"), ("R", "seed0", "a")]:
        c = "N40" if sig == "b" else "Rs0"
        for m, _, _ in MODELS:
            r = ref[(ref.subset == "all") & (ref.signal == sig) & (ref.model == m)].iloc[0]
            q = P[(P.curve == curve) & (P.x == x) & (P.model == m)].iloc[0]
            mx = 0.0
            for R in PC.FOLD_SEEDS:
                z = np.load(PC.OUT / "main" / f"preds_seed{R}.npz", allow_pickle=False)
                assert list(z["keys"]) == list(D.df.key)
                mx = max(mx, float(np.max(np.abs(np.round(z[f"pred__{sig}__{m}"], 10) - full[(c, m, R)]))))
            rc.append(dict(point=f"{curve}={x}", signal=sig, model=m, pipeline_auroc=100 * r.auroc,
                           curve_auroc=q.auroc, diff=q.auroc - 100 * r.auroc, pipeline_init_lo=100 * r.init_lo,
                           pipeline_init_hi=100 * r.init_hi, curve_init_lo=q.init_lo, curve_init_hi=q.init_hi,
                           pipeline_pairs=r.n_pairs, curve_pairs=q.n_pairs, max_abs_pred_diff=mx))
    RC = pd.DataFrame(rc)
    RC.to_csv(OUT / "repro_check.csv", index=False)
    secs = [json.loads((PRED / f"R{R}_f{f}.json").read_text())["seconds"] for R in PC.FOLD_SEEDS
            for f in range(PC.N_FOLD)]
    write_summary(P, EBD, RC, n_draws, secs, D)
    print(f"[{time.strftime('%H:%M:%S')}] eval done ({time.time() - t0:.0f}s)", flush=True)


def write_summary(P, EBD, RC, n_draws, secs, D):
    ref74 = pd.read_csv(PC.REP / "A2_reference_auroc.csv").set_index("score").loc["E_m1", "auroc"] * 100

    def cell(r, ci=True):
        s = f"**{r.auroc:.1f}**"
        if np.isfinite(r.sd_draws):
            s += f" (sd {r.sd_draws:.1f})"
        if ci:
            s += f" [{r.init_lo:.1f}, {r.init_hi:.1f}]"
        return s

    def table(curve, xs, xlab):
        rows = []
        for m, _, _ in MODELS:
            rr = [m]
            for x in xs:
                r = P[(P.curve == curve) & (P.x == x) & (P.model == m)].iloc[0]
                rr.append(cell(r))
            rows.append(rr)
        return PC.fmt_table(rows, ["model"] + xlab)

    def detail(curve, xs):
        rows = []
        for x in xs:
            for m, _, _ in MODELS:
                r = P[(P.curve == curve) & (P.x == x) & (P.model == m)].iloc[0]
                rows.append([x, m, f"{r.auroc:.1f}", "-" if not np.isfinite(r.sd_draws) else f"{r.sd_draws:.2f}",
                             f"[{r.init_lo:.1f}, {r.init_hi:.1f}]", f"[{r.task_lo:.1f}, {r.task_hi:.1f}]",
                             f"{r.n_pairs:.0f}", int(r.n_draws), f"{r.train_scenes_per_task:.0f}",
                             f"{r.train_rows_per_task_mean:.1f}", f"{r.inner_auroc_mean:.1f}", r.cfg_counts])
        return PC.fmt_table(rows, ["point", "model", "AUROC", "sd over draws", "[init]", "[task]", "pairs / set",
                                   "draws", "train scenes / task", "train rows / task", "mean inner AUROC",
                                   "chosen configs (count over fold seeds x folds x draws)"])

    s = ["# Learning curves of the pre-execution failure predictors (LIBERO-10, main setting of results/pre)\n",
         f"Built {time.strftime('%Y-%m-%d %H:%M')} by `bash scripts/pre_curve.sh` (scripts/pre_curve.py; CPU only). "
         "All numbers are same-task AUROC in % on the held-out scenes of results/pre section 1 (pairs inside task x "
         "outer test fold, ties 0.5, pair-weighted; same 2,750 test episodes, same outer folds, fold seeds 0-4). "
         f"Point = mean over 5 fold seeds x {n_draws} random draws (1 'draw' for the deterministic points 40 / all / "
         "seed 0); sd = sd (ddof 1) over the draws of the fold-seed-mean AUROC; [init] / [task] = 95 % bootstrap "
         "(2000; scenes within task / tasks; pre_eval weights, seed 20261118) of the mean over all fold-seed x draw "
         "prediction sets. Pairs / set = test pairs per prediction set (identical for every point).\n",
         "Reused, imported unchanged: pre_models.Data / folds / rows_set / training_rows / nested (grids and inner-CV "
         "criterion of results/pre) and pre_eval.boot_weights / unit_pairs / auc_point_boot. Inner CV: the "
         "configuration's training scenes in the pipeline's inner order, dealt into 4 folds (n = 40: identical to the "
         "pipeline). Random subsets are nested within a draw (the n = 5 scenes are among the n = 10, ...); random "
         "replicate subsets likewise (r = 1 rows among r = 2 rows, ...); equal-budget configurations reuse the same "
         "permutations (40 x 1 = curve R r = 1 of the same draw, not refitted).\n",
         f"Replicate reference (one other rollout of the same scene, results/rep/A2_reference_auroc.csv E_m1): "
         f"{ref74:.1f}.\n"]
    s.append("## 0. Reproduction check (n = 40 / r = all vs results/pre signal b; r = 'seed 0' vs signal a)\n")
    rows = [[r.point, r.signal, r.model, f"{r.pipeline_auroc:.2f}", f"{r.curve_auroc:.2f}", f"{r.diff:+.3f}",
             f"[{r.pipeline_init_lo:.1f}, {r.pipeline_init_hi:.1f}]", f"[{r.curve_init_lo:.1f}, {r.curve_init_hi:.1f}]",
             f"{r.pipeline_pairs:.0f} / {r.curve_pairs:.0f}", f"{r.max_abs_pred_diff:.1e}"] for r in RC.itertuples()]
    s.append(PC.fmt_table(rows, ["point", "pipeline signal", "model", "results/pre AUROC", "this run", "diff",
                                 "results/pre [init]", "this run [init]", "pairs (pre / this)",
                                 "max |pred diff| over 2,750 rows x 5 seeds"]))
    ok = (RC["diff"].abs() < 0.3).all()
    s.append(f"\nAll within 0.3 points: {'yes' if ok else 'NO'}; exact (max |diff| < 1e-9 in predictions): "
             f"{'yes' if (RC.max_abs_pred_diff < 1e-9).all() else 'no'}.\n")
    s.append("## 1. Curve N: number of training scenes per task (all replicates of the chosen scenes = signal b)\n")
    s.append("Cells: AUROC (sd over draws) [init].\n")
    s.append(table("N", ["5", "10", "20", "30", "40"], ["n = 5", "n = 10", "n = 20", "n = 30", "n = 40 (all)"]))
    s.append("\n## 2. Curve R: replicates per training scene (all 40 training scenes per task)\n")
    s.append("r = 1: one random replicate per scene; 'seed 0' = the pipeline's signal a; r = 5 on the five "
             "6-replicate LIVING_ROOM tasks = 5 random of 6 (= all on the other 5 tasks); all = 5-6 = signal b.\n")
    s.append(table("R", ["seed0", "1", "2", "3", "5", "all"],
                   ["seed 0 (signal a)", "r = 1", "r = 2", "r = 3", "r = 5", "all (signal b)"]))
    s.append("\n## 3. Equal budget: 40 training rollouts per task\n")
    s.append("40 x 1 = the curve-R r = 1 point (same fits). Cells: AUROC (sd over draws) [init].\n")
    s.append(table("EB", ["40x1", "20x2", "10x4", "8x5"], ["40 scenes x 1", "20 x 2", "10 x 4", "8 x 5"]))
    s.append("\nPaired differences to 40 x 1 (same bootstrap weights, points of AUROC):\n")
    rows = [[r.model, r.comparison, f"{r.diff:+.1f}", f"[{r.lo:+.1f}, {r.hi:+.1f}]"] for r in EBD.itertuples()]
    s.append(PC.fmt_table(rows, ["model", "comparison", "diff", "95 % [init]"]))
    s.append("\n## 4. Details (every point)\n")
    for curve, xs, title in [("N", ["5", "10", "20", "30", "40"], "Curve N"),
                             ("R", ["seed0", "1", "2", "3", "5", "all"], "Curve R"),
                             ("EB", ["40x1", "20x2", "10x4", "8x5"], "Equal budget")]:
        s.append(f"\n{title}:\n")
        s.append(detail(curve, xs))
    s.append("\nNote on the inner CV at small n: with n = 5 scenes per task the 4 inner folds hold 2 / 1 / 1 / 1 "
             "scenes; inner pairs are formed inside task x inner fold, so a fold with one scene contributes only "
             "replicate pairs of that scene, which are ties (0.5) for F-pose-only models (M1-M3) and informative only "
             "for M3+plan. The selection is therefore driven by the 2-scene fold for M1-M3 at n = 5 (ties broken "
             "towards the first grid entry by argmax). M1 at n = 5 is degenerate: an inner training set has 3-4 scenes, "
             "so k >= 3 nearest scenes give (nearly) the same score to every inner held-out scene; all grid entries "
             "then tie and k = 3 (first entry) is chosen (see the configuration counts in section 4; mean inner AUROC "
             "listed there).\n")
    s.append(f"\n## Runtime\n\nFit: {len(secs)} jobs (fold seed x outer fold), per job {np.min(secs):.0f}-"
             f"{np.max(secs):.0f} s (sum {np.sum(secs) / 60:.1f} CPU-min), 4 worker processes.\n")
    s.append("\n## Files\n\n- results/pre_curve/points.csv (every point: AUROC, sd, intervals, pairs, configs), "
             "draws.csv (per draw, per fold seed), equal_budget_diffs.csv, repro_check.csv, preds/R*_f*.npz/.json "
             "(test scores per configuration and model; chosen hyper-parameters).\n"
             "- Figure: paper/figures/fig17_pre_curve.{pdf,png} (scripts/fig_pre_curve.py), values "
             "paper/figures/data/fig17_pre_curve_values.csv.\n")
    PC.atomic_write_text(OUT / "summary.md", "\n".join(s))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["fit", "eval"])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--draws", type=int, default=3)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", default="", help="(testing) R:f")
    a = ap.parse_args()
    assert a.workers <= 4
    if a.step == "fit":
        if a.only:
            _init()
            R, f = (int(x) for x in a.only.split(":"))
            job((R, f, a.draws))
        else:
            fit(a)
    else:
        evaluate(a)


if __name__ == "__main__":
    main()
