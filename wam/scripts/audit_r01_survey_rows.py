"""[exp-audit] Survey-fact rows (REPORT.md §0-§3, model-card facts of §4, survey facts of §7) -> audit_r01_survey_rows.csv.
Each row was checked by hand against the named source; this file only records the outcome."""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
SW = "rounds/01/survey_wam.md"; SV = "rounds/01/survey.md"; WEB = "scripts/audit_r01_web/"
PAPER = "~/agent-runs/2026-11-17-actprobe/papers/actprobe/actprobe_v1.txt"
M, X, R, N = "match", "mismatch", "rounding", "not_checkable"
rows = [
# --- §0 conclusion
("§0.1", "Cosmos Policy on RoboCasa ... published success 67.1 %", "67.1 %", "67.1 %", WEB + "cp_robocasa_card.md (HF card line 13/19); " + SW + " B", "HTTP GET of HF model card", M, "matches primary source; also matches survey"),
("§0.1", "has overlapping action chunks in its official setting", "32/16", "--chunk_size 32 --num_open_loop_steps 16", WEB + "cp_ROBOCASA.md lines 66-67", "HTTP GET of official ROBOCASA.md", M, "matches primary source"),
("§0.1", "runs on the tasks for which the ActProbe repository ships VLA data (GR00T, π0.5)", "same 24 tasks", "Cosmos eval list: 24/24 ActProbe tasks; π0.5 probe_data: 24/24; GR00T metrics_logs: 22/24 (CloseDrawer, CloseSingleDoor missing)", "third_party/cosmos-policy/.../run_robocasa_eval.py; benchmarks/{groot,pi05}_robocasa/data", "set comparison of task names", M, "matches survey (C2); GR00T covers only 22 of the 24 tasks — worth stating in §1(a)"),
("§0.1", "Cosmos Policy on RoboCasa is the only world-action model found that (a)...(d)", "only", "DeVA (RoboCasa 24 tasks, 66-72 %) is the other candidate, but its H and inference-time video are unverified", SW + " A, C5, D", "read survey", M, "matches survey; 'only' holds because DeVA's overlap/H is unknown (?/16)"),
("§0.1", "Its code, weights and environment need nothing outside the download rule", "nothing outside", "lock file installs 3 prebuilt wheels from GitHub releases of nvidia-cosmos/cosmos-dependencies (report §8)", "REPORT §8; BRIEF Rules", "judgement", N, "could not check: whether nvidia-cosmos/cosmos-dependencies counts as an 'official repo of the papers involved' is a rule interpretation; §0.1 and §8 should agree (§8 flags it 'to be noted')"),
("§0.1", "simulator assets exist only on utexas.box.com", "utexas.box.com", "download_kitchen_assets.py URLs are utexas.box.com; HF robocasa/robocasa-assets lacks 480/639 fixture refs", "third_party/robocasa-cosmos-policy/robocasa/scripts/download_kitchen_assets.py", "grep + coverage rerun", M, "matches survey and local clone"),
("§0.1", "A second, smaller question concerns a Google Drive checkpoint (UVA)", "Google Drive", "UVA LIBERO-10 ckpt via gdown only; no HF mirror found", SV + " §5 UVA", "read survey", M, "matches survey"),
("§0.2", "Of about 35 surveyed models", "about 35", "31 names in survey.md table (23 rows + 3 + 5 in grouped rows) + DeVA, BridgeWAM, WorldDiT in survey_wam.md = 34; 36 counting UNITAS and UniW-A-M (named, not examined)", SV + " §1; " + SW + " A, B3, §5", "count of distinct model names", M, "matches survey (34-36)"),
("§0.2", "those that generate future observations at inference ... and have public checkpoints on LIBERO or RoboCasa are Cosmos Policy, Cosmos3-Edge, Long-WAM, LingBot-VA, DeVA and FastWAM in its optional imagination mode", "6 models", "survey also lists Cosmos3-Nano (QUALIFIES, public LIBERO ckpt, 97.6 %, out of scope >24 GB) and, unverified, UD-VLA (QUALIFIES, unverified; public LIBERO ckpt), UniWAM and DiT4DiT (QUALIFIES by architecture, inference ?)", SW + " A, B2, B3", "read survey", X, "mismatch: list is incomplete as worded; Cosmos3-Nano is excluded only by memory, UD-VLA/UniWAM/DiT4DiT have unverified inference behaviour"),
("§0.2", "A second group is trained jointly but outputs only actions at inference (FastWAM default, Light-WAM, UVA, WorldVLA / RynnVLA-002)", "5 models", "survey also gives this verdict to UniVLA video-sft (public LIBERO ckpt, 94.0 %, 'judgement, unverified') and BridgeWAM (L10 SR not found); UWM has no L10 ckpt", SW + " A", "read survey", X, "mismatch (minor): UniVLA and BridgeWAM omitted without a stated reason"),
("§0.2", "VLA-JEPA, DreamVLA, Seer, GR00T/FLARE, LaWAM and VPP do not qualify", "6 models", "survey DOES NOT QUALIFY: Seer, WorldDiT, DreamVLA, VLA-JEPA, FLARE/GR00T, LaWAM, VPP (7)", SW + " A", "read survey", M, "matches survey; WorldDiT missing here but listed in §2"),
("§0.3", "Cosmos Policy on LIBERO, Cosmos3 and DiT4DiT execute the whole predicted chunk", "16/16, 16/16, 8/8", "Cosmos Policy LIBERO 16/16 (LIBERO.md); Cosmos3-Edge config chunk_size 16, n_action_steps 16; DiT4DiT 8/8 (survey)", WEB + "cp_LIBERO.md l.57-58; " + WEB + "c3_config.json; " + SW + " A", "HTTP GET + survey", M, "matches primary source (Cosmos Policy, Cosmos3); DiT4DiT matches survey"),
("§0.3", "no model that generates video at inference has a public LIBERO-10 checkpoint below 95 % published success", "none < 95 %", "lowest: Cosmos3-Edge 95.2 %; others 97.0-99.0 %", SW + " C5, B", "read survey", M, "matches survey"),
("§0.3", "i.e. 12–24 failures in the paper's 500-episode cohort", "12–24", "500×(1−SR): Cosmos3-Edge 24, Cosmos Policy 12, Cosmos3-Nano 12, FastWAM-IDM 15, Long-WAM COD 13 / IDM 5, LingBot-VA 8 (7.5) -> 5–24", SW + " B (Fails /500 column)", "recomputed 500×(1−SR)", X, "mismatch: the range over the video-at-inference models with L10 checkpoints is 5–24, not 12–24"),
("§0.3", "(the paper's VLAs: 134 failures for π0)", "134", "134 failures of 500 (success 366, 73.2 %)", "benchmarks/pi0_libero/data/metrics_logs/task_*.jsonl", "counted success==false", M, "matches primary source (released data)"),
# --- §1
("§1(a)", "The Cosmos Policy authors' RoboCasa fork (moojink/robocasa-cosmos-policy", "moojink/robocasa-cosmos-policy", "ROBOCASA.md: git clone https://github.com/moojink/robocasa-cosmos-policy.git", WEB + "cp_ROBOCASA.md l.30", "HTTP GET", M, "matches primary source"),
("§1(a)", "RoboCasa 0.2.0", "0.2.0", "setup.py version=\"0.2.0\"; robocasa/__init__.py __version__ = \"0.2.0\"", "third_party/robocasa-cosmos-policy/setup.py:42", "grep local clone", M, "matches primary source (clone)"),
("§1(a)", "fetches its scene assets with robocasa/scripts/download_kitchen_assets.py from RoboCasa's Box storage", "utexas.box.com", "script URLs https://utexas.box.com/shared/static/...zip", "third_party/robocasa-cosmos-policy/robocasa/scripts/download_kitchen_assets.py", "grep", M, "matches primary source; survey.md says 5 zips"),
("§1(a)", "the Hugging Face dataset robocasa/robocasa-assets is published by the RoboCasa authors' organisation", "robocasa org", "HF API author 'robocasa', rev 1b92c3d0, not gated; member names from journal 13:21", "HF API /api/datasets/robocasa/robocasa-assets", "HTTP GET", M, "matches primary source (org name); org membership taken from [exp-cp] journal"),
("§1(a)", "480 of the 639 mesh and texture files referenced by the fork's fixture definitions ... are in none of its archives", "480 of 639", "rerun: TOTAL 639 refs, in-zips 159, missing 480 (unique paths: 472 of 626 missing)", "scripts/audit_r01_web/asset_coverage_rerun.txt (zip lists from HTTP Range reads of the 5 central directories, scripts/audit_r01_ziplist.py)", "re-ran scripts/wm_cp_check_asset_coverage.py on fresh zip listings", M, "matches (re-derived); note the counts are file references, not distinct files (472 of 626 distinct files)"),
("§1(a)", "(microwaves, stoves, sinks, coffee machines …)", "groups fully missing", "missing: microwaves 76/76, stoves 113/113, sinks 69/69, coffee_machines 54/54, fridges 28/28, ovens 50/50", "asset_coverage_rerun.txt", "rerun", M, "matches (re-derived)"),
("§1(a)", "round 2 runs Cosmos Policy on the 24 RoboCasa kitchen tasks (official setting: 32 predicted / 16 executed steps)", "24; 32/16", "24 tasks (card, ROBOCASA.md); chunk 32 / open-loop 16", WEB + "cp_robocasa_card.md; cp_ROBOCASA.md", "HTTP GET", M, "matches primary source"),
("§1(a)", "compares with the paper's released GR00T and π0.5 RoboCasa features — a comparison at the paper's own failure rates", "GR00T, π0.5", "GR00T logs: 22 of 24 tasks; π0.5 probe data: 24 of 24", "benchmarks/*_robocasa/data", "set comparison", M, "matches survey; GR00T comparison will be on 22 tasks"),
("§1(b)", "UVA (Unified Video Action model, 0.5 B parameters)", "0.5 B", "~0.5B V (paper)", SV + " §1 row 4, §5", "read survey", M, "matches survey"),
("§1(b)", "publishes 90 % on LIBERO-10", "90 %", "L10 0.90 (500 tests) V", SV + " §5 UVA; " + SW + " B1", "read survey", M, "matches survey"),
("§1(b)", "(about 50 failures per 500 episodes)", "50", "500×0.10 = 50", SW + " B1", "arithmetic", M, "matches survey"),
("§1(b)", "executes 8 of 16 predicted steps, so its chunks overlap", "16/8", "16 / 8 in sim V (config horizon 32, n_action_steps 8)", SW + " A", "read survey", M, "matches survey"),
("§1(b)", "Its checkpoint is on Google Drive only", "Google Drive only", "gdown ID; no HF mirror found (HF search API)", SV + " §5 UVA", "read survey", M, "matches survey"),
("§1(b)", "it is in the 'training-time joint' group of §2 (video decoding is optional at inference)", "training-time joint", "QUALIFIES (training-time joint, action-only inference)", SW + " A", "read survey", M, "matches survey"),
# --- §2 definition
("§2", "Definition (DECISIONS.md, 2026-11-20): one model that jointly predicts future observations ... and actions, and outputs action chunks", "definition", "DECISIONS.md item 1: WAMs = models that jointly predict future observations (video / latent ...) and actions", "DECISIONS.md", "read", M, "matches source"),
("§2", "the judgement rule for borderline cases is: a generative video backbone (or a unified token model that generates images) trained jointly ... counts even if inference skips the video", "rule", "same rule, " + SW + " lines 24-26", SW, "read", M, "matches survey"),
# --- §2 table 1 Cosmos Policy RoboCasa
("§2 T1 Cosmos Policy RoboCasa", "Cosmos Policy (2 B video diffusion; actions, future images, proprio and value in one denoising pass)", "2 B", "2B (HF card 'Number of model parameters: 2B'); joint denoising per survey A", WEB + "cp_robocasa_card.md l.75; " + SW + " A", "HTTP GET + survey", M, "matches primary source"),
("§2 T1 Cosmos Policy RoboCasa", "RoboCasa, 24 kitchen tasks", "24", "24 kitchen manipulation tasks", WEB + "cp_robocasa_card.md l.13", "HTTP GET", M, "matches primary source"),
("§2 T1 Cosmos Policy RoboCasa", "Published success 67.1 %", "67.1 %", "67.1 %", WEB + "cp_robocasa_card.md l.13", "HTTP GET", M, "matches primary source"),
("§2 T1 Cosmos Policy RoboCasa", "H / s 32 / 16 (16)", "32/16 (16)", "--chunk_size 32 --num_open_loop_steps 16", WEB + "cp_ROBOCASA.md l.66-67", "HTTP GET", M, "matches primary source"),
("§2 T1 Cosmos Policy RoboCasa", "GPU memory 8.9 GB (authors)", "8.9 GB", "'1 GPU with 8.9 GB VRAM for RoboCasa sim benchmark tasks'", WEB + "cp_readme.md l.11", "HTTP GET", M, "matches primary source"),
("§2 T1 Cosmos Policy RoboCasa", "Usable here: blocked by §1(a)", "blocked", "assets only on box.com", "see §1(a) rows", "-", M, "matches survey"),
# Cosmos Policy LIBERO
("§2 T1 Cosmos Policy LIBERO", "97.6 % on LIBERO-10", "97.6 %", "'Long: 97.6%'", WEB + "cp_libero_card.md l.19", "HTTP GET", M, "matches primary source"),
("§2 T1 Cosmos Policy LIBERO", "H / s 16 / 16 (0)", "16/16 (0)", "--chunk_size 16 --num_open_loop_steps 16", WEB + "cp_LIBERO.md l.57-58", "HTTP GET", M, "matches primary source"),
("§2 T1 Cosmos Policy LIBERO", "GPU memory 6.8 GB (authors)", "6.8 GB", "'1 GPU with 6.8 GB VRAM for LIBERO sim benchmark tasks'", WEB + "cp_readme.md l.10", "HTTP GET", M, "matches primary source"),
("§2 T1 Cosmos Policy LIBERO", "yes, but 12 failures per 500 and no overlap", "12", "500×0.024 = 12", "arithmetic on 97.6 %", "arithmetic", M, "matches survey (12 · 36)"),
# Cosmos3-Edge
("§2 T1 Cosmos3-Edge", "Cosmos3-Edge (4.6 B; video latents and actions sampled jointly, no switch to skip the video)", "4.6 B", "survey: 4.6B (1.4B trained) V from cosmos3.mdx; safetensors header 4.56B BF16 + 4.7M F32; no skip flag V", SV + " §1 row 2; " + SW + " B1, C3", "read survey", M, "matches survey (not re-fetched: cosmos3.mdx)"),
("§2 T1 Cosmos3-Edge", "LIBERO-10", "LIBERO-10", "card: fine-tuned on LIBERO-10", WEB + "c3_readme.md l.19", "HTTP GET", M, "matches primary source"),
("§2 T1 Cosmos3-Edge", "Published success 95.2 %", "95.2 %", "'95.2% (476/500)'", WEB + "c3_readme.md l.35", "HTTP GET", M, "matches primary source"),
("§2 T1 Cosmos3-Edge", "H / s 16 / 16 (0); s is a setting", "16/16", "config.json chunk_size 16, n_action_steps 16; card: 'each chunk of 16 actions executed in full'", WEB + "c3_config.json; c3_readme.md l.83", "HTTP GET", M, "matches primary source"),
("§2 T1 Cosmos3-Edge", "GPU memory 10–11 GB (estimate)", "10–11 GB E", "10–11 GB E (15 GB with 10 envs V)", SW + " B1", "read survey", M, "matches survey (estimate, not measured)"),
("§2 T1 Cosmos3-Edge", "Usable here: chosen", "chosen", "shortlist #2", SW + " D", "read", M, "matches survey"),
# Long-WAM
("§2 T1 Long-WAM", "LIBERO-10 97.4–99.0 %", "97.4–99.0", "IDM 99.0, COD 97.4 V (LeRobot table)", SW + " B2", "read survey", M, "matches survey"),
("§2 T1 Long-WAM", "80 / 10 (70)", "80/10 (70)", "80/10 (70) V", SW + " A", "read survey", M, "matches survey"),
("§2 T1 Long-WAM", "15–18 GB (estimate; the LeRobot port needs > 24 GB)", "15–18 GB; >24 GB", "15–18 GB E with text cache; LeRobot port 24.8 GB BF16 weights incl. UMT5", SW + " B2, B3, C4", "read survey", M, "matches survey"),
("§2 T1 Long-WAM", "too few failures", "-", "5 / 13 per 500", SW + " B2", "read", M, "matches survey"),
# LingBot-VA
("§2 T1 LingBot-VA", "LIBERO-10 98.5 %", "98.5 %", "98.5 V", SW + " B2", "read survey", M, "matches survey"),
("§2 T1 LingBot-VA", "4 frames × 4 actions", "4×4", "4 latent frames × 4 actions per frame V", SW + " A", "read survey", M, "matches survey"),
("§2 T1 LingBot-VA", "18–24 GB (LeRobot doc)", "18–24 GB", "'inference needs roughly 18–24 GB of VRAM' V", SW + " C4", "read survey", M, "matches survey"),
# FastWAM IDM
("§2 T1 FastWAM optional", "97.0 % with, 95.8 % without", "97.0 / 95.8", "IDM 97.0, first-frame 95.8 (L10) V", SW + " B2, C1", "read survey", M, "matches survey"),
("§2 T1 FastWAM optional", "32 / 10 (22)", "32/10 (22)", "32/10 (22) V", SW + " A", "read survey", M, "matches survey"),
("§2 T1 FastWAM optional", "14–17 GB (estimate)", "14–17 GB", "14–17 GB E", SW + " B2", "read survey", M, "matches survey"),
("§2 T1 FastWAM optional", "must queue for memory; few failures; reserve", "-", "Bin 2 (queue); 15/21 per 500", SW + " B2, D", "read", M, "matches survey"),
# DeVA
("§2 T1 DeVA", "judgement call: frame generation at inference seen only from a server argument", "-", "'Probably yes: server arg --num_frames 33'", SW + " A", "read survey", M, "matches survey"),
("§2 T1 DeVA", "RoboCasa, 24 kitchen tasks", "24", "same 24-task kitchen set as ActProbe", SW + " C5", "read survey", M, "matches survey"),
("§2 T1 DeVA", "66.0–72.0 %", "66.0–72.0", "base 66.0, guidance 72.0 V", SW + " B1", "read survey", M, "matches survey"),
("§2 T1 DeVA", "? / 16", "?/16", "--action_horizon 16 V; H ?", SW + " A", "read survey", M, "matches survey"),
("§2 T1 DeVA", "7–10 GB (estimate)", "7–10 GB", "~7–10 GB E with --offload_text_encoder", SW + " B1", "read survey", M, "matches survey"),
("§2 T1 DeVA", "same asset question as §1(a)", "-", "DeVA RoboCasa client uses identical defaults to Cosmos", SW + " C2", "read", M, "matches survey (asset source for DeVA not stated in survey; inferred)"),
# table 2
("§2 T2 FastWAM default", "FastWAM default (LeRobot fastwam_libero_uncond_2cam224) LIBERO-10 94.0 %", "94.0 %", "94.0 V (LeRobot)", SW + " B2", "read survey", M, "matches survey"),
("§2 T2 FastWAM default", "32 / 10", "32/10", "32/10 upstream sim_libero.yaml; LeRobot example n_action_steps=10", SW + " A", "read survey", M, "matches survey (survey.md says '32 / 10 or 16')"),
("§2 T2 FastWAM default", "future video cannot influence the action in this checkpoint", "-", "first_frame_causal mask; same action by construction", SW + " A, C1", "read", M, "matches survey"),
("§2 T2 Light-WAM", "LIBERO-10 93.0 %", "93.0", "93.0 V", SW + " B1", "read survey", M, "matches survey"),
("§2 T2 Light-WAM", "32 / 10", "32/10", "32/10 (22) V", SW + " A", "read survey", M, "matches survey"),
("§2 T2 Light-WAM", "4.1 GiB (authors)", "4.1 GiB", "4.1 GiB peak V (Table 4)", SW + " B1; " + SV + " §5", "read survey", M, "matches survey"),
("§2 T2 UVA", "LIBERO-10 90.0 %", "90.0", "90.0 V", SW + " B1", "read survey", M, "matches survey"),
("§2 T2 UVA", "16 / 8", "16/8", "16/8 V", SW + " A", "read survey", M, "matches survey"),
("§2 T2 WorldVLA", "59.0–60.0 %", "59.0–60.0", "59.0 (256) / 60.0 (512) V", SW + " B2", "read survey", M, "matches survey"),
("§2 T2 WorldVLA", "10 / ?", "10/?", "K = 10 (Long) V; s ?", SW + " A", "read survey", M, "matches survey"),
("§2 T2 WorldVLA", "7 B autoregressive, 16–18 GB (estimate): must queue", "7 B; 16–18 GB", "Chameleon-7B; 16–18 GB E; Bin 2", SW + " B2", "read survey", M, "matches survey"),
("§2 T2 RynnVLA-002", "94.4 % (87.6 % with discrete actions)", "94.4 / 87.6", "continuous 94.4, discrete 87.6 V", SW + " B2", "read survey", M, "matches survey"),
("§2 T2 RynnVLA-002", "10 / ?", "10/?", "time_horizon 10 V; s ?", SW + " A", "read survey", M, "matches survey"),
("§2 T2 (omitted)", "(tables 1-2 as a whole)", "-", "survey rows not in either table: Cosmos3-Nano (qualifies, >24 GB), UD-VLA, UniWAM, DiT4DiT, HiMem-WAM (qualify, unverified), UniVLA, BridgeWAM (training-time joint)", SW + " A, B", "read survey", N, "could not check intent: these are not mentioned anywhere in §2 except Cosmos3-Nano under 'out of scope'; suggest one line naming them as 'qualify by architecture, inference behaviour unverified'"),
# lists
("§2 lists", "Does not qualify: VLA-JEPA, DreamVLA, FLARE / GR00T N1.5–1.6 (auxiliary prediction losses, training only)", "-", "VLA-JEPA aux/training-only; DreamVLA decoders skipped at inference; FLARE aux", SW + " A", "read survey", M, "matches survey"),
("§2 lists", "Seer and WorldDiT (policy with a future-image head, no generative video backbone)", "-", "both DOES NOT QUALIFY, judgement", SW + " A", "read survey", M, "matches survey"),
("§2 lists", "LaWAM (predicts latent actions, not observations), VPP (two separately trained models)", "-", "same", SW + " A", "read survey", M, "matches survey"),
("§2 lists", "Out of scope (> 24 GB in bf16): Cosmos3-Nano, Praxis-1, Motus, DreamZero, Long-WAM as shipped in LeRobot", "5", "Bin 3: Long-WAM LeRobot port, Cosmos3-Nano, Praxis-1, Motus, DreamZero (E), UniW-A-M (not examined)", SW + " B3", "read survey", M, "matches survey (DreamZero size is an estimate)"),
("§2 lists", "Qualify but have no LIBERO-10 / RoboCasa-kitchen checkpoint: Motus, Genie Envisioner, DreamZero, UWM, F1-VLA", "5", "survey D also lists FLUX 3 Action, mimic-video, CoT-VLA (no public L10/RoboCasa ckpt)", SW + " A, D", "read survey", M, "matches survey (incomplete: FLUX 3 Action, mimic-video, CoT-VLA omitted)"),
("§2 lists", "The paper itself names DreamZero, Cosmos, RynnVLA-002 and Motus as world-action models and evaluates none of them", "4 named", "paper: 'World-Action Models (WAMs) [8, 9, 10, 11, 33, 34]': [8] 'World action models are zero-shot policies' (DreamZero), [9] Cosmos world foundation model platform, [10] RynnVLA-002, [11] Motus, [33] UniPi (text-guided video policies), [34] UniSim; evaluated: π0, OpenVLA, GR00T, π0.5", PAPER, "text search of the paper copy", M, "matches primary source; incomplete — it cites six WAM works (also [33], [34]); 'Cosmos' is the world foundation model platform, not Cosmos Policy"),
# §3
("§3", "Temporal Consistency Error (mean squared difference between the part of the previous chunk that was not executed and the start of the new chunk)", "-", "compute_chunk_mse: mean((prev[s:] - cur[:-s])**2); paper Eq.: 1/((H−s)D) Σ ||·||²", "benchmarks/pi0_libero/scripts/collect/extract_features.py l.48-57; " + PAPER, "read code + paper", M, "matches primary source"),
("§3", "Action Chunk Magnitude (RMS of the executed part)", "RMS of cur[:s]", "code: sqrt(mean(actions[:s]**2)); paper text: 'L2 norm of the current action chunk treated as a flat vector'", "extract_features.py l.60-63; " + PAPER, "read code + paper", M, "matches official code; note the paper text defines ACM as the L2 norm of the whole chunk — code and paper differ, report follows the code"),
("§3", "With H = s there is nothing to compare: the first input is identically zero", "0", "compute_chunk_mse returns 0.0 when the overlap is empty (n == 0)", "extract_features.py l.55-56", "read code", M, "matches primary source"),
("§3", "official settings of Cosmos Policy on LIBERO (16 / 16), Cosmos3 (16 / 16) and DiT4DiT (8 / 8)", "16/16, 16/16, 8/8", "see §0.3 row", WEB + "cp_LIBERO.md; c3_config.json; " + SW, "HTTP GET + survey", M, "matches primary source / survey"),
("§3", "The paper met the same situation with OpenVLA (no chunks) and used the difference between consecutive actions there", "-", "paper: 'For autoregressive policies ... TCE degenerates to the squared difference between consecutive single-step actions ||a_t − a_{t−1}||²/D'; OpenVLA extract_features: mean((action − prev_action)**2)", PAPER + "; benchmarks/openvla_libero/scripts/collect/extract_features.py l.145-146", "read paper + code", M, "matches primary source"),
("§3", "Cosmos Policy on RoboCasa needs neither (32 / 16)", "32/16", "32/16", WEB + "cp_ROBOCASA.md", "HTTP GET", M, "matches primary source"),
("§3", "With the paper's cohort (50 episodes per task, 500 on LIBERO-10)", "50; 500", "configs/table1.json cohort_per_task 50 × 10 tasks", "configs/table1.json", "read", M, "matches primary source"),
("§3", "a policy at 95.2 % gives about 24 failures", "24", "500 × 0.048 = 24.0", "arithmetic", "arithmetic", M, "matches"),
("§3", "and a 15 % test split about 4", "15 %; 4", "paper: 70/15/15 → 24×0.15 = 3.6; released pi0 allseen partitions have test 90/500 = 18 % → 4.3", PAPER + "; results/an/pi0_released/folds_Afixed.csv", "arithmetic", M, "matches (about 4 either way); the released partitions use 18 %, not 15 %"),
("§3", "three noise seeds per initial state, 1,500 episodes", "1,500", "10 tasks × 50 initial states × 3 = 1,500", "arithmetic", "arithmetic", M, "matches"),
("§3", "takes its primary numbers from 5-fold cross-validation over all episodes ... This rule was written down before any world-model result (JOURNAL.md, 13:06)", "13:06", "JOURNAL.md 2026-11-20 13:06 CST [lead] 'Rule fixed before any world-model result: protocol B (cross-validated, all episodes) gives the primary numbers'; 5 folds in the 13:06 [exp-an] launch line", "JOURNAL.md l.21-22", "read journal", M, "matches; the 13:06 line does not mention the three-noise-seed / 1,500-episode plan (only protocol B)"),
# §4 card facts
("§4", "LeRobot 0.7.0 policy cosmos3_edge", "0.7.0; cosmos3_edge", "config.json type 'cosmos3_edge'; env_lerobot lerobot-0.7.0.dist-info", WEB + "c3_config.json; env_lerobot site-packages", "HTTP GET + dist-info", M, "matches primary source"),
("§4", "checkpoint revision c835157a", "c835157a", "HF API sha c835157a198bd0c33106fb56b9d6e8179a81be91", WEB + "c3_api.json", "HTTP GET", M, "matches primary source (local cache checked separately)"),
("§4", "not gated", "not gated", "HF API gated: false", WEB + "c3_api.json", "HTTP GET", M, "matches primary source"),
("§4", "the published 95.2 % was measured with MuJoCo 2.3.7", "2.3.7", "'The results were measured with MuJoCo 2.3.7'; table 'MuJoCo | 2.3.7'", WEB + "c3_readme.md l.44, 73", "HTTP GET", M, "matches primary source"),
("§4", "the card warns that MuJoCo 3.x changes contact-rich LIBERO tasks", "-", "'MuJoCo 3.x changes the outcome of contact rich LIBERO tasks, so results measured with it are not comparable'", WEB + "c3_readme.md l.86", "HTTP GET", M, "matches primary source"),
("§4", "our environment uses MuJoCo 3.8.1 because the VLA rollouts we reuse were made with it", "3.8.1", "env_lerobot mujoco-3.8.1; reuse env_rollout mujoco-3.8.1", "env_lerobot / 2026-11-17 env_rollout dist-info", "dist-info listing", M, "matches"),
("§4", "the earlier run's pinned rollout environment plus diffusers 0.39.0 / huggingface_hub 1.32.0", "0.39.0; 1.32.0", "env_lerobot: diffusers-0.39.0, huggingface_hub-1.32.0; reuse env_rollout: no diffusers, huggingface_hub-2.4.0", "dist-info listings", "dist-info listing", M, "matches; huggingface_hub is a downgrade from 2.4.0, not an addition"),
# §7
("§7", "π0.5 from the earlier run (1,500 episodes at 91 % success, the VLA closest in success rate)", "1,500; 91 %", "campaign6: 1,500 L10 episodes, 1,368 successes = 91.2 %, but 1,070 of them on faulty GPU 0; GPU-1 subset 382/430 = 88.8 %; re-run valid set so far 489/597 = 81.9 %", "~/agent-runs/2026-11-17-actprobe/data/pi05_nominal/campaign6{,_valid}/episodes.jsonl", "counted success and gpu", X, "mismatch: 91 % is computed on a set that is 71 % GPU-0 episodes (excluded by the brief); the valid GPU-1 data so far give 81.9 % (597 episodes)"),
("§7", "WorldVLA (about 40 % failures)", "40 %", "SR 59.0–60.0 % → 40–41 % failures", SW + " B2", "arithmetic", M, "matches survey"),
("§7", "Reserve (needs the other user's job to end, 14–18 GB)", "14–18 GB", "FastWAM 14–17 GB E, WorldVLA 16–18 GB E", SW + " B2", "read survey", M, "matches survey"),
]
out = os.path.join(HERE, "audit_r01_survey_rows.csv")
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "section", "quoted_text", "quoted_value", "rederived_value", "source", "method", "verdict", "note"])
    for i, r in enumerate(rows, 1):
        assert r[6] in (M, X, R, N), r
        w.writerow([f"S{i:03d}", *r])
from collections import Counter
print(len(rows), Counter(r[6] for r in rows))
