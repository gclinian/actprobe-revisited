"""[exp-Audit9a] Level-2 check of Q52 (rounds/09/REPORT.md §2.1).

(1) Frontier contrasts: own aggregation of the per-draw frontier arrays in scratch/q52/jobs/*.pkl
    (index 0 = point estimate, 1..2000 = task draws): mean over five settings per draw index, differences per draw,
    2.5 / 97.5 percentiles.
(2) Same-task AUROC at q = .25 on seen folds (stack seed mean - ActProbe ens, and the other two contrasts) recomputed
    from the SAVED test scores with my own window / pair / tie code and my OWN task-cluster resampling
    (20 runs x 2000 draws, own seeds); Monte-Carlo sd of the endpoints reported.
Score ACCESS uses m_eval.ref_scores / var_scores and method.data.cache (pure loaders, no run started); the metric and
the resampling are mine.
CPU only, one thread.
"""
import os
for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import json, math, pickle, sys
from pathlib import Path
import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
OUT = RUN / "scratch/audit9a"
OUT.mkdir(parents=True, exist_ok=True)
SET = ["pi0_libero", "openvla_libero", "groot_robocasa", "pi05_robocasa", "pi05_robocasa_multistage"]
SHORT = dict(pi0_libero="pi0", openvla_libero="OpenVLA", groot_robocasa="GR00T", pi05_robocasa="pi0.5-S",
             pi05_robocasa_multistage="pi0.5-L")
lines = []


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    lines.append(s)


def iv(x):
    x = np.asarray(x)[1:]
    x = x[np.isfinite(x)]
    return np.percentile(x, 2.5), np.percentile(x, 97.5)


def fmt(x):
    pt = x[0]
    lo, hi = iv(x)
    return f"{pt:+.2f} [{lo:+.2f}, {hi:+.2f}]"


# ------------------------------------------------------------------ (1) frontier from job files
J = {(b, p): pickle.load(open(RUN / f"scratch/q52/jobs/{b}_{p}.pkl", "rb")) for b in SET for p in ("seen", "unseen")}
P("## (1) frontier 3-12 % mean, own aggregation of scratch/q52/jobs")
for prot in ("seen", "unseen"):
    rows = {}
    for b in SET:
        fm, fe = J[(b, prot)]["frontier"]["mean"], J[(b, prot)]["frontier"]["ens"]
        rows[b] = dict(ap_m=fm["gate+timer+ActProbe"]["m"], ap_e=fe["gate+timer+ActProbe"]["m"],
                       st_m=fm["gate+timer+stack evidence"]["m"], st_e=fe["gate+timer+stack evidence"]["m"],
                       stac=fm["gate+timer+STAC"]["m"], gt=fm["gate+timer"]["m"])
    mean5 = {k: np.mean([rows[b][k] for b in SET], 0) for k in rows[SET[0]]}
    P(f"[{prot}] levels mean5: " + ", ".join(f"{k} {mean5[k][0]:.2f}" for k in mean5))
    for b in SET:
        P(f"[{prot}] level {SHORT[b]}: " + ", ".join(f"{k} {rows[b][k][0]:.2f}" for k in rows[b]))
    for name, a, c in (("stack(mean)-AP(mean)", "st_m", "ap_m"), ("stack(mean)-AP(ens)", "st_m", "ap_e"),
                       ("stack(ens)-AP(ens)", "st_e", "ap_e"), ("AP(ens)-AP(mean)", "ap_e", "ap_m"),
                       ("stack(ens)-stack(mean)", "st_e", "st_m")):
        P(f"[{prot}] {name} mean5: {fmt(mean5[a] - mean5[c])}")
        P(f"[{prot}] {name} per setting: " + "; ".join(f"{SHORT[b]} {fmt(rows[b][a] - rows[b][c])}" for b in SET))
    # check same draws: STAC row identical in mean and ens frontier runs
    d = max(np.max(np.abs(J[(b, prot)]["frontier"]["mean"]["gate+timer+STAC"]["m"] -
                          J[(b, prot)]["frontier"]["ens"]["gate+timer+STAC"]["m"])) for b in SET)
    P(f"[{prot}] max |STAC row (mean run) - STAC row (ens run)| over 2001 entries and 5 settings = {d:.2e}")

# same-task points stored in the jobs
P("## same-task q .25 points stored in jobs (seen / unseen)")
for prot in ("seen", "unseen"):
    v = {k: np.mean([J[(b, prot)]["auroc"][m][a]["run25"] for b in SET]) for k, (m, a) in
         dict(st_m=("stack", "mean"), st_e=("stack", "ens"), ap_m=("actprobe", "mean"), ap_e=("actprobe", "ens")).items()}
    P(f"[{prot}] mean5 " + ", ".join(f"{k} {x:.3f}" for k, x in v.items()))

# ------------------------------------------------------------------ (2) own same-task AUROC from saved scores
import m_eval as ME  # noqa: E402  (__main__-guarded; loaders only)
import cv_lib as CL  # noqa: E402  (meta only)

TIE = 1e-6


def snap(v, tol=TIE):
    o = np.argsort(v, kind="stable")
    sv = v[o]
    gid = np.concatenate([[0], np.cumsum(np.diff(sv) > tol)])
    first = sv[np.searchsorted(gid, gid)]
    out = np.empty_like(v)
    out[o] = first
    return out


def pair_stats(b, folds, R, per_fold, use_snap, q=0.25):
    """Per test task: (numerator, number of pairs) of failure-vs-success pairs inside one fold and one task, both
    still running at the cut (L >= ceil(q T_g)), window = running max over calls [0, min(L, cut))."""
    E = ME.D.cache(b)["episodes"]
    Tg = CL.meta(b)["cohort_T_g"]
    acc = {}
    for f in folds:
        ids = R[f]["test"]
        L = np.array([E[i]["length"] for i in ids])
        y = np.array([E[i]["label"] for i in ids])
        t = np.array([E[i]["task_id"] for i in ids])
        raw = np.array([max(1, math.ceil(q * Tg[str(x)] if str(x) in Tg else q * Tg[x])) for x in t])
        cut = np.minimum(raw, L)
        v = np.array([float(np.asarray(per_fold[f]["test"][i][1])[:c].max()) for i, c in zip(ids, cut)])
        if use_snap:
            v = snap(v)
        run = L >= raw
        for task in np.unique(t):
            m = run & (t == task)
            vf, vs = v[m & (y == 1)], v[m & (y == 0)]
            if len(vf) == 0 or len(vs) == 0:
                continue
            d = vf[:, None] - vs[None, :]
            num = float((d > 0).sum() + 0.5 * (d == 0).sum())
            a = acc.setdefault(task, [0.0, 0])
            a[0] += num
            a[1] += d.size
    return acc


def load(b, prot):
    folds = ME.D.folds(b, prot)
    R = {f: ME.roles(b, f, False) for f in folds}
    ap = [{f: ME.ref_scores(b, f, "full", s, R[f], False)[0] for f in folds} for s in ME.SEEDS]
    st = [{f: ME.var_scores("test_ec64ef7", "stack_shrunk", b, f, s) for f in folds} for s in ME.SEEDS]
    ap_e = {f: ME.ens([x[f] for x in ap]) for f in folds}
    st_e = {f: ME.ens([x[f] for x in st]) for f in folds}
    return folds, R, ap, st, ap_e, st_e


P("## (2) own same-task AUROC q .25, seen folds, own task resampling")
NRUN, NB = 20, 2000
stats = {}
for b in SET:
    folds, R, ap, st, ap_e, st_e = load(b, "seen")
    s = dict(ap_seeds=[pair_stats(b, folds, R, x, True) for x in ap],
             st_seeds=[pair_stats(b, folds, R, x, False) for x in st],
             ap_e=pair_stats(b, folds, R, ap_e, True), st_e=pair_stats(b, folds, R, st_e, False))
    tasks = sorted(s["ap_e"].keys(), key=str)
    for k in ("ap_seeds", "st_seeds"):
        for d in s[k]:
            assert sorted(d.keys(), key=str) == tasks
    assert sorted(s["st_e"].keys(), key=str) == tasks
    stats[b] = (tasks, s)
    au = lambda d: 100 * sum(d[t][0] for t in tasks) / sum(d[t][1] for t in tasks)  # noqa: E731
    own = dict(ap_m=np.mean([au(d) for d in s["ap_seeds"]]), ap_e=au(s["ap_e"]),
               st_m=np.mean([au(d) for d in s["st_seeds"]]), st_e=au(s["st_e"]))
    job = J[(b, "seen")]["auroc"]
    fil = dict(ap_m=job["actprobe"]["mean"]["run25"], ap_e=job["actprobe"]["ens"]["run25"],
               st_m=job["stack"]["mean"]["run25"], st_e=job["stack"]["ens"]["run25"])
    P(f"{SHORT[b]} own/file: " + ", ".join(f"{k} {own[k]:.4f}/{fil[k]:.4f}" for k in own) + f"; tasks {len(tasks)}")
    stats[b] = (tasks, s, own)


def draws_for(b, rng, nb):
    tasks, s, _ = stats[b]
    nT = len(tasks)
    W = np.stack([np.bincount(rng.integers(0, nT, nT), minlength=nT) for _ in range(nb)]).astype(float)

    def au(d):
        num = np.array([d[t][0] for t in tasks])
        den = np.array([d[t][1] for t in tasks], float)
        return 100 * (W @ num) / (W @ den)
    return dict(ap_m=np.mean([au(d) for d in s["ap_seeds"]], 0), ap_e=au(s["ap_e"]),
                st_m=np.mean([au(d) for d in s["st_seeds"]], 0), st_e=au(s["st_e"]))


pts = {k: np.mean([stats[b][2][k] for b in SET]) for k in ("ap_m", "ap_e", "st_m", "st_e")}
CON = (("stack(mean)-AP(mean)", "st_m", "ap_m"), ("stack(mean)-AP(ens)", "st_m", "ap_e"), ("stack(ens)-AP(ens)", "st_e", "ap_e"))
res = {c[0]: dict(lo=[], hi=[]) for c in CON}
per_set = {(c[0], b): dict(lo=[], hi=[]) for c in CON for b in SET}
for r in range(NRUN):
    rng = np.random.default_rng(911_000 + r)
    D_ = {b: draws_for(b, rng, NB) for b in SET}
    for name, a, c in CON:
        x = np.mean([D_[b][a] - D_[b][c] for b in SET], 0)
        x = x[np.isfinite(x)]
        res[name]["lo"].append(np.percentile(x, 2.5))
        res[name]["hi"].append(np.percentile(x, 97.5))
        for b in SET:
            y = D_[b][a] - D_[b][c]
            y = y[np.isfinite(y)]
            per_set[(name, b)]["lo"].append(np.percentile(y, 2.5))
            per_set[(name, b)]["hi"].append(np.percentile(y, 97.5))
summary = {}
for name, a, c in CON:
    lo, hi = np.array(res[name]["lo"]), np.array(res[name]["hi"])
    pt = pts[a] - pts[c]
    P(f"seen mean5 {name}: point {pt:+.3f}; lower {lo.mean():+.3f} (MC sd {lo.std(ddof=1):.3f}); "
      f"upper {hi.mean():+.3f} (MC sd {hi.std(ddof=1):.3f})")
    summary[name] = dict(point=pt, lo=lo.tolist(), hi=hi.tolist())
    for b in SET:
        l2, h2 = np.array(per_set[(name, b)]["lo"]), np.array(per_set[(name, b)]["hi"])
        P(f"   {SHORT[b]}: point {stats[b][2][a] - stats[b][2][c]:+.3f}; [{l2.mean():+.2f} ({l2.std(ddof=1):.2f}), "
          f"{h2.mean():+.2f} ({h2.std(ddof=1):.2f})]")
json.dump(summary, open(OUT / "q52_l2_sametask.json", "w"))
(OUT / "q52_l2.txt").write_text("\n".join(lines) + "\n")


# ------------------------------------------------------------------ (3) convention check: pair weight k^2 vs k
# m_eval.Boot weights EPISODES by their task's multiplicity k, so a same-task pair gets k * k (literal duplication of a
# task cluster, cross-copy pairs counted). My section (2) weights a task's pairs by k. Here: k^2 with my own draws,
# and the file's own stored draws (J[..]['draws'][..]['tasks'][:, 2] = run25) aggregated by me.
P("## (3) pair weight k^2 (literal cluster duplication), own draws; and the job files' stored task draws")


def draws_sq(b, rng, nb):
    tasks, s, _ = stats[b]
    nT = len(tasks)
    W = np.stack([np.bincount(rng.integers(0, nT, nT), minlength=nT) for _ in range(nb)]).astype(float) ** 2

    def au(d):
        num = np.array([d[t][0] for t in tasks])
        den = np.array([d[t][1] for t in tasks], float)
        return 100 * (W @ num) / (W @ den)
    return dict(ap_m=np.mean([au(d) for d in s["ap_seeds"]], 0), ap_e=au(s["ap_e"]),
                st_m=np.mean([au(d) for d in s["st_seeds"]], 0), st_e=au(s["st_e"]))


res2 = {c[0]: dict(lo=[], hi=[]) for c in CON}
for r in range(NRUN):
    rng = np.random.default_rng(922_000 + r)
    D_ = {b: draws_sq(b, rng, NB) for b in SET}
    for name, a, c in CON:
        x = np.mean([D_[b][a] - D_[b][c] for b in SET], 0)
        x = x[np.isfinite(x)]
        res2[name]["lo"].append(np.percentile(x, 2.5))
        res2[name]["hi"].append(np.percentile(x, 97.5))
for name, a, c in CON:
    lo, hi = np.array(res2[name]["lo"]), np.array(res2[name]["hi"])
    fd = np.mean([J[(b, "seen")]["draws"][{"st": "stack", "ap": "actprobe"}[a[:2]]][{"m": "mean", "e": "ens"}[a[3]]]["tasks"][:, 2]
                  - J[(b, "seen")]["draws"][{"st": "stack", "ap": "actprobe"}[c[:2]]][{"m": "mean", "e": "ens"}[c[3]]]["tasks"][:, 2]
                  for b in SET], 0)
    fd = fd[np.isfinite(fd)]
    P(f"seen mean5 {name} k^2: lower {lo.mean():+.3f} (MC sd {lo.std(ddof=1):.3f}); upper {hi.mean():+.3f} "
      f"(MC sd {hi.std(ddof=1):.3f}); file draws -> [{np.percentile(fd, 2.5):+.3f}, {np.percentile(fd, 97.5):+.3f}]")
(OUT / "q52_l2.txt").write_text("\n".join(lines) + "\n")
