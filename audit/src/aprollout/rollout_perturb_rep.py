"""Campaign 8 ("replicates of displaced scenes", [exp-T7]): the 3 mm level of campaign 4 with other policy noise seeds.

Every episode is the campaign-4 3 mm episode of its LIBERO-10 cell (key task|seed0|init<i>|pert3000um) EXCEPT for the
policy noise seed: seeds 2 and 3 (noise seed crc32(f'{seed}|{init}|{task}') = that of the campaign-2 episode of the same
cell and seed). Same reset seed (of noise seed 0) and reset index (init % 10 + 1) => same fixtures; same displacement:
the hook of aprollout.rollout_perturb (PerturbEnvRecorder: compute_perturbation with seed prefix [task_id, init,
level index 4], penetration rule, LIBERO set_init_state once, settle steps unchanged) => per-object dx, dy identical to
campaign 4. The displacement campaign 4 drew is reproduced twice and asserted EXACTLY equal (float64) to the values
stored in campaign 4's episodes.jsonl (`perturb_objects[*].dx, dy`):
  * at plan time, for every scene, from the seed alone: th = (redraws + 1)-th draw of
    np.random.default_rng([task_id, init, 4, obj_index]).uniform(0, 2 pi), dx, dy = delta * (cos th, sin th) with the
    stored per-object redraw count (redraws depend on the simulator's contacts, reproduced at run time);
  * at run time, inside set_init_state, from the full hook (simulator contacts included): dx, dy, redraws and object
    names must equal the stored values, otherwise the episode fails with an error before the first policy call.
No image noise. Recording format = campaign 4 (same npz arrays incl. the first-call images, same record fields) plus
`c4_key` and `dxdy_equal_c4` in the record and `scene_of = campaign4 <key>` in meta_json.

Reuse: the worker IS aprollout.rollout_nominal.cmd_worker with the recorder classes of aprollout.rollout_perturb;
run_one below is rollout_perturb.run_one with its seed assertion relaxed (noise seed 2 / 3 instead of 0; the reset seed
is still that of seed 0) and the equality assertions added. rollout_nominal.py / rollout_perturb.py are NOT modified.
Crashed episodes are re-run at the end (aprollout.retry_queue).

Presets:
  perturb_rep_l10        campaign 8: 500 cells x noise seeds 2, 3 (order: all cells of seed 2, then 3), 3 mm
  perturb_rep_validate   20 cells (rollout_replan.VAL5 inits, 2 per task), seed 2 for even, 3 for odd task ids
  perturb_rep_validate0  regression: 2 LIVING_ROOM cells with noise seed 0 (= the campaign-4 episodes themselves)

Usage:
  python -m aprollout.rollout_perturb_rep plan   --campaign data/smolvla_nominal/campaign8 --preset perturb_rep_l10
  python -m aprollout.rollout_perturb_rep worker --campaign data/smolvla_nominal/campaign8 --worker w0 --launch <id>
"""
from __future__ import annotations

import argparse
import json
import math
import os
import socket
import time
from pathlib import Path

import numpy as np

from aprollout import nominal_specs as NS
from aprollout import rollout_nominal as RN
from aprollout import rollout_perturb as PB
from aprollout import rollout_replan as RRP
from aprollout.retry_queue import RetryQueue

BENCH = "libero_10"
LEVEL_UM = 3000
LEVEL_INDEX = PB.LEVELS_UM.index(LEVEL_UM)  # 4 = the level index campaign 4 used for 3 mm
SEEDS = [2, 3]
RESET_FROM = PB.SCENE_SEED  # 0
C4 = RN.RUN_DIR / "data/smolvla_nominal/campaign4"
VAL0 = [(1, 7), (6, 30)]  # (task_id, init) LIVING_ROOM cells, noise seed 0 (regression vs campaign 4)
PRESETS = ["perturb_rep_l10", "perturb_rep_validate", "perturb_rep_validate0"]


def rep_key(task, seed, init):
    return f"{RN.episode_key(task, seed, init)}|pert{LEVEL_UM}um"


def _groups(preset):
    if preset == "perturb_rep_l10":
        return [(tid, seed, list(range(b0, b0 + RN.UNIT))) for seed in SEEDS
                for b0 in range(0, RN.N_INIT, RN.UNIT) for tid in range(10)]
    if preset == "perturb_rep_validate":
        return [(tid, SEEDS[tid % 2], inits) for tid, _, inits in RRP.VAL5]
    if preset == "perturb_rep_validate0":
        return [(tid, 0, [init]) for tid, init in VAL0]
    raise ValueError(preset)


def c4_records():
    out = {}
    for r in RN.read_jsonl(C4 / "episodes.jsonl"):
        if r["perturb_um"] == LEVEL_UM:
            assert not r.get("error") and r["perturb_level"] == LEVEL_INDEX and r["seed"] == 0, r["key"]
            out[(r["task"], int(r["init"]))] = r  # last record of the key
    assert len(out) == 500, len(out)
    return out


def dxdy_from_seed(task_id, init, objs, delta_m):
    """Reproduce campaign 4's draws from the generator alone, given the stored redraw counts."""
    res = []
    for o in objs:
        rng = np.random.default_rng([int(task_id), int(init), LEVEL_INDEX, int(o["obj_index"])])
        th = None
        for _ in range(int(o["redraws"]) + 1):
            th = float(rng.uniform(0.0, 2.0 * math.pi))
        res.append((delta_m * math.cos(th), delta_m * math.sin(th)))
    return res


def build_plan(preset):
    specs = NS.all_specs()[BENCH]
    c4 = c4_records()
    items, units = [], []
    for tid, seed, inits in _groups(preset):
        sp = specs[tid]
        u = dict(unit=len(units), bench=BENCH, task_id=tid, task=sp["task"], seed=seed, inits=list(inits), keys=[],
                 perturb_um=LEVEL_UM, perturb_level=LEVEL_INDEX)
        for init in inits:
            r4 = c4[(sp["task"], init)]
            k = rep_key(sp["task"], seed, init)
            items.append(dict(idx=len(items), key=k, unit=u["unit"], bench=BENCH, task_id=tid, task=sp["task"],
                              seed=seed, init=init, reset_seed_from_seed=RESET_FROM, reset_index=init % RN.UNIT + 1,
                              perturb_um=LEVEL_UM, perturb_mm=LEVEL_UM / 1000.0, perturb_level=LEVEL_INDEX,
                              c4_key=r4["key"], c4_file=r4["file"],
                              expected_obj_names=[o["name"] for o in r4["perturb_objects"]],
                              expected_obj_index=[int(o["obj_index"]) for o in r4["perturb_objects"]],
                              expected_dxdy=[[o["dx"], o["dy"]] for o in r4["perturb_objects"]],
                              expected_redraws=[int(o["redraws"]) for o in r4["perturb_objects"]]))
            u["keys"].append(k)
        units.append(u)
    return items, units


def check_seed_reproduction():
    """Plan-time check over ALL 500 scenes of campaign 4's 3 mm level: dx, dy from the seed == stored (exact)."""
    c4 = c4_records()
    n_obj = n_eq = 0
    worst = 0.0
    for (task, init), r in c4.items():
        assert r["reset_index"] == init % RN.UNIT + 1 and r["reset_seed_from_seed"] == RESET_FROM
        rep = dxdy_from_seed(r["task_id"], init, r["perturb_objects"], r["perturb_um"] * 1e-6)
        for o, (dx, dy) in zip(r["perturb_objects"], rep):
            n_obj += 1
            eq = (dx == o["dx"]) and (dy == o["dy"])
            n_eq += eq
            worst = max(worst, abs(dx - o["dx"]), abs(dy - o["dy"]))
    assert n_eq == n_obj, f"dx, dy from the seed differ from campaign 4 for {n_obj - n_eq} of {n_obj} objects (max {worst})"
    return dict(scenes=len(c4), objects=n_obj, exact_equal=n_eq, max_abs_diff_m=worst,
                redraws_total=sum(o["redraws"] for r in c4.values() for o in r["perturb_objects"]))


_ORIG_SOFTWARE_INFO = RN.software_info


def software_info() -> dict:
    sw = _ORIG_SOFTWARE_INFO()
    for p in [Path(__file__).resolve(), Path(PB.__file__).resolve(), Path(RRP.__file__).resolve(),
              Path(__file__).resolve().parent / "retry_queue.py"]:
        sw["src_md5"][str(p.relative_to(RN.RUN_DIR))] = RN.md5(p)
    return sw


def cmd_plan(args):
    camp = Path(args.campaign)
    camp.mkdir(parents=True, exist_ok=True)
    seedchk = check_seed_reproduction()
    print(f"campaign-4 3 mm displacements reproduced from the seed: {seedchk}")
    items, units = build_plan(args.preset)
    sw = software_info()
    c4meta = json.load(open(C4 / "meta.json"))
    meta = dict(preset=args.preset, created=time.strftime("%Y-%m-%d %H:%M:%S"), host=socket.gethostname(),
                policy=RN.POLICY, hf_repo="lerobot/smolvla_libero", replan=RN.REPLAN, n_alt_max=RN.N_ALT_MAX,
                n_samples=RN.N_SAMPLES, record_attn=RN.RECORD_ATTN, settle_steps=RN.SETTLE, camera=RN.CAMERA,
                row_layout=RN.ROW_LAYOUT, max_steps=NS.MAX_STEPS, order=[BENCH],
                seeds=list(dict.fromkeys(s for _, s, _ in _groups(args.preset))),
                n_init=RN.N_INIT, unit_size=RN.UNIT, n_episodes=len(items), n_units=len(units),
                noise_seed="crc32(f'{seed}|{init}|{task}') % 2**31 (= vlafd.rollout; = campaign 2 for seeds 2, 3)",
                reset_seed_from_seed=RESET_FROM,
                reset_seed=(f"np.random.seed(crc32(f'reset|{RESET_FROM}|{{init}}|{{task}}') % 2**31) right before "
                            f"env.reset() (= campaign-1 / campaign-4 noise-seed-0 scene)"),
                reset_index="plan field reset_index = init % 10 + 1 (same rule as campaign 4)",
                perturb=dict(c4meta["perturb"], level_um=LEVEL_UM, level_index=LEVEL_INDEX,
                             source="campaign 4 (data/smolvla_nominal/campaign4) level 3 mm; per-object dx, dy of the "
                                    "campaign-4 episode of the cell (plan fields expected_*), asserted equal at plan "
                                    "time (from the seed) and at run time (full hook)"),
                c4_seed_reproduction=seedchk, image_noise_sd=0.0,
                retry=("crashed episodes are re-run at the end of the queue (aprollout.retry_queue, at most "
                       "3 attempts per key; the last record of a key counts)"),
                software=sw, sw_id=RN.sw_id(sw))
    plan_lines = [json.dumps(x) for x in items]
    if (camp / "plan.jsonl").exists():
        old = (camp / "plan.jsonl").read_text().splitlines()
        assert old == plan_lines, "existing plan.jsonl differs from the generated plan -- refusing to overwrite"
        old_meta = json.load(open(camp / "meta.json"))
        for k in ["replan", "n_alt_max", "n_samples", "record_attn", "row_layout", "max_steps", "camera", "perturb",
                  "preset", "reset_seed_from_seed"]:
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
    print(f"wrote plan: {len(items)} episodes, {len(units)} units -> {camp}")


# ------------------------------------------------------------------ worker
class RepEnvRecorder(PB.PerturbEnvRecorder):
    """PerturbEnvRecorder + the equality check against campaign 4 right after the displacement (before settling)."""

    def set_init_state(self, init_state):
        obs = super().set_init_state(init_state)
        cfg, p = self.pending, self.prec
        if cfg is not None:
            names = [o["name"] for o in cfg["objs"]]
            idx = [int(o["obj_index"]) for o in cfg["objs"]]
            exp = np.array(cfg["expected_dxdy"], np.float64).reshape(-1, 2)
            ok = (names == cfg["expected_obj_names"] and idx == cfg["expected_obj_index"]
                  and p["dxdy"].shape == exp.shape and bool(np.array_equal(p["dxdy"], exp))
                  and [int(x) for x in p["redraws"]] == cfg["expected_redraws"])
            if not ok:
                raise AssertionError(f"displacement differs from campaign 4 ({cfg['c4_key']}): names {names} vs "
                                     f"{cfg['expected_obj_names']}, dxdy {p['dxdy'].tolist()} vs {exp.tolist()}, "
                                     f"redraws {p['redraws'].tolist()} vs {cfg['expected_redraws']}")
            p["dxdy_equal_c4"] = True
        return obs


_PLAN_BY_FILE: dict = {}
_PROC = dict(n_episodes=0, start_time=time.time(), start_str=time.strftime("%Y-%m-%d %H:%M:%S"), env_id=None,
             n_on_env=0)
_ORIG_RUN_ONE = RN.run_one


def run_one(envr, tracker, scorer, spec, init_states, seed, init, out_path: Path, reset_from=None, reset_index=None):
    """= rollout_perturb.run_one, except: noise seed = the plan's seed (2 / 3; 0 in the regression preset), reset seed
    still from seed 0, expected displacement passed to the recorder, record / meta fields for campaign 8."""
    it = _PLAN_BY_FILE[out_path.name]
    if _PROC["env_id"] != id(envr._env):
        _PROC["env_id"], _PROC["n_on_env"] = id(envr._env), 0
    prov = dict(host=socket.gethostname(), proc_pid=os.getpid(), proc_start_time=_PROC["start_time"],
                proc_start=_PROC["start_str"], proc_episode_index=_PROC["n_episodes"],
                env_episode_index=_PROC["n_on_env"], cuda_visible_devices=os.environ.get("CUDA_VISIBLE_DEVICES"),
                egl_device=os.environ.get("MUJOCO_EGL_DEVICE_ID"), gpu_name=PB._gpu_info()[0], gpu_uuid=PB._gpu_info()[1])
    _PROC["n_episodes"] += 1; _PROC["n_on_env"] += 1
    assert (it["task"], it["init"], it["seed"], it["reset_seed_from_seed"], it["reset_index"]) == \
           (spec["task"], init, seed, reset_from, reset_index) and reset_from == RESET_FROM, it
    assert it["perturb_um"] == LEVEL_UM and it["perturb_level"] == LEVEL_INDEX, it
    assert isinstance(envr, RepEnvRecorder) and isinstance(scorer, PB.FirstImageScorerRecorder)
    m = envr._inner().sim.model._model
    objs, skipped = PB.movable_objects(m, tracker)
    delta_m = it["perturb_um"] * 1e-6
    envr.pending = dict(delta_m=delta_m, seed_prefix=[int(it["task_id"]), int(init), int(it["perturb_level"])],
                        objs=objs, expected_dxdy=it["expected_dxdy"], expected_obj_names=it["expected_obj_names"],
                        expected_obj_index=it["expected_obj_index"], expected_redraws=it["expected_redraws"],
                        c4_key=it["c4_key"])
    scorer.first_img = scorer.first_wrist = None
    try:
        info = _ORIG_RUN_ONE(envr, tracker, scorer, spec, init_states, seed, init, out_path, reset_from=reset_from,
                             reset_index=reset_index)
    finally:
        envr.pending_done, envr.pending = envr.pending, None
    p = envr.prec
    assert p is not None and "pos_first_obs" in p and p.get("dxdy_equal_c4"), "perturbation hook / check did not run"
    assert np.array_equal(p["state_displaced"], envr.ep["state_after_init"]), "env state after init != displaced state"
    assert scorer.first_img is not None
    names = [o["name"] for o in objs]
    with np.load(out_path, allow_pickle=False) as z:
        arrs = {k: z[k] for k in z.files}
    meta_ep = json.loads(str(arrs["meta_json"]))
    assert meta_ep["key"] == RN.episode_key(spec["task"], seed, init)
    meta_ep.update(key=it["key"], perturb_um=it["perturb_um"], perturb_mm=it["perturb_mm"],
                   perturb_level=it["perturb_level"], perturb_tol_m=PB.TOL_M, perturb_max_redraws=PB.MAX_REDRAWS,
                   perturb_rng="default_rng([task_id, init, level, obj_index])", perturb_objects=names,
                   perturb_skipped=skipped, perturb_flag=p["flag"], scene_of="campaign4 " + it["c4_key"],
                   c4_key=it["c4_key"], dxdy_equal_c4=True, provenance=prov,
                   campaign_variant="displaced-scene replicate (campaign 8)")
    arrs.update(
        meta_json=np.array(json.dumps(meta_ep)), perturb_mm=np.array(it["perturb_mm"]),
        perturb_um=np.array(it["perturb_um"]), perturb_level=np.array(it["perturb_level"]),
        perturb_obj_names=np.array(names, dtype=str), perturb_obj_index=np.array([o["obj_index"] for o in objs]),
        perturb_qpos_adr=np.array([o["qadr"] for o in objs]), perturb_theta=p["theta"], perturb_dxdy=p["dxdy"],
        perturb_redraws=p["redraws"], perturb_excess_final=p["excess_final"], perturb_env_excess=p["env_excess"],
        perturb_violation=p["violation"], perturb_flag=np.array(p["flag"]),
        perturb_pos_before=p["pos_before"], perturb_pos_after=p["pos_after"], perturb_pos_first_obs=p["pos_first_obs"],
        perturb_quat_before=p["quat_before"], perturb_quat_after=p["quat_after"],
        perturb_quat_first_obs=p["quat_first_obs"], sim_state_init_file=p["state_in"],
        first_img_agentview=scorer.first_img, first_img_wrist=scorer.first_wrist)
    tmp = out_path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **arrs)
    os.replace(tmp, out_path)
    rb = p["pos_after"] - p["pos_before"]
    objrecs = [dict(name=nm, obj_index=o["obj_index"], dx=float(p["dxdy"][i, 0]), dy=float(p["dxdy"][i, 1]),
                    redraws=int(p["redraws"][i]),
                    pos_before=p["pos_before"][i].tolist(), pos_after=p["pos_after"][i].tolist(),
                    pos_first_obs=p["pos_first_obs"][i].tolist(),
                    readback_err_m=float(np.abs(rb[i] - np.array([p["dxdy"][i, 0], p["dxdy"][i, 1], 0.0])).max()),
                    excess_final_m=float(p["excess_final"][i]), violation=bool(p["violation"][i]))
               for i, (nm, o) in enumerate(zip(names, objs))]
    info.update(**prov, perturb_flag=p["flag"], perturb_redraws_total=int(p["redraws"].sum()), perturb_n_objects=len(objs),
                perturb_skipped=skipped, perturb_objects=objrecs, c4_key=it["c4_key"], dxdy_equal_c4=True,
                file_bytes=out_path.stat().st_size)
    return info


def cmd_worker(args):
    camp = Path(args.campaign)
    meta = json.load(open(camp / "meta.json"))
    assert meta["preset"] in PRESETS, meta["preset"]
    _PLAN_BY_FILE.update({RN.ep_filename(x["key"]): x for x in RN.read_jsonl(camp / "plan.jsonl")})
    RN.EnvRecorder = RepEnvRecorder
    RN.ScorerRecorder = PB.FirstImageScorerRecorder
    RN.run_one = run_one
    RN.software_info = software_info
    RN.Queue = RetryQueue
    print(f"[{time.strftime('%H:%M:%S')}] rollout_perturb_rep: preset {meta['preset']}, {LEVEL_UM / 1000:g} mm, "
          f"seeds {meta['seeds']}", flush=True)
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
