"""Fig. 14: matched pairs inside one scene (SmolVLA + LIBERO-10 exact replicates).

(a) Share (%) of matched pairs (failed x successful rollout of one initial state, successful one still running at the
    cutoff) in which the failing rollout has the higher running-max score up to the cutoff (ties 0.5), by window
    q = 0.05 ... 0.50. STAC-Single (stac_single, group E) with its 95 % init-bootstrap interval (band) and the number
    of pairs per window; per-call chunk error TCE (tce, group E) without interval; STAC-Single on the campaign-1 two-seed
    pairs (pairs == c1_seed0_seed1), lighter, without interval. Rows fail_type == ALL of A4_matched_pairs.csv.
(b) Event-aligned: share (%) of matched pairs in which the failing rollout's value at the call executing env step
    t_event + d is the higher one, d = -50 ... +50 env steps; series "tce (per call)" and "stac_single (cumulative)",
    group E, fail_type ALL, with the 95 % init-bootstrap interval as a light band (A4_event_aligned.csv).

Every plotted point is checked against results/rep/summary.md (rounded as printed there).
Inputs : results/rep/A4_matched_pairs.csv, results/rep/A4_event_aligned.csv, results/rep/summary.md (checks)
Outputs: paper/figures/fig14_matched_pairs.{pdf,png}, paper/figures/data/fig14_matched_pairs_values.csv
Run    : source env.sh && python -B scripts/fig_matched_pairs.py
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import fig_common as C

NAME = "fig14_matched_pairs"
REP = C.RUN / "results" / "rep"
REP_MD = (REP / "summary.md").read_text().splitlines()
WIN = ["q=0.05", "q=0.10", "q=0.15", "q=0.25", "q=0.35", "q=0.50"]
OFFS = list(range(-50, 51, 10))
# TCE (per-call chunk error) has no colour in fig_common (not shown in Figs. 1-13); Tol muted indigo, unused elsewhere.
TCE_COLOR, TCE_MARKER = "#332288", "d"
STAC = C.DET_COLOR["stac_single"]
STAC_LIGHT = "#8FD3BD"  # light green, as the lighter STAC tone of Fig. 8


def close(a, b, tol=0.0051):
    assert abs(a - b) <= tol, (a, b)


def md_section_rows(header, first_cell):
    """Rows of the first table after the line `header` whose first cell == first_cell."""
    i = REP_MD.index(header)
    out = []
    started = False
    for line in REP_MD[i + 1:]:
        if line.startswith("|"):
            started = True
            c = [x.strip() for x in line.strip("|").split("|")]
            if c[0] == first_cell:
                out.append(c)
        elif started:
            break
    return out


def main():
    C.setup_style()
    rows = []
    mp = pd.read_csv(REP / "A4_matched_pairs.csv")
    mp = mp[mp.fail_type == "ALL"]
    for det, grp, ser in [("stac_single", "E", "STAC-Single, E"), ("tce", "E", "TCE (per call, running max), E"),
                          ("stac_single", "c1_seed0_seed1", "STAC-Single, campaign-1 seed-0/seed-1 pairs")]:
        for w in WIN:
            r = mp[(mp.detector == det) & (mp.pairs == grp) & (mp.window == w)]
            if len(r) != 1:
                print(f"MISSING: {det} {grp} {w} -> not plotted")
                continue
            r = r.iloc[0]
            c = md_section_rows(f"**{det}**", w)
            assert len(c) == 1, (det, w)
            c = c[0]
            if grp == "E":
                close(round(r.share, 3), float(c[3]))
                lo, hi = [float(x) for x in c[4].strip("[]").split(",")]
                close(round(r.init_lo, 3), lo)
                close(round(r.init_hi, 3), hi)
                assert c[6].split("/")[0].strip() == str(int(r.n_pairs)), (c[6], r.n_pairs)
            else:
                close(round(r.share, 3), float(c[8]))
                lo, hi = [float(x) for x in c[9].strip("[]").split(",")]
                close(round(r.init_lo, 3), lo)
                close(round(r.init_hi, 3), hi)
                assert c[10].split("/")[0].strip() == str(int(r.n_pairs)), (c[10], r.n_pairs)
            rows.append(dict(panel="a", series=ser, detector=det, pairs=grp, x=float(w[2:]), cut_calls=r.cut_calls,
                             cut_steps=r.cut_steps, value=100 * r.share, lo=100 * r.init_lo, hi=100 * r.init_hi,
                             plotted_interval=(det == "stac_single" and grp == "E"), n_pairs=int(r.n_pairs),
                             n_inits=int(r.n_inits), n_tasks=int(r.n_tasks)))
    ea = pd.read_csv(REP / "A4_event_aligned.csv")
    ea = ea[(ea.fail_type == "ALL") & (ea.pairs == "E")]
    for ser in ["tce (per call)", "stac_single (cumulative)"]:
        c = md_section_rows(next(l for l in REP_MD if l.startswith("**Event-aligned**")), "E")
        c = [x for x in c if x[1] == ser]
        assert len(c) == 1, ser
        c = c[0]
        for j, d in enumerate(OFFS):
            r = ea[(ea.series == ser) & (ea.offset == d)]
            if len(r) != 1:
                print(f"MISSING: {ser} d={d} -> not plotted")
                continue
            r = r.iloc[0]
            sh, n = c[3 + j].split(" n")
            close(round(r.share, 2), float(sh))
            assert int(n) == int(r.n_pairs), (ser, d, n, r.n_pairs)
            assert int(c[2]) == int(r.n_pairs_with_event)
            rows.append(dict(panel="b", series=ser, pairs="E", x=d, value=100 * r.share, lo=100 * r.init_lo,
                             hi=100 * r.init_hi, plotted_interval=True, n_pairs=int(r.n_pairs),
                             n_inits=int(r.n_inits), n_pairs_with_event=int(r.n_pairs_with_event)))
    v = pd.DataFrame(rows)
    show = v.copy()
    for col in ["value", "lo", "hi"]:
        show[col] = show[col].round(2)
    print(show.to_string(index=False))
    C.save_values(show, NAME)
    # pair counts per offset identical for both event-aligned series
    b = v[v.panel == "b"]
    assert (b.groupby("x").n_pairs.nunique() == 1).all()

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.0, 2.75), gridspec_kw=dict(width_ratios=[1.0, 1.15]))
    A = v[v.panel == "a"]
    xs = np.arange(len(WIN))
    s = A[A.series == "STAC-Single, E"].sort_values("x")
    ax.axhline(50, color=C.INK2, ls=(0, (1, 2)), lw=0.8, zorder=1)
    ax.fill_between(xs, s.lo, s.hi, color=STAC, alpha=0.16, lw=0, zorder=1)
    ax.plot(xs, s.value, color=STAC, marker=C.DET_MARKER["stac_single"], ms=3.6, lw=1.3, zorder=4)
    t = A[A.series.str.startswith("TCE")].sort_values("x")
    ax.plot(xs, t.value, color=TCE_COLOR, marker=TCE_MARKER, ms=3.2, lw=1.1, ls=(0, (3, 1.5)), zorder=3)
    c1 = A[A.pairs == "c1_seed0_seed1"].sort_values("x")
    ax.plot(xs, c1.value, color=STAC_LIGHT, marker=C.DET_MARKER["stac_single"], ms=3.2, lw=1.1, mfc="white",
            mew=0.9, zorder=2)
    for xi, n in zip(xs, s.n_pairs):
        ax.text(xi, 86.5, f"{n:,}", ha="center", va="bottom", fontsize=5.8, color=C.INK2)
    ax.text(-0.42, 90.6, "matched pairs (E):", ha="left", va="bottom", fontsize=5.8, color=C.INK2)
    ax.set_xticks(xs)
    ax.set_xticklabels([w[2:] for w in WIN])
    ax.set_xlim(-0.5, len(WIN) - 0.5)
    ax.set_ylim(35, 95)
    ax.set_xlabel("Window q (fraction of the 500-step limit)")
    ax.set_ylabel("Failing rollout scores higher (% of pairs)")
    ax.set_title("a  Matched pairs inside one scene, by window", loc="left")
    hs = [Line2D([], [], color=STAC, marker="^", ms=3.4, lw=1.3, label="STAC-Single (band: 95 % CI)"),
          Line2D([], [], color=TCE_COLOR, marker=TCE_MARKER, ms=3.0, lw=1.1, ls=(0, (3, 1.5)),
                 label="TCE, running max"),
          Line2D([], [], color=STAC_LIGHT, marker="^", ms=3.2, lw=1.1, mfc="white", mew=0.9,
                 label=f"STAC-Single, campaign-1 seed-0/1 pairs\n(no CI drawn; {int(c1.n_pairs.min())}-"
                       f"{int(c1.n_pairs.max())} pairs)")]
    ax.legend(handles=hs, loc="upper left", bbox_to_anchor=(0.0, 0.83), frameon=False, fontsize=5.7,
              handlelength=1.9, borderaxespad=0.3)

    sty = {"tce (per call)": (TCE_COLOR, TCE_MARKER, (0, (3, 1.5)), "TCE of the call (per call)"),
           "stac_single (cumulative)": (STAC, "^", "-", "STAC-Single (cumulative)")}
    bx.axhline(50, color=C.INK2, ls=(0, (1, 2)), lw=0.8, zorder=1)
    bx.axvline(0, color=C.INK, lw=0.8, zorder=1)
    for ser in ["tce (per call)", "stac_single (cumulative)"]:
        s = b[b.series == ser].sort_values("x")
        col, mk, ls, lab = sty[ser]
        bx.fill_between(s.x, s.lo, s.hi, color=col, alpha=0.12, lw=0, zorder=1)
        bx.plot(s.x, s.value, color=col, marker=mk, ls=ls, ms=3.2, lw=1.2, zorder=3, label=lab)
    nn = b[b.series == "stac_single (cumulative)"].set_index("x").n_pairs
    for d in [-50, 0, 50]:
        bx.text(d, 90.6, f"n = {nn[d]}", ha={-50: "left", 0: "center", 50: "right"}[d], va="bottom", fontsize=5.8,
                color=C.INK2, bbox=dict(fc="white", ec="none", pad=0.4) if d == 0 else None)
    bx.text(-1.5, 37, "event", fontsize=6, color=C.INK, ha="right", va="bottom")
    bx.set_xlim(-53, 53)
    bx.set_xticks(OFFS)
    bx.set_ylim(35, 95)
    bx.set_xlabel("Env steps from the failure event (10 steps = 1 call)")
    bx.set_ylabel("Failing rollout higher (% of pairs)")
    bx.set_title(f"b  Event-aligned ({int(b.n_pairs_with_event.iloc[0])} pairs with an event)", loc="left")
    hs, _ = bx.get_legend_handles_labels()
    hs.append(Patch(color=C.NEUTRAL, alpha=0.3, lw=0, label="95 % CI (init bootstrap)"))
    bx.legend(handles=hs, loc="lower right", frameon=False, fontsize=5.8, handlelength=2.2, borderaxespad=0.3)
    fig.subplots_adjust(left=0.07, right=0.995, top=0.91, bottom=0.16, wspace=0.24)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
