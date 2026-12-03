"""Shared helpers for experiment C (cross-validated multi-seed audit).

Data loading is the same sequence of steps / checks as
third_party/actprobe/scripts/reproduce_table1.py::worker and scripts/audit_train.py (round 1):
load_metrics_logs -> audit_id "<task>/loader_row_<i>" -> (OpenVLA) subsample_50eps(seed=42) ->
cohort check against configs/table1.json -> embeddings -> subset_2feat -> feature/embedding checks.
One process = one benchmark (each benchmark has its own package `lib`).
"""
import json
import os
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
REPO = RUN / "third_party/actprobe"
CV = Path(os.environ.get("AP_CV_ROOT") or RUN / "results/audit_CV")  # [exp-G0J] root switch for the GPU-1 valid trees (default unchanged)
FOLDS = CV / "folds"
BENCHMARKS = ["pi0_libero", "openvla_libero", "groot_robocasa", "pi05_robocasa", "pi05_robocasa_multistage"]
# number of unseen groups (every task held out exactly once)
UNSEEN_GROUPS = {"pi0_libero": 5, "openvla_libero": 5, "groot_robocasa": 6, "pi05_robocasa": 6,
                 "pi05_robocasa_multistage": 5}
N_SEEN = 5


def fold_names(benchmark):
    return [f"seen_{k}" for k in range(N_SEEN)] + [f"unseen_{k}" for k in range(UNSEEN_GROUPS[benchmark])]


def emb_key_name(benchmark):
    return "instruction" if benchmark.startswith("pi05_") else "task_id"


def setup_paths(benchmark):
    os.environ.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    for key in ["ACTPROBE_Q_AUC_MODE", "GROOT_ROOT", "PI0_ROOT", "PI05_ROOT", "OPENVLA_LIBERO_ROOT"]:
        os.environ.pop(key, None)
    sys.path[:0] = [str(REPO / "benchmarks" / benchmark / "code"), str(REPO), str(REPO / "scripts")]


def load_benchmark(benchmark):
    """Return (episodes dict[task -> list[ep]], embeddings, episode_index, EMB_KEY fn). setup_paths first."""
    import importlib.util
    import numpy as np
    spec = importlib.util.spec_from_file_location("reproduce_table1", REPO / "scripts/reproduce_table1.py")
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    from lib import data
    from lib.methods import actprobe
    config = json.loads(runner.CONFIG.read_text())
    setting = config["benchmarks"][benchmark]
    runner.verify_files(setting["data_sha256"])
    episodes = data.load_metrics_logs()
    for task, items in episodes.items():
        for index, ep in enumerate(items):
            ep["audit_id"] = f"{task}/loader_row_{index}"
    if benchmark == "openvla_libero":
        episodes = data.subsample_50eps(episodes, seed=42)
    if {k: len(v) for k, v in episodes.items()} != setting["cohort_per_task"]:
        raise ValueError("Loaded cohort differs from the configured release")
    embeddings = data.load_qwen3_embeddings() if benchmark.startswith("pi05_") else data.load_task_embeddings()
    episodes = actprobe.subset_2feat(episodes)
    EMB_KEY = (lambda ep: ep["instruction"]) if benchmark.startswith("pi05_") else (lambda ep: ep["task_id"])
    for task, items in episodes.items():
        for ep in items:
            assert ep["task_id"] == task, (task, ep["task_id"])
            if ep["length"] != len(ep["raw"]) or ep["raw"].shape[1] != 2:
                raise ValueError(f"Bad feature dimensions: {ep['audit_id']}")
            if not np.isfinite(ep["raw"]).all() or EMB_KEY(ep) not in embeddings:
                raise ValueError(f"Bad features or missing embedding: {ep['audit_id']}")
            if np.asarray(embeddings[EMB_KEY(ep)]).shape != (1024,):
                raise ValueError("Bad embedding")
    episode_index = {e["audit_id"]: e for items in episodes.values() for e in items}
    assert len(episode_index) == sum(map(len, episodes.values()))
    return episodes, embeddings, episode_index, EMB_KEY, setting


def read_fold(benchmark, fold):
    return json.loads((FOLDS / benchmark / f"{fold}.json").read_text())


def read_meta(benchmark):
    return json.loads((FOLDS / benchmark / "folds_meta.json").read_text())


def build_partition(benchmark, fold, episode_index):
    fx = read_fold(benchmark, fold)
    part = {g: [episode_index[i] for i in fx[g]] for g in ["train", "val", "test"]}
    sets = [set(fx[g]) for g in ["train", "val", "test"]]
    assert sum(map(len, sets)) == len(episode_index) and set().union(*sets) == set(episode_index)
    if fold.startswith("unseen"):
        assert not ({e["task_id"] for e in part["test"]} & {e["task_id"] for e in part["train"] + part["val"]})
    return part, fx
