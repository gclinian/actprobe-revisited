"""Fig. 20: what a same-task comparison contains (SmolVLA + LIBERO-10 exact replicates; scripts/rep_decomp.py ->
results/rep_decomp/).

The same-task at-risk AUROC (a) split by which episodes are compared, for q = 0.25 (13 calls) and q = 0.50 (25 calls):
  (a) all same-task pairs
  (b) inside one scene (matched pairs of exact replicates)
  (d) failures of mixed scenes x successes of OTHER scenes
  (e) failures of always-fail scenes x successes of other scenes
  (g) successes of mixed scenes (positive) x successes of never-fail scenes
Scene types come from all exact replicates of the scene: never-fail (k = 0), mixed (0 < k < n), always-fail (k = n).
Detectors: STAC-Single (rows stat == 'deterministic', ALL same-task pairs); ActProbe full, ActProbe action-only,
SAFE-MLP, SAFE-LSTM (TF32-emulated, main) (rows stat == 'seed_mean', SAME-FOLD-MODEL pairs: a between-scene pair enters
only if both scenes are scored by the same fold model; within-scene pairs (b) are all kept). Points = AUROC x 100
(probes: mean over 3 training seeds), bars = 95 % [init] bootstrap interval (scenes resampled within task).

Every plotted value is read from results/rep_decomp/decomp_smolvla.csv and checked against the tables of
results/rep_decomp/summary.md (point, interval and pair / scene counts, as printed); the script stops on a mismatch.
Outputs: paper/figures/fig20_decomp.{pdf,png}, paper/figures/data/fig20_decomp_values.csv
Run    : source env.sh && python -B scripts/fig_decomp.py
"""
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

import fig_common as C

NAME = "fig20_decomp"
SRC = C.RUN / "results" / "rep_decomp"
DETS = [  # key, stat, summary.md section, tick label
    ("stac_single", "deterministic", "### STAC-Single (cumulative tce)", "STAC-Single\n(all pairs)"),
    ("full", "seed_mean", "### ActProbe full", "ActProbe\n(same-fold pairs)"),
    ("feat_only", "seed_mean", "### ActProbe action-only (feat_only)", "ActProbe, action only\n(same-fold pairs)"),
    ("safe_mlp", "seed_mean", "### SAFE-MLP", "SAFE-MLP\n(same-fold pairs)"),
    ("safe_lstm", "seed_mean", "### SAFE-LSTM (TF32-emulated, main)", "SAFE-LSTM\n(same-fold pairs)"),
]
CONTRASTS = [  # key, summary.md row prefix, legend label, colour, marker, filled
    ("a", "| (a) all same-task pairs", "(a) all same-task pairs", C.INK, "o", True),
    ("b", "| (b) inside one scene", "(b) inside one scene (matched pairs)", "#D55E00", "v", True),
    ("d", "| (d) F mixed x S other scenes", "(d) failures of mixed scenes vs successes of other scenes",
     "#AA4499", "s", False),
    ("e", "| (e) F always-fail x S other scenes", "(e) failures of always-fail scenes vs successes of other scenes",
     "#332288", "s", True),
    ("g", "| (g) S mixed vs S never-fail |", "(g) successes of mixed scenes vs successes of never-fail scenes",
     "#7F7F7F", "D", False),
]
QS = [(0.25, "q = 0.25 (13 calls, 130 of 500 env steps)"), (0.50, "q = 0.50 (25 calls, 250 of 500 env steps)")]
CELL = re.compile(r"(\d+\.\d) \[(\d+\.\d), (\d+\.\d)\]")
PAIRS = re.compile(r"(\d+) / (\d+)")


def md_rows():
    """{(section, row prefix): [(pt, lo, hi, pairs, scenes) for q25, q50]} from summary.md (first occurrence)."""
    md = (SRC / "summary.md").read_text().splitlines()
    out = {}
    for _, _, sec, _ in DETS:
        i = md.index(sec)
        block = []
        for l in md[i + 1:]:
            if l.startswith("#"):
                break
            block.append(l)
        for _, pre, *_ in CONTRASTS:
            (line,) = [l for l in block if l.startswith(pre)]
            cells = CELL.findall(line)
            pairs = PAIRS.findall(line)
            assert len(cells) == 2 and len(pairs) == 2, (sec, pre, line)
            out[(sec, pre)] = [cells[0] + pairs[0], cells[1] + pairs[1]]
    return out


def main():
    d = pd.read_csv(SRC / "decomp_smolvla.csv")
    d = d[d.policy == "smolvla"]
    md = md_rows()
    rows = []
    for det, stat, sec, _ in DETS:
        for qi, (q, _) in enumerate(QS):
            for c, pre, *_ in CONTRASTS:
                r = d[(d.detector == det) & (d.stat == stat) & np.isclose(d.q, q) & (d.contrast == c)]
                assert len(r) == 1, (det, stat, q, c, len(r))
                r = r.iloc[0]
                got = (f"{r.auroc:.1f}", f"{r.init_lo:.1f}", f"{r.init_hi:.1f}", str(int(r.n_pairs)),
                       str(int(r.n_scenes)))
                assert got == tuple(md[(sec, pre)][qi]), (det, q, c, got, md[(sec, pre)][qi])
                rows.append(dict(q=q, cut_calls=int(r.cut_calls), detector=det, stat=stat,
                                 pairing="all same-task pairs" if stat == "deterministic" else "same-fold-model pairs",
                                 contrast=c, label=r.label, auroc_x100=r.auroc, init_lo=r.init_lo, init_hi=r.init_hi,
                                 task_lo=r.task_lo, task_hi=r.task_hi, n_pairs=int(r.n_pairs),
                                 n_scenes=int(r.n_scenes)))
    v = pd.DataFrame(rows)
    print(f"{len(v)} plotted values equal the tables of results/rep_decomp/summary.md")
    out = v.copy()
    for col in ["auroc_x100", "init_lo", "init_hi", "task_lo", "task_hi"]:
        out[col] = out[col].round(3)
    C.save_values(out, NAME)
    # numbers the caption quotes
    for q, _ in QS:
        s = v[np.isclose(v.q, q)].set_index(["detector", "contrast"]).auroc_x100
        print(f"q = {q}: (b)-(a) " + ", ".join(f"{k} {s[(k, 'b')] - s[(k, 'a')]:+.1f}" for k, *_ in DETS)
              + " | (e)-(d) " + ", ".join(f"{k} {s[(k, 'e')] - s[(k, 'd')]:+.1f}" for k, *_ in DETS))

    C.setup_style()
    fig, axes = plt.subplots(2, 1, figsize=(7.0, 4.9), sharex=True)
    offs = np.linspace(-0.3, 0.3, len(CONTRASTS))
    for ax, (q, title) in zip(axes, QS):
        ax.axhline(50, color=C.INK2, ls=(0, (1, 1.5)), lw=0.9, zorder=1)
        for i, (det, *_rest) in enumerate(DETS):
            if i % 2 == 1:
                ax.axvspan(i - 0.5, i + 0.5, color="#F4F4F4", lw=0, zorder=0)
            for (c, _, _, col, mk, filled), dx in zip(CONTRASTS, offs):
                r = v[(v.detector == det) & np.isclose(v.q, q) & (v.contrast == c)].iloc[0]
                ax.errorbar([i + dx], [r.auroc_x100], yerr=[[r.auroc_x100 - r.init_lo], [r.init_hi - r.auroc_x100]],
                            ls="none", marker=mk, ms=4.4, mfc=col if filled else "white", mec=col, mew=1.0,
                            ecolor=col, elinewidth=0.9, capsize=1.6, capthick=0.8, zorder=3)
        ax.set_ylim(40, 100)
        ax.set_yticks(range(40, 101, 10))
        ax.set_xlim(-0.55, len(DETS) - 0.45)
        ax.grid(axis="x", visible=False)
        ax.set_ylabel("AUROC (× 100)")
        ax.set_title(("a  " if q == 0.25 else "b  ") + title, loc="left")
        ax.text(-0.53, 50.6, "chance 50", ha="left", va="bottom", fontsize=5.8, color=C.INK2)
    axes[1].set_xticks(range(len(DETS)))
    axes[1].set_xticklabels([lab for *_, lab in DETS], fontsize=6.5)
    axes[1].tick_params(axis="x", length=0)
    hs = [Line2D([], [], ls="none", marker=mk, ms=4.4, mfc=col if filled else "white", mec=col, mew=1.0, label=lab)
          for _, _, lab, col, mk, filled in CONTRASTS]
    fig.legend(handles=hs, loc="lower center", ncol=2, frameon=False, fontsize=6.3, bbox_to_anchor=(0.53, 0.0),
               handletextpad=0.4, columnspacing=1.6)
    fig.subplots_adjust(left=0.075, right=0.995, top=0.955, bottom=0.19, hspace=0.22)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
