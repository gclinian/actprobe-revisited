"""[exp-E3] Development protocol with a lock from the start.

LOCK = test episodes of the own-audit folds seen_4 and unseen_4 of every suite (src/method_own/folds.py on the
campaign-1 valid set), extended to SCENES: a locked (task, init) locks every rollout of that scene in campaign 1 and
campaign 2; an unseen_4 task locks all its episodes. Locked episodes are refused by the store's guard in every
screening run (src/method_own/store.py).
DEVELOPMENT = all other episodes. Inner 2-fold cross-fitting, one fitted model per (protocol, part):
  seen   : units = scenes; StratifiedKFold(2, shuffle, random_state=0) over the dev scenes of each suite (sorted ids),
           strata = task | campaign-1 outcome pattern (rare strata merged as ownaudit_folds.merge_rare)
  unseen : units = tasks; the suite's dev tasks sorted, random.Random(0).shuffle, first half -> part 0 (task-disjoint)
  halves : inside every part, for the threshold-based panel (alarms, decision rule: parameters on one half, evaluated
           on the other, both directions): seen = StratifiedKFold(2, random_state=1) over the part's scenes; unseen =
           the part's tasks split by random.Random(1).
All rollouts of a scene are in the same part and the same half everywhere (also campaign-2 replicates). Metrics pair
episodes only inside one part (one model); thresholds never cross parts.
The protocol file is written by scripts/e3_protocol.py (the only step that reads every campaign-1 outcome, to build
the stratified folds); screening runs read only its development part.
"""
from __future__ import annotations

import hashlib
import json
import random
import warnings
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedKFold

from . import folds as FO
from . import valid as VD

RUN = Path(__file__).resolve().parents[2]
LOCK_FOLD = 4
PROTOCOLS = ["seen", "unseen"]


def _scene(r):
    return f"{r['task']}|init{int(r['init'])}"


def _strat_split(units, strata, seed):
    """2-fold StratifiedKFold over sorted units with merged rare strata -> {unit: 0/1}."""
    units = list(units)
    if len(units) < 2:
        return {u: 0 for u in units}
    st, _ = FO.merge_rare(list(strata))
    cnt = Counter(st)
    st = [s if cnt[s] >= 2 else "rest|x" for s in st]
    if Counter(st).get("rest|x", 2) < 2:
        st = [s if s != "rest|x" else max(cnt, key=cnt.get) for s in st]
    skf = StratifiedKFold(n_splits=2, shuffle=True, random_state=seed)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        (a, b), _ = list(skf.split(np.zeros(len(units)), st))
    out = {units[j]: 0 for j in b}
    out.update({units[j]: 1 for j in a})
    return out


def _task_split(tasks, seed):
    t = sorted(tasks)
    random.Random(seed).shuffle(t)
    h = len(t) // 2 if len(t) > 1 else 1
    return {x: (0 if j < h else 1) for j, x in enumerate(t)}


def build():
    c1, c2 = VD.records(1), VD.records(2)
    E = {r["uid"]: dict(suite=r["bench"], task=r["task"], init=int(r["init"]), seed=int(r["seed"]),
                        label=int(not r["success"]), group=_scene(r)) for r in c1}
    per_suite, ug = FO.all_folds(E)
    locked_scenes, locked_tasks = set(), set()
    for s, fx in per_suite.items():
        if f"seen_{LOCK_FOLD}" in fx:
            locked_scenes |= {E[i]["group"] for i in fx[f"seen_{LOCK_FOLD}"]["test"]}
        locked_tasks |= set(ug[s][f"unseen_{LOCK_FOLD}"])
    allr = c1 + c2
    locked = sorted(r["uid"] for r in allr if _scene(r) in locked_scenes or r["task"] in locked_tasks)
    lk = set(locked)
    dev = [r for r in allr if r["uid"] not in lk]
    # c1 outcome pattern of each dev scene
    pat = defaultdict(str)
    for r in c1:
        if r["uid"] not in lk:
            pat[_scene(r)] += "F" if not r["success"] else "S"
    pat = {g: "".join(sorted(v)) for g, v in pat.items()}
    part = {p: {} for p in PROTOCOLS}
    half = {p: {} for p in PROTOCOLS}
    for s in FO.SUITES:
        scenes = sorted({_scene(r) for r in dev if r["bench"] == s})
        if not scenes:
            continue
        task_of = {g: g.rsplit("|init", 1)[0] for g in scenes}
        ps = _strat_split(scenes, [f"{task_of[g]}|{pat.get(g, 'none')}" for g in scenes], 0)
        for j in (0, 1):
            sj = [g for g in scenes if ps[g] == j]
            hs = _strat_split(sj, [f"{task_of[g]}|{pat.get(g, 'none')}" for g in sj], 1)
            for g in sj:
                part["seen"][g] = j
                half["seen"][g] = hs[g]
        tasks = sorted(set(task_of.values()))
        pt = _task_split(tasks, 0)
        for j in (0, 1):
            tj = [t for t in tasks if pt[t] == j]
            ht = _task_split(tj, 1)
            for g in scenes:
                if task_of[g] in ht:
                    part["unseen"][g] = j
                    half["unseen"][g] = ht[task_of[g]]
    dev_rows = []
    for r in dev:
        g = _scene(r)
        dev_rows.append(dict(uid=r["uid"], campaign=int(r["campaign"]), suite=r["bench"], task=r["task"], scene=g,
                             seed=int(r["seed"]), part_seen=part["seen"][g], half_seen=half["seen"][g],
                             part_unseen=part["unseen"][g], half_unseen=half["unseen"][g]))
    keys_all = sorted(r["uid"] for r in allr)
    info = dict(lock_fold=LOCK_FOLD, n_keys_present=len(allr),
                planned=sum(VD.valid_info(c)["planned"] for c in (1, 2)),
                valid_built={c: VD.valid_info(c)["built"] for c in (1, 2)},
                keys_md5=hashlib.md5("\n".join(keys_all).encode()).hexdigest(),
                fold_test_md5={s: hashlib.md5(json.dumps(fx[f"seen_{LOCK_FOLD}"]["test"]).encode()).hexdigest()
                               for s, fx in per_suite.items() if f"seen_{LOCK_FOLD}" in fx},
                unseen_lock_tasks=sorted(locked_tasks))
    lock = dict(info=info, locked_uids=locked, locked_scenes=sorted(locked_scenes), locked_tasks=sorted(locked_tasks))
    devd = dict(info=info, dev=dev_rows)
    return lock, devd, per_suite, ug, E


def write(out_dir, lock, devd):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "lock.json").write_text(json.dumps(lock, indent=0) + "\n")
    (out_dir / "dev.json").write_text(json.dumps(devd, indent=0) + "\n")


def load(out_dir):
    out_dir = Path(out_dir)
    lock = json.loads((out_dir / "lock.json").read_text())
    devd = json.loads((out_dir / "dev.json").read_text())
    return lock, devd
