"""[exp-G0C] Headline numbers of stage S-A part 1 (released-data audit without the evidence models E / J6):
A2, A3, A4, A5, A8, A9, A12 before -> after, with both interval types where the source has them, and a DR1 column
(changed = differs at the draft's printed precision; for differences also: interval moves across zero, or the sign
= order of the two detectors reverses). Writes results/gpu0_rerun/headline_S-A_part1.md.
  python scripts/g0c_headline_SA1.py [--after results] [--before results_before_gpu0_rerun] [--out FILE]
Reads only csv/json tables; the released-data trees are read from the assembled roots (g0b_assembled/<d>) when
results/<d> has no top-level file yet (both hold the same installed files after a real stage)."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(_AUDIT_ROOT)
sys.path.insert(0, str(RUN / "scripts"))
import g0b_headline as H  # noqa: E402

IDS = ["A2", "A3", "A4", "A5", "A8", "A9", "A12"]
SHORT = {"pi0_libero": "π0", "openvla_libero": "OpenVLA", "groot_robocasa": "GR00T", "pi05_robocasa": "π0.5-S",
         "pi05_robocasa_multistage": "π0.5-L"}


def rd(p):
    with open(p) as fh:
        skip = 1 if fh.readline().lstrip("#* ").startswith("PARTIAL") else 0
    return pd.read_csv(p, skiprows=skip)


def zs(lo, hi):      # interval status relative to zero
    return "excl0+" if lo > 0 else ("excl0-" if hi < 0 else "incl0")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--after", default=str(RUN / "results"))
    ap.add_argument("--before", default=str(RUN / "results_before_gpu0_rerun"))
    ap.add_argument("--out", default=str(RUN / "results/gpu0_rerun/headline_S-A_part1.md"))
    a = ap.parse_args()
    A, B = Path(a.after), Path(a.before)
    rows, flags = [], []

    def row(name, fb, fa, changed, why=""):
        rows.append(f"| {name} | {fb} | {fa} | {'**yes**' + (' (' + why + ')' if why else '') if changed else 'no'} |")
        if changed:
            flags.append(f"{name}: {fb} -> {fa}" + (f" ({why})" if why else ""))

    def iv_rows(title, fb_df, fa_df, keycols, label, d=1, diff=True):
        """fb_df / fa_df: one row per key with point, ep_lo, ep_hi, task_lo, task_hi (already x100)."""
        m = fb_df.merge(fa_df, on=keycols, suffixes=("_b", "_a"), how="outer", indicator=True)
        for _, r in m.iterrows():
            nm = f"{title} {label(r)}"
            if r["_merge"] != "both":
                row(nm, "present" if r["_merge"] == "left_only" else "absent",
                    "present" if r["_merge"] == "right_only" else "absent", True, "row missing on one side")
                continue
            sg = "+" if diff else ""
            f = lambda s: (f"{r['point' + s]:{sg}.{d}f} [{r['ep_lo' + s]:{sg}.{d}f}, {r['ep_hi' + s]:{sg}.{d}f}] "   # noqa: E731
                           f"[task {r['task_lo' + s]:{sg}.{d}f}, {r['task_hi' + s]:{sg}.{d}f}]")
            why = []
            if round(r["point_b"], d) != round(r["point_a"], d):
                why.append("value at draft precision")
            if diff and np.sign(round(r["point_b"], d)) != np.sign(round(r["point_a"], d)):
                why.append("ORDER of the two detectors reverses")
            for t in (("ep", "task") if diff else ()):
                if zs(r[f"{t}_lo_b"], r[f"{t}_hi_b"]) != zs(r[f"{t}_lo_a"], r[f"{t}_hi_a"]):
                    why.append(f"{t} interval {zs(r[f'{t}_lo_b'], r[f'{t}_hi_b'])} -> {zs(r[f'{t}_lo_a'], r[f'{t}_hi_a'])}")
            row(nm, f("_b"), f("_a"), bool(why), "; ".join(why))

    # ---- 1. every spec component of the seven numbers (g0b_headline locators)
    spec = [c for c in json.loads(H.SPEC.read_text())["components"] if c["id"] in IDS]

    def root_for(base, c):
        top = c["file"].split("/")[0]
        if base == A and top in ("audit_CV", "audit_HS") and not (A / c["file"]).exists():
            return RUN / "results/gpu0_rerun/g0b_assembled"
        return base
    comp = []
    for c in spec:
        vb, eb = H.evaluate(root_for(B, c), c)
        H._cache.clear()
        va, ea = H.evaluate(root_for(A, c), c)
        H._cache.clear()
        rb, ra = H.rnd(vb, c.get("digits")) or eb, H.rnd(va, c.get("digits")) or ea
        ch = (eb is not None) or (ea is not None) or not H.same_str(rb, ra)
        comp.append(f"| {c['id']} | {c['component'][:95]} | {c['before']} | {rb} | {ra} | "
                    f"{'**yes**' if ch else 'no'} | `{c['file']}` |")
        if ch:
            flags.append(f"{c['id']} {c['component'][:80]}: {rb} -> {ra}")

    # ---- 2. intervals
    def cvroot(base):
        return base if (base / "audit_CV/bootstrap.csv").exists() or base == B else RUN / "results/gpu0_rerun/g0b_assembled"

    def boot(base, sub, flt):
        df = rd(cvroot(base) / sub)
        for k, v in flt.items():
            df = df[df[k] == v]
        df = df.copy()
        for k in ("point", "ep_lo", "ep_hi", "task_lo", "task_hi"):
            df[k] = df[k].astype(float) * 100
        return df
    # A2: ActProbe (full) - lookup table (task_prior), paper metric, seed ensemble
    f2 = dict(protocol="seen", metric="PAPER", seedset="ens", kind="diff", detector="full - task_prior")
    iv_rows("A2 full − lookup table, seen, paper metric (ens), [episode] [task]:", boot(B, "audit_CV/bootstrap.csv", f2)[
        ["benchmark", "point", "ep_lo", "ep_hi", "task_lo", "task_hi"]], boot(A, "audit_CV/bootstrap.csv", f2)[
        ["benchmark", "point", "ep_lo", "ep_hi", "task_lo", "task_hi"]], ["benchmark"], lambda r: SHORT[r["benchmark"]])
    # A3: ActProbe same-task still-running AUROC, ens bootstrap (RUN metric) per cell
    f3 = dict(metric="RUN", seedset="ens", kind="single", detector="full")
    cols = ["benchmark", "protocol", "point", "ep_lo", "ep_hi", "task_lo", "task_hi"]
    iv_rows("A3 ActProbe same-task (RUN, ens):", boot(B, "audit_CV/bootstrap.csv", f3)[cols],
            boot(A, "audit_CV/bootstrap.csv", f3)[cols], ["benchmark", "protocol"],
            lambda r: f"{SHORT[r['benchmark']]} {r['protocol']}", diff=False)
    # A4: ActProbe - STAC-Single per cell, same-task (RUN) and paper metric, cohort window, ens + bootstrap
    def t1(base):
        df = rd(base / "review_tables/T1_cells.csv")
        df = df[df.window == "cohort"].copy()
        df["point"] = df.diff_ens.astype(float)
        for k, s in (("ep_lo", "boot_ens_ep_lo"), ("ep_hi", "boot_ens_ep_hi"), ("task_lo", "boot_ens_task_lo"),
                     ("task_hi", "boot_ens_task_hi")):
            df[k] = df[s].astype(float) * 100
        return df[["benchmark", "protocol", "metric", "point", "ep_lo", "ep_hi", "task_lo", "task_hi"]]
    iv_rows("A4 ActProbe − STAC-Single (ens, cohort window):", t1(B), t1(A), ["benchmark", "protocol", "metric"],
            lambda r: f"{SHORT[r['benchmark']]} {r['protocol']} {r['metric']}")
    # A5: SAFE-MLP - STAC on pi0.5 (hidden-state probes)
    def hs(base):
        root = base if (base / "audit_HS/bootstrap.csv").exists() or base == B else RUN / "results/gpu0_rerun/g0b_assembled"
        df = rd(root / "audit_HS/bootstrap.csv")
        df = df[(df.kind == "diff") & (df.detector == "safe_mlp - stac_cumsum") & (df.protocol == "seen")].copy()
        for k in ("point", "ep_lo", "ep_hi", "task_lo", "task_hi"):
            df[k] = df[k].astype(float) * 100
        return df[["benchmark", "metric", "point", "ep_lo", "ep_hi", "task_lo", "task_hi"]]
    iv_rows("A5 SAFE-MLP − STAC-Single, seen:", hs(B), hs(A), ["benchmark", "metric"],
            lambda r: f"{SHORT[r['benchmark']]} {r['metric']}")
    # A8: hard third (seed min-max), unseen false alarms (mean ± sd over seeds)
    t8b, t8a = rd(B / "review_tables/T8_hard_third.csv"), rd(A / "review_tables/T8_hard_third.csv")
    for (_, rb), (_, ra) in zip(t8b[t8b.detector == "full"].iterrows(), t8a[t8a.detector == "full"].iterrows()):
        assert rb.setting == ra.setting
        f = lambda r: f"{r.share_stopped:.1f} % (seeds {r.share_stopped_seed_min:.1f}–{r.share_stopped_seed_max:.1f})"  # noqa: E731
        row(f"A8 ActProbe: successes of the hardest third stopped, {SHORT[rb.setting]}", f(rb), f(ra),
            round(rb.share_stopped) != round(ra.share_stopped), "value at draft precision")
    def al(base):
        return rd(cvroot(base) / "audit_CV/alarms_agg.csv")
    ab, aa = al(B), al(A)
    for (_, rb), (_, ra) in zip(ab[(ab.protocol == "unseen") & (ab.detector == "full")].iterrows(),
                                aa[(aa.protocol == "unseen") & (aa.detector == "full")].iterrows()):
        f = lambda r: f"{r.fpr015_mean:.1f} ± {r.fpr015_sd:.1f} % (= {r.fpr015_mean / 15:.2f}× nominal)"  # noqa: E731
        row(f"A8 unseen false alarms at α = .15, ActProbe, {SHORT[rb.benchmark]}", f(rb), f(ra),
            round(rb.fpr015_mean, 1) != round(ra.fpr015_mean, 1), "value")
    # A9: gate + timer decomposition (mean ± sd over seeds), increments at matched loss (seed values; no interval)
    db, da = rd(B / "opvalue/decomposition.csv"), rd(A / "opvalue/decomposition.csv")
    for (_, rb), (_, ra) in zip(db[db.rule == "gate+timer"].iterrows(), da[da.rule == "gate+timer"].iterrows()):
        f = lambda r: f"saved {100 * r.saved_mean:.1f} ± {100 * r.saved_sd:.1f} %, lost {100 * r.lost_mean:.1f} ± {100 * r.lost_sd:.1f} %"  # noqa: E731
        row(f"A9 gate + timer, {SHORT[rb.setting]} (10 % budget)", f(rb), f(ra),
            round(100 * rb.saved_mean) != round(100 * ra.saved_mean) or round(100 * rb.lost_mean) != round(100 * ra.lost_mean),
            "value at draft precision")
    tb, ta = rd(B / "review_tables/T3_matched_diffs.csv"), rd(A / "review_tables/T3_matched_diffs.csv")
    sel = lambda t: t[(t.protocol == "seen") & t["diff"].isin(["(5) − (3)", "(7) − (3)"])]  # noqa: E731
    for (_, rb), (_, ra) in zip(sel(tb).iterrows(), sel(ta).iterrows()):
        f = lambda r: f"{r.d_valsel_mean:+.1f} (seeds {r.d_valsel_seeds}); interval {r.interval_episode}"  # noqa: E731
        why = []
        if round(rb.d_valsel_mean) != round(ra.d_valsel_mean):
            why.append("value at draft precision")
        if np.sign(round(rb.d_valsel_mean, 1)) != np.sign(round(ra.d_valsel_mean, 1)):
            why.append("ORDER reverses")
        row(f"A9 increment {rb['diff']} {rb.rule_1} vs {rb.rule_2}, {SHORT[rb.setting]}, loss {rb.loss}", f(rb), f(ra),
            bool(why), "; ".join(why))
    # A12: Table-1 cells
    jb, ja = json.loads((B / "table1_repro.json").read_text()), json.loads((A / "table1_repro.json").read_text())

    def rt(r):
        v = [x for k in ("cpu_retrain", "gpu_retrain") for vv in (r.get(k) or {}).values() for x in (vv or []) if x is not None]
        return (np.mean(v), np.std(v), len(v)) if v else (np.nan, np.nan, 0)
    for rb, ra in zip(jb, ja):
        assert (rb["benchmark"], rb["split"]) == (ra["benchmark"], ra["split"])
        f = lambda r: (f"published {r['published']}; bundled {np.mean(r['bundled']):.1f}; retrained {rt(r)[0]:.1f} ± "  # noqa: E731
                       f"{rt(r)[1]:.1f} (n {rt(r)[2]})")
        row(f"A12 {SHORT[rb['benchmark']]} {rb['split']}", f(rb), f(ra), f(rb) != f(ra), "value at draft precision")

    L = ["# Stage S-A part 1: headline numbers of the released-data audit (evidence models E / J6 not yet rebuilt)", "",
         f"before = `{B}`, after = `{A}` (assembled released-data trees `results/gpu0_rerun/g0b_assembled/` where the "
         f"installed copy is absent) ({pd.Timestamp.now():%Y-%m-%d %H:%M}, `scripts/g0c_headline_SA1.py`). Steps run: "
         "A01-A06, A08, A09 (`bash scripts/g0b_rebuild.sh S-A --only A01,A02,A03,A04,A05,A06,A08,A09`); A07 (run-level "
         "evidence models) waits for J6. AUROC and differences in points (x100). [episode] = bootstrap over episodes "
         "within task, [task] = over tasks; 2,000 draws as in the original. 'changed (DR1)': differs at the draft's printed "
         "precision; for differences also an interval moving across zero or a sign (= detector order) reversal.", "",
         f"**DR1 flags: {len(flags)}.**" + ("" if not flags else " " + "; ".join(flags[:20])), "",
         "## 1. The headline components (locators of `scripts/g0b_headline_spec.json`)", "",
         "| id | component | draft | before | after | changed (DR1) | file |", "|---|---|---|---|---|---|---|"] + comp + [
         "", "## 2. Intervals and per-cell values behind them", "",
         "| quantity | before | after | changed (DR1) |", "|---|---|---|---|"] + rows
    Path(a.out).write_text("\n".join(L) + "\n")
    print(f"wrote {a.out}: {len(comp)} components, {len(rows)} interval rows, DR1 flags {len(flags)}")
    for x in flags:
        print("  FLAG", x)


if __name__ == "__main__":
    main()
