"""Lead's own check of the re-planning-interval experiment (round 5, item C); read-only, prints only.
Uses episodes.jsonl files only; written independently of scripts/replan_pipeline.sh.

  r5  = SmolVLA, LIBERO-10, re-planning every 5 steps: data/smolvla_nominal/campaign5 (noise seeds 0, 2, 3)
  r10 = SmolVLA, LIBERO-10, re-planning every 10 steps: campaigns 1 + 2, exact replicates (noise seeds 0, 2-5)

Printed (all on the cells finished so far; the counts are printed):
  1 failure rate r5 against r10 on the same cells and noise seeds; paired difference
  2 within-task correlation of outcomes among the r5 rollouts of a scene; the same for r10 on the same seeds and on
    all five exact replicates; difference r5 - r10 (same seeds)
  3 r5 outcome against r10 outcome of the same scene: same noise seed / different noise seed (within-task
    correlation), share of same-noise pairs with different outcome
  4 same-task AUROC of an r5 episode scored by the failure fraction of the r10 rollouts with other noise seeds, and
    by the other r5 rollouts of its scene
Bootstrap: scenes resampled with replacement inside each task, 2000 draws, percentile interval.
"""
import collections
import itertools
import json
import os
import sys

import numpy as np

rng = np.random.default_rng(0)
short = lambda t: t.split("/")[-1]


def load(path, cond=lambda r: True):
    d = collections.defaultdict(dict)
    if not os.path.exists(path):
        return d
    for line in open(path):
        r = json.loads(line)
        if r.get("error") or not cond(r):
            continue
        d[(short(r["task"]), int(r["init"]))][int(r["seed"])] = int(not r["success"])
    return d


camp5 = sys.argv[1] if len(sys.argv) > 1 else "data/smolvla_nominal/campaign5/episodes.jsonl"
r5 = load(camp5)
r10 = collections.defaultdict(dict)
for camp in ("campaign1", "campaign2"):
    for k, v in load(f"data/smolvla_nominal/{camp}/episodes.jsonl",
                     lambda r: r.get("bench") == "libero_10" and int(r["seed"]) != 1).items():
        r10[k].update(v)

n5 = sum(len(v) for v in r5.values())
print(f"r5: {n5} episodes in {len(r5)} cells; per seed "
      f"{dict(sorted(collections.Counter(s for v in r5.values() for s in v).items()))}; "
      f"failure rate {100 * np.mean([y for v in r5.values() for y in v.values()]) if n5 else float('nan'):.1f} %")
print(f"r10: {sum(len(v) for v in r10.values())} episodes in {len(r10)} cells")
if n5 == 0:
    sys.exit(0)


def by_task(scenes):
    g = collections.defaultdict(list)
    for k in scenes:
        g[k[0]].append(k)
    return g


def boot(fn, scenes, B=2000):
    g = by_task(scenes)
    out = []
    for _ in range(B):
        s = []
        for t, ks in g.items():
            s += [ks[i] for i in rng.integers(len(ks), size=len(ks))]
        out.append(fn(s))
    return np.nanpercentile(np.array(out, dtype=float), [2.5, 97.5], axis=0)


def icc(d, scenes, seeds=None):
    """Pairwise within-task outcome correlation among the rollouts of a scene (centred by the task failure rate)."""
    num = den = 0.0
    for t, ks in by_task(scenes).items():
        vals = [y for k in ks for s, y in d[k].items() if seeds is None or s in seeds]
        if not vals:
            continue
        p = np.mean(vals)
        for k in ks:
            ss = [s for s in sorted(d[k]) if seeds is None or s in seeds]
            for a, b in itertools.combinations(ss, 2):
                num += (d[k][a] - p) * (d[k][b] - p)
                den += p * (1 - p)
    return num / den if den > 0 else np.nan


# 1 failure rates, paired on (cell, seed)
pairs = [(k, s) for k in r5 for s in r5[k] if s in r10.get(k, {})]
cells = sorted({k for k, s in pairs})


def rates(scenes):
    a = [r5[k][s] for k in scenes for s in r5[k] if s in r10.get(k, {})]
    b = [r10[k][s] for k in scenes for s in r5[k] if s in r10.get(k, {})]
    return np.array([100 * np.mean(a), 100 * np.mean(b), 100 * (np.mean(a) - np.mean(b))])


v = rates(cells)
lo, hi = boot(rates, cells)
print(f"1 failure rate on {len(pairs)} (cell, seed) pairs in {len(cells)} cells: r5 {v[0]:.1f} % [{lo[0]:.1f}, {hi[0]:.1f}], "
      f"r10 {v[1]:.1f} % [{lo[1]:.1f}, {hi[1]:.1f}], difference {v[2]:+.1f} [{lo[2]:+.1f}, {hi[2]:+.1f}] points")
for t, ks in sorted(by_task(cells).items()):
    w = rates(ks)
    print(f"    {t[:58]:58s} r5 {w[0]:5.1f}  r10 {w[1]:5.1f}  ({sum(1 for k in ks for s in r5[k] if s in r10.get(k, {}))} pairs)")

# 2 within-scene correlation
multi = [k for k in r5 if len(r5[k]) >= 2 and k in r10]
if len(multi) >= 30:
    seeds5 = sorted({s for k in multi for s in r5[k]})

    def f(scenes):
        a = icc(r5, scenes)
        b = icc(r10, scenes, seeds=set(seeds5))
        c = icc(r10, scenes)
        return np.array([a, b, c, a - b, a - c])

    v = f(multi)
    lo, hi = boot(f, multi)
    print(f"2 within-task correlation of outcomes from one scene ({len(multi)} scenes with >= 2 r5 rollouts, seeds {seeds5}): "
          f"r5 {v[0]:.3f} [{lo[0]:.3f}, {hi[0]:.3f}]; r10 same seeds {v[1]:.3f} [{lo[1]:.3f}, {hi[1]:.3f}]; "
          f"r10 all exact replicates {v[2]:.3f} [{lo[2]:.3f}, {hi[2]:.3f}]; r5 - r10 (same seeds) {v[3]:+.3f} "
          f"[{lo[3]:+.3f}, {hi[3]:+.3f}]; r5 - r10 (all) {v[4]:+.3f} [{lo[4]:+.3f}, {hi[4]:+.3f}]")
else:
    print(f"2 skipped: only {len(multi)} scenes with two or more r5 rollouts")


# 3 cross-setting correlation
def cross(scenes):
    num_s = den_s = num_d = den_d = 0.0
    diff = tot = 0
    for t, ks in by_task(scenes).items():
        a = [y for k in ks for y in r5[k].values()]
        b = [y for k in ks for y in r10[k].values()]
        if not a or not b:
            continue
        p5, p10 = np.mean(a), np.mean(b)
        sd = np.sqrt(p5 * (1 - p5) * p10 * (1 - p10))
        for k in ks:
            for s, y in r5[k].items():
                for s2, y2 in r10[k].items():
                    c = (y - p5) * (y2 - p10)
                    if s2 == s:
                        num_s += c; den_s += sd; tot += 1; diff += int(y != y2)
                    else:
                        num_d += c; den_d += sd
    return np.array([num_s / den_s if den_s > 0 else np.nan, num_d / den_d if den_d > 0 else np.nan,
                     100 * diff / tot if tot else np.nan])


v = cross(cells)
lo, hi = boot(cross, cells)
print(f"3 r5 outcome against r10 outcome of the same scene: same noise seed {v[0]:.3f} [{lo[0]:.3f}, {hi[0]:.3f}]; "
      f"different noise seed {v[1]:.3f} [{lo[1]:.3f}, {hi[1]:.3f}]; same-noise outcomes differ in {v[2]:.1f} % "
      f"[{lo[2]:.1f}, {hi[2]:.1f}] of the pairs")


# 4 replicate reference
def auc(sc_by_task):
    num = den = 0.0
    for sc in sc_by_task.values():
        fs = np.array([s for s, y in sc if y == 1])
        ss = np.array([s for s, y in sc if y == 0])
        if len(fs) and len(ss):
            d = fs[:, None] - ss[None, :]
            num += (d > 0).sum() + 0.5 * (d == 0).sum()
            den += d.size
    return 100 * num / den if den else np.nan


def ref(scenes):
    a = collections.defaultdict(list)
    b = collections.defaultdict(list)
    for k in scenes:
        for s, y in r5[k].items():
            oth10 = [y2 for s2, y2 in r10[k].items() if s2 != s]
            if oth10:
                a[k[0]].append((np.mean(oth10), y))
            oth5 = [y2 for s2, y2 in r5[k].items() if s2 != s]
            if oth5:
                b[k[0]].append((np.mean(oth5), y))
    return np.array([auc(a), auc(b)])


v = ref(cells)
lo, hi = boot(ref, cells, B=1000)
print(f"4 same-task AUROC of an r5 episode scored by the r10 rollouts of its scene with other noise seeds: {v[0]:.1f} "
      f"[{lo[0]:.1f}, {hi[0]:.1f}]; by the other r5 rollouts of its scene: {v[1]:.1f} [{lo[1]:.1f}, {hi[1]:.1f}]")
