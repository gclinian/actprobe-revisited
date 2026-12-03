"""Single-process, resumable UVA LIBERO-10 rollout harness ([exp-uva]); record format = wm/rollout_lerobot.py.

UVA = Unified Video Action model (Li, Gao, Sadigh, Song 2025), official code github.com/ShuangLI59/unified_video_action
@ fe3dec8 (third_party/unified_video_action), checkpoint libero10.ckpt from the Google Drive link of its README.

Official evaluation logic, imported, not re-implemented:
  * model exactly as eval_sim.py: payload = torch.load(ckpt, pickle_module=dill); cfg = payload["cfg"];
    torch / numpy / random seeded with cfg.training.seed; workspace = hydra class of cfg.model._target_;
    workspace.load_payload(payload); policy = workspace.ema_model.to(device).eval() (fp32, no autocast);
  * env exactly as LiberoImageRunner.__init__'s env_fn (unified_video_action/env_runner/libero_image_runner.py):
    create_env(env_meta, shape_meta_env) (robomimic EnvRobosuite around LIBERO's problem class), env.hard_reset =
    False, controller_configs.control_delta = False (abs_action), RobomimicImageWrapper -> VideoRecordingWrapper (no
    file, i.e. inactive) -> MultiStepWrapper(n_obs_steps=16, n_action_steps=8, max_episode_steps=500) with the values
    of the checkpoint's own cfg.task.env_runner;
  * the episode loop is LiberoImageRunner.run's loop for one env (the official loop runs a vector env of
    n_train + n_test envs; one env = its batch entry): obs (16 stacked frames) -> policy.predict_action(obs,
    language_goal=[goal]) -> action (1, 8, 10) -> LiberoImageRunner.undo_transform_action (the official method:
    rotation_6d -> axis-angle) -> env.step(8 x 7) -> reward == 1 ends the episode after the current chunk;
    success = max reward == 1 (the official score), at most 500 env steps.
ONE input that cannot come from the official files: the env metadata. The official runner reads it from the LIBERO
dataset hdf5 (data.attrs["env_args"]), which is a training-data file and is not downloaded here. It is rebuilt from
LIBERO's own data-collection / dataset-creation code (scripts/collect_demonstration.py + scripts/create_dataset.py
@ 8f1084e3): env_name = the problem class name, robots ["Panda"], controller_configs = robosuite's default OSC_POSE,
the update_env_kwargs(...) block of create_dataset.py (128 x 128 cameras robot0_eye_in_hand + agentview, control_freq
20, reward_shaping, ignore_done), bddl_file = UVA's vendored copy (byte-identical to LIBERO's, checked). The language
goal is built as the official runner does from the hdf5 file name: " ".join(f"{task.name}_demo.hdf5"[:-10].split("_"))
(LIBERO names its dataset files f"{task.name}_demo.hdf5").

Recording (instance wrappers only; the official functions are untouched):
  * policy.model.sample_tokens: the normalised action output act_out[..., :10] (16 x 10) = chunk_raw;
  * policy.predict_action: wall time (CUDA-synchronised) and action_pred (16 x 10, un-normalised, pos + rot6d +
    gripper) = chunk_unnorm; chunk_env = undo_transform_action(action_pred) (16 x 7: ABSOLUTE eef position, axis-angle,
    gripper), the env's action space (OSC_POSE with control_delta = False); the executed 8 rows are checked against
    the actions that reach the env;
  * RobomimicImageWrapper.step: executed action, reward, eef pos / quat (xyzw) / gripper qpos from the robosuite
    observables after every env step; sim state + MuJoCo model body_pos / body_quat right after the reset.
  * added (not in the other arms' records): chunk_rel (C, 16, 7) = the env-space chunk relative to the eef pose at
    the query (position difference, axis-angle of R_chunk R_eef^T, gripper), i.e. a delta-like view of the absolute
    chunk for magnitude features.
Time index: t = env.step calls; call_t = 0, 8, 16, ...; eef_* have T + 1 rows (row 0 = the reset observation).
After success the official loop still executes the rest of the current 8-step chunk: n_env_steps counts every
executed step, first_success_step is the first step with reward 1.

Scene / seed protocol (key `<suite>/<task_id>|seed<s>|init<i>`), always a FRESH env object:
  * --scene_mode lerobot (default): LIBERO's init_states[i] and the reset sequence of the other arms (LeRobot's
    LiberoEnv: construct; env.reset(); seed(i); env.reset(); set the init state), here: construct (env_fn);
    EnvRobosuite.reset(); np.random.seed(i); then the official RobomimicImageWrapper.reset with init_state =
    init_states[i] (its first call does env.reset() + reset_to({"states": init_state})). UVA, like the official
    runner, takes no settle steps: the first query sees the init state itself (LeRobot steps 10 no-op actions first).
  * --scene_mode uva_seed: the official TEST episodes: init_state = None, env.seed(test_start_seed + i) (np.random
    seed + reset), i.e. LIBERO's random placement, NOT init_states[i] (for checking the published protocol only;
    keys then name the seed index, not an init state).
  * noise seed = zlib.crc32(f"{s}|{i}|{instruction}") % 2**31, applied to python / numpy / torch CPU + CUDA right
    after the scene is set (UVA samples from numpy in sample_orders and from torch in the VAE posterior and the
    action diffusion head).
Outputs in --out DIR: plan.jsonl, episodes.jsonl (appended + fsynced), episodes/<key>.npz, run_static_<pid>.json;
a <out>/STOP file is honoured between episodes.
"""

from __future__ import annotations
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))

import argparse
import hashlib
import json
import logging
import os
import sys
import time
import traceback
import types
import zlib
from pathlib import Path

import numpy as np

RUN_DIR = os.environ.get("WM_RUN", _WM_RUN)
UVA_ROOT = os.path.join(RUN_DIR, "third_party", "unified_video_action")
LIBERO_ROOT = os.path.join(RUN_DIR, "third_party", "LIBERO")
DEFAULT_CKPT = os.path.join(RUN_DIR, "weights", "uva", "libero10.ckpt")
CODE_COMMIT = "fe3dec81af565fbb2d686072722f12340be31293"
LIBERO_COMMIT = "8f1084e3132a39270c3a13ebe37270a43ece2a01"
CKPT_GDRIVE_ID = "11c2VrmaRp48yw__5A5xpcu8EPzkexHSi"

sys.path.insert(0, os.path.join(RUN_DIR, "worktrees", "worldmodel"))


def parse_range(s: str) -> list[int]:
    out: list[int] = []
    for part in str(s).split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-")
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def episode_key(suite: str, task_id: int, seed: int, init: int) -> str:
    return f"{suite}/{task_id}|seed{seed}|init{init}"


def key_to_fname(key: str) -> str:
    return key.replace("/", "__").replace("|", "__") + ".npz"


def noise_seed_of(seed: int, init: int, instruction: str) -> int:
    return zlib.crc32(f"{seed}|{init}|{instruction}".encode()) % 2**31


def load_done_keys(path: Path, retry_errors: bool) -> set:
    done = set()
    if not path.exists():
        return done
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if retry_errors and r.get("error"):
                continue
            done.add(r["key"])
    return done


def append_jsonl(path: Path, rec: dict) -> None:
    with open(path, "a") as f:
        f.write(json.dumps(rec) + "\n")
        f.flush()
        os.fsync(f.fileno())


def set_all_seeds(s: int) -> None:
    import random

    import torch

    random.seed(s)
    np.random.seed(s)
    torch.manual_seed(s)  # also seeds every CUDA generator


def versions() -> dict:
    import importlib.metadata as md

    out = {}
    for name in ("mujoco", "robosuite", "robomimic", "torch", "torchvision", "transformers", "numpy", "gym", "bddl",
                 "diffusers", "timm", "hydra-core", "omegaconf", "accelerate", "pytorch3d", "dill", "av",
                 "opencv-python", "scipy", "einops"):
        try:
            out[name] = md.version(name)
        except md.PackageNotFoundError:
            out[name] = None
    if out.get("pytorch3d") is None:
        try:
            import pytorch3d

            out["pytorch3d"] = getattr(pytorch3d, "__version__", "?") + " (conda channel pytorch3d)"
        except Exception:
            pass
    out["python"] = sys.version.split()[0]
    out["libero"] = f"official github.com/Lifelong-Robot-Learning/LIBERO @ {LIBERO_COMMIT[:8]} (PYTHONPATH)"
    out["uva_code"] = CODE_COMMIT
    return out


def check_paths() -> dict:
    """Refuse to run if LIBERO would read or write outside the run directory, or is not the official clone."""
    cfg_dir = os.environ.get("LIBERO_CONFIG_PATH", "")
    if not cfg_dir.startswith(RUN_DIR) or not (Path(cfg_dir) / "config.yaml").exists():
        raise RuntimeError(f"LIBERO_CONFIG_PATH={cfg_dir!r} must hold config.yaml inside {RUN_DIR}; source wm_env.sh")
    import libero.libero as L

    if not os.path.realpath(L.__file__).startswith(os.path.realpath(LIBERO_ROOT)):
        raise RuntimeError(f"libero imported from {L.__file__}, expected the official clone {LIBERO_ROOT}")
    paths = {k: os.path.realpath(L.get_libero_path(k)) for k in ("bddl_files", "init_states", "assets")}
    for k, p in paths.items():
        if not p.startswith(RUN_DIR) or not os.path.exists(p):
            raise RuntimeError(f"LIBERO {k} resolves to {p} (outside the run dir or missing)")
    hf = os.environ.get("HF_HOME", "")
    if not hf.startswith(RUN_DIR):
        raise RuntimeError(f"HF_HOME={hf!r} is not inside {RUN_DIR}")
    return paths


def build_env_meta(task) -> dict:
    """The env_args attribute of LIBERO's dataset hdf5, rebuilt from LIBERO's own collection / dataset scripts.

    collect_demonstration.py: config = {"robots": ["Panda"], "controller_configs": load_controller_config("OSC_POSE")}
    (its defaults), env name = the problem class; create_dataset.py: update_env_kwargs(bddl_file_name, has_renderer=
    False, has_offscreen_renderer=True (use_camera_obs), ignore_done=True, use_camera_obs=True, camera_depths=False,
    camera_names=["robot0_eye_in_hand", "agentview"], reward_shaping=True, control_freq=20, camera_heights=128,
    camera_widths=128, camera_segmentations=None); env_args = {"type": 1, "env_name", "problem_name", "bddl_file",
    "env_kwargs"}. bddl_file = UVA's vendored LIBERO-10 file (the official runner maps the dataset's path to it).
    """
    import robosuite
    from libero.libero.envs.bddl_base_domain import TASK_MAPPING
    from libero.libero.utils import bddl_utils

    bddl = os.path.join(UVA_ROOT, "unified_video_action", "env", "libero", "bddl_files", "libero_10",
                        f"{task.name}.bddl")
    if not os.path.exists(bddl):
        raise FileNotFoundError(bddl)
    problem_name = bddl_utils.get_problem_info(bddl)["problem_name"]
    env_name = TASK_MAPPING[problem_name.lower()].__name__
    env_kwargs = {
        "robots": ["Panda"],
        "controller_configs": robosuite.load_controller_config(default_controller="OSC_POSE"),
        "bddl_file_name": bddl, "has_renderer": False, "has_offscreen_renderer": True, "ignore_done": True,
        "use_camera_obs": True, "camera_depths": False, "camera_names": ["robot0_eye_in_hand", "agentview"],
        "reward_shaping": True, "control_freq": 20, "camera_heights": 128, "camera_widths": 128,
        "camera_segmentations": None,
    }
    return {"type": 1, "env_name": env_name, "problem_name": problem_name, "bddl_file": bddl,
            "env_kwargs": env_kwargs}


def make_env(env_meta: dict, shape_meta_env: dict, rc) -> object:
    """LiberoImageRunner.__init__'s env_fn, for the values of the checkpoint's cfg.task.env_runner (rc)."""
    import copy

    from unified_video_action.env.robomimic.robomimic_image_wrapper import RobomimicImageWrapper
    from unified_video_action.env_runner import libero_image_runner as LR
    from unified_video_action.gym_util.multistep_wrapper import MultiStepWrapper
    from unified_video_action.gym_util.video_recording_wrapper import VideoRecorder, VideoRecordingWrapper

    env_meta = copy.deepcopy(env_meta)
    if rc.abs_action:
        env_meta["env_kwargs"]["controller_configs"]["control_delta"] = False
    robosuite_fps = 20
    steps_per_render = max(robosuite_fps // rc.fps, 1)
    libero_env = LR.create_env(env_meta=env_meta, shape_meta=shape_meta_env)
    libero_env.env.hard_reset = False
    return MultiStepWrapper(
        VideoRecordingWrapper(
            RobomimicImageWrapper(env=libero_env, shape_meta=shape_meta_env, init_state=None,
                                  render_obs_key=rc.render_obs_key),
            video_recoder=VideoRecorder.create_h264(fps=rc.fps, codec="h264", input_pix_fmt="rgb24", crf=rc.crf,
                                                    thread_type="FRAME", thread_count=1),
            file_path=None, steps_per_render=steps_per_render),
        n_obs_steps=rc.n_obs_steps, n_action_steps=rc.n_action_steps, max_episode_steps=rc.max_steps)


def rel_chunk(chunk_env: np.ndarray, eef_pos: np.ndarray, eef_quat_xyzw: np.ndarray) -> np.ndarray:
    """Absolute env-space chunk (H, 7) -> relative to the eef pose at the query: dpos, axis-angle(R_a R_eef^T), g."""
    from scipy.spatial.transform import Rotation as R

    out = np.empty_like(chunk_env, dtype=np.float64)
    out[:, :3] = chunk_env[:, :3] - eef_pos[None]
    r_eef = R.from_quat(eef_quat_xyzw)
    out[:, 3:6] = (R.from_rotvec(chunk_env[:, 3:6].astype(np.float64)) * r_eef.inv()).as_rotvec()
    out[:, 6] = chunk_env[:, 6]
    return out.astype(np.float32)


class Recorder:
    def __init__(self, on_cuda: bool):
        self.on_cuda = on_cuda
        self.reset()

    def reset(self):
        self.n_steps = 0
        self.actions, self.rewards, self.dones = [], [], []
        self.eef_pos, self.eef_quat, self.grip = [], [], []
        self.calls_t, self.calls_raw, self.calls_unnorm, self.calls_exec, self.calls_ms = [], [], [], [], []
        self._pending_raw = None
        self.rs = None

    def robot_state(self):
        obs = self.rs._observables
        pos = np.asarray(obs["robot0_eef_pos"].obs, dtype=np.float64).copy()
        quat = np.asarray(obs["robot0_eef_quat"].obs, dtype=np.float64).copy()  # xyzw (robosuite)
        grip = np.asarray(obs["robot0_gripper_qpos"].obs, dtype=np.float64).copy()
        return pos, quat, grip

    def push_state(self):
        p, q, g = self.robot_state()
        self.eef_pos.append(p)
        self.eef_quat.append(q)
        self.grip.append(g)

    def wrap_policy(self, policy):
        import torch

        rec = self
        orig_sample, orig_predict = policy.model.sample_tokens, policy.predict_action
        da = int(policy.action_dim)

        def sample_tokens(*a, **k):
            z, act_out = orig_sample(*a, **k)
            rec._pending_raw = act_out[..., :da].detach().to("cpu", torch.float32).numpy().copy()
            return z, act_out

        def predict_action(*a, **k):
            if rec.on_cuda:
                torch.cuda.synchronize()
            t0 = time.perf_counter()
            out = orig_predict(*a, **k)
            if rec.on_cuda:
                torch.cuda.synchronize()
            dt = (time.perf_counter() - t0) * 1000.0
            if rec._pending_raw is None:
                raise RuntimeError("model.sample_tokens was not called inside predict_action")
            rec.calls_t.append(rec.n_steps)
            rec.calls_raw.append(rec._pending_raw[0])
            rec.calls_unnorm.append(out["action_pred"].detach().to("cpu", torch.float32).numpy()[0].copy())
            rec.calls_exec.append(out["action"].detach().to("cpu", torch.float32).numpy()[0].copy())
            rec.calls_ms.append(dt)
            rec._pending_raw = None
            return out

        policy.model.sample_tokens = sample_tokens
        policy.predict_action = predict_action

    def wrap_inner_env(self, rmw):
        """RobomimicImageWrapper.step (one env step) -> record action, reward, robot state."""
        rec = self
        orig = rmw.step

        def step(action):
            obs, reward, done, info = orig(action)
            rec.n_steps += 1
            rec.actions.append(np.asarray(action, dtype=np.float64).copy())
            rec.rewards.append(float(reward))
            rec.push_state()
            return obs, reward, done, info

        rmw.step = step


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ckpt", default=DEFAULT_CKPT)
    ap.add_argument("--suite", default="libero_10")
    ap.add_argument("--tasks", default="0-9")
    ap.add_argument("--inits", default="0-49")
    ap.add_argument("--seeds", default="0")
    ap.add_argument("--out", required=True)
    ap.add_argument("--device", default="cuda", help="cuda (campaigns) or cpu (code-path checks only)")
    ap.add_argument("--scene_mode", default="lerobot", choices=["lerobot", "uva_seed"])
    ap.add_argument("--limit", type=int, default=None, help="run at most N new episodes")
    ap.add_argument("--max_calls", type=int, default=None,
                    help="DEBUG ONLY (CPU checks): stop an episode after N policy queries (end_reason "
                         "'debug_max_calls', success null); never use in a campaign directory")
    ap.add_argument("--check_determinism", action="store_true",
                    help="before the first episode: on its first observation, query three times (noise seed A, A "
                         "again, B) and record the max |diff| of the chunks in run_static")
    ap.add_argument("--retry_errors", action="store_true")
    ap.add_argument("--replan", action="store_true", help="allow a plan.jsonl that differs from the existing one")
    args = ap.parse_args(argv)

    os.environ.setdefault("TQDM_DISABLE", "1")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    log = logging.getLogger("wm_uva.rollout")

    out = Path(args.out).resolve()
    ckpt = str(Path(args.ckpt).resolve())
    # the official code resolves the vendored bddl files and ../LIBERO from the working directory
    os.chdir(UVA_ROOT)
    for p in (UVA_ROOT, LIBERO_ROOT):
        if p not in sys.path:
            sys.path.insert(0, p)

    (out / "episodes").mkdir(parents=True, exist_ok=True)
    jl = out / "episodes.jsonl"
    done_keys = load_done_keys(jl, args.retry_errors)
    tasks, inits, seeds = parse_range(args.tasks), parse_range(args.inits), parse_range(args.seeds)
    plan = [(s, i, t) for s in seeds for i in inits for t in tasks]  # init-major
    todo = [(s, i, t) for (s, i, t) in plan if episode_key(args.suite, t, s, i) not in done_keys]
    if args.limit is not None:
        todo = todo[: args.limit]
    log.info("plan %d episodes, %d already in %s, running %d", len(plan),
             sum(episode_key(args.suite, t, s, i) in done_keys for (s, i, t) in plan), jl, len(todo))
    plan_lines = [json.dumps({"key": episode_key(args.suite, t, s, i), "suite": args.suite, "task_id": t,
                              "init": i, "seed": s}) for (s, i, t) in plan]
    plan_path = out / "plan.jsonl"
    if plan_path.exists() and plan_path.read_text().splitlines() != plan_lines and not args.replan:
        raise SystemExit(f"{plan_path} exists with a different plan; pass --replan to overwrite")
    plan_path.write_text("\n".join(plan_lines) + "\n")
    stop_file = out / "STOP"
    if not todo:
        return 0

    from wm import runinfo

    paths = check_paths()
    import dill
    import hydra
    import torch
    from libero.libero import benchmark
    from omegaconf import OmegaConf, open_dict

    from unified_video_action.common.pytorch_util import dict_apply
    from unified_video_action.env_runner import libero_image_runner as LR
    from unified_video_action.model.common.rotation_transformer import RotationTransformer

    device = args.device
    on_cuda = device.startswith("cuda")

    # ---- model, exactly as eval_sim.py ----
    t_load = time.time()
    payload = torch.load(open(ckpt, "rb"), pickle_module=dill, map_location="cpu")
    cfg = payload["cfg"]
    seed = cfg.training.seed
    set_all_seeds(int(seed))
    with open_dict(cfg):
        cfg.output_dir = str(out / "uva_workspace")
    cls = hydra.utils.get_class(cfg.model._target_)
    workspace = cls(cfg, output_dir=str(out / "uva_workspace"))
    workspace.load_payload(payload, exclude_keys=None, include_keys=None)
    policy = workspace.ema_model
    policy.to(device)
    policy.eval()
    del payload
    t_load = time.time() - t_load
    rc = cfg.task.env_runner
    shape_meta_env = OmegaConf.to_container(cfg.task.shape_meta_env, resolve=True)
    n_params = sum(p.numel() for p in policy.parameters())
    pdtypes = {}
    for p in policy.parameters():
        pdtypes[str(p.dtype)] = pdtypes.get(str(p.dtype), 0) + p.numel()
    ar = cfg.model.policy.autoregressive_model_params
    undo = types.SimpleNamespace(rotation_transformer=RotationTransformer("axis_angle", "rotation_6d"))

    sha_file = Path(ckpt + ".sha256")
    ckpt_sha = sha_file.read_text().split()[0] if sha_file.exists() else None
    static = {
        "policy_path": ckpt, "policy_repo": f"gdrive:{CKPT_GDRIVE_ID}", "policy_revision": ckpt_sha,
        "policy_type": "uva", "code_commit": CODE_COMMIT, "n_action_steps": int(rc.n_action_steps),
        "chunk_size": None, "n_obs_steps": int(rc.n_obs_steps), "max_steps": int(rc.max_steps),
        "abs_action": bool(rc.abs_action), "dtype": "float32", "param_dtypes": pdtypes, "n_params": int(n_params),
        "num_iter": int(ar.num_iter), "act_diff_testing_steps": str(ar.act_diff_testing_steps),
        "temperature": float(ar.temperature), "cfg_scale": float(ar.cfg), "predict_video_flag": bool(ar.predict_video),
        "task_mode_at_inference": "policy_model (hard-coded in UnifiedVideoActionPolicy.predict_action)",
        "obs_size": int(shape_meta_env["image_resolution"]), "obs_key": rc.render_obs_key,
        "language_emb_model": str(cfg.task.dataset.language_emb_model), "scene_mode": args.scene_mode,
        "settle_steps": 0, "monitor_stride": 0, "versions": versions(), "gpu": os.environ.get("CUDA_VISIBLE_DEVICES"),
        **(runinfo.gpu_identity() if on_cuda else {"gpu_index": None, "gpu_uuid": None, "gpu_name": None}),
        **runinfo.host_info(), "libero_paths": paths, "device": device, "debug_max_calls": args.max_calls,
        "load_s": round(t_load, 1), "official_test_start_seed": int(rc.test_start_seed),
        "official_n_test": int(rc.n_test), "official_n_train": int(rc.n_train),
    }
    log.info("UVA %s sha256 %s params %d dtypes %s load %.1fs; runner cfg %s", ckpt, ckpt_sha, n_params, pdtypes,
             t_load, json.dumps(OmegaConf.to_container(rc, resolve=True)))

    rec = Recorder(on_cuda=on_cuda)
    rec.wrap_policy(policy)
    bench = benchmark.get_benchmark_dict()[args.suite]()
    sampler = runinfo.GpuMemSampler(period=5.0).start() if on_cuda else None

    class _MaxCalls(Exception):
        pass

    def build_scene(task_id, init):
        task = bench.get_task(task_id)
        env_meta = build_env_meta(task)
        env = make_env(env_meta, shape_meta_env, rc)
        rmw = env.env.env  # RobomimicImageWrapper
        rmenv = rmw.env  # robomimic EnvRobosuite
        rec.rs = rmenv.env  # robosuite (LIBERO problem class)
        if args.scene_mode == "lerobot":
            init_states = bench.get_task_init_states(task_id)
            rmenv.reset()  # LeRobot's _ensure_env() reset after construction
            np.random.seed(init)  # LeRobot's reset(seed=i) -> env.seed(i)
            rmw.init_state = init_states[init]  # the official init_state reset path (has_reset_before = False)
            obs = env.reset()  # -> EnvRobosuite.reset() + reset_to({"states": init_states[i]})
            target = np.asarray(init_states[init], dtype=np.float64)
        else:
            rmw.init_state = None
            env.seed(int(rc.test_start_seed) + init)
            obs = env.reset()
            target = None
        language_goal = " ".join(f"{task.name}_demo.hdf5"[:-10].split("_"))
        return task, env, rmw, obs, target, language_goal, env_meta

    def query(obs, language_goal):
        np_obs_dict = {k: v[None] for k, v in dict(obs).items()}  # the vector env's batch dimension
        obs_dict = dict_apply(np_obs_dict, lambda x: torch.from_numpy(x).to(device=device))
        with torch.no_grad():
            action_dict = policy.predict_action(obs_dict, language_goal=[language_goal] * 1)
        return dict_apply(action_dict, lambda x: x.detach().to("cpu").numpy())

    if args.check_determinism:
        s0, i0, t0_ = todo[0]
        res = {}
        for tag, sd in (("A", 1), ("A_again", 1), ("B", 12345)):
            rec.reset()
            task, env, rmw, obs, _, goal, _ = build_scene(t0_, i0)
            set_all_seeds(sd)
            res[tag] = query(obs, goal)["action_pred"][0]
            try:
                env.env.env.env.env.close()  # MultiStep -> VideoRecording -> RobomimicImage -> EnvRobosuite -> robosuite
            except Exception:
                pass
        rec.reset()
        static["determinism_same_seed_maxabs"] = float(np.max(np.abs(res["A"] - res["A_again"])))
        static["determinism_diff_seed_maxabs"] = float(np.max(np.abs(res["A"] - res["B"])))
        log.info("determinism check (task %d init %d): same seed max|diff| %.3e, seeds 1 vs 12345 max|diff| %.3e",
                 t0_, i0, static["determinism_same_seed_maxabs"], static["determinism_diff_seed_maxabs"])
    (out / f"run_static_{os.getpid()}.json").write_text(json.dumps(static, indent=2))

    n_run = 0
    for (seed, init, task_id) in todo:
        if stop_file.exists():
            log.info("STOP file %s found: stopping before the next episode", stop_file)
            break
        key = episode_key(args.suite, task_id, seed, init)
        base = {"key": key, "suite": args.suite, "task_id": task_id, "init": init, "seed": seed}
        rec.reset()
        t0 = time.time()
        env = None
        try:
            task, env, rmw, obs, target, language_goal, env_meta = build_scene(task_id, init)
            rec.wrap_inner_env(rmw)
            instruction = task.language
            sim = rec.rs.sim
            sim_state_reset = np.asarray(sim.get_state().flatten(), dtype=np.float64).copy()
            body_pos = np.asarray(sim.model.body_pos, dtype=np.float64).copy()
            body_quat = np.asarray(sim.model.body_quat, dtype=np.float64).copy()
            init_match = None
            if target is not None:
                init_match = bool(target.shape == sim_state_reset.shape and np.array_equal(target, sim_state_reset))
            first_frame_md5 = hashlib.md5(np.ascontiguousarray(obs[rc.render_obs_key][-1]).tobytes()).hexdigest()
            rec.push_state()  # row 0: the reset observation
            nseed = noise_seed_of(seed, init, instruction)
            set_all_seeds(nseed)
            if on_cuda:
                torch.cuda.reset_peak_memory_stats()
            policy.reset()
            done, truncated, max_reward = False, False, 0.0
            while not done:  # LiberoImageRunner.run's loop, one env
                if args.max_calls is not None and len(rec.calls_t) >= args.max_calls:
                    truncated = True
                    break
                np_action_dict = query(obs, language_goal)
                action = np_action_dict["action"]  # (1, 8, 10)
                if not np.all(np.isfinite(action)):
                    raise RuntimeError("Nan or Inf action")
                env_action = action
                if rc.abs_action:
                    env_action = LR.LiberoImageRunner.undo_transform_action(undo, action)
                obs, reward, done, info = env.step(env_action[0])
                if reward == 1:
                    done = True
                max_reward = max(max_reward, float(reward))
            T = rec.n_steps
            actions = np.stack(rec.actions).astype(np.float32) if rec.actions else np.zeros((0, 7), np.float32)
            rewards = np.asarray(rec.rewards, dtype=np.float32)
            raw = np.stack(rec.calls_raw).astype(np.float32)  # (C, 16, 10) normalised model output
            un_np = np.stack(rec.calls_unnorm).astype(np.float32)  # (C, 16, 10) un-normalised
            env_np = LR.LiberoImageRunner.undo_transform_action(undo, un_np).astype(np.float32)  # (C, 16, 7)
            exec_rows = np.stack(rec.calls_exec).astype(np.float32)  # (C, 8, 10) = action_pred[:, :8]
            head_check = float(np.max(np.abs(exec_rows - un_np[:, : exec_rows.shape[1]])))
            call_t = np.asarray(rec.calls_t, dtype=np.int32)
            C = len(call_t)
            na = int(rc.n_action_steps)
            exec_steps = np.zeros(C, dtype=np.int32)
            exec_from_chunk = np.full_like(actions, np.nan)
            for c, t in enumerate(call_t):
                k = max(min(na, T - t), 0)
                exec_steps[c] = k
                exec_from_chunk[t:t + k] = env_np[c, :k]
            if not truncated and (exec_steps.sum() != T or np.isnan(exec_from_chunk).any()):
                raise RuntimeError(f"executed calls cover {exec_steps.sum()} of {T} steps")
            exec_check = float(np.nanmax(np.abs(exec_from_chunk - actions))) if T else float("nan")
            eef_pos, eef_quat, grip = np.stack(rec.eef_pos), np.stack(rec.eef_quat), np.stack(rec.grip)
            chunk_rel = np.stack([rel_chunk(env_np[c], eef_pos[t], eef_quat[t]) for c, t in enumerate(call_t)])
            succ = rewards >= 1.0
            first_succ = int(np.argmax(succ)) if succ.any() else -1
            dones = succ.copy()
            if T and not succ.any():
                dones[-1] = True  # truncation at max_steps (MultiStepWrapper)
            if truncated:
                end_reason, success = "debug_max_calls", None
            else:
                success = bool(max_reward >= 1.0)
                if success != bool(succ.any()):
                    raise RuntimeError("loop success != recorded rewards")
                end_reason = "success" if success else ("max_steps" if T >= int(rc.max_steps) else "terminated")
            npz = {
                "key": np.array(key), "call_t": call_t, "chunk_raw": raw, "chunk_unnorm": un_np, "chunk_env": env_np,
                "chunk_rel": chunk_rel, "infer_ms": np.asarray(rec.calls_ms, dtype=np.float32),
                "call_executed": np.ones(C, dtype=bool), "call_exec_steps": exec_steps,
                "call_shadow_seed": np.full(C, -1, dtype=np.int64), "action": actions, "reward": rewards,
                "eef_pos": eef_pos, "eef_quat_xyzw": eef_quat, "gripper_qpos": grip, "done": dones, "success": succ,
                "sim_state_reset": sim_state_reset, "model_body_pos": body_pos, "model_body_quat": body_quat,
            }
            tmp = out / "episodes" / (key_to_fname(key) + ".tmp.npz")
            np.savez_compressed(tmp, **npz)
            os.replace(tmp, out / "episodes" / key_to_fname(key))
            ms = np.asarray(rec.calls_ms)
            r = {
                **base, "task_instruction": instruction, "language_goal": language_goal, "noise_seed": nseed,
                "env_seed": init if args.scene_mode == "lerobot" else int(rc.test_start_seed) + init,
                "success": success, "first_success_step": first_succ, "n_env_steps": T,
                "n_steps_after_success": (T - 1 - first_succ) if first_succ >= 0 else 0,
                "n_calls": C, "n_exec_calls": C, "n_shadow_calls": 0, "chunk_len": int(env_np.shape[1]),
                "end_reason": end_reason, "wall_s": round(time.time() - t0, 2), "mean_infer_ms": float(ms.mean()),
                "median_infer_ms": float(np.median(ms)), "actions_md5": hashlib.md5(actions.tobytes()).hexdigest(),
                "first_chunk_md5": hashlib.md5(env_np[0].tobytes()).hexdigest(),
                "exec_vs_chunk_maxabs": exec_check, "action_vs_action_pred_maxabs": head_check,
                "first_frame_md5": first_frame_md5,
                "sim_state_md5": hashlib.md5(sim_state_reset.tobytes()).hexdigest(),
                "sim_state_equals_init_state": init_match,
                "body_pos_md5": hashlib.md5(body_pos.tobytes()).hexdigest(),
                "env_name": env_meta["env_name"],
                "torch_peak_alloc_mib": round(torch.cuda.max_memory_allocated() / 2**20, 1) if on_cuda else None,
                "torch_peak_reserved_mib": round(torch.cuda.max_memory_reserved() / 2**20, 1) if on_cuda else None,
                "nvsmi_proc_mib_max_sampled": sampler.max_mib if sampler else None,
                "nvsmi_proc_mib_now": runinfo.process_gpu_mib() if on_cuda else None,
                "time": runinfo.now(), **static,
            }
            r["chunk_size"] = int(env_np.shape[1])
            append_jsonl(jl, r)
            log.info("%s success=%s steps=%d calls=%d infer median %.0f ms wall %.1fs exec_check %.2e init_match %s "
                     "mem %s MiB", key, success, T, C, np.median(ms), r["wall_s"], exec_check, init_match,
                     sampler.max_mib if sampler else None)
        except Exception as e:
            tb = traceback.format_exc()
            log.error("%s FAILED: %s", key, tb)
            append_jsonl(jl, {**base, "error": f"{type(e).__name__}: {e}", "traceback": tb[-4000:],
                              "wall_s": round(time.time() - t0, 2), "time": runinfo.now(), **static})
            if "CUDA" in str(e) or isinstance(e, torch.cuda.OutOfMemoryError):
                log.error("CUDA error: aborting the process")
                if sampler:
                    sampler.stop()
                return 3
        finally:
            if env is not None:
                try:
                    env.env.env.env.env.close()
                except Exception:
                    pass
        n_run += 1
    if sampler:
        sampler.stop()
    log.info("done: %d episodes run; peak nvidia-smi per-process %s MiB, torch max alloc %.0f MiB", n_run,
             sampler.max_mib if sampler else None, torch.cuda.max_memory_allocated() / 2**20 if on_cuda else -1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
