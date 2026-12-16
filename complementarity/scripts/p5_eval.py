"""X3 (EXPLORATORY, addendum C with change-log entries 2 and 4): evaluation of the pi0.5 replication of M4 / M6 / M7.

Order (enforced): `checks` first (checks.json, written BEFORE any pi0.5 comparison is read); `main`, `robust`, `side`
and `supp` refuse to run unless checks.json exists and does not say stop.

  source complementarity/env.sh; export CUDA_VISIBLE_DEVICES=""
  E="$COMP_PY -B complementarity/scripts/p5_eval.py"
  $E checks      # (i) pair counts, (ii) images restored exactly, (iii) the three label controls + change-log entry 4
  $E main        # AUROC of M4, M6, M7 and M7 - M6, M6 - M4, M7 - M4; LSTM and LR; c' = 26, 50 (aligned), 25, 49
  $E robust      # per task, and every difference with one task left out
  $E side        # next to the SmolVLA within-scene LSTM rows of results/06_pairing/paired_contrasts.csv
  $E supp        # NOT pre-specified: cross-scene and same-task pairs (comp.pairing.build_pair_table)

Inputs: the score files of scripts/rq3_eval.py scores under $COMP_WORK/pi05/rq3/scores/<run>/ (runs main, negctl_task,
neg_bern, neg_global; score = running max of the per-call sigmoid over calls 0..min(c', L)-1 of the test-fold model with
the grid configuration chosen on the validation scenes; LR: its single probability). Pairs: ALWAYS the PairSet
comp.p5_data.build_pairs(c') (pi0.5 keys are the same strings as SmolVLA keys; never an integer cutoff).
Statistic: pair value 1 / 0.5 / 0 with tolerance 1e-6, mean over the training seeds per pair, pair-weighted mean;
intervals: comp.pairs bootstrap (2,000 resamples, seed 20261118; 'init' = scenes resampled within task with the
phase-1 weights, 'task' = tasks resampled), percentile 95 % (and 97.5 %). Differences: per pair seed-mean of A minus
seed-mean of B on the same resamples. Per-seed values of a difference are seed-paired: AUROC(A, seed s) - AUROC(B, s).

Mechanical reading of change-log entry 4 (written here before any control score was computed):
  level condition (entry 2): within-task shuffled M6 and M7: 95 % init interval lower end <= 0.5.
  difference condition (entry 2): within-task shuffled M7 - M6: 95 % init interval contains 0.
  rule 1: the pi0.5 difference X - Y (M7 - M6, M6 - M4, M7 - M4) may be read only if the init interval of the
          within-task-shuffled X - Y contains 0. The controls exist at c' = 26 only; the verdict of a difference type
          is applied to that difference at every cutoff and for both probes (stated as such in the documents).
  rules 2 / 3, for every group (M4, M6, M7) whose within-task-shuffled lower end is > 0.5:
          'reproduced' (task-level signal; levels flagged; differences still read under rule 1) if the Bernoulli
          scheme's lower end is > 0.5, or its point estimate lies inside the within-task-shuffled interval or above it;
          otherwise (Bernoulli interval reaches 0.5 AND its point is below the within-task-shuffled interval, i.e. it
          went back towards 0.5) 'leak suspected': stop, no pi0.5 result is read.
  The global-permutation scheme is reported next to the two others; no rule uses it.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):     # shared servers: cap BLAS threads
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import p5_data as PD, pairs as CP  # noqa: E402

OUT = Path(os.environ["COMP_WORK"]) / "out/08_second_policy"
REPO = Path(os.environ["COMP_ROOT"])
TOL = 1e-6
DELTA = 0.03
GROUPS = ("M4", "M6", "M7")
CONTRASTS = (("M7", "M6"), ("M6", "M4"), ("M7", "M4"))
CONTRAST_ROLE = {"M7 - M6": "continued vision", "M6 - M4": "initial image", "M7 - M4": "total vision gain"}
SCHEMES = (("negctl_task", "within-task permutation"), ("neg_bern", "truth-free Bernoulli(p_task)"),
           ("neg_global", "permutation across all tasks"))
CONTROL_C = 26
STATUS = "exploratory (phase 2, addendum C, change-log entries 2 and 4)"
ENTRY4 = ("更動紀錄 4 判讀：1. 差值（M7 − M6、M6 − M4、M7 − M4）要能解讀，條件是任務內打亂後對應差值的區間包含 0。"
          "2. 水準條件未通過時：若不經過真實成敗的標籤也得到同樣偏高的 AUROC，就記為任務層級的訊號而不是外洩，"
          "AUROC 的水準要加註，差值仍可依第 1 點解讀。3. 若任務內打亂偏高、而不經過真實成敗的標籤回到 0.5 附近，"
          "就視為疑似外洩：停止，不解讀任何 π0.5 的結果。")


def log(msg):
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}", flush=True)


def root() -> Path:
    return PD.rq3_root()


def load(run: str, probe: str, group: str, c: int) -> list:
    """[{key: score} per training seed] of one score file (pi0.5 keys)."""
    p = root() / "scores" / run / f"{probe}-{group}-c{c}.npz"
    with np.load(p, allow_pickle=False) as z:
        keys = z["keys"].astype(str)
        assert list(keys) == list(PD.episodes().key.astype(str)), "score file is not in pi0.5 episode order"
        return [dict(zip(keys, z["score"][s].tolist())) for s in range(len(z["seeds"]))]


def stat_row(st: CP.Stat) -> dict:
    r = st.row()
    r.pop("sd_seeds", None)
    return r


def auroc(sc: list, P) -> dict:
    st = CP.evaluate(sc, P, TOL)
    r = stat_row(st)
    ps = st.per_seed or [st.point]
    r.update(seed_min=min(ps), seed_max=max(ps), n_seeds=len(ps))
    return r


def diff(sa: list, sb: list, P) -> dict:
    st = CP.difference(sa, sb, P, tol_a=TOL, tol_b=TOL)
    r = stat_row(st)
    for i in range(3):
        r.pop(f"seed{i}", None)
    A = CP.pair_value_matrix(sa, P, TOL)
    B = CP.pair_value_matrix(sb, P, TOL)
    ps = [float(A[s].mean() - B[s].mean()) for s in range(A.shape[0])] if A.shape == B.shape else [st.point]
    for i, x in enumerate(ps):
        r[f"seed{i}"] = x
    r.update(seed_min=min(ps), seed_max=max(ps), n_seeds=len(ps))
    return r


def contains0(lo, hi) -> bool:
    return bool(lo <= 0.0 <= hi)


def wording(lo: float, hi: float) -> str:
    """Addendum A8: 'improves' only if the 95 % lower bound > 0; otherwise 'cannot be distinguished' and what the upper
    bound excludes relative to delta = 0.03 (an interval wholly below 0 is described as lower)."""
    if lo > 0:
        return "improves (95% lower bound > 0)"
    if hi < 0:
        return "lower (95% upper bound < 0)"
    if hi < DELTA:
        return "cannot be distinguished; upper bound < 0.03 excludes a gain of 0.03 or more"
    return "cannot be distinguished; upper bound >= 0.03, a gain of 0.03 is not excluded"


def read_checks() -> dict:
    p = OUT / "checks.json"
    if not p.exists():
        sys.exit("checks.json missing: run `p5_eval.py checks` first (checks before the comparison)")
    ck = json.loads(p.read_text())
    if ck.get("stop"):
        sys.exit("checks.json says stop (leak suspected under change-log entry 4): no pi0.5 result is read")
    return ck


def dump_json(name, res):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


# ----------------------------------------------------------------------------------------------------------------
def cmd_checks(a):
    res = dict(status=STATUS, written=time.strftime("%Y-%m-%d %H:%M:%S"),
               note="written before any pi0.5 comparison (p5_eval.py main) was computed")
    # (i) pair counts
    pc = {}
    for c in PD.CUTOFFS:
        P = PD.build_pairs(c)
        got = (P.n_pairs, P.n_cells, P.n_tasks)
        pc[str(c)] = dict(n_pairs=got[0], n_scenes=got[1], n_tasks=got[2], expected=list(PD.EXPECTED_PAIRS[c]),
                          match=bool(got == PD.EXPECTED_PAIRS[c]), required=c in (26, 50))
    res["i_pair_counts"] = dict(cutoffs=pc, pass_=bool(all(v["match"] for v in pc.values() if v["required"])),
                                rule="158 pairs / 79 scenes / 10 tasks at c' = 26; 127 / 69 / 9 at c' = 50 "
                                     "(change-log entry 2)")
    # (ii) images restored exactly (data.md section 1; files of the preparation item)
    rs = json.loads((OUT / "render_status.json").read_text())
    fc = json.loads((OUT / "frames_check.json").read_text())
    ok = (rs["episodes"] == 1500 and rs["with_frames"] == 1500 and rs["error_records"] == 0 and not rs["refused_keys"]
          and rs["settle_err_max"] == 0.0 and rs["n_anchored_total"] == 0 and rs["track_qpos_err_max"] <= 1e-6
          and fc["pass"] and fc["n_bad"] == 0 and fc["calls"] == fc["calls_expected"])
    res["ii_images"] = dict(episodes=rs["episodes"], with_frames=rs["with_frames"], refused=len(rs["refused_keys"]),
                            error_records=rs["error_records"], settle_err_max=rs["settle_err_max"],
                            n_anchored_total=rs["n_anchored_total"], track_qpos_err_max=rs["track_qpos_err_max"],
                            frames_check_pass=fc["pass"], calls=fc["calls"], images=fc["images"],
                            source="render_status.json, frames_check.json (docs/experiments/08_second_policy/data.md "
                                   "section 1; audit note 05_audit/p2_x3_prep.md section 2)", pass_=bool(ok))
    # label fingerprints (p5_labels.py fingerprints)
    fp = json.loads((OUT / "label_fingerprints.json").read_text())
    res["label_fingerprints"] = dict(pass_=fp["pass_"], m6_m7_n_params=fp["m6_m7_n_params"],
                                     source="label_fingerprints.json")
    # (iii) label controls
    P = PD.build_pairs(CONTROL_C)
    rows, ctl = [], {}
    for run, label in SCHEMES:
        sc = {g: load(run, "lstm", g, CONTROL_C) for g in GROUPS}
        ctl[run] = dict(label=label, auroc={}, diff={})
        for g in GROUPS:
            r = auroc(sc[g], P)
            ctl[run]["auroc"][g] = r
            rows.append(dict(run=run, scheme=label, kind="auroc", name=g, c=CONTROL_C, **r))
        for x, y in CONTRASTS:
            r = diff(sc[x], sc[y], P)
            ctl[run]["diff"][f"{x} - {y}"] = r
            rows.append(dict(run=run, scheme=label, kind="difference", name=f"{x} - {y}", c=CONTROL_C, **r))
    pd.DataFrame(rows).to_csv(OUT / "label_controls.csv", index=False)
    tw, bn = ctl["negctl_task"], ctl["neg_bern"]
    level = {g: dict(within_task_lo=tw["auroc"][g]["init_lo"], pass_=bool(tw["auroc"][g]["init_lo"] <= 0.5))
             for g in GROUPS}
    entry2 = dict(level_condition_M6_M7=bool(level["M6"]["pass_"] and level["M7"]["pass_"]),
                  difference_condition_M7_M6=contains0(tw["diff"]["M7 - M6"]["init_lo"],
                                                       tw["diff"]["M7 - M6"]["init_hi"]),
                  level_by_group=level)
    rule1 = {k: dict(within_task_lo=v["init_lo"], within_task_hi=v["init_hi"],
                     readable=contains0(v["init_lo"], v["init_hi"])) for k, v in tw["diff"].items()}
    rule23, stop = {}, False
    for g in GROUPS:
        w, b = tw["auroc"][g], bn["auroc"][g]
        if w["init_lo"] <= 0.5:
            rule23[g] = dict(applies=False, verdict="level condition met (lower end <= 0.5)")
            continue
        reproduced = bool(b["init_lo"] > 0.5 or b["point"] >= w["init_lo"])
        verdict = ("reproduced by the truth-free labels: task-level signal, level flagged, differences read under "
                   "rule 1" if reproduced else "leak suspected: within-task elevated, truth-free labels back near 0.5")
        stop = stop or not reproduced
        rule23[g] = dict(applies=True, within_task=[w["point"], w["init_lo"], w["init_hi"]],
                         bernoulli=[b["point"], b["init_lo"], b["init_hi"]], reproduced=reproduced, verdict=verdict,
                         level_flag=reproduced)
    res["iii_label_controls"] = dict(c=CONTROL_C, n_pairs=P.n_pairs, n_scenes=P.n_cells, n_tasks=P.n_tasks,
                                     schemes={k: v for k, v in ctl.items()}, table="label_controls.csv")
    res["entry2_conditions"] = entry2
    res["entry4"] = dict(quoted_rule=ENTRY4, rule1_readable=rule1, rule2_3=rule23,
                         flagged_levels=[g for g, v in rule23.items() if v.get("level_flag")])
    res["stop"] = bool(stop or not res["i_pair_counts"]["pass_"] or not res["ii_images"]["pass_"]
                       or not res["label_fingerprints"]["pass_"])
    dump_json("checks.json", res)
    log(json.dumps(dict(stop=res["stop"], entry2=entry2, rule1=rule1, rule23=rule23), indent=1, default=str))


# ----------------------------------------------------------------------------------------------------------------
def cmd_main(a):
    ck = read_checks()
    readable = {k: v["readable"] for k, v in ck["entry4"]["rule1_readable"].items()}
    flagged = set(ck["entry4"]["flagged_levels"])
    arows, crows = [], []
    for probe in ("lstm", "lr"):
        for c in PD.CUTOFFS:
            P = PD.build_pairs(c)
            role = "aligned" if c in PD.CUTOFFS_ALIGNED else "alignment sensitivity"
            sc = {g: load("main", probe, g, c) for g in GROUPS}
            for g in GROUPS:
                arows.append(dict(probe=probe, c=c, smolvla_c=PD.SMOL_OF[c], env_steps=PD.REPLAN * c, cutoff_role=role,
                                  group=g, level_flag=g in flagged, **auroc(sc[g], P)))
            for x, y in CONTRASTS:
                r = diff(sc[x], sc[y], P)
                crows.append(dict(probe=probe, c=c, smolvla_c=PD.SMOL_OF[c], env_steps=PD.REPLAN * c,
                                  cutoff_role=role, contrast=f"{x} - {y}", role=CONTRAST_ROLE[f"{x} - {y}"],
                                  readable_entry4=readable[f"{x} - {y}"],
                                  status="main" if probe == "lstm" else "direction-check",
                                  wording_A8=wording(r["init_lo"], r["init_hi"]), **r))
    pd.DataFrame(arows).to_csv(OUT / "p5_auroc.csv", index=False)
    pd.DataFrame(crows).to_csv(OUT / "p5_contrasts.csv", index=False)
    # chosen configurations, epochs and validation losses (description)
    rows = []
    for probe in ("lstm", "lr"):
        for c in PD.CUTOFFS:
            for g in GROUPS:
                meta = json.loads((root() / "scores" / "main" / f"{probe}-{g}-c{c}.meta.json").read_text())
                for m in meta:
                    rows.append(dict(probe=probe, c=c, group=g, fold=m["fold"], seed=m["seed"], chosen=m["chosen"],
                                     val_loss=m["chosen_val_loss"], best_epoch=m.get("best_epoch"), C=m.get("C"),
                                     n_params=m.get("n_params"), train_time_s_sum=float(np.sum(m["train_time_s"]))))
    pd.DataFrame(rows).to_csv(OUT / "p5_models.csv", index=False)
    log(pd.DataFrame(crows)[["probe", "c", "contrast", "point", "init_lo", "init_hi"]].to_string())


def cmd_robust(a):
    read_checks()
    prow, lrow = [], []
    for c in PD.CUTOFFS_ALIGNED + PD.CUTOFFS_SENS:
        P = PD.build_pairs(c)
        sc = {g: load("main", "lstm", g, c) for g in GROUPS}
        V = {g: CP.pair_value_matrix(sc[g], P, TOL).mean(0) for g in GROUPS}
        tasks = sorted(set(P.task.tolist()))
        for t in tasks:
            m = P.task == t
            r = dict(c=c, task=t, n_pairs=int(m.sum()), n_scenes=int(len(set(P.gi[m].tolist()))),
                     share_of_pairs=float(m.mean()))
            for g in GROUPS:
                r[g] = float(V[g][m].mean())
            for x, y in CONTRASTS:
                r[f"{x} - {y}"] = float((V[x] - V[y])[m].mean())
            prow.append(r)
        for t in [None] + tasks:
            Q = P if t is None else P.subset(P.task != t)
            for x, y in CONTRASTS:
                r = diff(sc[x], sc[y], Q)
                lrow.append(dict(c=c, left_out=t or "(none)", contrast=f"{x} - {y}", **r))
    pd.DataFrame(prow).to_csv(OUT / "p5_per_task.csv", index=False)
    pd.DataFrame(lrow).to_csv(OUT / "p5_leave_one_task_out.csv", index=False)
    log(f"per task {len(prow)} rows, leave-one-task-out {len(lrow)} rows")


def cmd_side(a):
    read_checks()
    sm = pd.read_csv(REPO / "results/06_pairing/paired_contrasts.csv")
    sm = sm[(sm.pairing == "within-scene") & (sm.probe == "lstm") & (sm.status == "main")]
    p5 = pd.read_csv(OUT / "p5_contrasts.csv")
    p5 = p5[(p5.probe == "lstm")]
    rows = []
    for c5 in PD.CUTOFFS:
        cs = PD.SMOL_OF[c5]
        for x, y in CONTRASTS:
            q = f"{x} - {y}"
            s = sm[(sm.cutoff == cs) & (sm.quantity == q)].iloc[0]
            p = p5[(p5.c == c5) & (p5.contrast == q)].iloc[0]
            same_dir = bool(np.sign(s.point) == np.sign(p.point))
            overlap = bool(max(s.init_lo, p.init_lo) <= min(s.init_hi, p.init_hi))
            rows.append(dict(contrast=q, role=CONTRAST_ROLE[q], smolvla_c=cs, pi05_c=c5, env_steps=10 * cs,
                             pi05_env_steps=PD.REPLAN * c5,
                             cutoff_role="aligned" if c5 in PD.CUTOFFS_ALIGNED else "alignment sensitivity",
                             smolvla_point=s.point, smolvla_lo=s.init_lo, smolvla_hi=s.init_hi,
                             smolvla_width=s.init_hi - s.init_lo, smolvla_n_pairs=int(s.n_pairs),
                             smolvla_n_scenes=int(s.n_scenes), smolvla_wording=wording(s.init_lo, s.init_hi),
                             pi05_point=p.point, pi05_lo=p.init_lo, pi05_hi=p.init_hi, pi05_width=p.init_hi - p.init_lo,
                             pi05_task_lo=p.task_lo, pi05_task_hi=p.task_hi, pi05_n_pairs=int(p.n_pairs),
                             pi05_n_scenes=int(p.n_cells), pi05_wording=wording(p.init_lo, p.init_hi),
                             pi05_readable_entry4=bool(p.readable_entry4), same_direction=same_dir,
                             intervals_overlap=overlap, replicates=bool(same_dir and overlap),
                             source_smolvla="results/06_pairing/paired_contrasts.csv (within-scene, lstm, main)"))
    pd.DataFrame(rows).to_csv(OUT / "side_by_side.csv", index=False)
    log(pd.DataFrame(rows)[["contrast", "pi05_c", "smolvla_point", "pi05_point", "same_direction",
                            "intervals_overlap"]].to_string())


def cmd_supp(a):
    """NOT pre-specified: within-, cross-scene and same-task pairs of addendum A2 on pi0.5 (comp.pairing, unchanged)."""
    read_checks()
    from comp import pairing as PR
    ef = PD.episode_frame()
    kix = {k: i for i, k in enumerate(ef.key)}
    rows, cov = [], []
    for c in PD.CUTOFFS_ALIGNED:
        T = PR.build_pair_table(ef, c, n_scenes_total=500)
        W = T.pairing("within")
        P = PD.build_pairs(c)
        assert np.array_equal(W.f_key.astype(str), P.f_key.astype(str)) and np.array_equal(W.gf, P.gi)
        for probe in ("lstm", "lr"):
            S = {}
            for g in GROUPS:
                sc = load("main", probe, g, c)
                arr = np.full((len(sc), len(ef)), np.nan)
                for s, d in enumerate(sc):
                    for k, v in d.items():
                        arr[s, kix[k]] = v
                S[g] = arr
            for name in ("within", "cross", "same_task", "cross_restricted"):
                Tn = T.pairing(name)
                est = {g: PR.estimate(PR.pair_values_seeds(S[g], Tn), Tn) for g in GROUPS}
                for g in GROUPS:
                    rows.append(dict(c=c, probe=probe, pairing=PR.PAIRING_LABEL[name], quantity=g, **est[g].row(),
                                     status="not pre-specified"))
                for x, y in CONTRASTS:
                    rows.append(dict(c=c, probe=probe, pairing=PR.PAIRING_LABEL[name], quantity=f"{x} - {y}",
                                     **(est[x] - est[y]).row(), status="not pre-specified"))
        for name in ("within", "cross", "same_task"):
            Tn = T.pairing(name)
            cov.append(dict(c=c, pairing=PR.PAIRING_LABEL[name], n_pairs=Tn.n_pairs, n_scenes=Tn.n_scenes,
                            n_tasks=Tn.n_tasks))
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "supp_pairing.csv", index=False)
    pd.DataFrame(cov).to_csv(OUT / "supp_pairing_coverage.csv", index=False)
    # consistency: the within-scene rows equal p5_contrasts / p5_auroc (same pairs, same resamples)
    p5 = pd.read_csv(OUT / "p5_contrasts.csv")
    w = df[(df.pairing == "within-scene") & df.quantity.str.contains(" - ")]
    mx = 0.0
    for r in w.itertuples():
        q = p5[(p5.probe == r.probe) & (p5.c == r.c) & (p5.contrast == r.quantity)].iloc[0]
        mx = max(mx, abs(q.point - r.point), abs(q.init_lo - r.init_lo), abs(q.init_hi - r.init_hi))
    dump_json("supp_pairing_check.json", dict(max_abs_diff_within_vs_main=mx, pass_=bool(mx < 1e-12),
                                              status="not pre-specified"))
    log(f"supp rows {len(df)}; within-scene vs main max |diff| {mx:.2e}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["checks", "main", "robust", "side", "supp"])
    a = ap.parse_args()
    {"checks": cmd_checks, "main": cmd_main, "robust": cmd_robust, "side": cmd_side, "supp": cmd_supp}[a.cmd](a)


if __name__ == "__main__":
    main()
