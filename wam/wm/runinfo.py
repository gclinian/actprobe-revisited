"""Run-environment helpers: GPU identity, per-process GPU memory, versions, LIBERO path guard."""

from __future__ import annotations

import os
import socket
import subprocess
import threading
import time
from pathlib import Path


def nvidia_smi(query: str, kind: str = "gpu") -> list[list[str]]:
    flag = "--query-gpu" if kind == "gpu" else "--query-compute-apps"
    out = subprocess.run(
        ["nvidia-smi", f"{flag}={query}", "--format=csv,noheader,nounits"],
        capture_output=True, text=True, timeout=30,
    ).stdout
    return [[x.strip() for x in line.split(",")] for line in out.strip().splitlines() if line.strip()]


def gpu_identity() -> dict:
    """UUID and name of the physical GPU this process sees (CUDA_VISIBLE_DEVICES must name one index)."""
    cvd = os.environ.get("CUDA_VISIBLE_DEVICES", "")
    rows = nvidia_smi("index,uuid,name")
    idx = cvd.split(",")[0] if cvd else "0"
    for r in rows:
        if r[0] == idx or r[1] == idx:
            return {"gpu_index": r[0], "gpu_uuid": r[1], "gpu_name": r[2]}
    return {"gpu_index": idx, "gpu_uuid": None, "gpu_name": None}


def process_gpu_mib(pid: int | None = None) -> int | None:
    pid = os.getpid() if pid is None else pid
    try:
        for r in nvidia_smi("pid,used_memory", kind="apps"):
            if r[0] == str(pid):
                return int(r[1])
    except Exception:
        return None
    return None


class GpuMemSampler:
    """Samples nvidia-smi per-process memory of this pid every `period` s; keeps the max."""

    def __init__(self, period: float = 5.0):
        self.period = period
        self.max_mib = 0
        self.last_mib = 0
        self._stop = threading.Event()
        self._t = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self._t.start()
        return self

    def _run(self):
        while not self._stop.is_set():
            v = process_gpu_mib()
            if v is not None:
                self.last_mib = v
                self.max_mib = max(self.max_mib, v)
            self._stop.wait(self.period)

    def stop(self):
        self._stop.set()


def versions() -> dict:
    import importlib.metadata as md

    out = {}
    for name in ("mujoco", "lerobot", "torch", "robosuite", "hf-libero", "diffusers", "transformers",
                 "numpy", "gymnasium"):
        try:
            out[name] = md.version(name)
        except md.PackageNotFoundError:
            out[name] = None
    return out


def host_info() -> dict:
    return {
        "host": socket.gethostname(),
        "pid": os.getpid(),
        "MUJOCO_EGL_DEVICE_ID": os.environ.get("MUJOCO_EGL_DEVICE_ID"),
        "CUDA_VISIBLE_DEVICES": os.environ.get("CUDA_VISIBLE_DEVICES"),
        "MUJOCO_GL": os.environ.get("MUJOCO_GL"),
    }


def check_libero_paths(run_dir: str) -> dict:
    """Refuse to run if LIBERO would read or write config/assets outside the run directory."""
    cfg_dir = os.environ.get("LIBERO_CONFIG_PATH")
    if not cfg_dir or not cfg_dir.startswith(run_dir):
        raise RuntimeError(f"LIBERO_CONFIG_PATH={cfg_dir!r} is not inside {run_dir}; source wm_env.sh")
    if not (Path(cfg_dir) / "config.yaml").exists():
        raise RuntimeError(f"{cfg_dir}/config.yaml missing (hf_libero would prompt and write a default)")
    from libero.libero import get_assets_path, get_libero_path

    assets = os.path.realpath(get_assets_path())
    paths = {k: os.path.realpath(get_libero_path(k)) for k in ("bddl_files", "init_states")}
    paths["assets(get_assets_path)"] = assets
    for k, p in paths.items():
        if not p.startswith(run_dir) and "/env_lerobot/" not in p:
            raise RuntimeError(f"LIBERO {k} resolves to {p}, outside the run dir")
        if not os.path.exists(p):
            raise RuntimeError(f"LIBERO {k} path {p} does not exist")
    return paths


def now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")
