"""[exp-C10P] Selection and plan of campaign 10 (direction D17, branching). Deterministic from SELECTION_SEED.

  source env_rollout.sh; export CUDA_VISIBLE_DEVICES=""
  nice -n 15 python -B scripts/c10_plan.py --campaign data/smolvla_nominal/campaign10 --preset campaign10   write (or check)
  nice -n 15 python -B scripts/c10_plan.py --campaign data/smolvla_nominal/campaign10 --preset campaign10 --check   regenerate + compare only
  nice -n 15 python -B scripts/c10_plan.py --campaign data/smolvla_nominal/_smoke_c10 --preset smoke_c10

Data: the valid GPU-1 sets only (src/method_own/valid.py: campaign1_valid + campaign2_valid; every record asserted
gpu == "1"), LIBERO-10. Exact-replicate set E = src/method_own/repset.in_E on the feature store episodes
(src/method_own/store.py; seeds 0, 2-5 + seed 1 when an exact twin of seed 0). Scene = task|init.
Selection (rounds/08/REPORT.md section 8, DR-B1):
  * mixed scenes = scenes whose E replicates include >= 1 failure and >= 1 success;
  * per branch time q in {.25, .50}: (branch_call, branch_step) = aprollout.c10_branch.branch_point(q) (first policy
    call at or after q * 500); a replicate is still running at the branch step iff T > branch_step; a scene qualifies
    at q iff it has >= 1 running failure and >= 1 running success; one failing and one succeeding running replicate
    are drawn at random; scenes without such a pair at q are dropped for that q;
  * if more than N_SCENES = 200 scenes qualify at q: 200 drawn stratified by task (quota water-filling: as equal as
    possible; tasks with fewer qualifying scenes give their remainder to the others; the remaining +1s go to tasks
    in a random task order); m = 4 continuations (cont 0-3) per base rollout and q.
  * randomisation with common random numbers across q (one rng, SELECTION_SEED): per scene one uniform priority and one
    random order of its failing and of its succeeding E replicates; at each q the draw is the first replicate in that
    order which is still running (= a uniform draw among the running ones) and the subsample is the lowest-priority
    scenes of each task (= a uniform draw of the quota). Marginally every q-specific draw is uniform; the coupling only
    maximises the overlap of the two branch times (counted in the report).
  * fidelity controls: N_CONTROL = 40 base rollouts drawn at random among the base rollouts selected at BOTH branch
    times (from all base rollouts if fewer than 40 are shared); each gets one control per branch time (no re-seed,
    plain replay): units 'control', not part of the 3,200.
Plan order: all q = .25 units, then all q = .50 units; inside q, scenes round robin over the tasks (priority order),
the failing base's unit then the succeeding base's unit; unit = one base rollout x one q: [control], cont 0..3.
Outputs: plan.jsonl, units.jsonl, meta.json, LOCK.json (sha256 of plan / units / every base record file, selection
seed, base keys), STOP (created FIRST, before any other file of the campaign), selection.json (counts).
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import argparse
import json
import math
import os
import socket
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
import numpy as np  # noqa: E402

RUN = Path(_AUDIT_ROOT)
sys.path.insert(0, str(RUN / "src"))
from aprollout import c10_branch as CB  # noqa: E402

SELECTION_SEED = 20261121
N_SCENES = 200
N_CONTROL = 40
VALID_DIRS = {1: "data/smolvla_nominal/campaign1_valid", 2: "data/smolvla_nominal/campaign2_valid"}


def date():
    return os.popen("date '+%Y-%m-%d %H:%M:%S %z'").read().strip()


def noise_seed(task, seed, init):  # = aprollout.rollout_nominal.noise_seed (checked against the base npz meta)
    import zlib
    return zlib.crc32(f"{seed}|{init}|{task}".encode()) % (2 ** 31)


def reset_seed(task, seed, init):  # = aprollout.rollout_nominal.reset_seed
    import zlib
    return zlib.crc32(f"reset|{seed}|{init}|{task}".encode()) % (2 ** 31)


# ------------------------------------------------------------------ data
def load_base_table():
    """All valid LIBERO-10 records with E membership, outcome, length, scene, reset seed / index provenance."""
    from method_own import repset as RS
    from method_own import store as ST
    from method_own import valid as V
    from aprollout.g0s_rollout_rerun import reconstruct_reset_index
    recs = {}
    for c in (1, 2):
        for r in V.records(c):
            if r["bench"] == "libero_10":
                recs[r["key"]] = r
    idx, _ = ST.index()
    eps = [ST.episode(x["uid"]) for x in idx if x["suite"] == "libero_10"]
    inE, twin = RS.in_E(eps)
    # reset index of campaign-1 originals: reconstructed from the source worker histories (g0s method)
    c1_hist = CB.read_jsonl(RUN / "data/smolvla_nominal/campaign1/episodes.jsonl")
    ri_c1 = reconstruct_reset_index(c1_hist)
    c1_plan = {x["key"]: x for x in CB.read_jsonl(RUN / VALID_DIRS[1] / "plan.jsonl")}
    c2_plan = {x["key"]: x for x in CB.read_jsonl(RUN / VALID_DIRS[2] / "plan.jsonl")}
    rows = []
    n_mismatch_ri = 0
    for e in eps:
        r = recs[e["uid"]]
        assert int(e["label"]) == int(not r["success"]), e["uid"]
        assert int(e["T"]) == int(r["T"]) and int(e["n_calls"]) == int(r["n_calls"]) == math.ceil(r["T"] / CB.REPLAN)
        camp = int(r["campaign"])
        if camp == 2:
            it = c2_plan[r["key"]]
            ri, ri_src, rfrom = int(it["reset_index"]), "plan", int(it["reset_seed_from_seed"])
        else:
            it = c1_plan[r["key"]]
            rfrom = None
            if r.get("rerun_of_gpu0"):
                ri, ri_src = int(r["rerun_extra"]["reset_index"]), "rerun_extra"
            else:
                ri, ri_src = int(ri_c1[r["key"]]), "reconstructed"
            if ri != r["init"] % 10 + 1:
                n_mismatch_ri += 1
        rows.append(dict(key=r["key"], campaign=camp, task=r["task"], task_id=int(r["task_id"]), seed=int(r["seed"]),
                         init=int(r["init"]), scene=e["scene"], inE=bool(inE[e["uid"]]), success=bool(r["success"]),
                         T=int(r["T"]), n_calls=int(r["n_calls"]), source_dir=r["source_dir"],
                         file=f"{VALID_DIRS[camp]}/{r['file']}", reset_index=ri, reset_index_source=ri_src,
                         reset_seed_from_seed=rfrom))
    rows.sort(key=lambda x: (x["task_id"], x["init"], x["seed"]))
    return rows, dict(n_records=len(recs), n_store=len(eps), n_inE=sum(r["inE"] for r in rows),
                      n_campaign1_reset_index_not_init_mod10_plus1=n_mismatch_ri,
                      n_seed1_twins=sum(1 for v in twin.values() if v))


def water_fill(avail: dict, total: int, order: list) -> dict:
    """quota per task: as equal as possible, capped by availability; remainder +1s in `order`."""
    quota = {t: 0 for t in avail}
    left = total
    active = [t for t in order if avail[t] > 0]
    while left > 0 and active:
        share = left // len(active)
        if share == 0:
            for t in active[:left]:
                quota[t] += 1
            left = 0
            break
        nxt = []
        for t in active:
            add = min(share, avail[t] - quota[t])
            quota[t] += add
            left -= add
            if quota[t] < avail[t]:
                nxt.append(t)
        active = nxt
    return quota


def select(rows):
    rng = np.random.default_rng(SELECTION_SEED)
    E = [r for r in rows if r["inE"]]
    by_scene = defaultdict(list)
    for r in E:
        by_scene[r["scene"]].append(r)
    scenes = sorted(by_scene, key=lambda g: (by_scene[g][0]["task_id"], by_scene[g][0]["init"]))
    tasks = sorted({r["task"] for r in E}, key=lambda t: [r for r in E if r["task"] == t][0]["task_id"])
    task_order = [tasks[i] for i in rng.permutation(len(tasks))]
    prio, order_f, order_s = {}, {}, {}
    for g in scenes:  # fixed draw order: scenes sorted by (task_id, init); keys sorted inside
        prio[g] = float(rng.random())
        f = sorted([r["key"] for r in by_scene[g] if not r["success"]])
        s = sorted([r["key"] for r in by_scene[g] if r["success"]])
        order_f[g] = [f[i] for i in rng.permutation(len(f))]
        order_s[g] = [s[i] for i in rng.permutation(len(s))]
    ctrl_u = rng.random(100000)  # control draw (indexed by base order below)
    rowk = {r["key"]: r for r in rows}
    mixed = [g for g in scenes if order_f[g] and order_s[g]]
    sel = {}
    stats = {}
    for q in CB.QS:
        bc, bs = CB.branch_point(q)
        qual = {}
        for g in mixed:
            f = [k for k in order_f[g] if CB.running_at(rowk[k]["T"], bs)]
            s = [k for k in order_s[g] if CB.running_at(rowk[k]["T"], bs)]
            if f and s:
                qual[g] = (f[0], s[0])
        avail = Counter(rowk[qual[g][0]]["task"] for g in qual)
        avail = {t: avail.get(t, 0) for t in tasks}
        if len(qual) > N_SCENES:
            quota = water_fill(avail, N_SCENES, task_order)
        else:
            quota = dict(avail)
        chosen = []
        for t in tasks:
            gs = sorted([g for g in qual if rowk[qual[g][0]]["task"] == t], key=lambda g: prio[g])
            chosen += gs[:quota[t]]
        sel[q] = {g: qual[g] for g in chosen}
        stats[q] = dict(branch_call=bc, branch_step=bs, mixed_scenes=len(mixed),
                        mixed_per_task={t: sum(1 for g in mixed if by_scene[g][0]["task"] == t) for t in tasks},
                        qualifying=len(qual), qualifying_per_task=avail, selected=len(chosen),
                        selected_per_task={t: quota[t] for t in tasks})
    shared = sorted(set(k for p in sel[0.25].values() for k in p) & set(k for p in sel[0.50].values() for k in p))
    allb = sorted(set(k for q in CB.QS for p in sel[q].values() for k in p))
    pool = shared if len(shared) >= N_CONTROL else allb
    u = {k: ctrl_u[i] for i, k in enumerate(pool)}
    controls = sorted(sorted(pool, key=lambda k: u[k])[:N_CONTROL])
    return sel, stats, dict(shared=shared, controls=controls, control_pool="shared" if pool is shared else "all",
                            prio=prio, tasks=tasks, task_order=task_order, rows=rowk, mixed=mixed,
                            by_scene={g: [r["key"] for r in by_scene[g]] for g in mixed})


def build_plan(rows):
    sel, stats, X = select(rows)
    rowk = X["rows"]
    ctrl = set(X["controls"])
    items, units = [], []
    for q in CB.QS:
        bc, bs = CB.branch_point(q)
        per_task = defaultdict(list)
        for g in sel[q]:
            per_task[rowk[sel[q][g][0]]["task"]].append(g)
        for t in per_task:
            per_task[t].sort(key=lambda g: X["prio"][g])
        seq = []
        k = 0
        while any(per_task.values()):
            for t in X["tasks"]:
                if k < len(per_task.get(t, [])):
                    seq.append(per_task[t][k])
            k += 1
            if k > 1000:
                break
        for g in seq:
            for role, bk in zip(("fail", "succ"), sel[q][g]):
                b = rowk[bk]
                u = dict(unit=len(units), bench=CB.BENCH, task_id=b["task_id"], task=b["task"], seed=b["seed"],
                         inits=[], keys=[], base_key=bk, branch_q=q)
                conts = (["control"] if bk in ctrl else []) + list(range(CB.M_CONT))
                for c in conts:
                    control = c == "control"
                    key = CB.c10_key(bk, q, None if control else c, control)
                    it = dict(idx=len(items), key=key, unit=u["unit"], bench=CB.BENCH, task_id=b["task_id"],
                              task=b["task"], seed=b["seed"], init=b["init"], scene=g,
                              base_key=bk, base_campaign=b["campaign"], base_file=b["file"],
                              base_source_dir=b["source_dir"], base_success=b["success"], base_T=b["T"],
                              base_n_calls=b["n_calls"], base_noise_seed=noise_seed(b["task"], b["seed"], b["init"]),
                              base_reset_seed=reset_seed(b["task"], b["seed"] if b["reset_seed_from_seed"] is None
                                                         else b["reset_seed_from_seed"], b["init"]),
                              reset_index=b["reset_index"], reset_index_source=b["reset_index_source"],
                              branch_q=q, branch_step=bs, branch_call=bc, cont_index=None if control else c,
                              control=control, branch_seed=None if control else CB.branch_seed(bk, q, c),
                              pair_role=role)
                    if b["reset_seed_from_seed"] is not None:
                        it["reset_seed_from_seed"] = b["reset_seed_from_seed"]
                    items.append(it)
                    u["inits"].append(b["init"]); u["keys"].append(key)
                units.append(u)
    return items, units, sel, stats, X


def check_base_meta(items):
    """noise / reset seed of every base record's npz meta == plan; base still running at the branch step."""
    seen = {}
    for it in items:
        if it["base_key"] in seen:
            continue
        with np.load(RUN / it["base_file"], allow_pickle=False) as z:
            m = json.loads(str(z["meta_json"]))
            n_calls = len(z["call_t"])
            T = len(z["action"])
        assert m["key"] == it["base_key"] and m["gpu"] is not None, it["base_key"]
        assert m["noise_seed"] == it["base_noise_seed"], (it["base_key"], m["noise_seed"], it["base_noise_seed"])
        assert m["reset_seed"] == it["base_reset_seed"], (it["base_key"], m["reset_seed"], it["base_reset_seed"])
        if "reset_index" in m:
            assert m["reset_index"] == it["reset_index"], it["base_key"]
        assert n_calls == it["base_n_calls"] and T == it["base_T"], it["base_key"]
        seen[it["base_key"]] = m
    return len(seen)


def summary(items, units, sel, stats, X, info):
    tasks = X["tasks"]
    tshort = {t: t.split("/", 1)[1][:40] for t in tasks}
    out = dict(info=info, selection_seed=SELECTION_SEED, n_scenes_max=N_SCENES, m=CB.M_CONT, per_q={})
    for q in CB.QS:
        its = [it for it in items if it["branch_q"] == q]
        st = stats[q]
        out["per_q"][str(q)] = dict(
            branch_call=st["branch_call"], branch_step=st["branch_step"], mixed_scenes=st["mixed_scenes"],
            qualifying_scenes=st["qualifying"], selected_scenes=st["selected"],
            base_rollouts=len({it["base_key"] for it in its}),
            episodes_continuations=sum(not it["control"] for it in its),
            episodes_controls=sum(it["control"] for it in its),
            per_task={tshort[t]: dict(mixed=st["mixed_per_task"][t], qualifying=st["qualifying_per_task"][t],
                                      selected=st["selected_per_task"][t],
                                      continuations=sum(1 for it in its if it["task"] == t and not it["control"]))
                      for t in tasks},
            base_campaigns=dict(Counter(f"c{it['base_campaign']}" for it in its if it["cont_index"] == 0)),
            base_success_T_median=float(np.median([it["base_T"] for it in its if it["cont_index"] == 0 and it["base_success"]])))
    out["shared_base_rollouts"] = len(X["shared"])
    out["shared_scenes"] = len(set(sel[0.25]) & set(sel[0.50]))
    out["shared_pairs_identical"] = sum(1 for g in set(sel[0.25]) & set(sel[0.50]) if sel[0.25][g] == sel[0.50][g])
    out["controls"] = dict(n_bases=len(X["controls"]), pool=X["control_pool"],
                           n_episodes=sum(it["control"] for it in items))
    out["n_episodes"] = len(items)
    out["n_continuations"] = sum(not it["control"] for it in items)
    out["n_units"] = len(units)
    out["reset_index_sources"] = dict(Counter(it["reset_index_source"] for it in items if it["cont_index"] == 0))
    bs = [it["branch_seed"] for it in items if not it["control"]]
    out["branch_seeds_distinct"] = len(set(bs)) == len(bs)
    out["branch_seed_collides_with_noise_seed_of_any_valid_L10_record"] = sum(
        1 for s in bs if s in {noise_seed(r["task"], r["seed"], r["init"]) for r in X["rows"].values()})
    return out


SMOKE_BASES = 2


def smoke_items(main_items):
    """2 base rollouts (the first failing and the first succeeding control base at q = .25 in plan order) x
    {control, cont 0, cont 1}; items copied from campaign 10's plan (same keys / seeds); re-indexed."""
    q25 = [it for it in main_items if it["branch_q"] == 0.25 and it["control"]]
    picks = []
    for role in ("fail", "succ"):
        for it in q25:
            if it["pair_role"] == role:
                picks.append(it["base_key"]); break
    items, units = [], []
    for bk in picks:
        sub = [it for it in main_items if it["base_key"] == bk and it["branch_q"] == 0.25 and
               (it["control"] or it["cont_index"] in (0, 1))]
        u = dict(unit=len(units), bench=CB.BENCH, task_id=sub[0]["task_id"], task=sub[0]["task"], seed=sub[0]["seed"],
                 inits=[], keys=[], base_key=bk, branch_q=0.25)
        for it in sub:
            it = dict(it, idx=len(items), unit=u["unit"])
            items.append(it); u["inits"].append(it["init"]); u["keys"].append(it["key"])
        units.append(u)
    return items, units


def write_meta(camp, preset, items, units, extra):
    from aprollout import rollout_nominal as RN
    from aprollout import nominal_specs as NS
    sw = RN.software_info()
    for p in [RN.SRC / "c10_branch.py", RN.SRC / "retry_queue.py", RUN / "scripts/c10_plan.py"]:
        sw["src_md5"][str(Path(p).relative_to(RN.RUN_DIR))] = RN.md5(p)
    meta = dict(preset=preset, created=date(), host=socket.gethostname(), policy=RN.POLICY, hf_repo="lerobot/smolvla_libero",
                replan=RN.REPLAN, n_alt_max=RN.N_ALT_MAX, n_samples=RN.N_SAMPLES, record_attn=RN.RECORD_ATTN,
                settle_steps=RN.SETTLE, camera=RN.CAMERA, row_layout=RN.ROW_LAYOUT, max_steps=NS.MAX_STEPS,
                order=[CB.BENCH], n_episodes=len(items), n_units=len(units),
                noise_seed="calls 0 .. branch_call-1: the base rollout's own stream torch.Generator().manual_seed("
                           "crc32(f'{seed}|{init}|{task}') % 2**31) (= campaigns 1 / 2); calls >= branch_call: "
                           "torch.Generator().manual_seed(branch_seed); control: no swap",
                reset_seed="np.random.seed(base reset seed) right before the episode's env.reset() (= base: campaign 1 "
                           "crc32(f'reset|{seed}|{init}|{task}'), campaign 2 the same with seed 0); reset_index - 1 "
                           "dummy hard resets on a fresh env before it (= the base's reset index)",
                c10=dict(branch_point="branch_call = ceil(q * 500 / 10), branch_step = 10 * branch_call (first policy "
                                      "call at or after step q x the suite's step limit; replan queue empty there)",
                         branch_seed="crc32(f'c10branch|{base_key}|q{100 q}|cont{i}') % 2**31",
                         key="<base key>|c10q<25|50>|cont<i> or |control",
                         selection_seed=SELECTION_SEED, module="aprollout.c10_branch",
                         plan_script="scripts/c10_plan.py", **extra),
                retry="crashed episodes are re-run at the end of the queue (aprollout.retry_queue, at most 3 attempts per "
                      "key; the last record of a key counts)",
                software=sw, sw_id=RN.sw_id(sw))
    json.dump(meta, open(camp / "meta.json", "w"), indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--campaign", required=True)
    ap.add_argument("--preset", required=True, choices=list(CB.PRESETS))
    ap.add_argument("--check", action="store_true", help="regenerate and compare with the files on disk; write nothing")
    args = ap.parse_args()
    camp = Path(args.campaign)
    if not camp.is_absolute():
        camp = RUN / camp
    if not args.check and not (camp / "plan.jsonl").exists():  # campaign10 AND smoke: STOP before anything else
        camp.mkdir(parents=True, exist_ok=True)
        if not (camp / "STOP").exists():  # FIRST file of the campaign
            (camp / "STOP").write_text(f"created {date()} by scripts/c10_plan.py before any other file of campaign 10; "
                                       f"remove deliberately to launch (scripts/c10_launch.sh / scripts/c10_smoke.sh)\n")
    rows, info = load_base_table()
    items, units, sel, stats, X = build_plan(rows)
    if args.preset == "smoke_c10":
        items, units = smoke_items(items)
    n_base = check_base_meta(items)
    plan_lines = [json.dumps(x) for x in items]
    unit_lines = [json.dumps(u) for u in units]
    if (camp / "plan.jsonl").exists() or args.check:
        old = (camp / "plan.jsonl").read_text().splitlines() if (camp / "plan.jsonl").exists() else None
        oldu = (camp / "units.jsonl").read_text().splitlines() if (camp / "units.jsonl").exists() else None
        if old != plan_lines or oldu != unit_lines:
            print("PLAN MISMATCH: plan.jsonl / units.jsonl on disk differ from the regenerated plan", file=sys.stderr)
            sys.exit(3)
        print(f"plan exists and matches: {len(items)} episodes, {len(units)} units, {n_base} base records")
        if args.preset == "campaign10" or (CB.C10_DIR / "LOCK.json").exists():
            CB.verify_lock(camp, items)
            print("LOCK.json matches")
        return
    camp.mkdir(parents=True, exist_ok=True)
    (camp / "plan.jsonl").write_text("\n".join(plan_lines) + "\n")
    (camp / "units.jsonl").write_text("\n".join(unit_lines) + "\n")
    S = summary(items, units, sel, stats, X, info) if args.preset == "campaign10" else dict(smoke=True, n=len(items))
    write_meta(camp, args.preset, items, units, dict(selection=S) if args.preset == "campaign10" else
               dict(smoke="2 base rollouts x {control, cont 0, cont 1} at q = .25, items copied from campaign 10's plan"))
    if args.preset == "campaign10":
        json.dump(S, open(camp / "selection.json", "w"), indent=1)
        base_keys = sorted({it["base_key"] for it in items})
        lock = dict(created=date(), preset=args.preset, selection_seed=SELECTION_SEED, n_episodes=len(items),
                    n_continuations=sum(not it["control"] for it in items),
                    n_controls=sum(it["control"] for it in items), n_base=len(base_keys),
                    sha256={"plan.jsonl": CB.sha256(camp / "plan.jsonl"), "units.jsonl": CB.sha256(camp / "units.jsonl")},
                    valid_sets_sha256={f"{d}/episodes.jsonl": CB.sha256(RUN / d / "episodes.jsonl") for d in VALID_DIRS.values()},
                    base_sha256={f: CB.sha256(RUN / f) for f in CB.lock_files(items)},
                    base_keys=base_keys,
                    control_base_keys=sorted({it["base_key"] for it in items if it["control"]}),
                    paths="plan.jsonl / units.jsonl relative to this directory, base files relative to the run dir")
        json.dump(lock, open(camp / "LOCK.json", "w"), indent=1)
    print(f"wrote plan: {len(items)} episodes, {len(units)} units -> {camp}")
    if args.preset == "campaign10":
        print(json.dumps({k: v for k, v in S.items() if k != "info"}, indent=1)[:6000])


if __name__ == "__main__":
    main()
