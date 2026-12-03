"""[exp-G0B] Headline numbers that stage S-C1 makes final (campaign 1, all four suites; no trained probe), before ->
after with both intervals and a DR1 column. Writes results/gpu0_rerun/headline_S-C1.md.
  python scripts/g0b_headline_SC1.py [--after results] [--before results_before_gpu0_rerun]
        [--tf-after DIR]   own/audit metrics + bootstrap of the training-free detectors computed without probes
                           (scratch, scripts/g0b_own_tf_metrics.sh), since results/own/audit/metrics_* are S-C2 outputs
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import argparse
import json
import math
from pathlib import Path

import pandas as pd

RUN = Path(_AUDIT_ROOT)
SUITES = ["libero_10", "libero_spatial", "libero_goal", "libero_object"]


def rd(p):
    with open(p) as fh:
        skip = 1 if fh.readline().lstrip("#* ").startswith("PARTIAL") else 0
    return pd.read_csv(p, skiprows=skip)


def jl(p):
    return [r for r in (json.loads(l) for l in open(p) if l.strip()) if "_PARTIAL_DATA" not in r]


def iv(lo, hi, s=100, d=1):
    return f"[{lo * s:.{d}f}, {hi * s:.{d}f}]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--after", default=str(RUN / "results"))
    ap.add_argument("--before", default=str(RUN / "results_before_gpu0_rerun"))
    ap.add_argument("--tf-after", default=None)
    a = ap.parse_args()
    A, B = Path(a.after), Path(a.before)
    rows, notes = [], []

    def row(name, fb, fa, changed):
        rows.append(f"| {name} | {fb} | {fa} | {'**yes**' if changed else 'no'} |")

    # A13 failures of campaign 1, per suite
    lb, la = jl(B / "own/labels_v3.jsonl"), jl(A / "own/labels_v3.jsonl")
    fb, fa = sum(not r["success"] for r in lb), sum(not r["success"] for r in la)
    row("A13 campaign-1 failures / episodes", f"{fb} / {len(lb)}", f"{fa} / {len(la)}", fb != fa or len(lb) != len(la))
    for s in SUITES:
        xb = [r for r in lb if r["bench"] == s]
        xa = [r for r in la if r["bench"] == s]
        rb, ra = 100 * sum(not r["success"] for r in xb) / len(xb), 100 * sum(not r["success"] for r in xa) / len(xa)
        row(f"A13 failure rate {s} % (failures / episodes)", f"{rb:.1f} ({sum(not r['success'] for r in xb)} / {len(xb)})",
            f"{ra:.1f} ({sum(not r['success'] for r in xa)} / {len(xa)})", round(rb, 1) != round(ra, 1))
    # Table F0 / A7: training-free rows (lookup table = task_prior, STAC-Single), all40, seen / unseen
    tfa = Path(a.tf_after) if a.tf_after else None
    if tfa and (tfa / "metrics_summary.csv").exists():
        mb, ma = rd(B / "own/audit/metrics_summary.csv"), rd(tfa / "metrics_summary.csv")
        bb = rd(B / "own/audit/bootstrap.csv") if (B / "own/audit/bootstrap.csv").exists() else None
        ba = rd(tfa / "bootstrap.csv") if (tfa / "bootstrap.csv").exists() else None
        for prot in ("seen", "unseen"):
            for det in ("task_prior", "stac_single"):
                for metric, (sub, pool), lab in [("PAPER", ("all", "pooled"), "paper metric (pooled)"),
                                                 ("RUN", ("atrisk", "within"), "same-task (still running)")]:
                    def get(m, bs):
                        x = m[(m.benchmark == "all40") & (m.protocol == prot) & (m.detector == det) & (m.window == "q025")
                              & (m.subset == sub) & (m.pooling == pool)]
                        if not len(x):
                            return None, ""
                        v = float(x.iloc[0]["mean"])
                        ci = ""
                        if bs is not None:
                            y = bs[(bs.benchmark == "all40") & (bs.protocol == prot) & (bs.detector == det) &
                                   (bs.metric == metric)] if {"metric", "detector"} <= set(bs.columns) else bs.iloc[0:0]
                            if "kind" in y.columns:
                                y = y[y.kind != "diff"]
                            if "seedset" in y.columns and len(y):
                                y = y[y.seedset == y.seedset.iloc[0]]
                            if len(y) and {"ep_lo", "ep_hi"} <= set(y.columns):
                                ci = f" {iv(y.iloc[0].ep_lo, y.iloc[0].ep_hi)}"
                                if {"task_lo", "task_hi"} <= set(y.columns):
                                    ci += f" [task {iv(y.iloc[0].task_lo, y.iloc[0].task_hi)}]"
                        return v, ci
                    vb, cb = get(mb, bb)
                    va, ca = get(ma, ba)
                    if vb is None or va is None:
                        continue
                    row(f"F0 / A7 all40 {prot}, {'lookup table' if det == 'task_prior' else 'STAC-Single'}, {lab}, q = .25",
                        f"{100 * vb:.1f}{cb}", f"{100 * va:.1f}{ca}", round(100 * vb, 1) != round(100 * va, 1))
    else:
        notes.append("Table F0 / A7 training-free rows: not computed (no --tf-after).")
    # twins / repeatability (two seeds of a scene, all suites)
    rpb, rpa = rd(B / "own/repeatability.csv"), rd(A / "own/repeatability.csv")
    for scope in ["all"] + SUITES:
        xb, xa = rpb[rpb.scope == scope].iloc[0], rpa[rpa.scope == scope].iloc[0]
        f = lambda r: (f"ICC {r.icc:.3f} [{r.icc_ci_init_lo:.3f}, {r.icc_ci_init_hi:.3f}] [task {r.icc_ci_task_lo:.3f}, "   # noqa: E731
                       f"{r.icc_ci_task_hi:.3f}]; twin-outcome AUROC {100 * r.twin_auroc:.1f} "
                       f"{iv(r.twin_auroc_ci_init_lo, r.twin_auroc_ci_init_hi)} [task {iv(r.twin_auroc_ci_task_lo, r.twin_auroc_ci_task_hi)}]; "
                       f"agreement {r.agree_twins:.3f}; FF/FS/SF/SS {int(r.FF)}/{int(r.FS)}/{int(r.SF)}/{int(r.SS)}")
        row(f"twins ({scope}): outcome correlation, twin reference", f(xb), f(xa),
            round(xb.icc, 2) != round(xa.icc, 2) or round(100 * xb.twin_auroc, 1) != round(100 * xa.twin_auroc, 1))
    tb, ta = rd(B / "own/twins.csv"), rd(A / "own/twins.csv")
    for st in ["all40"]:
        xb = tb[(tb.setting == st) & (tb.detector == "stac_single") & (tb.window == "q025")]
        xa = ta[(ta.setting == st) & (ta.detector == "stac_single") & (ta.window == "q025")]
        if len(xb) and len(xa):
            row(f"twins {st}: STAC-Single on discordant twins at risk (T1_atrisk), q = .25",
                f"{100 * xb.iloc[0].T1_atrisk:.1f} ({int(xb.iloc[0].n_disc_atrisk)} pairs)",
                f"{100 * xa.iloc[0].T1_atrisk:.1f} ({int(xa.iloc[0].n_disc_atrisk)} pairs)",
                round(100 * xb.iloc[0].T1_atrisk, 1) != round(100 * xa.iloc[0].T1_atrisk, 1))
    notes.append("The 'twin gate' row of Table D4 is an opvalue_own result (stage S-C2).")
    # B4: scene predictors (pre, signal b), learning curve
    pb, pa = rd(B / "pre/main/metrics.csv"), rd(A / "pre/main/metrics.csv")
    for sig in ("a", "b"):
        xb = pb[(pb.signal == sig) & (pb.subset == "all")]
        xa = pa[(pa.signal == sig) & (pa.subset == "all")]
        for m in sorted(set(xb.model) & set(xa.model)):
            if m not in ("M2", "M3", "M3+plan", "M4w", "M6", "M6t"):   # the rows of Table F3
                continue
            rb, ra = xb[xb.model == m].iloc[0], xa[xa.model == m].iloc[0]
            row(f"B4 scene predictor {m} (signal {sig}), same-task AUROC (DR1 column at 1 decimal)", f"{100 * rb.auroc:.1f} {iv(rb.init_lo, rb.init_hi)} [task {iv(rb.task_lo, rb.task_hi)}]",
                f"{100 * ra.auroc:.1f} {iv(ra.init_lo, ra.init_hi)} [task {iv(ra.task_lo, ra.task_hi)}]",
                f"{100 * rb.auroc:.1f}" != f"{100 * ra.auroc:.1f}")
        if sig != "b":
            continue
        hu = lambda v: int(math.floor(v + 0.5))   # noqa: E731  half-up, as printed in the draft
        mb6, ma6 = 100 * xb[xb.model == "M6"].auroc.iloc[0], 100 * xa[xa.model == "M6"].auroc.iloc[0]
        row("B4 claim 'scene predictors 55-61' (M6 ... best model, integers)", f"{hu(mb6)}-{hu(100 * xb.auroc.max())}",
            f"{hu(ma6)}-{hu(100 * xa.auroc.max())}", (hu(mb6), hu(100 * xb.auroc.max())) != (hu(ma6), hu(100 * xa.auroc.max())))
        notes.append(f"B4 'scene predictors 55-61': M6 {100 * xb[xb.model == 'M6'].auroc.iloc[0]:.1f} -> "
                     f"{100 * xa[xa.model == 'M6'].auroc.iloc[0]:.1f}; max over models {100 * xb.auroc.max():.1f} -> "
                     f"{100 * xa.auroc.max():.1f} (draft range: M6 to the best model)." if "M6" in set(xb.model) else "")
    cb, ca = rd(B / "pre_curve/points.csv"), rd(A / "pre_curve/points.csv")
    for x in ["5", "10", "20", "30", "40"]:
        xb, xa = cb[(cb.curve == "N") & (cb.x.astype(str) == x)], ca[(ca.curve == "N") & (ca.x.astype(str) == x)]
        rb, ra = xb[xb.model == "M3+plan"].iloc[0], xa[xa.model == "M3+plan"].iloc[0]   # the draft's curve (52.3 ... 60.7)
        row(f"learning curve (Fig. B8, M3+plan = the drafted curve): {x} training scenes per task",
            f"{rb.auroc:.1f} {rb.model} [{rb.init_lo:.1f}, {rb.init_hi:.1f}] [task {rb.task_lo:.1f}, {rb.task_hi:.1f}]",
            f"{ra.auroc:.1f} {ra.model} [{ra.init_lo:.1f}, {ra.init_hi:.1f}] [task {ra.task_lo:.1f}, {ra.task_hi:.1f}]",
            f"{rb.auroc:.1f}" != f"{ra.auroc:.1f}")
    eb, ea2 = rd(B / "pre_curve/equal_budget_diffs.csv"), rd(A / "pre_curve/equal_budget_diffs.csv")
    for (m, c) in sorted(set(zip(eb.model, eb.comparison)) & set(zip(ea2.model, ea2.comparison))):
        rb = eb[(eb.model == m) & (eb.comparison == c)].iloc[0]
        ra = ea2[(ea2.model == m) & (ea2.comparison == c)].iloc[0]
        zb, za = rb.lo <= 0 <= rb.hi, ra.lo <= 0 <= ra.hi
        row(f"pre_curve equal budget {m}: {c} (points)", f"{rb['diff']:+.1f} [{rb.lo:+.1f}, {rb.hi:+.1f}]",
            f"{ra['diff']:+.1f} [{ra.lo:+.1f}, {ra.hi:+.1f}]" + (" (interval now " + ("includes" if za else "excludes") + " 0)" if zb != za else ""),
            f"{rb['diff']:.1f}" != f"{ra['diff']:.1f}" or zb != za)
    # B10 / Table E text: pre-event alarms against chance (no probe; failure_types T6c), consistency score + all scores
    tb6, ta6 = rd(B / "own/failure_types_t6c_pre_event_vs_chance.csv"), rd(A / "own/failure_types_t6c_pre_event_vs_chance.csv")
    for (d, t, k) in sorted(set(zip(tb6.detector, tb6.type, tb6.min_calls_before_event)) & set(zip(ta6.detector, ta6.type, ta6.min_calls_before_event))):
        if d != "stac_single":
            continue
        rb = tb6[(tb6.detector == d) & (tb6.type == t) & (tb6.min_calls_before_event == k)].iloc[0]
        ra = ta6[(ta6.detector == d) & (ta6.type == t) & (ta6.min_calls_before_event == k)].iloc[0]
        zb, za = rb.diff_ci_lo <= 0 <= rb.diff_ci_hi, ra.diff_ci_lo <= 0 <= ra.diff_ci_hi
        row(f"pre-event alarms minus chance, STAC-Single, {t}, alarm >= {k} call(s) before the event (points, n_fail)",
            f"{rb.diff_pct:+.1f} [{rb.diff_ci_lo:+.1f}, {rb.diff_ci_hi:+.1f}] ({int(rb.n_fail)})",
            f"{ra.diff_pct:+.1f} [{ra.diff_ci_lo:+.1f}, {ra.diff_ci_hi:+.1f}] ({int(ra.n_fail)})" + (" (interval now " + ("includes" if za else "excludes") + " 0)" if zb != za else ""),
            round(rb.diff_pct) != round(ra.diff_pct) or zb != za)
    # B10: successes with a failed grasp attempt (no probe needed) -- from the event-conditioned base rates when built
    ea = A / "own/event_conditioned_A_base_rates.csv"
    if ea.exists():
        eb_, ea_ = rd(B / "own/event_conditioned_A_base_rates.csv"), rd(ea)
        for an in sorted(set(eb_.anomaly)):
            xb, xa = eb_[(eb_.anomaly == an) & (eb_.suite == "ALL")], ea_[(ea_.anomaly == an) & (ea_.suite == "ALL")]
            if len(xb) and len(xa):
                row(f"B10 % of successes with '{an}' (all suites)", f"{xb.iloc[0]['% succ with']:.1f} ({int(xb.iloc[0]['succ with'])} of {int(xb.iloc[0].successes)})",
                    f"{xa.iloc[0]['% succ with']:.1f} ({int(xa.iloc[0]['succ with'])} of {int(xa.iloc[0].successes)})",
                    round(xb.iloc[0]['% succ with']) != round(xa.iloc[0]['% succ with']))
    else:
        notes.append("B10 event statistics: own_event_conditioned.py is an S-C2 step (it also scores the probes).")
    L = ["# Stage S-C1: headline numbers made final (campaign 1, all suites; no trained probe)", "",
         f"before = `{B}`, after = `{A}` ({pd.Timestamp.now():%Y-%m-%d %H:%M}, `scripts/g0b_headline_SC1.py`). "
         "AUROC x100; [init] = bootstrap over scenes within task (or episodes for the audit rows), [task] = over tasks. "
         "'changed (DR1)' = differs at the precision printed in the draft.", "",
         "| quantity | before | after | changed (DR1) |", "|---|---|---|---|"] + rows + ["", "Notes:", ""] + \
        [f"- {n}" for n in notes if n]
    out = RUN / "results/gpu0_rerun/headline_S-C1.md"
    out.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
