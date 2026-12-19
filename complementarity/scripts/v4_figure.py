#!/usr/bin/env python3
"""Two figures for the three-stage telling of the report (phase 4, "V4"): the same-start pairing schematic and the
M4 / M6 / M7 main figure.

    $COMP_PY -B complementarity/scripts/v4_figure.py <outdir>
    $COMP_PY -B complementarity/scripts/v4_figure.py <outdir> --hybrid TABLE --hybrid-ids M4=ID,M6=ID,M7=ID,\
M6mM4=ID,M7mM6=ID,M7mM4=ID [--hybrid-macros MACROFILE] [--hybrid-label "Mid, Hybrid"]

Run on a server in the mirror checkout (pandas, matplotlib), CPU only; <outdir> is normally
$COMP_WORK/out/final_1223_v4/report_figs. Same fonts, colours and marker conventions as
complementarity/scripts/v3_report_figs.py. Reads ONLY tracked files:
    audit/results/final_1223_v3/main_table.csv                 every drawn statistic, by id (N-A-<c>-wi-...)
    complementarity/results/09_phase2_summary/official_table.csv  (cross-check: the same rows, ids A-<c>-wi-..., and
                                                                the pre-registered Delta-Vision G-dvision)
    docs/report/v3_numbers.tex                                  (cross-check: printed points equal the report macros)
Writes fig_v4_pairing and fig_v4_main as .pdf (no creation date) and .png (200 dpi), and values.json (every drawn
number with its table id). Deterministic: two runs give byte-identical files. AUROC values are drawn and printed in
points (x 100), one decimal, rounded as complementarity/scripts/v3_report_numbers.py rounds them. No titles or
footers: the LaTeX captions carry them.

fig_v4_pairing is a schematic: it draws no measured number, only the design constants (cutoffs c = 13 and c = 25
policy calls, 10 environment steps per call; five runs of one scene).

Hook for a third group ("Mid, Hybrid objective", phase-4 experiment E1): pass --hybrid with the path of a table that
has the columns of main_table.csv (id, value, lo95, hi95, n_pairs, n_scenes; official_table.csv style with 'point'
instead of 'value' is accepted too) and --hybrid-ids naming its six rows (levels M4, M6, M7 and the differences
M6 - M4, M7 - M6, M7 - M4, all within-scene at c = 25, points x 100 as AUROC 0-1). Panel (a) then gets a third group
and panel (b) a third column; the figure grows in height to keep the rows legible. If --hybrid-macros is given
(a macro file with lines \\<Name>Def{id}{v|lo|hi|np|ns}{text}), the printed text is checked against it; otherwise
values.json marks those printed numbers as not cross-checked. Without --hybrid the figure has exactly two groups.
The report keeps fig_v4_main a figure of the BCE monitors only (no --hybrid); E1 has its own figure (below).

fig_v4_e1 (--figures ...,e1): experiment E1 of phase 4 at Mid (c = 25), full text width. (a) levels of M4, M6, M7
under BCE (stored phase-1 OOF scores) and Hybrid = BCE + 0.5 R; (b) M6 - M4, M7 - M6, M7 - M4 under each objective;
(c) I = G(Hybrid) - G(BCE), G = M7 - M4. Values by id from audit/results/final_1223_v4/v4_table.csv (ids in E1_IDS);
every printed number is checked against docs/report/v4_numbers.tex, and the BCE rows against N-A-25-wi-* of
main_table.csv. A row whose formal reading in v4_table.csv starts with "not judged" carries a dagger, which the
figure's footnote and the caption explain as "not judged (label-permutation control)".

The chance line (50 points) of the level panels is a dark 1 pt dashed line labelled "chance" (it was a faint 0.5 pt
grey line); no drawn value changes.

    $COMP_PY -B complementarity/scripts/v4_figure.py <outdir> --figures main,e1

fig_v4_added (--figures ...,added; appendix, one column wide): the monitors of the two added experiments at Mid
(c = 25) on the same within-scene pairs, LEVELS ONLY (no difference panel): M4, M6, M7 under BCE (stored phase-1 OOF
scores, V4-E1-BCE-*), M4, M6, M7 under Hybrid (E1, V4-E1-HYB-*) and ReAP (adaptation of the official code, E2,
V4-E2-REAP), one block each with a group label, 95% intervals, the chance line and the value labels right of the
plot area. Values by id from v4_table.csv; printed text, pairs and scenes checked against v4_numbers.tex; the BCE rows
checked against N-A-25-wi-* of main_table.csv and against the stored reference rows V4-E2-REF-M4 / -M7. Adding this
option leaves fig_v4_pairing, fig_v4_main and fig_v4_e1 byte-identical.

    $COMP_PY -B complementarity/scripts/v4_figure.py <outdir> --figures main,e1,added
"""
import argparse
import json
import re
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

REPO = Path(__file__).resolve().parents[2] if str(globals().get("__file__", "")).endswith(".py") else Path.cwd()
MAIN = "audit/results/final_1223_v3/main_table.csv"
OFFICIAL = "complementarity/results/09_phase2_summary/official_table.csv"
MACROS = "docs/report/v3_numbers.tex"
WIDE = 6.875          # full text width (in)
COL = 3.3             # one column (in)
DELTA_PTS = 3.0
MIN_PT = 6.5
OI = {"blue": "#0072B2", "orange": "#E69F00", "green": "#009E73", "verm": "#D55E00", "sky": "#56B4E9",
      "purple": "#CC79A7", "grey": "#777777", "black": "#000000"}
MINUS = "\u2212"
STAR = "\u2605"
MONS = ["M4", "M6", "M7"]
DIFFS = [("M6mM4", "first image", f"M6 {MINUS} M4"), ("M7mM6", "continued vision", f"M7 {MINUS} M6"),
         ("M7mM4", "total vision", f"M7 {MINUS} M4")]
PREREG = (13, "M7mM6")  # the pre-registered primary comparison Delta-Vision (official id G-dvision)


# ------------------------------------------------------------------------------------------------ helpers
def read(path):
    p = Path(path)
    return pd.read_csv(p if p.is_absolute() else REPO / p, dtype=str, keep_default_na=False)


def row(df, i):
    r = df.loc[i]
    f = (lambda s: None if s == "" else float(s))
    val = r["value"] if "value" in r.index else r["point"]
    return dict(id=i, value=f(val), lo95=f(r["lo95"]), hi95=f(r["hi95"]), n_pairs=r["n_pairs"],
                n_scenes=r["n_scenes"], status=r.get("status", ""), reading=r.get("reading", ""))


def q(x, scale, dec):
    """Same rule as v3_report_numbers.py: exact value of the double x * scale, half to even."""
    return Decimal(x * scale).quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_EVEN)


def pts(x):
    return format(abs(q(x, 100, 1)), "f")


def spts(x):
    body = format(abs(q(x, 100, 1)), "f")
    return body if x == 0 else ("+" if x > 0 else MINUS) + body


def n_int(s):
    assert re.fullmatch(r"\d+", s), s
    return f"{int(s):,}"


def macro_text(path):
    d = {}
    p = Path(path)
    for line in (p if p.is_absolute() else REPO / p).read_text(encoding="utf-8").splitlines():
        m = re.match(r"\\[A-Za-z]+Def\{([^}]*)\}\{([a-z]+)\}\{(.*?)\}(?: % .*)?$", line)
        if m:
            d[(m.group(1), m.group(2))] = m.group(3).replace("$", "").replace("-", MINUS).replace("{,}", ",")
    return d


VALS = []


def note(fig, panel, label, r, printed=None, checked=None, **extra):
    e = dict(figure=fig, panel=panel, label=label, table_id=r["id"], value=r["value"], lo95=r["lo95"],
             hi95=r["hi95"], n_pairs=r["n_pairs"], n_scenes=r["n_scenes"], drawn_scale=100)
    e.update(extra)
    if printed is not None:
        e["printed"] = printed
        e["printed_checked_against"] = checked
    VALS.append(e)


def style():
    plt.rcParams.update({
        "font.family": ["DejaVu Sans"], "font.size": 7, "axes.titlesize": 7, "axes.labelsize": 7,
        "xtick.labelsize": 6.5, "ytick.labelsize": 7, "legend.fontsize": 6.5, "axes.spines.top": False,
        "axes.spines.right": False, "axes.edgecolor": "#444444", "axes.linewidth": 0.5,
        "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
        "xtick.major.pad": 1.5, "ytick.major.pad": 1.5, "axes.labelpad": 2.0, "axes.titlepad": 3.0,
        "hatch.linewidth": 0.6, "pdf.fonttype": 42, "ps.fonttype": 42, "svg.hashsalt": "v4",
        "axes.unicode_minus": True, "legend.handlelength": 1.2, "legend.borderaxespad": 0.2,
        "legend.handletextpad": 0.4, "legend.labelspacing": 0.25})


def all_texts(fig):
    ts = list(fig.texts)
    for ax in fig.axes:
        ts += list(ax.texts) + [ax.title, ax._left_title, ax._right_title]
        if ax.axison:
            ts += [ax.xaxis.label, ax.yaxis.label]
            ts += [t.label1 for t in ax.xaxis.get_major_ticks()] + [t.label1 for t in ax.yaxis.get_major_ticks()]
        if ax.get_legend():
            ts += list(ax.get_legend().get_texts())
    for lg in fig.legends:
        ts += list(lg.get_texts())
    return [t for t in ts if t.get_visible() and t.get_text().strip()]


def save(fig, out: Path, name: str, size):
    w, h = fig.get_size_inches()
    assert abs(w - size[0]) < 1e-9 and abs(h - size[1]) < 1e-9, (w, h)
    texts = all_texts(fig)
    small = [(t.get_text(), t.get_fontsize()) for t in texts if t.get_fontsize() < MIN_PT - 1e-9]
    assert not small, small
    big = [(t.get_text(), t.get_fontsize()) for t in texts if t.get_fontsize() > 8 + 1e-9]
    assert not big, big
    # legibility: no two texts overlap, and every text lies inside the figure
    fig.canvas.draw()
    rnd = fig.canvas.get_renderer()
    fb = fig.bbox
    boxes = [(t.get_text(), t.get_window_extent(rnd)) for t in texts]
    for s, b in boxes:
        assert b.x0 >= fb.x0 - 0.5 and b.x1 <= fb.x1 + 0.5 and b.y0 >= fb.y0 - 0.5 and b.y1 <= fb.y1 + 0.5, \
            ("outside the figure", s, b.bounds)
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i][1], boxes[j][1]
            ov_x = min(a.x1, b.x1) - max(a.x0, b.x0)
            ov_y = min(a.y1, b.y1) - max(a.y0, b.y0)
            assert not (ov_x > 0.5 and ov_y > 0.5), ("texts overlap", boxes[i][0], boxes[j][0])
    fig.savefig(out / f"{name}.pdf", metadata={"CreationDate": None, "ModDate": None, "Producer": None,
                                               "Creator": None})
    fig.savefig(out / f"{name}.png", dpi=200, metadata={"Software": None})
    plt.close(fig)


def tick_signed(ax):
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
        lambda v, _: "0" if v == 0 else f"{'+' if v > 0 else MINUS}{abs(v):g}"))


def whisk(ax, r, y, col, mk, lw=1.3, ms=3.6, z=3):
    ax.plot([100 * r["lo95"], 100 * r["hi95"]], [y, y], color=col, lw=lw, solid_capstyle="butt", zorder=z)
    ax.plot(100 * r["value"], y, marker=mk, color=col, ms=ms, mec="white", mew=0.4, ls="none", zorder=z + 1)


def inch_axes(fig, x, y, w, h):
    W, H = fig.get_size_inches()
    return fig.add_axes([x / W, y / H, w / W, h / H])


def chance_line(ax):
    """The chance level (50 points) of a level panel: dark, 1 pt, dashed, labelled 'chance' above the plot area, so
    that it stays visible at the printed size (it was a 0.5 pt grey line before; no value changes)."""
    ax.axvline(50, color="#222222", lw=1.0, ls=(0, (3.0, 1.6)), zorder=1)
    ax.text(50, 1.01, "chance", transform=matplotlib.transforms.blended_transform_factory(ax.transData,
            ax.transAxes), ha="center", va="bottom", fontsize=6.5, color="#222222")


# ------------------------------------------------------------------------------------------------ figure 1
def fig_pairing(out):
    """Schematic of the same-start pairing; design constants only."""
    W, H = COL, 2.4
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    C13, C25, CMAX = 13, 25, 37          # design constants (calls); CMAX only sets the drawn length
    x0, dx = 0.50, 0.0485                # x of call 0, inches per call
    xc = (lambda t: x0 + dx * t)
    fails = {1, 3}                       # which drawn runs fail (illustration only)
    ends = [31, CMAX, 34, CMAX, 29]      # drawn end of each run (successes end earlier; illustration only)
    ys = [1.66 - 0.225 * k for k in range(5)]
    # what is held fixed, what remains
    ax.text(0.06, 2.375, "held fixed: task, initial scene (restored exactly), time c", ha="left", va="top",
            fontsize=7)
    ax.text(0.06, 2.245, "what remains: differences between runs (noise seeds)", ha="left", va="top", fontsize=7,
            color="#333333")
    # bracket over the part the monitor reads (calls 0 .. c-1 at c = 25)
    yb = 1.925
    ax.plot([xc(0), xc(0), xc(C25), xc(C25)], [yb - 0.04, yb, yb, yb - 0.04], color="#333333", lw=0.5)
    ax.text(xc(C25 / 2), yb + 0.03, "monitor reads; risk score = running max", ha="center", va="bottom",
            fontsize=6.5, color="#333333")
    # cutoff lines
    ytop, ybot = 1.84, ys[-1] - 0.10
    ax.plot([xc(C25)] * 2, [ybot, ytop], color=OI["blue"], lw=0.9, zorder=2)
    ax.plot([xc(C13)] * 2, [ybot, ytop], color=OI["sky"], lw=0.7, ls=(0, (2, 1.5)), zorder=2)
    ax.text(xc(C25) - 0.05, ybot - 0.03, f"c = {C25} calls (250 env steps)", ha="left", va="top", fontsize=6.5,
            color=OI["blue"])
    ax.text(xc(C13), ybot - 0.03, f"c = {C13}", ha="center", va="top", fontsize=6.5, color=OI["sky"])
    ax.text(xc(0), ybot - 0.03, "policy call 0", ha="center", va="top", fontsize=6.5, color="#555555")
    xo = xc(CMAX) + 0.13                 # outcome column
    ax.text(xo, ytop + 0.02, "outcome", ha="center", va="bottom", fontsize=6.5)
    for k, (y, e) in enumerate(zip(ys, ends)):
        fail = k in fails
        ax.text(0.06, y, f"seed {k + 1}", ha="left", va="center", fontsize=6.5)
        # read part: solid, one tick per policy call; unread part: thin and grey
        ax.plot([xc(0), xc(C25)], [y, y], color="#222222", lw=1.0, solid_capstyle="butt", zorder=3)
        ax.plot([xc(C25), xc(e)], [y, y], color="#b0b0b0", lw=0.6, solid_capstyle="butt", zorder=3)
        for t in range(0, e + 1):
            ax.plot([xc(t)] * 2, [y - 0.025, y + 0.025], color="#222222" if t < C25 else "#b0b0b0", lw=0.35,
                    zorder=3)
        ax.plot([xc(e), xo - 0.06], [y, y], color="#dddddd", lw=0.4, ls=(0, (1, 1.5)), zorder=2)
        col = OI["verm"] if fail else OI["blue"]
        ax.plot(xo, y, marker="X" if fail else "o", ms=4.6, color=col, mec=col, mfc=col if fail else "white",
                mew=0.9, ls="none", zorder=4)
        ax.text(xc(C25) + 0.04, y + 0.06, f"s{k + 1}", ha="left", va="center", fontsize=6.5, color="#222222",
                style="italic", zorder=5)
    # pairs: every failure with every success of the same scene
    xs_ = W - 0.13
    succ = [k for k in range(5) if k not in fails]
    for k in succ:
        ax.plot(xs_, ys[k], marker="o", ms=4.6, color=OI["blue"], mec=OI["blue"], mfc="white", mew=0.9,
                ls="none", zorder=4)
    for f in fails:
        for s in succ:
            ax.plot([xo + 0.07, xs_ - 0.07], [ys[f], ys[s]], color=OI["sky"], lw=0.5, zorder=1)
    ax.text((xo + xs_) / 2, ytop + 0.02, "pairs", ha="center", va="bottom", fontsize=6.5)
    # the rule
    ax.text(0.06, 0.455, "every failure is paired with every success of the same scene;\n"
                        "a pair counts 1 if the failed run has the higher score,\n"
                        "\u00bd if the two scores tie, 0 otherwise", ha="left", va="top", fontsize=6.5,
            linespacing=1.05)
    ax.text(0.06, 0.015, "within-scene AUROC = mean over the pairs; 50 = chance", ha="left", va="bottom",
            fontsize=6.5, weight="bold")
    save(fig, out, "fig_v4_pairing", (W, H))


# ------------------------------------------------------------------------------------------------ figure 2
def fig_main(T, OFF, MAC, out, hyb):
    groups = [dict(key="early", label="Early", sub="c = 13", c=13, col=OI["sky"], mk="s",
                   rows={m: T(f"N-A-13-wi-{m}") for m in MONS + [d for d, *_ in DIFFS]}, mac=MAC),
              dict(key="mid", label="Mid", sub="c = 25", c=25, col=OI["blue"], mk="o",
                   rows={m: T(f"N-A-25-wi-{m}") for m in MONS + [d for d, *_ in DIFFS]}, mac=MAC)]
    # the drawn rows equal the official phase-2 rows (prefix P2: in the report macros)
    for g in groups:
        for k, r in g["rows"].items():
            o = OFF(f"A-{g['c']}-wi-{k}")
            for f in ("value", "lo95", "hi95"):
                assert abs(o[f] - r[f]) < 1e-12, (r["id"], f)
            assert o["n_pairs"] == r["n_pairs"] and o["n_scenes"] == r["n_scenes"]
        assert len({(r["n_pairs"], r["n_scenes"]) for r in g["rows"].values()}) == 1, g["key"]
        for k, r in g["rows"].items():    # the report prints the same numbers under both ids
            for f in ("v", "lo", "hi", "np", "ns", "nt"):
                assert MAC[(r["id"], f)] == MAC[(f"P2:A-{g['c']}-wi-{k}", f)], (r["id"], f)
    pre = OFF("G-dvision")
    pr = groups[0]["rows"][PREREG[1]]
    for f in ("value", "lo95", "hi95"):
        assert abs(pre[f] - pr[f]) < 1e-12
    assert pre["n_pairs"] == pr["n_pairs"]
    if hyb is not None:
        groups.append(hyb)
    ng = len(groups)
    W = WIDE
    H = 2.2 if ng == 2 else 2.65
    fig = plt.figure(figsize=(W, H))
    yb = 0.50                             # bottom of the plot areas (in)
    top = 0.40 if ng == 2 else 0.50       # room for the panel labels and the column headers
    hh = H - yb - top                     # height of the plot areas
    # ---- (a) levels
    ax_w = 1.30 if ng == 2 else 1.10
    ax_x = 0.55
    axa = inch_axes(fig, ax_x, yb, ax_w, hh)
    right = matplotlib.transforms.blended_transform_factory(axa.transAxes, axa.transData)
    left = matplotlib.transforms.blended_transform_factory(fig.transFigure, axa.transData)
    ylab, yt = [], []
    y = 0
    for gi, g in enumerate(groups):
        for m in MONS:
            r = g["rows"][m]
            whisk(axa, r, y, g["col"], g["mk"])
            t = f"{pts(r['value'])} [{pts(r['lo95'])}, {pts(r['hi95'])}]"
            chk = check(g, r, "v lo hi", (pts(r["value"]), pts(r["lo95"]), pts(r["hi95"])))
            axa.text(1.0 + 0.06 / ax_w, y, t, transform=right, ha="left", va="center", fontsize=6.5,
                     color="#222222")
            note("fig_v4_main", "a", f"{g['label']} {g['sub']} {m}", r, printed=t, checked=chk)
            ylab.append(m)
            yt.append(y)
            y += 1
        # group label, rotated, left of the tick labels
        axa.text(0.10 / W, y - 2, f"{g['label']}\n{g['sub']}", transform=left, ha="center", va="center",
                 fontsize=6.5, rotation=90, linespacing=1.0, color="#222222")
        if gi < ng - 1:
            axa.axhline(y - 0.2, color="#999999", lw=0.4, ls=":", zorder=0)
            y += 0.6
    chance_line(axa)
    axa.set_ylim(y - 0.4, -0.6)
    axa.set_yticks(yt)
    axa.set_yticklabels(ylab)
    axa.set_xlim(40, 80)
    axa.set_xticks([40, 50, 60, 70, 80])
    axa.grid(axis="x", color="#eeeeee", lw=0.4, zorder=0)
    axa.set_xlabel("within-scene AUROC (points)")
    axa.text(-(ax_x - 0.04) / ax_w, 1.0 + (top - 0.15) / hh, "(a) level of M4, M6, M7", transform=axa.transAxes, ha="left",
             va="bottom", fontsize=7)
    axa.text(1.0 + 0.06 / ax_w, 1.04, "value [95% CI]", transform=axa.transAxes, ha="left", va="bottom",
             fontsize=6.5, color="#444444")
    # ---- (b) differences, one column per group
    xb0 = ax_x + ax_w + 1.02 + 0.80      # left of the first column (row labels to its left)
    gap = 0.12
    cw = (W - xb0 - 0.05 - gap * (ng - 1)) / ng
    first = None
    for gi, g in enumerate(groups):
        ax = inch_axes(fig, xb0 + gi * (cw + gap), yb, cw, hh)
        ax.axvspan(-DELTA_PTS, DELTA_PTS, color="#e8e8e8", lw=0, zorder=0)
        ax.axvline(0, color="#555555", lw=0.5, zorder=1)
        for i, (k, _, _) in enumerate(DIFFS):
            r = g["rows"][k]
            whisk(ax, r, i + 0.12, g["col"], g["mk"])
            t = f"{spts(r['value'])} [{spts(r['lo95'])}, {spts(r['hi95'])}]"
            chk = check(g, r, "v lo hi", (spts(r["value"]), spts(r["lo95"]), spts(r["hi95"])))
            is_pre = (g["key"] == "early" and k == PREREG[1])
            ax.text(-12.6, i - 0.24, t + (f" {STAR}" if is_pre else ""), ha="left", va="center", fontsize=6.5,
                    color="#222222", zorder=5)
            extra = dict(prereg_id="G-dvision (official_table.csv; report macro N-G-dvision / P2:G-dvision)",
                         prereg_status=pre["status"]) if is_pre else {}
            if is_pre:
                for f, v in (("v", pre["value"]), ("lo", pre["lo95"]), ("hi", pre["hi95"])):
                    assert MAC[("N-G-dvision", f)] == spts(v) == MAC[("P2:G-dvision", f)]
            note("fig_v4_main", "b", f"{g['label']} {g['sub']} {k}", r, printed=t, checked=chk, **extra)
        ax.set_ylim(2.55, -0.6)
        ax.set_yticks([i + 0.0 for i in range(3)])
        if gi == 0:
            ax.set_yticklabels([f"{a}\n{b}" for _, a, b in DIFFS], linespacing=1.0)
            first = ax
        else:
            ax.set_yticklabels([""] * 3)
        ax.set_xlim(-13, 9)
        ax.set_xticks([-10, -5, 0, 5])
        tick_signed(ax)
        ax.set_xlabel("difference (AUROC points)" if ng == 2 else "difference (points)")
        r0 = g["rows"][MONS[0]]
        chk_n(g, r0)
        nl = "\n" if ng > 2 else " / "
        ax.text(0.0, 1.02, f"{g['label']}, {g['sub']}\n{n_int(r0['n_pairs'])} pairs{nl}{n_int(r0['n_scenes'])} "
                           f"scenes", linespacing=1.05, transform=ax.transAxes, ha="left", va="bottom", fontsize=6.5,
                color="#222222")
    first.text(-0.86 / cw, 1.0 + (top - 0.15) / hh, "(b) gain from images", transform=first.transAxes, ha="left", va="bottom",
               fontsize=7)
    # one legend line
    hs = [matplotlib.lines.Line2D([], [], color=g["col"], marker=g["mk"], ms=3.6, mec="white", mew=0.4, lw=1.3)
          for g in groups]
    ls = [f"{g['label']}, {g['sub']}" for g in groups]
    hs += [matplotlib.patches.Patch(color="#e8e8e8", lw=0)]
    ls += ["\u00b13 points"]
    fig.legend(hs, ls, loc="lower left", bbox_to_anchor=(0.0, 0.0), ncol=len(hs), frameon=False, fontsize=6.5,
               columnspacing=1.2)
    fig.text(0.995, 0.035, f"{STAR} pre-registered comparison (\u0394Vision)", ha="right", va="center",
             fontsize=6.5)
    save(fig, out, "fig_v4_main", (W, H))


# ------------------------------------------------------------------------------------------------ figure E1
E1_TABLE = "audit/results/final_1223_v4/v4_table.csv"
E1_MACROS = "docs/report/v4_numbers.tex"
E1_IDS = {"BCE": {"M4": "V4-E1-BCE-M4", "M6": "V4-E1-BCE-M6", "M7": "V4-E1-BCE-M7", "M6mM4": "V4-E1-BCE-M6mM4",
                  "M7mM6": "V4-E1-BCE-M7mM6", "M7mM4": "V4-E1-G-BCE"},
          "Hybrid": {"M4": "V4-E1-HYB-M4", "M6": "V4-E1-HYB-M6", "M7": "V4-E1-HYB-M7", "M6mM4": "V4-E1-HYB-M6mM4",
                     "M7mM6": "V4-E1-HYB-M7mM6", "M7mM4": "V4-E1-G-HYB"},
          "I": "V4-E1-I"}
DAGGER = "†"
NOT_JUDGED = "not judged"


def n_count(s):
    """Integer count from a cell such as '815' or '815.0' (v4_table.csv keeps the pandas float text)."""
    x = Decimal(s)
    assert x == x.to_integral_value() and x >= 0, s
    return f"{int(x):,}"


def fig_e1(E, MAC4, T, out):
    """fig_v4_e1: E1 at Mid (c = 25), BCE (stored phase-1 OOF scores) and Hybrid = BCE + 0.5 R; (a) levels of M4, M6,
    M7; (b) the three differences under each objective; (c) I = G(Hybrid) - G(BCE). A quantity whose formal reading
    in v4_table.csv is 'not judged ...' carries a dagger (G(Hybrid), I)."""
    groups = []
    for key, col, mk in (("BCE", OI["blue"], "o"), ("Hybrid", OI["orange"], "D")):
        rows = {k: E(i) for k, i in E1_IDS[key].items()}
        groups.append(dict(key=key, label=key, sub="c = 25", col=col, mk=mk, rows=rows, mac=MAC4,
                           mac_name=E1_MACROS))
    rI = E(E1_IDS["I"])
    # BCE rows of E1 are the stored phase-1 numbers: equal to N-A-25-wi-* of main_table.csv
    for k, r in groups[0]["rows"].items():
        o = T(f"N-A-25-wi-{k}")
        for f in ("value", "lo95", "hi95"):
            assert abs(o[f] - r[f]) < 1e-12, (r["id"], f)
    allrows = [r for g in groups for r in g["rows"].values()] + [rI]
    assert len({(n_count(r["n_pairs"]), n_count(r["n_scenes"])) for r in allrows}) == 1, "rows differ in pairs"
    mark = {r["id"]: r["reading"].startswith(NOT_JUDGED) for r in allrows}
    assert mark["V4-E1-G-HYB"] and mark["V4-E1-I"], "formal status changed; revisit the caption"
    W, H = WIDE, 2.45
    fig = plt.figure(figsize=(W, H))
    yb, top = 0.50, 0.55
    hh = H - yb - top
    # ---- (a) levels
    ax_x, ax_w = 0.55, 1.05
    axa = inch_axes(fig, ax_x, yb, ax_w, hh)
    right = matplotlib.transforms.blended_transform_factory(axa.transAxes, axa.transData)
    left = matplotlib.transforms.blended_transform_factory(fig.transFigure, axa.transData)
    ylab, yt = [], []
    y = 0
    for gi, g in enumerate(groups):
        for m in MONS:
            r = g["rows"][m]
            whisk(axa, r, y, g["col"], g["mk"])
            t = f"{pts(r['value'])} [{pts(r['lo95'])}, {pts(r['hi95'])}]"
            chk = check(g, r, "v lo hi", (pts(r["value"]), pts(r["lo95"]), pts(r["hi95"])))
            axa.text(1.0 + 0.06 / ax_w, y, t + (f" {DAGGER}" if mark[r["id"]] else ""), transform=right, ha="left",
                     va="center", fontsize=6.5, color="#222222")
            note("fig_v4_e1", "a", f"{g['label']} {g['sub']} {m}", r, printed=t, checked=chk,
                 formal_reading=r["reading"])
            ylab.append(m)
            yt.append(y)
            y += 1
        axa.text(0.10 / W, y - 2, f"{g['label']}\n{g['sub']}", transform=left, ha="center", va="center",
                 fontsize=6.5, rotation=90, linespacing=1.0, color="#222222")
        if gi < len(groups) - 1:
            axa.axhline(y - 0.2, color="#999999", lw=0.4, ls=":", zorder=0)
            y += 0.6
    chance_line(axa)
    axa.set_ylim(y - 0.4, -0.6)
    axa.set_yticks(yt)
    axa.set_yticklabels(ylab)
    axa.set_xlim(40, 80)
    axa.set_xticks([40, 50, 60, 70, 80])
    axa.grid(axis="x", color="#eeeeee", lw=0.4, zorder=0)
    axa.set_xlabel("within-scene AUROC (points)")
    axa.text(-(ax_x - 0.04) / ax_w, 1.0 + (top - 0.15) / hh, "(a) level of M4, M6, M7", transform=axa.transAxes,
             ha="left", va="bottom", fontsize=7)
    axa.text(1.0 + 0.06 / ax_w, 1.04, "value [95% CI]", transform=axa.transAxes, ha="left", va="bottom",
             fontsize=6.5, color="#444444")
    # ---- (b) differences under each objective, (c) I
    xb0 = ax_x + ax_w + 0.98 + 0.78
    gap = 0.12
    cw = (W - xb0 - 0.05 - gap * 2) / 3
    n0 = allrows[0]
    cols = []
    for gi, g in enumerate(groups + [None]):
        ax = inch_axes(fig, xb0 + gi * (cw + gap), yb, cw, hh)
        cols.append(ax)
        ax.axvspan(-DELTA_PTS, DELTA_PTS, color="#e8e8e8", lw=0, zorder=0)
        ax.axvline(0, color="#555555", lw=0.5, zorder=1)
        if g is not None:
            for i, (k, _, _) in enumerate(DIFFS):
                r = g["rows"][k]
                whisk(ax, r, i + 0.12, g["col"], g["mk"])
                t = f"{spts(r['value'])} [{spts(r['lo95'])}, {spts(r['hi95'])}]"
                chk = check(g, r, "v lo hi", (spts(r["value"]), spts(r["lo95"]), spts(r["hi95"])))
                ax.text(-12.6, i - 0.24, t + (f" {DAGGER}" if mark[r["id"]] else ""), ha="left", va="center",
                        fontsize=6.5, color="#222222", zorder=5)
                note("fig_v4_e1", "b", f"{g['label']} {g['sub']} {k}", r, printed=t, checked=chk,
                     formal_reading=r["reading"])
            head = f"{g['label']}, {g['sub']}\n{n_count(n0['n_pairs'])} pairs\n{n_count(n0['n_scenes'])} scenes"
        else:
            i = 2                                           # the M7 - M4 row
            whisk(ax, rI, i + 0.12, "#222222", "s")
            t = f"{spts(rI['value'])} [{spts(rI['lo95'])}, {spts(rI['hi95'])}]"
            chk = check(dict(mac=MAC4, mac_name=E1_MACROS), rI, "v lo hi",
                        (spts(rI["value"]), spts(rI["lo95"]), spts(rI["hi95"])))
            ax.text(-12.6, i - 0.24, t + (f" {DAGGER}" if mark[rI["id"]] else ""), ha="left", va="center",
                    fontsize=6.5, color="#222222", zorder=5)
            note("fig_v4_e1", "c", "I = G(Hybrid) - G(BCE), c = 25", rI, printed=t, checked=chk,
                 formal_reading=rI["reading"])
            head = f"Hybrid {MINUS} BCE\n(change of\nM7 {MINUS} M4)"
        ax.set_ylim(2.55, -0.6)
        ax.set_yticks([0.0, 1.0, 2.0])
        if gi == 0:
            ax.set_yticklabels([f"{a}\n{b}" for _, a, b in DIFFS], linespacing=1.0)
        else:
            ax.set_yticklabels([""] * 3)
        ax.set_xlim(-13, 9)
        ax.set_xticks([-10, -5, 0, 5])
        tick_signed(ax)
        ax.set_xlabel("difference (points)")
        ax.text(0.0, 1.02, head, linespacing=1.05, transform=ax.transAxes, ha="left", va="bottom", fontsize=6.5,
                color="#222222")
    for f, v in (("np", n_count(n0["n_pairs"])), ("ns", n_count(n0["n_scenes"]))):
        for r in allrows:
            assert MAC4[(r["id"], f)] == v, (r["id"], f)
    cols[0].text(-0.84 / cw, 1.0 + (top - 0.15) / hh, "(b) differences between monitors", transform=cols[0].transAxes,
                 ha="left", va="bottom", fontsize=7)
    cols[2].text(0.0, 1.0 + (top - 0.15) / hh, "(c) I", transform=cols[2].transAxes, ha="left", va="bottom",
                 fontsize=7)
    hs = [matplotlib.lines.Line2D([], [], color=g["col"], marker=g["mk"], ms=3.6, mec="white", mew=0.4, lw=1.3)
          for g in groups]
    ls = [f"{g['label']}, {g['sub']}" for g in groups]
    hs += [matplotlib.lines.Line2D([], [], color="#222222", marker="s", ms=3.6, mec="white", mew=0.4, lw=1.3),
           matplotlib.patches.Patch(color="#e8e8e8", lw=0)]
    ls += ["I", "±3 points"]
    fig.legend(hs, ls, loc="lower left", bbox_to_anchor=(0.0, 0.0), ncol=len(hs), frameon=False, fontsize=6.5,
               columnspacing=1.2)
    fig.text(0.995, 0.035, f"{DAGGER} not judged (label-permutation control)", ha="right", va="center",
             fontsize=6.5)
    save(fig, out, "fig_v4_e1", (W, H))


# ------------------------------------------------------------------------------------------------ figure E1 + E2
ADDED_IDS = [("BCE", "LSTM,\nBCE", OI["blue"], "o", [("M4", "V4-E1-BCE-M4"), ("M6", "V4-E1-BCE-M6"),
                                                       ("M7", "V4-E1-BCE-M7")]),
             ("Hybrid", "LSTM,\nHybrid", OI["orange"], "D", [("M4", "V4-E1-HYB-M4"), ("M6", "V4-E1-HYB-M6"),
                                                              ("M7", "V4-E1-HYB-M7")]),
             ("ReAP", "external\n(adapted)", OI["green"], "s", [("ReAP", "V4-E2-REAP")])]
ADDED_REF = {"V4-E2-REF-M4": "V4-E1-BCE-M4", "V4-E2-REF-M7": "V4-E1-BCE-M7"}


def fig_added(E, MAC4, T, out):
    """fig_v4_added: the monitors of the two added experiments at Mid (c = 25) on the same 815 within-scene pairs,
    levels only (no difference panel): M4, M6, M7 under BCE (stored phase-1 OOF scores), M4, M6, M7 under
    Hybrid = BCE + 0.5 R (E1), and ReAP (adaptation of the official code, E2). One column wide. Values by id from
    audit/results/final_1223_v4/v4_table.csv, printed text checked against docs/report/v4_numbers.tex; the BCE rows
    equal N-A-25-wi-* of main_table.csv and the stored reference rows of E2 (V4-E2-REF-M4 / -M7)."""
    blocks = [(k, lab, col, mk, [(m, E(i)) for m, i in ids]) for k, lab, col, mk, ids in ADDED_IDS]
    allrows = [r for *_, rs in blocks for _, r in rs]
    for m, r in blocks[0][4]:                       # BCE = stored phase-1 numbers
        o = T(f"N-A-25-wi-{m}")
        for f in ("value", "lo95", "hi95"):
            assert abs(o[f] - r[f]) < 1e-12, (r["id"], f)
    for ref, e1 in ADDED_REF.items():               # E2 anchors equal the E1 BCE rows
        a, b = E(ref), E(e1)
        for f in ("value", "lo95", "hi95"):
            assert abs(a[f] - b[f]) < 1e-12, (ref, f)
    assert len({(n_count(r["n_pairs"]), n_count(r["n_scenes"])) for r in allrows}) == 1, "rows differ in pairs"
    for r in allrows:                               # levels with a reading word, none "not judged"
        assert not r["reading"].startswith(NOT_JUDGED), r["id"]
        for f in ("np", "ns"):
            assert MAC4[(r["id"], f)] == n_count(r["n_pairs" if f == "np" else "n_scenes"]), (r["id"], f)
    W, H = COL, 2.55
    fig = plt.figure(figsize=(W, H))
    yb, top = 0.40, 0.42
    hh = H - yb - top
    ax_x, ax_w = 0.98, 1.24
    ax = inch_axes(fig, ax_x, yb, ax_w, hh)
    right = matplotlib.transforms.blended_transform_factory(ax.transAxes, ax.transData)
    left = matplotlib.transforms.blended_transform_factory(fig.transFigure, ax.transData)
    ylab, yt = [], []
    y = 0
    for bi, (key, lab, col, mk, rs) in enumerate(blocks):
        y0 = y
        for m, r in rs:
            whisk(ax, r, y, col, mk)
            t = f"{pts(r['value'])} [{pts(r['lo95'])}, {pts(r['hi95'])}]"
            chk = check(dict(mac=MAC4, mac_name=E1_MACROS), r, "v lo hi",
                        (pts(r["value"]), pts(r["lo95"]), pts(r["hi95"])))
            ax.text(1.0 + 0.06 / ax_w, y, t, transform=right, ha="left", va="center", fontsize=6.5, color="#222222")
            note("fig_v4_added", "a", f"{key} c = 25 {m}", r, printed=t, checked=chk, formal_reading=r["reading"])
            ylab.append(m)
            yt.append(y)
            y += 1
        ax.text(0.06 / W, (y0 + y - 1) / 2, lab, transform=left, ha="left", va="center", fontsize=6.5,
                linespacing=1.0, color="#222222")
        if bi < len(blocks) - 1:
            ax.axhline(y - 0.2, color="#999999", lw=0.4, ls=":", zorder=0)
            y += 0.6
    chance_line(ax)
    ax.set_ylim(y - 0.4, -0.6)
    ax.set_yticks(yt)
    ax.set_yticklabels(ylab)
    ax.set_xlim(40, 80)
    ax.set_xticks([40, 50, 60, 70, 80])
    ax.grid(axis="x", color="#eeeeee", lw=0.4, zorder=0)
    ax.set_xlabel("within-scene AUROC (points)")
    ax.text(1.0 + 0.06 / ax_w, 1.01, "value [95% CI]", transform=ax.transAxes, ha="left", va="bottom",
            fontsize=6.5, color="#444444")
    n0 = allrows[0]
    fig.text(0.06 / W, 1.0 - 0.05 / H, f"Mid, c = 25: the same {n_count(n0['n_pairs'])} pairs, "
             f"{n_count(n0['n_scenes'])} scenes (levels only)", ha="left", va="top", fontsize=7)
    save(fig, out, "fig_v4_added", (W, H))


MACS = {}


def check(g, r, fields, texts):
    """Printed numbers equal the macros of the same id; returns the macro file used or None."""
    mac = g["mac"]
    if mac is None:
        return None
    for f, t in zip(fields.split(), texts):
        want = mac[(g["mac_prefix"] + r["id"] if "mac_prefix" in g else r["id"], f)]
        assert t == want, (r["id"], f, t, want)
    return g.get("mac_name", MACROS)


def chk_n(g, r):
    if g["mac"] is None:
        return
    rid = g["mac_prefix"] + r["id"] if "mac_prefix" in g else r["id"]
    assert g["mac"][(rid, "np")] == n_int(r["n_pairs"]), rid
    assert g["mac"][(rid, "ns")] == n_int(r["n_scenes"]), rid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir")
    ap.add_argument("--hybrid", help="table with the rows of the 'Mid, Hybrid objective' group")
    ap.add_argument("--hybrid-ids", help="M4=ID,M6=ID,M7=ID,M6mM4=ID,M7mM6=ID,M7mM4=ID")
    ap.add_argument("--hybrid-macros", help="macro file to check the printed hybrid numbers against")
    ap.add_argument("--hybrid-macro-prefix", default="", help="prefix of the hybrid ids in that macro file")
    ap.add_argument("--hybrid-label", default="Mid, Hybrid", help="'<label>, <sub>' of the third group")
    ap.add_argument("--figures", default="pairing,main",
                    help="comma list of figures to write: pairing, main, e1 (default: pairing,main)")
    a = ap.parse_args()
    which = set(a.figures.split(","))
    assert which <= {"pairing", "main", "e1", "added"} and which, which
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    style()
    MAC = macro_text(MACROS)
    main_df = read(MAIN).set_index("id", drop=False)
    off_df = read(OFFICIAL).set_index("id", drop=False)
    assert main_df.index.is_unique and off_df.index.is_unique
    inputs = [MAIN, OFFICIAL, MACROS]
    hyb = None
    if a.hybrid:
        assert a.hybrid_ids, "--hybrid needs --hybrid-ids"
        ids = dict(kv.split("=", 1) for kv in a.hybrid_ids.split(","))
        need = MONS + [d for d, *_ in DIFFS]
        assert sorted(ids) == sorted(need), ids
        hdf = read(a.hybrid).set_index("id", drop=False)
        assert hdf.index.is_unique
        rows = {k: row(hdf, ids[k]) for k in need}
        lab, _, sub = a.hybrid_label.partition(", ")
        hyb = dict(key="hybrid", label=lab, sub=sub or "c = 25", c=25, col=OI["orange"], mk="D", rows=rows,
                   mac=macro_text(a.hybrid_macros) if a.hybrid_macros else None,
                   mac_prefix=a.hybrid_macro_prefix, mac_name=a.hybrid_macros)
        assert len({(r["n_pairs"], r["n_scenes"]) for r in rows.values()}) == 1, "hybrid rows differ in pairs"
        inputs += [a.hybrid] + ([a.hybrid_macros] if a.hybrid_macros else [])
    if "pairing" in which:
        fig_pairing(out)
    if "main" in which:
        fig_main(lambda i: row(main_df, i), lambda i: row(off_df, i), MAC, out, hyb)
    if "e1" in which:
        e1_df = read(E1_TABLE).set_index("id", drop=False)
        assert e1_df.index.is_unique
        fig_e1(lambda i: row(e1_df, i), macro_text(E1_MACROS), lambda i: row(main_df, i), out)
        inputs += [E1_TABLE, E1_MACROS]
    if "added" in which:
        e_df = read(E1_TABLE).set_index("id", drop=False)
        assert e_df.index.is_unique
        fig_added(lambda i: row(e_df, i), macro_text(E1_MACROS), lambda i: row(main_df, i), out)
        inputs += [p for p in (E1_TABLE, E1_MACROS) if p not in inputs]
    added_note = (" fig_v4_added: levels only at Mid (c = 25) on the same within-scene pairs, M4, M6, M7 under BCE "
                  "(stored), M4, M6, M7 under Hybrid (E1) and ReAP (adapted, E2); table_id = row of "
                  "audit/results/final_1223_v4/v4_table.csv; formal_reading = its reading column; no difference is "
                  "drawn." if "added" in which else "")
    vj = {"note": "machine-written by complementarity/scripts/v4_figure.py; every number drawn in the figures "
                  "written by this run (" + ", ".join(f"fig_v4_{w}" for w in sorted(which)) + "). fig_v4_pairing is "
                  "a schematic with design constants only (c = 13 and c = 25 policy calls, 10 environment steps per "
                  "call, five runs of one scene). fig_v4_main: table_id = row of "
                  "audit/results/final_1223_v3/main_table.csv (equal to the row A-<c>-wi-<x> of "
                  "complementarity/results/09_phase2_summary/official_table.csv). fig_v4_e1: table_id = row of "
                  "audit/results/final_1223_v4/v4_table.csv; formal_reading = its reading column (a dagger on the "
                  "figure marks 'not judged'). Drawn x 100 = AUROC points. 'printed' = text on the figure; "
                  "'printed_checked_against' = macro file it equals (null: not checked)." + added_note,
          "inputs": inputs, "figures": sorted(f"fig_v4_{w}" for w in which), "values": VALS}
    (out / "values.json").write_text(json.dumps(vj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(which)} figures (pdf, png) and values.json to {out}; {len(VALS)} drawn numbers")


if __name__ == "__main__":
    main()
