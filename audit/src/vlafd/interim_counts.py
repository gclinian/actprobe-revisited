"""Interim label counts for a policy whose rollouts are still being written (labels only, no detector scores).
Reads only complete episodes.jsonl lines whose .npz exists and loads; labels with vlafd.features.label_episode and
round2.add_label_strict. Writes a long table (table, suite, kind, value, n_episodes).
Usage: python -m vlafd.interim_counts --data data/pi0 --out results/round2/pi0_interim_counts.csv
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from vlafd.features import label_episode
from vlafd.round2 import add_label_strict


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/pi0")
    ap.add_argument("--out", default="results/round2/pi0_interim_counts.csv")
    args = ap.parse_args()
    recs, n_bad_line, n_err, n_missing, n_unreadable = {}, 0, 0, 0, 0
    for d in sorted(p for p in Path(args.data).iterdir() if p.is_dir()):
        f = d / "episodes.jsonl"
        if not f.exists():
            continue
        for line in open(f):
            if not line.endswith("\n"):  # line still being written
                n_bad_line += 1
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                n_bad_line += 1
                continue
            if r.get("error"):
                n_err += 1
                continue
            r["path"] = str(d / r["file"])
            r["dir"] = d.name
            recs[r["key"]] = r  # de-duplicate by key (keep last), as features.load_episodes
    rows = []
    for r in recs.values():
        if not Path(r["path"]).exists():
            n_missing += 1
            continue
        try:
            z = np.load(r["path"])
            lab = label_episode(r, z)
        except Exception as e:  # noqa: BLE001  (file being written / corrupt)
            print("skip", r["key"], repr(e))
            n_unreadable += 1
            continue
        rows.append(dict(key=r["key"], dir=r["dir"], suite=r["suite"], kind=r["kind"], seed=r["seed"], label=lab["label"],
                         ground=lab["ground"]))
    df = add_label_strict(pd.DataFrame(rows))
    print(f"episodes used: {len(df)} | skipped: incomplete/bad lines {n_bad_line}, error records {n_err}, "
          f"npz missing {n_missing}, npz unreadable {n_unreadable}")
    print("by dir:", df.groupby("dir").size().to_dict(), "| seeds:", sorted(df.seed.unique().tolist()))
    out = []
    for col in ["label_strict", "ground", "label"]:
        ct = pd.crosstab([df.suite, df.kind], df[col], margins=True, margins_name="total")
        print(f"\n=== suite x kind x {col} (n episodes) ===")
        print(ct.to_string())
        for (su, kd), r in ct.iterrows():
            for v, n in r.items():
                out.append(dict(table=f"suite_kind_x_{col}", suite=su, kind=kd, value=v, n_episodes=int(n)))
    pd.DataFrame(out).to_csv(args.out, index=False)
    print("INTERIM_DONE")


if __name__ == "__main__":
    main()
