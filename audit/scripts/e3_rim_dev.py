"""[exp-E3] Rehearsal-informed monitoring (src/method_own/rim.py) on DEVELOPMENT scenes (LIBERO-10, seen-protocol parts
of the DR-E1 protocol; the lock guard refuses every locked episode), and the frozen configuration for the locked
scenes. PRIVILEGED rows (a simulator copy of the scene) are flagged; the scene-geometry row is deployable.

  source env.sh; CUDA_VISIBLE_DEVICES="" nice -n 15 python -B scripts/e3_rim_dev.py --commit HASH

Twin sources (outcome and duration of each rehearsal rollout; no episode file opened):
  exact   other exact replicates of the scene (E set, noise seeds 0-5), m = 1, 2, 4: the m next replicates in cyclic seed
          order after the evaluated one (different noise seeds by construction)
  1 mm / 3 mm   campaign 4, GPU-1 records (every planned key of the level asserted present on GPU 1), noise seed 0
          -> evaluated episodes exclude seed 0
  3 mm, m = 2   campaign 4 + campaign 8 seed 2 (all GPU 1) -> evaluated episodes exclude seeds 0 and 2; scenes that have it
  10 mm   campaign 4 GPU-1 records only: a SUBSET of the scenes (half of the level is being re-run)
  geometry (deployable baseline, no simulator) the pre-execution predictor of Paper B, rebuilt results/pre/main: model
          M6 (inner-CV choice, no test-set selection), training signal b, out-of-fold prediction of the episode's scene
          averaged over the 5 fold seeds (every model that predicted a scene had that scene in its held-out fold)
Evidence: 'stac' = log1p(STAC-Single / q), q = median fit STAC (training-free); 'all_gbt' = the promoted boosted model
(trained on the campaign-1 fit episodes of all four suites; its evidence on fit episodes cross-fitted over the two
halves of the fit part, on evaluated episodes from the model of the whole fit part).
Cross-fitting: model of part j fitted on part 1 - j (scenes never split), applied to part j.
Panel per row (on that row's evaluated episodes): same-task still-running AUROC at q = 0 (prior only, before the
first action), .25, .50; pooled paper metric (q .25); differences to STAC-Single on the same episodes with scene /
task intervals; false-alarm spread (alpha .15, tau from one half's successes, alarms on the other); DR-M5 frontier of
gate + timer + alarm on the composed score against gate + timer + STAC-Single alarm (parameters on one half, evaluated
on the other, inside a part), rehearsal FREE and rehearsal CHARGED.
CHARGED convention: every evaluated attempt is preceded by its m rehearsal rollouts; each costs its own duration in
policy calls of simulator time, counted at the simulator's real-time rate (1 simulated call = 1 call of robot
time) as time NOT saved: saved_charged = (failing time saved - total rehearsal time of all evaluated attempts, failures
and successes) / total failing time; the reference (no rehearsal) is uncharged. The charge is computed inside every
task bootstrap draw. Also reported: the simulator speed-up at which the charged difference is zero (charge / free gain).
Out: results/method_own/rim_dev.tsv / .md / .json (DEVELOPMENT DATA), results/method_own/configs/rim.json (frozen),
cache/e3/rim_frozen/all_gbt.pkl.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import pickle
import sys
import time
from collections import defaultdict
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import e3_screen as SC  # noqa: E402
from method_own import featx as FX  # noqa: E402
from method_own import frontier as FR  # noqa: E402
from method_own import metrics as MO  # noqa: E402
from method_own import repset as RS  # noqa: E402
from method_own import rim as RM  # noqa: E402
from method_own import variants as VR  # noqa: E402

NOM = RUN / "data/smolvla_nominal"
OUTD = RUN / "results/method_own"


# --------------------------------------------------------------------------------------------- twin data
def twin_records():
    plan = [json.loads(l) for l in open(NOM / "campaign4/plan.jsonl") if l.strip()]
    planned = defaultdict(set)
    for p in plan:
        planned[float(p["perturb_mm"])].add(p["key"])
    c4 = defaultdict(dict)
    got = defaultdict(set)
    for line in open(NOM / "campaign4/episodes.jsonl"):
        if not line.strip():
            continue
        r = json.loads(line)
        if str(r.get("gpu")) != "1":
            continue
        assert not r.get("error") and r["success"] is not None and int(r["seed"]) == 0
        lv = float(r["perturb_mm"])
        c4[lv][(r["task"], int(r["init"]))] = (int(not r["success"]), int(r["n_calls"]))
        got[lv].add(r["key"])
    for lv in (1.0, 3.0):
        assert planned[lv] == got[lv], f"{lv} mm: not every planned key has a GPU-1 record"
    c8 = {}
    for line in open(NOM / "campaign8/episodes.jsonl"):
        if not line.strip():
            continue
        r = json.loads(line)
        assert str(r.get("gpu")) == "1" and not r.get("error") and r["success"] is not None
        assert float(r["perturb_mm"]) == 3.0 and r.get("dxdy_equal_c4") is True
        c8[(r["task"], int(r["init"]), int(r["seed"]))] = (int(not r["success"]), int(r["n_calls"]))
    return c4, c8, {lv: len(v) for lv, v in got.items()}


def pre_prior():
    """Paper B pre-execution predictor (rebuilt results/pre, model M6, signal b): {episode key: mean OOF prediction}."""
    marker = (RUN / "results/pre/REBUILT_FROM_VALID.txt").read_text()
    assert "mode: real" in marker and "partial" not in marker.lower(), "results/pre not rebuilt from valid data"
    acc = defaultdict(list)
    for s in range(5):
        z = np.load(RUN / f"results/pre/main/preds_seed{s}.npz", allow_pickle=False)
        for k, p in zip(z["keys"], z["pred__b__M6"]):
            acc[str(k)].append(float(p))
    return {k: float(np.mean(v)) for k, v in acc.items()}, marker.splitlines()[1]


def sources(eps, inE, c4, c8, pre):
    """{row source: (evaluated uids, rehearsal {uid: (k, m)} or {uid: p}, durations {uid: total rehearsal calls},
    privileged, label)}."""
    L10 = [u for u, e in eps.items() if e["suite"] == "libero_10" and inE.get(u)]
    by = defaultdict(list)
    for u in L10:
        by[eps[u]["scene"]].append(u)
    for g in by:
        by[g].sort(key=lambda u: eps[u]["seed"])
    key = lambda u: (eps[u]["task"], int(eps[u]["init"]))  # noqa: E731
    out = {}
    for m in (1, 2, 4):
        U, R, D = [], {}, {}
        for u in L10:
            oth = [x for x in by[eps[u]["scene"]] if x != u]
            s = eps[u]["seed"]
            cyc = [x for x in oth if eps[x]["seed"] > s] + [x for x in oth if eps[x]["seed"] < s]
            if len(cyc) < m:
                continue
            use = cyc[:m]
            U.append(u)
            R[u] = (sum(eps[x]["label"] for x in use), m)
            D[u] = sum(eps[x]["n_calls"] for x in use)
        out[f"exact_m{m}"] = (U, R, D, True, f"exact twin, m = {m}")
    for lv, nm in ((1.0, "disp_1mm"), (3.0, "disp_3mm"), (10.0, "disp_10mm_subset")):
        U, R, D = [], {}, {}
        for u in L10:
            if eps[u]["seed"] == 0 or key(u) not in c4.get(lv, {}):
                continue
            f, n = c4[lv][key(u)]
            U.append(u)
            R[u], D[u] = (f, 1), n
        out[nm] = (U, R, D, True, f"{lv:g} mm twin, m = 1" + (" (GPU-1 SUBSET of scenes)" if lv == 10.0 else ""))
    U, R, D = [], {}, {}
    for u in L10:
        k8 = (*key(u), 2)
        if eps[u]["seed"] in (0, 2) or key(u) not in c4[3.0] or k8 not in c8:
            continue
        (f1, n1), (f2, n2) = c4[3.0][key(u)], c8[k8]
        U.append(u)
        R[u], D[u] = (f1 + f2, 2), n1 + n2
    out["disp_3mm_m2"] = (U, R, D, True, "3 mm twin, m = 2 (campaign 4 + campaign 8 seed 2)")
    U = [u for u in L10 if eps[u]["seed"] not in (0, 2) and u in out["disp_3mm_m2"][1]]
    out["disp_3mm_m1_on_m2set"] = (U, {u: out["disp_3mm"][1][u] for u in U}, {u: out["disp_3mm"][2][u] for u in U}, True,
                                   "3 mm twin, m = 1, on the m = 2 episode set")
    if pre is not None:
        U = [u for u in L10 if u in pre]
        out["geometry_pre"] = (U, {u: pre[u] for u in U}, {u: 0 for u in U}, False,
                               "scene-geometry predictor of Paper B (M6, signal b, out of fold), no simulator")
    return out


# --------------------------------------------------------------------------------------------- evidence
def evidences(rows, eps, inE):
    """{'stac': {part: (fit evid, eval evid)}, 'all_gbt': ...}; plus frozen all_gbt (all dev c1)."""
    out = {"stac": {}, "all_gbt": {}}
    L10 = [u for u, e in eps.items() if e["suite"] == "libero_10" and inE.get(u)]
    c1 = [u for u, e in eps.items() if e["campaign"] == 1]
    for j in (0, 1):
        fit_ids = [u for u in L10 if rows[u]["part_seen"] != j]
        ev_ids = [u for u in L10 if rows[u]["part_seen"] == j]
        allv = np.concatenate([FX.stac(eps[u]) for u in fit_ids])
        q = float(np.median(allv)) or 1.0
        f = lambda u: np.log1p(FX.stac(eps[u]) / q)  # noqa: E731
        out["stac"][j] = ({u: f(u) for u in fit_ids}, {u: f(u) for u in ev_ids}, q)
        # all_gbt: fit part = c1 of all suites with part != j; halves of it for the cross-fitted fit evidence
        fp = [u for u in c1 if rows[u]["part_seen"] != j]
        fe = {}
        for h in (0, 1):
            v = VR.make("all_gbt")
            ctx = SC.Ctx("seen", 10 + 2 * j + h, None)
            v.fit([eps[u] for u in fp if rows[u]["half_seen"] != h], ctx)
            tg = [u for u in fit_ids if rows[u]["half_seen"] == h]
            for u, s in zip(tg, v.score([SC.strip(eps[u]) for u in tg], ctx)):
                fe[u] = np.asarray(s, float)
        v = VR.make("all_gbt")
        ctx = SC.Ctx("seen", j, None)
        v.fit([eps[u] for u in fp], ctx)
        ee = {u: np.asarray(s, float) for u, s in zip(ev_ids, v.score([SC.strip(eps[u]) for u in ev_ids], ctx))}
        out["all_gbt"][j] = (fe, ee, None)
    # frozen all_gbt: all development campaign-1 episodes of the four suites
    v = VR.make("all_gbt")
    ctx = SC.Ctx("seen", 99, None)
    v.fit([eps[u] for u in c1], ctx)
    frozen_fit_ev = {}
    for j in (0, 1):
        frozen_fit_ev.update(out["all_gbt"][j][1])      # out-of-part evidence of every L10 dev episode
    stac_q_all = float(np.median(np.concatenate([FX.stac(eps[u]) for u in L10]))) or 1.0
    return out, v, frozen_fit_ev, stac_q_all


# --------------------------------------------------------------------------------------------- panel
def row_panel(name, U, R, D, evid, rows, eps, seed):
    parts = [[u for u in U if rows[u]["part_seen"] == j] for j in (0, 1)]
    comp, prior, cfgs = {}, {}, {}
    for j in (0, 1):
        fit = [eps[u] for u in parts[1 - j]]
        # evid[j] = (evidence of the episodes OUTSIDE part j = the fit episodes of part j's model, cross-fitted for a
        #           learned monitor; evidence of part j's episodes from the model of the whole fit part)
        fit_ev = {u: evid[j][0][u] for u in parts[1 - j]}
        m = RM.RIM().fit(fit, R, fit_ev)
        cfgs[j] = m.config()
        for u in parts[j]:
            comp[u] = m.score(eps[u], R, evid[j][1][u])
            prior[u] = m.prior_only(eps[u], R)
    ref = {u: FX.stac(eps[u]) for u in U}
    scene_task = {eps[u]["scene"]: eps[u]["task"] for u in U}
    bt = MO.Boot(scene_task)
    res = dict(n_eps=len(U), n_fail=int(sum(eps[u]["label"] for u in U)), n_scenes=len(scene_task),
               n_tasks=len(set(scene_task.values())), fits={str(k): v for k, v in cfgs.items()})
    for tag, S, q in (("run0", prior, 0.0), ("run25", comp, 0.25), ("run50", comp, 0.50)):
        bl_v, (up, pp) = MO.pair_sums([([S[u] for u in p], [eps[u] for u in p]) for p in parts], max(q, 1e-9))
        bl_r, _ = MO.pair_sums([([ref[u] for u in p], [eps[u] for u in p]) for p in parts], max(q, 1e-9))
        sv, sr = MO.stat(bl_v, "all", bt), MO.stat(bl_r, "all", bt)
        res[tag] = sv["value"]
        res[f"{tag}_pairs"] = sv["pairs"]
        res[f"stac_{tag}"] = sr["value"]
        res[f"d_{tag}"] = sv["value"] - sr["value"]
        res[f"d_{tag}_scene"] = MO.interval(sv["boot_scene"] - sr["boot_scene"])
        res[f"d_{tag}_task"] = MO.interval(sv["boot_task"] - sr["boot_task"])
    _, (up, pp) = MO.pair_sums([([comp[u] for u in p], [eps[u] for u in p]) for p in parts], 0.25)
    _, (ur, pr) = MO.pair_sums([([ref[u] for u in p], [eps[u] for u in p]) for p in parts], 0.25)
    res["paper"], res["stac_paper"] = 100 * up / pp, 100 * ur / pr
    halves = [([u for u in p if rows[u]["half_seen"] == 0], [u for u in p if rows[u]["half_seen"] == 1]) for p in parts]
    hp = []
    for A, B in halves:
        a_ = ([comp[u] for u in A], [eps[u] for u in A])
        b_ = ([comp[u] for u in B], [eps[u] for u in B])
        hp += [(a_, b_), (b_, a_)]
    al = MO.alarms(hp)
    res["far_sd"], res["far_max"] = al["far_sd"], al["far_max"]
    rec = SC.rec_of(eps, U)
    fc = FR.cell("seen", halves, rec, comp, ref, True, seed)
    free = FR.summary(fc["Cv"], fc["Cr"])
    tasks = sorted({rec[i]["task_id"] for i in U})
    W = FR.draws_matrix(len(tasks), seed)       # the same draws as FR.cell (same seed, same task list)
    Rt = np.array([sum(D[u] for u in U if eps[u]["task"] == t) for t in tasks], float)
    Ft = np.array([sum(eps[u]["n_calls"] for u in U if eps[u]["task"] == t and eps[u]["label"] == 1) for t in tasks], float)
    charge = 100 * (W @ Rt) / (W @ Ft)
    ch = FR.summary(fc["Cv"] - charge[:, None], fc["Cr"])
    res["fr_free"], res["fr_charged"] = free, ch
    res["charge_points"] = float(charge[0])
    res["breakeven_speedup"] = float(charge[0] / free["primary"]) if free["primary"] > 0 and charge[0] > 0 else None
    res["rehearsal_calls_per_attempt"] = float(np.mean([D[u] for u in U]))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", default="none")
    a = ap.parse_args()
    t0 = time.time()
    c4, c8, n_lv = twin_records()
    try:
        pre, pre_marker = pre_prior()
        pre_note = f"built from results/pre/main (M6, signal b; {pre_marker})"
    except Exception as ex:  # noqa: BLE001
        pre, pre_note = None, f"NOT built: {ex}"
    lock, devd, rows, eps = SC.load_dev(RUN / "cache/e3/protocol", SC.SUITES)
    assert devd["info"]["n_keys_present"] == devd["info"]["planned"]
    inE, _ = RS.in_E([e for e in eps.values() if e["suite"] == "libero_10"])
    src = sources(eps, inE, c4, c8, pre)
    ev, gbt_frozen, frozen_fit_ev, stac_q_all = evidences(rows, eps, inE)
    print(f"evidence ready ({time.time() - t0:.0f} s)", flush=True)
    res = {}
    for i, (sname, (U, R, D, priv, label)) in enumerate(src.items()):
        for evn in ("stac", "all_gbt"):
            name = f"rim_{sname}_{evn}"
            res[name] = dict(source=sname, evidence=evn, privileged=priv, label=label,
                             **row_panel(name, U, R, D, ev[evn], rows, eps, MO.BOOT_SEED + 700 + i))
            r = res[name]
            print(f"{name}: n={r['n_eps']} run0 {r['run0']:.1f} run25 {r['run25']:.1f} (d {r['d_run25']:+.1f}) "
                  f"free {r['fr_free']['primary']:+.1f} charged {r['fr_charged']['primary']:+.1f}", flush=True)
    # frozen configuration: fitted on ALL development episodes of each row's source (both parts)
    fz = {}
    for sname, (U, R, D, priv, label) in src.items():
        for evn in ("stac", "all_gbt"):
            if evn == "stac":
                evid = {u: np.log1p(FX.stac(eps[u]) / stac_q_all) for u in U}
            else:
                evid = {u: frozen_fit_ev[u] for u in U}
            m = RM.RIM().fit([eps[u] for u in U], R, evid)
            fz[f"rim_{sname}_{evn}"] = dict(source=sname, evidence=evn, privileged=priv, label=label, **m.config(),
                                            stac_q=stac_q_all if evn == "stac" else None, m=(list(R.values())[0][1]
                                                                                             if isinstance(list(R.values())[0], tuple) else None))
    pk = RUN / "cache/e3/rim_frozen/all_gbt.pkl"
    pk.parent.mkdir(parents=True, exist_ok=True)
    with open(pk, "wb") as fh:
        pickle.dump(gbt_frozen, fh)
    prim = {}
    for err in ("exact_m1", "disp_1mm", "disp_3mm", "disp_3mm_m2", "disp_10mm_subset"):
        cands = [f"rim_{err}_stac", f"rim_{err}_all_gbt"]
        prim[err] = dict(same_task=max(cands, key=lambda n: res[n]["run25"]),
                         decision=max(cands, key=lambda n: res[n]["fr_free"]["primary"]))
    cfg = dict(frozen=time.strftime("%Y-%m-%d %H:%M"), commit_before=a.commit, method="src/method_own/rim.py",
               fitted_on="all development episodes (LIBERO-10, E set, both seen parts) of each row's evaluated set; "
                         "all_gbt frozen = trained on every development campaign-1 episode of the four suites; its fit "
                         "evidence for the composition = out-of-part (cross-fitted) scores",
               all_gbt_pickle=str(pk.relative_to(RUN)), all_gbt_md5=hashlib.md5(pk.read_bytes()).hexdigest(),
               primary_by_dev=prim, rows=fz, kappas=list(RM.KAPPAS), twin_records=n_lv,
               charged_convention="each rehearsal rollout costs its own duration (policy calls) at simulator real time, "
                                  "counted as time not saved over all evaluated attempts")
    (OUTD / "configs").mkdir(parents=True, exist_ok=True)
    (OUTD / "configs/rim.json").write_text(json.dumps(cfg, indent=1, default=float) + "\n")
    out = dict(meta=dict(commit=a.commit, date=time.strftime("%Y-%m-%d %H:%M"), pre=pre_note, twin_records=n_lv,
                         seconds=round(time.time() - t0, 1)), rows=res)
    (OUTD / "rim_dev.json").write_text(json.dumps(out, indent=1, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x)))
    write(out)


def F(x, s=True):
    return "–" if x is None or (isinstance(x, float) and not math.isfinite(x)) else (f"{x:+.1f}" if s else f"{x:.1f}")


def CI(c):
    return f"[{c[0]:+.1f}, {c[1]:+.1f}]"


def write(out):
    m = out["meta"]
    L = ["DEVELOPMENT DATA — LIBERO-10 development scenes of the DR-E1 protocol (locked scenes never read)", "",
         f"# Rehearsal-informed monitoring on development scenes ([exp-E3], scripts/e3_rim_dev.py; commit {m['commit']}, {m['date']})", "",
         "Rows marked P are PRIVILEGED (need a simulator copy of the scene); the geometry row is deployable. d = difference to "
         "STAC-Single on the same episodes, [scene] [task] bootstrap intervals. run0 = prior only, before the first action "
         f"(every monitor is at 50 there). Scene-geometry baseline: {m['pre']}.", "",
         "| row | P | episodes (fail) / scenes | run0 | run25 | d run25 [scene] [task] | run50 | d run50 | paper (STAC) | far sd | "
         "frontier free d 3-12 % [task] | free at 10 % | charged d 3-12 % [task] | charge (points) | break-even sim speed-up |",
         "|" + "---|" * 15]
    tsv = []
    for name, r in out["rows"].items():
        ff, fc = r["fr_free"], r["fr_charged"]
        L.append(f"| {name} | {'P' if r['privileged'] else ''} | {r['n_eps']} ({r['n_fail']}) / {r['n_scenes']} | {F(r['run0'], False)} | "
                 f"{F(r['run25'], False)} | {F(r['d_run25'])} {CI(r['d_run25_scene'])} {CI(r['d_run25_task'])} | {F(r['run50'], False)} | "
                 f"{F(r['d_run50'])} | {F(r['paper'], False)} ({F(r['stac_paper'], False)}) | {F(r['far_sd'], False)} | "
                 f"{F(ff['primary'])} {CI(ff['primary_ci'])} | {F(ff['at10'])} | {F(fc['primary'])} {CI(fc['primary_ci'])} | "
                 f"{r['charge_points']:.0f} | {('%.1fx' % r['breakeven_speedup']) if r['breakeven_speedup'] else '–'} |")
        tsv.append(dict(row=name, source=r["source"], evidence=r["evidence"], privileged=int(r["privileged"]), commit=m["commit"],
                        n_eps=r["n_eps"], n_fail=r["n_fail"], n_scenes=r["n_scenes"], run0=r["run0"], run25=r["run25"],
                        d_run25=r["d_run25"], d_run25_scene_lo=r["d_run25_scene"][0], d_run25_scene_hi=r["d_run25_scene"][1],
                        d_run25_task_lo=r["d_run25_task"][0], d_run25_task_hi=r["d_run25_task"][1], run50=r["run50"],
                        d_run50=r["d_run50"], paper=r["paper"], stac_paper=r["stac_paper"], far_sd=r["far_sd"],
                        fr_free=ff["primary"], fr_free_lo=ff["primary_ci"][0], fr_free_hi=ff["primary_ci"][1], fr_free_at10=ff["at10"],
                        fr_charged=fc["primary"], fr_charged_lo=fc["primary_ci"][0], fr_charged_hi=fc["primary_ci"][1],
                        charge_points=r["charge_points"], breakeven_speedup=r["breakeven_speedup"],
                        rehearsal_calls_per_attempt=r["rehearsal_calls_per_attempt"]))
    L += ["", "Frontier: gate + timer + alarm on the composed score vs gate + timer + STAC-Single alarm (DR-M5; parameters on one "
          "half of a part, evaluated on the other). CHARGED: every evaluated attempt is preceded by its m rehearsals; each costs "
          "its own duration in policy calls at simulator real time, counted as failing time not saved (total rehearsal time of "
          "all attempts / total failing time, per bootstrap draw); 'charge' = that subtraction in points; break-even = the "
          "simulator speed-up at which the charged gain is zero.", "",
          "## Fitted shrinkage and weights (per part: the model of part j is fitted on part 1 - j)", "",
          "| row | kappa part 0 / 1 | a part 0 / 1 | b part 0 / 1 |", "|---|---|---|---|"]
    for name, r in out["rows"].items():
        f0, f1 = r["fits"]["0"], r["fits"]["1"]
        L.append(f"| {name} | {f0['kappa']} / {f1['kappa']} | {f0['a']:.3f} / {f1['a']:.3f} | {f0['b']:.3f} / {f1['b']:.3f} |")
    L += ["", f"({m['seconds']} s)"]
    (OUTD / "rim_dev.md").write_text("\n".join(L) + "\n")
    with open(OUTD / "rim_dev.tsv", "w", newline="") as fh:
        fh.write("DEVELOPMENT DATA\n")
        w = csv.DictWriter(fh, fieldnames=list(tsv[0]), delimiter="\t")
        w.writeheader()
        w.writerows(tsv)
    print("\n".join(L))


if __name__ == "__main__":
    main()
