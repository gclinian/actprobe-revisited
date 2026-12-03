"""Fig. 19: two policies (SmolVLA, pi0) on the same 500 LIBERO-10 scenes.

(a) Level table, one row per quantity, one marker per policy with its 95 % [init] bootstrap interval:
    top sub-panel (own scale): within-task outcome correlation among exact replicates x 100 = A1 pooled pairwise ICC
      (SmolVLA: results/rep/A1_icc.csv, pi0: results/rep_pi0/campaign_A1_icc.csv; rows task == pooled, icc_pair*);
    bottom sub-panel (% scale, dotted line at 50): rows of results/rep_pi0/campaign_P3_level_table.csv
      replicate_reference_m1, stac_single_q025_same_task (AUROC %), matched_stac_single_q025 / _q050 (share x 100).
(b) Per scene x = SmolVLA failure fraction over its exact replicates, y = pi0 failure fraction over its finished
    replicates (results/rep_pi0/campaign_P2_cells.csv, no centring, all tasks pooled); bubble area = number of scenes
    at that (x, y). Annotations: within-task Spearman, Fisher-pooled over tasks, with interval
    (campaign_P2_correlation.csv, task == pooled) and the number of scenes; same-task AUROC of pi0 episodes scored by
    SmolVLA's failure fraction of the scene, PARSED from summary.md section "Cross-policy replicate reference" and
    cross-checked against campaign_P2_cross_reference.csv.
Nothing about the data is hard-coded: policies, episode counts and replicate counts are read at run time; the script
prints the number of pi0 episodes it shows. Every plotted value is checked against results/rep_pi0/summary.md (and
results/rep/summary.md for the SmolVLA ICC), rounded as printed there; the script stops on a mismatch.
Inputs : results/rep_pi0/{campaign_A1_icc,campaign_P3_level_table,campaign_P2_cells,campaign_P2_correlation,
         campaign_P2_cross_reference}.csv, results/rep_pi0/summary.md, results/rep/{A1_icc.csv,summary.md}
Outputs: paper/figures/fig19_two_policies.{pdf,png}, paper/figures/data/fig19_two_policies_values.csv
Run    : source env.sh && python -B scripts/fig_two_policies.py
"""
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

import fig_common as C

NAME = "fig19_two_policies"
RP = C.RUN / "results" / "rep_pi0"
REP = C.RUN / "results" / "rep"
PMD = (RP / "summary.md").read_text().splitlines()
SMD = (REP / "summary.md").read_text().splitlines()
POL_NAME = {"SmolVLA": "SmolVLA", "pi0": "π0"}
POL_COL = {"SmolVLA": C.INK, "pi0": "#CC6677"}     # pi0: Paul Tol muted rose (not used by figures 1-18)
POL_MK = {"SmolVLA": "o", "pi0": "D"}
P3_ROWS = [("replicate_reference_m1", "Replicate reference, m = 1\n(same-task AUROC)"),
           ("stac_single_q025_same_task", "STAC-Single, same task,\nq = 0.25 (AUROC)"),
           ("matched_stac_single_q025", "STAC-Single, matched pairs,\nq = 0.25 (share fail higher)"),
           ("matched_stac_single_q050", "STAC-Single, matched pairs,\nq = 0.50 (share fail higher)")]
P3_MD_COL = {"replicate_reference_m1": "replicate reference m=1",
             "stac_single_q025_same_task": "STAC-Single same-task q=0.25",
             "matched_stac_single_q025": "matched STAC-Single q=0.25",
             "matched_stac_single_q050": "matched STAC-Single q=0.50"}


def close(a, b, tol, what=""):
    assert abs(a - b) <= tol, (what, a, b)


def cells_of(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def row_after(md, section, first):
    i = next(k for k, l in enumerate(md) if l.startswith(section))
    for line in md[i + 1:]:
        if line.startswith("|") and cells_of(line)[0] == first:
            return cells_of(line)
    raise KeyError((section, first))


def table_after(md, section):
    i = next(k for k, l in enumerate(md) if l.startswith(section))
    hdr, out = None, []
    for line in md[i + 1:]:
        if line.startswith("|"):
            if hdr is None:
                hdr = cells_of(line)
            elif not line.startswith("|---"):
                out.append(dict(zip(hdr, cells_of(line))))
        elif hdr is not None and out:
            break
    return out


def val_iv(s):
    """'71.1 [67.1, 74.6] (138761)' -> (71.1, 67.1, 74.6)."""
    m = re.match(r"\s*([-0-9.]+) \[([-0-9.]+), ([-0-9.]+)\]", s)
    return float(m.group(1)), float(m.group(2)), float(m.group(3))


def main():
    C.setup_style()
    rows = []

    # ---------------- (a) level table
    p3 = pd.read_csv(RP / "campaign_P3_level_table.csv")
    policies = list(dict.fromkeys(p3.policy))
    md3 = {r["policy"]: r for r in table_after(PMD, "## P3.")}
    print(f"policies (P3): {policies}")
    # correlation row (A1 pooled pairwise ICC); not held by P3
    icc_src = {"SmolVLA": (REP / "A1_icc.csv", SMD, "results/rep/A1_icc.csv"),
               "pi0": (RP / "campaign_A1_icc.csv", PMD, "results/rep_pi0/campaign_A1_icc.csv")}
    n_eps = {}
    for pol in policies:
        path, md, name = icc_src[pol]
        a1 = pd.read_csv(path)
        r = a1[a1.task == "pooled"].iloc[0]
        c = row_after(md, "## A1.", "**pooled within task**")
        # columns: task, fixtures, inits, episodes, failures, fail %, pairwise ICC, [init], [task], ...
        assert int(c[3]) == int(r.n_episodes), (pol, c[3], r.n_episodes)
        close(round(r.icc_pair, 3), float(c[6]), 0.0006, f"{pol} icc")
        lo, hi = [float(x) for x in c[7].strip("[]").split(",")]
        close(round(r.icc_pair_init_lo, 3), lo, 0.0006, f"{pol} icc lo")
        close(round(r.icc_pair_init_hi, 3), hi, 0.0006, f"{pol} icc hi")
        n_eps[pol] = int(r.n_episodes)
        rows.append(dict(panel="a", stat="icc_pair_pooled x100", policy=pol, value=100 * r.icc_pair,
                         lo=100 * r.icc_pair_init_lo, hi=100 * r.icc_pair_init_hi, n_inits=int(r.n_inits),
                         n_episodes=int(r.n_episodes), source=f"{name} task=pooled icc_pair"))
    for stat, _ in P3_ROWS:
        for pol in policies:
            r = p3[(p3.policy == pol) & (p3.stat == stat)]
            assert len(r) == 1, (pol, stat)
            r = r.iloc[0]
            v, lo, hi = val_iv(md3[pol][P3_MD_COL[stat]])
            close(round(100 * r.value, 1), v, 0.051, f"{pol} {stat}")
            close(round(100 * r.init_lo, 1), lo, 0.051, f"{pol} {stat} lo")
            close(round(100 * r.init_hi, 1), hi, 0.051, f"{pol} {stat} hi")
            assert md3[pol]["episodes"] == str(n_eps[pol]), (pol, md3[pol]["episodes"], n_eps[pol])
            rows.append(dict(panel="a", stat=stat, policy=pol, value=100 * r.value, lo=100 * r.init_lo,
                             hi=100 * r.init_hi, n_pairs=int(r.n_pairs), n_inits=int(r.n_inits),
                             n_episodes=n_eps[pol], cut_calls=r.cut_calls, cut_steps=r.cut_steps,
                             source=f"campaign_P3_level_table.csv policy={pol} stat={stat}"))

    # ---------------- (b) scenes
    cells = pd.read_csv(RP / "campaign_P2_cells.csv")
    n_scenes = len(cells)
    n_pi0_eps = int(cells.n_pi0.sum())
    assert n_pi0_eps == n_eps["pi0"], (n_pi0_eps, n_eps["pi0"])
    cor = pd.read_csv(RP / "campaign_P2_correlation.csv")
    pc = cor[cor.task == "pooled"].iloc[0]
    n_tasks = int((cor.task != "pooled").sum())
    assert int(pc.cells) == n_scenes
    c = row_after(PMD, "## P2.", "**pooled within task**")
    m = re.match(r"Fisher ([-0-9.]+) \[([-0-9.]+), ([-0-9.]+)\] \((\d+) tasks\)", c[5])
    close(round(pc.spearman, 2), float(m.group(1)), 0.0051, "spearman")
    close(round(pc.spearman_lo, 2), float(m.group(2)), 0.0051, "spearman lo")
    close(round(pc.spearman_hi, 2), float(m.group(3)), 0.0051, "spearman hi")
    assert int(m.group(4)) == n_tasks
    line = next(l for l in PMD if l.startswith("- pi0 episodes scored by the SmolVLA failure fraction"))
    m = re.search(r": ([0-9.]+) \[([0-9.]+), ([0-9.]+)\] \((\d+) pairs, (\d+) eps, (\d+) inits\)", line)
    xr, xr_lo, xr_hi = float(m.group(1)), float(m.group(2)), float(m.group(3))
    xr_pairs, xr_eps = int(m.group(4)), int(m.group(5))
    cr = pd.read_csv(RP / "campaign_P2_cross_reference.csv")
    cr = cr[(cr.scored == "pi0") & (cr.score == "smolvla_failure_fraction")].iloc[0]
    close(round(100 * cr.auroc, 1), xr, 0.051, "cross ref")
    close(round(100 * cr.init_lo, 1), xr_lo, 0.051, "cross ref lo")
    close(round(100 * cr.init_hi, 1), xr_hi, 0.051, "cross ref hi")
    assert xr_eps == n_pi0_eps and int(cr.n_pairs) == xr_pairs
    print(f"pi0 episodes shown: {n_pi0_eps} in {n_scenes} scenes (pi0 replicates per scene: "
          f"{cells.n_pi0.value_counts().sort_index().to_dict()}); SmolVLA replicates per scene: "
          f"{cells.n_smolvla.value_counts().sort_index().to_dict()}")
    g = cells.assign(xr=cells.x.round(6), yr=cells.y.round(6)).groupby(["xr", "yr"]).size().reset_index(name="n")
    assert g.n.sum() == n_scenes
    for r in g.itertuples():
        rows.append(dict(panel="b", stat="scenes at (x, y)", x=r.xr, y=r.yr, value=int(r.n),
                         source="campaign_P2_cells.csv (count of rows)"))
    rows.append(dict(panel="b", stat="Spearman within task, Fisher-pooled", value=pc.spearman, lo=pc.spearman_lo,
                     hi=pc.spearman_hi, n_inits=n_scenes, source="campaign_P2_correlation.csv task=pooled"))
    rows.append(dict(panel="b", stat="AUROC pi0 eps scored by SmolVLA failure fraction (md)", value=xr, lo=xr_lo,
                     hi=xr_hi, n_pairs=xr_pairs, n_episodes=xr_eps,
                     source="results/rep_pi0/summary.md 'Cross-policy replicate reference' (parsed)"))

    v = pd.DataFrame(rows)
    show = v.copy()
    for col in ["value", "lo", "hi", "x", "y"]:
        show[col] = show[col].round(4)
    print(show[show.stat != "scenes at (x, y)"].drop(columns=["x", "y"]).to_string(index=False))
    C.save_values(show, NAME)

    # ================= plot
    fig = plt.figure(figsize=(7.0, 2.9))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.3, 1.0], height_ratios=[1.05, 3.6], hspace=0.42, wspace=0.62,
                          left=0.205, right=0.93, top=0.9, bottom=0.17)
    ax_top = fig.add_subplot(gs[0, 0])
    ax = fig.add_subplot(gs[1, 0])
    bx = fig.add_subplot(gs[:, 1])
    A = v[v.panel == "a"]
    off = {pol: (0.16 if i == 0 else -0.16) for i, pol in enumerate(policies)}

    def dots(axis, d, ypos):
        for pol in policies:
            r = d[d.policy == pol].iloc[0]
            y = ypos + off[pol]
            axis.errorbar([r.value], [y], xerr=[[r.value - r.lo], [r.hi - r.value]], ls="none", color=POL_COL[pol],
                          marker=POL_MK[pol], ms=3.6, elinewidth=0.9, capsize=1.5, zorder=4)
            axis.text(r.hi + 0.9, y, f"{r.value:.1f}", va="center", ha="left", fontsize=5.4, color=POL_COL[pol])

    dots(ax_top, A[A.stat == "icc_pair_pooled x100"], 0)
    ax_top.set_ylim(-0.55, 0.55)
    ax_top.set_yticks([0])
    ax_top.set_yticklabels(["Within-task outcome correlation\namong replicates (ICC × 100)"])
    top = A[A.stat == "icc_pair_pooled x100"]
    ax_top.set_xlim(min(0, top.lo.min() - 3), max(65, top.hi.max() + 8))
    ax_top.grid(axis="y", visible=False)
    ax_top.tick_params(axis="x", labelsize=6.0, pad=1.5)
    ax_top.set_title("a  Level table (own scale for the correlation)", loc="left", x=-0.86)

    ys = np.arange(len(P3_ROWS))[::-1].astype(float)
    ax.axvline(50, color=C.INK2, ls=(0, (1, 1.5)), lw=0.9, zorder=1)
    for (stat, _), yv in zip(P3_ROWS, ys):
        dots(ax, A[A.stat == stat], yv)
    ax.set_yticks(ys)
    ax.set_yticklabels([lab for _, lab in P3_ROWS])
    ax.set_ylim(ys.min() - 0.55, ys.max() + 0.55)
    bot = A[A.stat != "icc_pair_pooled x100"]
    ax.set_xlim(min(45, bot.lo.min() - 2), max(85, bot.hi.max() + 6))
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("AUROC or share (× 100)")
    hs = [Line2D([], [], color=POL_COL[p], marker=POL_MK[p], ms=3.6, lw=0.9,
                 label=f"{POL_NAME.get(p, p)} ({n_eps[p]:,} episodes)") for p in policies]
    hs.append(Line2D([], [], color=C.INK2, ls=(0, (1, 1.5)), lw=0.9, label="Chance (50)"))
    ax.legend(handles=hs, loc="upper center", bbox_to_anchor=(0.2, -0.2), frameon=False, fontsize=5.8, ncol=3,
              handlelength=1.8, columnspacing=1.2)

    # (b)
    B = v[(v.panel == "b") & (v.stat == "scenes at (x, y)")]
    k = 2.4   # marker area (pt^2) per scene
    bx.scatter(B.x, B.y, s=k * B.value, color=POL_COL["pi0"], alpha=0.55, lw=0.5, edgecolor=C.INK2, zorder=3)
    bx.set_xlim(-0.08, 1.08)
    bx.set_ylim(-0.16, 1.16)
    bx.set_xticks(np.linspace(0, 1, 6))
    bx.set_yticks(np.linspace(0, 1, 5))
    nsm = sorted(cells.n_smolvla.unique())
    npi = sorted(cells.n_pi0.unique())
    rng = lambda n: " or ".join(map(str, n)) if len(n) <= 2 else f"{min(n)}-{max(n)}"  # noqa: E731
    bx.set_xlabel(f"SmolVLA failure fraction of the scene\n({rng(nsm)} exact replicates)")
    bx.set_ylabel(f"π0 failure fraction of the scene\n({rng(npi)} replicates)")
    bx.set_title("b  Are the same scenes hard for both policies?", loc="left", x=-0.3)
    bx.text(0.5, -0.29,
            f"{n_scenes} scenes, {n_tasks} tasks pooled, no centring\n"
            f"within-task Spearman (Fisher-pooled) {pc.spearman:.2f} [{pc.spearman_lo:.2f}, {pc.spearman_hi:.2f}]\n"
            f"π0 episodes scored by SmolVLA's failure fraction:\n"
            f"same-task AUROC {xr:.1f} [{xr_lo:.1f}, {xr_hi:.1f}]",
            transform=bx.transAxes, ha="center", va="top", fontsize=5.8, color=C.INK, linespacing=1.35)
    mx = int(B.value.max())
    refs = sorted({r for r in [1, int(round(mx / 4)), int(round(mx / 2)), mx] if r >= 1})
    hs = [plt.scatter([], [], s=k * r, color=POL_COL["pi0"], alpha=0.55, lw=0.5, edgecolor=C.INK2,
                      label=str(r)) for r in refs]
    bx.legend(handles=hs, title="scenes", loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False,
              fontsize=5.6, title_fontsize=5.8, labelspacing=1.3, handletextpad=0.6, borderpad=0.2)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
