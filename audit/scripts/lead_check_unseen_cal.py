"""Lead's independent check of experiment H-U: does a global conformal threshold calibrated on validation
successes of OTHER tasks keep its nominal rate on unseen test tasks? Whole-episode maxima; own code for the
threshold (ceil((n+1)(1-alpha))-th smallest calibration maximum; alarm if score >= tau)."""
import json, glob, math, sys, numpy as np
root = "results/audit_CV"
SUCC = 0  # label 0 = success, 1 = failure (ActProbe convention; checked on episode lengths)
def load(d, split):
    ep = json.load(open(f"{d}/{'val_' if split=='val' else ''}episodes.json"))
    z = np.load(f"{d}/{'val_' if split=='val' else ''}scores.npz")
    mx = np.array([np.max(z[f"episode_{i}"]) for i in range(len(ep))])
    lab = np.array([e["label"] for e in ep])
    return mx, lab
def tau(cal, a):
    n = len(cal); k = math.ceil((n + 1) * (1 - a))
    if k > n: return np.inf
    return np.sort(cal)[k - 1]
for bm in ["pi0_libero", "openvla_libero", "groot_robocasa", "pi05_robocasa", "pi05_robocasa_multistage"]:
    for det, dirs in [("stac_cumsum", "baselines/{bm}/{f}/stac_cumsum"), ("full", "runs/{bm}/{f}/full/seed{s}"), ("feat_only", "runs/{bm}/{f}/feat_only/seed{s}")]:
        out = []
        for a in (0.05, 0.10, 0.15, 0.20):
            per_seed = []
            for s in ([0] if det == "stac_cumsum" else [0, 1, 2]):
                fp = n = 0
                for fd in sorted(glob.glob(f"{root}/folds/{bm}/unseen_*.json")):
                    f = fd.split("/")[-1][:-5]
                    d = f"{root}/" + dirs.format(bm=bm, f=f, s=s)
                    vm, vl = load(d, "val"); tm, tl = load(d, "test")
                    # label convention: find which value marks success via result/meta is not needed: check both
                    t = tau(vm[vl == SUCC], a)
                    fp += int(np.sum(tm[tl == SUCC] >= t)); n += int(np.sum(tl == SUCC))
                per_seed.append(100 * fp / n)
            out.append(f"{np.mean(per_seed):.1f}")
        print(bm, det, " ".join(out))
