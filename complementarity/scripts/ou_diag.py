"""X2c: diagnosis of the failed B7 shuffled-label check of the one-update monitor U (phase 2; EXPLORATORY).
Everything here is NOT pre-specified: a diagnosis after the result. It changes no pre-specified reading.

Question: why is U trained on labels permuted WITHIN task above chance on the same-scene pairs at c = 25 under the
current score? Hypothesis H: the within-task permutation keeps the between-task differences of the failure rate in
the training labels; any input feature that predicts the task-level failure rate can then be learned, and such
features may also differ between the replicates of one scene. Two label controls (ou_run.py --label-mode):
bernoulli_task (truth-free, P1) and shuffle_global (P2), designed like run negctl_extra (variant every, c = 25,
seeds 3-12, label seed = training seed, same folds and grid).

  # 1) verify the observations on the stored shuffled-label scores (negctl, negctl_extra); label-free motion stats
  $COMP_PY -B complementarity/scripts/ou_diag.py observe --out $COMP_WORK/out/07_one_update
  # 2) after training and `ou_eval.py scores` / `negctl` of diag_bern and diag_global: label fingerprints of every
  #    model, the three label schemes side by side, per task, predictions P1-P3, B7-style level check of each scheme
  $COMP_PY -B complementarity/scripts/ou_diag.py fingerprints --runs diag_bern,diag_global --out $COMP_WORK/out/07_one_update
  $COMP_PY -B complementarity/scripts/ou_diag.py compare --out $COMP_WORK/out/07_one_update
  # 3) only if P1 held under its fixed criteria (no leak): B7 level rule for every scheme as a measured fact, and the
  #    label-free motion statistics as scores next to STAC-Single and the same-scoring M4 (both refuse otherwise)
  $COMP_PY -B complementarity/scripts/ou_diag.py levelcheck --out $COMP_WORK/out/07_one_update
  $COMP_PY -B complementarity/scripts/ou_diag.py motion --out $COMP_WORK/out/07_one_update
  #    (X2c-fix: P1 missed one sub-condition, no leak pattern; on the orchestrator's decision the motion scores were
  #    computed with --override-p1-gate '<reason>', which is written into diag_motion_scores.csv)
  # 3b) rough seed-level interval of the label-control AUROCs (reads diag_label_schemes.csv only)
  $COMP_PY -B complementarity/scripts/ou_diag.py seedci --out $COMP_WORK/out/07_one_update
  # 4) figure (reads only the CSVs)
  $COMP_PY -B complementarity/scripts/ou_diag.py figure --out $COMP_WORK/out/07_one_update --fig-dir $COMP_WORK/out/07_one_update/figures

Conventions as ou_eval.py: same-scene pairs of comp.pairs (815 pairs / 151 scenes at c = 25), tie tolerance 1e-6
for learned scores and 0 for the deterministic motion statistics and STAC-Single, pair values of the training seeds
averaged per pair before the scene bootstrap (2,000 resamples within task, seed 20261118). Per-seed values = the
AUROC of one seed's models on the same pairs (the scene bootstrap does not include the randomness of the labels and
of training; the range over seeds is reported next to every interval).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):     # shared servers: cap BLAS threads
    os.environ.setdefault(_v, "4")

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ou_eval as OE  # noqa: E402
from comp import pairs as CP, rq3_data as RD  # noqa: E402

STATUS = "not pre-specified; diagnosis after the result (X2c)"
C = 25
SCHEMES = [  # (run, label scheme, seeds)
    ("negctl", "within-task permutation (pre-specified B7 run)", "0-2"),
    ("negctl_extra", "within-task permutation", "3-12"),
    ("diag_bern", "truth-free Bernoulli(p_task)", "3-12"),
    ("diag_global", "permutation across all tasks", "3-12"),
]
FOCUS = "LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_basket"
SHORT = {
    "KITCHEN_SCENE3": "K3 moka pot on stove", "KITCHEN_SCENE4": "K4 bowl in drawer", "KITCHEN_SCENE6": "K6 mug in microwave",
    "KITCHEN_SCENE8": "K8 two moka pots", "LIVING_ROOM_SCENE1": "LR1 soup + cream cheese",
    "LIVING_ROOM_SCENE2_put_both_the_alphabet": "LR2 soup + tomato sauce",
    "LIVING_ROOM_SCENE2_put_both_the_cream": "LR2 cream cheese + butter", "LIVING_ROOM_SCENE5": "LR5 two mugs on plates",
    "LIVING_ROOM_SCENE6": "LR6 mug + pudding", "STUDY_SCENE1": "S1 book in caddy"}


def short(task: str) -> str:
    t = str(task).split("/")[-1]
    for k in sorted(SHORT, key=len, reverse=True):
        if t.startswith(k):
            return SHORT[k]
    return t[:24]


def args_ns(a, run):
    ns = argparse.Namespace(**vars(a))
    ns.run = run
    return ns


def load_run(a, run):
    p = OE.scores_path(a, "every", C, run)
    if not p.exists():
        return None
    o = OE.load_scores(a, "every", C, run)
    keys = o["keys"].astype(str)
    tf = o["test_fold"]
    ar = np.arange(len(keys))
    st = o["stale_allfolds"][tf, :, ar].transpose(1, 0, 2).astype(float)     # (S, N, c) test-fold model
    fr = o["fresh_allfolds"][tf, :, ar].transpose(1, 0, 2).astype(float)
    sc = {"uF": o["uF"], "uR": o["uR"], "rR": o["rR"], "rF": o["rF"], "call0": st[..., 0]}
    return dict(keys=keys, seeds=o["seeds"].astype(int), st=st, fr=fr, sc=sc)


def task_table(d) -> pd.DataFrame:
    """Failure rate per task: all 3,000 episodes, set E, episodes still running at call c (n_calls >= c), and the
    mean over the five folds of the rate among the fit (training + validation) episodes."""
    from comp import one_update as OU
    rows = []
    fit_rates = []
    for f in range(RD.N_FOLDS):
        sp = RD.make_split(d, f)
        fit = np.sort(np.concatenate([sp.train, sp.val]))
        fit_rates.append(OU.task_fail_rates(d.fail.astype(float), d.task_id, fit, d.n_tasks))
    fit_rates = np.array(fit_rates)
    run25 = np.asarray(d.n_calls) >= C
    for t in range(d.n_tasks):
        m = d.task_id == t
        rows.append(dict(task=str(d.tasks[t]), task_short=short(d.tasks[t]), n_episodes=int(m.sum()),
                         fail_rate_all=float(d.fail[m].mean()), fail_rate_E=float(d.fail[m & (d.in_E == 1)].mean()),
                         n_running_c25=int((m & run25).sum()), fail_rate_running_c25=float(d.fail[m & run25].mean()),
                         fail_rate_fit_mean_over_folds=float(fit_rates[:, t].mean()),
                         fail_rate_fit_min=float(fit_rates[:, t].min()), fail_rate_fit_max=float(fit_rates[:, t].max())))
    rows.append(dict(task="ALL", task_short="all", n_episodes=int(d.N), fail_rate_all=float(d.fail.mean()),
                     fail_rate_E=float(d.fail[d.in_E == 1].mean()), n_running_c25=int(run25.sum()),
                     fail_rate_running_c25=float(d.fail[run25].mean())))
    return pd.DataFrame(rows)


def per_task_seed(pr, keys, arr, tol=OE.TOL) -> pd.DataFrame:
    """Per (seed, task): AUROC on the pairs of that task (seed-wise pair values)."""
    M = pr.value_matrix(OE.seed_dicts(keys, arr)) if tol == OE.TOL else CP.pair_value_matrix(
        OE.seed_dicts(keys, arr), pr.P, tol)
    task = np.asarray(pr.P.task)
    rows = []
    for t in np.unique(task):
        m = task == t
        for si in range(M.shape[0]):
            rows.append(dict(task=t, task_short=short(t), seed_index=si, n_pairs=int(m.sum()),
                             n_scenes=int(len(np.unique(np.asarray(pr.P.gi)[m]))), auroc=float(M[si][m].mean())))
    return pd.DataFrame(rows), M


def level_rows(pr, keys, sc, seeds, run, scheme) -> list:
    rows = []
    Ms = {}
    for item in ("uF", "uR", "rR", "rF", "call0"):
        r, M = OE.auroc_row(pr, OE.seed_dicts(keys, sc[item]), item)
        Ms[item] = M
        ps = M.mean(1)
        r = dict(run=run, scheme=scheme, seeds=seeds, item=item, point=r["point"], init_lo=r["init_lo"],
                 init_hi=r["init_hi"], task_lo=r["task_lo"], task_hi=r["task_hi"], n_pairs=r["n_pairs"],
                 n_scenes=r["n_cells"], n_seeds=len(ps), seed_mean=float(ps.mean()),
                 seed_sd=float(ps.std(ddof=1)) if len(ps) > 1 else np.nan, seed_min=float(ps.min()),
                 seed_max=float(ps.max()), n_seeds_above_05=int((ps > 0.5).sum()), status=STATUS)
        rows.append(r)
    dr = OE.contrast_row(pr, Ms["uF"], Ms["uR"], "uF - uR")
    pd_ = (Ms["uF"] - Ms["uR"]).mean(1)
    rows.append(dict(run=run, scheme=scheme, seeds=seeds, item="uF - uR", point=dr["point"], init_lo=dr["init_lo"],
                     init_hi=dr["init_hi"], task_lo=dr["task_lo"], task_hi=dr["task_hi"], n_pairs=dr["n_pairs"],
                     n_scenes=dr["n_cells"], n_seeds=len(pd_), seed_mean=float(pd_.mean()),
                     seed_sd=float(pd_.std(ddof=1)) if len(pd_) > 1 else np.nan, seed_min=float(pd_.min()),
                     seed_max=float(pd_.max()), n_seeds_above_05=np.nan, status=STATUS))
    return rows, Ms


# ----------------------------------------------------------------------------------------------------------------
def path_stats(d, c: int) -> dict:
    """Label-free motion statistics of every episode from the proprioception P (end-effector position = P[..., :3])
    at the calls 0..min(L, c)-1: path = sum of |p_t - p_{t-1}| over those calls; last5 = sum over the five intervals
    ending at the last call used (calls k-5..k-1, k = min(L, c); fewer if k < 6)."""
    pos = np.asarray(d.P[..., :3], float)
    step = np.linalg.norm(np.diff(pos, axis=1), axis=-1)          # (N, T-1): interval t-1 -> t
    k = np.minimum(np.asarray(d.L), c)
    path = np.array([step[i, :max(k[i] - 1, 0)].sum() for i in range(d.N)])
    last5 = np.array([step[i, max(k[i] - 1 - 5, 0):max(k[i] - 1, 0)].sum() for i in range(d.N)])
    return dict(path=path, last5=last5, k=k)


def cmd_observe(a):
    """Step 1: verify the orchestrator's observations on the stored shuffled-label scores (uses test labels only
    through the same-scene pair values, as the pre-specified check does)."""
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    d = RD.load_dataset(a.dataset)
    tt = task_table(d)
    tt.to_csv(out / "diag_task_rates.csv", index=False)
    print(tt.round(3).to_string())
    pr = OE.WithinScene(C)
    keys_ds = d.keys.astype(str)
    pts, curve, lev = [], [], []
    for run, scheme, seeds in SCHEMES[:2]:
        R = load_run(a, run)
        assert np.array_equal(R["keys"], keys_ds)
        rows, _ = level_rows(pr, R["keys"], R["sc"], seeds, run, scheme)
        lev += rows
        for item in ("uF", "uR", "rR", "call0"):
            df, _ = per_task_seed(pr, R["keys"], R["sc"][item])
            df.insert(0, "item", item)
            df.insert(0, "run", run)
            df["seed"] = R["seeds"][df.seed_index.values]
            pts.append(df)
        for t in range(C):                                    # per-call curve on the c = 25 pairs
            for br, arr in (("stale", R["st"][..., t]), ("fresh", R["fr"][..., t])):
                r, M = OE.auroc_row(pr, OE.seed_dicts(R["keys"], arr), f"{br} call {t}")
                ps = M.mean(1)
                curve.append(dict(run=run, branch=br, call=t, point=r["point"], init_lo=r["init_lo"],
                                  init_hi=r["init_hi"], seed_min=float(ps.min()), seed_max=float(ps.max()),
                                  n_pairs=r["n_pairs"], status=STATUS))
    P = pd.concat(pts, ignore_index=True)
    P["status"] = STATUS
    P.to_csv(out / "diag_observe_per_task_seed.csv", index=False)
    rate = tt.set_index("task").fail_rate_all
    S = (P.groupby(["run", "item", "task", "task_short", "n_pairs", "n_scenes"])
         .auroc.agg(seed_mean="mean", seed_min="min", seed_max="max", n_seeds="size",
                    n_seeds_ge_062=lambda x: int((x >= 0.62).sum()), n_seeds_gt_05=lambda x: int((x > 0.5).sum()))
         .reset_index())
    S["fail_rate_all"] = S.task.map(rate)
    S["status"] = STATUS
    S.to_csv(out / "diag_observe_per_task.csv", index=False)
    pd.DataFrame(lev).to_csv(out / "diag_observe_levels.csv", index=False)
    pd.DataFrame(curve).to_csv(out / "diag_observe_percall.csv", index=False)
    print(S[S.run == "negctl_extra"].sort_values(["item", "fail_rate_all"]).round(3).to_string())
    print(pd.DataFrame(lev).round(3).to_string())
    cv = pd.DataFrame(curve)
    print(cv.pivot_table(index="call", columns=["run", "branch"], values="point").round(3).to_string())
    # observation 3: label-free motion statistics within the c = 25 pairs
    ms = path_stats(d, C)
    ki = d.key_index()
    fi = np.array([ki[k] for k in pr.P.f_key])
    si = np.array([ki[k] for k in pr.P.s_key])
    res = dict(status=STATUS, n_pairs=int(len(fi)), definition=path_stats.__doc__)
    for nm in ("path", "last5"):
        x = ms[nm]
        res[nm] = dict(share_failure_smaller=float(np.mean(x[fi] < x[si])), share_equal=float(np.mean(x[fi] == x[si])),
                       share_failure_smaller_ties_half=float(np.mean((x[fi] < x[si]) + 0.5 * (x[fi] == x[si]))))
    # alternative 'last five calls' = four intervals between calls k-5 .. k-1 (reported only for comparison)
    pos = np.asarray(d.P[..., :3], float)
    step = np.linalg.norm(np.diff(pos, axis=1), axis=-1)
    alt = np.array([step[i, max(ms["k"][i] - 5, 0):max(ms["k"][i] - 1, 0)].sum() for i in range(d.N)])
    res["last5_four_intervals"] = dict(share_failure_smaller=float(np.mean(alt[fi] < alt[si])))
    (out / "diag_observe_motion.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


# ----------------------------------------------------------------------------------------------------------------
def cmd_fingerprints(a):
    """Every model file of the given runs: the stored label fingerprint (y_fit_sha), label mode and per-task fit
    rate equal those of comp.one_update.make_fit_labels(fold, seed) recomputed here; the stored part equals the
    split; every model has 4 grid configurations x 5 folds x 10 seeds."""
    from comp import one_update as OU
    d = RD.load_dataset(a.dataset)
    sp = {f: RD.make_split(d, f) for f in range(RD.N_FOLDS)}
    mode = {"diag_bern": "bernoulli_task", "diag_global": "shuffle_global", "negctl_extra": "shuffle_task",
            "negctl": "shuffle_task"}
    rows = []
    for run in OE.strs(a.runs):
        md = OE.ou_root(a) / "runs" / run / "models"
        n = bad = 0
        shas = {}
        for p in sorted(md.glob("ou-*.npz")):
            m = OE.RT.read_meta(p)
            y, info = OU.make_fit_labels(d, sp[m["fold"]], mode[run], m["seed"])
            sha = hashlib.sha1(np.nan_to_num(y, nan=-1.0).astype(np.int8).tobytes()).hexdigest()
            with np.load(p, allow_pickle=False) as z:
                part = z["part"]
            ok = (m.get("y_fit_sha") == sha and np.array_equal(part, sp[m["fold"]].part(d.N))
                  and (run.startswith("negctl") or m.get("label_mode") == mode[run]))
            n += 1
            bad += int(not ok)
            shas[(m["fold"], m["seed"])] = sha
        rows.append(dict(run=run, label_mode=mode[run], n_models=n, n_mismatch=bad,
                         n_distinct_label_sets=len(set(shas.values())), n_fold_seed=len(shas), pass_=bool(n == 200
                                                                                                         and bad == 0)))
    df = pd.DataFrame(rows)
    df["status"] = STATUS
    df.to_csv(Path(a.out) / "diag_fingerprints.csv", index=False)
    print(df.to_string())


def cmd_compare(a):
    """The label schemes side by side (diag_label_schemes.csv), per task (diag_label_schemes_per_task.csv) and the
    outcome of the predictions fixed in predictions.json (diag_predictions_outcome.json)."""
    out = Path(a.out)
    d = RD.load_dataset(a.dataset)
    tt = task_table(d)
    rate = tt.set_index("task").fail_rate_all
    pr = OE.WithinScene(C)
    lev, pts, Mall = [], [], {}
    for run, scheme, seeds in SCHEMES:
        R = load_run(a, run)
        if R is None:
            sys.exit(f"no score file for run {run}: run ou_eval.py scores first")
        rows, Ms = level_rows(pr, R["keys"], R["sc"], seeds, run, scheme)
        lev += rows
        Mall[run] = Ms
        for item in ("uF", "uR", "rR", "call0"):
            df, _ = per_task_seed(pr, R["keys"], R["sc"][item])
            df.insert(0, "item", item)
            df.insert(0, "scheme", scheme)
            df.insert(0, "run", run)
            pts.append(df)
    L = pd.DataFrame(lev)
    # matched comparison with the within-task permutation of the same seeds 3-12 (same pairs and resamples)
    for run in ("diag_bern", "diag_global"):
        for item in ("uF", "uR"):
            st = pr.bootstrap(Mall[run][item].mean(0) - Mall["negctl_extra"][item].mean(0))
            L = pd.concat([L, pd.DataFrame([dict(run=run, scheme=dict((r, s) for r, s, _ in SCHEMES)[run],
                                                 seeds="3-12", item=f"{item}: this scheme - within-task permutation",
                                                 point=st.point, init_lo=st.lo("init"), init_hi=st.hi("init"),
                                                 task_lo=st.lo("task"), task_hi=st.hi("task"), n_pairs=st.n_pairs,
                                                 n_scenes=st.n_cells, status=STATUS)])], ignore_index=True)
    L.to_csv(out / "diag_label_schemes.csv", index=False)
    P = pd.concat(pts, ignore_index=True)
    S = (P.groupby(["run", "scheme", "item", "task", "task_short", "n_pairs", "n_scenes"])
         .auroc.agg(seed_mean="mean", seed_min="min", seed_max="max", n_seeds="size",
                    n_seeds_ge_062=lambda x: int((x >= 0.62).sum()), n_seeds_gt_05=lambda x: int((x > 0.5).sum()))
         .reset_index())
    S["fail_rate_all"] = S.task.map(rate)
    S["status"] = STATUS
    S.to_csv(out / "diag_label_schemes_per_task.csv", index=False)
    print(L.round(3).to_string())
    print(S[S.item.isin(["uR", "uF"])].pivot_table(index=["task_short", "fail_rate_all"], columns=["run", "item"],
                                                    values="seed_mean").round(3).to_string())
    outcome(a, L, S)


def require_p1(a) -> dict:
    """Items 5a and 5b of the task were to be added if and only if P1 held (no leak). The gate stays: without
    --override-p1-gate the item refuses. With it (a reason is required) the item runs and the returned record, which
    every output of the item carries, says that the gate was overridden, why, and what the gate had found."""
    o = json.loads((Path(a.out) / "diag_predictions_outcome.json").read_text())
    held = bool(o["P1"]["held"] and not o["leak_suspected"])
    rec = dict(p1_held=bool(o["P1"]["held"]), leak_suspected=bool(o["leak_suspected"]), gate_passed=held,
               override_used=False, override_reason="")
    if held:
        return rec
    reason = (getattr(a, "override_p1_gate", None) or "").strip()
    if not reason:
        sys.exit("P1 did not hold under its fixed criteria (diag_predictions_outcome.json): item not run "
                 "(use --override-p1-gate '<reason>' only on an explicit decision, recorded in the output)")
    if o["leak_suspected"]:
        sys.exit("a leak pattern was found: the gate cannot be overridden")
    rec.update(override_used=True, override_reason=reason)
    print("WARNING: P1 gate overridden:", reason)
    return rec


def cmd_levelcheck(a):
    """Item 5b (only if P1 held): the B7 level rule applied to every label scheme as a measured fact, no reading of
    Delta-Update. Writes diag_level_check.csv."""
    require_p1(a)
    out = Path(a.out)
    L = pd.read_csv(out / "diag_label_schemes.csv")
    # B7-style level check of every scheme (measured fact; the pre-specified check is the negctl row)
    chk = []
    f3 = lambda g, it: [float(g.loc[it, "point"]), float(g.loc[it, "init_lo"]), float(g.loc[it, "init_hi"])]
    for run, scheme, seeds in SCHEMES:
        g = L[(L.run == run)].set_index("item")
        chk.append(dict(run=run, scheme=scheme, seeds=seeds,
                        uF=f3(g, "uF"), uR=f3(g, "uR"), diff=f3(g, "uF - uR"),
                        uF_lo_not_above_05=bool(g.loc["uF", "init_lo"] <= 0.5),
                        uR_lo_not_above_05=bool(g.loc["uR", "init_lo"] <= 0.5),
                        diff_ci_contains_0=bool(g.loc["uF - uR", "init_lo"] <= 0 <= g.loc["uF - uR", "init_hi"])))
        chk[-1]["all_three_hold"] = bool(chk[-1]["uF_lo_not_above_05"] and chk[-1]["uR_lo_not_above_05"]
                                         and chk[-1]["diff_ci_contains_0"])
    C_ = pd.DataFrame(chk)
    C_["status"] = STATUS + "; the B7 rule applied as a measured fact, no reading of Delta-Update"
    C_.to_csv(out / "diag_level_check.csv", index=False)
    print(C_.to_string())


def outcome(a, L, S):
    """Apply the criteria fixed in predictions.json (written and committed before any diagnostic model)."""
    out = Path(a.out)
    pj = json.loads((Path(a.predictions)).read_text())
    g = {(r.run, r.item): r for r in L.itertuples()}

    def ci(run, item):
        r = g[(run, item)]
        return float(r.point), float(r.init_lo), float(r.init_hi)

    def task_mean(run, item, task=FOCUS):
        m = (S.run == run) & (S.item == item) & S.task.str.endswith(task)
        return float(S[m].seed_mean.iloc[0])

    def top_task(run, item, min_pairs=50):
        m = (S.run == run) & (S.item == item) & (S.n_pairs >= min_pairs)
        x = S[m].sort_values("seed_mean", ascending=False).iloc[0]
        return str(x.task), float(x.seed_mean)

    res = dict(status=STATUS, predictions_file=Path(a.predictions).name, criteria=pj.get("criteria"))
    b, w, gl = "diag_bern", "negctl_extra", "diag_global"
    p1, p2 = {}, {}
    for item in ("uR", "uF"):
        pt, lo, hi = ci(b, item)
        ptw = ci(w, item)[0]
        tw, twv = top_task(w, item)                   # top task (>= 50 pairs) under the within-task permutation
        tb, tbv = top_task(b, item)
        md, mlo, mhi = ci(b, f"{item}: this scheme - within-task permutation")
        p1[item] = dict(point=pt, lo=lo, hi=hi, within_task_point=ptw, abs_diff_to_within_task=abs(pt - ptw),
                        matched_diff=[md, mlo, mhi], top_task_within=short(tw), top_task_within_value=twv,
                        top_task_bern=short(tb), top_task_bern_value=tbv, lo_above_05=lo > 0.5,
                        close=abs(pt - ptw) <= 0.03, same_task=(tb == tw) and tbv >= 0.62,
                        leak_pattern=(lo <= 0.5 <= hi) and pt < 0.52, matched_diff_below_0=mhi < 0)
        pg, glo, ghi = ci(gl, item)
        tv = task_mean(gl, item, tw.split("/")[-1])
        p2[item] = dict(point=pg, lo=glo, hi=ghi, ci_contains_05=glo <= 0.5 <= ghi, top_task_within=short(tw),
                        that_task_value_global=tv, that_task_not_high=tv <= 0.60)
    p1_held = all(v["lo_above_05"] and v["close"] and v["same_task"] for v in p1.values())
    within_high = all(ci(w, i)[0] >= 0.55 for i in ("uR", "uF"))
    leak_full = all(v["leak_pattern"] for v in p1.values()) and within_high
    leak_partial = all(v["matched_diff_below_0"] for v in p1.values())
    leak = bool(leak_full or leak_partial)
    p2_held = all(v["ci_contains_05"] and v["that_task_not_high"] for v in p2.values())
    p3 = {}
    for run in (b, gl):
        pt, lo, hi = ci(run, "uF - uR")
        p3[run] = dict(point=pt, lo=lo, hi=hi, ci_contains_0=lo <= 0 <= hi)
    p3_held = all(v["ci_contains_0"] for v in p3.values())
    if leak:
        h = "no"
    elif p1_held and p2_held and p3_held:
        h = "yes"
    elif p1_held:
        h = "partly"
    else:
        h = "not established (P1 neither held nor showed the leak pattern)"
    res.update(P1=dict(held=bool(p1_held), detail=p1), P2=dict(held=bool(p2_held), detail=p2),
               P3=dict(held=bool(p3_held), detail=p3), leak_full_pattern=bool(leak_full),
               leak_partial_pattern=bool(leak_partial), leak_suspected=leak, H=h)
    (out / "diag_predictions_outcome.json").write_text(json.dumps(res, indent=1, default=lambda x: bool(x)
                                                       if isinstance(x, np.bool_) else str(x)))
    print(json.dumps(res, indent=1, default=str))


# ----------------------------------------------------------------------------------------------------------------
def cmd_motion(a):
    """Item 5a (descriptive; gated on P1, see require_p1): label-free motion statistics as failure scores on the
    phase-1 within-scene pairs at c = 13 and 25 (comp.pairs; sign: LESS motion = higher failure score; exact ties,
    tolerance 0): (i) end-effector path length over calls 0..c-1, (ii) end-effector motion over the last five call
    intervals before the cutoff (path_stats), (iii) the phase-1 exploratory action-chunk variability over the first
    c calls (rq3_eval.chunk_variability, raw and standardised; reproduces exploratory.csv). For scale: STAC-Single
    (comp.data, running max, tolerance 0), the phase-1 LSTM M4 with running max (stored score) and with the current
    score at call c-1 (tolerance 1e-6, seed mean of seeds 0-2). Differences (i) - STAC-Single and (ii) - STAC-Single
    on the same pairs and resamples. Nothing is fitted or tuned. Writes diag_motion_scores.csv."""
    from comp import data as CD
    import rq3_eval as R3                         # phase-1 script, imported read-only for chunk_variability
    gate = require_p1(a)
    out = Path(a.out)
    d = RD.load_dataset(a.dataset)
    keys = d.keys.astype(str)
    tag = STATUS + "; not pre-specified; found after looking at the data; descriptive"
    if gate["override_used"]:
        tag += "; P1 gate overridden: " + gate["override_reason"]
    rows = []
    for c in (13, 25):
        P = CP.build_pairs(c)
        ms = path_stats(d, c)
        neg_path = dict(zip(keys, (-ms["path"]).tolist()))
        neg_last5 = dict(zip(keys, (-ms["last5"]).tolist()))
        m4 = OE.m4_scores(Path(a.rq3_root), c)
        assert m4["runmax_vs_stored_maxdiff"] == 0.0
        items = [("i", "minus end-effector path length, calls 0..c-1", neg_path, 0.0),
                 ("ii", "minus end-effector motion, last five call intervals before the cutoff", neg_last5, 0.0)]
        for std in (False, True):
            v = R3.chunk_variability(d, c, std)
            items.append(("iii", "minus action-chunk variability over the first c calls ("
                          + ("standardised" if std else "raw env space") + ")", dict(zip(keys, (-v).tolist())), 0.0))
        items += [("ref", "STAC-Single (running max)", "stac_single", None),
                  ("ref", "M4 LSTM, running max (phase 1, seeds 0-2)", OE.seed_dicts(m4["keys"], m4["rM4"]), OE.TOL),
                  ("ref", "M4 LSTM, current score at call c-1 (seeds 0-2)", OE.seed_dicts(m4["keys"], m4["uM4"]),
                   OE.TOL)]
        for kind, lab, sc, tol in items:
            st = CP.evaluate(sc, P, tol=tol)
            rows.append(dict(c=c, kind=kind, item=lab, **st.row()))
        for kind, lab, sc in (("i - STAC", "(minus path length) - STAC-Single", neg_path),
                              ("ii - STAC", "(minus last-five motion) - STAC-Single", neg_last5)):
            st = CP.difference(sc, "stac_single", P, tol_a=0.0)
            rows.append(dict(c=c, kind=kind, item=lab, **st.row()))
    df = pd.DataFrame(rows)
    df["n_scenes"] = df["n_cells"]
    for k, v in gate.items():
        df["gate_" + k] = v
    df["status"] = tag
    df.to_csv(out / "diag_motion_scores.csv", index=False)
    print(df[["c", "kind", "item", "point", "init_lo", "init_hi", "task_lo", "task_hi", "n_pairs", "n_scenes",
              "n_ties"]].round(3).to_string())


def cmd_seedci(a):
    """Rough seed-level interval of the label-control AUROCs (reads only diag_label_schemes.csv): for every run and
    item uR, uF and uF - uR, the mean over label seeds of the per-seed AUROC (per-seed = AUROC of one seed's models
    on the 815 pairs) with mean +/- t_{0.975, n-1} * sd / sqrt(n). All seeds share the same test scenes and pairs, so
    this interval covers only label and training randomness, not scene sampling: a rough indication. Writes
    diag_label_schemes_seed_interval.csv."""
    from scipy import stats
    out = Path(a.out)
    L = pd.read_csv(out / "diag_label_schemes.csv")
    rows = []
    for run, scheme, seeds in SCHEMES:
        for item in ("uR", "uF", "uF - uR"):
            r = L[(L.run == run) & (L.item == item)].iloc[0]
            n = int(r.n_seeds)
            t = float(stats.t.ppf(0.975, n - 1))
            half = t * float(r.seed_sd) / np.sqrt(n)
            ref = 0.0 if item == "uF - uR" else 0.5
            lo, hi = float(r.seed_mean) - half, float(r.seed_mean) + half
            rows.append(dict(run=run, scheme=scheme, seeds=seeds, item=item, n_seeds=n, seed_mean=float(r.seed_mean),
                             seed_sd=float(r.seed_sd), t_975=t, seed_lo=lo, seed_hi=hi, reference=ref,
                             seed_interval_contains_reference=bool(lo <= ref <= hi),
                             scene_point=float(r.point), scene_lo=float(r.init_lo), scene_hi=float(r.init_hi),
                             note="seeds share the same test scenes and pairs; rough indication of label and "
                                  "training randomness only", status=STATUS + "; descriptive"))
    df = pd.DataFrame(rows)
    df.to_csv(out / "diag_label_schemes_seed_interval.csv", index=False)
    print(df.drop(columns=["note", "status"]).round(4).to_string())


# ----------------------------------------------------------------------------------------------------------------
def cmd_figure(a):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = Path(a.out)
    S = pd.read_csv(out / "diag_label_schemes_per_task.csv")
    L = pd.read_csv(out / "diag_label_schemes.csv")
    runs = [("negctl_extra", "within-task permutation", "#0072B2", "o"),
            ("diag_bern", "truth-free Bernoulli(p_task)", "#E69F00", "s"),
            ("diag_global", "permutation across all tasks", "#009E73", "^")]
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.2), sharey=True)
    for ax, item, ttl in ((axes[0], "uR", "stale branch u_R (current score, call 24)"),
                          (axes[1], "uF", "fresh branch u_F (current score, call 24)")):
        base = S[(S.run == "negctl_extra") & (S.item == item)].sort_values("fail_rate_all")
        order = list(base.task)
        x = np.arange(len(order))
        for k, (run, lab, col, mk) in enumerate(runs):
            s = S[(S.run == run) & (S.item == item)].set_index("task").loc[order]
            off = (k - 1) * 0.22
            ax.vlines(x + off, s.seed_min, s.seed_max, color=col, lw=1.2, alpha=0.8)
            r = L[(L.run == run) & (L.item == item)].iloc[0]
            ax.plot(x + off, s.seed_mean, mk, color=col, ms=6,
                    label=f"{lab}: all pairs {r.point:.3f} [{r.init_lo:.3f}, {r.init_hi:.3f}]")
        ax.axhline(0.5, color="0.4", lw=0.8, ls="--")
        ax.set_xticks(x)
        ax.set_xticklabels([f"{short(t)}\nfail {base.set_index('task').fail_rate_all[t]:.2f}, "
                            f"{int(base.set_index('task').n_pairs[t])} pairs" for t in order],
                           rotation=60, ha="right", fontsize=7)
        ax.set_title(ttl, fontsize=10)
        ax.set_ylim(0, 1)
        ax.grid(axis="y", alpha=0.3)
    axes[0].set_ylabel("same-scene AUROC of the label-control model (0-1)")
    axes[1].legend(fontsize=7, loc="lower right")
    fig.suptitle("SmolVLA, LIBERO-10 (sim). One-update monitor U trained on control labels, c = 25, 815 pairs / 151 "
                 "scenes; per task: mean over 10 label seeds (3-12), bar = range over seeds.\nTasks sorted by failure "
                 "rate (all 3,000 episodes). NOT pre-specified: diagnosis after the result.", fontsize=8.5)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fd = Path(a.fig_dir) if a.fig_dir else out
    fd.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(fd / f"fig_label_schemes.{ext}", dpi=150)
    S[S.run.isin([r[0] for r in runs])].to_csv(fd / "fig_label_schemes_data.csv", index=False)
    print("written", fd)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["observe", "fingerprints", "compare", "levelcheck", "motion", "seedci", "figure"])
    ap.add_argument("--override-p1-gate", default=None, metavar="REASON",
                    help="run a P1-gated item although P1 did not hold (never if a leak pattern was found); the "
                         "reason is written into the output")
    ap.add_argument("--root", default=None, help="default $COMP_WORK/ou")
    ap.add_argument("--rq3-root", default=None, help="default $COMP_WORK/rq3 (read-only)")
    ap.add_argument("--dataset", default=None)
    ap.add_argument("--runs", default="diag_bern,diag_global")
    ap.add_argument("--predictions", default=None, help="default <repo>/complementarity/results/07_one_update/"
                    "predictions.json")
    ap.add_argument("--fig-dir", default=None)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from comp import one_update as OU
    a.root = a.root or str(OU.default_root())
    a.rq3_root = a.rq3_root or str(RD.default_root())
    a.dataset = a.dataset or str(RD.default_root() / "dataset.npz")
    a.predictions = a.predictions or str(Path(__file__).resolve().parents[1] / "results" / "07_one_update" /
                                         "predictions.json")
    {"observe": cmd_observe, "fingerprints": cmd_fingerprints, "compare": cmd_compare, "levelcheck": cmd_levelcheck,
     "motion": cmd_motion, "seedci": cmd_seedci,
     "figure": cmd_figure}[a.cmd](a)


if __name__ == "__main__":
    main()
