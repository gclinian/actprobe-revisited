"""V4, experiment E2 (EXPLORATORY): leak check of PLAN_1223_V4 section 4.3 for the ReAP adaptation.

Retrains ONE fold (fold 0, training seed 0) with the failure labels permuted within task, train and validation
parts separately (the within-task permutation of PLAN section 3.5: comp.v4_train.fit_labels_v4(d, sp, 'perm', seed),
default_rng([20261220, fold, seed])), and scores its test scenes. Described only; it changes no definition, setting
or reading of E2. Everything else is the E2 definition of external_method.md section 8 unchanged: the same official
code, configuration, steps, seeds, action statistics (train rows are the same), checkpoint selection and score.

The permuted label replaces the outcome everywhere the official code reads it during fitting: the progress target
(episode length = the true n_calls), the class weights, the calibration half (successful episodes under the permuted
labels) and the validation bTWA used for checkpoint selection. Test labels are never permuted and never read by the
fitting code; the evaluation uses the true labels.

  source <mirror>/complementarity/env.sh
  export CUDA_VISIBLE_DEVICES=<gpu from tools/gpu_status.sh>
  nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_perm.py train --fold 0 --seed 0      # both stages
  nice -n 10 $COMP_PY -B complementarity/scripts/v4_reap_perm.py score --fold 0 --seed 0      # test scenes

This script does not modify v4_reap_common.py / v4_reap_train.py: it substitutes, at run time and only in its own
processes, the data folder ($COMP_WORK/v4/e2/data_perm/fold<f>), the run folder ($COMP_WORK/v4/e2/runs_perm/fold<f>)
and the outcome array of the context. Outputs: $COMP_WORK/v4/e2/scores/perm_test_f<f>_s<s>.npz and
$COMP_WORK/out/final_1223_v4/e2/perm/{perm_test_f<f>_s<s>.csv.gz, labels_f<f>_s<s>.json, split_summary_f<f>.json}.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v4_reap_common as C  # noqa: E402
import v4_reap_train as T  # noqa: E402

import numpy as np  # noqa: E402

_ORIG_CTX = C.Ctx


def perm_fold_dir(fold: int) -> Path:
    return C.e2_root() / "data_perm" / f"fold{fold}"


def perm_run_root(fold: int) -> Path:
    return C.e2_root() / "runs_perm" / f"fold{fold}"


def out_dir() -> Path:
    return C.e2_root().parent.parent / "out" / "final_1223_v4" / "e2" / "perm"


def permuted_result(d, fold: int, seed: int) -> np.ndarray:
    """Official outcome convention (1 = success) with permuted labels on train and validation rows; test rows keep
    their true outcome but no fitting code reads them (the adapter refuses test rows)."""
    from comp import rq3_data, v4_train
    sp = rq3_data.make_split(d, fold)
    y = v4_train.fit_labels_v4(d, sp, "perm", seed)
    res = (1 - d.fail).astype(np.int64)
    fit = np.concatenate([sp.train, sp.val])
    assert np.isfinite(y[fit]).all() and np.isnan(y[sp.test]).all()
    res[fit] = (1 - y[fit]).astype(np.int64)
    return res


class PermCtx(_ORIG_CTX):
    def __init__(self, with_frames: bool = True):
        super().__init__(with_frames)
        fold, seed = int(os.environ["V4_E2_PERM_FOLD"]), int(os.environ["V4_E2_PERM_SEED"])
        self.true_result = self.result.copy()
        self.result = permuted_result(self.d, fold, seed)


def patch(fold: int, seed: int) -> None:
    os.environ["V4_E2_PERM_FOLD"], os.environ["V4_E2_PERM_SEED"] = str(fold), str(seed)
    C.Ctx = PermCtx
    C.fold_dir = perm_fold_dir
    C.run_root = perm_run_root


def prepare(fold: int, seed: int) -> None:
    """Split files under the permuted labels (same definition as v4_reap_data.py splits); action statistics and
    adapter.json are copied from the true-label folder (identical train rows)."""
    patch(fold, seed)
    ctx = C.Ctx(with_frames=False)
    d = ctx.d
    s = C.reap_split(ctx, fold)
    fd = perm_fold_dir(fold)
    fd.mkdir(parents=True, exist_ok=True)
    src = C.e2_root() / "data" / f"fold{fold}"
    assert json.loads((src / "train.json").read_text()) == [int(x) for x in s["train"]]
    assert json.loads((src / "test.json").read_text()) == [int(x) for x in s["test"]]
    for name in ("train", "calibration", "validation", "test"):
        (fd / f"{name}.json").write_text(json.dumps([int(x) for x in s[name]]))
    for name in ("normalization.json", "adapter.json"):
        shutil.copyfile(src / name, fd / name)
    from comp import rq3_data
    sp = rq3_data.make_split(d, fold)
    tr, va = sp.train, sp.val
    true_fail = d.fail.astype(int)
    perm_fail = 1 - ctx.result
    summ = {"fold": fold, "seed": seed, "labels": "within-task permutation, train and validation separately, "
            "default_rng([20261220, fold, seed]) (comp.v4_train.fit_labels_v4)"}
    for name, rows in (("train", tr), ("validation_scenes", va)):
        per_task = []
        for t in range(d.n_tasks):
            m = rows[d.task_id[rows] == t]
            per_task.append(dict(task=t, episodes=int(len(m)), failures_true=int(true_fail[m].sum()),
                                 failures_perm=int(perm_fail[m].sum()),
                                 changed=int((true_fail[m] != perm_fail[m]).sum())))
            assert true_fail[m].sum() == perm_fail[m].sum()
        summ[name] = per_task
    for name in ("train", "calibration", "validation"):
        rows = s[name]
        summ[f"reap_{name}"] = {"episodes": int(len(rows)), "calls": int(ctx.L[rows].sum()),
                                "failures_perm": int(perm_fail[rows].sum()),
                                "failures_true": int(true_fail[rows].sum())}
        assert not np.any(d.fold[rows] == fold)
    assert np.all(ctx.result[s["calibration"]] == 1)
    summ["test_rows_relabelled"] = 0
    out_dir().mkdir(parents=True, exist_ok=True)
    (out_dir() / f"labels_f{fold}_s{seed}.json").write_text(json.dumps(summ, indent=1) + "\n")
    print(json.dumps({k: v for k, v in summ.items() if k.startswith("reap_")}), flush=True)


def stage(fold: int, seed: int, stage_name: str) -> None:
    patch(fold, seed)
    root = perm_run_root(fold)
    cfgs = T.write_configs(fold, seed, root)
    sd = T.stage_dir(root, seed, stage_name)
    if (sd / "final.pt").exists():
        print(f"[perm] {stage_name} already finished", flush=True)
        return
    args = argparse.Namespace(fold=fold, seed=seed, stage=stage_name, steps=None, save_every=None)
    T.run_stage(args, root, cfgs)
    if (sd / "final.pt").exists():
        for p in sd.glob("step*.pt"):
            p.unlink()


def train(fold: int, seed: int) -> None:
    prepare(fold, seed)
    root = perm_run_root(fold)
    timing = {"fold": fold, "seed": seed, "labels": "perm", "started": time.strftime("%Y-%m-%d %H:%M:%S %z")}
    for st in ("detector", "predictor"):
        t0 = time.time()
        r = subprocess.run([sys.executable, "-B", __file__, "_stage", "--fold", str(fold), "--seed", str(seed),
                            "--stage", st])
        timing[f"{st}_wall_seconds"] = time.time() - t0
        if r.returncode != 0 or not (T.stage_dir(root, seed, st) / "final.pt").exists():
            timing[f"{st}_failed"] = r.returncode
            break
    timing["finished"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    p = root / "runs" / T.NAME / f"seed{seed}" / "timing.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(timing, indent=2) + "\n")
    print(json.dumps(timing), flush=True)


def score_test(fold: int, seed: int) -> None:
    """Test scenes of the fold, same inference path as v4_reap_score.py; refused while any E2 training (the 15 true-
    label runs and this run) is unfinished."""
    missing = [(f, s) for f in C.FOLDS for s in C.SEEDS
               if not (T.stage_dir(C.e2_root() / "runs" / f"fold{f}", s, "predictor") / "final.pt").exists()]
    if missing:
        raise SystemExit(f"refused: true-label training not finished for {missing}")
    patch(fold, seed)
    root = perm_run_root(fold)
    if not (T.stage_dir(root, seed, "predictor") / "final.pt").exists():
        raise SystemExit("refused: permuted-label training not finished")
    import torch
    import pandas as pd
    from torch.utils.data import DataLoader
    CallDataset, _ = C.build_datasets_torch()
    from reap.evaluation.scoring import score
    from reap.models import Detector, Predictor
    from reap.models.artifacts import load_checkpoint
    from reap.run import load_run
    cfgs = T.write_configs(fold, seed, root)
    run = load_run(cfgs["predictor"], cfgs["detector"])
    dev = torch.device("cuda")
    detector = Detector(run.detector_parameters.model, run.backbone_dir)
    load_checkpoint(detector, T.stage_dir(root, seed, "detector") / "best.pt")
    detector.to(dev).eval()
    predictor = Predictor(detector, run.model, run.data)
    load_checkpoint(predictor, T.stage_dir(root, seed, "predictor") / "best.pt")
    predictor.to(dev).eval()
    ctx = C.Ctx(with_frames=True)
    rows = json.loads((perm_fold_dir(fold) / "test.json").read_text())
    ds = CallDataset(ctx, run, rows, "test", "predictor", include_future_image=False)
    assert all("future_image" not in ds[i] for i in (0, len(ds) - 1))
    t0 = time.time()
    arr = score(DataLoader(ds, batch_size=64, shuffle=False, num_workers=4), detector, predictor, dev)
    secs = time.time() - t0
    npz = C.e2_root() / "scores" / f"perm_test_f{fold}_s{seed}.npz"
    np.savez_compressed(npz, **arr)
    d = ctx.d
    rec = []
    for r in rows:
        m = arr["episode"] == r
        k = arr["frame"][m]
        assert np.array_equal(np.sort(k), np.arange(ctx.L[r])), r
        sel = k < 25
        rec.append({"row": int(r), "cell_id": int(d.cell_id[r]), "task_id": int(d.task_id[r]),
                    "fail": int(d.fail[r]), "L": int(ctx.L[r]), "n_calls": int(ctx.n_calls[r]),
                    "score_c25": float(np.max(arr["predictor_score"][m][sel])),
                    "detector_c25": float(np.max(arr["detector_score"][m][sel]))})
    out_dir().mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rec).to_csv(out_dir() / f"perm_test_f{fold}_s{seed}.csv.gz", index=False)
    with open(out_dir() / "timing.jsonl", "a") as fh:
        fh.write(json.dumps({"split": "perm_test", "fold": fold, "seed": seed, "episodes": len(rows),
                             "calls": len(ds), "seconds": secs, "gpu": torch.cuda.get_device_name(0)}) + "\n")
    print(f"perm test fold {fold} seed {seed}: {len(rows)} episodes, {len(ds)} calls, {secs:.1f} s", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "train", "_stage", "score"])
    ap.add_argument("--fold", type=int, default=0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--stage", choices=["detector", "predictor"])
    a = ap.parse_args()
    if a.cmd == "prepare":
        prepare(a.fold, a.seed)
    elif a.cmd == "train":
        train(a.fold, a.seed)
    elif a.cmd == "_stage":
        stage(a.fold, a.seed, a.stage)
    else:
        score_test(a.fold, a.seed)


if __name__ == "__main__":
    main()
