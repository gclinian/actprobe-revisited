"""[exp-E2] Inner cross-fitting trainings of SAFE's own models INSIDE SAFE's train split (no test rollout is used).

For SAFE seed s and protocol p the stack's inner folds over the train split (in SAFE's order) are exactly those of
src/method/variants/v2.StackShrunk.fit: seen -> strat_folds(train, 3, 8000 + s) ((task, outcome)-stratified);
unseen -> nested_split(ctx, train, 3, 8000 + s) (task-disjoint, 7 train tasks -> 3 groups). For each fold kk SAFE's
training script (scripts/safeown_safe_train.py, SAFE's train.py main loop, unchanged hyper-parameters) is run with
--split_override: train = the other two folds, val_seen = val_unseen = fold kk (evaluation only; SAFE's loop has no
model selection, it trains a fixed number of epochs; val_unseen is needed by SAFE's CP code and is a duplicate).
The saved fold-kk scores are the out-of-fold member scores. The full-train member is the round-4 run itself.
Models: safe_lstm, safe_mlp, mahala (configs in src/method_safe/saved.TRAIN_ARGS).
Usage: python -B scripts/e2_inner_jobs.py   -> scratch/e2/inner/splits/*.json, scratch/e2/inner/jobs.json"""
import json
import os
import sys

os.environ["CUDA_VISIBLE_DEVICES"] = ""
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from method_safe import members as MB  # noqa: E402
from method_safe import data as D, saved as S  # noqa: E402

R = D.RUN
SPLD = R / "scratch/e2/inner/splits"
SPLD.mkdir(parents=True, exist_ok=True)
jobs = []
index = {}
for s in D.SEEDS:
    for prot in ["seen", "unseen"]:
        fe = D.fit_eps(s)
        folds = MB.inner_folds(s, prot, fe)
        for kk in range(int(folds.max()) + 1):
            tr = [e["idx"] for e, f in zip(fe, folds) if f != kk]
            ho = [e["idx"] for e, f in zip(fe, folds) if f == kk]
            name = f"s{s}_{prot}_f{kk}"
            p = SPLD / f"{name}.json"
            json.dump({str(s): {"train": tr, "val_seen": ho, "val_unseen": ho}}, open(p, "w"))
            index[name] = dict(seed=s, protocol=prot, fold=kk, n_train=len(tr), n_holdout=len(ho),
                               holdout_tasks=sorted({D.episodes()[i]["task_id"] for i in ho}))
            for model in ["mahala", "safe_lstm", "safe_mlp"]:
                jobs.append(dict(name=f"{model}_{name}", model=model, seed=s,
                                 args=S.TRAIN_ARGS[model] + ["--seeds", str(s), "--split_override", str(p)],
                                 out=str(R / "results/method_safe/inner" / model / name)))
order = {"mahala": 0, "safe_lstm": 1, "safe_mlp": 2}
jobs.sort(key=lambda j: order[j["model"]])
json.dump(jobs, open(R / "scratch/e2/inner/jobs.json", "w"), indent=1)
json.dump(index, open(R / "scratch/e2/inner/folds_index.json", "w"), indent=1)
print(len(jobs), "jobs")
for k, v in index.items():
    print(k, v)
