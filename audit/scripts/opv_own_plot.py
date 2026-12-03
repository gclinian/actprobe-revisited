"""Experiment H3 figure: test frontier (successes lost vs failure time saved) on our own SmolVLA + LIBERO data, for
orientation only (no selection; test-envelope points, OPTIMISTIC), per setting:
  (3) gate + timer, (5) STAC-Single global tau, (6) gate + STAC-Single OR timer (multi-parameter families: Pareto-
  optimal test points; one-parameter families: all points in order of successes lost), the replicate start
  gate's single operating point (no parameter), and, when probes were loaded, gate + best probe OR timer (best probe
  by validation from sanity.json; Pareto points of the seed-mean test points per parameter tuple).
Reads results/opvalue_own/frontier.csv (scripts/opv_own.py). Style: scripts/fig_common.py (setup_style, colours).
Writes results/opvalue_own/fig/frontier_own.{png,pdf} and fig/frontier_own_values.csv.
Usage: python -B scripts/opv_own_plot.py [--out results/opvalue_own] [--xmax 40]
"""
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fig_common as FC  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402  (backend set by fig_common)

RUN = FC.RUN
TITLES = {"all40": "All 4 suites (40 tasks)", "libero_10": "LIBERO-10", "libero_spatial": "LIBERO-Spatial",
          "libero_goal": "LIBERO-Goal", "libero_object": "LIBERO-Object"}
RULES = [("gate+timer", "(3) Task gate + timer", FC.DET_COLOR["task_prior"], "s", "-"),
         ("stac_cumsum_global", "(5) STAC-Single, global threshold", FC.DET_COLOR["step_index"], "^", "--"),
         ("gate+stac_cumsum_global OR timer", "(6) Gate + STAC-Single OR timer", FC.DET_COLOR["stac_cumsum"], "o", "-")]
REP = ("rep_gate", "Replicate start gate (twin failed)", FC.DET_COLOR["full"], "D")


def load_points(out):
    pts = defaultdict(lambda: defaultdict(list))
    for r in csv.DictReader((out / "frontier.csv").open()):
        pts[(r["setting"], r["rule"])][(r["alpha"], r["c"], r["det_alpha"], r["timer_alpha"])].append(
            (100 * float(r["test_succ_lost"]), 100 * float(r["test_fail_saved"])))
    return {k: [(np.mean([p[0] for p in v]), np.mean([p[1] for p in v])) for v in d.values()] for k, d in pts.items()}


def pareto(P):
    out, best = [], -1.0
    for x, y in sorted(P, key=lambda p: (p[0], -p[1])):
        if y > best:
            out.append((x, y))
            best = y
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/opvalue_own")
    ap.add_argument("--xmax", type=float, default=40)
    a = ap.parse_args()
    out = RUN / a.out if not Path(a.out).is_absolute() else Path(a.out)
    fd = out / "fig"
    fd.mkdir(parents=True, exist_ok=True)
    pts = load_points(out)
    settings = [s for s in TITLES if any(k[0] == s for k in pts)]
    import json
    best = {k: v[0] for k, v in json.loads((out / "sanity.json").read_text()).get("best_probe", {}).items() if v[0]}
    names = {"full": "ActProbe", "feat_only": "ActProbe action-only", "lang_only": "ActProbe embedding-only",
             "safe_mlp": "SAFE-MLP", "safe_lstm": "SAFE-LSTM"}
    FC.setup_style()
    fig, axs = plt.subplots(2, 3, figsize=(7.0, 4.6), squeeze=False)
    vals = []
    for k, s in enumerate(settings):
        ax = axs[k // 3][k % 3]
        for v in (5, 10):
            ax.axvline(v, color="#B5B5B0", lw=0.6, ls=":", zorder=0)
        extra = []
        if s in best:
            extra = [(f"gate+{best[s]}_global OR timer", "", FC.DET_COLOR["lang_only"], "D", "-.")]
        for rule, lab, col, mk, ls in RULES + extra:
            P = pts.get((s, rule))
            if not P:
                continue
            P = pareto(P) if (rule.startswith("gate+") or " OR " in rule) else sorted(P)
            P = [p for p in P if p[0] <= a.xmax + 1e-9]
            ax.plot([p[0] for p in P], [p[1] for p in P], color=col, ls=ls, marker=mk, ms=2.6, markeredgewidth=0, zorder=3)
            vals += [dict(setting=s, rule=rule, succ_lost_pct=x, fail_time_saved_pct=y) for x, y in P]
        P = pts.get((s, REP[0]))
        if P:
            ax.plot([P[0][0]], [P[0][1]], marker=REP[3], ms=5.5, color=REP[2], ls="none", zorder=5,
                    markeredgecolor="white", markeredgewidth=0.5)
            vals.append(dict(setting=s, rule=REP[0], succ_lost_pct=P[0][0], fail_time_saved_pct=P[0][1]))
        ax.set_xlim(-1, a.xmax)
        ax.set_ylim(-3, 103)
        ax.set_title(TITLES[s])
        if k % 3 == 0:
            ax.set_ylabel("Failure time saved (%)")
        if k >= 2:
            ax.set_xlabel("Successes lost (%)")
    for k in range(len(settings), 6):
        axs[k // 3][k % 3].axis("off")
    hs = [plt.Line2D([], [], color=c, ls=ls, marker=m, ms=3.5, markeredgewidth=0, label=l) for _, l, c, m, ls in RULES]
    if best:
        bl = sorted(set(best.values()))
        cnt = {b: [t for t, v in best.items() if v == b] for b in bl}
        main_b = max(cnt, key=lambda b: len(cnt[b]))
        exc = [f"{TITLES[t]}: {names.get(b, b)}" for b in bl if b != main_b for t in cnt[b]]
        lab = (f"Gate + best probe OR timer\n(best by val: {names.get(main_b, main_b)}" +
               ("".join(f";\n{e}" for e in exc)) + ";\nsuites use the all40-trained probe)")
        hs.append(plt.Line2D([], [], color=FC.DET_COLOR["lang_only"], ls="-.", marker="D", ms=3.5, markeredgewidth=0, label=lab))
    hs.append(plt.Line2D([], [], color=REP[2], marker=REP[3], ms=5, ls="none", label=REP[1]))
    axs[-1][-1].legend(handles=hs, frameon=False, loc="center", fontsize=6.5,
                       title="Test frontier, orientation only\n(no selection; dotted: 5 / 10 % budgets)", title_fontsize=6.5)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(fd / f"frontier_own.{ext}", dpi=300, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    with (fd / "frontier_own_values.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(vals[0]))
        w.writeheader()
        w.writerows(vals)
    print(f"wrote {fd / 'frontier_own'}.png / .pdf and frontier_own_values.csv")


if __name__ == "__main__":
    main()
