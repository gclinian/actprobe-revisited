"""[exp-M0] The screening panel of rounds/07/REPORT.md §4b on the dev parts of one (setting, protocol):
  paper   = PAPER metric (pooled / all / q = 0.25) of the pooled score, pairs within each fold's dev part
  run25 / run50 = same-task still-running AUROC (within / at-risk / q = 0.25, 0.50) of the evidence score
  far_sd / far_max = per-task false-alarm rate spread / worst task at alpha = 0.15 of the evidence (tau from one dev
            half's successes, alarms on the other half, both directions, pooled per task; tasks with >= 5 dev
            successes)
  dec10 / lost10 (and dec5 / lost5) = failing-attempt time saved / successes lost (%) of the fixed rule
            "gate + per-task timer + alarm" (opv_analysis2 family `gate+X_global OR timer`, X = evidence) at a 10 %
            (5 %) budget of lost successes; parameters chosen on one dev half (leave-one-out for calibration
            successes, as opv v2), evaluated on the other half, both directions, counts summed. Gate rates and the
            train part of the timer come from the fit part. Unseen protocol: no gate (dev tasks have no history) and
            one pooled timer from the fit successes.
"""
import numpy as np

from . import data as D
from . import metrics as M


def _rec(b, ids):
    E = D.cache(b)["episodes"]
    return [dict(audit_id=i, task_id=E[i]["task_id"], label=E[i]["label"], length=E[i]["length"]) for i in ids]


def panel(b, protocol, per_fold, snap=False, decision=True, extra_rules=()):
    """per_fold: {fold: {audit_id: (score array, evidence array)}} over the fold's dev ids."""
    us, ue, pairs = [], [], []
    for f, d in per_fold.items():
        sp = D.screening_split(b, f)
        eps = _rec(b, sp["dev"])
        us.append(([d[i][0] for i in sp["dev"]], eps))
        ue.append(([d[i][1] for i in sp["dev"]], eps))
        A, B = _rec(b, sp["devA"]), _rec(b, sp["devB"])
        eA = [d[i][1] for i in sp["devA"]]
        eB = [d[i][1] for i in sp["devB"]]
        pairs += [((eA, A), (eB, B)), ((eB, B), (eA, A))]
    a_s = M.auroc_units(us, b, snap=snap)
    a_e = M.auroc_units(ue, b, snap=snap)
    al = M.alarm_units(pairs, b)
    out = dict(paper=100 * a_s["paper"], run25=100 * a_e["run_q025"], run50=100 * a_e["run_q050"],
               far_sd=al["far_sd"], far_max=al["far_max"], fpr15=al["fpr"], tpr15=al["tpr"],
               n_pairs_run25=a_e["n_pairs_run_q025"], n_pairs_paper=a_s["n_pairs_paper"], n_tasks_far=al["n_tasks_far"])
    if decision:
        out.update(decision_value(b, protocol, per_fold, extra_rules=extra_rules))
    return out


def decision_value(b, protocol, per_fold, extra_rules=(), budgets=(0.05, 0.10), with_det=True):
    E = D.cache(b)["episodes"]
    rec = {i: dict(task_id=E[i]["task_id"], label=E[i]["label"], length=E[i]["length"]) for i in E}
    rules = (["gate+X_global OR timer"] if with_det else []) + list(extra_rules)
    sels = {(r, B): [] for r in rules for B in budgets}
    for val_h, test_h in (("devA", "devB"), ("devB", "devA")):
        units, dets = [], {"X": {}}
        for f, d in per_fold.items():
            sp = D.screening_split(b, f)
            units.append(dict(name=f, train=sp["fit"], val=sp[val_h], test=sp[test_h]))
            if with_det:
                dets["X"][f] = {"val": [d[i][1] for i in sp[val_h]], "test": [d[i][1] for i in sp[test_h]]}
        S = M.build_setting(b, units, rec, dets if with_det else {}, pooled_timer=(protocol == "unseen"))
        res = M.evaluate_rules(S, rules, budgets=budgets)
        for k, v in res.items():
            sels[k].append(v)
    out = {}
    for (r, B), ss in sels.items():
        tot = M.sum_selected(ss)
        tag = {"gate+X_global OR timer": "dec", "gate+timer": "gt"}.get(r, r)
        pct = int(round(B * 100))
        out[f"{tag}{pct}"] = 100 * tot.get("fail_saved", float("nan"))
        out[("lost" if tag == "dec" else f"{tag}lost") + str(pct)] = 100 * tot.get("succ_lost", float("nan"))
        out[f"{tag}{pct}_params"] = tot["params"]
    return out
