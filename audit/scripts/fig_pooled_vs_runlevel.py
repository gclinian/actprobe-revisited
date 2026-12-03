"""Fig. 2: paper metric (pooled, q = 0.25, all episodes) vs same-task metric (same-task pairs, episodes still running
at q = 0.25) per detector, for 5 settings x {seen, unseen} (dumbbell plot of Tables A and B in paper/draft.md).

Inputs : results/audit_CV/metrics_summary.csv
Outputs: paper/figures/fig2_pooled_vs_runlevel.{pdf,png}, paper/figures/data/fig2_pooled_vs_runlevel_values.csv
Run    : source env.sh && python scripts/fig_pooled_vs_runlevel.py
Probes : seed mean, error bar = +- sd over 3 seeds (sd column of metrics_summary.csv). Others: deterministic value.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

import fig_common as C

NAME = "fig2_pooled_vs_runlevel"
DETS = ["full", "feat_only", "stac_cumsum", "task_prior"]
SHORT = {"full": "ActProbe", "feat_only": "ActProbe,\naction only", "stac_cumsum": "STAC-\nSingle",
         "task_prior": "Task\nprior"}
DX = 0.17


def main():
    C.setup_style()
    d = C.load_metrics()
    rows = []
    for prot in ["seen", "unseen"]:
        for b in C.BENCH:
            for det in DETS:
                if det == "task_prior" and prot == "unseen":
                    continue  # the training split holds no episode of a held-out task
                p, psd, pn, _ = C.metric(d, b, prot, det, "q025", "all", "pooled")
                r, rsd, rn, _ = C.metric(d, b, prot, det, "q025", "atrisk", "within")
                rows.append(dict(protocol=prot, benchmark=b, detector=det, paper=p, paper_sd=psd, n_pairs_paper=pn,
                                 run=r, run_sd=rsd, n_pairs_run=rn))
    v = pd.DataFrame(rows)
    show = v.copy()
    for c in ["paper", "paper_sd", "run", "run_sd"]:
        show[c] = show[c].round(1)
    print(show.to_string(index=False))
    C.save_values(show, NAME)
    lo, hi = np.nanmin(v[["paper", "run"]].values), np.nanmax(v[["paper", "run"]].values)
    print(f"range of plotted points: {lo:.1f} - {hi:.1f} (axis 45-90)")

    fig, axes = plt.subplots(2, 5, figsize=(7.0, 4.1), sharey=True)
    for i, prot in enumerate(["seen", "unseen"]):
        for j, b in enumerate(C.BENCH):
            ax = axes[i, j]
            ax.axhline(50, color=C.INK2, ls=(0, (3, 2)), lw=0.7, zorder=1)
            sub = v[(v.protocol == prot) & (v.benchmark == b)]
            for k, det in enumerate(DETS):
                r = sub[sub.detector == det]
                if r.empty:
                    continue
                r = r.iloc[0]
                col = C.DET_COLOR[det]
                # paper metric left of the slot, same-task right of it, so coinciding values stay visible
                ax.plot([k - DX, k + DX], [r.paper, r.run], color=col, lw=1.3, zorder=2, solid_capstyle="round")
                ekw = dict(elinewidth=0.8, capsize=1.6, capthick=0.8, ecolor=col, zorder=3)
                # paper metric: filled marker; same-task: hollow marker
                ax.errorbar(k - DX, r.paper, yerr=None if np.isnan(r.paper_sd) else r.paper_sd, fmt=C.DET_MARKER[det],
                            ms=4.3, mfc=col, mec=col, mew=0.9, **ekw)
                ax.errorbar(k + DX, r.run, yerr=None if np.isnan(r.run_sd) else r.run_sd, fmt=C.DET_MARKER[det],
                            ms=4.3, mfc="white", mec=col, mew=0.9, **ekw)
            ax.set_xlim(-0.6, len(DETS) - 0.4)
            ax.set_xticks(range(len(DETS)))
            ax.set_xticklabels([])
            ax.tick_params(axis="x", length=0)
            ax.grid(axis="x", visible=False)
            ax.set_ylim(45, 90)
            ax.set_yticks(range(50, 91, 10))
            if i == 0:
                ax.set_title(C.BENCH_NAME[b].replace(" (", "\n("), fontsize=6.6)
            if j == 0:
                ax.set_ylabel(f"{prot.capitalize()} tasks\nAUROC (× 100)")
    # Unseen panels have no task prior: mark the empty slot.
    for j in range(5):
        axes[1, j].text(3, 47, "n/a", ha="center", va="bottom", fontsize=5.8, color=C.INK2)

    det_handles = [Line2D([], [], color=C.DET_COLOR[k], marker=C.DET_MARKER[k], ms=4.3, lw=1.4,
                          label=C.DET_NAME[k].replace("Task prior (per-task failure rate)", "Task prior (seen only)")) for k in DETS]
    met_handles = [Line2D([], [], color=C.INK2, marker="o", ms=4.3, lw=0, mfc=C.INK2,
                          label="Paper metric (pooled, q = 0.25), left"),
                   Line2D([], [], color=C.INK2, marker="o", ms=4.3, lw=0, mfc="white",
                          label="Same-task metric (same task, still running), right"),
                   Line2D([], [], color=C.INK2, ls=(0, (3, 2)), lw=0.7, label="Chance (50)")]
    fig.legend(handles=det_handles, loc="upper center", bbox_to_anchor=(0.54, 0.045), ncol=4, frameon=False,
               columnspacing=1.0, handlelength=1.8, fontsize=6.5)
    fig.legend(handles=met_handles, loc="upper center", bbox_to_anchor=(0.54, 0.0), ncol=3, frameon=False,
               columnspacing=1.4, handlelength=1.8, fontsize=6.5)
    fig.subplots_adjust(left=0.09, right=0.995, top=0.92, bottom=0.06, wspace=0.08, hspace=0.12)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
