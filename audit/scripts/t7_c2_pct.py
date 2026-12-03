"""[exp-T7] Amended reference for validation item (f) (lead, 2026-11-19 ~17:25): per action dimension, campaign 2's
0.01 / 99.99 percentiles over ALL values of ALL 2,000 episodes (`action`; `chunks_env` and `chunks` all rows, no
subsampling), bound = [q0.01 - 0.25 span, q99.99 + 0.25 span] with span = q99.99 - q0.01 (= the 0.01-99.99 span widened
to 1.5 x, the rule of results/gpu_check/scan.md). Adds key "pct" to results/sensor/c2_ranges.json (min / max kept).
  python scripts/t7_c2_pct.py   (CPU, read-only on campaign 2)"""
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
C2 = RUN / "data/smolvla_nominal/campaign2"
KEYS = ("action", "chunks_env", "chunks")


def one(f):
    with np.load(C2 / f, allow_pickle=False) as z:
        return {k: np.asarray(z[k], np.float32).reshape(-1, 7) for k in KEYS}


def main():
    recs = list({json.loads(l)["key"]: json.loads(l) for l in open(C2 / "episodes.jsonl")}.values())
    files = [r["file"] for r in recs if not r.get("error")]
    with Pool(6) as p:
        res = p.map(one, files, chunksize=20)
    R = json.loads((RUN / "results/sensor/c2_ranges.json").read_text())
    pct = dict(rule="bound = [q0.01 - 0.25 (q99.99 - q0.01), q99.99 + 0.25 (q99.99 - q0.01)] per dimension; all values of "
                    "all %d campaign-2 episodes (np.percentile, linear interpolation)" % len(files))
    for k in KEYS:
        A = np.concatenate([r[k] for r in res], 0)
        lo, hi = np.percentile(A, 0.01, axis=0), np.percentile(A, 99.99, axis=0)
        sp = hi - lo
        pct[k] = dict(n_values=int(A.shape[0]), q001=lo.tolist(), q9999=hi.tolist(), bound_lo=(lo - 0.25 * sp).tolist(),
                      bound_hi=(hi + 0.25 * sp).tolist())
        del A
    R["pct"] = pct
    (RUN / "results/sensor/c2_ranges.json").write_text(json.dumps(R, indent=1))
    print(json.dumps(pct, indent=0))


if __name__ == "__main__":
    main()
