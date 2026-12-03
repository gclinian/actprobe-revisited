"""[exp-T7] Per-dimension min / max over ALL campaign-2 episodes (2,000, clean SmolVLA re-plan 10) of the executed actions
(`action`, env units), the recorded chunks in env units (`chunks_env`, all rows) and in normalised units (`chunks`, all
rows), plus whether any float array of any episode is non-finite. Reference for validation item (f).
  python scripts/t7_c2_ranges.py   -> results/sensor/c2_ranges.json  (CPU, read-only)"""
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
C2 = RUN / "data/smolvla_nominal/campaign2"


def one(f):
    with np.load(C2 / f, allow_pickle=False) as z:
        out = {}
        for k in ("action", "chunks_env", "chunks"):
            a = np.asarray(z[k], np.float64).reshape(-1, 7)
            out[k] = (a.min(0), a.max(0))
        nonfin = [k for k in z.files if z[k].dtype.kind == "f" and not np.all(np.isfinite(z[k]))]
    return out, nonfin


def main():
    recs = list({json.loads(l)["key"]: json.loads(l) for l in open(C2 / "episodes.jsonl")}.values())
    files = [r["file"] for r in recs if not r.get("error")]
    with Pool(6) as p:
        res = p.map(one, files, chunksize=20)
    out = dict(source="campaign 2, %d episodes" % len(files), n_episodes_with_nonfinite_float_array=0)
    for k in ("action", "chunks_env", "chunks"):
        out[k] = dict(min=np.min([r[0][k][0] for r in res], 0).tolist(), max=np.max([r[0][k][1] for r in res], 0).tolist())
    out["n_episodes_with_nonfinite_float_array"] = sum(1 for r in res if r[1])
    out["nonfinite_arrays_seen"] = sorted({a for r in res for a in r[1]})
    (RUN / "results/sensor").mkdir(parents=True, exist_ok=True)
    (RUN / "results/sensor/c2_ranges.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=0))


if __name__ == "__main__":
    main()
