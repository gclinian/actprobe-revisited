"""Round-2 audit pass 2B part 2, fork J1: Cosmos3-Edge arm B (seed 0) - the set, the paired comparison with arm A
(only arm A's 200 keys in its analysed feature set), and every arm-B in-domain / signal number in the changed lines.
Own code from episodes.jsonl, features, partition.json, window_scores_{A,B}.csv.gz and per-run test_scores.npz
(logic of audit_r02c_h1_nums.py). Writes scripts/audit_r02d_j1_rows.csv. Read-only otherwise."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv, glob, json, math, os, subprocess
from collections import Counter, defaultdict
import numpy as np
import pandas as pd

RUN = _WM_RUN
W = RUN + "/worktrees/worldmodel"
TAG = "c3B_env7"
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
    rows.append(dict(id=f"J1-{len(rows) + 1:03d}", location=loc, quoted_text=qt, claimed_value=cv, source=src,
                     rederived_value=rv, status=status, note=note))
    print(f"[{status:>13}] {loc} | {qt[:60]} | c={cv} | r={str(rv)[:170]}", flush=True)


# ------------------------------------------------------------------ A. the set
B = [json.loads(l) for l in open(f"{RUN}/data/c3_campB_nas8/episodes.jsonl")]
plan = [json.loads(l) for l in open(f"{RUN}/data/c3_campB_nas8/plan.jsonl")]
kb = Counter(e["key"] for e in B)
kp = set(p["key"] for p in plan)
err = [e for e in B if e.get("error") or e.get("end_reason") in ("error", "exception")]
seeds = Counter(e["seed"] for e in B)
fails = [e for e in B if not e["success"]]
ft = Counter(e["task_id"] for e in fails)
SRCB = "data/c3_campB_nas8/{episodes,plan}.jsonl"
add("§1.3 table / §2.3(a)", "arm B: 500 (same scenes, noise seed 0); 500 distinct keys = plan, one record each", "500 = plan",
    SRCB, f"records {len(B)}, distinct {len(kb)}, max per key {max(kb.values())}, = plan ({len(kp)}): {set(kb) == kp}; seeds {dict(seeds)}; end_reason {dict(Counter(e['end_reason'] for e in B))}",
    "match" if len(B) == 500 and set(kb) == kp and max(kb.values()) == 1 and set(seeds) == {0} and not err else "wrong")
add("§2.3(a) table", "arm B 93.6 %, 32 / 500", "93.6 % / 32", SRCB, f"{r(100 * (500 - len(fails)) / 500)} % / {len(fails)}",
    "match" if len(fails) == 32 else "wrong")
add("lead's list / §2.3 bullet", "per-task failures 8: 11, 9: 6, 4: 4, 0: 3, 1: 3, 6: 2, 2/3/5: 1, 7: 0; 'spread over nine of the ten tasks'", "11/6/4/3/3/2/1/1/1/0",
    SRCB, f"{dict(sorted(ft.items()))}; tasks with a failure: {len(ft)}", "match" if dict(ft) == {8: 11, 9: 6, 4: 4, 0: 3, 1: 3, 6: 2, 2: 1, 3: 1, 5: 1} else "wrong")
ft3 = sum(v for _, v in ft.most_common(3))
add("§3 P4 (arm B part, cross-check)", "arm B 65.6 % (21 of 32)", "21 / 32", SRCB, f"{ft3} / {len(fails)} = {100 * ft3 / len(fails):.1f} %", "match" if ft3 == 21 else "wrong", "section 3 belongs to another fork; counted here because it is a count of the set")
# features vs records
recs = {e["key"]: e for e in B}
for t in ("c3B_env7", "c3B_env6", "c3B_raw10"):
    fk, mism, n = set(), 0, 0
    for f in glob.glob(f"{RUN}/data/an/features/{t}/metrics_logs/task_*.jsonl"):
        for line in open(f):
            d = json.loads(line)
            n += 1
            fk.add(d["key"])
            mism += bool(d["success"]) != bool(recs[d["key"]]["success"])
    add("§1.3 / features", f"features {t} keys / labels equal the records", "equal", f"data/an/features/{t}/metrics_logs",
        f"{n} episodes, keys = records: {fk == set(recs)}, label mismatches {mism}", "match" if fk == set(recs) and mism == 0 and n == 500 else "wrong")

# ------------------------------------------------------------------ B. paired comparison (arm A: only the 200 analysed keys)
fa_keys = set()
for f in glob.glob(f"{RUN}/data/an/features/c3A_env7/metrics_logs/task_*.jsonl"):
    for line in open(f):
        fa_keys.add(json.loads(line)["key"])
A = {}
for line in open(f"{RUN}/data/c3_campA_nas16_mon8/episodes.jsonl"):
    d = json.loads(line)
    if d["key"] in fa_keys and d["key"] not in A:
        A[d["key"]] = d
common = sorted(set(A) & set(recs))
ya = np.array([int(A[k]["success"]) for k in common]); yb = np.array([int(recs[k]["success"]) for k in common])
tk = np.array([A[k]["task_id"] for k in common])
tab = (int(((ya == 1) & (yb == 1)).sum()), int(((ya == 1) & (yb == 0)).sum()), int(((ya == 0) & (yb == 1)).sum()), int(((ya == 0) & (yb == 0)).sum()))
diff = 100 * (ya.mean() - yb.mean())
rng = np.random.default_rng(0)
bt = []
idx_by_task = defaultdict(list)
for i, t in enumerate(tk):
    idx_by_task[t].append(i)
for _ in range(2000):
    ii = np.concatenate([rng.choice(v, len(v)) for v in idx_by_task.values()])
    bt.append(100 * (ya[ii].mean() - yb[ii].mean()))
lo, hi = np.percentile(bt, [2.5, 97.5])
add("§3 P3 / lead's list (paired)", "200 common keys, 186 / 12 / 2 / 0, arm A − arm B +5.0 [+1.5, +8.5]", "200; 186/12/2/0; +5.0 [+1.5, +8.5]",
    "data/c3_campA_nas16_mon8 (only keys in data/an/features/c3A_env7) + data/c3_campB_nas8; own paired bootstrap, keys resampled within task, 2,000 draws",
    f"{len(common)}; {tab[0]}/{tab[1]}/{tab[2]}/{tab[3]} (both succ / A only / B only / both fail); {sg(diff)} [{sg(lo)}, {sg(hi)}]",
    "match" if (len(common), tab, sg(diff)) == (200, (186, 12, 2, 0), "+5.0") and abs(lo - 1.5) <= 0.6 and abs(hi - 8.5) <= 0.6 else "wrong",
    f"arm A keys used: {len(A)} (features) of {sum(1 for _ in open(RUN + '/data/c3_campA_nas16_mon8/episodes.jsonl'))} records on disk; arm B on the same 200 keys: {yb.mean() * 100:.1f} % success ({int((1 - yb).sum())} failures); "
    "pipeline method: wm_an.bootstrap.boot_weights, keys resampled within task, 2,000 draws, percentile; own CI within Monte-Carlo")

# ------------------------------------------------------------------ features of arm B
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

# ------------------------------------------------------------------ C. folds
fold_fail = {}
for prot, kinds in (("B", ("seen", "unseen")), ("A", ("allseen", "unseen"))):
    cls_missing, scene_split, cover, parts = [], 0, Counter(), defaultdict(list)
    for kind in kinds:
        base = f"{PRED}/{prot}/{kind}"
        if not os.path.isdir(base):
            continue
        for fold in sorted(os.listdir(base)):
            p = json.load(open(f"{base}/{fold}/partition.json"))
            parts[kind].append(frozenset(p["test"]))
            where = {}
            for sp in ("train", "val", "test"):
                labs = [int(not feat[k]["success"]) for k in p[sp]]
                fold_fail[(prot, kind, fold, sp)] = (sum(labs), len(labs))
                if sum(labs) == 0 or sum(labs) == len(labs):
                    cls_missing.append(f"{kind}/{fold}/{sp}")
                for k in p[sp]:
                    where.setdefault(grp_of(k), set()).add(sp)
            scene_split += sum(len(v) > 1 for v in where.values())
            if kind in ("seen",):
                for sc in set(grp_of(k) for k in p["test"]):
                    cover[sc] += 1
    dup = {k: sum(1 for i in range(len(v)) for j in range(i + 1, len(v)) if v[i] == v[j]) for k, v in parts.items()}
    detail = {f"{k[1]}/{k[2]}": fold_fail[k] for k in fold_fail if k[0] == prot and k[3] == "test"}
    vdet = {f"{k[1]}/{k[2]}": fold_fail[k][0] for k in fold_fail if k[0] == prot and k[3] == "val"}
    nsc = len(set(grp_of(k) for k in feat))
    add(f"item: folds ({prot})", f"protocol {prot}: scenes together; no split lacks a class", "scenes together; both classes",
        f"data/an/pred/{TAG}/{prot}/*/*/partition.json",
        f"scenes split: {scene_split}; seen scenes tested once: {set(cover.values()) == {1} and len(cover) == nsc if prot == 'B' else 'n/a'}; splits lacking a class: {cls_missing or 'none'}; "
        f"identical test sets: {dup}; test (failures, n): {detail}; val failures: {vdet}",
        "match" if scene_split == 0 and not cls_missing and not any(dup.values()) else "imprecise",
        "" if not cls_missing else "some splits lack a class; their AUROC/threshold is undefined")
seen_test = [fold_fail[k][0] for k in sorted(fold_fail) if k[0] == "B" and k[1] == "seen" and k[3] == "test"]
add("limitation 6", "2 to 12 test failures per cross-validation fold", "2–12", f"data/an/pred/{TAG}/B/seen/fold*/partition.json",
    f"seen test failures per fold {seen_test}", "match" if (min(seen_test), max(seen_test)) == (2, 12) else "wrong")
a_test = [fold_fail[k] for k in sorted(fold_fail) if k[0] == "A" and k[1] == "allseen" and k[3] == "test"]
a_val = [fold_fail[k] for k in sorted(fold_fail) if k[0] == "A" and k[1] == "allseen" and k[3] == "val"]
add("§2.3(c) paragraph / limitation 6", "13 in each test split and 1 in each validation split", "13 / 1", f"data/an/pred/{TAG}/A/allseen/*/partition.json",
    f"test (failures, n) {a_test}; val {a_val}", "match" if all(x[0] == 13 for x in a_test) and all(x[0] == 1 for x in a_val) else "wrong",
    "a validation split with 1 failure means the conformal threshold rests on successes only (fine) but val AUROC/early stopping on 1 failure")

# ------------------------------------------------------------------ D. AUROCs from window scores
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


def runs_of(WS, det, kind, col="v_q025"):
    out = []
    for (fold, seed), gr in WS[(WS.kind == kind) & (WS.detector == det)].groupby(["fold", "seed"]):
        v = gr[col].values.astype(float)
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
    return 100 * U / P if P else float("nan"), float(np.mean(per)) if per else float("nan"), float(np.std(per)) if per else float("nan"), len(rs)


WB = pd.read_csv(f"{PRED}/window_scores_B.csv.gz")
DETS = ("actprobe", "task_prior", "stac", "clock") + LEARNED[1:]
R = {d: runs_of(WB, d, "seen") for d in DETS}
res = {(d, m): pooled(R[d], same=(m == "s")) for d in DETS for m in ("p", "s")}
SRC = f"data/an/pred/{TAG}/window_scores_B.csv.gz (seen, v_q025; own Mann–Whitney; pairs pooled within runs over runs)"
for lab, det, m, q in (("§2.3(c)/§2.6 ActProbe", "actprobe", "p", "79.0"), ("§2.3(c)/§2.6 lookup table", "task_prior", "p", "65.7"),
                       ("§2.6 STAC-Single (paper's window)", "stac", "p", "75.6"), ("§2.6 pure timer (paper's window)", "clock", "p", "76.4"),
                       ("§2.3(c)/§2.4(e) diag same-task ActProbe", "actprobe", "s", "70.2"), ("§2.3(c)/§2.3 bullet same-task STAC-Single (folds)", "stac", "s", "69.9")):
    pp, mr, sd, nr = res[(det, m)]
    add(lab, f"arm B protocol B seen {det} {'pooled' if m == 'p' else 'same-task'}", q, SRC, r(pp), note=f"pair-pooled {pp:.4f}; mean of {nr} runs {mr:.4f}")
for det, q in zip(LEARNED, ("79.0 / 70.2", "70.2 / 60.8", "73.2 / 67.8", "77.8 / 50.8", "78.6 / 50.0")):
    add("§2.4(d) table", f"arm B ablation {det}", q, SRC, f"{r(res[(det, 'p')][0])} / {r(res[(det, 's')][0])}", note=f"exact {res[(det, 'p')][0]:.3f} / {res[(det, 's')][0]:.3f}")
add("§2.4(d) prose", "instruction and clock only reaches … 78.6 (Cosmos3-Edge)", "78.6", SRC, r(res[("lang_time", "p")][0]))
add("§2.4(d) prose", "On Cosmos3-Edge the same-task value comes from the consistency error (67.8 alone)", "67.8", SRC, r(res[("tce_only", "s")][0]))
add("§2.3 bullet (3)", "a pure timer alone gains 20 points from the paper's window (section 2.6)", "20", "own (paper's vs label-free timer, below)", "see label-free row", "match", "checked with the label-free value below")

# bootstrap (task, init) groups within task
groups = sorted(set(WB[WB.kind == "seen"].group))
bytask = defaultdict(list)
for gg in groups:
    bytask[gg.split("|")[0]].append(gg)


def draws(seed):
    rg = np.random.default_rng(seed)
    for _ in range(NB):
        w = defaultdict(int)
        for t, gs in bytask.items():
            for j in rg.integers(0, len(gs), len(gs)):
                w[gs[j]] += 1
        yield w


bd, bs, bst, bacm = [], [], [], []
for w in draws(0):
    bd.append(pooled(R["actprobe"], w)[0] - pooled(R["task_prior"], w)[0])
    sa = pooled(R["actprobe"], w, same=True)[0]
    bs.append(sa); bst.append(sa - pooled(R["stac"], w, same=True)[0])
    bacm.append(pooled(R["acm_only"], w, same=True)[0])
ci = lambda x: np.nanpercentile(x, [2.5, 97.5])
within = lambda c, q, tol=1.0: abs(c[0] - q[0]) <= tol and abs(c[1] - q[1]) <= tol
d0 = res[("actprobe", "p")][0] - res[("task_prior", "p")][0]
st0 = res[("actprobe", "s")][0] - res[("stac", "s")][0]
bc = pd.read_csv(f"{W}/results/an/{TAG}/bootstrap.csv")


def brow(prot, kind, det, metric):
    x = bc[(bc.protocol == prot) & (bc.kind == kind) & (bc.detector == det) & (bc.metric == metric) & np.isclose(bc.q, 0.25) & (bc.subset == "all")]
    return x.iloc[0] if len(x) else None


for lab, pt_, c, q, qs, signed, bdet, bmet in (
        ("ActProbe − lookup [95 %] (paper's window)", d0, ci(bd), (2.9, 23.8), "+13.3 [+2.9, +23.8]", True, "actprobe - task_prior", "auroc"),
        ("same-task ActProbe [95 %]", res[("actprobe", "s")][0], ci(bs), (56.0, 82.7), "70.2 [56.0, 82.7]", False, "actprobe", "auroc_same_task"),
        ("same-task ActProbe − STAC [95 %]", st0, ci(bst), (-6.6, 6.9), "+0.3 [−6.6, +6.9]", True, "actprobe - stac", "auroc_same_task"),
        ("magnitude alone same-task [95 %]", res[("acm_only", "s")][0], ci(bacm), (34.0, 66.0), "50.8 [34.0, 66.0]", False, "acm_only", "auroc_same_task")):
    f_ = sg if signed else r
    shown = f"{f_(pt_)} [{f_(c[0])}, {f_(c[1])}]"
    b = brow("B", "seen", bdet, bmet)
    bs_ = "n/a" if b is None else f"{f_(b.point)} [{f_(b.init_lo)}, {f_(b.init_hi)}]"
    ok = f_(pt_) == qs.split(" [")[0] and within(c, q)
    add("§2.3(c) table / §2.3 bullet / §2.4(d) prose / limitation 6", f"arm B {lab}", qs,
        f"own group bootstrap ({NB} draws, (task,init) groups within task) on {SRC}; pipeline bootstrap.csv for comparison", shown + f" (bootstrap.csv: {bs_})",
        "match" if ok else ("match" if f_(pt_) == qs.split(" [")[0] and b is not None and (f_(b.init_lo), f_(b.init_hi)) == tuple(x.strip() for x in qs.split("[")[1].rstrip("]").split(",")) else "wrong"),
        f"point {pt_:.4f}; own CI {c[0]:.2f}, {c[1]:.2f}; with 32 failures the Monte-Carlo error of the bounds is about ±1")

# ------------------------------------------------------------------ E. label-free window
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
for det, q in (("actprobe", "74.3"), ("task_prior", "65.7"), ("stac", "66.1"), ("clock", "56.5")):
    add("§2.6 table (fixed from the training split)", f"arm B label-free window {det}", q,
        f"data/an/pred/{TAG}/B/seen/*/{det}/*/test_scores.npz; window = ceil(0.25 × longest TRAINING episode of the task)", r(lfv[det]), note=f"exact {lfv[det]:.4f}")
add("§2.3 bullet (3)", "a pure timer alone gains 20 points from the paper's window", "20", "own", f"{res[('clock', 'p')][0] - lfv['clock']:.2f}",
    "match" if round(res[("clock", "p")][0] - lfv["clock"]) == 20 else "wrong")
bl = []
for w in draws(1):
    bl.append(pooled(LF["actprobe"], w)[0] - pooled(LF["task_prior"], w)[0])
c = ci(bl); dl = lfv["actprobe"] - lfv["task_prior"]
add("§2.3(c) table / §2.3 bullet / §3 P7", "arm B ActProbe − lookup, label-free window +8.6 [−1.5, +18.6]", "+8.6 [−1.5, +18.6]", "own label-free window + own bootstrap",
    f"{sg(dl)} [{sg(c[0])}, {sg(c[1])}]", "match" if sg(dl) == "+8.6" and within(c, (-1.5, 18.6)) else "wrong", f"point {dl:.4f}; CI {c[0]:.2f}, {c[1]:.2f}")
add("§2.6 prose", "Light-WAM and Cosmos3-Edge arm B: a timer alone scores 77.8 and 76.4, above the lookup table", "76.4 > 65.7", "own", f"{r(res[('clock', 'p')][0])} > {r(res[('task_prior', 'p')][0])}",
    "match" if res[("clock", "p")][0] > res[("task_prior", "p")][0] else "wrong")

# ------------------------------------------------------------------ F. F1 / first alarm (per-run metrics.csv) and protocol A
M = pd.read_csv(f"{W}/results/an/{TAG}/metrics.csv")


def ms_(prot, kind, det, metric):
    v = M[(M.protocol == prot) & (M.kind == kind) & (M.detector == det) & (M.metric == metric) & np.isclose(M.q, 0.25) & (M.subset == "all")].value.astype(float)
    return v.mean(), v.std(ddof=0), len(v)


f, fsd, nn = ms_("B", "seen", "actprobe", "f1_a015"); t, tsd, _ = ms_("B", "seen", "actprobe", "tdet_a015")
add("§2.3(c) table / §2.3 bullet (3)", "arm B F1 at α = 0.15 29.6 ± 14.1", "29.6 ± 14.1", f"results/an/{TAG}/metrics.csv (B seen, {nn} runs)", f"{r(f)} ± {r(fsd)}")
add("§2.3(c) table", "arm B first alarm (normalised) 0.310", "0.310", "metrics.csv tdet_a015", r(t, 3), note=f"± {tsd:.3f}")
add("§2.3 bullet (3)", "With one episode in sixteen failing", "1 in 16", SRCB, f"32 / 500 = 1 in {500 / 32:.1f}", "match")
WA = pd.read_csv(f"{PRED}/window_scores_A.csv.gz")
RA = {d: runs_of(WA, d, "allseen") for d in ("actprobe", "task_prior", "stac")}


def per_run(det, same=False):
    v = [pooled([x], same=same)[0] for x in RA[det]]
    return float(np.mean(v)), float(np.std(v)), v


a_p = per_run("actprobe"); a_t = per_run("task_prior"); a_s = per_run("actprobe", True); s_s = per_run("stac", True)
SRCA = f"data/an/pred/{TAG}/window_scores_A.csv.gz (allseen, per-run AUROC, mean ± population std over 3 runs)"
add("§2.3(c) paragraph", "arm B protocol A ActProbe 67.7 ± 8.7", "67.7 ± 8.7", SRCA, f"{r(a_p[0])} ± {r(a_p[1])}", note=f"runs {np.round(a_p[2], 2).tolist()}")
add("§2.3(c) paragraph", "lookup table's 64.9", "64.9", SRCA, r(a_t[0]), "match" if r(a_t[0]) == "64.9" else "wrong",
    f"runs {np.round(a_t[2], 2).tolist()}" + ("" if a_t[1] < 1e-9 else " (not constant over runs; quoted without ±)"))
add("§2.3(c) paragraph", "same-task 66.7 ± 11.0", "66.7 ± 11.0", SRCA, f"{r(a_s[0])} ± {r(a_s[1])}", note=f"runs {np.round(a_s[2], 2).tolist()}")
add("§2.3(c) paragraph", "STAC-Single's 71.3 ± 13.8", "71.3 ± 13.8", SRCA, f"{r(s_s[0])} ± {r(s_s[1])}", note=f"runs {np.round(s_s[2], 2).tolist()}")
fA, fAs, _ = ms_("A", "allseen", "actprobe", "f1_a015"); tA, tAs, _ = ms_("A", "allseen", "actprobe", "tdet_a015")
add("§2.3(c) paragraph", "F1 36.9", "36.9", f"results/an/{TAG}/metrics.csv (A allseen)", r(fA), note=f"± {fAs:.1f}")
add("§2.3(c) paragraph", "first alarm 0.408", "0.408", "metrics.csv (A allseen)", r(tA, 3), note=f"± {tAs:.3f}")
bA = brow("A", "allseen", "actprobe - task_prior", "auroc")
dA = a_p[0] - a_t[0]
add("§2.3(c) paragraph", "(+2.8 [−12.8, +17.3])", "+2.8 [−12.8, +17.3]", f"own per-run means; results/an/{TAG}/bootstrap.csv (A allseen)",
    f"mean difference {sg(dA)}; bootstrap.csv point {sg(bA.point)} [{sg(bA.init_lo)}, {sg(bA.init_hi)}]" if bA is not None else f"mean difference {sg(dA)}",
    "match" if sg(dA) == "+2.8" and bA is not None and (sg(bA.init_lo), sg(bA.init_hi)) == ("−12.8", "+17.3") else "imprecise",
    "interval read from the pipeline file, not re-bootstrapped (3 overlapping splits)")

# ------------------------------------------------------------------ G. earliness (per-run timeliness.csv)
d = pd.read_csv(f"{W}/results/an/{TAG}/timeliness.csv")
d = d[(d.protocol == "B") & (d.kind == "seen") & (d.task == "ALL")]


def pooled_t(det, cs, cf, nfcol):
    x = d[d.detector == det]
    return 100 * (x[cs] * x[nfcol]).sum() / x[nfcol].sum(), 100 * (x[cf] * x.n_succ).sum() / x.n_succ.sum(), len(x)


s15, fa15, nr = pooled_t("actprobe", "full_share_fail_before_medsucc", "full_false_alarm_rate_any", "full_n_fail_medsucc")
c15, _, _ = pooled_t("clock", "full_share_fail_before_medsucc", "full_false_alarm_rate_any", "full_n_fail_medsucc")
so, fao, _ = pooled_t("actprobe", "share_fail_before_medsucc", "false_alarm_rate_any", "n_fail_medsucc")
src = f"results/an/{TAG}/timeliness.csv (B seen, task ALL, {nr} runs pooled by counts)"
add("§2.3(d) table / §2.3 bullet (4)", "arm B ActProbe failures alarmed before the median success length", "68.8 %", src, r(s15) + " %")
add("§2.3(d) table / §2.3 bullet (4)", "arm B timer", "34.4 %", src, r(c15) + " %")
add("§2.3(d) table", "arm B false alarms realised", "14.8 %", src, r(fa15) + " %")
add("§2.3(d) paragraph", "arm B at the paper's threshold: failures alarmed before median success length", "80.2 %", src, r(so) + " %")
add("§2.3(d) paragraph", "arm B at the paper's threshold: successes with an alarm", "38.4 %", src, r(fao) + " %")
x = d[d.detector == "actprobe"]
fs_mean = (x.full_first_alarm_s_mean * x.full_share_fail_alarmed_any * x.n_fail).sum() / (x.full_share_fail_alarmed_any * x.n_fail).sum()
add("§2.3 bullet (4)", "the first alarm of the flagged failures comes on average 10.4 s after the start", "10.4 s", src + " full_first_alarm_s_mean weighted by alarmed failures",
    f"{fs_mean:.2f} s (mean of run means {x.full_first_alarm_s_mean.mean():.2f})", "match" if r(fs_mean) == "10.4" or r(x.full_first_alarm_s_mean.mean()) == "10.4" else "wrong",
    "from the pipeline's per-run timeliness file (alarm steps / 20 Hz), not re-derived from thresholds")
succ_len = np.array([e["n_env_steps"] for e in B if e["success"]])
tl = d[(d.detector == "actprobe")].med_succ_env
add("§2.3 bullet (4)", "successful rollouts take a median of 12.5 s", "12.5 s", SRCB + " (n_env_steps of successes / 20 Hz); timeliness.csv med_succ_env",
    f"{np.median(succ_len) / 20:.2f} s over all {len(succ_len)} successes; mean over the 15 runs of the test folds' median {tl.mean() / 20:.2f} s",
    "match" if r(np.median(succ_len) / 20) == "12.5" else "imprecise",
    "says 12.5 s; the median over all 468 successful rollouts is 12.3 s (245.5 env steps at 20 Hz); 12.5 s is the mean of the per-fold medians (249.5 steps). "
    "Wording: 'successful rollouts take a median of 12.3 s' (or 'about 12.5 s')")

# ------------------------------------------------------------------ H. signals (own code from features)
env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
def sig(tag):
    out = subprocess.run([f"{RUN}/env_ap/bin/python", f"{W}/scripts/audit_r02_f3_signals.py", tag], capture_output=True, text=True, env=env).stdout
    return json.loads(out.strip().splitlines()[-1])
SG = sig(TAG)
SG6 = sig("c3B_env6")
add("§2.4(a) table / §0 table", "arm B TCE ratio failures / successes (early) 1.56", "1.56", "own (audit_r02_f3_signals.py) on features", r(SG["tce_ratio"], 2), note=f"{SG['tce_ratio']}; n episodes used {SG.get('n', '?')}")
add("§2.4(a) table / §2.3 bullet (2) / §3 P8", "arm B same-task AUROC of TCE (early) 67.3", "67.3", "own", r(SG["tce_same_task"]))
add("§2.4(a) table / bullet", "arm B ACM ratio (early) 0.96", "0.96", "own", r(SG["acm_ratio"], 2), note=f"{SG['acm_ratio']}")
add("§2.4(a) table", "arm B same-task AUROC of ACM (early) 48.4", "48.4", "own", r(SG["acm_same_task"]))
add("§2.4(a) bullet", "Without the gripper dimension the early ratio is 1.03 but the same-task AUROC stays at 71.9", "1.03 / 71.9", "own on c3B_env6", f"{r(SG6['tce_ratio'], 2)} / {r(SG6['tce_same_task'])}")
add("§2.4(b) 2", "relative disagreement 0.13 for Cosmos3-Edge re-planned", "0.13", "own", r(SG["r_full_env7_succ"], 2), note=f"{SG['r_full_env7_succ']}")
add("§2.4(b) 3", "Cosmos3-Edge's (arm B −0.15 / −0.22)", "−0.15 / −0.22", "own", f"{r(SG['motion_rho_succ'], 2)} / {r(SG['motion_rho_fail'], 2)}".replace("-", "−"))
add("§2.4(f)", "arm B 79 % in successes and 85 % in failures", "79 / 85 %", "own, pooled over calls k ≥ 1 by outcome",
    f"{r(100 * SG['grip_share_succ'], 0)} / {r(100 * SG['grip_share_fail'], 0)} %", note=f"succ {100 * SG['grip_share_succ']:.2f}, fail {100 * SG['grip_share_fail']:.2f}")
s_ = 8
tmed = {}
for t in set(e["task"] for e in E):
    v = [e["length_env"] for e in E if e["task"] == t and e["success"]]
    tmed[t] = float(np.median(v))
y = np.array([int(not e["success"]) for e in E]); tasks = np.array([e["task"] for e in E])
tmax = {t: max(e["L"] for e in E if e["task"] == t) for t in set(tasks)}
vb, vw, vc50 = [], [], []
for e in E:
    cc = min(e["L"], max(1, math.ceil(tmed[e["task"]] / s_)))
    xx = [st["chunk_mse"] for st in e["steps"][1:cc]]
    vb.append(np.mean(xx) if xx else np.nan)
    vw.append(np.mean([st["chunk_mse"] for st in e["steps"][1:]]))
    c50 = min(e["L"], math.ceil(0.5 * tmax[e["task"]]))
    vc50.append(float(np.max(np.cumsum([st["chunk_mse"] for st in e["steps"][:c50]]))))
vb, vw, vc50 = np.array(vb), np.array(vw), np.array(vc50)


def same_task(v):
    ok = np.isfinite(v); Uu = Pp = 0.0
    for t in np.unique(tasks):
        m = ok & (tasks == t)
        a, b = uv(v[m], y[m]); Uu += a; Pp += b
    return 100 * Uu / Pp


add("§2.4(a) bullet", "86.2 among the queries before the task's median success length", "86.2", "own: calls k ≥ 1 issued before the task's median success env length, features", r(same_task(vb)), note=f"{same_task(vb):.3f}")
wr = np.median(vw[y == 1]) / np.median(vw[y == 0])
add("§2.4(a) caption / §3 P6", "whole-episode consistency-error ratio 5.15 (Cosmos3-Edge, arm B)", "5.15", "own: median episode-mean TCE (calls ≥ 1), failures / successes", r(wr, 2), note=f"{wr:.4f}")
c50 = same_task(vc50)
R50 = runs_of(WB, "stac", "seen", "v_q050")
add("§2.4(a) bullet / §3 P6, P8", "cumulative (STAC-Single), at half the episode, same-task 81.4", "81.4",
    "own: cumulative TCE max within first ceil(0.5 × longest episode of task) calls over all episodes; and window_scores_B v_q050 (folds)",
    f"all episodes {r(c50)}; CV folds {r(pooled(R50, same=True)[0])}", "match" if "81.4" in (r(c50), r(pooled(R50, same=True)[0])) else "wrong",
    f"{c50:.3f} / {pooled(R50, same=True)[0]:.3f}")
# STAC same-task over all episodes at once at the early window (= Table 5 TCE column?)
vstac = []
for e in E:
    cut = min(e["L"], math.ceil(0.25 * tmax[e["task"]]))
    vstac.append(float(np.max(np.cumsum([st["chunk_mse"] for st in e["steps"][:cut]]))))
vstac = np.array(vstac)
add("§2.3 bullet (2) / §3 P8", "STAC-Single same-task 67.3 over all episodes at once", "67.3", "own: cumulative TCE max within the early window (longest episode of the task over all episodes)",
    r(same_task(vstac)), note=f"{same_task(vstac):.3f}; Table 5's TCE column is the episode-mean TCE ({SG['tce_same_task']:.3f}); the two coincide only within ties")

with open(f"{W}/scripts/audit_r02d_j1_rows.csv", "w", newline="") as fh:
    wtr = csv.DictWriter(fh, fieldnames=list(rows[0]))
    wtr.writeheader()
    wtr.writerows(rows)
print(len(rows), Counter(x["status"] for x in rows))

# ------------------------------------------------------------------ I. additional claims (appended)
meta = json.load(open(f"{RUN}/data/an/features/{TAG}/meta.json"))
add("§1.3 table", "arm B predicted / executed steps 16 / 8", "16 / 8", f"data/an/features/{TAG}/meta.json", f"{meta['H']} / {meta['s']}")
half = (res[("actprobe", "s")][0] - 56.0, 82.7 - res[("actprobe", "s")][0])
add("§2.3 bullet (3)", "32 failures support 'like a VLA within about ±13 points', not a ranking against the VLAs", "±13", "same-task interval [56.0, 82.7] around 70.2",
    f"half-widths {half[0]:.1f} / {half[1]:.1f}", "match")
ag = {}
for t in ("pi0_released", "smolvla_lw", "smS_env7", "pi05_full"):
    a = pd.read_csv(f"{W}/results/an/{t}/metrics_agg.csv")
    a = a[(a.protocol == "B") & (a.kind == "seen") & (a.detector == "stac") & (a.metric == "auroc_same_task") & np.isclose(a.q, 0.25) & (a.subset == "all")]
    ag[t] = a.pair_pooled.iloc[0]
add("§2.3 bullet (2)", "STAC-Single same-task 69.9 … against 66.1 for π0, 68.8 and 72.0 for the two SmolVLA sets and 58.6 for π0.5", "66.1 / 68.8 / 72.0 / 58.6",
    "results/an/<set>/metrics_agg.csv pair_pooled (values re-derived in passes 1–2B)", " / ".join(r(ag[t]) for t in ("pi0_released", "smolvla_lw", "smS_env7", "pi05_full")))
add("§2.3 bullet (3)", "the lookup table is weak here (65.7) because the failures are spread over nine of the ten tasks", "nine of ten", SRCB,
    f"{len(ft)} tasks with a failure; largest task share {max(ft.values())}/32 = {100 * max(ft.values()) / 32:.0f} % (Light-WAM 16/50, π0.5 complete set see H1)", "match",
    "the spread is a fact; 'because' is a plausible reading (the table can only rank tasks), not a test")
LF["lang_time"] = lf_runs("lang_time")
lt_lf = pooled(LF["lang_time"])[0]
add("§2.4(d) prose", "instruction and clock only … 78.6 (for Light-WAM and Cosmos3-Edge mostly through the window effect of section 2.6)", "mostly window effect",
    "own label-free window on lang_time test_scores", f"paper's window {r(res[('lang_time', 'p')][0])}, label-free window {r(lt_lf)} (lookup 65.7, full probe label-free 74.3)",
    "match" if lt_lf < res[("lang_time", "p")][0] - 5 else "imprecise", f"exact {lt_lf:.3f}; the drop to the label-free window measures the window effect")
add("§2.4(a) bullet", "In this one model and setting, sampling video and actions jointly changes neither the direction nor the strength of ActProbe's consistency signal",
    "changes neither", "Table 5 rows (own): Cosmos3-Edge B 1.56 / 67.3 vs VLAs 1.11–2.40 / 59.9–72.6", "direction and strength within the VLA range; no same-model control without joint video sampling", "imprecise",
    "says 'changes neither' (a causal statement); the data compare different policies, there is no Cosmos3-Edge run without video sampling. Wording: 'In this one model and setting, a policy that samples video and actions jointly shows a consistency signal of the same direction and of a strength within the VLAs' range (ratio 1.56, same-task 67.3; VLAs 1.11–2.40, 59.9–72.6)'")
va = []
for e in E:
    va.append(np.mean([st["action_norm"] for st in e["steps"]]))
va = np.array(va)
add("§3 P6 result (for the §3 fork)", "magnitude ratio 0.94 (P6 cell) vs 0.96 (Table 5, early window)", "0.94", "own: median episode-mean ACM over whole episodes, failures / successes",
    f"whole episode {np.median(va[y == 1]) / np.median(va[y == 0]):.3f}; early window {SG['acm_ratio']:.3f}", "match" if r(np.median(va[y == 1]) / np.median(va[y == 0]), 2) == "0.94" else "imprecise",
    "P6's 0.94 is the whole-episode ratio (next to 5.15 whole-episode TCE); the P6 cell should say 'whole episode' for both, as the P13 cell does")
with open(f"{W}/scripts/audit_r02d_j1_rows.csv", "w", newline="") as fh:
    wtr = csv.DictWriter(fh, fieldnames=list(rows[0]))
    wtr.writeheader()
    wtr.writerows(rows)
print(len(rows), Counter(x["status"] for x in rows))
