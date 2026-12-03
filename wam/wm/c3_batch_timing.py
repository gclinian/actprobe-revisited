"""Time predict_action_chunk at batch sizes 1, 2, 4 (, 8) on real LIBERO observations ([exp-c3]).
Observations come from one LocalVectorEnv with n_envs = max batch (inits 0..B-1 of one task), through LeRobot's
preprocessor, then sliced to each batch size. Reports median ms per call, ms per episode-call, torch peak memory.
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
    ap.add_argument("--policy_path", default="lerobot/Cosmos3-Edge-Policy-LIBERO_10")
    ap.add_argument("--batches", default="1,2,4")
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--out", required=True)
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

    torch.backends.cudnn.benchmark = True
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    bs = [int(b) for b in args.batches.split(",")]
    B = max(bs)
    env_cfg = LiberoEnvConfig(task="libero_10", observation_height=256, observation_width=256)
    local, _, _ = resolve_policy_path(args.policy_path, None)
    cfg = PreTrainedConfig.from_pretrained(local, cli_overrides=["--device=cuda", "--dtype=bfloat16"])
    cfg.pretrained_path = Path(local)
    env_pre, _ = make_env_pre_post_processors(env_cfg=env_cfg, policy_cfg=cfg)
    env = env_cfg.create_env(task_group="libero_10", task_id=0, n_envs=B)
    obs, _ = env.reset(seed=list(range(B)))
    o = prepare_canonical_observation(obs)
    o["task"] = list(env.call("task_description"))
    env.close()
    policy = make_policy(cfg=cfg, env_cfg=env_cfg, rename_map={})
    policy.eval()
    pre, _ = make_pre_post_processors(policy_cfg=cfg, pretrained_path=cfg.pretrained_path,
                                      preprocessor_overrides={"device_processor": {"device": "cuda"},
                                                              "rename_observations_processor": {"rename_map": {}}})
    res = {"gpu": runinfo.gpu_identity(), "batches": {}}
    for b in bs:
        ob = {k: (v[:b] if hasattr(v, "shape") else v[:b]) for k, v in o.items()}
        batch = pre(env_pre(ob))
        torch.cuda.reset_peak_memory_stats()
        times = []
        for r in range(args.reps + 2):
            set_seed(r)
            torch.cuda.synchronize()
            t = time.perf_counter()
            with torch.inference_mode():
                a = policy.predict_action_chunk(batch)
            torch.cuda.synchronize()
            times.append((time.perf_counter() - t) * 1000)
        med = float(np.median(times[2:]))
        res["batches"][b] = {"call_ms": [round(x, 1) for x in times], "median_ms": med,
                             "ms_per_episode_call": med / b, "out_shape": list(a.shape),
                             "torch_peak_alloc_mib": torch.cuda.max_memory_allocated() / 2**20,
                             "nvsmi_proc_mib": runinfo.process_gpu_mib()}
        print(b, json.dumps(res["batches"][b]), flush=True)
    Path(args.out).write_text(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
