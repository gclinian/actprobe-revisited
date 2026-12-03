"""Fig. 15: schematic of the three levels of failure predictability (paper/draft.md section 3).

Left to right, one attempt: level 0 (task prior), level 1 (pre-execution), level 2 (run-level evidence), each with
the quantity, when it is known, the decision it supports and the reference detector; the clock as a separate dashed
element under the execution stage. Brackets: what the pooled early AUROC rewards (levels 0 + 1 + 2 + clock) and
what needs a monitor (level 2 only). Bottom row: one number set per stage measured on our SmolVLA + LIBERO rollouts.

Every number in the bottom row is parsed from the result files below and asserted to equal the value expected when
the figure was specified (rounded to one decimal as printed); the script stops if any of them differs.
  level 0: results/own/audit/summary.md, section "## all40 / seen", row task_prior, column PAPER (82.1); cross-checked
           against the cross-setting PAPER table (seed mean), column "all40 seen"
  level 1: results/rep/A2_reference_auroc.csv, score E_m1 / E_m4, auroc x 100 (74.0 / 84.6); cross-checked against
           rows "E, m = 1" / "E, m = 4" of results/rep/summary.md;
           results/own/audit/summary.md, section "## libero_10 / seen", row hs0_logreg, column
           "first call same-task" (48.1; 48.5 before the GPU-0 re-run)
  level 2: results/rep/A4_matched_pairs.csv, detector stac_single, pairs E, fail_type ALL, window q=0.25 / q=0.50,
           share x 100 (60.7 / 75.5; 60.5 / 74.7 before the GPU-0 re-run)
Outputs: paper/figures/fig15_levels_schematic.{pdf,png}, paper/figures/data/fig15_levels_schematic_values.csv
Run    : source env.sh && python -B scripts/fig_levels_schematic.py
"""
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

import fig_common as C

NAME = "fig15_levels_schematic"
AUD_MD = C.RUN / "results" / "own" / "audit" / "summary.md"
REP = C.RUN / "results" / "rep"
EXPECTED = {  # values given in the figure specification; parsed values must round to exactly these
    # [exp-FIG] 2026-11-21: updated to the values of the results rebuilt after the GPU-0 re-run (stages S-C2:
    # results/own/audit/summary.md, results/rep/A4_matched_pairs.csv); before: hs0 48.5, q=0.25 60.5, q=0.50 74.7
    # (original in scratch/figg/orig/fig_levels_schematic.py). The drawn numbers are the parsed ones, not these.
    "L0_task_prior_pooled": 82.1,
    "L1_replicate_m1": 74.0,
    "L1_replicate_m4": 84.6,
    "L1_hs0_first_call_same_task": 48.1,
    "L2_matched_pairs_q025": 60.7,
    "L2_matched_pairs_q050": 75.5,
}

COL = {0: C.DET_COLOR["task_prior"], 1: C.DET_COLOR["hs0_logreg"], 2: C.DET_COLOR["stac_single"]}
COL_POOLED = C.DET_COLOR["full"]      # ActProbe's metric
COL_CLOCK = C.DET_COLOR["step_index"]  # step counter
FS = 7.0      # body text
FS_S = 6.6    # secondary text (never below 6.5 pt)


# ----------------------------------------------------------------------------------------------- parsing
def md_section_table(lines, header, first_col="detector"):
    """{row name: {column: cell}} of the first table after the line `header`."""
    i = lines.index(header)
    hdr, out = None, {}
    for line in lines[i + 1:]:
        if line.startswith("## ") and hdr is None:
            raise KeyError(f"no table under {header}")
        if line.startswith(f"| {first_col}"):
            hdr = [c.strip() for c in line.strip("|").split("|")]
            continue
        if hdr and line.startswith("|") and not line.startswith("|---"):
            c = dict(zip(hdr, [x.strip() for x in line.strip("|").split("|")]))
            out[c[first_col]] = c
        elif hdr and out and not line.startswith("|"):
            break
    return out


def parse_values():
    aud = AUD_MD.read_text().splitlines()
    rows = []

    # level 0
    t = md_section_table(aud, "## all40 / seen")
    v0 = float(t["task_prior"]["PAPER"])
    xs = md_section_table(aud, "## Cross-setting table: PAPER (pooled / all / q=0.25), probes = seed mean")
    assert float(xs["task_prior"]["all40 seen"]) == v0, (xs["task_prior"]["all40 seen"], v0)
    rows.append(dict(key="L0_task_prior_pooled", level=0, value=v0, unit="AUROC x 100",
                     what="pooled early AUROC (q = 0.25), task-rate lookup table, all 40 LIBERO tasks, seen split",
                     source="results/own/audit/summary.md '## all40 / seen' task_prior PAPER"))

    # level 1: replicate reference
    a2 = pd.read_csv(REP / "A2_reference_auroc.csv")
    rep_md = (REP / "summary.md").read_text().splitlines()
    for m in (1, 4):
        r = a2[a2.score == f"E_m{m}"]
        assert len(r) == 1, m
        r = r.iloc[0]
        v = 100 * float(r.auroc)
        md = [x.strip() for x in [l for l in rep_md if l.startswith(f"| E, m = {m} |")][0].strip("|").split("|")]
        assert round(v, 1) == float(md[5]), (v, md)
        rows.append(dict(key=f"L1_replicate_m{m}", level=1, value=v, unit="AUROC x 100",
                         what=f"same-task AUROC, failure fraction of m = {m} other exact replicates of the scene "
                              f"(LIBERO-10, {int(r.n_episodes)} episodes, {int(r.n_inits)} scenes)",
                         source=f"results/rep/A2_reference_auroc.csv score=E_m{m} (summary.md row 'E, m = {m}')"))
    # level 1: first-call hidden state
    t = md_section_table(aud, "## libero_10 / seen")
    v = float(t["hs0_logreg"]["first call same-task"])
    rows.append(dict(key="L1_hs0_first_call_same_task", level=1, value=v, unit="AUROC x 100",
                     what="first-call hidden-state logistic regression, same-task AUROC, LIBERO-10 seen",
                     source="results/own/audit/summary.md '## libero_10 / seen' hs0_logreg 'first call same-task'"))

    # level 2: matched pairs
    a4 = pd.read_csv(REP / "A4_matched_pairs.csv")
    for q, key in (("q=0.25", "L2_matched_pairs_q025"), ("q=0.50", "L2_matched_pairs_q050")):
        r = a4[(a4.detector == "stac_single") & (a4.pairs == "E") & (a4.fail_type == "ALL") & (a4.window == q)]
        assert len(r) == 1, q
        r = r.iloc[0]
        rows.append(dict(key=key, level=2, value=100 * float(r.share), unit="% of pairs",
                         what=f"matched pairs from one scene, failing rollout scored higher by STAC-Single, {q} "
                              f"({int(r.n_pairs)} pairs, {int(r.n_inits)} scenes)",
                         source=f"results/rep/A4_matched_pairs.csv detector=stac_single pairs=E fail_type=ALL "
                                f"window={q}"))

    v = pd.DataFrame(rows)
    for r in v.itertuples():
        exp = EXPECTED[r.key]
        if round(r.value, 1) != exp:
            raise SystemExit(f"STOP: {r.key} parsed {r.value:.3f} (rounded {round(r.value, 1)}) != expected {exp} "
                             f"({r.source})")
    v["expected"] = v.key.map(EXPECTED)
    v["value"] = v.value.round(4)
    return v


# ----------------------------------------------------------------------------------------------- drawing
def bracket(ax, x0, x1, y, h, color, label, fs, lw=1.0, label_side="up"):
    """Horizontal bracket from x0 to x1 at height y with end ticks of length h pointing down."""
    ax.plot([x0, x0, x1, x1], [y - h, y, y, y - h], color=color, lw=lw, solid_capstyle="butt",
            solid_joinstyle="miter", clip_on=False)
    ax.plot([(x0 + x1) / 2] * 2, [y, y + 0.045], color=color, lw=lw, clip_on=False)
    ax.text((x0 + x1) / 2, y + 0.06, label, ha="center", va="bottom", fontsize=fs, color=color, fontweight="bold")


def main():
    C.setup_style()
    v = parse_values()
    print(v[["key", "value", "expected", "source"]].to_string(index=False))
    C.save_values(v, NAME)
    val = dict(zip(v.key, v.value))

    W, H, Y0 = 7.0, 2.92, 0.07   # drawing coordinates in inches; y below Y0 is empty and not drawn
    fig = plt.figure(figsize=(W, H - Y0))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(Y0, H)
    ax.axis("off")

    # columns
    x_lab = 0.0
    x0 = 0.80              # first stage column starts here
    gap = 0.07
    cw = (W - x0 - 2 * gap) / 3
    cx = [x0 + i * (cw + gap) for i in range(3)]   # left edges
    mid = [x + cw / 2 for x in cx]

    # vertical layout (inches)
    y_pool = 2.77
    y_mon = 2.54
    y_head_top, y_head_bot = 2.42, 2.20
    y_box_top = 2.13      # below the chevron arrowheads
    y_rows = {"Known": 2.00, "Quantity": 1.80, "Decision": 1.60, "Reference": 1.38}
    y_box_bot = 1.18
    y_clock_top, y_clock_bot = 1.11, 0.83
    y_meas_line = 0.77

    # brackets
    bracket(ax, cx[0], cx[2] + cw, y_pool, 0.07, COL_POOLED,
            "What the pooled early AUROC rewards: levels 0 + 1 + 2 + clock", FS)
    bracket(ax, cx[2], cx[2] + cw, y_mon, 0.07, C.INK, "What needs a monitor", FS)

    heads = ["Level 0 — task prior", "Level 1 — pre-execution", "Level 2 — run-level evidence"]
    body = {
        "Known": ["before deployment on the task", "at the first policy call", "during execution"],
        "Quantity": [r"$P(Y \mid G)$", r"$P(Y \mid G, X_0)$", r"$P(Y \mid G, X_0, E_{1:t})$"],
        "Decision": ["which tasks to attempt or supervise", "start this attempt?", "stop this attempt?"],
        "Reference": ["failure rate of the task\n(lookup table)",
                      "first-call score, within task;\nreplicates of the scene",
                      "same-task, still-running rollouts;\nmatched pairs from one scene"],
    }
    for i in range(3):
        # tinted column background
        ax.add_patch(FancyBboxPatch((cx[i], y_box_bot), cw, y_box_top - y_box_bot,
                                    boxstyle="round,pad=0,rounding_size=0.05", fc=COL[i], alpha=0.08, lw=0))
        # chevron header = timeline
        hx0 = cx[i] + 0.02
        hw = cw - 0.13
        ax.add_patch(FancyBboxPatch((hx0, y_head_bot), hw, y_head_top - y_head_bot,
                                    boxstyle="rarrow,pad=0", fc=COL[i], ec="none", lw=0,
                                    mutation_aspect=1.0))
        ax.text(hx0 + 0.07, (y_head_top + y_head_bot) / 2, heads[i], ha="left", va="center", fontsize=FS,
                color="white", fontweight="bold")
        for k, y in y_rows.items():
            fs = FS + 0.5 if k == "Quantity" else FS
            ax.text(mid[i], y, body[k][i], ha="center", va="center", fontsize=fs, color=C.INK, linespacing=1.15)

    # row labels
    for k, y in y_rows.items():
        ax.text(x_lab, y, k, ha="left", va="center", fontsize=FS, color=C.INK2, fontstyle="italic")
    ax.text(x_lab + 0.0, (y_head_top + y_head_bot) / 2, "time →", ha="left", va="center", fontsize=FS,
            color=C.INK2, fontstyle="italic")

    # clock: separate dashed element under the execution stage
    ax.add_patch(FancyBboxPatch((cx[2], y_clock_bot), cw, y_clock_top - y_clock_bot,
                                boxstyle="round,pad=0,rounding_size=0.04", fc="white", ec=COL_CLOCK, lw=0.9,
                                ls=(0, (3, 2))))
    ax.text(cx[2] + 0.07, (y_clock_top + y_clock_bot) / 2,
            "Clock: successes end early, a step\ncounter separates outcomes",
            ha="left", va="center", fontsize=FS_S, color=C.INK, linespacing=1.15)
    ax.text(x0 + 2 * (cw + gap) - 0.10, (y_clock_top + y_clock_bot) / 2,
            "removed by the at-risk set →", ha="right", va="center", fontsize=FS_S, color=COL_CLOCK,
            fontstyle="italic")
    ax.text(x_lab, (y_clock_top + y_clock_bot) / 2, "Confound", ha="left", va="center", fontsize=FS,
            color=C.INK2, fontstyle="italic")

    # measured row
    ax.plot([x_lab, W], [y_meas_line, y_meas_line], color=C.NEUTRAL, lw=0.6)
    ax.text(x_lab, y_meas_line - 0.08, "Measured on\nour rollouts\n(SmolVLA,\nLIBERO)", ha="left", va="top",
            fontsize=FS_S, color=C.INK2, fontstyle="italic", linespacing=1.15)
    y_num = y_meas_line - 0.17
    y_txt = y_meas_line - 0.30
    nums = [f"{val['L0_task_prior_pooled']:.1f}",
            f"{val['L1_replicate_m1']:.1f} / {val['L1_replicate_m4']:.1f}",
            f"{val['L2_matched_pairs_q025']:.1f} % / {val['L2_matched_pairs_q050']:.1f} %"]
    txts = ["pooled early AUROC of the task-rate\nlookup table, all 40 tasks (seen)",
            "same-task AUROC from 1 / 4 other\nrollouts of the same scene (LIBERO-10);\n"
            f"first-call hidden-state probe: {val['L1_hs0_first_call_same_task']:.1f}",
            "matched pairs from one scene: failing\nrollout scored higher by STAC-Single,\n"
            "at 25 % / 50 % of the step limit"]
    for i in range(3):
        ax.text(mid[i], y_num, nums[i], ha="center", va="center", fontsize=FS + 2, color=COL[i], fontweight="bold")
        ax.text(mid[i], y_txt, txts[i], ha="center", va="top", fontsize=FS_S, color=C.INK, linespacing=1.15)

    C.save(fig, NAME)


if __name__ == "__main__":
    main()
