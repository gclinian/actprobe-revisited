"""[exp-AuditB] Convert l2_table.tsv / l2_diff.tsv / pending_check.tsv into rows (l2_rows.csv, pm_rows.csv) and apply
the auditor's overrides to the chunk files' copies (dedupe of P-291/297/377: chunk A kept; P-034 / P-323 settled by
the level-2 difference interval of scripts/auditB_L2_diff.py)."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import csv
S=_AUDIT_ROOT + "/scratch/auditB"
C=["id","document","location","quoted","source_file","source_locator","rederived","match","note","level","part"]
out=[]
for i,r in enumerate(csv.DictReader(open(f"{S}/l2_table.tsv"),delimiter="\t")):
    st=r["status"].strip(); s="match" if st.startswith("match") else st
    note=(r["note"]+(" | status as recorded: "+st if st!=s else "")).strip(" |")
    if r["quantity"].startswith("F6 d = D - DE"): note+=" | the draft's lower end 8.2 at 10 mm is off by one in the last digit (file 8.25 → 8.3): counted at level 1 as P-258"
    out.append(dict(id=f"L2-{i+1:02d}",document="paper/B/draft.md",location=r["draft_line"],quoted=f"{r['quantity']}: {r['draft_value']}",
        source_file=r["result_file"],source_locator=r["estimator_source"],rederived=f"own {r['own_value']} | file {r['result_file_value']}",match=s,note=note,level="2",part="level 2"))
d=list(csv.DictReader(open(f"{S}/l2_diff.tsv"),delimiter="\t"))
for r in d:
    out.append(dict(id=f"L2-{len(out)+1:02d}",document="paper/B/draft.md",location="L128, L806-809",
        quoted=f"π0.5 vs SmolVLA matched pairs at q = {r['q']} ('about equally well in the first quarter' / 'at mid-episode π0.5's 62.2 % is below SmolVLA's 75.5 %')",
        source_file="own: scripts/auditB_L2_diff.py (valid npz, estimator of auditB_L2_matched.py)",source_locator="share(π0.5) − share(SmolVLA); bootstrap over the 500 common scenes within task, paired and independent, B = 2000",
        rederived=f"SmolVLA {r['smolvla']}, π0.5 {r['pi05']}; diff {r['diff_pi05_minus_smolvla']} paired {r['paired_CI']} independent {r['independent_CI']}",
        match="match",note="no result file holds this difference; it supports the draft's reading (q .25 includes zero, q .50 excludes zero)",level="2",part="level 2"))
with open(f"{S}/l2_rows.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=C); w.writeheader(); w.writerows(out)
pm=[dict(id="PM-00",document="paper/B/draft.md",location="whole draft",quoted="31 [pending re-run: …] / [not yet rebuilt …] markers",source_file="results/rep_pi0 (PI0_PENDING.txt), results/pi0_diag (no REBUILT file), paper/figures (mtimes ≤ 2026-11-19 18:30), data/pi0_nominal/*_valid not built",source_locator="scratch/auditB/pending_check.tsv",rederived="every marked number depends on π0 (S-F) or the figures (S-G); no marker on a final number",match="match",note="",level="1",part="pending markers"),
    dict(id="PM-01",document="paper/B/draft.md",location="L47-48",quoted="1,500 each of π0.5 and of a weak π0 checkpoint",source_file="data/pi0_nominal/campaign3b (1,073 of 1,500 records gpu 0; not re-run)",source_locator="pending_check.tsv",rederived="π0 data are not yet valid; no marker",match="ambiguous",note="a planned count rather than a result; the abstract presents π0 rollouts as data of the paper without a marker",level="1",part="pending markers"),
    dict(id="PM-02",document="paper/B/draft.md",location="L300, 330, 354, 435, 512, 546, 618, 699, 779-780, 901",quoted="in-text references to Figs. B1–B11 (e.g. L779 'Fig. B10 shows these rows with their intervals')",source_file="paper/figures (not rebuilt)",source_locator="pending_check.tsv",rederived="figures show pre-re-run values; references carry no marker",match="ambiguous",note="the figure list and L1021 do say so; same finding as round-07b B-246 for Paper A",level="1",part="pending markers")]
with open(f"{S}/pm_rows.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=C); w.writeheader(); w.writerows(pm)
# overrides on chunk copies
for f in ["l1_A.csv","l1_B.csv","l1_C.csv"]:
    rs=list(csv.DictReader(open(f"{S}/{f}")))
    if f=="l1_C.csv": rs=[r for r in rs if r["id"].split(".")[0] not in ("P-291","P-297","P-377")]
    for r in rs:
        if r["id"]=="P-034":
            r["match"]="match"; r["note"]+=" | AUDITOR (level 2, scripts/auditB_L2_diff.py): π0.5 − SmolVLA at q .50 = −13.3 [−24.1, −2.7] (paired over scenes) excludes zero, so 'is below' is supported; at q .25 −5.0 [−14.7, +5.5] ('about equally well'). The draft should print the difference interval instead of the point-vs-interval comparison"
        if r["id"] in ("P-136","P-343") and r["match"]=="match":
            r["match"]="ambiguous"; r["note"]+=" | AUDITOR: re-worded claim only partly supported (reword table) -> ambiguous, the rule used for every partly-supported re-wording"
        if r["id"]=="P-323":
            r["note"]+=" | AUDITOR: claim supported by the level-2 difference −13.3 [−24.1, −2.7] (q .50) and −5.0 [−14.7, +5.5] (q .25); the draft's evidence (π0.5's interval against SmolVLA's point) is the weaker comparison"
    with open(f"{S}/{f.replace('.csv','_final.csv')}","w",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=C); w.writeheader(); w.writerows(rs)
print(len(out),"L2 rows")
