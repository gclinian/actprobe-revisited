"""Shared helpers for the review tables (exp-V4): read-only access to existing result files, formatting,
fragment output. Every number written by the review_tables_* scripts is read from (or computed from) files
under results/ that are named in the output next to it."""
import csv
import math
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "results/review_tables"
FRAG = RUN / "scratch/v4"
OUT.mkdir(parents=True, exist_ok=True)
FRAG.mkdir(parents=True, exist_ok=True)

BENCH = ["pi0_libero", "openvla_libero", "groot_robocasa", "pi05_robocasa", "pi05_robocasa_multistage"]
SHORT = {"pi0_libero": "π0", "openvla_libero": "OpenVLA", "groot_robocasa": "GR00T", "pi05_robocasa": "π0.5-S",
         "pi05_robocasa_multistage": "π0.5-L"}
PROT = ["seen", "unseen"]
CELLS = [(b, p) for b in BENCH for p in PROT]
NINE = [c for c in CELLS if c != ("pi05_robocasa_multistage", "unseen")]


def read_csv(path):
    with open(RUN / path, newline="") as f:
        return list(csv.DictReader(f))


def write_csv(name, rows, cols=None):
    cols = cols or list(rows[0].keys())
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return OUT / name


def write_frag(name, lines):
    (FRAG / name).write_text("\n".join(lines) + "\n")


def fnum(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return float("nan")
    return v


def isnan(x):
    return x is None or (isinstance(x, float) and math.isnan(x))


def p1(x, sign=False, nd=1):
    """x already in percent units."""
    if isnan(x):
        return "n/a"
    return f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"


def pct(x, sign=False, nd=1):
    """x as a fraction -> percent string."""
    return "n/a" if isnan(x) else p1(100 * x, sign, nd)


def ci(lo, hi, sign=True, nd=1, scale=100):
    if isnan(lo) or isnan(hi):
        return "n/a"
    f = (lambda v: f"{scale*v:+.{nd}f}") if sign else (lambda v: f"{scale*v:.{nd}f}")
    return f"[{f(lo)}, {f(hi)}]"


def excl0(lo, hi):
    if isnan(lo) or isnan(hi):
        return None
    return lo > 0 or hi < 0


def mean(xs):
    xs = [x for x in xs if not isnan(x)]
    return sum(xs) / len(xs) if xs else float("nan")


def sd(xs):
    xs = [x for x in xs if not isnan(x)]
    if len(xs) < 2:
        return float("nan")
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
