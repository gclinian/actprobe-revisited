"""[exp-AuditB] Write results/audit/paperB.md = scratch/auditB/paperB_head.md + generated sections (reword table,
level-2 table) + scratch/auditB/paperB_tail.md."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import csv
S=_AUDIT_ROOT + "/scratch/auditB"
head=open(f"{S}/paperB_head.md").read(); tail=open(f"{S}/paperB_tail.md").read()+open(f"{S}/paperB_recheck.md").read()
own=open(f"{S}/paperB_mid.md").read()
cl=lambda x:x.replace("|","/").replace("\n"," ").strip()
rw=[]
for f in "ABC":
    for r in csv.DictReader(open(f"{S}/reword_{f}.tsv"),delimiter="\t"): rw.append(r)
ov={"P-034":("yes","AUDITOR, level 2 (`auditB_L2_diff.py`): π0.5 − SmolVLA = −5.0 [−14.7, +5.5] at q .25 (includes 0: 'about equally well') and −13.3 [−24.1, −2.7] at q .50 (paired over the 500 common scenes; independent resampling [−23.6, −2.7]): 'is below' holds. The draft's own evidence (π0.5 interval vs SmolVLA point) is the weaker comparison; print the difference. Fork note: "),
    "P-323":("yes","AUDITOR, level 2: as P-034 (difference −13.3 [−24.1, −2.7] at mid-episode excludes zero). Fork note: ")}
out=["## 6. The 49 re-worded claims\n","Verdicts after my level-2 difference interval for P-034 / P-323. In the CSV, a claim that is only partly supported is `ambiguous`.\n",
     "| id | line | claim | supported | evidence |","|---|---|---|---|---|"]
n={"yes":0,"partly":0,"no":0}
for r in sorted(rw,key=lambda r:int(r["id"][2:5])):
    sup,ev=r["supported"],r["evidence"]
    if r["id"] in ov: sup,pre=ov[r["id"]]; ev=pre+ev
    n[sup]=n.get(sup,0)+1
    out.append(f"| {r['id']} | {cl(r['line'])} | {cl(r['claim'])} | {sup} | {cl(ev)} |")
out.insert(2,f"**{len(rw)} claims: {n['yes']} supported, {n['partly']} partly, {n.get('no',0)} not.**\n")
l2=["## 7. Level 2: own value vs result file vs draft\n",
"Estimators, read in the pipeline scripts and re-implemented, not imported:\n- **Correlation:** pooled within-task pairwise ICC, task rate re-estimated in each resample (`rep_analysis.py` `icc_all`).\n- **Replicate reference:** exact average over m-subsets, same-task AUROC (`rep_analysis.py` `section_A2`).\n- **Matched pairs:** STAC-Single = cumulative temporal chunk error on `chunks_env` (r = replan), running max at call ceil(q·500/replan) − 1, success still running, ties ½ (`rep_features.py` / `ownaudit_extra.py` `feats`, `rep_analysis.py` `build_pairs` / `pair_stats`).\n- **F6:** S2 / S3 / S4 of `perturb/summary.md`. **Campaign 8:** D1–D3 of `perturb_rep/summary.md`.\n- **Spearman:** Fisher-pooled over tasks, weight n − 3 (`rep_pi05_analysis.py` P2).\n- **Reliabilities, corrected correlation, conditional rates, moka-pot split, symmetric gate, paired fixture-shift form:** the definitions in `lead_check_pi0.py`, `pb_pi05_checks.py`, `pb_reps_paired.py`, implemented independently.\n- **Bootstrap:** own RNG, scenes resampled within task, B = 2,000 (1,000 for some AUROCs).\n",
"Every point estimate equals the file at the printed precision. Intervals agree within Monte-Carlo error. The largest deviations:\n- fixture-shift paired form +5.0: own [+1.2, +9.0] vs pb [1.4, 8.6];\n- π0.5 conditional differences: own [−0.5, +17.4] / [+10.5, +43.6] vs [−0.4, +17.9] / [+11.2, +43.9];\n- campaign 8: D1 own upper end 0.550 vs 0.558; difference [−0.074, +0.091] vs [−0.079, 0.095].\n",
"| quantity | own | result file | draft (line) |","|---|---|---|---|"]
for r in csv.DictReader(open(f"{S}/l2_table.tsv"),delimiter="\t"):
    l2.append(f"| {cl(r['quantity'])} | {cl(r['own_value'])} | {cl(r['result_file_value'])} | {cl(r['draft_value'])} ({cl(r['draft_line'])}) |")
for r in csv.DictReader(open(f"{S}/l2_diff.tsv"),delimiter="\t"):
    l2.append(f"| π0.5 − SmolVLA matched pairs, q = {r['q']} (no result file) | {r['diff_pi05_minus_smolvla']} paired {r['paired_CI']}, independent {r['independent_CI']} | — | L128, L806–809 (no interval printed) |")
open(_AUDIT_ROOT + "/results/audit/paperB.md","w").write(head+"\n"+own+"\n"+"\n".join(out)+"\n\n"+"\n".join(l2)+"\n\n"+tail)
print(n)
