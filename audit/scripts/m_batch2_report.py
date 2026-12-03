"""[exp-M0] Build results/method/m_batch2.md from screen_v2.tsv, the per-variant metrics.json files, v2_lock.json and
a prose file (scratch/m0/batch2_notes.md). Usage: python -B scripts/m_batch2_report.py --commit HASH"""
import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import m_screen_v2 as S  # noqa: E402
from method import data_v2 as DV  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--commit", required=True)
ap.add_argument("--notes", default=str(RUN / "scratch/m0/batch2_notes.md"))
a = ap.parse_args()
rows, n_all = S.read_rows()
R = {r["variant"]: r for r in rows}
num = S.num
f1 = lambda x: "" if not math.isfinite(x) else f"{x:.1f}"  # noqa: E731
fd = lambda x: "" if not math.isfinite(x) else f"{x:+.1f}"  # noqa: E731
lock = json.loads((RUN / "results/method/v2_lock.json").read_text())
variants = [r for r in rows if r["kind"] == "variant"]

L = ["# Screening batch 2 (exp-M0) — development protocol v2 (DR-M3)", "",
     f"Batch commit (`git_checkpoint.sh` before the batch): **{a.commit}**. Registered prediction: **Q36** "
     "(`predictions.tsv`, commit 8c984dd, lead's). Decision rule: **DR-M3**. No test-fold read at all in this batch "
     f"(lock below). Variants: {len(variants)} (+ {sum(1 for r in rows if r['kind'] != 'variant')} reference / "
     "time-term rows). Values x100 / %.", ""]
if Path(a.notes).exists():
    L += [Path(a.notes).read_text(), ""]

# ---- facts
L += ["## Protocol v2 facts", "", "### Lock (test episodes of seen folds 3, 4 and unseen folds 3, 4; every setting has >= 5 unseen folds, so the named folds are locked, no fallback)", "",
      "| setting | episodes | locked | unlocked | seen_3 / seen_4 / unseen_3 / unseen_4 test sizes | unseen folds | tasks with unlocked episodes |",
      "|---|---|---|---|---|---|---|"]
for b in DV.SETTINGS:
    x = lock[b]
    p = x["locked_by_fold"]
    L.append(f"| {b} | {x['n_episodes']} | {x['n_locked']} ({100*x['n_locked']/x['n_episodes']:.0f} %) | {x['n_unlocked']} | "
             f"{p['seen_3']} / {p['seen_4']} / {p['unseen_3']} / {p['unseen_4']} | {x['unseen_groups']} | {x['tasks_unlocked']} of {x['tasks_total']} |")
guard = (RUN / "logs/method/m_v2_guard_demo.log")
L += ["", "### The guard firing (`python -B scripts/m_screen_v2.py --guard-demo`, logs/method/m_v2_guard_demo.log)", "", "```",
      guard.read_text().strip() if guard.exists() else "(missing)", "```", ""]
L += ["### Development data under v2 (outer folds 0-2; inner cross-fitting)", "",
      "| setting | protocol | inner folds per outer fold | development episode-scores (sum over outer folds) | of which failures | same-task pairs RUN.25 | v1 pairs |",
      "|---|---|---|---|---|---|---|"]
v1 = {}
try:
    import csv
    with open(RUN / "results/method/screen.tsv") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["variant"] == "ref_stac":
                v1 = r
except Exception:
    pass
st = R.get("ref_stac", {})
mj = json.loads((RUN / "results/method/screen_v2/ref_stac/metrics.json").read_text()) if (RUN / "results/method/screen_v2/ref_stac/metrics.json").exists() else None
for b in DV.SETTINGS:
    for prot in DV.PROTOCOLS:
        ks = Counter(DV.parse_unit(u)[1] for u in DV.folds(b, prot))
        n = sum(len(DV.outer_dev(b, prot, k)) for k in DV.OUTER)
        nf = sum(e["label"] for k in DV.OUTER for e in DV.episodes(b, DV.outer_dev(b, prot, k)))
        v1p = ""
        if mj is not None:
            pass
        L.append(f"| {b} | {prot} | {', '.join(str(ks[k]) for k in DV.OUTER)} | {n} | {nf} | "
                 f"{f1(num(st, f'{DV.SHORT[b]}_{prot}_n_pairs_run25')).replace('.0', '')} | "
                 f"{'(seen dev v1: π0 208, OpenVLA 371, GR00T 9545, π0.5-S 483, π0.5-L 190)' if (b == DV.SETTINGS[0] and prot == 'seen') else ''} |")
L += ["", "Every development episode of an outer fold appears in several outer folds (the training parts of folds 0-2 "
      "overlap), so pairs are not independent across outer folds; the task-level bootstrap resamples tasks.", ""]

lb = (RUN / "results/method/screen_v2.md").read_text().split("\n", 1)[1]
L += ["## Leaderboard (copy of screen_v2.md)", "", lb, ""]

# ---- wins / losses per setting
L += ["## Wins and losses against STAC-Single per setting (RUN.25; Δ and task-level 95 % interval; W = interval above 0, L = below 0, · = includes 0)", ""]
for prot in DV.PROTOCOLS:
    L += [f"**{prot}**", "", "| variant | " + " | ".join(DV.SHORT[b] for b in DV.SETTINGS) + " | W / L |", "|---|" + "---|" * (len(DV.SETTINGS) + 1)]
    for r in sorted(variants, key=lambda r: -num(r, f"mean_{prot}_run25")):
        cells, w, l_ = [], 0, 0
        for b in DV.SETTINGS:
            s = f"{DV.SHORT[b]}_{prot}"
            d = num(r, f"{s}_run25") - num(st, f"{s}_run25")
            lo, hi = num(r, f"dstac_{s}_run25_lo"), num(r, f"dstac_{s}_run25_hi")
            tag = "W" if lo > 0 else ("L" if hi < 0 else "·")
            w += tag == "W"
            l_ += tag == "L"
            cells.append(f"{fd(d)} [{lo:+.1f}, {hi:+.1f}] {tag}" if math.isfinite(lo) else fd(d))
        L.append(f"| {r['variant']} | " + " | ".join(cells) + f" | {w} / {l_} |")
    L.append("")

# ---- variant internals
L += ["## What the nested choices did", ""]
for name, attr in [("sel_nested", "chosen"), ("gbt_offset_stac_b", "n_trees"), ("stack_shrunk", "lam"), ("hier_pool", "shrink"),
                   ("d13_stack_gbt", "weights"), ("stack_shrunk", "weights")]:
    p = RUN / "results/method/screen_v2" / name / "metrics.json"
    if not p.exists():
        continue
    d = json.loads(p.read_text())
    L.append(f"**{name} — {attr}**")
    L.append("")
    for s in d["settings"]:
        vals = [i.get(attr) for u, i in s["info"].items() if attr in i]
        if attr == "chosen":
            c = Counter(vals)
            L.append(f"- {s['setting']}: " + ", ".join(f"{k} {v}" for k, v in c.most_common()) + f" (of {len(vals)} units)")
        elif attr in ("n_trees", "lam"):
            c = Counter(vals)
            L.append(f"- {s['setting']}: " + ", ".join(f"{k}: {v}" for k, v in sorted(c.items(), key=lambda kv: float(kv[0]))))
        else:
            import numpy as np
            if vals:
                m = np.mean(np.array(vals), 0)
                L.append(f"- {s['setting']}: mean " + ", ".join(f"{x:.2f}" for x in m))
    L.append("")
L += ["## Seconds per variant (CPU, fit + score, all settings and both protocols; budget 3,600)", "",
      "| variant | CPU s | wall s | status |", "|---|---|---|---|"]
for r in sorted(rows, key=lambda r: -num(r, "cpu_seconds")):
    L.append(f"| {r['variant']} | {f1(num(r, 'cpu_seconds'))} | {f1(num(r, 'wall_seconds'))} | {r['status']} {r.get('notes', '')} |")
(RUN / "results/method/m_batch2.md").write_text("\n".join(L) + "\n")
print("wrote results/method/m_batch2.md")
