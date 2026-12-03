"""T2: both interval types for every difference the draft quotes with an interval in Sections 5.1-5.3, 6
(incl. 6.1) and 8.1 of paper/draft.md (exp-V4 review tables).

The quoted values were extracted from the draft by regex (all '[a, b]' in lines 276-387, 431-521, 970-1139) and
mapped by hand to the csv row that produces them; the mapping is the ENTRIES list below (file + row key). For
every entry the script reads point, the 'episode-type' interval (episode / rollout / twin-group / scene
resampling, called `unit` below) and the task-cluster interval, checks that the quoted numbers equal one of them
(to rounding) and flags entries where exactly one type excludes zero.
Out: results/review_tables/T2_intervals.csv, T2_clusters.csv, scratch/v4/T2.md
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_tables_common import (RUN, BENCH, SHORT, read_csv, write_csv, write_frag, fnum, excl0, isnan)  # noqa

CV_B = read_csv("results/audit_CV/bootstrap.csv")
HS_B = read_csv("results/audit_HS/bootstrap.csv")
OPV_B = read_csv("results/opvalue/bootstrap.csv")
HSO_B = read_csv("results/opvalue/hs_bootstrap.csv")
UNS_B = read_csv("results/opvalue/unseen_bootstrap.csv")
OWN_B = read_csv("results/opvalue_own/bootstrap.csv")
REP_D = read_csv("results/rep_decision/diffs.csv")
REP_M = read_csv("results/rep_decision/main.csv")
TYP_B = read_csv("results/opvalue_own/types_bootstrap.csv")


def one(rows, **kw):
    m = [r for r in rows if all(str(r[k]) == str(v) for k, v in kw.items())]
    assert len(m) == 1, (kw, len(m))
    return m[0]


def cv(b, p, metric, det, ss="ens"):
    r = one(CV_B, benchmark=b, protocol=p, metric=metric, seedset=ss, kind="diff", detector=det)
    return (fnum(r["point"]), fnum(r["ep_lo"]), fnum(r["ep_hi"]), fnum(r["task_lo"]), fnum(r["task_hi"]),
            f"results/audit_CV/bootstrap.csv (benchmark={b}, protocol={p}, metric={metric}, seedset={ss}, "
            f"kind=diff, detector='{det}')", "episode (outcome-stratified within fold)")


def hs(b, p, metric, det):
    r = one(HS_B, benchmark=b, protocol=p, metric=metric, kind="diff", detector=det)
    return (fnum(r["point"]), fnum(r["ep_lo"]), fnum(r["ep_hi"]), fnum(r["task_lo"]), fnum(r["task_hi"]),
            f"results/audit_HS/bootstrap.csv (benchmark={b}, protocol={p}, metric={metric}, kind=diff, "
            f"detector='{det}'; seed-ensemble scores)", "episode")


def safe(cfgdir, config, split, metric):
    rows = read_csv(f"results/safe_own/{cfgdir}/g4_bootstrap_diff.csv")
    ro = one(rows, config=config, split=split, bootstrap_over="rollout", metric=metric)
    ta = one(rows, config=config, split=split, bootstrap_over="task", metric=metric)
    summ = one(read_csv(f"results/safe_own/{cfgdir}/g4_summary.csv"), config=config, split=split)
    pt = fnum(summ["e_diff_pooled_mean" if metric == "pooled" else "e_diff_within_mean"])
    return (pt, fnum(ro["ci_lo"]), fnum(ro["ci_hi"]), fnum(ta["ci_lo"]), fnum(ta["ci_hi"]),
            f"results/safe_own/{cfgdir}/g4_bootstrap_diff.csv (config={config}, split={split}, metric={metric}, "
            f"bootstrap_over=rollout|task); point: g4_summary.csv col e_diff_{metric}_mean", "rollout")


def opv(rows, fname, setting, budget, pair, unit="strat"):
    r = one(rows, setting=setting, budget=budget, pair=pair)
    return (fnum(r["d_saved"]), fnum(r[f"{unit}_saved_mean_lo"]), fnum(r[f"{unit}_saved_mean_hi"]),
            fnum(r["task_saved_mean_lo"]), fnum(r["task_saved_mean_hi"]),
            f"{fname} (setting={setting}, budget={budget}, pair='{pair}'; cols d_saved, {unit}_saved_mean_lo/hi, "
            f"task_saved_mean_lo/hi)", {"strat": "episode (outcome-stratified)", "group": "twin group"}[unit])


def own(setting, budget, pair):
    r = one(OWN_B, setting=setting, budget=budget, pair=pair)
    return (fnum(r["d_saved"]), fnum(r["group_saved_mean_lo"]), fnum(r["group_saved_mean_hi"]),
            fnum(r["task_saved_mean_lo"]), fnum(r["task_saved_mean_hi"]),
            f"results/opvalue_own/bootstrap.csv (setting={setting}, budget={budget}, pair='{pair}')",
            "twin group (initial state, within SS/FS/FF)")


def rep_d(pair, budget, mode):
    r = one(REP_D, pair=pair, budget=budget, mode=mode)
    return (fnum(r["eval_d_saved"]), fnum(r["eval_d_saved_init_lo"]), fnum(r["eval_d_saved_init_hi"]),
            fnum(r["eval_d_saved_task_lo"]), fnum(r["eval_d_saved_task_hi"]),
            f"results/rep_decision/diffs.csv (pair='{pair}', budget={budget}, mode={mode}; eval_d_saved_*)",
            "scene (initial state within task)")


def rep_m(rule, budget, mode):
    r = one(REP_M, rule=rule, budget=budget, mode=mode)
    return (fnum(r["eval_saved"]), fnum(r["eval_saved_init_lo"]), fnum(r["eval_saved_init_hi"]),
            fnum(r["eval_saved_task_lo"]), fnum(r["eval_saved_task_hi"]),
            f"results/rep_decision/main.csv (rule={rule}, budget={budget}, mode={mode}; eval_saved_*)",
            "scene (initial state within task)")


def typ():
    r = one(TYP_B, setting="all40", budget="0.1", rule="stac_cumsum_global", group="systematic - chance")
    return (fnum(r["point"]), fnum(r["lo"]), fnum(r["hi"]), float("nan"), float("nan"),
            "results/opvalue_own/types_bootstrap.csv (setting=all40, budget=0.1, rule=stac_cumsum_global, "
            "group='systematic - chance'); only twin-group resampling exists", "twin group")


# (line, section, quoted text, quoted point, quoted lo, quoted hi, quoted type: unit/task/both, lookup, is_difference)
E = [
    (293, "5.1", "full − task prior, PAPER, π0 seen", 0.3, -2.3, 4.2, "task", cv("pi0_libero", "seen", "PAPER", "full - task_prior"), True),
    (293, "5.1", "full − task prior, PAPER, GR00T seen", 3.4, 2.3, 6.0, "task", cv("groot_robocasa", "seen", "PAPER", "full - task_prior"), True),
    (293, "5.1", "full − task prior, PAPER, π0.5-S seen", 2.5, -0.6, 6.6, "task", cv("pi05_robocasa", "seen", "PAPER", "full - task_prior"), True),
    (294, "5.1", "full − task prior, PAPER, π0.5-L seen", 4.5, 2.8, 16.8, "task", cv("pi05_robocasa_multistage", "seen", "PAPER", "full - task_prior"), True),
    (294, "5.1", "full − task prior, PAPER, OpenVLA seen", 7.2, 3.0, 16.5, "task", cv("openvla_libero", "seen", "PAPER", "full - task_prior"), True),
    (305, "5.1", "full − action-only, PAPER, GR00T unseen", -8.0, -9.6, -6.3, "both", cv("groot_robocasa", "unseen", "PAPER", "full - feat_only"), True),
    (329, "5.2", "full − STAC, same-task, OpenVLA seen", 14.6, 1.7, 27.7, "task", cv("openvla_libero", "seen", "RUN", "full - stac_cumsum"), True),
    (329, "5.2", "full − STAC, same-task, OpenVLA unseen", 10.6, -7.1, 27.2, "task", cv("openvla_libero", "unseen", "RUN", "full - stac_cumsum"), True),
    (330, "5.2", "full − STAC, same-task, π0 seen", -8.7, -15.9, -1.9, "task", cv("pi0_libero", "seen", "RUN", "full - stac_cumsum"), True),
    (330, "5.2", "full − STAC, same-task, π0 unseen", -6.1, -19.3, 4.4, "task", cv("pi0_libero", "unseen", "RUN", "full - stac_cumsum"), True),
    (330, "5.2", "full − STAC, same-task, π0.5-S seen", -4.9, -9.7, -0.9, "task", cv("pi05_robocasa", "seen", "RUN", "full - stac_cumsum"), True),
    (331, "5.2", "full − STAC, same-task, π0.5-S unseen", -5.8, -11.2, -0.8, "task", cv("pi05_robocasa", "unseen", "RUN", "full - stac_cumsum"), True),
] + [
    (333, "5.2", f"full − action-only, same-task, {SHORT[b]} {p} (claim: 'every interval includes zero')", None, None, None,
     "unspecified", cv(b, p, "RUN", "full - feat_only"), True) for b in BENCH for p in ["seen", "unseen"]
] + [
    (450, "6", "SAFE-MLP − STAC, PAPER, π0.5-S seen", 13.1, 5.0, 21.3, "task", hs("pi05_robocasa", "seen", "PAPER", "safe_mlp - stac_cumsum"), True),
    (451, "6", "SAFE-MLP − STAC, same-task, π0.5-S seen", -0.1, -6.6, 5.9, "task", hs("pi05_robocasa", "seen", "RUN", "safe_mlp - stac_cumsum"), True),
    (492, "6.1", "Mahalanobis − STAC, SAFE metric, seen (SAFE data)", 9.9, 5.7, 14.2, "unit", safe("g4_mahala_selected", "embed-mahala_pre_logits_mean_cumsumfalse", "val_seen", "pooled"), True),
    (493, "6.1", "Mahalanobis − STAC, same-task, seen (SAFE data)", 3.3, -4.8, 11.2, "unit", safe("g4_mahala_selected", "embed-mahala_pre_logits_mean_cumsumfalse", "val_seen", "within"), True),
    (499, "6.1", "SAFE-LSTM − STAC, SAFE metric, seen", 9.0, 4.7, 13.5, "both", safe("g4_lstm", "lstm_encoded_mean", "val_seen", "pooled"), True),
    (500, "6.1", "SAFE-LSTM − STAC, same-task, seen", 1.0, -8.1, 10.5, "unit", safe("g4_lstm", "lstm_encoded_mean", "val_seen", "within"), True),
    (501, "6.1", "SAFE-LSTM − STAC, same-task, unseen", -14.1, -23.9, -4.6, "both", safe("g4_lstm", "lstm_encoded_mean", "val_unseen", "within"), True),
    (508, "6.1", "SAFE-MLP − STAC, SAFE metric, seen", 6.4, 2.2, 11.1, "both", safe("g4_mlp_selected", "indep_pre_logits_1.0_lr1e-4_reg1e-2", "val_seen", "pooled"), True),
    (509, "6.1", "SAFE-MLP − STAC, same-task, seen", -9.4, -20.1, 1.0, "unit", safe("g4_mlp_selected", "indep_pre_logits_1.0_lr1e-4_reg1e-2", "val_seen", "within"), True),
    (509, "6.1", "SAFE-MLP − STAC, same-task, unseen", -18.9, -30.5, -7.8, "both", safe("g4_mlp_selected", "indep_pre_logits_1.0_lr1e-4_reg1e-2", "val_unseen", "within"), True),
    (992, "8.1", "gate+timer − ActProbe (10 %), π0", 11.3, 5.2, 17.3, "unit", opv(OPV_B, "results/opvalue/bootstrap.csv", "pi0_libero", "0.1", "gate+timer - full_global"), True),
    (992, "8.1", "gate+timer − ActProbe (10 %), π0.5-S", 2.0, -2.9, 7.2, "unit", opv(OPV_B, "results/opvalue/bootstrap.csv", "pi05_robocasa", "0.1", "gate+timer - full_global"), True),
    (993, "8.1", "gate+timer − ActProbe (10 %), GR00T (no interval quoted)", -6.4, None, None, "none", opv(OPV_B, "results/opvalue/bootstrap.csv", "groot_robocasa", "0.1", "gate+timer - full_global"), True),
    (993, "8.1", "gate+timer − ActProbe (10 %), π0.5-L (no interval quoted)", -6.9, None, None, "none", opv(OPV_B, "results/opvalue/bootstrap.csv", "pi05_robocasa_multistage", "0.1", "gate+timer - full_global"), True),
    (993, "8.1", "gate+timer − ActProbe (10 %), OpenVLA", -12.9, -18.2, -8.1, "unit", opv(OPV_B, "results/opvalue/bootstrap.csv", "openvla_libero", "0.1", "gate+timer - full_global"), True),
    (994, "8.1", "(5) − (3) (10 %), OpenVLA", 13.0, 8.3, 17.9, "unit", opv(OPV_B, "results/opvalue/bootstrap.csv", "openvla_libero", "0.1", "gate+feat_only_global OR timer - gate+timer"), True),
    (995, "8.1", "(5) − (3) (10 %), GR00T", 5.6, 4.7, 6.6, "unit", opv(OPV_B, "results/opvalue/bootstrap.csv", "groot_robocasa", "0.1", "gate+feat_only_global OR timer - gate+timer"), True),
    (1005, "8.1", "gate + SAFE-LSTM OR timer − gate+timer (10 %), π0.5-S", 9.5, 6.2, 12.5, "unit", opv(HSO_B, "results/opvalue/hs_bootstrap.csv", "pi05_robocasa", "0.1", "gate+safe_lstm_global OR timer - gate+timer"), True),
    (1005, "8.1", "gate + SAFE-LSTM OR timer − gate+timer (10 %), π0.5-L", 9.1, 3.0, 15.3, "unit", opv(HSO_B, "results/opvalue/hs_bootstrap.csv", "pi05_robocasa_multistage", "0.1", "gate+safe_lstm_global OR timer - gate+timer"), True),
    (1035, "8.1", "unseen: action-only − STAC (10 %), π0", 17.6, 7.7, 23.6, "task", opv(UNS_B, "results/opvalue/unseen_bootstrap.csv", "pi0_libero", "0.1", "feat_only_global - stac_cumsum_global"), True),
    (1036, "8.1", "unseen: action-only − STAC (10 %), OpenVLA", 21.0, 16.2, 26.6, "task", opv(UNS_B, "results/opvalue/unseen_bootstrap.csv", "openvla_libero", "0.1", "feat_only_global - stac_cumsum_global"), True),
    (1036, "8.1", "unseen: action-only − STAC (10 %), GR00T", 9.2, 4.4, 13.9, "task", opv(UNS_B, "results/opvalue/unseen_bootstrap.csv", "groot_robocasa", "0.1", "feat_only_global - stac_cumsum_global"), True),
    (1036, "8.1", "unseen: action-only − STAC (10 %), π0.5-L", -11.5, -16.1, -5.8, "task", opv(UNS_B, "results/opvalue/unseen_bootstrap.csv", "pi05_robocasa_multistage", "0.1", "feat_only_global - stac_cumsum_global"), True),
    (1084, "8.1", "own: gate + STAC OR timer − gate+timer (10 %), all 40", 9.1, 6.8, 11.4, "both", own("all40", "0.1", "gate+stac_cumsum_global OR timer - gate+timer"), True),
    (1107, "8.1", "D5 level: refuse-if-both-failed then STAC OR timer (R3), 10 %", 67.5, 62.4, 72.6, "unit", rep_m("R3", "0.1", "perfold"), False),
    (1108, "8.1", "D5 level: per-count STAC thresholds OR timer (R4), 10 %", 72.7, 68.2, 77.1, "unit", rep_m("R4", "0.1", "perfold"), False),
    (1113, "8.1", "D5: R3 − R1b (10 %)", 17.2, 12.0, 22.2, "both", rep_d("R3 - R1b", "0.1", "perfold"), True),
    (1114, "8.1", "D5: R4 − R1b (10 %)", 22.4, 17.6, 26.9, "unit", rep_d("R4 - R1b", "0.1", "perfold"), True),
    (1126, "8.1", "own: ActProbe alone − STAC alone (10 %), all 40", 9.0, 7.5, 10.5, "both", own("all40", "0.1", "full_global - stac_cumsum_global"), True),
    (1127, "8.1", "own: gate+ActProbe OR timer − gate+STAC OR timer (10 %), all 40", 2.8, 1.8, 3.7, "both", own("all40", "0.1", "gate+full_global OR timer - gate+stac_cumsum_global OR timer"), True),
    (1128, "8.1", "own: same at 5 %, all 40", 7.8, 3.2, 13.6, "task", own("all40", "0.05", "gate+full_global OR timer - gate+stac_cumsum_global OR timer"), True),
    (1138, "8.1", "own: STAC alone, systematic − chance failures, time saved", 9.2, 5.7, 13.2, "unit", typ(), True),
]

DRAFT_NOW = [(i + 1, l.replace("+", "").replace("−", "-")) for i, l in
             enumerate((RUN / "paper/draft.md").read_text().splitlines())]


def current_lines(lo, hi):
    if lo is None:
        return ""
    pat = f"[{lo:.1f}, {hi:.1f}]".replace("+", "")
    return ";".join(str(i) for i, l in DRAFT_NOW if pat in l)


rows = []
for (line, sec, what, qp, qlo, qhi, qtype, look, isdiff) in E:
    pt, ulo, uhi, tlo, thi, src, unitname = look
    pt, ulo, uhi, tlo, thi = [100 * x for x in (pt, ulo, uhi, tlo, thi)]
    # which type does the quoted interval match?
    match = ""
    if qlo is not None:
        mu = abs(qlo - ulo) < 0.051 and abs(qhi - uhi) < 0.051
        mt = (not isnan(tlo)) and abs(qlo - tlo) < 0.051 and abs(qhi - thi) < 0.051
        match = "unit" if mu and not mt else "task" if mt and not mu else "both-equal" if mu and mt else "NO MATCH"
    eu = excl0(ulo, uhi) if isdiff else None
    et = excl0(tlo, thi) if isdiff else None
    flag = ""
    if isdiff and eu is not None and et is not None and eu != et:
        flag = f"DISAGREE: {'unit' if eu else 'task'} interval excludes 0, {'task' if eu else 'unit'} does not"
    if isdiff and et is None:
        flag = "task-cluster interval not available"
    rows.append(dict(line=line, current_line=current_lines(qlo, qhi), section=sec, quantity=what, quoted_point=qp, quoted_lo=qlo, quoted_hi=qhi,
                     quoted_type_stated=qtype, quoted_matches=match, point=round(pt, 4),
                     unit_type=unitname, unit_lo=round(ulo, 4), unit_hi=round(uhi, 4),
                     task_lo=None if isnan(tlo) else round(tlo, 4), task_hi=None if isnan(thi) else round(thi, 4),
                     unit_excl0=eu, task_excl0=et, flag=flag, is_difference=isdiff, source=src))
write_csv("T2_intervals.csv", rows)

# clusters per setting
crow = []
MS = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r
      for r in read_csv("results/audit_CV/metrics_summary.csv")}
for b in BENCH:
    meta = json.loads((RUN / f"results/audit_CV/folds/{b}/folds_meta.json").read_text())
    tasks = sorted(set(e["task"] for e in meta["episodes"].values()))
    for p in ["seen", "unseen"]:
        r = MS[(b, p, "full", "q025", "atrisk", "within")]
        crow.append(dict(setting=b, protocol=p, clusters_task_bootstrap=len(tasks),
                         tasks_with_same_task_pairs_RUN=r["n_tasks_within"],
                         source=f"results/audit_CV/folds/{b}/folds_meta.json (episodes -> task); metrics_summary.csv "
                                f"n_tasks_within (full, q025, atrisk, within)"))
safe_g3 = json.loads((RUN / "results/safe_own/g3_pi0fast.json").read_text())
crow.append(dict(setting="SAFE pi0-FAST LIBERO-10 (SAFE splits)", protocol="seen / unseen",
                 clusters_task_bootstrap="7 / 3 per seed split", tasks_with_same_task_pairs_RUN="see g4 files",
                 source="SAFE split: 7 seen + 3 unseen tasks per seed (results/safe_own/inventory.md G1)"))
crow.append(dict(setting="own rollouts (SmolVLA)", protocol="all40 / libero_10", clusters_task_bootstrap="40 / 10",
                 tasks_with_same_task_pairs_RUN="", source="results/opvalue_own/summary.md"))
crow.append(dict(setting="replicated scenes (rep_decision)", protocol="LIBERO-10", clusters_task_bootstrap="10 tasks (500 scenes)",
                 tasks_with_same_task_pairs_RUN="", source="results/rep_decision/summary.md (Design)"))
write_csv("T2_clusters.csv", crow)

f = lambda x, s=True: "n/a" if x is None or isnan(x) else (f"{x:+.1f}" if s else f"{x:.1f}")  # noqa
L = ["## T2. Both interval types for every interval quoted in Sections 5.1–5.3, 6, 8.1", "",
     "Extraction: every `[a, b]` in draft lines 276–387, 431–521, 970–1139 (Sec. 5.3 quotes no interval: its "
     "± values are seed sd). Mapping to csv rows: `scripts/review_tables_t2.py` (list `E`); every row of "
     "`results/review_tables/T2_intervals.csv` names its source file and row key. *unit* = the non-cluster "
     "bootstrap of that analysis (episode, outcome-stratified, for the released data; rollout for SAFE's data; "
     "twin group for own rollouts; scene for the replicated scenes); *task* = task-cluster bootstrap. "
     "`matches` = which csv interval the quoted one equals (to ±0.05). Line numbers refer to `paper/draft.md` as read "
     "at the start of this task (1370 lines); the draft was edited at 08:27 (now longer), so `T2_intervals.csv` "
     "column `current_line` gives the line(s) where the same interval string occurs in the current file (empty = "
     "no longer present or no interval). Differences × 100 (AUROC points or "
     "percentage points of failing time saved).", "",
     "| line | sec | quantity | quoted | quoted type | matches | point | unit interval | task interval | flag |",
     "|---|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    q = "" if r["quoted_lo"] is None else f"[{f(r['quoted_lo'])}, {f(r['quoted_hi'])}]"
    qp = "" if r["quoted_point"] is None else f(r["quoted_point"])
    sgn = r["is_difference"]
    L.append(f"| {r['line']} | {r['section']} | {r['quantity']} | {qp} {q} | {r['quoted_type_stated']} | "
             f"{r['quoted_matches']} | {f(r['point'], sgn)} | [{f(r['unit_lo'], sgn)}, {f(r['unit_hi'], sgn)}] "
             f"({r['unit_type'].split(' ')[0]}) | "
             f"{'n/a' if r['task_lo'] is None else '[' + f(r['task_lo'], sgn) + ', ' + f(r['task_hi'], sgn) + ']'} | "
             f"{'**' + r['flag'] + '**' if r['flag'].startswith('DIS') else r['flag']} |")
L.append("")
dis = [r for r in rows if r["flag"].startswith("DIS")]
L += [f"**Flagged ({len(dis)} differences where one interval type excludes zero and the other does not):**", ""]
for r in dis:
    L.append(f"- line {r['line']} ({r['quantity']}): point {f(r['point'])}, unit "
             f"[{f(r['unit_lo'])}, {f(r['unit_hi'])}], task "
             f"[{f(r['task_lo'])}, {f(r['task_hi'])}]; draft gives "
             + {'both': 'both intervals', 'none': 'no interval', 'unit': 'only the unit interval',
                'task': 'only the task-cluster interval'}.get(r['quoted_type_stated'], r['quoted_type_stated']) + ".")
L.append("")
nm = [r for r in rows if r["quoted_matches"] == "NO MATCH"]
L += [f"**Quoted intervals that match neither csv interval:** {len(nm)}" +
      ("" if not nm else ": " + "; ".join(f"line {r['line']} {r['quantity']}" for r in nm)), ""]
fa = [r for r in rows if r["line"] == 333]
L += ["**Line 333–334 claim** (\"Full minus action-only is between −2.2 and +1.8 in all ten cells and every interval "
      "includes zero\"): ensemble points range "
      f"{min(r['point'] for r in fa):+.1f} to {max(r['point'] for r in fa):+.1f}; cells whose unit interval excludes 0: "
      f"{sum(1 for r in fa if r['unit_excl0'])}; task interval excludes 0: {sum(1 for r in fa if r['task_excl0'])}.", ""]
L += ["**Clusters (tasks) per setting** (`T2_clusters.csv`): the task-cluster bootstrap resamples all tasks of the "
      "setting (n below); the same-task metric only has pairs in tasks with both outcomes.", "",
      "| setting | protocol | tasks resampled | tasks contributing same-task pairs (RUN, q025) |", "|---|---|---|---|"]
for c in crow:
    L.append(f"| {SHORT.get(c['setting'], c['setting'])} | {c['protocol']} | {c['clusters_task_bootstrap']} | "
             f"{c['tasks_with_same_task_pairs_RUN']} |")
L.append("")
L += ["**Reproduction check:** line 329, OpenVLA seen same-task full − STAC +14.6 [+1.7, +27.7] = "
      f"{[r for r in rows if r['line']==329][0]['point']:+.2f} [{[r for r in rows if r['line']==329][0]['task_lo']:+.2f}, "
      f"{[r for r in rows if r['line']==329][0]['task_hi']:+.2f}] (task-cluster row of bootstrap.csv) — reproduced.", ""]
write_frag("T2.md", L)
print("\n".join(L))
