"""Round-2 audit pass 2B, fork H1: complete pi0.5 set (pi05_full) - numbers in the changed REPORT lines, recomputed
from features, partition.json, window_scores_{A,B}.csv.gz and per-run test_scores.npz with own code (logic of
audit_r02b_g1.py). Reads scripts/audit_r02c_h1_set.json (set check). Writes scripts/audit_r02c_h1_rows.csv."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv, glob, json, math, os, subprocess
from collections import Counter, defaultdict
import numpy as np
import pandas as pd

RUN = _WM_RUN
W = RUN + "/worktrees/worldmodel"
TAG = "pi05_full"
PRED = f"{RUN}/data/an/pred/{TAG}"
NB = int(os.environ.get("NB", "1000"))
rows = []


def r(x, nd=1):
    q = 10 ** nd
    return f"{math.floor(abs(x) * q + 0.5) / q * (1 if x >= 0 else -1):.{nd}f}"


def sg(x, nd=1):
    s = r(x, nd)
    return ("+" + s if not s.startswith("-") else "−" + s[1:]) if s not in ("0.0", "-0.0") else "0.0"


def add(loc, qt, cv, src, rv, status=None, note=""):
    if status is None:
        status = "match" if str(cv) == str(rv) else "wrong"
    rows.append(dict(id=f"H1-{len(rows) + 1:03d}", location=loc, quoted_text=qt, claimed_value=cv, source=src,
                     rederived_value=rv, status=status, note=note))
    print(f"[{status:>13}] {loc} | {qt[:60]} | c={cv} | r={str(rv)[:150]}", flush=True)


# ------------------------------------------------------------------ A. the set (from audit_r02c_h1_set.py)
S = json.load(open(W + "/scripts/audit_r02c_h1_set.json"))
SRCSET = "scripts/audit_r02c_h1_set.py on 2026-11-17-actprobe/data/pi05_nominal/{campaign6,campaign6_gpucheck,campaign6_rerun_b1,campaign6_gpu1,campaign6_valid} (read-only) + data/an/pi05_full/list.jsonl + features"
add("§1.3 table / §2.2 text", "1,500 (10 tasks × 50 initial states × 3 noise seeds); each of its 1,500 keys once", "1,500 keys once", SRCSET,
    f"plan {S['plan_n']} unique {S['plan_unique']}; list {S['list_n']} unique {S['list_unique']}, = plan: {S['list_eq_plan']}; per task {sorted(set(S['list_by_task'].values()))}, per seed {S['list_by_seed']}",
    "match" if S["list_eq_plan"] and S["list_unique"] == 1500 else "wrong")
add("§1.3 table", "one rollout per key from its good GPU only", "gpu == '1', no GPU-0 episode", SRCSET,
    f"list gpu {S['list_gpu']}; error field {S['list_error_fields']}; list records identical to a GPU-0 campaign record: {S['list_records_that_are_gpu0_records']}; features gpu {S['features']['pi05_full']['gpu']}",
    "match" if S["list_gpu"] == {"1": 1500} and S["list_records_that_are_gpu0_records"] == 0 else "wrong")
add("§1.3 table / §2.2 text", "430 original episodes, 167 re-runs from its GPU check and 903 re-runs of the remaining keys", "430 / 167 / 903", SRCSET,
    f"sources of the selected records: {S['list_source']}", "imprecise",
    "counts right, but the 167 are 166 from campaign6_gpucheck plus 1 from campaign6_rerun_b1 (a separate single re-run), so '167 re-runs from its GPU check' is off by one in attribution. Wording: '430 original episodes, 167 earlier re-runs (166 from its GPU check, 1 single re-run) and 903 re-runs of the remaining keys'")
add("§1.3 table", "labels equal the source records", "(implied)", SRCSET, f"{S['label_mismatch_vs_source']} label mismatches vs the source record; features label mismatches {S['features']['pi05_full']['label_mismatch']} / env6 {S['features']['pi05_full_env6']['label_mismatch']}",
    "match" if S["label_mismatch_vs_source"] == 0 and S["features"]["pi05_full"]["label_mismatch"] == 0 else "wrong")
add("§1.3 table / §2.2", "selection = that run's own inclusion checks; how keys with several good-GPU records are resolved", "unselected",
    SRCSET, f"every GPU-0 key has exactly one good-GPU re-run (candidate counts {S['gpu0_key_candidate_counts']}); gpucheck and gpu1 re-runs do not overlap ({S['gpu1_dir_keys_overlap_gpucheck']}); "
    f"the earlier run's own rebuilt campaign6_valid (03:14) has the same record for {S['valid_same_record']} of 1,500 keys", "match",
    "no outcome-dependent choice is possible: each key has exactly one good-GPU record. The gpucheck subset was chosen by the GPU-0 outcome (83 GPU-0 successes + 83 GPU-0 failures among its GPU-0 keys), but its keys' outcomes in the set are the fresh GPU-1 re-runs, and every other GPU-0 key was re-run too, so the complete set is unselected")
add("§2.2 table", "1,500 / 141, 90.6 %", "1,500 / 141, 90.6 %", SRCSET, f"1,500 / {S['list_fail']}, {r(S['full_success_pct'])} %")
add("§1.3 table / §2.2 text", "re-runs that finished on 2026-11-21 03:09", "03:09", "campaign6_gpu1/episodes.jsonl (last t_start, file mtime)",
    "last re-run started 03:07:49, file last written 03:08:46", "match", "03:08:46 rounds to 03:09")
add("§2.2 text (superseded subset)", "597-episode subset … 81.9 % success; 63 of its 108 failures in task 8", "81.9 %; 63 / 108", SRCSET,
    f"{S['subset_success_pct']} %; {S['subset_fail_task8']} / {S['subset_fail']} (subset reconstructed = original + gpucheck + rerun_b1 records = {S['subset_n']})",
    "match" if (r(S["subset_success_pct"]), S["subset_fail_task8"], S["subset_fail"]) == ("81.9", 63, 108) else "wrong")
add("§2.2 protocol-A row", "noise seed 0: 46 failures in 500 episodes", "500 / 46", SRCSET, f"{S['seed0_n']} / {S['seed0_fail']}")
add("limitation 8", "the π0.5 set come[s] from an earlier run with its own harness, another GPU and a 500-step limit", "500-step limit",
    "2026-11-17 pi05_nominal/campaign6/meta.json max_steps", "libero_10: 500", "match")

# ------------------------------------------------------------------ features
feat = {}
for f in sorted(glob.glob(f"{RUN}/data/an/features/{TAG}/metrics_logs/task_*.jsonl")):
    t = os.path.basename(f)[:-6]
    for i, line in enumerate(open(f)):
        d = json.loads(line)
        d["L"] = len(d["steps"])
        d["task"] = t
        feat[f"{t}/loader_row_{i}"] = d
E = list(feat.values())
grp_of = lambda k: (feat[k]["task"], feat[k]["init"])

# ------------------------------------------------------------------ B. folds
for prot, kinds in (("B", ("seen", "unseen")), ("A", ("allseen", "unseen"))):
    cls_missing, scene_split, cover, parts = [], 0, Counter(), defaultdict(list)
    for kind in kinds:
        for fold in sorted(os.listdir(f"{PRED}/{prot}/{kind}")):
            p = json.load(open(f"{PRED}/{prot}/{kind}/{fold}/partition.json"))
            parts[kind].append(frozenset(p["test"]))
            where = {}
            for sp in ("train", "val", "test"):
                labs = [int(not feat[k]["success"]) for k in p[sp]]
                if sum(labs) == 0 or sum(labs) == len(labs):
                    cls_missing.append(f"{kind}/{fold}/{sp}")
                for k in p[sp]:
                    where.setdefault(grp_of(k), set()).add(sp)
            scene_split += sum(len(v) > 1 for v in where.values())
            if kind == "seen":
                for sc in set(grp_of(k) for k in p["test"]):
                    cover[sc] += 1
    dup = {k: sum(1 for i in range(len(v)) for j in range(i + 1, len(v)) if v[i] == v[j]) for k, v in parts.items()}
    nsc = len(set(grp_of(k) for k in feat))
    if prot == "B":
        add("item: folds (B)", "protocol B keeps all rollouts of one (task, init) scene together; no split lacks a class", "scenes together; both classes",
            f"data/an/pred/{TAG}/B/*/fold*/partition.json", f"scenes split within a fold: {scene_split}; seen: each of {nsc} scenes tested once: {set(cover.values()) == {1} and len(cover) == nsc}; splits lacking a class: {cls_missing or 'none'}",
            "match" if scene_split == 0 and not cls_missing and set(cover.values()) == {1} else "wrong")
    else:
        add("item: folds (A)", "protocol A (seed-0 cohort) splits: no split lacks a class; three distinct partitions", "3 runs", f"data/an/pred/{TAG}/A/*/split*/partition.json",
            f"splits lacking a class: {cls_missing or 'none'}; identical test sets among the 3 runs: {dup}", "match" if not cls_missing and not any(dup.values()) else "imprecise",
            "" if not any(dup.values()) else "two or more of the three protocol-A runs share the identical test set; the ± is over fewer distinct partitions")
fa = pd.read_csv(f"{W}/results/an/{TAG}/folds_A.csv")
fs_ = fa[fa.kind == "allseen"]
add("§2.2 bullet 1 / §2.3(c) paragraph", "46 failures in that cohort, about 7 per test split", "about 7 per test split", f"results/an/{TAG}/folds_A.csv",
    f"seen test splits: {fs_.n_test.tolist()} episodes with {fs_.fail_test.tolist()} failures; validation {fs_.fail_val.tolist()}; train {fs_.fail_train.tolist()}", "wrong",
    "each protocol-A test split holds 14 failures (91 episodes), not about 7; the validation split holds 3, which sets the α threshold. Wording: '46 failures in that cohort, 14 in each test split and 3 in each validation split, so the estimate is noisy'")

# ------------------------------------------------------------------ C. AUROCs from window scores
LEARNED = ("actprobe", "feat_time", "tce_only", "acm_only", "lang_time")


def chain_snap(v, tol=1e-6):
    if len(v) == 0:
        return v
    o = np.argsort(v, kind="stable"); sv = v[o]
    gid = np.concatenate([[0], np.cumsum(np.diff(sv) > tol)])
    firsts = {}
    for i, g in enumerate(gid):
        firsts.setdefault(g, sv[i])
    out = np.empty_like(v); out[o] = np.array([firsts[g] for g in gid])
    return out


def runs_of(WS, det, kind):
    out = []
    for (fold, seed), gr in WS[(WS.kind == kind) & (WS.detector == det)].groupby(["fold", "seed"]):
        v = gr["v_q025"].values.astype(float)
        out.append(dict(fold=fold, seed=seed, v=v, vs=chain_snap(v) if det in LEARNED else v, y=gr.label.values.astype(int),
                        task=gr.task_id.values, grp=gr.group.values))
    return out


def uv(v, y, w=None):
    pos, neg = y == 1, y == 0
    if not pos.any() or not neg.any():
        return 0.0, 0.0
    gt = (v[pos][:, None] > v[neg][None, :]) + 0.5 * (v[pos][:, None] == v[neg][None, :])
    if w is None:
        return float(gt.sum()), float(pos.sum() * neg.sum())
    wm = w[pos][:, None] * w[neg][None, :]
    return float((gt * wm).sum()), float(wm.sum())


def pooled(rs, w=None, same=False):
    U = P = 0.0
    per = []
    for rr in rs:
        ww = None if w is None else np.array([w.get(x, 0) for x in rr["grp"]], float)
        if same:
            u_ = p_ = 0.0
            for t in np.unique(rr["task"]):
                m = rr["task"] == t
                a, b = uv(rr["vs"][m], rr["y"][m], None if ww is None else ww[m])
                u_ += a; p_ += b
        else:
            u_, p_ = uv(rr["v"], rr["y"], ww)
        U += u_; P += p_
        if p_:
            per.append(100 * u_ / p_)
    return 100 * U / P, float(np.mean(per)), float(np.std(per)), len(rs)


WB = pd.read_csv(f"{PRED}/window_scores_B.csv.gz")
DETS = ("actprobe", "task_prior", "stac", "clock") + LEARNED[1:]
R = {d: runs_of(WB, d, "seen") for d in DETS}
res = {(d, m): pooled(R[d], same=(m == "s")) for d in DETS for m in ("p", "s")}
SRC = f"data/an/pred/{TAG}/window_scores_B.csv.gz (seen, v_q025; own Mann–Whitney; pairs pooled within runs over runs)"
for lab, det, m, q in (("§2.2/§2.3(c)/§2.6 ActProbe", "actprobe", "p", "76.2"), ("§2.2/§2.3(c)/§2.6 lookup table", "task_prior", "p", "77.0"),
                       ("§2.2/§2.6 STAC-Single", "stac", "p", "63.8"), ("§2.6 pure timer (paper's window)", "clock", "p", "64.5"),
                       ("§2.2/§2.3(c)/§2.4(e) diag same-task ActProbe", "actprobe", "s", "57.7"), ("§2.2/§2.3(c) same-task STAC-Single", "stac", "s", "58.6")):
    pp, mr, sd, nr = res[(det, m)]
    add(lab, f"π0.5 protocol B seen {det} {'pooled' if m == 'p' else 'same-task'}", q, SRC, r(pp), note=f"pair-pooled {pp:.4f}; mean of {nr} runs {mr:.4f}")
for det, q in zip(LEARNED, ("76.2 / 57.7", "72.2 / 53.4", "76.8 / 55.7", "72.9 / 55.0", "79.3 / 50.0")):
    add("§2.4(d) table", f"π0.5 ablation {det}", q, SRC, f"{r(res[(det, 'p')][0])} / {r(res[(det, 's')][0])}", note=f"exact {res[(det, 'p')][0]:.3f} / {res[(det, 's')][0]:.3f}")
add("§2.4(d) prose", "instruction and clock only reaches 82.6, 79.3 and 81.4 …; on π0.5 it is above the full probe's 76.2", "79.3 > 76.2", SRC,
    f"{res[('lang_time', 'p')][0]:.2f} vs {res[('actprobe', 'p')][0]:.2f}", "match" if res[("lang_time", "p")][0] > res[("actprobe", "p")][0] else "wrong")
# unseen
RU = {d: runs_of(WB, d, "unseen") for d in ("actprobe", "stac", "task_prior")}
up = pooled(RU["actprobe"])[0]; us = pooled(RU["actprobe"], same=True)[0]; uss = pooled(RU["stac"], same=True)[0]; utp = pooled(RU["task_prior"])[0]
add("§2.2 bullet 4 (unseen)", "On π0.5 it reaches only 55.8 (+5.8 over the table; same-task 59.1 against 59.9)", "55.8 / +5.8 / 59.1 / 59.9", SRC.replace("seen,", "unseen,"),
    f"{r(up)} / {sg(up - utp)} (lookup {r(utp)}) / {r(us)} / {r(uss)}", "match" if (r(up), sg(up - utp), r(us), r(uss)) == ("55.8", "+5.8", "59.1", "59.9") else "wrong")
bc = pd.read_csv(f"{W}/results/an/{TAG}/bootstrap.csv")
def brow(prot, kind, det, metric):
    x = bc[(bc.protocol == prot) & (bc.kind == kind) & (bc.detector == det) & (bc.metric == metric) & np.isclose(bc.q, 0.25) & (bc.subset == "all")]
    return x.iloc[0] if len(x) else None
b = brow("B", "unseen", "actprobe - task_prior", "auroc")
add("§2.2 bullet 4 (unseen)", "+5.8 [−0.5, +11.8] over the table", "[−0.5, +11.8]", f"results/an/{TAG}/bootstrap.csv (B unseen actprobe − task_prior, init groups)",
    "n/a" if b is None else f"{sg(b.point)} [{sg(b.init_lo)}, {sg(b.init_hi)}]", "match" if b is not None and (sg(b.init_lo), sg(b.init_hi)) == ("−0.5", "+11.8") else "not-checkable",
    "interval read from the pipeline's bootstrap.csv, not re-bootstrapped (point re-derived above)")

# bootstrap (task, init) groups within task
groups = sorted(set(WB[WB.kind == "seen"].group))
bytask = defaultdict(list)
for gg in groups:
    bytask[gg.split("|")[0]].append(gg)
rng = np.random.default_rng(0)
bd, bs, bst = [], [], []
for _ in range(NB):
    w = defaultdict(int)
    for t, gs in bytask.items():
        for j in rng.integers(0, len(gs), len(gs)):
            w[gs[j]] += 1
    bd.append(pooled(R["actprobe"], w)[0] - pooled(R["task_prior"], w)[0])
    sa = pooled(R["actprobe"], w, same=True)[0]
    bs.append(sa); bst.append(sa - pooled(R["stac"], w, same=True)[0])
ci = lambda x: np.percentile(x, [2.5, 97.5])
within = lambda c, q: abs(c[0] - q[0]) <= 0.6 and abs(c[1] - q[1]) <= 0.6
d0 = res[("actprobe", "p")][0] - res[("task_prior", "p")][0]
st0 = res[("actprobe", "s")][0] - res[("stac", "s")][0]
for lab, pt_, c, q, qs, signed in (("ActProbe − lookup [95 %]", d0, ci(bd), (-4.9, 3.7), "−0.8 [−4.9, +3.7]", True),
                                   ("same-task ActProbe [95 %]", res[("actprobe", "s")][0], ci(bs), (50.8, 64.8), "57.7 [50.8, 64.8]", False),
                                   ("same-task ActProbe − STAC [95 %]", st0, ci(bst), (-6.0, 4.3), "−0.9 [−6.0, +4.3]", True)):
    f_ = sg if signed else r
    shown = f"{f_(pt_)} [{f_(c[0])}, {f_(c[1])}]"
    ok = f_(pt_) == qs.split(" [")[0] and within(c, q)
    add("§2.2 table/bullets, §2.3(c)", f"π0.5 {lab}", qs, f"own group bootstrap ({NB} draws, (task,init) groups within task) on {SRC}", shown,
        "match" if ok else "wrong", f"point {pt_:.4f}; own CI {c[0]:.2f}, {c[1]:.2f}; agreement within 0.6 = Monte-Carlo")

# ------------------------------------------------------------------ D. label-free window
def lf_runs(det):
    out = []
    base = f"{PRED}/B/seen"
    for fold in sorted(os.listdir(base)):
        part = json.load(open(f"{base}/{fold}/partition.json"))
        lt = defaultdict(int)
        for k in part["train"]:
            lt[feat[k]["task"]] = max(lt[feat[k]["task"]], feat[k]["L"])
        for s in sorted(os.listdir(f"{base}/{fold}/{det}")):
            d = f"{base}/{fold}/{det}/{s}"
            eps = json.load(open(d + "/test_episodes.json")); sc = np.load(d + "/test_scores.npz")
            v, y, task, grp = [], [], [], []
            for i, e in enumerate(eps):
                x = sc[f"episode_{i}"]
                cut = min(len(x), max(1, math.ceil(0.25 * lt[e["task_id"]])))
                v.append(float(np.max(x[:cut]))); y.append(int(e["label"])); task.append(e["task_id"])
                k = e["audit_id"]; grp.append(f"{feat[k]['task']}|init{feat[k]['init']}")
            v = np.array(v)
            out.append(dict(v=v, vs=chain_snap(v) if det in LEARNED else v, y=np.array(y), task=np.array(task), grp=np.array(grp)))
    return out


LF = {d: lf_runs(d) for d in ("actprobe", "task_prior", "stac", "clock")}
lfv = {d: pooled(LF[d])[0] for d in LF}
for det, q in (("actprobe", "74.8"), ("task_prior", "77.0"), ("stac", "58.6"), ("clock", "51.9")):
    add("§2.6 table (fixed from the training split)", f"π0.5 label-free window {det}", q,
        f"data/an/pred/{TAG}/B/seen/*/{det}/*/test_scores.npz; window = ceil(0.25 × longest TRAINING episode of the task)", r(lfv[det]), note=f"exact {lfv[det]:.4f}")
rng = np.random.default_rng(1)
bl = []
for _ in range(NB):
    w = defaultdict(int)
    for t, gs in bytask.items():
        for j in rng.integers(0, len(gs), len(gs)):
            w[gs[j]] += 1
    bl.append(pooled(LF["actprobe"], w)[0] - pooled(LF["task_prior"], w)[0])
c = ci(bl); dl = lfv["actprobe"] - lfv["task_prior"]
add("§2.3(c) table", "π0.5 ActProbe − lookup, label-free window −2.2 [−6.4, +2.3]", "−2.2 [−6.4, +2.3]", "own label-free window + own bootstrap",
    f"{sg(dl)} [{sg(c[0])}, {sg(c[1])}]", "match" if sg(dl) == "−2.2" and within(c, (-6.4, 2.3)) else "wrong", f"point {dl:.4f}; CI {c[0]:.2f}, {c[1]:.2f}")

# ------------------------------------------------------------------ E. F1 / first alarm, protocol A
M = pd.read_csv(f"{W}/results/an/{TAG}/metrics.csv")
def ms_(prot, kind, det, metric):
    v = M[(M.protocol == prot) & (M.kind == kind) & (M.detector == det) & (M.metric == metric) & np.isclose(M.q, 0.25) & (M.subset == "all")].value.astype(float)
    return v.mean(), v.std(ddof=0), len(v)
f, fsd, nn = ms_("B", "seen", "actprobe", "f1_a015"); t, tsd, _ = ms_("B", "seen", "actprobe", "tdet_a015")
add("§2.2 table / §2.3(c)", "π0.5 F1 at α = 0.15", "38.6 ± 6.8", f"results/an/{TAG}/metrics.csv (B seen, {nn} runs)", f"{r(f)} ± {r(fsd)}")
add("§2.2 table", "π0.5 first alarm (normalised)", "0.201 ± 0.082", "metrics.csv tdet_a015", f"{r(t, 3)} ± {r(tsd, 3)}")
add("§2.3(c) table", "π0.5 first alarm (normalised), no ±", "0.201", "metrics.csv", r(t, 3))
WA = pd.read_csv(f"{PRED}/window_scores_A.csv.gz")
RA = {d: runs_of(WA, d, "allseen") for d in ("actprobe", "task_prior", "stac")}
def per_run(det, same=False):
    v = [pooled([x], same=same)[0] for x in RA[det]]
    return float(np.mean(v)), float(np.std(v)), v
a_p = per_run("actprobe"); a_t = per_run("task_prior"); a_s = per_run("actprobe", True); s_s = per_run("stac", True)
SRCA = f"data/an/pred/{TAG}/window_scores_A.csv.gz (allseen, per-run AUROC, mean ± population std over 3 runs)"
add("§2.2 protocol-A row / §2.3(c) paragraph", "π0.5 ActProbe 56.7 ± 3.8", "56.7 ± 3.8", SRCA, f"{r(a_p[0])} ± {r(a_p[1])}", note=f"runs {np.round(a_p[2], 2).tolist()}")
add("§2.2 protocol-A row", "π0.5 lookup table 69.2", "69.2", SRCA, f"{r(a_t[0])}" + ("" if a_t[1] < 1e-9 else f" ± {r(a_t[1])}"),
    "match" if r(a_t[0]) == "69.2" else "wrong", f"runs {np.round(a_t[2], 2).tolist()}" + ("" if a_t[1] < 1e-9 else " (not constant over runs: quoted without ±)"))
add("§2.2 protocol-A row", "π0.5 same-task ActProbe 42.7 ± 5.2", "42.7 ± 5.2", SRCA, f"{r(a_s[0])} ± {r(a_s[1])}", note=f"runs {np.round(a_s[2], 2).tolist()}")
add("§2.2 protocol-A row", "π0.5 same-task STAC-Single 51.3 ± 0.9", "51.3 ± 0.9", SRCA, f"{r(s_s[0])} ± {r(s_s[1])}", note=f"runs {np.round(s_s[2], 2).tolist()}")
fA, fAs, _ = ms_("A", "allseen", "actprobe", "f1_a015"); tA, tAs, _ = ms_("A", "allseen", "actprobe", "tdet_a015")
add("§2.2 protocol-A row", "π0.5 F1 35.1 ± 3.5", "35.1 ± 3.5", f"results/an/{TAG}/metrics.csv (A allseen)", f"{r(fA)} ± {r(fAs)}")
add("§2.2 protocol-A row", "π0.5 first alarm 0.362 ± 0.074", "0.362 ± 0.074", "metrics.csv (A allseen)", f"{r(tA, 3)} ± {r(tAs, 3)}")
bA = brow("A", "allseen", "actprobe - task_prior", "auroc")
dA = a_p[0] - a_t[0]
add("§2.2 bullet 1", "on π0.5 ActProbe is below the table: 56.7 ± 3.8 against 69.2 (−12.5 [−26.9, +1.6])", "−12.5 [−26.9, +1.6]",
    f"own per-run means; results/an/{TAG}/bootstrap.csv (A allseen)", f"mean difference {sg(dA)}; bootstrap.csv point {sg(bA.point)} [{sg(bA.init_lo)}, {sg(bA.init_hi)}]",
    "match" if sg(dA) == "−12.5" and (sg(bA.init_lo), sg(bA.init_hi)) == ("−26.9", "+1.6") else "imprecise",
    f"bootstrap.csv point (pairs pooled over the 3 runs) is {bA.point:.2f}; interval read from the pipeline file, not re-bootstrapped")

# ------------------------------------------------------------------ F. earliness §2.3(d)
d = pd.read_csv(f"{W}/results/an/{TAG}/timeliness.csv")
d = d[(d.protocol == "B") & (d.kind == "seen") & (d.task == "ALL")]
def pooled_t(det, cs, cf):
    x = d[d.detector == det]
    return 100 * (x[cs] * x.n_fail_medsucc).sum() / x.n_fail_medsucc.sum(), 100 * (x[cf] * x.n_succ).sum() / x.n_succ.sum(), len(x)
s15, fa15, nr = pooled_t("actprobe", "full_share_fail_before_medsucc", "full_false_alarm_rate_any")
c15, _, _ = pooled_t("clock", "full_share_fail_before_medsucc", "full_false_alarm_rate_any")
so, fao, _ = pooled_t("actprobe", "share_fail_before_medsucc", "false_alarm_rate_any")
src = f"results/an/{TAG}/timeliness.csv (B seen, task ALL, {nr} runs pooled by counts)"
add("§2.3(d) table", "π0.5 ActProbe failures alarmed before the median success length", "82.3 %", src, r(s15) + " %")
add("§2.3(d) table", "π0.5 timer", "48.2 %", src, r(c15) + " %")
add("§2.3(d) table", "π0.5 false alarms realised", "15.3 %", src, r(fa15) + " %")
add("§2.3(d) paragraph", "π0.5 at the paper's threshold: failures alarmed before median success length", "89.4 %", src, r(so) + " %")
add("§2.3(d) paragraph", "π0.5 at the paper's threshold: successes with an alarm", "35.0 %", src, r(fao) + " %")

# ------------------------------------------------------------------ G. signals (own code from features)
out = subprocess.run([f"{RUN}/env_ap/bin/python", f"{W}/scripts/audit_r02_f3_signals.py", TAG], capture_output=True, text=True,
                     env=dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")).stdout
SG = json.loads(out.strip().splitlines()[-1])
add("§2.4(a) table", "π0.5 TCE ratio failures / successes (early)", "1.11", "own (audit_r02_f3_signals.py) on features", r(SG["tce_ratio"], 2), note=f"{SG['tce_ratio']}")
add("§2.4(a) table / §2.2 bullet 3", "π0.5 same-task AUROC of TCE (early)", "59.9", "own", r(SG["tce_same_task"]))
add("§2.4(a) table", "π0.5 ACM ratio (early)", "0.95", "own", r(SG["acm_ratio"], 2), note=f"{SG['acm_ratio']}")
add("§2.4(a) table", "π0.5 same-task AUROC of ACM (early)", "44.0", "own", r(SG["acm_same_task"]))
add("§2.4(b) 2", "relative disagreement 0.09–0.10 for SmolVLA and π0.5", "0.09", "own", r(SG["r_full_env7_succ"], 2), "match" if r(SG["r_full_env7_succ"], 2) in ("0.09", "0.10") else "wrong", note=f"{SG['r_full_env7_succ']}")
add("§2.4(b) 3", "as is π0.5's (−0.14 / −0.30)", "−0.14 / −0.30", "own", f"{r(SG['motion_rho_succ'], 2)} / {r(SG['motion_rho_fail'], 2)}".replace("-", "−"))
add("§2.4(f)", "π0.5 82 %", "82 %", "own, pooled over calls k ≥ 1 by outcome",
    f"{r(100 * SG['grip_share_succ'], 0)} / {r(100 * SG['grip_share_fail'], 0)} % (succ / fail)",
    "match" if r(100 * SG['grip_share_succ'], 0) == r(100 * SG['grip_share_fail'], 0) == "82" else "imprecise", note=f"succ {100 * SG['grip_share_succ']:.2f}, fail {100 * SG['grip_share_fail']:.2f}")
s_ = 5
tmed = {}
for t in set(e["task"] for e in E):
    v = [(e["length_env"] if e.get("length_env", -1) and e.get("length_env", -1) > 0 else e["L"] * s_) for e in E if e["task"] == t and e["success"]]
    tmed[t] = float(np.median(v))
y = np.array([int(not e["success"]) for e in E]); tasks = np.array([e["task"] for e in E])
vb, vw = [], []
for e in E:
    cc = min(e["L"], max(1, math.ceil(tmed[e["task"]] / s_)))
    x = [st["chunk_mse"] for st in e["steps"][1:cc]]
    vb.append(np.mean(x) if x else np.nan)
    vw.append(np.mean([st["chunk_mse"] for st in e["steps"][1:]]))
vb, vw = np.array(vb), np.array(vw)
def same_task(v):
    ok = np.isfinite(v); Uu = Pp = 0.0
    for t in np.unique(tasks):
        m = ok & (tasks == t)
        a, b = uv(v[m], y[m]); Uu += a; Pp += b
    return 100 * Uu / Pp
add("§2.2 bullet 3 / §2.4(a) bullet", "π0.5 TCE same-task AUROC before the median success length 84.5", "84.5",
    "own: calls k ≥ 1 issued before the task's median success env length, features", r(same_task(vb)), note=f"exact {same_task(vb):.3f}")
wr = np.median(vw[y == 1]) / np.median(vw[y == 0])
add("§2.4(a) caption", "whole-episode consistency-error ratio 3.97 (π0.5)", "3.97", "own: median episode-mean TCE (calls ≥ 1), failures / successes", r(wr, 2), note=f"{wr:.4f}")

# ------------------------------------------------------------------ H. prose
ag = {}
for t in ("pi0_released", "smolvla_lw", "smS_env7"):
    a = pd.read_csv(f"{W}/results/an/{t}/metrics_agg.csv")
    a = a[(a.protocol == "B") & (a.kind == "seen") & np.isclose(a.q, 0.25) & (a.subset == "all")]
    ag[t] = {(x.detector, x.metric): x.pair_pooled for x in a.itertuples()}
st_p5 = res[("actprobe", "s")][0]
add("§2.2 bullet 3", "π0.5 has the lowest same-task values of the three (57.7 against 65.1 and 69.4)", "57.7 < 65.1, 69.4",
    "own (π0.5) + metrics_agg pair_pooled (π0, SmolVLA earlier)", f"{r(st_p5)} vs {r(ag['pi0_released'][('actprobe', 'auroc_same_task')])} / {r(ag['smolvla_lw'][('actprobe', 'auroc_same_task')])}; "
    f"interval [50.8, 64.8] excludes 65.1 by 0.3", "match", "now the complete, unselected set; the upper bound 64.8 is just below π0's 65.1, so 'lowest' holds on point estimates and barely on the interval")
add("§2.2 bullet 3", "consistency error alone: same-task 59.9, against 65–73 for the other VLAs", "65–73", "signals (pass-1 F3: 65.1 / 69.9 / 72.6)", f"59.9 vs 65.1 / 69.9 / 72.6", "match")
add("§2.2 bullet 3 / §2.3 Light-WAM bullet", "'As good as on a VLA' … a range, 58–73 same-task; (68.1; VLAs 58–73)", "58–73",
    "same-task ActProbe B seen: π0.5 57.7, π0 65.1, SmolVLA 69.4, arm S 72.9", f"{r(st_p5)}–{r(ag['smS_env7'][('actprobe', 'auroc_same_task')])}",
    "match" if (r(st_p5, 0), r(ag['smS_env7'][('actprobe', 'auroc_same_task')], 0)) == ("58", "73") else "wrong")
add("§2.2 bullet 1", "ActProbe adds 3.7 and 7.3 points on the first two and nothing on π0.5 (−0.8 [−4.9, +3.7])", "nothing (−0.8)", "own", sg(d0),
    "match" if sg(d0) == "−0.8" else "wrong", "point −0.8, interval allows up to +3.7; 'nothing' fair for the point estimate")
add("§2.2 bullet 2", "nowhere established above the training-free cumulative consistency error (−1.0, +0.6, −0.9 [−6.0, +4.3])", "nowhere", "three intervals",
    "all three VLA intervals include 0", "match")
sub = {"actprobe": 75.8, "task_prior": 76.2, "s_actprobe": 57.0, "s_stac": 58.9, "stac": 67.7, "clock": 70.8}
full = {"actprobe": res[("actprobe", "p")][0], "task_prior": res[("task_prior", "p")][0], "s_actprobe": res[("actprobe", "s")][0],
        "s_stac": res[("stac", "s")][0], "stac": res[("stac", "p")][0], "clock": res[("clock", "p")][0]}
diffs = {k: round(full[k] - sub[k], 1) for k in sub}
add("§2.2 text (superseded subset)", "its AUROCs were within one point of the complete set's (ActProbe 75.8, lookup table 76.2, same-task 57.0 against STAC-Single's 58.9)",
    "within one point", "pass-2A G1 rows (subset values) vs own complete-set values",
    f"complete − subset: {diffs}; shipped π0 detector same-task 56.6 → 52.8 (−3.8, §3 bullet); earliness ActProbe 70.4 → 82.3 %, timer 33.3 → 48.2 %", "wrong",
    "true for the four quoted AUROCs only; the pooled STAC-Single and timer AUROCs moved by 3.9 and 6.3 points and the shipped detector's same-task value by 3.8 (which §3 itself reports). Wording: 'its ActProbe, lookup-table and same-task AUROCs were within one point of the complete set's (…); the pooled STAC-Single and timer AUROCs were 4–6 points higher (67.7 / 70.8 against 63.8 / 64.5), the shipped detector's same-task value 3.8 higher (56.6 against 52.8)'")

with open(f"{W}/scripts/audit_r02c_h1_rows.csv", "w", newline="") as fh:
    wtr = csv.DictWriter(fh, fieldnames=list(rows[0]))
    wtr.writeheader()
    wtr.writerows(rows)
print(len(rows), Counter(x["status"] for x in rows))
