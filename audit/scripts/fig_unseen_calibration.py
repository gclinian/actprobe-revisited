"""Fig. 5: calibration transfer to unseen tasks. Nominal alpha of the global split-conformal threshold (fcp_tau of the
whole-episode maxima of the fold's validation successes, which come from other tasks) against the realised share of
test successes stopped over the whole episode, unseen-task protocol (folds unseen_*; test tasks never seen in train
or val). Lines: ActProbe (full), action-features-only probe, STAC-Single. Probes: mean over 3 seeds, band = min-max over
seeds. Diagonal y = x = perfect calibration. All alpha grid values <= 0.30 of the analysis are plotted.

Inputs : results/opvalue/unseen_frontier.csv (scripts/opv_extra.py --part unseen; rows <det>_global, column
         test_succ_lost = successes whose alarm fires at or before their last call / successes, summed over folds)
Outputs: paper/figures/fig5_unseen_calibration.{pdf,png}, paper/figures/data/fig5_unseen_calibration_values.csv
Run    : source env.sh && python scripts/fig_unseen_calibration.py
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import fig_common as C

NAME = "fig5_unseen_calibration"
DETS = ["full", "feat_only", "stac_cumsum"]
AMAX = 0.30


def main():
    C.setup_style()
    d = pd.read_csv(C.RUN / "results" / "opvalue" / "unseen_frontier.csv")
    rows = []
    for b in C.BENCH:
        for det in DETS:
            x = d[(d.setting == b) & (d.rule == f"{det}_global")]
            for a in sorted(x.alpha.dropna().unique()):
                if a > AMAX + 1e-12:
                    continue
                v = 100 * x[x.alpha == a].test_succ_lost.to_numpy()
                n_exp = 3 if det in C.PROBES else 1
                assert len(v) == n_exp, (b, det, a, len(v))
                rows.append(dict(benchmark=b, detector=det, alpha=a, realised_mean=v.mean(), realised_min=v.min(),
                                 realised_max=v.max(), n_seeds=len(v),
                                 per_seed=";".join(f"{z:.2f}" for z in v)))
    v = pd.DataFrame(rows)
    show = v.copy()
    for c in ["realised_mean", "realised_min", "realised_max"]:
        show[c] = show[c].round(2)
    print(show.to_string(index=False))
    C.save_values(show, NAME)

    fig, axes = plt.subplots(2, 3, figsize=(7.0, 4.6), sharex=True, sharey=True)
    axes = axes.ravel()
    ymax = max(65.0, float(np.ceil(v.realised_max.max() / 5) * 5) + 2)
    for ax, b in zip(axes, C.BENCH):
        ax.plot([0, 100 * AMAX], [0, 100 * AMAX], color=C.INK2, ls=(0, (1, 2)), lw=0.8, zorder=1)
        for det in DETS:
            s = v[(v.benchmark == b) & (v.detector == det)].sort_values("alpha")
            col = C.DET_COLOR[det]
            if det in C.PROBES:
                ax.fill_between(100 * s.alpha, s.realised_min, s.realised_max, color=col, alpha=0.22, lw=0, zorder=2)
            ax.plot(100 * s.alpha, s.realised_mean, color=col, marker=C.DET_MARKER[det], ms=3.0, lw=1.2, zorder=3)
        ax.set_xlim(0, 31)
        ax.set_ylim(0, ymax)
        ax.set_xticks([0, 5, 10, 15, 20, 25, 30])
        ax.set_title(C.BENCH_NAME[b], fontsize=7)
    for ax in axes[[0, 3]]:
        ax.set_ylabel("Test successes stopped (%)")
    for ax in axes[[2, 3, 4]]:
        ax.set_xlabel("Nominal α (%)")
        ax.xaxis.set_tick_params(labelbottom=True)
    lax = axes[5]
    lax.axis("off")
    hs = [Line2D([], [], color=C.DET_COLOR[d_], marker=C.DET_MARKER[d_], ms=3.4, lw=1.2, label=C.DET_NAME[d_])
          for d_ in DETS]
    hs += [Patch(color=C.DET_COLOR["full"], alpha=0.22, lw=0, label="Probe: min–max over 3 seeds"),
           Line2D([], [], color=C.INK2, ls=(0, (1, 2)), lw=0.8, label="Nominal (y = x)")]
    lax.legend(handles=hs, loc="upper left", bbox_to_anchor=(-0.02, 1.0), frameon=False, fontsize=6.3,
               handlelength=2.4, labelspacing=0.6)
    lax.text(0.0, 0.42, "Unseen tasks: the test task is never in the\nfold's train or validation split. Threshold\n"
             "calibrated on validation successes of other\ntasks; a success counts as stopped if the\n"
             "alarm fires at any call of the episode.\nProbe lines: mean over 3 seeds.",
             transform=lax.transAxes, fontsize=5.6, color=C.INK2, va="top", ha="left")
    fig.subplots_adjust(left=0.08, right=0.995, top=0.95, bottom=0.09, wspace=0.08, hspace=0.30)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
