"""[exp-Audit9a] Write results/audit/round-09a.md: hand-written text + tables generated from round-09a.csv."""
import csv
from collections import Counter, OrderedDict
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
R = list(csv.DictReader(open(RUN / "results/audit/round-09a.csv")))
COLS = ["match", "wrong", "off-by-one-last-digit", "ambiguous", "no-source", "not-checked"]


def esc(s):
    return s.replace("|", "\\|").replace("\n", " ")


def totals(key):
    t = OrderedDict()
    for r in R:
        t.setdefault(key(r), Counter())[r["match"]] += 1
    out = ["| text | rows | " + " | ".join(COLS) + " |", "|---|" + "---|" * (len(COLS) + 1)]
    a = Counter()
    for k, c in t.items():
        a.update(c)
        out.append(f"| {k} | {sum(c.values())} | " + " | ".join(str(c[x]) for x in COLS) + " |")
    out.append(f"| **all** | **{sum(a.values())}** | " + " | ".join(f"**{a[x]}**" for x in COLS) + " |")
    return "\n".join(out)


def group(p):
    if p.startswith("REPORT.md"):
        return "REPORT.md (top level)"
    if p.startswith("rounds/09"):
        return "rounds/09/REPORT.md"
    if p in ("effect.md", "headline_S-C3.md", "headline_S-G.md"):
        return "results/gpu0_rerun (effect.md, headline_S-C3, headline_S-G)"
    return p


def nonmatch(status):
    rows = [r for r in R if r["match"] == status]
    out = ["| id | file:line | as written | derived, from where |", "|---|---|---|---|"]
    for r in rows:
        der = r["rederived"] + ((" — " + r["note"]) if r["note"] else "")
        out.append(f"| {r['id']} | {esc(r['document'])}:{esc(r['location'])} | {esc(r['quoted'])} | {esc(der)} ({esc(r['source_file'])}) |")
    return "\n".join(out)


def notchecked():
    out = ["| id | file:line | statement | reason |", "|---|---|---|---|"]
    for r in R:
        if r["match"] == "not-checked":
            out.append(f"| {r['id']} | {esc(r['document'])}:{esc(r['location'])} | {esc(r['quoted'][:160])} | {esc(r['note'] or r['rederived'])} |")
    return "\n".join(out)


n2 = sum(1 for r in R if r["level"] == "2")
md = f"""# Number audit of round 9, first pass (Q52, campaign-10 smoke test, Q53 / DR-B2 choices, Q54, Q55; round-7 erratum; top-level REPORT.md; patched effect / figure texts; RELATED_WORK §6)

[exp-Audit9a], 2026-11-21 11:05 (CST, from `date`). I produced none of the audited numbers and wrote none of the texts. One row per audited statement in `results/audit/round-09a.csv`. The columns and the status vocabulary are those of `round-08.csv`: `match`, `wrong`, `off-by-one-last-digit`, `ambiguous`, `no-source`, `not-checked`. `level` 1 = looked up in the result file; `level` 2 = recomputed with my own code. Rows accepted by reference cite the earlier audit row.

**What was audited, at which version.** Audit started at 10:43 on HEAD 4084999. Six commits landed meanwhile (Q56 registered and evaluated, round 9 §1g and §2.5, two STATUS edits). REPORT.md, paper/M, results/gpu0_rerun/*, paper/figures/README.md, RELATED_WORK.md and the audited predictions / results rows are unchanged between 4084999 and HEAD c8f02cf. STATUS.md was audited at c8f02cf (its 10:44 edit is inside the block). Out of scope and not audited: rounds/09 §1g and §2.5, Q56, the q56 ledger row.

**How the work was split.** Four parts were done by forked copies of this auditor, with the same rules and briefing, and are merged here:
- part S: REPORT.md header, §1, §2–5;
- part E: the round-7 erratum, with its own resampling;
- part F: effect.md, the two headline files, the figure README;
- part W: RELATED_WORK §6 against the arXiv pages, with a web tool.

I did rounds/09, REPORT.md §0, paper M, STATUS, predictions, results.tsv, registrations, the level-2 runs for Q52 and Q54 / Q55, and the consistency table. Row-id prefixes: A9-0xx (mine), A9-S, A9-E, A9-F, A9-W.

**Rules kept.**
- CPU only (`CUDA_VISIBLE_DEVICES=""`), one thread per process (environment and `os.environ`), nice 15, at most four processes at once.
- No evaluation entry point, pipeline, training or rollout was run. Saved scores were read through the projects' loaders (`m_eval.ref_scores / var_scores`, `e3_screen.load_dev` with the lock guard on). All metrics and resampling are my own code.
- Development-score recomputation touched no locked episode (§4). The erratum's test intervals include locked episodes by design; this is a test evaluation, not a screen.

**Scripts** (all `scripts/audit9a_*.py`):
- `q52_l2` → `scratch/audit9a/q52_l2.txt`, `q52_l2_sametask.json`;
- `r9_l2` → `r9_l2.txt`, `r9_l2.json`, which also runs the lock check;
- `predhist` → `predhist.txt`;
- `build` (CSV) and `md` (this file);
- the forks' `audit9a_S_*`, `audit9a_E_*`, `audit9a_F_*`.

## 1. Totals

Per text:

{totals(lambda r: group(r['part']))}

Per part as in the CSV:

{totals(lambda r: r['part'])}

{n2} rows are level 2.

**In one line.** Every number I or the forks recomputed equals its result file:
- the Q52 frontier contrasts exactly;
- the Q52 same-task intervals within Monte-Carlo error;
- all 25 own-rollout development rows of Q54 / Q55 exactly (seen q = .25 / .50), and their task-level intervals with |z| ≤ 2.65;
- the erratum's nine rows with |z| ≤ 2.41.

The non-matches are of four kinds:
- **Stale state statements (the largest group):** directions counts, S-C3 "running" / "07:22", figures "not yet rebuilt", round-9 paragraph.
- **Three wrong counts:** D9 "two variants", Q13 among the "six held", the FARM rank "last".
- **Wrong wording:** one claim "below all_gbt on every development number", which appears twice.
- **Wordings that claim more than the numbers:** "as predicted", "the length coupling is gone", "changes nothing", "established on our rollouts only", "serious attempt" for D18, "none beats".

## 2. Every non-match

### wrong

{nonmatch('wrong')}

### off-by-one-last-digit

{nonmatch('off-by-one-last-digit')}

### no-source

{nonmatch('no-source')}

### ambiguous (what the numbers do support)

{nonmatch('ambiguous')}

## 3. Level-2 table (own code vs result file vs text)

**Allowance for Monte-Carlo error.**
- I ran 20 independent runs × 2,000 draws with my own seeds. Part E ran 30 runs.
- z = (file endpoint − mean of my endpoints) / sd of my endpoints. The file's endpoint is one 2,000-draw run, so it has that sd.
- I accept |z| ≤ 3.
- Points must agree exactly at file precision.

### Q52 (released data, `scratch/q52/jobs/` and the saved test scores)

| quantity (mean of five settings) | own | file (q52_ensemble_reference) | text (rounds/09 §2.1) |
|---|---|---|---|
| frontier seen, stack (seed mean) − ActProbe (seed mean) | +1.46 [−0.79, +4.38] | +1.5 [−0.8, +4.4] | same |
| frontier seen, stack (seed mean) − ActProbe (ens) | +0.13 [−2.49, +3.20] | +0.1 [−2.5, +3.2] | same |
| frontier seen, stack (ens) − ActProbe (ens) | +0.34 [−2.16, +3.30] | +0.3 [−2.2, +3.3] | same |
| frontier unseen, seed mean − seed mean | +3.03 [−0.64, +7.46] | +3.0 [−0.6, +7.5] | same |
| frontier unseen, stack (seed mean) − ActProbe (ens) | +1.03 [−3.24, +5.76] | +1.0 [−3.2, +5.8] | same |
| frontier unseen, (ens) − (ens) | +1.16 [−3.23, +6.01] | +1.2 [−3.2, +6.0] | same |
| ActProbe (ens) − ActProbe (seed mean), frontier level | seen +1.33 [+0.03, +2.66]; unseen +2.00 [+0.04, +4.24] | +1.3 [+0.0, +2.7]; +2.0 [+0.0, +4.2] | 41.0 → 42.3; 28.3 → 30.3 |
| per setting, unseen, stack (seed mean) − ActProbe (ens) | π0 −7.60 [−24.83, +4.22], OpenVLA +2.41, GR00T −1.95, π0.5-S +5.53, π0.5-L +6.76 | same at one decimal | same |
| per setting, seen, stack (seed mean) − ActProbe (ens) | π0 +0.81, OpenVLA +3.42, **GR00T −3.76 [−7.32, −1.17]**, π0.5-S −1.97, π0.5-L +2.15 | same | not quoted |
| same-task q = .25 seen, stack (seed mean) − ActProbe (ens) | +5.366; own task draws [+2.25 (0.09), +8.88 (0.08)] | +5.4 [+2.1, +8.9] (2.111 / 8.945; z −1.6 / +0.8) | +5.4 [+2.1, +8.9] |
| same-task seen, seed mean − seed mean | +6.288; [+3.14 (0.11), +9.70 (0.10)] | +6.3 [+3.2, +9.9] (z +0.4 / +2.4) | same |
| same-task seen, (ens) − (ens) | +5.276; [+2.12 (0.08), +8.80 (0.11)] | +5.3 [+2.1, +9.0] (z −0.3 / +1.4) | same |

Further checks:
- The frontier per-draw arrays are mean-of-five per draw index. The STAC-Single row of the seed-mean and the ensemble runs is identical in all 2,001 entries, so both use the same task draws.
- Same-task points per setting equal the job files to 1e-12. They were recomputed from the saved scores with my own window, at-risk, tie-snapping (probes, 1e-6) and pair code.
- The intervals match only under the harness's pair weighting. `m_eval.Boot` weights each episode by its task's multiplicity k, so a same-task pair gets k². This is literal duplication of a task cluster, with cross-copy pairs counted. With weight k (the own-rollout harness's convention), my intervals are narrower: [+4.05, +8.67], [+3.13, +7.82], [+3.00, +7.73]. See observation 2.

### Q54 / Q55 (development scenes, `scratch/r9/scores/`, seen four-suite mean, q = .25, independent task draws per suite)

| row | own point | tsv point | Δ STAC own [lower (MC sd), upper (MC sd)] | tsv interval | max |z| |
|---|---|---|---|---|---|
| STAC-Single | 73.248 | 73.248 | – | – | – |
| all_gbt | 73.481 | 73.481 | +0.233 [−3.27 (0.14), +3.56 (0.10)] | [−3.330, +3.469] | 1.0 |
| d19_pos_cum | 74.467 | 74.467 | +1.219 [−0.86 (0.07), +3.06 (0.07)] | [−0.890, +3.103] | 0.6 |
| d19_rangenorm_cum | 72.557 | 72.557 | −0.691 [−3.16 (0.07), +1.64 (0.07)] | [−3.097, +1.640] | 1.0 |
| d18_gru_task (seed mean) | 66.861 | 66.861 | −6.387 [−8.76 (0.07), −3.89 (0.06)] | [−8.611, −3.841] | 2.2 |
| d18b_gru_task (seed mean) | 66.200 | 66.2 | −7.048 [−9.63 (0.07), −4.01 (0.09)] | [−9.536, −4.150] | 1.5 |
| d18b_gru_task ensemble | 68.710 | 68.71 | −4.538 [−6.98 (0.09), −2.03 (0.08)] | [−6.925, −2.093] | 0.9 |
| d18b_stack | 74.404 | 74.404 | +1.156 [−0.42 (0.05), +3.01 (0.05)] | [−0.456, +2.891] | 2.5 |
| d9_gbt_hsmean32 | 73.310 | 73.31 | +0.062 [−2.70 (0.07), +3.23 (0.08)] | [−2.667, +3.148] | 1.0 |
| d9_gbt_hsmean32 − all_gbt | – | – | −0.171 [−2.05 (0.06), +3.23 (0.12)] | [−2.10, +3.43] (md) | 1.6 |
| d18b_gru_scene − d18b_gru_task_rep | – | – | −0.715 [−2.75 (0.06), +0.85 (0.06)] | [−2.67, +0.88] (md) | 1.3 |
| shuffled control Q55 (seed mean), level | 51.344 / q.50 49.783 | same | [47.40 (0.12), 55.07 (0.11)] / [46.33 (0.13), 52.17 (0.05)] | [47.32, 54.95] / [46.16, 52.13] | 1.3 |
| shuffled control Q54 (whole trajectory), level | 40.462 / q.50 27.087 | same | [35.72 (0.16), 46.71 (0.18)] / [23.62 (0.10), 35.63 (0.39)] | [36.14, 46.68] / [23.57, 35.02] | 2.65 |

Points beyond the table:
- All 25 rows I scored (variants, ensembles, controls, single seeds) equal the tsv at its precision (three decimals) for seen q.25 and q.50. Unseen q.25 agrees with the md tables at one decimal. The per-suite seen values (`scratch/audit9a/r9_l2.txt`) equal r9b_screen.md §3 for the Q55 rows.
- Seed-mean rows are the mean of the per-seed values and draws. Ensemble rows are the per-call mean of the saved seed scores, as `r9_screen.panel_all` does it.

### Round-7 erratum (part E, `scripts/audit9a_E_boot.py`, 30 own runs; full table `scratch/audit9a/part_E_l2.tsv`)

| row (seen, tasks) | point | own [lower (sd), upper (sd)] | file | text | max |z| |
|---|---|---|---|---|---|
| all_gbt − ActProbe (ens) | +1.952 | [−0.26 (0.07), +3.98 (0.07)] | [−0.17, +4.00] | [−0.2, +4.0] | 1.25 |
| all_gbt − ActProbe (seed mean) | +2.682 | [+0.39 (0.06), +4.72 (0.08)] | [+0.40, +4.73] | [+0.4, +4.7] | 0.16 |
| all_gbt − SAFE-LSTM | +8.522 | [+2.74 (0.17), +13.95 (0.18)] | [+2.59, +13.88] | [+2.6, +13.9] | 0.86 |
| all_gbt − STAC-Single | +0.549 | [−1.24 (0.07), +2.40 (0.06)] | [−1.18, +2.43] | [−1.2, +2.4] | 0.87 |
| all_stack − STAC-Single | +0.214 | [−1.23 (0.05), +1.67 (0.05)] | [−1.22, +1.73] | [−1.2, +1.7] | 1.05 |
| ActProbe (ens) − STAC-Single | −1.404 | [−3.20 (0.06), +0.63 (0.06)] | [−3.17, +0.60] | [−3.2, +0.6] | 0.51 |
| SAFE-LSTM − STAC-Single | −7.974 | [−13.72 (0.18), −1.82 (0.22)] | [−13.69, −1.66] | [−13.7, −1.7] | 0.76 |
| pooled all_gbt with prior − ActProbe | +1.458 | [+0.17 (0.04), +2.93 (0.05)] | [+0.21, +2.92] | [+0.2, +2.9] | 1.08 |
| pooled all_gbt without prior − ActProbe | −0.378 | [−3.05 (0.07), +1.65 (0.06)] | [−3.23, +1.53] | [−3.2, +1.5] | 2.41 |

The three statements the erratum says change:
- **(1)** all_gbt − SAFE-MLP over tasks: [−0.24, +8.88] (own [−0.28, +9.04]); registered [+0.49, +8.49]. Over scenes it is resolved: lower end +0.43 (own +0.44). all_stack: tasks [−0.84, +8.82]; scenes +0.09 (own +0.15, and 3 of 30 own runs include zero). "4.2 to 4.8" = +4.21 / +4.42 / +4.76.
- **(2)** all_stack with prior − ActProbe: +0.969 [−0.046, +2.50]. The text's "[−0.1, …]" is a double rounding (A9-E030). Not resolved.
- **(3)** ActProbe seed mean − STAC: −2.134 [−3.98, −0.09]. The file's 20-run upper end is +0.027 ± 0.059; own −0.016 ± 0.066 (19 of 30 runs exclude 0). "Ends at zero" is supported.

Also checked:
- "maximal difference 0 over 26,578 numbers" holds;
- the 53 / 59 zero-inclusion changes over 1,744 intervals hold;
- none of the 40 intervals printed in §5.11's tables changes its zero inclusion;
- Q47 (a), (c), (f) keep their mechanical readings.

## 4. Registration and method checks

| item | what I checked | result |
|---|---|---|
| Q52 | first commit of the row vs first data | b027bde 05:54:51 < jobs 05:57:14 < results cf1f9d9 05:59:46; prediction columns byte-identical to b027bde |
| DR-B2, Q53 | before any campaign-10 episode; consistency with rounds/09 §1c / §1d | cdf7a74 06:38:25. `campaign10/` holds LOCK, meta, plan (2,696 lines), selection, STOP, units: no episode record, STOP present (created 05:15:13). Columns byte-identical. §1c leaves out DR-B2's two interval conditions (start needs an interval excluding zero; end needs an upper end below 8). §1d fixes Q53's open choices before data (2b71949 07:24:44) |
| Q54 | before any fit; consistency with §1e | 5fc0263 09:12:04 < code 9dc96f2 09:23:44 < first score file 09:24:17 (STAC-Single reference), variants from 09:33 < results eee4f0e 09:46. Byte-identical. §1e's summary is weaker than the registration (A9-041) |
| Q55 | before any prefix-maximum fit | fc82dc2 09:48:03 < code 35993ad 09:50:51 < first d18b score 09:52:32 < results 69635a2 10:01:51. Byte-identical |
| Q25, Q47 | prediction columns | hypothesis, prediction and planned_analysis byte-identical since registration. Q47's `commit` column was filled in 5 s after registration (08be9e9 → 9033e75, earlier audits) |
| Q52 / Q54 / Q55 verdicts | mechanical against the registered text | all part words agree with my own numbers (A9-018, A9-065, A9-075, A9-128 … A9-133). Q54 (e) reads DR-E2 as "would promote 2" — see A9-067 |
| `_smoke_c10` | used by any analysis output? | 6 episodes. Referenced only by c10_plan / c10_check_episodes / c10_smoke.sh / c10_tests and their test json / c10_prepare.md; not by c10_analyze, c10_features, c10_regress, r9_*, q52_* or any results file |
| locked episodes in development scores | every uid of every file in `scratch/r9/scores/` against `cache/e3/protocol/lock.json` (2,160 uids) | 31 files, 238,080 (protocol, uid) entries: 0 locked; `denied` = 0 in every file. panel.pkl / panel_b.pkl: 0 raw hits. chunkstats.pkl: its 3,840 keys are the development uids, 0 locked. The 66 raw substring hits are prefix collisions such as `…|init1` inside `…|init10`; 0 exact |
| valid data | gpu = '1' | the 3,840 development episodes, loaded through the store, all assert gpu = '1'. Erratum inputs: 4,000 test-fold episodes, all GPU 1. Released data: G1, bit-identical |

## 5. Consistency between documents

| quantity | where | values | verdict |
|---|---|---|---|
| directions tried / serious | REPORT.md L14-15, L71-73, L114-115, L389-391; STATUS L30; rounds/09 L198; paper M (none) | REPORT: "twelve tried, eleven serious". STATUS: "fifteen tried, twelve serious". rounds/09: "twelve with a serious attempt" | **disagree** (REPORT stale since 10:03) |
| own-rollout all_gbt − ActProbe (ens), same-task seen | rounds/09 §0 L11; REPORT L58-59; paper M L37-38; STATUS (not quoted); Q47 outcome | rounds/09 §0: [−0.2, +4.4] (registered). REPORT / paper M: [−0.2, +4.0] (independent). Q47 lists both | disagree (rounds/09 §0 predates the erratum) |
| S-C3 finish | REPORT §5 L408, effect.md L104 vs results.tsv, Q25, REBUILT_FROM_VALID | 07:22 vs 07:14 (file 07:14:57) | **disagree** |
| S-C3 state | STATUS L45-47 "running" vs STATUS L59 tmux list, REPORT §5 "finished" | running / finished | **disagree** (STATUS stale) |
| figures (S-G) | STATUS L51; REPORT L21, L205-212, L382-384, L409-410; effect.md §4 vs headline_S-G, 432b8c6 | "not yet rebuilt" / "waiting" vs 13 redrawn, Fig. 19 pending | **disagree** |
| π0 re-run start / rate | STATUS L45, effect.md vs REPORT L21, L405-406 | 04:07, about 135 / h vs 04:05, about 140 / h (log: 04:05:25 loop start, 04:07:23 model ready; 134–149 / h) | differ; both defensible |
| Q54 failing parts | rounds/09 L150 ("two parts … fail") vs L178 and predictions Q54 ((a), (b), (e)) vs results.tsv ("all … worse") | 2 / 3 / 3 | **disagree** |
| D18 deficit | rounds/09 L171 "5 to 9", §2.4 −7.0; RELATED_WORK L292 "5 to 7"; results.tsv −6.4 / −7.0 | – | RELATED_WORK's range disagrees with rounds/09 |
| Q52 margins (+0.1 / +1.0, +5.4, +3.1, +3.7) | rounds/09, REPORT §0 and §1, STATUS, paper M, predictions, results.tsv | identical everywhere | agree |
| Q55 control | rounds/09, predictions, results.tsv | 51.3 [47.3, 55.0] / 49.8 ([46.2, 52.1]) | agree |
| rehearsal charged range | REPORT §0, STATUS, paper M | −249 to −1,053 | agree (the earlier "−264", A8-147, is gone) |
| round-9 progress | STATUS L25-29 (Q52, Q54, Q55, Q56) vs REPORT §1 L197-201 (Q52 only) and REPORT L7 "Section 1 is current" | – | disagree (REPORT stale) |
| disk | STATUS L59 68.5 GB vs REPORT §5 69.8 GB (07:48) | live quantities | differ (STATUS older) |
| Paper B patch counts | STATUS L48 (398 / 219 / 44 / 48, the 06:42 list) vs drafts_patchlist_B.md now (399 / 228 / 49 / 30) | – | STATUS superseded |

## 6. Not checked, and why

{notchecked()}

## 7. Observations on the evaluations' method

1. **D18's "serious attempt" does not meet the register's own definition** (rounds/07 §4b). The definition: at least three materially different variants, *and* the best one evaluated in full or failed promotion twice after a change. D18's best variants (d18_stack, d18b_stack) *met* the promotion test both times and were not promoted, by the lead's choice. Counted literally, D18 is not "seriously attempted", and the "twelve serious" of STATUS and rounds/09 would be eleven. Either the register is amended (e.g. "or met the promotion test and was declined with a written reason"), or the count is.

2. **The two harnesses resample tasks differently.** The released-data harness (`m_eval.Boot`) weights episodes by task multiplicity k, so a within-task pair weighs k². The own-rollout harness (`method_own.metrics.stat`) weighs a task's pair sums by k. The k² convention matches literal duplication of a cluster, cross-copy pairs counted. It gives about 1 point wider task-level intervals on the Q52 same-task contrast: [+2.1, +8.9] against [+3.1, +7.8] with k. Neither is wrong, but the "same reference on both benchmarks" comparison of Q52 still mixes two interval conventions. The released-data side is the more conservative one, so no resolved statement changes.

3. **DR-E2 and Q54 (e).** Q54 (e) invokes "the unchanged rule DR-E2". The harness reads it as "would promote 2". The lead declined both qualifying variants ("DR-E1 permits promotion, it does not require it"). The decision is defensible on the development numbers. Still, it is a departure from a registered rule, and the text frames it as inside the rule. The same happened again in Q55 (d18b_stack met the test, +0.74). A one-line amendment of DR-E2 ("promotion may be declined when the variant is below an already evaluated variant on the promotion criterion") would make this explicit.

4. **Single-seed controls.** The Q55 shuffled-label control is at chance as a mean of three seeds. Single seeds are not: 3 of 12 seed × protocol × q values have task intervals excluding 50, e.g. unseen seed 2 at 56.0 [51.6, 61.1] and 61.7 [55.3, 71.8]. With early stopping between 1 and 60 epochs on a small holdout, a seed-level control would need more seeds before "the coupling is gone" can be said of the method rather than of the seed mean.

5. **One borderline file endpoint** (part E): ActProbe (ens) − STAC-Single, seen, scene level, upper end +1.37 in the file's single 2,000-draw run, against a 20-run mean of +1.15 (z = 3.04, just outside my allowance). It is a correctly computed but unusual draw. With the mean, the text would print +1.2. Zero inclusion is the same.

6. **Per-setting resolved deficit.** Against ActProbe's ensemble, the GR00T seen decision frontier is resolved *below* ActProbe: −3.8 [−7.3, −1.2], and −4.2 [−7.2, −1.0] with both as ensembles. REPORT §0 L108 ("not resolved below any published detector on any metric or protocol") holds only for the means of settings.

7. **Commit hygiene.**
   - `boot_independent.md` was first committed inside the [exp-FIG] commit 52907a5 (08:07:31), swept up by `git add -A`, although its header says 08:08.
   - This audit's own in-progress files were committed by the lead's checkpoints (6b95266…c8f02cf) before this report.
   - rounds/09/REPORT.md puts "## 2. Results" before the plan additions "## 1b" … "### 1d" / "## 1e", so the section order no longer reads as plan → results.

8. **Part F / S side notes.**
   - `compare_S-C3.md` could not align `test_results.csv` (434 cells only before / only after), so headline_S-C3 is the only before/after comparison of that file.
   - The rebuilt `results/review_controls/summary.md` still carries "Reading" paragraphs from before the re-run.
   - `pb_lead_check_pi0.txt` labels the π0.5 within-scene value (0.245) as "pi0".
   - The round-5 π0 numbers in REPORT §1 carry no `[pending re-run]` marker, unlike §2–4.
"""
(RUN / "results/audit/round-09a.md").write_text(md)
print("written", len(md))
