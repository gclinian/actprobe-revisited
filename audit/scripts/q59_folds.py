"""[exp-P2F] Q59: unseen folds of protocols R', C', T' for pi0 (campaign3b_valid) and the SmolVLA LIBERO-10 anchor
(campaign1_valid, LIBERO-10 only).

  source env.sh; CUDA_VISIBLE_DEVICES="" python -B scripts/q59_folds.py

R' = src/method_own/folds.suite_folds (unchanged; the own-audit fold logic) on the policy's LIBERO-10 table:
  test tasks of fold k = the planned 10 tasks sorted, random.Random(0).shuffle, np.array_split into 5 groups of 2
  (the SmolVLA harness's LIBERO-10 partition; checked equal); training tasks = the other 8; scene groups (task, init;
  all noise seeds of a scene together) split 70 / 30 into train / val per (task, scene-outcome pattern) with
  random.Random(k) (int(0.70 n) to train). For SmolVLA, R' is checked equal to results/own/audit/folds/libero_10.
C' = R' restricted to the 6 training tasks left after the validation tasks of the Q58 rule (positions (2k) mod 8,
  (2k+1) mod 8 of the 8 training tasks sorted by id); validation = R''s val scenes of those 6 tasks.
T' = the training episodes of C'; validation = all episodes of the 2 validation tasks.
Fold construction reads the outcome table (stratification of the scene split, as the registered folds); no score.
Output: results/method_own/q59/folds/<policy>/<R|C|T>/unseen_k.json and results/method_own/q59/fold_tables.json.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
from method_own import folds as FO  # noqa: E402
from method_own import q59_valid as V  # noqa: E402
from method_own import valid as VD  # noqa: E402

OUT = RUN / "results/method_own/q59"
FOLDS = [f"unseen_{k}" for k in range(5)]


def table(policy):
    if policy == "pi0":
        recs = V.records()
        plan = [json.loads(l) for l in open(V.VALID / "plan.jsonl") if l.strip()]
    else:
        recs = [r for r in VD.records(1) if r["bench"] == "libero_10"]
        plan = [json.loads(l) for l in open(VD.VALID[1] / "plan.jsonl") if l.strip() and json.loads(l)["bench"] == "libero_10"]
    for r in recs:
        assert str(r["gpu"]) == "1" and r["bench"] == "libero_10"
    E = {r["key"]: dict(suite="libero_10", task=r["task"], init=int(r["init"]), seed=int(r["seed"]),
                        label=int(not r["success"]), group=f"{r['task']}|init{int(r['init'])}") for r in recs}
    return E, {"libero_10": {p["task"] for p in plan}}


def main():
    ref_groups = json.loads((RUN / "results/own/audit/folds/libero_10/folds_meta.json").read_text())["unseen_groups"]
    tabs = {}
    for policy in ("pi0", "smolvla"):
        E, pt = table(policy)
        fx, groups = FO.suite_folds(E, "libero_10", pt)
        assert all(set(groups[k]) == set(ref_groups[k]) for k in ref_groups), "task groups differ from the harness"
        if policy == "smolvla":
            chk = FO.check_against_audit({"libero_10": fx}, RUN / "results/own/audit/folds")["libero_10"]
            assert all(chk[f] == "equal" for f in FOLDS), chk
        rows = {}
        for k, f in enumerate(FOLDS):
            R = {p: sorted(fx[f][p]) for p in ("train", "val", "test")}
            test_t = {E[i]["task"] for i in R["test"]}
            tr = sorted({E[i]["task"] for i in R["train"] + R["val"]})
            assert len(tr) == 8 and not (set(tr) & test_t)
            vt = {tr[(2 * k) % 8], tr[(2 * k + 1) % 8]}
            C = dict(train=[i for i in R["train"] if E[i]["task"] not in vt], val=[i for i in R["val"] if E[i]["task"] not in vt],
                     test=R["test"])
            T = dict(train=C["train"], val=sorted(i for i in E if E[i]["task"] in vt), test=R["test"])
            for name, P in (("R", R), ("C", C), ("T", T)):
                sides = defaultdict(set)
                for p in P:
                    for i in P[p]:
                        sides[E[i]["group"]].add(p)
                assert all(len(v) == 1 for v in sides.values()), "a scene on two sides"
                tt = {p: {E[i]["task"] for i in P[p]} for p in P}
                assert not (tt["test"] & (tt["train"] | tt["val"]))
                assert len(tt["train"]) == (8 if name == "R" else 6)
                if name == "T":
                    assert tt["val"] == vt and not (tt["val"] & tt["train"])
                d = OUT / "folds" / policy / name
                d.mkdir(parents=True, exist_ok=True)
                (d / f"{f}.json").write_text(json.dumps(P) + "\n")
            cnt = lambda ids: dict(n=len(ids), f=sum(E[i]["label"] for i in ids), tasks=len({E[i]["task"] for i in ids}),  # noqa: E731
                                   scenes=len({E[i]["group"] for i in ids}))
            rows[f] = dict(test_tasks=sorted(t.split("/", 1)[1] for t in test_t),
                           validation_tasks=sorted(t.split("/", 1)[1] for t in vt), positions=[(2 * k) % 8, (2 * k + 1) % 8],
                           training_tasks_C_T=sorted(t.split("/", 1)[1] for t in set(tr) - vt),
                           counts={name: {p: cnt(P[p]) for p in P} for name, P in (("R", R), ("C", C), ("T", T))})
            print(policy, f, "val tasks", sorted(t.split('/')[1][:24] for t in vt), "|",
                  "; ".join(f"{n}: " + ", ".join(f"{p} {c['n']}/{c['f']}f" for p, c in rows[f]["counts"][n].items())
                            for n in ("R", "C", "T")))
        tabs[policy] = rows
    (OUT / "fold_tables.json").write_text(json.dumps(tabs, indent=1) + "\n")


if __name__ == "__main__":
    main()
