#!/usr/bin/env python3
"""Number ledger, part B, of the four-question report: every number of docs/研究報告整理.md sections 三.3 (RQ3),
三.4 (RQ4), 四 and appendix A, and the gated-fusion numbers of the team's handoff (section 4), traced to a result
table, rounded once from the unrounded value, compared with the draft and mapped to a macro.

    python3 -B complementarity/scripts/rqb_ledger.py           # write docs/experiments/15_four_questions/ledger_B.csv
    python3 -B complementarity/scripts/rqb_ledger.py --check   # file on disk equals what is written now

The draft values below are copied from the draft as written (with their sign as the draft means it); unrounded
values are read from the source tables here, rounded values from the macro files (docs/report/*_numbers.tex, incl.
qb_numbers.tex written by rqb_report_numbers.py). A row matches when every draft number equals the macro text.
Python standard library only; deterministic.
"""
import csv
import io
import json
import math
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v3_report_numbers as base  # noqa: E402
import v4_report_numbers as v4  # noqa: E402

REPO = base.REPO
OUT = "docs/experiments/15_four_questions/ledger_B.csv"
COLS = ["row", "draft_section", "draft_text", "quantity", "draft_value", "source_file", "source_key", "unrounded",
        "rounded", "match", "macro_id", "macro_file", "status", "population", "qualifier", "note"]

PROG = "audit/results/final_1223_v3/progress/progress_table.csv"
MAINT = "audit/results/final_1223_v3/main_table.csv"
GFM = "complementarity/results/gated_fusion/metrics.csv"
GFC = "complementarity/results/gated_fusion/contrasts.csv"
GFF = "complementarity/results/gated_fusion/fits.csv"
GFS = "complementarity/results/gated_fusion/selected.csv"
PROBE = "complementarity/results/04_controls/probe_auroc.csv"
LABSUM = "complementarity/results/04_controls/label_summary.json"
A7 = "complementarity/results/03_rq3_vision/auroc_main.csv"
SWAP = "complementarity/results/03_rq3_vision/swap_main_lstm_M7.csv"
SWAPREP = "complementarity/results/03_rq3_vision/swap_main_lstm_M7_repeats.csv"
INV = "complementarity/results/08_second_policy/inventory.json"

# ------------------------------------------------------------------ statuses, populations, qualifiers
S_PG = "post hoc, descriptive (not pre-specified; proposed after the v3 results were seen)"
S_N = "exploratory, fixed in the phase-2 addendum before its number"
S_SWAP = "pre-registered secondary of phase 1 (auxiliary)"
S_LIFTI = "phase-1 positive control (gate pre-registered on the pooled value; stratified value reported with it)"
S_LIFTP = "exploratory, added after the independent review of the positive control (post hoc)"
S_SEVEN = "phase-1 level (pre-registered study; secondary level, no reading of its own)"
S_P5 = "descriptive count of the second-policy data (exploratory follow-up)"
S_GF = "exploratory supplement added after the freeze (PLAN_GATED_FUSION.md, run gf25_v1)"
S_DEF = "design definition (fixed before the numbers)"

P_ALL25 = "SmolVLA, 250 steps (c = 25): 815 same-scene pairs, 151 scenes, 10 tasks"
P_NEAR = "SmolVLA, 250 steps: NEAR = 408 same-scene pairs, 110 scenes, 10 tasks (g_path <= median)"
P_ALL13 = "SmolVLA, 130 steps (c = 13): 1,190 same-scene pairs, 188 scenes, 10 tasks"
P_LIFT = ("71,570 rendered calls (SmolVLA rollouts); stratified AUROC uses 155 of 250 (task, call) strata, "
          "43,704 calls; scene-grouped five folds")
P_P26 = "pi0.5, 130 steps (c' = 26): 158 same-scene pairs, 79 scenes, 10 tasks"
P_P50 = "pi0.5, 250 steps (c' = 50): 127 same-scene pairs, 69 scenes, 9 tasks"
P_GF = "SmolVLA, 250 steps: 815 same-scene pairs, 151 scenes, 10 tasks; mean of 3 seeds"

Q_PG = ("main.tex Sec. 'Stage 2' (progress paragraph): 'The analyses of this paragraph are not pre-specified and only "
        "descriptive'; 'We computed no interval for these differences'; 'NEAR keeps 408 of 815 pairs and changes the "
        "task mix'; 'Moving little is often the failure itself, so matching on motion also removes part of the real "
        "failure signal. These numbers are therefore a lead, not proof'. progress.md: the median threshold is fixed "
        "once, so intervals describe the fixed subset")
Q_N = ("main.tex App. 'Vision beyond actions': fixed in a dated addendum after the phase-1 results, before its own "
       "numbers; 'same rollouts, so not an independent validation'; wording rule 'cannot be distinguished from zero'; "
       "main.tex 'Reading': 'no monitor with image features was established above the no-vision monitor M4 within a "
       "scene'")
Q_NEARM = Q_PG + "; main.tex: 'M7 - M4 on NEAR is ... which cannot be distinguished from zero'"
Q_LIFT = ("main.tex App. 'Continued vision': 'A linear probe on the image features detects that a tracked object is "
          "lifted by 2 cm at 99.5 (gate: 80) and at 96.4 within strata of equal task and call index ... A non-linear "
          "probe on proprioception alone, however, reaches 95.7 within strata (exploratory), so for this property "
          "image and proprioception are largely redundant (image +0.7 [+0.2, +1.2])'. The label counts tipped or "
          "high-placed objects as lifted (positive_control.md); a probe result, not a failure prediction")
Q_SWAP = ("main.tex: 'M7 demonstrably uses the current images at mid-episode only' (first quarter N-G-swap-13 = -2.1 "
          "[-5.3, +1.2]); RQ3 answer: 'sensitivity to images is not the same as predictive gain from images ... the "
          "swap cannot yet separate outcome cues from cross-modal mismatch'; 03_rq3/results.md: the 20 repeats share "
          "models and pairs (not independent evidence); the swap makes unnatural action-image combinations")
Q_P5 = ("main.tex App. 'Vision beyond actions': monitors retrained on pi0.5's own rollouts, cutoffs aligned by "
        "environment steps; 'With intervals much wider than SmolVLA's, \"replicates\" means only that no contradiction "
        "was seen'; label controls only at 130 steps (c' = 26); no transfer of a detector to a new policy was tested")
Q_GF = ("main.tex App. 'Gated fusion', 'What can and cannot be said': C1 above zero only says that, under this gate "
        "model, updating the image helps more than repeating the first image; it does not show the gated monitor "
        "with images above the one without (C2 cannot be distinguished from zero); permuted C1 = +4.5 [-0.3, +9.3] "
        "belongs next to C1 and nothing is subtracted; one permutation set, one cutoff, one policy; never 'gating is "
        "better than ...'")
Q_SEVEN = ("only M7 - M6 at c = 13 is primary ('gain is limited (below delta)', for the pre-registered LSTM in the "
           "first quarter only); 03_rq3/results.md: image LSTMs stop improving after 1-2 epochs; the draft's own "
           "note 'individual ranks do not establish differences' must stay")


def tables():
    t = {}
    for rel in (PROG, MAINT, GFM, GFC, GFF, GFS, PROBE, A7, SWAP, SWAPREP):
        t[rel] = base.read_csv(rel)
    return t


def pick(rows, **kv):
    rs = [r for r in rows if all(r[k] == v for k, v in kv.items())]
    assert len(rs) == 1, (kv, len(rs))
    return rs[0]


def macro_defs():
    defs, where = {}, {}
    for p in sorted((REPO / "docs/report").glob("*_numbers.tex")):
        rel = str(p.relative_to(REPO))
        for k, v in v4.defined(p.read_text(encoding="utf-8")).items():
            defs[k] = v
            where.setdefault(k[0], rel)
    return defs, where


def clean(t: str) -> str:
    return t.replace("$", "").replace("{,}", ",")


def num(t: str) -> float:
    return float(clean(t).replace(",", ""))


def specs(T):
    """One dict per number (a value with its interval is one row)."""
    S = []

    def add(sec, text, qty, draft, dvals, mid, flds, src, key, unr, status, pop, qual, note=""):
        S.append(dict(sec=sec, text=text, qty=qty, draft=draft, dvals=dvals, mid=mid, flds=flds, src=src, key=key,
                      unr=unr, status=status, pop=pop, qual=qual, note=note))

    def prog(pid, cols=("value", "lo95", "hi95")):
        r = pick(T[PROG], id=pid)
        return "; ".join(r[c] for c in cols)

    def mt(pid, cols=("value", "lo95", "hi95")):
        r = pick(T[MAINT], id=pid)
        return "; ".join(r[c] for c in cols)

    s3 = "三.3 RQ3"
    add(s3, "815 對中留下", "same-scene pairs at mid-episode (c = 25)", "815", [815], "PG-b-c25-ALL-NPAIRS", "v",
        PROG, "id=PG-b-c25-ALL-NPAIRS; value", prog("PG-b-c25-ALL-NPAIRS", ("value",)), S_PG, P_ALL25, Q_PG)
    add(s3, "110 個場景的 408 對", "scenes of the NEAR pairs", "110", [110], "PG-b-c25-NEAR-NSCENES", "v", PROG,
        "id=PG-b-c25-NEAR-NSCENES; value", prog("PG-b-c25-NEAR-NSCENES", ("value",)), S_PG, P_NEAR, Q_PG)
    add(s3, "110 個場景的 408 對", "NEAR pairs", "408", [408], "PG-b-c25-NEAR-NPAIRS", "v", PROG,
        "id=PG-b-c25-NEAR-NPAIRS; value", prog("PG-b-c25-NEAR-NPAIRS", ("value",)), S_PG, P_NEAR, Q_PG)
    for pid, txt, q, dv in (
            ("PG-b-c25-MOTION-ALL", "總路程越短風險越高｜全部 815 對 71.3", "minus path length, all pairs", [71.3]),
            ("PG-b-c25-MOTION-NEAR", "總路程…｜408 對 53.7（47.3 至 60.5）", "minus path length, NEAR",
             [53.7, 47.3, 60.5]),
            ("PG-b-c25-MOTIONL5-ALL", "最近五個規劃間隔…｜815 對 73.4", "minus last-five motion, all pairs", [73.4]),
            ("PG-b-c25-MOTIONL5-NEAR", "最近五個規劃間隔…｜408 對 64.7（58.6 至 71.1）", "minus last-five motion, NEAR",
             [64.7, 58.6, 71.1]),
            ("PG-b-c25-ACTPROBE-ALL", "ActProbe｜815 對 74.0", "ActProbe, all pairs", [74.0]),
            ("PG-b-c25-ACTPROBE-NEAR", "ActProbe｜408 對 59.1（54.7 至 63.6）", "ActProbe, NEAR", [59.1, 54.7, 63.6]),
            ("PG-b-c25-SAFE-ALL", "SAFE-LSTM｜815 對 69.4", "SAFE-LSTM, all pairs", [69.4]),
            ("PG-b-c25-SAFE-NEAR", "SAFE-LSTM｜408 對 58.5（53.6 至 63.7）", "SAFE-LSTM, NEAR", [58.5, 53.6, 63.7])):
        draft = " ".join(str(x) for x in dv[:1]) + (f" [{dv[1]}, {dv[2]}]" if len(dv) == 3 else "")
        add(s3, txt, "same-scene AUROC (x100), c = 25: " + q, draft, dv, pid, "vci" if len(dv) == 3 else "v", PROG,
            f"id={pid}; value, lo95, hi95", prog(pid), S_PG, P_NEAR if "NEAR" in pid else P_ALL25, Q_PG,
            "draft gives no interval for the 815-pair column; the macro has one (\\Vci)" if len(dv) == 1 else "")
    add(s3, "ActProbe 降低 14.9 分（95% 信賴區間為下降 11.5 至 18.4 分）", "ActProbe AUROC on NEAR minus on all pairs "
        "(per resample)", "下降 14.9（下降 11.5 至 18.4）", [-14.9, -18.4, -11.5], "PG-b-c25-ACTPROBE-NEARmALL", "vci",
        PROG, "id=PG-b-c25-ACTPROBE-NEARmALL; value, lo95, hi95", prog("PG-b-c25-ACTPROBE-NEARmALL"), S_PG, P_NEAR,
        Q_PG, "the draft writes a drop; the macro prints the signed value -14.9 [-18.4, -11.5]")
    add(s3, "但只看最近五個規劃間隔的移動量，也能得到 64.7 分", "minus last-five motion, NEAR (repeat of the table)",
        "64.7", [64.7], "PG-b-c25-MOTIONL5-NEAR", "v", PROG, "id=PG-b-c25-MOTIONL5-NEAR; value",
        prog("PG-b-c25-MOTIONL5-NEAR", ("value",)), S_PG, P_NEAR, Q_PG,
        "no interval was computed for last-five motion minus ActProbe on NEAR; do not write that it is higher")
    add(s3, "保留差距最小的一半", "NEAR rule: g_path <= median(g_path) over the 815 pairs", "一半 (median)", None, "",
        "", PROG, "id=PG-b-c25-NEAR-NPAIRS; quantity", pick(T[PROG], id="PG-b-c25-NEAR-NPAIRS")["quantity"], S_DEF,
        P_NEAR, Q_PG, "definition; 408 of 815 because of ties at the median; no macro needed")
    add(s3, "最近五個規劃間隔", "m_last5 = sum of the last five call intervals of end-effector motion", "5", None, "",
        "", "docs/experiments/10_final_v3/progress.md", "共用定義（第 10.2 節） m_last5", "5 (definition)", S_DEF,
        P_ALL25, "", "definition; summary only (no table column); typed as a word in main.tex ('last five call "
                     "intervals')")
    add(s3, "例如兩次都移動了 40 公分", "illustrative path length", "40 cm", None, "", "", "", "", "", "", "", "",
        "untraced: a made-up example, no table holds it; drop it or mark it explicitly as a hypothetical example")

    s4 = "三.4 RQ4"
    add(s4, "我們從七種輸入組合中選出", "number of input groups", "7", [7], "QB-SEVEN-NGROUPS", "v", A7,
        "probe=lstm; distinct group", "7", S_SEVEN, P_ALL13, Q_SEVEN)
    for pid, txt, dv, pop in (
            ("N-A-13-wi-M4", "前期｜M4 58.8", [58.8], P_ALL13), ("N-A-13-wi-M7", "前期｜M7 57.1", [57.1], P_ALL13),
            ("N-A-13-wi-M7mM4", "前期｜−1.7（−5.4 至 +2.1）", [-1.7, -5.4, 2.1], P_ALL13),
            ("N-A-25-wi-M4", "中段｜M4 69.6", [69.6], P_ALL25), ("N-A-25-wi-M7", "中段｜M7 66.4", [66.4], P_ALL25),
            ("N-A-25-wi-M7mM4", "中段｜−3.1（−7.7 至 +1.3）", [-3.1, -7.7, 1.3], P_ALL25)):
        draft = str(dv[0]) + (f" [{dv[1]}, {dv[2]}]" if len(dv) == 3 else "")
        add(s4, txt, ("difference M7 - M4" if "mM4" in pid else "same-scene AUROC (x100)") + f", {pid}", draft, dv,
            pid, "vci" if len(dv) == 3 else "v", MAINT, f"id={pid}; value, lo95, hi95", mt(pid), S_N, pop, Q_N,
            "reading: cannot be distinguished from zero" if "mM4" in pid else "")
    for pid, txt, dv in (("PG-b-c25-M4-NEAR", "中段，限總路程相近的 408 對｜M4 56.5", [56.5]),
                         ("PG-b-c25-M7-NEAR", "中段，限總路程相近的 408 對｜M7 54.0", [54.0]),
                         ("PG-b-c25-NEAR-M7mM4", "中段，限總路程相近的 408 對｜−2.5（−9.6 至 +4.2）", [-2.5, -9.6, 4.2])):
        draft = str(dv[0]) + (f" [{dv[1]}, {dv[2]}]" if len(dv) == 3 else "")
        add(s4, txt, ("difference M7 - M4" if "mM4" in pid else "same-scene AUROC (x100)") + ", NEAR", draft, dv, pid,
            "vci" if len(dv) == 3 else "v", PROG, f"id={pid}; value, lo95, hi95", prog(pid), S_PG, P_NEAR, Q_NEARM,
            "status differs from the two rows above it in the same draft table (post hoc, descriptive); M7 on NEAR "
            "cannot be distinguished from chance (54.0 [48.1, 59.9])")
    ls = json.loads((REPO / LABSUM).read_text(encoding="utf-8"))
    add(s4, "比靜止時高出 2 公分以上", "lift threshold", "2 cm", [2], "QB-LIFT-CM", "v", LABSUM,
        "definition.lift_m (m)", repr(ls["definition"]["lift_m"]), S_LIFTI, P_LIFT, Q_LIFT,
        "label: at least one tracked object >= z_rest + 2 cm (includes distractors, tipped or high-placed objects)")
    for pid, row, txt, dv, st in (
            ("QB-LIFT-IMG-STRAT", "image", "外部相機與手腕相機的影像特徵 96.4（95.6 至 97.0）", [96.4, 95.6, 97.0], S_LIFTI),
            ("QB-LIFT-PROPTC-STRAT", "proprio_tc_hgb", "手臂狀態、任務與時間 95.7（94.8 至 96.5）", [95.7, 94.8, 96.5],
             S_LIFTP)):
        r = pick(T[PROBE], row=row, kind="within (task, call) strata")
        add(s4, txt, "object-lift AUROC (x100) within (task, call) strata, " + row, f"{dv[0]} [{dv[1]}, {dv[2]}]", dv,
            pid, "vci", PROBE, f"row={row}; kind=within (task, call) strata; auroc, lo95, hi95",
            f"{r['auroc']}; {r['lo95']}; {r['hi95']}", st, P_LIFT, Q_LIFT,
            "linear probe" if row == "image" else "HistGradientBoosting on call_state + task id + call index; a "
                                                  "different classifier type")
    sw = pick(T[SWAP], c="25")
    rep = [r for r in T[SWAPREP] if r["c"] == "25"]
    add(s4, "隨機替換 20 次後", "visual swap repeats", "20", [20], "QB-SWAP-NREPEATS", "v", SWAP, "c=25; n_repeats",
        sw["n_repeats"], S_SWAP, P_ALL25, Q_SWAP)
    add(s4, "中段 AUROC 從 66.4", "M7 original same-scene AUROC at c = 25", "66.4", [66.4], "N-A-25-wi-M7", "v", SWAP,
        "c=25; auroc_original", sw["auroc_original"], S_SWAP, P_ALL25, Q_SWAP,
        "same value as the M7 level of the M4/M7 table (N-A-25-wi-M7)")
    msw = math.fsum(float(r["auroc_swapped"]) for r in rep) / len(rep)
    add(s4, "降至平均 54.6 分", "M7 AUROC after the swap, mean of 20 repeats", "54.6", [54.6], "QB-SWAP-C25-SWAPPED",
        "v", SWAPREP, "c=25; mean of auroc_swapped", repr(msw), S_SWAP, P_ALL25, Q_SWAP,
        "level derived as the mean of the 20 stored swapped AUROCs (= auroc_original + delta_point)")
    add(s4, "下降 11.8 分（95% 信賴區間為下降 7.3 至 16.3 分）", "swap effect, swapped minus original",
        "下降 11.8（下降 7.3 至 16.3）", [-11.8, -16.3, -7.3], "N-G-swap-25", "vci", MAINT,
        "id=N-G-swap-25; value, lo95, hi95", mt("N-G-swap-25"), S_SWAP, P_ALL25, Q_SWAP,
        "the draft writes a drop; the macro prints -11.8 [-16.3, -7.3]")
    inv = json.loads((REPO / INV).read_text(encoding="utf-8"))
    for pid, txt, dv, key, val in (
            ("QB-PI05-NSCENES", "在相同的 500 個場景", [500], "episodes.n_scenes", inv["episodes"]["n_scenes"]),
            ("QB-PI05-NREP", "各執行 3 次", [3], "episodes.replicates_per_scene", "3: 500 scenes"),
            ("QB-PI05-NEPISODES", "共 1,500 次", [1500], "episodes.n", inv["episodes"]["n"]),
            ("QB-PI05-REPLAN", "π₀.₅ 每 5 步就規劃一次動作", [5], "per_episode_checks.replan",
             inv["per_episode_checks"]["replan"])):
        add(s4, txt, "pi0.5 rollout count / design", str(dv[0]), dv, pid, "v", INV, key, str(val), S_P5,
            "pi0.5 rollouts on the 500 SmolVLA scenes", Q_P5)
    for pid, fld, txt, dv, pop in (("N-A-13-wi-M7mM4", "np", "SmolVLA 前期配對數 1,190", [1190], P_ALL13),
                                   ("N-A-25-wi-M7mM4", "np", "SmolVLA 中段配對數 815", [815], P_ALL25),
                                   ("N-F-26-M7mM4", "np", "π₀.₅ 前期配對數 158", [158], P_P26),
                                   ("N-F-50-M7mM4", "np", "π₀.₅ 中段配對數 127", [127], P_P50)):
        add(s4, txt, "same-scene pairs", str(dv[0]), dv, pid, fld, MAINT, f"id={pid}; n_pairs",
            pick(T[MAINT], id=pid)["n_pairs"], S_N, pop, Q_P5 if "-F-" in pid else Q_N, "print with \\Vnp")
    for pid, txt, dv, pop in (
            ("N-A-13-wi-M7mM4", "SmolVLA 第 130 步 −1.7（−5.4 至 +2.1）", [-1.7, -5.4, 2.1], P_ALL13),
            ("N-A-25-wi-M7mM4", "SmolVLA 第 250 步 −3.1（−7.7 至 +1.3）", [-3.1, -7.7, 1.3], P_ALL25),
            ("N-F-26-M7mM4", "π₀.₅ 第 130 步 +3.6（−4.8 至 +12.0）", [3.6, -4.8, 12.0], P_P26),
            ("N-F-50-M7mM4", "π₀.₅ 第 250 步 −11.0（−19.2 至 −2.3）", [-11.0, -19.2, -2.3], P_P50)):
        rd = pick(T[MAINT], id=pid)["note"]
        add(s4, txt, "M7 - M4 (total vision), second-policy table", f"{dv[0]:+} [{dv[1]:+}, {dv[2]:+}]", dv, pid,
            "vci", MAINT, f"id={pid}; value, lo95, hi95", mt(pid), S_N, pop, Q_P5 if "-F-" in pid else Q_N,
            rd.replace("official reading: ", "reading: "))
    for pid, txt, dv in (("N-F-26-M7mM4", "第 130 步", [130]), ("N-F-50-M7mM4", "第 250 步", [250])):
        add(s4, txt, "cutoff in environment steps", str(dv[0]), None, "", "", MAINT,
            f"id={pid}; cutoff_env_steps", pick(T[MAINT], id=pid)["cutoff_env_steps"], S_DEF,
            P_P26 if "26" in pid else P_P50, "", "design constant; typed as prose in main.tex ('at 130 steps', "
                                                 "'at 250 steps'); matches the table")

    sa = "附錄 A"
    for g in ("M1", "M2", "M3", "M4", "M5", "M6", "M7"):
        for c, dv in zip(("13", "25"), {"M1": (58.5, 72.7), "M2": (56.8, 68.7), "M3": (53.8, 66.2),
                                        "M4": (58.8, 69.6), "M5": (55.9, 67.3), "M6": (58.9, 63.1),
                                        "M7": (57.1, 66.4)}[g]):
            r = pick([x for x in T[A7] if x["probe"] == "lstm"], group=g, c=c)
            mid = f"N-A-{c}-wi-{g}" if g in ("M4", "M6", "M7") else f"QB-SEVEN-{g}-C{c}"
            add(sa, f"{g}｜{'前期' if c == '13' else '中段'} AUROC {dv}", f"same-scene AUROC (x100) of {g}, c = {c}",
                str(dv), [dv], mid, "v", A7, f"probe=lstm; group={g}; c={c}; point", r["point"], S_SEVEN,
                P_ALL13 if c == "13" else P_ALL25, Q_SEVEN,
                "existing macro (same value from official_table.csv)" if g in ("M4", "M6", "M7") else "")
    add(sa, "表中的分數是三次訓練的平均", "training seeds per level", "3", [3], "QB-SEVEN-NSEEDS", "v", A7,
        "probe=lstm; n_seeds", "3", S_SEVEN, "", Q_SEVEN)

    sg = "交接檔 §4 GF"
    for g, dv in (("GF4", 71.9), ("GF6", 63.8), ("GF7", 68.6)):
        r = pick(T[GFM], source="gf", labels="true", group=g)
        add(sg, f"{g} {dv}", f"same-scene AUROC (x100) of {g}, true labels, c = 25", str(dv), [dv], f"GF-TRUE-{g}",
            "v", GFM, f"source=gf; labels=true; group={g}; estimate", r["estimate"], S_GF, P_GF, Q_GF,
            "levels get no reading of their own")
    for cid, lab, mid, txt, dv in (("C1", "true", "GF-C1-TRUE", "更新畫面相對重複起點 +4.8 [0.4, 8.7]", [4.8, 0.4, 8.7]),
                                   ("C2", "true", "GF-C2-TRUE", "相對無影像 −3.3 [−7.3, 0.6]", [-3.3, -7.3, 0.6]),
                                   ("C1", "perm", "GF-C1-PERM", "單組打亂標籤時前者仍有 +4.5 [−0.3, 9.3]",
                                    [4.5, -0.3, 9.3])):
        r = pick(T[GFC], id=cid, labels=lab)
        add(sg, txt, f"{r['contrast']} ({r['role']}), {lab} labels", f"{dv[0]:+} [{dv[1]:+}, {dv[2]:+}]", dv, mid,
            "vci", GFC, f"id={cid}; labels={lab}; estimate, ci_lo, ci_hi",
            f"{r['estimate']}; {r['ci_lo']}; {r['ci_hi']}", S_GF + ("" if lab == "true" else "; control row"),
            P_GF, Q_GF, {"C1true": "reading: above zero; never without GF-C2-TRUE and GF-C1-PERM",
                         "C2true": "reading: cannot be distinguished from zero",
                         "C1perm": "control, no reading; never subtracted from the true-label value"}[cid + lab])
    sel = [r for r in T[GFS] if r["labels"] == "true"]
    fits = [r for r in T[GFF] if r["labels"] == "true"]
    for g, b, e in (("GF4", 8, 18), ("GF6", 2, 12), ("GF7", 3, 13)):
        rs = [r for r in sel if r["group"] == g]
        add(sg, f"median best epoch {b} (counted from 1), {g}", "median best epoch + 1 over the 15 selected "
            "true-label models", str(b), [b], f"QB-GF-SEL-{g}-BESTEP1-MED", "v", GFS,
            f"labels=true; group={g}; median(best_epoch) + 1",
            str(sorted(int(r["best_epoch"]) for r in rs)), S_GF, "15 selected models (5 folds x 3 seeds)", Q_GF,
            "refers to the 45 selected models, not to all 180 true-label fits (over the 60 fits of "
            f"{g}: {statistics.median(int(r['best_epoch']) + 1 for r in fits if r['group'] == g):g}, "
            f"QB-GF-TRUE-{g}-BESTEP1-MED)")
        add(sg, f"median epochs run {e}, {g}", "median epochs_run over the 15 selected true-label models", str(e), [e],
            f"QB-GF-SEL-{g}-EPRUN-MED", "v", GFS, f"labels=true; group={g}; median(epochs_run)",
            str(sorted(int(r["epochs_run"]) for r in rs)), S_GF, "15 selected models (5 folds x 3 seeds)", Q_GF,
            f"selected models; over the 60 true-label fits of {g}: "
            f"{statistics.median(int(r['epochs_run']) for r in fits if r['group'] == g):g} (QB-GF-TRUE-{g}-EPRUN-MED)")
    add(sg, "all true-label fits stopped early", "true-label fits stopped by patience 10 before 100 epochs",
        "all (180)", [180], "QB-GF-TRUE-NSTOPPED", "v", GFF,
        "labels=true; epochs_run == best_epoch + 11 and < 100",
        f"{sum(1 for r in fits if int(r['epochs_run']) == int(r['best_epoch']) + 11)} of {len(fits)}; max epochs_run "
        f"{max(int(r['epochs_run']) for r in fits)}", S_GF, "180 true-label fits (3 groups x 5 folds x 3 seeds x 4 "
                                                            "settings)", Q_GF,
        "holds for all 180 true-label fits, hence also for the 45 selected; print with \\V{QB-GF-TRUE-NSTOPPED} of "
        "\\V{QB-GF-TRUE-NFITS}")
    return S


def build() -> str:
    T = tables()
    defs, where = macro_defs()
    rows = []
    for k, s in enumerate(specs(T), 1):
        rounded, match = "", ""
        if s["mid"]:
            fl = {"v": ["v"], "vci": ["v", "lo", "hi"], "np": ["np"]}[s["flds"]]
            txt = [defs[(s["mid"], f)] for f in fl]
            rounded = clean(txt[0]) + (f" [{clean(txt[1])}, {clean(txt[2])}]" if len(txt) == 3 else "")
            if s["dvals"] is None:
                match = "match (definition)"
            else:
                got = [num(t) for t in txt]
                assert len(got) == len(s["dvals"]), (s["mid"], got, s["dvals"])
                match = "match" if all(a == b for a, b in zip(got, s["dvals"])) else "differs"
        elif s["src"]:
            match = "match (definition, no macro)"
        else:
            match = "untraced"
        rows.append(dict(row=f"B{k:02d}", draft_section=s["sec"], draft_text=s["text"], quantity=s["qty"],
                         draft_value=s["draft"], source_file=s["src"], source_key=s["key"], unrounded=s["unr"],
                         rounded=rounded, match=match, macro_id=s["mid"],
                         macro_file=where.get(s["mid"], "") if s["mid"] else "", status=s["status"],
                         population=s["pop"], qualifier=s["qual"], note=s["note"]))
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def main(argv) -> int:
    txt = build()
    if "--check" in argv:
        assert (REPO / OUT).read_text(encoding="utf-8") == txt, f"{OUT} is stale"
        print(f"--check: {OUT} current")
        return 0
    (REPO / OUT).parent.mkdir(parents=True, exist_ok=True)
    (REPO / OUT).write_text(txt, encoding="utf-8")
    rows = list(csv.DictReader(io.StringIO(txt)))
    cnt = {}
    for r in rows:
        cnt[r["match"]] = cnt.get(r["match"], 0) + 1
    print(f"wrote {OUT}: {len(rows)} rows; {cnt}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
