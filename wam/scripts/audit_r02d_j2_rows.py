"""J2 rows (audit pass 2B part 2): shipped pi0 detector on Cosmos3-Edge arm B, transfer matrix arm-B row/column and
paragraph, figures F1-F8 (arm-B series). Own values from scripts/audit_r02d_j2.py (outputs in
scripts/audit_r02d_j2_out/: bundled.txt, boot.txt, diag.txt, xfer.txt) and from results/an/transfer_matrix.csv /
figures/*.csv where stated. Writes scripts/audit_r02d_j2_rows.csv."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv

W = _WM_REPO
OWN = "own: scripts/audit_r02d_j2.py bundled (3 bundled pi0 allseen checkpoints on data/an/features/c3B_env7; own z-scoring, all-episode early window, fcp tau on each checkpoint's released val successes)"
R = [
    # §2.3(b) arm-B row
    ("§2.3(b) l.270", "Cosmos3-Edge, arm B pooled 68.1 ± 2.1", "68.1 ± 2.1", OWN, "68.064 ± 2.093 (65.80 / 70.85 / 67.55)", "match", ""),
    ("§2.3(b) l.270", "same-task 50.9 ± 5.5", "50.9 ± 5.5", OWN, "50.939 ± 5.469 (44.47 / 57.85 / 50.50)", "match", ""),
    ("§2.3(b) l.270", "F1 at its own threshold 21.1 ± 0.6", "21.1 ± 0.6", OWN, "21.125 ± 0.615 (taus 0.2616 / 0.4518 / 0.2760)", "match", ""),
    ("§2.3(b) l.270", "Successful episodes with an alarm 24 %", "24 %", OWN, "24.1 % ± 3.8 (19.2 / 28.6 / 24.4 %) of 468 successes, any time", "match", ""),
    ("§2.3(b) l.270", "after label-free re-normalisation 77.5 ± 1.2 / 64.9 ± 1.1", "77.5 ± 1.2 / 64.9 ± 1.1", OWN + "; dst = mean/std of all arm-B queries", "77.453 ± 1.200 / 64.883 ± 1.139", "match", ""),
    ("§2.3(b) l.270", "target's own lookup table 64.2", "64.2", "own cross-fit: priors from train+val of each protocol-B fold (data/an/pred/c3B_env7/B/seen/fold*/partition.json) applied to its test episodes, scored as one set", "64.179", "match", ""),
    ("§2.3(b) l.270", "STAC-Single pooled / same-task 66.9 / 67.3", "66.9 / 67.3", "own cumulative TCE, all-episode window", "66.934 / 67.261", "match", ""),
    ("§2.3(b) caption l.261-262", "lookup cross-fitted 72.2 / 74.8 / 71.5 / 64.2 in the order of the rows; per-fold values in (c) 73.8 / 77.0 / 70.5 / 65.7", "64.2 / 65.7 (arm B)", "own (64.179); figures/F2_auroc_bars.csv c3B lookup 65.6997 (= §2.3(c) cell)", "64.2 / 65.7", "match", "four values for five rows: arm A (n/a) is skipped, which 'in the order of the rows' does not say; harmless"),
    # §2.4(c)
    ("§2.4(c) l.428", "Cosmos3-Edge, arm B 68.1 ± 2.1 / 50.9 ± 5.5", "68.1 / 50.9", OWN, "68.064 ± 2.093 / 50.939 ± 5.469", "match", ""),
    ("§2.4(c) l.428", "action inputs zeroed: pooled 66.2 ± 0.7", "66.2 ± 0.7", OWN + "; both action inputs set to the source training mean (0 after z-scoring)", "66.248 ± 0.686 (66.36 / 65.36 / 67.03); same-task 50.0 for all three (constant within task)", "match", ""),
    ("§2.4(c) l.428", "lookup 64.2", "64.2", "own cross-fit", "64.179", "match", ""),
    ("§2.4(c) l.428", "rank correlation of per-task failure rates, π0 vs target 0.52", "0.52", "own Spearman over 10 tasks (data/an/features/pi0_released vs c3B_env7)", "0.517", "match", ""),
    ("§2.4(c) prose l.437-439", "On Cosmos3-Edge (arm B) the pattern is the same as on Light-WAM for the unchanged detector (66.2 of the pooled 68.1 without any action input; same-task 50.9 ± 5.5)",
     "task prior; same-task at chance", "own; own group bootstrap ((task, init) groups within task, 1,000 draws; scripts/audit_r02d_j2.py boot 1000 src)",
     "pooled minus zeroed 1.8 (Light-WAM 1.6); same-task 50.9, 95 % interval of the 3-checkpoint mean [40.2, 62.7], 42.5 % of draws <= 50", "match", ""),
    ("§2.4(c) prose l.439-440", "but here the action stream does carry the signal once the inputs are re-normalised (same-task 64.9 ± 1.1), as on SmolVLA",
     "64.9 ± 1.1", "own group bootstrap (boot 1000 dst)", "64.88; per checkpoint 66.05 / 65.26 / 63.34; 95 % interval of the mean [52.8, 76.1]; 0.9 % of draws <= 50", "imprecise",
     "says: 64.9 ± 1.1, where ± is the spread over the three checkpoints; get: the claim holds (interval excludes 50) but with 32 failures the episode-level uncertainty is ten times the quoted ±. "
     "Wording: '(same-task 64.9 ± 1.1 over the three checkpoints; 95 % interval over (task, initial state) groups [52.8, 76.1], computed by the audit)', parallel to the π0.5 sentence above it. Source: scripts/audit_r02d_j2_out/boot.txt"),
    # §2.4(e) matrix
    ("§2.4(e) l.474", "arm-B diagonal *70.2*", "70.2", "own: OOF test scores data/an/pred/c3B_env7/B/seen/fold*/actprobe/seed*/test_scores.npz, all-episode window, ΣU/Σpairs within task",
     "70.182 (same 70.182 with the per-fold window); pooled 75.69 all-episode window / 79.04 per-fold (= §2.3(c) 79.0)", "match", ""),
    ("§2.4(e) l.474", "Cosmos3-Edge, arm B → π0 62.0 ± 4.0", "62.0 ± 4.0", "own: 15 arm-B models (model.pt) applied to all pi0_released episodes", "61.982 ± 4.007", "match", ""),
    ("§2.4(e) l.474", "Cosmos3-Edge, arm B → Light-WAM 40.3 ± 4.8", "40.3 ± 4.8", "own: 15 arm-B models on lwL_env7", "40.315 ± 4.820", "match", ""),
    ("§2.4(e) column", "SmolVLA, arm S → Cosmos3-Edge, arm B 64.2 ± 0.7", "64.2 ± 0.7", "own: 15 arm-S models on c3B_env7", "64.187 ± 0.725", "match", ""),
    ("§2.4(e) column", "π0 → Cosmos3-Edge, arm B 59.6 ± 4.2", "59.6 ± 4.2", "own: 15 π0 models on c3B_env7; transfer_matrix.csv 59.5839 ± 4.2436", "59.582 ± 4.251", "match",
     "std on a rounding boundary: pipeline 4.2436 (-> 4.2), own 4.251 (-> 4.3); the difference is the 1e-6 tie convention, as in pass 2B"),
    ("§2.4(e) column", "Light-WAM → Cosmos3-Edge, arm B 53.0 ± 5.2", "53.0 ± 5.2", "own: 15 Light-WAM models on c3B_env7", "52.974 ± 5.203", "match", ""),
    ("§2.4(e) l.474 / column", "remaining arm-B cells: B→SmolVLA 68.8 ± 5.2, B→π0.5 57.8 ± 3.7, B→arm S 69.5 ± 5.5; SmolVLA→B 64.3 ± 1.4, π0.5→B 63.5 ± 1.1",
     "as quoted", "results/an/transfer/*c3B* via transfer_matrix.csv (read, not recomputed)", "68.797 ± 5.204, 57.782 ± 3.692, 69.543 ± 5.535; 64.322 ± 1.389, 63.533 ± 1.065", "match", "read from the pipeline's per-cell file; 6 of 11 arm-B cells recomputed above"),
    ("§2.4(e) other cells", "the 25 cells of the five pre-existing rows/columns", "unchanged", "transfer_matrix.csv at 8e8d4f5 vs 3c870d6", "25 common rows, max |difference| 0.0 over all value columns", "match", ""),
    ("§2.4(e) prose", "Between VLAs a trained probe carries over (56–74 …)", "56–74", "transfer_matrix.csv", "VLA→VLA off-diagonal cells 56.13–73.65", "match", ""),
    ("§2.4(e) prose", "within two points of the target's own value, except the π0 probe, which is 3–7 points below on SmolVLA", "≤2; 3–7", "transfer_matrix.csv",
     "non-π0 VLA probes −1.58 … +0.74 from the target's diagonal; π0 probe −2.88 (SmolVLA earlier), −6.93 (arm S), +0.72 (π0.5)", "match", "2.88 → 3 by rounding"),
    ("§2.4(e) prose", "π0.5 gets 56–58 from every other policy's probe, the two SmolVLA sets 62–74", "56–58; 62–74", "transfer_matrix.csv",
     "π0.5 column (all other probes incl. Light-WAM and arm B): 56.13–58.43; SmolVLA columns: 62.25–73.65", "match",
     "'every other policy's probe' includes the Light-WAM and Cosmos3 probes, although the sentence is introduced as 'among the VLAs'; the ranges hold either way"),
    ("§2.4(e) prose", "From any VLA to Light-WAM it falls below chance (36.6–47.0)", "36.6–47.0", "transfer_matrix.csv", "36.60 / 38.51 / 41.13 / 47.02", "match", ""),
    ("§2.4(e) prose", "a probe trained on Light-WAM reaches 58–64 on the VLAs", "58–64", "transfer_matrix.csv", "57.89 / 61.53 / 62.25 / 63.63", "match", ""),
    ("§2.4(e) prose", "probes trained on any VLA reach 60–64 on it (its own value 70.2)", "60–64", "transfer_matrix.csv + own (π0→B 59.58, arm S→B 64.19)", "59.58 / 63.53 / 64.18 / 64.32", "match", "59.58 → 60 by rounding"),
    ("§2.4(e) prose", "a probe trained on its 500 rollouts reaches 58–70 on the four VLA sets — within four points of each target's own value", "58–70; ≤4", "transfer_matrix.csv + own (B→π0 61.98)",
     "57.78 / 61.98 / 68.80 / 69.54; minus target diagonal +0.07 / −0.81 / −0.64 / −3.37", "match", ""),
    ("§2.4(e) prose", "it fails on Light-WAM like the VLA probes do (40.3)", "40.3", "own", "40.315 (VLA probes 36.6–47.0)", "match", ""),
    ("§2.4(e) prose", "The Light-WAM probe is the weakest on Cosmos3-Edge (53.0)", "weakest", "own + transfer_matrix.csv", "arm-B column: 59.58 / 64.32 / 63.53 / 64.18 / 52.97 -> Light-WAM lowest", "match", ""),
    ("§2.4(e) prose", "Cosmos3-Edge sits with the VLAs in this matrix, in both directions: probes trained on any VLA reach 60–64 on it (its own value 70.2)",
     "sits with the VLAs, both directions", "transfer_matrix.csv",
     "into arm B the VLA probes lose 6–11 points against its own 70.2 (59.6–64.3), whereas into a VLA target the other VLA probes lose at most 1.6 (π0 probe up to 6.9); out of arm B it loses ≤3.4", "imprecise",
     "says: sits with the VLAs in both directions; get: true for direction (no reversal; above chance; Light-WAM fails on it) and for arm B as a source, but as a target it loses 6–11 points against its own value, more than any VLA target loses to a non-π0 VLA probe; its own 70.2 rests on 32 failures. "
     "Wording: '… in both directions in sign (no reversal as on Light-WAM): probes trained on any VLA reach 60–64 on it, 6–11 points below its own 70.2 (32 failures), and a probe trained on its 500 rollouts reaches 58–70 on the four VLA sets — within four points of each target's own value'. Source: results/an/transfer_matrix.csv"),
    # Figures
    ("figures (all)", "arm-B series labelled complete, no 'partial' for arm B; arm A labelled partial", "-", "figures/*.png at 2ece2f4 (current; PNG-only label change after 7eee29b) and F2 at 7eee29b; figures_meta.json",
     "arm B: 'Cosmos3-Edge B (500 episodes)' (2ece2f4) / 'Cosmos3-Edge B' (7eee29b), meta 'complete, 500 of 500'; arm A: 'partial, 200 of 500 episodes' in F1, F2, F4, F6, F7 (absent from F3, F5, F8 where it has no values)", "match", ""),
    ("Figure 1 (F2_auroc_bars.png)", "arm-B bars", "79.0 / 65.7 / 75.6 / 70.2 / 69.9", "figures/F2_auroc_bars.csv; own diagonal 79.04 / 70.18", "bars read ≈79 / 66 / 75.5 / 70 / 70; csv 79.04 / 65.70 / 75.56 / 70.18 / 69.92", "match", ""),
    ("Figure 2 (F3_f1_tdet.png)", "arm-B curve; α 0.15 circle", "29.6 / 0.310", "figures/F3_f1_tdet.csv", "circle at T-det 0.31, F1 ≈ 29.6 (csv 0.3102 / 29.58); STAC panel circle ≈ (0.30, 24); STAC panel title now 'mean over 5 folds'", "match", "known title issue is fixed in 2ece2f4"),
    ("Figure 3 (F5_earliness.png)", "arm-B markers", "80.2 / 38.4; 68.8 / 14.8; timer 34.4", "figures/F5_earliness.csv", "pink circle left ≈ (38, 80), square ≈ (73, 87.5); right circle ≈ (15, 69), timer ≈ (17, 34); arm-B clock at (100, 100) hidden under arm S", "match",
     "the official-window clock marker of arm B overlaps arm S at 100/100 (title says markers may overlap)"),
    ("Figure 4 (F1_signals_time.png)", "arm-B row", "complete", "figures/F1_signals_time.csv", "row 'Cosmos3-Edge B (500 episodes) — s = 8 steps/call'; failures 32, successes 468 running at t=0; failure curves present", "match", ""),
    ("Figure 5 (F6_signal_direction.png)", "arm-B markers", "67.3 / 48.4; 86.2 / 18.5", "figures/F6_signal_direction.csv", "TCE early ≈67, ACM early ≈48, TCE before-median ≈86, ACM before-median ≈18.5", "match", ""),
    ("Figure 6 (F8_transfer_matrix.png)", "arm-B row and column, both panels", "as table", "figures/F8_transfer_matrix.csv, transfer_matrix.csv",
     "left: row 62/69/58/70/40/70, column 60/64/64/64/53 (= table rounded); right (dst norm): row 62/68/58/69/47, column 65/64/63/64/54 (= csv dst_same_task)", "match", ""),
    ("Figure 6 (F8_transfer_matrix.png) title", "'… no models yet: Cosmos3-Edge B, two seeds'", "-", "figures/F8_transfer_matrix.png; transfer_matrix.md",
     "the title says Cosmos3-Edge B has no models while the figure shows a full Cosmos3-Edge B row; it refers to the two-seed set (c3B2), which does not exist", "imprecise",
     "says: 'no models yet: Cosmos3-Edge B, two seeds'; get: a reader sees 'Cosmos3-Edge B … no models' next to a populated row. Wording: drop the clause, or 'second noise seed of Cosmos3-Edge B not run'. Source: F8 PNG title, transfer_matrix.md line 'Sets without current in-domain protocol-B models'"),
    ("Figure 7 (F7_window.png)", "arm-B panel", "79.0/74.3, 65.7/65.7, 76.4/56.5, 75.6/66.1", "figures/F7_window.csv", "bars labelled 79/74, 66/66, 76/57, 76/66", "match", ""),
    ("Figures (F4_channels.png) / §2.4(f) arm B", "arm B 79 % in successes and 85 % in failures", "79 / 85", "figures/F4_channels.csv", "gripper share of TCE: success 0.7918, failure 0.8489", "match", ""),
    ("Figure captions", "captions of Figures 1–7", "unchanged in this diff", "git diff 8e8d4f5 3c870d6 -- REPORT.md", "no caption line changed; each still describes its figure (arm-B series added without caption change)", "match", ""),
]
rows = [dict(id=f"J2-{i + 1:03d}", location=a, quoted_text=b, claimed_value=c, source=d, rederived_value=e, status=f, note=g)
        for i, (a, b, c, d, e, f, g) in enumerate(R)]
with open(W + "/scripts/audit_r02d_j2_rows.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r["status"] for r in rows))
