#!/usr/bin/env python3
"""Data of the time-curve figure of the four-question report (team draft docs/研究報告整理.md, Fig. 1): STAC-Single
within one scene (failure and success of the same SmolVLA scene, both still running) at six cutoffs.

    python3 -B complementarity/scripts/rqa_time_curve.py

Source (read only): audit/results/rep/A4_matched_pairs.csv, rows detector = stac_single, fail_type = ALL,
pairs = E (exact-replicate set), windows q=0.05, 0.10, 0.15, 0.25, 0.35, 0.50 (30, 50, 80, 130, 180, 250 steps).
Output: docs/experiments/15_four_questions/data/stac_time_curve.csv with the unrounded strings of the source:
    step, calls        cutoff in environment steps and SmolVLA policy calls (running max over calls 0..calls-1)
    n_pairs, n_scenes, n_tasks   within-scene pairs, scenes and tasks at the cutoff
    auroc              share of pairs in which the failure scores higher (ties 1/2), 0-1 scale (x 100 for points)
    ci_lo, ci_hi       95 % percentile bootstrap, scenes resampled within task, 2,000 resamples ([init]); the
                       interval the team figure shades (checked against the image, ledger_A.md)
    task_lo, task_hi   95 % bootstrap over tasks ([task]); not drawn in the figure
    window, source_file, source_key
Python standard library only.
"""
import csv
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRC = "audit/results/rep/A4_matched_pairs.csv"
OUT = "docs/experiments/15_four_questions/data/stac_time_curve.csv"
WINDOWS = ["q=0.05", "q=0.10", "q=0.15", "q=0.25", "q=0.35", "q=0.50"]
COLS = [("step", "cut_steps"), ("calls", "cut_calls"), ("n_pairs", "n_pairs"), ("n_scenes", "n_inits"),
        ("n_tasks", "n_tasks"), ("auroc", "share"), ("ci_lo", "init_lo"), ("ci_hi", "init_hi"),
        ("task_lo", "task_lo"), ("task_hi", "task_hi"), ("window", "window")]


def main() -> int:
    with open(REPO / SRC, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f)
                if r["detector"] == "stac_single" and r["fail_type"] == "ALL" and r["pairs"] == "E"]
    out = []
    for w in WINDOWS:
        hit = [r for r in rows if r["window"] == w]
        assert len(hit) == 1, (w, len(hit))
        r = hit[0]
        out.append([r[c] for _, c in COLS] + [SRC, f"detector=stac_single; fail_type=ALL; pairs=E; window={w}"])
    with open(REPO / OUT, "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow([a for a, _ in COLS] + ["source_file", "source_key"])
        wr.writerows(out)
    for r in out:
        print(f"step {r[0]:>3}: {100 * float(r[5]):.1f} [{100 * float(r[6]):.1f}, {100 * float(r[7]):.1f}] "
              f"{r[2]} pairs / {r[3]} scenes")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
