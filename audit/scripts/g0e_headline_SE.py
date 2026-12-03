"""[exp-G0E] Headline numbers of stage S-E (π0.5 campaign 6 from campaign6_valid; π0 parts pending), before -> after,
with intervals and a DR1 column, the claim-level changes (sign of a difference, interval of a difference across zero),
and the inputs of Q24 and G4 (value, registered range, inside / outside; no verdict words).
Writes results/gpu0_rerun/headline_S-E.md (+ .csv).
  python scripts/g0e_headline_SE.py [--after results] [--before results_before_gpu0_rerun] [--out FILE]
Same conventions as scripts/g0e_headline_SD.py (DR1 (2): printed precision; (3): mechanical part only).
CPU only, read-only on both roots.
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import argparse
import csv
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(_AUDIT_ROOT)
sys.path.insert(0, str(RUN / "scripts"))
import g0b_headline as H  # noqa: E402
import g0e_headline_SD as SD  # noqa: E402

DIRS = ["rep_pi05_s012", "rep_pi05", "rep_decomp"]
SD.DIRS = DIRS


def p3(root, d, stat):
    lt = SD.rd(root / d / "campaign_P3_level_table.csv")
    x = lt[(lt.policy == "pi0.5") & (lt.stat == stat)]
    return x.iloc[0] if len(x) else None


def q24c(root, d):
    """share of pi0.5 failures that happen in scenes where another of the three rollouts fails too (k >= 2)."""
    k = SD.rd(root / d / "campaign_F_k_vs_binomial.csv")
    k = k[k.n == 3]
    fail = float((k.k * k.observed).sum())
    clus = float((k[k.k >= 2].k * k[k.k >= 2].observed).sum())
    return 100 * clus / fail, int(clus), int(fail)


def section2(R, d):
    R.add(f"{d}: within-scene correlation (pooled pairwise ICC)", f"{d}/campaign_A1_icc.csv", dict(task="pooled"),
          "icc_pair", d=3)
    R.add(f"{d}: within-scene correlation (ANOVA ICC)", f"{d}/campaign_A1_icc.csv", dict(task="pooled"), "icc_anova", d=3)
    for m in (1, 2):
        R.add(f"{d}: replicate reference m = {m}, AUROC %", f"{d}/campaign_A2_reference_auroc.csv", dict(score=f"E_m{m}"),
              "auroc", scale=100.0, d=1)
    R.add(f"{d}: matched pairs STAC-Single q = 0.25, share %", f"{d}/campaign_A4_matched_pairs.csv",
          dict(detector="stac_single", window="q=0.25", fail_type="ALL"), "share", scale=100.0, d=1)
    R.add(f"{d}: matched pairs STAC-Single q = 0.50, share %", f"{d}/campaign_A4_matched_pairs.csv",
          dict(detector="stac_single", window="q=0.50", fail_type="ALL"), "share", scale=100.0, d=1)
    R.add(f"{d}: SmolVLA x pi0.5 scene failure fractions, task-centred Pearson", f"{d}/campaign_P2_correlation.csv",
          dict(task="pooled"), "pearson_centred", d=3)
    R.add(f"{d}: SmolVLA x pi0.5 scene failure fractions, Spearman (Fisher, within task)", f"{d}/campaign_P2_correlation.csv",
          dict(task="pooled"), "spearman", d=3)
    R.add(f"{d}: SmolVLA x pi0.5, Mantel-Haenszel odds ratio of 'hard' cells", f"{d}/campaign_P2_correlation.csv",
          dict(task="pooled"), "mh_odds_ratio", d=2)


def p3rows(A, B, d):
    L = []
    for st, nm, sc, dg in (("stac_single_q025_same_task", "STAC-Single same-task q = 0.25, AUROC %", 100, 1),
                           ("replicate_reference_m1", "replicate reference m = 1 (P3), AUROC %", 100, 1),
                           ("matched_stac_single_q025", "matched pairs STAC-Single q = 0.25 (P3), %", 100, 1),
                           ("matched_stac_single_q050", "matched pairs STAC-Single q = 0.50 (P3), %", 100, 1),
                           ("task_prior_pooled", "task prior, pooled AUROC %", 100, 1)):
        b, a = p3(B, d, st), p3(A, d, st)
        if b is None or a is None:
            L.append(f"| {d}: {nm} | {'absent' if b is None else 'present'} | {'absent' if a is None else 'present'} | ? |")
            continue
        fb = f"{sc * b.value:.{dg}f} [{sc * b.init_lo:.{dg}f}, {sc * b.init_hi:.{dg}f}] ({int(b.n_pairs)} pairs / {int(b.n_inits)} inits)"
        fa = f"{sc * a.value:.{dg}f} [{sc * a.init_lo:.{dg}f}, {sc * a.init_hi:.{dg}f}] ({int(a.n_pairs)} pairs / {int(a.n_inits)} inits)"
        ch = "**yes**" if f"{sc * b.value:.{dg}f}" != f"{sc * a.value:.{dg}f}" else "no"
        L.append(f"| {d}: {nm} | {fb} | {fa} | {ch} |")
    return L


def basic(root, d):
    ic = SD.rd(root / d / "campaign_A1_icc.csv")
    r = ic[ic.task == "pooled"].iloc[0]
    return int(r.n_episodes), int(r.n_fail)


def wilson(k, n, z=1.96):
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return 100 * (c - h), 100 * (c + h)


def predictions(A, B, d="rep_pi05_s012"):
    L = ["| part | quantity | registered range / threshold | before | after | after inside? |", "|---|---|---|---|---|---|"]

    def io(x, f):
        return "inside" if f(x) else "outside"
    nb, fb = basic(B, d)
    na, fa = basic(A, d)
    rb, ra = 100 * fb / nb, 100 * fa / na
    wa = wilson(fa, na)
    L.append(f"| Q24 (a) | failure rate % | 4-12 % | {rb:.1f} ({fb} / {nb}) | {ra:.1f} ({fa} / {na}) [Wilson {wa[0]:.1f}, "
             f"{wa[1]:.1f}] | {io(ra, lambda x: 4 <= x <= 12)} (before: {io(rb, lambda x: 4 <= x <= 12)}) |")
    ic = lambda root: SD.rd(root / d / "campaign_A1_icc.csv").query("task == 'pooled'").iloc[0]
    ib, ia = ic(B), ic(A)
    L.append(f"| Q24 (b) | within-scene correlation (pooled pairwise ICC) [init] [task] | >= 0.25 | {ib.icc_pair:.3f} "
             f"[{ib.icc_pair_init_lo:.3f}, {ib.icc_pair_init_hi:.3f}] [task {ib.icc_pair_task_lo:.3f}, {ib.icc_pair_task_hi:.3f}] | "
             f"{ia.icc_pair:.3f} [{ia.icc_pair_init_lo:.3f}, {ia.icc_pair_init_hi:.3f}] [task {ia.icc_pair_task_lo:.3f}, "
             f"{ia.icc_pair_task_hi:.3f}] | {io(ia.icc_pair, lambda x: x >= 0.25)} (before: {io(ib.icc_pair, lambda x: x >= 0.25)}) |")
    cb, ca = q24c(B, d), q24c(A, d)
    L.append(f"| Q24 (c) | share of failures in scenes where another of the three rollouts fails (k >= 2) | >= 33.3 % | "
             f"{cb[0]:.1f} ({cb[1]} / {cb[2]}) | {ca[0]:.1f} ({ca[1]} / {ca[2]}) | {io(ca[0], lambda x: x >= 100 / 3)} "
             f"(before: {io(cb[0], lambda x: x >= 100 / 3)}) |")
    pc = lambda root: SD.rd(root / d / "campaign_P2_correlation.csv").query("task == 'pooled'").iloc[0]
    pb, pa = pc(B), pc(A)
    L.append(f"| Q24 (d) | SmolVLA x pi0.5 scene difficulty, Spearman (Fisher, within task) | >= 0.15 | {pb.spearman:.3f} "
             f"[{pb.spearman_lo:.3f}, {pb.spearman_hi:.3f}] | {pa.spearman:.3f} [{pa.spearman_lo:.3f}, {pa.spearman_hi:.3f}] | "
             f"{io(pa.spearman, lambda x: x >= 0.15)} (before: {io(pb.spearman, lambda x: x >= 0.15)}) |")
    L.append(f"| Q24 (d), other form | task-centred Pearson | (>= 0.15) | {pb.pearson_centred:.3f} [{pb.pearson_centred_lo:.3f}, "
             f"{pb.pearson_centred_hi:.3f}] | {pa.pearson_centred:.3f} [{pa.pearson_centred_lo:.3f}, {pa.pearson_centred_hi:.3f}] | "
             f"{io(pa.pearson_centred, lambda x: x >= 0.15)} |")
    # G4
    eff = RUN / "results/gpu0_rerun/pi05_campaign6_effect_pairs.csv"
    if eff.exists():
        P = pd.read_csv(eff)
        n, k = len(P), int((P.before != P.after).sum())
        w = wilson(k, n)
        L.append(f"| G4 | GPU-0 keys whose outcome differs from the original | 5-15 % | - | {100 * k / n:.1f} ({k} / {n}) "
                 f"[Wilson {w[0]:.1f}, {w[1]:.1f}] | {io(100 * k / n, lambda x: 5 <= x <= 15)} |")
    L.append(f"| G4 | failure rate of the valid set % | 7.5-11.5 % (8.7 before) | {rb:.1f} | {ra:.1f} [Wilson {wa[0]:.1f}, "
             f"{wa[1]:.1f}] | {io(ra, lambda x: 7.5 <= x <= 11.5)} |")
    L.append(f"| G4 | within-scene correlation of the valid set | 0.14-0.30 (0.210 before) | {ib.icc_pair:.3f} | {ia.icc_pair:.3f} "
             f"[{ia.icc_pair_init_lo:.3f}, {ia.icc_pair_init_hi:.3f}] | {io(ia.icc_pair, lambda x: 0.14 <= x <= 0.30)} |")
    L.append(f"| G4 | scene-difficulty correlation with SmolVLA (Spearman) | below 0.15 (0.04 before) | {pb.spearman:.3f} | "
             f"{pa.spearman:.3f} [{pa.spearman_lo:.3f}, {pa.spearman_hi:.3f}] | {io(pa.spearman, lambda x: x < 0.15)} |")
    L.append(f"| G4 | same, task-centred Pearson | below 0.15 | {pb.pearson_centred:.3f} | {pa.pearson_centred:.3f} "
             f"[{pa.pearson_centred_lo:.3f}, {pa.pearson_centred_hi:.3f}] | {io(pa.pearson_centred, lambda x: x < 0.15)} |")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--after", type=Path, default=RUN / "results")
    ap.add_argument("--before", type=Path, default=RUN / "results_before_gpu0_rerun")
    ap.add_argument("--out", type=Path, default=RUN / "results/gpu0_rerun/headline_S-E.md")
    a = ap.parse_args()
    A, B = a.after.resolve(), a.before.resolve()
    spec = json.loads(H.SPEC.read_text())["components"]
    sp = []
    for c in spec:
        top = c["file"].split("/")[0]
        if top not in DIRS + ["rep_pi0"] or c["id"] not in ("B7", "B9"):
            continue
        if top == "rep_pi0":
            sp.append(dict(id=c["id"], comp=c["component"], draft=c["before"], before="(GPU-0 derived)",
                           after="pi0: NOT YET RE-RUN (stage S-F)", changed="pending", file=c["file"]))
            continue
        vb, eb = H.evaluate(B, c)
        va, ea = H.evaluate(A, c)
        rb, ra = H.rnd(vb, c.get("digits")), H.rnd(va, c.get("digits"))
        sp.append(dict(id=c["id"], comp=c["component"], draft=c["before"], before=rb or eb, after=ra or ea,
                       changed="?" if (eb or ea) else ("no" if H.same_str(rb, ra) else "yes"), file=c["file"]))
    R = SD.Rows(A, B)
    for d in ("rep_pi05_s012", "rep_pi05"):
        section2(R, d)
    p3l = p3rows(A, B, "rep_pi05_s012") + p3rows(A, B, "rep_pi05")
    flips, signs = SD.claim_scan(A, B, str(RUN / "results/gpu0_rerun/compare_S-E"))
    n1, c1 = sum(r["changed"] in ("yes", "no") for r in sp), sum(r["changed"] == "yes" for r in sp)
    n2, c2 = len(R.rows), sum(r["changed"] == "yes" for r in R.rows)
    n3, c3 = len(p3l), sum("**yes**" in l for l in p3l)
    nb, fb = basic(B, "rep_pi05_s012")
    na, fa = basic(A, "rep_pi05_s012")
    L = ["# Stage S-E: headline numbers (π0.5 campaign 6 from campaign6_valid; π0 parts pending)", "",
         f"before = `{B}`, after = `{A}` ({time.strftime('%Y-%m-%d %H:%M')}, `scripts/g0e_headline_SE.py`). Before = the "
         "three-seed build of 2026-11-19 15:24 (campaign 6 as recorded: 1,070 of 1,500 keys on GPU 0); after = "
         f"campaign6_valid ({na} episodes, all GPU 1). [init] = bootstrap over scenes within task, [task] = over tasks. "
         "'changed' = differs at the printed precision (section 1: the drafts' precision; sections 2-3: as shown). "
         "results/rep_pi05 is the same three-seed build as results/rep_pi05_s012 (step E02), so its rows repeat.", "",
         f"**Counts:** section 1 (draft components, π0 rows excluded): {n1} compared, {c1} changed under DR1 (2); "
         f"section 2: {n2} rows, {c2} changed at the shown precision; P3 rows: {n3}, {c3} changed; over all csv files "
         f"of {', '.join(DIRS)}: {sum(not f['file'].endswith('.md') for f in flips)} interval flips across zero on "
         f"difference rows (+ {sum(f['file'].endswith('.md') for f in flips)} in summary.md), "
         f"{sum(not f['file'].endswith('.md') for f in SD.OTHER_FLIPS)} on other interval statements (correlations, rates), "
         f"{len(signs)} sign reversals of a difference (section 5).", "",
         "## 1. Headline components of the drafts (spec locators)", "",
         "| id | component | draft | before | after | changed (DR1) | file |", "|---|---|---|---|---|---|---|"]
    for r in sp:
        L.append(f"| {r['id']} | {r['comp']} | {r['draft']} | {r['before']} | {r['after']} | "
                 f"{'**yes**' if r['changed'] == 'yes' else r['changed']} | `{r['file']}` |")
    L += ["", "## 2. Rows with intervals", "", "| quantity | before | after | changed | claim-level change | file |",
          "|---|---|---|---|---|---|"]
    for r in R.rows:
        L.append(f"| {r['name']} | {r['before']} | {r['after']} | {'**yes**' if r['changed'] == 'yes' else r['changed']} | "
                 f"{('**' + r['claim'] + '**') if r['claim'] else ''} | `{r['file']}` |")
    L += ["", "## 3. π0.5 rows of the level table P3 (π0 row: NOT YET RE-RUN)", "",
          "| quantity | before | after | changed |", "|---|---|---|---|"] + p3l
    L += ["", f"Episodes / failures: before {nb} / {fb}, after {na} / {fa}.", "",
          "## 4. Registered predictions Q24 and G4 (value, registered range, inside / outside)", ""]
    L += predictions(A, B)
    L += ["", "## 5. Claim-level changes (DR1 (3), mechanical part)", "",
          "Caution: every entry under rep_decomp below is a change of the SmolVLA decomposition rebuilt in stage S-C2 "
          "(files dated 2026-11-20 23:26; summary.md last edited 2026-11-21 01:54 in commit 856b3ab, the lead's second "
          "number audit). S-E wrote no file into results/rep_decomp (the master re-compares the whole directory). "
          "No entry concerns a π0.5 table.", "",
          f"### 5a. Interval of a difference moving between excluding and including zero ({len(flips)})", "",
          "| dir | file | row | column | before | after |", "|---|---|---|---|---|---|"]
    for f in flips:
        L.append(f"| {f['dir']} | {f['file']} | {f['row'][:110]} | {f['col']} | {f['before'][:46]} | {f['after'][:46]} |")
    oth = [f for f in SD.OTHER_FLIPS if not f["file"].endswith(".md")]
    L += ["", f"### 5a'. Interval statements of other quantities (correlations, rates; csv rows) moving between excluding "
          f"and including zero ({len(oth)})", "",
          "DR1 (3) names 'an interval statement' without restricting it to differences; listed separately here.", "",
          "| dir | file | row | column | before | after |", "|---|---|---|---|---|---|"]
    for f in oth:
        L.append(f"| {f['dir']} | {f['file']} | {f['row'][:110]} | {f['col']} | {f['before'][:46]} | {f['after'][:46]} |")
    L += ["", f"### 5b. Sign of a difference reverses ({len(signs)})", "", "| dir | file | row | column | before | after |",
          "|---|---|---|---|---|---|"]
    for s in signs:
        L.append(f"| {s['dir']} | {s['file']} | {s['row']} | {s['col']} | {s['before']:+.4g} | {s['after']:+.4g} |")
    L += ["", "## 6. How S-E was run and what is not in the tables", "",
          "- `bash scripts/g0b_rebuild.sh S-E` (real), 2026-11-21 05:42-05:46, checkpoint 8f2b362; E01 rc 0 (119 s), "
          "E02 rc 0 (115 s); no GPU-0 assertion. Labels for 1,522 π0.5 episodes (1,500 campaign + 22 validation) "
          "recomputed (MuJoCo replay, CPU). Log `logs/gpu0_rerun/g0b_rebuild_S-E.log`.",
          "- `results/gpu0_rerun/rep_pi05_valid/` (written by the π0.5 chain 03:14-03:17) is neither read nor written by "
          "S-E (no S-E script references it; it is a read-only 'special' entry for analyses). The chain's pipeline there "
          "did NOT finish: dataset + labels were written, `rep_pi05_analysis.py` stopped (rc 1) with FileNotFoundError "
          "`results/rep_pi0/episodes.csv` (run outside the overlay, without the π0-pending switch); no tables, no "
          "summary.md. The 'after' column of `pi05_campaign6_effect.md` therefore still says 'pending'; the values are "
          "here (section 2 / 4).",
          "- π0: P3 π0 row and P4 (π0 x π0.5) are 'pi0: NOT YET RE-RUN on GPU 1' (π0-pending mode); "
          "`campaign_P4_status.csv` replaces the P4 tables (P4_cells / P4_correlation / P4_cross_reference / "
          "P4_type_agreement only in the snapshot).",
          "- Only in the snapshot, not produced by the mapped S-E commands: `rep_pi05*/validation*` (the separate "
          "validation group, `--groups validation`; its 22 episodes are GPU 1 but the files were not rebuilt) and "
          "`rep_decomp/decomp_pi05*.csv` (left over from the aborted six-seed default build of 2026-11-19 23:27, "
          "JOURNAL.md [exp-P5] 23:28; written only by a default build into results/rep_pi05; not cited by paper/ or "
          "rounds/ according to grep). Both remain GPU-0-derived in the snapshot and absent in results/."]
    a.out.write_text("\n".join(L) + "\n")
    with open(a.out.with_suffix(".csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["section", "id_or_name", "before", "after", "changed", "claim", "file"])
        for r in sp:
            w.writerow([1, f"{r['id']} {r['comp']}", r["before"], r["after"], r["changed"], "", r["file"]])
        for r in R.rows:
            w.writerow([2, r["name"], r["before"], r["after"], r["changed"], r["claim"], r["file"]])
    print(f"wrote {a.out}: s1 {n1} ({c1} changed), s2 {n2} ({c2}), P3 {n3} ({c3}), flips {len(flips)}, signs {len(signs)}")


if __name__ == "__main__":
    main()
