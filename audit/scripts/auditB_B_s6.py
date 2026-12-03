"""[exp-AuditB] chunk B: level-1 lookups for Section 6 (own code; read-only)."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for k in ["OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[k]="1"
os.environ["CUDA_VISIBLE_DEVICES"]=""
import pandas as pd, numpy as np
R=_AUDIT_ROOT + "/results/"
def P(*a): print(*a)
f=lambda x,d=1: f"{x:.{d}f}"
a4=pd.read_csv(R+"rep/A4_matched_pairs.csv")
s=a4[(a4.detector=="stac_single")&(a4.pairs=="E")]
for w in ["q=0.05","q=0.10","q=0.15","q=0.25","q=0.35","q=0.50"]:
    r=s[(s.window==w)&(s.fail_type=="ALL")].iloc[0]
    P("A4",w,f(100*r.share),f(100*r.init_lo),f(100*r.init_hi),"task",f(100*r.task_lo),f(100*r.task_hi),int(r.n_pairs),int(r.n_inits))
for w in ["q=0.25","q=0.50"]:
    for t in ["grasp_fail","misplace","lost_object"]:
        r=s[(s.window==w)&(s.fail_type==t)]
        P("A4 type",w,t,[(f(100*x),n) for x,n in zip(r.share,r.n_pairs)])
P(sorted(s.fail_type.unique()))
ea=pd.read_csv(R+"rep/A4_event_aligned.csv"); P(ea.series.unique())
e=ea[(ea.series=="tce (per call)")&(ea.fail_type=="ALL")&(ea.pairs=="E")]
P("event aligned",[(int(o),round(100*x,2)) for o,x in zip(e.offset,e.share)])
pt=pd.read_csv(R+"rep_decomp/decomp_smolvla_per_task.csv")
b=pt[(pt.detector=="stac_single")&(pt.q==0.25)&(pt.contrast=="b")]
P("per task b", [(t.split('/')[1][:22],round(x,2),n) for t,x,n in zip(b.task,b.auroc,b.n_pairs)])
d=pd.read_csv(R+"rep_decomp/decomp_smolvla.csv")
P(d.contrast.unique()); P(d.detector.unique(), d.stat.unique())
st=d[(d.detector=="stac_single")&(d.stat=="deterministic")]
for c in ["a","b","c","b-c","d","e","f","g","h","f-b","b_scene_w","b_task_w","g_high"]:
    for q in [0.25,0.5]:
        r=st[(st.contrast==c)&(st.q==q)]
        if len(r): r=r.iloc[0]; P("decomp",c,q,f(r.auroc),f(r.init_lo),f(r.init_hi),"n",r.n_pairs)
        else: P("decomp",c,q,"MISSING")
for q in [0.25,0.5]:
    A=st[(st.contrast=="a")&(st.q==q)].auroc.iloc[0];B=st[(st.contrast=="b")&(st.q==q)].auroc.iloc[0]
    P("abovechance",q,f(A-50),f(B-50),"lost",f(100*(1-(B-50)/(A-50))))
sh={}
for det,stt in [("stac_single","deterministic"),("full","seed_mean"),("feat_only","seed_mean"),("safe_mlp","seed_mean"),("safe_lstm","seed_mean")]:
    x=d[(d.detector==det)&(d.stat==stt)]
    for q in [0.25,0.5]:
        A=x[(x.contrast=="a")&(x.q==q)].auroc.iloc[0];B=x[(x.contrast=="b")&(x.q==q)].auroc.iloc[0]
        bc=x[(x.contrast=="b-c")&(x.q==q)].iloc[0]
        P("share lost",det,q,f(100*(1-(B-50)/(A-50))),"b-c",f(bc.auroc),f(bc.init_lo),f(bc.init_hi))
mp=pd.read_csv(R+"rep_probes/matched_pairs.csv");pdf=pd.read_csv(R+"rep_probes/paired_diff.csv")
P(mp.window.unique())
for det in ["stac_single","full","feat_only","safe_mlp","safe_lstm"]:
    for w in ["q=0.25","q=0.50"]:
        r=mp[(mp.detector==det)&(mp.window==w)&(mp.fail_type=="ALL")&(mp.stat.isin(["deterministic","seed_mean"]))]
        for _,x in r.iterrows(): P("probes",det,w,x.stat,f(100*x.share),"sd",f(100*x.sd_seeds) if pd.notna(x.sd_seeds) else "",f(100*x.init_lo),f(100*x.init_hi),int(x.n_pairs))
        q=pdf[(pdf.detector==det)&(pdf.window==w)&(pdf.fail_type=="ALL")&(pdf.stat=="seed_mean")]
        for _,x in q.iterrows(): P("   diff",f(100*x.diff_vs_stac_single),f(100*x.init_lo),f(100*x.init_hi))
tr=pd.read_csv(R+"rep_probes_sweep/test_results.csv")
for _,x in tr.iterrows():
    P("sweep",x.rule,x.level,x.n_seeds,x.configs,x.window,"share",f(100*x.share),"sd",f(100*x.sd_seeds) if pd.notna(x.sd_seeds) else "","diff",f(100*x["diff"]),f(100*x.diff_init_lo),f(100*x.diff_init_hi),x.n_pairs)
ta=pd.read_csv(R+"rep_probes_sweep/transparency_test_all_configs.csv")
for w in ["q=0.25","q=0.50"]:
    x=ta[ta.window==w]; P("allcfg",w,len(x),f(100*x.share.min()),f(100*x.share.max()),"n>0",(x["diff"]>0).sum(),"maxdiff",f(100*x["diff"].max()),"collapsed",x.n_folds_collapsed.sum())
