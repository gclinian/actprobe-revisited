"""Is the observation after env.reset(); set_init_state(s); 10 dummy steps identical regardless of what ran before?"""
import numpy as np, torch
from vlafd import rollout as R, specs as S
R.write_libero_config()
from libero.libero.envs import OffScreenRenderEnv
spec = S.nominal_specs("long")[0]
env = OffScreenRenderEnv(bddl_file_name=str(S.BDDL_ROOT / spec["bddl"]), camera_heights=256, camera_widths=256)
env.seed(0); inits = torch.load(S.INIT_ROOT / spec["init_file"], weights_only=False); env.reset()
def settle(idx):
    env.reset(); obs = env.set_init_state(inits[idx])
    for _ in range(10): obs, _, _, _ = env.step(R.DUMMY)
    return obs, np.asarray(env.get_sim_state()).copy()
o1, s1 = settle(1)
o1b, s1b = settle(1)                      # immediately again
rng = np.random.default_rng(0)
settle(0)
for _ in range(150): env.step(np.r_[rng.normal(0, .3, 6), -1].tolist())   # disturb
o2, s2 = settle(1)
for name, a, b in [("again", o1b, s1b), ("after other episode", o2, s2)]:
    print(name, "img max|d|", int(np.abs(o1["agentview_image"].astype(int) - a["agentview_image"].astype(int)).max()),
          "wrist", int(np.abs(o1["robot0_eye_in_hand_image"].astype(int) - a["robot0_eye_in_hand_image"].astype(int)).max()),
          "eef", float(np.abs(o1["robot0_eef_pos"] - a["robot0_eef_pos"]).max()), "simstate", float(np.abs(s1 - b).max()))
print("init state vs settled state max|d|", float(np.abs(np.asarray(inits[1]) - s1).max()), "len", len(s1), len(inits), "init files len")
env.close()
