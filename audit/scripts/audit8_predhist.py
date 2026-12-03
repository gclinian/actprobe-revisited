"""[exp-Audit8] For each audited predictions.tsv row: compare every column of the current row with the row in the first
commit that contains it, and list every commit in which the prediction column changed (git show <c>:predictions.tsv).
Read-only (git plumbing only)."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import subprocess

R = _AUDIT_ROOT
IDS = ["DR-R1", "Q46", "DR-A1", "Q48", "Q49", "Q50", "Q50b", "DR-B1", "Q51"]


def git(*a):
    return subprocess.run(["git", "-C", R, *a], capture_output=True, text=True).stdout


def rows(text):
    out = {}
    lines = text.split("\n")
    head = lines[0].split("\t")
    for l in lines[1:]:
        f = l.split("\t")
        if f and f[0] in IDS:
            out[f[0]] = dict(zip(head, f))
    return out


commits = git("log", "--reverse", "--format=%h %ci", "--", "predictions.tsv").strip().split("\n")
cur = rows(open(f"{R}/predictions.tsv").read())
first, last_pred, changes = {}, {}, {i: [] for i in IDS}
for c in commits:
    h = c.split()[0]
    rs = rows(git("show", f"{h}:predictions.tsv"))
    for i, r in rs.items():
        if i not in first:
            first[i] = (c, r)
            last_pred[i] = r.get("prediction")
        elif r.get("prediction") != last_pred[i]:
            changes[i].append(c)
            last_pred[i] = r.get("prediction")
for i in IDS:
    c, r = first[i]
    same = {k: (cur[i].get(k) == r.get(k)) for k in ("hypothesis", "prediction", "planned_analysis", "date", "commit")}
    print(f"{i}: first commit {c}; byte-identical to first version: {same}; prediction-column changes after it: {changes[i]}")
    if not same["planned_analysis"]:
        print("   planned_analysis first:", r.get("planned_analysis")[:400])
        print("   planned_analysis now  :", cur[i].get("planned_analysis")[:400])
