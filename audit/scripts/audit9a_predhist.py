"""[exp-Audit9a] Prediction-column history: for each id, compare id/date/commit/hypothesis/prediction/planned_analysis
at the first commit containing the row with HEAD (byte-identical?); list every commit that changed outcome/verdict."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import csv, io, subprocess, sys
RUN = _AUDIT_ROOT
IDS = sys.argv[1:] or ["Q52", "DR-B2", "Q53", "Q54", "Q55", "Q25", "Q47"]
def rows_at(c):
    t = subprocess.run(["git", "show", f"{c}:predictions.tsv"], cwd=RUN, capture_output=True, text=True).stdout
    R = list(csv.reader(io.StringIO(t), delimiter="\t"))
    return {r[0]: dict(zip(R[0], r)) for r in R[1:] if r}
commits = subprocess.run(["git", "log", "--reverse", "--format=%h %ad", "--date=iso", "--", "predictions.tsv"], cwd=RUN,
                         capture_output=True, text=True).stdout.split("\n")
commits = [c.split(" ", 1) for c in commits if c]
head = rows_at("HEAD")
for i in IDS:
    first, prev = None, None
    for c, d in commits:
        r = rows_at(c).get(i)
        if r is None:
            continue
        if first is None:
            first = (c, d, r)
            print(f"{i}: first commit {c} {d}")
        if prev is not None:
            ch = [k for k in r if r.get(k) != prev.get(k)]
            if ch:
                print(f"   {c} {d} changed: {ch}")
        prev = r
    c, d, r0 = first
    for k in ("id", "date", "commit", "hypothesis", "prediction", "planned_analysis"):
        print(f"   {k}: identical to first commit: {r0[k] == head[i][k]}")
