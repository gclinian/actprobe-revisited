"""[exp-C9P] Campaign-9 scene definition, shared by the sampler (scripts/c9_sample_scenes.py), the distribution check
and the rollout module (aprollout.c9_rollout). Pure functions on a LIBERO env (ControlEnv or OffScreenRenderEnv);
nothing here imports a renderer.

A campaign-9 SCENE = (flattened MuJoCo state, fixture poses), both produced by ONE seeded hard reset of a fresh LIBERO
problem env with robosuite's default robot initialisation noise:
    env = ControlEnv(bddl, initialization_noise="default", no renderer)     # fresh env per scene, see below
    np.random.seed(scene_seed); env.reset()
    state    = env.get_sim_state()          # [time, qpos, qvel], time 0, qvel 0 (no physics step after the placement)
    fixtures = model.body_pos / body_quat of every fixture root body (LIBERO samples them in the same reset)
scene_seed = crc32(f"c9scene|{task_name}|{split}|{index}") % 2**31.
Fresh env per scene: LIBERO appends one property sampler (open/close, turn-on/off) per hard reset and all of them draw
from np.random before the placement sampler, so on a reused env the scene would depend on the env's reset history
(verified 2026-11-21 on KITCHEN_SCENE4: max |state difference| 0.033 between reset index 1 and 6 with the same seed).
Tasks whose env has no property sampler are history-independent (verified per task by the sampler) and reuse one env.

At rollout time the scene is installed by `install_scene`: after the episode's env.reset() the recorded fixture poses
are written to model.body_pos / body_quat (exactly what LIBERO's _reset_internal does with its own draw), then LIBERO's
unchanged set_init_state(state) sets qpos / qvel (robot joints included) and calls forward. Everything a reset samples
is thereby overwritten, so the episode's scene does not depend on the reset seed or on the env history (tested in
scripts/c9_tests.py).
"""
from __future__ import annotations

import math
import zlib

import numpy as np

DUMMY = [0.0] * 6 + [-1.0]
SPLITS = {"train": 500, "test": 100, "reserve": 500}  # reserve: distribution check / spares, NOT in the plan
SPLIT_ORDER = ["train", "test", "reserve"]  # row order in the states file
INIT_OFFSET = {"train": 10000, "test": 20000, "reserve": 30000}  # plan field `init` = offset + index (never 0..49)
INIT_NOISE = "default"  # robosuite {"magnitude": 0.02, "type": "gaussian"} on the 7 arm joints
SETTLE = 10  # dummy steps before the first policy observation (vlafd.rollout.run_episode)
T_REST = 50  # env step used as the rest pose in the diagnostics (as results/review_controls C4)


def scene_seed(task_name: str, split: str, index: int) -> int:
    return zlib.crc32(f"c9scene|{task_name}|{split}|{index}".encode()) % (2 ** 31)


def scene_init(split: str, index: int) -> int:
    return INIT_OFFSET[split] + index


def split_of_init(init: int) -> tuple[str, int]:
    for s, off in INIT_OFFSET.items():
        if off <= init < off + 10000:
            return s, init - off
    raise ValueError(init)


def inner(env):
    """the LIBERO problem instance (ControlEnv.env); accepts the problem instance itself too."""
    return env.env if hasattr(env, "env") and hasattr(env.env, "sim") else env


def fixture_info(env) -> dict:
    e = inner(env)
    m = e.sim.model
    names = sorted(e.fixtures_dict.keys())
    bids = [m.body_name2id(e.fixtures_dict[k].root_body) for k in names]
    return dict(names=names, bids=bids,
                pos=np.array([m.body_pos[b] for b in bids], np.float64).reshape(-1, 3),
                quat=np.array([m.body_quat[b] for b in bids], np.float64).reshape(-1, 4))


def has_property_samplers(env) -> bool:
    return len(inner(env).object_property_initializers) > 0


def sample_scene(env, seed: int) -> dict:
    """one seeded hard reset of `env`; returns state + fixture poses + model body poses."""
    np.random.seed(seed)
    env.reset()
    e = inner(env)
    m = e.sim.model
    fx = fixture_info(env)
    return dict(state=np.asarray(env.get_sim_state(), np.float64).copy(), fixture_names=fx["names"],
                fixture_pos=fx["pos"], fixture_quat=fx["quat"],
                model_body_pos=np.array(m.body_pos, np.float64), model_body_quat=np.array(m.body_quat, np.float64))


def impose_fixtures(env, names, pos, quat):
    """write recorded fixture poses into the model (same operation as LIBERO's _reset_internal for fixtures)."""
    e = inner(env)
    m = e.sim.model
    cur = sorted(e.fixtures_dict.keys())
    assert list(cur) == list(names), (cur, list(names))
    for k, n in enumerate(names):
        b = m.body_name2id(e.fixtures_dict[n].root_body)
        m.body_pos[b] = np.asarray(pos[k], np.float64)
        m.body_quat[b] = np.asarray(quat[k], np.float64)
    e.sim.forward()


def install_scene(env, state, fx_names, fx_pos, fx_quat):
    """after env.reset(): fixtures, then LIBERO's set_init_state. Returns the observation of set_init_state."""
    impose_fixtures(env, fx_names, fx_pos, fx_quat)
    return env.set_init_state(np.asarray(state, np.float64))


# ------------------------------------------------------------------ poses / diagnostics
def yaw_of(q) -> float:
    w, x, y, z = q
    return math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))


def object_layout(env):
    """movable objects (free joint on a root body under the world), as aprollout.rollout_perturb.movable_objects,
    plus non-robot hinge / slide joints (articulated objects / fixtures)."""
    import mujoco
    from vlafd import rollout as R
    from aprollout import rollout_perturb as RP
    e = inner(env)

    class _W:  # SceneTracker wants env.env
        pass

    w = _W(); w.env = e
    tr = R.SceneTracker(w)
    m = e.sim.model._model
    objs, skipped = RP.movable_objects(m, tr)
    art = []
    for j in range(m.njnt):
        jn = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_JOINT, j) or f"joint{j}"
        if m.jnt_type[j] in (mujoco.mjtJoint.mjJNT_HINGE, mujoco.mjtJoint.mjJNT_SLIDE) and \
                not jn.startswith(("robot0_", "gripper0_", "mount0_")):
            art.append(dict(name=jn, qadr=int(m.jnt_qposadr[j])))
    robot = [dict(name=f"robot0_joint{i}", qadr=int(m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT,
                                                                                    f"robot0_joint{i}")]))
             for i in range(1, 8)]
    return dict(objects=objs, skipped=skipped, articulated=art, robot=robot, nq=int(m.nq), nv=int(m.nv),
                tracker_objects=list(tr.objects))


def poses_from_state(state, layout) -> dict:
    q = np.asarray(state, np.float64)[1:1 + layout["nq"]]
    xyz = np.array([q[o["qadr"]:o["qadr"] + 3] for o in layout["objects"]]).reshape(-1, 3)
    quat = np.array([q[o["qadr"] + 3:o["qadr"] + 7] for o in layout["objects"]]).reshape(-1, 4)
    yaw = np.array([yaw_of(qq) for qq in quat])
    art = np.array([q[a["qadr"]] for a in layout["articulated"]])
    rob = np.array([q[r["qadr"]] for r in layout["robot"]])
    return dict(xyz=xyz, quat=quat, yaw=yaw, art=art, robot=rob)


def penetration(env, layout) -> np.ndarray:
    """per movable object: deepest penetration max(0, -dist) over contacts with OTHER top-level bodies, in the env's
    current data (after a forward)."""
    from aprollout import rollout_perturb as RP
    e = inner(env)
    m, d = e.sim.model._model, e.sim.data._data
    top = RP.top_bodies(m)
    geom_top = top[np.asarray(m.geom_bodyid)]
    pd = RP.pair_depths(m, d, geom_top)
    return np.array([max([v for k, v in pd.items() if int(top[o["bid"]]) in k] + [0.0]) for o in layout["objects"]])


def settle_diag(env, layout, n_steps: int = T_REST) -> dict:
    """dummy steps from the current (just installed) state; object free-joint xyz after env step SETTLE (first policy
    observation) and after env step n_steps (rest)."""
    e = inner(env)
    xyz = {}
    for t in range(1, n_steps + 1):
        env.step(DUMMY)
        if t in (SETTLE, n_steps):
            q = np.array(e.sim.data.qpos, np.float64)
            xyz[t] = np.array([q[o["qadr"]:o["qadr"] + 3] for o in layout["objects"]]).reshape(-1, 3)
    return dict(xyz_first_obs=xyz[SETTLE], xyz_rest=xyz[n_steps])
