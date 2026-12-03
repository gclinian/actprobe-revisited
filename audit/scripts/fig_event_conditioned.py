"""Fig. 21: after a first failed grasp attempt, does the score tell eventual failure from recovery?
(own SmolVLA + LIBERO rollouts, campaign 1, 4,000 episodes; scripts/own_event_conditioned.py -> results/own/).

x = offset k (policy calls) from the call c0 that contains the first failed grasp attempt (0.5 s per call; top axis in
seconds); every rollout is taken at its own call c0 + k and enters only while still running.
(a) Conditioned: same-task AUROC (x 100) of eventual failure vs eventual success (recovery) among rollouts that had a
    failed grasp attempt (table B1 / B2 of results/own/event_conditioned.md, pairing 'task').
      population first_failed_grasp              : label definition (thick lines)
      population first_failed_grasp_excl_post_grasp: post-grasp re-closures excluded (thin dashed; STAC-Single and
                                                     ActProbe only)
    Scores: STAC-Single cumulative (stac), ActProbe full (full), SAFE-LSTM (safe_lstm), SAFE-MLP (safe_mlp); probes =
    mean over 3 training seeds. Band = 95 % bootstrap interval (initial states resampled within task) of STAC-Single,
    label definition.
(b) Reference R2 (table B3): the SAME conditioned failures (at their call c0 + k) against ALL same-task successes still
    running at that same absolute call; label definition; band = STAC-Single interval. The conditioned STAC-Single
    curve of (a) is repeated in light grey for comparison.
Dotted line: 50.

Every plotted value is read from results/own/event_conditioned_B_auroc.csv and event_conditioned_B_reference.csv and
checked against tables B1, B2 and B3 of results/own/event_conditioned.md (rounded as printed); the script stops on a
mismatch.
Outputs: paper/figures/fig21_event_conditioned.{pdf,png}, paper/figures/data/fig21_event_conditioned_values.csv
Run    : source env.sh && python -B scripts/fig_event_conditioned.py
"""
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import fig_common as C

NAME = "fig21_event_conditioned"
SRC = C.RUN / "results" / "own"
KS = [-3, -2, -1, 0, 1, 2, 3, 5, 8]
SEC_PER_CALL = 0.5
SCORES = [  # csv key, md row label, legend label, fig_common colour key
    ("stac", "(ii) STAC-Single cumulative", "STAC-Single (cumulative)", "stac_single"),
    ("full", "(v) ActProbe full", "ActProbe", "full"),
    ("safe_lstm", "(v) SAFE-LSTM", "SAFE-LSTM", "safe_lstm"),
    ("safe_mlp", "(v) SAFE-MLP", "SAFE-MLP", "safe_mlp"),
]
EXCL_SCORES = ["stac", "full"]
POP = {"label": "first_failed_grasp", "excl": "first_failed_grasp_excl_post_grasp"}
R2 = "R2 conditioned failures vs all successes; same absolute call"
CELL = re.compile(r"(\d+\.\d) \[(\d+\.\d), (\d+\.\d)\]")


def md_table(head, first_col_filter=None):
    """Rows of the first markdown table after the line `head`: {row label: [(pt, lo, hi) per k]}."""
    md = (SRC / "event_conditioned.md").read_text().splitlines()
    i = md.index(head)
    out = {}
    started = False
    for l in md[i + 1:]:
        if l.startswith("|"):
            started = True
            cells = [c.strip() for c in l.strip("|").split("|")]
            if first_col_filter is not None:
                if cells[0] != first_col_filter:
                    continue
                cells = cells[1:]
            if len(cells) > 1 and cells[1] == "R2":
                cells = [cells[0]] + cells[2:]
            elif len(cells) > 1 and cells[1] == "R1":
                continue
            vals = [CELL.fullmatch(c).groups() if CELL.fullmatch(c) else None for c in cells[1:]]
            if any(v is not None for v in vals):
                out[cells[0]] = vals
        elif started and l.strip() == "":
            break
    return out


def main():
    A = pd.read_csv(SRC / "event_conditioned_B_auroc.csv")
    R = pd.read_csv(SRC / "event_conditioned_B_reference.csv")
    A = A[A.pairing == "task"]
    b1 = md_table("### B1. Label definition of the failed attempt; task pairing; AUROC x100 [95 % bootstrap interval]")
    b2 = md_table("### B2. Post-grasp re-closures excluded; task pairing")
    b3 = md_table("### B3. References without conditioning on the success side (same calls)", "label definition")
    rows = []
    for key, mdlab, lab, _ in SCORES:
        for pop, tab, panel in [("label", b1, "a"), ("excl", b2, "a"), ("R2", b3, "b")]:
            if pop == "excl" and key not in EXCL_SCORES:
                continue
            for j, k in enumerate(KS):
                if pop == "R2":
                    r = R[(R.population == POP["label"]) & (R.score == key) & (R.k == k) & (R.reference == R2)]
                    pairs = r["pairs (R1: weighted)"]
                else:
                    r = A[(A.population == POP[pop]) & (A.score == key) & (A.k == k)]
                    pairs = r["pairs"]
                assert len(r) == 1, (key, pop, k, len(r))
                rr = r.iloc[0]
                got = (f"{rr.auroc_x100:.1f}", f"{rr.ci_lo:.1f}", f"{rr.ci_hi:.1f}")
                assert got == tuple(tab[mdlab][j]), (key, pop, k, got, tab[mdlab][j])
                rows.append(dict(panel=panel,
                                 series={"label": "conditioned, label definition",
                                         "excl": "conditioned, post-grasp re-closures excluded",
                                         "R2": "R2: same failures vs all same-task successes still running"}[pop],
                                 population=POP["label"] if pop == "R2" else POP[pop], score=key, k_calls=k,
                                 t_seconds=k * SEC_PER_CALL, auroc_x100=rr.auroc_x100, ci_lo=rr.ci_lo,
                                 ci_hi=rr.ci_hi, pairs=float(pairs.iloc[0]),
                                 n_fail=(rr.n_fail if pop != "R2" else np.nan),
                                 n_succ=(rr.n_succ if pop != "R2" else np.nan)))
    v = pd.DataFrame(rows)
    print(f"{len(v)} plotted values equal tables B1 / B2 / B3 of results/own/event_conditioned.md")
    out = v.copy()
    for col in ["auroc_x100", "ci_lo", "ci_hi"]:
        out[col] = out[col].round(3)
    C.save_values(out, NAME)
    r2 = v[(v.panel == "b") & v.k_calls.isin([1, 2, 3])]
    print("R2 at k = +1..+3 by score: " + ", ".join(
        f"{s} {r2[r2.score == s].auroc_x100.min():.1f}-{r2[r2.score == s].auroc_x100.max():.1f}" for s, *_ in SCORES))

    C.setup_style()
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.15), sharey=True)
    titles = {"a": "a  Failure vs recovery after a first failed grasp attempt",
              "b": "b  Reference: same failures vs all same-task successes"}
    for ax, panel in zip(axes, ["a", "b"]):
        ax.axhline(50, color=C.INK2, ls=(0, (1, 1.5)), lw=0.9, zorder=1)
        ax.axvline(0, color="#BBBBBB", lw=0.7, zorder=1)
        base = "conditioned, label definition" if panel == "a" else \
            "R2: same failures vs all same-task successes still running"
        if panel == "b":
            g = v[(v.panel == "a") & (v.series == "conditioned, label definition") & (v.score == "stac")]
            ax.plot(g.k_calls, g.auroc_x100, color="#BBBBBB", lw=1.6, zorder=2)
            ax.text(8.15, g.auroc_x100.iloc[-1], "STAC-Single\nconditioned\n(panel a)", fontsize=5.4,
                    color="#999999", va="center", ha="left")
        for key, _, lab, ck in SCORES[::-1]:
            col = C.DET_COLOR[ck]
            s = v[(v.panel == panel) & (v.series == base) & (v.score == key)].sort_values("k_calls")
            if key == "stac":
                ax.fill_between(s.k_calls, s.ci_lo, s.ci_hi, color=col, alpha=0.16, lw=0, zorder=2)
            ax.plot(s.k_calls, s.auroc_x100, color=col, marker=C.DET_MARKER[ck], ms=3.2, mew=0, lw=1.3, zorder=4)
            if panel == "a" and key in EXCL_SCORES:
                e = v[(v.panel == "a") & (v.series == "conditioned, post-grasp re-closures excluded")
                      & (v.score == key)].sort_values("k_calls")
                ax.plot(e.k_calls, e.auroc_x100, color=col, lw=0.8, ls=(0, (3, 1.6)), zorder=3)
        ax.set_xlim(-3.4, 8.4)
        ax.set_xticks(KS)
        ax.set_xticklabels([f"{k:+d}" if k else "0" for k in KS])
        ax.set_ylim(40, 100)
        ax.set_yticks(range(40, 101, 10))
        ax.grid(axis="x", visible=False)
        ax.set_xlabel("k = policy calls after the call of the first failed attempt")
        ax.set_title(titles[panel], loc="left")
        sec = ax.secondary_xaxis("top", functions=(lambda x: x * SEC_PER_CALL, lambda t: t / SEC_PER_CALL))
        sec.set_xticks([-1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2.5, 4])
        sec.set_xticklabels(["−1.5", "−1", "−0.5", "0", "0.5", "1", "1.5", "2.5", "4 s"], fontsize=5.8)
        sec.tick_params(length=2, color=C.INK2)
        sec.spines["top"].set_visible(True)
        sec.spines["top"].set_linewidth(0.6)
        sec.spines["top"].set_color(C.INK2)
    axes[0].set_ylabel("Same-task AUROC (× 100)")
    axes[1].set_xlim(-3.4, 10.4)
    for ax in axes:
        ax.text(ax.get_xlim()[1] - 0.1, 49.3, "chance 50", fontsize=5.8, color=C.INK2, ha="right", va="top")
    hs = [Line2D([], [], color=C.DET_COLOR[ck], marker=C.DET_MARKER[ck], ms=3.2, mew=0, lw=1.3, label=lab)
          for _, _, lab, ck in SCORES]
    hs.append(Patch(facecolor=C.DET_COLOR["stac_single"], alpha=0.16, label="STAC-Single 95 % interval"))
    hs.append(Line2D([], [], color=C.INK2, lw=0.8, ls=(0, (3, 1.6)),
                     label="(a) post-grasp re-closures excluded (STAC-Single, ActProbe)"))
    fig.legend(handles=hs, loc="lower center", ncol=3, frameon=False, fontsize=6.2, bbox_to_anchor=(0.5, -0.01),
               columnspacing=1.4, handlelength=2.2)
    fig.subplots_adjust(left=0.07, right=0.995, top=0.83, bottom=0.27, wspace=0.06)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
