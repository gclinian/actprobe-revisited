# Runbook: stage S-F (π0 checkpoint) after the GPU-1 re-run chain

[exp-G0F], written 2026-11-21 08:40 while `scripts/rr_pi0_chain.sh` runs (tmux `ap-rr-pi0-wait`, started 04:05;
campaign3b_gpu1 at ~640 of 1,074 at 08:27). Nothing below has been run on complete data. Every script named here was
tested on the PARTIAL data (outputs in `scratch/g0f/`, labelled "PARTIAL: n of N"); the test results are summarised at
the end. CPU only everywhere: `export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.

## 0. When to start: expected end of the chain

| chain step | size | estimate (GPU-1 wall per episode from campaign3b_gpu1: 24 s vs 45 s on GPU 0, i.e. x0.55) |
|---|---|---|
| campaign3b_gpu1 | 1,074 (≈ 640 done 08:27, 137 / h) | ≈ 11:30 |
| _diag_replan10_gpu1, _diag_replan50_gpu1 | 100 + 100 (GPU-0 wall 14 s / 6 s) | 30-60 min with start-up |
| _validate_gpu1, _validate_rerun_gpu1 | 20 + 2 (six-row full recording, GPU-0 wall 221 s) | 45-90 min |
| _diag_fp32_gpu1 | 51 (GPU-0 wall 75 s; needs 22,000 MiB free) | 35-70 min |
| LeRobot l10_nas50, l10_nas10 | 2 x 100 (GPU-0 eval 704 s / 1,138 s; needs 21,000 MiB) | 35-45 min |
| rr_pi0_check.py | all six targets | ≈ 1 min |

Expected end ≈ 14:00-16:00 (a crash re-run batch or a memory wait adds to it). Done when the journal has the line
`rr-pi0 chain: pi0 re-run check rc ...` and `logs/gpu0_rerun/rr_pi0_chain.log` ends with `chain done`.

## 1. Check the chain (≈ 1 min)

```
cd <AUDIT_ROOT>
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
tail -3 logs/gpu0_rerun/rr_pi0_chain.log                         # "chain done"
tmux ls | grep -E "ap-pi0-|ap-rr-pi0" || echo "no pi0 session left"
for t in campaign3b_gpu1 _diag_replan10_gpu1 _diag_replan50_gpu1 _validate_gpu1 _validate_rerun_gpu1 _diag_fp32_gpu1; do
  printf "%-22s DONE=%s  " $t $([ -e data/pi0_nominal/$t/DONE ] && echo yes || echo NO); cat data/pi0_nominal/$t/scene_check.json | tr -d '\n '; echo; done
cat logs/gpu0_rerun/rr_pi0_check.txt                              # rc 0 = every key of every target has a passing re-run
ls results/gpu0_rerun/pi0_scene_check.csv results/gpu0_rerun/pi0_official_gpu1/{l10_nas50,l10_nas10}/eval_info.json
ls -d data/pi0_nominal/*_rerun_b* 2>/dev/null                      # crash re-run batches (only campaign3b_rerun_b1 expected)
```
Go on only if all six `scene_check.json` say `"complete": true`, `failed_rows` 0, both `eval_info.json` exist.
`rr_pi0_check.txt` exit 3 = some key without a passing re-run: stop and report (re-arm the chain; a step whose DONE
exists is skipped).

## 2. Completeness for the stage check (resolved by E1, applied; nothing to do)

`rr_pi0_chain.sh` writes `DONE`, not `COMPLETE` (and DONE alone only means >= 90 % error-free records). Decision of
2026-11-21: E1 is applied in `scripts/g0b_stages.py` (a pi0_nominal `*_gpu1` target counts as complete when DONE exists
AND its `scene_check.json`, written by `rr_pi0_check.py`, says `"complete": true`); no COMPLETE file is touched, the
`*_gpu1` directories stay untouched.

## 3. Valid set (≈ 1 min)

```
source env_rollout.sh >/dev/null; export CUDA_VISIBLE_DEVICES=""
nice -n 15 python -B scripts/g0f_pi0_build_valid.py > logs/gpu0_rerun/g0f_pi0_build_valid.txt 2>&1; echo rc=$?
tail -30 logs/gpu0_rerun/g0f_pi0_build_valid.txt
```
Builds `data/pi0_nominal/campaign3b_valid` (426 GPU-1 originals + 1,074 GPU-1 re-runs, 1,500 records, all gpu '1',
`valid_set.json` + `build_info.json`), report `results/gpu0_rerun/g0f_pi0_valid_sets.json`. It refuses (rc 3, nothing
written into data/) unless every DONE exists, the chain's `results/gpu0_rerun/pi0_scene_check.csv` agrees key by key
with the recomputation and all 1,500 planned keys have a valid record. rc 4 = a diagnosis / validation set is not
usable as it is (error records, duplicates, a crash re-run batch): then it has built `data/pi0_nominal/<src>_valid`
and printed the `DATA_MAP` line of `scripts/g0b_valid.py` that must point to it (edit E5) before S-F. The diagnosis /
validation sets need no valid directory otherwise: `g0b_valid.py` `DATA_MAP` already maps `_diag_*` and `_validate*`
to their `*_gpu1` directories.

## 4. Effect table (≈ 20 s)

```
nice -n 15 python -B scripts/g0f_pi0_effect.py > logs/gpu0_rerun/g0f_pi0_effect.txt 2>&1; echo rc=$?
```
-> `results/gpu0_rerun/pi0_campaign3b_effect.md` (+ `_pairs.csv`, `_tasks.csv`): GPU-0 x GPU-1 outcome table of the
1,074 keys (1,073 finished GPU-0 episodes + the crash key, whose GPU-0 outcome is its campaign3b_rerun_b1 re-run),
share differing with Wilson interval, S->F and F->S, per-task paired bootstrap, the valid set's failure rate, the
2-key GPU-1 x GPU-1 reference (tiny), the diagnosis batches and LeRobot before / after. Refuses unless all 1,074 keys pass.

## 5. Stage S-F (≈ 6-8 min)

E1-E4 are applied (see below); E5 only if step 3 returned rc 4 (report first). Then:
```
mkdir -p scratch/g0f/pre_SF && for d in rep_pi0 rep_pi05 rep_pi05_s012 rep_decomp replan sensor perturb_rep; do
  rsync -a --exclude feat_cache --exclude labels results/$d scratch/g0f/pre_SF/; done      # state before S-F, for the headline
python -B scripts/g0b_stages.py check S-F --real                     # must print "S-F: inputs complete"
bash scripts/g0b_rebuild.sh S-F                                       # git checkpoint, F01-F03, markers, compare_S-F.md
grep -E " rc=|assertion|done" logs/gpu0_rerun/g0b_rebuild_S-F.log
ls scratch/g0b/out/real_S-F/root/G0B_VIOLATIONS.txt 2>/dev/null && echo "GUARD FIRED" || echo "no violation"
grep -l -r "NOT YET RE-RUN" results/rep_pi0 results/rep_pi05 results/rep_pi05_s012 results/rep_decomp | grep -v feat_cache   # expect nothing
```
Times in the partial test: F01 48 s (rep_pi0 dataset + MuJoCo label replay + analysis, 4 workers), F02 1 s, F03 194 s
(two π0.5 builds, rep_decomp, replan, sensor, perturb_rep; replan_analysis peaks at 7.3 GB RSS), compare ~2 s; the
git checkpoint and the overlay add ~1 min.

Then the stand-alone checks cited by Paper B §10 (outputs to stdout; keep them next to the PB files):
```
bash scripts/g0b_run.sh scratch/g0b/out/real_S-F/root python -B scripts/lead_check_pi0.py > results/gpu0_rerun/g0f_lead_check_pi0.txt 2>&1   # E4 applied
bash scripts/g0b_run.sh scratch/g0b/out/real_S-F/root python -B scripts/pi0_val_checks.py determinism data/pi0_nominal/_validate data/pi0_nominal/_validate_rerun > results/gpu0_rerun/g0f_pi0_determinism.txt 2>&1
```
(`_validate` / `_validate_rerun` resolve to the `*_gpu1` sets in the overlay: the determinism check is now GPU 1 x GPU 1.)

## 6. Headline and comparison files (≈ 30 s)

`compare_S-F.md` (+ `compare_S-F_intervals_<dir>.csv`) is written by `g0b_rebuild.sh` itself. Then:
```
source env.sh >/dev/null
nice -n 15 python -B scripts/g0f_headline_SF.py --pre scratch/g0f/pre_SF     # -> results/gpu0_rerun/headline_S-F.md (+ .csv)
```
Sections: draft components (spec locators) with a 'changed by S-F' column, rows with intervals (π0 ICC, replicate
references, matched pairs, SmolVLA x π0 and π0 x π0.5 correlations, decomposition (a) / (b) / (b)-(c) / (g), diagnosis
variants), π0 rows of P3, the G5 / Q15 / Q22 table, claim-level changes, the S-F log lines.

## 7. G5 / Q15 / Q22 numbers (≈ 5 s)

```
nice -n 15 python -B scripts/g0f_G5_numbers.py        # -> results/gpu0_rerun/g0f_G5_numbers.md
```
Refuses unless the valid set is complete, rep_pi0 and pi0_diag carry REBUILT_FROM_VALID.txt (no PI0_PENDING.txt,
no REBUILD_INCOMPLETE.txt) and both LeRobot eval_info.json exist. Values, registered ranges, inside / outside only.

## 8. Figures (≈ 2 min; from `results/gpu0_rerun/headline_S-G.md` "After the π0 re-run")

```
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B scripts/g0b_valid.py overlay scratch/figg/real_S-G/root --mode real --stage S-G --logs $PWD/logs/figg/overlay_logs
for f in three_policies two_policies decomp; do
  bash scripts/g0b_run.sh scratch/figg/real_S-G/root python -B scripts/fig_$f.py > logs/figg/fig_${f}_afterF.log 2>&1; echo "$f rc=$?"
done
ls scratch/figg/real_S-G/root/G0B_VIOLATIONS.txt 2>/dev/null || echo "no violation"
```
Then compare the values csv with `paper/figures/data/`, look at the png, check that no ICC x 100 interval exceeds the
fixed `set_xlim(0, 65)` of `fig_three_policies.py:276`, and copy `fig19_three_policies.*`, `fig19_two_policies.*`,
`fig20_decomp.*` (+ `data/*_values.csv`) into `paper/figures/`; rewrite the Fig. 19 captions in
`paper/figures/README.md`. In the partial test all three scripts ran (rc 0) and `fig20_decomp_values.csv` was
byte-identical to `paper/figures/data/` (its SmolVLA rows do not depend on π0).

## 9. Commit

`bash scripts/git_checkpoint.sh "[exp-...] S-F rebuilt: pi0 valid set, effect, headline_S-F, G5 numbers, figures 19/20"`

**Total after the chain: ≈ 15-20 min of commands (plus reading the outputs)**, of which ≈ 8 min is S-F itself.

## Edits to shared scripts: E1-E4 APPLIED, E5 conditional

**E1, E2 (a + b), E3, E4 APPLIED 2026-11-21 08:35 by [exp-G0F] on the coordinator's decision, exactly as written below,
commit 4e50c47.** Originals: `scratch/g0f/orig/{g0b_stages.py,pi0_diag_analyze.py,lead_check_pi0.py}`; applied by
`scratch/g0f/g0f_apply_edits.py` (temp copy, py_compile, os.replace); `python -m py_compile` of the three files and
`bash -n scripts/g0b_rebuild.sh` ok. E1 checked on a synthetic tree (scratch, deleted): an incomplete scene check, a
valid set with one missing key and one missing eval_info.json are each refused; all present -> "inputs complete"; a
missing DONE -> refused. The real `check S-F --real` now lists `campaign3b_valid: valid set not built` and both
`eval_info.json` as missing (as it should before the chain ends). `rebuild_map.md` / `.csv` were NOT regenerated
(`g0b_stages.py map`): their F02 / F03 command column still shows the old commands; `g0b_rebuild.sh` reads the steps
from `g0b_stages.py`, not from the map. **E5 is NOT applied** (only if step 3 returns rc 4; report first).
Re-test with the real edited scripts: see the end of this file.

**E1 — `scripts/g0b_stages.py` `check()`: the π0 chain writes DONE, not COMPLETE** (else `check S-F` refuses for ever).
Replaced `need_complete` and the campaign-3b / J8 branches:
```python
    def need_complete(d):
        p = RUN / "data" / d
        if (p / "COMPLETE").exists():
            return
        # [exp-G0F] rr_pi0_chain.sh writes DONE; complete = DONE + its rr_pi0_check.py result complete
        sj = p / "scene_check.json"
        if d.startswith("pi0_nominal/") and (p / "DONE").exists() and sj.exists() and json.loads(sj.read_text()).get("complete"):
            return
        probs.append(f"{d}/COMPLETE missing")
...
        elif r == "data:pi0/campaign3b":
            need_set("pi0_nominal/campaign3b_valid")        # was: only "directory exists"; valid_set.json has missing_keys
            need_complete("pi0_nominal/campaign3b_gpu1")
...
        elif r == "gpu:J8":
            for t in ("l10_nas50", "l10_nas10"):             # was: only "directory exists"
                if not (RUN / f"results/gpu0_rerun/pi0_official_gpu1/{t}/eval_info.json").exists():
                    probs.append(f"J8: results/gpu0_rerun/pi0_official_gpu1/{t}/eval_info.json missing")
```

**E2 — F02 cannot run in the overlay as it stands (found in the dry runs).** (a) `scripts/pi0_diag_analyze.py`
`load_baseline()` opens `data/pi0_nominal/campaign3b_rerun_b1/episodes.jsonl`, which the overlay hides (GPU 0;
the valid set holds that key) -> FileNotFoundError. Two-line guard (tested on an overlay copy):
```python
    for c in ["campaign3b", "campaign3b_rerun_b1"]:  # the re-run replaces the crashed record of the same key
        if not (R / "data/pi0_nominal" / c / "episodes.jsonl").exists():   # [exp-G0F] hidden GPU-0 dir in the overlay
            continue
        for r in read_jsonl(R / "data/pi0_nominal" / c / "episodes.jsonl"):
```
(b) Part 2 reads `results/pi0_diag/official/l10_nas*`; in a real S-F `results/pi0_diag` is moved aside and re-created
empty, so `part2_official.csv` and `part2_vs_part3.csv` would silently NOT be written (the `if off:` branch) and the
drafts' "36 and 45" would have no rebuilt source. F02 command in `g0b_stages.py` (step F02):
```python
step("S-F", "F02", "π0 diagnosis tables", "analysis",
     f"mkdir -p results/pi0_diag && ln -sfn {RUN}/results/gpu0_rerun/pi0_official_gpu1 results/pi0_diag/official && "
     f"{PY} scripts/pi0_diag_analyze.py", ...)
```
(`results/gpu0_rerun` is a 'special' entry, readable by the hook; the link is created by the shell, not Python.)

**E3 — F03 leaves a stale pending file.** `results/rep_pi05/campaign_P4_status.csv` and
`results/rep_pi05_s012/campaign_P4_status.csv` (written by S-E in π0-pending mode: "pi0: NOT YET RE-RUN") are not
removed by the flag-off build (seen in the test: both still dated 05:44 / 05:46 after F03). Prefix the F03 command:
`rm -f results/rep_pi05/campaign_P4_status.csv results/rep_pi05_s012/campaign_P4_status.csv && bash scripts/rep_pi05_pipeline.sh ...`

**E4 — `scripts/lead_check_pi0.py` (cited by Paper B §10: reliabilities, corrected correlation 0.34, 31 / 56 / 76 %,
the start gate 23 % / 53 %) fails in the overlay** with FileNotFoundError on the hidden
`campaign3b_rerun_b1/episodes.jsonl` (tested). Edit (tested on an overlay copy; it then ran on the partial set):
```python
_files = {"pi0": sorted(glob.glob("data/pi0_nominal/campaign3b/episodes.jsonl") + glob.glob("data/pi0_nominal/campaign3b_rerun_b*/episodes.jsonl")),
```

**E5 — only if step 3 returns rc 4** (a diagnosis / validation `*_gpu1` set with error records, duplicates or a crash
re-run batch; the overlay's R2 rule refuses a whole episodes.jsonl that contains a record with gpu != '1', and the
campaign-3b crash record had gpu None): in `scripts/g0b_valid.py` `DATA_MAP` point that set to the merged set the
builder printed, e.g. `"pi0_nominal/_diag_fp32": "pi0_nominal/_diag_fp32_valid",`.

Not an edit, a note: F01 runs `rep_pi0_analysis.py` with its default `--groups campaign`, so the snapshot's
`rep_pi0/validation_*` and `campaign_plus_extra_*` files are not rebuilt (none is cited by the drafts or REPORT.md
according to grep); they stay GPU-0-derived in the snapshot and absent in results/.

## Draft markers `[pending re-run: …]` and what replaces them

grep of `pending re-run` (2026-11-21 08:35): paper/A/draft.md 4, paper/B/draft.md 33, REPORT.md 4. All files after
S-F; "A1" = `results/rep_pi0/campaign_A1_icc.csv` row task = pooled; "P3" = `results/rep_pi0/campaign_P3_level_table.csv`
policy = pi0; "LC" = `results/gpu0_rerun/g0f_lead_check_pi0.txt` (step 5).

| where | text now | replaced from |
|---|---|---|
| A:14, B:25, REPORT:211 | legend sentences explaining the marker | reword / drop once every π0 marker is resolved |
| A:758, B:454 | "(b) − (c) = −4.2 [−8.2, −0.5]; row (g) 52.0 and 59.9"; "succeeds in only 42 %" | `rep_decomp/decomp_pi0.csv` stac_single, q 0.25, contrast `b-c` (auroc, init_lo, init_hi); contrast `g` at q 0.25 and 0.5; success = 100 − 100·n_fail/n_episodes of A1 |
| A:976 | "its success rate of 42 %" | A1 (success rate) |
| A:1041 | "−4.2 against −10.3" | decomp_pi0 `b-c` q 0.25 (SmolVLA −10.3 from decomp_smolvla, unchanged by S-F) |
| B:74, B:276, B:950 | π0 within-scene correlation 0.12 (and "0.48, 0.24, 0.12") | A1 `icc_pair` |
| B:134, B:823 | SmolVLA x π0 0.21 (Spearman [0.13, 0.29]) | `rep_pi0/campaign_P2_correlation.csv` pooled `spearman`, `spearman_lo/hi` |
| B:135, B:814 | first-quarter matched pairs "56–61 %", "60.0" | `rep_pi0/campaign_A4_matched_pairs.csv` stac_single, q=0.25, ALL, `share` (= P3 `matched_stac_single_q025`) |
| B:732 | source note "not yet re-run" | drop marker once `results/rep_pi0/summary.md` is rebuilt |
| B:745, B:998, B:945 | success rate 42.4 % / 42 %; "published for π0" | A1 (success rate); B:945 also the LeRobot counts below |
| B:750 (unmarked, same paragraph) | "36 and 45 successes" | `results/gpu0_rerun/pi0_official_gpu1/{l10_nas50,l10_nas10}/eval_info.json` overall n_success (= `pi0_diag/part2_official.csv` after E2) |
| B:751-752 | "40.0 % (300 episodes), 41 and 51 of 100 ..., 19 of 51 with float32" | `pi0_diag/part3_variants.csv` rows `baseline (campaign3b, seeds 0-2)`, `replan50`, `replan10`, `fp32` (successes / episodes) |
| B:757 | "a repeated call differs by about 0.02" | `results/gpu0_rerun/g0f_pi0_determinism.txt` (step 5; now GPU 1 x GPU 1) |
| B:774-784 (Table F5 π0 column) | 57.6 %, 74.4, 0.12 [0.06, 0.18], 56.2 [53.2, 58.8], 59.4 [54.7, 62.9], 64.1 [61.0, 67.4], 60.0 / 68.2 (520 / 346), kappa 0.17 [0.08, 0.26] | A1 (failure rate, icc_pair + init interval); P3 `task_prior_pooled`, `stac_single_q025_same_task`; `campaign_A2_reference_auroc.csv` E_m1 / E_m2; A4 q=0.25 / q=0.50; `campaign_A5_types.csv` stat `type_agreement` kappa |
| B:791, B:792 | "about an eighth"; "below" the 16–39 % | A1 `icc_pair` |
| B:798-799 | 87 never-fail / 153 always-fail vs 70 / 133 | `rep_pi0/campaign_A1_k_distribution.csv` (k = 0 / 3, observed vs binomial, summed over tasks); LC "never fail / always fail" |
| B:803 | "56.2 against 64.1" | A2 E_m1; P3 `stac_single_q025_same_task` |
| B:807-808 | 31 / 56 / 76 %, −9.5 [−14.1, −3.6] / −0.5 / +6.3 | LC lines "all three choices of the target rollout" (E4 applied) |
| B:810 | gate refuses 23 % of successes, avoids 53 % of failures | LC gate line (E4 applied) |
| B:816 | "the π0 checkpoint is at 68.2" | A4 q=0.50 share |
| B:818-819 | "4.2 [0.5, 8.2] for the π0 checkpoint" | − decomp_pi0 `b-c` q 0.25 |
| B:824, B:825 | π0 x π0.5 0.08 [−0.01, 0.15]; Pearson 0.17 and 0.06 | `rep_pi05/campaign_P4_correlation.csv` pooled `spearman`, `pearson_centred`; P2 `pearson_centred` |
| B:826, B:827, REPORT:275 | reliability 0.30; corrected 0.34 [0.17, 0.57] | LC "reliabilities ..." and "corrected correlation ..." lines |
| B:830 | "56.7 [53.5, 59.7]" | `rep_pi0/campaign_P2_cross_reference.csv` row scored = pi0 |
| B:832 | kappa "0.04–0.08" | `rep_pi0/campaign_P2_type_agreement.csv` and `rep_pi05/campaign_P4_type_agreement.csv` kappa |
| B:936 | "±6" (three replicates) | half-width of A1 `icc_pair` init interval |
| B:943 | "or less (π0 checkpoint)" | A1 icc_pair relative to SmolVLA's (results/rep, unchanged) |
| B:1028 | figures not rebuilt | Fig. B10 = fig19_three_policies (step 8); the other figures were redrawn in S-G (headline_S-G.md) |
| REPORT:301 | "the π0 checkpoint is not π0 as published" | A1 success rate + LeRobot counts (`g0f_G5_numbers.md`) |
| REPORT:307 | "Q15 and Q22 rest on the π0 checkpoint" | `results/gpu0_rerun/g0f_G5_numbers.md` (Q15 / Q22 rows; Q15 also in G3's condition) |

## What the partial test showed (2026-11-21 08:18-08:40; PARTIAL: 617-623 of 1,074 GPU-0 keys, not results)

- `g0f_pi0_check_ro.py` (read-only copy of rr_pi0_check's loop; rr_pi0_check.py itself writes into the `*_gpu1`
  directories and results/, so it was not run): 614-623 keys passing, 0 failing rows, scene identical in all.
- `g0f_pi0_build_valid.py --partial`: 1,043 of 1,500 keys (426 originals + 617 re-runs), every record gpu '1';
  complete mode refused (no DONE, no chain check), nothing written into data/.
- `g0f_pi0_effect.py --partial` (`scratch/g0f/pi0_campaign3b_effect_PARTIAL.md`): outcome differs 72 / 623 = 11.6 %
  [9.3, 14.3]; complete mode refused.
- `g0b_rebuild.sh S-F --dry scratch/g0f/out/dry_S-F --allow-partial --keep-going`: F01, F02, F03 rc 1 (plain dry overlay:
  empty upstream result dirs; campaign3b_valid absent), no guard violation.
- `scripts/g0f_dryF_upstream.sh scratch/g0f/out/dryF_up --patched` (dry overlay + rebuilt upstream dirs + partial valid
  set + E2a on the overlay copy): F01 rc 0 (48 s), F02 rc 1 only at `assert len(base) == 300` (243 of 300 cells,
  partial), F03 rc 0 (194 s); no guard violation; every non-π0 csv written by F03 byte-identical to results/; stale
  campaign_P4_status.csv (E3). lead_check_pi0.py: FileNotFoundError unpatched, runs with E4. Figures 19 / 19b / 20: rc 0.
- `g0f_headline_SF.py --partial` and `g0f_G5_numbers.py --partial` ran on that output
  (`scratch/g0f/headline_S-F_PARTIAL.md`, `scratch/g0f/g0f_G5_numbers_PARTIAL.md`); both refuse complete mode now.
  Caution for reading the partial numbers: only 43 of 500 scenes have their third rollout yet, so scene failure
  fractions rest on two rollouts and the cross-policy correlations are attenuated; they are not previews of the result.

## Re-test with the real edited scripts (2026-11-21 08:35-08:42; PARTIAL: 1,084 of 1,500 keys, 658 of 1,074 GPU-0 keys)

`bash scripts/g0f_dryF_upstream.sh scratch/g0f/out/dryF_up2` (no `--patched`: the overlay copies are the edited real
scripts; the F02 link to `results/gpu0_rerun/pi0_official_gpu1` is now made by the step command itself and dangles
until the LeRobot runs exist, which pi0_diag_analyze.py reads as "no official run"):
- F01 rc 0 (48 s); F02 rc 1 (0 s) only at `assert len(base) == 300` (284 of 300 cells, partial; the hidden
  campaign3b_rerun_b1 is now skipped); F03 rc 0 (193 s); no G0B violation.
- Every non-π0 csv written by F03 byte-identical to results/ (replan 6, sensor 9, perturb_rep 5, decomp_smolvla*;
  rep_pi05* differ only in campaign_P3_level_table.csv (π0 rows) and campaign_P4_three_policies.csv, plus the new P4
  tables); `campaign_P4_status.csv` is gone from both rep_pi05 dirs (E3); no "NOT YET RE-RUN" left in rep_pi0,
  rep_pi05*, rep_decomp tables.
- `lead_check_pi0.py` (E4) rc 0 in that overlay (84 complete scenes, so it now also runs the forward-in-time blocks);
  output `scratch/g0f/out/dryF_up2/lead_check_pi0_PARTIAL.txt` (labelled PARTIAL, test only).
