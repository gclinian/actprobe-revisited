"""Training-free / lookup references with every rollout tested once (as in our own audits):
seen: 5-fold over all 500 rollouts (random folds, 3 repetitions), task-prior = failure rate of the task in the 4
training folds; pooled AUROC over all 500 out-of-fold scores with SAFE's falert_early metric.
STAC-Single and the step index need no training: evaluated once on all 500 rollouts (pooled and same-task).
Usage: python -I -B safeown_g3_cv.py <data_dir> <out_json>"""
import json, os, sys
import numpy as np, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeown_safeimport import load_meta_rollouts, safe_falert, compute_stac_metrics_single  # noqa
from safeown_g4_analyze_lib import within_auc  # noqa

d, out = sys.argv[1], sys.argv[2]
meta, rolls = load_meta_rollouts(d)
lab = np.array([1 - r.episode_success for r in rolls]); task = np.array([r.task_id for r in rolls])
res = {"task_prior_5fold": []}
for rep in range(3):
    rng = np.random.default_rng(rep); fold = rng.permutation(len(rolls)) % 5
    sc = np.zeros(len(rolls))
    for k in range(5):
        tr = fold != k
        for t in range(10):
            sc[(fold == k) & (task == t)] = lab[tr & (task == t)].mean()
    lg = safe_falert({"all": rolls}, {"all": [np.full(len(r.hidden_states), s) for r, s in zip(rolls, sc)]}, "p")
    res["task_prior_5fold"].append(lg["falert_early_roc_auc/p_all"])
stac = []
for m in meta:
    a = torch.from_numpy(np.load(os.path.join(d, "rollouts", f"r{m['idx']:04d}.npz"))["actions"].astype(np.float32))
    stac.append(compute_stac_metrics_single(a, m["replan_steps"]).numpy())
lg = safe_falert({"all": rolls}, {"all": stac}, "s")
cutv = np.array([s[:r.task_min_step].max() for s, r in zip(stac, rolls)])
res["stac_all500_falert_early"] = lg["falert_early_roc_auc/s_all"]
res["stac_all500_within"] = within_auc(cutv, lab, task)
stepv = np.array([r.task_min_step - 1 for r in rolls], float)
res["step_index_all500_within"] = within_auc(stepv, lab, task)
res["n_within_pairs_all500"] = within_auc(stepv, lab, task)[1]
json.dump(res, open(out, "w"), indent=1, default=float); print(res)
