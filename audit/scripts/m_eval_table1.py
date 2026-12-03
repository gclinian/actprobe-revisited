"""[exp-M0] Table-1 mode of the full evaluation (Part C of batch 4; Q40): the FROZEN stack_shrunk on the paper's own
protocol -- the nine Table-1 cells (pi0.5 multi-stage has no unseen cell), the three released partitions per cell
(third_party/actprobe/artifacts/table1/partitions/<B>/<split>_run_<r>.json, exactly the train / val / test lists that
scripts/audit_train.py and the released code use), three seeds.

Roles as scripts/m_eval.py: fitted on the partition's TRAIN split (internal selection nested inside it), the
validation split only for calibration (alarm thresholds), the TEST split scored once. References:
  * our retrained ActProbe (`full`, results/audit_P) read ONLY through the valid tree of group J1
    (results/gpu0_rerun/valid/J1); a run directory marked GPU0_ORIGINAL_NOT_VALID, or missing, makes the script
    REFUSE before any fitting (no GPU-0 original is ever used);
  * STAC-Single and the lookup table recomputed (training-free / train-split rate) on the same partitions;
  * the published ActProbe numbers (results/table1_repro_table.md, column "published ActProbe"): no scores, so only
    differences of means.
Metrics per run: paper metric = the official score() of the release (pooled AUROC, window q .25 of the TEST
partition's longest episode per task: cv_lib window `official_q25`) of the composed score and of the evidence alone;
same-task still-running AUROC q .25 / .50 (cohort T_g, at-risk, within task; pairs inside a run, runs aggregated by
pairs); alarms at alpha 0.15 (global threshold from the validation successes; per-task false-alarm spread over tasks
with >= 5 test successes, pooled over the runs). A cell's paper metric = mean over its three runs (Table-1
convention). Bootstrap (2,000): episodes resampled within outcome inside each run; tasks resampled once per draw and
applied to all three runs; seed mean of the variant per draw; means over the nine cells per draw index.
Usage:  python -B scripts/m_eval_table1.py                 (guarded; refuses while J1 is incomplete)
        python -B scripts/m_eval_table1.py --selftest-dev  (development data only: val halves A / B as val / test;
                                                            ActProbe from its saved VALIDATION scores where valid)
Out:    results/method/eval_table1/{cells.csv, means.csv, m_eval_table1.md, run_info.json}
"""
import argparse
import csv
import json
import math
import os
import pickle
import re
import sys
import time
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
for v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[v] = "1"
RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
sys.path.insert(0, str(RUN / "scripts"))
import numpy as np  # noqa: E402

import m_eval as ME  # noqa: E402
from method import data as D  # noqa: E402
from method import metrics as M  # noqa: E402
from method import variants as VR  # noqa: E402
from method.variants.base import Ctx  # noqa: E402

CL = M.CL
PART = RUN / "third_party/actprobe/artifacts/table1/partitions"
J1 = RUN / "results/gpu0_rerun/valid/J1"
CELLS = [(b, s) for b in D.SETTINGS for s in ("allseen", "unseen") if not (b == "pi05_robocasa_multistage" and s == "unseen")]
RUNS = ["run_1", "run_2", "run_3"]
SEEDS = [0, 1, 2]
N_BOOT = 2000
SCORES = RUN / "scratch/m0/eval_t1_scores"
VARIANT = "stack_shrunk"


def short(b, s):
    return f"{D.SHORT[b]} {'seen' if s == 'allseen' else 'unseen'}"


def published():
    out = {}
    names = {"pi0+LIBERO": "pi0_libero", "OpenVLA+LIBERO": "openvla_libero", "GR00T+RoboCasa": "groot_robocasa",
             "pi0.5+RoboCasaS": "pi05_robocasa", "pi0.5+RoboCasaL": "pi05_robocasa_multistage"}
    for ln in (RUN / "results/table1_repro_table.md").read_text().splitlines():
        m = re.match(r"\| (\S+) (seen|unseen) \| ([0-9.]+) \|", ln)
        if m and m.group(1) in names:
            out[(names[m.group(1)], "allseen" if m.group(2) == "seen" else "unseen")] = float(m.group(3))
    return out


def j1_dir(b, s, r):
    d = J1 / b / f"{s}_{r}" / "full"
    if (d / "GPU0_ORIGINAL_NOT_VALID").exists() or not (d / "result.json").exists():
        return None
    return Path(os.path.realpath(d))


def roles(b, s, r, selftest):
    p = json.loads((PART / b / f"{s}_{r}.json").read_text())
    if selftest:
        E = D.cache(b)["episodes"]
        A, B = D._halves(p["val"], {i: E[i]["task_id"] for i in p["val"]}, {i: E[i]["label"] for i in p["val"]},
                         20261129 + RUNS.index(r) + 10 * (s == "unseen"))
        return dict(train=list(p["train"]), val=A, test=B)
    return dict(train=list(p["train"]), val=list(p["val"]), test=list(p["test"]))


def fit_job(args):
    tag, b, s, r, seed, selftest = args
    p = SCORES / tag / b / f"{s}_{r}_s{seed}.pkl"
    if p.exists():
        return (b, s, r, seed, "exists", 0.0)
    R = roles(b, s, r, selftest)
    t0 = time.process_time()
    proto = "seen" if s == "allseen" else "unseen"
    fold = f"{proto}_{RUNS.index(r)}"
    ctx = Ctx(b, fold, dict(fit=R["train"], dev=R["val"] + R["test"]), D)
    ctx.k = 500 + RUNS.index(r) + 1000 * seed
    m = VR.make(VARIANT)
    m.fit(ctx, D.episodes(b, R["train"]))
    out = {}
    for g in ("val", "test"):
        eps = [{k: v for k, v in e.items() if k != "label"} for e in D.episodes(b, R[g])]
        out[g] = {e["audit_id"]: (np.asarray(sc_, float), np.asarray(ev, float)) for e, (sc_, ev) in zip(eps, m.score(ctx, eps))}
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    with open(tmp, "wb") as f:
        pickle.dump(dict(scores=out, cpu=time.process_time() - t0), f, protocol=4)
    tmp.replace(p)
    return (b, s, r, seed, "fitted", time.process_time() - t0)


def ref_actprobe(b, s, r, R, selftest):
    d = j1_dir(b, s, r)
    if d is None:
        return None
    out = {}
    for g, prefix in (("val", "val_"), ("test", "")):
        if selftest and g == "test":
            prefix = "val_"
        eps = json.loads((d / f"{prefix}episodes.json").read_text())
        z = np.load(d / f"{prefix}scores.npz")
        m = {e["audit_id"]: np.asarray(z[f"episode_{j}"], float) for j, e in enumerate(eps)}
        out[g] = {i: (m[i], m[i]) for i in R[g]}
    return out


def training_free(name, b, s, r, R):
    proto = "seen" if s == "allseen" else "unseen"
    ctx = Ctx(b, f"{proto}_{RUNS.index(r)}", dict(fit=R["train"], dev=R["val"] + R["test"]), D)
    m = VR.make(name)
    m.fit(ctx, D.episodes(b, R["train"]))
    out = {}
    for g in ("val", "test"):
        eps = [{k: v for k, v in e.items() if k != "label"} for e in D.episodes(b, R[g])]
        out[g] = {e["audit_id"]: (np.asarray(a, float), np.asarray(c, float)) for e, (a, c) in zip(eps, m.score(ctx, eps))}
    return out


def rec(b, ids):
    E = D.cache(b)["episodes"]
    return [dict(audit_id=i, task_id=E[i]["task_id"], label=E[i]["label"], length=E[i]["length"]) for i in ids]


def run_stats(b, sc, ids, snap):
    """Per run: matrices for paper (official window; composed / evidence) and RUN q .25 / .50 (cohort, at-risk, within)."""
    eps = rec(b, ids)
    yy = np.array([e["label"] for e in eps])
    L = np.array([e["length"] for e in eps])
    tt = np.array([e["task_id"] for e in eps])
    out = []
    for which, win, within in ((0, "official_q25", False), (1, "official_q25", False), (1, "q025", True), (1, "q050", True)):
        cut, raw = CL.cut_for(eps, win, b)
        v = CL.window_scores([sc[i][which] for i in ids], cut)
        m = (L >= raw) if within else np.ones(len(eps), bool)
        if within and snap:
            v = CL.snap(v)
        F_ = np.nonzero(m & (yy == 1))[0]
        S_ = np.nonzero(m & (yy == 0))[0]
        C = CL.comparison_matrix(v[F_], v[S_]).astype(np.float32)
        Pm = np.ones_like(C)
        if within:
            same = (tt[F_][:, None] == tt[S_][None, :]).astype(np.float32)
            C, Pm = C * same, same
        out.append((F_, S_, C, Pm))
    return out


def far(b, per_run, Rs):
    pt = defaultdict(lambda: [0, 0])
    for r, sc in per_run.items():
        ve, te = rec(b, Rs[r]["val"]), rec(b, Rs[r]["test"])
        vv = CL.window_scores([sc["val"][e["audit_id"]][1] for e in ve], CL.cut_for(ve, "q025", b)[0])
        tv = CL.window_scores([sc["test"][e["audit_id"]][1] for e in te], CL.cut_for(te, "q025", b)[0])
        tau = M.fcp_tau(vv[np.array([e["label"] for e in ve]) == 0], 0.15)
        for e, x in zip(te, tv):
            if e["label"] == 0:
                pt[e["task_id"]][0] += 1
                pt[e["task_id"]][1] += int(x >= tau)
    fars = [a / n for n, a in pt.values() if n >= 5]
    return (100 * float(np.std(fars, ddof=1)) if len(fars) > 1 else float("nan"), 100 * float(np.max(fars)) if fars else float("nan"))


def cell_job(args):
    tag, b, s, selftest = args
    Rs = {r: roles(b, s, r, selftest) for r in RUNS}
    E = D.cache(b)["episodes"]
    tasks = sorted({E[i]["task_id"] for r in RUNS for i in Rs[r]["test"]})
    rng = np.random.default_rng(20261130 + 17 * CELLS.index((b, s)))
    td = rng.integers(0, len(tasks), (N_BOOT, len(tasks)))
    Wt_task = np.stack([np.bincount(td[k], minlength=len(tasks)) for k in range(N_BOOT)]).astype(np.float32)
    Wruns = {}
    for r in RUNS:
        ids = Rs[r]["test"]
        y = np.array([E[i]["label"] for i in ids])
        ti = np.array([tasks.index(E[i]["task_id"]) for i in ids])
        We = np.zeros((N_BOOT, len(ids)), np.float32)
        for lab in (0, 1):
            idx = np.nonzero(y == lab)[0]
            dr = rng.integers(0, len(idx), (N_BOOT, len(idx)))
            for k in range(N_BOOT):
                We[k] += np.bincount(idx[dr[k]], minlength=len(ids))
        Wruns[r] = {"episodes": We, "tasks": Wt_task[:, ti]}
    dets = {}
    dets[VARIANT] = [{r: pickle.load(open(SCORES / tag / b / f"{s}_{r}_s{sd}.pkl", "rb"))["scores"] for r in RUNS} for sd in SEEDS]
    ap = {r: ref_actprobe(b, s, r, Rs[r], selftest) for r in RUNS}
    if all(v is not None for v in ap.values()):
        dets["actprobe"] = [ap]
    dets["stac"] = [{r: training_free("ref_stac", b, s, r, Rs[r]) for r in RUNS}]
    dets["lookup"] = [{r: training_free("ref_lookup", b, s, r, Rs[r]) for r in RUNS}]
    res = dict(setting=b, split=s, values={}, draws={}, far={}, n_runs_actprobe=sum(v is not None for v in ap.values()))
    for name, seeds in dets.items():
        snap = name == "actprobe"
        vals, drs = [], []
        for per_run in seeds:
            pv = np.zeros(4)
            num, den = {w: np.zeros((N_BOOT, 4)) for w in ("episodes", "tasks")}, {w: np.zeros((N_BOOT, 4)) for w in ("episodes", "tasks")}
            un = np.zeros(4)
            ud = np.zeros(4)
            paper_runs = {w: [] for w in ("episodes", "tasks")}
            paper_pt = []
            for r in RUNS:
                ids = Rs[r]["test"]
                st = run_stats(b, per_run[r]["test"], ids, snap)
                pr = np.zeros(2)
                pr_d = {w: np.zeros((N_BOOT, 2)) for w in ("episodes", "tasks")}
                for j, (F_, S_, C, Pm) in enumerate(st):
                    u, p_ = float(C.sum()), float(Pm.sum())
                    if j < 2:
                        pr[j] = 100 * u / p_ if p_ else float("nan")
                    else:
                        un[j] += u
                        ud[j] += p_
                    for w, W in Wruns[r].items():
                        wF, wS = W[:, F_], W[:, S_]
                        nu = np.einsum("bj,bj->b", wF @ C, wS)
                        de = np.einsum("bj,bj->b", wF @ Pm, wS)
                        if j < 2:
                            with np.errstate(invalid="ignore", divide="ignore"):
                                pr_d[w][:, j] = 100 * nu / de
                        else:
                            num[w][:, j] += nu
                            den[w][:, j] += de
                paper_pt.append(pr)
                for w in pr_d:
                    paper_runs[w].append(pr_d[w])
            pv[:2] = np.mean(paper_pt, 0)
            pv[2:] = 100 * un[2:] / ud[2:]
            dr = {}
            for w in ("episodes", "tasks"):
                x = np.zeros((N_BOOT, 4))
                x[:, :2] = np.mean(paper_runs[w], 0)
                with np.errstate(invalid="ignore", divide="ignore"):
                    x[:, 2:] = 100 * num[w][:, 2:] / den[w][:, 2:]
                dr[w] = x
            vals.append(pv)
            drs.append(dr)
            res["far"].setdefault(name, []).append(far(b, per_run, Rs))
        res["values"][name] = dict(mean=np.mean(vals, 0).tolist(), seeds=[v.tolist() for v in vals])
        res["draws"][name] = {w: np.mean([d[w] for d in drs], 0) for w in ("episodes", "tasks")}
        res["far"][name] = tuple(float(np.nanmean([f[j] for f in res["far"][name]])) for j in (0, 1))
    return res


METR = ["paper (composed)", "paper (evidence)", "same-task q .25", "same-task q .50"]


def iv(x):
    x = np.asarray(x)
    x = x[np.isfinite(x)]
    return (float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))) if len(x) else (float("nan"), float("nan"))


def summarise(results, head, out, selftest):
    pub = published()
    C = {(r["setting"], r["split"]): r for r in results}
    L = [f"# Table-1 protocol: frozen stack_shrunk on the released partitions ({'SELFTEST on development data — NOT a test result' if selftest else 'test partitions'})", "",
         f"Commit **{head}**. `scripts/m_eval_table1.py` (protocol in its docstring). Values x100. Paper metric = the release's "
         "official score() (pooled AUROC, window q .25 of the test partition's longest episode per task), mean over the "
         "three runs; same-task AUROC pooled over the runs by pairs. Δ: [episodes] [tasks] 95 % bootstrap; published: "
         "difference of means only.", ""]
    has_ap = all("actprobe" in r["values"] for r in results)
    L += ["## Per cell", "", "| cell | metric | stack_shrunk (seeds) | ActProbe retrained (J1) | published | STAC-Single | lookup | Δ retrained [ep] [task] | Δ published |",
          "|---|---|---|---|---|---|---|---|---|"]
    rows, mrows = [], []
    for c in CELLS:
        if c not in C:
            continue
        r = C[c]
        for j, mt in enumerate(METR):
            v = r["values"][VARIANT]["mean"][j]
            ap = r["values"].get("actprobe", {}).get("mean", [float("nan")] * 4)[j]
            pb = pub.get(c, float("nan")) if j == 0 else float("nan")
            d = ""
            if "actprobe" in r["values"]:
                de = iv(r["draws"][VARIANT]["episodes"][:, j] - r["draws"]["actprobe"]["episodes"][:, j])
                dt = iv(r["draws"][VARIANT]["tasks"][:, j] - r["draws"]["actprobe"]["tasks"][:, j])
                d = f"{v - ap:+.1f} [{de[0]:+.1f}, {de[1]:+.1f}] [{dt[0]:+.1f}, {dt[1]:+.1f}]"
            L.append(f"| {short(*c)} | {mt} | {v:.1f} ({', '.join(f'{x[j]:.1f}' for x in r['values'][VARIANT]['seeds'])}) | "
                     f"{ap:.1f} | {'' if math.isnan(pb) else f'{pb:.1f}'} | {r['values']['stac']['mean'][j]:.1f} | "
                     f"{r['values']['lookup']['mean'][j]:.1f} | {d} | {'' if math.isnan(pb) else f'{v - pb:+.1f}'} |")
            rows.append(dict(setting=c[0], split=c[1], metric=mt, stack_shrunk=v, actprobe=ap, published=pb,
                             stac=r["values"]["stac"]["mean"][j], lookup=r["values"]["lookup"]["mean"][j],
                             seeds=[x[j] for x in r["values"][VARIANT]["seeds"]]))
    L.append("")
    cells = [c for c in CELLS if c in C]
    L += ["## Means over the cells", "", "| metric | stack_shrunk | ActProbe retrained | published (paper metric) | Δ retrained [ep] [task] | Δ published | cells ahead of retrained | cells ahead of published |",
          "|---|---|---|---|---|---|---|---|"]
    for j, mt in enumerate(METR):
        v = np.mean([C[c]["values"][VARIANT]["mean"][j] for c in cells])
        if has_ap:
            ap = np.mean([C[c]["values"]["actprobe"]["mean"][j] for c in cells])
            de = iv(np.mean([C[c]["draws"][VARIANT]["episodes"][:, j] - C[c]["draws"]["actprobe"]["episodes"][:, j] for c in cells], 0))
            dt = iv(np.mean([C[c]["draws"][VARIANT]["tasks"][:, j] - C[c]["draws"]["actprobe"]["tasks"][:, j] for c in cells], 0))
            ahead = sum(C[c]["values"][VARIANT]["mean"][j] > C[c]["values"]["actprobe"]["mean"][j] for c in cells)
            dtxt = f"{v - ap:+.1f} [{de[0]:+.1f}, {de[1]:+.1f}] [{dt[0]:+.1f}, {dt[1]:+.1f}]"
        else:
            ap, dtxt, ahead, de, dt = float("nan"), "n/a (ActProbe runs missing)", "n/a", (float("nan"),) * 2, (float("nan"),) * 2
        pb = np.mean([pub[c] for c in cells]) if j == 0 else float("nan")
        ahead_p = sum(C[c]["values"][VARIANT]["mean"][0] > pub[c] for c in cells) if j == 0 else ""
        L.append(f"| {mt} | {v:.1f} | {ap:.1f} | {'' if math.isnan(pb) else f'{pb:.1f}'} | {dtxt} | {'' if math.isnan(pb) else f'{v - pb:+.1f}'} | "
                 f"{ahead} of {len(cells)} | {ahead_p}{'' if ahead_p == '' else f' of {len(cells)}'} |")
        mrows.append(dict(metric=mt, stack_shrunk=v, actprobe=ap, published=pb, d_ep_lo=de[0], d_ep_hi=de[1], d_task_lo=dt[0], d_task_hi=dt[1]))
    L += ["", "## Alarms at alpha = 0.15: per-task false-alarm sd / worst task (global threshold from the validation successes)", "",
          "| cell | stack_shrunk | ActProbe | STAC-Single |", "|---|---|---|---|"]
    for c in cells:
        fr = C[c]["far"]
        L.append(f"| {short(*c)} | {fr[VARIANT][0]:.1f} / {fr[VARIANT][1]:.1f} | "
                 + (f"{fr['actprobe'][0]:.1f} / {fr['actprobe'][1]:.1f}" if "actprobe" in fr else "n/a") + f" | {fr['stac'][0]:.1f} / {fr['stac'][1]:.1f} |")
    seen = [c for c in cells if c[1] == "allseen"]
    sv = np.nanmean([C[c]["far"][VARIANT][0] for c in seen])
    sa = np.nanmean([C[c]["far"]["actprobe"][0] for c in seen]) if has_ap else float("nan")
    L += [f"| seen mean | {sv:.1f} | {sa:.1f} | {np.nanmean([C[c]['far']['stac'][0] for c in seen]):.1f} |", ""]
    # Q40
    if has_ap:
        g = lambda j: [C[c]["values"][VARIANT]["mean"][j] - C[c]["values"]["actprobe"]["mean"][j] for c in cells]  # noqa: E731
        L += ["## Q40 laid out as numbers (the lead writes the verdict)", "",
              f"(a) composed paper metric, mean of the nine cells − retrained ActProbe: {mrows[0]['stack_shrunk'] - mrows[0]['actprobe']:+.1f} "
              f"[task {mrows[0]['d_task_lo']:+.1f}, {mrows[0]['d_task_hi']:+.1f}] (registered +2 to +5, task interval excluding 0)",
              f"(b) against the published numbers: {mrows[0]['stack_shrunk'] - mrows[0]['published']:+.1f} on the nine-cell mean; ahead in "
              f"{sum(C[c]['values'][VARIANT]['mean'][0] > pub[c] for c in cells)} of {len(cells)} cells; GR00T unseen "
              + (f"{C[('groot_robocasa', 'unseen')]['values'][VARIANT]['mean'][0] - pub[('groot_robocasa', 'unseen')]:+.1f}" if ('groot_robocasa', 'unseen') in C else "n/a")
              + " (registered 0 to +4, >= 6 of 9 ahead, behind on GR00T unseen)",
              f"(c) same-task q .25, mean of nine − retrained ActProbe: {mrows[2]['stack_shrunk'] - mrows[2]['actprobe']:+.1f} "
              f"[task {mrows[2]['d_task_lo']:+.1f}, {mrows[2]['d_task_hi']:+.1f}]; ahead in {sum(x > 0 for x in g(2))} of {len(cells)} cells (registered +3 to +8, >= 8 of 9)",
              f"(d) per-task false-alarm sd at alpha 0.15, seen cells: stack_shrunk {sv:.1f} vs ActProbe {sa:.1f} (ratio {sv / sa:.2f}; registered <= 0.5)", ""]
    (out / "m_eval_table1.md").write_text("\n".join(L) + "\n")
    for fn, rr in (("cells.csv", rows), ("means.csv", mrows)):
        with (out / fn).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rr[0]))
            w.writeheader()
            w.writerows(rr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--procs", type=int, default=6)
    ap.add_argument("--selftest-dev", action="store_true")
    ap.add_argument("--settings", nargs="+", default=D.SETTINGS)
    ap.add_argument("--run-token", default=None, help="REQUIRED for a test-partition run: the current HEAD short hash")
    ap.add_argument("--dry-run-guard", action="store_true", help="evaluate the guard only and exit; never fits or scores")
    a = ap.parse_args()
    cells = [c for c in CELLS if c[0] in a.settings]
    missing = [(b, s, r) for b, s in cells for r in RUNS if j1_dir(b, s, r) is None]
    if a.dry_run_guard:                    # [after the two accidental starts] guard check without any fitting
        if missing:
            print(f"DRY RUN: would refuse: J1 incomplete ({len(missing)} runs missing)")
        else:
            try:
                r_ = ME.guard()
                print(f"DRY RUN: guard passes (HEAD {r_[0]}); J1 complete; nothing fitted, nothing scored")
            except SystemExit as ex:
                print(f"DRY RUN: guard refuses: {ex}")
        return
    if not a.selftest_dev:
        head_now = ME.git("rev-parse", "--short", "HEAD").stdout.strip()
        if a.run_token != head_now:
            sys.exit(f"REFUSED: a test-partition run needs --run-token {head_now} (the current HEAD); got {a.run_token!r}")
    if a.selftest_dev:
        head, tag, out = "selftest", "selftest", RUN / "scratch/m0/eval_table1_selftest"
    else:
        if missing:
            sys.exit("REFUSED: the J1 valid tree is incomplete for the Table-1 runs of ActProbe (GPU-0 originals are not "
                     f"used): {len(missing)} missing: " + ", ".join(f"{b}/{s}_{r}" for b, s, r in missing))
        head, variants, rules, items = ME.guard()
        assert VARIANT in variants
        tag, out = f"t1_{head}", RUN / "results/method/eval_table1"
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(tag, b, s, r, sd, a.selftest_dev) for b, s in cells for r in RUNS for sd in SEEDS]
    jobs.sort(key=lambda j: -len(D.cache(j[1])["episodes"]))
    t0 = time.time()
    with Pool(min(a.procs, 6)) as pool:
        for r in pool.imap_unordered(fit_job, jobs):
            print("fit", r, f"{time.time() - t0:.0f}s", flush=True)
    with Pool(min(a.procs, 6)) as pool:
        results = pool.map(cell_job, [(tag, b, s, a.selftest_dev) for b, s in cells])
    (out / "run_info.json").write_text(json.dumps(dict(head=head, start=t0, end=time.time(), cells=cells,
                                                       missing_actprobe=missing if a.selftest_dev else []), indent=1) + "\n")
    summarise(results, head, out, a.selftest_dev)
    print("wrote", out, flush=True)


if __name__ == "__main__":
    main()
