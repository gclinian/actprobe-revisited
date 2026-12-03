"""[exp-AuditB] Level 2: difference π0.5 − SmolVLA of matched-pair shares (own code, built on auditB_L2_matched.py);
bootstrap over the 500 common scenes (task-stratified), same weights for both policies (paired) and independent weights.
Original docstring: matched pairs inside one scene, STAC-Single, from the valid episode npz files (own code).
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


def pairs(cells, replan, q):
    keys = sorted(cells); c = max(1, math.ceil(q * 500 / replan)); Sg = {}; Ng = {}
    for k in keys:
        F = [(d, r) for d, r in cells[k] if not r["success"]]; Sx = [(d, r) for d, r in cells[k] if r["success"]]
        if not F or not Sx: continue
        ser = {r["key"]: tce_series(f"{RUN}/{d}/{r['file']}", replan) for d, r in F + Sx}
        for _, f in F:
            for _, s in Sx:
                sf, ss = ser[f["key"]], ser[s["key"]]
                if len(ss) < c: continue
                a, b = sf[c - 1], ss[c - 1]
                Sg[k] = Sg.get(k, 0) + (1.0 if a > b else (0.5 if a == b else 0.0)); Ng[k] = Ng.get(k, 0) + 1
    return Sg, Ng
keys = sorted(set(SM) & set(PI)); assert len(keys) == 500
tix = {t: i for i, t in enumerate(sorted({k[0] for k in keys}))}; gt = np.array([tix[k[0]] for k in keys])
def W():
    w = np.zeros((B, len(keys)))
    for t in np.unique(gt):
        ix = np.flatnonzero(gt == t); w[:, ix] = rng.multinomial(len(ix), np.full(len(ix), 1 / len(ix)), size=B)
    return w
W1, W2 = W(), W()
with open(f"{RUN}/scratch/auditB/l2_diff.tsv", "w") as fh:
    fh.write("q\tsmolvla\tpi05\tdiff_pi05_minus_smolvla\tpaired_CI\tindependent_CI\n")
    for q in (0.25, 0.50):
        a = pairs(SM, 10, q); b = pairs(PI, 5, q)
        vec = lambda d: np.array([d.get(k, 0.0) for k in keys])
        sa, na, sb, nb = vec(a[0]), vec(a[1]), vec(b[0]), vec(b[1])
        pa, pb = sa.sum() / na.sum(), sb.sum() / nb.sum()
        dp = (W1 @ sb) / (W1 @ nb) - (W1 @ sa) / (W1 @ na)
        di = (W2 @ sb) / (W2 @ nb) - (W1 @ sa) / (W1 @ na)
        l = f"{q}\t{100*pa:.2f} ({int(na.sum())})\t{100*pb:.2f} ({int(nb.sum())})\t{100*(pb-pa):+.1f}\t[{100*np.percentile(dp,2.5):+.1f}, {100*np.percentile(dp,97.5):+.1f}]\t[{100*np.percentile(di,2.5):+.1f}, {100*np.percentile(di,97.5):+.1f}]"
        print(l, flush=True); fh.write(l + "\n")
