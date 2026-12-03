"""Fig. 3: AUROC against the early window q (fraction of the task's longest episode), seen-task protocol.
Solid lines / hollow markers: same-task metric (same-task pairs, episodes still running at the cutoff) of ActProbe
and STAC-Single. Dashed lines / filled markers: paper metric (pooled over all pairs) of ActProbe and of the task
prior. At x = "first call": ActProbe scored at its first policy call, pooled (filled) and same-task (hollow).
Same-task points with fewer than MIN_PAIRS same-task at-risk pairs are not drawn (their pair count is still shown).

Inputs : results/audit_CV/metrics_summary.csv
Outputs: paper/figures/fig3_window_sweep.{pdf,png}, paper/figures/data/fig3_window_sweep_values.csv
Run    : source env.sh && python scripts/fig_window_sweep.py
Also prints the ten-cell means that Table B2 of paper/draft.md reports (for cross-checking only).
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

import fig_common as C

NAME = "fig3_window_sweep"
MIN_PAIRS = 100
X_FIRST = -0.06


def table_b2_check(d):
    """Means used in Table B2: same-task over the ten cells; paper metric / task prior over the five seen cells."""
    out = {}
    for w in C.WINDOWS:
        rl_full = [C.metric(d, b, p, "full", w, "atrisk", "within")[0] for b in C.BENCH for p in ["seen", "unseen"]]
        rl_stac = [C.metric(d, b, p, "stac_cumsum", w, "atrisk", "within")[0] for b in C.BENCH
                   for p in ["seen", "unseen"]]
        pm_full = [C.metric(d, b, "seen", "full", w, "all", "pooled")[0] for b in C.BENCH]
        pm_tp = [C.metric(d, b, "seen", "task_prior", w, "all", "pooled")[0] for b in C.BENCH]
        out[C.WIN_Q[w]] = dict(run_full_10cells=np.mean(rl_full), run_stac_10cells=np.mean(rl_stac),
                               paper_full_seen=np.mean(pm_full), paper_taskprior_seen=np.mean(pm_tp))
    t = pd.DataFrame(out).round(1)
    print("Table B2 recomputation (all cells included, also those below the pair threshold):")
    print(t.to_string())


def main():
    C.setup_style()
    d = C.load_metrics()
    rows = []
    for b in C.BENCH:
        for w in ["first_call"] + C.WINDOWS:
            q = X_FIRST if w == "first_call" else C.WIN_Q[w]
            pf, pfsd, _, _ = C.metric(d, b, "seen", "full", w, "all", "pooled")
            rf, rfsd, n_rf, _ = C.metric(d, b, "seen", "full", w, "atrisk", "within")
            rs, _, n_rs, _ = C.metric(d, b, "seen", "stac_cumsum", w, "atrisk", "within")
            pt, _, _, _ = C.metric(d, b, "seen", "task_prior", w, "all", "pooled")
            assert n_rf == n_rs, (b, w, n_rf, n_rs)
            rows.append(dict(benchmark=b, window=w, q=q, paper_full=pf, paper_full_sd=pfsd, run_full=rf,
                             run_full_sd=rfsd, run_stac=rs, paper_task_prior=pt, n_same_task_atrisk_pairs=int(n_rf),
                             run_drawn=bool(n_rf >= MIN_PAIRS)))
    v = pd.DataFrame(rows)
    show = v.copy()
    for c in ["paper_full", "paper_full_sd", "run_full", "run_full_sd", "run_stac", "paper_task_prior"]:
        show[c] = show[c].round(1)
    print(show.to_string(index=False))
    C.save_values(show, NAME)
    table_b2_check(d)
    dropped = v[~v.run_drawn]
    print("same-task points not drawn (< %d pairs):" % MIN_PAIRS,
          [(r.benchmark, r.window, r.n_same_task_atrisk_pairs) for r in dropped.itertuples()])

    fig, axes = plt.subplots(2, 3, figsize=(7.0, 4.9), sharey=True)
    axes = axes.ravel()
    ylo, yhi = 30, 100
    xt = [X_FIRST] + [C.WIN_Q[w] for w in C.WINDOWS]
    xl = ["1st\ncall"] + [f"{100 * C.WIN_Q[w]:.0f}" for w in C.WINDOWS]
    cf, cs, ct = C.DET_COLOR["full"], C.DET_COLOR["stac_cumsum"], C.DET_COLOR["task_prior"]
    for ax, b in zip(axes, C.BENCH):
        s = v[v.benchmark == b]
        sw = s[s.window != "first_call"]
        fc = s[s.window == "first_call"].iloc[0]
        ax.axhline(50, color=C.INK2, ls=(0, (1, 2)), lw=0.7, zorder=1)
        ax.axvspan(-0.10, -0.025, color="#F2F2F2", zorder=0, lw=0)
        # paper metric (pooled): dashed, filled markers
        ax.plot(sw.q, sw.paper_full, ls=(0, (4, 2)), color=cf, marker="o", ms=3.4, mfc=cf, mec=cf, zorder=3)
        ax.errorbar(sw.q, sw.paper_full, yerr=sw.paper_full_sd, fmt="none", ecolor=cf, elinewidth=0.7, capsize=1.3,
                    zorder=3)
        ax.plot(sw.q, sw.paper_task_prior, ls=(0, (4, 2)), color=ct, marker="s", ms=3.2, mfc=ct, mec=ct, zorder=3)
        # same-task (at risk): solid, hollow markers; only points with enough pairs
        ok = sw[sw.run_drawn]
        ax.plot(ok.q, ok.run_full, ls="-", color=cf, marker="o", ms=3.6, mfc="white", mec=cf, mew=0.9, zorder=4)
        ax.errorbar(ok.q, ok.run_full, yerr=ok.run_full_sd, fmt="none", ecolor=cf, elinewidth=0.7, capsize=1.3,
                    zorder=3)
        ax.plot(ok.q, ok.run_stac, ls="-", color=cs, marker="^", ms=3.8, mfc="white", mec=cs, mew=0.9, zorder=4)
        # first call: ActProbe pooled (filled) and same task (hollow)
        ax.errorbar(X_FIRST, fc.paper_full, yerr=fc.paper_full_sd, fmt="o", ms=3.6, mfc=cf, mec=cf, ecolor=cf,
                    elinewidth=0.7, capsize=1.3, zorder=4)
        ax.errorbar(X_FIRST, fc.run_full, yerr=fc.run_full_sd, fmt="o", ms=3.6, mfc="white", mec=cf, mew=0.9,
                    ecolor=cf, elinewidth=0.7, capsize=1.3, zorder=4)
        # same-task at-risk pair counts along the bottom
        for r in sw.itertuples():
            txt = f"{r.n_same_task_atrisk_pairs:,}"
            ax.text(r.q, ylo + 1.2, txt, ha="center", va="bottom", fontsize=4.9, rotation=90,
                    color=C.INK2 if r.run_drawn else "#B0B0B0", style="normal" if r.run_drawn else "italic")
        ax.text(X_FIRST, ylo + 1.2, f"{int(fc.n_same_task_atrisk_pairs):,}", ha="center", va="bottom", fontsize=4.9,
                rotation=90, color=C.INK2)
        ax.set_xticks(xt)
        ax.set_xticklabels(xl)
        ax.set_xlim(-0.10, 0.53)
        ax.set_yticks(range(50, 101, 10))
        ax.axhline(43, color="#D0D0D0", lw=0.5, zorder=1)
        ax.set_ylim(ylo, yhi)
        ax.grid(axis="x", visible=False)
        ax.set_title(C.BENCH_NAME[b], fontsize=7)
    for ax in axes[[0, 3]]:
        ax.set_ylabel("AUROC (× 100)")
    fig.text(0.40, 0.0, "Window q (% of the task's longest episode); \"1st call\" = score at the first policy call",
             ha="center", va="bottom", fontsize=6.8)
    # legend in the sixth slot
    lax = axes[5]
    lax.axis("off")
    hs = [Line2D([], [], color=cf, ls="-", marker="o", ms=3.6, mfc="white", mew=0.9,
                 label="ActProbe, same-task\n(still running)"),
          Line2D([], [], color=cs, ls="-", marker="^", ms=3.8, mfc="white", mew=0.9,
                 label="STAC-Single (no training),\nsame-task"),
          Line2D([], [], color=cf, ls=(0, (4, 2)), marker="o", ms=3.4, label="ActProbe, paper metric (pooled)"),
          Line2D([], [], color=ct, ls=(0, (4, 2)), marker="s", ms=3.2,
                 label="Task prior (per-task failure rate),\npaper metric"),
          Line2D([], [], color=C.INK2, ls=(0, (1, 2)), lw=0.7, label="Chance (50)")]
    lax.legend(handles=hs, loc="upper left", bbox_to_anchor=(-0.02, 1.06), frameon=False, fontsize=6.3,
               handlelength=2.6, labelspacing=0.55)
    short = {"pi05_robocasa": "π0.5 single-stage", "pi05_robocasa_multistage": "π0.5 multi-stage"}
    drop_txt = ",\n".join(f"{short.get(r.benchmark, C.BENCH_NAME[r.benchmark])} at q = {r.q:.2f} "
                          f"({r.n_same_task_atrisk_pairs} pairs)" for r in dropped.itertuples())
    lax.text(0.0, -0.02, "1st call: ActProbe pooled (filled) and same task (hollow).\nNumbers above the x axis: same-task failure–success\npairs still running at the cutoff.\n"
             "Same-task points with < 100 pairs are not drawn\n(grey counts): " + (drop_txt if drop_txt else "none")
             + ".\nError bars: ± sd over 3 seeds (probe only).",
             transform=lax.transAxes, fontsize=5.6, color=C.INK2, va="top", ha="left")
    fig.subplots_adjust(left=0.08, right=0.995, top=0.95, bottom=0.105, wspace=0.08, hspace=0.30)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
