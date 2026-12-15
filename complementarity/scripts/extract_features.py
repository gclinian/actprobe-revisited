"""Extract frozen-encoder features (RQ3, pre-registration 5.1) from the rendered frames.

Input contract (written by the renderer), one file per episode:
    $COMP_WORK/frames/<stem>.npz   agent (n,256,256,3) uint8, wrist (n,256,256,3) uint8, call_idx (n), call_t (n), key
    $COMP_WORK/frames/manifest.jsonl   one line per finished episode
    $COMP_WORK/frames/COMPLETE         everything rendered
Output, one file per episode:
    $COMP_WORK/feats/<tag>/<stem>.npz  agent_cls, agent_pm, wrist_cls, wrist_pm (n, D) float16, call_idx, call_t, key
    $COMP_WORK/feats/<tag>/overflow.jsonl   one line per episode with a float16 overflow (should stay empty)
    $COMP_WORK/feats/<tag>/COMPLETE         written by --watch when frames/COMPLETE exists and all files are done
Writes are atomic (temporary file + rename); finished files are skipped; a STOP file in the output directory or in
$COMP_WORK ends the run after the current file.

Usage (on a server, after "source complementarity/env.sh" and exporting CUDA_VISIBLE_DEVICES from gpu_status.sh):
    $COMP_PY -B complementarity/scripts/extract_features.py --tag dinov3_vitb16            # one pass
    $COMP_PY -B complementarity/scripts/extract_features.py --tag dinov3_vitb16 --watch    # until frames/COMPLETE
    $COMP_PY -B complementarity/scripts/extract_features.py --tag dinov3_vitb16 --status
    $COMP_PY -B complementarity/scripts/extract_features.py --tag dinov3_vitb16 --bench --out-json <file>
    $COMP_PY -B complementarity/scripts/extract_features.py --tag dinov3_vitb16 --sanity --out-json <file>
--frames-dir / --feats-dir override the two directories (used for the synthetic test).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import queue
import time
from pathlib import Path

import numpy as np

F16_MAX = float(np.finfo(np.float16).max)
FRAME_KEYS = ("agent", "wrist", "call_idx", "call_t", "key")
DEFAULT_BATCH = 128


def log(msg: str) -> None:
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}", flush=True)


def frame_files(frames_dir: Path) -> list[Path]:
    return sorted(p for p in frames_dir.glob("*.npz") if not p.name.startswith(".") and ".tmp" not in p.name)


def load_frames(path: Path):
    """Return the frame dict, or None if the file is not (yet) complete and readable."""
    try:
        with np.load(path, allow_pickle=False) as z:
            if not all(k in z.files for k in FRAME_KEYS):
                return None
            return {k: z[k] for k in FRAME_KEYS}
    except Exception:
        return None


def atomic_savez(path: Path, **arrays) -> None:
    tmp = path.with_name(f".{path.stem}.{os.getpid()}.tmp.npz")
    with open(tmp, "wb") as f:
        np.savez(f, **arrays)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def stop_requested(feats_dir: Path) -> bool:
    work = os.environ.get("COMP_WORK", "")
    return (feats_dir / "STOP").exists() or (bool(work) and (Path(work) / "STOP").exists())


def to_f16(name: str, a: np.ndarray, report: dict) -> np.ndarray:
    n_over = int((np.abs(a) > F16_MAX).sum())
    if n_over:
        report[name] = {"n_overflow": n_over, "max_abs": float(np.abs(a).max())}
    return a.astype(np.float16)


def extract_one(enc, src: Path, dst: Path, fr: dict, batch: int, feats_dir: Path) -> dict:
    n = len(fr["call_idx"])
    for cam in ("agent", "wrist"):
        if fr[cam].shape[0] != n:
            raise ValueError(f"{src.name}: {cam} has {fr[cam].shape[0]} frames, call_idx has {n}")
    out, over = {}, {}
    for cam in ("agent", "wrist"):
        cls, pm = enc.encode(fr[cam], batch_size=batch)
        if not (np.isfinite(cls).all() and np.isfinite(pm).all()):
            raise FloatingPointError(f"{src.name}: non-finite {cam} features")
        out[f"{cam}_cls"] = to_f16(f"{cam}_cls", cls, over)
        out[f"{cam}_pm"] = to_f16(f"{cam}_pm", pm, over)
    if over:
        with open(feats_dir / "overflow.jsonl", "a") as f:
            f.write(json.dumps({"stem": src.stem, **over}) + "\n")
        log(f"WARNING float16 overflow in {src.stem}: {over}")
    atomic_savez(dst, **out, call_idx=fr["call_idx"], call_t=fr["call_t"], key=fr["key"],
                 encoder=np.array(enc.tag))
    return {"n": n, "overflow": bool(over)}


def pending(frames_dir: Path, feats_dir: Path) -> list[Path]:
    return [p for p in frame_files(frames_dir) if not (feats_dir / p.name).exists()]


def run_pass(enc, frames_dir: Path, feats_dir: Path, batch: int) -> tuple[int, int, bool]:
    """Process every pending readable frames file once. Returns (done, not_ready, stopped)."""
    todo = pending(frames_dir, feats_dir)
    done = not_ready = 0
    q: queue.Queue = queue.Queue(maxsize=2)

    def reader():                                        # prefetch the next file from the network disk
        for p in todo:
            q.put((p, load_frames(p)))
        q.put(None)

    threading.Thread(target=reader, daemon=True).start()
    while (item := q.get()) is not None:
        if stop_requested(feats_dir):
            log("STOP file found; ending after the current file")
            return done, not_ready, True
        p, fr = item
        if fr is None:
            not_ready += 1
            continue
        dst = feats_dir / p.name
        if dst.exists():
            continue
        t0 = time.time()
        r = extract_one(enc, p, dst, fr, batch, feats_dir)
        done += 1
        log(f"{p.stem}: {r['n']} calls x 2 cameras in {time.time() - t0:.1f} s")
    return done, not_ready, False


def status(frames_dir: Path, feats_dir: Path) -> None:
    ff = frame_files(frames_dir)
    done = [p for p in ff if (feats_dir / p.name).exists()]
    n_man = sum(1 for _ in open(frames_dir / "manifest.jsonl")) if (frames_dir / "manifest.jsonl").exists() else 0
    n_over = sum(1 for _ in open(feats_dir / "overflow.jsonl")) if (feats_dir / "overflow.jsonl").exists() else 0
    print(json.dumps({
        "frames_dir": str(frames_dir), "feats_dir": str(feats_dir),
        "frames_files": len(ff), "manifest_lines": n_man, "frames_COMPLETE": (frames_dir / "COMPLETE").exists(),
        "features_done": len(done), "features_pending": len(ff) - len(done),
        "feats_COMPLETE": (feats_dir / "COMPLETE").exists(), "episodes_with_f16_overflow": n_over,
        "STOP": stop_requested(feats_dir)}, indent=1))


def gpu_name() -> str:
    import torch
    if not torch.cuda.is_available():
        return "cpu"
    return torch.cuda.get_device_name(0).replace("NVIDIA ", "").replace("GeForce ", "")


def bench(enc, batch: int, reps: int) -> dict:
    import torch
    rng = np.random.default_rng(0)
    sync = torch.cuda.synchronize if enc.device.type == "cuda" else (lambda: None)
    # throughput at a large batch (preprocessing from uint8 on the host included)
    big = rng.integers(0, 256, (batch, 256, 256, 3), dtype=np.uint8)
    for _ in range(3):
        enc.encode(big, batch_size=batch)
    sync()
    n_it, t0 = 10, time.perf_counter()
    for _ in range(n_it):
        enc.encode(big, batch_size=batch)
    sync()
    ips = n_it * batch / (time.perf_counter() - t0)
    # latency of one policy call: agent + wrist image, batch of 2, uint8 host array -> features on the host
    two = rng.integers(0, 256, (2, 256, 256, 3), dtype=np.uint8)
    for _ in range(30):
        enc.encode(two, batch_size=2)
    sync()
    lat = []
    for _ in range(reps):
        t0 = time.perf_counter()
        enc.encode(two, batch_size=2)               # returns numpy, so the GPU work is finished
        lat.append((time.perf_counter() - t0) * 1e3)
    lat = np.array(lat)
    return {"encoder": enc.tag, "gpu": gpu_name(), "dtype": "float32", "tf32": False,
            "throughput_batch": batch, "throughput_images_per_s": round(float(ips), 1),
            "latency_call_images": 2, "latency_reps": reps, "latency_warmup": 30,
            "latency_ms_median": round(float(np.median(lat)), 3),
            "latency_ms_p10": round(float(np.percentile(lat, 10)), 3),
            "latency_ms_p90": round(float(np.percentile(lat, 90)), 3),
            "note": "latency = host uint8 (2,256,256,3) -> preprocessing -> forward -> CLS and patch mean back on host"}


def sanity(enc, frames_dir: Path, batch: int) -> dict:
    """Weights loaded, determinism, distinctness, finiteness; on real frames if any are readable, else synthetic."""
    import torch
    from safetensors import safe_open
    res = {"encoder": enc.tag, "gpu": gpu_name(), "weights_file": Path(enc.weights_path).parent.name}
    with safe_open(enc.weights_path, "pt") as f:
        k = "blocks.11.mlp.fc2.weight" if "blocks.11.mlp.fc2.weight" in f.keys() else sorted(f.keys())[-1]
        ref = f.get_tensor(k).float()
    got = dict(enc.model.named_parameters())[k].detach().float().cpu()
    res["weights_match_file"] = bool(torch.equal(ref, got))
    imgs, source = None, "synthetic (6 noise images, 1 gradient, 1 black)"
    for p in frame_files(frames_dir)[:3]:
        fr = load_frames(p)
        if fr is not None and len(fr["call_idx"]) >= 4:
            imgs = np.concatenate([fr["agent"][:8], fr["wrist"][:8]])
            source = f"frames file {p.stem} in {frames_dir.name}/ of {frames_dir.parent.name}/"
            break
    if imgs is None:
        rng = np.random.default_rng(1)
        yy, xx = np.mgrid[0:256, 0:256]
        grad = np.stack([xx, yy, (xx + yy) // 2], -1).astype(np.uint8)
        imgs = np.concatenate([rng.integers(0, 256, (6, 256, 256, 3), dtype=np.uint8), grad[None],
                               np.zeros((1, 256, 256, 3), np.uint8)])
    res["source"], res["n_images"] = source, int(len(imgs))
    c1, p1 = enc.encode(imgs, batch_size=batch)
    c2, p2 = enc.encode(imgs, batch_size=batch)
    res["same_input_max_abs_diff_cls"] = float(np.abs(c1 - c2).max())
    res["same_input_max_abs_diff_pm"] = float(np.abs(p1 - p2).max())
    res["identical_across_runs"] = bool(np.array_equal(c1, c2) and np.array_equal(p1, p2))
    # batch composition: the same images encoded one by one
    c3 = np.concatenate([enc.encode(imgs[i:i + 1], batch_size=1)[0] for i in range(len(imgs))])
    res["batch1_vs_batched_max_abs_diff_cls"] = float(np.abs(c1 - c3).max())
    d = np.linalg.norm(c1[:, None] - c1[None], axis=-1)
    off = d[~np.eye(len(d), dtype=bool)]
    res["min_pairwise_l2_cls_different_images"] = float(off.min())
    dp = np.linalg.norm(p1[:, None] - p1[None], axis=-1)[~np.eye(len(d), dtype=bool)]
    res["min_pairwise_l2_pm_different_images"] = float(dp.min())
    res["cls_norm_mean"] = float(np.linalg.norm(c1, axis=1).mean())
    res["different_images_differ"] = bool(off.min() > 0 and dp.min() > 0)
    res["no_nan"] = bool(np.isfinite(c1).all() and np.isfinite(p1).all())
    res["max_abs_feature"] = float(max(np.abs(c1).max(), np.abs(p1).max()))
    res["float16_overflow"] = bool(res["max_abs_feature"] > F16_MAX)
    res["dim"] = int(c1.shape[1])
    res["pass"] = bool(res["weights_match_file"] and res["identical_across_runs"]
                       and res["different_images_differ"] and res["no_nan"] and not res["float16_overflow"])
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag", default="dinov3_vitb16")
    ap.add_argument("--frames-dir", type=Path, default=None)
    ap.add_argument("--feats-dir", type=Path, default=None)
    ap.add_argument("--batch", type=int, default=DEFAULT_BATCH)
    ap.add_argument("--watch", action="store_true", help="keep going until frames/COMPLETE and all done")
    ap.add_argument("--poll", type=float, default=60.0, help="seconds between scans in --watch")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--bench", action="store_true")
    ap.add_argument("--bench-batch", type=int, default=256)
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--sanity", action="store_true")
    ap.add_argument("--out-json", type=Path, default=None)
    a = ap.parse_args()

    work = Path(os.environ["COMP_WORK"])
    frames_dir = a.frames_dir or work / "frames"
    feats_dir = a.feats_dir or work / "feats" / a.tag
    if a.status:
        status(frames_dir, feats_dir)
        return 0
    if not os.environ.get("CUDA_VISIBLE_DEVICES"):
        sys.exit("CUDA_VISIBLE_DEVICES is not set: pick a GPU with tools/gpu_status.sh first")

    from comp.vision import load_encoder
    enc = load_encoder(a.tag)
    log(f"encoder {enc.tag} on {enc.device} ({gpu_name()}), dim {enc.dim}, prefix tokens {enc.n_prefix}")

    if a.bench or a.sanity:
        res = bench(enc, a.bench_batch, a.reps) if a.bench else sanity(enc, frames_dir, a.batch)
        print(json.dumps(res, indent=1))
        if a.out_json:
            a.out_json.parent.mkdir(parents=True, exist_ok=True)
            a.out_json.write_text(json.dumps(res, indent=1) + "\n")
        return 0 if (a.bench or res["pass"]) else 1

    feats_dir.mkdir(parents=True, exist_ok=True)
    total = 0
    while True:
        frames_complete = (frames_dir / "COMPLETE").exists()   # read before the pass: no file can be missed
        done, not_ready, stopped = run_pass(enc, frames_dir, feats_dir, a.batch)
        total += done
        if stopped:
            return 0
        left = len(pending(frames_dir, feats_dir))
        log(f"pass: {done} extracted, {not_ready} not readable yet, {left} pending, total {total}")
        if not a.watch:
            return 0
        if frames_complete and left == 0:
            (feats_dir / "COMPLETE").write_text(f"{time.strftime('%Y-%m-%d %H:%M:%S')} "
                                                f"{len(frame_files(frames_dir))} files\n")
            log("all frames extracted; wrote COMPLETE")
            return 0
        if done == 0:
            for _ in range(int(a.poll)):
                if stop_requested(feats_dir):
                    log("STOP file found")
                    return 0
                time.sleep(1)


if __name__ == "__main__":
    sys.exit(main())
