"""Render determinism: repeat reset/set_init_state/settle 4x on the same init; compare images pairwise."""
import numpy as np, torch
from vlafd import rollout as R, specs as S
R.write_libero_config()
from libero.libero.envs import OffScreenRenderEnv
spec = S.nominal_specs("long")[0]
env = OffScreenRenderEnv(bddl_file_name=str(S.BDDL_ROOT / spec["bddl"]), camera_heights=256, camera_widths=256)
env.seed(0); inits = torch.load(S.INIT_ROOT / spec["init_file"], weights_only=False); env.reset()
obs_list = []
for k in range(4):
    env.reset(); obs = env.set_init_state(inits[1])
    for _ in range(10): obs, _, _, _ = env.step(R.DUMMY)
    rend = env.env.sim.render(camera_name="agentview", height=256, width=256)
    obs_list.append((obs["agentview_image"].astype(int), rend.astype(int), np.asarray(env.get_sim_state()).copy()))
for i in range(4):
    for j in range(i + 1, 4):
        a, b = obs_list[i][0], obs_list[j][0]
        d = np.abs(a - b)
        print(i, j, "obs img: frac px diff %.4f mean %.3f max %d" % ((d.max(-1) > 0).mean(), d.mean(), d.max()),
              "| re-render max", int(np.abs(obs_list[i][1] - obs_list[j][1]).max()), "| simstate", float(np.abs(obs_list[i][2]-obs_list[j][2]).max()))
ys, xs = np.nonzero(np.abs(obs_list[0][0] - obs_list[1][0]).max(-1))
if len(ys): print("diff bbox rows", ys.min(), ys.max(), "cols", xs.min(), xs.max())
env.close()
