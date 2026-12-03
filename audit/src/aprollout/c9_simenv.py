"""[exp-C9P] Renderer-free LIBERO environments (CPU only) for campaign-9 preparation: scene sampling, state checks,
unit tests. NEVER used by a rollout worker (the worker renders on GPU 1 through the unchanged OffScreenRenderEnv).

Why a special import path: robosuite 1.4.0 `robosuite/utils/binding_utils.py` forces MUJOCO_GL=egl at import time
whenever `robosuite.macros.MUJOCO_GPU_RENDERING` is True (its default) and MUJOCO_GL is not osmesa / glx, and then
imports its EGL context module. To make sure that no GL library is loaded and no GPU is touched, `enable_nogl()` must
run BEFORE anything imports robosuite / libero / mujoco:
  * MUJOCO_GL=disable, PYOPENGL_PLATFORM unset, CUDA_VISIBLE_DEVICES must be "" (refused otherwise), MUJOCO_EGL_DEVICE_ID
    removed;
  * `robosuite.macros` is pre-registered in sys.modules as an exact copy of the installed macros.py with the single
    change MUJOCO_GPU_RENDERING = False (all other macros, e.g. SIMULATION_TIMESTEP, unchanged). No installed file is
    modified. With MUJOCO_GL=disable robosuite defines no GLContext at all, so any attempt to render raises.
`gl_libs_loaded()` lists GL / EGL / CUDA driver libraries mapped into the process (expected: none).

The env is LIBERO's own ControlEnv (the base class of OffScreenRenderEnv) with has_renderer=False,
has_offscreen_renderer=False, use_camera_obs=False; all other arguments are those of the rollout workers
(OSC_POSE controller, control_freq 20, hard_reset True, camera size 256 recorded only as argument).
"""
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

RUN_DIR = Path(os.environ.get("RUN_DIR", Path(__file__).resolve().parents[2]))
_ENABLED = False


def enable_nogl():
    global _ENABLED
    if _ENABLED:
        return
    bad = [m for m in ("robosuite", "libero", "mujoco", "robosuite.utils.binding_utils") if m in sys.modules]
    if bad:
        raise RuntimeError(f"enable_nogl() must run before importing {bad}")
    cvd = os.environ.get("CUDA_VISIBLE_DEVICES")
    if cvd != "":
        raise SystemExit(f"[c9_simenv] REFUSED: CUDA_VISIBLE_DEVICES={cvd!r}; this module is CPU-only (set it to '')")
    os.environ["MUJOCO_GL"] = "disable"
    os.environ.pop("PYOPENGL_PLATFORM", None)
    os.environ.pop("MUJOCO_EGL_DEVICE_ID", None)
    spec = importlib.util.find_spec("robosuite")  # top-level find_spec does not import the package
    macros_py = Path(spec.origin).parent / "macros.py"
    mspec = importlib.util.spec_from_file_location("robosuite.macros", macros_py)
    mod = importlib.util.module_from_spec(mspec)
    mspec.loader.exec_module(mod)
    mod.MUJOCO_GPU_RENDERING = False
    sys.modules["robosuite.macros"] = mod
    _ENABLED = True


def gl_libs_loaded() -> list[str]:
    keys = ("libEGL", "libGL", "libOSMesa", "libnvidia", "libcuda.so", "libglfw", "libGLX", "libGLdispatch")
    out = set()
    try:
        for line in open("/proc/self/maps"):
            p = line.split()[-1] if line.strip() else ""
            if any(k in p for k in keys):
                out.add(p)
    except Exception as e:  # pragma: no cover
        out.add(f"<could not read /proc/self/maps: {e}>")
    return sorted(out)


def write_libero_config():
    from vlafd import rollout as R  # imports torch + numpy only (no GL)
    R.write_libero_config()


def make_env(bddl_rel: str, camera: int = 256, initialization_noise=None):
    """bddl_rel relative to vlafd.specs.BDDL_ROOT (e.g. 'libero_10/KITCHEN_SCENE3_....bddl').
    initialization_noise: None (= ControlEnv / rollout-worker default: robot exactly at init_qpos) or "default"
    (= robosuite's {"magnitude": 0.02, "type": "gaussian"} on the 7 arm joints, LIBERO's problem-class default)."""
    enable_nogl()
    write_libero_config()
    from vlafd import specs as S
    from libero.libero.envs.env_wrapper import ControlEnv
    import robosuite.macros as macros
    assert macros.MUJOCO_GPU_RENDERING is False and os.environ["MUJOCO_GL"] == "disable"
    env = ControlEnv(bddl_file_name=str(S.BDDL_ROOT / bddl_rel), has_renderer=False, has_offscreen_renderer=False,
                     use_camera_obs=False, camera_heights=camera, camera_widths=camera,
                     initialization_noise=initialization_noise)
    return env
