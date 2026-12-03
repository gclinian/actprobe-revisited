"""Fig. 12: decision value on our own SmolVLA + LIBERO rollouts: TEST-fold frontiers (successes lost vs failure time
saved), WITHOUT selection on validation (orientation only, optimistic), for the settings all40 (40 tasks) and
LIBERO-10. Paper-style version of results/opvalue_own/fig/frontier_own (scripts/opv_own_plot.py), restricted to:
  (3) task gate + timer                      rule gate+timer                        (Pareto-optimal test points)
  (5) STAC-Single alone, global threshold    rule stac_cumsum_global                (all points, by successes lost)
  (6) gate + STAC-Single OR timer            rule gate+stac_cumsum_global OR timer  (Pareto-optimal test points)
      gate + ActProbe OR timer               rule gate+full_global OR timer         (Pareto-optimal points of the
                                             seed-mean test points per parameter tuple; ActProbe = the best probe by
                                             validation in both settings, results/opvalue_own/sanity.json, asserted)
      replicate start gate                   rule rep_gate                          (single operating point)
Points are computed with opv_own_plot.load_points / pareto (same code as the source figure) and checked against
results/opvalue_own/fig/frontier_own_values.csv. Only points with successes lost <= 25 % are drawn.

Inputs : results/opvalue_own/frontier.csv (scripts/opv_own.py), results/opvalue_own/sanity.json,
         results/opvalue_own/fig/frontier_own_values.csv (check only)
Outputs: paper/figures/fig12_decision_own.{pdf,png}, paper/figures/data/fig12_decision_own_values.csv
Run    : source env.sh && python -B scripts/fig_decision_own.py
"""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

import fig_common as C
import opv_own_plot as O

NAME = "fig12_decision_own"
OUTDIR = C.RUN / "results" / "opvalue_own"
SETTINGS = [("all40", "All 40 tasks"), ("libero_10", "LIBERO-10")]
XMAX = 25.0
RULES = [  # rule, label, colour, marker, linestyle, kind
    ("gate+timer", "(3) Task gate + timer", "#E69F00", "s", "-", "pareto"),
    ("stac_cumsum_global", "(5) STAC-Single alone", C.DET_COLOR["stac_cumsum"], "^", (0, (3, 1.6)), "all"),
    ("gate+stac_cumsum_global OR timer", "(6) Gate + STAC-Single OR timer", C.DET_COLOR["stac_cumsum"], "o", "-",
     "pareto"),
    ("gate+full_global OR timer", "Gate + ActProbe OR timer (seed mean)", C.DET_COLOR["full"], "D", "-", "pareto"),
]
REP = ("rep_gate", "Replicate start gate (twin failed)", C.INK, "*")


def main():
    C.setup_style()
    best = json.loads((OUTDIR / "sanity.json").read_text())["best_probe"]
    for s, _ in SETTINGS:
        assert best[s][0] == "full", (s, best[s][0])
    pts = O.load_points(OUTDIR)
    ref = pd.read_csv(OUTDIR / "fig" / "frontier_own_values.csv")
    rows = []
    for s, _ in SETTINGS:
        for rule, lab, *_rest in RULES + [REP + ("", "point")]:
            kind = _rest[-1]
            P = pts.get((s, rule))
            if not P:
                print(f"MISSING: {s} {rule} -> not plotted")
                continue
            if kind == "pareto":
                P = O.pareto(P)
            elif kind == "all":
                P = sorted(P)
            else:
                assert len(P) == 1, (s, rule, len(P))
            # same points as the source figure's values file (which was cut at its own xmax = 40)
            r = ref[(ref.setting == s) & (ref.rule == rule)]
            Pr = [p for p in P if p[0] <= 40 + 1e-9]
            assert len(r) == len(Pr), (s, rule, len(r), len(Pr))
            assert np.allclose(r[["succ_lost_pct", "fail_time_saved_pct"]].to_numpy(), np.array(Pr)), (s, rule)
            n_seeds = 3 if rule.startswith("gate+full") else 1
            for x, y in P:
                if x <= XMAX + 1e-9:
                    rows.append(dict(setting=s, rule=rule, label=lab, succ_lost_pct=x, fail_time_saved_pct=y,
                                     n_seeds_averaged=n_seeds))
    v = pd.DataFrame(rows)
    show = v.copy()
    for c in ["succ_lost_pct", "fail_time_saved_pct"]:
        show[c] = show[c].round(3)
    print(show.groupby(["setting", "rule"]).size().to_string())
    C.save_values(show, NAME)

    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.75), sharey=True)
    for ax, (s, title) in zip(axes, SETTINGS):
        for b in (5, 10):
            ax.axvline(b, color=C.INK2, lw=0.7, ls=(0, (1, 2)), zorder=1)
            ax.text(b + 0.3, 101, f"{b} %", ha="left", va="top", fontsize=5.8, color=C.INK2)
        sub = v[v.setting == s]
        for rule, lab, col, mk, ls, kind in RULES:
            r = sub[sub.rule == rule]
            if r.empty:
                continue
            ax.plot(r.succ_lost_pct, r.fail_time_saved_pct, color=col, ls=ls, marker=mk, ms=2.6, mew=0, lw=1.2,
                    zorder=3)
        r = sub[sub.rule == REP[0]]
        if not r.empty:
            ax.plot(r.succ_lost_pct, r.fail_time_saved_pct, ls="none", marker=REP[3], ms=8, color=REP[2],
                    mec="white", mew=0.6, zorder=5)
        ax.set_xlim(-0.5, XMAX)
        ax.set_xticks(range(0, 26, 5))
        ax.set_ylim(-2, 102)
        ax.set_xlabel("Successes lost (%)")
        ax.set_title(f"{'a' if s == 'all40' else 'b'}  {title}", loc="left", fontsize=7.5)
    axes[0].set_ylabel("Failure time saved (%)")
    hs = [Line2D([], [], color=col, ls=ls, marker=mk, ms=3.2, mew=0, lw=1.2, label=lab)
          for _, lab, col, mk, ls, _ in RULES]
    hs.append(Line2D([], [], ls="none", marker=REP[3], ms=7, color=REP[2], mec="white", mew=0.6, label=REP[1]))
    fig.legend(handles=hs, loc="lower center", ncol=3, frameon=False, fontsize=6.3, bbox_to_anchor=(0.5, -0.02),
               handlelength=2.2, columnspacing=1.4)
    fig.subplots_adjust(left=0.07, right=0.995, top=0.92, bottom=0.27, wspace=0.08)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
