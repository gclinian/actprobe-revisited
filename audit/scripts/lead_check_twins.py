"""Lead's quick descriptive check of the finished campaign: failure rates per suite and agreement of the two
noise seeds of one initial state (same task, same init, different sampling noise), against what the task's
failure rate alone predicts. kappa = (observed agreement - expected) / (1 - expected), expected per task from
its failure rate p: 1 - 2p(1-p), aggregated over tasks by number of twin pairs."""
import json, collections, numpy as np
rows = [json.loads(l) for l in open('data/smolvla_nominal/campaign1/episodes.jsonl')]
by = collections.defaultdict(dict)
for r in rows: by[(r['bench'], r['task'], r['init'])][r['seed']] = int(not r['success'])
suites = ['libero_10', 'libero_spatial', 'libero_goal', 'libero_object']
def stats(keys):
    task = collections.defaultdict(list)
    for k in keys:
        if len(by[k]) == 2: task[(k[0], k[1])].append((by[k][0], by[k][1]))
    n = obs = exp = 0; ff = fs = ss = 0; num = den = 0.0
    for t, prs in task.items():
        a = np.array(prs); p = a.mean(); m = len(a)
        n += m; obs += (a[:, 0] == a[:, 1]).sum(); exp += m * (1 - 2 * p * (1 - p))
        ff += ((a[:, 0] == 1) & (a[:, 1] == 1)).sum(); ss += ((a[:, 0] == 0) & (a[:, 1] == 0)).sum(); fs += (a[:, 0] != a[:, 1]).sum()
        num += ((a[:, 0] - p) * (a[:, 1] - p)).sum(); den += m * p * (1 - p)
    return n, obs / n, exp / n, (obs - exp) / (n - exp) if n > exp else float('nan'), ff, fs, ss, num / den if den else float('nan')
print("suite | episodes | failure rate % | tasks with 0 failures | twin pairs | agree obs % | agree expected from task rate % | kappa | both fail / discordant / both succeed | within-task correlation")
for s in suites + ['all40']:
    R = [r for r in rows if s == 'all40' or r['bench'] == s]
    fr = 100 * np.mean([not r['success'] for r in R])
    tf = collections.defaultdict(list)
    for r in R: tf[(r['bench'], r['task'])].append(not r['success'])
    z = sum(1 for v in tf.values() if sum(v) == 0); allf = sum(1 for v in tf.values() if sum(v) == len(v))
    n, o, e, k, ff, fs, ss, icc = stats([k for k in by if s == 'all40' or k[0] == s])
    print(f"{s:15s} | {len(R)} | {fr:5.1f} | {z} (all-fail tasks {allf}) | {n} | {100*o:5.1f} | {100*e:5.1f} | {k:5.2f} | {ff} / {fs} / {ss} | {icc:5.2f}")
tf = collections.defaultdict(list)
for r in rows: tf[(r['bench'], r['task'])].append(not r['success'])
fr = sorted(100 * np.mean(v) for v in tf.values())
print("per-task failure rates (%), sorted:", " ".join(f"{x:.0f}" for x in fr))
print("median wall s per episode:", np.median([r['wall_s'] for r in rows]), " mean infer ms:", np.mean([r['mean_infer_ms'] for r in rows]))

# Twin outcome as a detector: score of an episode = failure (1/0) of the OTHER noise seed from the same initial
# state. Same-task AUROC (ties 0.5), pair-weighted over tasks; and pooled over all tasks of a suite.
def auc(pos, neg):
    pos = np.asarray(pos, float); neg = np.asarray(neg, float)
    return ((pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()) / (len(pos) * len(neg))
print("\nTwin outcome as detector: suite | same-task AUROC (pairs) | pooled AUROC | task prior pooled AUROC (in-sample)")
for s in suites + ['all40']:
    task = collections.defaultdict(lambda: ([], []))
    P, N, PP, NN = [], [], [], []
    rate = {}
    for (b, t, i), d in by.items():
        if (s != 'all40' and b != s) or len(d) != 2: continue
        for a, o in ((0, 1), (1, 0)):
            task[(b, t)][0 if d[a] == 1 else 1].append(d[o])
    num = den = 0
    for (b, t), (pos, neg) in task.items():
        p = len(pos) / (len(pos) + len(neg))
        P += pos; N += neg; PP += [p] * len(pos); NN += [p] * len(neg)
        if pos and neg:
            w = len(pos) * len(neg); num += w * auc(pos, neg); den += w
    print(f"{s:15s} | {100*num/den:5.1f} ({den}) | {100*auc(P, N):5.1f} | {100*auc(PP, NN):5.1f}")
