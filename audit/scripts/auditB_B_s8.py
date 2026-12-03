"""[exp-AuditB] chunk B: level-1 lookups, Section 8 (own code; read-only)."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for k in ["OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[k]="1"
os.environ["CUDA_VISIBLE_DEVICES"]=""
import pandas as pd, numpy as np, math
R=_AUDIT_ROOT + "/results/"
f=lambda x,d=1: f"{x:.{d}f}"
P=print
m=pd.read_csv(R+"pre/main/metrics.csv"); m=m[m.subset=="all"]
for mod in ["M1","M2","M3","M3+plan","M4w","M6","M1+plan"]:
    a=m[(m.model==mod)&(m.signal=="a")]; b=m[(m.model==mod)&(m.signal=="b")]
    P(mod,"a",f(100*a.auroc.iloc[0]) if len(a) else "-", "b",f(100*b.auroc.iloc[0]),f(100*b.init_lo.iloc[0]),f(100*b.init_hi.iloc[0]), "n_ep",b.n_episodes.iloc[0])
P(sorted(m.model.unique()))
d=pd.read_csv(R+"pre/main/diffs.csv"); d=d[(d.subset=="all")&(d.comparison=="b - a")]
P(d.assign(diff=100*d["diff"],lo=100*d.lo,hi=100*d.hi).round(2).to_string())
c=pd.read_csv(R+"pre/c1/metrics.csv"); c=c[c.subset=="all"]
for mod in ["M1","M2","M2+plan","M3","M3+plan","M4w"]:
    P("c1",mod,[(s,f(100*x)) for s,x in zip(c[c.model==mod].signal,c[c.model==mod].auroc)])
g=pd.read_csv(R+"pre/main/gate.csv"); g=g[(g.subset=="all")&(g.budget==0.1)]
P(g[["signal","model","succ_refused","fail_time_avoided"]].assign(succ_refused=100*g.succ_refused,fail_time_avoided=100*g.fail_time_avoided).round(2).to_string())
pc=pd.read_csv(R+"pre_curve/points.csv")
for cu in pc.curve.unique():
    x=pc[(pc.curve==cu)&(pc.model=="M3+plan")]; P("curve",cu,[(a,round(b,3)) for a,b in zip(x.x,x.auroc)])
x=pc[(pc.curve=="N")&(pc.model=="M3+plan")].assign(x=lambda t: t.x.astype(int)).set_index("x").auroc
P("gains",f(x[10]-x[5]),f(x[20]-x[10]),f(x[40]-x[20]),"20->30",f(x[30]-x[20]))
eb=pd.read_csv(R+"pre_curve/equal_budget_diffs.csv"); P(eb.to_string())
c7=pd.read_csv(R+"review_controls/C7_inner_cv_curve.csv"); P(c7[c7.model=="CV4"][["curve","x","auroc"]].to_string())
