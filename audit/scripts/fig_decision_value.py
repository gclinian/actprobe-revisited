"""Fig. 6: decision value on seen tasks at the 10 % budget of lost successes. Grouped bars per setting: test failure
time saved (%) of five rules whose parameters were chosen on the validation split (leave-one-out for calibration
successes) under a 10 % budget of lost successes, then evaluated on the test folds (sums over the 5-6 seen folds):
(1) task gate (do not start tasks whose train failure rate >= c), (2) per-task timer, (3) gate + timer,
(5) gate + action-features-only probe (global tau) OR timer, (6) ActProbe as published (global tau). Number above each
bar: realised share of test successes lost (%, mean over seeds). Error bars: sd over the 3 probe seeds (rows 5, 6);
rows 1-3 are deterministic. Row (4) (STAC task-norm) and (7) of the decomposition table are not drawn.

Inputs : results/opvalue/decomposition.csv (scripts/opv_analysis2.py; same numbers as Table D / summary.md, section H4)
Outputs: paper/figures/fig6_decision_value.{pdf,png}, paper/figures/data/fig6_decision_value_values.csv
Run    : source env.sh && python scripts/fig_decision_value.py
Bar layout follows results/opvalue/fig/decomposition_10pct (scripts/opv_plot2.py), restyled with fig_common.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

import fig_common as C

NAME = "fig6_decision_value"
ROWS = [("task_gate", "(1) Task gate", "#D55E00"),
        ("timer", "(2) Timer (per-task length)", "#B8B8B8"),
        ("gate+timer", "(3) Gate + timer", "#E69F00"),
        ("gate+feat_only_global OR timer", "(5) Gate + action-only probe OR timer", C.DET_COLOR["feat_only"]),
        ("full_global", "(6) ActProbe as published", C.DET_COLOR["full"])]


def main():
    C.setup_style()
    d = pd.read_csv(C.RUN / "results" / "opvalue" / "decomposition.csv")
    rows = []
    for b in C.BENCH:
        for rule, lab, _ in ROWS:
            r = d[(d.setting == b) & (d.rule == rule)]
            assert len(r) == 1, (b, rule, len(r))
            r = r.iloc[0]
            assert int(r.n_infeasible) == 0, (b, rule)
            rows.append(dict(benchmark=b, rule=rule, row=r["row"], label=lab, saved_mean=100 * r.saved_mean,
                             saved_sd=100 * r.saved_sd, lost_mean=100 * r.lost_mean, lost_sd=100 * r.lost_sd))
    v = pd.DataFrame(rows)
    show = v.copy()
    for c in ["saved_mean", "saved_sd", "lost_mean", "lost_sd"]:
        show[c] = show[c].round(2)
    print(show.to_string(index=False))
    C.save_values(show, NAME)

    fig, ax = plt.subplots(figsize=(7.0, 3.0))
    nb = len(ROWS)
    w = 0.82 / nb
    for i, (rule, lab, col) in enumerate(ROWS):
        xs = np.arange(len(C.BENCH)) + (i - (nb - 1) / 2) * w
        s = v[v.rule == rule].set_index("benchmark").loc[C.BENCH]
        sd = s.saved_sd.to_numpy()
        ax.bar(xs, s.saved_mean, width=w * 0.88, color=col, edgecolor="white", linewidth=0.4, zorder=2)
        has = sd > 0
        ax.errorbar(xs[has], s.saved_mean.to_numpy()[has], yerr=sd[has], fmt="none", ecolor=C.INK, elinewidth=0.7,
                    capsize=1.3, zorder=3)
        for x, m, e, lo in zip(xs, s.saved_mean, sd, s.lost_mean):
            ax.text(x, m + e + 0.8, f"{lo:.1f}", ha="center", va="bottom", fontsize=4.9, color=C.INK2, rotation=90)
    ax.set_xticks(np.arange(len(C.BENCH)))
    ax.set_xticklabels([C.BENCH_NAME[b].replace(" (", "\n(") for b in C.BENCH], fontsize=6.5)
    ax.set_ylabel("Failure time saved (%)")
    ax.set_ylim(0, 75)
    ax.set_xlim(-0.5, len(C.BENCH) - 0.5)
    ax.grid(axis="x", visible=False)
    hs = [Patch(color=col, label=lab) for _, lab, col in ROWS]
    ax.legend(handles=hs, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=3, frameon=False, fontsize=6.3,
              handlelength=1.4, columnspacing=1.4)
    ax.text(1.0, 1.01, "Numbers above bars: realised test successes lost (%). Budget on validation: 10 %.",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=5.8, color=C.INK2)
    fig.subplots_adjust(left=0.07, right=0.995, top=0.93, bottom=0.27)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
