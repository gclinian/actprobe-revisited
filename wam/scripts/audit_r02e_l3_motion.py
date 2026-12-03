"""Audit L3: arm A (complete seed-0 set, c3A_env7) motion correlation, same definition as pass-1 F3
(scripts/audit_r02_f3_signals.py): per-episode Spearman over calls k>=1 of (tce_sse_trans+rot) vs (acm_ss_trans+rot),
episodes with >= 6 such calls and non-constant series; median by outcome."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import glob, json, numpy as np
from scipy.stats import spearmanr
RUN = _WM_RUN
for tag in ("c3A_env7", "c3B_env7"):
    per = {0: [], 1: []}; n = {0: 0, 1: 0}
    for f in sorted(glob.glob(f"{RUN}/data/an/features/{tag}/metrics_logs/*.jsonl")):
        for line in open(f):
            d = json.loads(line); y = int(not d["success"]); n[y] += 1
            st = d["steps"][1:]
            if len(st) < 6:
                continue
            a = np.array([s["tce_sse_trans"] + s["tce_sse_rot"] for s in st]); b = np.array([s["acm_ss_trans"] + s["acm_ss_rot"] for s in st])
            if a.std() == 0 or b.std() == 0:
                continue
            per[y].append(spearmanr(a, b).statistic)
    print(tag, "episodes succ/fail", n, "with rho", len(per[0]), len(per[1]), "median rho succ %.4f fail %s" % (np.median(per[0]), ("%.4f" % np.median(per[1])) if per[1] else None))
