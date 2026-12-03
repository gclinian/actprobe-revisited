"""Round-2 audit, fork F2: trained-detector metrics of REPORT.md §2.2, §2.3(c)(d), §2.4(d), §2.6.
Primary sources: results/an/<tag>/metrics.csv (per run, U and n_pairs), timeliness.csv, window scores / per-call test
scores under $RUN/data/an/pred/<tag>/, features. Own AUROC code (Mann-Whitney, ties 0.5). Writes
scripts/audit_r02_f2_rows.csv."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv, glob, gzip, json, math, os
from collections import defaultdict
import numpy as np
import pandas as pd

RUN = _WM_RUN
W = RUN + "/worktrees/worldmodel"
AN = W + "/results/an"
OUT = W + "/scripts/audit_r02_f2_rows.csv"
rows = []


def r(x, nd=1):
    q = 10 ** nd
    v = math.floor(abs(x) * q + 0.5) / q
    return f"{'-' if x < 0 and v != 0 else ''}{v:.{nd}f}"


def sg(x, nd=1):
    s = r(x, nd)
    return s if s.startswith("-") else "+" + s


def add(loc, qt, claimed, src, red, status=None, note=""):
    if status is None:
        status = "match" if str(claimed) == str(red) else "wrong"
    rows.append(dict(id=f"F2-{len(rows) + 1:03d}", location=loc, quoted_text=qt, claimed_value=claimed, source=src,
                     rederived_value=red, status=status, note=note))
    if status != "match":
        print(f"[{status}] {loc} | {qt[:70]} | claimed {claimed} | got {red} | {note[:150]}")


M = {}


def met(tag):
    if tag not in M:
        M[tag] = pd.read_csv(f"{AN}/{tag}/metrics.csv")
    return M[tag]


def sel(tag, prot, kind, det, metric, q=0.25):
    d = met(tag)
    return d[(d.protocol == prot) & (d.kind == kind) & (d.detector == det) & (d.metric == metric) & np.isclose(d.q, q) & (d.subset == "all")]


def pp(tag, prot, kind, det, metric="auroc"):
    s = sel(tag, prot, kind, det, metric)
    return 100.0 * s.U.sum() / s.n_pairs.sum()


def ms(tag, prot, kind, det, metric):
    v = sel(tag, prot, kind, det, metric).value.astype(float).values
    v = v[np.isfinite(v)]
    return float(v.mean()), float(v.std(ddof=0)), len(v)


# ------------------------------------------------------------------ features: counts
def feats(tag):
    out = {}
    for f in sorted(glob.glob(f"{RUN}/data/an/features/{tag}/metrics_logs/task_*.jsonl")):
        t = os.path.basename(f)[:-6]
        for i, line in enumerate(open(f)):
            d = json.loads(line)
            out[f"{t}/loader_row_{i}"] = dict(task=t, fail=int(not d["success"]), L=len(d["steps"]))
    return out


F = {t: feats(t) for t in ("pi0_released", "smolvla_lw", "smS_env7", "lwL_env7")}
for t, (qe, qf, qs) in {"pi0_released": ("500", "134", "73.2"), "smolvla_lw": ("3,000", "956", "68.1")}.items():
    n = len(F[t]); nf = sum(v["fail"] for v in F[t].values())
    add("§2.2 table B", f"{t} Episodes / failures", f"{qe} / {qf}", f"data/an/features/{t}", f"{n:,} / {nf}")
    add("§2.2 table B", f"{t} Success", qs + " %", f"data/an/features/{t}", r(100 * (n - nf) / n) + " %")
for t, qf in {"pi0_released": "134", "smolvla_lw": "956", "smS_env7": "152", "lwL_env7": "50"}.items():
    add("§2.3(c)", f"{t} Failures", qf, f"data/an/features/{t}", str(sum(v["fail"] for v in F[t].values())))
# SmolVLA A cohort = seed 0
d0 = [json.loads(l) for f in glob.glob(f"{RUN}/data/an/features/smolvla_lw/metrics_logs/*.jsonl") for l in open(f)]
add("§2.2 table A", "SmolVLA (earlier run, noise seed 0) Failures", "146", "features smolvla_lw seed==0",
    str(sum(1 for e in d0 if int(e["seed"]) == 0 and not e["success"])))

# ------------------------------------------------------------------ §2.2 table B (pair-pooled) and table A
SRC = "results/an/<tag>/metrics.csv (ΣU/Σpairs over 15 runs)"
B22 = {"pi0_released": ["84.1", "80.4", "70.3", "+3.7 [+0.2, +7.2]", "65.1", "66.1", "58.1 ± 6.1", "0.268 ± 0.066"],
       "smolvla_lw": ["83.0", "75.7", "75.4", "+7.3 [+4.5, +10.1]", "69.4", "68.8", "60.3 ± 5.8", "0.295 ± 0.038"]}
BOOT = {}


def boot(tag, prot, kind, a, b, metric="auroc"):
    d = pd.read_csv(f"{AN}/{tag}/bootstrap.csv")
    x = d[(d.protocol == prot) & (d.kind == kind) & (d.detector == f"{a} - {b}") & (d.metric == metric) & (d.subset == "all") & np.isclose(d.q, 0.25)].iloc[0]
    return x.point, x.init_lo, x.init_hi


for t, q in B22.items():
    ap, tp, st = pp(t, "B", "seen", "actprobe"), pp(t, "B", "seen", "task_prior"), pp(t, "B", "seen", "stac")
    mr = ms(t, "B", "seen", "actprobe", "auroc")
    add("§2.2 table B", f"{t} ActProbe", q[0], SRC, r(ap), note=f"pair-pooled {ap:.3f}; mean over runs {mr[0]:.3f} ± {mr[1]:.3f} (n={mr[2]})")
    add("§2.2 table B", f"{t} Per-task lookup table", q[1], SRC, r(tp))
    add("§2.2 table B", f"{t} STAC-Single", q[2], SRC, r(st))
    p, lo, hi = boot(t, "B", "seen", "actprobe", "task_prior")
    add("§2.2 table B", f"{t} ActProbe − lookup [95 %]", q[3], f"metrics.csv + results/an/{t}/bootstrap.csv [init]",
        f"{sg(ap - tp)} [{sg(lo)}, {sg(hi)}]", note=f"point {ap - tp:.4f} (bootstrap.csv point {p:.4f})")
    add("§2.2 table B", f"{t} Same-task ActProbe", q[4], SRC, r(pp(t, "B", "seen", "actprobe", "auroc_same_task")))
    add("§2.2 table B", f"{t} Same-task STAC-Single", q[5], SRC, r(pp(t, "B", "seen", "stac", "auroc_same_task")))
    f1 = ms(t, "B", "seen", "actprobe", "f1_a015"); td = ms(t, "B", "seen", "actprobe", "tdet_a015")
    add("§2.2 table B", f"{t} F1 at α = 0.15", q[6], "metrics.csv mean ± pop std over runs", f"{r(f1[0])} ± {r(f1[1])}")
    add("§2.2 table B", f"{t} First alarm (normalised)", q[7], "metrics.csv mean ± pop std over runs", f"{r(td[0], 3)} ± {r(td[1], 3)}")
add("§2.2 table B header / §2.2 text", "pooled AUROCs of protocol B (aggregation not stated in REPORT.md)", "84.1 (π0)",
    "results/an/pi0_released/metrics.csv, metrics_agg.csv",
    f"pair-pooled {pp('pi0_released', 'B', 'seen', 'actprobe'):.3f}; mean of 15 runs {ms('pi0_released', 'B', 'seen', 'actprobe', 'auroc')[0]:.3f}",
    "imprecise",
    "The pooled AUROC cells are ΣU/Σpairs over the 15 runs (pairs within a run), while F1 / first-alarm cells are mean ± std over runs; "
    "round 1 reported the same cell as 84.2 ± 4.6 (mean over runs). Add to the §2.2 / §2.3(c) captions: 'AUROCs: pairs pooled over the 15 "
    "cross-validation runs (pairs within a run); F1 and first alarm: mean ± std over runs'.")

A22 = {"pi0_released": ["79.3 ± 0.6", "78.1", "62.7 ± 4.6", "57.6 ± 3.2", "58.2 ± 5.3", "0.322 ± 0.025"],
       "smolvla_lw": ["77.6 ± 2.0", "68.6", "70.0 ± 4.0", "73.1 ± 1.8", "54.5 ± 3.1", "0.336 ± 0.029"]}
for t, q in A22.items():
    a = ms(t, "A", "allseen", "actprobe", "auroc"); l = ms(t, "A", "allseen", "task_prior", "auroc")
    s1 = ms(t, "A", "allseen", "actprobe", "auroc_same_task"); s2 = ms(t, "A", "allseen", "stac", "auroc_same_task")
    f1 = ms(t, "A", "allseen", "actprobe", "f1_a015"); td = ms(t, "A", "allseen", "actprobe", "tdet_a015")
    src = "metrics.csv protocol A allseen, mean ± pop std over 3 runs"
    add("§2.2 table A", f"{t} ActProbe", q[0], src, f"{r(a[0])} ± {r(a[1])}", note=f"pair-pooled {pp(t, 'A', 'allseen', 'actprobe'):.3f}")
    add("§2.2 table A", f"{t} lookup", q[1], src, r(l[0]) if l[1] < 1e-9 else f"{r(l[0])} ± {r(l[1])}")
    add("§2.2 table A", f"{t} Same-task ActProbe", q[2], src, f"{r(s1[0])} ± {r(s1[1])}")
    add("§2.2 table A", f"{t} Same-task STAC", q[3], src, f"{r(s2[0])} ± {r(s2[1])}")
    add("§2.2 table A", f"{t} F1", q[4], src, f"{r(f1[0])} ± {r(f1[1])}")
    add("§2.2 table A", f"{t} First alarm", q[5], src, f"{r(td[0], 3)} ± {r(td[1], 3)}")
add("§2.2 table A caption", "'The paper's protocol (protocol A ... official splits ...)' for π0", "A",
    "metrics.csv protocols A vs Afixed", f"A = {ms('pi0_released', 'A', 'allseen', 'actprobe', 'auroc')[0]:.2f}; Afixed (released partitions) = {ms('pi0_released', 'Afixed', 'allseen', 'actprobe', 'auroc')[0]:.2f}",
    "imprecise", "The π0 row uses protocol A (the pipeline's own seeded 50-per-task splits, 79.3), not the released partitions "
    "(Afixed, 79.4 ± 0.6 — the value in rounds/01 and §2.1). Say 'official split recipe' or use the Afixed row; §2.1 quotes 79.4 for the same thing.")

# bullets
p0 = pp("pi0_released", "B", "seen", "actprobe") - pp("pi0_released", "B", "seen", "task_prior")
p1 = pp("smolvla_lw", "B", "seen", "actprobe") - pp("smolvla_lw", "B", "seen", "task_prior")
add("§2.2 bullet 1", "A table ... reaches 80.4 on π0 and 75.7 on SmolVLA; ActProbe adds 3.7 and 7.3 points", "80.4 / 75.7; 3.7 / 7.3", SRC,
    f"{r(pp('pi0_released', 'B', 'seen', 'task_prior'))} / {r(pp('smolvla_lw', 'B', 'seen', 'task_prior'))}; {r(p0)} / {r(p1)}")
p, lo, hi = boot("pi0_released", "A", "allseen", "actprobe", "task_prior")
add("§2.2 bullet 1", "Under the paper's own protocol the difference on π0 is +1.3 [−1.1, +3.6]", "+1.3 [−1.1, +3.6]",
    "results/an/pi0_released/bootstrap.csv (A allseen, init)", f"{sg(p)} [{sg(lo)}, {sg(hi)}]".replace("-", "−"),
    status="match" if f"{sg(p)} [{sg(lo)}, {sg(hi)}]" == "+1.3 [-1.1, +3.6]" else "wrong",
    note="results/an/window_check.md gives [-0.9, +3.5] for the same quantity (different resampling); bootstrap.csv is the cited one")
a, b = pp("pi0_released", "B", "seen", "actprobe", "auroc_same_task"), pp("smolvla_lw", "B", "seen", "actprobe", "auroc_same_task")
add("§2.2 bullet 2", "ActProbe separates failures from successes at 65–69", "65–69", SRC, f"{a:.2f}–{b:.2f}",
    status="match" if (r(a, 0), r(b, 0)) == ("65", "69") else "wrong")
for t, q in (("pi0_released", "−1.0 [−9.6, +8.0]"), ("smolvla_lw", "+0.6 [−2.6, +3.5]")):
    p, lo, hi = boot(t, "B", "seen", "actprobe", "stac", "auroc_same_task")
    got = f"{sg(p)} [{sg(lo)}, {sg(hi)}]".replace("-", "−")
    add("§2.2 bullet 2", f"{t} same-task ActProbe − STAC", q, f"results/an/{t}/bootstrap.csv", got)
for t, q in (("pi0_released", ("69.3", "61.1", "65.1")), ("smolvla_lw", ("74.5", "71.2", "69.9"))):
    add("§2.2 bullet 3", f"{t} unseen ActProbe / same-task / STAC same-task", " / ".join(q), SRC,
        " / ".join([r(pp(t, "B", "unseen", "actprobe")), r(pp(t, "B", "unseen", "actprobe", "auroc_same_task")), r(pp(t, "B", "unseen", "stac", "auroc_same_task"))]))
    add("§2.2 bullet 3", f"{t} unseen lookup table at 50 by construction", "50", SRC, r(pp(t, "B", "unseen", "task_prior")) .replace(".0", "") if True else "")

# ------------------------------------------------------------------ §2.3(c)
C = {"pi0_released": ["84.1", "80.4", "+3.7 [+0.2, +7.2]", None, "65.1", "66.1", "−1.0 [−9.6, +8.0]", "58.1 ± 6.1", "0.268"],
     "smolvla_lw": ["83.0", "75.7", "+7.3 [+4.5, +10.1]", None, "69.4", "68.8", "+0.6 [−2.6, +3.5]", "60.3 ± 5.8", "0.295"],
     "smS_env7": ["81.9", "73.8", "+8.0 [+3.9, +12.0]", None, "72.9", "72.0", "+0.9 [−6.1, +7.5]", "60.5 ± 11.4", "0.287"],
     "lwL_env7": ["82.8", "70.5", "+12.2 [+5.2, +19.5]", None, "68.1", "36.4", "+31.7 [+14.0, +49.5]", "41.0 ± 11.7", "0.226"]}
LF = {"pi0_released": "+3.0 [−0.5, +6.5]", "smolvla_lw": "+7.3 [+4.5, +10.1]", "smS_env7": "+7.4 [+3.2, +11.5]", "lwL_env7": "+4.9 [−2.5, +12.3]"}
for t, q in C.items():
    ap, tp = pp(t, "B", "seen", "actprobe"), pp(t, "B", "seen", "task_prior")
    add("§2.3(c)", f"{t} ActProbe", q[0], SRC, r(ap))
    add("§2.3(c)", f"{t} Lookup", q[1], SRC, r(tp))
    p, lo, hi = boot(t, "B", "seen", "actprobe", "task_prior")
    add("§2.3(c)", f"{t} ActProbe − lookup, paper's window [95 %]", q[2], f"bootstrap.csv {t}", f"{sg(ap - tp)} [{sg(lo)}, {sg(hi)}]".replace("-", "−"))
    add("§2.3(c)", f"{t} Same-task ActProbe", q[4], SRC, r(pp(t, "B", "seen", "actprobe", "auroc_same_task")))
    add("§2.3(c)", f"{t} Same-task STAC", q[5], SRC, r(pp(t, "B", "seen", "stac", "auroc_same_task")))
    p, lo, hi = boot(t, "B", "seen", "actprobe", "stac", "auroc_same_task")
    add("§2.3(c)", f"{t} Same-task difference [95 %]", q[6], f"bootstrap.csv {t}", f"{sg(p)} [{sg(lo)}, {sg(hi)}]".replace("-", "−"))
    f1 = ms(t, "B", "seen", "actprobe", "f1_a015"); td = ms(t, "B", "seen", "actprobe", "tdet_a015")
    add("§2.3(c)", f"{t} F1 at α = 0.15", q[7], "metrics.csv mean ± pop std", f"{r(f1[0])} ± {r(f1[1])}")
    add("§2.3(c)", f"{t} First alarm (normalised)", q[8], "metrics.csv mean", r(td[0], 3))
    # label-free difference from per-tag window_check.csv
    wc = pd.read_csv(f"{AN}/{t}/window_check.csv")
    x = wc[(wc.protocol == "B") & (wc.kind == "seen") & (wc.window == "train")].iloc[0]
    add("§2.3(c)", f"{t} ActProbe − lookup, label-free window [95 %]", LF[t], f"results/an/{t}/window_check.csv (train window)",
        f"{sg(x.actprobe_minus_lookup)} [{sg(x.actprobe_minus_lookup_lo)}, {sg(x.actprobe_minus_lookup_hi)}]".replace("-", "−"),
        note="from the pipeline's window file; Light-WAM recomputed independently below")

# protocol-A paragraph
PA = {"pi0_released": ("79.3 ± 0.6", "78.1", "62.7 ± 4.6", "58.2", "0.322"), "smolvla_lw": ("77.6 ± 2.0", "68.6", "70.0 ± 4.0", "54.5", "0.336"),
      "smS_env7": ("81.4 ± 1.5", "70.6", "73.6 ± 1.9", "63.7", "0.285"), "lwL_env7": ("76.5 ± 2.2", "67.2", "75.2 ± 5.1", "45.6", "0.217")}
for t, q in PA.items():
    a = ms(t, "A", "allseen", "actprobe", "auroc"); l = ms(t, "A", "allseen", "task_prior", "auroc")
    s = ms(t, "A", "allseen", "actprobe", "auroc_same_task"); f1 = ms(t, "A", "allseen", "actprobe", "f1_a015"); td = ms(t, "A", "allseen", "actprobe", "tdet_a015")
    src = "metrics.csv protocol A allseen (3 runs)"
    add("§2.3(c) protocol-A paragraph", f"{t} ActProbe", q[0], src, f"{r(a[0])} ± {r(a[1])}")
    add("§2.3(c) protocol-A paragraph", f"{t} lookup", q[1], src, r(l[0]), note=f"std {l[1]:.3g}")
    add("§2.3(c) protocol-A paragraph", f"{t} same-task", q[2], src, f"{r(s[0])} ± {r(s[1])}")
    add("§2.3(c) protocol-A paragraph", f"{t} F1", q[3], src, r(f1[0]))
    add("§2.3(c) protocol-A paragraph", f"{t} first alarm", q[4], src, r(td[0], 3))

# ------------------------------------------------------------------ §2.3(d) from per-run timeliness.csv
TL = {"pi0_released": ("52.0", "35.1", "13.1", "94.0", "69.2"), "smolvla_lw": ("77.9", "17.3", "15.7", "84.9", "23.2"),
      "smS_env7": ("67.8", "13.8", "15.4", "81.4", "27.2"), "lwL_env7": ("65.3", "32.0", "14.7", "86.0", "35.1")}
for t, q in TL.items():
    d = pd.read_csv(f"{AN}/{t}/timeliness.csv")
    d = d[(d.protocol == "B") & (d.kind == "seen") & (d.task == "ALL")] if "task" in d else d
    def pooled(det, col_share, col_fa):
        x = d[d.detector == det]
        nf = x.n_fail_medsucc.sum() if "n_fail_medsucc" in x else x.n_fail.sum()
        share = (x[col_share] * x.n_fail_medsucc).sum() / x.n_fail_medsucc.sum()
        fa = (x[col_fa] * x.n_succ).sum() / x.n_succ.sum()
        return 100 * share, 100 * fa, len(x)
    s15, fa15, n = pooled("actprobe", "full_share_fail_before_medsucc", "full_false_alarm_rate_any")
    c15, _, _ = pooled("clock", "full_share_fail_before_medsucc", "full_false_alarm_rate_any")
    so, fao, _ = pooled("actprobe", "share_fail_before_medsucc", "false_alarm_rate_any")
    src = f"results/an/{t}/timeliness.csv (B seen, task ALL, {n} runs pooled by counts)"
    add("§2.3(d)", f"{t} ActProbe failures alarmed before median success length (15 % full-episode threshold)", q[0] + " %", src, r(s15) + " %")
    add("§2.3(d)", f"{t} Timer", q[1] + " %", src, r(c15) + " %")
    add("§2.3(d)", f"{t} False alarms realised", q[2] + " %", src, r(fa15) + " %")
    add("§2.3(d) paragraph", f"{t} official threshold: failures alarmed before median success length", q[3] + " %", src, r(so) + " %")
    add("§2.3(d) paragraph", f"{t} official threshold: successes with an alarm at some point", q[4] + " %", src, r(fao) + " %")

# ------------------------------------------------------------------ §2.4(d)
D = {"pi0_released": ["84.1 / 65.1", "75.7 / 58.3", "84.7 / 61.2", "83.4 / 61.0", "82.6 / 50.0"],
     "smolvla_lw": ["83.0 / 69.4", "80.9 / 68.8", "82.6 / 66.7", "79.5 / 65.3", "74.6 / 50.0"],
     "smS_env7": ["81.9 / 72.9", "77.8 / 71.5", "82.0 / 70.5", "75.9 / 64.4", "71.7 / 50.0"],
     "lwL_env7": ["82.8 / 68.1", "82.9 / 75.4", "79.4 / 64.6", "85.4 / 67.9", "81.4 / 51.1"]}
for t, q in D.items():
    for det, qv, lab in zip(("actprobe", "feat_time", "tce_only", "acm_only", "lang_time"), q,
                            ("Full", "Without the instruction", "Consistency error only", "Magnitude only", "Instruction and clock only")):
        got = f"{r(pp(t, 'B', 'seen', det))} / {r(pp(t, 'B', 'seen', det, 'auroc_same_task'))}"
        add("§2.4(d)", f"{t} {lab}", qv, SRC + f" detector {det}", got)
add("§2.4(d) prose", "instruction and query index reaches 82.6 and 81.4", "82.6 / 81.4", SRC,
    f"{r(pp('pi0_released', 'B', 'seen', 'lang_time'))} / {r(pp('lwL_env7', 'B', 'seen', 'lang_time'))}")
a, b = pp("lwL_env7", "B", "seen", "tce_only", "auroc_same_task"), pp("lwL_env7", "B", "seen", "acm_only", "auroc_same_task")
add("§2.4(d) prose", "Light-WAM: each signal alone gives 65–68", "65–68", SRC, f"{a:.2f} (TCE only) – {b:.2f} (ACM only)",
    status="match" if (r(a, 0), r(b, 0)) == ("65", "68") else "wrong", note="64.6 rounds to 65")

# ------------------------------------------------------------------ own AUROC recomputation from window scores
def auc(pos, neg):
    pos = np.asarray(pos, float); neg = np.asarray(neg, float)
    if len(pos) == 0 or len(neg) == 0:
        return 0.0, 0
    U = (pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()
    return float(U), len(pos) * len(neg)


def own_from_ws(tag, det, field="v_q025", kind="seen"):
    ws = pd.read_csv(f"{RUN}/data/an/pred/{tag}/window_scores_B.csv.gz")
    ws = ws[(ws.kind == kind) & (ws.detector == det)]
    U = P = Us = Ps = 0.0
    for (fold, seed), g in ws.groupby(["fold", "seed"]):
        v = g[field].values.astype(float)
        if det not in ("stac", "task_prior", "clock", "tce_runmax", "acm_runmean"):
            v = np.round(v / 1e-6) * 1e-6  # README: learned-probe window scores snapped at 1e-6
        lab = g.label.values
        u, p = auc(v[lab == 1], v[lab == 0]); U += u; P += p
        for t, gt in g.assign(v=v).groupby("task_id"):
            u, p = auc(gt.v[gt.label == 1], gt.v[gt.label == 0]); Us += u; Ps += p
    return 100 * U / P, 100 * Us / Ps if Ps else float("nan"), ws.groupby(["fold", "seed"]).ngroups


OWN = {"lwL_env7": [("actprobe", "auroc", "82.8"), ("task_prior", "auroc", "70.5"), ("actprobe", "same", "68.1"), ("stac", "same", "36.4")],
       "smS_env7": [("actprobe", "auroc", "81.9"), ("task_prior", "auroc", "73.8"), ("actprobe", "same", "72.9"), ("stac", "same", "72.0")]}
for t, items in OWN.items():
    cache = {}
    for det, m, q in items:
        if det not in cache:
            cache[det] = own_from_ws(t, det)
        a, s, nr = cache[det]
        val = a if m == "auroc" else s
        add("§2.3(c) own recomputation", f"{t} protocol B seen {det} {'pooled' if m == 'auroc' else 'same-task'}", q,
            f"data/an/pred/{t}/window_scores_B.csv.gz (v_q025), own Mann-Whitney, pairs pooled within runs over {nr} runs",
            r(val), note=f"exact {val:.4f}")

# ------------------------------------------------------------------ Light-WAM label-free window: own recomputation + bootstrap
def lf_lightwam(tag="lwL_env7", nboot=2000, seed=0):
    base = f"{RUN}/data/an/pred/{tag}/B/seen"
    feat = F[tag]
    runs = []  # list of dict(det -> arrays) per run
    for fold in sorted(os.listdir(base)):
        part = json.load(open(f"{base}/{fold}/partition.json"))
        longest_train = defaultdict(int)
        for k in part["train"]:
            longest_train[feat[k]["task"]] = max(longest_train[feat[k]["task"]], feat[k]["L"])
        for det, sd in (("actprobe", [f"seed{i}" for i in range(3)]), ("task_prior", ["det"])):
            for s in sd:
                d = f"{base}/{fold}/{det}/{s}"
                eps = json.load(open(d + "/test_episodes.json")); sc = np.load(d + "/test_scores.npz")
                rec = []
                for i, e in enumerate(eps):
                    x = sc[f"episode_{i}"]
                    cut = min(len(x), math.ceil(0.25 * longest_train[e["task_id"]]))
                    v = float(np.max(x[:cut]))
                    if det == "actprobe":
                        v = round(v / 1e-6) * 1e-6
                    rec.append((e["task_id"], e["audit_id"].split("/")[0] + "|" + e["audit_id"], e["label"], v))
                runs.append(dict(fold=fold, det=det, seed=s, rec=rec))
    # groups: (task, init) — get init from features? use window_scores group column
    ws = pd.read_csv(f"{RUN}/data/an/pred/{tag}/window_scores_B.csv.gz", usecols=["kind", "audit_id", "group"])
    grp = dict(zip(ws[ws.kind == "seen"].audit_id, ws[ws.kind == "seen"].group))

    def pooled(det, w=None):
        U = P = 0.0
        for rr in runs:
            if rr["det"] != det:
                continue
            ids = [x[1].split("|", 1)[1] for x in rr["rec"]]
            lab = np.array([x[2] for x in rr["rec"]]); v = np.array([x[3] for x in rr["rec"]])
            ww = np.ones(len(ids)) if w is None else np.array([w.get(grp[i], 0) for i in ids], float)
            pos, neg = lab == 1, lab == 0
            gt = (v[pos][:, None] > v[neg][None, :]) + 0.5 * (v[pos][:, None] == v[neg][None, :])
            wm = ww[pos][:, None] * ww[neg][None, :]
            U += (gt * wm).sum(); P += wm.sum()
        return 100 * U / P
    a, l = pooled("actprobe"), pooled("task_prior")
    # bootstrap: (task, init) groups resampled within task
    groups = sorted(set(grp.values()))
    bytask = defaultdict(list)
    for g in groups:
        bytask[g.split("|")[0]].append(g)
    rng = np.random.default_rng(seed)
    diffs = []
    for _ in range(nboot):
        w = defaultdict(int)
        for t, gs in bytask.items():
            for j in rng.integers(0, len(gs), len(gs)):
                w[gs[j]] += 1
        diffs.append(pooled("actprobe", w) - pooled("task_prior", w))
    return a, l, np.percentile(diffs, [2.5, 97.5])


import time
t0 = time.time()
a, l, ci = lf_lightwam(nboot=1000)
add("§2.3(c) / §2.6 own recomputation", "Light-WAM label-free window ActProbe 75.4", "75.4",
    "data/an/pred/lwL_env7/B/seen/*/actprobe/seed*/test_scores.npz; window = ceil(0.25 × longest TRAINING episode of the task) from partition.json + feature lengths",
    r(a), note=f"exact {a:.4f}")
add("§2.3(c) / §2.6 own recomputation", "Light-WAM label-free lookup 70.5", "70.5", "task_prior/det/test_scores.npz", r(l), note=f"exact {l:.4f}")
add("§2.3(c) own recomputation", "Light-WAM label-free ActProbe − lookup +4.9 [−2.5, +12.3]", "+4.9 [−2.5, +12.3]",
    "own group bootstrap, 1,000 draws, (task, init) groups resampled within task, pairs pooled within runs",
    f"{sg(a - l)} [{sg(ci[0])}, {sg(ci[1])}]".replace("-", "−"),
    status="match" if sg(a - l) == "+4.9" and abs(ci[0] + 2.5) < 0.6 and abs(ci[1] - 12.3) < 0.6 else "wrong",
    note=f"point exact {a - l:.4f}; own interval with 1,000 draws (seed 0) {ci[0]:.2f}, {ci[1]:.2f} vs pipeline 2,000 draws -2.48, 12.28 — agreement within Monte-Carlo error counts as match ({time.time() - t0:.0f} s)")

# ------------------------------------------------------------------ §2.6
for t, rows6 in {"lwL_env7": {"official": ("82.8", "70.5", "57.8", "77.8"), "train": ("75.4", "70.5", "39.6", "56.9")},
                 "pi0_released": {"official": ("84.1", "80.4", "70.3", "68.6"), "train": ("83.4", "80.4", "67.7", "60.7")}}.items():
    wc = pd.read_csv(f"{AN}/{t}/window_check.csv")
    for win, q in rows6.items():
        x = wc[(wc.protocol == "B") & (wc.kind == "seen") & (wc.window == win)].iloc[0]
        got = (r(x.actprobe_pooled), r(x.task_prior_pooled), r(x.stac_pooled), r(x.clock_pooled))
        for lab, qq, gg in zip(("ActProbe", "Lookup", "STAC", "Pure timer"), q, got):
            add("§2.6 table", f"{t} {win} window {lab}", qq, f"results/an/{t}/window_check.csv", gg)
    if t == "lwL_env7":
        # cross-check official-window cells against metrics.csv pair-pooled
        add("§2.6 table", "lwL_env7 paper's window STAC / timer from metrics.csv", "57.8 / 77.8", SRC,
            f"{r(pp(t, 'B', 'seen', 'stac'))} / {r(pp(t, 'B', 'seen', 'clock'))}")
wc = pd.read_csv(f"{AN}/smolvla_lw/window_check.csv")
o = wc[(wc.protocol == "B") & (wc.kind == "seen") & (wc.window == "official")].iloc[0]
tr = wc[(wc.protocol == "B") & (wc.kind == "seen") & (wc.window == "train")].iloc[0]
add("§2.6 table", "SmolVLA (earlier run) either window: 83.0 / 75.7 / 75.4 / 75.2 / 53.7 / 50.0", "83.0 | 75.7 | 75.4 / 75.2 | 53.7 / 50.0",
    "results/an/smolvla_lw/window_check.csv",
    f"{r(o.actprobe_pooled)} (train {r(tr.actprobe_pooled)}) | {r(o.task_prior_pooled)} | {r(o.stac_pooled)} / {r(tr.stac_pooled)} | {r(o.clock_pooled)} / {r(tr.clock_pooled)}",
    status="match" if (r(o.actprobe_pooled), r(tr.actprobe_pooled), r(o.stac_pooled), r(tr.stac_pooled), r(o.clock_pooled), r(tr.clock_pooled)) == ("83.0", "83.0", "75.4", "75.2", "53.7", "50.0") else "wrong")
wa = pd.read_csv(f"{AN}/pi0_released/window_check.csv")
x = wa[(wa.protocol == "A") & (wa.kind == "allseen")]
add("§2.6 prose", "small for the paper's own π0 setting (protocol A: 79.3 with either window)", "79.3 / 79.3",
    "results/an/pi0_released/window_check.csv", " / ".join(f"{w}: {r(v)}" for w, v in zip(x.window, x.actprobe_pooled)),
    status="match" if all(r(v) == "79.3" for v in x[x.window.isin(['official', 'train'])].actprobe_pooled) else "wrong")
add("§2.6 prose", "Light-WAM: a timer alone scores 77.8, above the lookup table", "77.8 > 70.5", SRC,
    f"{r(pp('lwL_env7', 'B', 'seen', 'clock'))} > {r(pp('lwL_env7', 'B', 'seen', 'task_prior'))}")
# 18 queries against 7.9 on average
wf = pd.read_csv(f"{AN}/lwL_env7/window_check_folds.csv"); wf = wf[wf.protocol == "B"]
with_f = wf[wf.n_fail_test > 0].cut_official; without = wf[wf.n_fail_test == 0].cut_official
# own: windows from test sets, features lengths
feat = F["lwL_env7"]; own_with, own_without = [], []
for fold in sorted(os.listdir(f"{RUN}/data/an/pred/lwL_env7/B/seen")):
    part = json.load(open(f"{RUN}/data/an/pred/lwL_env7/B/seen/{fold}/partition.json"))
    bt = defaultdict(list)
    for k in part["test"]:
        bt[feat[k]["task"]].append(feat[k])
    for t, es in bt.items():
        c = math.ceil(0.25 * max(e["L"] for e in es))
        (own_with if any(e["fail"] for e in es) else own_without).append(c)
add("§2.6 prose", "task's window is longer whenever the test set contains a failure (Light-WAM: 18 queries against 7.9 on average)", "18 vs 7.9",
    "results/an/lwL_env7/window_check_folds.csv + own from partition.json/feature lengths",
    f"with test failure: {sorted(set(own_with))} (n={len(own_with)}); without: mean {np.mean(own_without):.2f} (n={len(own_without)}); all task-folds mean {np.mean(own_with + own_without):.2f}; file: {sorted(set(with_f))} / {without.mean():.2f}",
    status="match" if set(own_with) == {18} and r(np.mean(own_without)) == "7.9" else "imprecise",
    note="'7.9 on average' = mean over the (fold, task) test sets WITHOUT a failure; say so")

# ------------------------------------------------------------------ arm-S / Light-WAM bullets
s_ap, s_tp = pp("smS_env7", "B", "seen", "actprobe"), pp("smS_env7", "B", "seen", "task_prior")
add("§2.3 'What the complete arms show'", "arm S: trained ActProbe is about 8 points above the lookup table", "about 8", SRC, f"{s_ap - s_tp:.2f}",
    status="match" if round(s_ap - s_tp) == 8 else "wrong")
add("§2.3 'What the complete arms show'", "arm S: level with STAC among same-task (72.9 against 72.0)", "72.9 / 72.0", SRC,
    f"{r(pp('smS_env7', 'B', 'seen', 'actprobe', 'auroc_same_task'))} / {r(pp('smS_env7', 'B', 'seen', 'stac', 'auroc_same_task'))}")
vals = {t: pp(t, "B", "seen", "actprobe", "auroc_same_task") for t in ("pi0_released", "smolvla_lw", "smS_env7")}
add("§2.3 'What the complete arms show'", "Light-WAM same-task 68.1; VLAs 65–73", "68.1; 65–73", SRC,
    f"{r(pp('lwL_env7', 'B', 'seen', 'actprobe', 'auroc_same_task'))}; VLAs {min(vals.values()):.2f}–{max(vals.values()):.2f}",
    status="match" if r(min(vals.values()), 0) == "65" and r(max(vals.values()), 0) == "73" else "wrong")
add("§2.3 'What the complete arms show'", "lead +12.2 with the paper's window but +4.9 [−2.5, +12.3] label-free", "+12.2 / +4.9", "rows above",
    f"{sg(pp('lwL_env7', 'B', 'seen', 'actprobe') - pp('lwL_env7', 'B', 'seen', 'task_prior'))} / {sg(a - l)}")
f1 = ms("lwL_env7", "B", "seen", "actprobe", "f1_a015")
add("§2.3 'What the complete arms show'", "F1 is lower (41) because only one episode in ten fails", "41; 1 in 10", "metrics.csv; features",
    f"{r(f1[0], 0)}; {sum(v['fail'] for v in F['lwL_env7'].values())}/500 fail", note="'because' is the author's reading (F1 depends on base rate); not tested",
    status="match")
add("§2.3 'What the complete arms show'", "Light-WAM retrained: far better than STAC-Single among same-task", "68.1 vs 36.4", SRC,
    f"{r(pp('lwL_env7', 'B', 'seen', 'actprobe', 'auroc_same_task'))} vs {r(pp('lwL_env7', 'B', 'seen', 'stac', 'auroc_same_task'))}")

# ------------------------------------------------------------------ source consistency notes
wcm = pd.read_csv(f"{AN}/window_check.csv")
x = wcm[(wcm.tag == "smS_env7") & (wcm.protocol == "B") & (wcm.kind == "seen") & (wcm.window == "official")]
if len(x):
    add("§2.6 source", "results/an/window_check.md (cited in §2.6) — arm S rows", "(not quoted)", "results/an/window_check.csv (20:44) vs smS_env7/metrics.csv (21:12)",
        f"window_check.csv smS_env7 B seen ActProbe {x.iloc[0].actprobe_pooled:.1f}, lookup {x.iloc[0].task_prior_pooled:.1f} vs current {s_ap:.1f} / {s_tp:.1f}",
        "imprecise", "the combined window_check.{csv,md} cited in §2.6 still holds the stale arm-S protocol-B rows (86.4 / 76.1, from the B run "
        "superseded at 21:07); the report does not quote them, but the cited file should be regenerated before it is linked")

with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
from collections import Counter
print(len(rows), Counter(x["status"] for x in rows))
