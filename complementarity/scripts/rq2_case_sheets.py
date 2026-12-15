"""RQ2 representative cases (W8a): contact sheets of chosen same-scene pairs, the compact figure fig_cases, and the
timing of the failure event relative to the cutoffs for all matched pairs at c = 13.

  source complementarity/env.sh
  CUDA_VISIBLE_DEVICES= nice -n 10 $COMP_PY -B complementarity/scripts/rq2_case_sheets.py        # about a minute, CPU

Inputs (read only):
  complementarity/results/02_rq2/cases_c13.csv, cases_c13_candidates.csv   (rq2_cases.py, part D2)
  $COMP_WORK/frames/<stem>.npz        agent-view images of the first min(n_calls, 25) policy calls, call_t
  per-call scores and calibration sets through comp.data / comp.fusion (the same numeric path as rq2_cases.py)
  episode files of the audit root (only the array call_t, for events after call 24)

Selection rule (fixed before any picture was drawn; no hand-picking):
  failure types   grasp_fail ("missed grasp"), lost_object ("dropped object"), stall ("stalled motion")
  overlap cells   both_right, only_stac_right, only_safe_right, both_wrong; the cell "tie" has no candidates (its
                  selection margin is undefined in rq2_cases.py), so it is not shown
  per (type, cell) the candidate of candidate_rank 1. A candidate is skipped only if its frames file is missing.
  compact figure  per type, the rank-1 candidate of the two "only one monitor right" cells with the larger
                  selection margin (same rule for all three types).

Score curves: for every call k = 0..24 the score at cutoff k + 1 (running max over calls 0..k) converted to the
percentile used for fusion: mid-rank in the calibration set of the episode's test fold at that cutoff (validation
part, episodes still running at cutoff k + 1; comp.fusion). SAFE-LSTM = seed ensemble (per-call mean of the three
training seeds of the test-fold model, as rq2_cases.py). A curve stops at the episode's last call. At k = 12 the
values equal the percentiles of cases_c13.csv (checked).

Event timing: the failure event of a failing rollout (label field t_event, environment step) lies AFTER the window
of cutoff c if t_event > call_t[c - 1], the step of the last image (and the last action chunk) the monitors see at
c. The part-2 convention (event call floor(t_event / 10) >= c) is given as a second column.

Outputs in $COMP_WORK/out/02_rq2_cases/:
  chosen_pairs.csv      the chosen pairs (one row per type x cell) with scores, percentiles and event timing
  curves_chosen.csv     per-call raw scores and percentiles of both replicates of every chosen pair
  event_timing.csv      share of the 1,190 pairs whose failure event lies after the c = 13 and c = 25 windows, by type
  run_info.json         checks
  figures/sheet_<type>.png, figures/fig_cases.pdf, figures/fig_cases.png
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import data as CD  # noqa: E402
from comp import fusion as FU  # noqa: E402
from comp import render as R  # noqa: E402

TYPES = ("grasp_fail", "lost_object", "stall")
SHOWN = {"grasp_fail": "missed grasp", "lost_object": "dropped object", "stall": "stalled motion"}
CELLS = ("both_right", "only_stac_right", "only_safe_right", "both_wrong")
CELL_TXT = {"both_right": "both right", "only_stac_right": "only STAC-Single right",
            "only_safe_right": "only SAFE-LSTM right", "both_wrong": "both wrong"}
C_MAIN, C_SECOND, N_MAX = 13, 25, 25
SHEET_CALLS = (0, 4, 8, 12, 16, 20, 24)
FIG_CALLS = (0, 12, 24)
COL = {"stac": "#E69F00", "safe": "#0072B2", "grey": "#777777"}     # Okabe-Ito, as rq2_figures.py
plt.rcParams.update({"font.size": 7, "axes.titlesize": 7, "axes.labelsize": 7, "legend.fontsize": 7,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "pdf.fonttype": 42, "axes.spines.top": False,
                     "axes.spines.right": False, "font.family": "DejaVu Sans"})


def short_task(t: str) -> str:
    return t.split("/", 1)[-1]


# ------------------------------------------------------------------ percentile curves
class Curves:
    """Per-call percentile curves (running max at cutoff k + 1, fusion calibration of the test fold)."""

    def __init__(self):
        m = FU.meta()
        self.keys, self.tf, self.n_calls = m["keys"], m["test_fold"], m["n_calls"]
        self.pos = {k: i for i, k in enumerate(self.keys)}
        z = FU.allfolds("safe_lstm")
        ens = z["scores"].mean(1)                                     # (5 folds, total calls)
        self.F = {"stac": [], "safe": []}                             # per cutoff: (5, 3000)
        self.calib = []
        for cc in range(1, N_MAX + 1):
            self.F["stac"].append(FU.fold_scores("stac_single", cc)[:, 0, :])
            self.F["safe"].append(FU._rmax_at(ens, z["off"], cc))
            self.calib.append([FU.calib_mask(cc, k, "val") for k in range(FU.N_FOLDS)])

    def curve(self, key: str, det: str) -> tuple[np.ndarray, np.ndarray]:
        i = self.pos[key]
        f = self.tf[i]
        raw, pct = np.full(N_MAX, np.nan), np.full(N_MAX, np.nan)
        for k in range(min(N_MAX, self.n_calls[i])):
            Fk = self.F[det][k]
            raw[k] = Fk[f, i]
            tol = FU.TOL_RAW["stac_single" if det == "stac" else "safe_lstm"]
            pct[k] = FU.midrank(np.array([raw[k]]), Fk[f, self.calib[k][f]], tol)[0]
        return raw, pct


# ------------------------------------------------------------------ data helpers
def frames(stem: str) -> dict:
    z = np.load(Path(os.environ["COMP_WORK"]) / "frames" / f"{stem}.npz")
    return dict(agent=z["agent"], call_t=z["call_t"])


def event_call(t_event, call_t_full: np.ndarray):
    """Index of the last call whose observation step is <= t_event (the chunk running when the event happens)."""
    if t_event is None or not np.isfinite(t_event):
        return None
    return int(np.searchsorted(call_t_full, t_event, side="right") - 1)


def timing_text(r) -> str:
    if not np.isfinite(r.fail_t_event):
        return "no event step in the label"
    t, ce = int(r.fail_t_event), int(r.event_call)
    if r.event_after_c13 == 0:
        where = "inside the c = 13 window"
    elif r.event_after_c25 == 0:
        where = "after the c = 13 window, inside c = 25"
    else:
        where = "after the c = 25 window"
    return f"failure event at step {t} (call {ce}): {where}"


# ------------------------------------------------------------------ drawing
def draw_curves(ax, cv: pd.DataFrame, r, xmax=24, legend=False, small=False):
    for det, col in (("stac", COL["stac"]), ("safe", COL["safe"])):
        for rep, ls in (("fail", "-"), ("success", "--")):
            d = cv[(cv.replicate == rep)]
            ax.plot(d.call, d[f"{det}_pct"], ls=ls, color=col, lw=1.0 if small else 1.2,
                    label=f"{'STAC-Single' if det == 'stac' else 'SAFE-LSTM'}, {'failing' if rep == 'fail' else 'successful'}")
    ax.axvline(C_MAIN - 0.5, color="k", lw=0.8, ls=":")
    ax.text(C_MAIN - 0.5, 1.02, "c = 13", ha="center", va="bottom", fontsize=7, transform=ax.get_xaxis_transform())
    if np.isfinite(r.fail_t_event):
        xe = r.fail_t_event / 10.0
        if xe <= xmax + 0.5:
            ax.plot([xe], [-0.04], marker="^", color="k", ms=4, clip_on=False, transform=ax.get_xaxis_transform())
    ax.set_xlim(-0.5, xmax + 0.5)
    ax.set_ylim(0, 1)
    ax.set_yticks([0, 0.5, 1])
    ax.set_xticks([0, 12, 24] if small else [0, 4, 8, 12, 16, 20, 24])
    if legend:
        ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), frameon=False, handlelength=2.2)


def show_frame(ax, fr: dict, k: int, label: str | None, fontsize=7):
    n = len(fr["agent"])
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(True)
        s.set_linewidth(0.4)
    if k < n:
        ax.imshow(fr["agent"][k], interpolation="bilinear")
    else:
        ax.set_facecolor("#EEEEEE")
        ax.text(0.5, 0.5, f"ended\n(success,\n{n} calls)", ha="center", va="center", fontsize=fontsize,
                transform=ax.transAxes)
    if label:
        ax.set_title(label, fontsize=fontsize, pad=1.5)


def verdict(r) -> str:
    s = "right" if r.stac_value == 1 else ("tie" if r.stac_value == 0.5 else "wrong")
    f = "right" if r.safe_ens_value == 1 else ("tie" if r.safe_ens_value == 0.5 else "wrong")
    return f"at c = 13: STAC-Single {s} (percentile failing {r.stac_pct_fail:.2f} vs successful " \
           f"{r.stac_pct_success:.2f}); SAFE-LSTM {f} ({r.safe_pct_fail:.2f} vs {r.safe_pct_success:.2f})"


class Inch:
    """Axes placed in inches from the top-left corner of a figure of size (W, H) inches."""

    def __init__(self, fig, W, H):
        self.fig, self.W, self.H = fig, W, H

    def ax(self, x, y_top, w, h):
        return self.fig.add_axes([x / self.W, 1 - (y_top + h) / self.H, w / self.W, h / self.H])

    def text(self, x, y_top, s, **kw):
        return self.fig.text(x / self.W, 1 - y_top / self.H, s, **kw)


def save_png(fig, path: Path, dpi: int, limit: int = 780_000):
    """PNG under `limit` bytes: full colour if small enough, otherwise an adaptive 256-colour palette."""
    import io

    from PIL import Image
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi)
    if buf.tell() <= limit:
        path.write_bytes(buf.getvalue())
        return
    buf.seek(0)
    im = Image.open(buf).convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    im.save(path, optimize=True)


def sheet(ftype: str, rows: pd.DataFrame, curves: pd.DataFrame, fr: dict, path: Path):
    n, nc = len(rows), len(SHEET_CALLS)
    fw, gapf, x0 = 1.3, 0.05, 0.75
    W = x0 + nc * (fw + gapf) + 0.2
    ph = 0.95 + 0.2 + 2 * fw + 0.08 + 0.35 + 1.5 + 0.45 + 0.3
    top = 0.45
    H = top + n * ph
    fig = plt.figure(figsize=(W, H))
    L = Inch(fig, W, H)
    hs = [plt.Line2D([], [], color=COL["stac"], lw=1.4), plt.Line2D([], [], color=COL["safe"], lw=1.4),
          plt.Line2D([], [], color="k", lw=1.2), plt.Line2D([], [], color="k", lw=1.2, ls="--"),
          plt.Line2D([], [], color="k", lw=0, marker="^", ms=5)]
    fig.legend(hs, ["STAC-Single", "SAFE-LSTM (seed ensemble)", "failing replicate", "successful replicate",
                    "failure event (env step / 10)"], loc="upper center", ncol=5, frameon=False,
               bbox_to_anchor=(0.5, 1 - 0.05 / H), fontsize=8)
    for j, (_, r) in enumerate(rows.iterrows()):
        y = top + j * ph
        L.text(0.1, y + 0.18, f"{SHOWN[ftype]} | {CELL_TXT[r.overlap_cell]} (candidate rank {r.candidate_rank})",
               fontsize=8, weight="bold", va="baseline")
        L.text(0.1, y + 0.40, f"task {r.task_id}: {short_task(r.task)}, init {r.init}", fontsize=8, va="baseline")
        L.text(0.1, y + 0.60, verdict(r), fontsize=8, va="baseline")
        L.text(0.1, y + 0.80, timing_text(r) + f" (windows end at step {10 * (C_MAIN - 1)} for c = 13 and "
               f"{10 * (C_SECOND - 1)} for c = 25)", fontsize=8, va="baseline")
        yf = y + 0.95 + 0.2
        for row, (rep, key_col, seed) in enumerate((("failing", "fail_stem", r.fail_seed),
                                                    ("successful", "success_stem", r.success_seed))):
            for q, k in enumerate(SHEET_CALLS):
                ax = L.ax(x0 + q * (fw + gapf), yf + row * (fw + 0.08), fw, fw)
                show_frame(ax, fr[r[key_col]], k, f"call {k} (step {10 * k})" if row == 0 else None, fontsize=8)
                if q == 0:
                    ax.set_ylabel(f"{rep}\nnoise seed {seed}", fontsize=8)
        yc = yf + 2 * fw + 0.08 + 0.35
        ax = L.ax(x0, yc, nc * (fw + gapf) - gapf, 1.5)
        draw_curves(ax, curves[curves.case_id == r.case_id], r)
        ax.set_xlabel("policy call k (score = running max over calls 0..k)", fontsize=8)
        ax.set_ylabel("percentile\n(calibration set)", fontsize=8)
    save_png(fig, path, dpi=80)
    plt.close(fig)


def compact(rows: pd.DataFrame, curves: pd.DataFrame, fr: dict, d: Path):
    cm = 1 / 2.54
    W, H = 17 * cm, 6 * cm
    fig = plt.figure(figsize=(W, H))
    L = Inch(fig, W, H)
    left, strip, gap = 0.62 * cm, 5.2 * cm, 0.33 * cm
    fw, fg = 1.33 * cm, 0.04 * cm
    y_lab, y_f = 0.30 * cm, 0.62 * cm
    y_c, hc = y_f + 2 * fw + fg + 0.32 * cm, 1.3 * cm
    for j, (_, r) in enumerate(rows.iterrows()):
        x0 = left + j * (strip + gap)
        L.text(x0, y_lab, f"{SHOWN[r.fail_type]}: {CELL_TXT[r.overlap_cell]}", fontsize=7, va="baseline")
        for row, key_col in enumerate(("fail_stem", "success_stem")):
            for q, k in enumerate(FIG_CALLS):
                ax = L.ax(x0 + q * (fw + fg), y_f + row * (fw + fg), fw, fw)
                show_frame(ax, fr[r[key_col]], k, None, fontsize=7)
                if row == 0:
                    ax.text(0.03, 0.97, f"call {k}", transform=ax.transAxes, ha="left", va="top", fontsize=7,
                            color="white", bbox=dict(boxstyle="square,pad=0.1", fc="black", ec="none", alpha=0.6))
                if q == 0 and j == 0:
                    ax.set_ylabel("fail" if row == 0 else "success", fontsize=7, labelpad=2)
        if np.isfinite(r.fail_t_event):
            ev = f"failure\nevent:\nstep {int(r.fail_t_event)}\n(call {int(r.event_call)})"
        else:
            ev = "no event\nstep"
        L.text(x0 + 3 * (fw + fg) + 0.06 * cm, y_f + fw + fg / 2, ev, fontsize=7, va="center", ha="left",
               linespacing=1.1)
        ax = L.ax(x0, y_c, strip - 0.15 * cm, hc)
        draw_curves(ax, curves[curves.case_id == r.case_id], r, small=True)
        ax.tick_params(length=2, pad=1)
        ax.set_yticks([0, 0.5, 1], ["0", ".5", "1"])
        if j == 0:
            ax.set_ylabel("percentile", fontsize=7, labelpad=1)
            ax.set_xlabel("policy call", fontsize=7, labelpad=0)
    hs = [plt.Line2D([], [], color=COL["stac"], lw=1.2), plt.Line2D([], [], color=COL["safe"], lw=1.2),
          plt.Line2D([], [], color="k", lw=1.0), plt.Line2D([], [], color="k", lw=1.0, ls="--")]
    fig.legend(hs, ["STAC-Single", "SAFE-LSTM", "failing", "successful"], loc="lower left", ncol=4,
               frameon=False, bbox_to_anchor=(0.36, -0.02), handlelength=2.0, columnspacing=1.0, fontsize=7)
    fig.savefig(d / "fig_cases.pdf", dpi=300)                     # dpi = resolution of the embedded frames
    save_png(fig, d / "fig_cases.png", dpi=300)
    plt.close(fig)


# ------------------------------------------------------------------ main
def main():
    root = Path(os.environ["COMP_ROOT"])
    od = Path(os.environ["COMP_WORK"]) / "out" / "02_rq2_cases"
    (od / "figures").mkdir(parents=True, exist_ok=True)
    src = root / "results" / "02_rq2"
    allp = pd.read_csv(src / "cases_c13.csv")
    cand = pd.read_csv(src / "cases_c13_candidates.csv")
    assert len(allp) == 1190
    eps = {e["key"]: e for e in R.l10_episodes()}
    E = CD.episodes().set_index("key")

    # ---- event timing of all 1,190 pairs
    ct = {}
    for k in allp.fail_key.unique():
        t = frames(eps[k]["stem"])["call_t"]
        assert len(t) == N_MAX and np.all(np.diff(t) > 0), k
        ct[k] = t
    allp["t_last_c13"] = [ct[k][C_MAIN - 1] for k in allp.fail_key]
    allp["t_last_c25"] = [ct[k][C_SECOND - 1] for k in allp.fail_key]
    has = allp.fail_t_event.notna()
    allp["after13"] = np.where(has, (allp.fail_t_event > allp.t_last_c13).astype(float), np.nan)
    allp["after25"] = np.where(has, (allp.fail_t_event > allp.t_last_c25).astype(float), np.nan)
    allp["after13_p2"] = np.where(has, (np.floor(allp.fail_t_event / 10) >= C_MAIN).astype(float), np.nan)
    allp["after25_p2"] = np.where(has, (np.floor(allp.fail_t_event / 10) >= C_SECOND).astype(float), np.nan)
    trows = []
    groups = [(t, allp[allp.fail_type == t]) for t in TYPES] + \
             [("other types", allp[~allp.fail_type.isin(TYPES)]), ("all", allp)]
    for name, g in groups:
        h = g[g.fail_t_event.notna()]
        trows.append(dict(
            fail_type=name, shown_as=SHOWN.get(name, name), n_pairs=len(g), n_scenes=g.cell.nunique(),
            n_with_event=len(h), n_no_event=len(g) - len(h),
            n_after_c13=int(h.after13.sum()), n_after_c25=int(h.after25.sum()),
            share_after_c13_of_all=h.after13.sum() / len(g), share_after_c25_of_all=h.after25.sum() / len(g),
            share_after_c13_of_with_event=h.after13.mean() if len(h) else np.nan,
            share_after_c25_of_with_event=h.after25.mean() if len(h) else np.nan,
            share_after_c13_of_with_event_part2_convention=h.after13_p2.mean() if len(h) else np.nan,
            share_after_c25_of_with_event_part2_convention=h.after25_p2.mean() if len(h) else np.nan,
            median_t_event=h.fail_t_event.median() if len(h) else np.nan))
    timing = pd.DataFrame(trows)
    timing.to_csv(od / "event_timing.csv", index=False, float_format="%.6g")

    # ---- chosen pairs
    chosen, notes = [], []
    for ft in TYPES:
        for cl in CELLS:
            g = cand[(cand.fail_type == ft) & (cand.overlap_cell == cl)].sort_values("candidate_rank")
            if g.empty:
                notes.append(f"{ft} x {cl}: no candidate")
                continue
            for _, r in g.iterrows():
                ok = all((Path(os.environ["COMP_WORK"]) / "frames" / f"{eps[k]['stem']}.npz").exists()
                         for k in (r.fail_key, r.success_key))
                if ok:
                    chosen.append(r)
                    break
                notes.append(f"{ft} x {cl}: skipped rank {r.candidate_rank} (frames file missing)")
    ch = pd.DataFrame(chosen).reset_index(drop=True)
    ch["case_id"] = [f"{r.fail_type}__{r.overlap_cell}" for _, r in ch.iterrows()]
    ch["task_id"] = [int(E.loc[k, "task_id"]) if "task_id" in E.columns else eps[k]["task_id"] for k in ch.fail_key]
    ch["fail_seed"] = [eps[k]["seed"] for k in ch.fail_key]
    ch["success_seed"] = [eps[k]["seed"] for k in ch.success_key]
    ch["fail_stem"] = [eps[k]["stem"] for k in ch.fail_key]
    ch["success_stem"] = [eps[k]["stem"] for k in ch.success_key]
    ech, a13, a25 = [], [], []
    for _, r in ch.iterrows():
        full_t = np.load(eps[r.fail_key]["path"])["call_t"]                 # read only
        assert np.array_equal(full_t[:N_MAX], ct[r.fail_key])
        ech.append(event_call(r.fail_t_event, full_t))
        a13.append(np.nan if not np.isfinite(r.fail_t_event) else int(r.fail_t_event > full_t[C_MAIN - 1]))
        a25.append(np.nan if not np.isfinite(r.fail_t_event) else int(r.fail_t_event > full_t[C_SECOND - 1]))
    ch["event_call"], ch["event_after_c13"], ch["event_after_c25"] = ech, a13, a25
    # compact-figure rule: per type, the "only one monitor right" candidate with the larger selection margin
    ch["in_fig_cases"] = 0
    for ft in TYPES:
        g = ch[(ch.fail_type == ft) & ch.overlap_cell.isin(["only_stac_right", "only_safe_right"])]
        if len(g):
            ch.loc[g.selection_margin.idxmax(), "in_fig_cases"] = 1
        else:
            notes.append(f"{ft}: no 'only one right' candidate; compact figure uses both_right")
            ch.loc[ch[(ch.fail_type == ft) & (ch.overlap_cell == "both_right")].index[0], "in_fig_cases"] = 1
    ch["timing"] = [timing_text(r) for _, r in ch.iterrows()]

    # ---- curves
    cvs = Curves()
    crow, dev = [], 0.0
    for _, r in ch.iterrows():
        for rep, key in (("fail", r.fail_key), ("success", r.success_key)):
            rs, ps = cvs.curve(key, "stac")
            rf, pf = cvs.curve(key, "safe")
            for k in range(N_MAX):
                if np.isfinite(ps[k]):
                    crow.append(dict(case_id=r.case_id, replicate=rep, key=key, call=k, step=10 * k,
                                     stac_raw=rs[k], stac_pct=ps[k], safe_raw=rf[k], safe_pct=pf[k]))
            dev = max(dev, abs(ps[C_MAIN - 1] - r[f"stac_pct_{rep}"]), abs(pf[C_MAIN - 1] - r[f"safe_pct_{rep}"]),
                      abs(rs[C_MAIN - 1] - r[f"stac_score_{rep}"]), abs(rf[C_MAIN - 1] - r[f"safe_ens_score_{rep}"]))
    curves = pd.DataFrame(crow)
    assert dev < 1e-5, f"curve at c = 13 differs from cases_c13.csv by {dev}"
    curves.to_csv(od / "curves_chosen.csv", index=False, float_format="%.6g")
    keep = ["case_id", "fail_type", "shown_as", "overlap_cell", "candidate_rank", "selection_margin", "in_fig_cases",
            "task_id", "task", "init", "fail_key", "success_key", "fail_seed", "success_seed", "fail_n_calls",
            "success_n_calls", "stac_score_fail", "stac_score_success", "safe_ens_score_fail",
            "safe_ens_score_success", "stac_pct_fail", "stac_pct_success", "safe_pct_fail", "safe_pct_success",
            "stac_value", "safe_ens_value", "safe_majority_right", "fail_t_event", "event_call", "event_after_c13",
            "event_after_c25", "timing"]
    ch[keep].to_csv(od / "chosen_pairs.csv", index=False, float_format="%.6g")

    # ---- figures
    stems = set(ch.fail_stem) | set(ch.success_stem)
    fr = {s: frames(s) for s in stems}
    for s in stems:
        assert np.array_equal(fr[s]["agent"][0].shape, (256, 256, 3))
    # same scene -> identical first image (reported, not asserted)
    same0 = {r.case_id: bool(np.array_equal(fr[r.fail_stem]["agent"][0], fr[r.success_stem]["agent"][0]))
             for _, r in ch.iterrows()}
    for ft in TYPES:
        sheet(ft, ch[ch.fail_type == ft], curves, fr, od / "figures" / f"sheet_{ft}.png")
    compact(ch[ch.in_fig_cases == 1].set_index("fail_type").loc[list(TYPES)].reset_index(), curves, fr,
            od / "figures")
    info = dict(n_pairs=len(allp), n_chosen=len(ch), notes=notes, max_dev_curve_vs_cases_csv=dev,
                identical_first_agent_image=same0,
                fig_sizes_bytes={p.name: p.stat().st_size for p in sorted((od / "figures").iterdir())})
    (od / "run_info.json").write_text(json.dumps(info, indent=1))
    print(timing.to_string())
    print(ch[["case_id", "candidate_rank", "in_fig_cases", "fail_t_event", "event_call", "timing"]].to_string())
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    sys.exit(main())
