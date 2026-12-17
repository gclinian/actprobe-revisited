"""v3 figure 1 (docs/plan/PLAN_1223_V3.md section 4; EXPLORATORY): SAFE-LSTM minus STAC-Single under pooled and
same-task pairs, per SAFE split and the mean over splits, for val_seen and val_unseen; and, for val_unseen, the
share of the same-task pairs held by each task (task 5 dominates split 1).
Reads safe_decomposition.csv and safe_by_task.csv written by v3_safe_by_task.py. Deterministic output (no dates).
Usage: python -I -B v3_safe_fig.py <safe_out_dir> <out_stem>      (writes <out_stem>.pdf and <out_stem>.png)
"""
import os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

src, stem = sys.argv[1], sys.argv[2]
dec = pd.read_csv(os.path.join(src, "safe_decomposition.csv"), dtype={"split": str})
bt = pd.read_csv(os.path.join(src, "safe_by_task.csv"), dtype={"split": str})
plt.rcParams.update({"font.size": 7.5, "axes.titlesize": 8, "axes.labelsize": 7.5, "legend.fontsize": 7,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "pdf.fonttype": 42, "svg.hashsalt": "v3",
                     "font.family": "DejaVu Sans"})
BLUE, VERM = "#0072B2", "#D55E00"  # Okabe-Ito
LABEL_FS = 6.0


def fmt(v):
    """Signed value with one decimal and a typographic minus (value unchanged)."""
    return f"{v:+.1f}".replace("-", "\u2212")


fig, axs = plt.subplots(1, 3, figsize=(7.0, 3.0), gridspec_kw={"width_ratios": [1, 1, 1.15]})
groups = ["0", "1", "2", "mean"]
labels = ["0", "1", "2", "mean"]
for ax, st, ttl in [(axs[0], "val_seen", "(a) Seen (val_seen)"), (axs[1], "val_unseen", "(b) Unseen (val_unseen)")]:
    g = dec[dec.eval_set == st].set_index("split")
    x = np.arange(len(groups)); wd = 0.38
    p = [100 * g.loc[k, "delta_pooled"] for k in groups]
    s = [100 * g.loc[k, "delta_same"] for k in groups]
    ax.bar(x - wd / 2, p, wd, color=BLUE, label="Pooled pairs")
    ax.bar(x + wd / 2, s, wd, color=VERM, hatch="////", edgecolor="white", linewidth=0, label="Same-task pairs")
    # value labels written vertically just beyond the bar end, so that neighbouring labels cannot overlap
    for xs, vals in ((x - wd / 2, p), (x + wd / 2, s)):
        for xi, v in zip(xs, vals):
            ax.text(xi, v + (1.2 if v >= 0 else -1.2), fmt(v), ha="center", va="bottom" if v >= 0 else "top",
                    rotation=90, fontsize=LABEL_FS)
    ax.axhline(0, color="black", lw=0.6)
    ax.axvline(2.5, color="0.6", lw=0.5, ls=":")
    ax.set_xticks(x); ax.set_xticklabels(labels); ax.set_xlabel("SAFE split")
    ax.set_xlim(-0.75, 3.6)
    ax.set_ylim(-54, 34)
    ax.set_yticks(np.arange(-50, 31, 10))
    ax.set_title(ttl, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
axs[0].set_ylabel("\u0394 = SAFE-LSTM \u2212 STAC-Single\n(AUROC points)")
axs[0].legend(loc="lower left", frameon=False)
# (c) share of same-task pairs per task, val_unseen
ax = axs[2]
q = bt[(bt.eval_set == "val_unseen") & (bt.row_type == "task")]
greys = ["#BBBBBB", "#E0E0E0", "#9A9A9A"]
NARROW = 0.15  # segments narrower than this share get their label to the right of the bar
ylab = []
for k, sp in enumerate(["0", "1", "2"]):
    r = q[q.split == sp].sort_values("task_id")
    tot = int(r.n_pairs.sum()); left = 0.0; gi = 0
    for _, row in r.iterrows():
        sh = row.share_of_same_task_pairs
        t = int(row.task_id)
        if row.n_pairs == 0:
            continue
        col = "#222222" if t == 5 else greys[gi % 3]
        gi += t != 5
        ax.barh(k, 100 * sh, left=100 * left, color=col, edgecolor="white", height=0.62)
        if sh >= NARROW:
            ax.text(100 * (left + sh / 2), k, f"T{t}\n{int(row.n_pairs)}", ha="center", va="center",
                    fontsize=LABEL_FS, color="white" if t == 5 else "black")
        else:
            ax.text(101.5, k, f"T{t}\n{int(row.n_pairs)}", ha="left", va="center", fontsize=LABEL_FS)
        left += sh
    one = r[r.n_pairs == 0].task_id.astype(int).tolist()
    ylab.append(f"split {sp}\n{tot} pairs" + (f"\nT{','.join(map(str, one))}: one class" if one else ""))
ax.set_yticks([0, 1, 2]); ax.set_yticklabels(ylab, fontsize=LABEL_FS + 0.5)
ax.invert_yaxis()
ax.set_xlim(0, 100); ax.set_xlabel("share of same-task pairs (%)")
ax.set_title("(c) Unseen: same-task pairs", loc="left")
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.006, 0.008, "Exploratory. SAFE pi0-FAST LIBERO-10, 500 rollouts; SAFE-LSTM (lstm_encoded_mean) vs STAC-Single; "
         "score = max over the task's minimal window.\nPoint estimates, no intervals; mean = mean over the three SAFE "
         "splits; T5 = SAFE task id 5; one class = all rollouts of the task have one outcome.",
         fontsize=6.5, color="0.2", va="bottom", linespacing=1.3)
fig.tight_layout(rect=(0, 0.075, 0.985, 1))
fig.savefig(stem + ".pdf", metadata={"CreationDate": None, "ModDate": None, "Producer": None, "Creator": None})
fig.savefig(stem + ".png", dpi=300, metadata={"Software": None})
print("wrote", stem + ".pdf", stem + ".png")
