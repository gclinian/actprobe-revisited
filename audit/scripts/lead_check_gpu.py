"""Lead's own reading of the pi0.5 GPU re-run check; read-only, prints only.
Original episodes: data/pi05_nominal/campaign6 (+ rerun_b*). Re-runs on GPU 1: data/pi05_nominal/campaign6_gpucheck.
The re-run sample is all failures recorded on a GPU plus as many of its successes, so rates are reconstructed:
  re-run failure rate of the GPU's episodes = f * P(re-run fails | original failed) + (1 - f) * P(re-run fails | original succeeded),
with f the original failure rate of all episodes recorded on that GPU. Bootstrap: re-run episodes resampled within
(GPU, original outcome); f resampled binomially from the GPU's episode count."""
import collections, datetime, glob, json
import numpy as np
rng = np.random.default_rng(0)
orig = {}
for f in ["data/pi05_nominal/campaign6/episodes.jsonl"]:
    for l in open(f):
        r = json.loads(l)
        if not r.get("error"):
            orig[r["key"]] = r
re = {}
for l in open("data/pi05_nominal/campaign6_gpucheck/episodes.jsonl"):
    r = json.loads(l)
    if not r.get("error"):
        re[r["key"]] = r
cut = datetime.datetime(2026, 11, 19, 10, 24).timestamp()
print(f"original episodes {len(orig)}, re-runs finished {len(re)}")
for g in ("0", "1"):
    eps = [r for r in orig.values() if str(r.get("gpu")) == g]
    n = len(eps); nf = sum(1 for r in eps if not r["success"]); f = nf / n
    rr = [(orig[k], v) for k, v in re.items() if str(orig[k].get("gpu")) == g]
    F = [int(not b["success"]) for a, b in rr if not a["success"]]
    S = [int(not b["success"]) for a, b in rr if a["success"]]
    same_len = sum(1 for a, b in rr if a["T"] == b["T"] and a["success"] == b["success"])
    if not F or not S:
        print(f"GPU {g}: too few re-runs"); continue
    rec = f * np.mean(F) + (1 - f) * np.mean(S)
    flip = f * (1 - np.mean(F)) + (1 - f) * np.mean(S)
    bs = []
    for _ in range(4000):
        fb = rng.binomial(n, f) / n
        Fb = rng.choice(F, len(F)); Sb = rng.choice(S, len(S))
        bs.append((fb * Fb.mean() + (1 - fb) * Sb.mean() - fb, fb * (1 - Fb.mean()) + (1 - fb) * Sb.mean()))
    bs = np.array(bs); lo, hi = np.percentile(bs[:, 0], [2.5, 97.5]); l2, h2 = np.percentile(bs[:, 1], [2.5, 97.5])
    print(f"GPU {g}: {n} episodes, original failure rate {100*f:.1f} % ({nf}); re-runs {len(rr)} "
          f"(same outcome and length: {same_len}); original failures failing again {sum(F)}/{len(F)}; original successes "
          f"failing {sum(S)}/{len(S)}; reconstructed re-run failure rate {100*rec:.1f} %, minus original "
          f"{100*(rec-f):+.1f} [{100*lo:+.1f}, {100*hi:+.1f}] points; reconstructed share of outcomes that differ "
          f"{100*flip:.1f} % [{100*l2:.1f}, {100*h2:.1f}]")
    for name, sel in (("before 10:24", lambda r: r["t_end"] < cut), ("from 10:24", lambda r: r["t_end"] >= cut)):
        e2 = [r for r in eps if sel(r)]
        if not e2: continue
        f2 = np.mean([not r["success"] for r in e2])
        F2 = [int(not b["success"]) for a, b in rr if not a["success"] and sel(a)]
        S2 = [int(not b["success"]) for a, b in rr if a["success"] and sel(a)]
        if F2 and S2:
            print(f"    {name}: {len(e2)} episodes, original {100*f2:.1f} %; failures failing again {sum(F2)}/{len(F2)}, "
                  f"successes failing {sum(S2)}/{len(S2)}; reconstructed {100*(f2*np.mean(F2)+(1-f2)*np.mean(S2)):.1f} %")

# --- added after the first look: the re-run successes were sampled to match the TASK MIX OF THE FAILURES, so they
# over-represent hard tasks; the reconstruction above is biased upward. Stratified version: per task t,
# f_t * P_t(re-run fails | original failed) + (1 - f_t) * P_t(re-run fails | original succeeded), weighted by the
# GPU's episode count in the task. Tasks without a re-run success use the pooled value of the other such tasks
# (stated when it happens). Bootstrap over re-run episodes within (task, original outcome) and binomial f_t.
print("\nStratified by task:")
short = lambda t: t.split("/")[-1][:28]
for g in ("0", "1"):
    eps = [r for r in orig.values() if str(r.get("gpu")) == g]
    rr = [(orig[k], v) for k, v in re.items() if str(orig[k].get("gpu")) == g]
    tasks = sorted({r["task"] for r in eps})
    cell = {}
    for t in tasks:
        e = [r for r in eps if r["task"] == t]
        F = [int(not b["success"]) for a, b in rr if a["task"] == t and not a["success"]]
        S = [int(not b["success"]) for a, b in rr if a["task"] == t and a["success"]]
        cell[t] = (len(e), sum(1 for r in e if not r["success"]), F, S)
    poolS = [x for t in tasks for x in cell[t][3] if len(cell[t][3]) < 3]
    def est(draw=False):
        num = den = flip = 0.0
        for t in tasks:
            n, nf, F, S = cell[t]
            f = (rng.binomial(n, nf / n) / n) if draw else nf / n
            Fs = (rng.choice(F, len(F)) if draw else np.array(F)) if F else np.array([np.nan])
            Suse = S if len(S) >= 3 else (poolS if poolS else S)
            Ss = (rng.choice(Suse, len(Suse)) if draw else np.array(Suse)) if len(Suse) else np.array([0.0])
            pF = np.nanmean(Fs) if F else 0.0
            pS = Ss.mean()
            num += n * (f * pF + (1 - f) * pS); flip += n * (f * (1 - pF) + (1 - f) * pS); den += n
        return num / den, flip / den
    n_all = len(eps); f_all = sum(1 for r in eps if not r["success"]) / n_all
    rec, flip = est()
    bs = np.array([est(True) for _ in range(3000)])
    lo, hi = np.percentile(bs[:, 0] - f_all, [2.5, 97.5]); l2, h2 = np.percentile(bs[:, 1], [2.5, 97.5])
    print(f"GPU {g}: original {100*f_all:.1f} %; reconstructed re-run failure rate {100*rec:.1f} %, minus original "
          f"{100*(rec-f_all):+.1f} [{100*lo:+.1f}, {100*hi:+.1f}] points; share of outcomes that differ {100*flip:.1f} % "
          f"[{100*l2:.1f}, {100*h2:.1f}]")
    for t in tasks:
        n, nf, F, S = cell[t]
        print(f"    {short(t):28s} episodes {n:4d}, failures {nf:3d}; failures failing again {sum(F)}/{len(F)}; successes failing {sum(S)}/{len(S)}")
