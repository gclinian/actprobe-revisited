"""[exp-E2] The ONE test run on SAFE's benchmark: frozen configuration, SAFE's seeds 0-2, test = val_seen / val_unseen.

Every method row is fitted on SAFE's train split only (src/method_safe, configuration file --config, committed before
the run; its sha256 and the commit hash given with --commit are written into every output). Test rollouts are passed
without labels. Baselines are the round-4 rows from their saved scores (SAFE-LSTM, SAFE-MLP, Mahalanobis, trained by
SAFE's script on the train split), the consistency score (STAC-Single, SAFE's implementation), the lookup table
(train failure rate, seen only) and round 4's composed reference (lookup table + Platt-scaled STAC-Single, seen only;
re-implemented from scripts/safeown_composed.py and checked against results/safe_own/composed_pi0fast.json).
Metrics (src/method_safe/metrics): SAFE's metric (SAFE's function), same-task still-running AUROC q .25 / .50, same-task
at SAFE's cut; SAFE's functional conformal alarm (alpha 0.2, calibrated on val_seen successes as SAFE / round 4 do, for
every row the same way) -> false-alarm rate overall and per task. Differences of method rows to SAFE-LSTM and SAFE-MLP:
bootstrap (2000 draws) over rollouts and over tasks, per seed and on the seed mean (mean over seeds per draw).
Guard: refuses to run if results/method_safe/eval/ already holds a finished run (one test run), unless --selftest
(code test on TRAIN data only: pseudo-test = inner fold 0 of the seen protocol, stack without SAFE models; outputs in
scratch/e2/selftest, never under results/).
Usage: python -B scripts/e2_eval.py --config results/method_safe/configs/e2_frozen.json --commit <hash> [--selftest]"""
import argparse
import hashlib
import json
import math
import os
import sys
import time

os.environ["CUDA_VISIBLE_DEVICES"] = ""
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import rankdata  # noqa: E402

from method import features as FT  # noqa: E402
from method_safe import data as D, members as MB, metrics as M, saved as S  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--config", required=True)
ap.add_argument("--commit", required=True)
ap.add_argument("--selftest", action="store_true")
ap.add_argument("--nb", type=int, default=2000)
args = ap.parse_args()
T00 = time.time()
cfg_bytes = open(args.config, "rb").read()
CFG = json.loads(cfg_bytes)
CFG_SHA = hashlib.sha256(cfg_bytes).hexdigest()
OUT = (D.RUN / "scratch/e2/selftest") if args.selftest else (D.RUN / "results/method_safe/eval")
if not args.selftest and (OUT / "e2_cells.csv").exists():
    raise SystemExit("REFUSED: a test run already exists in results/method_safe/eval (one test run only)")
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "scores").mkdir(exist_ok=True)
CL = M._CL()
E = D.episodes()
PROT = {"val_seen": "seen", "val_unseen": "unseen"}
LOG = open(OUT / "e2_eval_run.log", "a")


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.write(s + "\n")
    LOG.flush()


log(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] start; config {args.config} sha256 {CFG_SHA}; commit {args.commit}; "
    f"selftest={args.selftest}")


# ------------------------------------------------------------------------------------------------ splits
def roles(s):
    """{'fit': ids, 'val_seen': ids, 'val_unseen': ids}; selftest: pseudo splits from TRAIN only."""
    sp = D.split(s)
    if not args.selftest:
        return dict(fit=sp["train"], val_seen=sp["val_seen"], val_unseen=sp["val_unseen"])
    fe = D.fit_eps(s)
    f_seen = MB.inner_folds(s, "seen", fe)
    f_un = MB.inner_folds(s, "unseen", fe)
    un_tasks = {e["task_id"] for e, f in zip(fe, f_un) if f == 0}
    rest = [e for e in fe if e["task_id"] not in un_tasks]
    vs = [e["idx"] for e, f in zip(fe, f_seen) if f == 0 and e["task_id"] not in un_tasks]
    fit = [e["idx"] for e in rest if e["idx"] not in set(vs)]
    vu = [e["idx"] for e in fe if e["task_id"] in un_tasks]
    return dict(fit=fit, val_seen=vs, val_unseen=vu)


# ------------------------------------------------------------------------------------- method rows (fit)
SC = {}       # (row, seed, split) -> list of per-call arrays (aligned with roles(s)[split])
SECONDS = {}
method_rows = CFG["method_rows"]
if args.selftest:
    method_rows = {k: v for k, v in method_rows.items() if not any(m.startswith("pre_") for m in v["members"])}
for s in D.SEEDS:
    R = roles(s)
    fe = [E[i] for i in R["fit"]]
    for prot in ["seen", "unseen"]:
        ctx = D.Ctx(s, prot, R["fit"])
        tgt = PROT_T = "val_seen" if prot == "seen" else "val_unseen"
        for rname, spec in method_rows.items():
            t0 = time.time()
            st = MB.StackShrunkSafe(members=tuple(spec["members"])).fit(ctx, fe)
            fit_info = dict(lam=st.lam, lam_scores={str(k): v for k, v in st.lam_scores.items()}, w=st.w.tolist(),
                            platt=[st.a, st.c0], sources=[getattr(m, "src", "") for m in st.full])
            # score the protocol's test split; also val_seen with the unseen-protocol model (functional-CP calibration)
            for sp_name in sorted({tgt, "val_seen"}):
                eps = [D.strip(E[i]) for i in R[sp_name]]
                out = st.score(ctx, eps)
                key = f"{prot}" if sp_name == tgt else f"{prot}_cal"
                SC[(rname + "|composed", s, key)] = [o[0] for o in out]
                SC[(rname + "|evidence", s, key)] = [o[1] for o in out]
                if sp_name == tgt:      # diagnostic: the frozen stack's members (full fits) alone
                    for m_name, m in zip(spec["members"], st.full):
                        SC[(f"{rname}::member::{m_name}", s, key)] = [o[1] for o in m.score(ctx, eps)]
            SECONDS[(rname, s, prot)] = time.time() - t0
            log(f"fit {rname} seed {s} {prot}: {SECONDS[(rname, s, prot)]:.0f} s; lam {st.lam}; w {np.round(st.w, 3)}")
            json.dump(fit_info, open(OUT / "scores" / f"fit_{rname}_s{s}_{prot}.json", "w"), indent=1, default=float)

# ------------------------------------------------------------------------------------------ baselines
logit = lambda p: np.log(p / (1 - p))  # noqa: E731
composed_check = {}
for s in D.SEEDS:
    R = roles(s)
    sp = D.split(s)
    saved = {} if args.selftest else {n: S.load_scores(S.BASELINES[n], s) for n in S.BASELINES}
    tr = [E[i] for i in R["fit"]]
    k_, n_ = {}, {}
    for e in tr:
        k_[e["task_id"]] = k_.get(e["task_id"], 0) + e["label"]
        n_[e["task_id"]] = n_.get(e["task_id"], 0) + 1
    rate = {t: k_[t] / n_[t] for t in k_}
    pri = {t: (k_[t] + 1) / (n_[t] + 2) for t in k_}
    pooled = (sum(k_.values()) + 1) / (sum(n_.values()) + 2)
    from sklearn.linear_model import LogisticRegression
    x = np.array([e["stac"][: e["T"]].max() for e in tr])[:, None]
    y = np.array([e["label"] for e in tr])
    lr = LogisticRegression(C=1e6).fit(x, y)
    a_, b_ = float(lr.coef_[0, 0]), float(lr.intercept_[0])
    for split in ["val_seen", "val_unseen"]:
        prot = PROT[split]
        ids = R[split]
        for key in [prot] + ([] if split != "val_seen" else ["unseen_cal"]):
            if split == "val_seen" and key == "unseen_cal":
                pass
            SC[("consistency (STAC-Single)", s, key)] = [E[i]["stac"] for i in ids]
            for n in saved:
                SC[(n, s, key)] = [saved[n][split][i] for i in ids]
            if split == "val_seen":
                SC[("lookup table", s, key)] = [np.full(E[i]["length"], rate[E[i]["task_id"]]) for i in ids]
                SC[("lookup + STAC (round 4 composed)", s, key)] = [
                    logit(pri.get(E[i]["task_id"], pooled)) + a_ * np.maximum.accumulate(E[i]["stac"]) + b_ for i in ids]
    if not args.selftest:
        composed_check[s] = M.paper({"val_seen": R["val_seen"]},
                                    {"val_seen": SC[("lookup + STAC (round 4 composed)", s, "seen")]}, "c")["val_seen"]
if not args.selftest:
    ref = json.load(open(D.RUN / "results/safe_own/composed_pi0fast.json"))
    for s in D.SEEDS:
        d = abs(composed_check[s] - ref[str(s)]["val_seen"]["paper"])
        log(f"check composed lookup+STAC seed {s}: {composed_check[s]:.6f} vs round 4 {ref[str(s)]['val_seen']['paper']:.6f}")
        assert d < 1e-9, d
# the unseen-protocol calibration split of baselines = their val_seen scores
for (r, s, k) in list(SC):
    if k == "seen" and (r, s, "unseen_cal") not in SC and "|" not in r and "::" not in r:
        SC[(r, s, "unseen_cal")] = SC[(r, s, "seen")]
    if k == "seen" and "|" in r and (r, s, "seen_cal") not in SC:
        SC[(r, s, "seen_cal")] = SC[(r, s, "seen")]

# ------------------------------------------------------------------------------------------- metrics
LEARNED = lambda r: not (r.startswith("consistency") or r.startswith("lookup"))  # noqa: E731


def row_metrics(r, s, split):
    prot = PROT[split]
    ids = roles(s)[split]
    eps = [E[i] for i in ids]
    scs = SC[(r, s, prot)]
    y = np.array([e["label"] for e in eps])
    tk = np.array([e["task_id"] for e in eps])
    out = dict(row=r, seed=s, split=split, n=len(eps), n_fail=int(y.sum()))
    out["paper"] = M.paper({split: ids}, {split: scs}, "r")[split]
    vc = M.cut_safe(scs, eps)
    out["paper_check"] = M.pooled_auc(vc, y)
    out["same_task_safecut"] = M.within_pairs(vc, y, tk, snap=LEARNED(r))
    for q in (0.25, 0.50):
        u, p = M.run_q_units(scs, eps, q, snap=LEARNED(r))
        out[f"run_q{int(q * 100):02d}"] = u / p if p else np.nan
        out[f"pairs_q{int(q * 100):02d}"] = p
    cal_key = "seen_cal" if (r, s, "seen_cal") in SC and prot == "seen" else ("unseen_cal" if prot == "unseen" else "seen")
    if (r, s, cal_key) in SC and "::" not in r:
        cal_ids = roles(s)["val_seen"]
        cal = [v for v, i in zip(SC[(r, s, cal_key)], cal_ids) if E[i]["label"] == 0]
        det = M.fcp_alarm(cal, scs, eps, s)
        out["fcp_far"] = float(det[y == 0].mean())
        out["fcp_tpr"] = float(det[y == 1].mean()) if y.any() else np.nan
        pt = M.far_per_task(det, eps)
        fr5 = [v for v, n in pt.values() if n >= 5]
        out["fcp_far_task_sd"] = float(np.std(fr5, ddof=1)) if len(fr5) > 1 else np.nan
        out["fcp_far_task_min"] = float(min(v for v, n in pt.values())) if pt else np.nan
        out["fcp_far_task_max"] = float(max(v for v, n in pt.values())) if pt else np.nan
        out["fcp_n_tasks_ge5"] = len(fr5)
        for t, (v, n) in pt.items():
            FAR.append(dict(row=r, seed=s, split=split, task=t, n_success=n, far=v))
    return out


FAR = []
CELLS = []
rows_all = sorted({r for (r, s, k) in SC})
for r in rows_all:
    for s in D.SEEDS:
        for split in ["val_seen", "val_unseen"]:
            if (r, s, PROT[split]) in SC:
                CELLS.append(row_metrics(r, s, split))
cells = pd.DataFrame(CELLS)
for _, c in cells.iterrows():
    assert abs(c.paper - c.paper_check) < 1e-12, (c.row, c.seed, c.split)

# ------------------------------------------------------------------------------------------- bootstrap
def auc_fast(v, y):
    nf = int(y.sum()); ns = len(y) - nf
    if nf == 0 or ns == 0:
        return np.nan
    rk = rankdata(v)
    return (rk[y == 1].sum() - nf * (nf + 1) / 2) / (nf * ns)


def within_fast(v, y, t):
    U = P = 0.0
    for g in np.unique(t):
        m = t == g
        nf = int(y[m].sum()); ns = int(m.sum()) - nf
        if nf and ns:
            rk = rankdata(v[m])
            U += rk[y[m] == 1].sum() - nf * (nf + 1) / 2
            P += nf * ns
    return U / P if P else np.nan


def per_rollout_values(r, s, split):
    eps = [E[i] for i in roles(s)[split]]
    scs = SC[(r, s, PROT[split])]
    snap = LEARNED(r)
    d = dict(paper=M.cut_safe(scs, eps))
    d["same_task_safecut"] = CL.snap(d["paper"]) if snap else d["paper"]
    for q in (0.25, 0.50):
        v, m = M.run_q_values(scs, eps, q)
        vv = v.copy()
        vv[m] = CL.snap(v[m]) if snap else v[m]
        d[f"run_q{int(q * 100):02d}"] = (vv, m)
    return d


METRICS = ["paper", "run_q25", "run_q50", "same_task_safecut"]


def stat(d, key, ix, y, t):
    if key == "paper":
        return auc_fast(d["paper"][ix], y)
    if key == "same_task_safecut":
        return within_fast(d[key][ix], y, t)
    v, m = d[key]
    mm = m[ix]
    return within_fast(v[ix][mm], y[mm], t[mm])


refs = ["consistency (STAC-Single)"] if args.selftest else ["safe_lstm", "safe_mlp"]   # selftest: code path only
cmp_rows = [r for r in rows_all if "|" in r and "::" not in r]
DIFF = []
for split in ["val_seen", "val_unseen"]:
    for by in ["rollout", "task"]:
        draws = {}
        for s in D.SEEDS:
            eps = [E[i] for i in roles(s)[split]]
            y = np.array([e["label"] for e in eps])
            tk = np.array([e["task_id"] for e in eps])
            vals = {r: per_rollout_values(r, s, split) for r in cmp_rows + refs}
            rng = np.random.default_rng(20261120 + 10 * s + (by == "task"))
            tasks = np.unique(tk)
            B = {(r, ref, k): np.full(args.nb, np.nan) for r in cmp_rows for ref in refs for k in METRICS}
            for b in range(args.nb):
                if by == "rollout":
                    ix = rng.integers(0, len(y), len(y))
                    tb = tk[ix]
                else:
                    tt = rng.choice(tasks, len(tasks), replace=True)
                    ix = np.concatenate([np.nonzero(tk == g)[0] for g in tt])
                    tb = np.concatenate([np.full((tk == g).sum(), j) for j, g in enumerate(tt)])
                yb = y[ix]
                cache = {}
                for r in cmp_rows + refs:
                    for k in METRICS:
                        cache[(r, k)] = stat(vals[r], k, ix, yb, tb)
                for r in cmp_rows:
                    for ref in refs:
                        for k in METRICS:
                            B[(r, ref, k)][b] = cache[(r, k)] - cache[(ref, k)]
            draws[s] = B
            for (r, ref, k), v in B.items():
                obs = float(cells[(cells.row == r) & (cells.seed == s) & (cells.split == split)][k].iloc[0] -
                            cells[(cells.row == ref) & (cells.seed == s) & (cells.split == split)][k].iloc[0])
                vv = v[np.isfinite(v)]
                DIFF.append(dict(row=r, ref=ref, metric=k, split=split, seed=str(s), bootstrap_over=by, diff=obs,
                                 lo=float(np.percentile(vv, 2.5)) if len(vv) else np.nan,
                                 hi=float(np.percentile(vv, 97.5)) if len(vv) else np.nan,
                                 p_le_0=float((vv <= 0).mean()) if len(vv) else np.nan, n_valid=len(vv)))
        for key in draws[0]:
            st_ = np.stack([draws[s][key] for s in D.SEEDS])
            mean_draw = np.nanmean(st_, axis=0) if np.isfinite(st_).any() else st_[0]
            r, ref, k = key
            obs = float(np.nanmean([d["diff"] for d in DIFF if d["row"] == r and d["ref"] == ref and d["metric"] == k
                                 and d["split"] == split and d["bootstrap_over"] == by and d["seed"] != "mean"]))
            vv = mean_draw[np.isfinite(mean_draw)]
            DIFF.append(dict(row=r, ref=ref, metric=k, split=split, seed="mean", bootstrap_over=by, diff=obs,
                             lo=float(np.percentile(vv, 2.5)) if len(vv) else np.nan,
                             hi=float(np.percentile(vv, 97.5)) if len(vv) else np.nan,
                             p_le_0=float((vv <= 0).mean()) if len(vv) else np.nan, n_valid=len(vv)))
        log(f"bootstrap {split} over {by} done ({time.time() - T00:.0f} s)")
diff = pd.DataFrame(DIFF)

# ------------------------------------------------------------------------------------------- outputs
hdr = "SELFTEST on TRAIN data only (pseudo-test splits) -- not a result" if args.selftest else \
    f"E2 test run (one run), config sha256 {CFG_SHA[:16]}, commit {args.commit}"
cells.insert(0, "provenance", hdr)
diff.insert(0, "provenance", hdr)
cells.to_csv(OUT / "e2_cells.csv", index=False)
diff.to_csv(OUT / "e2_diffs.csv", index=False)
pd.DataFrame(FAR).to_csv(OUT / "e2_far_per_task.csv", index=False)
pd.DataFrame([dict(row=r, seed=s, protocol=p, seconds=v) for (r, s, p), v in SECONDS.items()]).to_csv(
    OUT / "e2_seconds.csv", index=False)
np.savez_compressed(OUT / "scores" / "e2_test_scores.npz", **{
    f"{r}|s{s}|{k}": np.concatenate(v) for (r, s, k), v in SC.items()})
json.dump(dict(config=args.config, config_sha256=CFG_SHA, commit=args.commit, selftest=args.selftest,
               seconds_total=time.time() - T00, nb=args.nb), open(OUT / "e2_run_meta.json", "w"), indent=1)
log(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] done in {time.time() - T00:.0f} s -> {OUT}")
