"""[exp-Audit6] Assembly of results/audit/round-06.csv and the level-2 comparison table (scratch/audit6/l2_table.md).
Level-2 values are read from scratch/audit6/l2.json and g2g4.json (scripts/audit6_l2.py, audit6_g2g4.py); level-1 values
were looked up in the named files and are written here as read. Status vocabulary as results/audit/round-08.csv."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import csv
import json
from pathlib import Path

import numpy as np
from scipy import stats

RUN = Path(_AUDIT_ROOT)
L2 = json.load(open(RUN / "scratch/audit6/l2.json"))
G = json.load(open(RUN / "scratch/audit6/g2g4.json"))
MC = json.load(open(RUN / "scratch/audit6/methodchecks.json"))


def v(k, s=1.0, d=3, iv=True, sign=False):
    x = L2[k]
    f = (lambda y: f"{s * y:+.{d}f}") if sign else (lambda y: f"{s * y:.{d}f}")
    out = f(x["point"])
    if iv and "init" in x:
        out += f" [init {f(x['init'][0])}, {f(x['init'][1])}]"
        if "task" in x:
            out += f" [task {f(x['task'][0])}, {f(x['task'][1])}]"
    return out


def wil(k, n, z=1.959964):
    p = k / n
    dd = 1 + z * z / n
    c = (p + z * z / (2 * n)) / dd
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / dd
    return f"[{100 * (c - h):.1f}, {100 * (c + h):.1f}]"


rows = []


def R(doc, loc, quoted, src, locator, rederived, status, note="", level=1, part=None):
    rows.append(dict(document=doc, location=loc, quoted=quoted, source_file=src, source_locator=locator,
                     rederived=rederived, match=status, note=note, level=level, part=part or doc))


RP = "rounds/06/REPORT.md"
PRE = "pre-rebuild value (= results_before_gpu0_rerun/sensor, the state of 2026-11-19); the rebuilt value is in 'rederived'"
# ------------------------------------------------------------------------------------------------ rounds/06 §0 - §2
R(RP, "L3", "Plan written 2026-11-19 10:15 ... no episode of this round exists yet", "JOURNAL.md L763; episode records",
  "journal '10:15 Round 6 planned'; first t_start of _validate_sensor 10:24:27, campaign 7 16:38:09, campaign 8 22:48:46",
  "journal entry 10:15 (present in the first commit b9509c6); first round-6 episode 10:24:27", "match",
  "git cannot establish 10:15: the repository starts 2026-11-20 00:31 (b9509c6); rests on the journal")
R(RP, "L15", "correlation 0.48", "results/rep/A1_icc.csv", "pooled icc_pair", f"{v('A1_clean_exact_all', iv=False)} (own); file 0.4793 (= snapshot 0.479)", "match", level=2)
R(RP, "L20", "With every object 3 mm away the correlation with the original scene is 0.22", "results_before_gpu0_rerun/perturb/S3_different_noise.csv; results/perturb/S3",
  "level 3000 pooled icc_cross", f"snapshot 0.216; rebuilt 0.213; own {v('S3_cross_3000um', iv=False)}", "match",
  "historical motivation text (2026-11-19); the rebuilt value rounds to 0.21", level=2)
R(RP, "L42-46", "noise seeds 0, 2, 3 ... 2 grey levels ... 1,500 episodes", "data/smolvla_nominal/campaign7/episodes.jsonl",
  "seed, image_noise_sd", "1,500 records, seeds 0 / 2 / 3 x 500, image_noise_sd 2.0", "match", level=2)
R(RP, "L48", "the clean re-run floor is 0.2 %, a 0.1 mm displacement gives 15.2 %, a fresh noise seed 18.5 %", "results_before_gpu0_rerun/perturb/S1, S2; results/perturb",
  "S1 (a) same outcome; S2 100 um dis_vs_level0, fresh_noise_level0_vs_s2_5",
  f"snapshot 0.2 (499 of 500 same) / 15.2 / 18.5; rebuilt 0.0 (500 of 500) / 15.8 / 18.7; own {L2['S1_floor_level0_vs_c1_seed0']['point']:.1f} / {v('S2_flips_vs_level0_100um', d=1, iv=False)} / {v('S2_fresh_noise_level0_vs_s2_5', d=1, iv=False)}",
  "match", "plan text of 2026-11-19 (pre-rebuild values, correct then); all three differ after the rebuild", level=2)
R(RP, "L50-51", "clean among themselves: 0.48-0.49", "results/rep/A1_icc.csv", "pooled icc_pair, icc_anova", "0.479 (pairwise), 0.485 (ANOVA)", "match")
R(RP, "L54-56", "3 mm level of campaign 4 ... noise seeds 2 and 3: 1,000 episodes; ... three rollouts per displaced scene",
  "data/smolvla_nominal/campaign8, campaign4_valid", "method checks (ii), (iii)", "1,000 records, seeds 2 / 3 x 500 scenes, displacement equal to campaign 4 in 1,000 of 1,000", "match", level=2)
R(RP, "L58-59", "now with three against five rollouts", "results/perturb_rep/D2_cross.csv; own count",
  "original exact replicates per scene", "pipeline: 5 (KITCHEN / STUDY) or 6 (LIVING_ROOM, seed 1 included); lead check: 5", "match",
  "plan wording; the pipeline uses six in five tasks")
R(RP, "L61-62", "SmolVLA workers of 2.6 GB each ... never more than six workers", "data/smolvla_nominal/campaign8/launches.txt; JOURNAL",
  "", "campaign 8: 6 workers (22:48), 5 + 1 (01:36, 03:09); campaign 7: 5 workers", "not-checked", "plan; the 2.6 GB per worker was not looked up")
R(RP, "L67-75", "Q26 (a) 12-22 %, (b) >= 0.40 / >= 0.40, (c) < 4 points; Q27 (a) 0.40-0.55, (b) 0.17-0.27 (campaign 4, one rollout: 0.22); confidence 75 %",
  "predictions.tsv Q26 / Q27 prediction column; git", "audit6_predhist.py",
  "same ranges in predictions.tsv; section 2 identical in both commits of rounds/06/REPORT.md; 0.22 = snapshot 0.216 (rebuilt 0.213)", "match")
R(RP, "L81", "GPU 0 faulted for every newly started SmolVLA process from 10:24 on", "logs/sensor/gpu0_xid_dmesg.txt",
  "first Xid of 2026-11-19", "10:24:34 (one earlier Xid on 2026-11-18 13:18)", "match", "'every newly started process' not verifiable from the log")
R(RP, "L82", "both campaigns therefore ran on GPU 1 only, after campaign 5 had left it", "episode records",
  "gpu field; t_start / t_end", "campaigns 7 and 8: gpu '1' in 1,500 / 1,000 records; campaign 5 last t_end 16:31:27, campaign 7 first t_start 16:38:09", "match", level=2)
R(RP, "L83-86", "6 of 6 recordings bit for bit; scene identical in 20 of 20 cells; realised noise sd 2.007 / 2.015", "results/sensor/validation.md (rebuilt and snapshot)",
  "(a), (b), (c)", "PASS 6 of 6; PASS 20 of 20; sd 2.0070 / 2.0153", "match")
R(RP, "L87-89", "exceeded it by 0.03-0.06", "results_before_gpu0_rerun/perturb_rep/validation.md", "(6) original rule, largest exceedance",
  "0.028 (action), 0.027 (chunks_env), 0.0625 (chunks)", "match",
  "the REBUILT results/perturb_rep/validation.md now says 'FAIL: 4' (record-format check, provenance fields of campaign4_valid); see observations")
# ------------------------------------------------------------------------------------------------ §3.1 (pre-rebuild text)
R(RP, "L93", "22:49; campaign 7 complete: 1,500 episodes, 0 crashes, 0 with non-finite values", "campaign7/episodes.jsonl; results/sensor/summary.md N0",
  "error records; non-finite check", "1,500 records, 0 error records, last t_end 22:47:24; non-finite 0 of 1,500 (N0)", "match", level=2)
R(RP, "L93", "own check ... agrees: 30.9 % against 31.1 %", "results/sensor/N1_failure_rate.csv pooled", "fail_noisy, fail_clean_matched",
  f"rebuilt 30.9 against 30.9; own {v('N1_fail_noisy', 1, 2, False)} / {v('N1_fail_clean_matched', 1, 2, False)}", "wrong", PRE, level=2)
R(RP, "L93", "own check ... 0.452 [0.379, 0.509]", "lead check output (not in a file)", "",
  f"point = pipeline 0.452 (own {v('N3_icc_noisy', iv=False)}); the interval of the lead's check is recorded nowhere", "no-source",
  "lead_check_replan.py reads data/smolvla_nominal/campaign1/2 by path (the GPU-0 originals); not re-run here")
R(RP, "L93", "own check ... 16.9 % [14.7, 19.1]", "lead check output (not in a file)", "",
  f"point = pipeline 16.9 (own {v('N2_disagree_same_seed', 1, 2, False)}); pipeline interval [14.7, 19.2]", "no-source", "as above")
R(RP, "L100", "With image noise 30.9 % [28.0, 33.7]", "results/sensor/N1_failure_rate.csv", "pooled fail_noisy", f"30.9 [28.0, 33.7]; own {v('N1_fail_noisy', 1, 2)}", "match", level=2)
R(RP, "L100", "Clean, same cells and seeds 31.1 %", "results/sensor/N1_failure_rate.csv", "pooled fail_clean_matched", f"30.9 [28.0, 33.7]; own {v('N1_fail_clean_matched', 1, 2)}", "wrong", PRE, level=2)
R(RP, "L100", "difference -0.2 [-2.3, +1.9]", "results/sensor/N1_failure_rate.csv", "diff_noisy_minus_clean_matched", f"-0.1 [-2.1, +2.0]; own {v('N1_noisy_minus_clean_matched', 1, 2, sign=True)}", "wrong", PRE, level=2)
R(RP, "L100", "Clean, all exact replicates 31.9 %", "results/sensor/N1_failure_rate.csv", "fail_clean_exact", f"31.9; own {v('N1_fail_clean_exact', 1, 2, False)}", "match", level=2)
R(RP, "L101", "0.452 [0.378, 0.516]", "results/sensor/N3_icc.csv", "icc_noisy", f"0.452 [0.378, 0.516]; own {v('N3_icc_noisy')}", "match", level=2)
R(RP, "L101", "0.448 (difference +0.004 [-0.069, +0.082])", "results/sensor/N3_icc.csv", "icc_clean_matched, diff_noisy_minus_clean_matched",
  f"0.448, +0.004 [-0.069, +0.081]; own {v('N3_icc_clean_matched', iv=False)}, {v('N3_noisy_minus_clean_matched', sign=True)}", "wrong", PRE + " (upper end)", level=2)
R(RP, "L101", "0.479 (difference -0.028 [-0.092, +0.036])", "results/sensor/N3_icc.csv", "icc_clean_exact, diff_noisy_minus_clean_exact",
  f"0.479, -0.028 [-0.092, +0.036]; own {v('N3_noisy_minus_clean_exact', sign=True)}", "match", level=2)
R(RP, "L102", "0.460 [0.400, 0.510]", "results/sensor/N4_cross.csv", "icc_other_noise", f"0.459 [0.399, 0.509]; own {v('N4_other_noise')}", "wrong", PRE, level=2)
R(RP, "L102", "0.479 among clean (difference -0.020 [-0.054, +0.013])", "results/sensor/N4_cross.csv", "icc_other_minus_among",
  f"-0.020 [-0.055, +0.013]; own {v('N4_other_minus_clean_among', sign=True)}", "wrong", PRE + " (lower end)", level=2)
R(RP, "L103", "73.0 / 78.9 / 83.2 (noisy)", "results/sensor/N4_replicate_reference.csv", "noisy m = 1, 2, 4",
  f"73.0 / 78.8 / 83.2; own {L2['N4_ref_noisy_m1']['point']:.2f} / {L2['N4_ref_noisy_m2']['point']:.2f} / {L2['N4_ref_noisy_m4']['point']:.2f}", "wrong", PRE + " (m = 2)", level=2)
R(RP, "L103", "73.6 / 79.6 / 83.9 (clean matched)", "results/sensor/N4_replicate_reference.csv", "clean matched m = 1, 2, 4",
  f"73.6 / 79.6 / 83.9; own {L2['N4_ref_clean_matched_m1']['point']:.2f} / {L2['N4_ref_clean_matched_m2']['point']:.2f} / {L2['N4_ref_clean_matched_m4']['point']:.2f}", "match", level=2)
R(RP, "L103", "74.0 / 80.2 / 84.6 (all exact)", "results/rep A2; results/sensor N4 reference", "m = 1, 2, 4",
  f"74.0 / 80.2 / 84.6; own {L2['A2_ref_clean_exact_m1']['point']:.2f} / {L2['A2_ref_clean_exact_m2']['point']:.2f} / {L2['A2_ref_clean_exact_m4']['point']:.2f}", "match", level=2)
R(RP, "L104", "STAC-Single same-task, first quarter: 69.8 (noisy)", "results/sensor/N5_stac_single.csv", "noisy same_task q=0.25", "69.8", "match")
R(RP, "L104", "69.8 (clean matched) | 71.1 (all exact)", "results/sensor/N5_stac_single.csv", "same_task q=0.25", "69.7 | 70.9", "wrong", PRE)
R(RP, "L105", "57.2 [50.0, 63.8] / 74.4 (290 / 203 pairs)", "results/sensor/N5_stac_single.csv", "noisy matched pairs", "57.2 [50.0, 63.8] / 74.4 (290 / 203)", "match")
R(RP, "L105", "57.9 / 69.9 (clean matched) | 60.5 / 74.7 (all exact)", "results/sensor/N5_stac_single.csv", "matched pairs q = .25 / .50",
  "58.2 / 70.8 | 60.7 / 75.5", "wrong", PRE + "; differences up to 0.9 points, not only in the last digit")
R(RP, "L107", "the outcome differs in 16.9 % of the rollouts [14.7, 19.2]", "results/sensor/N2_same_noise.csv", "pooled disagree",
  f"16.9 [14.7, 19.2]; own {v('N2_disagree_same_seed', 1, 2)}", "match", level=2)
R(RP, "L107-108", "(125 successes become failures, 128 failures successes)", "results/sensor/N2_same_noise.csv", "flips_SF, flips_FS",
  f"126 / 127; own {L2['N2_counts']['SF']} / {L2['N2_counts']['FS']}", "wrong", PRE, level=2)
R(RP, "L108", "a fresh noise seed on the same scenes: 18.4 %", "results/sensor/N2_same_noise.csv", "fresh_noise_same_scenes",
  f"18.5; own {v('N2_fresh_noise_same_scenes', 1, 2, False)}", "wrong", PRE, level=2)
R(RP, "L108-109", "(paired difference -1.6 [-3.4, +0.2])", "results/sensor/N2_same_noise.csv", "disagree_minus_fresh",
  f"-1.6 [-3.4, +0.2]; own {v('N2_disagree_minus_fresh', 1, 2, sign=True)}", "match", level=2)
R(RP, "L109", "the 0.1 mm displacement had given 15.2 %, the plain re-run 0.2 %", "results/perturb/S2_same_noise.csv; S1_rerun_floor.csv",
  "100 um dis_vs_level0; S1 (a)", f"15.8 / 0.0 (500 of 500 same outcome); own {v('S2_flips_vs_level0_100um', 1, 2, False)} / {L2['S1_floor_level0_vs_c1_seed0']['point']:.2f}",
  "wrong", PRE, level=2)
R(RP, "L110", "never-fail 2.9 %, always-fail 7.8 %, mixed 38.3 % (fresh noise there: 49.1 %)", "results/sensor/N2_same_noise.csv", "scene type rows",
  f"2.9 / 7.8 / 38.3 (49.1); own {L2['N2_type_never']['disagree']:.2f} / {L2['N2_type_always']['disagree']:.2f} / {L2['N2_type_mixed']['disagree']:.2f} ({L2['N2_type_mixed']['fresh']:.2f})", "match", level=2)
R(RP, "L110-112", "first differing call 8 (median; quartiles 6-11); the first chunk differs by 0.006", "results/sensor/summary.md N2 divergence", "all, thr 0.05",
  "8 (6, 11); 0.006 (0.005, 0.010)", "match")
R(RP, "L113", "a noisy and a clean rollout of a scene correlate at 0.522 [0.453, 0.577]", "results/sensor/N4_cross.csv", "icc_same_noise",
  f"0.522 [0.453, 0.577]; own {v('N4_same_noise')}", "match", level=2)
R(RP, "L114", "slightly above the 0.460 for different seeds", "results/sensor/N4_cross.csv", "icc_other_noise", f"0.459; own {v('N4_other_noise', iv=False)}", "wrong", PRE, level=2)
R(RP, "L114", "under image noise the noise seed still carries a little of the outcome", "own computation", "same-noise minus other-noise ICC",
  f"{v('N4_same_minus_other_noise', sign=True)}", "match", "supported: the difference is resolved", level=2)
R(RP, "L115-117", "Verdict on Q26: holds on all three counts", "predictions.tsv Q26 prediction; results/sensor", "",
  "(a) 16.9 in 12-22; (b) 0.452 and 0.459 >= 0.40; (c) -0.1, |x| < 4: holds on the rebuilt values too", "match", level=2)
R(RP, "L116-117", "(b) ... with clean rollouts 0.460 ...; (c) failure rate -0.2 points", "results/sensor N4, N1", "", "0.459; -0.1", "wrong", PRE, level=2)
R(RP, "L120", "The scene's share of 0.45-0.48 for SmolVLA", "results/sensor N3, N4; results/rep A1", "", "0.452, 0.459, 0.479", "match")
R(RP, "L118-120", "leaves that probability, the replicate reference and the monitor's separation where they were", "results/sensor N3-N5", "",
  "ICC +0.004 vs matched; reference 73.0 vs 73.6 (m = 1); STAC-Single 69.8 vs 69.7", "match", "qualitative; consistent with the rebuilt tables")
# ------------------------------------------------------------------------------------------------ §3.2
R(RP, "L124", "written 2026-11-21 05:56; campaign 8 complete: 1,000 episodes, 0 crashes, every record GPU 1", "git 2bd4af0; campaign8/episodes.jsonl",
  "commit time; method checks (i), (iii)", "2bd4af0 05:56:36; 1,000 records, 0 error records, gpu '1' in 1,000", "match", level=2)
R(RP, "L126-127", "paused at 367 of 1,000 for the GPU-0 re-run (2026-11-19 23:57)", "campaign8/episodes.jsonl; JOURNAL L892", "t_end, launch",
  "367 records of launch 20261119-224824, all ended before 23:57 (workers ended 23:56:55, journal)", "match", level=2)
R(RP, "L127", "finished on 2026-11-21 04:03", "campaign8/episodes.jsonl", "last t_end", "04:02:20 (journal: '1,000 of 1,000 at 04:03')", "off-by-one-last-digit",
  "the last episode ended 04:02:20; 04:03 is when the lead saw it", level=2)
R(RP, "L128-129", "three rollouts in each of the 500 displaced scenes (1,500 episodes; the displacement of every campaign-8 record equals campaign 4's)",
  "records; method check (ii)", "", "500 scenes x 3 = 1,500; realised (dx, dy) equal in 1,000 of 1,000 (max |diff| 0)", "match", level=2)
R(RP, "L133", "within displaced: 0.490 [0.413, 0.558] [0.406, 0.593]; own check 0.490 [0.411, 0.553]", "results/perturb_rep/D1_within.csv; scratch/g0e/g0e_lead_check_perturb_rep.txt",
  "pooled icc_displaced", f"file 0.490 [0.413, 0.558] [0.406, 0.593]; own {v('Q27a_within_displaced')}; own lead-check estimator {L2['lead_wd']['point']:.3f} [{L2['lead_wd']['init'][0]:.3f}, {L2['lead_wd']['init'][1]:.3f}]", "match", level=2)
R(RP, "L134", "original same seeds / all exact 0.448 [0.369, 0.510] / 0.479 [0.414, 0.529]; own 0.448 / 0.480", "results/perturb_rep/D1_within.csv", "icc_original_same_seeds, icc_original_exact",
  f"own {v('Q27a_original_same_seeds')} / {v('Q27a_original_all_exact')}; lead-estimator {L2['lead_wo3']['point']:.3f} / {L2['lead_woa']['point']:.3f}", "match", level=2)
R(RP, "L135", "displaced minus original +0.011 [-0.079, +0.095] [-0.026, +0.057]; own +0.010 [-0.077, +0.092]", "results/perturb_rep/D1_within.csv", "diff_displaced_minus_original_exact",
  f"own {v('Q27a_displaced_minus_original_exact', sign=True)}; lead-estimator {L2['lead_diff']['point']:+.3f} [{L2['lead_diff']['init'][0]:+.3f}, {L2['lead_diff']['init'][1]:+.3f}]", "match", level=2)
R(RP, "L136", "displaced x original, different seeds 0.246 [0.175, 0.305] [0.216, 0.279] (6,750 pairs); own 0.258 [0.193, 0.322] (6,000 pairs)", "results/perturb_rep/D2_cross.csv",
  "icc_cross_diff_seed", f"own {v('Q27b_cross_diff_seed_with_seed1')} ({L2['Q27b_npairs_with_seed1']} pairs); lead-estimator without seed 1 {L2['lead_cx']['point']:.3f} [{L2['lead_cx']['init'][0]:.3f}, {L2['lead_cx']['init'][1]:.3f}] ({L2['Q27b_npairs_without_seed1']} pairs)", "match", level=2)
R(RP, "L137", "same noise seed 0.257 [0.176, 0.322]; own 0.269 [0.196, 0.337]", "results/perturb_rep/D2_cross.csv", "icc_cross_same_seed",
  f"own {v('Q27b_cross_same_seed_with_seed1')}; lead-estimator {L2['lead_cs']['point']:.3f} [{L2['lead_cs']['init'][0]:.3f}, {L2['lead_cs']['init'][1]:.3f}]", "match", level=2)
R(RP, "L138", "latent correlation 0.507 [0.380, 0.618] [0.461, 0.563]; own 0.532 [0.418, 0.652]", "results/perturb_rep/D3_latent.csv", "pooled, original all exact",
  f"own {v('Q27b_latent_with_seed1')}; lead-estimator {L2['lead_lat']['point']:.3f} [{L2['lead_lat']['init'][0]:.3f}, {L2['lead_lat']['init'][1]:.3f}]", "match", level=2)
R(RP, "L140-141", "(The own check excludes noise seed 1 ... everywhere; the pipeline keeps it in the five tasks ...: hence 6,000 against 6,750 pairs.)", "own computation", "",
  f"pair counts right; but the pipeline estimator WITHOUT seed 1 gives {v('Q27b_cross_diff_seed_without_seed1', iv=False)} (6,000 pairs): the 0.246 / 0.258 gap comes from the estimator (separate task rates, p(1-p) denominators), not from seed 1",
  "ambiguous", "the parenthesis invites reading the value difference as a seed-1 effect", level=2)
R(RP, "L126, L142-144", "as deterministic as the original ... (0.490 against 0.479): ... does not make the policy's behaviour noisier", "results/perturb_rep/D1_within.csv", "diff_displaced_minus_original_exact",
  f"difference {v('Q27a_displaced_minus_original_exact', sign=True)}", "ambiguous", "equal point estimates; the scene interval does not exclude differences of about +-0.08", level=2)
R(RP, "L145-146", "correlated with the original scene's at 0.51 after correcting for the reliability of both sides: about a quarter of its variance is shared", "results/perturb_rep/D3_latent.csv",
  "rho", f"0.507; 0.507^2 = 0.257 (interval of rho [0.380, 0.618] -> 14-38 %)", "match", level=2)
R(RP, "L146-147", "Holding the noise seed fixed adds nothing (0.257 against 0.246)", "results/perturb_rep/D2_cross.csv; own", "",
  f"0.257 vs 0.246; own same-minus-different {v('Q27b_same_minus_diff_seed_with_seed1', sign=True)}", "match", "not resolved; upper end +0.05", level=2)
R(RP, "L150-151", "Verdict Q27: (a) holds (0.490, range 0.40-0.55); (b) holds (0.246, own check 0.258, range 0.17-0.27; the upper ends of both intervals are above 0.27)", "predictions.tsv Q27 prediction", "",
  "0.490 in [0.40, 0.55]; 0.246 / 0.258 in [0.17, 0.27]; upper ends 0.305 / 0.322 > 0.27", "match", level=2)
# ------------------------------------------------------------------------------------------------ §3.3, §4, §0b/0c
R(RP, "L155", "Campaign 7 ran on GPU 1 only; its comparison sides (campaigns 1 and 2) are now the valid sets", "records; results/sensor/REBUILT_FROM_VALID.txt", "",
  "gpu '1' in 1,500; overlay campaign1 -> campaign1_valid, campaign2 -> campaign2_valid", "match", level=2)
R(RP, "L156-158", "flips 16.9 % -> 16.9 %; 0.452 -> 0.452; 0.460 -> 0.459; -0.2 -> -0.1 points", "results/gpu0_rerun/headline_S-D.md section 3; results/sensor", "",
  f"16.9 -> 16.9; 0.452 -> 0.452; 0.460 -> 0.459; -0.2 -> -0.1 (own {v('N2_disagree_same_seed', 1, 1, False)}, {v('N3_icc_noisy', iv=False)}, {v('N4_other_noise', iv=False)}, {v('N1_noisy_minus_clean_matched', 1, 2, False, True)})", "match", level=2)
R(RP, "L158", "Q26 stays as it was: (a), (b), (c) hold", "as above", "", "holds", "match", level=2)
R(RP, "L158-159", "Numbers in §3.1 above are the pre-rebuild ones where they differ in the last digit", "results/sensor; results/perturb", "",
  "14 rows of §3.1 (header own check, table, bullets, verdict numbers) carry pre-rebuild values; several differ by more than one unit of the last digit: matched pairs 69.9 -> 70.8 and 74.7 -> 75.5, re-run floor 0.2 -> 0.0 %, 0.1 mm 15.2 -> 15.8 %, flip counts 125 / 128 -> 126 / 127",
  "ambiguous", "'in the last digit' understates; the list is in round-06.md section 2")
R(RP, "L163-165", "a displacement of 3 mm produces a new scene whose failure probability shares about a quarter of its variance with the original's. Both predictions hold.", "D3; Q26 / Q27 rows", "",
  "0.507^2 = 0.26; Q26 and Q27 hold", "match", level=2)
R(RP, "L166-167", "its draft with the rebuilt numbers (stages S-B to S-E are rebuilt, the draft is not yet patched)", "results/gpu0_rerun/effect.md section 4; STATUS.md L44-45", "",
  "S-C3 (SAFE-MLP sweep, part of the S-B..S-E range) is still running", "ambiguous", "S-B, S-C1, S-C2, S-D, S-E are rebuilt; S-C3 is not")
R(RP, "L167-168", "the π0 checkpoint rows (re-run in progress); ... π0.5 has exact replicates only", "STATUS.md; JOURNAL 04:06-04:08; data/pi05_nominal/campaign6_valid", "",
  "π0 re-run started 04:07; π0.5 campaign 6 = 500 scenes x seeds 0-2, no displacement", "match")
R(RP, "L170", "(correlation 0.479; matched pairs 60.7; displacement results)", "results/rep A1; results/sensor N5 reference (= rep A4)", "",
  f"0.479 (own {v('A1_clean_exact_all', iv=False)}); 60.7", "match", level=2)
R(RP, "L24", "Decision from the researcher during this round (2026-11-19 23:11, DECISIONS.md)", "JOURNAL L859", "",
  "journal 23:12: 'DECISIONS.md, 2026-11-19 23:11' (DECISIONS.md itself gives the date only)", "match")
R(RP, "L28", "Done at 23:18", "JOURNAL L861", "", "23:18 'Split done'", "match")
R(RP, "L33", "researcher's decision, 2026-11-19 23:27, DECISIONS.md", "JOURNAL L866; DECISIONS.md", "",
  "DECISIONS.md gives the date only; the journal records it at 23:28; 23:27 appears only in STATUS.md (same author)", "no-source")
R(RP, "L37-38", "SmolVLA campaigns 1, 2 or 4 (about half of whose episodes ran on GPU 0)", "original campaign records (comparison only)", "gpu field",
  "1,900 / 4,000, 1,030 / 2,000, 1,252 / 2,500 = 4,182 / 8,500 = 49 %", "match", level=2)

# ------------------------------------------------------------------------------------------------ predictions.tsv
PT = "predictions.tsv"
for rid in ("Q26", "Q27", "G2", "G3", "G4"):
    R(PT, f"{rid} hypothesis / prediction / planned_analysis", "(registration columns)", "git log -p predictions.tsv (45 commits)", "scratch/audit6/predhist.txt",
      "byte-identical to the first commit 25810c0 (2026-11-20 01:28:51)", "match",
      "predictions.tsv was created at 25810c0; Q26 / Q27 were registered in rounds/06/REPORT.md (in git since b9509c6, 00:31, section 2 unchanged)" if rid in ("Q26", "Q27") else "", part=PT)
R(PT, "Q26 outcome", "(a) 16.9 %; (b) 0.452 and 0.460; (c) -0.2 points", "results/sensor N2, N3, N4, N1", "",
  f"(a) 16.9; (b) 0.452 and 0.459; (c) -0.1 (own {v('N4_other_noise', iv=False)}, {v('N1_noisy_minus_clean_matched', 1, 2, False, True)})", "wrong",
  "0.460 and -0.2 are the pre-rebuild values; not updated after S-D", level=2, part=PT)
R(PT, "Q26 verdict", "holds on all three; verdict provisional until the GPU-0 re-run is compared", "registered text vs rebuilt values", "",
  "mechanically holds: 16.9 in 12-22; 0.452, 0.459 >= 0.40; |-0.1| < 4", "ambiguous", "'provisional until ... compared' is stale: the comparison was made in S-D", level=2, part=PT)
R(PT, "Q27 outcome (a)", "0.490 [scenes 0.413, 0.558] [tasks 0.406, 0.593] (500 scenes, 1,500 episodes; own check 0.490 [0.411, 0.553]); original scenes 0.479", "results/perturb_rep/D1; lead check output", "",
  f"own {v('Q27a_within_displaced')}; original {v('Q27a_original_all_exact', iv=False)}", "match", level=2, part=PT)
R(PT, "Q27 outcome (b)", "0.246 [0.175, 0.305] [0.216, 0.279] on 6,750 pairs (own check without noise seed 1: 0.258 [0.193, 0.322] on 6,000 pairs); latent 0.507 [0.380, 0.618]", "results/perturb_rep/D2, D3", "",
  f"own {v('Q27b_cross_diff_seed_with_seed1')}; lead-estimator {L2['lead_cx']['point']:.3f}; latent {v('Q27b_latent_with_seed1')}", "match", level=2, part=PT)
R(PT, "Q27 outcome", "Campaign 8 complete (1,000 of 1,000, all GPU 1; finished 2026-11-21 04:03)", "campaign8/episodes.jsonl", "", "1,000 of 1,000, gpu '1'; last t_end 04:02:20",
  "off-by-one-last-digit", "time: 04:02:20", level=2, part=PT)
R(PT, "Q27 verdict", "(a) holds; (b) holds (point estimates inside 0.17-0.27; both intervals' upper ends above 0.27)", "registered text", "",
  "0.490 in 0.40-0.55; 0.246 and 0.258 in 0.17-0.27; 0.305, 0.322 > 0.27", "match", level=2, part=PT)
g = G
R(PT, "G2 outcome (a)", "17 of 4,182 = 0.41 % [0.25, 0.65] (8 / 4 / 5 per campaign)", "episode records (ORIGINAL vs valid)", "audit6_g2g4.py",
  f"{g['G2_total']['differ']} of {g['G2_total']['n']} = {g['G2_total']['share']:.2f} % [{g['G2_total']['wilson'][0]:.2f}, {g['G2_total']['wilson'][1]:.2f}]; {g['G2_c1']['differ']} / {g['G2_c2']['differ']} / {g['G2_c4']['differ']}",
  "match", level=2, part=PT)
y = g["G2_yardstick"]
R(PT, "G2 outcome (b)", "500 of 500 valid pairs ...; metadata and initial scene equal in all 500: outcome differs in 0 of 500 [0.00, 0.76] %, all chunks identical in 472; difference +0.41 points", "campaign1_valid x campaign4_valid (0 mm)", "audit6_g2g4.py",
  f"{y['pairs']} pairs, both GPU 1 in {y['both_gpu1']} (sources: 250 campaign1 x campaign4_gpu1, 250 campaign1_gpu1 x campaign4_gpu1); differ {y['differ']} [{y['wilson'][0]:.2f}, {y['wilson'][1]:.2f}] %; all chunks identical {g['chunks_yardstick']['all_chunks_identical']}; 0.41 - 0.00 = +0.41",
  "match", "metadata / scene equality taken from g0d_G2_numbers.md (level 1); campaign-1 records lack noise_seed / reset_seed fields", level=2, part=PT)
R(PT, "G2 outcome (c)", "campaign 1 18.05 -> 18.05 %, campaign 2 32.20 -> 32.20 %, campaign 4 29.64 -> 29.60 %", "episode records (ORIGINAL vs valid)", "",
  f"{g['G2_c1']['fail_orig']:.2f} -> {g['G2_c1']['fail_valid']:.2f}; {g['G2_c2']['fail_orig']:.2f} -> {g['G2_c2']['fail_valid']:.2f}; {g['G2_c4']['fail_orig']:.2f} -> {g['G2_c4']['fail_valid']:.2f}", "match", level=2, part=PT)
R(PT, "G2 verdict", "holds: (a) 0.41 % against at most 3 %; (b) +0.41 points against at most +2; (c) 0.00 / 0.00 / 0.04 points against less than 1", "registered text", "",
  "all three conditions met", "match", level=2, part=PT)
a = g["G4_a"]
R(PT, "G4 outcome", "Valid set complete 2026-11-21 03:14 (430 GPU-1 originals + 1,070 re-runs; every scene identical)", "campaign6_valid records, valid_set build; pi05_campaign6_effect.md", "",
  "valid sources 430 campaign6 + 903 campaign6_gpu1 + 166 campaign6_gpucheck + 1 campaign6_rerun_b1; COMPLETE 03:14:32; scene identical 1,070 of 1,070 (level 1)", "match", level=2, part=PT)
R(PT, "G4 outcome", "76 of 1,069 keys = 7.1 % [5.7, 8.8] (one key only a crash record; 43 of 986, 33 of 83; reference on a healthy card 2 of 96)", "records (ORIGINAL vs valid); pi05_campaign6_effect.md L17", "",
  f"{a['differ']} of {a['compared']} [{a['wilson'][0]:.1f}, {a['wilson'][1]:.1f}]; crash-only key {a['only_crash'][0].split('/')[-1]}; {a['SF']} of {a['of_succ']}, {a['FS']} of {a['of_fail']}; healthy card 1 / 48 + 1 / 48 = 2 of 96",
  "match", "the healthy-card sample is balanced (48 failures, 48 successes), not comparable as a single rate", level=2, part=PT)
R(PT, "G4 outcome", "failure rate of the valid set 141 of 1,500 = 9.4 % [8.0, 11.0]", "campaign6_valid records", "",
  f"{L2['G4_fail']['failures']} of {L2['G4_fail']['n']} = 9.4 % {wil(141, 1500)}", "match", level=2, part=PT)
R(PT, "G4 outcome", "within-scene correlation 0.245 [0.136, 0.339] (0.210 before)", "results/rep_pi05_s012/campaign_A1_icc.csv; snapshot", "",
  f"own {v('G4_icc_pi05')}; snapshot 0.210", "match", level=2, part=PT)
R(PT, "G4 outcome", "scene-difficulty correlation with SmolVLA 0.043 [-0.045, 0.162] (Spearman within task) and 0.033 [-0.063, 0.127] (task-centred Pearson)", "results/rep_pi05_s012/campaign_P2_correlation.csv", "",
  f"own {L2['G4_spearman_fisher']['point']:.3f} [{L2['G4_spearman_fisher']['init'][0]:.3f}, {L2['G4_spearman_fisher']['init'][1]:.3f}], {L2['G4_pearson_centred']['point']:.3f} [{L2['G4_pearson_centred']['init'][0]:.3f}, {L2['G4_pearson_centred']['init'][1]:.3f}]",
  "match", level=2, part=PT)
R(PT, "G4 outcome", "Q24 inputs: (a) 8.7 -> 9.4 %, (b) 0.210 -> 0.245 against at least 0.25, (c) 61.1 -> 60.3 %, (d) 0.039 -> 0.043 against at least 0.15", "headline_S-E.md section 4; own", "",
  f"(c) own {L2['Q24c']['num']} / {L2['Q24c']['den']} = 60.3 %; others as above; before values = snapshot", "match", level=2, part=PT)
R(PT, "G4 verdict", "holds: every value inside its range and no verdict of Q24 changes ((b) still fails, by 0.005). Matched pairs of pi0.5 move from 75.6 to 62.2 at q = .50 (few pairs)",
  "registered text; rep_pi05_s012/campaign_A4_matched_pairs.csv", "", "7.1 in 5-15; 9.4 in 7.5-11.5; 0.245 in 0.14-0.30; 0.043 < 0.15; Q24 (a) holds (b) fails by 0.0055 (c) holds (d) fails; 75.6 (123 pairs) -> 62.2 (127 pairs)",
  "match", level=2, part=PT)
R(PT, "G3 (registered text)", "within-scene correlation 0.45-0.51 (0.479 before)", "results/rep/A1_icc.csv (S-B); own", "", f"now {v('A1_clean_exact_all')}: inside", "not-checked",
  "evaluable condition; no verdict given (G3 open)", level=2, part=PT)
R(PT, "G3 (registered text)", "STAC-Single on matched pairs at q = .25 in 58.5-62.5 (60.5 before)", "results/rep A4; results/sensor N5", "", "now 60.7 [56.1, 65.0]: inside", "not-checked", "evaluable; no verdict", part=PT)
R(PT, "G3 (registered text)", "same-task minus within-scene AUROC of STAC-Single negative, interval excluding zero (-10.7 [-15.9, -5.8] before)", "results/rep_decomp (S-C2); effect.md L54", "",
  "now -10.3 [-15.6, -5.2]: holds", "not-checked", "evaluable; level 1 only; no verdict", part=PT)
R(PT, "G3 (registered text)", "no verdict of Q4-Q21, Q23, Q25, Q26 changes", "headline_S-C1 / S-C2 / S-D section 3", "",
  "evaluated so far, inputs on the same side: Q4, Q13, Q18, Q19, Q21 (S-C2), Q14, Q20 (S-C1), Q17, Q23, Q26 (S-D; Q26 also level 2); not yet: Q15 (π0), Q25 (S-C3 running); Q16 not affected (CPU, SAFE data); Q5-Q12 not established by me",
  "not-checked", "G3 cannot be decided until S-C3 and S-F", part=PT)

# ------------------------------------------------------------------------------------------------ results.tsv
RT = "results.tsv"
R(RT, "L50 key_metric", "within-scene 0.490 [0.413, 0.558] (original scenes 0.479); displaced x original 0.246 [0.175, 0.305]; latent 0.507 [0.380, 0.618]", "results/perturb_rep D1-D3", "",
  f"own {v('Q27a_within_displaced', iv=False)}, {v('Q27b_cross_diff_seed_with_seed1', iv=False)}, {v('Q27b_latent_with_seed1', iv=False)}", "match", level=2, part=RT)
R(RT, "L50 n_episodes / description", "1500; campaign 8: 1,000 episodes on GPU 1, paused ... and finished 2026-11-21 04:03; Q27 (a) and (b) hold", "records", "",
  "1,500 displaced episodes; last t_end 04:02:20", "off-by-one-last-digit", "time only; 'as deterministic as the original' see the rounds/06 L126 row", level=2, part=RT)
R(RT, "L50 commit", "e1614f3", "git", "", "e1614f3 = checkpoint before S-D (05:31); the rebuilt files are in b99f411 and the outcome text in 2bd4af0", "ambiguous",
  "commit column convention differs per row (as A8-185)", part=RT)
R(RT, "L51 key_metric", "903 new GPU-1 re-runs, valid set of 1,500; 76 of 1,069 (7.1 %); 8.7 -> 9.4 %; 0.210 -> 0.245; 0.039 -> 0.043; S-D (18 headline quantities, 12 changed) and S-E (3 quantities, 2 changed)",
  "records; headline_S-D.md, headline_S-E.md counts", "", f"903 campaign6_gpu1; {a['differ']} / {a['compared']}; 141 / 1,500; own ICC {v('G4_icc_pi05', iv=False)}, Spearman {L2['G4_spearman_fisher']['point']:.3f}; 18 / 12 and 3 / 2 in the headline files",
  "match", level=2, part=RT)
R(RT, "L51 description", "no GPU-0 file opened; G4 holds; Q17, Q23, Q24, Q26 inputs on the same side ...; 7.1 % against 0.41 %; healthy-card reference 2 of 96", "logs/gpu0_rerun/g0b_rebuild_S-{D,E}.log; headline files; own", "",
  "no G0B-VALIDITY-VIOLATION in the stage logs; inputs on the same side; 7.1 / 0.41 %; 2 of 96", "match", level=2, part=RT)
R(RT, "L26 key_metric", "failure rate 30.9 % vs 31.1 %; within-scene correlation 0.452 vs 0.448; same-seed outcomes differ in 16.9 % [14.7, 19.2]", "results/sensor N1, N3, N2", "",
  f"30.9 vs 30.9 (own {v('N1_fail_clean_matched', 1, 2, False)}); 0.452 vs 0.448; 16.9 [14.7, 19.2]", "wrong",
  "31.1 is the pre-rebuild clean value; no later row of results.tsv restates campaign 7 with the rebuilt values", level=2, part=RT)
R(RT, "L26 description", "the comparison side (campaigns 1, 2) is PROVISIONAL", "results/sensor/REBUILT_FROM_VALID.txt", "", "rebuilt from the valid sets in S-D", "ambiguous", "stale since S-D", part=RT)
R(RT, "L43 (campaign 1/2 re-run)", "2,930 of 2,930; 12 outcomes differ (0.4 %); 19.4 -> 19.4 and 30.1 -> 30.1; 0.479 -> 0.479; 60.5 -> 60.7 and 74.7 -> 75.5", "records; smolvla_campaign{1,2}_effect.md; results/rep",
  "", f"1,900 + 1,030 = 2,930; {g['G2_c1']['differ']} + {g['G2_c2']['differ']} = 12; ICC {v('A1_clean_exact_all', iv=False)}; rates on re-run keys and matched pairs level 1", "match",
  "this row quotes no number that S-D changed", level=2, part=RT)

# ------------------------------------------------------------------------------------------------ effect.md
EF = "results/gpu0_rerun/effect.md"
R(EF, "L21", "campaign 4 (complete 2026-11-21 01:19): 1,252 of 1,252; 1,189 identical in every action chunk; every scene identical", "records; npz chunks (ORIGINAL vs re-run); smolvla_campaign4_effect.md",
  "", f"1,252 GPU-0 keys, all re-run (campaign4_gpu1); chunks identical {g['chunks_c4_rerun_vs_ORIGINAL']['all_chunks_identical']} of {g['chunks_c4_rerun_vs_ORIGINAL']['pairs']}; last t_end 01:19:41, COMPLETE 01:19:53; scenes identical 0 not identical (level 1)",
  "match", level=2, part=EF)
R(EF, "L21", "outcome differs in 5 (0.4 %, [0.2, 0.9]): 2 at 0 mm, 3 at 0.1 mm, in two tasks", "records (ORIGINAL vs valid)", "",
  f"5 {wil(5, 1252)}; levels {g['G2_c4_diff_levels']}; tasks KITCHEN_SCENE4, KITCHEN_SCENE8", "match", level=2, part=EF)
lvp = g["G2_c4_levels"]
R(EF, "L21", "failure rate over the 2,500 keys 29.64 % -> 29.60 %; per level 29.2 / 28.8 / 29.2 / 28.6 / 32.4 % -> 29.2 / 28.6 / 29.2 / 28.6 / 32.4 %", "records", "",
  "29.64 -> 29.60; " + " / ".join(f"{lvp[u][0]:.1f}" for u in ("0", "100", "1000", "3000", "10000")) + " -> " + " / ".join(f"{lvp[u][1]:.1f}" for u in ("0", "100", "1000", "3000", "10000")),
  "match", level=2, part=EF)
R(EF, "L22", "SmolVLA validation sets (23 units) 23 of 23 (2026-11-21 01:34); compared in rebuild stage S-D (step D07)", "validate_gpu1, _validate_perturb/*_gpu1 records; JOURNAL L1204; g0b_rebuild_S-D.log", "",
  "4 + 19 = 23 keys, all GPU 1 (last t_end 01:35:28; journal 01:34); D07 ran the validation scripts", "match", level=2, part=EF)
R(EF, "L23", "π0.5 campaign 6 (complete 2026-11-21 03:13; valid set 1,500 keys); 1,070 of 1,070 (903 new + 167 from the GPU check of 2026-11-19)", "campaign6_valid source_dir; pi05_campaign6_effect.md L5", "",
  "903 campaign6_gpu1 + 166 campaign6_gpucheck + 1 campaign6_rerun_b1 (crash re-run, 2026-11-19 15:05)", "ambiguous",
  "the 167 are 166 GPU-check re-runs plus one crash re-run (the effect file says 'linked' = GPU check and the crash re-run)", level=2, part=EF)
R(EF, "L23", "every scene identical; none of the first 166 bit-identical", "pi05_campaign6_effect.md; npz chunks", "",
  f"scene identical 1,070 of 1,070 (level 1); chunks identical {g['chunks_pi05_gpucheck_vs_ORIGINAL']['all_chunks_identical']} of {g['chunks_pi05_gpucheck_vs_ORIGINAL']['pairs']}", "match", level=2, part=EF)
R(EF, "L23", "outcome differs in 76 of 1,069 (7.1 %, [5.7, 8.8]; one key had only a crash record): 43 of 986 successes now fail, 33 of 83 failures now succeed", "records (ORIGINAL vs valid)", "",
  f"{a['differ']} of {a['compared']} [{a['wilson'][0]:.1f}, {a['wilson'][1]:.1f}]; {a['SF']} / {a['of_succ']}; {a['FS']} / {a['of_fail']}", "match", level=2, part=EF)
R(EF, "L23", "reference on a healthy card: 2 of 96; failure rate 8.7 % -> 9.4 % [8.0, 11.0]; π0.5 is far less reproducible than SmolVLA (0.41 %)", "pi05_campaign6_effect.md L17; records", "",
  f"1 / 48 + 1 / 48; 131 / 1,499 = 8.7 % -> 141 / 1,500 = 9.4 % {wil(141, 1500)}; 7.1 % vs 0.41 %", "match", level=2, part=EF)
R(EF, "L25-27", "of the two repeat pairs of the re-run validation one diverged, the nine earlier GPU-1 validation re-runs were identical", "smolvla_campaign1_effect.md rows (b), (c)", "",
  "(b) all chunks identical 1 of 2; (c) 9 of 9", "match", part=EF)
fp = stats.fisher_exact([[17, 4182 - 17], [0, 500]])[1]
R(EF, "L27-30", "same key and identical scene in 500 of 500 - outcome differs in 0 of 500 ([0.0, 0.8] %), every action chunk identical in 472. Against it, 17 of 4,182 (0.41 %, [0.25, 0.65]); the two rates are not distinguishable",
  "records; npz chunks; g0d_G2_numbers.md", "", f"0 of 500 [0.00, 0.76]; 472 of 500; 17 of 4,182 [0.25, 0.65]; Fisher exact p = {fp:.2f}", "match", "scene identity level 1", level=2, part=EF)
R(EF, "L78", "Stages S-D and S-E (2026-11-21 05:3x-05:5x, [exp-G0E]; ... no GPU-0 file opened)", "logs/gpu0_rerun/g0b_rebuild_S-D.log, S-E; headline files", "",
  "S-D 05:31:05-05:34:58, S-E 05:42-05:46, headline files 05:50-05:51; no violation line in the logs; guard index check (v)", "match", part=EF)
R(EF, "L82", "B4: 0.46 / 0.45 / 0.36 / 0.22 / 0.18 -> 0.46 / 0.44 / 0.35 / 0.21 / 0.17; four of five in the last digit", "results/perturb/S3_different_noise.csv; snapshot", "pooled icc_cross",
  "own " + " / ".join(f"{L2[f'S3_cross_{u}um']['point']:.3f}" for u in (0, 100, 1000, 3000, 10000)) + "; snapshot 0.461 / 0.450 / 0.361 / 0.216 / 0.178", "match", level=2, part=EF)
R(EF, "L83", "B4: one rollout from a scene 3 mm / 10 mm away as predictor 62 / 59 -> 61 / 59", "results/perturb/S4_replicate_reference.csv", "m = 1",
  f"61.5 / 59.0 -> 61.3 / 58.8; own {L2['S4_ref_m1_3000um']['point']:.2f} / {L2['S4_ref_m1_10000um']['point']:.2f}", "match", level=2, part=EF)
R(EF, "L84", "B5: 15 %; 17 %; 18.4-18.5 % -> 16 % (15.8 [12.8, 18.8]); 17 %; 18.5-18.7 %", "results/perturb S2; results/sensor N2", "",
  f"own {v('S2_flips_vs_level0_100um', 1, 2)}; {v('N2_disagree_same_seed', 1, 2, False)}; {v('N2_fresh_noise_same_scenes', 1, 2, False)} / {v('S2_fresh_noise_level0_vs_s2_5', 1, 2, False)}", "match", level=2, part=EF)
R(EF, "L85", "B6: -0.2; 0.45 -> -0.1; 0.45", "results/sensor N1, N3", "", f"own {v('N1_noisy_minus_clean_matched', 1, 2, False, True)}; {v('N3_icc_noisy', iv=False)}", "match", level=2, part=EF)
R(EF, "L86", "B8: +1.6; 0.47 -> +1.7; 0.47", "results/replan S1, S2; own (campaign 5 vs clean matched)", "",
  f"file +1.73, 0.474; own {v('B8_replan5_minus_10_fail', 1, 2, False, True)}, {v('B8_icc_replan5', iv=False)}", "match", level=2, part=EF)
R(EF, "L87", "B11: +11 -> +12", "results/review_controls/C2_all_five_attempts.csv (budget 0.1, R1b, (ii-a) R3)", "d_saved", "snapshot 10.59 -> 12.41", "match", part=EF)
R(EF, "L88", "B12: 0.490 within a displaced scene; 0.246 against the original (Q27 holds); new, not a re-run effect", "perturb_rep D1, D2", "",
  f"own {v('Q27a_within_displaced', iv=False)}, {v('Q27b_cross_diff_seed_with_seed1', iv=False)}; snapshot had 0 campaign-8 episodes", "match", level=2, part=EF)
R(EF, "L89", "B7: 0.21; 0.04 -> 0.24 (0.245 [0.136, 0.339]); 0.04", "rep_pi05_s012 A1, P2", "", f"own {v('G4_icc_pi05')}; Spearman {L2['G4_spearman_fisher']['point']:.3f}", "match", level=2, part=EF)
R(EF, "L90", "B9: π0.5 success rate 91.3 % -> 90.6 %", "records", "", "1,359 / 1,500 = 90.6 % (snapshot 1,369 / 1,500 = 91.3 %)", "match", level=2, part=EF)
R(EF, "L91", "π0.5 matched pairs 58.2 [49.3, 67.9] / 75.6 [66.4, 85.2] -> 55.7 [46.2, 64.7] / 62.2 [51.9, 72.1] (127 pairs)", "rep_pi05_s012/campaign_A4_matched_pairs.csv", "stac_single ALL q = .25 / .50",
  "55.7 [46.2, 64.7] (158 pairs) / 62.2 [51.9, 72.1] (127 pairs; before 123)", "ambiguous", "values right; '(127 pairs)' holds for q = .50 only", part=EF)
R(EF, "L91", "the mid-episode value drops by 13 points", "as above", "", "75.6 - 62.2 = 13.4", "match", part=EF)
R(EF, "L92", "π0.5: one / two exact replicates as predictor 60.5 / 66.7 -> 62.2 / 66.8", "rep_pi05_s012/campaign_A2_reference_auroc.csv", "E_m1, E_m2", "62.2 / 66.8 (snapshot 60.5 / 66.7)", "match", part=EF)
R(EF, "L94-96", "S-D: 7 signs ... reverse (4 in the review controls' history variants at the 10 % budget, 1 per-task row of the re-planning table, 2 per-task rows of the displaced-replicate table)", "headline_S-D.md section 4b", "",
  "7 = 4 review_controls C2 + 1 replan S4 + 2 perturb_rep D2", "match", "the 2 perturb_rep reversals are not re-run effects (snapshot had no campaign-8 episode)", part=EF)
R(EF, "L96", "33 intervals of differences move across zero over all files (none in the pooled headline rows)", "headline_S-D.md section 4a (52 = 33 csv + 19 summary.md)", "",
  "33 csv rows (+ 19 repeats in summary.md); 11 of the 33 are perturb_rep (not re-run effects); one pooled row moves: perturb S2 0.1 mm same-noise minus fresh-noise, -3.3 [-6.3, -0.5] -> -2.9 [-6.0, +0.05] points", "ambiguous",
  "true for the section-2 headline rows only; the pooled 0.1 mm-versus-fresh-noise difference is no longer resolved", part=EF)
R(EF, "L96-98", "inputs of Q17, Q23, Q26 stay on the same side (Q14: best predictor 60.7 -> 60.7, the selected one 55.3 -> 54.7; Q20: +3.3 -> +3.5)", "headline_S-D.md section 3", "",
  "as written (Q14 / Q20 are S-C1 values quoted there); Q26 also level 2", "match", part=EF)
R(EF, "L98-100", "S-E - no sign reverses; π0.5 intervals are wide and many move across zero (314 rows of per-task statistics)", "headline_S-E.md section 5", "",
  "0 sign reversals; 314 'other' interval rows = 272 π0.5 rows (136 distinct, each in rep_pi05 and rep_pi05_s012) + 42 SmolVLA rep_decomp rows; plus 20 difference-interval flips (18 csv + 2 summary.md), all SmolVLA rep_decomp (b)-(c) contrasts, not mentioned",
  "ambiguous", "", part=EF)
R(EF, "L99-100", "the matched-pair value at mid-episode is the one headline number of the whole re-run that moves by more than a few points", "effect.md section 2; headline files", "",
  "-13.4; next largest in effect.md: SAFE-MLP twin-pair lead (ensemble) +6.1 -> +1.6 (4.5 points), scene history + monitor +17.2 -> +20.1", "match", "'a few' covers 4.5", part=EF)
R(EF, "L103", "G1: 1,148 of 1,148 (J1 58, J2 336, J5 137, J6 498; J3 28 and J4 91)", "results/gpu0_rerun/jobs_effect.csv", "group, scores_bit_identical", "1,148 rows, all bit-identical; 58 / 336 / 137 / 498 / 28 / 91", "match", part=EF)
R(EF, "L103-104", "G2: (a) 17 of 4,182 (0.41 %, threshold 3 %); (b) 0.41 points above the rate between two GPU-1 runs (0 of 500); (c) 0.00, 0.00 and 0.04 points", "records", "", "as G2 rows", "match", level=2, part=EF)
R(EF, "L104-106", "G3: not refuted ... (0.479; 60.7; -10.3 [-15.6, -5.2]; no verdict of Q4, Q13, Q18, Q19, Q21 flips); Q17, Q23, Q26 as before after S-D; Q25 (S-C3) and π0 (Q15, Q22) still to come",
  "G3 registered text; headline files", "", "values right; Q22 is not among G3's predictions (Q4-Q21, Q23, Q25, Q26); Q14, Q20 (rebuilt, same side) and Q5-Q12, Q16 are not mentioned", "ambiguous", "", part=EF)
R(EF, "L106", "G4: holds - 7.1 % (5-15 %), 9.4 % (7.5-11.5 %), 0.245 (0.14-0.30), 0.043 (below 0.15), Q24 unchanged", "records; own", "", "as G4 rows", "match", level=2, part=EF)

# ------------------------------------------------------------------------------------------------ STATUS.md
ST = "STATUS.md"
R(ST, "L38", "all 1,148 released-data trainings (bit-identical; G1 holds)", "jobs_effect.csv", "", "1,148 bit-identical", "match", part=ST)
R(ST, "L38-39", "SmolVLA campaigns 1, 2, 4 and 23 validation units (G2 holds: 17 of 4,182 outcomes differ, 0 of 500 between two GPU-1 runs)", "records", "", "23 units; 17 / 4,182; 0 / 500", "match", level=2, part=ST)
R(ST, "L39-40", "π0.5 campaign 6 (valid set of 1,500: 76 of 1,069 outcomes differ, failure rate 9.4 %; G4 numbers inside all ranges)", "records", "", "1,500; 76 / 1,069; 9.4 %; inside", "match", level=2, part=ST)
R(ST, "L40-41", "150 own-rollout probes retrained", "results.tsv L44; inventory_jobs.csv", "", "", "not-checked", "outside the S-D / S-E sources of this audit", part=ST)
R(ST, "L41", "S-D and S-E (05:31-05:51, [exp-G0E]; its report: no GPU-0 file opened)", "stage logs; JOURNAL 05:31-05:51", "", "S-D 05:31-05:35, S-E 05:42-05:46, deliverables until 05:51; no violation", "match", part=ST)
R(ST, "L43-44", "π0 re-run ... started 04:07; 1,074 + 273 episodes and two LeRobot evaluations", "JOURNAL 04:06-04:08; results/sensor/REBUILT_FROM_VALID.txt (π0 sets)", "",
  "started 04:07; 1,074 keys (campaign3b_gpu1); 51 + 100 + 100 + 20 + 2 = 273 (π0 diagnosis and validation sets)", "match", "'two LeRobot evaluations' not checked", part=ST)
R(ST, "L43-44", "about 135 episodes/h; 10.9 GB on GPU 1", "live", "", "", "not-checked", "live quantities", part=ST)
R(ST, "L48-49", "about 13 GB of GPU 1 are free while π0 runs alone", "live", "", "", "not-checked", "live quantity", part=ST)

# ------------------------------------------------------------------------------------------------ method checks
MCP = "method checks"
i = MC["i"]
R(MCP, "(i)", "every record used has gpu = '1'", "episode records", "scratch/audit6/methodchecks.txt",
  "; ".join(f"{k} {i[k]['used']} used, gpu {i[k]['gpu_all']}" for k in i) + "; no valid-set file resolves to a guard-index GPU-0 file; every source-dir record GPU 1", "match", level=2, part=MCP)
R(MCP, "(ii)", "campaign-8 displacement = campaign-4 3 mm displacement of the same scene", "campaign8, campaign4_valid records", "perturb_objects dx, dy",
  "1,000 of 1,000 exactly equal (max |diff| 0); expected_dxdy and c4_key equal in 1,000; campaign-4 3 mm records: original GPU-1 recordings (500, gpu '1')", "match", level=2, part=MCP)
R(MCP, "(iii)", "campaign 8: 1,000 finished records, no error record, seeds 2 and 3 x 500 scenes", "campaign8/episodes.jsonl, plan.jsonl", "",
  "1,000 records, 1,000 keys = plan, 0 errors, seeds 2 / 3 x 500; 367 (launch 22:48) + 633 (launch 01:36)", "match", level=2, part=MCP)
R(MCP, "(iv)", "Q27 registered before any campaign-8 episode", "git; JOURNAL; records; logs/perturb_rep", "",
  "first campaign-8 episode 2026-11-19 22:48:46; Q27 text first in git at b9509c6 (2026-11-20 00:31, after 367 episodes), predictions.tsv row at 25810c0 (01:28); the 10:15 registration rests on the journal entry (itself in b9509c6); no perturb_rep analysis ran between 11:07 on 11-19 and 05:33 on 11-21",
  "match", "git alone cannot establish it; journal + absence of any campaign-8 analysis before git support it", level=2, part=MCP)
R(MCP, "(v)", "[exp-G0E] edits to g0b_valid.py / g0b_stages.py cannot let a GPU-0 file be read or change a number", "diff vs scratch/g0e/orig; index files; records", "",
  "guard index: 1 exemption (_validate_sensor/a_sd0 seed2 init5), index 6,658 -> 6,657, only that line removed; the file = GPU-1 episode (size 1,128,100 = GPU-1 file_bytes; mtime 15:03:29.920 vs GPU-1 t_end 15:03:29.928; GPU-0 record is a crash, file_bytes None; npz written by tmp + os.replace at the end of run_one); views and D01 change only validation outputs",
  "match", "details in round-06.md section 4", level=2, part=MCP)

# ------------------------------------------------------------------------------------------------ write
for k, r in enumerate(rows, 1):
    r["id"] = f"A6-{k:03d}"
cols = ["id", "document", "location", "quoted", "source_file", "source_locator", "rederived", "match", "note", "level", "part"]
with open(RUN / "results/audit/round-06.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols)
    w.writeheader()
    for r in rows:
        w.writerow({c: r[c] for c in cols})
from collections import Counter  # noqa: E402
tot = Counter()
by = {}
for r in rows:
    by.setdefault(r["part"], Counter())[r["match"]] += 1
    tot[r["match"]] += 1
S = ["match", "wrong", "off-by-one-last-digit", "ambiguous", "no-source", "not-checked"]
print("| part | rows | " + " | ".join(S) + " |")
for p, c in by.items():
    print(f"| {p} | {sum(c.values())} | " + " | ".join(str(c[s]) for s in S) + " |")
print(f"| all | {sum(tot.values())} | " + " | ".join(str(tot[s]) for s in S) + " |")
print("level 2 rows:", sum(1 for r in rows if r["level"] == 2))
for r in rows:
    if r["match"] != "match":
        print(r["id"], r["match"], r["document"], r["location"], "|", r["quoted"][:90], "->", r["rederived"][:120])
