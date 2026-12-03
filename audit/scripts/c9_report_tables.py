"""[exp-C9P] Markdown tables for results/method_own/c9_prepare.md from the result files (no numbers typed by hand).

  python3 scripts/c9_report_tables.py [prefix=c9_dist] > results/method_own/c9_prepare_tables.md
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import csv
import json
import sys
from pathlib import Path

R = Path(_AUDIT_ROOT + "/results/method_own")
pre = sys.argv[1] if len(sys.argv) > 1 else "c9_dist"
T = json.load(open(R / f"{pre}_tasks.json"))
coords = list(csv.DictReader(open(R / f"{pre}_coords.csv")))
chk = list(csv.DictReader(open(R / f"{pre}_state_checks.csv")))


def short(t):
    return t.replace("LIVING_ROOM_SCENE", "LR").replace("KITCHEN_SCENE", "K").replace("STUDY_SCENE", "S")[:48]


def f(x, d=3):
    return "n/a" if x is None else f"{x:.{d}f}"


def pv(p):
    return "n/a" if p is None else (f"{p:.2g}" if p >= 1e-3 else f"{p:.1e}")


print(f"### Per-task summary ({pre})\n")
print("| task | objects | coords tested | worst KS p (coord) | coords below Bonferroni | LR AUROC [perm 95 %] p | "
      "GBT AUROC [perm 95 %] p | robot-joint LR AUROC p | in the air: bench / sampled | penetration > 5 mm: bench / sampled | "
      "drift > 2 cm: bench / sampled | verdict |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
for s in T:
    lr, gb, rb = s["clf_lr"], s["clf_gbt"], s["clf_robot_lr"]
    print(f"| {short(s['task'])} | {s['n_objects']} | {s['n_coords_tested']} | {pv(s['worst_ks_p'])} ({s['worst_coord']}) | "
          f"{s['n_coords_below_thr']} (+{s['n_const_different']} const) | {f(lr['auc'])} [{f(lr['lo'])}, {f(lr['hi'])}] {pv(lr['p'])} | "
          f"{f(gb['auc'])} [{f(gb['lo'])}, {f(gb['hi'])}] {pv(gb['p'])} | {f(rb['auc'])} {pv(rb['p'])} | "
          f"{s['bench_states_with_inair']:.2f} / {s['samp_states_with_inair']:.2f} | "
          f"{s['bench_states_pen_gt5mm']:.2f} / {s['samp_states_pen_gt5mm']:.2f} | "
          f"{s['bench_states_dxy_gt2cm']:.2f} / {s['samp_states_dxy_gt2cm']:.2f} | {s['verdict']} |")
print("\nIn the air = some object > 1 cm above its rest height at the first policy observation (env step 10 vs 50, dummy "
      "actions); penetration = deepest contact penetration of an object at the state; drift = an object ends > 2 cm "
      "(horizontal) from its state position at env step 50. Fractions of states (50 benchmark, 1,000 sampled).\n")
print("### Coordinates with KS p < 0.01 or a constant that differs\n")
print("| task | coord | bench mean (sd) [min, max] | sampled mean (sd) [min, max] | KS D | p |")
print("|---|---|---|---|---|---|")
n = 0
for r in coords:
    if r["status"] == "const DIFFERENT" or (r["status"] == "tested" and float(r["ks_p"]) < 0.01):
        n += 1
        print(f"| {short(r['task'])} | {r['coord']} | {float(r['bench_mean']):.4f} ({float(r['bench_sd']):.4f}) "
              f"[{float(r['bench_min']):.4f}, {float(r['bench_max']):.4f}] | {float(r['samp_mean']):.4f} ({float(r['samp_sd']):.4f}) "
              f"[{float(r['samp_min']):.4f}, {float(r['samp_max']):.4f}] | {r['ks'][:5] if r['ks'] else ''} | "
              f"{pv(float(r['ks_p'])) if r['ks_p'] not in ('', 'nan') else r['status']} |")
if n == 0:
    print("| (none) | | | | | |")
print("\n### Objects in the air / penetrating at the state (any task where the benchmark or the sampler shows it)\n")
print("| task | object | in the air: bench / sampled | dz0 median m: bench / sampled | z(state) - z(rest) median m: bench / sampled | "
      "penetration median m: bench / sampled |")
print("|---|---|---|---|---|---|")
for r in chk:
    if max(float(r["bench_inair_frac"]), float(r["samp_inair_frac"])) > 0 or max(float(r["bench_pen_max"]), float(r["samp_pen_max"])) > 0.005:
        print(f"| {short(r['task'])} | {r['obj']} | {float(r['bench_inair_frac']):.2f} / {float(r['samp_inair_frac']):.2f} | "
              f"{float(r['bench_dz0_median']):.3f} / {float(r['samp_dz0_median']):.3f} | "
              f"{float(r['bench_dzstate_median']):.4f} / {float(r['samp_dzstate_median']):.4f} | "
              f"{float(r['bench_pen_median']):.4f} / {float(r['samp_pen_median']):.4f} |")
print("\n### Constant coordinates (identical in every state of both samples)\n")
const = [r for r in coords if r["status"].startswith("const")]
by = {}
for r in const:
    by.setdefault(short(r["task"]), []).append(f"{r['coord']}={float(r['bench_mean']):.4g}" + ("" if r["status"] == "const equal" else " (DIFFERENT)"))
for t, v in by.items():
    print(f"- {t}: {', '.join(v)}")
