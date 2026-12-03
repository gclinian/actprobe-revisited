"""Single-process, resumable LIBERO rollout harness for any LeRobot policy ([exp-c3]).

Uses LeRobot's own factories and loop, i.e. the code path of `lerobot-eval`:
  * policy config: `PreTrainedConfig.from_pretrained(path, cli_overrides=[--dtype, --n_action_steps, --device])`
  * `make_policy(cfg, env_cfg)`, `make_pre_post_processors(cfg, pretrained_path, overrides as eval_main)`
  * env: `LiberoEnvConfig(...).create_env(suite, task_id, n_envs=1)` (LocalVectorEnv of one LiberoEnv),
    `make_env_pre_post_processors(env_cfg, cfg)`, `validate_checkpoint(...)`
  * the episode itself is `lerobot.scripts.lerobot_eval.rollout(...)` (unchanged), with
    `render_callback` used to record the robot state after reset and after every env step, and an instance
    wrapper around `policy.predict_action_chunk` that records every chunk the policy samples.
  * backends as eval_main: cudnn.benchmark=True, TF32 from --tf32 (default false, as the model card).

Scene / seed protocol (one episode = key `<suite>/<task_id>|seed<s>|init<i>`):
  * a FRESH env object per episode, its `init_state_id` set to i (LIBERO's fixed `init_states[i]`);
  * env reset seed = i (what lerobot-eval --seed=0 --eval.batch_size=1 gives episode i), so the scene of
    (task, init) does not depend on the noise seed or on the worker's history;
  * noise seed = zlib.crc32(f"{s}|{i}|{instruction}") % 2**31, applied with lerobot's set_seed (python,
    numpy, torch CPU + all CUDA generators) right before the rollout; Cosmos3 draws its initial noise from
    the global CUDA generator (generate(..., generator=None)), so this seeds the sampler.
  * --global_seed_once S reproduces lerobot-eval instead: set_seed(S) once before the policy is built and no
    per-episode reseed (for the stock-evaluation cross-check only).

Outputs in --out DIR: episodes.jsonl (one line per episode, appended + fsynced) and episodes/<key>.npz.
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
import zlib
from pathlib import Path

import numpy as np

RUN_DIR = os.environ.get("WM_RUN", _WM_RUN)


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


def load_done_keys(path: Path, retry_errors: bool) -> set[str]:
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


def resolve_policy_path(path: str, revision: str | None) -> tuple[str, str | None, str | None]:
    """(local_dir, repo_id, revision). A Hub repo id is resolved to its local snapshot (no network)."""
    p = Path(path)
    if p.is_dir():
        rev = p.name if p.parent.name == "snapshots" else None
        repo = None
        if p.parent.name == "snapshots" and p.parent.parent.name.startswith("models--"):
            repo = p.parent.parent.name[len("models--"):].replace("--", "/")
        return str(p), repo, rev
    from huggingface_hub import constants, snapshot_download

    if revision is None:  # downloaded by commit hash: no refs/main in the cache, take the single snapshot
        snaps = sorted((Path(constants.HF_HUB_CACHE) / f"models--{path.replace('/', '--')}" / "snapshots").glob("*"))
        if len(snaps) == 1:
            return str(snaps[0]), path, snaps[0].name
        if len(snaps) > 1:
            raise RuntimeError(f"{len(snaps)} cached snapshots of {path}; pass --revision")
    local = snapshot_download(path, revision=revision, local_files_only=True)
    return local, path, Path(local).name


class EpisodeRecorder:
    """Collects per-call chunks (via the predict_action_chunk wrapper) and per-step robot state."""

    def __init__(self, video: bool, monitor_stride: int = 0, device: str = "cuda", chunk_hook: str = "auto"):
        self.video = video
        self.device = device
        self.chunk_hook = chunk_hook
        self.monitor_stride = monitor_stride
        self.noise_seed = 0
        self.reset()

    def reset(self):
        self.n_steps = 0  # env.step calls so far
        self.seen_reset = False
        self.sim_state_reset = None
        self.eef_pos, self.eef_quat, self.grip_qpos = [], [], []
        self.calls_t, self.calls_raw, self.calls_ms, self.calls_executed = [], [], [], []
        self.calls_shadow_seed = []
        self.last_exec_t = None
        self.frames = []
        self.lib = None

    # ---- env side -------------------------------------------------------------------------------------
    def _robot_state(self):
        rs = self.lib._env.env  # robosuite env inside LIBERO's OffScreenRenderEnv
        obs = rs._observables
        pos = np.asarray(obs["robot0_eef_pos"].obs, dtype=np.float64).copy()
        quat = np.asarray(obs["robot0_eef_quat"].obs, dtype=np.float64).copy()  # xyzw (robosuite)
        grip = np.asarray(obs["robot0_gripper_qpos"].obs, dtype=np.float64).copy()
        return pos, quat, grip

    def on_env(self, env):
        """render_callback of lerobot's rollout: called after reset and after every env.step."""
        if not self.seen_reset:
            self.seen_reset = True
            self.sim_state_reset = np.asarray(self.lib._env.get_sim_state(), dtype=np.float64).copy()
            # Fixture poses live in the MuJoCo model, not in the state: keep them, and a hash of the first
            # frames, to check that the scene of a key is identical across runs.
            model = self.lib._env.sim.model
            self.body_pos = np.asarray(model.body_pos, dtype=np.float64).copy()
            self.body_quat = np.asarray(model.body_quat, dtype=np.float64).copy()
            obs0 = env.latest.obs
            h = hashlib.md5()
            for k in sorted(obs0):
                if k.startswith("observation.images"):
                    h.update(np.ascontiguousarray(obs0[k]).tobytes())
            self.first_frame_md5 = h.hexdigest()
        else:
            self.n_steps += 1
        pos, quat, grip = self._robot_state()
        self.eef_pos.append(pos)
        self.eef_quat.append(quat)
        self.grip_qpos.append(grip)
        if self.video:
            self.frames.append(np.asarray(env.render()[0]).copy())

    # ---- policy side ----------------------------------------------------------------------------------
    def wrap_policy(self, policy):
        """Instance wrappers (the class methods are untouched):
        * predict_action_chunk: times and records every call the policy makes itself (executed calls);
        * select_action (only with monitor_stride > 0): before the policy's own select_action, at env steps
          t = t_exec + k * monitor_stride (k >= 1) while the queue still holds actions of the executed call at
          t_exec, run a SHADOW predict_action_chunk on the same preprocessed observation. Its result is recorded
          and discarded. The shadow call does not go through select_action, so the action queue is untouched;
          every RNG (python, numpy, torch CPU, all CUDA generators) is saved before it and restored after it,
          and it is seeded with crc32(f"{noise_seed}|shadow|{call_index}") so that it is itself reproducible.
        """
        import random as _random

        import torch

        # Which method produces the executed chunks. Cosmos3's select_action calls self.predict_action_chunk;
        # SmolVLA's (and other VLAs') calls self._get_action_chunk directly, so that one is hooked instead.
        hook = self.chunk_hook
        if hook == "auto":
            hook = "_get_action_chunk" if hasattr(policy, "_get_action_chunk") else "predict_action_chunk"
        self.chunk_hook_used = hook
        orig_predict = getattr(policy, hook)
        orig_select = policy.select_action
        rec = self
        on_cuda = self.device == "cuda"

        def sync():
            if on_cuda:
                torch.cuda.synchronize()

        def record(out, dt, executed, shadow_seed):
            rec.calls_t.append(rec.n_steps)
            rec.calls_raw.append(out.detach().to(torch.float32).cpu().numpy().copy())
            rec.calls_ms.append(dt)
            rec.calls_executed.append(executed)
            rec.calls_shadow_seed.append(shadow_seed)

        def timed(batch, **kwargs):
            sync()
            t0 = time.perf_counter()
            out = orig_predict(batch, **kwargs)
            sync()
            return out, (time.perf_counter() - t0) * 1000.0

        def predict_action_chunk(batch, **kwargs):
            out, dt = timed(batch, **kwargs)
            record(out, dt, True, -1)
            rec.last_exec_t = rec.n_steps
            return out

        def select_action(batch, **kwargs):
            s = rec.monitor_stride
            queue = getattr(policy, "_action_queue", None)
            if (s > 0 and rec.last_exec_t is not None and queue is not None and len(queue) > 0
                    and rec.n_steps > rec.last_exec_t and (rec.n_steps - rec.last_exec_t) % s == 0):
                from lerobot.utils.random_utils import set_seed

                states = (_random.getstate(), np.random.get_state(), torch.get_rng_state(),
                          torch.cuda.get_rng_state_all() if on_cuda else None)
                qlen = len(queue)
                sseed = zlib.crc32(f"{rec.noise_seed}|shadow|{len(rec.calls_t)}".encode()) % 2**31
                set_seed(sseed)
                with torch.inference_mode():
                    out, dt = timed(batch, **kwargs)
                record(out, dt, False, sseed)
                _random.setstate(states[0])
                np.random.set_state(states[1])
                torch.set_rng_state(states[2])
                if on_cuda:
                    torch.cuda.set_rng_state_all(states[3])
                if len(queue) != qlen:
                    raise RuntimeError("shadow call changed the action queue")
            return orig_select(batch, **kwargs)

        setattr(policy, hook, predict_action_chunk)
        if self.monitor_stride > 0:
            policy.select_action = select_action
        return policy


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--policy_path", required=True)
    ap.add_argument("--revision", default=None)
    ap.add_argument("--suite", default="libero_10")
    ap.add_argument("--tasks", default="0-9")
    ap.add_argument("--inits", default="0-49")
    ap.add_argument("--seeds", default="0")
    ap.add_argument("--n_action_steps", type=int, default=None, help="override of the policy config")
    ap.add_argument("--dtype", default="bfloat16", help="policy dtype override (bfloat16 / float32 / none)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max_steps", type=int, default=None,
                    help="episode budget (env.episode_length); default = lerobot's suite default")
    ap.add_argument("--limit", type=int, default=None, help="run at most N new episodes")
    ap.add_argument("--obs_size", type=int, default=256, help="LIBERO camera height = width")
    ap.add_argument("--obs_type", default="pixels_agent_pos")
    ap.add_argument("--tf32", type=int, default=0)
    ap.add_argument("--cudnn_benchmark", type=int, default=1, help="lerobot-eval sets True")
    ap.add_argument("--save_video_every", type=int, default=0, help="mp4 of every N-th episode (0 = off)")
    ap.add_argument("--global_seed_once", type=int, default=None,
                    help="lerobot-eval seeding: set_seed(S) once before building the policy, no per-episode seed")
    ap.add_argument("--retry_errors", action="store_true")
    ap.add_argument("--policy_overrides", default="", help="extra draccus overrides, ';'-separated")
    ap.add_argument("--monitor_stride", type=int, default=0,
                    help="shadow (monitoring-only, not executed) policy calls every S env steps after each "
                         "executed call while its actions are still queued; 0 = off")
    ap.add_argument("--replan", action="store_true", help="allow a plan.jsonl that differs from the existing one")
    ap.add_argument("--device", default="cuda", help="cuda (campaigns) or cpu (code-path checks only)")
    ap.add_argument("--rename_map", default="{}",
                    help="JSON observation rename map, as lerobot-eval's --rename_map (validate_checkpoint, "
                         "make_policy, preprocessor override)")
    ap.add_argument("--chunk_hook", default="auto", choices=["auto", "predict_action_chunk", "_get_action_chunk"],
                    help="policy method that is recorded as one call (auto: _get_action_chunk if the policy has it)")
    args = ap.parse_args(argv)

    os.environ.setdefault("TQDM_DISABLE", "1")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    log = logging.getLogger("wm.rollout")

    from wm import runinfo

    libero_paths = runinfo.check_libero_paths(RUN_DIR)

    import torch
    from lerobot.configs.policies import PreTrainedConfig
    from lerobot.envs import make_env_pre_post_processors
    from lerobot.envs.configs import LiberoEnvConfig
    from lerobot.envs.utils import validate_checkpoint
    from lerobot.policies import make_policy, make_pre_post_processors
    from lerobot.scripts.lerobot_eval import rollout
    from lerobot.utils.constants import ACTION
    from lerobot.utils.random_utils import set_seed

    out = Path(args.out)
    (out / "episodes").mkdir(parents=True, exist_ok=True)
    if args.save_video_every:
        (out / "videos").mkdir(exist_ok=True)
    jl = out / "episodes.jsonl"
    done_keys = load_done_keys(jl, args.retry_errors)

    tasks, inits, seeds = parse_range(args.tasks), parse_range(args.inits), parse_range(args.seeds)
    plan = [(s, i, t) for s in seeds for i in inits for t in tasks]
    todo = [(s, i, t) for (s, i, t) in plan if episode_key(args.suite, t, s, i) not in done_keys]
    if args.limit is not None:
        todo = todo[: args.limit]
    log.info("plan %d episodes, %d already in %s, running %d", len(plan), len(plan) - len(
        [p for p in plan if episode_key(args.suite, p[2], p[0], p[1]) not in done_keys]), jl, len(todo))
    # plan.jsonl: every planned key of this output dir, in run order (init-major), for completeness checks
    plan_lines = [json.dumps({"key": episode_key(args.suite, t, s, i), "suite": args.suite, "task_id": t,
                              "init": i, "seed": s}) for (s, i, t) in plan]
    plan_path = out / "plan.jsonl"
    if plan_path.exists() and plan_path.read_text().splitlines() != plan_lines and not args.replan:
        raise SystemExit(f"{plan_path} exists with a different plan; pass --replan to overwrite")
    plan_path.write_text("\n".join(plan_lines) + "\n")
    stop_file = out / "STOP"
    if not todo:
        return 0

    # ---- backends, as eval_main ----
    device = args.device
    rename_map = json.loads(args.rename_map)
    on_cuda = device == "cuda"
    torch.backends.cudnn.benchmark = bool(args.cudnn_benchmark)
    torch.backends.cuda.matmul.allow_tf32 = bool(args.tf32)
    torch.backends.cudnn.allow_tf32 = bool(args.tf32)
    if args.global_seed_once is not None:
        set_seed(args.global_seed_once)

    # ---- env config ----
    env_kwargs = dict(task=args.suite, observation_height=args.obs_size, observation_width=args.obs_size,
                      obs_type=args.obs_type)
    if args.max_steps is not None:
        env_kwargs["episode_length"] = args.max_steps
    env_cfg = LiberoEnvConfig(**env_kwargs)

    # ---- policy config + policy + processors ----
    local_path, repo_id, revision = resolve_policy_path(args.policy_path, args.revision)
    overrides = [f"--device={device}"]
    if args.dtype and args.dtype.lower() != "none":
        overrides.append(f"--dtype={args.dtype}")
    if args.n_action_steps is not None:
        overrides.append(f"--n_action_steps={args.n_action_steps}")
    overrides += [o for o in args.policy_overrides.split(";") if o.strip()]
    cfg = PreTrainedConfig.from_pretrained(local_path, cli_overrides=overrides)
    cfg.pretrained_path = Path(local_path)

    env_pre, env_post = make_env_pre_post_processors(env_cfg=env_cfg, policy_cfg=cfg)
    probe_env = env_cfg.create_env(task_group=args.suite, task_id=tasks[0], n_envs=1)
    max_steps_env = int(probe_env.call("_max_episode_steps")[0])
    validate_checkpoint(probe_env.descriptor, cfg, rename_map, env_preprocessor=env_pre,
                        env_postprocessor=env_post)
    probe_env.close()

    t_load = time.time()
    policy = make_policy(cfg=cfg, env_cfg=env_cfg, rename_map=rename_map)
    policy.eval()
    preprocessor, postprocessor = make_pre_post_processors(
        policy_cfg=cfg, pretrained_path=cfg.pretrained_path, pretrained_revision=None,
        preprocessor_overrides={"device_processor": {"device": str(cfg.device)},
                                "rename_observations_processor": {"rename_map": rename_map}},
    )
    t_load = time.time() - t_load
    pdtypes = {}
    for p in policy.parameters():
        pdtypes[str(p.dtype)] = pdtypes.get(str(p.dtype), 0) + p.numel()
    chunk_size = int(getattr(cfg, "chunk_size", -1))
    n_action_steps = int(getattr(cfg, "n_action_steps", -1))
    static = {
        "policy_path": args.policy_path, "policy_local_path": local_path, "policy_repo": repo_id,
        "policy_revision": revision, "policy_type": cfg.type, "n_action_steps": n_action_steps,
        "chunk_size": chunk_size, "dtype": str(cfg.dtype).replace("torch.", ""),
        "param_dtypes": pdtypes, "tf32": bool(args.tf32), "cudnn_benchmark": bool(args.cudnn_benchmark),
        "obs_size": args.obs_size, "obs_type": args.obs_type, "max_steps": max_steps_env,
        "global_seed_once": args.global_seed_once, "monitor_stride": args.monitor_stride,
        "versions": runinfo.versions(), "gpu": os.environ.get("CUDA_VISIBLE_DEVICES"),
        **(runinfo.gpu_identity() if on_cuda else {"gpu_index": None, "gpu_uuid": None, "gpu_name": None}),
        **runinfo.host_info(),
    }
    if not on_cuda or rename_map:  # extra fields only off the default (Cosmos3 campaign) path
        static.update({"device": device, "rename_map": rename_map})
    log.info("policy %s rev %s type %s chunk %d n_action_steps %d dtype %s params %s load %.1fs",
             repo_id or local_path, revision, cfg.type, chunk_size, n_action_steps, cfg.dtype, pdtypes, t_load)
    log.info("max_steps per episode = %d (lerobot suite default unless --max_steps); libero paths %s",
             max_steps_env, libero_paths)
    log.info("static %s", json.dumps(static))
    (out / f"run_static_{os.getpid()}.json").write_text(json.dumps(static, indent=2))

    sampler = runinfo.GpuMemSampler(period=5.0).start()
    rec = EpisodeRecorder(video=False, monitor_stride=args.monitor_stride, device=device, chunk_hook=args.chunk_hook)
    rec.wrap_policy(policy)
    log.info("recording calls of policy.%s", rec.chunk_hook_used)
    if rec.chunk_hook_used != "predict_action_chunk":
        static["chunk_hook"] = rec.chunk_hook_used
    n_run = 0
    for (seed, init, task_id) in todo:
        if stop_file.exists():
            log.info("STOP file %s found: stopping before the next episode", stop_file)
            break
        key = episode_key(args.suite, task_id, seed, init)
        video = bool(args.save_video_every) and (n_run % args.save_video_every == 0)
        rec.video = video
        rec.reset()
        t0 = time.time()
        base = {"key": key, "suite": args.suite, "task_id": task_id, "init": init, "seed": seed}
        env = None
        try:
            env = env_cfg.create_env(task_group=args.suite, task_id=task_id, n_envs=1)
            lib = env._envs[0]
            if not hasattr(lib, "init_state_id"):
                raise RuntimeError("sub-env has no init_state_id (not a LeRobot LiberoEnv?)")
            lib.init_state_id = init
            rec.lib = lib
            instruction = lib.task_description
            nseed = noise_seed_of(seed, init, instruction)
            env_seed = init
            rec.noise_seed = nseed
            if on_cuda:
                torch.cuda.reset_peak_memory_stats()
            if args.global_seed_once is None:
                set_seed(nseed)
            ret = rollout(env=env, policy=policy, env_preprocessor=env_pre, env_postprocessor=env_post,
                          preprocessor=preprocessor, postprocessor=postprocessor, seeds=[env_seed],
                          render_callback=rec.on_env, max_episode_steps=None)
            actions = ret[ACTION][0].numpy().astype(np.float32)  # (T, 7) executed
            succ = ret["success"][0].numpy().astype(bool)
            done = ret["done"][0].numpy().astype(bool)
            T = actions.shape[0]
            if rec.n_steps != T:
                raise RuntimeError(f"recorder saw {rec.n_steps} env steps, rollout returned {T}")
            # chunks: raw (model output, normalized), unnormalized (postprocessor), env-space (env postprocessor)
            raw = np.concatenate(rec.calls_raw, axis=0).astype(np.float32)  # (C, H, D)
            with torch.inference_mode():
                un = postprocessor(torch.from_numpy(raw).to(device))
                un_np = un.detach().float().cpu().numpy()
                env_chunk = env_post({ACTION: un.to("cpu") if hasattr(un, "to") else un})[ACTION]
                env_np = env_chunk.detach().float().cpu().numpy()
            call_t = np.asarray(rec.calls_t, dtype=np.int32)
            executed = np.asarray(rec.calls_executed, dtype=bool)
            # env steps executed from each call (n_action_steps, the last one shorter; 0 for shadow calls), and
            # check: executed action at step k == env-space chunk entry of the executed call that produced it
            na = n_action_steps
            exec_steps = np.zeros(len(call_t), dtype=np.int32)
            exec_from_chunk = np.full_like(actions, np.nan)
            for c, t in enumerate(call_t):
                if not executed[c]:
                    continue
                k = min(na, T - t)
                exec_steps[c] = k
                exec_from_chunk[t:t + k] = env_np[c, :k]
            if exec_steps.sum() != T or np.isnan(exec_from_chunk).any():
                raise RuntimeError(f"executed calls cover {exec_steps.sum()} of {T} steps")
            exec_check = float(np.nanmax(np.abs(exec_from_chunk - actions))) if T else float("nan")
            first_succ = int(np.argmax(succ)) if succ.any() else -1
            success = bool(succ.any())
            end_reason = "success" if success else ("max_steps" if T >= max_steps_env else "terminated")
            npz = {
                "key": np.array(key), "call_t": call_t, "chunk_raw": raw, "chunk_unnorm": un_np.astype(np.float32),
                "chunk_env": env_np.astype(np.float32), "infer_ms": np.asarray(rec.calls_ms, dtype=np.float32),
                "call_executed": executed, "call_exec_steps": exec_steps,
                "call_shadow_seed": np.asarray(rec.calls_shadow_seed, dtype=np.int64),
                "action": actions, "eef_pos": np.stack(rec.eef_pos), "eef_quat_xyzw": np.stack(rec.eef_quat),
                "gripper_qpos": np.stack(rec.grip_qpos), "done": done, "success": succ,
                "sim_state_reset": rec.sim_state_reset, "model_body_pos": rec.body_pos,
                "model_body_quat": rec.body_quat,
            }
            tmp = out / "episodes" / (key_to_fname(key) + ".tmp.npz")
            np.savez_compressed(tmp, **npz)
            os.replace(tmp, out / "episodes" / key_to_fname(key))
            if video and rec.frames:
                from lerobot.utils.io_utils import write_video

                write_video(str(out / "videos" / key_to_fname(key).replace(".npz", ".mp4")), rec.frames, fps=20)
            ms = np.asarray(rec.calls_ms)
            r = {
                **base, "task_instruction": instruction, "noise_seed": nseed, "env_seed": env_seed,
                "success": success, "first_success_step": first_succ, "n_env_steps": T,
                "n_calls": int(len(call_t)), "n_exec_calls": int(executed.sum()),
                "n_shadow_calls": int((~executed).sum()), "end_reason": end_reason, "wall_s": round(time.time() - t0, 2),
                "mean_infer_ms": float(ms.mean()), "median_infer_ms": float(np.median(ms)),
                "actions_md5": hashlib.md5(actions.tobytes()).hexdigest(),
                "exec_vs_chunk_maxabs": exec_check, "first_frame_md5": rec.first_frame_md5,
                "sim_state_md5": hashlib.md5(rec.sim_state_reset.tobytes()).hexdigest(),
                "body_pos_md5": hashlib.md5(rec.body_pos.tobytes()).hexdigest(),
                "torch_peak_alloc_mib": round(torch.cuda.max_memory_allocated() / 2**20, 1) if on_cuda else None,
                "torch_peak_reserved_mib": round(torch.cuda.max_memory_reserved() / 2**20, 1) if on_cuda else None,
                "nvsmi_proc_mib_max_sampled": sampler.max_mib, "nvsmi_proc_mib_now": runinfo.process_gpu_mib(),
                "time": runinfo.now(), **static,
            }
            append_jsonl(jl, r)
            log.info("%s success=%s steps=%d calls=%d infer median %.0f ms wall %.1fs exec_check %.2e mem %s MiB",
                     key, success, T, len(call_t), np.median(ms), r["wall_s"], exec_check, sampler.max_mib)
        except Exception as e:  # record and continue (abort on CUDA errors: they poison the process)
            tb = traceback.format_exc()
            log.error("%s FAILED: %s", key, tb)
            append_jsonl(jl, {**base, "error": f"{type(e).__name__}: {e}", "traceback": tb[-4000:],
                              "wall_s": round(time.time() - t0, 2), "time": runinfo.now(), **static})
            if "CUDA" in str(e) or isinstance(e, torch.cuda.OutOfMemoryError):
                log.error("CUDA error: aborting the process")
                sampler.stop()
                return 3
        finally:
            if env is not None:
                try:
                    env.close()
                except Exception:
                    pass
        n_run += 1
    sampler.stop()
    log.info("done: %d episodes run; peak nvidia-smi per-process %d MiB, torch max alloc %.0f MiB",
             n_run, sampler.max_mib, torch.cuda.max_memory_allocated() / 2**20 if on_cuda else -1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
