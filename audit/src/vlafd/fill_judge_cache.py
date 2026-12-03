"""Fill the LLM-judge caches for every pair a cache-only analysis of one policy's episodes will query (round 3).

Pairs per episode (request = candidates[0] instruction):
  7B   (results/semantic_gate_cache_7b.json): (request, l) for l in S(scene) (vlafd.consistency.scene_instruction_sets),
       the pixel-retrieved set R (round2.prepare retrieval) and train_instr; with --sym also p_same_sym(request, l) for
       l in S(scene) and R (both one-order values + the symmetric key SemanticGate.sym_key).
  1.5B (results/semantic_gate_cache.json, needed by round2.prepare -> analyze.add_semantic_gate): (request, l) for l in
       R and train_instr.
Covers every kind present in the data directory, including future kind=="para2" episodes. Episodes without a
first-frame thumbnail are dropped by the retrieval step (as in round2.prepare) and are reported.
Identical strings are never sent to the model (p = 1). Saves merge with the cache on disk (SemanticGate.save).

GPU run:  python -m vlafd.fill_judge_cache --tag pi05 --sym
Count only (CPU, no model):  python -m vlafd.fill_judge_cache --tag pi05 --sym --dry_run
"""
from __future__ import annotations

import argparse
import time
from collections import Counter
from pathlib import Path

from vlafd import round2 as R2
from vlafd.consistency import POLICIES, scene_instruction_sets, scene_label
from vlafd.features import load_episodes
from vlafd.semantic_gate import SemanticGate

CACHE15 = "results/semantic_gate_cache.json"
LLM15 = "Qwen/Qwen2.5-1.5B-Instruct"


def collect_pairs(df, series, Sets):
    """Returns {model: {(a, b, sym): Counter(kind/scene)}} with the needed pairs."""
    need = {"7b": {}, "1.5b": {}}
    for r in df.itertuples():
        req = r.req_instr
        R = list(series[r.key].get("retrieved_set", []))
        Sset = Sets[r.scene]
        tag = f"{r.kind}|{scene_label(r.scene)}"
        tr = [r.train_instr] if isinstance(r.train_instr, str) else []
        for l in set(Sset) | set(R) | set(tr):
            need["7b"].setdefault((req, l, False), Counter())[tag] += 1
        for l in set(Sset) | set(R):
            need["7b"].setdefault((req, l, True), Counter())[tag] += 1
        for l in set(R) | set(tr):
            need["1.5b"].setdefault((req, l, False), Counter())[tag] += 1
    return need


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True, choices=list(POLICIES))
    ap.add_argument("--thumbs", default="data/first_frames.npz")
    ap.add_argument("--sym", action="store_true", help="also fill the symmetric 7B judge for S(scene) and R pairs")
    ap.add_argument("--models", default="7b,1.5b")
    ap.add_argument("--dry_run", action="store_true", help="only count missing pairs (no model is loaded)")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--save_every", type=int, default=200)
    args = ap.parse_args()
    data = POLICIES[args.tag]
    df, series, _ = R2.prepare(data, args.thumbs, tau7=None, gates=False)
    dirs = sorted(str(p) for p in Path(data).iterdir() if p.is_dir())
    all_keys = {r["key"]: r["kind"] for r in load_episodes(dirs)}
    dropped = Counter(all_keys[k] for k in set(all_keys) - set(df.key))
    print(f"episodes: {len(all_keys)} logged, {len(df)} with retrieval; dropped (no thumbnail / unreadable) by kind:",
          dict(dropped))
    Sets = scene_instruction_sets(df)
    need = collect_pairs(df, series, Sets)
    models = {"7b": (R2.CACHE7, R2.LLM7), "1.5b": (CACHE15, LLM15)}
    for m in args.models.split(","):
        cache, name = models[m]
        g = SemanticGate(cache, device=args.device, model=name)
        pairs = [p for p in need[m] if args.sym or not p[2]]
        miss = [p for p in pairs if g.cached(p[0], p[1], sym=p[2]) is None]
        by = Counter()
        for p in miss:
            for t, n in need[m][p].items():
                by[(("sym" if p[2] else "p"),) + tuple(t.split("|"))] += 1
        print(f"\n[{m}] {name}: needed pairs {len(pairs)} (one-order {sum(not p[2] for p in pairs)}, "
              f"sym {sum(p[2] for p in pairs)}), missing {len(miss)} (one-order {sum(not p[2] for p in miss)}, "
              f"sym {sum(p[2] for p in miss)})")
        for (typ, kd, sl), n in sorted(by.items()):
            print(f"    missing {typ:3s} {kd:8s} {sl}: {n} (pair x kind/scene)")
        if args.dry_run or not miss:
            continue
        t0, n = time.time(), 0
        for a, b, sym in miss:
            (g.p_same_sym if sym else g.p_same)(a, b)
            n += 1
            if n % args.save_every == 0:
                g.save()
                print(f"  [{m}] {n}/{len(miss)} ({(time.time() - t0) / n:.3f} s/pair)", flush=True)
        g.save()
        left = [p for p in pairs if g.cached(p[0], p[1], sym=p[2]) is None]
        print(f"  [{m}] filled {n} pairs in {time.time() - t0:.0f} s; still missing: {len(left)}")
        R2.release_gpu(g)
    print("FILL_DONE" if not args.dry_run else "DRY_RUN_DONE")


if __name__ == "__main__":
    main()
