"""V4, experiment E2 (EXPLORATORY): per-call ReAP risk scores and the episode score (running max), one fold x seed.

  source <mirror>/complementarity/env.sh
  export CUDA_VISIBLE_DEVICES=<gpu from tools/gpu_status.sh>
  nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_score.py --fold 0 --seed 0 --split validation
  nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_score.py --fold F --seed S --split test --allow-test

Inference path (external_method.md section 8): the official reap.evaluation.scoring.score() with the selected
stage-1 detector (best.pt) and stage-2 predictor (best.pt) in eval mode. For call k it reads ONLY the two camera frames
of call k and the first 10 steps of the action chunk the policy returned at call k (no future frame: the dataset is
built with include_future_image=False and the official score() never reads one). Per-call risk score = predictor
sigmoid ('predictor_score'); the detector sigmoid is stored alongside but is not the E2 score. Episode score = running
max of the per-call risk score over the stored calls 0..min(L, 25) - 1 (c = 25).

Test scoring (--split test) is refused unless --allow-test is given AND every fold x seed of --seeds has a finished
predictor (final.pt): test scores are computed only after ALL training has finished (PLAN_1223_V4 / rule 8).

Writes $COMP_WORK/v4/e2/scores/<split>_f<fold>_s<seed>.npz (per call) and
$COMP_WORK/out/final_1223_v4/e2/scores/<split>_f<fold>_s<seed>.csv.gz (per episode: row, cell_id, task_id, fail,
L, n_calls, score_c25, detector_c25).
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v4_reap_common as C  # noqa: E402
import v4_reap_train as T  # noqa: E402

import numpy as np  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fold", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--split", choices=["validation", "calibration", "test"], required=True)
    ap.add_argument("--allow-test", action="store_true")
    ap.add_argument("--seeds", default="0,1,2", help="seeds whose training must be complete before any test score")
    ap.add_argument("--batch-size", type=int, default=64)
    args = ap.parse_args()
    root = C.run_root(args.fold)
    if args.split == "test":
        if not args.allow_test:
            raise SystemExit("test scoring needs --allow-test (only after ALL E2 training has finished)")
        missing = [(f, s) for f in C.FOLDS for s in map(int, args.seeds.split(","))
                   if not (T.stage_dir(C.run_root(f), s, "predictor") / "final.pt").exists()]
        if missing:
            raise SystemExit(f"refused: training not finished for (fold, seed) {missing}")
    import torch
    from torch.utils.data import DataLoader
    CallDataset, _ = C.build_datasets_torch()
    from reap.evaluation.scoring import score
    from reap.models import Detector, Predictor
    from reap.models.artifacts import load_checkpoint
    from reap.run import load_run
    cfgs = T.write_configs(args.fold, args.seed, root)
    run = load_run(cfgs["predictor"], cfgs["detector"])
    det_ckpt = T.stage_dir(root, args.seed, "detector") / "best.pt"
    pred_ckpt = T.stage_dir(root, args.seed, "predictor") / "best.pt"
    dev = torch.device("cuda")
    detector = Detector(run.detector_parameters.model, run.backbone_dir)
    load_checkpoint(detector, det_ckpt)
    detector.to(dev).eval()
    predictor = Predictor(detector, run.model, run.data)
    load_checkpoint(predictor, pred_ckpt)
    predictor.to(dev).eval()
    ctx = C.Ctx(with_frames=True)
    import json
    rows = json.loads((C.fold_dir(args.fold) / f"{args.split}.json").read_text())
    ds = CallDataset(ctx, run, rows, args.split, "predictor", include_future_image=False)
    assert all("future_image" not in ds[i] for i in (0, len(ds) - 1))
    t0 = time.time()
    arr = score(DataLoader(ds, batch_size=args.batch_size, shuffle=False, num_workers=4), detector, predictor, dev)
    secs = time.time() - t0
    out = C.e2_root() / "scores" / f"{args.split}_f{args.fold}_s{args.seed}.npz"
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, **arr)
    import pandas as pd
    d = ctx.d
    rec = []
    for r in rows:
        m = arr["episode"] == r
        k = arr["frame"][m]
        assert np.array_equal(np.sort(k), np.arange(ctx.L[r])), r
        sel = k < 25
        rec.append({"row": int(r), "cell_id": int(d.cell_id[r]), "task_id": int(d.task_id[r]), "fail": int(d.fail[r]),
                    "L": int(ctx.L[r]), "n_calls": int(ctx.n_calls[r]),
                    "score_c25": float(np.max(arr["predictor_score"][m][sel])),
                    "detector_c25": float(np.max(arr["detector_score"][m][sel]))})
    csv = C.e2_root().parent.parent / "out" / "final_1223_v4" / "e2" / "scores" / f"{args.split}_f{args.fold}_s{args.seed}.csv.gz"
    csv.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rec).to_csv(csv, index=False)
    print(f"{args.split} fold {args.fold} seed {args.seed}: {len(rows)} episodes, {len(ds)} calls, {secs:.1f} s -> {csv}",
          flush=True)
    with open(csv.parent / "timing.jsonl", "a") as fh:
        fh.write(json.dumps({"split": args.split, "fold": args.fold, "seed": args.seed, "episodes": len(rows),
                             "calls": len(ds), "seconds": secs, "gpu": torch.cuda.get_device_name(0)}) + "\n")


if __name__ == "__main__":
    main()
