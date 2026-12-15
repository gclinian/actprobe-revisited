"""RQ2 part D3: figures, drawn from the result tables of rq2_overlap.py and rq2_fusion.py.

  source complementarity/env.sh
  $COMP_PY -B complementarity/scripts/rq2_figures.py        # writes $COMP_WORK/out/02_rq2/fig/*.pdf, *.png

  fig_overlap      overlap of STAC-Single and SAFE-LSTM at c = 13 and 25 (stacked shares of the four cells, seed
                   mean) next to the same cells for two training seeds of SAFE-LSTM (cross-seed noise floor)
  fig_fusion       forest plot of every fusion difference (AUROC, 0-1 scale) with 95 % init-level intervals; primary
                   comparison marked; open markers = calibration on the campaign-2 validation episodes (C6)
  fig_oracle       observed oracle (share of pairs where at least one detector is right) against the permutation
                   references (within task, descriptive; within scene, exploratory) and the independence value
Colours: Okabe-Ito (colour-blind safe). Sized for one column of a two-column paper (3.4 in wide) or two (7 in).
"""
from __future__ import annotations

import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OK = {"orange": "#E69F00", "sky": "#56B4E9", "green": "#009E73", "blue": "#0072B2", "verm": "#D55E00",
      "purple": "#CC79A7", "grey": "#BBBBBB", "dark": "#333333"}
plt.rcParams.update({"font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "legend.fontsize": 7,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "pdf.fonttype": 42, "axes.spines.top": False,
                     "axes.spines.right": False})


def save(fig, d: Path, name: str):
    fig.savefig(d / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(d / f"{name}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig_overlap(src: Path, d: Path):
    cells = pd.read_csv(src / "overlap_cells.csv")
    fl = pd.read_csv(src / "noise_floor.csv")
    rows = []
    for c in (13, 25):
        r = cells[(cells.c == c) & (cells.pair == "STAC-Single x SAFE-LSTM") & (cells.kind == "seed_mean")].iloc[0]
        rows.append((f"c = {c}: STAC-Single (1st) vs SAFE-LSTM (2nd)", r.share_both_right, r.share_only_a, r.share_only_b,
                     r.share_both_wrong))
        f = fl[(fl.c == c) & (fl.detector == "SAFE-LSTM") & (fl.seed_a != "mean")]
        rows.append((f"c = {c}: SAFE-LSTM seed i (1st) vs seed j (2nd)", f.share_both_right.mean(), f.share_only_a.mean(),
                     f.share_only_b.mean(), f.share_both_wrong.mean()))
    fig, ax = plt.subplots(figsize=(7.0, 1.9))
    labels = ["both right", "only 1st right", "only 2nd right", "both wrong"]
    cols = [OK["grey"], OK["orange"], OK["blue"], OK["dark"]]
    y = np.arange(len(rows))[::-1].astype(float)
    y[[0, 1]] += 0.4
    for i, (name, *v) in enumerate(rows):
        left = 0
        for j, x in enumerate(v):
            ax.barh(y[i], x, left=left, color=cols[j], height=0.7, label=labels[j] if i == 0 else None,
                    edgecolor="white", linewidth=0.5)
            if x > 0.06:
                ax.text(left + x / 2, y[i], f"{x:.2f}", ha="center", va="center", fontsize=6.5,
                        color="white" if j in (2, 3) else "black")
            left += x
        dis = v[1] + v[2]
        ax.text(1.01, y[i], f"disagree {dis:.2f}", va="center", fontsize=6.5)
    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows])
    ax.set_xlim(0, 1)
    ax.set_xlabel("share of matched pairs (0-1; ties split as a fair coin; seed mean)")
    ax.legend(ncol=4, loc="lower center", bbox_to_anchor=(0.45, 1.0), frameon=False)
    save(fig, d, "fig_overlap")


def fig_fusion(src: Path, d: Path):
    df = pd.read_csv(src / "fusion_diff.csv")
    main = df[df.calib == "val"].reset_index(drop=True)
    c2 = df[df.calib == "val_c2"].set_index(["c", "fusion", "minus"])
    fig, ax = plt.subplots(figsize=(3.4, 3.6))
    ylab, y = [], []
    k = 0
    for c in (13, 25):
        sub = main[main.c == c]
        for _, r in sub.iterrows():
            yy = -k
            col = OK["verm"] if r.primary else (OK["blue"] if c == 13 else OK["green"])
            ax.plot([r.init_lo, r.init_hi], [yy, yy], color=col, lw=1.6 if r.primary else 1.0)
            ax.plot(r.point, yy, marker="D" if r.primary else "o", color=col, ms=5 if r.primary else 3.5)
            rc = c2.loc[(c, r.fusion, r.minus)]
            ax.plot(rc.point, yy - 0.3, marker="o", mfc="white", mec=col, ms=3, lw=0)
            short = r.fusion.replace("STAC-Single", "STAC").replace("SAFE-LSTM", "SAFE").replace("ActProbe", "AP")
            ylab.append(f"c={c}  {short}  - {r.minus.replace('STAC-Single', 'STAC').replace('SAFE-LSTM', 'SAFE').replace('ActProbe', 'AP')}"
                        + ("  (primary)" if r.primary else ""))
            y.append(yy)
            k += 1
        k += 0.6
    ax.plot([], [], "o", color=OK["blue"], ms=3.5, label="c = 13, validation part")
    ax.plot([], [], "o", color=OK["green"], ms=3.5, label="c = 25, validation part")
    ax.plot([], [], "o", mfc="white", mec="grey", ms=3, lw=0, label="campaign-2 validation only (C6)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.35, -0.2), ncol=2, frameon=False, fontsize=6)
    ax.axvline(0, color="black", lw=0.6)
    ax.axvline(0.03, color=OK["dark"], lw=0.6, ls="--")
    ax.text(0.032, 0.6, "delta = 0.03", fontsize=6.5, va="bottom")
    ax.set_yticks(y)
    ax.set_yticklabels(ylab, fontsize=6.5)
    ax.set_xlabel("fused minus member, same-scene AUROC\n(0-1 scale; 95% init CI; AP = ActProbe)")
    ax.set_ylim(min(y) - 0.8, 1.2)
    save(fig, d, "fig_fusion")


def fig_oracle(src: Path, d: Path):
    o = pd.read_csv(src / "oracle.csv")
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    ylab, ys = [], []
    for i, r in enumerate(o.itertuples()):
        y = -i - (0.5 if r.c == 25 else 0)
        rt = (r.B2_within_task_descriptive_oracle_p025, r.B2_within_task_descriptive_oracle_p975)
        rs = (r.B3_within_scene_exploratory_oracle_p025, r.B3_within_scene_exploratory_oracle_p975)
        ax.plot(rt, [y + 0.15] * 2, color=OK["sky"], lw=3, solid_capstyle="butt",
                label="permuted within task (2.5-97.5%)" if i == 0 else None)
        ax.plot(rs, [y - 0.15] * 2, color=OK["orange"], lw=3, solid_capstyle="butt",
                label="permuted within scene, exploratory" if i == 0 else None)
        ax.plot([r.oracle_init_lo, r.oracle_init_hi], [y, y], color="black", lw=0.8)
        ax.plot(r.oracle_point, y, "D", color="black", ms=4, label="observed (95% init CI)" if i == 0 else None)
        ax.plot(r.indep_oracle, y, "|", color=OK["verm"], ms=8, mew=1.5,
                label="independence a+b-ab" if i == 0 else None)
        ylab.append(f"c={r.c}  " + r.pair.replace("STAC-Single", "STAC").replace("SAFE-LSTM", "SAFE")
                    .replace("ActProbe", "AP").replace(" x ", " x "))
        ys.append(y)
    ax.set_yticks(ys)
    ax.set_yticklabels(ylab, fontsize=6.5)
    ax.set_xlabel("oracle: share of pairs with at least one detector right (0-1)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.4, 1.0), ncol=2, frameon=False, fontsize=6)
    save(fig, d, "fig_oracle")


def main():
    src = Path(os.environ["COMP_WORK"]) / "out" / "02_rq2"
    d = src / "fig"
    d.mkdir(parents=True, exist_ok=True)
    fig_overlap(src, d)
    fig_fusion(src, d)
    fig_oracle(src, d)
    for p in sorted(d.iterdir()):
        print(p.name, p.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
