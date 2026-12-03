"""Lead's own check of the second-policy (pi0) numbers; read-only, prints only. Uses episodes.jsonl files only.
  - pi0 failure rate; per noise seed
  - pi0 within-task correlation of outcomes between replicates of one scene (pairs of noise seeds), centred by the
    task failure rate; bootstrap over scenes within task
  - cross-policy: pi0 failure fraction of a scene against the SmolVLA failure fraction of the same scene (exact
    replicates, seeds 0, 2-5): Spearman inside task (Fisher-averaged), and same-task AUROC of pi0 episodes scored
    by the SmolVLA failure fraction of their scene
Written independently of scripts/rep_pi0_analysis.py."""
import json, collections, itertools, numpy as np
from scipy.stats import spearmanr
rng = np.random.default_rng(0)
def load(path):
    out = []
    for l in open(path):
        r = json.loads(l)
        if not r.get("error"): out.append(r)
    return out
short = lambda t: t.split("/")[-1]
pi = collections.defaultdict(dict)
# [2026-11-19, after number check 4] the re-run of the one crashed episode is read too (1,500 episodes)
# [2026-11-19, round 5] POLICY=pi05 reads the pi0.5 campaign instead (data/pi05_nominal/campaign6 + its re-runs);
# all printed lines then describe pi0.5 although the variable names say pi.
import glob, os
POL = os.environ.get("POLICY", "pi0")
_files = {"pi0": sorted(glob.glob("data/pi0_nominal/campaign3b/episodes.jsonl") + glob.glob("data/pi0_nominal/campaign3b_rerun_b*/episodes.jsonl")),  # [exp-G0F] E4
          "pi05": sorted(glob.glob("data/pi05_nominal/campaign6/episodes.jsonl")
                         + glob.glob("data/pi05_nominal/campaign6_rerun_b*/episodes.jsonl"))}[POL]
print(f"policy {POL}; files {_files}")
for _f in _files:
    for r in load(_f):
        pi[(short(r["task"]), int(r["init"]))][int(r["seed"])] = int(not r["success"])
sm = collections.defaultdict(dict)
for camp in ("campaign1", "campaign2"):
    for r in load(f"data/smolvla_nominal/{camp}/episodes.jsonl"):
        if r["bench"] == "libero_10" and r["seed"] != 1:
            sm[(short(r["task"]), r["init"])][r["seed"]] = int(not r["success"])
n = sum(len(v) for v in pi.values()); f = sum(sum(v.values()) for v in pi.values())
print(f"{POL} episodes {n}, failures {f} ({100*f/n:.1f} %), scenes {len(pi)}, per seed:",
      {s: sum(1 for v in pi.values() if s in v) for s in sorted({s for v in pi.values() for s in v})})
byt = collections.defaultdict(list)
for k in pi: byt[k[0]].append(k)
def icc(scenes):
    num = den = 0.0; cnt = 0
    g = collections.defaultdict(list)
    for k in scenes: g[k[0]].append(k)
    for t, ks in g.items():
        vals = [v for k in ks for v in pi[k].values()]
        p = np.mean(vals)
        for k in ks:
            for a, b in itertools.combinations(sorted(pi[k]), 2):
                num += (pi[k][a] - p) * (pi[k][b] - p); den += p * (1 - p); cnt += 1
    return (num / den if den > 0 else np.nan), cnt
def boot(fn, scenes, B=1000):
    g = collections.defaultdict(list)
    for k in scenes: g[k[0]].append(k)
    v = []
    for _ in range(B):
        s = []
        for t, ks in g.items(): s += [ks[i] for i in rng.integers(len(ks), size=len(ks))]
        v.append(fn(s))
    return np.nanpercentile(v, [2.5, 97.5])
multi = [k for k in pi if len(pi[k]) >= 2]
if len(multi) >= 50:
    r, c = icc(multi); lo, hi = boot(lambda s: icc(s)[0], multi)
    print(f"{POL} within-task outcome correlation among replicates: {r:.3f} [{lo:.3f}, {hi:.3f}] ({c} pairs, {len(multi)} scenes)")
common = [k for k in pi if k in sm and len(sm[k]) >= 4]
def fisher(scenes):
    g = collections.defaultdict(list)
    for k in scenes: g[k[0]].append(k)
    z = []; w = []
    for t, ks in g.items():
        x = [np.mean(list(sm[k].values())) for k in ks]; y = [np.mean(list(pi[k].values())) for k in ks]
        if len(set(x)) > 1 and len(set(y)) > 1 and len(ks) > 3:
            rho = spearmanr(x, y)[0]; z.append(np.arctanh(np.clip(rho, -0.999, 0.999))); w.append(len(ks) - 3)
    return np.tanh(np.average(z, weights=w)) if z else np.nan
def xauc(scenes):
    g = collections.defaultdict(list)
    for k in scenes: g[k[0]].append(k)
    num = den = 0.0
    for t, ks in g.items():
        sc = [(np.mean(list(sm[k].values())), y) for k in ks for y in pi[k].values()]
        fs = np.array([s for s, y in sc if y == 1]); ss = np.array([s for s, y in sc if y == 0])
        if len(fs) and len(ss):
            d = fs[:, None] - ss[None, :]; num += (d > 0).sum() + 0.5 * (d == 0).sum(); den += d.size
    return 100 * num / den
lo, hi = boot(fisher, common); l2, h2 = boot(xauc, common)
print(f"cross-policy, {len(common)} scenes: Spearman within task (Fisher) {fisher(common):.3f} [{lo:.3f}, {hi:.3f}]; "
      f"pi0 episodes scored by SmolVLA failure fraction of the scene: same-task AUROC {xauc(common):.1f} [{l2:.1f}, {h2:.1f}]")
# --- added 2026-11-19 (three seeds): replicate reference for pi0, own computation -------------------------------
def rep_auc(scenes, m, draws=20):
    """Same-task AUROC of a pi0 episode scored by the failure fraction of m other pi0 rollouts of its scene
    (m = number of other replicates used; mean over random choices of the m others)."""
    g = collections.defaultdict(list)
    for k in scenes: g[k[0]].append(k)
    out = []
    for _ in range(draws):
        num = den = 0.0
        for t, ks in g.items():
            sc = []
            for k in ks:
                seeds = sorted(pi[k])
                for s in seeds:
                    oth = [o for o in seeds if o != s]
                    if len(oth) < m: continue
                    pick = rng.choice(oth, size=m, replace=False)
                    sc.append((np.mean([pi[k][o] for o in pick]), pi[k][s]))
            fs = np.array([s for s, y in sc if y == 1]); ss = np.array([s for s, y in sc if y == 0])
            if len(fs) and len(ss):
                d = fs[:, None] - ss[None, :]; num += (d > 0).sum() + 0.5 * (d == 0).sum(); den += d.size
        out.append(100 * num / den)
    return float(np.mean(out))
for m in (1, 2):
    ok = [k for k in pi if len(pi[k]) >= m + 1]
    if len(ok) >= 50:
        lo, hi = boot(lambda s: rep_auc(s, m, draws=3), ok, B=300)
        print(f"{POL} replicate reference, m={m}: same-task AUROC {rep_auc(ok, m):.1f} [{lo:.1f}, {hi:.1f}] ({len(ok)} scenes)")
allf = sum(1 for k in pi if len(pi[k]) >= 3 and sum(pi[k].values()) == len(pi[k]))
nof = sum(1 for k in pi if len(pi[k]) >= 3 and sum(pi[k].values()) == 0)
n3 = sum(1 for k in pi if len(pi[k]) >= 3)
print(f"{POL} scenes with >= 3 rollouts: {n3}; never fail {nof}; always fail {allf}")
# --- added 2026-11-19: correlation of the scene difficulties of the two policies, corrected for the number of
# rollouts (own computation). Observed: Pearson between the scene failure fractions, centred by task, pooled over
# tasks. Reliability of a mean of n rollouts with pairwise outcome correlation rho: n*rho / (1 + (n-1)*rho).
def icc_of(d, scenes):
    num = den = 0.0
    g = collections.defaultdict(list)
    for k in scenes: g[k[0]].append(k)
    for t, ks in g.items():
        p = np.mean([v for k in ks for v in d[k].values()])
        for k in ks:
            for a, b in itertools.combinations(sorted(d[k]), 2):
                num += (d[k][a] - p) * (d[k][b] - p); den += p * (1 - p)
    return num / den if den > 0 else np.nan
def latent(scenes):
    g = collections.defaultdict(list)
    for k in scenes: g[k[0]].append(k)
    xs = []; ys = []
    for t, ks in g.items():
        x = np.array([np.mean(list(sm[k].values())) for k in ks]); y = np.array([np.mean(list(pi[k].values())) for k in ks])
        xs.append(x - x.mean()); ys.append(y - y.mean())
    x = np.concatenate(xs); y = np.concatenate(ys)
    r = float((x * y).sum() / np.sqrt((x * x).sum() * (y * y).sum()))
    rs, rp = icc_of(sm, scenes), icc_of(pi, scenes)
    ns = np.mean([len(sm[k]) for k in scenes]); npi = np.mean([len(pi[k]) for k in scenes])
    rel_s = ns * rs / (1 + (ns - 1) * rs); rel_p = npi * rp / (1 + (npi - 1) * rp)
    lat = r / np.sqrt(rel_s * rel_p) if rel_s > 0 and rel_p > 0 else np.nan
    return r, rs, rp, rel_s, rel_p, lat
r, rs, rp, rel_s, rel_p, lat = latent(common)
bs = []
g = collections.defaultdict(list)
for k in common: g[k[0]].append(k)
for _ in range(2000):
    s = []
    for t, ks in g.items(): s += [ks[i] for i in rng.integers(len(ks), size=len(ks))]
    bs.append(latent(s))
bs = np.array(bs)
q = lambda j: np.nanpercentile(bs[:, j], [2.5, 97.5])
print(f"centred Pearson of scene failure fractions {r:.3f} [{q(0)[0]:.3f}, {q(0)[1]:.3f}]; "
      f"pairwise outcome correlation SmolVLA {rs:.3f}, pi0 {rp:.3f}; reliabilities {rel_s:.2f} [{q(3)[0]:.2f}, {q(3)[1]:.2f}] and "
      f"{rel_p:.2f} [{q(4)[0]:.2f}, {q(4)[1]:.2f}]; corrected correlation {lat:.2f} [{q(5)[0]:.2f}, {q(5)[1]:.2f}] "
      f"(share of bootstrap draws with corrected value above 0.7: {np.mean(bs[:, 5] > 0.7):.3f}, undefined: {np.mean(np.isnan(bs[:, 5])):.3f})")
# --- added 2026-11-19: pi0, forward in time: failure rate of the seed-2 attempt by the number of failed attempts
# with seeds 0 and 1 in the same scene, against the expectation from the task's failure rate alone; the gate
# "do not start when both earlier attempts failed". Scenes with all three seeds in campaign3b only.
if not all(len(v) >= 3 for v in pi.values()):
    print("not all scenes have three rollouts yet: the forward-in-time blocks below use the complete scenes only")
full = [k for k in pi if all(s in pi[k] for s in (0, 1, 2))]
if len(full) < 50:
    raise SystemExit("fewer than 50 complete scenes: stopping before the forward-in-time blocks")
trate = {t: np.mean([pi[k][2] for k in full if k[0] == t]) for t in {k[0] for k in full}}
for h in (0, 1, 2):
    ks = [k for k in full if pi[k][0] + pi[k][1] == h]
    print(f"{POL}, {h} of 2 earlier attempts failed: {len(ks)} scenes, third attempt fails {100*np.mean([pi[k][2] for k in ks]):.1f} % "
          f"(task failure rates alone: {100*np.mean([trate[k[0]] for k in ks]):.1f} %)")
ks = [k for k in full if pi[k][0] + pi[k][1] == 2]
ns = sum(1 for k in full if pi[k][2] == 0); nf = sum(1 for k in full if pi[k][2] == 1)
print(f"{POL} gate 'both earlier attempts failed': refuses {100*sum(1 for k in ks if pi[k][2]==0)/ns:.1f} % of the successes, "
      f"avoids {100*sum(1 for k in ks if pi[k][2]==1)/nf:.1f} % of the failures ({len(full)} scenes)")

# --- added 2026-11-19 after number check 4: the same forward-in-time statistic averaged over the three choices of
# the target rollout (the seeds are exchangeable; one ordering is noisy), with a bootstrap over scenes within task.
def fwd(scenes):
    tr = collections.defaultdict(list)
    for k in scenes: tr[k[0]] += [pi[k][s] for s in (0, 1, 2)]
    tr = {t: np.mean(v) for t, v in tr.items()}
    obs = {0: [], 1: [], 2: []}; exp = {0: [], 1: [], 2: []}
    for k in scenes:
        for s in (0, 1, 2):
            h = sum(pi[k][o] for o in (0, 1, 2) if o != s)
            obs[h].append(pi[k][s]); exp[h].append(tr[k[0]])
    return [100 * np.mean(obs[h]) for h in (0, 1, 2)] + [100 * (np.mean(obs[h]) - np.mean(exp[h])) for h in (0, 1, 2)] + [len(obs[h]) for h in (0, 1, 2)]
full = [k for k in pi if all(s in pi[k] for s in (0, 1, 2))]
v = fwd(full)
g = collections.defaultdict(list)
for k in full: g[k[0]].append(k)
bs = []
for _ in range(2000):
    s_ = []
    for t, ks in g.items(): s_ += [ks[i] for i in rng.integers(len(ks), size=len(ks))]
    bs.append(fwd(s_)[:6])
bs = np.array(bs)
for h in (0, 1, 2):
    lo, hi = np.percentile(bs[:, 3 + h], [2.5, 97.5])
    print(f"{POL}, all three choices of the target rollout: {h} of the 2 other attempts failed ({v[6+h]} target rollouts): target fails "
          f"{v[h]:.1f} %, minus the task failure rate {v[3+h]:+.1f} [{lo:+.1f}, {hi:+.1f}] points")
