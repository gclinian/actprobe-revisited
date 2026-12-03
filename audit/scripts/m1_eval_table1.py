"""[exp-M1] Table-1 protocol for the FROZEN levels_v2 (prediction Q44 (d), (e)) -- ONE run: the nine Table-1 cells, the
three released partitions per cell, three seeds. Imports scripts/m_eval_table1.py (v1, commit 588480b) and reuses its
roles, references (retrained ActProbe through the J1 valid tree only; STAC-Single and lookup recomputed; published
numbers), metrics and bootstrap (cell_job) unchanged; differences:
* levels_v2 is FITTED ON THE UNION OF THE PARTITION'S TRAIN AND VALIDATION SPLITS; its validation-role scores are its
  cross-fitted (out-of-fold) scores; the test split is scored once by the model fitted on the whole union;
* its alarm threshold (alpha 0.15, global, as m_eval_table1) is calibrated on the cross-fitted scores of the union's
  successes; references as v1 (validation successes);
* the DR-M5 frontier comparison on the partitions (m_frontier.table1_job procedure; scripts/m1_frontier_lib.py):
  gate + timer + levels_v2 evidence alarm against gate + timer + ActProbe alarm and against gate + timer + STAC-Single;
* report results/method/eval_table1_v2/m1_eval_table1.md with the v1 value (stack_shrunk: results/method/eval_table1/,
  results/method/frontier_table1.csv) next to every number; Δ to STAC-Single with intervals; DR-M1 (i)-(iii) and
  Q44 (d), (e) laid out as numbers.
Guard: --run-token = HEAD; J1 complete; configs/levels_v2.json equals the registry entry; it, src/method/,
scripts/m1_eval_table1.py, m1_eval.py, m1_frontier_lib.py, m_eval_table1.py, m_eval.py, m_frontier.py tracked and
unchanged; results/method/eval_table1_v2/STARTED.json absent (one run only).
Usage:  python -B scripts/m1_eval_table1.py --run-token HEAD [--procs 5]
        python -B scripts/m1_eval_table1.py --dry-run-guard
        python -B scripts/m1_eval_table1.py --selftest-dev   (code check on DEVELOPMENT data of protocol v3 only:
            unlocked episodes of each partition's train split as train, halves of the unlocked validation split as
            val / test; ActProbe replaced by STAC-Single (stand-in, labelled); output scratch/m1/eval_table1_selftest/)
        python -B scripts/m1_eval_table1.py --summarise-only
Out:    results/method/eval_table1_v2/{m1_eval_table1.md, cells.csv, means.csv, frontier.csv, frontier_points.csv,
        results.pkl, frontier.pkl, run_info.json}
"""
import argparse
import csv
import json
import math
import os
import pickle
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

import m1_eval as E1  # noqa: E402  (guard helpers, selftest shim; importing it patches m_eval.alarms only)
import m_eval as ME  # noqa: E402
import m_eval_table1 as T1  # noqa: E402
from method import data as D1  # noqa: E402
from method import metrics as M  # noqa: E402
from method import variants as VR  # noqa: E402
from method.variants.base import Ctx  # noqa: E402

CL = M.CL
VARIANT = E1.VARIANT
OUT = RUN / "results/method/eval_table1_v2"
SCORES = RUN / "scratch/m1/eval_t1_scores"
V1 = RUN / "results/method/eval_table1"
GUARDED = ["src/method", "results/method/configs/levels_v2.json", "scripts/m1_eval_table1.py", "scripts/m1_eval.py",
           "scripts/m1_frontier_lib.py", "scripts/m_eval_table1.py", "scripts/m_eval.py", "scripts/m_frontier.py"]
D = D1
METR = T1.METR


def guard(token):
    head = ME.git("rev-parse", "--short", "HEAD").stdout.strip()
    if token != head:
        sys.exit(f"REFUSED: a test-partition run needs --run-token {head} (the current HEAD); got {token!r}")
    cfg = RUN / "results/method/configs" / f"{VARIANT}.json"
    if not cfg.exists() or json.loads(cfg.read_text()) != json.loads(json.dumps(VR.describe(VARIANT), default=str)):
        sys.exit(f"REFUSED: {cfg} missing or different from the registry entry")
    for p in GUARDED:
        if ME.git("ls-files", "--error-unmatch", p).returncode != 0:
            sys.exit(f"REFUSED: {p} is not tracked by git")
        if ME.git("diff", "--quiet", "HEAD", "--", p).returncode != 0:
            sys.exit(f"REFUSED: {p} differs from the committed version")
    st = ME.git("status", "--porcelain", "--", "src/method").stdout.strip()
    if st:
        sys.exit(f"REFUSED: uncommitted files under src/method:\n{st}")
    missing = [(b, s, r) for b, s in T1.CELLS for r in T1.RUNS if T1.j1_dir(b, s, r) is None]
    if missing:
        sys.exit(f"REFUSED: J1 valid tree incomplete ({len(missing)} ActProbe runs missing)")
    if (OUT / "STARTED.json").exists():
        sys.exit(f"REFUSED: {OUT / 'STARTED.json'} exists -- the one Table-1 run of levels_v2 has started already")
    return head


def install_selftest():
    global D
    E1.install_selftest()
    D = E1.D
    T1.D = D

    def roles(b, s, r, selftest):
        p = json.loads((T1.PART / b / f"{s}_{r}.json").read_text())
        lk = D.DV.locked(b)
        E = D.cache(b)["episodes"]
        val = [i for i in p["val"] if i not in lk]
        A, B = D1._halves(val, {i: E[i]["task_id"] for i in val}, {i: E[i]["label"] for i in val},
                          20261129 + T1.RUNS.index(r) + 10 * (s == "unseen"))
        return dict(train=[i for i in p["train"] if i not in lk], val=A, test=B)
    T1.roles = roles

    def ref_actprobe(b, s, r, R, selftest):          # STAC-Single stand-in (no ActProbe scores read in the selftest)
        out = {}
        for g in ("val", "test"):
            out[g] = {e["audit_id"]: (np.cumsum(e["raw2"][:, 1].astype(np.float32)).astype(np.float64),) * 2
                      for e in D.episodes(b, R[g])}
        return out
    T1.ref_actprobe = ref_actprobe


def fit_job(args):
    tag, b, s, r, seed, selftest = args
    p = SCORES / tag / b / f"{s}_{r}_s{seed}.pkl"
    if p.exists():
        return (b, s, r, seed, "exists", 0.0)
    R = T1.roles(b, s, r, selftest)
    fit_ids = list(R["train"]) + list(R["val"])
    assert not (set(fit_ids) & set(R["test"]))
    t0 = time.process_time()
    proto = "seen" if s == "allseen" else "unseen"
    fold = f"{proto}_{T1.RUNS.index(r)}"
    ctx = Ctx(b, fold, dict(fit=fit_ids, dev=R["test"]), D)
    ctx.k = 500 + T1.RUNS.index(r) + 1000 * seed
    m = VR.make(VARIANT)
    m.fit(ctx, D.episodes(b, fit_ids))
    eps = [{k: v for k, v in e.items() if k != "label"} for e in D.episodes(b, R["test"])]
    out = {"test": {e["audit_id"]: (np.asarray(a_, float), np.asarray(ev, float)) for e, (a_, ev) in zip(eps, m.score(ctx, eps))}}
    out["val"] = {i: (np.asarray(m.oof[i][0], float), np.asarray(m.oof[i][1], float)) for i in R["val"]}
    out["cal"] = {i: (np.asarray(m.oof[i][0], float), np.asarray(m.oof[i][1], float)) for i in fit_ids}
    info = dict(weights=m.w.tolist(), a=m.a, g=m.g, c0=m.c0, members=m.member_names, n_fit=len(fit_ids))
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    with open(tmp, "wb") as f:
        pickle.dump(dict(scores=out, info=info, cpu=time.process_time() - t0), f, protocol=4)
    tmp.replace(p)
    return (b, s, r, seed, "fitted", time.process_time() - t0)


_orig_far = T1.far


def far(b, per_run, Rs):
    """m_eval_table1.far; for levels_v2 (`cal` role) the threshold comes from the cross-fitted union's successes."""
    if "cal" not in next(iter(per_run.values())):
        return _orig_far(b, per_run, Rs)
    pt = defaultdict(lambda: [0, 0])
    for r, sc in per_run.items():
        ce = T1.rec(b, list(Rs[r]["train"]) + list(Rs[r]["val"]))
        te = T1.rec(b, Rs[r]["test"])
        cv = CL.window_scores([sc["cal"][e["audit_id"]][1] for e in ce], CL.cut_for(ce, "q025", b)[0])
        tv = CL.window_scores([sc["test"][e["audit_id"]][1] for e in te], CL.cut_for(te, "q025", b)[0])
        tau = M.fcp_tau(cv[np.array([e["label"] for e in ce]) == 0], 0.15)
        for e, x in zip(te, tv):
            if e["label"] == 0:
                pt[e["task_id"]][0] += 1
                pt[e["task_id"]][1] += int(x >= tau)
    fars = [a / n for n, a in pt.values() if n >= 5]
    return (100 * float(np.std(fars, ddof=1)) if len(fars) > 1 else float("nan"), 100 * float(np.max(fars)) if fars else float("nan"))


T1.far = far


def frontier_job(args):
    import m1_frontier_lib as FL
    tag, b, s, selftest = args
    return FL.t1_frontier(D, T1, tag, VARIANT, b, s, selftest, lambda b_, s_, r_, R_: T1.ref_actprobe(b_, s_, r_, R_, selftest))


def iv(x):
    return T1.iv(x)


def read_csv(p):
    with open(p) as f:
        return list(csv.DictReader(f))


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def report(results, fr, head, out, selftest):
    import m1_frontier_lib as FL
    pub = T1.published()
    C = {(r["setting"], r["split"]): r for r in results}
    cells = [c for c in T1.CELLS if c in C]
    v1c = {} if selftest else {(r["setting"], r["split"], r["metric"]): r for r in read_csv(V1 / "cells.csv")}
    v1m = {} if selftest else {r["metric"]: r for r in read_csv(V1 / "means.csv")}
    v1f = {} if selftest else {(r["protocol"], r["setting"], r["rule"], r["reference"]): r for r in read_csv(RUN / "results/method/frontier_table1.csv")}
    ap_name = "actprobe"
    L = [f"# Table-1 protocol: frozen levels_v2 on the released partitions — {'SELFTEST on development data (ActProbe replaced by a STAC-Single stand-in; NOT a test result)' if selftest else 'test partitions, one run'} (prediction Q44 (d), (e))", "",
         f"Commit **{head}**. `scripts/m1_eval_table1.py` (protocol in its docstring). Values x100. levels_v2 fitted on train + "
         "validation of each partition (cross-fitting inside the union); v1 = stack_shrunk (results/method/eval_table1/, commit "
         "588480b; fitted on train only), shown next to each number. Paper metric = the release's official score() (window q .25 "
         "of the test partition's longest episode per task), mean over the three runs; same-task AUROC pooled over the runs by "
         "pairs. Δ: [episodes] [tasks] 95 % bootstrap (2,000); published: difference of means only. Count of variants scored on "
         "the Table-1 partitions so far: one (v1) + levels_v2 = two.", "",
         "## Per cell", "",
         "| cell | metric | levels_v2 (seeds) | v1 | ActProbe retrained | published | STAC-Single | lookup | Δ retrained [ep] [task] (v1 Δ) | Δ published (v1) | Δ STAC [ep] [task] (v1 Δ) |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    rows = []
    S = {}
    for c in cells:
        r = C[c]
        for j, mt in enumerate(METR):
            v = r["values"][VARIANT]["mean"][j]
            ap = r["values"][ap_name]["mean"][j]
            st = r["values"]["stac"]["mean"][j]
            pb = pub.get(c, float("nan")) if j == 0 else float("nan")
            x1 = fnum(v1c.get((c[0], c[1], mt), {}).get("stack_shrunk"))
            de = iv(r["draws"][VARIANT]["episodes"][:, j] - r["draws"][ap_name]["episodes"][:, j])
            dt = iv(r["draws"][VARIANT]["tasks"][:, j] - r["draws"][ap_name]["tasks"][:, j])
            se = iv(r["draws"][VARIANT]["episodes"][:, j] - r["draws"]["stac"]["episodes"][:, j])
            stt = iv(r["draws"][VARIANT]["tasks"][:, j] - r["draws"]["stac"]["tasks"][:, j])
            S[(c, j, "ap")] = (v - ap, dt[0], dt[1])
            S[(c, j, "stac")] = (v - st, stt[0], stt[1])
            L.append(f"| {T1.short(*c)} | {mt} | {v:.1f} ({', '.join(f'{x[j]:.1f}' for x in r['values'][VARIANT]['seeds'])}) | {x1:.1f} | "
                     f"{ap:.1f} | {'' if math.isnan(pb) else f'{pb:.1f}'} | {st:.1f} | {r['values']['lookup']['mean'][j]:.1f} | "
                     f"{v - ap:+.1f} [{de[0]:+.1f}, {de[1]:+.1f}] [{dt[0]:+.1f}, {dt[1]:+.1f}] ({x1 - ap:+.1f}) | "
                     f"{'' if math.isnan(pb) else f'{v - pb:+.1f} ({x1 - pb:+.1f})'} | "
                     f"{v - st:+.1f} [{se[0]:+.1f}, {se[1]:+.1f}] [{stt[0]:+.1f}, {stt[1]:+.1f}] ({x1 - st:+.1f}) |")
            rows.append(dict(setting=c[0], split=c[1], metric=mt, levels_v2=v, v1_stack_shrunk=x1, actprobe=ap, published=pb, stac=st,
                             lookup=r["values"]["lookup"]["mean"][j], seeds=[x[j] for x in r["values"][VARIANT]["seeds"]],
                             d_ap_task_lo=dt[0], d_ap_task_hi=dt[1], d_stac_task_lo=stt[0], d_stac_task_hi=stt[1]))
    L.append("")
    L += ["## Means over the nine cells", "",
          "| metric | levels_v2 | v1 | ActProbe retrained | published | Δ retrained [ep] [task] | v1 Δ retrained [ep] [task] | Δ published (v1) | Δ STAC [ep] [task] | cells ahead of retrained (v1) | cells ahead of published (v1) | cells ahead of STAC |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    mrows = []
    for j, mt in enumerate(METR):
        v = np.mean([C[c]["values"][VARIANT]["mean"][j] for c in cells])
        ap = np.mean([C[c]["values"][ap_name]["mean"][j] for c in cells])
        st = np.mean([C[c]["values"]["stac"]["mean"][j] for c in cells])
        de = iv(np.mean([C[c]["draws"][VARIANT]["episodes"][:, j] - C[c]["draws"][ap_name]["episodes"][:, j] for c in cells], 0))
        dt = iv(np.mean([C[c]["draws"][VARIANT]["tasks"][:, j] - C[c]["draws"][ap_name]["tasks"][:, j] for c in cells], 0))
        se = iv(np.mean([C[c]["draws"][VARIANT]["episodes"][:, j] - C[c]["draws"]["stac"]["episodes"][:, j] for c in cells], 0))
        stt = iv(np.mean([C[c]["draws"][VARIANT]["tasks"][:, j] - C[c]["draws"]["stac"]["tasks"][:, j] for c in cells], 0))
        ahead = sum(C[c]["values"][VARIANT]["mean"][j] > C[c]["values"][ap_name]["mean"][j] for c in cells)
        ahead_s = sum(C[c]["values"][VARIANT]["mean"][j] > C[c]["values"]["stac"]["mean"][j] for c in cells)
        r1 = v1m.get(mt, {})
        x1 = fnum(r1.get("stack_shrunk"))
        v1_ahead = sum(fnum(v1c.get((c[0], c[1], mt), {}).get("stack_shrunk")) > C[c]["values"][ap_name]["mean"][j] for c in cells) if v1c else "n/a"
        pb = np.mean([pub[c] for c in cells]) if j == 0 else float("nan")
        ahead_p = sum(C[c]["values"][VARIANT]["mean"][0] > pub[c] for c in cells) if j == 0 else ""
        v1_ahead_p = sum(fnum(v1c.get((c[0], c[1], mt), {}).get("stack_shrunk")) > pub[c] for c in cells) if (j == 0 and v1c) else ""
        S[("mean", j, "ap")] = (v - ap, dt[0], dt[1])
        S[("mean", j, "stac")] = (v - st, stt[0], stt[1])
        S[("mean", j, "pub")] = (v - pb, ahead_p)
        S[("mean", j, "ahead")] = ahead
        L.append(f"| {mt} | {v:.1f} | {x1:.1f} | {ap:.1f} | {'' if math.isnan(pb) else f'{pb:.1f}'} | "
                 f"{v - ap:+.1f} [{de[0]:+.1f}, {de[1]:+.1f}] [{dt[0]:+.1f}, {dt[1]:+.1f}] | "
                 f"{x1 - ap:+.1f} [{fnum(r1.get('d_ep_lo')):+.1f}, {fnum(r1.get('d_ep_hi')):+.1f}] [{fnum(r1.get('d_task_lo')):+.1f}, {fnum(r1.get('d_task_hi')):+.1f}] | "
                 f"{'' if math.isnan(pb) else f'{v - pb:+.1f} ({x1 - pb:+.1f})'} | {v - st:+.1f} [{se[0]:+.1f}, {se[1]:+.1f}] [{stt[0]:+.1f}, {stt[1]:+.1f}] | "
                 f"{ahead} of {len(cells)} ({v1_ahead}) | {ahead_p}{'' if ahead_p == '' else f' of {len(cells)} ({v1_ahead_p})'} | {ahead_s} of {len(cells)} |")
        mrows.append(dict(metric=mt, levels_v2=v, v1=x1, actprobe=ap, published=pb, stac=st, d_ep_lo=de[0], d_ep_hi=de[1],
                          d_task_lo=dt[0], d_task_hi=dt[1], d_stac_task_lo=stt[0], d_stac_task_hi=stt[1]))
    L += ["", "## Alarms at alpha = 0.15: per-task false-alarm sd / worst task (global threshold; levels_v2 from the cross-fitted union)", "",
          "| cell | levels_v2 | v1 (from v1 report) | ActProbe | STAC-Single |", "|---|---|---|---|---|"]
    for c in cells:
        fr_ = C[c]["far"]
        L.append(f"| {T1.short(*c)} | {fr_[VARIANT][0]:.1f} / {fr_[VARIANT][1]:.1f} | see eval_table1/m_eval_table1.md | "
                 f"{fr_[ap_name][0]:.1f} / {fr_[ap_name][1]:.1f} | {fr_['stac'][0]:.1f} / {fr_['stac'][1]:.1f} |")
    seen = [c for c in cells if c[1] == "allseen"]
    L += [f"| seen mean | {np.nanmean([C[c]['far'][VARIANT][0] for c in seen]):.1f} | v1 12.9 (report §5.6) | "
          f"{np.nanmean([C[c]['far'][ap_name][0] for c in seen]):.1f} | {np.nanmean([C[c]['far']['stac'][0] for c in seen]):.1f} |", ""]
    # frontier
    FR = {(r["setting"], r["protocol"]): r for r in fr}
    frows = []
    L += ["## Decision value by the frontier definition (DR-M5) on the partitions", "",
          "gate + timer + levels_v2 evidence alarm − reference; per partition parameters chosen on its validation split (levels_v2: "
          "cross-fitted validation scores), evaluated on its test split, the three partitions' counts summed; primary = mean "
          "difference over realised loss 3–12 %; [task 95 %]. v1 = gate + timer + stack_shrunk evidence (results/method/frontier_table1.csv).", "",
          "| protocol | reference | Δ mean 3–12 % | Δ at 5 % | Δ at 10 % | v1 Δ mean 3–12 % | per cell |", "|---|---|---|---|---|---|---|"]
    f3 = lambda x: f"{x[0]:+.1f} [{x[1]:+.1f}, {x[2]:+.1f}]"  # noqa: E731
    for prot in ("seen", "unseen"):
        cs = [c for c in FR if c[1] == prot]
        if not cs:
            continue
        for ref in ("gate+timer+ActProbe", "gate+timer+STAC"):
            d = FL.diffs(FR, f"gate+timer+{VARIANT}", ref, cs)
            S[("frontier", prot, ref)] = d
            per = []
            for c in cs:
                dc = FL.diffs(FR, f"gate+timer+{VARIANT}", ref, [c])["mean3_12"]
                per.append(f"{D.SHORT[c[0]]} {dc[0]:+.1f}")
                frows.append(dict(protocol=prot, setting=c[0], rule=f"gate+timer+{VARIANT}", reference=ref, d_mean3_12=dc[0], lo=dc[1], hi=dc[2]))
            frows.append(dict(protocol=prot, setting="MEAN", rule=f"gate+timer+{VARIANT}", reference=ref, d_mean3_12=d["mean3_12"][0],
                              lo=d["mean3_12"][1], hi=d["mean3_12"][2], d_at5=d["at5"][0], d_at10=d["at10"][0]))
            r1 = v1f.get((prot, "MEAN", "gate+timer+stack evidence", ref))
            L.append(f"| {prot} | {ref} | {f3(d['mean3_12'])} | {f3(d['at5'])} | {f3(d['at10'])} | "
                     f"{(f3((fnum(r1['d_mean3_12']), fnum(r1['lo']), fnum(r1['hi'])))) if r1 else 'n/a'} | {'; '.join(per)} |")
    L += ["", "Old definition (budget 10 %, plain selection; point estimates from the frontier points, no interval): seen-cell mean saved (realised loss)", "",
          "| rule | seen mean | unseen mean |", "|---|---|---|"]
    for n in ("gate+timer", "gate+timer+ActProbe", "gate+timer+STAC", f"gate+timer+{VARIANT}"):
        cs_ = []
        for prot in ("seen", "unseen"):
            xs = [FR[c]["points"][n] for c in FR if c[1] == prot]
            cs_.append(f"{np.mean([x['saved'][9] for x in xs]):.1f} ({np.mean([x['loss'][9] for x in xs]):.1f})" if xs else "n/a")
        L.append(f"| {n} | " + " | ".join(cs_) + " |")
    L += ["", "Coverage (largest realised loss of each frontier, %): " + "; ".join(
        f"{T1.short(b, 'allseen' if p == 'seen' else 'unseen')}: " + ", ".join(f"{n.replace('gate+timer+', '')} {FR[(b, p)]['points'][n]['coverage']:.1f}" for n in FR[(b, p)]["points"])
        for (b, p) in FR), ""]
    # DR-M1 / Q44
    pc = [S[(c, 0, "ap")][0] for c in cells]
    i_, ii_, st_ = S[("mean", 0, "ap")], S[("mean", 2, "ap")], S[("mean", 2, "stac")]
    fr_s = S.get(("frontier", "seen", "gate+timer+ActProbe"))
    L += ["## DR-M1 read literally on the Table-1 protocol", "",
          f"(i) paper metric (composed), mean of the nine cells − retrained ActProbe: {i_[0]:+.1f} [tasks {i_[1]:+.1f}, {i_[2]:+.1f}]; worst cell "
          f"{min(pc):+.1f} → {'MET' if (i_[1] > 0 and min(pc) >= -1.0) else 'NOT met'}",
          f"(ii) same-task q .25, mean of the nine cells − retrained ActProbe: {ii_[0]:+.1f} [tasks {ii_[1]:+.1f}, {ii_[2]:+.1f}]; − STAC-Single "
          f"{st_[0]:+.1f} [tasks {st_[1]:+.1f}, {st_[2]:+.1f}] → {'MET' if (ii_[1] > 0 and st_[0] >= 0) else 'NOT met'}",
          (f"(iii) decision value vs gate + timer + ActProbe, frontier, mean of the five seen cells: {f3(fr_s['mean3_12'])} → "
           f"{'MET' if fr_s['mean3_12'][1] > 0 else 'NOT met'}" if fr_s else "(iii) n/a"), "",
          "## Q44 (d), (e) laid out as numbers (the lead writes the verdict)", "",
          f"(d) pooled (paper metric, composed), mean of nine − retrained ActProbe: {i_[0]:+.1f} [tasks {i_[1]:+.1f}, {i_[2]:+.1f}] "
          f"(registered +2.5 to +5, interval excluding 0; v1 +1.9 [-1.0, +5.0]); − published: {S[('mean', 0, 'pub')][0]:+.1f} on the mean, ahead in "
          f"{S[('mean', 0, 'pub')][1]} of {len(cells)} cells (registered +1.5 to +4 and >= 6 of 9)",
          f"(e) same-task q .25, mean of nine − retrained ActProbe: {ii_[0]:+.1f} [tasks {ii_[1]:+.1f}, {ii_[2]:+.1f}] (registered +2 to +6)", "",
          "## Per-cell wins / losses of levels_v2 ('*' = task interval excludes 0; published: point only)", "",
          "| cell | paper vs retrained | paper vs published | same-task vs retrained | same-task vs STAC | paper vs STAC |", "|---|---|---|---|---|---|"]
    for c in cells:
        w = lambda x: f"{'win' if x[0] > 0 else ('loss' if x[0] < 0 else 'tie')} {x[0]:+.1f}{'*' if (x[1] > 0 or x[2] < 0) else ''}"  # noqa: E731
        dp = C[c]["values"][VARIANT]["mean"][0] - pub[c]
        L.append(f"| {T1.short(*c)} | {w(S[(c, 0, 'ap')])} | {'win' if dp > 0 else ('loss' if dp < 0 else 'tie')} {dp:+.1f} | {w(S[(c, 2, 'ap')])} | "
                 f"{w(S[(c, 2, 'stac')])} | {w(S[(c, 0, 'stac')])} |")
    L.append("")
    (out / "m1_eval_table1.md").write_text("\n".join(L) + "\n")
    for fn, rr in (("cells.csv", rows), ("means.csv", mrows), ("frontier.csv", frows)):
        cols = []
        for x in rr:
            cols += [k for k in x if k not in cols]
        with (out / fn).open("w", newline="") as f:
            w_ = csv.DictWriter(f, fieldnames=cols)
            w_.writeheader()
            w_.writerows(rr)
    pts = [dict(protocol=p, setting=b, rule=n, budget=B, loss=pp["loss"][j], saved=pp["saved"][j])
           for (b, p), r in FR.items() for n, pp in r["points"].items() for j, B in enumerate(FL.BUDGETS)]
    with (out / "frontier_points.csv").open("w", newline="") as f:
        w_ = csv.DictWriter(f, fieldnames=list(pts[0]))
        w_.writeheader()
        w_.writerows(pts)
    with open(out / "summary.pkl", "wb") as f:
        pickle.dump(S, f, protocol=4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--procs", type=int, default=5)
    ap.add_argument("--selftest-dev", action="store_true")
    ap.add_argument("--summarise-only", action="store_true")
    ap.add_argument("--settings", nargs="+", default=D1.SETTINGS)
    ap.add_argument("--run-token", default=None)
    ap.add_argument("--dry-run-guard", action="store_true")
    a = ap.parse_args()
    a.procs = min(a.procs, 5)
    global OUT
    if a.dry_run_guard:
        try:
            h = guard(ME.git("rev-parse", "--short", "HEAD").stdout.strip())
            print(f"DRY RUN: guard passes (HEAD {h}, variant {VARIANT}; J1 complete); nothing fitted, nothing scored")
        except SystemExit as ex:
            print(f"DRY RUN: guard refuses: {ex}")
        return
    if a.selftest_dev:
        install_selftest()
        head, tag, OUT = "selftest", "selftest", RUN / "scratch/m1/eval_table1_selftest"
    elif a.summarise_only:
        head = json.loads((OUT / "run_info.json").read_text())["head"]
        tag = f"t1_{head}"
    else:
        head = guard(a.run_token)
        tag = f"t1_{head}"
    T1.SCORES, T1.VARIANT = SCORES, VARIANT
    OUT.mkdir(parents=True, exist_ok=True)
    cells = [c for c in T1.CELLS if c[0] in a.settings]
    if a.summarise_only:
        with open(OUT / "results.pkl", "rb") as f:
            results = pickle.load(f)
        with open(OUT / "frontier.pkl", "rb") as f:
            fr = pickle.load(f)
        report(results, fr, head, OUT, a.selftest_dev)
        print(f"rewrote {OUT}")
        return
    t0 = time.time()
    if not a.selftest_dev:
        (OUT / "STARTED.json").write_text(json.dumps(dict(head=head, start=t0, variant=VARIANT, config=VR.describe(VARIANT)),
                                                     indent=1, default=str) + "\n")
    jobs = [(tag, b, s, r, sd, a.selftest_dev) for b, s in cells for r in T1.RUNS for sd in T1.SEEDS]
    jobs.sort(key=lambda j: -len(D.cache(j[1])["episodes"]))
    fit_log = []
    with Pool(a.procs) as pool:
        for r in pool.imap_unordered(fit_job, jobs):
            fit_log.append(r)
            print("fit", r, f"{time.time() - t0:.0f}s", flush=True)
    with Pool(a.procs) as pool:
        results = pool.map(T1.cell_job, [(tag, b, s, a.selftest_dev) for b, s in cells])
    with open(OUT / "results.pkl", "wb") as f:
        pickle.dump(results, f, protocol=4)
    (OUT / "fit_log.json").write_text(json.dumps(fit_log, indent=1, default=str) + "\n")
    print(f"cells done {time.time() - t0:.0f}s", flush=True)
    with Pool(a.procs) as pool:
        fr = pool.map(frontier_job, [(tag, b, s, a.selftest_dev) for b, s in cells])
    with open(OUT / "frontier.pkl", "wb") as f:
        pickle.dump(fr, f, protocol=4)
    (OUT / "run_info.json").write_text(json.dumps(dict(head=head, start=t0, end=time.time(), cells=cells), indent=1) + "\n")
    report(results, fr, head, OUT, a.selftest_dev)
    print(f"wrote {OUT} ({time.time() - t0:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
