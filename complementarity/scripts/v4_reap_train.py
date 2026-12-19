"""V4, experiment E2 (EXPLORATORY): train ReAP (official code, adapted data path) for one fold and training seed.

  source <mirror>/complementarity/env.sh
  export CUDA_VISIBLE_DEVICES=<gpu from tools/gpu_status.sh>
  nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_train.py --fold 0 --seed 0 --stage all

Stages (each one a separate process; resumable: an unfinished stage restarts from its last step checkpoint):
  detector   official reap.training.trainer.main (stage 1, DetectorStage) with our AdapterDataModule
  predictor  official reap.training.trainer.main (stage 2, PredictorStage) with the stage-1 best.pt; the frozen
             stage-1 observation latents of the train / calibration / validation calls are computed once per run
  all        detector, then predictor, then timing.json

Official configuration: configs/{detector,predictor}/pi0_libero.yaml of the clone, all model, optimizer, schedule,
loss, checkpoint and selection values unchanged; only the paths and data.name are set, and the micro-batch layout
4 x 16 accumulation is regrouped as 64 x 1 (the StepBatchSampler then yields exactly the same 64 samples per
optimizer step and the class-balanced BCE is the same mean; see external_method.md section 8).

Writes only under $COMP_WORK/v4/e2/runs/fold<f>/ (configs, checkpoints, validation_history.json, timing.json).
After a stage has finished, its intermediate step*.pt checkpoints are deleted (best.pt and final.pt stay).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v4_reap_common as C  # noqa: E402

import yaml  # noqa: E402

NAME = "smolvla_l10"
BATCH, ACCUM = 64, 1


def stage_dir(root: Path, seed: int, stage: str) -> Path:
    return root / "runs" / NAME / f"seed{seed}" / stage


def write_configs(fold: int, seed: int, root: Path) -> dict:
    src = C.reap_src() / "configs"
    fd = C.fold_dir(fold)
    cfg_dir = root / "config"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    for stage in ("detector", "predictor"):
        cfg = yaml.safe_load((src / stage / "pi0_libero.yaml").read_text())
        cfg["data"]["name"] = NAME
        cfg["data"]["paths"] = {
            "dataset": str(fd), "normalization": str(fd / "normalization.json"),
            "splits": {s: str(fd / f"{s}.json") for s in ("train", "calibration", "validation", "test")}}
        assert cfg["data"]["observation"]["cameras"] == list(C.CAMERAS)
        assert cfg["data"]["action"] == {"dimension": 7, "horizon": 10, "format": "policy_actions"}
        loop = cfg["training"]["loop"]
        assert loop["batch_size"] * loop["accumulation_steps"] == BATCH * ACCUM
        loop["batch_size"], loop["accumulation_steps"] = BATCH, ACCUM
        cfg["runtime"]["output_dir"] = str(root)
        cfg["runtime"]["evaluation_config"] = str(src / "evaluation.yaml")
        assert cfg["runtime"]["selection_split"] == "validation"
        if stage == "detector":
            cfg["runtime"]["backbone_dir"] = str(C.dino_dir())
        else:
            cfg["runtime"]["detector"] = {"config": str(cfg_dir / "detector.yaml"),
                                          "checkpoint": str(stage_dir(root, seed, "detector") / "best.pt")}
        p = cfg_dir / (f"{stage}.yaml" if stage == "detector" else f"predictor_seed{seed}.yaml")
        p.write_text(yaml.safe_dump(cfg, sort_keys=False))
        paths[stage] = p
    return paths


def latest_step(sd: Path) -> Path | None:
    steps = sorted(sd.glob("step*.pt"))
    return steps[-1] if steps else None


def run_stage(args, root: Path, cfgs: dict) -> None:
    """Child process: patch the official code and call its CLI entry point."""
    import torch
    C.patch_reap()
    import reap.training.trainer as trainer
    sd = stage_dir(root, args.seed, args.stage)
    argv = ["reap.train", "--config", str(cfgs[args.stage]), "--seed", str(args.seed)]
    if args.stage == "predictor":
        argv += ["--detector-config", str(cfgs["detector"]),
                 "--detector-checkpoint", str(stage_dir(root, args.seed, "detector") / "best.pt")]
    if args.steps:
        argv += ["--steps", str(args.steps), "--save-every", str(args.save_every or args.steps)]
    res = latest_step(sd)
    if res is not None:
        argv += ["--resume", str(res)]
        print(f"[driver] resuming from {res.name}", flush=True)
    t0 = time.time()
    sys.argv = argv
    trainer.main()
    info = {"stage": args.stage, "fold": args.fold, "seed": args.seed, "seconds_this_process": time.time() - t0,
            "resumed_from": res.name if res else None, "gpu": torch.cuda.get_device_name(0),
            "latent_cache": dict(C.LATENT_TIMING)}
    with open(sd / "adapter_timing.jsonl", "a") as fh:
        fh.write(json.dumps(info) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fold", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--stage", choices=["detector", "predictor", "all"], default="all")
    ap.add_argument("--steps", type=int, help="ONLY for smoke tests (writes to runs_smoke/)")
    ap.add_argument("--save-every", type=int)
    args = ap.parse_args()
    root = C.run_root(args.fold) if not args.steps else C.e2_root() / "runs_smoke" / f"fold{args.fold}"
    cfgs = write_configs(args.fold, args.seed, root)
    if args.stage != "all":
        sd = stage_dir(root, args.seed, args.stage)
        if (sd / "final.pt").exists():
            print(f"[driver] {args.stage} already finished: {sd / 'final.pt'}", flush=True)
            return
        run_stage(args, root, cfgs)
        if (sd / "final.pt").exists():
            for p in sd.glob("step*.pt"):
                p.unlink()
        return
    timing = {"fold": args.fold, "seed": args.seed, "started": time.strftime("%Y-%m-%d %H:%M:%S %z")}
    for stage in ("detector", "predictor"):
        t0 = time.time()
        cmd = [sys.executable, "-B", __file__, "--fold", str(args.fold), "--seed", str(args.seed), "--stage", stage]
        if args.steps:
            cmd += ["--steps", str(args.steps)] + (["--save-every", str(args.save_every)] if args.save_every else [])
        r = subprocess.run(cmd)
        timing[f"{stage}_wall_seconds"] = time.time() - t0
        if r.returncode != 0 or not (stage_dir(root, args.seed, stage) / "final.pt").exists():
            timing[f"{stage}_failed"] = r.returncode
            break
    timing["finished"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    out = root / "runs" / NAME / f"seed{args.seed}" / "timing.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(timing, indent=2) + "\n")
    print(json.dumps(timing), flush=True)


if __name__ == "__main__":
    main()
