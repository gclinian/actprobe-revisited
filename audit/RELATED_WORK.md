# RELATED_WORK — ActProbe and its extension directions

Search date: 2026-11-17/18 (about 25 searches and page fetches: arXiv abstract/HTML pages, the ActProbe project page
and GitHub repo). All web content was treated as data. What I read myself in full: the ActProbe paper
(arXiv HTML v1, saved in `papers/actprobe/`). Everything else was read through abstract pages or machine summaries of
the arXiv HTML; statements marked (†) come from such a summary and were not checked verbatim against the PDF.
I also reused the sibling run's `RELATED_WORK.md` (same lab, 2026-11-17) for the language-grounding literature.

## 0. The base paper, as read

**ActProbe** (Huang et al., arXiv 2606.08508, 7 Jun 2026, Tsinghua AIR; preprint, no venue found).
- Features per policy call: TCE (MSE on the overlap of consecutive chunks; for OpenVLA the squared difference of
  consecutive single actions) and ACM (L2 norm of the chunk), z-scored, plus the normalized timestep `t/(T-1)`
  (T = timeout in chunk steps).
- Model (~24K params): LSTM(3→32) whose (h0, c0) come from a frozen 1024-d Qwen3-Embedding of the instruction via
  Linear(1024,16)+ReLU and two Linear(16,32); MLP on [h_t; x_t]. BCE with the episode outcome broadcast to all steps.
- Alarm: running max of the per-step probability vs one split-conformal threshold from held-out successes (α = 0.15).
- Data: 50 rollouts per task; seen protocol = stratified 70/15/15 per task; unseen = held-out tasks (LIBERO 3 of 10,
  RoboCasa 7 of 31). So the LIBERO seen test set is ~75 episodes and the unseen one ~150.
- Headline: Table 1, ROC-AUC of the max score in the first quarter of the rollout (q = 0.25), 3 seeds: ActProbe mean
  75.8 over nine splits, +4.6 over SAFE-MLP, +9.0 on unseen tasks; hypervolume of the F1–T-det curve +12.7 %.
- Things in the paper that matter for an extension:
  - **Table 4 (language substitution).** Replacing the task embedding with one from another category drops
    q=0.25 AUC from 82.3 to 40.0 (Coffee) and 83.0 to 49.1 (Open); "no language" loses 4–20 points. So a large share
    of the score depends on *which task it is*, not on the action stream of this rollout.
  - **Appendix C.** Episode-level AUC is 98.0–99.9 on OpenVLA+LIBERO and GR00T+RoboCasa. With `t/(T-1)` as an input
    and successes that stop early, an episode-level AUC that high can be produced by elapsed time alone (SAFE warns
    about exactly this, see below). Whether the q = 0.25 window is immune depends on how "the first q fraction of the
    rollout" is computed — to be read from the code.
  - The paper already contains cross-policy transfer (GR00T → π0.5, Table 3 right) and a training-free row
    ("K-resample (no learn)", STAC-Single).
- Repo: https://github.com/air-embodied-brain/actprobe (Apache-2.0, 12 commits). Ships per-benchmark probe data,
  task embeddings, 27 ActProbe checkpoints and a one-command Table 1 evaluator. Baseline weights and hidden states
  are not shipped (†, README).

## 1. Follow-ups and closest competing work (2025–Nov 2026)

| # | Paper | ID / venue | What it does | Relation |
|---|---|---|---|---|
| 1 | VLA-FAIL (Seligmann, Gospodinov, Dincer, Neumann) | 2606.21386, CoRL'26 | Two failure-data-free detectors: last-layer Mahalanobis (LLMD) and **action-chunk consistency (ACC)** on the receding-horizon overlap, velocity-normalized, EMA-smoothed; constant conformal band from successes; π0.5 and X-VLA; real robot + LIBERO-Plus. Runs episodes to the full horizon even after success, because otherwise "failures could be detected with high probability based on the episode length" (†). States that failures consistent in features and actions are missed (†). | Training-free TCE with conformal = direction 2 already done. Limitation statement = direction 1 acknowledged, not quantified. |
| 2 | Tri-Info (Yang et al.) | 2606.19998 | Three information-theoretic action signals (action entropy, I(A_t;A_{t+1}), I(S_t,S_{t+1};A_t)), GRU per signal, functional CP; six VLAs (π0, π0.5, FLOWER, UniVLA, GR-1, ACT) on LIBERO-10, CALVIN, ALOHA; **cross-model and sim-to-real transfer without labelled retraining**; links freeze / drift / phantom-grasp to the signals (†). | Direction 3 (cross-policy transfer of action-space detectors) done. |
| 3 | Hide-and-Seek (Park et al., Sharon Li group) | 2605.30834 | Coarse (trajectory-level) supervision with inter/intra-trajectory contrast to localise failure-indicative actions; conformal; OpenVLA, π0, π0.5; LIBERO, VLABench, real. | Direction 2 (label efficiency) neighbour. |
| 4 | FailureSpot (Ma, Liu, Zhu) | 2609.04277 | Weak supervision from unlabeled action chunks (inconsistent chunks, frozen/idle actions, aggressive motion) + active learning for timestamp labels. | Direction 2 done from another angle. |
| 5 | PFD (Lee, Har) | 2606.20754 | Training-free epistemic disagreement under weight/activation perturbation; OpenVLA-OFT, π0.5. | Direction 2 neighbour. |
| 6 | FAIL-Detect / FIPER / STAC | 2503.08558 / 2510.09459 / 2410.04640 | Failure-data-free scores with conformal bands; chunk-consistency and entropy scores. | Direction 2 prior art; baselines in ActProbe. |
| 7 | VLA-Scope (Zhu, Liu, Liu) | 2609.21246 | OOD gate + shift-type classifier + logistic regression on action-prefix and "execution-progress" features; OpenVLA, LIBERO-Spatial, 1,400 OOD rollouts incl. a Language shift category. **Retrains ActProbe as a baseline**: 0.760 / 0.813 AUC at 30 / 60 actions vs 0.768 / 0.850 (†). Successes end early; no within-task AUROC; progress analysis uses fractions of each rollout's final length (†). | First paper that compares against ActProbe. No failure-type or shortcut analysis. |
| 8 | VLA-Tug (Podolinsky et al., UT Austin) | 2611.08425 | Probe on backbone embeddings with a failure-**mode** head; 10-mode taxonomy incl. `wrong_object` (37 % of GR00T's LIBERO-X failures) and `stuck_or_no_progress`; ~3,180 annotated episodes; π0.5, GR00T; baselines incl. STAC, **ActProbe**, FailureSpot, SAFE. Criticises ActProbe's episode-normalised detection time without failure-time labels. Does **not** report per-mode detection rates of the baselines (†). | Closest to direction 1: taxonomy exists, the per-type coverage of action-space probes is not reported. |
| 9 | Streaming Failure Forecasting (Jadhav et al.) | 2611.11688, CoRL'26 workshops | Online refit of the monitor's last layer. Protocol detail: **within-task AUROC** ("stops a score from gaining by recognizing harder tasks") and peaks cut at the task's shortest episode "as in SAFE"; without the cut, elapsed time alone flags 100 % of LIBERO-Spatial failures at 10 % false alarms (†). | Uses prior-/time-controlled metrics as a protocol choice (side remark, SmolVLA only); no audit of existing detectors. |
| 10 | CalVLA (Godwin) | 2611.00394 | LoRA-adapts OpenVLA token confidence; mentions that same-task, relative-time pairing "reduces task-identity and timing shortcuts" without quantifying them (†). | Shortcut awareness, no measurement. |
| 11 | Disentangling Task Difficulty from Run-Level Failure in Agent Failure Prediction | 2610.05572 | **LLM agents** (not robots): >99.9 % of the pairs behind pooled AUROC are cross-task; a difficulty-only oracle reaches 0.945 pooled and chance within task; early run-level discrimination is 0.50–0.55 (†). | The audit idea exists, in another domain. |
| 12 | SAFE (Gu et al.) | 2506.09937, NeurIPS'25 | Hidden-state probe + functional CP. On LIBERO it sets T to the minimum rollout length per task, because a time-counting detector "will achieve perfect failure detection since failed rollouts have a fixed and longer duration" (†). No time-only or task-only baseline reported. | Defines the protocol ActProbe departs from. |
| 13 | Foresight (Zhang et al.) | 2606.23085 | World-model latents as a policy-agnostic failure-detection representation; FCP; LIBERO-Long, ManiSkill-Long, BEHAVIOR-1K, real. | Direction 3 neighbour. |
| 14 | SAFECAST | 2608.04246 | Contrast-set training/calibration of SAFE probes under visual and language shift. | Robustness of probes under shift. |
| 15 | GUARD | 2608.04510 | KV-cache ablation features + trained temporal classifier + conformal. | Grounding-style internal signals. |
| 16 | "VLA Policies Do Not Know When Not to Act" | 2610.41609 | cond-vs-empty-instruction first-chunk gate (start suppression). | The complementary instruction-contrast signal already exists as a start gate (see sibling run). |
| 17 | LIBERO-CF / CAG | 2602.17659, CoRL'26 | Counterfactual-instruction benchmark; mitigation only. | Benchmark for direction 1. |
| 18 | MIND (Ahmed et al.) | 2611.10400 | SAE features of the policy for detecting and explaining failures. | Internal-feature explanation; not action space. |

Third-party ActProbe numbers (†, from the VLA-Tug appendix; area under TPR-before-annotated-failure-time vs FPR up to
40 %, seen / unseen): LIBERO-10 π0.5 — ActProbe 39.3 / 26.7, SAFE-LSTM 75.5 / 34.9, VLA-Tug 75.1 / 47.9; LIBERO-10
GR00T — ActProbe 32.4 / 30.1, SAFE-LSTM 74.1 / 51.2. So when alarms are scored against annotated failure times
instead of episode-normalised time, ActProbe is far below hidden-state probes. The VLA-Tug dataset (~3,180 annotated
episodes with failure modes) is not usable here: its project page (vla-tug.github.io, checked 2026-11-18) says
"Data soon", lists pooled embeddings and annotations only, and the paper says action chunks were not saved for all
settings; the code is on an anonymous mirror.

Other citing papers found but not relevant enough to read: 2611.08895 (goal-representation editing), OGAM (attention
monitoring), 2608.16590 (Zetta harness), ProbeAct 2606.09740 (probe-guided recovery), VLA Handover 2611.08987.
No independent replication of ActProbe's numbers was found; VLA-Scope's retrained ActProbe is the only third-party use.

**Where the pooled protocol comes from (checked in code, 2026-11-18).** Earlier detectors (STAC/Sentinel,
FAIL-Detect, FIPER) are fitted and evaluated per task, so their comparisons are within task by construction. The
multi-task protocol was introduced by SAFE: its official code (`third_party/SAFE`, github.com/vla-safe/SAFE, commit
b8e31df, `failure_prob/utils/metrics.py::compute_roc_by_quantiles`) computes one ROC-AUC over all rollouts of a split
— all seen or all unseen tasks together — from each rollout's score at step round((task_min_step − 1) · q). SAFE
thus removes the clock (per-task minimum length) but pools tasks; the paper text does not say this explicitly.
ActProbe inherits the pooling, replaces the window by a fraction of the task's longest episode and adds an
instruction embedding to the detector.

**Do recent multi-task papers control for the task? (checked 2026-11-18; † = from machine summaries of the arXiv
HTML, first 100k characters of each paper only).**

| Paper | Metric over | Task-only reference detector | Within-task metric | Clock control | Detector sees language |
|---|---|---|---|---|---|
| SAFE (2506.09937) | all rollouts of a split, pooled (code) | no | no | yes (task-min length) | no (hidden states do) |
| ActProbe (2606.08508) | pooled (code) | no | no | partial (fraction of longest episode) | yes (instruction embedding) |
| Hide-and-Seek (2605.30834) † | not stated; held-out-task protocol | no | no | not stated | not stated |
| Tri-Info (2606.19998) † | not stated | no | no | yes (shortest success) | no |
| VLA-Scope (2609.21246) † | pooled held-out predictions | no | no | no | via OOD-type features |
| VLA-Tug (2611.08425) † | split level, one threshold | no | no | failure-time labels | yes (language tokens in the embedding) |
| Streaming Failure Forecasting (2611.11688) † | within task | time-only baseline | **yes** | yes | — |

So, apart from one workshop paper that adopts within-task AUROC as a protocol choice, none of the multi-task papers I
could read reports what a detector that only knows the task would score, or a within-task number.

## 2. Verdict per extension direction

### Direction 1 — failure-type blind spots: **PARTIALLY DONE** (keep, but not as the only claim)
- Known qualitatively: VLA-FAIL lists consistent-but-wrong failures as missed by design; Tri-Info and FailureSpot
  describe which failure patterns their action signals respond to (freeze, drift, jerk).
- Known quantitatively, in this lab: the sibling run shows STAC-like consistency, sample diversity and kNN-OOD scores
  are at or below chance on wrong-task execution under LIBERO-CF (π0.5, SmolVLA).
- A taxonomy with a `wrong_object` mode exists (VLA-Tug), with ActProbe as a baseline, but **no per-mode coverage of
  ActProbe or any action-space probe is reported**.
- Still open: per-failure-type recall of a *trained* action-space probe (ActProbe) at a fixed false-alarm rate;
  whether training on such failures helps or whether the information is absent from (TCE, ACM); a combined detector.
- Risk: on its own this is an incremental "one more detector fails on LIBERO-CF" result next to the sibling run.

### Direction 2 — label efficiency / training-free + conformal: **ALREADY DONE** → dropped as a headline
- Training-free chunk consistency with a conformal threshold from successes is VLA-FAIL's ACC (CoRL'26), and before
  it STAC / FAIL-Detect / FIPER; ActProbe itself calibrates with split conformal and reports no-learning rows.
- Few-label variants: Hide-and-Seek (coarse labels), FailureSpot (weak labels + active learning), SFF (online refit).
- I keep training-free TCE / ACM scores as baselines in every table, nothing more.

### Direction 3 — transfer across policies: **ALREADY DONE** → dropped
- ActProbe Table 3 (GR00T → π0.5, 58–70 AUC), Tri-Info (cross-model, cross-environment, sim-to-real, six VLAs),
  Foresight (policy-agnostic latents). A π0 → π0.5 → OpenVLA transfer table would add little.

### Direction 4 (new, from reading the paper critically) — what does an early failure probe actually use: the
### task prior, the clock, or run-level action evidence? **PARTIALLY DONE elsewhere, OPEN for VLA monitors**
- The idea exists for LLM agents (2610.05572). In robotics, SAFE names the clock leak and truncates; SFF uses
  within-task AUROC and reports one time-only number as a protocol remark; CalVLA mentions the shortcuts.
- I found **no paper that measures, for ActProbe or for the standard seen/unseen early-detection protocol, how much
  of the reported AUROC (and of the unseen-task gain) is produced by (a) the instruction embedding acting as a
  task-difficulty prior, (b) elapsed time / episode length, and (c) the action stream of the current rollout**, and
  none that evaluates VLA failure probes with prior- and time-controlled metrics across several policies/benchmarks.
- ActProbe's own Table 4 and Appendix C suggest the effect is large; this is a hypothesis until measured.
- It can be tested immediately and cheaply on the data ActProbe ships (5 settings, 4 policies), which gives breadth
  that a single-GPU rollout campaign could not.
- It also reframes direction 1: a failure type is a "blind spot" only relative to the run-level signal; if the
  run-level signal is weak everywhere, the blind-spot analysis and the audit are one paper:
  *"What do action-space failure probes detect?"*

## 3. Decision for round 1
1. Reproduce Table 1 from the official code and shipped data.
2. Minimal experiment A (direction 4): prior-only, time-only, action-only and full probes; pooled vs within-task
   AUROC; fixed-horizon vs per-episode-fraction windows — on the shipped data.
3. Minimal experiment B (direction 1): ActProbe features and probe on π0.5 LIBERO / LIBERO-CF rollouts from the
   sibling run, by failure type (wrong-task vs other).
4. Baselines in both: STAC-Single-style raw TCE, raw ACM, task-prior-only, time-only (≥ 2 baselines as required).
The choice between "audit + remedy" and "blind spots + complementary signal" as the paper's spine is made after A and B.

## 4. Addendum (2026-11-18 06:22) — three closest papers read in the text itself

I saved the arXiv HTML of the three papers closest to the audit and to the failure-timing analysis
(`papers/related/*.html`, text in `*.txt`) and read the relevant passages myself; the statements below are no
longer from machine summaries.

- **2610.05572 (LLM agents), "Disentangling Task Difficulty from Run-Level Failure in Agent Failure Prediction".**
  Same audit, other domain, and more complete than I had noted: (i) the pair decomposition
  A_pool = w·A_within + (1−w)·A_cross with the same-unit pair share w ("more than 99.93 % of the underlying
  positive–negative pairs are cross-unit"); (ii) a difficulty oracle that never sees the run (pooled up to 0.945, 0.500
  within task); (iii) when run-level signal emerges along the trajectory; (iv) operational comparison of task-level
  allocation vs run-level aborting. It builds on covariate-adjusted ROC analysis (Pepe 2003; Janes and Pepe 2009).
  **Consequence for our paper:** the decomposition and the oracle are *not* our contribution and must be credited;
  ours is the robot-policy case and what is specific to it — the clock from early termination, the pre-execution
  level (scene), conformal alarms per task, hidden-state vs action-space detectors, physical failure events with
  times, the twin-seed measurement, and the accounting model.
- **2611.11688 (Streaming Failure Forecasting, CoRL'26 workshops).** Verbatim: "We call it within-task AUROC; 0.5
  is chance. Peaks are taken only up to the task's shortest recorded episode, as in SAFE ... Without this cut,
  elapsed time alone would flag 1.000 of LIBERO-Spatial's failures at a false-alarm rate of 0.101; with it, its
  within-task AUROC is 0.500. Comparing within a task stops a score from gaining by recognizing harder tasks." and
  "Early here means before the shortest success, not before a failure becomes unrecoverable." It uses the metric
  for its own online-refit monitor (four VLAs); it does not audit existing detectors, has no task-only reference,
  no first-call level and no failure-event times. Our run-level metric is close to theirs (we condition on
  still-running episodes at a fixed fraction of the step limit instead of cutting at the shortest success).
- **2611.08425 (VLA-Tug).** Evaluates against annotated failure times: "Existing works often evaluate their methods
  against AUROC ... without accounting for the true failure times, making it hard to distinguish timely detections";
  metric = share of failures detected at or before the failure time vs FPR (area up to 40 % FPR); failure times and a
  10-way failure mode come from a video-language model (Gemini) in three passes. It states the hypothesis that
  "training on post-failure embeddings teaches the probe what already failed trajectories look like, not what
  trajectories about to fail look like" and trains with pre-onset labels. It lists ActProbe as measuring timeliness
  by normalised detection time without failure times. It reports failure-mode *classification* accuracy of its own
  probe, not which modes the action-space baselines detect. **Consequence:** "detected before vs after the failure"
  is their idea; what we add is simulator-state event times (no VLM labelling), per-type same-task detectability of
  action-space scores, an honest per-task false-alarm level, and a timer reference.

**Novelty statement after this reading (for the paper's introduction and for the final report).** Known: the
pooled-vs-within decomposition and the difficulty oracle (LLM agents, 2610.05572; statistics, Janes and Pepe 2009);
within-task AUROC as a protocol choice for one robot monitor (2611.11688); timing against failure onsets
(2611.08425). New here: the first audit of published robot-policy failure detectors (ActProbe, SAFE) under their
own protocol and data, across four policies; the three-level decomposition with the pre-execution level; alarms
by task difficulty and on unseen tasks; the accounting model that reproduces published pooled numbers from two
measured quantities; and (round 3) own rollouts with two noise seeds per initial state and simulator-state failure
events.

**SAFE's code, read again (06:34; `third_party/SAFE` commit b8e31df; my own reading after experiment G's inventory).**
- `failure_prob/utils/metrics.py` lines 171-203: for every split the code loops over `task_ids + ["all"]`; the
  reported `falert_early_roc_auc` is the "all" case (all rollouts of the split pooled), score = max of the
  rollout's scores up to `task_min_step`. The same loop also logs a per-task value
  (`falert_early_roc_auc_taskwise`), i.e. the within-task number was computed by the authors' code but is not the
  reported metric.
- `failure_prob/data/utils.py::set_task_min_step`: `task_min_step` = the shortest rollout of the task among the
  rollouts passed in (shortest success on LIBERO). Under this cut a score that only depends on elapsed time is a
  constant per task.
- `scripts/get_wandb_metrics.py` lines 341-343: for each method the reported run is the one with the best
  `val_seen` value of the reported metric (`groupby(['model.name','method'])['val_seen'].idxmax()`), over a grid of
  features, token pooling, learning rate and regularisation. Seen-task numbers are therefore maxima over
  configurations on the reported split (for all methods alike).
- SAFE's rollout archives are on Google Drive only; seven download attempts on 2026-11-18 05:30-06:32 were refused
  by the Drive quota; hourly retries continue.

## 5. Addendum, round 4 (2026-11-18 11:00): work touching the pre-execution level and replicated rollouts

Found by a targeted search after our twin results. **Only abstracts could be read** for the two workshop papers
(NeurIPS 2026 virtual pages; the OpenReview PDFs sit behind a browser check that I did not try to get around), so
what they do in detail is not known to me; the researcher should read both before submission.

- **"Same Scene, Different Answer: Variance and Rollout Budgets for Flow-Policy Evaluation"** (N. Gunukula; NeurIPS
  2026 workshop *Can We Trust AI Evaluation?*; OpenReview id GWoS5WMwr4). Decomposes the variance of success for
  flow-matching VLA policies on LIBERO (three policies, π0 and π0.5 among them): with the initial state held
  fixed, 61–84 % of the outcome variance remains, "the scene accounts for the smaller share"; a replicate block
  splits the remainder on one task into flow-sampling noise (38.5 % of total) and system nondeterminism (46.0 %).
  Purpose: evaluation variance and rollout budgets (a 500-episode protocol re-run with another sampling seed spans
  2.2 points). Releases per-episode logs. **Overlap with us:** the fact that outcomes are partly fixed by the
  initial state, and replicate rollouts as the instrument, are in this paper (scene share 16–39 %; ours within
  task: 0.41 from two seeds, about 0.46 from exact replicates so far). **Not there, as far as the abstract shows:**
  any link to failure detection — the replicate's outcome as a reference detector, a ceiling for pre-execution
  prediction, matched pairs as a run-level measurement, failure types of replicated failures. Note their "system
  nondeterminism": in our harness a re-run with identical seeds is bit-identical, so our within-scene variance is
  sampling noise only.
- **"Predictable Before Action, Resistant to Correction: Failure Signals in Vision-Language-Action Models"**
  (M. Soddy, K. Ganesan, R. Stemp, V. Deo, N. Babey; NeurIPS 2026 workshop *RoboPAD*; OpenReview id YEvN8LfCTQ). A
  linear probe on MemoryVLA's fused memory state predicts eventual failure under input perturbations with AUC
  0.862 (0.847 on unseen perturbation dimensions, 0.811 on unseen scenes) "before an episode could have ended";
  most of the signal is in the first observation; four interventions gated on it do not reliably improve success;
  aborting predicted failures saves 27 % of compute at 2 % lost successes. **Overlap:** failure being largely
  predictable before execution, and an abort trade-off in compute terms. **Open from the abstract:** whether the AUC
  is pooled over tasks and perturbation conditions (then our level-0 question applies to it: how much is the
  condition's failure rate), and there is no replicate-based reference. Our first-call probes on nominal LIBERO
  reach only 55 within task, against a replicate reference of about 75 — a different regime (no perturbations),
  and a within-task number.
- **Early Warning Signals for OpenVLA Failure under Visual Distribution Shift** (2606.29699; D. T. Mahato, R. Ren).
  Linear probes on OpenVLA activations on LIBERO-10 under occlusion; AUROC 0.972 retrospectively on failed
  "matched-reset" trajectories, but 3.32 warning onsets per clean episode; the authors state that fitting and
  evaluation share tasks, resets and seed, so this is separability, not prediction. Relevant as another warning
  that a high AUROC and a usable alarm are different things (our Sections 5.3, 8.1).
- **Outcome-Conditioned End-Effector Geometry Across Vision-Language-Action Policies** (2609.21659; X. Lin et al.;
  submitted to ICRA 2027). 15,000 LIBERO rollouts of four policies, 3,600 configuration-matched policy pairs:
  trajectories of two policies are closer when both succeed than when one fails. Matched pairs across *policies*
  from one configuration; ours are across noise seeds of one policy. Relevant to our planned second-policy
  comparison (are the same initial states hard for both policies?).
- **SAFECAST** (2608.04246; H. Rajaprakash et al.). Hidden-state probes with contrast-set perturbations for training
  and calibration; states that probes detect failures only if calibration data match deployment — consistent with
  our unseen-task calibration result; pooled ROC-AUC as far as the abstract shows.
- **LIBERO-PRO** (2510.03827), **LIBERO-Plus** (2510.13626): sensitivity of LIBERO policies to perturbed initial
  conditions; background for "the initial state decides much".

**Addendum 2026-11-19 05:37 (round 5).** Searched again for full texts of the two workshop papers: only the NeurIPS virtual
pages with the abstracts exist (neurips.cc/virtual/2026/178329 for Gunukula; 161954 / 162894 / 175152 for Soddy et
al.); no arXiv version found. Two points of Gunukula's abstract matter for round 5: (1) it reports "a 4×3 factorial
of denoising steps by execution horizon on released checkpoints" in which "the shipped default is dominated" — an
execution-horizon manipulation exists there for *success rates*; whether the scene's share was computed per
horizon cannot be seen from the abstract. Our campaign 5 (re-planning interval 5 against 10 for SmolVLA, same
scenes and noise seeds, scene share per interval) must be described as related to it. (2) Its scene share of
16–39 % is for three released flow policies; ours are 0.48 (SmolVLA at published success), 0.12 (a π0 checkpoint
at half the published success) and π0.5 (running). Reference points for success rates read today: π0 fine-tuned
on LIBERO-Long 85.2 (Table I of 2502.19645); SmolVLA 71 and two LeRobot-trained π0 models 48 / 73 (Table 2 of
2506.01844; its Table 13: SmolVLA's LIBERO average 80.3 / 82.8 / 70.8 / 51.8 with 1 / 10 / 30 / 50 executed actions
per chunk); π0.5 92.4 (openpi README).

**Consequence for our claims.** (i) "Outcomes are partly fixed by the initial state" is not new (Gunukula); we cite
it and say what we add: the detector-side reading — a replicate's outcome as the reference for pre-execution
prediction (same-task AUROC), the gap between that reference and first-call probes, matched pairs with different
outcomes as a run-level measurement free of task and scene, and the failure types that repeat. (ii) "Failure is
predictable before action" has been reported for a memory-based VLA under perturbations (Soddy et al.); our
statement is narrower and complementary: within a nominal task, the *potential* is large (replicate reference) and
current first-call probes do not reach it. (iii) The round-3 report's sentence that the twin design is "not in the
literature on robot failure detection" stays true for detection papers as far as I have read, but replicate
designs exist in the evaluation literature; the draft now says so.

## 6. Addendum, round 9 (2026-11-21 10:41): four papers from the reading digest of 2026-11-21, read at arXiv

Source: `~/agent-runs/_shared/actprobe-reading/2026-11-21.md` (a scout's suggestions); each paper below was read
in its arXiv HTML version by a fetch agent on 2026-11-21 (what was read verbatim is in the journal entry of 2026-11-21 09:11);
numbers are the papers' own. None of their code was downloaded or used.

- **FARM** (arXiv 2609.11445, 10 Sep 2026): a small readout on the frozen predictive state of a world model;
  compared with fifteen baselines on a 10-task LIBERO set (7 seen, 3 strict-unseen tasks; trajectory-level max;
  AUROC / AUPRC, macro and pooled). Table III: STAC-Single seen 61.2 / 70.1 (macro), unseen 67.1 / 73.4; FARM
  83.6 / 85.6 and 64.9 / 69.0; SAFE-MLP 78.2 / 80.7 and 57.1 / 64.2; SAFE-LSTM 72.4 / 78.7 and 54.4 / 62.3.
  "On the three strict-Unseen tasks, STAC-Single ranks first in zero-shot evaluation." *Relevance:* an
  independent instance of the audit's pattern — learned detectors win where the task is known, a training-free
  consistency score transfers. Their seen-task numbers are pooled / macro over tasks at trajectory level, not
  same-task still-running: the audit's caveat applies to them. STAC-Single there = "one chunk per step" of
  STAC's MMD; whether cumulative is not stated.
- **Hide-and-Seek** (arXiv 2605.30834, v2 of 25 Sep 2026; NeurIPS 2026 per the digest): single-layer LSTM on
  per-step action embeddings, trained with a hinge between the maxima of a failing and a successful trajectory
  in the mini-batch (margin 1.0) plus a hinge on mean scores after against before the sharpest score rise;
  conformal bands; LIBERO-10 bACC seen / unseen: OpenVLA 0.852 / 0.834 against SAFE-MLP 0.823 / 0.775; π0 0.885 /
  0.892 against 0.870 / 0.801; STAC 0.619 / 0.490 on π0. No same-task restriction is stated; ActProbe is not
  compared in the sections read. *Relevance:* a new baseline family and objective. Our re-implementation of the
  objective on own rollouts (round 9, Q54 / Q55) is 4.5 to 9.5 points below the training-free score among same-task
  rollouts (seed means and ensembles of four variants), and exposed that maxima over whole trajectories couple the loss to episode length when failures run
  to the step limit (a shuffled-label model scored 40.5 / 27.1). Whether their published gains survive a
  same-task, still-running protocol is not known; their metric is pooled.
- **VLA-FAIL** (arXiv 2606.21386, v2 of 9 Oct 2026; CoRL 2026 per the digest): training-free; chunk disagreement
  on the overlap divided per dimension by the range of the current chunk prefix (clamped), end-effector position
  only, exponential smoothing 0.9, OR-ed with a last-layer Mahalanobis score fitted on the fine-tuning data;
  metric AUCPDT (precision, recall and normalised detection time); π0.5 and X-VLA on LIBERO-Plus; baselines ACE,
  Diff, STAC; no SAFE or ActProbe row. *Relevance:* a training-free competitor to the chunk-error score. On own
  rollouts the range normalisation is −0.7 among same-task rollouts and −9 points of decision frontier; position
  dimensions only +1.2 (not resolved) (round 9, Q54). AUCPDT is an alternative to the decision frontier that
  also prices detection time: one paragraph in Paper B / the method draft.
- **VLA-Scope** (arXiv 2609.21246, 18 Sep 2026): OOD-type classifier plus a logistic risk model on action-prefix
  statistics and a running mean of the last-token hidden state (PCA 32); OpenVLA on LIBERO-Spatial under shifts;
  ActProbe and SAFE retrained by the authors; leave-one-task-out, pooled ROC-AUC read at 30 / 60 executed actions:
  ActProbe 0.760 / 0.813, SAFE-MLP 0.729 / 0.806, SAFE-LSTM 0.687 / 0.741, theirs 0.768 / 0.850. *Relevance:* the
  one paper found that benchmarks against ActProbe; a reviewer will ask. Its metric is pooled over tasks at fixed
  action counts — the comparison the audit shows to be dominated by task and elapsed-time information; no
  discussion of that confound in the part read. Our re-implementation of its hidden-state feature adds nothing
  to the boosted model on own rollouts (round 9, Q54).
- Also listed by the digest and not read: CureWM (2610.09134), Foresight (2606.23085), FACT (2608.10232) — world
  models, relevant to the side task; "What Demonstration Curation Metrics Do to Your Policy" (2606.10229) —
  episode length as a proxy inflating AUROC, a citation candidate for Paper A's Section 2 once read.
