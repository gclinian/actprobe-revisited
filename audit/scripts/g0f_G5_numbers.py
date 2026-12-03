"""[exp-G0F] Numbers for the pi0-checkpoint predictions G5, Q15, Q22 (and the Q15 part of G3's condition): value,
registered range / threshold, inside / outside, mechanically. No verdict words.

  python scripts/g0f_G5_numbers.py                 COMPLETE: after = results/ (stage S-F rebuilt), before =
                                                   results_before_gpu0_rerun/ -> results/gpu0_rerun/g0f_G5_numbers.md
  python scripts/g0f_G5_numbers.py --partial --after <overlay>/results --valid scratch/g0f/data/pi0_nominal/campaign3b_valid
                                                   PARTIAL test -> scratch/g0f/g0f_G5_numbers_PARTIAL.md
Complete mode refuses (exit 3) unless: data/pi0_nominal/campaign3b_valid complete; results/rep_pi0 and
results/pi0_diag carry REBUILT_FROM_VALID.txt, no PI0_PENDING.txt / REBUILD_INCOMPLETE.txt; both LeRobot runs
results/gpu0_rerun/pi0_official_gpu1/{l10_nas50,l10_nas10}/eval_info.json exist.
Estimators are the pipeline's: within-scene correlation = pooled pairwise ICC of rep_pi0_analysis.py
(campaign_A1_icc.csv, [init] = bootstrap over scenes within task, [task] = over tasks); scene-difficulty correlation =
campaign_P2_correlation.csv pooled (Spearman, Fisher within task; task-centred Pearson as the other form); Q22 factor
effects = pi0_diag_analyze.py part3_variants.csv diff_vs_base300 (Newcombe interval). Wilson 95 % for rates.
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import argparse
import json
import math
import sys
import time
from pathlib import Path

import pandas as pd

RUN = Path(_AUDIT_ROOT)
SCR = RUN / "scratch/g0f"
TAGS = [("l10_nas50", "50 executed actions", 36), ("l10_nas10", "10 executed actions", 45)]


def wilson(k, n, z=1.959964):
    if not n:
        return (math.nan, math.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def rd(p):
    with open(p) as fh:
        skip = 1 if fh.readline().lstrip("#* ").startswith("PARTIAL") else 0
    return pd.read_csv(p, skiprows=skip)


def pooled(root, f):
    p = root / "rep_pi0" / f
    if not p.exists():
        return None
    d = rd(p)
    d = d[d.task.astype(str) == "pooled"]
    return d.iloc[0] if len(d) else None


def io(ok):
    return "inside" if ok else "outside"


def official(d, tag):
    p = d / tag / "eval_info.json"
    if not p.exists():
        return None
    o = json.load(open(p))["overall"]
    return int(o["n_success"]), int(o["n_episodes"])


def variants(root):
    p = root / "pi0_diag/part3_variants.csv"
    if not p.exists():
        return None
    v = pd.read_csv(p)
    return {r.variant: r for r in v.itertuples()}


def table(A, B, V, off):
    """rows of the G5 / Q15 / Q22 table and the Q15 inside/outside pairs (before, after)."""
    L = ["| row | quantity | registered range / threshold | before | after | after inside? (before) |",
          "|---|---|---|---|---|---|"]
    ib, ia = pooled(B, "campaign_A1_icc.csv"), pooled(A, "campaign_A1_icc.csv")
    q15 = {}
    if ia is not None:
        rb, ra = 100 * ib.n_fail / ib.n_episodes, 100 * ia.n_fail / ia.n_episodes
        w = wilson(int(ia.n_fail), int(ia.n_episodes))
        L.append(f"| G5 | failure rate of the valid set, % | 55-61 | {rb:.1f} ({int(ib.n_fail)} / {int(ib.n_episodes)}) | "
                 f"{ra:.1f} ({int(ia.n_fail)} / {int(ia.n_episodes)}) [Wilson {w[0]:.1f}, {w[1]:.1f}] | "
                 f"{io(55 <= ra <= 61)} ({io(55 <= rb <= 61)}) |")
        L.append(f"| G5 | within-scene correlation (pooled pairwise ICC) [init] [task] | 0.07-0.19 | {ib.icc_pair:.3f} "
                 f"[{ib.icc_pair_init_lo:.3f}, {ib.icc_pair_init_hi:.3f}] [task {ib.icc_pair_task_lo:.3f}, "
                 f"{ib.icc_pair_task_hi:.3f}] | {ia.icc_pair:.3f} [{ia.icc_pair_init_lo:.3f}, {ia.icc_pair_init_hi:.3f}] "
                 f"[task {ia.icc_pair_task_lo:.3f}, {ia.icc_pair_task_hi:.3f}] | {io(0.07 <= round(ia.icc_pair, 3) <= 0.19)} "
                 f"({io(0.07 <= round(ib.icc_pair, 3) <= 0.19)}) |")
        L.append(f"| Q15 (a) | within-scene correlation (same row) | >= 0.25 | {ib.icc_pair:.3f} | {ia.icc_pair:.3f} | "
                 f"{io(ia.icc_pair >= 0.25)} ({io(ib.icc_pair >= 0.25)}) |")
        q15["a"] = (ib.icc_pair >= 0.25, ia.icc_pair >= 0.25)
    else:
        L.append("| G5 | failure rate / within-scene correlation | | | rep_pi0/campaign_A1_icc.csv absent | ? |")
    if V.exists() and (V / "episodes.jsonl").exists():
        R = [json.loads(l) for l in open(V / "episodes.jsonl")]
        k = sum(not r["success"] for r in R)
        L.append(f"| G5 (cross-check) | failure rate counted from {V.name}/episodes.jsonl | 55-61 | 57.6 (864 / 1500) | "
                 f"{100 * k / len(R):.1f} ({k} / {len(R)}) | {io(55 <= 100 * k / len(R) <= 61)} |")
    for tag, nm, bef in TAGS:
        o = official(off, tag)
        if o:
            k, n = o
            w = wilson(k, n)
            L.append(f"| G5 | LeRobot's own evaluation, {nm} ({tag}), successes of 100 | 30-52 | {bef} / 100 | {k} / {n} "
                     f"[Wilson {w[0]:.1f}, {w[1]:.1f}] | {io(30 <= k <= 52 and n == 100)} ({io(30 <= bef <= 52)}) |")
            L.append(f"| Q22 (a) | same, success rate % | < 65 | {bef:.1f} | {100 * k / n:.1f} | {io(100 * k / n < 65)} "
                     f"({io(bef < 65)}) |")
        else:
            L.append(f"| G5 / Q22 (a) | LeRobot's own evaluation {tag} | 30-52 / < 65 % | {bef} / 100 | not yet run | ? |")
    pb, pa = pooled(B, "campaign_P2_correlation.csv"), pooled(A, "campaign_P2_correlation.csv")
    if pa is not None:
        L.append(f"| Q15 (b) | SmolVLA x π0 scene failure fractions, Spearman (Fisher, within task) | > 0.15 | {pb.spearman:.3f} "
                 f"[{pb.spearman_lo:.3f}, {pb.spearman_hi:.3f}] | {pa.spearman:.3f} [{pa.spearman_lo:.3f}, {pa.spearman_hi:.3f}] "
                 f"({int(pa.cells)} cells) | {io(pa.spearman > 0.15)} ({io(pb.spearman > 0.15)}) |")
        L.append(f"| Q15 (b), other form | task-centred Pearson | (> 0.15) | {pb.pearson_centred:.3f} | {pa.pearson_centred:.3f} | "
                 f"{io(pa.pearson_centred > 0.15)} ({io(pb.pearson_centred > 0.15)}) |")
        q15["b"] = (pb.spearman > 0.15, pa.spearman > 0.15)
    else:
        L.append("| Q15 (b) | SmolVLA x π0 Spearman | > 0.15 | | rep_pi0/campaign_P2_correlation.csv absent | ? |")
    vb, va = variants(B), variants(A)
    for v, nm in (("replan10", "ten executed actions (replan 10)"), ("replan50", "fifty executed actions (replan 50)"),
                  ("fp32", "float32 inference (51 cells)")):
        if va and v in va and vb and v in vb:
            x, y = vb[v], va[v]
            f = lambda r: (f"{100 * r.diff_vs_base300:+.1f} [{100 * r.diff_lo_300:+.1f}, {100 * r.diff_hi_300:+.1f}] "
                           f"({int(r.successes)} / {int(r.episodes)} vs {r.baseline_cells_300})")
            L.append(f"| Q22 (b) | {nm}: success rate minus harness baseline, points [Newcombe] | abs <= 10 | {f(x)} | {f(y)} | "
                     f"{io(abs(100 * y.diff_vs_base300) <= 10)} ({io(abs(100 * x.diff_vs_base300) <= 10)}) |")
        else:
            L.append(f"| Q22 (b) | {nm} | abs <= 10 | {'present' if vb and v in vb else 'absent'} | "
                     f"{'absent (pi0_diag/part3_variants.csv not rebuilt or batch not re-run)' if not (va and v in va) else ''} | ? |")
    if va and "baseline (campaign3b, seeds 0-2)" in va:
        y = va["baseline (campaign3b, seeds 0-2)"]
        x = vb["baseline (campaign3b, seeds 0-2)"]
        L.append(f"| Q22 (ref.) | harness baseline, 100 cells x 3 seeds (campaign 3b inits 0-9) | - | {int(x.successes)} / "
                 f"{int(x.episodes)} | {int(y.successes)} / {int(y.episodes)} | - |")
    return L, q15


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--after", type=Path, default=RUN / "results")
    ap.add_argument("--before", type=Path, default=RUN / "results_before_gpu0_rerun")
    ap.add_argument("--valid", type=Path, default=RUN / "data/pi0_nominal/campaign3b_valid")
    ap.add_argument("--official", type=Path, default=RUN / "results/gpu0_rerun/pi0_official_gpu1")
    ap.add_argument("--partial", action="store_true")
    a = ap.parse_args()
    A, B, V = a.after.resolve(), a.before.resolve(), a.valid.resolve()
    info = json.loads((V / "build_info.json").read_text()) if (V / "build_info.json").exists() else {}
    probs = []
    if not info.get("complete"):
        probs.append(f"valid set {V} {'not built' if not info else 'incomplete: ' + str(info.get('label'))}")
    for d in ("rep_pi0", "pi0_diag"):
        if not (A / d / "REBUILT_FROM_VALID.txt").exists():
            probs.append(f"{d}: no REBUILT_FROM_VALID.txt")
        for f in ("PI0_PENDING.txt", "REBUILD_INCOMPLETE.txt"):
            if (A / d / f).exists():
                probs.append(f"{d}/{f} present")
    for tag, _, _ in TAGS:
        if official(a.official, tag) is None:
            probs.append(f"{a.official}/{tag}/eval_info.json missing")
    if probs and not a.partial:
        print("REFUSED (complete mode):\n  " + "\n  ".join(probs))
        sys.exit(3)
    label = "COMPLETE" if not probs else (
        f"PARTIAL: {info.get('included', '?')} of {info.get('planned', 1500)} campaign-3b keys in the valid set "
        f"({info.get('gpu1_reruns_of_gpu0_keys', '?')} of 1,074 GPU-0 keys re-run); missing inputs: " + "; ".join(probs))
    out = (RUN / "results/gpu0_rerun/g0f_G5_numbers.md") if not a.partial else (SCR / "g0f_G5_numbers_PARTIAL.md")
    L = [f"# G5 / Q15 / Q22: numbers for the π0-checkpoint predictions ({'COMPLETE' if not probs else 'PARTIAL'})", ""]
    if probs:
        L += [f"**{label}. TEST OUTPUT, not a result.**", ""]
    L += [f"[exp-G0F] {time.strftime('%Y-%m-%d %H:%M')}, `scripts/g0f_G5_numbers.py`. Values, registered ranges, inside / "
          "outside only. after = `" + str(A) + "`, before = `" + str(B) + "`, valid set = `" + str(V) + "` "
          f"({info.get('label', 'absent')}), LeRobot after = `{a.official}`.", "",
          "Registered texts (predictions.tsv): **G5** \"Valid set of campaign 3b: failure rate 55-61 % (57.6 % before); "
          "within-scene correlation 0.07-0.19 (0.124 before); LeRobot's own evaluation on GPU 1 gives 30-52 successes of "
          "100 in both settings (36 and 45 before). Refuted if outside.\" **Q15** \"Within-scene outcome correlation at "
          "least 0.25; scene difficulty of the two policies correlates above 0.15 inside tasks\" (Spearman, rounds/04 "
          "§4). **Q22** \"LeRobot's official path gives the checkpoint less than 65 % on LIBERO-10; no single factor "
          "changes my harness's rate by more than 10 points\".", ""]
    T, q15 = table(A, B, V, a.official)
    L += T
    L += ["", "## G3's condition (Q15 is among Q4-Q21): inside / outside of each Q15 part before and after", ""]
    for part, (b, a_) in q15.items():
        L.append(f"- Q15 ({part}): before {io(b)}, after {io(a_)}: {'same' if b == a_ else 'DIFFERENT'}.")
    if not q15:
        L.append("- not computable (rep_pi0 tables absent).")
    L += ["", "Inside / outside is mechanical on the printed point estimate (ICC rounded to 3 decimals for G5's range); "
          "intervals are shown, not used. Q22 (b) 'more than 10 points' is read as |difference| > 10 = outside.", ""]
    out.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
