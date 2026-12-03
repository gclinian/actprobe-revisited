"""[exp-Audit9a] fork E: (i) scratch/boot/runs.pkl 'coupled' panel vs RESULT.json panel (view all), every number;
(ii) the 20 fresh runs of runs.pkl aggregated by me (mean of ends, sd) vs boot_independent.json for the erratum rows;
(iii) zero inclusion of every interval printed in the difference table of rounds/07 §5.11 (non-frontier rows) under
the file's 2,000-draw column, the file's 20-run mean, and my own 30-run mean (scratch/audit9a/E_boot.json).
  env/bin/python -B scripts/audit9a_E_pkl.py
"""
import os
for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import json  # noqa: E402
import math  # noqa: E402
import pickle  # noqa: E402
from pathlib import Path  # noqa: E402
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
R = json.loads((RUN / "results/method_own/eval/RESULT.json").read_text())["panel"]
with open(RUN / "scratch/boot/runs.pkl", "rb") as fh:
    P = pickle.load(fh)
print("schemes in runs.pkl:", sorted(P)[:3], "...", len(P))


def flat(x, pre=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from flat(v, f"{pre}/{k}")
    elif isinstance(x, (list, tuple)):
        for j, v in enumerate(x):
            yield from flat(v, f"{pre}[{j}]")
    elif isinstance(x, (int, float, np.floating, np.integer)) and not isinstance(x, bool):
        yield pre, float(x)


co = P["coupled"]["panel"]
fr = dict(flat({row: {prot: R[row][prot]["all"] for prot in R[row] if "all" in R[row][prot]} for row in R}))
fp = dict(flat(co))
common = set(fr) & set(fp)
d = [abs(fr[k] - fp[k]) for k in common if not (math.isnan(fr[k]) and math.isnan(fp[k]))]
nan_mis = sum(1 for k in common if math.isnan(fr[k]) != math.isnan(fp[k]))
print(f"(i) RESULT.json view-all numbers {len(fr)}, runs.pkl coupled {len(fp)}, common {len(common)}, "
      f"only in RESULT {len(set(fr) - set(fp))}, only in pkl {len(set(fp) - set(fr))}, max |diff| {max(d)}, nan mismatches {nan_mis}")

# (ii) fresh runs aggregated by me
BJ = json.loads((RUN / "results/method_own/boot_independent.json").read_text())
BQ = {(q["protocol"], q["row"], q["key"]): q for q in BJ["quantities"]}
fresh = sorted(s for s in P if s.startswith("fresh"))
mx = 0.0
for (prot, row, key), q in BQ.items():
    for lvl in ("scene", "task"):
        E = np.array([P[s]["panel"][row][prot]["mean4"][f"{key}_{lvl}_ci"] for s in fresh])
        mx = max(mx, float(np.max(np.abs(E.mean(0) - np.array(q[lvl]["independent_20x2000_mean"])))),
                 float(np.max(np.abs(E.std(0, ddof=1) - np.array(q[lvl]["mc_sd"])))))
pm = max(float(np.max(np.abs(np.array(P["perm"]["panel"][row][prot]["mean4"][f"{key}_{lvl}_ci"]) - np.array(q[lvl]["independent"]))))
         for (prot, row, key), q in BQ.items() for lvl in ("scene", "task"))
print(f"(ii) {len(fresh)} fresh runs: my mean / sd (ddof 1) of ends vs json 20x2000 mean / mc_sd over {len(BQ)} quantities: "
      f"max |diff| {mx:.2e}; perm column vs json 'independent' max |diff| {pm:.2e}")
zc = sum(1 for q in BQ.values() for lvl in ("scene", "task") if q[lvl]["zero_changes"])
zc20 = sum(1 for q in BQ.values() for lvl in ("scene", "task") if q[lvl]["zero_changes_20x2000_mean"])
print(f"    zero-inclusion changes over {2 * len(BQ)} four-suite intervals: 2,000 column {zc}, 20-run mean {zc20}")

# (iii) §5.11 difference table, non-frontier rows
own = json.loads((RUN / "scratch/audit9a/E_boot.json").read_text())
runs = [s for s in own["schemes"] if s.startswith("own")]
T = [("all_gbt", "d_actprobe_run25", "all_gbt|run25|actprobe|run25"),
     ("all_gbt", "d_actprobe_seedmean_run25", "all_gbt|run25|actprobe_seedmean|run25"),
     ("all_gbt", "d_safe_lstm_run25", "all_gbt|run25|safe_lstm|run25"),
     ("all_gbt", "d_stac_single_run25", "all_gbt|run25|stac_single|run25"),
     ("all_stack", "d_stac_single_run25", "all_stack|run25|stac_single|run25"),
     ("actprobe", "d_stac_single_run25", "actprobe|run25|stac_single|run25"),
     ("safe_lstm", "d_stac_single_run25", "safe_lstm|run25|stac_single|run25"),
     ("all_gbt", "d_actprobe_paper_prior_vs_paper", "all_gbt|paper_prior|actprobe|paper"),
     ("all_gbt", "d_actprobe_paper_prior", "all_gbt|paper_prior|actprobe|paper_prior"),
     ("all_gbt", "d_actprobe_paper", "all_gbt|paper|actprobe|paper")]
inc = lambda c: c[0] <= 0 <= c[1]  # noqa: E731
n = ch = ch20 = chown = 0
for prot in ("seen", "unseen"):
    for row, key, ok in T:
        q = BQ[(prot, row, key)]
        for lvl in ("scene", "task"):
            n += 1
            reg = inc(q[lvl]["registered"])
            a, b, c = inc(q[lvl]["independent"]), inc(q[lvl]["independent_20x2000_mean"]), \
                inc(np.mean([own["schemes"][s][f"{prot}|{ok}"][lvl] for s in runs], 0))
            ch += a != reg
            ch20 += b != reg
            chown += c != reg
            if a != reg or b != reg or c != reg:
                print("   change:", prot, row, key, lvl, q[lvl]["registered"], q[lvl]["independent"], a, b, c)
print(f"(iii) §5.11 difference table, non-frontier intervals: {n}; zero inclusion changes: 2,000 column {ch}, "
      f"file 20-run mean {ch20}, my 30-run mean {chown}")
