"""Fig. 8: when does STAC-Single alarm, by failure type (own LIBERO rollouts, labeller v3, all four suites).

Panel a: stacked horizontal bars per failure type, three segments that sum to 100 %:
         (a) band alarm before the event call (and before the clock), (b) alarm at/after the event but before the
         clock (timer), (c) no alarm before the clock. Source: results/own/failure_types_t6_band_clock_reference.csv
         (columns pct_a_before_event, pct_b_event_to_clock, pct_c_not_before_clock = the md table columns
         "(a) % before event", "(b) % event..clock", "(c) % not before clock" in results/own/failure_types.md, section
         "Clock reference (timer) and the band detectors"). Reference = t_event (rows without '@first_anomaly').
         'all' = row ALL_FAILURES (which also contains the 31 'other' failures not shown as a separate bar).
Panel b: observed share of failures with a band alarm at a call before the event call (min_calls_before_event = 1)
         next to the chance share (same-task successes, same thresholds), with the 95 % bootstrap interval of
         observed - chance as text. Source: results/own/failure_types_t6c_pre_event_vs_chance.csv.
Detector: stac_single (STAC-Single, cumulative TCE).

Outputs: paper/figures/fig8_alarm_timing_by_type.{pdf,png}, paper/figures/data/fig8_alarm_timing_by_type_values.csv
Run    : source env.sh && python -B scripts/fig_alarm_timing_by_type.py
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

import fig_common as C

NAME = "fig8_alarm_timing_by_type"
DET = "stac_single"
TYPES = ["grasp_fail", "misplace", "lost_object", "wrong_object", "ALL_FAILURES"]
TNAME = {"grasp_fail": "Grasp failure or slip", "misplace": "Misplacement", "lost_object": "Lost object",
         "wrong_object": "Wrong object", "ALL_FAILURES": "All failures"}
SEG = [("pct_a_before_event", "Alarm before the event", C.DET_COLOR["stac_cumsum"]),
       ("pct_b_event_to_clock", "Alarm between event and timer", "#8FD3BD"),
       ("pct_c_not_before_clock", "No alarm before the timer", "#D9D9D9")]
OWN = C.RUN / "results" / "own"


def main():
    C.setup_style()
    t6 = pd.read_csv(OWN / "failure_types_t6_band_clock_reference.csv")
    t6c = pd.read_csv(OWN / "failure_types_t6c_pre_event_vs_chance.csv")
    rows = []
    for t in TYPES:
        r = t6[(t6.detector == DET) & (t6.type == t)]
        assert len(r) == 1, (t, len(r))
        r = r.iloc[0]
        s = r.pct_a_before_event + r.pct_b_event_to_clock + r.pct_c_not_before_clock
        assert abs(s - 100) < 0.01, (t, s)
        q = t6c[(t6c.detector == DET) & (t6c.type == t) & (t6c.min_calls_before_event == 1)]
        assert len(q) == 1, (t, len(q))
        q = q.iloc[0]
        rows.append(dict(type=t, n_fail_clock=int(r.n_fail), pct_a_before_event=r.pct_a_before_event,
                         pct_b_event_to_clock=r.pct_b_event_to_clock, pct_c_not_before_clock=r.pct_c_not_before_clock,
                         n_fail_chance=int(q.n_fail), observed_pct=q.observed_pct, chance_pct=q.chance_pct,
                         diff_pct=q.diff_pct, diff_ci_lo=q.diff_ci_lo, diff_ci_hi=q.diff_ci_hi))
    v = pd.DataFrame(rows)
    show = v.round(2)
    print(show.to_string(index=False))
    C.save_values(show, NAME)

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.0, 2.5), gridspec_kw=dict(width_ratios=[1.25, 1.0]))
    y = np.arange(len(TYPES))[::-1].astype(float)
    y[-1] -= 0.35  # small gap before 'All failures'
    for yi, (_, r) in zip(y, v.iterrows()):
        left = 0.0
        for col, _, colr in SEG:
            w = r[col]
            ax.barh(yi, w, left=left, height=0.62, color=colr, edgecolor="white", lw=0.5)
            if w >= 4.5:
                ax.text(left + w / 2, yi, f"{w:.0f}", ha="center", va="center", fontsize=6.0,
                        color="white" if col == "pct_a_before_event" else C.INK)
            left += w
    ax.set_yticks(y)
    ax.set_yticklabels([f"{TNAME[t]} (n = {n})" for t, n in zip(v.type, v.n_fail_clock)])
    ax.set_xlim(0, 100)
    ax.set_xlabel("Failures (%)")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
    ax.set_title("a  Alarm timing relative to event and timer", loc="left", fontsize=7.5)
    ax.legend(handles=[Patch(color=c, label=l) for _, l, c in SEG], loc="upper center", bbox_to_anchor=(0.45, -0.22),
              ncol=3, frameon=False, fontsize=6.0, handlelength=1.2, columnspacing=1.0)

    h = 0.36
    for yi, (_, r) in zip(y, v.iterrows()):
        bx.barh(yi + h / 2, r.observed_pct, height=h, color=C.DET_COLOR["stac_cumsum"], lw=0)
        bx.barh(yi - h / 2, r.chance_pct, height=h, color=C.NEUTRAL, lw=0)
        bx.text(max(r.observed_pct, r.chance_pct) + 1.0, yi,
                f"{r.diff_pct:+.1f} [{r.diff_ci_lo:+.1f}, {r.diff_ci_hi:+.1f}]", va="center", ha="left",
                fontsize=5.8, color=C.INK)
    bx.set_yticks(y)
    bx.set_yticklabels([f"n = {n}" for n in v.n_fail_chance])
    bx.tick_params(axis="y", length=0)
    bx.set_xlim(0, 62)
    bx.set_xlabel("Failures with an alarm before the event call (%)")
    bx.grid(axis="y", visible=False)
    bx.set_title("b  Pre-event alarms vs chance", loc="left", fontsize=7.5)
    bx.legend(handles=[Patch(color=C.DET_COLOR["stac_cumsum"], label="Observed"),
                       Patch(color=C.NEUTRAL, label="Chance (same-task successes)")],
              loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, frameon=False, fontsize=6.0,
              handlelength=1.2)
    # Layout only (values unchanged): the column header of the difference annotations sits inside the axes, above
    # the first row, instead of above the axes where it collided with the panel title. Both panels get the same
    # y limits so that the rows stay aligned.
    ylim = (y.min() - 0.55, y.max() + 0.95)
    ax.set_ylim(*ylim)
    bx.set_ylim(*ylim)
    bx.text(1.0, y.max() + 0.62, "observed − chance, pp [95 % CI]", transform=bx.get_yaxis_transform(), ha="right",
            va="center", fontsize=5.8, color=C.INK2)
    fig.subplots_adjust(left=0.2, right=0.99, top=0.9, bottom=0.27, wspace=0.28)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
