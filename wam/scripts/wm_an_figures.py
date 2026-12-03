"""[exp-an] Report figures (png, 150 dpi) + the plotted values as csv next to each figure.

Usage: python scripts/wm_an_figures.py <tag> [<tag> ...] [--out figures/]
  F1_signals_time   per policy (row): TCE and ACM vs ABSOLUTE time since episode start (s; call k at k*s/20 s), per
                    1-s bin: per-episode bin mean, then median and IQR over the episodes still running in that bin,
                    failures (solid) vs successes (dashed); third column = number of episodes still running.
  F2_auroc_bars     early AUROC (q = 0.25) of ActProbe, lookup table, STAC-Single and same-task AUROC of ActProbe and
                    STAC-Single per policy: protocol B seen tasks, pair-pooled, 95 % [init] bootstrap interval; sets
                    without in-domain training: transfer from smolvla_lw (DST normalisation, mean ± std over the 15
                    models) for ActProbe and cross-fitted lookup / STAC on the set, marked "transfer"; "n/a (k
                    failures)" when the set has < 15 failures.
  F3_f1_tdet        F1 vs T-det over the 20-alpha sweep (protocol B seen; ActProbe mean over the 15 runs, STAC-Single over the 5 folds, per alpha) for ActProbe
                    and STAC-Single, one line per policy (paper Figure-3 style).
  F4_channels       channel decomposition: share of TCE and of ACM in translation / rotation / gripper dimensions,
                    failures vs successes, per policy (stacked bars; released pi0 has no chunks).
  F5_earliness      share of failures alarmed before the median success length vs false-alarm rate on successes (whole
                    episode), ActProbe / STAC-Single / timer (clock), protocol B seen, at the official early-window
                    threshold and at the 15 %-full-episode threshold.
  F6_signal_direction same-task AUROC (failure positive) of the episode-mean TCE and ACM in the early window and before
                    the task's median success length (Table 5, signals.csv section `direction`), one row per policy;
                    line at 50 (< 50: the signal is LOWER in failures than in successes of the same task).
  F7_window         pooled early AUROC (protocol B seen) of ActProbe, lookup table, clock and STAC-Single under the
                    official window (longest test episode of the task) and the label-free window (longest training
                    episode), per set (Table 7, window_check.csv).
Colours: one fixed colour per policy (dataviz reference palette); detectors by marker / line style.
Campaign stems c3A, c3B, smS (SmolVLA arm S, data/smolvla_campS_nas10), lwL (Light-WAM, data/lw_campL_nas10) resolve
to their primary set <stem>_env7; a tag without data gets an empty, labelled row in F1 and a "no data yet" note in
F2-F5.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wm_an import common as C  # noqa: E402
from wm_an.dataset import load_cohort  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

POLICY_COLORS = [("pi0_released", "#2a78d6"), ("smolvla_lw", "#eb6834"), ("c3A2", "#0b6e4f"), ("c3As1", "#0b6e4f"),
                 ("c3A", "#1baf7a"), ("c3B2", "#e34948"),
                 ("c3Bs1", "#e34948"), ("c3B", "#e87ba4"),
                 ("lwL", "#eda100"), ("smS", "#008300"), ("pi05", "#6250d6")]
STEM_NAMES = {"c3A": "Cosmos3-Edge A", "c3B": "Cosmos3-Edge B", "smS": "SmolVLA arm S", "lwL": "Light-WAM",
              "c3B2": "Cosmos3-Edge arm B, two noise seeds", "c3Bs1": "Cosmos3-Edge arm B, seed 1",
              "c3A2": "Cosmos3-Edge official setting, two noise seeds", "c3As1": "Cosmos3-Edge official setting, seed 1"}
ABSENT = []


def resolve(tag):
    if (C.feature_dir(tag) / "meta.json").exists():
        return tag
    if (C.feature_dir(f"{tag}_env7") / "meta.json").exists():
        return f"{tag}_env7"
    return None


def foot(fig, top=0.95):
    if ABSENT:
        fig.tight_layout(rect=(0, 0.04, 1, top))
        fig.text(0.01, 0.005, "no data yet: " + ", ".join(STEM_NAMES.get(t, t) for t in ABSENT), fontsize=8,
                 color=MUTED, ha="left", va="bottom")
FALLBACK = ["#2a78d6", "#eb6834", "#1baf7a", "#e87ba4", "#eda100", "#008300"]
INK, MUTED = "#222222", "#6b6b6b"
CH_COLORS = {"trans": "#3d3d3a", "rot": "#8c8b85", "grip": "#d6d4cc"}
DPI = 150
MIN_N = 5     # F1: a time bin is drawn only if at least 5 episodes of that outcome are still running


def color(tag, i):
    for p, c in POLICY_COLORS:
        if tag.startswith(p):
            return c
    return FALLBACK[i % len(FALLBACK)]


def label(tag):
    m = C.load_feature_meta(tag)
    base = {"pi0_released": "π0 (released)", "smolvla_lw": "SmolVLA", "smolvla_lw_env6": "SmolVLA env6",
            "smolvla_lw_ov8": "SmolVLA ov8", "pi05_lw": "π0.5 (earlier run)",
            "pi05_full": "π0.5 (earlier run)"}.get(tag)
    if base is None:
        stem = tag.replace("_env7", "")
        base = STEM_NAMES.get(stem, stem)
        if stem in STEM_NAMES:      # campaign arms always state their episode count (arm A: 200 -> 500)
            if m.get("complete") is True:
                return f"{base} ({m['n_episodes']:,} episodes)"
            return f"{base} (partial, {m.get('n_present')} of {m.get('n_planned'):,} episodes)"
    if m.get("complete") is not False:
        return base[:-1] + f", {m['n_episodes']:,} episodes)" if tag == "pi05_full" else base
    if base.endswith(")"):       # "π0.5 (earlier run)" -> "π0.5 (earlier run, partial 597 of 1,500)"
        return base[:-1] + f", partial {m.get('n_present')} of {m.get('n_planned'):,})"
    return base + f" (partial {m.get('n_present')}/{m.get('n_planned')})"


def style(ax):
    for sp in ["top", "right"]:
        ax.spines[sp].set_visible(False)
    ax.grid(alpha=0.25, lw=0.5)
    ax.tick_params(labelsize=8)


# ------------------------------------------------------------------------------------------------- F1
def f1_frame(tag):
    m = C.load_feature_meta(tag)
    s, hz = int(m["s"]), int(m.get("control_hz", 20))
    rows = []
    for e in load_cohort(tag):
        k = np.arange(e["length"])
        b = np.floor(k * s / hz).astype(int)
        for bb in np.unique(b):
            mk = b == bb
            mt = mk & (k >= 1)
            rows.append(dict(key=e["key"], label=e["label"], t=int(bb), tce=e["raw"][mt, 1].mean() if mt.any() else np.nan,
                             acm=e["raw"][mk, 0].mean()))
    return pd.DataFrame(rows), m


def fig1(tags, out):
    n = len(tags) + len(ABSENT)
    fig, axs = plt.subplots(n, 3, figsize=(11, 2.6 * n + 0.6), squeeze=False)
    csv = []
    for k, t in enumerate(ABSENT):
        for j in range(3):
            ax = axs[len(tags) + k, j]
            style(ax)
            ax.set_xticks([])
            ax.set_yticks([])
            if j == 0:
                ax.set_title(f"{STEM_NAMES.get(t, t)}", fontsize=9, loc="left", color=INK)
            ax.text(0.5, 0.5, "no data yet", transform=ax.transAxes, ha="center", va="center", fontsize=9, color=MUTED)
    for i, t in enumerate(tags):
        D, m = f1_frame(t)
        col = color(t, i)
        for j, sig in enumerate(["tce", "acm"]):
            ax = axs[i, j]
            style(ax)
            if sig == "tce" and not m.get("tce_defined", True):
                ax.text(0.5, 0.5, "TCE undefined (no overlap)", transform=ax.transAxes, ha="center", fontsize=9)
                continue
            for lab, ls, alpha, name in [(1, "-", 0.22, "failures"), (0, "--", 0.12, "successes")]:
                g = D[D.label == lab].groupby("t")[sig]
                q = g.quantile([0.25, 0.5, 0.75]).unstack()
                if not len(q):
                    continue
                cnt = g.count().reindex(q.index)
                q = q[cnt >= MIN_N]          # bins with fewer than MIN_N running episodes are not drawn
                if not len(q):
                    continue
                ax.fill_between(q.index, q[0.25], q[0.75], color=col, alpha=alpha, lw=0)
                ax.plot(q.index, q[0.5], ls, color=col, lw=2 if lab else 1.6, label=name)
                for tt, r in q.iterrows():
                    csv.append(dict(tag=t, signal=sig, outcome=name, t_s=tt, median=r[0.5], q25=r[0.25], q75=r[0.75],
                                    n=int(g.count().get(tt, 0))))
            ax.set_ylabel({"tce": "TCE", "acm": "ACM"}[sig], fontsize=9)
            if i == len(tags) - 1:
                ax.set_xlabel("time since episode start (s)", fontsize=9)
            if j == 0:
                ax.set_title(f"{label(t)} — s = {m['s']} steps/call", fontsize=9, loc="left", color=INK)
            if i == 0 and j == 1:
                ax.legend(frameon=False, fontsize=8, loc="upper right")
        ax = axs[i, 2]
        style(ax)
        for lab, ls, name in [(1, "-", "failures"), (0, "--", "successes")]:
            c = D[D.label == lab].groupby("t").key.nunique()
            ax.plot(c.index, c.values, ls, color=col, lw=1.6, label=name)
        ax.set_ylabel("episodes running", fontsize=9)
        if i == len(tags) - 1:
            ax.set_xlabel("time since episode start (s)", fontsize=9)
        if i == 0:
            ax.legend(frameon=False, fontsize=8)
    fig.suptitle("ActProbe input signals over absolute time: median and IQR over the episodes still running "
                 "(1-s bins with >= 5 episodes; TCE from the 2nd call)", fontsize=10, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.5 / fig.get_size_inches()[1]))
    foot(fig, top=1 - 0.5 / fig.get_size_inches()[1])
    fig.savefig(out / "F1_signals_time.png", dpi=DPI)
    plt.close(fig)
    pd.DataFrame(csv).to_csv(out / "F1_signals_time.csv", index=False, float_format="%.6g")


# ------------------------------------------------------------------------------------------------- F2
BARS = [("actprobe", "auroc", "ActProbe"), ("task_prior", "auroc", "lookup table"), ("stac", "auroc", "STAC-Single"),
        ("actprobe", "auroc_same_task", "ActProbe\nsame-task"), ("stac", "auroc_same_task", "STAC-Single\nsame-task")]


def f2_values(t):
    m = C.load_feature_meta(t)
    na = C.na_cell(m)
    if na:
        return [dict(tag=t, bar=b[2].replace("\n", " "), value=np.nan, lo=np.nan, hi=np.nan, source=na) for b in BARS]
    p = C.RES / t / "bootstrap.csv"
    out = []
    if p.exists() and ((pd.read_csv(p).detector == "actprobe")).any() and C.indomain_state(t) == "current":
        B = pd.read_csv(p)
        B = B[(B.protocol == "B") & (B.kind == "seen") & (B.kind_of_row == "single") & (B.q == 0.25) & (B.subset == "all")]
        for det, met, name in BARS:
            r = B[(B.detector == det) & (B.metric == met)]
            ok = len(r) and (m.get("tce_defined", True) or det != "stac")
            out.append(dict(tag=t, bar=name.replace("\n", " "), value=r.point.iloc[0] if ok else np.nan,
                            lo=r.init_lo.iloc[0] if ok else np.nan, hi=r.init_hi.iloc[0] if ok else np.nan,
                            source="protocol B seen, pair-pooled, [init] 95 %"))
        return out
    tp = C.RES / "transfer" / f"smolvla_lw__{t}.csv"
    if tp.exists():
        T = pd.read_csv(tp)
        g = T[(T.detector == "actprobe") & (T.norm == "dst")]
        r0 = T.iloc[0]
        vals = {"ActProbe": (g.auroc_q025.mean(), g.auroc_q025.std(ddof=0)),
                "ActProbe same-task": (g.same_task_q025.mean(), g.same_task_q025.std(ddof=0)),
                "lookup table": (r0.get("ref_crossfit_lookup_auroc", np.nan), 0),
                "STAC-Single": (r0.get("ref_all_stac_auroc_q025", np.nan), 0),
                "STAC-Single same-task": (r0.get("ref_all_stac_same_task_q025", np.nan), 0)}
        for _, _, name in BARS:
            v, sd = vals[name.replace("\n", " ")]
            out.append(dict(tag=t, bar=name.replace("\n", " "), value=v, lo=v - sd, hi=v + sd,
                            source="transfer from SmolVLA (DST norm), mean ± std; references on the set"))
        return out
    return [dict(tag=t, bar=b[2].replace("\n", " "), value=np.nan, lo=np.nan, hi=np.nan, source="no results") for b in BARS]


def fig2(tags, out):
    V = pd.DataFrame([r for t in tags for r in f2_values(t)])
    fig, ax = plt.subplots(figsize=(10, 4.2))
    style(ax)
    n = len(tags)
    w = 0.8 / n
    x = np.arange(len(BARS))
    for i, t in enumerate(tags):
        d = V[V.tag == t].set_index("bar").reindex([b[2].replace("\n", " ") for b in BARS])
        xs = x - 0.4 + w * (i + 0.5)
        src = d.source.iloc[0]
        hatch = "//" if "transfer" in str(src) else None
        ax.bar(xs, d.value.fillna(0), w * 0.9, color=color(t, i), hatch=hatch, edgecolor="white", lw=0.5,
               label=label(t) + (" — transfer" if hatch else ""))
        err = np.vstack([d.value - d.lo, d.hi - d.value])
        ax.errorbar(xs, d.value, yerr=np.nan_to_num(err), fmt="none", ecolor=INK, lw=1, capsize=2)
        for xx, (_, r) in zip(xs, d.iterrows()):
            if not np.isfinite(r.value):
                ax.text(xx, 51, str(r.source) if "n/a" in str(r.source) else "n/a", rotation=90, ha="center",
                        va="bottom", fontsize=7, color=MUTED)
    ax.axhline(50, color=MUTED, lw=0.8, ls=":")
    ax.set_xticks(x)
    ax.set_xticklabels([b[2] for b in BARS], fontsize=9)
    ax.set_ylim(25, 100)
    ax.set_ylabel("AUROC (x100), q = 0.25", fontsize=9)
    ax.set_title("Early-detection AUROC, protocol B seen tasks, official window (pair-pooled, 95 % [init] interval)",
                 fontsize=10,
                 loc="left", color=INK)
    ax.legend(frameon=False, fontsize=8, ncol=min(n, 3), loc="upper right")
    fig.tight_layout()
    foot(fig)
    fig.savefig(out / "F2_auroc_bars.png", dpi=DPI)
    plt.close(fig)
    V.to_csv(out / "F2_auroc_bars.csv", index=False, float_format="%.6g")


# ------------------------------------------------------------------------------------------------- F3
def fig3(tags, out):
    fig, axs = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    csv = []
    for j, (det, name) in enumerate([("actprobe", "ActProbe: mean over 15 runs"),
                                     ("stac", "STAC-Single: mean over 5 folds")]):
        ax = axs[j]
        style(ax)
        for i, t in enumerate(tags):
            p = C.RES / t / "alpha_sweep.csv"
            if not p.exists() or C.indomain_state(t) != "current":
                continue
            if det == "stac" and not C.load_feature_meta(t).get("tce_defined", True):
                continue
            S = pd.read_csv(p)
            S = S[(S.protocol == "B") & (S.kind == "seen") & (S.detector == det)]
            if not len(S):
                continue
            g = S.groupby("alpha")[["tdet", "f1"]].mean().reset_index()
            ax.plot(g.tdet, g.f1, "-o", color=color(t, i), ms=3.5, lw=1.6, label=label(t))
            a15 = g[np.isclose(g.alpha, 0.15)]
            ax.plot(a15.tdet, a15.f1, "o", ms=8, mfc="none", mec=INK, mew=1.2)
            for _, r in g.iterrows():
                csv.append(dict(tag=t, detector=det, alpha=r.alpha, tdet=r.tdet, f1=r.f1))
        ax.set_title(name, fontsize=10, loc="left", color=INK)
        ax.set_xlabel("T-det (first alarm / episode length, failures)", fontsize=9)
        if j == 0:
            ax.set_ylabel("F1 (x100)", fontsize=9)
            ax.legend(frameon=False, fontsize=8)
    fig.suptitle("F1 vs detection time over the conformal alpha sweep (protocol B seen; open circle = alpha 0.15)",
                 fontsize=10, color=INK)
    fig.tight_layout()
    foot(fig)
    fig.savefig(out / "F3_f1_tdet.png", dpi=DPI)
    plt.close(fig)
    pd.DataFrame(csv).to_csv(out / "F3_f1_tdet.csv", index=False, float_format="%.6g")


# ------------------------------------------------------------------------------------------------- F4
def fig4(tags, out):
    rows = []
    for t in tags:
        p = C.RES / t / "signals.csv"
        if not p.exists():
            continue
        S = pd.read_csv(p)
        S = S[(S.section == "channels") & (S.cohort == "all")]
        if "value" not in S or S.value.isna().all():
            rows.append(dict(tag=t, note="no chunks (released features)"))
            continue
        S = S[(S.pooling == "pooled") & (S.decile.isna() if "decile" in S else True)]
        for out_ in ["failure", "success"]:
            for feat in ["tce", "acm"]:
                for g in ["trans", "rot", "grip"]:
                    v = S[(S.outcome == out_) & (S.signal == f"{feat}_share_{g}")].value
                    rows.append(dict(tag=t, outcome=out_, feature=feat, group=g, share=float(v.iloc[0]) if len(v) else 0.0,
                                     n_fail=int(C.load_feature_meta(t)["n_fail"])))
    R = pd.DataFrame(rows)
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.6), sharey=True)
    for j, (feat, name) in enumerate([("tce", "TCE (squared overlap differences)"), ("acm", "ACM (squared executed actions)")]):
        ax = axs[j]
        style(ax)
        xt, xl, xpos = [], [], 0
        legend_done = False
        for i, t in enumerate(tags):
            d = R[R.tag == t]
            if "note" in d and d.note.notna().any():
                ax.text(xpos + 0.5, 0.5, "no chunks\nreleased", ha="center", va="center", fontsize=7, color=MUTED)
                xt.append(xpos + 0.5)
                xl.append(label(t).replace(" (", "\n("))
                xpos += 2.6
                continue
            if feat == "tce" and not C.load_feature_meta(t).get("tce_defined", True):
                xpos += 2.6
                continue
            for k, out_ in enumerate(["failure", "success"]):
                bottom = 0
                for g in ["trans", "rot", "grip"]:
                    v = d[(d.outcome == out_) & (d.feature == feat) & (d.group == g)].share
                    v = float(v.iloc[0]) if len(v) else 0.0
                    ax.bar(xpos + k, v, 0.85, bottom=bottom, color=CH_COLORS[g], edgecolor=color(t, i), lw=1.5,
                           label={"trans": "translation", "rot": "rotation", "grip": "gripper"}[g]
                           if not legend_done else None)
                    bottom += v
                legend_done = True
                xt.append(xpos + k)
                nf = int(d.n_fail.iloc[0]) if len(d) else 0
                xl.append(("fail" if out_ == "failure" else "succ") +
                          (f"\n(n={nf})" if out_ == "failure" and nf < 30 else ""))
            short = label(t).split(" (")[0].replace("Cosmos3-Edge", "Cosmos3").replace("SmolVLA arm S", "SmolVLA S")
            ax.text(xpos + 0.5, -0.2, short, transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=8,
                    color=color(t, i))
            xpos += 2.6
        ax.set_xticks(xt)
        ax.set_xticklabels(xl, fontsize=7)
        ax.set_title(name, fontsize=10, loc="left", color=INK)
        if j == 0:
            ax.set_ylabel("share of the signal", fontsize=9)
    h, lab = axs[0].get_legend_handles_labels()
    if not h:
        h, lab = axs[1].get_legend_handles_labels()
    from matplotlib.patches import Patch
    h = [Patch(facecolor=CH_COLORS[g], edgecolor=INK, lw=0.5) for g in ["trans", "rot", "grip"]]
    lab = ["translation (dims 0-2)", "rotation (dims 3-5)", "gripper (dim 6)"]
    fig.legend(h, lab, frameon=False, fontsize=8, loc="lower center", ncol=3)
    parts = [label(t) for t in tags if C.load_feature_meta(t).get("complete") is False]
    fig.suptitle("Channel decomposition (env space, pooled over calls; bar outline = policy colour)"
                 + (f"; {', '.join(parts)}" if parts else ""), fontsize=10, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.07, 1, 0.94))
    if ABSENT:
        fig.text(0.01, 0.925, "no data yet: " + ", ".join(STEM_NAMES.get(t, t) for t in ABSENT), fontsize=8,
                 color=MUTED, ha="left", va="top")
    fig.savefig(out / "F4_channels.png", dpi=DPI)
    plt.close(fig)
    R.to_csv(out / "F4_channels.csv", index=False, float_format="%.6g")


# ------------------------------------------------------------------------------------------------- F5
def fig5(tags, out):
    rows = []
    for t in tags:
        p = C.RES / t / "timeliness_agg.csv"
        if not p.exists() or C.indomain_state(t) != "current":
            continue
        T = pd.read_csv(p)
        T = T[(T.protocol == "B") & (T.kind == "seen") & (T.task == "ALL")]
        for det in ["actprobe", "stac", "clock"]:
            r = T[T.detector == det]
            if not len(r) or (det == "stac" and not C.load_feature_meta(t).get("tce_defined", True)):
                continue
            r = r.iloc[0]
            rows.append(dict(tag=t, detector=det, threshold="early window (official)", fa=r.false_alarm_rate_any,
                             early=r.share_fail_before_medsucc))
            if "full_false_alarm_rate_any" in r:
                rows.append(dict(tag=t, detector=det, threshold="15 % full-episode", fa=r.full_false_alarm_rate_any,
                                 early=r.full_share_fail_before_medsucc))
    R = pd.DataFrame(rows)
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.3), sharey=True, sharex=True)
    markers = {"actprobe": ("o", "ActProbe"), "stac": ("s", "STAC-Single"), "clock": ("^", "timer (clock)")}
    for j, thr in enumerate(["early window (official)", "15 % full-episode"]):
        ax = axs[j]
        style(ax)
        for i, t in enumerate(tags):
            d = R[(R.tag == t) & (R.threshold == thr)] if len(R) else R
            for _, r in d.iterrows():
                mk, _ = markers[r.detector]
                ax.plot(100 * r.fa, 100 * r.early, mk, color=color(t, i), ms=8, mec="white", mew=0.8)
        ax.set_xlim(-2, 102)
        ax.set_ylim(-2, 102)
        ax.set_xlabel("false alarms on successes (% with any alarm, whole episode)", fontsize=9)
        if j == 0:
            ax.set_ylabel("failures alarmed before the median\nsuccess length of the task (%)", fontsize=9)
        ax.set_title(f"threshold: {thr}", fontsize=10, loc="left", color=INK)
    from matplotlib.lines import Line2D
    hs = [Line2D([], [], ls="", marker=markers[d][0], color=MUTED, ms=7, label=markers[d][1]) for d in markers]
    hs += [Line2D([], [], ls="", marker="o", color=color(t, i), ms=7, label=label(t))
           for i, t in enumerate(tags) if len(R) and (R.tag == t).any()]
    axs[1].legend(handles=hs, frameon=False, fontsize=8, loc="lower right")
    fig.suptitle("Earliness vs false alarms, protocol B seen (top-left is better; markers may overlap near 100 / 100)",
                 fontsize=10, color=INK)
    fig.tight_layout()
    foot(fig)
    fig.savefig(out / "F5_earliness.png", dpi=DPI)
    plt.close(fig)
    R.to_csv(out / "F5_earliness.csv", index=False, float_format="%.6g")


def fig6(tags, out):
    rows = []
    for t in tags:
        p = C.RES / t / "signals.csv"
        if not p.exists():
            continue
        S = pd.read_csv(p)
        S = S[(S.section == "direction") & (S.cohort == "all")] if "section" in S else S.iloc[:0]
        for r in S.itertuples():
            rows.append(dict(tag=t, signal=r.signal, window=r.window,
                             auroc_same_task=getattr(r, "auroc_same_task", np.nan),
                             note=r.note if isinstance(getattr(r, "note", None), str) else "",
                             ratio=r.ratio, n_fail=r.n_fail))
    R = pd.DataFrame(rows)
    n = len(tags) + len(ABSENT)
    fig, ax = plt.subplots(figsize=(9, 0.62 * n + 1.6))
    style(ax)
    marks = {("tce", "early"): ("o", True, "TCE, early window"), ("tce", "before_med_succ"): ("o", False,
             "TCE, before median success"), ("acm", "early"): ("s", True, "ACM, early window"),
             ("acm", "before_med_succ"): ("s", False, "ACM, before median success")}
    ylabels = []
    for i, t in enumerate(tags):
        y = n - 1 - i
        ylabels.append((y, label(t)))
        d = R[R.tag == t] if len(R) else R
        if not len(d):
            ax.text(50, y, "no signals", ha="center", va="center", fontsize=8, color=MUTED)
            continue
        if d.note.astype(bool).any():
            ax.text(50, y, d.note.iloc[0] + " — AUROCs not shown", ha="center", va="center", fontsize=8, color=MUTED,
                    bbox=dict(facecolor="white", edgecolor="none", pad=1))
            continue
        for (sig, win), (mk, filled, _) in marks.items():
            x = d[(d.signal == sig) & (d.window == win)].auroc_same_task
            if len(x) and np.isfinite(x.iloc[0]):
                off = {"early": 0.12, "before_med_succ": -0.12}[win]
                ax.plot(x.iloc[0], y + off, mk, ms=8, color=color(t, i), mfc=color(t, i) if filled else "white",
                        mew=1.6)
    for k, st in enumerate(ABSENT):
        y = n - 1 - len(tags) - k
        ylabels.append((y, STEM_NAMES.get(st, st)))
        ax.text(50, y, "no data yet", ha="center", va="center", fontsize=8, color=MUTED,
                bbox=dict(facecolor="white", edgecolor="none", pad=1))
    ax.axvline(50, color=INK, lw=0.8, ls="--", zorder=0)
    ax.set_yticks([y for y, _ in ylabels])
    ax.set_yticklabels([l_ for _, l_ in ylabels], fontsize=9)
    ax.set_ylim(-0.7, n - 0.3)
    ax.set_xlim(0, 100)
    ax.set_xlabel("same-task AUROC of the episode-mean signal (failure positive; < 50 = lower in failures)", fontsize=9)
    from matplotlib.lines import Line2D
    hs = [Line2D([], [], ls="", marker=mk, color=MUTED, mfc=MUTED if filled else "white", mew=1.6, ms=8, label=lab)
          for (mk, filled, lab) in marks.values()]
    ax.legend(handles=hs, frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2)
    ax.set_title("What the detector's two signals do in failures (same task, all episodes)", fontsize=10, loc="left",
                 color=INK)
    fig.tight_layout()
    fig.savefig(out / "F6_signal_direction.png", dpi=DPI)
    plt.close(fig)
    R.to_csv(out / "F6_signal_direction.csv", index=False, float_format="%.6g")


def fig7(tags, out):
    rows = []
    for t in tags:
        p = C.RES / t / "window_check.csv"
        if not p.exists() or C.indomain_state(t) != "current":
            continue
        W = pd.read_csv(p)
        W = W[(W.protocol == "B") & (W.kind == "seen") & (W.window.isin(["official", "train"]))]
        for r in W.itertuples():
            for det, name in [("actprobe", "ActProbe"), ("task_prior", "lookup table"), ("clock", "clock"),
                              ("stac", "STAC-Single")]:
                rows.append(dict(tag=t, window=r.window, detector=name, auroc=getattr(r, f"{det}_pooled")))
    R = pd.DataFrame(rows)
    have = [t for t in tags if len(R) and (R.tag == t).any()]
    missing = [t for t in tags if t not in have]
    if not have:
        return
    fig, axs = plt.subplots(1, len(have), figsize=(3.3 * len(have) + 0.6, 3.9), sharey=True, squeeze=False)
    dets = ["ActProbe", "lookup table", "clock", "STAC-Single"]
    for j, t in enumerate(have):
        ax = axs[0, j]
        style(ax)
        col = color(t, tags.index(t))
        for k, det in enumerate(dets):
            for w, off, hatch, alpha in [("official", -0.2, None, 1.0), ("train", 0.2, "///", 0.45)]:
                v = R[(R.tag == t) & (R.window == w) & (R.detector == det)].auroc
                if len(v):
                    ax.bar(k + off, v.iloc[0], 0.38, color=col, alpha=alpha, hatch=hatch, edgecolor=col, lw=0.8,
                           label=("official window" if w == "official" else "label-free window") if k == 0 else None)
                    ax.text(k + off, v.iloc[0] + 1, f"{v.iloc[0]:.0f}", ha="center", va="bottom", fontsize=7, color=INK)
        ax.axhline(50, color=MUTED, lw=0.8, ls=":")
        ax.set_xticks(range(len(dets)))
        ax.set_xticklabels(["ActProbe", "lookup", "clock", "STAC"], fontsize=8)
        ax.set_ylim(30, 100)
        ax.set_title(label(t), fontsize=9, loc="left", color=INK)
        if j == 0:
            ax.set_ylabel("pooled AUROC (x100), q = 0.25", fontsize=9)
            ax.legend(frameon=False, fontsize=7, loc="upper right")
    note = ("; no in-domain results: " + ", ".join(label(t) for t in missing)) if missing else ""
    fig.suptitle("Pooled early AUROC, protocol B seen: official window (longest TEST episode of the task) vs "
                 "label-free window (longest TRAINING episode)" + note, fontsize=9, color=INK)
    fig.tight_layout()
    foot(fig)
    fig.savefig(out / "F7_window.png", dpi=DPI)
    plt.close(fig)
    R.to_csv(out / "F7_window.csv", index=False, float_format="%.6g")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tags", nargs="+")
    ap.add_argument("--out", default=str(C.REPO / "figures"))
    a = ap.parse_args()
    tags = []
    for t in a.tags:
        r = resolve(t)
        (tags if r else ABSENT).append(r or t)
    a.tags = tags
    out = Path(a.out)
    if not out.is_absolute():
        out = C.REPO / out
    out.mkdir(parents=True, exist_ok=True)
    for f in [fig1, fig2, fig3, fig4, fig5, fig6, fig7]:
        f(a.tags, out)
        print("wrote", f.__name__)
    json.dump(dict(tags=a.tags, absent=ABSENT, status={t: C.status_label(C.load_feature_meta(t)) for t in a.tags}),
              open(out / "figures_meta.json", "w"), indent=1)


if __name__ == "__main__":
    main()
