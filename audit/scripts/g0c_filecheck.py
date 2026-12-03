"""[exp-G0C] Quick file-by-file check of a rebuilt result directory against the snapshot: byte-identical / differs,
for every non-symlink file (top-level and nested analysis files; input links skipped). Read-only.
  python scripts/g0c_filecheck.py <new_dir> <snapshot_dir> [--show N]"""
import filecmp
import os
import sys
from pathlib import Path

new, old = Path(sys.argv[1]), Path(sys.argv[2])
show = int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 40
same, diff, miss_new, miss_old = [], [], [], []
for d, dirs, files in os.walk(new):            # does not follow linked input entries
    dirs[:] = [x for x in dirs if not (Path(d) / x).is_symlink()]
    for f in files:
        p = Path(d) / f
        if p.is_symlink() or f in ("REBUILT_FROM_VALID.txt", ".g0b_rebuilding", "REBUILD_INCOMPLETE.txt"):
            continue
        rel = p.relative_to(new)
        q = old / rel
        if not q.exists():
            miss_old.append(str(rel)); continue
        eq = filecmp.cmp(p, q, shallow=False)
        if not eq and p.suffix in (".csv", ".md", ".txt", ".tsv"):     # dry-run label on the first line
            a = p.read_bytes()
            if a.lstrip(b"#* ").startswith(b"PARTIAL DATA"):
                eq = a.split(b"\n", 1)[1] == q.read_bytes()
        (same if eq else diff).append(str(rel))
for d, dirs, files in os.walk(old):
    for f in files:
        rel = (Path(d) / f).relative_to(old)
        if not (new / rel).exists() and not (new / rel).is_symlink():
            miss_new.append(str(rel))
print(f"{new}: identical {len(same)}, DIFFER {len(diff)}, only in new {len(miss_old)}, only in snapshot {len(miss_new)}")
for k, v in (("DIFFER", diff), ("only in new", miss_old), ("only in snapshot", miss_new)):
    for x in v[:show]:
        print(f"  {k}: {x}")
