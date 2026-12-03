"""Prints the files inside the git-ignored directories results/ and scratch/ that the local repository tracks
anyway ("small result tables" and text). Used by scripts/git_checkpoint.sh (git add -f).

results/ : every *.md; *.csv, *.tsv, *.json, *.txt up to two directory levels below results/; at most 1 MB each;
           nothing inside per-run trees (runs, derived, smoke_runs, smoke_interim_runs, episodes, jobs, valid, official)
scratch/ : *.md, *.py, *.sh, *.txt, *.diff of at most 1 MB, nothing inside a directory named out
Symbolic links are skipped.
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os

R = _AUDIT_ROOT
MAX = 1_000_000
SKIP_RESULTS = {"runs", "derived", "smoke_runs", "smoke_interim_runs", "episodes", "jobs", "valid", "official"}


def walk(root, skip, ok):
    for dp, dn, fn in os.walk(os.path.join(R, root)):
        dn[:] = sorted(d for d in dn if d not in skip and not os.path.islink(os.path.join(dp, d)))
        rel = os.path.relpath(dp, R)
        depth = len(rel.split(os.sep))
        for f in sorted(fn):
            p = os.path.join(dp, f)
            if os.path.islink(p):
                continue
            try:
                size = os.lstat(p).st_size
            except OSError:
                continue
            if size <= MAX and ok(os.path.splitext(f)[1].lower(), depth):
                print(os.path.join(rel, f))


walk("results", SKIP_RESULTS, lambda e, depth: e == ".md" or (e in (".csv", ".tsv", ".json", ".txt") and depth <= 3))
walk("scratch", {"out"}, lambda e, depth: e in (".md", ".py", ".sh", ".txt", ".diff"))
