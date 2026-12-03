"""[exp-PB] Locator helpers for the Paper B patch list (read only; CPU; no model, no rollout).
Every locator takes R = a results root (results_before_gpu0_rerun/ for 'old', results/ for 'new') and returns exact values
read from a result file: csv cells as floats, markdown cells as the printed string."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import re
from pathlib import Path

import pandas as pd

RUN = Path(_AUDIT_ROOT)
B, A = RUN / "results_before_gpu0_rerun", RUN / "results"
_c, _t = {}, {}
NUM = r"[−+-]?\d+(?:\.\d+)?"


def rd(p):
    p = Path(p)
    if p not in _c:
        _c[p] = pd.read_csv(p)
    return _c[p]


def txt(p):
    p = Path(p)
    if p not in _t:
        _t[p] = p.read_text()
    return _t[p]


def one(df, **f):
    for k, v in f.items():
        df = df[df[k].astype(str) == str(v)]
    if len(df) != 1:
        raise ValueError(f"{f}: {len(df)} rows")
    return df.iloc[0]


def csvrow(R, rel, **f):
    return one(rd(R / rel), **f)


def mdrow(R, rel, section, keys, after=None):
    """Cells of the first markdown table row under heading `section` (regex on a heading line, or None = whole file),
    optionally after a line matching `after`, whose cells match the regexes `keys` (dict col -> regex, or list for the
    leading cells)."""
    lines = txt(R / rel).splitlines()
    i0 = 0
    if section:
        i0 = next(i for i, l in enumerate(lines) if l.startswith("#") and re.search(section, l))
    if after:
        i0 = next(i for i in range(i0, len(lines)) if re.search(after, lines[i]))
    kd = keys if isinstance(keys, dict) else dict(enumerate(keys))
    for i in range(i0 + 1, len(lines)):
        l = lines[i]
        if not l.startswith("|"):
            continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if all(k < len(cells) and re.fullmatch(v, cells[k]) for k, v in kd.items()):
            return cells
    raise ValueError(f"row {keys} not found under {section} in {rel}")


def nums(s):
    """all numbers of a printed cell, as floats (unicode minus handled)."""
    return [float(x.replace("−", "-")) for x in re.findall(r"[−+-]?\d+(?:\.\d+)?", s)]


def mdnum(R, rel, section, keys, col, k=0, after=None):
    return nums(mdrow(R, rel, section, keys, after)[col])[k]


def rx(R, rel, pattern, g=1, flags=re.S):
    m = re.search(pattern, txt(R / rel), flags)
    if not m:
        raise ValueError(f"regex not found in {rel}: {pattern[:60]}")
    return m.group(g)


# ------------------------------------------------------------------ formatting
def f(x, d=1):
    return f"{x:.{d}f}".replace("-", "−")


def s(x, d=1):
    """signed, unicode minus"""
    return f"{x:+.{d}f}".replace("-", "−")


def p(x, d=1):
    """share (0-1) -> percent string"""
    return f(100 * x, d)


def i0(x):
    """integer, round half up (exact values)"""
    import math
    return str(int(math.floor(float(x) + 0.5)))


def z(lo, hi):
    return "excl+" if lo > 0 else ("excl−" if hi < 0 else "incl0")
