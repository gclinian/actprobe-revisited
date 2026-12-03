"""Lead's independent recomputation of the two headline metrics for any saved detector, with own code:
PAPER = pooled AUROC of the running max over the first ceil(0.25 * T_g) calls (episodes cut at their own length);
RUN   = same-task pairs only, both episodes still running at the cutoff (length >= cutoff), ties within 1e-6 = 0.5.
Pairs are formed inside one test fold (and one seed); aggregated over folds by pair counts; mean over seeds.
Usage: python scripts/lead_check_runlevel.py <benchmark> <protocol seen|unseen> <dir-pattern with {f} and {s}> [seeds]
"""
import sys, json, glob, math, numpy as np
import os
ROOT = os.environ.get("AUDIT_ROOT", "results/audit_CV")
bm, proto, pat = sys.argv[1:4]
seeds = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else [0, 1, 2]
meta = json.load(open(f"{ROOT}/folds/{bm}/folds_meta.json")); TG = meta["cohort_T_g"]
def auc_counts(pos, neg, tol=1e-6):
    pos = np.asarray(pos)[:, None]; neg = np.asarray(neg)[None, :]
    d = pos - neg
    return float((d > tol).sum() + 0.5 * (np.abs(d) <= tol).sum()), pos.size * neg.size
res = []
for s in seeds:
    pu = pn = ru = rn = 0.0
    for f in [x for x in meta["folds"] if x.startswith(proto + "_")]:
        d = pat.format(f=f, s=s)
        ep = json.load(open(f"{d}/episodes.json")); z = np.load(f"{d}/scores.npz")
        S, Y, G, AR = [], [], [], []
        for i, e in enumerate(ep):
            c = math.ceil(0.25 * TG[e["task_id"]]); x = np.asarray(z[f"episode_{i}"], float)
            S.append(np.max(x[:min(len(x), c)])); Y.append(e["label"]); G.append(e["task_id"]); AR.append(e["length"] >= c)
        S, Y, G, AR = np.array(S), np.array(Y), np.array(G), np.array(AR)
        u, n = auc_counts(S[Y == 1], S[Y == 0]); pu += u; pn += n
        for g in set(G):
            m = (G == g) & AR
            if (Y[m] == 1).any() and (Y[m] == 0).any():
                u, n = auc_counts(S[m & (Y == 1)], S[m & (Y == 0)]); ru += u; rn += n
    res.append((100 * pu / pn, 100 * ru / rn, rn))
r = np.array(res)
print(f"{bm} {proto} {pat}: PAPER {r[:,0].mean():.1f}  RUN {r[:,1].mean():.1f}  (same-task at-risk pairs {int(r[0,2])}; seeds {seeds})")
