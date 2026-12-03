# Re-run of everything that ran on GPU 0 — plan and time estimate

Lead, 2026-11-19 23:34. Basis: `DECISIONS.md` ("GPU 0 is broken", 2026-11-19) and `results/gpu0_rerun/inventory.md`.
This file is kept up to date; the "State" column says where each item stands.

## Rules
1. GPU 0 is never used again. Every launcher and worker calls a guard that refuses to start otherwise
   (`scripts/gpu1_guard.sh`, `python -m gpuguard` in `src/gpuguard/`): `CUDA_VISIBLE_DEVICES` must be `1` (or
   empty for CPU jobs; unset is refused), `MUJOCO_EGL_DEVICE_ID` must be `1` for anything that renders.
2. Originals are not touched. Re-runs go to new directories named `<original>_gpu1`; for each campaign a merged
   valid set `<campaign>_valid` (GPU-1 originals + GPU-1 re-runs) is what analyses read afterwards.
3. Same keys, noise seeds, reset seeds, presets and code. For each re-run episode the simulator state after reset
   must equal that of the original episode exactly (it is computed on the CPU); an episode whose scene differs is
   flagged, not used silently.
4. The present `results/` tree is copied to `results_before_gpu0_rerun/` before any rebuild, for the
   before/after tables in `results/gpu0_rerun/effect.md`.
5. No new campaign before the re-runs are done: campaign 9 (π0.5, seeds 3–5; round 7) is postponed; its waiter was
   killed at 23:28 before it started anything. Campaign 8 (GPU 1, valid): 23 % done at 23:30 with about 2.3 h
   left — not close; it runs only while GPU 1 would otherwise be idle (re-run tooling being prepared), is paused
   with its STOP file when the first re-run workers start, and resumes after item R3.
6. GPU 1 is shared with other users of the machine, who now also have only this card: my jobs together stay
   below about 19 GB of its 24 GB, and no process of another user is touched.

## Measured throughput on GPU 1 (from episode records)
| Job | Measured | Condition |
|---|---|---|
| SmolVLA, 6 workers | 106,000 env steps/h (333 LIBERO-10 episodes/h) | alone on GPU 1 (campaign 8, 22:48–23:30) |
| SmolVLA, 6 workers | 80,500 steps/h (244 episodes/h) | next to one π0.5 worker (campaign 7) |
| π0.5, 1 worker | 14,300–15,800 steps/h (40–50 episodes/h) | next to 3–6 SmolVLA workers |
| π0.5, 1 worker | about 37,000 steps/h (135 episodes/h) | alone on a card (campaign 6 on GPU 0, for the rate only) |
| π0, 1 worker | 33,300 steps/h (82 episodes/h) | mostly alone on GPU 1 (campaign 3b) |
| audit trainings | C2: 624 runs in 3.4 h on two cards, 6 slots each | cards shared with rollouts |

## Items, order and estimate
Order = what the two papers' main claims rest on first. Hours are GPU-1 wall time with the stated sharing; no
load from other users at the time of writing (GPU 1: only my 6 campaign-8 workers, 14.7 GB).

| # | Item | Size | Estimate | Runs with | State |
|---|---|---|---|---|---|
| R0 | Inventory of non-rollout GPU jobs verified against logs | 2,744 jobs classified | done 23:58 | — | **done** (`inventory_jobs.md`) |
| R1 | Trainings on released data that ran on GPU 0 or have no recorded device: J2 cross-validation 336 → J1 audit 58 → J5 hidden-state probes 137 → J4 experiment B (embedding + 90) → J3 Table-1 port 28 → J6 evidence models 498 | 1,148 jobs | measured 2026-11-20 01:05: GR00T runs take 1,670 s each next to the rollouts (837 s originally), 9 of 336 J2 runs done in 73 min → J2 alone about 10.5 h with 4 slots, all six groups more than a day; a second pool of 4 slots from the end of the queue requested at 01:08 (quick settings first; 8 slots, about 4.5 GB): J2's four non-GR00T settings then within about 2 h, J2 complete about 06:00–07:00, all groups 2026-11-20 evening | R2 | **running** since 23:52: tmux `ap-g0j-chain`, log `logs/gpu0_rerun/g0j_chain.log`, stop file `logs/gpu0_rerun/G0J_STOP` |
| R2 | to start after R0 |
| R2 | SmolVLA campaign 1 LIBERO-10 keys (500) → campaign 2 (1,030) → campaign 1 other suites (1,400) | 700,000 steps | 7–9 h | R1 | **running** since 23:56: tmux `ap-rr-smolvla` (`scripts/g0s_chain.sh`), validation passed (`smolvla_validation.md`) |
| R3 | SmolVLA campaign 4 (0 mm 500, 0.1 mm 500, 10 mm 252) | 405,000 steps | 4–7 h (3 workers next to π0.5) | R4 | after R2 |
| R4 | π0.5 campaign 6: 903 keys (167 of the 1,070 already re-run on GPU 1 with identical settings and scene: 166 from the GPU check, 1 crash re-run; verified, linked) | 224,000 steps | 6 h alone, 14 h next to SmolVLA (1 worker) | R3, C8 | armed: waiter `ap-rr-pi05-wait` starts it when `campaign2_gpu1/COMPLETE` exists and 15 GB are free |
| C8 | Campaign 8, remaining 633 episodes (not a re-run; GPU 1) | 205,000 steps | 3–4 h next to π0.5 | R4 | **paused** at 23:57 with 367 of 1,000 episodes, no crash; resumed by me after R3 |
| R5 | Probes on own rollouts retrained on the valid sets (own audit 150+ runs, hidden-state probes) | — | 3–4 h GPU + CPU | R4/R6 | after R2 |
| R6 | π0 checkpoint: campaign 3b (1,073 + 1), diagnosis batches (251), LeRobot's own evaluation (200), validation (22) | 520,000 steps | 16–20 h; the float32 batch and LeRobot's evaluation need about 20 GB each, i.e. GPU 1 nearly to themselves | R5 | **done 2026-11-21 13:43** (started 04:07; 9.6 h; scene check passes for every target; row-noise tests repeated 13:45–13:47) |
| R7 | Validation mini-sets (SmolVLA 4 + 19) | 23 episodes | 0.3 h | any | with R3 |
| B1 | Rebuild of all analyses, tables and figures from the valid sets (pipelines exist; CPU): SmolVLA part after R2/R3/R5, π0.5 after R4, π0 after R6 | — | 10–14 h, mostly in parallel with R4–R6 | — | after each data item |
| B2 | `effect.md` (before/after per headline number), both drafts, `REPORT.md`, round reports; independent number check | — | 8–10 h | — | last |

**GPU-1 time in total: about 50–60 h** (revised 2026-11-20 00:15 from the first measured re-run rates:
SmolVLA with six workers next to the training pool does 88,000 env steps/h, 255–265 LIBERO-10 episodes/h, against
106,000 alone). The last rollout (π0) ends around **2026-11-22 morning to afternoon** if no other user takes
GPU 1; a second user at 5–10 GB (as on 2026-11-18) would add roughly a quarter to a half. Expected milestones:

| Milestone | Expected (2026-11-…) | Basis |
|---|---|---|
| SmolVLA campaign-1 LIBERO-10 keys (stage 1) | 20, about 02:00 | measured rate |
| SmolVLA campaign 2 (stage 2) → π0.5 worker starts | 20, about 06:00 | measured rate |
| Released-data trainings (R1, 1,148 jobs): cross-validation runs of the four non-GR00T settings / all J2 / all groups | 20, about 03:30 / 06:00–07:00 / evening | measured rates with 8 slots requested |
| SmolVLA campaign 1 other suites (stage 3) → own-rollout data of Paper A §7 complete; probes retrained and analyses rebuilt during the day | 20, 10:00–11:00; rebuild by the evening | estimate (3 workers next to π0.5) |
| SmolVLA campaign 4 (stage 4) and validation sets; then campaign 8 resumed | 20, 18:00–20:00; campaign 8 until about 23:00 | estimate |
| π0.5 (R4, 903 keys) | 20, 20:00–22:00 | 14 h next to SmolVLA from 06:00 |
| π0 (R6) | 21, 20:00 – 22, 12:00 | 16–20 h after π0.5, needs the card nearly alone for two of its parts |
| Effect report, drafts, checks (B2) | 22 / 23 | — |

A yardstick for the SmolVLA effect tables — how often two GPU-1 runs of the same key differ — comes without extra
rollouts: the 0 mm level of campaign 4 repeats the 500 seed-0 LIBERO-10 keys of campaign 1, so after stage 4 there
are 500 pairs of GPU-1 runs of the same key (GPU-1 inference of SmolVLA is not bit-reproducible in every run: one
of the first eleven repeat pairs diverged).

## Rebuild (B1): stages, inputs and commands (from `rebuild_map.md`, [exp-G0B]; added 2026-11-20 02:34)

Every stage runs as `bash scripts/g0b_rebuild.sh <stage>` (`--only <ids>` for a part). It refuses incomplete
inputs, commits before it starts, reads only the valid sets through an overlay in which every file open is
checked (an episode with gpu != 1, a GPU-0 job directory, the snapshot or a stale result ends the process
group), marks each rebuilt directory with `REBUILT_FROM_VALID.txt`, and ends with a comparison against the
snapshot (`results/gpu0_rerun/compare_<stage>.md`). Self-test of the guard: 23 of 23 (`scripts/g0b_selftest.sh`).
`scripts/g0b_headline.py` reproduces all 186 components of the 26 headline numbers from the snapshot.

| Stage | What | Waits for | Duration |
|---|---|---|---|
| S-A | released-data audit: audit trainings' tables, cross-validated audit, hidden-state probes, experiment B, accounting, evidence models, decision analysis, review tables | valid trees J1–J6 complete (parts earlier: the cross-validated audit once J2 is complete) | 40 min CPU |
| S-B | own labels and failure types, own-audit data and baselines, twins, replicate pipeline | campaign-1 LIBERO-10 keys (done 01:57) + campaign 2 complete | 6 min CPU |
| S-C1 | the same on all of campaign 1; instruction embedding; pre-execution predictor and curves; then the 150 probe trainings on own rollouts (`bash scripts/g0b_own_probes.sh`, GPU 1, 4 slots) | campaign 1 complete; valid tree J4 | 35 min CPU; trainings 9–14 h GPU |
| S-C2 | own-audit metrics, alarms, failure-type probes, event-conditioned analysis, decision analysis on own rollouts, probes on replicates, scene decomposition, review tables | probe trainings complete; S-A | 35 min CPU |
| S-C3 | SAFE-MLP sweep (CPU trainings) | S-C2 | about 12 h with 8 workers originally; to be run with 6 |
| S-D | displacement, review controls, re-planning, sensor noise, displaced-scene replicates | campaign 4 complete (π0 rows marked "not yet re-run" until S-F) | 15 min CPU |
| S-E | π0.5 analyses (three seeds) | campaign 6 valid set complete | 2 min |
| S-F | π0 analyses, diagnosis, the π0 rows of the others | π0 re-run | 10 min |
| S-G | figures | all | 2 min |

Decision (2026-11-20 02:34): the SmolVLA and π0.5 analyses do not wait for the π0 re-run; their π0 rows are written as
"not yet re-run" (labelled in the table) and filled by S-F. [exp-G0B] is adding that mode.

## What is provisional until then
Every number of both drafts except SAFE on its own rollouts, the CPU reproduction of Table 1 and the CPU audit
trainings (π0, π0.5, multi-stage in `results/audit_P`). Both drafts carry a notice at the top.

## Log
- 2026-11-19 23:34 plan written; waiter for campaign 9 killed; guard written and tested; agents briefed.
- 2026-11-19 23:40 snapshot of results/ and paper/ complete (read-only); notice on both drafts, STATUS.md, REPORT.md, rounds 6 and 7; agents [exp-G0S] (SmolVLA), [exp-G0J] (job inventory, audit trainings), [exp-G0P] (π0.5; π0 prepared) working; campaign 8 at 284 of 1,000, still running until the re-run workers are ready.
- 2026-11-19 23:41 list of headline numbers for the before/after report written: results/gpu0_rerun/headline_numbers.md (14 for Paper A, 12 for Paper B, plus the registered predictions).
- 2026-11-19 23:50 R4 (π0.5) prepared and armed; R6 (π0) prepared, not armed. Note on 'same code': the rollout modules now carry the GPU guard and a key-list option, so re-run records have a new software id (89781bb507d2 instead of d8f7e942e3fc); the campaign-6 versions can be rebuilt exactly (diffs in scratch/rr_pi05/).
- 2026-11-19 23:58 job inventory verified (1,148 released-data jobs to re-run; J7 764 after the SmolVLA re-run); R1 chain and R2 chain running; campaign 8 paused at 367 of 1,000.
- 2026-11-20 00:13 SmolVLA chain: stage 1 at 59 of 500, all scenes identical, no outcome differs so far, 255/h; estimate revised (table above); default worker list of src/aprollout/campaign.sh changed to GPU 1 only (copy of the old file in scratch/gpu0/).
- 2026-11-20 01:06 R1 slower than estimated (GR00T runs 1,670 s each under contention); second pool from the end of the J2 queue requested (8 slots in total); milestones table and R1 row updated.
- 2026-11-20 02:09 stage 1 of the SmolVLA re-run done at 01:57 (campaign-1 LIBERO-10 keys, 500 of 500, every scene identical); stage 2 (campaign 2, 1,030 keys) running. Partial effect table: outcome differs in 1 of 500 pairs (0.2 % [0.0, 1.1]); 475 of 500 episodes identical in every action chunk; failure rate 30.0 % → 29.8 %. Cross-validation re-run: π0 64 of 64 and π0.5 multi-stage 62 of 62 done, π0.5 single-stage 37 of 69, OpenVLA 0 of 69, GR00T 20 of 72 (02:02).
- 2026-11-20 03:37 cross-validation re-run: four of five settings complete (π0 64, π0.5 multi-stage 62, π0.5 single-stage 69, OpenVLA 69 = 264 GPU-0 runs re-run on GPU 1): all 264 bit-identical to their originals in every saved score array, weights and selected epoch; GR00T 32 of 72 so far, all identical, about 2.5–3 h left. SmolVLA chain restarted at 03:10 with four workers (another user on GPU 1).
- 2026-11-20 04:50 priorities on GPU 1 adjusted to the researcher's "method first": stage 3 of the SmolVLA re-run (rest of campaign 1) gets 5 workers instead of 3, because the complete campaign 1 gates the own-rollout method screening, the retraining of ActProbe / SAFE on own rollouts (J7, the method's baselines) and Paper A §7; the π0.5 re-run starts only when 15 GB are free, i.e. after stage 3 (about 2–3 h later than planned); π0 stays last. Order after stage 3: S-C1 → J7 (4 slots) next to stage 4 (3 workers) and π0.5.

- 2026-11-20 05:34 R1: group J2 complete at 05:29 — 336 of 336 re-runs bit-identical, metrics summary unchanged in all 6,000 rows; chain continues J1 → J5 → J4 → J3 → J6 with two pools, expected end 16:00–18:00. Method round: first promotions from screening batch 3; test-fold evaluation running on CPU.
- 2026-11-20 08:25 the π0.5 re-run started by itself at 07:13 (gate satisfied while the stage-3 workers were loading); left running (53 of 903 at 08:20). SmolVLA stage 3 runs with three workers (memory guard). Rebuild stage S-B done (results/rep final). effect.md started.
- 2026-11-20 10:16 training pools reduced to 4 slots (GPU 1 was at 22.6 GB, all ours); J1, J3, J5 complete and bit-identical; J4 complete, comparison pending; J6 running, expected end about 18:00.
- 2026-11-20 10:47 R2 complete: campaign 1 re-run finished 10:46 (8 of 1,900 outcomes differ), campaign 2 at 07:06 (4 of 1,030); valid sets of both complete. Stage 4 (campaign 4) running with three workers next to π0.5 (about 190 of 903). Rebuild stage S-C1 running; J7 (probes on own rollouts) next on GPU 1.
- 2026-11-20 11:25 S-C1 complete (11:22). GPU 1: stage 4 of the SmolVLA re-run reduced to one worker (84 of 1,252 keys done; about 20–25 h at that rate, to be raised again when J7 ends); J7 (probe retraining on own rollouts) started with 4 slots; π0.5 about 230 of 903; J6 running with 4 slots until about 18:00.
- 2026-11-20 12:06 J7 restarted 11:50 after a false-positive stop of the rebuild guard; expected end about 23:00 (± 2 h). Round 8 planned (rehearsal-informed monitoring); its development work on CPU.

## State on 2026-11-21 13:55 (lead): all re-runs done
Every item R0–R7 is done; `results/gpu0_rerun/RERUNS_DONE` lists them with their evidence. GPU-1 time used for the
re-runs: 2026-11-19 23:56 to 2026-11-21 13:47, about 38 h against the 50–60 h estimated (no other user took
GPU 1). Remaining work is on CPU: rebuild stage S-F for π0 (15–20 min of computing, running), the pending π0
markers of both drafts and REPORT.md, `effect.md` complete, verdicts G3 and G5 — expected today. New campaigns are
allowed again from this point: campaign 10 was launched at 13:54.

