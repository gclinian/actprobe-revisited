# Audit of rounds/01/REPORT.md (round 1)

Auditor: [exp-audit], 2026-11-20 13:55–14:15 CST. Rows: `results/audit/round-01.csv` (one row per number or claim).
Everything was recomputed from the lowest-level files available: per-run `result.json`, `predictions.npz`, `metrics.csv`,
the feature `jsonl` files, the stored per-call scores, the earlier run's `episodes.jsonl` files (read-only), git, `du`,
`nvidia-smi`, `sha256sum`, and single HTTP GETs to Hugging Face and GitHub. `results/an/summary.md` and the
experimenters' summaries were not used as sources.
Scripts: `scripts/audit_r01_numbers.py` (§0, §5, §6), `scripts/audit_r01_state.py` (header, §1, §3, §4, §8),
`scripts/audit_r01_survey_rows.py` and `scripts/audit_r01_ziplist.py` (§0–§3 and §7 survey facts, primary sources, asset coverage),
`scripts/audit_r01_merge.py` (merges them into the CSV). Downloaded pages are in `scripts/audit_r01_web/`.

## Counts

| verdict | n |
|---|---|
| match | 259 |
| mismatch | 6 |
| rounding | 2 |
| not_checkable | 5 |
| **total** | **272** |

Row-id prefixes: N = numbers (§0, §5, §6; 123 rows), T = state claims (34), S = survey and primary-source facts (105),
X = extra cross-checks (10).

**Every cell of the §5 and §6 tables matches**: 27 numbers in §5 and 48 cells in §6, mean and population std, at the
report's rounding. No value is rounded twice. Other checks that match:
- All episode, failure and success-rate counts.
- The gpu check on the 3,000 original SmolVLA records: all have `gpu == "1"`, and their key set equals the feature set's.
- The bit-identical reproduction, re-derived independently: AUC, per-call test predictions and `model.pt` are identical in 6 of 6 runs.
- The end-to-end metric recomputation on Afixed / allseen / run_1. The early AUROC (78.6866), same-task AUROC (69.1729),
  lookup-table AUROC (78.0818) and STAC early AUROC (68.4908) all match `metrics.csv` exactly. The stored lookup scores
  equal (n_fail+1)/(n+2) computed from `partition.json`.

## Mismatches and rounding issues, with proposed text

1. **§0 item 4 (N029), mismatch.**
   - Quoted: "the bundled checkpoints reproduce all nine cells of the paper's Table 1".
   - Per-run AUCs equal the reference AUC shipped with each checkpoint in 9 of 9 cells.
   - Against the *published* Table 1, the rounded means are equal in only 6 of 9 cells: π0 seen 79.2 vs 80.1, GR00T seen 77.3 vs 77.4, π0.5 multi-stage 83.0 vs 82.7.
   - Proposed: "the bundled checkpoints reproduce exactly the reference AUC shipped with every run; the means equal the published Table 1 in 6 of 9 cells and differ by 0.1–0.9 points in the other three (π0 seen: 79.2 vs 80.1)".
2. **§6 text (N091), rounding.**
   - Quoted: "within 1.3 points of a lookup table (79.4 vs 78.1)".
   - The exact gap is 79.416 − 78.082 = 1.334, so "within 1.3" is strictly false.
   - Proposed: "1.3 points above a lookup table that never looks at the rollout (79.4 vs 78.1)".
3. **Header (T002), rounding / units.**
   - Quoted: "another user's job (10.4 GB)".
   - nvidia-smi gives 10,388 MiB for that process and 10,423 MiB in total. That is 10.1 GiB or 10.9 GB; "10.4" is MiB ÷ 1000.
   - Proposed: "(10.1 GiB, 10,388 MiB)".
4. **§4 (T021), mismatch.**
   - Quoted: "two small patches keep the code from fetching a gated base checkpoint and an unrelated one at import".
   - Patch 0001 alone stops both import-time downloads: the gated `model-480p-16fps.pt` and the ALOHA checkpoint.
   - Patch 0002 makes the VAE path overridable (`COSMOS_POLICY_VAE_PTH`) so that the ungated copy is used.
   - Proposed: "two small patches (`third_party_patches/cosmos_policy/`): one stops the import-time download of the gated base checkpoint and of an unrelated ALOHA checkpoint, the other lets the VAE path point to the local ungated copy".
5. **§0 item 2 (S009), mismatch.**
   - Quoted: "… are Cosmos Policy, Cosmos3-Edge, Long-WAM, LingBot-VA, DeVA and FastWAM in its optional imagination mode."
   - The survey also qualifies Cosmos3-Nano, which has a public LIBERO checkpoint (97.6 %) and is excluded only by memory. UD-VLA, UniWAM and DiT4DiT also qualify by architecture, but their inference behaviour is unverified.
   - Proposed: append "; Cosmos3-Nano also qualifies but needs > 24 GB, and UD-VLA, UniWAM and DiT4DiT qualify by architecture with inference behaviour unverified".
6. **§0 item 2 (S010), minor mismatch.**
   - The training-time-joint list leaves out UniVLA video-sft (LIBERO checkpoint, 94.0 %, unverified) and BridgeWAM, which `survey_wam.md` puts in the same group.
   - Proposed: add "(also UniVLA video-sft and BridgeWAM, unverified)".
7. **§0 item 3 (S014), mismatch.**
   - Quoted: "i.e. 12–24 failures in the paper's 500-episode cohort".
   - Computing 500 × (1 − published success) over the models that generate video at inference and have LIBERO-10 checkpoints gives 5–24:
     - Long-WAM IDM 5, Long-WAM COD 13
     - LingBot-VA 8
     - Cosmos Policy 12, Cosmos3-Nano 12
     - FastWAM-IDM 15
     - Cosmos3-Edge 24
   - Proposed: "i.e. at most 24 failures (5–24) in the paper's 500-episode cohort".
8. **§7 (S103), mismatch.**
   - Quoted: "π0.5 from the earlier run (1,500 episodes at 91 % success, the VLA closest in success rate)".
   - Campaign6 has 1,368 of 1,500 successes (91.2 %), but 1,070 of those episodes ran on the faulty GPU 0.
   - The GPU-1 subset gives 382/430 = 88.8 %. The valid re-run so far (`campaign6_valid`) gives 489/597 = 81.9 %. I spot-checked these counts myself.
   - Proposed: "π0.5 from the earlier run (its valid re-run on GPU 1 stands at 489/597 = 81.9 % so far; the original 91 % included faulty-GPU episodes) once the re-run is complete". The "closest in success rate" argument should then be re-checked.

## State that has changed since the report was written (not errors; update the text)

- **§8 disk.** The report says 41 GB at 13:53. At 14:04 the run directory is **39 GB** (`du -s --si`).
  - The installer caches `cache/uv` (6.5 GB), `cache/conda_pkgs` (0.8 GB) and `cache/wheels` (4.1 GB) were deleted at 14:01 (JOURNAL [exp-c3]).
  - `cache/uv_cp` (12–13 GB) remains, along with `cache/hf` (9.2 GB, the model).
  - The 13:53 figures (41 GB total, "about 21 GB" of caches) cannot be re-measured. By the journal's own numbers the caches came to 23.4 GB before the hard-link sharing is taken into account. Proposed: "Disk: 39 GB of the 60 GB cap at 14:04, of which 12 GB is `cache/uv_cp` (installer cache, deleted once the Cosmos Policy environment imports)".
- **§5 OpenVLA retraining.** Still running, as the report says. At 14:04 `allseen_run_1` and `allseen_run_2` have a `result.json` (75.75 and 72.84 in the log); 4 of 6 runs are still to come.

## Wording that holds but should be tightened (verdict match)

- **§5 / §6, "three released partitions" and "swings by 19 points with the choice of the three held-out tasks".**
  - For π0 unseen, released partitions 1 and 3 have the *identical* test set (tasks 4, 5, 7). So the ± is over two distinct partitions, and the 18.85-point swing is between two task choices.
  - The same holds for OpenVLA unseen (X004).
  - Worth a footnote.
- **§6, "STAC-Single is level with it among same-task rollouts (73.1 vs 70.0)".** STAC-Single is 3.1 points *above* ActProbe. ActProbe's std is 4.0 over 3 runs, so "level within noise" would be accurate.
- **§1(a), "480 of the 639 mesh and texture files".** I re-derived this exactly by re-running the script on zip indices fetched with HTTP range requests. The counts are file *references*; in distinct files it is 472 of 626.
- **§2, "The paper itself names DreamZero, Cosmos, RynnVLA-002 and Motus".** The paper cites six WAM works ([8–11], [33] UniPi, [34] UniSim). Its "Cosmos" is the world foundation model platform, not Cosmos Policy.
- **§3, ACM = "RMS of the executed part".** This matches the official code. The paper's text says the L2 norm of the whole chunk.
- **§3, "a 15 % test split about 4".** The released seen partitions test on 90 of 500 episodes (18 %), which gives 4.3. "About 4" holds.
- **§3, "This rule was written down … (JOURNAL.md, 13:06)".** The 13:06 line fixes only "protocol B gives the primary numbers". It does not mention the three-seed / 1,500-episode plan.
- **§4, "plus diffusers 0.39.0 / huggingface_hub 1.32.0".** `huggingface_hub` is a downgrade from 2.4.0 in the reused environment, not an addition.
- **§1(a), GR00T comparison.** The released GR00T RoboCasa logs cover 22 of the 24 tasks; π0.5 covers all 24.
- **§4 VAE SHA-256.** The downloaded file hashes to `38071ab5…d981`, which equals the survey value and the ungated HF LFS oid. The *gated* repository's oid is masked to unauthenticated API calls, so that side of the equality comes from the survey and was not re-derived.
- **§6, "server-A GPU 1".** The records carry `gpu == "1"` but no host field. The host name comes from BRIEF.md.

## Not checkable

- **T014, §4 "fixtures move by up to 1.4 cm".** This is from the experimenter's journal (13:40 [exp-c3]) and is not re-derived. It needs a simulator run, and no output file of the check is stored.
- **T028 / T029, §8 "41 GB at 13:53", "about 21 GB installer caches".** These are past states. The current values are given above.
- **S005, §0 item 1 "need nothing outside the download rule".** Whether the prebuilt wheels from the GitHub releases of `nvidia-cosmos/cosmos-dependencies` fall under the rule is a matter of interpretation. §0 should say what §8 says ("to be noted").
- **S078, §2.** Several surveyed models (UD-VLA, UniWAM, DiT4DiT, HiMem-WAM, UniVLA, BridgeWAM) are not mentioned in §2. Whether that is intended cannot be checked.
- **Partly from logs only.** "No GPU job of ours has run" and "nothing downloaded from box.com / Google Drive" can be shown only as absence: no GPU process of ours now, ActProbe runs on `device=cpu`, and no such URL or GPU string in the logs.

## Re-check of corrected lines (2026-11-20, about 14:15 CST)

I checked every line changed in `rounds/01/REPORT.md` (`git diff HEAD`), including the late §4 paragraph "*Measured at
14:08 …*" and the header and §8 changes that go with it. That gives 40 rows with section `recheck` (R001–R040) in
`round-01.csv`: 33 match, 6 mismatch, 1 rounding. Script: `scripts/audit_r01_recheck.py`. The sources were
`data/c3_check/check_bf16.json`, `logs/wm_c3_check_bf16.log`, `logs/wm_c3_smoke.log`, the harness, and LeRobot's source.

- **§4, episode length.** The text says "a full 510-step episode is 32 calls … (about 1.5 min) and 64 calls with 8
  executed steps (about 2.9 min)". The harness uses **520** steps for libero_10. The smoke log says "max_steps per
  episode = 520 (lerobot suite default)", and `lerobot/sim/integrations/libero.py:138` has `"libero_10": 520`. With
  520 steps, the official setting needs ceil(520/16) = **33** calls (33 × 2.75 s = 1.5 min, so the time holds), and 8
  executed steps need **65** calls (65 × 2.75 s = **3.0 min**).
  Proposed: "a full 520-step episode is 33 calls at the official setting (about 1.5 min of policy time) and 65 calls
  with 8 executed steps (about 3.0 min)".
- **§8, "9.4 GB for under 5 minutes".** 9,434 MiB is 9.9 GB (9.2 GiB). This is the same MiB ÷ 1000 slip that was
  corrected in the header. The duration is right: 14:04:10–14:08:03, 3.9 min.
  Proposed: "(9,434 MiB = 9.9 GB, for under 5 minutes)".
- **§0 item 2, "Cosmos3-Nano also qualifies but needs 33 GB".** 33 GB is the bf16 weights alone. The survey gives
  39 GB at evaluation. Proposed: "needs 33 GB for its bf16 weights alone (39 GB at evaluation)".
- **§0 item 2 (minor), UniVLA.** UniVLA was added to the training-time-joint list without a qualifier, but the survey
  marks its verdict "judgement, unverified". Proposed: "…, UniVLA (unverified)".

Every other corrected line matches the primary files:
- the 10,388 MiB = 10.9 GB header and the 272 / 259 / 8 / 5 counts (first pass);
- the 27 checkpoints, ≤ 0.9 points (maximum 0.857), equal at one decimal in 6 of 9;
- 5 to 24 failures, 472 of 626 distinct files, six world-action-model works, the 18 % test split, the 13:06 rule;
- huggingface_hub 2.4.0 → 1.32.0, the VAE hash wording, and the two-patch description;
- partitions 1 = 3, OpenVLA 2 of 6 runs, 1.3 points above, 3.1 points above inside a spread of 4.0 (population std 3.95);
- π0.5: 1,070 / 597 / 81.9 %, not balanced (28–137 episodes per task);
- 39 GB at 14:04;
- in the late paragraph: 4.56 B bf16 parameters, 9,434 MiB, 8,874 MiB, 2.75 s, bit-identical chunk, 30 sampler steps,
  the check at 14:04–14:08, and the smoke started at 14:08 and still running at 14:10.
