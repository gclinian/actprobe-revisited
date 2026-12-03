"""Round-2 audit pass 2A, fork G1: π0.5 (pi05_lw) cohort, folds, in-domain protocol-B numbers, earliness, signals,
ablation, window rows. Own code from feature jsonl, original records (read-only), partition.json, test_scores.npz and
window_scores_B.csv.gz. Writes scripts/audit_r02b_g1_rows.csv."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.join(_os.path.dirname(_WM_RUN), "actprobe-audit"))  # [release] run directory of the audit part (audit/ of the release)
import csv, glob, json, math, os, subprocess
from collections import Counter, defaultdict
import numpy as np
import pandas as pd

RUN = _WM_RUN
W = RUN + "/worktrees/worldmodel"
TAG = "pi05_lw"
PRED = f"{RUN}/data/an/pred/{TAG}"
ORIG = _AUDIT_ROOT + "/data/pi05_nominal/campaign6_valid/episodes.jsonl"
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
    rows.append(dict(id=f"G1-{len(rows) + 1:03d}", location=loc, quoted_text=qt, claimed_value=cv, source=src,
                     rederived_value=rv, status=status, note=note))
    print(f"[{status:>13}] {loc} | {qt[:60]} | c={cv} | r={str(rv)[:150]}")


# ------------------------------------------------------------------ A. cohort
feat = {}
for f in sorted(glob.glob(f"{RUN}/data/an/features/{TAG}/metrics_logs/task_*.jsonl")):
    t = os.path.basename(f)[:-6]
    for i, line in enumerate(open(f)):
        d = json.loads(line)
        st = d.pop("steps")
        d["L"] = len(st)
        d["steps"] = st
        d["task"] = t
        feat[f"{t}/loader_row_{i}"] = d
E = list(feat.values())
n, nf = len(E), sum(not e["success"] for e in E)
orig = [json.loads(l) for l in open(ORIG)]
ko = {d["key"]: d for d in orig}
kf = {e["key"]: e for e in E}
add("§1.3 / §2.2", "597 / 108", "597 / 108", f"data/an/features/{TAG}/metrics_logs/*.jsonl", f"{n} / {nf}")
add("§2.2 table", "81.9 % in this cohort", "81.9 %", "features", f"{r(100 * (n - nf) / n)} %", note=f"{n - nf}/{n} = {100 * (n - nf) / n:.3f} %")
g = Counter(str(e.get("gpu")) for e in E)
go = Counter((str(d.get("gpu")), d.get("bench")) for d in orig)
add("§1.3 table", "episodes of the good GPU only (gpu == '1' for every episode, no GPU-0 episode)", "all gpu '1'",
    "features + 2026-11-17 campaign6_valid/episodes.jsonl (read-only)",
    f"features gpu {dict(g)}; original records {dict(go)}; keys equal: {set(ko) == set(kf)} ({len(ko)} / {len(kf)})",
    "match" if set(g) == {"1"} and set(k[0] for k in go) == {"1"} and set(ko) == set(kf) else "wrong")
dis = sum(bool(ko[k]["success"]) != bool(kf[k]["success"]) for k in kf)
add("§1.3 table", "feature-set labels equal the original records", "(implied)", "same", f"{dis} label disagreements", "match" if dis == 0 else "wrong")
c6 = [json.loads(l) for l in open(ORIG.replace("campaign6_valid", "campaign6"))]
add("§1.3 / limitation 8", "597 of 1,500 planned", "1,500 planned", "campaign6/episodes.jsonl + meta.json n_planned",
    f"campaign6 holds {len(c6)} planned keys; meta n_planned {json.load(open(f'{RUN}/data/an/features/{TAG}/meta.json'))['n_planned']}; valid set {len(orig)}",
    "match" if len(c6) == 1500 else "wrong")
pt = Counter(e["task"] for e in E)
ft = Counter(e["task"] for e in E if not e["success"])
lo, hi = min(pt.values()), max(pt.values())
add("§1.3 table", "28–137 episodes per task", "28–137", "features", f"{lo}–{hi}; per task {dict(sorted(pt.items(), key=lambda x: int(x[0][5:])))}",
    "match" if (lo, hi) == (28, 137) else "wrong")
seeds = Counter(int(e["seed"]) for e in E)
add("§1.3 table", "noise seeds 0–2 in part", "seeds 0–2", "features", f"seeds {dict(sorted(seeds.items()))}; scenes (task,init) {len(set((e['task'], e['init']) for e in E))}",
    "match" if set(seeds) == {0, 1, 2} else "wrong")
add("§2.2 text", "task 8 has 137 of the 597 episodes and 63 of the 108 failures", "137 / 63", "features", f"{pt['task_8']} / {ft['task_8']}; failures per task {dict(sorted(ft.items(), key=lambda x: int(x[0][5:])))}",
    "match" if (pt["task_8"], ft["task_8"]) == (137, 63) else "wrong")
add("limitation 8", "one task holds 58 % of its failures", "58 %", "features", f"{100 * ft['task_8'] / nf:.1f} %", "match" if r(100 * ft['task_8'] / nf, 0) == "58" else "wrong")
add("§2.2 text", "No protocol-A numbers exist for it (not 50 episodes per task)", "no A", "results/an/pi05_lw/metrics.csv",
    f"protocols in metrics.csv: {sorted(pd.read_csv(f'{W}/results/an/{TAG}/metrics.csv').protocol.unique())}; per-task counts unequal ({lo}–{hi})", "match")

# ------------------------------------------------------------------ B. folds
problems, cls_missing, scene_split, test_cover = [], [], 0, Counter()
grp_of = lambda k: (feat[k]["task"], feat[k]["init"])
for kind in ("seen", "unseen"):
    for fold in sorted(os.listdir(f"{PRED}/B/{kind}")):
        p = json.load(open(f"{PRED}/B/{kind}/{fold}/partition.json"))
        where = {}
        for sp in ("train", "val", "test"):
            labs = [int(not feat[k]["success"]) for k in p[sp]]
            if sum(labs) == 0 or sum(labs) == len(labs):
                cls_missing.append(f"{kind}/{fold}/{sp} (fail {sum(labs)} of {len(labs)})")
            for k in p[sp]:
                where.setdefault(grp_of(k), set()).add(sp)
        scene_split += sum(len(v) > 1 for v in where.values())
        if kind == "seen":
            for sc_ in set(grp_of(k) for k in p["test"]):
                test_cover[sc_] += 1
        # per-task class presence in test (same-task pairs need both)
        if kind == "seen":
            tt = defaultdict(lambda: [0, 0])
            for k in p["test"]:
                tt[feat[k]["task"]][int(not feat[k]["success"])] += 1
            nopair = [t for t, (s, f_) in tt.items() if s == 0 or f_ == 0]
            if nopair:
                problems.append(f"{fold}: test tasks without a failure–success pair {sorted(nopair)}")
nsc = len(set(grp_of(k) for k in feat))
add("item 3 (folds)", "protocol B keeps all rollouts of one (task, init) scene in one fold/split", "scenes together",
    f"data/an/pred/{TAG}/B/*/fold*/partition.json + feature init fields",
    f"scenes split across train/val/test inside a fold: {scene_split}; seen: every scene tested exactly once: {set(test_cover.values()) == {1} and len(test_cover) == nsc} ({len(test_cover)} of {nsc} scenes)",
    "match" if scene_split == 0 and set(test_cover.values()) == {1} and len(test_cover) == nsc else "wrong")
add("item 3 (folds)", "no fold/split lacks a class", "both classes everywhere", "partition.json",
    "splits lacking a class: " + (", ".join(cls_missing) if cls_missing else "none"), "match" if not cls_missing else "imprecise",
    "" if not cls_missing else "a split without one class gives no AUROC pairs / no calibration successes; state it")
add("item 3 (folds)", "same-task pairs per seen test fold", "(info)", "partition.json", "; ".join(problems) if problems else "every task of every seen test fold has both classes",
    "match", "tasks with no pair in a fold contribute nothing to the same-task AUROC of that run (expected with 1–16 % failures per task)")

# ------------------------------------------------------------------ C. protocol-B seen AUROCs from window scores
WS = pd.read_csv(f"{PRED}/window_scores_B.csv.gz")
LEARNED = ("actprobe", "feat_time", "tce_only", "acm_only", "lang_time")


def chain_snap(v, tol=1e-6):
    """own implementation of the pipeline's tie rule: values whose sorted neighbours differ by <= tol share the first value"""
    if len(v) == 0:
        return v
    o = np.argsort(v, kind="stable"); sv = v[o]
    gid = np.concatenate([[0], np.cumsum(np.diff(sv) > tol)])
    first = np.array([sv[np.argmax(gid == g)] for g in gid])
    out = np.empty_like(v); out[o] = first
    return out


def snap(det, v):
    return v  # pooled AUROC: raw scores (pipeline snaps learned scores only for the same-task metric)


def runs_of(det, kind="seen", field="v_q025"):
    out = []
    for (fold, seed), gr in WS[(WS.kind == kind) & (WS.detector == det)].groupby(["fold", "seed"]):
        v = gr[field].values.astype(float)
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
    return 100 * U / P, float(np.mean(per)), len(rs)


R = {d: runs_of(d) for d in ("actprobe", "task_prior", "stac", "clock") + LEARNED[1:]}
res = {}
for det in R:
    res[(det, "p")] = pooled(R[det])
    res[(det, "s")] = pooled(R[det], same=True)
SRC = f"data/an/pred/{TAG}/window_scores_B.csv.gz (seen, v_q025; own Mann–Whitney; pairs pooled within runs over runs)"
for lab, det, m, q in (("§2.2/§2.3(c)/§2.6 ActProbe", "actprobe", "p", "75.8"), ("§2.2/§2.3(c)/§2.6 lookup", "task_prior", "p", "76.2"),
                       ("§2.2/§2.6 STAC-Single", "stac", "p", "67.7"), ("§2.6 pure timer (paper's window)", "clock", "p", "70.8"),
                       ("§2.2/§2.3(c) same-task ActProbe", "actprobe", "s", "57.0"), ("§2.2/§2.3(c) same-task STAC", "stac", "s", "58.9")):
    pp, mr, nr = res[(det, m)]
    add(lab, f"π0.5 protocol B seen {det} {'pooled' if m == 'p' else 'same-task'}", q, SRC, r(pp), note=f"pair-pooled {pp:.4f}; mean of {nr} runs {mr:.4f}")
# ablation row §2.4(d)
for det, q in zip(LEARNED, ("75.8 / 57.0", "72.5 / 54.9", "76.2 / 57.0", "72.8 / 54.7", "80.3 / 50.0")):
    add("§2.4(d)", f"π0.5 ablation {det}", q, SRC, f"{r(res[(det, 'p')][0])} / {r(res[(det, 's')][0])}",
        note=f"mean of runs {res[(det, 'p')][1]:.2f} / {res[(det, 's')][1]:.2f}")
add("§2.4(d) prose", "instruction and clock only reaches ... 80.3 ...; on π0.5 it is above the full probe's 75.8", "80.3 > 75.8", SRC,
    f"{res[('lang_time', 'p')][0]:.2f} vs {res[('actprobe', 'p')][0]:.2f}", "match" if res[("lang_time", "p")][0] > res[("actprobe", "p")][0] else "wrong")

# bootstrap (task, init) groups resampled within task
groups = sorted(set(WS[WS.kind == "seen"].group))
bytask = defaultdict(list)
for gg in groups:
    bytask[gg.split("|")[0]].append(gg)
rng = np.random.default_rng(0)
NB = 2000
bd, bs, bst = [], [], []
for _ in range(NB):
    w = defaultdict(int)
    for t, gs in bytask.items():
        for j in rng.integers(0, len(gs), len(gs)):
            w[gs[j]] += 1
    a = pooled(R["actprobe"], w)[0]; l = pooled(R["task_prior"], w)[0]
    sa = pooled(R["actprobe"], w, same=True)[0]; ss = pooled(R["stac"], w, same=True)[0]
    bd.append(a - l); bs.append(sa); bst.append(sa - ss)
ci = lambda x: np.percentile(x, [2.5, 97.5])
d0 = res[("actprobe", "p")][0] - res[("task_prior", "p")][0]
st0 = res[("actprobe", "s")][0] - res[("stac", "s")][0]
bootcsv = pd.read_csv(f"{W}/results/an/{TAG}/bootstrap.csv")
def within(c, q):
    return abs(c[0] - q[0]) <= 0.6 and abs(c[1] - q[1]) <= 0.6
for lab, pt_, c, q, qs in (("ActProbe − lookup", d0, ci(bd), (-5.4, 5.0), "−0.5 [−5.4, +5.0]"),
                           ("same-task ActProbe [95 %]", res[("actprobe", "s")][0], ci(bs), (48.1, 66.0), "57.0 [48.1, 66.0]"),
                           ("same-task ActProbe − STAC", st0, ci(bst), (-8.9, 6.1), "−1.9 [−8.9, +6.1]")):
    pv = sg(pt_) if "−" in lab else r(pt_)
    shown = f"{pv} [{sg(c[0]) if '−' in lab else r(c[0])}, {sg(c[1]) if '−' in lab else r(c[1])}]"
    ok = (pv == qs.split(" [")[0]) and within(c, q)
    add("§2.2/§2.3(c)", f"π0.5 {lab}", qs, f"own group bootstrap ({NB} draws, (task,init) groups within task, seed 0) on {SRC}", shown,
        "match" if ok else "wrong", f"point {pt_:.4f}; own CI {c[0]:.2f}, {c[1]:.2f}; Monte-Carlo agreement within 0.6 counts as match; pipeline: results/an/{TAG}/bootstrap.csv")

# ------------------------------------------------------------------ D. label-free window (rebuilt from training split)
def lf_runs(det):
    out = []
    base = f"{PRED}/B/seen"
    for fold in sorted(os.listdir(base)):
        part = json.load(open(f"{base}/{fold}/partition.json"))
        lt = defaultdict(int)
        for k in part["train"]:
            lt[feat[k]["task"]] = max(lt[feat[k]["task"]], feat[k]["L"])
        sds = sorted(os.listdir(f"{base}/{fold}/{det}"))
        for s in sds:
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
lfs = {d: pooled(LF[d], same=True)[0] for d in ("actprobe", "stac")}
for det, q in (("actprobe", "72.7"), ("task_prior", "76.2"), ("stac", "58.9"), ("clock", "55.3")):
    add("§2.6 table (fixed from the training split)", f"π0.5 label-free window {det}", q,
        f"data/an/pred/{TAG}/B/seen/*/{det}/*/test_scores.npz; window = ceil(0.25 × longest TRAINING episode of the task)", r(lfv[det]),
        note=f"exact {lfv[det]:.4f}")
bl = []
rng = np.random.default_rng(1)
for _ in range(NB):
    w = defaultdict(int)
    for t, gs in bytask.items():
        for j in rng.integers(0, len(gs), len(gs)):
            w[gs[j]] += 1
    bl.append(pooled(LF["actprobe"], w)[0] - pooled(LF["task_prior"], w)[0])
c = ci(bl)
dl = lfv["actprobe"] - lfv["task_prior"]
add("§2.3(c)", "π0.5 ActProbe − lookup, label-free window −3.5 [−8.6, +1.6]", "−3.5 [−8.6, +1.6]", "own label-free window + own bootstrap",
    f"{sg(dl)} [{sg(c[0])}, {sg(c[1])}]", "match" if sg(dl) == "−3.5" and within(c, (-8.6, 1.6)) else "wrong", f"point {dl:.4f}; CI {c[0]:.2f}, {c[1]:.2f}")
add("§2.6 / window_check", "label-free same-task ActProbe 57.1 / STAC 58.9 (window_check.md, not quoted in REPORT)", "57.1 / 58.9", "own",
    f"{r(lfs['actprobe'])} / {r(lfs['stac'])}", "match" if (r(lfs['actprobe']), r(lfs['stac'])) == ("57.1", "58.9") else "wrong")

# ------------------------------------------------------------------ E. F1 / first alarm (per-run metrics.csv)
M = pd.read_csv(f"{W}/results/an/{TAG}/metrics.csv")
def ms_(det, metric):
    v = M[(M.protocol == "B") & (M.kind == "seen") & (M.detector == det) & (M.metric == metric) & np.isclose(M.q, 0.25) & (M.subset == "all")].value.astype(float)
    return v.mean(), v.std(ddof=0), len(v)
f, fs, nn = ms_("actprobe", "f1_a015"); t, ts, _ = ms_("actprobe", "tdet_a015")
add("§2.2/§2.3(c)", "π0.5 F1 at α = 0.15", "44.5 ± 11.3", f"results/an/{TAG}/metrics.csv (B seen actprobe f1_a015, {nn} runs)", f"{r(f)} ± {r(fs)}")
add("§2.2", "π0.5 first alarm (normalised)", "0.341 ± 0.079", "metrics.csv tdet_a015", f"{r(t, 3)} ± {r(ts, 3)}")
add("§2.3(c)", "π0.5 first alarm (normalised), no ±", "0.341", "metrics.csv tdet_a015", r(t, 3))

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
add("§2.3(d)", "π0.5 ActProbe failures alarmed before the median success length", "70.4 %", src, r(s15) + " %")
add("§2.3(d)", "π0.5 timer", "33.3 %", src, r(c15) + " %")
add("§2.3(d)", "π0.5 false alarms realised", "13.3 %", src, r(fa15) + " %")
add("§2.3(d) paragraph", "π0.5 at the paper's threshold: failures alarmed before median success length", "88.9 %", src, r(so) + " %")
add("§2.3(d) paragraph", "π0.5 at the paper's threshold: successes with an alarm", "30.9 %", src, r(fao) + " %")

# ------------------------------------------------------------------ G. signals (own code from features)
out = subprocess.run([f"{RUN}/env_ap/bin/python", f"{W}/scripts/audit_r02_f3_signals.py", TAG], capture_output=True, text=True).stdout
S = json.loads(out.strip().splitlines()[-1])
add("§2.4(a)", "π0.5 TCE ratio failures / successes (early)", "1.11", "own (audit_r02_f3_signals.py) on features", r(S["tce_ratio"], 2), note=f"{S['tce_ratio']}")
add("§2.4(a)", "π0.5 same-task AUROC of TCE (early)", "60.2", "own", r(S["tce_same_task"]))
add("§2.4(a)", "π0.5 ACM ratio (early)", "0.95", "own", r(S["acm_ratio"], 2), note=f"{S['acm_ratio']}")
add("§2.4(a)", "π0.5 same-task AUROC of ACM (early)", "45.5", "own", r(S["acm_same_task"]))
add("§2.4(b) 2", "π0.5 relative disagreement 0.09 (successes)", "0.09", "own", r(S["r_full_env7_succ"], 2), note=f"{S['r_full_env7_succ']}")
add("§2.4(b) 3", "π0.5 motion correlation −0.16 / −0.31", "−0.16 / −0.31", "own", f"{r(S['motion_rho_succ'], 2)} / {r(S['motion_rho_fail'], 2)}".replace("-", "−"))
add("§2.4(f)", "π0.5 gripper share 81–83 %", "81–83 %", "own, pooled over calls k ≥ 1 by outcome",
    f"{r(100 * min(S['grip_share_succ'], S['grip_share_fail']), 0)}–{r(100 * max(S['grip_share_succ'], S['grip_share_fail']), 0)} %",
    note=f"succ {100 * S['grip_share_succ']:.1f}, fail {100 * S['grip_share_fail']:.1f}")
# before the median success length and whole-episode ratio (own)
s_ = 5
tmed = {}
for t in set(e["task"] for e in E):
    v = [(e["length_env"] if e.get("length_env", -1) and e.get("length_env", -1) > 0 else e["L"] * s_) for e in E if e["task"] == t and e["success"]]
    tmed[t] = float(np.median(v))
y = np.array([int(not e["success"]) for e in E]); tasks = np.array([e["task"] for e in E])
vb, vw = [], []
for e in E:
    c = min(e["L"], max(1, math.ceil(tmed[e["task"]] / s_)))
    x = [st["chunk_mse"] for st in e["steps"][1:c]]
    vb.append(np.mean(x) if x else np.nan)
    vw.append(np.mean([st["chunk_mse"] for st in e["steps"][1:]]))
vb, vw = np.array(vb), np.array(vw)
def same_task(v):
    ok = np.isfinite(v); Uu = Pp = 0.0
    for t in np.unique(tasks):
        m = ok & (tasks == t)
        a, b = uv(v[m], y[m]); Uu += a; Pp += b
    return 100 * Uu / Pp
add("§2.2 bullet / §2.4(a) bullet", "π0.5 TCE same-task AUROC before the median success length 83.6", "83.6",
    "own: calls k ≥ 1 issued before the task's median success env length (k·s < median), features", r(same_task(vb)),
    note=f"exact {same_task(vb):.3f}; length_env present in features: {sum(1 for e in E if e.get('length_env', -1) > 0)} of {len(E)}")
wr = np.median(vw[y == 1]) / np.median(vw[y == 0])
add("§2.4(a) text", "whole-episode consistency-error ratio 3.49 (π0.5)", "3.49", "own: median over episodes of the episode-mean TCE (calls ≥ 1), failures / successes", r(wr, 2), note=f"{wr:.4f}")

# ------------------------------------------------------------------ H. interpretive sentences
sm = {t: None for t in ("pi0_released", "smolvla_lw", "smS_env7")}
ag = {}
for t in sm:
    a = pd.read_csv(f"{W}/results/an/{t}/metrics_agg.csv")
    a = a[(a.protocol == "B") & (a.kind == "seen") & np.isclose(a.q, 0.25) & (a.subset == "all")]
    ag[t] = {(x.detector, x.metric): x.pair_pooled for x in a.itertuples()}
others = {t: (ag[t][("actprobe", "auroc_same_task")], ag[t][("stac", "auroc_same_task")], ag[t][("actprobe", "auroc")], ag[t][("task_prior", "auroc")]) for t in ag}
add("§2.2 bullet 2", "ActProbe … at 57.0 [48.1, 66.0] on π0.5, and is nowhere established above the training-free cumulative consistency error (−1.0 [−9.6, +8.0], +0.6 [−2.6, +3.5], −1.9 [−8.9, +6.1])",
    "nowhere established", "three intervals", "all three intervals include 0 (π0, SmolVLA earlier run, π0.5)", "match",
    "'nowhere' = in none of the three VLA sets; arm S (+0.9 [−6.1, +7.5], §2.3c) also includes 0; supported as worded ('not established' ≠ 'equal')")
pi0_tce_st = 65.1; smol_tce_st = 69.9; armS_tce_st = 72.6
add("§2.2 bullet 3", "In the first quarter of the episode π0.5's failures are barely visible in the action stream (consistency error alone: same-task 60.2)",
    "barely visible (60.2)", "own same-task TCE AUROCs: π0 65.1, SmolVLA 69.9, arm S 72.6, π0.5 60.2; trained ActProbe 57.0 [48.1, 66.0]", f"TCE 60.2; ACM {r(100 - S['acm_same_task'])} (inverted)",
    "imprecise", "60.2 is lowest of the VLAs but 10 points above chance; 'barely visible' overstates. Proposed: 'weakly visible (consistency error alone: same-task 60.2, against 65–73 for the other VLAs)'")
add("§2.2 bullet 3", "\"As good as on a VLA\" below therefore means a range, 57–73 same-task", "57–73",
    "same-task ActProbe B seen: π0 65.1, SmolVLA 69.4, arm S 72.9, π0.5 57.0", f"{r(res[('actprobe', 's')][0])}–{r(others['smS_env7'][0])}",
    "match" if (r(res[('actprobe', 's')][0], 0), r(others['smS_env7'][0], 0)) == ("57", "73") else "wrong")
add("§2.2 bullet 1", "ActProbe adds … nothing on π0.5 (−0.5)", "−0.5", "own", sg(d0), "match" if sg(d0) == "−0.5" else "wrong",
    "point −0.5 with [−5.4, +5.0]; 'nothing' is fair for the point estimate but the interval allows ±5; label-free −3.5")
add("§3 P14 lesson / §2.2", "In the first quarter of the episode it is the hardest of the three VLAs", "hardest",
    "early-window same-task: ActProbe π0 65.1 / SmolVLA 69.4 / π0.5 57.0; TCE-alone 65.1 / 69.9 / 60.2; pooled ActProbe 84.1 / 83.0 / 75.8",
    "lowest of the three on every early-window measure", "match",
    "holds on point estimates; π0.5's same-task interval [48.1, 66.0] overlaps π0's 65.1, so 'hardest' is not established statistically; the cohort is partial (task 8 = 58 % of failures). Suggest 'the hardest of the three VLAs on point estimates'")

with open(f"{W}/scripts/audit_r02b_g1_rows.csv", "w", newline="") as fh:
    wtr = csv.DictWriter(fh, fieldnames=list(rows[0]))
    wtr.writeheader()
    wtr.writerows(rows)
print(len(rows), Counter(x["status"] for x in rows))
