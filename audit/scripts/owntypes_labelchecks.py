"""F-types T1: checks of the v2 labeller on all suites -> results/own/failure_types_labelchecks.md (included in
failure_types.md by owntypes_analysis.py).

  python scripts/owntypes_labelchecks.py      (analysis env)

* predicate verification (replayed AND(predicates) vs logged cond) per suite, with WHERE the mismatching steps are
* share of `other` / no_event per suite; tasks whose goal predicates already hold at t = 0
* articulated / implicit-container tasks: per task outcome and failure types, joint motion of goal joints
* v1 -> v2 label changes on the same episodes; misplace near misses; failed grasp attempts in successes
* stall threshold check (ends_in_stall) on successes vs failures
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
from apdata import common as C  # noqa: E402

OUT = C.OUT


def fmt_table(rows, header):
    s = "| " + " | ".join(header) + " |\n|" + "---|" * len(header) + "\n"
    for r in rows:
        s += "| " + " | ".join(str(x) for x in r) + " |\n"
    return s


def qs(v, p=(0.1, 0.25, 0.5, 0.75, 0.9), f="{:.3g}"):
    v = np.asarray(v, float)
    return " / ".join(f.format(x) for x in np.quantile(v, p)) if len(v) else "-"


def main():
    recs = {r["key"]: r for r in C.read_records()[0]}
    L2 = [json.loads(l) for l in open(OUT / "labels_v3.jsonl") if l.strip()]
    Lv2 = {x["key"]: x for x in (json.loads(l) for l in open(OUT / "labels_v2.jsonl") if l.strip())}
    L1 = {x["key"]: x for x in (json.loads(l) for l in open(OUT / "labels_v1.jsonl") if l.strip())}
    tls = {}
    for x in L2:
        r = recs.get(x["key"])
        if r is None:
            continue
        p = OUT / "timeline_v3" / r["bench"] / (C.stem(r) + ".json")
        tls[x["key"]] = json.loads(p.read_text())
    suites = [b for b in C.BENCH_ORDER if any(x["bench"] == b for x in L2)]
    md = ["## T1 label checks (labeller v3, all finished episodes)\n"]
    # ---- predicate verification + mismatch location
    rows = []
    for b in suites:
        for succ in (True, False):
            X = [x for x in L2 if x["bench"] == b and x["success"] == succ]
            if not X:
                continue
            mm_eps = 0
            mm_steps = 0
            at_first = 0
            other_loc = 0
            for x in X:
                tl = tls[x["key"]]
                n = tl["replay"]["cond_mismatch"]
                if not n:
                    continue
                mm_eps += 1
                mm_steps += n
                r = recs[x["key"]]
                rp = np.load(OUT / "replay_v3" / b / (C.stem(r) + ".npz"))
                z = np.load(C.CAMPAIGN / r["file"])
                cr, cl = np.asarray(rp["cond_replay"], bool), np.asarray(z["cond"][:, 0], bool)
                bad = np.flatnonzero(cr != cl)
                t1 = np.flatnonzero(cl)
                first = int(t1[0]) if len(t1) else -1
                # all mismatches within the 5 steps before the logged first success step
                if first >= 0 and np.all((bad >= first - 5) & (bad <= first)):
                    at_first += 1
                else:
                    other_loc += 1
            rows.append([b, "success" if succ else "failure", len(X), mm_eps, mm_steps, at_first, other_loc,
                         sum(sum(tls[x["key"]]["replay"]["pred_errors"]) for x in X),
                         f"{np.mean([tls[x['key']]['replay']['touch_agree'] for x in X]):.4f}"])
    md.append("### Predicate verification (replayed logged states vs logged `cond`)\n")
    md.append(fmt_table(rows, ["suite", "outcome", "episodes", "eps with mismatch", "mismatch steps",
                               "eps: all mismatches within the 5 steps up to and incl. the logged success step",
                               "eps: mismatch elsewhere", "predicate eval errors", "mean touch agreement"]))
    md.append("\nA mismatch at the success boundary = the replayed (mj_forward) state satisfies the goal "
              "one or two steps before the env reported it, or not yet at the final logged step (contacts evaluated "
              "after vs during the step); it does not affect failure labels (failures: 0 mismatching steps).\n")
    # ---- other / no_event share
    rows = []
    for b in suites + ["ALL"]:
        F = [x for x in L2 if not x["success"] and (b == "ALL" or x["bench"] == b)]
        if not F:
            continue
        c = Counter(x["type"] for x in F)
        rows.append([b, len(F), c.get("other", 0), f"{100 * c.get('other', 0) / len(F):.1f}",
                     sum(x["t_event"] is None for x in F), f"{100 * sum(x['t_event'] is None for x in F) / len(F):.1f}",
                     sum(x["t_fail_deadline"] for x in F),
                     "; ".join(f"{k} {v}" for k, v in sorted(Counter((x['type'], x['detail'].get('sub') or '-') for x in F
                                                                       if x['type'] == 'other').items()))])
    md.append("\n### Share of `other` (unlabelled) and of failures without a physical event\n")
    md.append(fmt_table(rows, ["suite", "failures", "raw other", "%", "no_event", "%", "t_fail deadline-based",
                               "other sub-types"]))
    # ---- held at start
    held = defaultdict(lambda: [0, 0])
    for x in L2:
        tl = tls[x["key"]]
        for i, p in enumerate(tl["preds"]):
            k = (x["bench"], C.task_short(x["task"]), i, p["text"])
            held[k][1] += 1
            held[k][0] += int(p["held_at_start"])
    rows = [[b, t[:70], f"P{i + 1}: {txt}", f"{h}/{n}"] for (b, t, i, txt), (h, n) in sorted(held.items()) if h]
    md.append("\n### Goal predicates that already hold at t = 0\n")
    md.append(fmt_table(rows, ["suite", "task", "predicate", "eps where it holds at t=0"]) if rows else "none\n")
    md.append("\nA predicate that holds at t = 0 counts as satisfied when it still holds at the end (it is never the "
              "focus predicate unless undone); no task has ALL its predicates true at t = 0.\n")
    # ---- articulated / implicit container tasks
    rows = []
    for task in sorted({x["task"] for x in L2}):
        X = [x for x in L2 if x["task"] == task]
        tl0 = tls[X[0]["key"]]
        art = [p["text"] for p in tl0["preds"] if p["kind"] == "articulated"]
        imp = tl0.get("implicit_containers", {})
        if not art and not imp:
            continue
        S = [x for x in X if x["success"]]
        F = [x for x in X if not x["success"]]
        mv = []
        for x in S:
            for p in tls[x["key"]]["preds"]:
                if p["kind"] == "articulated" and p.get("joints") and p["joints"][0]:
                    mv.append(p["joints"][0].get("frac_end"))
        imp_txt = "; ".join(f"P{int(i) + 1} target container open at start in "
                            f"{sum(tls[x['key']]['implicit_containers'].get(i, {}).get('open_at_start', False) for x in X)}/{len(X)}"
                            for i in imp)
        rows.append([X[0]["bench"], C.task_short(task)[:60], "; ".join(art) or "-", imp_txt or "-", len(X), len(S),
                     "; ".join(f"{k}{'/' + s if s else ''} {v}" for (k, s), v in
                               sorted(Counter((x["type"], x["detail"].get("sub")) for x in F).items())),
                     qs([m for m in mv if m is not None], (0.0, 0.5, 1.0), "{:.2f}") if mv else "-"])
    md.append("\n### Articulated-object tasks (explicit articulated predicates or implicit containers)\n")
    md.append(fmt_table(rows, ["suite", "task", "articulated predicates", "implicit container", "eps", "succ",
                               "failure types (sub)", "successes: joint progress to threshold at end min/med/max"]))
    # ---- v1 -> v2
    ch = Counter((L1[x["key"]]["type"], x["type"]) for x in L2 if x["key"] in L1 and L1[x["key"]]["type"] != x["type"])
    n_same = sum(1 for x in L2 if x["key"] in L1 and L1[x["key"]]["type"] == x["type"] and not x["success"])
    # v2 -> v3 confusion matrix (failures)
    both = [x for x in L2 if x["key"] in Lv2 and not x["success"]]
    ty2 = sorted({Lv2[x["key"]]["type"] for x in both})
    ty3 = sorted({x["type"] for x in both})
    cm = Counter((Lv2[x["key"]]["type"], x["type"]) for x in both)
    rows = [[a] + [cm.get((a, b), "") for b in ty3] + [sum(cm.get((a, b), 0) for b in ty3)] for a in ty2]
    md.append(f"\n### v2 -> v3 confusion table (failures; rows = v2 type, columns = v3 type)\n\n"
              f"{sum(n for (a, b), n in cm.items() if a != b)} of {len(both)} failures change type: "
              + ", ".join(f"{a} -> {b}: {n}" for (a, b), n in cm.most_common() if a != b) + "\n")
    md.append(fmt_table(rows, ["v2 \\ v3"] + ty3 + ["total"]))
    ch3 = Counter((Lv2[x["key"]]["bench"], Lv2[x["key"]]["type"], x["type"]) for x in both if Lv2[x["key"]]["type"] != x["type"])
    md.append("\nPer suite: " + "; ".join(f"{b}: {a} -> {c} {n}" for (b, a, c), n in sorted(ch3.items())) + "\n")
    md.append("\nv3 rules: fixture_collision = the non-goal fixture the robot engaged (no goal contact) supports / contains "
              "the goal object at t = 0 (subject-fixture contact on the first logged state); wrong_object keeps unrelated "
              "fixtures and other movable objects. grasp_fail/slip = all releases of the focus object away from the "
              "target follow a carry of < 10 steps or end < 5 cm (xy) from the lift-off point.\n")
    md.append(f"\n### v1 -> v3 label changes on the same episodes\n\n{sum(ch.values())} of "
              f"{sum(1 for x in L2 if x['key'] in L1 and not x['success'])} failures changed type ({n_same} unchanged): "
              + ", ".join(f"{a} -> {b}: {n}" for (a, b), n in ch.most_common()) + "\n")
    by_suite = Counter((x["bench"], L1[x["key"]]["type"], x["type"]) for x in L2 if x["key"] in L1 and L1[x["key"]]["type"] != x["type"])
    md.append("\nPer suite: " + "; ".join(f"{b}: {a} -> {c} {n}" for (b, a, c), n in sorted(by_suite.items())) + "\n")
    # ---- misplace near misses, grasp attempts
    mp = [x for x in L2 if x["type"] == "misplace" and x["detail"].get("final_dist_xy") is not None]
    md.append(f"\n### misplace distances and grasp attempts\n\nmisplace: {len(mp)} failures, final xy distance "
              f"subject -> target reference q10/q25/median/q75/q90 = {qs([100 * x['detail']['final_dist_xy'] for x in mp], f='{:.1f}')} cm; "
              f"near_miss (< 5 cm) {sum(x['detail'].get('sub') == 'near_miss' for x in mp)}, by suite "
              + ", ".join(f"{b} {sum(x['detail'].get('sub') == 'near_miss' for x in mp if x['bench'] == b)}/"
                          f"{sum(1 for x in mp if x['bench'] == b)}" for b in suites) + ".\n")
    S = [x for x in L2 if x["success"]]
    G = [x for x in L2 if x["type"] == "grasp_fail" and x["detail"].get("sub") != "slip"]
    GS = [x for x in L2 if x["type"] == "grasp_fail" and x["detail"].get("sub") == "slip"]
    md.append(f"\nFailed grasp attempts (close-command run within R_near of a subject or touching it, no carry started): "
              f"{100 * np.mean([sum(x['n_failed_grasps'].values()) > 0 for x in S]):.1f} % of successes have >= 1 "
              f"(recovered misses); grasp_fail episodes: median {np.median([x['detail']['n_failed_grasps'] for x in G]):.0f} "
              f"failed attempts on the focus subject; {sum(x['t_event'] is None for x in G)} grasp_fail without any "
              f"attempt near the object (no_event; touched / pushed with an open gripper). grasp_fail/slip (v3): {len(GS)} "
              f"(carry < 10 steps: {sum(x['detail']['carry_steps'] < 10 for x in GS)}, released < 5 cm from the lift-off "
              f"point: {sum(x['detail']['carry_xy'] < 0.05 for x in GS)}; release kind "
              + ", ".join(f"{k} {v}" for k, v in Counter(x['detail']['slip_kind'] for x in GS).items()) + "). R_near per subject = 1.2 x "
              f"the largest eef-object distance at the start of a successful close in successes, clipped to "
              f"[5, 15] cm (task_stats_v2.json).\n")
    # ---- stall check
    F = [x for x in L2 if not x["success"]]
    rows = []
    for nm, X in (("failures", F), ("successes", S)):
        d = [x["stall_diag"] for x in X]
        rows.append([nm, len(X), sum(x["ends_in_stall"] for x in X),
                     qs([v["sm_speed_last100"] * 1000 for v in d], f="{:.2f}"),
                     qs([v["net_disp_last100"] * 100 for v in d], f="{:.1f}"),
                     qs([v["final_lowrun_len"] for v in d], f="{:.0f}"), qs([v["longest_lowrun"] for v in d], f="{:.0f}")])
    md.append("\n### Stall threshold check (`ends_in_stall`)\n")
    md.append("Flag: 10-step centred moving mean of the eef speed < 1 mm/step (STALL_V) for a run of >= 100 steps "
              "(STALL_END) that reaches the last step. Distributions q10/q25/median/q75/q90 (successes: their last 100 "
              "steps end at success).\n\n")
    md.append(fmt_table(rows, ["episodes", "n", "flagged", "mean smoothed speed last 100 steps (mm/step)",
                               "net eef displacement last 100 steps (cm)", "final low-speed run (steps)",
                               "longest low-speed run anywhere (steps)"]))
    fl = [x for x in F if x["ends_in_stall"]]
    nf = [x for x in F if not x["ends_in_stall"]]
    sp = np.log10([x["stall_diag"]["sm_speed_last100"] for x in F])
    h, e = np.histogram(sp, bins=np.arange(-5, -1.74, 0.25))
    jit = [x for x in nf if x["stall_diag"]["net_disp_last100"] < 0.01]
    md.append(f"\nFailures, histogram of log10(mean smoothed speed over the last 100 steps, m/step), bins of 0.25 from "
              f"-5: {' '.join(str(int(v)) for v in h)} (the 1 mm/step threshold is log10 = -3).\n"
              f"Flagged failures: net displacement over the last 100 steps {qs([100 * x['stall_diag']['net_disp_last100'] for x in fl], f='{:.1f}')} cm. "
              f"Unflagged failures with net displacement < 1 cm over the last 100 steps (arm jitters in place at "
              f"{qs([1000 * x['stall_diag']['sm_speed_last100'] for x in jit], (0, 0.5, 1), '{:.2f}')} mm/step min/med/max): "
              f"{len(jit)} ({', '.join(sorted(Counter(x['type'] for x in jit).elements()))}).\n"
              f"Successes: longest low-speed run anywhere median {np.median([x['stall_diag']['longest_lowrun'] for x in S]):.0f}, "
              f"q90 {np.quantile([x['stall_diag']['longest_lowrun'] for x in S], 0.9):.0f}, max "
              f"{max(x['stall_diag']['longest_lowrun'] for x in S)} steps; {sum(x['ends_in_stall'] for x in S)} success(es) flagged.\n")
    C.atomic_write_text(OUT / "failure_types_labelchecks.md", "\n".join(md))
    print(f"[{time.strftime('%H:%M:%S')}] label checks written ({len(L2)} labels)")


if __name__ == "__main__":
    main()
