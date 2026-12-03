"""Campaign 4 ("scene sensitivity", [exp-S]): designed horizontal displacement of every movable object.

Every episode is the campaign-1 noise-seed-0 episode of its LIBERO-10 scene (same reset seed = reset seed of noise
seed 0, same reset index = init % 10 + 1, same noise seed 0, same fixtures, same worker / env handling) EXCEPT that
the init state handed to LIBERO's set_init_state has the x, y qpos of every movable object's free joint shifted by
exactly delta in an independent random direction:
    (dx, dy) = delta * (cos th, sin th),  th ~ U[0, 2 pi) from np.random.default_rng([task_id, init, level, obj_index])
(obj_index = index in SceneTracker.objects = sorted LIBERO objects_dict keys; fixtures and the robot are never moved;
z, orientation and velocities unchanged). LIBERO's own set_init_state (set_state -> forward -> check_success ->
_post_process -> _update_observables) is then called ONCE with the displaced state, and the 10 settle steps of
vlafd.rollout.run_episode run unchanged. With delta = 0 the displaced state is bit-identical to the original one.

Penetration rule: on a SCRATCH MjData (mj_copyData of the env's data, so the env's own data / warm start / RNG are
never touched) the unperturbed state is forwarded and, per pair (object, other top-level body), the deepest
penetration depth = max(0, -min contact dist) is taken as baseline. Objects are displaced one after the other (in
obj_index order, earlier objects already displaced); a draw is rejected if any pair involving the object is deeper than
its baseline by more than TOL_M = 1e-4 m. Up to MAX_REDRAWS = 20 redraws (21 draws in total, from the same
generator); if all are rejected the last one is kept and the episode gets perturb_flag = True. The final full
configuration is re-checked (perturb_violation per object) and the same depth excess is read back from the env's own
contacts right after set_init_state.

Reuse: the worker IS aprollout.rollout_nominal.cmd_worker (queue, env creation, reset seed / reset index handling,
recorders, run_one, npz layout); this module only swaps in subclasses of EnvRecorder / ScorerRecorder and wraps
run_one (which adds the perturbation arrays to the npz written by rollout_nominal.run_one and fixes the key in
meta_json). rollout_nominal.py itself is not modified.

Usage:
  python -m aprollout.rollout_perturb plan   --campaign data/smolvla_nominal/campaign4 --preset perturb_l10
  python -m aprollout.rollout_perturb worker --campaign data/smolvla_nominal/campaign4 --worker w0 --launch <id>
"""
from __future__ import annotations

import argparse
import io
import json
import math
import os
import socket
import time
from pathlib import Path

import mujoco
import numpy as np

from aprollout import nominal_specs as NS
from aprollout import rollout_nominal as RN

LEVELS_UM = [0, 100, 10000, 1000, 3000]  # plan order; level index = position in this list (lead 17:30: delta 0 added
# as level 0 = re-run of the unperturbed scene through the same hook path; order 0, 0.1, 10, 1, 3 mm)
# NOTE: the validation presets below were run (17:10-17:21) with the earlier mapping 0: 1 mm, 1: 10 mm, 2: 0.1 mm
# and are kept unchanged, so their theta draws are NOT those of the campaign episodes of the same scene.
DRY_LEVEL = 99  # validation-only delta = 0 level (not part of any campaign plan)
TOL_M = 1e-4
MAX_REDRAWS = 20
SCENE_SEED = 0  # noise seed AND reset-seed source of the replicated episode (campaign 1, noise seed 0)
BENCH = "libero_10"
VAL_SCENES = [(8, [0, 2]), (4, [0, 1])]  # KITCHEN_SCENE8 moka pots; LIVING_ROOM_SCENE5 mugs / plates
PRESETS = ["perturb_l10", "perturb_validate", "perturb_validate_rerun"]


def perturb_key(task: str, init: int, um: int) -> str:
    return f"{RN.episode_key(task, SCENE_SEED, init)}|pert{um}um"


# ------------------------------------------------------------------ plan
def _groups(preset):
    """list of (level_index, delta_um, task_id, [inits]) in plan order; each group = one work unit."""
    if preset == "perturb_l10":
        return [(li, um, tid, list(range(b0, b0 + RN.UNIT)))
                for li, um in enumerate(LEVELS_UM) for b0 in range(0, RN.N_INIT, RN.UNIT) for tid in range(10)]
    if preset == "perturb_validate":
        g = [(lv, um, tid, inits) for lv, um in [(DRY_LEVEL, 0), (0, 1000), (1, 10000)] for tid, inits in VAL_SCENES]
        return g + [(2, 100, 8, [0])]
    if preset == "perturb_validate_rerun":
        return [(0, 1000, 8, [0]), (1, 10000, 4, [1])]
    raise ValueError(preset)


def build_plan(preset):
    specs = NS.all_specs()[BENCH]
    items, units = [], []
    for lv, um, tid, inits in _groups(preset):
        sp = specs[tid]
        u = dict(unit=len(units), bench=BENCH, task_id=tid, task=sp["task"], seed=SCENE_SEED, inits=list(inits),
                 keys=[], perturb_um=um, perturb_level=lv)
        for init in inits:
            k = perturb_key(sp["task"], init, um)
            items.append(dict(idx=len(items), key=k, unit=u["unit"], bench=BENCH, task_id=tid, task=sp["task"],
                              seed=SCENE_SEED, init=init, reset_seed_from_seed=SCENE_SEED,
                              reset_index=init % RN.UNIT + 1, perturb_um=um, perturb_mm=um / 1000.0,
                              perturb_level=lv))
            u["keys"].append(k)
        units.append(u)
    return items, units


def software_info() -> dict:
    sw = _ORIG_SOFTWARE_INFO()
    p = Path(__file__).resolve()
    sw["src_md5"][str(p.relative_to(RN.RUN_DIR))] = RN.md5(p)
    return sw


_ORIG_SOFTWARE_INFO = RN.software_info


def cmd_plan(args):
    camp = Path(args.campaign)
    camp.mkdir(parents=True, exist_ok=True)
    items, units = build_plan(args.preset)
    sw = software_info()
    meta = dict(preset=args.preset, created=time.strftime("%Y-%m-%d %H:%M:%S"), host=socket.gethostname(),
                policy=RN.POLICY, hf_repo="lerobot/smolvla_libero", replan=RN.REPLAN, n_alt_max=RN.N_ALT_MAX,
                n_samples=RN.N_SAMPLES, record_attn=RN.RECORD_ATTN, settle_steps=RN.SETTLE, camera=RN.CAMERA,
                row_layout=RN.ROW_LAYOUT, max_steps=NS.MAX_STEPS, order=[BENCH], seeds=[SCENE_SEED],
                n_init=RN.N_INIT, unit_size=RN.UNIT, n_episodes=len(items), n_units=len(units),
                noise_seed="crc32(f'{seed}|{init}|{task}') % 2**31 (= vlafd.rollout), seed = 0",
                reset_seed_from_seed=SCENE_SEED,
                reset_seed=(f"np.random.seed(crc32(f'reset|{SCENE_SEED}|{{init}}|{{task}}') % 2**31) right before "
                            f"env.reset() (= campaign-1 noise-seed-0 episode: same scene)"),
                reset_index="plan field reset_index = init % 10 + 1 (same rule as topup_l10 / campaign 1 libero_10)",
                perturb=dict(
                    levels_um_in_plan_order=LEVELS_UM if args.preset == "perturb_l10" else None,
                    level_index="position in levels_um_in_plan_order (0: 0 mm, 1: 0.1 mm, 2: 10 mm, 3: 1 mm, 4: 3 mm); "
                                "validation presets: 0: 1 mm, 1: 10 mm, 2: 0.1 mm; "
                                f"{DRY_LEVEL} = validation-only delta 0",
                    rule="after env.reset(), the init state's free-joint qpos x, y of every movable object "
                         "(SceneTracker.objects, root body with a free joint) += delta*(cos th, sin th); z, quat, qvel "
                         "unchanged; then LIBERO set_init_state ONCE with that state; settle steps unchanged",
                    rng="th = np.random.default_rng([task_id, init, level_index, obj_index]).uniform(0, 2*pi), "
                        "redraws = next draws of the same generator",
                    penetration=f"reject a draw if any (object, other top-level body) pair is deeper than in the "
                                f"unperturbed state by > {TOL_M} m (depth = max(0, -min contact dist), scratch "
                                f"MjData after mj_forward); up to {MAX_REDRAWS} redraws, then keep the last draw and "
                                f"set perturb_flag",
                    tol_m=TOL_M, max_redraws=MAX_REDRAWS),
                software=sw, sw_id=RN.sw_id(sw))
    plan_lines = [json.dumps(x) for x in items]
    if (camp / "plan.jsonl").exists():
        old = (camp / "plan.jsonl").read_text().splitlines()
        assert old == plan_lines, "existing plan.jsonl differs from the generated plan -- refusing to overwrite"
        old_meta = json.load(open(camp / "meta.json"))
        for k in ["replan", "n_alt_max", "n_samples", "record_attn", "row_layout", "max_steps", "camera", "perturb"]:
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


# ------------------------------------------------------------------ perturbation
def top_bodies(m) -> np.ndarray:
    """body id -> its top-level ancestor (child of the world body; 0 for the world body itself)."""
    top = np.arange(m.nbody)
    for b in range(m.nbody):
        bb = b
        while bb != 0 and m.body_parentid[bb] != 0:
            bb = int(m.body_parentid[bb])
        top[b] = bb
    return top


def pair_depths(m, d, geom_top) -> dict:
    """{(top_a, top_b): deepest penetration max(0, -dist)} over all contacts between different top-level bodies."""
    out = {}
    n = int(d.ncon)
    if n == 0:
        return out
    g1 = geom_top[np.asarray(d.contact.geom1[:n])]
    g2 = geom_top[np.asarray(d.contact.geom2[:n])]
    dist = np.asarray(d.contact.dist[:n], np.float64)
    for a, b, di in zip(g1, g2, dist):
        if a == b:
            continue
        k = (int(min(a, b)), int(max(a, b)))
        dep = max(0.0, -float(di))
        if dep > out.get(k, -1.0):
            out[k] = dep
    return out


def excess(base: dict, new: dict, grp: int) -> float:
    """max over pairs involving top-level body grp of (depth now - depth in the unperturbed state)."""
    e = 0.0
    for k, v in new.items():
        if grp in k:
            e = max(e, v - base.get(k, 0.0))
    return e


def movable_objects(m, tracker) -> tuple[list[dict], list[dict]]:
    """Objects (SceneTracker.objects order) whose root body carries exactly one free joint and hangs off the world."""
    objs, skipped = [], []
    for k, o in enumerate(tracker.objects):
        bid = tracker.obj_bid.get(o)
        if bid is None:
            skipped.append(dict(name=o, why="no root body")); continue
        fj = []
        for j in range(m.njnt):
            if m.jnt_type[j] != mujoco.mjtJoint.mjJNT_FREE:
                continue
            bb = int(m.jnt_bodyid[j])
            while bb != 0 and bb != bid:
                bb = int(m.body_parentid[bb])
            if bb == bid:
                fj.append(j)
        if len(fj) != 1 or int(m.jnt_bodyid[fj[0]]) != bid or int(m.body_parentid[bid]) != 0:
            skipped.append(dict(name=o, why=f"free joints {fj} (need exactly one, on the root body, parent world)"))
            continue
        j = fj[0]
        objs.append(dict(name=o, obj_index=k, bid=int(bid), joint=mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_JOINT, j),
                         qadr=int(m.jnt_qposadr[j])))
    return objs, skipped


def compute_perturbation(m, d_env, state: np.ndarray, objs: list[dict], delta_m: float, seed_prefix: list[int]):
    """Returns (displaced flat state, record). Works on a scratch copy of the env's MjData only."""
    nq, nv = m.nq, m.nv
    assert state.shape == (1 + nq + nv,), (state.shape, nq, nv)
    dd = mujoco.MjData(m)
    mujoco.mj_copyData(dd, m, d_env)
    geom_top = top_bodies(m)[np.asarray(m.geom_bodyid)]
    top = top_bodies(m)
    q0 = state[1:1 + nq].copy()

    def fwd(q):
        dd.time = state[0]
        dd.qpos[:] = q
        dd.qvel[:] = state[1 + nq:]
        mujoco.mj_forward(m, dd)
        return pair_depths(m, dd, geom_top)

    base = fwd(q0)
    bids = [o["bid"] for o in objs]
    pos_before = np.array(dd.xpos[bids], np.float64).reshape(-1, 3)
    quat_before = np.array(dd.xquat[bids], np.float64).reshape(-1, 4)
    q = q0.copy()
    n = len(objs)
    theta = np.zeros(n); dxdy = np.zeros((n, 2)); redraws = np.zeros(n, np.int64); exc_acc = np.zeros(n)
    for i, o in enumerate(objs):
        rng = np.random.default_rng(list(seed_prefix) + [o["obj_index"]])
        a = o["qadr"]
        for attempt in range(1 + MAX_REDRAWS):
            th = float(rng.uniform(0.0, 2.0 * math.pi))
            dx, dy = delta_m * math.cos(th), delta_m * math.sin(th)
            q[a] = q0[a] + dx
            q[a + 1] = q0[a + 1] + dy
            e = excess(base, fwd(q), int(top[o["bid"]]))
            if e <= TOL_M:
                break
        theta[i], dxdy[i], redraws[i], exc_acc[i] = th, (dx, dy), attempt, e
    final = fwd(q)
    exc_final = np.array([excess(base, final, int(top[o["bid"]])) for o in objs])
    viol = exc_final > TOL_M
    new_state = state.copy()
    new_state[1:1 + nq] = q
    rec = dict(theta=theta, dxdy=dxdy, redraws=redraws, excess_at_accept=exc_acc, excess_final=exc_final,
               violation=viol, flag=bool(viol.any() or (exc_acc > TOL_M).any()), pos_before=pos_before,
               quat_before=quat_before, base_pairs=base, top=top, geom_top=geom_top)
    return new_state, rec


class PerturbEnvRecorder(RN.EnvRecorder):
    """EnvRecorder + the displacement in set_init_state + object poses at the first policy observation."""

    def __init__(self, env):
        super().__init__(env)
        self.pending = None  # set by run_one before every episode: dict(delta_m, seed_prefix, objs)
        self.prec = None

    def begin(self, reset_seed, obj_bids):
        super().begin(reset_seed, obj_bids)
        self.prec = None

    def set_init_state(self, init_state):
        cfg = self.pending
        if cfg is None:
            return super().set_init_state(init_state)
        inner = self._inner()
        m, d = inner.sim.model._model, inner.sim.data._data
        state = np.array(init_state, np.float64)  # copy; the init-state array of the file is never modified
        new_state, rec = compute_perturbation(m, d, state, cfg["objs"], cfg["delta_m"], cfg["seed_prefix"])
        obs = super().set_init_state(new_state)  # LIBERO set_init_state, once, + state_after_init record
        bids = [o["bid"] for o in cfg["objs"]]
        rec["pos_after"] = np.array(d.xpos[bids], np.float64).reshape(-1, 3)
        rec["quat_after"] = np.array(d.xquat[bids], np.float64).reshape(-1, 4)
        envp = pair_depths(m, d, rec["geom_top"])  # read only (contacts of the env's own forward)
        rec["env_excess"] = np.array([excess(rec["base_pairs"], envp, int(rec["top"][b])) for b in bids])
        rec["state_in"] = state
        rec["state_displaced"] = new_state
        self.prec = rec
        return obs

    def step(self, action):
        ret = super().step(action)
        if self.prec is not None and self.ep is not None and len(self.ep["steps"]) == RN.SETTLE:
            d = self._inner().sim.data._data
            bids = [o["bid"] for o in self.pending["objs"]]
            self.prec["pos_first_obs"] = np.array(d.xpos[bids], np.float64).reshape(-1, 3)
            self.prec["quat_first_obs"] = np.array(d.xquat[bids], np.float64).reshape(-1, 4)
        return ret


class FirstImageScorerRecorder(RN.ScorerRecorder):
    """ScorerRecorder + a copy of the two camera images of the episode's first policy call (as fed to the policy)."""

    def __call__(self, img, wrist, state, requested, alternatives, gen):
        if not self.calls:
            self.first_img = np.array(img, np.uint8, copy=True)
            self.first_wrist = np.array(wrist, np.uint8, copy=True)
        return super().__call__(img, wrist, state, requested, alternatives, gen)


_PLAN_BY_FILE: dict = {}
_PROC = dict(n_episodes=0, start_time=time.time(), start_str=time.strftime("%Y-%m-%d %H:%M:%S"), env_id=None,
             n_on_env=0)
_ORIG_RUN_ONE = RN.run_one


def run_one(envr, tracker, scorer, spec, init_states, seed, init, out_path: Path, reset_from=None, reset_index=None):
    it = _PLAN_BY_FILE[out_path.name]
    # provenance for explaining re-run differences later (counted at entry, so crashed episodes count too)
    if _PROC["env_id"] != id(envr._env):
        _PROC["env_id"], _PROC["n_on_env"] = id(envr._env), 0
    prov = dict(host=socket.gethostname(), proc_pid=os.getpid(), proc_start_time=_PROC["start_time"],
                proc_start=_PROC["start_str"], proc_episode_index=_PROC["n_episodes"],
                env_episode_index=_PROC["n_on_env"], cuda_visible_devices=os.environ.get("CUDA_VISIBLE_DEVICES"),
                egl_device=os.environ.get("MUJOCO_EGL_DEVICE_ID"), gpu_name=_gpu_info()[0], gpu_uuid=_gpu_info()[1])
    _PROC["n_episodes"] += 1; _PROC["n_on_env"] += 1
    assert (it["task"], it["init"], it["seed"], it["reset_seed_from_seed"], it["reset_index"]) == \
           (spec["task"], init, seed, reset_from, reset_index) and seed == SCENE_SEED and reset_from == SCENE_SEED, it
    m = envr._inner().sim.model._model
    objs, skipped = movable_objects(m, tracker)
    delta_m = it["perturb_um"] * 1e-6
    envr.pending = dict(delta_m=delta_m, seed_prefix=[int(it["task_id"]), int(init), int(it["perturb_level"])],
                        objs=objs)
    scorer.first_img = scorer.first_wrist = None
    try:
        info = _ORIG_RUN_ONE(envr, tracker, scorer, spec, init_states, seed, init, out_path, reset_from=reset_from,
                             reset_index=reset_index)
    finally:
        envr.pending_done, envr.pending = envr.pending, None
    p = envr.prec
    assert p is not None and "pos_first_obs" in p, "perturbation hook did not run"
    assert np.array_equal(p["state_displaced"], envr.ep["state_after_init"]), "env state after init != displaced state"
    assert scorer.first_img is not None
    names = [o["name"] for o in objs]
    with np.load(out_path, allow_pickle=False) as z:
        arrs = {k: z[k] for k in z.files}
    meta_ep = json.loads(str(arrs["meta_json"]))
    assert meta_ep["key"] == RN.episode_key(spec["task"], seed, init)
    meta_ep.update(key=it["key"], perturb_um=it["perturb_um"], perturb_mm=it["perturb_mm"],
                   perturb_level=it["perturb_level"], perturb_tol_m=TOL_M, perturb_max_redraws=MAX_REDRAWS,
                   perturb_rng="default_rng([task_id, init, level, obj_index])", perturb_objects=names,
                   perturb_skipped=skipped, perturb_flag=p["flag"],
                   scene_of="campaign1 " + RN.episode_key(spec["task"], seed, init), provenance=prov)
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
                perturb_skipped=skipped, perturb_objects=objrecs, file_bytes=out_path.stat().st_size)
    return info


def _gpu_info():
    try:
        import torch
        pr = torch.cuda.get_device_properties(0)
        return pr.name, str(pr.uuid)
    except Exception:
        return None, None


def cmd_worker(args):
    camp = Path(args.campaign)
    meta = json.load(open(camp / "meta.json"))
    assert meta["preset"] in PRESETS, meta["preset"]
    _PLAN_BY_FILE.update({RN.ep_filename(x["key"]): x for x in RN.read_jsonl(camp / "plan.jsonl")})
    # swap in the perturbation pieces; everything else is rollout_nominal.cmd_worker unchanged
    RN.EnvRecorder = PerturbEnvRecorder
    RN.ScorerRecorder = FirstImageScorerRecorder
    RN.run_one = run_one
    RN.software_info = software_info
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
