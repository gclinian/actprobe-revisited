"""Resumable Cosmos Policy RoboCasa rollout harness ([exp-cp]); output format follows wm/rollout_lerobot.py.

The policy, the environment and the episode loop are the OFFICIAL code, called unchanged:
  * model: cosmos_utils.get_model(cfg) (official loader; patches 0001/0002 only avoid gated downloads),
  * env:   run_robocasa_eval.create_robocasa_env(cfg, seed=cfg.seed * trial * 256, episode_idx=trial), env.reset(),
           instruction = env.get_ep_meta()["lang"]   (exactly the body of run_robocasa_eval.run_task),
  * loop:  run_robocasa_eval.run_episode(...)       (10 zero-action wait steps, query when the action queue is
           empty, execute num_open_loop_steps actions, stop at the first env._check_success(), cap TASK_MAX_STEPS).
What differs from run_task: the trial loop is ours (plan of keys, skip finished keys, STOP file), the official
mp4 videos are not written (optional --save_video_every), and global RNGs are seeded once per process with
set_seed_everywhere(seed) like eval_robocasa (the smoke checks that a resumed trial is bit-identical).

Recording hooks (no change to what the policy computes):
  * cosmos_utils.unnormalize_actions  -> raw normalised model output of every query (chunk_raw, (H, 7));
  * run_robocasa_eval.get_action       -> un-normalised chunk (chunk_unnorm, (H, 7)), value prediction, time;
  * env.step                            -> every executed env action (12-D) and the robot state after the step.
chunk_env = chunk_unnorm padded with the mobile-base part [0, 0, 0, 0, -1] that run_episode appends, i.e. the
12-D actions the env consumes.  Episode key: robocasa/<Task>|seed<s>|trial<k>.
Outputs in --out: episodes.jsonl (one line per episode, appended + fsynced), episodes/<key>.npz, plan.jsonl.
Run from the cosmos-policy clone (the official code opens relative paths).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata as md
import json
import os
import socket
import subprocess
import sys
import threading
import time
import traceback
from pathlib import Path

import numpy as np

TASKS24 = [  # run_robocasa_eval.TASK_MAX_STEPS order (= ActProbe groot_robocasa/pi05_robocasa task names)
    "PnPCounterToCab", "PnPCabToCounter", "PnPCounterToSink", "PnPSinkToCounter", "PnPCounterToMicrowave",
    "PnPMicrowaveToCounter", "PnPCounterToStove", "PnPStoveToCounter", "OpenSingleDoor", "CloseSingleDoor",
    "OpenDoubleDoor", "CloseDoubleDoor", "OpenDrawer", "CloseDrawer", "TurnOnStove", "TurnOffStove",
    "TurnOnSinkFaucet", "TurnOffSinkFaucet", "TurnSinkSpout", "CoffeeSetupMug", "CoffeeServeMug",
    "CoffeePressButton", "TurnOnMicrowave", "TurnOffMicrowave"]
MOBILE_BASE_PAD = np.array([0.0, 0.0, 0.0, 0.0, -1.0])  # what run_episode appends to a 7-D action
NUM_STEPS_WAIT = 10  # run_episode's dummy steps before the policy starts


def parse_list(s: str) -> list[int]:
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def episode_key(task: str, seed: int, trial: int) -> str:
    return f"robocasa/{task}|seed{seed}|trial{trial:02d}"


def key_to_fname(key: str) -> str:
    return key.replace("/", "__").replace("|", "__") + ".npz"


def nvsmi(args: list[str]) -> list[list[str]]:
    out = subprocess.run(["nvidia-smi", *args, "--format=csv,noheader,nounits"], capture_output=True, text=True,
                         timeout=30).stdout
    return [[x.strip() for x in line.split(",")] for line in out.strip().splitlines() if line.strip()]


def gpu_identity() -> dict:
    idx = (os.environ.get("CUDA_VISIBLE_DEVICES") or "0").split(",")[0]
    for r in nvsmi(["--query-gpu=index,uuid,name"]):
        if r[0] == idx or r[1] == idx:
            return {"gpu_index": r[0], "gpu_uuid": r[1], "gpu_name": r[2]}
    return {"gpu_index": idx, "gpu_uuid": None, "gpu_name": None}


def process_gpu_mib() -> int | None:
    try:
        for r in nvsmi(["--query-compute-apps=pid,used_memory"]):
            if r[0] == str(os.getpid()):
                return int(r[1])
    except Exception:
        return None
    return None


class GpuMemSampler(threading.Thread):
    def __init__(self, period=5.0):
        super().__init__(daemon=True)
        self.period, self.max_mib, self._stop_ev = period, 0, threading.Event()

    def run(self):
        while not self._stop_ev.is_set():
            v = process_gpu_mib()
            if v is not None:
                self.max_mib = max(self.max_mib, v)
            self._stop_ev.wait(self.period)


def versions() -> dict:
    out = {}
    for n in ("torch", "transformer_engine", "flash_attn", "natten", "mujoco", "robosuite", "robocasa", "numpy",
              "numba", "cosmos-policy", "diffusers", "transformers"):
        try:
            out[n] = md.version(n)
        except md.PackageNotFoundError:
            out[n] = None
    out["python"] = sys.version.split()[0]
    return out


def git_rev(path: str) -> str | None:
    try:
        return subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              timeout=10).stdout.strip() or None
    except Exception:
        return None


def load_done_keys(jl: Path, retry_errors: bool) -> set[str]:
    done = set()
    if jl.exists():
        for line in jl.read_text().splitlines():
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if "error" in r and retry_errors:
                continue
            done.add(r["key"])
    return done


def append_jsonl(path: Path, rec: dict) -> None:
    with open(path, "a") as f:
        f.write(json.dumps(rec) + "\n")
        f.flush()
        os.fsync(f.fileno())


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--tasks", default=",".join(TASKS24), help="comma-separated task names")
    ap.add_argument("--seeds", default="195", help="e.g. 195,196,197 (published protocol)")
    ap.add_argument("--trials", default="0-49", help="trial indices, published: 0-49")
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--stats", required=True)
    ap.add_argument("--t5", required=True)
    ap.add_argument("--stop_file", default=None)
    ap.add_argument("--retry_errors", action="store_true")
    ap.add_argument("--max_episodes", type=int, default=0, help="stop after this many episodes (0 = no limit)")
    ap.add_argument("--save_future_every", type=int, default=0,
                    help="also store the predicted future images of every Nth query (uint8; ~150 kB per query)")
    args = ap.parse_args(argv)

    out = Path(args.out)
    (out / "episodes").mkdir(parents=True, exist_ok=True)
    jl = out / "episodes.jsonl"
    stop_file = Path(args.stop_file) if args.stop_file else out / "STOP"
    tasks = [t for t in args.tasks.split(",") if t]
    seeds, trials = parse_list(args.seeds), parse_list(args.trials)
    plan = [(s, t, k) for s in seeds for t in tasks for k in trials]  # (seed, task, trial), trial order as run_task
    with open(out / "plan.jsonl", "w") as f:
        for (s, t, k) in plan:
            f.write(json.dumps({"key": episode_key(t, s, k), "task": t, "seed": s, "trial": k}) + "\n")
    done = load_done_keys(jl, args.retry_errors)
    todo = [p for p in plan if episode_key(p[1], p[0], p[2]) not in done]
    print(f"[rollout_robocasa] plan {len(plan)}, done {len(plan) - len(todo)}, todo {len(todo)}", flush=True)
    if not todo:
        return 0

    os.environ["DETERMINISTIC"] = "True"  # what eval_robocasa sets for --deterministic True
    import torch

    import cosmos_policy.experiments.robot.cosmos_utils as CU
    import cosmos_policy.experiments.robot.robocasa.run_robocasa_eval as R
    from cosmos_policy.utils.utils import set_seed_everywhere

    def make_cfg(task, seed):
        return R.PolicyEvalConfig(  # ROBOCASA.md command, verbatim values, local paths
            config="cosmos_predict2_2b_480p_robocasa_50_demos_per_task__inference", ckpt_path=args.ckpt,
            config_file="cosmos_policy/config/config.py", use_wrist_image=True, num_wrist_images=1,
            use_proprio=True, normalize_proprio=True, unnormalize_actions=True, dataset_stats_path=args.stats,
            t5_text_embeddings_path=args.t5, trained_with_image_aug=True, chunk_size=32, num_open_loop_steps=16,
            task_name=task, num_trials_per_task=len(trials), seed=seed, randomize_seed=False, deterministic=True,
            use_variance_scale=False, use_jpeg_compression=True, flip_images=True, num_denoising_steps_action=5,
            num_denoising_steps_future_state=1, num_denoising_steps_value=1, data_collection=False)

    cfg0 = make_cfg(todo[0][1], todo[0][0])
    set_seed_everywhere(cfg0.seed)
    CU.init_t5_text_embeddings_cache(cfg0.t5_text_embeddings_path)
    dataset_stats = CU.load_dataset_stats(cfg0.dataset_stats_path)
    t_load = time.time()
    model, cosmos_config = CU.get_model(cfg0)
    load_s = time.time() - t_load
    assert cfg0.chunk_size == cosmos_config.dataloader_train.dataset.chunk_size
    on_cuda = torch.cuda.is_available()
    sampler = GpuMemSampler()
    sampler.start()
    static = {
        "policy": "cosmos_policy_robocasa", "ckpt": args.ckpt, "ckpt_repo": "nvidia/Cosmos-Policy-RoboCasa-Predict2-2B",
        "ckpt_revision": "4b2a04c80d97202f86127ebec80461e8016ec1dc",
        "vae_pth": os.environ.get("COSMOS_POLICY_VAE_PTH"), "chunk_size": cfg0.chunk_size,
        "n_action_steps": cfg0.num_open_loop_steps, "num_denoising_steps_action": cfg0.num_denoising_steps_action,
        "deterministic": cfg0.deterministic, "env_img_res": cfg0.env_img_res, "robots": cfg0.robots,
        "obj_instance_split": cfg0.obj_instance_split, "layout_and_style_ids": cfg0.layout_and_style_ids,
        "future_state_and_value_in_parallel": True, "model_load_s": round(load_s, 1),
        "cosmos_policy_git": git_rev(os.getcwd()),
        "robocasa_git": git_rev(os.path.join(os.environ.get("WM_TP", ""), "robocasa-cosmos-policy")),
        "patches": ["0001-no-eager-gated-base-ckpt-download", "0002-vae-path-env-override"],
        "versions": versions(), "host": socket.gethostname(), "pid": os.getpid(),
        "CUDA_VISIBLE_DEVICES": os.environ.get("CUDA_VISIBLE_DEVICES"),
        "MUJOCO_EGL_DEVICE_ID": os.environ.get("MUJOCO_EGL_DEVICE_ID"), "MUJOCO_GL": os.environ.get("MUJOCO_GL"),
        **(gpu_identity() if on_cuda else {"gpu_index": None, "gpu_uuid": None, "gpu_name": None}),
    }
    (out / f"run_static_{os.getpid()}.json").write_text(json.dumps(static, indent=2))

    # ---------------- recording hooks ----------------
    S = {}

    _orig_unnorm = CU.unnormalize_actions

    def unnorm_hook(actions, dataset_stats_, *a, **k):
        S.setdefault("raw", []).append(np.array(actions, dtype=np.float32).copy())
        return _orig_unnorm(actions, dataset_stats_, *a, **k)

    CU.unnormalize_actions = unnorm_hook
    _orig_get_action = R.get_action

    def get_action_hook(cfg, *a, **k):
        if on_cuda:
            torch.cuda.synchronize()
        t0 = time.time()
        ret = _orig_get_action(cfg, *a, **k)
        if on_cuda:
            torch.cuda.synchronize()
        S["ms"].append((time.time() - t0) * 1000.0)
        S["call_t"].append(S["n_steps"] - NUM_STEPS_WAIT)
        S["unnorm"].append(np.stack(ret["actions"], 0).astype(np.float32))
        S["value"].append(float(ret.get("value_prediction", np.nan)))
        S["call_seed"].append(k.get("seed"))
        if args.save_future_every and (len(S["ms"]) - 1) % args.save_future_every == 0:
            fip = ret.get("future_image_predictions") or {}
            S["future"].append({kk: np.asarray(v) for kk, v in fip.items() if v is not None})
        return ret

    R.get_action = get_action_hook

    def wrap_env(env):
        orig_step = env.step

        def step(action):
            o = orig_step(action)
            S["n_steps"] += 1
            obs = o[0]
            if S["n_steps"] == NUM_STEPS_WAIT:  # state the policy sees at its first query
                S["state0"] = (obs["robot0_eef_pos"].copy(), obs["robot0_eef_quat"].copy(),
                               obs["robot0_gripper_qpos"].copy())
                S["first_frame_md5"] = hashlib.md5(np.ascontiguousarray(
                    obs["robot0_agentview_left_image"]).tobytes()).hexdigest()
            elif S["n_steps"] > NUM_STEPS_WAIT:
                S["action"].append(np.asarray(action, dtype=np.float32).copy())
                S["eef_pos"].append(obs["robot0_eef_pos"].copy())
                S["eef_quat"].append(obs["robot0_eef_quat"].copy())
                S["grip"].append(obs["robot0_gripper_qpos"].copy())
            return o

        env.step = step
        return orig_step

    n_run = 0
    for (seed, task, trial) in todo:
        if stop_file.exists():
            print(f"[rollout_robocasa] STOP file {stop_file} found; stopping before the next episode", flush=True)
            break
        if args.max_episodes and n_run >= args.max_episodes:
            break
        key = episode_key(task, seed, trial)
        cfg = make_cfg(task, seed)
        base = {"key": key, "suite": "robocasa", "task": task, "task_id": TASKS24.index(task), "trial": trial,
                "init": trial, "seed": seed}
        S.clear()
        S.update(raw=[], unnorm=[], ms=[], call_t=[], value=[], call_seed=[], future=[], n_steps=0, action=[],
                 eef_pos=[], eef_quat=[], grip=[])
        t0 = time.time()
        env = None
        try:
            env_seed = cfg.seed * trial * 256 if (cfg.deterministic or cfg.deterministic_reset) else None
            env, _ = R.create_robocasa_env(cfg, seed=env_seed, episode_idx=trial)
            env.reset()
            instruction = env.get_ep_meta()["lang"]
            if instruction not in CU.t5_text_embeddings_cache:
                raise RuntimeError(f"instruction not in the T5 cache (would need the 11B T5 encoder): {instruction!r}")
            sim_state = np.asarray(env.sim.get_state().flatten(), dtype=np.float64)
            scenes = R.ast.literal_eval(cfg.layout_and_style_ids)
            scene = scenes[(trial // 10) % len(scenes)]
            orig_step = wrap_env(env)
            if on_cuda:
                torch.cuda.reset_peak_memory_stats()
            ret = R.run_episode(cfg, env, instruction, model, None, dataset_stats, None, trial, None)
            env.step = orig_step
            success, length = bool(ret[0]), int(ret[1])
            T = len(S["action"])
            if T != length:
                raise RuntimeError(f"recorded {T} policy steps, run_episode reports {length}")
            C = len(S["unnorm"])
            raw = np.stack(S["raw"], 0).reshape(C, cfg.chunk_size, -1) if S["raw"] else np.zeros((0, 32, 7))
            un = np.stack(S["unnorm"], 0)
            env_chunk = np.concatenate([un, np.broadcast_to(MOBILE_BASE_PAD, un.shape[:2] + (5,))], -1)
            call_t = np.asarray(S["call_t"], dtype=np.int32)
            actions = np.stack(S["action"], 0) if T else np.zeros((0, 12), np.float32)
            exec_steps = np.zeros(C, dtype=np.int32)
            exec_from_chunk = np.full_like(actions, np.nan)
            for c, t in enumerate(call_t):
                k = min(cfg.num_open_loop_steps, T - t)
                exec_steps[c] = k
                exec_from_chunk[t:t + k] = env_chunk[c, :k]
            if exec_steps.sum() != T or np.isnan(exec_from_chunk).any():
                raise RuntimeError(f"executed calls cover {exec_steps.sum()} of {T} steps")
            exec_check = float(np.max(np.abs(exec_from_chunk - actions))) if T else float("nan")
            succ = np.zeros(T, dtype=bool)
            if success and T:
                succ[-1] = True  # run_episode stops at the first step with env._check_success()
            e0 = S["state0"]
            npz = {
                "key": np.array(key), "call_t": call_t, "chunk_raw": raw.astype(np.float32),
                "chunk_unnorm": un.astype(np.float32), "chunk_env": env_chunk.astype(np.float32),
                "infer_ms": np.asarray(S["ms"], dtype=np.float32), "call_executed": np.ones(C, dtype=bool),
                "call_exec_steps": exec_steps, "call_seed": np.asarray(S["call_seed"], dtype=np.int64),
                "value_pred": np.asarray(S["value"], dtype=np.float32), "action": actions.astype(np.float32),
                "eef_pos": np.stack([e0[0]] + S["eef_pos"]).astype(np.float32),
                "eef_quat_xyzw": np.stack([e0[1]] + S["eef_quat"]).astype(np.float32),
                "gripper_qpos": np.stack([e0[2]] + S["grip"]).astype(np.float32),
                "done": succ.copy(), "success": succ, "sim_state_reset": sim_state,
            }
            if S["future"]:
                for kk in S["future"][0]:
                    npz[f"future_{kk}"] = np.stack([f[kk] for f in S["future"]]).astype(np.uint8)
            tmp = out / "episodes" / (key_to_fname(key) + ".tmp.npz")
            np.savez_compressed(tmp, **npz)
            os.replace(tmp, out / "episodes" / key_to_fname(key))
            ms = np.asarray(S["ms"])
            max_steps = R.TASK_MAX_STEPS.get(task, 500)
            r = {
                **base, "task_instruction": instruction, "env_seed": env_seed, "scene_layout_style": list(scene),
                "success": success, "first_success_step": (T - 1) if success else -1, "n_env_steps": T,
                "n_wait_steps": NUM_STEPS_WAIT, "max_steps": max_steps, "n_calls": C, "n_exec_calls": C,
                "n_shadow_calls": 0, "end_reason": "success" if success else "max_steps",
                "wall_s": round(time.time() - t0, 2), "mean_infer_ms": float(ms[1:].mean() if len(ms) > 1 else ms.mean()),
                "median_infer_ms": float(np.median(ms)), "first_infer_ms": float(ms[0]),
                "actions_md5": hashlib.md5(actions.tobytes()).hexdigest(), "exec_vs_chunk_maxabs": exec_check,
                "chunks_md5": hashlib.md5(un.tobytes()).hexdigest(), "first_frame_md5": S.get("first_frame_md5"),
                "sim_state_md5": hashlib.md5(sim_state.tobytes()).hexdigest(),
                "torch_peak_alloc_mib": round(torch.cuda.max_memory_allocated() / 2**20, 1) if on_cuda else None,
                "torch_peak_reserved_mib": round(torch.cuda.max_memory_reserved() / 2**20, 1) if on_cuda else None,
                "nvsmi_proc_mib_max_sampled": sampler.max_mib if sampler else None,
                "nvsmi_proc_mib_now": process_gpu_mib(), "process_episode_index": n_run,
                "time": time.strftime("%Y-%m-%d %H:%M:%S"), **static,
            }
            append_jsonl(jl, r)
            print(f"[rollout_robocasa] {key}: success={success} steps={T}/{max_steps} calls={C} "
                  f"wall={r['wall_s']}s infer={r['mean_infer_ms']:.0f}ms exec_check={exec_check:.2e} "
                  f"gpu_mib={r['nvsmi_proc_mib_max_sampled']}", flush=True)
        except Exception as e:  # record and continue with the next key
            tb = traceback.format_exc()
            print(tb, flush=True)
            append_jsonl(jl, {**base, "error": f"{type(e).__name__}: {e}", "traceback": tb[-4000:],
                              "wall_s": round(time.time() - t0, 2), "time": time.strftime("%Y-%m-%d %H:%M:%S"),
                              **static})
        finally:
            if env is not None:
                try:
                    env.close()
                except Exception:
                    pass
        n_run += 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
