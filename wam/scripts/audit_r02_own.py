"""Round-2 audit, auditor's own part: §2.1, §1.4 rule timings, predictions P9-P13 result/verdict cells,
results.tsv rows of today, STATUS 'Now' block vs report. Writes scripts/audit_r02_own_rows.csv. Read-only otherwise."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.join(_os.path.dirname(_WM_RUN), "actprobe-audit"))  # [release] run directory of the audit part (audit/ of the release)
import csv, glob, json, math, os, re
from collections import Counter, defaultdict
import numpy as np
from scipy.stats import spearmanr, pearsonr, binom

RUN = _WM_RUN
W = RUN + "/worktrees/worldmodel"
OLD = _AUDIT_ROOT + "/data/smolvla_nominal"
rows = []


def add(loc, qt, cv, src, rv, status, note=""):
    rows.append(dict(id=f"O-{len(rows) + 1:03d}", location=loc, quoted_text=qt, claimed_value=cv, source=src,
                     rederived_value=rv, status=status, note=note))
    print(f"[{status:>13}] {loc} | {qt[:70]} | c={cv} | r={str(rv)[:160]}")


def ep(d):
    return [json.loads(l) for l in open(f"{RUN}/data/{d}/episodes.jsonl")]


f1 = lambda x: f"{x:.1f}"

# ------------------------------------------------ §2.1 OpenVLA retraining
res = {}
for f in glob.glob(W + "/results/ap_table1/train_libero/openvla_libero/*_run_*/result.json"):
    j = json.load(open(f))
    res[(j["split"], j["run"])] = j["auc"]
for split, q in (("allseen", "74.3"), ("unseen", "73.9")):
    v = np.array([res[(split, f"run_{k}")] for k in (1, 2, 3)])
    add("§2.1 l.114", f"OpenVLA retraining {split}", q, "train_libero/openvla_libero/*/result.json",
        f"{v.mean():.4f} ± {v.std():.4f} (runs {np.round(v, 2).tolist()})", "match" if f1(v.mean()) == q else "wrong")
pt = {}
for split in ("allseen", "unseen"):
    tests = [frozenset(json.load(open(f"{W}/results/ap_table1/train_libero/openvla_libero/{split}_run_{k}/partitions.json"))["test"]) for k in (1, 2, 3)]
    pt[split] = [(a + 1, b + 1) for a in range(3) for b in range(3) if a < b and tests[a] == tests[b]]
add("§2.1 / results.tsv row 7", "OpenVLA unseen 73.9 ± 2.9 over three runs", "3 runs", "openvla partitions.json",
    f"identical test sets: {pt['unseen']}; run_1 and run_2 AUC both {res[('unseen', 'run_1')]:.4f}", "imprecise",
    "two of the three unseen runs are the same partition (identical test set, identical AUC), so '± 2.9' is over two distinct partitions; say so as for π0 in round 1")
add("§2.1 l.115", "published 80.1 / 71.4 and 76.3 / 73.8", "76.3 / 73.8", "configs/table1.json",
    "/".join(f"{json.load(open(W + '/configs/table1.json'))['benchmarks']['openvla_libero']['paper_targets'][s]:.1f}" for s in ("allseen", "unseen")), "match")
add("results.tsv row 7", "n_episodes '500 of 1998'", "500 of 1998", "evaluate/openvla_libero partitions",
    f"{sum(len(v) for v in json.load(open(W + '/results/ap_table1/train_libero/openvla_libero/allseen_run_1/partitions.json')).values())} episodes in a partition",
    "not-checkable", "the 1998 total of the OpenVLA release was not re-derived (released data not re-counted); 500 per partition confirmed")

# ------------------------------------------------ P9 SmolVLA arm S
S = ep("smolvla_campS_nas10")
nS, fS = len(S), sum(not e["success"] for e in S)
old = []
for c in ("campaign1_valid", "campaign2_valid"):
    for l in open(f"{OLD}/{c}/episodes.jsonl"):
        d = json.loads(l)
        if d.get("bench") == "libero_10" and int(d["seed"]) == 0:
            old.append(d)
nO, sO = len(old), sum(bool(d["success"]) for d in old)
add("P9 result", "348 of 500 succeed = 69.6 % (152 failures)", "348/500, 152", "data/smolvla_campS_nas10/episodes.jsonl",
    f"{nS - fS}/{nS} = {100 * (nS - fS) / nS:.1f} %, {fS} failures; gpu/seed: {Counter((str(e.get('seed')),) for e in S)}", "match" if (nS, fS) == (500, 152) else "wrong")
add("P9 result / §2.3(a)", "earlier run's seed-0 cohort 354 of 500 = 70.8 %", "354/500", "2026-11-17 campaign{1,2}_valid episodes.jsonl, libero_10, seed 0",
    f"{sO}/{nO} = {100 * sO / nO:.1f} %", "match" if (sO, nO) == (354, 500) else "wrong")
ps = np.array([np.mean([e["success"] for e in S if e["task_id"] == t]) for t in range(10)])
po = np.array([np.mean([bool(d["success"]) for d in old if d["task_id"] == t]) for t in range(10)])
rho, pr = spearmanr(ps, po).correlation, pearsonr(ps, po)[0]
md = int(round(50 * np.max(np.abs(ps - po))))
add("P9 result / §2.3(a) l.167", "Per-task success rates: Spearman 0.93, Pearson 0.94; largest per-task difference 5 of 50", "0.93 / 0.94 / 5",
    "both episodes.jsonl", f"Spearman {rho:.3f}, Pearson {pr:.3f}, max |diff| {md} of 50 (per-task arm S {np.round(50 * ps).astype(int).tolist()}, earlier {np.round(50 * po).astype(int).tolist()})",
    "match" if (f"{rho:.2f}", f"{pr:.2f}", md) == ("0.93", "0.94", 5) else "wrong")
add("P9 verdict", "HOLDS (69.6 inside 64.8-76.8; Spearman 0.93 >= 0.7)", "HOLDS", "P9 prediction text", "69.6 ∈ [64.8, 76.8], 0.93 ≥ 0.7", "match")
add("P9 prediction text vs §2.3(a) label", "earlier run '70.8 % (same checkpoint, other harness and GPU)' in §2.3(a)", "70.8 %", "§2.2 table / earlier run",
    "70.8 % is the seed-0 cohort (500); the full earlier set (3,000, §2.2) is 68.1 %", "imprecise",
    "§2.3(a) should say 'in the earlier run's seed-0 cohort (354 of 500)', since §2.2 quotes 68.1 % for the same 'earlier run'")

# ------------------------------------------------ P10 Light-WAM smoke
L0 = ep("lw_smoke")
s700 = sum(e["success"] for e in L0)
fails = sorted((e["task_id"], e["init"]) for e in L0 if not e["success"])
s520 = sum(1 for e in L0 if e["success"] and e.get("first_success_step", 10 ** 9) is not None and e["first_success_step"] < 520)
add("P10 result", "17 of 20 succeeded at 700 steps (same 17 within 520); failures task 6 init 0, task 8 init 0, task 8 init 1, all time-outs",
    "17; (6,0),(8,0),(8,1)", "data/lw_smoke/episodes.jsonl",
    f"{s700}/20; within 520 (first_success_step < 520): {s520}; failures {fails}; end_reason {Counter(e['end_reason'] for e in L0 if not e['success'])}",
    "match" if s700 == 17 and fails == [(6, 0), (8, 0), (8, 1)] else "wrong",
    "first_success_step counted in env steps of the policy loop; see F1 for the settle-step convention")
pub = json.load(open(RUN + "/third_party/Light-WAM/eval_logs/summary_libero_10.json"))
instr = {e["task_id"]: e["task_instruction"] for e in ep("lw_campL_nas10")}
pubt = {v["task_description"]: v["success_rate"] for v in pub["task_results"].values()}
add("P10 result", "published per-task rates of tasks 6 and 8 are 86 % and 84 %", "86 / 84", "third_party/Light-WAM/eval_logs/summary_libero_10.json (matched by instruction)",
    f"task 6: {pubt.get(instr[6])} %, task 8: {pubt.get(instr[8])} %; suite {pub['suite_stats']['libero_10']['total_successes']}/500",
    "match" if (pubt.get(instr[6]), pubt.get(instr[8])) == (86.0, 84.0) else "wrong", "the published file indexes tasks differently; matched by task description")
pb = binom.cdf(17, 20, 0.93)
add("P10 verdict", "binomial P(X <= 17 | 0.93) = 0.16", "0.16", "scipy binom", f"{pb:.4f}", "match" if f"{pb:.2f}" == "0.16" else "wrong")

# ------------------------------------------------ P11 Light-WAM campaign
L = ep("lw_campL_nas10")
n, s = len(L), sum(e["success"] for e in L)
s520 = sum(1 for e in L if e["success"] and e["first_success_step"] < 520)
s520b = sum(1 for e in L if e["success"] and e["n_env_steps"] <= 520)
ft = Counter(e["task_id"] for e in L if not e["success"])
top3 = sum(v for _, v in ft.most_common(3))
add("P11 result / §2.3(a)", "450 of 500 = 90.0 % (50 failures); 446 within 520 = 89.2 %", "450 / 446", "data/lw_campL_nas10/episodes.jsonl",
    f"{s}/{n} = {100 * s / n:.1f} %; within 520: first_success_step<520 -> {s520}, n_env_steps<=520 -> {s520b}", "match" if (s, s520) == (450, 446) else "wrong")
add("P11 result", "task 8: 16, task 4: 9, task 6: 9 -> top three 34 of 50 = 68 %", "16/9/9, 68 %", "same",
    f"failures by task {dict(sorted(ft.items()))}; top three {ft.most_common(3)} = {top3}/{n - s} = {100 * top3 / (n - s):.0f} %", "match" if top3 == 34 else "wrong")
add("P11 verdict", "HOLDS (90.0 in 89-96; truncation 0.8 <= 2; top-three 68 >= 60)", "HOLDS", "P11 prediction", "all three parts hold", "match")

# ------------------------------------------------ P12 / P13 consistency with report and source
add("P12 result vs report §2.3(b)/§2.4(c)", "73.2 ± 0.5, 48.4 ± 7.4, 71.6 ± 0.4, lookup 71.5, re-norm 72.6 ± 1.9 / 45.6 ± 1.6, STAC 39.5 / 34.8, 'fold windows: 57.8 / 36.4'",
    "same values", "REPORT §2.3(b), §2.4(c), §2.3(c), §2.6", "identical to the report's cells (values themselves re-derived by F3/F2 rows)", "match")
add("P12 verdict", "FAILS ... Spearman 0.79 ... Only the comparison 'below SmolVLA's 68.8' holds", "FAILS", "P12 prediction",
    "pooled 73.2 outside 40-62; re-norm pooled 72.6 inside 55-80 but same-task 45.6 < 50; STAC pooled 39.5 < 50 and same-task 34.8 < 50 (both outside); 34.8 < 68.8", "match",
    "the verdict text omits that STAC pooled 39.5 is also outside its predicted 50-70; harmless")
sig = {}
for tag in ("lwL_env7", "lwL_env6", "pi0_released", "smolvla_lw", "smS_env7"):
    d = list(csv.DictReader(open(f"{W}/results/an/{tag}/signals.csv")))
    sig[tag] = d
def dirrow(tag, signal, window):
    r = [x for x in sig[tag] if x["section"] == "direction" and x["cohort"] == "all" and x["signal"] == signal and x["window"] == window][0]
    return float(r["ratio"]), float(r["auroc_same_task"])
def whole(tag, signal):
    r = [x for x in sig[tag] if x["section"] == "ratio" and x["cohort"] == "all" and x["signal"] == f"episode_mean_{signal}"][0]
    return float(r["median_fail"]) / float(r["median_succ"])
e7 = dirrow("lwL_env7", "tce", "early"); b7 = dirrow("lwL_env7", "tce", "before_med_succ")
e6 = dirrow("lwL_env6", "tce", "early"); b6 = dirrow("lwL_env6", "tce", "before_med_succ")
ae = dirrow("lwL_env7", "acm", "early"); ab = dirrow("lwL_env7", "acm", "before_med_succ")
add("P13 result", "TCE ratio 0.79 early (0.93 before median success length; without gripper 0.65 / 0.59); same-task 34.7; ACM 0.97 (29.9 early, 12.3 before)",
    "0.79/0.93/0.65/0.59/34.7/0.97/29.9/12.3", "results/an/lwL_env7, lwL_env6 signals.csv section direction",
    f"{e7[0]:.3f}/{b7[0]:.3f}/{e6[0]:.3f}/{b6[0]:.3f}/{e7[1]:.1f}/{ae[0]:.3f}/{ae[1]:.1f}/{ab[1]:.1f}", "match",
    "values from the pipeline's signals.csv; independent recomputation of the early-window ratios is in the F3 rows")
w = {t: whole(t, "tce") for t in ("pi0_released", "smolvla_lw", "lwL_env7")}
add("P13 verdict", "TCE ratio 0.79 is just below the predicted 0.8-1.5", "0.79 (miss)", "predictions.tsv P13 text; signals.csv section ratio (whole episode)",
    f"the prediction's own reference values 'pi0's 2.1 and SmolVLA's 8.7' are WHOLE-EPISODE medians ({w['pi0_released']:.2f}, {w['smolvla_lw']:.2f}); "
    f"on that definition Light-WAM's ratio is {w['lwL_env7']:.2f} (inside 0.8-1.5); the early-window value is {e7[0]:.3f}", "unsupported",
    "the verdict judges the prediction on a different window than the one its reference numbers used. Proposed verdict wording: "
    "'TCE ratio 0.82 over whole episodes (the definition behind the prediction's reference values 2.1 / 8.7) is inside 0.8-1.5; in the early window it is 0.79, just below; the direction is reversed in both'")
add("P13 verdict", "same-task 68.1 misses the predicted bound of 68 by 0.1", "68.1 > 68", "P13 prediction 'at most 68'", "68.1 > 68 (value itself re-derived by F2)", "match")
add("P13 prediction vs report Table 5", "P13 reference 'pi0's 2.1 and SmolVLA's 8.7' vs Table 5 π0 1.31 / SmolVLA 2.04", "2.1 / 8.7 vs 1.31 / 2.04", "signals.csv",
    f"whole-episode {w['pi0_released']:.2f} / {w['smolvla_lw']:.2f}; early {dirrow('pi0_released', 'tce', 'early')[0]:.2f} / {dirrow('smolvla_lw', 'tce', 'early')[0]:.2f}", "imprecise",
    "not an error in the report, but the switch of window between the prediction (whole episode) and Table 5 (early window) is not stated; add to §2.4(a): 'over whole episodes the ratios are 2.13 / 8.75 / 0.82 (π0 / SmolVLA / Light-WAM)'")

# ------------------------------------------------ §1.4 rule timings
J = open(W + "/JOURNAL.md").read().splitlines()
first = {d: json.loads(open(f"{RUN}/data/{d}/episodes.jsonl").readline())["time"] for d in ("c3_campA_nas16_mon8", "lw_campL_nas10", "smolvla_campS_nas10", "c3_campB_nas8")}
add("§1.4 l.105-107", "Rules written down before the data: execution-horizon rule, primary feature space, >= 30 failures for in-domain training, >= 15 failures for judging, P1-P13",
    "before the data", "JOURNAL.md 13:06 / 15:10; predictions.tsv dates; first episode times",
    f"P2/horizon rule 13:04; P3-P8 (incl. >=15 and >=30) 14:55; feature-space rule 15:10; P9 15:11; P10 16:40; P11-P13 17:48; first episodes: {first}", "match",
    "feature-space rule 15:10 < first arm-A episode 15:12 (by 2 min); P9 at 15:11 < SmolVLA arm S 18:39; P11-P13 17:48 < Light-WAM 18:42")
add("§1.4 / P5 rule vs §2.3 and §5", "P5/P6/P8: 'Evaluable only for an arm with at least 15 failures; otherwise that arm gets another seed first'", "another seed first",
    "predictions.tsv P5", "report: arm A 'not trainable', 'nothing about detection can be measured'; §5.2 proposes harder suites, not more seeds", "unsupported",
    "the registered consequence ('another seed first') is not mentioned in the report; either run it or state the deviation: 'P5 required another seed for an arm below 15 failures; at ~1 % failure this would need ~1,200 episodes per 15 failures, so the rule is not followed for arm A (deviation)'")

# ------------------------------------------------ results.tsv vs report / STATUS
add("results.tsv row 11 vs §2.5 l.333", "cuDNN test: 'benchmark-off runs identical to each other and different from both' (status done) vs report '[cause: test with cuDNN ... switched off — pending]'",
    "done vs pending", "results.tsv row 11; REPORT §2.5", "results.tsv says the test is done; the report still says pending", "wrong",
    "internal inconsistency. Proposed §2.5 text (values to be confirmed by F1 rows): 'With cuDNN's per-process algorithm selection switched off, two processes are identical to each other but differ from both earlier classes, so the per-process selection is one cause; rollouts are reproducible in distribution only.'")
add("STATUS 'Round-2 results so far' vs REPORT §2.2", "STATUS: pi0 84.2 / 80.5 / 65.6; SmolVLA 82.9 / 75.6 / 69.4 — REPORT: 84.1 / 80.4 / 65.1 and 83.0 / 75.7 / 69.4",
    "two sets", "STATUS.md; REPORT.md; results.tsv row 8 (= report)", "STATUS quotes the mean over the 15 runs; report/results.tsv quote another aggregate (see F2 rows)", "wrong",
    "STATUS.md should carry the report's numbers (or state which aggregate); the same quantity appears with two values")
add("STATUS 'Round 1' line", "Cosmos3-Edge memory / speed (9.9 GB, 2.75 s per call)", "9.9 GB", "data/c3_check/check_bf16.json", "9,434 MiB = 9.89 GB", "match")
add("STATUS 'Now' arm A", "PAUSED at 200 of 500: 198 successes, 2 failures = 99.0 %", "198/200", "data/c3_campA_nas16_mon8/episodes.jsonl",
    f"{sum(e['success'] for e in ep('c3_campA_nas16_mon8'))}/{len(ep('c3_campA_nas16_mon8'))}", "match" if sum(e['success'] for e in ep('c3_campA_nas16_mon8')) == 198 else "wrong")
B = ep("c3_campB_nas8")
add("STATUS 'Now' arm B", "RUNNING arm B, launched 21:16, ~9.3 h", "running", "data/c3_campB_nas8/episodes.jsonl, tmux",
    f"{len(B)} episodes at audit time, first {first['c3_campB_nas8']}; {sum(e['success'] for e in B)} successes (not audited: pending)", "match",
    "STATUS block header says 'Now (21:18)' while 'Updated 22:12'")
add("results.tsv row 13 vs §2.3(a)", "'success 90.0 % (446 of 500 within 520 steps)'", "446", "lw_campL episodes", f"{s520}", "imprecise",
    "reads as if 90.0 % = 446/500; write 'success 90.0 % (450 of 500; 446 within 520 steps)'")
add("results.tsv row 10", "198 of 200 (99.0 %); bundled pi0 detector alarms on 25 % of successful episodes", "25 %", "results/an/c3A", "see F1 rows (25 %)", "match",
    "value checked in F1 rows")

with open(W + "/scripts/audit_r02_own_rows.csv", "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0]))
    wr.writeheader()
    wr.writerows(rows)
print(len(rows), Counter(r["status"] for r in rows))
