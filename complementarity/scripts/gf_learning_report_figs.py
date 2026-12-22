#!/usr/bin/env python3
"""Compact main-text figures of the training-length (A) and data-amount (B) experiments of RQ4
(docs/plan/PLAN_GF_LEARNING.md, run gf_learning_v1; an exploratory training diagnostic added after all earlier
results). The full figures of the result folder (fig_A, fig_B, drawn by gf_learning_figs.py) stay unchanged and go
to the appendix; these versions are drawn at their printed size (one report column, 3.25 in) so that the smallest
lettering is at least 6.5 pt.

    python -B complementarity/scripts/gf_learning_report_figs.py --dir <result dir> --out <output dir>

<result dir> holds the tables of the single formal evaluation: history.csv.gz, selected.csv, fits.csv, metrics.csv,
contrasts.csv and manifest.json (complementarity/results/gf_learning_v1/ or the run's output directory on the
server; in the repository history.csv.gz is committed as byte parts, to be joined first with
"bash complementarity/tools/gf_learning_bigfiles.sh join"; the script checks the sha256 of every input that
manifest.json lists before reading it). Nothing else is read; no test score is computed.

Figure A (fig_gfl_A_main.pdf): for each group (GF4, GF6, GF7; true labels, all training scenes) the 15 fits whose
weights rule A100 selected (one per fold and seed; selected.csv), with their whole 100-epoch histories: median over
the 15 fits and interquartile band of the training BCE, the validation BCE and the validation within-scene AUROC
(x 100) at every epoch (counted from 1). The median epoch of the selected weights is printed (not drawn; the
caption gives it from the macro file). No curve is chosen by outcome: every group, every fold and seed, the
selected grid cell of each by the fixed rule.
Figure B (fig_gfl_B_main.pdf): top, test within-scene AUROC (x 100, rule A100) of GF4 and GF7 against the training
scenes per fold (80, 160, 240, 320), subset 1 filled with 95 % intervals and joined by lines; subsets 2 and 3 as
lighter open markers; dashed line: chance (50). Bottom, GF7 - GF4 (points) with 95 % intervals, subsets 2 and 3
lighter and open; dashed line: zero.

check_drawn: after drawing, every plotted line, band and interval is compared with values re-derived on a second
code path (csv.reader, sorted-middle median and own quartiles, the unrounded table values); the script exits 1 on any
difference above 1e-9 and prints what it compared.
"""
import argparse
import csv
import gzip
import hashlib
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

GROUPS = ["GF4", "GF6", "GF7"]
COL = {"GF4": "#2a4d8f", "GF6": "#7f7f7f", "GF7": "#980d2b"}
LS = {"GF4": "-", "GF6": "--", "GF7": ":"}
MK = {"GF4": "o", "GF6": "^", "GF7": "s"}
FRACS = [25, 50, 75, 100]
SCENES = {25: 80, 50: 160, 75: 240, 100: 320}
TOL = 1e-9


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rows(p: Path):
    op = gzip.open if p.suffix == ".gz" else open
    with op(p, "rt", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ------------------------------------------------------------------------------------------------ data
def curves(d: Path):
    """{group: (epochs, {metric: array (15, 100)}), median epoch of the A100 selection}."""
    sel = [r for r in rows(d / "selected.csv") if r["labels"] == "true" and r["fraction"] == "100"
           and r["subset"] == "0" and r["rule"] == "A100"]
    hist = {}
    want = {r["id"] for r in sel}
    for r in rows(d / "history.csv.gz"):
        if r["id"] in want:
            hist.setdefault(r["id"], []).append(r)
    out = {}
    for g in GROUPS:
        ids = [r["id"] for r in sel if r["group"] == g]
        assert len(ids) == 15, (g, len(ids))
        arr = {}
        for m in ("train_bce", "val_bce", "val_auroc"):
            a = []
            for i in ids:
                h = sorted(hist[i], key=lambda r: int(r["epoch"]))
                assert [int(r["epoch"]) for r in h] == list(range(1, 101)), i
                a.append([float(r[m]) for r in h])
            arr[m] = np.array(a)
        arr["val_auroc"] = 100 * arr["val_auroc"]
        ep = [int(r["cand_epoch"]) for r in sel if r["group"] == g]
        out[g] = (np.arange(1, 101), arr, float(np.median(ep)))
    return out


def levels(d: Path):
    met = {r["arm_id"]: r for r in rows(d / "metrics.csv")}
    con = {r["id"]: r for r in rows(d / "contrasts.csv") if r["labels"] == "true"}
    lev = {}
    for g in ("GF4", "GF7"):
        for p in FRACS:
            for u in ([0] if p == 100 else [1, 2, 3]):
                r = met[f"true-{g}-p{p:03d}-u{u}-A100"]
                lev[(g, p, u)] = tuple(100 * float(r[k]) for k in ("estimate", "ci_lo", "ci_hi"))
    dif = {}
    for p in FRACS:
        for u in ([1] if p == 100 else [1, 2, 3]):
            cid = f"B-D{p}" + ("" if u == 1 else f"-u{u}")
            r = con[cid]
            assert r["rule"] == "A100", cid
            dif[(p, u)] = tuple(100 * float(r[k]) for k in ("estimate", "ci_lo", "ci_hi"))
    return lev, dif


# ------------------------------------------------------------------------------------------------ drawing
def style():
    plt.rcParams.update({"font.size": 7, "axes.labelsize": 7, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5,
                         "legend.fontsize": 6.5, "axes.linewidth": 0.6, "xtick.major.width": 0.6,
                         "ytick.major.width": 0.6, "lines.linewidth": 1.1, "pdf.fonttype": 42,
                         "axes.spines.top": False, "axes.spines.right": False})


def fig_a(cur, out: Path):
    fig, axs = plt.subplots(3, 1, figsize=(3.25, 3.55), sharex=True)
    lab = {"train_bce": "train BCE", "val_bce": "validation BCE", "val_auroc": "validation\nwithin-scene AUROC"}
    drawn = {}
    for ax, m in zip(axs, ("train_bce", "val_bce", "val_auroc")):
        for g in GROUPS:
            x, arr, med_ep = cur[g]
            a = arr[m]
            q1, md, q3 = np.percentile(a, [25, 50, 75], axis=0)
            ax.fill_between(x, q1, q3, color=COL[g], alpha=0.18, lw=0, gid=f"band-{g}-{m}")
            ax.plot(x, md, color=COL[g], ls=LS[g], gid=f"med-{g}-{m}", label=g)
            drawn[(g, m)] = (md, q1, q3)
        ax.set_ylabel(lab[m])
        ax.grid(alpha=0.3, lw=0.4)
        if m == "val_auroc":
            ax.axhline(50, color="0.25", ls=(0, (3, 2)), lw=0.7, gid="chance")
            ax.set_ylim(45, 80)
    axs[-1].set_xlim(0, 101)
    axs[-1].set_xticks([1, 20, 40, 60, 80, 100])
    axs[-1].set_xlabel("epoch (counted from 1)")
    axs[0].legend(ncol=3, loc="upper right", frameon=False, handlelength=2.2, borderaxespad=0.1)
    fig.align_ylabels(axs)
    fig.tight_layout(pad=0.3, h_pad=0.4)
    fig.savefig(out / "fig_gfl_A_main.pdf")
    fig.savefig(out / "fig_gfl_A_main.png", dpi=300)
    return fig


OFF4 = {0: -6, 1: -6, 2: -20, 3: -14}
OFF7 = {0: 6, 1: 6, 2: 14, 3: 20}
OFFD = {1: 0, 2: 10, 3: 18}


def fig_b(lev, dif, out: Path):
    fig, axs = plt.subplots(2, 1, figsize=(3.25, 3.25), sharex=True, gridspec_kw=dict(height_ratios=[1.15, 1]))
    ax = axs[0]
    for g, off in (("GF4", OFF4), ("GF7", OFF7)):
        xs, ys = [], []
        for p in FRACS:
            for u in ([0] if p == 100 else [1, 2, 3]):
                v, lo, hi = lev[(g, p, u)]
                x = SCENES[p] + off[u]
                main = u in (0, 1)
                ax.errorbar([x], [v], yerr=[[v - lo], [hi - v]], fmt=MK[g], ms=4 if main else 3,
                            color=COL[g], mfc=COL[g] if main else "white", alpha=1 if main else 0.45,
                            elinewidth=0.9 if main else 0.7, capsize=1.5, gid=f"lev-{g}-{p}-{u}")
                if main:
                    xs.append(x)
                    ys.append(v)
        ax.plot(xs, ys, color=COL[g], lw=1.1, gid=f"line-{g}", marker=MK[g], ms=4, label=g)
    ax.legend(loc="lower right", bbox_to_anchor=(1.0, 0.115), ncol=2, frameon=False, handlelength=2.0,
              borderaxespad=0.1, columnspacing=1.2)
    ax.axhline(50, color="0.25", ls=(0, (3, 2)), lw=0.7, gid="chance")
    ax.set_ylabel("test within-scene\nAUROC (rule A100)")
    ax.set_ylim(47, 78)
    ax.grid(alpha=0.3, lw=0.4)
    ax = axs[1]
    xs, ys = [], []
    for p in FRACS:
        for u in ([1] if p == 100 else [1, 2, 3]):
            v, lo, hi = dif[(p, u)]
            x = SCENES[p] + OFFD[u]
            main = u == 1
            ax.errorbar([x], [v], yerr=[[v - lo], [hi - v]], fmt="D", ms=3.5 if main else 3, color="0.15",
                        mfc="0.15" if main else "white", alpha=1 if main else 0.45,
                        elinewidth=0.9 if main else 0.7, capsize=1.5, gid=f"dif-{p}-{u}")
            if main:
                xs.append(x)
                ys.append(v)
    ax.plot(xs, ys, color="0.15", lw=1.1, gid="line-dif")
    ax.axhline(0, color="0.25", ls=(0, (3, 2)), lw=0.7, gid="zero")
    ax.set_ylabel("GF7 $-$ GF4 (points)")
    ax.grid(alpha=0.3, lw=0.4)
    ax.set_xticks([80, 160, 240, 320])
    ax.set_xticklabels(["80\n(25%)", "160\n(50%)", "240\n(75%)", "320\n(100%)"])
    ax.set_xlim(52, 352)
    ax.set_xlabel("training scenes per fold")
    fig.align_ylabels(axs)
    fig.tight_layout(pad=0.3, h_pad=0.5)
    fig.savefig(out / "fig_gfl_B_main.pdf")
    fig.savefig(out / "fig_gfl_B_main.png", dpi=300)
    return fig


# ------------------------------------------------------------------------------------------------ check_drawn
def second_path(d: Path):
    """Expected values from csv.reader with positional columns, sorted-middle median and own quartiles."""
    def table(p):
        op = gzip.open if p.suffix == ".gz" else open
        with op(p, "rt", newline="", encoding="utf-8") as f:
            rd = csv.reader(f)
            h = next(rd)
            return {k: n for n, k in enumerate(h)}, list(rd)

    def q(vals, f):  # linear interpolation between order statistics (numpy's default), written out
        s = sorted(vals)
        pos = f * (len(s) - 1)
        lo = int(pos)
        return s[lo] + (s[min(lo + 1, len(s) - 1)] - s[lo]) * (pos - lo)

    ix, fr = table(d / "fits.csv")
    ids = {g: [x[ix["id"]] for x in fr if x[ix["labels"]] == "true" and x[ix["fraction"]] == "100"
               and x[ix["group"]] == g and x[ix["selected_A100"]] == "1"] for g in GROUPS}
    sel_ep = {g: sorted(int(x[ix["a100_epoch"]]) for x in fr if x[ix["id"]] in ids[g]) for g in GROUPS}
    ih, hr = table(d / "history.csv.gz")
    col = {"train_bce": ih["train_bce"], "val_bce": ih["val_bce"], "val_auroc": ih["val_auroc"]}
    per = {}
    for x in hr:
        for g in GROUPS:
            if x[ih["id"]] in ids[g]:
                per.setdefault((g, int(x[ih["epoch"]])), []).append(x)
    exp = {}
    for g in GROUPS:
        for m, c in col.items():
            sc = 100 if m == "val_auroc" else 1
            med, q1, q3 = [], [], []
            for e in range(1, 101):
                v = [sc * float(x[c]) for x in per[(g, e)]]
                assert len(v) == 15
                med.append(q(v, 0.5))
                q1.append(q(v, 0.25))
                q3.append(q(v, 0.75))
            exp[("A", g, m)] = (med, q1, q3)
        exp[("A-sel", g)] = (sel_ep[g][7], exp[("A", g, "val_bce")][0][sel_ep[g][7] - 1])
    im, mr = table(d / "metrics.csv")
    for x in mr:
        a = x[im["arm_id"]].split("-")
        if a[0] == "true" and a[-1] == "A100" and a[3] in ("u0", "u1", "u2", "u3") and a[1] in ("GF4", "GF7"):
            exp[("B-lev", a[1], int(a[2][1:]), int(a[3][1:]))] = tuple(
                100 * float(x[im[k]]) for k in ("estimate", "ci_lo", "ci_hi"))
    ic, cr = table(d / "contrasts.csv")
    for x in cr:
        cid = x[ic["id"]]
        if x[ic["labels"]] != "true" or not cid.startswith("B-D") or cid.startswith("B-DD") or "pool" in cid:
            continue
        p = int(cid.split("-")[1][1:])
        u = int(cid.split("-u")[1]) if "-u" in cid else 1
        exp[("B-dif", p, u)] = tuple(100 * float(x[ic[k]]) for k in ("estimate", "ci_lo", "ci_hi"))
    return exp


def errbar_vals(ax, gid):
    """(x, y, lo, hi) of an errorbar container whose marker line has this gid."""
    for c in ax.containers:
        ln = c.lines[0]
        if ln.get_gid() == gid:
            seg = c.lines[2][0].get_segments()[0]
            return ln.get_xdata()[0], ln.get_ydata()[0], seg[0][1], seg[1][1]
    raise KeyError(gid)


def check_drawn(fa, fb, d: Path) -> int:
    exp = second_path(d)
    bad, n = [], 0

    def cmp(what, got, want):
        nonlocal n
        got, want = np.asarray(got, float), np.asarray(want, float)
        n += got.size
        if got.shape != want.shape or np.max(np.abs(got - want)) > TOL:
            bad.append(what)

    for ax, m in zip(fa.axes, ("train_bce", "val_bce", "val_auroc")):
        lines = {ln.get_gid(): ln for ln in ax.lines}
        polys = {p.get_gid(): p for p in ax.collections}
        assert sorted(k for k in lines if k and k.startswith("med-")) == sorted(f"med-{g}-{m}" for g in GROUPS)
        for g in GROUPS:
            med, q1, q3 = exp[("A", g, m)]
            ln = lines[f"med-{g}-{m}"]
            cmp(f"A {g} {m} x", ln.get_xdata(), np.arange(1, 101))
            cmp(f"A {g} {m} median", ln.get_ydata(), med)
            path = polys[f"band-{g}-{m}"].get_paths()[0].vertices
            ys = path[:, 1]
            cmp(f"A {g} {m} band", [min(ys), max(ys)], [min(q1), max(q3)])
        if m == "val_auroc":
            cmp("A chance", lines["chance"].get_ydata(), [50, 50])
    ax0, ax1 = fb.axes
    for g, off in (("GF4", OFF4), ("GF7", OFF7)):
        for p in FRACS:
            for u in ([0] if p == 100 else [1, 2, 3]):
                x, y, lo, hi = errbar_vals(ax0, f"lev-{g}-{p}-{u}")
                cmp(f"B level {g} {p} {u}", [x, y, lo, hi], [SCENES[p] + off[u], *exp[("B-lev", g, p, u)]])
        ln = {a.get_gid(): a for a in ax0.lines}[f"line-{g}"]
        cmp(f"B line {g}", ln.get_ydata(), [exp[("B-lev", g, p, 0 if p == 100 else 1)][0] for p in FRACS])
    for p in FRACS:
        for u in ([1] if p == 100 else [1, 2, 3]):
            x, y, lo, hi = errbar_vals(ax1, f"dif-{p}-{u}")
            cmp(f"B diff {p} {u}", [x, y, lo, hi], [SCENES[p] + OFFD[u], *exp[("B-dif", p, u)]])
    cmp("B chance", {a.get_gid(): a for a in ax0.lines}["chance"].get_ydata(), [50, 50])
    cmp("B zero", {a.get_gid(): a for a in ax1.lines}["zero"].get_ydata(), [0, 0])
    n_lev = sum(1 for k in exp if k[0] == "B-lev")
    n_dif = sum(1 for k in exp if k[0] == "B-dif")
    print(f"check_drawn: {n} values compared (figure A: 3 groups x 3 rows, median line, band range; "
          f"figure B: {n_lev} levels, {n_dif} differences, lines, chance and zero); "
          f"{'all within ' + str(TOL) if not bad else 'DIFFERENCES: ' + ', '.join(bad)}")
    for g in GROUPS:
        print(f"  {g}: median selected epoch (A100) {exp[('A-sel', g)][0]}")
    return 1 if bad else 0


def main(argv) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    d, out = Path(a.dir), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    files = json.loads((d / "manifest.json").read_text())["files"]
    for name in ("history.csv.gz", "selected.csv", "fits.csv", "metrics.csv", "contrasts.csv"):
        got = sha256(d / name)
        assert got == files[name], f"{name}: sha256 {got} differs from manifest.json"
        print(f"input {name}: sha256 {got[:12]}... equals manifest.json")
    style()
    cur = curves(d)
    lev, dif = levels(d)
    fa = fig_a(cur, out)
    fb = fig_b(lev, dif, out)
    return check_drawn(fa, fb, d)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
