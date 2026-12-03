"""Fig. 11: paper metric (pooled, q = 0.25, all episodes) vs same-task metric (same-task pairs, episodes still running
at q = 0.25) per detector on our own SmolVLA + LIBERO rollouts, setting all40 (40 tasks, probes trained on all 40
tasks), seen and unseen tasks. Dumbbell plot in the style of Fig. 2 (scripts/fig_pooled_vs_runlevel.py), one row per
detector.

Inputs : results/own/audit/metrics_summary.csv (benchmark = all40, window = q025; PAPER = subset all / pooling pooled,
         RUN = subset atrisk / pooling within). Probes: column `mean` (seed mean over seeds 0-2) and `sd` (ddof = 1);
         deterministic detectors: column `value`. Every plotted number is checked against the PAPER / RUN columns of
         results/own/audit/summary.md, sections "all40 / seen" and "all40 / unseen" (rounded to 0.1).
Task prior is drawn for seen tasks only (on unseen tasks the training split holds no episode of a held-out task; the
file gives 50.0 there by construction).
Outputs: paper/figures/fig11_own_levels.{pdf,png}, paper/figures/data/fig11_own_levels_values.csv
Run    : source env.sh && python -B scripts/fig_own_levels.py
"""
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

import fig_common as C

NAME = "fig11_own_levels"
AUD = C.RUN / "results" / "own" / "audit"
BENCH = "all40"
DETS = ["task_prior", "lang_only", "full", "feat_only", "safe_mlp", "safe_lstm", "stac_single", "samp_var_cum",
        "hs0_logreg"]
LABEL = {"task_prior": "Task prior (seen only)", "lang_only": "ActProbe, instruction only", "full": "ActProbe",
         "feat_only": "ActProbe, action features only", "safe_mlp": "SAFE-MLP", "safe_lstm": "SAFE-LSTM",
         "stac_single": "STAC-Single", "samp_var_cum": "Cumulated sample variance",
         "hs0_logreg": "First-call hidden state"}
PROBES = {"full", "feat_only", "lang_only", "safe_mlp", "safe_lstm"}
DY = 0.13  # paper metric drawn slightly above the row, same-task slightly below (as Fig. 2 offsets in x)


def md_table(prot):
    """PAPER / RUN columns of the first table of section '## all40 / <prot>' in summary.md (strings)."""
    txt = (AUD / "summary.md").read_text().splitlines()
    i = txt.index(f"## {BENCH} / {prot}")
    out = {}
    for line in txt[i + 1:]:
        if line.startswith("## "):
            break
        if line.startswith("| detector"):
            hdr = [c.strip() for c in line.strip("|").split("|")]
            assert hdr[1] == "PAPER" and hdr[2] == "RUN", hdr
            continue
        if out and not line.startswith("|"):
            break
        if line.startswith("|") and not line.startswith("|---"):
            c = [x.strip() for x in line.strip("|").split("|")]
            out[c[0]] = (c[1], c[2])
    return out


def lead_number(s):
    m = re.match(r"\s*([0-9.]+)", s)
    return float(m.group(1)) if m else np.nan


def main():
    C.setup_style()
    d = pd.read_csv(AUD / "metrics_summary.csv")
    d = d[(d.benchmark == BENCH) & (d.window == "q025")]
    rows = []
    for prot in ["seen", "unseen"]:
        md = md_table(prot)
        for det in DETS:
            if det == "task_prior" and prot == "unseen":
                continue
            rec = dict(protocol=prot, detector=det)
            for lab, sub, pool in [("paper", "all", "pooled"), ("run", "atrisk", "within")]:
                r = d[(d.protocol == prot) & (d.detector == det) & (d.subset == sub) & (d.pooling == pool)]
                if len(r) != 1:
                    print(f"MISSING: {prot} {det} {lab} ({len(r)} rows) -> not plotted")
                    rec[lab] = np.nan
                    continue
                r = r.iloc[0]
                if det in PROBES:
                    assert int(r.n_seeds) == 3 and bool(r.complete), (prot, det, lab, r.n_seeds, r.complete)
                    rec[lab], rec[lab + "_sd"] = 100 * r["mean"], 100 * r["sd"]
                else:
                    rec[lab], rec[lab + "_sd"] = 100 * r["value"], np.nan
                rec["n_pairs_" + lab] = r.n_within_pairs if lab == "run" else r.n_pairs
                ref = lead_number(md[det][0 if lab == "paper" else 1])
                assert abs(round(rec[lab], 1) - ref) < 0.051, (prot, det, lab, rec[lab], ref)
                rec[lab + "_summary_md"] = ref
            rows.append(rec)
    v = pd.DataFrame(rows)
    show = v.copy()
    for c in ["paper", "paper_sd", "run", "run_sd"]:
        show[c] = show[c].round(2)
    print(show.to_string(index=False))
    C.save_values(show, NAME)
    lo, hi = np.nanmin(v[["paper", "run"]].values), np.nanmax(v[["paper", "run"]].values)
    print(f"range of plotted points: {lo:.1f} - {hi:.1f} (axis 45-90)")
    assert lo >= 45 and hi <= 90

    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.9), sharey=True)
    ys = np.arange(len(DETS))[::-1]
    for ax, prot in zip(axes, ["seen", "unseen"]):
        ax.axvline(50, color=C.INK2, ls=(0, (3, 2)), lw=0.7, zorder=1)
        sub = v[v.protocol == prot]
        for y, det in zip(ys, DETS):
            r = sub[sub.detector == det]
            if r.empty:
                ax.text(51, y, "n/a (no training episode of a held-out task)", va="center", ha="left",
                        fontsize=5.8, color=C.INK2)
                continue
            r = r.iloc[0]
            col, mk = C.DET_COLOR[det], C.DET_MARKER[det]
            ax.plot([r.paper, r.run], [y + DY, y - DY], color=col, lw=1.3, zorder=2, solid_capstyle="round")
            ekw = dict(elinewidth=0.8, capsize=1.6, capthick=0.8, ecolor=col, zorder=3, ls="none")
            ax.errorbar(r.paper, y + DY, xerr=None if np.isnan(r.paper_sd) else r.paper_sd, marker=mk, ms=4.6,
                        mfc=col, mec=col, mew=0.9, **ekw)
            ax.errorbar(r.run, y - DY, xerr=None if np.isnan(r.run_sd) else r.run_sd, marker=mk, ms=4.6, mfc="white",
                        mec=col, mew=0.9, **ekw)
        ax.set_xlim(45, 90)
        ax.set_xticks(range(45, 91, 5))
        ax.set_ylim(-0.6, len(DETS) - 0.4)
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0)
        ax.set_xlabel("AUROC (× 100)")
        n_paper = int(sub[sub.detector == "stac_single"].n_pairs_paper.iloc[0])
        n_run = int(sub[sub.detector == "stac_single"].n_pairs_run.iloc[0])
        ax.set_title(f"{'a' if prot == 'seen' else 'b'}  {prot.capitalize()} tasks (40 LIBERO tasks)", loc="left",
                     fontsize=7.5)
        ax.text(1.0, -0.215, f"pairs: paper {n_paper:,}, same-task {n_run:,}", transform=ax.transAxes, ha="right",
                va="top", fontsize=5.6, color=C.INK2)
    axes[0].set_yticks(ys)
    axes[0].set_yticklabels([LABEL[d] for d in DETS])
    for t, det in zip(axes[0].get_yticklabels(), DETS):
        t.set_color(C.DET_COLOR[det])
    hs = [Line2D([], [], color=C.INK2, marker="o", ms=4.3, lw=0, mfc=C.INK2,
                 label="Paper metric (pooled, all episodes, q = 0.25), upper"),
          Line2D([], [], color=C.INK2, marker="o", ms=4.3, lw=0, mfc="white",
                 label="Same-task metric (same task, still running), lower"),
          Line2D([], [], color=C.INK2, ls=(0, (3, 2)), lw=0.7, label="Chance (50)")]
    fig.legend(handles=hs, loc="lower center", ncol=3, frameon=False, fontsize=6.3, bbox_to_anchor=(0.6, -0.02),
               handlelength=1.6, columnspacing=1.4)
    fig.subplots_adjust(left=0.2, right=0.99, top=0.92, bottom=0.25, wspace=0.08)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
