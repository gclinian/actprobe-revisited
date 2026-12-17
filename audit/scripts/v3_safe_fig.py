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
fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.45), gridspec_kw={"width_ratios": [1, 1, 1.25]})
groups = ["0", "1", "2", "mean"]
labels = ["split 0", "split 1", "split 2", "mean"]
for ax, st, ttl in [(axs[0], "val_seen", "(a) Seen tasks (val_seen)"), (axs[1], "val_unseen", "(b) Unseen tasks (val_unseen)")]:
    g = dec[dec.eval_set == st].set_index("split")
    x = np.arange(len(groups)); wd = 0.36
    p = [100 * g.loc[k, "delta_pooled"] for k in groups]
    s = [100 * g.loc[k, "delta_same"] for k in groups]
    b1 = ax.bar(x - wd / 2, p, wd, color=BLUE, label="Pooled pairs")
    b2 = ax.bar(x + wd / 2, s, wd, color=VERM, hatch="////", edgecolor="white", linewidth=0, label="Same-task pairs")
    for xi, v in zip(x - wd / 2, p):
        ax.text(xi, v + (1 if v >= 0 else -1), f"{v:+.1f}", ha="center", va="bottom" if v >= 0 else "top", fontsize=6)
    for xi, v in zip(x + wd / 2, s):
        ax.text(xi, v + (1 if v >= 0 else -1), f"{v:+.1f}", ha="center", va="bottom" if v >= 0 else "top", fontsize=6)
    ax.axhline(0, color="black", lw=0.6)
    ax.axvline(2.5, color="0.6", lw=0.5, ls=":")
    ax.set_xticks(x); ax.set_xticklabels(labels)
    ax.set_ylim(-45, 25)
    ax.set_title(ttl, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
axs[0].set_ylabel("SAFE-LSTM − STAC-Single (AUROC points)")
axs[0].legend(loc="lower left", frameon=False)
# (c) share of same-task pairs per task, val_unseen
ax = axs[2]
q = bt[(bt.eval_set == "val_unseen") & (bt.row_type == "task")]
greys = ["#BBBBBB", "#E0E0E0", "#9A9A9A"]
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
        ax.text(100 * (left + sh / 2), k, f"T{t}\n{int(row.n_pairs)}", ha="center", va="center", fontsize=6,
                color="white" if t == 5 else "black")
        left += sh
    one = r[r.n_pairs == 0].task_id.astype(int).tolist()
    note = f"{tot} pairs" + (f"; T{','.join(map(str, one))}: one class" if one else "")
    ax.text(101, k, note, va="center", fontsize=6)
ax.set_yticks([0, 1, 2]); ax.set_yticklabels(["split 0", "split 1", "split 2"])
ax.invert_yaxis()
ax.set_xlim(0, 100); ax.set_xlabel("share of same-task pairs (%)")
ax.set_title("(c) Unseen: same-task pairs by task", loc="left")
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.005, 0.005, "Exploratory. SAFE pi0-FAST LIBERO-10 rollouts; SAFE-LSTM (lstm_encoded_mean) vs STAC-Single; "
         "score = max over the task's minimal window; T5 = SAFE task id 5.", fontsize=5.5, color="0.35")
fig.tight_layout(rect=(0, 0.04, 0.93, 1))
fig.savefig(stem + ".pdf", metadata={"CreationDate": None, "ModDate": None, "Producer": None, "Creator": None})
fig.savefig(stem + ".png", dpi=300, metadata={"Software": None})
print("wrote", stem + ".pdf", stem + ".png")
