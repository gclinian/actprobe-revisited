"""[exp-M0] Harness verification (step 2): the metric functions of src/method/metrics.py applied to the SAVED TEST
scores of the reference detectors (the only permitted test-fold read of the screening work) must reproduce
  (a) results/audit_CV/metrics_summary.csv  PAPER (q025/all/pooled), RUN (q025 and q050 / atrisk / within):
      full, feat_only, lang_only (seed mean and seed ensemble), stac_cumsum, task_prior; and
      results/runlevel/metrics_summary.csv for ev_bal10 (RUN) and comp_ev_res10 (PAPER, seen);
  (b) alarms at alpha = 0.15: results/runlevel/alarms_agg.csv (far_sd, far_max) and results/audit_CV/alarms_agg.csv
      (fpr015, tpr015, informedness_within; fold means) for full, feat_only, stac_cumsum, task_prior;
  (c) the decision analysis results/opvalue/selected.csv (seen, val_loo, budgets 5 / 10 %): timer, task_gate,
      gate+timer, full_global, gate+full_global OR timer, gate+feat_only_global OR timer,
      gate+stac_cumsum_tasknorm_global OR timer (test failure time saved, test successes lost, parameters).
All runs are read as ORIGINALS (prefer_valid=False): the audited numbers were computed from them.
Usage: CUDA_VISIBLE_DEVICES="" python -B scripts/m_verify.py [--parts abc] [--settings ...]
Out:   results/method/m_harness_verification.md (+ m_harness_verification.csv)
"""
import argparse
import csv
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
for v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[v] = "1"
RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
import numpy as np  # noqa: E402

from method import data as D  # noqa: E402
from method import metrics as M  # noqa: E402

OUT = RUN / "results/method"
TOL = 1e-9


def read_csv(p):
    with open(p) as f:
        return list(csv.DictReader(f))


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


# ------------------------------------------------------------------------------------------------------ (a)
def part_a(b):
    rows = []
    C = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r
         for r in read_csv(RUN / "results/audit_CV/metrics_summary.csv") if r["benchmark"] == b}
    E = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r
         for r in read_csv(RUN / "results/runlevel/metrics_summary.csv") if r["benchmark"] == b}
    targets = [("full", C, True), ("feat_only", C, True), ("lang_only", C, True), ("stac_cumsum", C, False),
               ("task_prior", C, False), ("ev_bal10", E, True), ("comp_ev_res10", E, True)]
    for prot in D.PROTOCOLS:
        fl = D.folds(b, prot)
        for det, ref, learned in targets:
            seeds = [0, 1, 2, "ens"] if learned else ["det"]
            vals = {}
            for s in seeds:
                units = []
                for f in fl:
                    sc, eps, _ = D.load_saved(b, f, det, s if s != "det" else None, "test", prefer_valid=False)
                    units.append((sc, eps))
                vals[s] = M.auroc_units(units, b, snap=learned)
            checks = [("PAPER", "paper", ("q025", "all", "pooled")), ("RUN q25", "run_q025", ("q025", "atrisk", "within")),
                      ("RUN q50", "run_q050", ("q050", "atrisk", "within"))]
            for lab, key, (w, sub, pool) in checks:
                r = ref.get((b, prot, det, w, sub, pool))
                if r is None:
                    continue
                if learned:
                    mine = [("seed mean", float(np.mean([vals[s][key] for s in [0, 1, 2]])), fnum(r["mean"])),
                            ("ensemble", vals["ens"][key], fnum(r["ens"]))]
                else:
                    mine = [("det", vals["det"][key], fnum(r["value"]))]
                for kind, m_, a_ in mine:
                    rows.append(dict(part="a", setting=b, protocol=prot, detector=det, metric=f"{lab} ({kind})",
                                     mine=100 * m_, audited=100 * a_, abs_diff=abs(100 * m_ - 100 * a_),
                                     printed_match=f"{100*m_:.1f}" == f"{100*a_:.1f}",
                                     exact=abs(m_ - a_) < TOL or (np.isnan(m_) and np.isnan(a_))))
    return rows


# ------------------------------------------------------------------------------------------------------ (b)
def part_b(b):
    rows = []
    RA = {(r["benchmark"], r["protocol"], r["detector"]): r for r in read_csv(RUN / "results/runlevel/alarms_agg.csv")
          if r["benchmark"] == b}
    CA = {(r["benchmark"], r["protocol"], r["detector"]): r for r in read_csv(RUN / "results/audit_CV/alarms_agg.csv")
          if r["benchmark"] == b}
    for prot in D.PROTOCOLS:
        fl = D.folds(b, prot)
        for det in ["full", "feat_only", "stac_cumsum", "task_prior"]:
            seeds = [0, 1, 2] if det in D.C_PROBES else [None]
            per = []
            for s in seeds:
                pairs = []
                for f in fl:
                    vs, ve, _ = D.load_saved(b, f, det, s, "val", prefer_valid=False)
                    ts, te, _ = D.load_saved(b, f, det, s, "test", prefer_valid=False)
                    pairs.append(((vs, ve), (ts, te)))
                per.append(M.alarm_units(pairs, b))
            mean = lambda k: float(np.nanmean([p[k] for p in per]))  # noqa: E731
            ra, ca = RA.get((b, prot, det)), CA.get((b, prot, det))
            items = [("far_sd", mean("far_sd"), fnum(ra["far_sd_mean"]) if ra else float("nan")),
                     ("far_max", mean("far_max"), fnum(ra["far_max_mean"]) if ra else float("nan")),
                     ("fpr015 (fold mean)", mean("fpr_unit_mean"), fnum(ca["fpr015_mean"]) if ca else float("nan")),
                     ("tpr015 (fold mean)", mean("tpr_unit_mean"), fnum(ca["tpr015_mean"]) if ca else float("nan")),
                     ("informedness_within x100 (fold mean)", mean("informedness_unit_mean"),
                      100 * fnum(ca["informedness_within_mean"]) if ca else float("nan"))]
            for lab, m_, a_ in items:
                rows.append(dict(part="b", setting=b, protocol=prot, detector=det, metric=lab, mine=m_, audited=a_,
                                 abs_diff=abs(m_ - a_), printed_match=f"{m_:.1f}" == f"{a_:.1f}",
                                 exact=abs(m_ - a_) < 1e-7 or (np.isnan(m_) and np.isnan(a_))))
    return rows


# ------------------------------------------------------------------------------------------------------ (c)
RULES_C = ["timer", "task_gate", "gate+timer", "full_global", "gate+full_global OR timer",
           "gate+feat_only_global OR timer", "gate+stac_cumsum_tasknorm_global OR timer"]


def part_c(b):
    rows = []
    sel = [r for r in read_csv(RUN / "results/opvalue/selected.csv") if r["setting"] == b and r["val_split"] == "val_loo"]
    ref = {(r["rule"], r["seed"], float(r["budget"])): r for r in sel}
    fl = D.folds(b, "seen")
    rec = D.cache(b)["episodes"]
    units = []
    for f in fl:
        fx = D.read_fold(b, f)
        units.append(dict(name=f, train=fx["train"], val=fx["val"], test=fx["test"]))
    # STAC task-norm: training-free cumsum(TCE) of the train episodes computed from the released features (as the
    # stac_cumsum baseline: float32 cumsum), checked against the saved baseline files where they exist
    stac_full = {i: np.cumsum(e["raw2"][:, 1].astype(np.float32)).astype(np.float64) for i, e in rec.items()}
    det_scores = {}
    for f in fl:
        for split in ("val", "test"):
            sc, eps, _ = D.load_saved(b, f, "stac_cumsum", None, split, prefer_valid=False)
            for s_, e in zip(sc, eps):
                assert np.array_equal(s_, stac_full[e["audit_id"]]), "stac recomputation differs"
    out_sel = {}
    for seed in [0, 1, 2]:
        dets = {}
        for name in ["full", "feat_only"]:
            dets[name] = {}
            for u in units:
                dd = {}
                for split in ("val", "test"):
                    sc, eps, _ = D.load_saved(b, u["name"], name, seed, split, prefer_valid=False)
                    m = {e["audit_id"]: s_ for s_, e in zip(sc, eps)}
                    dd[split] = [m[i] for i in u[split]]
                dets[name][u["name"]] = dd
        if seed == 0:
            dets["stac_cumsum_tasknorm"] = {}
            for u in units:
                tasks = [rec[i]["task_id"] for g in ("val", "test") for i in u[g]]
                scale = M.stac_tasknorm_scale(u["train"], rec, stac_full, tasks)
                dets["stac_cumsum_tasknorm"][u["name"]] = {g: [stac_full[i] / scale[rec[i]["task_id"]] for i in u[g]]
                                                           for g in ("val", "test")}
        S = M.build_setting(b, units, rec, dets)
        rules = [r for r in RULES_C if seed == 0 or ("full" in r or "feat_only" in r)]
        res = M.evaluate_rules(S, rules)
        for (rule, B), r in res.items():
            sd = "det" if not ("full" in rule or "feat_only" in rule) else f"seed{seed}"
            out_sel[(rule, sd, B)] = r
    for (rule, sd, B), r in sorted(out_sel.items()):
        a = ref.get((rule, sd, B))
        if a is None:
            continue
        ms = (r["test_fail_saved"] if r else 0.0, r["test_succ_lost"] if r else 0.0)
        as_ = (fnum(a["test_fail_saved"]), fnum(a["test_succ_lost"]))
        par = M.A2.pstr(r) if r else "none feasible"
        for lab, m_, a_ in [("test failure time saved %", ms[0], as_[0]), ("test successes lost %", ms[1], as_[1])]:
            rows.append(dict(part="c", setting=b, protocol="seen", detector=f"{rule} [{sd}] B={B:.0%}", metric=lab,
                             mine=100 * m_, audited=100 * a_, abs_diff=abs(100 * m_ - 100 * a_),
                             printed_match=f"{100*m_:.1f}" == f"{100*a_:.1f}", exact=abs(m_ - a_) < TOL,
                             note=("params equal" if par == a["params"] else f"params differ: {par} vs {a['params']}")))
    return rows


def run(args):
    b, parts = args
    t0 = time.time()
    rows = []
    if "a" in parts:
        rows += part_a(b)
    if "b" in parts:
        rows += part_b(b)
    if "c" in parts:
        rows += part_c(b)
    print(f"{b}: {len(rows)} checks in {time.time()-t0:.0f}s", flush=True)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", default="abc")
    ap.add_argument("--settings", nargs="+", default=D.SETTINGS)
    ap.add_argument("--procs", type=int, default=5)
    a = ap.parse_args()
    with Pool(min(a.procs, 6)) as pool:
        res = pool.map(run, [(b, a.parts) for b in a.settings])
    rows = [r for x in res for r in x]
    OUT.mkdir(parents=True, exist_ok=True)
    cols = ["part", "setting", "protocol", "detector", "metric", "mine", "audited", "abs_diff", "printed_match", "exact",
            "note"]
    with (OUT / "m_harness_verification.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    write_md(rows, a)


def write_md(rows, a):
    L = ["# Screening harness verification (exp-M0, step 2)", "",
         "Metric functions of `src/method/metrics.py` (wrappers of `scripts/cv_lib.py`, the repo's `fcp_tau`, and "
         "`scripts/opv_analysis2.py`'s Setting / grid / select2) applied to the SAVED TEST scores of the reference "
         "detectors, read as the original runs (the audited numbers were computed from them; GPU-0 re-runs are not "
         "used here). This is the only test-fold read of the screening work. Generated by `scripts/m_verify.py`.", "",
         "Columns: mine / audited in the audited file's units (AUROC x100, %); `printed` = equal at one decimal "
         "(the precision of the summary tables); `exact` = |diff| < 1e-9 (AUROC, decision fractions) or 1e-7 (alarm "
         "percentages)."]
    n = len(rows)
    n_ex = sum(bool(r["exact"]) for r in rows)
    n_pr = sum(bool(r["printed_match"]) for r in rows)
    L += ["", f"**Totals: {n} checks; exact {n_ex}; equal at printed precision {n_pr}; "
              f"differing {n - n_pr}.**", ""]
    bad = [r for r in rows if not r["printed_match"] or not r["exact"] or "differ" in r.get("note", "")]
    L += ["## Checks that are not exact (or whose parameters differ)", ""]
    if not bad:
        L.append("none")
    else:
        L += ["| part | setting | protocol | detector | metric | mine | audited | diff | note |", "|---|---|---|---|---|---|---|---|---|"]
        for r in bad:
            L.append(f"| {r['part']} | {r['setting']} | {r['protocol']} | {r['detector']} | {r['metric']} | {r['mine']:.4f} | "
                     f"{r['audited']:.4f} | {r['abs_diff']:.2e} | {r.get('note', '')} |")
    for part, title in [("a", "(a) AUROCs vs results/audit_CV/metrics_summary.csv and results/runlevel/metrics_summary.csv"),
                        ("b", "(b) Alarms at alpha = 0.15 vs results/runlevel/alarms_agg.csv and results/audit_CV/alarms_agg.csv"),
                        ("c", "(c) Decision analysis vs results/opvalue/selected.csv (seen, val_loo)")]:
        pr = [r for r in rows if r["part"] == part]
        if not pr:
            continue
        L += ["", f"## {title}", "", f"{len(pr)} checks; exact {sum(bool(r['exact']) for r in pr)}; printed-precision "
              f"equal {sum(bool(r['printed_match']) for r in pr)}; max |diff| {max(r['abs_diff'] for r in pr):.2e}", "",
              "| setting | protocol | detector | metric | mine | audited | printed equal | exact | note |",
              "|---|---|---|---|---|---|---|---|---|"]
        for r in pr:
            L.append(f"| {r['setting']} | {r['protocol']} | {r['detector']} | {r['metric']} | {r['mine']:.2f} | "
                     f"{r['audited']:.2f} | {'yes' if r['printed_match'] else 'NO'} | {'yes' if r['exact'] else 'NO'} | "
                     f"{r.get('note', '')} |")
    (OUT / "m_harness_verification.md").write_text("\n".join(L) + "\n")
    print(f"checks {n}, exact {n_ex}, printed {n_pr}")


if __name__ == "__main__":
    main()
