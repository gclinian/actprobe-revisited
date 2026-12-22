"""Figures A and B of the training-length and data-amount supplement (docs/plan/PLAN_GF_LEARNING.md section 7).

  source <mirror>/complementarity/env.sh
  nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning_figs.py --dir $COMP_WORK/out/gf_learning/gf_learning_v1
  nice -n 10 $COMP_PY -B complementarity/scripts/gf_learning_figs.py --selftest-dir     # synthetic self-test outputs

Reads ONLY the small result files written by gf_learning_eval.py (history.csv.gz, fits.csv, metrics.csv,
contrasts.csv) from the directory and writes fig_A.pdf / fig_A.png and fig_B.pdf / fig_B.png into the same directory.
No score is recomputed here. After drawing, the plotted content is checked against the tables (check_drawn); a
mismatch exits with status 1.

Figure A: columns GF4, GF6, GF7 (true labels, 100 % data); rows train BCE, validation BCE, validation same-scene
AUROC (x 100); one line per grid cell = median over the 15 (fold, seed) fits with the interquartile band; x = epoch
1..100 (axis labelled from 1); bottom row: A10 stop epochs (every fit that stopped) and, for each rule (A10, A100,
A-rank, U700), the epoch of the weights of the 15 selected fits.
Figure B: left, test same-scene AUROC x 100 (rule A100) against the number of training scenes (80, 160, 240, 320) for
GF4 and GF7 with 95 % intervals and the chance line at 50; right, GF7 - GF4 per fraction with 95 % interval and the
zero line (both lines explained in the note). Subsets 2 and 3 (when present) as lighter markers.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

GROUPS = ("GF4", "GF6", "GF7")
COL = {"GF4": "#2B4F95", "GF6": "#8C8C8C", "GF7": "#980D2B"}          # dark blue, grey, wine red
MARK = {"GF4": "o", "GF6": "^", "GF7": "s"}
CFGS = ("lr0.001_wd0.0001", "lr0.001_wd0.01", "lr0.0003_wd0.0001", "lr0.0003_wd0.01")
CFG_LABEL = {"lr0.001_wd0.0001": "lr 1e-3, wd 1e-4", "lr0.001_wd0.01": "lr 1e-3, wd 1e-2",
             "lr0.0003_wd0.0001": "lr 3e-4, wd 1e-4", "lr0.0003_wd0.01": "lr 3e-4, wd 1e-2"}
CFG_LS = dict(zip(CFGS, ("-", "--", ":", "-.")))
FRACTIONS = (25, 50, 75, 100)
SCENES = {25: 80, 50: 160, 75: 240, 100: 320}

plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9, "xtick.labelsize": 8,
                     "ytick.labelsize": 8, "legend.fontsize": 8, "axes.spines.top": False,
                     "axes.spines.right": False, "pdf.fonttype": 42, "axes.grid": True, "grid.color": "#e6e6e6",
                     "grid.linewidth": 0.6})


EPOCH_ITEMS = (("A10 stop", None, "a10_stop_epoch"), ("A10 selected", "A10", "a10_epoch"),
               ("A100 selected", "A100", "a100_epoch"), ("A-rank selected", "ARANK", "arank_epoch"),
               ("U700 selected", "U700", "u700_epoch"))
EPOCH_TICKS = (1, 20, 40, 60, 80, 100)


def fig_a(dirp: Path) -> dict:
    fits = pd.read_csv(dirp / "fits.csv", dtype={"labels": str})
    hist = pd.read_csv(dirp / "history.csv.gz")
    f = fits[(fits.labels == "true") & (fits.fraction == 100)]
    h = hist.merge(f[["id", "group", "cfg"]], on="id")
    fig, ax = plt.subplots(4, 3, figsize=(7.2, 8.8), sharex="col",
                           gridspec_kw=dict(height_ratios=[1, 1, 1, 0.95], hspace=0.18, wspace=0.28))
    rows = (("train_bce", "train BCE", 1), ("val_bce", "validation BCE", 1),
            ("val_auroc", "validation same-scene\nAUROC (×100)", 100))
    drawn = dict(epoch_rows={}, xlim={}, xticks={})
    ylim = {}
    for ri, (col, _, sc) in enumerate(rows):
        x = h[col].to_numpy() * sc
        x = x[np.isfinite(x)]
        if len(x):
            lo, hi = np.percentile(x, [0.5, 99.5])
            pad = 0.05 * (hi - lo + 1e-9)
            ylim[col] = (lo - pad, hi + pad)
    for gi, g in enumerate(GROUPS):
        hg = h[h.group == g]
        for ri, (col, lab, sc) in enumerate(rows):
            a = ax[ri, gi]
            for c in CFGS:
                hc = hg[hg.cfg == c]
                if hc.empty:
                    continue
                q = hc.groupby("epoch")[col].quantile([0.25, 0.5, 0.75]).unstack() * sc
                a.fill_between(q.index, q[0.25], q[0.75], color=COL[g], alpha=0.10, lw=0)
                a.plot(q.index, q[0.5], color=COL[g], ls=CFG_LS[c], lw=1.4, label=CFG_LABEL[c])
            if col in ylim:
                a.set_ylim(*ylim[col])
            if col == "val_auroc":
                a.axhline(50, color="#555555", lw=0.8, ls=(0, (2, 2)))
            if gi == 0:
                a.set_ylabel(lab)
            if ri == 0:
                a.set_title(g, color=COL[g], fontweight="bold")
        # epoch distributions
        a = ax[3, gi]
        fg = f[f.group == g]
        rng = np.random.default_rng(gi)
        top = len(EPOCH_ITEMS) - 1
        for k, (nm, rule, col) in enumerate(EPOCH_ITEMS):
            pick = (fg.a10_stopped.astype(str) == "True") if rule is None else (fg[f"selected_{rule}"] == 1)
            v = pd.to_numeric(fg.loc[pick, col], errors="coerce").dropna().to_numpy()
            y = top - k + rng.uniform(-0.18, 0.18, len(v))
            sc_ = a.scatter(v, y, s=9, color=COL[g], alpha=0.6, lw=0, marker=MARK[g])
            drawn["epoch_rows"][(g, nm)] = sorted(np.asarray(sc_.get_offsets())[:, 0].tolist())
            if len(v):
                a.plot([np.median(v)] * 2, [top - k - 0.32, top - k + 0.32], color="#222222", lw=1.6)
        a.set_yticks(list(range(top, -1, -1)))
        a.set_yticklabels([x[0] for x in EPOCH_ITEMS] if gi == 0 else [])
        a.set_ylim(-0.6, top + 0.6)
        a.set_xlim(0.5, 101)
        a.set_xticks(EPOCH_TICKS)
        a.set_xlabel("epoch")
        drawn["xlim"][g] = a.get_xlim()
        drawn["xticks"][g] = [float(t) for t in a.get_xticks()]
        a.grid(axis="y", visible=False)
    from matplotlib.lines import Line2D
    hd = [Line2D([], [], color="#333333", ls=CFG_LS[c], lw=1.4) for c in CFGS]
    fig.legend(hd, [CFG_LABEL[c] for c in CFGS], loc="upper center", ncol=4, frameon=False, handlelength=2.6,
               bbox_to_anchor=(0.5, 0.045), title="grid cell: median over the 15 (fold, seed) fits, band = IQR",
               title_fontsize=8)
    fig.text(0.5, -0.025, "bottom row: dots = fits (A10 stop: every fit that stopped; A10 / A100 / A-rank / U700: epoch "
             "of the weights of the 15 selected fits); black tick = median", ha="center", va="top", fontsize=7,
             color="#444444")
    for e in ("pdf", "png"):
        fig.savefig(dirp / f"fig_A.{e}", bbox_inches="tight", dpi=200)
    plt.close(fig)
    return drawn


def fig_b(dirp: Path) -> dict:
    met = pd.read_csv(dirp / "metrics.csv", keep_default_na=False, na_values=[""], dtype={"labels": str})
    con = pd.read_csv(dirp / "contrasts.csv", keep_default_na=False, na_values=[""], dtype={"labels": str})
    m = met[(met.labels == "true") & (met.rule == "A100") & (met.role == "estimate")].copy()
    m["subset"] = m.subset.astype(str)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw=dict(width_ratios=[1.25, 1], wspace=0.32))
    off = {"GF4": -7, "GF7": 7}
    for g in ("GF4", "GF7"):
        xs, ys, lo, hi = [], [], [], []
        for p in FRACTIONS:
            r = m[(m.group == g) & (m.fraction == p) & (m.subset == ("0" if p == 100 else "1"))]
            if len(r):
                r = r.iloc[0]
                xs.append(SCENES[p] + off[g])
                ys.append(100 * r.estimate)
                lo.append(100 * (r.estimate - r.ci_lo))
                hi.append(100 * (r.ci_hi - r.estimate))
        a1.errorbar(xs, ys, yerr=[lo, hi], color=COL[g], marker=MARK[g], ms=6, lw=1.8, capsize=2.5, elinewidth=1.1,
                    zorder=3)
        for u, dx in (("2", 16), ("3", 22)):
            for p in (25, 50, 75):
                r = m[(m.group == g) & (m.fraction == p) & (m.subset == u)]
                if len(r):
                    r = r.iloc[0]
                    a1.errorbar([SCENES[p] + off[g] + np.sign(off[g]) * dx], [100 * r.estimate],
                                yerr=[[100 * (r.estimate - r.ci_lo)], [100 * (r.ci_hi - r.estimate)]],
                                color=COL[g], marker=MARK[g], ms=4, alpha=0.35, lw=0, elinewidth=0.9, capsize=1.5,
                                mfc="white")
        if ys:
            a1.annotate(g, (xs[-1], ys[-1]), xytext=(10, 0 if g == "GF7" else -2), textcoords="offset points",
                        color=COL[g], fontweight="bold", va="center")
    a1.axhline(50, color="#555555", lw=0.8, ls=(0, (2, 2)))
    a1.set_xticks([SCENES[p] for p in FRACTIONS])
    a1.set_xticklabels([f"{SCENES[p]}\n({p}%)" for p in FRACTIONS])
    a1.set_xlim(38, 370)          # leftmost open marker (GF4, 25 %, subset 3) sits at 51: keep it inside the axes
    a1.set_xlabel("training scenes per fold")
    a1.set_ylabel("test same-scene AUROC (×100)\nrule A100")
    cm = con[con.labels == "true"].set_index("id")
    xs, ys, lo, hi = [], [], [], []
    for p in FRACTIONS:
        k = f"B-D{p}"
        if k in cm.index and np.isfinite(cm.loc[k, "estimate"]):
            r = cm.loc[k]
            xs.append(SCENES[p])
            ys.append(100 * r.estimate)
            lo.append(100 * (r.estimate - r.ci_lo))
            hi.append(100 * (r.ci_hi - r.estimate))
    a2.errorbar(xs, ys, yerr=[lo, hi], color="#333333", marker="D", ms=5, lw=1.6, capsize=2.5, elinewidth=1.1,
                zorder=3)
    for u, dx in (("u2", 14), ("u3", 24)):
        for p in (25, 50, 75):
            k = f"B-D{p}-{u}"
            if k in cm.index and np.isfinite(cm.loc[k, "estimate"]):
                r = cm.loc[k]
                a2.errorbar([SCENES[p] + dx], [100 * r.estimate],
                            yerr=[[100 * (r.estimate - r.ci_lo)], [100 * (r.ci_hi - r.estimate)]], color="#333333",
                            marker="D", ms=3.5, alpha=0.35, lw=0, elinewidth=0.9, capsize=1.5, mfc="white")
    a2.axhline(0, color="#555555", lw=0.8, ls=(0, (2, 2)))
    a2.set_xticks([SCENES[p] for p in FRACTIONS])
    a2.set_xticklabels([str(SCENES[p]) for p in FRACTIONS])
    a2.set_xlim(50, 370)
    a2.set_xlabel("training scenes per fold")
    a2.set_ylabel("GF7 − GF4 (points)")
    note = "dashed lines: chance (50, left); zero difference (right)"
    if any(k.endswith(("-u2", "-u3")) for k in cm.index):
        note += "; open markers: subsets 2 and 3"
    a1.text(0.0, -0.36, note, transform=a1.transAxes, ha="left", va="top", fontsize=7, color="#555555")
    hl = {nm: [float(ln.get_ydata()[0]) for ln in ax_.get_lines() if list(ln.get_xdata()) == [0, 1]
               and len(set(ln.get_ydata())) == 1] for nm, ax_ in (("left", a1), ("right", a2))}
    for e in ("pdf", "png"):
        fig.savefig(dirp / f"fig_B.{e}", bbox_inches="tight", dpi=200)
    plt.close(fig)
    return dict(note=note, hlines=hl)


def check_drawn(dirp: Path, da: dict, db: dict) -> list:
    """The plotted content against the tables: every epoch row of figure A holds exactly the epochs of fits.csv (A10
    stop: every stopped fit; each rule: the selected fits), the epoch axis starts at 1, and the note of figure B names
    both reference lines that are drawn."""
    fits = pd.read_csv(dirp / "fits.csv", dtype={"labels": str})
    f = fits[(fits.labels == "true") & (fits.fraction == 100)]
    bad = []
    required = (("A10 stop", None, "a10_stop_epoch"), ("A10 selected", "A10", "a10_epoch"),
                ("A100 selected", "A100", "a100_epoch"), ("A-rank selected", "ARANK", "arank_epoch"),
                ("U700 selected", "U700", "u700_epoch"))         # plan section 7, independent of EPOCH_ITEMS
    for g in GROUPS:
        fg = f[f.group == g]
        for nm, rule, col in required:
            pick = (fg.a10_stopped.astype(str) == "True") if rule is None else (fg[f"selected_{rule}"] == 1)
            want = sorted(pd.to_numeric(fg.loc[pick, col], errors="coerce").dropna().astype(float).tolist())
            got = da["epoch_rows"].get((g, nm))
            if got != want:
                bad.append(f"figure A {g} {nm}: drawn {got} != table {want}")
            n_fs = fg[["fold", "seed"]].drop_duplicates().shape[0]
            if rule is not None and (len(want) > n_fs if rule == "ARANK" else len(want) != n_fs):
                bad.append(f"figure A {g} {nm}: {len(want)} selected fits, expected one per (fold, seed)")
        lo = da["xlim"][g][0]
        vis = [t for t in da["xticks"][g] if da["xlim"][g][0] <= t <= da["xlim"][g][1]]
        if not (0 < lo <= 1) or min(vis) != 1:
            bad.append(f"figure A {g}: epoch axis starts at {lo}, first tick {min(vis)} (epochs are labelled from 1)")
    if db["hlines"]["left"] != [50] or db["hlines"]["right"] != [0]:
        bad.append(f"figure B reference lines {db['hlines']}")
    if "chance (50" not in db["note"] or "zero" not in db["note"]:
        bad.append(f"figure B note does not explain both reference lines: {db['note']!r}")
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dir")
    g.add_argument("--selftest-dir", action="store_true",
                   help="use $COMP_WORK/out/gf_learning/gf_learning_selftest/formal (synthetic self-test outputs)")
    a = ap.parse_args()
    if a.selftest_dir:
        d = Path(os.environ["COMP_WORK"]) / "out" / "gf_learning" / "gf_learning_selftest" / "formal"
    else:
        d = Path(a.dir)
    for n in ("history.csv.gz", "fits.csv", "metrics.csv", "contrasts.csv"):
        if not (d / n).exists():
            raise SystemExit(f"missing {n} in the given directory")
    da = fig_a(d)
    db = fig_b(d)
    print("written: fig_A.pdf, fig_A.png, fig_B.pdf, fig_B.png")
    bad = check_drawn(d, da, db)
    for b in bad:
        print("CHECK FAILED: " + b)
    if bad:
        raise SystemExit(1)
    print("check_drawn: passed (figure A epoch rows equal fits.csv, epoch axis from 1; figure B lines and note)")


if __name__ == "__main__":
    main()
