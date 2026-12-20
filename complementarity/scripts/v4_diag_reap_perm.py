"""V4 diagnostics, track R, PLAN_1223_V4_DIAG.md section 5.3 (POST HOC, EXPLORATORY, DESCRIBED ONLY; launched only if
the three conditions of section 5.3 hold). Permuted-label ReAP for training seed 0, folds 1-4, done exactly like the
fold-0 leak check of E2 (v4_reap_perm.py: same within-task permutation comp.v4_train.fit_labels_v4(d, sp, 'perm', 0),
default_rng([20261220, fold, 0]); same official code, configuration, steps, seed, checkpoint selection, score).

This wrapper does NOT change v4_reap_perm.py / v4_reap_train.py / v4_reap_common.py / v4_reap_data.py. It only moves
every WRITE away from the E2 work area ($COMP_WORK/v4/e2 stays read only):

  shadow root   $COMP_WORK/v4/diag/reap/v4/e2  (= the e2_root() of the imported modules)
                  reap -> $COMP_WORK/v4/e2/reap   (official clone and DINOv2-L, read only)
                  data -> $COMP_WORK/v4/e2/data   (true-label split files and action statistics, read only)
                  runs -> $COMP_WORK/v4/e2/runs   (true-label runs; only the "finished" check reads them)
                  cache/, data_perm/, runs_perm/, scores/   (written here)
  frame cache   shadow root/cache/frames224.u8 (21.5 GB), built from $COMP_WORK/frames (read only)
  small outputs $COMP_WORK/out/final_1223_v4/diagnostics/reap/perm53/ (labels_f<f>_s0.json, perm_test_f<f>_s0.csv.gz,
                timing.jsonl)

v4_reap_common creates its cache folders under e2_root() when it is imported, so COMP_WORK points to the shadow work
folder during that import only and is restored right after.

  source <mirror>/complementarity/env.sh
  W=complementarity/scripts/v4_diag_reap_perm.py
  nice -n 10 $COMP_PY -B $W setup                       # folders and the three read-only links
  nice -n 10 $COMP_PY -B $W check                       # CPU: fold-0 labels and split files equal the E2 leak check
  nice -n 10 $COMP_PY -B $W frames --workers 8          # CPU: frame cache (about 450 s), then:
  nice -n 10 $COMP_PY -B $W selftest                    # CPU: cached frames bit-identical after the official transform
  export CUDA_VISIBLE_DEVICES=<index from tools/gpu_status.sh>
  nice -n 10 $COMP_PY -B $W train --fold F              # both stages, seed 0 (F in 1..4)
  nice -n 10 $COMP_PY -B $W score --fold F              # refused until folds 1-4 have all finished training
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_diag_reap.py perm_eval
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

REAL_WORK = Path(os.environ["COMP_WORK"])
SHADOW_WORK = REAL_WORK / "v4" / "diag" / "reap"
SHADOW = SHADOW_WORK / "v4" / "e2"
REAL_E2 = REAL_WORK / "v4" / "e2"
OUT = REAL_WORK / "out" / "final_1223_v4" / "diagnostics" / "reap" / "perm53"
FOLDS53 = (1, 2, 3, 4)
SEED = 0
LINKS = ("reap", "data", "runs")

sys.path.insert(0, str(Path(__file__).resolve().parent))
SHADOW.mkdir(parents=True, exist_ok=True)
os.environ["COMP_WORK"] = str(SHADOW_WORK)           # import-time cache folders of v4_reap_common -> shadow
import v4_reap_common as C  # noqa: E402
os.environ["COMP_WORK"] = str(REAL_WORK)             # everything else (dataset, frames) from the real work folder
C.e2_root = lambda: SHADOW                            # all E2 paths of the imported modules now resolve in the shadow
import v4_reap_data as D  # noqa: E402
import v4_reap_perm as P  # noqa: E402
import v4_reap_train as T  # noqa: E402

D._frames_dir = lambda: REAL_WORK / "frames"
P.out_dir = lambda: OUT
assert C.e2_root() == SHADOW and C.frames_cache()[0] == SHADOW / "cache" / "frames224.u8"


def setup() -> None:
    for sub in ("cache", "data_perm", "runs_perm", "scores"):
        (SHADOW / sub).mkdir(parents=True, exist_ok=True)
    for name in LINKS:
        link = SHADOW / name
        if not link.is_symlink():
            link.symlink_to(REAL_E2 / name, target_is_directory=True)
        assert link.resolve() == (REAL_E2 / name).resolve(), name
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"shadow root ready; links {LINKS} -> E2 work area (read only)", flush=True)


def check() -> None:
    """CPU only. Prepares fold 0 in the shadow and compares with the E2 leak check: the permuted-label split files must
    be byte-identical to $COMP_WORK/v4/e2/data_perm/fold0 and the label summary equal to labels_f0_s0.json."""
    global OUT
    out_keep = OUT
    OUT = SHADOW / "check_out"
    P.out_dir = lambda: OUT
    P.prepare(0, SEED)
    ok = {}
    for name in ("train", "calibration", "validation", "test", "normalization", "adapter"):
        fn = f"{name}.json"
        ok[fn] = (SHADOW / "data_perm" / "fold0" / fn).read_bytes() == (REAL_E2 / "data_perm" / "fold0" / fn).read_bytes()
    a = json.loads((OUT / "labels_f0_s0.json").read_text())
    b = json.loads((REAL_WORK / "out" / "final_1223_v4" / "e2" / "perm" / "labels_f0_s0.json").read_text())
    ok["labels_f0_s0.json"] = a == b
    # the shadow configs equal the E2 fold-0 configs except the folder strings
    cfg = T.write_configs(0, SEED, P.perm_run_root(0))
    real_cfg = REAL_E2 / "runs_perm" / "fold0" / "config"
    for st, p in cfg.items():
        x = p.read_text().replace(str(SHADOW), str(REAL_E2))
        ok[f"config_{st}"] = x == (real_cfg / p.name).read_text()
    OUT = out_keep
    P.out_dir = lambda: OUT
    print(json.dumps(ok, indent=1), flush=True)
    (SHADOW / "check_out" / "check.json").write_text(json.dumps(ok, indent=1) + "\n")
    if not all(ok.values()):
        raise SystemExit("check FAILED: the shadow run would not be done exactly like fold 0")


def train(fold: int) -> None:
    assert fold in FOLDS53
    P.prepare(fold, SEED)
    root = P.perm_run_root(fold)
    timing = {"fold": fold, "seed": SEED, "labels": "perm", "started": time.strftime("%Y-%m-%d %H:%M:%S %z"),
              "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES")}
    for st in ("detector", "predictor"):
        t0 = time.time()
        r = subprocess.run([sys.executable, "-B", __file__, "_stage", "--fold", str(fold), "--stage", st])
        timing[f"{st}_wall_seconds"] = time.time() - t0
        if r.returncode != 0 or not (T.stage_dir(root, SEED, st) / "final.pt").exists():
            timing[f"{st}_failed"] = r.returncode
            break
    timing["finished"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    p = root / "runs" / T.NAME / f"seed{SEED}" / "timing.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(timing, indent=2) + "\n")
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "train_timing.jsonl", "a") as fh:
        fh.write(json.dumps(timing) + "\n")
    print(json.dumps(timing), flush=True)


def score(fold: int) -> None:
    missing = [f for f in FOLDS53
               if not (T.stage_dir(P.perm_run_root(f), SEED, "predictor") / "final.pt").exists()]
    if missing:
        raise SystemExit(f"refused: permuted-label training of folds {missing} not finished (score only after all)")
    P.score_test(fold, SEED)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["setup", "check", "frames", "selftest", "train", "_stage", "score"])
    ap.add_argument("--fold", type=int)
    ap.add_argument("--stage", choices=["detector", "predictor"])
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    if a.cmd == "setup":
        setup()
    elif a.cmd == "check":
        check()
    elif a.cmd == "frames":
        D.cmd_frames(a)
    elif a.cmd == "selftest":
        D.cmd_selftest(a)
    elif a.cmd == "train":
        train(a.fold)
    elif a.cmd == "_stage":
        P.stage(a.fold, SEED, a.stage)
    else:
        score(a.fold)


if __name__ == "__main__":
    main()
