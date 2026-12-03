"""[exp-Q49] Q56: first-call-referenced scores s'_t = s_t - s_{t0} (t0 = the episode's first scored call) for ActProbe
(ens), all_gbt, STAC-Single, SAFE-LSTM (ens); validation and test episodes of all ten folds alike; nothing removed, no
label used. Then the unchanged DR-M5 frontier (scripts/q49_lib.py = the evaluation's functions, view all, task draws
of the registered frontier, per-suite seeds), false alarms at alpha .15, same-task AUROC q .25 and pooled paper metric.
Registered rows are computed in the same cells (reproduction against RESULT.json).

  export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
  nice -n 15 env/bin/python -B scripts/q56_run.py
Out: results/method_own/q56_firstcall_reference.json (+ .md via scripts/q56_report.py)

Choices fixed before any first-call-referenced number:
  D1 t0 = call index 0 for every detector: all four have a finite score at call 0 in all 16,408 val/test episodes
     (checked; no NaN anywhere, every score array has n_calls entries). STAC-Single's score at call 0 is exactly 0
     in all of them, so referencing is the identity for STAC-Single (asserted below).
  D2 referencing is applied to the scores of every fold's val and test episodes (each fold's own model scores);
     the campaign-2 replicates are not used by the frontier / panel and are not touched.
  D3 referenced and registered rows share the cells, so differences across them are paired in every bootstrap draw
     (the registered frontier's task draws, per-suite seeds MO.BOOT_SEED + 7 + suite index + 50 for unseen).
  D4 same-task AUROC of the probes with the evaluation's 1e-6 tie snapping over the fold's test set (and unsnapped);
     pooled paper metric on raw (referenced) windows, q .25.
  D5 Q56 parts are judged mechanically on the point estimate (draw 0); (d) range = change <= -3; (e) |change| < 2
     for all_gbt and change == 0 exactly for STAC-Single.
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import json  # noqa: E402
import multiprocessing as mp  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import q49_lib as L  # noqa: E402

FR = L.FR
RUN = L.RUN
DETS = ["all_gbt", "actprobe", "stac_single", "safe_lstm"]
PAIRS = [("all_gbt", "actprobe"), ("all_gbt", "actprobe_ref"), ("all_gbt_ref", "actprobe_ref"),
         ("stac_single", "actprobe"), ("stac_single_ref", "actprobe_ref"), ("all_gbt", "stac_single"),
         ("all_gbt", "safe_lstm"), ("actprobe_ref", "actprobe"), ("all_gbt_ref", "all_gbt"),
         ("stac_single_ref", "stac_single"), ("safe_lstm_ref", "safe_lstm")]
G = {}


def reference(S, folds):
    out = {}
    for f, fx in folds.items():
        out[f] = {i: S[f][i] - S[f][i][0] for role in ("val", "test") for i in fx[role]}
    return out


def job(a):
    prot, s, si = a
    t0 = time.time()
    out = L.frontier_suite(prot, s, si, G["rows"], G["folds"], G["folds"], G["eps"], boot=True)
    return prot, s, {r: (v[0], v[1]) for r, v in out.items()}, time.time() - t0


def summ(Ca, Cb):
    sm = FR.summary(Ca, Cb)
    return {k: sm[k] for k in ("primary", "primary_ci", "at5", "at5_ci", "at10", "at10_ci")}


def main():
    eps, folds, rows0 = L.load_meta(), L.load_folds(), L.load_rows()
    rows = {}
    for r in DETS:
        rows[r] = rows0[r]
        rows[r + "_ref"] = reference(rows0[r], folds)
    st_max = max(float(np.max(np.abs(rows["stac_single_ref"][f][i] - rows["stac_single"][f][i])))
                 for f, fx in folds.items() for role in ("val", "test") for i in fx[role])
    assert st_max == 0.0, st_max
    G.update(eps=eps, folds=folds, rows=rows)
    jobs = [(p, s, si) for p in ("seen", "unseen") for si, s in enumerate(L.SUITES)]
    per = {"seen": {}, "unseen": {}}
    with mp.get_context("fork").Pool(3) as pool:
        for prot, s, out, dt in pool.imap_unordered(job, jobs):
            per[prot][s] = out
            print(f"[{time.strftime('%H:%M:%S')}] {prot} {s} {dt:.0f} s", flush=True)
    R = json.loads((RUN / "results/method_own/eval/RESULT.json").read_text())
    res = dict(date=subprocess.run(["date", "+%Y-%m-%d %H:%M:%S %Z"], capture_output=True, text=True).stdout.strip(),
               stac_first_call_max_abs=st_max, protocols={})
    maxdiff = 0.0
    for prot in ("seen", "unseen"):
        P = per[prot]
        allrows = list(rows) + ["gate_timer"]
        M = {r: np.mean([P[s][r][0] for s in L.SUITES], 0) for r in allrows}
        d = dict(level={r: float(M[r][0].mean()) for r in allrows},
                 level_suite={r: {s: float(P[s][r][0][0].mean()) for s in L.SUITES} for r in allrows},
                 coverage={r: {s: P[s][r][1] for s in L.SUITES} for r in allrows},
                 diff={f"{a}-{b}": summ(M[a], M[b]) for a, b in PAIRS},
                 diff_suite={f"{a}-{b}": {s: summ(P[s][a][0], P[s][b][0]) for s in L.SUITES} for a, b in PAIRS})
        d["panel"] = L.panel_metrics(rows, folds, eps, prot)
        # reproduction of the registered rows against RESULT.json
        ref = R["frontier"][prot]["all"]
        chk = []
        for r in DETS + ["gate_timer"]:
            chk.append(abs(d["level"][r] - ref[r]["mean4"]["level"]))
            if r != "gate_timer":
                for s in L.SUITES:
                    chk.append(abs(d["level_suite"][r][s] - ref[r][s]["level"]))
        for a, b in [("all_gbt", "actprobe"), ("stac_single", "actprobe"), ("all_gbt", "stac_single"), ("all_gbt", "safe_lstm")]:
            x, rv = d["diff"][f"{a}-{b}"], ref[a]["mean4"][f"vs_{b}"]
            for k in ("primary", "at5", "at10"):
                chk.append(abs(x[k] - rv[k]))
                chk += [abs(x[k + "_ci"][j] - rv[k + "_task_ci"][j]) for j in (0, 1)]
            for s in L.SUITES:
                xs, rs = d["diff_suite"][f"{a}-{b}"][s], ref[a][s][f"vs_{b}"]
                chk.append(abs(xs["primary"] - rs["primary"]))
                chk += [abs(xs["primary_ci"][j] - rs["primary_task_ci"][j]) for j in (0, 1)]
        for r in DETS:
            pr = R["panel"][r][prot]["all"]
            for k in ("fpr", "far_sd", "paper", "run25", "run25_exact"):
                if k in pr["mean4"]:
                    chk.append(abs(d["panel"][r]["mean4"][k] - pr["mean4"][k]))
                for s in L.SUITES:
                    if k in pr[s]:
                        chk.append(abs(d["panel"][r][s][k] - pr[s][k]))
        d["repro_max_absdiff"] = float(max(chk))
        d["repro_n_checks"] = len(chk)
        maxdiff = max(maxdiff, d["repro_max_absdiff"])
        res["protocols"][prot] = d
        print(prot, "reproduction max |diff|", d["repro_max_absdiff"], "over", len(chk), "checks", flush=True)
    res["repro_max_absdiff"] = maxdiff
    U, S = res["protocols"]["unseen"], res["protocols"]["seen"]

    def part(name, v, lo, hi, ref):
        return dict(part=name, value=v, range=[lo, hi], inside=bool(lo <= v <= hi), reference=ref)

    res["Q56"] = [
        part("a: ActProbe (referenced) false-alarm rate, unseen, 15 % target", U["panel"]["actprobe_ref"]["mean4"]["fpr"], 12, 25,
             dict(registered=U["panel"]["actprobe"]["mean4"]["fpr"])),
        part("b: change of ActProbe's unseen frontier level (referenced - registered)",
             U["level"]["actprobe_ref"] - U["level"]["actprobe"], 1, 6,
             dict(registered=U["level"]["actprobe"], referenced=U["level"]["actprobe_ref"],
                  task_ci=U["diff"]["actprobe_ref-actprobe"]["primary_ci"])),
        part("c: all_gbt (registered) - ActProbe (referenced), unseen, 3-12 %", U["diff"]["all_gbt-actprobe_ref"]["primary"], 1, 6,
             dict(task_ci=U["diff"]["all_gbt-actprobe_ref"]["primary_ci"], registered=U["diff"]["all_gbt-actprobe"]["primary"])),
        part("d: change of ActProbe's seen frontier level (referenced - registered)",
             S["level"]["actprobe_ref"] - S["level"]["actprobe"], -float("inf"), -3,
             dict(registered=S["level"]["actprobe"], referenced=S["level"]["actprobe_ref"],
                  task_ci=S["diff"]["actprobe_ref-actprobe"]["primary_ci"])),
        part("e1: change of all_gbt's unseen frontier level (referenced - registered)",
             U["level"]["all_gbt_ref"] - U["level"]["all_gbt"], -2, 2,
             dict(registered=U["level"]["all_gbt"], referenced=U["level"]["all_gbt_ref"])),
        part("e2: change of STAC-Single's unseen frontier level (must be exactly 0)",
             U["level"]["stac_single_ref"] - U["level"]["stac_single"], 0, 0,
             dict(registered=U["level"]["stac_single"], referenced=U["level"]["stac_single_ref"])),
    ]
    # e1 is a strict '< 2' in the text: record it explicitly
    e1 = res["Q56"][4]
    e1["inside"] = bool(abs(e1["value"]) < 2)
    out = RUN / "results/method_own/q56_firstcall_reference.json"
    out.write_text(json.dumps(res, indent=1, default=float))
    print("written", out, "max repro diff", maxdiff)
    for q in res["Q56"]:
        print(q["part"], round(q["value"], 3), q["range"], q["inside"])


if __name__ == "__main__":
    main()
