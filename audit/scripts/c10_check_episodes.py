"""[exp-C10P] Checks of campaign-10 episodes against their base records (smoke test; also usable on the campaign).

  source env_rollout.sh; CUDA_VISIBLE_DEVICES="" python -B scripts/c10_check_episodes.py data/smolvla_nominal/_smoke_c10

Per planned episode with a record (last record of the key):
  * finished without error; npz present; meta_json key == plan key; c10 fields present; schema = base record's
    arrays (same names and dtypes) + c10_gen_state_md5 / c10_gen_swapped;
  * the comparisons stored by the worker are recomputed from the two npz files (aprollout.c10_branch.compare_*) and
    must agree with the record;
  * scene identical to the base (state after reset / init / settle, fixture and body poses);
  * replayed prefix identical to the base record (chunks, env-space chunks, executed actions, proprio state at every
    call up to and including the branch call, sim state);
  * control: the whole episode equals the base record (length, every chunk, action, sim state) and the outcome
    equals the base outcome; no generator swap;
  * continuation: generator swapped exactly from the branch call on; its row-0 chunk at the branch call differs from
    the base's; any two continuations of the same base and branch time differ from each other at the branch call
    (chunks) and in the executed actions after the branch step;
  * noise streams: per-call generator state md5 == the base stream torch.Generator().manual_seed(base noise seed)
    advanced k draws of randn(5, 50, 32) for calls before the branch (all calls for a control), == the branch
    stream manual_seed(branch_seed) advanced (k - branch_call) draws from the branch call on (needs torch);
  * run-time RNG audit: torch CPU / CUDA global RNG and np.random unchanged by every policy call and between calls.
Prints PASS / FAIL per check, writes <campaign>/c10_check.json; exit 0 iff every check passed.
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import hashlib
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
import numpy as np  # noqa: E402

RUN = Path(_AUDIT_ROOT)
sys.path.insert(0, str(RUN / "src"))
from aprollout import c10_branch as CB  # noqa: E402

RES = []


def check(name, ok, **kw):
    RES.append(dict(check=name, ok=bool(ok), **kw))
    print(("PASS " if ok else "FAIL ") + name + (" " + json.dumps(kw, default=str)[:400] if kw else ""), flush=True)


def streams(seed, n):
    try:
        import torch
    except Exception:
        return None
    g = torch.Generator().manual_seed(int(seed))
    out = []
    for _ in range(n):
        out.append(hashlib.md5(g.get_state().numpy().tobytes()).hexdigest())
        torch.randn(5, 50, 32, generator=g)
    return out


def main(camp: Path, base_root: Path = RUN):
    plan = {x["key"]: x for x in CB.read_jsonl(camp / "plan.jsonl")}
    last = {}
    for r in CB.read_jsonl(camp / "episodes.jsonl"):
        last[r["key"]] = r
    check("records present for every planned episode", set(last) >= set(plan),
          n_plan=len(plan), n_rec=len(set(last) & set(plan)), missing=sorted(set(plan) - set(last))[:5])
    base_cache = {}
    rep_by_group = defaultdict(list)
    sizes, walls = [], []
    for key, it in plan.items():
        r = last.get(key)
        if r is None:
            continue
        tag = key.split("/", 1)[1][-60:]
        if r.get("error"):
            check(f"{tag}: finished without error", False, err=str(r["error"])[-300:])
            continue
        f = camp / r["file"]
        if not f.exists():
            check(f"{tag}: npz present", False, file=str(f))
            continue
        rep = CB.load_arrays(f)
        if it["base_file"] not in base_cache:
            base_cache[it["base_file"]] = CB.load_arrays(base_root / it["base_file"])
        base = base_cache[it["base_file"]]
        m = json.loads(str(rep["meta_json"]))
        sizes.append(f.stat().st_size)
        walls.append(r.get("wall_s"))
        check(f"{tag}: meta key == plan key, c10 block present", m["key"] == key and "c10" in m and
              m["c10"]["base_key"] == it["base_key"])
        miss = [k for k in base if k not in rep]
        dt = [k for k in base if k in rep and rep[k].dtype != base[k].dtype and k != "meta_json"]
        check(f"{tag}: schema = base arrays (+ c10 arrays)", not miss and not dt and
              "c10_gen_state_md5" in rep and "c10_gen_swapped" in rep, missing=miss, dtype_diff=dt)
        pre = CB.compare_prefix(base, rep, it["branch_call"], it["branch_step"])
        full = CB.compare_full(base, rep)
        scn = CB.compare_scene(base, rep)
        stored = {k: r.get(k) for k in list(pre) + list(full) + list(scn)}
        recomputed = dict(pre, **full, **scn)
        agree = all((stored[k] == v) or (isinstance(v, float) and isinstance(stored[k], float) and
                                          abs(stored[k] - v) < 1e-12) for k, v in recomputed.items())
        check(f"{tag}: stored comparisons == recomputed", agree,
              diff={k: (stored[k], v) for k, v in recomputed.items() if stored[k] != v})
        check(f"{tag}: scene identical to base", scn["c10_scene_identical"],
              **{k: v for k, v in scn.items() if k.endswith("maxabs") and v})
        check(f"{tag}: prefix identical to base (calls < {it['branch_call']}, steps < {it['branch_step']})",
              pre["c10_prefix_identical"], first_diff_call=pre["c10_prefix_first_diff_call"],
              chunk_maxabs=pre["c10_prefix_chunks_maxabs"], action_maxabs=pre["c10_prefix_action_maxabs"])
        sw = np.asarray(rep["c10_gen_swapped"], bool)
        c = it["branch_call"]
        if it["control"]:
            check(f"{tag}: control == base record (whole episode)", full["c10_full_identical"],
                  first_diff_call=full["c10_full_first_diff_call"], T=len(rep["action"]), base_T=len(base["action"]))
            check(f"{tag}: control outcome == base outcome", bool(r.get("success")) == bool(it["base_success"]),
                  success=r.get("success"), base_success=it["base_success"])
            check(f"{tag}: control: generator never swapped", not sw.any())
        else:
            check(f"{tag}: generator swapped exactly from call {c}", (not sw[:c].any()) and sw[c:].all())
            if len(rep["call_t"]) > c:
                check(f"{tag}: chunk at the branch call differs from the base's",
                      not np.array_equal(rep["chunks"][c], base["chunks"][c]))
            rep_by_group[(it["base_key"], it["branch_q"])].append((it["cont_index"], rep))
        gm = [str(x) for x in rep["c10_gen_state_md5"]]
        bs = streams(it["base_noise_seed"], len(gm))
        if bs is not None:
            if it["control"]:
                exp = bs
            else:
                br = streams(it["branch_seed"], max(0, len(gm) - c))
                exp = bs[:c] + br
            check(f"{tag}: per-call generator states == planned streams", gm == exp[:len(gm)],
                  first_mismatch=next((k for k, (a, b) in enumerate(zip(gm, exp)) if a != b), None))
        aud = {k: r.get(k) for k in r if k.startswith("c10_rng_")}
        check(f"{tag}: RNG audit (no other RNG consumed)", aud and all(v == 0 for v in aud.values()), **aud)
    for (bk, q), lst in rep_by_group.items():
        lst.sort(key=lambda x: x[0])
        it0 = next(it for it in plan.values() if it["base_key"] == bk and it["branch_q"] == q)
        c, s = it0["branch_call"], it0["branch_step"]
        for i in range(len(lst)):
            for j in range(i + 1, len(lst)):
                (ci, a), (cj, b) = lst[i], lst[j]
                tag = f"{bk.split('/', 1)[1][-40:]} q{q} cont{ci} vs cont{cj}"
                same_chunk = len(a["call_t"]) > c and len(b["call_t"]) > c and np.array_equal(a["chunks"][c], b["chunks"][c])
                n = min(len(a["action"]), len(b["action"]))
                same_after = n > s and np.array_equal(a["action"][s:n], b["action"][s:n])
                check(f"{tag}: continuations differ after the branch call", (not same_chunk) and (not same_after),
                      same_chunk_at_branch=same_chunk, same_actions_after=same_after)
    n_ok = sum(x["ok"] for x in RES)
    out = dict(created=os.popen("date '+%Y-%m-%d %H:%M:%S %z'").read().strip(), campaign=str(camp), checks=RES,
               n_checks=len(RES), n_pass=n_ok, all_ok=n_ok == len(RES),
               file_mb_mean=float(np.mean(sizes) / 1e6) if sizes else None,
               wall_s=[w for w in walls if w is not None])
    json.dump(out, open(camp / "c10_check.json", "w"), indent=1, default=str)
    print(f"{n_ok}/{len(RES)} checks passed -> {camp / 'c10_check.json'}")
    print("note: a replayed prefix that differs from its base record (GPU numerical noise) is an expected, marked event "
          "in the campaign (excluded from the primary analysis); the exit code is 1 whenever any check fails, so read "
          f"the per-check counts in {camp / 'c10_check.json'} (field checks)")
    return 0 if out["all_ok"] else 1


if __name__ == "__main__":
    camp = Path(sys.argv[1])
    if not camp.is_absolute():
        camp = RUN / camp
    sys.exit(main(camp))
