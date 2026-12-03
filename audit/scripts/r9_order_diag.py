"""[exp-R9S] DEVELOPMENT-DATA diagnostic, NOT part of Q57, run after THE Q57 run had finished: sensitivity of the two
evaluated variants to the ORDER of the training episodes, next to the seed spread.

Pseudo-folds = the screen's parts (train = campaign-1 episodes of the other part; scored = part j incl. campaign-2
replicates), fitted with the evaluation's fit function (scripts/r9_eval.fit_rows -> e3_eval.our_scores), three orders of
the training episodes:
  sorted     sorted uids = the order e3_eval / THE Q57 run uses (scores: scratch/r9/eval_selftest/scores/<v>.npz, the
             selftest's run-order fit)
  dev_json   cache/e3/protocol/dev.json order = the screen's order (scores: scratch/r9/scores/<v>.pkl; the selftest
             reproduced them exactly with the evaluation's fit function)
  shuffle    sorted uids permuted by numpy default_rng(20261121) per pseudo-fold (fitted here)
Panel = the screen's (scripts/r9_screen.raw_panel / summarize; independent draws per suite). Seed spread for comparison:
the three single-seed rows of d18b_gru_task (Q55 screen, dev.json order). Lock guard on.
Output: scratch/r9/order_diag.json; a section appended to results/method_own/eval_r9/r9_eval_report.md.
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
import r9_eval as EV  # noqa: E402
import r9_screen as R9  # noqa: E402

E, PR, ST, RS = EV.E, EV.PR, EV.ST, EV.RS
SHUF_SEED = 20261121


def main():
    t0 = time.time()
    assert (RUN / "results/method_own/eval_r9/RESULT.json").exists(), "run after THE Q57 run only"
    lock, devd = PR.load(RUN / "cache/e3/protocol")
    ST.set_lock(lock["locked_uids"], name="r9_order_diag")
    d0 = ST.denied_count()
    rows_ = {r["uid"]: r for r in devd["dev"]}
    eps_all = {u: ST.episode(u) for u in rows_}
    inE, _ = RS.in_E([e for e in eps_all.values() if e["suite"] == "libero_10"])
    folds_sh = {}
    for prot in ("seen", "unseen"):
        for j in (0, 1):
            c1 = [u for u, r in rows_.items() if r["campaign"] == 1]
            tr = sorted(u for u in c1 if rows_[u][f"part_{prot}"] != j)
            tr = [tr[i] for i in np.random.default_rng(SHUF_SEED).permutation(len(tr))]
            folds_sh[f"{prot}_{j}"] = dict(test=sorted(u for u in c1 if rows_[u][f"part_{prot}"] == j), train=tr,
                                           val=[])
    fitted, cpu = EV.fit_rows(EV.VARIANTS, folds_sh, eps_all, print)
    C = R9.Cells(rows_, eps_all, inE)
    S_ = R9.raw_panel(R9.loadsc("stac_single")["scores"], C)
    G_ = R9.raw_panel(R9.loadsc("all_gbt")["scores"], C)
    out = {}
    for v in EV.VARIANTS:
        srcs = {"dev_json (screen)": R9.loadsc(v)["scores"]}
        st = E.load_scores(RUN / "scratch/r9/eval_selftest/scores" / f"{v}.npz")
        for name, S in (("sorted (the Q57 run's)", st), ("shuffle", fitted[v])):
            mine = {p: {} for p in PR.PROTOCOLS}
            for f, d in S.items():
                prot = f.split("_")[0]
                for u, s in d.items():
                    if u in eps_all and (rows_[u][f"part_{prot}"] == int(f.split("_")[1])):
                        mine[prot][u] = np.asarray(s, float)
            assert all(set(mine[p]) == set(srcs["dev_json (screen)"][p]) for p in PR.PROTOCOLS), (v, name)
            srcs[name] = mine
        for name, sc in srcs.items():
            P, X = R9.summarize(R9.raw_panel(sc, C), S_, G_, C)
            out.setdefault(v, {})[name] = {
                prot: dict(run25=P["mean"][prot]["run25"], d_run25_stac=X[prot]["d_run25_stac"],
                           d_run25_stac_task=X[prot]["d_run25_stac_task_ind"], d_run25_gbt=X[prot]["d_run25_gbt"],
                           fr_vs_gbt=X[prot]["fr_primary_gbt"], fr_vs_gbt_task=X[prot]["fr_primary_gbt_ci"],
                           fr_vs_stac=X[prot]["fr_primary_stac"], dec10=P["mean"][prot]["dec10"])
                for prot in PR.PROTOCOLS}
    det = pickle.load(open(RUN / "scratch/r9/panel_b.pkl", "rb"))["details"]
    seeds = {f"d18b_gru_task_seed{s}": {prot: dict(d_run25_stac=det[f"d18b_gru_task_seed{s}"]["extra"][prot]["d_run25_stac"],
                                                    fr_vs_gbt=det[f"d18b_gru_task_seed{s}"]["extra"][prot]["fr_primary_gbt"])
                                         for prot in PR.PROTOCOLS} for s in range(3)}
    res = dict(orders=out, seed_spread_d18b_gru_task=seeds, cpu_shuffle_fit=cpu, lock_denied=ST.denied_count() - d0,
               seconds=round(time.time() - t0, 1), date=time.strftime("%Y-%m-%d %H:%M"))
    (RUN / "scratch/r9/order_diag.json").write_text(json.dumps(EV.jsonable(res), indent=1))
    assert res["lock_denied"] == 0
    # ---- append to the report
    sel = json.loads((RUN / "scratch/r9/eval_selftest/selftest.json").read_text())["screen_reproduction"]
    L = ["", "## Development finding, NOT part of Q57: sensitivity to the order of the training episodes", "",
         "**Development data only** (pseudo-folds = the screen's parts; lock guard on; no test episode). The Q57 run fits "
         "every test fold with the training episodes in sorted-id order (`e3_eval.our_scores`, as for `all_gbt`), the "
         "frozen procedure; the screens fed them in `dev.json` order. The variants' row sub-sampling, PCA sample, GRU "
         "batch composition and per-pair c draws depend on that order.", "",
         "Selftest before the run (`scratch/r9/eval_selftest/selftest.json`): the evaluation's fit function in the screen's "
         "order reproduces the screen exactly; in sorted order the development numbers are:", "",
         "| variant | order | seen q.25 | Δ STAC seen | Δ all_gbt seen | frontier vs all_gbt alarm, seen | unseen q.25 | scores max |diff| vs screen |",
         "|---|---|---|---|---|---|---|---|"]
    for v in EV.VARIANTS:
        for tag in ("screen_order", "sorted_order"):
            r = sel[f"{v}|{tag}"]
            L.append(f"| {v} | {tag.replace('_', ' ')} | {r['seen_run25']:.2f} | {r['seen_d_run25_stac']:+.2f} | "
                     f"{r['seen_d_run25_gbt']:+.2f} | {r['seen_fr_vs_gbt']:+.2f} | {r['unseen_run25']:.2f} | "
                     f"{r['scores_max_abs_diff']:.3g} |")
    L += ["", f"Three orders, after the run (`scripts/r9_order_diag.py`, `scratch/r9/order_diag.json`; shuffle = sorted uids "
          f"permuted by default_rng({SHUF_SEED})); intervals over tasks with independent draws per suite:", "",
          "| variant | order | protocol | same-task q.25 | Δ STAC-Single q.25 [tasks] | frontier vs all_gbt alarm [tasks] | frontier vs STAC alarm |",
          "|---|---|---|---|---|---|---|"]
    for v in EV.VARIANTS:
        for name, d in out[v].items():
            for prot in PR.PROTOCOLS:
                x = d[prot]
                L.append(f"| {v} | {name} | {prot} | {x['run25']:.2f} | {x['d_run25_stac']:+.2f} "
                         f"[{x['d_run25_stac_task'][0]:+.2f}, {x['d_run25_stac_task'][1]:+.2f}] | {x['fr_vs_gbt']:+.2f} "
                         f"[{x['fr_vs_gbt_task'][0]:+.2f}, {x['fr_vs_gbt_task'][1]:+.2f}] | {x['fr_vs_stac']:+.2f} |")
    L += ["", "Spread (max − min) over the three orders, and over the three seeds of `d18b_gru_task` (Q55 screen, "
          "`dev.json` order; `d9_gbt_hsmean32` has no seed: trees and PCA use fixed random states):", "",
          "| quantity | protocol | d18b_stack over orders | d9_gbt_hsmean32 over orders | d18b_gru_task over seeds |",
          "|---|---|---|---|---|"]
    for k, lab in (("d_run25_stac", "Δ STAC-Single q.25"), ("fr_vs_gbt", "frontier vs all_gbt alarm")):
        for prot in PR.PROTOCOLS:
            sp = lambda v: (max(d[prot][k] for d in out[v].values()) - min(d[prot][k] for d in out[v].values()))  # noqa: E731
            ss = [seeds[s][prot][k] for s in seeds]
            L.append(f"| {lab} | {prot} | {sp('d18b_stack'):.2f} | {sp('d9_gbt_hsmean32'):.2f} | {max(ss) - min(ss):.2f} "
                     f"({', '.join(f'{x:+.2f}' for x in ss)}) |")
    L.append("")
    p = RUN / "results/method_own/eval_r9/r9_eval_report.md"
    p.write_text(p.read_text() + "\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
