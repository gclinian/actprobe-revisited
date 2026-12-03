"""CPU-only scene check: build and reset every evaluation episode's RoboCasa env exactly as run_robocasa_eval does
(same env kwargs and seeds), but with rendering off (has_offscreen_renderer=False, use_camera_obs=False), and record
(a) whether the MJCF with all fixture/object meshes and textures loads, (b) the generated instruction and whether it
is in the policy's precomputed T5 cache, (c) the object / fixture sample. No GPU, no policy.
usage (from the cosmos-policy clone): .venv/bin/python wm_cp/check_scenes.py --out FILE [--seeds 195] [--trials 0-49]
"""
import argparse
import ast
import json
import os
import pickle
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rollout_robocasa import TASKS24, parse_list  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--tasks", default=",".join(TASKS24))
ap.add_argument("--seeds", default="195")
ap.add_argument("--trials", default="0-49")
ap.add_argument("--t5", required=True)
a = ap.parse_args()

import robosuite  # noqa: E402

import cosmos_policy.experiments.robot.robocasa.run_robocasa_eval as R  # noqa: E402

t5 = set(pickle.load(open(a.t5, "rb")).keys())
done = set()
if os.path.exists(a.out):
    done = {json.loads(l)["key"] for l in open(a.out) if l.strip()}
with open(R.CONTROLLER_CONFIGS_PATH, "rb") as f:
    controller_configs = pickle.load(f)
cfg = R.PolicyEvalConfig()
scenes = ast.literal_eval(cfg.layout_and_style_ids)
for seed in parse_list(a.seeds):
    for task in [t for t in a.tasks.split(",") if t]:
        for trial in parse_list(a.trials):
            key = f"robocasa/{task}|seed{seed}|trial{trial:02d}"
            if key in done:
                continue
            t0 = time.time()
            rec = {"key": key, "task": task, "seed": seed, "trial": trial}
            try:
                env = robosuite.make(
                    env_name=task, robots=cfg.robots, controller_configs=controller_configs,
                    camera_names=["robot0_agentview_left", "robot0_agentview_right", "robot0_eye_in_hand"],
                    camera_widths=cfg.env_img_res, camera_heights=cfg.env_img_res, has_renderer=False,
                    has_offscreen_renderer=False, ignore_done=True, use_object_obs=True, use_camera_obs=False,
                    camera_depths=False, seed=seed * trial * 256, obj_instance_split=cfg.obj_instance_split,
                    generative_textures=None, randomize_cameras=cfg.randomize_cameras,
                    layout_and_style_ids=(scenes[(trial // 10) % len(scenes)],), translucent_robot=False)
                env.reset()
                import hashlib, numpy as np
                sim_md5 = hashlib.md5(np.asarray(env.sim.get_state().flatten(), dtype=np.float64).tobytes()).hexdigest()
                meta = env.get_ep_meta()
                lang = meta["lang"]
                rec.update(ok=True, sim_state_md5=sim_md5, lang=lang, in_t5_cache=lang in t5, layout_id=meta.get("layout_id"),
                           style_id=meta.get("style_id"),
                           objects=sorted({str(v.get("cat", v.get("obj_name", "")))
                                           for v in (meta.get("object_cfgs") or []) if isinstance(v, dict)}),
                           s=round(time.time() - t0, 2))
                env.close()
            except Exception as e:
                rec.update(ok=False, error=f"{type(e).__name__}: {e}", traceback=traceback.format_exc()[-2000:],
                           s=round(time.time() - t0, 2))
            with open(a.out, "a") as f:
                f.write(json.dumps(rec) + "\n")
            print(json.dumps({k: rec.get(k) for k in ("key", "ok", "in_t5_cache", "lang", "s", "error")}), flush=True)
