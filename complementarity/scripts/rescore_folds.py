"""W1: score all 3,000 LIBERO-10 episodes with every all40 seen-fold model (5 folds x 3 training seeds) and record the
part (train / val / test) of every (fold, episode). CPU only. Library: complementarity/src/comp/rescore.py.

  source complementarity/env.sh
  $COMP_PY -B complementarity/scripts/rescore_folds.py score --family actprobe     # ActProbe full + feat_only
  $COMP_PY -B complementarity/scripts/rescore_folds.py score --family safe [--workers 5]   # SAFE-MLP + SAFE-LSTM
  $COMP_PY -B complementarity/scripts/rescore_folds.py check                       # checks + counts -> out/

Outputs:
  $COMP_WORK/calib/scores_<detector>_allfolds.npz   detector in actprobe_full, actprobe_feat_only, safe_mlp, safe_lstm
  $COMP_WORK/calib/info_<family>.json                input / normalisation checks of the scoring run
  $COMP_WORK/out/00_foundation_calib/                check_test_vs_cache.csv, check_val_vs_stored.csv,
                                                     check_pairs_vs_cache.csv, counts.csv,
                                                     parts.json, summary.json
A finished detector file is skipped on restart (--force to redo). A file $COMP_WORK/calib/STOP stops the run between
models.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[_v] = "1"

from comp import rescore as R  # noqa: E402

import numpy as np  # noqa: E402

CALIB = R.work_root() / "calib"
OUT = R.work_root() / "out" / "00_foundation_calib"
STOP = CALIB / "STOP"


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def stop():
    return STOP.exists()


def out_path(det):
    return CALIB / f"scores_{det}_allfolds.npz"


def cmd_score_actprobe(a):
    eps = R.load_l10()
    part, test_fold, prep = R.fold_parts(eps)
    todo = [d for d in ["actprobe_full", "actprobe_feat_only"] if a.force or not out_path(d).exists()]
    if not todo:
        log("actprobe: all done")
        return
    res, chk = R.score_actprobe(eps, [R.DETECTORS[d][1] for d in todo], log=log, stop=stop)
    for d in todo:
        R.save_allfolds(out_path(d), d, eps, part, test_fold, res[R.DETECTORS[d][1]],
                        dict(numeric_path="CPU fp32, official _table1_core loader/predict, batch 64 (all 3,000 "
                                          "episodes in one loader per model)"))
        log(f"saved {out_path(d)}")
    info = dict(parts=prep, raw_c1_vs_audit=chk["raw_c1_vs_audit"], norm_checks=len(chk["norm"]),
                norm_all_equal=all(chk["norm"].values()))
    (CALIB / "info_actprobe.json").write_text(json.dumps(info, indent=1) + "\n")


_H = None
_EPS = None


def _safe_worker(args):
    k, dets, check_norm = args
    pf = CALIB / "parts" / f"safe_seen_{k}.npz"
    if pf.exists():
        return k, str(pf), json.loads(pf.with_suffix(".json").read_text())
    if stop():
        raise SystemExit("STOP file found")
    res, norm = R.score_safe_fold(k, _EPS, _H, dets, check_norm=check_norm, log=log)
    tmp = pf.with_name(pf.name + ".tmp")
    with open(tmp, "wb") as fh:
        np.savez(fh, **res)
    os.replace(tmp, pf)
    pf.with_suffix(".json").write_text(json.dumps(norm) + "\n")
    return k, str(pf), norm


def cmd_score_safe(a):
    global _H, _EPS
    import multiprocessing as mp
    dets = ["safe_mlp", "safe_lstm"]
    if not a.force and all(out_path(d).exists() for d in dets):
        log("safe: all done")
        return
    (CALIB / "parts").mkdir(parents=True, exist_ok=True)
    eps = R.load_l10()
    part, test_fold, prep = R.fold_parts(eps)
    log("loading hidden states")
    H, hchk = R.load_hidden(eps, log=log)
    log(f"hidden states {H.shape} {H.nbytes / 2**20:.0f} MiB; {hchk}")
    _H, _EPS = H, eps
    jobs = [(k, dets, not a.no_norm_check) for k in range(R.N_FOLDS)]
    ctx = mp.get_context("fork")
    with ctx.Pool(min(a.workers, R.N_FOLDS)) as pool:
        done = dict((k, (pf, norm)) for k, pf, norm in pool.imap_unordered(_safe_worker, jobs))
    norm_all = {}
    for d in dets:
        arr = np.full((R.N_FOLDS, len(R.SEEDS), H.shape[0]), np.nan)
        for k in range(R.N_FOLDS):
            with np.load(done[k][0]) as z:
                arr[k] = z[d]
            norm_all.update(done[k][1])
        assert np.isfinite(arr).all()
        path_txt = ("CPU fp32, repo safe_mlp.score_episodes per episode" if d == "safe_mlp" else
                    "CPU, TF32-emulated input GEMM (rep_probes_tf32check.lstm_manual), rest fp32")
        R.save_allfolds(out_path(d), d, eps, part, test_fold, arr, dict(numeric_path=path_txt))
        log(f"saved {out_path(d)}")
    info = dict(parts=prep, hidden=hchk, norm_checks=len(norm_all), norm_all_equal=all(norm_all.values()) if norm_all
                else None)
    (CALIB / "info_safe.json").write_text(json.dumps(info, indent=1) + "\n")
    for k in range(R.N_FOLDS):
        for f in [Path(done[k][0]), Path(done[k][0]).with_suffix(".json")]:
            f.unlink(missing_ok=True)


def cmd_check(a):
    import pandas as pd
    OUT.mkdir(parents=True, exist_ok=True)
    eps = R.load_l10()
    part, test_fold, prep = R.fold_parts(eps)
    rows_t, rows_v, rows_p = [], [], []
    present = [d for d in R.DETECTORS if out_path(d).exists()]
    for d in present:
        z = R.load_allfolds(out_path(d))
        assert list(z["keys"]) == [e["key"] for e in eps]
        assert np.array_equal(z["part"], part) and np.array_equal(z["test_fold"], test_fold)
        rows_t += R.check_vs_cache(d, eps, test_fold, z["scores"])
        rows_v += R.check_vs_stored_val(d, eps, part, z["scores"])
        rows_p += R.pair_effect_vs_cache(d, eps, test_fold, z["scores"])
        log(f"checked {d}")
    pd.DataFrame(rows_t).to_csv(OUT / "check_test_vs_cache.csv", index=False)
    pd.DataFrame(rows_v).to_csv(OUT / "check_val_vs_stored.csv", index=False)
    pd.DataFrame(rows_p).to_csv(OUT / "check_pairs_vs_cache.csv", index=False)
    cnt = pd.DataFrame(R.counts(eps, part))
    cnt.to_csv(OUT / "counts.csv", index=False)
    tol = {"actprobe_full": 1e-5, "actprobe_feat_only": 1e-5, "safe_mlp": 5e-5, "safe_lstm": 5e-5}
    dt = pd.DataFrame(rows_t)
    summ = dict(detectors=present, parts=prep,
                test_vs_cache={d: dict(max_abs_diff=float(dt[dt.detector == d].max_abs_diff.max()), tol=tol[d],
                                       pass_=bool(dt[dt.detector == d].max_abs_diff.max() <= tol[d]))
                               for d in present},
                val_vs_stored={d: float(pd.DataFrame(rows_v).query("detector == @d").max_abs_diff.max())
                               for d in present},
                min_val_running_c25=int(cnt[cnt.part == "val"].running_c25.min()),
                min_val_running_c13=int(cnt[cnt.part == "val"].running_c13.min()))
    for nm in ["info_actprobe.json", "info_safe.json"]:
        if (CALIB / nm).exists():
            summ[nm] = json.loads((CALIB / nm).read_text())
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1) + "\n")
    (OUT / "parts.json").write_text(json.dumps(prep, indent=1) + "\n")
    print(dt.to_string())
    print(pd.DataFrame(rows_v).groupby("detector").max_abs_diff.max().to_string())
    print(pd.DataFrame(rows_p).to_string())
    print(cnt.to_string())
    print(json.dumps({k: v for k, v in summ.items() if k.startswith(("test", "min"))}, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["score", "check"])
    ap.add_argument("--family", choices=["actprobe", "safe"])
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--no-norm-check", action="store_true")
    a = ap.parse_args()
    CALIB.mkdir(parents=True, exist_ok=True)
    if a.cmd == "score":
        if a.family == "actprobe":
            cmd_score_actprobe(a)
        elif a.family == "safe":
            cmd_score_safe(a)
        else:
            sys.exit("--family required")
    else:
        cmd_check(a)


if __name__ == "__main__":
    main()
