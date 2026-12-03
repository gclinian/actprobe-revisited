"""[exp-Audit6] History of the prediction columns of Q26, Q27, G2, G3, G4 in predictions.tsv over every commit, and of the
registration text in rounds/06/REPORT.md section 2 -> scratch/audit6/predhist.txt. Read-only (git show)."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import subprocess
from pathlib import Path

RUN = Path(_AUDIT_ROOT)
OUT = RUN / "scratch/audit6/predhist.txt"
ROWS = ["Q26", "Q27", "G2", "G3", "G4"]
COLS = ["id", "date", "commit", "hypothesis", "prediction", "planned_analysis", "outcome", "verdict"]


def git(*a):
    return subprocess.run(["git", "-C", str(RUN), *a], capture_output=True, text=True, check=True).stdout


commits = git("log", "--reverse", "--format=%H %ci", "--", "predictions.tsv").strip().splitlines()
lines = [f"commits touching predictions.tsv: {len(commits)}"]
first, last = {}, {}
changes = {r: [] for r in ROWS}
for c in commits:
    h, ts = c.split(" ", 1)
    txt = git("show", f"{h}:predictions.tsv")
    rows = {}
    for ln in txt.splitlines():
        f = ln.split("\t")
        if f and f[0] in ROWS:
            rows[f[0]] = f + [""] * (len(COLS) - len(f))
    for r, f in rows.items():
        if r not in first:
            first[r] = (h[:7], ts, f)
            lines.append(f"{r}: first committed {h[:7]} {ts}")
        else:
            prev = last[r][2]
            for i, col in enumerate(COLS):
                if prev[i] != f[i]:
                    changes[r].append((h[:7], ts, col))
        last[r] = (h[:7], ts, f)
for r in ROWS:
    lines.append(f"{r}: column changes after the first commit: " + (", ".join(f"{col} @ {h} {ts}" for h, ts, col in changes[r]) or "none"))
    for col in ("hypothesis", "prediction", "planned_analysis"):
        same = first[r][2][COLS.index(col)] == last[r][2][COLS.index(col)]
        lines.append(f"  {col}: HEAD byte-identical to first commit: {same}")
    lines.append(f"  date / commit columns at HEAD: {last[r][2][1]} / {last[r][2][2]}")
# rounds/06 section 2 history
rc = git("log", "--reverse", "--format=%H %ci", "--", "rounds/06/REPORT.md").strip().splitlines()
lines.append(f"\ncommits touching rounds/06/REPORT.md: {len(rc)}; first {rc[0] if rc else None}")
sec = []
for c in rc:
    h, ts = c.split(" ", 1)
    t = git("show", f"{h}:rounds/06/REPORT.md")
    a = t.find("## 2. Predictions")
    b = t.find("## 3.", a)
    sec.append((h[:7], ts, t[a:b]))
lines.append("section 2 identical in every commit: " + str(len({s for _, _, s in sec}) == 1))
lines.append(f"section 2 header line: {sec[0][2].splitlines()[0] if sec else ''}")
j = git("show", "b9509c6:JOURNAL.md")
lines.append("first commit b9509c6 JOURNAL contains the '10:15 **Round 6 planned**' entry: " +
             str("10:15 **Round 6 planned**" in j))
lines.append("repository first commit: " + git("log", "--reverse", "--format=%h %ci %s").splitlines()[0])
OUT.write_text("\n".join(lines) + "\n")
print("\n".join(lines))
