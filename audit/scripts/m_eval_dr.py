"""[exp-M0] DR-M1 conditions (i)-(iii) per promoted item and the six parts of Q39 as numbers, from the saved outputs of
scripts/m_eval.py (results/method/eval/means.csv, rules.csv). No fitting, no scoring: a pure function of those files.
Appends the sections to results/method/eval/m_eval_report.md and writes results/method/eval/m_eval_dr.md.
Usage: python -B scripts/m_eval_dr.py [--dir results/method/eval]"""
import argparse
import csv
import json
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
from method import data as D  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--dir", default=str(RUN / "results/method/eval"))
a = ap.parse_args()
OUT = Path(a.dir)
M = list(csv.DictReader(open(OUT / "means.csv")))
RR = list(csv.DictReader(open(OUT / "rules.csv")))
info = json.loads((OUT / "run_info.json").read_text())
items = info["items"]
NINE = [f"{D.SHORT[b]} {p}" for b in D.SETTINGS for p in D.PROTOCOLS if not (b == "pi05_robocasa_multistage" and p == "unseen")]


def f(x):
    return float(x) if x not in ("", None) else float("nan")


def get(view, group, variant, reference, metric):
    for r in M:
        if (r["view"], r["group"], r["variant"], r["reference"], r["metric"]) == (view, group, variant, reference, metric):
            return r
    return None


def fmt(r, lost=False):
    if r is None:
        return "n/a"
    s = f"{f(r['diff']):+.1f} [ep {f(r['ep_lo']):+.1f}, {f(r['ep_hi']):+.1f}] [task {f(r['task_lo']):+.1f}, {f(r['task_hi']):+.1f}]"
    if lost and r.get("dlost", "") != "":
        s += f"; Δ lost {f(r['dlost']):+.1f} → {'matched' if r['matched'] == 'True' else 'NOT matched'}"
    return s


def rule_val(view, setting, prot, rule, mode, B):
    for r in RR:
        if (r["view"], r["setting"], r["protocol"], r["rule"], r["mode"], r["budget"]) == (view, setting, prot, rule, mode, str(B)):
            return f(r["dec"]), f(r["lost"])
    return float("nan"), float("nan")


L = ["", "## DR-M1 conditions (i)–(iii), evaluated literally on the cross-validated protocol (view `all`)", "",
     "DR-M1 asks for the mean of the nine Table-1 cells in (i); on this protocol the nine cross-validation cells with "
     "the same (setting, protocol) are used (π0.5 multi-stage has no unseen Table-1 cell). The paper's own partitions "
     "are evaluated later (Q39). (ii) uses the mean of all ten cells. (iii) uses the seen mean of the five settings, the "
     "item's rule against `gate+timer+ActProbe` chosen the same way, 10 % budget, task-level interval, matched loss.", ""]
for it in items:
    base = it.split("+", 1)[1] if it.startswith("rule_rc+") else it
    rule = it if it.startswith("rule_rc+") else f"gate+timer+{it}"
    i_mean = get("all", "nine Table-1 cells", base, "actprobe", "paper")
    cells_i = [get("all", c, base, "actprobe", "paper") for c in NINE]
    worst = min(f(c["diff"]) for c in cells_i if c)
    c_i = f(i_mean["task_lo"]) > 0 and worst >= -1.0
    ii = get("all", "all ten", base, "actprobe", "run25")
    ii_s = get("all", "all ten", base, "stac", "run25")
    c_ii = f(ii["task_lo"]) > 0 and f(ii_s["diff"]) >= 0
    L += [f"### `{it}`", "",
          f"- (i) paper metric (composed score) − ActProbe, mean of the nine cells: {fmt(i_mean)}; worst cell {worst:+.1f} "
          f"→ **{'met' if c_i else 'not met'}**",
          f"- (ii) same-task q .25 − ActProbe, mean of ten cells: {fmt(ii)}; − STAC-Single on that mean {f(ii_s['diff']):+.1f} "
          f"→ **{'met' if c_ii else 'not met'}**"]
    for mode in ("plain", "crc"):
        r = get("all", "seen mean (5)", rule, "gate+timer+ActProbe", f"dec10_{mode}")
        c_iii = r is not None and f(r["task_lo"]) > 0 and r["matched"] == "True"
        L.append(f"- (iii) [{mode}] `{rule}` − gate+timer+ActProbe, seen mean, 10 %: {fmt(r, lost=True)} → **{'met' if c_iii else 'not met'}**")
    L.append("")

L += ["## Q39 laid out as numbers (view `all` unless stated; the lead writes the verdict)", ""]
a1 = get("all", "seen mean (5)", "stack_shrunk", "actprobe", "run25")
a2 = get("all", "seen mean (5)", "stack_shrunk", "stac", "run25")
a3 = get("all", "pi0 seen", "stack_shrunk", "stac", "run25")
a4 = get("all", "unseen mean (5)", "stack_shrunk", "actprobe", "run25")
a5 = get("all", "unseen mean (5)", "stack_shrunk", "stac", "run25")
L += ["(a) stack_shrunk, same-task q .25:",
      f"  - seen mean − ActProbe: {fmt(a1)}  (registered: +2 to +6, task interval excluding 0)",
      f"  - seen mean − STAC-Single: {fmt(a2)}  (registered: +1 to +5)",
      f"  - π0 seen − STAC-Single: {fmt(a3)}  (registered: below)",
      f"  - unseen mean − ActProbe: {fmt(a4)}; − STAC-Single: {fmt(a5)}  (registered: within ±2 of both)"]
b1 = get("all", "seen mean (5)", "stack_shrunk", "actprobe", "paper")
L += ["(b) composed pooled score (shrunk prior + calibrated stack evidence), paper metric, seen mean − ActProbe: "
      f"{fmt(b1)}  (registered: +1 to +4)"]
c1 = get("all", "seen mean (5)", "d1_gbt_all_tstd", "actprobe", "run25")
c2 = get("all", "pi0 seen", "d1_gbt_all_tstd", "stac", "run25")
L += [f"(c) d1_gbt_all_tstd same-task: seen mean − ActProbe {fmt(c1)} (registered: within ±2); π0 seen − STAC-Single {fmt(c2)} "
      "(registered: at least 5 below)"]
for mode in ("plain", "crc"):
    d1 = get("all", "seen mean (5)", "rule_rc+d1_gbt_all_tstd", "gate+timer+ActProbe", f"dec10_{mode}")
    L.append(f"(d) [{mode}] rule_rc+d1_gbt_all_tstd − gate+timer+ActProbe, 10 %, seen mean: {fmt(d1, lost=True)} "
             "(registered: between −1 and +5, task interval including 0, at matched loss)")
e1 = get("locked", "seen mean (5)", "stack_shrunk", "actprobe", "run25")
e2 = get("other", "seen mean (5)", "stack_shrunk", "actprobe", "run25")
L += [f"(e) locked folds only (seen_4): stack_shrunk − ActProbe, same-task seen mean {fmt(e1)}; other folds {fmt(e2)} "
      f"(registered: same sign as (a); (a) point {f(a1['diff']):+.1f})"]
L += ["(f) see the DR-M1 section above (registered: no item meets all three)", ""]
txt = "\n".join(L) + "\n"
(OUT / "m_eval_dr.md").write_text("# DR-M1 and Q39 (from m_eval outputs)\n" + txt)
rep = (OUT / "m_eval_report.md").read_text()
marker = "\n## DR-M1 conditions"
if marker in rep:
    rep = rep[:rep.index(marker)]
(OUT / "m_eval_report.md").write_text(rep.rstrip("\n") + "\n" + txt)
print("wrote m_eval_dr.md")
