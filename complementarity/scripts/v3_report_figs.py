#!/usr/bin/env python3
"""Compact versions of the three v3 main figures for a two-column report page (full text width 6.875 in).

    $COMP_PY -B complementarity/scripts/v3_report_figs.py <outdir>

Run on a server in the mirror checkout (numpy, pandas, matplotlib); <outdir> is normally
$COMP_WORK/out/final_1223_v3/report_figs (fetched with: bash complementarity/tools/fetch_v3.sh report_figs).
Reads ONLY tracked files:
    audit/results/final_1223_v3/main_table.csv           every drawn statistic, by id
    audit/results/final_1223_v3/safe_by_task.csv          per-split composition of the unseen same-task pairs
    audit/results/final_1223_v3/safe/safe_decomposition.csv   (cross-check of the pair counts)
    audit/results/final_1223_v3/A/example_two_scenes.csv  the worked example of analysis A (real M4 scores)
    docs/report/v3_numbers.tex                            (cross-check: printed points equal the report macros)
Writes fig_v3_safe, fig_v3_replacement, fig_v3_visual as .pdf (no creation date) and .png (200 dpi), and
values.json (every drawn number with its main_table id or source selector). Deterministic: two runs give
byte-identical files. AUROC values are drawn and printed in points (x 100), printed with one decimal and the
rounding of complementarity/scripts/v3_report_numbers.py. No titles or footers: the LaTeX captions carry them.
"""
import json
import re
import sys
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

# the repository root (the working directory when the script is piped to python on stdin)
REPO = Path(__file__).resolve().parents[2] if str(globals().get("__file__", "")).endswith(".py") else Path.cwd()
V3 = "audit/results/final_1223_v3"
MAIN = f"{V3}/main_table.csv"
BYTASK = f"{V3}/safe_by_task.csv"
DECOMP = f"{V3}/safe/safe_decomposition.csv"
EXAMPLE = f"{V3}/A/example_two_scenes.csv"
MACROS = "docs/report/v3_numbers.tex"
WIDTH = 6.875
DELTA_PTS = 3.0
MIN_PT = 6.5
OI = {"blue": "#0072B2", "orange": "#E69F00", "green": "#009E73", "verm": "#D55E00", "sky": "#56B4E9",
      "purple": "#CC79A7", "grey": "#777777", "black": "#000000"}
CC = {13: (OI["sky"], "s"), 25: (OI["blue"], "o")}
MINUS = "\u2212"


# ------------------------------------------------------------------------------------------------ helpers
def read(rel):
    return pd.read_csv(REPO / rel, dtype=str, keep_default_na=False)


class Table:
    def __init__(self):
        self.df = read(MAIN).set_index("id", drop=False)
        assert self.df.index.is_unique

    def __getitem__(self, i):
        r = self.df.loc[i]
        f = (lambda s: None if s == "" else float(s))
        return dict(id=i, value=f(r["value"]), lo95=f(r["lo95"]), hi95=f(r["hi95"]), n_pairs=r["n_pairs"],
                    n_scenes=r["n_scenes"], n_tasks=r["n_tasks"], status=r["status"], unit=r["unit"])


def q(x, scale, dec):
    """Same rule as v3_report_numbers.py: exact value of the double x * scale, half to even."""
    return Decimal(x * scale).quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_EVEN)


def pts(x):
    """Unsigned points, 1 decimal."""
    return format(abs(q(x, 100, 1)), "f")


def spts(x, dec=1, scale=100):
    """Signed points (sign of the raw value kept when it rounds to zero); typographic minus."""
    body = format(abs(q(x, scale, dec)), "f")
    return body if x == 0 else ("+" if x > 0 else MINUS) + body


def n_int(s):
    assert re.fullmatch(r"\d+", s), s
    return f"{int(s):,}"


def macro_text():
    d = {}
    for line in (REPO / MACROS).read_text(encoding="utf-8").splitlines():
        m = re.match(r"\\VthreeDef\{([^}]*)\}\{([a-z]+)\}\{(.*?)\}(?: % .*)?$", line)
        if m:
            d[(m.group(1), m.group(2))] = m.group(3).replace("$", "").replace("-", MINUS).replace("{,}", ",")
    return d


MAC = None
VALS = []


def note(fig, panel, label, r=None, scale=100, printed=None, **extra):
    """Record a drawn number; r is a main_table row (by id) or None with extra source/selector fields."""
    e = dict(figure=fig, panel=panel, label=label)
    if r is not None:
        e.update(table_id=r["id"], value=r["value"], lo95=r["lo95"], hi95=r["hi95"], drawn_scale=scale)
    e.update(extra)
    if printed is not None:
        e["printed"] = printed
    VALS.append(e)


def check_printed(r, field, text):
    """A printed number must equal the report macro of the same row."""
    want = MAC[(r["id"], field)]
    assert text == want, (r["id"], field, text, want)


def style():
    plt.rcParams.update({
        "font.family": ["DejaVu Sans"], "font.size": 7, "axes.titlesize": 7.5, "axes.labelsize": 7,
        "xtick.labelsize": 6.5, "ytick.labelsize": 7, "legend.fontsize": 6.5, "axes.spines.top": False,
        "axes.spines.right": False, "axes.edgecolor": "#444444", "axes.linewidth": 0.5,
        "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
        "xtick.major.pad": 1.5, "ytick.major.pad": 1.5, "axes.labelpad": 2.0, "axes.titlepad": 3.0,
        "hatch.linewidth": 0.6, "pdf.fonttype": 42, "ps.fonttype": 42, "svg.hashsalt": "v3",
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
    return [t for t in ts if t.get_visible() and t.get_text().strip()]


def save(fig, out: Path, name: str, height: float):
    w, h = fig.get_size_inches()
    assert abs(w - WIDTH) < 1e-9 and abs(h - height) < 1e-9, (w, h)
    small = [(t.get_text(), t.get_fontsize()) for t in all_texts(fig) if t.get_fontsize() < MIN_PT - 1e-9]
    assert not small, small
    big = [(t.get_text(), t.get_fontsize()) for t in all_texts(fig) if t.get_fontsize() > 8 + 1e-9]
    assert not big, big
    fig.savefig(out / f"{name}.pdf", metadata={"CreationDate": None, "ModDate": None, "Producer": None,
                                               "Creator": None})
    fig.savefig(out / f"{name}.png", dpi=200, metadata={"Software": None})
    plt.close(fig)


def tick_signed(ax, axis="x"):
    fmtr = matplotlib.ticker.FuncFormatter(lambda v, _: "0" if v == 0 else f"{'+' if v > 0 else MINUS}{abs(v):g}")
    (ax.xaxis if axis == "x" else ax.yaxis).set_major_formatter(fmtr)


def whisk(ax, r, y, col, mk, scale=100, lw=1.3, ms=3.6, label=None, z=3):
    ax.plot([scale * r["lo95"], scale * r["hi95"]], [y, y], color=col, lw=lw, solid_capstyle="butt", zorder=z)
    ax.plot(scale * r["value"], y, marker=mk, color=col, ms=ms, mec="white", mew=0.4, ls="none", zorder=z + 1,
            label=label)


def band(ax, horizontal=False):
    if horizontal:
        ax.axhspan(-DELTA_PTS, DELTA_PTS, color="#e8e8e8", lw=0, zorder=0)
        ax.axhline(0, color="#555555", lw=0.5, zorder=1)
    else:
        ax.axvspan(-DELTA_PTS, DELTA_PTS, color="#e8e8e8", lw=0, zorder=0)
        ax.axvline(0, color="#555555", lw=0.5, zorder=1)


# ------------------------------------------------------------------------------------------------ RQ1
def fig_safe(T, out):
    H = 2.2
    fig = plt.figure(figsize=(WIDTH, H))
    axa = fig.add_axes([0.075, 0.16, 0.22, 0.74])
    axb = fig.add_axes([0.315, 0.16, 0.22, 0.74], sharey=axa)
    axc = fig.add_axes([0.655, 0.16, 0.235, 0.74])
    groups = ["S0", "S1", "S2", "MEAN"]
    xl = ["0", "1", "2", "mean"]
    bw = 0.36
    for ax, st, title, panel in ((axa, "SEEN", "(a) seen tasks", "a"), (axb, "UNS", "(b) unseen tasks", "b")):
        ax.axhline(0, color="#444444", lw=0.5, zorder=1)
        ax.axvline(2.5, color="#999999", lw=0.4, ls=":", zorder=0)
        for g_i, g in enumerate(groups):
            for kind, dx, fc, hatch, lab in (("POOL", -bw / 2, OI["blue"], None, "pooled pairs"),
                                            ("SAME", bw / 2, OI["verm"], "//////", "same-task pairs")):
                r = T[f"S-{st}-{kind}-{g}"]
                ax.bar(g_i + dx, 100 * r["value"], bw, color=fc if hatch is None else "white", ec=fc, lw=0.6,
                       hatch=hatch, zorder=2, label=lab if g_i == 0 else None)
                if r["lo95"] is not None:
                    ax.errorbar(g_i + dx, 100 * r["value"], yerr=[[100 * (r["value"] - r["lo95"])],
                                                                  [100 * (r["hi95"] - r["value"])]],
                                fmt="none", ecolor="#222222", elinewidth=0.6, capsize=1.4, capthick=0.6, zorder=3)
                note("fig_v3_safe", panel, f"{st} {kind} split {g}", r)
        ax.set_xticks(range(4))
        ax.set_xticklabels(xl)
        ax.set_xlabel("SAFE split")
        ax.set_title(title, loc="left")
        ax.set_xlim(-0.6, 3.6)
    axa.set_ylim(-60, 30)
    axa.set_yticks(range(-60, 31, 10))
    tick_signed(axa, "y")
    axa.set_ylabel(f"\u0394 = SAFE-LSTM {MINUS} STAC-Single\n(AUROC points)")
    plt.setp(axb.get_yticklabels(), visible=False)
    axa.legend(loc="lower left", frameon=False)
    # (c) composition of the unseen same-task pairs
    bt = read(BYTASK)
    bt = bt[(bt.window == "task_min_step") & (bt.eval_set == "val_unseen")]
    dec = read(DECOMP)
    dec = dec[dec.eval_set == "val_unseen"]
    greys = ["#c9c9c9", "#e3e3e3", "#b0b0b0"]
    for s in (0, 1, 2):
        alltask = bt[(bt.split == str(s)) & (bt.row_type == "task")].copy()
        alltask["n"] = alltask.n_pairs.astype(int)
        one_class = alltask[alltask.n == 0]
        rows = alltask[alltask.n > 0].sort_values("task_id", key=lambda c: c.astype(int))
        same = bt[(bt.split == str(s)) & (bt.row_type == "same_task")].iloc[0]
        rs = T[f"S-UNS-SAME-S{s}"]
        assert int(same.n_pairs) == rows.n.sum() == int(rs["n_pairs"]) == \
            int(dec[dec.split == str(s)].iloc[0].n_pairs_same_task), s
        y = s
        left = 0.0
        gi = 0
        for _, t in rows.iterrows():
            share = float(t.share_of_same_task_pairs)
            assert abs(share - t.n / rows.n.sum()) < 1e-9
            is5 = t.task_id == "5"
            if is5:
                rt = T[f"S-UNS-T5-SHARE-S{s}"]
                assert rt["value"] == share and int(rt["n_pairs"]) == t.n, s
            col = "#333333" if is5 else greys[gi % 3]
            gi += 0 if is5 else 1
            axc.barh(y, 100 * share, left=100 * left, height=0.62, color=col, ec="white", lw=0.6, zorder=2)
            cx = 100 * (left + share / 2)
            txt = f"T{t.task_id}\n{t.n:,}"
            if share >= 0.12:
                axc.text(cx, y, txt, ha="center", va="center", fontsize=6.5, linespacing=1.0,
                         color="white" if is5 else "black", zorder=3)
            else:
                axc.text(100 * (left + share) + 1.0, y - 0.0, txt, ha="left", va="center", fontsize=6.5,
                         linespacing=1.0, zorder=3, clip_on=False)
            sel = f"window=task_min_step; eval_set=val_unseen; split={s}; row_type=task; task_id={t.task_id}"
            note("fig_v3_safe", "c", f"split {s} task {t.task_id} share", None, source=BYTASK, selector=sel,
                 value=share, n_pairs=int(t.n), table_id=f"S-UNS-T5-SHARE-S{s}" if is5 else None)
            left += share
        lab = f"split {s}\n{int(same.n_pairs):,} pairs"
        if len(one_class):
            lab += "\n" + ", ".join(f"T{x}" for x in one_class.task_id) + ": one outcome"
        axc.text(-3, y, lab, ha="right", va="center", fontsize=6.5, linespacing=1.05)
        d = spts(rs["value"])
        check_printed(rs, "v", d)
        axc.text(133, y, f"{d}", ha="right", va="center", fontsize=7, clip_on=False)
        note("fig_v3_safe", "c", f"same-task Delta split {s}", rs, printed=d)
    axc.set_xlim(0, 100)
    axc.set_ylim(2.5, -0.5)
    axc.set_yticks([])
    axc.spines["left"].set_visible(False)
    axc.set_xticks([0, 25, 50, 75, 100])
    axc.set_xlabel("share of the same-task pairs (%)")
    axc.set_title("(c) unseen: tasks in the same-task pairs", loc="left", x=-0.42)
    axc.text(133, -0.62, "same-task \u0394", ha="right", va="center", fontsize=6.5, color="#333333",
              clip_on=False)
    save(fig, out, "fig_v3_safe", H)


# ------------------------------------------------------------------------------------------------ RQ2
def fig_replacement(T, out):
    H = 2.5
    fig = plt.figure(figsize=(WIDTH, H))
    ex = read(EXAMPLE)
    runs = ex[ex.row_type == "run"]
    s0 = ex[(ex.row_type == "summary") & (ex.monitor == "M4") & (ex.seed == "0")].iloc[0]
    comp = ex[(ex.row_type == "comparison") & (ex.monitor == "M4") & (ex.seed == "0")]
    ax = fig.add_axes([0.0, 0.0, 0.42, 1.0])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    task = runs.task.iloc[0].split("/")[-1].split("_")
    ax.text(0.15, 9.75, f"(a) one real pair: {task[0]}_{task[1]}; M4, training seed 0; c = 13", ha="left", va="top",
            fontsize=7.5)
    xs = {"scene of i (failure)": 0.35, "scene of j (success)": 5.55}
    pos = {}
    for side, x0 in xs.items():
        rr = runs[runs.scene_side == side].sort_values("noise_seed", key=lambda s: s.astype(int))
        ax.add_patch(matplotlib.patches.FancyBboxPatch((x0, 2.05), 4.1, 6.3, boxstyle="round,pad=0.04",
                                                       fc="#f4f4f4", ec="#aaaaaa", lw=0.5))
        ax.text(x0 + 2.05, 8.55, f"initial state {rr.init.iloc[0]}", ha="center", va="bottom", fontsize=7)
        for k, (_, r) in enumerate(rr.iterrows()):
            y = 7.85 - k * 1.08
            fail = r.fail == "1"
            elig = r.eligible == "True"
            col = (OI["verm"] if fail else OI["blue"]) if elig else "#bbbbbb"
            ax.plot(x0 + 0.38, y, marker="X" if fail else "o", ms=4.6, color=col, mec=col,
                    mfc=col if fail else "white", mew=0.9, ls="none")
            tag = {"i": "i", "j": "j", "donor": "k" if side.startswith("scene of i") else "l"}.get(r.role, "\u2013")
            tcol = "black" if elig else "#999999"
            ax.text(x0 + 0.85, y, tag, va="center", fontsize=7, color=tcol, style="italic",
                    weight="bold" if r.role in ("i", "j") else "normal")
            ax.text(x0 + 1.35, y, f"ns {r.noise_seed}", va="center", fontsize=6.5, color=tcol)
            sc = f"{float(r.score_M4_seed0):.4f}" if elig else "excluded"
            ax.text(x0 + 3.95, y, sc, va="center", ha="right", fontsize=6.5, color=tcol)
            if elig:
                note("fig_v3_replacement", "a", f"M4 seed-0 score, {side}, noise seed {r.noise_seed}", None,
                     source=EXAMPLE, selector=f"row_type=run; row={r.row}; column=score_M4_seed0",
                     value=float(r.score_M4_seed0), printed=sc)
            pos[r.row] = (x0, y, r.role)
    xi, xj = xs["scene of i (failure)"] + 4.15, xs["scene of j (success)"] - 0.05
    ki = [k for k, v in pos.items() if v[2] == "donor" and v[0] == xs["scene of i (failure)"]]
    lj = [k for k, v in pos.items() if v[2] == "donor" and v[0] == xs["scene of j (success)"]]
    # the donor pairs drawn are exactly the comparisons of Peer in the example file
    peer_pairs = {(a, b) for a, b, p in zip(comp.k_row, comp.l_row, comp.in_peer) if p == "True"}
    assert peer_pairs == {(k, l_) for k in ki for l_ in lj}, "donor pairs differ from the example file"
    assert len(peer_pairs) == int(float(s0.peer_count))
    for k in ki:
        for l_ in lj:
            ax.plot([xi, xj], [pos[k][1], pos[l_][1]], color=OI["sky"], lw=0.35, zorder=1)
    i_ = [k for k, v in pos.items() if v[2] == "i"][0]
    j_ = [k for k, v in pos.items() if v[2] == "j"][0]
    ax.annotate("", xy=(xj, pos[j_][1]), xytext=(xi, pos[i_][1]),
                arrowprops=dict(arrowstyle="-|>", color="black", lw=1.0, mutation_scale=7, shrinkA=0, shrinkB=0),
                zorder=3)
    own, peer, R = float(s0.own), float(s0.peer), float(s0.R)
    note("fig_v3_replacement", "a", "Own, Peer, R of the example (M4, training seed 0)", None, source=EXAMPLE,
         selector="row_type=summary; monitor=M4; seed=0", own=own, peer=peer, R=R,
         peer_sum=float(s0.peer_sum), peer_count=float(s0.peer_count))
    ax.plot([0.4, 1.3], [1.45, 1.45], color="black", lw=1.0)
    ax.text(1.5, 1.45, f"Own: h(s$_i$, s$_j$) = {own:g}  (i scored above j)", va="center", fontsize=6.5)
    ax.plot([0.4, 1.3], [0.65, 0.65], color=OI["sky"], lw=1.0)
    ax.text(1.5, 0.65, f"Peer: mean h(s$_k$, s$_l$) over {int(float(s0.peer_count))} donor pairs = "
                       f"{int(float(s0.peer_sum))}/{int(float(s0.peer_count))}", va="center", fontsize=6.5)
    # (b), (c) Own and Peer per monitor, two cutoffs
    for c, x0, panel in ((13, 0.505, "b"), (25, 0.77, "c")):
        axp = fig.add_axes([x0, 0.30, 0.215, 0.53])
        mons = ["M4", "M6", "M7"]
        for m_i, m in enumerate(mons):
            ro, rp, rr = T[f"A-c{c}-OWN-{m}"], T[f"A-c{c}-PEER-{m}"], T[f"A-c{c}-R-{m}"]
            whisk(axp, ro, m_i - 0.17, OI["verm"], "D", label="Own" if m_i == 0 else None)
            whisk(axp, rp, m_i + 0.17, OI["blue"], "o", label="Peer" if m_i == 0 else None)
            note("fig_v3_replacement", panel, f"Own {m} c={c}", ro)
            note("fig_v3_replacement", panel, f"Peer {m} c={c}", rp)
            t = f"R {spts(rr['value'])} [{spts(rr['lo95'])}, {spts(rr['hi95'])}]"
            for f, v in (("v", rr["value"]), ("lo", rr["lo95"]), ("hi", rr["hi95"])):
                check_printed(rr, f, spts(v))
            axp.text(44.5, m_i + 0.47, t, ha="left", va="center", fontsize=6.5, color="#222222")
            note("fig_v3_replacement", panel, f"R {m} c={c}", rr, printed=t)
        axp.set_ylim(2.75, -0.45)
        axp.set_yticks(range(3))
        axp.set_yticklabels(mons if c == 13 else [""] * 3)
        axp.set_xlim(44, 90)
        axp.set_xticks([50, 60, 70, 80, 90])
        axp.grid(axis="x", color="#eeeeee", lw=0.4, zorder=0)
        axp.set_xlabel("AUROC (points)")
        n = T[f"A-c{c}-OWN-M4"]
        axp.set_title(f"({panel}) c = {c}\n{n_int(n['n_pairs'])} pairs / {n_int(n['n_scenes'])} scenes",
                      loc="left", fontsize=7)
        K = T[f"A-c{c}-K"]
        kt = f"K = R(M7) {MINUS} R(M4)\n    = {spts(K['value'])} [{spts(K['lo95'])}, {spts(K['hi95'])}]"
        for f, v in (("v", K["value"]), ("lo", K["lo95"]), ("hi", K["hi95"])):
            check_printed(K, f, spts(v))
        axp.text(0.0, -0.30, kt, transform=axp.transAxes, ha="left", va="top", fontsize=6.5)
        note("fig_v3_replacement", panel, f"K c={c}", K, printed=kt)
        if c == 13:
            axp.legend(loc="upper right", frameon=False, bbox_to_anchor=(1.02, 1.0))
        for rid in (f"A-c{c}-OWN-M4", f"A-c{c}-OWN-M7", f"A-c{c}-R-M6", f"A-c{c}-K"):
            assert T[rid]["n_pairs"] == n["n_pairs"] and T[rid]["n_scenes"] == n["n_scenes"]
    save(fig, out, "fig_v3_replacement", H)


# ------------------------------------------------------------------------------------------------ RQ3
def fig_visual(T, out):
    H = 2.6
    fig = plt.figure(figsize=(WIDTH, H))
    # four panels in one row; positions in inches: (left edge of the plot area, width)
    yb, hh = 0.60, 1.48
    PX = [(0.55, 1.05), (2.25, 1.03), (3.80, 0.98), (5.33, 1.25)]
    axa, axb, axc, axd = [fig.add_axes([x / WIDTH, yb / H, w / WIDTH, hh / H]) for x, w in PX]

    def title(ax, lines, left_in):
        ax.text(-left_in / (ax.get_position().width * WIDTH), 1.04, "\n".join(lines), transform=ax.transAxes,
                ha="left", va="bottom", fontsize=7, linespacing=1.15)
    # (a) natural input within a scene
    band(axa)
    CON = [("M6mM4", f"M6 {MINUS} M4"), ("M7mM6", f"M7 {MINUS} M6"), ("M7mM4", f"M7 {MINUS} M4")]
    for i, (qq, lab) in enumerate(CON):
        for c, dy in ((13, -0.17), (25, 0.17)):
            r = T[f"N-A-{c}-wi-{qq}"]
            whisk(axa, r, i + dy, *CC[c])
            note("fig_v3_visual", "a", f"{qq} c={c}", r)
    axa.set_ylim(2.6, -0.6)
    axa.set_yticks(range(3))
    axa.set_yticklabels([lab for _, lab in CON])
    axa.set_xlim(-12, 10)
    axa.set_xticks([-10, -5, 0, 5, 10])
    tick_signed(axa)
    axa.set_xlabel("difference (AUROC points)")
    w13, w25 = T["N-A-13-wi-M4"], T["N-A-25-wi-M4"]
    for qq, _ in CON:
        for c, w in ((13, w13), (25, w25)):
            assert T[f"N-A-{c}-wi-{qq}"]["n_pairs"] == w["n_pairs"]
            assert T[f"N-A-{c}-wi-{qq}"]["n_scenes"] == w["n_scenes"]
    title(axa, ["(a) natural input, within scene", f"c = 13: {n_int(w13['n_pairs'])} / {w13['n_scenes']}",
                f"c = 25: {n_int(w25['n_pairs'])} / {w25['n_scenes']}"], 0.50)
    # (b) B, four conditions of M7
    CB = [("ORIG", "Original"), ("MATCH", "Matched†"), ("REV", "Reversed†"), ("SHARED", "Shared†")]
    for i, (qq, lab) in enumerate(CB):
        for c, dy in ((13, -0.17), (25, 0.17)):
            r = T[f"B-c{c}-{qq}"]
            whisk(axb, r, i + dy, *CC[c])
            note("fig_v3_visual", "b", f"{qq} c={c}", r)
    axb.axvline(50, color="#555555", lw=0.5, zorder=1)
    axb.set_ylim(3.6, -0.6)
    axb.set_yticks(range(4))
    axb.set_yticklabels([lab for _, lab in CB])
    axb.set_xlim(35, 75)
    axb.set_xticks([40, 50, 60, 70])
    axb.set_xlabel("AUROC of M7 (points)")
    b25, b13 = T["B-c25-ORIG"], T["B-c13-ORIG"]
    for qq, _ in CB:
        for c, b in ((13, b13), (25, b25)):
            assert T[f"B-c{c}-{qq}"]["n_pairs"] == b["n_pairs"] and T[f"B-c{c}-{qq}"]["n_scenes"] == b["n_scenes"]
    title(axb, ["(b) analysis B, M7", f"c = 13: {n_int(b13['n_pairs'])} / {b13['n_scenes']}",
                f"c = 25: {n_int(b25['n_pairs'])} / {b25['n_scenes']}"], 0.60)
    # (c) mismatch check
    rows = [("A", 13), ("P", 13), ("A", 25), ("P", 25)]
    for i, (a, c) in enumerate(rows):
        for qq, col, mk, dy in (("MATCH", OI["green"], "o", -0.17), ("REV", OI["verm"], "D", 0.17)):
            r = T[f"B-c{c}-MIS-{a}-{qq}"]
            assert r["n_pairs"] == T[f"B-c{c}-ORIG"]["n_pairs"] and r["n_scenes"] == T[f"B-c{c}-ORIG"]["n_scenes"]
            whisk(axc, r, i + dy, col, mk, scale=1, ms=3.4 if mk == "o" else 3.0)
            note("fig_v3_visual", "c", f"mismatch {a} {qq} c={c}", r, scale=1)
    axc.set_ylim(3.6, -0.6)
    axc.set_yticks(range(4))
    axc.set_yticklabels([f"{'action' if a == 'A' else 'proprio.'}\nc = {c}" for a, c in rows], linespacing=1.0)
    axc.set_xlim(0, 0.72)
    axc.set_xticks([0, 0.2, 0.4, 0.6])
    axc.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    axc.set_xlabel("distance to donor (std.)")
    title(axc, ["(c) mismatch to the donor", "same pairs as (b)"], 0.50)
    # (d) D = Matched - Reversed: all B pairs and the low-mismatch half
    band(axd)
    l25, l13 = T["B-c25-LOWMIS-D"], T["B-c13-LOWMIS-D"]
    rows = [("D", 13, "all\nc = 13"), ("LOWMIS-D", 13, "low half\nc = 13"),
            ("D", 25, "all\nc = 25"), ("LOWMIS-D", 25, "low half\nc = 25")]
    for i, (qq, c, lab) in enumerate(rows):
        r = T[f"B-c{c}-{qq}"]
        whisk(axd, r, i, *CC[c])
        note("fig_v3_visual", "d", f"{qq} c={c}", r)
    axd.set_ylim(3.6, -0.6)
    axd.set_yticks(range(4))
    axd.set_yticklabels([lab for *_, lab in rows], linespacing=1.0)
    axd.set_xlim(-12, 40)
    axd.set_xticks([-10, 0, 10, 20, 30])
    tick_signed(axd)
    axd.set_xlabel(f"D = Matched {MINUS} Reversed (points)")
    # the rule fixed in advance: mechanism not judged at c = 25 when the low-mismatch interval contains 0
    assert l25["lo95"] <= 0 <= l25["hi95"]
    axd.axhline(1.5, color="#999999", lw=0.4, ls=":", zorder=0)
    axd.text(22.5, 3.0, "mechanism\nnot judged", ha="left", va="center", fontsize=6.5, style="italic",
             linespacing=1.0, zorder=5)
    title(axd, ["(d) D: all B pairs, low-mismatch half", f"low half, c = 13: {l13['n_pairs']} / {l13['n_scenes']}",
                f"low half, c = 25: {l25['n_pairs']} / {l25['n_scenes']}"], 0.50)
    # one legend line for the figure
    H_ = [matplotlib.lines.Line2D([], [], color=CC[13][0], marker=CC[13][1], ms=3.6, mec="white", mew=0.4, lw=1.3),
          matplotlib.lines.Line2D([], [], color=CC[25][0], marker=CC[25][1], ms=3.6, mec="white", mew=0.4, lw=1.3),
          matplotlib.lines.Line2D([], [], color=OI["green"], marker="o", ms=3.4, mec="white", mew=0.4, lw=1.3),
          matplotlib.lines.Line2D([], [], color=OI["verm"], marker="D", ms=3.0, mec="white", mew=0.4, lw=1.3),
          matplotlib.patches.Patch(color="#e8e8e8", lw=0)]
    fig.legend(H_, ["c = 13", "c = 25", "Matched (c)", "Reversed (c)", f"±3 points"], loc="lower left",
               bbox_to_anchor=(0.0, 0.0), ncol=5, frameon=False, fontsize=6.5, columnspacing=1.2)
    fig.text(0.995, 0.035, "x / y = pairs / scenes;  † built with true outcomes; not deployable", ha="right",
             va="center", fontsize=6.5)
    save(fig, out, "fig_v3_visual", H)


def main(argv):
    global MAC
    out = Path(argv[0])
    out.mkdir(parents=True, exist_ok=True)
    style()
    MAC = macro_text()
    T = Table()
    fig_safe(T, out)
    fig_replacement(T, out)
    fig_visual(T, out)
    # every drawn table number equals its row in a fresh read of main_table.csv
    T2 = read(MAIN).set_index("id")
    n = 0
    for e in VALS:
        if e.get("table_id") and "lo95" in e:
            r = T2.loc[e["table_id"]]
            for k, col in (("value", "value"), ("lo95", "lo95"), ("hi95", "hi95")):
                assert (e[k] is None and r[col] == "") or e[k] == float(r[col]), (e, col)
            n += 1
    vj = {"note": "machine-written by complementarity/scripts/v3_report_figs.py; every number drawn in the "
                  "compact report figures. table_id = row of audit/results/final_1223_v3/main_table.csv (drawn "
                  "x drawn_scale: 100 = AUROC points); source/selector = other tracked file. 'printed' = text "
                  "on the figure (equal to the report macros of docs/report/v3_numbers.tex).",
          "inputs": [MAIN, BYTASK, DECOMP, EXAMPLE, MACROS], "values": VALS}
    (out / "values.json").write_text(json.dumps(vj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote 3 figures (pdf, png) and values.json to {out}; {len(VALS)} drawn numbers, {n} table rows "
          f"re-checked")


if __name__ == "__main__":
    main(sys.argv[1:])
