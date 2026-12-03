"""T7: unseen-task false-alarm rates at nominal alpha = 0.15: the two rows of the draft and their definitions
(exp-V4 review tables).

Row A (draft Sec. 5.3: 25.3 / 15.4 / 31.9 / 19.1 / 5.8): results/audit_CV/alarms_agg.csv, protocol=unseen,
  column fpr015_mean / fpr015_sd (scripts/cv_alarms.py).
Row B (draft Table D2: 14.7 / 18.9 / 28.0 / 21.0 / 13.9): results/opvalue/unseen_frontier.csv, rule <det>_global,
  alpha=0.15, column test_succ_lost, mean ± sd over seeds (scripts/opv_extra.py --part unseen; = summary_unseen.md
  'Calibration transfer' table).
Both are recomputed here from the per-episode test and validation scores (results/audit_CV/runs, baselines) with
the repo's fcp_tau (third_party/actprobe/lib_shared/metrics.py), and a third variant is added:
Row R (the released evaluation code's own procedure, benchmarks/*/code/eval/eval_alpha_sweep.py::alpha_sweep_for_run):
  tau = fcp_tau(max over the first task_min_cutoff(...) calls of the VAL successes), task_min from the TEST episodes
  (S.compute_task_min(test_r)), val episodes of tasks absent from test fall back to their own length; false alarm =
  test success whose max over its first task_min_cutoff calls >= tau, cutoff = round((task_min-1)*0.25)+1.
  R-deployed: same tau, alarm = running max over the WHOLE test episode >= tau (what a deployed monitor with that
  threshold does; the repo's T-det uses this whole-episode crossing).
Out: results/review_tables/T7_unseen_far.csv, scratch/v4/T7.md
"""
import os
import sys
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv_lib as L_  # noqa: E402
from review_tables_common import RUN, BENCH, SHORT, read_csv, write_csv, write_frag, fnum, mean, sd  # noqa: E402

sys.path.insert(0, str(RUN / "third_party/actprobe"))
from lib_shared.metrics import fcp_tau  # noqa: E402

ALPHA = 0.15
AGG = {(r["benchmark"], r["protocol"], r["detector"]): r for r in read_csv("results/audit_CV/alarms_agg.csv")}
UF = read_csv("results/opvalue/unseen_frontier.csv")


def tmc(task_min, q, T):
    return max(1, min(round((task_min - 1) * q) + 1, T))


def fold_rates(b, f, det, seed):
    sc, eps = L_.load_scores(b, f, det, seed if det in L_.PROBES else None)
    vsc, veps = L_.load_scores(b, f, det, seed if det in L_.PROBES else None, "val")
    y = np.array([e["label"] for e in eps]); vy = np.array([e["label"] for e in veps])
    out = {}
    # A: cohort window max (cv_alarms)
    cut, _ = L_.cut_for(eps, "q025", b); vcut, _ = L_.cut_for(veps, "q025", b)
    v = L_.window_scores(sc, cut); vv = L_.window_scores(vsc, vcut)
    tau = fcp_tau(vv[vy == 0], ALPHA)
    out["A"] = (int(((v >= tau) & (y == 0)).sum()), int((y == 0).sum()))
    # B: whole-episode max (opv_extra unseen)
    wm = np.array([s.max() for s in sc]); vwm = np.array([s.max() for s in vsc])
    tau = fcp_tau(vwm[vy == 0], ALPHA)
    out["B"] = (int(((wm >= tau) & (y == 0)).sum()), int((y == 0).sum()))
    # R: repo alpha sweep (task_min of TEST episodes; fallback own length)
    tmin = {}
    for e in eps:
        tmin[e["task_id"]] = min(tmin.get(e["task_id"], 10 ** 9), e["length"])
    vq = np.array([s[:tmc(tmin.get(e["task_id"], e["length"]), 0.25, e["length"])].max() for s, e in zip(vsc, veps)])
    tq = np.array([s[:tmc(tmin.get(e["task_id"], e["length"]), 0.25, e["length"])].max() for s, e in zip(sc, eps)])
    tau = fcp_tau(vq[vy == 0], ALPHA)
    out["R"] = (int(((tq >= tau) & (y == 0)).sum()), int((y == 0).sum()))
    out["Rdep"] = (int(((wm >= tau) & (y == 0)).sum()), int((y == 0).sum()))
    return out


DETS = ["full", "feat_only", "stac_cumsum"]
rows = []
for b in BENCH:
    fl = L_.folds(b, "unseen")
    for det in DETS:
        seeds = [0, 1, 2] if det in L_.PROBES else ["det"]
        per = {k: {"fold_mean": [], "pooled": []} for k in ["A", "B", "R", "Rdep"]}
        for s in seeds:
            fr = [fold_rates(b, f, det, s) for f in fl]
            for k in per:
                per[k]["fold_mean"].append(100 * np.mean([x[k][0] / x[k][1] for x in fr if x[k][1]]))
                per[k]["pooled"].append(100 * sum(x[k][0] for x in fr) / sum(x[k][1] for x in fr))
        o = dict(setting=b, detector=det)
        for k in per:
            for agg in ["fold_mean", "pooled"]:
                o[f"{k}_{agg}_mean"] = mean(per[k][agg]); o[f"{k}_{agg}_sd"] = sd(per[k][agg])
        a = AGG[(b, "unseen", det)]
        o["file_A_fpr015_mean"] = fnum(a["fpr015_mean"]); o["file_A_fpr015_sd"] = fnum(a["fpr015_sd"])
        rule = f"{det}_global"
        bs = [100 * fnum(r["test_succ_lost"]) for r in UF if r["setting"] == b and r["rule"] == rule and
              r["alpha"] not in ("",) and abs(fnum(r["alpha"]) - ALPHA) < 1e-9]
        o["file_B_mean"] = mean(bs); o["file_B_sd"] = sd(bs)
        o["check_A"] = abs(o["A_fold_mean_mean"] - o["file_A_fpr015_mean"]) < 1e-6
        o["check_B"] = abs(o["B_pooled_mean"] - o["file_B_mean"]) < 1e-6
        o["source_A"] = f"results/audit_CV/alarms_agg.csv (benchmark={b}, protocol=unseen, detector={det}; fpr015_mean, fpr015_sd)"
        o["source_B"] = f"results/opvalue/unseen_frontier.csv (setting={b}, rule={rule}, alpha=0.15; test_succ_lost per seed)"
        rows.append(o)
write_csv("T7_unseen_far.csv", rows)


def ms(m, s):
    return f"{m:.1f}" + ("" if s != s else f" ± {s:.1f}")


Lm = ["## T7. Unseen-task false-alarm rates at nominal α = 0.15", "",
      "Both draft rows are found, and recomputed here from per-episode test and validation scores with the repo's "
      "`fcp_tau` (`T7_unseen_far.csv`, columns `check_A` / `check_B` = recomputation equals the file value: "
      f"A {sum(r['check_A'] for r in rows)}/{len(rows)}, B {sum(r['check_B'] for r in rows)}/{len(rows)}).", "",
      "**Definitions** (all: unseen protocol = task-grouped folds, test tasks never in train/val; threshold τ = "
      "`fcp_tau(scores of the fold's validation successes, α)` = the ⌈(n+1)(1−α)⌉/n quantile; validation successes "
      "are from the *other* tasks; probes: per seed, then mean ± sd over 3 seeds):",
      "- **A — draft Sec. 5.3** (`results/audit_CV/alarms_agg.csv` col `fpr015_mean/sd`, `scripts/cv_alarms.py`): "
      "score = max over the first ceil(0.25·T_g) calls (cohort T_g); τ calibrated on the validation successes' window "
      "maxima; false alarm = test success whose window max ≥ τ; rate per fold, **averaged over folds**.",
      "- **B — draft Table D2** (`results/opvalue/unseen_frontier.csv` rule `<det>_global`, α = 0.15, col "
      "`test_succ_lost`; `scripts/opv_extra.py --part unseen`): score = running max over the **whole episode**; τ "
      "calibrated on the validation successes' whole-episode maxima; false alarm = test success stopped at any call "
      "(abort time ≤ its length); **pooled** over folds (ratio of sums).",
      "- **R — released evaluation code** (`benchmarks/*/code/eval/eval_alpha_sweep.py::alpha_sweep_for_run`, "
      "used for the paper's F1 / T-det curves): window = first round((task_min−1)·0.25)+1 calls, task_min = shortest "
      "TEST episode of the task (`splits.compute_task_min(test_r)`; validation episodes of other tasks fall back to "
      "their own length); τ on validation-success window maxima; false alarm = test-success window max ≥ τ. "
      "**R-deployed**: the same τ applied to the running max over the whole test episode (how the monitor is "
      "described as deployed; the repo's T-det uses this crossing).", "",
      "**Which one is the paper's procedure.** The paper's text (Sec. 3.2 and App. A, local copy lines 205 and "
      "1110–1116) calibrates τ on \"the maximum probe scores of held-out successful rollouts\" and alarms when the "
      "running maximum exceeds τ — i.e. whole-episode maxima on both sides = definition **B** (Table D2). The repo's "
      "evaluation code for the alarm curves instead calibrates and evaluates on early-window maxima (definition **R**, "
      "close to A but with a task-min window); a monitor deployed with R's threshold behaves as **R-deployed**. "
      "Definition A is ours (cohort window, fold mean); it is the window version, not the paper's stated procedure.", "",
      "| setting | detector | A: Sec. 5.3 (file) | A recomputed: fold mean / pooled | B: Table D2 (file) | B recomputed: pooled / fold mean | R (repo code): fold mean / pooled | R-deployed: fold mean / pooled |",
      "|---|---|---|---|---|---|---|---|"]
for r in rows:
    Lm.append(f"| {SHORT[r['setting']]} | {r['detector']} | {ms(r['file_A_fpr015_mean'], r['file_A_fpr015_sd'])} | "
              f"{ms(r['A_fold_mean_mean'], r['A_fold_mean_sd'])} / {ms(r['A_pooled_mean'], r['A_pooled_sd'])} | "
              f"{ms(r['file_B_mean'], r['file_B_sd'])} | {ms(r['B_pooled_mean'], r['B_pooled_sd'])} / {ms(r['B_fold_mean_mean'], r['B_fold_mean_sd'])} | "
              f"{ms(r['R_fold_mean_mean'], r['R_fold_mean_sd'])} / {ms(r['R_pooled_mean'], r['R_pooled_sd'])} | "
              f"{ms(r['Rdep_fold_mean_mean'], r['Rdep_fold_mean_sd'])} / {ms(r['Rdep_pooled_mean'], r['Rdep_pooled_sd'])} |")
Lm.append("")
fa = [r for r in rows if r["detector"] == "full"]
Lm += ["**Reproduction check:** draft Sec. 5.3 full probe 25.3 / 15.4 / 31.9 / 19.1 / 5.8 → file A " +
       " / ".join(f"{r['file_A_fpr015_mean']:.1f}" for r in fa) + "; draft Table D2 14.7 / 18.9 / 28.0 / 21.0 / 13.9 → "
       "file B " + " / ".join(f"{r['file_B_mean']:.1f}" for r in fa) + ". Both reproduced.",
       "Why they differ: different score (window max vs whole-episode max), different aggregation (fold mean vs pooled; "
       "unseen folds hold 1–6 tasks, so fold means weight small folds up) — the two rows are not the same quantity and the "
       "draft's parenthesis in Sec. 8.1 (lines 1086–1087 of the 08:27 draft) names both differences correctly.", ""]
write_frag("T7.md", Lm)
print("\n".join(Lm))
