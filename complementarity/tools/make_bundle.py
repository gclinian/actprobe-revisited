#!/usr/bin/env python3
"""Submission bundle: one zip with the report, the poster and what is needed to rebuild and to check them.

    python3 complementarity/tools/make_bundle.py [--out DIR] [--name NAME]

Writes DIR/NAME.zip (default DIR: complementarity/local/bundle, which is not tracked; default NAME:
actprobe_submission) and prints what went in. Paths inside the zip are the repository paths under one top folder, so
relative links between the documents keep working after extraction.

What goes in
  1. the fixed list ROOTS below (report sources and PDF, poster sources/PDF/PPTX, the two Chinese drafts, the status
     file, the plan, the write-ups, ledgers and audit notes of this round, the experiment code, and the result folder
     complementarity/results/gf_learning_v1 without the byte parts of the two large files);
  2. every tracked file that a Markdown file of step 1 links to (one hop), so that those links resolve.
Only files tracked by git are taken, so nothing local or ignored can get in. A linked file larger than LIMIT bytes is
left out and listed. Links of the step-1 files that still do not resolve inside the bundle are listed in
BUNDLE_CONTENTS.txt. The files added in step 2 are there as link targets only: their own links are not followed.

Python standard library only; the zip is deterministic for a given commit (sorted entries, fixed time stamp).
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TOP = "actprobe-revisited"
LIMIT = 3_000_000
ROOTS = [
    "README.md",
    "docs/report.pdf",
    "docs/report/",
    "docs/poster.pdf",
    "docs/poster.pptx",
    "docs/poster_from_pptx.pdf",          # taken only if it exists
    "docs/poster_preview.png",
    "docs/poster/",
    "docs/研究報告整理.md",
    "docs/研究報告整理_更新版.md",
    "docs/stac_time_curve.png",
    "docs/HANDOFF_STATUS.md",
    "docs/plan/PLAN_GF_LEARNING.md",
    "docs/progress/STATUS.md",
    "docs/archive/",
    "docs/experiments/README.md",
    "docs/experiments/14_gf_learning/",
    "docs/experiments/15_four_questions/",
    "docs/experiments/05_audit/gfl_",      # prefix
    "docs/experiments/05_audit/rq4_",      # prefix
    "complementarity/README.md",
    "complementarity/results/gf_learning_v1/",
    "complementarity/src/comp/gfl.py",
    "complementarity/scripts/gf_learning",  # prefix
    "complementarity/scripts/make_poster.py",
    "complementarity/scripts/rqa_",         # prefix
    "complementarity/scripts/rqb_",         # prefix
    "complementarity/scripts/rq_report_figs.py",
    "complementarity/tools/gf_learning_",   # prefix
    "complementarity/tools/fetch_gf_learning.sh",
    "complementarity/tools/make_bundle.py",
]
SKIP = re.compile(r"\.part-[a-z]{2}$")     # byte parts of history.csv.gz and oof_scores.csv.gz
LINK = re.compile(r"\]\(([^)\s]+)\)")


def tracked():
    out = subprocess.run(["git", "-C", str(REPO), "ls-files", "-z"], check=True, capture_output=True).stdout
    return sorted(p for p in out.decode("utf-8").split("\0") if p)


def links_of(rel):
    """Relative link targets of one Markdown file, as repository paths (existing or not)."""
    text = (REPO / rel).read_text(encoding="utf-8")
    res = []
    for m in LINK.finditer(text):
        t = m.group(1).split("#")[0]
        if not t or re.match(r"^[a-z][a-z0-9+.-]*:", t):
            continue
        res.append(os.path.normpath(os.path.join(os.path.dirname(rel), t)).replace(os.sep, "/"))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(REPO / "complementarity/local/bundle"))
    ap.add_argument("--name", default="actprobe_submission")
    a = ap.parse_args()

    files = tracked()
    fileset = set(files)
    chosen = set()
    for r in ROOTS:
        hit = [f for f in files if f == r or f.startswith(r)]
        chosen.update(f for f in hit if not SKIP.search(f))
    step1 = set(chosen)

    too_big, dangling = [], []
    for rel in sorted(f for f in step1 if f.endswith(".md")):
        for t in links_of(rel):
            if t in chosen:
                continue
            if t in fileset:                       # a tracked file: take it unless it is large or a byte part
                if SKIP.search(t) or (REPO / t).stat().st_size > LIMIT:
                    too_big.append((rel, t))
                else:
                    chosen.add(t)
            elif any(f.startswith(t.rstrip("/") + "/") for f in fileset):   # a folder: take its README if any
                readme = t.rstrip("/") + "/README.md"
                if readme in fileset:
                    chosen.add(readme)
            else:
                dangling.append((rel, t))

    # links of the step-1 documents that do not resolve inside the bundle (file or folder), for the listing
    def inside(t):
        return t in chosen or any(f.startswith(t.rstrip("/") + "/") for f in chosen)
    unresolved = sorted({(rel, t) for rel in sorted(f for f in step1 if f.endswith(".md"))
                         for t in links_of(rel) if not inside(t)})

    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], check=True,
                            capture_output=True).stdout.decode().strip()
    dirty = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--untracked-files=no"], check=True,
                           capture_output=True).stdout.decode().strip()
    lines = ["Submission bundle of the repository actprobe-revisited",
             f"commit: {commit}" + ("  (working tree had uncommitted changes to tracked files)" if dirty else ""),
             f"files: {len(chosen)} (fixed list: {len(step1)}; added because a document links to them: "
             f"{len(chosen) - len(step1)})", "",
             "Start with docs/HANDOFF_STATUS.md. Rebuild commands are in its section 7.",
             "Not in the bundle: the byte parts of history.csv.gz and oof_scores.csv.gz (join them in the repository "
             "with complementarity/tools/gf_learning_bigfiles.sh), and the result tables of the earlier rounds that "
             "the number checks (--check) read; run those checks in the repository.",
             "Files that are here only because a document links to them are link targets: their own links may point "
             "outside the bundle.", ""]
    if too_big:
        lines += ["Linked but left out (large file or byte part):"] + [f"  {t}" for t in sorted({t for _, t in too_big})] + [""]
    if unresolved:
        lines += [f"Links of the main documents that do not resolve inside the bundle ({len(unresolved)}; they resolve "
                  "in the repository):"]
        lines += [f"  {rel} -> {t}" for rel, t in unresolved] + [""]
    lines += ["sha256  size  path"]
    for f in sorted(chosen):
        b = (REPO / f).read_bytes()
        lines.append(f"{hashlib.sha256(b).hexdigest()}  {len(b):>9}  {f}")
    listing = "\n".join(lines) + "\n"

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    z = out / f"{a.name}.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        def put(arc, data, mode=0o644):
            zi = zipfile.ZipInfo(f"{TOP}/{arc}", date_time=(2026, 12, 22, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = mode << 16
            zf.writestr(zi, data)
        put("BUNDLE_CONTENTS.txt", listing.encode("utf-8"))
        for f in sorted(chosen):
            p = REPO / f
            put(f, p.read_bytes(), 0o755 if os.access(p, os.X_OK) else 0o644)

    print(f"wrote {z.relative_to(REPO) if z.is_relative_to(REPO) else z}: {z.stat().st_size:,} bytes, "
          f"{len(chosen)} files (commit {commit[:7]}{', dirty' if dirty else ''})")
    print(f"left out as large: {len({t for _, t in too_big})}; links of the main documents not resolving inside the bundle: {len(unresolved)}; "
          f"links to paths that do not exist in the repository: {len(set(dangling))}")
    for rel, t in sorted(set(dangling)):
        print(f"  missing in the repository: {rel} -> {t}")
    return 1 if dangling else 0


if __name__ == "__main__":
    sys.exit(main())
