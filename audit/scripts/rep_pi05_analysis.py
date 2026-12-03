"""[exp-P5] Replicate statistics for pi0.5 on LIBERO-10 and the cross-policy comparisons SmolVLA / pi0.5 and pi0 / pi0.5.

  python scripts/rep_pi05_analysis.py [--n-boot 2000] [--groups campaign]     (analysis env)

Inputs: results/rep_pi05/{episodes.csv, calls.npz, labels.jsonl, dataset_checks.json, labels_checks.json}
(rep_pi05_dataset.py, rep_pi05_labels.py); SmolVLA replicate data results/rep/ and pi0 replicate data results/rep_pi0/
(both READ ONLY, read as they are; nothing is written there). Code: the pi0 analysis is reused unchanged by import
(scripts/rep_analysis.py sections A1, A2, A4, A5; scripts/rep_pi0_analysis.py score_auroc / level_row / section_P3).
rep_analysis.Data is built for pi0.5 by pointing its loader at results/rep_pi05 (Data.policy stays the internal tag
'pi0' = "non-SmolVLA policy, re-plan 5, every finished episode of a cell is a replicate"; Data.name = 'pi0.5').
Text produced by the reused sections that says 'pi0' is rewritten to 'pi0.5' in the pi0.5 sections (it refers to the
re-plan-5 call count, which is the same for both).
Sections (main group 'campaign' = data/pi05_nominal/campaign6 + campaign6_rerun_b*; groups never pooled):
  F   failure counts: failures per task; scenes with 0 / 1 / 2 / 3 failures among their n replicates against the
      binomial expectation from the task failure rate (sum over cells of Binom(n_cell, p_task) pmf)
  A1, A2, A4, A5  = rep_analysis.py for pi0.5
  P2  per-cell comparison SmolVLA (x, exact replicates E) / pi0.5 (y)  -- same code as rep_pi0_analysis.section_P2,
      generalised to any two policies (section_cross); every run asserts that section_cross(SmolVLA, pi0)
      reproduces results/rep_pi0/campaign_P2_*.csv
  P3  level table, rows SmolVLA, pi0, pi0.5 (rep_pi0_analysis.section_P3)
  P4  per-cell comparison pi0 (x) / pi0.5 (y): Pearson / Spearman inside task (Fisher-pooled), task-centred Pearson,
      cell bootstrap within task; MH odds ratio; cross-policy replicate reference both ways; type agreement; and a
      three-row level table (SmolVLA, pi0, pi0.5: failure rate, pooled ICC, replicate reference m = 1) plus the
      three pairwise cell correlations
Statistics that are undefined on the current data (no failures in a task, too few cells) are shown as '-' and
counted; a section that cannot be computed at all is reported in the summary with its error, never silently dropped.
Out: results/rep_pi05/summary.md, results/rep_pi05/<group>_*.csv, results/rep_pi05/fig/.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import traceback
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rep_common as RC  # noqa: E402
import rep_analysis as RA  # noqa: E402
import rep_pi0_analysis as P0A  # noqa: E402
import g0b_pending as GP  # noqa: E402  [exp-G0B] G0B_PI0_PENDING=1: pi0 parts written as "not yet re-run"

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

import os  # noqa: E402
# [exp-P5] 2026-11-19 (campaign 9): output directory and noise-seed filter from the environment (rep_pi05_pipeline.sh).
# REP_PI05_SEEDS=0,1,2 -> LEGACY three-seed build (campaign 6 only; same sections and texts as the build of
# 2026-11-19 15:24, kept in results/rep_pi05_s012). Default (all seeds) -> campaign 6 + 9, with the new sections
# G (forward gate seeds 0-2 -> 3-5) and D (scene decomposition of the same-task AUROC, rep_decomp.py functions).
OUT = Path(os.environ.get("REP_PI05_OUT", str(RC.RUN / "results/rep_pi05")))
SEEDS = [int(x) for x in os.environ["REP_PI05_SEEDS"].split(",")] if os.environ.get("REP_PI05_SEEDS") else None
LEGACY = SEEDS == [0, 1, 2]
CAMPAIGN = os.environ.get("REP_PI05_CAMPAIGN")   # [exp-G0P] e.g. campaign6_valid (merged GPU-1 valid set)
OUT_PI0 = RC.RUN / "results/rep_pi0"
N_PLANNED = 500 * (len(SEEDS) if SEEDS else 6)
DECOMP_OUT = RC.RUN / "results/rep_decomp"
HIST_SEEDS, DEC_SEEDS = [0, 1, 2], [3, 4, 5]
f3, pct, fmt_ci = RA.f3, RA.pct, RA.fmt_ci
score_auroc, fmt_auc, _rowcorr = P0A.score_auroc, P0A.fmt_auc, P0A._rowcorr
PROBLEMS = []   # sections / statistics that could not be computed


def load_np(out_dir: Path, group: str):
    """= rep_analysis.load_pi0 with the results directory as a parameter."""
    eps = pd.read_csv(out_dir / "episodes.csv")
    if group not in ("all", "campaign_plus_extra"):
        eps = eps[eps.group == group].reset_index(drop=True)
    z = np.load(out_dir / "calls.npz", allow_pickle=False)
    f = {}
    keep = set(eps.uid)
    for i, k in enumerate(z["keys"]):
        if str(k) in keep:
            lo, hi = int(z["off"][i]), int(z["off"][i + 1])
            f[str(k)] = {n: z[n][lo:hi] for n in ["tce", "samp_var", "stac_energy"]}
    lab = {x["uid"]: x for x in RC.load_json_lines(out_dir / "labels.jsonl")} if (out_dir / "labels.jsonl").exists() else {}
    return eps, f, lab


def make_data(n_boot, out_dir: Path, group: str, name: str):
    """rep_analysis.Data for a non-SmolVLA policy whose tables live in out_dir (loader temporarily redirected)."""
    orig = RA.load_pi0
    RA.load_pi0 = lambda g: load_np(out_dir, g)
    try:
        D = RA.Data(n_boot, policy="pi0", group=group)
    finally:
        RA.load_pi0 = orig
    D.name = name
    D.out = out_dir
    D.fig_name = f"k_distribution_{group}"
    return D


def rename(lines, start):
    """rewrite 'pi0' -> 'pi0.5' in the markdown lines appended since index start (pi0.5 sections of reused code)."""
    for i in range(start, len(lines)):
        lines[i] = re.sub(r"\bpi0\b(?!\.5)", "pi0.5", lines[i])


def guarded(name, md, fn, *a):
    try:
        return fn(*a)
    except Exception as ex:  # noqa: BLE001
        tb = traceback.format_exc()
        print(f"SECTION {name} FAILED:\n{tb}", flush=True)
        PROBLEMS.append(f"{name}: {type(ex).__name__}: {str(ex)[:200]}")
        md.append(f"\n**{name}: not computable on the current data** ({type(ex).__name__}: {str(ex)[:200]}).\n")
        return None


# ------------------------------------------------------------------------------------------------ F: failure counts
def section_F(D, md, csvs):
    md.append(f"\n## F. Failure counts ({D.name}, group {D.group})\n")
    T = len(D.tasks)
    rows, rec = [], []
    tot = dict(eps=0, fail=0)
    for t in range(T):
        m = D.g_task == t
        n_t, k_t = int(D.n[m].sum()), int(D.k[m].sum())
        tot["eps"] += n_t
        tot["fail"] += k_t
        cells = int((D.n[m] > 0).sum())
        rows.append([RC.short_task(D.tasks[t]), cells, n_t, k_t, pct(k_t / n_t) if n_t else "-",
                     int(((D.k > 0) & m).sum()), int(((D.k >= 2) & m).sum())])
        rec.append(dict(task=D.tasks[t], cells=cells, episodes=n_t, failures=k_t, fail_rate=k_t / n_t if n_t else np.nan,
                        cells_with_failure=int(((D.k > 0) & m).sum()), cells_with_2plus=int(((D.k >= 2) & m).sum())))
    rows.append(["**all**", int((D.n > 0).sum()), tot["eps"], tot["fail"], pct(tot["fail"] / tot["eps"]) if tot["eps"] else "-",
                 int((D.k > 0).sum()), int((D.k >= 2).sum())])
    md.append(RC.fmt_table(rows, ["task", "cells", "episodes", "failures", "fail %", "cells with >= 1 failure",
                                  "cells with >= 2 failures"]))
    csvs["F_failures_per_task"] = pd.DataFrame(rec)
    # k distribution vs binomial with the task rate (per cell n), by n
    prate = {t: (D.k[D.g_task == t].sum() / D.n[D.g_task == t].sum()) if D.n[D.g_task == t].sum() else np.nan
             for t in range(T)}
    krows, kcsv = [], []
    for nv in sorted({int(x) for x in D.n if x >= 1}):
        m = D.n == nv
        obs = np.bincount(D.k[m].astype(int), minlength=nv + 1)[: nv + 1]
        exp = np.zeros(nv + 1)
        for gi in np.flatnonzero(m):
            exp += stats.binom.pmf(np.arange(nv + 1), nv, prate[int(D.g_task[gi])])
        krows.append([f"n = {nv}", int(m.sum())] + [f"{int(obs[j])} / {exp[j]:.1f}" for j in range(nv + 1)]
                     + ["" for _ in range(3 - nv)])
        for j in range(nv + 1):
            kcsv.append(dict(n=nv, k=j, cells=int(m.sum()), observed=int(obs[j]), expected_binomial=float(exp[j])))
    md.append("\nScenes (cells) by the number k of failures among their n finished replicates, observed / expected "
              "under a binomial with the cell's task failure rate (no scene effect):\n")
    md.append(RC.fmt_table(krows, ["replicates", "cells", "k = 0", "k = 1", "k = 2", "k = 3"]))
    csvs["F_k_vs_binomial"] = pd.DataFrame(kcsv)
    und = [RC.short_task(D.tasks[t]) for t in range(T) if D.n[D.g_task == t].sum() and D.k[D.g_task == t].sum() == 0]
    md.append(f"\nTasks without any failure so far (within-task statistics undefined there): {len(und)}"
              + (f" ({', '.join(und)})" if und else "") + ".\n")


# ------------------------------------------------------------------------------------------------ cross-policy
def cell_table(DA, DB, a, b):
    rows = []
    for gi, g in enumerate(DA.inits):
        nA, kA, nB, kB = int(DA.n[gi]), int(DA.k[gi]), int(DB.n[gi]), int(DB.k[gi])
        if nA >= 1 and nB >= 1:
            rows.append({"gi": gi, "task": int(DA.g_task[gi]), "task_name": g[0], "init": g[1], f"n_{a}": nA,
                         f"k_{a}": kA, f"n_{b}": nB, f"k_{b}": kB, "x": kA / nA, "y": kB / nB})
    return pd.DataFrame(rows, columns=["gi", "task", "task_name", "init", f"n_{a}", f"k_{a}", f"n_{b}", f"k_{b}", "x", "y"])


def section_cross(DA, DB, a, b, md, csvs, pre, n_boot, title):
    """= rep_pi0_analysis.section_P2 with the two policies as parameters (A = x, reference; B = y). a, b = column tags,
    DA.name / DB.name = display names. Same bootstrap (rng 20261118, cells within task), same estimators."""
    nA, nB = DA.name, DB.name
    md.append(f"\n## {title}. Cross-policy comparison per (task, init) cell: {nA} / {nB} ({DB.group} {nB} episodes)\n")
    assert DA.inits == DB.inits
    ct = cell_table(DA, DB, a, b)
    csvs[f"{pre}cells"] = ct
    if not len(ct):
        md.append(f"No cell has both {nA} and {nB} episodes.\n")
        return {}
    md.append(f"Cells with >= 1 replicate of both policies: {len(ct)} in {ct.task.nunique()} tasks; {nA} replicates "
              f"per cell {dict(sorted(Counter(ct[f'n_{a}']).items()))}, {nB} replicates per cell "
              f"{dict(sorted(Counter(ct[f'n_{b}']).items()))}. x = {nA} failure fraction, y = {nB} failure fraction.\n")
    rng = np.random.default_rng(20261118)
    T = len(DA.tasks)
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
    n_undef = Counter()
    for t in range(T):
        ix = idx_t[t]
        n = len(ix)
        if n == 0:
            continue
        xt, yt = x[ix], y[ix]
        res = dict(task=RC.short_task(DA.tasks[t]), cells=n, mean_x=float(xt.mean()), mean_y=float(yt.mean()))
        for nm, tr in (("pearson", lambda v: v), ("spearman", lambda v: stats.rankdata(v, axis=-1))):
            r = float(_rowcorr(tr(xt)[None], tr(yt)[None])[0]) if n >= 3 else np.nan
            bi = boot_idx[t]
            br = _rowcorr(tr(xt[bi]), tr(yt[bi])) if n >= 3 else np.full(n_boot, np.nan)
            res[nm] = r
            res[f"{nm}_lo"], res[f"{nm}_hi"] = RC.ci(br)
            if not np.isfinite(r):
                n_undef[nm] += 1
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
        a_, b_, c_, d_ = int((hs & hp).sum()), int((hs & ~hp).sum()), int((~hs & hp).sum()), int((~hs & ~hp).sum())
        tab_tot += np.array([[a_, b_], [c_, d_]])
        res.update({"hard_both": a_, f"hard_{a}_only": b_, f"hard_{b}_only": c_, "hard_neither": d_})
        mh_num += a_ * d_ / n
        mh_den += b_ * c_ / n
        hsb, hpb = xb >= 0.5, yb >= 0.5
        bmh_num += ((hsb & hpb).sum(1) * (~hsb & ~hpb).sum(1)) / n
        bmh_den += ((hsb & ~hpb).sum(1) * (~hsb & hpb).sum(1)) / n
        per[t] = res
        rows.append([res["task"], n, f"{res['mean_x']:.2f}", f"{res['mean_y']:.2f}",
                     f"{f3(res['pearson'], 2)} {fmt_ci((res['pearson_lo'], res['pearson_hi']), 1, 2)}",
                     f"{f3(res['spearman'], 2)} {fmt_ci((res['spearman_lo'], res['spearman_hi']), 1, 2)}",
                     f"{a_} / {b_} / {c_} / {d_}"])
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
                                  f"hard both / {nA} only / {nB} only / neither"]))
    md.append(f"\nWithin-task coefficients undefined (fewer than 3 cells, or x or y constant inside the task, e.g. a task "
              f"without any {nB} failure): Pearson {n_undef['pearson']}, Spearman {n_undef['spearman']} of {len(per)} "
              f"tasks; the Fisher pool uses only tasks with >= 4 cells and a defined coefficient. The task-centred "
              f"Pearson uses all cells (a task with constant y contributes zeros).\n")
    md.append(f"\nMantel-Haenszel odds ratio (hard for {nA} x hard for {nB}, strata = tasks, hard = failure fraction "
              f">= 0.5): {f3(mh, 2)} {fmt_ci(RC.ci(bmh), 1, 2)} (cell bootstrap within task; {int(np.isfinite(bmh).sum())} of "
              f"{n_boot} resamples defined).\n")
    corr = dict(task="pooled", cells=len(ct), pearson=fis["pearson"][0], pearson_lo=fis["pearson"][1][0],
                pearson_hi=fis["pearson"][1][1], spearman=fis["spearman"][0], spearman_lo=fis["spearman"][1][0],
                spearman_hi=fis["spearman"][1][1], pearson_centred=rc, pearson_centred_lo=RC.ci(brc)[0],
                pearson_centred_hi=RC.ci(brc)[1], mh_odds_ratio=mh, mh_lo=RC.ci(bmh)[0], mh_hi=RC.ci(bmh)[1],
                hard_both=int(tab_tot[0, 0]), **{f"hard_{a}_only": int(tab_tot[0, 1]), f"hard_{b}_only": int(tab_tot[1, 0])},
                hard_neither=int(tab_tot[1, 1]), tasks_pearson_undefined=n_undef["pearson"],
                tasks_spearman_undefined=n_undef["spearman"])
    csvs[f"{pre}correlation"] = pd.DataFrame(list(per.values()) + [corr])
    # cross-policy replicate reference
    xs = dict(zip(ct.gi, ct.x))
    ys = dict(zip(ct.gi, ct.y))
    eB = [(int(DB.g_task[DB.gix[g]]), DB.gix[g], int(r.fail), xs[DB.gix[g]])
          for g, d in DB.E.items() for r in d.values() if DB.gix[g] in xs]
    eA = [(int(DA.g_task[DA.gix[g]]), DA.gix[g], int(r.fail), ys[DA.gix[g]])
          for g, d in DA.E.items() for r in d.values() if DA.gix[g] in ys]
    RB, RA_ = score_auroc(DB, eB), score_auroc(DA, eA)
    md.append("\n**Cross-policy replicate reference** (same-task AUROC %, [init bootstrap], pairs inside task, ties 0.5):\n")
    md.append(f"- {nB} episodes scored by the {nA} failure fraction of their cell: {fmt_auc(RB)}")
    md.append(f"- {nA} {'exact-replicate ' if DA.policy == 'smolvla' else ''}episodes scored by the {nB} failure fraction "
              f"of their cell: {fmt_auc(RA_)}\n")
    csvs[f"{pre}cross_reference"] = pd.DataFrame([
        dict(scored=b, score=f"{a}_failure_fraction", auroc=RB["auc"], n_pairs=RB["n_pairs"], n_eps=RB["n_eps"],
             n_inits=RB["n_inits"], init_lo=RB["ci"]["init"][0], init_hi=RB["ci"]["init"][1]),
        dict(scored=a, score=f"{b}_failure_fraction", auroc=RA_["auc"], n_pairs=RA_["n_pairs"], n_eps=RA_["n_eps"],
             n_inits=RA_["n_inits"], init_lo=RA_["ci"]["init"][0], init_hi=RA_["ci"]["init"][1])])
    # failure-type agreement between policies
    tdA, tdB = defaultdict(Counter), defaultdict(Counter)
    for g, d in DA.E.items():
        for r in d.values():
            if r.fail:
                tdA[g[0]][r.type] += 1
    for g, d in DB.E.items():
        for r in d.values():
            if r.fail:
                tdB[g[0]][r.type] += 1
    G = len(DA.inits)
    A_, PE, N_ = np.zeros(G), np.zeros(G), np.zeros(G)
    conf = Counter()
    for g in DA.inits:
        FA = [r for r in DA.E.get(g, {}).values() if r.fail]
        FB = [r for r in DB.E.get(g, {}).values() if r.fail]
        if not FA or not FB:
            continue
        gi = DA.gix[g]
        nA_, nB_ = sum(tdA[g[0]].values()), sum(tdB[g[0]].values())
        pe = sum((tdA[g[0]][k] / nA_) * (tdB[g[0]][k] / nB_) for k in tdA[g[0]])
        for ra in FA:
            for rb in FB:
                A_[gi] += ra.type == rb.type
                PE[gi] += pe
                N_[gi] += 1
                conf[(ra.type, rb.type)] += 1
    ta = None
    if N_.sum():
        po, pe = A_.sum() / N_.sum(), PE.sum() / N_.sum()
        kap = (po - pe) / (1 - pe) if pe < 1 else np.nan
        Wk = DA.W["init"]
        bpo, bpe = (Wk @ A_) / np.maximum(Wk @ N_, 1e-12), (Wk @ PE) / np.maximum(Wk @ N_, 1e-12)
        bk = np.where((Wk @ N_ > 0) & (bpe < 1), (bpo - bpe) / np.maximum(1 - bpe, 1e-12), np.nan)
        md.append(f"**Failure-type agreement between the policies** (cells where both fail: {int((N_ > 0).sum())}; "
                  f"{int(N_.sum())} ({nA} failure, {nB} failure) pairs): observed {po:.3f} {fmt_ci(RC.ci(bpo))}, "
                  f"expected from the two task type distributions {pe:.3f}, kappa {f3(kap)} {fmt_ci(RC.ci(bk))} (init "
                  f"bootstrap). Pairs ({nA} type / {nB} type): " +
                  ", ".join(f"{x_}/{y_}: {n}" for (x_, y_), n in conf.most_common()) + "\n")
        ta = dict(cells=int((N_ > 0).sum()), pairs=int(N_.sum()), po=po, pe=pe, kappa=kap, kappa_lo=RC.ci(bk)[0],
                  kappa_hi=RC.ci(bk)[1])
        csvs[f"{pre}type_agreement"] = pd.DataFrame([ta])
    else:
        md.append("**Failure-type agreement between the policies:** no cell where both policies have a failure.\n")
    return dict(corr=corr, ref_B_by_A=RB, ref_A_by_B=RA_, type=ta, cells=len(ct))


def check_p2_pi0(DS, DP0, n_boot):
    """section_cross(SmolVLA, pi0) must reproduce results/rep_pi0/campaign_P2_*.csv (written by rep_pi0_analysis)."""
    md, cs = [], {}
    res = section_cross(DS, DP0, "smolvla", "pi0", md, cs, "", n_boot, "check")
    ref = pd.read_csv(OUT_PI0 / "campaign_P2_correlation.csv")
    new = cs["correlation"]
    mx = 0.0
    for col in ["cells", "mean_x", "mean_y", "pearson", "pearson_lo", "pearson_hi", "spearman", "spearman_lo",
                "spearman_hi", "hard_both", "hard_smolvla_only", "hard_pi0_only", "hard_neither"]:
        a_, b_ = ref[col].astype(float).values, new[col].astype(float).values
        same_nan = np.isnan(a_) == np.isnan(b_)
        assert same_nan.all(), col
        if np.isfinite(a_).any():
            mx = max(mx, float(np.nanmax(np.abs(a_ - b_))))
    for col in ["pearson_centred", "mh_odds_ratio", "mh_lo", "mh_hi"]:
        mx = max(mx, abs(float(ref[col].iloc[-1]) - float(new[col].iloc[-1])))
    rr = pd.read_csv(OUT_PI0 / "campaign_P2_cross_reference.csv")
    nr = cs["cross_reference"]
    for col in ["auroc", "n_pairs", "n_eps", "n_inits", "init_lo", "init_hi"]:
        mx = max(mx, float(np.max(np.abs(rr[col].astype(float).values - nr[col].astype(float).values))))
    tr = pd.read_csv(OUT_PI0 / "campaign_P2_type_agreement.csv")
    for col in ["cells", "pairs", "po", "pe", "kappa", "kappa_lo", "kappa_hi"]:
        mx = max(mx, abs(float(tr[col].iloc[0]) - float(cs["type_agreement"][col].iloc[0])))
    return mx, res


# ------------------------------------------------------------------------------------------------ P4 extras
def icc_of(csv_path):
    if not csv_path.exists():
        return None
    ic = pd.read_csv(csv_path)
    r = ic[ic.task == "pooled"]
    return r.iloc[0] if len(r) else None


def ref_of(csv_path):
    if not csv_path.exists():
        return None
    a2 = pd.read_csv(csv_path)
    a2 = a2[a2.score == "E_m1"]
    return a2.iloc[0] if len(a2) else None


def three_row_table(Ds, sub, md, csvs, pair_rows):
    md.append("\n### P4b. Three policies on the same 500 scenes (LIBERO-10)\n")
    srcs = {"SmolVLA": (RC.OUT / "A1_icc.csv", RC.OUT / "A2_reference_auroc.csv", "results/rep (A1, A2)"),
            "pi0": (OUT_PI0 / "campaign_A1_icc.csv", OUT_PI0 / "campaign_A2_reference_auroc.csv", "results/rep_pi0 (campaign)")}
    rows, rec = [], []
    for D in Ds:
        eps = [r for d in D.E.values() for r in d.values()]
        nf = sum(r.fail for r in eps)
        if D.name in srcs:
            ic, rf, src = icc_of(srcs[D.name][0]), ref_of(srcs[D.name][1]), srcs[D.name][2]
        else:
            ic = sub.get("A1_icc")
            ic = ic[ic.task == "pooled"].iloc[0] if ic is not None and len(ic) else None
            rf = sub.get("A2_reference_auroc")
            rf = rf[rf.score == "E_m1"].iloc[0] if rf is not None and len(rf) and (rf.score == "E_m1").any() else None
            src = "this run"
        cells = Counter(int(x) for x in D.n if x > 0)
        rows.append([D.name, len(eps), nf, pct(nf / len(eps)) if eps else "-", dict(sorted(cells.items())),
                     f"{f3(ic.icc_pair)} {fmt_ci((ic.icc_pair_init_lo, ic.icc_pair_init_hi))}" if ic is not None else "-",
                     f"{pct(rf.auroc)} {fmt_ci((rf.init_lo, rf.init_hi), 100, 1)} ({int(rf.n_pairs)} pairs)" if rf is not None else "-",
                     src])
        rec.append(dict(policy=D.name, episodes=len(eps), failures=nf, fail_rate=nf / len(eps) if eps else np.nan,
                        icc_pair=ic.icc_pair if ic is not None else np.nan,
                        icc_lo=ic.icc_pair_init_lo if ic is not None else np.nan,
                        icc_hi=ic.icc_pair_init_hi if ic is not None else np.nan,
                        ref_m1=rf.auroc if rf is not None else np.nan, ref_lo=rf.init_lo if rf is not None else np.nan,
                        ref_hi=rf.init_hi if rf is not None else np.nan, source=src))
    md.append(RC.fmt_table(rows, ["policy", "episodes (replicates used)", "failures", "fail %", "cells by replicates",
                                  "pooled pairwise ICC [init]", "replicate reference m=1, AUROC % [init]", "source"]))
    md.append("\nSmolVLA replicates = its exact replicates E (campaigns 1 + 2, up to 5-6 per cell); pi0 and pi0.5 = "
              "every finished episode of the cell (up to 3). The ICC and the m = 1 reference are not corrected for the "
              "different numbers of replicates (both are per-pair statistics, so the number of replicates changes only "
              "their precision).\n")
    csvs["P4_three_policies"] = pd.DataFrame(rec)
    md.append("\nPairwise per-cell correlations of the scene failure fractions (task-centred Pearson and Fisher-pooled "
              "Spearman within task, cell bootstrap within task):\n")
    md.append(RC.fmt_table(pair_rows, ["x policy", "y policy", "cells", "task-centred Pearson", "Spearman (Fisher, within task)",
                                       "y eps scored by x fraction, AUROC %", "x eps scored by y fraction, AUROC %", "source"]))


def pair_row(xn, yn, res, src):
    c = res["corr"]
    return [xn, yn, res["cells"], f"{f3(c['pearson_centred'], 2)} {fmt_ci((c.get('pearson_centred_lo', np.nan), c.get('pearson_centred_hi', np.nan)), 1, 2)}",
            f"{f3(c['spearman'], 2)} {fmt_ci((c['spearman_lo'], c['spearman_hi']), 1, 2)}",
            fmt_auc(res["ref_B_by_A"]), fmt_auc(res["ref_A_by_B"]), src]


# ------------------------------------------------------------------------------------------------ G: forward gate
def section_G(D, md, csvs):
    """History = noise seeds 0-2 (campaign 6), decisions = noise seeds 3-5 (campaign 9) of the same scene. Same
    definitions as rep_analysis.section_A6 (SmolVLA): 'refuse if >= j of the h = 3 history attempts failed', a refused
    failure saves its whole length (every failure runs to the step limit), evaluated / charged denominators, 95 %
    bootstrap over scenes within task (D.W['init'])."""
    md.append(f"\n## G. Forward gate: history = noise seeds 0-2, decisions = noise seeds 3-5 ({D.name})\n")
    G = len(D.inits)
    Wk = D.W["init"]
    hist_f = np.full(G, -1)
    acc = {k: np.zeros(G) for k in ["s", "f", "hs", "hf"]}
    for gi, g in enumerate(D.inits):
        d = {}
        for r in D.E.get(g, {}).values():
            d.setdefault(int(r.seed), r)
        if not all(s_ in d for s_ in HIST_SEEDS):
            continue
        ev = [d[s_] for s_ in DEC_SEEDS if s_ in d]
        if not ev:
            continue
        hist_f[gi] = sum(d[s_].fail for s_ in HIST_SEEDS)
        acc["s"][gi] = sum(1 - r.fail for r in ev)
        acc["f"][gi] = sum(r.fail for r in ev)
        acc["hs"][gi] = sum(1 - d[s_].fail for s_ in HIST_SEEDS)
        acc["hf"][gi] = sum(d[s_].fail for s_ in HIST_SEEDS)
    n_in = int((hist_f >= 0).sum())
    if n_in == 0:
        md.append("Not computable yet: no scene has all three history attempts AND at least one finished decision "
                  "attempt (campaign 9 has no finished episodes in this build).\n")
        return
    md.append(f"Scenes with all three history attempts and >= 1 finished decision attempt: {n_in} (decision attempts "
              f"{int((acc['s'] + acc['f']).sum())}).\n")
    # task failure rates (in-sample, all episodes of the task in this build) -> expected rate from the task alone
    trate = {}
    for t in range(len(D.tasks)):
        m = D.g_task == t
        trate[t] = D.k[m].sum() / max(D.n[m].sum(), 1)
    exp_g = np.array([trate[int(D.g_task[gi])] for gi in range(G)]) * (acc["s"] + acc["f"])
    rows, rec = [], []
    for j in range(4):
        m = (hist_f == j).astype(float)
        n_ = (acc["s"] + acc["f"]) * m
        k_ = acc["f"] * m
        e_ = exp_g * m
        N, K, Ex = n_.sum(), k_.sum(), e_.sum()
        bN, bK, bE = Wk @ n_, Wk @ k_, Wk @ e_
        r_ = np.where(bN > 0, bK / np.maximum(bN, 1e-12), np.nan)
        d_ = np.where(bN > 0, (bK - bE) / np.maximum(bN, 1e-12), np.nan)
        rows.append([j, int(m.sum()), int(N), int(K), pct(K / N) if N else "-", fmt_ci(RC.ci(r_), 100, 1) if N else "-",
                     pct(Ex / N) if N else "-", (f"{100 * (K - Ex) / N:+.1f} " + fmt_ci(RC.ci(d_), 100, 1)) if N else "-"])
        rec.append(dict(history_failures=j, scenes=int(m.sum()), attempts=int(N), failures=int(K),
                        fail_rate=K / N if N else np.nan, lo=RC.ci(r_)[0], hi=RC.ci(r_)[1],
                        expected_from_task_rate=Ex / N if N else np.nan, diff=(K - Ex) / N if N else np.nan,
                        diff_lo=RC.ci(d_)[0], diff_hi=RC.ci(d_)[1]))
    md.append("Failure rate of the later attempts (seeds 3-5) by the number of failed earlier attempts (seeds 0-2) of "
              "the same scene; 'task rate' = the in-sample failure rate of the scene's task (all seeds of this build), "
              "averaged over the same attempts = what the task alone predicts.\n")
    md.append(RC.fmt_table(rows, ["failed of seeds 0-2", "scenes", "later attempts", "later failures", "fail %",
                                  "[init]", "task rate %", "difference (points) [init]"]))
    csvs["G_later_failure_by_history"] = pd.DataFrame(rec)
    rows, out = [], []
    for j in (1, 2, 3):
        refuse = (hist_f >= j).astype(float)
        A = dict(acc, rs=acc["s"] * refuse, rf=acc["f"] * refuse)
        S = {k: v.sum() for k, v in A.items()}
        B = {k: Wk @ v for k, v in A.items()}
        m = dict(sr_eval=("rs", ["s"]), ft_eval=("rf", ["f"]), sr_charged=("rs", ["s", "hs"]), ft_charged=("rf", ["f", "hf"]))
        vals = {}
        for k_, (num, den) in m.items():
            dS = sum(S[x] for x in den)
            vals[k_] = (float(S[num] / dS) if dS else np.nan, RC.ci(B[num] / np.maximum(sum(B[x] for x in den), 1e-12)))
        rows.append([3, j, n_in, f"{int(S['s'])} / {int(S['f'])}", f"{int(S['rs'])} / {int(S['rf'])}",
                     f"{pct(vals['sr_eval'][0])} {fmt_ci(vals['sr_eval'][1], 100, 1)}",
                     f"{pct(vals['ft_eval'][0])} {fmt_ci(vals['ft_eval'][1], 100, 1)}",
                     f"{int(S['hs'])} / {int(S['hf'])}",
                     f"{pct(vals['sr_charged'][0])} {fmt_ci(vals['sr_charged'][1], 100, 1)}",
                     f"{pct(vals['ft_charged'][0])} {fmt_ci(vals['ft_charged'][1], 100, 1)}"])
        out.append(dict(h=3, j=j, n_inits=n_in, eval_succ=int(S["s"]), eval_fail=int(S["f"]), refused_succ=int(S["rs"]),
                        refused_fail=int(S["rf"]), hist_succ=int(S["hs"]), hist_fail=int(S["hf"]),
                        **{k: v[0] for k, v in vals.items()}, **{f"{k}_lo": v[1][0] for k, v in vals.items()},
                        **{f"{k}_hi": v[1][1] for k, v in vals.items()}))
    md.append("\nGate 'refuse the scene if >= j of the three history attempts (seeds 0-2) failed', applied to the decision "
              "attempts (seeds 3-5); definitions as results/rep/summary.md A6: a refused failure saves its whole length "
              "(every failure runs to the 500-step limit), so failing time avoided % = refused failures / failures; "
              "'evaluated' = denominators over the decision attempts; 'charged' = the three history attempts count as "
              "executed (their failing time in the denominator and not saved, their successes not refused). Main row: "
              "j = 2 ('at least two of three failed'). 95 % bootstrap over scenes within task.\n")
    md.append(RC.fmt_table(rows, ["h", "j", "scenes", "evaluated succ / fail", "refused succ / fail",
                                  "successes refused % (evaluated)", "failing time avoided % (evaluated)",
                                  "history succ / fail", "successes refused % (charged)", "failing time avoided % (charged)"]))
    csvs["G_gate"] = pd.DataFrame(out)


# ------------------------------------------------------------------------------------------------ D: scene decomposition
def section_D(D, md, csvs, sub):
    """Split of the same-task AUROC by scene, rows a-h, with scripts/rep_decomp.py (Decomp / run_policy unchanged)."""
    import rep_decomp as RD
    md.append(f"\n## D. Scene decomposition of the same-task AUROC ({D.name}; scripts/rep_decomp.py functions)\n")
    dets = [d_ for d_ in RD.TF_DETS if d_ in D.avail]
    logs = []
    df, tdf = RD.run_policy(D, "pi05", dets, {}, None, logs.append)
    # reproduction: row (a) with the pipeline bootstrap convention = P3 'STAC-Single same-task q=0.25'
    lt = sub.get("P3_level_table")
    chk = "-"
    if lt is not None:
        r3 = lt[(lt.policy == D.name) & (lt.stat == "stac_single_q025_same_task")]
        ra = df[(df.detector == "stac_single") & (df.stat == "deterministic") & (df.q == 0.25) & (df.contrast == "a")]
        if len(r3) and len(ra) and np.isfinite(r3.value.iloc[0]):
            dd = abs(float(ra.auroc.iloc[0]) - 100 * float(r3.value.iloc[0]))
            assert dd < 1e-9, dd
            chk = f"row (a) at q = 0.25 equals P3 'STAC-Single same-task q=0.25' (|diff| {dd:.1e})"
    sc = RD.Decomp(D, RA.cut_of(0.25, D)).scene_counts()
    md.append(f"{'; '.join(logs)}. Scene types from all replicates of this build: {sc}. Check: {chk}. Definitions "
              "(pairs inside one task; F = failure, S = at-risk success; scene types never-fail / always-fail / mixed "
              "from all replicates): see the docstring of scripts/rep_decomp.py. AUROC % [95 % init bootstrap].\n")
    for det in dets:
        md += [f"### {RD.NAMES[det]}\n", RD.block_table(df, det, "deterministic", RD.MAIN_ROWS, show_task=(det == "stac_single")), ""]
    md += ["Per task, STAC-Single (a / b / c):\n", RD.per_task_table(tdf, "stac_single", "deterministic"), ""]
    if not LEGACY and SEEDS is None and OUT == RC.RUN / "results/rep_pi05":
        DECOMP_OUT.mkdir(parents=True, exist_ok=True)
        df.to_csv(DECOMP_OUT / "decomp_pi05.csv", index=False)
        tdf.to_csv(DECOMP_OUT / "decomp_pi05_per_task.csv", index=False)
        md.append("Written: results/rep_decomp/decomp_pi05.csv, decomp_pi05_per_task.csv (the SmolVLA / pi0 files there "
                  "are not touched).\n")
    csvs["D_decomp"] = df


# ------------------------------------------------------------------------------------------------ main
def status_lines(dchk, lchk, DS, DP0):
    L = ["## Data status\n"]
    for src, s in dchk["status"].items():
        L.append(f"- pi0.5 {src} ({s['dir']}, group {s['group']}): {s['finished']} finished of {s['planned']} planned, "
                 f"crashed {s['crashed']}, per noise seed {s['per_seed']}.")
    L.append(f"- pi0.5 replicates per cell (cells x number of finished episodes), per group: {dchk.get('replicates_per_cell')}.")
    L.append(f"- Recording per source: {dchk.get('row_layout_per_source')}; main-group keys finished more than once: "
             f"{dchk.get('main_group_keys_finished_more_than_once')}; campaign6 lost (crashed) episodes: {dchk.get('main_crashed_keys')}.")
    sm = pd.read_csv(RC.OUT / "episodes.csv")
    built = json.loads((RC.OUT / "dataset_checks.json").read_text())["built"]
    L.append(f"- SmolVLA side = results/rep/ as built {built}: {len(sm)} LIBERO-10 episodes; exact replicates per cell "
             f"{dict(sorted(Counter(int(x) for x in DS.n).items()))}.")
    if DP0 is None:   # [exp-G0B]
        L.append(f"- {GP.PENDING_TEXT}.")
    else:
     b0 = json.loads((OUT_PI0 / "dataset_checks.json").read_text())["built"]
     L.append(f"- pi0 side = results/rep_pi0/ as built {b0} (group 'campaign', read only): {len(DP0.eps)} episodes, "
             f"replicates per cell {dict(sorted(Counter(int(x) for x in DP0.n).items()))}.")
    L.append("")
    c = dchk
    L.append(f"Checks passed (rep_pi05_dataset.py / rep_pi05_labels.py): all {c['calls']['episodes']} pi0.5 episodes have "
             f"meta policy pi05, replan 5, call_t every 5 steps, n_calls = ceil(T / 5) and 100 calls for every failure; "
             f"init-state md5 and fixture positions equal the SmolVLA campaign-1 seed-0 episode of the same cell in "
             f"{c['scene_vs_smolvla_c1_seed0']['episodes']} of {c['scene_vs_smolvla_c1_seed0']['episodes']}. Labeller "
             f"(unchanged v3): {lchk['episodes']} episodes, label success = record success in all, "
             f"{lchk['replay_cond_mismatch_steps']} replay step(s) where predicates disagree with the logged flag, "
             f"{lchk['replay_pred_errors']} predicate errors, min touch agreement {lchk['replay_min_touch_agree']:.3f}. "
             f"Deadlines from pi0.5's own successes per group ({lchk['successes_per_task_for_deadlines']}); with the "
             f"SmolVLA campaign-1 deadlines instead {lchk['type_disagreements_own_vs_smolvla_stats']} of "
             f"{lchk['episodes']} types change ({lchk['type_disagreement_pairs']}). Call-rate check: doubling n_calls "
             f"changes only {sorted(lchk['call_rate_check']['fields_changed_when_n_calls_doubled'])}.\n")
    L.append("Scores for pi0.5 as for pi0 (scripts/rep_features.py, r = 5, lean recording: tce, stac_single, acm, "
             "instr_gap; sample-based scores n/a). pi0.5 makes 100 calls per 500 steps (SmolVLA 50); every detector "
             "statistic compares rollouts of the same policy. In the reused A-section texts 'pi0.5 calls' = calls at "
             "re-plan 5.\n")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=RC.N_BOOT)
    ap.add_argument("--groups", default="campaign")
    a = ap.parse_args()
    t0 = time.time()
    dchk = json.loads((OUT / "dataset_checks.json").read_text())
    lchk = json.loads((OUT / "labels_checks.json").read_text())
    DS = RA.Data(a.n_boot, policy="smolvla")
    if GP.PENDING:   # [exp-G0B] pi0 not yet re-run: no pi0 input
        DP0, p2chk, r_sp0 = None, float("nan"), None
    else:
     DP0 = make_data(a.n_boot, OUT_PI0, "campaign", "pi0")
     DP0.out = RC.RUN / "scratch/pi05_prep/never_written"  # pi0 sections are not run here; guard against writes
     # always: the generalised cross-policy code run on (SmolVLA, pi0) must reproduce results/rep_pi0 P2 (its result
     # also gives the SmolVLA / pi0 row of the pairwise table, incl. the centred-Pearson interval not stored there)
     p2chk, r_sp0 = check_p2_pi0(DS, DP0, a.n_boot)
     print(f"check: section_cross(SmolVLA, pi0) vs results/rep_pi0/campaign_P2_*.csv max abs diff {p2chk}", flush=True)
     assert p2chk < 1e-12, p2chk
    eps_all = pd.read_csv(OUT / "episodes.csv")
    n_main = int((eps_all.group == "campaign").sum())
    banner = (f"**Complete data: {N_PLANNED} pi0.5 episodes (500 scenes x {N_PLANNED // 500} noise seeds).**" if n_main >= N_PLANNED else
              f"**PARTIAL DATA: {n_main} of {N_PLANNED} pi0.5 episodes of the main group are finished "
              f"(per noise seed {dict(sorted(Counter(eps_all[eps_all.group == 'campaign'].seed).items()))}). "
              f"Numbers will change; do not interpret them as final.**")
    md = ["# Replicate rollouts of a third policy (pi0.5) on LIBERO-10 and the SmolVLA / pi0 / pi0.5 comparisons\n",
          f"Built {time.strftime('%Y-%m-%d %H:%M')} by `bash scripts/rep_pi05_pipeline.sh` (rep_pi05_dataset.py, "
          f"rep_pi05_labels.py, rep_pi05_analysis.py; {a.n_boot} bootstrap resamples). {banner} Main group 'campaign' = "
          + (f"data/pi05_nominal/{CAMPAIGN} (merged GPU-1 valid set: campaign-6 GPU-1 episodes + GPU-1 re-runs of the "
             f"GPU-0 keys, scripts/rr_pi05_build_valid.py; GPU 0 is broken, DECISIONS.md 2026-11-19); NOTE: the SmolVLA "
             f"(results/rep) and pi0 (results/rep_pi0) sides of P2 / P3 / P4 are the builds that still contain GPU-0 "
             f"episodes; the " if CAMPAIGN else
             "data/pi05_nominal/campaign6 (lean recording) + campaign6_rerun_b* (re-runs of lost episodes); the " if LEGACY else
             f"data/pi05_nominal/campaign6 (noise seeds 0-2) + campaign9 (noise seeds 3-5, same scenes, same recording) + "
             f"their *_rerun_b* re-runs of lost episodes{'' if SEEDS is None else f'; noise seeds used: {SEEDS}'}; the ") +
          f"validation batch ('validation') is never pooled. Policy lerobot/pi05_libero_finetuned_v044 (bf16, re-plan "
          f"5, chunk 50, 10 flow steps), every episode on the scene of the SmolVLA campaign-1 seed-0 episode of its cell.\n"]
    md += status_lines(dchk, lchk, DS, DP0)
    if not GP.PENDING:   # [exp-G0B] (was: if True)
        md.append(f"Code check: the generalised cross-policy section run on (SmolVLA, pi0) reproduces "
                  f"results/rep_pi0/campaign_P2_correlation / cross_reference / type_agreement.csv (max abs diff {p2chk:.1e}).\n")
    csvs = {}
    for group in a.groups.split(","):
        n = int((eps_all.group == group).sum())
        md.append(f"\n# Group '{group}' ({n} pi0.5 episodes)" + ("" if group == "campaign" else
                                                                   " -- separate group, not pooled with the main campaign") + "\n")
        DP = make_data(a.n_boot, OUT, group, "pi0.5")
        if not len(DP.eps):
            md.append("No finished pi0.5 episodes in this group yet.\n")
            continue
        sub = {}
        nc = Counter(int(x) for x in DP.n)
        md.append(f"pi0.5 replicates per cell: {dict(sorted(nc.items()))} (cells x finished episodes); failures "
                  f"{int(DP.eps.fail.sum())} / {len(DP.eps)}; seeds {dict(sorted(Counter(DP.eps.seed).items()))}; sources "
                  f"{dict(Counter(DP.eps.source))}; recording {dict(Counter(DP.eps['mode']))}; scores available for every "
                  f"episode: {', '.join(DP.avail)}.\n")
        guarded("F", md, section_F, DP, md, sub)
        md.append(f"\n## P1. Replicate statistics for pi0.5 ({group})\n")
        s0 = len(md)
        A1 = guarded("A1", md, RA.section_A1, DP, md, sub)
        if A1 is not None:
            guarded("A2", md, RA.section_A2, DP, A1, md, sub)
        else:
            md.append("A2 needs A1: skipped.\n")
        guarded("A4", md, RA.section_A4, DP, md, sub)
        guarded("A5", md, RA.section_A5, DP, md, sub)
        rename(md, s0)
        cs2, cs4 = {}, {}
        r2 = guarded("P2", md, section_cross, DS, DP, "smolvla", "pi05", md, cs2, "", a.n_boot, "P2")
        sub.update({f"P2_{k}": v for k, v in cs2.items()})
        if GP.PENDING:   # [exp-G0B] P3 without pi0 + pending pi0 rows; P4 (pi0 / pi0.5) pending
            guarded("P3", md, P0A.section_P3, [DS, DP], md, sub, "")
            if "P3_level_table" in sub:
                lt = sub["P3_level_table"].copy()
                lt["status"] = GP.FINAL_TEXT
                sub["P3_level_table"] = pd.concat([lt, pd.DataFrame(GP.p3_pending_rows())], ignore_index=True)
            md.append(f"\n{GP.PENDING_TEXT} (row 'pi0' of P3).\n")
            md.append("\n## P4. pi0 / pi0.5 comparison\n")
            md.append(f"\n**{GP.PENDING_TEXT}.**\n")
            sub["P4_status"] = pd.DataFrame([dict(section="P4", status=GP.PENDING_TEXT)])
            r4 = None
            pairs = [["SmolVLA", "pi0"] + ["not yet re-run"] * 5 + [GP.PENDING_TEXT]]
        else:
         guarded("P3", md, P0A.section_P3, [DS, DP0, DP], md, sub, "")
         md.append("\n## P4. pi0 / pi0.5 comparison\n")
         r4 = guarded("P4", md, section_cross, DP0, DP, "pi0", "pi05", md, cs4, "", a.n_boot, "P4a")
         sub.update({f"P4_{k}": v for k, v in cs4.items()})
         pairs = [pair_row("SmolVLA", "pi0", r_sp0, "= results/rep_pi0 P2 (recomputed here, identical)")]
        if r2:
            pairs.append(pair_row("SmolVLA", "pi0.5", r2, "this run (P2)"))
        if r4:
            pairs.append(pair_row("pi0", "pi0.5", r4, "this run (P4a)"))
        guarded("P4b", md, three_row_table, [DS, DP] if GP.PENDING else [DS, DP0, DP], sub, md, sub, pairs)
        if GP.PENDING and "P4_three_policies" in sub:   # [exp-G0B] explicit pending pi0 row
            sub["P4_three_policies"] = pd.concat([sub["P4_three_policies"], pd.DataFrame([dict(
                policy="pi0", episodes=0, failures=0, fail_rate=np.nan, icc_pair=np.nan, icc_lo=np.nan, icc_hi=np.nan,
                ref_m1=np.nan, ref_lo=np.nan, ref_hi=np.nan, source=GP.PENDING_TEXT)])], ignore_index=True)
            md.append(f"\npi0 row of P4b: {GP.PENDING_TEXT}.\n")
        if not LEGACY and group == "campaign":
            guarded("G", md, section_G, DP, md, sub)
            guarded("D", md, section_D, DP, md, sub, sub)
        for k, v in sub.items():
            csvs[f"{group}_{k}"] = v
    for name, df in csvs.items():
        df.to_csv(OUT / f"{name}.csv", index=False)
    md.append("\n## Problems\n")
    md.append("Sections that could not be computed on the current data: " + ("; ".join(PROBLEMS) if PROBLEMS else "none") + ".\n")
    od = OUT.relative_to(RC.RUN)
    md.append(f"\nFiles: {od}/summary.md; csv: {', '.join(f'{od}/{n}.csv' for n in csvs)}; "
              f"{od}/fig/k_distribution_<group>.png/.pdf (when >= 2 replicates exist); episodes.csv, calls.npz, "
              f"labels.jsonl, dataset_checks.json, labels_checks.json. Analysis time {time.time() - t0:.0f} s.\n")
    RC.atomic_write_text(OUT / "summary.md", "\n".join(md))
    print(f"[{time.strftime('%H:%M:%S')}] pi0.5 analysis done in {time.time() - t0:.0f}s; problems: {PROBLEMS or 'none'}", flush=True)


if __name__ == "__main__":
    main()
