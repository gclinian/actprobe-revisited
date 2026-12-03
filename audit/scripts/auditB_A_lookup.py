"""[exp-AuditB chunk A] Level-1 lookups for the chunk-A patch rows (own code; read-only). Prints key=value lines
to scratch/auditB/A_lookup.txt."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for k in ["OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[k]="1"
os.environ["CUDA_VISIBLE_DEVICES"]=""
import json, re, math
import pandas as pd, numpy as np
R=_AUDIT_ROOT + "/results/"
out=[]
def P(k,v): out.append(f"{k} = {v}")
def rd(f): return pd.read_csv(R+f)
# decomp
d=rd("rep_decomp/decomp_smolvla.csv")
P("decomp detectors",sorted(d.detector.unique())); P("decomp stats",sorted(d.stat.unique()))
for q in [0.25,0.5]:
    s=d[(d.detector=="stac_single")&(d.q==q)&(d.stat=="deterministic")]
    for c in ["a","b","c","d","e","f","g","h","g_high"]:
        r=s[s.contrast==c]
        if len(r): r=r.iloc[0]; P(f"decomp stac q{q} {c}",f"{r.auroc:.4f} [{r.init_lo:.4f},{r.init_hi:.4f}] n={r.n_pairs}")
# share lost per detector
rows=[]
for (det,stat),g in d.groupby(["detector","stat"]):
    for q in [0.25,0.5]:
        gg=g[g.q==q]
        if not set(["a","b","c"])<=set(gg.contrast): continue
        a=gg[gg.contrast=="a"].auroc.iloc[0]; b=gg[gg.contrast=="b"].auroc.iloc[0]
        P(f"share lost {det}/{stat} q{q}",f"a={a:.3f} b={b:.3f} lost=(a-b)/(a-50)={(a-b)/(a-50)*100:.2f}%")
print("contrasts",sorted(d.contrast.unique()))
# A1 icc
a1=rd("rep/A1_icc.csv"); p=a1[a1.task=="pooled"].iloc[0]
P("A1 pooled",f"{p.icc_pair:.5f} [{p.icc_pair_init_lo:.5f},{p.icc_pair_init_hi:.5f}] eps={p.n_episodes} fail={p.n_fail}")
t=a1[a1.task!="pooled"]; P("A1 per task min-max",f"{t.icc_pair.min():.4f}-{t.icc_pair.max():.4f}")
a2=rd("rep/A2_reference_auroc.csv").set_index("score")
for s in a2.index: r=a2.loc[s]; P(f"A2 {s}",f"{100*r.auroc:.3f} [{100*r.init_lo:.3f},{100*r.init_hi:.3f}]")
oc=rd("rep/A2_oracle_ceiling.csv"); P("A2 ceiling",list(zip(oc.model,oc.auroc.round(4))))
a3=rd("rep/A3_fixture_shift.csv")
for _,r in a3[a3.subset.str.contains("all|tertile")].iterrows(): P(f"A3 {r.group}|{r.subset}",f"D1={100*r.D1:.2f} DE={100*r.DE:.2f} d={100*r.d:.3f} [{100*r.d_init_lo:.3f},{100*r.d_init_hi:.3f}]")
a4=rd("rep/A4_matched_pairs.csv")
for w in ["q=0.25","q=0.50","q=0.35","q=0.15"]:
    r=a4[(a4.detector=="stac_single")&(a4.window==w)&(a4.fail_type=="ALL")]
    for _,x in r.iterrows(): P(f"A4 stac {w} {x.pairs}",f"{100*x.share:.3f} [{100*x.init_lo:.3f},{100*x.init_hi:.3f}] n={x.n_pairs} inits={x.n_inits}")
kd=rd("rep/A1_k_distribution.csv"); kk=kd[(kd.scope=="pooled")&(kd.n_replicates==5)]
P("kdist pooled n5",dict(zip(kk.k,kk.observed)))
# perturb
s3=rd("perturb/S3_different_noise.csv"); s3p=s3[s3.group=="pooled"]
for _,r in s3p.iterrows(): P(f"S3 pooled level {r.level}",f"icc_cross={r.icc_cross:.5f} among={r.icc_among:.5f} d={100*r.d:.3f}")
s2=rd("perturb/S2_same_noise.csv")
for _,r in s2.iterrows(): P(f"S2 {r.level_um}",f"dis={100*r.dis_vs_level0:.2f} [{100*r.dis_vs_level0_init_lo:.2f},{100*r.dis_vs_level0_init_hi:.2f}] fresh={100*r.fresh_noise_level0_vs_s2_5:.3f}")
s4=rd("perturb/S4_replicate_reference.csv")
for _,r in s4.iterrows(): P(f"S4 {r.level} m{r.m}",f"{100*r.auroc:.4f}")
s1=rd("perturb/S1_rerun_floor.csv"); P("S1",list(zip(s1.stat.fillna(''),s1['count'])) )
P("S1 tasks",s1[s1.by=="task"][["value","identical"]].values.tolist())
# sensor
n2=rd("sensor/N2_same_noise.csv"); r=n2[n2.scope=="pooled"].iloc[0]
P("N2 pooled",f"disagree={100*r.disagree:.3f} fresh={100*r.fresh_noise_same_scenes:.3f} SF={r.flips_SF} FS={r.flips_FS}")
n3=rd("sensor/N3_icc.csv"); r=n3[n3.scope=="pooled"].iloc[0]; P("N3 pooled icc_noisy",f"{r.icc_noisy:.5f} clean_matched={r.icc_clean_matched:.5f}")
# replan
s2r=rd("replan/S2_icc.csv"); r=s2r[s2r.scope=="pooled"].iloc[0]; P("replan icc_r5",f"{r.icc_r5:.5f}")
# pi05
e=rd("rep_pi05/episodes.csv"); P("pi05 episodes",f"n={len(e)} fail={e.fail.sum()} succ%={100*e.success.mean():.3f} fail%={100*e.fail.mean():.3f} source_dirs={e.source_dir.unique().tolist()} campaigns={e.campaign.unique().tolist()}")
pa=rd("rep_pi05/campaign_A1_icc.csv"); r=pa[pa.task=="pooled"].iloc[0]; P("pi05 A1 pooled",f"{r.icc_pair:.5f} [{r.icc_pair_init_lo:.5f},{r.icc_pair_init_hi:.5f}] fail={r.n_fail}")
p2=rd("rep_pi05/campaign_P2_correlation.csv"); r=p2[p2.task=="pooled"].iloc[0]; P("pi05 P2 pooled spearman",f"{r.spearman:.5f} [{r.spearman_lo:.5f},{r.spearman_hi:.5f}]")
pa4=rd("rep_pi05/campaign_A4_matched_pairs.csv")
for w in ["q=0.25","q=0.50"]:
    x=pa4[(pa4.detector=="stac_single")&(pa4.window==w)&(pa4.fail_type=="ALL")]
    for _,y in x.iterrows(): P(f"pi05 A4 {w} {y.get('pairs','')}",f"{100*y.share:.3f} [{100*y.init_lo:.3f},{100*y.init_hi:.3f}] n={y.n_pairs} inits={y.n_inits}")
# per task failures pi05
ft=e.groupby("task").fail.agg(["sum","count"]); P("pi05 failures per task",ft.sort_values("sum").to_dict())
# event conditioned
A=rd("own/event_conditioned_A_base_rates.csv"); x=A[A.suite=="ALL"]
for _,r in x.iterrows(): P(f"A base {r.anomaly[:60]}",f"%succ={r['% succ with']} Pfail_with={r['P(fail given with) %']} Pfail_none={r['P(fail given none) %']} n_with={r['rollouts with']}")
B=rd("own/event_conditioned_B_auroc.csv")
for pop in ["first_failed_grasp","first_failed_grasp_excl_post_grasp"]:
    s=B[(B.population==pop)&(B.pairing=="task")&(B.k.isin([1,2,3]))]
    P(f"B {pop} k1-3 all scores",f"{s.auroc_x100.min():.3f}-{s.auroc_x100.max():.3f}")
Rf=rd("own/event_conditioned_B_reference.csv"); P("Bref refs",Rf.reference.unique().tolist()); P("Bref scores",Rf.score.unique().tolist())
for pop in Rf.population.unique():
    s=Rf[(Rf.population==pop)&(Rf.k.isin([1,2,3]))&(Rf.reference.str.startswith("R2"))]
    for sc,g in s.groupby("score"): P(f"Bref R2 {pop} {sc} k1-3",f"{g.auroc_x100.min():.3f}-{g.auroc_x100.max():.3f}")
D=rd("own/event_conditioned_D_timing.csv")
for _,r in D.iterrows(): P(f"D {r.variant[:20]}|{r.failures}",f"n={r.n} before={r.pct_before_event_and_timer:.3f} excess={r.excess_pp:.3f} [{r.excess_ci_lo:.3f},{r.excess_ci_hi:.3f}] ev2timer={r.pct_event_to_timer:.3f} notbefore={r.pct_not_before_timer:.3f}")
# C2
c2=rd("review_controls/C2_all_five_attempts.csv")
for _,r in c2[c2.d_saved.notna()].iterrows(): P(f"C2 {r.budget} {r.monitor} {r.variant[:6]} {r.rule_3_5}",f"dsaved={100*r.d_saved:.3f} [{100*r.d_saved_init_lo:.3f},{100*r.d_saved_init_hi:.3f}] dlost={100*r.d_lost:.3f} [{100*r.d_lost_init_lo:.3f},{100*r.d_lost_init_hi:.3f}]")
c5=rd("review_controls/C5_robustness.csv")
for _,r in c5.iterrows(): P(f"C5 {r.variant}",f"icc={r.icc:.5f} [{r.icc_init_lo:.5f},{r.icc_init_hi:.5f}] m1={100*r.auc_m1:.3f}")
# metrics_summary
m=rd("own/audit/metrics_summary.csv")
def ms(bench,det,window,subset="atrisk",pooling="within",protocol="seen"):
    x=m[(m.benchmark==bench)&(m.detector==det)&(m.window==window)&(m.subset==subset)&(m.pooling==pooling)&(m.protocol==protocol)]
    return x
P("ms subsets",m.subset.unique().tolist()); P("ms poolings",m.pooling.unique().tolist()); P("ms protocols",m.protocol.unique().tolist()); P("ms windows",m.window.unique().tolist())
P("ms detectors",m.detector.unique().tolist())
for b_ in ["all40","libero_10","libero_spatial","libero_goal","libero_object"]:
    x=m[(m.benchmark==b_)&(m.detector=="task_prior")&(m.protocol=="seen")&(m.window=="q025")&(m.subset=="all")&(m.pooling=="pooled")]
    for _,r in x.iterrows(): P(f"ms task_prior {b_}",f"n_fail={r.n_fail} n_succ={r.n_succ} rate={100*r.n_fail/(r.n_fail+r.n_succ):.3f}")
for det in ["stac_single","hs0_logreg","init_knn","stac_energy","stac_multi"]:
    for w in ["q025","q050","q075"]:
        x=ms("libero_10",det,w)
        for _,r in x.iterrows(): P(f"ms L10 {det} {w} atrisk within",f"value={100*r.value:.3f} mean={100*r['mean']:.3f}")
x=m[(m.benchmark=="libero_10")&(m.window=="q075")&(m.subset=="atrisk")&(m.pooling=="within")&(m.protocol=="seen")]
P("ms L10 q075 max over detectors",x[["detector","mean","value","ens"]].sort_values("mean").tail(5).values.tolist())
x=m[(m.benchmark=="libero_10")&(m.window=="q050")&(m.subset=="atrisk")&(m.pooling=="within")&(m.protocol=="seen")]
P("ms L10 q050 all",x[["detector","mean","value"]].sort_values("mean").tail(8).values.tolist())
# repeatability
rp=rd("own/repeatability.csv")
for _,r in rp.iterrows(): P(f"rep {r.level} {r.scope}",f"icc={r.icc:.5f} [{r.icc_ci_init_lo:.5f},{r.icc_ci_init_hi:.5f}] agree={100*r.agree_twins:.3f} expect={100*r.agree_diff_init_expected:.3f} twin_auroc={100*r.twin_auroc:.3f} n={r.n_pairs}")
ti=json.load(open(R+"own/twin_identity.json")); P("twin_identity counts",ti["counts"]); P("twin_identity keys",list(ti.keys()))
for k in ti:
    if k not in ("counts","max_abs_diff"): P(f"twin_identity {k}",str(ti[k])[:300])
ts=json.load(open(R+"own/task_stats_v3.json")); fr=[1-v["n_success"]/v["n"] for v in ts.values()]
P("task_stats per-task fail min-max",f"{100*min(fr):.2f}-{100*max(fr):.2f} ntasks={len(fr)}")
# rep episodes
ep=rd("rep/episodes.csv"); E=ep[ep.in_E==1]; P("rep in_E",f"n={len(E)} fail={E.fail.sum()} rate={100*E.fail.mean():.3f}")
c1s0=ep[(ep.campaign==1)&(ep.seed==0)]; P("rep campaign1 seed0",f"n={len(c1s0)} fail={c1s0.fail.sum()} rate={100*c1s0.fail.mean():.3f}")
sE=E[E.success==1]; P("rep max_steps/median T succ",f"{(sE.max_steps/sE.T_steps.median()).iloc[0]:.4f} medianT={sE.T_steps.median()}")
# pre
pm=rd("pre/main/metrics.csv"); P("pre cols",pm.columns.tolist()); 
open(_AUDIT_ROOT + "/scratch/auditB/A_lookup.txt","w").write("\n".join(out))
print(len(out))
