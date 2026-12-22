#!/usr/bin/env python3
"""Copy the few rows of two untracked result tables of the earlier audit that the four-question report needs into
small tracked tables (number ledger, part A; docs/experiments/15_four_questions/ledger_A.md).

    python3 -B rqa_extract_server.py <audit root> <output dir>

<audit root> is the run directory of the earlier audit (the value of ACTPROBE_AUDIT_ROOT after
"source complementarity/env.sh"); its results/ folder holds the full tables. Only the csv module is used.

Inputs (read only; not tracked in the repository because of their size or history):
    results/audit_CV/metrics_summary.csv   cross-validated audit of ActProbe's released data (scripts/cv_metrics.py)
    results/rep_decomp/decomp_smolvla.csv  scene decomposition of the same-task AUROC (scripts/rep_decomp.py)
Outputs:
    rqa_audit_cv_seen.csv   seen protocol, window q025, subset all, pooling pooled; detectors full and task_prior;
                            five settings; every column of the source row, plus source sha256
    rqa_scene_decomp.csv    SmolVLA, q 0.25 and 0.5, contrasts a, b, c, b-c; STAC-Single (deterministic) and the four
                            learned probes (seed_mean); every column of the source row, plus source sha256
Rows are copied unchanged (strings as stored). The script asserts that every requested row exists exactly once.
"""
import csv
import hashlib
import sys
from pathlib import Path

BENCH = ["pi0_libero", "openvla_libero", "groot_robocasa", "pi05_robocasa", "pi05_robocasa_multistage"]
DECOMP_DET = [("stac_single", "deterministic"), ("full", "seed_mean"), ("feat_only", "seed_mean"),
              ("safe_mlp", "seed_mean"), ("safe_lstm", "seed_mean")]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def copy(src: Path, dst: Path, keys, want, rel: str):
    with open(src, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        hdr = rd.fieldnames
        rows = list(rd)
    got = {}
    for r in rows:
        k = tuple(r[c] for c in keys)
        if k in want:
            assert k not in got, ("duplicate row", k)
            got[k] = r
    miss = [k for k in want if k not in got]
    assert not miss, ("missing rows", miss)
    h = sha(src)
    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(hdr + ["source_file", "source_sha256"])
        for k in want:
            w.writerow([got[k][c] for c in hdr] + [rel, h])
    print(f"{dst.name}: {len(want)} rows from {rel} (sha256 {h})")


def main(argv) -> int:
    root, out = Path(argv[0]), Path(argv[1])
    rel1 = "results/audit_CV/metrics_summary.csv"
    want1 = [(b, "seen", d, "q025", "all", "pooled") for b in BENCH for d in ("full", "task_prior")]
    copy(root / rel1, out / "rqa_audit_cv_seen.csv", ["benchmark", "protocol", "detector", "window", "subset",
                                                      "pooling"], want1, rel1)
    rel2 = "results/rep_decomp/decomp_smolvla.csv"
    with open(root / rel2, newline="", encoding="utf-8") as f:
        qs = sorted({r["q"] for r in csv.DictReader(f)}, key=float)
    q25 = [q for q in qs if abs(float(q) - 0.25) < 1e-9]
    q50 = [q for q in qs if abs(float(q) - 0.5) < 1e-9]
    assert len(q25) == 1 and len(q50) == 1, qs
    want2 = [("smolvla", d, s, q, c) for d, s in DECOMP_DET for q in (q25[0], q50[0]) for c in ("a", "b", "c", "b-c")]
    copy(root / rel2, out / "rqa_scene_decomp.csv", ["policy", "detector", "stat", "q", "contrast"], want2, rel2)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
