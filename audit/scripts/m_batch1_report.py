"""[exp-M0] Build results/method/m_batch1.md from results/method/screen.tsv (tables) + a prose file written after
reading the results (scratch/m0/batch1_notes.md, inserted verbatim).
Usage: python -B scripts/m_batch1_report.py --commits 42ae693 [...] [--notes scratch/m0/batch1_notes.md]"""
import argparse
import math
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import numpy as np  # noqa: E402

import m_screen as S  # noqa: E402
from method import data as D  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--commits", nargs="+", required=True)
ap.add_argument("--notes", default=str(RUN / "scratch/m0/batch1_notes.md"))
a = ap.parse_args()

rows, n_all = S.read_rows()
R = {r["variant"]: r for r in rows}
num = S.num
f1 = lambda x: "" if not math.isfinite(x) else f"{x:.1f}"  # noqa: E731
fd = lambda x: "" if not math.isfinite(x) else f"{x:+.1f}"  # noqa: E731
variants = [r for r in rows if r["kind"] == "variant" and r["commit"] in a.commits]
refs = ["actprobe", "action_only", "instr_only", "r3_ev_bal10", "r3_comp_res10", "ref_stac", "ref_stac_tasknorm",
        "ref_lookup", "ref_knnprior", "gate_timer"]
tmp = RUN / "scratch/m0/_lb.md"
S.leaderboard(out_path=tmp, title="Batch-1 leaderboard")
lb = tmp.read_text().split("\n", 1)[1]


def cellv(r, b, prot, m):
    v = num(r, f"{D.SHORT[b]}_{prot}_{m}")
    fl = r.get(f"{D.SHORT[b]}_{prot}_flag", "")
    return "" if not math.isfinite(v) else f"{v:.1f}" + ("†" if fl == "PROVISIONAL" else "")


L = [f"# Screening batch 1 (exp-M0) — dev data only", "",
     f"Commit(s) of the `git_checkpoint.sh` call(s) before the batch: **{', '.join(a.commits)}**. Prediction for this "
     "batch: Q35 in `predictions.tsv` (lead's, commit 25810c0). Variants screened in this batch: "
     f"**{len(variants)}** (+ {sum(1 for r in refs if r in R)} reference rows). No test fold was read by any "
     "screening run. All numbers x100 / %. † = provisional reference cell (GPU-0 originals / re-run incomplete).", ""]
notes = Path(a.notes)
if notes.exists():
    L += [notes.read_text(), ""]
L += ["## Leaderboard", "", lb, ""]

# per direction best
L += ["## Best variant of each direction against the reference rows, per setting", "",
      "Best = highest seen-mean dev RUN q .25 within the direction (the leaderboard's sort key)."]
dirs = sorted({r["direction"] for r in variants})
for d in dirs:
    vs = sorted([r for r in variants if r["direction"] == d], key=lambda r: -num(r, "mean_seen_run25"))
    best = vs[0]
    L += ["", f"### {d}: `{best['variant']}` ({len(vs)} variants screened in {d}) — {best['description']}", ""]
    for prot, metrics in [("seen", ["run25", "run50", "paper", "dec10", "far_sd"]), ("unseen", ["run25", "paper", "dec10"])]:
        L += [f"**{prot}**", "", "| row | " + " | ".join(f"{D.SHORT[b]} {m}" for m in metrics for b in D.SETTINGS) + " |",
              "|---|" + "---|" * (len(metrics) * len(D.SETTINGS))]
        for name in [best["variant"]] + [x for x in ["actprobe", "action_only", "r3_ev_bal10", "ref_stac", "ref_lookup", "gate_timer"] if x in R]:
            r = R[name]
            vals = [cellv(r, b, prot, m) for m in metrics for b in D.SETTINGS]
            if not any(vals):
                continue
            L.append(f"| {name} | " + " | ".join(vals) + " |")
        L.append("")

# promotion
ap25 = num(R.get("actprobe", {}), "mean_seen_run25") if "actprobe" in R else float("nan")
st25 = num(R.get("ref_stac", {}), "mean_seen_run25") if "ref_stac" in R else float("nan")
apd = num(R.get("actprobe", {}), "mean_seen_dec10") if "actprobe" in R else float("nan")
prom = [r for r in variants if (num(r, "mean_seen_run25") > ap25 and num(r, "mean_seen_run25") > st25)
        or num(r, "mean_seen_dec10") > apd]
L += ["## Promotion rule (§4b) per variant", "",
      f"(A) seen-mean RUN q .25 > ActProbe {ap25:.1f}† and > STAC-Single {st25:.1f}; (B) seen-mean dec10 > gate + "
      f"timer + ActProbe {apd:.1f}†. Both references are provisional (all five J2 benchmarks incomplete).", "",
      "| variant | D | seen RUN.25 | A | seen dec10 (lost) | B | meets rule |", "|---|---|---|---|---|---|---|"]
for r in sorted(variants, key=lambda r: -num(r, "mean_seen_run25")):
    A = num(r, "mean_seen_run25") > ap25 and num(r, "mean_seen_run25") > st25
    B = num(r, "mean_seen_dec10") > apd
    L.append(f"| {r['variant']} | {r['direction']} | {f1(num(r, 'mean_seen_run25'))} | {'yes' if A else 'no'} | "
             f"{f1(num(r, 'mean_seen_dec10'))} ({f1(num(r, 'mean_seen_lost10'))}) | {'yes' if B else 'no'} | "
             f"{'**yes (provisional reference)**' if (A or B) else 'no'} |")
L += ["", f"Variants meeting the rule: {', '.join(r['variant'] for r in prom) or 'none'}.", ""]

# failures
for prot, refname in [("seen", "ref_stac"), ("seen", "actprobe"), ("unseen", "ref_stac")]:
    if refname not in R:
        continue
    L += [f"## Where variants lose: Δ dev RUN q .25 vs {refname} ({prot}), per setting", "",
          "| variant | " + " | ".join(D.SHORT[b] for b in D.SETTINGS) + " | mean | settings below |",
          "|---|" + "---|" * (len(D.SETTINGS) + 2)]
    rr = R[refname]
    for r in sorted(variants, key=lambda r: -num(r, f"mean_{prot}_run25")):
        ds = [num(r, f"{D.SHORT[b]}_{prot}_run25") - num(rr, f"{D.SHORT[b]}_{prot}_run25") for b in D.SETTINGS]
        mk = "†" if refname == "actprobe" else ""
        L.append(f"| {r['variant']} | " + " | ".join(fd(x) + mk for x in ds) + f" | {fd(float(np.mean(ds)))}{mk} | "
                 f"{sum(1 for x in ds if x < 0)} |")
    L.append("")
L += ["## Decision value (seen, 10 % budget): Δ failing time saved vs gate + timer + ActProbe† and vs gate + timer", "",
      "| variant | " + " | ".join(f"{D.SHORT[b]} vs AP / vs GT (lost)" for b in D.SETTINGS) + " |", "|---|" + "---|" * len(D.SETTINGS)]
for r in sorted(variants, key=lambda r: -num(r, "mean_seen_dec10")):
    cells = []
    for b in D.SETTINGS:
        v = num(r, f"{D.SHORT[b]}_seen_dec10")
        cells.append(f"{fd(v - num(R['actprobe'], f'{D.SHORT[b]}_seen_dec10'))}† / {fd(v - num(R['gate_timer'], f'{D.SHORT[b]}_seen_dec10'))} "
                     f"({f1(num(r, f'{D.SHORT[b]}_seen_lost10'))})")
    L.append(f"| {r['variant']} | " + " | ".join(cells) + " |")
L += ["", "## Provisional reference numbers", ""]
for name in refs:
    if name in R:
        r = R[name]
        fl = [f"{D.SHORT[b]}/{p}: {r.get(f'{D.SHORT[b]}_{p}_flag', '')}" for b in D.SETTINGS for p in D.PROTOCOLS]
        L.append(f"- `{name}` ({r['kind']}): {r.get('provisional', '')} — " + ", ".join(fl))
L += ["", "Recompute the saved-score reference rows when the J2 re-run is complete (results/method/README.md).", ""]
(RUN / "results/method/m_batch1.md").write_text("\n".join(L) + "\n")
print("wrote results/method/m_batch1.md;", len(variants), "variants")
