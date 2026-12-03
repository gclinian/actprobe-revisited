"""Experiment H3: the v2 operational-value analysis (scripts/opv_analysis2.py, imported, NOT edited) on our own
SmolVLA + LIBERO rollouts (results/own/audit, seen protocol), plus one new rule, the REPLICATE START GATE.

Everything that v2 defines is v2's (rules, grids, leave-one-out val evaluation, selection, metrics): see the
docstrings of scripts/opv_analysis2.py and scripts/opv_analysis.py. Own-data specifics:
  * Detectors: every deterministic detector in baselines/<setting>/seen_*/ (default; `--dets` overrides), with
    stac_single renamed `stac_cumsum` (= STAC-Single, cumsum of TCE, as in the released data); task-normalised
    versions (`<det>_tasknorm`, v2 definition) for `--tasknorm-dets`. Trained probes (`--probes`) are included for a
    setting only if COMPLETE there: all 5 seen folds x seeds 0-2 have result.json with the current fold md5, all four
    score files and no .lock. Re-run the script later to add them.
  * Failures always run to the suite's step limit T_g; the two noise seeds of one initial state ("twins") share
    fold and part (asserted).
Replicate start gate (new): do not start an episode whose twin (same task, same initial state, other noise seed)
FAILED. The twin is taken from the same part (test twin on test, val twin on val). No parameter. A refused episode
counts as a = 0 (saves its whole length; a refused success is lost).
  rep_gate                 the replicate gate alone
  rep+gate+timer           replicate gate, then v2 `gate+timer` (grid c x timer alpha, incl. all-off) on the rest
  rep+gate+<det>_global OR timer   replicate gate, then v2 `gate+<det>_global OR timer` on the rest
  In the combinations the detector's conformal tau is calibrated on the val successes that START (not task-gated
  and not refused by the replicate gate), the analogue of v2's calibration on the non-gated tasks
  (`--rep-cal all` keeps all non-gated val successes instead). The timer is unchanged (train+val success lengths).
  The replicate gate's own loss counts against the budget; every combination grid contains the gate alone, so a
  combination is infeasible at a budget exactly when the gate alone exceeds it on val.
  Caveat (by definition of the rule): each twin is gated with the other's outcome, i.e. the information of "one
  earlier attempt" is granted to both members of a pair; the cost of running that earlier attempt is not charged.
Bootstrap: v2 pairs and statistics, but the episode-level resampling draws twin GROUPS (initial states), stratified
by the group's outcome pattern (SS / FS / FF), instead of single episodes stratified by outcome; the task-cluster
bootstrap is v2's.

Usage: source env.sh; OMP_NUM_THREADS=1 python -B scripts/opv_own.py --procs 4
       then python -B scripts/opv_own_plot.py
"""
import argparse
import csv
import hashlib
import json
import math
import os
import sys
import time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import opv_analysis as V1  # noqa: E402
import opv_analysis2 as V2  # noqa: E402
from opv_analysis import fcp_tau, INF, ALPHAS, BUDGETS, MIN_N, SPLITS, counts, add, ratios  # noqa: E402

RUN = V1.RUN
SETTINGS = ["all40", "libero_10", "libero_spatial", "libero_goal", "libero_object"]
PROBE_VARIANTS = ["full", "feat_only", "lang_only", "safe_mlp", "safe_lstm"]
RENAME = {"stac_single": "stac_cumsum"}
N_BOOT = V2.N_BOOT
BOOT_SEED = V2.BOOT_SEED
STEP_LIMIT = {"libero_object": 28, "libero_goal": 30, "libero_10": 50, "libero_spatial": 22}


# ------------------------------------------------------------------------------------------------ detectors
def baseline_dets(root, setting):
    names = sorted(p.name for p in (root / "baselines" / setting / "seen_0").iterdir() if p.is_dir())
    return [f"{RENAME.get(n, n)}={n}" for n in names]


def probe_complete(root, setting, folds, v, seeds=(0, 1, 2)):
    for f in folds:
        md5 = hashlib.md5((root / "folds" / setting / f"{f}.json").read_bytes()).hexdigest()
        for s in seeds:
            d = root / "runs" / setting / f / v / f"seed{s}"
            r = d / "result.json"
            if not r.exists() or (d / ".lock").exists():
                return False
            try:
                if json.loads(r.read_text()).get("fold_md5") != md5:
                    return False
            except json.JSONDecodeError:
                return False
            if not all((d / x).exists() for x in ["scores.npz", "episodes.json", "val_scores.npz", "val_episodes.json"]):
                return False
        extra = [p.name for p in (root / "runs" / setting / f / v).glob("seed*") if p.name not in {f"seed{s}" for s in seeds}]
        if extra:
            return False      # v2's loader would take the intersection of all seed dirs; keep it to seeds 0-2
    return True


# ------------------------------------------------------------------------------------------------ setting
def fold_dependent(root, setting, folds, dets):
    """Deterministic detectors whose score of an episode differs between folds (fitted on the train split, e.g.
    task_prior, hs0_logreg, init_knn, or a sign chosen on train). v2's loader asserts fold independence for every
    baseline (needed only for its task normalisation), so these are loaded per fold by load_fold_dependent()."""
    dep = []
    for name, dname in dets:
        if dname.startswith("@") or (root / "runs" / setting / folds[0] / dname).is_dir():
            continue
        seen = {}
        for f in folds:
            d = root / "baselines" / setting / f / dname
            for prefix in ["", "val_"]:
                sc, _ = V1._load(d, prefix)
                for i, s in sc.items():
                    if i in seen and not np.array_equal(seen[i], s):
                        dep.append(name)
                        break
                    seen[i] = s
                if dep and dep[-1] == name:
                    break
            if dep and dep[-1] == name:
                break
    return dep


class OwnSetting(V2.Setting):
    def __init__(self, root, setting, folds, dets, tasknorm, timer_fb, twin_csv, rep_cal, dep=()):
        dep = set(dep)
        assert not (dep & set(tasknorm)), "task normalisation needs fold-independent scores"
        borrowed = [d for d in dets if d[1].startswith("@")]
        super().__init__(root, setting, folds, [d for d in dets if d[0] not in dep and d not in borrowed], tasknorm, timer_fb)
        self.fold_dependent = sorted(dep)
        meta0 = json.loads((root / "folds" / setting / "folds_meta.json").read_text())["episodes"]
        self.borrowed = {}
        for name, dname in borrowed:             # probes trained on another setting (all40), restricted to our episodes
            src, _, dn = dname[1:].partition(":")
            seeds = None
            for f in folds:
                sd = {q.name for q in (root / "runs" / src / f / dn).glob("seed*") if (q / "scores.npz").exists()}
                seeds = sd if seeds is None else seeds & sd
            seeds = sorted(seeds, key=lambda x: int(x[4:]))
            assert seeds, (name, dname)
            self.kinds[name] = ("probe", seeds)
            self.borrowed[name] = (src, dn, seeds)
            for f in folds:
                for sd in seeds:
                    d = root / "runs" / src / f / dn / sd
                    self.F[f]["scores"][(name, sd)] = {}
                    for g, prefix in [("test", ""), ("val", "val_")]:
                        sc, eps = V1._load(d, prefix)
                        ids = self.F[f]["split"][g]["ids"]
                        assert set(ids) <= set(sc), (d, g, "episodes not in the same part of the source fold")
                        for e in eps:
                            if e["audit_id"] in meta0:
                                m = meta0[e["audit_id"]]
                                assert int(e["label"]) == int(m["label"]) and int(e["length"]) == int(m["length"]), (d, e)
                        self.F[f]["scores"][(name, sd)][g] = V2.pad([sc[i] for i in ids])
        for name, dname in dets:                  # v2's per-fold loading, without the cross-fold identity assert
            if name not in dep:
                continue
            self.kinds[name] = ("det", ["det"])
            for f in folds:
                d = root / "baselines" / setting / f / dname
                self.F[f]["scores"][(name, "det")] = {}
                for g, prefix in [("test", ""), ("val", "val_")]:
                    sc, eps = V1._load(d, prefix)
                    ids = self.F[f]["split"][g]["ids"]
                    assert set(sc) == set(ids), (d, g)
                    for e in eps:
                        m = meta0[e["audit_id"]]
                        assert int(e["label"]) == int(m["label"]) and int(e["length"]) == int(m["length"]), (d, e)
                    self.F[f]["scores"][(name, "det")][g] = V2.pad([sc[i] for i in ids])
        fm = json.loads((root / "folds" / setting / "folds_meta.json").read_text())
        self.meta, self.T = fm["episodes"], fm["cohort_T_g"]
        self.rep_cal = rep_cal
        twin_of, exact = {}, {}
        for r in csv.DictReader(open(twin_csv)):
            a_, b_ = r["id_seed0"], r["id_seed1"]
            twin_of[a_], twin_of[b_] = b_, a_
            exact[a_] = exact[b_] = int(r["exact_twin"])
            assert int(self.meta.get(a_, {"label": r["fail_seed0"]})["label"]) == int(r["fail_seed0"])
        for f in folds:
            for g in ["train", "val", "test"]:
                sp = self.F[f]["split"][g]
                pos = {i: k for k, i in enumerate(sp["ids"])}
                tw = np.array([pos[twin_of[i]] for i in sp["ids"]])      # KeyError = twin not in the same part
                grp = np.array([self.meta[i]["group"] for i in sp["ids"]])
                assert (grp[tw] == grp).all() and (tw != np.arange(len(tw))).all() and (tw[tw] == np.arange(len(tw))).all()
                sp["twin"], sp["twin_fail"] = tw, sp["y"][tw] == 1
                sp["exact"] = np.array([exact[i] for i in sp["ids"]])
                sp["group"] = grp
        self.cache_r = {}

    def det_global_rep(self, det, seed, alpha, f, split, gmask):
        key = (det, seed, alpha, f, split, gmask.tobytes())
        if key not in self.cache_r:
            sp = self.F[f]["split"]
            S = self.F[f]["scores"][(det, seed)]
            vlast = S["val"].max(1)
            cal = (sp["val"]["y"] == 0) & ~gmask[sp["val"]["ti"]]
            if self.rep_cal == "started":
                cal &= ~sp["val"]["twin_fail"]
            vals = vlast[cal]
            tau = fcp_tau(vals, alpha)
            if split == "test":
                a = V2.first_cross(S["test"], tau)
            elif split == "val_in":
                a = V2.first_cross(S["val"], tau)
            else:
                taus = np.full(len(vlast), tau)
                taus[cal] = V2.loo_fcp(vals, alpha)
                a = V2.first_cross(S["val"], taus)
            self.cache_r[key] = a
        return self.cache_r[key]

    def aborts(self, spec, f, split):
        if not spec.get("rep"):
            return super().aborts(spec, f, split)
        tg = self.tg(f, split)
        a = np.full(len(tg["ids"]), INF)
        gm = self.gated(f, spec["c"])
        if spec["det"] is not None:
            assert spec["mode"] == "global"
            a = np.minimum(a, self.det_global_rep(spec["det"], spec["seed"], spec["da"], f, split, gm))
        if spec["ta"] is not None:
            a = np.minimum(a, self.timer(spec["ta"], f, split))
        a = a.copy()
        if spec["c"] != INF:
            a[gm[tg["ti"]]] = 0
        a[tg["twin_fail"]] = 0
        return a

    def test_cat(self, key):
        return np.concatenate([self.F[f]["split"]["test"][key] for f in self.folds])


def own_families(S, dets_all, gate_pt, or_pt, rep_dets):
    fams = [x + (False,) for x in V2.families(S, dets_all, gate_pt, or_pt)]
    fams.append(("rep_gate", None, "det", None, False, False, False, True))
    fams.append(("rep+gate+timer", None, "det", None, True, True, False, True))
    for d in rep_dets:
        for seed in S.kinds[d][1]:
            fams.append((f"rep+gate+{d}_global OR timer", d, seed, "global", True, True, True, True))
    return fams


def parts_own(rule):
    """Families whose whole grid is contained in `rule`'s grid (for the nesting check)."""
    if rule.startswith("rep+"):
        rest = rule[4:]
        return ["rep_gate"] + (["rep+gate+timer"] if rest.startswith("gate+") and rest.endswith(" OR timer") else [])
    if rule == "rep_gate":
        return []
    p = list(V2.parts_of(rule))
    if rule.startswith("gate+") and rule.endswith(" OR timer"):
        p += ["gate+timer", rule[:-9]]
    return list(dict.fromkeys(x for x in p if x != rule))


def pstr(r, rule):
    s = V2.pstr(r)
    if r is not None and rule.startswith("rep"):
        s = "replicate gate" + ("" if s == "nothing (never)" else " + " + s)
    return s


# ------------------------------------------------------------------------------------------------ per setting
def run_setting(args):
    (root, setting, folds, dets, tasknorm, gate_pt, or_pt, timer_fb, rep_dets, twin_csv, rep_cal, probes) = args
    t0 = time.time()
    dep = fold_dependent(root, setting, folds, dets)
    S = OwnSetting(root, setting, folds, dets, tasknorm, timer_fb, twin_csv, rep_cal, dep)
    dets_all = [n for n, _ in dets] + [f"{b}_tasknorm" for b in tasknorm]
    rep_dets = [d for d in rep_dets if d in S.kinds]
    rows, specs = [], {}
    for rule, det, seed, mode, wg, wt, wd, rep in own_families(S, dets_all, gate_pt, or_pt, rep_dets):
        cuts = S.cuts
        for spec, fa in V2.grid(rule, det, seed, mode, cuts, wg, wt, wd):
            spec["rep"] = rep
            tot, k = S.evaluate(spec)
            r = dict(setting=setting, rule=rule, seed=seed, alpha="" if fa is None else fa,
                     c="" if not wg else ("off" if spec["c"] == INF else round(spec["c"], 6)), k_mean=k,
                     det_alpha="" if spec["da"] is None else spec["da"],
                     timer_alpha="" if spec["ta"] is None else spec["ta"], rep=int(rep))
            for split in SPLITS:
                for kk, v in ratios(tot[split]).items():
                    r[f"{split}_{kk}"] = v
                for kk, v in tot[split].items():
                    r[f"{split}_{kk}"] = v
            specs[len(rows)] = spec
            r["_i"] = len(rows)
            rows.append(r)
    t_grid = time.time() - t0
    refs = {}
    for nm in ["never", "oracle_start"]:
        tot = {}
        for f in folds:
            tg = S.tg(f, "test")
            a = np.full(len(tg["ids"]), INF) if nm == "never" else np.where(tg["y"] == 1, 0.0, INF)
            tot = add(tot, counts(a, tg["y"], tg["L"]))
        refs[nm] = ratios(tot)
    sel = {}
    for B in BUDGETS:
        for vs in ["val_loo", "val_in"]:
            for key, r in V2.select2(rows, B, vs).items():
                sel[(B, vs) + key] = r
    # (D1) nesting: a combination's selected val value is never below that of any family its grid contains
    nest, n_nest = [], 0
    for (B, vs, s_, rule, seed), r in sel.items():
        if vs != "val_loo":
            continue
        for p in parts_own(rule):
            k1, k2 = (B, vs, s_, p, seed), (B, vs, s_, p, "det")
            if k1 not in sel and k2 not in sel:
                continue
            pr = sel.get(k1) if k1 in sel else sel.get(k2)
            v_c = r["val_loo_fail_saved"] if r else 0.0
            v_p = pr["val_loo_fail_saved"] if pr else 0.0
            n_nest += 1
            if v_c < v_p - 1e-12:
                nest.append(dict(budget=B, rule=rule, seed=seed, part=p, combo=v_c, part_val=v_p))
    # (D2) timer: an aborted episode was still running after its task's quantile Q (a = floor(Q)+1 > Q, L > Q);
    # v2 check (iv): abort later than the task's shortest train+val success
    tchk = dict(n_aborts=0, n_succ_aborted=0, viol_a_le_Q=0, viol_L_le_Q=0, viol_a_ne_Q1=0, viol_le_min_success=0)
    for f in folds:
        sp = S.F[f]["split"]
        y = np.concatenate([sp["train"]["y"], sp["val"]["y"]])
        Ls = np.concatenate([sp["train"]["L"], sp["val"]["L"]])[y == 0]
        ts = np.concatenate([sp["train"]["task"], sp["val"]["task"]])[y == 0]
        mins = {g: Ls[ts == g].min() for g in np.unique(ts)}
        te = sp["test"]
        for al in ALPHAS + [x / 2 for x in ALPHAS]:
            a = S.timer(al, f, "test")
            Q, fb = V1.calib_taus(Ls, ts, te["task"], np.full(len(te["ids"]), -1), al, True, V1.q_higher)
            Q = np.where(fb, INF, Q) if timer_fb == "off" else Q
            ab = a < INF
            tchk["n_aborts"] += int(ab.sum())
            tchk["n_succ_aborted"] += int((ab & (te["y"] == 0)).sum())
            tchk["viol_a_le_Q"] += int((ab & (a <= Q)).sum())
            tchk["viol_L_le_Q"] += int((ab & (te["L"] <= Q)).sum())
            tchk["viol_a_ne_Q1"] += int((ab & (a != np.floor(Q) + 1)).sum())
            tchk["viol_le_min_success"] += int(sum(1 for g, ai in zip(te["task"], a)
                                                   if ai < INF and (g not in mins or ai <= mins[g])))
    tfb = []
    for f in folds:
        sp = S.F[f]["split"]
        y = np.concatenate([sp["train"]["y"], sp["val"]["y"]])
        ts = np.concatenate([sp["train"]["task"], sp["val"]["task"]])[y == 0]
        nsucc = Counter(ts.tolist())
        tt = np.unique(sp["test"]["task"])
        tfb.append(dict(fold=f, n_tasks=len(tt), tasks_off=[t for t in tt if nsucc.get(t, 0) < MIN_N]))
    # (D3) failure time: test failure time (pooled over folds) = n_fail x step limit
    y, L, task = S.test_cat("y"), S.test_cat("L"), S.test_cat("task")
    suite = np.array([S.meta[i]["suite"] for f in folds for i in S.F[f]["split"]["test"]["ids"]])
    ids_all = [i for f in folds for i in S.F[f]["split"]["test"]["ids"]]
    assert len(ids_all) == len(set(ids_all)) == len(S.meta), "seen test folds must cover every episode once"
    exp_ft = float(sum(STEP_LIMIT[s] for s in suite[y == 1]))
    exp_ft_T = float(sum(S.T[t] for t in task[y == 1]))
    never_row = [r for r in rows if r["rule"] == "timer"][0]
    ftime = dict(sum_L_failures=float(L[y == 1].sum()), n_fail=int((y == 1).sum()),
                 n_fail_x_step_limit=exp_ft, n_fail_x_cohort_T=exp_ft_T,
                 analysis_fail_time_total=float(never_row["test_fail_time_total"]),
                 failures_not_at_limit=int(sum(1 for s, l in zip(suite[y == 1], L[y == 1]) if l != STEP_LIMIT[s])),
                 by_suite={s: dict(n_fail=int(((suite == s) & (y == 1)).sum()), T=STEP_LIMIT[s]) for s in sorted(set(suite))})
    ftime["ok"] = (ftime["sum_L_failures"] == exp_ft == exp_ft_T == ftime["analysis_fail_time_total"]
                   and ftime["failures_not_at_limit"] == 0)
    # (D4) replicate gate from twin_pairs.csv directly
    pr = [r for r in csv.DictReader(open(twin_csv)) if setting == "all40" or r["suite"] == setting]
    n_disc = sum(r["pattern"] == "FS" for r in pr)
    n_ff = sum(r["pattern"] == "FF" for r in pr)
    n_succ = sum((1 - int(r["fail_seed0"])) + (1 - int(r["fail_seed1"])) for r in pr)
    ff_time = sum(int(r["len_calls_seed0"]) + int(r["len_calls_seed1"]) for r in pr if r["pattern"] == "FF")
    f_time = sum(int(r[f"len_calls_seed{k}"]) for r in pr for k in "01" if int(r[f"fail_seed{k}"]) == 1)
    rg = [r for r in rows if r["rule"] == "rep_gate"][0]
    repchk = dict(n_pairs=len(pr), n_discordant=n_disc, n_both_fail=n_ff, n_succ=n_succ,
                  csv_succ_lost=n_disc / n_succ, csv_fail_saved=ff_time / f_time,
                  analysis_succ_lost=rg["test_succ_lost"], analysis_fail_saved=rg["test_fail_saved"])
    repchk["ok"] = (rg["test_n_succ_lost"] == n_disc and rg["test_n_succ"] == n_succ
                    and abs(rg["test_fail_time_saved"] - ff_time) < 1e-9)
    sanity = dict(S.sanity, timer=tchk, timer_off=tfb, nesting_violations=nest, nesting_checked=n_nest,
                  refs=refs, cuts=len(S.cuts), fail_time=ftime, rep_gate=repchk, kinds={k: v[1] for k, v in S.kinds.items()},
                  probes_included=probes, fold_dependent_dets=S.fold_dependent, t_grid_s=round(t_grid, 1))
    # exact / shifted split of the test points (parameters selected on the whole setting)
    ex = S.test_cat("exact")
    sub = []
    for (B, vs, s_, rule, seed), r in sel.items():
        if vs != "val_loo" or not (rule.startswith("rep") or rule in ("gate+timer", "gate+stac_cumsum_global OR timer",
                                                                      "gate+stac_energy_global OR timer")):
            continue
        a = S.test_episode_arrays(specs[r["_i"]]) if r else np.full(len(y), INF)
        for nm, m in [("exact", ex == 1), ("shifted", ex == 0)]:
            if m.sum() == 0:
                continue
            c = ratios(counts(a[m], y[m], L[m]))
            sub.append(dict(setting=setting, budget=B, rule=rule, seed=seed, subset=nm, n_eps=int(m.sum()),
                            n_pairs=int(m.sum() // 2), n_succ=int(((y == 0) & m).sum()), n_fail=int(((y == 1) & m).sum()),
                            n_tasks=len(set(task[m])), feasible=r is not None, test_succ_lost=c["succ_lost"],
                            test_fail_saved=c["fail_saved"], params=pstr(r, rule)))
    for nm, m in [("exact", ex == 1), ("shifted", ex == 0), ("pooled", ex >= 0)]:
        if m.sum() == 0:
            continue
        a = S.test_episode_arrays(dict(rule="rep_gate", c=INF, det=None, seed="det", mode=None, da=None, ta=None, rep=True))
        c = ratios(counts(a[m], y[m], L[m]))
        sub.append(dict(setting=setting, budget="", rule="rep_gate (no parameter)", seed="det", subset=nm,
                        n_eps=int(m.sum()), n_pairs=int(m.sum() // 2), n_succ=int(((y == 0) & m).sum()),
                        n_fail=int(((y == 1) & m).sum()), n_tasks=len(set(task[m])), feasible=True,
                        test_succ_lost=c["succ_lost"], test_fail_saved=c["fail_saved"], params="none"))
    boot = bootstrap(S, specs, sel, pairs_for(S, dets_all, rep_dets))
    cnt = dict(n_episodes=int(len(y)), n_fail=int(y.sum()), n_tasks=len(S.tasks), mean_len_succ=float(L[y == 0].mean()),
               mean_len_fail=float(L[y == 1].mean()), fail_time_share=float(L[y == 1].sum() / L.sum()),
               n_cuts=len(S.cuts), n_exact_eps=int((ex == 1).sum()), n_shifted_eps=int((ex == 0).sum()))
    for r in rows:
        r.pop("_i", None)
    sel_out = {k: ({kk: v for kk, v in r.items() if kk != "_i"} if r else None) for k, r in sel.items()}
    sanity["t_total_s"] = round(time.time() - t0, 1)
    print(f"[{setting}] {len(rows)} grid points, grid {t_grid:.0f} s, total {time.time() - t0:.0f} s", flush=True)
    return dict(setting=setting, rows=rows, sel=sel_out, sanity=sanity, boot=boot, counts=cnt, sub=sub,
                dets_all=dets_all, rep_dets=rep_dets)


def pairs_for(S, dets_all, rep_dets):
    P = [("gate+stac_cumsum_global OR timer", "gate+timer", "(6)-(3)"),
         ("gate+stac_cumsum_tasknorm_global OR timer", "gate+timer", "(4)-(3)"),
         ("stac_cumsum_global", "gate+timer", "(5)-(3)"),
         ("gate+stac_energy_global OR timer", "gate+timer", "(6e)-(3)"),
         ("gate+stac_energy_tasknorm_global OR timer", "gate+timer", "(4e)-(3)"),
         ("stac_energy_global", "gate+timer", "(5e)-(3)"),
         ("rep_gate", "gate+timer", "(R0)-(3)"),
         ("rep+gate+timer", "gate+timer", "(R3)-(3)"),
         ("rep+gate+stac_cumsum_global OR timer", "gate+stac_cumsum_global OR timer", "(R6)-(6)"),
         ("rep+gate+stac_cumsum_global OR timer", "rep+gate+timer", "(R6)-(R3)")]
    probes = [d for d in dets_all if S.kinds.get(d, ("det",))[0] == "probe"]
    for d in probes:
        P += [(f"gate+{d}_global OR timer", "gate+stac_cumsum_global OR timer", f"(g+{d}|T)-(6)"),
              (f"{d}_global", "stac_cumsum_global", f"({d})-(5)")]
        if d in rep_dets:
            P.append((f"rep+gate+{d}_global OR timer", "rep+gate+stac_cumsum_global OR timer", f"(R+{d})-(R6)"))
    if "full" in probes and "feat_only" in probes:
        P.append(("full_global", "feat_only_global", "(full)-(feat_only)"))
    return P


def bootstrap(S, specs, sel, pairs):
    y, L, ti, grp = S.test_cat("y"), S.test_cat("L"), S.test_cat("ti"), S.test_cat("group")
    N = len(y)
    rng = np.random.default_rng(BOOT_SEED)
    gu, gid = np.unique(grp, return_inverse=True)
    G = len(gu)
    gpat = np.bincount(gid, weights=y, minlength=G).astype(int)       # failures per group: 0 SS, 1 FS, 2 FF
    assert (np.bincount(gid, minlength=G) == 2).all()
    Ws = np.zeros((N_BOOT, N), np.float32)
    gw = np.zeros((N_BOOT, G), np.float32)
    for p in (0, 1, 2):
        idx = np.nonzero(gpat == p)[0]
        if not len(idx):
            continue
        draws = rng.integers(0, len(idx), (N_BOOT, len(idx)))
        for b in range(N_BOOT):
            gw[b] += np.bincount(idx[draws[b]], minlength=G).astype(np.float32)
    Ws[:] = gw[:, gid]
    nt = len(S.tasks)
    present = np.unique(ti)
    td = rng.integers(0, len(present), (N_BOOT, len(present)))
    Wt = np.zeros((N_BOOT, N), np.float32)
    for b in range(N_BOOT):
        Wt[b] = np.bincount(present[td[b]], minlength=nt).astype(np.float32)[ti]
    ok, fl = (y == 0).astype(np.float64), (y == 1).astype(np.float64)

    def ep_stats(a):
        return ((a <= L) & (y == 0)).astype(np.float64), np.where(y == 1, L - np.minimum(a, L), 0.0)

    def stats(W, lost, saved):
        with np.errstate(invalid="ignore", divide="ignore"):
            return (W @ saved) / (W @ (L * fl)), (W @ lost) / (W @ ok)

    out = []
    for B in BUDGETS:
        for r1, r2, lab in pairs:
            per = {}
            for rule in (r1, r2):
                seeds = sorted({k[4] for k in sel if k[:4] == (B, "val_loo", S.setting, rule)}, key=str)
                if not seeds:
                    break
                per[rule] = {}
                for sd in seeds:
                    r = sel[(B, "val_loo", S.setting, rule, sd)]
                    per[rule][sd] = ep_stats(S.test_episode_arrays(specs[r["_i"]]) if r else np.full(N, INF))
            if len(per) < 2:
                continue
            feas = {rule: all(sel[(B, "val_loo", S.setting, rule, sd)] is not None for sd in per[rule]) for rule in per}

            def point(rule, sd):
                lost, saved = per[rule][sd]
                return saved.sum() / (L * fl).sum(), lost.sum() / ok.sum()

            s1, s2 = sorted(per[r1], key=str), sorted(per[r2], key=str)
            s0_1 = "seed0" if "seed0" in per[r1] else s1[0]
            s0_2 = "seed0" if "seed0" in per[r2] else s2[0]
            p1 = np.mean([point(r1, s) for s in s1], axis=0)
            p2 = np.mean([point(r2, s) for s in s2], axis=0)
            res = dict(setting=S.setting, budget=B, label=lab, pair=f"{r1} - {r2}", feasible_1=feas[r1],
                       feasible_2=feas[r2], saved_1=p1[0], lost_1=p1[1], saved_2=p2[0], lost_2=p2[1],
                       d_saved=p1[0] - p2[0], d_lost=p1[1] - p2[1], n_seeds_1=len(s1), n_seeds_2=len(s2))
            for wname, W in [("group", Ws), ("task", Wt)]:
                st = {rule: {sd: stats(W, *per[rule][sd]) for sd in sl} for rule, sl in [(r1, s1), (r2, s2)]}
                dsm = np.mean([st[r1][s][0] for s in s1], 0) - np.mean([st[r2][s][0] for s in s2], 0)
                dlm = np.mean([st[r1][s][1] for s in s1], 0) - np.mean([st[r2][s][1] for s in s2], 0)
                ds0 = st[r1][s0_1][0] - st[r2][s0_2][0]
                for nm, v in [("saved_mean", dsm), ("lost_mean", dlm), ("saved_seed0", ds0)]:
                    v = v[np.isfinite(v)]
                    res[f"{wname}_{nm}_lo"] = float(np.percentile(v, 2.5))
                    res[f"{wname}_{nm}_hi"] = float(np.percentile(v, 97.5))
                    res[f"{wname}_{nm}_nvalid"] = int(len(v))
            out.append(res)
    return out


# ------------------------------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="results/own/audit")
    ap.add_argument("--out", default="results/opvalue_own")
    ap.add_argument("--settings", nargs="+", default=SETTINGS)
    ap.add_argument("--fold-prefix", default="seen")
    ap.add_argument("--dets", nargs="*", default=None, help="deterministic detectors name[=dir]; default: all in baselines/")
    ap.add_argument("--probes", nargs="*", default=PROBE_VARIANTS, help="trained probes, included only when complete")
    ap.add_argument("--tasknorm-dets", nargs="*", default=["stac_cumsum", "stac_energy"])
    ap.add_argument("--rep-dets", nargs="*", default=["stac_cumsum", "stac_energy"] + PROBE_VARIANTS,
                    help="detectors for rep+gate+<det>_global OR timer (those not loaded are skipped)")
    ap.add_argument("--gate-dets", nargs="*", default=[], help="v1 gate+<det>_pertask")
    ap.add_argument("--or-dets", nargs="*", default=[], help="v1 <det>_pertask OR timer")
    ap.add_argument("--timer-fallback", choices=["off", "pooled"], default="off")
    ap.add_argument("--rep-cal", choices=["started", "all"], default="started")
    ap.add_argument("--twins", default="results/own/twin_pairs.csv")
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--check", default="all40:stac_single:0.10")
    ap.add_argument("--suite-probes-from", default="all40",
                    help="setting whose complete probes are borrowed (restricted to the episodes) by settings without own runs; '' = off")
    ap.add_argument("--compare-nopr", action="store_true",
                    help="assert that every non-probe row equals the *_nopr outputs in --out")
    a = ap.parse_args()
    assert V2.selftest_loo()
    rp = lambda p: Path(p) if Path(p).is_absolute() else RUN / p  # noqa: E731
    root, out, twin_csv = rp(a.root), rp(a.out), rp(a.twins)
    out.mkdir(parents=True, exist_ok=True)
    jobs, inc = [], {}
    for s in a.settings:
        folds = sorted((p.stem for p in (root / "folds" / s).glob(f"{a.fold_prefix}_*.json")), key=lambda x: int(x.split("_")[-1]))
        dl = list(a.dets) if a.dets is not None else baseline_dets(root, s)
        probes = [v for v in a.probes if probe_complete(root, s, folds, v)]
        inc[s] = list(probes)
        extra = []
        if not probes and a.suite_probes_from and s != a.suite_probes_from:
            src = a.suite_probes_from
            fsrc = sorted((p.stem for p in (root / "folds" / src).glob(f"{a.fold_prefix}_*.json")), key=lambda x: int(x.split("_")[-1]))
            assert fsrc == folds
            bor = [v for v in a.probes if probe_complete(root, src, fsrc, v)]
            extra = [f"{v}=@{src}:{v}" for v in bor]
            inc[s] = [f"{v} ({src}-trained)" for v in bor]
        dets = V1.parse_dets(dl + probes + extra)
        jobs.append((root, s, folds, dets, a.tasknorm_dets, set(a.gate_dets), set(a.or_dets), a.timer_fallback,
                     a.rep_dets, twin_csv, a.rep_cal, probes))
        print(f"{s}: detectors {[n for n, _ in dets]}; complete probes {probes or 'none'}", flush=True)
    jobs.sort(key=lambda j: j[1] != "all40")          # longest first
    with Pool(max(1, min(a.procs, 4, len(jobs)))) as pool:
        res = pool.map(run_setting, jobs, chunksize=1)
    order = {s: k for k, s in enumerate(a.settings)}
    res.sort(key=lambda x: order[x["setting"]])
    R = {x["setting"]: x for x in res}
    rows = [r for x in res for r in x["rows"]]
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with (out / "frontier.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    sel_rows = []
    for x in res:
        for (B, vs, s_, rule, seed), r in x["sel"].items():
            row = dict(setting=s_, rule=rule, seed=seed, budget=B, val_split=vs, feasible=r is not None,
                       params=pstr(r, rule), c=r["c"] if r else "", k_mean=r["k_mean"] if r else "",
                       det_alpha=r["det_alpha"] if r else "", timer_alpha=r["timer_alpha"] if r else "")
            for k in ["succ_lost", "fail_saved", "fail_caught", "total_saved"]:
                row[f"val_{k}"] = r[f"{vs}_{k}"] if r else 0.0
                row[f"test_{k}"] = r[f"test_{k}"] if r else 0.0
            sel_rows.append(row)
    with (out / "selected.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sel_rows[0]))
        w.writeheader()
        w.writerows(sel_rows)
    boot = [b for x in res for b in x["boot"]]
    with (out / "bootstrap.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for b in boot for k in b)))
        w.writeheader()
        w.writerows(boot)
    sub = [b for x in res for b in x["sub"]]
    with (out / "replicate_gate_subsets.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sub[0]))
        w.writeheader()
        w.writerows(sub)
    chk = None
    if a.check:
        from opv_check import independent_cell
        cs, cd, ca = a.check.split(":")
        if cs in R:
            fl = jobs[[j[1] for j in jobs].index(cs)][2]
            ind = independent_cell(root, cs, cd, float(ca), folds=tuple(fl))
            nm = RENAME.get(cd, cd)
            mine = [r for r in R[cs]["rows"] if r["rule"] == f"{nm}_global" and r["alpha"] == float(ca)][0]
            chk = dict(cell=a.check, independent=ind, analysis_n_succ_lost=mine["test_n_succ_lost"],
                       analysis_fail_time_saved=mine["test_fail_time_saved"],
                       match=ind["n_succ_lost"] == mine["test_n_succ_lost"]
                       and abs(ind["fail_time_saved"] - mine["test_fail_time_saved"]) < 1e-9)
    json.dump(dict(sanity={s: R[s]["sanity"] for s in R}, counts={s: R[s]["counts"] for s in R}, check_iii=chk,
                   probes_included=inc, args=vars(a)), (out / "sanity.json").open("w"), indent=1, default=str)
    best = {s: best_probe(R[s]) for s in R}
    for s in R:
        R[s]["best_probe"] = best[s]
    sj = json.loads((out / "sanity.json").read_text())
    sj["best_probe"] = best
    (out / "sanity.json").write_text(json.dumps(sj, indent=1, default=str))
    write_summary(out, a, R, chk, inc)
    print_sanity(R, chk)
    if a.compare_nopr:
        compare_nopr(out)
    print(f"rows {len(rows)}; bootstrap rows {len(boot)}; wrote {out}")


def is_probe_rule(rule):
    return any(p in rule for p in PROBE_VARIANTS)


def best_probe(x, B=0.10):
    """Best probe of a setting by VALIDATION: highest seed-mean val (LOO) failure time saved of the probe alone
    (`<p>_global`, val-selected at the 10 % budget). Returns (name, {probe: value}) or (None, {})."""
    vals = defaultdict(list)
    for (BB, vs, s_, rule, seed), r in x["sel"].items():
        if BB == B and vs == "val_loo" and rule.endswith("_global") and "+" not in rule and " " not in rule \
                and rule[:-7] in PROBE_VARIANTS:
            vals[rule[:-7]].append(r["val_loo_fail_saved"] if r else 0.0)
    if not vals:
        return None, {}
    m = {k: float(np.mean(v)) for k, v in vals.items()}
    return max(m, key=m.get), m


def compare_nopr(out):
    """Every row of the *_nopr outputs must be reproduced exactly, and no non-probe row may be new."""
    specs = [("selected", ("setting", "rule", "seed", "budget", "val_split"), lambda r: is_probe_rule(r["rule"])),
             ("frontier", ("setting", "rule", "seed", "alpha", "c", "det_alpha", "timer_alpha"), lambda r: is_probe_rule(r["rule"])),
             ("bootstrap", ("setting", "budget", "label", "pair"), lambda r: is_probe_rule(r["pair"])),
             ("replicate_gate_subsets", ("setting", "budget", "rule", "seed", "subset"), lambda r: is_probe_rule(r["rule"]))]
    for name, key, isp in specs:
        old = list(csv.DictReader((out / f"{name}_nopr.csv").open()))
        new = list(csv.DictReader((out / f"{name}.csv").open()))
        O = {tuple(r[k] for k in key): r for r in old}
        N = {tuple(r[k] for k in key): r for r in new if not isp(r)}
        assert len(O) == len(old) and set(O) == set(N), (name, len(set(O) - set(N)), len(set(N) - set(O)))
        nd = sum(1 for k in O for f in O[k] if O[k][f] != N[k].get(f))
        assert nd == 0, (name, nd)
        print(f"compare_nopr {name}: {len(O)} non-probe rows identical; {sum(isp(r) for r in new)} probe rows added", flush=True)


def print_sanity(R, chk):
    for s, x in R.items():
        sn = x["sanity"]
        print(f"[{s}] nesting violations {len(sn['nesting_violations'])} / {sn['nesting_checked']} checked; timer {sn['timer']}; "
              f"fail time ok {sn['fail_time']['ok']} ({sn['fail_time']['sum_L_failures']:.0f} = {sn['fail_time']['n_fail']} fails); "
              f"rep gate ok {sn['rep_gate']['ok']} (csv {100*sn['rep_gate']['csv_succ_lost']:.2f} % / analysis "
              f"{100*sn['rep_gate']['analysis_succ_lost']:.2f} %)")
    if chk:
        print("independent cell check:", chk["match"], chk["independent"]["n_succ_lost"], chk["analysis_n_succ_lost"])


# ------------------------------------------------------------------------------------------------ summary
ROWS = [("(1) task gate", "task_gate"), ("(2) timer", "timer"), ("(3) gate + timer", "gate+timer"),
        ("(4) (3) + STAC-Single task-norm", "gate+stac_cumsum_tasknorm_global OR timer"),
        ("(5) STAC-Single global tau alone", "stac_cumsum_global"),
        ("(6) gate + STAC-Single OR timer", "gate+stac_cumsum_global OR timer"),
        ("(4e) (3) + stac_energy task-norm", "gate+stac_energy_tasknorm_global OR timer"),
        ("(5e) stac_energy global tau alone", "stac_energy_global"),
        ("(6e) gate + stac_energy OR timer", "gate+stac_energy_global OR timer"),
        ("(5v) samp_var_cum global tau alone", "samp_var_cum_global"),
        ("(6v) gate + samp_var_cum OR timer", "gate+samp_var_cum_global OR timer"),
        ("(R0) replicate start gate alone", "rep_gate"),
        ("(R3) replicate gate, then gate + timer", "rep+gate+timer"),
        ("(R6) replicate gate, then gate + STAC-Single OR timer", "rep+gate+stac_cumsum_global OR timer"),
        ("(R6e) replicate gate, then gate + stac_energy OR timer", "rep+gate+stac_energy_global OR timer")]


def write_summary(out, a, R, chk, inc):
    settings = list(R)
    fmt = V1.fmt
    probes_any = [p for p in PROBE_VARIANTS if any(p in R[s]["dets_all"] for s in settings)]
    rows_main = list(ROWS)
    for p in probes_any:
        rows_main += [(f"(P) {p} global tau alone", f"{p}_global"), (f"(P) gate + {p} OR timer", f"gate+{p}_global OR timer"),
                      (f"(RP) replicate gate, then gate + {p} OR timer", f"rep+gate+{p}_global OR timer")]

    def sel(s, rule, B, vs="val_loo"):
        return [r for (BB, v, ss, rr, sd), r in sorted(R[s]["sel"].items(), key=lambda kv: str(kv[0][4]))
                if BB == B and v == vs and rr == rule]

    def vals(s, rule, B, key, vs="val_loo", pre="test"):
        return [(r[f"{pre}_{key}"] if r else 0.0) for r in sel(s, rule, B, vs)]

    def ninf(s, rule, B, vs="val_loo"):
        rs = sel(s, rule, B, vs)
        k = sum(r is None for r in rs)
        return "all" if rs and k == len(rs) else k

    def xcell(s, rule, B, vs="val_loo"):
        sv = vals(s, rule, B, "fail_saved", vs)
        if not sv:
            return "n/a"
        n = ninf(s, rule, B, vs)
        if n == "all":
            return "never*"
        if all(r is not None and V2.pstr(r) == "nothing (never)" for r in sel(s, rule, B, vs)) and not rule.startswith("rep"):
            return "off° (0 / 0)"
        return f"{fmt(sv)} ({fmt(vals(s, rule, B, 'succ_lost', vs))})" + (f" †{n}" if n else "")

    def env(s, rule):
        pts = defaultdict(list)
        for r in R[s]["rows"]:
            if r["rule"] == rule:
                pts[(r["alpha"], r["c"], r["det_alpha"], r["timer_alpha"])].append((r["test_succ_lost"], r["test_fail_saved"]))
        P = [(np.mean([p[0] for p in v]), np.mean([p[1] for p in v])) for v in pts.values()]
        return V1.envelope_area(P) if P else float("nan")

    def auc(s, rule):
        v = env(s, rule)
        return "n/a" if math.isnan(v) else f"{100*v:.1f}"

    def params(s, rule, B):
        return "; ".join(pstr(r, rule) if r else "none feasible" for r in sel(s, rule, B)) or "n/a"

    dets_txt = ", ".join(R[settings[0]]["dets_all"])
    L = ["# Experiment H3: operational value on our own SmolVLA + LIBERO rollouts (seen protocol) + replicate start gate", "",
         f"Root `{a.root}` (4,000 episodes, 722 failures; folds `{a.fold_prefix}_*`, 5 folds, twins share fold and part); "
         f"script `scripts/opv_own.py`, which imports `scripts/opv_analysis2.py` (v2) unchanged: same rules, grids, "
         "leave-one-out val evaluation, selection and metrics (definitions in the docstrings of opv_analysis2.py / "
         "opv_analysis.py and in `results/opvalue/summary.md`). Timer fallback **off** (task with < 5 train+val "
         "successes: no timer). Test numbers in %, sums over the 5 test folds (every episode is a test episode once); "
         "parameters chosen on val (LOO for calibration successes) at budget B. "
         f"`stac_cumsum` = STAC-Single (own `stac_single`, cumsum of TCE); `_tasknorm` = v2 task normalisation. "
         f"Detectors loaded: {dets_txt}; fitted on the train split, hence fold-dependent (loaded per fold, no task "
         f"normalisation): {', '.join(R[settings[0]]['sanity']['fold_dependent_dets']) or 'none'}. `never*`: no parameter meets the budget on val; `off°`: val-selected point "
         "is 'all components off'. AUC20 = mean over loss levels 0-20 % of the best TEST failure time saved at test "
         "loss <= x over the family's whole grid (test-selected envelope: OPTIMISTIC, comparison of families only).", "",
         "Trained probes included (complete = 5 folds x 3 seeds with result.json of the current fold md5): " +
         "; ".join(f"{s}: {', '.join(inc[s]) or 'none'}" for s in settings) + ". Probes are rules on their seed-wise "
         "scores: every probe row is the mean ± sd over the 3 training seeds of the per-seed val-selected test points "
         "(AUC20: envelope of the seed-mean test points per parameter tuple). Suites have no probe runs of their own: "
         "they use the all40-trained probe of the same fold (all40 fold k restricted to a suite = the suite's fold k, "
         "train / val / test parts identical, asserted), i.e. the all40 model's test and val score files restricted to "
         "the suite's episodes; thresholds are then calibrated exactly like every other detector of the suite setting "
         "(on the suite's val successes), NOT on the pooled all40 val successes. Best probe (by validation) = highest "
         "seed-mean val (LOO) failure time saved of the probe alone at the 10 % budget: " +
         "; ".join(f"{s}: {R[s]['best_probe'][0] or 'n/a'}" + (" (" + ", ".join(f"{k} {100*v:.1f}" for k, v in sorted(R[s]['best_probe'][1].items(), key=lambda kv: -kv[1])) + ")" if R[s]['best_probe'][1] else "") for s in settings) + ".", "",
         "Replicate start gate (`rep_gate`, new): refuse to start an episode whose twin (same task and LIBERO initial "
         "state, other noise seed; same part of the fold) failed; refused episode = a 0 (whole length saved, a refused "
         "success is lost). Combinations `rep+...`: the v2 family on the episodes that start; the gate's loss counts "
         f"against the budget (the grids contain the gate alone). Detector tau in `rep+` rules calibrated on the val "
         f"successes that start (`--rep-cal {a.rep_cal}`); timer unchanged. CAVEAT: both twins are gated with the "
         "other's outcome, i.e. one earlier attempt is granted to every episode and its cost is not charged: an "
         "upper reference for 'one earlier attempt from the same initial state', not a deployable rule as is.", "",
         "Bootstrap (2,000 paired resamples, selected parameters fixed): `group` = twin groups (initial states) "
         "resampled within outcome pattern SS / FS / FF (replaces v2's episode-level resampling); `task` = "
         "task-cluster (v2).", ""]
    L += ["## Counts", "", "| setting | episodes | failures | tasks | mean len success | mean len failure | failure share of robot time | gate cuts | exact-twin episodes |",
          "|---|---|---|---|---|---|---|---|---|"]
    for s in settings:
        c = R[s]["counts"]
        L.append(f"| {s} | {c['n_episodes']} | {c['n_fail']} ({100*c['n_fail']/c['n_episodes']:.1f} %) | {c['n_tasks']} | "
                 f"{c['mean_len_succ']:.1f} | {c['mean_len_fail']:.1f} | {100*c['fail_time_share']:.1f} % | {c['n_cuts']} | {c['n_exact_eps']} |")
    L.append("")
    for B in [0.10, 0.05]:
        L += [f"## Main rows, {B:.0%} budget: test failure time saved % (realised test successes lost %)", "",
              "| row | rule | " + " | ".join(settings) + " |", "|---|---|" + "---|" * len(settings)]
        for lab, rule in rows_main:
            L.append(f"| {lab} | `{rule}` | " + " | ".join(xcell(s, rule, B) for s in settings) + " |")
        L.append("")
    L += ["## Main rows, AUC20 (optimistic, test envelope up to 20 % lost successes)", "", "| row | " + " | ".join(settings) + " |",
          "|---|" + "---|" * len(settings)]
    for lab, rule in rows_main:
        L.append(f"| {lab} | " + " | ".join(auc(s, rule) for s in settings) + " |")
    L.append("")
    for s in settings:
        L += [f"## {s}: detail (test %, val-selected; val = LOO val values at the chosen point)", "",
              "| row | B=10 %: saved | lost | val saved | val lost | params 10 % | B=5 %: saved | lost | params 5 % | AUC20 |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for lab, rule in rows_main:
            if not sel(s, rule, 0.10):
                continue
            c = []
            for B in [0.10, 0.05]:
                n = ninf(s, rule, B)
                if n == "all":
                    c += ["never*", "never*"] + (["–", "–"] if B == 0.10 else []) + ["none feasible"]
                    continue
                c += [fmt(vals(s, rule, B, "fail_saved")), fmt(vals(s, rule, B, "succ_lost"))]
                if B == 0.10:
                    c += [fmt(vals(s, rule, B, "fail_saved", pre="val_loo")), fmt(vals(s, rule, B, "succ_lost", pre="val_loo"))]
                c.append(params(s, rule, B))
            L.append(f"| {lab} | " + " | ".join(c) + f" | {auc(s, rule)} |")
        L.append("")
    # bootstrap
    L += ["## Paired bootstrap of differences (rule 1 - rule 2; selected parameters fixed)", "",
          "Δ saved / Δ lost in percentage points; the two rules are NOT at the same realised loss, read Δ saved with Δ lost. "
          "95 % percentile intervals; `group` = twin-group (initial state) resampling within outcome pattern, `task` = "
          "task-cluster. An infeasible rule (never*) counts as 0 / 0.", ""]
    for B in [0.10, 0.05]:
        L += [f"### Budget {B:.0%}", "", "| setting | pair | rules | Δ saved | group | task | Δ lost | group | task |",
              "|---|---|---|---|---|---|---|---|---|"]
        for s in settings:
            for b in R[s]["boot"]:
                if b["budget"] != B:
                    continue
                iv = lambda k: f"[{100*b[k+'_lo']:+.1f}, {100*b[k+'_hi']:+.1f}]"  # noqa: E731
                inf_ = ("" if b["feasible_1"] else " (1 never*)") + ("" if b["feasible_2"] else " (2 never*)")
                L.append(f"| {s} | {b['label']}{inf_} | {b['pair']} | {100*b['d_saved']:+.1f} | {iv('group_saved_mean')} | "
                         f"{iv('task_saved_mean')} | {100*b['d_lost']:+.1f} | {iv('group_lost_mean')} | {iv('task_lost_mean')} |")
        L.append("")
    # replicate gate
    L += ["## Replicate start gate", "",
          "Operating point alone (no parameter; test = all episodes over the 5 folds). Exact twins = identical fixtures "
          "and first-step object positions (750 pairs: all of libero_object + 5 LIVING_ROOM libero_10 tasks); shifted = "
          "fixture placement differs (1,250 pairs). The split is BETWEEN TASKS (scene-confounded), not a controlled "
          "comparison.", "",
          "| setting | subset | pairs | tasks | successes | failures | successes lost % | failure time saved % |", "|---|---|---|---|---|---|---|---|"]
    for s in settings:
        for r in R[s]["sub"]:
            if r["rule"].startswith("rep_gate (no"):
                L.append(f"| {s} | {r['subset']} | {r['n_pairs']} | {r['n_tasks']} | {r['n_succ']} | {r['n_fail']} | "
                         f"{100*r['test_succ_lost']:.1f} | {100*r['test_fail_saved']:.1f} |")
    L += ["", "Val loss of the replicate gate alone per fold (the budget check of the combinations is made on val):", "",
          "| setting | val successes lost % (pooled over folds) | test % | fits 5 % | fits 10 % |", "|---|---|---|---|---|"]
    for s in settings:
        rg = [r for r in R[s]["rows"] if r["rule"] == "rep_gate"][0]
        L.append(f"| {s} | {100*rg['val_loo_succ_lost']:.1f} | {100*rg['test_succ_lost']:.1f} | "
                 f"{'yes' if rg['val_loo_succ_lost'] <= 0.05 + 1e-12 else 'NO'} | {'yes' if rg['val_loo_succ_lost'] <= 0.10 + 1e-12 else 'NO'} |")
    L += ["", "Combinations on the exact / shifted subsets (parameters selected on the whole setting; test %; "
          "budget/rule cells that are never* on the whole setting are omitted, see the val table above):", "",
          "| setting | budget | rule | subset | saved | lost | params |", "|---|---|---|---|---|---|---|"]
    for s in settings:
        for r in sorted(R[s]["sub"], key=lambda r: (str(r["budget"]), r["rule"], r["subset"])):
            if r["rule"].startswith("rep_gate (no") or r["budget"] == "" or not r["feasible"]:
                continue
            L.append(f"| {s} | {r['budget']:.0%} | `{r['rule']}` | {r['subset']} | {100*r['test_fail_saved']:.1f} | "
                     f"{100*r['test_succ_lost']:.1f} | {r['params']} |")
    L.append("")
    # all rules
    allr = list(dict.fromkeys(r["rule"] for r in R[settings[0]]["rows"]))
    for B in [0.10, 0.05]:
        L += [f"## All rule families, {B:.0%} budget (test saved (lost))", "", "| rule | " + " | ".join(settings) + " |",
              "|---|" + "---|" * len(settings)]
        for rule in allr:
            L.append(f"| {rule} | " + " | ".join(xcell(s, rule, B) for s in settings) + " |")
        L.append("")
    L += ["## AUC20 of all rule families (optimistic)", "", "| rule | " + " | ".join(settings) + " |", "|---|" + "---|" * len(settings)]
    for rule in allr:
        L.append(f"| {rule} | " + " | ".join(auc(s, rule) for s in settings) + " |")
    L.append("")
    L += ["## Realised test loss far above budget (> 1.5 x B) at chosen points (main rows)", ""]
    fl = []
    for s in settings:
        for (B, vs, ss, rule, sd), r in R[s]["sel"].items():
            if vs == "val_loo" and r and r["test_succ_lost"] > 1.5 * B and rule in {x for _, x in rows_main}:
                fl.append(f"- {s} / `{rule}` / B={B:.0%}: test {100*r['test_succ_lost']:.1f} % (val "
                          f"{100*r['val_loo_succ_lost']:.1f} %), {pstr(r, rule)}")
    L += fl or ["none"]
    L.append("")
    L += ["## Sanity checks", ""]
    for s in settings:
        sn = R[s]["sanity"]
        t, ft, rg = sn["timer"], sn["fail_time"], sn["rep_gate"]
        off = sorted({x for d in sn["timer_off"] for x in d["tasks_off"]})
        bysuite = ", ".join("%s: %d x %d" % (k, v["n_fail"], v["T"]) for k, v in ft["by_suite"].items())
        L.append(f"- {s}: never {100*sn['refs']['never']['succ_lost']:.1f} / {100*sn['refs']['never']['fail_saved']:.1f}, "
                 f"oracle_start {100*sn['refs']['oracle_start']['succ_lost']:.1f} / {100*sn['refs']['oracle_start']['fail_saved']:.1f}. "
                 f"(D1) nesting: {len(sn['nesting_violations'])} violations in {sn['nesting_checked']} (combination, contained family) "
                 f"checks, both budgets. (D2) timer, 14 alphas x 5 folds: {t['n_aborts']} test aborts ({t['n_succ_aborted']} "
                 f"successes); aborted at or before the task's quantile Q: {t['viol_a_le_Q']}; aborted with L <= Q: "
                 f"{t['viol_L_le_Q']}; abort call != floor(Q)+1: {t['viol_a_ne_Q1']}; at or before the task's shortest "
                 f"train+val success: {t['viol_le_min_success']}; timer off (< 5 successes) for "
                 f"{sum(len(d['tasks_off']) for d in sn['timer_off'])} task x folds ({', '.join(x.split('/')[-1][:40] for x in off) or 'none'}). "
                 f"(D3) failure time {ft['sum_L_failures']:.0f} calls = {ft['n_fail']} failures x step limit "
                 f"({bysuite}) = {ft['n_fail_x_step_limit']:.0f}; "
                 f"analysis denominator {ft['analysis_fail_time_total']:.0f}; failures not at the limit: {ft['failures_not_at_limit']} "
                 f"-> {'OK' if ft['ok'] else 'MISMATCH'}. (D4) replicate gate from twin_pairs.csv: {rg['n_discordant']} "
                 f"discordant / {rg['n_succ']} successes = {100*rg['csv_succ_lost']:.2f} % vs analysis {100*rg['analysis_succ_lost']:.2f} %; "
                 f"failure time saved {100*rg['csv_fail_saved']:.2f} % vs {100*rg['analysis_fail_saved']:.2f} % "
                 f"-> {'OK' if rg['ok'] else 'MISMATCH'}. STAC task-norm pooled fallback: "
                 f"{sum(x['n_fallback'] for x in sn['tasknorm_fallback'])} of {sum(x['n_tasks'] for x in sn['tasknorm_fallback'])} task x folds "
                 f"(both tasknorm detectors).")
    if chk:
        L.append(f"- Independent recomputation (`scripts/opv_check.py`) of `{chk['cell']}` (global tau, no gate): "
                 f"{chk['independent']['n_succ_lost']} successes lost, {chk['independent']['fail_time_saved']:.0f} failure "
                 f"calls saved; analysis {chk['analysis_n_succ_lost']}, {chk['analysis_fail_time_saved']:.0f}; match = {chk['match']}.")
    L.append("- Leave-one-out conformal thresholds: v2's fast implementation checked against brute force at start-up.")
    L += ["", "## Files", "", f"`{a.out}/`: `frontier.csv` (every grid point; rep = 1 for replicate-gate rules), "
          "`selected.csv` (val-selected points, both budgets, val_loo and val_in), `bootstrap.csv`, "
          "`replicate_gate_subsets.csv`, `sanity.json`, `fig/frontier_own.{png,pdf}` (`scripts/opv_own_plot.py`).", ""]
    (out / "summary.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
