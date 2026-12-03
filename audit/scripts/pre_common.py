"""[exp-C4] Shared paths / helpers for the pre-execution predictors (scripts/pre_*.py, driver scripts/pre_pipeline.sh).

Pre-execution = everything known before the first action of an episode is executed:
  scene at the first policy call (object poses, fixture poses, gripper start pose = proprio state fed to the first call),
  the goal predicates of the task (meta_json['goal'], parsed from names only), and the policy's FIRST call
  (prefix hidden state `emb[0, 0, :3]`, the six first-call action chunks `chunks_env[0]`).
Units of the cross-validation are initial states (task, init). Outputs go to results/pre/ only.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
CAMP = {1: RUN / "data/smolvla_nominal/campaign1", 2: RUN / "data/smolvla_nominal/campaign2"}
OUT = RUN / "results/pre"
CACHE = OUT / "feat_cache"
REP = RUN / "results/rep"
N_FOLD = 5
N_INNER = 4
FOLD_SEEDS = [0, 1, 2, 3, 4]
N_BOOT = 2000
BUDGETS = [0.10, 0.05]
STEP_LIMIT_CALLS = 50   # every failure runs to the step limit (asserted by rep_dataset.py for LIBERO-10)


def group_id(task: str, init: int) -> str:
    return f"{task}|init{int(init)}"


def atomic_write_text(path, text):
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text)
    os.replace(tmp, path)


def short_task(t: str, n=44) -> str:
    return t.split("/", 1)[-1][:n]


def fmt_table(rows, header):
    s = "| " + " | ".join(str(h) for h in header) + " |\n|" + "---|" * len(header) + "\n"
    for r in rows:
        s += "| " + " | ".join(str(x) for x in r) + " |\n"
    return s


def ci(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    if not len(v):
        return (np.nan, np.nan)
    return (float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5)))


def quat_wxyz_to_R(q):
    w, x, y, z = [float(a) for a in q]
    n = np.sqrt(w * w + x * x + y * y + z * z)
    if n == 0:
        return np.eye(3)
    w, x, y, z = w / n, x / n, y / n, z / n
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def axisangle_to_R(a):
    a = np.asarray(a, float)
    th = float(np.linalg.norm(a))
    if th < 1e-12:
        return np.eye(3)
    k = a / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K


def heading_tilt(R):
    """(sin, cos) of the heading of the body x axis in the xy plane, and the z component of the body z axis."""
    h = np.arctan2(R[1, 0], R[0, 0])
    return np.sin(h), np.cos(h), R[2, 2]
