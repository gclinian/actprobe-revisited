"""Experiment H figures: test frontier (successes lost % vs failure time saved %) per setting.

Reads <out>/frontier.csv written by opv_analysis.py. Probe rules: mean over seeds of the test point of each
parameter value. One-parameter rules (alpha or gate cut c): all points, joined in order of successes lost.
Two-parameter rules (gate + X): the Pareto-optimal points of the (c, alpha) grid. Points with successes lost above
--xmax are outside the plotted range (stated in the caption).

Usage: python -B scripts/opv_plot.py --out results/opvalue [--rules timer task_gate ...] [--xmax 60]
"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
DEFAULT_RULES = ["timer", "task_gate", "stac_cumsum_pertask", "full_global", "full_pertask", "gate+stac_cumsum_pertask"]
LABELS = {"timer": "Timer (per-task length)", "task_gate": "Task gate (train failure rate)",
          "stac_cumsum_pertask": "STAC-Single, per-task tau", "full_global": "ActProbe, global tau",
          "full_pertask": "ActProbe, per-task tau", "gate+stac_cumsum_pertask": "Task gate + STAC-Single per-task",
          "feat_only_global": "ActProbe action-only, global", "feat_only_pertask": "ActProbe action-only, per-task",
          "stac_cumsum_global": "STAC-Single, global tau"}
TITLES = {"pi0_libero": "π0 + LIBERO", "openvla_libero": "OpenVLA + LIBERO", "groot_robocasa": "GR00T + RoboCasa",
          "pi05_robocasa": "π0.5 + RoboCasa", "pi05_robocasa_multistage": "π0.5 + RoboCasa multi-stage"}
# categorical slots 1-6 of the dataviz reference palette (fixed order), plus distinct markers / dashes so that
# identity never relies on colour alone
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]
MARKERS = ["o", "s", "^", "D", "v", "P"]
DASHES = ["-", "--", "-", "-.", ":", "--"]


def load(out):
    rows = list(csv.DictReader((out / "frontier.csv").open()))
    pts = defaultdict(lambda: defaultdict(list))
    for r in rows:
        pts[(r["setting"], r["rule"])][(r["alpha"], r["c"])].append(
            (float(r["test_succ_lost"]) * 100, float(r["test_fail_saved"]) * 100))
    return {k: [(np.mean([p[0] for p in v]), np.mean([p[1] for p in v])) for v in d.values()] for k, d in pts.items()}


def pareto(P):
    P = sorted(P, key=lambda p: (p[0], -p[1]))
    out, best = [], -1
    for x, y in P:
        if y > best:
            out.append((x, y))
            best = y
    return out


def draw(ax, pts, s, rules, xmax):
    for v in (5, 10):
        ax.axvline(v, color="#b5b5b0", lw=0.6, ls=":", zorder=0)
    ax.plot([0], [100], marker="*", ms=9, color="#3d3d3a", ls="none", zorder=5)
    ax.plot([0], [0], marker="x", ms=6, color="#3d3d3a", ls="none", zorder=5)
    for i, rule in enumerate(rules):
        P = pts.get((s, rule))
        if not P:
            continue
        P = pareto(P) if rule.startswith("gate+") else sorted(P)
        P = [p for p in P if p[0] <= xmax + 1e-9]
        ax.plot([p[0] for p in P], [p[1] for p in P], color=COLORS[i % 6], ls=DASHES[i % 6], lw=1.4,
                marker=MARKERS[i % 6], ms=3.2, markeredgewidth=0, zorder=3)
    ax.set_xlim(-1.5, xmax)
    ax.set_ylim(-3, 103)
    ax.set_title(TITLES.get(s, s), fontsize=8)
    ax.tick_params(labelsize=7)
    ax.grid(True, color="#e8e8e4", lw=0.5)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)


def handles(rules):
    hs = [plt.Line2D([], [], color=COLORS[i % 6], ls=DASHES[i % 6], lw=1.4, marker=MARKERS[i % 6], ms=4,
                     markeredgewidth=0, label=LABELS.get(r, r)) for i, r in enumerate(rules)]
    hs += [plt.Line2D([], [], color="#3d3d3a", marker="*", ms=8, ls="none", label="Oracle start (0 / 100)"),
           plt.Line2D([], [], color="#3d3d3a", marker="x", ms=6, ls="none", label="Never abort (0 / 0)")]
    return hs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/opvalue")
    ap.add_argument("--rules", nargs="+", default=DEFAULT_RULES)
    ap.add_argument("--xmax", type=float, default=60)
    a = ap.parse_args()
    out = RUN / a.out if not Path(a.out).is_absolute() else Path(a.out)
    fig_dir = out / "fig"
    fig_dir.mkdir(parents=True, exist_ok=True)
    pts = load(out)
    settings = list(dict.fromkeys(s for s, _ in pts))
    plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "font.family": "DejaVu Sans"})
    for s in settings:
        fig, ax = plt.subplots(figsize=(7, 3.6))
        draw(ax, pts, s, a.rules, a.xmax)
        ax.set_xlabel("Successful attempts lost (%)")
        ax.set_ylabel("Robot time in failed attempts saved (%)")
        ax.legend(handles=handles(a.rules), fontsize=7, frameon=False, loc="center left", bbox_to_anchor=(1.01, 0.5))
        fig.tight_layout()
        fig.savefig(fig_dir / f"frontier_{s}.png", dpi=300, bbox_inches="tight")
        plt.close(fig)
    n = len(settings)
    ncol = 3
    nrow = int(np.ceil((n + 1) / ncol))
    fig, axs = plt.subplots(nrow, ncol, figsize=(7, 2.3 * nrow), squeeze=False)
    for k, s in enumerate(settings):
        ax = axs[k // ncol][k % ncol]
        draw(ax, pts, s, a.rules, a.xmax)
        if k % ncol == 0:
            ax.set_ylabel("Failure time saved (%)")
        if k // ncol == nrow - 1 or k + ncol >= n:
            ax.set_xlabel("Successes lost (%)")
    for k in range(n, nrow * ncol):
        axs[k // ncol][k % ncol].axis("off")
    lax = axs[(nrow * ncol - 1) // ncol][(nrow * ncol - 1) % ncol]
    lax.legend(handles=handles(a.rules), fontsize=6.5, frameon=False, loc="center")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(fig_dir / f"frontier_all.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {len(settings)} + 1 figures to {fig_dir}")


if __name__ == "__main__":
    main()
