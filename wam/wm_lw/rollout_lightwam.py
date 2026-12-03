"""Single-process, resumable Light-WAM LIBERO rollout harness ([exp-lw]); record format = wm/rollout_lerobot.py.

Official evaluation logic, imported, not re-implemented (third_party/Light-WAM @ db7d05e,
experiments/libero/eval_libero_single.py, imported as module E):
  * config: hydra compose of configs/sim_libero.yaml with ckpt=..., EVALUATION.task_suite_name=...,
    EVALUATION.device=..., then E._maybe_apply_training_run_config (= eval_libero.sh's USE_TRAINING_RUN_CONFIG=true:
    model / data / mixed_precision / eval_num_inference_steps from the checkpoint's own config.yaml);
  * model / processor exactly as E.eval_single_process: set_global_seed(cfg.seed), instantiate(cfg.model,
    model_dtype=bf16, device), E._load_model_checkpoint, .to(device).eval(), E._resolve_dataset_stats_path,
    instantiate(cfg.data.train.processor).eval().set_normalizer_from_stats(...), action_horizon = num_frames - 1 = 32,
    input 224 x 448 (video_size);
  * env: E.get_libero_env(task, LIBERO_ENV_RESOLUTION=256, seed) (OffScreenRenderEnv + env.seed(seed));
  * the episode itself is E.run_single_episode(...) UNCHANGED: env.reset(), env.set_init_state(init_states[i]),
    30 no-op steps, query every replan_steps = 10 steps (E._predict_action_chunk: images flipped [::-1, ::-1],
    resized 224 x 224 per camera, concatenated horizontally, normalised to [-1, 1]; state = eef pos + axis-angle +
    gripper qpos, min/max-normalised; model.infer_action; min/max de-normalisation; gripper g -> -(2g - 1) -> sign),
    at most 700 policy steps for libero_10 (E._get_max_steps), success = LIBERO's done.
ONE deviation from the official code path (needed to avoid the 11.4 GB UMT5 encoder; documented in
rounds/02/lightwam_feasibility.md): cfg.model.load_text_encoder = False, and the per-task prompt context comes from the
released text cache (l1ziang/lightwam-offline-cache text_embeds_cache/libero, file
sha256(DEFAULT_PROMPT.format(task)).t5_len128.wan21t2v13b.pt) transformed exactly as the training dataset does
(robot_video_dataset.py:799-802: context[~mask] = 0, mask = ones), passed through run_single_episode's own
cached_prompt_context / cached_prompt_context_mask arguments (the path of EVALUATION.preencode_prompt_context=true).

Recording (instance wrappers only; the official functions are untouched):
  * E._predict_action_chunk (module attribute, looked up by run_single_episode at call time): call step, wall time
    (CUDA-synchronised), returned env-space chunk (32 x 7) = chunk_env;
  * model.infer_action: the model output before de-normalisation (32 x 7) = chunk_raw; chunk_unnorm =
    E._denormalize_action(chunk_raw) (the official function; chunk_env = its gripper transform, checked per call);
  * env.step / env.set_init_state / env.reset: executed action, done, eef pos / quat (xyzw) / gripper qpos from the
    returned obs, sim state and MuJoCo model body_pos / body_quat right after set_init_state.
Time index: policy step t = env.step calls after the 30 no-op steps; call_t = 0, 10, 20, ...; the arrays eef_* have
T + 1 rows, row 0 = the observation of the first query (after the no-op steps); n_env_steps = T policy steps.

Scene / seed protocol (one episode = key `<suite>/<task_id>|seed<s>|init<i>`), always a FRESH env object:
  * --scene_mode lerobot (default): the reset sequence of LeRobot's LiberoEnv used by the Cosmos3 / SmolVLA arms
    (construct; _ensure_env's env.reset(); reset(seed=i) = env.seed(i) + env.reset(); set_init_state): here one
    env.reset() + env.seed(i) before run_single_episode's own env.reset(). LIBERO's fixture poses depend on the
    number of resets of the env object, not only on the seed; with this sequence model body_pos of (task, init) is
    bit-identical to the Cosmos3 records (checked on kitchen task 3, rounds/02/lightwam_feasibility.md);
  * --scene_mode official: env.seed(42) (cfg.seed) and i extra env.reset() calls before run_single_episode's own
    reset: the global-numpy-RNG path of the official script's trial i (one env per task, seeded once, reset per trial),
    exact if an episode itself draws nothing from the global numpy RNG (recorded per episode: np_rng_untouched).
  * noise seed = zlib.crc32(f"{s}|{i}|{instruction}") % 2**31, applied with Light-WAM's set_global_seed (python,
    numpy, torch CPU + CUDA) BEFORE the env is built (the env seed then re-seeds numpy for the scene). In the released
    LIBERO-10 configuration the model draws no random numbers at all: infer_action's state-fusion branch is one
    deterministic forward pass (lightwam.py:2309-2356 discards seed / num_inference_steps / sampler). The seed is
    recorded and applied anyway; --check_seed_independence verifies the claim on the first query.
Outputs in --out DIR: plan.jsonl (written at launch), episodes.jsonl (one line per episode, appended + fsynced),
episodes/<key>.npz, run_static_<pid>.json; a <out>/STOP file is honoured between episodes.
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
LW_ROOT = os.path.join(RUN_DIR, "third_party", "Light-WAM")
LIBERO_ROOT = os.path.join(RUN_DIR, "third_party", "LIBERO")
W = os.path.join(RUN_DIR, "weights", "lightwam")
DEFAULT_CKPT = os.path.join(W, "lightwam-checkpoints", "lightwam_libero_10", "checkpoints", "weights", "step_080000.pt")
DEFAULT_TEXT_CACHE = os.path.join(W, "text_embeds_cache", "libero")
POLICY_REPO = "l1ziang/lightwam-checkpoints"
POLICY_REVISION = "7cc8593fb95423a9cfbb93f82c95c2fa7d5357bd"
CODE_COMMIT = "db7d05e724f3eac2d4f0c9c3ac727fe93a44d727"
OFFICIAL_ENV_SEED = 42  # cfg.seed (configs/train.yaml), used by get_libero_env in the official script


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


def versions() -> dict:
    import importlib.metadata as md

    out = {}
    for name in ("mujoco", "robosuite", "torch", "torchvision", "triton", "transformers", "numpy", "bddl", "gym",
                 "hydra-core", "omegaconf", "accelerate", "safetensors", "lightwam", "pillow", "opencv-python"):
        try:
            out[name] = md.version(name)
        except md.PackageNotFoundError:
            out[name] = None
    out["libero"] = "official github.com/Lifelong-Robot-Learning/LIBERO @ 8f1084e3 (PYTHONPATH)"
    out["lightwam_code"] = CODE_COMMIT
    return out


def check_paths() -> dict:
    """Refuse to run if LIBERO or the Wan loader would read or write outside the run directory."""
    cfg_dir = os.environ.get("LIBERO_CONFIG_PATH", "")
    if not cfg_dir.startswith(RUN_DIR) or not (Path(cfg_dir) / "config.yaml").exists():
        raise RuntimeError(f"LIBERO_CONFIG_PATH={cfg_dir!r} must hold config.yaml inside {RUN_DIR}; source wm_env.sh")
    base = os.environ.get("DIFFSYNTH_MODEL_BASE_PATH", "")
    if not base.startswith(RUN_DIR):
        raise RuntimeError(f"DIFFSYNTH_MODEL_BASE_PATH={base!r} is not inside {RUN_DIR}")
    if os.environ.get("DIFFSYNTH_SKIP_DOWNLOAD", "").lower() != "true":
        raise RuntimeError("DIFFSYNTH_SKIP_DOWNLOAD must be true (the loader's default source is ModelScope)")
    import libero.libero as L

    if not os.path.realpath(L.__file__).startswith(os.path.realpath(LIBERO_ROOT)):
        raise RuntimeError(f"libero imported from {L.__file__}, expected the official clone {LIBERO_ROOT}")
    paths = {k: os.path.realpath(L.get_libero_path(k)) for k in ("bddl_files", "init_states", "assets")}
    for k, p in paths.items():
        if not p.startswith(RUN_DIR) or not os.path.exists(p):
            raise RuntimeError(f"LIBERO {k} resolves to {p} (outside the run dir or missing)")
    return paths


def load_text_context(cache_dir: str, task_description: str, prompt_template: str, context_len: int):
    """Released T5 text cache -> (context [1, L, D] bf16 cpu, mask [1, L] bool), transformed as in training
    (robot_video_dataset.py:799-802) == the output form of LightWAM.encode_prompt (lightwam.py:1002-1007)."""
    import torch

    prompt = prompt_template.format(task=task_description)
    h = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
    path = os.path.join(cache_dir, f"{h}.t5_len{context_len}.wan21t2v13b.pt")
    payload = torch.load(path, map_location="cpu")
    context = payload["context"].clone()
    mask = payload["mask"].bool()
    if context.shape != (context_len, 4096) or mask.shape != (context_len,):
        raise ValueError(f"unexpected cache shapes {tuple(context.shape)} {tuple(mask.shape)} in {path}")
    context[~mask] = 0.0
    mask = torch.ones_like(mask)
    return context.unsqueeze(0), mask.unsqueeze(0), path, int(payload["mask"].bool().sum())


class Recorder:
    """Per-episode recording through instance wrappers on the env, the model and E._predict_action_chunk."""

    def __init__(self, num_steps_wait: int, on_cuda: bool):
        self.num_steps_wait = num_steps_wait
        self.on_cuda = on_cuda
        self.reset()

    def reset(self):
        self.n_total_steps = 0
        self.n_resets = 0
        self.actions, self.dones = [], []
        self.eef_pos, self.eef_quat, self.grip = [], [], []
        self.calls_t, self.calls_raw, self.calls_env, self.calls_ms = [], [], [], []
        self.sim_state_reset = self.body_pos = self.body_quat = None
        self.first_obs_md5 = None
        self.np_state_after_init = None
        self._pending_raw = None

    def _push_robot_state(self, obs):
        self.eef_pos.append(np.asarray(obs["robot0_eef_pos"], dtype=np.float64).copy())
        self.eef_quat.append(np.asarray(obs["robot0_eef_quat"], dtype=np.float64).copy())  # xyzw (robosuite)
        self.grip.append(np.asarray(obs["robot0_gripper_qpos"], dtype=np.float64).copy())

    def wrap_env(self, env):
        rec = self
        orig_step, orig_init, orig_reset = env.step, env.set_init_state, env.reset

        def reset(*a, **k):
            rec.n_resets += 1
            return orig_reset(*a, **k)

        def set_init_state(init_state):
            obs = orig_init(init_state)
            rec.sim_state_reset = np.asarray(env.get_sim_state(), dtype=np.float64).copy()
            model = env.sim.model
            rec.body_pos = np.asarray(model.body_pos, dtype=np.float64).copy()
            rec.body_quat = np.asarray(model.body_quat, dtype=np.float64).copy()
            rec.np_state_after_init = np.random.get_state()
            return obs

        def step(action):
            obs, reward, done, info = orig_step(action)
            rec.n_total_steps += 1
            if rec.n_total_steps == rec.num_steps_wait:  # observation of the first policy query
                rec._push_robot_state(obs)
                h = hashlib.md5()
                for k in ("agentview_image", "robot0_eye_in_hand_image"):
                    h.update(np.ascontiguousarray(obs[k]).tobytes())
                rec.first_obs_md5 = h.hexdigest()
            elif rec.n_total_steps > rec.num_steps_wait:
                rec.actions.append(np.asarray(action, dtype=np.float32).copy())
                rec.dones.append(bool(done))
                rec._push_robot_state(obs)
            return obs, reward, done, info

        env.reset, env.set_init_state, env.step = reset, set_init_state, step
        return env

    def wrap_model(self, model):
        orig = model.infer_action
        rec = self

        def infer_action(*a, **k):
            pred = orig(*a, **k)
            rec._pending_raw = pred["action"].detach().to("cpu", dtype=__import__("torch").float32).numpy().copy()
            return pred

        model.infer_action = infer_action
        return model

    def wrap_predict(self, E, orig_predict):
        import torch

        rec = self

        def _predict_action_chunk(*a, **k):
            if rec.on_cuda:
                torch.cuda.synchronize()
            t0 = time.perf_counter()
            out = orig_predict(*a, **k)
            if rec.on_cuda:
                torch.cuda.synchronize()
            dt = (time.perf_counter() - t0) * 1000.0
            action_chunk = out[0]
            if rec._pending_raw is None:
                raise RuntimeError("model.infer_action was not called inside _predict_action_chunk")
            rec.calls_t.append(rec.n_total_steps - rec.num_steps_wait)
            rec.calls_raw.append(rec._pending_raw)
            rec.calls_env.append(np.asarray(action_chunk, dtype=np.float32).copy())
            rec.calls_ms.append(dt)
            rec._pending_raw = None
            return out

        E._predict_action_chunk = _predict_action_chunk


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ckpt", default=DEFAULT_CKPT)
    ap.add_argument("--text_cache", default=DEFAULT_TEXT_CACHE)
    ap.add_argument("--suite", default="libero_10")
    ap.add_argument("--tasks", default="0-9")
    ap.add_argument("--inits", default="0-49")
    ap.add_argument("--seeds", default="0")
    ap.add_argument("--out", required=True)
    ap.add_argument("--device", default="cuda", help="cuda (campaigns) or cpu (code-path checks only)")
    ap.add_argument("--scene_mode", default="lerobot", choices=["lerobot", "official"])
    ap.add_argument("--limit", type=int, default=None, help="run at most N new episodes")
    ap.add_argument("--max_calls", type=int, default=None,
                    help="DEBUG ONLY (CPU checks): stop an episode after N policy queries (end_reason "
                         "'debug_max_calls', success null); never use in a campaign directory")
    ap.add_argument("--save_video_every", type=int, default=0, help="official rollout mp4 of every N-th episode")
    ap.add_argument("--check_seed_independence", action="store_true",
                    help="before the first episode: two infer_action calls on the same observation under different "
                         "global seeds must give bit-identical chunks (logged; abort if not)")
    ap.add_argument("--cpu_fp32", action="store_true",
                    help="CPU checks only: run the model in float32 (mixed_precision=no) instead of the official bf16")
    ap.add_argument("--retry_errors", action="store_true")
    ap.add_argument("--replan", action="store_true", help="allow a plan.jsonl that differs from the existing one")
    args = ap.parse_args(argv)

    os.environ.setdefault("TQDM_DISABLE", "1")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    log = logging.getLogger("wm_lw.rollout")

    out = Path(args.out)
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

    # ---- imports of the official code (sys.path as scripts/eval_libero.sh: REPO/src, REPO, LIBERO_ROOT) ----
    for p in (LIBERO_ROOT, LW_ROOT, os.path.join(LW_ROOT, "src")):
        if p not in sys.path:
            sys.path.insert(0, p)
    paths = check_paths()
    import torch
    from hydra import compose, initialize_config_dir
    from hydra.utils import instantiate

    import experiments.libero.eval_libero_single as E
    from lightwam.datasets.lerobot.utils.normalizer import load_dataset_stats_from_json
    from lightwam.utils.pytorch_utils import set_global_seed
    from libero.libero import benchmark

    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from wm import runinfo  # read-only use of [exp-c3]'s GPU identity / memory helpers

    device = args.device
    on_cuda = device.startswith("cuda")
    with initialize_config_dir(config_dir=os.path.join(LW_ROOT, "configs"), version_base="1.3"):
        cfg = compose(config_name="sim_libero", overrides=[
            f"ckpt={args.ckpt}", f"EVALUATION.task_suite_name={args.suite}", f"EVALUATION.device={device}"])
    cfg = E._maybe_apply_training_run_config(cfg)
    cfg.model.load_text_encoder = False  # [exp-lw] the ONE deviation: released text cache instead of UMT5 (see doc)
    if args.cpu_fp32:  # CPU code-path checks only: this CPU has no bf16 units and bf16 kernels run single-threaded
        if on_cuda:
            raise SystemExit("--cpu_fp32 is for CPU checks only")
        cfg.mixed_precision = "no"
    if cfg.get("seed") is not None:
        set_global_seed(int(cfg.seed), get_worker_init_fn=False)
    E._validate_visualize_future_video_cfg(cfg)
    if bool(cfg.EVALUATION.get("visualize_future_video", False)) or int(cfg.EVALUATION.get("env_num", 1)) != 1:
        raise SystemExit("unexpected EVALUATION settings")
    model_device = E._resolve_eval_device(cfg)
    model_dtype = E._mixed_precision_to_model_dtype(cfg.get("mixed_precision", "bf16"))
    t_load = time.time()
    model = instantiate(cfg.model, model_dtype=model_dtype, device=model_device)
    E._load_model_checkpoint(model, str(cfg.ckpt))
    model = model.to(model_device).eval()
    if not model.uses_state_fusion_action_expert():
        raise SystemExit("expected the released state-fusion action expert configuration")
    stats_path = E._resolve_dataset_stats_path(cfg)
    processor = instantiate(cfg.data.train.processor).eval()
    processor.set_normalizer_from_stats(load_dataset_stats_from_json(str(stats_path)))
    t_load = time.time() - t_load
    ah_cfg = cfg.EVALUATION.get("action_horizon", None)
    action_horizon = int(cfg.data.train.num_frames) - 1 if ah_cfg is None else int(ah_cfg)
    input_h, input_w = (int(x) for x in cfg.data.train.get("video_size", [224, 224]))
    replan_steps = int(cfg.EVALUATION.get("replan_steps", 5))
    num_steps_wait = int(cfg.EVALUATION.get("num_steps_wait", 5))
    max_steps = E._get_max_steps(args.suite)
    context_len = int(cfg.data.train.get("context_len", 128))
    pdtypes = {}
    for p in model.parameters():
        pdtypes[str(p.dtype)] = pdtypes.get(str(p.dtype), 0) + p.numel()
    official_predict = E._predict_action_chunk
    static = {
        "policy_type": "lightwam", "policy_path": args.ckpt, "policy_local_path": args.ckpt,
        "policy_repo": POLICY_REPO, "policy_revision": POLICY_REVISION, "policy_file": "lightwam_libero_10/checkpoints/"
        "weights/step_080000.pt", "policy_code_commit": CODE_COMMIT, "n_action_steps": replan_steps,
        "chunk_size": action_horizon, "dtype": str(model_dtype).replace("torch.", ""), "param_dtypes": pdtypes,
        "obs_size": 256, "model_input_hw": [input_h, input_w], "num_steps_wait": num_steps_wait,
        "max_steps": max_steps, "monitor_stride": 0, "scene_mode": args.scene_mode,
        "binarize_gripper": bool(cfg.EVALUATION.get("binarize_gripper", False)),
        "text_context": "released cache (load_text_encoder=false)", "device": device,
        "versions": versions(), "gpu": os.environ.get("CUDA_VISIBLE_DEVICES"),
        **(runinfo.gpu_identity() if on_cuda else {"gpu_index": None, "gpu_uuid": None, "gpu_name": None}),
        **runinfo.host_info(), "libero_paths": paths, "debug_max_calls": args.max_calls,
    }
    log.info("Light-WAM %s rev %s chunk %d replan %d wait %d max_steps %d dtype %s params %s load %.1fs",
             args.ckpt, POLICY_REVISION, action_horizon, replan_steps, num_steps_wait, max_steps, model_dtype,
             pdtypes, t_load)
    log.info("static %s", json.dumps(static))
    (out / f"run_static_{os.getpid()}.json").write_text(json.dumps(static, indent=2))

    rec = Recorder(num_steps_wait=num_steps_wait, on_cuda=on_cuda)
    rec.wrap_model(model)
    rec.wrap_predict(E, official_predict)

    class _MaxCalls(Exception):
        pass

    if args.max_calls is not None:  # debug-only truncation, raised from inside the recorded predict wrapper
        recorded_predict = E._predict_action_chunk

        def limited(*a, **k):
            if len(rec.calls_t) >= args.max_calls:
                raise _MaxCalls()
            return recorded_predict(*a, **k)

        E._predict_action_chunk = limited

    bench = benchmark.get_benchmark_dict()[args.suite]()
    text_cache_ctx: dict[str, tuple] = {}
    sampler = runinfo.GpuMemSampler(period=5.0).start() if on_cuda else None
    if args.check_seed_independence:
        s0, i0, t0_ = todo[0]
        task = bench.get_task(t0_)
        env, desc = E.get_libero_env(task, E.LIBERO_ENV_RESOLUTION, i0)
        env.reset()
        obs = env.set_init_state(bench.get_task_init_states(t0_)[i0])
        ctx, msk, _, _ = load_text_context(args.text_cache, desc, E.DEFAULT_PROMPT, context_len)
        outs = []
        for sd in (1, 12345):
            set_global_seed(sd)
            a, _, _ = official_predict(obs=obs, task_description=desc, model=model, processor=processor, cfg=cfg,
                                       action_horizon=action_horizon, input_w=input_w, input_h=input_h,
                                       model_device=model_device, cached_prompt_context=ctx,
                                       cached_prompt_context_mask=msk)
            outs.append(np.asarray(a))
        E._safe_close_env(env)
        diff = float(np.max(np.abs(outs[0] - outs[1])))
        log.info("seed independence check (task %d init %d, seeds 1 vs 12345): max|diff| = %.3e", t0_, i0, diff)
        static["seed_independence_maxabs"] = diff
        if diff != 0.0:
            raise SystemExit("infer_action depends on the global seed: the record protocol must change")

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
            task = bench.get_task(task_id)
            instruction = task.language
            initial_states = bench.get_task_init_states(task_id)
            nseed = noise_seed_of(seed, init, instruction)
            set_global_seed(nseed)  # python / numpy / torch; the env seed below re-seeds numpy for the scene
            env_seed = init if args.scene_mode == "lerobot" else OFFICIAL_ENV_SEED
            env, task_description = E.get_libero_env(task, E.LIBERO_ENV_RESOLUTION, env_seed)  # env.seed inside
            if task_description != instruction:
                raise RuntimeError("task description mismatch")
            rec.wrap_env(env)
            if args.scene_mode == "official":
                for _ in range(init):  # resets of trials 0 .. init-1 of the official per-task loop
                    env.reset()
            else:  # LeRobot: _ensure_env() resets once after construction, then reset(seed) = seed(i) + reset
                env.reset()
                env.seed(init)
            if task_description not in text_cache_ctx:
                text_cache_ctx[task_description] = load_text_context(args.text_cache, task_description,
                                                                    E.DEFAULT_PROMPT, context_len)
            ctx, msk, ctx_path, n_tok = text_cache_ctx[task_description]
            if on_cuda:
                torch.cuda.reset_peak_memory_stats()
            truncated = False
            try:
                success, replay_images, _, _ = E.run_single_episode(
                    env=env, initial_state=initial_states[init], task_description=task_description, model=model,
                    processor=processor, cfg=cfg, episode_idx=init, action_horizon=action_horizon,
                    input_w=input_w, input_h=input_h, model_device=model_device,
                    cached_prompt_context=ctx, cached_prompt_context_mask=msk)
            except _MaxCalls:
                truncated, success, replay_images = True, None, []
            np_untouched = bool(rec.np_state_after_init is not None and all(
                np.array_equal(a, b) if isinstance(a, np.ndarray) else a == b
                for a, b in zip(rec.np_state_after_init, np.random.get_state())))
            actions = np.stack(rec.actions).astype(np.float32) if rec.actions else np.zeros((0, 7), np.float32)
            dones = np.asarray(rec.dones, dtype=bool)
            T = actions.shape[0]
            raw = np.stack(rec.calls_raw).astype(np.float32)  # (C, 32, 7) model output, normalised
            env_np = np.stack(rec.calls_env).astype(np.float32)  # (C, 32, 7) as executed (official transform)
            un_np = np.stack([E._denormalize_action(torch.from_numpy(r), processor)[0] for r in raw]).astype(np.float32)
            # the official post-processing of the de-normalised chunk must reproduce the executed chunk exactly
            chk = un_np.copy()
            chk[..., -1] = chk[..., -1] * 2 - 1
            chk = E.invert_gripper_action(chk)
            if static["binarize_gripper"]:
                chk[..., -1] = np.sign(chk[..., -1])
            post_check = float(np.max(np.abs(chk - env_np)))
            call_t = np.asarray(rec.calls_t, dtype=np.int32)
            C = len(call_t)
            executed = np.ones(C, dtype=bool)
            exec_steps = np.zeros(C, dtype=np.int32)
            exec_from_chunk = np.full_like(actions, np.nan)
            for c, t in enumerate(call_t):
                k = min(replan_steps, T - t)
                exec_steps[c] = max(k, 0)
                exec_from_chunk[t:t + k] = env_np[c, :k]
            if not truncated and (exec_steps.sum() != T or np.isnan(exec_from_chunk).any()):
                raise RuntimeError(f"executed calls cover {exec_steps.sum()} of {T} steps")
            exec_check = float(np.nanmax(np.abs(exec_from_chunk - actions))) if T else float("nan")
            succ_steps = dones.copy()
            first_succ = int(np.argmax(succ_steps)) if succ_steps.any() else -1
            if truncated:
                end_reason, success = "debug_max_calls", None
            else:
                success = bool(success)
                if success != bool(succ_steps.any()):
                    raise RuntimeError("run_single_episode success != recorded done")
                end_reason = "success" if success else ("max_steps" if T >= max_steps else "terminated")
            npz = {
                "key": np.array(key), "call_t": call_t, "chunk_raw": raw, "chunk_unnorm": un_np, "chunk_env": env_np,
                "infer_ms": np.asarray(rec.calls_ms, dtype=np.float32), "call_executed": executed,
                "call_exec_steps": exec_steps, "call_shadow_seed": np.full(C, -1, dtype=np.int64),
                "action": actions, "eef_pos": np.stack(rec.eef_pos), "eef_quat_xyzw": np.stack(rec.eef_quat),
                "gripper_qpos": np.stack(rec.grip), "done": dones, "success": succ_steps,
                "sim_state_reset": rec.sim_state_reset, "model_body_pos": rec.body_pos,
                "model_body_quat": rec.body_quat,
            }
            tmp = out / "episodes" / (key_to_fname(key) + ".tmp.npz")
            np.savez_compressed(tmp, **npz)
            os.replace(tmp, out / "episodes" / key_to_fname(key))
            if args.save_video_every and n_run % args.save_video_every == 0 and replay_images:
                vd = out / "videos"
                vd.mkdir(exist_ok=True)
                E.save_rollout_video(str(vd), replay_images, key_to_fname(key)[:-4], success=success,
                                     task_description=task_description)
            ms = np.asarray(rec.calls_ms)
            r = {
                **base, "task_instruction": instruction, "noise_seed": nseed, "env_seed": env_seed,
                "n_env_resets": rec.n_resets, "success": success, "first_success_step": first_succ,
                "n_env_steps": T, "n_calls": C, "n_exec_calls": C, "n_shadow_calls": 0, "end_reason": end_reason,
                "wall_s": round(time.time() - t0, 2), "mean_infer_ms": float(ms.mean()),
                "median_infer_ms": float(np.median(ms)), "actions_md5": hashlib.md5(actions.tobytes()).hexdigest(),
                "exec_vs_chunk_maxabs": exec_check, "postproc_check_maxabs": post_check,
                "first_frame_md5": rec.first_obs_md5,
                "sim_state_md5": hashlib.md5(rec.sim_state_reset.tobytes()).hexdigest(),
                "body_pos_md5": hashlib.md5(rec.body_pos.tobytes()).hexdigest(),
                "np_rng_untouched_during_episode": np_untouched, "text_cache_file": os.path.basename(ctx_path),
                "text_tokens": n_tok,
                "torch_peak_alloc_mib": round(torch.cuda.max_memory_allocated() / 2**20, 1) if on_cuda else None,
                "torch_peak_reserved_mib": round(torch.cuda.max_memory_reserved() / 2**20, 1) if on_cuda else None,
                "nvsmi_proc_mib_max_sampled": sampler.max_mib if sampler else None,
                "nvsmi_proc_mib_now": runinfo.process_gpu_mib() if on_cuda else None,
                "time": runinfo.now(), **static,
            }
            append_jsonl(jl, r)
            log.info("%s success=%s steps=%d calls=%d infer median %.0f ms wall %.1fs exec_check %.2e post %.2e "
                     "np_untouched %s mem %s MiB", key, success, T, C, np.median(ms), r["wall_s"], exec_check,
                     post_check, np_untouched, sampler.max_mib if sampler else None)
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
                E._safe_close_env(env)
        n_run += 1
    if sampler:
        sampler.stop()
    log.info("done: %d episodes run; peak nvidia-smi per-process %s MiB, torch max alloc %.0f MiB", n_run,
             sampler.max_mib if sampler else None, torch.cuda.max_memory_allocated() / 2**20 if on_cuda else -1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
