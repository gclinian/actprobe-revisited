"""Figures for the report."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

COL = {"nominal/success": "#4C72B0", "cf/success": "#55A868", "cf/wrong_task": "#C44E52", "nominal/wrong_task": "#8172B2"}


def trajectories(df, series, keys, fname, max_calls=16, title=""):
    k0 = df.key.iloc[0]
    keys = [kk for kk in keys if kk[0] in series[k0]["sc"]]
    fig, axes = plt.subplots(1, len(keys), figsize=(4.2 * len(keys), 3.4))
    for ax, (k, lab) in zip(np.atleast_1d(axes), keys):
        for grp, col in COL.items():
            kind, label = grp.split("/")
            sub = df[(df.kind == kind) & (df.label == label)]
            if len(sub) < 3:
                continue
            M = np.full((len(sub), max_calls), np.nan)
            for i, key in enumerate(sub.key):
                x = np.asarray(series[key]["sc"][k], float)[:max_calls]
                M[i, : len(x)] = x
            n = np.isfinite(M).sum(0)
            mu = np.nanmean(M, 0)
            se = np.nanstd(M, 0) / np.sqrt(np.maximum(n, 1))
            t = np.arange(max_calls) * 5
            ok = n >= 3
            ax.plot(t[ok], mu[ok], color=col, label=f"{grp} (n={len(sub)})")
            ax.fill_between(t[ok], (mu - se)[ok], (mu + se)[ok], color=col, alpha=0.2)
        ax.set_xlabel("env step of policy call")
        ax.set_title(lab, fontsize=9)
    np.atleast_1d(axes)[0].legend(fontsize=7)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(fname, dpi=130)
    plt.close(fig)


def auroc_vs_time(tab, setting, detectors, fname):
    fig, ax = plt.subplots(figsize=(6, 3.6))
    sub = tab[tab.setting == setting]
    for d in detectors:
        s = sub[sub.detector == d].sort_values("k")
        if len(s):
            ax.plot(s.k * 5, s.auroc, marker="o", label=d)
    ax.axhline(0.5, color="gray", lw=0.8, ls="--")
    ax.set_xlabel("decision time (env steps executed)")
    ax.set_ylabel("AUROC (wrong-task vs success)")
    ax.set_ylim(0.2, 1.0)
    ax.set_title(setting, fontsize=10)
    ax.legend(fontsize=6.5, loc="lower right")
    fig.tight_layout()
    fig.savefig(fname, dpi=130)
    plt.close(fig)
