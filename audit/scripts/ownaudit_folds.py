"""F-audit A2: settings and deterministic folds -> results/own/audit/folds/<setting>/{seen_k,unseen_k}.json,
folds_meta.json (cv_lib-compatible) and folds/settings.json.

Settings: every suite with >= 20 failures and >= 20 successes in the current data, plus `all40` (all episodes of all
suites). Folds are built per suite for ALL four suites (also ineligible ones); `all40` fold k is the union of the
four suites' fold k (train / val / test parts united), so an episode has the same role in its suite setting and in
all40.
  units  = (task, initial state) GROUPS; the two noise seeds of one initial state ("twins") always share fold and part.
  seen   : group stratum = task | outcome pattern of the group (sorted outcomes, e.g. "FS", "SS", "F");
           StratifiedKFold(5, shuffle=True, random_state=0) over the suite's groups (sorted by group id);
           val = 20 % of the remaining groups by train_test_split(stratify=strata, random_state=k), strata with < 2
           members merged as in scripts/cv_folds.py (rare|<pattern>, singleton -> largest stratum of the pattern).
  unseen : the suite's 10 tasks (from the campaign plan, so the grouping does not depend on which episodes exist yet)
           sorted, random.Random(0).shuffle, np.array_split into 5 groups of 2; group k = test. Other tasks:
           70/30 train/val per (task, outcome pattern) on GROUPS with random.Random(k), sorted tasks, patterns in
           sorted order, shuffle, int(0.70 n) to train (scripts/cv_folds.py's split_unseen logic, on groups).
           all40 unseen fold k = union of the suites' unseen fold k (8 held-out tasks).
Cohort T_g (window base) = the suite's step limit in policy calls (= length of every failure; all tasks of a suite
share it), recorded per task.
Usage: python scripts/ownaudit_folds.py
"""
import json
import random
import sys
import warnings
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402

import numpy as np  # noqa: E402
from sklearn.model_selection import StratifiedKFold, train_test_split  # noqa: E402

tab = O.load_eps_table()
info = json.loads((O.DS / "audit_info.json").read_text())
plan = [json.loads(x) for x in (O.RUN / "data/smolvla_nominal/campaign1/plan.jsonl").read_text().splitlines() if x]
plan_tasks = defaultdict(set)
for p in plan:
    plan_tasks[p["bench"]].add(p["task"])
E = {r["audit_id"]: r for r in tab}
notes = []


def pattern(ids):
    return "".join(sorted("F" if E[i]["label"] else "S" for i in ids))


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


def suite_folds(suite):
    ids = sorted(i for i, r in E.items() if r["suite"] == suite)
    groups = defaultdict(list)
    for i in ids:
        groups[E[i]["group"]].append(i)
    gids = sorted(groups)
    gtask = {g: E[groups[g][0]]["task_id"] for g in gids}
    gpat = {g: pattern(groups[g]) for g in gids}
    out = {}
    # seen
    strata = np.array([f"{gtask[g]}|{gpat[g]}" for g in gids])
    if len(gids) >= 5:
        skf = StratifiedKFold(n_splits=O.N_SEEN, shuffle=True, random_state=0)
        with warnings.catch_warnings(record=True) as wl:
            warnings.simplefilter("always")
            sp = list(skf.split(np.zeros(len(gids)), strata))
        for w in wl:
            notes.append(f"{suite} seen StratifiedKFold: {w.message}")
        for k, (rest, test) in enumerate(sp):
            rest_g = [gids[j] for j in rest]
            st, n_rare = merge_rare([f"{gtask[g]}|{gpat[g]}" for g in rest_g])
            if n_rare:
                notes.append(f"{suite} seen_{k}: {n_rare} groups in merged rare strata for the val split")
            tr, va = train_test_split(rest_g, test_size=0.20, stratify=st, random_state=k)
            out[f"seen_{k}"] = {p: sorted(i for g in gs for i in groups[g])
                                for p, gs in [("train", tr), ("val", va), ("test", [gids[j] for j in test])]}
    else:
        notes.append(f"{suite}: < 5 groups, no seen folds")
        for k in range(O.N_SEEN):
            out[f"seen_{k}"] = {"train": [], "val": [], "test": []}
    # unseen
    tasks = sorted(plan_tasks[suite])
    assert len(tasks) == 10, (suite, len(tasks))
    sh = list(tasks)
    random.Random(0).shuffle(sh)
    tgroups = [list(g) for g in np.array_split(np.array(sh, dtype=object), O.N_UNSEEN)]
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


def check(setting, fx, fold, ids):
    sets = [set(fx[g]) for g in ["train", "val", "test"]]
    assert all(len(set(fx[g])) == len(fx[g]) for g in fx), "duplicates"
    assert not any(sets[i] & sets[j] for i in range(3) for j in range(i)), "overlap"
    assert set().union(*sets) == set(ids), "not covering"
    part = {i: g for g in fx for i in fx[g]}
    grp = defaultdict(set)
    for i in ids:
        grp[E[i]["group"]].add(part[i])
    assert all(len(v) == 1 for v in grp.values()), "twins split"
    for g in ["train", "val", "test"]:
        assert len({E[i]["label"] for i in fx[g]}) == 2, (setting, fold, g, "one class only")
    if fold.startswith("unseen"):
        assert not ({E[i]["task_id"] for i in fx["test"]} & {E[i]["task_id"] for i in fx["train"] + fx["val"]})


def main():
    per_suite, ugroups = {}, {}
    for s in O.SUITES:
        if any(r["suite"] == s for r in tab):
            per_suite[s], ugroups[s] = suite_folds(s)
    elig = []
    for s in O.SUITES:
        rs = [r for r in tab if r["suite"] == s]
        nf = sum(r["label"] for r in rs)
        if nf >= O.MIN_CLASS and len(rs) - nf >= O.MIN_CLASS:
            elig.append(s)
        else:
            notes.append(f"{s}: not a setting ({nf} failures, {len(rs) - nf} successes; need >= {O.MIN_CLASS} each)")
    sets = elig + ["all40"]
    limit = {b: v["n_calls_limit"] for b, v in info["limits"].items()}
    for st in sets:
        suites = [st] if st != "all40" else list(per_suite)
        ids = sorted(i for i in E if E[i]["suite"] in suites)
        out = O.FOLDS / st
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("*.json"):
            old.unlink()
        cover = Counter()
        tcover = Counter()
        for f in O.fold_names(st):
            fx = {p: sorted(i for s in suites for i in per_suite[s][f][p]) for p in ["train", "val", "test"]}
            check(st, fx, f, ids)
            cover.update(fx["test"])
            if f.startswith("unseen"):
                tcover.update({E[i]["task_id"] for i in fx["test"]})
            (out / f"{f}.json").write_text(json.dumps(fx, indent=1) + "\n")
        assert set(cover) == set(ids) and set(cover.values()) == {2}, "each episode tested once per protocol"
        assert set(tcover.values()) == {1}
        ug = {f"unseen_{k}": sorted(t for s in suites for t in ugroups[s][f"unseen_{k}"]) for k in range(O.N_UNSEEN)}
        meta = dict(setting=st, suites=suites, n_episodes=len(ids), emb_key="task_id",
                    cohort_T_g={t: limit[E[i]["suite"]] for i in ids for t in [E[i]["task_id"]]},
                    episodes={i: dict(task=E[i]["task_id"], label=E[i]["label"], length=E[i]["length"],
                                      emb_key=E[i]["task_id"], group=E[i]["group"], suite=E[i]["suite"],
                                      seed=E[i]["seed"], init=E[i]["init"]) for i in ids},
                    unseen_groups=ug, folds=O.fold_names(st), notes=[n for n in notes if st == "all40" or st in n],
                    construction=__doc__, dataset_built=info["built"])
        (out / "folds_meta.json").write_text(json.dumps(meta, indent=1) + "\n")
        print(f"{st}: {len(ids)} episodes, {len({E[i]['task_id'] for i in ids})} tasks, "
              f"failures={sum(E[i]['label'] for i in ids)}, groups={len({E[i]['group'] for i in ids})}")
        for f in O.fold_names(st):
            fx = json.loads((out / f"{f}.json").read_text())
            print(f"  {f}: " + " ".join(f"{g}={len(fx[g])}(fail {sum(E[i]['label'] for i in fx[g])})" for g in fx)
                  + f" test_tasks={len({E[i]['task_id'] for i in fx['test']})}")
    (O.FOLDS / "settings.json").write_text(json.dumps(dict(settings=sets, eligible_suites=elig, notes=notes,
                                                           dataset_built=info["built"],
                                                           n_episodes=len(tab)), indent=1) + "\n")
    for n in notes:
        print("  note:", n)


if __name__ == "__main__":
    main()
