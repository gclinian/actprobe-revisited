#!/usr/bin/env python3
"""LaTeX number macros for the four-question report and poster, part A of the number ledger
(docs/experiments/15_four_questions/ledger_A.md): the numbers of the team draft docs/研究報告整理.md in the abstract,
Sections 1, 2, 3.1 (RQ1), 3.2 (RQ2) and Appendix B that no existing macro prints.

    python3 -B complementarity/scripts/rqa_report_numbers.py          # write docs/report/qa_numbers.tex + poster copy
    python3 -B complementarity/scripts/rqa_report_numbers.py --check  # regenerate in memory and re-derive

Sources (read only; every one is tracked in the repository):
    audit/results/rep/dataset_checks.json, audit/results/final_1223_v3/foundation/acceptance.csv   run counts
    audit/results/rep/A1_k_distribution.csv        failures per scene of the moka-pot task (motivation example)
    audit/results/rep/A4_matched_pairs.csv         STAC-Single within one scene at six cutoffs (time curve)
    audit/results/rep/A2_reference_auroc.csv       outcome of other runs of the scene as a score (RQ2)
    audit/results/table1_repro.json                reproduction of ActProbe's Table 1 with the released checkpoints
    audit/results/audit_CV/bootstrap.csv           ActProbe - lookup table, ensemble, intervals (seen settings)
    audit/results/review_tables/T1_means.csv       ActProbe - STAC-Single over the nine published cells
    audit/results/final_1223_v3/safe/run_info.json number of SAFE rollouts
    audit/results/final_1223_v3/main_table.csv     number of SAFE splits (rows S-SEEN-POOL-S0..S2), resamples of the
                                                   SmolVLA scene bootstrap (column interval)
    audit/results/perturb/S0_status.csv, S1_rerun_floor.csv, S2_same_noise.csv   displaced-object reruns
    audit/results/method/eval/means.csv            LEVELS (stack_shrunk) - ActProbe
    complementarity/results/02_rq2/decision.json   practical threshold delta of phase 1
    wam/results/an/report_table.csv                Light-WAM same-task AUROCs
    docs/experiments/15_four_questions/data/rqa_audit_cv_seen.csv   rows of the untracked
        results/audit_CV/metrics_summary.csv of the earlier audit (copied by data/rqa_extract_server.py)
    docs/experiments/15_four_questions/data/rqa_scene_decomp.csv    rows of the untracked
        results/rep_decomp/decomp_smolvla.csv (copied by the same script)
Outputs (byte-identical): docs/report/qa_numbers.tex, docs/poster/qa_numbers.tex. Input them after v3_numbers.tex,
which defines \\VthreeDef and the accessors \\V, \\Vci, \\Vlo, \\Vhi, \\Vnp, \\Vns, \\Vnt; the file stops the build
otherwise. Numbers that an existing macro already prints keep that macro (ledger_A.csv, column macro_id).

Formats (rounded once, half to even, from the unrounded value; functions of v3_report_numbers.py, not modified):
    level   AUROC stored 0-1, printed in points, 1 decimal                          60.7
    lvlp    AUROC or gap stored in points already, 1 decimal, no sign               36.4
    diff    difference stored 0-1, signed points, 1 decimal, math mode              $+3.4$
    diffp   difference stored in points already, signed, 1 decimal, math mode       $-10.3$
    share   fraction 0-1, percent with 1 decimal                                    15.8\\%
    pct0    fraction 0-1, whole percent                                             94\\%
    count   integer with {,}                                                        2{,}750
    pts0    fraction 0-1 (AUROC scale) printed as whole points                      3
A difference that rounds to 0 keeps the sign of its raw value ($-0.0$). Derived values (shares, gaps, the
above-chance part, the share of it that is lost, the largest reproduction gap) are computed from the unrounded table
values and rounded once; no value is computed from a rounded one.

--check: (1) both files on disk equal what the generator writes now and each other; (2) every macro is re-derived on
a second code path (positional csv.reader, json, '%.nf' formatting, derived values by another formula) and compared;
(3) the time-curve table docs/experiments/15_four_questions/data/stac_time_curve.csv equals A4_matched_pairs.csv;
(4) no id collides with an id of any other docs/report/*numbers*.tex file. Python standard library only.
"""
import csv
import hashlib
import io
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v3_report_numbers as base  # noqa: E402  (formatting and rounding; not modified)
import v4_report_numbers as v4  # noqa: E402  (count_text, defined; not modified)

REPO = base.REPO
DATA = "docs/experiments/15_four_questions/data/"
F = dict(
    DSC="audit/results/rep/dataset_checks.json",
    ACC="audit/results/final_1223_v3/foundation/acceptance.csv",
    K="audit/results/rep/A1_k_distribution.csv",
    A4="audit/results/rep/A4_matched_pairs.csv",
    A2="audit/results/rep/A2_reference_auroc.csv",
    REPRO="audit/results/table1_repro.json",
    BOOT="audit/results/audit_CV/bootstrap.csv",
    T1M="audit/results/review_tables/T1_means.csv",
    SAFE="audit/results/final_1223_v3/safe/run_info.json",
    MAIN="audit/results/final_1223_v3/main_table.csv",
    S0="audit/results/perturb/S0_status.csv",
    S1="audit/results/perturb/S1_rerun_floor.csv",
    S2="audit/results/perturb/S2_same_noise.csv",
    LEV="audit/results/method/eval/means.csv",
    DEC="complementarity/results/02_rq2/decision.json",
    WAM="wam/results/an/report_table.csv",
    FOLD="audit/results/audit_CV/alarms_fold.csv",
    CV=DATA + "rqa_audit_cv_seen.csv",
    SD=DATA + "rqa_scene_decomp.csv",
)
TCURVE = DATA + "stac_time_curve.csv"
OUTS = ["docs/report/qa_numbers.tex", "docs/poster/qa_numbers.tex"]
PREFIX = "QA-"

ST_AUDIT = ("earlier audit of the released data (before phase 1); exploratory, not pre-specified; keeps the wording "
            "of the previous report (main.tex Table tab:status caption)")
ST_REP = ("replicated-scene study of the earlier audit (before phase 1); exploratory, not pre-specified; keeps the "
          "wording of the previous report (main.tex Table tab:status caption)")
ST_V3 = "exploratory, fixed in the v3 specification before its number"
ST_DESC = "descriptive (count or design constant), no reading"
ST_PRE = "pre-registered design constant of phase 1"
ST_LEV = ("LEVELS, earlier work; one evaluation run per protocol after 39 variants were screened on development "
          "data; keeps the wording of the previous report")
ST_WAM = "world-action-model study, earlier work; keeps the wording of the previous report"

SETTINGS = [("PI0", "pi0_libero", "pi0 + LIBERO"), ("OPENVLA", "openvla_libero", "OpenVLA + LIBERO"),
            ("GROOT", "groot_robocasa", "GR00T + RoboCasa"), ("PI05S", "pi05_robocasa", "pi0.5 + RoboCasa single"),
            ("PI05L", "pi05_robocasa_multistage", "pi0.5 + RoboCasa multi-stage")]
DECOMP_DET = [("STAC", "stac_single", "deterministic"), ("ACTPROBE", "full", "seed_mean"),
              ("ACTONLY", "feat_only", "seed_mean"), ("SAFEMLP", "safe_mlp", "seed_mean"),
              ("SAFELSTM", "safe_lstm", "seed_mean")]
CURVE_W = ["q=0.05", "q=0.10", "q=0.15", "q=0.25", "q=0.35", "q=0.50"]
PT_LEVELS = [("0P1", "100", "0.1 mm"), ("1MM", "1000", "1 mm"), ("3MM", "3000", "3 mm"), ("10MM", "10000", "10 mm")]


def rd(key):
    return base.read_csv(F[key])


def jl(key):
    return json.loads((REPO / F[key]).read_text(encoding="utf-8"))


def one(rows, **kw):
    hit = [r for r in rows if all(r[k] == v for k, v in kw.items())]
    assert len(hit) == 1, (kw, len(hit))
    return hit[0]


def fmt(kind: str, raw: str) -> str:
    if kind in ("level", "diff", "share", "count"):
        return base.fmt(kind, raw)
    if kind == "lvlp":
        return base.plain(raw, 1, 1)
    if kind == "diffp":
        return base.signed_tex(raw, 1, 1)
    if kind == "pct0":
        return base.plain(raw, 100, 0) + "\\%"
    if kind == "pts0":
        return base.plain(raw, 100, 0)
    raise ValueError(kind)


def r_(x) -> str:
    """Unrounded derived value as a string (repr of the double)."""
    return repr(float(x))


def entries() -> list:
    """[(id, kind, fields, comment)]; fields: v, lo, hi, np, ns, nt (strings; '' if absent)."""
    out = []
    E = dict(v="", lo="", hi="", np="", ns="", nt="")

    def add(i, kind, com, **kw):
        out.append((i, kind, dict(E, **{k: str(v) for k, v in kw.items()}), re.sub(r"\s+", " ", com)))

    # ---------------------------------------------------------------- data and method (Secs. 1, 2)
    dsc, acc = jl("DSC"), {r["item"]: r for r in rd("ACC")}
    add("QA-N-RUNS-ALL", "count", f"SmolVLA LIBERO-10 runs recorded (campaigns 1 and 2) [{F['DSC']}: n_episodes = "
        f"{dsc['n_episodes']}; {ST_DESC}]", v=dsc["n_episodes"])
    for i, item, what in (("QA-N-RUNS-EXCL", "episodes excluded from E", "runs excluded (fixture position shifted)"),
                          ("QA-N-RUNS-E", "E episodes", "runs of the exact-replicate set E"),
                          ("QA-N-FAIL-E", "E failures", "failures in E"),
                          ("QA-N-SCENES-E", "E initial states (scenes)", "scenes (initial states) of E"),
                          ("QA-N-SCENES-5RUNS", "scenes with 5 E episodes", "scenes with five runs in E"),
                          ("QA-N-SCENES-6RUNS", "scenes with 6 E episodes", "scenes with six runs in E")):
        a = acc[item]
        assert a["ok"] == "True" and float(a["measured"]) == float(a["expected"]), item
        add(i, "count", f"{what} [{F['ACC']}: item '{item}', column measured = {a['measured']}; {ST_DESC}]",
            v=base.as_int(a["measured"]))
    e1 = one(rd("A2"), score="E_m1")
    add("QA-N-TASKS-E", "count", f"tasks of E (LIBERO-10) [{F['A2']}: score E_m1, column n_tasks_with_pairs = "
        f"{e1['n_tasks_with_pairs']}; {ST_DESC}]", v=base.as_int(e1["n_tasks_with_pairs"]))
    kr = [r for r in rd("K") if r["scope"] == "nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove"]
    assert sorted(int(r["k"]) for r in kr) == list(range(6)), kr
    nrep = base.as_int(kr[0]["n_replicates"])
    ninit = base.as_int(kr[0]["n_inits"])
    obs = {int(r["k"]): base.as_int(r["observed"]) for r in kr}
    assert sum(obs.values()) == ninit
    src = f"{F['K']}: scope nom_long/KITCHEN_SCENE8_put_both_moka_pots_on_the_stove"
    add("QA-MOKA-N-SCENES", "count", f"scenes of the moka-pot task [{src}, column n_inits = {ninit}; {ST_DESC}]",
        v=ninit)
    add("QA-MOKA-N-RUNS", "count", f"runs per scene of the moka-pot task [{src}, column n_replicates = {nrep}; "
        f"{ST_DESC}]", v=nrep)
    add("QA-MOKA-ALWAYS-SUCC", "count", f"moka-pot scenes with 0 failures in {nrep} runs [{src}, k = 0, column "
        f"observed = {obs[0]}; {ST_DESC}]", v=obs[0])
    add("QA-MOKA-ALWAYS-FAIL", "count", f"moka-pot scenes with {nrep} failures in {nrep} runs [{src}, k = {nrep}, "
        f"column observed = {obs[nrep]}; {ST_DESC}]", v=obs[nrep])
    mixed = sum(obs[k] for k in range(1, nrep))
    add("QA-MOKA-MIXED", "count", f"moka-pot scenes with both outcomes [{src}, sum of observed over k = 1..{nrep - 1} "
        f"= {mixed}; {ST_DESC}]", v=mixed)
    a4 = [r for r in rd("A4") if r["detector"] == "stac_single" and r["fail_type"] == "ALL" and r["pairs"] == "E"]
    early, mid = one(a4, window="q=0.25"), one(a4, window="q=0.50")
    for i, r, what in (("QA-CUT-EARLY", early, "early cutoff (first quarter)"),
                       ("QA-CUT-MID", mid, "mid-episode cutoff")):
        add(i + "-STEPS", "count", f"{what}, environment steps [{F['A4']}: stac_single, ALL, E, window "
            f"{r['window']}, column cut_steps = {r['cut_steps']}; {ST_PRE}]", v=r["cut_steps"])
        add(i + "-CALLS", "count", f"{what}, SmolVLA policy calls [{F['A4']}: same row, column cut_calls = "
            f"{r['cut_calls']}; {ST_PRE}]", v=r["cut_calls"])
    ratios = {int(r["cut_steps"]) // int(r["cut_calls"]) for r in a4}
    assert len(ratios) == 1 and all(int(r["cut_steps"]) % int(r["cut_calls"]) == 0 for r in a4), ratios
    rp = ratios.pop()
    add("QA-REPLAN-STEPS", "count", f"environment steps per SmolVLA policy call [{F['A4']}: cut_steps / cut_calls, "
        f"equal on all rows = {rp}; {ST_DESC}]", v=rp)
    lim = dsc["n_calls_limit"]
    assert len(lim) == 1
    add("QA-STEP-LIMIT", "count", f"step limit of an episode [{F['DSC']}: n_calls_limit = {lim[0]} calls x "
        f"{rp} steps per call; {ST_DESC}]", v=lim[0] * rp)

    # ---------------------------------------------------------------- RQ1 (Sec. 3.1)
    rep = jl("REPRO")
    gaps = [abs(sum(x["bundled"]) / len(x["bundled"]) - x["published"]) for x in rep]
    add("QA-RQ1-REPRO-N", "count", f"cells of ActProbe's Table 1 reproduced with the released checkpoints "
        f"[{F['REPRO']}: number of rows = {len(rep)}; {ST_AUDIT}]", v=len(rep))
    add("QA-RQ1-REPRO-MAXDIFF", "lvlp", f"largest |mean of the 3 released-checkpoint runs - published value| over the "
        f"{len(rep)} cells, points [{F['REPRO']}: fields bundled, published; unrounded {max(gaps)!r} "
        f"(pi0 seen); {ST_AUDIT}]", v=r_(max(gaps)))
    cv = rd("CV")
    boot = rd("BOOT")
    xs, gl = [], []
    for sid, bm, name in SETTINGS:
        full = one(cv, benchmark=bm, detector="full")
        tp = one(cv, benchmark=bm, detector="task_prior")
        assert full["n_pairs"] == tp["n_pairs"] and full["n_within_pairs"] == tp["n_within_pairs"]
        npairs, nwith = base.as_int(full["n_pairs"]), base.as_int(full["n_within_pairs"])
        x = 1 - nwith / npairs
        xs.append(x)
        src = f"{F['CV']} (= results/audit_CV/metrics_summary.csv): {bm}, seen, q025, all, pooled"
        add(f"QA-RQ1-{sid}-XTASK", "pct0", f"{name} seen: share of the failure-success pairs of the pooled metric that "
            f"join two different tasks [{src}: 1 - n_within_pairs / n_pairs = 1 - {nwith} / {npairs} = {x!r}; "
            f"{ST_AUDIT}]", v=r_(x), np=npairs)
        add(f"QA-RQ1-{sid}-ACTPROBE", "level", f"{name} seen: ActProbe (detector full, 5-fold CV retrain), pooled "
            f"metric, mean of 3 training seeds [{src}, detector full, column mean = {full['mean']}; {ST_AUDIT}; "
            f"cross-validated retrain, not the published value]", v=full["mean"], np=npairs)
        add(f"QA-RQ1-{sid}-LOOKUP", "level", f"{name} seen: lookup table of per-task failure rates (task_prior), "
            f"pooled metric [{src}, detector task_prior, column value = {tp['value']}; {ST_AUDIT}]",
            v=tp["value"], np=npairs)
        g = float(full["mean"]) - float(tp["value"])
        gl.append(g)
        add(f"QA-RQ1-{sid}-GAP", "diff", f"{name} seen: ActProbe (seed mean) - lookup table, pooled metric [{src}: "
            f"mean(full) - value(task_prior) = {g!r}; {ST_AUDIT}; no interval for the seed mean; the intervals are "
            f"those of QA-RQ1-{sid}-GAPENS]", v=r_(g))
        b = one(boot, benchmark=bm, protocol="seen", metric="PAPER", seedset="ens", kind="diff",
                detector="full - task_prior")
        add(f"QA-RQ1-{sid}-GAPENS", "diff", f"{name} seen: ActProbe (ensemble of 3 seeds) - lookup table, pooled "
            f"metric, episode-bootstrap interval [{F['BOOT']}: {bm}, seen, PAPER, ens, diff, 'full - task_prior', "
            f"columns point, ep_lo, ep_hi = {b['point']}, {b['ep_lo']}, {b['ep_hi']}; {ST_AUDIT}; main.tex calls "
            f"the gap established only where the episode and the task intervals both exclude 0 (GR00T, OpenVLA)]",
            v=b["point"], lo=b["ep_lo"], hi=b["ep_hi"], np=b["n_pairs"])
        add(f"QA-RQ1-{sid}-GAPENS-TASK", "diff", f"as QA-RQ1-{sid}-GAPENS, task-cluster interval [{F['BOOT']}: same "
            f"row, columns task_lo, task_hi = {b['task_lo']}, {b['task_hi']}; {ST_AUDIT}]",
            v=b["point"], lo=b["task_lo"], hi=b["task_hi"], np=b["n_pairs"])
    add("QA-RQ1-XTASK-MIN", "pct0", f"smallest cross-task share over the five seen settings [{F['CV']}: min of the "
        f"QA-RQ1-*-XTASK values = {min(xs)!r}; {ST_AUDIT}]", v=r_(min(xs)))
    add("QA-RQ1-XTASK-MAX", "pct0", f"largest cross-task share over the five seen settings [{F['CV']}: max = "
        f"{max(xs)!r}; {ST_AUDIT}]", v=r_(max(xs)))
    ag = sorted(abs(g) for g in gl)
    add("QA-RQ1-LOOKUP-GAPMAX4", "level", f"fourth smallest |ActProbe (seed mean) - lookup table| over the five seen "
        f"settings, points: the bound of 'within ... in four of five settings' [{F['CV']}: sorted |gap| = "
        f"{[repr(a) for a in ag]}; {ST_AUDIT}; the gap is established above 0 on GR00T and OpenVLA "
        f"(QA-RQ1-GROOT-GAPENS, QA-RQ1-OPENVLA-GAPENS), so 'within' is not 'equal']", v=r_(ag[3]))
    nwi = sum(1 for a in ag if a <= ag[3])
    add("QA-RQ1-LOOKUP-NWITHIN", "count", f"seen settings whose |gap| is at most QA-RQ1-LOOKUP-GAPMAX4 [{F['CV']}; "
        f"{ST_AUDIT}]", v=nwi)
    folds = sorted({r["fold"] for r in rd("FOLD") if r["fold"].startswith("seen_")})
    add("QA-RQ1-N-FOLDS", "count", f"cross-validation folds of the re-evaluation of ActProbe's released data, seen "
        f"protocol [{F['FOLD']}: distinct fold values seen_* = {len(folds)}; {ST_DESC}]", v=len(folds))
    nse = {r["n_seeds"] for r in cv if r["detector"] == "full"}
    assert len(nse) == 1
    add("QA-RQ1-N-SEEDS", "count", f"training seeds averaged for ActProbe in the five-setting table [{F['CV']}: column "
        f"n_seeds, equal on all full rows = {min(nse)}; {ST_DESC}]", v=min(nse))
    # Resamples of the SmolVLA scene bootstrap: the interval column of the v3 main table, rows whose interval resamples
    # whole scenes within task (the replicated-scene study, the displaced-object reruns and the scene decomposition
    # state the same 2000 in audit/results/rep/summary.md, perturb/summary.md and rep_decomp/summary.md).
    nb = set()
    for r in rd("MAIN"):
        m = re.search(r"([0-9][0-9,]*) resamples", r["interval"])
        if m and "scenes resampled within task" in r["interval"]:
            nb.add(int(m.group(1).replace(",", "")))
    assert len(nb) == 1
    add("QA-N-BOOT", "count", f"bootstrap resamples of the SmolVLA scene bootstrap [{F['MAIN']}: column interval, all "
        f"rows that resample whole scenes within task = {min(nb)} resamples; the same number is stated in "
        f"audit/results/rep/summary.md, audit/results/perturb/summary.md, audit/results/rep_decomp/summary.md; "
        f"{ST_DESC}]", v=min(nb))
    add("QA-RQ1-N-SEEN", "count", f"seen settings of the cross-validated audit [{F['CV']}: benchmarks; {ST_DESC}]",
        v=len(SETTINGS))
    t1 = rd("T1M")
    g9 = "nine (original table: all but pi0.5-L unseen)"
    g7 = "nine without OpenVLA (7)"
    for i, grp, met, what in (("QA-RQ1-NINE-POOL", g9, "PAPER", "pooled metric (all pairs)"),
                              ("QA-RQ1-NINE-SAME", g9, "RUN", "same-task pairs of runs still running at the cutoff"),
                              ("QA-RQ1-SEVEN-SAME", g7, "RUN", "same-task pairs, the nine cells without the two "
                                                                "OpenVLA cells")):
        r = one(t1, group=grp, metric=met, window="cohort")
        src = f"{F['T1M']}: group '{grp}', metric {met}, window cohort"
        add(i + "-MEANDIFF", "diffp", f"ActProbe (ensemble) - STAC-Single, mean over the cells, {what} [{src}, column "
            f"diff_ens = {r['diff_ens']}; {ST_AUDIT}; no interval; 'no consistent advantage', not 'equal']",
            v=r["diff_ens"])
        add(i + "-NAHEAD", "count", f"cells in which ActProbe (ensemble) is ahead of STAC-Single, {what} [{src}, "
            f"column n_full_ahead_ens = {r['n_full_ahead_ens']}; {ST_AUDIT}]", v=r["n_full_ahead_ens"])
        add(i + "-NCELLS", "count", f"cells of the comparison [{src}, column n_cells = {r['n_cells']}; {ST_DESC}]",
            v=r["n_cells"])
    si = jl("SAFE")
    nsafe = sum(c[2] for c in si["bootstrap_cells"])
    assert nsafe == si["n_rollouts_actions_hashed"]
    add("QA-RQ1-SAFE-N-ROLLOUTS", "count", f"pi0-FAST rollouts released by SAFE (LIBERO-10) [{F['SAFE']}: "
        f"n_rollouts_actions_hashed = {nsafe} = sum of bootstrap_cells; {ST_DESC}]", v=nsafe)
    nsp = sum(1 for r in rd("MAIN") if re.fullmatch(r"S-SEEN-POOL-S\d", r["id"]))
    add("QA-RQ1-SAFE-N-SPLITS", "count", f"official SAFE splits averaged [{F['MAIN']}: rows S-SEEN-POOL-S0.."
        f"S{nsp - 1}; {ST_DESC}]", v=nsp)

    # ---------------------------------------------------------------- RQ2 (Sec. 3.2)
    for i, key, m in (("QA-RQ2-PEER-M1", "E_m1", 1), ("QA-RQ2-PEER-M4", "E_m4", 4)):
        r = one(rd("A2"), score=key)
        add(i, "level", f"same-task AUROC of the failure fraction of {m} other run(s) of the same scene used as the "
            f"score (no detector) [{F['A2']}: score {key}, columns auroc, init_lo, init_hi = {r['auroc']}, "
            f"{r['init_lo']}, {r['init_hi']}; {ST_REP}; interval: scenes resampled within task]",
            v=r["auroc"], lo=r["init_lo"], hi=r["init_hi"], np=base.as_int(r["n_pairs"]), ns=r["n_inits"],
            nt=base.as_int(r["n_tasks_with_pairs"]))
        add(i + "-M", "count", f"number of other runs used in {i} [{F['A2']}: column m = {r['m']}; {ST_DESC}]",
            v=r["m"])
    sd = rd("SD")
    D = {(r["detector"], r["q"], r["contrast"]): r for r in sd}

    def dq(det, q, c):
        hit = [r for (d_, q_, c_), r in D.items() if d_ == det and abs(float(q_) - q) < 1e-9 and c_ == c]
        assert len(hit) == 1, (det, q, c)
        return hit[0]

    for c_, q in (("13", 0.25), ("25", 0.5)):
        for con, what in (("a", "all same-task pairs"), ("c", "same-task pairs between two different scenes")):
            r = dq("stac_single", q, con)
            add(f"QA-RQ2-STAC-{con.upper()}-{c_}", "lvlp", f"STAC-Single, c = {c_}, {what} [{F['SD']} (= results/"
                f"rep_decomp/decomp_smolvla.csv): stac_single, deterministic, q {r['q']}, contrast {con}, columns "
                f"auroc, init_lo, init_hi = {r['auroc']}, {r['init_lo']}, {r['init_hi']} (points); {ST_REP}]",
                v=r["auroc"], lo=r["init_lo"], hi=r["init_hi"], np=base.as_int(r["n_pairs"]), ns=r["n_scenes"])
        r = dq("stac_single", q, "b-c")
        add(f"QA-RQ2-STAC-BMC-{c_}", "diffp", f"STAC-Single, c = {c_}: within one scene minus between scenes "
            f"[{F['SD']}: stac_single, q {r['q']}, contrast b-c, columns auroc, init_lo, init_hi = {r['auroc']}, "
            f"{r['init_lo']}, {r['init_hi']} (points); {ST_REP}; the drop is minus this value]",
            v=r["auroc"], lo=r["init_lo"], hi=r["init_hi"])
        ls = []
        for sid, det, stat in DECOMP_DET:
            a, b = dq(det, q, "a"), dq(det, q, "b")
            assert a["stat"] == stat and b["stat"] == stat
            s = 1 - (float(b["auroc"]) - 50) / (float(a["auroc"]) - 50)
            ls.append(s)
            add(f"QA-RQ2-LOST-{c_}-{sid}", "share", f"{det} ({stat}), c = {c_}: share of the above-chance part of the "
                f"same-task AUROC that is lost inside one scene, 1 - (b - 50) / (a - 50) [{F['SD']}: contrasts a = "
                f"{a['auroc']}, b = {b['auroc']}; = {s!r}; {ST_REP}; derived, no interval; for the learned probes "
                f"(a) uses same-fold-model pairs ({a['n_pairs']} pairs)]", v=r_(s))
        add(f"QA-RQ2-LOST-{c_}-MIN", "pct0", f"smallest QA-RQ2-LOST-{c_}-* over the five detectors [{F['SD']}: "
            f"{min(ls)!r}; {ST_REP}; derived, no interval]", v=r_(min(ls)))
        add(f"QA-RQ2-LOST-{c_}-MAX", "pct0", f"largest QA-RQ2-LOST-{c_}-* over the five detectors [{F['SD']}: "
            f"{max(ls)!r}; {ST_REP}; derived, no interval]", v=r_(max(ls)))
    a, b = dq("stac_single", 0.25, "a"), dq("stac_single", 0.25, "b")
    add("QA-RQ2-STAC-ABOVE-A-13", "lvlp", f"STAC-Single, c = 13, all same-task pairs: AUROC - 50, points [{F['SD']}: "
        f"contrast a, auroc - 50 = {float(a['auroc']) - 50!r}; {ST_REP}; derived]", v=r_(float(a["auroc"]) - 50))
    add("QA-RQ2-STAC-ABOVE-B-13", "lvlp", f"STAC-Single, c = 13, pairs inside one scene: AUROC - 50, points "
        f"[{F['SD']}: contrast b, auroc - 50 = {float(b['auroc']) - 50!r}; {ST_REP}; derived]",
        v=r_(float(b["auroc"]) - 50))
    add("QA-RQ2-N-DETECTORS", "count", f"detectors of the above-chance comparison (STAC-Single, ActProbe, ActProbe "
        f"action-only, SAFE-MLP, SAFE-LSTM) [{F['SD']}; {ST_DESC}]", v=len(DECOMP_DET))
    # displaced objects
    s0 = {r["level_um"]: r for r in rd("S0")}
    levs = ["0"] + [u for _, u, _ in PT_LEVELS]
    assert all(s0[u]["finished"] == s0[u]["planned"] and float(s0[u]["errors"]) == 0 for u in levs)
    nrun = sum(base.as_int(s0[u]["finished"]) for u in levs)
    add("QA-PT-N-RUNS", "count", f"reruns of the displaced-object campaign incl. the undisplaced rerun [{F['S0']}: "
        f"sum of finished over levels 0, 100, 1000, 3000, 10000 um = {nrun}; {ST_DESC}]", v=nrun)
    nsc = {base.as_int(s0[u]["finished"]) for u in levs}
    assert len(nsc) == 1
    add("QA-PT-N-SCENES", "count", f"scenes per displacement level [{F['S0']}: finished, equal on every level; "
        f"{ST_DESC}]", v=nsc.pop())
    add("QA-PT-N-LEVELS", "count", f"displacement levels without the undisplaced rerun [{F['S0']}; {ST_DESC}]",
        v=len(PT_LEVELS))
    s1 = {r["stat"]: r for r in rd("S1") if r["stat"]}
    f0 = base.as_int(s1["flip success->failure"]["count"]) + base.as_int(s1["flip failure->success"]["count"])
    n0 = base.as_int(s1["flip success->failure"]["n"])
    add("QA-PT-FLIP-0", "share", f"undisplaced rerun (same noise seed) against the original recording: share of "
        f"scenes whose outcome flips [{F['S1']}: rows 'flip success->failure' + 'flip failure->success', column count "
        f"= {f0} of n = {n0}; {ST_REP}]", v=r_(f0 / n0))
    add("QA-PT-FAIL-0", "share", f"failure rate of the undisplaced rerun [{F['S0']}: level_um 0, columns fail, "
        f"fail_init_lo, fail_init_hi = {s0['0']['fail']}, {s0['0']['fail_init_lo']}, {s0['0']['fail_init_hi']}; "
        f"{ST_REP}]", v=s0["0"]["fail"], lo=s0["0"]["fail_init_lo"], hi=s0["0"]["fail_init_hi"],
        ns=s0["0"]["scenes"])
    s2 = {r["level_um"]: r for r in rd("S2")}
    for sid, u, name in PT_LEVELS:
        r, z = s2[u], s0[u]
        add(f"QA-PT-FLIP-{sid}", "share", f"{name}: share of scenes whose outcome differs from the undisplaced rerun "
            f"with the same noise seed [{F['S2']}: level_um {u}, columns dis_vs_level0, init_lo, init_hi = "
            f"{r['dis_vs_level0']}, {r['dis_vs_level0_init_lo']}, {r['dis_vs_level0_init_hi']}; {ST_REP}]",
            v=r["dis_vs_level0"], lo=r["dis_vs_level0_init_lo"], hi=r["dis_vs_level0_init_hi"], ns=r["scenes"])
        add(f"QA-PT-FAIL-{sid}", "share", f"{name}: failure rate [{F['S0']}: level_um {u}, columns fail, fail_init_lo, "
            f"fail_init_hi = {z['fail']}, {z['fail_init_lo']}, {z['fail_init_hi']}; {ST_REP}]",
            v=z["fail"], lo=z["fail_init_lo"], hi=z["fail_init_hi"], ns=z["scenes"])
        add(f"QA-PT-FAILDIFF-{sid}", "diff", f"{name}: failure rate minus that of the undisplaced rerun, points "
            f"[{F['S0']}: level_um {u}, columns fail_minus_level0, init_lo, init_hi = {z['fail_minus_level0']}, "
            f"{z['fail_minus_level0_init_lo']}, {z['fail_minus_level0_init_hi']}; {ST_REP}]",
            v=z["fail_minus_level0"], lo=z["fail_minus_level0_init_lo"], hi=z["fail_minus_level0_init_hi"],
            ns=z["common_scenes"])
        add(f"QA-PT-FLIPMFRESH-{sid}", "diff", f"{name}: flip share minus the disagreement of the undisplaced rerun "
            f"with fresh-noise replicates (seeds 2-5), points [{F['S2']}: level_um {u}, columns dis_minus_fresh, "
            f"init_lo, init_hi = {r['dis_minus_fresh']}, {r['dis_minus_fresh_init_lo']}, "
            f"{r['dis_minus_fresh_init_hi']}; {ST_REP}]", v=r["dis_minus_fresh"], lo=r["dis_minus_fresh_init_lo"],
            hi=r["dis_minus_fresh_init_hi"], ns=r["scenes"])
    r = s2["100"]
    add("QA-PT-FLIPN-0P1", "count", f"0.1 mm: scenes whose outcome flips [{F['S2']}: level_um 100, flips_SF_vs_level0 "
        f"+ flips_FS_vs_level0 = {r['flips_SF_vs_level0']} + {r['flips_FS_vs_level0']}; {ST_REP}]",
        v=int(r["flips_SF_vs_level0"]) + int(r["flips_FS_vs_level0"]))
    add("QA-PT-FLIPSF-0P1", "count", f"0.1 mm: flips success -> failure [{F['S2']}: level_um 100, flips_SF_vs_level0; "
        f"{ST_REP}]", v=r["flips_SF_vs_level0"])
    add("QA-PT-FLIPFS-0P1", "count", f"0.1 mm: flips failure -> success [{F['S2']}: level_um 100, flips_FS_vs_level0; "
        f"{ST_REP}]", v=r["flips_FS_vs_level0"])
    fr = {(x["fresh_noise_level0_vs_s2_5"], x["fresh_noise_level0_vs_s2_5_init_lo"],
           x["fresh_noise_level0_vs_s2_5_init_hi"]) for x in s2.values()}
    assert len(fr) == 1
    fv, flo, fhi = fr.pop()
    add("QA-PT-FRESH", "share", f"undisplaced rerun against replicates with fresh noise seeds 2-5: mean share of "
        f"outcomes that differ (reference for the flip shares) [{F['S2']}: column fresh_noise_level0_vs_s2_5 and its "
        f"init interval = {fv}, {flo}, {fhi}, equal on all rows; {ST_REP}]", v=fv, lo=flo, hi=fhi)
    # time curve
    for w in CURVE_W:
        r = one(a4, window=w)
        if r["cut_steps"] in (early["cut_steps"], mid["cut_steps"]):
            continue  # printed by P2:G-stac-13 / P2:G-stac-25 (same value and interval; see ledger_A.csv)
        add(f"QA-TC-S{r['cut_steps']}", "level", f"STAC-Single, pairs inside one scene, running max over the first "
            f"{r['cut_calls']} calls ({r['cut_steps']} steps) [{F['A4']}: stac_single, ALL, E, window {w}, columns "
            f"share, init_lo, init_hi = {r['share']}, {r['init_lo']}, {r['init_hi']}; {ST_REP}; interval: scenes "
            f"resampled within task]", v=r["share"], lo=r["init_lo"], hi=r["init_hi"], np=r["n_pairs"],
            ns=r["n_inits"], nt=r["n_tasks"])

    # ---------------------------------------------------------------- Appendix B
    r = one(rd("LEV"), view="all", group="seen mean (5)", variant="stack_shrunk", reference="actprobe", metric="run25")
    add("QA-LEVELS-SAME-SEEN", "diffp", f"LEVELS (stack_shrunk) - retrained ActProbe, same-task AUROC at q .25, mean "
        f"of the five seen settings, points, task-cluster interval [{F['LEV']}: view all, group 'seen mean (5)', "
        f"reference actprobe, metric run25, columns diff, task_lo, task_hi = {r['diff']}, {r['task_lo']}, "
        f"{r['task_hi']} (episode interval {r['ep_lo']}, {r['ep_hi']}); {ST_LEV}]",
        v=r["diff"], lo=r["task_lo"], hi=r["task_hi"])
    dj = jl("DEC")
    add("QA-DELTA", "pts0", f"practical threshold delta of the pre-registered comparisons, points [{F['DEC']}: delta "
        f"= {dj['delta']}; {ST_PRE}]", v=dj["delta"])
    w = one(rd("WAM"), set="lwL_env7", role="main", protocol="B", kind="seen")
    src = f"{F['WAM']}: set lwL_env7, role main, protocol B, kind seen"
    add("QA-WAM-LW-STAC-SAME", "lvlp", f"Light-WAM rollouts, STAC-Single, same-task AUROC (points) [{src}, column "
        f"stac_same_task = {w['stac_same_task']}; {ST_WAM}; {w['n_failures']} failures in {w['n_episodes']} "
        f"episodes]", v=w["stac_same_task"])
    add("QA-WAM-LW-ACTPROBE-SAME", "lvlp", f"Light-WAM rollouts, ActProbe trained on them (5-fold CV, 3 seeds), "
        f"same-task AUROC (points) [{src}, column actprobe_same_task = {w['actprobe_same_task']}; {ST_WAM}]",
        v=w["actprobe_same_task"])
    add("QA-WAM-LW-SAME-DIFF", "diffp", f"Light-WAM: same-task ActProbe - STAC-Single, points, scene-group interval "
        f"[{src}, columns same_task_actprobe_minus_stac, _lo, _hi = {w['same_task_actprobe_minus_stac']}, "
        f"{w['same_task_actprobe_minus_stac_lo']}, {w['same_task_actprobe_minus_stac_hi']}; {ST_WAM}]",
        v=w["same_task_actprobe_minus_stac"], lo=w["same_task_actprobe_minus_stac_lo"],
        hi=w["same_task_actprobe_minus_stac_hi"])
    add("QA-WAM-LW-N-EPIS", "count", f"Light-WAM episodes [{src}, column n_episodes; {ST_DESC}]",
        v=base.as_int(w["n_episodes"]))
    add("QA-WAM-LW-N-FAIL", "count", f"Light-WAM failures [{src}, column n_failures; {ST_DESC}]",
        v=base.as_int(w["n_failures"]))

    ids = [e[0] for e in out]
    dup = sorted({x for x in ids if ids.count(x) > 1})
    assert not dup, f"duplicate id: {dup}"
    assert all(x.startswith(PREFIX) for x in ids)
    return out


def macros(ents) -> list:
    res = []
    for id_, kind, raw, com in ents:
        res.append((id_, "v", fmt(kind, raw["v"]), com))
        assert (raw["lo"] == "") == (raw["hi"] == ""), id_
        if raw["lo"] != "":
            res.append((id_, "lo", fmt(kind, raw["lo"]), com))
            res.append((id_, "hi", fmt(kind, raw["hi"]), com))
        for f in ("np", "ns", "nt"):
            t = v4.count_text(raw[f])
            if t is not None:
                res.append((id_, f, t, com))
    return res


HEAD = r"""% qa_numbers.tex -- MACHINE-WRITTEN by complementarity/scripts/rqa_report_numbers.py; do not edit by hand.
% Regenerate: python3 -B complementarity/scripts/rqa_report_numbers.py   (self-test: add --check)
% docs/report/qa_numbers.tex and docs/poster/qa_numbers.tex are byte-identical.
% Number ledger, part A (docs/experiments/15_four_questions/ledger_A.md, ledger_A.csv): numbers of the team draft
% (abstract, Secs. 1, 2, 3.1, 3.2, App. B) that no existing macro prints. Each comment gives the source table, the
% row key, the column, the unrounded value and the status. Statuses: the earlier audit, the replicated-scene study,
% LEVELS and the world-action-model study keep the wording of the previous report (exploratory, not pre-specified);
% counts and design constants are descriptive. No reading word belongs to a level of its own.
%SRC%% Formats: level / lvlp AUROC points, 1 decimal; diff / diffp signed points; share percent 1 decimal; pct0 whole
% percent; count integer; pts0 whole points. Rounded once from the unrounded value.
% Input after v3_numbers.tex, which defines \VthreeDef, \V, \Vci, \Vlo, \Vhi, \Vnp, \Vns, \Vnt.
\ifcsname QaNumbersLoaded\endcsname\endinput\fi
\ifcsname VthreeNumbersLoaded\endcsname\else
  \errmessage{qa_numbers.tex: input v3_numbers.tex first}\fi
\expandafter\def\csname QaNumbersLoaded\endcsname{}
"""


def sha(rel: str) -> str:
    return hashlib.sha256((REPO / rel).read_bytes()).hexdigest()


def render(ms) -> str:
    src = "".join(f"% Source: {F[k]} (sha256 {sha(F[k])})\n" for k in F)
    buf = io.StringIO()
    buf.write(HEAD.replace("%SRC%", src))
    last = None
    for id_, f, text, com in ms:
        c = ""
        if id_ != last:
            c = " % " + re.sub(r"\s+", " ", com).replace("\\", "/")
            last = id_
        buf.write(f"\\VthreeDef{{{id_}}}{{{f}}}{{{text}}}{c}\n")
    buf.write("\\endinput\n")
    return buf.getvalue()


def other_files() -> list:
    return sorted(p for p in (REPO / "docs/report").glob("*numbers*.tex") if p.name != Path(OUTS[0]).name)


def old_ids() -> set:
    ids = set()
    for p in other_files():
        ids |= {k[0] for k in v4.defined(p.read_text(encoding="utf-8"))}
    return ids


# ------------------------------------------------------------------------------------------------ --check
def independent() -> dict:
    """Second code path: positional csv.reader, json, '%.nf' formatting, derived values by other formulas."""
    def table(key):
        with open(REPO / F[key], newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        h = {c: n for n, c in enumerate(rows[0])}
        return [{c: x[n] for c, n in h.items()} if len(x) == len(h) else None for x in rows[1:]]

    def cnt(n):
        return "{:,}".format(int(float(n))).replace(",", "{,}")

    def p1(x):
        return "%.1f" % x

    def sg(x):
        s = "%.1f" % abs(x)
        return "$" + (s if x == 0 else ("-" if x < 0 else "+") + s) + "$"

    def pc(x):
        return "%.0f\\%%" % (100 * x)

    def sh(x):
        return "%.1f\\%%" % (100 * x)

    out = {}

    def put(i, **kw):
        for k, v in kw.items():
            out[(i, k)] = v

    with open(REPO / F["DSC"], encoding="utf-8") as f:
        dsc = json.load(f)
    put("QA-N-RUNS-ALL", v=cnt(dsc["status"]["campaign1"]["finished"] + dsc["status"]["campaign2"]["finished"]))
    acc = {r["item"]: r for r in table("ACC")}
    for i, item in (("QA-N-RUNS-EXCL", "episodes excluded from E"), ("QA-N-RUNS-E", "E episodes"),
                    ("QA-N-FAIL-E", "E failures"), ("QA-N-SCENES-E", "E initial states (scenes)"),
                    ("QA-N-SCENES-5RUNS", "scenes with 5 E episodes"), ("QA-N-SCENES-6RUNS", "scenes with 6 E episodes")):
        put(i, v=cnt(acc[item]["expected"]))
    a2 = {r["score"]: r for r in table("A2")}
    put("QA-N-TASKS-E", v=cnt(a2["E_m1"]["n_tasks_with_pairs"]))
    k = [r for r in table("K") if r["scope"].endswith("KITCHEN_SCENE8_put_both_moka_pots_on_the_stove")]
    n = int(k[0]["n_replicates"])
    obs = {int(r["k"]): int(r["observed"]) for r in k}
    put("QA-MOKA-N-SCENES", v=cnt(sum(obs.values())))
    put("QA-MOKA-N-RUNS", v=cnt(n))
    put("QA-MOKA-ALWAYS-SUCC", v=cnt(obs[0]))
    put("QA-MOKA-ALWAYS-FAIL", v=cnt(obs[n]))
    put("QA-MOKA-MIXED", v=cnt(sum(obs.values()) - obs[0] - obs[n]))
    a4 = {r["window"]: r for r in table("A4") if r["detector"] == "stac_single" and r["fail_type"] == "ALL"
          and r["pairs"] == "E"}
    put("QA-CUT-EARLY-STEPS", v=cnt(a4["q=0.25"]["cut_steps"]))
    put("QA-CUT-EARLY-CALLS", v=cnt(a4["q=0.25"]["cut_calls"]))
    put("QA-CUT-MID-STEPS", v=cnt(a4["q=0.50"]["cut_steps"]))
    put("QA-CUT-MID-CALLS", v=cnt(a4["q=0.50"]["cut_calls"]))
    rp = int(a4["50 steps"]["cut_steps"]) // int(a4["50 steps"]["cut_calls"])
    put("QA-REPLAN-STEPS", v=cnt(rp))
    put("QA-STEP-LIMIT", v=cnt(max(dsc["n_calls_limit"]) * rp))
    with open(REPO / F["REPRO"], encoding="utf-8") as f:
        rep = json.load(f)
    md = max(abs(x["published"] - (x["bundled"][0] + x["bundled"][1] + x["bundled"][2]) / 3) for x in rep)
    assert all(len(x["bundled"]) == 3 for x in rep)
    put("QA-RQ1-REPRO-N", v=cnt(len(rep)))
    put("QA-RQ1-REPRO-MAXDIFF", v=p1(md))
    cv = [r for r in table("CV") if r]
    boot = [r for r in table("BOOT") if r]
    xs, gl = [], []
    for sid, bm, _ in SETTINGS:
        full = [r for r in cv if r["benchmark"] == bm and r["detector"] == "full"][0]
        tp = [r for r in cv if r["benchmark"] == bm and r["detector"] == "task_prior"][0]
        x = (float(full["n_pairs"]) - float(full["n_within_pairs"])) / float(full["n_pairs"])
        xs.append(x)
        put(f"QA-RQ1-{sid}-XTASK", v=pc(x), np=cnt(full["n_pairs"]))
        put(f"QA-RQ1-{sid}-ACTPROBE", v=p1(100 * float(full["mean"])), np=cnt(full["n_pairs"]))
        put(f"QA-RQ1-{sid}-LOOKUP", v=p1(100 * float(tp["value"])), np=cnt(full["n_pairs"]))
        s3 = (float(full["seed0"]) + float(full["seed1"]) + float(full["seed2"])) / 3
        assert abs(s3 - float(full["mean"])) < 1e-12
        g = float(full["mean"]) - float(tp["mean"])
        gl.append(g)
        put(f"QA-RQ1-{sid}-GAP", v=sg(100 * g))
        b = [r for r in boot if r["benchmark"] == bm and r["protocol"] == "seen" and r["metric"] == "PAPER"
             and r["seedset"] == "ens" and r["detector"] == "full - task_prior"][0]
        put(f"QA-RQ1-{sid}-GAPENS", v=sg(100 * float(b["point"])), lo=sg(100 * float(b["ep_lo"])),
            hi=sg(100 * float(b["ep_hi"])), np=cnt(b["n_pairs"]))
        put(f"QA-RQ1-{sid}-GAPENS-TASK", v=sg(100 * float(b["point"])), lo=sg(100 * float(b["task_lo"])),
            hi=sg(100 * float(b["task_hi"])), np=cnt(b["n_pairs"]))
    put("QA-RQ1-XTASK-MIN", v=pc(sorted(xs)[0]))
    put("QA-RQ1-XTASK-MAX", v=pc(sorted(xs)[-1]))
    ag = sorted(map(abs, gl))
    put("QA-RQ1-LOOKUP-GAPMAX4", v=p1(100 * ag[-2]))
    put("QA-RQ1-LOOKUP-NWITHIN", v=cnt(len(ag) - 1))
    put("QA-RQ1-N-FOLDS", v=cnt(max(int(r["fold"].split("_")[1]) for r in table("FOLD") if r["fold"].startswith("seen")) + 1))
    put("QA-RQ1-N-SEEDS", v=cnt(sum(1 for c in ("seed0", "seed1", "seed2", "seed3") if c in cv[0] and cv[0][c] != "")))
    nbc = [int(x.split(" resamples")[0].split()[-1].replace(",", "")) for x in
           (r["interval"] for r in table("MAIN") if r) if "scenes resampled within task" in x]
    assert nbc and min(nbc) == max(nbc)
    put("QA-N-BOOT", v=cnt(nbc[0]))
    put("QA-RQ1-N-SEEN", v=cnt(len({r["benchmark"] for r in cv})))
    t1 = [r for r in table("T1M") if r]
    for i, grp, met in (("QA-RQ1-NINE-POOL", "nine (original table: all but pi0.5-L unseen)", "PAPER"),
                        ("QA-RQ1-NINE-SAME", "nine (original table: all but pi0.5-L unseen)", "RUN"),
                        ("QA-RQ1-SEVEN-SAME", "nine without OpenVLA (7)", "RUN")):
        r = [x for x in t1 if x["group"] == grp and x["metric"] == met and x["window"] == "cohort"][0]
        put(i + "-MEANDIFF", v=sg(float(r["diff_ens"])))
        put(i + "-NAHEAD", v=cnt(int(r["n_cells"]) - int(r["n_stac_ahead_ens"])))
        put(i + "-NCELLS", v=cnt(r["n_cells"]))
    with open(REPO / F["SAFE"], encoding="utf-8") as f:
        si = json.load(f)
    put("QA-RQ1-SAFE-N-ROLLOUTS", v=cnt(si["n_rollouts_actions_hashed"]))
    put("QA-RQ1-SAFE-N-SPLITS", v=cnt(len({r["id"] for r in table("MAIN") if r and r["id"].startswith("S-SEEN-POOL-S")})))
    for i, key in (("QA-RQ2-PEER-M1", "E_m1"), ("QA-RQ2-PEER-M4", "E_m4")):
        r = a2[key]
        put(i, v=p1(100 * float(r["auroc"])), lo=p1(100 * float(r["init_lo"])), hi=p1(100 * float(r["init_hi"])),
            np=cnt(r["n_pairs"]), ns=cnt(r["n_inits"]), nt=cnt(r["n_tasks_with_pairs"]))
        put(i + "-M", v=cnt(r["m"]))
    sd = [r for r in table("SD") if r]

    def dq(det, q, c):
        return [r for r in sd if r["detector"] == det and abs(float(r["q"]) - q) < 1e-9 and r["contrast"] == c][0]

    for c_, q in (("13", 0.25), ("25", 0.5)):
        for con in ("a", "c"):
            r = dq("stac_single", q, con)
            put(f"QA-RQ2-STAC-{con.upper()}-{c_}", v=p1(float(r["auroc"])), lo=p1(float(r["init_lo"])),
                hi=p1(float(r["init_hi"])), np=cnt(r["n_pairs"]), ns=cnt(r["n_scenes"]))
        r = dq("stac_single", q, "b-c")
        put(f"QA-RQ2-STAC-BMC-{c_}", v=sg(float(r["auroc"])), lo=sg(float(r["init_lo"])), hi=sg(float(r["init_hi"])))
        ls = []
        for sid, det, _ in DECOMP_DET:
            a, b = float(dq(det, q, "a")["auroc"]), float(dq(det, q, "b")["auroc"])
            s = (a - b) / (a - 50)
            ls.append(s)
            put(f"QA-RQ2-LOST-{c_}-{sid}", v=sh(s))
        put(f"QA-RQ2-LOST-{c_}-MIN", v=pc(min(ls)))
        put(f"QA-RQ2-LOST-{c_}-MAX", v=pc(max(ls)))
    put("QA-RQ2-STAC-ABOVE-A-13", v=p1(float(dq("stac_single", 0.25, "a")["auroc"]) - 50))
    put("QA-RQ2-STAC-ABOVE-B-13", v=p1(float(dq("stac_single", 0.25, "b")["auroc"]) - 50))
    put("QA-RQ2-N-DETECTORS", v=cnt(len({r["detector"] for r in sd})))
    s0 = {r["level_um"]: r for r in table("S0") if r}
    lv = [u for u in s0 if u.isdigit()]
    put("QA-PT-N-RUNS", v=cnt(sum(float(s0[u]["finished"]) for u in lv)))
    put("QA-PT-N-SCENES", v=cnt(s0["0"]["scenes"]))
    put("QA-PT-N-LEVELS", v=cnt(len(lv) - 1))
    s1 = [r for r in table("S1") if r and r["stat"].startswith("flip")]
    put("QA-PT-FLIP-0", v=sh(sum(float(r["count"]) for r in s1) / float(s1[0]["n"])))
    z = s0["0"]
    put("QA-PT-FAIL-0", v=sh(float(z["fail"])), lo=sh(float(z["fail_init_lo"])), hi=sh(float(z["fail_init_hi"])),
        ns=cnt(z["scenes"]))
    s2 = {r["level_um"]: r for r in table("S2") if r}
    for sid, u, _ in PT_LEVELS:
        r, z = s2[u], s0[u]
        put(f"QA-PT-FLIP-{sid}", v=sh(float(r["dis_vs_level0"])), lo=sh(float(r["dis_vs_level0_init_lo"])),
            hi=sh(float(r["dis_vs_level0_init_hi"])), ns=cnt(r["scenes"]))
        put(f"QA-PT-FAIL-{sid}", v=sh(float(z["fail"])), lo=sh(float(z["fail_init_lo"])),
            hi=sh(float(z["fail_init_hi"])), ns=cnt(z["scenes"]))
        put(f"QA-PT-FAILDIFF-{sid}", v=sg(100 * float(z["fail_minus_level0"])),
            lo=sg(100 * float(z["fail_minus_level0_init_lo"])), hi=sg(100 * float(z["fail_minus_level0_init_hi"])),
            ns=cnt(z["common_scenes"]))
        put(f"QA-PT-FLIPMFRESH-{sid}", v=sg(100 * float(r["dis_minus_fresh"])),
            lo=sg(100 * float(r["dis_minus_fresh_init_lo"])), hi=sg(100 * float(r["dis_minus_fresh_init_hi"])),
            ns=cnt(r["scenes"]))
    r = s2["100"]
    put("QA-PT-FLIPN-0P1", v=cnt(round(float(r["dis_vs_level0"]) * float(r["scenes"]))))
    put("QA-PT-FLIPSF-0P1", v=cnt(r["flips_SF_vs_level0"]))
    put("QA-PT-FLIPFS-0P1", v=cnt(r["flips_FS_vs_level0"]))
    put("QA-PT-FRESH", v=sh(float(r["fresh_noise_level0_vs_s2_5"])),
        lo=sh(float(r["fresh_noise_level0_vs_s2_5_init_lo"])), hi=sh(float(r["fresh_noise_level0_vs_s2_5_init_hi"])))
    for w in CURVE_W:
        r = a4[w]
        if w in ("q=0.25", "q=0.50"):
            continue
        put(f"QA-TC-S{r['cut_steps']}", v=p1(100 * float(r["share"])), lo=p1(100 * float(r["init_lo"])),
            hi=p1(100 * float(r["init_hi"])), np=cnt(r["n_pairs"]), ns=cnt(r["n_inits"]), nt=cnt(r["n_tasks"]))
    r = [x for x in table("LEV") if x and x["view"] == "all" and x["group"] == "seen mean (5)"
         and x["variant"] == "stack_shrunk" and x["reference"] == "actprobe" and x["metric"] == "run25"][0]
    put("QA-LEVELS-SAME-SEEN", v=sg(float(r["diff"])), lo=sg(float(r["task_lo"])), hi=sg(float(r["task_hi"])))
    with open(REPO / F["DEC"], encoding="utf-8") as f:
        put("QA-DELTA", v="%.0f" % (100 * json.load(f)["delta"]))
    w = [x for x in table("WAM") if x and x["set"] == "lwL_env7" and x["role"] == "main" and x["protocol"] == "B"
         and x["kind"] == "seen"][0]
    put("QA-WAM-LW-STAC-SAME", v=p1(float(w["stac_same_task"])))
    put("QA-WAM-LW-ACTPROBE-SAME", v=p1(float(w["actprobe_same_task"])))
    put("QA-WAM-LW-SAME-DIFF", v=sg(float(w["same_task_actprobe_minus_stac"])),
        lo=sg(float(w["same_task_actprobe_minus_stac_lo"])), hi=sg(float(w["same_task_actprobe_minus_stac_hi"])))
    put("QA-WAM-LW-N-EPIS", v=cnt(w["n_episodes"]))
    put("QA-WAM-LW-N-FAIL", v=cnt(w["n_failures"]))
    return out


def check_curve() -> int:
    """data/stac_time_curve.csv equals the six A4 rows (unrounded strings)."""
    with open(REPO / TCURVE, newline="", encoding="utf-8") as f:
        cur = list(csv.DictReader(f))
    a4 = {r["window"]: r for r in base.read_csv(F["A4"]) if r["detector"] == "stac_single"
          and r["fail_type"] == "ALL" and r["pairs"] == "E"}
    assert [c["window"] for c in cur] == CURVE_W, [c["window"] for c in cur]
    for c in cur:
        r = a4[c["window"]]
        for a, b in (("step", "cut_steps"), ("calls", "cut_calls"), ("n_pairs", "n_pairs"), ("n_scenes", "n_inits"),
                     ("n_tasks", "n_tasks"), ("auroc", "share"), ("ci_lo", "init_lo"), ("ci_hi", "init_hi"),
                     ("task_lo", "task_lo"), ("task_hi", "task_hi")):
            assert c[a] == r[b], (c["window"], a, c[a], r[b])
    return len(cur)


def check() -> int:
    want = render(macros(entries()))
    texts = [(REPO / p).read_bytes() for p in OUTS]
    for p, t in zip(OUTS, texts):
        assert t.decode("utf-8") == want, f"{p} is stale; regenerate"
    assert texts[0] == texts[1], "report and poster copies differ"
    got = v4.defined(want)
    ref = independent()
    miss = sorted(set(ref) - set(got))
    extra = sorted(set(got) - set(ref))
    diff = sorted(k for k in set(ref) & set(got) if ref[k] != got[k])
    for k in diff[:20]:
        print("DIFF", k, got[k], ref[k])
    assert not miss and not extra and not diff, (miss[:5], extra[:5], diff[:5])
    nc = check_curve()
    old = old_ids()
    new_ids = {k[0] for k in got}
    coll = sorted(old & new_ids)
    assert not coll, f"ids defined in another macro file: {coll[:10]}"
    print(f"--check: {len(got)} macros for {len(new_ids)} ids re-derived on a second code path, all equal; both files "
          f"current and byte-identical; {TCURVE} ({nc} rows) equals A4_matched_pairs.csv; no id shared with "
          f"{', '.join(p.name for p in other_files())} ({len(old)} ids)")
    return 0


def main(argv) -> int:
    if "--check" in argv:
        return check()
    ms = macros(entries())
    txt = render(ms)
    coll = sorted(old_ids() & {m[0] for m in ms})
    assert not coll, f"ids defined in another macro file: {coll[:10]}"
    for p in OUTS:
        (REPO / p).write_text(txt, encoding="utf-8")
    print(f"wrote {' and '.join(OUTS)}: {len(ms)} macros for {len({m[0] for m in ms})} ids")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
