# Stage S-G: figures redrawn from the rebuilt results (π0 pending)

[exp-FIG], 2026-11-21 08:10. Old figures: `scratch/figg/figures_before/` (= `paper_before_gpu0_rerun/figures/`, checked
identical before any write). New values compared with `scratch/figg/fig_g_compare.py` -> `scratch/figg/compare_values.csv`.

## How the figures were drawn

- S-G has ONE step, G01, which chains all 22 `scripts/fig_*.py` with `&&`; `--only` selects steps, not figures, so
  it cannot restrict S-G to the figures whose inputs are rebuilt (`--only G01` = the whole stage). In real mode the
  master writes the figures into its overlay (`scratch/g0b/out/real_S-G/root/paper/figures`) and installs nothing
  into `paper/figures` (S-G has no `res:` output).
- Dry run: `bash scripts/g0b_rebuild.sh S-G --dry scratch/figg/dry_S-G --allow-partial --only G01` -> inputs check
  "S-G G01: inputs complete"; G01 rc 1 after 2 s at the first figure (`fig_accounting_model.py`: FileNotFoundError
  `results/runlevel/acct_q7.csv`), as expected: a dry overlay has empty fresh result directories (same as seen for
  S-D). No G0B violation.
- Real run, one figure at a time: real-mode overlay `python -B scripts/g0b_valid.py overlay scratch/figg/real_S-G/root
  --mode real --stage S-G --logs logs/figg/overlay_logs` (every input directory linked to its rebuilt `results/<d>`
  or the assembled released-data tree; stale dirs hidden), then for each script
  `bash scripts/g0b_run.sh scratch/figg/real_S-G/root python -B scripts/fig_<name>.py` (logs `logs/figg/fig_*.log`;
  CPU only, nice 15, 1 thread). 20 scripts rc 0; no `G0B_VIOLATIONS.txt`; the guard was checked to fire in that
  overlay (open of `results_before_gpu0_rerun/rep/summary.md` -> R4, rc 86; log moved to
  `G0B_VIOLATIONS.figg_guard_test.txt`). No figure script writes into `results/`.
- `fig_levels_schematic.py` first stopped on its own gate (`EXPECTED` dict: parsed 48.1 != expected 48.5); the gate
  values were updated to the rebuilt ones (48.1 / 60.7 / 75.5; original in `scratch/figg/orig/`) and it was re-run.
  Rebuilding the real overlay deletes its `paper/` (by design), so all 20 were re-run after that edit.
- Outputs of the 13 redrawn figures (pdf, png, `data/*_values.csv`) copied into `paper/figures/`; the 7 S-A figures
  were not replaced (identical). Every new png opened and looked at: all rendered, titles / axes / legends present,
  no point outside the fixed axis limits (checked on the values csv).

## Table

Values changed = numeric plotted-value cells that differ (> 1e-9) / cells compared (count columns n_*, pairs listed
separately); rows aligned on the figure's key columns. Largest change in the figure's own units (AUROC x 100, %, ...).

| fig | paper | script | inputs (stage that rebuilt them) | status | values changed | largest change |
|---|---|---|---|---|---|---|
| 1 | A2 | fig_task_failure_rates | audit_CV (S-A) | unchanged (csv + png byte-identical) | 0 | 0 |
| 2 | A3 | fig_pooled_vs_runlevel | audit_CV (S-A) | unchanged (csv + png byte-identical) | 0 | 0 |
| 3 | A4 | fig_window_sweep | audit_CV (S-A) | unchanged (csv + png byte-identical) | 0 | 0 |
| 4 | A5 | fig_alarms_by_task | audit_CV (S-A) | unchanged (csv + png byte-identical) | 0 | 0 |
| 5 | A10 | fig_unseen_calibration | opvalue (S-A) | unchanged (csv + png byte-identical) | 0 | 0 |
| 6 | A9 | fig_decision_value | opvalue (S-A) | unchanged (csv + png byte-identical) | 0 | 0 |
| 7 | A6 | fig_accounting_model | accounting, audit_CV, runlevel (S-A) | unchanged (csv + png byte-identical) | 0 | 0 |
| 8 | B6 | fig_alarm_timing_by_type | own failure types (S-C1) | redrawn | 28 / 40 (+6 counts) | 2.2: misplacement "no alarm before timer" 70.5 -> 72.6 % |
| 9 | B7 | fig_event_aligned | own failure types (S-C1) | redrawn | 140 / 336 (+130 counts) | 30: wrong object, +9 calls, median rank 70 -> 100 (29 failures with a defined rank) |
| 10 | B4 | fig_twins | own twins (S-C2, C30t) | redrawn | 206 / 264 (+99 counts) | 6.3: first-call hidden state T1 at q = 0.25, 54.9 -> 48.6 |
| 11 | A7 | fig_own_levels | own/audit (S-C2) | redrawn | 73 / 102 (+34 counts) | 3.3: SAFE-LSTM unseen paper metric 66.5 -> 63.2 |
| 12 | A11 | fig_decision_own | opvalue_own (S-C2) | redrawn; frontier points 239 -> 270 | 460 / 476 (positional; point sets differ) | frontier shift on the common x range up to 10.8 points (all40, gate + STAC-Single OR timer); star 7.8/65.1 -> 7.7/65.6 |
| 13 | B1 | fig_replicates | rep (S-C2), own/audit summary (S-C2) | redrawn | 59 / 180 (+7 counts) | 2 scenes (k = 2 of 5: 13 -> 11); d fixture shift +5.8 -> +6.0 |
| 14 | B3 | fig_matched_pairs | rep A4 (S-C2) | redrawn | 117 / 160 (+68 counts) | 0.8: STAC-Single q = 0.50 (74.7 -> 75.5, lo 70.0 -> 70.8) |
| 15 | A1, B12 | fig_levels_schematic | own/audit, rep (S-C2) | redrawn (gate values updated, see literals) | 5 / 12 (+3) | drawn 48.5 -> 48.1, 60.5 -> 60.7, 74.7 -> 75.5 |
| 16 | B11 | fig_rep_decision | rep_decision (S-C2), review_controls (S-D) | redrawn | 157 / 660 (+10 counts) | 10.0: (b) k = 1 successes stopped, hi 34.2 -> 24.2 (value 25.2 -> 16.6); (c) Δ lost (true history, 10 %) −2.0 [−3.5, −0.5] -> +0.7 [−0.5, +2.0] |
| 17 | B8 | fig_pre_curve | pre, pre_curve (S-C1/C2), rep (S-C2), perturb, review_controls (S-D) | redrawn | 265 / 360 (+44 counts) | 0.6 (interval bound); curve points move by at most 0.6 (inner-CV r = 1: 56.2 -> 55.5) |
| 18 | B9 | fig_perturb | perturb (S-D) | redrawn | 78 / 195 (+4 counts) | 1.3: m = 4 AUROC lo at 0.1 mm; ICC cross 0.45 -> 0.44 (0.1 mm), 0.36 -> 0.35, 0.22 -> 0.21, 0.18 -> 0.17 |
| 19 | B10 | fig_three_policies | rep_pi05 (S-E), replan (S-D), rep (S-C2), **rep_pi0 (S-F, pending)** | **π0 pending, not drawn** (script cannot omit π0: stops at `build_time` of the pending rep_pi0 summary; needs rep_pi0 P2 cells) | – | – |
| 19 (2-pol.) | not in drafts | fig_two_policies | rep, **rep_pi0 (S-F, pending)** | **π0 pending, not drawn** (FileNotFound `rep_pi0/campaign_A1_icc.csv`) | – | – |
| 20 | A8, B2 | fig_decomp | rep_decomp SmolVLA tables (S-C2 C39; dir re-marked by S-E) | redrawn | 249 / 250 (+56 counts) | 4.6: SAFE-MLP q = 0.50 (g) task-interval hi; largest point move 4.0: SAFE-MLP (g) q = 0.25, 63.4 -> 59.4 (and (d) q = 0.50 73.1 -> 69.5) |
| 21 | B5 | fig_event_conditioned | own event_conditioned (S-C2, C31) | redrawn | 270 / 360 (+198 counts) | 11.4: (b) SAFE-LSTM R2 at k = 0, ci_lo 65.5 -> 76.9; SAFE-LSTM R2 plateau 76-88 -> 86-91 |

Pixel share that differs between old and new png (threshold 30/765): figs 8-21 0.07 % (15) to 3.7 % (21).

## Figures whose appearance changed visibly

- **Fig. 21 (B5), panel b:** SAFE-LSTM's R2 curve moved up from 76-88 to 86-91 for k >= +1 and now runs with
  STAC-Single / ActProbe; SAFE-MLP moved down (74-78 -> 71-76). Caption sentence reworded ("... and 85.8-89.8
  (SAFE-LSTM), but 71.0-75.6 (SAFE-MLP)").
- **Fig. 16 (B11), panels a-c:** monitor-alone points left/down (10 %: 51.5 % saved at 11.7 % lost -> 47.9 at 7.9);
  panel b bars lower (saved 45/44/58 -> 42/40/55; stopped 7.8/25.2/36.0 -> 5.0/16.6/31.9); panel c the "true history"
  successes-lost difference changes sign at 10 % (−2.0, interval excluding 0 -> +0.7, interval including 0).
- **Fig. 10 (B4), panel b:** first-call hidden-state T1 bar now below 50 (48.6; was 54.9); at-risk counts 256 -> 252.
- **Fig. 12 (A11):** frontier shapes shift by up to ~10 points at fixed successes lost (more points per curve).
- **Fig. 15 (A1, B12):** the three numbers 48.1, 60.7 % / 75.5 %.
- Figs. 8, 9, 11, 13, 14, 17, 18, 20: same picture, small shifts (≤ 3 points except fig 9's thin wrong-object
  series and fig 20's SAFE-MLP rows up to 4 points).

## Hard-coded literals

| file | literal | drawn? | status |
|---|---|---|---|
| `scripts/fig_levels_schematic.py` `EXPECTED` | 48.5 / 60.5 / 74.7 (+ 82.1, 74.0, 84.6) | no (assertion gate; drawn numbers are parsed) | blocked the redraw; updated to 48.1 / 60.7 / 75.5 (= rebuilt files and the patched drafts); docstring updated; original `scratch/figg/orig/fig_levels_schematic.py` |
| `scripts/fig_pre_curve.py:122` | `assert f"{ref74:.1f}" == "74.0"` | no (assertion) | still holds (E_m1 = 73.99) |
| `scripts/fig_three_policies.py` `PUBLISHED` | "71 %", "92 %", "73–85 %" | yes (legend) | published success rates supplied by the lead, not results; unchanged by the re-run |
| `scripts/fig_three_policies.py:276` | `cx.set_xlim(0, 65)` | axis range | check after π0 that no ICC x 100 interval exceeds 65 |
| `scripts/review_controls_summary.py` `READING` (C1-C8) | e.g. C1 "8.1 / 57.6 at 0.1 mm ... (17.7-18.6 % / 31.6-34.0 %)"; C2 "51.1 % ... 12.7 % ... -2.0 [-3.5, -0.5]" | not in a figure; written into the rebuilt `results/review_controls/summary.md` | **stale**: all 8 "Reading" paragraphs of the rebuilt summary are fixed text from before the re-run (C1 table now 8.4 / 57.3, task-only 17.9-18.6 / 31.6-33.6; C2 table 48.6 / 8.8, Δ lost +0.7 [-0.5, +2.0]). Not fixed here (would rewrite a results file); only C1 and C2 checked |

No other figure script draws a result number from a literal (grep of string literals, f-strings, set_xlim / set_ylim
and asserts in all 22 scripts; every annotation is formatted from parsed values; fixed axis limits contain every
plotted value).

## Captions

`paper/figures/README.md`: dated note at the top; 43 caption passages updated (figs 8, 10, 11, 12, 13, 14, 15, 16,
17, 18, 20, 21; none needed in fig 9), list old -> new -> source in `scratch/figg/readme_changes.tsv`; backup
`scratch/figg/README_before_figg.md`. Two passages are re-worded, not only re-numbered: fig 16 (which points exceed the
budget) and fig 21 (SAFE-LSTM no longer far below). Fig. 19 captions untouched (still pre-re-run values; flagged in the
note).

## After the π0 re-run (stage S-F)

`--only` cannot select single figures (S-G = G01 only). Exact commands (after S-F has rebuilt `results/rep_pi0`,
`rep_pi05`, `rep_decomp`, `replan`):

```
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B scripts/g0b_valid.py overlay scratch/figg/real_S-G/root --mode real --stage S-G --logs $PWD/logs/figg/overlay_logs
for f in three_policies two_policies decomp; do
  bash scripts/g0b_run.sh scratch/figg/real_S-G/root python -B scripts/fig_$f.py > logs/figg/fig_${f}_afterF.log 2>&1; echo "$f rc=$?"
done
# check scratch/figg/real_S-G/root/G0B_VIOLATIONS.txt is absent, compare csv, look at the png, then copy
# fig19_three_policies.*, fig19_two_policies.*, fig20_decomp.* (+ data/*_values.csv) into paper/figures/
```

fig_decomp is listed because F03 re-runs rep_decomp; its SmolVLA rows should come out identical (pending_proof), which
the re-run confirms. The whole-stage alternative is `bash scripts/g0b_rebuild.sh S-G` (all 22 scripts chained,
written into `scratch/g0b/out/real_S-G/root/paper/figures`, not installed). Fig. 19's captions in README.md must then
be rewritten from the new values.
