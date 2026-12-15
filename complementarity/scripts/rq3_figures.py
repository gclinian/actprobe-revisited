"""RQ3 figures (W5b) from the result tables of rq3_eval.py.

  $COMP_PY -B complementarity/scripts/rq3_figures.py --res $COMP_WORK/out/03_rq3_vision --out $COMP_WORK/out/03_rq3_vision/figures

  fig_rq3_auroc.{pdf,png}   same-scene AUROC of M1..M7 (LSTM and logistic regression) at c = 13 and c = 25, 95 % [init]
                            intervals, STAC-Single as a reference line (auroc_main.csv)
  fig_rq3_delta.{pdf,png}   forest plot: Delta-Vision (primary and secondary), M5 - M1, M4 - M1, the shuffled-label
                            M7 - M6, the visual-swap effect (M7 and the M6 reference), with the +/- delta band
                            (delta_vision_main.csv, contrasts_negctl_M6M7.csv, swap_main_lstm_M7.csv, swap_main_lstm_M6.csv)
Unit: AUROC on the 0-1 scale (differences too). Colours: Okabe-Ito (colour-blind safe).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OI = dict(blue="#0072B2", orange="#E69F00", green="#009E73", red="#D55E00", purple="#CC79A7", sky="#56B4E9",
          grey="#7F7F7F", black="#000000")
DELTA = 0.03
GROUPS = ["M1", "M2", "M3", "M4", "M5", "M6", "M7"]
GLABEL = {"M1": "M1\nA", "M2": "M2\nP", "M3": "M3\nV0, Vt", "M4": "M4\nA, P", "M5": "M5\nA,\nV0, Vt",
          "M6": "M6\nA, P,\nV0", "M7": "M7\nA, P,\nV0, Vt"}


def style():
    plt.rcParams.update({"font.size": 7, "axes.titlesize": 7.5, "axes.labelsize": 7, "xtick.labelsize": 6,
                         "ytick.labelsize": 6.5, "legend.fontsize": 6, "axes.spines.top": False,
                         "axes.spines.right": False, "pdf.fonttype": 42, "ps.fonttype": 42, "lines.linewidth": 0.9})


def save(fig, out: Path, name: str):
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(out / f"{name}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig_auroc(res: Path, out: Path):
    au = pd.read_csv(res / "auroc_main.csv")
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.3), sharey=True)
    for ax, c in zip(axes, (13, 25)):
        stac = au[(au.group == "stac_single") & (au.c == c)].iloc[0]
        ax.axhspan(stac.init_lo, stac.init_hi, color=OI["grey"], alpha=0.12, lw=0)
        ax.axhline(stac.point, color=OI["grey"], ls="--", lw=0.8, label="STAC-Single (95% [init] band)")
        ax.axhline(0.5, color=OI["black"], lw=0.5, alpha=0.4)
        for k, (probe, col, mk, off, lab) in enumerate((("lstm", OI["blue"], "o", -0.13, "LSTM probe (3-seed mean)"),
                                                        ("lr", OI["orange"], "s", 0.13, "Logistic regression"))):
            x, y, lo, hi = [], [], [], []
            for i, g in enumerate(GROUPS):
                r = au[(au.group == g) & (au.c == c) & (au.probe == probe)]
                if not len(r):
                    continue
                r = r.iloc[0]
                x.append(i + off), y.append(r.point), lo.append(r.point - r.init_lo), hi.append(r.init_hi - r.point)
            ax.errorbar(x, y, yerr=[lo, hi], fmt=mk, color=col, ms=3.2, capsize=1.5, elinewidth=0.8,
                        mfc=col if probe == "lstm" else "white", label=lab)
        ax.axvspan(4.5, 6.5, color=OI["sky"], alpha=0.08, lw=0)
        ax.set_xticks(range(len(GROUPS)))
        ax.set_xticklabels([GLABEL[g] for g in GROUPS])
        ax.set_title(f"c = {c} policy calls ({int(stac.n_pairs)} pairs, {int(stac.n_cells)} scenes)")
        ax.set_xlim(-0.5, len(GROUPS) - 0.5)
    axes[0].set_ylabel("Same-scene AUROC (0-1)")
    axes[0].legend(loc="upper left", frameon=False)
    fig.tight_layout(w_pad=0.6)
    save(fig, out, "fig_rq3_auroc")


def fig_delta(res: Path, out: Path):
    dv = pd.read_csv(res / "delta_vision_main.csv")
    rows = []

    def add(label, r, col, kind="o"):
        rows.append(dict(label=label, point=r["point"], lo=r["init_lo"], hi=r["init_hi"], col=col, kind=kind))

    def dvrow(con, probe, c):
        return dv[(dv.contrast == con) & (dv.probe == probe) & (dv.c == c)].iloc[0]

    add("PRIMARY: M7 - M6, LSTM, c=13", dvrow("M7 - M6", "lstm", 13), OI["red"], "D")
    add("M7 - M6, LSTM, c=25", dvrow("M7 - M6", "lstm", 25), OI["blue"])
    add("M7 - M6, LR, c=13", dvrow("M7 - M6", "lr", 13), OI["orange"], "s")
    add("M7 - M6, LR, c=25", dvrow("M7 - M6", "lr", 25), OI["orange"], "s")
    add("M5 - M1, LSTM, c=13", dvrow("M5 - M1", "lstm", 13), OI["green"])
    add("M5 - M1, LSTM, c=25", dvrow("M5 - M1", "lstm", 25), OI["green"])
    p = res / "contrasts_negctl_M6M7.csv"
    if p.exists():
        n = pd.read_csv(p)
        n = n[n.contrast == "M7 - M6"].iloc[0]
        add("Shuffled labels: M7 - M6, LSTM, c=13", n, OI["purple"], "^")
    for g, col in (("M7", OI["sky"]), ("M6", OI["grey"])):
        p = res / f"swap_main_lstm_{g}.csv"
        if p.exists():
            s = pd.read_csv(p)
            for c in (13, 25):
                r = s[s.c == c].iloc[0]
                rows.append(dict(label=f"Swap effect on {g}, LSTM, c={c}", point=r.delta_point,
                                 lo=r.delta_init_lo, hi=r.delta_init_hi, col=col, kind="v"))
    fig, ax = plt.subplots(figsize=(3.4, 0.22 * len(rows) + 0.7))
    ax.axvspan(-DELTA, DELTA, color=OI["grey"], alpha=0.15, lw=0, label=f"+/- delta = {DELTA}")
    ax.axvline(0, color=OI["black"], lw=0.6)
    for i, r in enumerate(rows):
        y = len(rows) - 1 - i
        ax.errorbar([r["point"]], [y], xerr=[[r["point"] - r["lo"]], [r["hi"] - r["point"]]], fmt=r["kind"],
                    color=r["col"], ms=3.5, capsize=1.5, elinewidth=0.9)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r["label"] for r in rows][::-1])
    ax.set_xlabel("Difference in same-scene AUROC (0-1), 95% [init] interval")
    ax.set_xlim(min(-0.08, min(r["lo"] for r in rows) - 0.01), max(0.08, max(r["hi"] for r in rows) + 0.01))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), frameon=False, ncol=1)
    fig.tight_layout()
    save(fig, out, "fig_rq3_delta")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--res", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    style()
    fig_auroc(Path(a.res), Path(a.out))
    fig_delta(Path(a.res), Path(a.out))
    for f in sorted(Path(a.out).glob("fig_rq3_*")):
        print(f.name, f.stat().st_size)


if __name__ == "__main__":
    main()
