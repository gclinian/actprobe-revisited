"""[exp-R9S] Renders results/method_own/r9b_screen.md (prediction Q55) from scratch/r9/panel_b.pkl (r9_screen.py --panel-b),
scratch/r9/panel.pkl (reference rows of the same screen), scratch/r9/length_diag.json. Numbers only; Q55 parts and the
DR-E1 (4) test read mechanically.

  source env.sh; python -B scripts/r9b_report.py --commit HASH
"""
from __future__ import annotations

import argparse
import json
import pickle
import sys
import time
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
from r9_report import SH, SUITES, ci, f, lvl  # noqa: E402

OD = RUN / "results/method_own"
MAINB = ["d18b_gru_task", "d18b_gru_task_ens", "d18b_gru_task_rep", "d18b_gru_task_rep_ens", "d18b_gru_scene",
         "d18b_gru_scene_ens", "d18b_stack"]
GRUS = ["d18b_gru_task", "d18b_gru_task_rep", "d18b_gru_scene"]
CTRL = "control_d18b_gru_task_shuffled"
VARS = ["d18b_gru_task", "d18b_gru_task_rep", "d18b_gru_scene", "d18b_stack"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", default="none")
    a = ap.parse_args()
    B = pickle.load(open(RUN / "scratch/r9/panel_b.pkl", "rb"))["details"]
    R0 = pickle.load(open(RUN / "scratch/r9/panel.pkl", "rb"))["details"]
    D = dict(B)
    for k in ("stac_single", "all_gbt", "d18_gru_task", "d18_gru_task_ens"):
        D[k] = R0[k]
    LD = json.loads((RUN / "scratch/r9/length_diag.json").read_text())
    AR = json.loads((RUN / "scratch/r9/length_diag_atrisk.json").read_text())
    L = []
    w = L.append
    w("# Q55 screen: D18 margin objective with maxima over the at-risk prefix — development scenes only ([exp-R9S])")
    w("")
    w(f"Written {time.strftime('%Y-%m-%d %H:%M')} by `scripts/r9b_report.py` from `scratch/r9/panel_b.pkl`. Prediction Q55 "
      f"registered at fc82dc2 before any fit; code committed at 35993ad before the first fit (results commit: {a.commit}). "
      "Same protocol, harness, panel and intervals as `r9_screen.md` (DR-E1 development protocol, lock guard on, lock-denied 0 "
      "in every job; no evaluation entry point). Rows appended to `results/method_own/r9_screen.tsv`; full numbers in "
      "`results/method_own/rows/r9_<row>.json`. Reference rows (STAC-Single, `all_gbt`) are those of the same screen "
      "(reproduced exactly, `r9_screen.md` §2).")
    w("")
    w("## 1. Definitions and choices (fixed before the first fit; JOURNAL `[exp-R9S]` line of 09:5x, commit 35993ad)")
    w("")
    for t in [
        "Loss: for every (failure f, success s) pair of the batch with the same key, a call index c drawn uniformly from "
        "{13, 25, 38} (fresh draw per pair and batch); if both are still running at c (n_calls > c), hinge(1.0 − max over "
        "calls 0..c of s_t(f) + max over calls 0..c of s_t(s)); otherwise nothing; loss = mean over the surviving pairs (a batch "
        "without surviving pairs makes no step). No intra-trajectory term. Everything else as `d18_gru_task` (all_gbt's 58 "
        "per-call features standardised + clipped ±10, GRU 64, Adam 1e-3, 60 epochs, batches of 8 tasks, epoch count by the "
        "harness scene-holdout same-task AUROC q = .25, refit on the whole fit part, seeds 0–2, z-scored ensemble, seed mean "
        "per bootstrap draw).",
        "**The set {13, 25, 38} is the same for every suite, as registered** (the parenthetical 'q = .25, .50, .75 of the step "
        "limit' holds only for LIBERO-10, limit 50). With limits 22 (spatial), 30 (goal), 28 (object), spatial pairs can "
        "survive only at c = 13 and goal / object pairs only at c = 13 and 25 (counts in §4).",
        "`d18b_gru_task_rep` and `d18b_gru_scene`: fitted on campaign 1 + the campaign-2 LIBERO-10 replicates of the fit-part "
        "scenes (the episodes of `d18_gru_scene`); scene = exact-replicate set E; E-episodes of a scene with both outcomes in "
        "the fitting data pair only inside that scene, all others inside their task.",
        "`d18b_stack`: `all_stack`'s Stack code with members STAC-Single and the 3-seed `d18b_gru_task` ensemble.",
        "Control: `d18b_gru_task` with the fitting labels permuted WITHIN each task (tasks in sorted order, one "
        "`numpy.random.default_rng(777 + 100·part (+7 unseen) + 1000·seed)` per job, `np.random.Generator.permutation` of the "
        "task's labels); the early-stopping holdout uses the permuted labels; seeds 0, 1, 2 (one permutation each).",
        "Pair counts = mean per epoch over the refit run (whole fit part, chosen number of epochs).",
    ]:
        w(f"- {t}")
    w("")

    def table(prot):
        w("| row | CPU s | same-task q.25 | Δ STAC [scenes] [tasks] | Δ all_gbt [scenes] [tasks] | q.50 | Δ STAC q.50 [tasks] | "
          "dec10 (lost10) | Δ dec10 STAC [tasks] | frontier Δ vs STAC alarm [tasks] | frontier Δ vs all_gbt alarm [tasks] | far sd / max |")
        w("|" + "---|" * 12)
        for nm in ["stac_single", "all_gbt", "d18_gru_task", "d18_gru_task_ens"] + MAINB + \
                [f"{g}_seed{s}" for g in GRUS for s in range(3)]:
            d = D.get(nm)
            if d is None or "panel" not in d:
                w(f"| {nm} | {d['meta']['status'] if d else 'missing'} |" + " – |" * 10)
                continue
            m, X = d["panel"]["mean"][prot], d["extra"][prot]
            tag = " (Q54, whole-trajectory max)" if nm.startswith("d18_") else ""
            w(f"| {nm}{tag} | {d['meta']['cpu_seconds']} | {f(m['run25'])} | {f(X['d_run25_stac'], s=True)} "
              f"{ci(X['d_run25_stac_scene_ind'])} {ci(X['d_run25_stac_task_ind'])} | {f(X['d_run25_gbt'], s=True)} "
              f"{ci(X['d_run25_gbt_scene_ind'])} {ci(X['d_run25_gbt_task_ind'])} | {f(m['run50'])} | "
              f"{f(X['d_run50_stac'], s=True)} {ci(X['d_run50_stac_task_ind'])} | {f(m['dec10'])} ({f(m['lost10'])}) | "
              f"{f(X['d_dec10_stac'], s=True)} {ci(X['d_dec10_stac_ci'])} | {f(X['fr_primary_stac'], s=True)} "
              f"{ci(X['fr_primary_stac_ci'])} | {f(X['fr_primary_gbt'], s=True)} {ci(X['fr_primary_gbt_ci'])} | "
              f"{f(m['far_sd'])} / {f(m['far_max'])} |")
        w("")
    w("## 2. Panel, seen protocol (four-suite mean)")
    w("")
    w("Intervals: same-task = independent draws per suite (scenes within task / tasks); decision value and frontier = task "
      "bootstrap per suite (harness). CPU s of seed-mean / ensemble rows = the three seed jobs summed.")
    w("")
    table("seen")
    w("## 3. Panel, unseen protocol (four-suite mean)")
    w("")
    table("unseen")
    # per suite
    w("Per suite, same-task q.25 / q.50 (Δ STAC q.25):")
    w("")
    for prot in ("seen", "unseen"):
        w(f"**{prot}**")
        w("")
        w("| row | " + " | ".join(SH[s] for s in SUITES) + " |")
        w("|---|" + "---|" * 4)
        for nm in ["stac_single", "all_gbt"] + MAINB + [CTRL]:
            d = D.get(nm)
            if d is None or "panel" not in d:
                continue
            ps = d["extra"][prot]["per_suite"]
            w(f"| {nm} | " + " | ".join(f"{f(ps[s]['run25'])} / {f(ps[s]['run50'])} ({f(ps[s]['d_run25_stac'], s=True)})"
                                        for s in SUITES) + " |")
        w("")
    # row-vs-row
    w("Row-vs-row differences (same draws):")
    w("")
    w("| A − B | protocol | same-task q.25 [scenes] [tasks] | q.50 [tasks] | frontier 3–12 % [tasks] | dec10 [tasks] | matched pairs q.25 [scenes] |")
    w("|---|---|---|---|---|---|---|")
    for nm in MAINB:
        for ref, x in D.get(nm, {}).get("vs_rows", {}).items():
            for prot in ("seen", "unseen"):
                y = x[prot]
                w(f"| {nm} − {ref} | {prot} | {y['d_run25']:+.2f} {ci(y['d_run25_scene_ind'], 2)} {ci(y['d_run25_task_ind'], 2)} | "
                  f"{y['d_run50']:+.2f} {ci(y['d_run50_task_ind'], 2)} | {y['fr_primary']:+.2f} {ci(y['fr_primary_ci'], 2)} | "
                  f"{y['d_dec10']:+.2f} {ci(y['d_dec10_ci'], 2)} | "
                  + (f"{x['rep_d_within25']:+.2f} {ci(x['rep_d_within25_ci'], 2)}" if prot == "seen" else "–") + " |")
    w("")
    # epochs + pair counts
    w("## 4. Chosen epochs and pair counts per epoch (refit run)")
    w("")
    w("| row | protocol_part | seed | epochs | holdout AUROC best (ep 1 / last) | pairs formed | surviving | surviving same-scene / same-task | surviving by suite, c = 13 / 25 / 38 |")
    w("|---|---|---|---|---|---|---|---|---|")
    for g in GRUS + [CTRL]:
        for s_ in range(3):
            d = D.get(f"{g}_seed{s_}")
            if not d or "infos" not in d:
                continue
            for tag, inf in d["infos"].items():
                for pp, v in (inf or {}).items():
                    sd = v["seeds"][str(s_)]
                    pc = sd.get("pairs_per_epoch_refit", {})
                    bys = pc.get("surviving_by_suite_c", {})
                    sb = "; ".join(f"{su.replace('nom_', '')} " + "/".join(str(bys[su].get(c, 0)) for c in ("13", "25", "38"))
                                   for su in sorted(bys))
                    w(f"| {g} | {pp} | {s_} | {sd['best_epochs']} | {sd['holdout_auc_best']} ({sd['holdout_auc_ep1']} / "
                      f"{sd['holdout_auc_last']}) | {pc.get('formed')} | {pc.get('surviving')} | {pc.get('surv_scene')} / "
                      f"{pc.get('surv_task')} | {sb} |")
    w("")
    st = D.get("d18b_stack", {}).get("infos", {}).get("d18b_stack", {})
    if st:
        w("`d18b_stack` weights (STAC, GRU) and λ per protocol_part: " + "; ".join(
            f"{k}: w {v['w']}, λ {v['lam']}" for k, v in st.items()) + ".")
        w("")
    # matched pairs
    w("## 5. Matched pairs inside a scene (LIBERO-10 development replicates, set E, seen parts, q = .25)")
    w("")
    w("| row | within-scene AUROC [scenes] | Δ STAC [scenes] | Δ all_gbt [scenes] | within − between [scenes] |")
    w("|---|---|---|---|---|")
    for nm in ["stac_single", "all_gbt"] + MAINB + [CTRL] + [f"{g}_seed{s}" for g in GRUS for s in range(3)]:
        d = D.get(nm)
        if not d or "panel" not in d:
            continue
        rp, xr = d["panel"]["replicate"], d["extra"]["rep"]
        w(f"| {nm} | {f(rp['within25'])} {lvl(rp['within25_ci'])} | {f(rp['d_within25'], s=True)} {ci(rp['d_within25_ci'])} | "
          f"{f(xr['d_within25_gbt'], s=True)} {ci(xr['d_within25_gbt_ci'])} | {f(rp['w_minus_b25'], s=True)} "
          f"{ci(rp['w_minus_b25_ci'])} |")
    w("")
    # control
    w("## 6. Control: `d18b_gru_task` on labels permuted within task (three seeds)")
    w("")
    w("| row | seen q.25 [tasks] | seen q.50 [tasks] | unseen q.25 [tasks] | unseen q.50 [tasks] | matched pairs q.25 |")
    w("|---|---|---|---|---|---|")
    for nm in [CTRL] + [f"{CTRL}_seed{s}" for s in range(3)]:
        d = D.get(nm)
        if not d or "panel" not in d:
            continue
        cells = []
        for prot in ("seen", "unseen"):
            m, X = d["panel"]["mean"][prot], d["extra"][prot]
            cells += [f"{m['run25']:.2f} {lvl(X['level_run25_task_ind'], 2)}", f"{m['run50']:.2f} {lvl(X['level_run50_task_ind'], 2)}"]
        w(f"| {nm} | " + " | ".join(cells) + f" | {d['panel']['replicate']['within25']:.2f} |")
    w("")
    # Q55
    w("## 7. Q55 as numbers (seen four-suite mean; mechanical reading)")
    w("")
    w("| part | row | quantity | value [tasks] | registered range | inside / outside |")
    w("|---|---|---|---|---|---|")
    parts = {}
    c = D.get(CTRL)
    if c and "panel" in c:
        m, X = c["panel"]["mean"]["seen"], c["extra"]["seen"]
        for q in ("run25", "run50"):
            ins = 45 <= m[q] <= 55
            parts.setdefault("a", []).append(ins)
            w(f"| (a) | {CTRL} (seed mean) | same-task {q.replace('run', 'q.')} | {m[q]:.2f} "
              f"{lvl(X['level_' + q + '_task_ind'], 2)} | 45 to 55 | {'inside' if ins else 'outside'} |")
    d = D.get("d18b_gru_task")
    if d and "extra" in d:
        X = d["extra"]["seen"]
        v, cc = X["d_run25_stac"], X["d_run25_stac_task_ind"]
        ins = -4 <= v <= 2 and cc[0] <= 0
        parts["b"] = [ins]
        w(f"| (b) | d18b_gru_task (seed mean) | Δ STAC q.25 | {v:+.2f} {ci(cc, 2)} | −4 to +2, task interval including zero or "
          f"below zero (lower end ≤ 0) | {'inside' if ins else 'outside'} |")
        e = D.get("d18b_gru_task_ens")
        if e and "extra" in e:
            X = e["extra"]["seen"]
            w(f"| (b) (not the registered row) | d18b_gru_task_ens | Δ STAC q.25 | {X['d_run25_stac']:+.2f} "
              f"{ci(X['d_run25_stac_task_ind'], 2)} | same | "
              f"{'inside' if (-4 <= X['d_run25_stac'] <= 2 and X['d_run25_stac_task_ind'][0] <= 0) else 'outside'} |")
    d = D.get("d18b_gru_scene")
    if d and "vs_rows" in d:
        y = d["vs_rows"]["d18b_gru_task_rep"]["seen"]
        ins = -2 <= y["d_run25"] <= 2
        parts["c"] = [ins]
        w(f"| (c) | d18b_gru_scene − d18b_gru_task_rep (seed means) | same-task q.25 | {y['d_run25']:+.2f} "
          f"{ci(y['d_run25_task_ind'], 2)} | −2 to +2 | {'inside' if ins else 'outside'} |")
        e = D.get("d18b_gru_scene_ens", {}).get("vs_rows", {}).get("d18b_gru_task_rep_ens")
        if e:
            y = e["seen"]
            w(f"| (c) (not the registered row) | ensembles | same-task q.25 | {y['d_run25']:+.2f} {ci(y['d_run25_task_ind'], 2)} "
              f"| −2 to +2 | {'inside' if -2 <= y['d_run25'] <= 2 else 'outside'} |")
    d = D.get("d18b_stack")
    if d and "extra" in d:
        X = d["extra"]["seen"]
        i1 = -1.5 <= X["d_run25_stac"] <= 1.5
        i2 = X["fr_primary_gbt"] < 2
        parts["d"] = [i1, i2]
        w(f"| (d) | d18b_stack | Δ STAC same-task q.25 | {X['d_run25_stac']:+.2f} {ci(X['d_run25_stac_task_ind'], 2)} | "
          f"−1.5 to +1.5 | {'inside' if i1 else 'outside'} |")
        w(f"| (d) | d18b_stack | frontier Δ vs gate+timer+all_gbt alarm, 3–12 % | {X['fr_primary_gbt']:+.2f} "
          f"{ci(X['fr_primary_gbt_ci'], 2)} | below +2 | {'inside' if i2 else 'outside'} |")
    # DR-E1 (4)
    lines, meet = [], []
    gbt_dec = D["all_gbt"]["extra"]["seen"]["d_dec10_stac"]
    for nm in VARS + ["d18b_gru_task_ens", "d18b_gru_task_rep_ens", "d18b_gru_scene_ens"]:
        d = D.get(nm)
        if not d or "extra" not in d:
            continue
        met, decs = [], []
        for prot in ("seen", "unseen"):
            X, m = d["extra"][prot], d["panel"]["mean"][prot]
            if X["d_run25_stac_task_ind"][0] > 0:
                met.append(f"{prot} same-task q.25 {X['d_run25_stac']:+.2f} {ci(X['d_run25_stac_task_ind'], 2)}")
            if X["d_dec10_stac_ci"][0] > 0:
                if m["lost10"] <= X["ref_lost10_stac"] + 0.5:
                    met.append(f"{prot} dec10 {X['d_dec10_stac']:+.2f} {ci(X['d_dec10_stac_ci'], 2)} (lost10 {m['lost10']:.2f} "
                               f"vs {X['ref_lost10_stac']:.2f})")
                    decs.append(X["d_dec10_stac"])
                else:
                    met.append(f"[{prot} dec10 interval > 0 but not at matched loss: lost10 {m['lost10']:.2f} vs "
                               f"{X['ref_lost10_stac']:.2f}]")
        real = [x for x in met if not x.startswith("[")]
        lines.append((nm, met))
        if real and nm in VARS:
            meet.append((nm, max(decs) if decs else None))
    above = [nm for nm, dv in meet if dv is not None and dv > 3.0]
    parts["e"] = [len(above) == 0]
    w(f"| (e) | the four Q55 variants | meeting DR-E1 (4) with a decision value above all_gbt's +3.0 (all_gbt here: "
      f"{gbt_dec:+.2f}) | meeting the test: {', '.join(n for n, _ in meet) if meet else 'none'}; of them with Δ dec10 > +3.0: "
      f"{', '.join(above) if above else 'none'} | none | {'inside' if not above else 'outside'} |")
    w("")
    w("Summary (mechanical): " + "; ".join(
        f"({k}) " + ("inside" if all(v) else ("outside" if not any(v) else f"{sum(v)} of {len(v)} inside"))
        for k, v in sorted(parts.items())) + ".")
    w("")
    w("**DR-E1 (4), quoted:** \"promotion of a DEPLOYABLE variant (no simulator state, no outcome of other rollouts) to the full "
      "evaluation: the task-level interval of its difference to STAC-Single excludes zero on the seen or unseen four-suite mean "
      "of the same-task AUROC at q = .25, or of the decision value at the 10 % budget at matched loss (realised loss not above "
      "the reference's by more than 0.5 point); at most two per batch\" (read as lower end > 0; same-task intervals with "
      "independent draws per suite).")
    w("")
    w("| row | criteria met |")
    w("|---|---|")
    for nm, met in lines:
        w(f"| {nm} | {'; '.join(met) if met else 'none'} |")
    w("")
    w("Nothing is promoted by this report.")
    w("")
    # length diag
    w("## 8. Diagnostic, NOT part of Q55: is the harness's same-task metric coupled to episode length?")
    w("")
    w(f"Trivial label-free scores through `metrics.pair_sums` / `stat` on the development parts (`scripts/r9b_length_diag.py`): "
      f"'number of calls elapsed' (s_k = k) and 'episode still running at call c' (s_k = 1 at every call the episode has), "
      f"q = .25 / .50, seen and unseen, four suites: all 32 same-task AUROCs equal 50.0: **{LD['all_equal_50']}** (min "
      f"{LD['min']:.6f}, max {LD['max']:.6f}). Reason: the window is calls 0..min(L, c)−1, failures run to the step limit and "
      f"every at-risk success has L ≥ c, so every compared window ends at the same call. For contrast, the POOLED q = .25 "
      f"AUROC of 'calls elapsed' (no at-risk restriction) per cell: " + ", ".join(
          f"{k.replace('|q25', '').replace('libero_', '')} {v['pooled_q25']:.1f}" for k, v in LD["diag"]["calls_elapsed"].items()
          if v["pooled_q25"] is not None) + ". The pooled value is 50 here only because no development success ends before the "
      "q = .25 cut (" + ", ".join(f"{k.replace('libero_', '')}: {v['not_at_risk']} of {v['n_succ']} successes shorter than the cut, "
                                  f"shortest {v['min_len']} calls" for k, v in AR.items() if k.endswith('q25')) + "); at q = .50 the "
      "still-running rule excludes " + ", ".join(f"{k.split('|')[0].replace('libero_', '')} {v['not_at_risk']} of {v['n_succ']}"
                                               for k, v in AR.items() if k.endswith('q50')) + " successes, and the same-task "
      "values stay at 50.0 (`scratch/r9/length_diag_atrisk.json`).")
    w("")
    (OD / "r9b_screen.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
