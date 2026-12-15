"""Restore the camera images the policy received at each policy call, from the recorded simulator states.

The SmolVLA rollouts of parts 1-3 (audit/src/aprollout/rollout_nominal.py around audit/src/vlafd/rollout.py) stored
the full simulator state after every environment step but no images. This module rebuilds the episode's own LIBERO
scene and reproduces, for policy calls 0..n-1 (n = min(n_calls, 25)), the two 256 x 256 RGB images (agent view and
wrist camera) exactly as the rollout handed them to the policy (rotated by 180 degrees: obs[::-1, ::-1]).

What the policy observed (established in docs/experiments/01_rendering/pilot.md):
  * The observation used at call i is the one returned by env.step(action[call_t[i] - 1]) (call 0: by the 10th and
    last settle step). robosuite samples its observables (proprioception AND cameras) inside env.step at a sub-step
    fixed by its observable timers, not after the last sub-step, so the observed scene lies BETWEEN the recorded
    states sim_state[call_t - 2] and sim_state[call_t - 1]; it is none of the recorded states.
  * Writing the recorded state sim_state[call_t - 1] into the simulator and rendering would therefore show the robot
    up to about 1 mm away from where the policy saw it.

Method (guarded replay): rebuild the environment as the rollout did (same LIBERO env class, camera size, env.reset(),
the episode's logged fixture / body poses written into the model, env.set_init_state with the logged state after
set_init_state, the 10 settle steps), then call env.step with the recorded actions. Every piece of hidden state that
is not in the simulator state (observable sampling timers, the gripper's integrated command, the controller, the
object-state trackers such as the stove flame) evolves as in the rollout because the same env.step calls are made.
Before every step the simulator state is compared with the recorded state (sim_state_settled before step 0, else
sim_state[t - 1]); if qpos differs by more than DRIFT_TOL the recorded state is written into the simulator
("anchoring"), so the replay can never drift away from the recording. NOTE: anchoring keeps the proprioception
right but NOT the images: the recorded states are float32, and an anchored step starts from a rounded state, which
shifts contact-rich scenes visibly (up to tens of grey levels). The replay is bit-exact (0 anchors, qpos within the
float32 rounding of the record) on the rollout host; on hosts with different CPU floating-point behaviour it can
drift in contact-rich episodes. render_frames.py therefore refuses every episode with n_anchored > 0. anchor="always" anchors before every step
(then the float32 rounding of the recorded states enters every step). Cameras are rendered only at the steps whose
observation a requested policy call used.

Use:
    from comp.render import EpisodeRenderer, write_libero_config
    write_libero_config()                 # once per process, before LIBERO is imported
    r = EpisodeRenderer(bddl_rel)         # one per task (bddl path relative to the LIBERO-CF bddl root)
    out = r.render_episode(np.load(path)) # dict(agent, wrist, call_idx, call_t, obs_state, diag)
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np

N_CALLS_MAX = 25      # calls 0..24 (cutoff c = 25 of the pre-registration)
SIZE = 256            # camera resolution of the rollouts (meta: camera 256)
SETTLE = 10           # settle steps with the dummy action before call 0 (vlafd.rollout.run_episode)
DUMMY = [0.0] * 6 + [-1.0]
DRIFT_TOL = 1e-5      # re-anchor the replay to the recorded state when qpos differs by more than this (rad or m)
CAMERAS = ("agentview", "robot0_eye_in_hand")  # obs keys <cam>_image; agent view = image, wrist = image2


# ------------------------------------------------------------------ paths and episode lists
def audit_root() -> Path:
    return Path(os.environ["ACTPROBE_AUDIT_ROOT"])


def comp_work() -> Path:
    return Path(os.environ["COMP_WORK"])


def libero_cf_root() -> Path:
    return audit_root() / "third_party/VLA-CF/libero/libero"


def write_libero_config():
    """LIBERO reads its paths from $LIBERO_CONFIG_PATH/config.yaml (set by complementarity/env.sh to a directory
    inside COMP_WORK). Same content as vlafd.rollout.write_libero_config, except that the (unused) datasets path
    points into COMP_WORK. Must run before libero is imported."""
    cfg_dir = Path(os.environ["LIBERO_CONFIG_PATH"])
    assert str(cfg_dir).startswith(str(comp_work())), "LIBERO_CONFIG_PATH must be inside COMP_WORK"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    root = libero_cf_root()
    text = (f"benchmark_root: {root}\nbddl_files: {root / 'bddl_files'}\ninit_states: {root / 'init_files'}\n"
            f"datasets: {comp_work() / 'cache/libero_datasets'}\nassets: {root / 'assets'}\n")
    p = cfg_dir / "config.yaml"
    if not p.exists() or p.read_text() != text:
        tmp = p.with_name(f"config.yaml.tmp{os.getpid()}")
        tmp.write_text(text)
        os.replace(tmp, p)


def episode_stem(key: str) -> str:
    """File stem of an episode (same rule as aprollout.rollout_nominal.ep_filename, without .npz)."""
    return key.replace("/", "__").replace("|", "__")


def l10_episodes() -> list[dict]:
    """The 3,000 LIBERO-10 episodes (rows of results/rep/episodes.csv) with the path of their episode file.
    Sorted by task, init, seed."""
    import csv

    rows = list(csv.DictReader(open(audit_root() / "results/rep/episodes.csv")))
    files = {}
    for camp in ("campaign1_valid", "campaign2_valid"):
        for line in open(audit_root() / "data/smolvla_nominal" / camp / "episodes.jsonl"):
            line = line.strip()
            if line:
                r = json.loads(line)
                if r.get("bench") == "libero_10":
                    files[r["key"]] = (camp, r["file"])
    out = []
    for r in rows:
        camp, f = files[r["key"]]
        assert camp == f"campaign{r['campaign']}_valid", (r["key"], camp, r["campaign"])
        path = audit_root() / "data/smolvla_nominal" / camp / f
        out.append(dict(key=r["key"], task=r["task"], task_id=int(r["task_id"]), init=int(r["init"]),
                        seed=int(r["seed"]), success=int(r["success"]), n_calls=int(r["n_calls"]),
                        campaign=int(r["campaign"]), path=str(path), stem=Path(f).name[:-4]))
        assert out[-1]["stem"] == episode_stem(r["key"]), (out[-1]["stem"], r["key"])
    out.sort(key=lambda e: (e["task_id"], e["init"], e["seed"]))
    assert len(out) == 3000 and len({e["key"] for e in out}) == 3000, len(out)
    return out


def pilot_episodes() -> list[dict]:
    """Pilot set of W2a: initial states 0-4 of each of the 10 tasks (50 scenes), two episodes per scene: noise seed 1
    (campaign 1; its own seeded fixture placement) and noise seed 2 (campaign 2; fixture placement of seed 0)."""
    return [e for e in l10_episodes() if e["init"] < 5 and e["seed"] in (1, 2)]


def quat2axisangle(quat):
    """Same as vlafd.rollout.quat2axisangle (proprioception given to the policy)."""
    import math

    quat = np.array(quat, dtype=np.float64)
    quat[3] = np.clip(quat[3], -1.0, 1.0)
    den = np.sqrt(1.0 - quat[3] * quat[3])
    if math.isclose(den, 0.0):
        return np.zeros(3)
    return (quat[:3] * 2.0 * math.acos(quat[3])) / den


def policy_state(obs) -> np.ndarray:
    """The 8-d proprioception the rollout gave the policy (vlafd.rollout.run_episode)."""
    return np.concatenate([obs["robot0_eef_pos"], quat2axisangle(obs["robot0_eef_quat"]), obs["robot0_gripper_qpos"]])


def policy_images(obs) -> tuple[np.ndarray, np.ndarray]:
    """Agent-view and wrist images exactly as the rollout handed them to the policy (FLIP on: rotate 180 deg)."""
    img = np.ascontiguousarray(obs["agentview_image"][::-1, ::-1])
    wrist = np.ascontiguousarray(obs["robot0_eye_in_hand_image"][::-1, ::-1])
    return img, wrist


# ------------------------------------------------------------------ environment
def make_env(bddl_rel: str, cameras: bool = True, size: int = SIZE):
    """The rollout's environment: libero OffScreenRenderEnv(bddl, camera_heights=camera_widths=256).
    cameras=False builds the same task without any renderer (CPU only; for state checks)."""
    write_libero_config()
    bddl = str(libero_cf_root() / "bddl_files" / bddl_rel)
    if cameras:
        from libero.libero.envs import OffScreenRenderEnv

        env = OffScreenRenderEnv(bddl_file_name=bddl, camera_heights=size, camera_widths=size)
    else:
        from libero.libero.envs.env_wrapper import ControlEnv

        env = ControlEnv(bddl_file_name=bddl, has_renderer=False, has_offscreen_renderer=False, use_camera_obs=False)
    env.seed(0)
    return env


def body_names(env) -> list[str]:
    m = env.env.sim.model
    return [m.body_id2name(i) or "" for i in range(m.nbody)]


def load_scene(env, z):
    """Hard-reset the env and write the episode's logged body poses (fixture placement of its own reset) into the
    model, then set the logged state after set_init_state, exactly as the rollout did after its seeded env.reset().
    Returns the observation of set_init_state."""
    env.reset()
    m = env.env.sim.model
    names = body_names(env)
    assert names == [str(x) for x in z["body_names"]], "body names differ between logged model and rebuilt env"
    m.body_pos[:] = z["model_body_pos"]
    m.body_quat[:] = z["model_body_quat"]
    return env.set_init_state(np.asarray(z["sim_state_after_init"], np.float64))


class _SensorSwitch:
    """Wraps observable sensors (after every hard reset, which re-installs fresh sensors):
      * camera sensors (<cam>_image) render only while `on` is True (otherwise a black frame that nobody uses);
      * the camera sensors and robot0_eef_pos record the simulator time at which they were evaluated, which tells at
        which physics sub-step of env.step the observation was sampled.
    The observable timers (which decide at which sub-step a sample is taken) are untouched."""

    def __init__(self, env):
        self.env = env
        self.on = True
        self.calls = []  # (observable name, sim time at the moment the sensor was evaluated)
        inner = env.env
        for name, ob in inner._observables.items():
            if not (name.endswith("_image") or name == "robot0_eef_pos"):
                continue
            orig = ob._comp_orig_sensor if getattr(ob._sensor, "_comp_wrapped", False) else ob._sensor
            is_cam = name.endswith("_image")

            def sensor(obs_cache, _orig=orig, _name=name, _cam=is_cam):
                self.calls.append((_name, float(inner.sim.data.time)))
                if _cam and not self.on:
                    return np.zeros((SIZE, SIZE, 3), np.uint8)
                return _orig(obs_cache)

            sensor._comp_wrapped = True
            if hasattr(orig, "__modality__"):
                sensor.__modality__ = orig.__modality__
            ob._comp_orig_sensor = orig
            ob._sensor = sensor

    def substep(self, t_start: float, dt: float) -> int:
        ts = [t for n, t in self.calls if n == "robot0_eef_pos"]
        return int(round((ts[0] - t_start) / dt)) if ts else -1


class EpisodeRenderer:
    """One per task (bddl file). render_episode(z) reproduces the policy inputs of calls 0..n-1 of episode z."""

    def __init__(self, bddl_rel: str, cameras: bool = True):
        self.bddl = bddl_rel
        self.cameras = cameras
        self.env = make_env(bddl_rel, cameras=cameras)
        import mujoco

        self._mj = mujoco
        self._fk_data = None

    @property
    def sim(self):  # a hard reset replaces the MjSim object: always go through the env
        return self.env.env.sim

    def close(self):
        try:
            self.env.close()
        except Exception:
            pass

    # -- forward kinematics of a plain restored state, on a separate MjData (does not disturb the replay)
    def fk(self, x) -> tuple[np.ndarray, np.ndarray]:
        mj = self._mj
        m = self.sim.model._model
        if self._fk_data is None or self._fk_model is not m:
            self._fk_data, self._fk_model = mj.MjData(m), m
            self._eef_sid = mj.mj_name2id(m, mj.mjtObj.mjOBJ_SITE, "gripper0_grip_site")
            robot = self.env.env.robots[0]
            self._grip_adr = np.array(robot._ref_gripper_joint_pos_indexes)
        d = self._fk_data
        x = np.asarray(x, np.float64)
        d.time = x[0]
        d.qpos[:] = x[1:1 + m.nq]
        d.qvel[:] = x[1 + m.nq:1 + m.nq + m.nv]
        mj.mj_forward(m, d)
        return d.site_xpos[self._eef_sid].copy(), d.qpos[self._grip_adr].copy()

    def set_state(self, x):
        self.sim.set_state_from_flattened(np.asarray(x, np.float64))

    def state(self) -> np.ndarray:
        return np.asarray(self.sim.get_state().flatten(), np.float64)

    def render_episode(self, z, n_max: int = N_CALLS_MAX, images: bool = True, anchor: str = "drift",
                       drift_tol: float = DRIFT_TOL) -> dict:
        """Policy inputs of calls 0..n-1 of episode z (a dict or NpzFile of the episode file).

        anchor="drift" (default): replay the recorded actions from the logged state after set_init_state and the
            settle steps; before every step compare the simulator state with the recorded one (qpos, max abs diff)
            and write the recorded state into the simulator only if they differ by more than drift_tol. In the pilot
            the replay never drifted (differences stay at the float32 rounding of the recording), so the images are
            those of an exact re-run of the rollout.
        anchor="always": write the recorded (float32) state before every step (re-simulates one step at a time).
        """
        assert anchor in ("drift", "always"), anchor
        call_t = np.asarray(z["call_t"], int)
        n = min(len(call_t), n_max)
        need = {int(call_t[i]): i for i in range(n)}  # obs after step t-1 is used at the call with call_t == t
        S = np.asarray(z["sim_state"])
        A = np.asarray(z["action"], np.float64)
        settled = np.asarray(z["sim_state_settled"], np.float64)
        cams = images and self.cameras
        agent = np.zeros((n, SIZE, SIZE, 3), np.uint8) if cams else None
        wrist = np.zeros((n, SIZE, SIZE, 3), np.uint8) if cams else None
        obs_state = np.zeros((n, 8), np.float64)
        sample_substep = np.full(n, -1, int)
        track = []  # per step t: max |qpos(simulator before step t) - recorded state before step t| (before anchoring)
        anchored = []

        load_scene(self.env, z)
        sw = _SensorSwitch(self.env)
        dt = float(self.sim.model.opt.timestep)
        # settle: 10 dummy steps from the logged state after set_init_state (as in the rollout; float64 throughout)
        for k in range(SETTLE):
            sw.on = cams and (k == SETTLE - 1) and (0 in need)
            sw.calls.clear()
            t_start = float(self.sim.data.time)
            obs, _, _, _ = self.env.step(DUMMY)
        settle_err = float(np.abs(self.state()[1:] - settled[1:]).max())
        if 0 in need:
            i = need[0]
            obs_state[i] = policy_state(obs)
            if cams:
                agent[i], wrist[i] = policy_images(obs)
            sample_substep[i] = sw.substep(t_start, dt)
        last = int(call_t[n - 1])  # steps 0..last-1 are needed
        nq = self.sim.model.nq
        for t in range(last + 1):
            prev = settled if t == 0 else np.asarray(S[t - 1], np.float64)
            dev = float(np.abs(self.state()[1:1 + nq] - prev[1:1 + nq]).max())
            track.append(dev)
            if t == last:
                break
            if anchor == "always" or dev > drift_tol:
                self.set_state(prev)
                anchored.append(t)
            want = (t + 1) in need
            sw.on = cams and want
            sw.calls.clear()
            t_start = float(self.sim.data.time)
            self.env.env.done = False  # never terminate inside the replay (the rollout stopped on its own rules)
            obs, _, _, _ = self.env.step(A[t].tolist())
            if want:
                i = need[t + 1]
                obs_state[i] = policy_state(obs)
                if cams:
                    agent[i], wrist[i] = policy_images(obs)
                sample_substep[i] = sw.substep(t_start, dt)
        cs = np.asarray(z["call_state"], np.float64)[:n]
        track = np.array(track)
        diag = dict(n=n, anchor=anchor, settle_err=settle_err, n_anchored=len(anchored),
                    first_anchored=anchored[0] if anchored else None,
                    track_qpos_err_max=float(track.max()), track_qpos_err_median=float(np.median(track)),
                    pos_err_max=float(np.abs(obs_state[:, :3] - cs[:, :3]).max()),
                    grip_err_max=float(np.abs(obs_state[:, 6:8] - cs[:, 6:8]).max()),
                    rot_err_max=float(np.abs(obs_state[:, 3:6] - cs[:, 3:6]).max()),
                    sample_substeps=sorted(set(int(s) for s in sample_substep if s >= 0)))
        return dict(agent=agent, wrist=wrist, call_idx=np.arange(n), call_t=call_t[:n], obs_state=obs_state,
                    sample_substep=sample_substep, track=track, diag=diag)
