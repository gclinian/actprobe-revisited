"""[exp-V3] C1: replicate start gate applied to DISPLACED scenes (campaign 4), with intervals; plus C3 (charged and
uncharged gate values side by side, copied from the stored tables).

  CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 nice -n 10 python -B scripts/review_controls_gate.py

C1 definitions.
  Scene = LIBERO-10 (task, init), 500. History = outcomes of exact replicates of the ORIGINAL (undisplaced) scene with
  other noise seeds: H2 = seeds 2, 3 (k = failures among them, 0..2), H4 = seeds 2, 3, 4, 5 (k = 0..4).
  Decision episode = the campaign-4 episode of the scene at displacement delta (noise seed 0), delta in
  {0 (re-run), 0.1, 1, 3, 10 mm}; reference row = the campaign-1 seed-0 recording of the scene.
  Rule (h, j): refuse the decision episode if k >= j. H2: j = 2 ("both failed"), j = 1 ("at least one failed");
  H4: j = 1..4 (j = 3 = "at least 3 of 4 failed", the rule quoted in the paper).
  Metrics over the decision episodes (evaluated): successes refused % = refused successes / successes;
  failures avoided % (count) = refused failures / failures; failing-time-weighted = sum of refused failures' length /
  sum of failures' length (length = env steps T). Charged (as results/rep A6): the h history attempts count as
  executed and never stopped: their successes join the success denominator (not refused) and their failing time joins
  the failing-time denominator (not saved); failure counts likewise for the count version.
  AUROC = same-task AUROC (failure vs success of the same task, ties 0.5) of k for the decision episode, pair-weighted
  over tasks (rep_analysis.ref_auroc with a one-hot pmf).
  Task-only reference: the history is taken from ANOTHER scene of the same task drawn uniformly at random (the own
  scene excluded), independently per decision episode; numbers are the exact expectation over that draw (refusal
  probability of an episode = share of the task's other scenes with k >= j; AUROC from the pmf of k over the other
  scenes, rep_analysis.ref_auroc), not a Monte-Carlo average.
  Intervals: rep_analysis.Data bootstrap (2,000 resamples, scenes within task [init], tasks [task]), ratios of sums.
  Reproduction checks: (a) H4 AUROC = results/perturb S4 m = 4 (identical score: failure fraction of all four
  replicates); (b) the same code with history = seeds 0, 2 and decision episodes = seeds 3, 4, 5 reproduces
  results/rep A6 (h = 2, j = 1, 2); (c) failure rate per level = results/perturb S0.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review_controls_common as CC  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import rep_common as RC  # noqa: E402
import rep_analysis as RA  # noqa: E402

H = {"H2 (seeds 2, 3)": [2, 3], "H4 (seeds 2-5)": [2, 3, 4, 5]}
RULES = {"H2 (seeds 2, 3)": [2, 1], "H4 (seeds 2-5)": [1, 2, 3, 4]}
REVIEWER = {0: (58.2, 7.6), 3000: (46.2, 12.9), 10000: (43.8, 12.1)}  # failures avoided %, successes refused % (j = 2, H2)


def hist_of(D, seeds):
    """per scene gi: (k, n_succ_hist, n_fail_hist, fail_time_hist (env steps))."""
    out = {}
    for gi, g in enumerate(D.inits):
        rr = [D.by_g[g][s] for s in seeds]
        out[gi] = (sum(int(r.fail) for r in rr), sum(1 - int(r.fail) for r in rr), sum(int(r.fail) for r in rr),
                   float(sum(int(r.T_steps) * int(r.fail) for r in rr)))
    return out


def gate_stats(D, dec, hist, j, G):
    """dec: list of (gi, y, Tlen). Returns dict of per-scene arrays and metric tuples."""
    gi = np.array([d[0] for d in dec])
    y = np.array([d[1] for d in dec])
    L = np.array([d[2] for d in dec], float)
    k = np.array([hist[g][0] for g in gi])
    ref = k >= j
    bc = lambda w: np.bincount(gi, weights=w.astype(float), minlength=G)  # noqa: E731
    s_den, s_num = bc(y == 0), bc((y == 0) & ref)
    f_den, f_num = bc(y == 1), bc((y == 1) & ref)
    t_den, t_num = bc(np.where(y == 1, L, 0.0)), bc(np.where((y == 1) & ref, L, 0.0))
    hs = np.zeros(G); hf = np.zeros(G); ht = np.zeros(G)
    for g in np.unique(gi):
        hs[g], hf[g], ht[g] = hist[g][1], hist[g][2], hist[g][3]
    res = {}
    res["succ_refused"] = CC.boot_ratio(D, s_num, s_den)
    res["fail_avoided_count"] = CC.boot_ratio(D, f_num, f_den)
    res["fail_avoided_time"] = CC.boot_ratio(D, t_num, t_den)
    res["succ_refused_charged"] = CC.boot_ratio(D, s_num, s_den + hs)
    res["fail_avoided_count_charged"] = CC.boot_ratio(D, f_num, f_den + hf)
    res["fail_avoided_time_charged"] = CC.boot_ratio(D, t_num, t_den + ht)
    res["counts"] = dict(n_succ=int(s_den.sum()), n_fail=int(f_den.sum()), refused_succ=int(s_num.sum()),
                         refused_fail=int(f_num.sum()), hist_succ=int(hs.sum()), hist_fail=int(hf.sum()))
    return res


def task_only(D, dec, hist, j, h):
    """Exact expectation over 'history of another random scene of the same task'. Returns refusal shares + AUROC."""
    G = len(D.inits)
    ks = np.array([hist[g][0] for g in range(G)])
    gi = np.array([d[0] for d in dec])
    y = np.array([d[1] for d in dec])
    L = np.array([d[2] for d in dec], float)
    p_ref = np.zeros(len(dec))
    ent = []
    for i, g in enumerate(gi):
        others = np.flatnonzero((D.g_task == D.g_task[g]) & (np.arange(G) != g))
        p_ref[i] = np.mean(ks[others] >= j)
        pmf = np.bincount(ks[others], minlength=h + 1)[: h + 1] / len(others)
        ent.append((D.g_task[g], g, int(y[i]), pmf))
    bc = lambda w: np.bincount(gi, weights=w.astype(float), minlength=G)  # noqa: E731
    res = dict(succ_refused=CC.boot_ratio(D, bc(np.where(y == 0, p_ref, 0)), bc(y == 0)),
               fail_avoided_count=CC.boot_ratio(D, bc(np.where(y == 1, p_ref, 0)), bc(y == 1)),
               fail_avoided_time=CC.boot_ratio(D, bc(np.where(y == 1, p_ref * L, 0)), bc(np.where(y == 1, L, 0))))
    return res, ent


def auroc_k(D, dec, hist, h):
    ent = []
    for g, y, _ in dec:
        pmf = np.zeros(h + 1)
        pmf[hist[g][0]] = 1.0
        ent.append((D.g_task[g], g, int(y), pmf))
    return RA.ref_auroc(D, ent, h)


def cell(v, signed=False):
    return f"{CC.f1(v[0], signed=signed)} {CC.fci(v[1], signed=signed)}"


def main():
    t0 = __import__("time").time()
    D = RA.Data(RC.N_BOOT)
    G = len(D.inits)
    c4 = CC.load_c4(D)
    md, csvs, checks = [], {}, {}
    # ---------------------------------------------------------------- reproduction checks
    # (c) failure rates per level vs S0
    fr = {um: 100 * c4[c4.um == um].fail.mean() for um in CC.LEVELS}
    checks["failure_rates"] = fr
    # (b) A6 h = 2 via this code: history seeds 0, 2 -> decisions seeds 3, 4, 5
    histA6 = hist_of(D, [0, 2])
    decA6 = [(gi, int(D.by_g[g][s].fail), int(D.by_g[g][s].T_steps)) for gi, g in enumerate(D.inits) for s in (3, 4, 5)]
    a6 = {}
    for j in (2, 1):
        r = gate_stats(D, decA6, histA6, j, G)
        a6[j] = (100 * r["succ_refused"][0], 100 * r["fail_avoided_time"][0], 100 * r["succ_refused_charged"][0],
                 100 * r["fail_avoided_time_charged"][0])
    a6ref = {}
    for r in csv.DictReader(open(RC.RUN / "results/rep/A6_gate.csv")):
        if int(r["h"]) == 2:
            a6ref[int(r["j"])] = r
    checks["A6"] = dict(ours=a6, ref={j: dict(a6ref[j]) for j in a6ref})
    # every failure length
    Lf = c4.loc[c4.fail == 1, "T"]
    checks["c4_fail_T"] = dict(min=int(Lf.min()), max=int(Lf.max()), n=int(len(Lf)))
    # ---------------------------------------------------------------- C1 main
    c1rec = CC.c1_seed0(D)
    series = [(CC.lname(um), [(int(r.gi), int(r.fail), int(r.T)) for r in c4[c4.um == um].itertuples()]) for um in CC.LEVELS]
    series.append(("ref: c1 seed-0 recording", [(gi, int(not r["success"]), int(r["T"])) for gi, r in sorted(c1rec.items())]))
    rows_main, rows_tw, rows_auc, rows_to, out = [], [], [], [], []
    s4 = {(r["level"], int(r["m"])): r for r in csv.DictReader(open(RC.RUN / "results/perturb/S4_replicate_reference.csv"))}
    s4_chk = []
    for hn, seeds in H.items():
        hist = hist_of(D, seeds)
        h = len(seeds)
        for lab, dec in series:
            A = auroc_k(D, dec, hist, h)
            to_res = {}
            for j in RULES[hn]:
                r = gate_stats(D, dec, hist, j, G)
                to, ent = task_only(D, dec, hist, j, h)
                to_res[j] = to
                cn = r["counts"]
                rule = f">= {j} of {h} failed"
                rows_main.append([hn, lab, rule, f"{cn['n_succ']} / {cn['n_fail']}", f"{cn['refused_succ']} / {cn['refused_fail']}",
                                  cell(r["succ_refused"]), cell(r["fail_avoided_count"]), cell(r["fail_avoided_time"]),
                                  cell(r["succ_refused_charged"]), cell(r["fail_avoided_time_charged"]),
                                  f"{CC.f1(to['succ_refused'][0])} / {CC.f1(to['fail_avoided_count'][0])}"])
                rec = dict(history=hn, decision=lab, rule=rule, j=j, h=h, **cn)
                for kk in ["succ_refused", "fail_avoided_count", "fail_avoided_time", "succ_refused_charged",
                           "fail_avoided_count_charged", "fail_avoided_time_charged"]:
                    rec[kk], (rec[kk + "_init_lo"], rec[kk + "_init_hi"]), (rec[kk + "_task_lo"], rec[kk + "_task_hi"]) = r[kk][0], r[kk][1], r[kk][2]
                for kk in ["succ_refused", "fail_avoided_count", "fail_avoided_time"]:
                    rec["taskonly_" + kk] = to[kk][0]
                    rec["taskonly_" + kk + "_init_lo"], rec["taskonly_" + kk + "_init_hi"] = to[kk][1]
                rec["auroc_k"] = A["auc"]
                rec["auroc_k_init_lo"], rec["auroc_k_init_hi"] = A["ci"]["init"]
                rec["auroc_k_task_lo"], rec["auroc_k_task_hi"] = A["ci"]["task"]
                out.append(rec)
                rows_to.append([hn, lab, rule, cell(to["succ_refused"]), cell(to["fail_avoided_count"]),
                                cell(to["fail_avoided_time"]),
                                f"{100 * (r['fail_avoided_count'][0] - to['fail_avoided_count'][0]):+.1f} / "
                                f"{100 * (r['succ_refused'][0] - to['succ_refused'][0]):+.1f}"])
            _, ent = task_only(D, dec, hist, RULES[hn][0], h)
            AT = RA.ref_auroc(D, ent, h)
            rows_auc.append([hn, lab, len(dec), int(A["P"]), cell((A["auc"], A["ci"]["init"], A["ci"]["task"])),
                             CC.fci(A["ci"]["task"]), cell((AT["auc"], AT["ci"]["init"], AT["ci"]["task"]))])
            for rec in out:
                if rec["history"] == hn and rec["decision"] == lab:
                    rec["auroc_taskonly"] = AT["auc"]
                    rec["auroc_taskonly_init_lo"], rec["auroc_taskonly_init_hi"] = AT["ci"]["init"]
            if h == 4:
                key = {"ref: c1 seed-0 recording": "ref: c1 seed 0 recording"}.get(lab, lab)
                rr = s4.get((key, 4))
                if rr is not None:
                    s4_chk.append((lab, 100 * A["auc"], 100 * float(rr["auroc"]), 100 * A["ci"]["init"][0], 100 * float(rr["init_lo"]),
                                   100 * A["ci"]["init"][1], 100 * float(rr["init_hi"])))
    checks["S4_m4"] = s4_chk
    csvs["C1_gate"] = pd.DataFrame(out)
    # ---------------------------------------------------------------- markdown
    md.append("## C1. Replicate start gate under displacement\n")
    md.append("History = outcomes of exact replicates of the ORIGINAL scene with other noise seeds (H2 = seeds 2, 3; "
              "H4 = seeds 2-5); decision episode = the campaign-4 episode of that scene at displacement delta (noise seed "
              "0; 500 scenes per level); reference row = the campaign-1 seed-0 recording (the undisplaced original). Rule "
              "'>= j of h failed' refuses the decision episode. Successes refused % = refused successes / successes; "
              "failures avoided % = refused failures / failures (count) or refused failing time / failing time (env "
              "steps); charged = the h history attempts count as executed and never stopped (their successes and their "
              "failing time join the denominators). Intervals: 95 % bootstrap over scenes within task (2,000; "
              "results/rep resamples) [init]; the csv also has [task]. Task-only = history from another scene of the "
              "same task drawn at random (own scene excluded), exact expectation over the draw. "
              "Script scripts/review_controls_gate.py.\n")
    fr_s0 = {int(r["level_um"]): 100 * float(r["fail"]) for r in csv.DictReader(open(RC.RUN / "results/perturb/S0_status.csv")) if r["level_um"].isdigit()}
    md.append("**Reproduction checks.** (1) Failure rate per level " +
              ", ".join(f"{CC.lname(u)} {fr[u]:.1f} % (S0: {fr_s0[u]:.1f})" for u in CC.LEVELS) + ". "
              "(2) The same code with history = seeds 0, 2 and decisions = seeds 3-5 against results/rep A6 h = 2: " +
              "; ".join(f"j = {j}: ours {a6[j][0]:.1f} / {a6[j][1]:.1f} (charged {a6[j][2]:.1f} / {a6[j][3]:.1f}), A6 "
                        f"{100 * float(a6ref[j]['sr_eval']):.1f} / {100 * float(a6ref[j]['ft_eval']):.1f} "
                        f"(charged {100 * float(a6ref[j]['sr_charged']):.1f} / {100 * float(a6ref[j]['ft_charged']):.1f})"
                        for j in (2, 1)) + ". "
              "(3) H4 AUROC of k vs results/perturb S4 m = 4 (same score): " +
              "; ".join(f"{a} {b:.1f} vs {c:.1f} [init {d:.1f}, {f:.1f} vs {e:.1f}, {g:.1f}]" for a, b, c, d, e, f, g in s4_chk) +
              f". Campaign-4 failures: length {checks['c4_fail_T']['min']}-{checks['c4_fail_T']['max']} env steps "
              f"(n = {checks['c4_fail_T']['n']}), so the count and failing-time versions coincide.\n")
    md.append("\n**Main table.** cells = point [init 95 %].\n")
    md.append(CC.table(rows_main, ["history", "decision episode", "rule", "decision succ / fail", "refused succ / fail",
                                   "successes refused %", "failures avoided % (count)", "failing time avoided %",
                                   "charged: successes refused %", "charged: failing time avoided %",
                                   "task-only: succ refused / fail avoided %"]))
    md.append("\n**Same-task AUROC of the history count k for the decision episode** (point [init]; [task] separately; "
              "task-only = expectation over a random other scene of the same task).\n")
    md.append(CC.table(rows_auc, ["history", "decision episode", "episodes", "same-task pairs", "AUROC % [init]", "[task]",
                                  "task-only AUROC % [init]"]))
    md.append("\n**Task-only reference** (history of a random other scene of the same task; exact expectation; "
              "[init] = bootstrap of the expectation over the decision scenes, the other-scene pool held fixed). Last "
              "column: scene history minus task-only, failures avoided / successes refused, points.\n")
    md.append(CC.table(rows_to, ["history", "decision episode", "rule", "successes refused %", "failures avoided % (count)",
                                 "failing time avoided %", "scene - task-only (avoided / refused)"]))
    # reviewer comparison
    rv = []
    for um, (av, rf) in REVIEWER.items():
        rec = [x for x in out if x["history"].startswith("H2") and x["decision"] == CC.lname(um) and x["j"] == 2][0]
        rv.append([CC.lname(um), f"{av} / {rf}", f"{100 * rec['fail_avoided_count']:.1f} / {100 * rec['succ_refused']:.1f}"])
    md.append("\nReviewer's quick numbers (scratch/review_r5/perturb_gate.py, H2, 'both failed'; failures avoided % / "
              "successes refused %) against this script:\n")
    md.append(CC.table(rv, ["delta", "reviewer", "this script"]))
    CC.write_fragment("C1", "\n".join(md))
    for k, df in csvs.items():
        CC.write_csv(df, k)
    CC.jdump(checks, "C1_checks")
    print(f"C1 done in {__import__('time').time() - t0:.0f} s")
    print(checks)


if __name__ == "__main__":
    main()
