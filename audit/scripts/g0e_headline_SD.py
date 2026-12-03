"""[exp-G0E] Headline numbers of stage S-D (campaign 4 displacement, review controls, re-plan 5 / campaign 5, image
noise / campaign 7, displaced-scene replicates / campaign 8), before -> after, with intervals and a DR1 column, the
claim-level changes (sign of a difference, interval of a difference moving across zero) and the inputs of the
registered predictions Q13-Q27. Writes results/gpu0_rerun/headline_S-D.md (and a csv of the rows).
  python scripts/g0e_headline_SD.py [--after results] [--before results_before_gpu0_rerun] [--out FILE]
DR1 (predictions.tsv): (2) a number counts as changed if it differs at the precision printed in the draft (section 1:
the spec's digits = the drafts' printed precision; section 2: the precision stated in the row: correlations 3 decimals,
percentages and points 1 decimal, counts exact); (3) a claim counts as changed if an interval statement of a
difference moves between excluding and including zero or the sign (= order of two conditions) of a difference
reverses (section 4) -- registered verdicts are not evaluated here: section 3 gives value, registered range and
inside / outside only. CPU only, read-only on both roots.
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import argparse
import csv
import json
import math
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(_AUDIT_ROOT)
sys.path.insert(0, str(RUN / "scripts"))
import g0b_headline as H  # noqa: E402

DIRS = ["perturb", "perturb_rep", "replan", "review_controls", "sensor"]
_c = {}
OTHER_FLIPS = []    # interval statements of quantities that are not differences (correlations, rates) crossing zero


def rd(p):
    p = Path(p)
    if p not in _c:
        with open(p) as fh:
            skip = 1 if fh.readline().lstrip("#* ").startswith("PARTIAL") else 0
        _c[p] = pd.read_csv(p, skiprows=skip)
    return _c[p]


def zs(lo, hi):
    if lo is None or hi is None or (isinstance(lo, float) and math.isnan(lo)) or (isinstance(hi, float) and math.isnan(hi)):
        return None
    return "excl0+" if lo > 0 else ("excl0-" if hi < 0 else "incl0")


def fmt(x, d, sign=False):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    return f"{x:+.{d}f}" if sign else f"{x:.{d}f}"


class Rows:
    def __init__(self, A, B):
        self.A, self.B = A, B
        self.rows = []          # dict(name, before, after, changed, claim, why)

    def one(self, root, f, flt, col, scale):
        df = rd(root / f)
        m = pd.Series(True, index=df.index)
        for k, v in flt.items():
            m &= df[k].astype(str) == str(v)
        d = df[m]
        if len(d) != 1:
            raise ValueError(f"{f} {flt}: {len(d)} rows")
        r = d.iloc[0]
        g = lambda c: (float(r[c]) * scale) if c in d.columns and not pd.isna(r[c]) else None
        out = dict(v=g(col))
        for kind in ("init", "task"):
            out[kind] = (g(f"{col}_{kind}_lo"), g(f"{col}_{kind}_hi"))
        out["ci"] = (None, None)
        if out["init"] == (None, None) and f"{col}_lo" in d.columns:
            out["ci"] = (g(f"{col}_lo"), g(f"{col}_hi"))        # bootstrap type not in the column name
        if out["init"] == (None, None) and out["ci"] == (None, None) and "init_lo" in d.columns:
            out["init"] = (g("init_lo"), g("init_hi"))         # one value column per file (A2 / A4 style)
            out["task"] = (g("task_lo"), g("task_hi")) if "task_lo" in d.columns else (None, None)
        n = {c: r[c] for c in ("scenes", "n_pairs", "pairs", "noisy_pairs", "displaced_pairs", "r5_pairs", "diff_pairs")
             if c in d.columns and isinstance(r[c], (int, float, np.integer, np.floating)) and not pd.isna(r[c])}
        return out, n

    def add(self, name, f, flt, col, scale=1.0, d=3, diff=False):
        if (self.B / f).exists() and (self.B / f).stat().st_size <= 1:
            try:
                a, na = self.one(self.A, f, flt, col, scale)
                af = fmt(a["v"], d, diff) + "".join(f" [{k} {fmt(a[k][0], d, diff)}, {fmt(a[k][1], d, diff)}]"
                                                     for k in ("init", "task", "ci") if a[k][0] is not None)
            except Exception as e:      # noqa: BLE001
                af = f"error: {e}"[:120]
            self.rows.append(dict(name=name, before="empty file in the snapshot (0 campaign-8 episodes)", after=af,
                                  changed="new", claim="", file=f))
            return
        try:
            b, nb = self.one(self.B, f, flt, col, scale)
            a, na = self.one(self.A, f, flt, col, scale)
        except Exception as e:          # noqa: BLE001
            self.rows.append(dict(name=name, before="?", after=f"error: {e}"[:120], changed="?", claim="", file=f))
            return

        def s(x, n):
            t = fmt(x["v"], d, diff)
            for kind in ("init", "task", "ci"):
                lo, hi = x[kind]
                if lo is not None and hi is not None:
                    t += f" [{kind} {fmt(lo, d, diff)}, {fmt(hi, d, diff)}]"
            if n:
                t += " (" + ", ".join(f"{k} {int(v) if float(v).is_integer() else v}" for k, v in n.items()) + ")"
            return t
        why = []
        if fmt(b["v"], d) != fmt(a["v"], d):
            why.append("value at printed precision")
        claim = []
        if diff:
            if b["v"] is not None and a["v"] is not None and round(b["v"], d) != 0 and round(a["v"], d) != 0 \
                    and np.sign(b["v"]) != np.sign(a["v"]):
                claim.append("SIGN reverses")
            for kind in ("init", "task", "ci"):
                zb, za = zs(*b[kind]), zs(*a[kind])
                if zb and za and zb != za:
                    claim.append(f"{kind} {zb} -> {za}")
        self.rows.append(dict(name=name, before=s(b, nb), after=s(a, na), changed="yes" if why else "no",
                              claim="; ".join(claim), file=f, vb=b["v"], va=a["v"], d=d))


def section2(R):
    pct = dict(scale=100.0, d=1)
    for lv, lab in ((0, "0 (re-run)"), (100, "0.1 mm"), (1000, "1 mm"), (3000, "3 mm"), (10000, "10 mm")):
        if lv:
            R.add(f"perturb S2 same-noise outcome flips vs level 0, {lab}, %", "perturb/S2_same_noise.csv",
                  dict(level_um=lv), "dis_vs_level0", **pct)
        R.add(f"perturb S3 other-noise correlation with original replicates, {lab}", "perturb/S3_different_noise.csv",
              dict(level=lv, group="pooled"), "icc_cross", d=3)
        R.add(f"perturb S3 same, minus exact-replicate correlation, {lab}", "perturb/S3_different_noise.csv",
              dict(level=lv, group="pooled"), "icc_diff", d=3, diff=True)
    R.add("perturb S2 fresh-noise flips (level 0 vs seeds 2-5), %", "perturb/S2_same_noise.csv", dict(level_um=100),
          "fresh_noise_level0_vs_s2_5", **pct)
    for lv in ("0 (re-run)", "0.1 mm", "1 mm", "3 mm", "10 mm"):
        R.add(f"perturb S4 one rollout from the level-{lv} scene as predictor (m = 1), AUROC %",
              "perturb/S4_replicate_reference.csv", dict(level=lv, m=1), "auroc", **pct)
    # sensor (campaign 7)
    R.add("sensor N1 failure rate noisy - clean (matched), points", "sensor/N1_failure_rate.csv", dict(scope="pooled"),
          "diff_noisy_minus_clean_matched", scale=100.0, d=1, diff=True)
    R.add("sensor N1 failure rate noisy, %", "sensor/N1_failure_rate.csv", dict(scope="pooled"), "fail_noisy", **pct)
    R.add("sensor N2 same-noise outcome flips with image noise, %", "sensor/N2_same_noise.csv", dict(scope="pooled"),
          "disagree", **pct)
    R.add("sensor N2 new-noise-seed flips (same scenes), %", "sensor/N2_same_noise.csv", dict(scope="pooled"),
          "fresh_noise_same_scenes", **pct)
    R.add("sensor N2 same-noise flips minus new-noise flips, points", "sensor/N2_same_noise.csv", dict(scope="pooled"),
          "disagree_minus_fresh", scale=100.0, d=1, diff=True)
    R.add("sensor N3 within-scene correlation among noisy rollouts", "sensor/N3_icc.csv", dict(scope="pooled"),
          "icc_noisy", d=3)
    R.add("sensor N3 noisy minus clean (matched) correlation", "sensor/N3_icc.csv", dict(scope="pooled"),
          "diff_noisy_minus_clean_matched", d=3, diff=True)
    R.add("sensor N4 noisy x clean, same noise seed", "sensor/N4_cross.csv", dict(scope="pooled"), "icc_same_noise", d=3)
    R.add("sensor N4 noisy x clean, other noise seeds", "sensor/N4_cross.csv", dict(scope="pooled"), "icc_other_noise", d=3)
    R.add("sensor N4 other-noise minus clean-among", "sensor/N4_cross.csv", dict(scope="pooled"), "icc_other_minus_among",
          d=3, diff=True)
    # replan (campaign 5)
    R.add("replan S1 failure rate r5 - r10 (matched), points", "replan/S1_failure_rate.csv", dict(scope="pooled"),
          "diff_r5_minus_r10_matched", scale=100.0, d=1, diff=True)
    R.add("replan S1 failure rate r5, %", "replan/S1_failure_rate.csv", dict(scope="pooled"), "fail_r5", **pct)
    R.add("replan S2 within-scene correlation, r5", "replan/S2_icc.csv", dict(scope="pooled"), "icc_r5", d=3)
    R.add("replan S2 r5 minus r10 (matched) correlation", "replan/S2_icc.csv", dict(scope="pooled"),
          "diff_r5_minus_r10_matched", d=3, diff=True)
    R.add("replan S4 r5 x r10, same noise seed", "replan/S4_cross_setting.csv", dict(scope="pooled"), "icc_same_noise", d=3)
    R.add("replan S4 r5 x r10, different noise seed", "replan/S4_cross_setting.csv", dict(scope="pooled"), "icc_diff_noise", d=3)
    R.add("replan S4 same-noise minus r10-among", "replan/S4_cross_setting.csv", dict(scope="pooled"),
          "icc_same_minus_among", d=3, diff=True)
    R.add("replan S4 different-noise minus r10-among", "replan/S4_cross_setting.csv", dict(scope="pooled"),
          "icc_diff_minus_among", d=3, diff=True)
    # perturb_rep (campaign 8)
    R.add("perturb_rep D1 within displaced scene (3 rollouts, Q27 a)", "perturb_rep/D1_within.csv", dict(scope="pooled"),
          "icc_displaced", d=3)
    R.add("perturb_rep D1 within displaced minus within original (same seeds)", "perturb_rep/D1_within.csv",
          dict(scope="pooled"), "diff_displaced_minus_original_same_seeds", d=3, diff=True)
    R.add("perturb_rep D2 displaced x original, different noise seed (Q27 b)", "perturb_rep/D2_cross.csv",
          dict(scope="pooled"), "icc_cross_diff_seed", d=3)
    R.add("perturb_rep D2 displaced x original, same noise seed", "perturb_rep/D2_cross.csv", dict(scope="pooled"),
          "icc_cross_same_seed", d=3)
    R.add("perturb_rep D2 different-seed cross minus original-among", "perturb_rep/D2_cross.csv", dict(scope="pooled"),
          "icc_diff_seed_minus_among", d=3, diff=True)
    R.add("perturb_rep D3 latent correlation (original all exact)", "perturb_rep/D3_latent.csv",
          dict(scope="pooled", variant="original all exact"), "rho", d=3)


def spec_section(A, B):
    spec = json.loads(H.SPEC.read_text())["components"]
    out = []
    for c in spec:
        top = c["file"].split("/")[0]
        if top not in DIRS:
            continue
        vb, eb = H.evaluate(B, c)
        va, ea = H.evaluate(A, c)
        rb, ra = H.rnd(vb, c.get("digits")), H.rnd(va, c.get("digits"))
        ch = "?" if (eb or ea) else ("no" if H.same_str(rb, ra) else "yes")
        out.append(dict(id=c["id"], comp=c["component"], draft=c["before"], before=rb or eb, after=ra or ea, changed=ch,
                        file=c["file"]))
    return out


def claim_scan(A, B, cmp_prefix):
    """interval flips across zero on difference rows (from the compare_S-D_intervals_*.csv of g0b_compare.py, csv
    files only) and sign reversals of the point estimate of every csv column X that has interval columns
    (X_init_lo / X_task_lo / X_lo) and whose label is a difference (g0b_compare.is_difference)."""
    import g0b_compare as C
    flips = []
    for d in DIRS:
        p = Path(f"{cmp_prefix}_intervals_{d}.csv")
        if not p.exists():
            continue
        for r in csv.DictReader(open(p)):
            if r["flips"] == "True":
                (flips if r["difference"] == "True" else OTHER_FLIPS).append(
                    dict(dir=d, file=r["file"], row=r["row"], col=r["col"], before=r["before"], after=r["after"]))
    signs = []
    for d in DIRS:
        for fa in sorted((A / d).rglob("*.csv")):
            if any(s in fa.parts for s in C.SKIP_DIRS):
                continue
            fb = B / d / fa.relative_to(A / d)
            if not fb.exists():
                continue
            try:
                da, db = rd(fa), rd(fb)
            except Exception:           # noqa: BLE001
                continue
            num = [c for c in da.columns if pd.api.types.is_numeric_dtype(da[c])]
            keys = [c for c in da.columns if c not in num and c in db.columns]
            ivc = [c for c in num if any(f"{c}{s}" in da.columns for s in ("_init_lo", "_task_lo", "_lo"))]
            ivc = [c for c in ivc if c in db.columns and C.is_difference(dict(file=fa.name, row="", col=c))]
            if not ivc:
                continue
            for extra in ("budget", "level", "level_um", "m", "j", "h", "q", "k", "x"):
                if keys and (da.duplicated(keys).any() or db.duplicated(keys).any()) and extra in num and extra in db.columns:
                    keys.append(extra)
            if keys and (da.duplicated(keys).any() or db.duplicated(keys).any()):
                signs.append(dict(dir=d, file=fa.name, row="(rows not uniquely matchable; file skipped)", col="-",
                                  before=float("nan"), after=float("nan")))
                continue
            if keys:
                m = db.merge(da, on=keys, suffixes=("_b", "_a"))
            else:
                if len(da) != len(db):
                    continue
                m = db.add_suffix("_b").join(da.add_suffix("_a"))
            for _, r in m.iterrows():
                for c in ivc:
                    b, a = r.get(c + "_b"), r.get(c + "_a")
                    if pd.isna(b) or pd.isna(a) or abs(b) < 1e-12 or abs(a) < 1e-12:
                        continue
                    if np.sign(b) != np.sign(a):
                        lab = " | ".join(f"{k}={r[k]}" for k in keys)[:110]
                        signs.append(dict(dir=d, file=fa.name, row=lab, col=c, before=b, after=a))
    return flips, signs


def predictions(A, B, lead_txt):
    L = ["| prediction part | registered range / threshold | before | after | after inside? |", "|---|---|---|---|---|"]

    def val(root, f, flt, col, scale=1.0):
        df = rd(root / f)
        m = pd.Series(True, index=df.index)
        for k, v in flt.items():
            m &= df[k].astype(str) == str(v)
        return float(df[m].iloc[0][col]) * scale

    def row(name, rule, f, flt, col, test, scale=1.0, d=3):
        if (B / f).stat().st_size <= 1:      # empty in the snapshot (campaign 8 not started then)
            try:
                a = val(A, f, flt, col, scale)
                L.append(f"| {name} | {rule} | empty file in the snapshot | {a:.{d}f} | {'inside' if test(a) else 'outside'} |")
            except Exception as e:      # noqa: BLE001
                L.append(f"| {name} | {rule} | empty | error {e} | ? |")
            return
        try:
            b, a = val(B, f, flt, col, scale), val(A, f, flt, col, scale)
            L.append(f"| {name} | {rule} | {b:.{d}f} | {a:.{d}f} | {'inside' if test(a) else 'outside'} "
                     f"(before: {'inside' if test(b) else 'outside'}) |")
        except Exception as e:          # noqa: BLE001
            L.append(f"| {name} | {rule} | ? | error {e} | ? |")
    S3, S2 = "perturb/S3_different_noise.csv", "perturb/S2_same_noise.csv"
    row("Q17 (a) other-noise minus exact correlation, 0.1 mm", "abs(x) <= 0.08", S3, dict(level=100, group="pooled"),
        "icc_diff", lambda x: abs(x) <= 0.08)
    row("Q17 (a) other-noise minus exact correlation, 1 mm", "abs(x) <= 0.08", S3, dict(level=1000, group="pooled"),
        "icc_diff", lambda x: abs(x) <= 0.08)
    row("Q17 (a) other-noise correlation, 10 mm", "0.25-0.40", S3, dict(level=10000, group="pooled"), "icc_cross",
        lambda x: 0.25 <= x <= 0.40)
    row("Q17 (b) same noise, 0.1 mm: outcome changes, % of scenes", "4-12 %", S2, dict(level_um=100), "dis_vs_level0",
        lambda x: 4 <= x <= 12, 100.0, 1)
    row("Q23 failure rate r5 - r10 (matched), points", "abs(x) < 8", "replan/S1_failure_rate.csv", dict(scope="pooled"),
        "diff_r5_minus_r10_matched", lambda x: abs(x) < 8, 100.0, 1)
    row("Q23 within-scene correlation r5", "0.35-0.50", "replan/S2_icc.csv", dict(scope="pooled"), "icc_r5",
        lambda x: 0.35 <= x <= 0.50)
    row("Q23 correlation across intervals, same noise seed", ">= 0.35", "replan/S4_cross_setting.csv", dict(scope="pooled"),
        "icc_same_noise", lambda x: x >= 0.35)
    row("Q23 correlation across intervals, different noise seed", ">= 0.35", "replan/S4_cross_setting.csv",
        dict(scope="pooled"), "icc_diff_noise", lambda x: x >= 0.35)
    row("Q26 (a) same noise seed: image noise changes the outcome, % of scenes", "12-22 %", "sensor/N2_same_noise.csv",
        dict(scope="pooled"), "disagree", lambda x: 12 <= x <= 22, 100.0, 1)
    row("Q26 (b) within-task correlation among noisy rollouts", ">= 0.40", "sensor/N3_icc.csv", dict(scope="pooled"),
        "icc_noisy", lambda x: x >= 0.40)
    row("Q26 (b) noisy x clean rollouts of other seeds", ">= 0.40", "sensor/N4_cross.csv", dict(scope="pooled"),
        "icc_other_noise", lambda x: x >= 0.40)
    row("Q26 (c) failure rate noisy - clean (matched), points", "abs(x) < 4", "sensor/N1_failure_rate.csv",
        dict(scope="pooled"), "diff_noisy_minus_clean_matched", lambda x: abs(x) < 4, 100.0, 1)
    row("Q27 (a) within-task correlation among the 3 rollouts of a 3 mm displaced scene (pipeline D1)", "0.40-0.55",
        "perturb_rep/D1_within.csv", dict(scope="pooled"), "icc_displaced", lambda x: 0.40 <= x <= 0.55)
    row("Q27 (b) displaced x original, different noise seeds (pipeline D2)", "0.17-0.27", "perturb_rep/D2_cross.csv",
        dict(scope="pooled"), "icc_cross_diff_seed", lambda x: 0.17 <= x <= 0.27)
    if lead_txt and Path(lead_txt).exists():
        t = Path(lead_txt).read_text()
        for lab, key, lo, hi in (("Q27 (a) lead check: within displaced scene", "within displaced scene", 0.40, 0.55),
                                 ("Q27 (b) lead check: displaced x original, different noise seed",
                                  "displaced x original, different noise seed", 0.17, 0.27)):
            m = re.search(re.escape(key) + r": ([-\d.]+) \[([-\d.]+), ([-\d.]+)\]", t)
            if m:
                x = float(m.group(1))
                L.append(f"| {lab} (scripts/lead_check_perturb_rep.py on the S-D overlay; no before value: no campaign-8 "
                         f"episode in the snapshot) | {lo:.2f}-{hi:.2f} | - | {m.group(1)} [{m.group(2)}, {m.group(3)}] | "
                         f"{'inside' if lo <= x <= hi else 'outside'} |")
    return L


def other_predictions(A, B):
    """Q13-Q22, Q25: where the quantity is rebuilt by an earlier stage, its value read here from the rebuilt files."""
    L = ["| prediction | quantity | registered threshold | before | after | after inside? | rebuilt by |", "|---|---|---|---|---|---|---|"]

    def pre(root):
        m = rd(root / "pre/main/metrics.csv")
        m = m[(m.subset == "all") & (m.signal == "b") & (m.model != "M0")]
        best = m.loc[m.auroc.idxmax()]
        m6 = m[m.model == "M6"].iloc[0]
        ref = rd(root / "rep/A2_reference_auroc.csv")
        r1, r4 = float(ref[ref.m == 1].auroc.iloc[0]), float(ref[ref.m == 4].auroc.iloc[0])
        return 100 * best.auroc, best.model, 100 * m6.auroc, 100 * r1, 100 * r4
    try:
        bb, bm, b6, b1, b4 = pre(B)
        ab, am, a6, a1, a4 = pre(A)
        L.append(f"| Q14 (first half) | best pre-execution predictor, same-task AUROC (post hoc best; M6 = inner-CV "
                 f"selected) | >= 62 | {bb:.1f} ({bm}); M6 {b6:.1f} | {ab:.1f} ({am}); M6 {a6:.1f} | "
                 f"{'inside' if ab >= 62 else 'outside'} | S-C1 (results/pre) |")
        L.append(f"| Q14 (second half) | replicate reference (m = 1 ... 4) minus best predictor, points | > 10 | "
                 f"{b1 - bb:.1f} to {b4 - bb:.1f} | {a1 - ab:.1f} to {a4 - ab:.1f} | "
                 f"{'inside' if a1 - ab > 10 else 'outside'} | S-B / S-C1 (results/rep, results/pre) |")
    except Exception as e:              # noqa: BLE001
        L.append(f"| Q14 | | | error {e} | | | |")
    try:
        def pc(root):
            p = rd(root / "pre_curve/points.csv")
            n = p[p.curve == "N"]
            g = lambda x: float(n[(n.model == "M3+plan") & (n.x.astype(str) == str(x))].auroc.iloc[0])
            e = rd(root / "pre_curve/equal_budget_diffs.csv")
            e = e[(e.model == "M3+plan") & (e.comparison == "8x5 - 40x1")].iloc[0]
            return g(40) - g(20), (e["diff"], e["lo"], e["hi"])
        (bg, be), (ag, ae) = pc(B), pc(A)
        L.append(f"| Q20 (first half) | best model (M3+plan) gain from 20 to 40 scenes, points | < 3 | {bg:+.1f} | {ag:+.1f} | "
                 f"{'inside' if ag < 3 else 'outside'} | S-C1 (results/pre_curve) |")
        L.append(f"| Q20 (second half) | equal budget 8 x 5 - 40 x 1 (M3+plan), points | < 0 | {be[0]:+.1f} [{be[1]:+.1f}, "
                 f"{be[2]:+.1f}] | {ae[0]:+.1f} [{ae[1]:+.1f}, {ae[2]:+.1f}] | {'inside' if ae[0] < 0 else 'outside'} | "
                 f"S-C1 (results/pre_curve) |")
    except Exception as e:              # noqa: BLE001
        L.append(f"| Q20 | | | error {e} | | | |")
    sc2 = RUN / "results/gpu0_rerun/headline_S-C2.md"
    if sc2.exists():
        for line in sc2.read_text().splitlines():
            if re.match(r"\| Q(13|18|19|21) ", line):
                cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
                strip = lambda s: re.sub(r"\s*→\s*(holds|fails)", "", s)
                cells = [re.sub(r"\|([^|]+)\|", r"abs(\1)", c) for c in cells]
                L.append(f"| {cells[0].split()[0]} | {cells[0][len(cells[0].split()[0]):].strip()} | {cells[1]} | "
                         f"{strip(cells[2])} | {strip(cells[3])} | (see S-C2) | S-C2 (quoted from "
                         f"results/gpu0_rerun/headline_S-C2.md, a rebuilt value) |")
    for q, why in (("Q15", "π0 (campaign 3b, results/rep_pi0): NOT YET RE-RUN; no value"),
                   ("Q22", "π0 diagnosis (results/pi0_diag): NOT YET RE-RUN; no value"),
                   ("Q16", "results/safe_own: CPU only on SAFE's released rollouts, no GPU-0 input (not affected)"),
                   ("Q25", "results/rep_probes_sweep: stage S-C3 still running (tmux ap-g0c-SC3); not rebuilt yet")):
        L.append(f"| {q} | - | - | - | - | - | {why} |")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--after", type=Path, default=RUN / "results")
    ap.add_argument("--before", type=Path, default=RUN / "results_before_gpu0_rerun")
    ap.add_argument("--out", type=Path, default=RUN / "results/gpu0_rerun/headline_S-D.md")
    ap.add_argument("--lead-check", type=Path, default=RUN / "scratch/g0e/g0e_lead_check_perturb_rep.txt")
    a = ap.parse_args()
    A, B = a.after.resolve(), a.before.resolve()
    sp = spec_section(A, B)
    R = Rows(A, B)
    section2(R)
    flips, signs = claim_scan(A, B, str(RUN / "results/gpu0_rerun/compare_S-D"))
    n1, c1 = len(sp), sum(r["changed"] == "yes" for r in sp)
    n2, c2 = len(R.rows), sum(r["changed"] == "yes" for r in R.rows)
    claim_rows = [r for r in R.rows if r["claim"]]
    L = [f"# Stage S-D: headline numbers (campaigns 4, 5, 7, 8; SmolVLA only, nothing of π0 is read)", "",
         f"before = `{B}`, after = `{A}` ({time.strftime('%Y-%m-%d %H:%M')}, `scripts/g0e_headline_SD.py`). "
         "[init] = bootstrap over scenes within task, [task] = over tasks (2,000 draws, as in the original pipelines). "
         "'changed (DR1)' = differs at the printed precision (section 1: the drafts' precision from "
         "`scripts/g0b_headline_spec.json`; section 2: the precision shown in the row). Section 4 lists the claim-level "
         "changes of DR1 (3) that are mechanical (sign of a difference, interval of a difference across zero); "
         "registered predictions are given as value / range / inside-outside only (section 3).", "",
         "**Caution on perturb_rep (campaign 8):** the snapshot's results/perturb_rep was built 2026-11-19 11:07 with "
         "0 campaign-8 episodes (campaign-4 3 mm episodes only; D1 and D3 empty files); the rebuilt directory uses all "
         "1,000 campaign-8 episodes (GPU 1). Its before -> after changes are therefore NOT an effect of the GPU-0 re-run.", "",
         f"**Counts:** section 1 (headline components of the drafts): {n1} compared, {c1} changed under DR1 (2); "
         f"section 2 (rows with intervals): {n2} compared, {c2} changed at the shown precision; claim-level changes "
         f"in section 2 rows: {len(claim_rows)}; over all csv files of the five directories: "
         f"{sum(not f['file'].endswith('.md') for f in flips)} interval flips across zero on difference rows (+ "
         f"{sum(f['file'].endswith('.md') for f in flips)} in summary.md tables), "
         f"{sum(not f['file'].endswith('.md') for f in OTHER_FLIPS)} on other interval statements, {len(signs)} sign "
         "reversals of a difference (section 4).", "",
         "## 1. Headline components of the drafts (spec locators)", "",
         "| id | component | draft | before | after | changed (DR1) | file |", "|---|---|---|---|---|---|---|"]
    for r in sp:
        L.append(f"| {r['id']} | {r['comp']} | {r['draft']} | {r['before']} | {r['after']} | "
                 f"{'**yes**' if r['changed'] == 'yes' else r['changed']} | `{r['file']}` |")
    L += ["", "## 2. Rows with intervals (pooled over the 10 LIBERO-10 tasks)", "",
          "| quantity | before | after | changed | claim-level change | file |", "|---|---|---|---|---|---|"]
    for r in R.rows:
        L.append(f"| {r['name']} | {r['before']} | {r['after']} | {'**yes**' if r['changed'] == 'yes' else r['changed']} | "
                 f"{('**' + r['claim'] + '**') if r['claim'] else ''} | `{r['file']}` |")
    L += ["", "## 3. Registered predictions resting on the S-D campaigns (value, registered range, inside / outside)", ""]
    L += predictions(A, B, a.lead_check)
    L += ["", "### Other registered predictions named in the brief (Q13-Q22, Q25): old value, new value, threshold", ""]
    L += other_predictions(A, B)
    L += ["", "## 4. Claim-level changes (DR1 (3), mechanical part), all csv files of the five directories", "",
          f"### 4a. Interval of a difference moving between excluding and including zero ({len(flips)})", "",
          "From `results/gpu0_rerun/compare_S-D_intervals_<dir>.csv` (csv rows; the same statements repeated in "
          "summary.md are in compare_S-D.md).", "", "| dir | file | row | column | before | after |", "|---|---|---|---|---|---|"]
    for f in flips:
        if f["file"].endswith(".md"):
            continue
        L.append(f"| {f['dir']} | {f['file']} | {f['row'][:110]} | {f['col']} | {f['before'][:46]} | {f['after'][:46]} |")
    oth = [f for f in OTHER_FLIPS if not f["file"].endswith(".md")]
    L += ["", f"### 4a'. Interval statements of other quantities (correlations, rates; csv rows) moving between excluding "
          f"and including zero ({len(oth)})", "",
          "DR1 (3) names 'an interval statement' without restricting it to differences; listed separately here "
          "(g0b_compare.py flags them; the master's comparison lists only difference rows).", "",
          "| dir | file | row | column | before | after |", "|---|---|---|---|---|---|"]
    for f in oth:
        L.append(f"| {f['dir']} | {f['file']} | {f['row'][:110]} | {f['col']} | {f['before'][:46]} | {f['after'][:46]} |")
    L += ["", f"### 4b. Sign of a difference reverses ({len(signs)})", "",
          "Point estimate of every csv column with interval columns whose label is a difference (heuristic of "
          "`scripts/g0b_compare.py`).", "", "| dir | file | row | column | before | after |", "|---|---|---|---|---|---|"]
    for s in signs:
        L.append(f"| {s['dir']} | {s['file']} | {s['row']} | {s['col']} | {s['before']:+.4g} | {s['after']:+.4g} |")
    L += ["", "## 5. How S-D was run and what is not in the tables", "",
          "- `bash scripts/g0b_rebuild.sh S-D` (real), 2026-11-21 05:31-05:35, checkpoint e1614f3 (my checkpoint before "
          "it: e692f9b); 7 of 7 steps rc 0 (D01 11 s, D02 22 s, D03 64 s, D04 28 s, D05 38 s, D06 50 s, D07 10 s); no "
          "GPU-0 assertion. Log `logs/gpu0_rerun/g0b_rebuild_S-D.log`, step logs `logs/gpu0_rerun/g0b_step_S-D_D0*.log`.",
          "- Three fixes to the rebuild machinery before the real run (JOURNAL.md, [exp-G0E] 05:2x; originals in "
          "`scratch/g0e/orig/`): (1) the GPU-0 file index listed `data/smolvla_nominal/_validate_sensor/a_sd0/.../"
          "seed2__init5.npz` because a GPU-0 CRASH record of that key exists (no file written by GPU 0); the file on "
          "disk is the GPU-1 episode of the same key (size = its file_bytes, mtime = its end): not indexed any more "
          "(only such case in data/); (2) step D01 now also runs `scripts/t7_c2_pct.py` (the amended range rule 'pct' "
          "that `t7_finite` reads; without it D07 stopped with KeyError); (3) `_validate_perturb_rep` and "
          "`_validate_replan_r5` are overlay views, so D07 writes their checks.json inside the overlay (before: the "
          "hook stopped the write into data/). No episode was re-run (none was needed).",
          "- D07 validation: sensor (campaign 7) ALL CHECKS PASS (a, b, c, d, f), as in the snapshot. Displaced "
          "replicates (campaign 8): **FAIL: 4** — check (4) 'recording format vs campaign 4' lists record fields "
          "only in campaign 4: `rerun_of_gpu0`, `source_dir`, the provenance fields that the valid-set builder adds "
          "to campaign4_valid; npz arrays identical; checks (1)-(3), (5), (6) as in the snapshot. Criterion not "
          "changed. Displacement hook (`_validate_perturb`, now the GPU-1 re-runs): every boolean of checks.json "
          "equal to the original (ALL_PASS check1 False, check2 / check3 / no_errors True, as originally). Re-plan "
          "validation: 384 booleans, 4 differ, all raw-XML-text equality against campaign-1 seed 0 / 1 episodes "
          "(bcd 1, 10, 15, 17; the XML without content_type attributes compares equal where it did before).",
          "- New checks.json files (inside the overlay, not in data/): `scratch/g0b/out/real_S-D/root/data/"
          "smolvla_nominal/{_validate_perturb,_validate_sensor,_validate_perturb_rep,_validate_replan_r5}/checks.json`.",
          "- Not rebuilt (no script writes them): `results/perturb/validation.md` and `results/replan/validation.md` "
          "(hand-written; originals in the snapshot and in `results/gpu0_rerun/g0b_superseded/S-D/`). The *_v1_* "
          "validation files are historical copies, also only in the snapshot.",
          "- π0: no S-D step reads π0 data; replan / sensor assert their reference rows against the SmolVLA rows of "
          "the pending `results/rep_pi0` P3 table (S-C2). No π0 row exists in the S-D outputs."]
    a.out.write_text("\n".join(L) + "\n")
    with open(a.out.with_suffix(".csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["section", "id_or_name", "before", "after", "changed", "claim", "file"])
        for r in sp:
            w.writerow([1, f"{r['id']} {r['comp']}", r["before"], r["after"], r["changed"], "", r["file"]])
        for r in R.rows:
            w.writerow([2, r["name"], r["before"], r["after"], r["changed"], r["claim"], r["file"]])
    print(f"wrote {a.out}: section 1 {n1} ({c1} changed), section 2 {n2} ({c2} changed), claims {len(claim_rows)}, "
          f"flips {len(flips)}, signs {len(signs)}")


if __name__ == "__main__":
    main()
