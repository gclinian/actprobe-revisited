"""Fig. 7: accounting model, seen tasks. x = same-task AUROC rho of the evidence, y = pooled AUROC.

Curve  : pooled AUROC implied by the per-task failure rates p_g plus a binormal same-task evidence score of quality rho,
         combined Bayes-optimally (counts() and pooled() of scripts/acct_model.py, evaluated on a grid of rho in
         [0.50, 0.90]). Dashed line = model at rho = 0.5 (task prior alone).
Points : observed detectors at (own same-task AUROC, own pooled AUROC), seed means for probes (scores = mean) and the
         deterministic value for STAC-Single (scores = det), from results/runlevel/acct_q7.csv (columns run =
         within / atrisk / q025, paper_observed = pooled / all / q025, model = pooled(counts, max(run, 0.5))).
         Filled: ActProbe as published (full) and the four composed detectors comp_ev_{bal2,res2,bal10,res10}.
         Hollow: STAC-Single (stac_cumsum) and ActProbe, action features only (feat_only); neither uses the task
         prior, so they lie below the curve by construction.
acct_model.py executes its analysis (and writes results/accounting/) at import time, so only its imports, the
constant R and the functions counts() / pooled() are extracted with ast and executed (as scripts/rl_acct.py does).
The model value recomputed here at each point's rho is checked against the model column of acct_q7.csv.

Inputs : results/runlevel/acct_q7.csv; per-task counts via acct_model.counts() (results/audit_CV/baselines/<b>/seen_*/
         task_prior/episodes.json)
Outputs: paper/figures/fig7_accounting_model.{pdf,png}, paper/figures/data/fig7_accounting_model_values.csv
Run    : source env.sh && python -B scripts/fig_accounting_model.py
"""
import ast
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

import fig_common as C

NAME = "fig7_accounting_model"
COMP = ["comp_ev_bal2", "comp_ev_res2", "comp_ev_bal10", "comp_ev_res10"]
FILLED = ["full"] + COMP
HOLLOW = ["stac_cumsum", "feat_only"]
LABEL = {"full": "ActProbe (as published)", "stac_cumsum": "STAC-Single",
         "feat_only": "ActProbe, action features only"}
COMP_COLOR = "#E69F00"   # Okabe-Ito orange (not used by any detector in fig_common)
COMP_MARKER = "s"
GRID = np.round(np.arange(0.50, 0.9001, 0.005), 4)


def load_acct_model():
    src = (C.RUN / "scripts" / "acct_model.py").read_text()
    tree = ast.parse(src)
    keep = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))
            or (isinstance(n, ast.FunctionDef) and n.name in ("counts", "pooled"))
            or (isinstance(n, ast.Assign) and any(getattr(t, "id", None) == "R" for t in n.targets))]
    ns = {}
    os.chdir(C.RUN)  # counts() uses the relative path 'results/audit_CV/'
    exec(compile(ast.Module(body=keep, type_ignores=[]), "acct_model.py[counts,pooled]", "exec"), ns)
    return ns["counts"], ns["pooled"]


def main():
    counts, pooled = load_acct_model()
    C.setup_style()
    a = pd.read_csv(C.RUN / "results" / "runlevel" / "acct_q7.csv")
    rows, curves = [], {}
    for b in C.BENCH:
        nf, ns = counts(b)
        curves[b] = np.array([pooled(nf, ns, float(g)) for g in GRID])
        prior = pooled(nf, ns, 0.5)
        for g, y in zip(GRID, curves[b]):
            rows.append(dict(benchmark=b, kind="curve", detector="", scores="", rho=g, pooled_auroc=100 * y,
                             model_at_rho=100 * y, diff_obs_minus_model=np.nan, n_tasks=len(nf),
                             n_fail=int(nf.sum()), n_succ=int(ns.sum())))
        rows.append(dict(benchmark=b, kind="prior_line", detector="model_rho0.5", scores="", rho=0.5,
                         pooled_auroc=100 * prior, model_at_rho=100 * prior, diff_obs_minus_model=np.nan,
                         n_tasks=len(nf), n_fail=int(nf.sum()), n_succ=int(ns.sum())))
        for det in FILLED + HOLLOW:
            sc = "det" if det == "stac_cumsum" else "mean"
            r = a[(a.benchmark == b) & (a.detector == det) & (a.scores == sc)]
            if len(r) != 1:
                print(f"MISSING: {b} {det} {sc} ({len(r)} rows) -> not plotted")
                continue
            r = r.iloc[0]
            m = pooled(nf, ns, max(float(r.run), 0.5))
            assert abs(m - r.model) < 1e-9, (b, det, m, r.model)
            assert int(r.n_fail) == int(nf.sum()) and int(r.n_succ) == int(ns.sum()), (b, det)
            rows.append(dict(benchmark=b, kind="filled" if det in FILLED else "hollow", detector=det, scores=sc,
                             rho=float(r.run), pooled_auroc=100 * float(r.paper_observed), model_at_rho=100 * m,
                             diff_obs_minus_model=100 * (float(r.paper_observed) - m), n_tasks=len(nf),
                             n_fail=int(nf.sum()), n_succ=int(ns.sum())))
    v = pd.DataFrame(rows)
    show = v.copy()
    for c in ["pooled_auroc", "model_at_rho", "diff_obs_minus_model"]:
        show[c] = show[c].round(2)
    pts = show[show.kind.isin(["filled", "hollow", "prior_line"])]
    print(pts.to_string(index=False))
    f = v[v.kind == "filled"]
    print(f"max |obs - model| filled: {f.diff_obs_minus_model.abs().max():.2f} "
          f"(composed only {f[f.detector != 'full'].diff_obs_minus_model.abs().max():.2f}, "
          f"ActProbe only {f[f.detector == 'full'].diff_obs_minus_model.abs().max():.2f})")
    C.save_values(show, NAME)

    fig, axes = plt.subplots(2, 3, figsize=(7.0, 4.6), sharex=True, sharey=True)
    axes = axes.ravel()
    for ax, b in zip(axes, C.BENCH):
        x = v[(v.benchmark == b)]
        prior = x[x.kind == "prior_line"].pooled_auroc.iloc[0]
        ax.axhline(prior, color=C.DET_COLOR["task_prior"], ls=(0, (4, 2)), lw=0.9, zorder=1)
        ax.plot(100 * GRID, 100 * curves[b], color=C.INK, lw=1.3, zorder=2)
        for det in COMP:
            p = x[x.detector == det]
            ax.plot(100 * p.rho, p.pooled_auroc, ls="", marker=COMP_MARKER, ms=3.6, mfc=COMP_COLOR, mec="white",
                    mew=0.4, zorder=4)
        p = x[x.detector == "full"]
        ax.plot(100 * p.rho, p.pooled_auroc, ls="", marker=C.DET_MARKER["full"], ms=4.2, mfc=C.DET_COLOR["full"],
                mec="white", mew=0.4, zorder=5)
        for det in HOLLOW:
            p = x[x.detector == det]
            ax.plot(100 * p.rho, p.pooled_auroc, ls="", marker=C.DET_MARKER[det], ms=4.2, mfc="white",
                    mec=C.DET_COLOR[det], mew=1.0, zorder=4)
        ax.set_xlim(49, 91)
        ax.set_ylim(45, 100)
        ax.set_xticks([50, 60, 70, 80, 90])
        ax.set_title(C.BENCH_NAME[b], fontsize=7)
    for ax in axes[[0, 3]]:
        ax.set_ylabel("Pooled AUROC (× 100)")
    for ax in axes[[2, 3, 4]]:
        ax.set_xlabel("Same-task AUROC ρ (× 100)")
        ax.xaxis.set_tick_params(labelbottom=True)
    lax = axes[5]
    lax.axis("off")
    hs = [Line2D([], [], color=C.INK, lw=1.3, label="Accounting model: task prior +\nsame-task evidence of quality ρ"),
          Line2D([], [], color=C.DET_COLOR["task_prior"], ls=(0, (4, 2)), lw=0.9,
                 label="Task prior alone (model at ρ = 0.5)"),
          Line2D([], [], ls="", marker=C.DET_MARKER["full"], ms=4.2, mfc=C.DET_COLOR["full"], mec="white",
                 label=LABEL["full"]),
          Line2D([], [], ls="", marker=COMP_MARKER, ms=3.6, mfc=COMP_COLOR, mec="white",
                 label="Composed: prior + evidence (4 variants)"),
          Line2D([], [], ls="", marker=C.DET_MARKER["stac_cumsum"], ms=4.2, mfc="white",
                 mec=C.DET_COLOR["stac_cumsum"], mew=1.0, label=LABEL["stac_cumsum"] + " (no prior)"),
          Line2D([], [], ls="", marker=C.DET_MARKER["feat_only"], ms=4.2, mfc="white",
                 mec=C.DET_COLOR["feat_only"], mew=1.0, label=LABEL["feat_only"] + " (no prior)")]
    lax.legend(handles=hs, loc="upper left", bbox_to_anchor=(-0.02, 1.0), frameon=False, fontsize=6.0,
               handlelength=2.2, labelspacing=0.6)
    lax.text(0.0, 0.30, "Seen tasks, window q = 0.25. Points: x = the\ndetector's own same-task AUROC, y = its "
             "pooled\nAUROC (probes: mean over 3 seeds).",
             transform=lax.transAxes, fontsize=5.6, color=C.INK2, va="top", ha="left")
    fig.subplots_adjust(left=0.08, right=0.995, top=0.95, bottom=0.09, wspace=0.08, hspace=0.30)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
