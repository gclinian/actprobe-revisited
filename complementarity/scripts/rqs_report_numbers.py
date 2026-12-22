#!/usr/bin/env python3
"""Number macros (ids QS-) for the sharpened wording of RQ1, RQ3 and RQ4 -> docs/report/qs_numbers.tex.

    python3 -B complementarity/scripts/rqs_report_numbers.py           # write the file
    python3 -B complementarity/scripts/rqs_report_numbers.py --check   # recompute and compare with the file

Every value is read from a stored result table and rounded once (half to even). No model is run here.
Standard library only; run from anywhere.
"""
import csv
import gzip
import re
import sys
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "docs/report/qs_numbers.tex"
MOT = "docs/experiments/16_motion_matched/motion_matched_ci.csv"
PAIR = "complementarity/results/06_pairing/vision_by_pairing.csv"
DIFF = "complementarity/results/06_pairing/paired_contrasts.csv"
LIFT = "complementarity/results/04_controls/probe_differences.csv"
LEV = "audit/results/method/eval/means.csv"
OWN = "audit/results/method_own/eval/eval.md"
BYPAIR = "audit/results/final_1223_v3/progress/progress_by_pair.csv.gz"


def fmt(x, dec, signed):
    s = f"{abs(Decimal(x).quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_EVEN)):.{dec}f}"
    if not signed:
        return s
    return f"${'-' if x < 0 else '+'}{s}$" if float(s) else f"${s}$"


def row(path, **key):
    with open(REPO / path, newline="", encoding="utf-8") as fh:
        got = [r for r in csv.DictReader(fh) if all(r[k] == v for k, v in key.items())]
    assert len(got) == 1, (path, key, len(got))
    return got[0]


def build():
    out, vals = [], {}

    def put(mid, text, v, lo=None, hi=None, dec=1, signed=False, np=None, ns=None, src=""):
        vals[mid] = (v, lo, hi)
        out.append(f"\\VthreeDef{{{mid}}}{{v}}{{{fmt(v, dec, signed)}}} % {text}; {src}; unrounded {v!r} [{lo!r}, {hi!r}]")
        if lo is not None:
            out.append(f"\\VthreeDef{{{mid}}}{{lo}}{{{fmt(lo, dec, signed)}}}")
            out.append(f"\\VthreeDef{{{mid}}}{{hi}}{{{fmt(hi, dec, signed)}}}")
        for f, n in (("np", np), ("ns", ns)):
            if n is not None:
                out.append(f"\\VthreeDef{{{mid}}}{{{f}}}{{{int(n):,}}}".replace(",", "{,}"))

    def mot(mid, text, quantity, pairs="", **kw):
        r = row(MOT, cutoff_calls="25", quantity=quantity, pairs=pairs)
        put(mid, text + " (Mid; post hoc, descriptive)", *(float(r[k]) for k in ("value", "lo95", "hi95")), src=MOT, **kw)

    with gzip.open(REPO / BYPAIR, "rt", encoding="utf-8", newline="") as fh:
        both = [r["scene"] for r in csv.DictReader(fh) if r["c"] == "25" and r["in_NEAR"] == "1" and r["in_NEARL5"] == "1"]
    for d, name in (("ACTPROBE", "ActProbe"), ("STAC", "STAC-Single"), ("SAFE", "SAFE-LSTM")):
        mot(f"QS-MOT-{d}-LOST", f"{name}: share (percent) of the AUROC above 50 that is lost from ALL to NEAR",
            f"{d}: share of (AUROC-50) lost, ALL to NEAR (%)", dec=0)
        mot(f"QS-MOT-{d}-FARmNEAR", f"{name}: AUROC on FAR minus NEAR pairs", f"{d}: FAR - NEAR", signed=True)
    for k in ("ALL", "NEAR"):
        mot(f"QS-MOT-L5mACTPROBE-{k}", f"recent-motion rule minus ActProbe on {k} pairs", "MOTIONL5 - ACTPROBE", k, signed=True)
    mot("QS-MOT-ACTPROBE-BOTH", "ActProbe on pairs with similar total path and similar recent motion", "ACTPROBE", "BOTH",
        np=len(both), ns=len(set(both)))

    def pct(r, a, b, c):
        return tuple(100 * float(r[k]) for k in (a, b, c))

    for m in ("M3", "M4", "M7"):
        r = row(PAIR, pairing="within-scene", cutoff="25", probe="lr", quantity=f"AUROC({m})")
        put(f"QS-LR-{m}-C25", f"within-scene AUROC of {m}, logistic regression, Mid (supplementary)", *pct(r, "point", "init_lo", "init_hi"),
            np=r["n_pairs"], ns=r["n_scenes"], src=PAIR)
    for c in ("13", "25"):
        r = row(DIFF, pairing="within-scene", cutoff=c, probe="lr", quantity="M7 - M4")
        put(f"QS-LR-M7mM4-C{c}", f"M7 - M4, logistic regression, within-scene, c = {c}", *pct(r, "point", "init_lo", "init_hi"), signed=True,
            np=r["n_pairs"], ns=r["n_scenes"], src=DIFF)
    r = row(LIFT, row="proprio_tc_img_hgb|strat - proprio_tc_hgb|strat")
    put("QS-LIFT-ADDIMG", "object-lift label, boosted trees: adding images to proprioception, task and time, within strata (exploratory)",
        *pct(r, "auroc", "lo95", "hi95"), signed=True, src=LIFT)
    r = row(LEV, view="all", group="seen mean (5)", variant="stack_shrunk", reference="stac", metric="run25")
    put("QS-LEVELS-STAC-SEEN", "LEVELS minus STAC-Single, same-task, five seen settings (task-level interval)",
        float(r["diff"]), float(r["task_lo"]), float(r["task_hi"]), signed=True, src=LEV)
    line = [t for t in (REPO / OWN).read_text(encoding="utf-8").splitlines() if t.startswith("| all_stack | 60.5 ")]
    assert len(line) == 1
    v, lo, hi = map(float, re.search(r"\| ([-+][\d.]+) \[([-+][\d.]+), ([-+][\d.]+)\] \[", line[0]).groups())
    put("QS-LEVELS-OWN-SCENE", "LEVELS combination minus STAC-Single on SmolVLA, same-scene pairs, Early (scene-level interval; table is rounded)",
        v, lo, hi, signed=True, src=OWN)

    # The five LSTM comparisons with and without images named in the text: largest upper end, and all points negative.
    five = []
    for c in ("13", "25"):
        r = row(DIFF, pairing="within-scene", cutoff=c, probe="lstm", quantity="M7 - M4")
        five.append((float(r["point"]), float(r["init_hi"])))
    r = row("complementarity/results/gated_fusion/contrasts.csv", id="C2", labels="true")
    five.append((float(r["estimate"]), float(r["ci_hi"])))
    for i in ("A-D100", "B-D25"):
        r = row("complementarity/results/gf_learning_v1/contrasts.csv", id=i, labels="true")
        five.append((float(r["estimate"]), float(r["ci_hi"])))
    assert all(p < 0 for p, _ in five) and max(h for _, h in five) < 0.03
    put("QS-FIVE-MAXHI", "largest upper interval end of the five LSTM comparisons with minus without images (M7 - M4 Early and Mid, GF7 - GF4, "
        "A-D100, B-D25); all five point estimates are negative (asserted)", 100 * max(h for _, h in five), signed=True, src="see script")
    return "\n".join(["% qs_numbers.tex -- MACHINE-WRITTEN by complementarity/scripts/rqs_report_numbers.py; do not edit by hand.",
                      "% Input after v3_numbers.tex, which defines \\VthreeDef and \\V, \\Vci, \\Vlo, \\Vhi, \\Vnp, \\Vns."] + out) + "\n"


if __name__ == "__main__":
    text = build()
    if "--check" in sys.argv:
        ok = OUT.read_text(encoding="utf-8") == text
        print("qs_numbers.tex:", "up to date" if ok else "DIFFERS"); sys.exit(not ok)
    OUT.write_text(text, encoding="utf-8", newline="\n"); print("wrote", OUT, text.count("{v}"), "values")
