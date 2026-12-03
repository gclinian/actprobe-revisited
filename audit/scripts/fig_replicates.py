"""Fig. 13: exact replicates of one scene (SmolVLA + LIBERO-10, 3,000 episodes, noise seeds 0-5).

(a) k = number of failures among the exact replicates of one initial state. Observed number of initial states (bars)
    against the expectation summed over the same initial states under independence (Binomial(n, task failure rate))
    and under the beta-binomial with one common correlation rho and a mean per task (joint MLE). Two groups: the 250
    initial states with n = 5 exact replicates (the five fixture-shifted tasks, seeds 0, 2-5) and the 250 with n = 6
    (the five LIVING_ROOM tasks, seeds 0-5). Rows `scope == pooled` of A1_k_distribution.csv.
(b) Replicate reference: same-task AUROC (x 100) of "failure fraction of m other exact replicates of the scene",
    m = 1..5, 95 % init-bootstrap interval (rows E_m* of A2_reference_auroc.csv); seed-1 episodes of the
    fixture-shifted scene scored by m exact replicates (rows seed1_shifted_m*, m = 1..5); beta-binomial oracle
    ceiling as a band spanning the three variants of A2_oracle_ceiling.csv; horizontal references from
    results/own/audit/summary.md section "libero_10 / seen": STAC-Single column RUN and first-call hidden state
    (hs0_logreg) column "first call same-task" (parsed from the file).
(c) Fixture shift: D1 (seed-1 rollout vs exact replicates) and DE (among exact replicates), % , rows subset == all of
    A3_fixture_shift.csv for groups shifted and control (exact); paired difference d with init-bootstrap interval.

Every plotted number is read from the csv files and checked against results/rep/summary.md (rounded as printed there).
Inputs : results/rep/{A1_k_distribution,A2_reference_auroc,A2_oracle_ceiling,A3_fixture_shift}.csv,
         results/rep/summary.md (checks), results/own/audit/summary.md (reference lines)
Outputs: paper/figures/fig13_replicates.{pdf,png}, paper/figures/data/fig13_replicates_values.csv
Run    : source env.sh && python -B scripts/fig_replicates.py
"""
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import fig_common as C

NAME = "fig13_replicates"
REP = C.RUN / "results" / "rep"
AUD_MD = C.RUN / "results" / "own" / "audit" / "summary.md"
REP_MD = (REP / "summary.md").read_text().splitlines()
SEED1_M = [1, 2, 3, 4, 5]
COL_OBS = C.NEUTRAL
COL_BIN = C.DET_COLOR["task_prior"]   # independence given the task failure rate = the task prior's world
COL_BB = C.INK
COL_REP = C.INK


def md_row(first_cell, after=None):
    """Cells of the first summary.md table row whose first cell equals first_cell (optionally after a line)."""
    start = 0 if after is None else next(i for i, l in enumerate(REP_MD) if l.startswith(after))
    for line in REP_MD[start:]:
        if line.startswith("|"):
            c = [x.strip() for x in line.strip("|").split("|")]
            if c[0] == first_cell:
                return c
    raise KeyError(first_cell)


def close(a, b, tol):
    assert abs(a - b) <= tol, (a, b)


def audit_refs():
    """STAC-Single RUN and hs0_logreg 'first call same-task' from section '## libero_10 / seen'."""
    txt = AUD_MD.read_text().splitlines()
    i = txt.index("## libero_10 / seen")
    hdr, out = None, {}
    for line in txt[i + 1:]:
        if line.startswith("## "):
            break
        if line.startswith("| detector"):
            hdr = [c.strip() for c in line.strip("|").split("|")]
            continue
        if hdr and line.startswith("|") and not line.startswith("|---"):
            c = dict(zip(hdr, [x.strip() for x in line.strip("|").split("|")]))
            out[c["detector"]] = c
        elif hdr and out and not line.startswith("|"):
            break
    return float(out["stac_single"]["RUN"]), float(out["hs0_logreg"]["first call same-task"])


def main():
    C.setup_style()
    rows = []

    # ---- (a) k distribution
    k = pd.read_csv(REP / "A1_k_distribution.csv")
    kp = k[k.scope == "pooled"].sort_values(["n_replicates", "k"])
    assert sorted(kp.n_replicates.unique()) == [5, 6], kp.n_replicates.unique()
    for n, g in kp.groupby("n_replicates"):
        assert list(g.k) == list(range(n + 1)) and g.n_inits.nunique() == 1
        assert g.observed.sum() == g.n_inits.iloc[0] == 250, (n, g.observed.sum())
        c = md_row("**pooled**", after="### k = failures") if n == 5 else None
        if n == 6:
            c = [r for r in [l for l in REP_MD if l.startswith("| **pooled** | 6 |")]][0]
            c = [x.strip() for x in c.strip("|").split("|")]
        assert c[1] == str(n), c
        obs_md = [int(x) for x in c[3].split("/")]
        bin_md = [float(x) for x in c[4].split("/")]
        bbc_md = [float(x) for x in c[6].split("/")]
        assert list(g.observed.astype(int)) == obs_md
        for a, b in zip(g.binomial, bin_md):
            close(round(a, 1), b, 0.051)
        for a, b in zip(g.betabinom_common_icc, bbc_md):
            close(round(a, 1), b, 0.051)
        for r in g.itertuples():
            rows.append(dict(panel="a", series="observed", n_replicates=n, x=r.k, value=r.observed,
                             n_inits=r.n_inits, source="A1_k_distribution.csv scope=pooled"))
            rows.append(dict(panel="a", series="binomial (task rate)", n_replicates=n, x=r.k, value=r.binomial,
                             n_inits=r.n_inits, source="A1_k_distribution.csv scope=pooled"))
            rows.append(dict(panel="a", series="beta-binomial common rho", n_replicates=n, x=r.k,
                             value=r.betabinom_common_icc, n_inits=r.n_inits,
                             source="A1_k_distribution.csv scope=pooled"))
    rho = pd.read_csv(REP / "A1_betabinom_fits.csv").rho_common
    assert rho.nunique() == 1
    rho = float(rho.iloc[0])
    close(round(rho, 3), float(re.search(r"common rho = ([0-9.]+)", "\n".join(REP_MD)).group(1)), 0.0006)

    # ---- (b) replicate reference
    a2 = pd.read_csv(REP / "A2_reference_auroc.csv")
    for m in range(1, 6):
        r = a2[a2.score == f"E_m{m}"]
        assert len(r) == 1, m
        r = r.iloc[0]
        c = md_row(f"E, m = {m}")
        close(round(100 * r.auroc, 1), float(c[5]), 0.051)
        lo, hi = [float(x) for x in c[6].strip("[]").split(",")]
        close(round(100 * r.init_lo, 1), lo, 0.051)
        close(round(100 * r.init_hi, 1), hi, 0.051)
        rows.append(dict(panel="b", series="E: m other exact replicates", x=m, value=100 * r.auroc,
                         lo=100 * r.init_lo, hi=100 * r.init_hi, n_episodes=int(r.n_episodes),
                         n_inits=int(r.n_inits), n_tasks=int(r.n_tasks_with_pairs), n_pairs=int(r.n_pairs),
                         source=f"A2_reference_auroc.csv score=E_m{m}"))
    s1rows = [l for l in REP_MD if l.startswith("| seed-1 (shifted scene) episodes |")]
    for m in SEED1_M:
        r = a2[a2.score == f"seed1_shifted_m{m}"]
        if len(r) != 1:
            print(f"MISSING: seed1_shifted_m{m} -> not plotted")
            continue
        r = r.iloc[0]
        c = [x.strip() for x in [l for l in s1rows if l.split("|")[2].strip() == str(m)][0].strip("|").split("|")]
        close(round(100 * r.auroc, 1), float(c[5]), 0.051)
        lo, hi = [float(x) for x in c[6].strip("[]").split(",")]
        close(round(100 * r.init_lo, 1), lo, 0.051)
        close(round(100 * r.init_hi, 1), hi, 0.051)
        rows.append(dict(panel="b", series="seed-1 (fixture-shifted scene) episodes, m exact replicates", x=m,
                         value=100 * r.auroc, lo=100 * r.init_lo, hi=100 * r.init_hi,
                         n_episodes=int(r.n_episodes), n_inits=int(r.n_inits), n_pairs=int(r.n_pairs),
                         source=f"A2_reference_auroc.csv score=seed1_shifted_m{m}"))
    oc = pd.read_csv(REP / "A2_oracle_ceiling.csv")
    assert len(oc) == 3
    md_oc = {"per-task beta-binomial": "- per-task beta-binomial:", "common-rho beta-binomial":
             "- common-rho beta-binomial:", "moments (task rate, pooled pairwise ICC)": "- moments (task rate"}
    for r in oc.itertuples():
        line = [l for l in REP_MD if l.startswith(md_oc[r.model])][0]
        close(round(100 * r.auroc, 1), float(re.search(r"([0-9.]+) %", line).group(1)), 0.051)
        rows.append(dict(panel="b", series=f"oracle ceiling: {r.model}", x=np.nan, value=100 * r.auroc,
                         n_pairs=int(r.pair_weight), source="A2_oracle_ceiling.csv"))
    ceil_lo, ceil_hi = 100 * oc.auroc.min(), 100 * oc.auroc.max()
    stac_run, hs0_fc = audit_refs()
    rows.append(dict(panel="b", series="STAC-Single same-task (q = 0.25), campaign 1", x=np.nan, value=stac_run,
                     source="results/own/audit/summary.md 'libero_10 / seen' stac_single RUN"))
    rows.append(dict(panel="b", series="first-call hidden state, same-task, campaign 1", x=np.nan, value=hs0_fc,
                     source="results/own/audit/summary.md 'libero_10 / seen' hs0_logreg 'first call same-task'"))

    # ---- (c) fixture shift
    a3 = pd.read_csv(REP / "A3_fixture_shift.csv")
    groups = ["shifted", "control (exact)"]
    for gname in groups:
        r = a3[(a3.group == gname) & (a3.subset == "all")]
        assert len(r) == 1
        r = r.iloc[0]
        c = [x.strip() for x in [l for l in REP_MD if l.startswith(f"| {gname} | all |")][0].strip("|").split("|")]
        close(round(100 * r.D1, 1), float(c[4]), 0.051)
        close(round(100 * r.DE, 1), float(c[5]), 0.051)
        close(round(100 * r.d, 1), float(c[6]), 0.051)
        lo, hi = [float(x) for x in c[7].strip("[]").split(",")]
        close(round(100 * r.d_init_lo, 1), lo, 0.051)
        close(round(100 * r.d_init_hi, 1), hi, 0.051)
        for s, v in [("D1", r.D1), ("DE", r.DE)]:
            rows.append(dict(panel="c", series=s, group=gname, value=100 * v, n_inits=int(r.n_inits),
                             n_tasks=int(r.n_tasks), source="A3_fixture_shift.csv subset=all"))
        rows.append(dict(panel="c", series="d = D1 - DE (points)", group=gname, value=100 * r.d,
                         lo=100 * r.d_init_lo, hi=100 * r.d_init_hi, n_inits=int(r.n_inits), n_tasks=int(r.n_tasks),
                         source="A3_fixture_shift.csv subset=all"))

    v = pd.DataFrame(rows)
    show = v.copy()
    for col in ["value", "lo", "hi"]:
        show[col] = show[col].round(3)
    print(show.to_string(index=False))
    C.save_values(show, NAME)

    # ================= plot
    fig, (ax, bx, cx) = plt.subplots(1, 3, figsize=(7.0, 2.55), gridspec_kw=dict(width_ratios=[1.55, 1.15, 0.78]))

    # (a)
    A = v[v.panel == "a"]
    W = 0.72
    xticks, xlabels, base = [], [], {5: 0, 6: 7.0}
    for n in [5, 6]:
        g = A[A.n_replicates == n]
        xs = base[n] + np.arange(n + 1)
        obs = g[g.series == "observed"].sort_values("x").value.values
        binm = g[g.series == "binomial (task rate)"].sort_values("x").value.values
        bbc = g[g.series == "beta-binomial common rho"].sort_values("x").value.values
        ax.bar(xs, obs, width=W, color=COL_OBS, lw=0, zorder=2)
        ax.plot(xs, binm, color=COL_BIN, marker="s", ms=2.8, lw=1.0, zorder=3)
        ax.plot(xs, bbc, color=COL_BB, marker="o", ms=2.8, lw=1.0, ls=(0, (3, 1.5)), mfc="white", mew=0.9, zorder=4)
        xticks += list(xs)
        xlabels += [str(i) for i in range(n + 1)]
        ax.text(base[n] + n / 2, 182, f"n = {n} replicates\n({int(g.n_inits.iloc[0])} scenes)", ha="center",
                va="top", fontsize=6.0, color=C.INK)
    ax.set_xticks(xticks)
    ax.set_xticklabels(xlabels)
    ax.set_xlim(-0.6, base[6] + 6.6)
    ax.set_ylim(0, 185)
    ax.set_xlabel("k = failures among the n exact replicates of a scene")
    ax.set_ylabel("Scenes (initial states)")
    ax.grid(axis="x", visible=False)
    ax.set_title("a  Failures per scene", loc="left")
    hs = [Patch(color=COL_OBS, label="Observed"),
          Line2D([], [], color=COL_BIN, marker="s", ms=2.8, lw=1.0, label="Binomial (task failure rate)"),
          Line2D([], [], color=COL_BB, marker="o", ms=2.8, lw=1.0, ls=(0, (3, 1.5)), mfc="white", mew=0.9,
                 label=f"Beta-binomial, common ρ = {rho:.2f}")]
    ax.legend(handles=hs, loc="upper left", bbox_to_anchor=(0.06, 0.80), frameon=False, fontsize=5.8,
              handlelength=1.8, borderaxespad=0.2)

    # (b)
    B = v[v.panel == "b"]
    bx.axhspan(ceil_lo, ceil_hi, color=C.NEUTRAL, alpha=0.35, lw=0, zorder=1)
    bx.text(0.62, ceil_hi + 0.6, f"beta-binomial ceiling {ceil_lo:.1f}-{ceil_hi:.1f}", fontsize=5.6, color=C.INK2,
            ha="left", va="bottom")
    bx.axhline(stac_run, color=C.DET_COLOR["stac_single"], ls=(0, (4, 2)), lw=0.9, zorder=1)
    bx.axhline(hs0_fc, color=C.DET_COLOR["hs0_logreg"], ls=(0, (1, 1.5)), lw=0.9, zorder=1)
    e = B[B.series.str.startswith("E:")].sort_values("x")
    full = e[e.n_tasks == 10]
    bx.errorbar(e.x - 0.06, e.value, yerr=[e.value - e.lo, e.hi - e.value], color=COL_REP, lw=1.3, marker="none",
                elinewidth=0.8, capsize=1.5, zorder=4)
    bx.plot(full.x - 0.06, full.value, ls="none", marker="o", ms=3.6, color=COL_REP, zorder=5)
    part = e[e.n_tasks != 10]
    bx.plot(part.x - 0.06, part.value, ls="none", marker="o", ms=3.6, mfc="white", mec=COL_REP, mew=0.9, zorder=5)
    s1 = B[B.series.str.startswith("seed-1")].sort_values("x")
    bx.errorbar(s1.x + 0.06, s1.value, yerr=[s1.value - s1.lo, s1.hi - s1.value], color=C.INK2, lw=1.0,
                ls=(0, (3, 1.5)), marker="s", ms=3.0, mfc="white", mec=C.INK2, mew=0.9, elinewidth=0.6, capsize=1.3,
                zorder=3)
    bx.set_xticks(range(1, 6))
    bx.set_xlim(0.55, 5.45)
    bx.set_ylim(45, 96)
    bx.set_xlabel("m = replicates used as reference")
    bx.set_ylabel("Same-task AUROC (× 100)")
    bx.set_title("b  Replicate reference", loc="left")
    bx.grid(axis="x", visible=False)
    hs = [Line2D([], [], color=COL_REP, marker="o", ms=3.4, lw=1.3,
                 label="Exact replicate, scored by m others\n(hollow: m = 5, LIVING_ROOM tasks only)"),
          Line2D([], [], color=C.INK2, marker="s", ms=3.0, lw=1.0, ls=(0, (3, 1.5)), mfc="white",
                 label="Fixture-shifted rollout (seed 1),\nscored by m exact replicates"),
          Line2D([], [], color=C.DET_COLOR["stac_single"], ls=(0, (4, 2)), lw=0.9,
                 label=f"STAC-Single, same-task, q = 0.25 ({stac_run:.1f})"),
          Line2D([], [], color=C.DET_COLOR["hs0_logreg"], ls=(0, (1, 1.5)), lw=0.9,
                 label=f"First-call hidden state ({hs0_fc:.1f})")]
    bx.legend(handles=hs, loc="upper center", bbox_to_anchor=(0.5, -0.24), frameon=False, fontsize=5.6,
              handlelength=2.2, ncol=1, labelspacing=0.3)

    # (c)
    Cc = v[v.panel == "c"]
    xs = np.arange(len(groups))
    bw = 0.34
    colD = {"D1": C.INK2, "DE": "#BDBDBD"}
    for j, s in enumerate(["D1", "DE"]):
        vals = [Cc[(Cc.group == g) & (Cc.series == s)].value.iloc[0] for g in groups]
        cx.bar(xs + (j - 0.5) * (bw + 0.02), vals, width=bw, color=colD[s], lw=0, zorder=2)
        for xi, vi in zip(xs, vals):
            cx.text(xi + (j - 0.5) * (bw + 0.02), vi + 0.4, f"{vi:.1f}", ha="center", va="bottom", fontsize=5.6,
                    color=C.INK)
    for xi, g in zip(xs, groups):
        r = Cc[(Cc.group == g) & (Cc.series.str.startswith("d ="))].iloc[0]
        top = Cc[(Cc.group == g) & Cc.series.isin(["D1", "DE"])].value.max()
        cx.text(xi, top + 2.6, f"d = {r.value:+.1f}\n[{r.lo:+.1f}, {r.hi:+.1f}]", ha="center", va="bottom",
                fontsize=5.8, color=C.INK)
    cx.set_xticks(xs)
    cx.set_xticklabels(["Fixture-\nshifted", "Control\n(exact)"], fontsize=6.0)
    cx.set_xlim(-0.6, 1.6)
    cx.set_ylim(0, 34)
    cx.set_ylabel("Outcome disagreement (%)")
    cx.grid(axis="x", visible=False)
    cx.set_title("c  Fixture shift", loc="left")
    hs = [Patch(color=colD["D1"], label="D1: seed 1 vs exact replicates"),
          Patch(color=colD["DE"], label="DE: among exact replicates")]
    cx.legend(handles=hs, loc="upper center", bbox_to_anchor=(0.5, -0.24), frameon=False, fontsize=5.6,
              handlelength=1.2, ncol=1)

    fig.subplots_adjust(left=0.07, right=0.995, top=0.92, bottom=0.2, wspace=0.34)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
