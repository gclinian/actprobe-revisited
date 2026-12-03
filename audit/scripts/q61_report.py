"""[exp-P2F] Q61: write results/method_own/q61_far_definition.md from results/method_own/q61_far_definition.json and the
code survey below (formatting only).   python -B scripts/q61_report.py"""
from __future__ import annotations

import json
import math
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
J = json.loads((RUN / "results/method_own/q61_far_definition.json").read_text())
SU = ["mean4", "libero_10", "libero_spatial", "libero_goal", "libero_object"]
SH = dict(mean4="four-suite mean", libero_10="LIBERO-10", libero_spatial="spatial", libero_goal="goal", libero_object="object")
NM = dict(actprobe="ActProbe (ens)", all_gbt="all_gbt", stac_single="STAC-Single", all_stack="all_stack",
          safe_mlp="SAFE-MLP (ens)", safe_lstm="SAFE-LSTM (ens)")
CASES = [("unseen/R", "unseen, R (registered protocol)"), ("unseen/C", "unseen, C (Q58)"), ("unseen/T", "unseen, T (Q58)"),
         ("seen/R", "seen, R (registered protocol)")]


def f(x):
    return "–" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:.1f}"


m = J["meta"]
L = ["# Q61: false-alarm rates with a pooled vs a per-suite threshold (own SmolVLA rollouts, no new fit)", "",
     f"[exp-P2F], {m['date']}, HEAD {m['head'][:7]}. Prediction Q61 (`predictions.tsv`, 94de98e). Script "
     "`scripts/q61_far_definition.py` (functions of `scripts/e3_eval.py` / `src/method_own/metrics.alarms`, unchanged); "
     "scores: `results/method_own/eval/scores` (token 928f258) and `results/method_own/q58/scores` (Q58, c29f1a9).", "",
     "**Definition (from the code).** `e3_eval.panel` (lines 512-518): for suite s and each fold f one pair (calibration "
     "= all validation episodes of fold f, i.e. the four suites; target = fold f's test episodes of suite s); "
     "`metrics.alarms` (lines 169-193): tau = split-conformal (alpha .15) on the q = .25 window maxima of the "
     "calibration successes, alarm iff the target episode's window maximum >= tau, rate = alarms / target successes "
     "pooled over the five folds' pairs, per-task sd / max over tasks with >= 5 target successes. **Four-suite mean** "
     "(`e3_eval.panel` lines 546-553): the arithmetic mean of the four suites' values (not pooled over episodes); the "
     "same mean is used for the per-suite threshold. The per-suite threshold differs only in the calibration set "
     "(fold f's validation episodes of suite s). The window is per suite (ceil(.25 x the suite's step limit)), so under "
     "the pooled threshold the validation successes of short-horizon suites and of LIBERO-10 (50 calls) share one tau.", "",
     f"**Reproduction.** The pooled-threshold numbers (fpr, tpr, far_sd, far_max, n_tasks_far per suite; mean4) of "
     f"`RESULT.json` (unseen and seen R; six detectors) and of `RESULT_q58.json` (unseen C, T) are reproduced: "
     f"{m['reproduction']['numbers']} numbers, max |diff| {m['reproduction']['max_abs_diff']:.3g} "
     "(unseen R: ActProbe 37.5, all_gbt 20.3, STAC-Single 16.1).", ""]
for case, title in CASES:
    R = J["results"][case]
    L += [f"## {title}: realised false-alarm rate on test successes at the 15 % target (%)", "",
          "| detector | threshold | " + " | ".join(SH[s] for s in SU) + " | per-task sd (mean4) | per fold, mean4 (0-4) |",
          "|---|---|" + "---|" * len(SU) + "---|---|"]
    for row in [r for r in NM if r in R]:
        for mode, mn in (("pooled", "pooled (registered)"), ("per_suite", "per suite")):
            c = R[row][mode]
            pf = " / ".join(f(c["mean4"]["per_fold"][k]) for k in sorted(c["mean4"]["per_fold"]))
            L.append(f"| {NM[row]} | {mn} | " + " | ".join(f(c[s]["fpr"]) for s in SU) + f" | {f(c['mean4']['far_sd'])} | {pf} |")
    L += ["", "Per suite and fold (per-suite threshold): " + "; ".join(
        f"{NM[row]} " + ", ".join(f"{SH[s]} " + "/".join(f(R[row]['per_suite'][s]['per_fold'][k]) for k in sorted(R[row]['per_suite'][s]['per_fold']))
                                  for s in SU[1:]) for row in [r for r in ("actprobe", "all_gbt", "stac_single") if r in R]) + ".", ""]
L += ["## Q61 as numbers (inside / outside computed mechanically)", "",
      "| part | quantity | value | registered range | inside |", "|---|---|---|---|---|"]
for p in J["q61"]:
    if p["part"] == "e":
        val = "; ".join(f"{NM[k]} {v:+.1f}" for k, v in p["value"].items())
        ins = (f"{'inside' if p['inside_main3'] else 'OUTSIDE'} (ActProbe, all_gbt, STAC-Single); "
               f"{'inside' if p['inside_all_saved'] else 'OUTSIDE'} (all six detectors with saved scores)")
    else:
        val = f"{p['value']:.1f}"
        ins = "inside" if p["inside"] else "OUTSIDE"
    L.append(f"| ({p['part']}) | {p['what']} | {val} | {p['range']} | {ins} |")
L += ["", "## Where thresholds and rule parameters come from (read from the code)", "",
      "| quantity (where reported) | code | calibration / parameter source |", "|---|---|---|",
      "| false-alarm rate fpr / tpr, per-task far_sd / far_max at alpha .15 — round-7 test evaluation (§5.11), Q57 (`r9_eval.py` calls `E.panel`, lines 102 / 106), Q58 (`q58_eval.evaluate_protocol` calls `E.panel`, line 184) | `scripts/e3_eval.py: panel` lines 512-518 -> `metrics.alarms` | **pooled over the four suites**: tau from all validation episodes of the fold (`folds[f]['val']`); target = one suite's test episodes; mean4 = mean of suite values |",
      "| the same quantities in Q49 and Q56 | `scripts/q49_lib.py: panel_metrics` lines 248-281 (Q49 `q49_run.py` lines 102-103; Q56 `q56_run.py` line 102) | **pooled over the four suites** (`folds_red[f]['val']` unrestricted), same as e3_eval.panel |",
      "| pooled metric with task prior ('paper_prior', 'pooled: all_gbt with prior') — §5.11, Q57, Q58 | `scripts/e3_eval.py: with_prior` lines 313-330 (called by `panel`, line 470) | **pooled**: Platt coefficients fitted on all validation episodes of the fold (four suites); task prior from the training part per task, unseen tasks fall back to the training failure rate of all four suites (line 320) |",
      "| DR-M5 frontier (levels, differences, 'at 5 % / 10 % realised loss', 'max realised loss', points) — §5.11, Q49, Q56, Q57, Q58, Q58b, Q59 | `scripts/e3_eval.py: frontier_cell` line 735 (units' train / val / test restricted to suite s) -> `decision._setting` (lines 86-110) -> `opv_analysis2.det_global` (lines 234-252); `q49_lib.frontier_suite` lines 186-195 (same restriction) | **per suite in every respect**: tau = split-conformal on the unit's (= the suite's) validation successes; timer from the suite's training-part successes (per task seen; pooled over the suite's tasks unseen, `TrainPooledTimerSetting`); gate rates per task from the suite's training part (seen; gate off unseen); rule parameters chosen on the suite's validation part (`frontier.frontier_points`); task / scene draws per suite (seed BOOT_SEED + 7 + suite index + 50 unseen); mean4 = mean of the suites' curves per draw |",
      "| frontier pooled over 40 tasks ('pooled over 40 tasks: +0.5' in §5.11; `frontier_pooled` in RESULT.json) | `scripts/e3_eval.py: frontier_pooled` lines 887-912 (units line 898 = whole folds) | **pooled over the four suites**: one setting of 40 tasks; tau, timer and rule parameters from all suites' validation / training episodes |",
      "| fixed-budget decision value dec10 / lost10 / dec5 / lost5 and 'decision value at the 10 % fixed budget' (development screen, rounds 7-9; `screen.tsv`; Q57's screen reproduction) | `scripts/e3_screen.py: panel` lines 138-185 (ids of one suite, line 143; `DC.decision(prot, halves, ...)` line 173) -> `decision.decision` / `_setting` | **per suite**: halves of the suite's development episodes; tau, timer, gate and rule parameters from the suite's half; no test-fold evaluation computes dec10 (`e3_eval.py` has no `decision.decision` call) |",
      "| development-screen false alarms far_sd / far_max | `scripts/e3_screen.py: panel` lines 165-170 -> `metrics.alarms` | **per suite** (halves of the suite's episodes, both directions) |",
      "| round-8 rehearsal monitor (R1, Q46) false-alarm spread | `scripts/e3_eval_rim.py` lines 494-503 | LIBERO-10 only: a single suite |",
      "| Q59 (π0 and SmolVLA LIBERO-10 anchor): false alarms, frontier | `scripts/q59_eval.py: evaluate_cell` (e3_eval.panel / frontier_cell on LIBERO-10 episodes only) | within the one suite |",
      "| released-data harness (`scripts/m_eval.py`, `src/method/`): alarms (global and per-task tau), decision rule, timer | `m_eval.alarms` lines 221-255, `m_eval.decision` lines 258-300 (`M.build_setting(b, units, ...)`, units from `R[f]` of setting b; folds `D.read_fold(b, fold)`, `roles` lines 126-135) | **per setting** (pi0_libero, openvla_libero, groot_robocasa, pi05_robocasa, pi05_robocasa_multistage): calibration on the setting's own validation split, pooled over that setting's tasks only; no pooling over settings. The two LIBERO settings hold 10 tasks each (one suite); the RoboCasa settings 22 / 24 / 5 tasks of one benchmark |", "",
      "**Item 4 (fixed-budget decision values with per-suite thresholds):** not applicable — the only fixed-budget "
      "decision values (`dec10`, `lost10`, `dec5`, `lost5`) are those of the development screen, and they are computed per "
      "suite already (row above); the test-fold evaluation reports the DR-M5 frontier only, which is per suite.", ""]
(RUN / "results/method_own/q61_far_definition.md").write_text("\n".join(L) + "\n")
print("written", len(L), "lines")
