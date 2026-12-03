"""[exp-G0B] Extract the 26 headline numbers of results/gpu0_rerun/headline_numbers.md (186 components) from a results
root, using the machine-readable locators in scripts/g0b_headline_spec.json.

  python scripts/g0b_headline.py --root results_before_gpu0_rerun [--out OUT.md]
        -> one value per component; checks that the snapshot reproduces the drafts' "Before" values
  python scripts/g0b_headline.py --root results --before results_before_gpu0_rerun [--out OUT.md] [--csv OUT.csv]
        -> before / after table (component, before = value on the snapshot, after = value on the rebuilt root,
           difference, draft value, whether the rounded draft number changes)
Locator conventions (spec 'meta'): csv read as strings, filters exact string matches (lists = isin; any_of = OR of
conjunctions), numeric columns parsed as float, 'scale' multiplies, 'agg' over the filtered rows; 'operands' + 'expr'
combine named operands (Series aligned on 'key', or scalars when the operand has 'agg'); 'group_argmax' keeps the
row with the largest value per group; json table1 statistics pool cpu_retrain.* and gpu_retrain.* (sd ddof=0);
'draft_round' reproduces the drafts' double rounding (operands rounded to 1 decimal first). CPU only, read-only.
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import argparse
import csv
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(_AUDIT_ROOT)
SPEC = RUN / "scripts/g0b_headline_spec.json"
_cache = {}


def read_csv(p):
    if p not in _cache:
        with open(p) as fh:
            skip = 1 if fh.readline().lstrip("# ").startswith("PARTIAL") else 0   # dry-run label
        _cache[p] = pd.read_csv(p, dtype=str, keep_default_na=False, skiprows=skip)
    return _cache[p]


def filt(df, f, any_of=None):
    m = pd.Series(True, index=df.index)
    for k, v in (f or {}).items():
        if k not in df.columns:
            raise KeyError(f"column {k!r} not in file")
        m &= df[k].isin([str(x) for x in v]) if isinstance(v, list) else (df[k] == str(v))
    if any_of:
        mm = pd.Series(False, index=df.index)
        for conj in any_of:
            c = pd.Series(True, index=df.index)
            for k, v in conj.items():
                c &= df[k].isin([str(x) for x in v]) if isinstance(v, list) else (df[k] == str(v))
            mm |= c
        m &= mm
    return df[m]


def num(s):
    return pd.to_numeric(s.str.replace("−", "-", regex=False), errors="coerce")


def agg(v, how):
    a = how.get("agg")
    if a in (None, "value"):
        if len(v) != 1:
            raise ValueError(f"'value' needs exactly one row, got {len(v)}")
        return v.iloc[0]
    if a == "count":
        return float(len(v))
    if len(v) == 0:
        raise ValueError("no rows")
    return {"min": v.min, "max": v.max, "mean": v.mean, "sum": v.sum}[a]()


def operand(root, default_file, o, dr=None):
    df = read_csv(root / o.get("file", default_file))
    d = filt(df, o.get("filter"), o.get("any_of"))
    if "group_argmax" in o:
        g, by = o["group_argmax"]
        d = d.loc[num(d[by]).groupby(d[g]).idxmax()]
    v = num(d[o["column"]]) * o.get("scale", 1)
    if dr and "operand_scale" in dr:
        v = (v * dr["operand_scale"]).round(dr["digits"]) / dr["operand_scale"]
    if "key" in o:
        v.index = d[o["key"]].values
        return v.sort_index()
    if "agg" in o:
        return agg(v.reset_index(drop=True), o)
    return v.reset_index(drop=True)


def eval_csv(root, c):
    how = c["how"]
    dr = how.get("draft_round")
    if "operands" in how:
        ops = {k: operand(root, c["file"], o, dr) for k, o in how["operands"].items()}
        env = dict(ops, mean=lambda s: float(np.mean(s)), np=np)
        r = eval(how["expr"], {"__builtins__": {}}, env)       # expressions come from the spec file in scripts/
        if isinstance(r, (pd.Series, np.ndarray)) and how.get("agg"):
            r = agg(pd.Series(np.asarray(r, dtype=float)).dropna(), how)
        elif isinstance(r, pd.Series):
            r = r.iloc[0] if len(r) == 1 else r
        return r.item() if hasattr(r, "item") else r
    df = read_csv(root / c["file"])
    d = filt(df, how.get("filter"), how.get("any_of"))
    if "group_argmax" in how:
        g, by = how["group_argmax"]
        d = d.loc[num(d[by]).groupby(d[g]).idxmax()]
    if how.get("raw"):
        return agg(d[how["column"]].reset_index(drop=True), how)
    if how.get("agg") == "count":
        return float(len(d))
    v = num(d[how["column"]]) * how.get("scale", 1)
    x = agg(v.reset_index(drop=True), how)
    if dr and "operand_scale" not in dr:
        x = round(float(x), dr["digits"])
    return float(x)


def eval_json(root, c):
    how = c["how"]
    j = json.loads((root / c["file"]).read_text())
    if isinstance(j, dict) and "_PARTIAL_DATA" in j:
        j = j.get("_wrapped", j)

    def retrain(r):
        vals = []
        for k in ("cpu_retrain", "gpu_retrain"):
            for v in (r.get(k) or {}).values():
                vals += [x for x in (v or []) if x is not None]
        return vals
    if c["kind"] == "json_table1_all":
        if how["stat"] == "count_retrain_within":
            return float(sum(1 for r in j if r.get("published") is not None and retrain(r)
                             and abs(np.mean(retrain(r)) - r["published"]) <= how["tol"]))
        if how["stat"] == "max_bundled_dev":
            return float(max(abs(np.mean(r["bundled"]) - r["published"]) for r in j
                             if r.get("bundled") and r.get("published") is not None))
    r = next(x for x in j if x["benchmark"] == how["benchmark"] and x["split"] == how["split"])
    s = how["stat"]
    if s == "published":
        return float(r["published"])
    if s == "bundled_mean":
        return float(np.mean(r["bundled"]))
    if s == "retrain_mean":
        return float(np.mean(retrain(r)))
    if s == "retrain_sd0":
        return float(np.std(retrain(r), ddof=0))
    raise ValueError(f"unknown json stat {s}")


def eval_jsonl(root, c):
    how = c["how"]
    recs = [json.loads(l) for l in open(root / c["file"]) if l.strip()]
    recs = [r for r in recs if "_PARTIAL_DATA" not in r]
    for k, v in (how.get("where") or {}).items():
        recs = [r for r in recs if r.get(k) == v]
    if how.get("agg") == "count":
        return float(len(recs))
    v = pd.Series([float(r[how["field"]]) for r in recs]) * how.get("scale", 1)
    return float(agg(v, how))


def eval_md(root, c):
    t = (root / c["file"]).read_text()
    m = re.search(c["how"]["regex"], t, re.M)
    if not m:
        raise ValueError("regex not found")
    return float(m.group(1))


def evaluate(root: Path, c):
    try:
        k = c["kind"]
        if k == "csv":
            v = eval_csv(root, c)
        elif k.startswith("json") and k != "jsonl":
            v = eval_json(root, c)
        elif k == "jsonl":
            v = eval_jsonl(root, c)
        elif k == "md":
            v = eval_md(root, c)
        else:
            raise ValueError(f"kind {k}")
        return v, None
    except FileNotFoundError as e:
        return None, f"file missing: {Path(e.filename).relative_to(root) if e.filename and str(e.filename).startswith(str(root)) else e.filename}"
    except Exception as e:                                      # noqa: BLE001
        return None, f"{type(e).__name__}: {e}"[:160]


def rnd(v, digits):
    if v is None:
        return None
    if isinstance(v, (bool, np.bool_)) or isinstance(v, str):
        return str(v)
    if digits is None:
        return str(v)
    x = round(float(v) + 0.0, int(digits))
    return f"{x:.{int(digits)}f}" if digits else str(int(round(float(v))))


def exp_str(c):
    e = c["expected"]
    if isinstance(e, (int, float)) and c.get("digits") is not None and not isinstance(e, bool):
        return f"{float(e):.{int(c['digits'])}f}" if c["digits"] else str(int(round(e)))
    return str(e)


def same_str(a, b):
    if a is None or b is None:
        return a == b
    try:
        return abs(float(a) - float(b)) < 1e-9          # "-0.0" == "0.0"
    except (TypeError, ValueError):
        return str(a) == str(b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--before", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--csv", type=Path, default=None)
    a = ap.parse_args()
    root = (a.root if a.root.is_absolute() else RUN / a.root).resolve()
    before = None if a.before is None else (a.before if a.before.is_absolute() else RUN / a.before).resolve()
    spec = json.loads(SPEC.read_text())["components"]
    rows = []
    for c in spec:
        v, err = evaluate(root, c)
        r = dict(id=c["id"], component=c["component"], draft=c["before"], expected=exp_str(c), file=c["file"],
                 value=v, value_rounded=rnd(v, c.get("digits")), error=err)
        if before is not None:
            _cache.clear() if False else None
            vb, eb = evaluate(before, c)
            r.update(before=vb, before_rounded=rnd(vb, c.get("digits")), before_error=eb)
        rows.append(r)
    ids = sorted({r["id"] for r in rows}, key=lambda s: (s[0], int(s[1:])))
    L = []
    if before is None:
        ok = [r for r in rows if r["error"] is None and same_str(r["value_rounded"], r["expected"])]
        bad = [r for r in rows if r not in ok]
        L += [f"# Headline numbers extracted from `{root}`", "",
              f"`python scripts/g0b_headline.py --root {a.root}` ({pd.Timestamp.now():%Y-%m-%d %H:%M}). Spec: "
              f"`scripts/g0b_headline_spec.json` ({len(rows)} components of {len(ids)} headline numbers). "
              f"Reproduce the draft value after rounding: **{len(ok)} of {len(rows)}**; not reproduced: {len(bad)}.", "",
              "| id | component | draft | value | rounded | reproduces | file |", "|---|---|---|---|---|---|---|"]
        for r in rows:
            vv = "-" if r["value"] is None else (f"{r['value']:.4g}" if isinstance(r["value"], float) else str(r["value"]))
            L.append(f"| {r['id']} | {r['component'][:90]} | {r['draft']} | {vv} | {r['value_rounded'] or r['error']} | "
                     f"{'yes' if r in ok else '**NO**'} | `{r['file']}` |")
        if bad:
            L += ["", "Not reproduced:", ""] + [f"- {r['id']} {r['component']}: draft {r['draft']}, got "
                                                 f"{r['value_rounded'] or r['error']}" for r in bad]
    else:
        L += [f"# Headline numbers before / after the GPU-0 re-run", "",
              f"before = `{before}`, after = `{root}` ({pd.Timestamp.now():%Y-%m-%d %H:%M}, `scripts/g0b_headline.py`). "
              "'changes in the draft' = the value rounded as in the draft differs.", "",
              "| id | component | draft | before | after | difference | changes in the draft |", "|---|---|---|---|---|---|---|"]
        for r in rows:
            b, x = r["before"], r["value"]
            dif = (f"{x - b:+.4g}" if isinstance(x, (int, float)) and isinstance(b, (int, float))
                   and not isinstance(x, bool) else "-")
            ch = ("?" if r["error"] or r["before_error"] else ("no" if same_str(r["value_rounded"], r["before_rounded"]) else "yes"))
            fb = r["before_rounded"] or r["before_error"]
            fa = r["value_rounded"] or r["error"]
            L.append(f"| {r['id']} | {r['component'][:80]} | {r['draft']} | {fb} | {fa} | {dif} | {ch} |")
    txt = "\n".join(L) + "\n"
    if a.out:
        a.out.write_text(txt)
        print(f"wrote {a.out}")
    else:
        print(txt)
    if a.csv:
        with open(a.csv, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    main()
