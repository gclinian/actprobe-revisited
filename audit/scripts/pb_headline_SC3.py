"""[exp-PB] Stage S-C3 headline: every SAFE-MLP-sweep quantity the two drafts quote, before -> after, from
results*/rep_probes_sweep/test_results.csv, selection.csv, transparency_test_all_configs.csv (exact values; points =
x 100; printed at the drafts' precision, one decimal). Writes results/gpu0_rerun/headline_S-C3.md.
  env/bin/python -B scripts/pb_headline_SC3.py"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import datetime
import pandas as pd
from pathlib import Path
RUN = Path(_AUDIT_ROOT)
B, A = RUN / "results_before_gpu0_rerun/rep_probes_sweep", RUN / "results/rep_probes_sweep"
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
f1 = lambda x: f"{x:.1f}".replace("-", "−")
s1 = lambda x: f"{x:+.1f}".replace("-", "−")
z = lambda lo, hi: "excl+" if lo > 0 else ("excl−" if hi < 0 else "incl0")


def T(R, rule, level, w):
    d = pd.read_csv(R / "test_results.csv")
    return d[(d.rule == rule) & (d.level == level) & (d.window == w)].iloc[0]


def sel(R):
    d = pd.read_csv(R / "selection.csv")
    return {(r.rule, r.level, r.fold): r.config for r in d.itertuples()}


def tr(R):
    return pd.read_csv(R / "transparency_test_all_configs.csv")


L = [f"# Stage S-C3: SAFE-MLP sweep on own hidden states — headline numbers before → after", "",
     f"[exp-PB] {now}, `scripts/pb_headline_SC3.py`. before = `results_before_gpu0_rerun/rep_probes_sweep/`, after = `results/rep_probes_sweep/` "
     "(rebuilt from valid data, `REBUILT_FROM_VALID.txt`). Values read from `test_results.csv` (share, stac, diff, diff_init_lo/hi, diff_task_lo/hi, sd_seeds, "
     "auc, auc_stac, auc_diff …), `selection.csv`, `transparency_test_all_configs.csv`; points = × 100; differences are the file's per-pair differences "
     "(exact), not differences of rounded shares. DR1 (`predictions.tsv` row DR1): a number is changed if it differs at the printed precision (one decimal); "
     "a claim changes if a registered verdict flips, an interval moves across zero or a named order reverses. Rules: S1 = validation same-task AUROC (q = .25), "
     "S2 = validation matched-pair share, S3 = SAFE's pooled falert_early_roc_auc. Paper B calls S1 'selected on validation scenes by same-task AUROC' and S3 'SAFE's pooled rule'.", ""]
sb, sa = sel(B), sel(A)
L += ["## 1. Selected configurations (selection.csv)", "", "| rule | level | before | after | changed |", "|---|---|---|---|---|"]
for k in sorted(set(sb) | set(sa), key=lambda k: (k[0], k[1] != "global", k[2])):
    L.append(f"| {k[0]} | {k[1]} {k[2]} | {sb.get(k, '–')} | {sa.get(k, '–')} | {'**yes**' if sb.get(k) != sa.get(k) else 'no'} |")
L += ["", "## 2. Test matched pairs and same-task AUROC (test_results.csv), selected configurations and the released reference", "",
      "| rule | level | cutoff | share (± sd seeds) before → after | STAC-Single | minus STAC [scene] [task] before → after | same-task AUROC minus STAC [scene] [task] before → after | changed (DR1) | claim-level |",
      "|---|---|---|---|---|---|---|---|---|"]
claims = []
for rule, level in (("S1", "global"), ("S1", "per_fold"), ("S2", "global"), ("S2", "per_fold"), ("S3", "global"), ("S3", "per_fold"), ("reference", "ref")):
    for w in ("q=0.25", "q=0.50"):
        try:
            b, a = T(B, rule, level if rule != "reference" else pd.read_csv(B / "test_results.csv").query("rule=='reference'").level.iloc[0], w), \
                   T(A, rule, level if rule != "reference" else pd.read_csv(A / "test_results.csv").query("rule=='reference'").level.iloc[0], w)
        except IndexError:
            continue
        sh = lambda r: f1(100 * r.share) + (f" ± {f1(100 * r.sd_seeds)}" if r.n_seeds > 1 else " (seed 0)")
        df = lambda r: f"{s1(100 * r['diff'])} [{s1(100 * r.diff_init_lo)}, {s1(100 * r.diff_init_hi)}] [{s1(100 * r.diff_task_lo)}, {s1(100 * r.diff_task_hi)}]"
        au = lambda r: f"{s1(100 * r.auc_diff)} [{s1(100 * r.auc_diff_init_lo)}, {s1(100 * r.auc_diff_init_hi)}] [{s1(100 * r.auc_diff_task_lo)}, {s1(100 * r.auc_diff_task_hi)}]"
        ch = any(x != y for x, y in ((sh(b), sh(a)), (df(b), df(a)), (au(b), au(a))))
        cl = []
        for nm, (pb, lb, hb, pa, la, ha) in (("matched-pair diff", (b['diff'], b.diff_init_lo, b.diff_init_hi, a['diff'], a.diff_init_lo, a.diff_init_hi)),
                                              ("matched-pair diff [task]", (b['diff'], b.diff_task_lo, b.diff_task_hi, a['diff'], a.diff_task_lo, a.diff_task_hi)),
                                              ("AUROC diff", (b.auc_diff, b.auc_diff_init_lo, b.auc_diff_init_hi, a.auc_diff, a.auc_diff_init_lo, a.auc_diff_init_hi)),
                                              ("AUROC diff [task]", (b.auc_diff, b.auc_diff_task_lo, b.auc_diff_task_hi, a.auc_diff, a.auc_diff_task_lo, a.auc_diff_task_hi))):
            if round(100 * pb, 1) > 0 and round(100 * pa, 1) == 0:
                cl.append(f"{nm}: {s1(100 * pb)} → {f1(100 * pa)} (positive → zero)")
            if round(100 * pb, 1) * round(100 * pa, 1) < 0:
                cl.append(f"{nm}: sign {s1(100 * pb)} → {s1(100 * pa)}")
            if z(lb, hb) != z(la, ha) and "[task]" not in nm or (z(lb, hb) != z(la, ha) and "[task]" in nm):
                if z(lb, hb) != z(la, ha):
                    cl.append(f"{nm} interval {z(lb, hb)} → {z(la, ha)}")
        if cl:
            claims.append(f"- {rule} {level} {w}: " + "; ".join(cl))
        L.append(f"| {rule} | {level} | {w} | {sh(b)} → {sh(a)} | {f1(100 * b.stac)} → {f1(100 * a.stac)} | {df(b)} → {df(a)} | {au(b)} → {au(a)} | "
                 f"{'**yes**' if ch else 'no'} | {'; '.join(cl) if cl else '–'} |")
L += ["", "## 3. Transparency over the 12 configurations (seed 0; not a selection; transparency_test_all_configs.csv)", "",
      "| cutoff | min / median / max before → after | configurations above STAC-Single (largest excess, points) before → after |", "|---|---|---|"]
for w in ("q=0.25", "q=0.50"):
    vals = []
    for R in (B, A):
        d = tr(R)[lambda x: x.window == w]
        vals.append((100 * d.share.min(), 100 * d.share.median(), 100 * d.share.max(), int((d["diff"] > 0).sum()), 100 * d["diff"].max()))
    (b0, b1, b2, b3, b4), (a0, a1, a2, a3, a4) = vals
    L.append(f"| {w} | {f1(b0)} / {f1(b1)} / {f1(b2)} → {f1(a0)} / {f1(a1)} / {f1(a2)} | {b3} ({s1(b4)}) → {a3} ({s1(a4)}) |")
    if (b3 == 0) != (a3 == 0):
        claims.append(f"- transparency {w}: configurations above STAC-Single {b3} → {a3} (the draft's 'never above' no longer holds)" if b3 == 0 else f"- transparency {w}: {b3} → {a3}")
    elif b3 != a3:
        claims.append(f"- transparency {w}: configurations above STAC-Single {b3} → {a3}; largest excess {s1(b4)} → {s1(a4)} points")
cb = __import__("re").search(r"(\d+) of (\d+) fold runs collapsed", (B / "summary.md").read_text()).groups()
ca = __import__("re").search(r"(\d+) of (\d+) fold runs collapsed", (A / "summary.md").read_text()).groups()
L += ["", f"Collapse (summary.md): {cb[0]} of {cb[1]} fold runs before → {ca[0]} of {ca[1]} after.", "",
      "## 4. Claim-level changes (DR1 (3), mechanical)", ""] + (claims or ["- none"]) + ["",
      "Selection changes that the drafts' sentences rest on: S1 global unchanged (lr1e-5_reg1e-1); S3 global unchanged (lr1e-5_reg1e-3); "
      "S2 global changed lr1e-5_reg1e-3 → lr1e-5_reg1e-1 (before S2 = S3, after S2 = S1; the drafts name S2 only through 'SAFE's pooled rule (and matched-pair share)' in rounds/05, "
      "not in the papers); every per-fold choice of S1 changed in 4–5 of 5 folds.", "",
      "## 5. Inputs of Q25 (predictions.tsv row Q25; registered rounds/05/REPORT.md §2e: selection on validation scenes by the same-task AUROC = S1, global choice; "
      "both cutoffs; threshold: not more than +3 points above STAC-Single on the matched pairs)", "",
      "| rule | cutoff | before (minus STAC, points [scene]) | after | threshold |", "|---|---|---|---|---|"]
for rule, level, tag in (("S1", "global", "registered rule"), ("S3", "global", "information"), ("S2", "global", "information"), ("S1", "per_fold", "information"), ("S3", "per_fold", "information")):
    for w in ("q=0.25", "q=0.50"):
        b, a = T(B, rule, level, w), T(A, rule, level, w)
        L.append(f"| {rule} {level} ({tag}) | {w} | {s1(100 * b['diff'])} [{s1(100 * b.diff_init_lo)}, {s1(100 * b.diff_init_hi)}] | "
                 f"{s1(100 * a['diff'])} [{s1(100 * a.diff_init_lo)}, {s1(100 * a.diff_init_hi)}] | ≤ +3.0 |")
(RUN / "results/gpu0_rerun/headline_S-C3.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
