"""[exp-P2F] Q59: append the result tables to results/method_own/q59_second_policy.md from
results/method_own/q59_second_policy.json (scripts/q59_eval.py evaluate). Formatting only.

  python -B scripts/q59_report.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
J = json.loads((RUN / "results/method_own/q59_second_policy.json").read_text())
MD = RUN / "results/method_own/q59_second_policy.md"
S = J["summary"]
POL = dict(pi0="π0", smolvla="SmolVLA LIBERO-10 anchor")
PN = dict(R="R′", C="C′", T="T′")
FOLDS = [f"unseen_{k}" for k in range(5)]


def f(x, s=False):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "–"
    return f"{x:+.1f}" if s else f"{x:.1f}"


def ci(c):
    return "" if not c else f" [{c[0]:+.1f}, {c[1]:+.1f}]"


L = ["", f"## Results (run token {J['meta']['token']}, evaluated {J['meta']['date']}, HEAD {J['meta']['head'][:7]})", "",
     "### Frontier levels (timer + X alarm; timer alone), mean over realised loss 3–12 %, unseen folds", "",
     "| policy | protocol | timer + ActProbe (ens) | timer + STAC-Single | timer alone | STAC − ActProbe 3–12 % [task] [scene] | at 5 % [task] | at 10 % [task] |",
     "|---|---|---|---|---|---|---|---|"]
for pol in ("pi0", "smolvla"):
    for P in ("R", "C", "T"):
        s = S[f"{pol}/{P}"]
        v = s["stac_minus_actprobe_frontier"]
        L.append(f"| {POL[pol]} | {PN[P]} | {f(s['actprobe']['level'])} | {f(s['stac_single']['level'])} | "
                 f"{f(s['gate_timer']['level'])} | {f(v['primary'], True)}{ci(v['primary_task_ci'])}{ci(v['primary_scene_ci'])} | "
                 f"{f(v['at5'], True)}{ci(v['at5_task_ci'])} | {f(v['at10'], True)}{ci(v['at10_task_ci'])} |")
L += ["", "### False alarms at the 15 % target (test successes; tau from the validation successes, LIBERO-10 only) and realised loss at the 10 % budget", "",
      "| policy | protocol | detector | FAR | per-task sd | FAR per fold (0–4) | realised loss at 10 % budget | failing time saved at 10 % budget |",
      "|---|---|---|---|---|---|---|---|"]
for pol in ("pi0", "smolvla"):
    for P in ("R", "C", "T"):
        s = S[f"{pol}/{P}"]
        for row, nm in (("actprobe", "ActProbe (ens)"), ("stac_single", "STAC-Single"), ("gate_timer", "timer alone")):
            d = s[row]
            pf = " / ".join(f(d["far_per_fold"][k]) for k in FOLDS) if "far_per_fold" in d else "–"
            L.append(f"| {POL[pol]} | {PN[P]} | {nm} | {f(d.get('fpr'))} | {f(d.get('far_sd'))} | {pf} | "
                     f"{f(d['loss_at_budget10'])} | {f(d['saved_at_budget10'])} |")
L += ["", "### Same-task still-running AUROC (unseen test folds; [task-level interval])", "",
      "| policy | protocol | ActProbe q .25 | STAC-Single q .25 | STAC − ActProbe q .25 [task] | ActProbe q .50 | STAC-Single q .50 | STAC − ActProbe q .50 [task] |",
      "|---|---|---|---|---|---|---|---|"]
for pol in ("pi0", "smolvla"):
    for P in ("R", "C", "T"):
        s = S[f"{pol}/{P}"]
        a, b = s["actprobe"], s["stac_single"]
        L.append(f"| {POL[pol]} | {PN[P]} | {f(a['run25'])}{ci(a['run25_task_ci'])} | {f(b['run25'])}{ci(b['run25_task_ci'])} | "
                 f"{f(s['stac_minus_actprobe_run25']['value'], True)}{ci(s['stac_minus_actprobe_run25']['task_ci'])} | "
                 f"{f(a['run50'])}{ci(a['run50_task_ci'])} | {f(b['run50'])}{ci(b['run50_task_ci'])} | "
                 f"{f(s['stac_minus_actprobe_run50']['value'], True)}{ci(s['stac_minus_actprobe_run50']['task_ci'])} |")
L += ["", "### ActProbe's selected epochs (epochs run / selected; seeds 0, 1, 2)", "",
      "| policy | protocol | " + " | ".join(FOLDS) + " |", "|---|---|" + "---|" * 5]
for pol in ("pi0", "smolvla"):
    for P in ("R", "C", "T"):
        r = J["meta"]["actprobe_runs"][f"{pol}/{P}"]
        L.append(f"| {POL[pol]} | {PN[P]} | " + " | ".join(", ".join(f"{r[f'{k}/seed{s}']['epochs_run']}/{r[f'{k}/seed{s}']['selected_epoch']}"
                                                                  for s in range(3)) for k in FOLDS) + " |")
L += ["", "### Paired T′ − C′ of the frontier levels (same task draws; NOT registered)", "",
      "| policy | same scene sets (draws identical) | ActProbe | STAC-Single | timer alone |", "|---|---|---|---|---|"]
for pol in ("pi0", "smolvla"):
    p = J["paired_not_registered"][pol]
    g = lambda k: f"{p[k]['point']:+.1f} [{p[k]['ci'][0]:+.1f}, {p[k]['ci'][1]:+.1f}]"  # noqa: E731
    L.append(f"| {POL[pol]} | {p['same_scene_sets']} | {g('actprobe_level_T_minus_C')} | {g('stac_single_level_T_minus_C')} | "
             f"{g('gate_timer_level_T_minus_C')} |")
L += ["", "### Q59 as numbers (registered ranges; inside / outside computed mechanically)", "",
      "| part | quantity | value | registered range | inside |", "|---|---|---|---|---|"]
for p in J["q59"]:
    if isinstance(p["value"], list):
        val = " ; ".join(f(x) for x in p["value"])
    else:
        val = f(p["value"], p["part"] != "b") if p["part"] != "b" else f"{p['value']:.1f} ({p['components'][0]:.1f} − {p['components'][1]:.1f})"
    val += ci(p.get("ci"))
    each = f" (each: {', '.join('inside' if x else 'outside' for x in p['inside_each'])})" if "inside_each" in p else ""
    L.append(f"| ({p['part']}) | {p['what']} | {val} | {p['range']} | {'inside' if p['inside'] else 'OUTSIDE'}{each} |")
txt = MD.read_text()
marker = "\n## Results ("
if marker in txt:
    txt = txt[:txt.index(marker)]
MD.write_text(txt.rstrip("\n") + "\n" + "\n".join(L) + "\n")
print("appended", len(L), "lines")
