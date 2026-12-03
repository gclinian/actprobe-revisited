# Number audit of Paper B after the GPU-0 rebuild (plus Paper A patches A2 / A3 and `paper/A/SYNC.md`)

[exp-AuditB], 2026-11-21 07:40 (CST). I produced none of the audited numbers and did not write the draft. One row per audited statement in `results/audit/paperB.csv` (columns of `round-08.csv`; `id` P-xxx = row xxx of `results/gpu0_rerun/drafts_patchlist_B.md`, UN = numbers outside the patch list, PA = Paper A patch rows, CS = consistency, PM = pending markers, L2 = level 2). Status: `match`, `wrong`, `off-by-one-last-digit`, `ambiguous` (defensible under one reading, wrong or misleading under another; also used for every re-worded claim that the rebuilt numbers support only partly), `no-source`, `not-checked`. `level` 1 = looked up in the rebuilt result file, 2 = recomputed with own code from valid episode records.

**Ground truth.** The rebuilt files under `results/`, never the patch list. Every patch row was re-derived from the file named in its locator, with own lookup code (no import of `pb_lib.py` / `pb_patchlist_B.py`), and compared with what the *current* draft prints at that place. Rows were mapped from the pre-patch line numbers to the current draft by text (`scripts/auditB_rows.py`; 396 of 399 found by text, the three others, pending rows with an inserted marker, located by hand).

**Data validity (level 2).** Inputs: `data/smolvla_nominal/campaign1_valid` (4,000), `campaign2_valid` (2,000), `campaign4_valid` (2,500), `campaign5` (1,500), `campaign7` (1,500), `campaign8` (1,000), `data/pi05_nominal/campaign6_valid` (1,500). Every record has gpu = '1', 0 errors, 0 duplicate keys. `results/rep_pi05/episodes.csv` names `data/pi05_nominal/campaign6` as source, but its 1,500 campaign outcomes equal the valid set's (0 mismatches); it also holds 22 validation episodes outside the campaign group.

**Scripts** (CPU only, one thread, nice 15, `env/bin/python`), all in `scripts/`: `auditB_rows.py` (row mapping), `auditB_A_lookup.py`, `auditB_A_build.py` (level 1, abstract, introduction, Sections 2–5, 12–14, figure list, pending markers), `auditB_B_s6.py`, `auditB_B_s6b.py`, `auditB_B_s8.py`, `auditB_B_build.py` (Sections 6, 8, 11), `auditB_C_s7.py`, `auditB_C_reword.py`, `auditB_C_build.py` (Sections 7, 9, 10), `auditB_uncovered.py`, `auditB_uncovered_check.py`, `auditB_own_rows.py` (task 2, Paper A, consistency), `auditB_L2_outcomes.py`, `auditB_L2_matched.py`, `auditB_L2_diff.py` (level 2), `auditB_prep.py`, `auditB_build.py` (assembly). Scratch: `scratch/auditB/` (chunk CSVs, `reword_{A,B,C}.tsv`, `pending_check.tsv`, `l2_*.tsv`, `uncovered_all.tsv`).

## 1. Totals

| part | rows | match | wrong | off-by-one-last-digit | ambiguous | no-source | not-checked |
|---|---|---|---|---|---|---|---|
| status block (L1–36) | 2 | 2 | 0 | 0 | 0 | 0 | 0 |
| abstract | 18 | 17 | 0 | 0 | 0 | 0 | 1 |
| introduction / contributions | 20 | 19 | 0 | 0 | 0 | 0 | 1 |
| §4 data | 28 | 28 | 0 | 0 | 0 | 0 | 0 |
| §5 | 38 | 37 | 0 | 0 | 0 | 0 | 1 |
| §6 (Tables F, F4, F7, gate table) | 78 | 76 | 0 | 0 | 1 | 0 | 1 |
| §7 (Table E, event-conditioned table) | 57 | 54 | 0 | 0 | 3 | 0 | 0 |
| §8 (Table F3, curve) | 25 | 24 | 0 | 1 | 0 | 0 | 0 |
| §9 (Table F6, sensor, campaign 8) | 33 | 30 | 0 | 1 | 2 | 0 | 0 |
| §10 (Table F5, π0.5, π0) | 63 | 45 | 0 | 0 | 4 | 0 | 14 |
| §11 (Table D5) | 27 | 26 | 0 | 0 | 1 | 0 | 0 |
| §12 | 2 | 1 | 0 | 0 | 1 | 0 | 0 |
| §13 limitations | 13 | 9 | 0 | 0 | 2 | 0 | 2 |
| §14 | 3 | 2 | 0 | 0 | 0 | 0 | 1 |
| figure list | 13 | 2 | 0 | 0 | 0 | 0 | 11 |
| literature values (one bundled row) | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| Paper A patches A2 + A3 (8 rows) | 8 | 7 | 0 | 0 | 0 | 0 | 1 |
| consistency | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| level 2 (own recomputation) | 43 | 43 | 0 | 0 | 0 | 0 | 0 |
| pending markers | 3 | 1 | 0 | 0 | 2 | 0 | 0 |
| **all** | **476** | **423** | **0** | **2** | **17** | **0** | **34** |

Of these, 401 are patch-list rows (399 rows; P-306 and P-330 split into .a / .b because each bundles a π0 part without its own marker): 355 match, 2 off-by-one-last-digit, 14 ambiguous, 30 not-checked. The 30 not-checked are exactly the patch list's 30 pending rows: 19 π0 and 11 figure rows. 75 further rows: 29 own rows (task 2, Paper A, consistency), 43 level 2, 3 pending-marker rows.

**In one line:** no number of the draft is wrong against the rebuilt files. Two are off by one in the last digit: Table F6 10 mm (8.2 → 8.3) and "59–63" (→ 60–63). Every level-2 point estimate equals its result file. The findings are wording:
- claims that state more than a point-against-interval comparison or the π0.5 GPU note supports;
- a few π0 numbers and in-text figure references without a pending marker;
- one quantity printed with two intervals.

## 2. Every non-match

### off-by-one-last-digit

| id | line | as written | derived, from where |
|---|---|---|---|
| P-258 | L652 (Table F6, 10 mm, disagreement minus own disagreement) | +11.4 [8.2, 14.7] | `results/perturb/S3_different_noise.csv` d_init_lo = 0.08250000000000005 → **8.3**; `perturb/summary.md` also prints 8.3. The other cells of the row match. Not in the patch list's 'new': the patch row printed 8.2 |
| P-243 | L612 | "On all 40 tasks with two seeds the pose regressions reach 59–63" | `results/pre/c1/metrics.csv` subset all, M2 / M2+plan / M3 / M3+plan, signals a and b: 59.68–62.95 → **60–63**. The pre-re-run minimum was 59.89, so the 59 was never a rounding of the file; the patch row marked it 'unchanged (floor of the minimum)' |

### ambiguous

| id | line | text as it stands | derived, from where |
|---|---|---|---|
| P-136 | L390–392 | "at mid-episode the hidden-state probes in their released configuration carry less (−4.7 and −6.1 points; the swept SAFE-MLP is level, below)" | `rep_probes/paired_diff.csv` q .50: SAFE-LSTM −6.1 [−10.6, −1.7] (tasks [−9.4, −3.2]); SAFE-MLP −4.7 [−9.5, −0.1], upper end −0.106 (tasks [−9.6, +0.4], includes 0). Swept SAFE-MLP S1 −0.0 [−4.9, +4.7], S3 −0.5 [−5.4, +4.4]. Holds over scenes, marginally for SAFE-MLP, not over tasks for SAFE-MLP. "below" points the wrong way: the sweep is reported above (L366, L370–382) |
| P-364 | L896–898 | "The monitor alone is not weaker on failures the history did not announce — it stops 91 % of them … saves 42 % of their time, against 55 % in scenes where both earlier attempts failed" | numbers = `rep_decision/summary.md` (b), R1 10 %: 90.9 / 41.9 / 54.6. The numbers contradict the claim: 42 % against 55 % saved, 90.9 against 94.5 % alarmed. The same tension existed before the rebuild (45.4 vs 58.0) |
| P-190 | L507 | misplacement percentile "between the 50th and the 61st … throughout" | holds on the nine offsets of the md table; the full grid `failure_types_t5_event_aligned.csv` (d = −10…+10) gives 50.0–65.5. Claim unchanged by the patch |
| P-218 | L564 | "15 % alarmed successes for every detector" | `failure_types_probes.md` P-T6 realised: STAC 15.0, ActProbe 14.9, SAFE-LSTM 15.0, **SAFE-MLP 13.7** (15 % is the target) |
| P-223 | L568–569 | "By failure type no probe is ahead by more than 0.02" | `failure_types_probes_t4.csv` seed means, K = 10: holds for misplacement, lost object (+0.018), grasp, wrong object, other; fails for articulation_fail (SAFE-LSTM 0.866, SAFE-MLP 0.843 vs 0.721) and carry_no_place (SAFE-MLP 0.662 vs 0.603), 25 failures each |
| P-255 | L634 | §9 source line cites `results/perturb/validation.md` | the file is absent from the rebuilt `results/` (only in `results_before_gpu0_rerun/`) |
| P-262 | L658–659 | "about one per cent of the pixels of the first image change" | 671 of 65,536 px = 1.0 %. Source only in the pre-re-run `validation.md` and `rounds/04/REPORT.md` L93 (scene-image check, not an outcome; not rebuilt) |
| P-296 | L758–760 | "Episodes recorded on the faulting GPU never reproduced bit for bit … first action chunk differed by 0.004–0.035 …, median 0.013" | 0 of 1,069 bit-identical holds (complete re-run). The range and median come from the 166 GPU-0 re-runs of the superseded 262-episode check (`gpu_check/rerun_episodes.csv`: 0.0044–0.0349, median 0.0127). The complete re-run's scene check (`gpu0_rerun/pi05_scene_check.csv`, whole first chunk) gives 0.0034–1.96, median 0.017, with 91 of 1,069 above 0.035 (different metric) |
| P-343 | L843–845 | "for π0.5 a numerical difference of the size of bfloat16 rounding re-draws 7.1 % of the outcomes … so numerical non-determinism is an unlikely cause either" | G4 range 0.14–0.30 holds (0.245). But L760–761 of the same draft says these data cannot separate a rounding-size difference between healthy cards from an effect of the fault; healthy-GPU re-runs changed 2 of 96 (74 of 96 bit-identical) |
| P-375 | L940–943 | "Its outcomes are also far less reproducible: … 7.1 % (76 of 1,069) … 2 of 96 … 0.41 % (17 of 4,182)" | all numbers match (7.1 % [5.7, 8.8]). Drops the caveat of L758–761; π0.5's own healthy-GPU change rate is 2 of 96 = 2.1 % (Wilson [0.6, 7.3]) |
| P-370 | L928 | "Five replicates of 500 scenes were enough here for intervals of ±4–5 points over scenes" | half-widths: correlation ×100 ±5.8 (−6.5 / +5.0), replicate reference m = 1 ±2.9, matched pairs ±4.4 / ±4.6, Table F7 (a) ±3.8. The patch row's own note says 2.9–5.7 |
| P-382 | L974–975 | "no learned probe and no score referenced to a successful rollout of the same scene is above the training-free score" | every selected or released probe is below. The tube score is +3.4 [−2.7, +9.6] and +0.5 at 15 / 25 % (§6, L406), so the sentence holds only with "reliably", as §6 and contribution 2 put it |
| P-306.b | L784–785 | "for the weak π0 checkpoint about an eighth … the checkpoint's below it" | π0 numbers (0.12, pending S-F) without a marker in this sentence |
| P-330.b | L817–818 | "(Pearson on task-centred fractions: 0.17, 0.03, 0.06)" | 0.03 = 0.0327 (SmolVLA × π0.5, final, level 2 equal). 0.17 and 0.06 involve π0 (pending) and carry no marker of their own; the marker before the parenthesis can be read as covering them |
| CS-01 | L421 vs L775 | STAC-Single among same-task rollouts, first quarter: 70.9 [66.9, **74.5**] (Table F7 (a)) and 70.9 [66.9, **74.4**] (Table F5) | same quantity, two bootstraps: `rep_decomp/decomp_smolvla.csv` (a) 70.876 [66.939, 74.481]; `rep_pi05/campaign_P3_level_table.csv` 70.876 [66.854, 74.409]. Each matches its own source |
| PM-01 | L47–48 | abstract: "1,500 each of π0.5 and of a weak π0 checkpoint" | the π0 campaign (campaign3b: 1,073 of 1,500 records on GPU 0, one crash record) is not re-run; no marker. A planned count rather than a result |
| PM-02 | L300, 330, 354, 435, 512, 546, 618, 699, 779–780, 901 | in-text references to Figs. B1–B11 (e.g. L779 "Fig. B10 shows these rows with their intervals") | figures not rebuilt (mtimes ≤ 2026-11-19 18:30); no marker at the references. The figure list and L1021 say so. Same finding as round-07b B-246 for Paper A |

No `wrong`, no `no-source`.

### not-checked (34)

- **π0-dependent patch rows (19: §10 incl. the π0 diagnosis and the 42.4 %, abstract L67, contribution 4 L127, §5 L269, §6 L446–447, §13, §14 L991) and UN-21 (L800, π0 31 / 56 / 76 %).** `results/rep_pi0` holds only `PI0_PENDING.txt`, `summary.md` and a P3 table with pending rows; `rep_decomp/decomp_pi0.csv` is a placeholder; `results/pi0_diag` has no `REBUILT_FROM_VALID.txt`. Each carries a marker, except P-306.b and P-330.b (above).
- **Figure rows (11).** Each carries "[not yet rebuilt: pending re-run, stage S-G]".
- **Others.** UN-18: the π0 fine-tune of 10,000 steps (external configuration). UN-22: literature values. PA-08: Paper A §8.3 item 0 (pending, marker now present; round-07b B-245 fixed).

## 3. Numbers outside the patch list

`scripts/auditB_uncovered.py` tokenised every numeral of L37–1024; the status block and the references were excluded. A token is "covered" when it lies inside the current-draft span of some patch row's text.
- **Tokens:** 1,883 numeric tokens, 1,617 covered, 266 uncovered (`scratch/auditB/uncovered_all.tsv`).
- **Classification** (by hand, line by line):
  - structural: headings, list numbers, section / table / figure references, the figure-list file names, "LIBERO-10";
  - design constants: displacement levels, cut-offs q, budgets, step limits, noise sd, training-set sizes;
  - proposals: §14 "200 episodes", "5–10 tasks × 20";
  - literature values;
  - coverage glitches: a few tokens inside patch rows whose text wraps differently, e.g. the "63" of "59–63", which is patch row P-243;
  - result-bearing: what remains.
- **Checks:** every result-bearing uncovered number was checked, so no sampling was needed (they are fewer than 60). They form 20 rows:

| id | line | number(s) | check | status |
|---|---|---|---|---|
| UN-01 | L47–48 | 1,500 image noise / 1,500 re-planning / 1,500 π0.5 / 500 scenes | campaign7 / campaign5 / campaign6_valid: 1,500 each, all gpu '1' | match (π0 part: PM-01) |
| UN-02 | L217 | failures run 22–50 policy calls | failed n_calls: Spatial 22, Object 28, Goal 30, LIBERO-10 50 | match |
| UN-03 | L224 | re-run of all 500 seed-0 episodes | S1 n = 500 | match |
| UN-04 | L248 | 2,880-dimensional hidden state | npz `emb` (K, 2, 4, 960); hs = row 0, 3 × 960 (`e3_features.py`) | match |
| UN-05 | L284 | fixtures re-drawn 1–20 mm away | `rep/episodes.csv` campaign 1 in_E = 0 (250): 1.17–19.69 mm | match |
| UN-06, UN-09, UN-15 | L328–329, L415, L965 | 188 / 244 / 68 of 500 | `rep_decomp/summary.md` L57 | match |
| UN-07, UN-08 | L346, 356, 360, 387 | 1,190 pairs in 188 scenes; 815 | `rep/A4_matched_pairs.csv` (815 in 151 scenes) | match |
| UN-10 | L594 | 2,750 episodes | `pre/summary.md` L8 | match |
| UN-11 | L640 | 2,500 episodes, no failed run | `perturb/S0_status.csv` errors 0 | match |
| UN-12, UN-13 | L675, L832 | 1,500 episodes each | `sensor/N0_status.csv`, `replan/S0_status.csv` | match |
| UN-14 | L900 | validation parts hold about 240 attempts | 16 % of 500 scenes × 3 later attempts (`rep_decision/summary.md` L11) | match |
| UN-16 | L546 | intervals of about ±6 points | STAC-Single k = +1 [57.6, 70.3], band z [54.8, 68.7] → ±6.4 / ±7.0 | match |
| UN-17 | L397 | ties within 10⁻⁶ | `own/twins.md` L3 | match |
| UN-18 | L742 | π0 fine-tune of 10,000 steps | external configuration | not-checked |
| UN-21 | L800 | π0 31 / 56 / 76 % | pending, marker L801 | not-checked |
| UN-22 | various | published values, Gunukula, Soddy, STAC 32–256 | literature; 87.3 = mean(90, 96, 92, 71) checked | not-checked |

None fails. (Two further uncovered π0 rows, the 42.4 % and the π0 diagnosis, are patch rows P-291 / P-292 and are counted there.)

## 4. Pending markers

31 markers were checked over the whole draft (`scratch/auditB/pending_check.tsv`).
- **Correctly placed:** every marked number depends on something not rebuilt:
  - `results/rep_pi0`: `PI0_PENDING.txt`; P3 rows "pi0: NOT YET RE-RUN";
  - `rep_decomp/decomp_pi0.csv`: a placeholder;
  - `results/pi0_diag`: no `REBUILT_FROM_VALID.txt`; the `data/pi0_nominal/*_gpu1` sets have 0 keys;
  - figures: all files in `paper/figures` are dated ≤ 2026-11-19 18:30.
- **Final numbers:** no final number carries a marker. The SAFE-MLP sweep markers were removed after stage S-C3 was rebuilt (07:14), and the sweep values equal `rep_probes_sweep/test_results.csv` (−2.0 [−6.9, +2.9] / −0.0 [−4.9, +4.7]; S3 −3.1 / −0.5; per fold −1.0 / −1.6 and −2.2 / −0.5).
- **Pending numbers without a marker:**
  - L784–785 (P-306.b, π0 "about an eighth … below it");
  - L817–818 (P-330.b, π0 Pearson 0.17 / 0.06);
  - L47–48 (PM-01, π0 rollout count in the abstract);
  - the in-text figure references (PM-02).
- **Patch list "new" text:** P-377 (L943) still says "0.21" for π0.5. The draft correctly prints the rebuilt 0.24.

## 5. Consistency

**Inside Paper B.** I compared every quantity printed in several places (abstract, contributions, sections, tables, limitations, §14):
- 60.7 / 75.5 (1,190 / 815);
- 70.9 → 60.7, 84.3 → 75.5, 46–59 % / 19–26 % (shares 46.4–58.6 / 19.0–25.7);
- 0.48 [0.41, 0.53] = 0.479 [0.414, 0.529];
- 74.0 [70.8, 76.5] / 80.2 / 83.1 / 84.6 / 84.8;
- 0.44 / 0.35 / 0.21 / 0.17, 0.46, 0.49, 0.25 = 0.246;
- 16 / 17 / 18.5–18.7 %; 59–61 / 55–61; 61.3 / 65.5 / 58.8 / 62.9;
- 0.24 [0.14, 0.34] = 0.245 [0.136, 0.339]; 0.04 [−0.04, 0.16]; 62.2 [51.9, 72.1]; 55.7; 59.9 [53.9, 65.1];
- 90.6 % / 91 %; 9.4 % (141 of 1,500); "almost half" / "half" (68 of 141 = 48 %);
- 12.4 [+9.6, +15.1] / "12 points";
- 12 / 36 / 39 and 25 / 36 / 39; 7–10 %; 60–69 / 52–67; 85–92 / 86–90 / 71–76;
- 7.6 / 58.2, 12–13 % / 44–46 %; 0.47; 0.45; 32.8 % / 67.2 %, 29.2 % / 70.8 %; 158 / 127; the probes' F4 differences.

All agree except CS-01: Table F7 prints 70.9 [66.9, 74.5], Table F5 prints [66.9, 74.4] for the same quantity. Minor: §7 L529 gives 11.8 [7.8, 16.0] (`event_conditioned.md`). The probes file `failure_types_probes.md` gives [8.0, 15.9] for the same excess; the draft prints that interval only once, so this is not a draft inconsistency.

**Paper A patches A2 / A3 (8 rows, PA-01…08):** 7 match, 1 not-checked (pending).
- Re-run floor: 500 / 489 / 472, 28 differing (KITCHEN 10 + 5 + 5 + 8), median call 13, proprio and simulator state identical in 28 of 28.
- Plain re-run: 73.45.
- π0.5: 158 pairs at q .25 / 127 at q .50; "cannot be resolved": 59.9 − 55.7 = 4.2 inside [46.2, 64.7].
- Sweep: S1 global −2.02 [−6.87, +2.86] / −7.6e-18 [−4.91, +4.74]. The "−0.0" is an exact zero with a float sign.
- Markers removed where stated; the status block agrees with the files.
- One observation: in Paper A L1039–1041 the π0 marker "(−4.2)" stands after the next clause, not at the −4.2.

**`paper/A/SYNC.md`.** Every shared number of its table appears with the rebuilt value in both drafts. I grepped both drafts for each value and for the stale pre-rebuild values 60.5, 74.7, 71.1, 84.6, 903, 31.3, 21.5 / 12.4 %, 499 / 477, median 16, 73.7, 69.8, 53.0, 29.4, 71.2, 76.0, 87.2, the old shares and the old sweep values. None remains in Paper B. In Paper A the only hits are released-data cells of Sections 5, 6 and 8, which are not shared numbers. The shared numbers checked:
- Table F7 and the shares;
- matched pairs and probe differences (−1.5 / −2.3 / −3.4 / −2.9; −1.5 / −0.7 / −4.7 / −6.1);
- the sweep; 902; 31.2 / 21.4 / 12.6 / 7.0 %;
- the re-run floor; 73.5; 69.9 / 48.1 / 51.1;
- the twin gate 66 % at 8 % vs 34 %; 54.1 % at 9.2 % / 32.4 % at 2.7 %;
- 158 / 127; −10.3; ±4–5.

SYNC's statement "the two drafts now agree on every shared number" holds for the rebuilt numbers. The π0 parts are pending in both.

## 6. The 49 re-worded claims

Verdicts after my level-2 difference interval for P-034 / P-323. In the CSV, a claim that is only partly supported is `ambiguous`.

**49 claims: 43 supported, 6 partly, 0 not.**

| id | line | claim | supported | evidence |
|---|---|---|---|---|
| P-001 | L33 | campaign 8 reported in Section 9 | yes | D0 1000/1000; paragraph L703-712 |
| P-002 | L35 | both re-located values located and rebuilt | yes | 51.060 and 36.0 % at 3.6 % found where stated |
| P-003 | L45-47 | 12,500 SmolVLA rollouts incl. 1,000 campaign-8 replicates | yes | valid-record counts 4,000+2,000+2,500+1,000+1,500+1,500; all gpu 1 |
| P-004 | L50-53 | about half (46-59 %) / a fifth to a quarter (19-26 %) | yes | shares 46.4 / 48.9 / 54.6 / 56.8 / 58.6 % (q .25) and 19.0 / 23.8 / 24.5 / 25.7 / 25.7 % (q .50); 26 % is a shade over a quarter |
| P-012 | L64-66 | displaced-scene replicates agree as much as exact replicates (0.49) but with the original only at 0.25 | yes | D1 0.490 vs exact 0.479, diff +0.011 [-0.079, 0.095] (incl. 0: 'as much as' is the not-resolved reading); D2 0.246 [0.175, 0.305], (ii) - among -0.233 [-0.302, -0.169] |
| P-020 | L102-105 | as abstract | yes | as P-004 |
| P-024 | L113-114 | released hidden-state probes reliably below STAC at mid-episode | yes | -4.724 [-9.458, -0.106], -6.094 [-10.584, -1.709]: both exclude 0 (SAFE-MLP's upper end only 0.1 below 0); the sweep-selected SAFE-MLP is -0.0 [-4.9, +4.7], so the statement is correctly restricted to the released configuration |
| P-034 | L127-128 | about equally well in the first quarter; at mid-episode π0.5's 62.2 % [51.9, 72.1] is below SmolVLA's 75.5 % | yes | AUDITOR, level 2 (`auditB_L2_diff.py`): π0.5 − SmolVLA = −5.0 [−14.7, +5.5] at q .25 (includes 0: 'about equally well') and −13.3 [−24.1, −2.7] at q .50 (paired over the 500 common scenes; independent resampling [−23.6, −2.7]): 'is below' holds. The draft's own evidence (π0.5 interval vs SmolVLA point) is the weaker comparison; print the difference. Fork note: first quarter: 60.7 / 55.7 [46.2, 64.7] / 60.0 (pending) - fine. Mid-episode: π0.5's interval excludes SmolVLA's point 75.5, but SmolVLA's own interval [70.8, 80.0] overlaps π0.5's (70.8-72.1); no interval of the difference exists in the result files (pairs from different policies, independent scene resamples). 'is below' states a resolved difference that only a point-vs-interval comparison supports; L808-809 says the same more carefully ('an interval that excludes SmolVLA's value') |
| P-037 | L131-133 | (SAFE-LSTM 86-90, SAFE-MLP 71-76) replaces 'hidden-state probes 74-83' | yes | R2 k=1-3 label def.: SAFE-LSTM 85.8-89.8, SAFE-MLP 71.0-75.6; the action-based 85-92 holds for tce/tce_rm/stac/ActProbe (band-z and percentile variants reach 92.6/92.8) |
| P-059 | L244 | 29.2 % for noise seed 0 alone (one value) | yes | campaign 1 seed 0 146/500 = 29.2; campaign 4 level 0 = 29.2 (valid records) |
| P-128 | L376-377 | swept SAFE-MLP 2.0 below / level at mid-episode, both inside their intervals; SAFE's rule −3.1 / −0.5 | yes | S1 −2.0 [−6.9, +2.9], −0.0 [−4.9, +4.7]; S3 −3.1 [−8.2, +1.9], −0.5 [−5.4, +4.4]: all include 0 |
| P-130 | L380-382 | 12 configs: 55.2–61.4 %, two above by ≤ 0.7; 71.0–76.4 %, two above by ≤ 1.0 | yes | transparency_test_all_configs.csv: exactly these |
| P-134 | L388-389 | released probes: none reliably above; only SAFE-MLP / SAFE-LSTM at q .50 exclude zero (below) | yes | paired_diff.csv seed_mean; no window has a probe reliably above STAC. Not mentioned: at q .35 three probes are also reliably below |
| P-135 | L390 | SAFE-MLP's lead does not replicate (−3.4 released, −2.0 swept) | yes | twin lead +0.7; matched pairs −3.4 [−7.9, +1.1], S1 −2.0 [−6.9, +2.9] |
| P-136 | L390-392 | at mid-episode the hidden-state probes in their released configuration carry less (−4.7, −6.1); swept SAFE-MLP level | partly | Released config, scene intervals: SAFE-MLP −4.7 [−9.5, −0.1] (upper end −0.106, marginal; over tasks [−9.6, +0.4] includes 0), SAFE-LSTM −6.1 [−10.6, −1.7] (tasks [−9.4, −3.2]). Swept SAFE-MLP: S1 −0.0 [−4.9, +4.7], S3 −0.5 [−5.4, +4.4] – level, so 'less' is a property of the released configuration only (the sentence says so). Robust for SAFE-LSTM, borderline for SAFE-MLP; '(… level, below)' points to text that is above (L370-382) |
| P-138 | L395 | near misses 55.2 [49.7, 60.7], an interval that includes chance | yes | twins.md all40 T3 |
| P-157 | L432 | a quarter at mid-episode (34.3 → 25.5) | yes | share lost 25.7 % (first quarter 48.9 % = 'half') |
| P-159 | L434-435 | share lost 46–59 % / 19–26 %; SAFE-MLP's mid-episode difference no longer excludes zero | yes | q .25: 46.4–58.5; q .50: 19.0–25.7; SAFE-MLP b−c q .50 −5.1 [−10.1, +0.1] |
| P-202 | L525-526 | lost-object pre-event excess +11 [+0.4, +22], 'an interval that excludes zero' | yes | t6c stac_single lost_object g=1: +10.54 [+0.44, +22.26]; lower end > 0 (barely; at g = 2 the interval [-1.4, +20.5] includes zero). Grasp +16.29, misplace +11.50 signs and integers right |
| P-214 | L549-550 | failures vs all successes: action-based 85-92, SAFE-LSTM 86-90, SAFE-MLP 71-76 | yes | B_reference R2 k=1-3: tce/tce_rm/stac/full/feat_only 85.37-92.27; safe_lstm 85.80-89.83; safe_mlp 71.01-75.62. SAFE-LSTM now inside the action-based range, as the sentence implies by naming it separately |
| P-223 | L568-569 | 'By failure type no probe is ahead by more than 0.02' | partly | true for the two types it lists (misplace: all probes below STAC 0.597; lost object: ActProbe 0.653 vs 0.635 = +0.018) and for grasp / wrong object / other; false for articulation_fail (SAFE-LSTM 0.866, SAFE-MLP 0.843 vs 0.721) and carry_no_place (SAFE-MLP 0.662 vs 0.603), 25 failures each (failure_types_probes_t4.csv, K=10, seed means) |
| P-242 | L611-612 | replicate targets add about three points for pose models (+2.2 to +3.4; one of five intervals excludes zero), about one for the others | yes | diffs.csv b−a: pose 2.22–3.36, only M1+plan [+0.07, +6.45] excludes 0; M4w +1.0, M6 +1.0 |
| P-248 | L619-620 | two to three and a half points per doubling (+2.1, +2.7, +3.5), without flattening | yes | gains 2.13, 2.68, 3.49 – increasing; every value inside the range |
| P-252 | L625-626 | four to six doublings away | yes | 13.31 / 3.49 = 3.8 to 13.31 / 2.13 = 6.3 doublings |
| P-255 | L634 | Section 9 source line adds perturb_rep/summary.md | partly | results/perturb_rep/summary.md exists; the same line cites results/perturb/validation.md, which is absent from the rebuilt results/ (only in results_before_gpu0_rerun/) |
| P-264 | L660-661 | new noise seed flips 18.7 %; paired difference −2.9 [−6.0, +0.1], 'includes zero' | yes | S2 100 um dis_minus_fresh −0.029 [−0.0595, +0.0005]: includes zero; sign negative (displacement flips fewer than a new seed); '+0.1' is a tie (0.05) rounded up |
| P-283 | L703-712 | campaign-8 paragraph | yes | D1 0.490 [0.413, 0.558] vs exact 0.479 [0.414, 0.529], difference +0.011 [−0.079, 0.095] includes zero ('as high as' = not distinguishable, supported); D2 0.246 [0.175, 0.305]; D3 rho 0.507 [0.380, 0.618], rho² = 0.257 ('about a quarter of their variance'; interval of rho² 0.14-0.38); Q27 ranges (a) 0.40-0.55, (b) 0.17-0.27 from predictions.tsv / rounds/06 §3.2: both point estimates inside, upper end of (b)'s interval 0.305 > 0.27 as stated. 1,000 episodes, displacement equal to campaign 4 in 1,000/1,000 (D0) |
| P-286 | L725 | rep_pi0 source line marked pending | yes | results/rep_pi0/PI0_PENDING.txt: π0 not yet re-run (S-F) |
| P-287 | L726 | π0.5 rebuilt 05:46 from the valid set, 1,500 episodes, all GPU 1 | yes | rep_pi05/REBUILT_FROM_VALID.txt stage S-E finished 05:46:18, campaign6 -> campaign6_valid 1500/1500; GPU of each record is a level-2 item |
| P-288 | L728-729 | pointer to pi05_campaign6_effect.md | yes | file exists, describes the complete re-run of 1,070 keys |
| P-295 | L752-758 | π0.5 data note: 1,070 / 430 keys; 76 of 1,069 (7.1 % [5.7, 8.8]); 43/986, 33/83; 2 of 96; 0.41 % (17 of 4,182); 8.7 -> 9.4 % [8.0, 11.0] | yes | pi05_campaign6_effect.md, g0e_G4_numbers.md, effect.md all give these values. Caveat: '2 of 96' is a balanced sample (1/48 successes, 1/48 failures), not a rate comparable to 7.1 %; effect.md says so, the draft does not |
| P-296 | L758-763 | 'never reproduced bit for bit … first chunk differed by 0.004–0.035, median 0.013'; π0.5 depends on numerical details far more than SmolVLA (7.1 vs 0.41 %) | partly | bit-identical 0 of 1,069 (pi05_campaign6_effect.md) holds for the complete re-run; the 0.004-0.035 / 0.013 come from the 166 GPU-0 re-runs of the superseded 262-episode check (gpu_check/rerun_episodes.csv first_diff_norm_maxabs 0.0044-0.0349, median 0.0127); the complete re-run's scene check (whole first chunk) gives 0.0034-1.96, median 0.017, 91 of 1,069 above 0.035. 7.1 vs 0.41 % holds |
| P-306 | L783 | π0.5 scene share 'about a quarter' (0.245 [0.136, 0.339]) | yes | campaign_A1_icc pooled 0.2445 [0.1360, 0.3394]. Same sentence: 'π0 checkpoint about an eighth' carries no pending marker |
| P-307 | L785-786 | 'rests on few failures, almost half of them in one task' | yes | campaign_F_failures_per_task: 68 of 141 = 48 % in KITCHEN_SCENE8; 141 failures in 1,500 episodes |
| P-310 | L787-788 | without the moka-pot task 0.23 [0.09, 0.34], 'about as high' | yes | pb_pi05_checks.txt (a) 0.228 [0.091, 0.338] vs pooled 0.245 and KITCHEN_SCENE8 0.274: overlapping, 'about as high' fair (level 1 on the txt; level 2 separately) |
| P-315 | L795-796 | π0.5 replicate 'slightly ahead, within the intervals' (62.2 vs 59.9) | yes | P3: 62.2 [56.8, 67.0] vs 59.9 [53.9, 65.1]; point ahead by 2.3, intervals overlap; no paired difference in any file, the sentence claims none |
| P-317 | L797-799 | conditional failure 4.4 / 29 / 63 %; −2.5 [−3.7, −1.2] / +8.9 [−0.4, +17.9] / +29.9 [+11.2, +43.9]; after one includes zero, after two excludes | yes | pb_lead_check_pi0.txt 'all three choices' lines: 4.4 / 29.1 / 62.9; intervals as printed; 'after one includes zero' (−0.4) and 'after two excludes it' (+11.2) correct; signs right. Note: target counts 1,280 / 158 / 62 |
| P-323 | L806-809 | 'similar size in the first quarter, but not at its middle'; π0.5 62.2 [51.9, 72.1] 'an interval that excludes SmolVLA's value' | yes | AUDITOR, level 2: as P-034 (difference −13.3 [−24.1, −2.7] at mid-episode excludes zero). Fork note: literal statement true (72.1 < 75.5) and the first-quarter values 60.7 / 55.7 [46.2, 64.7] are not distinguishable. But the test compares π0.5's interval with SmolVLA's point estimate; SmolVLA's own interval [70.8, 80.0] overlaps [51.9, 72.1], no result file has an interval for the difference, and over tasks π0.5's interval is [50.7, 81.6] (headline_S-E.md), which includes 75.5. A normal approximation from the two scene intervals (difference 13.3, SE ~5.7) would exclude zero, so the claim is probably right but its stated evidence is the wrong comparison |
| P-336 | L825 | failure types of SmolVLA and π0.5 agree no more than chance, kappa 0.09 [−0.02, 0.21], 'intervals including zero' | yes | P2_type_agreement kappa 0.0913 [−0.0240, 0.2063] |
| P-343 | L843-845 | 'for π0.5 a numerical difference of the size of bfloat16 rounding re-draws 7.1 % of the outcomes'; scene share inside the G4 range | partly | G4 range 0.14-0.30 holds (0.245). But L760-761 of the same draft says these data cannot tell a rounding-size difference between healthy cards from an effect of the fault; the healthy-GPU re-runs changed 2 of 96 and were 74 of 96 bit-identical. Attributing the 7.1 % to rounding-size differences claims more than the data note allows |
| P-356 | L883-885 | R3 − R1b: +20.1 saved while stopping 1.2 more successes (interval [−0.9, +3.4]) | yes | Δ lost interval includes 0 and is printed as such; no resolved claim made |
| P-357 | L885 | R4 − R1b +23.6 at 3.5 more lost successes ([+0.7, +6.2]) | yes | scene interval excludes 0 (task interval [−0.7, +7.2] does not; not claimed) |
| P-358 | L887-889 | all five attempts: +12.4 saved at 0.7 points MORE lost successes ([−0.5, +2.0]) (sign changed from −2.0) | yes | C2 (ii-a) R3: +12.4 [+9.6, +15.1], Δ lost +0.70 [−0.53, +2.00]; the new sign is printed and the interval includes 0. The following '3.0 points *more*' (ii-b, +3.0 [+1.9, +4.2]) keeps an emphasis that was written as a contrast to the old negative (ii-a) term – now both are 'more'; harmless |
| P-361 | L891 | baseline gate + monitor OR timer stays within the budget on held-out scenes: 8.8 % | yes | C2 (i) R1b 10 %: 8.8 [6.8, 11.0] – point within 10 %, interval crosses it |
| P-371 | L928-929 | three replicates give ±6-10 points [π0 part pending] | yes | π0.5 [0.136, 0.339] -> ±10; the ±6 end is π0's and carries the marker |
| P-372 | L935-936 | π0.5 scene share half as large | yes | 0.2445 / 0.4793 = 0.51 |
| P-375 | L940-943 | π0.5 outcomes far less reproducible: 7.1 % (76 of 1,069) vs healthy-GPU 2 of 96 vs SmolVLA 0.41 % | partly | numbers right. 7.1 % [5.7, 8.8] vs SmolVLA 0.41 % [0.25, 0.65] under the same GPU-0 -> GPU-1 procedure supports 'far less reproducible than SmolVLA'; but π0.5's own healthy-GPU re-runs changed 2 of 96 = 2.1 % [Wilson 0.6, 7.3], and Section 10 (L758-761) says these data cannot tell a rounding-size difference between healthy cards from an effect of the fault; the limitation sentence omits that caveat and reads as a property of the policy |
| P-386 | L993 | displaced-scene replicates done | yes | campaign 8 complete (D0) |
| P-399 | L1021-1022 | no figure rebuilt; Figs. B1-B11 show pre-re-run values | yes | every paper/figures file and figures/data file dated <= 2026-11-19 18:30 |

## 7. Level 2: own value vs result file vs draft

Estimators, read in the pipeline scripts and re-implemented, not imported:
- **Correlation:** pooled within-task pairwise ICC, task rate re-estimated in each resample (`rep_analysis.py` `icc_all`).
- **Replicate reference:** exact average over m-subsets, same-task AUROC (`rep_analysis.py` `section_A2`).
- **Matched pairs:** STAC-Single = cumulative temporal chunk error on `chunks_env` (r = replan), running max at call ceil(q·500/replan) − 1, success still running, ties ½ (`rep_features.py` / `ownaudit_extra.py` `feats`, `rep_analysis.py` `build_pairs` / `pair_stats`).
- **F6:** S2 / S3 / S4 of `perturb/summary.md`. **Campaign 8:** D1–D3 of `perturb_rep/summary.md`.
- **Spearman:** Fisher-pooled over tasks, weight n − 3 (`rep_pi05_analysis.py` P2).
- **Reliabilities, corrected correlation, conditional rates, moka-pot split, symmetric gate, paired fixture-shift form:** the definitions in `lead_check_pi0.py`, `pb_pi05_checks.py`, `pb_reps_paired.py`, implemented independently.
- **Bootstrap:** own RNG, scenes resampled within task, B = 2,000 (1,000 for some AUROCs).

Every point estimate equals the file at the printed precision. Intervals agree within Monte-Carlo error. The largest deviations:
- fixture-shift paired form +5.0: own [+1.2, +9.0] vs pb [1.4, 8.6];
- π0.5 conditional differences: own [−0.5, +17.4] / [+10.5, +43.6] vs [−0.4, +17.9] / [+11.2, +43.9];
- campaign 8: D1 own upper end 0.550 vs 0.558; difference [−0.074, +0.091] vs [−0.079, 0.095].

| quantity | own | result file | draft (line) |
|---|---|---|---|
| records used, gpu check | c1 4000, c2 2000, c4 2500, c5 1500, c7 1500, c8 1000, pi0.5 1500: every record gpu '1', 0 errors, 0 duplicate keys | - | - (-) |
| SmolVLA rollouts total | 12,500 = c1 4,000 + c2 2,000 + c4 2,500 + c8 1,000 + c7 (image noise) 1,500 + c5 (re-planning) 1,500 | - | 12,500 (L45-47) |
| c1 episodes / failures; per-task range | 4,000 / 722; 0-95 % | 722 of 4000 | 4,000 / 722; 0-95 % (L213-214) |
| suite failure rates c1 (10 / Spatial / Goal / Object) | 31.2 / 21.4 / 12.6 / 7.0 % (success 68.8 / 78.6 / 87.4 / 93.0) | same | 31.2 / 21.4 / 12.6 / 7.0; 78.6 / 93.0 / 87.4 / 68.8 (L214, L230) |
| exact-replicate set E | 2,750 episodes, 902 failures (32.8 %); 250 cells x5 + 250 x6; membership = rep/episodes.csv in_E exactly (2750 common, 0/0 extra), outcomes 0 mismatches | 2750 / 902 | 2,750 / 902; 32.8 % (L222, L244, L770) |
| LIBERO-10 seed-0 failure rate | 29.2 % (146/500); c4 level 0 29.2 % | 29.2 | 29.2 % (L244, L650) |
| scenes: 5-replicate k=0 / k=5; never / mixed / always | 162 / 23 of 250; 244 / 188 / 68 | same | 162 / 23; 244 / 188 / 68 (L271, L328, L415) |
| SmolVLA within-scene ICC (exact replicates) | 0.4793 [0.418, 0.528] (B=2000 own seed) | 0.479294 [0.414, 0.529] | 0.48 [0.41, 0.53]; 0.479 [0.414, 0.529] (L58, L266, L707, L772) |
| per-task ICC range | 0.338-0.654 | 0.338-0.654 | 0.34-0.65 (L266) |
| replicate reference m=1..5 | 73.99 / 80.17 / 83.05 / 84.64 / 84.79; m=1 [71.0, 76.3] (1000 draws) | 73.99 / 80.17 / 83.05 / 84.64 / 84.79; [70.8, 76.5] | 74.0 / 80.2 / 83.1 / 84.6 / 84.8; [70.8, 76.5] (L59, L117, L293, L309-310, L604) |
| F6 failure rates 0/0.1/1/3/10 mm | 29.2 / 28.6 / 29.2 / 28.6 / 32.4 | same | same (L650) |
| F6 ICC cross with other-noise rollouts | 0.459 / 0.439 / 0.355 / 0.213 / 0.175; among s2-5 0.494 | 0.459 / 0.439 / 0.355 / 0.213 / 0.175; 0.494 | 0.46 / 0.44 / 0.35 / 0.21 / 0.17; 0.49 (L60, L117-118, L651, L690-695) |
| F6 cross - among | -0.035 / -0.054 [-0.118, 0.007] / -0.139 [-0.211, -0.073] / -0.281 [-0.370, -0.190] / -0.319 [-0.400, -0.236] | -0.035 / -0.054 [-0.122, 0.009] / -0.139 [-0.212, -0.071] / -0.281 [-0.368, -0.196] / -0.319 [-0.406, -0.238] | -0.03 [-0.10, 0.02] / -0.05 [-0.12, 0.01] / -0.14 [-0.21, -0.07] / -0.28 [-0.37, -0.20] / -0.32 [-0.41, -0.24] (L691-695) |
| F6 d = D - DE (points) | +1.17 / +0.97 / +4.87 / +9.27 / +11.37 | +1.2 [-0.9,3.4] / +1.0 [-1.1,3.3] / +4.9 [2.4,7.5] / +9.3 [6.2,12.4] / +11.4 [8.3,14.7] | +1.2 [-0.9, 3.4] / +1.0 [-1.1, 3.3] / +4.9 [2.4, 7.5] / +9.3 [6.2, 12.4] / +11.4 [8.2, 14.7] (L652) |
| F6 same-noise flips | 0.0 / 15.80 [12.8, 18.8] / 20.40 / 25.00 / 27.20 %; 0.1 mm S->F 38, F->S 41 | same (S2) | 0.0 / 15.8 [12.8, 18.8] / 20.4 [17.0, 23.8] / 25.0 [21.4, 28.6] / 27.2 [23.6, 30.8]; 38 / 41 (L654, L659-660) |
| F6 fresh noise seed | 18.70 % [16.4, 21.1]; 0.1 mm - fresh -2.90 [-6.0, +0.1] | 18.7 [16.4, 21.1]; -2.9 [-6.0, 0.1] | 18.7 [16.4, 21.1]; -2.9 [-6.0, +0.1] (L655, L661) |
| F6 replicate reference m=1 / m=4 | 73.45/83.80, 73.61/83.02, 68.37/76.53, 61.33/65.48, 58.83/62.89 | 73.5/83.8, 73.6/83.0, 68.4/76.5, 61.3/65.5, 58.8/62.9 | same (L653, L312-313) |
| flips by scene type | 0.1 mm: never 5.1 (fresh 3.5), always 15.5 (fresh 14.3); 3 / 10 mm never 12.8 / 16.7, always 35.7 / 32.1 | - | 5.1 / 15.5 (3.5 / 14.3); 12.8-16.7; 32-36 (L665-668) |
| re-run floor same outcome | 500 of 500 | 500 | 500 (L225) |
| fixture shift paired form, shifted / control | +5.00 [+1.2, +9.0] / +0.00 [-3.6, +3.4] | +5.0 [+1.4, +8.6] / +0.0 [-3.6, +3.6] | +5.0 [1.4, 8.6] (L286) |
| fixture shift correlations (shifted) | exact pairs 0.521, with seed 1 0.289; disagree 12.72 / 18.72 % | 0.523 / 0.287 (lead_check_reps); 12.7 / 18.7 (A3) | 0.29 against 0.52; 18.7 vs 12.7 (L284-285) |
| campaign 8 D1 within displaced | 0.4901 [0.413, 0.550] | 0.490 [0.413, 0.558] | 0.490 [0.413, 0.558] (L706, L64) |
| campaign 8 displaced - original exact | +0.011 [-0.074, +0.091] | +0.011 [-0.079, 0.095] | +0.011 [-0.079, 0.095] (L707) |
| campaign 8 D2 (ii) cross, different seed | 0.2459 [0.176, 0.301] | 0.246 [0.175, 0.305] | 0.246 [0.175, 0.305]; 0.25 (L707, L65) |
| campaign 8 D3 latent | 0.5074 [0.378, 0.616] | 0.507 [0.380, 0.618] | 0.507 [0.380, 0.618] (L708) |
| pi0.5 episodes / failures / success | 1,500 / 141 / 90.60 % | 141 of 1500 | 90.6 %; 9.4 % (141 of 1,500) (L66, L737, L770) |
| pi0.5 re-run effect | 76 of 1,069 comparable GPU-0 keys changed (43 of 986 S->F, 33 of 83 F->S); all 76 originally GPU 0; original failure rate 8.74 % | - | 76 of 1,069; 43 of 986; 33 of 83; 8.7 % -> 9.4 % (L755-758) |
| pi0.5 within-scene ICC | 0.2445 [0.132, 0.344] | 0.2445 [0.136, 0.339] | 0.24 [0.14, 0.34]; 0.245 [0.136, 0.339] (L67, L124, L772, L783) |
| pi0.5 without moka-pot task | 0.2284 [0.094, 0.343]; 1,350 eps, 73 failures | 0.228 [0.091, 0.338] | 0.23 [0.09, 0.34]; 73 in 1,350 (L125, L787-788) |
| pi0.5 moka-pot task alone | 0.2737 [0.088, 0.461]; 68 failures of 150 (45.3 %) | 0.274 [0.092, 0.457] (rep_pi05/campaign_A1_icc.csv); pb_pi05_checks 0.274 [0.091, 0.450] | 0.27 [0.09, 0.46]; 68 of 141; 45 % (L786-787) |
| pi0.5 k distribution | 408 / 56 / 23 / 13; binomial 390.6 / 82.6 / 21.9 / 4.8; 85 of 141 = 60.3 % in scenes with another failure | - | 408 / 56 / 23 / 13; 391 / 83 / 22 / 5; 60 % (L789-791) |
| pi0.5 conditional rates (symmetric) | 4.375 / 29.11 / 62.90 % (n 1280 / 158 / 62); minus task rate -2.546 [-3.7, -1.3] / +8.89 [-0.5, +17.4] / +29.90 [+10.5, +43.6] | 4.4 / 29.1 / 62.9; -2.5 [-3.7, -1.2] / +8.9 [-0.4, +17.9] / +29.9 [+11.2, +43.9] | 4.4 / 29 / 63 %; -2.5 [-3.7, -1.2] / +8.9 [-0.4, +17.9] / +29.9 [+11.2, +43.9] (L797-798) |
| pi0.5 gate (symmetric) | 23 of 1,359 successes (1.69 %), 39 of 141 failures (27.66 %) | same | 1.7 %; 28 % (L802) |
| Spearman SmolVLA/pi0.5 (Fisher, n-3) | 0.0432 [-0.042, 0.156] (SmolVLA = E as in P2); 0.0446 with seeds 0,2-5 | 0.0432 [-0.0448, 0.1620] | 0.04 [-0.04, 0.16] (L68, L126, L816) |
| task-centred Pearson SmolVLA/pi0.5 | 0.0327 (E) / 0.0372 (seeds 0,2-5) | 0.0327 (P2) | 0.03 (L817) |
| reliabilities | SmolVLA 0.8217 [0.78, 0.85]; pi0.5 0.4926 [0.31, 0.61] | 0.82 [0.78, 0.85]; 0.49 [0.31, 0.61] | 0.82 / 0.49 (L818-819) |
| corrected correlation SmolVLA/pi0.5 | 0.0585 [-0.10, 0.22] | 0.06 [-0.09, 0.23] | 0.06 [-0.09, 0.23] (L821) |
| SmolVLA fraction predicts pi0.5 / pi0.5 predicts SmolVLA | 54.61 [48.3, 60.8] / 50.73 [47.6, 53.7] | 54.6 [47.8, 61.5] / 50.7 [47.7, 53.8] (P2 cross reference; not opened) | 54.6 [47.8, 61.5]; 50.7 [47.7, 53.8] (L823-824) |
| pi0.5 replicate reference m=1 / m=2 | 62.23 / 66.85 | - | 62.2 / 66.8 (L773-774) |
| matched pairs SmolVLA STAC-Single q .05/.10/.15/.25/.35/.50 | 48.40 / 50.92 / 54.62 / 60.67 [55.9, 65.1] / 66.13 / 75.46 [70.4, 80.0]; pairs 1190 x4, 1178, 815; scenes 188 (151 at q .50) | 0.484034 / 0.509244 / 0.546218 / 0.606723 [56.1, 65.0] / 0.661290 / 0.754601 [70.8, 80.0]; same counts | 48.4 / 50.9 / 54.6 / 60.7 [56.1, 65.0] / 66.1 / 75.5 [70.8, 80.0]; 1,190 / 815 (L110, L347-348, L362, L422, L776) |
| matched pairs pi0.5 q .25 / .50 | 55.70 [46.5, 64.7] (158 pairs, 79 scenes) / 62.20 [52.3, 71.4] (127 pairs, 69 scenes) | 0.556962 [46.2, 64.7] / 0.622047 [51.9, 72.1] | 55.7 [46.2, 64.7] / 62.2 [51.9, 72.1]; 158 / 127; 79 scenes (L776, L807-809) |
| π0.5 − SmolVLA matched pairs, q = 0.25 (no result file) | -5.0 paired [-14.7, +5.5], independent [-15.3, +4.7] | — | L128, L806–809 (no interval printed) |
| π0.5 − SmolVLA matched pairs, q = 0.5 (no result file) | -13.3 paired [-24.1, -2.7], independent [-23.6, -2.7] | — | L128, L806–809 (no interval printed) |

## 8. Observations: what the rebuilt results do not support, or support only weakly

1. **π0.5 versus SmolVLA at mid-episode** (L128, L806–809). The conclusion holds: the difference −13.3 [−24.1, −2.7], paired over scenes, which I computed. The draft argues it from π0.5's interval against SmolVLA's point, and SmolVLA's own interval overlaps π0.5's (70.8–72.1). No result file holds the difference interval; the draft should print it. π0.5's interval over tasks, [50.7, 81.6], includes 75.5.
2. **The π0.5 GPU note is stated two ways.** L758–761 says the data cannot tell a rounding-size difference from a fault effect. L843–845 and L940–943 then treat the 7.1 % as π0.5's numerical sensitivity ("a numerical difference of the size of bfloat16 rounding re-draws 7.1 %", "far less reproducible"). π0.5's own healthy-GPU re-runs changed 2 of 96 (2.1 % [0.6, 7.3]). The "0.004–0.035, median 0.013" comes from the superseded 166-episode check, not the complete 1,069-episode re-run (P-296).
3. **The hidden-state probes "reliably below" at mid-episode** (contribution 2, L113–114, L389–392). This holds over scenes. For SAFE-MLP the upper end is −0.106 and the interval over tasks is [−9.6, +0.4], so it is a borderline result. It applies only to the released configuration; the swept probe is level. At q .35 three probes are also below over scenes (feat-only −4.4, SAFE-MLP −5.2, SAFE-LSTM −4.7); the draft does not print this.
4. **L896–898:** "the monitor alone is not weaker on failures the history did not announce" contradicts its own numbers (42 % vs 55 % saved). This predates the rebuild.
5. **L974–975 (§13):** "no … score referenced to a successful rollout … is above" needs "reliably". The tube score's point estimate is +3.4 at 15 %.
6. **Section 11 sign change** (P-358): Δ lost +0.7 [−0.5, +2.0], printed correctly with "0.7 points more lost successes". The emphasis "*more*" in the next clause (3.0 points) now reads as if the first term were fewer. Harmless.
7. **Baseline "within the budget: 8.8 %"** (L891): the point is inside 10 %, but the interval [6.8, 11.0] is not.
8. **L718 "refusing half again as many successes":** the ratio is 1.6–1.7 (12.1–12.9 against 7.6).
9. **L408:** "only misplacements … are separated better" rests on [−4.9, +24.8] (includes 0) and [+0.0, +28.8] (lower end exactly 0).
10. **Result files with stale or odd text that the draft does not quote:**
    - `results/review_controls/summary.md` C2: the "Reading" paragraph still has pre-re-run values (51.1 % at 12.7 %, +10.6, −2.0), against its own rebuilt tables.
    - `results/pre/summary.md` L184 prints "82.3 [74.9, 82.2]", a point outside its interval.
    - `review_controls` C6: a 0.1 mm flip rate of 15.2 %, against 15.8 % in S2 and the draft.
    - `results/perturb/validation.md` is missing from the rebuilt `results/` (cited at L634).
11. **Locator problems in the patch list (values right):**
    - P-046: the 1.3 cm median is in `own/twin_pairs.csv`, not `twin_identity.json`.
    - P-378: the 17 % with no event time comes from the per-type rows, not a T1 column.
    - P-127: the 72 configurations are in `rep_probes_sweep/summary.md` (6 × 4 × 3), not `results/safe_own`.
    - P-031 / P-078 / P-080 / the §10 π0.5 checks: their only source is `results/gpu0_rerun/pb_*.txt` (check-script outputs, not rebuilt result files). Level 2 confirms them.
12. **Spearman 0.04 [−0.04, 0.16]** follows the P2 file (SmolVLA = all exact replicates). `lead_check_pi0.py`'s definition (seeds 0, 2–5) gives a lower end of −0.047, which would print −0.05.
13. **Not done:**
    - level-2 recomputation of the per-scene-type flip ranges "25–46 % / 38–50 %" (L667; checked at level 1 only);
    - review_controls C6 (L662–664);
    - the P2 cross-reference intervals (points equal);
    - the π0.5 replicate-reference intervals (points equal).

## 9. Re-check of the corrected lines

[exp-AuditB], 2026-11-21 07:50 (CST).
- **Scope:** exactly the lines changed by the lead in commit 5aa1ef5, i.e. `git diff 7612fab 5aa1ef5 -- paper/B/draft.md`: 32 insertions, 26 deletions, 22 hunks, made by `scratch/lead/apply_auditB_fixes.py`.
- **Files compared:** `scratch/lead/paperB_before_auditB_fixes.md` is byte-identical to the draft at 7612fab, and the working draft is byte-identical to 5aa1ef5 (both checked with `cmp`).
- **Rows:** RC-01…RC-22 in `results/audit/paperB.csv` (`part` = recheck; `scripts/auditB_recheck.py`). Line numbers are those of the corrected draft. RC-16 is level 2: it is my own difference interval. All others are level 1, looked up again in the rebuilt files.
- **Totals:** §1 above counts the first pass (476 rows). The CSV now holds 498 rows.

| part | rows | match | wrong | off-by-one-last-digit | ambiguous | no-source | not-checked |
|---|---|---|---|---|---|---|---|
| recheck | 22 | 18 | 0 | 1 | 3 | 0 | 0 |

### Non-matches of the re-check

| id | line | as written | derived, from where |
|---|---|---|---|
| RC-04 | L514 | "(up to the **66th** over the full grid of ten calls before and after)" | **65th**: `own/failure_types_t5_event_aligned.csv`, detector tce, type misplace, offsets −10…+10: maximum median rank 65.4545 (at −7 and +9). The 66 is the one-decimal 65.5 rounded again |
| RC-01 | L3–7 | audit note: "The two digits, the wordings and four missing pending markers are corrected in this version" | the counts (476 / 423 / 0 / 2 / 17 / 34) are right. Four markers were inserted (L790 ×2, L824, Fig. B10). Of the four missing-marker findings, P-306.b and P-330.b are resolved and PM-02 only for Fig. B10. The abstract's π0 count (PM-01) and the other in-text figure references remain unmarked. "17 ambiguous wordings" also counts marker, source and interval rows |
| RC-10 | L664 | "in the one scene where we compared images (before the re-run), about one per cent of the pixels" | 1.0 % (671 of 65,536) is right, but every episode behind it (`_validate_perturb` run1, rerun, diag_*) is gpu '0', i.e. data the rebuild excludes. "Before the re-run" does not say so. Low importance: a rendered first image, not an outcome |
| RC-22 | L980–982 | "the tube score's point estimate is +3.4 [−2.7, +9.6] **at one window**" | the value is right (`rep_tube/matched_pairs_diff_vs_stac.csv`, tube_all_hold, q .15). The point estimate is above STAC-Single at two windows: +3.4 at 15 % and +0.5 [−6.1, +7.1] at 25 % (as §6 L406 prints) |

### Matches worth stating

- **The two digits:**
  - L658: [8.3, 14.7]; the file has 0.0825 / 0.1475.
  - L618: 60–63; the file has 59.68–62.95.
- **SAFE-MLP over tasks** (L395, L398): [−9.6, +0.4] (−9.631, +0.409, seed mean, q .50). SAFE-LSTM is resolved over scenes and over tasks (tasks [−9.4, −3.2]). The swept SAFE-MLP is level (S1 −0.0 [−4.9, +4.7]).
- **13.7 % for SAFE-MLP** (P-T6; the others are 14.9–15.0).
- **Failure-type sentence** (L575): leads in the five larger types are +0.003 / −0.033 / +0.018 / −0.038 / −0.010; articulation 0.866 / 0.843 against 0.721; carried but not placed 0.662 against 0.603; 25 failures each. "Too slow" (17 failures) is in neither group, and no probe is ahead there.
- **"About two thirds more"** (L724): 12.13–12.89 % against 7.63 %, ratios 1.59–1.69.
- **"166 episodes of the first check"** (L765): 166 GPU-0 re-runs in `gpu_check/rerun_episodes.csv`, 0.0044–0.0349, median 0.0127.
- **π0.5 reproducibility sentences** (L849–850, L947): 7.1 % (76 of 1,069), 2 of 96, 0.41 % (17 of 4,182), G4 inside its range. They now carry the caveat of L758–761.
- **The three π0 marker spots** (L790 ×2, L824): each sits on a π0-dependent number; 0.03 (SmolVLA × π0.5) is final and correctly unmarked.
- **Figure note** at Fig. B10 (L785): correct.
- **Difference** (L815): −13.3 [−24.1, −2.7] / −5.0 [−14.7, +5.5] are my numbers.
  - Sign convention: π0.5 − SmolVLA.
  - Bootstrap: scenes resampled within task, with the same draw for both policies over the 500 common scenes (B = 2,000, percentile). This is the paper's default of §3.
  - The text does not say "paired". Independent draws give [−23.6, −2.7] / [−15.3, +4.7], with the same conclusions.
  - The cited source is the audit report, not a file under `results/`.
- **Monitor sentence** (L902–904): 90.9 % alarmed; 41.9 [35.3, 48.3] % against 54.6 [50.6, 58.6] % saved (`rep_decision/summary.md` (b)).
- **±3–6 points** (L934): half-widths 2.9–5.8; the correlation's lower side alone is 6.5.
- **Table F5 row label** (L781): F7 (a) upper end 74.481 against F5's 74.409.
- **Source line** (L640): the note header is dated 2026-11-18 17:10–17:25, and no script writes it (`perturb_validate.py` does not; `g0b_stages.py` L293 says so, while its L265 still has an older, contradicting comment).

### Earlier non-match rows: resolved and open

- **Resolved by the corrections:**
  - P-258 (RC-09), P-243 (RC-07);
  - P-136 (RC-02, RC-03), P-364 (RC-19), P-218 (RC-05), P-223 (RC-06), P-255 (RC-08), P-296 (RC-12), P-343 (RC-18), P-375 (RC-21), P-370 (RC-20);
  - P-306.b (RC-15), P-330.b (RC-17), CS-01 (RC-13);
  - P-034 / P-323 (RC-16; were supported already, now with the difference printed).
- **Resolved, with a new small issue:**
  - P-190: the full-grid clause is off by one (RC-04).
  - P-382: "at one window" (RC-22).
  - P-262: the GPU-0 provenance is not stated (RC-10).
- **Open (not acted on), with why they matter or not:**
  - **PM-01**, abstract L45–48, "1,500 each of π0.5 and of a weak π0 checkpoint", no marker. It matters a little: the abstract is the one place where a reader takes the π0 data as final. The π0 campaign is still the GPU-0 recording, and one marker would fix it.
  - **PM-02 (rest)**, in-text references to Figs. B1–B9 and B11, no marker. It matters little: the figure list and L1021 say that no figure is rebuilt. But a reader who follows "(Fig. B3)" from §6 sees pre-re-run values without warning.
  - **`results/review_controls/summary.md` C2 "Reading" paragraph:** pre-re-run values (51.1 % at 12.7 %, +10.6, −2.0) against its own rebuilt tables. It does not matter for the draft, which quotes the tables. It matters for anyone who reads the result file or re-derives Section 11 from its prose.
  - **`review_controls` C6**, 0.1 mm flip rate 15.2 % against S2's 15.8 %. It matters a little: §9 cites C6 for the divergence timings next to S2's 15.8 %, so a reader comparing the files finds two rates for "the same" flips. It is probably another episode set or definition, not reconciled.
  - **`results/pre/summary.md` L184** "82.3 [74.9, 82.2]": not quoted by the draft. It is a defect of the result file only.
  - **L891** "stays within the budget … 8.8 %": the point is inside 10 %, but the interval [6.8, 11.0] is not. It is minor; the sentence speaks of the realised value.
  - **L408** "only misplacements … are separated better": rests on [−4.9, +24.8] (includes zero) and [+0.0, +28.8] (lower end exactly zero). It matters a little: it is a resolved-sounding claim on unresolved intervals.
  - **Spearman 0.04 [−0.04, 0.16]**: follows the P2 file. `lead_check_pi0`'s seed set would give −0.05 at the lower end. It does not matter for the claim ("unrelated").
  - **Probes at q .35**: three probes are reliably below STAC-Single over scenes, not printed. It does not affect any claim, which concerns F4's two windows.
  - **§11 "*more*" emphasis** (3.0 points), and **Paper A L1039–1041**, where the π0 marker stands one clause after the −4.2. Both are cosmetic.
