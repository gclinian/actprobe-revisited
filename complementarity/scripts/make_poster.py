#!/usr/bin/env python3
"""A0 poster (draft v5): one content file, one layout, renderers.

    python3 -B complementarity/scripts/make_poster.py --check                 # sources, words, type sizes, fit
    python3 -B complementarity/scripts/make_poster.py --dump-layout OUT.json  # the primitive list as JSON
    python3 -B complementarity/scripts/make_poster.py --tex docs/poster/poster_v5.tex

Input:  docs/poster/poster_content.json (all copy text and every plotted number with its source).
Layout: layout(content) turns the content into a flat list of primitives in millimetres, measured from the
        top-left corner of the 841 x 1189 mm page (y grows downwards). Kinds:
          text   x, y, w, h (box), size (pt), lead (pt), weight, color, align, valign, role, text (inline marks)
          rect   x, y, w, h, fill, stroke, stroke_w, radius
          line   pts [[x, y], ...], color, width (mm), dash, arrow
          marker x, y (centre), shape (circle, square, triangle, diamond, cross), d (mm), color, open (outline only)
        Chart labels sit on a white rect (name .../*_bg) drawn after the grid and reference lines.
        Every primitive has a group (header, method, rq1..rq4, conclusion, footer; chart parts as rq1/chart, ...)
        and a unique name. Renderers only translate primitives; a second renderer (for example PowerPoint)
        consumes the same list (--dump-layout) and needs no layout code.
Numbers: stored unrounded in the content file with their source; rounded once here (half to even on the exact
        value of float(raw) * scale, the rule of complementarity/scripts/v3_report_numbers.py). Derived numbers
        (differences, maxima, sums) are computed from the unrounded values.
--check: (1) every number with a source is re-read from its result table and must equal the content value
        (also interval ends and counts); cross-checks and report macros (docs/report/*_numbers.tex) where given;
        (2) English body words counted; (3) every text primitive at or above the type-size floor and inside the
        role's range; (4) estimated line count of every text box fits its height (Helvetica metrics); (5) every
        primitive inside the page. Exit status 1 on any failure.
Python standard library only; deterministic.
"""
import argparse
import csv
import json
import re
import sys
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CONTENT = REPO / "docs/poster/poster_content.json"
MACRO_FILES = ["docs/report/v3_numbers.tex", "docs/report/v3_progress_numbers.tex", "docs/report/v4_numbers.tex",
               "docs/report/v4d_numbers.tex", "docs/report/gf_numbers.tex", "docs/report/qa_numbers.tex",
               "docs/report/qb_numbers.tex"]
PT = 25.4 / 72.27  # mm per TeX point
NUMBER_WORDS = (r"\b(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|"
                r"sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|hundred|thousand|half|halves|"
                r"third|thirds|quarter|quarters|dozen|twice)\b")
MINUS = "\u2212"

# ------------------------------------------------------------------------------------------------ numbers


def q(x: float, dec: int) -> Decimal:
    return Decimal(x).quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_EVEN)


def fmt_num(x: float, dec: int, signed=False, integer=False) -> str:
    if integer:
        return f"{int(round(x)):,}"
    d = q(x, dec)
    s = f"{abs(d):.{dec}f}"
    neg = x < 0
    if neg:
        return MINUS + s
    if signed and x > 0:
        return "+" + s
    return s


class Numbers:
    def __init__(self, spec):
        self.spec = spec
        self.cache = {}

    def scaled(self, nid):
        """Unrounded value on the display scale (after scale and negation)."""
        if nid in self.cache:
            return self.cache[nid]
        e = self.spec[nid]
        if "derived" in e:
            d = e["derived"]
            if d["op"] == "diff":
                v = self.scaled(d["a"]) - self.scaled(d["b"])
            elif d["op"] == "max_abs":
                v = max(abs(self.scaled(i)) for i in d["of"])
            elif d["op"] == "sum":
                v = sum(self.scaled(i) for i in d["of"])
            elif d["op"] == "kth_smallest_abs":
                v = sorted(abs(self.scaled(i)) for i in d["of"])[d["k"] - 1]
            elif d["op"] == "count_abs_le":
                v = sum(1 for i in d["of"] if abs(self.scaled(i)) <= self.scaled(d["bound"]))
            elif d["op"] == "count":
                v = len(d["of"])
            else:
                raise ValueError(d["op"])
        else:
            v = e["value"] * e.get("scale", 1)
            if e.get("negate"):
                v = -v
        self.cache[nid] = v
        return v

    def ci_scaled(self, nid):
        e = self.spec[nid]
        lo, hi = e["ci_lo"] * e.get("scale", 1), e["ci_hi"] * e.get("scale", 1)
        if e.get("negate"):
            lo, hi = -hi, -lo
        return lo, hi

    def disp(self, nid, field="v"):
        e = self.spec[nid]
        dec, signed, integer = e.get("decimals", 1), e.get("signed", False), e.get("integer", False)
        if field == "v":
            return fmt_num(self.scaled(nid), dec, signed, integer)
        if field == "lo":
            return fmt_num(self.ci_scaled(nid)[0], dec, signed)
        if field == "hi":
            return fmt_num(self.ci_scaled(nid)[1], dec, signed)
        if field == "ci":
            return f"{self.disp(nid, 'lo')}, {self.disp(nid, 'hi')}"
        if field == "np":
            return f"{int(e['n_pairs']):,}"
        if field == "ns":
            return f"{int(e['n_scenes']):,}"
        raise KeyError(field)


def resolve_sets(content):
    """Derived numbers over a figure's rows take their set from the rows ('of_rows': [panel id, row field]),
    so a count or a bound cannot be computed over a hand-picked subset."""
    panels = {p["id"]: p for p in content["panels"]}
    for nid, e in content["numbers"].items():
        d = e.get("derived")
        if d and "of_rows" in d:
            assert "of" not in d, f"{nid}: give either 'of' or 'of_rows'"
            pid, key = d["of_rows"]
            d["of"] = [r[key] for r in panels[pid]["figure"]["rows"]]


def subst(text, nums):
    def rep(m):
        nid, field = m.group(1), m.group(2) or "v"
        return nums.disp(nid, field)
    return re.sub(r"\{n:([A-Za-z0-9_]+)(?::([a-z]+))?\}", rep, text)


# ------------------------------------------------------------------------------------------------ text metrics
# Helvetica (= TeX Gyre Heros) advance widths per 1000 em, regular; bold is approximated as regular x 1.07.
_W = dict(zip(" !\"#$%&'()*+,-./0123456789:;<=>?@", [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584,
                                                       278, 333, 278, 278] + [556] * 10 + [278, 278, 584, 584, 584, 556, 1015]))
_W.update(dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833,
                                                  722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611])))
_W.update(dict(zip("abcdefghijklmnopqrstuvwxyz", [556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833,
                                                  556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500])))
_W.update({"[": 278, "]": 278, "\u2212": 584, "\u2013": 556, "\u00d7": 584, "\u00bd": 834, "\u00b7": 278,
           "\u2192": 1000, "\u2190": 1000, "\u03c0": 600})


def plain(text):
    """Text without inline marks (for measuring and for counting words)."""
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    t = re.sub(r"==(.+?)==", r"\1", t)
    t = re.sub(r"_\{([^}]*)\}", r"\1", t)
    return t


def width_mm(s, size, bold=False):
    total = 0.0
    for ch in s:
        if "\u4e00" <= ch <= "\u9fff":
            total += 1000
        else:
            total += _W.get(ch, 600)
    return total / 1000 * size * PT * (1.07 if bold else 1.0)


def n_lines(text, w, size, bold=False):
    lines = 0
    for para in plain(text).split("\n"):
        cur = ""
        lines += 1
        for word in para.split(" "):
            trial = (cur + " " + word).strip()
            if width_mm(trial, size, bold) <= w or not cur:
                cur = trial
            else:
                lines += 1
                cur = word
    return lines


# ------------------------------------------------------------------------------------------------ layout


class L:
    def __init__(self, meta):
        self.items = []
        self.meta = meta
        self.names = set()

    def _add(self, kind, group, name, **kw):
        full = f"{group}/{name}"
        assert full not in self.names, full
        self.names.add(full)
        self.items.append(dict(kind=kind, group=group, name=full, **kw))

    def text(self, group, name, x, y, w, text, role, size=None, weight="normal", color="ink", align="left",
             valign="top", lines=None, h=None):
        size = size or self.meta["sizes_pt"][role]
        lead = round(size * 1.2, 1)
        if h is None:
            k = lines or n_lines(text, w, size, weight == "bold")
            h = k * lead * PT
        self._add("text", group, name, x=round(x, 2), y=round(y, 2), w=round(w, 2), h=round(h, 2), size=size,
                  lead=lead, weight=weight, color=color, align=align, valign=valign, role=role, text=text)
        return h

    def rect(self, group, name, x, y, w, h, fill=None, stroke=None, stroke_w=0.0, radius=0.0):
        self._add("rect", group, name, x=round(x, 2), y=round(y, 2), w=round(w, 2), h=round(h, 2), fill=fill,
                  stroke=stroke, stroke_w=stroke_w, radius=radius)

    def line(self, group, name, pts, color="ink", width=0.5, dash=None, arrow=None):
        self._add("line", group, name, pts=[[round(a, 2), round(b, 2)] for a, b in pts], color=color, width=width,
                  dash=dash, arrow=arrow)

    def marker(self, group, name, x, y, shape, d, color, open_=False):
        self._add("marker", group, name, x=round(x, 2), y=round(y, 2), shape=shape, d=d, color=color, open=open_)

    def label_bg(self, group, name, x, y, w, h, pad=1.2):
        """White box under a chart label, so grid and reference lines drawn earlier do not run through the text."""
        self.rect(group, name, x - pad, y - pad, w + 2 * pad, h + 2 * pad, fill="white")


def axis_x(ax, x0, x1):
    lo, hi = ax["min"], ax["max"]
    return lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)


def draw_axis(lay, g, ax, X, x0, x1, y_top, y_axis, nums, hints=None):
    s = lay.meta["sizes_pt"]
    for t in ax["ticks"]:
        lay.line(g, f"grid_{t}", [(X(t), y_top), (X(t), y_axis)], color="rule", width=0.3)
    lay.line(g, "axis", [(x0, y_axis), (x1, y_axis)], color="ink", width=0.5)
    for t in ax["ticks"]:
        lay.line(g, f"tick_{t}", [(X(t), y_axis), (X(t), y_axis + 3)], color="ink", width=0.5)
        lab = fmt_num(float(t), 0, signed=ax["ref"] == 0)
        lay.text(g, f"ticklabel_{t}", X(t) - 20, y_axis + 4.5, 40, lab, "tick", align="center", lines=1)
    lay.line(g, "ref_line", [(X(ax["ref"]), y_top - 2), (X(ax["ref"]), y_axis)], color="grey", width=0.7,
             dash="dashed")
    if not hints:
        lay.text(g, "ref_label", X(ax["ref"]) + 2, y_top - 12, 80, ax["ref_label"], "chart_note", color="grey",
                 lines=1)
    else:
        w = 110
        lay.text(g, "hint_left", X(ax["ref"]) - 3 - w, y_top - 12, w, "\u2190 " + ax["left_hint"], "chart_note",
                 color="grey", align="right", lines=1)
        lay.text(g, "hint_right", X(ax["ref"]) + 3, y_top - 12, w, ax["right_hint"] + " \u2192", "chart_note",
                 color="grey", lines=1)
    th = lay.text(g, "axis_title", x0, y_axis + 17, x1 - x0, subst(ax["title"], nums), "axis_title", color="ink",
                  align="center")
    return y_axis + 17 + th


def fig_dumbbell(lay, g, fig, x, y, w, h, nums):
    m = lay.meta["sizes_pt"]
    label_w, right_w = 108, 78
    x0, x1 = x + label_w + 6, x + w - right_w - 6
    ax = fig["axis"]
    X = axis_x(ax, x0, x1)
    note_h = n_lines(fig["note"], w, m["chart_note"]) * m["chart_note"] * 1.2 * PT
    status = fig.get("status")
    status_h = n_lines(status, w, m["chart_note"]) * m["chart_note"] * 1.2 * PT if status else 0
    title_h = n_lines(subst(ax["title"], nums), x1 - x0, m["axis_title"]) * m["axis_title"] * 1.2 * PT
    y_top = y + 24
    y_axis = y + h - note_h - status_h - title_h - 22
    rows = fig["rows"]
    pitch = (y_axis - y_top) / len(rows)
    ser = {s["key"]: s for s in fig["series"]}
    rc = fig["right_column"]
    lay.text(g, "gap_head", x + w - right_w, y_top - 24, right_w, rc["head"], "chart_note", weight="bold",
             align="right", lines=2)
    draw_axis(lay, g, ax, X, x0, x1, y_top, y_axis, nums)
    for i, r in enumerate(rows):
        cy = y_top + pitch * (i + 0.5)
        lay.text(g, f"row{i}_label", x, cy, label_w, r["label"], "row_label", valign="middle", lines=1,
                 h=m["row_label"] * 1.2 * PT)
        va, vb = nums.scaled(r["lookup"]), nums.scaled(r["actprobe"])
        lay.line(g, f"row{i}_link", [(X(va), cy), (X(vb), cy)], color="grey", width=1.6)
        for key in ("actprobe", "lookup"):  # the lookup is an open marker drawn on top: both stay visible
            s = ser[key]
            lay.marker(g, f"row{i}_{key}", X(nums.scaled(r[key])), cy, s["shape"], 8.5, s["color"],
                       open_=s.get("open", False))
        lay.text(g, f"row{i}_gap", x + w - right_w, cy, right_w, nums.disp(r[rc["key"]]), "value",
                 align="right", valign="middle", lines=1, h=m["value"] * 1.2 * PT)
        if i == fig["direct_label_row"]:
            lh = m["chart_note"] * 1.2 * PT
            s = ser["lookup"]
            tw = width_mm(s["label"], m["chart_note"], True) + 1
            lay.label_bg(g, "direct_lookup_bg", X(va) - 7 - tw, cy - 16, tw, lh)
            lay.text(g, "direct_lookup", X(va) - 7 - tw, cy - 16, tw, s["label"], "chart_note", weight="bold",
                     color=s["color"], align="right", lines=1)
            s = ser["actprobe"]
            tw = width_mm(s["label"], m["chart_note"], True) + 1
            lay.label_bg(g, "direct_actprobe_bg", X(vb) + 6, cy - 16, tw, lh)
            lay.text(g, "direct_actprobe", X(vb) + 6, cy - 16, tw, s["label"], "chart_note", weight="bold",
                     color=s["color"], lines=1)
    lay.text(g, "note", x, y + h - note_h - status_h, w, fig["note"], "chart_note", color="grey")
    if status:
        lay.text(g, "status", x, y + h - status_h, w, status, "chart_note", color="grey")


def sketch_pair(lay, g, kind, x, y):
    """Small schematic of a failure-success pair: two scene boxes (different) or one (same)."""
    if kind == "different":
        lay.rect(g, "box_a", x, y, 17, 17, fill="white", stroke="grey", stroke_w=0.5, radius=2)
        lay.rect(g, "box_b", x + 23, y, 17, 17, fill="white", stroke="grey", stroke_w=0.5, radius=2)
        lay.marker(g, "fail", x + 8.5, y + 8.5, "cross", 8, "wine")
        lay.marker(g, "succ", x + 31.5, y + 8.5, "circle", 8, "blue")
    else:
        lay.rect(g, "box", x, y, 40, 17, fill="white", stroke="grey", stroke_w=0.5, radius=2)
        lay.marker(g, "fail", x + 11, y + 8.5, "cross", 8, "wine")
        lay.marker(g, "succ", x + 29, y + 8.5, "circle", 8, "blue")


def fig_ci_rows(lay, g, fig, x, y, w, h, nums, diff=False):
    m = lay.meta["sizes_pt"]
    ax = fig["axis"]
    label_w = 128 if not diff else 140
    x0, x1 = x + label_w + 8, x + w - 8
    X = axis_x(ax, x0, x1)
    title_h = n_lines(subst(ax["title"], nums), x1 - x0, m["axis_title"]) * m["axis_title"] * 1.2 * PT
    status = fig.get("status")
    status_h = n_lines(status, w, m["chart_note"]) * m["chart_note"] * 1.2 * PT if status else 0
    y_top = y + 18
    y_axis = y + h - title_h - status_h - 22
    rows = fig["rows"]
    nmax = fig.get("max_rows", len(rows))
    assert len(rows) <= nmax, "more rows than max_rows"
    pitch = min(62.0, (y_axis - y_top) / len(rows))
    block = pitch * len(rows)
    off = y_top + (y_axis - y_top - block) / 2
    draw_axis(lay, g, ax, X, x0, x1, y_top, y_axis, nums, hints=diff)
    for i, r in enumerate(rows):
        cy = off + pitch * (i + 0.5)
        nid = r["number"]
        v = nums.scaled(nid)
        lo, hi = nums.ci_scaled(nid)
        gi = f"{g}/row{i}"
        ly = cy - 6
        if r.get("sketch"):
            sketch_pair(lay, gi, r["sketch"], x, cy - 26)
            ly = cy - 6
        lay.text(gi, "label", x, ly, label_w, r["label"], "row_label", weight="bold", lines=1)
        lay.text(gi, "note", x, ly + m["row_label"] * 1.2 * PT, label_w, subst(r["note"], nums), "row_note",
                 color="grey")
        lay.line(gi, "ci", [(X(lo), cy), (X(hi), cy)], color=r["color"], width=1.4)
        for end, xv in (("lo", lo), ("hi", hi)):
            lay.line(gi, f"ci_cap_{end}", [(X(xv), cy - 3.5), (X(xv), cy + 3.5)], color=r["color"], width=1.4)
        lay.marker(gi, "point", X(v), cy, r["shape"], 9, r["color"])
        txt = f"**{nums.disp(nid)}** [{nums.disp(nid, 'ci')}]"
        tw = width_mm(plain(txt), m["value"], True) + 4
        tx = min(max(X(v) - tw / 2, x0), x1 - tw)
        lay.label_bg(gi, "value_bg", tx, cy - 17, tw, m["value"] * 1.2 * PT * 0.92, pad=0.8)
        lay.text(gi, "value", tx, cy - 17, tw, txt, "value", color=r["color"], lines=1)
    if status:
        lay.text(g, "status", x, y + h - status_h, w, status, "chart_note", color="grey")


def panel(lay, p, px, py, nums):
    m = lay.meta
    s = m["sizes_pt"]
    W, H = m["column_mm"], m["bands_mm"]["row"]
    g = p["id"]
    lay.rect(g, "bar", px, py, W, 32, fill="pink")
    lay.text(g, "bar_text", px + 10, py + 16, W - 20, p["bar"], "bar", weight="bold", valign="middle", lines=1,
             h=s["bar"] * 1.2 * PT)
    qh = lay.text(g, "question", px, py + 40, W, p["question"], "question", weight="bold")
    fy = py + 40 + qh + 6
    fh = py + 284 - fy
    f = p["figure"]
    if f["kind"] == "dumbbell":
        fig_dumbbell(lay, f"{g}/chart", f, px, fy, W, fh, nums)
    else:
        fig_ci_rows(lay, f"{g}/chart", f, px, fy, W, fh, nums, diff=f["kind"] == "diff_rows")
    ay = py + 294
    lay.line(g, "answer_rule", [(px, ay - 4), (px + W, ay - 4)], color="rule", width=0.4)
    ah = py + H - ay
    if p.get("key"):
        k = p["key"]
        kw = 100
        lay.text(g, "key_number", px, ay, kw, nums.disp(k["number"]), "key", weight="bold", color="wine", lines=1)
        lay.text(g, "key_caption", px, ay + s["key"] * 1.2 * PT, kw, subst(k["caption"], nums), "key_caption",
                 color="ink")
        lay.text(g, "answer", px + kw + 10, ay, W - kw - 10, subst(p["answer"], nums), "body", h=ah)
    else:
        lay.text(g, "answer", px, ay, W, subst(p["answer"], nums), "body", h=ah)


def method(lay, c, nums):
    s = lay.meta["sizes_pt"]
    g = "method"
    top = 25 + 135 + 15
    # cell A: one scene, several runs (schematic)
    A = c["runs"]
    xa, wa = 25, 300
    lay.text(g, "runs_head", xa, top, wa + 20, A["head"], "method_head", weight="bold", lines=1)
    by = top + 22
    lay.rect(g, "scene_box", xa, by + 6, 60, 46, fill="white", stroke="grey", stroke_w=0.6, radius=3)
    lay.text(g, "scene_label", xa + 3, by + 13, 54, A["scene_label"], "chart_note", align="center", lines=2)
    first = {}
    for i, o in enumerate(A["outcomes"]):
        ry = by + 1 + i * 12.5
        lay.line(g, f"run{i}", [(xa + 62, by + 29), (xa + 92, ry), (xa + 165, ry)], color="grey", width=0.6,
                 arrow="end")
        shape, col = ("circle", "blue") if o == "S" else ("cross", "wine")
        lay.marker(g, f"run{i}_outcome", xa + 175, ry, shape, 8, col)
        if o not in first:
            first[o] = i
            lab = A["legend_success"] if o == "S" else A["legend_failure"]
            lay.text(g, f"legend_{o}", xa + 184, ry, 80, lab, "chart_note", weight="bold", color=col,
                     valign="middle", lines=1, h=s["chart_note"] * 1.2 * PT)
    lay.text(g, "runs_caption", xa, by + 66, wa + 10, subst(A["caption"], nums), "chart_note", color="grey")
    lay.line(g, "sep1", [(345, top), (345, top + 125)], color="rule", width=0.4)
    # cell B: one pair
    B = c["pair"]
    xb, wb = 360, 230
    lay.text(g, "pair_head", xb, top, wb + 10, B["head"], "method_head", weight="bold", lines=1)
    yb = top + 26
    lay.text(g, "pair_axis", xb + 98, yb - 9, 140, B["axis"] + " \u2192", "chart_note", color="grey", lines=1)
    for j, (lab, ln, col) in enumerate(((B["bar_failure"], 105, "wine"), (B["bar_success"], 55, "blue"))):
        yy = yb + 8 + j * 15
        lay.text(g, f"pair_label{j}", xb, yy, 92, lab, "chart_note", align="right", valign="middle", lines=1,
                 h=s["chart_note"] * 1.2 * PT)
        lay.rect(g, f"pair_bar{j}", xb + 98, yy - 5, ln, 10, fill=col)
    lay.text(g, "pair_text", xb, yb + 38, wb, B["text"], "method")
    lay.line(g, "sep2", [(605, top), (605, top + 92)], color="rule", width=0.4)
    # cell C: AUROC
    C = c["auroc"]
    xc, wc = 620, 196
    lay.text(g, "auroc_key", xc, top - 4, wc, C["key"], "key", weight="bold", color="wine", lines=1)
    lay.text(g, "auroc_text", xc, top + 23, wc, C["text"], "method")
    # data scope line under cells B and C
    lay.text(g, "scope", xb, top + 100, 816 - xb, subst(c["scope"], nums), "chart_note", color="ink")


def layout(content):
    meta = content["meta"]
    resolve_sets(content)
    nums = Numbers(content["numbers"])
    lay = L(meta)
    hd = content["header"]
    W = meta["page_mm"][0]
    mg = meta["margin_mm"]
    s = meta["sizes_pt"]
    y = mg + 14
    th = lay.text("header", "title", mg, y, W - 2 * mg, hd["title"], "title", weight="bold", color="wine",
                  align="center", lines=1)
    y += th + 6
    sh = lay.text("header", "subtitle", mg, y, W - 2 * mg, hd["subtitle"], "subtitle", align="center", lines=1)
    y += sh + 10
    authors = " \u00b7 ".join(hd["authors"] + [hd["course"]])
    lay.text("header", "authors", mg, y, W - 2 * mg, authors, "authors", align="center", lines=1)
    lay.line("header", "rule", [(mg, mg + 133), (W - mg, mg + 133)], color="wine", width=1.5)
    method(lay, content["method"], nums)
    b = meta["bands_mm"]
    rows_y = [mg + b["header"] + b["gap"] + b["method"] + b["gap"],
              mg + b["header"] + b["gap"] + b["method"] + b["gap"] + b["row"] + b["gap"]]
    cols_x = [mg, mg + meta["column_mm"] + meta["gutter_mm"]]
    for i, p in enumerate(content["panels"]):
        panel(lay, p, cols_x[i % 2], rows_y[i // 2], nums)
    cy = rows_y[1] + b["row"] + b["gap"]
    c = content["conclusion"]
    lay.rect("conclusion", "band", mg, cy, W - 2 * mg, 68, fill="yellow", radius=3)
    hh = lay.text("conclusion", "sentence", mg + 15, cy + 6, W - 2 * mg - 30, c["sentence"], "conclusion",
                  weight="bold")
    lay.text("conclusion", "limit", mg + 15, cy + 6 + hh + 3, W - 2 * mg - 30, c["limit"], "limit")
    lay.text("footer", "footer", mg, cy + 74, W - 2 * mg, c["footer"], "footer", color="grey", align="center")
    return lay.items, nums


# ------------------------------------------------------------------------------------------------ check


def read_row(spec):
    path = REPO / spec["file"]
    with open(path, newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if all(r.get(k) == v for k, v in spec["key"].items())]
    if len(rows) != 1:
        raise ValueError(f"{spec['file']} {spec['key']}: {len(rows)} rows match (need 1)")
    return rows[0]


def macros():
    out = {}
    for f in MACRO_FILES:
        for m in re.finditer(r"\\VthreeDef\{([^}]*)\}\{(v|lo|hi|np|ns)\}\{(.*?)\}(?: %|$)",
                             (REPO / f).read_text(), re.M):
            v = m.group(3).replace("$", "").replace("{,}", ",").replace("-", MINUS)
            out[(m.group(1), m.group(2))] = (v, f)
    return out


def check(content, items, nums):
    errors, notes = [], []
    mac = macros()

    def cmp_macro(nid, e, macro_id):
        for fld in ("v", "lo", "hi", "np", "ns"):
            if (macro_id, fld) not in mac:
                if fld == "v":
                    errors.append(f"{nid}: macro {macro_id} not found")
                continue
            if fld in ("lo", "hi") and "ci_lo" not in e:
                continue
            if fld in ("np", "ns") and ("n_pairs" if fld == "np" else "n_scenes") not in e:
                continue
            mine = nums.disp(nid, fld)
            theirs, f = mac[(macro_id, fld)]
            if mine != theirs:
                errors.append(f"{nid}: display {mine} != macro {macro_id}.{fld} {theirs} ({f})")
        notes.append(f"{nid}: equals macro {macro_id} ({nums.disp(nid)})")

    for nid, e in content["numbers"].items():
        if "source" not in e:
            d = e["derived"]
            notes.append(f"{nid}: derived ({d['op']} over {', '.join(d.get('of', [d.get('a'), d.get('b')]))}) "
                         f"= {nums.disp(nid)}")
            if "macro" in e:
                cmp_macro(nid, e, e["macro"])
            continue
        src = e["source"]
        try:
            r = read_row(src)
        except Exception as ex:  # noqa: BLE001
            errors.append(f"{nid}: {ex}")
            continue
        if "regex" in src:  # a design constant written inside a text cell (e.g. 'm_last5')
            mt = re.search(src["regex"], r[src["column"]])
            cell = float(mt.group(1)) if mt else float("nan")
        else:
            cell = float(r[src["column"]])
        if cell != e["value"]:
            errors.append(f"{nid}: content {e['value']!r} != table {cell!r} ({src['file']} {src['column']})")
        if "ci_column" in src:
            got = [float(t) for t in re.findall(r"-?\d+\.\d+", r[src["ci_column"]].replace("np.float64", ""))]
            if got != [e["ci_lo"], e["ci_hi"]]:
                errors.append(f"{nid}: interval {[e['ci_lo'], e['ci_hi']]} != table {got}")
        for fld, col in (("ci_lo", "ci_lo_column"), ("ci_hi", "ci_hi_column"), ("n_pairs", "n_pairs_column"),
                         ("n_scenes", "n_scenes_column")):
            if col in src:
                tv = float(r[src[col]])
                if fld not in e or float(e[fld]) != tv:
                    errors.append(f"{nid}: {fld} content {e.get(fld)!r} != table {tv!r}")
        if "cross_check" in e:
            cc = e["cross_check"]
            cv = float(read_row(cc)[cc["column"]]) * cc.get("scale", 1)
            if abs(cv - nums.scaled(nid)) > 1e-9:
                errors.append(f"{nid}: cross-check {cc['file']} gives {cv!r}, content {nums.scaled(nid)!r}")
            else:
                notes.append(f"{nid}: cross-check {cc['file']} agrees ({cv!r})")
        if "macro" in src:
            cmp_macro(nid, e, src["macro"])
    # numbers typed into the copy: every digit in a copy string must come from {n:...} or an allowed literal
    lit = content["meta"]["literal_numbers"]
    allowed = sorted(lit["substrings"], key=len, reverse=True)

    def copy_strings(o, path):
        if isinstance(o, str):
            yield path, o
        elif isinstance(o, list):
            for i, v in enumerate(o):
                yield from copy_strings(v, f"{path}[{i}]")
        elif isinstance(o, dict):
            for k, v in o.items():
                if k.startswith("_") or k in lit["id_fields"]:
                    continue
                yield from copy_strings(v, f"{path}.{k}")

    for part in ("header", "method", "panels", "conclusion"):
        for path, t in copy_strings(content[part], part):
            if t in lit["whole_strings"]:
                continue
            t2 = re.sub(r"\{n:[^}]*\}", " ", t)
            for a in allowed:
                t2 = t2.replace(a, " ")
            if re.search(r"\d", t2):
                errors.append(f"{path}: digits typed into the copy ({t!r}); use {{n:ID}} or meta.literal_numbers")
            t3 = t2
            for a in lit["number_word_phrases"]:
                t3 = t3.replace(a, " ")
            if re.search(NUMBER_WORDS, t3, re.I):
                errors.append(f"{path}: number word typed into the copy ({t!r}); use {{n:ID}} or meta.literal_numbers")
    # type sizes, fit, page
    rules = content["meta"]["size_rules_pt"]
    W, H = content["meta"]["page_mm"]
    smallest = min(it["size"] for it in items if it["kind"] == "text")
    for it in items:
        if it["kind"] == "text":
            if it["size"] < rules["floor"]:
                errors.append(f"{it['name']}: {it['size']} pt below the floor {rules['floor']}")
            if it["role"] in rules:
                lo, hi = rules[it["role"]]
                if not lo <= it["size"] <= hi:
                    errors.append(f"{it['name']}: {it['size']} pt outside {lo}-{hi} for role {it['role']}")
            k = n_lines(it["text"], it["w"], it["size"], it["weight"] == "bold")
            if k * it["lead"] * PT > it["h"] + 0.5:
                errors.append(f"{it['name']}: estimated {k} lines ({k * it['lead'] * PT:.1f} mm) > box {it['h']} mm")
            x0, y0, x1, y1 = it["x"], it["y"], it["x"] + it["w"], it["y"] + it["h"]
            if it["valign"] == "middle":
                y0, y1 = it["y"] - it["h"] / 2, it["y"] + it["h"] / 2
        elif it["kind"] == "rect":
            x0, y0, x1, y1 = it["x"], it["y"], it["x"] + it["w"], it["y"] + it["h"]
        elif it["kind"] == "line":
            xs, ys = [p[0] for p in it["pts"]], [p[1] for p in it["pts"]]
            x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        else:
            x0, y0, x1, y1 = it["x"] - it["d"], it["y"] - it["d"], it["x"] + it["d"], it["y"] + it["d"]
        if x0 < 0 or y0 < 0 or x1 > W or y1 > H:
            errors.append(f"{it['name']}: outside the page")
    band = next(it for it in items if it["name"] == "conclusion/band")
    for it in items:
        if it["kind"] == "text" and it["group"] == "conclusion":
            k = n_lines(it["text"], it["w"], it["size"], it["weight"] == "bold")
            if it["y"] + k * it["lead"] * PT > band["y"] + band["h"] + 0.5:
                errors.append(f"{it['name']}: runs below the conclusion band")
    boxes = []
    for it in items:
        if it["kind"] == "text":
            k = n_lines(it["text"], it["w"], it["size"], it["weight"] == "bold")
            hh = k * it["lead"] * PT
            y0 = it["y"] - hh / 2 if it["valign"] == "middle" else it["y"]
            tw = min(it["w"], max(width_mm(line, it["size"], it["weight"] == "bold")
                                  for line in plain(it["text"]).split("\n")))
            x0 = {"left": it["x"], "right": it["x"] + it["w"] - tw, "center": it["x"] + (it["w"] - tw) / 2}[it["align"]]
            boxes.append((it["name"], x0, y0, x0 + tw, y0 + hh * 0.92))
    for i, a_ in enumerate(boxes):
        for b_ in boxes[i + 1:]:
            if a_[1] < b_[3] and b_[1] < a_[3] and a_[2] < b_[4] and b_[2] < a_[4]:
                errors.append(f"text boxes overlap (estimate): {a_[0]} and {b_[0]}")
    words = 0
    for it in items:
        if it["kind"] == "text" and it["role"] in content["meta"]["body_roles"]:
            words += len([w for w in plain(it["text"]).replace("\u2013", " ").split() if re.search(r"\w", w)])
    lo, hi = content["meta"]["body_words_target"]
    if not lo <= words <= hi:
        errors.append(f"body words {words} outside {lo}-{hi}")
    return errors, notes, words, smallest


# ------------------------------------------------------------------------------------------------ LaTeX renderer

TEX_SPECIAL = {"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
               "~": r"\textasciitilde{}", "^": r"\textasciicircum{}", "\\": r"\textbackslash{}",
               "\u2192": r"$\rightarrow$", "\u2190": r"$\leftarrow$"}


def tex_escape(s):
    out, buf = [], ""
    for ch in s:
        cjk = "\u4e00" <= ch <= "\u9fff"
        if cjk:
            buf += ch
            continue
        if buf:
            out.append(r"{\cjk " + buf + "}")
            buf = ""
        out.append(TEX_SPECIAL.get(ch, ch))
    if buf:
        out.append(r"{\cjk " + buf + "}")
    return "".join(out)


def tex_inline(text):
    parts = re.split(r"(\*\*.+?\*\*|==.+?==|\u03c0_\{[^}]*\}|\u03c0)", text)
    out = []
    for p in parts:
        if p.startswith("**") and p.endswith("**") and len(p) > 4:
            out.append(r"\textbf{" + tex_inline(p[2:-2]) + "}")
        elif p.startswith("==") and p.endswith("==") and len(p) > 4:
            out.append(r"\textbf{\color{wine}" + tex_inline(p[2:-2]) + "}")
        elif p.startswith("\u03c0_{"):
            out.append(r"$\pi_{" + p[3:-1] + "}$")
        elif p == "\u03c0":
            out.append(r"$\pi$")
        else:
            out.append(tex_escape(p))
    return "".join(out)


def tex_render(items, content, src_rel):
    W, H = content["meta"]["page_mm"]
    cols = content["meta"]["colors"]

    def Y(y):
        return f"{H - y:.2f}"

    L_ = [
        "% poster_v5.tex -- A0 portrait poster, draft v5 (four research questions).",
        f"% WRITTEN BY complementarity/scripts/make_poster.py from {src_rel}; numbers come from that file and",
        "% are rounded once by the generator. Edit by hand if needed, but the content file is the source.",
        "% Build: complementarity/local/tex/bin/tectonic -X compile docs/poster/poster_v5.tex",
        "% Coordinates: millimetres; every primitive is one commented node or path; y = 1189 - (mm from the top).",
        r"\documentclass{article}",
        r"\usepackage[paperwidth=841mm,paperheight=1189mm,margin=0mm]{geometry}",
        r"\usepackage{fontspec}",
        r"\setmainfont{texgyreheros}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,"
        r"ItalicFont=*-italic,BoldItalicFont=*-bolditalic]",
        r"\usepackage{unicode-math}",
        r"\setmathfont{latinmodern-math.otf}",
        r'\setmathfont{texgyreheros-regular.otf}[range={up/num,"2B,"2212,"2E,"2C}]',
        r"\usepackage{xcolor}",
        r"\usepackage[most]{tcolorbox}% loads TikZ",
        r"\usetikzlibrary{arrows.meta}",
        r"% authors' names: subset of Noto Sans CJK TC (SIL OFL 1.1), see fonts/README.md",
        r"\newfontfamily\cjk{NotoSansCJKtc-Regular-subset.otf}[Path=fonts/]",
        r"\pagestyle{empty}",
        r"\setlength{\parindent}{0pt}",
    ]
    for k, v in cols.items():
        L_.append(rf"\definecolor{{{k}}}{{HTML}}{{{v}}}")
    L_ += [r"\begin{document}", r"\begin{tikzpicture}[x=1mm,y=1mm]",
           rf"\useasboundingbox (0,0) rectangle ({W},{H});"]
    group = None
    for it in items:
        g = it["group"].split("/")[0]
        if g != group:
            group = g
            L_.append(f"% ===================================================== {group}")
        L_.append(f"% {it['name']}")
        k = it["kind"]
        if k == "rect":
            opts = []
            if it["fill"]:
                opts.append(f"fill={it['fill']}")
            if it["stroke"]:
                opts.append(f"draw={it['stroke']}, line width={it['stroke_w']}mm")
            if it["radius"]:
                opts.append(f"rounded corners={it['radius']}mm")
            cmd = r"\path" if not it["stroke"] else r"\draw"
            if not it["stroke"] and it["fill"]:
                cmd = r"\fill"
            L_.append(f"{cmd}[{', '.join(opts)}] ({it['x']:.2f},{Y(it['y'])}) rectangle "
                      f"({it['x'] + it['w']:.2f},{Y(it['y'] + it['h'])});")
        elif k == "line":
            opts = [f"draw={it['color']}", f"line width={it['width']}mm"]
            if it["dash"]:
                opts.append(f"{it['dash']}, dash pattern=on 3mm off 2mm")
            if it["arrow"]:
                opts.append("-{Stealth[length=3.5mm,width=3mm]}")
            pts = " -- ".join(f"({x:.2f},{Y(y)})" for x, y in it["pts"])
            L_.append(rf"\draw[{', '.join(opts)}] {pts};")
        elif k == "marker":
            x, y, r, c = it["x"], float(Y(it["y"])), it["d"] / 2, it["color"]
            sh = it["shape"]
            if it.get("open") and sh == "square":
                r *= 0.9
                L_.append(rf"\draw[draw={c}, line width=1.1mm] ({x - r + 0.55:.2f},{y - r + 0.55:.2f}) rectangle "
                          rf"({x + r - 0.55:.2f},{y + r - 0.55:.2f});")
            elif it.get("open"):
                raise ValueError(f"open marker shape {sh} not implemented")
            elif sh == "circle":
                L_.append(rf"\filldraw[fill={c}, draw=white, line width=0.6mm] ({x:.2f},{y:.2f}) circle ({r:.2f});")
            elif sh == "square":
                r *= 0.9
                L_.append(rf"\filldraw[fill={c}, draw=white, line width=0.6mm] ({x - r:.2f},{y - r:.2f}) rectangle "
                          rf"({x + r:.2f},{y + r:.2f});")
            elif sh == "triangle":
                r *= 1.15
                L_.append(rf"\filldraw[fill={c}, draw=white, line width=0.6mm] ({x:.2f},{y + r:.2f}) -- "
                          rf"({x - 0.87 * r:.2f},{y - 0.5 * r:.2f}) -- ({x + 0.87 * r:.2f},{y - 0.5 * r:.2f}) -- cycle;")
            elif sh == "diamond":
                r *= 1.2
                L_.append(rf"\filldraw[fill={c}, draw=white, line width=0.6mm] ({x:.2f},{y + r:.2f}) -- "
                          rf"({x - r:.2f},{y:.2f}) -- ({x:.2f},{y - r:.2f}) -- ({x + r:.2f},{y:.2f}) -- cycle;")
            elif sh == "cross":
                L_.append(rf"\draw[draw={c}, line width=1.6mm] ({x - r:.2f},{y - r:.2f}) -- ({x + r:.2f},{y + r:.2f}) "
                          rf"({x - r:.2f},{y + r:.2f}) -- ({x + r:.2f},{y - r:.2f});")
        elif k == "text":
            anchor = "north west" if it["valign"] == "top" else "west"
            align = {"left": "flush left", "center": "flush center", "right": "flush right"}[it["align"]]
            font = rf"\fontsize{{{it['size']}}}{{{it['lead']}}}\selectfont"
            if it["weight"] == "bold":
                font += r"\bfseries"
            body = tex_inline(it["text"])
            L_.append(rf"\node[anchor={anchor}, inner sep=0pt, outer sep=0pt, text width={it['w']:.2f}mm, "
                      rf"align={align}, text={it['color']}, font={font}] at ({it['x']:.2f},{Y(it['y'])}) {{{body}}};")
    L_ += [r"\end{tikzpicture}", r"\end{document}", ""]
    return "\n".join(L_)


# ------------------------------------------------------------------------------------------------ main


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--content", default=str(CONTENT))
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dump-layout")
    ap.add_argument("--tex")
    a = ap.parse_args()
    content = json.loads(Path(a.content).read_text())
    items, nums = layout(content)
    rc = 0
    if a.check:
        errors, notes, words, smallest = check(content, items, nums)
        for n in notes:
            print("ok   ", n)
        print(f"body words: {words}; smallest type size: {smallest} pt; primitives: {len(items)}")
        for e in errors:
            print("FAIL ", e)
        print("check:", "FAILED" if errors else "passed")
        rc = 1 if errors else 0
    if a.dump_layout:
        Path(a.dump_layout).write_text(json.dumps(items, ensure_ascii=False, indent=1))
    if a.tex:
        try:
            rel = str(Path(a.content).resolve().relative_to(REPO))
        except ValueError:
            rel = Path(a.content).name
        Path(a.tex).write_text(tex_render(items, content, rel))
    return rc


if __name__ == "__main__":
    sys.exit(main())
