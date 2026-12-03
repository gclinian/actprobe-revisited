"""Fig. 4: per-task false-alarm rate on successes and detection rate on failures under the global split-conformal
threshold (alpha = 0.15, window q = 0.25), against the task's failure rate; seen-task protocol.
ActProbe (full; 3 seeds) and STAC-Single (deterministic). Per task: sum of alarms / sum of episodes over the five
test folds (and the three seeds for ActProbe). Tasks without failures get no detection marker, tasks without successes
no false-alarm marker.

Inputs : results/audit_CV/alarms_task.csv, results/audit_CV/folds/<benchmark>/{folds_meta.json, seen_*.json}
Outputs: paper/figures/fig4_alarms_by_task.{pdf,png}, paper/figures/data/fig4_alarms_by_task_values.csv
Run    : source env.sh && python scripts/fig_alarms_by_task.py
Also prints the aggregate over thirds of tasks (sorted by failure rate, ties by task id; easy and hard thirds have
floor(n/3) tasks, the middle third the rest) for comparison with Table B3.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

import fig_common as C

NAME = "fig4_alarms_by_task"
DETS = ["full", "stac_cumsum"]
NOMINAL = 15.0


def per_task(a, b):
    tc = C.task_counts(b).set_index("task")
    rows = []
    for det in DETS:
        x = a[(a.benchmark == b) & (a.protocol == "seen") & (a.detector == det)].copy()
        n_seeds = x.seed.nunique()
        # each episode appears once per seed: check counts against the fold files
        chk = x.groupby("task")[["n_fail", "n_succ"]].sum() / n_seeds
        assert (chk.n_fail == tc.loc[chk.index, "n_fail"]).all() and (chk.n_succ == tc.loc[chk.index, "n_succ"]).all(), \
            f"{b} {det}: alarms_task counts disagree with fold files"
        x["fa"] = (x.fpr_g * x.n_succ).fillna(0.0).round().astype(int)   # fpr_g is NaN when n_succ = 0
        x["det"] = (x.tpr_g * x.n_fail).fillna(0.0).round().astype(int)  # tpr_g is NaN when n_fail = 0
        g = x.groupby("task")[["fa", "det", "n_succ", "n_fail"]].sum()
        for t, r in g.iterrows():
            rows.append(dict(benchmark=b, detector=det, task=t, fail_rate_pct=100 * tc.loc[t, "fail_rate"],
                             n_task=int(tc.loc[t, "n"]), n_seeds=n_seeds, alarms_on_succ=int(r.fa),
                             succ_episodes=int(r.n_succ), alarms_on_fail=int(r.det), fail_episodes=int(r.n_fail),
                             false_alarm_pct=100 * r.fa / r.n_succ if r.n_succ > 0 else np.nan,
                             detection_pct=100 * r.det / r.n_fail if r.n_fail > 0 else np.nan))
    return pd.DataFrame(rows)


def thirds(v):
    out = []
    for (b, det), g in v.groupby(["benchmark", "detector"], sort=False):
        g = g.sort_values(["fail_rate_pct", "task"])
        n = len(g)
        e = n // 3  # easy and hard thirds have floor(n/3) tasks, the middle third the rest
        for k, part in enumerate([slice(0, e), slice(e, n - e), slice(n - e, n)]):
            p = g.iloc[part]
            out.append(dict(benchmark=b, detector=det, third=["easy", "middle", "hard"][k], n_tasks=len(p),
                            fa=100 * p.alarms_on_succ.sum() / max(p.succ_episodes.sum(), 1),
                            det=100 * p.alarms_on_fail.sum() / max(p.fail_episodes.sum(), 1)))
    t = pd.DataFrame(out)
    t["fa_det"] = t.fa.round(1).astype(str) + " / " + t.det.round(1).astype(str)
    return t.pivot_table(index=["benchmark", "detector"], columns="third", values="fa_det", aggfunc="first",
                         sort=False)[["easy", "middle", "hard"]]


def main():
    C.setup_style()
    a = pd.read_csv(C.RES / "alarms_task.csv")
    v = pd.concat([per_task(a, b) for b in C.BENCH], ignore_index=True)
    show = v.copy()
    for c in ["fail_rate_pct", "false_alarm_pct", "detection_pct"]:
        show[c] = show[c].round(1)
    print(show.to_string(index=False))
    C.save_values(show, NAME)
    print("\nThirds of tasks (false-alarm % / detection %), to compare with Table B3:")
    print(thirds(v).to_string())

    fig, axes = plt.subplots(2, 3, figsize=(7.0, 4.7), sharex=True, sharey=True)
    axes = axes.ravel()
    for ax, b in zip(axes, C.BENCH):
        ax.axhline(NOMINAL, color=C.INK2, ls=(0, (3, 2)), lw=0.7, zorder=1)
        for det in DETS:
            s = v[(v.benchmark == b) & (v.detector == det)]
            col, mk = C.DET_COLOR[det], C.DET_MARKER[det]
            ms = 3.8 if det == "full" else 4.3
            ax.plot(s.fail_rate_pct, s.false_alarm_pct, ls="none", marker=mk, ms=ms, mfc="white", mec=col, mew=0.9,
                    alpha=0.95, zorder=3)
            ax.plot(s.fail_rate_pct, s.detection_pct, ls="none", marker=mk, ms=ms, mfc=col, mec=col, mew=0.6,
                    alpha=0.85, zorder=4)
        ax.set_xlim(-3, 100)
        ax.set_ylim(-4, 104)
        ax.set_xticks(range(0, 101, 20))
        ax.set_yticks(range(0, 101, 20))
        ax.set_title(C.BENCH_NAME[b], fontsize=7)
    for ax in axes[[0, 3]]:
        ax.set_ylabel("Alarm rate within q = 0.25 (%)")
    for ax in axes[2:5]:
        ax.set_xlabel("Task failure rate (%)")
        ax.xaxis.set_tick_params(labelbottom=True)
    lax = axes[5]
    lax.axis("off")
    hs = []
    for det in DETS:
        col, mk = C.DET_COLOR[det], C.DET_MARKER[det]
        ms = 3.8 if det == "full" else 4.3
        hs.append(Line2D([], [], ls="none", marker=mk, ms=ms, mfc="white", mec=col, mew=0.9,
                         label=f"{C.DET_NAME[det]}:\nfalse alarms on successes"))
        hs.append(Line2D([], [], ls="none", marker=mk, ms=ms, mfc=col, mec=col,
                         label=f"{C.DET_NAME[det]}:\ndetections on failures"))
    hs.append(Line2D([], [], color=C.INK2, ls=(0, (3, 2)), lw=0.7, label="Nominal false-alarm rate (15 %)"))
    lax.legend(handles=hs, loc="upper left", bbox_to_anchor=(-0.02, 1.04), frameon=False, fontsize=6.3,
               labelspacing=0.7, handletextpad=0.6)
    lax.text(0.0, 0.0, "One marker per task and rate. Global split-conformal\nthreshold (α = 0.15) calibrated on "
             "held-out\nsuccesses of all tasks. Rates = alarms / episodes,\nsummed over 5 test folds "
             "(and 3 seeds for ActProbe).\nTasks without failures have no detection marker.",
             transform=lax.transAxes, fontsize=5.6, color=C.INK2, va="bottom", ha="left")
    fig.subplots_adjust(left=0.08, right=0.995, top=0.95, bottom=0.09, wspace=0.08, hspace=0.25)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
