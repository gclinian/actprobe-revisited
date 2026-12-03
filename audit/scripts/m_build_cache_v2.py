"""[exp-M0] Development protocol v2 (DR-M3): the LOCK and the locked-free caches.

LOCK (per setting): test episodes of seen folds 3 and 4 and of unseen folds 3 and 4 (every setting has >= 5 unseen
folds, so no fallback to "its last two" is needed; asserted). Only the fold id LISTS are read to determine the lock.
This builder is the only step that touches the full cache: it copies the UNLOCKED episodes into
scratch/m0/cache_v2/<B>.pkl (features, labels, lengths, embeddings) and recomputes the window length T_g per task over
the unlocked episodes only (so no screening quantity depends on a locked episode's length). Screening-v2 processes
load only cache_v2 (src/method/data_v2.py) and never the full cache.
Out: scratch/m0/cache_v2/<B>.pkl, results/method/v2_lock.json (locked ids per setting + counts)
"""
import json
import pickle
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
from method import data as D  # noqa: E402

out = RUN / "scratch/m0/cache_v2"
out.mkdir(parents=True, exist_ok=True)
facts = {}
for b in D.SETTINGS:
    nu = D.UNSEEN_GROUPS[b]
    assert nu >= 5
    lock_folds = ["seen_3", "seen_4", "unseen_3", "unseen_4"]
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
(RUN / "results/method/v2_lock.json").write_text(json.dumps(facts, indent=1) + "\n")
