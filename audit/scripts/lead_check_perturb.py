"""Lead's own check of the scene-sensitivity campaign (campaign 4); read-only, prints only.
Uses only episodes.jsonl of campaigns 1, 2, 4 (outcomes, lengths). Written independently of scripts/perturb_analysis.py.
For each perturbation level (noise seed 0, objects displaced by delta):
  floor      : level 0 against the campaign-1 seed-0 recording (same scene, same noise): outcome / length agreement
  same noise : outcome disagreement of the level's episode with the level-0 re-run of the scene
  other noise: outcome disagreement with the exact replicates of seeds 2-5 (D), against the disagreement among
               seeds 2-5 themselves (DE); bootstrap over scenes within task (1000 resamples)
"""
import json, collections, itertools, numpy as np
rng = np.random.default_rng(0)
def load(camp):
    out = []
    for l in open(f"data/smolvla_nominal/{camp}/episodes.jsonl"):
        r = json.loads(l)
        if r["bench"] == "libero_10" and not r.get("error"):
            out.append(r)
    return out
c1 = {(r["task"], r["init"], r["seed"]): r for r in load("campaign1")}
c2 = {(r["task"], r["init"], r["seed"]): r for r in load("campaign2")}
c4 = collections.defaultdict(dict)
for r in load("campaign4"):
    c4[r["perturb_um"]][(r["task"], r["init"])] = r
fail = lambda r: int(not r["success"])
levels = sorted(c4)
print("campaign-4 episodes per level (um):", {u: len(c4[u]) for u in levels})
if 0 in c4:
    sc = [k for k in c4[0] if (k[0], k[1], 0) in c1]
    so = np.mean([fail(c4[0][k]) == fail(c1[(k[0], k[1], 0)]) for k in sc])
    sl = np.mean([fail(c4[0][k]) == fail(c1[(k[0], k[1], 0)]) and c4[0][k]["T"] == c1[(k[0], k[1], 0)]["T"] for k in sc])
    print(f"floor (level 0 vs campaign-1 recording), {len(sc)} scenes: same outcome {100*so:.1f} %, same outcome and length {100*sl:.1f} %")
def boot(scenes, f):
    byt = collections.defaultdict(list)
    for k in scenes: byt[k[0]].append(k)
    v = []
    for _ in range(1000):
        s = []
        for t, ks in byt.items():
            s += [ks[i] for i in rng.integers(len(ks), size=len(ks))]
        v.append(f(s))
    return np.percentile(np.array(v), [2.5, 97.5], axis=0)
others = lambda k: [fail(c2[(k[0], k[1], s)]) for s in (2, 3, 4, 5) if (k[0], k[1], s) in c2]
def de(scenes):
    d = n = 0
    for k in scenes:
        o = others(k)
        for a, b in itertools.combinations(o, 2): d += a != b; n += 1
    return 100 * d / max(n, 1)
for u in levels:
    sc = [k for k in c4[u] if len(others(k)) >= 2]
    if len(sc) < 50: continue
    def D(s): 
        d = n = 0
        for k in s:
            y = fail(c4[u][k])
            for o in others(k): d += y != o; n += 1
        return 100 * d / n
    lo, hi = boot(sc, lambda s: D(s) - de(s))
    line = f"{u/1000:5.1f} mm, {len(sc)} scenes: fail {100*np.mean([fail(c4[u][k]) for k in sc]):.1f} % | other noise D {D(sc):.1f} vs DE {de(sc):.1f}: {D(sc)-de(sc):+.1f} [{lo:+.1f}, {hi:+.1f}]"
    if u != 0 and 0 in c4:
        s0 = [k for k in sc if k in c4[0]]
        if len(s0) >= 50:
            same = lambda s: 100 * np.mean([fail(c4[u][k]) != fail(c4[0][k]) for k in s])
            fresh = lambda s: 100 * np.mean([np.mean([fail(c4[0][k]) != o for o in others(k)]) for k in s])
            l1, h1 = boot(s0, same); l2, h2 = boot(s0, lambda s: same(s) - fresh(s))
            line += f" | same noise vs level-0 re-run ({len(s0)} scenes): {same(s0):.1f} [{l1:.1f}, {h1:.1f}] ; fresh noise {fresh(s0):.1f} ; diff {same(s0)-fresh(s0):+.1f} [{l2:+.1f}, {h2:+.1f}]"
    print(line)
