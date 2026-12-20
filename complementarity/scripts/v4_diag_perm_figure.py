#!/usr/bin/env python3
"""V4 diagnostics, track B (POST HOC, EXPLORATORY): one figure of the label-permutation replicates.

    $COMP_PY -B complementarity/scripts/v4_diag_perm_figure.py <outdir>

Run on a server in the mirror checkout (pandas, matplotlib), CPU only; <outdir> is normally
$COMP_WORK/out/final_1223_v4/diagnostics/figures. Fonts, sizes, colours and the legibility checks are those of
complementarity/scripts/v4_figure.py (style() and save() imported, not modified).

fig_v4d_perm: four panels, one per score aggregation (max = the original E1 metric, last, mean, last5). Each panel
draws the k values of I = G(Hybrid) - G(lambda = 0) of the replicates r = 1..k as points (a dot plot: x is the exact
value in AUROC points, points whose values fall in the same 1-point bin are stacked), the zero line, the median of the
k values and the value of r = 0 (the original E1 permutation, listed apart). Every drawn value is a column of
audit/results/final_1223_v4/diagnostics/permutations.csv (<agg>_I_value); the medians are checked against
permutations/summary_table.csv. No reading words: the figure describes the control only (plan section 4.5).
Writes fig_v4d_perm.pdf (no creation date), fig_v4d_perm.png (200 dpi) and fig_v4d_perm_values.json.
"""
import json
import math
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v4_figure as VF  # noqa: E402  (style, save, colours; not modified)

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
PERM = "audit/results/final_1223_v4/diagnostics/permutations.csv"
SUMM = "audit/results/final_1223_v4/diagnostics/permutations/summary_table.csv"
AGGS = [("max", "max (original metric)"), ("last", "last"), ("mean", "mean"), ("last5", "last5")]
SIZE = (VF.WIDE, 2.05)


def main(argv):
    out = Path(argv[0])
    out.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(REPO / PERM, float_precision="round_trip")
    st = pd.read_csv(REPO / SUMM, float_precision="round_trip").set_index(["aggregation", "quantity"])
    reps = df[df.r >= 1].sort_values("r")
    k = len(reps)
    assert list(reps.r) == list(range(1, k + 1))
    r0 = df[df.r == 0]
    assert len(r0) == 1
    vals, med, v0 = {}, {}, {}
    for agg, _ in AGGS:
        v = [100 * x for x in reps[f"{agg}_I_value"].tolist()]
        vals[agg] = v
        m = statistics.median(reps[f"{agg}_I_value"].tolist())
        assert abs(m - st.loc[(agg, "I"), "median"]) <= 1e-12, agg
        med[agg] = 100 * m
        v0[agg] = 100 * float(r0[f"{agg}_I_value"].iloc[0])
    lo = math.floor(min(min(v) for v in vals.values()) / 5) * 5 - 1
    hi = math.ceil(max(max(v) for v in vals.values()) / 5) * 5 + 1
    VF.style()
    fig, axes = plt.subplots(1, 4, figsize=SIZE, sharey=True)
    fig.subplots_adjust(left=0.055, right=0.995, top=0.86, bottom=0.30, wspace=0.12)
    ymax = 0
    for ax, (agg, title) in zip(axes, AGGS):
        v = vals[agg]
        stack = {}
        ys = []
        for x in v:                                   # dot plot: stack points that fall in the same 1-point bin
            b = math.floor(x)
            stack[b] = stack.get(b, 0) + 1
            ys.append(stack[b])
        ymax = max(ymax, max(ys))
        ax.axvline(0, color=VF.OI["black"], lw=1.0, ls=(0, (4, 2)), zorder=1)
        ax.scatter(v, ys, s=9, color=VF.OI["blue"], edgecolor="none", alpha=0.85, zorder=3)
        ax.axvline(med[agg], color=VF.OI["orange"], lw=1.2, zorder=2)
        ax.axvline(v0[agg], color=VF.OI["verm"], lw=1.0, ls=(0, (1, 1.2)), zorder=2)
        ax.set_title(title, loc="left")
        ax.set_xlim(lo, hi)
        ax.set_xlabel(f"I (AUROC points), r = 1..{k}")
        VF.tick_signed(ax)
    axes[0].set_ylabel("replicates per 1-point bin")
    for ax in axes:
        ax.set_ylim(0, ymax + 1)
        ax.yaxis.get_major_locator().set_params(integer=True)
    hs = [plt.Line2D([], [], marker="o", ls="none", color=VF.OI["blue"], markersize=3.5),
          plt.Line2D([], [], color=VF.OI["orange"], lw=1.2),
          plt.Line2D([], [], color=VF.OI["verm"], lw=1.0, ls=(0, (1, 1.2))),
          plt.Line2D([], [], color=VF.OI["black"], lw=1.0, ls=(0, (4, 2)))]
    ls = [f"replicate r = 1..{k} (one point each)", f"median of the {k} replicates",
          "r = 0 (original E1 permutation)", "zero"]
    fig.legend(hs, ls, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=4, frameon=False, fontsize=6.5)
    VF.save(fig, out, "fig_v4d_perm", SIZE)
    values = dict(status="post hoc, exploratory (PLAN_1223_V4_DIAG.md section 4.5); described only", source=PERM,
                  k=k, x_limits_points=[lo, hi], panels={agg: dict(title=t, values_points=vals[agg],
                                                                   median_points=med[agg], r0_points=v0[agg])
                                                         for agg, t in AGGS})
    (out / "fig_v4d_perm_values.json").write_text(json.dumps(values, indent=1))
    print(f"wrote {out}/fig_v4d_perm.pdf, .png and fig_v4d_perm_values.json")


if __name__ == "__main__":
    main(sys.argv[1:])
