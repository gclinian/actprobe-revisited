"""[exp-P2F] Feasibility counts for the second / third policy comparison (rounds/09/REPORT.md section 1g).

  source env.sh; CUDA_VISIBLE_DEVICES="" nice -n 15 python -B scripts/p2_counts.py

Reads ONLY episode records (episodes.jsonl: key, task, seed, init, gpu, success, T, n_calls, end_reason) of the valid
inputs, never an episode file, never a detector score:
  pi05  : data/pi05_nominal/campaign6_valid (complete valid set)
  pi0   : data/pi0_nominal/campaign3b GPU-1 originals + data/pi0_nominal/campaign3b_gpu1 (GPU-1 re-runs of the GPU-0
          keys); campaign3b_valid is NOT built here (another agent builds it); every counted record has gpu == '1'
          (asserted), a GPU-0 record is skipped and never counted
  smolvla: data/smolvla_nominal/campaign1_valid, LIBERO-10 only (reference)
Folds: src/method_own/folds.suite_folds (the own-audit fold logic, unchanged) applied to each policy's LIBERO-10
episodes; units = scenes (task, init) with all noise seeds of a scene together; the unseen task groups come from the
policy's own plan (same 10 tasks -> same groups as results/own/audit/folds/libero_10, checked).
Output: scratch/p2/p2_counts.json (+ printed tables).
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
from method_own import folds as FO  # noqa: E402

OUT = RUN / "scratch/p2/p2_counts.json"


def jl(p):
    return [json.loads(l) for l in open(p) if l.strip()]


def load(policy):
    """Finished GPU-1 records of one policy (LIBERO-10), plan keys, plan tasks."""
    if policy == "pi05":
        d = RUN / "data/pi05_nominal/campaign6_valid"
        recs = jl(d / "episodes.jsonl")
        plan = jl(d / "plan.jsonl")
        src = {"campaign6_valid": len(recs)}
    elif policy == "pi0":
        a = jl(RUN / "data/pi0_nominal/campaign3b/episodes.jsonl")
        b = jl(RUN / "data/pi0_nominal/campaign3b_gpu1/episodes.jsonl")
        plan = jl(RUN / "data/pi0_nominal/campaign3b/plan.jsonl")
        orig1 = [r for r in a if str(r.get("gpu")) == "1" and not r.get("error") and r.get("success") is not None]
        skipped = Counter(str(r.get("gpu")) for r in a if r not in orig1)
        recs = orig1 + [r for r in b if not r.get("error") and r.get("success") is not None]
        src = {"campaign3b_gpu1_originals": len(orig1), "campaign3b_gpu1_reruns": len(recs) - len(orig1),
               "campaign3b_skipped_records_by_gpu": dict(skipped)}
    else:
        d = RUN / "data/smolvla_nominal/campaign1_valid"
        recs = [r for r in jl(d / "episodes.jsonl") if r["bench"] == "libero_10"]
        plan = [p for p in jl(d / "plan.jsonl") if p["bench"] == "libero_10"]
        src = {"campaign1_valid_libero_10": len(recs)}
    for r in recs:
        assert str(r.get("gpu")) == "1", (policy, r["key"], r.get("gpu"))
        assert r["bench"] == "libero_10"
    keys = [r["key"] for r in recs]
    assert len(keys) == len(set(keys)), policy
    pk = {p["key"] for p in plan}
    missing = sorted(pk - set(keys))
    assert not (set(keys) - pk)
    return recs, plan, missing, src


def q(x):
    x = np.asarray(x, float)
    return [float(v) for v in np.percentile(x, [0, 25, 50, 75, 100])] if len(x) else []


def describe(recs):
    by_t = defaultdict(lambda: Counter())
    endr = Counter()
    Ts, Tf, Ks, Kf = [], [], [], []
    for r in recs:
        f = not r["success"]
        by_t[r["task"]]["n"] += 1
        by_t[r["task"]]["f"] += f
        endr[(("F" if f else "S"), r["end_reason"], int(r["T"]) == 500)] += 1
        (Tf if f else Ts).append(int(r["T"]))
        (Kf if f else Ks).append(int(r["n_calls"]))
    # scene outcome patterns (seeds of one scene)
    sc = defaultdict(list)
    for r in recs:
        sc[(r["task"], r["init"])].append(int(not r["success"]))
    pat = Counter("".join(sorted("F" if v else "S" for v in vs)) for vs in sc.values())
    return dict(n=len(recs), failures=sum(not r["success"] for r in recs),
                per_task={t.split("/", 1)[1]: dict(n=c["n"], f=c["f"]) for t, c in sorted(by_t.items())},
                end_reasons={f"{a}|{b}|T==500:{c}": v for (a, b, c), v in sorted(endr.items())},
                T_success_q=q(Ts), T_failure_q=q(Tf), calls_success_q=q(Ks), calls_failure_q=q(Kf),
                failures_at_step_limit=sum(1 for t in Tf if t == 500), failures_before_limit=sum(1 for t in Tf if t < 500),
                scenes=len(sc), seeds_per_scene=dict(Counter(len(v) for v in sc.values())), scene_patterns=dict(pat))


def part_stats(ids, R):
    rs = [R[i] for i in ids]
    by_t = defaultdict(lambda: [0, 0])
    for r in rs:
        by_t[r["task"]][0 if r["label"] else 1] += 1
    return dict(n=len(rs), f=sum(r["label"] for r in rs), tasks=len(by_t),
                tasks_ge5f_ge5s=sum(1 for f, s in by_t.values() if f >= 5 and s >= 5),
                tasks_ge1f_ge1s=sum(1 for f, s in by_t.values() if f >= 1 and s >= 1),
                same_task_fs_pairs=int(sum(f * s for f, s in by_t.values())),
                per_task_f_s={t.split("/", 1)[1][:40]: (f, s) for t, (f, s) in sorted(by_t.items())})


def folds_for(recs, plan):
    E = {r["key"]: dict(suite="libero_10", task=r["task"], init=int(r["init"]), label=int(not r["success"]),
                        group=f"{r['task']}|init{int(r['init'])}") for r in recs}
    pt = defaultdict(set)
    for p in plan:
        pt[p["bench"]].add(p["task"])
    fx, groups = FO.suite_folds(E, "libero_10", pt)
    out = {}
    for f, parts in fx.items():
        out[f] = {p: part_stats(parts[p], E) for p in ("train", "val", "test")}
        # scene integrity: no scene on two sides
        sides = defaultdict(set)
        for p in ("train", "val", "test"):
            for i in parts[p]:
                sides[E[i]["group"]].add(p)
        out[f]["scenes_split_across_parts"] = sum(len(v) > 1 for v in sides.values())
        out[f]["train_tasks"] = len({E[i]["task"] for i in parts["train"]})
        out[f]["val_tasks"] = len({E[i]["task"] for i in parts["val"]})
    return out, groups


def main():
    ref = json.loads((RUN / "results/own/audit/folds/libero_10/folds_meta.json").read_text())["unseen_groups"]
    res = {}
    for pol in ("pi05", "pi0", "smolvla"):
        recs, plan, missing, src = load(pol)
        d = describe(recs)
        fo, groups = folds_for(recs, plan)
        geq = all(set(groups[k]) == set(ref[k]) for k in ref) and set(groups) == set(ref)
        res[pol] = dict(sources=src, planned=len({p["key"] for p in plan}), present=len(recs), missing=len(missing),
                        missing_keys=missing[:20], describe=d, folds=fo,
                        unseen_groups_equal_smolvla_libero_10=geq, unseen_groups=groups)
        if pol == "smolvla":   # sanity: suite_folds on the valid L10 records reproduces the audit's fold files
            E = {r["key"]: dict(suite="libero_10", task=r["task"], init=int(r["init"]), label=int(not r["success"]),
                                group=f"{r['task']}|init{int(r['init'])}") for r in recs}
            pt = {"libero_10": {p["task"] for p in plan}}
            fx, _ = FO.suite_folds(E, "libero_10", pt)
            res[pol]["folds_equal_results_own_audit_folds_libero_10"] = FO.check_against_audit(
                {"libero_10": fx}, RUN / "results/own/audit/folds")["libero_10"]
            print("   SmolVLA folds vs results/own/audit/folds/libero_10:", res[pol]["folds_equal_results_own_audit_folds_libero_10"])
        groups = geq
        print(f"== {pol}: {len(recs)} of {res[pol]['planned']} present, missing {len(missing)}; failures {d['failures']}; "
              f"unseen task groups == SmolVLA L10 folds (as sets): {geq}")
        print("   end reasons:", d["end_reasons"])
        print("   T success q0/25/50/75/100:", d["T_success_q"], " calls:", d["calls_success_q"])
        print("   failures at step limit:", d["failures_at_step_limit"], "before:", d["failures_before_limit"])
        print("   scene patterns:", d["scene_patterns"], "seeds/scene:", d["seeds_per_scene"])
        for t, c in d["per_task"].items():
            print(f"     {t[:70]:70s} {c['f']:4d}/{c['n']}")
        for f, v in fo.items():
            print(f"   {f}: " + " | ".join(f"{p} n={v[p]['n']} f={v[p]['f']} tasks={v[p]['tasks']} "
                                          f"t5x5={v[p]['tasks_ge5f_ge5s']} pairs={v[p]['same_task_fs_pairs']}"
                                          for p in ("train", "val", "test"))
                  + f" | split scenes {v['scenes_split_across_parts']}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1) + "\n")
    print("written", OUT)


if __name__ == "__main__":
    main()
