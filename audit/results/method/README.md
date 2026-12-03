# results/method — screening harness of the method round (exp-M0, round 7)

Code: `src/method/` (data, metrics, panel, features, variants/), `scripts/m_build_cache.py`, `m_verify.py`,
`m_split_facts.py`, `m_screen.py`, `m_batch1.sh`, `m_eval.py` (prepared, guarded, not run).

## Data and development split (`src/method/data.py`, facts in `m_dev_split.md`)
- Episodes / features: experiment C's own loader (`scripts/cv_common.load_benchmark`), cached in
  `scratch/m0/cache/<B>.pkl`: per call the paper's two features [ACM, TCE] (as `cv_train.py` fed them) and all
  released per-call features (10; OpenVLA 6), instruction-embedding key and embeddings, task, outcome, length.
  "Step limit" = the largest episode length of the fit part (the release stores none): π0 104, OpenVLA 520,
  GR00T 90 calls (every OpenVLA / GR00T failure, 75 % of π0 failures end there); π0.5 single- and multi-stage
  failures have no common end point (failure lengths 10–49 / 45–143), so there the value is only the longest
  observed episode.
- Folds: `results/audit_CV/folds` (the train / val / test lists `cv_train.py` used).
- **Seen protocol**: fit = the fold's train part, dev = the fold's val part (15 %, stratified by task and outcome).
  ActProbe (and the action-only / instruction-only probes and round 3's models) used exactly this part for
  checkpoint selection, which favours their reference rows slightly.
- **Unseen protocol**: the fold's val part is NOT task-disjoint from its train part (70 / 30 split inside every
  training task) in any setting. The dev part is therefore rebuilt: dev = all training episodes of the tasks of
  unseen group (k + 1) mod G (an existing held-out-task group, all of whose tasks are training tasks of fold k);
  fit = the training episodes of the other G − 2 groups. dev tasks ∩ fit tasks = ∅ and ∩ test tasks = ∅ (asserted).
  Trained references (ActProbe, action-only, instruction-only, round-3 models) saw the dev tasks in training and
  have **no reference row on this dev split without retraining (not done; reported as missing)**. The analogue that
  exists is ActProbe's unseen-task number on the cross-validation test folds (`results/audit_CV/summary.md`:
  paper metric mean of the five unseen cells 67.1, RUN q .25 64.3; these are test numbers and are NOT comparable
  with dev numbers; quoted for orientation only). Training-free and harness-fitted references (STAC-Single, lookup
  table / global rate, kNN prior, STAC task-norm, gate + timer) exist on both protocols.
- dev is cut into halves A / B (stratified by task and outcome). Everything that needs held-out calibration or a
  parameter choice — alarm thresholds, the decision rule's (gate, timer, alpha) — is chosen on one half (with
  leave-one-out for calibration successes, as opv v2) and evaluated on the other, in both directions; counts summed.
- Caveat for the lead: over the folds, the dev parts cover 46–48 % of all episodes (seen) and 100 % (unseen); every
  dev episode of fold k is a test episode of another fold. Choosing a variant by its dev mean therefore uses
  outcomes of episodes that the final cross-validated test will score (in other folds' roles). This is inherent in
  screening on the CV training parts; a strict alternative would be a never-touched hold-out set.
- The cohort window length T_g (longest episode of the task in the whole cohort, C's definition) is used by the
  metric windows, as in all audited numbers.

## Panel (`src/method/panel.py`; metric code verified in `m_harness_verification.md`, 820 / 820 exact)
paper = PAPER (pooled / all / q .25) of the pooled score; RUN q .25 / .50 = same-task still-running AUROC of the
evidence score; far_sd / far_max = per-task false-alarm spread / worst task at α = 0.15 (tasks with ≥ 5 dev
successes); dec10 / lost10 (dec5 / lost5) = failing-attempt time saved / successes lost of the fixed rule
`gate + per-task timer + alarm` (opv v2 family `gate+X_global OR timer`) at a 10 % (5 %) budget. Unseen: no gate,
one pooled timer from the fit successes. Pairs are formed inside each fold's dev part; folds aggregated by pairs.

## Screening rules (`scripts/m_screen.py`)
Budget 20 CPU-minutes (fit + score, all settings and both protocols, one thread per process, ≤ 5 processes); one
training seed; dev labels removed before `score()`; hyper-parameters fixed in the registry
(`src/method/variants/__init__.py`) or chosen by cross-fitting inside fit. Reference rows from saved scores are the
mean of per-seed panels over the three training seeds. Every row of `screen.tsv` carries the commit of the
`git_checkpoint.sh` call before its batch. Harness tests were run with `--no-record` (never in `screen.tsv`); the
smoke test of every variant on π0 (dev data) preceded batch 1 and motivated one added variant (`d3_negcumhaz2`).

## Provisional reference numbers
ActProbe-family runs (group J2) and round-3 runs (J6) are read through `data.load_saved`: a GPU-1 re-run (via the
valid tree, only links into `gpu0_rerun/jobs/`) if it exists, else the original run, explicitly. A reference cell is
PROVISIONAL (†) if any run read is a GPU-0 original or if `results/gpu0_rerun/valid/<group>/STATUS.json` marks the
benchmark incomplete. Recompute the reference rows when J2 is complete:
`python -B scripts/m_screen.py --variant actprobe --commit <hash>` (same for action_only, instr_only, r3_*).

## Development protocol v2 (DR-M3; batch 2 onward) — `src/method/data_v2.py`, `panel_v2.py`, `scripts/m_screen_v2.py`
- **Lock**: test episodes of seen folds 3, 4 and unseen folds 3, 4 of every setting (all settings have ≥ 5 unseen
  folds). `scripts/m_build_cache_v2.py` writes `scratch/m0/cache_v2/<B>.pkl` with the unlocked episodes only (and
  T_g recomputed over them); screening-v2 processes never load the full cache (calls raise) and a request for a
  locked id raises `LockedEpisodeError` (demo: `m_screen_v2.py --guard-demo`, `logs/method/m_v2_guard_demo.log`).
  Counts: `v2_lock.json` (59–64 % of the episodes of every setting are locked).
- **Development scores**: outer folds 0–2; their unlocked training episodes; inner 3-fold cross-fitting (seen:
  stratified by task and outcome; unseen: task-disjoint, min(3, tasks) folds — π0.5 multi-stage has 2 tasks per
  outer fold, hence 2 inner folds). Every development episode is scored once per outer fold, out of fold.
  Variants that select something do it inside the inner training part (nested).
- **Pairs only inside one inner held-out part** (k, j). The first start of batch 2 pooled out-of-fold scores of
  the three inner models of an outer fold; the lookup table (task-constant) then scored 44.2 instead of 50 on the
  seen same-task AUROC: an inner model's task offset depends on the other inner folds' outcomes of that task and
  is anti-correlated with the held-out episode's own outcome. That run was stopped and archived
  (`screen_v2_aborted.tsv`, not used). Alarms and the decision rule use the evidence centred / scaled per inner part
  (median / IQR of the part's own steps, label-free) so that a global threshold does not mix model offsets.
- Decision rule: half A of each outer fold's development set is train role (gate rates, timer) and val role
  (thresholds, rule parameters, leave-one-out incl. the timer); half B is evaluated; then B → A.
- Bootstrap: task-level (tasks resampled within setting), 2,000 draws, the same draws for every variant (seeded per
  setting), paired with `ref_stac`; seen / unseen means = mean of the five settings per draw.
- Edge-case fixes needed by the small v2 fit parts (no change where v1 ran): kernel prior with only the own task →
  global rate; task-balanced weights with no two-outcome task → pooled weights; GRU epoch choice when the inner
  AUROC is undefined; per-task standardisation with no fit success → all fit episodes as reference.
