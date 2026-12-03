"""Re-check of the corrected lines of rounds/01/REPORT.md (git diff HEAD). Appends rows (section 'recheck') to
results/audit/round-01.csv. Values below were computed in this session (commands in the method column)."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv

W = _WM_REPO
R = [
    ("header: other user's job '10,388 MiB = 10.9 GB'", "10,388 MiB = 10.9 GB", "10,388 MiB × 1.048576 = 10.89 GB (nvidia-smi 14:04)", "nvidia-smi", "arithmetic", "match", ""),
    ("header: '272 items, 259 matched; the 8 wrong or imprecise ones … 5 could not be checked'", "272 / 259 / 8 / 5",
     "272 rows: 259 match, 6 mismatch + 2 rounding = 8, 5 not_checkable", "results/audit/round-01.csv (before recheck rows)", "Counter of verdict", "match",
     "the CSV now also holds the recheck rows; the counts refer to the first pass"),
    ("§0.1 'nothing outside the download rule as I read it (three dependency wheels … §8)'", "three wheels", "§8: flash-attn, natten, transformer-engine (3)", "REPORT §8, survey", "read", "match", ""),
    ("§0.2 'Cosmos3-Nano also qualifies but needs 33 GB'", "33 GB",
     "survey_wam.md: 16.45 B BF16 = 32.9 GB of weights; 39 GB at eval (Cosmos hardware table)", "rounds/01/survey_wam.md l.98, l.227; survey.md l.43", "grep", "mismatch",
     "33 GB is the weights alone; the published evaluation footprint is 39 GB. Proposed: 'needs 33 GB for the bf16 weights alone (39 GB at evaluation)'"),
    ("§0.2 'UD-VLA, UniWAM and DiT4DiT qualify by architecture, behaviour at inference not verified'", "-", "survey_wam.md Bin 2/3", "survey_wam.md", "read", "match", ""),
    ("§0.2 second group now includes BridgeWAM and UniVLA", "BridgeWAM, UniVLA",
     "survey_wam.md: BridgeWAM 'QUALIFIES (training-time joint, action-only inference)' V; UniVLA 'QUALIFIES (training-time joint), judgement, unverified'",
     "survey_wam.md l.44, l.47", "grep", "mismatch",
     "minor: UniVLA's verdict is marked 'judgement, unverified' in the survey but listed without qualifier. Proposed: '…, UniVLA (unverified))'"),
    ("§0.3 'at most 24 failures (5 to 24, depending on the model)'", "5 to 24", "500×(1−SR): Long-WAM IDM 5 … Cosmos3-Edge 24", "survey_wam.md §B (row S014)", "arithmetic", "match", ""),
    ("§0.4 'each of the 27 bundled checkpoints reproduces its reference AUC exactly'", "27", "4 benchmarks × 6 runs + multi-stage 3 = 27 result.json, all auc == reference_auc", "results/ap_table1/evaluate/*/*/result.json", "count + equality", "match", ""),
    ("§0.4 'three-run means within 0.9 points of the published value in all nine cells (equal at one decimal in six)'", "≤0.9; 6 equal",
     "max |mean − published| = 0.857 (π0 seen 79.243 vs 80.1); others 0.008–0.255; equal at one decimal in 6 of 9", "evaluate/*/result.json, configs/table1.json", "recomputed", "match", ""),
    ("§1(a) '480 of the 639 … references (472 of 626 distinct files …)'", "472 of 626", "rerun: 639 refs / 480 missing; unique paths 626 / 472 missing", "scripts/audit_r01_web/asset_coverage_rerun.txt", "rerun", "match", ""),
    ("§2 'The paper itself cites six world-action-model works'", "six", "WAMs [8, 9, 10, 11, 33, 34]", "paper (row S084)", "primary source", "match", ""),
    ("§3 'the released 18 % test split about 4'", "18 %; 4", "seen partitions test 90/500 = 18 %; 24 × 0.18 = 4.3", "evaluate/pi0_libero/allseen_run_*/partitions.json", "count", "match",
     "applies to the seen partitions; the unseen ones test on 150/500 = 30 %"),
    ("§3 'The protocol rule (cross-validation primary, paper's protocol next to it) … 13:06'", "13:06", "JOURNAL 13:06 [lead] 'Rule fixed … protocol B … primary; protocol A reported next to it'", "JOURNAL.md l.22", "grep", "match", ""),
    ("§4 'huggingface_hub moved from 2.4.0 down to 1.32.0', 'diffusers 0.39.0 added'", "2.4.0 → 1.32.0",
     "2026-11-17 env_rollout: huggingface_hub-2.4.0 (no diffusers); env_lerobot: 1.32.0, diffusers 0.39.0", "site-packages dist-info of both envs", "ls / importlib.metadata", "match", ""),
    ("§4 1.4 cm sentence now marked as experimenter's observation, not re-derived", "-", "consistent with row T014", "JOURNAL 13:40", "read", "match", ""),
    ("§4 VAE: 'hash of the gated file is from the HF API as recorded in the survey; the downloaded ungated file has that hash'", "38071ab5…",
     "sha256(downloaded) = 38071ab59bd9…d981 = survey value; survey_wam.md sources = 'HF API ?blobs=true (LFS sha256)'", "weights/cosmos_policy/wan_vae, survey_wam.md l.6, l.127", "sha256sum", "match", ""),
    ("§4 two-patch description (one: gated base + unrelated checkpoint at import; other: VAE path to local copy)", "2 patches",
     "0001: model-480p-16fps.pt + ALOHA ckpt not resolved at import; 0002: COSMOS_POLICY_VAE_PTH override", "third_party_patches/cosmos_policy/*.patch", "read", "match", ""),
    ("§5 'released partitions 1 and 3 hold out the same tasks, so the three runs contain only two distinct choices'", "1 = 3",
     "π0 unseen run_1 and run_3: test tasks task_4 task_5 task_7, identical test episode sets; run_2: task_0 task_4 task_5", "evaluate/pi0_libero/unseen_run_*/partitions.json", "set equality", "match", ""),
    ("§5 'OpenVLA retraining [running] (2 of 6 runs done)'", "2 of 6", "allseen_run_1, allseen_run_2 have result.json at 14:09; training process alive", "train_libero/openvla_libero/", "ls", "match", "time-dependent"),
    ("§6 'is 1.3 points above a lookup table'", "1.3", "79.416 − 78.082 = 1.334", "pi0_released metrics.csv", "recomputed", "match", ""),
    ("§6 'STAC-Single is 3.1 points above the probe (73.1 vs 70.0), inside the probe's run-to-run spread of 4.0'", "3.1; 4.0",
     "73.148 − 70.000 = 3.148; ActProbe same-task per run 73.33 / 64.44 / 72.22, pop std 3.954 (range 8.9)", "smolvla_lw metrics.csv A allseen", "recomputed", "match",
     "'spread' = population std; the range is 8.9"),
    ("§7 π0.5: '1,500 planned; 1,070 of the original ones ran on GPU 0 … valid subset 597 episodes at 81.9 %, not balanced over tasks'", "1,070; 597; 81.9 %",
     "campaign6: 1,070 of 1,500 gpu '0'; campaign6_valid: 597 libero_10, 489 successes = 81.91 %; per task 28–137 episodes", "2026-11-17 run data/pi05_nominal/campaign6{,_valid}/episodes.jsonl (read-only)", "Counter", "match", ""),
    ("§8 'Disk: 39 GB of the 60 GB cap at 14:04 … remaining 12–13 GB cache'", "39 GB @14:04; 12–13 GB",
     "du -s --si $RUN = 39G at 14:04; cache/uv_cp 12G (14:01) / 13G (14:04)", "du", "live du", "match", "the 13:53 values are marked as not re-derivable, as they should be"),
    # late addition: GPU check of Cosmos3-Edge (data/c3_check/check_bf16.json, logs/wm_c3_check_bf16.log, logs/wm_c3_smoke.log)
    ("header 'except one memory / speed check of Cosmos3-Edge on the GPU (§4, 14:08); no rollout of ours has finished yet'", "14:08",
     "check ran 14:04:10–14:08:03 (log); smoke episodes.jsonl has 0 lines at 14:10", "logs/wm_c3_check_bf16.log, data/c3_smoke_A_nas16/", "read", "match", ""),
    ("§4 '4.56 B parameters in bf16'", "4.56 B", "4,558,965,708 bf16 (+4,722,688 fp32 in time_embedder)", "check_bf16.json param_dtypes", "read", "match", ""),
    ("§4 'GPU memory of our process 9,434 MiB at most'", "9,434 MiB", "nvsmi_proc_mib_max_sampled_1s = 9434", "check_bf16.json", "read", "match",
     "a 1-s-sampled maximum, not a true peak"),
    ("§4 'torch peak 8,874 MiB allocated'", "8,874 MiB", "torch_peak_alloc_mib = 8873.93", "check_bf16.json", "read", "match", ""),
    ("§4 'so it fits next to the other user's job'", "fits", "9,434 + 10,388 = 19,822 MiB of 24,564; 9,434 MiB = 9.2 GiB < 12 GB cap", "check_bf16.json, nvidia-smi", "arithmetic", "match", ""),
    ("§4 '2.75 s per policy call (median after the first call)'", "2.75 s", "median_ms_after_first = 2750.3 (calls 2–4 were 4.2 / 4.5 / 3.4 s, warm-up)", "check_bf16.json call_ms", "read", "match", "9 calls only"),
    ("§4 'the same observation and seed give a bit-identical chunk'", "bit-identical", "same_seed_bitwise_equal = true, maxabs 0.0", "check_bf16.json", "read", "match", ""),
    ("§4 'the checkpoint's 30 sampler steps'", "30", "config.json num_inference_steps = 30; check_repro.py does not override it", "HF snapshot config.json; wm/check_repro.py", "grep", "match", ""),
    ("§4 'a full 510-step episode'", "510", "harness uses 520 for libero_10: smoke log 'max_steps per episode = 520 (lerobot suite default)'; lerobot/sim/integrations/libero.py:138 'libero_10': 520",
     "logs/wm_c3_smoke.log l.12; env_lerobot lerobot source", "read", "mismatch", "510 is wrong; the harness budget is 520 steps"),
    ("§4 '32 calls at the official setting'", "32", "ceil(520/16) = 33", "arithmetic on 520", "arithmetic", "mismatch", "32 would follow from 510"),
    ("§4 '(about 1.5 min of policy time)'", "1.5 min", "33 × 2.75 s = 90.8 s = 1.5 min", "arithmetic", "arithmetic", "match", "holds with 33 calls too"),
    ("§4 '64 calls with 8 executed steps'", "64", "520/8 = 65", "arithmetic on 520", "arithmetic", "mismatch", ""),
    ("§4 '(about 2.9 min)'", "2.9 min", "65 × 2.75 s = 178.8 s = 3.0 min", "arithmetic", "arithmetic", "mismatch", "64 × 2.75 = 2.93 min; with 65 calls 2.98 -> 3.0"),
    ("§4 '1,500 episodes one at a time would take days'", "days", "1,500 × 1.5 min = 38 h (official) / × 3.0 min = 75 h of policy time alone, at the 520-step maximum", "arithmetic", "arithmetic", "match",
     "upper bound (successful episodes end earlier); still 'days' for the 8-step setting, about 1.6 days for 16 at the maximum"),
    ("§4 'The 20-episode check started at 14:08 and is running'", "14:08, running", "tmux wm-c3-smoke created 14:08:28; log: 'plan 20 episodes' 14:08:49; alive at 14:10, 0 episodes written", "tmux ls, logs/wm_c3_smoke.log", "live", "match", "time-dependent"),
    ("§8 'one memory / speed check (9.4 GB for under 5 minutes)'", "9.4 GB; < 5 min",
     "9,434 MiB = 9.89 GB = 9.21 GiB; duration 14:04:10–14:08:03 = 3.9 min", "check_bf16.json, logs/wm_c3_check_bf16.log", "arithmetic", "rounding",
     "same unit slip as the old '10.4 GB' (MiB/1000). Proposed: '9,434 MiB = 9.9 GB for under 5 minutes'"),
    ("§8 'since 14:08, the 20-episode check of Cosmos3-Edge'", "14:08", "tmux 14:08:28, n_action_steps 16 per log l.11", "logs/wm_c3_smoke.log", "read", "match", ""),
]
rows = [dict(id=f"R{i + 1:03d}", section="recheck", quoted_text=q, quoted_value=v, rederived_value=r, source=s, method=m, verdict=vd, note=n)
        for i, (q, v, r, s, m, vd, n) in enumerate(R)]
cols = ["id", "section", "quoted_text", "quoted_value", "rederived_value", "source", "method", "verdict", "note"]
with open(W + "/results/audit/round-01.csv", "a", newline="") as f:
    csv.DictWriter(f, fieldnames=cols).writerows(rows)
print(len(rows), sum(r["verdict"] == "mismatch" for r in rows))
