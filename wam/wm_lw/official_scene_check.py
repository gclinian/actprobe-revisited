"""[exp-lw] Does --scene_mode official reproduce the scene of trial i of Light-WAM's official per-task loop?

Official loop (eval_libero_single.run_single_task): ONE env per task, get_libero_env(task, 256, seed=42) (env.seed =
np.random.seed), then per trial: env.reset(); env.set_init_state(init_states[trial]); 30 no-op steps; policy steps.
This script runs that loop with the policy replaced by N_STEPS no-op actions per trial (the env draws no numpy random
numbers while stepping: checked here by comparing the global numpy state before and after the steps) and prints
md5(model.body_pos) after set_init_state for every trial; compare with body_pos_md5 of the harness records.
usage: python -m wm_lw.official_scene_check TASK N_TRIALS [N_STEPS]
"""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import hashlib
import os
import sys

import numpy as np

RUN = os.environ.get("WM_RUN", _WM_RUN)
for p in (os.path.join(RUN, "third_party", "LIBERO"), os.path.join(RUN, "third_party", "Light-WAM"),
          os.path.join(RUN, "third_party", "Light-WAM", "src")):
    sys.path.insert(0, p)
from experiments.libero.libero_utils import LIBERO_ENV_RESOLUTION, get_libero_dummy_action, get_libero_env  # noqa
from libero.libero import benchmark  # noqa

task_id, n_trials = int(sys.argv[1]), int(sys.argv[2])
n_steps = int(sys.argv[3]) if len(sys.argv) > 3 else 60
suite = benchmark.get_benchmark_dict()["libero_10"]()
task = suite.get_task(task_id)
init_states = suite.get_task_init_states(task_id)
env, _ = get_libero_env(task, LIBERO_ENV_RESOLUTION, 42)
for trial in range(n_trials):
    env.reset()
    env.set_init_state(init_states[trial])
    bp = np.asarray(env.sim.model.body_pos, dtype=np.float64).copy()
    st = np.random.get_state()
    for _ in range(n_steps):
        env.step(get_libero_dummy_action())
    st2 = np.random.get_state()
    same = all(np.array_equal(a, b) if isinstance(a, np.ndarray) else a == b for a, b in zip(st, st2))
    print(f"task {task_id} trial {trial} body_pos_md5 {hashlib.md5(bp.tobytes()).hexdigest()} "
          f"np_rng_untouched_by_{n_steps}_steps {same}", flush=True)
env.close()
