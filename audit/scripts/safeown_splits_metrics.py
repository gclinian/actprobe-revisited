"""G3: replicate SAFE's seen/unseen task split and train/val_seen rollout split (seeds 0,1,2) on a
reduced SAFE rollout set, and compute trivial-score AUROCs under SAFE's metric conventions.

Reads <data_dir>/meta.jsonl (one line per rollout, in SAFE's load order = natsorted env_records).
Replicates (third_party/SAFE @ b8e31df):
  train.py:50,81           seed_everything(seed) right before split_rollouts
  data/pizero_fast.py:234  split_rollouts -> data/openvla.py:162 (data_path_unseen is None)
  data/openvla.py:164-170  task_ids = list(set(task_ids)); n_unseen = round(0.3*n); np.random.shuffle; seen = first n_seen
  data/utils.py:154-160    per seen task (in shuffled order): torch.randperm(n_task); first int(0.6*n_task) -> train
  data/utils.py:257-270    task_min_step = min #policy calls over ALL rollouts of the task
  utils/metrics.py:171-198 falert_early_roc_auc: pooled over split, score = max(s[:task_min_step]); this is the
                           metric scripts/get_wandb_metrics.py:198 reports (METRIC_MAP v2)
  utils/metrics.py:50-76   roc_auc tq{q}: score = s[round((task_min_step-1)*q)], q in EVAL_TIME_QUANTILES
Usage: python -I safeown_splits_metrics.py <data_dir> <out_json> [unseen_ratio seen_train_ratio]
"""
import json, os, random, sys
from collections import defaultdict, Counter

import numpy as np
import torch
from sklearn.metrics import roc_curve, auc


def seed_everything(seed):  # utils/random.py
    os.environ["PYTHONHASHSEED"] = str(seed)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def safe_auc(labels_fail, scores):
    """Same as SAFE: sklearn roc_curve + auc, label 1 = failure."""
    if len(set(labels_fail)) < 2:
        return float("nan")
    fpr, tpr, _ = roc_curve(labels_fail, scores)
    return float(auc(fpr, tpr))


def split(rollouts, seed, unseen_ratio, seen_train_ratio):
    seed_everything(seed)
    task_ids = list(set([r["task_id"] for r in rollouts]))
    n_unseen = round(unseen_ratio * len(task_ids))
    n_seen = len(task_ids) - n_unseen
    np.random.shuffle(task_ids)
    seen, unseen = task_ids[:n_seen], task_ids[n_seen:]
    seen_r = [r for r in rollouts if r["task_id"] in seen]
    train, val_seen = [], []
    for t in seen:
        tr = [r for r in seen_r if r["task_id"] == t]
        perm = torch.randperm(len(tr))
        n_train = int(seen_train_ratio * len(tr))
        train += [tr[i] for i in perm[:n_train]]
        val_seen += [tr[i] for i in perm[n_train:]]
    val_unseen = [r for r in rollouts if r["task_id"] in unseen]
    return [int(x) for x in seen], [int(x) for x in unseen], train, val_seen, val_unseen


def main():
    data_dir, out_json = sys.argv[1], sys.argv[2]
    unseen_ratio = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
    seen_train_ratio = float(sys.argv[4]) if len(sys.argv) > 4 else 0.6
    rollouts = [json.loads(l) for l in open(os.path.join(data_dir, "meta.jsonl"))]
    for i, r in enumerate(rollouts):
        r["_i"] = i
    # task_min_step over all rollouts of a task (#policy calls = hidden_states.shape[0])
    tms = {}
    for r in rollouts:
        tms[r["task_id"]] = min(tms.get(r["task_id"], 10 ** 9), r["n_calls"])
    all_fail_rate = {t: np.mean([1 - r["episode_success"] for r in rollouts if r["task_id"] == t]) for t in tms}
    quantiles = [0.25, 0.5, 0.75, 1.0]
    res = {"task_min_step": {int(k): int(v) for k, v in tms.items()},
           "unseen_ratio": unseen_ratio, "seen_train_ratio": seen_train_ratio, "seeds": {}}
    for seed in [0, 1, 2]:
        seen, unseen, train, vs, vu = split(rollouts, seed, unseen_ratio, seen_train_ratio)
        d = {"seen_tasks": seen, "unseen_tasks": unseen,
             "n_train": len(train), "n_val_seen": len(vs), "n_val_unseen": len(vu),
             "train_fail": sum(1 - r["episode_success"] for r in train),
             "val_seen_fail": sum(1 - r["episode_success"] for r in vs),
             "val_unseen_fail": sum(1 - r["episode_success"] for r in vu),
             "val_seen_idx": [r["_i"] for r in vs], "train_idx": [r["_i"] for r in train]}
        train_fr = defaultdict(list)
        for r in train:
            train_fr[r["task_id"]].append(1 - r["episode_success"])
        train_fr = {t: float(np.mean(v)) for t, v in train_fr.items()}
        for name, split_r in [("val_seen", vs), ("val_unseen", vu)]:
            lab = [1 - r["episode_success"] for r in split_r]
            m = {}
            if name == "val_seen":
                m["task_prior_train"] = safe_auc(lab, [train_fr[r["task_id"]] for r in split_r])
            ev_fr = defaultdict(list)
            for r in split_r:
                ev_fr[r["task_id"]].append(1 - r["episode_success"])
            ev_fr = {t: np.mean(v) for t, v in ev_fr.items()}
            m["oracle_task_rate_evalsplit"] = safe_auc(lab, [ev_fr[r["task_id"]] for r in split_r])
            m["oracle_task_rate_all50"] = safe_auc(lab, [all_fail_rate[r["task_id"]] for r in split_r])
            # pairs
            nf = sum(lab); ns = len(lab) - nf
            within = 0
            for t in ev_fr:
                ft = sum(1 - r["episode_success"] for r in split_r if r["task_id"] == t)
                st = sum(r["episode_success"] for r in split_r if r["task_id"] == t)
                within += ft * st
            m["n_fail"], m["n_success"], m["n_pairs"] = int(nf), int(ns), int(nf * ns)
            m["n_pairs_within_task"] = int(within)
            m["share_pairs_within_task"] = within / (nf * ns) if nf * ns else float("nan")
            # step-count score s_t = t (0-based call index), SAFE conventions
            scores_full = [np.arange(r["n_calls"], dtype=float) for r in split_r]
            m["stepcount_falert_early"] = safe_auc(lab, [s[:tms[r["task_id"]]].max() for s, r in zip(scores_full, split_r)])
            m["stepcount_falert_end"] = safe_auc(lab, [s[:r["n_calls"]].max() for s, r in zip(scores_full, split_r)])
            for q in quantiles:
                m[f"stepcount_tq{q}"] = safe_auc(lab, [s[round((tms[r['task_id']] - 1) * q)] for s, r in zip(scores_full, split_r)])
            # rollout length itself (not available online before the end; leakage reference)
            m["length_full"] = safe_auc(lab, [r["n_calls"] for r in split_r])
            d[name] = m
        res["seeds"][seed] = d
    # mean / sd across seeds
    summ = {}
    for name in ["val_seen", "val_unseen"]:
        keys = res["seeds"][0][name].keys()
        summ[name] = {k: (float(np.mean([res["seeds"][s][name][k] for s in [0, 1, 2]])),
                          float(np.std([res["seeds"][s][name][k] for s in [0, 1, 2]], ddof=1)))
                      for k in keys}
    res["summary_mean_sd"] = summ
    json.dump(res, open(out_json, "w"), indent=1)
    for s in [0, 1, 2]:
        d = res["seeds"][s]
        print(f"seed {s}: seen {d['seen_tasks']} unseen {d['unseen_tasks']} train {d['n_train']} ({d['train_fail']} fail) "
              f"val_seen {d['n_val_seen']} ({d['val_seen_fail']} fail) val_unseen {d['n_val_unseen']} ({d['val_unseen_fail']} fail)")
        for name in ["val_seen", "val_unseen"]:
            print("  ", name, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in d[name].items()})
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
