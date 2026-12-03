"""Fig. 17: learning curves of the pre-execution failure predictors (SmolVLA + LIBERO-10, [exp-C5],
scripts/pre_curve.py -> results/pre_curve/).

(a) Curve N: number of training scenes per task n in {5, 10, 20, 30, 40}, all replicates of the chosen scenes.
(b) Curve R: replicates per training scene r in {1, 2, 3, 5, all (5-6)}, all 40 training scenes; open markers at the
    left = the pipeline's signal a (seed-0 replicate only, r = 1).
y = same-task AUROC (%) on the held-out scenes of results/pre section 1, mean over 5 fold seeds x draws; band = 95 %
[init] bootstrap interval of M3+plan only. Dashed line: replicate reference (one other rollout of the same scene,
results/rep/A2_reference_auroc.csv row E_m1); dotted: 50 (chance).
Further horizontal references (added after the outside review, round 5): the campaign-4 episode of the scene displaced
by 3 mm / 10 mm scored by the failure fraction of m = 1 or m = 4 exact replicates of the ORIGINAL scene (seeds 2-5),
results/perturb/S4_replicate_reference.csv (rows level '3 mm' / '10 mm', m = 1 / 4), checked against the C7 table of
results/review_controls/summary.md and the S4 table of results/perturb/summary.md. All reference lines pair episodes
over the whole task (all same-task pairs); the predictor curves pair inside task x outer test fold.
Inner-CV curve (black): per (fold seed, outer fold, configuration) the model among M1, M2, M3, M3+plan with the highest
inner-CV AUROC (results/review_controls/C7_inner_cv_curve.csv, model == 'CV4'), checked against the C7 learning-curve
table of results/review_controls/summary.md; its M3 rows are checked against points.csv (reproduction).
x positions = log2 of n / r (categorical labels); 'all' and 'seed 0' are placed off the log scale.

Every plotted number is read from results/pre_curve/points.csv and checked against the tables of
results/pre_curve/summary.md (sections 1 and 2, rounded as printed); the script stops on a mismatch.
Outputs: paper/figures/fig17_pre_curve.{pdf,png}, paper/figures/data/fig17_pre_curve_values.csv
Run    : source env.sh && python -B scripts/fig_pre_curve.py
"""
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import fig_common as C

RC = C.RUN / "results" / "review_controls"
REFS = [  # S4 level, m, label, colour, linestyle
    ("3 mm", 4, "4 replicates, scene displaced 3 mm", "#7A7A7A", (0, (5, 1.5, 1, 1.5))),
    ("10 mm", 4, "4 replicates, scene displaced 10 mm", "#A8A8A8", (0, (5, 1.5, 1, 1.5))),
    ("3 mm", 1, "1 replicate, scene displaced 3 mm", "#7A7A7A", (0, (3, 1.5))),
    ("10 mm", 1, "1 replicate, scene displaced 10 mm", "#A8A8A8", (0, (3, 1.5))),
]
CV_COLOR = C.INK
CV_MARKER = "P"

NAME = "fig17_pre_curve"
SRC = C.RUN / "results" / "pre_curve"
MODELS = ["M1", "M2", "M3", "M3+plan"]
LABEL = {"M1": "M1 k-NN, F-pose", "M2": "M2 logistic regression, F-pose", "M3": "M3 RBF kernel ridge, F-pose",
         "M3+plan": "M3+plan RBF kernel ridge, F-pose + F-plan"}
COLOR = {"M1": "#56B4E9", "M2": "#CC79A7", "M3": "#009E73", "M3+plan": "#0072B2"}   # Okabe-Ito
MARKER = {"M1": "s", "M2": "D", "M3": "^", "M3+plan": "o"}
XN = [("5", np.log2(5)), ("10", np.log2(10)), ("20", np.log2(20)), ("30", np.log2(30)), ("40", np.log2(40))]
XR = [("1", 0.0), ("2", 1.0), ("3", np.log2(3)), ("5", np.log2(5)), ("all", np.log2(5) + 0.6)]
X_SEED0 = -0.6
SEED0_OFF = {"M1": -0.2, "M2": -0.1, "M3": 0.0, "M3+plan": 0.1, "CV4": 0.2}   # horizontal jitter (no overlap)


def check_summary(P):
    md = (SRC / "summary.md").read_text()
    for sec, curve, xs in [("## 1.", "N", ["5", "10", "20", "30", "40"]),
                           ("## 2.", "R", ["seed0", "1", "2", "3", "5", "all"])]:
        block = md.split(sec, 1)[1].split("\n## ", 1)[0]
        for m in MODELS:
            line = [ln for ln in block.splitlines() if ln.startswith(f"| {m} |")]
            assert len(line) == 1, (sec, m)
            cells = [c.strip() for c in line[0].strip("|").split("|")][1:]
            assert len(cells) == len(xs)
            for x, c in zip(xs, cells):
                r = P[(P.curve == curve) & (P.x == x) & (P.model == m)].iloc[0]
                pt = re.search(r"\*\*([\d.]+)\*\*", c).group(1)
                lo, hi = re.search(r"\[([\d.]+), ([\d.]+)\]", c).groups()
                assert (f"{r.auroc:.1f}", f"{r.init_lo:.1f}", f"{r.init_hi:.1f}") == (pt, lo, hi), (curve, x, m, c)


def load_refs():
    """S4 replicate references at 3 / 10 mm, checked against review_controls C7 and perturb S4 tables."""
    s4 = pd.read_csv(C.RUN / "results" / "perturb" / "S4_replicate_reference.csv")
    rc = (RC / "summary.md").read_text().split("## C7.", 1)[1].split("\n## ", 1)[0].splitlines()
    pm = (C.RUN / "results" / "perturb" / "summary.md").read_text().split("## S4.", 1)[1].split("\n## ", 1)[0]
    out = []
    for lev, m, lab, col, ls in REFS:
        r = s4[(s4.level == lev) & (s4.m == m)]
        assert len(r) == 1, (lev, m)
        r = r.iloc[0]
        pt, lo, hi = 100 * r.auroc, 100 * r.init_lo, 100 * r.init_hi
        cell = f"{pt:.1f} [{lo:.1f}, {hi:.1f}]"
        (line,) = [l for l in rc if l.startswith(f"| {lev} |")]
        cells = [c.strip() for c in line.strip("|").split("|")]
        assert cells[1 if m == 1 else 2] == cell, (lev, m, cells, cell)
        assert f"| {lev} | {m} | {int(r.scenes)} | {int(r.n_pairs)} | {pt:.1f} | [{lo:.1f}, {hi:.1f}] |" in pm, (lev, m)
        out.append(dict(level=lev, m=m, label=lab, color=col, ls=ls, auroc=pt, init_lo=lo, init_hi=hi,
                        n_pairs=int(r.n_pairs)))
    return out


def load_cv(P):
    """Inner-CV choice among the four curve models (C7); checked against review_controls/summary.md C7."""
    cv = pd.read_csv(RC / "C7_inner_cv_curve.csv", dtype={"x": str})
    for _, r in cv[cv.model == "M3"].iterrows():  # reproduction rows equal points.csv
        p = P[(P.curve == r.curve) & (P.x == r.x) & (P.model == "M3")]
        if len(p):
            assert abs(p.iloc[0].auroc - r.auroc) < 1e-9, (r.curve, r.x)
    sec = (RC / "summary.md").read_text().split("**Learning curve of the inner-CV choice.**", 1)[1]
    sec = sec.split("**Reading.**", 1)[0]
    cv = cv[cv.model == "CV4"]
    n = 0
    for _, r in cv.iterrows():
        cell = f"| {r.curve} | {r.x} | {r.auroc:.1f} [{r.init_lo:.1f}, {r.init_hi:.1f}] |"
        assert cell in sec, cell
        n += 1
    print(f"inner-CV curve: {n} points equal the C7 table of results/review_controls/summary.md")
    return cv


def main():
    P = pd.read_csv(SRC / "points.csv", dtype={"x": str})
    check_summary(P)
    refs = load_refs()
    cv = load_cv(P)
    ref = pd.read_csv(C.RUN / "results" / "rep" / "A2_reference_auroc.csv").set_index("score")
    ref74 = 100 * float(ref.loc["E_m1", "auroc"])
    assert f"{ref74:.1f}" == "74.0", ref74
    C.setup_style()
    vals = []
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.2), sharey=True)
    for ax, curve, xs, title in [(axes[0], "N", XN, "(a) Training scenes per task (all replicates)"),
                                 (axes[1], "R", XR, "(b) Replicates per training scene (40 scenes)")]:
        for m in MODELS:
            sub = [P[(P.curve == curve) & (P.x == x) & (P.model == m)].iloc[0] for x, _ in xs]
            xp = np.array([p for _, p in xs])
            y = np.array([r.auroc for r in sub])
            lo, hi = np.array([r.init_lo for r in sub]), np.array([r.init_hi for r in sub])
            if m == "M3+plan":
                ax.fill_between(xp, lo, hi, color=COLOR[m], alpha=0.15, lw=0, zorder=1)
            ax.plot(xp, y, color=COLOR[m], marker=MARKER[m], ms=3.6, mew=0, lw=1.2, zorder=3)
            for (x, p), r in zip(xs, sub):
                vals.append(dict(panel=curve, x_label=x, x_pos=p, model=m, auroc_pct=r.auroc, sd_draws=r.sd_draws,
                                 init_lo=r.init_lo, init_hi=r.init_hi, n_pairs=r.n_pairs, n_sets=r.n_sets))
            if curve == "R":
                r = P[(P.curve == "R") & (P.x == "seed0") & (P.model == m)].iloc[0]
                ax.plot([X_SEED0 + SEED0_OFF[m]], [r.auroc], ls="none", marker=MARKER[m], ms=3.8, mfc="white", mec=COLOR[m],
                        mew=0.9, zorder=3)
                if m == "M3+plan":
                    ax.errorbar([X_SEED0 + SEED0_OFF[m]], [r.auroc], yerr=[[r.auroc - r.init_lo], [r.init_hi - r.auroc]],
                                color=COLOR[m], alpha=0.35, lw=0.8, capsize=0, zorder=2)
                vals.append(dict(panel="R", x_label="seed0", x_pos=X_SEED0 + SEED0_OFF[m], model=m, auroc_pct=r.auroc,
                                 sd_draws=r.sd_draws, init_lo=r.init_lo, init_hi=r.init_hi, n_pairs=r.n_pairs,
                                 n_sets=r.n_sets))
        sub = [cv[(cv.curve == curve) & (cv.x == x)].iloc[0] for x, _ in xs]
        xp = np.array([p for _, p in xs])
        ax.plot(xp, [r.auroc for r in sub], color=CV_COLOR, marker=CV_MARKER, ms=4.0, mew=0, lw=1.4, zorder=5)
        for (x, p), r in zip(xs, sub):
            vals.append(dict(panel=curve, x_label=x, x_pos=p, model="inner-CV choice (CV4)", auroc_pct=r.auroc,
                             init_lo=r.init_lo, init_hi=r.init_hi, n_sets=r.n_sets, chosen=r.chosen,
                             source="results/review_controls/C7_inner_cv_curve.csv model=CV4"))
        if curve == "R":
            r = cv[(cv.curve == "R") & (cv.x == "seed0")].iloc[0]
            ax.plot([X_SEED0 + SEED0_OFF["CV4"]], [r.auroc], ls="none", marker=CV_MARKER, ms=4.2, mfc="white",
                    mec=CV_COLOR, mew=0.8, zorder=5)
            vals.append(dict(panel="R", x_label="seed0", x_pos=X_SEED0 + SEED0_OFF["CV4"],
                             model="inner-CV choice (CV4)", auroc_pct=r.auroc, init_lo=r.init_lo, init_hi=r.init_hi,
                             n_sets=r.n_sets, chosen=r.chosen,
                             source="results/review_controls/C7_inner_cv_curve.csv model=CV4"))
        for rf in refs:
            ax.axhline(rf["auroc"], color=rf["color"], ls=rf["ls"], lw=0.8, zorder=2)
        ax.axhline(ref74, color=C.INK2, ls="--", lw=0.8, zorder=2)
        ax.axhline(50, color=C.INK2, ls=":", lw=0.8, zorder=2)
        ticks = [p for _, p in xs]
        labels = [("all\n(5-6)" if x == "all" else x) for x, _ in xs]
        if curve == "R":
            ticks = [X_SEED0] + ticks
            labels = ["seed 0\n(r = 1)"] + labels
            ax.axvline((X_SEED0 + 0.0) / 2, color="#CCCCCC", lw=0.5, zorder=0)
            ax.axvline((np.log2(5) + XR[-1][1]) / 2, color="#CCCCCC", lw=0.5, ls=(0, (2, 2)), zorder=0)
        ax.set_xticks(ticks)
        ax.set_xticklabels(labels)
        ax.grid(axis="x", visible=False)
        lo_x, hi_x = min(ticks) - 0.3, max(ticks) + 0.3
        ax.set_xlim(lo_x, hi_x)
        ax.text(hi_x - 0.05, 50.5, "chance 50", fontsize=5.8, color=C.INK2, ha="right", va="bottom")
        ax.set_title(title, loc="left")
        ax.set_xlabel("n (scenes per task, log scale)" if curve == "N" else "r (replicates per scene, log scale)")
    axes[0].set_ylabel("Same-task AUROC, held-out scenes (%)")
    axes[0].set_ylim(46, 78)
    # reference labels in the right margin of panel (b)
    rx = axes[1].get_xlim()[1]
    axes[1].text(rx + 0.12, ref74, f"{ref74:.1f}  1 exact replicate of the scene", fontsize=5.8, color=C.INK2,
                 ha="left", va="center", clip_on=False)
    for rf in refs:
        axes[1].text(rx + 0.12, rf["auroc"], f"{rf['auroc']:.1f}  {rf['label']}", fontsize=5.8, color=C.INK2,
                     ha="left", va="center", clip_on=False)
    axes[1].text(rx + 0.12, 80.6, "Replicate references\n(all same-task pairs)", fontsize=5.8, color=C.INK,
                 ha="left", va="top", clip_on=False)
    hs = [Line2D([], [], color=COLOR[m], marker=MARKER[m], ms=3.6, mew=0, lw=1.2, label=LABEL[m]) for m in MODELS]
    hs[-1].set_label(LABEL["M3+plan"] + "\n(best curve, chosen after the fact)")
    hs.append(Line2D([], [], color=CV_COLOR, marker=CV_MARKER, ms=4.0, mew=0, lw=1.4,
                     label="inner-CV choice among M1, M2, M3, M3+plan\n(selected without test data)"))
    hs.append(Patch(facecolor=COLOR["M3+plan"], alpha=0.15, label="M3+plan 95 % [init] interval"))
    hs.append(Line2D([], [], ls="none", marker="o", mfc="white", mec=C.INK2, ms=3.8, label="seed-0 replicate (signal a)"))
    fig.legend(handles=hs, loc="lower center", ncol=3, frameon=False, fontsize=6.2, bbox_to_anchor=(0.45, -0.01))
    fig.subplots_adjust(left=0.07, right=0.80, top=0.92, bottom=0.39, wspace=0.08)
    V = pd.DataFrame(vals)
    V["replicate_reference_E_m1"] = ref74
    R = pd.DataFrame([dict(panel="ref", x_label="", model=f"replicate reference: {rf['label']}",
                           auroc_pct=rf["auroc"], init_lo=rf["init_lo"], init_hi=rf["init_hi"],
                           n_pairs=rf["n_pairs"], source=f"results/perturb/S4_replicate_reference.csv level={rf['level']} "
                           f"m={rf['m']} (all same-task pairs)") for rf in refs]
                     + [dict(panel="ref", x_label="", model="replicate reference: 1 exact replicate (E_m1)",
                             auroc_pct=ref74, source="results/rep/A2_reference_auroc.csv E_m1 (all same-task pairs)")])
    V = pd.concat([V, R], ignore_index=True)
    C.save_values(V, NAME)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
