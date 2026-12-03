"""[exp-Audit9a] fork F: own recomputation of headline_S-G.md 'values changed / largest change' for five figures,
plus byte-identity of the seven S-A figures. Read-only; writes scratch/audit9a/F_sg_own.tsv.

Own definitions (independent of scratch/figg/fig_g_compare.py):
- rows matched POSITIONALLY after asserting that every non-numeric (text) column and the key columns named
  below are identical row by row in old and new (so positional = key alignment, checked);
- count columns: names starting with 'n_' or equal to 'n', 'cut_calls', 'cut_steps', 'expected', 'n_boot';
- value cells: every other numeric (float/int/bool) non-key column;
- changed: |new - old| > 1e-9, or exactly one of the two is NaN;
- largest change: max |new - old| over value cells (NaN pairs ignored).
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for k in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[k] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import hashlib
import numpy as np
import pandas as pd

ROOT = _AUDIT_ROOT
NEW = f"{ROOT}/paper/figures/data"
OLD = f"{ROOT}/scratch/figg/figures_before/data"
OUT = f"{ROOT}/scratch/audit9a/F_sg_own.tsv"
FIGS = {
    "fig8_alarm_timing_by_type": ["type"],
    "fig10_twins": ["panel", "detector", "window", "stat", "kind", "interval_of"],
    "fig14_matched_pairs": ["panel", "series", "detector", "pairs", "x"],
    "fig15_levels_schematic": ["key"],
    "fig18_scene_sensitivity": ["panel", "series", "level_um"],
}
ISCOUNT = lambda c: c.startswith("n_") or c in {"n", "cut_calls", "cut_steps", "expected"}  # noqa: E731

out = ["figure\trows_old\trows_new\tvalue_cells\tvalue_changed\tcount_cells\tcount_changed\tlargest_abs\tlargest_where"]
for f, keys in FIGS.items():
    o = pd.read_csv(f"{OLD}/{f}_values.csv")
    n = pd.read_csv(f"{NEW}/{f}_values.csv")
    assert list(o.columns) == list(n.columns) and len(o) == len(n), f
    for c in o.columns:
        if c in keys or not pd.api.types.is_numeric_dtype(o[c]):
            assert (o[c].fillna("").astype(str).values == n[c].fillna("").astype(str).values).all(), (f, c)
    num = [c for c in o.columns if c not in keys and pd.api.types.is_numeric_dtype(o[c])]
    vals = [c for c in num if not ISCOUNT(c)]
    cnts = [c for c in num if ISCOUNT(c)]

    def cmp(cols):
        tot = ch = 0
        best = (0.0, "")
        for c in cols:
            a, b = o[c].astype(float).values, n[c].astype(float).values
            d = np.abs(a - b)
            m = (d > 1e-9) | (np.isnan(a) != np.isnan(b))
            tot += len(a)
            ch += int(np.nansum(m))
            dd = np.where(np.isnan(d), -1, d)
            i = int(np.argmax(dd))
            if dd[i] > best[0]:
                best = (float(dd[i]), f"{c} row {i} [{' | '.join(str(o[k][i]) for k in keys)}] {a[i]} -> {b[i]}")
        return tot, ch, best

    vt, vc, vb = cmp(vals)
    ct, cc, _ = cmp(cnts)
    out.append(f"{f}\t{len(o)}\t{len(n)}\t{vt}\t{vc}\t{ct}\t{cc}\t{vb[0]:.4f}\t{vb[1]}")

# S-A figures 1-7: byte identity of csv and png
for stem in ["fig1_task_failure_rates", "fig2_pooled_vs_runlevel", "fig3_window_sweep", "fig4_alarms_by_task",
             "fig5_unseen_calibration", "fig6_decision_value", "fig7_accounting_model"]:
    res = []
    for sub, ext in [("data", "_values.csv"), ("", ".png")]:
        pa = f"{ROOT}/paper/figures/{sub + '/' if sub else ''}{stem}{ext}"
        pb = f"{ROOT}/scratch/figg/figures_before/{sub + '/' if sub else ''}{stem}{ext}"
        if not (os.path.exists(pa) and os.path.exists(pb)):
            res.append(f"{ext}: missing {os.path.exists(pa)} {os.path.exists(pb)}")
            continue
        ha = hashlib.md5(open(pa, "rb").read()).hexdigest()
        hb = hashlib.md5(open(pb, "rb").read()).hexdigest()
        res.append(f"{ext}: {'identical' if ha == hb else 'DIFFERENT'}")
    out.append(f"{stem}\tS-A byte check\t" + "; ".join(res))
open(OUT, "w").write("\n".join(out) + "\n")
print("\n".join(out))
