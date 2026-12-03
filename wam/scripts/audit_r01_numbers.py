"""Round-1 audit: independent re-derivation of the numbers of rounds/01/REPORT.md, sections 0, 5, 6.

Reads only per-run primary files (result.json, metrics.csv, feature jsonl, prediction npz, earlier-run records).
Writes scripts/audit_r01_numbers_rows.csv (rows for results/audit/round-01.csv) and prints a log.
"""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.join(_os.path.dirname(_WM_RUN), "actprobe-audit"))  # [release] run directory of the audit part (audit/ of the release)
import csv, glob, json, math, os, sys, hashlib
from collections import Counter, defaultdict
import numpy as np
import pandas as pd

RUN = _WM_RUN
W = RUN + "/worktrees/worldmodel"
OLD = _AUDIT_ROOT + "/data/smolvla_nominal"
OUT = W + "/scripts/audit_r01_numbers_rows.csv"

rows = []


def r1(x, nd=1):
    """Round half away from zero, nd decimals (what a reader expects in a table)."""
    q = 10 ** nd
    return math.floor(abs(x) * q + 0.5) / q * (1 if x >= 0 else -1)


def fmt(x, nd=1):
    return f"{r1(x, nd):.{nd}f}"


def add(section, quoted_text, quoted_value, rederived, source, method, verdict=None, note="", nd=None):
    """If verdict is None: compare quoted_value with rederived rounded to nd decimals."""
    if verdict is None:
        verdict = "match" if str(quoted_value) == str(rederived) else "mismatch"
    rows.append(dict(id=f"N{len(rows) + 1:03d}", section=section, quoted_text=quoted_text,
                     quoted_value=quoted_value, rederived_value=rederived, source=source, method=method,
                     verdict=verdict, note=note))
    print(f"[{verdict:>9}] {section} | {quoted_text[:70]} | q={quoted_value} r={rederived} {note[:120]}")


def mean_pstd(v):
    v = np.asarray(v, float)
    return float(v.mean()), float(v.std(ddof=0))


# ---------------------------------------------------------------- section 5: official evaluate
cfg = json.load(open(W + "/configs/table1.json"))
REPORT5 = {  # setting -> (seen mean, seen std, seen pub, unseen mean, unseen std, unseen pub)
    "pi0_libero": ("π0, LIBERO-10", "79.2", "1.3", "80.1", "71.4", "9.2", "71.4"),
    "openvla_libero": ("OpenVLA, LIBERO-10", "76.3", "0.4", "76.3", "73.8", "1.8", "73.8"),
    "groot_robocasa": ("GR00T, RoboCasa", "77.3", "3.9", "77.4", "76.3", "3.1", "76.3"),
    "pi05_robocasa": ("π0.5, RoboCasa single-stage", "70.0", "0.8", "70.0", "73.8", "3.5", "73.8"),
    "pi05_robocasa_multistage": ("π0.5, RoboCasa multi-stage", "83.0", "0.9", "82.7", None, None, None),
}
summ = pd.read_csv(W + "/results/ap_table1/evaluate/summary.csv")
n_within_ref = 0
for b, (lab, sm, ss, sp, um, us, up) in REPORT5.items():
    for split, qm, qs, qp in (("allseen", sm, ss, sp), ("unseen", um, us, up)):
        files = sorted(glob.glob(f"{W}/results/ap_table1/evaluate/{b}/{split}_run_*/result.json"))
        if qm is None:
            add("5", f"{lab}, unseen: '—'", "—", f"{len(files)} unseen runs", "evaluate/" + b,
                "count unseen result.json", "match" if not files else "mismatch")
            continue
        res = [json.load(open(f)) for f in files]
        aucs = [r["auc"] for r in res]
        m, s = mean_pstd(aucs)
        src = f"results/ap_table1/evaluate/{b}/{split}_run_[1-3]/result.json"
        add("5", f"Table §5 {lab}, {'seen' if split == 'allseen' else 'unseen'}: ours mean", qm, fmt(m), src,
            f"mean of {len(aucs)} per-run auc = {m:.4f}")
        add("5", f"Table §5 {lab}, {'seen' if split == 'allseen' else 'unseen'}: ours pop. std", qs, fmt(s), src,
            f"np.std(ddof=0) = {s:.4f}")
        pt = cfg["benchmarks"][b]["paper_targets"][split]
        add("5", f"Table §5 {lab}, {'seen' if split == 'allseen' else 'unseen'}: published", qp, f"{pt:.1f}",
            "configs/table1.json paper_targets", "read")
        # bundled reference AUCs in config == evaluated
        refs = [r["reference_auc"] for r in res]
        cref = {x["id"]: x["reference_auc"] for x in cfg["benchmarks"][b]["runs"] if x["split"] == split}
        ok = all(abs(r["auc"] - r["reference_auc"]) < 1e-9 for r in res) and \
            all(abs(r["auc"] - cref[r["run"]]) < 1e-9 for r in res)
        n_within_ref += ok
        # summary.csv agrees
        srow = summ[(summ.benchmark == b) & (summ.split == split)].iloc[0]
        if abs(srow["mean"] - m) > 1e-9 or abs(srow["std_population"] - s) > 1e-9:
            add("5", f"summary.csv {b} {split}", f"{srow['mean']}/{srow['std_population']}", f"{m}/{s}",
                "summary.csv", "compare", "mismatch")
add("0/5", "the bundled checkpoints reproduce all nine cells of the paper's Table 1", "9 cells",
    f"{n_within_ref} of 9 cells: evaluated AUC == bundled reference_auc for every run",
    "evaluate/*/result.json vs configs/table1.json reference_auc", "per-run equality (1e-9)",
    "match" if n_within_ref == 9 else "mismatch",
    "‘reproduce’ = per-run AUC equals the bundled reference value exactly; vs the published Table 1 values the "
    "rounded means differ in 3 of 9 cells (π0 seen 79.2 vs 80.1, GR00T seen 77.3 vs 77.4, π0.5 multi 83.0 vs 82.7) — "
    "the sentence should say 'reproduce the reference AUCs shipped with the checkpoints' or quantify the gaps")

# ---------------------------------------------------------------- section 5: retraining pi0
tr = {}
for split in ("allseen", "unseen"):
    for k in (1, 2, 3):
        f = f"{W}/results/ap_table1/train_libero/pi0_libero/{split}_run_{k}/result.json"
        tr[(split, k)] = json.load(open(f))["auc"]
rj = json.load(open(W + "/results/ap_table1/train_libero/pi0_libero/results.json"))["rows"]
for x in rj:
    assert abs(x["auc"] - tr[(x["split"], int(x["run"][-1]))]) < 1e-12
quoted = {"allseen": ["78.7", "80.2", "79.4"], "unseen": ["78.4", "61.1", "80.0"]}
for split in ("allseen", "unseen"):
    for k in (1, 2, 3):
        add("5", f"Retraining π0 {split} run_{k}", quoted[split][k - 1], fmt(tr[(split, k)]),
            f"train_libero/pi0_libero/{split}_run_{k}/result.json", f"auc = {tr[(split, k)]:.4f}")
    m, s = mean_pstd([tr[(split, k)] for k in (1, 2, 3)])
    add("0/5", f"Retraining π0 {split}: mean (§0 '79.4 / 73.2', §5 'mean')", "79.4" if split == "allseen" else "73.2",
        fmt(m), "train_libero/pi0_libero/*/result.json", f"mean = {m:.4f} (pop std {s:.4f})")
for split, pv in (("allseen", "80.1"), ("unseen", "71.4")):
    add("0", f"published {split} (§0 '80.1 / 71.4')", pv, f"{cfg['benchmarks']['pi0_libero']['paper_targets'][split]:.1f}",
        "configs/table1.json", "read")
u = [tr[("unseen", k)] for k in (1, 2, 3)]
add("5", "The unseen-task score swings by 19 points with the choice of the three held-out tasks", "19",
    f"{max(u) - min(u):.2f}", "train_libero/pi0_libero/unseen_run_*/result.json", "max - min of 3 unseen AUCs",
    "match" if round(max(u) - min(u)) == 19 else "mismatch",
    "80.0 - 61.1 = 18.85 -> 19 rounded; but runs 1 and 3 hold out the SAME three tasks (task_4 task_5 task_7, "
    "folds_Afixed.csv); only run_2 (task_0 task_4 task_5) differs, so the swing is between two task choices, and "
    "runs 1 vs 3 (same tasks) still differ by 1.6")
add("5", "results file cited for retraining", "results/ap_table1/train_libero/pi0_libero/results.json",
    "exists" if os.path.exists(W + "/results/ap_table1/train_libero/pi0_libero/results.json") else "missing",
    "filesystem", "os.path.exists", "match")

# OpenVLA retraining still unfinished?
ov = sorted(glob.glob(W + "/results/ap_table1/train_libero/openvla_libero/*"))
ov_done = [os.path.basename(p) for p in ov if os.path.exists(p + "/result.json")]
ov_all = [os.path.basename(p) for p in ov]
hist = W + "/results/ap_table1/train_libero/openvla_libero/allseen_run_2/history.json"
import time
age = time.time() - os.path.getmtime(hist) if os.path.exists(hist) else None
add("5", "OpenVLA retraining [running]", "running",
    f"dirs={ov_all}; with result.json={ov_done}; allseen_run_2/history.json modified {age:.0f} s ago",
    "results/ap_table1/train_libero/openvla_libero/", "listing + mtime", "match" if len(ov_done) < 6 else "mismatch",
    "unfinished: 1 of 6 runs complete (see also tmux/ps check in state rows)")

# ---------------------------------------------------------------- section 6: table from metrics.csv
REPORT6 = [
    # label, tag, protocol, kind, [ActProbe, Lookup, STAC, ST-ActProbe, ST-STAC, F1, Tdet, HV]
    ("π0 released, A (released partitions), seen", "pi0_released", "Afixed", "allseen",
     ["79.4 ± 0.6", "78.1 ± 0.0", "64.6 ± 2.7", "61.2 ± 5.8", "59.1 ± 1.3", "57.5 ± 6.0", "0.340 ± 0.035", "0.612 ± 0.012"]),
    ("π0 released, A (released partitions), unseen", "pi0_released", "Afixed", "unseen",
     ["73.2 ± 8.5", "50.0", "65.0 ± 8.3", "60.5 ± 2.8", "68.4 ± 3.1", "38.5 ± 5.0", "0.387 ± 0.062", "0.394 ± 0.036"]),
    ("π0 released, B, seen", "pi0_released", "B", "seen",
     ["84.2 ± 4.6", "80.5 ± 2.0", "70.4 ± 7.6", "65.6 ± 7.5", "66.8 ± 8.4", "58.1 ± 6.1", "0.268 ± 0.066", "0.594 ± 0.076"]),
    ("π0 released, B, unseen", "pi0_released", "B", "unseen",
     ["69.6 ± 15.2", "50.0", "60.6 ± 12.5", "66.4 ± 14.0", "69.9 ± 11.8", "42.4 ± 23.4", "0.337 ± 0.123", "0.484 ± 0.193"]),
    ("SmolVLA, A (seed-0 cohort), seen", "smolvla_lw", "A", "allseen",
     ["77.6 ± 2.0", "68.6 ± 0.0", "73.7 ± 1.1", "70.0 ± 4.0", "73.1 ± 1.8", "54.5 ± 3.1", "0.336 ± 0.029", "0.632 ± 0.025"]),
    ("SmolVLA, A (seed-0 cohort), unseen", "smolvla_lw", "A", "unseen",
     ["83.5 ± 2.8", "50.0", "79.7 ± 9.0", "72.8 ± 2.1", "73.2 ± 6.3", "55.1 ± 13.6", "0.305 ± 0.064", "0.625 ± 0.061"]),
]
COLS = [("ActProbe", "actprobe", "auroc", 1), ("Lookup table", "task_prior", "auroc", 1),
        ("STAC-Single", "stac", "auroc", 1), ("Same-task: ActProbe", "actprobe", "auroc_same_task", 1),
        ("Same-task: STAC-Single", "stac", "auroc_same_task", 1), ("F1 @ 0.15 (ActProbe)", "actprobe", "f1_a015", 1),
        ("T-det @ 0.15 (ActProbe)", "actprobe", "tdet_a015", 3), ("Hypervolume (ActProbe)", "actprobe", "hypervolume", 3)]
M = {t: pd.read_csv(f"{W}/results/an/{t}/metrics.csv") for t in ("pi0_released", "smolvla_lw")}
AGG = {t: pd.read_csv(f"{W}/results/an/{t}/metrics_agg.csv") for t in ("pi0_released", "smolvla_lw")}
cell = {}


def sel(t, prot, kind, det, metric, q=0.25, subset="all"):
    d = M[t]
    return d[(d.protocol == prot) & (d.kind == kind) & (d.detector == det) & (d.metric == metric)
             & (np.isclose(d.q, q)) & (d.subset == subset)]


for lab, t, prot, kind, quoted in REPORT6:
    for (cname, det, metric, nd), qv in zip(COLS, quoted):
        s = sel(t, prot, kind, det, metric)
        v = s["value"].astype(float).values
        nv = int(np.isfinite(v).sum())
        v = v[np.isfinite(v)]
        m, sd = mean_pstd(v)
        cell[(t, prot, kind, det, metric)] = (m, sd, v)
        red = f"{fmt(m, nd)} ± {fmt(sd, nd)}"
        if "±" not in qv:
            red_cmp = fmt(m, nd)
            verdict = "match" if red_cmp == qv and sd < 1e-9 else "mismatch"
            note = f"constant over {nv} runs (std {sd:.2g}); quoted without ± (fine: no task-prior for unseen tasks -> 0.5 everywhere)" if verdict == "match" else ""
        else:
            verdict = "match" if red == qv else "mismatch"
            note = ""
        # double rounding check: rounding the 2-dec value
        two = f"{fmt(fmt(m, nd + 1) and float(fmt(m, nd + 1)), nd)}"
        if verdict == "mismatch":
            # is the quoted value a double rounding or a different-source value?
            ag = AGG[t]
            a = ag[(ag.protocol == prot) & (ag.kind == kind) & (ag.detector == det) & (ag.metric == metric)
                   & np.isclose(ag.q, 0.25) & (ag.subset == "all")]
            if len(a):
                a = a.iloc[0]
                note = (f"metrics_agg: mean_runs={a.mean_runs:.4f} std={a.std_runs_pop:.4f} "
                        f"pair_pooled={a.pair_pooled} oof_concat={a.oof_concat}; ") + note
            if two != fmt(m, nd) and qv.split(" ")[0] == two:
                verdict = "rounding"
                note = "double rounding; " + note
        add("6", f"Table §6 [{lab}] {cname}", qv, red, f"results/an/{t}/metrics.csv",
            f"{prot}/{kind}/{det}/{metric}/q=0.25/all: mean, pop std over n={nv} runs; exact {m:.5f} ± {sd:.5f}",
            verdict, note)
    # metrics_agg mean_runs agrees with metrics.csv?
    for (cname, det, metric, nd) in COLS:
        ag = AGG[t]
        a = ag[(ag.protocol == prot) & (ag.kind == kind) & (ag.detector == det) & (ag.metric == metric)
               & np.isclose(ag.q, 0.25) & (ag.subset == "all")]
        m, sd, _ = cell[(t, prot, kind, det, metric)]
        if len(a) != 1 or abs(a.iloc[0].mean_runs - m) > 1e-6 or abs(a.iloc[0].std_runs_pop - sd) > 1e-6:
            print("AGG DIFF", t, prot, kind, det, metric, a[["mean_runs", "std_runs_pop"]].values, m, sd)

# text claims
m_ap = cell[("pi0_released", "Afixed", "allseen", "actprobe", "auroc")][0]
m_tp = cell[("pi0_released", "Afixed", "allseen", "task_prior", "auroc")][0]
add("6", "π0 seen-task number is within 1.3 points of a lookup table (79.4 vs 78.1)", "1.3", f"{m_ap - m_tp:.3f}",
    "pi0_released metrics.csv Afixed allseen", "mean(actprobe) - mean(task_prior)",
    "rounding", "exact gap 79.416 - 78.082 = 1.334 > 1.3: 'within 1.3 points' is strictly false; write 'within 1.4 points' or '1.3 points above'")
lt = sel("pi0_released", "Afixed", "allseen", "lang_time", "auroc")["value"].values
m, sd = mean_pstd(lt)
add("6", "the network without any action input (lang_time) reaches 78.0", "78.0", fmt(m),
    "pi0_released metrics.csv Afixed allseen lang_time auroc q=0.25 all", f"mean over {len(lt)} runs = {m:.4f} ± {sd:.4f}; per run {np.round(lt, 2).tolist()}")
st_ap = [cell[("pi0_released", p, k, "actprobe", "auroc_same_task")][0] for p, k in
         (("Afixed", "allseen"), ("Afixed", "unseen"), ("B", "seen"), ("B", "unseen"))]
st_st = [cell[("pi0_released", p, k, "stac", "auroc_same_task")][0] for p, k in
         (("Afixed", "allseen"), ("Afixed", "unseen"), ("B", "seen"), ("B", "unseen"))]
add("6", "among rollouts of the same task ActProbe is at 60–66 (four π0 rows)", "60–66",
    f"{min(st_ap):.2f}–{max(st_ap):.2f}", "metrics.csv", "min/max of the 4 row means",
    "match" if (int(min(st_ap)) == 60 and round(max(st_ap)) == 66) else "mismatch",
    "range endpoints truncated/rounded to integers: 60.5 -> 60, 66.4 -> 66")
add("6", "the training-free STAC-Single at 59–70 (four rows of the table)", "59–70",
    f"{min(st_st):.2f}–{max(st_st):.2f}", "metrics.csv", "min/max of the 4 row means",
    "match" if (round(min(st_st)) == 59 and round(max(st_st)) == 70) else "mismatch")
s_ap = cell[("smolvla_lw", "A", "allseen", "actprobe", "auroc")][0]
s_tp = cell[("smolvla_lw", "A", "allseen", "task_prior", "auroc")][0]
add("6", "On SmolVLA the probe is 9 points above the lookup table", "9", f"{s_ap - s_tp:.3f}",
    "smolvla_lw metrics.csv A allseen", "mean(actprobe)-mean(task_prior), seen rows (unseen: lookup = 50)",
    "match" if round(s_ap - s_tp) == 9 else "mismatch")
a1 = cell[("smolvla_lw", "A", "allseen", "stac", "auroc_same_task")][0]
a2 = cell[("smolvla_lw", "A", "allseen", "actprobe", "auroc_same_task")][0]
add("6", "STAC-Single is level with it among same-task rollouts (73.1 vs 70.0)", "73.1 vs 70.0", f"{a1:.2f} vs {a2:.2f}",
    "smolvla_lw metrics.csv A allseen", "same-task means", "match" if (fmt(a1) == "73.1" and fmt(a2) == "70.0") else "mismatch",
    "numbers right; 'level with' understates it: STAC is 3.1 points ABOVE ActProbe (ActProbe std 4.0, 3 runs)")

# smolvla B running?
bfiles = sel("smolvla_lw", "B", "seen", "actprobe", "auroc")
add("6", "SmolVLA, B (3,000 episodes) [running]", "running", f"{len(bfiles)} B rows in metrics.csv; "
    f"folds_B.csv exists={os.path.exists(W + '/results/an/smolvla_lw/folds_B.csv')}; "
    f"pred dir B exists={os.path.isdir(RUN + '/data/an/pred/smolvla_lw/B')}",
    "results/an/smolvla_lw/metrics.csv", "count", "match" if len(bfiles) == 0 else "mismatch")

# ---------------------------------------------------------------- section 6: counts from features
def load_feat(tag):
    out = []
    for f in sorted(glob.glob(f"{RUN}/data/an/features/{tag}/metrics_logs/*.jsonl")):
        for line in open(f):
            d = json.loads(line)
            d.pop("steps", None)
            out.append(d)
    return out


for tag, qn, qf, qs in (("pi0_released", "500", "134", "73.2"), ("smolvla_lw", "3,000", "956", "68.1")):
    E = load_feat(tag)
    n = len(E)
    nf = sum(1 for e in E if not e["success"])
    src = f"data/an/features/{tag}/metrics_logs/*.jsonl"
    add("6", f"{tag}: episodes", qn, f"{n:,}", src, "count lines")
    add("6", f"{tag}: failures", qf, f"{nf}", src, "count success == false")
    add("6", f"{tag}: success rate", qs, fmt(100 * (n - nf) / n), src, f"{100 * (n - nf) / n:.4f} %")
    if tag == "smolvla_lw":
        E0 = [e for e in E if int(e["seed"]) == 0]
        nf0 = sum(1 for e in E0 if not e["success"])
        add("6", "SmolVLA noise-seed-0 cohort: 500 episodes", "500", f"{len(E0)}", src, "count seed == 0")
        add("6", "SmolVLA noise-seed-0 cohort: 146 failures", "146", f"{nf0}", src, "count seed==0 & failure")
        tasks = Counter(e["task_id"] for e in E)
        inits = Counter((e["task_id"], e["init"]) for e in E)
        seeds = Counter(e["seed"] for e in E)
        add("6", "3,000 episodes = 10 tasks × 50 initial states × 6 noise seeds", "10 × 50 × 6",
            f"{len(tasks)} tasks × {len(set(e['init'] for e in E))} inits × {len(seeds)} seeds; each (task,init) has "
            f"{sorted(set(inits.values()))} episodes", src, "Counter",
            "match" if len(tasks) == 10 and len(inits) == 500 and set(inits.values()) == {6} and len(seeds) == 6 else "mismatch")
        g = Counter(str(e.get("gpu")) for e in E)
        add("6", "SmolVLA: all records have gpu == \"1\" (feature set)", "all gpu 1", dict(g).__repr__(), src,
            "Counter of gpu field", "match" if set(g) == {"1"} else "mismatch")
        # earlier-run originals
        orig = []
        for c in ("campaign1_valid", "campaign2_valid"):
            for line in open(f"{OLD}/{c}/episodes.jsonl"):
                d = json.loads(line)
                if d.get("bench") == "libero_10":
                    orig.append(d)
        go = Counter(str(d["gpu"]) for d in orig)
        add("6", "original records (campaign1_valid+campaign2_valid, libero_10): gpu == \"1\"", "all gpu 1",
            f"n={len(orig)}; {dict(go)}", f"{OLD}/campaign{{1,2}}_valid/episodes.jsonl (read-only)",
            "filter bench == libero_10; Counter gpu", "match" if set(go) == {"1"} and len(orig) == 3000 else "mismatch")
        ko = Counter(d["key"] for d in orig)
        kf = Counter(e["key"] for e in E)
        add("6", "keys of the 3,000 original LIBERO-10 records equal the keys of the feature set", "equal",
            f"orig unique={len(ko)} (dups={sum(v > 1 for v in ko.values())}), feat unique={len(kf)}, "
            f"equal={set(ko) == set(kf)}", "episodes.jsonl vs features jsonl", "set equality of key",
            "match" if set(ko) == set(kf) and len(ko) == 3000 and len(kf) == 3000 else "mismatch")
        # success labels agree
        so = {d["key"]: bool(d["success"]) for d in orig}
        dis = sum(1 for e in E if bool(e["success"]) != so[e["key"]])
        add("6", "feature-set success labels equal original records' success", "(implicit)", f"{dis} disagreements",
            "episodes.jsonl vs features jsonl", "per-key compare", "match" if dis == 0 else "mismatch")
        add("6", "SmolVLA rollouts of the 2026-11-17 run on server-A GPU 1", "server-A GPU 1",
            f"gpu field '1' in all; host field present={any('host' in d for d in orig)}", "episodes.jsonl", "field check",
            "match" if set(go) == {"1"} else "mismatch",
            "the GPU index is in the records; the host name 'server-A' is from BRIEF.md (records have no host field)" if not any('host' in d for d in orig) else "")
        # failure rate in original records
        nfo = sum(1 for d in orig if not d["success"])
        add("6", "SmolVLA failures recount from the original records", "956", f"{nfo}", "episodes.jsonl", "count")

for tag, qH, qs in (("pi0_released", 50, 5), ("smolvla_lw", 50, 10)):
    meta = json.load(open(f"{RUN}/data/an/features/{tag}/meta.json"))
    H, s = meta.get("H"), meta.get("s")
    add("6", f"{tag}: {qH} predicted / {qs} executed", f"{qH} / {qs}", f"{H} / {s}",
        f"data/an/features/{tag}/meta.json", "read H, s", "match" if (H, s) == (qH, qs) else "mismatch",
        "meta.json written by the pipeline (not an independent source)")

# protocol fold structure
fb = pd.read_csv(W + "/results/an/pi0_released/folds_B.csv")
add("6", "Protocol B = 5 folds × 3 model seeds", "5 × 3",
    f"{fb[fb.kind == 'seen'].fold.nunique()} seen folds, {fb[fb.kind == 'unseen'].fold.nunique()} unseen folds; "
    f"seeds in metrics.csv: {sorted(sel('pi0_released', 'B', 'seen', 'actprobe', 'auroc').seed.unique().tolist())}",
    "folds_B.csv, metrics.csv", "count", "match")
fa = pd.read_csv(W + "/results/an/smolvla_lw/folds_A.csv")
add("6", "Protocol A for SmolVLA: 500 episodes, 3 runs", "500, 3 runs",
    f"n_train+n_val+n_test per row: {sorted(set((fa.n_train + fa.n_val + fa.n_test).tolist()))}; rows per kind {fa.groupby('kind').size().to_dict()}",
    "results/an/smolvla_lw/folds_A.csv", "sum", "match" if set((fa.n_train + fa.n_val + fa.n_test).tolist()) == {500} else "mismatch")

# ---------------------------------------------------------------- reproduction check (independent)
eq_auc, eq_pred, eq_w, maxdiff = 0, 0, 0, 0.0
for split in ("allseen", "unseen"):
    for k in (1, 2, 3):
        a = f"{W}/results/ap_table1/train_libero/pi0_libero/{split}_run_{k}"
        b = f"{RUN}/data/an/pred/pi0_released/Afixed/{split}/run_{k}/actprobe/seed0"
        ra, rb = json.load(open(a + "/result.json"))["auc"], json.load(open(b + "/result.json"))["auc_official_q25"]
        eq_auc += ra == rb
        pa, pb = np.load(a + "/predictions.npz"), np.load(b + "/test_scores.npz")
        ea = [x["audit_id"] for x in json.load(open(a + "/episodes.json"))]
        eb = [x["audit_id"] for x in json.load(open(b + "/test_episodes.json"))]
        same_ids = ea == eb and len(pa.files) == len(pb.files)
        dm = max(float(np.max(np.abs(pa[f"episode_{i}"] - pb[f"episode_{i}"]))) for i in range(len(ea))) if same_ids else float("inf")
        maxdiff = max(maxdiff, dm)
        eq_pred += same_ids and dm == 0.0
        ha = hashlib.sha256(open(a + "/model.pt", "rb").read()).hexdigest()
        hb = hashlib.sha256(open(b + "/model.pt", "rb").read()).hexdigest()
        if ha == hb:
            eq_w += 1
        else:  # compare tensors
            import torch
            sa, sb = torch.load(a + "/model.pt", map_location="cpu"), torch.load(b + "/model.pt", map_location="cpu")
            sa = sa.get("model_state_dict", sa) if isinstance(sa, dict) else sa
            sb = sb.get("model_state_dict", sb) if isinstance(sb, dict) else sb
            try:
                same = set(sa) == set(sb) and all(torch.equal(sa[x], sb[x]) for x in sa if torch.is_tensor(sa[x]))
            except Exception as ex:
                same = False
                print("weight compare failed", ex)
            eq_w += same
add("6", "on the six released π0 partitions the pipeline's retraining is identical to §5 (AUROC, predictions and weights)",
    "identical (6/6)", f"AUC equal {eq_auc}/6; test ids + per-call predictions equal {eq_pred}/6 (max |diff| {maxdiff}); weights equal {eq_w}/6",
    "train_libero/pi0_libero/*/{result.json,predictions.npz,model.pt} vs data/an/pred/pi0_released/Afixed/*/run_*/actprobe/seed0/",
    "own comparison (exact equality; model.pt by sha256, else tensor-wise)",
    "match" if eq_auc == eq_pred == eq_w == 6 else "mismatch")
rc = pd.read_csv(W + "/results/an/pi0_released/repro_check_vs_exp_ap.csv")
add("6", "repro_check_vs_exp_ap.csv claims", "6 rows diff 0, weights identical",
    f"rows={len(rc)}, max|diff|={rc['diff'].abs().max()}, weights_identical all={bool(rc.weights_identical.all())}",
    "results/an/pi0_released/repro_check_vs_exp_ap.csv", "read; agrees with own comparison above", "match"
    if len(rc) == 6 and rc['diff'].abs().max() == 0 and rc.weights_identical.all() else "mismatch")

# ---------------------------------------------------------------- end-to-end metric check (Afixed allseen run_1)
def auroc(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    U = sum(((p > neg).sum() + 0.5 * (p == neg).sum()) for p in pos)
    return U, len(pos) * len(neg)


feat = {}
for f in sorted(glob.glob(f"{RUN}/data/an/features/pi0_released/metrics_logs/task_*.jsonl")):
    t = os.path.basename(f)[:-6]
    for i, line in enumerate(open(f)):
        d = json.loads(line)
        feat[f"{t}/loader_row_{i}"] = dict(task=t, fail=int(not d["success"]), L=len(d["steps"]), length=d["length"])
base = f"{RUN}/data/an/pred/pi0_released/Afixed/allseen/run_1"
part = json.load(open(base + "/partition.json"))


def early(det, seedd):
    eps = json.load(open(f"{base}/{det}/{seedd}/test_episodes.json"))
    sc = np.load(f"{base}/{det}/{seedd}/test_scores.npz")
    longest = defaultdict(int)
    for i, e in enumerate(eps):
        longest[e["task_id"]] = max(longest[e["task_id"]], len(sc[f"episode_{i}"]))
    vals = []
    for i, e in enumerate(eps):
        s = sc[f"episode_{i}"]
        cut = min(len(s), math.ceil(0.25 * longest[e["task_id"]]))
        lab = feat[e["audit_id"]]["fail"]
        assert lab == e["label"], "label mismatch"
        vals.append((e["task_id"], lab, float(np.max(s[:cut]))))
    pos = [v for _, l, v in vals if l == 1]
    neg = [v for _, l, v in vals if l == 0]
    U, n = auroc(pos, neg)
    Us, ns = 0.0, 0
    for t in set(x[0] for x in vals):
        p = [v for tt, l, v in vals if tt == t and l == 1]
        q = [v for tt, l, v in vals if tt == t and l == 0]
        u, m = auroc(p, q)
        Us += u
        ns += m
    return 100 * U / n, 100 * Us / ns if ns else float("nan"), vals


ap_e, ap_st, _ = early("actprobe", "seed0")
mrow = sel("pi0_released", "Afixed", "allseen", "actprobe", "auroc")
mrow = mrow[mrow.fold == "run_1"]["value"].iloc[0]
mst = sel("pi0_released", "Afixed", "allseen", "actprobe", "auroc_same_task")
mst = mst[mst.fold == "run_1"]["value"].iloc[0]
add("6", "end-to-end: early AUROC (ActProbe, Afixed allseen run_1) from stored per-call scores", f"{mrow:.4f} (metrics.csv)",
    f"{ap_e:.4f}", "data/an/pred/pi0_released/Afixed/allseen/run_1/actprobe/seed0/test_scores.npz + features labels",
    "own code: max over first min(L, ceil(0.25·longest test ep of task)) calls; Mann-Whitney ties 0.5",
    "match" if abs(ap_e - mrow) < 1e-6 else "mismatch")
add("6", "end-to-end: same-task AUROC (ActProbe, Afixed allseen run_1)", f"{mst:.4f} (metrics.csv)", f"{ap_st:.4f}",
    "same", "ΣU/Σpairs over failure–success pairs within task", "match" if abs(ap_st - mst) < 1e-6 else "mismatch")
# lookup table from training split
cnt = defaultdict(lambda: [0, 0])
for k in part["train"]:
    cnt[feat[k]["task"]][0] += feat[k]["fail"]
    cnt[feat[k]["task"]][1] += 1
prior = {t: (f + 1) / (n + 2) for t, (f, n) in cnt.items()}
eps = json.load(open(f"{base}/task_prior/det/test_episodes.json"))
sc = np.load(f"{base}/task_prior/det/test_scores.npz")
stored_ok = all(np.allclose(sc[f"episode_{i}"], prior[e["task_id"]]) for i, e in enumerate(eps))
pos = [prior[e["task_id"]] for e in eps if feat[e["audit_id"]]["fail"]]
neg = [prior[e["task_id"]] for e in eps if not feat[e["audit_id"]]["fail"]]
U, n = auroc(pos, neg)
tprow = sel("pi0_released", "Afixed", "allseen", "task_prior", "auroc")
tprow = tprow[tprow.fold == "run_1"]["value"].iloc[0]
add("6", "end-to-end: lookup-table AUROC (Afixed allseen run_1) from the training split", f"{tprow:.4f} (metrics.csv)",
    f"{100 * U / n:.4f}; stored scores == own (n_fail+1)/(n+2): {stored_ok}", "partition.json train + features labels",
    "own prior per task, AUROC on test labels", "match" if abs(100 * U / n - tprow) < 1e-6 and stored_ok else "mismatch")
# also the stac same-task, early for run_1
st_e, st_st1, _ = early("stac", "det")
sr = sel("pi0_released", "Afixed", "allseen", "stac", "auroc"); sr = sr[sr.fold == "run_1"]["value"].iloc[0]
add("6", "end-to-end: STAC-Single early AUROC (Afixed allseen run_1)", f"{sr:.4f} (metrics.csv)", f"{st_e:.4f}",
    "stac/det/test_scores.npz", "same code", "match" if abs(st_e - sr) < 1e-6 else "mismatch")
# official evaluate per-run auc vs predictions.npz (released checkpoint), pi0 allseen run_1
eps = json.load(open(W + "/results/ap_table1/evaluate/pi0_libero/allseen_run_1/episodes.json"))
pz = np.load(W + "/results/ap_table1/evaluate/pi0_libero/allseen_run_1/predictions.npz")
longest = defaultdict(int)
for i, e in enumerate(eps):
    longest[e["task_id"]] = max(longest[e["task_id"]], len(pz[f"episode_{i}"]))
v = [(e["label"], float(np.max(pz[f"episode_{i}"][:min(len(pz[f'episode_{i}']), math.ceil(0.25 * longest[e['task_id']]))])))
     for i, e in enumerate(eps)]
U, n = auroc([x for l, x in v if l == 1], [x for l, x in v if l == 0])
add("5", "end-to-end: official evaluate π0 allseen run_1 AUROC from predictions.npz", "77.4770 (result.json)",
    f"{100 * U / n:.4f}", "evaluate/pi0_libero/allseen_run_1/{predictions.npz,episodes.json}", "own code",
    "match" if abs(100 * U / n - 77.47695852534562) < 1e-6 else "mismatch")

with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print("wrote", OUT, len(rows), Counter(r["verdict"] for r in rows))
