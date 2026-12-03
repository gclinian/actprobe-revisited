# [exp-Audit9a] fork S: look up / recompute REPORT.md section 2B numbers from rebuilt own-rollout result files.
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for v in ["OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[v]="1"
os.environ["CUDA_VISIBLE_DEVICES"]=""
import pandas as pd, numpy as np
R=_AUDIT_ROOT + "/results/"
pd.set_option("display.width",250)
d=pd.read_csv(R+"rep_decomp/decomp_smolvla.csv")
s=d[(d.detector=="stac_single")&(d.stat=="deterministic")&(d.q.isin([0.25,0.5]))]
print(s[["q","contrast","auroc","init_lo","init_hi","task_lo","task_hi"]].round(1).to_string())
# lost share inside scene, five detectors
rows=[]
for q in [0.25,0.5]:
    for det,st in [("stac_single","deterministic"),("full","seed_mean"),("feat_only","seed_mean"),("safe_mlp","seed_mean"),("safe_lstm","seed_mean")]:
        x=d[(d.detector==det)&(d.stat==st)&(d.q==q)].set_index("contrast").auroc
        rows.append((q,det,x["a"],x["b"],x["c"],x["b-c"] if "b-c" in x else np.nan,100*(1-(x["b"]-50)/(x["a"]-50))))
print(pd.DataFrame(rows,columns=["q","det","a","b","c","b-c","lost%"]).round(1).to_string())
print(sorted(d.detector.unique()), sorted(d.stat.unique()), sorted(d.contrast.unique()))
pdf=pd.read_csv(R+"rep_probes/paired_diff.csv")
x=pdf[(pdf.stat=="seed_mean")&(pdf.fail_type=="ALL")]
print(x[["window","n_pairs","detector","diff_vs_stac_single","init_lo","init_hi","task_lo","task_hi"]].assign(**{c:x[c]*100 for c in ["diff_vs_stac_single","init_lo","init_hi","task_lo","task_hi"]}).round(1).to_string())
sw=pd.read_csv(R+"rep_probes_sweep/test_results.csv")
print(sw[["rule","level","window","n_pairs","share","stac","diff","diff_init_lo","diff_init_hi","diff_task_lo","diff_task_hi"]].assign(**{c:sw[c]*100 for c in ["share","stac","diff","diff_init_lo","diff_init_hi","diff_task_lo","diff_task_hi"]}).round(2).to_string())
tr=pd.read_csv(R+"rep_probes_sweep/transparency_test_all_configs.csv")
for w,g in tr.groupby("window"): print("sweep",w,len(g),"n>0:",(g["diff"]>0).sum(),"max",round(g["diff"].max()*100,2))
tu=pd.read_csv(R+"rep_tube/matched_pairs_diff_vs_stac.csv")
print(tu[(tu.score=="tube_all_hold")&(tu.fail_type=="ALL")&tu.window.isin(["q=0.25","q=0.50","q=0.5"])][["window","n_pairs","diff","diff_init_lo","diff_init_hi"]].to_string())
a1=pd.read_csv(R+"rep/A1_icc.csv"); print(a1[["task","icc_pair","icc_pair_init_lo","icc_pair_init_hi"]].tail(2).to_string())
a2=pd.read_csv(R+"rep/A2_reference_auroc.csv"); print(a2[["score","m","auroc","init_lo","init_hi"]].to_string())
s3=pd.read_csv(R+"perturb/S3_different_noise.csv"); print(s3[s3.group=="pooled"][["level","icc_cross","icc_among"]].to_string())
s4=pd.read_csv(R+"perturb/S4_replicate_reference.csv"); print(s4[["level","m","auroc"]].to_string())
pm=pd.read_csv(R+"pre/main/metrics.csv"); print(pm[(pm.subset=="all")][["signal","model","auroc"]].to_string())
s2=pd.read_csv(R+"perturb/S2_same_noise.csv"); print(s2.T.to_string())
ep=pd.read_csv(R+"rep_pi05/episodes.csv"); c=ep[ep.group=="campaign"]; print("pi05 campaign",len(c),c.fail.sum(),round(100*c.success.mean(),2)); print(c.groupby("task").fail.sum().sort_values().tail(3))
pa1=pd.read_csv(R+"rep_pi05/campaign_A1_icc.csv"); print(pa1[["task","icc_pair","icc_pair_init_lo","icc_pair_init_hi"]].tail(2).to_string())
pa2=pd.read_csv(R+"rep_pi05/campaign_A2_reference_auroc.csv"); print(pa2[["score","auroc"]].to_string())
pa4=pd.read_csv(R+"rep_pi05/campaign_A4_matched_pairs.csv"); print(pa4[(pa4.detector=="stac_single")&(pa4.fail_type=="ALL")][["window","n_pairs","share","init_lo","init_hi","task_lo","task_hi","pairs"]].to_string())
ra4=pd.read_csv(R+"rep/A4_matched_pairs.csv"); print(ra4[(ra4.detector=="stac_single")&(ra4.fail_type=="ALL")&ra4.window.isin(["q=0.25","q=0.50"])][["window","n_pairs","share","init_lo","init_hi","pairs"]].to_string())
p2=pd.read_csv(R+"rep_pi05/campaign_P2_correlation.csv"); print(p2.tail(2).T.to_string())
r2=pd.read_csv(R+"replan/S2_icc.csv"); print(r2[r2.scope=="pooled"][["icc_r5","icc_r5_init_lo","icc_r5_init_hi"]])
r1=pd.read_csv(R+"replan/S1_failure_rate.csv"); print(r1[r1.scope=="pooled"][["fail_r5","fail_r10_matched","diff_r5_minus_r10_matched","diff_r5_minus_r10_matched_init_lo","diff_r5_minus_r10_matched_init_hi"]])
ea=pd.read_csv(R+"own/event_conditioned_A_base_rates.csv"); print(ea[ea.suite=="ALL"][["anomaly","% succ with"]].to_string())
eb=pd.read_csv(R+"own/event_conditioned_B_auroc.csv"); print(eb.population.unique()); 
z=eb[(eb.pairing=="task")&eb.k.isin([1,2,3])]; print(z.groupby("population").auroc_x100.agg(["min","max"]))
er=pd.read_csv(R+"own/event_conditioned_B_reference.csv"); z=er[er.reference.str.startswith("R2")&er.k.isin([1,2,3])&(er.population=="first_failed_grasp")]; print(z.groupby("score").auroc_x100.agg(["min","max"]))
dt=pd.read_csv(R+"own/event_conditioned_D_timing.csv"); print(dt[["variant","failures","n","excess_pp","pct_event_to_timer","pct_not_before_timer"]].to_string())
ds=pd.read_csv(R+"own/event_conditioned_D_successes.csv"); print(ds[["variant","outcome","subset","n","% alarmed (band)"]].to_string())
om=pd.read_csv(R+"own/audit/metrics_summary.csv"); z=om[(om.benchmark=="libero_spatial")&(om.protocol=="seen")&(om.detector=="task_prior")].iloc[0]; print("spatial success %",100*z.n_succ/(z.n_succ+z.n_fail), 90-100*z.n_succ/(z.n_succ+z.n_fail))
g=pd.read_csv(R+"review_controls/C1_gate.csv"); print(g.iloc[:,:13].to_string())
