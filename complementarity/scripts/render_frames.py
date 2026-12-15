"""Render the camera images the policy received at policy calls 0..n-1 (n = min(n_calls, 25)) of LIBERO-10 episodes.

  source complementarity/env.sh
  export CUDA_VISIBLE_DEVICES=<i> MUJOCO_EGL_DEVICE_ID=<i>        # from tools/gpu_status.sh
  $COMP_PY -B complementarity/scripts/render_frames.py --set l10 --workers 8      # full job (3,000 episodes)
  $COMP_PY -B complementarity/scripts/render_frames.py --set pilot --workers 4    # W2a pilot (100 episodes)
  $COMP_PY -B complementarity/scripts/render_frames.py --status

Output contract (read by the feature extraction step; do not change):
  $COMP_WORK/frames/<episode file stem>.npz   compressed; agent (n,256,256,3) uint8, wrist (n,256,256,3) uint8,
                                              call_idx (n) int, call_t (n) int, key (str)
                                              written atomically (temporary name, then rename)
  $COMP_WORK/frames/manifest.jsonl            one line per finished episode (key, stem, n, checks, timing)
  $COMP_WORK/frames/COMPLETE                  written when every episode of the FULL set (--set l10) is done
  $COMP_WORK/frames/STOP                      touch it for a graceful stop (workers finish their current episode)
  $COMP_WORK/frames/errors.jsonl              one line per failed attempt (the episode is retried on restart)
Restart-safe: an episode whose npz exists is skipped (a missing manifest line is re-created from the file).

Each episode also re-checks itself, and an episode that fails a check is recorded in errors.jsonl and gets NO frame
file:
  * exact replay: the state after the 10 settle steps must equal the float64 record bit for bit (settle_err == 0),
    the open-loop replay must reproduce every recorded simulator state (max |qpos diff| over the replayed steps
    <= --exact_tol, default 1e-6) and must never need re-anchoring (n_anchored == 0). The replay is
    bit-exact only on a host whose CPU physics matches the rollout host's; on another host small floating-point
    differences can grow through contacts, the renderer re-anchors, and the images then differ from what the policy
    saw by up to tens of grey levels although the proprioception still matches to ~1e-6 (independent audit, see
    docs/experiments/01_rendering/pilot.md). Such episodes are refused here (error reason "replay_not_exact") and
    must be rendered on a host where the replay is exact (run render_pilot_checks.py drift there first).
    Before rendering, main() runs a host self-test (CPU only, one pilot episode): if the settle state is not
    bit-exact on this host the run stops at once with exit code 3 (the host does not reproduce the rollout physics).
  * proprioception: the proprioception reproduced together with the images must match the recorded call_state
    (max |position diff| <= --tol, default 1e-4; stored in the manifest).
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
import sys
import time
import traceback
from pathlib import Path

import numpy as np

from comp import render as R

FRAMES = Path(os.environ.get("COMP_WORK", "")) / "frames"


def frame_path(stem: str) -> Path:
    return FRAMES / f"{stem}.npz"


def read_jsonl(p: Path) -> list[dict]:
    out = []
    if p.exists():
        for line in open(p):
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    return out


def append_jsonl(p: Path, rec: dict):
    with open(p, "a") as f:
        f.write(json.dumps(rec) + "\n")
        f.flush()
        os.fsync(f.fileno())


def select(args) -> list[dict]:
    if args.set == "l10":
        eps = R.l10_episodes()
    elif args.set == "pilot":
        eps = R.pilot_episodes()
    else:
        keys = [l.strip() for l in open(args.set) if l.strip()]
        allk = {e["key"]: e for e in R.l10_episodes()}
        eps = [allk[k] for k in keys]
    if args.limit:
        eps = eps[: args.limit]
    return eps


# ------------------------------------------------------------------ worker
_RENDERER = None


def _work(ep: dict) -> dict:
    global _RENDERER
    if (FRAMES / "STOP").exists():
        return dict(key=ep["key"], status="stopped")
    t0 = time.time()
    try:
        with np.load(ep["path"], allow_pickle=False) as zf:
            z = {k: zf[k] for k in zf.files}
        meta = json.loads(str(z["meta_json"]))
        assert meta["key"] == ep["key"], (meta["key"], ep["key"])
        if _RENDERER is None or _RENDERER.bddl != meta["bddl"]:
            if _RENDERER is not None:
                _RENDERER.close()
            _RENDERER = None
            _RENDERER = R.EpisodeRenderer(meta["bddl"], cameras=True)
        t1 = time.time()
        out = _RENDERER.render_episode(z)
        d = out["diag"]
        if d["settle_err"] != 0 or d["n_anchored"] > 0 or not d["track_qpos_err_max"] <= ep["exact_tol"]:
            return dict(key=ep["key"], status="error", reason="replay_not_exact", diag=d,
                        error=f"replay_not_exact: settle_err={d['settle_err']:.3g} n_anchored={d['n_anchored']} "
                              f"track_qpos_err_max={d['track_qpos_err_max']:.3g} (exact_tol {ep['exact_tol']:g})",
                        pid=os.getpid(), t_end=time.time())
        if not (d["pos_err_max"] <= ep["tol"] and d["grip_err_max"] <= ep["tol"]):
            return dict(key=ep["key"], status="error", reason="proprio_mismatch", diag=d,
                        error=f"reproduced proprioception differs from call_state: {d}", pid=os.getpid(),
                        t_end=time.time())
        t2 = time.time()
        dst = frame_path(ep["stem"])
        tmp = dst.with_name(f"{ep['stem']}.tmp{os.getpid()}.npz")
        np.savez_compressed(tmp, agent=out["agent"], wrist=out["wrist"], call_idx=out["call_idx"].astype(np.int64),
                            call_t=out["call_t"].astype(np.int64), key=np.array(ep["key"]))
        os.replace(tmp, dst)
        return dict(key=ep["key"], status="done", stem=ep["stem"], n=int(d["n"]), task_id=ep["task_id"],
                    init=ep["init"], seed=ep["seed"], campaign=ep["campaign"], success=ep["success"],
                    pos_err_max=d["pos_err_max"], grip_err_max=d["grip_err_max"], rot_err_max=d["rot_err_max"],
                    settle_err=d["settle_err"], n_anchored=d["n_anchored"], first_anchored=d["first_anchored"],
                    track_qpos_err_max=d["track_qpos_err_max"],
                    sample_substeps=d["sample_substeps"], load_s=t1 - t0, render_s=t2 - t1, write_s=time.time() - t2,
                    bytes=dst.stat().st_size, pid=os.getpid(), t_end=time.time())
    except Exception:
        return dict(key=ep["key"], status="error", reason="exception", error=traceback.format_exc(), pid=os.getpid(),
                    t_end=time.time())


def _init_worker():
    R.write_libero_config()


def host_selftest() -> dict:
    """CPU-only replay of the first pilot episode on this host: does it reproduce the rollout physics bit for bit?
    (On the hosts tested, either every episode's settle state is exact or none is; see pilot.md.)"""
    ep = R.pilot_episodes()[0]
    with np.load(ep["path"], allow_pickle=False) as zf:
        z = {k: zf[k] for k in zf.files}
    r = R.EpisodeRenderer(json.loads(str(z["meta_json"]))["bddl"], cameras=False)
    d = r.render_episode(z, images=False)["diag"]
    r.close()
    return dict(key=ep["key"], settle_err=d["settle_err"], n_anchored=d["n_anchored"],
                track_qpos_err_max=d["track_qpos_err_max"],
                exact=bool(d["settle_err"] == 0 and d["n_anchored"] == 0 and d["track_qpos_err_max"] <= 1e-6))


# ------------------------------------------------------------------ main
def status(args):
    eps = R.l10_episodes()
    done = sum(frame_path(e["stem"]).exists() for e in eps)
    man = read_jsonl(FRAMES / "manifest.jsonl")
    errs = read_jsonl(FRAMES / "errors.jsonl")
    nbytes = sum(f.stat().st_size for f in FRAMES.glob("*.npz")) if FRAMES.exists() else 0
    print(f"frames dir: $COMP_WORK/frames")
    print(f"L10 episodes with frames: {done} / {len(eps)}   manifest lines: {len(man)}   error records: {len(errs)}")
    print(f"npz on disk: {nbytes / 1e9:.2f} GB   COMPLETE: {(FRAMES / 'COMPLETE').exists()}   STOP: {(FRAMES / 'STOP').exists()}")
    missing = {e["key"] for e in eps if not frame_path(e["stem"]).exists()}
    last = {}
    for r in errs:
        last[r["key"]] = r.get("reason", "exception")
    by = {}
    for k, why in last.items():
        if k in missing:
            by[why] = by.get(why, 0) + 1
    if by:
        print("missing episodes by reason of their last error: " + ", ".join(f"{k} {v}" for k, v in sorted(by.items()))
              + "   (replay_not_exact: re-render on a host where render_pilot_checks.py drift reports 0 anchors)")
    if man:
        r = [m.get("render_s", 0) + m.get("load_s", 0) + m.get("write_s", 0) for m in man[-50:]]
        print(f"last {len(r)} episodes: mean {np.mean(r):.1f} s per episode per worker; "
              f"max pos err {max(m['pos_err_max'] for m in man):.2e} m, max grip err {max(m['grip_err_max'] for m in man):.2e}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", default="l10", help="l10 (3,000 episodes) | pilot (100) | a file with one key per line")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0, help="only the first N episodes of the set (testing)")
    ap.add_argument("--tol", type=float, default=1e-4, help="max |reproduced - recorded| proprioception (m / qpos)")
    ap.add_argument("--exact_tol", type=float, default=1e-6,
                    help="max |replayed - recorded| qpos over the replay; above it, or if the replay had to re-anchor, "
                         "the episode is refused (replay_not_exact)")
    ap.add_argument("--status", action="store_true")
    args = ap.parse_args()
    FRAMES.mkdir(parents=True, exist_ok=True)
    if args.status:
        status(args)
        return
    assert os.environ.get("CUDA_VISIBLE_DEVICES") not in (None, ""), "set CUDA_VISIBLE_DEVICES (tools/gpu_status.sh)"
    assert os.environ.get("MUJOCO_EGL_DEVICE_ID") == os.environ["CUDA_VISIBLE_DEVICES"], "set MUJOCO_EGL_DEVICE_ID too"
    R.write_libero_config()
    st = host_selftest()
    print(f"host self-test: {st}", flush=True)
    if not st["exact"]:
        print("STOP: this host does not reproduce the rollout physics exactly (settle state differs from the float64 "
              "record); its images would differ from what the policy saw. Render on another host.", flush=True)
        sys.exit(3)
    eps = select(args)
    man_keys = {m["key"] for m in read_jsonl(FRAMES / "manifest.jsonl")}
    todo = []
    for e in eps:
        if frame_path(e["stem"]).exists():
            if e["key"] not in man_keys:  # finished but the manifest line was lost (crash between rename and append)
                with np.load(frame_path(e["stem"])) as f:
                    n = int(len(f["call_idx"]))
                append_jsonl(FRAMES / "manifest.jsonl", dict(key=e["key"], status="done", stem=e["stem"], n=n,
                                                             recovered=True, t_end=time.time()))
            continue
        todo.append(dict(e, tol=args.tol, exact_tol=args.exact_tol))
    print(f"[{time.strftime('%H:%M:%S')}] set {args.set}: {len(eps)} episodes, {len(eps) - len(todo)} already done, "
          f"{len(todo)} to render with {args.workers} workers on GPU {os.environ['CUDA_VISIBLE_DEVICES']}", flush=True)
    t0 = time.time()
    n_done = n_err = n_calls = 0
    if todo:
        ctx = mp.get_context("spawn")
        with ctx.Pool(args.workers, initializer=_init_worker, maxtasksperchild=200) as pool:
            for res in pool.imap_unordered(_work, todo, chunksize=1):
                if res["status"] == "done":
                    append_jsonl(FRAMES / "manifest.jsonl", res)
                    n_done += 1
                    n_calls += res["n"]
                elif res["status"] == "error":
                    append_jsonl(FRAMES / "errors.jsonl", res)
                    n_err += 1
                    print(f"ERROR {res['key']} [{res['reason']}]: {res['error'].strip().splitlines()[-1]}", flush=True)
                if (n_done + n_err) % 20 == 0 or res["status"] == "error":
                    el = time.time() - t0
                    print(f"[{time.strftime('%H:%M:%S')}] {n_done} done, {n_err} errors, {n_calls} calls in {el:.0f} s "
                          f"({n_calls / max(el, 1e-9):.2f} calls/s overall)", flush=True)
    el = time.time() - t0
    print(f"[{time.strftime('%H:%M:%S')}] this run: {n_done} episodes, {n_calls} calls ({2 * n_calls} images), "
          f"{n_err} errors, {el:.0f} s, {n_calls / max(el, 1e-9):.2f} calls/s with {args.workers} workers", flush=True)
    missing = [e for e in eps if not frame_path(e["stem"]).exists()]
    if missing:
        print(f"{len(missing)} episodes of the set still missing (STOP file: {(FRAMES / 'STOP').exists()})")
        sys.exit(1)
    if args.set == "l10" and not args.limit:
        (FRAMES / "COMPLETE").write_text(json.dumps(dict(n_episodes=len(eps), time=time.strftime("%Y-%m-%d %H:%M:%S"),
                                                         n_calls_max=R.N_CALLS_MAX)) + "\n")
        print("all 3,000 episodes done: wrote COMPLETE")
    else:
        print("all requested episodes done (COMPLETE is only written for the full set --set l10)")


if __name__ == "__main__":
    main()
