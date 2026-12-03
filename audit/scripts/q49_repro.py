"""[exp-Q49] Step 1: reproduce the registered numbers of RESULT.json (token 928f258) from the saved scores, no
standardisation: frontier levels / differences (view all, task draws, four-suite mean) and the panel quantities
(fpr, far_sd at alpha .15, pooled paper metric, same-task AUROC q .25).

  export CUDA_VISIBLE_DEVICES=""; nice -n 15 env/bin/python -B scripts/q49_repro.py
Out: results/method_own/q49_repro.json
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"          # before numpy is imported (one thread per worker)
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import json  # noqa: E402
import multiprocessing as mp  # noqa: E402
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import q49_lib as L  # noqa: E402

RUN = L.RUN
G = {}


def job(a):
    prot, s, si = a
    t0 = time.time()
    out = L.frontier_suite(prot, s, si, G["rows"], G["folds"], G["folds"], G["eps"], boot=True)
    return prot, s, out, time.time() - t0


def main():
    eps, folds, rows = L.load_meta(), L.load_folds(), L.load_rows()
    G.update(eps=eps, folds=folds, rows=rows)
    R = json.loads((RUN / "results/method_own/eval/RESULT.json").read_text())
    jobs = [(p, s, si) for p in ("seen", "unseen") for si, s in enumerate(L.SUITES)]
    per = {"seen": {}, "unseen": {}}
    with mp.get_context("fork").Pool(3) as pool:
        for prot, s, out, dt in pool.imap_unordered(job, jobs):
            per[prot][s] = out
            print(f"{prot} {s} {dt:.0f} s", flush=True)
    rep = {}
    maxdiff = 0.0
    for prot in ("seen", "unseen"):
        sm = L.frontier_summary(per[prot])
        ref = R["frontier"][prot]["all"]
        chk = []
        for r in list(L.ROWS) + ["gate_timer"]:
            d = abs(sm["level"][r] - ref[r]["mean4"]["level"])
            chk.append(("level", r, sm["level"][r], ref[r]["mean4"]["level"], d))
        for key, x in sm["diff"].items():
            a, b = key.split("-")
            rv = ref[a]["mean4"][f"vs_{b}"]
            for k in ("primary", "at5", "at10"):
                chk.append((k, key, x[k], rv[k], abs(x[k] - rv[k])))
                for j in (0, 1):
                    chk.append((k + f"_task_ci{j}", key, x[k + "_ci"][j], rv[k + "_task_ci"][j],
                                abs(x[k + "_ci"][j] - rv[k + "_task_ci"][j])))
        pm = L.panel_metrics(rows, folds, eps, prot)
        for r in L.ROWS:
            refp = R["panel"][r][prot]["all"]["mean4"]
            for k in ("fpr", "far_sd", "paper", "run25", "run25_exact"):
                if k in refp:
                    chk.append((k, r, pm[r]["mean4"][k], refp[k], abs(pm[r]["mean4"][k] - refp[k])))
        md = max(c[4] for c in chk)
        maxdiff = max(maxdiff, md)
        rep[prot] = dict(frontier=sm, panel=pm, checks=[dict(what=c[0], row=c[1], ours=c[2], result_json=c[3], absdiff=c[4])
                                                         for c in chk], max_absdiff=md)
        print(prot, "max |diff| to RESULT.json:", md)
        for c in chk:
            if c[0] in ("level", "primary", "fpr"):
                print(f"  {c[0]:8s} {c[1]:24s} {c[2]:8.3f} {c[3]:8.3f}")
    rep["max_absdiff"] = maxdiff
    (RUN / "results/method_own/q49_repro.json").write_text(json.dumps(rep, indent=1, default=float))
    print("max |diff| overall", maxdiff)


if __name__ == "__main__":
    main()
