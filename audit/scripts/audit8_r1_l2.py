"""[exp-Audit8] Level-2 recomputation of R1 (rehearsal on locked scenes) from the saved per-row scores.

Own code only (numpy); imports nothing from the project. Read-only on results/method_own/eval_rim/.
Definitions re-implemented from the conventions recorded in RESULT.json meta.conventions and src/method_own/metrics.py:
  window   c = min(L, max(1, ceil(q * limit_calls))); episode score = max over calls 0..c-1
  run0     q -> 0 (first call); RIM uses its prior-only score there
  pairs    failure x at-risk success (L >= raw cut) of the same task, formed inside one scoring unit, ties 0.5
  snap     learned probes' window scores tie-snapped at 1e-6 within the unit's evaluated episodes (group min)
  seedmean mean of the three seeds' AUROCs
  task bootstrap: tasks resampled with replacement, pair sums of a task weighted by its multiplicity (ratio of sums);
           differences paired inside every draw. My own RNG (seed 8_2026_1121 + rep), 20 x 2,000 draws.
Output: scratch/audit8/r1_l2.tsv (own value, file value, |diff|), scratch/audit8/r1_l2_boot.tsv
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import csv
import json
import math
from collections import defaultdict
import numpy as np

R = _AUDIT_ROOT
SD = f"{R}/results/method_own/eval_rim/scores"
OUT = f"{R}/scratch/audit8"
res = json.load(open(f"{R}/results/method_own/eval_rim/RESULT.json"))["rows"]

eps = {}
with open(f"{SD}/episodes.tsv") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        eps[r["uid"]] = dict(task=r["task"], scene=r["scene"], unit=r["unit"], label=int(r["label"]),
                             L=int(r["n_calls"]), lim=int(r["limit_calls"]))


def load(name, prefix="v_"):
    z = np.load(f"{SD}/{name}.npz")
    keys, off = list(z["keys"]), z["off"]
    out = {}
    for f in z.files:
        if f.startswith(prefix):
            out[f[len(prefix):]] = {k: z[f][off[j]:off[j + 1]] for j, k in enumerate(keys)}
    return keys, out


_, REF = load("references")
PROBES = {k for k in REF if k.startswith(("actprobe", "safe"))}


def snap(v, tol=1e-6):
    o = np.argsort(v, kind="stable")
    sv = v[o]
    out = np.empty_like(v)
    i = 0
    n = len(sv)
    while i < n:              # own loop: chain consecutive gaps <= tol, value = group minimum
        j = i
        while j + 1 < n and sv[j + 1] - sv[j] <= tol:
            j += 1
        out[o[i:j + 1]] = sv[i]
        i = j + 1
    return out


def windows(S, U, q):
    w = {}
    for u in U:
        e = eps[u]
        raw = max(1, math.ceil(q * e["lim"]))
        c = min(raw, e["L"])
        w[u] = float(np.max(S[u][:c]))
    return w


def task_sums(S, U, q, probe):
    """{task: (U_sum, N_sum)} over units (pairs inside a unit)."""
    w = windows(S, U, q)
    byu = defaultdict(list)
    for u in U:
        byu[eps[u]["unit"]].append(u)
    tot = defaultdict(lambda: [0.0, 0.0])
    for un, us in byu.items():
        v = np.array([w[u] for u in us])
        if probe:
            v = snap(v)
        vv = dict(zip(us, v))
        for t in sorted({eps[u]["task"] for u in us}):
            F = [vv[u] for u in us if eps[u]["task"] == t and eps[u]["label"] == 1]
            Sx = [vv[u] for u in us if eps[u]["task"] == t and eps[u]["label"] == 0
                  and eps[u]["L"] >= max(1, math.ceil(q * eps[u]["lim"]))]
            if not F or not Sx:
                continue
            a, b = np.array(F)[:, None], np.array(Sx)[None, :]
            tot[t][0] += float((a > b).sum() + 0.5 * (a == b).sum())
            tot[t][1] += a.size * b.size
    return dict(tot)


def auc(ts):
    return 100 * sum(x[0] for x in ts.values()) / sum(x[1] for x in ts.values())


def boot_task(ts_a, ts_b, rng, B):
    tasks = sorted(set(ts_a) | set(ts_b))
    Ua = np.array([ts_a.get(t, (0, 0))[0] for t in tasks]); Na = np.array([ts_a.get(t, (0, 0))[1] for t in tasks])
    Ub = np.array([ts_b.get(t, (0, 0))[0] for t in tasks]); Nb = np.array([ts_b.get(t, (0, 0))[1] for t in tasks])
    m = rng.multinomial(len(tasks), np.full(len(tasks), 1 / len(tasks)), size=B).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        d = 100 * (m @ Ua) / (m @ Na) - 100 * (m @ Ub) / (m @ Nb)
    d = d[np.isfinite(d)]
    return np.percentile(d, 2.5), np.percentile(d, 97.5)


ROWS = [r for r in res]
QS = (("run0", 1e-9), ("run25", 0.25))
REFN = ["stac_single", "actprobe", "safe_lstm", "safe_mlp"]
lines = ["row\tquantity\town\tfile\tabsdiff"]
store = {}
for row in ROWS:
    keys, X = load(f"row_{row}")
    comp, prior = X["comp"], X["prior"]
    assert len(keys) == res[row]["n_eps"], row
    for tag, q in QS:
        S = prior if tag == "run0" else comp
        ta = task_sums(S, keys, q, False)
        own = auc(ta)
        store[(row, tag, "rim")] = ta
        lines.append(f"{row}\t{tag}\t{own:.6f}\t{res[row][tag]:.6f}\t{abs(own - res[row][tag]):.2e}")
        for rn in REFN:
            tr = task_sums(REF[rn], keys, q, rn in PROBES)
            store[(row, tag, rn)] = tr
            fv = res[row].get(f"{rn}_{tag}")
            lines.append(f"{row}\t{rn}_{tag}\t{auc(tr):.6f}\t{fv:.6f}\t{abs(auc(tr) - fv):.2e}")
            fd = res[row].get(f"d_{rn}_{tag}")
            lines.append(f"{row}\td_{rn}_{tag}\t{own - auc(tr):.6f}\t{fd:.6f}\t{abs(own - auc(tr) - fd):.2e}")
            if rn in ("actprobe", "safe_lstm", "safe_mlp"):
                sm = np.mean([auc(task_sums(REF[f"{rn}_seed{s}"], keys, q, True)) for s in range(3)])
                fv = res[row].get(f"{rn}_seedmean_{tag}")
                lines.append(f"{row}\t{rn}_seedmean_{tag}\t{sm:.6f}\t{fv:.6f}\t{abs(sm - fv):.2e}")
open(f"{OUT}/r1_l2.tsv", "w").write("\n".join(lines) + "\n")
mx = max(float(l.split("\t")[4]) for l in lines[1:])
print("level-2 point estimates: rows", len(ROWS), "quantities", len(lines) - 1, "max |own - file|", mx)

# task-level bootstrap with own resampling, 20 reps x 2,000 draws
BROWS = [("rim_exact_m1_all_gbt", "actprobe"), ("rim_exact_m1_all_gbt", "stac_single"),
         ("rim_disp_3mm_all_gbt", "actprobe"), ("rim_disp_3mm_all_gbt", "stac_single"),
         ("rim_exact_m1_stac", "actprobe"), ("rim_disp_3mm_stac", "actprobe"),
         ("rim_disp_3mm_m3_all_gbt", "actprobe"), ("rim_disp_3mm_m3_stac", "actprobe"),
         ("rim_disp_1mm_stac", "actprobe"), ("rim_geometry_pre_stac", "stac_single")]
bl = ["row\tref\trep_lo_mean\trep_lo_sd\trep_hi_mean\trep_hi_sd\tfile_lo\tfile_hi\tz_lo\tz_hi"]
for row, rn in BROWS:
    los, his = [], []
    for rep in range(20):
        rng = np.random.default_rng(820261121 + rep)
        lo, hi = boot_task(store[(row, "run25", "rim")], store[(row, "run25", rn)], rng, 2000)
        los.append(lo); his.append(hi)
    flo, fhi = res[row][f"d_{rn}_run25_task"]
    mlo, slo, mhi, shi = np.mean(los), np.std(los, ddof=1), np.mean(his), np.std(his, ddof=1)
    bl.append(f"{row}\t{rn}\t{mlo:.3f}\t{slo:.3f}\t{mhi:.3f}\t{shi:.3f}\t{flo:.3f}\t{fhi:.3f}\t"
              f"{(flo - mlo) / slo:+.2f}\t{(fhi - mhi) / shi:+.2f}")
open(f"{OUT}/r1_l2_boot.tsv", "w").write("\n".join(bl) + "\n")
print("\n".join(bl))
