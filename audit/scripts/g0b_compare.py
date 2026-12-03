"""[exp-G0B] Compare the table-like files of a rebuilt result directory with its snapshot.

  python scripts/g0b_compare.py <dir_after> <dir_before> [--md] [--max-list 40] [--csv OUT.csv] [--tol 0]

For every csv / tsv / json / md file present on both sides (recursively; symlinked entries and bulky per-run /
cache trees are skipped): the numeric cells that differ (file, row label, column label, before, after, difference),
a per-file summary (cells compared, cells different, largest absolute difference) and a per-directory summary.
Row order does not matter: csv rows are matched on their non-numeric columns (key), json leaves on their path (lists
of records on a 'key'/'name'/'id' field when present), md tables on (section heading, table number, row label =
the non-numeric cells of the row). A cell of an md table can hold several numbers ("60.5 [55.1, 66.0]"): they are
compared one by one (column label suffixed #1, #2 ...). Interval statements (md cells "[lo, hi]", csv column pairs
X_lo / X_hi) are listed with both intervals, flagged when they move between excluding and including zero (rule DR1
of predictions.tsv). Files present on one side only are listed. Dry-run labels (PARTIAL DATA) are skipped.
Exit code 0 (also when there are differences).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

SKIP_DIRS = {"runs", "derived", "smoke_runs", "smoke_interim_runs", "feat_cache", "cache", "episodes", "labels",
             "contact_sheets", "contact_sheets_v2", "contact_sheets_v3", "contact_sheets_v3_moved", "fig",
             "replay_v1", "replay_v2", "replay_v3", "timeline_v1", "timeline_v2", "timeline_v3", "dataset_v1",
             "jobs", "preds", "snapshots", "train", "folds", "baselines", "__pycache__"}
EXT = {".csv", ".tsv", ".json", ".md"}
MAXB = 30_000_000
IV = re.compile(r"[\[(]\s*([-+\u2212]?\d+(?:\.\d+)?)\s*[,;…]\s*([-+\u2212]?\d+(?:\.\d+)?)\s*[\])]")
INTERVALS = {}     # (file path, row, column) -> (lo, hi, cell text) of md cells holding an interval "[lo, hi]"
NUM = re.compile(r"[-+−]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?")


def fnum(x):
    if x is None or isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        return float(x)
    s = str(x).strip().replace("−", "-")
    if s == "":
        return None
    try:
        return float(s)
    except ValueError:
        return None


def files(root: Path):
    out = {}
    if root.is_file():
        return {root.name: root}
    for dp, dn, fn in os.walk(root):
        dn[:] = sorted(d for d in dn if d not in SKIP_DIRS and not os.path.islink(os.path.join(dp, d)))
        for f in fn:
            p = Path(dp) / f
            if p.suffix.lower() in EXT and not p.is_symlink():
                try:
                    if p.stat().st_size <= MAXB:
                        out[str(p.relative_to(root))] = p
                except OSError:
                    pass
    return out


# ------------------------------------------------------------------------------------------------- readers
def cells_csv(p: Path):
    delim = "\t" if p.suffix.lower() == ".tsv" else ","
    with open(p, newline="") as f:
        rows = list(csv.reader(f, delimiter=delim))
    if rows and rows[0] and rows[0][0].lstrip("# ").startswith("PARTIAL"):
        rows = rows[1:]                                  # dry-run label line (scripts/g0b_valid.py dry-label)
    if not rows:
        return {}
    hdr, body = rows[0], rows[1:]
    ncol = len(hdr)
    numeric_col = []
    for j in range(ncol):
        vals = [r[j] for r in body if j < len(r) and r[j].strip() != ""]
        numeric_col.append(bool(vals) and all(fnum(v) is not None for v in vals))
    keycols = [j for j in range(ncol) if not numeric_col[j]]
    out, seen = {}, Counter()
    for i, r in enumerate(body):
        r = r + [""] * (ncol - len(r))
        key = " | ".join(f"{hdr[j]}={r[j]}" for j in keycols) if keycols else f"row {i + 1}"
        seen[key] += 1
        if seen[key] > 1:
            key += f" #{seen[key]}"
        for j in range(ncol):
            if numeric_col[j]:
                out[(key, hdr[j])] = fnum(r[j])
        idx = {h: j for j, h in enumerate(hdr)}
        for h, j in idx.items():
            if h.endswith("_lo") or h == "lo":
                base = h[:-3] if h != "lo" else ""
                hh = (base + "_hi") if base else "hi"
                if hh in idx and fnum(r[j]) is not None and fnum(r[idx[hh]]) is not None:
                    INTERVALS[(str(p), key, base or "(interval)")] = (fnum(r[j]), fnum(r[idx[hh]]),
                                                                      f"[{r[j]}, {r[idx[hh]]}]")
    return out


def _flat(x, path, out):
    if isinstance(x, dict):
        for k, v in x.items():
            _flat(v, f"{path}.{k}" if path else str(k), out)
    elif isinstance(x, list):
        keyf = None
        if x and all(isinstance(e, dict) for e in x):
            for cand in ("key", "name", "id", "setting", "stat", "row"):
                if all(cand in e for e in x) and len({json.dumps(e[cand]) for e in x}) == len(x):
                    keyf = cand
                    break
        for i, e in enumerate(x):
            lab = f"{keyf}={e[keyf]}" if keyf else str(i)
            _flat(e, f"{path}[{lab}]", out)
    else:
        v = fnum(x)
        if v is not None:
            out[path] = v


def cells_json(p: Path):
    try:
        j = json.loads(p.read_text())
    except Exception:
        # json lines
        j = []
        for line in p.read_text().splitlines():
            try:
                j.append(json.loads(line))
            except Exception:
                pass
    if isinstance(j, dict) and "_PARTIAL_DATA" in j:     # dry-run label
        j = j["_wrapped"] if "_wrapped" in j else {k: v for k, v in j.items() if k != "_PARTIAL_DATA"}
    flat = {}
    _flat(j, "", flat)
    out = {}
    for k, v in flat.items():
        row, _, col = k.rpartition(".")
        out[(row or "(top)", col)] = v
    return out


def cells_md(p: Path):
    out, seen = {}, Counter()
    head, tno, hdr = "(top)", 0, None
    lines = p.read_text(errors="ignore").splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("#"):
            head = ln.lstrip("#").strip()[:80]
            tno = 0
        if ln.strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
            tno += 1
            hdr = [c.strip() for c in ln.strip().strip("|").split("|")]
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                cs = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                lab = " | ".join(c for c in cs if not NUM.search(c.replace("`", ""))) or cs[0]
                key = f"{head} / table {tno} / {lab}"
                seen[key] += 1
                if seen[key] > 1:
                    key += f" #{seen[key]}"
                for j, c in enumerate(cs):
                    colname0 = hdr[j] if j < len(hdr) else f"col{j + 1}"
                    iv = IV.search(c)
                    if iv:
                        INTERVALS[(str(p), key, colname0)] = (float(iv.group(1).replace("\u2212", "-")),
                                                             float(iv.group(2).replace("\u2212", "-")), c)
                    nums = NUM.findall(c.replace(",", "") if re.fullmatch(r"[\d,]+", c.strip()) else c)
                    colname = hdr[j] if j < len(hdr) else f"col{j + 1}"
                    for m, x in enumerate(nums):
                        out[(key, colname + (f" #{m + 1}" if len(nums) > 1 else ""))] = float(x.replace("−", "-"))
                i += 1
            continue
        i += 1
    return out


def cells(p: Path):
    e = p.suffix.lower()
    try:
        if e in (".csv", ".tsv"):
            return cells_csv(p)
        if e == ".json":
            return cells_json(p)
        if e == ".md":
            return cells_md(p)
    except Exception as ex:
        return {("(unreadable)", str(ex)[:80]): None}
    return {}


def same(a, b, tol):
    if a is None or b is None:
        return a is None and b is None
    if a == b or (math.isnan(a) and math.isnan(b)):
        return True
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def compare(after: Path, before: Path, tol=0.0):
    fa, fb = files(after), files(before)
    both = sorted(set(fa) & set(fb))
    res = dict(after=str(after), before=str(before), only_after=sorted(set(fa) - set(fb)),
               only_before=sorted(set(fb) - set(fa)), files=[], diffs=[], intervals=[])
    for rel in both:
        ca, cb = cells(fa[rel]), cells(fb[rel])
        keys = set(ca) & set(cb)
        nd, mx = 0, 0.0
        for k in sorted(keys, key=str):
            a, b = ca[k], cb[k]
            if not same(a, b, tol):
                nd += 1
                d = (a - b) if (a is not None and b is not None) else None
                if d is not None and not math.isnan(d):
                    mx = max(mx, abs(d))
                res["diffs"].append(dict(file=rel, row=k[0], col=k[1], before=b, after=a, diff=d))
        ia = {k[1:]: v for k, v in INTERVALS.items() if k[0] == str(fa[rel])}
        ib = {k[1:]: v for k, v in INTERVALS.items() if k[0] == str(fb[rel])}
        for k in sorted(set(ia) & set(ib), key=str):
            (la, ha, ta), (lb, hb, tb) = ia[k], ib[k]
            if (la, ha) != (lb, hb):
                za, zb = la <= 0 <= ha, lb <= 0 <= hb
                res["intervals"].append(dict(file=rel, row=k[0], col=k[1], before=tb, after=ta,
                                             zero_before="includes 0" if zb else "excludes 0",
                                             zero_after="includes 0" if za else "excludes 0", flips=za != zb))
        res["files"].append(dict(file=rel, compared=len(keys), different=nd, max_abs_diff=mx,
                                 cells_only_after=len(set(ca) - set(cb)), cells_only_before=len(set(cb) - set(ca))))
    return res


def fmt(x):
    if x is None:
        return "-"
    return f"{x:.6g}"


DIFF_RE = re.compile(r"diff|differ|minus|lead|delta|Δ|increment|excess|gain|advantage|(?<![a-z])d_|"
                     r"[\w)]\s[-−]\s[\w(]|\b[a-z0-9]+-[a-z0-9]+\b(?=.*\b(?:diff|contrast)\b)|\(b\)\s*[-−]\s*\(c\)|\bb-c\b",
                     re.I)


def is_difference(x):
    """a row whose quantity is a difference of two scores / conditions (label heuristics on file, row and column):
    'diff', 'minus', ' - ', 'lead', 'delta', 'increment', 'excess', 'b-c', 'd_<...>' ... -- percentile ranks, plain
    AUROCs, rates and correlations are not differences."""
    return bool(DIFF_RE.search(f"{x['file']} | {x['row']} | {x['col']}"))


def report_md(r, max_list=40, zero_diff_only=False):
    out = [f"## `{r['after']}` vs `{r['before']}`", ""]
    F = r["files"]
    tot_c = sum(f["compared"] for f in F)
    tot_d = sum(f["different"] for f in F)
    nf_d = sum(1 for f in F if f["different"])
    mx = max([f["max_abs_diff"] for f in F] or [0])
    out.append(f"Directory summary: {len(F)} files on both sides, {tot_c} numeric cells compared, {tot_d} different "
               f"in {nf_d} files, largest absolute difference {fmt(mx)}; only after: {len(r['only_after'])}, "
               f"only before: {len(r['only_before'])}.")
    out.append("")
    if F:
        out += ["| file | cells compared | different | largest abs diff | cells only after / before |", "|---|---|---|---|---|"]
        for f in sorted(F, key=lambda f: (-f["different"], f["file"])):
            out.append(f"| {f['file']} | {f['compared']} | {f['different']} | {fmt(f['max_abs_diff'])} | "
                       f"{f['cells_only_after']} / {f['cells_only_before']} |")
        out.append("")
    if r["diffs"]:
        per = defaultdict(list)
        for d in r["diffs"]:
            per[d["file"]].append(d)
        out.append(f"Differing cells (at most {max_list} per file, largest first):")
        out.append("")
        out += ["| file | row | column | before | after | difference |", "|---|---|---|---|---|---|"]
        for fl, ds in per.items():
            ds = sorted(ds, key=lambda d: -abs(d["diff"]) if d["diff"] is not None and not math.isnan(d["diff"]) else 0)
            for d in ds[:max_list]:
                out.append(f"| {fl} | {str(d['row'])[:90]} | {str(d['col'])[:40]} | {fmt(d['before'])} | {fmt(d['after'])} | {fmt(d['diff'])} |")
            if len(ds) > max_list:
                out.append(f"| {fl} | ... {len(ds) - max_list} more | | | | |")
        out.append("")
    if r["intervals"]:
        for x in r["intervals"]:
            x["difference"] = is_difference(x)
        iv = [x for x in r["intervals"] if x["difference"]] if zero_diff_only else r["intervals"]
        fl = [x for x in iv if x["flips"]]
        out.append(f"Interval statements that changed: {len(r['intervals'])}" +
                   (f"; {len(iv)} of them are differences (the zero test applies to these only, --zero-diff-only)"
                    if zero_diff_only else "") +
                   f"; **{len(fl)} move between excluding and including zero** (DR1)" +
                   ("" if zero_diff_only else " -- all intervals tested, including rates / AUROCs / ranks") + ":")
        out.append("")
        out += ["| file | row | column | before | after | before vs 0 | after vs 0 |", "|---|---|---|---|---|---|---|"]
        for x in sorted(iv, key=lambda x: (not x["flips"], x["file"]))[:max(max_list, len(fl))]:
            out.append(f"| {x['file']} | {str(x['row'])[:80]} | {str(x['col'])[:30]} | {x['before'][:60]} | "
                       f"{x['after'][:60]} | {x['zero_before']} | {'**' if x['flips'] else ''}{x['zero_after']}"
                       f"{'**' if x['flips'] else ''} |")
        out.append("")
    for side in ("only_after", "only_before"):
        if r[side]:
            out.append(f"Files {side.replace('_', ' ')}: " + ", ".join(f"`{x}`" for x in r[side][:60])
                       + (f" ... ({len(r[side])} in total)" if len(r[side]) > 60 else ""))
            out.append("")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("after", type=Path)
    ap.add_argument("before", type=Path)
    ap.add_argument("--md", action="store_true", help="markdown report on stdout (default: plain summary)")
    ap.add_argument("--max-list", type=int, default=40)
    ap.add_argument("--csv", type=Path, help="all differing cells as csv")
    ap.add_argument("--tol", type=float, default=0.0, help="relative tolerance (default 0: any difference counts)")
    ap.add_argument("--zero-diff-only", action="store_true",
                    help="flag zero crossings only for interval rows whose quantity is a difference (label heuristic)")
    ap.add_argument("--intervals-csv", type=Path, help="every changed interval statement (full listing, with the "
                    "'difference' classification and the zero test) as csv")
    a = ap.parse_args()
    if not a.before.exists():
        print(f"## `{a.after}`: no snapshot counterpart `{a.before}`\n")
        return
    r = compare(a.after, a.before, a.tol)
    if a.csv:
        with open(a.csv, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["file", "row", "col", "before", "after", "diff"])
            w.writeheader()
            w.writerows(r["diffs"])
    if a.intervals_csv:
        for x in r["intervals"]:
            x["difference"] = is_difference(x)
        with open(a.intervals_csv, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["file", "row", "col", "before", "after", "zero_before", "zero_after",
                                              "flips", "difference"])
            w.writeheader()
            w.writerows(r["intervals"])
    if a.md:
        print(report_md(r, a.max_list, a.zero_diff_only))
    else:
        F = r["files"]
        print(f"{a.after} vs {a.before}: {len(F)} files, {sum(f['compared'] for f in F)} cells, "
              f"{sum(f['different'] for f in F)} different, max |diff| {fmt(max([f['max_abs_diff'] for f in F] or [0]))}; "
              f"only after {len(r['only_after'])}, only before {len(r['only_before'])}")
        for f in F:
            if f["different"]:
                print(f"  {f['file']}: {f['different']} of {f['compared']} differ, max |diff| {fmt(f['max_abs_diff'])}")


if __name__ == "__main__":
    main()
