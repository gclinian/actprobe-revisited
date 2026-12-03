"""[exp-AuditB] Level-2 recomputation from valid episode records (outcomes only; no score files).
Own code. Definitions taken (read, not imported) from scripts/rep_analysis.py (A1 pairwise ICC, A2 hypergeometric
replicate reference, bootstrap over initial states within task), scripts/perturb_analysis.py / results/perturb/summary.md
(S2, S3, S4), scripts/perturb_rep_analysis.py (D1, D2, D3), scripts/rep_pi05_analysis.py (P2 Spearman, Fisher n-3),
scripts/lead_check_pi0.py (forward-in-time / symmetric conditional rates, reliabilities, corrected correlation),
scripts/pb_pi05_checks.py and pb_reps_paired.py (moka-pot split, symmetric gate, paired fixture-shift form).
Bootstrap: own RNG (numpy default_rng(777)), B = 2000, percentile 95 %. Writes scratch/auditB/l2_outcomes.tsv."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for k in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[k] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import json, itertools, collections, sys
import numpy as np
from scipy import stats

RUN = _AUDIT_ROOT
OUT = f"{RUN}/scratch/auditB/l2_outcomes.tsv"
B = 2000
rng = np.random.default_rng(777)
rows = []


def put(q, v, note=""):
    rows.append((q, v, note))
    print(f"{q}\t{v}\t{note}", flush=True)


def load(d):
    recs = [json.loads(l) for l in open(f"{RUN}/{d}/episodes.jsonl")]
    return recs


DIRS = {"c1": "data/smolvla_nominal/campaign1_valid", "c2": "data/smolvla_nominal/campaign2_valid",
        "c4": "data/smolvla_nominal/campaign4_valid", "c5": "data/smolvla_nominal/campaign5",
        "c7": "data/smolvla_nominal/campaign7", "c8": "data/smolvla_nominal/campaign8",
        "p6": "data/pi05_nominal/campaign6_valid"}
R = {}
for c, d in DIRS.items():
    recs = load(d)
    keys = [r["key"] for r in recs]
    gpus = collections.Counter(str(r.get("gpu")) for r in recs)
    errs = sum(1 for r in recs if r.get("error"))
    dup = len(keys) - len(set(keys))
    put(f"records {c} ({d})", len(recs), f"gpu {dict(gpus)}; errors {errs}; duplicate keys {dup}")
    assert all(str(r.get("gpu")) == "1" for r in recs), c
    # last record per key (no duplicates expected)
    R[c] = {r["key"]: r for r in recs if not r.get("error")}

sh = lambda t: t.split("/")[-1]
fail = lambda r: int(not r["success"])

# ---------------------------------------------------------------- counts
c1 = R["c1"]
n1 = len(c1); f1 = sum(fail(r) for r in c1.values())
put("c1 episodes / failures", f"{n1} / {f1}")
bysuite = collections.defaultdict(list)
for r in c1.values():
    bysuite[r["bench"]].append(fail(r))
for b, v in sorted(bysuite.items()):
    put(f"c1 failure rate {b}", f"{100*np.mean(v):.2f} % of {len(v)} (success {100-100*np.mean(v):.2f})")
pert = collections.Counter(r.get("task") for r in c1.values())
pt = collections.defaultdict(list)
for r in c1.values():
    pt[r["task"]].append(fail(r))
rates = [np.mean(v) for v in pt.values()]
put("c1 per-task failure rate min-max", f"{100*min(rates):.1f}-{100*max(rates):.1f} % over {len(pt)} tasks")
tot = sum(len(R[c]) for c in ("c1", "c2", "c4", "c5", "c7", "c8"))
put("SmolVLA rollouts c1+c2+c4+c5+c7+c8", tot, " + ".join(f"{c} {len(R[c])}" for c in ("c1", "c2", "c4", "c5", "c7", "c8")))
for c in ("c4", "c5", "c7", "c8"):
    put(f"{c} episodes / failure rate", f"{len(R[c])} / {100*np.mean([fail(r) for r in R[c].values()]):.2f} %")

# ---------------------------------------------------------------- LIBERO-10 SmolVLA cells
cell = collections.defaultdict(dict)    # (task, init) -> seed -> rec
for c in ("c1", "c2"):
    for r in R[c].values():
        if r["bench"] == "libero_10":
            cell[(sh(r["task"]), int(r["init"]))][int(r["seed"])] = r
tasks = sorted({t for t, _ in cell})
assert len(cell) == 500 and len(tasks) == 10
# exact twin of seed 1: own criterion = the task has no movable fixture (n_fixtures == 0 in the campaign-1 record)
nfix = collections.defaultdict(set)
for (t, i), d in cell.items():
    nfix[t].add(d[0].get("n_fixtures"))
exact_task = {t: (nfix[t] == {0}) for t in tasks}
put("tasks with n_fixtures == 0 (seed-1 exact)", sorted(t[:20] for t in tasks if exact_task[t]), str(dict(nfix)))
# compare with results/own/twin_pairs.csv (read-only, comparison only)
import csv
tw = {(r["task"].split("/")[-1], int(r["init"])): int(r["exact_twin"]) for r in csv.DictReader(open(f"{RUN}/results/own/twin_pairs.csv"))
      if "libero_10" in str(r.get("suite", r.get("bench", "libero_10"))) or r["task"].split("/")[-1] in tasks}
agree = sum(1 for k in cell if tw.get(k) == int(exact_task[k[0]]))
put("exact-twin criterion vs results/own/twin_pairs.csv", f"{agree} of 500 cells agree")
E = {}
for k, d in cell.items():
    seeds = [0, 2, 3, 4, 5] + ([1] if exact_task[k[0]] else [])
    E[k] = {s: fail(d[s]) for s in seeds if s in d}
nE = sum(len(v) for v in E.values()); fE = sum(sum(v.values()) for v in E.values())
put("exact-replicate set E episodes / failures / rate", f"{nE} / {fE} / {100*fE/nE:.2f} %", str(collections.Counter(len(v) for v in E.values())))
# compare membership with results/rep/episodes.csv in_E
import pandas as pd
ep = pd.read_csv(f"{RUN}/results/rep/episodes.csv")
mine = {f"{t}|{s}|{i}" for (t, i), v in E.items() for s in v}
theirs = {f"{sh(r.task)}|{r.seed}|{r.init}" for r in ep.itertuples() if r.in_E == 1}
put("E membership vs results/rep/episodes.csv in_E", f"{len(mine & theirs)} common, {len(mine - theirs)} only mine, {len(theirs - mine)} only file")
fo = {f"{sh(r.task)}|{r.seed}|{r.init}": int(r.fail) for r in ep.itertuples()}
mis = sum(1 for (t, i), v in E.items() for s, y in v.items() if fo.get(f"{t}|{s}|{i}") != y)
put("E outcomes vs results/rep/episodes.csv fail", f"{mis} mismatches")
s0 = [fail(cell[k][0]) for k in cell]
put("LIBERO-10 seed 0 (c1) failure rate", f"{100*np.mean(s0):.2f} % ({sum(s0)}/500)")
k5 = collections.Counter(sum(v.values()) for v in E.values() if len(v) == 5)
put("scenes with 5 replicates: k=0 / k=5", f"{k5[0]} / {k5[5]} of {sum(k5.values())}")
kall = [sum(v.values()) / len(v) for v in E.values()]
put("scenes never fail / mixed / always fail (E)", f"{sum(x == 0 for x in kall)} / {sum(0 < x < 1 for x in kall)} / {sum(x == 1 for x in kall)}")


# ---------------------------------------------------------------- generic ICC with init bootstrap
def boot_idx_within(groups, B):
    """groups: dict task -> list of unit indices; returns list of B index arrays (within-task resampling)"""
    out = []
    for _ in range(B):
        out.append(np.concatenate([np.asarray(ix)[rng.integers(len(ix), size=len(ix))] for ix in groups.values()]))
    return out


def icc_units(units, idx=None):
    """units: list of (task, list of outcomes). Pairwise pooled ICC, task rate over the units used."""
    if idx is None:
        idx = range(len(units))
    num = den = 0.0
    by = collections.defaultdict(list)
    for i in idx:
        by[units[i][0]].append(units[i][1])
    for t, L in by.items():
        p = np.mean([y for l in L for y in l])
        for l in L:
            c = np.asarray(l, float) - p
            n = len(c)
            if n < 2:
                continue
            S1 = c.sum(); S2 = (c ** 2).sum()
            num += (S1 ** 2 - S2) / 2
            den += (n - 1) / 2 * S2
    return num / den if den > 0 else np.nan


def ci(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    return np.percentile(v, [2.5, 97.5])


def groups_of(units):
    g = collections.defaultdict(list)
    for i, u in enumerate(units):
        g[u[0]].append(i)
    return g


unitsE = [(k[0], list(E[k].values())) for k in sorted(E)]
bi_E = boot_idx_within(groups_of(unitsE), B)
v = icc_units(unitsE)
lo, hi = ci([icc_units(unitsE, ix) for ix in bi_E])
put("SmolVLA ICC exact replicates (pooled pairwise)", f"{v:.4f} [{lo:.3f}, {hi:.3f}]")
for t in tasks:
    u = [x for x in unitsE if x[0] == t]
    put(f"  ICC task {t[:30]}", f"{icc_units(u):.3f}")


# ---------------------------------------------------------------- A2 replicate reference
def ref_auc(entries, w=None):
    """entries: list of (task, unit, y, pmf). AUROC pair-weighted over tasks; w: unit weights (dict unit->w) or None."""
    U = P = 0.0
    by = collections.defaultdict(lambda: ([], []))
    for t, u, y, pmf in entries:
        by[t][y].append((u, pmf))
    for t, (S, F) in by.items():
        if not F or not S:
            continue
        m = len(F[0][1]) - 1
        L = np.where(np.arange(m + 1)[:, None] > np.arange(m + 1)[None, :], 1.0,
                     np.where(np.arange(m + 1)[:, None] == np.arange(m + 1)[None, :], 0.5, 0.0))
        PF = np.stack([p for _, p in F]); PS = np.stack([p for _, p in S])
        M = PF @ L @ PS.T
        if w is None:
            U += M.sum(); P += M.size
        else:
            wf = np.array([w[u] for u, _ in F]); ws = np.array([w[u] for u, _ in S])
            U += wf @ M @ ws; P += wf.sum() * ws.sum()
    return 100 * U / P


keysE = sorted(E)
gE = collections.defaultdict(list)
for i, k in enumerate(keysE):
    gE[k[0]].append(i)
Wb = []
for _ in range(1000):
    w = np.zeros(len(keysE))
    for t, ix in gE.items():
        w[ix] = rng.multinomial(len(ix), np.full(len(ix), 1 / len(ix)))
    Wb.append(w)
for m in range(1, 6):
    ent = []
    for ui, k in enumerate(keysE):
        v_ = E[k]; n = len(v_); kk = sum(v_.values())
        if n < m + 1:
            continue
        for s, y in v_.items():
            pmf = stats.hypergeom(n - 1, kk - y, m).pmf(np.arange(m + 1))
            ent.append((k[0], ui, y, pmf))
    a = ref_auc(ent)
    note = ""
    if m in (1, 2, 4):
        bs = [ref_auc(ent, w) for w in Wb]
        lo, hi = ci(bs); note = f"[{lo:.1f}, {hi:.1f}] (1000 init draws)"
    put(f"replicate reference E, m = {m}", f"{a:.2f}", note)

# ---------------------------------------------------------------- fixture shift (pb_reps_paired definition + corr)
for name, sel in (("shifted", lambda t: not exact_task[t]), ("control", lambda t: exact_task[t])):
    ks = [k for k in cell if sel(k[0]) and all(s in cell[k] for s in range(6))]
    d = []
    for k in ks:
        o = [fail(cell[k][s]) for s in (2, 3, 4, 5)]
        d.append(100 * (np.mean([x != fail(cell[k][1]) for x in o]) - np.mean([x != fail(cell[k][0]) for x in o])))
    d = np.array(d)
    g = collections.defaultdict(list)
    for i, k in enumerate(ks):
        g[k[0]].append(i)
    bs = [d[ix].mean() for ix in boot_idx_within(g, B)]
    lo, hi = ci(bs)
    put(f"fixture shift paired (seed1 vs s2-5 minus seed0 vs s2-5), {name}", f"{d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}] ({len(ks)} inits)")
    # correlations: pairs among seeds 0,2-5 vs pairs (seed1, seeds 0,2-5); task rate over episodes used (lead_check_reps def.)
    def corr_pairs(idx, withs1):
        by = collections.defaultdict(list)
        for i in idx:
            by[ks[i][0]].append(ks[i])
        num = den = 0.0
        for t, L in by.items():
            seeds = (0, 1, 2, 3, 4, 5) if withs1 else (0, 2, 3, 4, 5)
            p = np.mean([fail(cell[k][s]) for k in L for s in seeds])
            for k in L:
                if withs1:
                    pr = [(1, s) for s in (0, 2, 3, 4, 5)]
                else:
                    pr = list(itertools.combinations((0, 2, 3, 4, 5), 2))
                for a_, b_ in pr:
                    ca, cb = fail(cell[k][a_]) - p, fail(cell[k][b_]) - p
                    num += ca * cb; den += (ca ** 2 + cb ** 2) / 2
        return num / den
    put(f"fixture shift corr exact pairs / with seed 1, {name}", f"{corr_pairs(range(len(ks)), False):.3f} / {corr_pairs(range(len(ks)), True):.3f}")
    dis_e = np.mean([np.mean([fail(cell[k][a_]) != fail(cell[k][b_]) for a_, b_ in itertools.combinations((0, 2, 3, 4, 5), 2)]) for k in ks])
    dis_1 = np.mean([np.mean([fail(cell[k][1]) != fail(cell[k][s]) for s in (0, 2, 3, 4, 5)]) for k in ks])
    put(f"fixture shift disagreement exact / with seed 1, {name}", f"{100*dis_e:.2f} / {100*dis_1:.2f} %")

# ---------------------------------------------------------------- campaign 4 (Table F6)
c4 = collections.defaultdict(dict)   # level_um -> (task, init) -> fail
for r in R["c4"].values():
    assert int(r["seed"]) == 0
    c4[int(r["perturb_um"])][(sh(r["task"]), int(r["init"]))] = fail(r)
levels = sorted(c4)
put("campaign 4 levels (um) and scenes", str({l: len(c4[l]) for l in levels}))
rep25 = {k: [fail(cell[k][s]) for s in (2, 3, 4, 5)] for k in cell}
keys = sorted(cell)
gK = collections.defaultdict(list)
for i, k in enumerate(keys):
    gK[k[0]].append(i)
biK = boot_idx_within(gK, B)


def cross_icc(lev, idx):
    """pairs (level episode, seed 2-5 replicate); among = pairs among seeds 2-5; one task rate per task over level
    episodes + seeds 2-5 of the scenes used."""
    by = collections.defaultdict(list)
    for i in idx:
        by[keys[i][0]].append(keys[i])
    nc = dc = na = da = 0.0
    for t, L in by.items():
        p = np.mean([c4[lev][k] for k in L] + [y for k in L for y in rep25[k]])
        for k in L:
            cl = c4[lev][k] - p
            cr = np.array(rep25[k]) - p
            nc += (cl * cr).sum(); dc += ((cl ** 2 + cr ** 2) / 2).sum()
            for a_, b_ in itertools.combinations(range(4), 2):
                na += cr[a_] * cr[b_]; da += (cr[a_] ** 2 + cr[b_] ** 2) / 2
    return nc / dc, na / da


for lev in levels:
    fr = 100 * np.mean(list(c4[lev].values()))
    xc, am = cross_icc(lev, range(len(keys)))
    bs = np.array([cross_icc(lev, ix) for ix in biK[:1000]])
    dlo, dhi = ci(bs[:, 0] - bs[:, 1])
    flips = [c4[lev][k] != c4[0][k] for k in keys]
    sf = sum(1 for k in keys if c4[0][k] == 0 and c4[lev][k] == 1); fs = sum(1 for k in keys if c4[0][k] == 1 and c4[lev][k] == 0)
    fl = np.array(flips, float)
    flo, fhi = ci([100 * fl[ix].mean() for ix in biK])
    D = np.array([np.mean([c4[lev][k] != y for y in rep25[k]]) for k in keys])
    DE = np.array([np.mean([a_ != b_ for a_, b_ in itertools.combinations(rep25[k], 2)]) for k in keys])
    dd = 100 * (D - DE)
    lo, hi = ci([dd[ix].mean() for ix in biK])
    # replicate reference S4 m = 1 / 4 (pool seeds 2-5)
    aucs = []
    for m in (1, 4):
        ent = []
        for ui, k in enumerate(keys):
            kk = sum(rep25[k])
            pmf = stats.hypergeom(4, kk, m).pmf(np.arange(m + 1))
            ent.append((k[0], ui, c4[lev][k], pmf))
        aucs.append(ref_auc(ent))
    put(f"F6 level {lev} um", f"fail {fr:.2f} %; ICC cross {xc:.4f}, among s2-5 {am:.4f}, cross-among {xc-am:+.3f} [{dlo:+.3f}, {dhi:+.3f}]; "
        f"same-noise flips {100*fl.mean():.2f} % [{flo:.1f}, {fhi:.1f}] (S->F {sf}, F->S {fs}); d=D-DE {dd.mean():+.2f} [{lo:+.1f}, {hi:+.1f}]; "
        f"S4 m=1 {aucs[0]:.2f}, m=4 {aucs[1]:.2f}")
fresh = np.array([np.mean([c4[0][k] != y for y in rep25[k]]) for k in keys])
lo, hi = ci([100 * fresh[ix].mean() for ix in biK])
put("fresh noise: level-0 re-run vs seeds 2-5 disagreement", f"{100*fresh.mean():.2f} % [{lo:.1f}, {hi:.1f}]")
fl01 = np.array([c4[100][k] != c4[0][k] for k in keys], float)
pd_ = 100 * (fl01 - fresh)
lo, hi = ci([pd_[ix].mean() for ix in biK])
put("0.1 mm flips minus fresh noise (paired)", f"{pd_.mean():+.2f} [{lo:+.1f}, {hi:+.1f}]")
c1s0 = {k: fail(cell[k][0]) for k in keys}
put("level-0 re-run vs c1 seed-0 recording: same outcome", f"{sum(c4[0][k] == c1s0[k] for k in keys)} of 500")
# flips at 0.1 mm by scene type (other four rollouts = seeds 2-5)
for lev in (100, 3000, 10000):
    out = []
    for typ, sel in (("never", lambda v: sum(v) == 0), ("always", lambda v: sum(v) == 4), ("mixed", lambda v: 0 < sum(v) < 4)):
        ks_ = [k for k in keys if sel(rep25[k])]
        out.append(f"{typ} {100*np.mean([c4[lev][k] != c4[0][k] for k in ks_]):.1f} % (n {len(ks_)}; fresh {100*np.mean([fresh[keys.index(k)] for k in ks_]):.1f})")
    put(f"flips by scene type at {lev} um", "; ".join(out))

# ---------------------------------------------------------------- campaign 8 (D1, D2, D3)
disp = {k: {0: c4[3000][k]} for k in keys}
for r in R["c8"].values():
    disp[(sh(r["task"]), int(r["init"]))][int(r["seed"])] = fail(r)
assert all(len(v) == 3 for v in disp.values())
unitsD = [(k[0], list(disp[k].values())) for k in keys]
unitsO = [(k[0], list(E[k].values())) for k in keys]


def d2_icc(idx):
    by = collections.defaultdict(list)
    for i in idx:
        by[keys[i][0]].append(keys[i])
    num = den = 0.0
    for t, L in by.items():
        # task rate over the episodes entering the pairs (displaced + original E)
        p = np.mean([y for k in L for y in disp[k].values()] + [y for k in L for y in E[k].values()])
        for k in L:
            for sd, yd in disp[k].items():
                for so, yo in E[k].items():
                    if so == sd:
                        continue
                    a_, b_ = yd - p, yo - p
                    num += a_ * b_; den += (a_ ** 2 + b_ ** 2) / 2
    return num / den


vals = []
for ix in [np.arange(len(keys))] + biK:
    i1 = icc_units(unitsD, ix); i0 = icc_units(unitsO, ix); x = d2_icc(ix)
    vals.append((i1, i0, x, x / np.sqrt(i1 * i0) if i1 * i0 > 0 else np.nan, i1 - i0))
vals = np.array(vals)
p0 = vals[0]; bs = vals[1:]
put("campaign 8 D1 ICC displaced (3 rollouts)", f"{p0[0]:.4f} [{ci(bs[:,0])[0]:.3f}, {ci(bs[:,0])[1]:.3f}]")
put("campaign 8 ICC original E (same draws)", f"{p0[1]:.4f} [{ci(bs[:,1])[0]:.3f}, {ci(bs[:,1])[1]:.3f}]")
put("campaign 8 D1 displaced - original exact", f"{p0[4]:+.4f} [{ci(bs[:,4])[0]:+.3f}, {ci(bs[:,4])[1]:+.3f}]")
put("campaign 8 D2 (ii) cross, different seed", f"{p0[2]:.4f} [{ci(bs[:,2])[0]:.3f}, {ci(bs[:,2])[1]:.3f}]")
put("campaign 8 D3 latent", f"{p0[3]:.4f} [{ci(bs[:,3])[0]:.3f}, {ci(bs[:,3])[1]:.3f}]")

# ---------------------------------------------------------------- pi0.5
pi = collections.defaultdict(dict)
for r in R["p6"].values():
    pi[(sh(r["task"]), int(r["init"]))][int(r["seed"])] = fail(r)
npi = sum(len(v) for v in pi.values()); fpi = sum(sum(v.values()) for v in pi.values())
put("pi0.5 episodes / failures / success rate", f"{npi} / {fpi} / {100-100*fpi/npi:.2f} % (fail {100*fpi/npi:.2f})", str(collections.Counter(len(v) for v in pi.values())))
# compare with results/rep_pi05/episodes.csv
pe = pd.read_csv(f"{RUN}/results/rep_pi05/episodes.csv")
pe = pe[pe.group == "campaign"]
mm = 0; seen = 0
for r in pe.itertuples():
    k = (sh(r.task), int(r.init)); s = int(r.seed)
    seen += 1
    if pi.get(k, {}).get(s) != int(r.fail):
        mm += 1
put("pi0.5 valid outcomes vs results/rep_pi05/episodes.csv (group campaign)", f"{seen} rows, {mm} mismatches", f"sources {dict(collections.Counter(pe.source_dir))}")
# does data/pi05_nominal/campaign6 (original, incl. GPU-0) differ? (information only)
orig = {r["key"]: r for r in load("data/pi05_nominal/campaign6") if not r.get("error")}
dif = sum(1 for k, r in R["p6"].items() if k in orig and fail(orig[k]) != fail(r))
put("pi0.5 campaign6 (original) vs campaign6_valid outcome differences", f"{dif} of {sum(1 for k in R['p6'] if k in orig)} keys", f"original gpus {dict(collections.Counter(str(r.get('gpu')) for r in orig.values()))}")

unitsP = [(k[0], list(pi[k].values())) for k in sorted(pi)]
bi_P = boot_idx_within(groups_of(unitsP), B)
v = icc_units(unitsP); lo, hi = ci([icc_units(unitsP, ix) for ix in bi_P])
put("pi0.5 ICC (pooled pairwise)", f"{v:.4f} [{lo:.3f}, {hi:.3f}]")
for name, sel in (("without KITCHEN_SCENE8", lambda t: not t.startswith("KITCHEN_SCENE8")), ("KITCHEN_SCENE8 only", lambda t: t.startswith("KITCHEN_SCENE8"))):
    u = [x for x in unitsP if sel(x[0])]
    bb = boot_idx_within(groups_of(u), B)
    v = icc_units(u); lo, hi = ci([icc_units(u, ix) for ix in bb])
    put(f"pi0.5 ICC {name}", f"{v:.4f} [{lo:.3f}, {hi:.3f}]", f"{sum(len(x[1]) for x in u)} episodes, {sum(sum(x[1]) for x in u)} failures")
k8 = [x for x in unitsP if x[0].startswith("KITCHEN_SCENE8")]
put("pi0.5 KITCHEN_SCENE8 failure rate", f"{100*np.mean([y for x in k8 for y in x[1]]):.2f} %")
# k distribution and binomial expectation
kd = collections.Counter(sum(v.values()) for v in pi.values())
trate = collections.defaultdict(list)
for k, v in pi.items():
    trate[k[0]] += list(v.values())
trate = {t: np.mean(v) for t, v in trate.items()}
expk = np.zeros(4)
for k in pi:
    expk += stats.binom(3, trate[k[0]]).pmf(np.arange(4))
put("pi0.5 scenes with k = 0/1/2/3 failures", " / ".join(str(kd[i]) for i in range(4)), "binomial " + " / ".join(f"{x:.1f}" for x in expk))
fa = sum(sum(v.values()) for v in pi.values() if sum(v.values()) >= 2)
put("pi0.5 failures in scenes where another rollout fails", f"{fa} of {fpi} = {100*fa/fpi:.1f} %")


# symmetric conditional rates (every rollout as target), differences to the task rate, bootstrap within task
def fwd(units, idx):
    by = collections.defaultdict(list)
    for i in idx:
        by[units[i][0]].append(units[i][1])
    tr = {t: np.mean([y for l in L for y in l]) for t, L in by.items()}
    obs = {0: [], 1: [], 2: []}; ex = {0: [], 1: [], 2: []}
    for t, L in by.items():
        for l in L:
            for s in range(3):
                h = sum(l) - l[s]
                obs[h].append(l[s]); ex[h].append(tr[t])
    return [100 * np.mean(obs[h]) for h in range(3)] + [100 * (np.mean(obs[h]) - np.mean(ex[h])) for h in range(3)] + [len(obs[h]) for h in range(3)]


p0 = fwd(unitsP, range(len(unitsP)))
bs = np.array([fwd(unitsP, ix)[:6] for ix in bi_P])
for h in range(3):
    lo, hi = ci(bs[:, 3 + h])
    put(f"pi0.5 target fails given {h} of 2 others failed", f"{p0[h]:.2f} % (n {p0[6+h]}); minus task rate {p0[3+h]:+.2f} [{lo:+.1f}, {hi:+.1f}]")
# symmetric gate
rs = rf = ns_ = nf_ = 0
for k, v in pi.items():
    for s in range(3):
        h = sum(v.values()) - v[s]
        if v[s]:
            nf_ += 1; rf += h == 2
        else:
            ns_ += 1; rs += h == 2
put("pi0.5 symmetric gate 'both others failed'", f"refuses {rs} of {ns_} successes ({100*rs/ns_:.2f} %), avoids {rf} of {nf_} failures ({100*rf/nf_:.2f} %)")

# cross-policy: SmolVLA E (P2 definition) Spearman Fisher (n - 3 weights); and lead_check definition (seeds 0, 2-5)
keysP = sorted(pi)
gP = collections.defaultdict(list)
for i, k in enumerate(keysP):
    gP[k[0]].append(i)
biP2 = boot_idx_within(gP, B)
xE = np.array([np.mean(list(E[k].values())) for k in keysP])
x5 = np.array([np.mean([fail(cell[k][s]) for s in (0, 2, 3, 4, 5)]) for k in keysP])
yP = np.array([np.mean(list(pi[k].values())) for k in keysP])


def fisher_spear(x, y, idx):
    zs = ws = 0.0
    by = collections.defaultdict(list)
    for i in idx:
        by[keysP[i][0]].append(i)
    for t, L in by.items():
        L = np.array(L)
        if len(L) < 4:
            continue
        a_, b_ = stats.rankdata(x[L]), stats.rankdata(y[L])
        if a_.std() == 0 or b_.std() == 0:
            continue
        r = np.corrcoef(a_, b_)[0, 1]
        zs += (len(L) - 3) * np.arctanh(np.clip(r, -0.999999, 0.999999)); ws += len(L) - 3
    return np.tanh(zs / ws)


def centred_pearson(x, y, idx):
    by = collections.defaultdict(list)
    for i in idx:
        by[keysP[i][0]].append(i)
    xs, ys = [], []
    for t, L in by.items():
        xs.append(x[L] - x[L].mean()); ys.append(y[L] - y[L].mean())
    a_, b_ = np.concatenate(xs), np.concatenate(ys)
    return (a_ * b_).sum() / np.sqrt((a_ * a_).sum() * (b_ * b_).sum())


for nm, x in (("SmolVLA E (P2 def.)", xE), ("SmolVLA seeds 0,2-5 (lead_check def.)", x5)):
    v = fisher_spear(x, yP, range(len(keysP))); lo, hi = ci([fisher_spear(x, yP, ix) for ix in biP2])
    put(f"Spearman within task, Fisher, {nm} vs pi0.5", f"{v:.4f} [{lo:.3f}, {hi:.3f}]")
    v = centred_pearson(x, yP, range(len(keysP))); lo, hi = ci([centred_pearson(x, yP, ix) for ix in biP2])
    put(f"task-centred Pearson, {nm} vs pi0.5", f"{v:.4f} [{lo:.3f}, {hi:.3f}]")

# reliabilities and corrected correlation (lead_check_pi0 definition: SmolVLA seeds 0, 2-5)
u5 = [(k[0], [fail(cell[k][s]) for s in (0, 2, 3, 4, 5)]) for k in keysP]


def latent(idx):
    r = centred_pearson(x5, yP, idx)
    rs_ = icc_units(u5, idx); rp_ = icc_units(unitsP, idx)
    rel_s = 5 * rs_ / (1 + 4 * rs_); rel_p = 3 * rp_ / (1 + 2 * rp_)
    return r, rs_, rp_, rel_s, rel_p, (r / np.sqrt(rel_s * rel_p) if rel_s > 0 and rel_p > 0 else np.nan)


assert [k for k in keysP] == [k for k in sorted(pi)]
p0 = latent(range(len(keysP)))
bs = np.array([latent(ix) for ix in biP2])
put("reliability SmolVLA (5 rollouts, seeds 0,2-5)", f"{p0[3]:.4f} [{ci(bs[:,3])[0]:.2f}, {ci(bs[:,3])[1]:.2f}] (ICC {p0[1]:.4f})")
put("reliability pi0.5 (3 rollouts)", f"{p0[4]:.4f} [{ci(bs[:,4])[0]:.2f}, {ci(bs[:,4])[1]:.2f}] (ICC {p0[2]:.4f})")
put("corrected correlation SmolVLA / pi0.5", f"{p0[5]:.4f} [{ci(bs[:,5])[0]:.2f}, {ci(bs[:,5])[1]:.2f}]", f"centred Pearson {p0[0]:.4f}")


# SmolVLA failure fraction (E) as score for pi0.5 episodes; pi0.5 fraction as score for SmolVLA E episodes
def xauc(score, units_y, idx):
    num = den = 0.0
    by = collections.defaultdict(list)
    for i in idx:
        by[keysP[i][0]].append(i)
    for t, L in by.items():
        sc = [(score[i], y) for i in L for y in units_y[i]]
        fs = np.array([s for s, y in sc if y == 1]); ss = np.array([s for s, y in sc if y == 0])
        if len(fs) and len(ss):
            d = fs[:, None] - ss[None, :]
            num += (d > 0).sum() + 0.5 * (d == 0).sum(); den += d.size
    return 100 * num / den


yl = [list(pi[k].values()) for k in keysP]
sl = [list(E[k].values()) for k in keysP]
v = xauc(xE, yl, range(len(keysP))); lo, hi = ci([xauc(xE, yl, ix) for ix in biP2[:1000]])
put("SmolVLA E fraction predicts pi0.5 outcome (same-task AUROC)", f"{v:.2f} [{lo:.1f}, {hi:.1f}]")
v = xauc(yP, sl, range(len(keysP))); lo, hi = ci([xauc(yP, sl, ix) for ix in biP2[:1000]])
put("pi0.5 fraction predicts SmolVLA E outcome (same-task AUROC)", f"{v:.2f} [{lo:.1f}, {hi:.1f}]")
# pi0.5 replicate reference m = 1, 2 (hypergeometric, A2 definition)
for m in (1, 2):
    ent = []
    for ui, k in enumerate(keysP):
        v_ = pi[k]; n = len(v_); kk = sum(v_.values())
        for s, y in v_.items():
            ent.append((k[0], ui, y, stats.hypergeom(n - 1, kk - y, m).pmf(np.arange(m + 1))))
    put(f"pi0.5 replicate reference m = {m}", f"{ref_auc(ent):.2f}")

with open(OUT, "w") as fh:
    fh.write("quantity\town_value\tnote\n")
    for q, v, n in rows:
        fh.write(f"{q}\t{v}\t{n}\n")
print("written", OUT)
