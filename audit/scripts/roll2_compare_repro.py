"""[exp-R2] Compare re-run campaign-1 episodes (scratch campaign dir) with the stored campaign-1 files, array by array.
  python scripts/roll2_compare_repro.py <scratch_campaign_dir>
"""
import json
import sys
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
C1 = RUN / "data/smolvla_nominal/campaign1"
camp = Path(sys.argv[1])
for e in [json.loads(l) for l in open(camp / "episodes.jsonl") if l.strip()]:
    a, b = np.load(C1 / e["file"]), np.load(camp / e["file"])
    ma, mb = json.loads(str(a["meta_json"])), json.loads(str(b["meta_json"]))
    print(f"{e['key']}\n  success {bool(a['cond'][:, 0].any())}/{bool(b['cond'][:, 0].any())}  T {len(a['action'])}/"
          f"{len(b['action'])}  calls {len(a['call_t'])}/{len(b['call_t'])}  reset_seed {ma['reset_seed']}/{mb['reset_seed']}"
          f"  noise_seed {ma['noise_seed']}/{mb['noise_seed']}  sw {ma['sw_id']}/{mb['sw_id']}  (campaign1/re-run)")
    assert set(a.files) == set(b.files), set(a.files) ^ set(b.files)
    diffs, same = [], []
    for k in sorted(a.files):
        if k in ("meta_json", "infer_ms"):
            continue
        x, y = a[k], b[k]
        if x.shape != y.shape:
            diffs.append(f"{k} shape {x.shape} vs {y.shape}"); continue
        if x.dtype.kind in "fiub":
            d = float(np.nanmax(np.abs(x.astype(np.float64) - y.astype(np.float64)))) if x.size else 0.0
            (same if d == 0 else diffs).append(f"{k} {d:.3g}")
        else:
            (same if np.array_equal(x, y) else diffs).append(k)
    print(f"  bit-identical arrays ({len(same)}): " + ", ".join(s.split()[0] for s in same))
    print(f"  differing arrays ({len(diffs)}): " + (", ".join(diffs) if diffs else "none") +
          f"   [infer_ms timing max diff {np.abs(a['infer_ms'] - b['infer_ms']).max():.0f} ms, ignored]")
