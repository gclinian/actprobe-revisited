"""L1: paired bootstrap of arm A - arm B success (keys resampled within task), several seeds, 10,000 draws."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import json
from collections import defaultdict
import numpy as np
RUN = _WM_RUN
a = {json.loads(l)["key"]: json.loads(l)["success"] for l in open(RUN + "/data/c3_campA_nas16_mon8/episodes.jsonl")}
b = {json.loads(l)["key"]: json.loads(l)["success"] for l in open(RUN + "/data/c3_campB_nas8/episodes.jsonl")}
bt = defaultdict(list)
for k in a:
    bt[k.split("/")[1].split("|")[0]].append(int(a[k]) - int(b[k]))
for seed in (0, 1, 2):
    rng = np.random.default_rng(seed); out = []
    arrs = [np.array(v) for v in bt.values()]
    for _ in range(10000):
        out.append(100 * sum(v[rng.integers(0, len(v), len(v))].sum() for v in arrs) / 500)
    print(seed, np.percentile(out, [2.5, 97.5]))
