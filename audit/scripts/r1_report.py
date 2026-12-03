"""[exp-R1] Tables of results/method_own/eval_rim/r1_report.md from RESULT.json (THE R1 run), rim_dev.json (development)
and scratch/r1/selftest.json. No metric is computed here; every number is read from those files.

  env/bin/python -B scripts/r1_report.py > scratch/r1/r1_report_tables.md
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "results/method_own/eval_rim"


def F(x, s=True, nd=1):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "–"
    return f"{x:+.{nd}f}" if s else f"{x:.{nd}f}"


def CI(c):
    if not c or c[0] is None or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in c):
        return "[–]"
    return f"[{c[0]:+.1f}, {c[1]:+.1f}]"


LABEL = {"exact_m1": "exact, m = 1", "exact_m2": "exact, m = 2", "exact_m4": "exact, m = 4", "disp_1mm": "1 mm, m = 1",
         "disp_3mm": "3 mm, m = 1", "disp_3mm_m2": "3 mm, m = 2", "disp_3mm_m1_on_m2set": "3 mm, m = 1 on the m = 2 set",
         "disp_3mm_m3": "3 mm, m = 3", "disp_3mm_m1_on_m3set": "3 mm, m = 1 on the m = 3 set",
         "disp_10mm_valid": "10 mm, m = 1 (every scene)", "disp_10mm_subset": "10 mm, m = 1 (GPU-1 subset)",
         "geometry_pre": "scene geometry (no simulator)", "geometry_pre_on_3mmset": "scene geometry on the 3 mm set"}


def main():
    R = json.loads((OUT / "RESULT.json").read_text())
    dev = json.loads((RUN / "results/method_own/rim_dev.json").read_text())["rows"]
    rows = R["rows"]
    L = []
    L += ["## Main table (locked LIBERO-10 scenes)", "",
          "Same-task still-running AUROC; d = RIM minus reference on the same episodes and pairs, [task] intervals (scene-level "
          "intervals in eval_rim.md); frontier = DR-M5 primary (mean over realised loss 3-12 %) of gate + timer + RIM alarm "
          "minus gate + timer + reference alarm, [task] [scene]; * = primary by development ((i) inherited).", "",
          "| twin condition | evidence | * | eps (fail) / scenes / tasks | q = 0 | q = .25 [task] | q = .50 | d STAC q .25 | d ActProbe ens q .25 | "
          "d ActProbe seed-mean | d SAFE-LSTM ens | d SAFE-MLP ens | frontier vs ActProbe, free | charged | charge | break-even x |",
          "|" + "---|" * 16]
    for n, r in rows.items():
        star = ("*" + ("(i)" if r.get("primary_inherited") else "")) if r.get("primary_same_task") else ""
        ff, fc = r.get("fr_free_vs_actprobe", {}), r.get("fr_charged_vs_actprobe", {})
        be = r.get("breakeven_vs_actprobe")
        L.append(f"| {LABEL.get(r['source'], r['source'])} | {r['evidence']} | {star} | {r['n_eps']} ({r['n_fail']}) / {r['n_scenes']} / {r['n_tasks']} | "
                 f"{F(r['run0'], False)} | {F(r['run25'], False)} {CI(r['run25_task'])} | {F(r['run50'], False)} | "
                 + " | ".join(f"{F(r.get(f'd_{rn}_run25'))} {CI(r.get(f'd_{rn}_run25_task'))}"
                              for rn in ("stac_single", "actprobe", "actprobe_seedmean", "safe_lstm", "safe_mlp"))
                 + (f" | {F(ff.get('primary'))} {CI(ff.get('primary_task_ci'))} {CI(ff.get('primary_scene_ci'))} | "
                    f"{F(fc.get('primary'))} {CI(fc.get('primary_task_ci'))} {CI(fc.get('primary_scene_ci'))} | "
                    f"{r['charge_points']:.0f} | {('%.1f' % be) if be else '–'} |" if ff else " | – | – | – | – |"))
    L += ["", "References on the episode sets (levels at q = 0 / .25 / .50):", "",
          "| set (rows) | eps | STAC-Single | ActProbe ens | ActProbe seed-mean | SAFE-LSTM ens | SAFE-MLP ens |", "|---|---|---|---|---|---|---|"]
    seen = {}
    for n, r in rows.items():
        seen.setdefault(r["set"], []).append(r["source"])
    done = set()
    for n, r in rows.items():
        if r["set"] in done:
            continue
        done.add(r["set"])
        L.append(f"| {', '.join(sorted(set(seen[r['set']])))} | {r['n_eps']} | " + " | ".join(
            " / ".join(F(r.get(f"{rn}_{t}"), False) for t in ("run0", "run25", "run50"))
            for rn in ("stac_single", "actprobe", "actprobe_seedmean", "safe_lstm", "safe_mlp")) + " |")
    L += ["", "Frontier against the other references (primary, [task] [scene]), free / charged:", "",
          "| row | vs SAFE-LSTM ens free | charged | vs STAC free | charged | vs gate + timer free | break-even x vs STAC |", "|---|---|---|---|---|---|---|"]
    for n, r in rows.items():
        if "fr_free_vs_actprobe" not in r:
            continue
        c = []
        for rn in ("safe_lstm", "stac_single"):
            for k in ("free", "charged"):
                f_ = r.get(f"fr_{k}_vs_{rn}", {})
                c.append(f"{F(f_.get('primary'))} {CI(f_.get('primary_task_ci'))} {CI(f_.get('primary_scene_ci'))}")
        g = r.get("fr_free_vs_gate_timer", {})
        be = r.get("breakeven_vs_stac_single")
        L.append(f"| {n} | " + " | ".join(c) + f" | {F(g.get('primary'))} {CI(g.get('primary_task_ci'))} | {('%.1f' % be) if be else '–'} |")
    rg = R["registered"]
    L += ["", "## DR-R1 laid out as numbers (twin error 3 mm)", "",
          "Conditions: (1) q = .25 same-task AUROC minus retrained ActProbe > 0 with task-level interval excluding zero; (2) the "
          "same against SAFE-LSTM; (3) frontier against gate + timer + ActProbe alarm with rehearsal CHARGED at simulator real "
          "time > 0 with an interval excluding zero. Main reference = seed ensemble; seed mean in brackets.", "",
          "| row | * | (1) value [task] | lower bound > 0 | (2) value [task] | lower bound > 0 | (3) value [task] [scene] | task lower > 0 | scene lower > 0 | seed-mean refs (1) / (2) / (3) |",
          "|" + "---|" * 10]
    for e in rg["dr_r1"]:
        a, s, f_ = e["run25_minus_actprobe"], e["run25_minus_safe_lstm"], e["frontier_charged_vs_actprobe"]
        am, sm, fm = e["run25_minus_actprobe_seedmean"], e["run25_minus_safe_lstm_seedmean"], e["frontier_charged_vs_actprobe_seedmean"]
        L.append(f"| {e['row']} | {'*' if e['primary'] else ''}{'(i)' if e['primary'] and e['inherited'] else ''} | {F(a['value'])} {CI(a['task_ci'])} | "
                 f"{a['task_ci'][0] > 0} | {F(s['value'])} {CI(s['task_ci'])} | {s['task_ci'][0] > 0} | "
                 f"{F(f_['value'])} {CI(f_['task_ci'])} {CI(f_['scene_ci'])} | {f_['task_ci_excludes_zero']} | {f_['scene_ci_excludes_zero']} | "
                 f"{F(am['value'])} {CI(am['task_ci'])} / {F(sm['value'])} {CI(sm['task_ci'])} / {F(fm['value'])} {CI(fm['task_ci'])} |")
    L += ["", "## Q46 parts (a)-(f) as numbers", "",
          "| part | row | * | quantity | value | [task] | [scene] | registered range | inside |", "|" + "---|" * 9]
    for e in rg["q46"]:
        extra = ""
        if e["part"] == "(f)":
            extra = f"; 3 mm gain {F(e['three_mm'])}, half of it {F(e['threshold'])}{'; same episodes' if e['same_episodes'] else '; each row on its own episodes (development convention)'}"
        if e["part"] == "(c)":
            extra = f"; m = 3 {F(e['m3'], False)}, m = 1 {F(e['m1'], False)}"
        if e["part"] in ("(a)", "(b)"):
            extra = f"; seed-mean reference {F(e.get('seedmean_value'))}"
        L.append(f"| {e['part']} | {e['row']} | {'*' if e['primary'] else ''} | {e['what']}{extra} | {F(e['value'], e['part'] != '(d)')} | "
                 f"{CI(e.get('task_ci') or e.get('geo_task_ci'))} | {CI(e.get('scene_ci'))} | {e['range']} | "
                 f"{'inside' if e['inside'] else 'outside' if e['inside'] is not None else '–'} |")
    L += ["", "## Development vs locked scenes (frozen rows; development = cross-fitted, rim_dev.md)", "",
          "| row | dev eps / scenes | locked eps / scenes | q = 0 dev / locked | q = .25 dev / locked | d STAC q .25 dev / locked | "
          "frontier free vs STAC dev / locked | charged vs STAC dev / locked | far sd dev / locked |", "|" + "---|" * 9]
    for n, r in rows.items():
        d = dev.get(n)
        if not d:
            continue
        ff, fc = r.get("fr_free_vs_stac_single", {}), r.get("fr_charged_vs_stac_single", {})
        L.append(f"| {n} | {d['n_eps']} / {d['n_scenes']} | {r['n_eps']} / {r['n_scenes']} | {F(d['run0'], False)} / {F(r['run0'], False)} | "
                 f"{F(d['run25'], False)} / {F(r['run25'], False)} | {F(d['d_run25'])} / {F(r.get('d_stac_single_run25'))} | "
                 f"{F(d['fr_free']['primary'])} / {F(ff.get('primary'))} | {F(d['fr_charged']['primary'])} / {F(fc.get('primary'))} | "
                 f"{F(d['far_sd'], False)} / {F(r['far_sd'], False)} |")
    L += ["", "Rows evaluated on locked scenes with the parameters of another frozen row: disp_3mm_m3 (3 mm m = 2 row), "
          "disp_3mm_m1_on_m3set (3 mm m = 1 row), disp_10mm_valid (10 mm subset row), geometry_pre_on_3mmset (geometry row)."]
    L += ["", "## Episode sets, units, unseen-locked tasks", ""]
    m = R["meta"]
    L.append(f"- unseen-locked tasks (no development episode; pooled task rate): {m['unseen_locked_tasks']}")
    for k, v in m["sets"].items():
        L.append(f"- {k}: first source {v['first']}, {v['n']} episodes, units {v['names']}, bootstrap seed {v['seed']}")
    big = []
    for p in sorted(OUT.rglob("*")):
        if p.is_file() and p.stat().st_size > 5_000_000:
            big.append(f"- {p.relative_to(RUN)}: {p.stat().st_size} bytes, md5 {hashlib.md5(p.read_bytes()).hexdigest()} (not committed: over 5 MB)")
    L += ["", "## Files", "", f"- RESULT.json md5 {hashlib.md5((OUT / 'RESULT.json').read_bytes()).hexdigest()}"] + (big or ["- no file over 5 MB"])
    sys.stdout.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
