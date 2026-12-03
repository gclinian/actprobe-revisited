"""[exp-AuditB] level-1 lookups for result-bearing numbers of paper/B/draft.md not in the patch list."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for k in ["OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[k]="1"
os.environ["CUDA_VISIBLE_DEVICES"]=""
import json, pandas as pd, numpy as np, glob
R=_AUDIT_ROOT
a4=pd.read_csv(f"{R}/results/rep/A4_matched_pairs.csv")
x=a4[(a4.detector=="stac_single")&(a4.fail_type=="ALL")].drop_duplicates(["window"])
print(x[["window","n_pairs","n_inits","share"]].to_string())
print("N0 rows",len(pd.read_csv(f"{R}/results/sensor/N0_status.csv")),"replan S0 rows",len(pd.read_csv(f"{R}/results/replan/S0_status.csv")))
def recs(d): return [json.loads(l) for l in open(f"{R}/data/{d}/episodes.jsonl")]
for d in ["smolvla_nominal/campaign1_valid","smolvla_nominal/campaign2_valid","smolvla_nominal/campaign4_valid","smolvla_nominal/campaign5","smolvla_nominal/campaign7","smolvla_nominal/campaign8","pi05_nominal/campaign6_valid"]:
    r=recs(d); print(d,len(r),"gpu1",sum(str(e.get("gpu"))=="1" for e in r),"errors",sum(e.get("error") is not None for e in r),"fail",sum(not e["success"] for e in r))
c1=recs("smolvla_nominal/campaign1_valid")
f=[e for e in c1 if not e["success"]]
import collections
print("fail n_calls by bench",{b:(min(e["n_calls"] for e in f if e["bench"]==b),max(e["n_calls"] for e in f if e["bench"]==b)) for b in set(e["bench"] for e in f)})
print("T by bench",{b:sorted(set(e["T"] for e in f if e["bench"]==b)) for b in set(e["bench"] for e in f)})
ep=pd.read_csv(f"{R}/results/rep/episodes.csv")
s=ep[(ep.campaign==2)&(ep.in_E==0)] if "in_E" in ep else None
print("non-E campaign-2 rows",len(s),"fixture disp mm min/median/max",(s.fixture_disp_max_m*1000).min(),(s.fixture_disp_max_m*1000).median(),(s.fixture_disp_max_m*1000).max())
print(ep.groupby(["campaign","in_E"]).size())
npz=sorted(glob.glob(f"{R}/data/smolvla_nominal/campaign1_valid/episodes/libero_10/*.npz"))[0]
z=np.load(npz,allow_pickle=True); print({k:z[k].shape for k in z.files if hasattr(z[k],"shape")})
