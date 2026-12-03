"""Which MjModel arrays change between env.reset() calls (explains image differences at identical qpos/qvel)?"""
import numpy as np, torch
from vlafd import rollout as R, specs as S
R.write_libero_config()
from libero.libero.envs import OffScreenRenderEnv
import sys
suite = sys.argv[1] if len(sys.argv) > 1 else "long"
spec = S.nominal_specs(suite)[0]
env = OffScreenRenderEnv(bddl_file_name=str(S.BDDL_ROOT / spec["bddl"]), camera_heights=256, camera_widths=256)
env.seed(0); inits = torch.load(S.INIT_ROOT / spec["init_file"], weights_only=False)
snaps = []
for k in range(2):
    env.reset(); env.set_init_state(inits[1])
    m = env.env.sim.model._model if hasattr(env.env.sim.model, "_model") else env.env.sim.model
    d = {}
    for name in ["body_pos", "body_quat", "geom_pos", "geom_quat", "geom_size", "geom_rgba", "light_pos", "light_dir",
                 "cam_pos", "cam_quat", "mat_rgba", "geom_matid", "tex_adr", "ngeom", "nbody", "nmat", "ntex", "nlight"]:
        try: d[name] = np.array(getattr(m, name)).copy()
        except Exception as e: pass
    try: d["tex_data_sum"] = float(np.asarray(m.tex_data, dtype=np.float64).sum())
    except Exception: pass
    snaps.append(d)
print("hard_reset", getattr(env.env, "hard_reset", None))
for k in snaps[0]:
    a, b = snaps[0][k], snaps[1].get(k)
    if np.shape(a) != np.shape(b): print(k, "shape", np.shape(a), np.shape(b)); continue
    dd = np.abs(np.asarray(a, float) - np.asarray(b, float)).max() if np.size(a) else 0
    if dd > 0: print(k, "max|d|", dd)
print("done")
env.close()
# names of bodies whose pos/quat changed
env = OffScreenRenderEnv(bddl_file_name=str(S.BDDL_ROOT / spec["bddl"]), camera_heights=256, camera_widths=256)
env.seed(0)
P = []
for k in range(3):
    env.reset(); env.set_init_state(inits[1]); m = env.env.sim.model
    P.append((np.array(m.body_pos).copy(), np.array(m.body_quat).copy()))
for b in range(m.nbody):
    dp = max(np.abs(P[0][0][b] - P[i][0][b]).max() for i in (1, 2)); dq = max(np.abs(P[0][1][b] - P[i][1][b]).max() for i in (1, 2))
    if dp > 0 or dq > 0: print("  body", m.body_id2name(b), "dpos %.4f dquat %.4f" % (dp, dq))
# is it the numpy global RNG? reseed before reset
np.random.seed(5); env.reset(); a = np.array(env.env.sim.model.body_pos).copy()
np.random.seed(5); env.reset(); b = np.array(env.env.sim.model.body_pos).copy()
print("np.random.seed before reset -> body_pos identical:", bool(np.abs(a - b).max() == 0))
env.close()
