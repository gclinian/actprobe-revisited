"""[exp-A] Shared paths / helpers for the replicate analysis (scripts/rep_*.py, driver scripts/rep_pipeline.sh).

Exact-replicate set E of a LIBERO-10 (task, init): noise seeds {0, 2, 3, 4, 5} (campaign 1 seed 0 + campaign 2 seeds
2-5 = identical scene, only the policy noise differs) plus seed 1 where results/own/twin_pairs.csv has exact_twin = 1
(the five LIVING_ROOM tasks; no movable fixtures). Seed 1 of the other tasks (4 KITCHEN + STUDY_SCENE1) is the
"fixture-shifted" replicate (same LIBERO init state, re-drawn fixture placement).
Only FINISHED episodes are used (records in episodes.jsonl, read via apdata.common.read_records).
"""
from __future__ import annotations

import csv
import json
import os
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
CAMP = {1: RUN / "data/smolvla_nominal/campaign1", 2: RUN / "data/smolvla_nominal/campaign2"}
OUT = RUN / "results/rep"
CACHE = OUT / "feat_cache"
BENCH = "libero_10"
EXACT_SEEDS = [0, 2, 3, 4, 5]     # order used by the A6 start gate
ALL_SEEDS = [0, 1, 2, 3, 4, 5]
REPLAN = 10
N_BOOT = 2000


def group_id(task: str, init: int) -> str:
    return f"{task}|init{int(init)}"


def twin_table() -> dict:
    """{(task, init): dict(exact_twin, fixture_disp_max_m, object_disp_max_m_first_step)} for libero_10."""
    out = {}
    with open(RUN / "results/own/twin_pairs.csv") as fh:
        for r in csv.DictReader(fh):
            if r["suite"] != BENCH:
                continue
            out[(r["task"], int(r["init"]))] = dict(exact_twin=bool(int(r["exact_twin"])),
                                                     fixture_disp_max_m=float(r["fixture_disp_max_m"]),
                                                     object_disp_max_m_first_step=float(r["object_disp_max_m_first_step"]))
    return out


def in_E(seed: int, exact_twin: bool) -> bool:
    return seed in EXACT_SEEDS or (seed == 1 and exact_twin)


def auc(pos, neg):
    pos = np.asarray(pos, float)
    neg = np.asarray(neg, float)
    if not len(pos) or not len(neg):
        return np.nan
    return ((pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()) / (len(pos) * len(neg))


def ci(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    if not len(v):
        return (np.nan, np.nan)
    return (float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5)))


def boot_weights(groups_task, n_boot, seed):
    """Bootstrap weight matrices over units (e.g. initial states) that belong to tasks.
    groups_task: array (G,) task index of every unit. Returns dict
      'init': (B, G) multinomial counts, units resampled with replacement WITHIN their task (task mix fixed),
      'task': (B, G) weights = multiplicity of the unit's task when tasks are resampled with replacement."""
    rng = np.random.default_rng(seed)
    gt = np.asarray(groups_task)
    G = len(gt)
    W = np.zeros((n_boot, G))
    for t in np.unique(gt):
        idx = np.flatnonzero(gt == t)
        W[:, idx] = rng.multinomial(len(idx), np.full(len(idx), 1 / len(idx)), size=n_boot)
    tasks = np.unique(gt)
    mt = rng.multinomial(len(tasks), np.full(len(tasks), 1 / len(tasks)), size=n_boot).astype(float)
    tix = {t: i for i, t in enumerate(tasks)}
    WT = mt[:, [tix[t] for t in gt]]
    return {"init": W, "task": WT}


def fmt_table(rows, header):
    s = "| " + " | ".join(str(h) for h in header) + " |\n|" + "---|" * len(header) + "\n"
    for r in rows:
        s += "| " + " | ".join(str(x) for x in r) + " |\n"
    return s


def short_task(t: str) -> str:
    s = t.split("/", 1)[-1]
    return s[:48]


def atomic_write_text(path: Path, text: str):
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text)
    os.replace(tmp, path)


def load_json_lines(p: Path):
    out = []
    with open(p) as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out
