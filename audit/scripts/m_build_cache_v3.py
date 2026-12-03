"""[exp-M0] Development protocol v3 (DR-M4): the LOCK and the locked-free caches.

LOCK (per setting): test episodes of seen fold 4 and of unseen fold 4 (every setting has >= 5 unseen
folds, so no fallback to "its last two" is needed; asserted). Only the fold id LISTS are read to determine the lock.
This builder is the only step that touches the full cache: it copies the UNLOCKED episodes into
scratch/m0/cache_v3/<B>.pkl (features, labels, lengths, embeddings) and recomputes the window length T_g per task over
the unlocked episodes only (so no screening quantity depends on a locked episode's length). Screening-v2 processes
load only cache_v3 (src/method/data_v3.py) and never the full cache.
Out: scratch/m0/cache_v3/<B>.pkl, results/method/v3_lock.json (locked ids per setting + counts)
"""
import json
import pickle
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
from method import data as D  # noqa: E402

out = RUN / "scratch/m0/cache_v3"
out.mkdir(parents=True, exist_ok=True)
facts = {}
for b in D.SETTINGS:
    nu = D.UNSEEN_GROUPS[b]
    assert nu >= 5
    lock_folds = ["seen_4", "unseen_4"]
    locked = set()
    per = {}
    for f in lock_folds:
        t = set(D.read_fold(b, f)["test"])
        per[f] = len(t)
        locked |= t
    C = D.cache(b)
    eps = {i: e for i, e in C["episodes"].items() if i not in locked}
    Tg = {}
    for e in eps.values():
        Tg[e["task_id"]] = max(Tg.get(e["task_id"], 0), e["length"])
    keys = {e["emb_key"] for e in eps.values()}
    with open(out / f"{b}.pkl", "wb") as fh:
        pickle.dump(dict(benchmark=b, episodes=eps, emb={k: C["emb"][k] for k in keys}, full_key=C["full_key"],
                         n_all=C["n_all"], cohort_T_g_unlocked=Tg, locked_ids=sorted(locked)), fh, protocol=4)
    n_all = len(C["episodes"])
    facts[b] = dict(n_episodes=n_all, n_locked=len(locked), n_unlocked=len(eps), locked_by_fold=per,
                    unseen_groups=nu, tasks_unlocked=len(Tg), tasks_total=len({e["task_id"] for e in C["episodes"].values()}),
                    locked_ids=sorted(locked))
    print(b, f"episodes {n_all}, locked {len(locked)} ({100*len(locked)/n_all:.0f} %), unlocked {len(eps)}, "
             f"tasks with unlocked episodes {len(Tg)}")
# DR-M4 (1): the new lock must be a subset of the v2 lock (no episode read by a v2 screening run enters the lock)
v2 = json.loads((RUN / "results/method/v2_lock.json").read_text())
for b in D.SETTINGS:
    new, old = set(facts[b]["locked_ids"]), set(v2[b]["locked_ids"])
    assert new <= old, (b, "v3 lock not a subset of the v2 lock")
    facts[b]["subset_of_v2_lock"] = True
    facts[b]["released_from_v2_lock"] = len(old - new)
    print(b, "v3 lock subset of v2 lock: True; released from the v2 lock:", len(old - new))
(RUN / "results/method/v3_lock.json").write_text(json.dumps(facts, indent=1) + "\n")
