"""[exp-G0F] Headline numbers of stage S-F (π0 checkpoint from campaign3b_valid + diagnosis / LeRobot re-runs on GPU 1,
cross-policy parts re-run), before -> after, with intervals, the claim-level changes (sign of a difference, interval
of a difference across zero) and the inputs of G5 / Q15 / Q22 (value, registered range, inside / outside; no verdict
words). Modelled on scripts/g0e_headline_SE.py (same helpers: g0b_headline spec locators, g0e_headline_SD.Rows /
claim_scan).
  python scripts/g0f_headline_SF.py [--after results] [--before results_before_gpu0_rerun] [--out FILE]
      default out results/gpu0_rerun/headline_S-F.md (+ .csv); compare_S-F.md itself is written by g0b_rebuild.sh
  python scripts/g0f_headline_SF.py --partial --after <test overlay>/results --valid <partial valid set> --cmp-prefix <dir>/compare_S-F
      -> scratch/g0f/headline_S-F_PARTIAL.md (test only; refused into results/)
CPU only, read-only on both roots.
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import argparse
import csv
import json
import sys
import time
from pathlib import Path

RUN = Path(_AUDIT_ROOT)
sys.path.insert(0, str(RUN / "scripts"))
import g0b_headline as H  # noqa: E402
import g0e_headline_SD as SD  # noqa: E402
import g0f_G5_numbers as G5  # noqa: E402

DIRS = ["rep_pi0", "pi0_diag", "rep_pi05_s012", "rep_pi05", "rep_decomp", "replan", "sensor", "perturb_rep"]
SD.DIRS = DIRS


def p3(root, d, stat, pol="pi0"):
    p = root / d / "campaign_P3_level_table.csv"
    if not p.exists():
        return None
    lt = SD.rd(p)
    x = lt[(lt.policy == pol) & (lt.stat == stat)]
    return x.iloc[0] if len(x) else None


def p3rows(A, B, d):
    L = []
    for st, nm, sc, dg in (("stac_single_q025_same_task", "STAC-Single same-task q = 0.25, AUROC %", 100, 1),
                           ("replicate_reference_m1", "replicate reference m = 1 (P3), AUROC %", 100, 1),
                           ("matched_stac_single_q025", "matched pairs STAC-Single q = 0.25 (P3), %", 100, 1),
                           ("matched_stac_single_q050", "matched pairs STAC-Single q = 0.50 (P3), %", 100, 1),
                           ("task_prior_pooled", "task prior, pooled AUROC %", 100, 1)):
        b, a = p3(B, d, st), p3(A, d, st)
        if b is None or a is None or (hasattr(a, "value") and a.value != a.value):
            L.append(f"| {d}: π0 {nm} | {'absent' if b is None else 'present'} | "
                     f"{'absent' if a is None else ('NaN (pending row?)' if a.value != a.value else 'present')} | ? |")
            continue
        fb = f"{sc * b.value:.{dg}f} [{sc * b.init_lo:.{dg}f}, {sc * b.init_hi:.{dg}f}] ({int(b.n_pairs)} pairs / {int(b.n_inits)} inits)"
        fa = f"{sc * a.value:.{dg}f} [{sc * a.init_lo:.{dg}f}, {sc * a.init_hi:.{dg}f}] ({int(a.n_pairs)} pairs / {int(a.n_inits)} inits)"
        ch = "**yes**" if f"{sc * b.value:.{dg}f}" != f"{sc * a.value:.{dg}f}" else "no"
        L.append(f"| {d}: π0 {nm} | {fb} | {fa} | {ch} |")
    return L


def section2(R):
    d = "rep_pi0"
    R.add("π0: within-scene correlation (pooled pairwise ICC)", f"{d}/campaign_A1_icc.csv", dict(task="pooled"), "icc_pair", d=3)
    R.add("π0: within-scene correlation (ANOVA ICC)", f"{d}/campaign_A1_icc.csv", dict(task="pooled"), "icc_anova", d=3)
    for m in (1, 2):
        R.add(f"π0: replicate reference m = {m}, AUROC %", f"{d}/campaign_A2_reference_auroc.csv", dict(score=f"E_m{m}"),
              "auroc", scale=100.0, d=1)
    for q in ("0.25", "0.50"):
        R.add(f"π0: matched pairs STAC-Single q = {q}, share %", f"{d}/campaign_A4_matched_pairs.csv",
              dict(detector="stac_single", window=f"q={q}", fail_type="ALL"), "share", scale=100.0, d=1)
    for col, nm, dg in (("pearson_centred", "task-centred Pearson", 3), ("spearman", "Spearman (Fisher, within task)", 3),
                        ("mh_odds_ratio", "Mantel-Haenszel odds ratio of 'hard' cells", 2)):
        R.add(f"SmolVLA x π0 scene failure fractions, {nm}", f"{d}/campaign_P2_correlation.csv", dict(task="pooled"), col, d=dg)
    for dd in ("rep_pi05_s012", "rep_pi05"):
        for col, nm in (("pearson_centred", "task-centred Pearson"), ("spearman", "Spearman (Fisher, within task)")):
            R.add(f"{dd}: π0 x π0.5 scene failure fractions, {nm}", f"{dd}/campaign_P4_correlation.csv", dict(task="pooled"),
                  col, d=3)
    for c, nm in (("(a)", "all same-task pairs"), ("(b)", "inside one scene (matched pairs)")):
        for q in ("0.25", "0.5"):
            R.add(f"rep_decomp π0: STAC-Single {nm}, q = {q}, AUROC", "rep_decomp/decomp_pi0.csv",
                  dict(detector="stac_single", q=q, contrast=c.strip("()")), "auroc", d=1)
    for q in ("0.25", "0.5"):
        R.add(f"rep_decomp π0: STAC-Single (b)-(c) inside minus between scenes, q = {q}, points", "rep_decomp/decomp_pi0.csv",
              dict(detector="stac_single", q=q, contrast="b-c"), "auroc", d=1, diff=True)
        R.add(f"rep_decomp π0: STAC-Single (g) successes of mixed vs never-fail scenes, q = {q}, AUROC",
              "rep_decomp/decomp_pi0.csv", dict(detector="stac_single", q=q, contrast="g"), "auroc", d=1)
    for v in ("baseline (campaign3b, seeds 0-2)", "replan10", "replan50", "fp32"):
        R.add(f"pi0_diag: {v}, success rate %", "pi0_diag/part3_variants.csv", dict(variant=v), "rate", scale=100.0, d=1)
    for v in ("replan10", "replan50", "fp32"):
        R.add(f"pi0_diag: {v} minus baseline, points", "pi0_diag/part3_variants.csv", dict(variant=v), "diff_vs_base300",
              scale=100.0, d=1, diff=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--after", type=Path, default=RUN / "results")
    ap.add_argument("--before", type=Path, default=RUN / "results_before_gpu0_rerun")
    ap.add_argument("--valid", type=Path, default=RUN / "data/pi0_nominal/campaign3b_valid")
    ap.add_argument("--official", type=Path, default=RUN / "results/gpu0_rerun/pi0_official_gpu1")
    ap.add_argument("--cmp-prefix", default=str(RUN / "results/gpu0_rerun/compare_S-F"))
    ap.add_argument("--log", type=Path, default=RUN / "logs/gpu0_rerun/g0b_rebuild_S-F.log")
    ap.add_argument("--pre", type=Path, default=None, help="copy of the S-F output dirs taken just before S-F (runbook "
                    "step: scratch/g0f/pre_SF); adds the column 'changed by S-F' (results before S-F -> after)")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--partial", action="store_true")
    a = ap.parse_args()
    A, B, V = a.after.resolve(), a.before.resolve(), a.valid.resolve()
    info = json.loads((V / "build_info.json").read_text()) if (V / "build_info.json").exists() else {}
    out = a.out or ((RUN / "results/gpu0_rerun/headline_S-F.md") if not a.partial else (RUN / "scratch/g0f/headline_S-F_PARTIAL.md"))
    if not a.partial and (not info.get("complete") or A != (RUN / "results").resolve()):
        print(f"REFUSED: complete mode needs the complete valid set ({info.get('label')}) and --after results")
        sys.exit(3)
    if a.partial:
        assert RUN / "scratch/g0f" in out.resolve().parents, "partial output only under scratch/g0f"
    spec = json.loads(H.SPEC.read_text())["components"]
    sp = []
    for c in spec:
        if c["file"].split("/")[0] not in DIRS:
            continue
        vb, eb = H.evaluate(B, c)
        va, ea = H.evaluate(A, c)
        rb, ra = H.rnd(vb, c.get("digits")), H.rnd(va, c.get("digits"))
        bys = "-"
        if a.pre is not None:
            vp, ep = H.evaluate(a.pre.resolve(), c)
            rp = H.rnd(vp, c.get("digits"))
            bys = "?" if (ep or ea) else ("no" if H.same_str(rp, ra) else "**yes**")
        sp.append(dict(id=c["id"], comp=c["component"], draft=c["before"], before=rb or eb, after=ra or ea,
                       changed="?" if (eb or ea) else ("no" if H.same_str(rb, ra) else "yes"), file=c["file"], bysf=bys))
    R = SD.Rows(A, B)
    section2(R)
    p3l = p3rows(A, B, "rep_pi0") + p3rows(A, B, "rep_pi05_s012") + p3rows(A, B, "rep_pi05")
    flips, signs = SD.claim_scan(A, B, a.cmp_prefix)
    T, q15 = G5.table(A, B, V, a.official)
    n1, c1 = sum(r["changed"] in ("yes", "no") for r in sp), sum(r["changed"] == "yes" for r in sp)
    n2, c2 = len(R.rows), sum(r["changed"] == "yes" for r in R.rows)
    n3, c3 = len(p3l), sum("**yes**" in l for l in p3l)
    lab = info.get("label", "valid set absent")
    L = [f"# Stage S-F: headline numbers (π0 checkpoint from campaign3b_valid; cross-policy parts re-run)"
         + (" — PARTIAL TEST" if a.partial else ""), ""]
    if a.partial:
        L += [f"**{lab}. TEST OUTPUT on the running re-run (scripts/g0f_dryF_upstream.sh), not a result.**", ""]
    L += [f"before = `{B}`, after = `{A}` ({time.strftime('%Y-%m-%d %H:%M')}, `scripts/g0f_headline_SF.py`). Before = the "
          "snapshot (campaign 3b as recorded: 1,073 + 1 of 1,500 keys on GPU 0; diagnosis batches and LeRobot's evaluation "
          f"all on GPU 0); after = campaign3b_valid ({info.get('included', '?')} episodes, all GPU 1; {lab}), diagnosis / "
          "validation sets = their *_gpu1 re-runs, LeRobot = results/gpu0_rerun/pi0_official_gpu1. [init] = bootstrap over "
          "scenes within task, [task] = over tasks. 'changed' = differs at the printed precision.", "",
          f"**Counts:** section 1 (draft components in {', '.join(DIRS)}): {n1} compared, {c1} changed; section 2: {n2} "
          f"rows, {c2} changed; P3 π0 rows: {n3}, {c3} changed; {sum(not f['file'].endswith('.md') for f in flips)} "
          f"interval flips across zero on difference rows (+ {sum(f['file'].endswith('.md') for f in flips)} in "
          f"summary.md), {sum(not f['file'].endswith('.md') for f in SD.OTHER_FLIPS)} on other interval statements, "
          f"{len(signs)} sign reversals of a difference.", "",
          "## 1. Headline components of the drafts (spec locators)", "",
          "'changed' = snapshot -> after; 'changed by S-F' = results just before S-F (--pre) -> after: the non-π0 "
          "components (SmolVLA, π0.5) were rebuilt in earlier stages and should not change in S-F.", "",
          "| id | component | draft | before | after | changed | changed by S-F | file |", "|---|---|---|---|---|---|---|---|"]
    for r in sp:
        L.append(f"| {r['id']} | {r['comp']} | {r['draft']} | {r['before']} | {r['after']} | "
                 f"{'**yes**' if r['changed'] == 'yes' else r['changed']} | {r['bysf']} | `{r['file']}` |")
    L += ["", "## 2. Rows with intervals", "", "| quantity | before | after | changed | claim-level change | file |",
          "|---|---|---|---|---|---|"]
    for r in R.rows:
        L.append(f"| {r['name']} | {r['before']} | {r['after']} | {'**yes**' if r['changed'] == 'yes' else r['changed']} | "
                 f"{('**' + r['claim'] + '**') if r['claim'] else ''} | `{r['file']}` |")
    L += ["", "## 3. π0 rows of the level table P3 (rep_pi0; and as carried into rep_pi05*)", "",
          "| quantity | before | after | changed |", "|---|---|---|---|"] + p3l
    L += ["", "## 4. Registered predictions G5, Q15, Q22 (value, registered range, inside / outside)", ""] + T
    L += ["", "G3's condition (Q15 among Q4-Q21): " + "; ".join(
        f"Q15 ({p}) before {G5.io(b)}, after {G5.io(x)}: {'same' if b == x else 'DIFFERENT'}" for p, (b, x) in q15.items())
        + ".", "", "## 5. Claim-level changes (mechanical part)", "",
          "Caution: the scan compares the snapshot with the state after S-F, so entries for SmolVLA rows (decomp_smolvla, "
          "replan, sensor, perturb_rep) and π0.5 rows are changes of the earlier stages S-C2 / S-D / S-E, not of S-F "
          "(in the partial test of 2026-11-21 every non-π0 csv written by F03 was byte-identical to results/). Only "
          "entries in rep_pi0, pi0_diag, decomp_pi0*, the π0 rows of P3 and the P4 / three-policy tables belong to S-F.", "",
          f"### 5a. Interval of a difference moving between excluding and including zero ({len(flips)})", "",
          "| dir | file | row | column | before | after |", "|---|---|---|---|---|---|"]
    for f in flips:
        L.append(f"| {f['dir']} | {f['file']} | {f['row'][:110]} | {f['col']} | {f['before'][:46]} | {f['after'][:46]} |")
    oth = [f for f in SD.OTHER_FLIPS if not f["file"].endswith(".md")]
    L += ["", f"### 5a'. Other interval statements (correlations, rates) moving across zero ({len(oth)})", "",
          "| dir | file | row | column | before | after |", "|---|---|---|---|---|---|"]
    for f in oth:
        L.append(f"| {f['dir']} | {f['file']} | {f['row'][:110]} | {f['col']} | {f['before'][:46]} | {f['after'][:46]} |")
    L += ["", f"### 5b. Sign of a difference reverses ({len(signs)})", "", "| dir | file | row | column | before | after |",
          "|---|---|---|---|---|---|"]
    for s in signs:
        L.append(f"| {s['dir']} | {s['file']} | {s['row']} | {s['col']} | {s['before']:+.4g} | {s['after']:+.4g} |")
    L += ["", "## 6. How S-F was run", ""]
    if a.log.exists():
        L += [f"- `{a.log.relative_to(RUN) if RUN in a.log.parents else a.log}`:"] + [
            "  - " + l.strip() for l in a.log.read_text().splitlines()
            if " rc=" in l or "g0b_rebuild S-F" in l or "assertion" in l or "checkpoint" in l][:20]
    else:
        L.append(f"- log {a.log} absent")
    out.write_text("\n".join(L) + "\n")
    with open(out.with_suffix(".csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["section", "id_or_name", "before", "after", "changed", "claim", "file"])
        for r in sp:
            w.writerow([1, f"{r['id']} {r['comp']}", r["before"], r["after"], r["changed"], "", r["file"]])
        for r in R.rows:
            w.writerow([2, r["name"], r["before"], r["after"], r["changed"], r["claim"], r["file"]])
    print(f"wrote {out}: s1 {n1} ({c1} changed), s2 {n2} ({c2}), P3 {n3} ({c3}), flips {len(flips)}, signs {len(signs)}")


if __name__ == "__main__":
    main()
