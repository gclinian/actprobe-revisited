"""Run the official Cosmos Policy RoboCasa eval (run_robocasa_eval.eval_robocasa, unchanged) with a logging hook.

The hook only wraps functions of the official module (no edits to their file):
  * get_action          -> records the full un-normalised action chunk (chunk_size x 7) of every policy query, the
                           env step index t at which it was queried, the predicted value and the query wall time;
  * run_episode         -> wraps env.step to count steps / store executed actions, and writes one .npz per
                           episode plus one line in episodes.jsonl (task, trial index, seeds, success, env steps,
                           GPU UUID, memory).
Usage (cwd must be the cosmos-policy clone, because the official script uses relative paths):
  .venv/bin/python $WM_REPO/wm_cp/run_robocasa_logged.py --wm_out_dir DIR <official run_robocasa_eval args...>
"""
import json
import os
import socket
import sys
import time

import numpy as np


def _pop_arg(name, default=None):
    if name in sys.argv:
        i = sys.argv.index(name)
        val = sys.argv[i + 1]
        del sys.argv[i : i + 2]
        return val
    return default


OUT_DIR = _pop_arg("--wm_out_dir")
assert OUT_DIR, "--wm_out_dir is required"
os.makedirs(OUT_DIR, exist_ok=True)

import torch  # noqa: E402

import cosmos_policy.experiments.robot.robocasa.run_robocasa_eval as R  # noqa: E402

try:
    import pynvml  # nvidia-ml-py is a cosmos-policy dependency

    pynvml.nvmlInit()
    _NVML = True
except Exception:  # pragma: no cover
    _NVML = False


def _gpu_info():
    info = {"cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES"),
            "mujoco_egl_device_id": os.environ.get("MUJOCO_EGL_DEVICE_ID"),
            "mujoco_gl": os.environ.get("MUJOCO_GL"), "host": socket.gethostname()}
    try:
        props = torch.cuda.get_device_properties(0)
        info["gpu_name"] = props.name
        info["gpu_uuid"] = "GPU-" + str(props.uuid)
    except Exception as e:  # pragma: no cover
        info["gpu_uuid_error"] = repr(e)
    return info


def _proc_gpu_mib():
    """GPU memory used by this process as reported by the driver (includes CUDA context and EGL)."""
    if not _NVML:
        return None
    pid = os.getpid()
    tot = 0
    for i in range(pynvml.nvmlDeviceGetCount()):
        h = pynvml.nvmlDeviceGetHandleByIndex(i)
        procs = []
        for fn in ("nvmlDeviceGetComputeRunningProcesses", "nvmlDeviceGetGraphicsRunningProcesses"):
            try:
                procs += getattr(pynvml, fn)(h)
            except Exception:
                pass
        seen = set()
        for p in procs:
            if p.pid == pid and (i, p.pid) not in seen and p.usedGpuMemory is not None:
                seen.add((i, p.pid))
                tot = max(tot, p.usedGpuMemory)  # compute and graphics entries report the same allocation
    return tot / 2**20


STATE = {"queries": [], "env_steps": 0, "exec_actions": [], "peak_proc_mib": 0.0}
GPU_INFO = None

_orig_get_action = R.get_action


def get_action_logged(cfg, model, dataset_stats, obs, task_label_or_embedding, *a, **kw):
    t0 = time.time()
    ret = _orig_get_action(cfg, model, dataset_stats, obs, task_label_or_embedding, *a, **kw)
    torch.cuda.synchronize()
    dt = time.time() - t0
    chunk = np.asarray(np.stack(ret["actions"], 0), dtype=np.float64)  # (chunk_size, 7), un-normalised
    m = _proc_gpu_mib()
    if m is not None:
        STATE["peak_proc_mib"] = max(STATE["peak_proc_mib"], m)
    STATE["queries"].append(dict(
        t=STATE["env_steps"] - R_NUM_STEPS_WAIT, chunk=chunk,
        value=float(ret.get("value_prediction", np.nan)), dt=dt,
        seed=kw.get("seed"), proc_mib=m if m is not None else np.nan))
    return ret


R.get_action = get_action_logged
R_NUM_STEPS_WAIT = 10  # run_episode's NUM_STEPS_WAIT (dummy steps before the policy starts)

_orig_run_episode = R.run_episode


def run_episode_logged(cfg, env, task_description, model, planning_model, dataset_stats, worker_pool, episode_idx,
                       log_file=None):
    global GPU_INFO
    if GPU_INFO is None:
        GPU_INFO = _gpu_info()
    STATE.update(queries=[], env_steps=0, exec_actions=[])
    torch.cuda.reset_peak_memory_stats()
    orig_step = env.step

    def step(action):
        STATE["env_steps"] += 1
        if STATE["env_steps"] > R_NUM_STEPS_WAIT:
            STATE["exec_actions"].append(np.asarray(action, dtype=np.float64).copy())
        return orig_step(action)

    env.step = step
    t0 = time.time()
    out = _orig_run_episode(cfg, env, task_description, model, planning_model, dataset_stats, worker_pool,
                            episode_idx, log_file)
    ep_time = time.time() - t0
    env.step = orig_step
    success, length = bool(out[0]), int(out[1])
    q = STATE["queries"]
    scenes = R.ast.literal_eval(cfg.layout_and_style_ids) if cfg.layout_and_style_ids else None
    scene = scenes[(episode_idx // 10) % len(scenes)] if scenes else None
    env_seed = cfg.seed * episode_idx * 256 if (cfg.deterministic or cfg.deterministic_reset) else None
    key = f"{cfg.task_name}--seed{cfg.seed}--ep{episode_idx:03d}"
    npz_path = os.path.join(OUT_DIR, f"{key}.npz")
    np.savez_compressed(
        npz_path,
        chunks=np.stack([x["chunk"] for x in q], 0) if q else np.zeros((0, cfg.chunk_size, 7)),
        query_t=np.array([x["t"] for x in q], dtype=np.int64),
        value_pred=np.array([x["value"] for x in q]),
        query_time_s=np.array([x["dt"] for x in q]),
        proc_gpu_mib=np.array([x["proc_mib"] for x in q]),
        exec_actions=np.stack(STATE["exec_actions"], 0) if STATE["exec_actions"] else np.zeros((0, 12)),
    )
    rec = dict(
        key=key, task=cfg.task_name, task_description=task_description, trial_idx=episode_idx, seed=cfg.seed,
        env_seed=env_seed, scene_layout_style=scene, success=success, env_steps=length,
        max_steps=R.TASK_MAX_STEPS.get(cfg.task_name, 500), n_queries=len(q), chunk_size=cfg.chunk_size,
        num_open_loop_steps=cfg.num_open_loop_steps, num_denoising_steps_action=cfg.num_denoising_steps_action,
        deterministic=cfg.deterministic, episode_wall_s=ep_time,
        mean_query_s=float(np.mean([x["dt"] for x in q])) if q else None,
        torch_max_allocated_mib=torch.cuda.max_memory_allocated() / 2**20,
        torch_max_reserved_mib=torch.cuda.max_memory_reserved() / 2**20,
        peak_proc_gpu_mib_so_far=STATE["peak_proc_mib"], npz=os.path.basename(npz_path),
        finished_at=time.strftime("%Y-%m-%d %H:%M:%S %Z"), **GPU_INFO,
    )
    with open(os.path.join(OUT_DIR, "episodes.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(f"[wm_cp] {key}: success={success} steps={length} queries={len(q)} wall={ep_time:.1f}s "
          f"mean_query={rec['mean_query_s']} peak_proc_gpu_mib={STATE['peak_proc_mib']:.0f}", flush=True)
    return out


R.run_episode = run_episode_logged

if __name__ == "__main__":
    R.eval_robocasa()
