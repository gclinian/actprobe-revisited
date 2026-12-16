"""Figures of phase 2, batch 1 (addendum A; EXPLORATORY), from the tables of b1_pairing.py.

  fig_pairing.{pdf,png}   two panels (c = 13 left, c = 25 right): M6 - M4, M7 - M6, M7 - M4 (LSTM) under within-scene,
                          cross-scene and same-task pairs, 95 % [init] intervals, grey band = +/- delta = 0.03
  fig_pairing_D.{pdf,png} D and restricted D (M6 - M4, cross minus within) for both cutoffs; LSTM filled, LR open

  $COMP_PY -B complementarity/scripts/b1_figures.py [--res <dir with paired_contrasts.csv>] [--out <dir>]
Colours: Okabe-Ito (colour-blind safe) with a different marker per pairing (identity is never colour alone).
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DELTA = 0.03
PAIRINGS = [("within-scene", "#0072B2", "o"), ("cross-scene", "#E69F00", "s"), ("same-task", "#009E73", "^")]
CONTRASTS = ["M6 - M4", "M7 - M6", "M7 - M4"]
CLABEL = {"M6 - M4": "M6 − M4\n(initial image)", "M7 - M6": "M7 − M6\n(continued vision)",
          "M7 - M4": "M7 − M4\n(total vision)"}


def style():
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8, "xtick.labelsize": 7.5,
                         "ytick.labelsize": 7.5, "legend.fontsize": 7.5, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": "#555555", "pdf.fonttype": 42})


def save(fig, out: Path, name: str):
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(out / f"{name}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    for ext in ("pdf", "png"):
        sz = (out / f"{name}.{ext}").stat().st_size
        assert sz < 500_000, f"{name}.{ext} is {sz} bytes"
        print(f"{name}.{ext}: {sz / 1e3:.0f} kB")


def fig_pairing(pc: pd.DataFrame, out: Path):
    x = pc[(pc.probe == "lstm") & pc.quantity.isin(CONTRASTS)]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.7), sharey=True)
    lim = max(abs(x.init_lo).max(), abs(x.init_hi).max()) * 1.08
    for ax, c in zip(axes, (13, 25)):
        ax.axvspan(-DELTA, DELTA, color="#e6e6e6", zorder=0, lw=0)
        ax.axvline(0, color="#555555", lw=0.8, zorder=1)
        for i, q in enumerate(CONTRASTS):
            for j, (pn, col, mk) in enumerate(PAIRINGS):
                r = x[(x.cutoff == c) & (x.quantity == q) & (x.pairing == pn)].iloc[0]
                y = i + (j - 1) * 0.24
                ax.plot([r.init_lo, r.init_hi], [y, y], color=col, lw=2, solid_capstyle="round", zorder=2)
                ax.plot(r.point, y, marker=mk, color=col, ms=5.5, mec="white", mew=0.8, ls="none", zorder=3,
                        label=pn if (i == 0 and c == 13) else None)
        ax.set_xlim(-lim, lim)
        ax.set_yticks(range(len(CONTRASTS)))
        ax.set_yticklabels([CLABEL[q] for q in CONTRASTS])
        Tw = x[(x.cutoff == c) & (x.pairing == "within-scene")].iloc[0]
        Tx = x[(x.cutoff == c) & (x.pairing == "cross-scene")].iloc[0]
        ax.set_title(f"c = {c} calls  (within {int(Tw.n_pairs):,} pairs / {int(Tw.n_scenes)} scenes;\n"
                     f"cross {int(Tx.n_pairs):,} pairs / {int(Tx.n_scenes)} scenes)")
        ax.set_xlabel("difference in AUROC (0–1 scale)")
        ax.grid(axis="x", color="#eeeeee", lw=0.6)
    axes[0].invert_yaxis()          # shared y axis: invert once (first contrast on top)
    from matplotlib.patches import Patch
    h, l = axes[0].get_legend_handles_labels()
    h.append(Patch(color="#e6e6e6", lw=0))
    l.append("±δ = ±0.03")
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.legend(h, l, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.0),
               title="pairs (LSTM, seed mean, 95% [init] CI)", title_fontsize=7)
    save(fig, out, "fig_pairing")


def fig_D(pc: pd.DataFrame, out: Path):
    x = pc[pc.quantity.str.startswith(("D = (M6 - M4)", "D restricted = (M6 - M4)"))]
    fig, ax = plt.subplots(figsize=(3.4, 2.0))
    ax.axvspan(-DELTA, DELTA, color="#e6e6e6", zorder=0, lw=0)
    ax.axvline(0, color="#555555", lw=0.8)
    labels = []
    k = 0
    for c in (13, 25):
        for lab, pre, col, mk in (("D", "D = ", "#0072B2", "o"), ("D restricted", "D restricted = ", "#D55E00", "D")):
            for probe, dy in (("lstm", -0.15), ("lr", 0.15)):
                r = x[(x.cutoff == c) & (x.probe == probe) & x.quantity.str.startswith(pre)].iloc[0]
                y = k + dy
                ax.plot([r.init_lo, r.init_hi], [y, y], color=col, lw=2 if probe == "lstm" else 1.2,
                        solid_capstyle="round")
                ax.plot(r.point, y, marker=mk, ms=5, color=col, mfc=col if probe == "lstm" else "white", mew=1,
                        ls="none")
            labels.append(f"{lab}, c = {c}")
            k += 1
    ax.set_yticks(range(k))
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlabel("D = (M6 − M4)[cross] − (M6 − M4)[within]")
    ax.set_title("filled: LSTM, open: LR; 95% [init] CI; grey: ±δ", fontsize=7, color="#555555")
    fig.tight_layout()
    save(fig, out, "fig_pairing_D")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    w = os.environ.get("COMP_WORK", "")
    ap.add_argument("--res", default=f"{w}/out/06_pairing")
    ap.add_argument("--out", default=f"{w}/out/06_pairing/figures")
    a = ap.parse_args()
    style()
    pc = pd.read_csv(Path(a.res) / "paired_contrasts.csv")
    fig_pairing(pc, Path(a.out))
    fig_D(pc, Path(a.out))


if __name__ == "__main__":
    main()
