"""移動量配對的補充區間（事後、僅描述）。從 repo 根目錄執行：python docs/experiments/16_motion_matched/motion_matched_ci.py
輸入：audit/results/final_1223_v3/progress/progress_by_pair.csv.gz、progress_table.csv（只讀）。輸出：同資料夾 motion_matched_ci.csv。
重抽與專案正式做法相同：500 個場景、任務內以場景為單位重抽 2,000 次、seed 20261118。先核對既有數字，再寫新數字。"""
import csv, gzip
from pathlib import Path
import numpy as np
P = Path('audit/results/final_1223_v3/progress')
rows = list(csv.DictReader(gzip.open(P/'progress_by_pair.csv.gz', 'rt', encoding='utf-8')))
rng = np.random.default_rng(20261118); W = np.zeros((2000, 500))
for t in range(10):
    W[:, t*50:(t+1)*50] = rng.multinomial(50, np.full(50, 1/50), size=2000)
ref = {}
for r in csv.DictReader(open(P/'progress_table.csv', encoding='utf-8')):
    ref[r['id']] = r
DET = ['ACTPROBE', 'STAC', 'SAFE', 'M4', 'M7', 'MOTION', 'MOTIONL5']
out, worst, nchk = [], 0.0, 0
def add(c, name, X, p, d):
    out.append(dict(cutoff_calls=c, quantity=name, pairs=X, value=100*p, lo95=100*np.percentile(d, 2.5), hi95=100*np.percentile(d, 97.5)))
for c in ('25', '13'):
    r = [x for x in rows if x['c'] == c]; g = np.array([int(x['scene']) for x in r])
    S = {k: np.array([x['in_'+k] == '1' for x in r]) for k in ('NEAR', 'FAR', 'NEARL5')}
    S['ALL'] = np.ones(len(r), bool); S['BOTH'] = S['NEAR'] & S['NEARL5']
    T = {}
    for d in DET:
        v = np.array([float(x['v_'+d]) for x in r])
        for k, X in S.items():
            n = np.bincount(g[X], minlength=500).astype(float); s = np.bincount(g[X], weights=v[X], minlength=500)
            T[d, k] = (v[X].mean(), (W@s)/(W@n)); add(c, d, k, *T[d, k])
            q = ref.get(f'PG-b-c{c}-{d}-{k}')
            if q:
                col = {'value': T[d, k][0], 'lo95': np.percentile(T[d, k][1], 2.5), 'hi95': np.percentile(T[d, k][1], 97.5)}
                for a, b in col.items():
                    worst = max(worst, abs(float(q[a]) - b)); nchk += 1
    for d in DET:
        a, n, f = T[d, 'ALL'], T[d, 'NEAR'], T[d, 'FAR']
        add(c, f'{d}: FAR - NEAR', '', f[0]-n[0], f[1]-n[1])
        add(c, f'{d}: share of (AUROC-50) lost, ALL to NEAR (%)', '', 1-(n[0]-.5)/(a[0]-.5), 1-(n[1]-.5)/(a[1]-.5))
        if d != 'MOTIONL5':
            for k in S: add(c, f'MOTIONL5 - {d}', k, T['MOTIONL5', k][0]-T[d, k][0], T['MOTIONL5', k][1]-T[d, k][1])
print(f'既有數字核對：{nchk} 個值，最大差 {worst:.2e}'); assert nchk and worst < 1e-9
with open(Path(__file__).with_name('motion_matched_ci.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, out[0].keys()); w.writeheader(); w.writerows(out)
