"""How many past rollouts per task does the task prior need? (lead's check, round 3)

Seen protocol of experiment C. For every fold: labels of all episodes come from the test-episode lists of the five
seen folds (every episode appears once); the prior for a task is estimated from n episodes drawn without
replacement from the task's TRAIN+VAL episodes of that fold (smoothed rate (k + 0.5) / (n + 1); if a task has fewer
than n, all of them), then the pooled AUROC of that per-task constant is computed on the fold's test episodes with
the paper's pair definition (all failure-success pairs of a fold, ties 0.5), summed over folds. 200 random draws.
Output: results/accounting/prior_sample_size.md
"""
import glob, json
from collections import defaultdict
import numpy as np

R = 'results/audit_CV/'
BMS = ['pi0_libero', 'openvla_libero', 'groot_robocasa', 'pi05_robocasa', 'pi05_robocasa_multistage']
NAMES = dict(zip(BMS, ['pi0 + LIBERO', 'OpenVLA + LIBERO', 'GR00T + RoboCasa', 'pi0.5 + RoboCasa single-stage', 'pi0.5 + RoboCasa multi-stage']))
NS = [1, 2, 3, 5, 10, 20, 'all']
rng = np.random.default_rng(0)

def pair_stats(sf, ss):
    d = sf[:, None] - ss[None, :]
    return (d > 1e-12).sum() + 0.5 * (np.abs(d) <= 1e-12).sum(), d.size

rows = []
for bm in BMS:
    label, task = {}, {}
    folds = sorted(glob.glob(R + f'folds/{bm}/seen_*.json'))
    for fo in folds:
        name = fo.split('/')[-1][:-5]
        for e in json.load(open(R + f'baselines/{bm}/{name}/task_prior/episodes.json')):
            label[e['audit_id']] = e['label']; task[e['audit_id']] = e['task_id']
    res = {}
    for n in NS:
        vals = []
        for rep in range(200 if n != 'all' else 1):
            num = den = 0
            for fo in folds:
                f = json.load(open(fo))
                pool = defaultdict(list)
                for i in f['train'] + f['val']:
                    pool[task[i]].append(label[i])
                rate = {}
                for g, ys in pool.items():
                    ys = np.array(ys)
                    if n != 'all' and len(ys) > n:
                        ys = rng.choice(ys, size=n, replace=False)
                    rate[g] = (ys.sum() + 0.5) / (len(ys) + 1.0)
                te = f['test']
                s = np.array([rate.get(task[i], 0.5) for i in te]); y = np.array([label[i] for i in te])
                a, b = pair_stats(s[y == 1], s[y == 0]); num += a; den += b
            vals.append(num / den)
        res[n] = (100 * np.mean(vals), 100 * np.std(vals))
    per_task = defaultdict(int)
    for i in task: per_task[task[i]] += 1
    rows.append((bm, res, int(np.median(list(per_task.values())))))
L = [__doc__.strip(), '', '| Setting | episodes per task (median) | ' + ' | '.join(f'n = {n}' for n in NS) + ' |', '|---|---|' + '---|' * len(NS)]
for bm, res, med in rows:
    L.append(f'| {NAMES[bm]} | {med} | ' + ' | '.join((f'{res[n][0]:.1f} ± {res[n][1]:.1f}' if n != 'all' else f'{res[n][0]:.1f}') for n in NS) + ' |')
open('results/accounting/prior_sample_size.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[-7:]))
