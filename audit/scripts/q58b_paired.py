"""[exp-P2F] Q58b (predictions.tsv, registered at 13abd13): paired frontier bootstrap of protocols C and T of Q58.

  source env.sh; export CUDA_VISIBLE_DEVICES=""; nice -n 15 python -B scripts/q58b_paired.py

No fit: the saved per-call scores of Q58 (results/method_own/q58/scores: all_gbt_{C,T}_unseen_k, actprobe_ens_{C,T},
stac_single_{C,T}) and the fold files of Q58. For each protocol p in (R, C, T) and suite, scripts/e3_eval.frontier_cell
(the registered DR-M5 frontier with task / scene draws, parameters re-chosen in every draw) is called exactly as
scripts/q58_eval.py calls it, and the per-draw curves (draw 0 = point, draws 1..2000) are kept.
Random streams: frontier_cell seeds metrics.Boot per suite with BOOT_SEED + 7 + suite index + 50 (unseen) over the
scenes of the cell's columns; the draws are therefore the same for two protocols iff the scene -> task map of the
columns is the same. This is checked (task weight matrices compared column by column). If they were not the same,
the marginals would be reproduced with their own streams and a common-stream version run in addition (see report).
Step 1: marginal levels / differences reproduced against results/method_own/q58/RESULT_q58.json (must be equal).
Step 2: paired quantities per draw (four-suite mean = mean of the four suites' curves per draw, as e3_eval.frontier):
  (a) D = (all_gbt - ActProbe | T) - (all_gbt - ActProbe | C); (b) ActProbe level T - C; (c) all_gbt T - C;
  (d) STAC-Single T - C; each as mean over realised loss 3-12 % (primary), at 5 %, at 10 %; interval = 2.5 / 97.5
  percentiles over the finite draws 1..2000 (frontier.summary convention). Also (information, not registered)
  T - R and C - R of the same quantities (R = registered protocol, saved round-7 scores).
Output: results/method_own/q58b_paired.{md,json}; per-draw arrays results/method_own/q58/paired/.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
import numpy as np  # noqa: E402

import q58_eval as Q  # noqa: E402  (sets e3_eval.VIEWS = ['all'], CPU, 1 thread)
from q58_eval import E, FR  # noqa: E402

OUT = RUN / "results/method_own/q58/paired"
ROWS = ["all_gbt", "actprobe", "stac_single", "gate_timer"]
SUITES = Q.SUITES
GRID = FR.GRID
I5, I10 = int(np.argmin(np.abs(GRID - 5.0))), int(np.argmin(np.abs(GRID - 10.0)))


def rows_of(p, folds, eps_all):
    if p == "R":
        return Q.rows_R(folds)
    sd = Q.OUT / "scores"
    return {"all_gbt": Q.gbt_rows(p, folds),
            "actprobe": Q.restrict(E.load_scores(sd / f"actprobe_ens_{p}.npz"), folds),
            "stac_single": Q.restrict(E.load_scores(sd / f"stac_single_{p}.npz"), folds)}


def task_weights(folds, eps_all, s, si):
    """The task weight matrix frontier_cell uses for view 'all' (columns = (fold, role, scene)), by scene."""
    units = [dict(name=f, **{g: [i for i in folds[f][g] if eps_all[i]["suite"] == s] for g in ("train", "val", "test")})
             for f in Q.FOLDS]
    cols = {}
    for u in units:
        for g in ("val", "test"):
            for i in u[g]:
                cols.setdefault((u["name"], g, eps_all[i]["scene"]), len(cols))
    scene_task = {k[2]: E.task_of_scene(k[2]) for k in cols}
    boot = E.MO.Boot(scene_task, seed=E.MO.BOOT_SEED + 7 + si + 50)
    return {g: boot.Wt[:, boot.six[g]] for g in sorted(scene_task)}


def curves_of(p, eps_all):
    folds = Q.folds_of(p)
    rows = rows_of(p, folds, eps_all)
    E._G.update(fr_rows=rows, folds=folds, eps_all=eps_all, locked=set(),
                rec={i: dict(task_id=e["task"], label=int(e["label"]), length=int(e["n_calls"]))
                     for i, e in eps_all.items() if e["campaign"] == 1})
    import multiprocessing as mp
    out = {}
    with mp.get_context("fork").Pool(4) as pool:
        for prot, s, cv in pool.imap_unordered(Q._fr_worker, [("unseen", s, si, "_4") for si, s in enumerate(SUITES)]):
            for (row, view, bt), (C, pts) in cv.items():
                out[(row, s, bt)] = C
    for row in ROWS:
        for bt in ("task", "scene"):
            out[(row, "mean4", bt)] = np.mean([out[(row, s, bt)] for s in SUITES], 0)
    W = {s: task_weights(folds, eps_all, s, si) for si, s in enumerate(SUITES)}
    return out, W, folds


def summ(v):
    """v: (n_draws + 1,) per-draw values; point = draw 0; 95 % percentile interval over finite draws 1..N."""
    x = v[1:][np.isfinite(v[1:])]
    return dict(point=float(v[0]), ci=[float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))] if len(x) else None,
                finite_draws=int(len(x)))


def per_draw(C):
    return {"primary": C.mean(1), "at5": C[:, I5], "at10": C[:, I10]}


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    eps_all = Q.load_eps()
    ref = json.loads((Q.OUT / "RESULT_q58.json").read_text())
    cur, Ws = {}, {}
    for p in ("R", "C", "T"):
        cur[p], Ws[p], _ = curves_of(p, eps_all)
        Q.log(f"q58b: curves of {p} ({time.time() - t0:.0f} s)")
    # ---- random streams: identical task weights per scene?
    same = {}
    for a, b in (("C", "T"), ("R", "C"), ("R", "T")):
        same[f"{a}_{b}"] = {s: (sorted(Ws[a][s]) == sorted(Ws[b][s]) and
                                all(np.array_equal(Ws[a][s][g], Ws[b][s][g]) for g in Ws[a][s])) for s in SUITES}
    Q.log(f"q58b: identical task draws per suite: {same}")
    # ---- step 1: marginal reproduction against RESULT_q58.json
    maxd, n = 0.0, 0
    for p in ("R", "C", "T"):
        F = ref[p]["frontier"]
        for row in ROWS:
            for s in SUITES + ["mean4"]:
                C = cur[p][(row, s, "task")]
                maxd, n = max(maxd, abs(float(C[0].mean()) - F[row][s]["level"])), n + 1
                for rn in ("actprobe", "stac_single", "gate_timer"):
                    if rn == row or f"vs_{rn}" not in F[row][s]:
                        continue
                    for bt in ("task", "scene"):
                        sm = FR.summary(C if bt == "task" else cur[p][(row, s, "scene")], cur[p][(rn, s, bt)])
                        for k in ("primary", "at5", "at10"):
                            r = F[row][s][f"vs_{rn}"]
                            maxd, n = max(maxd, abs(sm[k] - r[k])), n + 1
                            for j in (0, 1):
                                maxd, n = max(maxd, abs(sm[k + "_ci"][j] - r[f"{k}_{bt}_ci"][j])), n + 1
    Q.log(f"q58b: marginal reproduction vs RESULT_q58.json: {n} numbers, max |diff| {maxd:.3g}")
    # ---- step 2: paired quantities
    lv = {p: {(row, s): per_draw(cur[p][(row, s, "task")]) for row in ROWS for s in SUITES + ["mean4"]} for p in cur}
    res = {}
    for s in SUITES + ["mean4"]:
        r = {}
        for k in ("primary", "at5", "at10"):
            g = lambda p, row: lv[p][(row, s)][k]  # noqa: E731
            r[k] = dict(
                a_D=summ((g("T", "all_gbt") - g("T", "actprobe")) - (g("C", "all_gbt") - g("C", "actprobe"))),
                b_actprobe_T_minus_C=summ(g("T", "actprobe") - g("C", "actprobe")),
                c_all_gbt_T_minus_C=summ(g("T", "all_gbt") - g("C", "all_gbt")),
                d_stac_T_minus_C=summ(g("T", "stac_single") - g("C", "stac_single")),
                info_gate_timer_T_minus_C=summ(g("T", "gate_timer") - g("C", "gate_timer")),
                info_D_stac=summ((g("T", "stac_single") - g("T", "actprobe")) - (g("C", "stac_single") - g("C", "actprobe"))),
                info_D_T_minus_R=summ((g("T", "all_gbt") - g("T", "actprobe")) - (g("R", "all_gbt") - g("R", "actprobe"))),
                info_D_C_minus_R=summ((g("C", "all_gbt") - g("C", "actprobe")) - (g("R", "all_gbt") - g("R", "actprobe"))),
                info_actprobe_T_minus_R=summ(g("T", "actprobe") - g("R", "actprobe")),
                info_actprobe_C_minus_R=summ(g("C", "actprobe") - g("R", "actprobe")))
        res[s] = r
    m = res["mean4"]["primary"]
    parts = [
        dict(part="a", what="D = (all_gbt - ActProbe | T) - (same | C), four-suite mean, 3-12 %", value=m["a_D"]["point"],
             ci=m["a_D"]["ci"], range="point in [-9, -4] and interval excludes 0",
             inside=(-9 <= m["a_D"]["point"] <= -4) and not (m["a_D"]["ci"][0] <= 0 <= m["a_D"]["ci"][1])),
        dict(part="b", what="ActProbe level T - C", value=m["b_actprobe_T_minus_C"]["point"], ci=m["b_actprobe_T_minus_C"]["ci"],
             range="positive, interval excludes 0",
             inside=m["b_actprobe_T_minus_C"]["point"] > 0 and m["b_actprobe_T_minus_C"]["ci"][0] > 0),
        dict(part="c", what="all_gbt level T - C (identical scores)", value=m["c_all_gbt_T_minus_C"]["point"],
             ci=m["c_all_gbt_T_minus_C"]["ci"], range="point in [-5, 0] and interval includes 0",
             inside=(-5 <= m["c_all_gbt_T_minus_C"]["point"] <= 0) and m["c_all_gbt_T_minus_C"]["ci"][0] <= 0 <= m["c_all_gbt_T_minus_C"]["ci"][1]),
        dict(part="d", what="STAC-Single level T - C (identical scores)", value=m["d_stac_T_minus_C"]["point"],
             ci=m["d_stac_T_minus_C"]["ci"], range="interval includes 0",
             inside=m["d_stac_T_minus_C"]["ci"][0] <= 0 <= m["d_stac_T_minus_C"]["ci"][1])]
    for p in cur:
        np.savez_compressed(OUT / f"per_draw_{p}.npz", **{f"{row}__{s}__{k}": lv[p][(row, s)][k]
                                                          for row in ROWS for s in SUITES + ["mean4"]
                                                          for k in ("primary", "at5", "at10")})
    J = dict(meta=dict(date=time.strftime("%Y-%m-%d %H:%M"), head=Q.head(), seconds=round(time.time() - t0, 1),
                       identical_task_draws=same, marginal_reproduction=dict(numbers=n, max_abs_diff=maxd),
                       n_draws=E.MO.N_BOOT, boot_seed="BOOT_SEED + 7 + suite index + 50 (unseen), per suite"),
             paired=res, q58b=parts)
    (RUN / "results/method_own/q58b_paired.json").write_text(json.dumps(J, indent=1) + "\n")
    write_md(J)
    Q.log("q58b: written results/method_own/q58b_paired.{md,json}")


def write_md(J):
    def fm(x):
        return f"{x['point']:+.1f} [{x['ci'][0]:+.1f}, {x['ci'][1]:+.1f}]"
    SH = dict(mean4="four-suite mean", libero_10="LIBERO-10", libero_spatial="spatial", libero_goal="goal",
              libero_object="object")
    m = J["meta"]
    L = ["# Q58b: paired frontier bootstrap of Q58's protocols C and T (no new fit)", "",
         f"[exp-P2F], {m['date']}, HEAD {m['head'][:7]}. Prediction Q58b (`predictions.tsv`, 13abd13). "
         "Scores: `results/method_own/q58/scores` (Q58 run c29f1a9). Procedure: `e3_eval.frontier_cell` as in "
         "`scripts/q58_eval.py` (DR-M5, task draws, parameters re-chosen in every draw, 2,000 draws); four-suite "
         "mean = mean of the suites' curves per draw. Script `scripts/q58b_paired.py`.", "",
         f"**Random streams.** Task weights per scene identical between protocols (per suite): {m['identical_task_draws']}. "
         "The registered procedure therefore draws C and T with the same stream (the scenes of the columns are all "
         "scenes of the suite in every protocol, and the seed depends on the suite only); the paired version uses "
         "these draws as they are.", "",
         f"**Marginal reproduction.** {m['marginal_reproduction']['numbers']} numbers (levels, differences and their "
         f"scene / task intervals of R, C, T) against `results/method_own/q58/RESULT_q58.json`: max |diff| "
         f"{m['marginal_reproduction']['max_abs_diff']:.3g}.", "",
         "## Paired quantities, 3-12 % mean (point [paired 95 % task-level interval])", "",
         "| quantity | " + " | ".join(SH[s] for s in ["mean4", "libero_10", "libero_spatial", "libero_goal", "libero_object"]) + " |",
         "|---|---|---|---|---|---|"]
    names = [("a_D", "(a) D = (all_gbt − ActProbe | T) − (… | C)"), ("b_actprobe_T_minus_C", "(b) ActProbe level T − C"),
             ("c_all_gbt_T_minus_C", "(c) all_gbt level T − C"), ("d_stac_T_minus_C", "(d) STAC-Single level T − C"),
             ("info_gate_timer_T_minus_C", "gate + timer level T − C (information)"),
             ("info_D_stac", "(STAC − ActProbe | T) − (… | C) (information)"),
             ("info_D_T_minus_R", "(all_gbt − ActProbe | T) − (… | R) (information)"),
             ("info_D_C_minus_R", "(all_gbt − ActProbe | C) − (… | R) (information)"),
             ("info_actprobe_T_minus_R", "ActProbe level T − R (information)"),
             ("info_actprobe_C_minus_R", "ActProbe level C − R (information)")]
    for k, nm in names:
        L.append(f"| {nm} | " + " | ".join(fm(J["paired"][s]["primary"][k]) for s in
                                            ["mean4", "libero_10", "libero_spatial", "libero_goal", "libero_object"]) + " |")
    for at, lab in (("at5", "at 5 %"), ("at10", "at 10 %")):
        L += ["", f"## The same {lab} (information)", "", "| quantity | " + " | ".join(SH[s] for s in SH) + " |",
              "|---|---|---|---|---|---|"]
        for k, nm in names[:4]:
            L.append(f"| {nm} | " + " | ".join(fm(J["paired"][s][at][k]) for s in SH) + " |")
    L += ["", "## Q58b as numbers (four-suite mean, 3-12 %; inside / outside computed mechanically)", "",
          "| part | quantity | value [paired interval] | registered range | inside |", "|---|---|---|---|---|"]
    for p in J["q58b"]:
        L.append(f"| ({p['part']}) | {p['what']} | {p['value']:+.1f} [{p['ci'][0]:+.1f}, {p['ci'][1]:+.1f}] | {p['range']} | "
                 f"{'inside' if p['inside'] else 'OUTSIDE'} |")
    L += ["", "Per-draw arrays (levels at 3-12 % / 5 % / 10 % per row, suite and protocol; draw 0 = point): "
          "`results/method_own/q58/paired/per_draw_{R,C,T}.npz`."]
    (RUN / "results/method_own/q58b_paired.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
