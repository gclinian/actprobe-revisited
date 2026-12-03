"""[exp-G0F] READ-ONLY variant of scripts/rr_pi0_check.py: the same loop and the same per-key check (rr_pi05_check.
check_one: gpu 1, settings + noise seed equal, scene identical with difference exactly 0, first-chunk difference,
bit-identity, outcomes), but nothing is written into data/ or results/: the tables go to --out-dir (default
scratch/g0f/check_ro/), which must lie under scratch/g0f/. Safe to run while the re-run chain writes the *_gpu1
directories (episode npz files are written by os.replace at episode end; a half-written last line of episodes.jsonl
is skipped by rr_pi05_check.records).

  python scripts/g0f_pi0_check_ro.py [--out-dir scratch/g0f/check_ro] [target ...]
      -> <out-dir>/<target>_scene_check.csv (+ .json), <out-dir>/pi0_scene_check.csv (all targets), summary.json

Library use (g0f_pi0_build_valid.py, g0f_pi0_effect.py): check_target(t) -> (DataFrame, summary dict).
Exit code: 0 if every key of every requested target has a passing re-run, 3 otherwise (as rr_pi0_check.py).
"""
import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rr_pi05_check as CK  # noqa: E402
import rr_pi0_check as RC0  # noqa: E402  (only SRC / P0 are used; its main() writes and is NOT called)

RUN = CK.RUN
P0 = RC0.P0
SRC = RC0.SRC
SCRATCH = RUN / "scratch/g0f"


def originals(t):
    """original record per key for target t: last record of the source directory; for campaign 3b the error key's
    original is its GPU-0 re-run in campaign3b_rerun_b1 (exactly as rr_pi0_check.py)."""
    src = P0 / SRC[t]
    orig = CK.records(src)
    if t == "campaign3b_gpu1":
        for k, r in CK.records(P0 / "campaign3b_rerun_b1").items():
            if orig.get(k, {}).get("error"):
                orig[k] = dict(r, _dir=str(P0 / "campaign3b_rerun_b1"))
    return src, orig


def rerun_dirs(t):
    cands = [(t, P0 / t)] + [(d.name, d) for d in sorted(P0.glob(t + "_rerun_b*"))]
    return [(n, d, CK.records(d)) for n, d in cands if (d / "episodes.jsonl").exists()]


def check_target(t):
    """same rows as rr_pi0_check.main() for target t; no file written."""
    src, orig = originals(t)
    keys = [l.strip() for l in open(P0 / t / "keys.txt") if l.strip()]
    R = rerun_dirs(t)
    rows = []
    for k in keys:
        o = orig[k]
        od = Path(o.get("_dir", src))
        found = False
        for n, d, rr in R:
            if k in rr:
                row = CK.check_one(k, o, od / o["file"], "original", rr[k], d, "new")
                row["target"] = t
                rows.append(row)
                found = True
                if row["passed"]:
                    break
        if not found:
            rows.append(dict(key=k, target=t, kind="missing", passed=False, reason="no GPU-1 re-run yet"))
    df = pd.DataFrame(rows)
    if "passed" not in df:
        df["passed"] = pd.Series(dtype=bool)
    used = df[df.passed].drop_duplicates("key")
    s = dict(target=t, keys=len(keys), with_passing_rerun=int(used.key.nunique()),
             missing=int((df.kind == "missing").sum()) if len(df) else len(keys),
             failed_rows=int((~df.passed & (df.kind != "missing")).sum()) if len(df) else 0,
             complete=bool(used.key.nunique() == len(keys)),
             rerun_dirs=[n for n, _, _ in R])
    return df, s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, default=SCRATCH / "check_ro")
    ap.add_argument("targets", nargs="*")
    a = ap.parse_args()
    out = a.out_dir.resolve()
    assert out == SCRATCH or SCRATCH in out.parents, f"--out-dir must be under {SCRATCH}"
    out.mkdir(parents=True, exist_ok=True)
    targets = a.targets or list(SRC)
    allrows, summ, ok_all = [], [], True
    for t in targets:
        df, s = check_target(t)
        s["built"] = time.strftime("%Y-%m-%d %H:%M:%S")
        s["label"] = ("COMPLETE" if s["complete"] else f"PARTIAL: {s['with_passing_rerun']} of {s['keys']}")
        df.to_csv(out / f"{t}_scene_check.csv", index=False)
        (out / f"{t}_scene_check.json").write_text(json.dumps(s, indent=1))
        print(json.dumps(s))
        ok_all &= s["complete"]
        allrows.append(df)
        summ.append(s)
    pd.concat(allrows).to_csv(out / "pi0_scene_check.csv", index=False)
    (out / "summary.json").write_text(json.dumps(dict(
        note="[exp-G0F] read-only re-implementation of rr_pi0_check.py; NOT the chain's result "
             "(results/gpu0_rerun/pi0_scene_check.csv)", targets=summ), indent=1))
    sys.exit(0 if ok_all else 3)


if __name__ == "__main__":
    main()
