"""[exp-P5] GPU-0 fault check, part A: scan of the recorded values of every finished episode file (CPU only).

  nice -n 15 python scripts/gpu_check_scan.py [--workers 3]      (rollout or analysis env)

Campaigns: SmolVLA data/smolvla_nominal/campaign{1,2,4,5}; pi0 data/pi0_nominal/campaign3b + campaign3b_rerun_b*;
pi0.5 data/pi05_nominal/campaign6 + campaign6_rerun_b* (whatever is finished when the scan runs; files are written
tmp-then-rename, so a listed file is complete). Episode = the LAST error-free record of a key in episodes.jsonl.
Per file: number of non-finite values in EVERY stored floating-point array; NaN columns of obj_quat / obj_pos_f32
that are NaN at every step are the documented marker of an object without a body ("missing object") and are counted
separately (expected), anything else non-finite is unexpected.
Range rule (per campaign x benchmark suite, per action dimension d, separately for three arrays: executed actions
`action`, `chunks_env` (all rows, env units) and `chunks` (all rows, normalised units)): reference = 0.01 and 99.99
percentiles q_lo, q_hi of the values of all files of that campaign/suite (chunk arrays: an evenly spaced subsample of
<= 2,000 values per file and dimension; actions: all steps); span s = q_hi - q_lo; a file is FLAGGED if any value of
that array in that dimension lies outside [q_lo - 0.25 s, q_hi + 0.25 s] (= the percentile span widened to 1.5 x,
centred). The percentile set includes the file itself (a single extreme file cannot move the 0.01 / 99.99 percentiles
of >= 800 files). Also reported per file: max |value| per array.
Out: results/gpu_check/scan_files.csv (one row per file), scan_flagged.csv, scan_summary.csv, scan.md.
"""
from __future__ import annotations

import argparse
import json
import os
import time
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "results/gpu_check"
T_FAULT = time.mktime(time.strptime("2026-11-19 10:24:00", "%Y-%m-%d %H:%M:%S"))
RANGE_ARRAYS = ["action", "chunks_env", "chunks"]
NSUB = 2000


def campaigns():
    out = [("smolvla", "c1", RUN / "data/smolvla_nominal/campaign1"), ("smolvla", "c2", RUN / "data/smolvla_nominal/campaign2"),
           ("smolvla", "c4", RUN / "data/smolvla_nominal/campaign4"), ("smolvla", "c5", RUN / "data/smolvla_nominal/campaign5"),
           ("pi0", "c3b", RUN / "data/pi0_nominal/campaign3b")]
    out += [("pi0", "c3b" + d.name.split("_rerun_")[1], d) for d in sorted((RUN / "data/pi0_nominal").glob("campaign3b_rerun_b*"))]
    out += [("pi05", "c6", RUN / "data/pi05_nominal/campaign6")]
    out += [("pi05", "c6" + d.name.split("_rerun_")[1], d) for d in sorted((RUN / "data/pi05_nominal").glob("campaign6_rerun_b*"))]
    return out


def records(camp):
    last = {}
    for l in open(camp / "episodes.jsonl"):
        try:
            r = json.loads(l)
        except Exception:
            continue
        last[r["key"]] = r
    return [r for r in last.values() if not r.get("error")], [r for r in last.values() if r.get("error")]


def one(args):
    group, src, camp, r = args
    p = camp / r["file"]
    res = dict(group=group, source=src, key=r["key"], bench=r.get("bench"), file=str(p.relative_to(RUN)),
               gpu=str(r.get("gpu")), worker=r.get("worker"), launch=r.get("launch"), t_start=r.get("t_start"),
               t_end=r.get("t_end"), success=r.get("success"), T=r.get("T"), task_id=r.get("task_id"),
               seed=r.get("seed"), init=r.get("init"), error=None)
    sub, mm = {}, {}
    try:
        with np.load(p, allow_pickle=False) as z:
            nf_unexp, nf_missing, per = 0, 0, {}
            for k in z.files:
                a = z[k]
                if a.dtype.kind != "f" or a.size == 0:
                    continue
                bad = ~np.isfinite(a)
                n = int(bad.sum())
                if not n:
                    continue
                if k in ("obj_quat", "obj_pos_f32") and a.ndim == 3:
                    col = bad.all(axis=(0, 2))                 # object column NaN at every step and component
                    miss = int(bad[:, col].sum())
                    nf_missing += miss
                    n -= miss
                if n:
                    per[k] = n
                    nf_unexp += n
            res.update(nonfinite_unexpected=nf_unexp, nonfinite_missing_object=nf_missing,
                       nonfinite_arrays=json.dumps(per) if per else "")
            rng = np.random.default_rng(0)
            for k in RANGE_ARRAYS:
                if k not in z.files:
                    continue
                a = np.asarray(z[k], np.float32).reshape(-1, z[k].shape[-1])
                fin = np.where(np.isfinite(a), a, np.nan)
                mm[k] = (np.nanmin(fin, 0), np.nanmax(fin, 0))
                res[f"maxabs_{k}"] = float(np.nanmax(np.abs(fin)))
                if k == "action":
                    sub[k] = a
                else:
                    idx = np.linspace(0, len(a) - 1, min(NSUB, len(a))).astype(int)
                    sub[k] = a[idx]
    except Exception as ex:  # noqa: BLE001
        res["error"] = f"{type(ex).__name__}: {ex}"
    return res, sub, mm


def wilson(k, n, z=1.959964):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    jobs, crashed = [], {}
    for group, src, camp in campaigns():
        if not (camp / "episodes.jsonl").exists():
            continue
        ok, cr = records(camp)
        crashed[src] = len(cr)
        jobs += [(group, src, camp, r) for r in ok]
    print(f"[{time.strftime('%H:%M:%S')}] {len(jobs)} files to scan", flush=True)
    def ckey(r):  # campaign key for the range reference: re-run dirs join their main campaign
        s = r["source"]
        if r["group"] == "pi0":
            s = "c3b"
        if r["group"] == "pi05":
            s = "c6"
        return (r["group"], s, r["bench"])
    rows, subs, mms = [], defaultdict(lambda: defaultdict(list)), []
    with Pool(max(1, min(3, a.workers))) as pool:
        for i, (res, sub, mm) in enumerate(pool.imap(one, jobs, chunksize=8)):
            rows.append(res)
            mms.append(mm)
            for k, v in sub.items():
                subs[ckey(res)][k].append(v)
            if (i + 1) % 1000 == 0:
                print(f"[{time.strftime('%H:%M:%S')}] {i + 1} scanned", flush=True)
    ref = {}
    for key, d in subs.items():
        ref[key] = {}
        for k in RANGE_ARRAYS:
            if not d.get(k):
                continue
            A = np.concatenate(d[k], 0).astype(np.float64)
            lo, hi = np.nanpercentile(A, 0.01, axis=0), np.nanpercentile(A, 99.99, axis=0)
            s_ = hi - lo
            ref[key][k] = (lo, hi, lo - 0.25 * s_, hi + 0.25 * s_, len(A))
        del d
    for r, mm in zip(rows, mms):
        R = ref.get(ckey(r), {})
        fl = []
        for k, (mn, mx) in mm.items():
            if k not in R:
                continue
            _, _, blo, bhi, _ = R[k]
            dims = [int(d) for d in np.flatnonzero((mn < blo) | (mx > bhi))]
            if dims:
                exc = max(float(np.max(np.where(mn < blo, (blo - mn), 0) / np.maximum(R[k][1] - R[k][0], 1e-9))),
                          float(np.max(np.where(mx > bhi, (mx - bhi), 0) / np.maximum(R[k][1] - R[k][0], 1e-9))))
                fl.append(f"{k} dims {dims} (beyond bound by up to {exc:.2f} spans)")
        r["range_flag"] = "; ".join(fl)
        r["after_fault"] = None if r["t_start"] is None else bool(r["t_start"] >= T_FAULT)
        r["t_start_str"] = time.strftime("%m-%d %H:%M:%S", time.localtime(r["t_start"])) if r["t_start"] else ""
    import pandas as pd
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "scan_files.csv", index=False)
    flagged = df[(df.nonfinite_unexpected.fillna(0) > 0) | (df.range_flag != "") | df.error.notna()]
    flagged.to_csv(OUT / "scan_flagged.csv", index=False)
    # summary
    srows = []
    for (g, s), d in df.groupby(["group", "source"], sort=False):
        for gpu, dg in [("all", d)] + list(d.groupby("gpu")):
            nf = int((dg.nonfinite_unexpected > 0).sum())
            rf = int((dg.range_flag != "").sum())
            srows.append(dict(group=g, source=s, gpu=gpu, files=len(dg), read_errors=int(dg.error.notna().sum()),
                              files_nonfinite_unexpected=nf, nonfinite_values_unexpected=int(dg.nonfinite_unexpected.sum()),
                              files_with_missing_object_nan=int((dg.nonfinite_missing_object > 0).sum()),
                              files_range_flagged=rf, failures=int((dg.success == False).sum()),  # noqa: E712
                              crashed_records=crashed.get(s, 0) if gpu == "all" else None))
    S = pd.DataFrame(srows)
    S.to_csv(OUT / "scan_summary.csv", index=False)
    rr = []
    for (g, s, b), R in sorted(ref.items()):
        for k, (lo, hi, blo, bhi, n) in R.items():
            rr.append(dict(group=g, campaign=s, bench=b, array=k, n_values=n, q001=np.round(lo, 4).tolist(),
                           q9999=np.round(hi, 4).tolist(), bound_lo=np.round(blo, 4).tolist(), bound_hi=np.round(bhi, 4).tolist()))
    pd.DataFrame(rr).to_csv(OUT / "scan_range_reference.csv", index=False)
    # markdown
    L = ["# GPU-0 fault check A: scan of recorded values\n",
         f"Built {time.strftime('%Y-%m-%d %H:%M')} by `nice -n 15 python scripts/gpu_check_scan.py` (CPU, 3 processes; "
         f"{len(df)} files, {time.time() - t0:.0f} s). Snapshot of the campaigns at scan time (campaign 6 and campaign 5 "
         "are still running). Fault onset used for 'after': 2026-11-19 10:24 (t_start of the episode).\n",
         "Rules: (1) non-finite = NaN / inf in any stored float array (actions, chunks, chunks_env, emb, attn, states, "
         "eef / grip / object poses, sim states, fixture / body poses, timings); NaN columns of obj_quat / obj_pos_f32 "
         "that are NaN at every step mark an object without a resolvable body (written on purpose by the recorder) and "
         "are listed separately as expected. (2) range: per campaign x suite and action dimension, for `action`, "
         "`chunks_env` and `chunks`, flag a file if any value is outside the campaign's 0.01-99.99 percentile span "
         "widened to 1.5 x (0.25 span on each side). Reference values: results/gpu_check/scan_range_reference.csv.\n",
         "| policy | campaign | GPU | files | read errors | files with unexpected non-finite | unexpected non-finite values | files with missing-object NaN (expected) | range-flagged files | failures | crash records |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in S.itertuples():
        L.append(f"| {r.group} | {r.source} | {r.gpu} | {r.files} | {r.read_errors} | {r.files_nonfinite_unexpected} | "
                 f"{r.nonfinite_values_unexpected} | {r.files_with_missing_object_nan} | {r.files_range_flagged} | {r.failures} | "
                 f"{'' if r.crashed_records is None or (isinstance(r.crashed_records, float) and np.isnan(r.crashed_records)) else int(r.crashed_records)} |")
    L.append(f"\n## Flagged files ({len(flagged)})\n")
    if len(flagged):
        L.append("| policy | campaign | key | GPU | worker | start | after 10:24 | success | T | non-finite | range flag |\n|---|---|---|---|---|---|---|---|---|---|---|")
        for r in flagged.sort_values(["group", "source", "t_start"]).itertuples():
            L.append(f"| {r.group} | {r.source} | {r.key.split('/', 1)[-1][:70]} | {r.gpu} | {r.worker} | {r.t_start_str} | "
                     f"{r.after_fault} | {r.success} | {r.T} | {r.nonfinite_arrays or 0} | {r.range_flag} |")
    else:
        L.append("None.\n")
    # campaign 6 by GPU and period, for context
    c6 = df[df.group == "pi05"]
    if len(c6):
        L.append("\n## Campaign 6 (pi0.5) episodes by GPU and period (context; failure rate is NOT a fault test: tasks and "
                 "seeds differ between GPUs and periods)\n")
        L.append("| GPU | period | files | failures | fail % [Wilson 95 %] | unexpected non-finite files | range-flagged |\n|---|---|---|---|---|---|---|")
        for (gpu, af), d in c6.groupby(["gpu", "after_fault"]):
            k, n = int((d.success == False).sum()), len(d)  # noqa: E712
            lo, hi = wilson(k, n)
            L.append(f"| {gpu} | {'from 10:24' if af else 'before 10:24'} | {n} | {k} | {100 * k / n:.1f} [{100 * lo:.1f}, {100 * hi:.1f}] | "
                     f"{int((d.nonfinite_unexpected > 0).sum())} | {int((d.range_flag != '').sum())} |")
    L.append("\nFiles: results/gpu_check/scan.md, scan_summary.csv, scan_files.csv, scan_flagged.csv, scan_range_reference.csv.\n")
    (OUT / "scan.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print(f"[{time.strftime('%H:%M:%S')}] scan done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
