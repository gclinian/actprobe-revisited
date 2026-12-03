"""[exp-Q49] Step 3/4: aggregate scratch/q49/jobs/*.json (from q49_run.py) and results/method_own/q49_repro.json into
results/method_own/q49_recalibration.json and results/method_own/q49_recalibration.md.

  env/bin/python -B scripts/q49_aggregate.py
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import json  # noqa: E402
import math  # noqa: E402
import subprocess  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
JOBS = RUN / "scratch/q49/jobs"
OUTJ = RUN / "results/method_own/q49_recalibration.json"
OUTM = RUN / "results/method_own/q49_recalibration.md"
DETS = ["all_gbt", "actprobe", "stac_single", "safe_lstm"]
NAME = {"all_gbt": "all_gbt", "actprobe": "ActProbe (ens)", "stac_single": "STAC-Single", "safe_lstm": "SAFE-LSTM (ens)",
        "gate_timer": "gate + timer"}
PAIRS = ["all_gbt-actprobe", "stac_single-actprobe", "all_gbt-stac_single", "all_gbt-safe_lstm"]
PNAME = {"all_gbt-actprobe": "all_gbt - ActProbe", "stac_single-actprobe": "STAC - ActProbe",
         "all_gbt-stac_single": "all_gbt - STAC", "all_gbt-safe_lstm": "all_gbt - SAFE-LSTM"}
KS = [5, 10, 20]
SEEDS = list(range(20))


def agg(xs):
    x = np.array(xs, float)
    return dict(mean=float(np.mean(x)), min=float(np.min(x)), max=float(np.max(x)), n=len(x), values=x.tolist())


def f1(x, s=True):
    return "–" if x is None or not math.isfinite(x) else (f"{x:+.1f}" if s else f"{x:.1f}")


def ci(c):
    return "" if not c else f" [{c[0]:+.1f}, {c[1]:+.1f}]"


def main():
    rep = json.loads((RUN / "results/method_own/q49_repro.json").read_text())
    J = {}
    missing = []
    for k in KS:
        for s in SEEDS:
            for p in ("unseen", "seen"):
                f = JOBS / f"k{k}_s{s}_{p}.json"
                if f.exists():
                    J[(k, s, p)] = json.loads(f.read_text())
                else:
                    missing.append(f.name)
    out = dict(registered={}, results={}, checks={}, missing_jobs=missing)
    for p in ("unseen", "seen"):
        fr, pm = rep[p]["frontier"], rep[p]["panel"]
        out["registered"][p] = dict(level=fr["level"], diff=fr["diff"],
                                    panel={r: pm[r]["mean4"] for r in DETS})
    maxd = dict(run25=0.0, run25_exact=0.0)
    for p in ("unseen", "seen"):
        for k in KS:
            js = [J[(k, s, p)] for s in SEEDS if (k, s, p) in J]
            if not js:
                continue
            j0 = J.get((k, 0, p))
            R = dict(n_draws=len(js), n_removed=agg([j["n_removed"]["val"] + j["n_removed"]["test"] for j in js]),
                     n_removed_test=agg([j["n_removed"]["test"] for j in js]), n_eval=js[0]["n_eval"],
                     short_cells=len(js[0]["short"]), fallback_cells=js[0]["fallback"],
                     short_list_seed0=j0["short"] if j0 else None, boot_all=all(j["boot"] for j in js))
            for cond in ("std", "control"):
                C = {}
                C["level"] = {r: agg([j[cond]["frontier"]["level"][r] for j in js]) for r in DETS + ["gate_timer"]}
                C["level_suite_seed0"] = j0[cond]["frontier"]["level_suite"] if j0 else None
                C["coverage_seed0"] = j0[cond]["frontier"]["coverage"] if j0 else None
                C["diff"] = {}
                for pr in PAIRS:
                    d = {}
                    for q in ("primary", "at5", "at10"):
                        d[q] = agg([j[cond]["frontier"]["diff"][pr][q] for j in js])
                        cis = [j[cond]["frontier"]["diff"][pr][q + "_ci"] for j in js if j[cond]["frontier"]["diff"][pr][q + "_ci"]]
                        d[q + "_ci_seed0"] = j0[cond]["frontier"]["diff"][pr][q + "_ci"] if j0 else None
                        if cis:
                            d[q + "_ci_mean_bounds"] = [float(np.mean([c[0] for c in cis])), float(np.mean([c[1] for c in cis]))]
                            d[q + "_ci_draws_incl_zero"] = int(sum(c[0] <= 0 <= c[1] for c in cis))
                            d[q + "_ci_n"] = len(cis)
                    C["diff"][pr] = d
                C["panel"] = {r: {m: agg([j[cond]["panel"][r]["mean4"][m] for j in js])
                                  for m in ("fpr", "tpr", "far_sd", "far_max", "paper", "run25", "run25_exact")} for r in DETS}
                C["panel_suite_seed0"] = {r: j0[cond]["panel"][r] for r in DETS} if j0 else None
                R[cond] = C
            # check: same-task AUROC standardised vs control (same episodes): per suite and draw
            dd = {m: max(abs(j["std"]["panel"][r][s][m] - j["control"]["panel"][r][s][m]) for j in js for r in DETS
                         for s in j["std"]["panel"][r]) for m in ("run25", "run25_exact")}
            R["check_run25_maxabs_std_vs_control"] = dd
            for m in dd:
                maxd[m] = max(maxd[m], dd[m])
            out["results"].setdefault(p, {})[str(k)] = R
    out["checks"]["run25_maxabs_std_vs_control"] = maxd
    out["checks"]["repro_max_absdiff_to_RESULT_json"] = rep["max_absdiff"]
    # Q49 at k = 10
    Q = {}
    if "10" in out["results"].get("unseen", {}) and "10" in out["results"].get("seen", {}):
        U, S = out["results"]["unseen"]["10"], out["results"]["seen"]["10"]
        reg_u, reg_s = out["registered"]["unseen"], out["registered"]["seen"]

        def part(name, vals, lo, hi, extra=None, ref=None):
            v = float(np.mean(vals))
            d = dict(value_mean_over_draws=v, min=float(np.min(vals)), max=float(np.max(vals)), range=[lo, hi],
                     inside=bool(lo <= v <= hi), draws_inside=int(sum(lo <= x <= hi for x in vals)), n_draws=len(vals))
            if ref is not None:
                d["reference"] = ref
            if extra:
                d.update(extra)
            Q[name] = d

        part("a: ActProbe fpr at 15 % target, unseen (std)", U["std"]["panel"]["actprobe"]["fpr"]["values"], 10, 22,
             ref=dict(registered=reg_u["panel"]["actprobe"]["fpr"], control_mean=U["control"]["panel"]["actprobe"]["fpr"]["mean"]))
        dg = U["std"]["diff"]["all_gbt-actprobe"]
        c0 = dg["primary_ci_seed0"]
        part("b: all_gbt - ActProbe 3-12 %, unseen (std)", dg["primary"]["values"], -2, 4,
             extra=dict(task_ci_seed0=c0, task_ci_seed0_includes_zero=bool(c0[0] <= 0 <= c0[1]),
                        draws_ci_incl_zero=dg.get("primary_ci_draws_incl_zero"), n_ci=dg.get("primary_ci_n")),
             ref=dict(registered=reg_u["diff"]["all_gbt-actprobe"]["primary"], control_mean=U["control"]["diff"]["all_gbt-actprobe"]["primary"]["mean"]))
        ds = U["std"]["diff"]["stac_single-actprobe"]
        part("c: STAC-Single - ActProbe 3-12 %, unseen (std)", ds["primary"]["values"], -4, 2,
             extra=dict(task_ci_seed0=ds["primary_ci_seed0"]),
             ref=dict(registered=reg_u["diff"]["stac_single-actprobe"]["primary"], control_mean=U["control"]["diff"]["stac_single-actprobe"]["primary"]["mean"]))
        lv = np.array(U["std"]["level"]["all_gbt"]["values"])
        part("d: change of all_gbt level, unseen (std - registered 57.2)", (lv - reg_u["level"]["all_gbt"]).tolist(), -3, 3,
             extra=dict(change_vs_control_same_draw=agg((lv - np.array(U["control"]["level"]["all_gbt"]["values"])).tolist())),
             ref=dict(registered_level=reg_u["level"]["all_gbt"], std_level_mean=float(lv.mean())))
        de = np.array(S["std"]["diff"]["all_gbt-actprobe"]["primary"]["values"])
        part("e: change of all_gbt - ActProbe, seen (std - registered -0.5)", (de - reg_s["diff"]["all_gbt-actprobe"]["primary"]).tolist(), -2, 2,
             extra=dict(change_vs_control_same_draw=agg((de - np.array(S["control"]["diff"]["all_gbt-actprobe"]["primary"]["values"])).tolist()),
                        task_ci_seed0=S["std"]["diff"]["all_gbt-actprobe"]["primary_ci_seed0"]),
             ref=dict(registered=reg_s["diff"]["all_gbt-actprobe"]["primary"], std_mean=float(de.mean())))
    out["Q49_k10"] = Q
    out["date"] = subprocess.run(["date", "+%Y-%m-%d %H:%M:%S %Z"], capture_output=True, text=True).stdout.strip()
    OUTJ.write_text(json.dumps(out, indent=1))
    write_md(out)
    print("written", OUTJ, OUTM, "missing jobs:", len(missing))


def write_md(o):
    L = []
    A = L.append
    A("# Q49: per-task standardisation of detector scores from k successes (re-analysis of the saved test scores, token 928f258)")
    A("")
    A(f"[exp-Q49], written {o['date']}. Scripts: scripts/q49_lib.py, scripts/q49_repro.py, scripts/q49_run.py, "
      "scripts/q49_aggregate.py. Every number: results/method_own/q49_recalibration.json. Post hoc, few-shot protocol "
      "(see caveats); promotes nothing.")
    A("")
    A("## Choices fixed before any standardised number")
    A("")
    A("- C1 calibration cell = (fold, role, task), role in {val, test}; in seen folds a task's validation and test episodes are "
      "standardised separately, each from successes of its own role (the fold's model scores both).")
    A("- C2 draw: numpy default_rng(seed), cells in sorted order, k successes without replacement from the sorted success ids; the "
      "same draw for all detectors and for the control; draws for different k are independent (seeds 0-19 each).")
    A("- C3 a cell with fewer than k + 5 successes uses all but 5 (listed); a cell with 5 or fewer successes has no per-task "
      "calibration: it is standardised with the pooled calls of the calibration episodes of the other tasks of the same "
      "(fold, role, suite), nothing of it is removed (listed). This concerns one task only, "
      "nom_spatial/pick_up_the_black_bowl_on_the_ramekin_and_place_it_on_the_plate (1 success per seen cell, 2 per unseen "
      "validation cell, 5 in its unseen test cell).")
    A("- C4 mean and sd (ddof 0) over all per-call scores of the calibration episodes; sd floored at 1e-6 x the sd of all per-call "
      "scores of the detector over val + test of all ten folds.")
    A("- C5 frontier: view 'all', task draws, column structure and bootstrap draws from the full episode sets (identical draws to "
      "the evaluation); removed episodes just leave their columns. Gate rates and timer come from train episodes (unchanged).")
    A("- Reported: mean over the 20 draws, range = min to max over draws; task-level intervals were computed for EVERY draw (full "
      "bootstrap, 2,000 draws each); tables show the interval of draw seed 0 and the mean of the bounds over draws. "
      "Q49 'inside/outside' is applied mechanically to the mean over draws; the number of draws inside is given too.")
    A("")
    A("## Reproduction (no standardisation, no removal)")
    A("")
    A(f"Max |difference| to RESULT.json over frontier levels, differences (primary, 5 %, 10 %, task-interval bounds), fpr, far_sd, "
      f"paper, run25: {o['checks']['repro_max_absdiff_to_RESULT_json']:.1e} (results/method_own/q49_repro.json).")
    A("")
    A("| protocol | level all_gbt / ActProbe / STAC / SAFE-LSTM | all_gbt - ActProbe | STAC - ActProbe | all_gbt - STAC | all_gbt - SAFE-LSTM | fpr all_gbt / ActProbe / STAC / SAFE-LSTM |")
    A("|---|---|---|---|---|---|---|")
    for p in ("unseen", "seen"):
        r = o["registered"][p]
        A(f"| {p} | " + " / ".join(f1(r['level'][d], False) for d in DETS) + " | " +
          " | ".join(f"{f1(r['diff'][pr]['primary'])}{ci(r['diff'][pr]['primary_ci'])}" for pr in PAIRS) + " | " +
          " / ".join(f1(r['panel'][d]['fpr'], False) for d in DETS) + " |")
    A("")
    for p in ("unseen", "seen"):
        res = o["results"].get(p, {})
        reg = o["registered"][p]
        A(f"## {p} folds")
        A("")
        A("Frontier levels (3-12 % mean, points of failing-attempt time saved), mean over draws (min to max):")
        A("")
        A("| k | condition | removed eps (val+test) | " + " | ".join(NAME[d] for d in DETS + ["gate_timer"]) + " |")
        A("|---|---|---|" + "---|" * 5)
        A("| – | registered | 0 | " + " | ".join(f1(reg["level"][d], False) for d in DETS + ["gate_timer"]) + " |")
        for k in KS:
            R = res.get(str(k))
            if not R:
                continue
            for cond in ("control", "std"):
                A(f"| {k} | {'standardised' if cond == 'std' else 'control'} | {R['n_removed']['mean']:.0f} | " +
                  " | ".join(f"{R[cond]['level'][d]['mean']:.1f} ({R[cond]['level'][d]['min']:.1f}-{R[cond]['level'][d]['max']:.1f})"
                             for d in DETS + ["gate_timer"]) + " |")
        A("")
        A("Frontier differences, 3-12 % mean: mean over draws (min to max) [task interval of draw 0] {mean interval bounds over draws; draws whose interval includes 0}:")
        A("")
        A("| k | condition | " + " | ".join(PNAME[x] for x in PAIRS) + " |")
        A("|---|---|" + "---|" * 4)
        A("| – | registered | " + " | ".join(f"{f1(reg['diff'][x]['primary'])}{ci(reg['diff'][x]['primary_ci'])}" for x in PAIRS) + " |")
        for k in KS:
            R = res.get(str(k))
            if not R:
                continue
            for cond in ("control", "std"):
                cells = []
                for x in PAIRS:
                    d = R[cond]["diff"][x]
                    s = f"{f1(d['primary']['mean'])} ({f1(d['primary']['min'])} to {f1(d['primary']['max'])}){ci(d['primary_ci_seed0'])}"
                    if "primary_ci_mean_bounds" in d:
                        s += f" {{{d['primary_ci_mean_bounds'][0]:+.1f}, {d['primary_ci_mean_bounds'][1]:+.1f}; {d['primary_ci_draws_incl_zero']}/{d['primary_ci_n']}}}"
                    cells.append(s)
                A(f"| {k} | {'standardised' if cond == 'std' else 'control'} | " + " | ".join(cells) + " |")
        A("")
        A("At 5 % / at 10 % realised loss (mean over draws):")
        A("")
        A("| k | condition | " + " | ".join(PNAME[x] + " at 5 % / 10 %" for x in PAIRS) + " |")
        A("|---|---|" + "---|" * 4)
        A("| – | registered | " + " | ".join(f"{f1(reg['diff'][x]['at5'])} / {f1(reg['diff'][x]['at10'])}" for x in PAIRS) + " |")
        for k in KS:
            R = res.get(str(k))
            if not R:
                continue
            for cond in ("control", "std"):
                A(f"| {k} | {'standardised' if cond == 'std' else 'control'} | " +
                  " | ".join(f"{f1(R[cond]['diff'][x]['at5']['mean'])} / {f1(R[cond]['diff'][x]['at10']['mean'])}" for x in PAIRS) + " |")
        A("")
        A("Realised false-alarm rate on successes at the 15 % target (fpr, %) / per-task sd of the false-alarm rate (far_sd) / pooled paper metric q .25, four-suite means, mean over draws (fpr range):")
        A("")
        A("| k | condition | " + " | ".join(f"{NAME[d]} fpr / far_sd / paper" for d in DETS) + " |")
        A("|---|---|" + "---|" * 4)
        A("| – | registered | " + " | ".join(f"{reg['panel'][d]['fpr']:.1f} / {reg['panel'][d]['far_sd']:.1f} / {reg['panel'][d]['paper']:.1f}" for d in DETS) + " |")
        for k in KS:
            R = res.get(str(k))
            if not R:
                continue
            for cond in ("control", "std"):
                A(f"| {k} | {'standardised' if cond == 'std' else 'control'} | " +
                  " | ".join(f"{R[cond]['panel'][d]['fpr']['mean']:.1f} ({R[cond]['panel'][d]['fpr']['min']:.1f}-{R[cond]['panel'][d]['fpr']['max']:.1f}) / "
                             f"{R[cond]['panel'][d]['far_sd']['mean']:.1f} / {R[cond]['panel'][d]['paper']['mean']:.1f}" for d in DETS) + " |")
        A("")
        A("Check (same-task AUROC q .25 must be unchanged by a per-task affine map; standardised vs control on the same episodes, max |difference| over draws, detectors, suites):")
        A("")
        for k in KS:
            R = res.get(str(k))
            if R:
                c = R["check_run25_maxabs_std_vs_control"]
                A(f"- k = {k}: run25 (probes tie-snapped at 1e-6 as in the evaluation) {c['run25']:.2e}; run25_exact (no snapping) {c['run25_exact']:.2e}; "
                  f"cells with fewer than k + 5 successes: {R['short_cells']} (of which with no per-task calibration, rule C3: {len(R['fallback_cells'])}); "
                  f"same-task AUROC of all_gbt / ActProbe in the control: {R['control']['panel']['all_gbt']['run25']['mean']:.1f} / {R['control']['panel']['actprobe']['run25']['mean']:.1f}")
        A("")
    A("## Q49 at k = 10 (values, registered range, inside/outside mechanically on the mean over draws)")
    A("")
    A("| part | value (mean over 20 draws) | min to max | registered range | inside | draws inside | reference |")
    A("|---|---|---|---|---|---|---|")
    for name, d in o["Q49_k10"].items():
        extra = ""
        if "task_ci_seed0" in d:
            extra += f"; task interval draw 0 [{d['task_ci_seed0'][0]:+.1f}, {d['task_ci_seed0'][1]:+.1f}]"
        if "task_ci_seed0_includes_zero" in d:
            extra += f" (includes 0: {d['task_ci_seed0_includes_zero']}; draws with interval including 0: {d['draws_ci_incl_zero']}/{d['n_ci']})"
        if "change_vs_control_same_draw" in d:
            extra += f"; change vs control of the same draw {d['change_vs_control_same_draw']['mean']:+.1f}"
        ref = "; ".join(f"{k} {v:+.1f}" if isinstance(v, float) else f"{k} {v}" for k, v in d.get("reference", {}).items())
        A(f"| {name} | {d['value_mean_over_draws']:+.1f} | {d['min']:+.1f} to {d['max']:+.1f} | [{d['range'][0]}, {d['range'][1]}] | "
          f"{'inside' if d['inside'] else 'outside'} | {d['draws_inside']}/{d['n_draws']} | {ref}{extra} |")
    A("")
    A("Part (b) also requires a task-level interval including zero; the interval of draw 0 and the count over draws are given in the row.")
    A("")
    A("## Caveats")
    A("")
    A("- Few-shot protocol, not the registered zero-shot one: the calibration successes of a test task come from that task's TEST "
      "episodes (and, of a validation task, from its validation episodes); the k episodes are removed from evaluation, but the "
      "deployment it models needs k known successes of every new task before monitoring starts.")
    A("- Calibration uses outcome labels (it picks successes), so the standardised detectors are not label-free at test time.")
    A("- Seen folds have only 14-20 episodes per task and role (median 14 successes in val, 18 in test): with k = 10 about half of "
      "the seen cells, with k = 20 all of them, fall under 'all but 5', so the seen rows remove most successes of every task and "
      "the remaining evaluation is small (counts in the json, n_removed / n_eval).")
    A("- Removing successes changes the denominators of realised loss and the composition of the frontier; compare standardised "
      "rows with the control row of the same k, not only with the registered row.")
    A("- One task (black bowl on the ramekin, almost always failing) has no spare successes; it is standardised with the other "
      "tasks' calibration statistics (rule C3), i.e. it is NOT per-task calibrated.")
    A("- Per-suite frontiers do not always cover the 3-12 % range (curves held flat beyond the last point as in the evaluation); "
      "coverage per suite and condition for draw 0 is in the json.")
    A("- Post hoc analysis of test folds already evaluated once (Q49 registered after the evaluation, before any standardised number).")
    A("- 'removed eps (val+test)' is summed over the five folds of a protocol; a campaign-1 episode is a validation episode of "
      "several folds, so it can be counted more than once (test parts are disjoint: unseen test removals 195 / 390 / 780 of "
      "4,000 for k = 5 / 10 / 20; seen test removals 961 / 1,801 / 2,298 of 4,000, see n_removed_test in the json).")
    A("- Same-task check: with the evaluation's tie snapping at 1e-6 (probes), rescaling changes a few tie groups, so run25 "
      "moves by up to 0.05 points on unseen folds; without snapping (run25_exact) it is identical (0.0) everywhere.")
    A("- Run history: the first launch crashed in its first job (column count bug, fixed by a copy of candidates_cols taking n; "
      "reproduction re-checked exact); the second launch ran with multi-threaded BLAS and was stopped at the coordinator's "
      "request after 3 jobs; the final run used one thread per worker (3 workers, nice 15); the 3 multi-threaded jobs, kept in "
      "scratch/q49/jobs_multithread/, are identical to the final ones where compared (max difference 0).")
    if o["missing_jobs"]:
        A(f"- MISSING jobs at aggregation time: {len(o['missing_jobs'])} ({', '.join(o['missing_jobs'][:10])}...)")
    OUTM.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
