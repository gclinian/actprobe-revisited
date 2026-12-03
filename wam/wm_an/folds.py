"""[exp-an] Partitions (train / val / test lists of audit_ids) for protocols A, Afixed and B.

A      (paper): cohort = 50 episodes per task (multi-seed sets: noise seed 0 only); official
                lib.splits.split_allseen(seed) / split_unseen(seed), seeds 0, 1, 2 (folds "split0".."split2").
Afixed (pi0_released only): the three released fixed partitions per split, artifacts/table1/partitions/pi0_libero/
                {allseen,unseen}_run_{1,2,3}.json (folds "run_1".."run_3"), as scripts/reproduce_table1.py.
B      (cross-validated, all episodes): units = (task, init) groups (all noise seeds of an initial state share a fold).
  seen   : sklearn StratifiedGroupKFold(5, shuffle=True, random_state=0) on episodes, y = task x outcome, groups =
           (task, init); val = 20 % of the training groups = fold 0 of StratifiedGroupKFold(5, shuffle=True,
           random_state=k) on the training episodes (same y / groups).
  unseen : the 10 tasks sorted, random.Random(0).shuffle, np.array_split into 5 groups of 2 (as E/scripts/
           ownaudit_folds.py); group k = test; the other 8 tasks: val = folds {0, 1, 2} of StratifiedGroupKFold(10,
           shuffle=True, random_state=k) (30 % of the groups), train = rest (70 %).
"""
from __future__ import annotations

import json
import random
from collections import defaultdict

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

from wm_an import common as C
from wm_an.dataset import by_task, official_lib


def _ids(part):
    return {g: [e["audit_id"] for e in part[g]] for g in ["train", "val", "test"]}


def protocol_A(cohort):
    _ = official_lib()
    from lib import splits as S
    te = by_task(cohort)
    out = {}
    for seed in [0, 1, 2]:
        out[("allseen", f"split{seed}")] = _ids(S.split_allseen(te, seed))
        sp = S.split_unseen(te, seed)
        out[("unseen", f"split{seed}")] = _ids(sp)
    return out


def protocol_Afixed(cohort):
    out = {}
    ids = {e["audit_id"] for e in cohort}
    for split in ["allseen", "unseen"]:
        for r in [1, 2, 3]:
            p = C.REPO / "artifacts/table1/partitions/pi0_libero" / f"{split}_run_{r}.json"
            fx = json.loads(p.read_text())
            assert set().union(*(set(v) for v in fx.values())) == ids
            out[(split, f"run_{r}")] = {g: list(fx[g]) for g in ["train", "val", "test"]}
    return out


def _sgkf(eps, n, rs):
    y = np.array([f"{e['task_id']}|{e['label']}" for e in eps])
    g = np.array([e["group"] for e in eps])
    return list(StratifiedGroupKFold(n_splits=n, shuffle=True, random_state=rs).split(np.zeros(len(eps)), y, g))


def protocol_B(cohort, kinds=("seen", "unseen")):
    eps = sorted(cohort, key=lambda e: (int(e["task_id"].split("_")[1]), e["init"], e["seed"]))
    out = {}
    for k, (rest, test) in enumerate(_sgkf(eps, 5, 0)):
        R = [eps[i] for i in rest]
        tr_i, va_i = _sgkf(R, 5, k)[0]
        out[("seen", f"fold{k}")] = dict(train=[R[i]["audit_id"] for i in tr_i], val=[R[i]["audit_id"] for i in va_i],
                                         test=[eps[i]["audit_id"] for i in test])
    if "unseen" not in kinds:
        return out
    tasks = sorted({e["task_id"] for e in eps}, key=lambda t: int(t.split("_")[1]))
    assert len(tasks) == 10
    sh = list(tasks)
    random.Random(0).shuffle(sh)
    tg = [list(x) for x in np.array_split(np.array(sh, dtype=object), 5)]
    for k, grp in enumerate(tg):
        R = [e for e in eps if e["task_id"] not in grp]
        sp = _sgkf(R, 10, k)
        va = set(np.concatenate([sp[j][1] for j in range(3)]).tolist())
        out[("unseen", f"fold{k}")] = dict(train=[R[i]["audit_id"] for i in range(len(R)) if i not in va],
                                           val=[R[i]["audit_id"] for i in sorted(va)],
                                           test=[e["audit_id"] for e in eps if e["task_id"] in grp],
                                           _unseen_tasks=[str(t) for t in grp])
    return out


def check(parts, cohort, protocol):
    E = {e["audit_id"]: e for e in cohort}
    notes = []
    tested = defaultdict(lambda: defaultdict(int))
    for (kind, fold), fx in parts.items():
        sets = [set(fx[g]) for g in ["train", "val", "test"]]
        assert all(len(sets[i]) == len(fx[g]) for i, g in enumerate(["train", "val", "test"])), "duplicates"
        assert not any(sets[i] & sets[j] for i in range(3) for j in range(i)), "overlap"
        assert set().union(*sets) == set(E), "not covering"
        for g in ["train", "val", "test"]:
            if len({E[i]["label"] for i in fx[g]}) != 2:
                notes.append(f"{kind}/{fold}/{g}: one class only")
        if kind == "unseen":
            assert not ({E[i]["task_id"] for i in fx["test"]} & {E[i]["task_id"] for i in fx["train"] + fx["val"]})
        if protocol == "B":
            part = {i: g for g in ["train", "val", "test"] for i in fx[g]}
            grp = defaultdict(set)
            for i in E:
                grp[E[i]["group"]].add(part[i])
            assert all(len(v) == 1 for v in grp.values()), "a (task, init) group is split across parts"
            for i in fx["test"]:
                tested[kind][i] += 1
    if protocol == "B":
        for kind, cnt in tested.items():
            assert set(cnt) == set(E) and set(cnt.values()) == {1}, f"{kind}: every episode tested exactly once"
    return notes


def counts(parts, cohort):
    E = {e["audit_id"]: e for e in cohort}
    rows = []
    for (kind, fold), fx in sorted(parts.items()):
        r = dict(kind=kind, fold=fold)
        for g in ["train", "val", "test"]:
            r[f"n_{g}"] = len(fx[g])
            r[f"fail_{g}"] = sum(E[i]["label"] for i in fx[g])
            r[f"groups_{g}"] = len({E[i]["group"] for i in fx[g]})
            r[f"tasks_{g}"] = len({E[i]["task_id"] for i in fx[g]})
        r["unseen_tasks"] = " ".join(sorted({E[i]["task_id"] for i in fx["test"]})) if kind == "unseen" else ""
        rows.append(r)
    return rows


BUILD = {"A": protocol_A, "Afixed": protocol_Afixed, "B": protocol_B}
