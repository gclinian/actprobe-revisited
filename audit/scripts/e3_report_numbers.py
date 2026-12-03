"""[exp-E3] Numbers for rule DR-E1 (promotion test), predictions Q38 (a-g) and Q41 (a-d), and the matched-pair /
within-scene table, read from results/method_own/rows/<variant>.json (scripts/e3_screen.py output). No verdicts
(the lead writes them). Out: results/method_own/e3_screen_numbers.md.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
import os
D = Path(os.environ.get("E3_ROWS", RUN / "results/method_own/rows"))
OUTF = Path(os.environ.get("E3_NUMBERS_OUT", RUN / "results/method_own/e3_screen_numbers.md"))


def load(v):
    p = D / f"{v}.json"
    return json.loads(p.read_text()) if p.exists() else None


def f(x, d=1, s=True):
    if x is None or (isinstance(x, float) and not math.isfinite(x)) or isinstance(x, str):
        return str(x) if isinstance(x, str) else "–"
    return f"{x:+.{d}f}" if s else f"{x:.{d}f}"


def ci(c):
    return "" if not c else f" [{c[0]:+.1f}, {c[1]:+.1f}]"


def excl(c):
    return bool(c) and (c[0] > 0 or c[1] < 0)


def main():
    rows = {p.stem: json.loads(p.read_text()) for p in sorted(D.glob("*.json"))}
    L = ["# Screening numbers for DR-E1, Q38 and Q41 ([exp-E3], scripts/e3_report_numbers.py)", "",
         "Source: results/method_own/rows/*.json (complete valid sets, development data). All differences to "
         "STAC-Single computed on the same episodes; intervals: task bootstrap (and scene bootstrap where marked). "
         "No verdicts here.", ""]
    # ---- DR-E1 promotion test
    L += ["## DR-E1 (4): promotion test of the deployable variants", "",
          "Criterion: the task-level interval of the difference to STAC-Single excludes zero on the seen or unseen "
          "four-suite mean of same-task AUROC q = .25, or of the decision value at the 10 % budget at matched loss "
          "(variant's realised loss <= reference's + 0.5 point; reference = gate + timer + STAC-Single alarm).", "",
          "| variant | seen d run25 [task] | unseen d run25 [task] | seen d dec10 [task] (lost / ref lost) | "
          "unseen d dec10 [task] (lost / ref lost) | meets |", "|---|---|---|---|---|---|"]
    meets = []
    for v, r in rows.items():
        if r["meta"]["privileged"] or r["meta"]["kind"] not in ("variant",) or r["meta"]["status"] != "ok":
            continue
        m = r["panel"]["mean"]
        hit = []
        cells = []
        for prot in ("seen", "unseen"):
            x = m.get(prot, {})
            if excl(x.get("boot_run25_ci")):
                hit.append(f"{prot} run25 {'+' if x['d_run25'] > 0 else '-'}")
            matched = x.get("lost10", math.inf) <= x.get("ref_lost10", -math.inf) + 0.5
            if excl(x.get("boot_dec10_ci")) and matched:
                hit.append(f"{prot} dec10 {'+' if x['d_dec10'] > 0 else '-'}")
            cells.append((x, matched))
        pos = [h for h in hit if h.endswith("+")]
        if pos:
            meets.append((v, pos))
        (xs, ms), (xu, mu) = cells
        L.append(f"| {v} | {f(xs.get('d_run25'))}{ci(xs.get('boot_run25_ci'))} | {f(xu.get('d_run25'))}{ci(xu.get('boot_run25_ci'))} | "
                 f"{f(xs.get('d_dec10'))}{ci(xs.get('boot_dec10_ci'))} ({f(xs.get('lost10'), s=False)} / {f(xs.get('ref_lost10'), s=False)}"
                 f"{'' if ms else ', NOT matched'}) | {f(xu.get('d_dec10'))}{ci(xu.get('boot_dec10_ci'))} ({f(xu.get('lost10'), s=False)} / "
                 f"{f(xu.get('ref_lost10'), s=False)}{'' if mu else ', NOT matched'}) | {', '.join(hit) if hit else 'no'} |")
    L += ["", "Variants with an interval excluding zero in the POSITIVE direction: "
          + ("; ".join(f"{v} ({', '.join(h)})" for v, h in meets) if meets else "none") + ".", ""]

    def g(v, prot, k):
        r = rows.get(v)
        return None if r is None else r["panel"]["mean"].get(prot, {}).get(k)

    def rp(v, k):
        r = rows.get(v)
        return None if r is None else r["panel"].get("replicate", {}).get(k)
    # ---- Q38
    L += ["## Q38 (numbers per part)", ""]
    L.append(f"- (a) all_gbt same-task q .25, seen mean: d = {f(g('all_gbt', 'seen', 'd_run25'))}{ci(g('all_gbt', 'seen', 'boot_run25_ci'))} "
             f"(scene interval{ci(g('all_gbt', 'seen', 'boot_run25_scene_ci'))}).")
    L.append(f"- (b) all_gbt decision value at 10 %, seen mean, vs gate + timer + STAC-Single: fixed budget d = "
             f"{f(g('all_gbt', 'seen', 'd_dec10'))}{ci(g('all_gbt', 'seen', 'boot_dec10_ci'))} (realised loss "
             f"{f(g('all_gbt', 'seen', 'lost10'), s=False)} vs {f(g('all_gbt', 'seen', 'ref_lost10'), s=False)}); "
             f"DR-M5 frontier at 10 % d = {f(g('all_gbt', 'seen', 'fr_at10'))}{ci(g('all_gbt', 'seen', 'fr_at10_ci'))}, "
             f"mean over 3-12 % d = {f(g('all_gbt', 'seen', 'fr_primary'))}{ci(g('all_gbt', 'seen', 'fr_primary_ci'))}.")
    L.append(f"- (c) same-task seen mean d: ev_plus_stac {f(g('ev_plus_stac', 'seen', 'd_run25'))}{ci(g('ev_plus_stac', 'seen', 'boot_run25_ci'))}; "
             f"rec_predictor {f(g('rec_predictor', 'seen', 'd_run25'))}{ci(g('rec_predictor', 'seen', 'boot_run25_ci'))}.")
    L.append(f"- (d) hs_dyn_gbt same-task seen mean d = {f(g('hs_dyn_gbt', 'seen', 'd_run25'))}{ci(g('hs_dyn_gbt', 'seen', 'boot_run25_ci'))}; "
             f"decision value at 10 % fixed budget d = {f(g('hs_dyn_gbt', 'seen', 'd_dec10'))}{ci(g('hs_dyn_gbt', 'seen', 'boot_dec10_ci'))} "
             f"(loss {f(g('hs_dyn_gbt', 'seen', 'lost10'), s=False)} vs {f(g('hs_dyn_gbt', 'seen', 'ref_lost10'), s=False)}); "
             f"frontier at 10 % d = {f(g('hs_dyn_gbt', 'seen', 'fr_at10'))}{ci(g('hs_dyn_gbt', 'seen', 'fr_at10_ci'))}.")
    L.append("- (e) PRIVILEGED, LIBERO-10, same-task seen d: "
             + "; ".join(f"{v} {f(g(v, 'seen', 'd_run25'))}{ci(g(v, 'seen', 'boot_run25_ci'))}"
                         for v in ("replicate_twin_m1_stac", "replicate_twin_m2_stac", "replicate_twin_m4_stac",
                                   "replicate_twin_m1", "replicate_twin_m2", "replicate_twin_m4")) + ".")
    dep = [v for v, r in rows.items() if not r["meta"]["privileged"] and r["meta"]["status"] == "ok"
           and r["meta"]["kind"] == "variant"]
    L.append("- (f) matched pairs inside a scene (LIBERO-10, q .25), d to STAC-Single [scene interval]: "
             + "; ".join(f"{v} {f(rp(v, 'd_within25'))}{ci(rp(v, 'd_within25_ci'))}" for v in dep) + ".")
    L.append("- (g) unseen same-task mean d [task interval]: "
             + "; ".join(f"{v} {f(g(v, 'unseen', 'd_run25'))}{ci(g(v, 'unseen', 'boot_run25_ci'))}" for v in dep) + ".")
    # ---- Q41
    L += ["", "## Q41 (numbers per part)", ""]
    L.append(f"- (a) stack2_own same-task q .25 seen mean d = {f(g('stack2_own', 'seen', 'd_run25'))}{ci(g('stack2_own', 'seen', 'boot_run25_ci'))}.")
    a2, s2 = g("all_stack", "seen", "d_run25"), g("stack2_own", "seen", "d_run25")
    L.append(f"- (b) all_stack seen mean d = {f(a2)}{ci(g('all_stack', 'seen', 'boot_run25_ci'))}; all_stack - stack2_own = "
             f"{f(a2 - s2) if a2 is not None and s2 is not None else '–'} (point difference of the two seen means).")
    for v in ("stack2_own", "all_stack"):
        L.append(f"- (c) {v}: matched pairs d = {f(rp(v, 'd_within25'))}{ci(rp(v, 'd_within25_ci'))}; within-scene part d = "
                 f"{f(rp(v, 'd_within25'))} vs all-pairs d = {f(rp(v, 'd_all25'))}{ci(rp(v, 'd_all25_ci'))} and between-scene d = "
                 f"{f(rp(v, 'd_between25'))} (LIBERO-10 replicate set, q .25).")
    L.append(f"- (d) all_stack DR-M5 frontier at 10 %, seen mean, vs gate + timer + STAC-Single: d = "
             f"{f(g('all_stack', 'seen', 'fr_at10'))}{ci(g('all_stack', 'seen', 'fr_at10_ci'))}; mean over 3-12 % d = "
             f"{f(g('all_stack', 'seen', 'fr_primary'))}{ci(g('all_stack', 'seen', 'fr_primary_ci'))}; fixed budget d = "
             f"{f(g('all_stack', 'seen', 'd_dec10'))}{ci(g('all_stack', 'seen', 'boot_dec10_ci'))}.")
    # ---- matched pairs table
    L += ["", "## Matched pairs and the within-scene part (LIBERO-10 exact replicates, seen-protocol parts)", "",
          "| row | matched pairs q .25 [scene] | d [scene] | q .50 | all same-task pairs q .25 | d | between scenes | d | "
          "within - between [scene] | pairs (within / all) |", "|---|---|---|---|---|---|---|---|---|---|"]
    for v, r in rows.items():
        x = r["panel"].get("replicate", {})
        if not x:
            continue
        nd = x.get("within25") == "not defined"
        L.append(f"| {v}{' (privileged)' if r['meta']['privileged'] else ''} | "
                 f"{'not defined' if nd else f(x['within25'], s=False) + ci(x.get('within25_ci')).replace('+', '')} | "
                 f"{'not defined' if nd else f(x['d_within25']) + ci(x.get('d_within25_ci'))} | "
                 f"{'not defined' if nd else f(x['within50'], s=False)} | {f(x['all25'], s=False)} | {f(x['d_all25'])} | "
                 f"{f(x['between25'], s=False)} | {f(x['d_between25'])} | "
                 f"{'not defined' if nd else f(x['w_minus_b25']) + ci(x.get('w_minus_b25_ci'))} | "
                 f"{'–' if nd else x['within25_pairs']} / {x['all25_pairs']} |")
    # ---- seconds
    L += ["", "## CPU seconds per row", "", "| row | status | CPU s | wall s |", "|---|---|---|---|"]
    for v, r in rows.items():
        L.append(f"| {v} | {r['meta']['status']} | {r['meta']['cpu_seconds']} | {r['meta']['wall_seconds']} |")
    OUTF.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
