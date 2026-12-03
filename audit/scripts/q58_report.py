"""[exp-P2F] Q58: append the result tables to results/method_own/q58_task_validation.md from
results/method_own/q58_task_validation.json (written by scripts/q58_eval.py evaluate). Formatting only.

  python -B scripts/q58_report.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
J = json.loads((RUN / "results/method_own/q58_task_validation.json").read_text())
MD = RUN / "results/method_own/q58_task_validation.md"
S = J["summary"]
SU = ["mean4", "libero_10", "libero_spatial", "libero_goal", "libero_object"]
SH = dict(mean4="four-suite mean", libero_10="LIBERO-10", libero_spatial="spatial", libero_goal="goal",
          libero_object="object")
ROWN = dict(all_gbt="all_gbt", actprobe="ActProbe (ens)", stac_single="STAC-Single", gate_timer="gate + timer")


def f(x, s=False):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "–"
    return f"{x:+.1f}" if s else f"{x:.1f}"


def ci(c):
    return "" if not c else f" [{c[0]:+.1f}, {c[1]:+.1f}]"


def d(p, row, s, ref, k="primary"):
    v = S[p][row][s].get(f"vs_{ref}")
    return "–" if not v else f"{f(v[k], True)}{ci(v.get(k + '_task_ci'))}"


L = ["", f"## Results (run token {J['meta']['token']}, evaluated {J['meta']['date']}, HEAD {J['meta']['head'][:7]})", "",
     "Checks: " + "; ".join(f"{k} = {v:.3g}" for k, v in J["meta"]["checks"].items()) + ".", "",
     "### Frontier levels (DR-M5, mean over realised loss 3-12 %, points of failing time saved), unseen, view all", "",
     "| row | protocol | " + " | ".join(SH[s] for s in SU) + " |", "|---|---|" + "---|" * len(SU)]
for row in ("all_gbt", "actprobe", "stac_single", "gate_timer"):
    for p in ("R", "C", "T"):
        L.append(f"| {ROWN[row]} | {p} | " + " | ".join(f(S[p][row][s]["level"]) for s in SU) + " |")
for title, row, ref in (("all_gbt − ActProbe", "all_gbt", "actprobe"), ("STAC-Single − ActProbe", "stac_single", "actprobe"),
                        ("all_gbt − STAC-Single", "all_gbt", "stac_single")):
    L += ["", f"### Frontier difference {title} [task-level interval, registered frontier draws]", "",
          "| protocol | measure | " + " | ".join(SH[s] for s in SU) + " |", "|---|---|" + "---|" * len(SU)]
    for p in ("R", "C", "T"):
        for k, kn in (("primary", "3-12 %"), ("at5", "at 5 %"), ("at10", "at 10 %")):
            L.append(f"| {p} | {kn} | " + " | ".join(d(p, row, s, ref, k) for s in SU) + " |")
L += ["", "### False alarms and loss", "",
      "Realised false-alarm rate on test successes at the 15 % target (tau from the validation successes, q = .25 "
      "windows; e3_eval panel 'fpr') and its per-task sd (tasks with >= 5 test successes); realised loss of "
      "successes (%) of the gate + timer + X rule chosen at the 10 % budget (frontier point, draw 0).", "",
      "| row | protocol | FAR " + " | FAR ".join(SH[s] for s in SU) + " | FAR sd (mean4) | loss@10 % (mean4) | " +
      " | ".join(f"loss@10 % {SH[s]}" for s in SU[1:]) + " |", "|---|---|" + "---|" * (len(SU) + 2 + 4)]
for row in ("all_gbt", "actprobe", "stac_single", "gate_timer"):
    for p in ("R", "C", "T"):
        x = S[p][row]
        L.append(f"| {ROWN[row]} | {p} | " + " | ".join(f(x[s].get("fpr")) for s in SU) + f" | {f(x['mean4'].get('far_sd'))} | "
                 f"{f(x['mean4'].get('loss_at_budget10'))} | " + " | ".join(f(x[s].get("loss_at_budget10")) for s in SU[1:]) + " |")
L += ["", "### Detector metrics (information): same-task still-running AUROC at q = .25 / pooled metric at q = .25", "",
      "| row | protocol | " + " | ".join(SH[s] for s in SU) + " |", "|---|---|" + "---|" * len(SU)]
for row in ("all_gbt", "actprobe", "stac_single"):
    for p in ("R", "C", "T"):
        L.append(f"| {ROWN[row]} | {p} | " + " | ".join(f"{f(S[p][row][s].get('run25'))} / {f(S[p][row][s].get('paper'))}"
                                                       for s in SU) + " |")
L += ["", "### Q58 as numbers (registered ranges; inside / outside computed mechanically; C row next to each)", "",
      "| part | quantity | T value | C value | R (registered) | registered range | T inside | C inside |",
      "|---|---|---|---|---|---|---|---|"]
Rv = dict(a=S["R"]["actprobe"]["mean4"]["fpr"], b=S["R"]["all_gbt"]["mean4"]["vs_actprobe"]["primary"],
          c=S["R"]["all_gbt"]["libero_spatial"]["vs_actprobe"]["primary"],
          d=S["R"]["stac_single"]["mean4"]["vs_actprobe"]["primary"], e1=0.0, e2=0.0)
for pt in [x for x in J["q58"] if x["protocol"] == "T"]:
    c_ = next(x for x in J["q58"] if x["protocol"] == "C" and x["part"] == pt["part"])
    val = lambda x: f(x["value"], x["part"] != "a") + ci(x.get("ci"))  # noqa: E731
    L.append(f"| ({pt['part']}) | {pt['what']} | {val(pt)} | {val(c_)} | {f(Rv[pt['part']], pt['part'] != 'a')} | "
             f"{pt['range']} | {'inside' if pt['inside'] else 'OUTSIDE'} | {'inside' if c_['inside'] else 'outside'} |")
L += ["", "### ActProbe fits (CPU; epochs run / selected epoch per fold and seed)", "",
      "| protocol | " + " | ".join(f"unseen_{k}" for k in range(5)) + " |", "|---|" + "---|" * 5]
for p in ("C", "T"):
    r = J["meta"]["actprobe_runs"][p]
    L.append(f"| {p} | " + " | ".join(", ".join(f"{r[f'unseen_{k}/seed{s}']['epochs_run']}/{r[f'unseen_{k}/seed{s}']['selected_epoch']}"
                                              for s in range(3)) for k in range(5)) + " |")
txt = MD.read_text()
marker = "\n## Results ("
if marker in txt:
    txt = txt[:txt.index(marker)]
MD.write_text(txt.rstrip("\n") + "\n" + "\n".join(L) + "\n")
print("appended", len(L), "lines")
