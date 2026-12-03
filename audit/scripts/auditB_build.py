"""[exp-AuditB] Assemble results/audit/paperB.csv from the chunk files (scratch/auditB/l1_A.csv, l1_B.csv, l1_C.csv),
my own rows (own_rows.csv), the level-2 table (l2_table.tsv -> rows L2-xx) and the pending check (pending_check.tsv
-> rows PM-xx); print totals per part and status."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import csv, collections, os
RUN=_AUDIT_ROOT; S=f"{RUN}/scratch/auditB"
C=["id","document","location","quoted","source_file","source_locator","rederived","match","note","level","part"]
rows=[]
for f in ["l1_A_final.csv","l1_B_final.csv","l1_C_final.csv","own_rows.csv","l2_rows.csv","pm_rows.csv","recheck_rows.csv"]:
    p=f"{S}/{f}"
    if not os.path.exists(p): print("MISSING",f); continue
    for r in csv.DictReader(open(p)):
        rows.append({k:(r.get(k) or "").strip() for k in C})
V={"match","wrong","off-by-one-last-digit","ambiguous","no-source","not-checked"}
bad=[r for r in rows if r["match"] not in V]
for r in bad: print("BAD STATUS",r["id"],r["match"])
with open(f"{RUN}/results/audit/paperB.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=C); w.writeheader(); w.writerows(rows)
t=collections.defaultdict(collections.Counter)
for r in rows: t[r["part"]][r["match"]]+=1
order=["match","wrong","off-by-one-last-digit","ambiguous","no-source","not-checked"]
print("| part | rows | "+" | ".join(order)+" |"); print("|"+"---|"*(len(order)+2))
tot=collections.Counter()
for p in t:
    tot.update(t[p]); print(f"| {p} | {sum(t[p].values())} | "+" | ".join(str(t[p][o]) for o in order)+" |")
print(f"| **all** | **{sum(tot.values())}** | "+" | ".join(f"**{tot[o]}**" for o in order)+" |")
print("level 2 rows:",sum(r['level']=='2' for r in rows))
