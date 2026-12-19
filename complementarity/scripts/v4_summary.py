#!/usr/bin/env python3
"""Formal results table of the V4 work (docs/plan/PLAN_1223_V4.md, section 5): audit/results/final_1223_v4/v4_table.csv.

    python3 -B complementarity/scripts/v4_summary.py           # write the table, print every changed row and why
    python3 -B complementarity/scripts/v4_summary.py --check   # rebuild in memory and compare with the file on disk

Inputs (read only; never edited):
    audit/results/final_1223_v4/e1/table_e1.csv     rows of E1 (ids V4-E1-...)
    audit/results/final_1223_v4/e1/readings.json    the formal status of E1 (field "interpretable", "conditions")
    audit/results/final_1223_v4/e2/table_e2.csv     rows of E2, appended unchanged, when the file exists
Output:
    audit/results/final_1223_v4/v4_table.csv        the columns of audit/results/final_1223_v3/main_table.csv

What the program does, and nothing else:
  * every cell is copied as text (csv module, no float parsing): no digit of value / lo95 / hi95 / *_pts / n_* changes;
  * the formal status of E1 is applied mechanically from readings.json (plan sections 3.5 and 3.7):
      - each quantity that readings.json marks "interpretable": false (G(Hybrid), I, Delta7) gets the reading
        NOT_JUDGED plus the failed conditions, named from readings.json "conditions" and the rule of section 3.5
        point 1 (G(Hybrid) needs (a) and (b); I needs (a), (b), (c); Delta4 / Delta7 need (a) and (d) of the model).
        No reading word is left in that cell. The interval words of readings.json / table_e1.csv for these rows
        describe the interval only and are not a reading;
      - a quantity marked "interpretable": true (Delta4) keeps its reading; the note says which conditions held;
      - Delta6 and the M6 rows (no permutation control): note "descriptive (no permutation control)";
      - the rows of the internal control (section 3.6, including J): note "listed only (reading table not
        applied)", because G(Hybrid) is not judged and the reading table of section 3.7 is not applied;
      - the rows of the permuted-label control keep their interval words, which describe the control (note);
      - the Bernoulli rows: note "listed only" (the diagnosis applies only when the level condition (a) fails);
    every other cell equals table_e1.csv;
  * the rows of table_e2.csv, if present, are appended after the E1 rows (same columns required); every cell is
    copied unchanged except that a status phrase is appended to the note (plan section 4.3 gives E2 no formal
    condition, so no E2 row is "not judged" and the reading words are those of table_e2.csv):
      - V4-E2-REAPmM4, V4-E2-REAPmM7: "whole-method comparison; no no-vision variant; not attributable to vision
        or to a single factor (plan 4.3)";
      - the three single-seed rows V4-E2-REAP-S0/S1/S2: "described only";
      - the leak-check rows V4-E2-PERM-F0S0, V4-E2-TRUE-F0S0: "described only (leak check of plan 4.3, no formal
        condition)";
      - V4-E2-REAP, V4-E2-REF-M4, V4-E2-REF-M7: note unchanged.
Checks: same columns as main_table.csv; ids unique; every id starts with "V4-"; numeric cells equal to the source
text; no "not judged" cell carries a reading word; for E2: every cell other than the note equals table_e2.csv, the
note is that of table_e2.csv plus the phrase above, no row is "not judged", every reading word equals the word
re-derived from the unrounded bounds (level against 0.5, difference against 0), and V4-E2-REAP = "higher",
V4-E2-REAPmM4 = "cannot be distinguished", V4-E2-REAPmM7 = "higher". Python standard library only; deterministic.
"""
import csv
import hashlib
import io
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
E1_TABLE = "audit/results/final_1223_v4/e1/table_e1.csv"
E1_READ = "audit/results/final_1223_v4/e1/readings.json"
E2_TABLE = "audit/results/final_1223_v4/e2/table_e2.csv"
V3_TABLE = "audit/results/final_1223_v3/main_table.csv"
OUT = "audit/results/final_1223_v4/v4_table.csv"

NOT_JUDGED = "not judged (label-permutation control, section 3.5: condition not met)"
NUMERIC = ["n_pairs", "n_scenes", "n_tasks", "value", "lo95", "hi95", "value_pts", "lo_pts", "hi_pts"]
READING_WORDS = ("higher", "lower", "cannot be distinguished", "positive", "negative", "above", "below")

# readings.json "interpretable" key -> table id, and the conditions it needs (plan section 3.5, judging point 1).
# Condition keys are those of readings.json "conditions".
FORMAL = {
    "G_HYB": ("V4-E1-G-HYB", ["a", "b_G_hybrid_perm_contains_0"]),
    "I": ("V4-E1-I", ["a", "b_G_hybrid_perm_contains_0", "c_I_perm_contains_0"]),
    "D4": ("V4-E1-D4", ["a_M4_lo_not_above_0.5", "d_M4_hyb_minus_bce0_perm_contains_0"]),
    "D7": ("V4-E1-D7", ["a_M7_lo_not_above_0.5", "d_M7_hyb_minus_bce0_perm_contains_0"]),
}
COND_TEXT = {
    "a": "(a) level: lower bounds of Hybrid M4 and M7 under permuted labels not above 0.5",
    "a_M4_lo_not_above_0.5": "(a) level for M4: lower bound of Hybrid M4 under permuted labels not above 0.5",
    "a_M7_lo_not_above_0.5": "(a) level for M7: lower bound of Hybrid M7 under permuted labels not above 0.5",
    "b_G_hybrid_perm_contains_0": "(b) interval of G(Hybrid) under permuted labels contains 0",
    "c_I_perm_contains_0": "(c) interval of I under permuted labels contains 0",
    "d_M4_hyb_minus_bce0_perm_contains_0": "(d) interval of M4 Hybrid minus lambda = 0 under permuted labels contains 0",
    "d_M7_hyb_minus_bce0_perm_contains_0": "(d) interval of M7 Hybrid minus lambda = 0 under permuted labels contains 0",
}
# ids whose quantity involves M6 (no permutation control was planned for M6)
M6_IDS = ["V4-E1-BCE-M6", "V4-E1-HYB-M6", "V4-E1-D6", "V4-E1-HYB-M7mM6", "V4-E1-BCE-M7mM6", "V4-E1-CHG-M7mM6",
          "V4-E1-HYB-M6mM4", "V4-E1-BCE-M6mM4", "V4-E1-CHG-M6mM4"]
BLOCK_INTERNAL = "V4 E1 internal control (section 3.6)"
BLOCK_PERM = "V4 E1 label control, perm (section 3.5)"
BLOCK_BERN = "V4 E1 label control, bern (section 3.5)"

# E2 (plan section 4.3): phrase appended to the note of table_e2.csv, and why. Rows not listed keep their note.
E2_WHOLE = ("whole-method comparison; no no-vision variant; not attributable to vision or to a single factor "
            "(plan 4.3)")
E2_NOTES = {
    "V4-E2-REAPmM4": (E2_WHOLE, "E2 difference: whole-method comparison (plan 4.3)"),
    "V4-E2-REAPmM7": (E2_WHOLE, "E2 difference: whole-method comparison (plan 4.3)"),
    "V4-E2-REAP-S0": ("described only", "E2 single-seed row"),
    "V4-E2-REAP-S1": ("described only", "E2 single-seed row"),
    "V4-E2-REAP-S2": ("described only", "E2 single-seed row"),
    "V4-E2-PERM-F0S0": ("described only (leak check of plan 4.3, no formal condition)", "E2 leak-check row"),
    "V4-E2-TRUE-F0S0": ("described only (leak check of plan 4.3, no formal condition)", "E2 leak-check row"),
}
E2_PLAIN = ["V4-E2-REAP", "V4-E2-REF-M4", "V4-E2-REF-M7"]
E2_READING_IDS = {"V4-E2-REAP": "higher", "V4-E2-REAPmM4": "cannot be distinguished", "V4-E2-REAPmM7": "higher"}


def interval_word(unit: str, lo: str, hi: str) -> str:
    """Reading word re-derived from the unrounded bounds: a level against 0.5 (chance), a difference against 0."""
    ref = {"AUROC (0-1)": 0.5, "difference in AUROC (0-1)": 0.0}[unit]
    lo_, hi_ = float(lo), float(hi)
    return "higher" if lo_ > ref else ("lower" if hi_ < ref else "cannot be distinguished")


def read_rows(rel: str):
    with open(REPO / rel, newline="", encoding="utf-8") as f:
        rd = csv.reader(f)
        hdr = next(rd)
        rows = [dict(zip(hdr, r)) for r in rd]
    for r in rows:
        assert len(r) == len(hdr), (rel, r.get("id"))
    return hdr, rows


def add_note(old: str, new: str) -> str:
    return new if not old else f"{old}; {new}"


def build():
    """(header, rows, changes) with changes = [(id, column, old, new, why)]."""
    hdr, ref_rows = read_rows(V3_TABLE)
    hdr_v3 = hdr
    hdr1, rows1 = read_rows(E1_TABLE)
    assert hdr1 == hdr_v3, "table_e1.csv columns differ from main_table.csv"
    rd = json.loads((REPO / E1_READ).read_text(encoding="utf-8"))
    cond, interp = rd["conditions"], rd["interpretable"]
    assert set(interp) == set(FORMAL), f"readings.json interpretable keys changed: {sorted(interp)}"

    rows = [dict(r) for r in rows1]
    by_id = {r["id"]: r for r in rows}
    changes = []

    def set_cell(r, col, new, why):
        old = r[col]
        if old != new:
            r[col] = new
            changes.append((r["id"], col, old, new, why))

    # 1) formal status of the quantities with a permutation control
    for key, (rid, needs) in FORMAL.items():
        r = by_id[rid]
        failed = [c for c in needs if not cond[c]]
        held = [c for c in needs if cond[c]]
        # the formal status must agree with the conditions (plan 3.5, point 1)
        assert interp[key] == (not failed), (key, interp[key], failed)
        if not interp[key]:
            letters = ", ".join(COND_TEXT[c].split(" ")[0] for c in failed)
            set_cell(r, "reading", f"{NOT_JUDGED} [failed: {letters}]",
                     f"readings.json interpretable.{key} = false; failed condition(s) {letters}")
            note = ("formal status: not judged; failed: " + "; ".join(COND_TEXT[c] + " -> false" for c in failed)
                    + ("; held: " + "; ".join(COND_TEXT[c] + " -> true" for c in held) if held else "")
                    + "; the value is reported without a reading word (plan 3.5 point 1, 3.7)")
            set_cell(r, "note", add_note(r["note"], note), f"names the failed conditions of {rid}")
        else:
            set_cell(r, "note", add_note(r["note"], "formal status: interpretable; held: " + "; ".join(
                COND_TEXT[c] + " -> true" for c in held)), f"readings.json interpretable.{key} = true")
    # 2) M6 rows: descriptive
    for rid in M6_IDS:
        r = by_id[rid]
        set_cell(r, "note", add_note(r["note"], "descriptive (no permutation control)"),
                 "M6 row: the plan has no permutation control for M6 (sections 3.3, 3.5, 3.7)")
    # 3) internal control: listed only
    step = rd.get("step", "")
    assert not interp["G_HYB"] and step.startswith("none"), "reading table applied; revisit the J rule"
    for r in rows:
        if r["block"] == BLOCK_INTERNAL:
            set_cell(r, "note", add_note(r["note"], "listed only (reading table not applied)"),
                     "internal control (3.6): G(Hybrid) not judged, so the reading table of 3.7 is not applied")
    # 4) permutation control rows: interval words describe the control
    for r in rows:
        if r["block"] == BLOCK_PERM:
            set_cell(r, "note", add_note(r["note"], "control of section 3.5; the interval word describes the control"),
                     "permuted-label control row")
    # 5) Bernoulli rows: listed only
    assert rd["diagnosis"].startswith("not needed"), "Bernoulli diagnosis was applied; revisit"
    for r in rows:
        if r["block"] == BLOCK_BERN:
            set_cell(r, "note", add_note(r["note"], "listed only (Bernoulli diagnosis applies only when the level "
                                                    "condition (a) fails; (a) holds)"),
                     "Bernoulli rows: diagnosis not needed")

    # E2 rows: every cell of table_e2.csv unchanged except a status phrase appended to the note (plan 4.3; E2 has
    # no formal condition, so no E2 row is "not judged" and every reading word stays that of table_e2.csv)
    if (REPO / E2_TABLE).exists():
        hdr2, rows2 = read_rows(E2_TABLE)
        assert hdr2 == hdr_v3, "table_e2.csv columns differ from main_table.csv"
        e2 = [dict(r) for r in rows2]
        assert {r["id"] for r in e2} == set(E2_NOTES) | set(E2_PLAIN), sorted(r["id"] for r in e2)
        for r in e2:
            if r["id"] in E2_NOTES:
                set_cell(r, "note", add_note(r["note"], E2_NOTES[r["id"]][0]), E2_NOTES[r["id"]][1])
        rows += e2

    # checks
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids)), "duplicate id"
    assert all(i.startswith("V4-") for i in ids), [i for i in ids if not i.startswith("V4-")]
    src = {r["id"]: r for r in rows1}
    if (REPO / E2_TABLE).exists():
        src.update({r["id"]: r for r in read_rows(E2_TABLE)[1]})
    for r in rows:
        for c in hdr_v3:
            if c not in ("reading", "note"):
                assert r[c] == src[r["id"]][c], (r["id"], c)
        if r["reading"].startswith("not judged"):
            assert not any(w in r["reading"] for w in READING_WORDS), r["id"]
    # E2 checks: reading and the old note unchanged; no "not judged"; every reading word re-derived from the
    # unrounded bounds; the three reading words of plan 4.3 as fixed
    for r in rows:
        if not r["id"].startswith("V4-E2-"):
            continue
        s = src[r["id"]]
        assert r["reading"] == s["reading"], r["id"]
        assert r["note"] == add_note(s["note"], E2_NOTES[r["id"]][0]) if r["id"] in E2_NOTES else r["note"] == s["note"]
        assert not r["reading"].startswith("not judged"), r["id"]
        assert r["reading"] == interval_word(r["unit"], r["lo95"], r["hi95"]), (r["id"], r["reading"])
    if (REPO / E2_TABLE).exists():
        all_ids = {r["id"]: r for r in rows}
        for rid, w in E2_READING_IDS.items():
            assert all_ids[rid]["reading"] == w, (rid, w)
    return hdr_v3, rows, changes


def render(hdr, rows) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(hdr)
    for r in rows:
        w.writerow([r[c] for c in hdr])
    return buf.getvalue()


def main(argv) -> int:
    hdr, rows, changes = build()
    text = render(hdr, rows)
    # unchanged rows are byte-identical to the source lines
    src_lines = (REPO / E1_TABLE).read_text(encoding="utf-8").splitlines()
    changed_ids = {c[0] for c in changes if not c[0].startswith("V4-E2-")}
    e2_changed = sorted({c[0] for c in changes if c[0].startswith("V4-E2-")})
    out_lines = text.splitlines()
    n_same = sum(1 for l in out_lines[1:len(src_lines)] if l in set(src_lines))
    assert n_same + len(changed_ids) == len(src_lines) - 1, (n_same, len(changed_ids))
    if "--check" in argv:
        disk = (REPO / OUT).read_text(encoding="utf-8")
        assert disk == text, f"{OUT} differs from a rebuild; regenerate"
        print(f"--check: {OUT} equals a rebuild ({len(rows)} rows, {len(changed_ids)} rows with formal-status "
              f"changes, {n_same} E1 rows byte-identical to table_e1.csv; "
              f"{sum(1 for r in rows if r['id'].startswith('V4-E2-'))} E2 rows equal to table_e2.csv except the "
              f"note of {len(e2_changed)} rows, reading words re-derived from the unrounded bounds; sha256 "
              f"{hashlib.sha256(disk.encode()).hexdigest()})")
        return 0
    (REPO / OUT).write_text(text, encoding="utf-8")
    for rid, col, old, new, why in changes:
        print(f"{rid:22s} {col:8s} <- {why}")
        print(f"{'':22s} {'':8s}    old: {old!r}")
        print(f"{'':22s} {'':8s}    new: {new!r}")
    e2 = "appended" if (REPO / E2_TABLE).exists() else "absent (no E2 rows)"
    print(f"wrote {OUT}: {len(rows)} rows ({len(rows1_count())} from E1; E2 table {e2}); "
          f"{len(changed_ids)} rows changed (reading or note), {n_same} byte-identical to table_e1.csv; "
          f"sha256 {hashlib.sha256(text.encode()).hexdigest()}")
    return 0


def rows1_count():
    return read_rows(E1_TABLE)[1]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
