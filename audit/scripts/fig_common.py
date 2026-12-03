"""Shared style, names and loaders for scripts/fig_*.py (figures 1-4 of paper/draft.md section 5).

All plotted numbers are read from results/audit_CV/*; nothing is hard-coded except labels and colours.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
RES = RUN / "results" / "audit_CV"
OUT = RUN / "paper" / "figures"
DATA_OUT = OUT / "data"

BENCH = ["pi0_libero", "openvla_libero", "groot_robocasa", "pi05_robocasa", "pi05_robocasa_multistage"]
BENCH_NAME = {
    "pi0_libero": "π0 + LIBERO",
    "openvla_libero": "OpenVLA + LIBERO",
    "groot_robocasa": "GR00T + RoboCasa",
    "pi05_robocasa": "π0.5 + RoboCasa (single-stage)",
    "pi05_robocasa_multistage": "π0.5 + RoboCasa (multi-stage)",
}
DET_NAME = {
    "full": "ActProbe",
    "feat_only": "ActProbe, action features only",
    "lang_only": "ActProbe, embedding only",
    "task_prior": "Task prior (per-task failure rate)",
    "stac_cumsum": "STAC-Single (no training)",
    "step_index": "Step index",
}
# Okabe-Ito (colour-blind-safe); one colour per detector in every figure.
DET_COLOR = {
    "full": "#0072B2",        # blue
    "feat_only": "#56B4E9",   # sky blue
    "lang_only": "#CC79A7",   # reddish purple
    "task_prior": "#D55E00",  # vermillion
    "stac_cumsum": "#009E73", # bluish green
    "step_index": "#7F7F7F",  # grey
}
DET_MARKER = {"full": "o", "feat_only": "D", "lang_only": "v", "task_prior": "s", "stac_cumsum": "^",
              "step_index": "x"}
# Added for figures 10-12 (own LIBERO rollouts). Fixed colours for detectors that figures 1-9 do not show; the
# Okabe-Ito orange #E69F00 stays reserved for "(3) gate + timer" (Fig. 6, Fig. 12), so SAFE uses Paul Tol's muted
# wine / olive. `stac_single` (own-audit name) = `stac_cumsum` (STAC-Single).
DET_COLOR.update({
    "stac_single": DET_COLOR["stac_cumsum"],
    "safe_mlp": "#882255",      # wine (Tol muted)
    "safe_lstm": "#999933",     # olive (Tol muted)
    "samp_var_cum": "#A6761D",  # brown
    "hs0_logreg": "#666666",    # dark grey (step_index grey #7F7F7F is not used in figures 1-12)
})
DET_MARKER.update({"stac_single": "^", "safe_mlp": "P", "safe_lstm": "X", "samp_var_cum": "h", "hs0_logreg": "*"})
DET_NAME.update({"stac_single": "STAC-Single (no training)", "safe_mlp": "SAFE-MLP", "safe_lstm": "SAFE-LSTM",
                 "samp_var_cum": "Cumulated sample variance", "hs0_logreg": "First-call hidden state (log. reg.)"})
PROBES = {"full", "feat_only", "lang_only", "feat_lang"}
NEUTRAL = "#9A9A9A"
INK = "#222222"
INK2 = "#555555"
WINDOWS = ["q005", "q010", "q015", "q025", "q035", "q050"]
WIN_Q = {"q005": 0.05, "q010": 0.10, "q015": 0.15, "q025": 0.25, "q035": 0.35, "q050": 0.50}


def setup_style():
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "font.size": 7.5,
        "axes.titlesize": 7.5,
        "axes.labelsize": 7.5,
        "xtick.labelsize": 6.5,
        "ytick.labelsize": 6.5,
        "legend.fontsize": 7,
        "axes.edgecolor": INK2,
        "axes.labelcolor": INK,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "text.color": INK,
        "axes.linewidth": 0.6,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": "#E3E3E3",
        "grid.linewidth": 0.5,
        "lines.linewidth": 1.3,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.dpi": 300,
        "figure.dpi": 150,
    })


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"{name}.{ext}", dpi=300, bbox_inches="tight", pad_inches=0.03)
    print(f"wrote {OUT / name}.pdf / .png")


def save_values(df, name):
    DATA_OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(DATA_OUT / f"{name}_values.csv", index=False)
    print(f"wrote {DATA_OUT / name}_values.csv")


def load_metrics():
    d = pd.read_csv(RES / "metrics_summary.csv")
    return d


def metric(d, bench, prot, det, window, subset, pooling):
    """Return (point, sd, n_pairs, n_within_pairs) in AUROC x 100. Probes: seed mean and sd; others: value."""
    r = d[(d.benchmark == bench) & (d.protocol == prot) & (d.detector == det) & (d.window == window)
          & (d.subset == subset) & (d.pooling == pooling)]
    if len(r) != 1:
        raise KeyError(f"expected 1 row, got {len(r)}: {bench} {prot} {det} {window} {subset} {pooling}")
    r = r.iloc[0]
    if det in PROBES:
        pt, sd = r["mean"], r["sd"]
    else:
        pt, sd = r["value"], np.nan
    return 100 * pt, 100 * sd, r["n_pairs"], r["n_within_pairs"]


def task_counts(bench):
    """Per-task failure / success counts from the seen folds (each episode is a test episode exactly once)."""
    meta = json.load(open(RES / "folds" / bench / "folds_meta.json"))
    ep = meta["episodes"]
    test = []
    for f in sorted((RES / "folds" / bench).glob("seen_*.json")):
        test += json.load(open(f))["test"]
    assert len(test) == len(set(test)) == len(ep), f"{bench}: seen test folds do not cover every episode once"
    rows = {}
    for k in test:
        t, y = ep[k]["task"], int(ep[k]["label"])
        rows.setdefault(t, [0, 0])
        rows[t][y] += 1
    df = pd.DataFrame([(t, v[1], v[0]) for t, v in rows.items()], columns=["task", "n_fail", "n_succ"])
    df["n"] = df.n_fail + df.n_succ
    df["fail_rate"] = df.n_fail / df.n
    return df.sort_values(["fail_rate", "task"]).reset_index(drop=True)
