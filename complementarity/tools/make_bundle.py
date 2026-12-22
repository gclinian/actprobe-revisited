#!/usr/bin/env python3
"""Submission bundle: one zip with the report, the poster and what is needed to rebuild them.

    python3 complementarity/tools/make_bundle.py [--out DIR] [--name NAME] [--allow-dirty] [--force]

Writes DIR/NAME.zip (default DIR: complementarity/local/bundle, which is not tracked; default NAME:
actprobe_submission) and prints what went in. Paths inside the zip are the repository paths under one top folder, so
relative links between the documents keep working after extraction.

What goes in
  1. the fixed list ROOTS below (report sources and PDF, poster sources/PDF/PPTX/previews, the two Chinese drafts, the
     status file, the plan, the write-ups, ledgers and audit notes of this round, the experiment code, and the result
     folder complementarity/results/gf_learning_v1 without the byte parts of the two large files);
  2. every tracked file that a Markdown file of step 1 links to (one hop), so that those links resolve.
Only files tracked by git are taken, so nothing local or ignored can get in. A linked file larger than LIMIT bytes is
left out and listed. Links of the step-1 files that still do not resolve inside the bundle are listed in
BUNDLE_CONTENTS.txt. The files added in step 2 are there as link targets only: their own links are not followed.

The working tree must have no uncommitted change to a tracked file (so that the zip is what the named commit holds);
otherwise the script stops with return code 2, unless --allow-dirty is given, in which case the listing says so.
Return code 1: an entry of ROOTS matched no file, or a document links to a path that does not exist; in that case no
zip is written (an existing one is left as it is) unless --force is given. An optional entry that matches nothing
(the export of the PowerPoint poster) is only reported: such files get in once they are committed.

Python standard library only. For a clean tree the zip is deterministic for a given commit (sorted entries, entry time
= commit time).
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys
import urllib.parse
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TOP = "actprobe-revisited"
LIMIT = 3_000_000
# An entry ending in "/" is a folder, one ending in "*" is a name prefix, any other is one exact file.
ROOTS = [
    "README.md",
    "docs/report.pdf",
    "docs/report/",
    "docs/poster.pdf",
    "docs/poster.pptx",
    "docs/poster_preview*",                 # full-page preview and enlarged previews of the LaTeX poster
    "docs/poster_from_pptx*",               # export of the PowerPoint poster and its previews, if they exist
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
    "docs/experiments/05_audit/gfl_*",
    "docs/experiments/05_audit/rq4_*",
    "complementarity/README.md",
    "complementarity/results/gf_learning_v1/",
    "complementarity/src/comp/gfl.py",
    "complementarity/scripts/gf_learning*",
    "complementarity/scripts/make_poster.py",
    "complementarity/scripts/rqa_*",
    "complementarity/scripts/rqb_*",
    "complementarity/scripts/rq_report_figs.py",
    "complementarity/tools/gf_learning_*",
    "complementarity/tools/fetch_gf_learning.sh",
    "complementarity/tools/make_bundle.py",
]
OPTIONAL = {"docs/poster_from_pptx*"}       # may match nothing
SKIP = re.compile(r"\.part-[a-z]{2}$")      # byte parts of history.csv.gz and oof_scores.csv.gz
# [text](target) or ![alt](target), target plain or in <...>, optionally followed by a quoted title
LINK = re.compile(r"""!?\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*(<[^>]*>|[^)\s]+)(?:\s+(?:"[^"]*"|'[^']*'))?\s*\)""")
FENCE = re.compile(r"^(```|~~~).*?^\1[^\n]*$", re.S | re.M)
CODE = re.compile(r"`[^`\n]*`")
SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*:", re.I)


def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], check=True, capture_output=True).stdout


def match(root, files):
    if root.endswith("*"):
        return [f for f in files if f.startswith(root[:-1])]
    if root.endswith("/"):
        return [f for f in files if f.startswith(root)]
    return [f for f in files if f == root]


def links_of(rel):
    """Relative link targets of one Markdown file, as repository paths ("." is the repository root)."""
    text = (REPO / rel).read_text(encoding="utf-8")
    text = CODE.sub("", FENCE.sub("", text))
    res = []
    for m in LINK.finditer(text):
        t = m.group(1)
        if t.startswith("<"):
            t = t[1:-1]
        if SCHEME.match(t) or t.startswith("//"):
            continue
        t = urllib.parse.unquote(t.split("#")[0].split("?")[0])
        if not t:
            continue
        res.append(os.path.normpath(os.path.join(os.path.dirname(rel), t)).replace(os.sep, "/"))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(REPO / "complementarity/local/bundle"))
    ap.add_argument("--name", default="actprobe_submission")
    ap.add_argument("--allow-dirty", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    dirty = git("status", "--porcelain", "--untracked-files=no").decode().strip()
    if dirty and not a.allow_dirty:
        print("working tree has uncommitted changes to tracked files; commit them or pass --allow-dirty",
              file=sys.stderr)
        return 2

    files = sorted(p for p in git("ls-files", "-z").decode("utf-8").split("\0") if p)
    gone = [f for f in files if not (REPO / f).is_file()]     # possible only with --allow-dirty
    files = [f for f in files if f not in set(gone)]
    fileset = set(files)
    chosen, empty, absent = set(), [], []
    for r in ROOTS:
        hit = match(r, files)
        if not hit:
            (absent if r in OPTIONAL else empty).append(r)
        chosen.update(f for f in hit if not SKIP.search(f))
    step1 = set(chosen)

    def is_folder(t, among):
        return t == "." or any(f.startswith(t.rstrip("/") + "/") for f in among)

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
            elif is_folder(t, fileset):            # a folder: take its README if it has one
                readme = "README.md" if t == "." else t.rstrip("/") + "/README.md"
                if readme in fileset:
                    chosen.add(readme)
            else:
                dangling.append((rel, t))

    # links of the step-1 documents that do not resolve inside the bundle (file or folder), for the listing
    def inside(t):
        return t in chosen or is_folder(t, chosen)
    unresolved = sorted({(rel, t) for rel in sorted(f for f in step1 if f.endswith(".md"))
                         for t in links_of(rel) if not inside(t)})

    for r in absent:
        print(f"optional entry matched nothing (not committed yet?): {r}")
    for f in gone:
        print(f"tracked but deleted in the working tree, left out: {f}")
    if (dangling or empty) and not a.force:
        for rel, t in sorted(set(dangling)):
            print(f"missing (not tracked, or deleted in the working tree): {rel} -> {t}", file=sys.stderr)
        for r in empty:
            print(f"entry of the fixed list matched nothing: {r}", file=sys.stderr)
        print("no zip written; fix the above or pass --force", file=sys.stderr)
        return 1

    commit = git("rev-parse", "HEAD").decode().strip()
    stamp = tuple(int(x) for x in git("log", "-1", "--format=%cd", "--date=format:%Y %m %d %H %M %S").decode().split())
    lines = ["Submission bundle of the repository actprobe-revisited",
             f"commit: {commit}" + ("  (built with --allow-dirty: the working tree had uncommitted changes to "
                                    "tracked files)" if dirty else ""),
             f"files: {len(chosen)} (fixed list: {len(step1)}; added because a document links to them: "
             f"{len(chosen) - len(step1)})", "",
             "Start with docs/HANDOFF_STATUS.md. Rebuild commands are in its section 7.",
             "Works here: building docs/report/main.tex and docs/poster/poster.tex, and "
             "complementarity/scripts/make_poster.py --tex / --pptx.",
             "Needs the full repository: every --check (make_poster.py reads result tables of earlier rounds; the "
             "*_report_numbers.py scripts also import the number scripts of earlier rounds), the experiment code "
             "(it needs the comp package), and complementarity/tools/gf_learning_bigfiles.sh (it needs a git clone).",
             "Not in the bundle: the byte parts of history.csv.gz and oof_scores.csv.gz.",
             "Files that are here only because a document links to them are link targets: their own links may point "
             "outside the bundle.", ""]
    if absent:
        lines += ["Not in the bundle because no such file is committed: " + ", ".join(absent), ""]
    if gone:
        lines += ["Tracked but deleted in the working tree, left out:"] + [f"  {f}" for f in gone] + [""]
    if dangling or empty:
        lines += ["Built with --force although the fixed list or a link is incomplete:"]
        lines += [f"  link to a missing path: {rel} -> {t}" for rel, t in sorted(set(dangling))]
        lines += [f"  entry matched nothing: {r}" for r in empty] + [""]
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
            zi = zipfile.ZipInfo(f"{TOP}/{arc}", date_time=stamp)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = mode << 16
            zf.writestr(zi, data)
        put("BUNDLE_CONTENTS.txt", listing.encode("utf-8"))
        for f in sorted(chosen):
            p = REPO / f
            put(f, p.read_bytes(), 0o755 if os.access(p, os.X_OK) else 0o644)

    print(f"wrote {z.relative_to(REPO) if z.is_relative_to(REPO) else z}: {z.stat().st_size:,} bytes, "
          f"{len(chosen)} files (commit {commit[:7]}{', dirty' if dirty else ''})")
    print(f"left out as large: {len({t for _, t in too_big})}; links of the main documents not resolving inside the "
          f"bundle: {len(unresolved)}; links to paths that do not exist in the repository: {len(set(dangling))}; "
          f"entries of the fixed list that matched nothing: {len(empty)}")
    for rel, t in sorted(set(dangling)):
        print(f"  missing (not tracked, or deleted in the working tree): {rel} -> {t}")
    for r in empty:
        print(f"  matched nothing: {r}")
    return 1 if (dangling or empty) else 0


if __name__ == "__main__":
    sys.exit(main())
