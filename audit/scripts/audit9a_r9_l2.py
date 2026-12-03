"""[exp-Audit9a] Level-2 check of Q54 / Q55 (rounds/09/REPORT.md §2.3-2.4) from the SAVED development scores
scratch/r9/scores/*.pkl.

Own code for: window (running max over calls 0..min(L, ceil(q*limit))-1), same-task pairs (failure x at-risk success of
the same task inside one fitted part, ties 0.5), aggregation over parts by pair counts, four-suite mean, seed mean
(mean of per-seed values and per-seed draws) and seed ensemble (per-call mean of the seeds' saved scores), and my OWN
task-level bootstrap with INDEPENDENT draws per suite (tasks resampled with replacement, a task's pair sums weighted
by its multiplicity), 20 runs x 2000 draws with my own seeds; Monte-Carlo sd of the endpoints reported.
Episode metadata (label, n_calls, limit, task, suite, part) come from the guarded loader e3_screen.load_dev
(lock guard ON: a locked uid raises). Separately: every uid in every saved score file is checked against
cache/e3/protocol/lock.json locked_uids.
CPU only, one thread.
"""
import os
for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import json, math, pickle, sys
from pathlib import Path
import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
OUT = RUN / "scratch/audit9a"
SC = RUN / "scratch/r9/scores"
lines = []


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    lines.append(s)


# ---------------------------------------------------------------- lock check over every saved score file
lock = json.loads((RUN / "cache/e3/protocol/lock.json").read_text())
locked = set(lock["locked_uids"])
P(f"locked uids in lock.json: {len(locked)}")
tot = 0
bad = {}
files = sorted(SC.glob("*.pkl"))
for p in files:
    d = pickle.load(open(p, "rb"))
    sc = d.get("scores") or {}
    for prot, m in sc.items():
        for u in m:
            tot += 1
            if u in locked:
                bad.setdefault(p.name, 0)
                bad[p.name] += 1
    P(f"  {p.name}: status {d.get('status')}, denied {d.get('denied')}, uids {sum(len(m) for m in sc.values())}")
P(f"lock check: {len(files)} score files, {tot} (protocol, uid) entries, locked uids found: {sum(bad.values())} {bad}")
for extra in ("panel.pkl", "panel_b.pkl", "chunkstats.pkl"):
    try:
        blob = open(RUN / "scratch/r9" / extra, "rb").read()
        hits = sum(1 for u in locked if u.encode() in blob)
        P(f"  raw-byte search of scratch/r9/{extra} for the {len(locked)} locked uid strings: {hits} hits")
    except Exception as ex:  # noqa: BLE001
        P(f"  {extra}: {ex}")

# ---------------------------------------------------------------- metadata through the guarded loader
import e3_screen as E  # noqa: E402  (main() behind __main__)
from method_own import store as ST  # noqa: E402
lk, devd, rows, eps = E.load_dev(RUN / "cache/e3/protocol", E.SUITES)
SUITES = list(E.SUITES)
assert ST.lock_size() == len(locked)
P(f"dev rows {len(rows)}; suites {SUITES}; gpu of every loaded episode == '1': "
  f"{all(str(eps[u].get('gpu')) == '1' for u in eps)}; any dev uid locked: {any(u in locked for u in rows)}")


def cells(prot):
    out = {}
    for s in SUITES:
        ids = [u for u, r in rows.items() if r["suite"] == s and r["campaign"] == 1]
        parts = [[u for u in ids if rows[u][f"part_{prot}"] == j] for j in (0, 1)]
        out[s] = parts
    return out


CELLS = {p: cells(p) for p in ("seen", "unseen")}
TASKS = {(p, s): sorted({eps[u]["task"] for part in CELLS[p][s] for u in part}) for p in CELLS for s in SUITES}


def task_sums(scores, prot, q):
    """{suite: (num per task, den per task)} as arrays over TASKS[(prot, suite)]."""
    out = {}
    for s in SUITES:
        tl = TASKS[(prot, s)]
        num, den = np.zeros(len(tl)), np.zeros(len(tl))
        for part in CELLS[prot][s]:
            y = np.array([int(eps[u]["label"]) for u in part])
            L = np.array([int(eps[u]["n_calls"]) for u in part])
            raw = np.array([max(1, math.ceil(q * eps[u]["limit_calls"])) for u in part])
            c = np.minimum(raw, L)
            v = np.array([float(np.max(np.asarray(scores[prot][u])[:k])) for u, k in zip(part, c)])
            t = np.array([eps[u]["task"] for u in part])
            for j, task in enumerate(tl):
                F = (t == task) & (y == 1)
                S_ = (t == task) & (y == 0) & (L >= raw)
                if F.sum() == 0 or S_.sum() == 0:
                    continue
                d = v[F][:, None] - v[S_][None, :]
                num[j] += (d > 0).sum() + 0.5 * (d == 0).sum()
                den[j] += d.size
        out[s] = (num, den)
    return out


def load_scores(tag):
    return pickle.load(open(SC / f"{tag}.pkl", "rb"))["scores"]


def ens(tags):
    ds = [load_scores(t) for t in tags]
    return {p: {u: np.mean([d[p][u] for d in ds], 0) for u in ds[0][p]} for p in ds[0]}


ROWS = {
    "stac_single": ("one", ["stac_single"]),
    "all_gbt": ("one", ["all_gbt"]),
    "d19_pos_cum": ("one", ["d19_pos_cum"]),
    "d19_rangenorm_cum": ("one", ["d19_rangenorm_cum"]),
    "d19_rangenorm_ema": ("one", ["d19_rangenorm_ema"]),
    "d19_or_rank": ("one", ["d19_or_rank"]),
    "d18_gru_task": ("seedmean", [f"d18_gru_task_seed{s}" for s in range(3)]),
    "d18_gru_task_ens": ("ens", [f"d18_gru_task_seed{s}" for s in range(3)]),
    "d18_gru_scene": ("seedmean", [f"d18_gru_scene_seed{s}" for s in range(3)]),
    "d18_stack": ("one", ["d18_stack"]),
    "d18b_gru_task": ("seedmean", [f"d18b_gru_task_seed{s}" for s in range(3)]),
    "d18b_gru_task_ens": ("ens", [f"d18b_gru_task_seed{s}" for s in range(3)]),
    "d18b_gru_task_rep": ("seedmean", [f"d18b_gru_task_rep_seed{s}" for s in range(3)]),
    "d18b_gru_scene": ("seedmean", [f"d18b_gru_scene_seed{s}" for s in range(3)]),
    "d18b_stack": ("one", ["d18b_stack"]),
    "d9_gbt_hsmean32": ("one", ["d9_gbt_hsmean32"]),
    "d9_logit_hsmean32": ("one", ["d9_logit_hsmean32"]),
    "sanity_d18_gru_task_shuffled": ("one", ["sanity_d18_gru_task_shuffled"]),
    "control_d18b_gru_task_shuffled": ("seedmean", [f"control_d18b_gru_task_shuffled_seed{s}" for s in range(3)]),
}
for s in range(3):
    ROWS[f"control_d18b_gru_task_shuffled_seed{s}"] = ("one", [f"control_d18b_gru_task_shuffled_seed{s}"])
    ROWS[f"d18b_gru_task_seed{s}"] = ("one", [f"d18b_gru_task_seed{s}"])

# per row: list of member sum-sets (one for 'one'/'ens', three for 'seedmean'), per (prot, q)
SUMS = {}
for name, (mode, tags) in ROWS.items():
    if mode == "ens":
        members = [ens(tags)]
    else:
        members = [load_scores(t) for t in tags]
    SUMS[name] = {(p, q): [task_sums(m, p, q) for m in members] for p in ("seen", "unseen") for q in (0.25, 0.5)}

tsv = RUN / "results/method_own/r9_screen.tsv"
import csv  # noqa: E402
T = {r["variant"]: r for r in csv.DictReader(open(tsv), delimiter="\t")}


def point(name, p, q, suite=None):
    vals = []
    for ss in SUMS[name][(p, q)]:
        per = [100 * ss[s][0].sum() / ss[s][1].sum() for s in SUITES]
        vals.append(per)
    vals = np.mean(vals, 0)  # seed mean per suite
    return dict(zip(SUITES, vals)) if suite == "all" else float(np.mean(vals))


P("## points: seen four-suite mean, q .25 / .50, own vs r9_screen.tsv")
keys25 = [k for k in next(iter(T.values())).keys()]
for name in ROWS:
    o25, o50 = point(name, "seen", 0.25), point(name, "seen", 0.5)
    u25 = point(name, "unseen", 0.25)
    f = T.get(name, {})
    P(f"{name}: seen q.25 {o25:.3f} (tsv {f.get('mean_seen_run25', '?')}), q.50 {o50:.3f} "
      f"(tsv {f.get('mean_seen_run50', '?')}); unseen q.25 {u25:.3f}; Δ STAC seen q.25 {o25 - point('stac_single', 'seen', 0.25):+.3f}")
P("## per suite, seen q .25 (q .50)")
for name in ROWS:
    a, b = point(name, "seen", 0.25, "all"), point(name, "seen", 0.5, "all")
    P(f"{name}: " + "; ".join(f"{s.replace('libero_', '')} {a[s]:.1f} / {b[s]:.1f}" for s in SUITES))


def draws(name, p, q, Wsuite):
    """seed-mean (over members) of the four-suite mean per draw; Wsuite[s] = (B, nT) multiplicities."""
    out = []
    for ss in SUMS[name][(p, q)]:
        per = [100 * (Wsuite[s] @ ss[s][0]) / (Wsuite[s] @ ss[s][1]) for s in SUITES]
        out.append(np.mean(per, 0))
    return np.mean(out, 0)


CONTR = [("all_gbt", "stac_single"), ("d19_pos_cum", "stac_single"), ("d19_rangenorm_cum", "stac_single"),
         ("d18_gru_task", "stac_single"), ("d18b_gru_task", "stac_single"), ("d18b_gru_task_ens", "stac_single"),
         ("d18b_stack", "stac_single"), ("d9_gbt_hsmean32", "stac_single"), ("d9_gbt_hsmean32", "all_gbt"),
         ("d18b_gru_scene", "d18b_gru_task_rep")]
LEVELS = [("control_d18b_gru_task_shuffled", "seen", 0.25), ("control_d18b_gru_task_shuffled", "seen", 0.5),
          ("sanity_d18_gru_task_shuffled", "seen", 0.25), ("sanity_d18_gru_task_shuffled", "seen", 0.5)]
NRUN, NB = 20, 2000
acc = {c: ([], []) for c in CONTR}
accl = {c: ([], []) for c in LEVELS}
for r in range(NRUN):
    rng = np.random.default_rng(54_055_000 + r)
    W = {}
    for p in ("seen",):
        for s in SUITES:  # independent draws per suite
            nT = len(TASKS[(p, s)])
            W[s] = np.stack([np.bincount(rng.integers(0, nT, nT), minlength=nT) for _ in range(NB)]).astype(float)
    for a, b in CONTR:
        x = draws(a, "seen", 0.25, W) - draws(b, "seen", 0.25, W)
        x = x[np.isfinite(x)]
        acc[(a, b)][0].append(np.percentile(x, 2.5))
        acc[(a, b)][1].append(np.percentile(x, 97.5))
    for name, p, q in LEVELS:
        x = draws(name, p, q, W)
        x = x[np.isfinite(x)]
        accl[(name, p, q)][0].append(np.percentile(x, 2.5))
        accl[(name, p, q)][1].append(np.percentile(x, 97.5))
P(f"## task-level intervals, seen four-suite mean q .25, independent draws per suite, {NRUN} runs x {NB}")
res = {}
for a, b in CONTR:
    lo, hi = np.array(acc[(a, b)][0]), np.array(acc[(a, b)][1])
    pt = point(a, "seen", 0.25) - point(b, "seen", 0.25)
    P(f"{a} - {b}: {pt:+.3f} [{lo.mean():+.3f} (sd {lo.std(ddof=1):.3f}), {hi.mean():+.3f} (sd {hi.std(ddof=1):.3f})]")
    res[f"{a}-{b}"] = dict(point=pt, lo=lo.tolist(), hi=hi.tolist())
for k in LEVELS:
    lo, hi = np.array(accl[k][0]), np.array(accl[k][1])
    P(f"level {k}: {point(k[0], k[1], k[2]):.3f} [{lo.mean():.3f} (sd {lo.std(ddof=1):.3f}), {hi.mean():.3f} (sd {hi.std(ddof=1):.3f})]")
    res[f"level {k}"] = dict(point=point(k[0], k[1], k[2]), lo=lo.tolist(), hi=hi.tolist())
json.dump(res, open(OUT / "r9_l2.json", "w"))
(OUT / "r9_l2.txt").write_text("\n".join(lines) + "\n")
