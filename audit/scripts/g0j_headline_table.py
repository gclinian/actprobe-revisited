"""[exp-G0J] audit_CV headline (paper metric = pooled / all / q=0.25; same-task metric = within / atrisk / q=0.25;
probes: seed mean over seeds 0-2 and seed ensemble) from the valid tree, next to the original values.
Reads results/audit_CV/metrics_summary.csv (original) and results/gpu0_rerun/valid/J2/metrics_summary.csv (valid).
Writes results/gpu0_rerun/audit_CV_headline_valid.md (+ _all_rows.csv: every metrics_summary row, both versions).
"""
import csv
import json
import math
import time
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
O = RUN / "results/audit_CV/metrics_summary.csv"
N = RUN / "results/gpu0_rerun/audit_CV_metrics_valid/metrics_summary.csv"
OUT = RUN / "results/gpu0_rerun/audit_CV_headline_valid.md"
BEN = ["pi0_libero", "openvla_libero", "groot_robocasa", "pi05_robocasa", "pi05_robocasa_multistage"]
SHORT = dict(pi0_libero="pi0", openvla_libero="OpenVLA", groot_robocasa="GR00T", pi05_robocasa="pi0.5-S",
             pi05_robocasa_multistage="pi0.5-L")
PROBES = ["full", "feat_lang", "feat_only", "lang_only"]
KEY = ("benchmark", "protocol", "detector", "window", "subset", "pooling")


def load(p):
    return {tuple(r[k] for k in KEY): r for r in csv.DictReader(open(p))}


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


STATUS = json.loads((RUN / "results/gpu0_rerun/audit_CV_metrics_valid/STATUS_at_build.json").read_text())["benchmarks"]
COMPLETE = {b for b, v in STATUS.items() if v["complete"]}
o, n = load(O), load(N)
assert set(o) == set(n), "row sets differ"
num_cols = ["value", "seed0", "seed1", "seed2", "mean", "sd", "ens", "n_fail", "n_succ", "n_pairs", "n_within_pairs"]
mx, nrow_diff, ident = 0.0, 0, True
with open(OUT.with_name("audit_CV_headline_valid_all_rows.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(list(KEY) + [f"{c}_orig" for c in num_cols] + [f"{c}_valid" for c in num_cols] + ["max_abs_diff"])
    for k in sorted(o):
        if k[0] not in COMPLETE:      # partial data: no comparison, no valid value written
            continue
        a, b = o[k], n[k]
        d = 0.0
        for c in num_cols:
            x, y = f(a.get(c)), f(b.get(c))
            if (math.isnan(x) != math.isnan(y)) or (not math.isnan(x) and x != y):
                ident = False
                d = max(d, abs(x - y) if not (math.isnan(x) or math.isnan(y)) else float("inf"))
        nrow_diff += d > 0
        mx = max(mx, d)
        w.writerow(list(k) + [a.get(c) for c in num_cols] + [b.get(c) for c in num_cols] + [d])

partial = [b for b in BEN if b not in COMPLETE]
L = ([f"**PARTIAL: complete settings: {', '.join(SHORT[b] for b in BEN if b in COMPLETE) or 'none'}; "
      f"{', '.join(SHORT[b] for b in partial)} not yet re-run (shown as 'not yet re-run'; no value from partial data).**", ""]
     if partial else ["**Complete: all five settings re-run.**", ""]) + [
     f"# Cross-validated audit (C): headline from the GPU-1 valid tree vs the original", "",
     f"Built {time.strftime('%F %H:%M')} by scripts/g0j_headline.sh (cv_metrics.py unchanged, root "
     "AP_CV_ROOT=results/gpu0_rerun/valid/J2 = the 288 GPU-1 originals + the GPU-1 re-runs of the 336 GPU-0 runs; per "
     "setting status in results/gpu0_rerun/audit_CV_metrics_valid/STATUS_at_build.json). "
     "AUROC x100; probes: seed mean over seeds 0-2 (seed ensemble in parentheses); deterministic baselines: one value.",
     "",
     f"**All {sum(k[0] in COMPLETE for k in o)} rows of metrics_summary.csv of the complete settings (every window / subset / pooling / detector): "
     + ("none compared yet.**" if not COMPLETE else
        "identical in every numeric column (bit-for-bit as parsed floats).**" if ident else
        f"{nrow_diff} rows differ; largest absolute difference {mx:.3g} (AUROC fraction).**"), ""]
for title, key in [("Paper metric (pooled / all / q = 0.25)", ("q025", "all", "pooled")),
                   ("Same-task metric (within / at-risk / q = 0.25)", ("q025", "atrisk", "within"))]:
    cells = [(b, p) for b in BEN for p in ["seen", "unseen"]]
    L += [f"## {title}", "", "Each cell: original / valid (difference x100).", "",
          "| detector | " + " | ".join(f"{SHORT[b]} {p}" for b, p in cells) + " |", "|---|" + "---|" * len(cells)]
    dets = sorted({k[2] for k in o if k[3:] == key}, key=lambda d: (d not in PROBES, PROBES.index(d) if d in PROBES else 0, d))
    for d in dets:
        row = []
        for b, p in cells:
            r0, r1 = o.get((b, p, d) + key), n.get((b, p, d) + key)
            if b not in COMPLETE:
                row.append("not yet re-run")
                continue
            if r0 is None:
                row.append("n/a")
                continue
            if d in PROBES:
                m0, m1, e0, e1 = f(r0["mean"]), f(r1["mean"]), f(r0["ens"]), f(r1["ens"])
                row.append(f"{100*m0:.1f} ({100*e0:.1f}) / {100*m1:.1f} ({100*e1:.1f}) ({100*(m1-m0):+.2f}; ens {100*(e1-e0):+.2f})")
            else:
                v0, v1 = f(r0["mean"] or r0["value"]), f(r1["mean"] or r1["value"])
                row.append(f"{100*v0:.1f} / {100*v1:.1f} ({100*(v1-v0):+.2f})")
        L.append(f"| {d} | " + " | ".join(row) + " |")
    L.append("")
L += ["Every row of metrics_summary.csv, both versions: `results/gpu0_rerun/audit_CV_headline_valid_all_rows.csv`."]
OUT.write_text("\n".join(L) + "\n")
print("identical" if ident else f"{nrow_diff} rows differ, max {mx}", "->", OUT)
