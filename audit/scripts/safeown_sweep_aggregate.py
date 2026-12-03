"""Aggregate the SAFE sweep (MLP and Mahalanobis configs): per config and seed the paper metric (logged
falert_early_roc_auc), the same-task pair-weighted AUROC at the same cut, and for the MLP the range of per-call
sigmoid outputs (collapse check: cumsum increments). Selection as scripts/get_wandb_metrics.py:341-345:
best seed-mean val_seen of the reported metric within each model family.
Usage: python -I -B safeown_sweep_aggregate.py <data_dir> <out_dir> <cfg_dir> [...]"""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import pearsonr, spearmanr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeown_g4_analyze_lib import within_auc  # noqa

data_dir, out_dir, cfgs = sys.argv[1], sys.argv[2], sys.argv[3:]
os.makedirs(out_dir, exist_ok=True)
meta = [json.loads(l) for l in open(os.path.join(data_dir, "meta.jsonl"))]
task = np.array([m["task_id"] for m in meta]); succ = np.array([m["episode_success"] for m in meta]); nc = np.array([m["n_calls"] for m in meta])
T = {t: nc[task == t].min() for t in range(10)}
rows = []
for cd in cfgs:
    lp = os.path.join(cd, "logs.json")
    if not os.path.exists(lp):
        continue
    lg = json.load(open(lp)); a = lg["args"]
    for s in ["0", "1", "2"]:
        if not os.path.exists(os.path.join(cd, f"scores_seed{s}.npz")):
            continue
        z = np.load(os.path.join(cd, f"scores_seed{s}.npz"))
        r = {"config": os.path.basename(cd.rstrip("/")), "model": a["model"], "feat": a["feat"], "pool": a["pool"],
             "lr": a["lr"], "lambda_reg": a["lambda_reg"], "distance": a.get("distance"), "cumsum": a.get("cumsum"), "seed": int(s)}
        for sp in ["val_seen", "val_unseen"]:
            idx = z[f"{sp}_idx"]; L = z[f"{sp}_len"]; f = z[f"{sp}_scores"]; off = np.r_[0, np.cumsum(L)]
            sc = [f[off[i]:off[i + 1]] for i in range(len(L))]
            cut = np.array([s_[:T[task[i]]].max() for s_, i in zip(sc, idx)])
            lab = 1 - succ[idx]
            r[f"paper_{sp}"] = lg["seeds"][s][f"falert_early_roc_auc/model_{sp}"]
            r[f"within_{sp}"], r[f"n_within_pairs_{sp}"] = within_auc(cut, lab, task[idx])
            if a["model"] == "indep":
                inc = np.concatenate([np.diff(np.r_[0.0, x]) for x in sc])
                r[f"percall_min_{sp}"], r[f"percall_max_{sp}"] = float(inc.min()), float(inc.max())
                r[f"percall_p5_{sp}"], r[f"percall_p95_{sp}"] = float(np.percentile(inc, 5)), float(np.percentile(inc, 95))
        rows.append(r)
df = pd.DataFrame(rows)
df.to_csv(os.path.join(out_dir, "sweep_per_seed.csv"), index=False)
keys = ["config", "model", "feat", "pool", "lr", "lambda_reg", "distance", "cumsum"]
num = [c for c in df.columns if c not in keys + ["seed"]]
g = df.groupby(keys, dropna=False)
agg = g[num].mean().add_suffix("_mean").join(g[["paper_val_seen", "paper_val_unseen", "within_val_seen"]].std().add_suffix("_sd")).join(g.size().rename("n_seeds")).reset_index()
if "percall_min_val_seen_mean" in agg:
    agg["collapsed"] = np.where(agg["model"] == "indep",
                                (g["percall_p5_val_seen"].min().values > 0.99) | (g["percall_p95_val_seen"].max().values < 0.01), False)
agg.to_csv(os.path.join(out_dir, "sweep_summary.csv"), index=False)
out = {}
for fam, q in agg[agg.n_seeds == 3].groupby("model"):
    best = q.loc[q["paper_val_seen_mean"].idxmax()]
    out[fam] = {"n_configs": int(len(q)), "selected": best.to_dict(),
                "pearson_paper_vs_within_val_seen": pearsonr(q["paper_val_seen_mean"], q["within_val_seen_mean"])[0] if len(q) > 2 else None,
                "spearman_paper_vs_within_val_seen": spearmanr(q["paper_val_seen_mean"], q["within_val_seen_mean"])[0] if len(q) > 2 else None,
                "best_within_val_seen": q.loc[q["within_val_seen_mean"].idxmax()][["config", "paper_val_seen_mean", "within_val_seen_mean"]].to_dict(),
                "n_collapsed": int(q["collapsed"].sum()) if "collapsed" in q else None}
json.dump(out, open(os.path.join(out_dir, "selection.json"), "w"), indent=1, default=str)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
cols = ["config", "paper_val_seen_mean", "paper_val_unseen_mean", "within_val_seen_mean", "within_val_unseen_mean"] + \
       [c for c in ["percall_p5_val_seen_mean", "percall_p95_val_seen_mean", "collapsed"] if c in agg]
print(agg.sort_values("paper_val_seen_mean", ascending=False)[cols].round(4).to_string())
print(json.dumps(out, indent=1, default=str))
