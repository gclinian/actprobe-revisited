"""Round-2 audit pass 2B part 3, auditor's own part: re-check of the part-2 corrections (3947116) and
rounds/02/REPORT.md as a whole (numbers not covered by L1-L3). Values checked in this session (commands in the
journal / audit notes); writes scripts/audit_r02e_own_rows.csv."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv
W = _WM_REPO
R = [
 # part-2 corrections
 ("REPORT §0 headline (P2B2-J3-002)", "about as well as on a VLA … no established gain over a per-task lookup table (label-free window) or over STAC-Single among same-task rollouts", "corrected", "P2B2 rows", "as proposed", "match", ""),
 ("REPORT §0 item 2 (J3-008)", "(… a probe that sees only the instruction and the query index: 78.6)", "78.6", "P2B2-J1 ablation rows", "78.6", "match", ""),
 ("REPORT §0 item 3 (J3-015)", "raises it to 64.9 on Cosmos3-Edge (STAC-Single: 67.3) and repairs it on SmolVLA (71.7); not on π0.5 (55.5) or Light-WAM (45.6)", "corrected", "P2B2-J2 rows", "64.88 / 67.26; 71.7; 55.5; 45.6", "match", ""),
 ("REPORT §0 table caption (J3-024)", "the two shipped-detector rows: all episodes of the target, window over all episodes", "corrected", "-", "-", "match", ""),
 ("REPORT §2.3 re-planned bullet (J1)", "median of 12.3 s; every task's failure rate is low (at most 22 %)", "12.3 s; 22 %", "P2B2-J1/J3 rows", "245.5 steps / 20 Hz = 12.3 s; max per-task failure rate 11/50 = 22 %", "match", ""),
 ("REPORT §2.4(a) (J1)", "a policy that samples video and actions jointly shows a consistency signal of the same direction and of a strength within the VLAs' range (ratio 1.56, same-task 67.3; VLAs 1.11–2.40 and 59.9–72.6)", "corrected", "P2B2-J1", "as proposed", "match", ""),
 ("REPORT §2.4(c) (J2-014)", "64.9 ± 1.1 over the three checkpoints; 95 % interval [52.8, 76.1], computed by the audit", "corrected", "scripts/audit_r02d_j2_out/boot.txt", "[52.8, 76.1]", "match", ""),
 ("REPORT §2.4(e) (J2-035)", "in both directions in sign …; 60–64, 6–11 points below its own 70.2 (32 failures)", "corrected", "P2B2-J2", "59.6–64.3; 70.18 − 64.3 = 5.9 … 70.18 − 59.6 = 10.6", "match", "'6–11' rounds 5.9–10.6; acceptable"),
 ("figures/F8_transfer_matrix.png title (J2-041)", "no 'no models yet' clause", "fixed", "F8 PNG (98e939e, opened by the auditor)", "title: 'Cross-policy transfer of ActProbe (diagonal: in-domain, out-of-fold; all cells with the all-episode window)'", "match", ""),
 ("REPORT §3 bullet P5/P7/P8 (J3-046)", "per-task failure rates are all low (at most 22 %) …; timer 76.4 → 56.5", "corrected", "P2B2 rows", "22 %; 76.4 → 56.5", "match", ""),
 ("predictions.tsv P16 (J3-044)", "audit note appended (complete blocks 2–5), registered text left unchanged", "corrected", "git diff 3c870d6 3947116 -- predictions.tsv", "appended 'Audit note (2026-11-21 06:33) …'; registered reasoning not rewritten", "match", "correct practice: correction as a dated note"),
 ("REPORT §5 item 2 (J3-053)", "from roughly ±13 to at best about ±9 points (less if failures repeat by scene)", "corrected", "P2B2-J3", "as proposed", "match", ""),
 # rounds/02/REPORT.md
 ("rounds/02 l.3", "CLOSED 2026-11-21 11:03 (opened 2026-11-20 14:13)", "14:13", "JOURNAL 14:13 'ROUND 2 OPENED'", "14:13", "match", ""),
 ("rounds/02 l.5-6", "Round 3 … opened at 11:00 on 2026-11-21 and is running", "11:00, running", "tmux session wm-c3-campA-s1 created 11-21 11:00 (name/time only; its data not read)", "11:00, alive at 11:06", "match", ""),
 ("rounds/02 §1 table, launch commits", "smoke b11705f, A f981487, B e5579ff, L f5a0f1a, S 3b95aa8", "commits", "results.tsv rows 9, 10, 13, 14; STATUS 'launched 21:16 at commit e5579ff'", "same commits", "match", ""),
 ("rounds/02 §1 table arm A", "500 (200 before a pause, 300 after arm B); 97.2 % (95.2 %)", "500 / 97.2 %", "data/c3_campA_nas16_mon8 (L1 rows); time spans", "spans 11-20 15:12–18:30 (200) and 11-21 05:57–10:46 (300); 486/500 = 97.2 %", "match", ""),
 ("rounds/02 §1 table arms B / L / S", "93.6 %; 90.0 % (93.0 %); 69.6 % (70.8 % in the earlier run)", "93.6 / 90.0 / 69.6", "episode records (pass 2B2, pass 1)", "468/500, 450/500, 348/500", "imprecise",
  "S: '70.8 % in the earlier run' lacks the qualifier added to REPORT.md in pass 1 (it is the earlier run's noise-seed-0 cohort; all 3,000 episodes: 68.1 %). Write '(70.8 % in the earlier run's seed-0 cohort)'"),
 ("rounds/02 §0", "the shipped π0 detector … among rollouts of the same task it is at chance on three of four targets", "3 of 4", "pass 2B1/2B2 rows", "same-task: SmolVLA 62.1 (above), π0.5 52.8 [46.7, 58.7], Light-WAM 48.4, arm B 50.9 [40.2, 62.7]", "match", ""),
 ("rounds/02 §2.2", "finding 2 values (93.6 %, 32, 1.56, 67.3, 79.0, 65.7, +13.3 [+2.9, +23.8], +8.6 [−1.5, +18.6], 70.2 [56.0, 82.7], 69.9)", "values", "P2B2-J1 rows", "all equal", "match", "'re-planning costs 3.6 points [+1.2, +6.2]' checked by L1"),
 ("rounds/02 §2.3", "finding 3: 63.3/62.1; 73.1/52.8; 73.2/48.4; 68.1/50.9; zeroed 59.7, 72.6, 71.6, 66.2; re-normalised same-task 71.7, 55.5, 45.6, 64.9", "values", "pass 1 F3, P2B-H2, P2B2-J2 rows", "all equal", "match", ""),
 ("rounds/02 §2.4", "finding 4 (Light-WAM): 90.0 %, ratio 0.79, STAC 36.4, 68.1, 82.8 vs 70.5, +12.2 [+5.2, +19.5], +4.9 [−2.5, +12.3]", "values", "pass 1 rows", "all equal", "match", ""),
 ("rounds/02 §2.5", "π0 84.1/80.4/65.1; SmolVLA S 81.9/73.8/72.9; earlier 83.0/75.7/69.4; π0.5 76.2/77.0/57.7", "values", "pass 1, P2B-H1 rows", "all equal", "match", ""),
 ("rounds/02 §2.5", "Nowhere is ActProbe established above STAC-Single among same-task rollouts", "nowhere", "pass 1 F2 rows (Light-WAM +31.7 [+14.0, +49.5])", "true for the VLAs and Cosmos3-Edge arm B; on Light-WAM it is established (+31.7 [+14.0, +49.5])", "imprecise",
  "the sentence sits under 'VLA reference' but reads as general; REPORT.md §0 says 'except on Light-WAM'. Write 'On no VLA (nor on Cosmos3-Edge) is ActProbe established above STAC-Single among same-task rollouts; on Light-WAM it is (+31.7 [+14.0, +49.5]), because STAC-Single is reversed there'"),
 ("rounds/02 §2.6", "VLA ↔ VLA 56–74; VLA → Cosmos3-Edge 60–64; Cosmos3-Edge → VLA 58–70; anything → Light-WAM 37–47; Light-WAM → others 53–64", "ranges", "transfer_matrix.csv (P2B-H2, P2B2-J2)", "56.1–73.6; 59.6–64.3; 57.8–69.5; 36.6–47.0 (VLAs) and 40.3 (arm B); 53.0–63.6", "match", "37–47 vs REPORT.md's 36.6–47.0: same range at integer precision"),
 ("rounds/02 §2.7", "pure timer 77.8 / 76.4 with the paper's window, 56.9 / 56.5 label-free", "values", "pass 1 F2, P2B2-J1", "77.8 / 76.4; 56.9 / 56.5", "match", ""),
 ("rounds/02 §3", "hold: P1, P3, P4, P6, P9, P10, P11, P17; fail: P2, P12; mixed: P5, P7, P8, P13, P14, P15, P18; not tested: P16; open: P19", "classification", "predictions.tsv verdict column (read 11:06)", "identical classification; 19 predictions", "match", "P3, P4, P17, P18 verdicts themselves: L1-L3 rows"),
 ("rounds/02 §3", "Nineteen predictions were registered … before the experiments that test them", "19, before", "predictions.tsv; pass 2A/2B rows", "19; P14/P15 only before the analysis (episodes from another run), P15 partly not blind — both stated in the next paragraph / REPORT §3", "match", ""),
 ("rounds/02 §4.1", "no answer in DECISIONS.md; 14 GB environment deleted, rebuild about 1 h", "no answer; 14 GB", "DECISIONS.md (grep box/robocasa/uva/drive: no hit); STATUS.md l.95; JOURNAL 14:30 'venv 14G'", "no answer; venv 14 GB, no Cosmos-Policy venv present now", "match", ""),
 ("rounds/02 §4.4", "about 1,300 further episodes; Seed 0 ended with 32 (26 at 450 episodes); one further seed launched 11:00 as round 3 (P19)", "1,300; 26 at 450", "data/c3_campB_nas8/episodes.jsonl first 450 records; tmux", "1,300 (2/200 → 13 more at 1 %); 26 failures in the first 450 records; session created 11:00", "match", ""),
 ("rounds/02 §4.6", "MIN_FAIL_METRICS raised 5 → 15, commit 849ed60, 2026-11-20 17:59; only campaign data then was arm A with at most 2 failures", "849ed60 17:59; ≤ 2", "git show 849ed60; arm-A records up to 17:59", "commit 17:59:06, MIN_FAIL_METRICS = 15 (comment 'was 5'); arm A 167 episodes, 2 failures by 17:59", "match", ""),
 ("rounds/02 §4.7", "The earlier run's 597-episode 'valid' file … (430 originals + 166 re-runs from a case-control check)", "430 + 166", "P2B-H1-003", "430 + 166 + 1 single re-run = 597", "imprecise", "write '430 originals, 166 re-runs from a case-control check and 1 single re-run'"),
 ("rounds/02 §4.7", "the subset's AUROCs had been within one point of the complete set's", "within one point", "P2B-H1-065 (pass 2B part 1, item 'wrong')", "true for ActProbe, lookup table and same-task only; pooled STAC-Single and timer 4–6 points higher, shipped detector same-task 3.8 higher", "wrong",
  "repeats the sentence corrected in REPORT.md after pass 2B part 1. Write 'its ActProbe, lookup-table and same-task AUROCs had been within one point of the complete set's (pooled STAC-Single and timer 4–6 points higher)'"),
 ("rounds/02 §4.8", "float32 scores vs float64 threshold produced ties in one masked probe; every earlier number recomputed (unchanged at α = 0.15)", "unchanged", "JOURNAL 19:31; results.tsv row 8 ('recomputed after the float64 fix of 982c7e5 with identical values at alpha 0.15')", "as stated", "match", "not re-derived by the auditor beyond the records cited"),
 ("rounds/02 §5 audit table rows 1, 2A, 2B1, 2B2", "355/321(+1)/27/2/2/2; 163/139/20/2/2/0; 154/142/7/2/1/2; 185/171/11/0/1/2", "counts", "results/audit/round-02.csv (pass column)", "identical", "match", ""),
 ("rounds/02 §5 text", "All wrong, unsupported and imprecise items of passes 1, 2A and 2B parts 1 and 2 are corrected in the report with the auditor's wording", "all", "pass records", "all applied, except pass-2B1 item 10, which the auditor withdrew (its text was right); some STATUS-only items (pass 2A O-029) are outside REPORT.md", "match", "add '(one item of pass 2B part 1 was withdrawn by the auditor)'"),
 ("rounds/02 §5 text", "list of the wrong items (gripper share; arm-A failure 'looks like a success'; 'paused'; π0.5 subset description; 'about 7 per test split'; 'within one point')", "6 items", "round-02.md", "pass 1: 2, pass 2A: 2, pass 2B1: 2 — the six listed", "match", "but §4.7 of this file repeats the sixth (row above)"),
 ("rounds/02 §6", "second noise seed of arm B prepared (scripts/wm_c3_campaign_seed.sh B 1, tags c3Bs1, c3B2) and not run", "prepared", "scripts/wm_c3_campaign_seed.sh; JOURNAL 04:22 [exp-an]", "script present; tags in JOURNAL; no data/c3_campB_nas8_s1", "match", ""),
 ("rounds/02 §7 GPU", "rollout wall time 8.1 h (A), 8.6 h (B), 1.6 h (L), 2.4 h (S), about 1.7 h smokes — about 22 h", "8.1/8.6/1.6/2.4; 22 h", "sum of wall_s in episodes.jsonl; time spans", "8.12 / 8.59 / 1.62 / 2.38 h (spans 3.31+4.82, 8.62, 1.67, 2.43); total with 1.7 h ≈ 22.4 h", "match",
  "L and S ran concurrently (18:39–21:05 and 18:42–20:22), so the GPU was occupied about 20.7 h, not 22; 'about 22 GPU-hours of rollouts, partly concurrent' would be exact. Smoke total not re-derived"),
 ("rounds/02 §7 disk", "49G of the 60 GB cap at the close", "49G", "du -s --si $RUN at 11:06", "49G", "match", "round 3 is writing; value will grow"),
 ("rounds/02 §7 git", "all work on worldmodel, pushed; no file over 50 MB committed", "pushed; ≤ 50 MB", "git status -sb; git rev-list --objects bcdd52d..HEAD", "in sync with origin/worldmodel at 11:06; largest blob 4.7 MB", "match", ""),
 ("rounds/02 §7 running", "tmux wm-c3-campA-s1. Nothing else.", "one session", "tmux ls (names only)", "wm-c3-campA-s1 (11:00), plus the lead's own session w-<run>… and an older '<other-session>' (2026-11-17, not of this run)", "match", "'nothing else' refers to jobs of this run"),
 ("rounds/02 §7 rule checks", "no episode recorded on its GPU 0 enters any number (checked by the audit for both reused sets)", "checked", "round-01 rows (SmolVLA), P2B-H1 rows (π0.5 complete set)", "both checked", "match", ""),
]
rows = [dict(id=f"M0-{i+1:03d}", location=a, quoted_text=b, claimed_value=c, source=d, rederived_value=e, status=f, note=g) for i, (a, b, c, d, e, f, g) in enumerate(R)]
with open(W + "/scripts/audit_r02e_own_rows.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r["status"] for r in rows))
