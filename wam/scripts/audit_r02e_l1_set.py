"""L1: arm A (seed 0) set, pairing with arm B, process split, Fisher / McNemar, P4. Read-only; prints JSON."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import glob, json, os, math
from collections import Counter, defaultdict
import numpy as np
from scipy.stats import fisher_exact, binomtest, chi2

RUN = _WM_RUN
out = {}


def recs(d):
    return [json.loads(l) for l in open(f"{RUN}/data/{d}/episodes.jsonl")]


A = recs("c3_campA_nas16_mon8")
B = recs("c3_campB_nas8")
for name, R, d in (("A", A, "c3_campA_nas16_mon8"), ("B", B, "c3_campB_nas8")):
    plan = [json.loads(l) for l in open(f"{RUN}/data/{d}/plan.jsonl")]
    pk = [p.get("key") for p in plan]
    keys = [r["key"] for r in R]
    o = dict(n=len(R), distinct=len(set(keys)), plan_n=len(pk), plan_distinct=len(set(pk)),
             eq_plan=set(keys) == set(pk), seeds=dict(Counter(r["seed"] for r in R)),
             error_fields=sum(1 for r in R if any(k.startswith("error") and r.get(k) for k in r)),
             end_reason=dict(Counter(r["end_reason"] for r in R)),
             fails=sum(not r["success"] for r in R),
             fail_by_task=dict(sorted(Counter(r["task_id"] for r in R if not r["success"]).items())),
             success_vs_end=sum(1 for r in R if bool(r["success"]) != (r["end_reason"] == "success")),
             pids=dict(Counter(r.get("pid") for r in R)))
    if name == "A":
        byp = defaultdict(list)
        for r in R:
            byp[r["pid"]].append(r)
        o["processes"] = {str(p): dict(n=len(v), first=min(x["time"] for x in v), last=max(x["time"] for x in v),
                                       inits=f"{min(x['init'] for x in v)}-{max(x['init'] for x in v)}",
                                       fails=sum(not x["success"] for x in v)) for p, v in byp.items()}
        o["wall_h"] = sum(r["wall_s"] for r in R) / 3600
        o["succ_median_steps"] = float(np.median([r["first_success_step"] for r in R if r["success"]]))
        o["fails_keys"] = sorted((r["task_id"], r["init"]) for r in R if not r["success"])
    out[name] = o
    # features
    for t in ("env7", "env6", "raw10"):
        tag = f"c3{name}_{t}"
        lab = {}
        for f in glob.glob(f"{RUN}/data/an/features/{tag}/metrics_logs/*.jsonl"):
            for l in open(f):
                d0 = json.loads(l)
                lab[d0["key"]] = bool(d0["success"])
        rk = {r["key"]: bool(r["success"]) for r in R}
        o[f"feat_{t}"] = dict(n=len(lab), keys_eq=set(lab) == set(rk), label_diff=sum(1 for k in lab if lab[k] != rk.get(k)))

# pairing
a = {r["key"]: bool(r["success"]) for r in A}
b = {r["key"]: bool(r["success"]) for r in B}
common = sorted(set(a) & set(b))
ss = sum(a[k] and b[k] for k in common); sf = sum(a[k] and not b[k] for k in common)
fs = sum((not a[k]) and b[k] for k in common); ff = sum((not a[k]) and (not b[k]) for k in common)
diff = 100 * (sum(a[k] for k in common) - sum(b[k] for k in common)) / len(common)
p_exact = binomtest(min(sf, fs), sf + fs, 0.5).pvalue
chi_cc = (abs(sf - fs) - 1) ** 2 / (sf + fs); p_cc = 1 - chi2.cdf(chi_cc, 1)
chi_n = (sf - fs) ** 2 / (sf + fs); p_n = 1 - chi2.cdf(chi_n, 1)
# paired bootstrap: keys resampled within task (as J1 did), 2000 draws
rng = np.random.default_rng(0)
bytask = defaultdict(list)
for k in common:
    bytask[int(k.split("/")[1].split("|")[0])].append(int(a[k]) - int(b[k]))
bt = []
for _ in range(2000):
    s, n = 0, 0
    for t, v in bytask.items():
        v = np.array(v)
        x = v[rng.integers(0, len(v), len(v))]
        s += x.sum(); n += len(v)
    bt.append(100 * s / n)
out["pair"] = dict(common=len(common), ss=ss, sf=sf, fs=fs, ff=ff, diff=diff, ci=[float(np.percentile(bt, 2.5)), float(np.percentile(bt, 97.5))],
                   mcnemar_exact=p_exact, mcnemar_cc=p_cc, mcnemar_nocc=p_n)
# process split (init 0-19 vs 20-49)
def split(R):
    e = [r for r in R if r["init"] < 20]; l = [r for r in R if r["init"] >= 20]
    fe, fl = sum(not r["success"] for r in e), sum(not r["success"] for r in l)
    return dict(early=f"{fe}/{len(e)}", late=f"{fl}/{len(l)}", p=fisher_exact([[fe, len(e) - fe], [fl, len(l) - fl]])[1])
out["split_A"] = split(A); out["split_B"] = split(B)
# P4 top-three shares
for name, R in (("A", A), ("B", B)):
    c = Counter(r["task_id"] for r in R if not r["success"])
    top = c.most_common(3); n = sum(c.values())
    out[f"top3_{name}"] = dict(top=top, share=100 * sum(v for _, v in top) / n, ties=c.most_common())
print(json.dumps(out, indent=1, default=str))
json.dump(out, open(RUN + "/worktrees/worldmodel/scripts/audit_r02e_l1_set.json", "w"), indent=1, default=str)
