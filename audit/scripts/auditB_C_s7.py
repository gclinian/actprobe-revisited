"""[exp-AuditB chunk C] Level-1 lookups for Section 7 of paper/B/draft.md (read-only)."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for k in ["OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[k]="1"
os.environ["CUDA_VISIBLE_DEVICES"]=""
import pandas as pd, math
R=_AUDIT_ROOT + "/results/own/"
def r1(x,d=1): return f"{x:.{d}f}"
def ri(x): return int(math.floor(x+0.5))
A=pd.read_csv(R+"event_conditioned_A_base_rates.csv")
print("== A base rates (failed grasp attempt rows)"); print(A.to_string())
t2=pd.read_csv(R+"failure_types_t2_events.csv"); print("== T2 ALL"); print(t2[t2.suite=="ALL"][["type","n","with_event","no_event","t_event_over_limit_median_q25_q75"]].to_string())
t4=pd.read_csv(R+"failure_types_t4_auroc.csv")
x=t4[(t4.suite=="ALL")&(t4.detector.isin(["stac_single","stac_energy","samp_var","instr_gap"]))]
print("== T4 ALL K values",sorted(t4.K.astype(str).unique()))
print(x[x.K.astype(str).isin(["10","25%","0.25","25"])].pivot_table(index=["type","K"],columns="detector",values="auroc").to_string())
print(x[(x.type=="ALL_FAILURES")].to_string())
t5=pd.read_csv(R+"failure_types_t5_event_aligned.csv")
y=t5[(t5.detector=="stac_single")]
print("== T5 stac_single grasp offsets", y[(y.type=="grasp_fail")&(y.offset_calls.isin([-5,-1,0,1]))][["offset_calls","median_prank"]].to_string())
m=y[(y.type=="misplace")&(y.offset_calls.between(-10,10))]; print("misplace stac_single -10..10 min/max",m.median_prank.min(),m.median_prank.max())
y=t5[(t5.detector=="tce")]
print("== T5 tce grasp offsets", y[(y.type=="grasp_fail")&(y.offset_calls.isin([-5,-1,0,1]))][["offset_calls","median_prank"]].to_string())
m=y[(y.type=="misplace")&(y.offset_calls.between(-10,10))]; print("misplace tce -10..10 min/max",m.median_prank.min(),m.median_prank.max())
c=pd.read_csv(R+"failure_types_t6_band_clock_reference.csv"); print("== T6 clock stac_single"); print(c[c.detector=="stac_single"].to_string())
lt=pd.read_csv(R+"failure_types_t6_band_lead_time.csv"); print(lt[(lt.detector=="stac_single")&(lt.type=="ALL_FAILURES")].to_string())
cc=pd.read_csv(R+"failure_types_t6c_pre_event_vs_chance.csv"); print("== T6c stac_single"); print(cc[cc.detector=="stac_single"].to_string())
D=pd.read_csv(R+"event_conditioned_D_timing.csv"); print("== D timing"); print(D.T.to_string())
Ds=pd.read_csv(R+"event_conditioned_D_successes.csv"); print("== D successes"); print(Ds.to_string())
De=pd.read_csv(R+"event_conditioned_D_exclusions.csv"); print("== D exclusions"); print(De.to_string())
B=pd.read_csv(R+"event_conditioned_B_auroc.csv")
print("== B auroc populations",B.population.unique(), B.score.unique())
for pop in ["first_failed_grasp","first_failed_grasp_excl_post_grasp"]:
    b=B[(B.population==pop)&(B.pairing=="task")&(B.k.isin([1,2,3,5,8]))]
    print(pop); print(b.pivot_table(index="score",columns="k",values="auroc_x100").round(1).to_string())
    print(b[b.score=="stac"][["k","pairs","tasks"]].to_string())
    k13=b[b.k.isin([1,2,3])]; print("k1-3 all scores min/max",k13.auroc_x100.min(),k13.auroc_x100.max())
    k13=b[b.k.isin([1,2,3])&b.score.isin(["stac","full","safe_lstm","safe_mlp"])]; print("k1-3 four scores min/max",k13.auroc_x100.min(),k13.auroc_x100.max())
    k58=b[b.k.isin([5,8])]; print(k58.pivot_table(index="score",columns="k",values="auroc_x100").round(1).to_string())
Rf=pd.read_csv(R+"event_conditioned_B_reference.csv")
r2=Rf[(Rf.population=="first_failed_grasp")&(Rf.reference.str.startswith("R2"))&(Rf.k.isin([1,2,3]))]
print("== B_reference R2 k1-3"); print(r2.pivot_table(index="score",columns="k",values="auroc_x100").round(2).to_string())
print("populations R",Rf.population.unique())
C=pd.read_csv(R+"event_conditioned_C_trivial.csv")
c1=C[(C.definition=="label definition")&(C.check.str.startswith("C1 "))&(C.subset=="all")]
print("== C1"); print(c1[["k","auroc_x100","ci_lo","ci_hi"]].to_string())
