"""[exp-G0B] Compare the A (flag off) and B (G0B_PI0_PENDING=1) runs of scripts/g0b_pending_proof.sh with each other
and with the snapshot: every SmolVLA (and π0.5) table must be bit-identical. Prints a markdown report.
  python scripts/g0b_pending_proof.py scratch/g0b/out/pending_proof
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import sys
from pathlib import Path

import numpy as np
import pandas as pd

P = Path(sys.argv[1]).resolve()
SNAP = Path(_AUDIT_ROOT + "/results_before_gpu0_rerun")
A, B = P / "A/results", P / "B/results"
out, bad = [], 0


def same(x, y, cols=None):
    """bit-identical on the common columns (or `cols`); NaN == NaN."""
    cols = cols or [c for c in x.columns if c in y.columns and c != "status"]
    if len(x) != len(y):
        return False, f"rows {len(x)} vs {len(y)}"
    x, y = x[cols].reset_index(drop=True), y[cols].reset_index(drop=True)
    for c in cols:
        a, b = x[c], y[c]
        if a.dtype.kind in "fc" or b.dtype.kind in "fc":
            aa, bb = a.to_numpy(dtype=float), b.to_numpy(dtype=float)
            if not np.array_equal(aa, bb, equal_nan=True):
                return False, f"column {c}: max |diff| {np.nanmax(np.abs(aa - bb)):.3g}"
        elif not (a.fillna("").astype(str) == b.fillna("").astype(str)).all():
            return False, f"column {c} differs"
    return True, f"{len(x)} rows x {len(cols)} columns identical"


def check(name, x, y, fx=None, fy=None):
    global bad
    if fx is not None and fy is not None and Path(fx).read_bytes() == Path(fy).read_bytes():
        out.append(f"| {name} | **identical** | byte-identical files |")
        return
    ok, msg = same(x, y)
    bad += not ok
    out.append(f"| {name} | {'**identical**' if ok else '**DIFFERENT**'} | {msg} |")


out += ["# Proof: π0-pending mode leaves SmolVLA / π0.5 numbers bit-identical", "",
        "A = original code path (G0B_PI0_PENDING unset), B = pending mode (results/rep_pi0 EMPTY before "
        "g0b_rep_pi0_pending.py; no π0 input exists in B). Inputs: snapshot results_before_gpu0_rerun/ (switch off). "
        "'identical' = every value equal bit for bit (NaN = NaN) on the columns both files have; the pending-mode "
        "extra column `status` is not compared.", "",
        "| table | result | detail |", "|---|---|---|"]
# 1. P3 SmolVLA rows
p3s = pd.read_csv(SNAP / "rep_pi0/campaign_P3_level_table.csv")
p3a = pd.read_csv(A / "rep_pi0/campaign_P3_level_table.csv")
p3b = pd.read_csv(B / "rep_pi0/campaign_P3_level_table.csv")
sm = lambda d: d[d.policy == "SmolVLA"]   # noqa: E731
check("rep_pi0 P3 SmolVLA rows: A vs snapshot", sm(p3a), sm(p3s))
check("rep_pi0 P3 SmolVLA rows: B (pending) vs A", sm(p3b), sm(p3a))
out.append(f"| rep_pi0 P3 π0 rows in B | {'pending' if (p3b[p3b.policy == 'pi0'].status.str.contains('NOT YET RE-RUN')).all() and p3b[p3b.policy == 'pi0'].value.isna().all() else '**NOT PENDING**'} | "
           f"{int((p3b.policy == 'pi0').sum())} rows, value NaN, status '{p3b[p3b.policy == 'pi0'].status.iloc[0]}' |")
# 2. rep_decomp SmolVLA
for f in ["decomp_smolvla.csv", "decomp_smolvla_per_task.csv", "reviewer_compare.csv", "audit_first_call.csv"]:
    a, b, s = (pd.read_csv(d / "rep_decomp" / f) for d in (A, B, SNAP))
    check(f"rep_decomp/{f}: A vs snapshot", a, s, A / "rep_decomp" / f, SNAP / "rep_decomp" / f)
    check(f"rep_decomp/{f}: B vs A", b, a, B / "rep_decomp" / f, A / "rep_decomp" / f)
pb = pd.read_csv(B / "rep_decomp/decomp_pi0.csv")
out.append(f"| rep_decomp/decomp_pi0.csv in B | {'pending' if pb.status.str.contains('NOT YET RE-RUN').all() else '**?**'} | {len(pb)} row(s) |")
# 3. rep_pi05 (three seeds): every csv in both; P3 / P4_three_policies without the pi0 rows
for fa in sorted((A / "rep_pi05_s012").glob("*.csv")):
    fb = B / "rep_pi05_s012" / fa.name
    if fa.name.startswith("validation_"):   # group 'validation' is not built by the default --groups campaign run
        continue
    if fa.name.startswith(("campaign_P4_", "validation_P4_")) and fa.name not in ("campaign_P4_three_policies.csv",):
        ok = not fb.exists()
        bad += not ok
        out.append(f"| rep_pi05_s012/{fa.name} | π0 x π0.5 table | {'absent in B (pending: not written)' if ok else '**written in B**'} |")
        continue
    if not fb.exists():
        bad += 1
        out.append(f"| rep_pi05_s012/{fa.name} | **missing in B** | |")
        continue
    a, b = pd.read_csv(fa), pd.read_csv(fb)
    if "policy" in a.columns and "pi0" in set(a.policy):
        a, b = a[a.policy != "pi0"], b[b.policy != "pi0"]
        check(f"rep_pi05_s012/{fa.name} (SmolVLA, π0.5 rows): B vs A", b, a)
    else:
        check(f"rep_pi05_s012/{fa.name}: B vs A", b, a)
    if (SNAP / "rep_pi05_s012" / fa.name).exists() and fa.name.startswith("campaign_P3"):
        check(f"rep_pi05_s012/{fa.name}: A vs snapshot", pd.read_csv(fa), pd.read_csv(SNAP / "rep_pi05_s012" / fa.name))
# 4. replan, sensor: every csv
for d in ["replan", "sensor"]:
    for fa in sorted((A / d).glob("*.csv")):
        fb = B / d / fa.name
        if not fb.exists():
            bad += 1
            out.append(f"| {d}/{fa.name} | **missing in B** | |")
            continue
        check(f"{d}/{fa.name}: B vs A", pd.read_csv(fb), pd.read_csv(fa))
        if (SNAP / d / fa.name).exists():
            check(f"{d}/{fa.name}: A vs snapshot", pd.read_csv(fa), pd.read_csv(SNAP / d / fa.name))
out += ["", f"**{'ALL IDENTICAL' if bad == 0 else f'{bad} DIFFERENCES'}**"]
print("\n".join(out))
sys.exit(1 if bad else 0)
