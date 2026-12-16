"""Figure fig_one_update (phase 2, addendum B; EXPLORATORY): forest plot of Delta-Update and the B6 / B7 contrasts.

  $COMP_PY -B complementarity/scripts/ou_figures.py --out $COMP_WORK/out/07_one_update

Reads one_update_paired_ci.csv, one_update_negctl_negctl.csv, one_update_donor.csv in --out; writes
<out>/figures/fig_one_update.pdf and .png. Every row: point = mean over training seeds (LR: one deterministic model)
of the difference in same-scene / cross-scene / same-task AUROC (0-1 scale), bar = 95 % scene-bootstrap interval
(2,000 resamples within task), band = +/- delta (0.03). Colour-blind-safe Okabe-Ito colours.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

DU = "Delta-Update = uF - uR"
COL = {"main": "#000000", "secondary": "#0072B2", "auxiliary": "#E69F00", "B7 check": "#CC79A7",
       "direction-check": "#009E73"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    C = pd.read_csv(out / "one_update_paired_ci.csv")
    N = pd.read_csv(out / "one_update_negctl_negctl.csv")
    Dn = pd.read_csv(out / "one_update_donor.csv")

    def g(v, c, pairing, item):
        r = C[(C.variant == v) & (C.c == c) & (C.pairing == pairing) & (C.item == item)].iloc[0]
        return float(r.point), float(r.init_lo), float(r.init_hi), int(r.n_pairs), int(r.n_scenes)

    rows = [
        ("Delta-Update (main): every, c=25, within", "main", g("every", 25, "within", DU)),
        ("every, c=13, within", "secondary", g("every", 13, "within", DU)),
        ("U-last, c=25, within", "secondary", g("last", 25, "within", DU)),
        ("U-last, c=13, within", "secondary", g("last", 13, "within", DU)),
        ("every, c=25, cross-scene", "secondary", g("every", 25, "cross", DU)),
        ("every, c=25, same-task", "secondary", g("every", 25, "same_task", DU)),
        ("running max rF - rR, c=25", "auxiliary", g("every", 25, "within", "rF - rR (running max)")),
    ]
    r = N[N.item == "uF - uR shuffled"].iloc[0]
    rows.append(("shuffled labels uF - uR (B7), c=25", "B7 check",
                 (float(r.point), float(r.init_lo), float(r.init_hi), int(r.n_pairs), int(r.n_scenes))))
    rows += [
        ("uF - M4 (same scoring), c=25", "secondary", g("every", 25, "within", "uF - M4 current")),
        ("uR - M4 (same scoring), c=25", "secondary", g("every", 25, "within", "uR - M4 current")),
        ("logistic regression, c=25", "direction-check", g("lr", 25, "within", DU)),
    ]
    r = Dn[(Dn.variant == "every") & (Dn.c == 25)].iloc[0]
    rows.append(("donor frame - own frame, c=25", "auxiliary",
                 (float(r.point), float(r.init_lo), float(r.init_hi), int(r.n_pairs), int(r.n_scenes))))

    plt.rcParams.update({"font.size": 7, "font.family": "DejaVu Sans"})
    fig, ax = plt.subplots(figsize=(7.0, 4.4))
    n = len(rows)
    ax.axvspan(-0.03, 0.03, color="#DDDDDD", zorder=0, lw=0)
    ax.axvline(0, color="#555555", lw=0.8, zorder=1)
    for i, (lab, st, (p, lo, hi, npairs, nsc)) in enumerate(rows):
        y = n - 1 - i
        ax.plot([lo, hi], [y, y], color=COL[st], lw=2.2 if st == "main" else 1.4, zorder=2)
        ax.plot(p, y, "D" if st == "main" else "o", color=COL[st], ms=6 if st == "main" else 4.5, zorder=3)
        ax.text(1.01, y, f"{p:+.3f} [{lo:+.3f}, {hi:+.3f}]  {npairs:,} / {nsc}", transform=ax.get_yaxis_transform(),
                va="center", fontsize=6.5)
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in rows][::-1])
    for t, (_, st, _) in zip(ax.get_yticklabels(), rows[::-1]):
        t.set_color(COL[st])
        if st == "main":
            t.set_fontweight("bold")
    ax.set_xlabel("difference in AUROC (0-1 scale); bar = 95 % scene-bootstrap interval; grey band = +/- 0.03",
                  fontsize=6.5)
    ax.text(1.01, n - 0.3, "point [95 % CI]  pairs / scenes", transform=ax.get_yaxis_transform(), fontsize=6.5,
            va="bottom", fontweight="bold")
    fig.text(0.01, 0.985, "B7 shuffled-label check failed (shuffled AUROC lower ends > 0.5): B9 reading of "
             "Delta-Update = not judged", fontsize=7, ha="left", va="top")
    ax.set_ylim(-0.7, n - 0.3)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    handles = [plt.Line2D([], [], color=COL[k], marker="o", lw=1.4, label=k) for k in COL]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.12), fontsize=6.5, frameon=False, ncol=5)
    fig.subplots_adjust(left=0.30, right=0.69, top=0.90, bottom=0.17)
    (out / "figures").mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "figures" / "fig_one_update.pdf", bbox_inches="tight", pad_inches=0.03)
    fig.savefig(out / "figures" / "fig_one_update.png", dpi=200, bbox_inches="tight", pad_inches=0.03)
    pd.DataFrame([dict(row=lab, status=st, point=p, init_lo=lo, init_hi=hi, n_pairs=npairs, n_scenes=nsc)
                  for lab, st, (p, lo, hi, npairs, nsc) in rows]).to_csv(out / "figures" / "fig_one_update_data.csv",
                                                                          index=False)


if __name__ == "__main__":
    main()
