"""Fig. 16: forward-in-time decisions that combine the scene's earlier attempts with the run-time monitor
(SmolVLA + LIBERO-10, six-seed data, B6 = scripts/rep_decision.py). History = the attempts with noise seeds 0 and 2
of a scene (k = number of them that failed, 0 / 1 / 2); decisions are made for the attempts with seeds 3, 4, 5
(1,500 decision episodes, pooled over the 5 test folds). Per-fold selection, quantities evaluated on the decision
episodes (NOT the charged variant, NOT pooled selection).

(a) Frontier: test successes lost % (x) vs test failing-attempt time saved % (y) of the validation-selected point
    at each budget B in {2.5, 5, 7.5, 10, 15 %}, connected per rule; the 10 % point drawn larger.
      R0  task gate + per-task timer
      R1  STAC-Single alone, one global threshold ("the monitor")
      R2  replicate gate with fixed j (no selection): j = 2 refuse if both earlier attempts failed, j = 1 refuse if
          any failed; two fixed points (budget-independent), rows R2_j2 / R2_j1
      R3  replicate gate (j in {off, 2, 1}), then task gate + STAC-Single OR timer (R1b grid)
      R4  one STAC-Single threshold per history count k, OR timer
      R5  reference, not deployable: R4 with k from the scene's four other replicates (thin dashed)
    Source: results/rep_decision/main.csv, rows mode == perfold, columns eval_lost, eval_saved (x 100), budget.
(b) R1 at B = 10 % split by history count k: failing time saved % and successes stopped (lost) % per k, 95 %
    init-bootstrap intervals; under each group the number of decision episodes and the failure rate n_fail / n_eps.
    Source: results/rep_decision/by_k.csv, rule == R1, budget == 0.1, mode == perfold, group == k; columns
    fail_saved, saved_init_lo/hi, succ_lost, lost_init_lo/hi, n_eps, n_fail.

(c) Like-for-like comparison over ALL FIVE attempts of a scene (review control C2, results/review_controls/
    C2_all_five_attempts.csv, monitor == R1b, rule_3_5 == R3): (i) the monitor R1b (task gate + STAC-Single OR timer)
    on all five attempts vs (ii) R1b on attempts 1-2 and the history rule R3 on attempts 3-5, with the history count
    from the true outcomes of attempts 1-2 (ii-a) or from the observed non-successes (ii-b, deployable); history attempts
    are executed under the monitor and charged. Failing time saved % and successes lost %, 95 % [init] intervals;
    text = paired difference (ii) - (i) with its [init] interval (columns d_saved / d_lost); budgets 10 % and 5 %.
(d) Replicate start gate under displacement (review control C1, results/review_controls/C1_gate.csv, history H2 =
    seeds 2, 3 of the ORIGINAL scene, rule '>= 2 of 2 failed' = both failed): decision episode = the campaign-4 episode
    of the scene displaced by delta (noise seed 0); failures avoided % (count) and successes refused %, 95 % [init];
    dashed = task-only reference (history of a random other scene of the same task, exact expectation; columns
    taskonly_*). Uncharged (history attempts not counted), as in (a).

Every plotted number is read from these csv files and checked against results/rep_decision/summary.md (section (d)
per-fold frontier table and section (b) "R1 STAC-Single, global tau, budget 10%" table, rounded as printed there) and,
for (c) and (d), against sections C2 and C1 of results/review_controls/summary.md; the script stops on any mismatch. Nothing is typed in by hand except labels, colours and the list of budgets/rules.

Inputs : results/rep_decision/{main,by_k}.csv, results/rep_decision/summary.md (checks),
         results/review_controls/{C1_gate,C2_all_five_attempts}.csv, results/review_controls/summary.md (checks)
Outputs: paper/figures/fig16_rep_decision.{pdf,png}, paper/figures/data/fig16_rep_decision_values.csv
Run    : source env.sh && python -B scripts/fig_rep_decision.py
"""
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import fig_common as C

NAME = "fig16_rep_decision"
SRC = C.RUN / "results" / "rep_decision"
MD = (SRC / "summary.md").read_text().splitlines()
BUDGETS = [0.025, 0.05, 0.075, 0.1, 0.15]
B_MARK = 0.1
GREEN = C.DET_COLOR["stac_single"]
GREEN_DARK = "#00573F"       # darker shade of the STAC-Single green: same detector, history-dependent thresholds
GATE = "#E69F00"             # "(3) task gate + timer" colour of Fig. 6 / Fig. 12
REPC = C.INK                 # replicate / pre-execution information
# rule id, legend label, colour, marker, linestyle, line width
LINES = [
    ("R0", "task gate + timer", GATE, "s", "-", 1.2),
    ("R1", "monitor (STAC-Single)", GREEN, "^", (0, (3, 1.6)), 1.2),
    ("R3", "earlier attempts + monitor", GREEN, "o", "-", 1.2),
    ("R4", "threshold per history count", GREEN_DARK, "D", "-", 1.2),
    ("R5", "reference: 4 other rollouts", C.INK2, "v", (0, (4, 2)), 0.7),
]
POINTS = [  # fixed replicate gate (no selection): rule id, annotation
    ("R2_j2", "refuse if both failed"),
    ("R2_j1", "refuse if any failed"),
]
REP_LABEL = "2 earlier attempts: refuse start"
MD_ROW = {"R0": "R0 task gate", "R1": "R1 STAC-Single", "R2_j1": "R2 fixed j = 1", "R2_j2": "R2 fixed j = 2",
          "R3": "R3 replicate gate", "R4": "R4 per-k", "R5": "R5 (reference)"}


def f1(x):
    return f"{100 * x:.1f}"


def md_section(start, stop_prefix):
    i0 = next(i for i, l in enumerate(MD) if l.startswith(start))
    out = []
    for l in MD[i0 + 1:]:
        if l.startswith(stop_prefix):
            break
        out.append(l)
    return out


def check_frontier_md(v):
    """Section (d), per-fold table: 'saved (lost)' per budget, rounded to 0.1."""
    sec = md_section("## (d) Frontier", "†n")
    rows = {}
    for l in sec:
        if l.startswith("| R"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            rows[cells[0]] = [re.match(r"(\d+\.\d) \((\d+\.\d)\)", c).groups() for c in cells[1:]]
    n = 0
    for rid, prefix in MD_ROW.items():
        (lab,) = [k for k in rows if k.startswith(prefix)]
        for b, (s, lo) in zip(BUDGETS, rows[lab]):
            r = v[(v.rule == rid) & np.isclose(v.budget, b)].iloc[0]
            assert (f1(r.saved), f1(r.lost)) == (s, lo), (rid, b, f1(r.saved), f1(r.lost), s, lo)
            n += 1
    print(f"frontier: {n} (rule, budget) points equal summary.md section (d)")


def check_byk_md(bk):
    sec = md_section("### R1 STAC-Single, global tau, budget 10%", "### ")
    pat = re.compile(r"\| k \| (\d) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+\.\d) \[(\d+\.\d), (\d+\.\d)\] \| "
                     r"(\d+\.\d) \[(\d+\.\d), (\d+\.\d)\] \((\d+)\)")
    n = 0
    for l in sec:
        m = pat.match(l)
        if not m:
            continue
        g = m.groups()
        r = bk[bk.value == int(g[0])].iloc[0]
        got = (str(r.n_scenes), str(r.n_eps), str(r.n_fail), str(r.n_succ), f1(r.fail_saved), f1(r.saved_init_lo),
               f1(r.saved_init_hi), f1(r.succ_lost), f1(r.lost_init_lo), f1(r.lost_init_hi), str(r.n_succ_lost))
        assert got == g[1:], (g, got)
        n += 1
    assert n == 3, n
    print("by k: 3 rows equal summary.md section (b)")


RC = C.RUN / "results" / "review_controls"
RC_MD = (RC / "summary.md").read_text()
C2_ROWS = [  # variant, label, marker, filled
    ("(i) monitor on all 5", "monitor on all 5 attempts", "^", True),
    ("(ii-a) R1b on 1-2, R3 on 3-5", "+ history rule on 3-5,\ntrue history", "o", True),
    ("(ii-b) R1b on 1-2, R3 on 3-5", "+ history rule on 3-5,\nobserved history", "o", False),
]
C1_LEVELS = ["0 (re-run)", "0.1 mm", "1 mm", "3 mm", "10 mm"]
C1_TICK = ["0\n(re-run)", "0.1", "1", "3", "10"]


def ci(pt, lo, hi, sign=False):
    f = (lambda x: f"{100 * x:+.1f}") if sign else (lambda x: f"{100 * x:.1f}")
    return f"{f(pt)} [{f(lo)}, {f(hi)}]"


def load_c2():
    d = pd.read_csv(RC / "C2_all_five_attempts.csv")
    sec = RC_MD.split("## C2.", 1)[1].split("\n## ", 1)[0]
    rows = []
    for b in (0.1, 0.05):
        for var, *_ in C2_ROWS:
            r = d[np.isclose(d.budget, b) & (d.monitor == "R1b") & (d.variant == var)]
            assert len(r) == 1, (b, var)
            r = r.iloc[0]
            line = (f"| {int(round(100 * b))} % | R1b | {var} | {ci(r.saved, r.saved_init_lo, r.saved_init_hi)} | "
                    f"{ci(r.lost, r.lost_init_lo, r.lost_init_hi)} |")
            assert line in sec, line
            if var.startswith("(ii"):
                v = var.split(")")[0] + ")"
                dl = (f"| {int(round(100 * b))} % | R1b | {v} | R3 | "
                      f"{ci(r.d_saved, r.d_saved_init_lo, r.d_saved_init_hi, True)} "
                      f"[{100 * r.d_saved_task_lo:+.1f}, {100 * r.d_saved_task_hi:+.1f}] | "
                      f"{ci(r.d_lost, r.d_lost_init_lo, r.d_lost_init_hi, True)} "
                      f"[{100 * r.d_lost_task_lo:+.1f}, {100 * r.d_lost_task_hi:+.1f}] |")
                assert dl in sec, dl
            rows.append(r)
    print("C2: 6 rows (and 4 differences) equal results/review_controls/summary.md section C2")
    return pd.DataFrame(rows)


def load_c1():
    d = pd.read_csv(C.RUN / "results" / "review_controls" / "C1_gate.csv")
    sec = RC_MD.split("## C1.", 1)[1].split("\n## ", 1)[0]
    rows = []
    for lev in C1_LEVELS:
        r = d[(d.history == "H2 (seeds 2, 3)") & (d.decision == lev) & (d.rule == ">= 2 of 2 failed")]
        assert len(r) == 1, lev
        r = r.iloc[0]
        main = (f"| H2 (seeds 2, 3) | {lev} | >= 2 of 2 failed | {int(r.n_succ)} / {int(r.n_fail)} | "
                f"{int(r.refused_succ)} / {int(r.refused_fail)} | "
                f"{ci(r.succ_refused, r.succ_refused_init_lo, r.succ_refused_init_hi)} | "
                f"{ci(r.fail_avoided_count, r.fail_avoided_count_init_lo, r.fail_avoided_count_init_hi)} |")
        assert main in sec, main
        to = (f"| H2 (seeds 2, 3) | {lev} | >= 2 of 2 failed | "
              f"{ci(r.taskonly_succ_refused, r.taskonly_succ_refused_init_lo, r.taskonly_succ_refused_init_hi)} | "
              f"{ci(r.taskonly_fail_avoided_count, r.taskonly_fail_avoided_count_init_lo, r.taskonly_fail_avoided_count_init_hi)} |")
        assert to in sec, to
        rows.append(r)
    print("C1: 5 levels (gate and task-only) equal results/review_controls/summary.md section C1")
    return pd.DataFrame(rows).reset_index(drop=True)


def load():
    m = pd.read_csv(SRC / "main.csv")
    m = m[m["mode"] == "perfold"]
    rows = []
    for rid in [r[0] for r in LINES] + [p[0] for p in POINTS]:
        for b in BUDGETS:
            r = m[(m.rule == rid) & np.isclose(m.budget, b)]
            assert len(r) == 1, (rid, b, len(r))
            r = r.iloc[0]
            assert r.n_folds_feasible == 5, (rid, b, r.n_folds_feasible)
            rows.append(dict(rule=rid, budget=b, lost=r.eval_lost, saved=r.eval_saved,
                             lost_lo=r.eval_lost_init_lo, lost_hi=r.eval_lost_init_hi,
                             saved_lo=r.eval_saved_init_lo, saved_hi=r.eval_saved_init_hi,
                             n_eps=r.test_n_succ + r.test_n_fail, n_fail=r.test_n_fail))
    v = pd.DataFrame(rows)
    for rid, _ in POINTS:  # fixed j: no selection, identical at every budget
        s = v[v.rule == rid]
        assert s.lost.nunique() == 1 and s.saved.nunique() == 1, rid
    bk = pd.read_csv(SRC / "by_k.csv")
    bk = bk[(bk.rule == "R1") & np.isclose(bk.budget, B_MARK) & (bk["mode"] == "perfold") & (bk.group == "k")]
    bk = bk.sort_values("value").reset_index(drop=True)
    assert list(bk.value) == [0, 1, 2], list(bk.value)
    return v, bk


def main():
    C.setup_style()
    v, bk = load()
    check_frontier_md(v)
    check_byk_md(bk)
    c2 = load_c2()
    c1 = load_c1()

    # values file
    out = []
    lab = {r[0]: r[1] for r in LINES}
    lab.update({rid: f"{REP_LABEL} ({a})" for rid, a in POINTS})
    for _, r in v.iterrows():
        if r.rule in dict(POINTS) and not np.isclose(r.budget, B_MARK):
            continue  # fixed points: one row (budget-independent)
        out.append(dict(panel="a", rule=r.rule, label=lab[r.rule],
                        budget=("any" if r.rule in dict(POINTS) else r.budget), history_k="",
                        x_succ_lost_pct=100 * r.lost, y_fail_time_saved_pct=100 * r.saved,
                        lo=np.nan, hi=np.nan, n_eps=int(r.n_eps), n_fail=int(r.n_fail),
                        source="main.csv mode=perfold"))
    for _, r in bk.iterrows():
        for q, col, lo, hi in [("fail_time_saved_pct", "fail_saved", "saved_init_lo", "saved_init_hi"),
                               ("succ_stopped_pct", "succ_lost", "lost_init_lo", "lost_init_hi")]:
            out.append(dict(panel="b", rule="R1", label=q, budget=B_MARK, history_k=int(r.value),
                            x_succ_lost_pct=np.nan, y_fail_time_saved_pct=np.nan, value_pct=100 * r[col],
                            lo=100 * r[lo], hi=100 * r[hi], n_eps=int(r.n_eps), n_fail=int(r.n_fail),
                            fail_rate_pct=100 * r.n_fail / r.n_eps,
                            source="by_k.csv R1 budget=0.1 perfold group=k"))
    for _, r in c2.iterrows():
        for q, pre in [("fail_time_saved_pct", "saved"), ("succ_lost_pct", "lost")]:
            out.append(dict(panel="c", rule=f"R1b / R3 ({r.variant})", label=q, budget=r.budget,
                            value_pct=100 * r[pre], lo=100 * r[f"{pre}_init_lo"], hi=100 * r[f"{pre}_init_hi"],
                            diff_pts=100 * r[f"d_{pre}"] if pd.notna(r[f"d_{pre}"]) else np.nan,
                            diff_lo=100 * r[f"d_{pre}_init_lo"] if pd.notna(r[f"d_{pre}"]) else np.nan,
                            diff_hi=100 * r[f"d_{pre}_init_hi"] if pd.notna(r[f"d_{pre}"]) else np.nan,
                            n_eps=2500, source="review_controls/C2_all_five_attempts.csv monitor=R1b"))
    for _, r in c1.iterrows():
        for q, pre in [("fail_avoided_pct", "fail_avoided_count"), ("succ_refused_pct", "succ_refused")]:
            out.append(dict(panel="d", rule="replicate gate H2, both failed", label=q, budget="", delta=r.decision,
                            value_pct=100 * r[pre], lo=100 * r[f"{pre}_init_lo"], hi=100 * r[f"{pre}_init_hi"],
                            taskonly_pct=100 * r[f"taskonly_{pre}"], taskonly_lo=100 * r[f"taskonly_{pre}_init_lo"],
                            taskonly_hi=100 * r[f"taskonly_{pre}_init_hi"], n_eps=int(r.n_succ + r.n_fail),
                            n_fail=int(r.n_fail), source="review_controls/C1_gate.csv history=H2 rule='>= 2 of 2 failed'"))
    vals = pd.DataFrame(out)
    num = ["x_succ_lost_pct", "y_fail_time_saved_pct", "value_pct", "lo", "hi", "fail_rate_pct", "diff_pts",
           "diff_lo", "diff_hi", "taskonly_pct", "taskonly_lo", "taskonly_hi"]
    vals[num] = vals[num].round(3)
    C.save_values(vals, NAME)

    fig = plt.figure(figsize=(7.0, 6.7))
    gtop = fig.add_gridspec(1, 2, width_ratios=[1.5, 1.0], left=0.065, right=0.995, top=0.95, bottom=0.62, wspace=0.2)
    ax, bx = fig.add_subplot(gtop[0, 0]), fig.add_subplot(gtop[0, 1])
    gbot = fig.add_gridspec(1, 4, width_ratios=[1.15, 0.85, 0.1, 1.25], left=0.19, right=0.995, top=0.385, bottom=0.075,
                            wspace=0.12)
    cx1, cx2 = fig.add_subplot(gbot[0, 0]), fig.add_subplot(gbot[0, 1])
    dx = fig.add_subplot(gbot[0, 3])

    # ---- (a) frontier
    XMAX = 21.0
    for b in (5, 10):
        ax.axvline(b, color=C.INK2, lw=0.7, ls=(0, (1, 2)), zorder=1)
        ax.text(b + 0.25, 99, f"{b} % lost", ha="left", va="top", fontsize=5.8, color=C.INK2)
    for rid, _, col, mk, ls, lw in LINES:
        r = v[v.rule == rid].sort_values("budget")
        ms = 2.3 if rid == "R5" else 3.0
        ax.plot(100 * r.lost, 100 * r.saved, color=col, ls=ls, lw=lw, marker=mk, ms=ms, mew=0,
                zorder=2 if rid == "R5" else 3)
        rb = r[np.isclose(r.budget, B_MARK)]
        ax.plot(100 * rb.lost, 100 * rb.saved, ls="none", marker=mk, ms=(5.0 if rid == "R5" else 6.2), color=col,
                mec="white", mew=0.6, zorder=4)
    for rid, ann in POINTS:
        r = v[(v.rule == rid) & np.isclose(v.budget, B_MARK)].iloc[0]
        x, y = 100 * r.lost, 100 * r.saved
        ax.plot([x], [y], ls="none", marker="*", ms=8.5, color=REPC, mec="white", mew=0.6, zorder=5)
        if rid == "R2_j2":
            ax.annotate(ann, (x, y), xytext=(-4, 7), textcoords="offset points", ha="right", va="bottom",
                        fontsize=5.8, color=REPC)
        else:
            ax.annotate(ann, (x, y), xytext=(3, 6), textcoords="offset points", ha="right", va="bottom",
                        fontsize=5.8, color=REPC)
    ax.set_xlim(-0.5, XMAX)
    ax.set_xticks(range(0, 21, 5))
    ax.set_ylim(-2, 100)
    ax.set_xlabel("Successes lost (%)")
    ax.set_ylabel("Failing-attempt time saved (%)")
    ax.set_title("a  Later attempts only (seeds 3-5), history attempts free:\n"
                 "    selected point per validation budget (2.5 / 5 / 7.5 / 10 / 15 %)", loc="left")
    hs = [Line2D([], [], color=col, ls=ls, lw=lw, marker=mk, ms=3.4, mew=0, label=l)
          for _, l, col, mk, ls, lw in LINES]
    hs.insert(2, Line2D([], [], ls="none", marker="*", ms=7, color=REPC, mec="white", mew=0.6, label=REP_LABEL))
    hs.append(Line2D([], [], ls="none", marker="o", ms=5.6, color=C.NEUTRAL, mec="white", mew=0.6,
                     label="large marker: 10 % budget"))
    fig.legend(handles=hs, loc="upper center", ncol=4, frameon=False, fontsize=6.3, bbox_to_anchor=(0.5, 0.515),
               handlelength=2.2, columnspacing=1.4)

    # ---- (b) monitor alone by history count
    xs = np.arange(len(bk))
    w = 0.36
    sv, sl = 100 * bk.fail_saved.to_numpy(), 100 * bk.succ_lost.to_numpy()
    sv_err = np.vstack([sv - 100 * bk.saved_init_lo, 100 * bk.saved_init_hi - sv])
    sl_err = np.vstack([sl - 100 * bk.lost_init_lo, 100 * bk.lost_init_hi - sl])
    ek = dict(ecolor=C.INK2, elinewidth=0.7, capsize=1.8, capthick=0.7)
    bx.bar(xs - w / 2, sv, w, color=GREEN, edgecolor=GREEN, lw=0.6, yerr=sv_err, error_kw=ek, zorder=3)
    bx.bar(xs + w / 2, sl, w, color="white", edgecolor=GREEN, hatch="/////", lw=0.6, yerr=sl_err, error_kw=ek,
           zorder=3)
    for x, y, hi in zip(xs - w / 2, sv, 100 * bk.saved_init_hi):
        bx.text(x, hi + 1.2, f"{y:.1f}", ha="center", va="bottom", fontsize=5.6, color=C.INK)
    for x, y, hi in zip(xs + w / 2, sl, 100 * bk.lost_init_hi):
        bx.text(x, hi + 1.2, f"{y:.1f}", ha="center", va="bottom", fontsize=5.6, color=C.INK)
    bx.set_xticks(xs)
    bx.set_xticklabels([f"k = {int(r.value)} of 2 failed\nn = {int(r.n_eps)}\nfail rate {100 * r.n_fail / r.n_eps:.1f} %"
                        for _, r in bk.iterrows()], fontsize=6.0)
    bx.tick_params(axis="x", length=0)
    bx.set_xlim(-0.6, len(bk) - 0.4)
    bx.set_ylim(0, 75)
    bx.grid(axis="x", visible=False)
    bx.set_ylabel("%")
    bx.set_xlabel("Earlier attempts of the scene (seeds 0, 2)", labelpad=3)
    bx.set_title("b  Monitor alone (STAC-Single), 10 % budget\n    (later attempts only, history free)", loc="left")
    bx.legend(handles=[Patch(facecolor=GREEN, edgecolor=GREEN, lw=0.6, label="failing time saved"),
                       Patch(facecolor="white", edgecolor=GREEN, hatch="/////", lw=0.6, label="successes stopped")],
              loc="upper left", frameon=False, fontsize=5.9, handlelength=1.6, borderaxespad=0.2)

    # ---- (c) like-for-like over all five attempts (C2)
    ys, ylab, k = [], [], 0
    for b in (0.1, 0.05):
        for var, lab, mk, filled in C2_ROWS:
            ys.append(-k)
            ylab.append(lab)
            k += 1
        k += 0.8
    for axc, pre, xl, xlim in [(cx1, "saved", "Failing time saved (%)", (30, 82)),
                               (cx2, "lost", "Successes lost (%)", (0, 23))]:
        i = 0
        for b in (0.1, 0.05):
            for var, lab, mk, filled in C2_ROWS:
                r = c2[np.isclose(c2.budget, b) & (c2.variant == var)].iloc[0]
                y, x = ys[i], 100 * r[pre]
                axc.errorbar([x], [y], xerr=[[x - 100 * r[f"{pre}_init_lo"]], [100 * r[f"{pre}_init_hi"] - x]],
                             ls="none", marker=mk, ms=4.6, mfc=GREEN if filled else "white", mec=GREEN, mew=1.0,
                             ecolor=GREEN, elinewidth=0.9, capsize=1.6, capthick=0.8, zorder=3)
                if pd.notna(r[f"d_{pre}"]):
                    axc.text(x, y - 0.3, "Δ " + ci(r[f"d_{pre}"], r[f"d_{pre}_init_lo"], r[f"d_{pre}_init_hi"], True),
                             fontsize=5.6, va="top", ha="center", color=C.INK,
                             bbox=dict(facecolor="white", edgecolor="none", pad=0.4, alpha=0.85), zorder=5)
                i += 1
        axc.set_xlim(*xlim)
        axc.set_ylim(min(ys) - 0.75, 0.9)
        axc.set_yticks(ys)
        axc.grid(axis="y", visible=False)
        axc.tick_params(axis="y", length=0)
        axc.set_xlabel(xl)
        for yb, b in [(0.55, "10 % budget"), (ys[3] + 0.55, "5 % budget")]:
            if axc is cx1:
                axc.text(xlim[0] + 0.5, yb, b, fontsize=6.0, color=C.INK2, va="center", ha="left", style="italic")
        axc.axhline((ys[2] + ys[3]) / 2, color="#DDDDDD", lw=0.6)
    for (b, lim) in [(10, 27), (5, 27)]:
        cx2.axvline(b, color=C.INK2, lw=0.6, ls=(0, (1, 2)), zorder=1)
    cx1.set_yticklabels(ylab, fontsize=6.0)
    cx2.set_yticklabels([])
    cx1.set_title("c  All five attempts of a scene, history attempts charged\n"
                  "    monitor = task gate + STAC-Single OR timer; Δ vs row 1", loc="left", fontsize=7.0)

    # ---- (d) replicate start gate under displacement (C1)
    xs = np.arange(len(C1_LEVELS))
    for pre, lab, mk, filled in [("fail_avoided_count", "failures avoided", "o", True),
                                 ("succ_refused", "successes refused", "s", False)]:
        y = 100 * c1[pre].to_numpy()
        lo, hi = 100 * c1[f"{pre}_init_lo"].to_numpy(), 100 * c1[f"{pre}_init_hi"].to_numpy()
        dx.plot(xs, y, color=REPC, lw=1.2, zorder=3)
        dx.errorbar(xs, y, yerr=[y - lo, hi - y], ls="none", marker=mk, ms=4.2, mfc=REPC if filled else "white",
                    mec=REPC, mew=1.0, ecolor=REPC, elinewidth=0.8, capsize=1.6, capthick=0.8, zorder=4)
        to = 100 * c1[f"taskonly_{pre}"].to_numpy()
        dx.plot(xs, to, color=C.INK2, lw=0.9, ls=(0, (4, 2)), marker=mk, ms=2.6, mfc=C.INK2 if filled else "white",
                mec=C.INK2, mew=0.7, zorder=2)
    dx.text(4.15, 100 * c1.fail_avoided_count.iloc[-1], "failures\navoided", fontsize=5.8, va="center", ha="left")
    dx.text(4.15, 100 * c1.succ_refused.iloc[-1], "successes\nrefused", fontsize=5.8, va="center", ha="left")
    dx.text(4.15, 100 * c1.taskonly_fail_avoided_count.iloc[-1] + 1.5, "task-only", fontsize=5.6, va="bottom",
            ha="left", color=C.INK2)
    dx.text(4.15, 100 * c1.taskonly_succ_refused.iloc[-1] + 1.5, "task-only", fontsize=5.6, va="bottom",
            ha="left", color=C.INK2)
    dx.set_xticks(xs)
    dx.set_xticklabels(C1_TICK)
    dx.set_xlim(-0.4, 5.1)
    dx.set_ylim(0, 72)
    dx.grid(axis="x", visible=False)
    dx.set_xlabel("Displacement δ of the decision episode (mm)")
    dx.set_ylabel("%", labelpad=1)
    dx.set_title("d  Start gate 'both earlier attempts failed'\n    under displacement of the scene", loc="left",
                 fontsize=7.0)
    C.save(fig, NAME)


if __name__ == "__main__":
    main()
