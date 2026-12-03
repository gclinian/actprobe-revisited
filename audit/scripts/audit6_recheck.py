"""[exp-Audit6] Re-check of the lines changed between dfb370f and c2cc6bd (rounds/06/REPORT.md, predictions.tsv,
results.tsv, results/gpu0_rerun/effect.md): appends rows with part = recheck to results/audit/round-06.csv.
Values: level 2 from scratch/audit6/l2.json / g2g4.json (audit6_l2.py, audit6_g2g4.py); level 1 looked up as noted."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import csv
import json
from pathlib import Path

RUN = Path(_AUDIT_ROOT)
L2 = json.load(open(RUN / "scratch/audit6/l2.json"))
CSV = RUN / "results/audit/round-06.csv"
rows = []


def R(doc, loc, quoted, src, rederived, status, note="", level=1, earlier=""):
    rows.append(dict(document=doc, location=loc, quoted=quoted, source_file=src, source_locator=earlier,
                     rederived=rederived, match=status, note=note, level=level, part="recheck"))


def p(k, d=3, s=False):
    x = L2[k]
    f = (lambda y: f"{y:+.{d}f}") if s else (lambda y: f"{y:.{d}f}")
    return f"{f(x['point'])} [{f(x['init'][0])}, {f(x['init'][1])}]"


RP, PT, RT, EF = "rounds/06/REPORT.md", "predictions.tsv", "results.tsv", "results/gpu0_rerun/effect.md"
R(RP, "L33", "researcher's decision, 2026-11-19 23:28 by the journal", "JOURNAL.md L866", "journal entry 23:28", "match", earlier="A6-074")
R(RP, "L93", "own check ... of 2026-11-19 on the pre-re-run comparison data agreed: 30.9 % against 31.1 %; 0.452 [0.379, 0.509]; 16.9 % [14.7, 19.1] - its intervals are recorded in no file ...; table and bullets below updated 2026-11-21 06:31",
  "git c2cc6bd (06:31:51); results_before_gpu0_rerun/sensor", "labelled as the pre-re-run check (31.1 = snapshot clean value); commit 06:31:51", "match", earlier="A6-016, -017, -018")
R(RP, "L100", "30.9 % (difference -0.1 [-2.1, +2.0])", "results/sensor/N1_failure_rate.csv", f"30.9; -0.1 [-2.1, +2.0]; own {p('N1_fail_clean_matched', 2)}, {p('N1_noisy_minus_clean_matched', 2, True)}", "match", level=2, earlier="A6-020, -021")
R(RP, "L101", "0.448 (difference +0.004 [-0.069, +0.081])", "results/sensor/N3_icc.csv", f"+0.004 [-0.069, +0.081]; own {p('N3_noisy_minus_clean_matched', 3, True)}", "match", level=2, earlier="A6-024")
R(RP, "L102", "0.459 [0.399, 0.509]; difference -0.020 [-0.055, +0.013]", "results/sensor/N4_cross.csv", f"0.459 [0.399, 0.509]; -0.020 [-0.055, +0.013]; own {p('N4_other_noise')}, {p('N4_other_minus_clean_among', 3, True)}", "match", level=2, earlier="A6-026, -027")
R(RP, "L103", "73.0 / 78.8 / 83.2", "results/sensor/N4_replicate_reference.csv", f"72.97 / 78.83 / 83.18 (own {L2['N4_ref_noisy_m1']['point']:.2f} / {L2['N4_ref_noisy_m2']['point']:.2f} / {L2['N4_ref_noisy_m4']['point']:.2f})", "match", level=2, earlier="A6-028")
R(RP, "L104", "69.8 | 69.7 | 70.9", "results/sensor/N5_stac_single.csv", "69.8 / 69.7 / 70.9", "match", earlier="A6-032")
R(RP, "L105", "58.2 / 70.8 | 60.7 / 75.5", "results/sensor/N5_stac_single.csv", "58.2 / 70.8 | 60.7 / 75.5", "match", earlier="A6-034")
R(RP, "L107-108", "126 successes become failures, 127 failures successes; a fresh noise seed on the same scenes: 18.5 %", "results/sensor/N2_same_noise.csv",
  f"126 / 127 (own {L2['N2_counts']['SF']} / {L2['N2_counts']['FS']}); 18.46 (own {L2['N2_fresh_noise_same_scenes']['point']:.2f})", "match", level=2, earlier="A6-036, -037")
R(RP, "L109", "the 0.1 mm displacement had given 15.8 %", "results/perturb/S2_same_noise.csv", f"15.8 (own {L2['S2_flips_vs_level0_100um']['point']:.2f})", "match", level=2, earlier="A6-039")
R(RP, "L109", "the plain re-run on GPU 1 0.0 % (0 of 500)", "results/perturb/S1_rerun_floor.csv (a); own",
  "0 of 500 outcomes differ: campaign-4 0 mm GPU-1 re-run vs the campaign-1 seed-0 recording of the same key (GPU 1: 250 originals, 250 re-runs); noise seed 0, all 500 scenes; = the G2 yardstick. Description correct",
  "match", "outcomes only: 28 of the 500 pairs diverge in their actions (472 bit-identical)", level=2, earlier="A6-039")
R(RP, "L113-114", "slightly above the 0.459 for different seeds (difference +0.063 [+0.013, +0.114])", "scratch/audit6/l2.json N4_same_minus_other_noise",
  f"own {p('N4_same_minus_other_noise', 3, True)} (scene bootstrap; task [{L2['N4_same_minus_other_noise']['task'][0]:+.3f}, {L2['N4_same_minus_other_noise']['task'][1]:+.3f}])", "match",
  "the source is the audit's own computation (my seeds, mean of 10 runs), not a pipeline result file", level=2)
R(RP, "L116-117", "with clean rollouts 0.459 ...; (c) failure rate -0.1 points", "results/sensor N4, N1", "0.459; -0.1", "match", level=2, earlier="A6-043, -046")
R(RP, "L124", "displacement equal to campaign 4's in 1,000 of 1,000 records", "method check (ii)", "1,000 of 1,000 (max |diff| 0)", "match", level=2)
R(RP, "L126-127", "not distinguishable in determinism from the original (difference +0.011 [-0.079, +0.095]) - and it is a different scene", "results/perturb_rep/D1_within.csv",
  f"+0.011 [-0.079, +0.095]; own {p('Q27a_displaced_minus_original_exact', 3, True)}", "match", level=2, earlier="A6-060")
R(RP, "L128", "finished on 2026-11-21 04:02", "campaign8/episodes.jsonl", "last t_end 04:02:20", "match", level=2, earlier="A6-051")
R(RP, "L142-144", "That is not what separates 0.258 from 0.246: the pipeline's estimator without seed 1 gives 0.247; the own check centres ... on their own task rates and normalises differently",
  "own computation", f"pipeline estimator without seed 1 {L2['Q27b_cross_diff_seed_without_seed1']['point']:.3f}; lead estimator {L2['lead_cx']['point']:.3f}", "match", level=2, earlier="A6-059")
R(RP, "L145-146", "about as correlated ... (0.490 against 0.479; a difference of +-0.08 is not excluded)", "results/perturb_rep/D1_within.csv",
  "interval [-0.079, +0.095]: +0.08 inside; -0.08 lies 0.001 outside, i.e. at the printed two-decimal precision [-0.08, +0.10]", "match", "'about +-0.08' would be exact", level=2, earlier="A6-060")
R(RP, "L163-164", "the largest moves are in its comparison columns (57.9 / 69.9 -> 58.2 / 70.8 and 60.5 / 74.7 -> 60.7 / 75.5; flips at 0.1 mm 15.2 -> 15.8 %; plain re-run 0.2 -> 0.0 %)", "rounds/06 §3.1 old vs new",
  "moves: 69.9 -> 70.8 (0.9), 74.7 -> 75.5 (0.8), 15.2 -> 15.8 (0.6), 57.9 -> 58.2 (0.3); then 0.2: 60.5 -> 60.7, 0.2 -> 0.0, and also 31.1 -> 30.9 and 71.1 -> 70.9 (not listed)", "match",
  "the four largest are listed; two of the 0.2-point moves are listed, two are not; 15.2 -> 15.8 is a bullet, not a comparison column", earlier="A6-067")
R(RP, "L164-166", "reports one failed check of four: the record-format comparison", "results/perturb_rep/validation.md; validation_gate.json",
  "SIX checks (1)-(6); one fails: (4) record format ('Verdict: FAIL: 4' names check 4; gate checks {1..6}, only '4': false)", "wrong",
  "'one failed check of six'")
R(RP, "L165-166", "tripped by two provenance fields that the valid-set builder adds to campaign 4's records; the displacement, scene and outcome checks pass", "results/perturb_rep/validation.md (4), (1), (2), (5)",
  "fields only in campaign 4: rerun_of_gpu0, source_dir; (1) scene PASS, (2) displacement PASS, (5) regression incl. outcome PASS (also (3), (6) PASS)", "match")
R(RP, "L174-175", "stages S-B, S-C1, S-C2, S-D, S-E are rebuilt, S-C3 - the SAFE-MLP sweep - is running", "effect.md §4; STATUS.md L44-45", "as written", "match", earlier="A6-069")
R(RP, "L187-188 (§5)", "154 statements - 112 match, 16 wrong, 3 off by one, 12 ambiguous, 3 without a source, 8 not checked (4 of them the open conditions of G3). 102 statements recomputed", "results/audit/round-06.csv (part != recheck)",
  "154 / 112 / 16 / 3 / 12 / 3 / 8; 4 G3 rows; 102 level 2", "match")
R(RP, "L189-192 (§5)", "Q27: 0.490, 0.448, 0.479, +0.011, 0.246, 0.257, latent 0.507; own check's estimator 0.490, 0.258, 0.532; G2: 8 + 4 + 5 = 17 of 4,182 and 0 of 500; G4: 76 of 1,069, 141 of 1,500, 0.245, 0.043, 0.033; every interval end within Monte-Carlo error",
  "round-06.md §3", "as written (one task-interval end at z = 3.04, counted as agreeing in round-06.md)", "match", level=2)
R(RP, "L192-198 (§5)", "method checks passed: 4,000 / 2,000 / 2,500 / 1,500 / 1,500 / 1,000 / 1,500; 1,000 of 1,000; complete; guard-index change affects exactly one file, the GPU-1 episode; not establishable from git ...", "round-06.md §4",
  "as written", "match", level=2)
R(RP, "L199-201 (§5)", "All 16 wrong statements were values of §3.1 ... that the rebuild moved; corrected here, in the outcome of Q26 and in the ledger", "round-06.csv",
  "14 of the 16 were in §3.1; the other 2 were the Q26 outcome cell and results.tsv L26 (the same §3.1 values repeated)", "ambiguous", "'14 in §3.1, 1 in predictions.tsv, 1 in results.tsv' would be exact")
R(RP, "L200-203 (§5)", "Off by one: 04:02, not 04:03. Re-worded: ... Without a source: the intervals of my own check of 2026-11-19", "round-06.csv",
  "as written; the third no-source row (23:27) is not mentioned but is corrected (L33)", "match")
R(RP, "L203-205 (§5)", "the pooled difference 'same-noise flips minus fresh-noise flips at 0.1 mm' is no longer resolved (-3.3 [-6.3, -0.5] -> -2.9 [-6.0, +0.05])", "results/perturb/S2_same_noise.csv; snapshot",
  "-0.033 [-0.0625, -0.0050] -> -0.029 [-0.0595, +0.0005]", "match")
R(PT, "Q26 outcome", "(a) 16.9 % (253 of 1,500; after the rebuild 126 / 127); (b) 0.452 and 0.459 (0.460 before); (c) -0.1 points (-0.2 before)", "results/sensor; snapshot",
  f"253 of 1,500 = 16.87 %; 126 / 127; 0.452, 0.459 (snapshot 0.460); -0.07 -> -0.1 (snapshot -0.2)", "match", level=2, earlier="A6-081")
R(PT, "Q26 verdict", "holds on all three; confirmed after the GPU-0 rebuild (stage S-D, 2026-11-21)", "registered text", "16.9 in 12-22; 0.452, 0.459 >= 0.40; |-0.1| < 4", "match", level=2, earlier="A6-082")
R(PT, "Q27 outcome", "Campaign 8 complete (1,000 of 1,000, all GPU 1; finished 2026-11-21 04:02)", "campaign8/episodes.jsonl", "last t_end 04:02:20", "match", level=2, earlier="A6-085")
R(PT, "Q26 / Q27 hypothesis, prediction, planned_analysis", "(registration columns)", "git show dfb370f / c2cc6bd", "byte-identical in both commits (and to the first commit 25810c0, round-06.md §4)", "match")
R(RT, "L17 description (appended)", "After the re-run of its 1,252 GPU-0 episodes and the rebuild (stage S-D, 2026-11-21): 0.46 / 0.44 / 0.35 / 0.21 / 0.17; flips at 0.1 mm 15.8 % [12.8, 18.8]", "results/perturb S3, S2; own",
  "0.459 / 0.439 / 0.355 / 0.213 / 0.175; 15.80 [12.82, 18.78]; 1,252 GPU-0 keys", "match", "formatting: no separator before 'After' (follows 'results/perturb' directly)", level=2)
R(RT, "L26 description (appended)", "failure rate 30.9 % vs 30.9 %, correlation with clean rollouts of other seeds 0.459, flips 16.9 % unchanged; Q26 confirmed", "results/sensor",
  "30.87 vs 30.93; 0.459; 16.9 (before 16.9)", "match", "the key_metric keeps the pre-rebuild 31.1 as the dated record; the appended note supersedes it", level=2, earlier="A6-107, -108")
R(RT, "L50 description", "finished 2026-11-21 04:02", "campaign8/episodes.jsonl", "04:02:20", "match", level=2, earlier="A6-103")
R(RT, "L50 description (same line, unchanged words)", "A displaced scene is as deterministic as the original and a different scene", "results/perturb_rep/D1_within.csv",
  "difference +0.011 [-0.079, +0.095]; rounds/06 now says 'not distinguishable in determinism'", "ambiguous", "the ledger keeps the wording the report dropped; the commit column (e1614f3, A6-104) is also unchanged", earlier="A6-060, -104")
R(EF, "L23", "903 new + 166 from the GPU check of 2026-11-19 + 1 crash re-run", "campaign6_valid source_dir", "903 campaign6_gpu1 + 166 campaign6_gpucheck + 1 campaign6_rerun_b1 (2026-11-19 15:05)", "match", level=2, earlier="A6-114")
R(EF, "L23", "reference on a healthy card: 1 of 48 successes and 1 of 48 failures changed (a balanced sample, not one rate)", "pi05_campaign6_effect.md L17", "1 / 48 and 1 / 48", "match")
R(EF, "L91", "55.7 [46.2, 64.7] (158 pairs) / 62.2 [51.9, 72.1] (127 pairs)", "rep_pi05_s012/campaign_A4_matched_pairs.csv", "158 / 127 pairs", "match", earlier="A6-130")
R(EF, "L96-97", "33 intervals ... - one of them a pooled row: same-noise flips minus fresh-noise flips at 0.1 mm, -3.3 [-6.3, -0.5] -> -2.9 [-6.0, +0.05], no longer resolved", "results/perturb/S2; snapshot",
  "-3.3 [-6.25, -0.50] -> -2.9 [-5.95, +0.05] points", "match", earlier="A6-134")
R(EF, "L99-101", "about 136 rows of per-task statistics; the count of 314 in compare_S-E.md takes each twice and includes 42 SmolVLA rows; the 20 difference intervals it lists as moving across zero are SmolVLA scene-decomposition contrasts of stage S-C2",
  "headline_S-E.md §5a / §5a'; compare_S-E.md; compare_S-C2_intervals_rep_decomp.csv",
  "136 (= (314 - 42) / 2), 42 and 20 right; the 20 are S-C2 effects (rep_decomp after values identical in S-C2 and S-E in all 5,285 interval rows; the same 20 flips are in compare_S-C2_intervals_rep_decomp.csv). But 314 is NOT in compare_S-E.md: it is the count of headline_S-E.md §5a'; compare_S-E.md reports 5,285 changed / 321 differences / 20 flips (rep_decomp) and 734 / 0 / 0 (each π0.5 directory)",
  "wrong", "source file: headline_S-E.md, not compare_S-E.md", earlier="A6-136")
R(EF, "L108", "the sweep (Q25, stage S-C3) and the π0 row (Q15) are still to come", "G3 registered text", "Q22 removed; Q14 / Q20 / Q5-Q12 / Q16 still not mentioned", "match",
  "the remaining omission is minor (A6-140 partly open)", earlier="A6-140")

with open(CSV) as fh:
    old = list(csv.DictReader(fh))
old = [r for r in old if r["part"] != "recheck"]
cols = ["id", "document", "location", "quoted", "source_file", "source_locator", "rederived", "match", "note", "level", "part"]
for k, r in enumerate(rows, 1):
    r["id"] = f"A6-R{k:02d}"
with open(CSV, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols)
    w.writeheader()
    for r in old + rows:
        w.writerow({c: r[c] for c in cols})
from collections import Counter  # noqa: E402
c = Counter(r["match"] for r in rows)
print(len(rows), dict(c), "level 2:", sum(1 for r in rows if r["level"] == 2))
for r in rows:
    if r["match"] != "match":
        print(r["id"], r["match"], r["document"], r["location"])
