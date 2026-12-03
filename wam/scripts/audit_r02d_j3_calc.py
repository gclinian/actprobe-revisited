"""Pass 2B part 2, fork J3: own minimal computations for section 0 / section 3 / sections 4-5 (arm B and arm A 200).
Single process, one thread. Prints a JSON of values used in scripts/audit_r02d_j3_rows.py."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import glob, json, math, os, collections
import numpy as np, pandas as pd

RUN = _WM_RUN
W = RUN + "/worktrees/worldmodel"
out = {}


def feats(tag):
    E = []
    for f in sorted(glob.glob(f"{RUN}/data/an/features/{tag}/metrics_logs/*.jsonl")):
        for l in open(f):
            d = json.loads(l)
            E.append(d)
    return E


def U(p, n):
    p, n = np.asarray(p, float), np.asarray(n, float)
    return sum(((x > n).sum() + 0.5 * (x == n).sum()) for x in p), len(p) * len(n)


def ratio_early(tag):
    E = feats(tag)
    tmax = collections.defaultdict(int)
    for e in E:
        tmax[e["task_id"]] = max(tmax[e["task_id"]], len(e["steps"]))
    rows = []
    for e in E:
        c = min(len(e["steps"]), max(1, math.ceil(0.25 * tmax[e["task_id"]])))
        st = e["steps"][:c]
        tce = np.mean([s["chunk_mse"] for s in st[1:]]) if c > 1 else np.nan
        acm = np.mean([s["action_norm"] for s in st])
        rows.append((e["task_id"], int(not e["success"]), tce, acm))
    d = pd.DataFrame(rows, columns=["task", "fail", "tce", "acm"])
    res = {}
    for sig in ("tce", "acm"):
        x = d.dropna(subset=[sig])
        r = x[x.fail == 1][sig].median() / x[x.fail == 0][sig].median()
        Us = Ns = 0
        for t, g in x.groupby("task"):
            u, n = U(g[g.fail == 1][sig], g[g.fail == 0][sig])
            Us += u; Ns += n
        res[sig] = (round(float(r), 4), round(100 * Us / Ns, 2) if Ns else None)
    res["n"] = len(d); res["fail"] = int(d.fail.sum())
    return res


out["ratio_c3B_env7"] = ratio_early("c3B_env7")
out["ratio_c3A_env7"] = ratio_early("c3A_env7")

# episodes
B = [json.loads(l) for l in open(f"{RUN}/data/c3_campB_nas8/episodes.jsonl")]
out["B_n"], out["B_fail"] = len(B), sum(not e["success"] for e in B)
out["B_fail_by_task"] = dict(sorted(collections.Counter(e["task_id"] for e in B if not e["success"]).items()))
out["B_first363_fail"] = sum(not e["success"] for e in B[:363])
out["B_first363_by_task"] = dict(sorted(collections.Counter(e["task_id"] for e in B[:363] if not e["success"]).items()))
# arm A as in the analysed feature set (200)
EA = feats("c3A_env7")
out["A_feat_n"], out["A_feat_fail"] = len(EA), sum(not e["success"] for e in EA)

# timeliness arm B (pooled by counts, as F2 did)
d = pd.read_csv(f"{W}/results/an/c3B_env7/timeliness.csv")
d = d[(d.protocol == "B") & (d.kind == "seen") & (d.task == "ALL")]
def pooled(det, col_share, col_fa):
    x = d[d.detector == det]
    return (100 * (x[col_share] * x.n_fail_medsucc).sum() / x.n_fail_medsucc.sum(),
            100 * (x[col_fa] * x.n_succ).sum() / x.n_succ.sum(), len(x))
out["B_early_actprobe"] = pooled("actprobe", "full_share_fail_before_medsucc", "full_false_alarm_rate_any")
out["B_early_clock"] = pooled("clock", "full_share_fail_before_medsucc", "full_false_alarm_rate_any")
out["B_early_official"] = pooled("actprobe", "share_fail_before_medsucc", "false_alarm_rate_any")

# folds of arm B
fb = pd.read_csv(f"{W}/results/an/c3B_env7/folds_B.csv")
fa = pd.read_csv(f"{W}/results/an/c3B_env7/folds_A.csv")
out["B_folds_B_fail_test"] = fb[["kind", "fold", "fail_test", "fail_val", "n_test"]].values.tolist()
out["B_folds_A"] = fa[["kind", "fold", "n_test", "fail_test", "fail_val", "fail_train"]].values.tolist()

# protocol-A arm B metrics (seed-0 cohort = all 500 here; per run mean)
m = pd.read_csv(f"{W}/results/an/c3B_env7/metrics.csv")
def sel(prot, kind, det, metric):
    return m[(m.protocol == prot) & (m.kind == kind) & (m.detector == det) & (m.metric == metric) & np.isclose(m.q, 0.25) & (m.subset == "all")]
for det in ("actprobe", "stac", "task_prior", "clock"):
    for met in ("auroc", "auroc_same_task"):
        s = sel("B", "seen", det, met)
        out[f"B_{det}_{met}_pp"] = round(100 * s.U.sum() / s.n_pairs.sum(), 3)
        s = sel("A", "allseen", det, met)
        if len(s):
            out[f"A_{det}_{met}_mean"] = (round(s.value.mean(), 3), round(s.value.std(ddof=0), 3), len(s))
for met in ("f1_a015", "tdet_a015"):
    s = sel("B", "seen", "actprobe", met)
    out[f"B_actprobe_{met}"] = (round(s.value.mean(), 4), round(s.value.std(ddof=0), 4), len(s))

# paired c3A vs c3B
pa = pd.read_csv(f"{W}/results/an/paired/c3A__c3B.csv")
out["paired_cols"] = pa.columns.tolist()[:30]
out["paired_n"] = len(pa)
print(json.dumps(out, indent=1, default=str))
json.dump(out, open(W + "/scripts/audit_r02d_j3_calc.json", "w"), indent=1, default=str)
