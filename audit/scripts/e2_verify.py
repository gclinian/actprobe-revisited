"""[exp-E2] Step 1 verification: the E2 data and metric layer (src/method_safe) reproduces the round-4 rows from their
saved scores. Reads only saved round-4 outputs (no fitting). The val_seen / val_unseen numbers printed here are the
already-published round-4 baseline numbers (results/safe_own/g4_*), recomputed; no E2 method is scored.
Usage: CUDA_VISIBLE_DEVICES= python -B scripts/e2_verify.py
Output: results/method_safe/e2_verification.md, results/method_safe/e2_verification.json"""
import json
import os
import sys
import time

os.environ["CUDA_VISIBLE_DEVICES"] = ""
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from method_safe import data as D, metrics as M, saved as S  # noqa: E402

t0 = time.time()
OUT = D.RUN / "results/method_safe"
OUT.mkdir(parents=True, exist_ok=True)
E = D.episodes()
SPL = ["val_seen", "val_unseen"]

# --- reference values (round 4)
R4 = {
    "safe_lstm": D.RUN / "results/safe_own/g4_lstm/g4_per_seed.csv",
    "safe_mlp": D.RUN / "results/safe_own/g4_mlp_selected/g4_per_seed.csv",
    "mahala": D.RUN / "results/safe_own/g4_mahala_selected/g4_per_seed.csv",
}
CFG = {"safe_lstm": "lstm_encoded_mean", "safe_mlp": "indep_pre_logits_1.0_lr1e-4_reg1e-2",
       "mahala": "embed-mahala_pre_logits_mean_cumsumfalse"}
rows = []
checks = []


def chk(name, a, b, tol=1e-9):
    ok = (np.isnan(a) and np.isnan(b)) or abs(a - b) <= tol
    checks.append(dict(check=name, mine=a, round4=b, absdiff=abs(a - b) if not np.isnan(a) else 0.0, ok=bool(ok)))
    return ok


# --- split identical to round-4 saved idx lists, T identical
for s in D.SEEDS:
    sp = D.split(s)
    z = np.load(S.BASELINES["safe_lstm"] / f"scores_seed{s}.npz")
    for k in ["train", "val_seen", "val_unseen"]:
        checks.append(dict(check=f"split seed{s} {k} == round-4 saved order", mine=len(sp[k]),
                           round4=len(z[f"{k}_idx"]), absdiff=0.0, ok=bool(list(z[f"{k}_idx"]) == sp[k])))

g3 = json.load(open(D.RUN / "results/safe_own/g3_pi0fast.json"))
for t, T in g3["task_min_step"].items():
    mine = {e["task_int"]: e["T"] for e in E.values()}[int(t)]
    chk(f"task_min_step task {t}", float(mine), float(T))

# --- STAC from the data layer == round-4 STAC (G4 used SAFE's compute_stac_metrics_single on the stored actions)
for name in ["safe_lstm", "safe_mlp", "mahala"]:
    ref = pd.read_csv(R4[name])
    ref = ref[ref.config == CFG[name]]
    for s in D.SEEDS:
        sc = S.load_scores(S.BASELINES[name], s)
        sp = D.split(s)
        ids = {k: sp[k] for k in SPL}
        pap = M.paper(ids, {k: [sc[k][i] for i in sp[k]] for k in SPL}, "x")
        st_pap = M.paper(ids, {k: [E[i]["stac"] for i in sp[k]] for k in SPL}, "st")
        trfr = {}
        for i in sp["train"]:
            trfr.setdefault(E[i]["task_id"], []).append(E[i]["label"])
        for k in SPL:
            r = ref[(ref.seed == s) & (ref.split == k)].iloc[0]
            eps = [E[i] for i in sp[k]]
            scs = [sc[k][i] for i in sp[k]]
            y = np.array([e["label"] for e in eps]); tk = np.array([e["task_id"] for e in eps])
            v = M.cut_safe(scs, eps)
            w = M.within_safecut(v, y, tk)[0]
            vst = M.cut_safe([e["stac"] for e in eps], eps)
            chk(f"{name} s{s} {k} paper", pap[k], r["a_falert_early_recomputed"])
            chk(f"{name} s{s} {k} pooled(cut) == SAFE fn", M.pooled_auc(v, y), pap[k], 1e-12)
            chk(f"{name} s{s} {k} same-task @SAFE cut", w, r["c_within_pairweighted"])
            chk(f"{name} s{s} {k} STAC paper", st_pap[k], r["e_stac_pooled"])
            chk(f"{name} s{s} {k} STAC same-task @SAFE cut", M.within_safecut(vst, y, tk)[0], r["e_stac_within"])
            if k == "val_seen":
                lk = np.array([np.mean(trfr[t]) for t in tk])
                lk_pap = M.paper({k: sp[k]}, {k: [np.full(e["length"], lk[j]) for j, e in enumerate(eps)]}, "lk")[k]
                chk(f"{name} s{s} lookup table paper", lk_pap, r["b_task_prior_train"])
            # functional CP (calibrated on val_seen successes, as round 4 / SAFE)
            cal = [sc["val_seen"][i] for i in sp["val_seen"] if E[i]["label"] == 0]
            det = M.fcp_alarm(cal, scs, eps, s)
            chk(f"{name} s{s} {k} FCP false-alarm rate (alpha .2)", float(det[y == 0].mean()), r["f_far_overall"])
            rows.append(dict(detector=name, seed=s, split=k, paper=pap[k], same_task_safecut=w,
                             run_q25=M.run_q(scs, eps, 0.25, snap=True), run_q50=M.run_q(scs, eps, 0.50, snap=True),
                             fcp_far=float(det[y == 0].mean()), fcp_tpr=float(det[y == 1].mean())))
    # consistency score and lookup rows once (same in every file)
    if name == "safe_lstm":
        for s in D.SEEDS:
            sp = D.split(s)
            trfr = {}
            for i in sp["train"]:
                trfr.setdefault(E[i]["task_id"], []).append(E[i]["label"])
            for k in SPL:
                eps = [E[i] for i in sp[k]]
                y = np.array([e["label"] for e in eps]); tk = np.array([e["task_id"] for e in eps])
                scs = [e["stac"] for e in eps]
                pap = M.paper({k: sp[k]}, {k: scs}, "st")[k]
                cal = [E[i]["stac"] for i in sp["val_seen"] if E[i]["label"] == 0]
                det = M.fcp_alarm(cal, scs, eps, s)
                rows.append(dict(detector="consistency (STAC-Single, SAFE impl.)", seed=s, split=k, paper=pap,
                                 same_task_safecut=M.within_safecut(M.cut_safe(scs, eps), y, tk)[0],
                                 run_q25=M.run_q(scs, eps, 0.25), run_q50=M.run_q(scs, eps, 0.50),
                                 fcp_far=float(det[y == 0].mean()), fcp_tpr=float(det[y == 1].mean())))
                if k == "val_seen":
                    lk = [np.full(e["length"], np.mean(trfr[e["task_id"]])) for e in eps]
                    rows.append(dict(detector="lookup table (train failure rate)", seed=s, split=k,
                                     paper=M.paper({k: sp[k]}, {k: lk}, "lk")[k],
                                     same_task_safecut=M.within_safecut(M.cut_safe(lk, eps), y, tk)[0],
                                     run_q25=M.run_q(lk, eps, 0.25), run_q50=M.run_q(lk, eps, 0.50),
                                     fcp_far=float("nan"), fcp_tpr=float("nan")))

df = pd.DataFrame(rows)
cd = pd.DataFrame(checks)
agg = df.groupby(["detector", "split"])[["paper", "same_task_safecut", "run_q25", "run_q50", "fcp_far"]].mean().reset_index()
lines = ["# E2 verification: data / metric layer against round 4 (saved scores; no fitting, no E2 method scored)", "",
         f"Generated by scripts/e2_verify.py in {time.time() - t0:.0f} s. Checks: {int(cd.ok.sum())} of {len(cd)} passed "
         f"(tolerance 1e-9 on AUROCs / rates; split membership and order compared to the saved round-4 index lists).",
         "", "## Recomputed rows (seed means, %; these are round 4's already-reported baseline numbers)", "",
         "| detector | split | SAFE metric | same-task @ SAFE cut (round 4) | same-task still-running q .25 | q .50 | FCP false alarms (alpha .2) |",
         "|---|---|---|---|---|---|---|"]
for _, r in agg.iterrows():
    lines.append(f"| {r.detector} | {r.split} | {100*r.paper:.2f} | {100*r.same_task_safecut:.2f} | {100*r.run_q25:.2f} | "
                 f"{100*r.run_q50:.2f} | {'' if np.isnan(r.fcp_far) else f'{100*r.fcp_far:.1f}'} |")
lines += ["", "Round-4 reference (seed means): SAFE-LSTM 92.68 / 83.68, same-task 82.64 / 60.37, FCP 15.1 / 30.8; SAFE-MLP "
          "90.14 / 80.21, same-task 72.23 / 55.53; Mahalanobis 93.59 / 83.85, same-task 84.93 / 66.62; lookup table 84.62; "
          "STAC-Single 83.71 / 77.49, same-task 81.59 / 74.45.", "",
          "## Failed checks", ""]
bad = cd[~cd.ok]
lines += ["none"] if bad.empty else [bad.to_string(index=False)]
lines += ["", "## All checks", "", "```", cd.to_string(index=False), "```"]
(OUT / "e2_verification.md").write_text("\n".join(lines) + "\n")
json.dump(dict(rows=rows, checks=checks), open(OUT / "e2_verification.json", "w"), indent=1, default=float)
print("\n".join(lines[:30]))
print(f"{int(cd.ok.sum())}/{len(cd)} checks ok; {time.time() - t0:.0f} s")
