"""[exp-PB] The paired form of the fixture-shift comparison of Paper B §5 ('+4.6 [0.8, 8.2]', rounds/04/REPORT.md §A3:
'seed 1 against seeds 2-5 minus seed 0 against seeds 2-5'), which scripts/lead_check_reps.py does not print.
Run inside the S-D overlay:  bash scripts/g0b_run.sh scratch/g0b/out/real_S-D/root python -B scripts/pb_reps_paired.py
Reads data/smolvla_nominal/campaign1 and campaign2 episodes.jsonl (LIBERO-10) and results/own/twin_pairs.csv (exact
twins = LIVING_ROOM control) as lead_check_reps.py does. Definition (reconstructed from the round-4 text; the original
computation is not in a file): per initial state with seed 0, seed 1 and seeds 2-5, D1 = share of seeds 2-5 whose
outcome differs from seed 1, D0 = the same for seed 0; d = D1 - D0, mean over initial states (each weight 1), in points;
95 % bootstrap over initial states within task (2000 draws, rng seed 0). Shifted tasks = initial states whose seed-1
twin is not exact; control = exact twins."""
import collections, csv, json
import numpy as np
rng = np.random.default_rng(0)
ep = collections.defaultdict(dict)
for camp in ("campaign1", "campaign2"):
    for l in open(f"data/smolvla_nominal/{camp}/episodes.jsonl"):
        r = json.loads(l)
        if r["bench"] == "libero_10" and not r.get("error"):
            ep[(r["task"], r["init"])][r["seed"]] = int(not r["success"])
rows = list(csv.DictReader(open("results/own/twin_pairs.csv")))
tk = [k for k in rows[0] if k in ("task", "task_name")][0]
exact1 = {(r[tk], int(r["init"])) for r in rows if r.get("suite", r.get("bench", "")) == "libero_10" and str(r["exact_twin"]).lower() in ("1", "true")}
def d_of(k):
    v = ep[k]; o = [v[s] for s in (2, 3, 4, 5) if s in v]
    return 100 * (np.mean([x != v[1] for x in o]) - np.mean([x != v[0] for x in o]))
for name, sel in (("shifted (kitchen/study)", lambda k: k not in exact1), ("control (living room)", lambda k: k in exact1)):
    ks = [k for k in ep if sel(k) and 0 in ep[k] and 1 in ep[k] and all(s in ep[k] for s in (2, 3, 4, 5))]
    d = np.array([d_of(k) for k in ks])
    g = collections.defaultdict(list)
    for i, k in enumerate(ks): g[k[0]].append(i)
    bs = []
    for _ in range(2000):
        idx = np.concatenate([np.array(ix)[rng.integers(len(ix), size=len(ix))] for ix in g.values()])
        bs.append(d[idx].mean())
    lo, hi = np.percentile(bs, [2.5, 97.5])
    print(f"{name}: {len(ks)} initial states in {len(g)} tasks; seed 1 vs seeds 2-5 minus seed 0 vs seeds 2-5: {d.mean():+.1f} [{lo:+.1f}, {hi:+.1f}] points")
