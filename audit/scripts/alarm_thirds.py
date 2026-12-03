"""Table B3 (lead's computation): false-alarm rate on successes / detection rate on failures at the global conformal
threshold (alpha = 0.15), seen tasks, by thirds of tasks sorted by failure rate.
Rule: n tasks sorted by failure rate; the floor(n/3) easiest and floor(n/3) hardest positions form the outer thirds,
the rest the middle; tasks with exactly equal failure rate share the positions they occupy equally (fractional
weights), so the result does not depend on the order of ties. Rates = sum of alarms / sum of episodes over folds
and seeds. Input: results/audit_CV/alarms_task.csv. Output: results/accounting/alarms_thirds.md
"""
import numpy as np, pandas as pd
t = pd.read_csv('results/audit_CV/alarms_task.csv'); t = t[t.protocol == 'seen'].copy()
t['fa'] = t.fpr_g.fillna(0) * t.n_succ; t['hit'] = t.tpr_g.fillna(0) * t.n_fail
NAMES = {'pi0_libero': 'pi0', 'openvla_libero': 'OpenVLA', 'groot_robocasa': 'GR00T', 'pi05_robocasa': 'pi0.5-S', 'pi05_robocasa_multistage': 'pi0.5-L'}
DET = {'full': 'ActProbe (full)', 'feat_only': 'ActProbe, action features only', 'stac_cumsum': 'STAC-Single', 'task_prior': 'Task prior'}
def thirds(bm, det):
    s = t[(t.benchmark == bm) & (t.detector == det)]
    g = s.groupby('task').agg(n_fail=('n_fail', 'sum'), n_succ=('n_succ', 'sum'), fa=('fa', 'sum'), hit=('hit', 'sum')).reset_index()
    g['fr'] = (g.n_fail / (g.n_fail + g.n_succ)).round(9)
    g = g.sort_values(['fr', 'task'], kind='mergesort').reset_index(drop=True)
    n = len(g); k = n // 3; W = np.zeros((n, 3))
    for _, idx in g.groupby('fr').indices.items():
        pos = np.array(idx); m = len(pos)
        W[pos, :] = [(pos < k).sum() / m, ((pos >= k) & (pos < n - k)).sum() / m, (pos >= n - k).sum() / m]
    return [(100 * (W[:, j] * g.fa).sum() / (W[:, j] * g.n_succ).sum(), 100 * (W[:, j] * g.hit).sum() / max((W[:, j] * g.n_fail).sum(), 1e-9)) for j in range(3)], n, k
L = [__doc__.strip(), '', '| Setting | Detector | Easy third | Middle third | Hard third | tasks (outer third size) |', '|---|---|---|---|---|---|']
for bm in NAMES:
    for det in DET:
        th, n, k = thirds(bm, det)
        L.append(f'| {NAMES[bm]} | {DET[det]} | ' + ' | '.join(f'{a:.1f} / {b:.1f}' for a, b in th) + f' | {n} ({k}) |')
open('results/accounting/alarms_thirds.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[-20:]))
