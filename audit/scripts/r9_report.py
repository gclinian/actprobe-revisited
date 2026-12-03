"""[exp-R9S] Renders results/method_own/r9_screen.md from scratch/r9/panel.pkl (scripts/r9_screen.py --panel) and
scratch/r9/repro.json, scratch/r9/chunkstats_meta.json, scratch/r9/sanity_d19.json. Numbers only; Q54 parts and the
DR-E1 promotion test are read mechanically (no verdict words).

  source env.sh; python -B scripts/r9_report.py --commit HASH
"""
from __future__ import annotations

import argparse
import json
import math
import pickle
import time
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
OD = RUN / "results/method_own"
SUITES = ["libero_10", "libero_spatial", "libero_goal", "libero_object"]
SH = {"libero_10": "L10", "libero_spatial": "spatial", "libero_goal": "goal", "libero_object": "object"}
MAIN = ["stac_single", "all_gbt", "d19_rangenorm_cum", "d19_rangenorm_ema", "d19_pos_cum", "d19_or_rank", "d18_gru_task",
        "d18_gru_task_ens", "d18_gru_scene", "d18_gru_scene_ens", "d18_stack", "d9_gbt_hsmean32", "d9_logit_hsmean32"]
SEEDS = [f"d18_gru_task_seed{s}" for s in range(3)] + [f"d18_gru_scene_seed{s}" for s in range(3)]
SAN = ["sanity_lookup", "sanity_d18_gru_task_shuffled"]
D19 = ["d19_rangenorm_cum", "d19_rangenorm_ema", "d19_pos_cum", "d19_or_rank"]
D18 = ["d18_gru_task", "d18_gru_scene"]
ALLV = D19 + ["d18_gru_task", "d18_gru_scene", "d18_stack", "d9_gbt_hsmean32", "d9_logit_hsmean32"]


def f(x, nd=1, s=False):
    if x is None or isinstance(x, str) or (isinstance(x, float) and not math.isfinite(x)):
        return "–"
    return f"{x:+.{nd}f}" if s else f"{x:.{nd}f}"


def ci(c, nd=1):
    return f"[{c[0]:+.{nd}f}, {c[1]:+.{nd}f}]"


def lvl(c, nd=1):
    return f"[{c[0]:.{nd}f}, {c[1]:.{nd}f}]"


def excl(c):
    return c[0] > 0 or c[1] < 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", default="none")
    a = ap.parse_args()
    R = pickle.load(open(RUN / "scratch/r9/panel.pkl", "rb"))
    D = R["details"]
    rep = json.loads((RUN / "scratch/r9/repro.json").read_text())
    cs = json.loads((RUN / "scratch/r9/chunkstats_meta.json").read_text())
    sd19 = json.loads((RUN / "scratch/r9/sanity_d19.json").read_text()) if (RUN / "scratch/r9/sanity_d19.json").exists() else None
    L = []
    w = L.append
    w("# Round-9 screen of three directions from the reading digest (Q54) — development scenes only ([exp-R9S])")
    w("")
    w(f"Written {time.strftime('%Y-%m-%d %H:%M')} by `scripts/r9_report.py` from `scratch/r9/panel.pkl` (`scripts/r9_screen.py --panel`). "
      f"Code commit of the fits: `9dc96f2` (results commit: {a.commit}). Rule DR-E1 development protocol (`cache/e3/protocol/`, "
      f"lock guard on; 2,160 locked episodes never requested: lock-denied count 0 in every job). No evaluation entry point was run. "
      f"Table rows: `results/method_own/r9_screen.tsv` (columns of `screen.tsv`; their intervals = independent draws per suite); "
      f"full numbers `results/method_own/rows/r9_<row>.json`.")
    w("")
    w("## 1. Definitions read from the harness, and the choices fixed before the first fit")
    w("")
    w("- **STAC-Single** (`featx.stac`, `ownaudit_extra.feats`): score at call k = Σ_{j≤k} tce_j, tce_j = mean over the 40 overlap "
      "steps i and the 7 action dims d of (a_{j−1}[10+i, d] − a_j[i, d])², a_j = executed chunk (row 0 of `chunks_env`, env action "
      "units, float32), tce_0 = 0. Squared error, all dims, cumulative sum; the harness takes the running maximum.")
    w("- **Chunk geometry**: H = 50 steps, R = 10 steps executed per call, D = 7 = [dx, dy, dz, 3 rotation (axis-angle delta), "
      "gripper] (LIBERO delta end-effector pose + gripper; the harness treats dims 0–5 as arm, 6 as gripper). Position dims = 0–2. "
      f"Executed-chunk value ranges over the development episodes: min {[round(x, 2) for x in cs['action_min']]}, "
      f"max {[round(x, 2) for x in cs['action_max']]}.")
    w("- **`all_gbt` features** (58 per call): `stac` (log1p STAC, TCE, running-max TCE, last-3 mean TCE, ACM, exec jerk, exec jump, "
      "cumulative exec jump, instruction gap), `disp` (10 sampled-chunk dispersion features), `prop` (8 proprioceptive), `ev` (18 "
      "proprioceptive grasp events), `time` (k / step limit), hidden state (8 PCA components fitted on the fit part + ‖Δh‖, "
      "cos(h_k, h_{k−1}), cumulative ‖Δh‖, ‖h_k − h_0‖); boosted trees (Newton, ≤ 150 trees, tree count by a scene-held-out third) "
      "from the exact STAC offset log1p(STAC/q) + c.")
    w("- **LightGBM / XGBoost**: neither is installed in `env/` (import fails) → `d18_gbt_pairrank` is **skipped** (no install).")
    w("- Choices (fixed at 09:23 before any fit; JOURNAL `[exp-R9S]` line, commit 9dc96f2):")
    for t in [
        "D19: v_min_d = 5th percentile of the chunk-prefix range (steps 0..39 of the current chunk) over all calls (incl. call 0) "
        "of the fit part, per dim; ŝ_0 = 0; EMA s_{−1} = 0; rank-OR = mid-rank ECDF against the fit-part episodes still running at "
        "call k (the last call index of the longest fit episode is used beyond it); every D19 variant is fitted on label-stripped "
        "fit episodes.",
        "D18 GRU: max_t over the whole trajectory; features = `all_gbt`'s per-call vector, standardised on the fit part and "
        "clipped to ±10; epoch count chosen on the harness's scene-held-out third of the fit part (same-task AUROC q = .25 on its "
        "campaign-1 episodes after every epoch, gain > 1e-4, ≥ 1 epoch), then refit on the whole fit part for that many epochs; "
        "torch seed 1000·s + 100·part (+7 unseen), s ∈ {0, 1, 2}; ensemble = mean over seeds of the seed score z-scored on its "
        "fit-part calls; seed mean = every statistic and bootstrap replicate averaged over the three seed panels.",
        "`d18_gru_scene`: fit part = the harness's (campaign 1, part ≠ j) **plus the campaign-2 LIBERO-10 replicates of the "
        "fit-part scenes** (campaign 1 alone has only seed 0 / seed 1 per scene); scene = exact-replicate set E "
        "(`repset.in_E`); the E-episodes of a scene with both outcomes in the fit part pair only inside that scene, all other "
        "episodes pair inside their task. This variant therefore also sees more LIBERO-10 training episodes than `d18_gru_task`.",
        "`d18_stack`: member = the 3-seed `d18_gru_task` ensemble; `all_stack`'s Stack code unchanged.",
        "D9: PCA (32) of the running mean of the 2,880-d hidden state, fitted on running-mean vectors of fit-part calls "
        "k < ceil(0.50 T_g) (≤ 15,000 rows, standardised by their mean / sd); `d9_logit_hsmean32` features = log1p STAC, TCE, "
        "running-max TCE, last-3 mean TCE + 32 components; logistic C = 1, call weight 1/n_calls × class balance, ≤ 40,000 rows.",
        "Intervals: four-suite task- and scene-level intervals of same-task AUROC with independent draws per suite "
        "(`rep_common.boot_weights(gt, 2000, 20761121 + suite index)`, = `boot_run.py`'s fresh run 0); decision-value and "
        "frontier draws were already per suite in the harness (unchanged); matched pairs = one suite (harness draws).",
        "Readings: 'within 2 points' = |Δ| ≤ 2; 'interval excluding zero' for promotion = lower end > 0; Q54 (b)–(d) read on "
        "the seen four-suite mean; D18 GRU rows by their seed mean (ensemble shown next to it).",
    ]:
        w(f"  - {t}")
    w("")
    w("## 2. Reproduction of the reference rows (before any new variant was fitted)")
    w("")
    for nm in ("stac_single", "all_gbt"):
        r = rep[nm]
        w(f"- `{nm}`: harness `e3_screen.run_variant` + `e3_screen.panel` vs `results/method_own/rows/{nm}.json` (commit "
          f"{r['old_commit']}, same protocol keys md5 {r['keys_md5'] == r['old_protocol_keys_md5']}): {r['panel_numbers']} numbers, "
          f"max |difference| = {r['panel_max_abs_diff']:.3g}{' at ' + r['where'] if r['where'] else ''}; fit infos max |diff| "
          f"{r['infos_max_abs_diff']:.3g}; this driver's scores identical to the harness's: {r['scores_identical_driver_vs_harness']}; "
          f"this driver's panel (coupled draws) vs the json: max |diff| {R['panel_check'][nm]['max_abs_diff_vs_harness_json']:.3g} "
          f"over {R['panel_check'][nm]['n']} numbers.")
    w("")
    w("Reference rows, four-suite mean, registered-style (coupled) against independent-draw intervals:")
    w("")
    w("| row | protocol | same-task q.25 level [tasks] coupled | independent | Δ STAC q.25 [scenes] [tasks] coupled | independent |")
    w("|---|---|---|---|---|---|")
    for nm in ("stac_single", "all_gbt"):
        for p in ("seen", "unseen"):
            X = D[nm]["extra"][p]
            m = D[nm]["panel"]["mean"][p]
            w(f"| {nm} | {p} | {f(m['run25'])} {lvl(X['level_run25_task_cpl'])} | {lvl(X['level_run25_task_ind'])} | "
              f"{f(X['d_run25_stac'], s=True)} {ci(X['d_run25_stac_scene_cpl'])} {ci(X['d_run25_stac_task_cpl'])} | "
              f"{ci(X['d_run25_stac_scene_ind'])} {ci(X['d_run25_stac_task_ind'])} |")
    w("")

    def table(prot):
        w(f"| variant | status | CPU s | same-task q.25 | Δ STAC [scenes] [tasks] | Δ all_gbt [scenes] [tasks] | q.50 | Δ STAC q.50 [tasks] | "
          f"frontier Δ vs gate+timer+STAC alarm [tasks] | frontier Δ vs gate+timer+all_gbt alarm [tasks] | dec10 (lost10) | Δ dec10 STAC [tasks] | "
          f"Δ dec10 all_gbt [tasks] | far sd / max |")
        w("|" + "---|" * 14)
        for nm in MAIN + SEEDS + SAN:
            d = D.get(nm)
            if d is None:
                continue
            mt = d["meta"]
            if "panel" not in d:
                w(f"| {nm} | {mt['status']} | {mt.get('cpu_seconds', '')} |" + " – |" * 11)
                continue
            m, X = d["panel"]["mean"][prot], d["extra"][prot]
            w(f"| {nm} | {mt['status']} | {mt['cpu_seconds']} | {f(m['run25'])} | {f(X['d_run25_stac'], s=True)} "
              f"{ci(X['d_run25_stac_scene_ind'])} {ci(X['d_run25_stac_task_ind'])} | {f(X['d_run25_gbt'], s=True)} "
              f"{ci(X['d_run25_gbt_scene_ind'])} {ci(X['d_run25_gbt_task_ind'])} | {f(m['run50'])} | {f(X['d_run50_stac'], s=True)} "
              f"{ci(X['d_run50_stac_task_ind'])} | {f(X['fr_primary_stac'], s=True)} {ci(X['fr_primary_stac_ci'])} | "
              f"{f(X['fr_primary_gbt'], s=True)} {ci(X['fr_primary_gbt_ci'])} | {f(m['dec10'])} ({f(m['lost10'])}) | "
              f"{f(X['d_dec10_stac'], s=True)} {ci(X['d_dec10_stac_ci'])} | {f(X['d_dec10_gbt'], s=True)} {ci(X['d_dec10_gbt_ci'])} | "
              f"{f(m['far_sd'])} / {f(m['far_max'])} |")
        w("")
    w("## 3. Panel, seen protocol (four-suite mean; development scenes)")
    w("")
    w("Δ = variant − reference on the same episodes; same-task intervals with independent draws per suite (scenes within task / "
      "tasks); decision value and frontier intervals = task bootstrap (per suite, as the harness). dec10 = failing-attempt time "
      "saved at a 10 % lost-success budget (gate + timer + alarm), lost10 = realised lost successes. Frontier = DR-M5 mean over "
      "realised loss 3–12 %. CPU s = fit + scoring of the variant (seeds summed; seed-mean and ensemble rows carry the same total).")
    w("")
    table("seen")
    w("## 4. Panel, unseen protocol (four-suite mean; two tasks per half, realised loss above budget for every row as in round 7)")
    w("")
    table("unseen")
    w("## 5. Per suite (same-task AUROC q = .25 / q = .50; Δ STAC q = .25)")
    w("")
    for prot in ("seen", "unseen"):
        w(f"**{prot}**")
        w("")
        w("| variant | " + " | ".join(f"{SH[s]} q.25 / q.50 (Δ STAC)" for s in SUITES) + " |")
        w("|---|" + "---|" * 4)
        for nm in MAIN + SEEDS + SAN:
            d = D.get(nm)
            if d is None or "panel" not in d:
                continue
            ps = d["extra"][prot]["per_suite"]
            w(f"| {nm} | " + " | ".join(f"{f(ps[s]['run25'])} / {f(ps[s]['run50'])} ({f(ps[s]['d_run25_stac'], s=True)})"
                                        for s in SUITES) + " |")
        w("")
    w("## 6. Matched pairs inside a scene (LIBERO-10 development replicates, exact-replicate set E, seen parts, q = .25)")
    w("")
    w("| variant | within-scene AUROC [scenes] | Δ STAC [scenes] | Δ all_gbt [scenes] | within q.50 | between q.25 | all q.25 | within − between [scenes] |")
    w("|---|---|---|---|---|---|---|---|")
    for nm in MAIN + SEEDS + SAN:
        d = D.get(nm)
        if d is None or "panel" not in d:
            continue
        rp, xr = d["panel"]["replicate"], d["extra"]["rep"]
        w(f"| {nm} | {f(rp['within25'])} {lvl(rp['within25_ci'])} | {f(rp['d_within25'], s=True)} {ci(rp['d_within25_ci'])} | "
          f"{f(xr['d_within25_gbt'], s=True)} {ci(xr['d_within25_gbt_ci'])} | {f(rp['within50'])} | {f(rp['between25'])} | "
          f"{f(rp['all25'])} | {f(rp['w_minus_b25'], s=True)} {ci(rp['w_minus_b25_ci'])} |")
    xr = D["stac_single"]["extra"]["rep"]
    w("")
    w(f"({xr['n_eps_E']} episodes in E, {xr['n_scenes']} scenes, {xr['within25_pairs']} within-scene pairs at q = .25.)")
    w("")
    w("## 7. Fit details")
    w("")
    for nm in ALLV + ["sanity_d18_gru_task_shuffled"]:
        d = D.get(nm)
        if d is None:
            continue
        w(f"- `{nm}`: status {d['meta']['status']}, CPU {d['meta'].get('cpu_seconds')} s, wall {d['meta'].get('wall_seconds')} s; "
          f"fitted on label-stripped episodes: {d.get('strip_fit')}; infos: `{json.dumps(d.get('infos'), default=str)[:900]}`")
    w("")
    # ------------------------------------------------------------------ Q54
    w("## 8. Q54 as numbers (seen four-suite mean; mechanical reading)")
    w("")
    w("| part | row | quantity | value [tasks] | registered range | inside / outside |")
    w("|---|---|---|---|---|---|")
    S = D["stac_single"]["panel"]["mean"]["seen"]["run25"]
    w(f"| (a) | stac_single | same-task q.25 level on these scenes (Q54 says 73.2) | {S:.2f} | – | – |")
    qa = []
    for nm in D19:
        d = D.get(nm)
        if not d or "extra" not in d:
            w(f"| (a) | {nm} | Δ STAC q.25 | not available | | |")
            qa.append(None)
            continue
        X = d["extra"]["seen"]
        v, c = X["d_run25_stac"], X["d_run25_stac_task_ind"]
        ins = abs(v) <= 2 and not c[0] > 0
        qa.append(ins)
        w(f"| (a) | {nm} | Δ STAC q.25 | {v:+.2f} {ci(c, 2)} | −2 ≤ Δ ≤ +2 and not (Δ > 0 with lower end > 0) | "
          f"{'inside' if ins else 'outside'} |")
    qb = []
    for nm in D18 + ["d18_gru_task_ens", "d18_gru_scene_ens", "d18_stack"]:
        d = D.get(nm)
        if not d or "extra" not in d:
            w(f"| (b) | {nm} | Δ STAC q.25 | not available | | |")
            continue
        X = d["extra"]["seen"]
        v, c = X["d_run25_stac"], X["d_run25_stac_task_ind"]
        ins = -3 <= v <= 2 and c[0] <= 0 <= c[1]
        named = nm in D18
        if named:
            qb.append(ins)
        w(f"| (b){'' if named else ' (not the registered row)'} | {nm} | Δ STAC q.25 | {v:+.2f} {ci(c, 2)} | −3 ≤ Δ ≤ +2, interval includes 0 | "
          f"{'inside' if ins else 'outside'} |")
    d = D.get("d9_gbt_hsmean32")
    qc = None
    if d and "extra" in d:
        X = d["extra"]["seen"]
        v1, c1 = X["d_run25_gbt"], X["d_run25_gbt_task_ind"]
        v2, c2 = X["fr_primary_gbt"], X["fr_primary_gbt_ci"]
        i1, i2 = abs(v1) < 1.5, abs(v2) < 2
        qc = i1 and i2
        w(f"| (c) | d9_gbt_hsmean32 | Δ all_gbt same-task q.25 | {v1:+.2f} {ci(c1, 2)} | |Δ| < 1.5 | {'inside' if i1 else 'outside'} |")
        w(f"| (c) | d9_gbt_hsmean32 | frontier Δ vs gate+timer+all_gbt alarm, 3–12 % | {v2:+.2f} {ci(c2, 2)} | |Δ| < 2 | {'inside' if i2 else 'outside'} |")
    qd = []
    for nm in ALLV + ["d18_gru_task_ens", "d18_gru_scene_ens"]:
        d = D.get(nm)
        if not d or "extra" not in d:
            continue
        X = d["extra"]["seen"]
        v, c = X["fr_primary_gbt"], X["fr_primary_gbt_ci"]
        ins = not (v >= 2 and c[0] > 0)
        if nm in ALLV:
            qd.append(ins)
        w(f"| (d) | {nm} | frontier Δ vs gate+timer+all_gbt alarm, 3–12 % | {v:+.2f} {ci(c, 2)} | not (Δ ≥ +2 with lower end > 0) | "
          f"{'inside' if ins else 'outside'} |")
    # DR-E1 promotion test
    prom = []
    lines = []
    for nm in ALLV + ["d18_gru_task_ens", "d18_gru_scene_ens"]:
        d = D.get(nm)
        if not d or "extra" not in d:
            continue
        met = []
        for p in ("seen", "unseen"):
            X, m = d["extra"][p], d["panel"]["mean"][p]
            if X["d_run25_stac_task_ind"][0] > 0:
                met.append(f"{p} same-task q.25 {X['d_run25_stac']:+.2f} {ci(X['d_run25_stac_task_ind'], 2)}")
            matched = m["lost10"] <= X["ref_lost10_stac"] + 0.5
            if X["d_dec10_stac_ci"][0] > 0 and matched:
                met.append(f"{p} dec10 {X['d_dec10_stac']:+.2f} {ci(X['d_dec10_stac_ci'], 2)} (lost10 {m['lost10']:.2f} vs "
                           f"{X['ref_lost10_stac']:.2f})")
            elif X["d_dec10_stac_ci"][0] > 0:
                met.append(f"[{p} dec10 interval > 0 but NOT at matched loss: lost10 {m['lost10']:.2f} vs {X['ref_lost10_stac']:.2f}]")
        real = [x for x in met if not x.startswith("[")]
        lines.append((nm, real, met))
        if real and nm in ALLV:
            prom.append(nm)
    n_e2 = min(2, len(prom))
    w(f"| (e) | all nine fitted variants | number meeting the DR-E1 (4) test (seed-mean rows for the GRUs) | {len(prom)} "
      f"({', '.join(prom) if prom else 'none'}); DR-E2 would promote min(2, n) = {n_e2} | at most one promoted | "
      f"{'inside' if n_e2 <= 1 else 'outside'} |")
    w("")
    w("Summary of parts (mechanical): (a) " + ("inside for all four" if qa and all(x for x in qa) else
                                               f"inside for {sum(bool(x) for x in qa)} of {len(qa)}") +
      "; (b) " + (f"inside for {sum(qb)} of {len(qb)} registered rows") + "; (c) " +
      ("–" if qc is None else ("inside" if qc else "outside")) + f"; (d) inside for {sum(qd)} of {len(qd)}; (e) "
      + ("inside" if n_e2 <= 1 else "outside") + ".")
    w("")
    w("**DR-E1 (4), quoted:** \"promotion of a DEPLOYABLE variant (no simulator state, no outcome of other rollouts) to the full "
      "evaluation: the task-level interval of its difference to STAC-Single excludes zero on the seen or unseen four-suite mean "
      "of the same-task AUROC at q = .25, or of the decision value at the 10 % budget at matched loss (realised loss not above the "
      "reference's by more than 0.5 point); at most two per batch\". All nine variants are deployable (no simulator state; "
      "d19_or_rank uses scores, not outcomes, of the fit-part episodes). Intervals used: same-task = independent draws per suite; "
      "decision value = the harness's per-suite task draws.")
    w("")
    w("| row | criteria met (task-level interval of Δ STAC with lower end > 0) |")
    w("|---|---|")
    for nm, real, met in lines:
        w(f"| {nm} | {'; '.join(met) if met else 'none'} |")
    w("")
    w("Nothing is promoted by this report.")
    w("")
    # sanity
    w("## 9. Sanity checks")
    w("")
    lk = D.get("sanity_lookup", {})
    w(f"- Lookup table (task failure rate of the fit part): same-task AUROC = 50.0 in every suite / protocol / window: "
      f"{lk.get('lookup_50_check')}.")
    sh = D.get("sanity_d18_gru_task_shuffled")
    if sh and "extra" in sh:
        for p in ("seen", "unseen"):
            m, X = sh["panel"]["mean"][p], sh["extra"][p]
            w(f"- `d18_gru_task` with permuted fit-part labels (seed 0), {p}: same-task q.25 {m['run25']:.2f} "
              f"{lvl(X['level_run25_task_ind'], 2)} [tasks], q.50 {m['run50']:.2f} {lvl(X['level_run50_task_ind'], 2)}; "
              f"per suite q.25 " + ", ".join(f"{SH[s]} {X['per_suite'][s]['run25']:.1f}" for s in SUITES) + ".")
    dg = RUN / "scratch/r9/diag_shuffled_nointra.json"
    if dg.exists():
        g = json.loads(dg.read_text())["diag_shuffled_nointra"]
        w(f"  - **The shuffled-label fit is NOT at chance on the seen protocol: it is below 50 with a task interval excluding 50.** "
          f"Diagnostic (not a variant; `scratch/r9/diag_shuffled_nointra.py`): the same shuffled fit with the intra-trajectory "
          f"term switched off gives seen q.25 {g['seen']['run25']:.2f} / q.50 {g['seen']['run50']:.2f}, unseen "
          f"{g['unseen']['run25']:.2f} / {g['unseen']['run50']:.2f}, so L_intra is not the cause. Probable mechanism (not "
          f"proven): with random roles the hinge on WHOLE-TRAJECTORY maxima is active mostly when a high-maximum episode plays "
          f"'success', so it pushes down episodes whose maxima are high; failing episodes run to the step limit (longer "
          f"trajectories, higher maxima), so the score learns to be low in failure-like states. The same length coupling may "
          f"act on the real-label GRU rows (choice 'max over the whole trajectory', fixed before the fit).")
    if sd19:
        w(f"- D19 uses no label: {sd19['summary']}")
    w(f"- D19 uses no test episode: chunk statistics exist only for the {cs['n']} development uids (read after the guard; "
      f"lock-denied {cs['lock_denied']}; TCE recomputed from the raw chunks equals the store's: max |diff| "
      f"{cs['max_abs_tce_vs_store']}); every D19 fit sees only fit-part episodes of the protocol; every screening job asserted "
      f"lock-denied = 0 (panel: {R['denied']}).")
    w(f"- Variant count: {len(ALLV)} fitted (four D19, three D18, two D9) + `d18_gbt_pairrank` skipped = 10 listed (limit 10); "
      "per-seed rows, ensemble rows and the two sanity rows are not variants.")
    w("")
    (OD / "r9_screen.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
