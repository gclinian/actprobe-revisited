"""Reproducibility, memory and speed checks for a LeRobot policy on LIBERO ([exp-c3]).

1. Scene: sim_state after reset for the same (task, init) from (a) a fresh env, (b) another fresh env built after
   other envs/resets in the same process, (c) the same env object reset a second time -> bitwise comparison.
2. Policy: one observation (task 0, init 0 after reset), through LeRobot's preprocessor; predict_action_chunk with
   set_seed(s) twice -> max |diff|; with seed s+1 -> max |diff| (the noise matters); timing of N calls after
   warm-up; torch.cuda.max_memory_allocated and nvidia-smi per-process memory.
Writes a JSON summary to --out.
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--policy_path", required=True)
    ap.add_argument("--suite", default="libero_10")
    ap.add_argument("--dtype", default="bfloat16")
    ap.add_argument("--n_action_steps", type=int, default=None)
    ap.add_argument("--n_timing", type=int, default=6)
    ap.add_argument("--cudnn_benchmark", type=int, default=1)
    ap.add_argument("--out", required=True)
    ap.add_argument("--skip_scene", action="store_true")
    args = ap.parse_args()
    os.environ.setdefault("TQDM_DISABLE", "1")

    from wm import runinfo
    from wm.rollout_lerobot import RUN_DIR, resolve_policy_path

    runinfo.check_libero_paths(RUN_DIR)
    import torch
    from lerobot.configs.policies import PreTrainedConfig
    from lerobot.envs import make_env_pre_post_processors
    from lerobot.envs.configs import LiberoEnvConfig
    from lerobot.envs.utils import prepare_canonical_observation
    from lerobot.policies import make_policy, make_pre_post_processors
    from lerobot.utils.random_utils import set_seed

    torch.backends.cudnn.benchmark = bool(args.cudnn_benchmark)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    res: dict = {"gpu": runinfo.gpu_identity(), "versions": runinfo.versions(), "host": runinfo.host_info()}
    env_cfg = LiberoEnvConfig(task=args.suite, observation_height=256, observation_width=256)

    def snap(env, obs):
        lib = env._envs[0]
        m = lib._env.sim.model
        return {"sim_state": np.asarray(lib._env.get_sim_state()).copy(), "body_pos": m.body_pos.copy(),
                "body_quat": m.body_quat.copy(), "img": obs["observation.images.image"].copy(),
                "img2": obs["observation.images.image2"].copy()}

    def fresh_reset(task_id, init, seed):
        env = env_cfg.create_env(task_group=args.suite, task_id=task_id, n_envs=1)
        env._envs[0].init_state_id = init
        obs, _ = env.reset(seed=[seed])
        return env, obs, snap(env, obs)

    def cmp(x, y):
        return {k: float(np.max(np.abs(x[k].astype(np.float64) - y[k].astype(np.float64)))) for k in x}

    # ---- 1. scene: sim state, MuJoCo model body poses (fixtures) and both camera images ----
    if not args.skip_scene:
        t0 = time.time()
        res["scene"] = {}
        for task_id in (0, 3):  # 3 = a kitchen scene whose fixtures are re-sampled at every reset
            env_a, _, s_a = fresh_reset(task_id, 1, 1)
            env_a.close()
            env_o, _, _ = fresh_reset(8, 3, 3)  # other env + resets in between
            env_o._envs[0].init_state_id = 4
            env_o.reset(seed=[4])
            env_o.close()
            np.random.seed(12345)  # global RNG state must not matter
            env_b, _, s_b = fresh_reset(task_id, 1, 1)
            env_b._envs[0].init_state_id = 1  # same object, second reset with the same seed
            obs, _ = env_b.reset(seed=[1])
            s_c = snap(env_b, obs)
            env_b.close()
            env_d, _, s_d = fresh_reset(task_id, 1, 7)  # fresh env, other reset seed
            env_d.close()
            res["scene"][f"task{task_id}_init1"] = {
                "fresh_vs_fresh_after_other_envs_maxabs": cmp(s_a, s_b),
                "fresh_vs_same_object_second_reset_maxabs": cmp(s_a, s_c),
                "fresh_seed1_vs_fresh_seed7_maxabs": cmp(s_a, s_d),
            }
        res["scene"]["seconds"] = round(time.time() - t0, 1)
        print("scene", json.dumps(res["scene"]), flush=True)

    # ---- 2. policy ----
    local_path, repo, rev = resolve_policy_path(args.policy_path, None)
    ov = ["--device=cuda", f"--dtype={args.dtype}"]
    if args.n_action_steps:
        ov.append(f"--n_action_steps={args.n_action_steps}")
    cfg = PreTrainedConfig.from_pretrained(local_path, cli_overrides=ov)
    cfg.pretrained_path = Path(local_path)
    env_pre, env_post = make_env_pre_post_processors(env_cfg=env_cfg, policy_cfg=cfg)
    t0 = time.time()
    policy = make_policy(cfg=cfg, env_cfg=env_cfg, rename_map={})
    policy.eval()
    pre, post = make_pre_post_processors(
        policy_cfg=cfg, pretrained_path=cfg.pretrained_path,
        preprocessor_overrides={"device_processor": {"device": "cuda"},
                                "rename_observations_processor": {"rename_map": {}}})
    res["load_s"] = round(time.time() - t0, 1)
    torch.cuda.synchronize()
    res["after_load"] = {"torch_alloc_mib": torch.cuda.memory_allocated() / 2**20,
                         "nvsmi_proc_mib": runinfo.process_gpu_mib()}
    dt = {}
    for p in policy.parameters():
        dt[str(p.dtype)] = dt.get(str(p.dtype), 0) + p.numel()
    res["param_dtypes"] = dt
    mods = {}
    for name, m in policy.named_modules():
        ps = list(m.parameters(recurse=False))
        if ps and ps[0].dtype == torch.float32:
            mods[name] = sum(p.numel() for p in ps)
    res["fp32_param_modules"] = mods
    print("load", res["load_s"], res["after_load"], dt, flush=True)

    env, obs, _ = fresh_reset(0, 0, 0)
    o = prepare_canonical_observation(obs)
    o["task"] = list(env.call("task_description"))
    o = env_pre(o)
    batch = pre(o)
    env.close()

    def call(seed):
        if seed is not None:
            set_seed(seed)
        torch.cuda.synchronize()
        t = time.perf_counter()
        with torch.inference_mode():
            a = policy.predict_action_chunk(batch)
        torch.cuda.synchronize()
        return a.float().cpu().numpy(), (time.perf_counter() - t) * 1000

    torch.cuda.reset_peak_memory_stats()
    sampler = runinfo.GpuMemSampler(period=1.0).start()
    c1, t1 = call(123)
    c2, t2 = call(123)
    c3, t3 = call(124)
    times = [t1, t2, t3]
    for k in range(args.n_timing):
        _, tk = call(1000 + k)
        times.append(tk)
    sampler.stop()
    res["policy"] = {
        "chunk_shape": list(c1.shape),
        "same_seed_maxabs": float(np.max(np.abs(c1 - c2))),
        "same_seed_bitwise_equal": bool(np.array_equal(c1, c2)),
        "diff_seed_maxabs": float(np.max(np.abs(c1 - c3))),
        "chunk_absmax": float(np.max(np.abs(c1))),
        "call_ms": [round(x, 1) for x in times],
        "median_ms_after_first": float(np.median(times[1:])),
        "torch_peak_alloc_mib": torch.cuda.max_memory_allocated() / 2**20,
        "torch_peak_reserved_mib": torch.cuda.max_memory_reserved() / 2**20,
        "nvsmi_proc_mib_max_sampled_1s": sampler.max_mib,
    }
    # per-step preprocessor cost (runs every env step in lerobot's loop)
    env, obs, _ = fresh_reset(0, 1, 1)
    tp = []
    for _ in range(5):
        t = time.perf_counter()
        o = prepare_canonical_observation(obs)
        o["task"] = list(env.call("task_description"))
        o = env_pre(o)
        _ = pre(o)
        torch.cuda.synchronize()
        tp.append((time.perf_counter() - t) * 1000)
    env.close()
    res["policy"]["preprocessor_ms"] = [round(x, 1) for x in tp]
    print("policy", json.dumps(res["policy"]), flush=True)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
