"""[exp-P2F] Q58: fold files of the protocols C (control) and T (task validation) on the registered unseen folds.

  source env.sh; CUDA_VISIBLE_DEVICES="" python -B scripts/q58_folds.py

Input: results/own/audit/folds/all40/unseen_{0..4}.json (the registered folds = the probes' folds of the round-7
evaluation, token 928f258) and its folds_meta.json (episode -> task / suite). No score is read; no outcome is used
by any rule below (the registered folds' own within-task scene split, which stratifies by outcome pattern, is
inherited unchanged, as in the registered protocol).
Rule 1 (fixed before any fit; coordinator's text): for unseen fold f and suite g, the training tasks of g in fold f
(the suite's 10 tasks minus the fold's 2 test tasks) sorted by name (= by task id; the id prefix is constant per
suite), validation tasks = positions (2f) mod 8 and (2f + 1) mod 8 of the 8 sorted training tasks. If a suite has a
number n != 8 of training tasks in a fold, a quarter of n rounded to the nearest integer, starting at position 2f
(mod n), is used (does not occur here: asserted / recorded).
Protocols (per fold, test part = the registered test part, unchanged):
  R  registered: train / val / test of the registered fold file (32 training tasks; val = 30 % of their scenes)
  C  control:    train = registered train restricted to the 24 non-validation training tasks; val = registered val
                 restricted to the same 24 tasks (i.e. the registered within-task scene split: per (task, scene-outcome
                 pattern) groups shuffled with random.Random(fold), int(0.70 n) scenes to train, rest to val); the 8
                 validation tasks are not used
  T  task val.:  train = the SAME episodes as C's train (70 % of the scenes of the 24 tasks); val = ALL campaign-1
                 episodes of the 8 validation tasks; the registered 30 % val scenes of the 24 tasks are not used
Output: results/method_own/q58/folds/{C,T}/unseen_k.json ({train, val, test} sorted uids) + rule.json (table).
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
REG = RUN / "results/own/audit/folds/all40"
OUT = RUN / "results/method_own/q58/folds"
SUITES = ["libero_10", "libero_spatial", "libero_goal", "libero_object"]


def val_positions(f, n):
    if n == 8:
        return [(2 * f) % 8, (2 * f + 1) % 8], False
    m = int(round(n / 4))
    return [(2 * f + j) % n for j in range(m)], True


def main():
    meta = json.loads((REG / "folds_meta.json").read_text())
    ep = meta["episodes"]          # uid -> {task, label, length, ...}
    suite_of_task = {}
    for u, e in ep.items():
        t = e["task"]
        pre = t.split("/", 1)[0]
        suite_of_task[t] = {"nom_long": "libero_10", "nom_spatial": "libero_spatial", "nom_goal": "libero_goal",
                            "nom_object": "libero_object"}[pre]
    tasks_by_suite = defaultdict(set)
    for t, s in suite_of_task.items():
        tasks_by_suite[s].add(t)
    assert all(len(tasks_by_suite[s]) == 10 for s in SUITES)
    rule = dict(rule="for unseen fold f, suite g: training tasks of g sorted by name; validation tasks = positions "
                     "(2f) mod 8 and (2f+1) mod 8 (quarter rounded, from 2f, if the count is not 8)",
                folds={})
    for k in range(5):
        fx = json.loads((REG / f"unseen_{k}.json").read_text())
        test_tasks = {ep[u]["task"] for u in fx["test"]}
        trv_tasks = {ep[u]["task"] for u in fx["train"] + fx["val"]}
        assert not (test_tasks & trv_tasks)
        vt_all, rows = set(), {}
        for s in SUITES:
            tr = sorted(t for t in tasks_by_suite[s] if t not in test_tasks)
            assert set(tr) <= trv_tasks
            pos, deviates = val_positions(k, len(tr))
            vt = [tr[p] for p in pos]
            vt_all |= set(vt)
            rows[s] = dict(n_training_tasks=len(tr), count_deviates_from_8=deviates, positions=pos,
                           validation_tasks=[t.split("/", 1)[1] for t in vt],
                           remaining_training_tasks=[t.split("/", 1)[1] for t in tr if t not in vt],
                           test_tasks=sorted(t.split("/", 1)[1] for t in test_tasks if suite_of_task[t] == s))
        keep = lambda ids: sorted(u for u in ids if ep[u]["task"] not in vt_all)  # noqa: E731
        C = dict(train=keep(fx["train"]), val=keep(fx["val"]), test=sorted(fx["test"]))
        T = dict(train=C["train"], val=sorted(u for u in ep if ep[u]["task"] in vt_all), test=sorted(fx["test"]))
        for name, P in (("C", C), ("T", T)):
            sets = [set(P[p]) for p in ("train", "val", "test")]
            assert not (sets[0] & sets[1]) and not (sets[0] & sets[2]) and not (sets[1] & sets[2])
            tt = {p: {ep[u]["task"] for u in P[p]} for p in P}
            assert not (tt["test"] & (tt["train"] | tt["val"]))
            assert len(tt["train"]) == 24 and len(tt["test"]) == 8, (name, k, len(tt["train"]))
            if name == "T":
                assert len(tt["val"]) == 8 and not (tt["val"] & tt["train"])
            else:
                assert tt["val"] <= tt["train"]
            (OUT / name).mkdir(parents=True, exist_ok=True)
            (OUT / name / f"unseen_{k}.json").write_text(json.dumps(P) + "\n")
        counts = {name: {p: dict(n=len(P[p]), f=int(sum(ep[u]["label"] for u in P[p])),
                                 tasks=len({ep[u]["task"] for u in P[p]})) for p in P}
                  for name, P in (("R", fx), ("C", C), ("T", T))}
        rule["folds"][f"unseen_{k}"] = dict(suites=rows, counts=counts)
        print(f"unseen_{k}: " + " | ".join(f"{s.split('_')[1]} val {rows[s]['positions']}: {', '.join(v[:28] for v in rows[s]['validation_tasks'])}"
                                         for s in SUITES))
        print("   counts " + "; ".join(f"{n}: " + ", ".join(f"{p} {c['n']}/{c['f']}f/{c['tasks']}t" for p, c in cc.items())
                                       for n, cc in counts.items()))
    (OUT.parent / "rule.json").write_text(json.dumps(rule, indent=1) + "\n")


if __name__ == "__main__":
    main()
