"""F1 rows for the round-2 audit; values were re-derived in this session by scripts/audit_r02_f1_data.py and
scripts/audit_r02_f1_repro.py (outputs quoted in rederived_value) and by direct reads of the cited files."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv

W = _WM_REPO
D = "data/"
R = [
 # §1.2
 ("§1.2 l.40", "Cosmos3-Edge on LIBERO-10 (4.6 B parameters)", "4.6 B", D + "c3_campA_nas16_mon8/episodes.jsonl param_dtypes", "4,558,965,708 bf16 + 4,722,688 fp32 = 4.564 B", "match", ""),
 ("§1.2 l.40", "future video latents and the action chunk are sampled jointly … cannot be switched off", "-", "rounds/01/survey_wam.md (round-1 audit S042)", "as in survey", "match", "not re-derived from code in this pass"),
 ("§1.2 l.42", "Light-WAM … (2.0 B parameters", "2.0 B", D + "lw_campL_nas10/episodes.jsonl param_dtypes", "1,986,819,434 bf16 = 1.99 B", "match", ""),
 ("§1.2 l.42", "Wan2.1 video backbone trained jointly on video and actions", "Wan2.1", "weights/lightwam/.../lightwam_libero_10/config.yaml l.162-163", "video_backbone_type wan2_1_t2v, video_backbone_name Wan-AI/Wan2.1-T2V-1.3B; lambda_action 1.0 with video loss", "match", "config also has model_id Wan-AI/Wan2.2-TI2V-5B (l.161), the backbone actually used is Wan2.1-T2V-1.3B"),
 ("§1.2 l.44", "its released LIBERO configuration makes one deterministic forward pass and outputs only the action chunk", "deterministic", "third_party/Light-WAM lightwam.py:2309-2356 (state-fusion branch deletes seed/num_inference_steps, returns before any randn); lw_smoke seed_independence_maxabs", "branch confirmed; seed independence max|diff| = 0.0 on all 20 smoke keys", "match", ""),
 # §1.3 table
 ("§1.3 table", "Cosmos3-Edge @ c835157a", "c835157a", D + "c3_campA_nas16_mon8/episodes.jsonl policy_revision", "c835157a198bd0c33106fb56b9d6e8179a81be91 (all 200)", "match", ""),
 ("§1.3 table", "Cosmos3-Edge arm A 16 / 16 + a monitoring-only query every 8 steps", "16/16, stride 8", D + "c3_campA_nas16_mon8/episodes.jsonl", "chunk_size 16, n_action_steps 16, monitor_stride 8 (all 200)", "match", ""),
 ("§1.3 table", "Cosmos3-Edge arm B 16 / 8", "16/8", D + "c3_campB_nas8/episodes.jsonl", "chunk 16, n_action_steps 8 (53 episodes so far)", "match", "arm B is running (53 of 500 at 22:14)"),
 ("§1.3 table", "Light-WAM `l1ziang/lightwam-checkpoints` @ 7cc8593f, lightwam_libero_10 step 80,000", "7cc8593f; 80,000", D + "lw_campL_nas10/episodes.jsonl", "policy_revision 7cc8593fb954…, policy_file lightwam_libero_10/checkpoints/weights/step_080000.pt", "match", ""),
 ("§1.3 table", "Light-WAM 32 / 10 (official)", "32/10", D + "lw_campL_nas10/episodes.jsonl", "chunk_size 32, n_action_steps 10 (all 500)", "match", ""),
 ("§1.3 table", "Light-WAM … its own pins (MuJoCo 3.3.2), 700-step limit", "3.3.2; 700", D + "lw_campL_nas10/episodes.jsonl", "versions mujoco 3.3.2; max_steps 700 (all 500)", "match", ""),
 ("§1.3 table", "SmolVLA arm S `lerobot/smolvla_libero` @ a24f1f38, 50 / 10", "a24f1f38; 50/10", D + "smolvla_campS_nas10/episodes.jsonl", "policy_revision a24f1f380461…, chunk 50, n_action_steps 10", "match", ""),
 ("§1.3 table", "SmolVLA (earlier run): same checkpoint", "same", "2026-11-17 run smolvla_nominal/campaign1_valid/meta.json hf_commits", "models--lerobot--smolvla_libero a24f1f380461…", "match", ""),
 ("§1.3 table", "SmolVLA (earlier run) … fp32 backbone … RTX 3090", "fp32; RTX 3090", "earlier-run meta.json / episodes.jsonl", "no dtype or GPU-name field in the earlier run's records (host server-A, gpu index '1')", "not-checkable", "not recorded in the earlier run's data files"),
 ("§1.3 table", "SmolVLA (earlier run) 3,000 (10 tasks × 50 initial states × 6 noise seeds)", "3,000", "earlier-run campaign{1,2}_valid/episodes.jsonl (libero_10)", "3,000; seeds 0-5 × 500", "match", ""),
 ("§1.3 table", "π0.5 (earlier run) `lerobot/pi05_libero_finetuned_v044`", "pi05_libero_finetuned_v044", "earlier-run data/pi05_nominal (name appears in its files)", "pi05_libero_finetuned_v044 found", "match", "revision not quoted"),
 # §1.3 prose
 ("§1.3 l.73", "the object and fixture poses of an episode are identical in all four arms (checked bit for bit on 20 keys)", "identical, 20 keys",
  D + "*/episodes/*.npz model_body_pos/quat, sim_state_reset", "model_body_pos+quat bit-identical: c3 smoke A vs arm A 20/20, arm B 20/20, arm S 20/20, arm L 20/20 (and S vs L on all 500 keys via body_pos_md5); sim_state_reset identical for A/B/S (20/20, S vs A 200/200) but NOT for Light-WAM (0/20, max|d| 1.63: recorded at t = 0 right after set_init_state vs t = 0.5 after 10 settle steps)",
  "imprecise", "the bit-for-bit check covers the fixture (model body) poses; Light-WAM's object state is not shown bit-identical by any stored record (different recording point). Proposed: 'the fixture poses of a key are bit-identical in all four arms (checked on every shared key) and the objects start from the same LIBERO initial state'"),
 ("§1.3 l.74", "30 instead of 10 settle steps", "30 vs 10", D + "lw_campL_nas10 num_steps_wait; lerobot/sim/integrations/libero.py:163", "num_steps_wait 30 (Light-WAM); LeRobot default num_steps_wait = 10; sim_state time 0.5 = 10 × 0.05 s in c3/S records", "match", ""),
 ("§1.3 l.75", "a 700-step instead of a 520-step limit", "700 vs 520", "episodes.jsonl max_steps", "Light-WAM 700; arm A / B / S 520", "match", ""),
 ("§1.3 l.81", "the random generator is restored, so the executed actions are bit-identical to a run without monitoring (checked)", "bit-identical",
  D + "c3_verify_plain_nas16 vs c3_verify_mon8_nas16 (per-episode npz)", "whole-episode executed actions equal on 4/4 keys; also smoke A (no monitoring) vs verify_mon8 4/4", "match", "checked on 4 keys"),
 ("§1.3 l.83", "consistency error at query k compares the last 8 actions of the chunk issued 8 steps earlier with the first 8 of the new chunk", "-", "geometry: chunk 16 issued at 8(k-1)", "covers steps 8k-8..8k+7; last 8 = 8k..8k+7 = first 8 of the chunk at 8k", "match", ""),
 ("§1.3 l.84", "This doubles the number of policy queries", "×2", D + "c3_campA_nas16_mon8 n_calls / n_exec_calls", "31.7 / 16.08 = 1.97 (a chunk that ends the episode early gets no shadow query)", "match", ""),
 ("§1.3 l.87", "The rule which arm is primary was written before the 8-step smoke was read", "before", "JOURNAL.md 14:13 (commit 3b24dcd 14:13); c3_smoke_B_nas8 episode times", "rule 14:13; 8-step smoke ran 14:25-14:46; verdict 14:54", "match", ""),
 ("§1.3 l.87", "arm A unless re-planning leaves the success rate within 2 of 20 episodes", "rule", "JOURNAL.md 14:13", "'if the 8-executed-steps setting is within 2 episodes … campaign at 8 executed steps …; if it costs more than 2 episodes, … official 16 with monitoring-only queries'", "match", ""),
 ("§1.3 l.88", "it did not (17 against 20 of 20)", "17 vs 20", D + "c3_smoke_B_nas8, c3_smoke_A_nas16 episodes.jsonl", "17/20 vs 20/20", "match", ""),
 # §2.3(a)
 ("§2.3(a)", "Cosmos3-Edge arm A published 95.2 % (476 of 500; MuJoCo 2.3.7)", "95.2 %; 476", "round-1 audit (model card)", "95.2 % = 476/500", "match", ""),
 ("§2.3(a)", "Cosmos3-Edge arm A this run 99.0 % [partial: 200 of 500], 2 / 200", "99.0 %; 2/200", D + "c3_campA_nas16_mon8/episodes.jsonl", "200 unique keys (tasks 0-9 × inits 0-19), 198 successes = 99.0 %, failures task 3 init 2 and task 9 init 13 (both max_steps 520)", "match", "the 200 are inits 0-19 of every task, not a random sample of the 500; campaign stopped at 18:30 (STOP file)"),
 ("§2.3(a)", "Light-WAM published 93.0 % (465 of 500)", "93.0 %; 465", "rounds/01/survey_wam.md l.73; rounds/02/lightwam_feasibility.md l.39", "93.0; 465/500", "match", ""),
 ("§2.3(a)", "Light-WAM this run 90.0 %, 50 / 500", "90.0 %; 50/500", D + "lw_campL_nas10/episodes.jsonl", "500 unique, 450 successes = 90.0 %, 50 failures (per task 6/0/3/3/9/1/9/1/16/2)", "match", ""),
 ("§2.3(a)", "(89.2 % within the 520 steps of the other arms)", "89.2 %", D + "lw_campL_nas10/episodes.jsonl first_success_step", "446/500 = 89.2 % (4 successes at steps 549, 555, 569, 595)", "match", ""),
 ("§2.3(a)", "SmolVLA arm S 69.6 %, 152 / 500", "69.6 %; 152", D + "smolvla_campS_nas10/episodes.jsonl", "500 unique, 348 successes = 69.6 %, 152 failures (per task 31/3/9/2/25/8/25/13/21/15)", "match", ""),
 ("§2.3(a)", "70.8 % in the earlier run (same checkpoint, other harness and GPU)", "70.8 %", "earlier-run campaign{1,2}_valid/episodes.jsonl", "70.8 % is the noise-seed-0 cohort only (354/500); all 3,000 episodes give 68.1 %; earlier run also used a 500-step limit (meta.json) against 520 here",
  "imprecise", "Proposed: '70.8 % for the earlier run's noise-seed-0 cohort (68.1 % over all 3,000; same checkpoint, other harness, GPU and a 500-step limit)'"),
 ("§2.3(a)", "(per-task rank correlation with the earlier run 0.93)", "0.93", "per-task success, own Spearman", "0.927 vs the seed-0 cohort; 0.900 vs all 3,000 episodes", "imprecise", "Proposed: 'per-task rank correlation with the earlier run's seed-0 cohort 0.93 (0.90 with all six seeds)'"),
 # §2.3(b) / 'what the complete arms show'
 ("§2.3(b) Cosmos3 row", "Successful episodes with an alarm 25 % (83 % after re-normalisation)", "25 %; 83 %", "data/an/transfer/pi0_bundled__c3A_env7_episodes.csv.gz (det_zs >= 0 among the 198 successes)", "src norm: 20.2 / 28.3 / 25.8 % -> mean 24.7 %; dst norm: 91.4 / 83.3 / 74.2 % -> mean 83.0 %", "match", ""),
 ("§2.3 l.225", "with 2 failures in 200 episodes", "2 / 200", D + "c3_campA_nas16_mon8", "2 / 200", "match", ""),
 ("§2.3 l.227", "with the shipped detector an alarm in a quarter of the successful episodes", "a quarter", "as above", "24.7 %", "match", ""),
 ("§2.3 l.227", "one is alarmed after 136–144 steps by the SmolVLA-trained probe and by STAC-Single", "136–144", "results/an/c3A/failure_cases.csv", "task 3 init 2: SmolVLA probe (a) steps 136 (dst) / 144 (src), STAC 136-144 ✓; but the π0 detectors with target normalisation alarm it already at step 64 (3/3 and 15/15 models)",
  "imprecise", "true for the detectors named, but not the earliest alarm; see next row"),
 ("§2.3 l.228", "one looks like a success in the early window to every detector (rank 21–53 among same-task successes)", "rank 21–53",
  "results/an/c3A/failure_cases.csv", "task 9 init 13: ranks 21-53 ✓ (8 detector rows); but it is ALSO alarmed at the detectors' own thresholds: STAC-Single with SmolVLA's threshold at step 136 (the same as the first failure), the π0 and SmolVLA probes with target normalisation at step 80 (all models), STAC with π0's threshold at 344",
  "wrong", "the contrast 'one alarmed / one looks like a success' does not hold at the shipped thresholds. Proposed: 'both failures raise alarms at the detectors' own thresholds (task 3 / init 2 at steps 64-144, task 9 / init 13 at steps 80-344), as do a quarter to most of the successes; in the early window the second failure ranks only 21-53 % among same-task successes, i.e. looks like a success'"),
 ("§2.4(b) item 3", "Cosmos3-Edge's in arm A is −0.13 (198 successes)", "198", D + "c3_campA_nas16_mon8", "198 successes", "match", "correlation value itself is in another fork's scope"),
 # §2.4(b) item 1
 ("§2.4(b) item 1", "trained with action loss on chunk steps 0–7 only", "0–7", "weights/lightwam/lightwam-checkpoints/lightwam_libero_10/config.yaml l.290-294", "loss.action_temporal_weighting: enabled true, num_prefix_steps 8, prefix_weight 1.0, tail_weight 0.0 (used in lightwam.py:133-150)", "match", ""),
 ("§2.4(b) item 1", "official evaluation executes 10 steps and the detector compares the previous chunk's steps 10–31 with the new chunk", "10; 10–31", D + "lw_campL_nas10 (chunk 32, n_action_steps 10)", "prev[10:32] vs cur[0:22]", "match", ""),
 ("§2.4(b) l.264", "The policy is also deterministic", "-", "lw_smoke seed_independence_maxabs; lightwam.py", "0.0", "match", ""),
 # §2.5
 ("§2.5 l.321", "object and fixture poses of a key are bit-identical in the Cosmos3-Edge, SmolVLA and Light-WAM records (checked on the 20 smoke keys of Light-WAM against Cosmos3-Edge)", "bit-identical",
  "per-episode npz model_body_pos/quat, sim_state_reset", "fixture poses bit-identical on all shared keys; Light-WAM's sim_state_reset differs (recorded before settling, t = 0, vs t = 0.5)", "imprecise",
  "same issue as §1.3. Proposed: 'fixture poses of a key are bit-identical in the Cosmos3-Edge, SmolVLA and Light-WAM records (checked on all shared keys), and the objects start from the same LIBERO initial state; Light-WAM's first observation differs because it settles for 30 instead of 10 steps'"),
 ("§2.5 l.324", "Light-WAM … difference 0 between two seeds on the GPU", "0", D + "lw_smoke/episodes.jsonl seed_independence_maxabs (device cuda)", "0.0 on all 20 keys", "match", ""),
 ("§2.5 l.326", "Five separate processes (two smokes, three verification runs) agree bit for bit … whole episodes for four of them; the first chunk of each key for the smoke with 8 executed steps", "5 processes",
  "per-episode npz of c3_smoke_A_nas16, c3_smoke_B_nas8, c3_verify_plain_nas16, c3_verify_mon8_nas16, c3_verify2_mon8_nas16", "smoke A = verify_plain = verify_mon8 = verify2 on whole-episode actions for every shared key (4/4, 4/4, 2/2, …); smoke B equals all of them on the first chunk (20/20, 4/4, 2/2)", "match",
  "also: arm B's campaign process (21:18) reproduces smoke B's whole episodes on all 20 smoke keys — a sixth process of the class"),
 ("§2.5 l.329", "the monitoring-only queries leave the executed actions bit-identical", "bit-identical", "verify_plain vs verify_mon8", "4/4", "match", ""),
 ("§2.5 l.329", "The 200-episode campaign process of arm A … differs from all of them from the first chunk on all 20 shared keys", "all 20", "c3_campA_nas16_mon8 vs smoke A / smoke B / verify* (npz)", "first executed chunk differs on 20/20 smoke keys (and on 4/4, 4/4, 4/4 verify keys)", "match", ""),
 ("§2.5 l.330", "(0.004–0.4 on values of order 0.5", "0.004–0.4", "max|Δ| of the first executed chunk (env space) per key, arm A vs smoke A", "0.0022–0.349 over the 20 keys; first-chunk |values|: position dims median 0.01-0.22 (max 0.45), gripper ±1", "imprecise",
  "Proposed: '(maximum difference 0.002–0.35 per key, on actions of magnitude up to about 0.5, gripper ±1'"),
 ("§2.5 l.331", "same scene, same first frame, same noise seed", "same", "episodes.jsonl body_pos_md5, first_frame_md5, noise_seed; npz sim_state_reset", "20/20 equal for each", "match", ""),
 ("§2.5 l.331", "All 20 shared keys succeed in both", "20/20", "episodes.jsonl", "smoke A 20/20, arm A on those keys 20/20", "match", ""),
 ("§2.5 l.332", "of four keys re-run after the pause, one flips: task 3 / initial state 2 fails in arm A and succeeds in the re-run", "1 of 4", D + "c3_verify2_mon8_nas16 (18:33-18:36, after STOP at 18:30) vs arm A", "keys 0/0, 0/2, 3/0, 3/2: success 4/4 in the re-run vs 1,1,1,0 in arm A", "match", ""),
 ("§2.5 l.333", "[cause: test with cuDNN's per-process algorithm selection switched off — pending]", "pending", D + "c3_cudnn0_r1, c3_cudnn0_r2 (21:07-21:16); JOURNAL 21:16", "test done: the two benchmark-off processes are bit-identical to each other (4/4 whole episodes) and differ from the benchmark-on class (0.0025-0.0049) and from arm A (0.0033-0.0045) from the first chunk; both succeed on task 3 / init 2",
  "imprecise", "outdated in a draft committed after 21:16. Proposed: 'The cause is the per-process choice of convolution algorithm: two processes with cuDNN autotuning off are bit-identical to each other but differ from both the benchmark-on class and arm A from the first chunk (JOURNAL 21:16)'"),
 ("JOURNAL 16:17 (consistency)", "every episode is a deterministic function of its key … verified bit-identical across processes", "-", "arm A vs class", "contradicted by arm A (differs on 20/20 keys)", "imprecise", "journal line, not the report; the report's §2.5 already states the correct picture"),
]
cols = ["id", "location", "quoted_text", "claimed_value", "source", "rederived_value", "status", "note"]
with open(W + "/scripts/audit_r02_f1_rows.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    for i, r in enumerate(R):
        w.writerow([f"F1-{i + 1:03d}"] + list(r))
from collections import Counter
print(len(R), Counter(r[5] for r in R))
