"""[exp-Q49] Q56 report: results/method_own/q56_firstcall_reference.json -> .md, plus a diagnostic (information only):
share of validation successes whose first-call-referenced whole-episode maximum is exactly 0 (the score never rises
above its first-call value), the quantity that decides whether the global tau can be 0 (alarm at call 1).

  env/bin/python -B scripts/q56_report.py
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import q49_lib as L  # noqa: E402

RUN = L.RUN
J = RUN / "results/method_own/q56_firstcall_reference.json"
MD = RUN / "results/method_own/q56_firstcall_reference.md"
DETS = ["all_gbt", "actprobe", "stac_single", "safe_lstm"]
NM = {"all_gbt": "all_gbt", "actprobe": "ActProbe (ens)", "stac_single": "STAC-Single", "safe_lstm": "SAFE-LSTM (ens)",
      "gate_timer": "gate + timer"}


def f(x, s=True):
    return "–" if x is None or (isinstance(x, float) and not math.isfinite(x)) else (f"{x:+.1f}" if s else f"{x:.1f}")


def ci(c):
    return f" [{c[0]:+.1f}, {c[1]:+.1f}]" if c else ""


def diagnostic():
    eps, folds, rows = L.load_meta(), L.load_folds(), L.load_rows()
    out = {}
    for prot in ("seen", "unseen"):
        for r in DETS:
            z = n = 0
            for fo, fx in folds.items():
                if not fo.startswith(prot):
                    continue
                for i in fx["val"]:
                    if eps[i]["label"] == 0:
                        s = rows[r][fo][i]
                        z += float(np.max(s - s[0])) == 0.0
                        n += 1
            out.setdefault(prot, {})[r] = dict(val_successes=n, ref_max_zero=z, share=100 * z / n)
    return out


def main():
    o = json.loads(J.read_text())
    dg = diagnostic()
    o["diagnostic_val_success_ref_max_zero"] = dg
    J.write_text(json.dumps(o, indent=1, default=float))
    A = []
    a = A.append
    a("# Q56: first-call-referenced scores (s_t - s_t0) in the unchanged DR-M5 rule (saved test scores, token 928f258)")
    a("")
    a(f"[exp-Q49], computed {o['date']}. Scripts: scripts/q56_run.py (uses scripts/q49_lib.py = the evaluation's functions), "
      "scripts/q56_report.py. Every number: results/method_own/q56_firstcall_reference.json. Post hoc on test folds evaluated "
      "once; promotes nothing.")
    a("")
    a("## Choices fixed before any first-call-referenced number")
    a("")
    a("- D1 t0 = call index 0 for every detector. All four detectors have a finite score at call 0 in all 16,408 val/test "
      "episodes of the ten folds (no NaN anywhere; every score array has n_calls entries); no detector lacks a first-call score. "
      f"STAC-Single's score at call 0 is exactly 0 in all of them (max |s'-s| = {o['stac_first_call_max_abs']}), so referencing "
      "is the identity for STAC-Single.")
    a("- D2 referencing applied to every fold's val and test episodes (each scored by that fold's model); nothing removed; no "
      "label used. Campaign-2 replicates are not used here.")
    a("- D3 registered and referenced rows are computed in the same cells with the registered frontier's task draws (per-suite "
      "seeds), so every difference is paired per draw.")
    a("- D4 same-task AUROC: probes tie-snapped at 1e-6 over the fold's test set as in the evaluation (unsnapped also given); "
      "pooled paper metric on raw windows, q .25.")
    a("- D5 Q56 parts judged mechanically on the point estimates; (d) means change <= -3; (e) |change| < 2 for all_gbt, "
      "change exactly 0 for STAC-Single.")
    a("")
    a("## What in the rule reads the score's level")
    a("")
    a("- Gate: task failure rates of the TRAIN episodes (seen protocol; unseen: no gate). Timer: per task (seen) or pooled "
      "(unseen) quantile of TRAIN success lengths (src/method_own/decision.py TrainTimerSetting / TrainPooledTimerSetting; "
      "validation lengths are not used by the timer in this harness). Neither reads any score.")
    a("- Alarm (det_global, scripts/opv_analysis2.py): the first call at which the running maximum of the per-call score "
      "reaches one global tau = conformal quantile of the whole-episode maxima of the validation successes (non-gated tasks). "
      "There is no separate first-call component, but the running maximum starts at s_0, so the absolute first-call level "
      "enters every episode's running max and every validation maximum. After referencing s'_0 = 0: running maxima are >= 0, "
      "tau >= 0, and an alarm at call 1 can happen only if tau = 0 exactly (then every episode alarms at call 1). Diagnostic "
      "below: share of validation successes whose referenced maximum is exactly 0.")
    a("")
    a("| protocol | " + " | ".join(NM[d] for d in DETS) + " |")
    a("|---|" + "---|" * 4)
    for p in ("unseen", "seen"):
        a(f"| {p} | " + " | ".join(f"{dg[p][d]['share']:.1f} % of {dg[p][d]['val_successes']}" for d in DETS) + " |")
    a("")
    a("## Reproduction")
    a("")
    a(f"Registered rows recomputed in the same cells: max |difference| to RESULT.json {o['repro_max_absdiff']:.1e} over "
      f"{o['protocols']['seen']['repro_n_checks'] + o['protocols']['unseen']['repro_n_checks']} checks (four-suite and per-suite "
      "levels; differences primary / 5 % / 10 % with task-interval bounds; per-suite primary differences with intervals; fpr, "
      "far_sd, paper, run25 four-suite and per suite).")
    a("")
    for p in ("unseen", "seen"):
        d = o["protocols"][p]
        a(f"## {p} folds")
        a("")
        a("Frontier level (3-12 % mean), four-suite mean and per suite (registered -> referenced):")
        a("")
        a("| row | mean4 | " + " | ".join(L.SUITES) + " |")
        a("|---|---|" + "---|" * 4)
        for r in DETS:
            a(f"| {NM[r]} | {f(d['level'][r], False)} -> {f(d['level'][r + '_ref'], False)} | " +
              " | ".join(f"{f(d['level_suite'][r][s], False)} -> {f(d['level_suite'][r + '_ref'][s], False)}" for s in L.SUITES) + " |")
        a(f"| gate + timer | {f(d['level']['gate_timer'], False)} | " + " | ".join(f(d['level_suite']['gate_timer'][s], False) for s in L.SUITES) + " |")
        a("")
        a("Frontier differences, task-level intervals (four-suite mean):")
        a("")
        a("| difference | 3-12 % | at 5 % | at 10 % | " + " | ".join(f"{s} 3-12 %" for s in L.SUITES) + " |")
        a("|---|---|---|---|" + "---|" * 4)
        lab = {"all_gbt-actprobe": "all_gbt - ActProbe (both registered)",
               "all_gbt-actprobe_ref": "all_gbt (registered) - ActProbe (referenced)",
               "all_gbt_ref-actprobe_ref": "all_gbt (referenced) - ActProbe (referenced)",
               "stac_single-actprobe": "STAC - ActProbe (registered)",
               "stac_single_ref-actprobe_ref": "STAC - ActProbe (referenced)",
               "all_gbt-stac_single": "all_gbt - STAC (registered)",
               "all_gbt-safe_lstm": "all_gbt - SAFE-LSTM (registered)",
               "actprobe_ref-actprobe": "ActProbe referenced - registered",
               "all_gbt_ref-all_gbt": "all_gbt referenced - registered",
               "stac_single_ref-stac_single": "STAC referenced - registered",
               "safe_lstm_ref-safe_lstm": "SAFE-LSTM referenced - registered"}
        for k, nm in lab.items():
            x = d["diff"][k]
            a(f"| {nm} | {f(x['primary'])}{ci(x['primary_ci'])} | {f(x['at5'])}{ci(x['at5_ci'])} | {f(x['at10'])}{ci(x['at10_ci'])} | " +
              " | ".join(f"{f(d['diff_suite'][k][s]['primary'])}{ci(d['diff_suite'][k][s]['primary_ci'])}" for s in L.SUITES) + " |")
        a("")
        a("Panel quantities (four-suite mean; per suite in the json): realised false-alarm rate on successes at the 15 % target "
          "(fpr), its per-task sd (far_sd), same-task still-running AUROC q .25 (run25, snapped / exact), pooled paper metric q .25 "
          "(registered -> referenced):")
        a("")
        a("| row | fpr | far_sd | run25 | run25 exact | paper |")
        a("|---|---|---|---|---|---|")
        for r in DETS:
            P0, P1 = d["panel"][r]["mean4"], d["panel"][r + "_ref"]["mean4"]
            a(f"| {NM[r]} | " + " | ".join(f"{f(P0[k], False)} -> {f(P1[k], False)}" for k in ("fpr", "far_sd", "run25", "run25_exact", "paper")) + " |")
        a("")
        a("fpr per suite (registered -> referenced): " + "; ".join(
            f"{NM[r]}: " + ", ".join(f"{s} {d['panel'][r][s]['fpr']:.1f} -> {d['panel'][r + '_ref'][s]['fpr']:.1f}" for s in L.SUITES)
            for r in DETS))
        a("")
        cov = d["coverage"]
        a("Max realised loss reached per suite (coverage; frontier held flat beyond it): " + "; ".join(
            f"{NM[r]} " + "/".join(f"{cov[r][s]:.1f}" for s in L.SUITES) + " -> " + "/".join(f"{cov[r + '_ref'][s]:.1f}" for s in L.SUITES)
            for r in DETS) + f" (order {', '.join(L.SUITES)}).")
        a("")
    a("## Q56 as numbers (mechanical, point estimates)")
    a("")
    a("| part | value | registered range | inside | reference |")
    a("|---|---|---|---|---|")
    for q in o["Q56"]:
        rng = q["range"]
        rs = "<= -3" if rng[0] == -float("inf") or (isinstance(rng[0], str)) else ("exactly 0" if rng == [0, 0] else
              ("|change| < 2" if q["part"].startswith("e1") else f"[{rng[0]}, {rng[1]}]"))
        ref = "; ".join(f"{k} {ci(v).strip()}" if isinstance(v, list) else f"{k} {v:.1f}" for k, v in q["reference"].items())
        a(f"| {q['part']} | {q['value']:+.2f} | {rs} | {'inside' if q['inside'] else 'outside'} | {ref} |")
    a("")
    a("## Caveats")
    a("")
    a("- Post hoc on test folds already evaluated once; Q56 registered at 8c66663 before any referenced number.")
    a("- Referencing is applied to every detector, including our rows; STAC-Single is unchanged by construction (its first-call "
      "error is 0). Rows with suffix 'referenced' use referenced scores in both validation (tau, parameter choice) and test.")
    a("- Point estimates decide the parts; intervals are task-level percentile intervals of the registered draws.")
    MD.write_text("\n".join(A) + "\n")
    print("written", MD)


if __name__ == "__main__":
    main()
