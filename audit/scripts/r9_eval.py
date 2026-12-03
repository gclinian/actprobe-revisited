"""[exp-R9S] The ONE test-fold evaluation of the round-9 variants promoted by DR-E2 (prediction Q57, registered at 3270588):
d18b_stack (STAC-Single stacked with the 3-seed d18b_gru_task ensemble) and d9_gbt_hsmean32 (all_gbt + 32 running-mean
hidden-state components), frozen as screened (src/method_own/variants_r9.py registry entries, unchanged).

Built on scripts/e3_eval.py (IMPORTED, not modified): guards, build_folds, our_scores (the fit of all_gbt: VR.make(name)
.fit(train ids of the fold, e3_screen.Ctx(prot, k)), scored on val + test + the test part's campaign-2 LIBERO-10
replicates), load_scores / save_scores, panel (+ replicate_panel), frontier, with_prior, snap. Module-level settings of
e3_eval changed AT RUNTIME only: REFS (differences to stac_single, all_gbt, actprobe, safe_lstm), FR_REFS (frontier against
gate + timer + {actprobe, safe_lstm, stac_single, all_gbt} alarm and gate + timer), and metrics.Boot during the
independent-draw panel.

  source env.sh; export CUDA_VISIBLE_DEVICES=""
  nice -n 15 python -B scripts/r9_eval.py --dry-run-guard          checks only: guards, folds, reference score files'
                                                                   keys against the folds (no feature / label of an episode
                                                                   is read; fold construction reads the campaign-1 outcome
                                                                   table, as e3_eval.py --dry-run-guard does)
  nice -n 15 python -B scripts/r9_eval.py --selftest               whole code path on DEVELOPMENT data (lock guard ON):
                                                                   (1) pseudo-folds = the screen's parts (train = the
                                                                   screen's fit set, test = part j): the two variants
                                                                   fitted with the run's function reproduce the screen's
                                                                   scores and panel numbers; (2) panel (both draw schemes),
                                                                   frontier, matched pairs vs all_gbt, Q57 table and the
                                                                   writers on pseudo references; scratch output
  nice -n 15 python -B scripts/r9_eval.py --token <HEAD hash>      THE run (refused unless token = HEAD and the evaluation
                                                                   code is unchanged against HEAD; refused if
                                                                   results/method_own/eval_r9/RESULT.json or RUN_STARTED.json
                                                                   exists; --resume with the same token loads saved scores)
  python -B scripts/r9_eval.py --report                            re-render the md files from RESULT.json

THE run, in order: guards; RUN_STARTED.json; store without lock (test folds include the locked episodes); reference rows
loaded from results/method_own/eval/scores/ and CHECKED against results/method_own/eval/RESULT.json (panel, replicate,
frontier: every common number; abort if max |diff| > 1e-9) BEFORE any variant is fitted; the two variants fitted per
(row, fold) in <= 6 worker processes, scores saved to eval_r9/scores/<row>.npz; panel with coupled draws (registered) and
with independent draws per suite (scripts/boot_run.py 'perm' scheme: suite i > 0 takes the registered 2,000 draws in the
order default_rng(20261121 + i).permutation; LIBERO-10 unchanged; frontier draws as registered); frontier; matched pairs
against all_gbt; RESULT.json; eval_r9.md; r9_eval_report.md (Q57 as numbers).
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pickle  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import e3_eval as E  # noqa: E402  (import only; main() behind its __main__ guard)
from method_own import metrics as MO  # noqa: E402
from method_own import protocol as PR  # noqa: E402
from method_own import repset as RS  # noqa: E402
from method_own import store as ST  # noqa: E402
from method_own import variants as VR  # noqa: E402
from method_own import variants_r9 as V9  # noqa: E402,F401  (registers the round-9 variants)

OUT = RUN / "results/method_own/eval_r9"
REFD = RUN / "results/method_own/eval"
VARIANTS = ["d18b_stack", "d9_gbt_hsmean32"]
REF_FILES = {"stac_single": "stac_single", "lookup": "lookup", "all_gbt": "all_gbt", "all_stack": "all_stack",
             "actprobe": "actprobe_ens", "safe_lstm": "safe_lstm_ens"}
REP_FILES = {"actprobe": "actprobe_ens_replicates", "safe_lstm": "safe_lstm_ens_replicates"}
PERM_SEED = 20261121
N_WORK = 6
CODE_PATHS = ["scripts/r9_eval.py", "scripts/e3_eval.py", "scripts/e3_screen.py", "src/method_own",
              "scripts/opv_analysis2.py", "scripts/opv_analysis.py", "scripts/rep_common.py"]
E.REFS = ["stac_single", "all_gbt", "actprobe", "safe_lstm"]
E.FR_REFS = ["actprobe", "safe_lstm", "stac_single", "all_gbt", "gate_timer"]
ORIG_BOOT = MO.Boot
G = {}


class PermBoot(ORIG_BOOT):
    """Independent draws per suite (boot_run.py 'perm'): a single-suite cell of suite i > 0 takes the registered draws in
    the order default_rng(PERM_SEED + i).permutation(B); LIBERO-10 and multi-suite cells unchanged."""

    def __init__(self, scene_task, n_boot=MO.N_BOOT, seed=MO.BOOT_SEED):
        super().__init__(scene_task, n_boot, seed)
        suites = sorted({G["task_suite"][t] for t in scene_task.values()})
        if len(suites) == 1:
            si = E.SUITES.index(suites[0])
            if si:
                p = np.random.default_rng(PERM_SEED + si).permutation(self.B)
                self.Wi, self.Wt = self.Wi[p], self.Wt[p]


def panel_both(rows, folds, eps_all, locked, inE, rep_rows, log, lockfold_suffix=f"_{PR.LOCK_FOLD}"):
    G["task_suite"] = {e["task"]: e["suite"] for e in eps_all.values()}
    MO.Boot = ORIG_BOOT
    Rc, repc = E.panel(rows, folds, eps_all, locked, True, inE, lockfold_suffix=lockfold_suffix, rep_rows=rep_rows,
                       log=log)
    MO.Boot = PermBoot
    try:
        Ri, repi = E.panel(rows, folds, eps_all, locked, True, inE, lockfold_suffix=lockfold_suffix, rep_rows=rep_rows,
                           log=log)
    finally:
        MO.Boot = ORIG_BOOT
    return Rc, repc, Ri, repi


def rep_vs_gbt(rows, folds, eps_all, locked, inE, lockfold_suffix=f"_{PR.LOCK_FOLD}"):
    """Matched pairs etc. of the variants against all_gbt: e3_eval.replicate_panel with all_gbt's scores in the
    'stac_single' slot (its d_stac_single_* = difference to all_gbt)."""
    src = {"stac_single": rows["all_gbt"]}
    src.update({v: rows[v] for v in VARIANTS if v in rows})
    return E.replicate_panel(src, folds, eps_all, locked, False, inE, lockfold_suffix, rep_rows={})


# ---------------------------------------------------------------------------------------------- fitting
def _fit_worker(job):
    name, f = job
    c0 = time.process_time()
    S = E.our_scores(name, {f: G["folds"][f]}, G["eps_all"])
    return name, f, S[f], time.process_time() - c0


def fit_rows(names, folds, eps_all, log, nwork=N_WORK):
    import multiprocessing as mp
    G.update(folds=folds, eps_all=eps_all)
    E._G.update(folds=folds, eps_all=eps_all)
    jobs = [(n, f) for n in names for f in sorted(folds)]
    jobs.sort(key=lambda j: (j[0] != "d18b_stack", j[0] != "d9_gbt_hsmean32"))
    out = {n: {} for n in names}
    cpu = {n: 0.0 for n in names}
    with mp.get_context("fork").Pool(min(nwork, len(jobs))) as pool:
        for name, f, S, c in pool.imap_unordered(_fit_worker, jobs):
            out[name][f] = S
            cpu[name] += c
            log(f"  fitted {name} {f} ({c:.0f} CPU-s)")
    return out, cpu


# ---------------------------------------------------------------------------------------------- reference check
def _cmp(a, b, path, acc):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) & set(b):
            _cmp(a[k], b[k], f"{path}/{k}", acc)
    elif isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            _cmp(x, y, f"{path}[{i}]", acc)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        x, y = float(a), float(b)
        if math.isnan(x) and math.isnan(y):
            return
        acc["n"] += 1
        d = abs(x - y) if not (math.isnan(x) or math.isnan(y)) else math.inf
        if d > acc["max"]:
            acc["max"], acc["where"] = d, path


def jsonable(x):
    return json.loads(json.dumps(x, default=lambda v: v.tolist() if hasattr(v, "tolist") else str(v)))


def ref_check(Rc, repc, fr, reg, rows):
    acc_p = dict(n=0, max=0.0, where=None)
    acc_r = dict(n=0, max=0.0, where=None)
    acc_f = dict(n=0, max=0.0, where=None)
    for row in rows:
        _cmp(jsonable(Rc[row]), reg["panel"][row], f"panel/{row}", acc_p)
        if isinstance(repc.get(row), dict) and isinstance(reg["replicate"].get(row), dict):
            _cmp(jsonable(repc[row]), reg["replicate"][row], f"replicate/{row}", acc_r)
    for prot in fr:
        for view in fr[prot]:
            for row in rows:
                if row in fr[prot][view] and row in reg["frontier"][prot][view]:
                    _cmp(jsonable(fr[prot][view][row]), reg["frontier"][prot][view][row], f"frontier/{prot}/{view}/{row}",
                         acc_f)
    return dict(panel=acc_p, replicate=acc_r, frontier=acc_f)


def load_refs(folds):
    rows = {r: E.load_scores(REFD / "scores" / f"{fn}.npz") for r, fn in REF_FILES.items()}
    rep = {r: E.load_scores(REFD / "scores" / f"{fn}.npz") for r, fn in REP_FILES.items()}
    return rows, rep


def key_check(rows, rep, folds, eps_keys_c2):
    """label-free: every reference row has scores for exactly val + test (+ our rows: campaign-2 replicates of the test
    part) of every fold; replicate files cover only seen folds."""
    out = {}
    for r, S in rows.items():
        bad = []
        for f, fx in folds.items():
            need = set(fx["val"]) | set(fx["test"])
            have = set(S.get(f, {}))
            if not need <= have:
                bad.append(f"{f}: missing {len(need - have)}")
            extra = have - need
            if extra and not E.is_probe(r) and not extra <= eps_keys_c2:
                bad.append(f"{f}: {len(extra - eps_keys_c2)} unexpected keys")
        out[r] = bad or "ok"
    for r, S in rep.items():
        out[f"{r}_replicates"] = dict(folds=sorted(S), n_keys=sum(len(v) for v in S.values()))
    return out


# ---------------------------------------------------------------------------------------------- Q57
def q57(res):
    P = res["panel_ind"]
    F = res["frontier"]
    RG = res["rep_vs_gbt"]
    m = lambda row, prot: P[row][prot]["all"]["mean4"]  # noqa: E731
    fm = lambda row, prot: F[prot]["all"][row]["mean4"]  # noqa: E731
    out = []

    def add(part, row, qty, val, ci, rng, ins):
        out.append(dict(part=part, row=row, quantity=qty, value=val, task_ci=ci, range=rng,
                        reading="inside" if ins else "outside"))
    x = m("d18b_stack", "seen")
    v, c = x["d_stac_single_run25"], x["d_stac_single_run25_task_ci"]
    add("a", "d18b_stack", "same-task q.25 - STAC-Single, seen", v, c, "-1.5 to +2.5, task interval includes 0",
        -1.5 <= v <= 2.5 and c[0] <= 0 <= c[1])
    y = fm("d18b_stack", "seen")["vs_all_gbt"]
    add("b", "d18b_stack", "frontier 3-12 % vs gate+timer+all_gbt alarm, seen", y["primary"], y["primary_task_ci"],
        "-5 to 0", -5 <= y["primary"] <= 0)
    for prot in ("seen", "unseen"):
        x = m("d9_gbt_hsmean32", prot)
        add("c", "d9_gbt_hsmean32", f"same-task q.25 - all_gbt, {prot}", x["d_all_gbt_run25"], x["d_all_gbt_run25_task_ci"],
            "|d| <= 1.5", abs(x["d_all_gbt_run25"]) <= 1.5)
        y = fm("d9_gbt_hsmean32", prot)["vs_all_gbt"]
        add("c", "d9_gbt_hsmean32", f"frontier vs gate+timer+all_gbt alarm, {prot}", y["primary"], y["primary_task_ci"],
            "-3.5 to +1", -3.5 <= y["primary"] <= 1)
    for v_ in VARIANTS:
        y = fm(v_, "seen")["vs_actprobe"]
        add("d", v_, "frontier vs gate+timer+ActProbe alarm, seen", y["primary"], y["primary_task_ci"],
            "not above with task interval excluding 0", not y["primary_task_ci"][0] > 0)
    for v_ in VARIANTS:
        y = fm(v_, "unseen")["vs_actprobe"]
        add("e", v_, "frontier vs gate+timer+ActProbe alarm, unseen", y["primary"], y["primary_task_ci"], ">= +3",
            y["primary"] >= 3)
    scan = []
    for v_ in VARIANTS:
        for prot in ("seen", "unseen"):
            x = m(v_, prot)
            for k in ("run25", "run50", "paper", "paper_prior"):
                scan.append((v_, f"{prot} {k}", x[f"d_all_gbt_{k}"], x[f"d_all_gbt_{k}_task_ci"]))
            y = fm(v_, prot)["vs_all_gbt"]
            for k in ("primary", "at5", "at10"):
                scan.append((v_, f"{prot} frontier {k}", y[k], y[f"{k}_task_ci"]))
        r = RG[v_]["all"]
        for which in ("within", "all", "between"):
            for k in (25, 50):
                scan.append((v_, f"matched-pair panel {which}{k}", r[f"d_stac_single_{which}{k}"],
                             r[f"d_stac_single_{which}{k}_task_ci"]))
    above = [s for s in scan if s[3][0] > 0]
    add("f", "both", f"quantities with d all_gbt > 0 and task lower end > 0 (of {len(scan)} scanned)", len(above),
        [None, None], "none", not above)
    return out, scan, above


# ---------------------------------------------------------------------------------------------- writers
def _f(x, s=False, nd=1):
    if x is None or isinstance(x, str) or (isinstance(x, float) and not math.isfinite(x)):
        return "–"
    return f"{x:+.{nd}f}" if s else f"{x:.{nd}f}"


def _ci(c, nd=1):
    if not c or c[0] is None or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in c):
        return ""
    return f" [{c[0]:+.{nd}f}, {c[1]:+.{nd}f}]"


TABLE_ROWS = ["d18b_stack", "d9_gbt_hsmean32", "all_gbt", "all_stack", "stac_single", "actprobe", "safe_lstm", "lookup"]


def write_eval_md(res, path):
    P, F, RP = res["panel_ind"], res["frontier"], res["replicate_ind"]
    L = [f"# Test-fold evaluation of the round-9 promoted variants (Q57; scripts/r9_eval.py) — all tables", "",
         f"Token {res['meta']['token']}, {res['meta']['date']}. Panel intervals: INDEPENDENT draws per suite (boot_run "
         "'perm'); frontier intervals as registered. [scenes] [tasks]. Guards: " + "; ".join(res["meta"]["guards"]), ""]
    for prot in ("seen", "unseen"):
        for view in E.VIEWS:
            L += [f"## {prot} folds, view {view} (four-suite mean)", "",
                  "| row | paper | paper + prior | run25 | d STAC [scene] [task] | d all_gbt [scene] [task] | d ActProbe [scene] [task] | run50 | d STAC q.50 [task] | far sd / max |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
            for row in TABLE_ROWS:
                mm = P.get(row, {}).get(prot, {}).get(view, {}).get("mean4")
                if not mm:
                    continue
                dd = lambda rn, k="run25": (f"{_f(mm.get(f'd_{rn}_{k}'), True)}{_ci(mm.get(f'd_{rn}_{k}_scene_ci'))}"  # noqa: E731
                                            f"{_ci(mm.get(f'd_{rn}_{k}_task_ci'))}")
                L.append(f"| {row} | {_f(mm.get('paper'))} | {_f(mm.get('paper_prior'))} | {_f(mm.get('run25'))} | "
                         f"{dd('stac_single')} | {dd('all_gbt')} | {dd('actprobe')} | {_f(mm.get('run50'))} | "
                         f"{_f(mm.get('d_stac_single_run50'), True)}{_ci(mm.get('d_stac_single_run50_task_ci'))} | "
                         f"{_f(mm.get('far_sd'))} / {_f(mm.get('far_max'))} |")
            L.append("")
        L += [f"## {prot} folds, view all, per suite", "",
              "| row | " + " | ".join(f"{s.replace('libero_', '')} run25 / run50 / paper / paper+prior / far sd" for s in E.SUITES) + " |",
              "|---|" + "---|" * 4]
        for row in TABLE_ROWS:
            c = P.get(row, {}).get(prot, {}).get("all", {})
            if not c:
                continue
            L.append(f"| {row} | " + " | ".join(
                f"{_f(c[s].get('run25'))} / {_f(c[s].get('run50'))} / {_f(c[s].get('paper'))} / {_f(c[s].get('paper_prior'))} / {_f(c[s].get('far_sd'))}"
                for s in E.SUITES) + " |")
        L.append("")
    L += ["## Matched pairs inside a scene (LIBERO-10 exact replicates, seen folds, view all)", "",
          "| row | within q.25 [scene] [task] | d STAC [scene] [task] | d all_gbt [scene] [task] | d ActProbe [scene] [task] | all q.25 | between q.25 | within − between [scene] | within q.50 | pairs |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for row in TABLE_ROWS:
        x = RP.get(row)
        if not isinstance(x, dict) or "all" not in x:
            continue
        x = x["all"]
        g = res["rep_vs_gbt"].get(row, {}).get("all", {}) if row in VARIANTS else {}
        L.append(f"| {row} | {_f(x['within25'])}{_ci(x.get('within25_scene_ci'))}{_ci(x.get('within25_task_ci'))} | "
                 f"{_f(x.get('d_stac_single_within25'), True)}{_ci(x.get('d_stac_single_within25_scene_ci'))}{_ci(x.get('d_stac_single_within25_task_ci'))} | "
                 + (f"{_f(g.get('d_stac_single_within25'), True)}{_ci(g.get('d_stac_single_within25_scene_ci'))}{_ci(g.get('d_stac_single_within25_task_ci'))}" if g else "–")
                 + f" | {_f(x.get('d_actprobe_within25'), True)}{_ci(x.get('d_actprobe_within25_scene_ci'))}{_ci(x.get('d_actprobe_within25_task_ci'))} | "
                 f"{_f(x['all25'])} | {_f(x['between25'])} | {_f(x['w_minus_b25'], True)}{_ci(x.get('w_minus_b25_scene_ci'))} | "
                 f"{_f(x['within50'])} | {x['within25_pairs']} |")
    L.append("")
    L += ["## DR-M5 frontier, four-suite mean (mean difference over realised loss 3–12 %, at 5 %, at 10 %) [scene] [task]", ""]
    for prot in ("seen", "unseen"):
        for view in E.VIEWS:
            d = F.get(prot, {}).get(view, {})
            if not d:
                continue
            L += [f"### {prot}, view {view}", "",
                  "| row | level | vs +ActProbe | vs +SAFE-LSTM | vs +STAC-Single | vs +all_gbt | vs gate+timer | at 5 % vs ActProbe | at 10 % vs ActProbe | at 5 % vs all_gbt | at 10 % vs all_gbt |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
            for row in TABLE_ROWS:
                mm = d.get(row, {}).get("mean4")
                if not mm:
                    continue
                g = lambda rn, k="primary": (f"{_f(mm.get(f'vs_{rn}', {}).get(k), True)}{_ci(mm.get(f'vs_{rn}', {}).get(f'{k}_scene_ci'))}"  # noqa: E731
                                             f"{_ci(mm.get(f'vs_{rn}', {}).get(f'{k}_task_ci'))}")
                L.append(f"| {row} | {_f(mm['level'])} | {g('actprobe')} | {g('safe_lstm')} | {g('stac_single')} | "
                         f"{g('all_gbt')} | {g('gate_timer')} | {g('actprobe', 'at5')} | {g('actprobe', 'at10')} | "
                         f"{g('all_gbt', 'at5')} | {g('all_gbt', 'at10')} |")
            L.append("")
        L += [f"Per suite, {prot}, view all: frontier level / vs ActProbe / vs all_gbt (primary)", "",
              "| row | " + " | ".join(s.replace("libero_", "") for s in E.SUITES) + " |", "|---|" + "---|" * 4]
        for row in TABLE_ROWS:
            d = F.get(prot, {}).get("all", {}).get(row, {})
            if not d:
                continue
            L.append(f"| {row} | " + " | ".join(
                f"{_f(d[s].get('level'))} / {_f(d[s].get('vs_actprobe', {}).get('primary'), True)} / "
                f"{_f(d[s].get('vs_all_gbt', {}).get('primary'), True)}" for s in E.SUITES if s in d) + " |")
        L.append("")
    path.write_text("\n".join(L) + "\n")


def write_report(res, path, result_md5):
    P, Pc, F, RP = res["panel_ind"], res["panel_cpl"], res["frontier"], res["replicate_ind"]
    rows_q, scan, above = q57(res)
    L = ["# Q57: the one test-fold evaluation of d18b_stack and d9_gbt_hsmean32 ([exp-R9S])", "",
         f"Run token `{res['meta']['token']}`, {res['meta']['date']} ({res['meta']['seconds']:.0f} s). `RESULT.json` md5 "
         f"`{result_md5}`. Prediction Q57 registered at 3270588 before any test-fold number of these variants. Test folds of "
         "the own-rollout protocol INCLUDING the locked episodes (all40 folds, 5 seen + 5 unseen); variants fitted on the "
         "training folds as `all_gbt` was (`e3_eval.our_scores`); references = saved scores of the evaluation of token 928f258, "
         "paired on the same episodes. Panel intervals: independent draws per suite (boot_run 'perm'); frontier intervals as "
         "registered. View 'all', four-suite means unless stated. All tables: `eval_r9.md`.", ""]
    rc = res["ref_check"]
    L += ["## Checks", "",
          f"- Reference loader vs registered `results/method_own/eval/RESULT.json` (computed in the run BEFORE any variant was "
          f"fitted): panel {rc['panel']['n']} numbers max |diff| {rc['panel']['max']:.3g}; replicate {rc['replicate']['n']} "
          f"numbers max |diff| {rc['replicate']['max']:.3g}; frontier {rc['frontier']['n']} numbers max |diff| "
          f"{rc['frontier']['max']:.3g}.",
          f"- Guards: " + "; ".join(res["meta"]["guards"]),
          f"- Fit CPU-s: " + ", ".join(f"{k} {v:.0f}" for k, v in res["meta"]["cpu"].items()), ""]
    L += ["## Headline (view all, four-suite mean)", "",
          "| row | protocol | same-task q.25 | Δ STAC [scenes] [tasks] | Δ all_gbt [scenes] [tasks] | Δ ActProbe [scenes] [tasks] | q.50 | paper | paper + prior | frontier level | frontier vs +ActProbe [tasks] | vs +all_gbt [tasks] | vs +STAC [tasks] | vs +SAFE-LSTM [tasks] |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for row in TABLE_ROWS:
        for prot in ("seen", "unseen"):
            mm = P.get(row, {}).get(prot, {}).get("all", {}).get("mean4")
            fm = F.get(prot, {}).get("all", {}).get(row, {}).get("mean4", {})
            if not mm:
                continue
            dd = lambda rn: (f"{_f(mm.get(f'd_{rn}_run25'), True)}{_ci(mm.get(f'd_{rn}_run25_scene_ci'))}"  # noqa: E731
                             f"{_ci(mm.get(f'd_{rn}_run25_task_ci'))}")
            gg = lambda rn: f"{_f(fm.get(f'vs_{rn}', {}).get('primary'), True)}{_ci(fm.get(f'vs_{rn}', {}).get('primary_task_ci'))}"  # noqa: E731
            L.append(f"| {row} | {prot} | {_f(mm['run25'])} | {dd('stac_single')} | {dd('all_gbt')} | {dd('actprobe')} | "
                     f"{_f(mm['run50'])} | {_f(mm['paper'])} | {_f(mm['paper_prior'])} | {_f(fm.get('level'))} | "
                     f"{gg('actprobe')} | {gg('all_gbt')} | {gg('stac_single')} | {gg('safe_lstm')} |")
    L.append("")
    L += ["Matched pairs inside a scene (LIBERO-10 exact replicates, seen folds, q = .25):", "",
          "| row | within-scene | Δ STAC [scenes] [tasks] | Δ all_gbt [scenes] [tasks] | Δ ActProbe [scenes] [tasks] |", "|---|---|---|---|---|"]
    for row in TABLE_ROWS:
        x = RP.get(row)
        if not isinstance(x, dict) or "all" not in x:
            continue
        x = x["all"]
        g = res["rep_vs_gbt"].get(row, {}).get("all", {}) if row in VARIANTS else {}
        L.append(f"| {row} | {_f(x['within25'])} | {_f(x.get('d_stac_single_within25'), True)}{_ci(x.get('d_stac_single_within25_scene_ci'))}{_ci(x.get('d_stac_single_within25_task_ci'))} | "
                 + (f"{_f(g.get('d_stac_single_within25'), True)}{_ci(g.get('d_stac_single_within25_scene_ci'))}{_ci(g.get('d_stac_single_within25_task_ci'))}" if g else "–")
                 + f" | {_f(x.get('d_actprobe_within25'), True)}{_ci(x.get('d_actprobe_within25_scene_ci'))}{_ci(x.get('d_actprobe_within25_task_ci'))} |")
    L.append("")
    L += ["## Registered-style (coupled) intervals for the six Q57 quantities, next to the independent ones", "",
          "| quantity | point | coupled [tasks] | independent [tasks] |", "|---|---|---|---|"]
    for row, prot, k, ref in (("d18b_stack", "seen", "run25", "stac_single"), ("d9_gbt_hsmean32", "seen", "run25", "all_gbt"),
                              ("d9_gbt_hsmean32", "unseen", "run25", "all_gbt"), ("d18b_stack", "seen", "run25", "all_gbt"),
                              ("d18b_stack", "unseen", "run25", "stac_single"), ("d9_gbt_hsmean32", "seen", "run25", "stac_single")):
        a_, b_ = Pc[row][prot]["all"]["mean4"], P[row][prot]["all"]["mean4"]
        nm = f"d_{ref}_{k}"
        L.append(f"| {row} − {ref}, same-task q.25, {prot} | {b_[nm]:+.2f} | {_ci(a_[nm + '_task_ci'], 2)} | {_ci(b_[nm + '_task_ci'], 2)} |")
    L.append("")
    L += ["(The frontier quantities of Q57 have one set of intervals: the registered frontier draws, which were already per "
          "suite.)", "", "## Q57 as numbers (mechanical reading)", "",
          "| part | row | quantity | value [tasks] | registered range | inside / outside |", "|---|---|---|---|---|---|"]
    for r in rows_q:
        v = r["value"]
        vs = f"{v:+.2f}{_ci(r['task_ci'], 2)}" if isinstance(v, float) else str(v)
        L.append(f"| ({r['part']}) | {r['row']} | {r['quantity']} | {vs} | {r['range']} | {r['reading']} |")
    parts = {}
    for r in rows_q:
        parts.setdefault(r["part"], []).append(r["reading"] == "inside")
    L += ["", "Summary (mechanical): " + "; ".join(f"({k}) " + ("inside" if all(v) else ("outside" if not any(v) else
                                                                                      f"{sum(v)} of {len(v)} inside"))
                                                 for k, v in sorted(parts.items())) + ".", ""]
    L += [f"Part (f) scan ({len(scan)} quantities, d all_gbt with task-level interval):", "",
          "| row | quantity | d all_gbt | [tasks] |", "|---|---|---|---|"]
    for s in scan:
        L.append(f"| {s[0]} | {s[1]} | {s[2]:+.2f} | {_ci(s[3], 2)} |")
    L += ["", "Variants scored on these test folds so far: two before this run (all_gbt, all_stack; token 928f258), four "
          "after it (+ d18b_stack, d9_gbt_hsmean32).", "", "Nothing is promoted or decided by this report.", ""]
    path.write_text("\n".join(L) + "\n")


def render(res, outdir, result_md5):
    write_eval_md(res, outdir / "eval_r9.md")
    write_report(res, outdir / "r9_eval_report.md", result_md5)


# ---------------------------------------------------------------------------------------------- modes
def code_clean():
    """no modified, staged or untracked file under the evaluation code paths (token = HEAD = the code that runs)."""
    r = subprocess.run(["git", "-C", str(RUN), "status", "--porcelain", "--untracked-files=all", "--"] + CODE_PATHS,
                       capture_output=True, text=True)
    return r.returncode == 0 and r.stdout.strip() == ""


def dry_run_guard():
    lock, devd, msgs, j7, rp_ok = E.guards(None, need_j7=True)
    folds = E.build_folds()
    msgs.append("folds rebuilt = results/own/audit/folds/all40 (10 folds)")
    idx, _ = ST.index()
    c2 = {r["uid"] for r in idx if int(r["campaign"]) == 2}
    rows, rep = load_refs(folds)
    kc = key_check(rows, rep, folds, c2)
    msgs.append(f"reference score files: {json.dumps(kc)}")
    msgs.append(f"registered RESULT.json present: {(REFD / 'RESULT.json').exists()} md5 "
                f"{hashlib.md5((REFD / 'RESULT.json').read_bytes()).hexdigest()}")
    msgs.append(f"eval_r9/RESULT.json exists: {(OUT / 'RESULT.json').exists()}; RUN_STARTED.json exists: "
                f"{(OUT / 'RUN_STARTED.json').exists()}")
    msgs.append(f"HEAD {E.head_commit()}; evaluation code clean against HEAD: {code_clean()}")
    for v in VARIANTS:
        assert v in VR.REGISTRY, v
    msgs.append(f"variants registered: {VARIANTS}; d18b_stack members {VR.REGISTRY['d18b_stack']['cls'].members}; "
                f"d18b_gru_task seeds {VR.REGISTRY['d18b_gru_task']['cls'].seeds}")
    print("DRY-RUN-GUARD (nothing fitted or scored; no feature, hidden state or label of an episode read):")
    print("\n".join("  " + m for m in msgs))
    assert all(v == "ok" for k, v in kc.items() if not k.endswith("_replicates")), kc


def selftest():
    t0 = time.time()
    log = E.log_to(None)
    lock, devd = PR.load(RUN / "cache/e3/protocol")
    ST.set_lock(lock["locked_uids"], name="r9_eval selftest")
    d0 = ST.denied_count()
    rows_ = {r["uid"]: r for r in devd["dev"]}
    eps_all = {u: ST.episode(u) for u in rows_}
    folds, folds_scr = {}, {}
    for prot in ("seen", "unseen"):
        for j in (0, 1):
            c1 = [u for u, r in rows_.items() if r["campaign"] == 1]          # dev.json order = the screen's fit order
            fx = dict(test=sorted(u for u in c1 if rows_[u][f"part_{prot}"] == j),
                      train=sorted(u for u in c1 if rows_[u][f"part_{prot}"] != j),
                      val=sorted(u for u in c1 if rows_[u][f"part_{prot}"] != j and rows_[u][f"half_{prot}"] == 1))
            folds[f"{prot}_{j}"] = fx                                              # sorted ids, as e3_eval.build_folds
            folds_scr[f"{prot}_{j}"] = dict(fx, train=[u for u in c1 if rows_[u][f"part_{prot}"] != j])
    inE, _ = RS.in_E([e for e in eps_all.values() if e["suite"] == "libero_10"])
    fitted_scr, _ = fit_rows(VARIANTS, folds_scr, eps_all, log)
    log(f"selftest: variants fitted in the screen's episode order ({time.time() - t0:.0f} s)")
    fitted_ref, _ = fit_rows(["all_gbt", "stac_single", "lookup"], folds, eps_all, log)
    log(f"selftest: pseudo references fitted ({time.time() - t0:.0f} s)")
    # pseudo references through the loader's file format (THE run loads saved reference scores)
    refs = {n: fitted_ref[n] for n in ("stac_single", "lookup", "all_gbt")}
    rng = np.random.default_rng(0)
    pdir = RUN / "scratch/r9/eval_selftest"
    (pdir / "scores").mkdir(parents=True, exist_ok=True)
    for b in ("actprobe", "safe_lstm"):
        refs[b] = {f: {i: np.float32(1 / (1 + np.exp(-(v + rng.normal(0, 0.3, len(v)))))).astype(float) for i, v in d.items()}
                   for f, d in refs["stac_single"].items()}
    refs["all_stack"] = {f: {i: v + rng.normal(0, 0.01, len(v)) for i, v in d.items()} for f, d in refs["all_gbt"].items()}
    for r, S in refs.items():
        E.save_scores(pdir / "scores" / f"ref_{r}.npz", S)
        refs[r] = E.load_scores(pdir / "scores" / f"ref_{r}.npz")
    rep = {b: {f: {i: v for i, v in d.items() if eps_all[i]["suite"] == "libero_10"} for f, d in refs[b].items()
               if f.startswith("seen")} for b in ("actprobe", "safe_lstm")}
    pseudo_locked = {u for u in eps_all if int(hashlib.md5(eps_all[u]["scene"].encode()).hexdigest(), 16) % 3 == 0}
    # THE run starts in a fresh process: no module state from earlier fits
    E._G.clear()
    G.clear()
    out = _selftest_stages(refs, rep, folds, eps_all, pseudo_locked, inE, log, pdir)
    res, rows, cpu = out["res"], out["rows"], out["cpu"]
    # stage order: the stage calls of the_run and of _selftest_stages, in source order, must be identical
    import inspect
    import re
    pat = re.compile(r"E\._G\.update|E\.panel\(|E\.frontier\(|ref_check\(|fit_rows\(|panel_both\(|rep_vs_gbt\(|"
                     r"jsonable\(res\)|render\(")
    seq_run = pat.findall(inspect.getsource(the_run))
    seq_st = pat.findall(inspect.getsource(_selftest_stages))
    log(f"selftest: stage order THE run {seq_run}; selftest {seq_st}")
    assert seq_run == seq_st, f"stage order differs: run {seq_run} vs selftest {seq_st}"
    # reference rows: numbers computed before the variants were fitted = numbers in the final panel (rows independent)
    chk_x = ref_check(out["Rc0"], out["repc0"], out["fr0"], dict(panel=res["panel_cpl"], replicate=res["replicate_cpl"],
                                                                 frontier=res["frontier"]), list(refs))
    # (1) reproduction of the screen (screen order) and the order effect (sorted order = the run's)
    import r9_screen as R9
    repro = {}
    det_b = pickle.load(open(RUN / "scratch/r9/panel_b.pkl", "rb"))["details"]
    det_a = pickle.load(open(RUN / "scratch/r9/panel.pkl", "rb"))["details"]
    C = R9.Cells(rows_, eps_all, inE)
    S_ = R9.raw_panel(R9.loadsc("stac_single")["scores"], C)
    G_ = R9.raw_panel(R9.loadsc("all_gbt")["scores"], C)
    for v, det, src, tag in (("d18b_stack", det_b, fitted_scr, "screen_order"), ("d9_gbt_hsmean32", det_a, fitted_scr, "screen_order"),
                             ("d18b_stack", det_b, rows, "sorted_order"), ("d9_gbt_hsmean32", det_a, rows, "sorted_order")):
        saved = R9.loadsc(v)["scores"]
        mine = {p: {} for p in PR.PROTOCOLS}
        for f, d in src[v].items():
            prot = f.split("_")[0]
            for u, s in d.items():
                if u not in folds[f]["val"]:
                    mine[prot][u] = np.asarray(s, float)
        same_keys = all(set(mine[p]) == set(saved[p]) for p in PR.PROTOCOLS)
        mx = max(float(np.max(np.abs(mine[p][u] - saved[p][u]))) for p in PR.PROTOCOLS for u in saved[p])
        P, X = R9.summarize(R9.raw_panel(mine, C), S_, G_, C)
        P0, X0 = det[v]["panel"], det[v]["extra"]
        dn = []
        for prot in PR.PROTOCOLS:
            for k in ("run25", "run50", "dec10", "lost10", "fr_primary", "paper", "far_sd"):
                dn.append(abs(P["mean"][prot][k] - P0["mean"][prot][k]))
            for k in ("d_run25_stac", "d_run25_gbt", "fr_primary_gbt"):
                dn.append(abs(X[prot][k] - X0[prot][k]))
            dn += [abs(a - b) for a, b in zip(X[prot]["d_run25_stac_task_ind"], X0[prot]["d_run25_stac_task_ind"])]
            dn += [abs(a - b) for a, b in zip(X[prot]["fr_primary_gbt_ci"], X0[prot]["fr_primary_gbt_ci"])]
        dn.append(abs(P["replicate"]["within25"] - P0["replicate"]["within25"]))
        repro[f"{v}|{tag}"] = dict(same_keys=same_keys, scores_max_abs_diff=mx, panel_numbers=len(dn),
                                   panel_max_abs_diff=float(max(dn)),
                                   seen_run25=P["mean"]["seen"]["run25"], seen_run25_screen=P0["mean"]["seen"]["run25"],
                                   unseen_run25=P["mean"]["unseen"]["run25"], unseen_run25_screen=P0["mean"]["unseen"]["run25"],
                                   seen_d_run25_stac=X["seen"]["d_run25_stac"], seen_d_run25_gbt=X["seen"]["d_run25_gbt"],
                                   unseen_d_run25_stac=X["unseen"]["d_run25_stac"],
                                   seen_fr_vs_gbt=X["seen"]["fr_primary_gbt"], unseen_fr_vs_gbt=X["unseen"]["fr_primary_gbt"],
                                   seen_dec10=P["mean"]["seen"]["dec10"])
        log(f"selftest: screen numbers, {v}, {tag}: {json.dumps(repro[f'{v}|{tag}'])}")
    Rc, Ri, repi, rg = res["panel_cpl"], res["panel_ind"], res["replicate_ind"], res["rep_vs_gbt"]
    for prot in PR.PROTOCOLS:
        for s in E.SUITES:
            assert abs(Rc["lookup"][prot]["all"][s]["run25"] - 50) < 1e-9
            assert Rc["d9_gbt_hsmean32"][prot]["all"][s]["run25"] == Ri["d9_gbt_hsmean32"][prot]["all"][s]["run25"]
    a = Rc["d18b_stack"]["seen"]["all"]["libero_spatial"]["d_stac_single_run25_task_ci"]
    b = Ri["d18b_stack"]["seen"]["all"]["libero_spatial"]["d_stac_single_run25_task_ci"]
    a4 = Rc["d18b_stack"]["seen"]["all"]["mean4"]["d_stac_single_run25_task_ci"]
    b4 = Ri["d18b_stack"]["seen"]["all"]["mean4"]["d_stac_single_run25_task_ci"]
    dg = rg["d18b_stack"]["all"]["d_stac_single_within25"]
    dd = repi["d18b_stack"]["all"]["within25"] - repi["all_gbt"]["all"]["within25"]
    rq, scan, above = q57(res)
    tests = dict(lookup_50=True, screen_reproduction=repro, stage_order_run=seq_run, stage_order_selftest=seq_st,
                 stage_order_identical=seq_run == seq_st, ref_check_self=res["ref_check"],
                 ref_rows_before_vs_after_variants=chk_x, perm_per_suite_interval_identical=a == b,
                 perm_mean4_interval_changed=a4 != b4, rep_vs_gbt_point_matches=abs(dg - dd) < 1e-12, q57_rows=len(rq),
                 q57_scan=len(scan), cpu=cpu, lock_denied=ST.denied_count() - d0, seconds=round(time.time() - t0, 1))
    (pdir / "selftest.json").write_text(json.dumps(jsonable(tests), indent=1))
    print(json.dumps(jsonable(tests), indent=1))
    assert ST.denied_count() == d0, "selftest requested a locked episode"
    assert max(chk_x[k]["max"] for k in chk_x) <= 1e-12 and min(chk_x[k]["n"] for k in chk_x) > 0, chk_x
    for v in VARIANTS:
        r = repro[f"{v}|screen_order"]
        assert r["same_keys"] and r["scores_max_abs_diff"] <= 1e-9 and r["panel_max_abs_diff"] <= 1e-9, \
            f"{v}: the run's fitting function does not reproduce the screen in the screen's episode order: {r}"
    print(f"SELFTEST ok ({time.time() - t0:.0f} s); outputs in {pdir} (development data, not a result)")


def _selftest_stages(refs, rep, folds, eps_all, locked, inE, log, pdir):
    """THE run's stages, in THE run's order (the selftest compares the stage calls of this function and of the_run)."""
    # ---- reference check BEFORE any variant is fitted
    E._G.update(folds=folds, eps_all=eps_all)
    Rc0, repc0 = E.panel(refs, folds, eps_all, locked, True, inE, lockfold_suffix="_1", rep_rows=rep, log=log)
    fr0 = E.frontier(refs, folds, eps_all, locked, lockfold_suffix="_1", nproc=N_WORK, log=log)
    chk = ref_check(Rc0, repc0, fr0, dict(panel=jsonable(Rc0), replicate=jsonable(repc0), frontier=jsonable(fr0)),
                    list(refs))
    rows = dict(refs)
    S, c = fit_rows(VARIANTS, folds, eps_all, log)
    for v in VARIANTS:
        E.save_scores(pdir / "scores" / f"{v}.npz", S[v])
        rows[v] = E.load_scores(pdir / "scores" / f"{v}.npz")
    Rc, repc, Ri, repi = panel_both(rows, folds, eps_all, locked, inE, rep, log, lockfold_suffix="_1")
    fr = E.frontier(rows, folds, eps_all, locked, lockfold_suffix="_1", nproc=N_WORK, log=log)
    rg = rep_vs_gbt(rows, folds, eps_all, locked, inE, lockfold_suffix="_1")
    res = dict(meta=dict(token="selftest", head="selftest", date=time.strftime("%Y-%m-%d %H:%M"), seconds=0.0,
                         cpu={k: round(v, 1) for k, v in c.items()},
                         guards=["SELFTEST on development data (pseudo-folds = screen parts; val overlaps train), PSEUDO "
                                 "ActProbe / SAFE-LSTM / all_stack; not a result"]),
               ref_check=chk, panel_ind=Ri, replicate_ind=repi, panel_cpl=Rc, replicate_cpl=repc, frontier=fr,
               rep_vs_gbt=rg)
    res = jsonable(res)
    render(res, pdir, "selftest")
    return dict(res=res, rows=rows, Rc0=Rc0, repc0=repc0, fr0=jsonable(fr0), cpu=c)


def the_run(token, resume):
    t0 = time.time()
    assert token and len(token) >= 7, "THE run needs --token <HEAD hash>"
    full = E.head_commit()
    assert full.startswith(token), f"run token {token} is not HEAD {full}"
    assert code_clean(), "evaluation code differs from HEAD: commit first (token = HEAD)"
    assert not (OUT / "RESULT.json").exists(), "results/method_own/eval_r9/RESULT.json exists: the evaluation runs once"
    st = OUT / "RUN_STARTED.json"
    if st.exists():
        prev = json.loads(st.read_text())
        assert resume and prev["token"] == token, \
            f"RUN_STARTED.json exists (token {prev['token']}): a restart needs the coordinator's decision and --resume"
    lock, devd, msgs, j7, rp_ok = E.guards(token, need_j7=True)
    folds = E.build_folds()
    msgs.append("folds rebuilt = results/own/audit/folds/all40 (10 folds)")
    locked = set(lock["locked_uids"])
    msgs.append(f"test episodes per fold: { {f: len(fx['test']) for f, fx in folds.items()} }; locked among them: "
                f"{ {f: len(set(fx['test']) & locked) for f, fx in folds.items()} }")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "scores").mkdir(exist_ok=True)
    if not st.exists():
        st.write_text(json.dumps(dict(token=token, head=full, started=time.strftime("%Y-%m-%d %H:%M:%S"), guards=msgs,
                                      variants=VARIANTS, prediction="Q57 (3270588)"), indent=1))
    log = E.log_to(OUT / "run.log")
    log(f"THE run, token {token}{' (RESUME)' if resume else ''}")
    ST.set_lock([], name="none (test evaluation r9)")
    idx, _ = ST.index()
    eps_all = {r["uid"]: ST.episode(r["uid"]) for r in idx}
    assert all(e["gpu"] == "1" for e in eps_all.values())
    inE, _ = RS.in_E([e for e in eps_all.values() if e["suite"] == "libero_10"])
    c2 = {u for u, e in eps_all.items() if e["campaign"] == 2}
    log(f"store: {len(eps_all)} episodes (all gpu 1)")
    refs, rep = load_refs(folds)
    kc = key_check(refs, rep, folds, c2)
    assert all(v == "ok" for k, v in kc.items() if not k.endswith("_replicates")), kc
    # ---- reference check BEFORE any variant is fitted
    E._G.update(folds=folds, eps_all=eps_all)
    reg = json.loads((REFD / "RESULT.json").read_text())
    Rc0, repc0 = E.panel(refs, folds, eps_all, locked, True, inE, rep_rows=rep, log=log)
    fr0 = E.frontier(refs, folds, eps_all, locked, nproc=N_WORK, log=log)
    chk = ref_check(Rc0, repc0, fr0, reg, list(refs))
    log(f"reference check vs registered RESULT.json: {json.dumps(chk)}")
    assert max(chk[k]["max"] for k in chk) <= 1e-9 and min(chk[k]["n"] for k in chk) > 0, \
        f"reference loader does not reproduce the registered numbers: {chk}"
    del Rc0, repc0, fr0, reg
    # ---- the two variants
    rows = dict(refs)
    todo, cpu = [], {}
    for v in VARIANTS:
        p = OUT / "scores" / f"{v}.npz"
        if p.exists() and resume:
            rows[v] = E.load_scores(p)
            cpu[v] = "loaded (resume)"
            log(f"row {v}: loaded saved scores (resume)")
        else:
            todo.append(v)
    if todo:
        S, c = fit_rows(todo, folds, eps_all, log)
        for v in todo:
            E.save_scores(OUT / "scores" / f"{v}.npz", S[v])
            rows[v] = E.load_scores(OUT / "scores" / f"{v}.npz")
            cpu[v] = round(c[v], 1)
            log(f"row {v}: fitted and scored on 10 folds ({c[v]:.0f} CPU-s), saved")
    Rc, repc, Ri, repi = panel_both(rows, folds, eps_all, locked, inE, rep, log)
    log("panels (coupled, independent) done")
    fr = E.frontier(rows, folds, eps_all, locked, nproc=N_WORK, log=log)
    log("frontier done")
    rg = rep_vs_gbt(rows, folds, eps_all, locked, inE)
    res = dict(meta=dict(token=token, head=full, date=time.strftime("%Y-%m-%d %H:%M"), guards=msgs, cpu=cpu, resumed=resume,
                         seconds=round(time.time() - t0, 1), key_check=kc, variants=VARIANTS, prediction="Q57 (3270588)"),
               ref_check=chk, panel_ind=Ri, replicate_ind=repi, panel_cpl=Rc, replicate_cpl=repc, frontier=fr,
               rep_vs_gbt=rg)
    res = jsonable(res)
    (OUT / "RESULT.json").write_text(json.dumps(res, indent=1))
    md5 = hashlib.md5((OUT / "RESULT.json").read_bytes()).hexdigest()
    log(f"written RESULT.json md5 {md5} ({time.time() - t0:.0f} s)")
    render(res, OUT, md5)
    log("eval_r9.md, r9_eval_report.md written")


def report():
    res = json.loads((OUT / "RESULT.json").read_text())
    render(res, OUT, hashlib.md5((OUT / "RESULT.json").read_bytes()).hexdigest())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--token", default=None)
    ap.add_argument("--dry-run-guard", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    if a.dry_run_guard:
        return dry_run_guard()
    if a.selftest:
        return selftest()
    if a.report:
        return report()
    return the_run(a.token, a.resume)


if __name__ == "__main__":
    main()
