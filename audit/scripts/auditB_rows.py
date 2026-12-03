"""[exp-AuditB] Map the 399 patch-list rows (scratch/pb/rows.json, = drafts_patchlist_B.md) to lines of the CURRENT
paper/B/draft.md. Output scratch/auditB/rows.tsv. Read-only on everything else."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for k in ["OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[k]="1"
os.environ["CUDA_VISIBLE_DEVICES"]=""
import json, re, csv
RUN=_AUDIT_ROOT
rows=json.load(open(f"{RUN}/scratch/pb/rows.json"))
draft=open(f"{RUN}/paper/B/draft.md").read()
lines=draft.split("\n")
# flat text with char->line map
flat=[];cmap=[]
for i,l in enumerate(lines):
    for ch in l+" ":
        flat.append(ch);cmap.append(i+1)
flat="".join(flat)
def norm(s): return re.sub(r"\s+"," ",s.replace("⏎"," ")).strip()
# normalised flat text with map
nf=[];nm=[];prev_sp=False
for ch,ln in zip(flat,cmap):
    if ch.isspace():
        if prev_sp: continue
        nf.append(" ");nm.append(ln);prev_sp=True
    else:
        nf.append(ch);nm.append(ln);prev_sp=False
nf="".join(nf)
out=[]
for i,r in enumerate(rows):
    new=norm(r["new"]); hits=[m.start() for m in re.finditer(re.escape(new),nf)] if new else []
    if hits:
        locs=[f"{nm[h]}-{nm[h+len(new)-1]}" if nm[h]!=nm[h+len(new)-1] else str(nm[h]) for h in hits]
    else: locs=[]
    out.append(dict(id=f"P-{i+1:03d}",oldline=r["line"],curline=";".join(locs) if locs else "NOT-FOUND",nhits=len(hits),
        status=r["status"],stage=r["stage"],changed=r["changed"],src=norm(r["src"]),old=norm(r["old"]),new=new,reword=norm(str(r.get("reword",""))),note=norm(str(r.get("note","")))))
with open(f"{RUN}/scratch/auditB/rows.tsv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=list(out[0]),delimiter="\t");w.writeheader();w.writerows(out)
from collections import Counter
print(Counter(o["status"] for o in out)); print("not found",sum(o["curline"]=="NOT-FOUND" for o in out),"multi",sum(o["nhits"]>1 for o in out))
for o in out:
    if o["curline"]=="NOT-FOUND": print(o["id"],o["oldline"],o["status"],o["new"][:150])
