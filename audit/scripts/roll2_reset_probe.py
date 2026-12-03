"""[exp-R2] Is the LIBERO reset (fixture placement) a function of np.random's seed alone, or of env history too?
Builds one env per task (as the worker does: env.seed(s0); env.reset()), then performs seeded resets
np.random.seed(rs); env.reset() in different orders and prints fixture positions. Compares with campaign1 files.
  python scripts/roll2_reset_probe.py   (env_rollout.sh, one GPU)
"""
import json
import zlib
from pathlib import Path

import numpy as np
import torch

from vlafd import rollout as R
from vlafd import specs as S
from aprollout import nominal_specs as NS
from aprollout.rollout_nominal import reset_seed, EnvRecorder

RUN = Path(__file__).resolve().parents[1]
C1 = RUN / "data/smolvla_nominal/campaign1"
R.write_libero_config()
from libero.libero.envs import OffScreenRenderEnv  # noqa: E402

specs = {sp["task_id"]: sp for sp in NS.nominal_specs("libero_10")}
eps = {(e["task_id"], e["init"], e["seed"]): e for e in map(json.loads, open(C1 / "episodes.jsonl")) if e["bench"] == "libero_10"}


def fix(envr):
    return envr.ep["after_reset"]["fixture_pos"].copy()


for tid, inits in [(3, [19, 10, 11]), (9, [1, 0])]:
    sp = specs[tid]
    env = OffScreenRenderEnv(bddl_file_name=str(S.BDDL_ROOT / sp["bddl"]), camera_heights=256, camera_widths=256)
    env.seed(0); env.reset()
    envr = EnvRecorder(env)
    print(f"task {tid} {sp['task'][-50:]}")
    seq = [inits[0], inits[0], inits[1], inits[0]] + list(range(inits[1], inits[0] + 1))
    res = []
    for init in seq:
        envr.begin(reset_seed(sp["task"], 0, init), [])
        envr.reset()
        res.append((init, fix(envr)))
    for k, (init, f) in enumerate(res):
        z = np.load(C1 / eps[(tid, init, 0)]["file"])
        print(f"  reset #{k + 1} init {init:2d}: fixture_pos {np.round(f.ravel(), 5).tolist()}  "
              f"|vs campaign1 seed0| {np.abs(f - z['fixture_pos']).max():.3g}")
    env.close()
