"""G4 analysis of SAFE-MLP / SAFE-LSTM trained with SAFE's own code on its pi0-FAST LIBERO-10 rollouts.
For each config dir (results/safe_own/train/<cfg>/: logs.json, scores_seed{s}.npz, table_seed{s}_*.csv):
 (a) SAFE's reported metric falert_early_roc_auc (utils/metrics.py:171-198; scripts/get_wandb_metrics.py:198):
     logged value from their run + recomputed from the saved scores through their eval_scores_roc_prc (check)
 (b) task-prior lookup table (train-split failure rate per task), same metric function (val_seen only)
 (c) their logged falert_early_roc_auc_taskwise (plain mean over tasks -> NaN if a task has one class), its nanmean,
     and our pair-weighted same-task AUROC (pairs inside one task, ties 0.5) at the same cut max(s[:T])
 (d) score at the first policy call: pooled AUROC and same-task AUROC
 (e) STAC-Single from stored actions with SAFE's compute_stac_metrics_single (exec_horizon = replan_steps = 5),
     same metrics, and paired difference probe - STAC (pooled, same-task) with bootstrap over rollouts / over tasks
 (f) functional CP as in utils/metrics.py:eval_functional_conformal (calibrated on val_seen successes, 30/70 split,
     Tfunc modulation, mean regression, 'by earliest stop'), alpha = train.eval_cp_alpha = 0.2: false-alarm rate on
     successes per task and overall for val_seen (= calibration split, in-sample) and val_unseen
Usage: python -I -B safeown_g4_analyze.py <data_dir> <out_dir> <cfg_dir> [<cfg_dir> ...]
"""
import json, os, sys
import numpy as np
import pandas as pd
import torch
from sklearn.metrics import roc_auc_score
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeown_safeimport import (load_meta_rollouts, safe_split, safe_falert, compute_stac_metrics_single,
                                FunctionalPredictor, ModulationType, RegressionType)  # noqa

data_dir, out_dir, cfg_dirs = sys.argv[1], sys.argv[2], sys.argv[3:]
os.makedirs(out_dir, exist_ok=True)
meta, rolls = load_meta_rollouts(data_dir)
T = {r.task_id: r.task_min_step for r in rolls}
NB = int(os.environ.get("NB", "2000"))
ALPHA = 0.2

# STAC-Single per rollout (SAFE's implementation)
stac = {}
for m in meta:
    a = torch.from_numpy(np.load(os.path.join(data_dir, "rollouts", f"r{m['idx']:04d}.npz"))["actions"].astype(np.float32))
    stac[m["idx"]] = compute_stac_metrics_single(a, m["replan_steps"]).numpy()


def cut(s, r):
    return float(np.max(s[:r.task_min_step]))


def within_auc(sc, lab, task):
    """pair-weighted same-task AUROC; lab 1 = failure."""
    sc, lab, task = map(np.asarray, (sc, lab, task))
    num = 0.0; n = 0
    for t in np.unique(task):
        f = sc[(task == t) & (lab == 1)]; s = sc[(task == t) & (lab == 0)]
        if len(f) and len(s):
            d = f[:, None] - s[None, :]
            num += (d > 0).sum() + 0.5 * (d == 0).sum(); n += d.size
    return (num / n if n else float("nan")), n


def pooled_auc(sc, lab):
    return float(roc_auc_score(lab, sc)) if len(set(lab)) == 2 else float("nan")


def fcp_far(cal_succ_scores, test_scores, test_rolls, seed):
    """Replicates eval_functional_conformal (calib on successes, extend padding, 30 % / 70 %, Tfunc, Mean,
    'by earliest stop'); returns per-rollout detection flag."""
    allS = list(cal_succ_scores) + list(test_scores)
    L = max(len(s) for s in allS)
    pad = lambda s: np.pad(s, (0, L - len(s)), mode="edge")
    cal = np.array([pad(s) for s in cal_succ_scores]); test = np.array([pad(s) for s in test_scores])
    rng_state = np.random.get_state(); np.random.seed(seed)
    np.random.shuffle(cal)
    np.random.set_state(rng_state)
    n1 = int(len(cal) * 0.3)
    band = FunctionalPredictor(ModulationType.Tfunc, RegressionType.Mean).get_one_sided_prediction_band(
        cal[:n1], cal[n1:], ALPHA, lower_bound=False)
    det = test >= band
    for i, r in enumerate(test_rolls):
        det[i, r.task_min_step:] = False
    return det.any(1)


def boot_diff(probe_cut, stac_cut, lab, task, rng, by):
    """bootstrap distribution of [pooled diff, within diff] for one seed/split."""
    n = len(lab); out = np.zeros((NB, 2))
    tasks = np.unique(task)
    for b in range(NB):
        if by == "rollout":
            ix = rng.integers(0, n, n)
        else:
            tt = rng.choice(tasks, len(tasks), replace=True)
            ix = np.concatenate([np.where(task == t)[0] for t in tt])
        l, tk = lab[ix], task[ix]
        if by == "task":  # make resampled task copies distinct for the same-task metric
            tk = np.concatenate([np.full((task == t).sum(), k) for k, t in enumerate(tt)])
        p, s = probe_cut[ix], stac_cut[ix]
        out[b, 0] = pooled_auc(p, l) - pooled_auc(s, l) if len(set(l)) == 2 else np.nan
        out[b, 1] = within_auc(p, l, tk)[0] - within_auc(s, l, tk)[0]
    return out


rows, far_rows, boot_rows = [], [], []
for cd in cfg_dirs:
    name = os.path.basename(cd.rstrip("/"))
    logs = json.load(open(os.path.join(cd, "logs.json")))
    boots = {(sp, by): [] for sp in ["val_seen", "val_unseen"] for by in ["rollout", "task"]}
    for seed in [0, 1, 2]:
        sp_safe = safe_split(rolls, seed)
        z = np.load(os.path.join(cd, f"scores_seed{seed}.npz"))
        lg = logs["seeds"][str(seed)]
        by_idx = {int(r.mp4_path): r for r in rolls}
        split_scores, split_rolls = {}, {}
        for sp in ["train", "val_seen", "val_unseen"]:
            idx = z[f"{sp}_idx"]; L = z[f"{sp}_len"]; flat = z[f"{sp}_scores"]
            assert list(idx) == [int(r.mp4_path) for r in sp_safe[sp]], "split mismatch"
            off = np.concatenate([[0], np.cumsum(L)])
            split_scores[sp] = [flat[off[i]:off[i + 1]] for i in range(len(L))]
            split_rolls[sp] = [by_idx[int(i)] for i in idx]
            assert all(len(s) == len(r.hidden_states) for s, r in zip(split_scores[sp], split_rolls[sp]))
        re_lg = safe_falert({k: split_rolls[k] for k in ["val_seen", "val_unseen"]},
                            {k: split_scores[k] for k in ["val_seen", "val_unseen"]}, "re")
        re_stac = safe_falert({k: split_rolls[k] for k in ["val_seen", "val_unseen"]},
                              {k: [stac[int(r.mp4_path)] for r in split_rolls[k]] for k in ["val_seen", "val_unseen"]}, "stac")
        trfr = {t: np.mean([1 - r.episode_success for r in split_rolls["train"] if r.task_id == t])
                for t in {r.task_id for r in split_rolls["train"]}}
        # CP: calibrate on val_seen successes
        cal_succ = [s for s, r in zip(split_scores["val_seen"], split_rolls["val_seen"]) if r.episode_success == 1]
        for sp in ["val_seen", "val_unseen"]:
            R = split_rolls[sp]; S = split_scores[sp]
            lab = np.array([1 - r.episode_success for r in R]); task = np.array([r.task_id for r in R])
            pc = np.array([cut(s, r) for s, r in zip(S, R)])
            p0 = np.array([s[0] for s in S])
            sc_ = np.array([cut(stac[int(r.mp4_path)], r) for r in R])
            s0 = np.array([stac[int(r.mp4_path)][0] for r in R])
            w, npairs = within_auc(pc, lab, task)
            row = {"config": name, "seed": seed, "split": sp,
                   "a_falert_early_logged": lg[f"falert_early_roc_auc/model_{sp}"],
                   "a_falert_early_recomputed": re_lg[f"falert_early_roc_auc/re_{sp}"],
                   "a_pooled_auc_check": pooled_auc(pc, lab),
                   "b_task_prior_train": (pooled_auc(np.array([trfr[t] for t in task]), lab) if sp == "val_seen" else np.nan),
                   "c_taskwise_logged": lg[f"falert_early_roc_auc_taskwise/model_{sp}"],
                   "c_taskwise_nanmean": float(np.nanmean([lg[k] for k in lg if k.startswith(f"falert_early_roc_auc_taskwise/model_{sp}_")])),
                   "c_within_pairweighted": w, "c_n_within_pairs": npairs,
                   "d_first_call_pooled": pooled_auc(p0, lab), "d_first_call_within": within_auc(p0, lab, task)[0],
                   "e_stac_pooled": re_stac[f"falert_early_roc_auc/stac_{sp}"], "e_stac_pooled_check": pooled_auc(sc_, lab),
                   "e_stac_within": within_auc(sc_, lab, task)[0],
                   "e_stac_first_call_pooled": pooled_auc(s0, lab),
                   "n": len(R), "n_fail": int(lab.sum()), "n_pairs": int(lab.sum() * (len(lab) - lab.sum()))}
            row["e_diff_pooled"] = row["a_pooled_auc_check"] - row["e_stac_pooled_check"]
            row["e_diff_within"] = row["c_within_pairweighted"] - row["e_stac_within"]
            # functional CP false alarms
            det = fcp_far(cal_succ, S, R, seed)
            succ = lab == 0
            row["f_far_overall"] = float(det[succ].mean()) if succ.any() else np.nan
            row["f_tpr_overall"] = float(det[~succ].mean()) if (~succ).any() else np.nan
            pt = {}
            for t in np.unique(task):
                mk = (task == t) & succ
                if mk.any():
                    pt[int(t)] = float(det[mk].mean())
                    far_rows.append({"config": name, "seed": seed, "split": sp, "task": int(t), "n_success": int(mk.sum()),
                                     "far": float(det[mk].mean()), "tpr": float(det[(task == t) & ~succ].mean()) if ((task == t) & ~succ).any() else np.nan})
            row["f_far_task_min"], row["f_far_task_max"] = (min(pt.values()), max(pt.values())) if pt else (np.nan, np.nan)
            # their own functional-CP table, alpha 0.2, by earliest stop (test = val_unseen, calib = val_seen)
            tab = os.path.join(cd, f"table_seed{seed}_classify_cp_functional_model.csv")
            if sp == "val_unseen" and os.path.exists(tab):
                df = pd.read_csv(tab)
                q = df[(np.isclose(df["alpha"], ALPHA)) & (df["time"] == "by earliest stop")]
                row["f_their_table_fpr"] = float(q["fpr"].iloc[0]); row["f_their_table_tpr"] = float(q["tpr"].iloc[0])
            rows.append(row)
            rng = np.random.default_rng(1000 + seed)
            for by in ["rollout", "task"]:
                boots[(sp, by)].append(boot_diff(pc, sc_, lab, task, rng, by))
    for (sp, by), lst in boots.items():
        B = np.nanmean(np.stack(lst), axis=0)  # mean over seeds per bootstrap draw
        for j, metric in enumerate(["pooled", "within"]):
            v = B[:, j]; v = v[np.isfinite(v)]
            boot_rows.append({"config": name, "split": sp, "bootstrap_over": by, "metric": metric,
                              "ci_lo": float(np.percentile(v, 2.5)), "ci_hi": float(np.percentile(v, 97.5)),
                              "p_le_0": float((v <= 0).mean()), "n_valid": int(len(v))})

df = pd.DataFrame(rows); df.to_csv(os.path.join(out_dir, "g4_per_seed.csv"), index=False)
pd.DataFrame(far_rows).to_csv(os.path.join(out_dir, "g4_cp_far_per_task.csv"), index=False)
bdf = pd.DataFrame(boot_rows); bdf.to_csv(os.path.join(out_dir, "g4_bootstrap_diff.csv"), index=False)
num = [c for c in df.columns if c not in ("config", "seed", "split")]
agg = df.groupby(["config", "split"])[num].agg(["mean", "std"])
agg.columns = [f"{a}_{b}" for a, b in agg.columns]
agg.reset_index().to_csv(os.path.join(out_dir, "g4_summary.csv"), index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 80)
show = ["a_falert_early_logged", "a_falert_early_recomputed", "b_task_prior_train", "c_taskwise_logged", "c_taskwise_nanmean",
        "c_within_pairweighted", "c_n_within_pairs", "d_first_call_pooled", "d_first_call_within", "e_stac_pooled",
        "e_stac_within", "e_diff_pooled", "e_diff_within", "f_far_overall", "f_far_task_min", "f_far_task_max", "f_tpr_overall"]
print(df.groupby(["config", "split"])[show].agg(["mean", "std"]).round(4).T.to_string())
print(bdf.round(4).to_string())
