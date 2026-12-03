"""[exp-G0J] results/gpu0_rerun/jobs_effect.md from results/gpu0_rerun/jobs_effect.csv (scripts/g0j_compare.py):
per group: jobs to re-run, re-run complete, bit-identical, different; largest score and metric changes; every job that
differs. Also measured wall time / GPU-1 rate from the pool logs. Usage: python scripts/g0j_effect_md.py
"""
import csv
import glob
import json
import math
import re
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(RUN / "results/gpu0_rerun/jobs_effect.csv")))
G = defaultdict(list)
for r in rows:
    G[r["group"]].append(r)


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def pool_stats(g):
    ps = [p for p in [RUN / "logs/gpu0_rerun" / g / "pool.log", RUN / "logs/gpu0_rerun" / g / "pool_rev.log"] if p.exists()]
    if not ps:
        return None
    L = [l for p in ps for l in p.read_text().splitlines()]
    ts = [datetime.strptime(l[:19], "%Y-%m-%d %H:%M:%S") for l in L if re.match(r"\d{4}-", l)]
    # a v1 pool logged DONE also for a 5-10 s no-op on a job the other pool had trained: count trainings only
    done = [l for l in L if " DONE " in l and not re.search(r"\bskip existing\b|locked by another", l)
            and int((re.search(r" (\d+)s peak", l) or re.search(r"(0)", "0")).group(1)) >= 20]
    fail = [l for l in L if " FAIL " in l]
    secs = [int(m.group(1)) for l in done for m in [re.search(r" (\d+)s peak", l)] if m]
    peaks = [int(m.group(1)) for l in done for m in [re.search(r"peak=(\d+)MiB", l)] if m]
    return dict(first=min(ts), last=max(ts), n_done=len(done), n_fail=len(fail), proc_h=sum(secs) / 3600,
                peak=max(peaks) if peaks else 0, finished=sum("ALL_DONE" in l for l in L) >= len(ps))


out = ["# GPU-1 re-runs of the trainings that ran on GPU 0: effect, job by job", "",
       f"[exp-G0J], built {time.strftime('%F %H:%M')} by scripts/g0j_effect_md.py from results/gpu0_rerun/jobs_effect.csv "
       "(scripts/g0j_compare.py). Bit-identical = every array of every saved score file (np.array_equal). The "
       "re-runs use the same script, seed, configuration and inputs, on physical GPU 1 "
       "(CUDA_VISIBLE_DEVICES=1, 4 slots). Outputs: results/gpu0_rerun/jobs/<group>/; provenance "
       "gpu0_rerun_meta.json in every re-run directory.", "",
       "| Group | jobs to re-run | re-run complete | bit-identical | different | max abs score diff | largest metric change | weights max abs diff |",
       "|---|---|---|---|---|---|---|---|"]
diff_lines = []
for g in ["J2", "J1", "J5", "J4", "J3", "J6"]:
    R = G.get(g, [])
    if not R:
        out.append(f"| {g} | — | not started | | | | | |")
        continue
    C = [r for r in R if r["rerun_complete"] == "True"]
    ident = [r for r in C if r["scores_bit_identical"] == "True"]
    dif = [r for r in C if r["scores_bit_identical"] != "True"]
    msd = max([f(r["max_abs_score_diff"]) for r in C] or [float("nan")])
    md = max([abs(f(r["metric_diff"])) for r in C if not math.isnan(f(r["metric_diff"]))] or [0.0])
    wd = max([f(r["weights_max_abs_diff"]) for r in C if r["weights_max_abs_diff"] != ""] or [float("nan")])
    out.append(f"| {g} | {len(R)} | {len(C)} | {len(ident)} | {len(dif)} | {msd:.3g} | {md:.3g} | {wd:.3g} |")
    for r in dif:
        diff_lines.append(f"| {g} | {r['job']} | {r['max_abs_score_diff']} | {r['metric_name']} | {r['metric_before']} | "
                          f"{r['metric_after']} | {r['epoch_before']} -> {r['epoch_after']} | {r['note']} |")
out += ["", "Metric per group: J2 `auc_official_testfold_q25` (test fold, released code's q = 0.25 AUROC), J1 "
        "`auc_taskmax_q25`, J5 `best_val_auc` (SAFE's own selection metric), J4 `best_val_auc` (+ the embedding: "
        "validation cosine), J3 per-run test AUROC of run_1..3, J6 `test_official_q25_sigmoid_f`. Pooled paper and "
        "same-task AUROC per setting: `results/gpu0_rerun/audit_CV_headline_valid.md` (J2).", ""]
out += ["## Jobs whose re-run differs from the original", ""]
if diff_lines:
    out += ["| group | job | max abs score diff | metric | before | after | epoch | note |", "|---|---|---|---|---|---|---|---|"]
    out += diff_lines
else:
    out += ["None among the completed re-runs."]
out += ["", "## Wall time and GPU-1 rate (pool logs)", "",
        "Both pools of a group (pool.log + pool_rev.log); 'trainings' excludes no-op launches (< 20 s) on jobs the "
        "other pool had done.", "",
        "| Group | first event | last event | trainings | failed | summed job time (process-h) | jobs/h | peak MiB per job | finished |",
        "|---|---|---|---|---|---|---|---|---|"]
for g in ["J2", "J1", "J5", "J4", "J4train", "J3", "J6"]:
    s = pool_stats(g)
    if s:
        h = max((s["last"] - s["first"]).total_seconds() / 3600, 1e-9)
        out.append(f"| {g} | {s['first']:%m-%d %H:%M} | {s['last']:%m-%d %H:%M} | {s['n_done']} | {s['n_fail']} | "
                   f"{s['proc_h']:.1f} | {s['n_done'] / h:.1f} | {s['peak']} | {s['finished']} |")
n_all = 1148   # jobs to re-run in J1-J6 (results/gpu0_rerun/inventory_jobs.md)
n_done = sum(r["rerun_complete"] == "True" for r in rows)
first = (f"**PARTIAL: {n_done} of {n_all} jobs re-run so far; groups not complete are marked in the table (column "
         f"'re-run complete' < 'jobs to re-run'); counts cover completed re-runs only.**" if n_done < n_all else
         "**Complete: all jobs re-run.**")
(RUN / "results/gpu0_rerun/jobs_effect.md").write_text(first + "\n\n" + "\n".join(out) + "\n")
print("written results/gpu0_rerun/jobs_effect.md")
