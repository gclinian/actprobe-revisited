"""Lead's independent check of the replicate analysis (round 4, item A) from the campaign records only.
LIBERO-10; exact replicates of an initial state = noise seeds 0, 2, 3, 4, 5 (campaign 2 reuses the seed-0 scene)
plus seed 1 where results/own/twin_pairs.csv says the seed-0/seed-1 pair is an exact twin.
Prints: counts; pairwise within-task correlation of outcomes sharing an initial state (pairs of exact replicates,
outcomes centred by the task's failure rate over the episodes used); distribution of failures per initial state
for states with exactly n replicates; same-task AUROC of the score 'failure fraction of m other exact replicates'
(m = 1: average over 200 random choices; m = all others)."""
import json, csv, collections, itertools, random, numpy as np
random.seed(0); rng = np.random.default_rng(0)
ep = collections.defaultdict(dict)   # (task, init) -> seed -> fail
for camp in ("campaign1", "campaign2"):
    try:
        for l in open(f"data/smolvla_nominal/{camp}/episodes.jsonl"):
            r = json.loads(l)
            if r["bench"] == "libero_10" and not r.get("error"):
                ep[(r["task"], r["init"])][r["seed"]] = int(not r["success"])
    except FileNotFoundError:
        pass
exact1 = set()
rows = list(csv.DictReader(open("results/own/twin_pairs.csv")))
tk = [k for k in rows[0] if k in ("task", "task_name")][0] if any(k in rows[0] for k in ("task", "task_name")) else None
for r in rows:
    if r.get("suite", r.get("bench", "")) == "libero_10" and str(r["exact_twin"]).lower() in ("1", "true"):
        exact1.add((r[tk], int(r["init"])))
E = {}
for k, d in ep.items():
    seeds = [s for s in d if s != 1 or k in exact1]
    E[k] = [d[s] for s in sorted(seeds)]
n_eps = sum(len(v) for v in E.values())
print("LIBERO-10 episodes in exact-replicate sets:", n_eps, "| initial states by number of exact replicates:",
      dict(sorted(collections.Counter(len(v) for v in E.values()).items())), "| exact-twin (seed 1) states:", len(exact1))
task_eps = collections.defaultdict(list)
for (t, i), v in E.items():
    if len(v) >= 2: task_eps[t].append(v)
num = den = 0.0
for t, groups in task_eps.items():
    allv = [x for g in groups for x in g]; p = np.mean(allv)
    for g in groups:
        for a, b in itertools.combinations(g, 2):
            num += (a - p) * (b - p); den += p * (1 - p)
print(f"pairwise within-task correlation (states with >= 2 exact replicates): {num/den:.3f}")
for n in sorted(set(len(v) for v in E.values())):
    c = collections.Counter(sum(v) for v in E.values() if len(v) == n)
    print(f"  states with {n} replicates: failures per state ->", [c.get(k, 0) for k in range(n + 1)])
def same_task_auc(score_fn):
    U = P = 0.0
    for t in task_eps:
        pos, neg = [], []
        for (tt, i), v in E.items():
            if tt != t or len(v) < 2: continue
            for j, y in enumerate(v):
                (pos if y else neg).append(score_fn(v, j))
        if pos and neg:
            a = np.array(pos)[:, None]; b = np.array(neg)[None, :]
            U += (a > b).sum() + 0.5 * (a == b).sum(); P += a.size * b.size
    return 100 * U / P, int(P)
def others_all(v, j): o = v[:j] + v[j+1:]; return sum(o) / len(o)
a, P = same_task_auc(others_all); print(f"replicate reference, all other exact replicates: same-task AUROC {a:.1f} ({P} pairs)")
res = []
for _ in range(200):
    def one(v, j):
        o = v[:j] + v[j+1:]; return o[rng.integers(len(o))]
    res.append(same_task_auc(one)[0])
print(f"replicate reference, one other replicate (200 draws): same-task AUROC {np.mean(res):.1f}")

# ---- fixture shift inside tasks (kitchen / study tasks: seed 1 has fixtures shifted by about 1 cm; living-room
# tasks are the control, seed 1 shares the scene). Pairs among the exact seeds (0, 2, 3, 4, 5) against pairs that
# involve seed 1; correlation with outcomes centred by the task rate over the episodes used; bootstrap over
# initial states inside task.
allep = collections.defaultdict(dict)
for camp in ("campaign1", "campaign2"):
    try:
        for l in open(f"data/smolvla_nominal/{camp}/episodes.jsonl"):
            r = json.loads(l)
            if r["bench"] == "libero_10" and not r.get("error"):
                allep[(r["task"], r["init"])][r["seed"]] = int(not r["success"])
    except FileNotFoundError:
        pass
def pair_stats(cells, pairsel):
    byt = collections.defaultdict(list)
    for k in cells: byt[k[0]].append(k)
    num = den = 0.0; dis = n = 0
    for t, ks in byt.items():
        p = np.mean([v for k in ks for v in allep[k].values()])
        for k in ks:
            for a, b in pairsel(allep[k]):
                num += (allep[k][a] - p) * (allep[k][b] - p); den += p * (1 - p); dis += allep[k][a] != allep[k][b]; n += 1
    return num / den, 100 * dis / n, n
exact_pairs = lambda d: list(itertools.combinations(sorted(s for s in d if s != 1), 2))
shift_pairs = lambda d: [(1, b) for b in sorted(s for s in d if s != 1)] if 1 in d else []
print("\nFixture shift (pairs among seeds 0,2,3,4,5 vs pairs with seed 1), bootstrap over initial states within task:")
for name, cells in [("kitchen/study tasks (seed 1 fixture-shifted)", [k for k in allep if k not in exact1]),
                    ("living-room tasks (control, seed 1 same scene)", [k for k in allep if k in exact1])]:
    e = pair_stats(cells, exact_pairs); s = pair_stats(cells, shift_pairs)
    byt = collections.defaultdict(list)
    for k in cells: byt[k[0]].append(k)
    diffs = []
    for _ in range(1000):
        samp = []
        for t, ks in byt.items():
            idx = rng.integers(len(ks), size=len(ks)); samp += [ks[i] for i in idx]
        a = pair_stats(samp, exact_pairs); b = pair_stats(samp, shift_pairs); diffs.append((a[0] - b[0], a[1] - b[1]))
    lo, hi = np.percentile(np.array(diffs), [2.5, 97.5], axis=0)
    print(f"  {name}: exact pairs corr {e[0]:.3f}, disagree {e[1]:.1f} % (n={e[2]}) | with seed 1: corr {s[0]:.3f}, disagree {s[1]:.1f} % (n={s[2]}) | "
          f"diff corr {e[0]-s[0]:+.3f} [{lo[0]:+.3f}, {hi[0]:+.3f}], diff disagree {e[1]-s[1]:+.1f} [{lo[1]:+.1f}, {hi[1]:+.1f}]")
