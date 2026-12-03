"""[exp-R9S] DEVELOPMENT DATA, DIAGNOSTIC, NOT PART OF ANY REGISTERED PREDICTION: order sensitivity of the current best
(all_gbt, all_stack) on the first screen's development panel.

Fits exactly as the first screen (scripts/r9_screen.run_variant = e3_screen.run_variant: both protocols, inner parts,
fit = campaign-1 episodes of part != j, labels stripped before scoring), with the training episodes fed in five orders:
  dev_json   the protocol's dev.json order (= the screen's; must reproduce screen.tsv / rows/<name>.json exactly)
  sorted     sorted uids
  shuf1/2/3  sorted uids permuted by numpy.random.default_rng(seed).permutation, seed = 1, 2, 3 (PCG64)
The order is imposed by reordering the dev-row dict the fit list is built from (r9_screen.run_variant builds
fit = [eps[u] for u, r in rows.items() if ...]); the scored episodes and the panel are unchanged. STAC-Single is fitted
in every order too (training-free: must be identical). Panel = scripts/r9_screen.raw_panel / summarize (independent draws
per suite for the same-task intervals; harness draws for decision value / frontier).
  source env.sh; export CUDA_VISIBLE_DEVICES=""; nice -n 15 python -B scripts/r9_order_allgbt.py
Output: scratch/r9/order_diag_allgbt.json (+ per-order scores in scratch/r9/order_scores/); a section appended to
results/method_own/eval_r9/r9_eval_report.md.
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import json  # noqa: E402
import pickle  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
import r9_screen as R9  # noqa: E402

E, PR, ST = R9.E, R9.PR, R9.ST
OUTD = RUN / "scratch/r9/order_scores"
ORDERS = ["dev_json", "sorted", "shuf1", "shuf2", "shuf3"]
NAMES = ["stac_single", "all_gbt", "all_stack"]
G = {}


def ordered_rows(rows, order):
    if order == "dev_json":
        return dict(rows)
    keys = sorted(rows)
    if order.startswith("shuf"):
        keys = [keys[i] for i in np.random.default_rng(int(order[4:])).permutation(len(keys))]
    return {k: rows[k] for k in keys}


def job(args):
    name, order = args
    c0 = time.process_time()
    sc, infos = R9.run_variant(name, ordered_rows(G["rows"], order), G["eps"], G["inE"], c0)
    return name, order, sc, infos, time.process_time() - c0


def main():
    t0 = time.time()
    lock, devd, rows, eps, inE = R9.load()
    d0 = ST.denied_count()
    G.update(rows=rows, eps=eps, inE=inE)
    OUTD.mkdir(parents=True, exist_ok=True)
    import multiprocessing as mp
    jobs = [(n, o) for n in ("all_stack", "all_gbt", "stac_single") for o in ORDERS]
    S, cpu, infos = {}, {}, {}
    with mp.get_context("fork").Pool(6) as pool:
        for name, order, sc, inf, c in pool.imap_unordered(job, jobs):
            S[(name, order)], cpu[f"{name}|{order}"], infos[f"{name}|{order}"] = sc, round(c, 1), inf
            with open(OUTD / f"{name}_{order}.pkl", "wb") as fh:
                pickle.dump(sc, fh)
            print(f"[{time.strftime('%H:%M:%S')}] {name} {order} ({c:.0f} CPU-s)", flush=True)
    # STAC-Single identical in all orders
    st = S[("stac_single", "dev_json")]
    stac_same = all(np.array_equal(S[("stac_single", o)][p][u], st[p][u]) for o in ORDERS for p in st for u in st[p])
    # reproduction of screen.tsv (dev_json order) through the harness panel
    ref = st
    rep = {}
    for name in ("all_gbt", "all_stack"):
        P = E.panel(name, S[(name, "dev_json")], ref, rows, eps, inE, E.SUITES)
        Pj = json.loads(json.dumps(P, default=lambda x: x.tolist() if isinstance(x, np.ndarray) else str(x)))
        old = json.loads((RUN / "results/method_own/rows" / f"{name}.json").read_text())
        acc = dict(n=0, max=0.0, where=None, missing=[], other=0, str_diff=[])
        R9._cmp(Pj, old["panel"], "panel", acc)
        rep[name] = dict(numbers=acc["n"], max_abs_diff=acc["max"], where=acc["where"])
        print(f"reproduction of the screen row {name} (dev_json order): {rep[name]}", flush=True)
    # panel per order
    C = R9.Cells(rows, eps, inE)
    Sr = R9.raw_panel(st, C)
    Gr = R9.raw_panel(R9.loadsc("all_gbt")["scores"], C)
    out = {}
    for name in ("all_gbt", "all_stack"):
        for order in ORDERS:
            P, X = R9.summarize(R9.raw_panel(S[(name, order)], C), Sr, Gr, C)
            out.setdefault(name, {})[order] = {
                prot: dict(run25=P["mean"][prot]["run25"], run50=P["mean"][prot]["run50"],
                           d_run25=X[prot]["d_run25_stac"], d_run25_task=X[prot]["d_run25_stac_task_ind"],
                           d_run50=X[prot]["d_run50_stac"], d_run50_task=X[prot]["d_run50_stac_task_ind"],
                           dec10=P["mean"][prot]["dec10"], lost10=P["mean"][prot]["lost10"],
                           d_dec10=X[prot]["d_dec10_stac"], d_dec10_task=X[prot]["d_dec10_stac_ci"],
                           fr=X[prot]["fr_primary_stac"], fr_task=X[prot]["fr_primary_stac_ci"])
                for prot in PR.PROTOCOLS}
    od = json.loads((RUN / "scratch/r9/order_diag.json").read_text())["orders"]
    res = dict(label="development data, diagnostic, not part of any registered prediction", orders=out,
               stac_identical_all_orders=bool(stac_same), reproduction_dev_json=rep, cpu=cpu,
               n_trees={k: {p: (v or {}).get("n_trees") for p, v in inf.items()} for k, inf in infos.items()
                        if k.startswith("all_gbt")},
               lock_denied=ST.denied_count() - d0, seconds=round(time.time() - t0, 1), date=time.strftime("%Y-%m-%d %H:%M"))
    res["fit_part_calls"] = {f"{p}_{j}": int(sum(eps[u]["n_calls"] for u, r in rows.items()
                                                  if r[f"part_{p}"] != j and r["campaign"] == 1))
                             for p in PR.PROTOCOLS for j in (0, 1)}
    (RUN / "scratch/r9/order_diag_allgbt.json").write_text(
        json.dumps(res, indent=1, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x)))
    assert res["lock_denied"] == 0
    # ---- report section
    L = ["", "## Order sensitivity of the current best (all_gbt, all_stack) — development data, diagnostic, not part of any "
         "registered prediction", "",
         f"`scripts/r9_order_allgbt.py`, {res['date']}; `scratch/r9/order_diag_allgbt.json`. Fits exactly as the first screen "
         "(`e3_screen.run_variant` path; fit = campaign-1 episodes of the other inner part), training episodes in five orders: "
         "`dev_json` (the screen's), `sorted` (uids), `shuf1/2/3` = sorted uids permuted by `numpy.random.default_rng(s)` "
         "(PCG64), s = 1, 2, 3. Development panel of the screen; same-task intervals over tasks with independent draws per "
         "suite; decision value and frontier intervals = the harness's per-suite task draws.", "",
         f"- STAC-Single (training-free) identical in all five orders: **{stac_same}**.",
         f"- Policy calls per fit part (MAX_ROWS = 40,000 in `_rng_rows`): {res['fit_part_calls']}.",
         "- `dev_json` order reproduces the screen rows (harness panel vs `results/method_own/rows/<name>.json`): " +
         "; ".join(f"{k} {v['numbers']} numbers, max |diff| {v['max_abs_diff']:.3g}" for k, v in rep.items()) + ".", ""]
    for prot in PR.PROTOCOLS:
        L += [f"**{prot} (four-suite mean)**", "",
              "| row | order | q.25 | Δ STAC q.25 [tasks] | q.50 | Δ STAC q.50 [tasks] | dec10 (lost10) | Δ dec10 vs STAC alarm [tasks] | frontier Δ vs gate+timer+STAC alarm [tasks] |",
              "|---|---|---|---|---|---|---|---|---|"]
        for name in ("all_gbt", "all_stack"):
            for order in ORDERS:
                x = out[name][order][prot]
                c = lambda k: f"[{x[k][0]:+.2f}, {x[k][1]:+.2f}]"  # noqa: E731
                L.append(f"| {name} | {order} | {x['run25']:.2f} | {x['d_run25']:+.2f} {c('d_run25_task')} | {x['run50']:.2f} | "
                         f"{x['d_run50']:+.2f} {c('d_run50_task')} | {x['dec10']:.2f} ({x['lost10']:.2f}) | "
                         f"{x['d_dec10']:+.2f} {c('d_dec10_task')} | {x['fr']:+.2f} {c('fr_task')} |")
        L.append("")
    L += ["Spread (max − min of the point estimate) over the orders, next to the mean width of the task-level interval:", "",
          "| row | orders | protocol | Δ STAC q.25: spread / CI width | Δ STAC q.50: spread / width | Δ dec10: spread / width | frontier vs STAC alarm: spread / width |",
          "|---|---|---|---|---|---|---|"]
    for name in ("all_gbt", "all_stack"):
        for prot in PR.PROTOCOLS:
            cells = []
            for k, kc in (("d_run25", "d_run25_task"), ("d_run50", "d_run50_task"), ("d_dec10", "d_dec10_task"), ("fr", "fr_task")):
                v = [out[name][o][prot][k] for o in ORDERS]
                w = np.mean([out[name][o][prot][kc][1] - out[name][o][prot][kc][0] for o in ORDERS])
                cells.append(f"{max(v) - min(v):.2f} / {w:.2f}")
            L.append(f"| {name} | 5 | {prot} | " + " | ".join(cells) + " |")
    for name in ("d18b_stack", "d9_gbt_hsmean32"):
        for prot in PR.PROTOCOLS:
            v = [d[prot]["d_run25_stac"] for d in od[name].values()]
            w = np.mean([d[prot]["d_run25_stac_task"][1] - d[prot]["d_run25_stac_task"][0] for d in od[name].values()])
            fv = [d[prot]["fr_vs_stac"] for d in od[name].values()]
            L.append(f"| {name} | 3 (earlier diagnostic) | {prot} | {max(v) - min(v):.2f} / {w:.2f} | – | – | "
                     f"{max(fv) - min(fv):.2f} / – |")
    L.append("")
    # plain statement
    st_lines = []
    for prot in PR.PROTOCOLS:
        a = out["all_gbt"]
        fr_sign = all(a[o][prot]["fr"] > 0 for o in ORDERS)
        fr_excl = all(a[o][prot]["fr_task"][0] > 0 for o in ORDERS)
        dc_sign = all(a[o][prot]["d_dec10"] > 0 for o in ORDERS)
        dc_excl = all(a[o][prot]["d_dec10_task"][0] > 0 for o in ORDERS)
        st_lines.append(f"- {prot}: frontier gain over the gate + timer + STAC alarm positive in every order: {fr_sign}; "
                        f"task-level interval excludes zero in every order: {fr_excl} (values " +
                        ", ".join(f"{o} {a[o][prot]['fr']:+.2f} [{a[o][prot]['fr_task'][0]:+.2f}, {a[o][prot]['fr_task'][1]:+.2f}]"
                                  for o in ORDERS) + f"); fixed-budget dec10 gain positive in every order: {dc_sign}; "
                        f"interval excludes zero in every order: {dc_excl} (" +
                        ", ".join(f"{o} {a[o][prot]['d_dec10']:+.2f} [{a[o][prot]['d_dec10_task'][0]:+.2f}, "
                                  f"{a[o][prot]['d_dec10_task'][1]:+.2f}]" for o in ORDERS) + ").")
    L += ["**all_gbt's development decision gain over the training-free alarm, by order:**", ""] + st_lines + [""]
    L += ["Where the order enters (`src/method_own/variants.py`, unchanged):", "",
          "- `_rng_rows` (lines 43–50): when the fit part has more than MAX_ROWS = 40,000 policy calls, a random subset of "
          "40,000 row indices of the calls CONCATENATED IN EPISODE ORDER is drawn with a fixed seed: the same indices select "
          "different calls when the episode order changes (used for the boosting rows of all_gbt, the refit, and the logit / "
          "D9 variants).",
          "- `HsBase._pca_fit` (lines 330–339): 15,000 random rows of the concatenated hidden states (same mechanism) for "
          "the 8-component PCA of all_gbt; the randomized SVD itself (random_state fixed) also sees the rows in that order.",
          "- `rank_pairs` (lines 469–501, used by `Stack._fitw` / `Stack.fit`, lines 556–600): the at-risk pairs are drawn "
          "from per-task failure / success index lists built in episode order, and the (task, call) cells in order of first "
          "appearance, so the same rng draws pick different pairs.",
          "- `OffsetBooster` trees (line 104, `DecisionTreeRegressor(random_state=seed + m)`): no feature or row sampling; "
          "the row order of X follows the episode order (ties between equal-gain splits can depend on it).",
          "- Order-free: `scene_holdout` (lines 53–57: scenes sorted before the draw), `Stack._folds` (lines 532–554: sorted "
          "tasks / scenes), the tree count selection (monitor on the holdout), the StacOffset fit.",
          "",
          "A canonical order inside the fit functions (e.g. `fit_eps = sorted(fit_eps, key=uid)` at the top of every fit) "
          "would make the fitted model a deterministic function of the SET of training episodes, i.e. remove the "
          "dependence on the caller's order; it would not remove the variability itself — it fixes one draw of the row / "
          "PCA / pair sub-samples, whose spread over orders above is effectively their sampling spread (as would changing "
          "the seeds). Not changed here (harness untouched).", ""]
    p = RUN / "results/method_own/eval_r9/r9_eval_report.md"
    p.write_text(p.read_text() + "\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
