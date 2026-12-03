"""[exp-E3] The own-audit folds (scripts/ownaudit_folds.py: suite_folds + merge_rare COPIED verbatim in logic; that
script cannot be imported because it reads results/own/audit at import time, which is GPU-0-mixed).

Input: the campaign-1 episode table of the valid set (uid, suite, task, init, seed, label) and the campaign plan
(data/smolvla_nominal/campaign1_valid/plan.jsonl = copy of the original plan) for the unseen task groups.
  seen   : units = (task, init) groups (both noise seeds together); StratifiedKFold(5, shuffle, random_state=0) over
           the suite's groups sorted by id, strata = task | outcome pattern; val = 20 % of the rest
           (train_test_split(stratify=merged strata, random_state=k)).
  unseen : the suite's 10 planned tasks sorted, random.Random(0).shuffle, np.array_split into 5 groups of 2; group k
           = test; train/val 70/30 per (task, pattern) on groups with random.Random(k).
check_against_audit() compares these folds with fold files written by the real ownaudit_folds.py (e.g. the G0B
overlay's dry run on the same valid keys).
"""
from __future__ import annotations

import json
import random
import warnings
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedKFold, train_test_split

RUN = Path(__file__).resolve().parents[2]
N_SEEN = N_UNSEEN = 5
SUITES = ["libero_10", "libero_spatial", "libero_goal", "libero_object"]


def plan_tasks():
    out = defaultdict(set)
    for line in open(RUN / "data/smolvla_nominal/campaign1_valid/plan.jsonl"):
        if line.strip():
            p = json.loads(line)
            out[p["bench"]].add(p["task"])
    return out


def merge_rare(strata):
    cnt = Counter(strata)
    merged = [x if cnt[x] >= 2 else f"rare|{x.split('|')[1]}" for x in strata]
    cnt2 = Counter(merged)
    n_rare = sum(cnt[x] < 2 for x in strata)
    for j, x in enumerate(merged):
        if cnt2[x] < 2:
            o = x.split("|")[1]
            cands = sorted((-c, k) for k, c in cnt2.items() if k.endswith(f"|{o}") and not k.startswith("rare"))
            if not cands:
                cands = sorted((-c, k) for k, c in cnt2.items() if not k.startswith("rare"))
            merged[j] = cands[0][1]
    return merged, n_rare


def suite_folds(E, suite, ptasks):
    """E: {uid: dict(suite, task, init, label, group)} (campaign 1). Returns {fold: {train, val, test: [uids]}}."""
    ids = sorted(i for i, r in E.items() if r["suite"] == suite)
    groups = defaultdict(list)
    for i in ids:
        groups[E[i]["group"]].append(i)
    gids = sorted(groups)
    gtask = {g: E[groups[g][0]]["task"] for g in gids}
    gpat = {g: "".join(sorted("F" if E[i]["label"] else "S" for i in groups[g])) for g in gids}
    out = {}
    strata = np.array([f"{gtask[g]}|{gpat[g]}" for g in gids])
    if len(gids) >= 5:
        skf = StratifiedKFold(n_splits=N_SEEN, shuffle=True, random_state=0)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            sp = list(skf.split(np.zeros(len(gids)), strata))
        for k, (rest, test) in enumerate(sp):
            rest_g = [gids[j] for j in rest]
            st, _ = merge_rare([f"{gtask[g]}|{gpat[g]}" for g in rest_g])
            tr, va = train_test_split(rest_g, test_size=0.20, stratify=st, random_state=k)
            out[f"seen_{k}"] = {p: sorted(i for g in gs for i in groups[g])
                                for p, gs in [("train", tr), ("val", va), ("test", [gids[j] for j in test])]}
    tasks = sorted(ptasks[suite])
    assert len(tasks) == 10, (suite, len(tasks))
    sh = list(tasks)
    random.Random(0).shuffle(sh)
    tgroups = [list(g) for g in np.array_split(np.array(sh, dtype=object), N_UNSEEN)]
    for k, grp in enumerate(tgroups):
        rng = random.Random(k)
        tr, va = [], []
        for t in sorted(set(tasks) - set(grp)):
            gs_t = [g for g in gids if gtask[g] == t]
            for pat in sorted({gpat[g] for g in gs_t}):
                gg = [g for g in gs_t if gpat[g] == pat]
                rng.shuffle(gg)
                ntr = int(len(gg) * 0.70)
                tr += gg[:ntr]
                va += gg[ntr:]
        test = [g for g in gids if gtask[g] in grp]
        out[f"unseen_{k}"] = {p: sorted(i for g in gs for i in groups[g]) for p, gs in
                              [("train", tr), ("val", va), ("test", test)]}
    return out, {f"unseen_{k}": [str(t) for t in g] for k, g in enumerate(tgroups)}


def all_folds(E):
    pt = plan_tasks()
    per_suite, ug = {}, {}
    for s in SUITES:
        if any(r["suite"] == s for r in E.values()):
            per_suite[s], ug[s] = suite_folds(E, s, pt)
    return per_suite, ug


def check_against_audit(per_suite, folds_dir):
    """Compare with fold files of the real ownaudit_folds.py: {suite: {fold: 'equal' | difference}}."""
    out = {}
    for s, fx in per_suite.items():
        d = Path(folds_dir) / s
        if not d.exists():
            continue
        out[s] = {}
        for f, parts in fx.items():
            ref = json.loads((d / f"{f}.json").read_text())
            out[s][f] = "equal" if all(sorted(ref[p]) == sorted(parts[p]) for p in ("train", "val", "test")) else \
                {p: (len(set(ref[p]) ^ set(parts[p]))) for p in ("train", "val", "test")}
    return out
