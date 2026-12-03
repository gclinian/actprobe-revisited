"""Fig. 19 (three-policy version): SmolVLA, pi0.5 and the pi0 checkpoint on the same 500 LIBERO-10 scenes, plus the
re-planning control for SmolVLA. Written as a new figure next to the two-policy version (fig19_two_policies.*, left in
place).

(a) Level table, one marker per policy with its 95 % [init] bootstrap interval and value; policy order SmolVLA, pi0.5,
    pi0 checkpoint everywhere.
      top sub-panel (own scale): within-task outcome correlation among replicates x 100 = A1 pooled pairwise ICC
        (results/rep_pi05/campaign_P4_three_policies.csv columns icc_pair / icc_lo / icc_hi; checked against the P4b
        table of results/rep_pi05/summary.md and against the A1 'pooled within task' rows of results/rep/summary.md,
        results/rep_pi0/summary.md, results/rep_pi05/summary.md);
      bottom sub-panel: rows of results/rep_pi05/campaign_P3_level_table.csv (replicate_reference_m1,
        stac_single_q025_same_task, matched_stac_single_q025 / _q050), checked against the P3 table of
        results/rep_pi05/summary.md; the pi0 rows are also checked against results/rep_pi0/campaign_P3_level_table.csv.
    Legend: episodes, success rate here (1 - failures / episodes from campaign_P4_three_policies.csv) / published
    (labels supplied by the lead: SmolVLA 71 %, pi0.5 92 %, pi0 73-85 %; not computed here).
(b) Per scene x = SmolVLA failure fraction over its exact replicates, y = failure fraction of the other policy over its
    finished replicates; bubble area = number of scenes at (x, y); all tasks pooled, no centring.
      left : y = pi0.5, results/rep_pi05/campaign_P2_cells.csv; Spearman from campaign_P2_correlation.csv (pooled)
      right: y = pi0,   results/rep_pi0/campaign_P2_cells.csv;  Spearman from campaign_P2_correlation.csv (pooled)
    Spearman = within task, Fisher-pooled over tasks, cell bootstrap interval; checked against the P2 'pooled within
    task' rows of the two summaries and against the P4b pairwise table of results/rep_pi05/summary.md.
(c) Re-planning control (campaign 5, SmolVLA re-planning every 5 env steps instead of 10, same scenes, noise seeds 0, 2,
    3): pooled pairwise ICC x 100 with [init] intervals of re-plan 10 on the same cells and seeds, re-plan 10 on all
    exact replicates of the same scenes, re-plan 5 (results/replan/S2_icc.csv, scope pooled), and across the two
    re-planning intervals with the same / another noise seed (S4_cross_setting.csv, scope pooled; checked against
    sections S2 and S4 of results/replan/summary.md). Dotted vertical lines: pi0.5's and the pi0 checkpoint's ICC
    from (a).
The script prints the build time of every summary it reads; every plotted value is checked against those summaries
(rounded as printed) and the script stops on a mismatch. It only re-reads the csv files, so it can be re-run unchanged
when the pi0.5 data are final.
Outputs: paper/figures/fig19_three_policies.{pdf,png}, paper/figures/data/fig19_three_policies_values.csv
Run    : source env.sh && python -B scripts/fig_three_policies.py
"""
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

import fig_common as C
from fig_two_policies import cells_of, close, row_after, table_after, val_iv

NAME = "fig19_three_policies"
RES = C.RUN / "results"
P05, P0, REP, RPL = RES / "rep_pi05", RES / "rep_pi0", RES / "rep", RES / "replan"
MD = {k: (d / "summary.md").read_text().splitlines() for k, d in
      [("pi05", P05), ("pi0", P0), ("rep", REP), ("replan", RPL)]}
POLS = ["SmolVLA", "pi0.5", "pi0"]                       # order everywhere
POL_NAME = {"SmolVLA": "SmolVLA", "pi0.5": "π0.5", "pi0": "π0 checkpoint"}
POL_COL = {"SmolVLA": C.INK, "pi0.5": "#AA4499", "pi0": "#CC6677"}   # Tol purple / Tol rose (Fig. 19 two-policy)
POL_MK = {"SmolVLA": "o", "pi0.5": "s", "pi0": "D"}
PUBLISHED = {"SmolVLA": "71 %", "pi0.5": "92 %", "pi0": "73–85 %"}   # labels supplied by the lead (not computed)
P3_ROWS = [("replicate_reference_m1", "Replicate reference, m = 1\n(same-task AUROC)"),
           ("stac_single_q025_same_task", "STAC-Single, same task,\nq = 0.25 (AUROC)"),
           ("matched_stac_single_q025", "STAC-Single, matched pairs,\nq = 0.25 (share fail higher)"),
           ("matched_stac_single_q050", "STAC-Single, matched pairs,\nq = 0.50 (share fail higher)")]
P3_MD_COL = {"replicate_reference_m1": "replicate reference m=1",
             "stac_single_q025_same_task": "STAC-Single same-task q=0.25",
             "matched_stac_single_q025": "matched STAC-Single q=0.25",
             "matched_stac_single_q050": "matched STAC-Single q=0.50"}
CTRL = [  # key, label, csv, column prefix, md section, md column (value), filled
    ("r10_same", "re-plan 10, same cells and seeds", "S2_icc.csv", "icc_r10_matched", "## S2.", "ICC r10 matched", True),
    ("r10_all", "re-plan 10, all exact replicates", "S2_icc.csv", "icc_r10_exact", "## S2.", "ICC r10 exact", True),
    ("r5", "re-plan 5 (seeds 0, 2, 3)", "S2_icc.csv", "icc_r5", "## S2.", "ICC r5", True),
    ("x_same", "re-plan 5 vs 10, same noise seed", "S4_cross_setting.csv", "icc_same_noise", "## S4.",
     "ICC (i) same noise", False),
    ("x_diff", "re-plan 5 vs 10, other noise seed", "S4_cross_setting.csv", "icc_diff_noise", "## S4.",
     "ICC (ii) different noise", False),
]


def build_time(md):
    line = next(l for l in md[:6] if l.startswith("Built "))
    return re.match(r"Built (\S+ \S+)", line).group(1)


def md_table_with_iv(md, section, first):
    """Header -> cell dict of the first table row starting with `first` after `section`; an '[init]' column that
    follows a value column is stored under '<value column> [init]'."""
    i = next(k for k, l in enumerate(md) if l.startswith(section))
    hdr = None
    for line in md[i + 1:]:
        if not line.startswith("|"):
            continue
        c = cells_of(line)
        if hdr is None:
            hdr, prev = [], None
            for h in c:
                if h in ("[init]", "[task]") and prev is not None:
                    hdr.append(f"{prev} {h}")
                else:
                    hdr.append(h)
                    prev = h
            continue
        if c[0] == first:
            return dict(zip(hdr, c))
    raise KeyError((section, first))


def iv(s):
    return [float(x) for x in s.strip("[]").split(",")]


def main():
    for k in ["rep", "pi0", "pi05", "replan"]:
        print(f"summary build time {k:7s}: {build_time(MD[k])}  ({'results/' + {'rep': 'rep', 'pi0': 'rep_pi0', 'pi05': 'rep_pi05', 'replan': 'replan'}[k]}/summary.md)")
    rows = []

    # ---------------- (a) level table
    t3 = pd.read_csv(P05 / "campaign_P4_three_policies.csv").set_index("policy")
    assert list(t3.index) == ["SmolVLA", "pi0", "pi0.5"] or set(t3.index) == set(POLS), list(t3.index)
    md4 = {r["policy"]: r for r in table_after(MD["pi05"], "### P4b.")}
    a1_md = {"SmolVLA": MD["rep"], "pi0": MD["pi0"], "pi0.5": MD["pi05"]}
    n_eps, succ = {}, {}
    for pol in POLS:
        r = t3.loc[pol]
        m = md4[pol]
        assert int(m["episodes (replicates used)"]) == int(r.episodes) and int(m["failures"]) == int(r.failures), pol
        v, lo, hi = val_iv(m["pooled pairwise ICC [init]"])
        close(round(r.icc_pair, 3), v, 0.0006, f"{pol} icc")
        close(round(r.icc_lo, 3), lo, 0.0006, f"{pol} icc lo")
        close(round(r.icc_hi, 3), hi, 0.0006, f"{pol} icc hi")
        c = row_after(a1_md[pol], "## A1.", "**pooled within task**")
        # A1 rows: SmolVLA has columns (task, fixtures, inits, episodes, ...) like the others
        close(round(r.icc_pair, 3), float(c[6]), 0.0006, f"{pol} icc vs A1")
        close(round(r.icc_lo, 3), iv(c[7])[0], 0.0006, f"{pol} icc lo vs A1")
        close(round(r.icc_hi, 3), iv(c[7])[1], 0.0006, f"{pol} icc hi vs A1")
        n_eps[pol] = int(r.episodes)
        succ[pol] = 100 * (1 - r.failures / r.episodes)
        close(round(100 * r.fail_rate, 1), float(m["fail %"]), 0.051, f"{pol} fail %")
        rows.append(dict(panel="a", stat="icc_pair_pooled x100", policy=pol, value=100 * r.icc_pair,
                         lo=100 * r.icc_lo, hi=100 * r.icc_hi, n_episodes=int(r.episodes), n_fail=int(r.failures),
                         success_rate_pct=succ[pol], source="rep_pi05/campaign_P4_three_policies.csv icc_pair"))
    p3 = pd.read_csv(P05 / "campaign_P3_level_table.csv")
    p3_pi0 = pd.read_csv(P0 / "campaign_P3_level_table.csv")
    md3 = {r["policy"]: r for r in table_after(MD["pi05"], "## P3.")}
    for stat, _ in P3_ROWS:
        for pol in POLS:
            r = p3[(p3.policy == pol) & (p3.stat == stat)]
            assert len(r) == 1, (pol, stat)
            r = r.iloc[0]
            v, lo, hi = val_iv(md3[pol][P3_MD_COL[stat]])
            close(round(100 * r.value, 1), v, 0.051, f"{pol} {stat}")
            close(round(100 * r.init_lo, 1), lo, 0.051, f"{pol} {stat} lo")
            close(round(100 * r.init_hi, 1), hi, 0.051, f"{pol} {stat} hi")
            assert int(md3[pol]["episodes"]) == n_eps[pol], (pol, md3[pol]["episodes"])
            if pol == "pi0":
                q = p3_pi0[(p3_pi0.policy == "pi0") & (p3_pi0.stat == stat)].iloc[0]
                close(q.value, r.value, 1e-12, f"pi0 {stat} vs rep_pi0")
            rows.append(dict(panel="a", stat=stat, policy=pol, value=100 * r.value, lo=100 * r.init_lo,
                             hi=100 * r.init_hi, n_pairs=int(r.n_pairs), n_inits=int(r.n_inits),
                             n_episodes=n_eps[pol], cut_calls=r.cut_calls, cut_steps=r.cut_steps,
                             source=f"rep_pi05/campaign_P3_level_table.csv policy={pol} stat={stat}"))

    # ---------------- (b) scenes: SmolVLA vs pi0.5, SmolVLA vs pi0
    pair_md = {r["y policy"]: r for r in table_after(MD["pi05"], "Pairwise per-cell correlations")
               if r["x policy"] == "SmolVLA"}
    bub = {}
    for pol, d, ycol, md in [("pi0.5", P05, "n_pi05", MD["pi05"]), ("pi0", P0, "n_pi0", MD["pi0"])]:
        cells = pd.read_csv(d / "campaign_P2_cells.csv")
        assert int(cells[ycol].sum()) == n_eps[pol], (pol, cells[ycol].sum(), n_eps[pol])
        cor = pd.read_csv(d / "campaign_P2_correlation.csv")
        pc = cor[cor.task == "pooled"].iloc[0]
        n_tasks = int((cor.task != "pooled").sum())
        c = row_after(md, "## P2.", "**pooled within task**")
        m = re.match(r"Fisher ([-0-9.]+) \[([-0-9.]+), ([-0-9.]+)\] \((\d+) tasks\)", c[5])
        for got, want in [(pc.spearman, m.group(1)), (pc.spearman_lo, m.group(2)), (pc.spearman_hi, m.group(3))]:
            close(round(got, 2), float(want), 0.0051, f"{pol} spearman")
        assert int(m.group(4)) == n_tasks
        v, lo, hi = val_iv(pair_md[pol]["Spearman (Fisher, within task)"])
        close(round(pc.spearman, 2), v, 0.0051, f"{pol} spearman vs P4b")
        close(round(pc.spearman_lo, 2), lo, 0.0051, f"{pol} spearman lo vs P4b")
        close(round(pc.spearman_hi, 2), hi, 0.0051, f"{pol} spearman hi vs P4b")
        g = cells.assign(xr=cells.x.round(6), yr=cells.y.round(6)).groupby(["xr", "yr"]).size().reset_index(name="n")
        assert g.n.sum() == len(cells)
        for r in g.itertuples():
            rows.append(dict(panel=f"b_{pol}", stat="scenes at (x, y)", policy=pol, x=r.xr, y=r.yr, value=int(r.n),
                             source=f"{d.name}/campaign_P2_cells.csv (count of rows)"))
        rows.append(dict(panel=f"b_{pol}", stat="Spearman within task, Fisher-pooled", policy=pol, value=pc.spearman,
                         lo=pc.spearman_lo, hi=pc.spearman_hi, n_inits=len(cells),
                         source=f"{d.name}/campaign_P2_correlation.csv task=pooled"))
        bub[pol] = dict(cells=cells, g=g, pc=pc, n_tasks=n_tasks, ycol=ycol)
        print(f"(b) SmolVLA vs {pol}: {len(cells)} scenes, {pol} replicates per scene "
              f"{cells[ycol].value_counts().sort_index().to_dict()}, Spearman {pc.spearman:.3f} "
              f"[{pc.spearman_lo:.3f}, {pc.spearman_hi:.3f}]")

    # ---------------- (c) re-planning control
    for key, lab, csv, col, sec, mdcol, _ in CTRL:
        d = pd.read_csv(RPL / csv)
        r = d[d.scope == "pooled"].iloc[0]
        mrow = md_table_with_iv(MD["replan"], sec, "pooled")
        close(round(r[col], 3), float(mrow[mdcol]), 0.0006, f"{key}")
        lo, hi = iv(mrow[f"{mdcol} [init]"])
        close(round(r[f"{col}_init_lo"], 3), lo, 0.0006, f"{key} lo")
        close(round(r[f"{col}_init_hi"], 3), hi, 0.0006, f"{key} hi")
        rows.append(dict(panel="c", stat=key, label=lab, policy="SmolVLA", value=100 * r[col],
                         lo=100 * r[f"{col}_init_lo"], hi=100 * r[f"{col}_init_hi"], n_inits=int(r.scenes),
                         source=f"replan/{csv} scope=pooled {col}"))

    v = pd.DataFrame(rows)
    show = v.copy()
    for col in ["value", "lo", "hi", "x", "y", "success_rate_pct"]:
        show[col] = show[col].round(4)
    print(show[show.stat != "scenes at (x, y)"].drop(columns=["x", "y", "source"]).to_string(index=False))
    print("every plotted value equals the summaries (P3, P4b, A1, P2 of rep_pi05 / rep_pi0 / rep; S2, S4 of replan)")
    C.save_values(show, NAME)

    # ================= plot
    C.setup_style()
    fig = plt.figure(figsize=(7.0, 6.3))
    gtop = fig.add_gridspec(2, 2, width_ratios=[1.25, 1.0], height_ratios=[1.25, 3.6], hspace=0.38, wspace=1.05,
                            left=0.2, right=0.965, top=0.955, bottom=0.535)
    ax_top, ax = fig.add_subplot(gtop[0, 0]), fig.add_subplot(gtop[1, 0])
    cx = fig.add_subplot(gtop[:, 1])
    gbot = fig.add_gridspec(1, 2, wspace=0.42, left=0.105, right=0.87, top=0.355, bottom=0.075)
    bxs = [fig.add_subplot(gbot[0, 0]), fig.add_subplot(gbot[0, 1])]
    A = v[v.panel == "a"]
    off = {"SmolVLA": 0.25, "pi0.5": 0.0, "pi0": -0.25}

    def dots(axis, d, ypos, dx_txt):
        for pol in POLS:
            r = d[d.policy == pol].iloc[0]
            y = ypos + off[pol]
            axis.errorbar([r.value], [y], xerr=[[r.value - r.lo], [r.hi - r.value]], ls="none", color=POL_COL[pol],
                          marker=POL_MK[pol], ms=3.4, elinewidth=0.9, capsize=1.4, zorder=4)
            axis.text(r.hi + dx_txt, y, f"{r.value:.1f}", va="center", ha="left", fontsize=5.3, color=POL_COL[pol])

    top = A[A.stat == "icc_pair_pooled x100"]
    dots(ax_top, top, 0, 0.9)
    ax_top.set_ylim(-0.5, 0.5)
    ax_top.set_yticks([0])
    ax_top.set_yticklabels(["Within-task outcome correlation\namong replicates (ICC × 100)"])
    ax_top.set_xlim(min(0, top.lo.min() - 3), max(65, top.hi.max() + 8))
    ax_top.grid(axis="y", visible=False)
    ax_top.tick_params(axis="x", labelsize=6.0, pad=1.5)
    ax_top.set_title("a  Level table (own scale for the correlation)", loc="left", x=-0.6)

    ys = np.arange(len(P3_ROWS))[::-1].astype(float)
    ax.axvline(50, color=C.INK2, ls=(0, (1, 1.5)), lw=0.9, zorder=1)
    for (stat, _), yv in zip(P3_ROWS, ys):
        dots(ax, A[A.stat == stat], yv, 0.8)
    ax.set_yticks(ys)
    ax.set_yticklabels([lab for _, lab in P3_ROWS])
    ax.set_ylim(ys.min() - 0.55, ys.max() + 0.55)
    bot = A[A.stat != "icc_pair_pooled x100"]
    ax.set_xlim(min(45, bot.lo.min() - 2), max(85, bot.hi.max() + 6))
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("AUROC or share (× 100)")
    hs = [Line2D([], [], color=POL_COL[p], marker=POL_MK[p], ms=3.4, lw=0.9,
                 label=f"{POL_NAME[p]}: {n_eps[p]:,} episodes, success {succ[p]:.0f} % here / {PUBLISHED[p]} published")
          for p in POLS]
    hs.append(Line2D([], [], color=C.INK2, ls=(0, (1, 1.5)), lw=0.9, label="Chance (50)"))
    ax.legend(handles=hs, loc="upper left", bbox_to_anchor=(-0.62, -0.2), frameon=False, fontsize=5.8, ncol=1,
              handlelength=1.8, labelspacing=0.35)

    # (c) re-planning control
    Cc = v[v.panel == "c"]
    yc = np.arange(len(CTRL))[::-1].astype(float)
    for (key, lab, *_, filled), y in zip(CTRL, yc):
        r = Cc[Cc.stat == key].iloc[0]
        cx.errorbar([r.value], [y], xerr=[[r.value - r.lo], [r.hi - r.value]], ls="none", color=C.INK, marker="o",
                    ms=3.6, mfc=C.INK if filled else "white", mec=C.INK, mew=0.9, elinewidth=0.9, capsize=1.4,
                    zorder=4)
        cx.text(r.hi + 1.0, y, f"{r.value:.1f}", va="center", ha="left", fontsize=5.3, color=C.INK)
    cx.axhline((yc[2] + yc[3]) / 2, color="#DDDDDD", lw=0.6)
    for pol in ["pi0.5", "pi0"]:
        r = top[top.policy == pol].iloc[0]
        cx.axvline(r.value, color=POL_COL[pol], ls=(0, (1, 1.5)), lw=1.0, zorder=1)
        right = r.value >= top.value.median()
        cx.text(r.value + (0.8 if right else -0.8), yc.max() + 0.75, f"{POL_NAME[pol]}\n{r.value:.1f}",
                ha="left" if right else "right", va="center", fontsize=5.4, color=POL_COL[pol])
    cx.set_yticks(yc)
    cx.set_yticklabels([lab for _, lab, *_ in CTRL], fontsize=6.0)
    cx.set_ylim(yc.min() - 0.6, yc.max() + 1.35)
    cx.set_xlim(0, 65)
    cx.grid(axis="y", visible=False)
    cx.set_xlabel("Within-task outcome correlation (ICC × 100)")
    cx.set_title("c  Re-planning control (SmolVLA, 500 scenes)", loc="left", x=-1.05)

    # (b) bubbles
    k = 1.5
    mx = max(int(b["g"].n.max()) for b in bub.values())
    for bx, pol in zip(bxs, ["pi0.5", "pi0"]):
        b = bub[pol]
        g, pc, cells = b["g"], b["pc"], b["cells"]
        bx.scatter(g.xr, g.yr, s=k * g.n, color=POL_COL[pol], alpha=0.55, lw=0.5, edgecolor=C.INK2, zorder=3)
        bx.set_xlim(-0.08, 1.08)
        bx.set_ylim(-0.16, 1.16)
        bx.set_xticks(np.linspace(0, 1, 6))
        bx.set_yticks(np.linspace(0, 1, 5))
        nsm = sorted(cells.n_smolvla.unique())
        npl = sorted(cells[b["ycol"]].unique())
        rng = lambda n: " or ".join(map(str, n)) if len(n) <= 2 else f"{min(n)}-{max(n)}"  # noqa: E731
        bx.set_xlabel(f"SmolVLA failure fraction of the scene\n({rng(nsm)} exact replicates)")
        bx.set_ylabel(f"{POL_NAME[pol]} failure fraction\n({rng(npl)} replicates)")
        bx.text(0.03, 0.5, f"within-task Spearman\n{pc.spearman:.2f} [{pc.spearman_lo:.2f}, {pc.spearman_hi:.2f}]",
                transform=bx.transAxes, ha="left", va="center", fontsize=6.0, color=C.INK,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.0), zorder=5)
    bxs[0].set_title("b  Are the same scenes hard for SmolVLA and the other policy?", loc="left", x=-0.25)
    refs = sorted({r for r in [1, int(round(mx / 4)), int(round(mx / 2)), mx] if r >= 1})
    hs = [plt.scatter([], [], s=k * r, color=C.NEUTRAL, alpha=0.55, lw=0.5, edgecolor=C.INK2, label=str(r))
          for r in refs]
    bxs[1].legend(handles=hs, title="scenes", loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=False,
                  fontsize=5.6, title_fontsize=5.8, labelspacing=2.3, handletextpad=1.0, borderpad=0.4)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
