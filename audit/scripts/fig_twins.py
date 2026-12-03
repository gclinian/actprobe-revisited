"""Fig. 10: twin rollouts (own LIBERO campaign, setting all40 = 40 tasks, 2000 twin pairs from identical init states).

Left : T1 at-risk (AUROC on discordant twin pairs: one failure, one success from the same initial state, both still
       running at the window) by window for STAC-Single (stac_single = cumulative TCE), ActProbe (full) and SAFE-MLP
       (safe_mlp). STAC-Single: point and 95 % pair-bootstrap interval (shaded band; pair_lo / pair_hi, over twin
       pairs, stratified by outcome pattern). Probes (trained on all 40 tasks): mean over training seeds 0-2 with
       +- 1 sd (ddof = 1) over the seeds as error bars. Annotation = number of at-risk discordant twin pairs
       (n_disc_atrisk) per window (identical for every detector, asserted).
Right: q = 0.25, detectors STAC-Single, ActProbe, action-only (feat_only), SAFE-MLP, SAFE-LSTM, first-call hidden
       state (hs0_logreg); T1 at-risk (filled bar) and T2 (fw) (light bar; the same failures against same-task
       successes from OTHER initial states, each failure weighted once) side by side. Deterministic detectors: bar =
       value, error bar = its pair-bootstrap interval. Probes: bar = SEED MEAN (seeds 0-2); error bar = pair-bootstrap
       interval of the SEED ENSEMBLE (the bootstrap file holds intervals for the ensemble only), drawn around the
       ensemble point, which is marked by a short black tick.
Window q: score = running max over the first ceil(q T_g) calls, T_g = the suite's step limit in calls
(scripts/ownaudit_lib.py); at risk = episode still running at that call.
Only rows present in the csv files are plotted (a missing row is reported and skipped).

Inputs : results/own/twins.csv (points per seed / ensemble / deterministic, counts), results/own/twins_bootstrap.csv
         (pair intervals; seed = det or ens); both written by scripts/ownaudit_twins.py, tables in results/own/twins.md
         (section "all40")
Outputs: paper/figures/fig10_twins.{pdf,png}, paper/figures/data/fig10_twins_values.csv
Run    : source env.sh && python -B scripts/fig_twins.py
"""
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import fig_common as C

NAME = "fig10_twins"
SETTING = "all40"
WINDOWS = ["first_call", "q005", "q010", "q015", "q025", "q035", "q050"]
WLABEL = {"first_call": "first\ncall", "q005": "0.05", "q010": "0.10", "q015": "0.15", "q025": "0.25",
          "q035": "0.35", "q050": "0.50"}
PROBES = {"full", "feat_only", "lang_only", "safe_mlp", "safe_lstm"}
LEFT = ["stac_single", "full", "safe_mlp"]
RIGHT = ["stac_single", "full", "feat_only", "safe_mlp", "safe_lstm", "hs0_logreg"]
DNAME = {"stac_single": "STAC-\nSingle", "full": "ActProbe", "feat_only": "Action-\nonly", "safe_mlp": "SAFE-\nMLP",
         "safe_lstm": "SAFE-\nLSTM", "hs0_logreg": "First-call\nhidden state"}
LNAME = {"stac_single": "STAC-Single", "full": "ActProbe (seed mean ± sd)", "safe_mlp": "SAFE-MLP (seed mean ± sd)"}
STATS = ["T1_atrisk", "T2_fw"]
LAB = {"T1_atrisk": "T1: discordant twin pairs (at risk), filled",
       "T2_fw": "T2: same failures vs other initial states, light"}
SEEDS = ["0", "1", "2"]


def lighten(hexcol, f=0.6):
    c = np.array(mcolors.to_rgb(hexcol))
    return tuple(c + (1 - c) * f)


def main():
    C.setup_style()
    tw = pd.read_csv(C.RUN / "results" / "own" / "twins.csv", dtype={"seed": str})
    bs = pd.read_csv(C.RUN / "results" / "own" / "twins_bootstrap.csv", dtype={"seed": str})
    tw, bs = tw[tw.setting == SETTING], bs[bs.setting == SETTING]
    rows = []

    def get(det, w, stat):
        r = tw[(tw.detector == det) & (tw.window == w)]
        b = bs[(bs.detector == det) & (bs.window == w) & (bs.stat == stat)]
        out = dict(detector=det, window=w, stat=stat)
        if det in PROBES:
            rs = r[r.seed.isin(SEEDS)]
            re_ = r[r.seed == "ens"]
            b = b[b.seed == "ens"]
            if len(rs) != 3 or len(re_) != 1 or len(b) != 1:
                print(f"MISSING: {det} {w} {stat} (seed rows {len(rs)}, ens rows {len(re_)}, ens bootstrap rows "
                      f"{len(b)}) -> not plotted")
                return None
            re_, b = re_.iloc[0], b.iloc[0]
            assert abs(re_[stat] - b.point) < 1e-9, (det, w, stat, re_[stat], b.point)
            assert rs.n_disc_atrisk.nunique() == 1 and int(rs.n_disc_atrisk.iloc[0]) == int(re_.n_disc_atrisk)
            out.update(kind="probe", point=100 * rs[stat].mean(), sd=100 * rs[stat].std(ddof=1),
                       seed0=100 * rs[rs.seed == "0"][stat].iloc[0], seed1=100 * rs[rs.seed == "1"][stat].iloc[0],
                       seed2=100 * rs[rs.seed == "2"][stat].iloc[0], ens_point=100 * re_[stat],
                       interval_of="ensemble", pair_lo=100 * b.pair_lo, pair_hi=100 * b.pair_hi,
                       n_disc_atrisk=int(re_.n_disc_atrisk), n_T2_failures=int(re_.n_T2_failures),
                       n_T2_pw=re_.n_T2_pw, n_boot=int(b.pair_n))
        else:
            r = r[r.seed == "det"]
            b = b[b.seed == "det"]
            if len(r) != 1 or len(b) != 1:
                print(f"MISSING: {det} {w} {stat} (twins rows {len(r)}, bootstrap rows {len(b)}) -> not plotted")
                return None
            r, b = r.iloc[0], b.iloc[0]
            assert abs(r[stat] - b.point) < 1e-9, (det, w, stat, r[stat], b.point)
            out.update(kind="deterministic", point=100 * r[stat], sd=np.nan, seed0=np.nan, seed1=np.nan,
                       seed2=np.nan, ens_point=np.nan, interval_of="value", pair_lo=100 * b.pair_lo,
                       pair_hi=100 * b.pair_hi, n_disc_atrisk=int(r.n_disc_atrisk),
                       n_T2_failures=int(r.n_T2_failures), n_T2_pw=r.n_T2_pw, n_boot=int(b.pair_n))
        return out

    for det in LEFT:
        for w in WINDOWS:
            x = get(det, w, "T1_atrisk")
            if x:
                rows.append(dict(panel="left", **x))
    for det in RIGHT:
        for st in STATS:
            x = get(det, "q025", st)
            if x:
                rows.append(dict(panel="right", **x))
    v = pd.DataFrame(rows)
    # the at-risk pair count per window is the same for every detector
    for w, g in v[v.panel == "left"].groupby("window"):
        assert g.n_disc_atrisk.nunique() == 1, (w, g.n_disc_atrisk.unique())
    show = v.copy()
    for c in ["point", "sd", "seed0", "seed1", "seed2", "ens_point", "pair_lo", "pair_hi"]:
        show[c] = show[c].round(2)
    print(show.to_string(index=False))
    C.save_values(show, NAME)

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.0, 2.9), gridspec_kw=dict(width_ratios=[1.0, 1.25]))
    L = v[v.panel == "left"]
    xs = np.arange(len(WINDOWS))
    off = {"stac_single": 0.0, "full": -0.13, "safe_mlp": 0.13}
    for det in LEFT:
        s = L[L.detector == det].set_index("window").reindex(WINDOWS)
        col = C.DET_COLOR[det]
        if det == "stac_single":
            ax.fill_between(xs, s.pair_lo, s.pair_hi, color=col, alpha=0.16, lw=0, zorder=1)
            ax.plot(xs, s.point, color=col, marker=C.DET_MARKER[det], ms=3.6, lw=1.3, zorder=4)
        else:
            ax.errorbar(xs + off[det], s.point, yerr=s.sd, color=col, marker=C.DET_MARKER[det], ms=3.4, lw=1.1,
                        elinewidth=0.8, capsize=1.4, zorder=3)
    ax.axhline(50, color=C.INK2, ls=(0, (1, 2)), lw=0.8, zorder=1)
    n = L[L.detector == "stac_single"].set_index("window").reindex(WINDOWS).n_disc_atrisk
    for xi, ni in zip(xs, n):
        if not np.isnan(ni):
            ax.text(xi, 92.0, f"{int(ni)}", ha="center", va="bottom", fontsize=5.8, color=C.INK2)
    ax.text(-0.45, 96.8, "at-risk discordant twin pairs:", ha="left", va="bottom", fontsize=5.8, color=C.INK2)
    ax.set_xticks(xs)
    ax.set_xticklabels([WLABEL[w] for w in WINDOWS])
    ax.set_xlim(-0.5, len(WINDOWS) - 0.5)
    ax.set_ylim(40, 101)
    ax.set_xlabel("Window q (fraction of the suite's step limit)")
    ax.set_ylabel("T1 AUROC (× 100)")
    ax.set_title("a  T1 (discordant twin pairs) by window", loc="left", fontsize=7.5)
    lh = [Line2D([], [], color=C.DET_COLOR[d], marker=C.DET_MARKER[d], ms=3.4, lw=1.2, label=LNAME[d]) for d in LEFT]
    ax.legend(handles=lh, loc="lower right", frameon=False, fontsize=5.8, handlelength=1.8, borderaxespad=0.3)

    R = v[v.panel == "right"]
    xb = np.arange(len(RIGHT))
    W = 0.38
    for k, st in enumerate(STATS):
        s = R[R.stat == st].set_index("detector").reindex(RIGHT)
        dx = (k - 0.5) * (W + 0.02)
        cols = [C.DET_COLOR[d] if st == "T1_atrisk" else lighten(C.DET_COLOR[d], 0.6) for d in RIGHT]
        bx.bar(xb + dx, s.point - 50, bottom=50, width=W, color=cols, lw=0, zorder=2)
        bx.errorbar(xb + dx, (s.pair_lo + s.pair_hi) / 2, yerr=(s.pair_hi - s.pair_lo) / 2, fmt="none",
                    ecolor=C.INK, elinewidth=0.8, capsize=1.6, zorder=3)
        pr = s[s.kind == "probe"]
        bx.plot(xb[[RIGHT.index(d) for d in pr.index]] + dx, pr.ens_point, ls="none", marker="_", ms=5.5, mew=1.1,
                color=C.INK, zorder=4)
    bx.axhline(50, color=C.INK2, lw=0.8, zorder=1)
    bx.set_xticks(xb)
    bx.set_xticklabels([DNAME[d] for d in RIGHT], fontsize=6.0)
    bx.set_ylim(40, 101)
    bx.set_xlim(-0.6, len(RIGHT) - 0.4)
    bx.set_ylabel("AUROC (× 100)")
    bx.grid(axis="x", visible=False)
    n25 = int(R[(R.detector == "stac_single") & (R.stat == "T1_atrisk")].n_disc_atrisk.iloc[0])
    n2 = int(R[(R.detector == "stac_single") & (R.stat == "T2_fw")].n_T2_failures.iloc[0])
    bx.set_title(f"b  q = 0.25 ({n25} at-risk twin pairs; T2: {n2} failures)", loc="left", fontsize=7.5)

    hs = [Patch(color=C.NEUTRAL, label=LAB["T1_atrisk"]), Patch(color=lighten(C.NEUTRAL, 0.6), label=LAB["T2_fw"]),
          Line2D([], [], ls="none", marker="_", ms=5.5, mew=1.1, color=C.INK,
                 label="probes: seed-ensemble point (bar = seed mean)")]
    fig.legend(handles=hs, loc="lower center", ncol=3, frameon=False, fontsize=6.0, bbox_to_anchor=(0.62, -0.01),
               handlelength=1.4, columnspacing=1.0)
    fig.subplots_adjust(left=0.065, right=0.995, top=0.91, bottom=0.25, wspace=0.2)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
