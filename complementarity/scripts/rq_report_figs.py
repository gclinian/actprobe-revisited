#!/usr/bin/env python3
"""Figure of the four-question report: STAC-Single within-scene AUROC over the episode (RQ2, time curve).

    $COMP_PY -B complementarity/scripts/rq_report_figs.py <outdir>

Run on a server in the mirror checkout (matplotlib; CPU only). Reads ONLY tracked files:
    docs/experiments/15_four_questions/data/stac_time_curve.csv   the six points (written by rqa_time_curve.py
                                                                 from audit/results/rep/A4_matched_pairs.csv)
    docs/report/qa_numbers.tex, docs/report/v3_numbers.tex        cross-check: every printed value equals the
                                                                 report macro (QA-TC-S30/S50/S80/S180,
                                                                 P2:G-stac-13, P2:G-stac-25)
Writes fig_rq2_time.pdf (no creation date) and fig_rq2_time.png (200 dpi) and values.json (every drawn number with
its source row). Deterministic. Points: within-scene AUROC x 100 of the running-maximum STAC-Single score at six
cutoffs; bars: the [init] 95 % percentile interval (scenes resampled within task, 2,000 resamples). Points are
joined by a thin line for reading only; the line is not an interval and not an estimate between the cutoffs.
The two cutoffs of the later analyses (130 and 250 steps) are drawn in a second colour. No title; the LaTeX
caption carries it.
"""
import csv
import json
import re
import sys
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

REPO = Path(__file__).resolve().parents[2] if str(globals().get("__file__", "")).endswith(".py") else Path.cwd()
DATA = "docs/experiments/15_four_questions/data/stac_time_curve.csv"
MACROS = ["docs/report/qa_numbers.tex", "docs/report/v3_numbers.tex"]
MACRO_OF_STEP = {30: "QA-TC-S30", 50: "QA-TC-S50", 80: "QA-TC-S80", 130: "P2:G-stac-13", 180: "QA-TC-S180",
                 250: "P2:G-stac-25"}
FOCUS = (130, 250)
BLUE, VERM, GREY = "#0072B2", "#D55E00", "#777777"
WIDTH, HEIGHT = 3.3, 1.95
MINUS = "\u2212"


def pts(s):
    """AUROC (0-1) string -> points with one decimal, rounded once, half to even (as v3_report_numbers.py)."""
    return Decimal(repr(float(s) * 100)).quantize(Decimal("0.1"), rounding=ROUND_HALF_EVEN)


def macros():
    out = {}
    for rel in MACROS:
        for line in (REPO / rel).read_text().splitlines():
            m = re.match(r"\\VthreeDef\{([^}]*)\}\{(\w+)\}\{(.*?)\}(?: %|$)", line)
            if m:
                out[(m.group(1), m.group(2))] = m.group(3)
    return out


def main(outdir):
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    with open(REPO / DATA, newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert [int(r["step"]) for r in rows] == [30, 50, 80, 130, 180, 250], "unexpected steps"
    mac = macros()
    values = []
    for r in rows:
        step = int(r["step"])
        mid = MACRO_OF_STEP[step]
        v, lo, hi = pts(r["auroc"]), pts(r["ci_lo"]), pts(r["ci_hi"])
        for field, x in (("v", v), ("lo", lo), ("hi", hi)):
            assert mac[(mid, field)] == str(x), f"{mid} {field}: macro {mac[(mid, field)]} != drawn {x}"
        assert mac[(mid, "np")].replace("{,}", "") == r["n_pairs"], f"{mid} pairs"
        assert mac[(mid, "ns")] == r["n_scenes"], f"{mid} scenes"
        values.append({"step": step, "calls": int(r["calls"]), "auroc_pts": str(v), "lo_pts": str(lo),
                       "hi_pts": str(hi), "n_pairs": int(r["n_pairs"]), "n_scenes": int(r["n_scenes"]),
                       "macro": mid, "source_file": r["source_file"], "source_key": r["source_key"],
                       "data_file": DATA})

    plt.rcParams.update({"font.size": 7, "axes.labelsize": 7, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5,
                         "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42,
                         "svg.hashsalt": "rq", "axes.unicode_minus": True})
    fig, ax = plt.subplots(figsize=(WIDTH, HEIGHT))
    xs = [d["step"] for d in values]
    ys = [float(d["auroc_pts"]) for d in values]
    ax.axhline(50, color=GREY, lw=0.8, ls="--", zorder=1)
    ax.text(252, 50.6, "chance (50)", color=GREY, fontsize=6.5, ha="right", va="bottom")
    ax.plot(xs, ys, color=BLUE, lw=0.7, alpha=0.6, zorder=2)
    for d in values:
        x, y = d["step"], float(d["auroc_pts"])
        lo, hi = float(d["lo_pts"]), float(d["hi_pts"])
        col = VERM if x in FOCUS else BLUE
        ax.errorbar([x], [y], yerr=[[y - lo], [hi - y]], fmt="o" if x not in FOCUS else "D", ms=3.6, color=col,
                    ecolor=col, elinewidth=0.9, capsize=2, zorder=3)
        ax.annotate(d["auroc_pts"], (x, hi), textcoords="offset points", xytext=(0, 2), ha="center",
                    va="bottom", fontsize=6.5, color=col)
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{d['step']}\n({d['calls']})" for d in values])
    ax.set_xlabel("Environment steps (policy calls)")
    ax.set_ylabel("Within-scene AUROC")
    ax.set_xlim(15, 265)
    ax.set_ylim(40, 86)
    ax.set_yticks([40, 50, 60, 70, 80])
    fig.tight_layout(pad=0.3)
    fig.savefig(out / "fig_rq2_time.pdf", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(out / "fig_rq2_time.png", dpi=200, metadata={"Software": None})
    (out / "values.json").write_text(json.dumps(values, indent=1) + "\n")
    print(f"wrote fig_rq2_time.pdf/.png and values.json to {out}; {len(values)} points equal the report macros")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
