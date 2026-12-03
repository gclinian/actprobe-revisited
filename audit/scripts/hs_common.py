"""Shared helpers for experiment D (hidden-state probes under the experiment-C folds).

Episode ids "<task>/loader_row_<i>" are assigned exactly as scripts/cv_common.py::load_benchmark does:
i = row index in the official loader's per-task episode list (lib.data.load_metrics_logs, which for the pi0.5
benchmarks IS lib.data.load_probe_data; lib.data.load_hs_meanpool iterates the same load_probe_data output).
Every episode is checked against results/audit_CV/folds/<B>/folds_meta.json (task, label, length, instruction).
One process = one benchmark (each benchmark has its own package `lib`). Nothing in third_party/ is modified.
"""
import json
import os
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
REPO = RUN / "third_party/actprobe"
FOLDS = RUN / "results/audit_CV/folds"
HS = Path(os.environ.get("AP_HS_ROOT") or RUN / "results/audit_HS")  # [exp-G0J] root switch for the GPU-1 valid trees (default unchanged)
BENCHMARKS = ["pi05_robocasa", "pi05_robocasa_multistage"]
UNSEEN_GROUPS = {"pi05_robocasa": 6, "pi05_robocasa_multistage": 5}
N_SEEN = 5
QS = [0.05, 0.10, 0.15, 0.25, 0.35, 0.50, 0.75, 1.00]


def fold_names(benchmark):
    return [f"seen_{k}" for k in range(N_SEEN)] + [f"unseen_{k}" for k in range(UNSEEN_GROUPS[benchmark])]


def setup_paths(benchmark):
    os.environ.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    for key in ["ACTPROBE_Q_AUC_MODE", "GROOT_ROOT", "PI0_ROOT", "PI05_ROOT", "OPENVLA_LIBERO_ROOT"]:
        os.environ.pop(key, None)
    sys.path[:0] = [str(REPO / "benchmarks" / benchmark / "code"), str(REPO), str(REPO / "scripts")]


def read_meta(benchmark):
    return json.loads((FOLDS / benchmark / "folds_meta.json").read_text())


def read_fold(benchmark, fold):
    return json.loads((FOLDS / benchmark / f"{fold}.json").read_text())


def load_benchmark(benchmark, verify_sha=True):
    """Return (episode_index {audit_id: ep}, meta, report dict). Call setup_paths(benchmark) first.

    ep has the repo keys of load_hs_meanpool (raw (T,10), hidden_states/raw_hs (T,1024), label, task_id, length,
    instruction, episode_id) plus audit_id.
    """
    import importlib.util
    import numpy as np
    from lib import data
    if verify_sha:
        spec = importlib.util.spec_from_file_location("reproduce_table1", REPO / "scripts/reproduce_table1.py")
        runner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runner)
        config = json.loads(runner.CONFIG.read_text())
        setting = config["benchmarks"][benchmark]
        runner.verify_files(setting["data_sha256"])
        cohort = setting["cohort_per_task"]
    eps = data.load_hs_meanpool()
    if verify_sha and {k: len(v) for k, v in eps.items()} != cohort:
        raise ValueError("Loaded cohort differs from the configured release")
    meta = read_meta(benchmark)
    index = {}
    for task, items in eps.items():
        for i, ep in enumerate(items):
            ep["audit_id"] = f"{task}/loader_row_{i}"
            index[ep["audit_id"]] = ep
    # ---- alignment check against experiment C's folds_meta ----
    rep = dict(n_loaded=len(index), n_meta=len(meta["episodes"]), mismatches=[])
    if set(index) != set(meta["episodes"]):
        raise ValueError(f"id sets differ: {len(set(index) ^ set(meta['episodes']))}")
    for aid, ep in index.items():
        m = meta["episodes"][aid]
        T = ep["length"]
        checks = dict(task=(ep["task_id"], m["task"]), label=(int(ep["label"]), int(m["label"])),
                      length=(T, int(m["length"])), instruction=(ep["instruction"], m["emb_key"]))
        for k, (a, b) in checks.items():
            if a != b:
                rep["mismatches"].append((aid, k, a, b))
        if ep["raw_hs"].shape != (T, 1024) or ep["raw"].shape != (T, 10):
            rep["mismatches"].append((aid, "shape", ep["raw_hs"].shape, ep["raw"].shape))
        if not (np.isfinite(ep["raw_hs"]).all() and np.isfinite(ep["raw"]).all()):
            rep["mismatches"].append((aid, "nonfinite", None, None))
    # episode_id is not in folds_meta: check it is unique within task
    by_task = {}
    for ep in index.values():
        by_task.setdefault(ep["task_id"], []).append(ep["episode_id"])
    rep["episode_id_unique_within_task"] = all(len(set(v)) == len(v) for v in by_task.values())
    rep["episode_id_unique_global"] = len({(e["task_id"], e["episode_id"]) for e in index.values()}) == len(index)
    rep["T_g_match"] = all(max(e["length"] for e in index.values() if e["task_id"] == t) == Tg
                           for t, Tg in meta["cohort_T_g"].items())
    if rep["mismatches"] or not rep["T_g_match"]:
        raise ValueError(f"alignment failed: {rep['mismatches'][:5]} T_g_match={rep['T_g_match']}")
    return index, meta, rep


def build_partition(benchmark, fold, index):
    fx = read_fold(benchmark, fold)
    part = {g: [index[i] for i in fx[g]] for g in ["train", "val", "test"]}
    sets = [set(fx[g]) for g in ["train", "val", "test"]]
    assert sum(map(len, sets)) == len(index) and set().union(*sets) == set(index)
    if fold.startswith("unseen"):
        assert not ({e["task_id"] for e in part["test"]} & {e["task_id"] for e in part["train"] + part["val"]})
    return part, fx


def save_scores(path, eps, score_list, extra=None):
    """npz with one array per episode (key = j) + ids json alongside."""
    import numpy as np
    arrs = {f"e{j}": np.asarray(s, dtype=np.float64) for j, s in enumerate(score_list)}
    for k, v in (extra or {}).items():
        arrs.update({f"{k}{j}": np.asarray(s, dtype=np.float64) for j, s in enumerate(v)})
    np.savez_compressed(path, **arrs)
    ids = [dict(audit_id=e["audit_id"], task_id=e["task_id"], label=int(e["label"]), length=int(e["length"]))
           for e in eps]
    Path(str(path).replace(".npz", ".json")).write_text(json.dumps(ids) + "\n")
    for s, e in zip(score_list, eps):
        assert len(s) == e["length"], (e["audit_id"], len(s), e["length"])
