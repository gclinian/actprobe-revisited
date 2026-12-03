"""[exp-Audit7b] Re-check (part C) of the lines changed by commit 856b3ab against c6f17d8. Values are re-derived from
RESULT.json, the auditor's own bootstrap files (scratch/audit7b/l2_boot*.json), the rebuilt result files under results/
(and results_before_gpu0_rerun/ for 'old' values), the audit CSVs, and git. Appends part-C rows to
results/audit/round-07b.csv (idempotent: earlier part-C rows are replaced) and prints them."""
import csv
import json
import subprocess
from collections import Counter
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
R = json.load(open(RUN / "results/method_own/eval/RESULT.json"))
P, F = R["panel"], R["frontier"]
B1 = json.load(open(RUN / "scratch/audit7b/l2_boot.json"))
B2 = json.load(open(RUN / "scratch/audit7b/l2_boot2.json"))
SCR = {r["variant"]: r for r in csv.DictReader(open(RUN / "results/method_own/screen.tsv"), delimiter="\t")}
m4 = lambda r, p="seen": P[r][p]["all"]["mean4"]  # noqa: E731
ROWS = []


def fmt(x, dp=1, sign=True):
    return (f"{x:+.{dp}f}" if sign else f"{x:.{dp}f}").replace("-", "−")


def chk(pairs):
    """pairs: (printed, value, dp, sign) -> (all equal?, derived string)."""
    ok, der = True, []
    for t, v, dp, sg in pairs:
        s = fmt(v, dp, sg)
        der.append(s)
        ok &= (s == t.replace("-", "−"))
    return ok, " | ".join(der)


def add(doc, line, quoted, pairs=None, status=None, derived="", src="", note=""):
    if pairs:
        ok, d = chk(pairs)
        derived = d + ((" ; " + derived) if derived else "")
        if status is None:
            status = "match" if ok else "wrong"
    ROWS.append(dict(document=doc, location=f"L{line} (856b3ab)", quoted=quoted, source_file=src, source_locator="",
                     rederived=derived, match=status, note=note, level="", part="C"))


D7, DR, DA, DM = "rounds/07/REPORT.md", "REPORT.md", "paper/A/draft.md", "paper/M/draft.md"
RJ = "results/method_own/eval/RESULT.json"
# ---------------- rounds/07
add(D7, "698-700", "4,000 valid episodes in five seen and five unseen folds of 800 + 2,000 LIBERO-10 replicates (6,000 read, every record GPU 1); locked 1,440 in the test folds and 720 among the replicates, 2,160 in all — read for the first time",
    status="match", src="folds/all40; lock.json; valid records",
    derived="4,000 c1 test-fold episodes (10 x 800); 2,000 c2; 6,000 gpu '1'; lock 1,440 c1 + 720 c2 = 2,160",
    note="'read for the first time' still not re-derived (no access log audited); resolves A7b-004 / A7b-006")
mm = m4("all_gbt")
add(D7, "709-712", "not resolved above ActProbe's seed ensemble (+2.0 [−0.2, +4.4]; +2.7 [+0.4, +4.9] against the seed mean); ours +0.5 and +0.2 as point estimates, intervals including zero",
    [("+2.0", mm["d_actprobe_run25"], 1, True), ("−0.2", mm["d_actprobe_run25_task_ci"][0], 1, True), ("+4.4", mm["d_actprobe_run25_task_ci"][1], 1, True),
     ("+2.7", mm["d_actprobe_seedmean_run25"], 1, True), ("+0.4", mm["d_actprobe_seedmean_run25_task_ci"][0], 1, True),
     ("+4.9", mm["d_actprobe_seedmean_run25_task_ci"][1], 1, True), ("+0.5", mm["d_stac_single_run25"], 1, True),
     ("+0.2", m4("all_stack")["d_stac_single_run25"], 1, True)], src=RJ, note="resolves A7b-009 / A7b-088")
add(D7, 719, "ActProbe (ens): 83.9 without a prior (83.8 with its own); frontier unseen 49.9 (single seeds 39.9 / 54.3 / 44.1)",
    [("83.9", m4("actprobe")["paper"], 1, False), ("83.8", m4("actprobe")["paper_prior"], 1, False),
     ("49.9", F["unseen"]["all"]["actprobe"]["mean4"]["level"], 1, False)] +
    [(t, F["unseen"]["all"][f"actprobe_seed{k}"]["mean4"]["level"], 1, False) for k, t in enumerate(("39.9", "54.3", "44.1"))], src=RJ)
add(D7, 735, "pooled: all_gbt with prior − ActProbe with its own prior +1.6 [+0.3, +3.0] [+0.3, +2.8]",
    [("+1.6", mm["d_actprobe_paper_prior"], 1, True), ("+0.3", mm["d_actprobe_paper_prior_scene_ci"][0], 1, True),
     ("+3.0", mm["d_actprobe_paper_prior_scene_ci"][1], 1, True), ("+0.3", mm["d_actprobe_paper_prior_task_ci"][0], 1, True),
     ("+2.8", mm["d_actprobe_paper_prior_task_ci"][1], 1, True)], src=RJ + " panel/all_gbt/seen/all/mean4/d_actprobe_paper_prior")
# (a) the eight intervals
IV = [("all_gbt − ActProbe (ens)", B1["run25 all_gbt - actprobe(ens) seen | independent per suite"], m4("all_gbt")["d_actprobe_run25_task_ci"], "[−0.23, +3.99]", "[−0.24, +4.39]"),
      ("− ActProbe (seed mean)", B2["all_gbt - actprobe_seedmean seen | independent"], m4("all_gbt")["d_actprobe_seedmean_run25_task_ci"], "[+0.40, +4.73]", "[+0.35, +4.91]"),
      ("− STAC-Single", B1["run25 all_gbt - stac_single seen | independent per suite"], m4("all_gbt")["d_stac_single_run25_task_ci"], "[−1.25, +2.40]", "[−1.06, +2.63]"),
      ("− SAFE-LSTM", B1["run25 all_gbt - safe_lstm(ens) seen | independent per suite"], m4("all_gbt")["d_safe_lstm_run25_task_ci"], "[+2.77, +13.97]", "[+3.67, +13.21]"),
      ("ActProbe (ens) − STAC-Single", B2["actprobe(ens) - stac_single seen | independent"], m4("actprobe")["d_stac_single_run25_task_ci"], "[−3.20, +0.64]", "[−3.04, +0.07]"),
      ("ActProbe (seed mean) − STAC-Single", B2["actprobe_seedmean - stac_single seen | independent"], m4("actprobe_seedmean")["d_stac_single_run25_task_ci"], "[−3.93, −0.01]", "[−3.81, −0.64]"),
      ("unseen all_gbt − ActProbe (ens)", B2["all_gbt - actprobe(ens) unseen | independent"], m4("all_gbt", "unseen")["d_actprobe_run25_task_ci"], "[−0.43, +5.79]", "[−0.64, +6.06]"),
      ("pooled with prior − ActProbe", B1["paper all_gbt prior - actprobe(ens) raw seen | independent per suite"], m4("all_gbt")["d_actprobe_paper_prior_vs_paper_task_ci"], "[+0.17, +2.93]", "[+0.39, +2.61]")]
for lab, b, fc, t_ind, t_file in IV:
    lo, hi = (b["lo_mean"], b["hi_mean"]) if "lo_mean" in b else (b["lo"], b["hi"])
    own = f"[{fmt(lo, 2)}, {fmt(hi, 2)}]"
    fil = f"[{fmt(fc[0], 2)}, {fmt(fc[1], 2)}]"
    st = "match" if (own == t_ind and fil == t_file) else "wrong"
    add(D7, "767-779", f"How the intervals are drawn: {lab} {t_ind} ({t_file})", status=st, src="scratch/audit7b/l2_boot*.json (own, independent per suite, mean of 20 x 2,000); RESULT.json",
        derived=f"own independent {own}; file {fil}")
add(D7, "767-779", "same draw in every suite (task- and scene-level; one seed; 10 tasks x 50 scenes per suite), as in the development screen of §5.9; no interval changes whether it includes zero; seed-mean deficit ends at zero; frontier bootstrap per suite, not affected",
    status="match", src="rep_common.boot_weights; scripts/e3_screen.py L151, L176, L188; cache/e3/protocol/dev.json",
    derived="test eval: task AND scene (init) draws identical in the four suites; dev screen: task draws identical too (8 tasks x 40 scenes per suite there); zero inclusion unchanged for all 8; ActProbe seed mean − STAC upper end −0.01 ± 0.07; frontier seeds BOOT_SEED + 7 + suite index (eval and screen)",
    note="the '10 tasks x 50 scenes' describes the test evaluation; the development screen has 8 x 40 per suite (same effect)")
sm = m4("safe_mlp_seedmean")
add(D7, "780-787", "tie rule lowers SAFE-MLP (ensemble 68.3 with, 68.7 without; seed mean 67.2 / 68.2), not ActProbe or SAFE-LSTM; replicate scores differ by up to 1.5e-5; md5 141736ea…",
    [("68.3", m4("safe_mlp")["run25"], 1, False), ("68.7", m4("safe_mlp")["run25_exact"], 1, False), ("67.2", sm["run25"], 1, False), ("68.2", sm["run25_exact"], 1, False)],
    src=RJ + "; e3c_baseline_check.json", derived="ActProbe / SAFE-LSTM ens snapped = exact; replicate_cache c1_vs_j7 max 1.53e-5; md5 141736ea60c79b442c358b9d3b4c8cb6")
add(D7, "785-787", "RESULT.json and the saved scores are over the repository's file-size cap and exist on disk only; commit 8ba88e8 holds the rendered report",
    status="ambiguous", src="scripts/git_select.py; .gitignore; ls -l results/method_own/eval/scores",
    derived="results/ is git-ignored; git_select.py force-adds only .md/.csv/.tsv/.json/.txt <= 1 MB: RESULT.json (13.1 MB) is excluded by the size cap, the scores (.npz, 0.16-3.5 MB, four of ten under 1 MB) by their file type; 8ba88e8 = e3c_report.md (+ JOURNAL.md)",
    note="'over the file-size cap' is true for RESULT.json only; the scores are not tracked because .npz is not selected")
add(D7, 690, "heading: (run token 928f258, results 8ba88e8; …) — unchanged", status="ambiguous", src="git show --stat 8ba88e8",
    derived="8ba88e8 holds the rendered report only (now stated at L785-787 and in Q47 / results.tsv)",
    note="remaining wording of A7b-075; the heading still calls 8ba88e8 'results'")
sl = {r: m4(r)["d_safe_lstm_run25"] for r in ("all_gbt", "all_stack")}
sp = {r: (m4(r)["d_safe_mlp_run25"], m4(r)["d_safe_mlp_run25_scene_ci"], m4(r)["d_safe_mlp_run25_task_ci"]) for r in ("all_gbt", "all_stack")}
add(D7, "796-799", "stands for ActProbe in decision value on seen tasks and, same-task, against its seed ensemble only; SAFE-LSTM 8.0 to 8.5 below ours and the training-free score (resolved); SAFE-MLP 4.2 to 4.8 below, resolved against all_gbt only",
    [("8.0", -m4("safe_lstm")["d_stac_single_run25"], 1, False), ("8.5", sl["all_gbt"], 1, False), ("4.2", -m4("safe_mlp")["d_stac_single_run25"], 1, False),
     ("4.8", sp["all_gbt"][0], 1, False)], status="ambiguous", src=RJ,
    derived=f"SAFE-LSTM gaps 7.97 (STAC), 8.52 (all_gbt), {sl['all_stack']:.2f} (all_stack), all task intervals exclude 0; SAFE-MLP 4.21 (STAC, task [−8.3, +1.1]), "
            f"4.76 (all_gbt, task [{sp['all_gbt'][2][0]:+.2f}, {sp['all_gbt'][2][1]:+.2f}]), {sp['all_stack'][0]:.2f} (all_stack, scene [{sp['all_stack'][1][0]:+.2f}, {sp['all_stack'][1][1]:+.2f}], task [{sp['all_stack'][2][0]:+.2f}, {sp['all_stack'][2][1]:+.2f}])",
    note="'resolved against all_gbt only' holds for task-level intervals; at scene level all_stack − SAFE-MLP also excludes zero (+0.24 lower end). Say 'task-level'. Resolves A7b-087 otherwise")
add(D7, "810-811", "+2.7 [+0.4, +4.9] against the seed mean",
    [("+2.7", mm["d_actprobe_seedmean_run25"], 1, True), ("+0.4", mm["d_actprobe_seedmean_run25_task_ci"][0], 1, True), ("+4.9", mm["d_actprobe_seedmean_run25_task_ci"][1], 1, True)], src=RJ)
add(D7, "815-816", "development: +0.2 same-task; +3.0 [+1.7, +4.3] at the fixed 10 % budget and +3.2 [+1.4, +5.2] on the frontier",
    [("+0.2", float(SCR["all_gbt"]["mean_seen_d_run25"]), 1, True), ("+3.0", float(SCR["all_gbt"]["mean_seen_d_dec10"]), 1, True),
     ("+1.7", float(SCR["all_gbt"]["mean_seen_d_dec10_lo"]), 1, True), ("+4.3", float(SCR["all_gbt"]["mean_seen_d_dec10_hi"]), 1, True),
     ("+3.2", float(SCR["all_gbt"]["mean_seen_fr_primary"]), 1, True), ("+1.4", float(SCR["all_gbt"]["mean_seen_fr_primary_lo"]), 1, True),
     ("+5.2", float(SCR["all_gbt"]["mean_seen_fr_primary_hi"]), 1, True)], src="results/method_own/screen.tsv all_gbt", note="resolves A7b-052")
# (b) second pass paragraph
c7 = Counter(r["match"] for r in csv.DictReader(open(RUN / "results/audit/round-07.csv")))
c7b = Counter(r["match"] for r in csv.DictReader(open(RUN / "results/audit/round-07b.csv")) if r["part"] in ("A", "B"))
cA = Counter(r["match"] for r in csv.DictReader(open(RUN / "results/audit/round-07b.csv")) if r["part"] == "A")
cB = Counter(r["match"] for r in csv.DictReader(open(RUN / "results/audit/round-07b.csv")) if r["part"] == "B")
nA1 = sum(1 for r in csv.DictReader(open(RUN / "results/audit/round-07b.csv")) if r["part"] == "A" and r["level"] == "1")
tot = sum(c7.values()) + sum(c7b.values())
add(D7, "889-893", "Part A: 148 rows (91 looked up, 57 recomputed) — 126 match, 22 ambiguous, 0 wrong, 0 off by one; 459 numbers; 1.6e-14; prior 3e-3; 1,190 pairs in 500 scenes",
    status="match" if (sum(cA.values()) == 148 and nA1 == 91 and cA["match"] == 126 and cA["ambiguous"] == 22) else "wrong", src="results/audit/round-07b.csv, l2_table.tsv",
    derived=f"part A rows {sum(cA.values())}, level 1 {nA1}, level 2 {sum(cA.values()) - nA1}; {dict(cA)}; 459 numbers compared; max non-prior diff 1.6e-14, prior 3.0e-3")
add(D7, "895-896", "Part B: 246 rows — 229 match, 2 ambiguous, 1 wrong, 3 off by one, 11 not checked",
    status="match" if (sum(cB.values()) == 246 and cB["match"] == 229 and cB["ambiguous"] == 2 and cB["wrong"] == 1 and cB["off-by-one-last-digit"] == 3 and cB["not-checked"] == 11) else "wrong",
    src="results/audit/round-07b.csv", derived=str(dict(cB)))
exp = dict(match=c7["yes"] + c7b["match"], wrong=c7["no"] + c7b["wrong"], off=c7["rounding"] + c7b["off-by-one-last-digit"],
           amb=c7["ambiguous"] + c7b["ambiguous"], nos=c7["not_found"] + c7b["no-source"], nc=c7b["not-checked"])
ok = tot == 806 and exp == dict(match=696, wrong=36, off=16, amb=42, nos=5, nc=11)
add(D7, "924-925", "Totals of both passes: 806 statements — 696 match, 36 wrong, 16 off by one, 42 ambiguous, 5 without a source, 11 not checked",
    status="match" if ok else "wrong", src="results/audit/round-07.csv (412) + round-07b.csv parts A, B (394)",
    derived=f"total {tot}; {exp} (round-07 'yes/no/rounding/not_found' mapped to match/wrong/off/no-source)")
add(D7, "897-923", "list of what was corrected (counts, wording, mixed definitions, labels, intervals, provenance, Paper A: −1.67 i.e. −1.7, pre-re-run −1.64, 8.3 marker, final 29.2, figures marked, two task intervals, rep_decomp 60.7 / 75.5); 'not changed' items",
    status="match", src="this re-check's rows", derived="each item verified in its own row of part C (pre-re-run exact −1.636, new −1.671; rep_decomp 60.67 / 75.46)",
    note="the SAFE-MLP item carries the task-level caveat of row L796-799")
# ---------------- REPORT.md
add(DR, 54, "valid data: 4,000 test-fold episodes and 2,000 replicates", status="match", derived="4,000 c1 + 2,000 c2", src="folds; valid records", note="resolves A7b-077-type count issue in REPORT.md")
add(DR, "58-59", "ActProbe's seed ensemble (+2.7 [+0.4, +4.9] over the mean of its seeds)",
    [("+2.7", mm["d_actprobe_seedmean_run25"], 1, True), ("+0.4", mm["d_actprobe_seedmean_run25_task_ci"][0], 1, True), ("+4.9", mm["d_actprobe_seedmean_run25_task_ci"][1], 1, True)], src=RJ)
add(DR, 61, "83.9 for ActProbe without a prior and 83.8 with its own (+1.5 [+0.4, +2.6])",
    [("83.9", m4("actprobe")["paper"], 1, False), ("83.8", m4("actprobe")["paper_prior"], 1, False), ("+1.5", mm["d_actprobe_paper_prior_vs_paper"], 1, True),
     ("+0.4", mm["d_actprobe_paper_prior_vs_paper_task_ci"][0], 1, True), ("+2.6", mm["d_actprobe_paper_prior_vs_paper_task_ci"][1], 1, True)], src=RJ,
    note="+1.5 is against the no-prior 83.9 (against 83.8: +1.6); the sentence order makes that readable")
add(DR, "63-66", "No deployable variant is resolved above …: two promoted variants +0.5 / +0.2 same-task and −0.7 / −0.2 inside a scene; other families screened on development data only",
    [("+0.5", mm["d_stac_single_run25"], 1, True), ("+0.2", m4("all_stack")["d_stac_single_run25"], 1, True),
     ("−0.7", R["replicate"]["all_gbt"]["all"]["d_stac_single_within25"], 1, True), ("−0.2", R["replicate"]["all_stack"]["all"]["d_stac_single_within25"], 1, True)],
    src=RJ + "; screen.tsv", note="resolves A7b-058")
# ---------------- paper/M
add(DM, 32, "(4,000 test-fold episodes and 2,000 replicates, one test run)", status="match", derived="4,000 + 2,000", src="folds; valid records", note="resolves A7b-059")
add(DM, "34-37", "not resolved above its seed ensemble (+2.0 [−0.2, +4.4]; +2.7 [+0.4, +4.9] against the seed mean), level in decision value (−0.5 [−2.1, +1.4]); no learned detector is resolved above the training-free score",
    [("+2.0", mm["d_actprobe_run25"], 1, True), ("−0.2", mm["d_actprobe_run25_task_ci"][0], 1, True), ("+4.4", mm["d_actprobe_run25_task_ci"][1], 1, True),
     ("+2.7", mm["d_actprobe_seedmean_run25"], 1, True), ("+0.4", mm["d_actprobe_seedmean_run25_task_ci"][0], 1, True), ("+4.9", mm["d_actprobe_seedmean_run25_task_ci"][1], 1, True),
     ("−0.5", F["seen"]["all"]["all_gbt"]["mean4"]["vs_actprobe"]["primary"], 1, True), ("−2.1", F["seen"]["all"]["all_gbt"]["mean4"]["vs_actprobe"]["primary_task_ci"][0], 1, True),
     ("+1.4", F["seen"]["all"]["all_gbt"]["mean4"]["vs_actprobe"]["primary_task_ci"][1], 1, True)], src=RJ, note="resolves A7b-061")
add(DM, 118, "85.4 against 83.9 for ActProbe without a prior (83.8 with its own)",
    [("85.4", mm["paper_prior"], 1, False), ("83.9", m4("actprobe")["paper"], 1, False), ("83.8", m4("actprobe")["paper_prior"], 1, False)], src=RJ)
add(DM, "121-122", "development decision value +3.0 [+1.7, +4.3] at the fixed 10 % budget and +3.2 [+1.4, +5.2] on the frontier",
    [("+3.0", float(SCR["all_gbt"]["mean_seen_d_dec10"]), 1, True), ("+1.7", float(SCR["all_gbt"]["mean_seen_d_dec10_lo"]), 1, True),
     ("+4.3", float(SCR["all_gbt"]["mean_seen_d_dec10_hi"]), 1, True), ("+3.2", float(SCR["all_gbt"]["mean_seen_fr_primary"]), 1, True),
     ("+1.4", float(SCR["all_gbt"]["mean_seen_fr_primary_lo"]), 1, True), ("+5.2", float(SCR["all_gbt"]["mean_seen_fr_primary_hi"]), 1, True)],
    src="results/method_own/screen.tsv", note="resolves A7b-065")
tw = [("+3.4", "replicate_twin_m1"), ("+8.9", "replicate_twin_m2"), ("+12.8", "replicate_twin_m4"), ("+8.8", "replicate_twin_m1_stac"),
      ("+12.7", "replicate_twin_m2_stac"), ("+14.8", "replicate_twin_m4_stac")]
add(DM, "122-124", "twin: +3.4 / +8.9 / +12.8 points of same-task AUROC alone and +8.8 / +12.7 / +14.8 added to the training-free score (one / two / four rollouts)",
    [(t, float(SCR[k]["mean_seen_d_run25"]), 1, True) for t, k in tw], src="results/method_own/screen.tsv mean_seen_d_run25; src/method_own/variants.py D12 (m = 1, 2, 4 other exact rollouts; _stac = added to the STAC-Single offset)",
    note="all six are differences to STAC-Single on development data (the 'alone' levels are 70.9 / 76.4 / 80.3); resolves A7b-066")
# ---------------- paper/A
add(DA, "52, 122, 678", "−1.7 same-task / 1.7 below it (ActProbe − STAC-Single, seen, seed means)",
    status="match", src="results/own/audit/metrics_summary.csv all40 seen q025 atrisk/within mean", derived="69.876 − 71.547 = −1.671 → −1.7", note="resolves B-003 / B-008 / B-097")
add(DA, "5-6, 15-17", "status block: 8.3 confirmed except the remark on the second policy's checkpoint (waits for π0); pending list includes 8.3; 29.2 % is the rebuilt seed-0 rate of the first campaign and is final; figures A7, A8, A11 not rebuilt, marked in the figure list",
    status="match", src="results/rep/episodes.csv (rebuilt) vs results_before_gpu0_rerun/rep/episodes.csv; draft L974, L1069-1073",
    derived="campaign 1 seed 0 LIBERO-10: 146 / 500 = 29.2 % (snapshot 147 / 500 = 29.4 %); campaign-1 valid set complete, no pending stage touches it; marker present at L974; three figure rows carry the note")
add(DA, 634, "[pending re-run: campaign-4 re-run floor, the 73.7]", status="match", derived="29.2 removed from the marker; 73.7 (S-D) still pending", src="patch list rows 45, 48", note="resolves B-240")
add(DA, "742-743", "in the first quarter SAFE-MLP's difference excludes zero over scenes ([−12.1, −0.9]) but not over tasks ([−13.8, +1.7])",
    status="match", src="results/rep_decomp/decomp_smolvla.csv safe_mlp seed_mean q .25 contrast b-c",
    derived="−6.56, scene (init) [−12.10, −0.94], task [−13.83, +1.74] → [−12.1, −0.9], [−13.8, +1.7]")
add(DA, 886, "+19.5 on LIBERO-10 ([+14.6, +24.4]; task-cluster [−3.5, +38.9], not resolved over its ten tasks either)",
    [("+19.5", 100 * 0.19544871794871788, 1, True), ("+14.6", 100 * 0.14600641025641026, 1, True), ("+24.4", 100 * 0.24384775641025638, 1, True),
     ("−3.5", 100 * -0.03475904268145655, 1, True), ("+38.9", 100 * 0.3891243803245001, 1, True)],
    src="results/opvalue_own/bootstrap.csv libero_10, budget 0.1, (6)-(3): d_saved, group_saved_mean_lo/hi, task_saved_mean_lo/hi")
add(DA, 974, "[pending re-run: π0 checkpoint, its success rate of 42 %]", status="match", src="patch list rows 162-164 (S-F pending)", derived="marker present; resolves B-245")
add(DA, "1069-1073", "Fig. A7 / A8 / A11: [figure not yet rebuilt after the GPU-0 re-run]", status="match", src="draft status block", derived="the three own-rollout figures carry the note; in-text references (L704, L742) rely on the status block", note="resolves B-246")
# ---------------- predictions.tsv Q47
def q47(rev):
    t = subprocess.run(["git", "-C", str(RUN), "show", f"{rev}:predictions.tsv"], capture_output=True).stdout
    return next(x for x in t.split(b"\n") if x.startswith(b"Q47\t")).split(b"\t")
a, b = q47("c6f17d8"), q47("856b3ab")
reg = q47("9033e75")
add("predictions.tsv", 66, "Q47 columns id..planned_analysis (prediction text) unchanged", status="match" if all(a[i] == b[i] for i in range(6)) and b[4] == reg[4] else "wrong",
    src="git show c6f17d8 / 856b3ab / 9033e75:predictions.tsv", derived=f"columns 0-5 byte-identical c6f17d8 vs 856b3ab: {all(a[i] == b[i] for i in range(6))}; prediction = registered 9033e75: {b[4] == reg[4]}; no other predictions.tsv line changed")
add("predictions.tsv", 66, "Q47 outcome additions: rendered report at 8ba88e8; md5; 4,000 + 2,000 read; independent-draw intervals (a) [-0.23, +3.99], [+0.40, +4.73], SAFE-LSTM [+2.77, +13.97]; (f) [-3.20, +0.64], [-3.93, -0.01]; no zero-inclusion change",
    status="match", src="scratch/audit7b/l2_boot*.json; RESULT.json md5", derived="same values as the §5.11 interval rows; md5 141736ea60c79b442c358b9d3b4c8cb6; the rest of the outcome text unchanged and re-matched in part A")
add("predictions.tsv", 66, "Q47 verdict: SAFE-LSTM 8.0-8.5 resolved; SAFE-MLP 4.2-4.8, resolved against all_gbt only; stands for ActProbe in seen decision value and same-task against its seed ensemble only (seed mean +2.7 [+0.4, +4.9] resolved)",
    status="ambiguous", src=RJ, derived="numbers as row L796-799; part words (a)-(f) unchanged and correct",
    note="as rounds/07 L796-799: 'resolved against all_gbt only' is true for task-level intervals; all_stack − SAFE-MLP is +4.4 [+0.2, +8.9] over scenes")
# ---------------- results.tsv
add("results.tsv", 46, "own_rollouts_test_evaluation_all_gbt: 83.9 without prior; n_episodes 6000; 4,000 episodes, 1,440 locked; 2,000 replicates (720 locked); +2.7 [+0.4, +4.9]; not resolved / resolved wording; rendered report at 8ba88e8; md5",
    [("+2.7", mm["d_actprobe_seedmean_run25"], 1, True), ("+0.4", mm["d_actprobe_seedmean_run25_task_ci"][0], 1, True), ("+4.9", mm["d_actprobe_seedmean_run25_task_ci"][1], 1, True),
     ("83.9", m4("actprobe")["paper"], 1, False)], src=RJ + "; lock.json; folds", derived="6,000 read; 1,440 + 720 locked; md5 matches", note="resolves A7b-077 / A7b-078")
old_e, new_e = -1.6364200403288343, -1.6705426356589004
add("results.tsv", 44, "gpu0_rerun_J7_probes_and_own_rollout_rebuild: +6.7 / -1.6 -> +6.5 / -1.7 (exactly -1.64 -> -1.67)",
    [("+6.7", 6.673940158422431, 1, True), ("-1.6", old_e, 1, True), ("+6.5", 6.454899669634462, 1, True), ("-1.7", new_e, 1, True),
     ("-1.64", old_e, 2, True), ("-1.67", new_e, 2, True)],
    src="results_before_gpu0_rerun/own/audit/metrics_summary.csv (old), results/own/audit/metrics_summary.csv (new): all40 seen q025, full − stac_single mean, all/pooled and atrisk/within",
    derived="old full 69.815 − stac 71.452; new 69.876 − 71.547 (pooled old 87.104 − 80.430, new 86.901 − 80.446)")
add("results/gpu0_rerun/effect.md", 47, "Table F1: +6.7 / −1.6 (exactly −1.64; the old draft printed −1.7 from rounded cells); 87.1 / 69.8 → +6.5 / −1.7 (exactly −1.67); 86.9 / 69.9; changed: yes",
    [("+6.7", 6.673940158422431, 1, True), ("−1.6", old_e, 1, True), ("−1.64", old_e, 2, True), ("87.1", 87.10429665123077, 1, False), ("69.8", 69.81541802388708, 1, False),
     ("+6.5", 6.454899669634462, 1, True), ("−1.7", new_e, 1, True), ("−1.67", new_e, 2, True), ("86.9", 86.9013800276316, 1, False), ("69.9", 69.87596899224808, 1, False)],
    src="metrics_summary.csv (snapshot / rebuilt)", derived="old rounded cells 69.8 − 71.5 = −1.7 (as stated)")
# ---------------- rep_decomp
add("scripts/rep_decomp.py", 563, "f-string: pair-weighted {v(S('stac_single', st, 0.25, 'b'))} / {v(S('stac_single', st, 0.5, 'b'))}",
    status="match", src="results/rep_decomp/decomp_smolvla.csv (stac_single, deterministic, contrast b); reading(): st = 'deterministic', v = f\"{auroc:.1f}\"",
    derived="q .25 b 60.672 → '60.7'; q .50 b 75.460 → '75.5' (not executed; inputs read from the csv)")
add("results/rep_decomp/summary.md", 64, "scene-weighted 60.3 / 73.8, task-weighted 63.4 / 78.1 (pair-weighted 60.7 / 75.5)",
    [("60.3", 60.29, 1, False), ("73.8", 73.77, 1, False), ("63.4", 63.44, 1, False), ("78.1", 78.12, 1, False), ("60.7", 60.672, 1, False), ("75.5", 75.460, 1, False)],
    src="decomp_smolvla.csv stac_single deterministic b_scene_w, b_task_w, b", derived="agrees with its own L61 (60.7 [56.1, 65.0]; q .50 75.5)",
    note="the file was edited by hand (not regenerated); its text equals what the edited generator prints")

# ---------------- write
path = RUN / "results/audit/round-07b.csv"
old = [r for r in csv.DictReader(open(path)) if r["part"] != "C"]
cols = list(old[0].keys())
for i, r in enumerate(ROWS, 1):
    r["id"] = f"C-{i:03d}"
with open(path, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols)
    w.writeheader()
    for r in old + ROWS:
        w.writerow({k: r.get(k, "") for k in cols})
c = Counter(r["match"] for r in ROWS)
print(len(ROWS), dict(c))
for r in ROWS:
    if r["match"] != "match":
        print(r["id"], r["document"], r["location"], r["match"], "|", r["rederived"][:200], "|", r["note"][:200])
