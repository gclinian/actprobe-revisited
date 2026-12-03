"""F3 rows (round-2 audit, REPORT.md @ 9322ee6, §2.2 bullets 4-6, §2.3(b), §2.4(a)-(c), (e), (f)).
Values: own recomputation (audit_r02_f3_bundled.py, audit_r02_f3_signals.py) and reads of the pipeline files named in
`source`. Writes scripts/audit_r02_f3_rows.csv."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv

W = _WM_REPO
OWN_B = "own: scripts/audit_r02_f3_bundled.py (official network class, own loading / z-scoring / window / AUROC)"
OWN_S = "own: scripts/audit_r02_f3_signals.py (from data/an/features/<tag>/metrics_logs)"
TB = "results/an/transfer/pi0_bundled__{}.csv"
R = []


def a(loc, qt, cv, src, rv, st="match", note=""):
    R.append([loc, qt, cv, src, rv, st, note])


# ---- §2.2 bullets 4-6
a("§2.2 b4", "shipped π0 detector on SmolVLA (earlier run), pooled", "60.7 ± 4.9", TB.format("smolvla_lw") + "; " + OWN_B,
  "60.706 ± 4.928 (own) = csv 60.706 ± 4.928 (pop. std over 3 checkpoints)")
a("§2.2 b4", "same-task", "60.0 ± 6.0", TB.format("smolvla_lw") + "; " + OWN_B, "59.976 ± 5.955 (own); csv 59.976 ± 5.954")
a("§2.2 b4", "after label-free re-normalisation, pooled", "78.0 ± 1.4", TB.format("smolvla_lw") + "; " + OWN_B, "77.965 ± 1.384")
a("§2.2 b4", "after re-normalisation, same-task", "69.2 ± 0.1", TB.format("smolvla_lw") + "; " + OWN_B, "69.161 ± 0.103")
for q, cv, rv, note in [
    ("ActProbe 83.0 → 80.9 (overlap first 8)", "83.0 → 80.9", "pair-pooled 83.024 → 80.851; mean over 15 runs 82.869 → 80.700",
     "values are pair-pooled over the 15 runs (ΣU/Σpairs), not run means (82.9 → 80.7); see global note"),
    ("STAC-Single 75.4 → 70.4", "75.4 → 70.4", "pair-pooled 75.391 → 70.440; mean 75.357 → 70.383", ""),
    ("same-task ActProbe 69.4 → 66.5", "69.4 → 66.5", "pair-pooled 69.435 → 66.469; mean 69.365 → 66.315", "mean would give 66.3"),
    ("same-task STAC 68.8 → 64.0", "68.8 → 64.0", "pair-pooled 68.832 → 63.990; mean 68.789 → 63.838", "mean would give 63.8"),
]:
    a("§2.2 b5", q, cv, "results/an/smolvla_lw{,_ov8}/metrics.csv + metrics_agg.csv (B, seen, q=0.25, all)", rv, "match", note)
a("§2.2 b6", "gripper carries about 78 % of the consistency error for SmolVLA", "about 78 %",
  "results/an/smolvla_lw/signals.csv channels; " + OWN_S, "pooled over calls k≥1: 78.6 % successes, 78.4 % failures (own = csv)")
a("§2.2 b6", "without the gripper STAC-Single drops from 75.4 to 69.5", "69.5", "results/an/smolvla_lw_env6/metrics_agg.csv",
  "pair-pooled 69.537; mean 69.505")
a("§2.2 b6", "while ActProbe stays at 82.9", "82.9", "results/an/smolvla_lw_env6/metrics_agg.csv", "pair-pooled 82.886; mean 82.749",
  "match", "pair-pooled; the run mean is 82.7")

# ---- §2.3(b)
cells = [
    ("smS_env7", "SmolVLA arm S", [("Pooled", "63.3 ± 4.8", "63.306 ± 4.779 (own = csv)"),
                                   ("Same-task", "62.1 ± 4.7", "own 62.060 ± 4.709; csv 62.072 ± 4.696"),
                                   ("F1 at its own threshold", "26.7 ± 2.2", "zs_f1 26.732 ± 2.209"),
                                   ("Successful episodes with an alarm", "21 %", "zs_false_alarm_any 0.207"),
                                   ("re-normalised pooled / same-task", "79.3 ± 1.5 / 71.7 ± 0.3", "own 79.302 ± 1.475 / 71.683 ± 0.287"),
                                   ("Target's own lookup table", "72.2", "ref_crossfit_lookup_auroc 72.153"),
                                   ("STAC-Single pooled / same-task", "76.5 / 72.6", "ref_all_stac 76.512 / 72.634")]),
    ("lwL_env7", "Light-WAM", [("Pooled", "73.2 ± 0.5", "73.218 ± 0.461 (own = csv)"),
                               ("Same-task", "48.4 ± 7.4", "48.434 ± 7.407 (own = csv)"),
                               ("F1 at its own threshold", "29.7 ± 0.5", "zs_f1 29.670 ± 0.542"),
                               ("Successful episodes with an alarm", "37 %", "zs_false_alarm_any 0.373"),
                               ("re-normalised pooled / same-task", "72.6 ± 1.9 / 45.6 ± 1.6", "own 72.581 ± 1.852 / 45.648 ± 1.645"),
                               ("Target's own lookup table", "71.5", "ref_crossfit_lookup_auroc 71.456"),
                               ("STAC-Single pooled / same-task", "39.5 / 34.8", "ref_all_stac 39.538 / 34.817")]),
]
for tag, lab, cs in cells:
    for c, cv, rv in cs:
        a("§2.3(b)", f"{lab}: {c}", cv, TB.format(tag) + ("; " + OWN_B if "own" in rv else ""), rv)
a("§2.3(b)", "Cosmos3-Edge arm A: n/a (2 failures)", "n/a (2 failures)", TB.format("c3A_env7") + "; summary_transfer.md l.48",
  "n_fail_dst = 2 -> 'n/a (2 failures)'")
a("§2.3(b)", "caption 'mean ± std over the three checkpoints'", "std", OWN_B, "values reproduce only with the population std (ddof 0)",
  "imprecise", "say 'mean ± population std over the three checkpoints'")
a("§2.3(b)/§2.4(c) vs §2.3(c)", "Target's own lookup table 72.2 (arm S) / 71.5 (Light-WAM) here, 73.8 / 70.5 in §2.3(c) and §2.6",
  "two values", "transfer csv ref_crossfit_lookup_auroc vs results/an/<tag>/metrics_agg.csv task_prior pair_pooled",
  "72.153 = roc_auc of the concatenated out-of-fold priors over all 500 episodes (trained on train+val); 73.843 / 70.538 = pair-pooled within-fold AUROC of protocol B",
  "imprecise", "add to the §2.3(b) caption: 'lookup table: cross-fitted over all target episodes and scored as one set, hence 72.2 / 71.5 against the per-fold 73.8 / 70.5 of (c)'")

# ---- §2.4(a)
t5 = [("π0 (released features)", "pi0_released", "1.31", "1.3054", "65.1", "65.131", "0.96", "0.9598", "37.7", "37.733"),
      ("SmolVLA (earlier run)", "smolvla_lw", "2.04", "2.0423", "69.9", "69.919", "0.97", "0.9651", "31.9", "31.942"),
      ("SmolVLA arm S", "smS_env7", "2.40", "2.3992", "72.6", "72.634", "0.97", "0.9695", "33.7", "33.667"),
      ("Light-WAM", "lwL_env7", "0.79", "0.7850", "34.7", "34.718", "0.97", "0.9675", "29.9", "29.871")]
for lab, tag, r1, o1, a1, o2, r2, o3, a2, o4 in t5:
    for c, cv, rv in (("TCE ratio failures/successes", r1, o1), ("same-task AUROC of TCE", a1, o2),
                      ("ACM ratio", r2, o3), ("same-task AUROC of ACM", a2, o4)):
        a("§2.4(a) Table 5", f"{lab}: {c}", cv, f"results/an/{tag}/signals.csv (direction, early); " + OWN_S, f"{rv} (own = csv)")
a("§2.4(a)", "Light-WAM without the gripper: ratio 0.65, same-task AUROC 28.4", "0.65 / 28.4",
  "results/an/lwL_env6/signals.csv; " + OWN_S, "0.6514 / 28.388 (own = csv)")
a("§2.4(a)", "caption: 'median over episodes of the episode-mean signal inside the early window'", "definition",
  "scripts/wm_an_signals.py direction_rows", "window = first min(L, ceil(0.25 × longest episode of the task among ALL episodes of the set)) calls; TCE averaged over calls 1..c−1 (call 0 excluded), ACM over 0..c−1",
  "imprecise", "add: 'early window computed over all episodes of the set (not per test split); TCE without the first query, whose value is 0 by definition'")
a("§2.4(a) b1", "For the VLAs a failing rollout has a higher consistency error from early on and slightly smaller actions", "direction",
  "Table 5 values", "TCE ratio 1.31–2.40 > 1, ACM ratio 0.96–0.97 < 1 for π0, SmolVLA, arm S")

# ---- §2.4(b)
a("§2.4(b) 1", "trained with action loss on chunk steps 0–7 only", "0–7",
  "weights/lightwam/lightwam-checkpoints/lightwam_libero_10/config.yaml l.290-294",
  "loss.action_temporal_weighting: enabled, num_prefix_steps 8, prefix_weight 1.0, tail_weight 0.0")
a("§2.4(b) 1", "the official evaluation executes 10 steps and the detector compares the previous chunk's steps 10–31 with the new chunk",
  "s = 10, H = 32", "data/an/features/lwL_env7/meta.json", "H 32, s 10, overlap 22: prev[10:32] vs cur[0:22]")
a("§2.4(b) 1", "The consistency error therefore compares outputs that never carried a loss with trained ones", "claim",
  "config.yaml + meta.json", "prev[10:32] is all untrained; of cur[0:22] only positions 0–7 carried a loss, 8–21 did not",
  "imprecise", "'…compares the previous chunk's untrained steps 10–31 with the new chunk's steps 0–21, of which only 0–7 carried a loss'")
a("§2.4(b) 2", "relative disagreement 0.46 (Light-WAM, successes) against 0.09–0.10 for SmolVLA", "0.46 / 0.09–0.10",
  "results/an/{lwL,smS,smolvla_lw}/disagreement.csv; " + OWN_S, "r_full env7 successes: 0.458 / 0.092 (earlier run) / 0.098 (arm S) (own = csv)",
  "imprecise", "numbers right, but 'far more than a VLA's' is shown against SmolVLA only; π0 (released) is 0.247; and overlaps differ (22 vs 40 steps). Suggest adding '(π0: 0.25; over the first 8 overlap steps 0.30 against 0.06)'")
a("§2.4(b) 3", "Light-WAM: median per-episode rank correlation +0.24 in successes, +0.39 in failures", "+0.24 / +0.39",
  "results/an/tce_motion.csv; " + OWN_S, "+0.2435 / +0.3871 (own = csv 0.244 / 0.387)")
a("§2.4(b) 3", "SmolVLA's −0.13 / −0.35", "−0.13 / −0.35", "results/an/tce_motion.csv; " + OWN_S,
  "earlier run −0.1306 / −0.347; arm S −0.0925 / −0.3368", "imprecise",
  "the values are the earlier run's; write 'SmolVLA's (earlier run −0.13 / −0.35; arm S −0.09 / −0.34)'")
a("§2.4(b) 3", "Cosmos3-Edge's in arm A is −0.13 (198 successes)", "−0.13 (198)", "results/an/tce_motion.csv; " + OWN_S,
  "−0.1334 over 198 successes (own = csv)")
a("§2.4(b) 3", "'consistency error rises with how much the arm moves'", "definition", "scripts/wm_an_tce_motion.py",
  "Spearman over queries k≥1 of TCE WITHOUT the gripper (tce_sse_trans+rot) vs squared executed translation+rotation (acm_ss_trans+rot)",
  "imprecise", "add '(consistency error and motion both without the gripper dimension)'")

# ---- §2.4(c)
for lab, tag, row in (("SmolVLA arm S", "smS_env7", [("shipped unchanged pooled / same-task", "63.3 ± 4.8 / 62.1 ± 4.7", "63.306 ± 4.779 / 62.060 ± 4.709 (own)"),
                                                      ("action inputs zeroed: pooled", "59.7 ± 1.6", "own 59.705 ± 1.563 (csv 'no action features' 59.705 ± 1.563)"),
                                                      ("own lookup table", "72.2", "72.153"),
                                                      ("rank correlation of per-task failure rates π0 vs target", "0.50", "own Spearman 0.4985 (csv 0.498)")]),
                      ("Light-WAM", "lwL_env7", [("shipped unchanged pooled / same-task", "73.2 ± 0.5 / 48.4 ± 7.4", "73.218 ± 0.461 / 48.434 ± 7.407 (own)"),
                                                 ("action inputs zeroed: pooled", "71.6 ± 0.4", "own 71.636 ± 0.380 (csv 71.630 ± 0.378)"),
                                                 ("own lookup table", "71.5", "71.456"),
                                                 ("rank correlation π0 vs target", "0.79", "own Spearman 0.789 (csv 0.789)")])):
    for c, cv, rv in row:
        a("§2.4(c)", f"{lab}: {c}", cv, TB.format(tag) + "; " + OWN_B, rv)
a("§2.4(c) prose", "On SmolVLA … same-task 62.1; 71.7 after re-normalising", "62.1 / 71.7", TB.format("smS_env7"), "62.072 / 71.683")
a("§2.4(c) prose", "pooled 73.2 is π0's knowledge of which tasks are hard (71.6 without any action input; hard tasks coincide)", "claim",
  TB.format("lwL_env7"), "zeroed 71.6 vs full 73.2; Spearman 0.79; same-task 48.4", "match",
  "consistent with the numbers; 'at chance (48.4)': per-checkpoint 56.2 / 38.5 / 50.6, so 'at chance on average, unstable across checkpoints'")

# ---- §2.4(e)
TM = "results/an/transfer_matrix.csv (src normalisation, same-task q=0.25)"
for q, cv, rv in [("π0 → SmolVLA", "66.6 ± 5.3", "66.558 ± 5.299"), ("π0 → arm S", "66.0 ± 6.3", "65.983 ± 6.307"),
                  ("π0 → Light-WAM", "47.0 ± 7.6", "47.021 ± 7.649"), ("SmolVLA → π0", "62.5 ± 1.6", "62.541 ± 1.614"),
                  ("SmolVLA → arm S", "73.6 ± 0.9", "73.650 ± 0.945"), ("SmolVLA → Light-WAM", "38.5 ± 3.2", "38.515 ± 3.222"),
                  ("arm S → π0", "62.1 ± 1.4", "62.052 ± 1.428"), ("arm S → SmolVLA", "69.8 ± 0.7", "69.829 ± 0.703"),
                  ("arm S → Light-WAM", "41.1 ± 2.4", "41.131 ± 2.391"), ("Light-WAM → π0", "61.5 ± 3.0", "61.534 ± 2.973"),
                  ("Light-WAM → SmolVLA", "63.6 ± 4.3", "63.631 ± 4.348"), ("Light-WAM → arm S", "62.2 ± 3.6", "62.248 ± 3.580"),
                  ("diagonal SmolVLA", "69.4", "69.435"), ("diagonal arm S", "72.9", "72.909"), ("diagonal Light-WAM", "68.1", "68.128")]:
    a("§2.4(e)", q, cv, TM, rv)
a("§2.4(e)", "diagonal π0 62.8; caption 'diagonal = the policy's own cross-validated value'", "62.8", TM + "; results/an/pi0_released/metrics_agg.csv",
  "62.794 = in-domain OOF with the window over ALL episodes; the protocol-B seen value quoted in §2.2/2.3(c)/2.4(d) is 65.1 (per-fold window)",
  "imprecise", "caption: 'diagonal = the policy's own cross-validated value, with the early window taken over all its episodes as in the other cells (π0: 62.8; 65.1 with the per-fold window used in the other tables)'")
a("§2.4(e) prose", "Between VLAs a trained probe carries over (62–74, close to each target's own value)", "62–74",
  TM, "VLA→VLA cells 62.1–73.6; differences to the target's diagonal: −0.7 … +0.7 except π0→SmolVLA −2.8 and π0→arm S −6.9",
  "imprecise", "'(62–74; within 1 point of the target's own value, except the π0 probe, 3–7 points below on SmolVLA)'")
a("§2.4(e) prose", "From any VLA to Light-WAM it falls below chance (38–47)", "38–47", TM, "38.515, 41.131, 47.021",
  "rounding", "38.5 rounds to 39 (38.515); write '38.5–47.0' or '39–47'")
a("§2.4(e) prose", "a probe trained on Light-WAM reaches 62–64 on the VLAs", "62–64", TM, "61.534, 63.631, 62.248 -> 62–64")

# ---- §2.4(f)
a("§2.4(f)", "The gripper dimension carries 51–78 % of the env-space consistency error for all policies here", "51–78 %",
  "results/an/{smolvla_lw,smS_env7,lwL_env7,c3A_env7}/signals.csv channels (pooled); " + OWN_S,
  "pooled over calls k≥1 by outcome: SmolVLA 78.4/78.6, arm S 77.3/79.4, Light-WAM 61.4 (succ) / 85.3 (fail), Cosmos3 arm A 78.4 (succ) / 61.9 (2 fail) -> 61–85 %; episode medians 54–84 %",
  "wrong", "'carries 61–85 % of the env-space consistency error (pooled over queries; Light-WAM 61 % in successes and 85 % in failures)'; "
  "no current file gives 51 % (the Light-WAM format-check smoke gives 54 %); §4 item 9 'half to three quarters' should follow")

with open(W + "/scripts/audit_r02_f3_rows.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "location", "quoted_text", "claimed_value", "source", "rederived_value", "status", "note"])
    for i, r in enumerate(R):
        w.writerow([f"F3-{i + 1:03d}"] + r)
from collections import Counter
print(len(R), Counter(r[5] for r in R))
