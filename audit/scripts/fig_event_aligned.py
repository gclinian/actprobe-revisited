"""Fig. 9: event-aligned STAC-Single score by failure type (own LIBERO rollouts, labeller v3, all four suites).
Paper-style adaptation of results/own/failure_types_fig/event_aligned_main (scripts/owntypes_analysis.py,
main_figure()), left panel only (stac_single).

y = median percentile rank of the failure's STAC-Single score among the same-task successes still running at the same
call; x = call offset d = -10..+10 from the event call (0.5 s per call). One line per failure type; interquartile
band (q25-q75) for grasp failures only. A point is drawn only where n_defined >= 15 (failures with a defined rank,
i.e. >= 5 same-task successes still running), as in the original figure. Vertical line = event call; dashed
horizontal line = 50 (rank expected if failures behaved like successes).

Inputs : results/own/failure_types_t5_event_aligned.csv (detector stac_single)
Outputs: paper/figures/fig9_event_aligned.{pdf,png}, paper/figures/data/fig9_event_aligned_values.csv
Run    : source env.sh && python -B scripts/fig_event_aligned.py
"""
import matplotlib.pyplot as plt
import pandas as pd

import fig_common as C

NAME = "fig9_event_aligned"
DET = "stac_single"
MIN_N = 15
TYPES = ["grasp_fail", "lost_object", "misplace", "wrong_object"]
TNAME = {"grasp_fail": "Grasp failure or slip", "lost_object": "Lost object", "misplace": "Misplacement",
         "wrong_object": "Wrong object"}
# Okabe-Ito, colour + marker + line style as in the original figure
STY = {"grasp_fail": ("#0072B2", "o", "-"), "lost_object": ("#E69F00", "s", "--"),
       "misplace": ("#009E73", "^", "-."), "wrong_object": ("#CC79A7", "D", ":")}


def main():
    C.setup_style()
    d = pd.read_csv(C.RUN / "results" / "own" / "failure_types_t5_event_aligned.csv")
    d = d[(d.detector == DET) & (d.type.isin(TYPES)) & (d.offset_calls.between(-10, 10))].copy()
    d["plotted"] = d.n_defined >= MIN_N
    for t in TYPES:
        assert sorted(d[d.type == t].offset_calls) == list(range(-10, 11)), t
    out = d[["type", "offset_calls", "n_defined", "n_fail_with_event", "median_prank", "q25", "q75", "plotted"]]
    out = out.sort_values(["type", "offset_calls"])
    show = out.round(2)
    print(show[~show.plotted].to_string(index=False))
    C.save_values(show, NAME)

    fig, ax = plt.subplots(figsize=(3.6, 2.6))
    ax.axhline(50, color=C.INK2, ls=(0, (4, 2)), lw=0.7, zorder=1)
    ax.axvline(0, color=C.INK, lw=0.8, zorder=1)
    for t in TYPES:
        s = out[(out.type == t) & out.plotted].sort_values("offset_calls")
        col, mk, ls = STY[t]
        if t == "grasp_fail":
            ax.fill_between(s.offset_calls, s.q25, s.q75, color=col, alpha=0.15, lw=0, zorder=2)
        n_ev = int(out[out.type == t].n_fail_with_event.iloc[0])
        ax.plot(s.offset_calls, s.median_prank, color=col, marker=mk, ls=ls, ms=2.6, lw=1.2, zorder=3,
                label=f"{TNAME[t]} (n = {n_ev}; ≥ {int(s.n_defined.min())} per point)")
    ax.set_xlim(-10.5, 10.5)
    ax.set_ylim(0, 100)
    ax.set_xticks(range(-10, 11, 2))
    ax.set_xlabel("Calls from the failure event (1 call = 0.5 s)")
    ax.set_ylabel("Percentile among same-task\nsuccesses still running")
    ax.text(0.3, 3, "event", fontsize=6, color=C.INK, ha="left", va="bottom")
    from matplotlib.patches import Patch
    hs, _ = ax.get_legend_handles_labels()
    hs.append(Patch(color=STY["grasp_fail"][0], alpha=0.15, lw=0, label="Grasp failure or slip: interquartile range"))
    ax.legend(handles=hs, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=1, frameon=False, fontsize=6.2,
              handlelength=2.6, labelspacing=0.35)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
