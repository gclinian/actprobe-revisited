"""Summary figure of the complementarity study (W8b), drawn from the tracked result tables only.

  python complementarity/scripts/summary_figures.py --res complementarity/results --out <dir>

  <out>/fig_deltas.{pdf,png}     forest plot in AUROC points (x 100): fusion minus STAC-Single, continued vision
                                 (M7 - M6), visual swap on M7; 95 % [init] intervals (bootstrap over scenes within
                                 task); shaded band = +/- delta = 3 points; primary comparisons emphasised
  <out>/fig_deltas_values.csv    every plotted number (0-1 scale and points) with its source file and data row

Needs only pandas and matplotlib (no data disk, no GPU). Sizes are for a single column of 8.5 cm; fonts >= 7 pt.
Colours: Okabe-Ito (colour-blind safe); the emphasis of the primary rows is also carried by marker shape, size and
bold labels, so it does not rely on colour.

Sources (all under --res):
  02_rq2/fusion_diff.csv          calib == "val", minus == "STAC-Single"
  03_rq3_vision/delta_vision_main.csv     contrast == "M7 - M6"
  03_rq3_vision/contrasts_negctl_M6M7.csv contrast == "M7 - M6" (shuffled training labels)
  03_rq3_vision/swap_main_lstm_M7.csv     visual swap, columns delta_*
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OI = dict(blue="#0072B2", vermillion="#D55E00", grey="#7F7F7F", black="#000000")
DELTA_PTS = 3.0          # pre-registered practical threshold delta = 0.03 AUROC = 3 points
CM = 1 / 2.54


def pick(df: pd.DataFrame, path: str, **eq) -> tuple[pd.Series, int, str]:
    """The single row of df matching all column == value conditions, its 1-based data-row number (header not
    counted) and the filter as text."""
    m = pd.Series(True, index=df.index)
    for k, v in eq.items():
        m &= df[k] == v
    sub = df[m]
    assert len(sub) == 1, f"{path}: {eq} matches {len(sub)} rows"
    filt = "; ".join(f"{k}={v}" for k, v in eq.items())
    return sub.iloc[0], int(sub.index[0]) + 1, filt


def collect(res: Path) -> pd.DataFrame:
    rows = []

    def add(group, label, kind, path, df, prefix="", **eq):
        r, rowno, filt = pick(df, path, **eq)
        rows.append(dict(group=group, label=label, kind=kind,
                         point=float(r[prefix + "point"]), init_lo=float(r[prefix + "init_lo"]),
                         init_hi=float(r[prefix + "init_hi"]), source_file=path, source_row=rowno,
                         source_filter=filt))

    f = "02_rq2/fusion_diff.csv"
    fd = pd.read_csv(res / f)
    g = "Fusion minus STAC-Single"
    add(g, "+ SAFE-LSTM, first quarter", "primary", f, fd, c=13, calib="val",
        fusion="STAC-Single + SAFE-LSTM", minus="STAC-Single")
    add(g, "+ SAFE-LSTM, mid-episode", "secondary", f, fd, c=25, calib="val",
        fusion="STAC-Single + SAFE-LSTM", minus="STAC-Single")
    add(g, "+ ActProbe, first quarter", "secondary", f, fd, c=13, calib="val",
        fusion="STAC-Single + ActProbe", minus="STAC-Single")

    f = "03_rq3_vision/delta_vision_main.csv"
    dv = pd.read_csv(res / f)
    g = "Continued vision, M7 minus M6"
    add(g, "LSTM, first quarter", "primary", f, dv, contrast="M7 - M6", probe="lstm", c=13)
    add(g, "LSTM, mid-episode", "secondary", f, dv, contrast="M7 - M6", probe="lstm", c=25)
    add(g, "Logistic regr., first quarter", "secondary", f, dv, contrast="M7 - M6", probe="lr", c=13)
    f = "03_rq3_vision/contrasts_negctl_M6M7.csv"
    add(g, "Shuffled labels, first quarter", "control", f, pd.read_csv(res / f),
        contrast="M7 - M6", probe="lstm", c=13)

    f = "03_rq3_vision/swap_main_lstm_M7.csv"
    sw = pd.read_csv(res / f)
    g = "Visual swap on M7"
    add(g, "Swap, first quarter", "swap", f, sw, prefix="delta_", c=13)
    add(g, "Swap, mid-episode", "swap", f, sw, prefix="delta_", c=25)

    df = pd.DataFrame(rows)
    for k in ("point", "init_lo", "init_hi"):
        df[k + "_pts"] = 100 * df[k]
    return df


def fmt(x: float, nd: int = 1) -> str:
    s = f"{x:+.{nd}f}"
    return ("0" if nd == 0 else "0.0") if float(s) == 0 else s.replace("-", "\u2212")


def draw(df: pd.DataFrame, out: Path):
    plt.rcParams.update({"font.size": 7, "axes.labelsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7,
                         "pdf.fonttype": 42, "ps.fonttype": 42,
                         "font.family": ["Liberation Sans", "Nimbus Sans", "DejaVu Sans"],
                         "axes.linewidth": 0.6, "xtick.major.width": 0.6, "xtick.major.size": 2.5})
    # layout: one y slot per row, a header slot before every group
    ys, heads = [], []
    y = 0.0
    for g, sub in df.groupby("group", sort=False):
        heads.append((y, g))
        y += 1.0
        for _ in range(len(sub)):
            ys.append(y)
            y += 1.0
        y += 0.3
    n_slots = y - 0.3
    W, H = 8.5 * CM, 7.0 * CM
    left, right, bottom, top = 0.43, 0.975, 0.115, 0.99
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([left, bottom, right - left, top - bottom])
    ax.set_ylim(n_slots - 0.45, -0.55)
    xlo, xhi = -17.5, 8.5
    ax.set_xlim(xlo, xhi)
    ax.axvspan(-DELTA_PTS, DELTA_PTS, color=OI["grey"], alpha=0.2, lw=0, zorder=0)
    ax.axvline(0, color=OI["black"], lw=0.7, zorder=1)
    style = {"primary": dict(fmt="D", color=OI["blue"], ms=4.4, mfc=OI["blue"], elinewidth=1.7, capsize=0),
             "secondary": dict(fmt="o", color=OI["black"], ms=3.3, mfc=OI["black"], elinewidth=0.9, capsize=0),
             "control": dict(fmt="o", color=OI["grey"], ms=3.3, mfc="white", elinewidth=0.9, capsize=0),
             "swap": dict(fmt="s", color=OI["vermillion"], ms=3.1, mfc=OI["vermillion"], elinewidth=0.9,
                          capsize=0)}
    tr = ax.get_yaxis_transform()        # x in axes fraction, y in data
    for yy, r in zip(ys, df.itertuples()):
        st = dict(style[r.kind])
        ax.errorbar([r.point_pts], [yy], xerr=[[r.point_pts - r.init_lo_pts], [r.init_hi_pts - r.point_pts]],
                    mec=st["color"], zorder=3, **st)
        bold = r.kind == "primary"
        ax.text(-0.025, yy, r.label + (" \u2605" if bold else ""), transform=tr, ha="right", va="center",
                fontsize=7, fontweight="bold" if bold else "normal")
    x_head = -left / (right - left) + 0.01 / (right - left)     # figure x = 0.01, in axes fraction
    for yy, g in heads:
        ax.text(x_head, yy, g, transform=tr, ha="left", va="center", fontsize=7, fontweight="bold",
                color="#333333")
    ax.text(0, heads[0][0], "\u00b1\u03b4", ha="center", va="center", fontsize=7, color="#333333",
            bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none"), zorder=2)
    ax.set_yticks([])
    for s_ in ("left", "right", "top"):
        ax.spines[s_].set_visible(False)
    ticks = [-15, -10, -5, 0, 5]
    ax.set_xticks(ticks)
    ax.set_xticklabels([fmt(v, 0) for v in ticks])
    ax.set_xlabel("Difference in same-scene AUROC (points)", labelpad=1.5)
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "fig_deltas.pdf")
    fig.savefig(out / "fig_deltas.png", dpi=300)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--res", default=str(Path(__file__).resolve().parents[1] / "results"))
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    df = collect(Path(a.res))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cols = ["group", "label", "kind", "point", "init_lo", "init_hi", "point_pts", "init_lo_pts", "init_hi_pts",
            "source_file", "source_row", "source_filter"]
    df[cols].assign(interval="95% bootstrap over scenes within task ([init])",
                    source_row_note="1-based data row, header not counted").to_csv(out / "fig_deltas_values.csv",
                                                                                   index=False)
    draw(df, out)
    print(df[["group", "label", "point_pts", "init_lo_pts", "init_hi_pts"]].round(2).to_string())


if __name__ == "__main__":
    main()
