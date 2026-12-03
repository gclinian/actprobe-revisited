"""[exp-AuditB] chunk B: level-1 lookups, Section 6 part 2 (tube, gate, monitor) (own code; read-only)."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for k in ["OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[k]="1"
os.environ["CUDA_VISIBLE_DEVICES"]=""
import pandas as pd
R=_AUDIT_ROOT + "/results/"
f=lambda x,d=1: f"{x:.{d}f}"
P=print
pc=pd.read_csv(R+"rep_tube/pair_counts.csv"); P(pc.to_string())
mp=pd.read_csv(R+"rep_tube/matched_pairs.csv"); P(mp.score.unique(), mp.pair_set.unique())
for sc in ["tube_all_hold","stac_single"]:
    x=mp[(mp.score==sc)&(mp.fail_type=="ALL")&(mp.pair_set=="kept")]
    P(sc,[(w,f(100*s),n) for w,s,n in zip(x.window,x.share,x.n_pairs)])
dd=pd.read_csv(R+"rep_tube/matched_pairs_diff_vs_stac.csv"); P(dd.score.unique())
for sc in ["tube_all_hold","comb_stac+tube_all_hold"]:
    x=dd[(dd.score==sc)&(dd.fail_type=="ALL")]
    P(sc,[(w,f(100*d),f(100*lo),f(100*hi)) for w,d,lo,hi in zip(x.window,x["diff"],x.diff_init_lo,x.diff_init_hi)])
x=dd[(dd.score=="tube_all_hold")&(dd.fail_type=="misplace")]
P("misplace diff",[(w,n,f(100*s),f(100*st),f(100*d),f(100*lo),f(100*hi)) for w,n,s,st,d,lo,hi in zip(x.window,x.n_pairs,x.share,x.stac_share,x["diff"],x.diff_init_lo,x.diff_init_hi)])
bt=pd.read_csv(R+"rep_tube/matched_pairs_by_type.csv")
x=bt[(bt.fail_type=="misplace")&(bt.pair_set=="kept")&(bt.score.isin(["tube_all_hold","stac_single"]))&(bt.window.isin(["q=0.25","q=0.50"]))]
P(x[["score","window","n_pairs","share"]].to_string())
ea=pd.read_csv(R+"rep_tube/event_aligned.csv"); P(ea.series.unique())
x=ea[(ea.series=="tube_all_hold d(t) (per call)")&(ea.fail_type=="ALL")]
P("tube ev",[(o,f(100*s,2)) for o,s in zip(x.offset,x.share)])
g=pd.read_csv(R+"rep/A6_gate.csv"); P(g[["h","j","sr_eval","ft_eval","sr_charged","ft_charged"]].assign(**{c:g[c]*100 for c in ["sr_eval","ft_eval","sr_charged","ft_charged"]}).round(2).to_string())
s=pd.read_csv(R+"opvalue_own/selected.csv")
x=s[(s.setting=="libero_10")&(s.rule=="stac_cumsum_global")&(s.val_split=="val_loo")]
P(x[["seed","budget","test_fail_saved","test_succ_lost"]].to_string())
for b in [0.05,0.1]:
    y=x[x.budget==b]; ys=y[y.seed.astype(str).isin(["0","1","2"])] if len(y)>1 else y
    P("budget",b,len(y),f(100*y.test_fail_saved.mean()),f(100*y.test_succ_lost.mean()))
P(sorted(s.setting.unique()), sorted(s.rule.unique()))
y=s[(s.setting=="all40")&(s.rule.isin(["rep_gate","hs0_logreg_global"]))&(s.budget==0.1)&(s.val_split=="val_loo")]
P(y[["rule","seed","test_fail_saved","test_succ_lost"]].to_string())
c1=pd.read_csv(R+"review_controls/C1_gate.csv")
P(c1[["history","decision","rule"]].drop_duplicates().to_string())
x=c1[(c1.rule==">= 2 of 2 failed")]
for _,r in x.iterrows():
    P("C1",r.history,"|",r.decision,"sr",f(100*r.succ_refused),f(100*r.succ_refused_init_lo),f(100*r.succ_refused_init_hi),"fa",f(100*r.fail_avoided_count),f(100*r.fail_avoided_count_init_lo),f(100*r.fail_avoided_count_init_hi),"taskonly sr/fa",f(100*r.taskonly_succ_refused),f(100*r.taskonly_fail_avoided_count))
