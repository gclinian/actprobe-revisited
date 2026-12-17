"""v3 item S, step 5 (docs/plan/PLAN_1223_V3.md section 4, item 4). EXPLORATORY implementation check of STAC-Single.

Recomputes SAFE's falert_early_roc_auc (pooled over the tasks of a split, score = max(s[:task_min_step])) for
variants of the STAC-Single score on SAFE's own pi0-FAST x LIBERO-10 rollouts, SAFE split seeds 0, 1, 2:
  raw             compute_stac_metrics_single(actions, exec_horizon = replan_steps = 5)   (the project's version)
  rmean           running mean of raw, cumsum(v) / (1..T): SAFE's loader also stores '<metric>_rmean'
                  (failure_prob/data/pizero_fast.py:83-85) and its table script matches metric names by substring
                  ('stac_single' in 'stac_single_rmean', scripts/get_wandb_metrics.py:322-329), then keeps the run
                  with the best seed-mean val_seen (:340-341)
  neg_raw         -raw (score direction). DEGENERATE: raw >= 0 and call 0 is a prepended 0, so max(-raw[:T]) = 0
                  for every rollout; the score is constant (AUROC 0.5) and does not test the direction
  raw_end         raw, max over the whole rollout (falert_end) instead of max(s[:task_min_step])
  raw_tq1         raw at the single index task_min_step - 1 (SAFE's roc_auc_tq1.0, no max)
  raw_h1          compute_stac_metrics_single(actions, exec_horizon = 1)
  raw_h4, raw_h6  exec_horizon 4 and 6 (overlap of consecutive chunks shifted by one step)
  raw_no_first0   raw with the prepended zero of call 0 replaced by the value of call 1 (max over calls 1..T-1)
Metric values come from SAFE's own eval_scores_roc_prc (through safeown_safeimport.safe_falert).
Usage: python -I -B v3_safe_stac_check.py <data_dir> <out_csv>
"""
import os, sys
import numpy as np
import pandas as pd
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeown_safeimport import load_meta_rollouts, safe_split, safe_falert, compute_stac_metrics_single  # noqa

d, out = sys.argv[1], sys.argv[2]
meta, rolls = load_meta_rollouts(d)
A = {m["idx"]: torch.from_numpy(np.load(os.path.join(d, "rollouts", f"r{m['idx']:04d}.npz"))["actions"].astype(np.float32))
     for m in meta}
H = {m["idx"]: m["replan_steps"] for m in meta}
assert set(H.values()) == {5}


def rmean(v):
    return np.cumsum(v) / (np.arange(len(v)) + 1)


V = {}
for i, a in A.items():
    raw = compute_stac_metrics_single(a, H[i]).numpy()
    V.setdefault("raw", {})[i] = raw
    V.setdefault("rmean", {})[i] = rmean(raw)
    V.setdefault("neg_raw", {})[i] = -raw
    V.setdefault("raw_h1", {})[i] = compute_stac_metrics_single(a, 1).numpy()
    V.setdefault("raw_h4", {})[i] = compute_stac_metrics_single(a, 4).numpy()
    V.setdefault("raw_h6", {})[i] = compute_stac_metrics_single(a, 6).numpy()
    V.setdefault("raw_no_first0", {})[i] = np.concatenate([raw[1:2], raw[1:]])  # first value replaced by the second: as if call 0 were dropped
rows = []
for seed in [0, 1, 2]:
    sp = safe_split(rolls, seed)
    R = {k: sp[k] for k in ["val_seen", "val_unseen"]}
    for name, sc in V.items():
        lg = safe_falert(R, {k: [sc[int(r.mp4_path)] for r in R[k]] for k in R}, "x")
        for k in R:
            rows.append(dict(variant=name, split=seed, eval_set=k, falert_early=lg[f"falert_early_roc_auc/x_{k}"],
                             falert_end=lg[f"falert_end_roc_auc/x_{k}"], tq1=lg[f"roc_auc/x_{k}_tq1.0"]))
df = pd.DataFrame(rows)
long = []
for _, r in df.iterrows():
    long.append(dict(variant=r.variant, scoring="falert_early", split=r.split, eval_set=r.eval_set, auroc=r.falert_early))
    if r.variant == "raw":
        long.append(dict(variant="raw_end", scoring="falert_end", split=r.split, eval_set=r.eval_set, auroc=r.falert_end))
        long.append(dict(variant="raw_tq1", scoring="tq1.0", split=r.split, eval_set=r.eval_set, auroc=r.tq1))
L = pd.DataFrame(long)
M = L.groupby(["variant", "scoring", "eval_set"]).auroc.mean().reset_index()
M["split"] = "mean"
L = pd.concat([L, M], ignore_index=True)
pub = {"val_seen": 0.8546, "val_unseen": 0.8116}
L["published_safe_table1"] = L.eval_set.map(pub)
L["mean_minus_published"] = np.where(L.split.astype(str) == "mean", L.auroc - L.published_safe_table1, np.nan)
# SAFE's selection between the two names that contain 'stac_single' (best seed-mean val_seen)
m = M[(M.scoring == "falert_early") & M.variant.isin(["raw", "rmean"]) & (M.eval_set == "val_seen")]
best = m.sort_values("auroc").variant.iloc[-1]
L["selected_by_safe_rule"] = (L.variant == best) & (L.scoring == "falert_early")
L.insert(0, "status", "exploratory_check")
L.to_csv(out, index=False, float_format="%.10g")
pd.set_option("display.width", 200)
print(L[L.split.astype(str) == "mean"].round(4).to_string())
