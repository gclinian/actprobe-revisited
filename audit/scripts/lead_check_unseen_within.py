"""Lead's check: on unseen tasks, is the decision-value advantage of the learned action-only probe over
STAC-Single (one global threshold, whole episode) a matter of same-task discrimination or of cross-task
comparability of the score? Per test task: false-alarm rate on successes, detection rate on failures, at the
threshold calibrated on validation successes of other tasks (alpha = 0.10, order-statistic threshold).
Reports pair-weighted same-task informedness (TPR_g - FPR_g), the spread of FPR_g over tasks (success-weighted
sd), and the share of failure time saved."""
import json, glob, math, numpy as np
root = "results/audit_CV"; SUCC = 0; A = 0.10
def load(d, split):
    pre = "val_" if split == "val" else ""
    ep = json.load(open(f"{d}/{pre}episodes.json")); z = np.load(f"{d}/{pre}scores.npz")
    return ep, [np.asarray(z[f"episode_{i}"], float) for i in range(len(ep))]
def tau(cal, a):
    n = len(cal); k = math.ceil((n + 1) * (1 - a))
    return np.inf if k > n else np.sort(cal)[k - 1]
print("setting det | lost% caught% saved% | same-task informedness | sd of per-task FPR | per-task FPR min..max")
for bm in ["pi0_libero", "openvla_libero", "groot_robocasa", "pi05_robocasa", "pi05_robocasa_multistage"]:
    for det, pat, seeds in [("stac", "baselines/{bm}/{f}/stac_cumsum", [0]), ("feat_only", "runs/{bm}/{f}/feat_only/seed{s}", [0, 1, 2]), ("full", "runs/{bm}/{f}/full/seed{s}", [0, 1, 2])]:
        rows = []
        for s in seeds:
            tasks = {}
            for fd in sorted(glob.glob(f"{root}/folds/{bm}/unseen_*.json")):
                f = fd.split("/")[-1][:-5]; d = f"{root}/" + pat.format(bm=bm, f=f, s=s)
                vep, vsc = load(d, "val"); tep, tsc = load(d, "test")
                t = tau(np.array([np.max(x) for e, x in zip(vep, vsc) if e["label"] == SUCC]), A)
                for e, x in zip(tep, tsc):
                    hit = np.where(x >= t)[0]
                    al = len(hit) > 0; saved = (len(x) - 1 - hit[0]) if al else 0
                    g = tasks.setdefault(e["task_id"], dict(ns=0, fa=0, nf=0, det=0, saved=0, flen=0))
                    if e["label"] == SUCC: g["ns"] += 1; g["fa"] += al
                    else: g["nf"] += 1; g["det"] += al; g["saved"] += saved; g["flen"] += len(x)
            ns = sum(g["ns"] for g in tasks.values()); nf = sum(g["nf"] for g in tasks.values())
            lost = 100 * sum(g["fa"] for g in tasks.values()) / ns; caught = 100 * sum(g["det"] for g in tasks.values()) / nf
            savedp = 100 * sum(g["saved"] for g in tasks.values()) / sum(g["flen"] for g in tasks.values())
            both = [g for g in tasks.values() if g["ns"] and g["nf"]]
            w = np.array([g["ns"] * g["nf"] for g in both], float)
            inf = 100 * np.sum(w * np.array([g["det"] / g["nf"] - g["fa"] / g["ns"] for g in both])) / w.sum()
            fp = np.array([g["fa"] / g["ns"] for g in tasks.values() if g["ns"]]); wn = np.array([g["ns"] for g in tasks.values() if g["ns"]], float)
            m = np.sum(wn * fp) / wn.sum(); sd = 100 * math.sqrt(np.sum(wn * (fp - m) ** 2) / wn.sum())
            rows.append((lost, caught, savedp, inf, sd, 100 * fp.min(), 100 * fp.max()))
        r = np.mean(rows, 0)
        print(f"{bm:26s} {det:9s} | {r[0]:5.1f} {r[1]:5.1f} {r[2]:5.1f} | {r[3]:5.1f} | {r[4]:5.1f} | {r[5]:.0f}..{r[6]:.0f}")
