"""[exp-P2F] Q58 (predictions.tsv, registered at ffe6529): thresholds on held-out validation TASKS, unseen protocol,
own SmolVLA rollouts (campaign1_valid; store cache/e3 read through src/method_own/store.py, gpu == '1' asserted).

  source env.sh; export CUDA_VISIBLE_DEVICES=""
  nice -n 15 python -B scripts/q58_eval.py reproduce              R from the saved round-7 scores vs RESULT.json
  nice -n 15 python -B scripts/q58_eval.py start --token <HEAD>   writes results/method_own/q58/RUN_STARTED.json
  nice -n 15 python -B scripts/q58_eval.py fit_gbt --workers 6    all_gbt for C and T (10 fits), scores saved
  (ActProbe: scripts/q58_run_actprobe.sh -> scripts/q58_actprobe_train.py, 30 fits)
  nice -n 15 python -B scripts/q58_eval.py evaluate --workers 6   R, C, T panel + frontier, Q58 parts, report

Protocols (fold files: scripts/q58_folds.py): R = registered folds (results/own/audit/folds/all40/unseen_k);
C = 24 training tasks, val = their registered 30 % val scenes; T = the same training episodes as C, val = all
episodes of the 8 validation tasks (rule 1). Test parts identical in R, C, T.
Rows: all_gbt (src/method_own/variants.py, fitted by scripts/e3_eval.our_scores unchanged: training episodes in
sorted-id order, ctx = Ctx('unseen', k)), ActProbe 'full' three-seed ensemble (mean per-call score; R: the J7 runs
via the saved round-7 scores; C / T: scripts/q58_actprobe_train.py on CPU), STAC-Single (training-free; C / T scored
by the unchanged variant, checked equal to the saved round-7 scores on the test episodes).
Metrics: scripts/e3_eval.panel (view 'all'; unseen folds only) and e3_eval.frontier_cell (DR-M5 per suite, task and
scene draws; four-suite mean per draw as e3_eval.frontier) -- imported, not edited; e3_eval.VIEWS is set to ['all']
in this process only (the 'all' view does not depend on the other views: masks and draws are per view).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import numpy as np  # noqa: E402

import e3_eval as E  # noqa: E402
from method_own import frontier as FR  # noqa: E402
from method_own import store as ST  # noqa: E402
from method_own import variants as VR  # noqa: E402
import e3_screen as SC  # noqa: E402

E.VIEWS = ["all"]
OUT = RUN / "results/method_own/q58"
SUITES = E.SUITES
FOLDS = [f"unseen_{k}" for k in range(5)]
SEEDS = [0, 1, 2]
ROWS = ["all_gbt", "actprobe", "stac_single"]


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "run.log", "a") as fh:
        fh.write(line + "\n")


def head():
    return subprocess.run(["git", "-C", str(RUN), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def load_eps():
    ST.set_lock([], name="none (q58 evaluation on the registered test folds)")
    idx, _ = ST.index()
    eps_all = {r["uid"]: ST.episode(r["uid"]) for r in idx}
    assert all(e["gpu"] == "1" for e in eps_all.values())
    return eps_all


def folds_of(p):
    if p == "R":
        allf = E.build_folds()          # rebuilt from campaign1_valid, asserted == results/own/audit/folds/all40
        return {f: allf[f] for f in FOLDS}
    return {f: json.loads((OUT / "folds" / p / f"{f}.json").read_text()) for f in FOLDS}


def restrict(S, folds):
    return {f: {i: S[f][i] for i in folds[f]["val"] + folds[f]["test"]} for f in FOLDS}


def rows_R(folds):
    sd = RUN / "results/method_own/eval/scores"
    src = {"all_gbt": "all_gbt.npz", "actprobe": "actprobe_ens.npz", "stac_single": "stac_single.npz"}
    return {r: restrict(E.load_scores(sd / fn), folds) for r, fn in src.items()}


def stac_rows(folds, eps_all):
    v = VR.make("stac_single")
    out = {}
    for f in FOLDS:
        ids = folds[f]["val"] + folds[f]["test"]
        out[f] = {i: np.asarray(s, float) for i, s in zip(ids, v.score([SC.strip(eps_all[i]) for i in ids], None))}
    return out


def actprobe_rows(p, folds):
    out = {}
    for f in FOLDS:
        per_seed = []
        for s in SEEDS:
            d = OUT / "runs" / p / f / "full" / f"seed{s}"
            res = json.loads((d / "result.json").read_text())
            assert res["device"] == "cpu" and res.get("protocol") == p and res["fold"] == f
            m = {}
            for pre in ("", "val_"):
                eps = json.loads((d / f"{pre}episodes.json").read_text())
                z = np.load(d / f"{pre}scores.npz")
                m.update({e["audit_id"]: np.asarray(z[f"episode_{j}"], float) for j, e in enumerate(eps)})
            per_seed.append(m)
        ids = folds[f]["val"] + folds[f]["test"]
        assert all(set(ids) <= set(m) for m in per_seed), (p, f)
        out[f] = {i: np.mean([m[i] for m in per_seed], 0) for i in ids}
    return out


# ---------------------------------------------------------------------------------------- frontier (unseen only)
def _fr_worker(args):
    return E.frontier_cell(*args)


def frontier_unseen(rows, folds, eps_all, nproc):
    """e3_eval.frontier restricted to the unseen protocol (same cells, same seeds, same four-suite mean per draw)."""
    E._G.update(fr_rows=rows, folds=folds, eps_all=eps_all, locked=set(),
                rec={i: dict(task_id=e["task"], label=int(e["label"]), length=int(e["n_calls"]))
                     for i, e in eps_all.items() if e["campaign"] == 1})
    jobs = [("unseen", s, si, "_4") for si, s in enumerate(SUITES)]
    res, acc = {}, {}

    def consume(prot, s, curves):
        rows_ = sorted({k[0] for k in curves})
        for (row, view, bt), (C, pts) in curves.items():
            d = res.setdefault(prot, {}).setdefault(view, {}).setdefault(row, {}).setdefault(s, {})
            d[f"finite_draws_{bt}"] = int(np.isfinite(C[1:]).all(1).sum())
            if bt == "task":
                d["level"] = float(C[0].mean())
                if pts:
                    d["points"] = pts
            for rn in E.FR_REFS + [r for r in rows_ if r.endswith("_seedmean")]:
                if rn != row and (rn, view, bt) in curves:
                    sm = FR.summary(C, curves[(rn, view, bt)][0])
                    dd = d.setdefault(f"vs_{rn}", {})
                    for k in ("primary", "at5", "at10"):
                        dd[k] = sm[k]
                        dd[f"{k}_{bt}_ci"] = sm[f"{k}_ci"]
            a = acc.setdefault((prot, view, row, bt), [0, None])
            a[0] += 1
            a[1] = C.copy() if a[1] is None else a[1] + C

    import multiprocessing as mp
    with mp.get_context("fork").Pool(min(nproc, 4)) as pool:
        for prot, s, curves in pool.imap_unordered(_fr_worker, jobs):
            consume(prot, s, curves)
            log(f"  frontier {prot} {s} done")
    for prot in res:
        for view in res[prot]:
            means = {(row, bt): a[1] / a[0] for (p_, v, row, bt), a in acc.items()
                     if p_ == prot and v == view and a[0] == len(SUITES)}
            rows_ = sorted({r for r, _ in means})
            for row in rows_:
                d = res[prot][view][row].setdefault("mean4", {})
                d["level"] = float(means[(row, "task")][0].mean())
                for bt in ("scene", "task"):
                    d[f"finite_draws_{bt}"] = int(np.isfinite(means[(row, bt)][1:]).all(1).sum())
                for rn in E.FR_REFS:
                    if rn == row:
                        continue
                    dd = d.setdefault(f"vs_{rn}", {})
                    for bt in ("scene", "task"):
                        if (rn, bt) in means:
                            sm = FR.summary(means[(row, bt)], means[(rn, bt)])
                            for k in ("primary", "at5", "at10"):
                                dd[k] = sm[k]
                                dd[f"{k}_{bt}_ci"] = sm[f"{k}_ci"]
    return res


def evaluate_protocol(p, rows, folds, eps_all, nproc):
    t0 = time.time()
    P, _ = E.panel(rows, folds, eps_all, set(), False, {}, rep_rows={}, log=log)
    log(f"{p}: panel done ({time.time() - t0:.0f} s)")
    F = frontier_unseen(rows, folds, eps_all, nproc)
    log(f"{p}: frontier done ({time.time() - t0:.0f} s)")
    return dict(panel={r: P[r]["unseen"]["all"] for r in P}, frontier=F["unseen"]["all"])


def jsonable(x):
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, np.ndarray):
        return jsonable(x.tolist())
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    return x


def compare(mine, ref, path=""):
    """max |diff| over numeric leaves present in both; list of keys present in mine but not in ref."""
    md, n, miss = 0.0, 0, []
    if isinstance(mine, dict):
        for k, v in mine.items():
            if k not in ref:
                miss.append(path + "/" + k)
                continue
            a, b, c = compare(v, ref[k], path + "/" + k)
            md, n, miss = max(md, a), n + b, miss + c
    elif isinstance(mine, list):
        assert len(mine) == len(ref), path
        for j, (v, r) in enumerate(zip(mine, ref)):
            a, b, c = compare(v, r, f"{path}[{j}]")
            md, n, miss = max(md, a), n + b, miss + c
    elif isinstance(mine, (int, float)) and not isinstance(mine, bool):
        if isinstance(mine, float) and math.isnan(mine):
            assert isinstance(ref, float) and math.isnan(ref), path
        else:
            md, n = abs(float(mine) - float(ref)), 1
    return md, n, miss


def reproduce(nproc):
    eps_all = load_eps()
    folds = folds_of("R")
    rows = rows_R(folds)
    st = stac_rows(folds, eps_all)
    dmax = max(float(np.max(np.abs(st[f][i] - rows["stac_single"][f][i]))) for f in FOLDS for i in st[f])
    log(f"R: STAC-Single recomputed by the variant == saved round-7 scores on val + test: max |diff| {dmax:.3g}")
    res = evaluate_protocol("R", rows, folds, eps_all, nproc)
    ref = json.loads((RUN / "results/method_own/eval/RESULT.json").read_text())
    mine = jsonable(res)
    cp = compare(mine["panel"], {r: ref["panel"][r]["unseen"]["all"] for r in ROWS})
    cf = compare(mine["frontier"], {r: ref["frontier"]["unseen"]["all"][r] for r in ROWS + ["gate_timer"]})
    chk = dict(panel=dict(max_abs_diff=cp[0], numbers=cp[1], keys_not_in_ref=cp[2][:20]),
               frontier=dict(max_abs_diff=cf[0], numbers=cf[1], keys_not_in_ref=cf[2][:20]),
               stac_recomputed_max_abs_diff=dmax)
    log(f"R reproduction vs RESULT.json: panel {cp[1]} numbers, max |diff| {cp[0]:.3g}; frontier {cf[1]} numbers, "
        f"max |diff| {cf[0]:.3g}; keys missing in ref: {len(cp[2]) + len(cf[2])}")
    (OUT / "R_reproduction.json").write_text(json.dumps(dict(check=chk, result=mine)) + "\n")
    return mine, chk


# ---------------------------------------------------------------------------------------- all_gbt fits
def _gbt_worker(job):
    p, f = job
    c0 = time.process_time()
    S = E.our_scores("all_gbt", {f: E._G["q58_folds"][p][f]}, E._G["eps_all"])
    return p, f, S[f], time.process_time() - c0


def fit_gbt(nproc):
    assert (OUT / "RUN_STARTED.json").exists(), "start first"
    eps_all = load_eps()
    E._G.update(eps_all=eps_all, q58_folds={p: folds_of(p) for p in ("C", "T")})
    todo = [(p, f) for p in ("C", "T") for f in FOLDS if not (OUT / "scores" / f"all_gbt_{p}_{f}.npz").exists()]
    (OUT / "scores").mkdir(parents=True, exist_ok=True)
    import multiprocessing as mp
    with mp.get_context("fork").Pool(min(nproc, len(todo) or 1)) as pool:
        for p, f, S, c in pool.imap_unordered(_gbt_worker, todo):
            E.save_scores(OUT / "scores" / f"all_gbt_{p}_{f}.npz", {f: S})
            log(f"all_gbt {p} {f}: fitted on {len(E._G['q58_folds'][p][f]['train'])} training episodes, "
                f"{len(S)} scored ({c:.0f} CPU-s), saved")


def gbt_rows(p, folds):
    out = {}
    for f in FOLDS:
        S = E.load_scores(OUT / "scores" / f"all_gbt_{p}_{f}.npz")[f]
        out[f] = {i: S[i] for i in folds[f]["val"] + folds[f]["test"]}
    return out


# ---------------------------------------------------------------------------------------- evaluate
def summary(res):
    out = {}
    for row in ROWS + ["gate_timer"]:
        fr = res["frontier"].get(row, {})
        pn = res["panel"].get(row, {})
        for s in SUITES + ["mean4"]:
            d = dict(level=fr.get(s, {}).get("level"))
            for rn in ("actprobe", "stac_single", "gate_timer"):
                v = fr.get(s, {}).get(f"vs_{rn}")
                if v:
                    d[f"vs_{rn}"] = {k: v.get(k) for k in ("primary", "primary_task_ci", "primary_scene_ci", "at5",
                                                           "at5_task_ci", "at10", "at10_task_ci")}
            if s != "mean4" and "points" in fr.get(s, {}):
                d["loss_at_budget10"] = fr[s]["points"]["loss"][9]
                d["saved_at_budget10"] = fr[s]["points"]["saved"][9]
            c = pn.get(s, {})
            for k in ("fpr", "tpr", "far_sd", "far_max", "n_tasks_far", "run25", "run25_task_ci", "paper", "paper_task_ci"):
                if k in c:
                    d[k] = c[k]
            out.setdefault(row, {})[s] = d
        if fr:
            out[row]["mean4"]["loss_at_budget10"] = float(np.mean([out[row][s]["loss_at_budget10"] for s in SUITES]))
            out[row]["mean4"]["saved_at_budget10"] = float(np.mean([out[row][s]["saved_at_budget10"] for s in SUITES]))
    return out


def q58_parts(S):
    """S: {protocol: summary}. Registered ranges (predictions.tsv Q58)."""
    def g(p, row, s, *ks):
        x = S[p][row][s]
        for k in ks:
            x = x[k]
        return x
    parts = []
    for p in ("T", "C"):
        fpr = g(p, "actprobe", "mean4", "fpr")
        b = g(p, "all_gbt", "mean4", "vs_actprobe")
        c = g(p, "all_gbt", "libero_spatial", "vs_actprobe")
        d = g(p, "stac_single", "mean4", "vs_actprobe")
        lg = g(p, "all_gbt", "mean4", "level") - g("R", "all_gbt", "mean4", "level")
        la = g(p, "actprobe", "mean4", "level") - g("R", "actprobe", "mean4", "level")
        ci = b["primary_task_ci"]
        parts += [
            dict(protocol=p, part="a", what="ActProbe realised false-alarm rate on unseen test successes at the 15 % target (four-suite mean)",
                 value=fpr, range="[10, 25]", inside=10 <= fpr <= 25),
            dict(protocol=p, part="b", what="frontier all_gbt - ActProbe (3-12 %), four-suite mean, task CI includes 0",
                 value=b["primary"], ci=ci, range="[0, +5] and task CI includes 0",
                 inside=(0 <= b["primary"] <= 5) and ci[0] <= 0 <= ci[1]),
            dict(protocol=p, part="c", what="frontier all_gbt - ActProbe, LIBERO-spatial", value=c["primary"],
                 ci=c["primary_task_ci"], range="[+2, +12]", inside=2 <= c["primary"] <= 12),
            dict(protocol=p, part="d", what="frontier STAC-Single - ActProbe, four-suite mean", value=d["primary"],
                 ci=d["primary_task_ci"], range="[-2, +4]", inside=-2 <= d["primary"] <= 4),
            dict(protocol=p, part="e1", what="all_gbt frontier level change vs R (57.2)", value=lg, range="|change| < 4",
                 inside=abs(lg) < 4),
            dict(protocol=p, part="e2", what="ActProbe frontier level change vs R (49.9)", value=la, range=">= +3",
                 inside=la >= 3)]
    return parts


def evaluate(nproc):
    assert (OUT / "RUN_STARTED.json").exists()
    assert not (RUN / "results/method_own/q58_task_validation.json").exists(), "evaluated once already"
    eps_all = load_eps()
    allres = {}
    fR = folds_of("R")
    allres["R"] = evaluate_protocol("R", rows_R(fR), fR, eps_all, nproc)
    checks = {}
    saved_stac = rows_R(fR)["stac_single"]
    for p in ("C", "T"):
        fo = folds_of(p)
        rows = {"all_gbt": gbt_rows(p, fo), "actprobe": actprobe_rows(p, fo), "stac_single": stac_rows(fo, eps_all)}
        checks[f"{p}_stac_test_eq_saved_max_abs_diff"] = max(
            float(np.max(np.abs(rows["stac_single"][f][i] - saved_stac[f][i]))) for f in FOLDS for i in fo[f]["test"])
        for row, S in rows.items():
            assert all(np.isfinite(S[f][i]).all() for f in FOLDS for i in S[f]), (p, row)
        E.save_scores(OUT / "scores" / f"actprobe_ens_{p}.npz", rows["actprobe"])
        E.save_scores(OUT / "scores" / f"stac_single_{p}.npz", rows["stac_single"])
        allres[p] = evaluate_protocol(p, rows, fo, eps_all, nproc)
        if p == "T":
            gC, gT = gbt_rows("C", folds_of("C")), rows["all_gbt"]
            checks["all_gbt_C_vs_T_same_training_test_max_abs_diff"] = max(
                float(np.max(np.abs(gC[f][i] - gT[f][i]))) for f in FOLDS for i in fo[f]["test"])
    log(f"checks: {checks}")
    S = {p: summary(jsonable(allres[p])) for p in allres}
    parts = q58_parts(S)
    info = {}
    for p in ("C", "T"):
        info[p] = {}
        for f in FOLDS:
            for s in SEEDS:
                r = json.loads((OUT / "runs" / p / f / "full" / f"seed{s}" / "result.json").read_text())
                info[p][f"{f}/seed{s}"] = dict(selected_epoch=r["selected_epoch"], epochs_run=r["epochs_run"],
                                              train_seconds=round(r["train_seconds"], 1), best_val_auc=r["best_val_auc"])
    out = dict(meta=dict(token=json.loads((OUT / "RUN_STARTED.json").read_text())["token"], head=head(),
                         date=time.strftime("%Y-%m-%d %H:%M"), checks=checks, actprobe_runs=info,
                         rule=json.loads((OUT / "rule.json").read_text())),
               summary=S, q58=parts)
    (OUT / "RESULT_q58.json").write_text(json.dumps(jsonable(allres)) + "\n")
    (RUN / "results/method_own/q58_task_validation.json").write_text(json.dumps(jsonable(out), indent=1) + "\n")
    log("written results/method_own/q58_task_validation.json and results/method_own/q58/RESULT_q58.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["reproduce", "start", "fit_gbt", "evaluate"])
    ap.add_argument("--token")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    nproc = max(1, min(6, a.workers))
    if a.mode == "reproduce":
        reproduce(nproc)
    elif a.mode == "start":
        st = OUT / "RUN_STARTED.json"
        assert not st.exists(), "already started"
        assert a.token and head().startswith(a.token), f"token {a.token} != HEAD {head()}"
        st.write_text(json.dumps(dict(token=a.token, head=head(), started=time.strftime("%Y-%m-%d %H:%M:%S"),
                                      fits="30 ActProbe (C, T x unseen_0..4 x seeds 0-2, CPU) + 10 all_gbt (C, T x 5)"),
                                 indent=1) + "\n")
        log(f"RUN_STARTED token {a.token}")
    elif a.mode == "fit_gbt":
        fit_gbt(nproc)
    else:
        evaluate(nproc)


if __name__ == "__main__":
    main()
