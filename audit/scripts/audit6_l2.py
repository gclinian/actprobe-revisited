"""[exp-Audit6] Level-2 recomputation from the VALID episode records (own code; CPU, one thread).

Definitions (taken from reading scripts/rep_analysis.py A1, perturb_analysis.py S2/S3, sensor_analysis.py N1-N4,
perturb_rep_analysis.py D1-D3, rep_pi05_analysis.py section_cross, lead_check_perturb_rep.py; re-implemented here):
  pooled pairwise ICC of a pair set: c = y - p_t (p_t = failure rate of task t over the CENTRING episodes of the set),
    ICC = sum over tasks and pairs of c_j c_k / sum over pairs of (c_j^2 + c_k^2) / 2.
    within a set S of a scene: pairs = all unordered pairs of S, centring = the episodes of S (scenes with >= 2).
    cross (A x B, different seed): pairs = (a, b), a in A, b in B, seed(a) != seed(b); centring = A + B of the scene.
    cross (same seed): pairs (a, b) with seed(a) == seed(b); centring = A + (the B members that are paired).
    perturb S3 (level episode x clean seeds 2-5): pairs (y_level, y_s), s in 2..5; centring = level episode + seeds 2-5.
  latent correlation = ICC_cross / sqrt(ICC_within_A x ICC_within_B), each with its own centring, per resample.
  lead-check estimator (lead_check_perturb_rep.py): sum (y_a - p_A)(y_b - p_B) / sum sqrt(p_A(1-p_A) p_B(1-p_B)) (cross)
    or / sum p(1-p) (within), p per task over the scenes' rollouts of that set; original side WITHOUT seed 1.
  rates / flips: mean over scenes (weight 1) of the per-scene fraction.
  bootstrap: [init] = scenes resampled with replacement within task, [task] = tasks resampled; 2,000 draws, 95 %
    percentile; my own random seeds (R independent runs -> mean and MC sd of each endpoint).
  pi0.5 x SmolVLA: x = SmolVLA failure fraction over E, y = pi0.5 fraction over seeds 0-2; Spearman = Pearson of ranks
    (average ranks) inside each task, Fisher-pooled with weights n - 3; task-centred Pearson over all 500 cells;
    bootstrap cells within task.
  replicate reference: same-task AUROC (ties 0.5, pair-weighted over tasks) of an episode scored by the failure fraction
    of m rollouts of its scene's pool (exact average over m-subsets: hypergeometric).
Out: scratch/audit6/l2.json, scratch/audit6/l2.txt
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit6_data as A  # noqa: E402  (sets the thread variables before numpy)
import json  # noqa: E402
from collections import defaultdict  # noqa: E402
from itertools import combinations  # noqa: E402

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

R_RUNS = int(os.environ.get("AUDIT6_RUNS", 10))
NB = 2000
OUT = A.RUN / "scratch/audit6"
res, txt = {}, []


def log(s):
    print(s, flush=True)
    txt.append(s)


S = A.SmolData()
scenes, six, s_task = S.scenes, S.six, np.array(S.s_task)
NS = len(scenes)
T = len(S.tasks)


def weights(seed):
    rng = np.random.default_rng(seed)
    W = np.zeros((NB, NS))
    for t in range(T):
        idx = np.flatnonzero(s_task == t)
        W[:, idx] = rng.multinomial(len(idx), np.full(len(idx), 1 / len(idx)), size=NB)
    mt = rng.multinomial(T, np.full(T, 1 / T), size=NB).astype(float)
    WT = mt[:, s_task]
    return W, WT


WS = [weights(60000 + i) for i in range(R_RUNS)]


def ci(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    return float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))


# ---------------------------------------------------------------- pair-sum containers (per scene, length NS)
class PS:
    def __init__(self):
        self.P, self.YY, self.Y, self.N, self.K = (np.zeros(NS) for _ in range(5))
        self.has = np.zeros(NS, bool)

    def add_pairs(self, i, pairs, cent):
        self.P[i] += len(pairs)
        self.YY[i] += sum(a * b for a, b in pairs)
        self.Y[i] += sum(a + b for a, b in pairs)
        self.N[i] += len(cent)
        self.K[i] += sum(cent)
        self.has[i] = True


def icc_w(ps, w, mask=None):
    """w: (B, NS) weights. Returns (B,) pooled ICC."""
    m = ps.has if mask is None else (ps.has & mask)
    num = np.zeros(w.shape[0])
    den = np.zeros(w.shape[0])
    for t in range(T):
        sel = m & (s_task == t)
        if not sel.any():
            continue
        wm = w[:, sel]
        n_ = wm @ ps.N[sel]
        p = np.where(n_ > 0, (wm @ ps.K[sel]) / np.maximum(n_, 1e-12), 0.0)[:, None]
        num += (wm * (ps.YY[sel] - p * ps.Y[sel] + ps.P[sel] * p ** 2)).sum(1)
        den += (wm * (ps.Y[sel] * (1 - 2 * p) / 2 + ps.P[sel] * p ** 2)).sum(1)
    return np.where(den > 0, num / np.maximum(den, 1e-300), np.nan)


def within(sets):
    ps = PS()
    for g, d in sets.items():
        ys = list(d.values())
        if len(ys) >= 2:
            ps.add_pairs(six[g], list(combinations(ys, 2)), ys)
    return ps


def boot_stat(fn, label, scale=1.0):
    """fn(w) -> (B,) array; point with ones. Returns dict with point, init / task intervals (mean, sd over runs)."""
    pt = float(fn(np.ones((1, NS)))[0]) * scale
    li, lt = [], []
    for W, WT in WS:
        li.append(ci(fn(W) * scale))
        lt.append(ci(fn(WT) * scale))
    li, lt = np.array(li), np.array(lt)
    out = dict(point=pt, init=li.mean(0).tolist(), init_sd=li.std(0, ddof=1).tolist() if len(li) > 1 else [0, 0],
               task=lt.mean(0).tolist(), task_sd=lt.std(0, ddof=1).tolist() if len(lt) > 1 else [0, 0])
    res[label] = out
    log(f"{label}: {pt:.4f} [init {out['init'][0]:.4f}, {out['init'][1]:.4f}] (MC sd {out['init_sd'][0]:.4f}, "
        f"{out['init_sd'][1]:.4f}) [task {out['task'][0]:.4f}, {out['task'][1]:.4f}]")
    return out


def scene_mean(x, has):
    x = np.where(has, x, 0.0)

    def f(w):
        ww = w * has
        s = ww.sum(1)
        return np.where(s > 0, (ww @ x) / np.maximum(s, 1e-12), np.nan)
    return f


# ================================================================ data sets
E = S.E
E_no1 = {g: {s: y for s, y in d.items() if s != 1} for g, d in E.items()}
c4recs, _ = A.load_valid("c4")          # several levels per (scene, seed 0): split by level below
lev = defaultdict(dict)
for r in c4recs:
    lev[int(r["perturb_um"])][(A.short(r["task"]), int(r["init"]))] = A.fail(r)
c8, c8recs, _ = S.campaign("c8")
c7, c7recs, _ = S.campaign("c7")
log(f"SmolVLA: scenes {NS}; E episodes {sum(len(d) for d in E.values())}, failures {sum(sum(d.values()) for d in E.values())}; "
    f"exact (n_fixtures == 0) tasks: {[t for t in S.tasks if S.exact_task[t]]}")
log(f"campaign 4 levels: { {u: len(v) for u, v in sorted(lev.items())} }; campaign 7 episodes {len(c7recs)}; campaign 8 {len(c8recs)}")

# ================================================================ Q27 (campaign 8 + campaign 4 3 mm)
log("\n## Q27")
D = defaultdict(dict)
for g, y in lev[3000].items():
    D[g][0] = y
for g, d in c8.items():
    for s, y in d.items():
        assert s not in D[g]
        D[g][s] = y
assert all(len(d) == 3 for d in D.values()) and len(D) == 500
Es = {g: {s: E[g][s] for s in D[g] if s in E[g]} for g in D}
wd, wo, ws_ = within(D), within(E), within(Es)
log(f"displaced episodes {sum(len(d) for d in D.values())}, within pairs {int(wd.P.sum())}; failures {sum(sum(d.values()) for d in D.values())}")
q27a = boot_stat(lambda w: icc_w(wd, w), "Q27a_within_displaced")
boot_stat(lambda w: icc_w(ws_, w), "Q27a_original_same_seeds")
boot_stat(lambda w: icc_w(wo, w), "Q27a_original_all_exact")
boot_stat(lambda w: icc_w(wd, w) - icc_w(wo, w), "Q27a_displaced_minus_original_exact")
boot_stat(lambda w: icc_w(wd, w) - icc_w(ws_, w), "Q27a_displaced_minus_original_same_seeds")


def cross_sets(Aset, Bset):
    diff, same = PS(), PS()
    for g in Aset:
        a, b = Aset[g], Bset.get(g, {})
        dp = [(ya, yb) for sa, ya in a.items() for sb, yb in b.items() if sa != sb]
        sp = [(ya, b[sa]) for sa, ya in a.items() if sa in b]
        if dp:
            diff.add_pairs(six[g], dp, list(a.values()) + list(b.values()))
        if sp:
            same.add_pairs(six[g], sp, list(a.values()) + [yb for _, yb in sp])
    return diff, same


for lab, Eo in (("with_seed1", E), ("without_seed1", E_no1)):
    dx, sx = cross_sets(D, Eo)
    wo_ = within(Eo)
    log(f"Q27b {lab}: different-seed pairs {int(dx.P.sum())}, same-seed pairs {int(sx.P.sum())}")
    boot_stat(lambda w: icc_w(dx, w), f"Q27b_cross_diff_seed_{lab}")
    boot_stat(lambda w: icc_w(sx, w), f"Q27b_cross_same_seed_{lab}")
    boot_stat(lambda w: icc_w(dx, w) / np.sqrt(np.where(icc_w(wd, w) * icc_w(wo_, w) > 0, icc_w(wd, w) * icc_w(wo_, w), np.nan)),
              f"Q27b_latent_{lab}")
    res[f"Q27b_npairs_{lab}"] = int(dx.P.sum())
    boot_stat(lambda w: icc_w(sx, w) - icc_w(dx, w), f"Q27b_same_minus_diff_seed_{lab}")


# lead-check estimator (separate task rates, p(1-p) denominators), original without seed 1
def lead_est(w):
    """w: (B, NS) -> dict of arrays."""
    out = defaultdict(lambda: np.zeros(w.shape[0]))
    acc = {k: [np.zeros(w.shape[0]), np.zeros(w.shape[0])] for k in ("wd", "wo3", "woa", "cx", "cs")}
    for t in range(T):
        sel = np.flatnonzero(s_task == t)
        wm = w[:, sel]
        gs = [scenes[i] for i in sel]
        yd = np.array([sum(D[g].values()) for g in gs], float); nd = np.array([len(D[g]) for g in gs], float)
        yoa = np.array([sum(E_no1[g].values()) for g in gs], float); noa = np.array([len(E_no1[g]) for g in gs], float)
        seeds = sorted({s for g in gs for s in D[g]})
        o3 = [{s: E_no1[g][s] for s in seeds if s in E_no1[g]} for g in gs]
        yo3 = np.array([sum(d.values()) for d in o3], float); no3 = np.array([len(d) for d in o3], float)
        pd_ = (wm @ yd) / (wm @ nd); po3 = (wm @ yo3) / (wm @ no3); poa = (wm @ yoa) / (wm @ noa)
        for j, g in enumerate(gs):
            dvals = list(D[g].items()); ovals = list(E_no1[g].items())
            for (sa, a), (sb, b) in combinations(sorted(dvals), 2):
                acc["wd"][0] += wm[:, j] * (a - pd_) * (b - pd_); acc["wd"][1] += wm[:, j] * pd_ * (1 - pd_)
            for (sa, a), (sb, b) in combinations(sorted(o3[j].items()), 2):
                acc["wo3"][0] += wm[:, j] * (a - po3) * (b - po3); acc["wo3"][1] += wm[:, j] * po3 * (1 - po3)
            for (sa, a), (sb, b) in combinations(sorted(ovals), 2):
                acc["woa"][0] += wm[:, j] * (a - poa) * (b - poa); acc["woa"][1] += wm[:, j] * poa * (1 - poa)
            sd = np.sqrt(pd_ * (1 - pd_) * poa * (1 - poa))
            for sa, a in dvals:
                for sb, b in ovals:
                    k = "cs" if sa == sb else "cx"
                    acc[k][0] += wm[:, j] * (a - pd_) * (b - poa); acc[k][1] += wm[:, j] * sd
    r = {k: v[0] / v[1] for k, v in acc.items()}
    r["diff"] = r["wd"] - r["woa"]
    r["lat"] = r["cx"] / np.sqrt(r["wd"] * r["woa"])
    return r


log("lead-check estimator (own implementation), original without seed 1:")
pt = lead_est(np.ones((1, NS)))
lw = [lead_est(W) for W, _ in WS[:3]]
for k in ("wd", "wo3", "woa", "diff", "cx", "cs", "lat"):
    iv = np.array([ci(x[k]) for x in lw])
    res[f"lead_{k}"] = dict(point=float(pt[k][0]), init=iv.mean(0).tolist(), init_sd=iv.std(0, ddof=1).tolist())
    log(f"  lead {k}: {pt[k][0]:.4f} [{iv.mean(0)[0]:.4f}, {iv.mean(0)[1]:.4f}]")
fd = [y for d in D.values() for y in d.values()]
fo = [E_no1[g][s] for g in D for s in D[g] if s in E_no1[g]]
log(f"  failure rate displaced {100 * np.mean(fd):.2f} %, original same seeds {100 * np.mean(fo):.2f} %")
res["lead_fail"] = [100 * float(np.mean(fd)), 100 * float(np.mean(fo))]

# ================================================================ displacement table (perturb S3 / S2)
log("\n## displacement levels (perturb S3 cross with seeds 2-5; S2 same-noise flips)")
REP = {g: {s: S.clean[g][s] for s in (2, 3, 4, 5) if s in S.clean[g]} for g in scenes}
for u in (0, 100, 1000, 3000, 10000):
    ps = PS()
    for g, y0 in lev[u].items():
        ys = list(REP[g].values())
        if len(ys) >= 2:
            ps.add_pairs(six[g], [(y0, v) for v in ys], [y0] + ys)
    boot_stat(lambda w, ps=ps: icc_w(ps, w), f"S3_cross_{u}um")
z0 = lev[0]
for u in (100, 1000, 3000, 10000):
    x = np.array([float(lev[u][g] != z0[g]) if g in lev[u] and g in z0 else 0.0 for g in scenes])
    has = np.array([g in lev[u] and g in z0 for g in scenes])
    boot_stat(scene_mean(x, has), f"S2_flips_vs_level0_{u}um", 100)
fr = np.array([np.mean([z0[g] != v for v in REP[g].values()]) for g in scenes])
boot_stat(scene_mean(fr, np.ones(NS, bool)), "S2_fresh_noise_level0_vs_s2_5", 100)
fl = np.array([float(z0[g] != S.clean[g][0]) for g in scenes])
res["S1_floor_level0_vs_c1_seed0"] = dict(point=100 * float(fl.mean()), n=int(fl.sum()))
log(f"S1 floor (level 0 re-run vs campaign-1 seed 0, outcome differs): {int(fl.sum())} of 500 = {100 * fl.mean():.2f} %")

# ================================================================ Q26 (campaign 7)
log("\n## Q26 (campaign 7)")
N7 = c7
assert len(N7) == 500 and all(sorted(d) == [0, 2, 3] for d in N7.values())
Em = {g: {s: E[g][s] for s in N7[g]} for g in N7}
for g in N7:
    assert all(s in E[g] for s in N7[g])
fn = np.array([np.mean(list(N7[g].values())) for g in scenes])
fm = np.array([np.mean(list(Em[g].values())) for g in scenes])
fx = np.array([np.mean(list(E[g].values())) for g in scenes])
one = np.ones(NS, bool)
boot_stat(scene_mean(fn, one), "N1_fail_noisy", 100)
boot_stat(scene_mean(fm, one), "N1_fail_clean_matched", 100)
boot_stat(scene_mean(fx, one), "N1_fail_clean_exact", 100)
boot_stat(scene_mean(fn - fm, one), "N1_noisy_minus_clean_matched", 100)
boot_stat(scene_mean(fn - fx, one), "N1_noisy_minus_clean_exact", 100)
dis, frs, sf, fs = np.zeros(NS), np.zeros(NS), 0, 0
nS = nF = 0
for g in scenes:
    i = six[g]
    dl, fl_ = [], []
    for s, y in N7[g].items():
        yc = E[g][s]
        others = [v for s2, v in E[g].items() if s2 != s]
        dl.append(y != yc)
        fl_.append(np.mean([yc != o for o in others]))
        sf += int(yc == 0 and y == 1); fs += int(yc == 1 and y == 0)
        nS += int(yc == 0); nF += int(yc == 1)
    dis[i], frs[i] = np.mean(dl), np.mean(fl_)
log(f"N2 flips: S->F {sf} of {nS} clean successes, F->S {fs} of {nF} clean failures; total {sf + fs} of 1500 = {100 * (sf + fs) / 1500:.2f} %")
res["N2_counts"] = dict(SF=sf, FS=fs, nS=nS, nF=nF)
boot_stat(scene_mean(dis, one), "N2_disagree_same_seed", 100)
boot_stat(scene_mean(frs, one), "N2_fresh_noise_same_scenes", 100)
boot_stat(scene_mean(dis - frs, one), "N2_disagree_minus_fresh", 100)
typ = np.array(["never" if sum(E[g].values()) == 0 else ("always" if sum(E[g].values()) == len(E[g]) else "mixed") for g in scenes])
for ty in ("never", "mixed", "always"):
    m = typ == ty
    res[f"N2_type_{ty}"] = dict(scenes=int(m.sum()), disagree=100 * float(dis[m].mean()), fresh=100 * float(frs[m].mean()))
    log(f"N2 scene type {ty}: {m.sum()} scenes, disagreement {100 * dis[m].mean():.2f} %, fresh {100 * frs[m].mean():.2f} %")
w7, wm7 = within(N7), within(Em)
wx = within(E)
boot_stat(lambda w: icc_w(w7, w), "N3_icc_noisy")
boot_stat(lambda w: icc_w(wm7, w), "N3_icc_clean_matched")
boot_stat(lambda w: icc_w(w7, w) - icc_w(wm7, w), "N3_noisy_minus_clean_matched")
boot_stat(lambda w: icc_w(w7, w) - icc_w(wx, w), "N3_noisy_minus_clean_exact")
dx7, sx7 = cross_sets(N7, E)
log(f"N4 pairs: other-noise {int(dx7.P.sum())}, same-noise {int(sx7.P.sum())}")
boot_stat(lambda w: icc_w(sx7, w), "N4_same_noise")
boot_stat(lambda w: icc_w(dx7, w), "N4_other_noise")
boot_stat(lambda w: icc_w(dx7, w) - icc_w(wx, w), "N4_other_minus_clean_among")
boot_stat(lambda w: icc_w(sx7, w) - icc_w(dx7, w), "N4_same_minus_other_noise")
boot_stat(lambda w: icc_w(wx, w), "A1_clean_exact_all")


def ref_auroc(scored, pool_of, m):
    num = den = 0.0
    for t in range(T):
        F = np.zeros(m + 1); Sx = np.zeros(m + 1); nf = ns = 0
        for g in scenes:
            if S.tix[g[0]] != t:
                continue
            for s, y in scored.get(g, {}).items():
                pool = pool_of(g, s)
                if len(pool) < m:
                    continue
                pmf = stats.hypergeom(len(pool), sum(pool), m).pmf(np.arange(m + 1))
                if y:
                    F += pmf; nf += 1
                else:
                    Sx += pmf; ns += 1
        cS = np.cumsum(Sx)
        num += sum(F[a] * (cS[a - 1] if a > 0 else 0.0) for a in range(m + 1)) + 0.5 * float(F @ Sx)
        den += nf * ns
    return 100 * num / den, int(den)


for lab, sc in (("noisy", N7), ("clean_matched", Em)):
    for m in (1, 2, 4):
        v, P = ref_auroc(sc, lambda g, s: [v for s2, v in E[g].items() if s2 != s], m)
        res[f"N4_ref_{lab}_m{m}"] = dict(point=v, pairs=P)
        log(f"N4 replicate reference {lab} m = {m}: {v:.3f} ({P} pairs)")
for m in (1, 2, 4):
    v, P = ref_auroc(E, lambda g, s: [v for s2, v in E[g].items() if s2 != s], m)
    res[f"A2_ref_clean_exact_m{m}"] = dict(point=v, pairs=P)
    log(f"A2 replicate reference clean exact m = {m}: {v:.3f} ({P} pairs)")
# displaced-scene replicate reference (D4) m = 1 both ways, for the record
v, P = ref_auroc(D, lambda g, s: [v for s2, v in E[g].items() if s2 != s], 1)
res["D4_displaced_by_original_m1"] = dict(point=v, pairs=P)
log(f"D4 displaced scored by original m = 1: {v:.3f} ({P} pairs)")
# perturb S4: level episode (seed 0) scored by m = 1 of the clean seeds 2-5 replicates (3 mm, 10 mm)
for u in (3000, 10000):
    v, P = ref_auroc({g: {0: y} for g, y in lev[u].items()}, lambda g, s: list(REP[g].values()), 1)
    res[f"S4_ref_m1_{u}um"] = dict(point=v, pairs=P)
    log(f"S4 level {u} um scored by m = 1 of seeds 2-5: {v:.3f} ({P} pairs)")
# campaign 5 (re-planning every 5 steps) vs the clean re-plan-10 rollouts of the same cells and seeds (B8)
c5, c5recs, _ = S.campaign("c5")
assert all(sorted(d) == [0, 2, 3] for d in c5.values()) and len(c5) == 500
E5 = {g: {s: E[g][s] for s in c5[g]} for g in c5}
f5 = np.array([np.mean(list(c5[g].values())) for g in scenes])
f10 = np.array([np.mean(list(E5[g].values())) for g in scenes])
boot_stat(scene_mean(f5 - f10, one), "B8_replan5_minus_10_fail", 100)
w5 = within(c5)
boot_stat(lambda w: icc_w(w5, w), "B8_icc_replan5")
nE = sum(len(d) for d in E.values()); kE = sum(sum(d.values()) for d in E.values())
res["E_set"] = dict(episodes=nE, failures=kE, never=int((typ == 'never').sum()), mixed=int((typ == 'mixed').sum()),
                    always=int((typ == 'always').sum()))
log(f"E set: {nE} episodes, {kE} failures; scenes never / mixed / always {res['E_set']['never']} / {res['E_set']['mixed']} / {res['E_set']['always']}")

# ================================================================ G4 (pi0.5 valid set)
log("\n## G4 (pi0.5 campaign6_valid)")
p6, _ = A.load_valid("p6")
P5 = defaultdict(dict)
for r in p6:
    g = (A.short(r["task"]), int(r["init"]))
    assert int(r["seed"]) not in P5[g]
    P5[g][int(r["seed"])] = A.fail(r)
assert set(P5) == set(scenes) and all(sorted(d) == [0, 1, 2] for d in P5.values())
kp = sum(sum(d.values()) for d in P5.values())
log(f"pi0.5 valid: {len(p6)} episodes, {kp} failures = {100 * kp / len(p6):.2f} %")
res["G4_fail"] = dict(failures=kp, n=len(p6))
ks = np.array([sum(P5[g].values()) for g in scenes])
c_share = ks[ks >= 2].sum() / ks.sum()
log(f"Q24 (c) failures in scenes with k >= 2: {int(ks[ks >= 2].sum())} of {int(ks.sum())} = {100 * c_share:.2f} %; scenes k=1/2/3: "
    f"{int((ks == 1).sum())} / {int((ks == 2).sum())} / {int((ks == 3).sum())}")
res["Q24c"] = dict(num=int(ks[ks >= 2].sum()), den=int(ks.sum()), k1=int((ks == 1).sum()), k2=int((ks == 2).sum()), k3=int((ks == 3).sum()))
wp = within(P5)
boot_stat(lambda w: icc_w(wp, w), "G4_icc_pi05")
x = np.array([np.mean(list(E[g].values())) for g in scenes])
y = np.array([np.mean(list(P5[g].values())) for g in scenes])


def rowcorr(a, b):
    a = a - a.mean(-1, keepdims=True); b = b - b.mean(-1, keepdims=True)
    den = np.sqrt((a * a).sum(-1) * (b * b).sum(-1))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, (a * b).sum(-1) / den, np.nan)


def corr_stats(idx_by_task):
    """idx_by_task: list per task of index arrays (B, n_t) into the task's cells. Returns Fisher Spearman, centred Pearson."""
    zs = 0.0; ws = 0.0; cx, cy = [], []
    for t in range(T):
        ix = np.flatnonzero(s_task == t)
        ii = ix[idx_by_task[t]]
        xt, yt = x[ii], y[ii]
        r = rowcorr(stats.rankdata(xt, axis=-1), stats.rankdata(yt, axis=-1))
        ok = np.isfinite(r)
        zs = zs + np.where(ok, (len(ix) - 3) * np.arctanh(np.clip(np.nan_to_num(r), -0.999999, 0.999999)), 0)
        ws = ws + np.where(ok, len(ix) - 3, 0)
        cx.append(xt - xt.mean(-1, keepdims=True)); cy.append(yt - yt.mean(-1, keepdims=True))
    sp = np.tanh(zs / np.maximum(ws, 1e-12))
    pc = rowcorr(np.concatenate(cx, -1), np.concatenate(cy, -1))
    return sp, pc


ident = [np.arange((s_task == t).sum())[None, :] for t in range(T)]
sp0, pc0 = corr_stats(ident)
sps, pcs = [], []
for i in range(R_RUNS):
    rng = np.random.default_rng(70000 + i)
    idx = [rng.integers(0, (s_task == t).sum(), size=(NB, (s_task == t).sum())) for t in range(T)]
    a, b = corr_stats(idx)
    sps.append(ci(a)); pcs.append(ci(b))
sps, pcs = np.array(sps), np.array(pcs)
res["G4_spearman_fisher"] = dict(point=float(sp0[0]), init=sps.mean(0).tolist(), init_sd=sps.std(0, ddof=1).tolist())
res["G4_pearson_centred"] = dict(point=float(pc0[0]), init=pcs.mean(0).tolist(), init_sd=pcs.std(0, ddof=1).tolist())
log(f"G4 Spearman (Fisher, within task): {sp0[0]:.4f} [{sps.mean(0)[0]:.4f}, {sps.mean(0)[1]:.4f}] (MC sd {sps.std(0, ddof=1)})")
log(f"G4 task-centred Pearson: {pc0[0]:.4f} [{pcs.mean(0)[0]:.4f}, {pcs.mean(0)[1]:.4f}] (MC sd {pcs.std(0, ddof=1)})")
json.dump(res, open(OUT / "l2.json", "w"), indent=1)
(OUT / "l2.txt").write_text("\n".join(txt) + "\n")
