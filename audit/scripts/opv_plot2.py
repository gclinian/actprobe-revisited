"""Experiment H v2 figures (follow-up H5).

fig/frontier_all.{png,pdf} (+ per-setting frontier_<setting>.png): test frontier, at most seven rule families:
  timer, task gate, gate + timer, STAC-Single (global tau), ActProbe (global tau), the best H1 combination
  (highest mean AUC20 over settings among the H1 global combinations; read from frontier.csv) and
  gate + ActProbe OR timer (or, if that is the best one, gate + action-only OR timer).
  Probe families: seed-mean test point per parameter tuple. Families with a grid of more than one parameter (gate,
  OR): Pareto-optimal points only. One-parameter families: all points joined in order of successes lost.
fig/decomposition_10pct.{png,pdf}: grouped bars of decomposition.csv rows (1)-(7) per setting (test failure time
  saved at the val-selected 10 % point; whiskers = sd over probe seeds; realised loss printed under each bar).
Usage: python -B scripts/opv_plot2.py --out results/opvalue [--xmax 60]
"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from opv_analysis import envelope_area  # noqa: E402
from opv_plot import TITLES  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
SHORT = {"pi0_libero": "π0\nLIBERO", "openvla_libero": "OpenVLA\nLIBERO", "groot_robocasa": "GR00T\nRoboCasa",
         "pi05_robocasa": "π0.5\nRoboCasa", "pi05_robocasa_multistage": "π0.5 RoboCasa\nmulti-stage"}
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6"]
MARKERS = ["o", "s", "^", "D", "v", "P", "X"]
DASHES = ["-", "--", "-", "-.", ":", "--", "-"]
LABELS = {"timer": "Timer (per-task length)", "task_gate": "Task gate (train failure rate)",
          "gate+timer": "Task gate + timer (no detector)", "stac_cumsum_global": "STAC-Single, global tau",
          "full_global": "ActProbe, global tau (as published)",
          "gate+full_global OR timer": "Gate + ActProbe OR timer",
          "gate+feat_only_global OR timer": "Gate + ActProbe action-only OR timer",
          "gate+stac_cumsum_tasknorm_global OR timer": "Gate + STAC task-norm OR timer",
          "stac_cumsum_tasknorm_global OR timer": "STAC task-norm OR timer",
          "gate+stac_cumsum_tasknorm_global": "Gate + STAC task-norm",
          "gate+feat_only_global": "Gate + ActProbe action-only", "gate+full_global": "Gate + ActProbe",
          "feat_only_global OR timer": "ActProbe action-only OR timer", "full_global OR timer": "ActProbe OR timer",
          "stac_cumsum_global OR timer": "STAC-Single OR timer", "gate+stac_cumsum_global": "Gate + STAC-Single",
          "gate+stac_cumsum_global OR timer": "Gate + STAC-Single OR timer"}


def load_points(out):
    pts = defaultdict(lambda: defaultdict(list))
    for r in csv.DictReader((out / "frontier.csv").open()):
        pts[(r["setting"], r["rule"])][(r["alpha"], r["c"], r["det_alpha"], r["timer_alpha"])].append(
            (float(r["test_succ_lost"]) * 100, float(r["test_fail_saved"]) * 100))
    return {k: [(np.mean([p[0] for p in v]), np.mean([p[1] for p in v])) for v in d.values()] for k, d in pts.items()}


def pareto(P):
    out, best = [], -1
    for x, y in sorted(P, key=lambda p: (p[0], -p[1])):
        if y > best:
            out.append((x, y))
            best = y
    return out


def is_multi(rule):
    return rule.startswith("gate+") or " OR " in rule


def draw(ax, pts, s, rules, xmax):
    for v in (5, 10):
        ax.axvline(v, color="#b5b5b0", lw=0.6, ls=":", zorder=0)
    ax.plot([0], [100], marker="*", ms=9, color="#3d3d3a", ls="none", zorder=5)
    ax.plot([0], [0], marker="x", ms=6, color="#3d3d3a", ls="none", zorder=5)
    for i, rule in enumerate(rules):
        P = pts.get((s, rule))
        if not P:
            continue
        P = pareto(P) if is_multi(rule) else sorted(P)
        P = [p for p in P if p[0] <= xmax + 1e-9]
        ax.plot([p[0] for p in P], [p[1] for p in P], color=COLORS[i], ls=DASHES[i], lw=1.3, marker=MARKERS[i],
                ms=3.0, markeredgewidth=0, zorder=3)
    ax.set_xlim(-1.5, xmax)
    ax.set_ylim(-3, 103)
    ax.set_title(TITLES.get(s, s), fontsize=8)
    ax.tick_params(labelsize=7)
    ax.grid(True, color="#e8e8e4", lw=0.5)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)


def handles(rules):
    hs = [plt.Line2D([], [], color=COLORS[i], ls=DASHES[i], lw=1.3, marker=MARKERS[i], ms=4, markeredgewidth=0,
                     label=LABELS.get(r, r)) for i, r in enumerate(rules)]
    hs += [plt.Line2D([], [], color="#3d3d3a", marker="*", ms=8, ls="none", label="Oracle start (0 / 100)"),
           plt.Line2D([], [], color="#3d3d3a", marker="x", ms=6, ls="none", label="Never abort (0 / 0)")]
    return hs


def best_h1(pts, settings):
    h1 = sorted({r for (_, r) in pts if r != "gate+timer" and (r.startswith("gate+") or " OR " in r)
                 and "_global" in r})
    score = {r: np.mean([envelope_area([(x / 100, y / 100) for x, y in pts[(s, r)]]) for s in settings])
             for r in h1 if all((s, r) in pts for s in settings)}
    return max(score, key=score.get), score


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/opvalue")
    ap.add_argument("--xmax", type=float, default=60)
    a = ap.parse_args()
    out = RUN / a.out if not Path(a.out).is_absolute() else Path(a.out)
    fd = out / "fig"
    fd.mkdir(parents=True, exist_ok=True)
    pts = load_points(out)
    settings = list(dict.fromkeys(s for s, _ in pts))
    best, score = best_h1(pts, settings)
    seventh = "gate+full_global OR timer" if best != "gate+full_global OR timer" else "gate+feat_only_global OR timer"
    rules = ["timer", "task_gate", "gate+timer", "stac_cumsum_global", "full_global", best, seventh]
    print("best H1 combination by mean AUC20:", best, {k: round(100 * v, 1) for k, v in sorted(score.items(), key=lambda kv: -kv[1])})
    plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans"})
    for s in settings:
        fig, ax = plt.subplots(figsize=(7, 3.6))
        draw(ax, pts, s, rules, a.xmax)
        ax.set_xlabel("Successful attempts lost (%)")
        ax.set_ylabel("Robot time in failed attempts saved (%)")
        ax.legend(handles=handles(rules), fontsize=7, frameon=False, loc="center left", bbox_to_anchor=(1.01, 0.5))
        fig.tight_layout()
        fig.savefig(fd / f"frontier_{s}.png", dpi=300, bbox_inches="tight")
        plt.close(fig)
    ncol, n = 3, len(settings)
    nrow = int(np.ceil((n + 1) / ncol))
    fig, axs = plt.subplots(nrow, ncol, figsize=(7, 2.3 * nrow), squeeze=False)
    for k, s in enumerate(settings):
        ax = axs[k // ncol][k % ncol]
        draw(ax, pts, s, rules, a.xmax)
        if k % ncol == 0:
            ax.set_ylabel("Failure time saved (%)")
        if k + ncol >= n:
            ax.set_xlabel("Successes lost (%)")
    for k in range(n, nrow * ncol):
        axs[k // ncol][k % ncol].axis("off")
    axs[-1][-1].legend(handles=handles(rules), fontsize=6.2, frameon=False, loc="center")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(fd / f"frontier_all.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # decomposition bars
    dec = list(csv.DictReader((out / "decomposition.csv").open()))
    rows = list(dict.fromkeys(d["row"] for d in dec))
    dsets = list(dict.fromkeys(d["setting"] for d in dec))
    D = {(d["row"], d["setting"]): d for d in dec}
    fig, ax = plt.subplots(figsize=(7, 4.0))
    w = 0.8 / len(rows)
    for i, rw in enumerate(rows):
        xs = np.arange(len(dsets)) + (i - (len(rows) - 1) / 2) * w
        ys = [100 * float(D[(rw, s)]["saved_mean"]) for s in dsets]
        es = [100 * float(D[(rw, s)]["saved_sd"]) for s in dsets]
        ax.bar(xs, ys, width=w * 0.9, color=COLORS[i], label=rw, edgecolor="white", linewidth=0.5,
               yerr=[e if e > 0 else np.nan for e in es], error_kw=dict(lw=0.7, capsize=1.5, ecolor="#3d3d3a"))
        for x, s in zip(xs, dsets):
            ax.text(x, -2.0, f"{100*float(D[(rw, s)]['lost_mean']):.0f}", ha="center", va="top", fontsize=4.6,
                    color="#5f5e5a", rotation=90)
    ax.set_xticks(np.arange(len(dsets)))
    ax.set_xticklabels([SHORT.get(s, s) for s in dsets], fontsize=7)
    ax.tick_params(axis="x", pad=14)
    ax.set_ylabel("Failure time saved at the 10 % budget (%)")
    ax.set_ylim(0, max(100 * float(d["saved_mean"]) + 100 * float(d["saved_sd"]) for d in dec) + 8)
    ax.axhline(0, color="#3d3d3a", lw=0.6)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(True, axis="y", color="#e8e8e4", lw=0.5)
    ax.set_axisbelow(True)
    ax.legend(fontsize=6.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)
    ax.text(1.0, 1.02, "numbers under bars: realised test successes lost (%)", transform=ax.transAxes, ha="right",
            va="bottom", fontsize=6, color="#5f5e5a")
    ax.set_clip_on(False)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(fd / f"decomposition_10pct.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote figures to {fd}")


if __name__ == "__main__":
    main()
