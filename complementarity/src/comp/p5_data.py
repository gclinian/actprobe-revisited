"""Second policy (pi0.5 on LIBERO-10): episode table, paths, folds and same-scene pairs for the X3 replication.

EXPLORATORY (phase 2; addendum section C and its change-log entry 2). Nothing here reads or produces a monitor score.

Data: the 1,500 finished pi0.5 episodes of parts 1-3 (data/pi05_nominal/campaign6_valid under ACTPROBE_AUDIT_ROOT,
read-only): 10 tasks x 50 initial states x noise seeds 0, 1, 2, every replicate on the scene of the SmolVLA seed-0
episode of the same (task, init) (docs/experiments/08_second_policy/inventory.md). pi0.5 replans every 5 env steps
(call_t = 0, 5, 10, ...), SmolVLA every 10.

Conventions shared with the SmolVLA RQ3 data (comp.rq3_data), so that comp.rq3_train and comp.pairs work unchanged:
  task_id   index into tasks = sorted task strings (= comp.pairs.cells()[2] = the SmolVLA dataset's `tasks`); NOT the
            task_id field of the pi0.5 episodes.jsonl (LIBERO order). Both are stored (task_id, task_id_libero).
  cell_id   index of (task string, init) into comp.pairs.cells()[0]: the phase-1 bootstrap weights apply as they are.
  fold      the SmolVLA test fold of the same scene (comp.data.folds(); every SmolVLA scene lies in one fold). No pi0.5
            outcome is used for the split.
  in_E      1 for every pi0.5 episode (all replicates of a scene start from the identical simulator state).
  keys      the pi0.5 keys "<task>|seed<s>|init<i>": the SAME strings as SmolVLA keys of other episodes. Never mix score
            files or tables of the two policies.

Files (all under $COMP_WORK/pi05; nothing is written anywhere else):
  frames/<stem>.npz                 images of calls 0..min(n_calls, 50)-1 (scripts/p5_render.py)
  feats/dinov3_vitb16/<stem>.npz    frozen DINOv3 features of those images (scripts/extract_features.py)
  rq3/dataset.npz, rq3/vis_dinov3_vitb16.npy   the RQ3 inputs (scripts/p5_build_dataset.py), T = 50 calls
Cutoffs (calls): aligned c' = 2c (26, 50: same env-step budget as SmolVLA c = 13, 25); sensitivity c' = 2c - 1 (25, 49).
"""
from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

REPLAN = 5                  # env steps between pi0.5 policy calls
REPLAN_SMOL = 10
T_MAX = 50                  # calls stored per episode (largest aligned cutoff c' = 50)
CUTOFFS_ALIGNED = (26, 50)  # c' = 2c for SmolVLA c = 13 (main) and 25
CUTOFFS_SENS = (25, 49)     # c' = 2c - 1 (sensitivity of the alignment)
CUTOFFS = CUTOFFS_ALIGNED + CUTOFFS_SENS
SMOL_OF = {26: 13, 50: 25, 25: 13, 49: 25}
N_EPISODES, N_FAIL, N_SUCCESS = 1500, 141, 1359
FEAT_TAG = "dinov3_vitb16"
# inventory counts (docs/experiments/08_second_policy/inventory.md; inventory.json pi05_pairs): pairs, scenes, tasks
EXPECTED_PAIRS = {26: (158, 79, 10), 50: (127, 69, 9), 25: (158, 79, 10), 49: (129, 70, 9)}


def audit_root() -> Path:
    return Path(os.environ["ACTPROBE_AUDIT_ROOT"])


def campaign_dir() -> Path:
    return audit_root() / "data/pi05_nominal/campaign6_valid"


def root() -> Path:
    return Path(os.environ["COMP_WORK"]) / "pi05"


def frames_dir() -> Path:
    return root() / "frames"


def feats_dir(tag: str = FEAT_TAG) -> Path:
    return root() / "feats" / tag


def rq3_root() -> Path:
    return root() / "rq3"


def dataset_path() -> Path:
    return rq3_root() / "dataset.npz"


def vis_path(tag: str = FEAT_TAG) -> Path:
    return rq3_root() / f"vis_{tag}.npy"


def episode_stem(key: str) -> str:
    return key.replace("/", "__").replace("|", "__")


def read_jsonl(p: Path) -> list[dict]:
    out = []
    if p.exists():
        for line in open(p):
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    return out


@lru_cache(maxsize=1)
def episodes() -> pd.DataFrame:
    """The 1,500 pi0.5 LIBERO-10 episodes, sorted by (task string, init, seed): key, stem, path, task, task_id (sorted
    task order), task_id_libero, init, seed, success, fail, T, n_calls, cell_id, fold, in_E."""
    from comp import data as CD
    from comp import pairs as CP

    recs = [r for r in read_jsonl(campaign_dir() / "episodes.jsonl") if r.get("bench") == "libero_10"]
    assert len(recs) == N_EPISODES and len({r["key"] for r in recs}) == N_EPISODES, len(recs)
    assert not any(r.get("error") for r in recs)
    cl, _, tasks = CP.cells()
    cix = {c: i for i, c in enumerate(cl)}
    tix = {t: i for i, t in enumerate(tasks)}
    # fold of every SmolVLA scene (constant within a scene; checked)
    se = CD.episodes()
    fo = CD.folds()
    cell_fold = {}
    for k, cell in zip(se.key, se.cell):
        f = int(fo[k].split("_")[1])
        assert cell_fold.setdefault(cell, f) == f, cell
    rows = []
    for r in recs:
        cell = (r["task"], int(r["init"]))
        stem = Path(r["file"]).name[:-4]
        assert stem == episode_stem(r["key"]), (stem, r["key"])
        assert r["key"] == f"{r['task']}|seed{int(r['seed'])}|init{int(r['init'])}", r["key"]
        rows.append(dict(key=r["key"], stem=stem, path=str(campaign_dir() / r["file"]), task=r["task"],
                         task_id=tix[r["task"]], task_id_libero=int(r["task_id"]), init=int(r["init"]),
                         seed=int(r["seed"]), success=int(bool(r["success"])), fail=int(not r["success"]),
                         T=int(r["T"]), n_calls=int(r["n_calls"]), cell_id=cix[cell], fold=cell_fold[cell], in_E=1))
    df = pd.DataFrame(rows).sort_values(["task", "init", "seed"]).reset_index(drop=True)
    assert int(df.fail.sum()) == N_FAIL and int(df.success.sum()) == N_SUCCESS
    return df


# ----------------------------------------------------------------------------------------------------------------
# same-scene pairs as comp.pairs.PairSet (gi = cell index into comp.pairs.cells(): bootstrap() applies unchanged)
@lru_cache(maxsize=1)
def all_pairs():
    """Every (failed, successful) pair of replicates inside one scene, before the cutoff filter. Order as
    comp.pairs.all_pairs: cells in cells() order, failing then successful episodes in episodes() row order."""
    from comp.pairs import PairSet

    e = episodes()
    rows = []
    for gi, g in e.groupby("cell_id", sort=True):
        F = g[g.fail == 1]
        S = g[g.fail == 0]
        for f in F.itertuples():
            for s in S.itertuples():
                rows.append((f.key, s.key, int(gi), f.task, int(f.init), int(f.n_calls), int(s.n_calls)))
    a = list(zip(*rows))
    return PairSet(0, np.array(a[0], dtype=object), np.array(a[1], dtype=object), np.array(a[2], int),
                   np.array(a[3], dtype=object), np.array(a[4], int), np.array(a[5], int), np.array(a[6], int))


@lru_cache(maxsize=16)
def build_pairs(c: int):
    """Same-scene pairs at cutoff c (pi0.5 calls): successful episode still running at c (n_calls >= c)."""
    from comp.pairs import PairSet

    P = all_pairs()
    Q = P.subset(P.Ls >= c)
    return PairSet(c, Q.f_key, Q.s_key, Q.gi, Q.task, Q.init, Q.Lf, Q.Ls)


def common_pairs(*cutoffs: int):
    """Pairs present at every given cutoff (c attribute = the largest)."""
    from comp.pairs import PairSet

    c = max(cutoffs)
    keep = set.intersection(*[set(zip(build_pairs(x).f_key, build_pairs(x).s_key)) for x in cutoffs])
    P = all_pairs()
    Q = P.subset(np.array([(f, s) in keep for f, s in zip(P.f_key, P.s_key)]))
    return PairSet(c, Q.f_key, Q.s_key, Q.gi, Q.task, Q.init, Q.Lf, Q.Ls)


def episode_frame() -> pd.DataFrame:
    """The 1,500 episodes in the layout of comp.pairing.real_episode_frame() (key, g, task, fold, fail, n_calls, in_E),
    for comp.pairing.build_pair_table(episode_frame(), c, n_scenes_total=500): within-, cross-scene and same-task pairs
    of addendum A2 on pi0.5 (its within-scene subset equals build_pairs(c); checked by p5_selftest.py pairs)."""
    e = episodes()
    return pd.DataFrame(dict(key=e.key.astype(str), g=e.cell_id.astype(int), task=e.task.astype(str),
                             fold=e.fold.astype(int), fail=e.fail.astype(int), n_calls=e.n_calls.astype(int),
                             in_E=e.in_E.astype(int)))


# ----------------------------------------------------------------------------------------------------------------
def load_data(vis: bool = True, mmap_vis: bool = True):
    """The pi0.5 RQ3 data as a comp.rq3_data.Data object (T = 50 calls)."""
    from comp import rq3_data as RD

    return RD.load_dataset(dataset_path(), vis_path() if vis else None, mmap_vis=mmap_vis)
