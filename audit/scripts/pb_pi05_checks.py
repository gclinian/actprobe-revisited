"""[exp-PB] π0.5-only numbers of Paper B §10 that scripts/lead_check_pi0.py does not print, with its definitions.
Run inside the S-E overlay:  bash scripts/g0b_run.sh scratch/g0b/out/real_S-E/root python -B scripts/pb_pi05_checks.py
Reads data/pi05_nominal/campaign6/episodes.jsonl only (-> campaign6_valid in the overlay). Prints:
 (a) within-task outcome correlation over the nine tasks other than KITCHEN_SCENE8 (two moka pots): the pairwise ICC
     of lead_check_pi0.icc() (outcomes centred by the task's failure rate over the scenes used; all seed pairs of a
     scene), bootstrap over scenes within task as lead_check_pi0.boot() (1000 draws, rng seed 0), failures / episodes;
 (b) the gate 'do not start when both other attempts failed' on the symmetric definition (every rollout of a scene in
     turn as the target, the other two as history; the definition scratch/draft_number_check6.md F2 used for 2.0 % / 18 %):
     refused successes / all successes, refused failures / all failures."""
import collections, itertools, json
import numpy as np
rng = np.random.default_rng(0)
pi = collections.defaultdict(dict)
for l in open("data/pi05_nominal/campaign6/episodes.jsonl"):
    r = json.loads(l)
    if not r.get("error"):
        pi[(r["task"].split("/")[-1], int(r["init"]))][int(r["seed"])] = int(not r["success"])
def icc(scenes):
    num = den = 0.0
    g = collections.defaultdict(list)
    for k in scenes: g[k[0]].append(k)
    for t, ks in g.items():
        p = np.mean([v for k in ks for v in pi[k].values()])
        for k in ks:
            for a, b in itertools.combinations(sorted(pi[k]), 2):
                num += (pi[k][a] - p) * (pi[k][b] - p); den += p * (1 - p)
    return num / den if den > 0 else np.nan
def boot(fn, scenes, B=1000):
    g = collections.defaultdict(list)
    for k in scenes: g[k[0]].append(k)
    v = []
    for _ in range(B):
        s = []
        for t, ks in g.items(): s += [ks[i] for i in rng.integers(len(ks), size=len(ks))]
        v.append(fn(s))
    return np.nanpercentile(v, [2.5, 97.5])
n = sum(len(v) for v in pi.values()); f = sum(sum(v.values()) for v in pi.values())
print(f"pi05 episodes {n}, failures {f}, scenes {len(pi)}")
rest = [k for k in pi if not k[0].startswith("KITCHEN_SCENE8") and len(pi[k]) >= 2]
moka = [k for k in pi if k[0].startswith("KITCHEN_SCENE8")]
fr = sum(sum(pi[k].values()) for k in rest); er = sum(len(pi[k]) for k in rest)
lo, hi = boot(icc, rest)
print(f"(a) nine tasks without KITCHEN_SCENE8: {er} episodes, {fr} failures, {len({k[0] for k in rest})} tasks; "
      f"within-task correlation {icc(rest):.3f} [{lo:.3f}, {hi:.3f}]")
lo, hi = boot(icc, moka)
print(f"    KITCHEN_SCENE8 alone: {sum(len(pi[k]) for k in moka)} episodes, {sum(sum(pi[k].values()) for k in moka)} failures; "
      f"correlation {icc(moka):.3f} [{lo:.3f}, {hi:.3f}]")
full = [k for k in pi if all(s in pi[k] for s in (0, 1, 2))]
rs = rf = ns = nf = 0
for k in full:
    for s in (0, 1, 2):
        h = sum(pi[k][o] for o in (0, 1, 2) if o != s)
        if pi[k][s]: nf += 1; rf += h == 2
        else: ns += 1; rs += h == 2
print(f"(b) gate 'both other attempts failed', every rollout as target ({len(full)} scenes): refuses {rs} of {ns} successes "
      f"({100*rs/ns:.1f} %), avoids {rf} of {nf} failures ({100*rf/nf:.1f} %)")
