"""[exp-an] Load a feature set through the OFFICIAL loader (benchmarks/pi0_libero/code/lib/data.py).

The only patch is the data path constant `lib.data.DATA` (pointed at $RUN/data/an/features/<tag>), so the official
`load_metrics_logs()` (incl. its "< 5 calls -> skip" rule and label = 1 - success) and `load_task_embeddings()` are
used unchanged; `actprobe.subset_2feat` then selects PAPER_FEAT_IDX = [action_norm, chunk_mse] as in
scripts/reproduce_table1.py. Episode ids follow reproduce_table1.py: audit_id = "<task>/loader_row_<index>".
Extra per-episode fields (key, init, seed, source, group = "<task>|init<init>") are read from the same jsonl rows.
"""
from __future__ import annotations

import sys

import numpy as np

from wm_an import common as C


def official_lib():
    if str(C.OFFICIAL_CODE) not in sys.path:
        sys.path[:0] = [str(C.OFFICIAL_CODE), str(C.REPO), str(C.REPO / "scripts")]
    from lib import data as D
    from lib.methods import actprobe as A
    return D, A


def load_cohort(tag, seeds=None):
    """List of episodes (official dict format + extras), task order task_0..task_9, file order within a task.
    seeds: optional iterable of noise seeds to keep (protocol A of multi-seed sets uses seeds=[0]); audit_ids are
    assigned AFTER this filter so that a filtered cohort is indexed like a fresh official load of it."""
    D, A = official_lib()
    old = D.DATA
    D.DATA = C.feature_dir(tag)
    try:
        eps = D.load_metrics_logs()
    finally:
        D.DATA = old
    out = []
    for task in sorted(eps, key=lambda t: int(t.split("_")[1])):
        rows = [r for r in C.read_jsonl(C.feature_dir(tag) / "metrics_logs" / f"{task}.jsonl") if len(r["steps"]) >= 5]
        assert len(rows) == len(eps[task]), task
        sub = A.subset_2feat({task: eps[task]})[task]
        keep = []
        for e, r in zip(sub, rows):
            assert e["episode_id"] == r["episode_id"] and e["length"] == r["length"] and e["label"] == int(not r["success"])
            if seeds is not None and int(r["seed"]) not in seeds:
                continue
            e = dict(e)
            del e["raw10"]
            e.update(key=r["key"], init=int(r["init"]), seed=int(r["seed"]), source=r["source"],
                     group=f"{task}|init{int(r['init'])}", length_env=int(r.get("length_env", -1)))
            keep.append(e)
        for i, e in enumerate(keep):
            e["audit_id"] = f"{task}/loader_row_{i}"
        out.extend(keep)
    return out


def by_task(eps):
    d = {}
    for e in eps:
        d.setdefault(e["task_id"], []).append(e)
    return d


def embeddings(tag):
    D, _ = official_lib()
    old = D.DATA
    D.DATA = C.feature_dir(tag)
    try:
        emb = D.load_task_embeddings()
    finally:
        D.DATA = old
    D2 = D.load_task_embeddings()
    assert set(emb) == set(D2) and all(np.array_equal(emb[k], D2[k]) for k in emb), "embedding copy differs"
    return emb
