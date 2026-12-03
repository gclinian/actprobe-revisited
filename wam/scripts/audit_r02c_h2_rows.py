"""H2 rows (pass 2B part 1). Values from scripts/audit_r02c_h2.py runs of 2026-11-21 ~04:05-04:20 (own driver, one
thread): bundled / diag / xfer / xfer_chain / boot. Pipeline values quoted for comparison from
results/an/transfer/pi0_bundled__pi05_full.csv and results/an/transfer_matrix.csv."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv

W = _WM_REPO
SRC_B = "own: scripts/audit_r02c_h2.py bundled (features data/an/features/pi05_full, bundled ckpts artifacts/table1/pi0_libero/allseen_run_*.pt)"
SRC_M = "own: scripts/audit_r02c_h2.py xfer/diag (data/an/pred/<src>/B/seen/fold*/actprobe/seed*/model.pt, test_scores.npz)"
R = [
    # §2.3(b) caption
    ("§2.3(b) caption", "lookup cross-fitted over all episodes … (72.2 / 74.8 / 71.5)", "74.8 (π0.5)", SRC_B + "; priors from train+val of each B fold applied to its test episodes, one AUROC over 1,500", "74.802", "match", "pass-2A item G2-013 now applied with the complete set"),
    ("§2.3(b) caption", "the per-fold values used in (c) are 73.8 / 77.0 / 70.5", "77.0 (π0.5)", "data/an/pred/pi05_full/B/seen/fold*/task_prior/det/test_scores.npz, pairs pooled within folds", "77.017", "match", ""),
    # §2.3(b) row
    ("§2.3(b) π0.5 row", "Pooled 73.1 ± 1.3", "73.1 ± 1.3", SRC_B, "73.082 ± 1.252 (runs 71.976 / 74.833 / 72.438)", "match", "equals pipeline per-run auroc_q025 exactly"),
    ("§2.3(b) π0.5 row", "Same-task 52.8 ± 0.6", "52.8 ± 0.6", SRC_B, "52.845 ± 0.590 (52.308 / 53.666 / 52.560)", "match", ""),
    ("§2.3(b) π0.5 row", "F1 at its own threshold 35.8 ± 0.4", "35.8 ± 0.4", SRC_B + "; own α-0.15 threshold per checkpoint (fcp on val successes of its released partition)", "35.798 ± 0.442; own τ = 0.2616 / 0.4518 / 0.2760 = pipeline zs_tau", "match", ""),
    ("§2.3(b) π0.5 row", "Successful episodes with an alarm 26 %", "26 %", SRC_B + "; share of the 1,359 successes with any score ≥ τ over the whole episode", "25.6 % (21.2 / 23.5 / 32.0 %)", "match", ""),
    ("§2.3(b) π0.5 row", "After label-free re-normalisation: pooled 72.5 ± 0.9", "72.5 ± 0.9", SRC_B + "; z-scoring on all target episodes",
     "own 72.551 ± 0.893; pipeline 72.550 (71.987 / 71.853 / 73.809)", "match",
     "on the rounding boundary: the pipeline's exact mean 72.5497 rounds to 72.5; our own normalisation (std + 1e-8) gives 72.5507 -> 72.6. Not an error; '72.5' is correct for the pipeline's value"),
    ("§2.3(b) π0.5 row", "re-normalised same-task 55.5 ± 0.5", "55.5 ± 0.5", SRC_B, "55.503 ± 0.532", "match", ""),
    ("§2.3(b) π0.5 row", "Target's own lookup table 74.8", "74.8", SRC_B, "74.802", "match", ""),
    ("§2.3(b) π0.5 row", "STAC-Single pooled / same-task 57.3 / 59.9", "57.3 / 59.9", "own: cumulative TCE (chunk_mse) window max, window over all 1,500 episodes", "57.327 / 59.917", "match", ""),
    ("§2.3(b) π0.5 row", "cohort of the transfer: all 1,500 episodes, 141 failures", "1,500 / 141", "data/an/features/pi05_full/metrics_logs", "1,500 / 141", "match", ""),
    # §2.4(c)
    ("§2.4(c) π0.5 row", "Shipped π0 detector, unchanged: 73.1 ± 1.3 / 52.8 ± 0.6", "73.1 ± 1.3 / 52.8 ± 0.6", SRC_B, "73.082 ± 1.252 / 52.845 ± 0.590", "match", ""),
    ("§2.4(c) π0.5 row", "action inputs zeroed: pooled 72.6 ± 1.0", "72.6 ± 1.0", SRC_B + "; both z-scored action inputs set to 0 (= training mean)", "72.584 ± 1.005 (71.723 / 73.993 / 72.036)", "match", ""),
    ("§2.4(c) π0.5 row", "Target's own per-task lookup table 74.8", "74.8", SRC_B, "74.802", "match", ""),
    ("§2.4(c) π0.5 row", "Rank correlation of per-task failure rates, π0 vs target 0.39", "0.39", "own Spearman over 10 tasks: pi0_released features vs pi05_full features", "0.3891", "match", ""),
    ("§2.4(c) prose", "On π0.5 — the same model family and chunk setting as the π0 it was trained on", "same chunk setting", "data/an/features/{pi05_full,pi0_released}/meta.json", "both H = 50, s = 5", "match", ""),
    ("§2.4(c) prose", "the pooled score is almost all task prior, as on Light-WAM (72.6 of the pooled 73.1 without any action input)", "72.6 of 73.1", SRC_B, "72.58 of 73.08 (difference 0.5; Light-WAM 1.6, arm S 3.6)", "match", ""),
    ("§2.4(c) prose", "among rollouts of the same task the detector is barely above chance (52.8 ± 0.6; 55.5 after re-normalisation)", "barely above chance",
     "own group bootstrap (scripts/audit_r02c_h2.py boot: 500 draws, (task, init) groups resampled within task, 500 groups)",
     "52.84 (each checkpoint 52.3–53.7); 95 % interval of the 3-checkpoint mean [46.7, 58.7]; 19 % of draws ≤ 50; per-checkpoint intervals [45.7, 58.7], [46.7, 60.3], [46.1, 59.4]",
     "imprecise",
     "says: 'barely above chance (52.8 ± 0.6 …)'; get: the ± 0.6 is over checkpoints only; resampling episodes the interval [46.7, 58.7] includes 50, so 'above chance' is not established. "
     "Wording: 'among rollouts of the same task it is indistinguishable from chance (52.8 ± 0.6 over the three checkpoints; 95 % group-bootstrap interval [46.7, 58.7]; 55.5 after re-normalisation)'. Source: own bootstrap, scripts/audit_r02c_h2.py boot"),
    ("§2.4(c) prose", "far below its 62.1 / 71.7 on SmolVLA", "62.1 / 71.7", "pass-1 F3 rows (arm S, own driver) vs 52.8 / 55.5", "52.8 / 55.5 against 62.1 / 71.7 (gaps 9.3 / 16.2)", "match", ""),
    # §2.4(e) matrix
    ("§2.4(e) π0.5 diagonal", "*57.7* (own cross-validated value with the all-episode window)", "57.7", "own OOF same-task over 5 folds × 3 seeds (test_scores.npz), window over all episodes", "57.725 (per-fold window: 57.725; pooled 74.525 / 76.206)", "match",
     "pipeline 57.7134 vs own 57.725 (tie convention; both 57.7)"),
    ("§2.4(e) π0 → π0.5", "58.4 ± 4.2", "58.4 ± 4.2", SRC_M,
     "own 58.469 ± 4.148 (1e-6 grid rounding of ties) / 58.435 ± 4.166 with the pipeline's chained tie rule (TIE_TOL 1e-6); csv 58.434 ± 4.167", "match",
     "the displayed digit depends on the tie convention (58.5 ± 4.1 with grid rounding); the report follows the pipeline's documented convention"),
    ("§2.4(e) SmolVLA (earlier) → π0.5", "56.1 ± 1.9", "56.1 ± 1.9", SRC_M, "56.133 ± 1.870", "match", ""),
    ("§2.4(e) arm S → π0.5", "57.9 ± 2.4", "57.9 ± 2.4", SRC_M, "57.942 ± 2.399", "match", ""),
    ("§2.4(e) Light-WAM → π0.5", "57.9 ± 3.5", "57.9 ± 3.5", SRC_M, "57.886 ± 3.453", "match", ""),
    ("§2.4(e) π0.5 → π0", "61.3 ± 1.7", "61.3 ± 1.7", SRC_M, "61.308 ± 1.659", "match", ""),
    ("§2.4(e) π0.5 → SmolVLA (earlier)", "69.5 ± 0.6", "69.5 ± 0.6", SRC_M + " (3,000 target episodes)", "69.471 ± 0.644", "match", ""),
    ("§2.4(e) π0.5 → arm S", "73.2 ± 1.6", "73.2 ± 1.6", SRC_M, "73.197 ± 1.616", "match", ""),
    ("§2.4(e) π0.5 → Light-WAM", "36.6 ± 1.8", "36.6 ± 1.8", SRC_M, "36.597 ± 1.769", "match", ""),
    ("§2.4(e) other 16 cells", "π0, SmolVLA, arm S, Light-WAM rows/columns unchanged", "unchanged", "git show f208a4b:results/an/transfer_matrix.csv vs current", "16 non-π0.5 cells, max |diff| 0.0; report cells identical to pass 2A", "match", ""),
    # prose ranges
    ("§2.4(e) prose", "Between VLAs a trained probe carries over (56–74 …)", "56–74", "matrix VLA→VLA off-diagonal cells (own/csv)", "56.13 (SmolVLA→π0.5) … 73.65 (SmolVLA→arm S)", "match", ""),
    ("§2.4(e) prose", "within about three points of the target's own value, except the π0 probe, which is 3–7 points below on SmolVLA", "≤ 3; 3–7",
     "matrix cells minus target diagonal (π0 62.8, SmolVLA 69.4, π0.5 57.7, arm S 72.9)",
     "non-π0 probes: −1.6 … +0.7 (SmolVLA→π0.5 −1.6, π0.5→π0 −1.5); π0 probe: −2.8 (SmolVLA), −6.9 (arm S), +0.7 (π0.5)", "match",
     "true; with the complete set all non-π0 probes are within 1.6 points, so 'within about two points' would be tighter"),
    ("§2.4(e) prose", "among the VLAs, and with that exception, what a target allows is set by the target more than by where the probe was trained", "target > source",
     "spread of VLA-probe cells down a column vs along a row (non-π0 probes)",
     "columns (other VLA probes, without π0's): π0 61.3–62.5 (1.2), SmolVLA 69.5–69.8 (0.3), π0.5 56.1–57.9 (1.8), arm S 73.2–73.6 (0.4); rows 56.1–73.6 (17.5), 61.3–73.2 (11.9), 57.9–69.8 (11.9)", "match",
     "pass-2A item G2-033 now restricted to the VLAs as proposed; supported"),
    ("§2.4(e) prose", "π0.5 gets 56–58 from every other policy's probe", "56–58", "π0.5 column (π0, SmolVLA, arm S, Light-WAM probes)", "56.13 / 58.43 / 57.94 / 57.89 -> 56.1–58.4", "match", "'every other policy' includes the Light-WAM probe (57.9)"),
    ("§2.4(e) prose", "the two SmolVLA sets 62–74", "62–74", "SmolVLA (earlier) and arm S columns, all other probes", "66.6, 69.5, 69.8, 63.6 (Light-WAM) / 66.0, 73.6, 73.2, 62.2 (Light-WAM) -> 62.2–73.6", "match", ""),
    ("§2.4(e) prose", "This does not hold for Light-WAM as a target", "-", "Light-WAM column", "own probe 68.1 vs VLA probes 36.6–47.0", "match", ""),
    ("§2.4(e) prose", "From any VLA to Light-WAM it falls below chance (36.6–47.0)", "36.6–47.0", "Light-WAM column", "47.02 (π0) / 38.52 / 36.60 (π0.5) / 41.13 -> 36.6–47.0", "match", ""),
    ("§2.4(e) prose", "a probe trained on Light-WAM reaches 58–64 on the VLAs", "58–64", "Light-WAM row", "61.5 / 63.6 / 57.9 / 62.2 -> 57.9–63.6", "match", ""),
    ("§2.4(e) Figure 6 caption", "Left: the matrix of the table above (the probe's own normalisation); right: the same with the two inputs re-normalised on the target without labels", "two panels",
     "figures/F8_transfer_matrix.png (opened)", "left panel = table (integers; π0.5 row 61 / 69 / 58 / 73 / 37; column 58 / 56 / 58 / 58); right panel titled 'label-free target normalisation'; Cosmos3-Edge B 'no models yet'", "match",
     "pass-2A item G3-035 applied; figure labels the earlier SmolVLA set just 'SmolVLA'"),
    ("§2.3 bullet (Light-WAM)", "own rollouts the method works about as well as on a VLA among same-task rollouts (68.1; VLAs 58–73)", "58–73", "in-domain same-task values: π0 65.1, SmolVLA 69.4, π0.5 57.7, arm S 72.9 (report §2.3(c))", "57.7–72.9 -> 58–73", "match", "range only; the π0.5 value itself is another fork's row"),
]
rows = [dict(id=f"H2-{i + 1:03d}", location=a, quoted_text=b, claimed_value=c, source=d, rederived_value=e, status=f, note=g)
        for i, (a, b, c, d, e, f, g) in enumerate(R)]
with open(W + "/scripts/audit_r02c_h2_rows.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r["status"] for r in rows))
