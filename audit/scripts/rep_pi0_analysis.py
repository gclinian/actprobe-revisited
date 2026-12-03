"""[exp-A] P1-P3: replicate statistics for pi0 and the SmolVLA / pi0 cross-policy comparison on LIBERO-10.

  python scripts/rep_pi0_analysis.py [--n-boot 2000] [--groups campaign,validation]     (analysis env)

Inputs: results/rep_pi0/{episodes.csv, calls.npz, labels.jsonl, dataset_checks.json, labels_checks.json}
(rep_pi0_dataset.py, rep_pi0_labels.py) and the SmolVLA replicate data in results/rep/ (rep_pipeline.sh; read as it
is, its build time is printed). Groups are analysed SEPARATELY: 'campaign' (campaign3b, lean, + its re-run dirs) is the main analysis,
'validation' (20-episode validation batch + 2 re-runs) is a flagged smoke-test group, never pooled with the campaign.
P1  rep_analysis.py sections A1 (ICC, k distribution), A2 (replicate reference), A4 (matched pairs; windows as
    fractions of the step limit and in env steps; by failure type; event-aligned in env steps), A5 (type agreement),
    called with the policy as a parameter (Data(policy='pi0', group=...)): replicates of a cell = all finished pi0
    episodes of the cell in the group (noise seeds 0-2 and re-runs; pi0 is not bit-reproducible).
P2  cross-policy per (task, init) cell (same scene): x = SmolVLA failure fraction over its exact replicates E,
    y = pi0 failure fraction over its replicates. Pearson and Spearman inside each task; pooled within task =
    Fisher-z average of the per-task coefficients weighted by (cells - 3) over tasks with >= 4 cells and non-constant
    x and y (primary), and the Pearson correlation of task-centred x, y over all cells (secondary). 2 x 2 table hard
    for SmolVLA (x >= 0.5) x hard for pi0 (y >= 0.5) per task, Mantel-Haenszel odds ratio over tasks. Cross-policy
    replicate reference: same-task AUROC (pairs inside task, ties 0.5, pair-weighted over tasks) of pi0 episodes with
    the score x of their cell, and of SmolVLA E episodes with the score y. Failure-type agreement between the policies
    in cells where both have failures: all (SmolVLA failure, pi0 failure) pairs of a cell, observed agreement vs
    expected sum_type p_SmolVLA,task(type) p_pi0,task(type), kappa.
    Bootstrap: cells (initial states) resampled with replacement within task (2000, percentile 95 %).
P3  level table, one row per policy, same definitions: task-prior pooled AUROC (in-sample task failure rate as the
    score, all failure x success pairs), STAC-Single same-task AUROC at q = 0.25 (episode score = running max up to
    the cutoff; successes still running at the cutoff; all same-task pairs), replicate reference m = 1 (A2),
    matched-pair STAC-Single at q = 0.25 and 0.50 (A4).
Out: results/rep_pi0/summary.md, results/rep_pi0/<group>_*.csv, results/rep_pi0/fig/.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rep_common as RC  # noqa: E402
import rep_analysis as RA  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

OUT = RC.RUN / "results/rep_pi0"
f3, pct, fmt_ci = RA.f3, RA.pct, RA.fmt_ci


# ------------------------------------------------------------------------------------------------ generic AUROC
def score_auroc(D, entries, mode="same_task"):
    """entries: list of (task_idx, init_idx, y, score). Same-task (pair-weighted over tasks) or pooled AUROC, ties 0.5,
    with init / task bootstrap from D's weights. Returns dict(auc, n_pairs, n_eps, n_inits, ci={init, task})."""
    W = D.wsets()
    U, P = 0.0, 0.0
    bU = {k: np.zeros(D.B) for k in W}
    bP = {k: np.zeros(D.B) for k in W}
    blocks = sorted({e[0] for e in entries}) if mode == "same_task" else ["all"]
    for t in blocks:
        F = [e for e in entries if (mode != "same_task" or e[0] == t) and e[2] == 1]
        S = [e for e in entries if (mode != "same_task" or e[0] == t) and e[2] == 0]
        if not F or not S:
            continue
        sf = np.array([e[3] for e in F], float)
        ss = np.array([e[3] for e in S], float)
        M = np.where(sf[:, None] > ss[None, :], 1.0, np.where(sf[:, None] == ss[None, :], 0.5, 0.0))
        gf = np.array([e[1] for e in F])
        gs = np.array([e[1] for e in S])
        U += M.sum()
        P += M.size
        for k, Wk in W.items():
            wf, ws = Wk[:, gf], Wk[:, gs]
            bU[k] += ((wf @ M) * ws).sum(1)
            bP[k] += wf.sum(1) * ws.sum(1)
    return dict(auc=U / P if P else np.nan, n_pairs=int(P), n_eps=len(entries), n_inits=len({e[1] for e in entries}),
                ci={k: RC.ci(np.where(bP[k] > 0, bU[k] / np.maximum(bP[k], 1e-12), np.nan)) for k in W})


def fmt_auc(R):
    if not R["n_pairs"]:
        return "-"
    return f"{pct(R['auc'])} {fmt_ci(R['ci']['init'], 100, 1)} ({R['n_pairs']} pairs, {R['n_eps']} eps, {R['n_inits']} inits)"


# ------------------------------------------------------------------------------------------------ P2
def cell_table(DS, DP):
    rows = []
    for gi, g in enumerate(DS.inits):
        nS, kS, nP, kP = int(DS.n[gi]), int(DS.k[gi]), int(DP.n[gi]), int(DP.k[gi])
        if nS >= 1 and nP >= 1:
            rows.append(dict(gi=gi, task=int(DS.g_task[gi]), task_name=g[0], init=g[1], n_smolvla=nS, k_smolvla=kS,
                             n_pi0=nP, k_pi0=kP, x=kS / nS, y=kP / nP))
    return pd.DataFrame(rows, columns=["gi", "task", "task_name", "init", "n_smolvla", "k_smolvla", "n_pi0", "k_pi0", "x", "y"])


def _rowcorr(X, Y):
    """row-wise Pearson of (B, n) arrays; nan where a row is constant."""
    Xc = X - X.mean(1, keepdims=True)
    Yc = Y - Y.mean(1, keepdims=True)
    den = np.sqrt((Xc ** 2).sum(1) * (Yc ** 2).sum(1))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, (Xc * Yc).sum(1) / np.where(den > 0, den, 1), np.nan)


def section_P2(DS, DP, md, csvs, pre, n_boot):
    md.append(f"\n## P2. Cross-policy comparison per (task, init) cell ({DP.group} pi0 episodes)\n")
    ct = cell_table(DS, DP)
    csvs[f"{pre}P2_cells"] = ct
    if not len(ct):
        md.append("No cell has both SmolVLA and pi0 episodes.\n")
        return
    md.append(f"Cells with >= 1 replicate of both policies: {len(ct)} in {ct.task.nunique()} tasks; SmolVLA replicates "
              f"per cell {dict(sorted(Counter(ct.n_smolvla).items()))}, pi0 replicates per cell "
              f"{dict(sorted(Counter(ct.n_pi0).items()))}. x = SmolVLA failure fraction, y = pi0 failure fraction.\n")
    rng = np.random.default_rng(20261118)
    T = len(DS.tasks)
    idx_t = {t: np.flatnonzero(ct.task.values == t) for t in range(T)}
    boot_idx = {t: rng.integers(0, len(ix), size=(n_boot, len(ix))) if len(ix) else None for t, ix in idx_t.items()}
    x, y = ct.x.values, ct.y.values
    per, rows = {}, []
    zP = {"pearson": [np.zeros(n_boot), np.zeros(n_boot)], "spearman": [np.zeros(n_boot), np.zeros(n_boot)]}
    cen = [[], []]
    bcen = [np.zeros((n_boot, 0)), np.zeros((n_boot, 0))]
    num_z = {"pearson": 0.0, "spearman": 0.0}
    den_z = {"pearson": 0.0, "spearman": 0.0}
    mh_num = mh_den = 0.0
    bmh_num, bmh_den = np.zeros(n_boot), np.zeros(n_boot)
    tab_tot = np.zeros((2, 2), int)
    for t in range(T):
        ix = idx_t[t]
        n = len(ix)
        if n == 0:
            continue
        xt, yt = x[ix], y[ix]
        res = dict(task=RC.short_task(DS.tasks[t]), cells=n, mean_x=float(xt.mean()), mean_y=float(yt.mean()))
        for nm, tr in (("pearson", lambda v: v), ("spearman", lambda v: stats.rankdata(v, axis=-1))):
            r = float(_rowcorr(tr(xt)[None], tr(yt)[None])[0]) if n >= 3 else np.nan
            bi = boot_idx[t]
            br = _rowcorr(tr(xt[bi]), tr(yt[bi])) if n >= 3 else np.full(n_boot, np.nan)
            res[nm] = r
            res[f"{nm}_lo"], res[f"{nm}_hi"] = RC.ci(br)
            if n >= 4 and np.isfinite(r):
                w = n - 3
                num_z[nm] += w * np.arctanh(np.clip(r, -0.999999, 0.999999))
                den_z[nm] += w
            ok = np.isfinite(br) & (n >= 4)
            zP[nm][0] += np.where(ok, (n - 3) * np.arctanh(np.clip(np.nan_to_num(br), -0.999999, 0.999999)), 0)
            zP[nm][1] += np.where(ok, n - 3, 0)
        cen[0] += list(xt - xt.mean())
        cen[1] += list(yt - yt.mean())
        xb, yb = x[ix][boot_idx[t]], y[ix][boot_idx[t]]
        bcen[0] = np.concatenate([bcen[0], xb - xb.mean(1, keepdims=True)], 1)
        bcen[1] = np.concatenate([bcen[1], yb - yb.mean(1, keepdims=True)], 1)
        hs, hp = xt >= 0.5, yt >= 0.5
        a, b, c, d = int((hs & hp).sum()), int((hs & ~hp).sum()), int((~hs & hp).sum()), int((~hs & ~hp).sum())
        tab_tot += np.array([[a, b], [c, d]])
        res.update(hard_both=a, hard_smolvla_only=b, hard_pi0_only=c, hard_neither=d)
        mh_num += a * d / n
        mh_den += b * c / n
        hsb, hpb = xb >= 0.5, yb >= 0.5
        bmh_num += ((hsb & hpb).sum(1) * (~hsb & ~hpb).sum(1)) / n
        bmh_den += ((hsb & ~hpb).sum(1) * (~hsb & hpb).sum(1)) / n
        per[t] = res
        rows.append([res["task"], n, f"{res['mean_x']:.2f}", f"{res['mean_y']:.2f}",
                     f"{f3(res['pearson'], 2)} {fmt_ci((res['pearson_lo'], res['pearson_hi']), 1, 2)}",
                     f"{f3(res['spearman'], 2)} {fmt_ci((res['spearman_lo'], res['spearman_hi']), 1, 2)}",
                     f"{a} / {b} / {c} / {d}"])
    fis = {nm: (float(np.tanh(num_z[nm] / den_z[nm])) if den_z[nm] else np.nan,
                RC.ci(np.where(zP[nm][1] > 0, np.tanh(zP[nm][0] / np.maximum(zP[nm][1], 1e-12)), np.nan)),
                int(sum(1 for r in per.values() if r["cells"] >= 4 and np.isfinite(r[nm])))) for nm in ("pearson", "spearman")}
    cx, cy = np.array(cen[0]), np.array(cen[1])
    rc = float(_rowcorr(cx[None], cy[None])[0]) if len(cx) >= 3 else np.nan
    brc = _rowcorr(bcen[0], bcen[1]) if bcen[0].shape[1] >= 3 else np.full(n_boot, np.nan)
    mh = mh_num / mh_den if mh_den > 0 else (np.inf if mh_num > 0 else np.nan)
    bmh = np.where(bmh_den > 0, bmh_num / np.maximum(bmh_den, 1e-12), np.nan)
    rows.append(["**pooled within task**", len(ct), f"{x.mean():.2f}", f"{y.mean():.2f}",
                 f"Fisher {f3(fis['pearson'][0], 2)} {fmt_ci(fis['pearson'][1], 1, 2)} ({fis['pearson'][2]} tasks); centred {f3(rc, 2)} {fmt_ci(RC.ci(brc), 1, 2)}",
                 f"Fisher {f3(fis['spearman'][0], 2)} {fmt_ci(fis['spearman'][1], 1, 2)} ({fis['spearman'][2]} tasks)",
                 f"{tab_tot[0, 0]} / {tab_tot[0, 1]} / {tab_tot[1, 0]} / {tab_tot[1, 1]}"])
    md.append(RC.fmt_table(rows, ["task", "cells", "mean x", "mean y", "Pearson [cell bootstrap]", "Spearman [cell bootstrap]",
                                  "hard both / SmolVLA only / pi0 only / neither"]))
    md.append(f"\nMantel-Haenszel odds ratio (hard for SmolVLA x hard for pi0, strata = tasks, hard = failure fraction "
              f">= 0.5): {f3(mh, 2)} {fmt_ci(RC.ci(bmh), 1, 2)} (cell bootstrap within task; {int(np.isfinite(bmh).sum())} of "
              f"{n_boot} resamples defined).\n")
    csvs[f"{pre}P2_correlation"] = pd.DataFrame(list(per.values()) + [dict(
        task="pooled", cells=len(ct), pearson=fis["pearson"][0], pearson_lo=fis["pearson"][1][0], pearson_hi=fis["pearson"][1][1],
        spearman=fis["spearman"][0], spearman_lo=fis["spearman"][1][0], spearman_hi=fis["spearman"][1][1],
        pearson_centred=rc, mh_odds_ratio=mh, mh_lo=RC.ci(bmh)[0], mh_hi=RC.ci(bmh)[1],
        hard_both=int(tab_tot[0, 0]), hard_smolvla_only=int(tab_tot[0, 1]), hard_pi0_only=int(tab_tot[1, 0]),
        hard_neither=int(tab_tot[1, 1]))])
    # cross-policy replicate reference
    xs = dict(zip(ct.gi, ct.x))
    ys = dict(zip(ct.gi, ct.y))
    eP = [(int(DP.g_task[DP.gix[(r.task, r.init)]]), DP.gix[(r.task, r.init)], int(r.fail), xs[DP.gix[(r.task, r.init)]])
          for g, d in DP.E.items() for r in d.values() if DP.gix[g] in xs]
    eS = [(int(DS.g_task[DS.gix[g]]), DS.gix[g], int(r.fail), ys[DS.gix[g]])
          for g, d in DS.E.items() for r in d.values() if DS.gix[g] in ys]
    RP, RS = score_auroc(DP, eP), score_auroc(DS, eS)
    md.append("\n**Cross-policy replicate reference** (same-task AUROC %, [init bootstrap], pairs inside task, ties 0.5):\n")
    md.append(f"- pi0 episodes scored by the SmolVLA failure fraction of their cell: {fmt_auc(RP)}")
    md.append(f"- SmolVLA exact-replicate episodes scored by the pi0 failure fraction of their cell: {fmt_auc(RS)}\n")
    csvs[f"{pre}P2_cross_reference"] = pd.DataFrame([
        dict(scored="pi0", score="smolvla_failure_fraction", auroc=RP["auc"], n_pairs=RP["n_pairs"], n_eps=RP["n_eps"],
             n_inits=RP["n_inits"], init_lo=RP["ci"]["init"][0], init_hi=RP["ci"]["init"][1]),
        dict(scored="smolvla", score="pi0_failure_fraction", auroc=RS["auc"], n_pairs=RS["n_pairs"], n_eps=RS["n_eps"],
             n_inits=RS["n_inits"], init_lo=RS["ci"]["init"][0], init_hi=RS["ci"]["init"][1])])
    # failure-type agreement between policies
    tdS, tdP = defaultdict(Counter), defaultdict(Counter)
    for g, d in DS.E.items():
        for r in d.values():
            if r.fail:
                tdS[g[0]][r.type] += 1
    for g, d in DP.E.items():
        for r in d.values():
            if r.fail:
                tdP[g[0]][r.type] += 1
    G = len(DS.inits)
    A_, PE, N_ = np.zeros(G), np.zeros(G), np.zeros(G)
    conf = Counter()
    for g in DS.inits:
        FS = [r for r in DS.E.get(g, {}).values() if r.fail]
        FP = [r for r in DP.E.get(g, {}).values() if r.fail]
        if not FS or not FP:
            continue
        gi = DS.gix[g]
        nS_, nP_ = sum(tdS[g[0]].values()), sum(tdP[g[0]].values())
        pe = sum((tdS[g[0]][k] / nS_) * (tdP[g[0]][k] / nP_) for k in tdS[g[0]])
        for a in FS:
            for b in FP:
                A_[gi] += a.type == b.type
                PE[gi] += pe
                N_[gi] += 1
                conf[(a.type, b.type)] += 1
    if N_.sum():
        po, pe = A_.sum() / N_.sum(), PE.sum() / N_.sum()
        kap = (po - pe) / (1 - pe) if pe < 1 else np.nan
        Wk = DS.W["init"]
        bpo, bpe = (Wk @ A_) / np.maximum(Wk @ N_, 1e-12), (Wk @ PE) / np.maximum(Wk @ N_, 1e-12)
        bk = np.where((Wk @ N_ > 0) & (bpe < 1), (bpo - bpe) / np.maximum(1 - bpe, 1e-12), np.nan)
        md.append(f"**Failure-type agreement between the policies** (cells where both fail: {int((N_ > 0).sum())}; "
                  f"{int(N_.sum())} (SmolVLA failure, pi0 failure) pairs): observed {po:.3f} {fmt_ci(RC.ci(bpo))}, "
                  f"expected from the two task type distributions {pe:.3f}, kappa {f3(kap)} {fmt_ci(RC.ci(bk))} (init "
                  f"bootstrap). Pairs (SmolVLA type / pi0 type): " +
                  ", ".join(f"{a}/{b}: {n}" for (a, b), n in conf.most_common()) + "\n")
        csvs[f"{pre}P2_type_agreement"] = pd.DataFrame([dict(cells=int((N_ > 0).sum()), pairs=int(N_.sum()), po=po, pe=pe,
                                                             kappa=kap, kappa_lo=RC.ci(bk)[0], kappa_hi=RC.ci(bk)[1])])
    else:
        md.append("**Failure-type agreement between the policies:** no cell where both policies have a failure.\n")


# ------------------------------------------------------------------------------------------------ P3
def level_row(D):
    eps = [(int(D.g_task[D.gix[g]]), D.gix[g], r) for g, d in D.E.items() for r in d.values()]
    out = dict(policy=D.name, group=D.group if D.policy == "pi0" else "E (campaigns 1+2)", episodes=len(eps),
               failures=int(sum(r.fail for _, _, r in eps)), tasks=len({t for t, _, _ in eps}))
    if not eps:
        return out, {}
    rate = defaultdict(lambda: [0, 0])
    for t, _, r in eps:
        rate[t][0] += r.fail
        rate[t][1] += 1
    R = {}
    R["task_prior_pooled"] = score_auroc(D, [(t, gi, int(r.fail), rate[t][0] / rate[t][1]) for t, gi, r in eps], "pooled")
    c = RA.cut_of(0.25, D)
    ent = [(t, gi, int(r.fail), float(np.max(D.series[r.uid]["stac_single"][:c])))
           for t, gi, r in eps if r.fail or r.n_calls >= c]
    R["stac_single_q025_same_task"] = score_auroc(D, ent)
    R["stac_single_q025_same_task"]["cut"] = (c, c * D.replan)
    # replicate reference m = 1 (A2 definition)
    ent = []
    for gi, g in enumerate(D.inits):
        n_, k_ = D.n[gi], D.k[gi]
        if n_ < 2:
            continue
        for r in D.E[g].values():
            ent.append((D.g_task[gi], gi, int(r.fail), stats.hypergeom(n_ - 1, k_ - r.fail, 1).pmf(np.arange(2))))
    if ent:
        rr = RA.ref_auroc(D, ent, 1)
        R["replicate_reference_m1"] = dict(auc=rr["auc"], n_pairs=int(rr["P"]), n_eps=rr["n_eps"], n_inits=rr["n_inits"], ci=rr["ci"])
    else:
        R["replicate_reference_m1"] = dict(auc=np.nan, n_pairs=0, n_eps=0, n_inits=0, ci={"init": (np.nan, np.nan)})
    P = RA.build_pairs(D, "E")
    rows = RA.pair_stats(D, P, D.wsets())
    for q in (0.25, 0.50):
        r = next((x for x in rows if x["detector"] == "stac_single" and x["window"] == RA.wname(q) and x["fail_type"] == "ALL"), None)
        c = RA.cut_of(q, D)
        R[f"matched_stac_single_q{int(q * 100):03d}"] = dict(
            auc=r["share"] if r else np.nan, n_pairs=r["n_pairs"] if r else 0, n_eps=None,
            n_inits=r["n_inits"] if r else 0, ci={"init": (r.get("init_lo", np.nan), r.get("init_hi", np.nan)) if r else (np.nan, np.nan)},
            cut=(c, c * D.replan))
    return out, R


def section_P3(Ds, md, csvs, pre):
    md.append("\n## P3. Level table, LIBERO-10, one row per policy (same definitions)\n")
    md.append("Cells: AUROC or share % [95 % init bootstrap] (pairs; for matched pairs: pairs / inits). Task prior = "
              "in-sample task failure rate, pooled over tasks. STAC-Single same-task = running max of the cumulative "
              "chunk-overlap error up to the cutoff, all same-task (failure, success still running) pairs. Replicate "
              "reference m = 1 = A2. Matched pairs = A4 (pairs inside one initial state). Cutoffs: q x 500 steps rounded "
              "up to whole calls (SmolVLA q = 0.25: 13 calls = 130 steps, q = 0.50: 25 calls = 250 steps; pi0: 25 calls "
              "= 125 steps, 50 calls = 250 steps).\n")
    rows, recs = [], []
    for D in Ds:
        o, R = level_row(D)
        cells = [o["policy"], o["group"], o["episodes"], o["failures"], o["tasks"]]
        for k in ["task_prior_pooled", "stac_single_q025_same_task", "replicate_reference_m1", "matched_stac_single_q025",
                  "matched_stac_single_q050"]:
            v = R.get(k)
            if not v or not v["n_pairs"]:
                cells.append("-")
            else:
                extra = f"{v['n_pairs']}" + (f" / {v['n_inits']} inits" if k.startswith("matched") else "")
                cells.append(f"{pct(v['auc'])} {fmt_ci(v['ci']['init'], 100, 1)} ({extra})")
            recs.append(dict(policy=o["policy"], group=o["group"], stat=k, value=v["auc"] if v else np.nan,
                             n_pairs=v["n_pairs"] if v else 0, n_inits=v["n_inits"] if v else 0,
                             init_lo=v["ci"]["init"][0] if v else np.nan, init_hi=v["ci"]["init"][1] if v else np.nan,
                             cut_calls=v.get("cut", (None, None))[0] if v else None,
                             cut_steps=v.get("cut", (None, None))[1] if v else None))
        rows.append(cells)
    md.append(RC.fmt_table(rows, ["policy", "episodes used", "episodes", "failures", "tasks", "task prior pooled",
                                  "STAC-Single same-task q=0.25", "replicate reference m=1", "matched STAC-Single q=0.25",
                                  "matched STAC-Single q=0.50"]))
    csvs[f"{pre}P3_level_table"] = pd.DataFrame(recs)


# ------------------------------------------------------------------------------------------------ main
def status_lines(dchk, lchk, DS):
    L = ["## Data status\n"]
    for src, s in dchk["status"].items():
        L.append(f"- pi0 {src} ({s['dir']}, group {s['group']}): {s['finished']} finished of {s['planned']} planned, "
                 f"crashed {s['crashed']}, per noise seed {s['per_seed']}.")
    L.append(f"- pi0 replicates per cell (cells x number of finished episodes), per group: {dchk.get('replicates_per_cell')}.")
    L.append(f"- Recording per source: {dchk.get('row_layout_per_source')}; main-group keys finished more than once: "
             f"{dchk.get('main_group_keys_finished_more_than_once')}; campaign3b lost episodes: {dchk.get('campaign3b_crashed_keys')}.")
    sm = pd.read_csv(RC.OUT / "episodes.csv")
    built = json.loads((RC.OUT / "dataset_checks.json").read_text())["built"]
    L.append(f"- SmolVLA side = results/rep/ as built {built}: {len(sm)} LIBERO-10 episodes "
             f"({', '.join(f'seed {s}: {n}' for s, n in sorted(Counter(sm.seed).items()))}); exact replicates per cell "
             f"{dict(sorted(Counter(int(x) for x in DS.n).items()))}. Re-run `bash scripts/rep_pipeline.sh` first to "
             f"refresh it (or `bash scripts/rep_pi0_pipeline.sh --with-smolvla`).")
    L.append("")
    c = dchk
    L.append(f"Checks passed: scripts/rep_features.py chunk_scores with r = 10 is bit-identical to ownaudit_extra.feats on "
             f"{c['chunk_scores_r10_vs_ownaudit_extra']['smolvla_episodes']} SmolVLA episodes; all "
             f"{c['calls']['episodes']} pi0 episodes have meta replan 5, call_t every 5 steps, n_calls = ceil(T / 5) and "
             f"100 calls for every failure; init-state md5 and fixture positions equal the SmolVLA campaign-1 seed-0 "
             f"episode of the same cell in {c['scene_vs_smolvla_c1_seed0']['episodes']} of "
             f"{c['scene_vs_smolvla_c1_seed0']['episodes']} (object positions after the first env step: max diff "
             f"{c['scene_vs_smolvla_c1_seed0']['obj_pos_after_first_step_max_diff_m']:.2g} m). Labeller (unchanged v3, "
             f"replay of the logged simulator states): {lchk['episodes']} episodes, label success = record success in all, "
             f"{lchk['replay_cond_mismatch_steps']} step(s) in {lchk['replay_episodes_with_cond_mismatch']} episode(s) where "
             f"the replayed goal predicates disagree with the logged success flag, {lchk['replay_pred_errors']} predicate "
             f"errors, min touch agreement {lchk['replay_min_touch_agree']:.3f}. Deadlines from the policy's own successes "
             f"per group ({lchk['successes_per_task_for_deadlines']}); labelling with the SmolVLA campaign-1 deadlines "
             f"instead changes {lchk['type_disagreements_own_vs_smolvla_stats']} of {lchk['episodes']} types "
             f"({lchk['type_disagreement_pairs']}).\n")
    L.append("**Call-rate dependence of the labeller.** It works on env steps only (replayed simulator states, per-step "
             "object positions / contacts / gripper command). Recomputing every pi0 timeline and label with the record's "
             f"n_calls doubled changes only {sorted(lchk['call_rate_check']['fields_changed_when_n_calls_doubled'])} "
             f"(counts {lchk['call_rate_check']['fields_changed_when_n_calls_doubled']}), i.e. the pass-through call count. "
             "t_event, t_fail, t_success, t_first_anomaly and all timeline steps are env steps (0..T-1) for both "
             "policies; the event CALL is policy-specific: t_event_call = floor(t_event / 5) for pi0 (stored in "
             "labels.jsonl), floor(t_event / 10) for SmolVLA. Indirectly policy-dependent (not call-rate): deadlines of "
             "deadline-based t_fail and the grasp radius R_near come from the policy's own successful episodes.\n")
    L.append("**Scores for pi0** (scripts/rep_features.py, r = 5, chunk H = 50, real action units): tce_k = mean over "
             "45 x 7 of (C_{k-1}[0, 5:50] - C_k[0, 0:45])^2 (SmolVLA: 40 x 7, steps 10:50 vs 0:40); stac_single = "
             "cumulative sum of tce over calls (STAC-Single); stac_energy = cumulative energy distance between the 5 "
             "same-instruction samples of call k-1 (steps 5:50) and of call k (steps 0:45); samp_var = sample variance "
             "over the 5 same-instruction rows averaged over the 50 x 7 chunk; samp_var_cum = its cumulative sum. LEAN recording (campaign3b): "
             "only rows 0 (requested instruction, executed) and 1 (empty instruction) are stored, so only tce, stac_single, "
             "acm and instr_gap are computable; stac_energy, stac_multi, samp_var and samp_var_cum are n/a for pi0 "
             "(shown as n/a, never as zeros). pi0 "
             "makes 100 calls per 500 steps (SmolVLA 50), so cumulative scores are not on a common scale between "
             "policies; every statistic compares rollouts of the same policy. Windows: fractions q of the step limit "
             "(SmolVLA ceil(50 q) calls, pi0 ceil(100 q) calls) and fixed env-step windows 50 / 100 / 200 steps "
             "(= K = 5 / 10 / 20 SmolVLA calls = 10 / 20 / 40 pi0 calls); tables give both calls and steps.\n")
    return L


def run_group(DS, group, n_boot):
    """P1-P3 for one pi0 group. Returns (markdown lines, csv dict without prefix) or (lines, None) if empty."""
    md, sub = [], {}
    DP = RA.Data(n_boot, policy="pi0", group=group)
    if not len(DP.eps):
        return ["No finished pi0 episodes in this group yet: P1-P3 not computable.\n"], None, None
    nc = Counter(int(x) for x in DP.n)
    md.append(f"pi0 replicates per cell: {dict(sorted(nc.items()))} (cells x finished episodes); failures "
              f"{int(DP.eps.fail.sum())} / {len(DP.eps)}; seeds {dict(sorted(Counter(DP.eps.seed).items()))}; sources "
              f"{dict(Counter(DP.eps.source))}; recording {dict(Counter(DP.eps['mode']))}; scores available for every "
              f"episode: {', '.join(DP.avail)}.\n")
    md.append(f"\n## P1. Replicate statistics for pi0 ({group})\n")
    A1 = RA.section_A1(DP, md, sub)
    RA.section_A2(DP, A1, md, sub)
    RA.section_A4(DP, md, sub)
    RA.section_A5(DP, md, sub)
    section_P2(DS, DP, md, sub, "", n_boot)
    section_P3([DS, DP], md, sub, "")
    return md, sub, DP


def compact(sub, DP):
    """main statistics of one group from its csv dict (for the side table)."""
    out = {}
    if sub is None:
        return out
    ic = sub["A1_icc"]
    r = ic[ic.task == "pooled"].iloc[0]
    out["pooled pairwise ICC [init]"] = f"{f3(r.icc_pair)} {fmt_ci((r.icc_pair_init_lo, r.icc_pair_init_hi))} ({r.n_inits} inits, {r.n_episodes} eps)"
    a2 = sub["A2_reference_auroc"]
    a2 = a2[a2.score == "E_m1"] if len(a2) else a2
    out["replicate reference m=1, AUROC %"] = (f"{pct(a2.auroc.iloc[0])} {fmt_ci((a2.init_lo.iloc[0], a2.init_hi.iloc[0]), 100, 1)} "
                                               f"({int(a2.n_pairs.iloc[0])} pairs)") if len(a2) else "-"
    if "P2_correlation" in sub:
        c = sub["P2_correlation"]
        c = c[c.task == "pooled"].iloc[0]
        out["P2 cells"] = str(int(c.cells))
        out["P2 Pearson, Fisher-pooled within task"] = f"{f3(c.pearson, 2)} {fmt_ci((c.pearson_lo, c.pearson_hi), 1, 2)}"
        out["P2 Spearman, Fisher-pooled within task"] = f"{f3(c.spearman, 2)} {fmt_ci((c.spearman_lo, c.spearman_hi), 1, 2)}"
        out["P2 Pearson, task-centred"] = f3(c.pearson_centred, 2)
        out["P2 MH odds ratio hard x hard"] = f"{f3(c.mh_odds_ratio, 2)} {fmt_ci((c.mh_lo, c.mh_hi), 1, 2)}"
        out["P2 hard both / SmolVLA only / pi0 only / neither"] = f"{c.hard_both} / {c.hard_smolvla_only} / {c.hard_pi0_only} / {c.hard_neither}"
    if "P2_cross_reference" in sub:
        for r in sub["P2_cross_reference"].itertuples():
            nm = "pi0 eps scored by SmolVLA failure fraction" if r.scored == "pi0" else "SmolVLA eps scored by pi0 failure fraction"
            out[f"P2 {nm}, AUROC %"] = f"{pct(r.auroc)} {fmt_ci((r.init_lo, r.init_hi), 100, 1)} ({r.n_pairs} pairs)"
    lt = sub["P3_level_table"]
    for r in lt[lt.policy == "pi0"].itertuples():
        out[f"P3 pi0 {r.stat}"] = f"{pct(r.value)} {fmt_ci((r.init_lo, r.init_hi), 100, 1)} ({r.n_pairs} pairs)" if r.n_pairs else "-"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=RC.N_BOOT)
    ap.add_argument("--groups", default="campaign", help="groups analysed in full, separately (campaign = main; "
                    "campaign3_sixrow, validation optional)")
    ap.add_argument("--no-side-table", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    dchk = json.loads((OUT / "dataset_checks.json").read_text())
    lchk = json.loads((OUT / "labels_checks.json").read_text())
    DS = RA.Data(a.n_boot, policy="smolvla")
    eps_all = pd.read_csv(OUT / "episodes.csv")
    # [lead, 2026-11-19] data-status banner generated from the data instead of a fixed text (numbers unchanged)
    _main = eps_all[eps_all["group"] == "campaign"] if "group" in eps_all.columns else eps_all
    _n_main = len(_main)
    _banner = ("**Complete data: 1,500 pi0 episodes (500 scenes x 3 noise seeds).**" if _n_main >= 1500
               else f"**Partial data: {_n_main} of 1,500 pi0 episodes of the main group are finished.**")
    md = ["# Replicate rollouts of a second policy (pi0) on LIBERO-10 and the SmolVLA / pi0 comparison\n",
          f"Built {time.strftime('%Y-%m-%d %H:%M')} by `bash scripts/rep_pi0_pipeline.sh` (rep_pi0_dataset.py, "
          f"rep_pi0_labels.py, rep_pi0_analysis.py; {a.n_boot} bootstrap resamples). {_banner} Main group 'campaign' = data/pi0_nominal/campaign3b (lean recording) + campaign3b_rerun_b* "
          f"(re-runs of lost episodes). The earlier six-row campaign3 ('campaign3_sixrow') and the validation batches "
          f"('validation') are never pooled into the main numbers; they enter only the side table at the end as extra "
          f"replicates (pi0 is not bit-reproducible and the lean mode draws different noise after the first call).\n"]
    md += status_lines(dchk, lchk, DS)
    csvs = {}
    comp = {}
    for group in a.groups.split(","):
        n = int((eps_all.group == group).sum())
        md.append(f"\n# Group '{group}' ({n} pi0 episodes)" + ("" if group == "campaign" else
                                                                 " -- separate group, not pooled with the main campaign") + "\n")
        lines, sub, DP = run_group(DS, group, a.n_boot)
        md += lines
        if sub is not None:
            for k, v in sub.items():
                csvs[f"{group}_{k}"] = v
            comp[group] = compact(sub, DP)
    if not a.no_side_table and (eps_all.group != "campaign").any():
        lines, sub, DP = run_group(DS, "campaign_plus_extra", a.n_boot)
        if sub is not None:
            for k, v in sub.items():
                csvs[f"campaign_plus_extra_{k}"] = v
            comp["campaign_plus_extra"] = compact(sub, DP)
            cnt = Counter(eps_all.group)
            md.append(f"\n# Side table: main statistics with the separate groups added as extra replicates\n")
            md.append(f"Main = 'campaign' ({cnt.get('campaign', 0)} episodes); + extra = all pi0 episodes "
                      f"({len(eps_all)}: {dict(cnt)}), every finished episode of a cell counted as one replicate; labels "
                      f"use each group's own deadline statistics. Full tables of the pooled variant: "
                      f"results/rep_pi0/campaign_plus_extra_*.csv. Not a main result.\n")
            keys = list(dict.fromkeys(list(comp.get("campaign", {})) + list(comp["campaign_plus_extra"])))
            md.append(RC.fmt_table([[k, comp.get("campaign", {}).get(k, "-"), comp["campaign_plus_extra"].get(k, "-")] for k in keys],
                                   ["statistic", "main (campaign3b)", "main + extra replicates"]))
    for name, df in csvs.items():
        df.to_csv(OUT / f"{name}.csv", index=False)
    md.append(f"\nFiles: results/rep_pi0/summary.md; csv: {', '.join(f'results/rep_pi0/{n}.csv' for n in csvs)}; "
              f"results/rep_pi0/fig/k_distribution_<group>.png/.pdf (when >= 2 replicates exist); episodes.csv, calls.npz, "
              f"labels.jsonl, dataset_checks.json, labels_checks.json. Analysis time {time.time() - t0:.0f} s.\n")
    RC.atomic_write_text(OUT / "summary.md", "\n".join(md))
    print(f"[{time.strftime('%H:%M:%S')}] pi0 analysis done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
