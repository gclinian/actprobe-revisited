"""'Composed' reference (no probe training): train-split task failure rate (lookup, Laplace-smoothed (k+1)/(n+2))
added in logit space to STAC-Single Platt-scaled on the TRAIN split:
   score_t = logit(prior_task) + a * maxsofar_STAC(t) + b,   (a, b) = logistic regression of failure on
   max(STAC[:T]) over train rollouts (sklearn, C = 1e6).
Unseen tasks have no prior: the pooled train failure rate is used (constant -> same ranking as STAC alone).
Scored with SAFE's eval_scores_roc_prc (falert_early, max to T) and the same-task pair-weighted AUROC.
Usage: python -I -B safeown_composed.py <data_dir> <out_json>"""
import json, os, sys
import numpy as np, torch
from sklearn.linear_model import LogisticRegression
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeown_safeimport import load_meta_rollouts, safe_split, safe_falert, compute_stac_metrics_single  # noqa
from safeown_g4_analyze_lib import within_auc  # noqa

d, out = sys.argv[1], sys.argv[2]
meta, rolls = load_meta_rollouts(d)
stac = {}
for m in meta:
    a = torch.from_numpy(np.load(os.path.join(d, "rollouts", f"r{m['idx']:04d}.npz"))["actions"].astype(np.float32))
    stac[m["idx"]] = compute_stac_metrics_single(a, m["replan_steps"]).numpy()
logit = lambda p: np.log(p / (1 - p))
res = {}
for seed in [0, 1, 2]:
    sp = safe_split(rolls, seed)
    tr = sp["train"]
    k = {}; n = {}
    for r in tr:
        k[r.task_id] = k.get(r.task_id, 0) + 1 - r.episode_success; n[r.task_id] = n.get(r.task_id, 0) + 1
    prior = {t: (k[t] + 1) / (n[t] + 2) for t in k}
    pooled = (sum(k.values()) + 1) / (sum(n.values()) + 2)
    x = np.array([stac[int(r.mp4_path)][:r.task_min_step].max() for r in tr])[:, None]
    y = np.array([1 - r.episode_success for r in tr])
    lr = LogisticRegression(C=1e6).fit(x, y); a_, b_ = float(lr.coef_[0, 0]), float(lr.intercept_[0])
    scores, cuts = {}, {}
    for s in ["val_seen", "val_unseen"]:
        scores[s] = []
        for r in sp[s]:
            st = np.maximum.accumulate(stac[int(r.mp4_path)])
            scores[s].append(logit(prior.get(r.task_id, pooled)) + a_ * st + b_)
    lg = safe_falert({s: sp[s] for s in scores}, scores, "comp")
    lg_st = safe_falert({s: sp[s] for s in scores}, {s: [stac[int(r.mp4_path)] for r in sp[s]] for s in scores}, "stac")
    rr = {"platt_a": a_, "platt_b": b_, "prior_smoothed": {int(t): v for t, v in prior.items()}}
    for s in scores:
        lab = np.array([1 - r.episode_success for r in sp[s]]); tk = np.array([r.task_id for r in sp[s]])
        cut = np.array([v[:r.task_min_step].max() for v, r in zip(scores[s], sp[s])])
        rr[s] = {"paper": lg[f"falert_early_roc_auc/comp_{s}"], "within": within_auc(cut, lab, tk)[0],
                 "stac_paper": lg_st[f"falert_early_roc_auc/stac_{s}"]}
    res[seed] = rr
summ = {s: {k: [float(np.mean([res[q][s][k] for q in res])), float(np.std([res[q][s][k] for q in res], ddof=1))]
            for k in ["paper", "within", "stac_paper"]} for s in ["val_seen", "val_unseen"]}
res["summary_mean_sd"] = summ
json.dump(res, open(out, "w"), indent=1, default=float)
print(json.dumps(summ, indent=1)); print({q: (round(res[q]["platt_a"], 3), {s: round(res[q][s]["paper"], 4) for s in ["val_seen", "val_unseen"]}) for q in [0, 1, 2]})
