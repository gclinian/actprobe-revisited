# Analysis pipeline (`wm_an/`, `scripts/wm_an_*`) — [exp-an]

The same pipeline runs, unchanged, on every policy: official ActProbe training + the paper's metrics + audit additions
+ signal analysis. CPU only (`$RUN/env_ap/bin/python`, torch 2.10 CPU). Run from the worktree after
`source wm_env.sh`:

```bash
PY=$WM_RUN/env_ap/bin/python
$PY scripts/wm_an_features.py <tag>                 # 1. feature set in the official jsonl format
$PY scripts/wm_an_run.py <tag> --protocol A         # 2a. paper protocol (+ released fixed partitions for pi0_released)
$PY scripts/wm_an_run.py <tag> --protocol B         # 2b. 5-fold CV on all episodes, model seeds 0-2
$PY scripts/wm_an_signals.py <tag>                  # 3. signal analysis (no training)
$PY scripts/wm_an_summary.py <tag> [<tag> ...]      # 4. results/an/summary.md
$PY scripts/wm_an_transfer.py SRC DST               # 5. cross-policy transfer -> results/an/transfer/, summary_transfer.md
```
**Campaign (one command, idempotent, also on a partial campaign; read-only on the campaign dir):**
`bash scripts/wm_an_campaign.sh <campaign_dir> <tag>` (e.g. `data/c3_campA_nas16_mon8 c3A`; run it in tmux `wm-an-*`
for a full campaign; log to `$WM_LOGS/an_campaign_<tag>.log` with `| tee`). Steps: features in three spaces
(`<tag>_env7` PRIMARY = all 7 env-space dimensions, the paper's definition; `<tag>_raw10` = 10-D un-normalised policy
output; `<tag>_env6` = env space without the gripper dimension) -> completeness vs `plan.jsonl` (tables say
"partial, n of N") -> policy summary -> signals (incl. channel decomposition) -> transfer into the campaign from
`pi0_bundled`, `pi0_released`, `smolvla_lw` (env7) and `smolvla_lw_env6` (env6), with lookup-table (5-fold
cross-fitted over (task, init) groups) and STAC-Single references on the campaign -> in-domain ActProbe (protocol B,
+ A for a complete 50-per-task cohort) only if >= 30 failures (pre-registered) -> `results/an/<tag>/summary.md` ->
`results/an/summary.md`. With one outcome class or < 15 failures (the evaluability rule of predictions.tsv) every AUROC / F1 / T-det cell says "n/a (k failures)"; success-only false-alarm shares and the per-failure case table (`results/an/<tag>/failure_cases.{csv,md}`) are always given.
Monitoring runs (`--monitor_stride 8`): the detector stream is every recorded query (executed or monitoring-only) in
call order, detector stride s = 8, `call_t == 8k` asserted; `meta.json` has `executed_steps`, `monitor_stride`,
`overlap`, `share_calls_executed`. Check of the monitoring stream:
`$PY scripts/wm_an_features.py --verify-monitor data/c3_verify_mon8_nas16 data/c3_verify_plain_nas16`.

**Commands per arm** (stems used everywhere: `c3A`, `c3B`, `smS`, `lwL`):
`bash scripts/wm_an_campaign.sh data/c3_campA_nas16_mon8 c3A`, `bash scripts/wm_an_campaign.sh data/c3_campB_nas8 c3B`,
`bash scripts/wm_an_campaign.sh data/smolvla_campS_nas10 smS`, `bash scripts/wm_an_campaign.sh data/lw_campL_nas10 lwL`
(`--src` accepts comma-separated directories). For overlap > 8 (Light-WAM 22, SmolVLA 40) the script also builds
`<stem>_ov8` (TCE on overlap positions 0-7, ACM on the first 8 chunk steps). raw10 is skipped automatically when the
un-normalised chunk is not 10-D. The policy summary reports success at the policy's own step limit and truncated to
520 steps (success iff 0 <= first_success_step < 520; the record's first_success_step is the 0-based index of the
step after which success was first observed: n_env_steps = first_success_step + 1 for a success). Every run writes
`results/an/<stem>/failure_cases.{csv,md}` (any number of failures >= 1) and, in the transfer tables, the
success-only false-alarm shares (any time / inside the q = 0.25 window; zero-shot threshold and DST-half threshold),
which need no failures. Pairs: `$PY scripts/wm_an_paired.py c3A lwL` etc. (common keys, paired on (task, init)).
Figures: `$PY scripts/wm_an_figures.py pi0_released smolvla_lw c3A c3B smS lwL --out figures/`.
Format tests use the tag prefix `fmtcheck_` and are excluded from summary_transfer.md.

**Arm B, second noise seed (tags):** `c3B` = arm B noise seed 0 only (data/c3_campB_nas8; the seed-0 verdicts and
the cross-set arm-B series, never replaced); `c3Bs1` = seed 1 alone (data/c3_campB_nas8_s1; per-campaign summary
only); `c3B2` = both seeds, 1,000 episodes (`--src` with both directories; own cross-set series "Cosmos3-Edge arm B,
two noise seeds" once it exists). Protocol B groups by (task, init), so both seeds of a scene stay in one fold;
protocol A runs only on single-seed cohorts (c3B on seed 0, c3Bs1 on seed 1; not on c3B2). For c3B2 the campaign
script adds `results/an/c3B2_env7/per_seed.md` (`scripts/wm_an_per_seed.py`: the same out-of-fold predictions
evaluated on seed-0 and seed-1 episodes separately). Commands:
`bash scripts/wm_an_campaign.sh data/c3_campB_nas8 c3B`, `bash scripts/wm_an_campaign.sh data/c3_campB_nas8_s1 c3Bs1`,
`bash scripts/wm_an_campaign.sh data/c3_campB_nas8,data/c3_campB_nas8_s1 c3B2`, seed against seed:
`$PY scripts/wm_an_paired.py c3B c3Bs1` (2x2, repeat structure, three hardest tasks, paired interval).

**Arm A final analysis and P17 (arm B's detectors on arm A's monitoring stream):** `bash scripts/wm_an_finish_c3A.sh`
(or `--wait`, armed in tmux `wm-an-finA`: starts when tmux `wm-c3-next` has ended and only if arm A has all 500 plan
keys with no error records; log `logs/an_finish_c3A.log`; done-marker `data/an/locks/finish_c3A.done`). It runs the
campaign script for c3A (which adds `c3B_env7` as a transfer source for c3A only), `wm_an_paired.py c3A c3B`,
`wm_an_tce_motion.py` (all sets), `wm_an_stream_compare.py c3A c3B` and the final re-render. P17 outputs:
`results/an/transfer/c3B_env7__c3A_env7.csv` (detector actprobe, norm src = arm B's own normalisation; zs_tau =
the model's own alpha-0.15 threshold; zs_false_alarm_window / zs_false_alarm_any = share of arm-A successes with an
alarm in the early window / at any time, one row per model), `results/an/c3A/success_alarms.csv` + the table at the
end of `results/an/c3A/failure_cases.md` (mean ± std over the 15 models; STAC-Single at the median of c3B's
protocol-B seen STAC thresholds), `results/an/c3A/failure_cases.{md,csv}` rows "actprobe from c3B_env7" (models
alarming / first alarm per failure) and "stac (a: threshold of c3B_env7)", per-episode details
`data/an/transfer/c3B_env7__c3A_env7_episodes.csv.gz`, and `results/an/c3A/vs_c3B_stream.{md,csv}` (successes:
episode-mean TCE / ACM whole and early window, r, arm A / arm B, arm-A TCE split exec->mon / mon->exec).

**P18, motion-normalised consistency (`results/an/relcons.{csv,md}`, `scripts/wm_an_relcons.py`; training-free,
CPU, seconds):** per query k >= 1 of the env6 feature sets (no gripper) r_k = sqrt(TCE_k) / max(ACM_k, floor) (and the
free variant q_k = TCE_k / max(ACM_k, floor)^2). Floor rule fixed before any AUROC (JOURNAL 2026-11-21 09:11): 1st
percentile of ACM_k over all queries k >= 1 of the set's successful episodes; queries below are clamped (none
dropped; counts per set in the md). Sets lwL_env6, smolvla_lw_env6, smS_env6, pi05_full_env6, c3B_env6 (pi0_released
has no env6 features: n/a). Signals r/tce/q x runmean/cumsum, windows q = 0.25 / 0.5 / 1.0 (Single-signal AUROC
conventions) and before_med_succ (Table 5 conventions), pooled and same-task; the tce rows reproduce each set's
signals.csv (asserted). Group-bootstrap intervals (wm_an.bootstrap, 2,000 draws, [init] and [task]) for the same-task
AUROC of r_runmean / r_cumsum / tce_* at q = 0.25 and the paired differences r - TCE; ratio failures / successes of
the median episode-mean r (early, whole); Light-WAM per-task same-task AUROC of r_cumsum (tasks with >= 5 failures).
csv: one row per set x signal x window (`signal` = r_runmean ... q_cumsum; `r_runmean-tce_runmean`,
`r_cumsum-tce_cumsum` = differences, column diff_same_task; `r_episode_mean_ratio`; `per_task`).

**Official setting, second noise seed (round 3, P19; tags):** `c3A` = arm A noise seed 0 only (unchanged); `c3As1` =
seed 1 alone (data/c3_campA_nas16_mon8_s1; per-campaign summary only); `c3A2` = both seeds, 1,000 episodes (protocol B
only, both rollouts of a scene in one fold; own cross-set series "Cosmos3-Edge official setting, two noise seeds" where
it has numbers; the matrix never scores c3A2 models on c3A / c3As1 episodes or the reverse). Transfer sources for all
three: pi0_bundled, pi0_released, smolvla_lw (+ env6 pair) and c3B_env7 (arm B's 15 models and thresholds unchanged).
`bash scripts/wm_an_finish_c3A2.sh` (or `--wait`, armed in tmux `wm-an-finA2`: starts when tmux `wm-c3-campA-s1` has
ended and only if seed 1 has all 500 plan keys without error records; log `logs/an_finish_c3A2.log`) runs the c3As1
and c3A2 campaigns, `wm_an_label_free.py` (label-free detectors at q = 0.25 with (task, init)-group intervals: arm B's
ActProbe, shipped pi0 src / dst, STAC-Single, and ActProbe - STAC on the same draws -> results/an/<stem>/label_free.md),
`wm_an_paired.py c3A c3As1`, `wm_an_stream_compare.py c3A2 c3B`, `wm_an_tce_motion.py` (+ c3A2_env7),
`wm_an_relcons.py c3A2_env6 --out-stem relcons_c3A2` (only with >= 15 failures; P18's file is not touched),
`wm_an_p19.py` (all P19 quantities with their source file and column -> results/an/c3A2/p19_quantities.md) and the
final re-render. New transfer column `zs_fail_alarm_window` (share of failures alarmed inside the early window at the
source's own threshold); episode details are now written with 10 significant digits.

**Paired / scene-matched comparison:** `$PY scripts/wm_an_paired.py <tagX>[:seed=N] <tagY>[:seed=N]` ->
`results/an/paired/<X>__<Y>.{csv,md}` (per-task success, 2x2 outcome table, exact McNemar p, paired bootstrap of the
success difference over (task, init), outcome correlation phi overall / within task / pairwise ICC, trajectory
lengths for two arms of the same policy).
**Report figures:** `$PY scripts/wm_an_figures.py <tag ...> --out figures/` -> F1_signals_time, F2_auroc_bars,
F3_f1_tdet, F4_channels, F5_earliness (.png 150 dpi + .csv of the plotted values); see the script docstring.
**Overlap-restricted SmolVLA controls:** `smolvla_lw_ov8` (TCE on overlap steps 0-7 = mse(prev[10:18], cur[0:8]),
ACM on the first 8 chunk steps; = what a 16-step chunk would expose), `smolvla_lw_ov8_env6`, `smolvla_lw_ovfar` (TCE
on overlap steps 8-39, ACM unchanged; training-free only: `wm_an_run.py smolvla_lw_ovfar --protocol B --learned none`).

Harness (world-action model) sets: `$PY scripts/wm_an_features.py c3_smoke_A` (known dirs: `c3_smoke_A` =
`data/c3_smoke_A_nas16`, `c3_smoke_B` = `data/c3_smoke_B_nas8`) or, for any campaign directory,
`$PY scripts/wm_an_features.py --src data/<campaign_dir> --tag <name> [--space env7|raw10|env6|all]`; this writes
`<name>_env7` (npz `chunk_env`, 7-D env actions), `<name>_raw10` (npz `chunk_unnorm`, 10-D un-normalised policy
output; the normalised `chunk_raw` is not used) and `<name>_env6` (`chunk_env` dims 0-5); s = record
`monitor_stride` if > 0 else `n_action_steps`. VLA 6-D sets: `smolvla_lw_env6`, `pi05_lw_env6`. With s = H (no
overlap) the official chunk_mse is 0.0 at every call (kept), `meta.json` gets `overlap = 0, tce_defined = false`
and signals / summary print "TCE undefined (no overlap)".
`wm_an_run.py` and `wm_an_signals.py` refuse feature sets with `complete = false` (`--allow-incomplete` exists for
debugging only) and sets with one outcome class; `--workers` defaults to 8.

pi0.5 (`pi05_lw`, earlier run's `data/pi05_nominal/campaign6_valid`, 10 tasks x 50 inits x 3 seeds = 1,500 keys,
H = 50, s = 5): currently 597 of 1,500 keys -> `complete = false`. When the re-run has completed (check
`E/data/pi05_nominal/campaign6_valid/build_info.json` "complete": true), run
```bash
$PY scripts/wm_an_features.py pi05_lw            # must print complete True (asserts gpu == "1" for every record)
tmux new -d -s wm-an-pi05 "cd $WM_REPO && source wm_env.sh && for p in A B; do $PY -W ignore scripts/wm_an_run.py pi05_lw --protocol \$p --workers 8; done > $WM_LOGS/an_pi05_lw.log 2>&1; $PY -W ignore scripts/wm_an_signals.py pi05_lw >> $WM_LOGS/an_pi05_lw.log 2>&1"
$PY scripts/wm_an_summary.py pi0_released smolvla_lw pi05_lw
```
(any old `$RUN/data/an/pred/pi05_lw/` must not exist: partitions are rebuilt from the complete cohort.)
Long stages (2a/2b) go in tmux (`wm-an-*`), e.g.
`tmux new -d -s wm-an-x "cd $WM_REPO && source wm_env.sh && $PY -W ignore scripts/wm_an_run.py smolvla_lw --protocol B 2>&1 | tee $WM_LOGS/an_smolvla_lw_B.log"`.
`wm_an_run.py` skips trainings whose `result.json` exists (re-running only recomputes the metrics);
`--stage metrics` never trains; `--workers` (<= 12) processes, 1 thread each; `torch.set_flush_denormal(True)` is on by
default (`--no-flush-denormal` to switch it off; the reproduction check is bitwise identical either way).

Tags so far: `pi0_released` (paper's released pi0 LIBERO-10 features, copied), `smolvla_lw` (SmolVLA LIBERO-10
rollouts of the earlier run, 3,000 episodes, TCE/ACM recomputed from `chunks_env` row 0). A new policy = a builder in
`wm_an/sources.py` that yields per-call env-space chunks (`episodes_from_harness` is the adapter for the
world-model harness output `episodes.jsonl` + `episodes/<key>.npz`) and goes through `wm_an/convert.py`.

## Files
| path | content |
|---|---|
| `$RUN/data/an/features/<tag>/` | `metrics_logs/task_<i>.jsonl` (official format + key, init, seed, source), `meta.json`, embedding copy |
| `$RUN/data/an/pred/<tag>/<protocol>/<kind>/<fold>/` | `partition.json`; `<detector>/seed<S>/` (learned: model.pt, history.json, result.json, test/val scores) or `<detector>/det/` |
| `$RUN/data/an/pred/<tag>/window_scores_<protocol>.csv.gz` | per test episode and run: window cuts and window-max scores at q = 0.25 / 0.5 / 1.0, first alarm at alpha 0.15 |
| `results/an/<tag>/features_check.json` | counts (gpu / source_dir for SmolVLA), feature verification |
| `results/an/<tag>/folds_<protocol>.csv` | sizes / failures / groups / tasks of every partition |
| `results/an/<tag>/metrics.csv` | long format, one row per (protocol, kind, fold, seed, detector, metric, q, subset) |
| `results/an/<tag>/metrics_agg.csv` | mean / population std over runs, pair-pooled (sum U / sum pairs), protocol B concatenated OOF AUROC |
| `results/an/<tag>/alpha_sweep.csv` | 20 alphas per run: tau, F1, balanced accuracy, TPR, FPR, T-det, detection rate |
| `results/an/<tag>/timeliness.csv`, `timeliness_agg.csv` | alpha = 0.15 first-alarm detail per task (per run / pooled over runs) |
| `results/an/<tag>/bootstrap.csv` | group bootstrap (init / task) of pair-pooled AUROCs and differences |
| `results/an/<tag>/signals.csv`, `geometry.csv`, `signals*.png` | signal analysis (section `channels` = channel decomposition) |
| `results/an/<campaign>/{completeness.json, policy_summary.csv, summary.md}` | per-campaign report |
| `results/an/c3_verify_monitor.json` | monitoring-stream check (executed sub-stream = plain run) |
| `results/an/<tag>/timing_<protocol>.json` | training wall times |
| `results/an/summary.md` | paste-ready Tables 1-3 (protocol B pair-pooled, protocol A, earliness) + detail per protocol |
| `results/an/transfer/<SRC>__<DST>.csv`, `results/an/summary_transfer.md` | cross-policy transfer |

## Definitions (exact)
- Features: one row per policy call; `chunk_mse` (TCE) = mean squared difference of `prev[s:]` and `cur[:-s]`
  (0 at the first call), `action_norm` (ACM) = RMS of `cur[:s]`; computed by the official
  `extract_features.compute_chunk_mse / compute_action_norm` on env-space chunks.
- Loading, z-scoring, model, training, prediction, Table-1 AUROC: official `lib.data.load_metrics_logs`,
  `lib.splits.fit_norm`, `ActProbeNet`, `_table1_core.train / loader / predict / score` (in-memory patches: data path,
  model seed, input masks only).
- Detectors: `actprobe` (full input); masked copies trained identically: `lang_time` (ACM and TCE zeroed after
  z-scoring), `feat_time` (instruction embedding zeroed), `tce_only` (ACM zeroed), `acm_only` (TCE zeroed);
  training-free: `stac` (official STAC-Single, cumsum TCE), `tce_runmax`, `acm_runmean`, `task_prior`
  ((n_fail+1)/(n+2) per task on the training split, global training rate for unseen tasks), `clock` (call index).
- Early AUROC at q: `lib_shared.metrics.q_auc(mode="taskmax", q)`; window = first min(L, ceil(q · longest test episode
  of the task)) calls (q = 0.25 = Table 1).
- F1 / balanced accuracy at alpha = 0.15: `f1_at_alpha(mode="taskmax", q=0.25)`; threshold = `fcp_tau` of the
  validation successes' window maxima.
- Alpha sweep: `eval_alpha_sweep.alpha_sweep_for_run` logic for the 20 official alphas, but with the taskmax window of
  `f1_at_alpha` (the official sweep script uses the older task-min window); equal to `f1_at_alpha` at 0.15 (asserted).
  T-det = `detection_metrics` (first call with score >= tau over the whole episode, divided by L; 1 if none; mean
  over failures).
- Hypervolume = area of {(t, f) in [0,1]^2 : some alpha has T-det <= t and F1/100 >= f}, i.e. the region dominated by
  the 20 (T-det, F1/100) points (minimise T-det, maximise F1) bounded by the reference point (T-det = 1, F1 = 0);
  = integral over t in [0, 1] of max{F1_alpha/100 : T-det_alpha <= t}.
- Same-task AUROC = sum U / sum pairs over failure–success pairs within (test set, task), ties 0.5; learned-probe
  window scores snapped at 1e-6 first (float noise). At-risk subset = episodes with L >= ceil(q · T_task).
  Cross-task share = 1 − same-task pairs / all pairs.
- Bootstrap: 2,000 draws; [init] = (task, init) groups resampled within task; [task] = tasks resampled; statistic =
  pair-pooled AUROC over all runs of the protocol (pairs within one run); differences use the same draws.
- Earliness in physical time (alpha = 0.15 and every alpha of the sweep): call k is issued at env step k·s (asserted
  from `call_t` where recorded), 20 Hz control; first alarm in env steps and seconds; lead = env length − alarm step
  (failures; env length recorded for SmolVLA / pi0.5 / harness, approximated as calls·s for the pi0 release);
  share of failures alarmed before the median env length of the successful episodes of the same task (whole data
  set; undetected failures count as not alarmed); `clock` (call index, same calibration) is the timer baseline.
- Full-episode threshold (Table 3, right block): tau = fcp_tau(alpha 0.15) of the validation successes' FULL-episode
  maxima (15 % false alarms over the whole episode), next to the official early-window threshold.
- Channel decomposition: TCE share of a dimension group = sum of squared overlap differences in the group / total;
  ACM likewise with the squared executed actions; gripper flips = overlap steps whose gripper sign differs.
- Transfer (`wm_an_transfer.py`): see its docstring (zero-shot threshold = the source run's own alpha-0.15 threshold;
  DST-half threshold = 20 random halves of DST (task, init) groups, calibrated on one half's successes).
- Timeliness (alpha = 0.15): first-alarm call index of failures (mean / median over alarmed failures), fraction of
  the episode, share of failures alarmed inside the q = 0.25 window (= TPR of the F1 decision), false-alarm rate of
  successes over the whole episode and inside the window (= FPR).
