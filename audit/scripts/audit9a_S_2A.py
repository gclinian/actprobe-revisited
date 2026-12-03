# [exp-Audit9a] fork S: own recomputation of REPORT.md section 2A numbers from rebuilt released-data result files.
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for v in ["OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[v]="1"
os.environ["CUDA_VISIBLE_DEVICES"]=""
import pandas as pd, numpy as np, json
R=_AUDIT_ROOT + "/results/"
m=pd.read_csv(R+"audit_CV/metrics_summary.csv")
def f(df,**k):
    for a,b in k.items(): df=df[df[a]==b]
    return df
p=f(m,detector="full",window="q025",subset="all",pooling="pooled",protocol="seen")
print("A1 cross-task share seen:", {r.benchmark: round((1-r.n_within_pairs/r.n_pairs)*100,2) for r in p.itertuples()})
tp=f(m,detector="task_prior",window="q025",subset="all",pooling="pooled",protocol="seen").set_index("benchmark")["mean"]
fu=p.set_index("benchmark")["mean"]
print("A2 full-task_prior seed mean seen:", ((fu-tp)*100).round(2).to_dict())
b=pd.read_csv(R+"audit_CV/bootstrap.csv")
x=f(b,protocol="seen",metric="PAPER",seedset="ens",detector="full - task_prior")
print("A2 boot full-task_prior ens:\n", (x[["benchmark","point","ep_lo","ep_hi","task_lo","task_hi"]].set_index("benchmark")*100).round(2))
# A3 same-task still-running: RUN metric? within atrisk window q025 mean
w=f(m,detector="full",window="q025",subset="atrisk",pooling="within")
print("A3 full within atrisk q025 mean:", (w.set_index(["benchmark","protocol"])["mean"]*100).round(1).to_dict())
x=f(b,metric="RUN",seedset="ens",detector="full",kind="single")
print("A3 RUN ens full:", (x.set_index(["benchmark","protocol"])["point"]*100).round(1).to_dict())
t1=pd.read_csv(R+"review_tables/T1_means.csv")
print(t1[["group","n_cells","metric","window","diff_ens","n_full_ahead_ens","n_stac_ahead_ens","diff_mean","n_full_ahead_mean","n_stac_ahead_mean"]].to_string())
x=f(b,seedset="ens",detector="full - stac_cumsum")
x=x[x.metric.isin(["PAPER","RUN"])]
x=x.assign(both=(np.sign(x.ep_lo)==np.sign(x.ep_hi))&(np.sign(x.task_lo)==np.sign(x.task_hi))&(np.sign(x.ep_lo)==np.sign(x.task_lo)))
print("A4 full-stac ens:\n",x[["benchmark","protocol","metric","point","ep_lo","ep_hi","task_lo","task_hi","both"]].assign(**{c:x[c]*100 for c in ["point","ep_lo","ep_hi","task_lo","task_hi"]}).round(1).to_string())
h=pd.read_csv(R+"audit_HS/bootstrap.csv")
x=f(h,detector="safe_mlp - stac_cumsum") if "safe_mlp - stac_cumsum" in set(h.detector) else h
print(sorted(h.detector.unique()))
x=h[h.detector.str.contains("safe_mlp") & h.detector.str.contains("stac")]
print("A5:\n",x[["benchmark","protocol","metric","point","task_lo","task_hi"]].assign(point=x.point*100).round(2).to_string())
t8=pd.read_csv(R+"review_tables/T8_hard_third.csv")
print("A8 hard third full:", f(t8,detector="full")[["setting","share_stopped","share_stopped_seed_min","share_stopped_seed_max"]].round(1).to_string())
t8b=pd.read_csv(R+"review_tables/T8_hard_tasks.csv")
hh=f(t8b,detector="full"); hh=hh.loc[hh.groupby("setting").fail_rate.idxmax()]
print("A8 hardest task:", hh[["setting","task","fail_rate","share_stopped"]].round(1).to_string())
al=pd.read_csv(R+"audit_CV/alarms_agg.csv")
print("A8 unseen fpr full:", f(al,protocol="unseen",detector="full")[["benchmark","fpr015_mean"]].round(1).to_string())
d=pd.read_csv(R+"opvalue/decomposition.csv")
print(d.row.unique())
g=d[d.row.str.startswith("(3)")]
print("A9 gate+timer:", g[["row","setting","saved_mean","lost_mean"]].round(3).to_string())
print("A9 gate+timer+ActProbe rows:", d[d.row.str.contains("full")][["row","setting","saved_mean","lost_mean"]].round(3).to_string())
t3=pd.read_csv(R+"review_tables/T3_matched_diffs.csv")
print(t3.diff.unique(), t3.protocol.unique())
y=t3[(t3.protocol=="seen")&t3['diff'].isin(["(5) − (3)","(7) − (3)"])]
print("A9 increments seen:", y[["diff","setting","loss","d_valsel_mean"]].round(2).to_string())
z=t3[(t3.protocol=="seen")]
print(z[["diff","setting","loss","d_valsel_mean"]].round(2).to_string())
j=json.load(open(R+"table1_repro.json")); print(json.dumps(j)[:1500])
