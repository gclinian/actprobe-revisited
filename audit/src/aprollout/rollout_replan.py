"""Campaign 5 ("re-planning interval", [exp-R5]): SmolVLA on LIBERO-10 re-planning every 5 env steps instead of 10.

Exactly ONE setting differs from campaign 2 (preset topup_l10): the re-plan interval. The policy is called every
REPLAN env steps and the first REPLAN actions of row 0 of its 50-step chunk are executed (vlafd.rollout.run_episode
`queue = executed[:replan]`). Everything else is campaign 2: same model, rows (6-row layout, n_samples 4, no
alternatives), settle steps, step limit (NS.MAX_STEPS, libero_10 = 500), camera, noise seed
crc32(f'{seed}|{init}|{task}') of the episode's own noise seed, reset seed of noise seed 0 and reset index
init % 10 + 1 (=> every episode starts from exactly the scene of the campaign-1 seed-0 episode of its cell), same
worker / env handling, same npz layout (chunks, chunks_env, emb, call_t, action, sim_state, ...).

Reuse: the worker IS aprollout.rollout_nominal.cmd_worker (queue, env creation, reset seed / reset index handling,
recorders, run_one, npz layout). This module only sets rollout_nominal.REPLAN from the campaign meta before the
worker starts (REPLAN is a module global that run_one / cmd_worker read at call time: run_episode(..., REPLAN, ...),
meta_ep['replan'], the meta check), wraps run_one to check the call schedule (n_calls = ceil(T / replan), call_t =
0, r, 2r, ...) and to add `replan` to the episodes.jsonl record, and adds this file's md5 to the software info.
rollout_nominal.py itself is NOT modified, so every existing preset behaves exactly as before.

Presets:
  replan5_l10        campaign 5: libero_10, 500 cells (10 tasks x 50 inits), noise seeds 0, 2, 3; plan order: all
                     500 cells of seed 0, then seed 2, then seed 3; unit = 10 consecutive inits of one task and seed.
  replan5_validate   validation (b)-(d): 20 cells (2 per task, all 10 tasks incl. the 4 KITCHEN tasks), seeds 0/2/3,
                     re-plan 5; one unit per task with two inits chosen so that both dummy resets and env re-creation
                     for the reset index are exercised.
  replan10_validate  validation (a): 6 LIVING_ROOM episodes of campaign 2 (same keys), re-plan 10, through this module.

Usage:
  python -m aprollout.rollout_replan plan   --campaign data/smolvla_nominal/campaign5 --preset replan5_l10
  python -m aprollout.rollout_replan worker --campaign data/smolvla_nominal/campaign5 --worker w0 --launch <id>
  (normally via: ROLLOUT_MODULE=aprollout.rollout_replan bash src/aprollout/campaign.sh start campaign5 replan5_l10)
"""
from __future__ import annotations

import argparse
import json
import math
import socket
import time
from pathlib import Path

import numpy as np

from aprollout import nominal_specs as NS
from aprollout import rollout_nominal as RN

BENCH = "libero_10"
SEEDS = [0, 2, 3]
RESET_FROM = 0  # reset seed of noise seed 0 = the campaign-1 seed-0 scene (as topup_l10)
REPLAN_OF = {"replan5_l10": 5, "replan5_validate": 5, "replan10_validate": 10}
PRESETS = list(REPLAN_OF)
# validation (a): LIVING_ROOM tasks 0, 1, 4, 6, 7 (no movable fixtures); keys exist in campaign 2 (seeds 2-5)
VAL10 = [(0, 2, 5), (1, 3, 12), (4, 4, 21), (6, 5, 33), (7, 2, 44), (4, 3, 8)]  # (task_id, seed, init)
# validation (b)-(d): per task two inits; seed by task (0, 2, 3 cycling). Inits a = (13 t + 2) % 50, b = (a + 17) % 50:
# reset index of b > a (dummy resets on the same env) for some tasks, < a (env re-creation) for the others.
VAL5 = [(t, SEEDS[t % 3], [(13 * t + 2) % 50, ((13 * t + 2) % 50 + 17) % 50]) for t in range(10)]


def _groups(preset):
    """list of (task_id, seed, [inits]) in plan order; each group = one work unit."""
    if preset == "replan5_l10":
        return [(tid, seed, list(range(b0, b0 + RN.UNIT))) for seed in SEEDS
                for b0 in range(0, RN.N_INIT, RN.UNIT) for tid in range(10)]
    if preset == "replan5_validate":
        return [(tid, seed, inits) for tid, seed, inits in VAL5]
    if preset == "replan10_validate":
        return [(tid, seed, [init]) for tid, seed, init in VAL10]
    raise ValueError(preset)


def build_plan(preset):
    specs = NS.all_specs()[BENCH]
    r = REPLAN_OF[preset]
    items, units = [], []
    for tid, seed, inits in _groups(preset):
        sp = specs[tid]
        u = dict(unit=len(units), bench=BENCH, task_id=tid, task=sp["task"], seed=seed, inits=list(inits), keys=[])
        for init in inits:
            k = RN.episode_key(sp["task"], seed, init)
            items.append(dict(idx=len(items), key=k, unit=u["unit"], bench=BENCH, task_id=tid, task=sp["task"],
                              seed=seed, init=init, reset_seed_from_seed=RESET_FROM, reset_index=init % RN.UNIT + 1,
                              replan=r))
            u["keys"].append(k)
        units.append(u)
    return items, units


_ORIG_SOFTWARE_INFO = RN.software_info


def software_info() -> dict:
    sw = _ORIG_SOFTWARE_INFO()
    p = Path(__file__).resolve()
    sw["src_md5"][str(p.relative_to(RN.RUN_DIR))] = RN.md5(p)
    return sw


def cmd_plan(args):
    camp = Path(args.campaign)
    camp.mkdir(parents=True, exist_ok=True)
    items, units = build_plan(args.preset)
    r = REPLAN_OF[args.preset]
    sw = software_info()
    meta = dict(preset=args.preset, created=time.strftime("%Y-%m-%d %H:%M:%S"), host=socket.gethostname(),
                policy=RN.POLICY, hf_repo="lerobot/smolvla_libero", replan=r, n_alt_max=RN.N_ALT_MAX,
                n_samples=RN.N_SAMPLES, record_attn=RN.RECORD_ATTN, settle_steps=RN.SETTLE, camera=RN.CAMERA,
                row_layout=RN.ROW_LAYOUT, max_steps=NS.MAX_STEPS, order=[BENCH],
                seeds=sorted({s for _, s, _ in _groups(args.preset)}, key=lambda s: SEEDS.index(s) if s in SEEDS else s),
                n_init=RN.N_INIT, unit_size=RN.UNIT, n_episodes=len(items), n_units=len(units),
                noise_seed="crc32(f'{seed}|{init}|{task}') % 2**31 (= vlafd.rollout)",
                reset_seed_from_seed=RESET_FROM,
                reset_seed=(f"np.random.seed(crc32(f'reset|{RESET_FROM}|{{init}}|{{task}}') % 2**31) right before "
                            f"env.reset() (reset seed of noise seed {RESET_FROM}: same scene as campaign-1 seed 0)"),
                reset_index="plan field reset_index = init % 10 + 1 (same rule as topup_l10 / campaign 1 libero_10)",
                replan_note=(f"policy called every {r} env steps; the first {r} actions of row 0 of each 50-step chunk "
                             f"are executed (vlafd.rollout.run_episode queue = executed[:replan]); n_calls = "
                             f"ceil(T / {r}); step limit unchanged (max_steps). Only setting that differs from "
                             f"campaign 2 (topup_l10, replan 10)."),
                software=sw, sw_id=RN.sw_id(sw))
    plan_lines = [json.dumps(x) for x in items]
    if (camp / "plan.jsonl").exists():
        old = (camp / "plan.jsonl").read_text().splitlines()
        assert old == plan_lines, "existing plan.jsonl differs from the generated plan -- refusing to overwrite"
        old_meta = json.load(open(camp / "meta.json"))
        for k in ["replan", "n_alt_max", "n_samples", "record_attn", "row_layout", "max_steps", "camera",
                  "reset_seed_from_seed", "preset"]:
            assert old_meta[k] == meta[k], (k, old_meta[k], meta[k])
        if old_meta.get("sw_id") != meta["sw_id"]:
            print(f"NOTE: software id changed {old_meta.get('sw_id')} -> {meta['sw_id']} (recorded per episode)")
            old_meta.setdefault("sw_history", []).append(dict(time=meta["created"], sw_id=meta["sw_id"], software=sw))
            json.dump(old_meta, open(camp / "meta.json", "w"), indent=1)
        print(f"plan exists and matches: {len(items)} episodes, {len(units)} units")
        return
    (camp / "plan.jsonl").write_text("\n".join(plan_lines) + "\n")
    (camp / "units.jsonl").write_text("\n".join(json.dumps(u) for u in units) + "\n")
    json.dump(meta, open(camp / "meta.json", "w"), indent=1)
    print(f"wrote plan: {len(items)} episodes, {len(units)} units (replan {r}) -> {camp}")


_PLAN_BY_FILE: dict = {}
_ORIG_RUN_ONE = RN.run_one


def run_one(envr, tracker, scorer, spec, init_states, seed, init, out_path: Path, reset_from=None, reset_index=None):
    it = _PLAN_BY_FILE[out_path.name]
    r = RN.REPLAN
    assert (it["task"], it["init"], it["seed"], it["reset_seed_from_seed"], it["reset_index"], it["replan"]) == \
           (spec["task"], init, seed, reset_from, reset_index, r) and reset_from == RESET_FROM, (it, r)
    info = _ORIG_RUN_ONE(envr, tracker, scorer, spec, init_states, seed, init, out_path, reset_from=reset_from,
                         reset_index=reset_index)
    T = int(info["T"])
    assert info["n_calls"] == math.ceil(T / r), (T, r, info["n_calls"])
    assert T <= spec["max_steps"] == NS.MAX_STEPS[BENCH], (T, spec["max_steps"])
    with np.load(out_path, allow_pickle=False) as z:
        call_t = np.asarray(z["call_t"])
        meta_ep = json.loads(str(z["meta_json"]))
    assert np.array_equal(call_t, np.arange(0, T, r)), call_t[:5]
    assert meta_ep["replan"] == r and meta_ep["max_steps"] == spec["max_steps"], meta_ep
    info.update(replan=r)
    return info


def cmd_worker(args):
    camp = Path(args.campaign)
    meta = json.load(open(camp / "meta.json"))
    assert meta["preset"] in PRESETS, meta["preset"]
    assert meta["replan"] == REPLAN_OF[meta["preset"]], meta["replan"]
    _PLAN_BY_FILE.update({RN.ep_filename(x["key"]): x for x in RN.read_jsonl(camp / "plan.jsonl")})
    # the one change: the re-plan interval (module global read at call time by cmd_worker / run_one)
    RN.REPLAN = int(meta["replan"])
    RN.run_one = run_one
    RN.software_info = software_info
    print(f"[{time.strftime('%H:%M:%S')}] rollout_replan: preset {meta['preset']}, replan {RN.REPLAN}", flush=True)
    RN.cmd_worker(args)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("--campaign", required=True)
    p.add_argument("--preset", required=True, choices=PRESETS)
    w = sub.add_parser("worker"); w.add_argument("--campaign", required=True); w.add_argument("--worker", required=True)
    w.add_argument("--launch", required=True)
    args = ap.parse_args()
    {"plan": cmd_plan, "worker": cmd_worker}[args.cmd](args)


if __name__ == "__main__":
    main()
