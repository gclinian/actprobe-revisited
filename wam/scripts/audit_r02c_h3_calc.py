"""Pass 2B fork H3: minimal own recomputation for the P15 result cell (complete pi0.5 set pi05_full) and the P16
registration facts. Prints JSON; read-only."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv, glob, gzip, json, math
from collections import Counter, defaultdict
import numpy as np

RUN = _WM_RUN
W = RUN + "/worktrees/worldmodel"
out = {}

# ---- set: success / failures / per task (list.jsonl and feature files)
L = [json.loads(l) for l in open(RUN + "/data/an/pi05_full/list.jsonl")]
out["n"] = len(L)
out["n_keys"] = len({x["key"] for x in L})
out["fail"] = sum(not x["success"] for x in L)
out["succ_pct"] = round(100 * (len(L) - out["fail"]) / len(L), 2)
ft = Counter(x["task_id"] for x in L if not x["success"])
out["fail_by_task"] = dict(sorted(ft.items()))
top = ft.most_common(3)
out["top3"] = top
out["top3_share"] = round(100 * sum(v for _, v in top) / out["fail"], 2)
out["gpu"] = dict(Counter(str(x["gpu"]) for x in L))
s0 = [x for x in L if int(x["seed"]) == 0]
out["seed0_n"], out["seed0_fail"] = len(s0), sum(not x["success"] for x in s0)

# ---- features: TCE same-task before the median success length
eps = []
for f in glob.glob(f"{RUN}/data/an/features/pi05_full/metrics_logs/task_*.jsonl"):
    t = int(f.split("_")[-1][:-6])
    for line in open(f):
        d = json.loads(line)
        d["task"] = t
        eps.append(d)
out["feat_n"], out["feat_fail"] = len(eps), sum(not e["success"] for e in eps)
medlen = {}
for t in set(e["task"] for e in eps):
    medlen[t] = float(np.median([len(e["steps"]) for e in eps if e["task"] == t and e["success"]]))


def U(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    return sum(((p > neg).sum() + 0.5 * (p == neg).sum()) for p in pos), len(pos) * len(neg)


def same_task(vals):  # vals: list of (task, y, v)
    uu = pp = 0.0
    for t in set(a for a, _, _ in vals):
        u, p = U([v for a, y, v in vals if a == t and y == 1], [v for a, y, v in vals if a == t and y == 0])
        uu += u
        pp += p
    return 100 * uu / pp


for rule in ("floor", "ceil"):
    vals = []
    for e in eps:
        m = medlen[e["task"]]
        c = int(math.floor(m) if rule == "floor" else math.ceil(m))
        c = max(2, min(len(e["steps"]), c))
        x = [s["chunk_mse"] for s in e["steps"][1:c]]
        vals.append((e["task"], int(not e["success"]), float(np.mean(x))))
    out[f"tce_same_before_med_{rule}"] = round(same_task(vals), 2)

# ---- protocol B seen, pair-pooled from window scores
rows = defaultdict(list)
with gzip.open(RUN + "/data/an/pred/pi05_full/window_scores_B.csv.gz", "rt") as f:
    for r in csv.DictReader(f):
        if r["kind"] != "seen":
            continue
        rows[(r["detector"], r["fold"], r["seed"])].append((r["task_id"], int(r["label"]), float(r["v_q025"])))


def pooled(det, same=False):
    uu = pp = 0.0
    for (d, fo, se), v in rows.items():
        if d != det:
            continue
        if same:
            for t in set(a for a, _, _ in v):
                u, p = U([x for a, y, x in v if a == t and y == 1], [x for a, y, x in v if a == t and y == 0])
                uu += u
                pp += p
        else:
            u, p = U([x for _, y, x in v if y == 1], [x for _, y, x in v if y == 0])
            uu += u
            pp += p
    return round(100 * uu / pp, 3)


for det in ("actprobe", "task_prior", "stac"):
    out[f"B_{det}_pooled"] = pooled(det)
    out[f"B_{det}_same"] = pooled(det, True)
out["B_nruns"] = Counter(d for d, _, _ in rows)

# ---- bootstrap rows cited
bs = {}
for r in csv.DictReader(open(W + "/results/an/pi05_full/bootstrap.csv")):
    if r["protocol"] == "B" and r["kind"] == "seen" and r["q"] in ("0.25",) and r["subset"] == "all":
        bs[(r["detector"], r["metric"])] = (round(float(r["point"]), 2), round(float(r["init_lo"]), 2), round(float(r["init_hi"]), 2))
out["bootstrap"] = {f"{k[0]}|{k[1]}": v for k, v in bs.items() if k[0] in ("actprobe", "actprobe - stac", "actprobe - task_prior")}
wc = list(csv.DictReader(open(W + "/results/an/pi05_full/window_check.csv")))
out["window_check"] = [{k: r[k] for k in r if r[k] not in ("", None)} for r in wc][:6]

# ---- protocol A (seed-0) from metrics.csv per-run rows
M = list(csv.DictReader(open(W + "/results/an/pi05_full/metrics.csv")))
def mrows(prot, kind, det, metric):
    return [float(r["value"]) for r in M if r["protocol"] == prot and r["kind"] == kind and r["detector"] == det
            and r["metric"] == metric and abs(float(r["q"]) - 0.25) < 1e-9 and r["subset"] == "all" and r["value"] not in ("", "nan")]
for det in ("actprobe", "task_prior", "stac"):
    for met in ("auroc", "auroc_same_task"):
        v = np.array(mrows("A", "allseen", det, met))
        out[f"A_{det}_{met}"] = (round(float(v.mean()), 2), round(float(v.std()), 2), len(v)) if len(v) else None

# ---- shipped pi0 detector on pi05_full (per-checkpoint rows of the transfer file)
T = list(csv.DictReader(open(W + "/results/an/transfer/pi0_bundled__pi05_full.csv")))
def tsel(det, norm, inputs="full"):
    return [r for r in T if r["detector"] == det and r["norm"] == norm and r["inputs"] == inputs]
for norm in ("src", "dst"):
    for inputs in ("full", "noact", "zero_act", "no_action"):
        rr = tsel("actprobe", norm, inputs)
        if rr:
            p = np.array([float(r["auroc_q025"]) for r in rr]); s = np.array([float(r["same_task_q025"]) for r in rr])
            out[f"ship_{norm}_{inputs}"] = (round(p.mean(), 2), round(p.std(), 2), round(s.mean(), 2), round(s.std(), 2), len(rr))
out["ship_inputs_values"] = sorted(set((r["detector"], r["norm"], r["inputs"]) for r in T))
out["ship_rate_spearman"] = sorted(set(r["rate_spearman"] for r in T))

# ---- P16: arm B seed 0, first 363 records
B = [json.loads(l) for l in open(RUN + "/data/c3_campB_nas8/episodes.jsonl")]
b = B[:363]
out["P16_n363_fail"] = sum(not e["success"] for e in b)
out["P16_fail_by_task"] = dict(sorted(Counter(e["task_id"] for e in b if not e["success"]).items()))
out["P16_rec363_time"] = b[-1].get("time")
out["P16_rec364_time"] = B[363].get("time") if len(B) > 363 else None
out["P16_seeds_in_363"] = dict(Counter(e.get("seed") for e in b))
out["B_total_now"] = len(B)
s1 = RUN + "/data/c3_campB_nas8_s1/episodes.jsonl"
import os
out["s1_exists"] = os.path.exists(s1)
if out["s1_exists"]:
    S1 = [json.loads(l) for l in open(s1)]
    out["s1_n"] = len(S1)
    out["s1_first_time"] = S1[0].get("time") if S1 else None
print(json.dumps(out, default=str, indent=0))
