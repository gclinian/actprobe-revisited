"""[exp-G0P] R6 check (CPU): every GPU-1 re-run of a pi0 GPU-0 episode against its original -- same checks as
scripts/rr_pi05_check.py (check_one: gpu 1, settings + noise seed equal, scene identical with difference exactly 0,
first-chunk difference, bit-identity, outcomes).

  python scripts/rr_pi0_check.py [target ...]     default: all <name>_gpu1 targets of scripts/rr_pi0_prepare.py
      -> data/pi0_nominal/<target>/scene_check.csv (+ .json); results/gpu0_rerun/pi0_scene_check.csv (all targets)
Original of a key = last error-free record in the source directory; for the one campaign-3b key whose record there is
an error, the original is its re-run in campaign3b_rerun_b1. Re-runs = <target> and <target>_rerun_b* (first passing).
Exit 0 only if every key of every requested target has a passing re-run.
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rr_pi05_check as CK  # noqa: E402

RUN = CK.RUN
P0 = RUN / "data/pi0_nominal"
SRC = {"campaign3b_gpu1": "campaign3b", "_diag_fp32_gpu1": "_diag_fp32", "_diag_replan10_gpu1": "_diag_replan10",
       "_diag_replan50_gpu1": "_diag_replan50", "_validate_gpu1": "_validate", "_validate_rerun_gpu1": "_validate_rerun"}


def main():
    targets = sys.argv[1:] or list(SRC)
    allrows, ok_all = [], True
    for t in targets:
        src = P0 / SRC[t]
        orig = CK.records(src)
        if t == "campaign3b_gpu1":
            for k, r in CK.records(P0 / "campaign3b_rerun_b1").items():
                if orig.get(k, {}).get("error"):
                    orig[k] = dict(r, _dir=str(P0 / "campaign3b_rerun_b1"))
        keys = [l.strip() for l in open(P0 / t / "keys.txt") if l.strip()]
        cands = [(t, P0 / t)] + [(d.name, d) for d in sorted(P0.glob(t + "_rerun_b*"))]
        R = [(n, d, CK.records(d)) for n, d in cands if (d / "episodes.jsonl").exists()]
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
        df.to_csv(P0 / t / "scene_check.csv", index=False)
        used = df[df.passed].drop_duplicates("key")
        s = dict(target=t, keys=len(keys), with_passing_rerun=int(used.key.nunique()), missing=int((df.kind == "missing").sum()),
                 failed_rows=int((~df.passed & (df.kind != "missing")).sum()), complete=bool(used.key.nunique() == len(keys)))
        (P0 / t / "scene_check.json").write_text(json.dumps(s, indent=1))
        print(json.dumps(s))
        ok_all &= s["complete"]
        allrows.append(df)
    (RUN / "results/gpu0_rerun").mkdir(parents=True, exist_ok=True)
    pd.concat(allrows).to_csv(RUN / "results/gpu0_rerun/pi0_scene_check.csv", index=False)
    sys.exit(0 if ok_all else 3)


if __name__ == "__main__":
    main()
