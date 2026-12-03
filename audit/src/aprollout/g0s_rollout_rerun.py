"""[exp-G0S] GPU-1 re-run of SmolVLA episodes that were recorded on GPU 0 (researcher's decision of 2026-11-19,
DECISIONS.md "GPU 0 is broken"; lead's plan results/gpu0_rerun/plan.md, items R2, R3, R7).

A re-run campaign directory (e.g. data/smolvla_nominal/campaign1_gpu1) is an ordinary campaign directory whose plan
holds the ORIGINAL plan items of the keys whose last record in the source campaign has gpu == "0" (same key, task,
seed, init, reset_seed_from_seed, reset_index, perturbation level ...), in the source's plan order, plus provenance
fields (rr_*). meta.json is the source's meta.json plus a "rerun" block, so the unchanged worker code of the source
(aprollout.rollout_nominal.cmd_worker, or aprollout.rollout_perturb.cmd_worker for campaign 4) runs it with the same
preset, row layout, re-planning interval, noise seed and recording format.

Scene identity. In LIBERO the scene after a hard reset is f(reset seed, reset index since env creation) (journal
2026-11-18 09:45). Campaigns 2 and 4 carry reset_index in their plan; the worker recreates the env and/or performs
dummy hard resets to hit it. Campaign 1 and `validate` have no plan field; their reset index is reconstructed from the
source's episodes.jsonl (per worker process, in t_start order, a new env at every task change / after an error, count
of seeded resets) and put into the re-run plan as reset_index with rr_reset_index_reconstructed = true, so the same
mechanism reproduces it. For those keys run_one is called with reset_index=None, so the npz meta_json has exactly the
fields of the original (reset_index only appears in episodes.jsonl). Identity is CHECKED per episode afterwards
(scripts/g0s_scene_check.py), not assumed.

Queue = retry_queue.RetryQueue (crashed keys re-run once at the end: MAX_ATTEMPTS = 2) restricted to the benches in
env RR_BENCHES (comma list; empty = all), so one directory can be run in stages (campaign 1: LIBERO-10 first).

Usage:
  python -m aprollout.g0s_rollout_rerun plan   --src data/smolvla_nominal/campaign1 --campaign data/smolvla_nominal/campaign1_gpu1 [--keys f]
  python -m aprollout.g0s_rollout_rerun worker --campaign data/smolvla_nominal/campaign1_gpu1 --worker w0 --launch <id>
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import shutil
import socket
import time
from pathlib import Path

RUN_DIR = Path(os.environ.get("RUN_DIR", Path(__file__).resolve().parents[2]))
SELF = Path(__file__).resolve()


def read_jsonl(p):
    out = []
    if Path(p).exists():
        for line in open(p):
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    return out


def reconstruct_reset_index(recs: list[dict]) -> dict:
    """key -> 1-based seeded-reset index on its env, from the source worker histories (rollout_nominal.cmd_worker:
    env recreated at a task change and after an exception; one seeded reset per episode)."""
    byp = collections.defaultdict(list)
    for r in recs:
        byp[(r.get("worker"), r.get("launch"), r.get("pid"))].append(r)
    out = {}
    for v in byp.values():
        v.sort(key=lambda r: r["t_start"])
        cur, n = None, 0
        for r in v:
            if r.get("crash_kind") == "process_died":
                cur, n = None, 0
                continue
            if r["task"] != cur:
                cur, n = r["task"], 0
            n += 1
            out[r["key"]] = n
            if r.get("error"):
                cur, n = None, 0
    return out


def cmd_plan(args):
    src, camp = Path(args.src).resolve(), Path(args.campaign).resolve()
    assert src != camp
    plan = read_jsonl(src / "plan.jsonl")
    recs = read_jsonl(src / "episodes.jsonl")
    last = {}
    for r in recs:
        last[r["key"]] = r
    keys_filter = None
    if args.keys:
        keys_filter = [l.strip() for l in open(args.keys) if l.strip()]
    sel = []
    for it in plan:
        r = last.get(it["key"])
        if keys_filter is not None:
            if it["key"] not in keys_filter:
                continue
        elif r is None or str(r.get("gpu")) != "0":
            continue
        assert r is not None and not r.get("error"), (it["key"], "source record missing or crashed")
        sel.append((it, r))
    if keys_filter is not None:
        assert len(sel) == len(set(keys_filter)), (len(sel), len(keys_filter), "keys not in source plan")
    ri = reconstruct_reset_index(recs)
    items, units, umap = [], [], {}
    for it, r in sel:
        new = dict(it)
        if "reset_index" not in it:
            new["reset_index"] = ri[it["key"]]
            new["rr_reset_index_reconstructed"] = True
        else:
            assert r.get("reset_index", it["reset_index"]) == it["reset_index"], it["key"]
        new.update(rr_src=str(src.relative_to(RUN_DIR)), rr_src_file=r["file"], rr_src_gpu=str(r.get("gpu")),
                   rr_src_worker=r.get("worker"), rr_src_launch=r.get("launch"), rr_src_pid=r.get("pid"),
                   rr_src_sw_id=r.get("sw_id"), rerun_of_gpu0=str(r.get("gpu")) == "0")
        ou = it["unit"]
        if ou not in umap:
            umap[ou] = len(units)
            units.append(dict(unit=len(units), orig_unit=ou, bench=it["bench"], task_id=it["task_id"], task=it["task"],
                              seed=it["seed"], inits=[], keys=[],
                              **{k: it[k] for k in ("perturb_um", "perturb_level") if k in it}))
        u = units[umap[ou]]
        u["inits"].append(it["init"]); u["keys"].append(it["key"])
        items.append(new)
    meta = json.load(open(src / "meta.json"))
    rerun = dict(src=str(src.relative_to(RUN_DIR)), created=time.strftime("%Y-%m-%d %H:%M:%S"), host=socket.gethostname(),
                 selection="keys given by --keys" if keys_filter is not None else "last record gpu == '0'",
                 n_episodes=len(items), n_units=len(units), module=args.module or meta.get("rerun_module") or
                 ("aprollout.rollout_perturb" if str(meta.get("preset", "")).startswith("perturb") else
                  "aprollout.rollout_nominal"),
                 reset_index_reconstructed=sum(1 for x in items if x.get("rr_reset_index_reconstructed")),
                 note="meta below the 'rerun' block = source meta.json unchanged (preset, row layout, replan, software "
                      "of the original); software of the re-run is recorded per episode (sw_id)")
    plan_lines = [json.dumps(x) for x in items]
    camp.mkdir(parents=True, exist_ok=True)
    if (camp / "plan.jsonl").exists():
        old = (camp / "plan.jsonl").read_text().splitlines()
        assert old == plan_lines, "existing plan.jsonl differs from the generated plan -- refusing to overwrite"
        print(f"plan exists and matches: {len(items)} episodes, {len(units)} units")
        return
    meta_out = dict(meta, rerun=rerun)
    (camp / "plan.jsonl").write_text("\n".join(plan_lines) + "\n")
    (camp / "units.jsonl").write_text("\n".join(json.dumps(u) for u in units) + "\n")
    json.dump(meta_out, open(camp / "meta.json", "w"), indent=1)
    for extra in ["launches.txt"]:
        if (src / extra).exists():
            shutil.copy2(src / extra, camp / f"src_{extra}")
    print(f"wrote re-run plan: {len(items)} episodes, {len(units)} units ({rerun['reset_index_reconstructed']} with "
          f"reconstructed reset_index) -> {camp}")


def cmd_worker(args):
    # GPU guard FIRST (before torch / EGL are touched): GPU 0 is broken and must never be used.
    from gpuguard import assert_gpu1
    assert_gpu1()
    from aprollout import rollout_nominal as RN
    from aprollout import retry_queue as RQ
    camp = Path(args.campaign)
    meta = json.load(open(camp / "meta.json"))
    assert "rerun" in meta, "not a re-run campaign directory"
    RQ.MAX_ATTEMPTS = 2  # first run + ONE retry of a crashed key at the end of the stage
    benches = [b for b in os.environ.get("RR_BENCHES", "").split(",") if b]

    class StageQueue(RQ.RetryQueue):
        def __init__(self, c, w, l):
            super().__init__(c, w, l)
            if benches:
                self.units = [u if u["bench"] in benches else dict(u, keys=[]) for u in self.units]
                self.items = {k: x for k, x in self.items.items() if x["bench"] in benches}

    plan_by_file = {RN.ep_filename(x["key"]): x for x in RN.read_jsonl(camp / "plan.jsonl")}
    orig_sw = RN.software_info

    def software_info():
        sw = orig_sw()
        sw["src_md5"][str(SELF.relative_to(RN.RUN_DIR))] = RN.md5(SELF)
        return sw

    RN.Queue = StageQueue
    module = meta["rerun"]["module"]
    print(f"[{time.strftime('%H:%M:%S')}] rerun worker {args.worker}: module {module}, benches {benches or 'all'}, "
          f"src {meta['rerun']['src']}", flush=True)
    if module == "aprollout.rollout_perturb":
        from aprollout import rollout_perturb as RP
        RP._ORIG_SOFTWARE_INFO = software_info
        RP.cmd_worker(args)  # swaps in the perturbation recorders / run_one and calls RN.cmd_worker
    elif module == "aprollout.rollout_nominal":
        orig_run_one = RN.run_one

        def run_one(envr, tracker, scorer, spec, init_states, seed, init, out_path, reset_from=None, reset_index=None):
            it = plan_by_file[out_path.name]
            if it.get("rr_reset_index_reconstructed"):
                reset_index = None  # the source episode's npz meta has no reset_index field: keep the format
            return orig_run_one(envr, tracker, scorer, spec, init_states, seed, init, out_path, reset_from=reset_from,
                                reset_index=reset_index)

        RN.run_one = run_one
        RN.software_info = software_info
        RN.cmd_worker(args)
    else:
        raise ValueError(module)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("--src", required=True); p.add_argument("--campaign", required=True)
    p.add_argument("--keys", default=None, help="file with keys (validation subsets); default: all gpu-0 keys")
    p.add_argument("--module", default=None)
    w = sub.add_parser("worker"); w.add_argument("--campaign", required=True); w.add_argument("--worker", required=True)
    w.add_argument("--launch", required=True)
    args = ap.parse_args()
    {"plan": cmd_plan, "worker": cmd_worker}[args.cmd](args)


if __name__ == "__main__":
    main()
