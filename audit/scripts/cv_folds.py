"""C1: deterministic cross-validation folds for experiment C.

Usage: python -B scripts/cv_folds.py --benchmark B
Writes results/audit_CV/folds/<B>/{seen_k,unseen_k}.json = {"train","val","test"} (episode ids "<task>/loader_row_<i>")
and folds_meta.json (task, label, length, embedding key of every episode; cohort T_g; fold construction notes).

seen   : StratifiedKFold(5, shuffle=True, random_state=0) over episodes, strata = (task, outcome);
         test = fold k; val = 15 % of the rest via train_test_split(stratify=(task,outcome), random_state=k).
         Strata with < 2 members in the remainder cannot be stratified by sklearn: they are merged into
         "rare|<outcome>" (if that is still a singleton, it joins the largest stratum of the same outcome)
         -- recorded in folds_meta.json notes.
unseen : sorted task names, random.Random(0).shuffle, np.array_split into G groups; group k = test;
         other tasks 70/30 train/val per (task, outcome) exactly like the repo's split_unseen
         (random.Random(k), sorted tasks, labels [0, 1], shuffle, int(0.70 n) to train, rest to val).
"""
import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv_common as C  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--benchmark", required=True)
a = ap.parse_args()
B = a.benchmark
C.setup_paths(B)
import numpy as np  # noqa: E402
from sklearn.model_selection import StratifiedKFold, train_test_split  # noqa: E402

episodes, embeddings, index, EMB_KEY, setting = C.load_benchmark(B)
ids = sorted(index)          # canonical order (string sort), independent of loader order
task = {i: index[i]["task_id"] for i in ids}
lab = {i: int(index[i]["label"]) for i in ids}
out = C.FOLDS / B
out.mkdir(parents=True, exist_ok=True)
notes = []


def strata_of(sub):
    s = [f"{task[i]}|{lab[i]}" for i in sub]
    cnt = Counter(s)
    merged = [x if cnt[x] >= 2 else f"rare|{x.split('|')[1]}" for x in s]
    cnt2 = Counter(merged)
    n_rare = sum(cnt[x] < 2 for x in s)
    # a merged "rare|<outcome>" group that is still a singleton joins the largest regular stratum of its outcome
    for j, x in enumerate(merged):
        if cnt2[x] < 2:
            o = x.split("|")[1]
            cands = sorted((-c, k) for k, c in cnt2.items() if k.endswith(f"|{o}") and not k.startswith("rare"))
            merged[j] = cands[0][1]
    return np.array(merged), n_rare


def check(fx, fold):
    sets = [set(fx[g]) for g in ["train", "val", "test"]]
    assert all(len(set(fx[g])) == len(fx[g]) for g in fx), "duplicates"
    assert not any(sets[i] & sets[j] for i in range(3) for j in range(i)), "overlap"
    assert set().union(*sets) == set(ids), "not covering"
    for g in ["train", "val"]:
        assert len({lab[i] for i in fx[g]}) == 2, (fold, g, "one class only")
    if fold.startswith("unseen"):
        assert not ({task[i] for i in fx["test"]} & {task[i] for i in fx["train"] + fx["val"]}), "task leak"


def dump(name, fx):
    check(fx, name)
    (out / f"{name}.json").write_text(json.dumps(fx, indent=1) + "\n")


# ---- seen ----
y_strat = np.array([f"{task[i]}|{lab[i]}" for i in ids])
skf = StratifiedKFold(n_splits=C.N_SEEN, shuffle=True, random_state=0)
seen_test_cover = Counter()
import warnings  # noqa: E402
with warnings.catch_warnings(record=True) as wlist:
    warnings.simplefilter("always")
    splits_ = list(skf.split(np.zeros(len(ids)), y_strat))
for w in wlist:
    notes.append(f"seen StratifiedKFold warning: {w.message}")
for k, (rest_idx, test_idx) in enumerate(splits_):
    test = [ids[j] for j in test_idx]
    rest = [ids[j] for j in rest_idx]
    st, n_rare = strata_of(rest)
    if n_rare:
        notes.append(f"seen_{k}: {n_rare} episodes in merged rare strata for the val split")
    tr, va = train_test_split(rest, test_size=0.15, stratify=st, random_state=k)
    fx = {"train": sorted(tr), "val": sorted(va), "test": sorted(test)}
    dump(f"seen_{k}", fx)
    seen_test_cover.update(test)
assert set(seen_test_cover) == set(ids) and set(seen_test_cover.values()) == {1}

# ---- unseen ----
tasks = sorted(set(task.values()))
sh = list(tasks)
random.Random(0).shuffle(sh)
G = C.UNSEEN_GROUPS[B]
groups = [list(g) for g in np.array_split(np.array(sh, dtype=object), G)]
by_task = {t: [i for i in ids if task[i] == t] for t in tasks}
unseen_cover = Counter()
for k, grp in enumerate(groups):
    test = [i for t in grp for i in by_task[t]]
    rng = random.Random(k)
    tr, va = [], []
    for t in sorted(set(tasks) - set(grp)):
        for lv in [0, 1]:
            g_ = [i for i in by_task[t] if lab[i] == lv]
            rng.shuffle(g_)
            n = len(g_)
            ntr = int(n * 0.70)
            tr += g_[:ntr]
            va += g_[ntr:]
    fx = {"train": sorted(tr), "val": sorted(va), "test": sorted(test)}
    dump(f"unseen_{k}", fx)
    unseen_cover.update(grp)
assert set(unseen_cover) == set(tasks) and set(unseen_cover.values()) == {1}

# ---- meta ----
T_g = {}
for i in ids:
    T_g[task[i]] = max(T_g.get(task[i], 0), int(index[i]["length"]))
meta = dict(
    benchmark=B, n_episodes=len(ids), emb_key=C.emb_key_name(B),
    cohort_T_g=T_g,
    episodes={i: dict(task=task[i], label=lab[i], length=int(index[i]["length"]),
                      emb_key=str(EMB_KEY(index[i]))) for i in ids},
    unseen_groups={f"unseen_{k}": g for k, g in enumerate(groups)},
    folds=C.fold_names(B), notes=notes,
    construction=__doc__)
(out / "folds_meta.json").write_text(json.dumps(meta, indent=1) + "\n")

# ---- report ----
print(f"{B}: {len(ids)} episodes, {len(tasks)} tasks, failures={sum(lab.values())}")
for f in C.fold_names(B):
    fx = json.loads((out / f"{f}.json").read_text())
    c = {g: (len(fx[g]), sum(lab[i] for i in fx[g])) for g in fx}
    ntask = len({task[i] for i in fx["test"]})
    print(f"  {f}: " + " ".join(f"{g}={n}(fail {nf})" for g, (n, nf) in c.items()) + f" test_tasks={ntask}"
          + (f" {groups[int(f.split('_')[1])]}" if f.startswith("unseen") else ""))
for n in notes:
    print("  note:", n)
