"""Lead's own check of the pre-execution predictor (read-only, prints only).
Logistic regression on the initial object / fixture poses (results/pre/features.npz), LIBERO-10 exact replicates,
5-fold CV over initial states inside each task, trained on all replicates of the training scenes (signal b) or on
the seed-0 outcome only (signal a); same-task AUROC over (failure, success) pairs inside task and test fold,
pair-weighted. Written independently of scripts/pre_models.py / pre_eval.py."""
import json, collections, warnings, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import KFold
warnings.filterwarnings("ignore")
z = np.load("results/pre/features.npz", allow_pickle=True)
ep = pd.read_csv("results/pre/episodes.csv")
print("episodes.csv columns:", list(ep.columns)[:20])
keys = [str(k) for k in z["keys"]]
off = z["pose_off"]; flat = z["pose_flat"]
pose = {k: flat[off[i]:off[i + 1]] for i, k in enumerate(keys)}
kc = [c for c in ep.columns if c in ("key", "episode_key", "ep_key")]
assert kc, "no key column"
ep = ep.set_index(kc[0])
bench = "bench" if "bench" in ep.columns else "suite"
l10 = ep[ep[bench] == "libero_10"]
print("rows L10:", len(l10))
l10 = l10[l10["in_E"].astype(bool)]  # exact replicates of the seed-0 scene (seeds 0, 2-5; seed 1 in LIVING_ROOM tasks)
fail = "fail" if "fail" in l10.columns else None
y_all = (l10[fail].values if fail else 1 - l10["success"].astype(int).values).astype(int)
print("exact-replicate episodes:", len(l10), "failures:", int(y_all.sum()))
res = collections.defaultdict(list)
for fs in range(5):
    num = collections.Counter(); den = collections.Counter()
    for t, g in l10.groupby("task"):
        y = (g[fail].values if fail else 1 - g["success"].astype(int).values).astype(int)
        X = np.stack([pose[k] for k in g.index]); inits = g["init"].values; seeds = g["seed"].values
        ui = np.unique(inits)
        for tr, te in KFold(5, shuffle=True, random_state=fs).split(ui):
            trm = np.isin(inits, ui[tr]); tem = np.isin(inits, ui[te])
            for sig in ("a", "b"):
                m = trm & (seeds == 0) if sig == "a" else trm
                if len(np.unique(y[m])) < 2:
                    s = np.zeros(tem.sum())
                else:
                    sc = StandardScaler().fit(X[m]); clf = LogisticRegression(C=0.1, max_iter=2000).fit(sc.transform(X[m]), y[m])
                    s = clf.decision_function(sc.transform(X[tem]))
                f = s[y[tem] == 1]; g_ = s[y[tem] == 0]
                if len(f) and len(g_):
                    d = f[:, None] - g_[None, :]
                    num[sig] += (d > 1e-9).sum() + 0.5 * (np.abs(d) <= 1e-9).sum(); den[sig] += d.size
    for sig in ("a", "b"):
        res[sig].append(100 * num[sig] / den[sig])
for sig in ("a", "b"):
    print(f"LR on poses (C = 0.1), signal {sig}: same-task AUROC {np.mean(res[sig]):.1f} (fold seeds: {' '.join(f'{v:.1f}' for v in res[sig])}); pairs {den[sig]}")
