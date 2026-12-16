"""X3-prep (EXPLORATORY, addendum C): restore the images pi0.5 received at calls 0..min(n_calls, 50)-1 of all 1,500
LIBERO-10 episodes, by exact replay with the phase-1 machinery (comp.render.EpisodeRenderer, unchanged).

  source complementarity/env.sh
  export CUDA_VISIBLE_DEVICES=<i> MUJOCO_EGL_DEVICE_ID=<i>        # from tools/gpu_status.sh; never on server D
  nice -n 10 $COMP_PY -B complementarity/scripts/p5_render.py --workers 8
  $COMP_PY -B complementarity/scripts/p5_render.py --status [--out-json <file>]

Output ($COMP_WORK/pi05/frames/; same file contract as $COMP_WORK/frames of phase 1, read by extract_features.py):
  <stem>.npz        compressed; agent (n,256,256,3) uint8, wrist (n,256,256,3) uint8, call_idx (n), call_t (n), key
                    n = min(n_calls, 50); written atomically
  manifest.jsonl    one line per finished episode (checks, timing)
  errors.jsonl      one line per refused / failed attempt (the episode gets NO frame file)
  COMPLETE          written when all 1,500 episodes have a frame file
  STOP              touch it for a graceful stop (workers finish their current episode); restart resumes
  host.json         start-up self-test of this run

Exactness rule (phase 1, render_frames.py; docs/experiments/01_rendering/pilot.md): the state after the 10 settle steps
must equal the float64 record bit for bit, the replay must never re-anchor, max |qpos - record| over the replayed steps
<= 1e-6, and the proprioception reproduced with the images must match call_state (position and gripper <= 1e-4).
An episode that fails is REFUSED (errors.jsonl, reason replay_not_exact / proprio_mismatch) and never written.
Start-up self-test (CPU only): render_frames.host_selftest() (the SmolVLA pilot episode) AND the same test on the first
pi0.5 pilot episode; if either is not exact the run stops with exit code 3 before any image is rendered.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import json  # noqa: E402
import multiprocessing as mp  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comp import p5_data as PD  # noqa: E402
from comp import render as R  # noqa: E402

FRAMES = PD.frames_dir()
EXACT_TOL, PROP_TOL = 1e-6, 1e-4


def frame_path(stem: str) -> Path:
    return FRAMES / f"{stem}.npz"


def append_jsonl(p: Path, rec: dict):
    with open(p, "a") as f:
        f.write(json.dumps(rec) + "\n")
        f.flush()
        os.fsync(f.fileno())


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
        out = _RENDERER.render_episode(z, n_max=PD.T_MAX)
        d = out["diag"]
        n_exp = min(int(ep["n_calls"]), PD.T_MAX)
        base = dict(key=ep["key"], diag=d, pid=os.getpid(), t_end=time.time())
        if d["n"] != n_exp:
            return dict(base, status="error", reason="n_calls", error=f"rendered {d['n']} calls, expected {n_exp}")
        if d["settle_err"] != 0 or d["n_anchored"] > 0 or not d["track_qpos_err_max"] <= EXACT_TOL:
            return dict(base, status="error", reason="replay_not_exact",
                        error=f"replay_not_exact: settle_err={d['settle_err']:.3g} n_anchored={d['n_anchored']} "
                              f"track_qpos_err_max={d['track_qpos_err_max']:.3g}")
        if not (d["pos_err_max"] <= PROP_TOL and d["grip_err_max"] <= PROP_TOL):
            return dict(base, status="error", reason="proprio_mismatch", error=f"proprioception differs: {d}")
        if not np.array_equal(out["call_t"], np.arange(n_exp) * PD.REPLAN):
            return dict(base, status="error", reason="call_t", error="call_t is not 0, 5, 10, ...")
        nonblack = int((out["agent"].reshape(n_exp, -1).max(1) > 0).sum() + (out["wrist"].reshape(n_exp, -1).max(1) > 0).sum())
        if nonblack != 2 * n_exp:
            return dict(base, status="error", reason="black_frame", error=f"{2 * n_exp - nonblack} black images")
        t2 = time.time()
        dst = frame_path(ep["stem"])
        tmp = dst.with_name(f"{ep['stem']}.tmp{os.getpid()}.npz")
        np.savez_compressed(tmp, agent=out["agent"], wrist=out["wrist"], call_idx=out["call_idx"].astype(np.int64),
                            call_t=out["call_t"].astype(np.int64), key=np.array(ep["key"]))
        os.replace(tmp, dst)
        return dict(key=ep["key"], status="done", stem=ep["stem"], n=int(d["n"]), task_id=ep["task_id"],
                    init=ep["init"], seed=ep["seed"], success=ep["success"], n_calls=ep["n_calls"],
                    pos_err_max=d["pos_err_max"], grip_err_max=d["grip_err_max"], rot_err_max=d["rot_err_max"],
                    settle_err=d["settle_err"], n_anchored=d["n_anchored"], track_qpos_err_max=d["track_qpos_err_max"],
                    sample_substeps=d["sample_substeps"], load_s=t1 - t0, render_s=t2 - t1, write_s=time.time() - t2,
                    bytes=dst.stat().st_size, pid=os.getpid(), t_end=time.time())
    except Exception:
        return dict(key=ep["key"], status="error", reason="exception", error=traceback.format_exc(), pid=os.getpid(),
                    t_end=time.time())


def _init_worker():
    R.write_libero_config()


def pi05_selftest() -> dict:
    """CPU-only replay (no cameras) of the first pi0.5 replay-pilot episode up to call 49: exact on this host?"""
    import p5_replay_pilot as RP

    rec = RP.pilot_set()[0]
    with np.load(PD.campaign_dir() / rec["file"], allow_pickle=False) as zf:
        z = {k: zf[k] for k in zf.files}
    r = R.EpisodeRenderer(json.loads(str(z["meta_json"]))["bddl"], cameras=False)
    d = r.render_episode(z, n_max=PD.T_MAX, images=False)["diag"]
    r.close()
    return dict(key=rec["key"], settle_err=d["settle_err"], n_anchored=d["n_anchored"],
                track_qpos_err_max=d["track_qpos_err_max"], pos_err_max=d["pos_err_max"],
                exact=bool(d["settle_err"] == 0 and d["n_anchored"] == 0 and d["track_qpos_err_max"] <= EXACT_TOL))


def status(a):
    e = PD.episodes()
    done = [s for s in e.stem if frame_path(s).exists()]
    man = PD.read_jsonl(FRAMES / "manifest.jsonl")
    errs = PD.read_jsonl(FRAMES / "errors.jsonl")
    missing = set(e.key) - {m["key"] for m in man if m.get("status") == "done"}
    last = {}
    for r in errs:
        last[r["key"]] = r.get("reason", "exception")
    refused = {k: v for k, v in last.items() if k in missing}
    nbytes = sum(f.stat().st_size for f in FRAMES.glob("*.npz")) if FRAMES.exists() else 0
    good = [m for m in man if m.get("status") == "done" and not m.get("recovered")]
    res = dict(episodes=len(e), with_frames=len(done), manifest_lines=len(man), error_records=len(errs),
               missing=len(missing), missing_by_reason={v: sum(1 for x in refused.values() if x == v)
                                                        for v in sorted(set(refused.values()))},
               missing_keys=sorted(missing)[:50], refused_keys=sorted(refused),
               calls=int(sum(m["n"] for m in man if m.get("status") == "done")),
               calls_expected=int(np.minimum(e.n_calls, PD.T_MAX).sum()),
               frames_bytes=int(nbytes), complete=(FRAMES / "COMPLETE").exists(), stop=(FRAMES / "STOP").exists())
    if good:
        res.update(settle_err_max=max(m["settle_err"] for m in good), n_anchored_total=sum(m["n_anchored"] for m in good),
                   track_qpos_err_max=max(m["track_qpos_err_max"] for m in good),
                   pos_err_max=max(m["pos_err_max"] for m in good), grip_err_max=max(m["grip_err_max"] for m in good),
                   rot_err_max=max(m["rot_err_max"] for m in good),
                   sample_substeps=sorted({s for m in good for s in m["sample_substeps"]}),
                   episodes_checked_in_manifest=len(good))
    if (FRAMES / "host.json").exists():
        res["host_runs"] = PD.read_jsonl(FRAMES / "host.json")
    print(json.dumps(res, indent=1))
    if a.out_json:
        Path(a.out_json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out_json).write_text(json.dumps(res, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0, help="only the first N episodes (testing)")
    ap.add_argument("--set", default="all", choices=("all", "pilot"),
                    help="all 1,500 episodes, or only the 20 episodes of the inventory replay pilot (p5_replay_pilot)")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--out-json", default=None)
    ap.add_argument("--server-label", default="", help="letter of the server in the documents (A, B, C)")
    a = ap.parse_args()
    FRAMES.mkdir(parents=True, exist_ok=True)
    if a.status:
        status(a)
        return
    assert a.workers <= 8
    assert os.environ.get("CUDA_VISIBLE_DEVICES") not in (None, ""), "set CUDA_VISIBLE_DEVICES (tools/gpu_status.sh)"
    assert os.environ.get("MUJOCO_EGL_DEVICE_ID") == os.environ["CUDA_VISIBLE_DEVICES"], "set MUJOCO_EGL_DEVICE_ID too"
    R.write_libero_config()
    import render_frames as RF

    st = dict(time=time.strftime("%Y-%m-%d %H:%M:%S"), server_label=a.server_label,
              cuda_visible_devices=os.environ["CUDA_VISIBLE_DEVICES"], smolvla=RF.host_selftest(),
              pi05=pi05_selftest())
    st["exact"] = bool(st["smolvla"]["exact"] and st["pi05"]["exact"])
    append_jsonl(FRAMES / "host.json", st)
    print(f"host self-test: {json.dumps(st)}", flush=True)
    if not st["exact"]:
        print("STOP: this host does not reproduce the rollout physics exactly; render on another host.", flush=True)
        sys.exit(3)
    e = PD.episodes()
    eps = e.to_dict("records")
    if a.set == "pilot":
        import p5_replay_pilot as RP
        pk = {r["key"] for r in RP.pilot_set()}
        eps = [ep for ep in eps if ep["key"] in pk]
    if a.limit:
        eps = eps[: a.limit]
    man_keys = {m["key"] for m in PD.read_jsonl(FRAMES / "manifest.jsonl")}
    todo = []
    for ep in eps:
        if frame_path(ep["stem"]).exists():
            if ep["key"] not in man_keys:
                with np.load(frame_path(ep["stem"])) as f:
                    n = int(len(f["call_idx"]))
                append_jsonl(FRAMES / "manifest.jsonl", dict(key=ep["key"], status="done", stem=ep["stem"], n=n,
                                                             recovered=True, t_end=time.time()))
            continue
        todo.append(ep)
    # tasks in order: consecutive episodes of a worker mostly share the LIBERO environment
    print(f"[{time.strftime('%H:%M:%S')}] {len(eps)} episodes, {len(eps) - len(todo)} already done, {len(todo)} to render "
          f"with {a.workers} workers on GPU {os.environ['CUDA_VISIBLE_DEVICES']}", flush=True)
    t0 = time.time()
    n_done = n_err = n_calls = 0
    if todo:
        ctx = mp.get_context("spawn")
        with ctx.Pool(a.workers, initializer=_init_worker, maxtasksperchild=200) as pool:
            for res in pool.imap_unordered(_work, todo, chunksize=4):
                if res["status"] == "done":
                    append_jsonl(FRAMES / "manifest.jsonl", res)
                    n_done += 1
                    n_calls += res["n"]
                elif res["status"] == "error":
                    append_jsonl(FRAMES / "errors.jsonl", res)
                    n_err += 1
                    print(f"REFUSED/ERROR {res['key']} [{res['reason']}]: {res['error'].strip().splitlines()[-1]}",
                          flush=True)
                if (n_done + n_err) % 25 == 0 or res["status"] == "error":
                    el = time.time() - t0
                    print(f"[{time.strftime('%H:%M:%S')}] {n_done} done, {n_err} errors, {n_calls} calls in {el:.0f} s "
                          f"({n_calls / max(el, 1e-9):.2f} calls/s)", flush=True)
    el = time.time() - t0
    run = dict(time=time.strftime("%Y-%m-%d %H:%M:%S"), server_label=a.server_label,
               episodes=n_done, errors=n_err, calls=n_calls, seconds=round(el, 1), workers=a.workers,
               calls_per_s=round(n_calls / max(el, 1e-9), 2))
    append_jsonl(FRAMES / "runs.jsonl", run)
    print(f"[{time.strftime('%H:%M:%S')}] this run: {json.dumps(run)}", flush=True)
    missing = [ep for ep in eps if not frame_path(ep["stem"]).exists()]
    if missing:
        print(f"{len(missing)} episodes still without frames (STOP file: {(FRAMES / 'STOP').exists()})")
        sys.exit(1)
    if not a.limit and a.set == "all":
        (FRAMES / "COMPLETE").write_text(json.dumps(dict(n_episodes=len(eps), n_calls_max=PD.T_MAX,
                                                         time=time.strftime("%Y-%m-%d %H:%M:%S"))) + "\n")
        print("all 1,500 episodes done: wrote COMPLETE")


if __name__ == "__main__":
    main()
