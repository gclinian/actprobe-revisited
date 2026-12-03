"""Check which asset files referenced by the robocasa fork's in-tree XMLs are covered by a list of zip members.
usage: python -I wm_cp_check_asset_coverage.py FORK_ASSETS_DIR ZIPLIST.tsv [ZIPLIST.tsv ...]
Zip members are interpreted relative to FORK_ASSETS_DIR (the zips extract into models/assets/<pack>/...)."""
import os, re, sys
from collections import Counter
root = sys.argv[1]
members = set()
for zl in sys.argv[2:]:
    pack_parent = {"objaverse": "objects/", "aigen_objs": "objects/"}
    base = os.path.basename(zl)
    prefix = next((v for k, v in pack_parent.items() if k in base), "")
    for line in open(zl):
        members.add(prefix + line.split("\t")[0])
ref_re = re.compile(r'file="([^"]+)"')
tot = Counter(); cov = Counter(); intree = Counter(); missing_examples = {}
for d, _, fs in os.walk(os.path.join(root, "fixtures")):
    for f in fs:
        if not f.endswith(".xml"): continue
        p = os.path.join(d, f); rel_dir = os.path.relpath(d, root)
        top = "/".join(rel_dir.split("/")[:2])
        for ref in ref_re.findall(open(p).read()):
            r = os.path.normpath(os.path.join(rel_dir, ref))
            tot[top] += 1
            if os.path.exists(os.path.join(root, r)): intree[top] += 1
            elif r in members: cov[top] += 1
            else: missing_examples.setdefault(top, r)
print(f"{'fixture group':40s} refs  in-tree  in-zips  missing  example-missing")
for k in sorted(tot):
    m = tot[k] - intree[k] - cov[k]
    print(f"{k:40s} {tot[k]:5d} {intree[k]:7d} {cov[k]:8d} {m:8d}  {missing_examples.get(k, '')}")
print("TOTAL", sum(tot.values()), "in-tree", sum(intree.values()), "in-zips", sum(cov.values()),
      "missing", sum(tot.values()) - sum(intree.values()) - sum(cov.values()))
