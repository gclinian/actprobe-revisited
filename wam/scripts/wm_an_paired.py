"""[exp-an] Paired, scene-matched comparison of two feature sets with the same (task, init) keys.

Usage: python scripts/wm_an_paired.py <tagX>[:seed=N] <tagY>[:seed=N] [--n-boot 2000]
  Pairing: on (task, init) whenever every (task, init) occurs once on both sides (the campaign arms c3A, c3B, smS, lwL;
  Light-WAM has no noise seed), otherwise on (task, init, seed); a seed filter selects one noise seed of a multi-seed
  set (e.g. `smolvla_lw:seed=0 smolvla_lw:seed=2` = two noise seeds of the same scenes). Campaign stems resolve to
  their primary set <stem>_env7. Keys present on one side only are dropped (counted) = common keys only.
Outputs results/an/paired/<X>__<Y>.{csv,md}:
  * success of X and Y per task and overall (paired keys only);
  * the 2x2 table of outcomes per key (both succeed / X only / Y only / both fail);
  * exact McNemar test: two-sided binomial test of the discordant counts (X only vs Y only), p = scipy binomtest;
  * paired bootstrap 95 % interval of the success difference X - Y: 2,000 draws, (task, init) keys resampled within
    task ([init]) and tasks resampled ([task]) (E/scripts/rep_common.boot_weights);
  * outcome correlation: phi overall (Pearson of the two success indicators); within-task phi (both indicators
    centred by their own task means, pooled Pearson); pairwise ICC as in the earlier run's results/rep (centred by
    the pooled task rate of both sides, ICC = sum c_x c_y / sum (c_x^2 + c_y^2) / 2); per-task phi;
  * repeat structure (e.g. noise seed 0 vs seed 1 of one arm): share of X-failures that fail again in Y
    (both fail / X fails), Y failure rate among scenes that succeeded in X, failures per task in X and Y, and the share
    of Y's failures that fall in X's three hardest tasks (highest X failure rate; ties: more X failures, lower task id);
  * for two arms of the SAME policy (meta policy string equal, or --same-policy): executed trajectory lengths (env
    steps) per key: mean / median difference, Spearman correlation, Wilcoxon signed-rank p, for all keys and for
    keys where both succeed; share of keys with identical length.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wm_an import common as C  # noqa: E402
from wm_an.bootstrap import boot_weights  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import binomtest, spearmanr, wilcoxon  # noqa: E402


def resolve(tag):
    """Campaign stems (c3A, c3B, smS, lwL) resolve to their primary set <stem>_env7."""
    if not (C.feature_dir(tag) / "meta.json").exists() and (C.feature_dir(f"{tag}_env7") / "meta.json").exists():
        return f"{tag}_env7"
    return tag


def load(spec):
    tag, _, flt = spec.partition(":")
    tag = resolve(tag)
    seed = int(flt.split("=")[1]) if flt else None
    rows = []
    for p in sorted((C.feature_dir(tag) / "metrics_logs").glob("task_*.jsonl")):
        for r in C.read_jsonl(p):
            if seed is not None and int(r["seed"]) != seed:
                continue
            rows.append(dict(task=f"task_{r['task_id']}", init=int(r["init"]), seed=int(r["seed"]),
                             success=int(bool(r["success"])), length_env=int(r.get("length_env", -1)),
                             calls=int(r["length"])))
    return tag, seed, pd.DataFrame(rows)


def phi(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if x.std() == 0 or y.std() == 0:
        return np.nan
    return float(np.corrcoef(x, y)[0, 1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("x")
    ap.add_argument("y")
    ap.add_argument("--n-boot", type=int, default=C.N_BOOT)
    ap.add_argument("--same-policy", action="store_true")
    a = ap.parse_args()
    tx, sx, X = load(a.x)
    ty, sy, Y = load(a.y)
    # pairing: on (task, init) whenever (task, init) is unique on both sides (one episode per scene: the campaign arms,
    # Light-WAM has no noise seed, or after a seed filter); otherwise on (task, init, seed)
    uniq = not X.duplicated(["task", "init"]).any() and not Y.duplicated(["task", "init"]).any()
    on = ["task", "init"] if uniq else ["task", "init", "seed"]
    assert not X.duplicated(on).any() and not Y.duplicated(on).any(), f"pairing keys {on} not unique"
    M = X.merge(Y, on=on, suffixes=("_x", "_y"))
    n_only = (len(X) - len(M), len(Y) - len(M))
    mx, my = C.load_feature_meta(tx), C.load_feature_meta(ty)
    same_policy = a.same_policy or (mx.get("policy") == my.get("policy"))
    name = f"{a.x.replace(':', '-').replace('=', '')}__{a.y.replace(':', '-').replace('=', '')}"
    out = C.RES / "paired"
    out.mkdir(parents=True, exist_ok=True)
    tasks = sorted(M.task.unique(), key=lambda t: int(t.split("_")[1]))
    rows = []
    # within-task centring
    M["cx"] = M.success_x - M.groupby("task").success_x.transform("mean")
    M["cy"] = M.success_y - M.groupby("task").success_y.transform("mean")
    pooled_rate = (M.groupby("task").success_x.transform("sum") + M.groupby("task").success_y.transform("sum")) / \
        (2 * M.groupby("task").success_x.transform("count"))
    M["px"], M["py"] = M.success_x - pooled_rate, M.success_y - pooled_rate
    for t in ["ALL"] + tasks:
        d = M if t == "ALL" else M[M.task == t]
        b = int(((d.success_x == 1) & (d.success_y == 0)).sum())
        c = int(((d.success_x == 0) & (d.success_y == 1)).sum())
        r = dict(task=t, n_pairs=len(d), succ_x=100 * d.success_x.mean(), succ_y=100 * d.success_y.mean(),
                 diff_x_minus_y=100 * (d.success_x.mean() - d.success_y.mean()),
                 both_succ=int(((d.success_x == 1) & (d.success_y == 1)).sum()), x_only=b, y_only=c,
                 both_fail=int(((d.success_x == 0) & (d.success_y == 0)).sum()),
                 mcnemar_exact_p=float(binomtest(b, b + c, 0.5).pvalue) if b + c else 1.0,
                 phi=phi(d.success_x, d.success_y))
        if t == "ALL":
            den = np.sqrt((d.cx ** 2).sum() * (d.cy ** 2).sum())
            r["phi_within_task"] = float((d.cx * d.cy).sum() / den) if den else np.nan
            den2 = ((d.px ** 2 + d.py ** 2) / 2).sum()
            r["icc_pairwise_within_task"] = float((d.px * d.py).sum() / den2) if den2 else np.nan
            pt = [phi(g.success_x, g.success_y) for _, g in d.groupby("task")]
            pt = [v for v in pt if np.isfinite(v)]
            r["phi_per_task_mean"] = float(np.mean(pt)) if pt else np.nan
            r["n_tasks_phi_defined"] = len(pt)
            # paired bootstrap of the success difference
            bw = boot_weights(d.task.to_numpy(), a.n_boot, 0)
            dd = (d.success_x - d.success_y).to_numpy(float)
            for kind in ["init", "task"]:
                W = bw[kind]
                v = 100 * (W @ dd) / W.sum(1)
                r[f"diff_lo_{kind}"], r[f"diff_hi_{kind}"] = float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))
        if same_policy and (d.length_env_x > 0).all() and (d.length_env_y > 0).all():
            for sub, dm in [("all", d), ("both_succ", d[(d.success_x == 1) & (d.success_y == 1)])]:
                if len(dm) == 0:
                    continue
                df = (dm.length_env_x - dm.length_env_y).to_numpy(float)
                r[f"len_{sub}_n"] = len(dm)
                r[f"len_{sub}_mean_x"], r[f"len_{sub}_mean_y"] = float(dm.length_env_x.mean()), float(dm.length_env_y.mean())
                r[f"len_{sub}_diff_mean"], r[f"len_{sub}_diff_median"] = float(df.mean()), float(np.median(df))
                r[f"len_{sub}_identical_share"] = float((df == 0).mean())
                if t == "ALL":
                    r[f"len_{sub}_spearman"] = float(spearmanr(dm.length_env_x, dm.length_env_y).statistic) \
                        if len(dm) > 2 else np.nan
                    r[f"len_{sub}_wilcoxon_p"] = float(wilcoxon(df).pvalue) if (df != 0).sum() > 0 else 1.0
        r["n_fail_x"], r["n_fail_y"] = int((d.success_x == 0).sum()), int((d.success_y == 0).sum())
        fx = d.success_x == 0
        r["share_x_fail_fail_again_in_y"] = float((d.success_y[fx] == 0).mean()) if fx.any() else np.nan
        r["y_fail_rate_given_x_success"] = float((d.success_y[~fx] == 0).mean()) if (~fx).any() else np.nan
        if t == "ALL":
            per = d.groupby("task").agg(nfx=("success_x", lambda v: int((v == 0).sum())), n=("success_x", "size"),
                                        nfy=("success_y", lambda v: int((v == 0).sum()))).reset_index()
            per["rate_x"] = per.nfx / per.n
            per["tid"] = per.task.str.split("_").str[1].astype(int)
            hard = per.sort_values(["rate_x", "nfx", "tid"], ascending=[False, False, True]).head(3)
            r["x_three_hardest_tasks"] = " ".join(hard.task)
            r["share_y_fail_in_x_three_hardest"] = float(hard.nfy.sum() / per.nfy.sum()) if per.nfy.sum() else np.nan
            r["share_x_fail_in_x_three_hardest"] = float(hard.nfx.sum() / per.nfx.sum()) if per.nfx.sum() else np.nan
        rows.append(r)
    R = pd.DataFrame(rows)
    R.insert(0, "y", a.y)
    R.insert(0, "x", a.x)
    R.to_csv(out / f"{name}.csv", index=False, float_format="%.6g")
    A = R.iloc[0]
    L = [f"# Paired comparison: {a.x} vs {a.y}", "",
         f"Generated by `scripts/wm_an_paired.py {a.x} {a.y}`. Pairing on {', '.join(on)}; {len(M)} paired keys "
         f"({n_only[0]} only in X, {n_only[1]} only in Y). Status: X {C.status_label(mx)}; Y {C.status_label(my)}. "
         f"Same policy: {same_policy}.", "",
         f"- success X {A.succ_x:.1f} %, Y {A.succ_y:.1f} %, difference X − Y {A.diff_x_minus_y:+.1f} points "
         f"[init 95 % {A.diff_lo_init:+.1f}, {A.diff_hi_init:+.1f}] [task {A.diff_lo_task:+.1f}, {A.diff_hi_task:+.1f}]",
         f"- 2x2: both succeed {A.both_succ}, X only {A.x_only}, Y only {A.y_only}, both fail {A.both_fail}; exact "
         f"McNemar p = {A.mcnemar_exact_p:.3g}",
         f"- outcome correlation: phi overall {A.phi:.3f}; within task {A.phi_within_task:.3f}; pairwise ICC within task "
         f"{A.icc_pairwise_within_task:.3f}; mean per-task phi {A.phi_per_task_mean:.3f} ({int(A.n_tasks_phi_defined)} tasks "
         "with variance on both sides)"]
    fm = lambda v: "n/a" if not np.isfinite(v) else f"{100 * v:.1f} %"  # noqa: E731
    L.append(f"- repeat structure: failures X {A.n_fail_x}, Y {A.n_fail_y}; share of X-failures that fail again in Y "
             f"{fm(A.share_x_fail_fail_again_in_y)}; Y failure rate among scenes that succeeded in X "
             f"{fm(A.y_fail_rate_given_x_success)}; X's three hardest tasks ({A.x_three_hardest_tasks}) hold "
             f"{fm(A.share_x_fail_in_x_three_hardest)} of X's and {fm(A.share_y_fail_in_x_three_hardest)} of Y's failures")
    if "len_all_diff_mean" in R:
        L.append(f"- trajectory length (env steps), all keys: mean X {A.len_all_mean_x:.1f} vs Y {A.len_all_mean_y:.1f}, "
                 f"diff mean {A.len_all_diff_mean:+.1f} median {A.len_all_diff_median:+.1f}, identical "
                 f"{100 * A.len_all_identical_share:.0f} %, Spearman {A.len_all_spearman:.3f}, Wilcoxon p "
                 f"{A.len_all_wilcoxon_p:.3g}")
        if "len_both_succ_diff_mean" in R and np.isfinite(A.get("len_both_succ_diff_mean", np.nan)):
            L.append(f"- both succeed ({int(A.len_both_succ_n)} keys): mean X {A.len_both_succ_mean_x:.1f} vs Y "
                     f"{A.len_both_succ_mean_y:.1f}, diff mean {A.len_both_succ_diff_mean:+.1f}, Spearman "
                     f"{A.len_both_succ_spearman:.3f}, Wilcoxon p {A.len_both_succ_wilcoxon_p:.3g}")
    L += ["", "| task | pairs | success X % | success Y % | X − Y | failures X | failures Y | both succ | X only | Y only | "
          "both fail | McNemar p | phi |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in R.iterrows():
        L.append(f"| {r.task} | {r.n_pairs} | {r.succ_x:.1f} | {r.succ_y:.1f} | {r.diff_x_minus_y:+.1f} | {r.n_fail_x} | "
                 f"{r.n_fail_y} | {r.both_succ} | "
                 f"{r.x_only} | {r.y_only} | {r.both_fail} | {r.mcnemar_exact_p:.3g} | "
                 f"{'n/a' if not np.isfinite(r.phi) else f'{r.phi:.3f}'} |")
    (out / f"{name}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
