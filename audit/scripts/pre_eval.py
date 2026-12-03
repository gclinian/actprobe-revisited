"""[exp-C4] Step 3: metrics of the pre-execution predictors on held-out initial states (+ bootstrap).

  python scripts/pre_eval.py --setting main|c1

Reads results/pre/<setting>/preds_seed{0..4}.npz (pre_models.py). For every training signal (a / b) and model:
  same-task AUROC  pairs (failure, success) inside one task AND one outer test fold, ties 0.5, pair-weighted over tasks,
                   computed per fold seed and averaged over the 5 fold seeds. 95 % bootstrap (2000) over initial states
                   within task [init] and over tasks [task]; the same resampling weights are applied to every fold seed
                   and the seed mean is taken inside every bootstrap replicate.
  within-init AUROC  only pairs of one initial state (failure vs success replicate of the same scene); 50 for models
                   whose features are identical across replicates (F-pose / F-hidden only).
  Spearman         inside task and outer test fold (same blocks as the AUROC pairs), between the unit's mean test score
                   and its held-out failure fraction (units with >= 2 evaluation episodes; blocks with < 3 such units or
                   constant fraction / score skipped); mean over blocks weighted by units; per fold seed, then
                   averaged; bootstrap over units within block.
  start gate       refuse if score >= threshold (threshold chosen on the inner OOF scores of the training units for <= 10 %
                   / <= 5 % refused training successes); refused successes % of test successes and failing-attempt time
                   avoided % = sum of T over refused failures / sum of T over all failures (every failure runs to the
                   suite's step limit, so a refused failure saves the whole limit); per fold seed, averaged.
  reference (main) replicate reference m = 1 (expected AUROC over the choice of one other replicate, exact) and the
                   failure fraction of ALL other replicates, both with the same task x fold pairing, on units with >= 2
                   replicates, next to every model on the same subset.
Subsets: main = all 10 tasks; c1 = all 40 tasks, exact-twin tasks (15), shifted tasks (25), and per suite.
Out: results/pre/<setting>/metrics.csv, per_task.csv, gate.csv, eval_meta.json
"""
from __future__ import annotations

import argparse
import json
import warnings
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pre_common as PC  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import rankdata  # noqa: E402

warnings.filterwarnings("ignore", category=RuntimeWarning)

import pre_models as M  # noqa: E402  (Data, same_task_auc; importing has no side effects)


def boot_weights(unit_task, n_boot, seed):
    rng = np.random.default_rng(seed)
    G = len(unit_task)
    W = np.zeros((n_boot, G))
    for t in np.unique(unit_task):
        idx = np.flatnonzero(unit_task == t)
        W[:, idx] = rng.multinomial(len(idx), np.full(len(idx), 1 / len(idx)), size=n_boot)
    tasks = np.unique(unit_task)
    mt = rng.multinomial(len(tasks), np.full(len(tasks), 1 / len(tasks)), size=n_boot).astype(float)
    tix = {t: i for i, t in enumerate(tasks)}
    WT = mt[:, [tix[t] for t in unit_task]]
    return W, WT


def unit_pairs(score, y, unit, task, block, rows):
    """Aggregate failure x success pairs inside (task, block) to unit pairs: arrays ui, uj, conc, npairs."""
    ui, uj, cc, pp = [], [], [], []
    key = task[rows].astype(np.int64) * 1000 + block[rows].astype(np.int64)
    for k in np.unique(key):
        r = rows[key == k]
        f, s = r[y[r] > 0.5], r[y[r] < 0.5]
        if not len(f) or not len(s):
            continue
        c = (score[f][:, None] > score[s][None, :]) + 0.5 * (score[f][:, None] == score[s][None, :])
        uf, us = unit[f], unit[s]
        a, ia = np.unique(uf, return_inverse=True)
        b, ib = np.unique(us, return_inverse=True)
        C = np.zeros((len(a), len(b)))
        P = np.zeros((len(a), len(b)))
        np.add.at(C, (ia[:, None], ib[None, :]), c)
        np.add.at(P, (ia[:, None], ib[None, :]), 1.0)
        I, J = np.nonzero(P)
        ui.append(a[I])
        uj.append(b[J])
        cc.append(C[I, J])
        pp.append(P[I, J])
    if not ui:
        return None
    return np.concatenate(ui), np.concatenate(uj), np.concatenate(cc), np.concatenate(pp)


def _wsum(Wa, Wb, ui, uj, v, chunk=4000):
    out = np.zeros(Wa.shape[0])
    for lo in range(0, len(ui), chunk):
        sl = slice(lo, lo + chunk)
        w = Wa[:, ui[sl]] if Wb is None else Wa[:, ui[sl]] * Wb[:, uj[sl]]
        out += w @ v[sl]
    return out


def auc_point_boot(pairs_by_seed, W, WT):
    pts, bi, bt = [], [], []
    for pr in pairs_by_seed:
        if pr is None:
            continue
        ui, uj, c, p = pr
        pts.append(c.sum() / p.sum())
        num, den = _wsum(W, W, ui, uj, c), _wsum(W, W, ui, uj, p)
        bi.append(np.where(den > 0, num / np.where(den > 0, den, 1), np.nan))
        num, den = _wsum(WT, None, ui, uj, c), _wsum(WT, None, ui, uj, p)
        bt.append(np.where(den > 0, num / np.where(den > 0, den, 1), np.nan))
    if not pts:
        auc_point_boot.last = (np.full(W.shape[0], np.nan), np.full(W.shape[0], np.nan))
        return np.nan, (np.nan, np.nan), (np.nan, np.nan), 0
    npairs = float(np.mean([pr[3].sum() for pr in pairs_by_seed if pr is not None]))
    auc_point_boot.last = (np.mean(bi, 0), np.mean(bt, 0))   # bootstrap replicates (seed mean) for differences
    return float(np.mean(pts)), PC.ci(np.mean(bi, 0)), PC.ci(np.mean(bt, 0)), npairs


def within_init_pairs(score, y, unit_rows, units):
    """Pairs of one initial state only (failure vs success replicate of the same scene), as unit pairs (u, u)."""
    ui, cc, pp = [], [], []
    for u in units:
        r = unit_rows[u]
        f, s = r[y[r] > 0.5], r[y[r] < 0.5]
        if len(f) and len(s):
            ui.append(u)
            cc.append(((score[f][:, None] > score[s][None, :]) + 0.5 * (score[f][:, None] == score[s][None, :])).sum())
            pp.append(len(f) * len(s))
    if not ui:
        return None
    ui = np.array(ui)
    return ui, ui, np.array(cc, float), np.array(pp, float)


def snap(x, tol=1e-9):
    """Merge values closer than tol (means of identical scores can differ by ~1e-17; rounding alone can split them at a
    rounding boundary)."""
    x = np.asarray(x, float)
    if not len(x):
        return x
    o = np.argsort(x, kind="stable")
    out = x.copy()
    for a, b in zip(o[:-1], o[1:]):
        if x[b] - out[a] < tol:
            out[b] = out[a]
    return out


def spearman_unit(D, score, rows, n_boot, rng, fold):
    """Mean score and failure fraction per unit (units with >= 2 rows), Spearman inside one task AND one outer test fold
    (the same blocks as the AUROC pairs: scores of different folds come from different training sets and carry a
    leave-fold-out offset), weighted mean over blocks (weights = units); bootstrap over units within block."""
    G = len(D.units)
    fu = np.full(G, -1)
    fu[D.unit[rows]] = fold[rows]
    cnt = np.bincount(D.unit[rows], minlength=G)
    ssum = np.bincount(D.unit[rows], weights=score[rows], minlength=G)
    fsum = np.bincount(D.unit[rows], weights=D.y[rows], minlength=G)
    rho_t, w_t, boots = [], [], []
    for t, fb in sorted({(int(D.task[r]), int(fold[r])) for r in rows}):
        ut = np.flatnonzero((D.unit_task == t) & (fu == fb) & (cnt >= 2))
        xs, ys = snap(ssum[ut] / cnt[ut]), fsum[ut] / cnt[ut]
        if len(xs) < 3 or np.ptp(ys) == 0 or np.ptp(xs) == 0:
            continue
        rx, ry = rankdata(xs), rankdata(ys)
        rho_t.append(np.corrcoef(rx, ry)[0, 1])
        w_t.append(len(xs))
        idx = rng.integers(0, len(xs), size=(n_boot, len(xs)))
        bx, by = rankdata(xs[idx], axis=1), rankdata(ys[idx], axis=1)
        bx = bx - bx.mean(1, keepdims=True)
        by = by - by.mean(1, keepdims=True)
        den = np.sqrt((bx ** 2).sum(1) * (by ** 2).sum(1))
        boots.append(np.where(den > 0, (bx * by).sum(1) / np.where(den > 0, den, 1), np.nan))
    if not rho_t:
        return np.nan, np.full(n_boot, np.nan), 0, 0
    w = np.array(w_t, float)
    B = np.array(boots)                                      # (tasks, n_boot)
    ok = np.isfinite(B)
    bmean = (np.where(ok, B, 0) * w[:, None]).sum(0) / np.maximum((ok * w[:, None]).sum(0), 1e-12)
    return float(np.sum(np.array(rho_t) * w) / w.sum()), bmean, int(w.sum()), len(rho_t)


def ref_scores(D, rows):
    """Replicate reference on units with >= 2 rows: m=1 expected concordance needs pairwise handling -> return the
    per-row q (probability that ONE random other replicate failed) and the fraction of ALL other replicates."""
    q = np.full(len(D.y), np.nan)
    for u in np.unique(D.unit[rows]):
        r = rows[D.unit[rows] == u]
        n = len(r)
        if n < 2:
            continue
        k = D.y[r].sum()
        q[r] = (k - D.y[r]) / (n - 1)
    return q


def ref_m1_pairs(D, q, block, rows):
    """Exact expected same-task AUROC of the m = 1 reference (independent draw per episode)."""
    ui, uj, cc, pp = [], [], [], []
    key = D.task[rows].astype(np.int64) * 1000 + block[rows].astype(np.int64)
    for k in np.unique(key):
        r = rows[key == k]
        f, s = r[D.y[r] > 0.5], r[D.y[r] < 0.5]
        if not len(f) or not len(s):
            continue
        qf, qs = q[f][:, None], q[s][None, :]
        c = qf * (1 - qs) + 0.5 * (qf * qs + (1 - qf) * (1 - qs))
        for a in range(len(f)):
            ui += [D.unit[f[a]]] * len(s)
            uj += list(D.unit[s])
            cc += list(c[a])
            pp += [1.0] * len(s)
    return np.array(ui), np.array(uj), np.array(cc), np.array(pp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--setting", required=True, choices=["main", "c1"])
    ap.add_argument("--seeds", default=",".join(str(r) for r in PC.FOLD_SEEDS), help="(testing only)")
    ap.add_argument("--out-suffix", default="", help="(testing only)")
    a = ap.parse_args()
    seeds = [int(x) for x in a.seeds.split(",")]
    t0 = time.time()
    D = M.Data(a.setting)
    od = PC.OUT / a.setting
    Z = []
    for R in seeds:
        z = np.load(od / f"preds_seed{R}.npz", allow_pickle=False)
        assert list(z["keys"]) == list(D.df.key), "prediction rows do not match the current episode table"
        Z.append({k: (np.round(z[k], 10) if k.startswith("pred__") else z[k]) for k in z.files})
    variants = sorted({k.split("__")[2] for k in Z[0] if k.startswith("pred__")},
                      key=lambda v: (v.startswith("SH_"), v.startswith("M6"), v))
    W, WT = boot_weights(D.unit_task, PC.N_BOOT, 20261118)
    rng = np.random.default_rng(7)
    exact_task = {t: int(D.df.exact_twin[D.df.task == t].iloc[0]) for t in D.tasks}
    bench_of = {t: D.df.bench[D.df.task == t].iloc[0] for t in D.tasks}
    subsets = {"all": D.tasks}
    if a.setting == "c1":
        subsets["exact_twin_tasks"] = [t for t in D.tasks if exact_task[t]]
        subsets["shifted_tasks"] = [t for t in D.tasks if not exact_task[t]]
        for b in sorted(set(bench_of.values())):
            subsets[b] = [t for t in D.tasks if bench_of[t] == b]
    nrep = D.df.groupby(["task", "init"]).size()
    rows_ge2 = np.flatnonzero(nrep.loc[list(zip(D.df.task, D.df.init))].values >= 2)
    T = D.df["T"].values.astype(float)
    order = np.argsort(D.unit, kind="stable")
    bounds = np.searchsorted(D.unit[order], np.arange(len(D.units) + 1))
    unit_rows = [order[bounds[u]:bounds[u + 1]] for u in range(len(D.units))]
    out, per_task, gate = [], [], []
    boots = {}
    for sub, tl in subsets.items():
        tset = {D.tix[t] for t in tl}
        rows = np.flatnonzero(np.isin(D.task, list(tset)))
        r2 = np.intersect1d(rows, rows_ge2)
        for s in "ab":
            for v in variants:
                pr = [unit_pairs(z[f"pred__{s}__{v}"], D.y, D.unit, D.task, z["fold"], rows) for z in Z]
                p, cii, cit, npairs = auc_point_boot(pr, W, WT)
                boots[(sub, s, v)] = auc_point_boot.last[0]
                uset = np.unique(D.unit[rows])
                wpr = [within_init_pairs(z[f"pred__{s}__{v}"], D.y, unit_rows, uset) for z in Z]
                wp, wci, _, wn = auc_point_boot(wpr, W, WT)
                sp = [spearman_unit(D, z[f"pred__{s}__{v}"], rows, PC.N_BOOT, rng, z["fold"]) for z in Z]
                rec = dict(subset=sub, signal=s, model=v, n_tasks=len(tl), n_units=len(np.unique(D.unit[rows])),
                           n_episodes=len(rows), n_fail=int(D.y[rows].sum()), auroc=p, init_lo=cii[0], init_hi=cii[1],
                           task_lo=cit[0], task_hi=cit[1], n_pairs=npairs,
                           within_init_auroc=wp, wi_lo=wci[0], wi_hi=wci[1], within_init_pairs=wn,
                           spearman=float(np.nanmean([x[0] for x in sp])),
                           spearman_lo=PC.ci(np.nanmean(np.array([x[1] for x in sp]), 0))[0],
                           spearman_hi=PC.ci(np.nanmean(np.array([x[1] for x in sp]), 0))[1],
                           spearman_units=sp[0][2], spearman_blocks=sp[0][3])
                if a.setting == "main" and len(r2):
                    pr2 = [unit_pairs(z[f"pred__{s}__{v}"], D.y, D.unit, D.task, z["fold"], r2) for z in Z]
                    p2, c2, _, n2 = auc_point_boot(pr2, W, WT)
                    rec.update(auroc_ge2=p2, ge2_lo=c2[0], ge2_hi=c2[1], ge2_pairs=n2, ge2_episodes=len(r2))
                out.append(rec)
                # start gate
                for bi, B in enumerate(PC.BUDGETS):
                    vals = []
                    bs_sr, bs_ft = [], []
                    for z in Z:
                        sc, th = z[f"pred__{s}__{v}"], z[f"thr__{s}__{v}"][:, bi]
                        ref = sc[rows] >= th[rows]
                        yy, uu, tt = D.y[rows], D.unit[rows], T[rows]
                        cs = np.bincount(uu, weights=(yy < 0.5), minlength=len(D.units))
                        rs = np.bincount(uu, weights=(yy < 0.5) & ref, minlength=len(D.units))
                        cf = np.bincount(uu, weights=(yy > 0.5) * tt, minlength=len(D.units))
                        rf = np.bincount(uu, weights=((yy > 0.5) & ref) * tt, minlength=len(D.units))
                        vals.append((rs.sum() / cs.sum(), rf.sum() / cf.sum(), int(((yy > 0.5) & ref).sum()),
                                     int(((yy < 0.5) & ref).sum()), int((yy < 0.5).sum()), int((yy > 0.5).sum())))
                        bs_sr.append((W @ rs) / np.maximum(W @ cs, 1e-12))
                        bs_ft.append((W @ rf) / np.maximum(W @ cf, 1e-12))
                    vals = np.array(vals, float)
                    gate.append(dict(subset=sub, signal=s, model=v, budget=B, succ_refused=vals[:, 0].mean(),
                                     sr_lo=PC.ci(np.mean(bs_sr, 0))[0], sr_hi=PC.ci(np.mean(bs_sr, 0))[1],
                                     fail_time_avoided=vals[:, 1].mean(), ft_lo=PC.ci(np.mean(bs_ft, 0))[0],
                                     ft_hi=PC.ci(np.mean(bs_ft, 0))[1], refused_fail_mean=vals[:, 2].mean(),
                                     refused_succ_mean=vals[:, 3].mean(), n_succ=int(vals[0, 4]),
                                     n_fail=int(vals[0, 5]), n_seeds_over_budget=int((vals[:, 0] > B).sum())))
            # per task (all models, init bootstrap)
            if sub == "all":
                for v in variants:
                    for t in tl:
                        rt = np.flatnonzero(D.task == D.tix[t])
                        pr = [unit_pairs(z[f"pred__{s}__{v}"], D.y, D.unit, D.task, z["fold"], rt) for z in Z]
                        p, cii, _, npairs = auc_point_boot(pr, W, WT)
                        sp = [spearman_unit(D, z[f"pred__{s}__{v}"], rt, 200, rng, z["fold"])[0] for z in Z]
                        per_task.append(dict(signal=s, model=v, task=t, exact_twin=exact_task[t], bench=bench_of[t],
                                             n_units=50, n_episodes=len(rt), n_fail=int(D.y[rt].sum()), auroc=p,
                                             init_lo=cii[0], init_hi=cii[1], n_pairs=npairs,
                                             spearman=float(np.nanmean(sp)) if np.isfinite(sp).any() else np.nan))
        print(f"[{time.strftime('%H:%M:%S')}] {a.setting} subset {sub} done ({time.time() - t0:.0f}s)", flush=True)
    meta = dict(setting=a.setting, fold_seeds=seeds, built=time.strftime("%Y-%m-%d %H:%M:%S"), n_episodes=len(D.y),
                n_units=len(D.units), n_tasks=len(D.tasks), n_fail=int(D.y.sum()),
                replicates_per_unit=dict(pd.Series(nrep.values).value_counts().sort_index().astype(int)
                                         .rename(lambda x: int(x)).to_dict()),
                variants=variants)
    # replicate reference (main): same pairing, units with >= 2 replicates
    if a.setting == "main":
        q = ref_scores(D, rows_ge2)
        pr = [ref_m1_pairs(D, q, z["fold"], rows_ge2) for z in Z]
        p, cii, cit, npairs = auc_point_boot(pr, W, WT)
        fr = np.zeros(len(D.y))
        for u in np.unique(D.unit[rows_ge2]):
            r = rows_ge2[D.unit[rows_ge2] == u]
            fr[r] = (D.y[r].sum() - D.y[r]) / (len(r) - 1)
        pra = [unit_pairs(fr, D.y, D.unit, D.task, z["fold"], rows_ge2) for z in Z]
        pa, ciia, cita, npa = auc_point_boot(pra, W, WT)
        meta["reference_same_pairing"] = dict(
            episodes=len(rows_ge2), units=int(len(np.unique(D.unit[rows_ge2]))),
            m1=dict(auroc=p, init=cii, task=cit, pairs=npairs),
            all_others=dict(auroc=pa, init=ciia, task=cita, pairs=npa))
    # sanity: M0 exactly 50 (all same-task pairs are ties)
    m0 = [r for r in out if r["model"] == "M0"]
    assert all(abs(r["auroc"] - 0.5) < 1e-12 for r in m0 if np.isfinite(r["auroc"])), [r["auroc"] for r in m0]
    meta["sanity_M0_exact_50"] = True
    if a.setting == "main":   # features identical across exact replicates -> replicate pairs must be ties
        # (F-pose models exactly; F-hidden models only up to the replicates listed in feature_checks.json)
        fc = json.loads((PC.OUT / "feature_checks.json").read_text())
        nh = len(fc["exact_replicates"].get("hidden_not_identical_list", []))
        noplan = ["M0", "M1", "M2", "M3", "SH_M2"] + ([] if nh else ["M4w", "M4p", "M5-plan", "SH_M4w", "SH_M5-plan"])
        bad = [(r["signal"], r["model"], r["within_init_auroc"]) for r in out
               if r["model"] in noplan and np.isfinite(r["within_init_auroc"]) and r["within_init_auroc"] != 0.5]
        assert not bad, bad
        meta["within_init_hidden_models"] = {f'{r["signal"]}|{r["model"]}': r["within_init_auroc"] for r in out
                                             if r["model"] in ["M4w", "M4p", "M5-plan", "SH_M4w", "SH_M5-plan"]
                                             and r["subset"] == "all"}
        meta["sanity_noplan_within_init_exact_50"] = True
    pd.DataFrame(out).to_csv(od / f"metrics{a.out_suffix}.csv", index=False)
    # paired differences (same bootstrap weights): b - a per model; plan toggles per signal
    pt = {(r["subset"], r["signal"], r["model"]): r["auroc"] for r in out}
    diffs = []
    for sub in subsets:
        for v in variants:
            if (sub, "a", v) in boots and (sub, "b", v) in boots:
                d = boots[(sub, "b", v)] - boots[(sub, "a", v)]
                diffs.append(dict(subset=sub, comparison="b - a", model=v, signal="b-a",
                                  diff=pt[(sub, "b", v)] - pt[(sub, "a", v)], lo=PC.ci(d)[0], hi=PC.ci(d)[1]))
        for s in "ab":
            for x, y_ in [("M1+plan", "M1"), ("M2+plan", "M2"), ("M3+plan", "M3"), ("M4w+plan", "M4w"),
                          ("M4p+plan", "M4p"), ("M5", "M5-plan"), ("M6t", "M6")]:
                d = boots[(sub, s, x)] - boots[(sub, s, y_)]
                diffs.append(dict(subset=sub, comparison=f"{x} - {y_}", model=x, signal=s,
                                  diff=pt[(sub, s, x)] - pt[(sub, s, y_)], lo=PC.ci(d)[0], hi=PC.ci(d)[1]))
    pd.DataFrame(diffs).to_csv(od / f"diffs{a.out_suffix}.csv", index=False)
    pd.DataFrame(per_task).to_csv(od / f"per_task{a.out_suffix}.csv", index=False)
    pd.DataFrame(gate).to_csv(od / f"gate{a.out_suffix}.csv", index=False)
    # chosen configurations / M6 families
    fam = {}
    for R in seeds:
        info = json.loads((od / f"preds_seed{R}.json").read_text())["info"]
        for s in "ab":
            for x in info[s]["M6"]:
                fam.setdefault(s, {}).setdefault(x["family"], 0)
                fam[s][x["family"]] += 1
            for v in info[s]:
                for x in info[s][v]:
                    key = f"{s}|{v}"
                    meta.setdefault("cfg_counts", {}).setdefault(key, {})
                    c = json.dumps(x["cfg"], sort_keys=True)
                    meta["cfg_counts"][key][c] = meta["cfg_counts"][key].get(c, 0) + 1
                    meta.setdefault("inner_mean", {}).setdefault(key, []).append(x["inner"])
                    meta.setdefault("train_rows", {}).setdefault(s, set()).add(x["n_train_rows"])
    meta["m6_family_counts"] = fam
    meta["inner_mean"] = {k: float(np.mean(v)) for k, v in meta["inner_mean"].items()}
    meta["train_rows"] = {s: sorted(int(x) for x in v) for s, v in meta["train_rows"].items()}
    PC.atomic_write_text(od / f"eval_meta{a.out_suffix}.json", json.dumps(meta, indent=1, default=float))
    print(f"[{time.strftime('%H:%M:%S')}] eval {a.setting} done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
