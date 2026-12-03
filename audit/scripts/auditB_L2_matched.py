"""[exp-AuditB] Level 2: matched pairs inside one scene, STAC-Single, from the valid episode npz files (own code).
Estimator taken (read, not imported) from scripts/rep_features.py / ownaudit_extra.py feats() (tce_k = mean over the
(H - r) x 7 overlap of (C_{k-1}[0, r:] - C_k[0, :H-r])^2 of chunks_env, r = replan; STAC-Single = cumsum tce) and
scripts/rep_analysis.py build_pairs/pair_stats/cut_of (pairs = every (failure, success) of the same scene's replicate
set; cut c = ceil(q * 500 / replan) calls; success at risk iff n_calls >= c; compare running max at call c - 1, ties 0.5;
bootstrap = initial states resampled within task). Own RNG default_rng(4242), B = 2000.
Writes scratch/auditB/l2_matched.tsv."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for k in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[k] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import json, math, collections
import numpy as np

RUN = _AUDIT_ROOT
rng = np.random.default_rng(4242)
B = 2000
sh = lambda t: t.split("/")[-1]


def tce_series(path, r):
    with np.load(path, allow_pickle=False) as z:
        c0 = np.asarray(z["chunks_env"][:, 0]).astype(np.float32)
    K, H, D = c0.shape
    t = np.zeros(K, np.float64)
    if K > 1:
        t[1:] = ((c0[:-1, r:] - c0[1:, :H - r]) ** 2).mean(axis=(1, 2))
    return np.maximum.accumulate(np.cumsum(t))


def load(d):
    return [json.loads(l) for l in open(f"{RUN}/{d}/episodes.jsonl")]


# SmolVLA exact-replicate set (same membership as in auditB_L2_outcomes.py: seeds 0, 2-5 + seed 1 where n_fixtures == 0)
cell = collections.defaultdict(dict)
for d in ("data/smolvla_nominal/campaign1_valid", "data/smolvla_nominal/campaign2_valid"):
    for r in load(d):
        if r["bench"] == "libero_10":
            assert str(r["gpu"]) == "1"
            cell[(sh(r["task"]), int(r["init"]))][int(r["seed"])] = (d, r)
nfix = collections.defaultdict(set)
for k, v in cell.items():
    nfix[k[0]].add(v[0][1].get("n_fixtures"))
SM = {}
for k, v in cell.items():
    seeds = [0, 2, 3, 4, 5] + ([1] if nfix[k[0]] == {0} else [])
    SM[k] = [v[s] for s in seeds]
PI = collections.defaultdict(list)
for r in load("data/pi05_nominal/campaign6_valid"):
    assert str(r["gpu"]) == "1"
    PI[(sh(r["task"]), int(r["init"]))].append(("data/pi05_nominal/campaign6_valid", r))

out = []


def run(name, cells, replan):
    keys = sorted(cells)
    tix = {t: i for i, t in enumerate(sorted({k[0] for k in keys}))}
    S = {}
    n_read = 0
    for k in keys:
        for d, r in cells[k]:
            if any(not rr["success"] for _, rr in cells[k]) and any(rr["success"] for _, rr in cells[k]):
                S[r["key"]] = tce_series(f"{RUN}/{d}/{r['file']}", replan); n_read += 1
    print(name, "npz read", n_read, flush=True)
    G = len(keys)
    gt = np.array([tix[k[0]] for k in keys])
    W = np.zeros((B, G))
    for t in np.unique(gt):
        ix = np.flatnonzero(gt == t)
        W[:, ix] = rng.multinomial(len(ix), np.full(len(ix), 1 / len(ix)), size=B)
    for q in (0.05, 0.10, 0.15, 0.25, 0.35, 0.50):
        c = max(1, math.ceil(q * 500 / replan))
        x, gi = [], []
        for i, k in enumerate(keys):
            F = [r for _, r in cells[k] if not r["success"]]
            Sx = [r for _, r in cells[k] if r["success"]]
            for f in F:
                for s in Sx:
                    sf, ss = S[f["key"]], S[s["key"]]
                    if len(ss) < c:
                        continue
                    assert len(sf) >= c
                    a, b = sf[c - 1], ss[c - 1]
                    x.append(1.0 if a > b else (0.5 if a == b else 0.0)); gi.append(i)
        x = np.array(x); gi = np.array(gi)
        Sg = np.bincount(gi, weights=x, minlength=G); Ng = np.bincount(gi, minlength=G).astype(float)
        bs = (W @ Sg) / (W @ Ng)
        lo, hi = np.percentile(bs, [2.5, 97.5])
        line = (f"{name} matched pairs STAC-Single q={q:.2f} (cut {c} calls)", f"{100*x.mean():.2f} [{100*lo:.1f}, {100*hi:.1f}]",
                f"{len(x)} pairs in {(Ng > 0).sum()} scenes")
        print(*line, sep="\t", flush=True)
        out.append(line)


run("SmolVLA E", SM, 10)
run("pi0.5", PI, 5)
with open(f"{RUN}/scratch/auditB/l2_matched.tsv", "w") as fh:
    fh.write("quantity\town_value\tnote\n")
    for l in out:
        fh.write("\t".join(l) + "\n")
