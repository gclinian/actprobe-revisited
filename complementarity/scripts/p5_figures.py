"""Figure of the pi0.5 replication (X3; EXPLORATORY, addendum C), from side_by_side.csv of p5_eval.py side.

  fig_second_policy.{pdf,png}   two panels (aligned cutoffs: SmolVLA c = 13 / pi0.5 c' = 26 = 130 env steps, and
                                SmolVLA c = 25 / pi0.5 c' = 50 = 250 env steps): M6 - M4, M7 - M6, M7 - M4, LSTM,
                                same-scene pairs, running max, mean of 3 training seeds, 95 % [init] intervals;
                                SmolVLA and pi0.5 side by side; centred on zero; grey band = +/- delta = 0.03

  $COMP_PY -B complementarity/scripts/p5_figures.py [--res <dir with side_by_side.csv>] [--out <dir>]
Colours: Okabe-Ito (colour-blind safe) with a different marker per policy (identity is never colour alone).
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

DELTA = 0.03
POLICIES = [("SmolVLA", "smolvla", "#0072B2", "o"), ("π0.5", "pi05", "#D55E00", "D")]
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


def fig_second_policy(sb: pd.DataFrame, out: Path):
    x = sb[sb.cutoff_role == "aligned"]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.8), sharey=True)
    lim = max(x[["smolvla_lo", "smolvla_hi", "pi05_lo", "pi05_hi"]].abs().max()) * 1.08
    for ax, (cs, cp) in zip(axes, ((13, 26), (25, 50))):
        ax.axvspan(-DELTA, DELTA, color="#e6e6e6", zorder=0, lw=0)
        ax.axvline(0, color="#555555", lw=0.8, zorder=1)
        for i, q in enumerate(CONTRASTS):
            r = x[(x.smolvla_c == cs) & (x.contrast == q)].iloc[0]
            for j, (lab, pre, col, mk) in enumerate(POLICIES):
                y = i + (j - 0.5) * 0.3
                ax.plot([r[f"{pre}_lo"], r[f"{pre}_hi"]], [y, y], color=col, lw=2, solid_capstyle="round", zorder=2)
                ax.plot(r[f"{pre}_point"], y, marker=mk, color=col, ms=5.5, mec="white", mew=0.8, ls="none",
                        zorder=3, label=lab if (i == 0 and cs == 13) else None)
        ax.set_xlim(-lim, lim)
        ax.set_yticks(range(len(CONTRASTS)))
        ax.set_yticklabels([CLABEL[q] for q in CONTRASTS])
        r0 = x[x.smolvla_c == cs].iloc[0]
        ax.set_title(f"{10 * cs} env steps\n"
                     f"SmolVLA c = {cs} calls: {int(r0.smolvla_n_pairs):,} pairs / {int(r0.smolvla_n_scenes)} scenes\n"
                     f"π0.5 c′ = {cp} calls: {int(r0.pi05_n_pairs)} pairs / {int(r0.pi05_n_scenes)} scenes",
                     fontsize=7.5)
        ax.set_xlabel("difference in same-scene AUROC (0–1 scale)")
        ax.grid(axis="x", color="#eeeeee", lw=0.6)
    axes[0].invert_yaxis()
    from matplotlib.patches import Patch
    h, l = axes[0].get_legend_handles_labels()
    h.append(Patch(color="#e6e6e6", lw=0))
    l.append("±δ = ±0.03")
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.0),
               title="policy (LSTM, running max, mean of 3 seeds, 95% [init] CI)", title_fontsize=7)
    save(fig, out, "fig_second_policy")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    w = os.environ.get("COMP_WORK", "")
    ap.add_argument("--res", default=f"{w}/out/08_second_policy")
    ap.add_argument("--out", default=f"{w}/out/08_second_policy/figures")
    a = ap.parse_args()
    style()
    fig_second_policy(pd.read_csv(Path(a.res) / "side_by_side.csv"), Path(a.out))


if __name__ == "__main__":
    main()
