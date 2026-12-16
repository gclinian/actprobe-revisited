"""X3 inventory, step 5: does the phase-1 replay machinery (comp.render, unchanged) restore pi0.5 episodes exactly?

  source complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/p5_replay_pilot.py --mode state --tag <host label>
  export CUDA_VISIBLE_DEVICES=<i> MUJOCO_EGL_DEVICE_ID=<i>      # from tools/gpu_status.sh
  $COMP_PY -B complementarity/scripts/p5_replay_pilot.py --mode render --tag <host label>

Pilot set (fixed before looking at any replay): for each of the 10 tasks, the scene with the smallest initial-state
index that has both outcomes among its pi0.5 replicates; from it the failed replicate and the successful replicate with
the smallest noise seed -> 20 episodes (10 failed, 10 successful).

--mode state : CPU only, no cameras. Replays the WHOLE episode (all calls) with comp.render.EpisodeRenderer and applies
               the phase-1 exactness rule of render_frames.py: settle state bit-identical to the float64 record, no
               re-anchoring, max |qpos - record| <= 1e-6 over every replayed step; plus the proprioception check
               (reproduced call_state within 1e-4). Also runs render_frames.host_selftest() (SmolVLA pilot episode).
--mode render: GPU (EGL); same replay with cameras for calls 0..49 (aligned cutoff c' = 50), writes the two images per
               call to $COMP_WORK/pi05_probe/frames/<stem>.npz (same layout as $COMP_WORK/frames) and times it.
Outputs: $COMP_WORK/out/08_second_policy/replay_<mode>_<tag>.csv and .json. Reads only data/pi05_nominal/campaign6_valid.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import render as R  # noqa: E402

AUDIT = Path(os.environ["ACTPROBE_AUDIT_ROOT"])
PI05_DIR = AUDIT / "data/pi05_nominal/campaign6_valid"
WORK = Path(os.environ["COMP_WORK"])
OUT = WORK / "out/08_second_policy"
FRAMES = WORK / "pi05_probe/frames"
EXACT_TOL, PROP_TOL = 1e-6, 1e-4


def pilot_set() -> list[dict]:
    recs = [json.loads(l) for l in open(PI05_DIR / "episodes.jsonl") if l.strip()]
    df = pd.DataFrame(recs)
    df = df[df.bench == "libero_10"]
    out = []
    for t in sorted(df.task_id.unique()):
        g = df[df.task_id == t]
        for i in sorted(g.init.unique()):
            s = g[g.init == i].sort_values("seed")
            if s.success.any() and (~s.success).any():
                out.append(s[~s.success].iloc[0].to_dict())
                out.append(s[s.success].iloc[0].to_dict())
                break
    return out


def work(args):
    mode, eps = args
    rows = []
    bddl = None
    r = None
    for rec in eps:
        t0 = time.time()
        with np.load(PI05_DIR / rec["file"], allow_pickle=False) as zf:
            z = {k: zf[k] for k in zf.files}
        meta = json.loads(str(z["meta_json"]))
        if r is None or meta["bddl"] != bddl:
            if r is not None:
                r.close()
            bddl = meta["bddl"]
            r = R.EpisodeRenderer(bddl, cameras=(mode == "render"))
        n_max = len(z["call_t"]) if mode == "state" else 50
        out = r.render_episode(z, n_max=n_max, images=(mode == "render"))
        d = out["diag"]
        dt = time.time() - t0
        row = dict(key=rec["key"], task_id=int(rec["task_id"]), init=int(rec["init"]), seed=int(rec["seed"]),
                   success=int(bool(rec["success"])), n_calls=int(rec["n_calls"]), n_replayed_calls=int(d["n"]),
                   steps_replayed=int(out["call_t"][-1]), settle_err=d["settle_err"], n_anchored=d["n_anchored"],
                   track_qpos_err_max=d["track_qpos_err_max"], pos_err_max=d["pos_err_max"],
                   grip_err_max=d["grip_err_max"], rot_err_max=d["rot_err_max"],
                   sample_substeps=" ".join(map(str, d["sample_substeps"])), seconds=round(dt, 2))
        row["exact"] = bool(d["settle_err"] == 0 and d["n_anchored"] == 0 and d["track_qpos_err_max"] <= EXACT_TOL)
        row["prop_ok"] = bool(d["pos_err_max"] <= PROP_TOL and d["grip_err_max"] <= PROP_TOL)
        if mode == "render":
            stem = Path(rec["file"]).name[:-4]
            FRAMES.mkdir(parents=True, exist_ok=True)
            tmp = FRAMES / f"{stem}.tmp.npz"
            np.savez_compressed(tmp, agent=out["agent"], wrist=out["wrist"], call_idx=out["call_idx"],
                                call_t=out["call_t"], key=np.array(rec["key"]))
            os.replace(tmp, FRAMES / f"{stem}.npz")
            row["frame_bytes"] = (FRAMES / f"{stem}.npz").stat().st_size
            row["agent_mean"] = float(out["agent"].mean())
            row["agent_nonblack_calls"] = int((out["agent"].reshape(len(out["agent"]), -1).max(1) > 0).sum())
        rows.append(row)
        print(json.dumps(row), flush=True)
    if r is not None:
        r.close()
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("state", "render"), required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    eps = pilot_set()
    info = dict(mode=a.mode, tag=a.tag, n_episodes=len(eps), started=time.strftime("%Y-%m-%d %H:%M:%S"),
                cuda_visible_devices=os.environ.get("CUDA_VISIBLE_DEVICES"),
                egl_device=os.environ.get("MUJOCO_EGL_DEVICE_ID"))
    if a.mode == "state":
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import render_frames as RF  # noqa: E402
        info["host_selftest_smolvla"] = RF.host_selftest()
    by_task = {}
    for e in eps:
        by_task.setdefault(int(e["task_id"]), []).append(e)
    jobs = [(a.mode, v) for _, v in sorted(by_task.items())]
    with Pool(min(8, a.workers, len(jobs))) as pool:
        rows = [r for rs in pool.map(work, jobs) for r in rs]
    df = pd.DataFrame(rows).sort_values(["task_id", "success"])
    df.to_csv(OUT / f"replay_{a.mode}_{a.tag}.csv", index=False)
    info.update(n_exact=int(df.exact.sum()), n_prop_ok=int(df.prop_ok.sum()),
                settle_err_max=float(df.settle_err.max()), n_anchored_total=int(df.n_anchored.sum()),
                track_qpos_err_max=float(df.track_qpos_err_max.max()), pos_err_max=float(df.pos_err_max.max()),
                grip_err_max=float(df.grip_err_max.max()), calls_replayed=int(df.n_replayed_calls.sum()),
                steps_replayed=int(df.steps_replayed.sum()), episode_seconds_sum=float(df.seconds.sum()),
                wall_seconds=round(time.time() - t0, 1), workers=min(8, a.workers, len(jobs)),
                sample_substeps=sorted({s for x in df.sample_substeps for s in str(x).split()}))
    if a.mode == "render":
        info["frame_bytes_total"] = int(df.frame_bytes.sum())
        info["calls_per_second_wall"] = round(info["calls_replayed"] / info["wall_seconds"], 2)
    json.dump(info, open(OUT / f"replay_{a.mode}_{a.tag}.json", "w"), indent=1)
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
