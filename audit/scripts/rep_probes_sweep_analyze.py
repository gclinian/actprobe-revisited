"""[exp-V5] Analysis of the SAFE-MLP grid on the own hidden states (runs of scripts/rep_probes_sweep_train.py).

  python -B scripts/rep_probes_sweep_analyze.py select   (after the sweep: reproduction check, validation metrics,
                                                         collapse, selection -> results/rep_probes_sweep/
                                                         {repro.csv, validation_metrics.csv, selection.csv,
                                                         selection.json, jobs_test.json})
  python -B scripts/rep_probes_sweep_analyze.py final    (after the test seeds: test tables, transparency, summary.md)

Definitions (shared with scripts/rep_probes.py; reused read-only: rep_analysis.Data / build_pairs / cut_of, the same
bootstrap resamples D.W = rep_common.boot_weights(g_task, 2000, 20261118)):
  matched pairs: every (failed, successful) pair of E replicates of one initial state, successful one still running at
    the cutoff c (n_calls >= c); value 1 / 0.5 / 0 if the failing one's running max of the per-call score over calls
    0..c-1 is higher / tied (|diff| <= 1e-6 for probes; exact for STAC-Single) / lower; q = 0.25 -> c = 13, q = 0.50
    -> c = 25.
  same-task at-risk AUROC on same-fold pairs: every (failed, successful) pair of E episodes of ONE task whose scenes
    are both in the TEST part of ONE outer fold (so both are scored by the same fold model), successful one running at
    c; same value rule; pooled over folds and tasks (pair-weighted). Interval: scenes resampled within task with the
    D.W['init'] weights (pair weight = product of its two scenes' weights), tasks resampled with D.W['task'].
Validation (per outer fold k, NOTHING from the test part of fold k):
  inner validation scenes = the audit fold's 'val' part (20 % of the non-test scenes, both campaign-1 twins together,
  stratified by task x outcome pattern, random_state = k); the model is trained on the 'train' part only.
  S1 = same-task at-risk AUROC at q = 0.25 over the E episodes of the LIBERO-10 validation scenes (campaign 1 seed 0
       [+ seed 1 for the LIVING_ROOM tasks] + campaign 2 seeds 2-5; never in any training data).
  S2 = matched-pair share at q = 0.25 over the same validation scenes (used only if every fold has >= 100 validation
       pairs from >= 20 mixed scenes; rule fixed before the results).
  S3 = SAFE's own metric: falert_early_roc_auc on the validation split (SAFE utils/metrics.py: pooled ROC-AUC over all
       validation episodes, score = max of the score over the first task_min_step calls, task_min_step = shortest
       episode of the task among all loaded rollouts = all 4,000 campaign-1 episodes), on the fold's val part
       (640 campaign-1 episodes, 40 tasks; = SAFE's val_seen).
  Collapse (as results/safe_own/sweep_mlp_agg/sweep_collapse_status.csv): per-call sigmoid output g on the
       validation split with 5th percentile > 0.99 (high: cumsum = step index) or 95th percentile < 0.01 (low).
Selection per rule: per fold = argmax over configs of the fold's validation value; global = argmax of the mean over
the 5 folds (ties -> first in grid order, reported).
"""
from __future__ import annotations

import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[_v] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.metrics import roc_curve, auc as sk_auc  # noqa: E402

import rep_common as RC  # noqa: E402
import rep_analysis as RA  # noqa: E402
import rep_probes_sweep_queue as Q  # noqa: E402

OUT = RC.RUN / "results/rep_probes_sweep"
CACHE = RC.RUN / "scratch/v5/cache"
REF = RC.RUN / "results/rep_probes"
TOL = 1e-6
FOLDS = Q.FOLDS
CONFIGS = [Q.cfg_name(lr, reg) for lr in Q.LRS for reg in Q.REGS]
WINDOWS = [("q=0.25", 0.25), ("q=0.50", 0.50)]
RULES = ["S1", "S2", "S3"]
RULE_TXT = {"S1": "validation same-task at-risk AUROC, q = 0.25", "S2": "validation matched-pair share, q = 0.25",
            "S3": "SAFE's rule: validation falert_early_roc_auc (pooled)"}


# ===================================================================================================================
class Ctx:
    def __init__(self):
        self.D = RA.Data(RC.N_BOOT)
        self.W = self.D.wsets()
        self.P = RA.build_pairs(self.D, "E")
        self.meta = {r["key"]: r for r in json.loads((CACHE / "episodes.json").read_text())}
        fj = json.loads((CACHE / "folds.json").read_text())
        self.val_part = {f: fj["folds"][f]["val"] for f in FOLDS}
        self.tms = fj["task_min_step"]
        e = self.D.eps
        self.Erow = {r.uid: r for r in e[e.in_E == 1].itertuples()}
        self.cut = {wn: RA.cut_of(q, self.D) for wn, q in WINDOWS}
        assert self.cut == {"q=0.25": 13, "q=0.50": 25}, self.cut
        for p in self.P:
            assert self.meta[p["f"]]["test_fold"] == self.meta[p["s"]]["test_fold"]
        self.lab_all = {}
        for f in FOLDS:
            fx = json.loads((RC.RUN / f"results/own/audit/folds/all40/{f}.json").read_text())
            assert fx["val"] == self.val_part[f]
        am = json.loads((RC.RUN / "results/own/audit/folds/all40/folds_meta.json").read_text())["episodes"]
        self.am = am


_RUNS = {}


def load_run(fold, cfg, seed):
    k = (fold, cfg, seed)
    if k not in _RUNS:
        d = OUT / "runs" / fold / cfg / f"seed{seed}"
        z = np.load(d / "scores.npz")
        off, s, g = z["off"], z["score"], z["g"]
        _RUNS[k] = {str(key): (s[off[i]:off[i + 1]], g[off[i]:off[i + 1]]) for i, key in enumerate(z["keys"])}
    return _RUNS[k]


def have_run(fold, cfg, seed):
    return (OUT / "runs" / fold / cfg / f"seed{seed}" / "result.json").exists()


def cmpv(a, b, tol):
    d = a - b
    return np.where(d > tol, 1.0, np.where(d >= -tol, 0.5, 0.0))


def rmax(x, c):
    return float(np.max(x[:c]))


def boot_share(C, gi, xs):
    G = len(C.D.inits)
    S_ = np.bincount(gi, weights=xs, minlength=G)
    N_ = np.bincount(gi, minlength=G).astype(float)
    out = dict(point=float(xs.mean()) if len(xs) else np.nan)
    for k, Wk in C.W.items():
        num, den = Wk @ S_, Wk @ N_
        bt = np.where(den > 0, num / np.maximum(den, 1e-12), np.nan)
        out[f"{k}_lo"], out[f"{k}_hi"] = RC.ci(bt)
    return out


def boot_pairs2(C, ga, gb, xs):
    """same-task pairs between scenes ga (failing) and gb (successful): pair weight = w[ga] * w[gb] (init) or the
    task multiplicity (task; both scenes share the task)."""
    out = dict(point=float(xs.mean()) if len(xs) else np.nan)
    if not len(xs):
        return out
    key = ga.astype(np.int64) * 1000 + gb
    u, inv = np.unique(key, return_inverse=True)
    S_ = np.bincount(inv, weights=xs)
    N_ = np.bincount(inv).astype(float)
    ua, ub = u // 1000, u % 1000
    Wi = C.W["init"]
    wi = Wi[:, ua] * Wi[:, ub]
    bt = (wi @ S_) / np.maximum(wi @ N_, 1e-12)
    out["init_lo"], out["init_hi"] = RC.ci(bt)
    Wt = C.W["task"][:, ua]
    bt = (Wt @ S_) / np.maximum(Wt @ N_, 1e-12)
    out["task_lo"], out["task_hi"] = RC.ci(bt)
    return out


# ===================================================================================================================
# pair sets
def matched_pairs(C, c, scene_ok):
    """E matched pairs at cutoff c whose scene passes scene_ok(group)."""
    out = []
    for p in C.P:
        if p["Ls"] < c:
            continue
        if scene_ok(C.meta[p["f"]]):
            out.append(p)
    return out


def same_task_pairs(C, keys, c):
    """(f, s) pairs of one task among keys (all assumed scored by one model), success running at c."""
    by_t = defaultdict(lambda: ([], []))
    for k in keys:
        r = C.Erow[k]
        by_t[r.task][0 if r.fail else 1].append(k)
    out = []
    for t, (F, S) in by_t.items():
        for f in F:
            if C.Erow[f].n_calls < c:
                continue
            for s in S:
                if C.Erow[s].n_calls >= c:
                    out.append((f, s))
    return out


def test_same_task_pairs(C, c):
    """same-fold, same-task pairs of test-part E episodes (per fold), as (f, s, fold)."""
    out = []
    for f in FOLDS:
        keys = [k for k in C.Erow if C.meta[k]["test_fold"] == f]
        out += [(a, b, f) for a, b in same_task_pairs(C, keys, c)]
    return out


def gix_of(C, key):
    r = C.Erow[key]
    return C.D.gix[(r.task, r.init)]


# ===================================================================================================================
# validation metrics
def val_keys_E(C, fold):
    return [k for k in C.Erow if fold in C.meta[k]["val_folds"]]


def safe_falert_early(scores, labels_fail):
    fpr, tpr, _ = roc_curve(labels_fail, scores)
    return float(sk_auc(fpr, tpr))


def validation_table(C):
    rows = []
    c = C.cut["q=0.25"]
    for fold in FOLDS:
        vk = val_keys_E(C, fold)
        vk_set = set(vk)
        stp = same_task_pairs(C, vk, c)
        mp = matched_pairs(C, c, lambda m, fold=fold: fold in m["val_folds"])
        mp_scenes = {p["gi"] for p in mp}
        vp = C.val_part[fold]
        lab_v = np.array([C.am[i]["label"] for i in vp])
        for cfg in CONFIGS:
            if not have_run(fold, cfg, 0):
                continue
            R = load_run(fold, cfg, 0)
            assert vk_set <= set(R) and set(vp) <= set(R)
            a = np.array([rmax(R[f][0], c) for f, s in stp])
            b = np.array([rmax(R[s][0], c) for f, s in stp])
            s1 = float(cmpv(a, b, TOL).mean())
            a = np.array([rmax(R[p["f"]][0], c) for p in mp])
            b = np.array([rmax(R[p["s"]][0], c) for p in mp])
            v2 = cmpv(a, b, TOL)
            s2 = float(v2.mean())
            sc = np.array([rmax(R[i][0], C.tms[C.am[i]["task"]]) for i in vp])
            s3 = safe_falert_early(sc, lab_v)
            gv = np.concatenate([R[i][1] for i in vp])
            p5, p95 = float(np.percentile(gv, 5)), float(np.percentile(gv, 95))
            rows.append(dict(fold=fold, config=cfg, S1=s1, S2=s2, S3=s3, n_S1_pairs=len(stp), n_S2_pairs=len(mp),
                             n_S2_mixed_scenes=len(mp_scenes), S2_ties=int((v2 == 0.5).sum()),
                             g_p5=p5, g_p95=p95, g_min=float(gv.min()), g_max=float(gv.max()),
                             collapsed_high=p5 > 0.99, collapsed_low=p95 < 0.01,
                             n_val_part=len(vp), n_val_E=len(vk)))
    return pd.DataFrame(rows)


def stepindex_S3(C):
    """step-index reference (score = t + 1) for S3 per fold, to flag configs that equal it exactly."""
    out = {}
    for fold in FOLDS:
        vp = C.val_part[fold]
        lab = np.array([C.am[i]["label"] for i in vp])
        sc = np.array([min(C.am[i]["length"], C.tms[C.am[i]["task"]]) for i in vp], float)
        out[fold] = safe_falert_early(sc, lab)
    return out


def select(C, V):
    sel = {}
    use_S2 = bool((V.groupby("fold").n_S2_pairs.first() >= 100).all() and
                  (V.groupby("fold").n_S2_mixed_scenes.first() >= 20).all())
    for rule in RULES:
        if rule == "S2" and not use_S2:
            sel[rule] = None
            continue
        per_fold = {}
        for fold in FOLDS:
            q = V[V.fold == fold].set_index("config").reindex(CONFIGS)
            best = q[rule].max()
            tied = [cf for cf in CONFIGS if q.loc[cf, rule] == best]
            per_fold[fold] = dict(config=tied[0], value=float(best), n_tied=len(tied), tied=tied)
        m = V.groupby("config")[rule].mean().reindex(CONFIGS)
        best = m.max()
        tied = [cf for cf in CONFIGS if m[cf] == best]
        sel[rule] = dict(global_config=tied[0], global_value=float(best), global_n_tied=len(tied), global_tied=tied,
                         per_fold=per_fold, fold_means=m.to_dict())
    return sel, use_S2


TEST_SEED_RULES = ["S1", "S3"]   # lead's change (journal): seeds 1-2 only for the GLOBAL S1 and S3 choices


def test_jobs(sel):
    want = set()
    for rule in TEST_SEED_RULES:
        s = sel.get(rule)
        if s is None:
            continue
        for f in FOLDS:
            for seed in (1, 2):
                want.add((f, s["global_config"], seed))
    jobs = []
    for f, cfg, seed in sorted(want):
        lr, reg = cfg[2:].split("_reg")
        jobs.append(Q.job(f, lr, reg, seed))
    return jobs


# ===================================================================================================================
# reproduction check of the evaluation code (cached rep_probes scores)
def load_ref_scores(det):
    z = np.load(REF / "cache" / f"scores_{det}.npz", allow_pickle=False)
    off = z["off"]
    arr = {s: z[f"seed{s}"] for s in (0, 1, 2)}
    return {str(k): {s: arr[s][off[i]:off[i + 1]] for s in (0, 1, 2)} for i, k in enumerate(z["keys"])}


def stac_vals(C, pairs, c):
    a = np.array([rmax(C.D.series[p["f"]]["stac_single"], c) for p in pairs])
    b = np.array([rmax(C.D.series[p["s"]]["stac_single"], c) for p in pairs])
    return np.where(a > b, 1.0, np.where(a == b, 0.5, 0.0))


def reproduction(C):
    ref = pd.read_csv(REF / "matched_pairs.csv")
    sm = load_ref_scores("safe_mlp")
    rows = []
    mx = 0.0
    for wn, _ in WINDOWS:
        c = C.cut[wn]
        mp = matched_pairs(C, c, lambda m: True)
        gi = np.array([p["gi"] for p in mp])
        st = boot_share(C, gi, stac_vals(C, mp, c))
        vals = [cmpv(np.array([rmax(sm[p["f"]][s], c) for p in mp]), np.array([rmax(sm[p["s"]][s], c) for p in mp]),
                     TOL) for s in (0, 1, 2)]
        sf = boot_share(C, gi, np.mean(vals, 0))
        for det, mine in [("stac_single", st), ("safe_mlp", sf)]:
            r = ref[(ref.detector == det) & (ref.window == wn) & (ref.stat.isin(["deterministic", "seed_mean"]))].iloc[0]
            d = max(abs(r.share - mine["point"]), abs(r.init_lo - mine["init_lo"]), abs(r.init_hi - mine["init_hi"]),
                    abs(r.task_lo - mine["task_lo"]), abs(r.task_hi - mine["task_hi"]))
            mx = max(mx, d)
            rows.append(dict(window=wn, detector=det, n_pairs=len(mp), ref_n_pairs=int(r.n_pairs), share_mine=mine["point"],
                             share_ref=r.share, init_lo=mine["init_lo"], init_hi=mine["init_hi"], task_lo=mine["task_lo"],
                             task_hi=mine["task_hi"], max_abs_diff_vs_ref=d))
            assert len(mp) == int(r.n_pairs)
    assert mx < 1e-12, mx
    return pd.DataFrame(rows)


# ===================================================================================================================
def stage_select():
    t0 = time.time()
    C = Ctx()
    R = reproduction(C)
    R.to_csv(OUT / "repro.csv", index=False)
    print(R.to_string(), flush=True)
    V = validation_table(C)
    si = stepindex_S3(C)
    V["S3_equals_step_index"] = [abs(r.S3 - si[r.fold]) < 1e-12 for r in V.itertuples()]
    n_missing = len(FOLDS) * len(CONFIGS) - len(V)
    assert n_missing == 0, f"{n_missing} sweep runs missing"
    V.to_csv(OUT / "validation_metrics.csv", index=False)
    sel, use_S2 = select(C, V)
    out = dict(rules=RULE_TXT, use_S2=use_S2, selection=sel, step_index_S3=si,
               S2_rule="S2 used only if every fold has >= 100 validation pairs from >= 20 mixed scenes",
               seconds=round(time.time() - t0))
    RC.atomic_write_text(OUT / "selection.json", json.dumps(out, indent=1, default=str))
    rows = []
    for rule, s in sel.items():
        if s is None:
            rows.append(dict(rule=rule, level="skipped"))
            continue
        rows.append(dict(rule=rule, level="global", fold="all", config=s["global_config"], value=s["global_value"],
                         n_tied=s["global_n_tied"]))
        for f, d in s["per_fold"].items():
            rows.append(dict(rule=rule, level="per_fold", fold=f, config=d["config"], value=d["value"], n_tied=d["n_tied"]))
    pd.DataFrame(rows).to_csv(OUT / "selection.csv", index=False)
    jobs = test_jobs(sel)
    (OUT / "jobs_test.json").write_text(json.dumps(jobs, indent=1) + "\n")
    print(json.dumps(out, indent=1, default=str)[:6000])
    print(f"{len(jobs)} test jobs", flush=True)


# ===================================================================================================================
def scores_for(C, choice, seed):
    """choice: {fold: config}; returns key -> score array for every E key (scored by its test fold's model)."""
    out = {}
    for f in FOLDS:
        R = load_run(f, choice[f], seed)
        for k in C.Erow:
            if C.meta[k]["test_fold"] == f:
                out[k] = R[k][0]
    return out


def eval_choice(C, choice, seeds):
    """test metrics for one choice ({fold: config}) over seeds: matched-pair share + same-fold same-task AUROC."""
    S = {s: scores_for(C, choice, s) for s in seeds}
    ens = {k: np.mean([S[s][k] for s in seeds], 0) for k in S[seeds[0]]}
    res = {}
    for wn, _ in WINDOWS:
        c = C.cut[wn]
        mp = matched_pairs(C, c, lambda m: True)
        gi = np.array([p["gi"] for p in mp])
        st = stac_vals(C, mp, c)
        per = [cmpv(np.array([rmax(S[s][p["f"]], c) for p in mp]), np.array([rmax(S[s][p["s"]], c) for p in mp]), TOL)
               for s in seeds]
        mean = np.mean(per, 0)
        ev = cmpv(np.array([rmax(ens[p["f"]], c) for p in mp]), np.array([rmax(ens[p["s"]], c) for p in mp]), TOL)
        r = dict(n_pairs=len(mp), n_inits=len(set(gi)), share=boot_share(C, gi, mean),
                 seed_shares=[float(x.mean()) for x in per], diff=boot_share(C, gi, mean - st),
                 ens_share=boot_share(C, gi, ev), ens_diff=boot_share(C, gi, ev - st), stac=boot_share(C, gi, st),
                 n_ties_seed=[int((x == 0.5).sum()) for x in per])
        tp = test_same_task_pairs(C, c)
        ga = np.array([gix_of(C, f) for f, s, _ in tp])
        gb = np.array([gix_of(C, s) for f, s, _ in tp])
        per = [cmpv(np.array([rmax(S[s_][f], c) for f, s, _ in tp]), np.array([rmax(S[s_][s], c) for f, s, _ in tp]), TOL)
               for s_ in seeds]
        a = np.array([rmax(C.D.series[f]["stac_single"], c) for f, s, _ in tp])
        b = np.array([rmax(C.D.series[s]["stac_single"], c) for f, s, _ in tp])
        stv = np.where(a > b, 1.0, np.where(a == b, 0.5, 0.0))
        m = np.mean(per, 0)
        r.update(auc_n_pairs=len(tp), auc=boot_pairs2(C, ga, gb, m), auc_seed=[float(x.mean()) for x in per],
                 auc_stac=boot_pairs2(C, ga, gb, stv), auc_diff=boot_pairs2(C, ga, gb, m - stv))
        res[wn] = r
    return res


def ref_choice_eval(C):
    """the rep_probes SAFE-MLP (ActProbe-release config, 3 seeds) through the same test code (incl. AUROC)."""
    sm = load_ref_scores("safe_mlp")
    global _RUNS
    fake = {}
    for f in FOLDS:
        for s in (0, 1, 2):
            fake[(f, "REF", s)] = {k: (sm[k][s], None) for k in C.Erow if C.meta[k]["test_fold"] == f}
    _RUNS.update(fake)
    return eval_choice(C, {f: "REF" for f in FOLDS}, [0, 1, 2])


def fmt_ci(d, scale=100, nd=1, key=("init_lo", "init_hi")):
    lo, hi = d.get(key[0], np.nan), d.get(key[1], np.nan)
    return "-" if not np.isfinite(lo) else f"[{lo * scale:.{nd}f}, {hi * scale:.{nd}f}]"


def stage_final():
    t0 = time.time()
    C = Ctx()
    sj = json.loads((OUT / "selection.json").read_text())
    sel = sj["selection"]
    V = pd.read_csv(OUT / "validation_metrics.csv")
    R = pd.read_csv(OUT / "repro.csv")
    # ---------------- test of the selected configurations (3 seeds)
    trows, results = [], {}
    choices = []
    for rule in RULES:
        s = sel.get(rule)
        if s is None:
            continue
        choices.append((rule, "global", {f: s["global_config"] for f in FOLDS}))
        choices.append((rule, "per_fold", {f: s["per_fold"][f]["config"] for f in FOLDS}))
    for rule, level, ch in choices:
        if level == "per_fold":
            seeds = [0]          # lead's change: per-fold variant from the seed-0 runs only
        else:
            seeds = [s for s in (0, 1, 2) if all(have_run(f, ch[f], s) for f in FOLDS)]
        res = eval_choice(C, ch, seeds)
        results[(rule, level)] = res
        for wn, r in res.items():
            trows.append(dict(rule=rule, level=level, n_seeds=len(seeds), seeds=" ".join(map(str, seeds)), configs=" ".join(ch[f] for f in FOLDS) if level == "per_fold"
                              else ch[FOLDS[0]], window=wn, n_pairs=r["n_pairs"], n_inits=r["n_inits"],
                              share=r["share"]["point"], share_init_lo=r["share"]["init_lo"],
                              share_init_hi=r["share"]["init_hi"], share_task_lo=r["share"]["task_lo"],
                              share_task_hi=r["share"]["task_hi"], seed_shares=" ".join(f"{x:.4f}" for x in r["seed_shares"]),
                              sd_seeds=float(np.std(r["seed_shares"], ddof=1)) if len(seeds) > 1 else np.nan,
                              stac=r["stac"]["point"], diff=r["diff"]["point"], diff_init_lo=r["diff"]["init_lo"],
                              diff_init_hi=r["diff"]["init_hi"], diff_task_lo=r["diff"]["task_lo"],
                              diff_task_hi=r["diff"]["task_hi"], ens_share=r["ens_share"]["point"],
                              ens_diff=r["ens_diff"]["point"], ens_diff_init_lo=r["ens_diff"]["init_lo"],
                              ens_diff_init_hi=r["ens_diff"]["init_hi"],
                              n_ties_seed=" ".join(map(str, r["n_ties_seed"])),
                              auc_n_pairs=r["auc_n_pairs"], auc=r["auc"]["point"], auc_init_lo=r["auc"]["init_lo"],
                              auc_init_hi=r["auc"]["init_hi"], auc_seed=" ".join(f"{x:.4f}" for x in r["auc_seed"]),
                              auc_stac=r["auc_stac"]["point"], auc_stac_init_lo=r["auc_stac"]["init_lo"],
                              auc_stac_init_hi=r["auc_stac"]["init_hi"], auc_diff=r["auc_diff"]["point"],
                              auc_diff_init_lo=r["auc_diff"]["init_lo"], auc_diff_init_hi=r["auc_diff"]["init_hi"],
                              auc_diff_task_lo=r["auc_diff"]["task_lo"], auc_diff_task_hi=r["auc_diff"]["task_hi"]))
    ref = ref_choice_eval(C)
    for wn, r in ref.items():
        trows.append(dict(rule="reference", level="rep_probes SAFE-MLP (ActProbe-release config)", n_seeds=3, seeds="0 1 2", configs="ref",
                          window=wn, n_pairs=r["n_pairs"], n_inits=r["n_inits"], share=r["share"]["point"],
                          share_init_lo=r["share"]["init_lo"], share_init_hi=r["share"]["init_hi"],
                          share_task_lo=r["share"]["task_lo"], share_task_hi=r["share"]["task_hi"],
                          seed_shares=" ".join(f"{x:.4f}" for x in r["seed_shares"]),
                          sd_seeds=float(np.std(r["seed_shares"], ddof=1)), stac=r["stac"]["point"],
                          diff=r["diff"]["point"], diff_init_lo=r["diff"]["init_lo"], diff_init_hi=r["diff"]["init_hi"],
                          diff_task_lo=r["diff"]["task_lo"], diff_task_hi=r["diff"]["task_hi"],
                          ens_share=r["ens_share"]["point"], ens_diff=r["ens_diff"]["point"],
                          ens_diff_init_lo=r["ens_diff"]["init_lo"], ens_diff_init_hi=r["ens_diff"]["init_hi"],
                          n_ties_seed=" ".join(map(str, r["n_ties_seed"])), auc_n_pairs=r["auc_n_pairs"],
                          auc=r["auc"]["point"], auc_init_lo=r["auc"]["init_lo"], auc_init_hi=r["auc"]["init_hi"],
                          auc_seed=" ".join(f"{x:.4f}" for x in r["auc_seed"]), auc_stac=r["auc_stac"]["point"],
                          auc_stac_init_lo=r["auc_stac"]["init_lo"], auc_stac_init_hi=r["auc_stac"]["init_hi"],
                          auc_diff=r["auc_diff"]["point"], auc_diff_init_lo=r["auc_diff"]["init_lo"],
                          auc_diff_init_hi=r["auc_diff"]["init_hi"], auc_diff_task_lo=r["auc_diff"]["task_lo"],
                          auc_diff_task_hi=r["auc_diff"]["task_hi"]))
    T = pd.DataFrame(trows)
    T.to_csv(OUT / "test_results.csv", index=False)
    # ---------------- transparency: every config, seed 0, test (NOT a selection)
    xrows = []
    for cfg in CONFIGS:
        res = eval_choice(C, {f: cfg for f in FOLDS}, [0])
        for wn, r in res.items():
            xrows.append(dict(config=cfg, window=wn, share=r["share"]["point"], share_init_lo=r["share"]["init_lo"],
                              share_init_hi=r["share"]["init_hi"], diff=r["diff"]["point"], auc=r["auc"]["point"],
                              auc_stac=r["auc_stac"]["point"], n_ties=r["n_ties_seed"][0],
                              n_folds_collapsed=int(V[(V.config == cfg)][["collapsed_high", "collapsed_low"]].any(axis=1).sum()),
                              val_S1_mean=float(V[V.config == cfg].S1.mean()), val_S2_mean=float(V[V.config == cfg].S2.mean()),
                              val_S3_mean=float(V[V.config == cfg].S3.mean())))
    X = pd.DataFrame(xrows)
    X.to_csv(OUT / "transparency_test_all_configs.csv", index=False)
    write_md(C, sj, V, R, T, X, t0)


# ===================================================================================================================
def write_md(C, sj, V, R, T, X, t0):
    sel = sj["selection"]
    res = [json.loads((OUT / "runs" / f / cf / "seed0" / "result.json").read_text()) for f in FOLDS for cf in CONFIGS]
    tsec = [r["train_seconds"] for r in res]
    md = ["# S: SAFE-MLP grid on the own hidden states, selected on validation scenes, scored on the E matched pairs",
          "", f"Generated by scripts/rep_probes_sweep_analyze.py ({time.strftime('%Y-%m-%d %H:%M')}); runs by "
          "scripts/rep_probes_sweep_train.py (driver scripts/rep_probes_sweep.sh). CPU only.", "",
          "## Protocol as run", "",
          "- Grid. SAFE's 72 MLP configurations (results/safe_own/sweep_mlp_agg) are 6 feature/token choices "
          "(pre_logits / encoded x token 0 / 1 / mean of pi0-FAST) x 4 learning rates {1e-5, 1e-4, 3e-4, 1e-3} x 3 "
          "lambda_reg {1e-3, 1e-2, 1e-1}. The own SmolVLA hidden state is ONE stored feature (row-0 [agent-view, wrist, "
          "language] mean-pooled prefix outputs, 2880-d, the rep_probes input; no per-token or per-layer vectors were "
          "logged), so the feature/token axis has no counterpart: the grid run here is the 12 (lr, lambda_reg) configs "
          "on that feature, all of them, x 5 outer folds, training seed 0.",
          "- Model / loss / optimiser = SAFE's own code (third_party/SAFE failure_prob: IndepModel Linear(2880,256)-ReLU-"
          "Linear(256,1)-Sigmoid with cumsum over calls; success relu(score), failure -score, mean over valid calls, class "
          "weights 1/freq with freq = (count+1)/n; lambda_reg x sum of squared weights; Adam, constant lr, batch 512 "
          "rollouts, 1000 epochs, FINAL model, no early stopping or checkpoint selection, seed_everything(seed) before "
          "init). The projector is evaluated on the valid calls only instead of padded tensors; loss and gradients equal "
          "SAFE's forward_compute_loss on a padded batch (max relative gradient difference 4.5e-7, "
          "scratch/v5/equiv_*/check_equiv.json). Inputs z-scored with the outer fold's train-part statistics (identical to "
          "the reference model's stored norm, asserted per run). Epochs were not reduced (SAFE's schedule has no "
          "early stopping on validation loss); the grid was not halved (see Run time).",
          "- Outer folds = rep_probes' (results/own/audit/folds/all40 seen_0..4; models trained on campaign 1 only; "
          "every E episode is scored by the fold model whose test part contains its scene). Inner validation = the fold's "
          "existing 'val' part: 20 % of the non-test scenes (both campaign-1 twins together), stratified by task x outcome "
          "pattern, random_state = k. The model that scores the test fold is trained on the 'train' part only (2,560 "
          "episodes); nothing is refitted on train + validation, for any configuration. (The reference SAFE-MLP of "
          "rep_probes used the same train part and used the val part for best-val-AUC checkpointing.)",
          "- Validation sets: S1 / S2 use the E episodes (campaign-1 seed 0 [+ seed 1 in the LIVING_ROOM tasks] + "
          "campaign-2 seeds 2-5) of the fold's 80 LIBERO-10 validation scenes; S3 uses the fold's whole val part "
          "(640 campaign-1 episodes, 40 tasks) like SAFE's val_seen. No test-part scene of a fold enters its selection.",
          "- Rules: S1 = same-task at-risk AUROC at q = 0.25 (c = 13 calls; failing x successful episode of one task, "
          "successful one running at c; running max; ties |diff| <= 1e-6 count 0.5); S2 = matched-pair share at q = 0.25 "
          "(rep_probes definition), used only if every fold has >= 100 validation pairs from >= 20 mixed scenes (fixed "
          "before the results); S3 = SAFE's falert_early_roc_auc (pooled ROC-AUC of the max score over the first "
          "task_min_step calls; task_min_step = shortest of the task's 100 campaign-1 episodes). Per fold: argmax; global: "
          "argmax of the 5-fold mean. Ties -> first in grid order (counts reported).",
          "- Collapse = results/safe_own/sweep_mlp_agg criterion: per-call sigmoid g on the validation split with 5th "
          "percentile > 0.99 (high; cumsum = step index) or 95th percentile < 0.01 (low).",
          "- Test (reduced by the lead to save CPU): the GLOBAL S1 choice and the GLOBAL S3 choice are trained with seeds 1 and 2 as well (seed 0 = the sweep run); a different S2 global choice and every per-fold variant are reported from seed 0 only; "
          "share = mean over the 3 seeds of the per-pair values (as rep_probes' 'seed mean'); 95 % percentile bootstrap, "
          "2,000 draws, the SAME resamples as rep_probes ([init] = scenes within task, [task] = tasks); differences = "
          "per pair minus STAC-Single on the same pairs. Same-task AUROC on test: pairs of one task whose two scenes are in "
          "the test part of the same outer fold (scored by one fold model), pooled; STAC-Single on the same pairs.", ""]
    md += ["## Reproduction check (evaluation code on the cached rep_probes scores)", "",
           RC.fmt_table([[r.window, r.detector, r.n_pairs, f"{100 * r.share_mine:.1f}", f"{100 * r.share_ref:.1f}",
                          f"[{100 * r.init_lo:.1f}, {100 * r.init_hi:.1f}]", f"{r.max_abs_diff_vs_ref:.1e}"]
                         for r in R.itertuples()],
                        ["cutoff", "detector", "pairs", "share here", "rep_probes", "[init]", "max |diff| (share + CI ends)"]),
           ""]
    # selection table
    md += ["## Selection (validation scenes only)", ""]
    nS2 = V.groupby("fold")[["n_S1_pairs", "n_S2_pairs", "n_S2_mixed_scenes", "n_val_E", "n_val_part"]].first()
    md += ["Validation set sizes per fold: " + "; ".join(
        f"{f}: {int(r.n_val_E)} E episodes / {int(r.n_S1_pairs)} same-task pairs / {int(r.n_S2_pairs)} matched pairs "
        f"from {int(r.n_S2_mixed_scenes)} mixed scenes; val part {int(r.n_val_part)} episodes"
        for f, r in nS2.iterrows()) + f". S2 used: {sj['use_S2']}.", ""]
    rows = []
    for rule in RULES:
        s = sel.get(rule)
        if s is None:
            rows.append([rule, RULE_TXT[rule], "skipped", "", "", ""])
            continue
        g = s["global_config"]
        coll = V[V.config == g][["collapsed_high", "collapsed_low"]].any(axis=1).sum()
        rows.append([rule, RULE_TXT[rule], f"global: {g}" + (f" ({s['global_n_tied']} tied)" if s["global_n_tied"] > 1 else ""),
                     f"{s['global_value']:.3f}", f"{coll}/5", ""])
        for f in FOLDS:
            d = s["per_fold"][f]
            c2 = bool(V[(V.config == d["config"]) & (V.fold == f)][["collapsed_high", "collapsed_low"]].any(axis=1).iloc[0])
            rows.append([rule, "", f"{f}: {d['config']}" + (f" ({d['n_tied']} tied)" if d["n_tied"] > 1 else ""),
                         f"{d['value']:.3f}", "yes" if c2 else "no", ""])
    md.append(RC.fmt_table(rows, ["rule", "metric", "chosen", "validation value", "collapsed (folds)", ""]))
    # collapse counts
    cc = V.assign(coll=V.collapsed_high | V.collapsed_low).groupby("config").agg(
        n_high=("collapsed_high", "sum"), n_low=("collapsed_low", "sum"), n_coll=("coll", "sum"),
        n_stepidx=("S3_equals_step_index", "sum")).reindex(CONFIGS)
    md += ["", f"Collapse over the {len(CONFIGS)} configs x 5 folds: {int(cc.n_coll.sum())} of {5 * len(CONFIGS)} fold "
           f"runs collapsed ({int(cc.n_high.sum())} high = step-index-like, {int(cc.n_low.sum())} low); configs collapsed in "
           f"all 5 folds: {int((cc.n_coll == 5).sum())}, in some folds: {int(((cc.n_coll > 0) & (cc.n_coll < 5)).sum())}, "
           f"in none: {int((cc.n_coll == 0).sum())}. Fold runs whose S3 equals the step-index reference exactly: "
           f"{int(cc.n_stepidx.sum())}.", ""]
    vr = []
    for cfg in CONFIGS:
        q = V[V.config == cfg]
        vr.append([cfg, f"{q.S1.mean():.3f}", f"{q.S2.mean():.3f}", f"{q.S3.mean():.3f}",
                   f"{q.g_p5.median():.3g} / {q.g_p95.median():.3g}", f"{int(cc.loc[cfg, 'n_high'])}/{int(cc.loc[cfg, 'n_low'])}"])
    md += ["Validation values per configuration (mean over the 5 folds; per fold in validation_metrics.csv):", "",
           RC.fmt_table(vr, ["config", "S1 same-task AUROC q=0.25", "S2 matched share q=0.25", "S3 SAFE falert_early",
                             "g p5 / p95 (median over folds)", "collapsed high / low (folds)"]), ""]
    # test table
    md += ["## Test: E matched pairs (held-out scenes), selected configurations, 3 seeds", "",
           "Seeds: 3 (0-2) only for the GLOBAL S1 and S3 choices (lead's change of the test stage); the per-fold variants and a different S2 global choice are seed 0 only (marked). Share = seed mean (sd over the seed shares); intervals [init] / [task]. Difference = minus STAC-Single on the "
           "same pairs, points. AUROC = same-task at-risk AUROC on same-fold test pairs.", ""]
    rows = []
    for r in T.itertuples():
        rows.append([r.rule, r.level, r.configs, r.window, (f"{100 * r.share:.1f} ± {100 * r.sd_seeds:.1f} ({r.n_seeds} seeds)" if r.n_seeds > 1 else f"{100 * r.share:.1f} (seed 0 only)"),
                     f"[{100 * r.share_init_lo:.1f}, {100 * r.share_init_hi:.1f}] [{100 * r.share_task_lo:.1f}, {100 * r.share_task_hi:.1f}]",
                     f"{100 * r.stac:.1f}",
                     f"{100 * r.diff:+.1f} [{100 * r.diff_init_lo:.1f}, {100 * r.diff_init_hi:.1f}] [{100 * r.diff_task_lo:.1f}, {100 * r.diff_task_hi:.1f}]",
                     f"{100 * r.ens_share:.1f}", f"{r.n_pairs} / {r.n_inits}",
                     f"{100 * r.auc:.1f} [{100 * r.auc_init_lo:.1f}, {100 * r.auc_init_hi:.1f}]",
                     f"{100 * r.auc_stac:.1f}",
                     f"{100 * r.auc_diff:+.1f} [{100 * r.auc_diff_init_lo:.1f}, {100 * r.auc_diff_init_hi:.1f}] [{100 * r.auc_diff_task_lo:.1f}, {100 * r.auc_diff_task_hi:.1f}]",
                     r.auc_n_pairs])
    md.append(RC.fmt_table(rows, ["rule", "choice", "config", "cutoff", "share", "[init] [task]", "STAC-Single",
                                  "minus STAC, pts [init] [task]", "seed ensemble", "pairs / inits", "same-task AUROC [init]",
                                  "STAC-Single AUROC", "AUROC minus STAC [init] [task]", "AUROC pairs"]))
    # transparency
    md += ["", "## Transparency (NOT a selection): test matched-pair share of every configuration, seed 0", "",
           "Selected configurations are marked; nothing here was used to choose anything.", ""]
    marks = defaultdict(list)
    for rule in RULES:
        s = sel.get(rule)
        if s:
            marks[s["global_config"]].append(f"{rule} global")
    rows = []
    for cfg in CONFIGS:
        a = X[(X.config == cfg) & (X.window == "q=0.25")].iloc[0]
        b = X[(X.config == cfg) & (X.window == "q=0.50")].iloc[0]
        rows.append([cfg, f"{100 * a.share:.1f}", f"{100 * b.share:.1f}", f"{100 * a.auc:.1f}", f"{100 * b.auc:.1f}",
                     int(a.n_ties), f"{a.n_folds_collapsed}/5", ", ".join(marks.get(cfg, []))])
    md.append(RC.fmt_table(rows, ["config", "share q=0.25", "share q=0.50", "AUROC q=0.25", "AUROC q=0.50",
                                  "tied pairs q=0.25", "collapsed folds", "selected by"]))
    for wn in ["q=0.25", "q=0.50"]:
        x = X[X.window == wn].share.values * 100
        st = T[(T.window == wn)].stac.iloc[0] * 100
        md.append(f"\n{wn}: min {x.min():.1f} / median {np.median(x):.1f} / max {x.max():.1f} over {len(x)} configs "
                  f"(STAC-Single {st:.1f}); configs above STAC-Single: {int((x > st).sum())}.")
        for rule in RULES:
            s = sel.get(rule)
            if s:
                v = X[(X.config == s["global_config"]) & (X.window == wn)].share.iloc[0] * 100
                rank = int((x > v + 1e-9).sum()) + 1
                md.append(f"  {rule} global choice {s['global_config']}: seed-0 share {v:.1f}, rank {rank} of {len(x)}.")
    md += ["", "## Run time", "",
           f"Sweep: {len(res)} runs, train time per run median {np.median(tsec) / 60:.1f} min (min {min(tsec) / 60:.1f}, "
           f"max {max(tsec) / 60:.1f}), 8 parallel 1-thread processes, nice 15. Analysis {time.time() - t0:.0f} s.", "",
           "## Files", "",
           "- results/rep_probes_sweep/runs/<fold>/<config>/seed<s>/: scores.npz (per-call score = cumsum, g = sigmoid "
           "output; keys = val part + E / campaign-1 L10 episodes of the fold's val and test scenes), model.pt, result.json.",
           "- repro.csv, validation_metrics.csv (fold x config: S1, S2, S3, pair counts, collapse stats), selection.csv / "
           "selection.json, test_results.csv (selected configs, 3 seeds, + the rep_probes reference SAFE-MLP through "
           "the same code), transparency_test_all_configs.csv (seed 0, every config; NOT a selection), jobs_*.json."]
    RC.atomic_write_text(OUT / "summary.md", "\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    sys.path.insert(0, str(RC.RUN / "src"))
    {"select": stage_select, "final": stage_final}[sys.argv[1]]()
