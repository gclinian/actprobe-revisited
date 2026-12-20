"""V4 diagnostics, track R (PLAN_1223_V4_DIAG.md section 5): POST HOC, EXPLORATORY, DESCRIBED ONLY.

Written after the V4 results were seen. Nothing here changes a V4 number or reading. CPU only; it never imports
v4_reap_common (that module creates cache folders inside the E2 work area at import time) and never writes into
$COMP_WORK/v4/e2 (read only). Outputs go to $COMP_WORK/out/final_1223_v4/diagnostics/reap/.

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_diag_reap.py facts       # section 5.1
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_diag_reap.py aggregate   # section 5.2
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_diag_reap.py perm_eval   # section 5.3

facts      Arithmetic on the fold-0 split files and labels (no model): how the permuted label reaches the stage-1 and
           stage-2 targets, the class weights, the calibration half and the selection half; which quantities still
           come from the real episode (n_calls, stored calls L). Also checks the stored class_lambdas.json of the
           true-label and permuted-label fold-0 seed-0 runs against a recomputation. -> facts.json
aggregate  Per-call stage-2 sigmoid scores kept by v4_reap_score.py / v4_reap_perm.py score
           ($COMP_WORK/v4/e2/scores/{test_f<f>_s<s>,perm_test_f0_s0}.npz, read only). First reproduces with max the
           rows V4-E2-REAP, -S0, -S1, -S2, -PERM-F0S0, -TRUE-F0S0 of table_e2.csv (value and interval; and the stored
           episode scores score_c25 bit for bit), then gives the same quantities for last (call 24) and mean
           (calls 0..24), same pairs, same pair rule (tol 1e-6), same bootstrap (comp.pairs, seed 20261118, 'init').
           -> aggregation.csv (ids VD-REAP-...), aggregation_checks.json, percall_profile.csv (descriptive)
perm_eval  Section 5.3 (only if it was launched): permuted-label seed-0 models of folds 1-4 trained and scored with
           complementarity/scripts/v4_diag_reap_perm.py, next to the true-label seed-0 model of the same fold, on the
           pairs of the 815 whose scene is in that test fold. Refuses unless every planned fold has its score file.
           Also a descriptive per-call profile per fold (same definition as percall_profile.csv) and checks that
           fold 0 reproduces V4-E2-PERM-F0S0 / V4-E2-TRUE-F0S0 of table_e2.csv and the fold-0 percall_profile.csv.
           -> perm_folds.csv, perm_folds_profile.csv, perm_folds_checks.json
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import pairs as CP, rq3_data as RD, v4_train as V4T  # noqa: E402

C25 = 25
TOL = 1e-6
FOLDS = (0, 1, 2, 3, 4)
SEEDS = (0, 1, 2)
NAME = "smolvla_l10"
STATUS = ("post hoc, exploratory (V4 diagnostics, PLAN_1223_V4_DIAG.md section 5.2), after the V4 results were "
          "seen; described only, no reading")
AGGS = ("max", "last", "mean")
AGG_DEF = {"max": "max of the per-call stage-2 sigmoid over calls 0..24 (the E2 score)",
           "last": "per-call stage-2 sigmoid at call 24",
           "mean": "mean of the per-call stage-2 sigmoid over calls 0..24"}


def e2() -> Path:
    return RD.work_dir() / "v4" / "e2"


def out_root() -> Path:
    # V4D_REAP_OUT: only for program tests of uncommitted code (scratch folder); results come from the default
    p = Path(os.environ.get("V4D_REAP_OUT") or RD.work_dir() / "out" / "final_1223_v4" / "diagnostics" / "reap")
    p.mkdir(parents=True, exist_ok=True)
    return p


def repo() -> Path:
    return Path(os.environ["COMP_REPO"])


def git_head() -> str:
    try:
        return subprocess.run(["git", "-C", str(repo()), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def wjson(p: Path, obj) -> None:
    p.write_text(json.dumps(obj, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)) + "\n")


def progress_label(result: int, frame: int, length: int) -> float:
    """Same as reap.data.preprocessing.progress_label and v4_reap_common.progress_label (official target)."""
    return 0.0 if result == 1 else float(np.clip(frame / max(length - 1, 1), 0, 1))


def class_lambdas(results: np.ndarray) -> dict:
    """Same formula as reap.data.preprocessing.class_lambdas."""
    s = int(np.count_nonzero(results == 1))
    f = int(np.count_nonzero(results == 0))
    n = s + f
    return {"lambda_success": n / s, "lambda_fail": n / f, "success_frames": s, "failure_frames": f}


def permuted_result(d, fold: int, seed: int) -> np.ndarray:
    """Same as v4_reap_perm.permuted_result (official convention 1 = success), re-implemented without importing it."""
    sp = RD.make_split(d, fold)
    y = V4T.fit_labels_v4(d, sp, "perm", seed)
    res = (1 - d.fail).astype(np.int64)
    fit = np.concatenate([sp.train, sp.val])
    res[fit] = (1 - y[fit]).astype(np.int64)
    return res


# ================================================================================================== facts (5.1)
def cmd_facts(_a) -> None:
    d = RD.load_dataset()
    L, n_calls = d.L.astype(np.int64), d.n_calls.astype(np.int64)
    true_res = (1 - d.fail).astype(np.int64)
    fold, seed = 0, 0
    perm_res = permuted_result(d, fold, seed)
    ids = {}
    for tag, sub in (("true", "data"), ("perm", "data_perm")):
        fd = e2() / sub / f"fold{fold}"
        ids[tag] = {n: np.array(json.loads((fd / f"{n}.json").read_text()), np.int64)
                    for n in ("train", "calibration", "validation", "test")}
    F = {"status": "post hoc, exploratory, described only (PLAN_1223_V4_DIAG.md section 5.1)", "fold": fold,
         "seed": seed, "code_commit": git_head()}
    # ---- split files under permuted labels
    sp = RD.make_split(d, fold)
    F["train_rows_equal"] = bool(np.array_equal(ids["true"]["train"], ids["perm"]["train"]))
    F["test_rows_equal"] = bool(np.array_equal(ids["true"]["test"], ids["perm"]["test"]))
    F["validation_rows_equal"] = bool(np.array_equal(ids["true"]["validation"], ids["perm"]["validation"]))
    F["test_rows_true_result_unchanged"] = bool(np.array_equal(perm_res[sp.test], true_res[sp.test]))
    cal_cells_true = np.unique(d.cell_id[ids["true"]["calibration"]])
    for tag, res in (("true", true_res), ("perm", perm_res)):
        cal = ids[tag]["calibration"]
        F[f"calibration_{tag}"] = {
            "episodes": int(len(cal)), "calls": int(L[cal].sum()),
            "all_labelled_success": bool(np.all(res[cal] == 1)),
            "true_failures_inside": int(d.fail[cal].sum()),
            "L_by_true_outcome": {o: {"episodes": int((d.fail[cal] == k).sum()),
                                      "L_mean": float(L[cal][d.fail[cal] == k].mean()) if (d.fail[cal] == k).any() else None}
                                  for o, k in (("success", 0), ("failure", 1))},
            "score_horizon_official": int(max(1, np.floor(np.quantile(L[cal], 0.1)))),
            "reference_length_official": float(L[cal].mean())}
    # recompute the permuted calibration file: successes (permuted) of the same calibration cells
    # the calibration cells do not depend on the labels: same draw as v4_reap_common.reap_split
    # (default_rng([20261219, fold]), per task half of the sorted validation cells); only the episodes kept in them
    # do: successes under the labels in use. Recompute both files from the cells.
    rng = np.random.default_rng([20261219, fold])
    cell_task = {int(c): int(t) for c, t in zip(d.cell_id, d.task_id)}
    cal_cells = []
    for t in range(d.n_tasks):
        cs = np.array(sorted(int(c) for c in sp.val_cells if cell_task[int(c)] == t))
        if len(cs) >= 2:
            cal_cells.extend(int(x) for x in rng.choice(cs, size=len(cs) // 2, replace=False))
    cal_cells = np.array(sorted(cal_cells), np.int64)
    for tag, res in (("true", true_res), ("perm", perm_res)):
        rec = np.flatnonzero(np.isin(d.cell_id, cal_cells) & (res == 1))
        F[f"calibration_{tag}_file_equals_recomputed"] = bool(np.array_equal(rec, np.sort(ids[tag]["calibration"])))
    sel_cells = np.setdiff1d(sp.val_cells, cal_cells)
    F["selection_file_equals_recomputed"] = bool(np.array_equal(np.flatnonzero(np.isin(d.cell_id, sel_cells)),
                                                                np.sort(ids["perm"]["validation"])))
    F["calibration_cells"] = int(len(cal_cells))
    F["calibration_cells_with_a_true_success"] = int(len(cal_cells_true))
    F["calibration_cells_with_a_permuted_success"] = int(len(np.unique(d.cell_id[ids["perm"]["calibration"]])))
    sel = ids["perm"]["validation"]
    F["selection_half"] = {
        "episodes": int(len(sel)), "calls": int(L[sel].sum()),
        "failures_true": int(d.fail[sel].sum()), "failures_perm": int((perm_res[sel] == 0).sum()),
        "labels_changed": int((perm_res[sel] != true_res[sel]).sum()),
        "L_by_true_outcome": {o: {"episodes": int((d.fail[sel] == k).sum()),
                                  "L_mean": float(L[sel][d.fail[sel] == k].mean()),
                                  "L_lt_25": int(((d.fail[sel] == k) & (L[sel] < 25)).sum())}
                              for o, k in (("success", 0), ("failure", 1))}}
    # ---- training rows: per (permuted label, true outcome) group
    tr = ids["perm"]["train"]

    def group_table(res):
        rows = []
        for lab_name, lab in (("labelled_failure", 0), ("labelled_success", 1)):
            for o_name, o in (("true_failure", 1), ("true_success", 0)):
                m = tr[(res[tr] == lab) & (d.fail[tr] == o)]
                det_t, pred_t, n_pred, n_target_one = [], [], 0, 0
                for r in m:
                    for k in range(int(L[r])):
                        det_t.append(progress_label(lab, k, int(n_calls[r])))
                        # predictor training rule of v4_reap_common.CallDataset (predictor_train=True)
                        if k + 1 >= L[r] and k != n_calls[r] - 1:
                            continue
                        kf = min(k + 1, int(n_calls[r]) - 1)
                        t = progress_label(lab, kf, int(n_calls[r]))
                        pred_t.append(t)
                        n_target_one += int(t == 1.0)
                        n_pred += 1
                rows.append({"label": lab_name, "true": o_name, "episodes": int(len(m)),
                             "detector_samples": int(L[m].sum()), "predictor_samples": n_pred,
                             "n_calls_min": int(n_calls[m].min()) if len(m) else None,
                             "n_calls_median": float(np.median(n_calls[m])) if len(m) else None,
                             "n_calls_max": int(n_calls[m].max()) if len(m) else None,
                             "episodes_L_lt_25": int((L[m] < 25).sum()),
                             "episodes_ended_within_25_calls": int((n_calls[m] <= 25).sum()),
                             "detector_target_mean": float(np.mean(det_t)) if det_t else None,
                             "predictor_target_mean": float(np.mean(pred_t)) if pred_t else None,
                             "predictor_samples_with_target_1": n_target_one})
        return rows

    F["train_groups_perm"] = group_table(perm_res)
    F["train_groups_true"] = group_table(true_res)
    F["train_calls_total"] = int(L[tr].sum())
    F["class_weight_samples_official"] = 50000
    F["all_train_calls_used_for_lambdas"] = bool(L[tr].sum() <= 50000)
    # ---- class lambdas: recomputation vs stored files
    lam = {}
    for tag, res, sub in (("true", true_res, "runs"), ("perm", perm_res, "runs_perm")):
        calls_res = np.concatenate([[int(res[r])] * int(L[r]) for r in tr])
        rec = class_lambdas(calls_res)
        stored = {}
        for st in ("detector", "predictor"):
            p = e2() / sub / f"fold{fold}" / "runs" / NAME / f"seed{seed}" / st / "class_lambdas.json"
            stored[st] = json.loads(p.read_text())
        lam[tag] = {"recomputed": rec, "stored": stored,
                    "equal": all(stored[st] == rec for st in stored)}
    F["class_lambdas"] = lam
    # ---- weight share of the BCE by group (sum of class weights over detector samples)
    for tag, res in (("perm", perm_res),):
        lm = lam[tag]["recomputed"]
        tot = {}
        for g in F[f"train_groups_{tag}"]:
            w = lm["lambda_fail"] if g["label"] == "labelled_failure" else lm["lambda_success"]
            tot[f"{g['label']}|{g['true']}"] = w * g["detector_samples"]
        s = sum(tot.values())
        F[f"detector_bce_weight_share_{tag}"] = {k: v / s for k, v in tot.items()}
    # ---- stored labels summary of the leak check (read only) is consistent with this recomputation
    lab = json.loads((RD.work_dir() / "out" / "final_1223_v4" / "e2" / "perm" / "labels_f0_s0.json").read_text())
    F["labels_f0_s0_json_reap_train"] = lab.get("reap_train")
    F["labels_f0_s0_json_reap_calibration"] = lab.get("reap_calibration")
    F["labels_f0_s0_json_reap_validation"] = lab.get("reap_validation")
    ok = (lab["reap_calibration"]["episodes"] == F["calibration_perm"]["episodes"]
          and lab["reap_calibration"]["failures_true"] == F["calibration_perm"]["true_failures_inside"]
          and lab["reap_validation"]["failures_perm"] == F["selection_half"]["failures_perm"])
    F["labels_json_consistent"] = bool(ok)
    # ---- 815 pairs: stored calls of both ends
    P = CP.build_pairs(C25)
    kix = d.key_index()
    fr = np.array([kix[k] for k in P.f_key])
    sr = np.array([kix[k] for k in P.s_key])
    F["pairs_815"] = {"n_pairs": len(P), "fail_end_L_eq_25": int((L[fr] == 25).sum()),
                      "success_end_L_eq_25": int((L[sr] == 25).sum()),
                      "fail_end_n_calls": {"min": int(n_calls[fr].min()), "max": int(n_calls[fr].max())},
                      "success_end_n_calls": {"min": int(n_calls[sr].min()), "median": float(np.median(n_calls[sr])),
                                              "max": int(n_calls[sr].max())}}
    F["dataset_L_max"] = int(L.max())
    F["dataset_L_eq_min_n_calls_25"] = bool(np.array_equal(L, np.minimum(n_calls, 25)))
    wjson(out_root() / "facts.json", F)
    print(json.dumps({k: F[k] for k in ("class_lambdas", "calibration_perm", "selection_half")}, indent=1,
                     default=str)[:4000])


# ================================================================================================== aggregate (5.2)
def load_percall(path: Path, rows: np.ndarray, L: np.ndarray) -> dict:
    """{row: float32 array of the stage-2 sigmoid at calls 0..L-1} from a score npz (read only)."""
    z = np.load(path)
    ep, fr, ps = z["episode"], z["frame"], z["predictor_score"]
    out = {}
    for r in rows:
        m = ep == r
        k = fr[m]
        o = np.argsort(k)
        assert np.array_equal(k[o], np.arange(L[r])), (path.name, int(r))
        out[int(r)] = ps[m][o]
    assert set(np.unique(ep).tolist()) == set(int(x) for x in rows), path.name
    return out


def agg(pc: dict, how: str) -> dict:
    res = {}
    for r, p in pc.items():
        q = p[:C25]
        if how == "max":
            res[r] = float(np.max(q))
        elif how == "last":
            # defined only for episodes with 25 stored calls (every end of the 815 pairs; checked by the caller)
            res[r] = float(q[C25 - 1]) if len(q) == C25 else float("nan")
        elif how == "mean":
            res[r] = float(np.mean(q.astype(np.float64))) if len(q) == C25 else float("nan")
        else:
            raise KeyError(how)
    return res


def stat(v: np.ndarray, P) -> dict:
    v = np.asarray(v, float)
    lo, hi = CP.percentile_ci(CP.bootstrap_distribution(v, P, "init"), 0.95)
    return dict(value=float(v.mean()), lo95=lo, hi95=hi, n_pairs=len(P), n_scenes=P.n_cells, n_tasks=P.n_tasks)


def cmd_aggregate(_a) -> None:
    t0 = time.time()
    d = RD.load_dataset()
    L = d.L.astype(np.int64)
    P = CP.build_pairs(C25)
    kix = d.key_index()
    fr = np.array([kix[k] for k in P.f_key])
    sr = np.array([kix[k] for k in P.s_key])
    assert (len(P), P.n_cells, P.n_tasks) == (815, 151, 10)
    assert np.all(L[fr] == C25) and np.all(L[sr] == C25), "a pair end has fewer than 25 stored calls"
    sdir = e2() / "scores"
    rdir = repo() / "audit" / "results" / "final_1223_v4" / "e2"
    checks = {"status": STATUS, "code_commit": git_head(), "per_call_files": {}}
    manifest = json.loads((rdir / "manifest.json").read_text())
    # ---- per-call scores (15 true-label models, 1 permuted-label model)
    pcs = {}
    for s in SEEDS:
        for f in FOLDS:
            rows = np.flatnonzero(d.fold == f)
            p = sdir / f"test_f{f}_s{s}.npz"
            pcs[("true", f, s)] = load_percall(p, rows, L)
            checks["per_call_files"][p.name] = sha256(p)
    p = sdir / "perm_test_f0_s0.npz"
    pcs[("perm", 0, 0)] = load_percall(p, np.flatnonzero(d.fold == 0), L)
    checks["per_call_files"][p.name] = sha256(p)
    # ---- check 1: max of the per-call scores == stored episode score_c25, bit for bit
    worst, n_cmp, n_diff = 0.0, 0, 0
    for (lab, f, s), pc in pcs.items():
        csv = rdir / ("perm/perm_test_f0_s0.csv.gz" if lab == "perm" else f"scores/test_f{f}_s{s}.csv.gz")
        df = pd.read_csv(csv, float_precision="round_trip")
        mx = agg(pc, "max")
        for r, v in zip(df.row.to_numpy(), df.score_c25.to_numpy()):
            n_cmp += 1
            n_diff += int(mx[int(r)] != v)
            worst = max(worst, abs(mx[int(r)] - v))
    checks["max_vs_stored_score_c25"] = {"episodes_compared": n_cmp, "not_bit_identical": n_diff,
                                         "max_abs_diff": worst, "note": "same stored per-call arrays, no re-scoring"}
    checks["stored_csv_sha256_vs_manifest"] = {}
    # ---- pair values per aggregation
    m0 = d.fold[fr] == 0
    P0 = P.subset(m0)
    table = pd.read_csv(rdir / "table_e2.csv").set_index("id")
    bp = pd.read_csv(rdir / "by_pair.csv.gz")
    bp0 = pd.read_csv(rdir / "perm" / "by_pair_f0.csv.gz")
    rows_out = []
    reprod = {}
    profile = []
    for how in AGGS:
        sc = {}
        for (lab, f, s), pc in pcs.items():
            sc.setdefault((lab, s), {}).update(agg(pc, how))
        V = {}
        for s in SEEDS:
            x = sc[("true", s)]
            V[s] = CP.compare_scores([x[int(r)] for r in fr], [x[int(r)] for r in sr], TOL)
        xp = sc[("perm", 0)]
        vperm = CP.compare_scores([xp[int(r)] for r in fr[m0]], [xp[int(r)] for r in sr[m0]], TOL)
        items = [("REAP", "V4-E2-REAP", "same-scene AUROC of ReAP, mean of training seeds 0, 1, 2 (per pair, then pairs)",
                  np.mean([V[s] for s in SEEDS], axis=0), P),
                 ("S0", "V4-E2-REAP-S0", "same-scene AUROC of ReAP, training seed 0", V[0], P),
                 ("S1", "V4-E2-REAP-S1", "same-scene AUROC of ReAP, training seed 1", V[1], P),
                 ("S2", "V4-E2-REAP-S2", "same-scene AUROC of ReAP, training seed 2", V[2], P),
                 ("PERM-F0S0", "V4-E2-PERM-F0S0", "same-scene AUROC of ReAP retrained with within-task permuted labels "
                  "(fold 0, seed 0), pairs of test fold 0", vperm, P0),
                 ("TRUE-F0S0", "V4-E2-TRUE-F0S0", "same-scene AUROC of ReAP with true labels (fold 0, seed 0), same "
                  "pairs as PERM-F0S0", V[0][m0], P0)]
        if how == "max":
            # pair values equal the stored by_pair files exactly
            eq = {f"ReAP.s{s}": bool(np.array_equal(V[s], bp[f"ReAP.s{s}"].to_numpy())) for s in SEEDS}
            eq["ReAP_perm.s0"] = bool(np.array_equal(vperm, bp0["ReAP_perm.s0"].to_numpy()))
            eq["ReAP.s0 (fold 0)"] = bool(np.array_equal(V[0][m0], bp0["ReAP.s0"].to_numpy()))
            checks["max_pair_values_equal_stored_by_pair"] = eq
        for tag, src, q, v, Ps in items:
            st = stat(v, Ps)
            row = dict(id=f"VD-REAP-{how.upper()}-{tag}", aggregation=how, aggregation_definition=AGG_DEF[how],
                       quantity=q, v4_row=src, unit="AUROC (0-1)", cutoff_calls=C25, n_pairs=st["n_pairs"],
                       n_scenes=st["n_scenes"], n_tasks=st["n_tasks"], value=st["value"], lo95=st["lo95"],
                       hi95=st["hi95"], value_pts=round(100 * st["value"], 1), lo_pts=round(100 * st["lo95"], 1),
                       hi_pts=round(100 * st["hi95"], 1),
                       interval=("95% percentile bootstrap, scenes resampled within task, 2,000 resamples "
                                 "(comp.pairs, seed 20261118, 'init')"),
                       pair_rule="1 if failure score > success score + 1e-6, 0.5 if |difference| <= 1e-6, else 0",
                       status=STATUS, reading="described only")
            if how == "max":
                t = table.loc[src]
                dd = max(abs(st["value"] - t.value), abs(st["lo95"] - t.lo95), abs(st["hi95"] - t.hi95))
                reprod[src] = dict(value=st["value"], lo95=st["lo95"], hi95=st["hi95"], table_value=float(t.value),
                                   table_lo95=float(t.lo95), table_hi95=float(t.hi95), max_abs_diff=dd)
                row["table_e2_max_abs_diff"] = dd
            rows_out.append(row)
    worst_t = max(r["max_abs_diff"] for r in reprod.values())
    checks["max_reproduces_table_e2"] = {"rows": reprod, "max_abs_diff": worst_t, "passed_le_1e-12": bool(worst_t <= 1e-12)}
    # ---- descriptive per-call profile on the fold-0 pair ends (true and permuted fold-0 seed-0 models)
    ends = {"failure_end": np.unique(fr[m0]), "success_end": np.unique(sr[m0])}
    for lab in ("true", "perm"):
        pc = pcs[(lab, 0, 0)]
        for e_name, rows in ends.items():
            M = np.stack([pc[int(r)][:C25].astype(np.float64) for r in rows])
            peak = M.argmax(1)
            for k in range(C25):
                profile.append(dict(model=f"{lab}_f0_s0", end=e_name, episodes=len(rows), call=k,
                                    mean_score=float(M[:, k].mean()), median_score=float(np.median(M[:, k])),
                                    share_peak_at_call=float(np.mean(peak == k))))
    pd.DataFrame(profile).to_csv(out_root() / "percall_profile.csv", index=False, float_format="%.6g")
    pd.DataFrame(rows_out).to_csv(out_root() / "aggregation.csv", index=False)  # repr: round trip, points as 71.1
    # provenance: the repository copies of the stored episode-score files have the sha256 listed in manifest.json
    for k, v in manifest["inputs"].items():
        if k.startswith("out/final_1223_v4/e2/") and k.endswith(".csv.gz"):
            p = rdir / k[len("out/final_1223_v4/e2/"):]
            checks["stored_csv_sha256_vs_manifest"][k] = bool(sha256(p) == v["sha256"])
    checks["seconds"] = time.time() - t0
    wjson(out_root() / "aggregation_checks.json", checks)
    print(pd.DataFrame(rows_out)[["id", "n_pairs", "value_pts", "lo_pts", "hi_pts"]].to_string(index=False))
    print(json.dumps({k: checks[k] for k in ("max_vs_stored_score_c25", "max_pair_values_equal_stored_by_pair")},
                     indent=1))
    print("max reproduces table_e2:", checks["max_reproduces_table_e2"]["max_abs_diff"])


# ================================================================================================== perm_eval (5.3)
PERM53_FOLDS = (1, 2, 3, 4)


def cmd_perm_eval(_a) -> None:
    """Only after the section-5.3 runs (v4_diag_reap_perm.py) have ALL finished and been scored."""
    d = RD.load_dataset()
    L = d.L.astype(np.int64)
    P = CP.build_pairs(C25)
    kix = d.key_index()
    fr = np.array([kix[k] for k in P.f_key])
    sr = np.array([kix[k] for k in P.s_key])
    shadow_scores = RD.work_dir() / "v4" / "diag" / "reap" / "v4" / "e2" / "scores"   # v4_diag_reap_perm.py
    miss = [f for f in PERM53_FOLDS if not (shadow_scores / f"perm_test_f{f}_s0.npz").exists()]
    if miss:
        raise SystemExit(f"refused: permuted-label scores missing for folds {miss}")
    rows_out, checks = [], {"status": "post hoc, exploratory (PLAN_1223_V4_DIAG.md section 5.3); described only",
                            "code_commit": git_head(), "per_call_files": {}}
    profile = []
    for f in (0,) + PERM53_FOLDS:
        rows = np.flatnonzero(d.fold == f)
        pp = (e2() / "scores" / "perm_test_f0_s0.npz") if f == 0 else (shadow_scores / f"perm_test_f{f}_s0.npz")
        pt = e2() / "scores" / f"test_f{f}_s0.npz"
        checks["per_call_files"][f"f{f}"] = {"perm": sha256(pp), "true": sha256(pt)}
        pcp, pct = load_percall(pp, rows, L), load_percall(pt, rows, L)
        xp = agg(pcp, "max")
        xt = agg(pct, "max")
        m = d.fold[fr] == f
        Pf = P.subset(m)
        # descriptive per-call profile on this fold's pair ends (same definition as percall_profile.csv of 'aggregate')
        ends = {"failure_end": np.unique(fr[m]), "success_end": np.unique(sr[m])}
        for lab, pc in (("perm", pcp), ("true", pct)):
            for e_name, erows in ends.items():
                M = np.stack([pc[int(r)][:C25].astype(np.float64) for r in erows])
                peak = M.argmax(1)
                for k in range(C25):
                    profile.append(dict(model=f"{lab}_f{f}_s0", fold=f, labels=lab, end=e_name, episodes=len(erows),
                                        call=k, mean_score=float(M[:, k].mean()),
                                        median_score=float(np.median(M[:, k])),
                                        share_peak_at_call=float(np.mean(peak == k))))
        vp = CP.compare_scores([xp[int(r)] for r in fr[m]], [xp[int(r)] for r in sr[m]], TOL)
        vt = CP.compare_scores([xt[int(r)] for r in fr[m]], [xt[int(r)] for r in sr[m]], TOL)
        for tag, v in (("PERM", vp), ("TRUE", vt)):
            st = stat(v, Pf)
            rows_out.append(dict(id=f"VD-REAP-53-{tag}-F{f}S0", fold=f, seed=0, labels=tag.lower(),
                                 source=("E2 leak check (existing)" if f == 0 and tag == "PERM" else
                                         "section 5.3 run" if tag == "PERM" else "E2 true-label model (existing)"),
                                 **st, value_pts=round(100 * st["value"], 1), lo_pts=round(100 * st["lo95"], 1),
                                 hi_pts=round(100 * st["hi95"], 1), status=checks["status"], reading="described only"))
    # fold 0 must reproduce the existing E2 rows (max) and the fold-0 per-call profile of 'aggregate'
    table = pd.read_csv(repo() / "audit" / "results" / "final_1223_v4" / "e2" / "table_e2.csv").set_index("id")
    rep = {}
    for tag, src in (("PERM", "V4-E2-PERM-F0S0"), ("TRUE", "V4-E2-TRUE-F0S0")):
        r = next(x for x in rows_out if x["id"] == f"VD-REAP-53-{tag}-F0S0")
        t = table.loc[src]
        rep[src] = dict(value=r["value"], lo95=r["lo95"], hi95=r["hi95"], table_value=float(t.value),
                        table_lo95=float(t.lo95), table_hi95=float(t.hi95),
                        max_abs_diff=max(abs(r["value"] - t.value), abs(r["lo95"] - t.lo95), abs(r["hi95"] - t.hi95)))
    checks["fold0_reproduces_table_e2"] = rep
    prof = pd.DataFrame(profile)
    old = out_root() / "percall_profile.csv"
    if old.exists():
        o = pd.read_csv(old)
        n = prof[prof.fold == 0].copy()
        mg = o.merge(n, on=["model", "end", "call"], suffixes=("_old", "_new"))
        checks["fold0_profile_vs_percall_profile_csv"] = {
            "rows_matched": int(len(mg)), "rows_old": int(len(o)),
            "max_abs_diff_mean_score": float((mg.mean_score_old - mg.mean_score_new).abs().max()),
            "note": "percall_profile.csv is written with 6 significant digits"}
    prof.to_csv(out_root() / "perm_folds_profile.csv", index=False, float_format="%.6g")
    pd.DataFrame(rows_out).to_csv(out_root() / "perm_folds.csv", index=False)
    wjson(out_root() / "perm_folds_checks.json", checks)
    print(pd.DataFrame(rows_out)[["id", "n_pairs", "n_scenes", "value_pts", "lo_pts", "hi_pts"]].to_string(index=False))
    print(json.dumps({k: checks[k] for k in ("fold0_reproduces_table_e2", "fold0_profile_vs_percall_profile_csv")
                      if k in checks}, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["facts", "aggregate", "perm_eval"])
    a = ap.parse_args()
    {"facts": cmd_facts, "aggregate": cmd_aggregate, "perm_eval": cmd_perm_eval}[a.cmd](a)


if __name__ == "__main__":
    main()
