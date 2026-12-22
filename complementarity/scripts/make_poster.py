#!/usr/bin/env python3
"""A0 poster (four research questions): one content file, one layout, renderers.

    python3 -B complementarity/scripts/make_poster.py --check                 # sources, words, type sizes, fit
    python3 -B complementarity/scripts/make_poster.py --dump-layout OUT.json  # the primitive list as JSON
    python3 -B complementarity/scripts/make_poster.py --tex    # writes docs/poster/poster.tex (or --tex PATH)
    python3 -B complementarity/scripts/make_poster.py --pptx   # writes docs/poster.pptx (or --pptx PATH)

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
        (also interval ends and counts; a JSON source is read at its 'json_path'); cross-checks and report macros
        (docs/report/*_numbers.tex, including gfl_numbers.tex) where given;
        (2) English body words counted; (3) every text primitive at or above the type-size floor and inside the
        role's range; (4) estimated line count of every text box fits its height (Helvetica metrics); (5) every
        primitive inside the page; (6) the PowerPoint package built in memory (see verify_pptx: parts, content types,
        relationships, slide size, child order and attributes against OOXML_ORDER, every primitive once with its
        geometry, size, weight, colour and text), and docs/poster.pptx, if present, equal to it part by
        part. Exit status 1 on any failure.
--pptx:  a single-slide .pptx (Office Open XML written with zipfile; no office library): text boxes, preset shapes,
        connectors and one freeform per polyline, grouped by the layout's group paths, named by primitive.
Python standard library only; deterministic.
"""
import argparse
import csv
import io
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CONTENT = REPO / "docs/poster/poster_content.json"
TEX_OUT = REPO / "docs/poster/poster.tex"
PPTX_OUT = REPO / "docs/poster.pptx"
MACRO_FILES = ["docs/report/v3_numbers.tex", "docs/report/v3_progress_numbers.tex", "docs/report/v4_numbers.tex",
               "docs/report/v4d_numbers.tex", "docs/report/gf_numbers.tex", "docs/report/qa_numbers.tex",
               "docs/report/qb_numbers.tex", "docs/report/gfl_numbers.tex", "docs/report/qs_numbers.tex"]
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
        self.mac = None  # report macros, read when a "m:ID" number is used
        self.used_macros = set()

    def macro(self, mid, field):
        """Printed string of a report macro (docs/report/*_numbers.tex)."""
        if self.mac is None:
            self.mac = macros()
        self.used_macros.add(mid)
        if field == "ci":
            return f"{self.macro(mid, 'lo')}, {self.macro(mid, 'hi')}"
        return self.mac[(mid, field)][0]

    def macro_float(self, mid, field):
        return float(self.macro(mid, field).replace(MINUS, "-").replace("+", "").replace("%", "").replace(",", ""))

    def scaled(self, nid):
        """Unrounded value on the display scale (after scale and negation)."""
        if nid.startswith("m:"):
            return self.macro_float(nid[2:], "v")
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
        if nid.startswith("m:"):
            return self.macro_float(nid[2:], "lo"), self.macro_float(nid[2:], "hi")
        e = self.spec[nid]
        lo, hi = e["ci_lo"] * e.get("scale", 1), e["ci_hi"] * e.get("scale", 1)
        if e.get("negate"):
            lo, hi = -hi, -lo
        return lo, hi

    def disp(self, nid, field="v"):
        if nid.startswith("m:"):
            return self.macro(nid[2:], field)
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
            rows = next(b["rows"] for b in panels[pid]["blocks"] if b["kind"] == "dumbbell")
            d["of"] = [r[key] for r in rows]


def subst(text, nums):
    def rep(m):
        nid, field = m.group(1), m.group(2) or "v"
        return nums.disp(nid, field)
    text = re.sub(r"\{m:([^{}|]+)(?:\|([a-z]+))?\}", lambda m: nums.macro(m.group(1), m.group(2) or "v"), text)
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
    """Estimated line count; words inside **bold** or ==wine bold== marks are measured as bold."""
    lines = 0
    for para in text.split("\n"):
        words = []
        for k, part in enumerate(re.split(r"\*\*|==", para)):
            b = bold or k % 2 == 1
            for j, word in enumerate(plain(part).split(" ")):
                if j == 0 and words:  # the mark ends or begins inside a word
                    words[-1] += width_mm(word, size, b)
                else:
                    words.append(width_mm(word, size, b))
        space = width_mm(" ", size, bold)
        lines += 1
        cur = None
        for ww in words:
            if cur is None or cur + space + ww <= w:
                cur = ww if cur is None else cur + space + ww
            else:
                lines += 1
                cur = ww
    return lines


# ------------------------------------------------------------------------------------------------ layout


class L:
    def __init__(self, meta):
        self.items = []
        self.meta = meta
        self.names = set()
        self.overfull = []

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
    label_w, right_w = 104, 108
    x0, x1 = x + label_w + 6, x + w - right_w - 6
    ax = fig["axis"]
    X = axis_x(ax, x0, x1)
    note_h = n_lines(fig["note"], w, m["chart_note"]) * m["chart_note"] * 1.2 * PT
    status = fig.get("status")
    status_h = n_lines(status, w, m["chart_note"]) * m["chart_note"] * 1.2 * PT if status else 0
    title_h = n_lines(subst(ax["title"], nums), x1 - x0, m["axis_title"]) * m["axis_title"] * 1.2 * PT
    y_top = y + 25
    y_axis = y + h - note_h - status_h - title_h - 22
    rows = fig["rows"]
    pitch = (y_axis - y_top) / len(rows)
    ser = {s["key"]: s for s in fig["series"]}
    rcs = fig["right_columns"]
    cw = right_w / len(rcs)
    for c, rc in enumerate(rcs):
        lay.text(g, f"col{c}_head", x + w - right_w + c * cw, y_top - 25, cw - 1, rc["head"], "chart_note", weight="bold",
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
        for c, rc in enumerate(rcs):
            lay.text(g, f"row{i}_col{c}", x + w - right_w + c * cw, cy, cw - 1, nums.disp(r[rc["key"]]), "value",
                     align="right", valign="middle", lines=1, h=m["value"] * 1.2 * PT)
        if i == fig["direct_label_row"]:
            lh = m["chart_note"] * 1.2 * PT
            s = ser["lookup"]
            tw = width_mm(s["label"], m["chart_note"], True) + 1
            lay.label_bg(g, "direct_lookup_bg", X(va) - 7 - tw, cy - 14.5, tw, lh)
            lay.text(g, "direct_lookup", X(va) - 7 - tw, cy - 14.5, tw, s["label"], "chart_note", weight="bold",
                     color=s["color"], align="right", lines=1)
            s = ser["actprobe"]
            tw = width_mm(s["label"], m["chart_note"], True) + 1
            lay.label_bg(g, "direct_actprobe_bg", X(vb) + 6, cy - 14.5, tw, lh)
            lay.text(g, "direct_actprobe", X(vb) + 6, cy - 14.5, tw, s["label"], "chart_note", weight="bold",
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


def fig_diff_rows(lay, g, fig, x, y, w, h, nums):
    """Differences with intervals against zero; values stand in a column at the right, the shaded band is the threshold."""
    m = lay.meta["sizes_pt"]
    ax = fig["axis"]
    x0, x1 = x + 122, x + w - 82
    X = axis_x(ax, x0, x1)
    title, note = subst(ax["title"], nums), subst(fig["note"], nums)
    title_h = (n_lines(title, w, m["axis_title"]) + n_lines(note, w, m["chart_note"])) * line_h(m["axis_title"])
    y_top, y_axis = y + 14, y + h - title_h - 19
    t = nums.scaled(fig["threshold"])
    lay.rect(g, "threshold_band", X(-t), y_top, X(t) - X(-t), y_axis - y_top, fill="pale")
    for v in ax["ticks"]:
        lay.line(g, f"grid_{v}", [(X(v), y_top), (X(v), y_axis)], color="rule", width=0.3)
        lay.line(g, f"tick_{v}", [(X(v), y_axis), (X(v), y_axis + 3)], color="ink", width=0.5)
        lay.text(g, f"ticklabel_{v}", X(v) - 20, y_axis + 4.5, 40, fmt_num(float(v), 0, signed=True), "tick", align="center", lines=1)
    lay.line(g, "axis", [(x0, y_axis), (x1, y_axis)], color="ink", width=0.5)
    lay.line(g, "ref_line", [(X(0), y_top - 2), (X(0), y_axis)], color="grey", width=0.7, dash="dashed")
    lay.text(g, "hint_left", X(0) - 113, y_top - 12, 110, "\u2190 " + ax["left_hint"], "chart_note", color="grey", align="right", lines=1)
    lay.text(g, "hint_right", X(0) + 3, y_top - 12, 110, ax["right_hint"] + " \u2192", "chart_note", color="grey", lines=1)
    lay.text(g, "axis_title", x, y_axis + 17, w, title, "axis_title", align="center")
    lay.text(g, "note", x, y_axis + 17 + n_lines(title, w, m["axis_title"]) * line_h(m["axis_title"]), w, note, "chart_note",
             color="grey", align="center")
    pitch = (y_axis - y_top) / len(fig["rows"])
    for i, r in enumerate(fig["rows"]):
        cy = y_top + pitch * (i + 0.5)
        gi = f"{g}/row{i}"
        lay.text(gi, "label", x, cy, 120, subst(r["label"], nums), "row_label", valign="middle", lines=1, h=line_h(m["row_label"]))
        lo, hi = nums.ci_scaled(r["number"])
        lay.line(gi, "ci", [(X(lo), cy), (X(hi), cy)], color=r["color"], width=1.4)
        for end, xv in (("lo", lo), ("hi", hi)):
            lay.line(gi, f"ci_cap_{end}", [(X(xv), cy - 3), (X(xv), cy + 3)], color=r["color"], width=1.4)
        lay.marker(gi, "point", X(nums.scaled(r["number"])), cy, r["shape"], 8.5, r["color"])
        lay.text(gi, "value", x + w - 80, cy, 79, f"**{nums.disp(r['number'])}** [{nums.disp(r['number'], 'ci')}]", "value",
                 color=r["color"], align="right", valign="middle", lines=1, h=line_h(m["value"]))


def line_h(size):
    return size * 1.2 * PT


def fig_far_near(lay, g, fig, x, y, w, h, nums):
    """Per row: AUROC on all pairs, on pairs that moved very differently and, with its interval, on matched pairs."""
    m = lay.meta["sizes_pt"]
    label_w, right_w = 118, 46
    x0, x1 = x + label_w + 4, x + w - right_w - 6
    ax = fig["axis"]
    X = axis_x(ax, x0, x1)
    title = subst(ax["title"], nums)
    title_h = n_lines(title, w, m["axis_title"]) * line_h(m["axis_title"])
    lx = x  # legend line
    for k, sr in enumerate(fig["series"]):
        lab = subst(sr["label"], nums)
        lay.marker(g, f"legend{k}", lx + 4, y + 5.5, sr["shape"], sr["d"], sr["color"])
        tw = width_mm(lab, m["chart_note"], True) + 2
        lay.text(g, f"legend{k}_label", lx + 11, y, tw, lab, "chart_note", weight="bold", color=sr["color"], lines=1)
        lx += tw + 20
    y_top = y + 26
    y_axis = y + h - title_h - 19
    lay.text(g, "lost_head", x + w - right_w - 14, y_top - 13, right_w + 14, fig["right_head"], "chart_note", weight="bold",
             align="right", lines=1)
    for t in ax["ticks"]:
        lay.line(g, f"grid_{t}", [(X(t), y_top), (X(t), y_axis)], color="rule", width=0.3)
        lay.line(g, f"tick_{t}", [(X(t), y_axis), (X(t), y_axis + 3)], color="ink", width=0.5)
        lay.text(g, f"ticklabel_{t}", X(t) - 20, y_axis + 4.5, 40, fmt_num(float(t), 0), "tick", align="center", lines=1)
    lay.line(g, "axis", [(x0, y_axis), (x1, y_axis)], color="ink", width=0.5)
    lay.line(g, "ref_line", [(X(50), y_top - 2), (X(50), y_axis)], color="grey", width=0.7, dash="dashed")
    lay.text(g, "ref_label", X(50) - 14, y_top - 13, 75, ax["ref_label"], "chart_note", color="grey", lines=1)
    lay.text(g, "axis_title", x, y_axis + 17, w, title, "axis_title", align="center")
    pitch = (y_axis - y_top) / len(fig["rows"])
    for i, r in enumerate(fig["rows"]):
        cy = y_top + pitch * (i + 0.5) + 4
        gi = f"{g}/row{i}"
        if r.get("band"):
            lay.rect(gi, "band", x, cy - pitch / 2 - 4, w, pitch, fill="pale")
            for t in ax["ticks"]:
                lay.line(gi, f"grid_{t}", [(X(t), cy - pitch / 2 - 4), (X(t), cy + pitch / 2 - 4)], color="rule", width=0.3)
        if r.get("band"):
            lay.line(gi, "ref", [(X(50), cy - pitch / 2 - 4), (X(50), cy + pitch / 2 - 4)], color="grey", width=0.7, dash="dashed")
        lay.text(gi, "label", x + 1, cy, label_w, r["label"], "row_label", weight="bold" if not r.get("band") else "normal",
                 valign="middle", lines=1, h=line_h(m["row_label"]))
        va, vn, vf = (nums.scaled(r[k]) for k in ("all", "near", "far"))
        lo, hi = nums.ci_scaled(r["near"])
        lay.line(gi, "link", [(X(vn), cy), (X(vf), cy)], color="rule", width=1.4)
        lay.line(gi, "ci", [(X(lo), cy), (X(hi), cy)], color="wine", width=1.4)
        for sr, v in zip(fig["series"], (vn, va, vf)):
            lay.marker(gi, sr["key"], X(v), cy, sr["shape"], sr["d"], sr["color"])
            lab = nums.disp(r[sr["key"]])
            tw = width_mm(lab, m["value"], True) + 1
            lay.text(gi, sr["key"] + "_value", X(v) - tw / 2, cy - 15.5, tw, lab, "value", weight="bold", color=sr["color"],
                     align="center", lines=1)
        lay.text(gi, "lost", x + w - right_w, cy, right_w - 1, subst(r["lost"], nums), "value", weight="bold", align="right",
                 valign="middle", lines=1, h=line_h(m["value"]))


def fig_pairs(lay, g, fig, x, y, w, h, nums):
    """Compact interval rows with the schematic of the pairing; used at half width."""
    m = lay.meta["sizes_pt"]
    ax = fig["axis"]
    X = axis_x(ax, x + 4, x + w - 6)
    title = subst(ax["title"], nums)
    title_h = n_lines(title, w, m["axis_title"]) * line_h(m["axis_title"])
    y_axis = y + h - title_h - 19
    pitch = (y_axis - y) / len(fig["rows"])
    for t in ax["ticks"]:
        lay.line(g, f"tick_{t}", [(X(t), y_axis), (X(t), y_axis + 3)], color="ink", width=0.5)
        lay.text(g, f"ticklabel_{t}", X(t) - 20 if t != ax["ticks"][0] else X(t) - 6, y_axis + 4.5, 40 if t != ax["ticks"][0] else 20,
                 fmt_num(float(t), 0), "tick", align="center" if t != ax["ticks"][0] else "left", lines=1)
    lay.line(g, "axis", [(x, y_axis), (x + w, y_axis)], color="ink", width=0.5)
    lay.text(g, "axis_title", x, y_axis + 17, w, title, "axis_title", align="center")
    for i, r in enumerate(fig["rows"]):
        yy = y + pitch * i
        gi = f"{g}/row{i}"
        sketch_pair(lay, gi, r["sketch"], x, yy + 2)
        lay.text(gi, "label", x + 46, yy, w - 46, r["label"], "row_label", weight="bold", lines=1)
        lay.text(gi, "note", x + 46, yy + line_h(m["row_label"]), w - 46, subst(r["note"], nums), "row_note", color="grey", lines=1)
        cy = yy + min(pitch - 8, 40)
        lo, hi = nums.ci_scaled(r["number"])
        v = nums.scaled(r["number"])
        lay.line(gi, "ref", [(X(50), cy - 6), (X(50), cy + 6)], color="grey", width=0.7)
        lay.line(gi, "ci", [(X(lo), cy), (X(hi), cy)], color=r["color"], width=1.4)
        for end, xv in (("lo", lo), ("hi", hi)):
            lay.line(gi, f"ci_cap_{end}", [(X(xv), cy - 3.5), (X(xv), cy + 3.5)], color=r["color"], width=1.4)
        lay.marker(gi, "point", X(v), cy, r["shape"], 9, r["color"])
        txt = f"**{nums.disp(r['number'])}** [{nums.disp(r['number'], 'ci')}]"
        tw = width_mm(plain(txt), m["value"], True) + 4
        lay.text(gi, "value", min(max(X(v) - tw / 2, x), x + w - tw), cy - 16, tw, txt, "value", color=r["color"], lines=1)


def fig_curve(lay, g, fig, x, y, w, h, nums):
    """AUROC against observation time (vertical value axis); used at half width."""
    m = lay.meta["sizes_pt"]
    ax = fig["axis"]
    title_h = n_lines(subst(ax["title"], nums), w, m["axis_title"]) * line_h(m["axis_title"])
    x0, x1, y0, y1 = x + 18, x + w - 10, y + h - title_h - 19, y + 16
    X = lambda v: x0 + 8 + (v - ax["x_min"]) / (ax["x_max"] - ax["x_min"]) * (x1 - x0 - 8)
    Yv = lambda v: y0 - (v - ax["min"]) / (ax["max"] - ax["min"]) * (y0 - y1)
    lay.text(g, "head", x, y - 2, w, subst(fig["head"], nums), "chart_note", weight="bold", lines=1)
    for t in ax["ticks"]:
        lay.line(g, f"grid_{t}", [(x0, Yv(t)), (x1, Yv(t))], color="grey" if t == 50 else "rule", width=0.7 if t == 50 else 0.3,
                 dash="dashed" if t == 50 else None)
        lay.text(g, f"ticklabel_{t}", x, Yv(t), 15, fmt_num(float(t), 0), "tick", align="right", valign="middle", lines=1,
                 h=line_h(m["tick"]))
    lay.line(g, "axis", [(x0, y0), (x1, y0)], color="ink", width=0.5)
    pts = fig["points"]
    lay.line(g, "curve", [(X(p["x"]), Yv(nums.scaled(p["number"]))) for p in pts], color="wine", width=0.9)
    for i, p in enumerate(pts):
        lo, hi = nums.ci_scaled(p["number"])
        lay.line(g, f"p{i}_ci", [(X(p["x"]), Yv(lo)), (X(p["x"]), Yv(hi))], color="wine", width=1.2)
        lay.marker(g, f"p{i}", X(p["x"]), Yv(nums.scaled(p["number"])), "circle", 7.5, "wine")
        if p.get("show"):
            lay.text(g, f"p{i}_value", X(p["x"]) - 32, Yv(nums.scaled(p["number"])) - 13, 27, nums.disp(p["number"]), "value",
                     weight="bold", color="wine", align="right", lines=1)
        if p.get("tick", True):
            lay.text(g, f"p{i}_x", X(p["x"]) - 12, y0 + 4.5, 24, f"{p['x']}", "tick", align="center", lines=1)
    lay.text(g, "axis_title", x, y0 + 17, w, subst(ax["title"], nums), "axis_title", align="center")


def block_height(lay, b, w, nums):
    """Natural height of a panel block; figures give a minimum height ('h') and may grow."""
    s = lay.meta["sizes_pt"]
    k = b["kind"]
    if k == "hero":
        return n_lines(subst(b["text"], nums), w, s["hero"], True) * line_h(s["hero"])
    if k == "bullets":
        return sum(n_lines(subst(t, nums), w - 9, s["bullet"], False) * line_h(s["bullet"]) + 2.5 for t in b["items"]) - 2.5
    if k == "table":
        return len(b["rows"]) * 13.5 + 16.5
    if k == "cards":
        return 2 * b["card_h"] + 6
    if k == "note":
        return n_lines(subst(b["text"], nums), w, s["chart_note"]) * line_h(s["chart_note"])
    return b["h"]


def draw_block(lay, g, b, x, y, w, h, nums):
    s = lay.meta["sizes_pt"]
    k = b["kind"]
    if k == "hero":
        lay.text(g, "takeaway", x, y, w, subst(b["text"], nums), "hero", weight="bold")
    elif k == "bullets":
        for i, t in enumerate(b["items"]):
            t = subst(t, nums)
            lay.marker(g, f"dot{i}", x + 3, y + line_h(s["bullet"]) * 0.46, "square", 3.6, "wine")
            y += lay.text(g, f"item{i}", x + 9, y, w - 9, t, "bullet") + 2.5
    elif k == "table":
        xs = [x + w * sum(b["widths"][:c]) for c in range(len(b["widths"]))]
        lay.line(g, "top", [(x, y), (x + w, y)], color="ink", width=0.7)
        for r, cells in enumerate([b["head"]] + b["rows"]):
            yy = y + 1.5 + r * 13.5 + (1 if r else 0)
            for c, t in enumerate(cells):
                lay.text(g, f"r{r}c{c}", xs[c], yy, w * b["widths"][c] - 1, subst(t, nums), "table",
                         weight="bold" if r == 0 else "normal", align="left" if c == 0 else "center", lines=1)
            if r == 0:
                lay.line(g, "mid", [(x, y + 14), (x + w, y + 14)], color="ink", width=0.4)
        lay.line(g, "bottom", [(x, y + h), (x + w, y + h)], color="ink", width=0.7)
    elif k == "cards":
        cw, ch = (w - 6) / 2, b["card_h"]
        for i, c in enumerate(b["items"]):
            cx, cy = x + (i % 2) * (cw + 6), y + (i // 2) * (ch + 6)
            gi = f"{g}/card{i}"
            lay.rect(gi, "box", cx, cy, cw, ch, fill="pale", radius=2.5)
            lay.text(gi, "head", cx + 5, cy + 3, cw - 10, c["head"], "card_head", weight="bold", lines=1)
            tw = width_mm(c["verdict"], s["card_head"], True) + 2
            lay.text(gi, "verdict", cx + cw - 5 - tw, cy + 3, tw, c["verdict"], "card_head", weight="bold", color="wine",
                     align="right", lines=1)
            ty = cy + 3 + line_h(s["card_head"]) + 1
            if ty + lay.text(gi, "text", cx + 5, ty, cw - 10, subst(c["text"], nums), "card") > cy + ch:
                lay.overfull.append(f"{gi}/text: runs below its card")
    elif k == "note":
        lay.text(g, "text", x, y, w, subst(b["text"], nums), "chart_note", color="grey")
    elif k == "row":
        cw = (w - 15) / 2
        for i, f in enumerate(b["figures"]):
            FIGS[f["kind"]](lay, f"{g}/fig{i}", f, x + i * (cw + 15), y, cw, h, nums)
    else:
        FIGS[k](lay, g, b, x, y, w, h, nums)


FIGS = {"dumbbell": fig_dumbbell, "far_near": fig_far_near, "pairs": fig_pairs, "curve": fig_curve,
        "diff_rows": fig_diff_rows}
GROW = {"dumbbell", "far_near", "row", "diff_rows"}  # blocks that take up the space left in a column
BAR_H, BLOCK_GAP, PANEL_GAP = 24, 6, 11


def column(lay, panels, x, y, w, h, nums):
    """Panels below one another; the space left over goes to the figures, so both columns end on the same line."""
    s = lay.meta["sizes_pt"]
    used = PANEL_GAP * (len(panels) - 1)
    for p in panels:
        used += BAR_H + sum(BLOCK_GAP + block_height(lay, b, w, nums) for b in p["blocks"])
        used += BLOCK_GAP - 1 + n_lines(p["question"], w, s["question"], True) * line_h(s["question"])
    n_grow = sum(b["kind"] in GROW for p in panels for b in p["blocks"])
    extra = (h - used) / n_grow
    if extra < 0:
        lay.overfull.append(f"column {[p['id'] for p in panels]}: {-extra * n_grow:.1f} mm too tall")
    print(f"column {[p['id'] for p in panels]}: {h - used:.0f} mm shared by {n_grow} figures", file=sys.stderr)
    for p in panels:
        g = p["id"]
        lay.rect(g, "bar", x, y, w, BAR_H, fill="pink")
        lay.text(g, "bar_text", x + 8, y + BAR_H / 2, w - 16, p["bar"], "bar", weight="bold", valign="middle", lines=1,
                 h=line_h(s["bar"]))
        lay.text(g, "bar_pairs", x + w - 158, y + BAR_H / 2, 150, p["pairs"], "chart_note", align="right", valign="middle",
                 lines=1, h=line_h(s["chart_note"]))
        y += BAR_H + BLOCK_GAP - 1
        y += lay.text(g, "question", x, y, w, p["question"], "question", weight="bold", color="blue")
        for i, b in enumerate(p["blocks"]):
            y += BLOCK_GAP
            bh = block_height(lay, b, w, nums) + (extra if b["kind"] in GROW else 0)
            draw_block(lay, f"{g}/{b.get('name', b['kind'] + str(i))}", b, x, y, w, bh, nums)
            y += bh
        y += PANEL_GAP


def method(lay, c, nums, top):
    s = lay.meta["sizes_pt"]
    g = "method"
    lay.rect(g, "bar", 25, top, 791, 16, fill="pink")
    lay.text(g, "bar_label", 33, top + 8, 400, c["head"], "question", weight="bold", valign="middle", lines=1,
             h=line_h(s["question"]))
    top += 21
    s = lay.meta["sizes_pt"]
    limit = top + 108
    # cell A: motivation
    A, x, w = c["motivation"], 25, 250
    lay.text(g, "motivation_head", x, top, w, A["head"], "method_head", weight="bold", lines=1)
    if top + 16 + lay.text(g, "motivation", x, top + 16, w, subst(A["text"], nums), "method") > limit:
        lay.overfull.append(f"{g}/motivation: runs into the data line")
    lay.line(g, "sep1", [(286, top), (286, top + 105)], color="rule", width=0.4)
    # cell B: related work, and what this study adds (tinted box)
    B, x, w = c["related"], 298, 294
    lay.text(g, "related_head", x, top, w, B["head"], "method_head", weight="bold", lines=1)
    y = top + 15
    for i, t in enumerate(B["items"]):
        y += lay.text(g, f"related{i}", x, y, w, t, "chart_note") + 0.8
    y += 2
    lay.rect(g, "new_box", x - 4, y, w + 6, limit - 2 - y, fill="pale", radius=2)
    y += 2
    y += lay.text(g, "new_head", x, y, w - 4, B["new_head"], "method_head", weight="bold", color="wine", lines=1) + 0.5
    for i, t in enumerate(B["new"]):
        y += lay.text(g, f"new{i}", x, y, w - 4, t, "chart_note") + 0.8
    if y > limit - 2:
        lay.overfull.append(f"{g}/new: runs below its box")
    lay.line(g, "sep2", [(603, top), (603, top + 105)], color="rule", width=0.4)
    # cell C: AUROC, drawn for a constructed example (2 failed, 3 successful runs sorted by risk score)
    C, x, w = c["auroc"], 614, 202
    lay.text(g, "auroc_head", x, top, w, C["head"], "method_head", weight="bold", lines=1)
    h = line_h(s["chart_note"])
    for o, dx, col, shape in (("S", 0, "blue", "circle"), ("F", 96, "wine", "cross")):
        lay.marker(g, f"key_{o}", x + dx + 4, top + 23, shape, 8, col)
        lay.text(g, f"key_{o}_text", x + dx + 12, top + 23, 82, C["legend"][o], "chart_note", weight="bold", color=col,
                 valign="middle", lines=1, h=h)
    ya = top + 39
    lay.line(g, "risk_axis", [(x, ya), (x + w, ya)], color="grey", width=0.7, arrow="end")
    xs = [x + 20 + k * 38 for k in range(len(C["order"]))]
    for k, o in enumerate(C["order"]):
        lay.marker(g, f"run{k}", xs[k], ya, "circle" if o == "S" else "cross", 10, "blue" if o == "S" else "wine")
    f, u = C["wrong_pair"]
    lay.line(g, "wrong_pair", [(xs[f], ya + 8), (xs[u], ya + 8)], color="ink", width=0.8)
    for k in (f, u):
        lay.line(g, f"wrong_tick{k}", [(xs[k], ya + 6), (xs[k], ya + 8)], color="ink", width=0.8)
    mid = (xs[f] + xs[u]) / 2
    lay.text(g, "wrong_label", mid - 32, ya + 9, 64, C["wrong_label"], "chart_note", align="center", lines=1)
    lay.text(g, "low", x, ya + 9, 50, C["low"], "chart_note", color="grey", lines=1)
    lay.text(g, "high", x + w - 38, ya + 9, 38, C["high"], "chart_note", color="grey", align="right", lines=1)
    fs = [k for k, o in enumerate(C["order"]) if o == "F"]
    ss = [k for k, o in enumerate(C["order"]) if o == "S"]
    right, n = sum(a > b for a in fs for b in ss), len(fs) * len(ss)
    t = C["text"].replace("<RIGHT>", str(right)).replace("<N>", str(n)).replace("<AUROC>", f"{100 * right / n:.0f}")
    if ya + 23 + lay.text(g, "auroc_text", x, ya + 23, w, t, "chart_note") > limit:
        lay.overfull.append(f"{g}/auroc: runs into the data line")
    lay.text(g, "scope", 25, top + 109, 791, subst(c["scope"], nums), "chart_note", color="ink")


def layout(content):
    meta = content["meta"]
    resolve_sets(content)
    nums = Numbers(content["numbers"])
    lay = L(meta)
    hd = content["header"]
    W, H = meta["page_mm"]
    mg = meta["margin_mm"]
    b = meta["bands_mm"]
    y = mg - 3
    y += lay.text("header", "title", mg, y, W - 2 * mg, hd["title"], "title", weight="bold", color="wine",
                  align="center", lines=1) + 1
    y += lay.text("header", "subtitle", mg, y, W - 2 * mg, hd["subtitle"], "subtitle", weight="bold", color="blue",
                  align="center", lines=1) + 3
    authors = " \u00b7 ".join(hd["authors"] + [hd["course"]])
    lay.text("header", "authors", mg, y, W - 2 * mg, authors, "authors", align="center", lines=1)
    y = mg + b["header"]
    lay.line("header", "rule", [(mg, y - 6), (W - mg, y - 6)], color="wine", width=1.5)
    method(lay, content["method"], nums, y)
    y0 = y + b["method"] + b["gap"]
    cy = H - mg - b["conclusion"]
    cols_x = [mg, mg + meta["column_mm"] + meta["gutter_mm"]]
    for i in (0, 1):
        column(lay, [p for p in content["panels"] if p["column"] == i], cols_x[i], y0, meta["column_mm"], cy - b["gap"] - y0, nums)
    c = content["conclusion"]
    s = meta["sizes_pt"]
    w = W - 2 * mg
    bh = b["conclusion_band"]
    # same look as the other blocks: pink bar, one-line finding, three tinted cards
    lay.rect("conclusion", "bar", mg, cy, w, 16, fill="pink")
    lay.text("conclusion", "bar_label", mg + 8, cy + 8, 400, c["head"], "question", weight="bold", valign="middle",
             lines=1, h=line_h(s["question"]))
    lay.text("conclusion", "sentence", mg, cy + 20, w, subst(c["sentence"], nums), "conclusion", weight="bold", lines=1)
    yc = cy + 20 + line_h(s["conclusion"]) + 3
    cw, ch = (w - 2 * 8) / 3, cy + bh - yc
    for i, t in enumerate(c["checks"]):
        cx = mg + i * (cw + 8)
        lay.rect("conclusion", f"card{i}", cx, yc, cw, ch, fill="pale", radius=2)
        lay.text("conclusion", f"check{i}_head", cx + 6, yc + 3, cw - 12, t["head"], "card_head", weight="bold", lines=1)
        yt = yc + 3 + line_h(s["card_head"]) + 0.5
        if yt + lay.text("conclusion", f"check{i}", cx + 6, yt, cw - 12, t["text"], "card") > cy + bh:
            lay.overfull.append(f"conclusion/check{i}: runs below its card")
    lh = lay.text("footer", "limit", mg, cy + bh + 3, w, subst(c["limit"], nums), "limit")
    lay.text("footer", "footer", mg, cy + bh + 3 + lh + 1.5, w, c["footer"], "footer", color="grey", align="center")
    nums.overfull = lay.overfull
    return lay.items, nums


# ------------------------------------------------------------------------------------------------ check


def read_row(spec):
    path = REPO / spec["file"]
    if spec["file"].endswith(".json"):  # a design constant in a JSON result file (e.g. plan.json): 'json_path'
        node = json.loads(path.read_text(encoding="utf-8"))
        for k in spec["json_path"]:
            node = node[k]
        return {spec["column"]: str(node)}
    with open(path, newline="", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if all(r.get(k) == v for k, v in spec["key"].items())]
    if len(rows) != 1:
        raise ValueError(f"{spec['file']} {spec['key']}: {len(rows)} rows match (need 1)")
    return rows[0]


def macros():
    out = {}
    for f in MACRO_FILES:
        for m in re.finditer(r"\\VthreeDef\{([^}]*)\}\{(v|lo|hi|np|ns)\}\{(.*?)\}(?: %|$)",
                             (REPO / f).read_text(encoding="utf-8"), re.M):
            v = m.group(3).replace("$", "").replace("{,}", ",").replace("\\%", "%").replace("-", MINUS)
            out[(m.group(1), m.group(2))] = (v, f)
    return out


def check(content, items, nums):
    errors, notes = list(nums.overfull), []
    mac = macros()
    notes.append(f"{len(nums.used_macros)} report macros printed or plotted as they stand in docs/report")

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
            t2 = re.sub(r"\{[nm]:[^}]*\}", " ", t)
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
    # the cards end where the conclusion block ends
    band = next(it for it in items if it["name"] == "conclusion/card0")
    for it in items:
        if it["kind"] == "text" and it["group"] == "conclusion":
            k = n_lines(it["text"], it["w"], it["size"], it["weight"] == "bold")
            if it["y"] + k * it["lead"] * PT > band["y"] + band["h"] + 0.5:
                errors.append(f"{it['name']}: runs below the conclusion cards")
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
    for it in items:  # a {n:ID} reference that a layout call did not substitute would be printed as it stands
        if it["kind"] == "text" and re.search(r"\{[nm]:", it["text"]):
            errors.append(f"{it['name']}: unsubstituted number reference in the printed text ({it['text']!r})")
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
        "% poster.tex -- A0 portrait poster (four research questions).",
        f"% WRITTEN BY complementarity/scripts/make_poster.py from {src_rel}; numbers come from that file and",
        "% are rounded once by the generator. Edit by hand if needed, but the content file is the source.",
        "% Build: complementarity/local/tex/bin/tectonic -X compile docs/poster/poster.tex",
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
            # struts: the same line height whatever the glyphs, so texts of one row share a baseline
            body = r"\strut{}" + tex_inline(it["text"]) + r"\strut{}"
            L_.append(rf"\node[anchor={anchor}, inner sep=0pt, outer sep=0pt, text width={it['w']:.2f}mm, "
                      rf"align={align}, text={it['color']}, font={font}] at ({it['x']:.2f},{Y(it['y'])}) {{{body}}};")
    L_ += [r"\end{tikzpicture}", r"\end{document}", ""]
    return "\n".join(L_)


# ------------------------------------------------------------------------------------------------ PowerPoint renderer
# Office Open XML (ECMA-376, transitional) written with the standard library: no office library, no template.
# The slide is built from the same primitive list as the LaTeX file. Units: 1 mm = 36,000 EMU; font sizes and
# line spacing in hundredths of a PostScript point (1/72 in). LaTeX sizes are TeX points (1/72.27 in), so they are
# converted (x 72/72.27) to keep the physical size: a 96 pt TeX title is 95.64 pt in PowerPoint, 26 pt is 25.91 pt.

EMU_MM = 36000
BP_PER_PT = 72 / 72.27
PPTX_LATIN = "Arial"
PPTX_EA = "Noto Sans CJK TC"
NSURI = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "ct": "http://schemas.openxmlformats.org/package/2006/content-types",
    "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
    "cp": "http://schemas.openxmlformats.org/package/2006/metadata/core-properties",
    "dc": "http://purl.org/dc/elements/1.1/",
    "ep": "http://schemas.openxmlformats.org/officeDocument/2006/extended-properties",
}
RT = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
CT = "application/vnd.openxmlformats-officedocument."
XML_DECL = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
# Every non-ASCII character the slide may carry, and how PowerPoint renders it. All are in Arial's WGL4 set except
# the CJK name characters, which sit in their own runs with the East Asian font.
PPTX_CHARS = {
    "·": "middle dot, Arial", "×": "multiplication sign, Arial", "–": "en dash, Arial",
    "−": "minus sign, Arial", "←": "leftwards arrow, Arial", "→": "rightwards arrow, Arial",
    "½": "vulgar fraction one half, Arial", "π": "Greek pi, Arial, italic run (as TeX math italic)",
    "’": "right single quotation mark (TeX's ' ), Arial", "‘": "left single quotation mark (TeX's ` ), Arial",
    "“": "left double quotation mark (TeX's `` ), Arial", "”": "right double quotation mark (TeX's '' ), Arial",
    "—": "em dash (TeX's --- ), Arial",
    "CJK": f"U+4E00-U+9FFF, runs with lang zh-TW and ea font {PPTX_EA} (authors' names)",
}

# Child order of every element emitted, from the ECMA-376 Part 1 schemas (pml.xsd, dml-main.xsd, opc-*.xsd,
# shared-documentPropertiesExtended.xsd). seq: slots in schema order, each (alternatives, occurrence) with
# occurrence 1 (required), ? (optional), * (any number), + (one or more); "all" = xsd:all (any order, each once).
# attrs: the attributes this renderer may write (a subset of the schema's); req: required ones. A key
# "tag@parent" overrides "tag" where the same tag has a different type (a:xfrm in a group). Only the elements
# listed here may occur in the package (no p:pic, no p:graphicFrame, no p:oleObj: no picture or object).
FILL = ("a:noFill", "a:solidFill")
TXLIST = [(("a:defPPr",), "?"), (("a:lvl1pPr",), "?"), (("a:extLst",), "?")]  # lvl2pPr..lvl9pPr not written
RPR = dict(seq=[(("a:ln",), "?"), (FILL, "?"), (("a:effectLst",), "?"), (("a:highlight",), "?"),
                (("a:uLnTx", "a:uLn"), "?"), (("a:uFillTx", "a:uFill"), "?"), (("a:latin",), "?"), (("a:ea",), "?"),
                (("a:cs",), "?"), (("a:sym",), "?"), (("a:hlinkClick",), "?"), (("a:hlinkMouseOver",), "?"),
                (("a:rtl",), "?"), (("a:extLst",), "?")],
           attrs="lang altLang sz b i kern baseline")
PPR = dict(seq=[(("a:lnSpc",), "?"), (("a:spcBef",), "?"), (("a:spcAft",), "?"), (("a:buClrTx", "a:buClr"), "?"),
                (("a:buSzTx", "a:buSzPct", "a:buSzPts"), "?"), (("a:buFontTx", "a:buFont"), "?"),
                (("a:buNone", "a:buAutoNum", "a:buChar", "a:buBlip"), "?"), (("a:tabLst",), "?"),
                (("a:defRPr",), "?"), (("a:extLst",), "?")],
           attrs="marL indent algn defTabSz rtl eaLnBrk latinLnBrk hangingPunct")
SHAPES = ("p:sp", "p:grpSp", "p:cxnSp")
NVPR3 = lambda c: dict(seq=[(("p:cNvPr",), "1"), ((c,), "1"), (("p:nvPr",), "1")])  # noqa: E731
OOXML_ORDER = {
    # package (OPC, Part 2)
    "ct:Types": dict(seq=[(("ct:Default", "ct:Override"), "*")]),
    "ct:Default": dict(attrs="Extension ContentType", req="Extension ContentType"),
    "ct:Override": dict(attrs="PartName ContentType", req="PartName ContentType"),
    "pr:Relationships": dict(seq=[(("pr:Relationship",), "*")]),
    "pr:Relationship": dict(attrs="Id Type Target", req="Id Type Target"),
    "cp:coreProperties": dict(all=["dc:title", "dc:creator"]),
    "dc:title": dict(text=True), "dc:creator": dict(text=True),
    "ep:Properties": dict(all=["ep:Slides", "ep:Notes", "ep:HiddenSlides"]),
    "ep:Slides": dict(text=True), "ep:Notes": dict(text=True), "ep:HiddenSlides": dict(text=True),
    # presentation.xml (pml.xsd CT_Presentation)
    "p:presentation": dict(seq=[(("p:sldMasterIdLst",), "?"), (("p:notesMasterIdLst",), "?"),
                                (("p:handoutMasterIdLst",), "?"), (("p:sldIdLst",), "?"), (("p:sldSz",), "?"),
                                (("p:notesSz",), "1"), (("p:smartTags",), "?"), (("p:embeddedFontLst",), "?"),
                                (("p:custShowLst",), "?"), (("p:photoAlbum",), "?"), (("p:custDataLst",), "?"),
                                (("p:kinsoku",), "?"), (("p:defaultTextStyle",), "?"), (("p:modifyVerifier",), "?"),
                                (("p:extLst",), "?")], attrs="saveSubsetFonts"),
    "p:sldMasterIdLst": dict(seq=[(("p:sldMasterId",), "*")]),
    "p:sldMasterId": dict(seq=[(("p:extLst",), "?")], attrs="id r:id", req="id r:id"),
    "p:sldIdLst": dict(seq=[(("p:sldId",), "*")]),
    "p:sldId": dict(seq=[(("p:extLst",), "?")], attrs="id r:id", req="id r:id"),
    "p:sldSz": dict(attrs="cx cy type", req="cx cy"),
    "p:notesSz": dict(attrs="cx cy", req="cx cy"),
    "p:presentationPr": dict(seq=[(("p:htmlPubPr",), "?"), (("p:webPr",), "?"), (("p:prnPr",), "?"),
                                  (("p:showPr",), "?"), (("p:clrMru",), "?"), (("p:extLst",), "?")]),
    "p:viewPr": dict(seq=[(("p:normalViewPr",), "?"), (("p:slideViewPr",), "?"), (("p:outlineViewPr",), "?"),
                          (("p:notesTextViewPr",), "?"), (("p:sorterViewPr",), "?"), (("p:notesViewPr",), "?"),
                          (("p:gridSpacing",), "?"), (("p:extLst",), "?")]),
    "a:tblStyleLst": dict(seq=[(("a:tblStyle",), "*")], attrs="def", req="def"),
    # theme (dml-main.xsd CT_OfficeStyleSheet)
    "a:theme": dict(seq=[(("a:themeElements",), "1"), (("a:objectDefaults",), "?"), (("a:extraClrSchemeLst",), "?"),
                         (("a:custClrLst",), "?"), (("a:extLst",), "?")], attrs="name"),
    "a:themeElements": dict(seq=[(("a:clrScheme",), "1"), (("a:fontScheme",), "1"), (("a:fmtScheme",), "1"),
                                 (("a:extLst",), "?")]),
    "a:clrScheme": dict(seq=[((k,), "1") for k in ("a:dk1", "a:lt1", "a:dk2", "a:lt2", "a:accent1", "a:accent2",
                                                   "a:accent3", "a:accent4", "a:accent5", "a:accent6", "a:hlink",
                                                   "a:folHlink")] + [(("a:extLst",), "?")], attrs="name", req="name"),
    **{k: dict(seq=[(("a:srgbClr",), "1")]) for k in ("a:dk1", "a:lt1", "a:dk2", "a:lt2", "a:accent1", "a:accent2",
                                                      "a:accent3", "a:accent4", "a:accent5", "a:accent6", "a:hlink",
                                                      "a:folHlink")},
    "a:srgbClr": dict(attrs="val", req="val"),
    "a:schemeClr": dict(attrs="val", req="val"),
    "a:fontScheme": dict(seq=[(("a:majorFont",), "1"), (("a:minorFont",), "1"), (("a:extLst",), "?")], attrs="name",
                         req="name"),
    "a:majorFont": dict(seq=[(("a:latin",), "1"), (("a:ea",), "1"), (("a:cs",), "1"), (("a:font",), "*"),
                             (("a:extLst",), "?")]),
    "a:minorFont": dict(seq=[(("a:latin",), "1"), (("a:ea",), "1"), (("a:cs",), "1"), (("a:font",), "*"),
                             (("a:extLst",), "?")]),
    "a:latin": dict(attrs="typeface", req="typeface"), "a:ea": dict(attrs="typeface", req="typeface"),
    "a:cs": dict(attrs="typeface", req="typeface"),
    "a:fmtScheme": dict(seq=[(("a:fillStyleLst",), "1"), (("a:lnStyleLst",), "1"), (("a:effectStyleLst",), "1"),
                             (("a:bgFillStyleLst",), "1")], attrs="name"),
    "a:fillStyleLst": dict(seq=[(FILL, "+")], min_children=3),
    "a:lnStyleLst": dict(seq=[(("a:ln",), "+")], min_children=3),
    "a:effectStyleLst": dict(seq=[(("a:effectStyle",), "+")], min_children=3),
    "a:effectStyle": dict(seq=[(("a:effectLst", "a:effectDag"), "1"), (("a:scene3d",), "?"), (("a:sp3d",), "?"),
                               (("a:extLst",), "?")]),
    "a:effectLst": dict(seq=[((k,), "?") for k in ("a:blur", "a:fillOverlay", "a:glow", "a:innerShdw", "a:outerShdw",
                                                   "a:prstShdw", "a:reflection", "a:softEdge")]),
    "a:bgFillStyleLst": dict(seq=[(FILL, "+")], min_children=3),
    "a:objectDefaults": dict(seq=[(("a:spDef",), "?"), (("a:lnDef",), "?"), (("a:txDef",), "?"), (("a:extLst",), "?")]),
    "a:extraClrSchemeLst": dict(seq=[(("a:extraClrScheme",), "*")]),
    # master, layout, slide (pml.xsd)
    "p:sldMaster": dict(seq=[(("p:cSld",), "1"), (("p:clrMap",), "1"), (("p:sldLayoutIdLst",), "?"),
                             (("p:transition",), "?"), (("p:timing",), "?"), (("p:hf",), "?"), (("p:txStyles",), "?"),
                             (("p:extLst",), "?")]),
    "p:sldLayout": dict(seq=[(("p:cSld",), "1"), (("p:clrMapOvr",), "?"), (("p:transition",), "?"),
                             (("p:timing",), "?"), (("p:hf",), "?"), (("p:extLst",), "?")], attrs="type preserve"),
    "p:sld": dict(seq=[(("p:cSld",), "1"), (("p:clrMapOvr",), "?"), (("p:transition",), "?"), (("p:timing",), "?"),
                       (("p:extLst",), "?")]),
    "p:cSld": dict(seq=[(("p:bg",), "?"), (("p:spTree",), "1"), (("p:custDataLst",), "?"), (("p:controls",), "?"),
                        (("p:extLst",), "?")], attrs="name"),
    "p:bg": dict(seq=[(("p:bgPr", "p:bgRef"), "1"), (("p:extLst",), "?")]),
    "p:bgPr": dict(seq=[(FILL, "1"), (("a:effectLst", "a:effectDag"), "1"), (("p:extLst",), "?")]),
    "p:clrMap": dict(attrs="bg1 tx1 bg2 tx2 accent1 accent2 accent3 accent4 accent5 accent6 hlink folHlink",
                     req="bg1 tx1 bg2 tx2 accent1 accent2 accent3 accent4 accent5 accent6 hlink folHlink"),
    "p:sldLayoutIdLst": dict(seq=[(("p:sldLayoutId",), "*")]),
    "p:sldLayoutId": dict(seq=[(("p:extLst",), "?")], attrs="id r:id", req="id r:id"),
    "p:txStyles": dict(seq=[(("p:titleStyle",), "?"), (("p:bodyStyle",), "?"), (("p:otherStyle",), "?"),
                            (("p:extLst",), "?")]),
    "p:titleStyle": dict(seq=TXLIST), "p:bodyStyle": dict(seq=TXLIST), "p:otherStyle": dict(seq=TXLIST),
    "a:lstStyle": dict(seq=TXLIST),
    "a:defPPr": PPR, "a:lvl1pPr": PPR, "a:pPr": PPR,
    "a:defRPr": RPR, "a:rPr": RPR,
    "p:clrMapOvr": dict(seq=[(("a:masterClrMapping", "a:overrideClrMapping"), "1")]),
    "a:masterClrMapping": dict(),
    "p:spTree": dict(seq=[(("p:nvGrpSpPr",), "1"), (("p:grpSpPr",), "1"), (SHAPES, "*"), (("p:extLst",), "?")]),
    "p:grpSp": dict(seq=[(("p:nvGrpSpPr",), "1"), (("p:grpSpPr",), "1"), (SHAPES, "*"), (("p:extLst",), "?")]),
    "p:nvGrpSpPr": NVPR3("p:cNvGrpSpPr"),
    "p:nvSpPr": NVPR3("p:cNvSpPr"),
    "p:nvCxnSpPr": NVPR3("p:cNvCxnSpPr"),
    "p:cNvPr": dict(seq=[(("a:hlinkClick",), "?"), (("a:hlinkHover",), "?"), (("a:extLst",), "?")], attrs="id name",
                    req="id name"),
    "p:cNvGrpSpPr": dict(seq=[(("a:grpSpLocks",), "?"), (("a:extLst",), "?")]),
    "p:cNvSpPr": dict(seq=[(("a:spLocks",), "?"), (("a:extLst",), "?")], attrs="txBox"),
    "p:cNvCxnSpPr": dict(seq=[(("a:cxnSpLocks",), "?"), (("a:stCxn",), "?"), (("a:endCxn",), "?"),
                              (("a:extLst",), "?")]),
    "p:nvPr": dict(seq=[(("p:ph",), "?"), (("p:custDataLst",), "?"), (("p:extLst",), "?")]),
    "p:grpSpPr": dict(seq=[(("a:xfrm",), "?"), (FILL, "?"), (("a:effectLst", "a:effectDag"), "?"),
                           (("a:scene3d",), "?"), (("a:extLst",), "?")]),
    "a:xfrm@p:grpSpPr": dict(seq=[(("a:off",), "?"), (("a:ext",), "?"), (("a:chOff",), "?"), (("a:chExt",), "?")],
                             attrs="rot flipH flipV"),
    "a:xfrm": dict(seq=[(("a:off",), "?"), (("a:ext",), "?")], attrs="rot flipH flipV"),
    "a:off": dict(attrs="x y", req="x y"), "a:chOff": dict(attrs="x y", req="x y"),
    "a:ext": dict(attrs="cx cy", req="cx cy"), "a:chExt": dict(attrs="cx cy", req="cx cy"),
    "p:sp": dict(seq=[(("p:nvSpPr",), "1"), (("p:spPr",), "1"), (("p:style",), "?"), (("p:txBody",), "?"),
                      (("p:extLst",), "?")]),
    "p:cxnSp": dict(seq=[(("p:nvCxnSpPr",), "1"), (("p:spPr",), "1"), (("p:style",), "?"), (("p:extLst",), "?")]),
    "p:spPr": dict(seq=[(("a:xfrm",), "?"), (("a:custGeom", "a:prstGeom"), "?"), (FILL, "?"), (("a:ln",), "?"),
                        (("a:effectLst", "a:effectDag"), "?"), (("a:scene3d",), "?"), (("a:sp3d",), "?"),
                        (("a:extLst",), "?")]),
    "a:prstGeom": dict(seq=[(("a:avLst",), "?")], attrs="prst", req="prst"),
    "a:avLst": dict(seq=[(("a:gd",), "*")]),
    "a:gd": dict(attrs="name fmla", req="name fmla"),
    "a:custGeom": dict(seq=[(("a:avLst",), "?"), (("a:gdLst",), "?"), (("a:ahLst",), "?"), (("a:cxnLst",), "?"),
                            (("a:rect",), "?"), (("a:pathLst",), "1")]),
    "a:pathLst": dict(seq=[(("a:path",), "*")]),
    "a:path": dict(seq=[(("a:close", "a:moveTo", "a:lnTo", "a:arcTo", "a:quadBezTo", "a:cubicBezTo"), "*")],
                   attrs="w h fill stroke"),
    "a:moveTo": dict(seq=[(("a:pt",), "1")]), "a:lnTo": dict(seq=[(("a:pt",), "1")]),
    "a:pt": dict(attrs="x y", req="x y"),
    "a:noFill": dict(),
    "a:solidFill": dict(seq=[(("a:srgbClr", "a:schemeClr"), "?")]),
    "a:ln": dict(seq=[(FILL, "?"), (("a:prstDash", "a:custDash"), "?"), (("a:round", "a:bevel", "a:miter"), "?"),
                      (("a:headEnd",), "?"), (("a:tailEnd",), "?"), (("a:extLst",), "?")], attrs="w cap"),
    "a:prstDash": dict(attrs="val"),
    "a:custDash": dict(seq=[(("a:ds",), "*")]),
    "a:ds": dict(attrs="d sp", req="d sp"),
    "a:miter": dict(attrs="lim"),
    "a:headEnd": dict(attrs="type w len"), "a:tailEnd": dict(attrs="type w len"),
    "p:txBody": dict(seq=[(("a:bodyPr",), "1"), (("a:lstStyle",), "?"), (("a:p",), "+")]),
    "a:bodyPr": dict(seq=[(("a:prstTxWarp",), "?"), (("a:noAutofit", "a:normAutofit", "a:spAutoFit"), "?"),
                          (("a:scene3d",), "?"), (("a:sp3d",), "?"), (("a:flatTx",), "?"), (("a:extLst",), "?")],
                     attrs="wrap lIns tIns rIns bIns anchor rtlCol"),
    "a:noAutofit": dict(),
    "a:p": dict(seq=[(("a:pPr",), "?"), (("a:r", "a:br", "a:fld"), "*"), (("a:endParaRPr",), "?")]),
    "a:lnSpc": dict(seq=[(("a:spcPct", "a:spcPts"), "1")]),
    "a:spcPts": dict(attrs="val", req="val"), "a:spcPct": dict(attrs="val", req="val"),
    "a:buNone": dict(),
    "a:r": dict(seq=[(("a:rPr",), "?"), (("a:t",), "1")]),
    "a:t": dict(text=True),
}
# How sure each entry is (reported with the build; nothing here was checked against the .xsd files, which are not
# on this machine): the CT_Shape / CT_ShapeProperties / CT_TextBody / CT_TextParagraphProperties /
# CT_TextCharacterProperties / CT_LineProperties / CT_GroupShape / CT_Presentation sequences are written from the
# published schema and match every file PowerPoint itself writes; less sure: whether p:bgPr requires the effect
# group (it is written anyway), and the full slot lists of p:nvPr and p:presentationPr (only empty elements are
# written there, so the order inside them is not exercised).

# Attribute values (ECMA-376 Part 1 simple types, restricted to what this renderer writes): "tag@attr" -> test.
def _int_in(lo, hi=None):
    return lambda v: bool(re.fullmatch(r"-?\d+", v)) and int(v) >= lo and (hi is None or int(v) <= hi)


def _one_of(*vals):
    return lambda v: v in vals


_BOOL = _one_of("0", "1")
_COORD = _int_in(-27273042329600, 27273042316900)  # ST_Coordinate
_POS = _int_in(0, 27273042316900)  # ST_PositiveCoordinate
_HEX = (lambda v: bool(re.fullmatch(r"[0-9A-F]{6}", v)))  # noqa: E731
OOXML_VALUES = {
    "a:srgbClr@val": _HEX,
    "a:schemeClr@val": _one_of("bg1", "tx1", "bg2", "tx2", "accent1", "accent2", "accent3", "accent4", "accent5",
                               "accent6", "hlink", "folHlink", "phClr", "dk1", "lt1", "dk2", "lt2"),
    "a:rPr@sz": _int_in(100, 400000), "a:defRPr@sz": _int_in(100, 400000),
    "a:rPr@b": _BOOL, "a:rPr@i": _BOOL, "a:rPr@kern": _int_in(0, 400000), "a:defRPr@kern": _int_in(0, 400000),
    "a:rPr@baseline": _int_in(-100000, 100000),
    "a:rPr@lang": (lambda v: bool(re.fullmatch(r"[a-z]{2,3}-[A-Z]{2}", v))),  # noqa: E731
    "a:rPr@altLang": (lambda v: bool(re.fullmatch(r"[a-z]{2,3}-[A-Z]{2}", v))),  # noqa: E731
    "a:spcPts@val": _int_in(0, 158400),
    "a:pPr@algn": _one_of("l", "ctr", "r", "just", "dist"), "a:lvl1pPr@algn": _one_of("l", "ctr", "r"),
    "a:lvl1pPr@marL": _int_in(0, 51206400), "a:lvl1pPr@rtl": _BOOL,
    "a:bodyPr@wrap": _one_of("square", "none"), "a:bodyPr@anchor": _one_of("t", "ctr", "b"),
    "a:bodyPr@rtlCol": _BOOL,
    **{f"a:bodyPr@{k}": _COORD for k in ("lIns", "tIns", "rIns", "bIns")},
    "a:off@x": _COORD, "a:off@y": _COORD, "a:chOff@x": _COORD, "a:chOff@y": _COORD,
    "a:ext@cx": _POS, "a:ext@cy": _POS, "a:chExt@cx": _POS, "a:chExt@cy": _POS,
    "a:xfrm@flipH": _BOOL, "a:xfrm@flipV": _BOOL,
    "a:pt@x": _COORD, "a:pt@y": _COORD, "a:path@w": _POS, "a:path@h": _POS, "a:path@fill": _one_of("none", "norm"),
    "a:prstGeom@prst": _one_of("rect", "roundRect", "ellipse", "triangle", "diamond", "line"),
    "a:gd@name": _one_of("adj"), "a:gd@fmla": (lambda v: bool(re.fullmatch(r"val (\d+)", v)) and  # noqa: E731
                                                int(v.split()[1]) <= 50000),
    "a:ln@w": _int_in(0, 20116800), "a:ln@cap": _one_of("flat", "rnd", "sq"), "a:miter@lim": _int_in(0),
    "a:ds@d": _int_in(1), "a:ds@sp": _int_in(1),
    **{f"a:{e}@{k}": f for e in ("headEnd", "tailEnd") for k, f in
       (("type", _one_of("none", "triangle", "stealth", "diamond", "oval", "arrow")),
        ("w", _one_of("sm", "med", "lg")), ("len", _one_of("sm", "med", "lg")))},
    "p:cNvPr@id": _int_in(0, 4294967295), "p:cNvSpPr@txBox": _BOOL,
    "p:sldSz@cx": _int_in(914400, 51206400), "p:sldSz@cy": _int_in(914400, 51206400),
    "p:notesSz@cx": _int_in(1), "p:notesSz@cy": _int_in(1),
    "p:sldId@id": _int_in(256, 2147483647),
    "p:sldMasterId@id": _int_in(2147483648, 4294967295), "p:sldLayoutId@id": _int_in(2147483648, 4294967295),
    "p:sldLayout@type": _one_of("blank"), "p:sldLayout@preserve": _BOOL, "p:presentation@saveSubsetFonts": _BOOL,
    **{f"p:clrMap@{k}": _one_of("dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4",
                                "accent5", "accent6", "hlink", "folHlink")
       for k in "bg1 tx1 bg2 tx2 accent1 accent2 accent3 accent4 accent5 accent6 hlink folHlink".split()},
}


def _ser(e):
    tag, at, ch, tx = e
    s = "<" + tag + "".join(f' {k}="{_xesc(str(v), True)}"' for k, v in at.items())
    if not ch and tx is None:
        return s + "/>"
    return s + ">" + (_xesc(tx) if tx is not None else "") + "".join(_ser(c) for c in ch) + "</" + tag + ">"


def _xesc(s, attr=False):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return s.replace('"', "&quot;") if attr else s


def E(tag, attrs=None, *children, text=None):
    return [tag, dict(attrs or {}), [c for c in children if c is not None], text]


def emu(mm):
    return int(round(mm * EMU_MM))


def pt100(size_pt):
    """TeX points -> hundredths of a PostScript point."""
    return int(round(size_pt * 100 * BP_PER_PT))


def _xml(root, ns):
    root[1] = {**{f"xmlns:{k}" if k else "xmlns": v for k, v in ns.items()}, **root[1]}
    return (XML_DECL + _ser(root)).encode("utf-8")


# TeX typography that the LaTeX version gets for free and PowerPoint does not: fontspec's Ligatures=TeX turns
# straight quotes and dashes into typographic ones, and TeX collapses a run of spaces into one inter-word space
# (and drops spaces at the ends of a line). The PowerPoint text gets the same treatment, so both versions show the
# same characters and the same gaps. The order of TEX_LIGATURES matters (longest first).
TEX_LIGATURES = [("---", "—"), ("--", "–"), ("``", "“"), ("''", "”"), ("`", "‘"),
                 ("'", "’")]


def pptx_typeset(line):
    """One text line (inline marks kept) -> the characters TeX prints for it."""
    for a, b in TEX_LIGATURES:
        line = line.replace(a, b)
    return re.sub(r" {2,}", " ", line).strip(" ")


def pptx_runs(line, base_bold, base_color):
    """One text line -> runs (text, bold, color, italic, sub, cjk). Inline marks as in tex_inline()."""
    out = []

    def plain_runs(s, bold, color):
        for seg in re.findall(r"[一-鿿]+|[^一-鿿]+", s):
            out.append((seg, bold, color, False, False, "一" <= seg[0] <= "鿿"))

    def walk(s, bold, color):
        for p in re.split(r"(\*\*.+?\*\*|==.+?==|π_\{[^}]*\}|π)", s):
            if not p:
                continue
            if p.startswith("**") and p.endswith("**") and len(p) > 4:
                walk(p[2:-2], True, color)
            elif p.startswith("==") and p.endswith("==") and len(p) > 4:
                walk(p[2:-2], True, "wine")
            elif p.startswith("π_{"):
                out.append(("π", bold, color, True, False, False))
                out.append((p[3:-1], bold, color, False, True, False))
            elif p == "π":
                out.append(("π", bold, color, True, False, False))
            else:
                plain_runs(p, bold, color)
    walk(line, base_bold, base_color)
    return out


class _Ids:
    def __init__(self):
        self.n = 1

    def __call__(self):
        self.n += 1
        return self.n


def _nv(kind, sid, name, txbox=False):
    c = {"sp": "p:cNvSpPr", "cxn": "p:cNvCxnSpPr", "grp": "p:cNvGrpSpPr"}[kind]
    nv = {"sp": "p:nvSpPr", "cxn": "p:nvCxnSpPr", "grp": "p:nvGrpSpPr"}[kind]
    return E(nv, None, E("p:cNvPr", {"id": sid, "name": name}), E(c, {"txBox": "1"} if txbox else None),
             E("p:nvPr"))


def _xfrm(x, y, cx, cy, flipH=False, flipV=False):
    at = {}
    if flipH:
        at["flipH"] = "1"
    if flipV:
        at["flipV"] = "1"
    return E("a:xfrm", at, E("a:off", {"x": x, "y": y}), E("a:ext", {"cx": cx, "cy": cy}))


def _fill(color, cols):
    return E("a:solidFill", None, E("a:srgbClr", {"val": cols[color]})) if color else E("a:noFill")


def _ln(color, width_mm, cols, dash=None, arrow=None, miter=False):
    if not color:
        return E("a:ln", None, E("a:noFill"))
    kids = [_fill(color, cols)]
    if dash:  # TikZ: on 3 mm off 2 mm; a:ds in 1/1000 % of the line width
        kids.append(E("a:custDash", None, E("a:ds", {"d": int(round(3 / width_mm * 100000)),
                                                     "sp": int(round(2 / width_mm * 100000))})))
    if miter:
        kids.append(E("a:miter", {"lim": "800000"}))
    if arrow in ("start", "both"):
        kids.append(E("a:headEnd", {"type": "stealth", "w": "lg", "len": "lg"}))
    if arrow in ("end", "both"):
        kids.append(E("a:tailEnd", {"type": "stealth", "w": "lg", "len": "lg"}))
    return E("a:ln", {"w": emu(width_mm), "cap": "flat"}, *kids)


def _box_shape(sid, name, x, y, cx, cy, prst, fill, line, cols, adj=None):
    av = E("a:avLst", None, *([E("a:gd", {"name": "adj", "fmla": f"val {adj}"})] if adj is not None else []))
    sp = E("p:sp", None, _nv("sp", sid, name),
           E("p:spPr", None, _xfrm(x, y, cx, cy), E("a:prstGeom", {"prst": prst}, av), _fill(fill, cols), line))
    return sp, (x, y, x + cx, y + cy)


def _connector(sid, name, p0, p1, color, width, cols, dash=None, arrow=None):
    (x0, y0), (x1, y1) = p0, p1
    X0, Y0, X1, Y1 = emu(x0), emu(y0), emu(x1), emu(y1)
    x, y = min(X0, X1), min(Y0, Y1)
    cx, cy = abs(X1 - X0), abs(Y1 - Y0)
    el = E("p:cxnSp", None, _nv("cxn", sid, name),
           E("p:spPr", None, _xfrm(x, y, cx, cy, flipH=X1 < X0, flipV=Y1 < Y0),
             E("a:prstGeom", {"prst": "line"}, E("a:avLst")), _ln(color, width, cols, dash, arrow)))
    return el, (x, y, x + cx, y + cy)


def _group(sid, name, children):
    kids = [c for c, _ in children]
    bb = [b for _, b in children]
    x0, y0 = min(b[0] for b in bb), min(b[1] for b in bb)
    x1, y1 = max(b[2] for b in bb), max(b[3] for b in bb)
    xf = E("a:xfrm", None, E("a:off", {"x": x0, "y": y0}), E("a:ext", {"cx": x1 - x0, "cy": y1 - y0}),
           E("a:chOff", {"x": x0, "y": y0}), E("a:chExt", {"cx": x1 - x0, "cy": y1 - y0}))
    return E("p:grpSp", None, _nv("grp", sid, name), E("p:grpSpPr", None, xf), *kids), (x0, y0, x1, y1)


def marker_box(it):
    """Marker -> (preset, x0, y0, x1, y1 in mm, line width) following the TikZ marker geometry of tex_render()."""
    x, y, r, sh = it["x"], it["y"], it["d"] / 2, it["shape"]
    if sh == "square" and it.get("open"):
        r = r * 0.9 - 0.55
        return "rect", x - r, y - r, x + r, y + r, 1.1
    if sh == "circle":
        return "ellipse", x - r, y - r, x + r, y + r, 0.6
    if sh == "square":
        r *= 0.9
        return "rect", x - r, y - r, x + r, y + r, 0.6
    if sh == "triangle":
        r *= 1.15
        return "triangle", x - 0.87 * r, y - r, x + 0.87 * r, y + 0.5 * r, 0.6
    if sh == "diamond":
        r *= 1.2
        return "diamond", x - r, y - r, x + r, y + r, 0.6
    if sh == "cross":
        return "cross", x - r, y - r, x + r, y + r, 1.6
    raise ValueError(sh)


def text_box_mm(it):
    y0 = it["y"] - it["h"] / 2 if it["valign"] == "middle" else it["y"]
    return it["x"], y0, it["w"], it["h"]


def _text_shape(sid, it, cols):
    x, y, w, h = (emu(v) for v in text_box_mm(it))
    paras = []
    for line in it["text"].split("\n"):
        runs = []
        for txt, bold, color, ital, sub, cjk in pptx_runs(pptx_typeset(line), it["weight"] == "bold", it["color"]):
            at = {"lang": "zh-TW" if cjk else "en-US"}
            if cjk:
                at["altLang"] = "en-US"
            at.update({"sz": pt100(it["size"]), "b": "1" if bold else "0", "i": "1" if ital else "0",
                       "kern": "1200"})
            if sub:
                at["baseline"] = "-25000"
            fonts = [E("a:latin", {"typeface": PPTX_LATIN})] + ([E("a:ea", {"typeface": PPTX_EA})] if cjk else [])
            runs.append(E("a:r", None, E("a:rPr", at, _fill(color, cols), *fonts), E("a:t", text=txt)))
        ppr = E("a:pPr", {"algn": {"left": "l", "center": "ctr", "right": "r"}[it["align"]]},
                E("a:lnSpc", None, E("a:spcPts", {"val": pt100(it["lead"])})), E("a:buNone"))
        paras.append(E("a:p", None, ppr, *runs))
    body = E("p:txBody", None,
             E("a:bodyPr", {"wrap": "square", "lIns": 0, "tIns": 0, "rIns": 0, "bIns": 0,
                            "anchor": "ctr" if it["valign"] == "middle" else "t", "rtlCol": "0"}, E("a:noAutofit")),
             E("a:lstStyle"), *paras)
    sp = E("p:sp", None, _nv("sp", sid, it["name"], txbox=True),
           E("p:spPr", None, _xfrm(x, y, w, h), E("a:prstGeom", {"prst": "rect"}, E("a:avLst")), E("a:noFill"),
             E("a:ln", None, E("a:noFill"))), body)
    return sp, (x, y, x + w, y + h)


def _primitive_shape(ids, it, cols):
    k = it["kind"]
    if k == "text":
        return _text_shape(ids(), it, cols)
    if k == "rect":
        x, y, w, h = emu(it["x"]), emu(it["y"]), emu(it["w"]), emu(it["h"])
        line = _ln(it["stroke"], it["stroke_w"], cols, miter=not it["radius"])
        if it["radius"]:
            adj = int(round(it["radius"] / min(it["w"], it["h"]) * 100000))
            return _box_shape(ids(), it["name"], x, y, w, h, "roundRect", it["fill"], line, cols, adj)
        return _box_shape(ids(), it["name"], x, y, w, h, "rect", it["fill"], line, cols)
    if k == "line":
        pts = it["pts"]
        if len(pts) == 2:
            return _connector(ids(), it["name"], pts[0], pts[1], it["color"], it["width"], cols, it["dash"],
                              it["arrow"])
        P = [(emu(a), emu(b)) for a, b in pts]  # open polyline: one freeform, no fill
        x0, y0 = min(p[0] for p in P), min(p[1] for p in P)
        x1, y1 = max(p[0] for p in P), max(p[1] for p in P)
        steps = [E("a:moveTo" if i == 0 else "a:lnTo", None, E("a:pt", {"x": px - x0, "y": py - y0}))
                 for i, (px, py) in enumerate(P)]
        geom = E("a:custGeom", None, E("a:avLst"), E("a:pathLst", None,
                                                    E("a:path", {"w": x1 - x0, "h": y1 - y0, "fill": "none"}, *steps)))
        sp = E("p:sp", None, _nv("sp", ids(), it["name"]),
               E("p:spPr", None, _xfrm(x0, y0, x1 - x0, y1 - y0), geom, E("a:noFill"),
                 _ln(it["color"], it["width"], cols, it["dash"], it["arrow"])))
        return sp, (x0, y0, x1, y1)
    if k == "marker":
        prst, a, b, c, d, lw = marker_box(it)
        if prst == "cross":
            gid = ids()
            s1 = _connector(ids(), it["name"] + "/stroke1", (a, b), (c, d), it["color"], lw, cols)
            s2 = _connector(ids(), it["name"] + "/stroke2", (a, d), (c, b), it["color"], lw, cols)
            return _group(gid, it["name"], [s1, s2])
        X0, Y0, X1, Y1 = emu(a), emu(b), emu(c), emu(d)
        if it.get("open"):  # outline only, as in the LaTeX version (the filled marker under it stays visible)
            return _box_shape(ids(), it["name"], X0, Y0, X1 - X0, Y1 - Y0, prst, None,
                              _ln(it["color"], lw, cols, miter=True), cols)
        return _box_shape(ids(), it["name"], X0, Y0, X1 - X0, Y1 - Y0, prst, it["color"], _ln("white", lw, cols), cols)
    raise ValueError(k)


def group_tree(items):
    """Nested groups from the primitives' group paths; a subgroup sits where its first primitive sits."""
    root = {"name": "", "kids": []}
    nodes = {"": root}
    for it in items:
        parts = it["group"].split("/")
        for i in range(1, len(parts) + 1):
            path = "/".join(parts[:i])
            if path not in nodes:
                nodes[path] = {"name": path, "kids": []}
                nodes["/".join(parts[:i - 1])]["kids"].append(nodes[path])
        nodes[it["group"]]["kids"].append(it)
    return root


def slide_xml(items, cols):
    ids = _Ids()

    def build(node):
        gid = ids()
        kids = [build(k) if "kids" in k else _primitive_shape(ids, k, cols) for k in node["kids"]]
        return _group(gid, node["name"], kids)
    tree = [build(n) for n in group_tree(items)["kids"]]
    sptree = E("p:spTree", None, _nv("grp", 1, ""),
               E("p:grpSpPr", None, E("a:xfrm", None, E("a:off", {"x": 0, "y": 0}), E("a:ext", {"cx": 0, "cy": 0}),
                                      E("a:chOff", {"x": 0, "y": 0}), E("a:chExt", {"cx": 0, "cy": 0}))),
               *[t for t, _ in tree])
    sld = E("p:sld", None, E("p:cSld", None, sptree), E("p:clrMapOvr", None, E("a:masterClrMapping")))
    return _xml(sld, {"a": NSURI["a"], "r": NSURI["r"], "p": NSURI["p"]})


def _empty_tree():
    return E("p:spTree", None, _nv("grp", 1, ""),
             E("p:grpSpPr", None, E("a:xfrm", None, E("a:off", {"x": 0, "y": 0}), E("a:ext", {"cx": 0, "cy": 0}),
                                    E("a:chOff", {"x": 0, "y": 0}), E("a:chExt", {"cx": 0, "cy": 0}))))


def _lvl1(sz):
    return E("a:lvl1pPr", {"marL": 0, "algn": "l", "rtl": "0"}, E("a:buNone"),
             E("a:defRPr", {"sz": sz, "kern": "1200"}, E("a:solidFill", None, E("a:schemeClr", {"val": "tx1"})),
               E("a:latin", {"typeface": "+mn-lt"}), E("a:ea", {"typeface": "+mn-ea"}),
               E("a:cs", {"typeface": "+mn-cs"})))


def _rels(rels):
    return _xml(E("Relationships", None, *[E("Relationship", {"Id": i, "Type": t, "Target": g}) for i, t, g in rels]),
                {"": NSURI["pr"]})


def pptx_parts(items, content):
    """All parts of the package, in zip order: name -> bytes."""
    meta = content["meta"]
    cols = meta["colors"]
    W, H = meta["page_mm"]
    A, P = NSURI["a"], NSURI["p"]
    parts = {}
    over = [("/ppt/presentation.xml", CT + "presentationml.presentation.main+xml"),
            ("/ppt/slides/slide1.xml", CT + "presentationml.slide+xml"),
            ("/ppt/slideMasters/slideMaster1.xml", CT + "presentationml.slideMaster+xml"),
            ("/ppt/slideLayouts/slideLayout1.xml", CT + "presentationml.slideLayout+xml"),
            ("/ppt/theme/theme1.xml", CT + "theme+xml"),
            ("/ppt/presProps.xml", CT + "presentationml.presProps+xml"),
            ("/ppt/viewProps.xml", CT + "presentationml.viewProps+xml"),
            ("/ppt/tableStyles.xml", CT + "presentationml.tableStyles+xml"),
            ("/docProps/core.xml", "application/vnd.openxmlformats-package.core-properties+xml"),
            ("/docProps/app.xml", CT + "extended-properties+xml")]
    parts["[Content_Types].xml"] = _xml(E("Types", None,
                                          E("Default", {"Extension": "rels", "ContentType":
                                                        "application/vnd.openxmlformats-package.relationships+xml"}),
                                          E("Default", {"Extension": "xml", "ContentType": "application/xml"}),
                                          *[E("Override", {"PartName": n, "ContentType": t}) for n, t in over]),
                                        {"": NSURI["ct"]})
    parts["_rels/.rels"] = _rels([
        ("rId1", RT + "officeDocument", "ppt/presentation.xml"),
        ("rId2", "http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties",
         "docProps/core.xml"),
        ("rId3", RT + "extended-properties", "docProps/app.xml")])
    parts["docProps/core.xml"] = _xml(E("cp:coreProperties", None, E("dc:title", text=content["header"]["title"])),
                                      {"cp": NSURI["cp"], "dc": NSURI["dc"]})
    parts["docProps/app.xml"] = _xml(E("Properties", None, E("Slides", text="1"), E("Notes", text="0"),
                                       E("HiddenSlides", text="0")), {"": NSURI["ep"]})
    parts["ppt/presentation.xml"] = _xml(E(
        "p:presentation", {"saveSubsetFonts": "1"},
        E("p:sldMasterIdLst", None, E("p:sldMasterId", {"id": "2147483648", "r:id": "rId1"})),
        E("p:sldIdLst", None, E("p:sldId", {"id": "256", "r:id": "rId2"})),
        E("p:sldSz", {"cx": emu(W), "cy": emu(H)}),
        E("p:notesSz", {"cx": "6858000", "cy": "9144000"})), {"a": A, "r": NSURI["r"], "p": P})
    parts["ppt/_rels/presentation.xml.rels"] = _rels([
        ("rId1", RT + "slideMaster", "slideMasters/slideMaster1.xml"), ("rId2", RT + "slide", "slides/slide1.xml"),
        ("rId3", RT + "presProps", "presProps.xml"), ("rId4", RT + "viewProps", "viewProps.xml"),
        ("rId5", RT + "theme", "theme/theme1.xml"), ("rId6", RT + "tableStyles", "tableStyles.xml")])
    parts["ppt/presProps.xml"] = _xml(E("p:presentationPr"), {"a": A, "r": NSURI["r"], "p": P})
    parts["ppt/viewProps.xml"] = _xml(E("p:viewPr"), {"a": A, "r": NSURI["r"], "p": P})
    parts["ppt/tableStyles.xml"] = _xml(E("a:tblStyleLst", {"def": "{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"}),
                                        {"a": A})
    clr = [("a:dk1", "000000"), ("a:lt1", "FFFFFF"), ("a:dk2", cols["ink"]), ("a:lt2", "F2F2F2"),
           ("a:accent1", cols["wine"]), ("a:accent2", cols["blue"]), ("a:accent3", cols["pink"]),
           ("a:accent4", cols["yellow"]), ("a:accent5", cols["grey"]), ("a:accent6", cols["rule"]),
           ("a:hlink", cols["blue"]), ("a:folHlink", cols["wine"])]
    ph = lambda: E("a:solidFill", None, E("a:schemeClr", {"val": "phClr"}))  # noqa: E731
    font = lambda tag: E(tag, None, E("a:latin", {"typeface": PPTX_LATIN}), E("a:ea", {"typeface": ""}),  # noqa: E731
                         E("a:cs", {"typeface": ""}))
    parts["ppt/theme/theme1.xml"] = _xml(E(
        "a:theme", {"name": "Poster"},
        E("a:themeElements", None,
          E("a:clrScheme", {"name": "Poster"}, *[E(k, None, E("a:srgbClr", {"val": v})) for k, v in clr]),
          E("a:fontScheme", {"name": "Poster"}, font("a:majorFont"), font("a:minorFont")),
          E("a:fmtScheme", {"name": "Poster"},
            E("a:fillStyleLst", None, ph(), ph(), ph()),
            E("a:lnStyleLst", None, *[E("a:ln", {"w": w, "cap": "flat"}, ph()) for w in (6350, 12700, 19050)]),
            E("a:effectStyleLst", None, *[E("a:effectStyle", None, E("a:effectLst")) for _ in range(3)]),
            E("a:bgFillStyleLst", None, ph(), ph(), ph()))),
        E("a:objectDefaults"), E("a:extraClrSchemeLst")), {"a": A})
    parts["ppt/slideMasters/slideMaster1.xml"] = _xml(E(
        "p:sldMaster", None,
        E("p:cSld", None, E("p:bg", None, E("p:bgPr", None, E("a:solidFill", None, E("a:srgbClr", {"val": "FFFFFF"})),
                                            E("a:effectLst"))), _empty_tree()),
        E("p:clrMap", {"bg1": "lt1", "tx1": "dk1", "bg2": "lt2", "tx2": "dk2", "accent1": "accent1",
                       "accent2": "accent2", "accent3": "accent3", "accent4": "accent4", "accent5": "accent5",
                       "accent6": "accent6", "hlink": "hlink", "folHlink": "folHlink"}),
        E("p:sldLayoutIdLst", None, E("p:sldLayoutId", {"id": "2147483649", "r:id": "rId1"})),
        E("p:txStyles", None, E("p:titleStyle", None, _lvl1(4400)), E("p:bodyStyle", None, _lvl1(2800)),
          E("p:otherStyle", None, E("a:defPPr"), _lvl1(1800)))), {"a": A, "r": NSURI["r"], "p": P})
    parts["ppt/slideMasters/_rels/slideMaster1.xml.rels"] = _rels([
        ("rId1", RT + "slideLayout", "../slideLayouts/slideLayout1.xml"),
        ("rId2", RT + "theme", "../theme/theme1.xml")])
    parts["ppt/slideLayouts/slideLayout1.xml"] = _xml(E(
        "p:sldLayout", {"type": "blank", "preserve": "1"}, E("p:cSld", {"name": "Blank"}, _empty_tree()),
        E("p:clrMapOvr", None, E("a:masterClrMapping"))), {"a": A, "r": NSURI["r"], "p": P})
    parts["ppt/slideLayouts/_rels/slideLayout1.xml.rels"] = _rels([
        ("rId1", RT + "slideMaster", "../slideMasters/slideMaster1.xml")])
    parts["ppt/slides/slide1.xml"] = slide_xml(items, cols)
    parts["ppt/slides/_rels/slide1.xml.rels"] = _rels([
        ("rId1", RT + "slideLayout", "../slideLayouts/slideLayout1.xml")])
    return parts


def pptx_bytes(parts):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, data in parts.items():
            zi = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, data)
    return buf.getvalue()


# ------------------------------------------------------------------------------------------------ PowerPoint check

def _qn(tag):
    """'{uri}local' -> 'prefix:local' with the prefixes of NSURI."""
    if tag.startswith("{"):
        uri, loc = tag[1:].split("}")
        for k, v in NSURI.items():
            if v == uri:
                return f"{k}:{loc}"
        return f"?{uri}:{loc}"
    return tag


def _check_order(root, part, errors):
    def visit(el, parent):
        tag = _qn(el.tag)
        spec = OOXML_ORDER.get(f"{tag}@{parent}", OOXML_ORDER.get(tag))
        if spec is None:
            errors.append(f"{part}: element {tag} (in {parent}) not in the declared set")
            return
        allowed = set(spec.get("attrs", "").split())
        for k in el.attrib:
            ka = _qn(k)
            if ka not in allowed:
                errors.append(f"{part}: {tag} has undeclared attribute {ka}")
        for k in spec.get("req", "").split():
            if not any(_qn(a) == k for a in el.attrib):
                errors.append(f"{part}: {tag} lacks required attribute {k}")
        for k, v in el.attrib.items():
            test = OOXML_VALUES.get(f"{tag}@{_qn(k)}")
            if test is not None and not test(v):
                errors.append(f"{part}: {tag} {_qn(k)}={v!r} outside its allowed values")
        if (el.text or "").strip() and not spec.get("text"):
            errors.append(f"{part}: {tag} carries text")
        kids = [_qn(c.tag) for c in el]
        if "all" in spec:
            for c in kids:
                if c not in spec["all"] or kids.count(c) > 1:
                    errors.append(f"{part}: {tag} child {c} not allowed or repeated")
        else:
            seq = spec.get("seq", [])
            slot_of = {}
            for i, (alts, _) in enumerate(seq):
                for a in alts:
                    slot_of.setdefault(a, i)
            last, count = -1, {}
            for c in kids:
                if c not in slot_of:
                    errors.append(f"{part}: {tag} has child {c} outside its declared sequence")
                    continue
                i = slot_of[c]
                if i < last:
                    errors.append(f"{part}: {tag} child {c} out of order (after slot {seq[last][0]})")
                last = max(last, i)
                count[i] = count.get(i, 0) + 1
            for i, (alts, occ) in enumerate(seq):
                n = count.get(i, 0)
                if occ in ("1", "+") and n == 0:
                    errors.append(f"{part}: {tag} lacks required child {'|'.join(alts)}")
                if occ in ("1", "?") and n > 1:
                    errors.append(f"{part}: {tag} has {n} x {'|'.join(alts)} (at most one)")
            if len(kids) < spec.get("min_children", 0):
                errors.append(f"{part}: {tag} has {len(kids)} children, schema needs {spec['min_children']}")
        for c in el:
            visit(c, tag)
    visit(root, "")


def _resolve(src, target):
    base = src.rsplit("/", 1)[0] if "/" in src else ""
    out = []
    for seg in (base + "/" + target if base else target).split("/"):
        if seg == "..":
            out.pop()
        elif seg and seg != ".":
            out.append(seg)
    return "/".join(out)


REL_CT = {"officeDocument": CT + "presentationml.presentation.main+xml", "slide": CT + "presentationml.slide+xml",
          "slideMaster": CT + "presentationml.slideMaster+xml", "slideLayout": CT + "presentationml.slideLayout+xml",
          "theme": CT + "theme+xml", "presProps": CT + "presentationml.presProps+xml",
          "viewProps": CT + "presentationml.viewProps+xml", "tableStyles": CT + "presentationml.tableStyles+xml",
          "core-properties": "application/vnd.openxmlformats-package.core-properties+xml",
          "extended-properties": CT + "extended-properties+xml"}
IMPLICIT_RELS = {"officeDocument", "core-properties", "extended-properties", "presProps", "viewProps", "theme",
                 "tableStyles", "slideLayout@slide", "slideMaster@slideLayout"}
# Relationships each part must have (ECMA-376 Part 1, 13.3: a slide has exactly one slideLayout, a layout exactly
# one slideMaster, a master exactly one theme and its layouts; the presentation its master(s), one theme and here
# its one slide; the package one officeDocument). Keyed by the source's content type ("" = the package root);
# value: relationship type -> (min, max) count. Without them PowerPoint offers to repair the file.
REQUIRED_RELS = {
    "": {"officeDocument": (1, 1)},
    CT + "presentationml.presentation.main+xml": {"slideMaster": (1, None), "theme": (1, 1), "slide": (1, None)},
    CT + "presentationml.slideMaster+xml": {"theme": (1, 1), "slideLayout": (1, None)},
    CT + "presentationml.slideLayout+xml": {"slideMaster": (1, 1)},
    CT + "presentationml.slide+xml": {"slideLayout": (1, 1)},
}
# An explicit r:id on these elements must point to a relationship of this type.
RID_TYPE = {"p:sldMasterId": "slideMaster", "p:sldId": "slide", "p:sldLayoutId": "slideLayout"}


def verify_pptx(data, items, content):
    """Structural check of a .pptx (bytes) against the layout primitives. Returns (errors, notes)."""
    errors, notes = [], []
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as ex:
        return [f"pptx: not a zip ({ex})"], notes
    names = z.namelist()
    if len(set(names)) != len(names):
        errors.append("pptx: duplicate zip entries")
    if names[0] != "[Content_Types].xml":
        errors.append("pptx: [Content_Types].xml is not the first entry")
    roots = {}
    for n in names:
        raw = z.read(n)
        if not raw.startswith(XML_DECL.encode()):
            errors.append(f"{n}: XML declaration is not UTF-8 standalone=yes")
        try:
            raw.decode("utf-8")
            roots[n] = ET.fromstring(raw)
        except Exception as ex:  # noqa: BLE001
            errors.append(f"{n}: not well-formed ({ex})")
    for n, r in roots.items():
        _check_order(r, n, errors)
    for n in names:
        if re.search(r"(media|embeddings|activeX|vbaProject|oleObject)", n, re.I) or n.endswith(".bin"):
            errors.append(f"pptx: picture / object / macro part {n}")
    # content types
    ct = roots.get("[Content_Types].xml")
    ovr = {}
    if ct is not None:
        dflt = {e.get("Extension"): e.get("ContentType") for e in ct if _qn(e.tag) == "ct:Default"}
        ovr = {e.get("PartName"): e.get("ContentType") for e in ct if _qn(e.tag) == "ct:Override"}
        for p in ovr:
            if p.lstrip("/") not in names:
                errors.append(f"content types: override for missing part {p}")
        for n in names:
            if n == "[Content_Types].xml":
                continue
            if n.endswith(".rels"):
                if dflt.get("rels") != "application/vnd.openxmlformats-package.relationships+xml":
                    errors.append(f"content types: no relationships type for {n}")
            elif "/" + n not in ovr:  # every XML part needs its specific type, not the application/xml default
                errors.append(f"content types: no override for {n}")
        if "macroEnabled" in "".join(ovr.values()):
            errors.append("content types: macro-enabled type")
    # relationships: every target exists, every part is reached, every explicit r:id resolves and every rel is used
    reached = set()
    rel_types = {}  # source part -> relationship types, one entry per relationship
    for n in names:
        if not n.endswith(".rels"):
            continue
        d, f = n.rsplit("_rels/", 1)
        src = d + f[:-5]
        ids = {}
        rel_types[src] = []
        for e in roots.get(n, []):
            rid, typ, tgt = e.get("Id"), e.get("Type").rsplit("/", 1)[-1], e.get("Target")
            if rid in ids:
                errors.append(f"{n}: duplicate Id {rid}")
            dst = _resolve(src, tgt)
            ids[rid] = (typ, dst)
            rel_types[src].append(typ)
            want = REL_CT.get(typ)
            if ct is not None and want and ovr.get("/" + dst) != want:
                errors.append(f"content types: {dst} is {ovr.get('/' + dst)}, its relationship ({typ}) needs {want}")
            if dst not in names:
                errors.append(f"{n}: {rid} -> {tgt} does not resolve")
            reached.add(dst)
        used = set()
        if src in roots:
            for el in roots[src].iter():
                for k, v in el.attrib.items():
                    if _qn(k) == "r:id":
                        used.add(v)
                        if v not in ids:
                            errors.append(f"{src}: r:id {v} has no relationship")
                        elif _qn(el.tag) in RID_TYPE and ids[v][0] != RID_TYPE[_qn(el.tag)]:
                            errors.append(f"{src}: {_qn(el.tag)} r:id {v} is a {ids[v][0]} relationship, "
                                          f"needs {RID_TYPE[_qn(el.tag)]}")
        stype = re.sub(r"\d*\.xml$", "", src.rsplit("/", 1)[-1])
        for rid, (typ, dst) in ids.items():
            if rid not in used and typ not in IMPLICIT_RELS and f"{typ}@{stype}" not in IMPLICIT_RELS:
                errors.append(f"{n}: relationship {rid} ({typ}) is never used")
    for n in names:
        if n != "[Content_Types].xml" and not n.endswith(".rels") and n not in reached:
            errors.append(f"pptx: part {n} is not reached by any relationship")
    # mandatory relationships, by the source's content type
    srcs = [("", "")] + [(n, ovr.get("/" + n)) for n in names if n != "[Content_Types].xml" and not n.endswith(".rels")]
    for src, ctype in srcs:
        for typ, (lo, hi) in REQUIRED_RELS.get(ctype, {}).items():
            k = rel_types.get(src, []).count(typ)
            if k < lo or (hi is not None and k > hi):
                want = f"exactly {lo}" if hi == lo else f"at least {lo}" if hi is None else f"{lo}-{hi}"
                errors.append(f"{src or 'package'}: {k} {typ} relationship(s), needs {want}")
    if not any(c == CT + "presentationml.slide+xml" for _, c in srcs):
        errors.append("pptx: no slide part")
    # docProps: no path, no person other than the printed authors
    for n in ("docProps/core.xml", "docProps/app.xml"):
        txt = z.read(n).decode("utf-8") if n in names else ""
        if re.search(r"(/home/|/Users/|[A-Za-z]:\\|@)", txt) or "creator>" in txt and "<dc:creator/>" not in txt:
            errors.append(f"{n}: carries a path, an address or a creator")
    # slide size
    pres = roots.get("ppt/presentation.xml")
    sz = pres.find(f"{{{NSURI['p']}}}sldSz") if pres is not None else None
    W, H = content["meta"]["page_mm"]
    if sz is None or (int(sz.get("cx")), int(sz.get("cy"))) != (30276000, 42804000) or \
            (emu(W), emu(H)) != (30276000, 42804000):
        errors.append("presentation: slide size is not 30,276,000 x 42,804,000 EMU")
    sld = roots.get("ppt/slides/slide1.xml")
    if sld is None:
        return errors + ["pptx: no slide1.xml"], notes
    try:
        errors_s, notes_s = _verify_slide(sld, items, content)
    except Exception as ex:  # noqa: BLE001  (a damaged slide must fail the check, not crash it)
        errors_s, notes_s = [f"slide: check could not complete ({ex!r})"], []
    return errors + errors_s, notes + notes_s


def _verify_slide(sld, items, content):
    A, P = NSURI["a"], NSURI["p"]
    errors, notes = [], []
    cols = content["meta"]["colors"]
    a_, p_ = (lambda t: f"{{{A}}}{t}"), (lambda t: f"{{{P}}}{t}")
    tree = sld.find(f"{p_('cSld')}/{p_('spTree')}")
    shapes = {}  # name -> element (shapes and groups)
    order = []
    ids = []

    def box(el):
        x = el.find(f".//{a_('xfrm')}")
        o, e = x.find(a_("off")), x.find(a_("ext"))
        return (int(o.get("x")), int(o.get("y")), int(e.get("cx")), int(e.get("cy")),
                x.get("flipH") == "1", x.get("flipV") == "1")

    def walk(el, depth):
        for c in el:
            t = _qn(c.tag)
            if t not in ("p:sp", "p:cxnSp", "p:grpSp"):
                continue
            nv = c.find(f"./*/{p_('cNvPr')}")
            name = nv.get("name")
            ids.append(int(nv.get("id")))
            if name in shapes:
                errors.append(f"slide: shape name {name} occurs twice")
            shapes[name] = c
            order.append(name)
            if t != "p:grpSp":
                x, y, w, h, _, _ = box(c)
                if x < 0 or y < 0 or x + w > 30276000 or y + h > 42804000:
                    errors.append(f"slide: {name} lies outside the slide")
            if t == "p:grpSp":
                xf = c.find(f"{p_('grpSpPr')}/{a_('xfrm')}")
                v = {k: tuple(int(xf.find(a_(k)).get(a)) for a in (("x", "y") if "ff" in k else ("cx", "cy")))
                     for k in ("off", "ext", "chOff", "chExt")}
                if v["off"] != v["chOff"] or v["ext"] != v["chExt"]:
                    errors.append(f"slide: group {name} scales its children (chOff/chExt differ from off/ext)")
                bb = []
                for k in c:
                    if _qn(k.tag) in ("p:sp", "p:cxnSp"):
                        x, y, w, h, _, _ = box(k)
                        bb.append((x, y, x + w, y + h))
                    elif _qn(k.tag) == "p:grpSp":
                        xk = k.find(f"{p_('grpSpPr')}/{a_('xfrm')}")
                        o, e = xk.find(a_("off")), xk.find(a_("ext"))
                        bb.append((int(o.get("x")), int(o.get("y")), int(o.get("x")) + int(e.get("cx")),
                                   int(o.get("y")) + int(e.get("cy"))))
                if not bb:
                    errors.append(f"slide: group {name} is empty")
                    continue
                ext = (min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb))
                if ext != (v["off"][0], v["off"][1], v["off"][0] + v["ext"][0], v["off"][1] + v["ext"][1]):
                    errors.append(f"slide: group {name} extent differs from its children's extent")
                walk(c, depth + 1)
    walk(tree, 0)
    if len(set(ids)) != len(ids) or min(ids) < 2:
        errors.append("slide: shape ids not unique positive integers")
    # groups follow the layout's group paths
    gnames = {n for n in shapes if _qn(shapes[n].tag) == "p:grpSp"}
    want_groups = set()
    for it in items:
        parts = it["group"].split("/")
        want_groups |= {"/".join(parts[:i]) for i in range(1, len(parts) + 1)}
    cross = {it["name"] for it in items if it["kind"] == "marker" and it["shape"] == "cross"}
    if gnames != want_groups | cross:
        errors.append(f"slide: groups {sorted(gnames ^ (want_groups | cross))[:5]} differ from the layout")
    # every primitive exactly once, in layout order, with its geometry and style
    prim_names = [it["name"] for it in items]
    in_slide = [n for n in order if n in set(prim_names)]
    if in_slide != prim_names:
        errors.append("slide: primitives missing, repeated or not in layout (z) order")
    extra = [n for n in order if n not in set(prim_names) and n not in gnames and not re.search(r"/stroke[12]$", n)]
    if extra:
        errors.append(f"slide: shapes that are not primitives: {extra[:5]}")

    def srgb(el):
        f = el.find(a_("solidFill"))
        return None if f is None else f.find(a_("srgbClr")).get("val")

    def line_of(sp):
        ln = sp.find(f"{p_('spPr')}/{a_('ln')}")
        if ln is None or ln.find(a_("noFill")) is not None:
            return None, 0
        return srgb(ln), int(ln.get("w"))

    marks_re = r"\*\*(.+?)\*\*|==(.+?)=="
    n_checked = {"text": 0, "rect": 0, "line": 0, "marker": 0}
    for it in items:
        el = shapes.get(it["name"])
        if el is None:
            errors.append(f"slide: {it['name']} missing")
            continue
        k, nm = it["kind"], it["name"]
        tag = _qn(el.tag)
        bad = []
        if k == "text":
            x, y, w, h = text_box_mm(it)
            if tag != "p:sp" or box(el)[:4] != (emu(x), emu(y), emu(w), emu(h)):
                bad.append("box")
            if el.find(f"{p_('nvSpPr')}/{p_('cNvSpPr')}").get("txBox") != "1":
                bad.append("not a text box")
            bp = el.find(f"{p_('txBody')}/{a_('bodyPr')}")
            if [bp.get(a) for a in ("wrap", "lIns", "tIns", "rIns", "bIns", "anchor")] != \
                    ["square", "0", "0", "0", "0", "ctr" if it["valign"] == "middle" else "t"] or \
                    bp.find(a_("noAutofit")) is None:
                bad.append("bodyPr")
            paras = el.findall(f"{p_('txBody')}/{a_('p')}")
            lines = [pptx_typeset(ln) for ln in it["text"].split("\n")]
            if len(paras) != len(lines):
                bad.append("paragraph count")
            for para, line in zip(paras, lines):
                runs = para.findall(a_("r"))
                txt = "".join(r.find(a_("t")).text or "" for r in runs)
                if txt != plain(line):
                    bad.append(f"text {txt!r} != {plain(line)!r}")
                # what TeX never prints (checked on the slide text itself, not through pptx_typeset): a run of
                # spaces, a space at either end of a line, a straight quote or a dash ligature left as hyphens
                if re.search(r" {2}|^ | $|['`]|--", txt):
                    bad.append(f"spaces / quotes not as TeX prints them in {txt!r}")
                ppr = para.find(a_("pPr"))
                if ppr.get("algn") != {"left": "l", "center": "ctr", "right": "r"}[it["align"]]:
                    bad.append("align")
                sp = ppr.find(f"{a_('lnSpc')}/{a_('spcPts')}")
                if sp is None or int(sp.get("val")) != pt100(it["lead"]):
                    bad.append("line spacing")
                marked = [plain(m1 or m2) for m1, m2 in re.findall(marks_re, line)]
                wine_marked = "".join(plain(m2) for m1, m2 in re.findall(marks_re, line) if m2)
                subs = "".join(re.findall(r"π_\{([^}]*)\}", line))
                got_bold, got_wine, got_sub = "", "", ""
                for r in runs:
                    rp, t = r.find(a_("rPr")), r.find(a_("t")).text or ""
                    if int(rp.get("sz")) != pt100(it["size"]):
                        bad.append("size")
                    if rp.get("b") == "1":
                        got_bold += t
                    c = srgb(rp)
                    if c != cols[it["color"]]:
                        if c == cols["wine"]:
                            got_wine += t
                        else:
                            bad.append(f"colour {c}")
                    if rp.get("baseline"):
                        got_sub += t
                    lat = rp.find(a_("latin"))
                    if lat is None or lat.get("typeface") != PPTX_LATIN:
                        bad.append("latin font")
                    cjk = any("一" <= ch <= "鿿" for ch in t)
                    ea = rp.find(a_("ea"))
                    if cjk != (ea is not None and ea.get("typeface") == PPTX_EA) or \
                            (cjk and not all("一" <= ch <= "鿿" for ch in t)):
                        bad.append("East Asian font / run split")
                    for ch in t:
                        if ord(ch) > 127 and ch not in PPTX_CHARS and not "一" <= ch <= "鿿":
                            bad.append(f"undeclared character U+{ord(ch):04X}")
                if it["weight"] == "bold":
                    if got_bold != txt:
                        bad.append("weight")
                elif got_bold != "".join(marked):
                    bad.append("inline bold")
                if it["color"] != "wine" and got_wine != wine_marked:
                    bad.append("inline colour")
                if got_sub != subs:
                    bad.append("subscript")
        elif k == "rect":
            if tag != "p:sp" or box(el)[:4] != (emu(it["x"]), emu(it["y"]), emu(it["w"]), emu(it["h"])):
                bad.append("box")
            g = el.find(f"{p_('spPr')}/{a_('prstGeom')}")
            if g.get("prst") != ("roundRect" if it["radius"] else "rect"):
                bad.append("geometry")
            if it["radius"]:
                gd = g.find(f"{a_('avLst')}/{a_('gd')}")
                r_mm = int(gd.get("fmla").split()[1]) / 100000 * min(it["w"], it["h"])
                if abs(r_mm - it["radius"]) > 0.01:
                    bad.append("corner radius")
            if srgb(el.find(p_("spPr"))) != (cols[it["fill"]] if it["fill"] else None):
                bad.append("fill")
            if line_of(el) != ((cols[it["stroke"]], emu(it["stroke_w"])) if it["stroke"] else (None, 0)):
                bad.append("line")
        elif k == "line":
            pts = [(emu(a), emu(b)) for a, b in it["pts"]]
            if len(pts) == 2:
                x, y, w, h, fh, fv = box(el)
                p0 = (x + (w if fh else 0), y + (h if fv else 0))
                p1 = (x + (0 if fh else w), y + (0 if fv else h))
                if tag != "p:cxnSp" or [p0, p1] != pts:
                    bad.append("end points")
            else:
                x, y, w, h, _, _ = box(el)
                got = [(x + int(q.get("x")), y + int(q.get("y"))) for q in el.iter(a_("pt"))]
                if got != pts:
                    bad.append("polyline points")
            ln = el.find(f"{p_('spPr')}/{a_('ln')}")
            if line_of(el) != (cols[it["color"]], emu(it["width"])):
                bad.append("line colour / width")
            if (ln.find(a_("custDash")) is not None) != bool(it["dash"]):
                bad.append("dash")
            if (ln.find(a_("tailEnd")) is not None) != (it["arrow"] in ("end", "both")):
                bad.append("arrow")
        else:
            prst, a, b, c, d, lw = marker_box(it)
            if prst == "cross":
                ss = [s for s in el if _qn(s.tag) == "p:cxnSp"]
                ends = []
                for s in ss:
                    x, y, w, h, fh, fv = box(s)
                    ends.append(((x, y + (h if fv else 0)), (x + w, y + (0 if fv else h))))
                    if line_of(s) != (cols[it["color"]], emu(lw)):
                        bad.append("cross stroke")
                if sorted(ends) != sorted([((emu(a), emu(b)), (emu(c), emu(d))), ((emu(a), emu(d)), (emu(c), emu(b)))]):
                    bad.append("cross end points")
            else:
                if box(el)[:4] != (emu(a), emu(b), emu(c) - emu(a), emu(d) - emu(b)):
                    bad.append("box")
                if el.find(f"{p_('spPr')}/{a_('prstGeom')}").get("prst") != prst:
                    bad.append("geometry")
                if it.get("open"):
                    if srgb(el.find(p_("spPr"))) is not None or line_of(el) != (cols[it["color"]], emu(lw)):
                        bad.append("open marker style")
                elif srgb(el.find(p_("spPr"))) != cols[it["color"]] or line_of(el) != (cols["white"], emu(lw)):
                    bad.append("marker style")
                cx_, cy_ = (emu(a) + emu(c)) / 2, (emu(b) + emu(d)) / 2
                if prst != "triangle" and (abs(cx_ - emu(it["x"])) > 1 or abs(cy_ - emu(it["y"])) > 1):
                    bad.append("not centred on the point")
        n_checked[k] += 1
        if bad:
            errors.append(f"slide: {nm}: {', '.join(sorted(set(bad)))}")
    slide_text = ["".join(t.text or "" for t in sp.iter(a_("t"))) for n, sp in
                  ((n, shapes[n]) for n in order) if _qn(sp.tag) == "p:sp" and sp.find(p_("txBody")) is not None]
    want_text = ["".join(pptx_typeset(ln) for ln in plain(it["text"]).split("\n")) for it in items
                 if it["kind"] == "text"]
    if slide_text != want_text:
        errors.append("slide: text of the slide differs from the layout's text primitives (or their order)")
    kinds = {}
    for n in order:
        t = _qn(shapes[n].tag)
        kinds[t] = kinds.get(t, 0) + 1
    notes.append(f"pptx slide: {len(order)} named shapes ({', '.join(f'{k} {v}' for k, v in sorted(kinds.items()))}); "
                 f"primitives checked: {n_checked}; groups {len(gnames)}")
    return errors, notes


# ------------------------------------------------------------------------------------------------ main


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--content", default=str(CONTENT))
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dump-layout")
    ap.add_argument("--tex", nargs="?", const=str(TEX_OUT))
    ap.add_argument("--pptx", nargs="?", const=str(PPTX_OUT))
    ap.add_argument("--verify-pptx", metavar="FILE",
                    help="structural check of any .pptx against the layout (without the comparison with the generator)")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    content = json.loads(Path(a.content).read_text(encoding="utf-8"))
    items, nums = layout(content)
    rc = 0
    if a.check:
        errors, notes, words, smallest = check(content, items, nums)
        parts = pptx_parts(items, content)
        perr, pnotes = verify_pptx(pptx_bytes(parts), items, content)
        errors += perr
        notes += pnotes
        if not PPTX_OUT.exists():  # the deliverable must exist and be what the generator writes now (part by part)
            errors.append(f"{PPTX_OUT.relative_to(REPO)} is missing: run --pptx to write it")
        else:
            with zipfile.ZipFile(PPTX_OUT) as z:
                old = {n: z.read(n) for n in z.namelist()}
            if old != parts:
                errors.append(f"{PPTX_OUT.relative_to(REPO)} is stale: run --pptx to regenerate it")
            else:
                notes.append(f"{PPTX_OUT.relative_to(REPO)}: every part equals the generator's output")
        for n in notes:
            print("ok   ", n)
        print(f"body words: {words}; smallest type size: {smallest} pt; primitives: {len(items)}")
        for e in errors:
            print("FAIL ", e)
        print("check:", "FAILED" if errors else "passed")
        rc = 1 if errors else 0
    if a.verify_pptx:
        perr, pnotes = verify_pptx(Path(a.verify_pptx).read_bytes(), items, content)
        for n in pnotes:
            print("ok   ", n)
        for e in perr:
            print("FAIL ", e)
        print(f"verify {a.verify_pptx}:", "FAILED" if perr else "passed")
        rc = rc or (1 if perr else 0)
    if a.dump_layout:
        Path(a.dump_layout).write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.tex:
        try:
            rel = Path(a.content).resolve().relative_to(REPO).as_posix()
        except ValueError:
            rel = Path(a.content).name
        Path(a.tex).write_text(tex_render(items, content, rel), encoding="utf-8", newline="\n")
    if a.pptx:
        data = pptx_bytes(pptx_parts(items, content))
        perr, _ = verify_pptx(data, items, content)
        for e in perr:
            print("FAIL ", e)
        Path(a.pptx).write_bytes(data)
        print(f"wrote {a.pptx} ({len(data):,} bytes); structural check {'FAILED' if perr else 'passed'}")
        rc = rc or (1 if perr else 0)
    return rc


if __name__ == "__main__":
    sys.exit(main())
