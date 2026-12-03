"""Fig. 18: scene sensitivity (campaign 4; SmolVLA + LIBERO-10, 500 scenes, noise seed 0).

Every movable object of the scene is displaced by delta (0 = plain re-run of the campaign-1 seed-0 episode).
x axis in all panels: delta on a log scale; delta = 0 sits at the left edge behind an axis break.

(a) Within-task outcome correlation (pooled pairwise ICC, A1 definition) between the level's episode and the seeds 2-5
    exact replicates of the ORIGINAL scene (S3, group == pooled, column icc_cross); reference "among the replicates
    themselves" (icc_among, per level, same rows). Error bar = interval of the difference cross - among shifted onto
    the point: [icc_cross + (icc_diff_init_lo - icc_diff), icc_cross + (icc_diff_init_hi - icc_diff)].
    The fixture-shift reference row of S3 (A3) is drawn only if it carries an ICC (today it has only D - DE).
(b) Same-task AUROC of the level's episodes scored by the failure fraction of m = 1 and m = 4 seeds 2-5 replicates of
    the original scene (S4), [init] intervals; dotted line at 50.
(c) Share of scenes whose outcome differs from the unperturbed re-run under the same noise (S2 dis_vs_level0), [init];
    band = fresh noise seed in the unperturbed scene (S2 fresh_noise_level0_vs_s2_5, [init]); delta = 0 point = the
    re-run floor, level 0 vs the campaign-1 recording (S1 row "(a) same outcome": 1 - share; equal to S2 floor_*).

Levels are NOT hard-coded: x ticks = every level listed in S0_status.csv (planned); plotted = levels that are complete
(S0: scenes >= 500 or finished == planned) and present in the panel's csv. Incomplete levels get a grey tick label.
Every plotted number is read from the csv files at run time and checked against results/perturb/summary.md (rounded
as printed there); the script stops on a mismatch.
Inputs : results/perturb/{S0_status,S1_rerun_floor,S2_same_noise,S3_different_noise,S4_replicate_reference}.csv,
         results/perturb/summary.md (checks, list of complete levels)
Outputs: paper/figures/fig18_scene_sensitivity.{pdf,png}, paper/figures/data/fig18_scene_sensitivity_values.csv
Run    : source env.sh && python -B scripts/fig_perturb.py
"""
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.transforms import blended_transform_factory

import fig_common as C

NAME = "fig18_scene_sensitivity"
PERT = C.RUN / "results" / "perturb"
MD = (PERT / "summary.md").read_text().splitlines()
MIN_SCENES = 500
COL_MAIN = C.INK
COL_M4 = C.INK2
COL_REF = C.NEUTRAL
GAP_DEC = 0.85   # distance (decades) between the delta = 0 slot and the smallest positive level


def close(a, b, tol, what=""):
    assert abs(a - b) <= tol, (what, a, b)


def label_of(um):
    um = int(round(float(um)))
    return "0 (re-run)" if um == 0 else f"{um / 1000:g} mm"


def um_of_label(s):
    s = str(s).strip()
    if s.startswith("0 (re-run)"):
        return 0
    m = re.fullmatch(r"([0-9.]+) mm", s)
    return int(round(1000 * float(m.group(1)))) if m else None


def md_table(section_prefix):
    """Rows (dicts keyed by header) of the first table after the line starting with section_prefix."""
    i = next(k for k, l in enumerate(MD) if l.startswith(section_prefix))
    hdr, rows = None, []
    for line in MD[i + 1:]:
        if line.startswith("## "):
            break
        if line.startswith("|") and hdr is None:
            line = line.replace("|dT|", "abs dT")   # S2 header has a literal |dT| inside a cell
            hdr = [c.strip() for c in line.strip().strip("|").split("|")]
            continue
        if hdr is not None:
            if line.startswith("|---"):
                continue
            if not line.startswith("|"):
                if rows:
                    break
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            d = dict(zip(hdr, cells))   # duplicate headers ([init]) keep their LAST column; use _cells by index
            d["_cells"] = cells
            rows.append(d)
    return rows


def iv(s):
    lo, hi = [float(x) for x in s.strip("[]").split(",")]
    return lo, hi


def main():
    C.setup_style()
    rows = []

    # ---------------- levels
    s0 = pd.read_csv(PERT / "S0_status.csv")
    s0 = s0[pd.to_numeric(s0.level_um, errors="coerce").notna()].copy()
    s0["um"] = s0.level_um.astype(float).round().astype(int)
    planned = sorted(s0.um.unique())
    complete = sorted(s0[(s0.scenes >= MIN_SCENES) | ((s0.planned > 0) & (s0.finished >= s0.planned))].um)
    m = re.search(r"Levels complete: ([^.]*(?:\.\d[^.]*)*)\.", "\n".join(MD))
    md_complete = sorted(um_of_label(x) for x in m.group(1).split(", ")) if m else None
    print(f"planned levels (um): {planned}")
    print(f"complete levels (um): {complete}  -> plotted: {[label_of(u) for u in complete]}")
    if md_complete != complete:
        print(f"WARNING: summary.md lists complete levels {md_complete}, S0_status.csv gives {complete}")
    for r in s0.itertuples():
        rows.append(dict(panel="status", series="scenes finished", level_um=r.um, delta_mm=r.um / 1000,
                         value=r.scenes, n=r.planned, complete=r.um in complete, source="S0_status.csv"))
    assert 0 in planned and any(u > 0 for u in planned)
    pos = [u for u in planned if u > 0]
    x_min_pos = np.log10(min(pos) / 1000)
    x0 = x_min_pos - GAP_DEC

    def xpos(um):
        return x0 if um == 0 else np.log10(um / 1000)

    # ---------------- (a) S3 ICC cross vs among
    s3 = pd.read_csv(PERT / "S3_different_noise.csv")
    md3 = {(r["level"], r["task group"]): r for r in md_table("## S3.")}
    for u in complete:
        r = s3[(s3.level.astype(str) == str(u)) & (s3.group == "pooled")]
        if len(r) != 1:
            print(f"S3: level {label_of(u)} pooled row missing -> not plotted")
            continue
        r = r.iloc[0]
        c = md3[(label_of(u), "pooled")]
        close(round(r.icc_cross, 3), float(c["ICC cross"]), 0.0006, "S3 icc_cross")
        close(round(r.icc_among, 3), float(c["ICC among s2-5"]), 0.0006, "S3 icc_among")
        close(round(r.icc_diff, 3), float(c["cross - among"]), 0.0006, "S3 icc_diff")
        # columns: level, group, scenes, D, DE, d, [init], [task], ICC cross, ICC among, cross-among, [init], [task]
        assert c["_cells"][10] == c["cross - among"]
        dlo, dhi = iv(c["_cells"][11])
        close(round(r.icc_diff_init_lo, 3), dlo, 0.0006, "S3 icc_diff_init_lo")
        close(round(r.icc_diff_init_hi, 3), dhi, 0.0006, "S3 icc_diff_init_hi")
        rows.append(dict(panel="a", series="ICC cross (level episode vs seeds 2-5 replicates)", level_um=u,
                         delta_mm=u / 1000, x_pos=xpos(u), value=r.icc_cross,
                         lo=r.icc_cross + (r.icc_diff_init_lo - r.icc_diff),
                         hi=r.icc_cross + (r.icc_diff_init_hi - r.icc_diff), n=int(r.scenes),
                         source="S3_different_noise.csv group=pooled icc_cross; bar = icc_cross + (icc_diff_init_lo/hi - icc_diff)"))
        rows.append(dict(panel="a", series="ICC among seeds 2-5", level_um=u, delta_mm=u / 1000, x_pos=xpos(u),
                         value=r.icc_among, n=int(r.scenes), source="S3_different_noise.csv group=pooled icc_among"))
        rows.append(dict(panel="a", series="cross - among", level_um=u, delta_mm=u / 1000, x_pos=xpos(u),
                         value=r.icc_diff, lo=r.icc_diff_init_lo, hi=r.icc_diff_init_hi, n=int(r.scenes),
                         source="S3_different_noise.csv group=pooled icc_diff"))
    fx = s3[s3.level.astype(str).str.contains("fixture shift") & s3.level.astype(str).str.contains("shifted")]
    fixture_icc = None
    if len(fx) == 1 and pd.notna(fx.iloc[0].icc_cross):
        fixture_icc = fx.iloc[0]
        print("S3 fixture-shift row has an ICC -> drawn in (a)")
    else:
        print("S3 fixture-shift row has no ICC (only D - DE) -> not drawn in (a)")

    # ---------------- (b) S4 replicate reference
    s4 = pd.read_csv(PERT / "S4_replicate_reference.csv")
    s4["um"] = s4.level.map(um_of_label)
    md4 = {(r["episodes scored"], r["m"]): r for r in md_table("## S4.")}
    for u in complete:
        for mm in (1, 4):
            r = s4[(s4.um == u) & (s4.m == mm)]
            if len(r) != 1:
                print(f"S4: level {label_of(u)} m = {mm} missing -> not plotted")
                continue
            r = r.iloc[0]
            c = md4[(label_of(u), str(mm))]
            close(round(100 * r.auroc, 1), float(c["AUROC %"]), 0.051, "S4 auroc")
            lo, hi = iv(c["[init]"])
            close(round(100 * r.init_lo, 1), lo, 0.051, "S4 lo")
            close(round(100 * r.init_hi, 1), hi, 0.051, "S4 hi")
            rows.append(dict(panel="b", series=f"m = {mm}", level_um=u, delta_mm=u / 1000, x_pos=xpos(u),
                             value=100 * r.auroc, lo=100 * r.init_lo, hi=100 * r.init_hi, n=int(r.n_pairs),
                             source=f"S4_replicate_reference.csv level='{r.level}' m={mm}"))

    # ---------------- (c) S2 same noise
    s2 = pd.read_csv(PERT / "S2_same_noise.csv")
    s2["um"] = s2.level_um.astype(float).round().astype(int)
    md2 = {r["level"]: r for r in md_table("## S2.")}
    s1 = pd.read_csv(PERT / "S1_rerun_floor.csv")
    a = s1[s1.stat == "(a) same outcome"].iloc[0]
    floor, floor_lo, floor_hi = 1 - a.share, 1 - a.share_init_hi, 1 - a.share_init_lo
    md1 = {r["statistic"]: r for r in md_table("## S1.")}
    close(round(100 * a.share, 1), float(md1["(a) same outcome"]["share %"]), 0.051, "S1 share")
    rows.append(dict(panel="c", series="floor: level 0 vs campaign-1 recording", level_um=0, delta_mm=0.0,
                     x_pos=x0, value=100 * floor, lo=100 * floor_lo, hi=100 * floor_hi, n=int(a.n),
                     source="S1_rerun_floor.csv '(a) same outcome': 100 * (1 - share)"))
    fresh = []
    for u in [u for u in complete if u > 0]:
        r = s2[s2.um == u]
        if len(r) != 1:
            print(f"S2: level {label_of(u)} missing -> not plotted")
            continue
        r = r.iloc[0]
        c = md2[label_of(u)]
        close(round(100 * r.dis_vs_level0, 1), float(c["disagree vs level 0 %"]), 0.051, "S2 dis")
        # columns: level, scenes, disagree vs level 0 %, [init], [task], ...
        assert c["_cells"][2] == c["disagree vs level 0 %"]
        lo, hi = iv(c["_cells"][3])
        close(round(100 * r.dis_vs_level0_init_lo, 1), lo, 0.051, "S2 dis lo")
        close(round(100 * r.dis_vs_level0_init_hi, 1), hi, 0.051, "S2 dis hi")
        close(round(100 * r.fresh_noise_level0_vs_s2_5, 1), float(c["fresh noise: level 0 vs s2-5 %"]), 0.051,
              "S2 fresh")
        close(round(100 * r.floor_level0_vs_c1, 1), float(c["floor: level 0 vs c1 %"]), 0.051, "S2 floor")
        if r.scenes == a.n:
            close(r.floor_level0_vs_c1, floor, 1e-9, "S2 floor == S1 floor")
        rows.append(dict(panel="c", series="disagree vs level-0 re-run (same noise)", level_um=u, delta_mm=u / 1000,
                         x_pos=xpos(u), value=100 * r.dis_vs_level0, lo=100 * r.dis_vs_level0_init_lo,
                         hi=100 * r.dis_vs_level0_init_hi, n=int(r.scenes),
                         source="S2_same_noise.csv dis_vs_level0"))
        rows.append(dict(panel="c", series="fresh noise: level 0 vs seeds 2-5", level_um=u, delta_mm=u / 1000,
                         x_pos=xpos(u), value=100 * r.fresh_noise_level0_vs_s2_5,
                         lo=100 * r.fresh_noise_level0_vs_s2_5_init_lo, hi=100 * r.fresh_noise_level0_vs_s2_5_init_hi,
                         n=int(r.scenes), source="S2_same_noise.csv fresh_noise_level0_vs_s2_5"))
        fresh.append((u, r.fresh_noise_level0_vs_s2_5, r.fresh_noise_level0_vs_s2_5_init_lo,
                      r.fresh_noise_level0_vs_s2_5_init_hi))

    v = pd.DataFrame(rows)
    show = v.copy()
    for col in ["value", "lo", "hi", "x_pos"]:
        show[col] = show[col].round(4)
    print(show[show.panel != "status"].to_string(index=False))
    C.save_values(show, NAME)

    # ================= plot
    fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.45))
    ticks = [xpos(u) for u in planned]
    ticklabels = ["0\n(re-run)" if u == 0 else f"{u / 1000:g}" for u in planned]
    xlim = (x0 - 0.38, np.log10(max(pos) / 1000) + 0.3)
    xb = x0 + 0.47 * GAP_DEC  # break position

    def xaxis(ax, title):
        ax.set_xticks(ticks)
        ax.set_xticklabels(ticklabels)
        for t, u in zip(ax.get_xticklabels(), planned):
            if u not in complete:
                t.set_color("#B5B5B5")
        ax.set_xlim(*xlim)
        ax.grid(axis="x", visible=False)
        ax.set_xlabel("Displacement δ (mm, log scale)")
        ax.set_title(title, loc="left")
        tr = blended_transform_factory(ax.transData, ax.transAxes)
        w = 0.07
        ax.plot([xb - w, xb + w], [0, 0], transform=tr, color="white", lw=2.5, clip_on=False, zorder=10)
        for dx in (-w, w):
            ax.plot([xb + dx - 0.045, xb + dx + 0.045], [-0.025, 0.025], transform=tr, color=C.INK2, lw=0.7,
                    clip_on=False, zorder=11)

    def line_with_break(ax, d, **kw):
        """Solid line among delta > 0, dotted across the axis break; returns nothing."""
        d = d.sort_values("x_pos")
        p = d[d.level_um > 0]
        z = d[d.level_um == 0]
        col = kw.get("color")
        # consecutive plotted levels: solid if no planned level lies between them, else thin dotted (gap)
        pu, px, pv = list(p.level_um), list(p.x_pos), list(p.value)
        for i in range(len(pu) - 1):
            gap = any(pu[i] < u < pu[i + 1] for u in planned)
            ax.plot(px[i:i + 2], pv[i:i + 2], color=col, zorder=3,
                    lw=0.8 if gap else kw.get("lw", 1.3), ls=(0, (1, 1.5)) if gap else kw.get("ls", "-"))
        if len(z) and len(p):
            ax.plot([z.x_pos.iloc[0], p.x_pos.iloc[0]], [z.value.iloc[0], p.value.iloc[0]], color=col, lw=0.8,
                    ls=(0, (1, 1.5)), zorder=3)

    # (a)
    ax = axs[0]
    A = v[v.panel == "a"]
    cr = A[A.series.str.startswith("ICC cross")].sort_values("x_pos")
    am = A[A.series == "ICC among seeds 2-5"].sort_values("x_pos")
    ax.plot(am.x_pos, am.value, color=COL_REF, lw=1.6, ls=(0, (4, 2)), zorder=2)
    line_with_break(ax, cr, color=COL_MAIN)
    ax.errorbar(cr.x_pos, cr.value, yerr=[cr.value - cr.lo, cr.hi - cr.value], ls="none", color=COL_MAIN,
                marker="o", ms=3.6, elinewidth=0.8, capsize=1.5, zorder=4)
    if fixture_icc is not None:
        ax.plot([xpos(0)], [fixture_icc.icc_cross], ls="none", marker="D", ms=3.6, mfc="white", mec=C.INK2, zorder=5)
    ax.set_ylim(min(0, cr.lo.min() - 0.03), max(0.62, cr.hi.max() + 0.04, am.value.max() + 0.06))
    # starting point = the delta = 0 re-run; the among-replicates value is a reference, not the start of the decay
    z0 = cr[cr.level_um == 0]
    if len(z0):
        ax.text(z0.x_pos.iloc[0] + 0.12, z0.value.iloc[0] - 0.035, f"{z0.value.iloc[0]:.2f}", fontsize=5.8,
                color=COL_MAIN, ha="left", va="top")
    ax.text(am.x_pos.max(), am.value.max() + 0.012, f"{am.value.mean():.2f}", fontsize=5.8, color=C.INK2,
            ha="center", va="bottom")
    ax.set_ylabel("Within-task outcome correlation (ICC)")
    xaxis(ax, "a  Does the scene's failure\n    probability survive?")
    hs = [Line2D([], [], color=COL_MAIN, marker="o", ms=3.4, lw=1.3,
                 label="Level episode vs replicates of the\noriginal scene (other noise seeds)"),
          Line2D([], [], color=COL_REF, lw=1.6, ls=(0, (4, 2)),
                 label="Reference: among those replicates\nthemselves (other noise seeds)")]
    ax.legend(handles=hs, loc="upper center", bbox_to_anchor=(0.5, -0.3), frameon=False, fontsize=5.6,
              handlelength=2.2, labelspacing=0.3)

    # (b)
    bx = axs[1]
    B = v[v.panel == "b"]
    bx.axhline(50, color=C.INK2, ls=(0, (1, 1.5)), lw=0.9, zorder=1)
    sty = {"m = 1": dict(color=COL_MAIN, marker="o", mfc=COL_MAIN, ls="-", lw=1.3, dx=-0.035),
           "m = 4": dict(color=COL_M4, marker="s", mfc="white", ls=(0, (3, 1.5)), lw=1.0, dx=0.035)}
    for s, st in sty.items():
        d = B[B.series == s].sort_values("x_pos").copy()
        d["x_pos"] = d.x_pos + st["dx"]
        line_with_break(bx, d, color=st["color"], ls=st["ls"], lw=st["lw"])
        bx.errorbar(d.x_pos, d.value, yerr=[d.value - d.lo, d.hi - d.value], ls="none", color=st["color"],
                    marker=st["marker"], ms=3.4, mfc=st["mfc"], mec=st["color"], mew=0.9, elinewidth=0.8,
                    capsize=1.5, zorder=4)
    bx.set_ylim(min(45, B.lo.min() - 2), max(92, B.hi.max() + 3))
    bx.set_ylabel("Same-task AUROC (× 100)")
    xaxis(bx, "b  Is a replicate still\n    a predictor?")
    hs = [Line2D([], [], color=COL_MAIN, marker="o", ms=3.4, lw=1.3,
                 label="Scored by m = 1 replicate of the original scene"),
          Line2D([], [], color=COL_M4, marker="s", ms=3.2, lw=1.0, ls=(0, (3, 1.5)), mfc="white",
                 label="Scored by m = 4 replicates"),
          Line2D([], [], color=C.INK2, ls=(0, (1, 1.5)), lw=0.9, label="Chance (50)")]
    bx.legend(handles=hs, loc="upper center", bbox_to_anchor=(0.5, -0.3), frameon=False, fontsize=5.6,
              handlelength=2.2, labelspacing=0.3)

    # (c)
    cx = axs[2]
    Cc = v[v.panel == "c"]
    fr = pd.DataFrame(fresh, columns=["um", "v", "lo", "hi"])
    if len(fr) and fr[["v", "lo", "hi"]].nunique().max() == 1:
        cx.axhspan(100 * fr.lo.iloc[0], 100 * fr.hi.iloc[0], color=COL_REF, alpha=0.3, lw=0, zorder=1)
        cx.axhline(100 * fr.v.iloc[0], color=COL_REF, lw=1.2, zorder=2)
    elif len(fr):   # fresh-noise reference differs between levels (different scene sets): draw it per level
        fx_ = np.array([xpos(u) for u in fr.um])
        cx.fill_between(fx_, 100 * fr.lo, 100 * fr.hi, color=COL_REF, alpha=0.3, lw=0, zorder=1)
        cx.plot(fx_, 100 * fr.v, color=COL_REF, lw=1.2, zorder=2)
    dd = Cc[Cc.series.str.startswith("disagree") | Cc.series.str.startswith("floor")].sort_values("x_pos")
    line_with_break(cx, dd, color=COL_MAIN)
    p = dd[dd.level_um > 0]
    cx.errorbar(p.x_pos, p.value, yerr=[p.value - p.lo, p.hi - p.value], ls="none", color=COL_MAIN, marker="o",
                ms=3.6, elinewidth=0.8, capsize=1.5, zorder=4)
    z = dd[dd.level_um == 0]
    eb = cx.errorbar(z.x_pos, z.value, yerr=[z.value - z.lo, z.hi - z.value], ls="none", color=COL_MAIN,
                     marker="o", ms=3.6, mfc="white", mew=0.9, elinewidth=0.8, capsize=1.5, zorder=12)
    for art in eb.lines[0:1] + tuple(eb.lines[1]) + tuple(eb.lines[2]):   # floor sits on the axis: do not clip
        art.set_clip_on(False)
    cx.set_ylim(0, max(35, Cc.hi.max() + 3))
    cx.set_ylabel("Scenes with a different outcome (%)")
    xaxis(cx, "c  Does the single outcome\n    survive (same noise)?")
    hs = [Line2D([], [], color=COL_MAIN, marker="o", ms=3.4, lw=1.3,
                 label="Displaced scene vs unperturbed re-run,\nsame noise seed"),
          Line2D([], [], color=COL_MAIN, marker="o", ms=3.4, mfc="white", mew=0.9, ls="none",
                 label="δ = 0: re-run vs original recording (floor)"),
          Patch(facecolor=COL_REF, alpha=0.5, edgecolor=COL_REF,
                label="Fresh noise seed, unperturbed scene")]
    cx.legend(handles=hs, loc="upper center", bbox_to_anchor=(0.5, -0.3), frameon=False, fontsize=5.6,
              handlelength=2.2, labelspacing=0.3)

    fig.subplots_adjust(left=0.07, right=0.995, top=0.88, bottom=0.2, wspace=0.36)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
