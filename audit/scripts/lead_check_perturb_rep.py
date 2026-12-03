"""Lead's own check of the displaced-scene replicates (round 6, item U); read-only, prints only.
Uses episodes.jsonl files only; written independently of scripts/perturb_rep_pipeline.sh.

  displaced scene = the 3 mm level of campaign 4 (noise seed 0) + campaign 8 (noise seeds 2, 3, same displacement)
  original scene  = exact replicates of campaigns 1 + 2 (noise seeds 0, 2-5)

Printed (on the scenes finished so far):
  1 failure rate of the displaced-scene rollouts and of the original-scene rollouts with the same seeds
  2 within-task correlation of outcomes among the rollouts of a displaced scene; the same for the original scenes
    on the same seeds (0, 2, 3) and on all exact replicates
  3 correlation between a displaced-scene rollout and an original-scene rollout: different noise seed / same seed
  4 latent correlation of the two scene failure probabilities: (3, different seed) / sqrt(within displaced x within
    original); bootstrap of the whole chain
Pairwise correlation: sum over pairs of (y_a - p)(y_b - p) / sum over pairs of p(1 - p), p = the task's failure
rate in the set the rollout belongs to. Bootstrap: scenes resampled within task, 2000 draws.
"""
import collections
import itertools
import json
import os

import numpy as np

rng = np.random.default_rng(0)
short = lambda t: t.split("/")[-1]
disp = collections.defaultdict(dict)
for line in open("data/smolvla_nominal/campaign4/episodes.jsonl"):
    r = json.loads(line)
    if not r.get("error") and int(r.get("perturb_um", -1)) == 3000:
        disp[(short(r["task"]), int(r["init"]))][int(r["seed"])] = int(not r["success"])
p8 = "data/smolvla_nominal/campaign8/episodes.jsonl"
if os.path.exists(p8):
    for line in open(p8):
        r = json.loads(line)
        if not r.get("error"):
            disp[(short(r["task"]), int(r["init"]))][int(r["seed"])] = int(not r["success"])
orig = collections.defaultdict(dict)
for camp in ("campaign1", "campaign2"):
    for line in open(f"data/smolvla_nominal/{camp}/episodes.jsonl"):
        r = json.loads(line)
        if r.get("bench") == "libero_10" and int(r["seed"]) != 1 and not r.get("error"):
            orig[(short(r["task"]), int(r["init"]))][int(r["seed"])] = int(not r["success"])

print("displaced-scene rollouts per seed:", dict(sorted(collections.Counter(s for v in disp.values() for s in v).items())),
      "| scenes with 3 rollouts:", sum(1 for v in disp.values() if len(v) >= 3))
scenes = [k for k in disp if len(disp[k]) >= 2 and k in orig]


def by_task(sc):
    g = collections.defaultdict(list)
    for k in sc:
        g[k[0]].append(k)
    return g


def stats(sc):
    g = by_task(sc)
    nd = dd = no3 = do3 = noa = doa = nx = dx = ns = ds = 0.0
    fd = []; fo = []
    for t, ks in g.items():
        pd_ = np.mean([y for k in ks for y in disp[k].values()])
        seeds = sorted({s for k in ks for s in disp[k]})
        po3 = np.mean([orig[k][s] for k in ks for s in seeds if s in orig[k]])
        poa = np.mean([y for k in ks for y in orig[k].values()])
        fd += [y for k in ks for y in disp[k].values()]
        fo += [orig[k][s] for k in ks for s in disp[k] if s in orig[k]]
        sd = np.sqrt(pd_ * (1 - pd_) * poa * (1 - poa))
        for k in ks:
            for a, b in itertools.combinations(sorted(disp[k]), 2):
                nd += (disp[k][a] - pd_) * (disp[k][b] - pd_); dd += pd_ * (1 - pd_)
            o3 = [s for s in sorted(orig[k]) if s in seeds]
            for a, b in itertools.combinations(o3, 2):
                no3 += (orig[k][a] - po3) * (orig[k][b] - po3); do3 += po3 * (1 - po3)
            for a, b in itertools.combinations(sorted(orig[k]), 2):
                noa += (orig[k][a] - poa) * (orig[k][b] - poa); doa += poa * (1 - poa)
            for s, y in disp[k].items():
                for s2, y2 in orig[k].items():
                    c = (y - pd_) * (y2 - poa)
                    if s2 == s:
                        ns += c; ds += sd
                    else:
                        nx += c; dx += sd
    wd = nd / dd if dd > 0 else np.nan
    wo3 = no3 / do3 if do3 > 0 else np.nan
    woa = noa / doa if doa > 0 else np.nan
    cx = nx / dx if dx > 0 else np.nan
    cs = ns / ds if ds > 0 else np.nan
    lat = cx / np.sqrt(wd * woa) if wd > 0 and woa > 0 else np.nan
    return np.array([100 * np.mean(fd), 100 * np.mean(fo), wd, wo3, woa, wd - woa, cx, cs, lat])


if len(scenes) < 30:
    print(f"only {len(scenes)} displaced scenes with two or more rollouts: nothing to compute yet")
    raise SystemExit(0)
v = stats(scenes)
g = by_task(scenes)
bs = []
for _ in range(2000):
    s = []
    for t, ks in g.items():
        s += [ks[i] for i in rng.integers(len(ks), size=len(ks))]
    bs.append(stats(s))
lo, hi = np.nanpercentile(np.array(bs), [2.5, 97.5], axis=0)
names = ["failure rate displaced %", "failure rate original, same seeds %", "within displaced scene",
         "within original scene, same seeds", "within original scene, all replicates", "within displaced - within original (all)",
         "displaced x original, different noise seed", "displaced x original, same noise seed",
         "latent correlation of the two failure probabilities"]
print(f"{len(scenes)} displaced scenes with >= 2 rollouts")
for i, n in enumerate(names):
    f = "{:.1f}" if i < 2 else "{:.3f}"
    print(f"  {n}: " + f.format(v[i]) + " [" + f.format(lo[i]) + ", " + f.format(hi[i]) + "]")
