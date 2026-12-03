"""[exp-M0] Development protocol v3 (DR-M4, predictions.tsv commit 351bbeb): data adapter with the LOCK.

Copy of data_v2.py with: lock = test episodes of seen fold 4 and unseen fold 4 (scratch/m0/cache_v3), outer folds
0-3, INNER 2-FOLD cross-fitting (seen: stratified by task and outcome; unseen: task-disjoint, min(2, n_tasks)).
The v2 text below applies otherwise.


* The process loads only scratch/m0/cache_v3/<B>.pkl (unlocked episodes; built by scripts/m_build_cache_v2.py). The
  full cache of src/method/data.py is disabled in screening mode (any call raises).
* LOCK: test episodes of seen folds 3, 4 and unseen folds 3, 4. episodes() / split builders raise LockedEpisodeError
  if a locked id is requested (the guard).
* Development units (the 'folds' of this adapter, named <protocol>_<100 + 10 k + j> so that Ctx can parse them):
  outer fold k in {0, 1, 2}; its development set = the UNLOCKED episodes of its training part (train + val);
  inner fold j in {0, 1, 2}: seen = episode-stratified by (task, outcome); unseen = task-disjoint (tasks of the
  development set split into min(3, n_tasks) groups). Unit (k, j): fit = development set minus inner fold j,
  dev = inner fold j. Every development episode of outer fold k is scored once out of fold (k, j).
* The adapter exposes the API of data.py that variants use (SETTINGS, SHORT, folds, screening_split, episodes,
  embedding, cohort_T_g, n_features, step_limit), so D6 / stacking variants see v2 units of the other settings.
* Window length T_g for the metrics: longest UNLOCKED episode of the task (cohort definition restricted to
  unlocked episodes).
"""
import pickle
import random
from functools import lru_cache
from pathlib import Path

from . import data as D1

RUN = D1.RUN
CACHE2 = RUN / "scratch/m0/cache_v3"
SETTINGS = D1.SETTINGS
SHORT = D1.SHORT
PROTOCOLS = D1.PROTOCOLS
OUTER = [0, 1, 2, 3]
INNER_SEED = 20261125


class LockedEpisodeError(RuntimeError):
    pass


def _disabled(*a, **k):
    raise RuntimeError("screening v3: the full data cache (data.cache) is disabled; use data_v3")


def enter_screening_mode():
    """Disable every v1 path that could read locked data in this process."""
    D1.cache = _disabled
    D1.load_saved = _disabled
    D1.meta = _disabled


@lru_cache(None)
def cache(b):
    with open(CACHE2 / f"{b}.pkl", "rb") as f:
        c = pickle.load(f)
    c["locked"] = frozenset(c["locked_ids"])
    return c


def locked(b):
    return cache(b)["locked"]


def guard(b, ids):
    bad = [i for i in ids if i in locked(b)]
    if bad:
        raise LockedEpisodeError(f"{b}: {len(bad)} locked episode(s) requested, e.g. {bad[:3]}")


def episodes(b, ids):
    guard(b, ids)
    E = cache(b)["episodes"]
    return [E[i] for i in ids]


def embedding(b, key):
    return cache(b)["emb"][key]


def cohort_T_g(b):
    return cache(b)["cohort_T_g_unlocked"]


def n_features(b):
    return cache(b)["n_all"]


def step_limit(b, ids):
    guard(b, ids)
    return int(max(cache(b)["episodes"][i]["length"] for i in ids))


def unit_name(prot, k, j):
    return f"{prot}_{100 + 10 * k + j}"


def parse_unit(u):
    p, n = u.split("_")
    n = int(n) - 100
    return p, n // 10, n % 10


@lru_cache(None)
def outer_dev(b, prot, k):
    """Unlocked episodes of the training part (train + val) of outer fold <prot>_k (fold id lists only)."""
    fx = D1.read_fold(b, f"{prot}_{k}")
    tr = [i for i in fx["train"] + fx["val"] if i not in locked(b)]
    te = set(fx["test"])
    assert not (set(tr) & te)
    return sorted(tr)


@lru_cache(None)
def inner_folds(b, prot, k):
    """{episode id: inner fold j} for the outer fold's development set; and the number of inner folds."""
    ids = outer_dev(b, prot, k)
    E = cache(b)["episodes"]
    rng = random.Random(INNER_SEED + 1000 * (prot == "unseen") + k)
    out = {}
    if prot == "seen":
        strata = {}
        for i in ids:
            strata.setdefault((E[i]["task_id"], E[i]["label"]), []).append(i)
        off = 0
        for key in sorted(strata):
            g = strata[key]
            rng.shuffle(g)
            for n, i in enumerate(g):
                out[i] = (n + off) % 2
            off += len(g)
        return out, 2
    tasks = sorted({E[i]["task_id"] for i in ids})
    rng.shuffle(tasks)
    K = min(2, len(tasks))
    tj = {t: n % K for n, t in enumerate(tasks)}
    for i in ids:
        out[i] = tj[E[i]["task_id"]]
    return out, K


@lru_cache(None)
def folds(b, prot):
    us = []
    for k in OUTER:
        _, K = inner_folds(b, prot, k)
        us += [unit_name(prot, k, j) for j in range(K)]
    return us


@lru_cache(None)
def screening_split(b, unit):
    prot, k, j = parse_unit(unit)
    fj, K = inner_folds(b, prot, k)
    assert j < K
    dev = sorted(i for i, f in fj.items() if f == j)
    fit = sorted(i for i, f in fj.items() if f != j)
    guard(b, dev + fit)
    E = cache(b)["episodes"]
    if prot == "unseen":
        assert not ({E[i]["task_id"] for i in dev} & {E[i]["task_id"] for i in fit})
    return dict(fit=fit, dev=dev, outer=k, inner=j, n_inner=K,
                fit_tasks=sorted({E[i]["task_id"] for i in fit}), dev_tasks=sorted({E[i]["task_id"] for i in dev}))


def halves(b, prot, k, seed=20261126):
    """Halves A / B of the outer fold's development set, stratified by (task, outcome)."""
    ids = outer_dev(b, prot, k)
    E = cache(b)["episodes"]
    task = {i: E[i]["task_id"] for i in ids}
    lab = {i: E[i]["label"] for i in ids}
    return D1._halves(ids, task, lab, seed + 100 * (prot == "unseen") + k)
