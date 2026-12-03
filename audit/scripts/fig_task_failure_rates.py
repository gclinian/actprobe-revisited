"""Fig. 1: per-task failure rates of the five settings (seen-task cohort), with the seen-task AUROC of the task
prior (paper metric) and the share of cross-task failure-success pairs in each panel title.

Inputs : results/audit_CV/folds/<benchmark>/{folds_meta.json, seen_*.json}, results/audit_CV/metrics_summary.csv
Outputs: paper/figures/fig1_task_failure_rates.{pdf,png}, paper/figures/data/fig1_task_failure_rates_values.csv
Run    : source env.sh && python scripts/fig_task_failure_rates.py
"""
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.gridspec import GridSpec

import fig_common as C

NAME = "fig1_task_failure_rates"


def main():
    C.setup_style()
    d = C.load_metrics()
    rows, head = [], []
    for b in C.BENCH:
        tc = C.task_counts(b)
        auc_tp, _, _, _ = C.metric(d, b, "seen", "task_prior", "q025", "all", "pooled")
        _, _, n_pairs, n_within = C.metric(d, b, "seen", "full", "q025", "all", "pooled")
        cross = 100 * (1 - n_within / n_pairs)
        head.append(dict(benchmark=b, n_tasks=len(tc), n_episodes=int(tc.n.sum()), n_fail=int(tc.n_fail.sum()),
                         task_prior_auroc=round(auc_tp, 1), cross_task_pct=round(cross, 1),
                         n_pairs=int(n_pairs), n_within_pairs=int(n_within)))
        for i, r in tc.iterrows():
            rows.append(dict(benchmark=b, rank=i + 1, task=r.task, n_fail=int(r.n_fail), n_succ=int(r.n_succ),
                             n=int(r.n), fail_rate_pct=round(100 * r.fail_rate, 1)))
    head = pd.DataFrame(head).set_index("benchmark")
    vals = pd.DataFrame(rows)
    print(head.to_string())
    print(vals.to_string(index=False))
    C.save_values(vals.merge(head[["task_prior_auroc", "cross_task_pct"]], left_on="benchmark", right_index=True),
                  NAME)

    # Layout: row 1 = the 10-task LIBERO settings and the 5-task multi-stage setting, row 2 = the two RoboCasa
    # settings with 22 / 24 tasks; panel widths proportional to the number of tasks so bars have equal width.
    layout = [["pi0_libero", "openvla_libero", "pi05_robocasa_multistage"], ["groot_robocasa", "pi05_robocasa"]]
    fig = plt.figure(figsize=(7.0, 4.8))
    gs_outer = GridSpec(2, 1, figure=fig, hspace=0.75)
    for row, benches in enumerate(layout):
        widths = [head.loc[b, "n_tasks"] + 1.5 for b in benches]
        gs = gs_outer[row].subgridspec(1, len(benches), width_ratios=widths, wspace=0.16)
        for j, b in enumerate(benches):
            ax = fig.add_subplot(gs[0, j])
            v = vals[vals.benchmark == b]
            x = v["rank"].values
            ax.bar(x, v.fail_rate_pct.values, width=0.72, color=C.NEUTRAL, edgecolor="none", zorder=2)
            ns = sorted(set(v.n.values))
            n_txt = f"n = {ns[0]} per task" if len(ns) == 1 else f"n = {ns[0]}–{ns[-1]} per task"
            ax.text(0.03, 0.96, n_txt, transform=ax.transAxes, ha="left", va="top", fontsize=6.3, color=C.INK2)
            ax.set_ylim(0, 100)
            ax.set_xlim(0.3, len(x) + 0.7)
            step = 1 if len(x) <= 10 else 3
            ticks = [t for t in x if (t - 1) % step == 0]
            ax.set_xticks(ticks)
            ax.grid(axis="x", visible=False)
            ax.set_title(f"{C.BENCH_NAME[b]}\ntask-prior AUROC {head.loc[b, 'task_prior_auroc']:.1f}\n"
                         f"cross-task pairs {head.loc[b, 'cross_task_pct']:.0f} %", fontsize=6.8, loc="left")
            for xi, fr in zip(x, v.fail_rate_pct.values):
                if fr == 0:  # zero-height bar: label it so the task is visible
                    ax.text(xi, 1.5, "0", ha="center", va="bottom", fontsize=5.5, color=C.INK2)
            if j == 0:
                ax.set_ylabel("Task failure rate (%)")
            else:
                ax.set_yticklabels([])
            ax.set_xlabel("Task rank (by failure rate)", fontsize=6.5)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
