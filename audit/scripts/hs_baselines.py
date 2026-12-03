"""D2 (deterministic detectors) + D4a (task identification from the first-call hidden state).

Per fold of experiment C (z-scoring of hidden states: repo fit_norm on ALL steps of the train split, apply_norm):
  cosine_knn    repo lib.methods.cosine_knn.score_episodes(train, eps) (gallery = train successes, k=5; cum-max)
  hs0_logreg    LogisticRegression(C=1.0, max_iter=5000) on normed_hs[0] (first policy call), y = failure;
                score = P(failure), constant over the episode
  hs0_3_logreg  same on the mean of normed_hs[:3] (fewer if the episode is shorter)
  task_prior    train-split failure rate of the task, add-one smoothed (f+1)/(n+2); task absent from train ->
                global train failure rate f/n (unsmoothed); constant over the episode
  stac_cumsum   repo lib.methods.stac.score_episodes(variant="cumsum") = cumsum of probe_features_10[:, 4]
                (METRIC_KEYS[4] == "chunk_mse", asserted; PAPER_FEAT_IDX = [0, 4])
  step_index    t = 1..T
All deterministic -> stored as seed0. Task identification (seen folds only): multinomial LogisticRegression
(C=1.0, max_iter=5000, lbfgs) on normed_hs[0] -> task, trained on the train split, accuracy on test.

Usage: python -B scripts/hs_baselines.py --benchmark B
Output: results/audit_HS/runs/<B>/<fold>/<det>/seed0/{test,val}.{npz,json}, results/audit_HS/taskid_<B>.json
"""
import argparse
import json
import sys
import time
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hs_common as H  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--benchmark", required=True)
a = ap.parse_args()
B = a.benchmark
H.setup_paths(B)
import numpy as np  # noqa: E402
import sklearn  # noqa: E402
from sklearn.exceptions import ConvergenceWarning  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402

from lib import data as data_mod  # noqa: E402
from lib import splits as S  # noqa: E402
from lib.methods import cosine_knn, stac  # noqa: E402

assert data_mod.METRIC_KEYS[stac.CHUNK_MSE_IDX] == "chunk_mse" and stac.CHUNK_MSE_IDX in data_mod.PAPER_FEAT_IDX

index, meta, rep = H.load_benchmark(B)
out = H.HS / "runs" / B
taskid = dict(benchmark=B, sklearn=sklearn.__version__, folds={})
notes = []


def fit_lr(X, y, tag):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always", ConvergenceWarning)
        m = LogisticRegression(C=1.0, max_iter=5000).fit(X, y)
    if any(issubclass(x.category, ConvergenceWarning) for x in w):
        notes.append(f"{tag}: ConvergenceWarning")
    notes.append(f"{tag}: n_iter={int(np.max(m.n_iter_))}")
    return m


def hs_first(eps, k):
    return np.stack([e["normed_hs"][:min(k, e["length"])].mean(0) for e in eps]).astype(np.float64)


t0 = time.time()
for f in H.fold_names(B):
    part, fx = H.build_partition(B, f, index)
    tr = part["train"]
    nm, ns = S.fit_norm(tr, key="raw_hs")
    for g in ["train", "val", "test"]:
        S.apply_norm(part[g], nm, ns, "raw_hs", "normed_hs")
    ytr = np.array([e["label"] for e in tr])
    lr = {k: fit_lr(hs_first(tr, k), ytr, f"{f} hs0_{k}") for k in (1, 3)}
    f_task, n_task = {}, {}
    for e in tr:
        f_task[e["task_id"]] = f_task.get(e["task_id"], 0) + e["label"]
        n_task[e["task_id"]] = n_task.get(e["task_id"], 0) + 1
    glob = float(ytr.mean())
    prior = {t: (f_task[t] + 1) / (n_task[t] + 2) for t in n_task}
    for g in ["test", "val"]:
        eps = part[g]
        const = lambda vals: [np.full(e["length"], v, dtype=np.float64) for e, v in zip(eps, vals)]  # noqa: E731
        det = {
            "cosine_knn": [r["scores"] for r in cosine_knn.score_episodes(tr, eps)],
            "hs0_logreg": const(lr[1].predict_proba(hs_first(eps, 1))[:, 1]),
            "hs0_3_logreg": const(lr[3].predict_proba(hs_first(eps, 3))[:, 1]),
            "task_prior": const([prior.get(e["task_id"], glob) for e in eps]),
            "stac_cumsum": [r["scores"] for r in stac.score_episodes(eps, variant="cumsum")],
            "step_index": [np.arange(1, e["length"] + 1, dtype=np.float64) for e in eps],
        }
        for name, sc in det.items():
            d = out / f / name / "seed0"
            d.mkdir(parents=True, exist_ok=True)
            H.save_scores(d / f"{g}.npz", eps, sc)
    # ---- D4a task identification (seen protocol only) ----
    if f.startswith("seen"):
        ttr = np.array([e["task_id"] for e in tr])
        te = part["test"]
        tte = np.array([e["task_id"] for e in te])
        m = fit_lr(hs_first(tr, 1), ttr, f"{f} taskid")
        pred = m.predict(hs_first(te, 1))
        taskid["folds"][f] = dict(n_test=len(te), n_correct=int((pred == tte).sum()),
                                  acc=float((pred == tte).mean()), n_tasks=len(set(ttr)),
                                  per_task_acc={t: float((pred[tte == t] == t).mean()) for t in sorted(set(tte))})
    print(f"{B} {f} done ({time.time() - t0:.0f}s)", flush=True)

if taskid["folds"]:
    nc = sum(v["n_correct"] for v in taskid["folds"].values())
    nt = sum(v["n_test"] for v in taskid["folds"].values())
    taskid.update(acc_pooled=nc / nt, n_correct=nc, n_test=nt,
                  chance=1 / len({e["task_id"] for e in index.values()}),
                  majority_baseline=max(sum(e["task_id"] == t for e in index.values())
                                        for t in {e["task_id"] for e in index.values()}) / len(index))
taskid["notes"] = notes
(H.HS / f"taskid_{B}.json").write_text(json.dumps(taskid, indent=1) + "\n")
print(json.dumps({k: v for k, v in taskid.items() if k not in ("folds", "notes")}, indent=1))
print("convergence warnings:", [n for n in notes if "Warning" in n])
