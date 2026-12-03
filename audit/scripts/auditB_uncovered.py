"""[exp-AuditB] Task 2: numbers in paper/B/draft.md not covered by any patch-list row ('new' text spans).
Writes scratch/auditB/uncovered_all.tsv and a random sample (seed 20261121) scratch/auditB/uncovered_sample.tsv."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for k in ["OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[k]="1"
os.environ["CUDA_VISIBLE_DEVICES"]=""
import json,re,csv,random
RUN=_AUDIT_ROOT
rows=json.load(open(f"{RUN}/scratch/pb/rows.json"))
lines=open(f"{RUN}/paper/B/draft.md").read().split("\n")
nf=[];nm=[];nc=[];prev=False
for i,l in enumerate(lines):
    for j,ch in enumerate(l+" "):
        if ch.isspace():
            if prev: continue
            nf.append(" ");nm.append(i+1);nc.append(j);prev=True
        else: nf.append(ch);nm.append(i+1);nc.append(j);prev=False
nf="".join(nf)
cov=[False]*len(nf)
def norm(s): return re.sub(r"\s+"," ",s.replace("⏎"," ")).strip()
for r in rows:
    new=norm(r["new"])
    if not new: continue
    for m in re.finditer(re.escape(new),nf):
        for k in range(m.start(),m.end()): cov[k]=True
NUM=re.compile(r"(?<![\w.])[−+-]?\d+(?:,\d{3})*(?:\.\d+)?(?:\s?%)?")
out=[]
ref_start=next(i for i,l in enumerate(lines) if l.startswith("## References"))+1
for m in NUM.finditer(nf):
    ln=nm[m.start()]
    if ln>=ref_start: continue
    if ln<=36: continue   # status blocks (editorial, not results)
    tok=m.group().strip()
    ctx=nf[max(0,m.start()-40):m.end()+25]
    pre=nf[max(0,m.start()-12):m.start()]
    # skip structural numerals
    if re.search(r"(Section|Sections|Table|Tables|Fig\.|Figs\.|round|rounds|campaign|campaigns|stage|Q|item|items|C|§|Paper A, Section|Paper A, Sections|S-[A-G]|B|A)\s?$",pre): continue
    if re.search(r"\d{4}\.\d{4,5}",nf[max(0,m.start()-6):m.end()+6]): continue  # arXiv id
    if re.fullmatch(r"20\d\d",tok.replace(",","")) : continue
    if re.search(r"`[^`]*$",nf[max(0,m.start()-60):m.start()]) and "`" in nf[m.end():m.end()+60]: continue  # inside code path
    if re.search(r"^\s?(–|-)\s?(\d)",nf[m.end():m.end()+3]) and pre.endswith("Sections "): continue
    out.append(dict(line=ln,tok=tok,covered=all(cov[m.start():m.end()]),ctx=ctx.replace("\t"," ")))
unc=[o for o in out if not o["covered"]]
with open(f"{RUN}/scratch/auditB/uncovered_all.tsv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=["line","tok","covered","ctx"],delimiter="\t");w.writeheader();w.writerows(unc)
print("numeric tokens",len(out),"covered",len(out)-len(unc),"uncovered",len(unc))
# (no sampling: all result-bearing uncovered numbers were checked, see scripts/auditB_own_rows.py)
