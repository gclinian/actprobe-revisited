"""Lead's check: what same-task AUROC could a perfect pre-execution predictor reach on the own campaign?
Two rollouts per initial state identify, per suite, the mean and the variance of the per-initial-state failure
probability p_i inside a task (variance = ICC * p_g (1 - p_g)), not its shape. The ceiling (AUROC of the true p_i as
a score, same-task pairs) is therefore computed under two shapes with the same two moments:
  (a) Beta(a, b) with a = p_g (1/ICC - 1), b = (1 - p_g)(1/ICC - 1);
  (b) two-point: a share of initial states that fail with probability h, the rest never fail.
Identity used as a check: the twin's outcome as a score has same-task AUROC 0.5 + ICC/2 under any shape.
Aggregation: pair-weighted over tasks (n_fail * n_succ), ICC pooled per suite (and one pooled value for all40)."""
import json, collections, numpy as np
rng = np.random.default_rng(0)
rows = [json.loads(l) for l in open('data/smolvla_nominal/campaign1/episodes.jsonl')]
by = collections.defaultdict(dict)
for r in rows: by[(r['bench'], r['task'], r['init'])][r['seed']] = int(not r['success'])
def icc_of(keys):
    num = den = 0.0; task = collections.defaultdict(list)
    for k in keys: task[(k[0], k[1])].append((by[k][0], by[k][1]))
    for prs in task.values():
        a = np.array(prs); p = a.mean(); num += ((a[:, 0] - p) * (a[:, 1] - p)).sum(); den += len(a) * p * (1 - p)
    return num / den, task
def beta_auc(p, icc, n=200000):
    s = 1 / icc - 1; a, b = p * s, (1 - p) * s
    x = rng.beta(a + 1, b, n); y = rng.beta(a, b + 1, n)   # p_i given failure / given success
    return np.mean(x > y) + 0.5 * np.mean(x == y)
def twopoint_auc(p, icc):
    h = p + icc * (1 - p); pi = p / h
    return 1 - 0.5 * pi * (1 - h) / (1 - p)
print("suite | ICC | twin-outcome AUROC predicted 0.5+ICC/2 | ceiling Beta | ceiling two-point")
for s in ['libero_10', 'libero_spatial', 'libero_goal', 'libero_object', 'all40']:
    keys = [k for k in by if (s == 'all40' or k[0] == s) and len(by[k]) == 2]
    icc, task = icc_of(keys)
    wb = wt = W = 0.0
    for prs in task.values():
        a = np.array(prs); nf = a.sum(); ns = a.size - nf
        if nf == 0 or ns == 0: continue
        p = nf / a.size; w = nf * ns
        wb += w * beta_auc(p, icc); wt += w * twopoint_auc(p, icc); W += w
    print(f"{s:15s} | {icc:.2f} | {100*(0.5+icc/2):.1f} | {100*wb/W:.1f} | {100*wt/W:.1f}")
