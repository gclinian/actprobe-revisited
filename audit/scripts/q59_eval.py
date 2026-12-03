"""[exp-P2F] Q59 (predictions.tsv, registered at 13abd13): ActProbe vs STAC-Single on unseen LIBERO-10 tasks for pi0
(campaign3b_valid) and the SmolVLA LIBERO-10 anchor (campaign1_valid), protocols R', C', T' (scripts/q59_folds.py).

  source env.sh; export CUDA_VISIBLE_DEVICES=""
  nice -n 15 python -B scripts/q59_eval.py start --token <HEAD>     RUN_STARTED.json (before the first fit)
  (fits: scripts/q59_run_actprobe.sh -> scripts/q59_actprobe_train.py, 45 per policy)
  nice -n 15 python -B scripts/q59_eval.py evaluate                 both policies, all protocols, one run

Fixed before any fit (also in the report):
  rows       ActProbe 'full' three-seed ensemble (mean per-call score of seeds 0-2); STAC-Single = cumsum of the per-call
             chunk-overlap error (pi0: 5 executed steps per call, 45-step overlap, <= 100 calls, store cache/q59/pi0;
             SmolVLA: the harness store cache/e3, 10 steps, 40-step overlap, <= 50 calls), via variants.StacSingle;
             timer alone ('gate_timer' with the gate off).
  decision   src/method_own decision.py / frontier.py through scripts/e3_eval.frontier_cell (unchanged): unseen
             protocol = gate grid {off}, pooled timer from the success lengths of the TRAINING part, detector
             threshold tau = split-conformal on the whole-episode maxima of the VALIDATION successes (leave-one-out),
             rule parameters chosen on validation at each budget 1-15 %, evaluated on test; frontier = mean over
             realised loss 3-12 %, at 5 %, at 10 %.
  bootstrap  task-level (10 tasks) and scene-level draws of metrics.Boot, 2,000 draws, seed BOOT_SEED + 7 + 0 + 50
             (= the round-7 seed of the LIBERO-10 unseen cell), parameters re-chosen in every draw.
  alarms     false-alarm target 15 % (alpha .15): tau = split-conformal on the q = .25 window maxima of the validation
             successes; realised rate on the test successes (metrics.alarms; per-task sd over tasks with >= 5 test
             successes); per fold the same with that fold's validation / test parts.
  AUROC      same-task still-running AUROC at q = .25 and .50 (e3_eval.panel; probes tie-snapped as there); intervals
             task-level (metrics.Boot, default seed) on the five test folds together.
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
from method_own import metrics as MO  # noqa: E402
from method_own import store as ST  # noqa: E402
from method_own import q59_store as QS  # noqa: E402
from method_own import variants as VR  # noqa: E402

E.VIEWS = ["all"]
OUT = RUN / "results/method_own/q59"
FOLDS = [f"unseen_{k}" for k in range(5)]
SEEDS = [0, 1, 2]
GRID = FR.GRID
I5, I10 = int(np.argmin(np.abs(GRID - 5.0))), int(np.argmin(np.abs(GRID - 10.0)))


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "run.log", "a") as fh:
        fh.write(line + "\n")


def head():
    return subprocess.run(["git", "-C", str(RUN), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def load_eps(policy):
    if policy == "pi0":
        idx, _ = QS.index()
        eps = {r["uid"]: QS.episode(r["uid"]) for r in idx}
    else:
        ST.set_lock([], name="none (q59 anchor)")
        idx, _ = ST.index()
        eps = {r["uid"]: ST.episode(r["uid"]) for r in idx if r["suite"] == "libero_10" and r["campaign"] == 1}
    assert all(e["gpu"] == "1" and e["suite"] == "libero_10" for e in eps.values())
    return eps


def folds_of(policy, P):
    return {f: json.loads((OUT / "folds" / policy / P / f"{f}.json").read_text()) for f in FOLDS}


def stac_rows(folds, eps_all):
    v = VR.make("stac_single")
    out = {}
    for f in folds:
        ids = folds[f]["val"] + folds[f]["test"]
        out[f] = {i: np.asarray(s, float) for i, s in zip(ids, v.score([eps_all[i] for i in ids], None))}
    return out


def actprobe_rows(policy, P, folds):
    out, epochs = {}, {}
    for f in FOLDS:
        per_seed = []
        for s in SEEDS:
            d = OUT / "runs" / policy / P / f / "full" / f"seed{s}"
            res = json.loads((d / "result.json").read_text())
            assert res["device"] == "cpu" and res["policy"] == policy and res["protocol"] == P and res["fold"] == f
            epochs[f"{f}/seed{s}"] = dict(selected_epoch=res["selected_epoch"], epochs_run=res["epochs_run"],
                                          train_seconds=round(res["train_seconds"], 1))
            m = {}
            for pre in ("", "val_"):
                eps = json.loads((d / f"{pre}episodes.json").read_text())
                z = np.load(d / f"{pre}scores.npz")
                m.update({e["audit_id"]: np.asarray(z[f"episode_{j}"], float) for j, e in enumerate(eps)})
            per_seed.append(m)
        ids = folds[f]["val"] + folds[f]["test"]
        assert all(set(ids) <= set(m) for m in per_seed), (policy, P, f)
        out[f] = {i: np.mean([m[i] for m in per_seed], 0) for i in ids}
    return out, epochs


def _fr_worker(args):
    return E.frontier_cell(*args)


def evaluate_cell(rows, folds, eps_all, prot="unseen", suite="libero_10", si=0, nproc=1):
    """Panel cell (suite) and frontier cell of the given rows; frontier curves kept for paired quantities."""
    E._G.update(fr_rows=rows, folds=folds, eps_all=eps_all, locked=set(),
                rec={i: dict(task_id=e["task"], label=int(e["label"]), length=int(e["n_calls"]))
                     for i, e in eps_all.items() if e["campaign"] == 1})
    P, _ = E.panel(rows, folds, eps_all, set(), False, {}, rep_rows={}, log=lambda m: None)
    _, _, curves = E.frontier_cell(prot, suite, si, "_4")
    fr = {}
    for (row, view, bt), (C, pts) in curves.items():
        d = fr.setdefault(row, {})
        d[f"finite_draws_{bt}"] = int(np.isfinite(C[1:]).all(1).sum())
        if bt == "task":
            d["level"] = float(C[0].mean())
            d["points"] = pts
        for rn in E.FR_REFS:
            if rn != row and (rn, view, bt) in curves:
                sm = FR.summary(C, curves[(rn, view, bt)][0])
                dd = d.setdefault(f"vs_{rn}", {})
                for k in ("primary", "at5", "at10"):
                    dd[k] = sm[k]
                    dd[f"{k}_{bt}_ci"] = sm[f"{k}_ci"]
    panel = {r: P[r][prot]["all"][suite] for r in P}
    perfold = {}
    for r, S in rows.items():
        perfold[r] = {}
        for f in folds:
            val, te = folds[f]["val"], folds[f]["test"]
            perfold[r][f] = MO.alarms([(([S[f][i] for i in val], [eps_all[i] for i in val]),
                                        ([S[f][i] for i in te], [eps_all[i] for i in te]))])
    return dict(panel=panel, frontier=fr, far_per_fold=perfold), {k: v[0] for k, v in curves.items()}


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


def summ(v):
    x = v[1:][np.isfinite(v[1:])]
    return dict(point=float(v[0]), ci=[float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))] if len(x) else None)


def evaluate(nproc):
    assert (OUT / "RUN_STARTED.json").exists()
    assert not (RUN / "results/method_own/q59_second_policy.json").exists(), "evaluated once already"
    res, curves_all, epochs = {}, {}, {}
    for policy in ("pi0", "smolvla"):
        eps_all = load_eps(policy)
        log(f"{policy}: {len(eps_all)} episodes loaded (all gpu 1)")
        for P in ("R", "C", "T"):
            folds = folds_of(policy, P)
            ap, epochs[f"{policy}/{P}"] = actprobe_rows(policy, P, folds)
            rows = {"actprobe": ap, "stac_single": stac_rows(folds, eps_all)}
            (OUT / "scores").mkdir(parents=True, exist_ok=True)
            for row, S in rows.items():
                assert all(np.isfinite(S[f][i]).all() and len(S[f][i]) == eps_all[i]["n_calls"] for f in S for i in S[f])
                E.save_scores(OUT / "scores" / f"{policy}_{P}_{row}.npz", S)
            r, cv = evaluate_cell(rows, folds, eps_all)
            res[f"{policy}/{P}"] = r
            curves_all[f"{policy}/{P}"] = cv
            log(f"{policy} {P}: evaluated")
    # paired T' - C' of ActProbe's level (NOT registered; same task draws checked through identical scene sets)
    paired = {}
    for policy in ("pi0", "smolvla"):
        cC, cT = curves_all[f"{policy}/C"], curves_all[f"{policy}/T"]
        same = True
        for P in ("C", "T"):
            fo = folds_of(policy, P)
            scenes = sorted({f"{i.split('|')[0]}|init{i.split('|init')[1]}" for f in fo for g in ("val", "test") for i in fo[f][g]})
            same = same and (scenes == sorted({f"{i.split('|')[0]}|init{i.split('|init')[1]}" for f in folds_of(policy, 'C')
                                               for g in ("val", "test") for i in folds_of(policy, 'C')[f][g]}))
        paired[policy] = dict(same_scene_sets=same)
        for row in ("actprobe", "stac_single", "gate_timer"):
            d = cT[(row, "all", "task")].mean(1) - cC[(row, "all", "task")].mean(1)
            paired[policy][f"{row}_level_T_minus_C"] = summ(d)
        np.savez_compressed(OUT / f"per_draw_{policy}.npz", **{f"{P}__{row}__{k}": v for P in ("R", "C", "T")
                                                                for row in ("actprobe", "stac_single", "gate_timer")
                                                                for k, v in per_draw(curves_all[f"{policy}/{P}"][(row, "all", "task")]).items()})
    out = dict(meta=dict(token=json.loads((OUT / "RUN_STARTED.json").read_text())["token"], head=head(),
                         date=time.strftime("%Y-%m-%d %H:%M"), actprobe_runs=epochs),
               results=jsonable(res), paired_not_registered=paired)
    out["summary"] = summary(out["results"])
    out["q59"] = parts(out["summary"])
    (RUN / "results/method_own/q59_second_policy.json").write_text(json.dumps(jsonable(out), indent=1) + "\n")
    log("written results/method_own/q59_second_policy.json")


def per_draw(C):
    return {"primary": C.mean(1), "at5": C[:, I5], "at10": C[:, I10]}


def summary(R):
    S = {}
    for key, r in R.items():
        s = {}
        for row in ("actprobe", "stac_single", "gate_timer"):
            fr = r["frontier"][row]
            d = dict(level=fr["level"], loss_at_budget10=fr["points"]["loss"][9], saved_at_budget10=fr["points"]["saved"][9],
                     max_realised_loss=fr["points"].get("coverage"))
            if row != "gate_timer":
                c = r["panel"][row]
                d.update(fpr=c["fpr"], far_sd=c["far_sd"], n_tasks_far=c["n_tasks_far"], tpr=c["tpr"],
                         run25=c["run25"], run25_task_ci=c.get("bt25_ci"), run50=c["run50"], run50_task_ci=c.get("bt50_ci"),
                         paper=c["paper"], far_per_fold={f: r["far_per_fold"][row][f]["fpr"] for f in FOLDS},
                         far_sd_per_fold={f: r["far_per_fold"][row][f]["far_sd"] for f in FOLDS})
            s[row] = d
        v = r["frontier"]["stac_single"]["vs_actprobe"]
        s["stac_minus_actprobe_frontier"] = {k: v[k] for k in v}
        c = r["panel"]["stac_single"]
        s["stac_minus_actprobe_run25"] = dict(value=c.get("d_actprobe_run25"), task_ci=c.get("d_actprobe_run25_task_ci"),
                                              scene_ci=c.get("d_actprobe_run25_scene_ci"))
        s["stac_minus_actprobe_run50"] = dict(value=c.get("d_actprobe_run50"), task_ci=c.get("d_actprobe_run50_task_ci"),
                                              scene_ci=c.get("d_actprobe_run50_scene_ci"))
        S[key] = s
    return S


def parts(S):
    g = lambda k: S[k]  # noqa: E731
    inc0 = lambda ci: ci[0] <= 0 <= ci[1]  # noqa: E731
    out = []
    a1, a2 = g("pi0/R")["actprobe"]["fpr"], g("pi0/R")["stac_single"]["fpr"]
    out.append(dict(part="a", what="pi0 R': ActProbe FAR at the 15 % target; STAC-Single FAR", value=[a1, a2],
                    range="ActProbe >= 25; STAC-Single in [8, 25]", inside=a1 >= 25 and 8 <= a2 <= 25,
                    inside_each=[a1 >= 25, 8 <= a2 <= 25]))
    b = g("pi0/C")["actprobe"]["fpr"] - g("pi0/T")["actprobe"]["fpr"]
    out.append(dict(part="b", what="pi0: ActProbe FAR C' - T'", value=b, components=[g("pi0/C")["actprobe"]["fpr"],
                    g("pi0/T")["actprobe"]["fpr"]], range=">= 5", inside=b >= 5))
    for part, key, lo, hi in (("c", "pi0/R", -4, 10), ("d", "pi0/T", -6, 6)):
        v = g(key)["stac_minus_actprobe_frontier"]
        out.append(dict(part=part, what=f"{key}: frontier STAC-Single - ActProbe (3-12 %)", value=v["primary"],
                        ci=v["primary_task_ci"], range=f"[{lo:+d}, {hi:+d}] and task interval includes 0",
                        inside=(lo <= v["primary"] <= hi) and inc0(v["primary_task_ci"])))
    e = g("pi0/R")["stac_minus_actprobe_run25"]
    out.append(dict(part="e", what="pi0 R': same-task still-running AUROC q .25, STAC-Single - ActProbe", value=e["value"],
                    ci=e["task_ci"], range="|value| <= 5 or task interval includes 0",
                    inside=abs(e["value"]) <= 5 or inc0(e["task_ci"])))
    f1 = g("smolvla/R")["actprobe"]["fpr"]
    v = g("smolvla/R")["stac_minus_actprobe_frontier"]
    out.append(dict(part="f", what="anchor SmolVLA LIBERO-10 R': ActProbe FAR; frontier STAC-Single - ActProbe",
                    value=[f1, v["primary"]], ci=v["primary_task_ci"],
                    range="FAR >= 25; frontier in [-6, +10] with task interval including 0",
                    inside=f1 >= 25 and (-6 <= v["primary"] <= 10) and inc0(v["primary_task_ci"]),
                    inside_each=[f1 >= 25, (-6 <= v["primary"] <= 10) and inc0(v["primary_task_ci"])]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["start", "evaluate"])
    ap.add_argument("--token")
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args()
    if a.mode == "start":
        st = OUT / "RUN_STARTED.json"
        assert not st.exists(), "already started"
        assert a.token and head().startswith(a.token), f"token {a.token} != HEAD {head()}"
        st.write_text(json.dumps(dict(token=a.token, head=head(), started=time.strftime("%Y-%m-%d %H:%M:%S"),
                                      fits="90 ActProbe (pi0, smolvla x R', C', T' x unseen_0..4 x seeds 0-2, CPU)"),
                                 indent=1) + "\n")
        log(f"RUN_STARTED token {a.token}")
    else:
        evaluate(a.workers)


if __name__ == "__main__":
    main()
