"""L2 rows (audit pass 2B part 3): P17, P19 registration, P16 note, P5/P6/P8 addenda, REPORT lines quoting P17.
Values from scripts/audit_r02e_l2.py (own application of arm B's 15 models, STAC with own fold thresholds, the 3
bundled checkpoints; outputs scripts/audit_r02e_l2_out_*.json) and direct reads of the episode records / git."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv

W = _WM_REPO
S = "scripts/audit_r02e_l2.py"
R = [
 ("predictions.tsv P17 result (a)", "Successes, arm A / arm B: episode-mean TCE 1.03 over the whole episode and 1.09 in the early window; ACM 1.00 and 0.99",
  "1.03 / 1.09 / 1.00 / 0.99", f"{S} stats (data/an/features/c3A_env7, c3B_env7)", "TCE 1.0300 whole, 1.0926 early; ACM 0.9998 whole, 0.9926 early (486 / 468 successes)", "match",
  "also equal to results/an/c3A/vs_c3B_stream.csv to 1e-8"),
 ("predictions.tsv P17 result (a)", "relative disagreement 0.139 against 0.133", "0.139 / 0.133", "results/an/c3A/vs_c3B_stream.csv (r_full env7)", "0.1389 / 0.1326 (read, not recomputed)", "match", "not part of the registered (a)"),
 ("predictions.tsv P17 result (b)", "Arm B's 15 ActProbe models with their own normalisation and thresholds: 19.6 ± 7.4 % of arm A's successes alarmed inside the early window, 40.3 ± 12.5 % at any time",
  "19.6 ± 7.4 / 40.3 ± 12.5", f"{S} armB (own inference; own fcp tau(0.15) on each fold's val successes, taskmax window over the fold's test+val)",
  "19.60 ± 7.44 % / 40.29 ± 12.50 % (population std over 15 models); own taus equal the pipeline's zs_tau (e.g. fold0/seed0 0.112257); own val scores = stored (max |Δ| 2.2e-7)", "match",
  "per model the early-window share ranges 11.1–35.6 % (3 of 15 above 30 %) and the any-time share 15.2–65.8 % (one below 25 %, one above 60 %); the verdict judges the mean over models"),
 ("predictions.tsv P17 result (b)", "STAC-Single at arm B's threshold 15.6 % and 72.8 %", "15.6 / 72.8", f"{S} stac (own cumsum TCE; tau = median of the 5 fold taus = 0.48570)",
  "15.64 % / 72.84 %; tau 0.485704 (= success_alarms.csv)", "match", ""),
 ("predictions.tsv P17 result (c)", "14 failures: 13 alarmed by at least 14 of the 15 models (task 9 / initial state 13 by 1 of 15), median first alarm at step 112; STAC-Single alarms all 14",
  "13 (≥14 of 15) / 1 of 15 / step 112 / 14", f"{S} armB, stac", "models per failure: 15 or 14 for 13 failures, 1 for task 9 / init 13; median over the 13 of each failure's median first alarm (call × 8) = 112; STAC first alarms finite for 14/14",
  "match", "per model: 13 of 14 failures for 13 models, 14 for one, 7 for one (fold2/seed1)"),
 ("predictions.tsv P17 verdict", "HOLDS: (a), (b) and (c) inside the registered ranges", "HOLDS", "P17 registered wording; own numbers",
  "(a) 1.03 / 1.09 in 0.8–2.0 and 1.00 / 0.99 in 0.9–1.1; (b) mean 19.6 in 8–30 and 40.3 in 25–60; (c) ActProbe ≥ 13/14 (every single model ≥ 7/14 = half) and STAC 14/14 ≥ half", "match",
  "holds on the mean over the 15 models for (b); (c) holds for every model"),
 ("predictions.tsv P17 blindness, part (a)", "Registered after seeing … the signal tables of arm A's first 200 episodes (I do not remember their values and did not re-open them)", "(a) predicted",
  "git show 07c6c04:results/an/c3A_env7/signals.csv and c3B_env7/signals.csv (committed before registration)",
  "at registration the committed tables already held arm A's success medians on 198 successes: whole-episode TCE 0.02311 vs arm B 0.02326 (ratio 0.99), early 0.01569 vs 0.01633 (0.96); ACM 0.4330 vs 0.4326 (1.00), early 0.4221 vs 0.4266 (0.99) — every (a) quantity inside the registered ranges",
  "imprecise",
  "the registration discloses that these tables had been seen, but the verdict counts (a) as a test. Same standard as P15: '(a) is not blind: arm A's success statistics on 198 of its 486 successes (ratios 0.96–1.00) were on disk and had been seen; only (b) and (c) are blind tests'. (b) and (c) are blind: the c3B → c3A transfer was first written 10:47–10:50 (file mtimes, first commit 112b1b8); [exp-an]'s 07:10 test ran after registration with outputs deleted (JOURNAL 07:10)"),
 ("predictions.tsv P17 experiment", "it is at about 270 of 500 now", "~270", "data/c3_campA_nas16_mon8/episodes.jsonl time ≤ 07:03:21", "267 episodes (6 failures)", "match", ""),
 ("predictions.tsv P17 commit_before / registration", "2026-11-21 07:03, commit_before 3947116", "07:03 / 3947116", "git log 07c6c04", "07c6c04 at 07:03:21, parent 3947116", "match", ""),
 ("predictions.tsv P17 prediction (c)", "Of arm A's failures (I expect 3-8 in 500)", "3–8 (not scored)", "episode records", "14 (outside, as the verdict states); 6 of them already on disk at registration", "match",
  "an expectation, not a scored part; the verdict reports the miss"),
 ("predictions.tsv P17 result", "Arm A complete (500 episodes, 486 successes, 14 failures)", "500 / 486 / 14", "data/c3_campA_nas16_mon8/episodes.jsonl", "500 distinct keys, seed 0, no error record, 486 / 14", "match", ""),
 ("REPORT §2.3 l.371-379 (official-setting bullet)", "(ii) consistency error 1.03 times arm B's over the whole episode (1.09 in the early window) and its magnitude 1.00 times", "1.03 / 1.09 / 1.00",
  f"{S} stats", "1.030 / 1.093 / 1.000 (early 0.993)", "match", ""),
 ("REPORT §2.3 l.373-375", "(iii) the 15 detectors trained on arm B … flag 13 of the 14 failures (median first alarm at step 112, 5.6 s …)", "13 of 14",
  f"{S} armB", "13 failures flagged by ≥ 14 of 15 models; the 14th (task 9 / init 13) by 1 of 15; 112 env steps / 20 Hz = 5.6 s", "imprecise",
  "'flag 13 of the 14 failures' reads as a single detector; write 'flag 13 of the 14 failures (each by at least 14 of the 15 models; the fourteenth by one model)'"),
 ("REPORT §2.3 l.375", "successful rollouts take a median of 12.0 s", "12.0 s", "data/c3_campA_nas16_mon8/episodes.jsonl (486 successes)", "median n_env_steps 239 = 11.95 s (first_success_step 238 = 11.9 s)", "match",
  "boundary: 11.95 → 12.0"),
 ("REPORT §2.3 l.375-377", "STAC-Single with arm B's threshold all 14 — … 40 % (ActProbe) and 73 % (STAC-Single) of the successful episodes, 20 % and 16 % inside the early window", "40 / 73 / 20 / 16",
  f"{S} armB, stac", "40.3 / 72.8 / 19.6 / 15.6", "match", ""),
 ("REPORT §2.3 l.377-379", "(iv) the paper's shipped detector, unchanged, raises an alarm in 26 % of the successful episodes and flags 9 of the 14 failures; re-normalised it flags all 14, and 78 % of the successes",
  "26 % / 9 / 14 / 78 %", f"{S} bundled (3 checkpoints, own taus 0.2616 / 0.4518 / 0.2760)",
  "src: successes alarmed at any time 26.2 ± 3.5 % (24.6 % in the early window); failures alarmed 8 / 9 / 10 per checkpoint, 9 by at least two of three, 10 by at least one; dst: 77.7 ± 7.2 % of successes, 14 / 14 / 14", "imprecise",
  "'flags 9 of the 14' is the count alarmed by at least two of the three checkpoints (median model); write 'flags 9 of the 14 failures (by at least two of its three checkpoints; 8–10 per checkpoint)'"),
 ("REPORT §2.3(b) table, arm A row", "26 % (78 % after re-normalisation)", "26 / 78", f"{S} bundled", "26.2 % / 77.7 % (any time)", "match", ""),
 ("REPORT §0 item 1 l.28-29", "consistency error in successes 1.03 times arm B's; detectors trained on the re-planned variant flag 13 of the 14 failures — and also 40 % of the successful episodes at some point", "1.03 / 13 of 14 / 40 %",
  f"{S}", "1.030; 13 (≥14 of 15 models); 40.3 %", "match", "same 'flag 13' convention as l.374"),
 ("REPORT §3 P17 row", "consistency error 1.03 times (1.09 early), magnitude 1.00 times; 19.6 ± 7.4 % and 40.3 ± 12.5 % of successes alarmed; 13 of 14 failures alarmed (STAC-Single: 14 of 14) | holds",
  "as P17", f"{S}", "all values re-derived", "match", "the row should carry the (a) blindness caveat (see the P17 blindness row)"),
 ("predictions.tsv P19 experiment", "seed 0 ended with 14 failures in 500, one short of the 15 …; the deviation … rested on about 1 % failures, which no longer holds", "14 / 15 / 1 %",
  "data/c3_campA_nas16_mon8/episodes.jsonl; REPORT 2.3 deviation paragraph", "14 of 500 = 2.8 %", "match", ""),
 ("predictions.tsv P19 experiment", "Registered after seeing seed 0 completely, including arm B's detectors applied to it (P17: 13 of 14 failures alarmed, 40 % of successes alarmed at any time)", "13 of 14 / 40 %",
  f"{S}", "13 (≥14 of 15 models); 40.3 %", "match", "disclosed; P19 is about seed 1, so seeing seed 0 does not affect its blindness"),
 ("predictions.tsv P19 reasoning", "P17: TCE 1.03-1.09 times, ACM 1.00 times arm B's; 13 of its 14 seed-0 failures were alarmed", "1.03–1.09 / 1.00 / 13", f"{S}", "1.030–1.093; ACM 1.000 (early 0.993); 13", "match", ""),
 ("predictions.tsv P19 reasoning", "it fails less than half as often", "< half", "episode records", "arm A 14/500 = 2.8 % vs arm B 32/500 = 6.4 % (ratio 0.44)", "match", ""),
 ("predictions.tsv P19 reasoning", "seed 0's failure rate differed between its two processes (2 of 200 against 12 of 300)", "2/200 vs 12/300", "data/c3_campA_nas16_mon8/episodes.jsonl (time field, pid)",
  "records of 2026-11-20 (one pid): 200 episodes, 2 failures; of 2026-11-21 (one pid): 300 episodes, 12 failures", "match", ""),
 ("predictions.tsv P19 registration", "2026-11-21 11:00, commit_before 720fbac", "11:00", "git log e3054fc", "e3054fc at 11:00:09, parent 720fbac", "match",
  "that the registration precedes the first seed-1 episode was not checked: the lead's instruction forbids reading data/c3_campA_nas16_mon8_s1"),
 ("predictions.tsv P16 result / note", "Seed 0 ended with 32 failures; no seed-1 rollout exists (data/c3_campB_nas8_s1 holds only a plan file); audit note: complete blocks of 50 held 2-5 failures", "32 / plan only / 2–5",
  "data/c3_campB_nas8/episodes.jsonl; ls data/c3_campB_nas8_s1", "32 failures; s1 dir: plan.jsonl + an empty episodes/ (03:35); block note as pass 2B2 J3-044", "match", ""),
 ("predictions.tsv P5 / P6 / P8 addenda", "Arm A, final seed-0 count: 14 failures in 500 - one short of 15, not judged; by the registered rule the arm gets another seed (launched 11:00 on 2026-11-21, P19)", "14 / launched 11:00",
  "episode records; JOURNAL 11:00", "14 of 500; JOURNAL 11:00 records the decision and 'launch now (commit first)'", "match",
  "launch itself not verified (seed-1 directory not read, per the lead)"),
 ("predictions.tsv P5 result (consistency)", "earlier sentence 'Arm A: not evaluable (2 failures in 200; another seed first was not applied …)' followed by the addendum 'the arm gets another seed (launched 11:00)'", "-",
  "predictions.tsv P5", "both sentences stand in one cell; the first is the 06:18 state, now superseded by the second", "imprecise",
  "date the first sentence or reword: 'Arm A at 06:18: not evaluable (2 failures in 200; another seed first not applied then, see REPORT 2.3); final: 14 failures in 500, another seed launched 11:00 (P19)'"),
]
rows = [dict(id=f"L2-{i + 1:03d}", location=a, quoted_text=b, claimed_value=c, source=d, rederived_value=e, status=f, note=g)
        for i, (a, b, c, d, e, f, g) in enumerate(R)]
with open(W + "/scripts/audit_r02e_l2_rows.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r["status"] for r in rows))
